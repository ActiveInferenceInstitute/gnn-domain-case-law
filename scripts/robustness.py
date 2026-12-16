"""Replay each historical query at matched document-read budgets."""

import json
import sys
from fractions import Fraction
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gnn_precedent.domain import POLICIES, check_model, policy_trace  # noqa: E402
from gnn_precedent.evaluate import hidden_truth  # noqa: E402
from gnn_precedent.snapshot import SnapshotCache, load_corpus, strip_citations  # noqa: E402

BUDGETS = tuple(range(11))
METRICS = ("recall", "reciprocal_rank", "rare_recall")


def measure(order, references, rare):
    hits = set(order) & set(references)
    first = next((rank for rank, item in enumerate(order, 1) if item in hits), None)
    return {
        "recall": str(Fraction(len(hits), len(references))) if references else None,
        "reciprocal_rank": str(Fraction(1, first) if first else Fraction(0)) if references else None,
        "rare_recall": str(Fraction(len(hits & set(rare)), len(rare))) if rare else None,
    }


def frontier(config_path):
    config = json.loads(config_path.read_bytes())
    opinions, edges, corpus_digest = load_corpus(
        [config_path.parent / name for name in config["corpora"]]
    )
    cache = SnapshotCache()
    queries = []
    for query in config["queries"]:
        source, cutoff = opinions[query["source"]], query["cutoff"]
        if cutoff > source.decision:
            raise ValueError("Query cutoff after source decision")
        snapshot = cache.build(opinions, edges, cutoff)
        terms = strip_citations(query["text"], tuple(query["aliases"]))
        truth = hidden_truth(source.id, edges, snapshot)
        policy_runs = {}
        for policy in POLICIES:
            rows = []
            for budget in BUDGETS:
                trace = policy_trace(policy, snapshot, terms, source.court, cutoff, budget)
                order = [event["decision"]["candidate"] for event in trace["events"] if event["cost"]]
                rows.append({
                    "budget": budget,
                    "read_order": order,
                    "terminal": trace["terminal"],
                    **measure(order, truth.eligible_references, truth.eligible_rare),
                })
            policy_runs[policy] = rows
        queries.append({
            "query": query["id"],
            "cutoff": cutoff,
            "snapshot_sha256": snapshot.hash,
            "candidate_count": len(snapshot.opinions),
            "eligible_references": list(truth.eligible_references),
            "eligible_rare": list(truth.eligible_rare),
            "policies": policy_runs,
        })

    summaries = {}
    for policy in POLICIES:
        table = []
        for budget in BUDGETS:
            record = {"budget": budget}
            for metric in METRICS:
                entries = [query["policies"][policy][budget][metric] for query in queries]
                defined = [Fraction(value) for value in entries if value is not None]
                record[metric] = str(mean(defined)) if defined else None
                record[f"{metric}_defined_queries"] = len(defined)
            table.append(record)
        summaries[policy] = table
    return {"corpus_sha256": corpus_digest, "queries": queries, "summaries": summaries}


def build():
    model_digest = check_model()
    starter = frontier(ROOT / "fixtures" / "small.json")
    expanded = frontier(ROOT / "fixtures" / "expanded.json")
    policies = ("lexical", "sequential")
    budgets = (1, 2, 3, 4)

    def percent(policy, budget):
        return round(float(Fraction(starter["summaries"][policy][budget]["rare_recall"])) * 100, 6)

    return {
        "question": "How does retrieval coverage change with the read budget on the same frozen queries?",
        "finding": (
            f"At one read, starter rare-reference recall was {percent('lexical', 1):.1f}% for lexical ranking "
            f"and {percent('sequential', 1):.1f}% for sequential ranking. Both reached full recall at four reads."
        ),
        "limitation": "The fixed queries and citation labels come from authored fictional corpora.",
        "model_sha256": model_digest,
        "budgets": list(BUDGETS),
        "starter": starter,
        "expanded": expanded,
        "panel": {
            "title": "Rare recall at matched starter budgets",
            "unit": "mean rare recall (percent)",
            "labels": [f"{policy.title()} {budget}" for budget in budgets for policy in policies],
            "values": [percent(policy, budget) for budget in budgets for policy in policies],
            "caption": "Lexical ranking leads on rare references at one read and both policies tie by two reads.",
        },
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    result = build()
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())
