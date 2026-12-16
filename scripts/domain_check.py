"""Stress time-locked BM25 against future text used only in corpus statistics."""

import json
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from gnn_precedent.evaluate import hidden_truth
from gnn_precedent.snapshot import SnapshotCache, load_corpus, strip_citations
from scripts.extension import bm25

COUNTS = (4, 16)
FILLER = "zircon"
LENGTH = 8


def future_rows(source, cutoff, count, term):
    """Same-day opinions with matched publication dates and text lengths."""
    return {
        f"FUTURE-{i:02}": replace(source, id=f"FUTURE-{i:02}", title="Synthetic later text",
                                  decision=cutoff, published=cutoff, text=" ".join([term] * LENGTH))
        for i in range(count)
    }


def delta(references, control, treated, budget):
    if not references:
        return None
    return str(Fraction(len(references.intersection(treated[:budget]))
                        - len(references.intersection(control[:budget])), len(references)))


def build():
    fixture = ROOT / "fixtures/small.json"
    config = json.loads(fixture.read_bytes())
    opinions, edges, digest = load_corpus([fixture.parent / file for file in config["corpora"]])
    cache = SnapshotCache()
    rows = []
    for query in config["queries"]:
        cutoff = query["cutoff"]
        source = opinions[query["source"]]
        visible = cache.build(opinions, edges, cutoff)
        terms = strip_citations(query["text"], tuple(query["aliases"]))
        historical = bm25(visible, terms)
        truth = set(hidden_truth(source.id, edges, visible).eligible_references)
        for count in COUNTS:
            controls = dict(visible.opinions) | future_rows(source, cutoff, count, FILLER)
            neutral = bm25(visible, terms, statistics_pool=controls)
            for term in sorted(set(terms)):
                future = future_rows(source, cutoff, count, term)
                full = opinions | future
                after = cache.build(full, edges, cutoff)
                if after.hash != visible.hash or bm25(after, terms) != historical:
                    raise ValueError("Future text changed the historical snapshot or rank")
                treated = bm25(visible, terms, statistics_pool=dict(visible.opinions) | future)
                if set(treated) != set(historical) or set(neutral) != set(historical):
                    raise ValueError("A statistics intervention changed the eligible candidate pool")
                rows.append({
                    "query": query["id"], "snapshot_sha256": visible.hash, "injected_count": count,
                    "term": term, "eligible_references": sorted(truth),
                    "historical": historical, "neutral": neutral, "targeted": treated,
                    "neutral_recall_delta_at_3": delta(truth, historical, neutral, 3),
                    "targeted_recall_delta_at_3": delta(truth, neutral, treated, 3),
                })
    scored = [row for row in rows if row["targeted_recall_delta_at_3"] is not None]
    differences = [Fraction(row["targeted_recall_delta_at_3"]) for row in scored]
    count_changes = sum(value != 0 for value in differences)
    top_changes = sum(row["targeted"][:1] != row["neutral"][:1] for row in scored)
    return {
        "question": "Can same-day text change historical BM25 via document frequencies with fixed candidates and lengths?",
        "finding": (
            f"Targeted text changed the first choice in {top_changes} of {len(scored)} scored perturbations. "
            f"Recall at three changed in {count_changes}, with a matched contrast range from "
            f"{min(differences)} to {max(differences)}."
        ),
        "limitation": "Text injections are synthetic single-term repetitions. Perturbations reuse the same fictional queries and do not estimate real leakage prevalence or legal relevance.",
        "measures": {"corpus_sha256": digest, "neutral_term": FILLER, "injected_document_length": LENGTH,
                     "scored_perturbations": len(scored), "changed_first_choice": top_changes,
                     "changed_recall_at_3": count_changes, "recall_contrast_range": [
                         str(min(differences)), str(max(differences))], "rows": rows},
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())
