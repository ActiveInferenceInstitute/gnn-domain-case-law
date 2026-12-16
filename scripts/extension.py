"""Compare historical BM25 and bounded leakage interventions on fictional cases."""

import json
import math
import sys
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gnn_precedent.domain import policy_trace
from gnn_precedent.evaluate import hidden_truth, outcome
from gnn_precedent.snapshot import SnapshotCache, load_corpus, strip_citations, words

ARMS = ("bm25", "lexical", "sequential", "graph", "graph_delayed", "graph_retrospective",
        "graph_label_inclusive")


def bm25(snapshot, terms, *, statistics_pool=None):
    """Rank visible opinions, using their text for statistics unless a pool is supplied."""
    documents = {key: Counter(words(item.text)) for key, item in snapshot.opinions.items()}
    if not documents:
        return []
    background = documents if statistics_pool is None else {
        key: Counter(words(item.text)) for key, item in statistics_pool.items()
    }
    if not background:
        raise ValueError("BM25 statistics require a nonempty background corpus")
    lengths = {key: counter.total() for key, counter in documents.items()}
    mean_length = sum(counter.total() for counter in background.values()) / len(background) or 1.0
    query = sorted(set(terms))
    frequency = {term: sum(term in counts for counts in background.values()) for term in query}
    k1, b = 1.2, 0.75

    def score(key):
        normalizer = k1 * (1 - b + b * lengths[key] / mean_length)
        return math.fsum(
            math.log1p((len(background) - frequency[term] + 0.5) / (frequency[term] + 0.5))
            * documents[key][term] * (k1 + 1) / (documents[key][term] + normalizer)
            for term in query
        )

    return sorted(documents, reverse=True, key=lambda key: (score(key), snapshot.opinions[key].published, key))


def degree_variants(snapshot, opinions, edges, hidden_source, cutoff):
    """Change only the graph statistic; candidate pool and public read payload stay fixed."""
    delayed = Counter(snapshot.incoming)
    retrospective = Counter(snapshot.incoming)
    inclusive = Counter(snapshot.incoming)
    for edge in edges:
        if edge.target not in snapshot.opinions or not edge.available or edge.available < cutoff:
            continue
        if edge.source in snapshot.opinions:
            delayed[edge.target] += 1
        if opinions[edge.source].published is None:
            continue
        if edge.source != hidden_source:
            retrospective[edge.target] += 1
        inclusive[edge.target] += 1
    return {"graph_delayed": delayed, "graph_retrospective": retrospective, "graph_label_inclusive": inclusive}


def comparison(config_path):
    config = json.loads(config_path.read_bytes())
    opinions, edges, corpus_hash = load_corpus([config_path.parent / file for file in config["corpora"]])
    cache = SnapshotCache()
    rows = []
    for query in config["queries"]:
        source = opinions[query["source"]]
        cutoff = query["cutoff"]
        snapshot = cache.build(opinions, edges, cutoff)
        if cutoff > source.decision or source.id in snapshot.opinions:
            raise ValueError("The held-out opinion must be unavailable when ranking")
        terms = strip_citations(query["text"], tuple(query["aliases"]))
        budget = config["read_budget"]

        def order(policy, view):
            trace = policy_trace(policy, view, terms, source.court, cutoff, budget)
            return [event["decision"]["candidate"] for event in trace["events"] if event["cost"]]

        variants = degree_variants(snapshot, opinions, edges, source.id, cutoff)
        ranks = {"bm25": bm25(snapshot, terms)[:budget]}
        for arm in ("lexical", "sequential", "graph"):
            ranks[arm] = order(arm, snapshot)
        for arm, incoming in variants.items():
            ranks[arm] = order("graph", replace(snapshot, incoming=incoming))
        truth = hidden_truth(source.id, edges, snapshot)
        rows.append({
            "query": query["id"], "cutoff": cutoff, "snapshot_sha256": snapshot.hash,
            "candidate_ids": list(snapshot.opinions), "references": truth.eligible_references,
            "incoming": {"graph": dict(snapshot.incoming), **variants},
            "ranks": ranks, "budget": budget,
            "metrics": {
                arm: {str(k): outcome(truth, ranks[arm][:k]) for k in sorted({1, 3, budget})}
                for arm in ARMS
            },
        })
    return {"corpus_sha256": corpus_hash, "queries": rows}


def mean_delta(rows, treatment, control):
    differences = []
    for row in rows:
        references = len(row["references"])
        if references:
            metrics = row["metrics"]
            differences.append(Fraction(len(metrics[treatment]["3"]["hits"])
                                        - len(metrics[control]["3"]["hits"]), references))
    return sum(differences, Fraction(0)) / len(differences)


def build():
    starter = comparison(ROOT / "fixtures/small.json")
    expanded = comparison(ROOT / "fixtures/expanded.json")
    rows = starter["queries"]
    defined = [r for r in rows if r["references"]]
    contrasts = {}
    for arm in ("bm25", "graph_delayed", "graph_retrospective", "graph_label_inclusive"):
        control = "lexical" if arm == "bm25" else "graph"
        leave_one_out = [mean_delta(defined[:i] + defined[i + 1:], arm, control) for i in range(len(defined))]
        contrasts[arm] = {
            "control": control,
            "changed_orders": sum(r["ranks"][arm] != r["ranks"][control] for r in defined),
            "mean_recall_delta": str(mean_delta(defined, arm, control)),
            "leave_one_out_range": [str(min(leave_one_out)), str(max(leave_one_out))],
        }
    labels = ("Historical", "Delayed edges", "Later opinions", "Target edges")
    graph_arms = ("graph", "graph_delayed", "graph_retrospective", "graph_label_inclusive")
    return {
        "starter": starter, "expanded": expanded, "starter_contrasts": contrasts,
        "plot": {
            "title": "Graph recall under look-ahead",
            "unit": "recall at three, percent",
            "labels": list(labels),
            "values": [100 * sum(r["metrics"][arm]["3"]["recall"] for r in defined) / len(defined)
                       for arm in graph_arms],
            "caption": "Every ranking uses the same historical candidates. Later opinions "
                       "exclude edges from the target opinion until the final arm.",
        },
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())
