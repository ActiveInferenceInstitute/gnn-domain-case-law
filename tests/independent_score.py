"""Recalculate metrics from serialized views and labels without simulator imports."""

import json
from collections import Counter
from hashlib import sha256


def digest(value: object) -> str:
    canonical = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"
    return sha256(canonical.encode()).hexdigest()


def frozen_observations(case: dict, audit: dict) -> tuple[dict, Counter]:
    snapshot = audit.get("frozen_snapshot")
    if snapshot is None:
        raise ValueError("Evaluator trace lacks frozen snapshot; regenerate the trace pair")
    cutoff = case["cutoff"]
    if (
        snapshot["cutoff"] != cutoff
        or digest(snapshot) != case["snapshot_sha256"]
        or audit["snapshot_sha256"] != case["snapshot_sha256"]
    ):
        raise ValueError("Frozen snapshot disagrees with public cutoff or digest")
    observations = {}
    published = {}
    for identifier, _, _, _, available, topic, text in snapshot["opinions"]:
        if not available or available >= cutoff or identifier in observations:
            raise ValueError("Invalid frozen opinion")
        observations[identifier] = {"id": identifier, "topic": topic, "text": text, "references": []}
        published[identifier] = available
    incoming = Counter()
    for source, target, available in snapshot["edges"]:
        if (
            source not in observations or target not in observations or not available
            or available >= cutoff or available < max(published[source], published[target])
            or target in observations[source]["references"]
        ):
            raise ValueError("Invalid frozen reference")
        observations[source]["references"].append(target)
        incoming[target] += 1
    for observation in observations.values():
        observation["references"].sort()
    expected_metadata = {key: (day, incoming[key]) for key, day in published.items()}
    reported_metadata = {
        row["id"]: (row["published"], row["incoming"]) for row in audit["eligible_metadata"]
    }
    if reported_metadata != expected_metadata:
        raise ValueError("Evaluator metadata disagrees with frozen snapshot")
    return observations, incoming


def score(public: dict, evaluator: dict) -> dict:
    audits = {case["query"]: case for case in evaluator["queries"]}
    results = {}
    for case in public["queries"]:
        audit = audits[case["query"]]
        expected_reads, incoming = frozen_observations(case, audit)
        eligible = set(expected_reads)
        references = eligible.intersection(audit["all_references"])
        rare = {identifier for identifier in references if incoming[identifier] < 2}
        if references != set(audit["eligible_references"]) or rare != set(audit["eligible_rare"]):
            raise ValueError("Evaluator labels disagree with eligibility metadata")
        for trace in case["policies"]:
            first_hit = None
            events = trace["events"]
            stop_indices = [
                index for index, event in enumerate(events) if event["decision"]["kind"] == "stop"
            ]
            if stop_indices != [len(events) - 1]:
                raise ValueError("Policy must emit one final stop")
            seen = set()
            history = []
            hits = []
            for event in events:
                action, view = event["decision"], event["pre_action"]
                if view["cutoff"] != case["cutoff"]:
                    raise ValueError("Policy view changed the historical cutoff")
                if {row["id"] for row in view["candidates"]} != eligible:
                    raise ValueError("Policy saw a different candidate universe")
                if view["reads"] != history:
                    raise ValueError("Pre-action history disagrees with prior observations")
                if view["reads_left"] != public["read_budget"] - len(seen):
                    raise ValueError("Pre-action budget disagrees with prior decisions")
                if action["kind"] == "stop":
                    reason = "budget_exhausted" if view["reads_left"] == 0 else "candidates_exhausted"
                    if (
                        event["cost"] != 0 or "observation" in event or action["candidate"] is not None
                        or action["source"] is not None or trace["terminal"] != reason
                        or (view["reads_left"] > 0 and seen != eligible)
                    ):
                        raise ValueError("Invalid stop")
                    continue
                candidate = action["candidate"]
                if (
                    action["kind"] not in {"read", "follow"} or event["cost"] != 1
                    or candidate in seen or candidate not in eligible or view["reads_left"] <= 0
                    or (action["kind"] == "read" and action["source"] is not None)
                ):
                    raise ValueError("Invalid read")
                observation = event.get("observation")
                if observation != expected_reads[candidate]:
                    raise ValueError("Read observation disagrees with frozen snapshot")
                history.append(observation)
                if action["kind"] == "follow" and not any(
                    row["id"] == action["source"] and candidate in row["references"]
                    for row in view["reads"]
                ):
                    raise ValueError("Follow lacks a previously disclosed reference")
                seen.add(candidate)
                if candidate in references:
                    hits.append(candidate)
                    if first_hit is None:
                        first_hit = len(seen)
            if len(seen) != min(public["read_budget"], len(eligible)):
                raise ValueError("Read count disagrees with stopping rule")
            results[case["query"], trace["policy"]] = {
                "eligible_metric": "defined" if references else "undefined",
                "reads": len(seen),
                "hits": sorted(hits),
                "recall": len(hits) / len(references) if references else None,
                "reciprocal_rank": (1 / first_hit if first_hit else 0.0) if references else None,
                "rare_recall": len(rare.intersection(hits)) / len(rare) if rare else None,
            }
    return results


def main() -> None:
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("evaluator", type=Path)
    args = parser.parse_args()
    public = json.loads(args.public.read_bytes())
    evaluator = json.loads(args.evaluator.read_bytes())
    public.pop("execution")
    if digest(public) != evaluator["public_sha256"]:
        parser.error("Evaluator trace refers to different public bytes")
    independently_scored = score(public, evaluator)
    reported = {
        (case["query"], result["policy"]): {key: value for key, value in result.items() if key != "policy"}
        for case in evaluator["queries"] for result in case["reported_outcomes"]
    }
    if independently_scored != reported:
        parser.error("Independent outcomes differ from reported outcomes")
    print(f"{len(independently_scored)} policy-query outcomes agree")


if __name__ == "__main__":
    main()
