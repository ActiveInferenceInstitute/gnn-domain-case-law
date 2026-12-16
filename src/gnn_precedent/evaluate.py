"""Evaluator-only reference labels and query outcomes."""

from dataclasses import dataclass

from .snapshot import Edge, Snapshot


@dataclass(frozen=True, slots=True)
class Truth:
    source_opinion: str
    all_references: tuple[str, ...]
    eligible_references: tuple[str, ...]
    eligible_rare: tuple[str, ...]


def hidden_truth(source: str, edges: tuple[Edge, ...], snapshot: Snapshot) -> Truth:
    references = tuple(sorted(edge.target for edge in edges if edge.source == source))
    eligible = tuple(target for target in references if target in snapshot.opinions)
    rare = tuple(target for target in eligible if snapshot.incoming.get(target, 0) <= 1)
    return Truth(source, references, eligible, rare)


def outcome(truth: Truth, read_order: list[str]) -> dict:
    references = set(truth.eligible_references)
    rare = set(truth.eligible_rare)
    hits = references.intersection(read_order)
    first = next((rank for rank, item in enumerate(read_order, 1) if item in hits), None)
    return {
        "eligible_metric": "defined" if references else "undefined",
        "reads": len(read_order),
        "hits": sorted(hits),
        "recall": len(hits) / len(references) if references else None,
        "reciprocal_rank": (1 / first if first is not None else 0.0) if references else None,
        "rare_recall": len(rare.intersection(hits)) / len(rare) if rare else None,
    }
