"""Regenerate quantitative manuscript evidence from the fictional replay."""

import json
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gnn_precedent.domain import simulate  # noqa: E402
from gnn_precedent.ranking import POLICIES  # noqa: E402

SEED = 17
LABELS = ["Recency", "Lexical", "Graph", "Sequential"]
TITLE = "Time-locked retrieval of fictional precedent"


def panel(title: str, values: list[float], caption: str) -> dict:
    return {"title": title, "unit": "fraction", "labels": LABELS, "values": values, "caption": caption}


def run(name: str) -> dict:
    public, audit = simulate(ROOT / "fixtures" / f"{name}.json", SEED)
    summaries = {}
    for policy in POLICIES:
        outcomes = [
            next(item for item in query["reported_outcomes"] if item["policy"] == policy)
            for query in audit["queries"]
        ]
        summaries[policy] = {
            metric: mean(item[metric] for item in outcomes if item[metric] is not None)
            for metric in ("recall", "reciprocal_rank", "rare_recall")
        }
    for query in audit["queries"]:
        query.pop("frozen_snapshot")
    return {
        "read_budget": public["read_budget"], "model_sha256": public["model_sha256"],
        "config_sha256": public["config_sha256"], "corpus_sha256": public["corpus_sha256"],
        "summaries": summaries, **audit,
    }


def main() -> None:
    starter = run("small")
    expanded = run("expanded")
    result = {
        "title": TITLE,
        "short": "Time-locked precedent",
        "question": "Which earlier fictional opinions should a reader open under a fixed budget?",
        "findings": (
            "Lexical and sequential retrieval each averaged 91.7% eligible-reference recall "
            "with three reads and reached all eligible references on the single larger query."
        ),
        "limits": "The opinions, citations, and queries are fictional and support only a replay demonstration.",
        "seed": SEED,
        "starter": starter,
        "expanded": expanded,
        "panels": [
            panel(
                "Recall with three reads",
                [starter["summaries"][p]["recall"] for p in POLICIES],
                "On four defined starter queries, lexical and sequential retrieval tie on mean recall.",
            ),
            panel(
                "Reciprocal rank with three reads",
                [starter["summaries"][p]["reciprocal_rank"] for p in POLICIES],
                "Lexical and sequential retrieval find an eligible reference with the first read in each defined starter query.",
            ),
            panel(
                "Rare-reference recall",
                [starter["summaries"][p]["rare_recall"] for p in POLICIES],
                "Lexical and sequential retrieval tie at 87.5% mean rare-reference recall across four defined queries.",
            ),
            panel(
                "Recall with ten reads",
                [expanded["summaries"][p]["recall"] for p in POLICIES],
                "Lexical and sequential retrieval each find all three eligible references in the single expanded query.",
            ),
        ],
    }
    destination = ROOT / "evidence" / "pilot.json"
    destination.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{starter['query_count']} starter queries, {expanded['query_count']} expanded query, {len(POLICIES)} policies")


if __name__ == "__main__":
    main()
