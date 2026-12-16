"""Exact finite-pool baseline and exhaustive single-term deletion replay."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from itertools import combinations
from fractions import Fraction
from statistics import mean
from scripts.robustness import SnapshotCache, hidden_truth, load_corpus, measure, policy_trace, strip_citations

POLICIES = ("lexical", "sequential")


def random_recall(size, budget):
    """Each document has inclusion probability min(size, budget) / size."""
    if size <= 0 or budget < 0:
        raise ValueError("Positive pool and nonnegative budget required")
    return Fraction(min(size, budget), size)


def build():
    config = json.loads((ROOT / "fixtures/small.json").read_bytes())
    opinions, edges, digest = load_corpus([ROOT / "fixtures" / name for name in config["corpora"]])
    cache = SnapshotCache()
    budget = config["read_budget"]
    rows = []
    for q in config["queries"]:
        cutoff = q["cutoff"]
        source = opinions[q["source"]]
        if cutoff > source.decision:
            raise ValueError("Query cutoff after source decision")
        snapshot = cache.build(opinions, edges, cutoff)
        terms = strip_citations(q["text"], tuple(q["aliases"]))
        trials = []
        variants = [v for k in range(2) for v in combinations(sorted(set(terms)), k)]
        for removed in variants:
            query = tuple(t for t in terms if t not in removed)
            row = {"removed": removed}
            for name in POLICIES:
                trace = policy_trace(name, snapshot, query, source.court, cutoff, budget)
                order = [e["decision"]["candidate"] for e in trace["events"] if e["cost"]]
                row[name] = {"order": order}
            trials.append(row)
        # Labels enter only after both policies have terminated.
        truth = hidden_truth(source.id, edges, snapshot)
        for trial in trials:
            for name in POLICIES:
                trial[name].update(measure(trial[name]["order"], truth.eligible_references, truth.eligible_rare))
        rows.append({"query": q["id"], "snapshot_sha256": snapshot.hash, "terms": terms,
                     "references": truth.eligible_references, "candidates": len(snapshot.opinions),
                     "trials": trials})
    defined = [row for row in rows if row["references"]]
    uniform = mean(random_recall(row["candidates"], budget) for row in defined)
    worst = {}
    for name in POLICIES:
        per_query = [min(Fraction(t[name]["recall"]) for t in r["trials"]) for r in defined]
        worst[name] = str(mean(per_query))
    fractions = {"uniform_percent": round(float(uniform) * 100, 1)}
    for name in POLICIES:
        fractions[name + "_worst_percent"] = round(float(Fraction(worst[name])) * 100, 1)
    return {
        "percentages": fractions,
        "question": "Can removing at most one query term per starter query break the three-read tie?",
        "finding": (f"Uniform reads yield {float(uniform):.1%} expected recall. "
                    f"Mean worst-case recall is {float(Fraction(worst['lexical'])):.1%} for lexical "
                    f"and {float(Fraction(worst['sequential'])):.1%} for sequential ranking."),
        "limitation": "The minimum is taken separately for each policy and query over authored terms.",
        "queries": rows, "uniform_recall": str(uniform), "worst_recall": worst,
        "budget": budget, "corpus_sha256": digest,
    }

def recompute() -> bytes:
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())
