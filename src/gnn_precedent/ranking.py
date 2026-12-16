"""Four deterministic policies consume only frozen public observations."""

from dataclasses import dataclass
from math import log

from .snapshot import Candidate, Reading

POLICIES = ("chronological", "lexical", "graph", "sequential")
ACTIONS = ("read", "follow", "stop")
PRIOR = 0.20
UNCERTAINTY_WEIGHT = 0.60
LEXICAL_ODDS_WEIGHT = 3.0
INDEGREE_ODDS_WEIGHT = 0.25
INDEGREE_CAP = 4
FOLLOW_ODDS_MULTIPLIER = 2.0
MATCH_COURT_MULTIPLIER = 1.25


@dataclass(frozen=True, slots=True)
class View:
    query_terms: tuple[str, ...]
    court: str
    cutoff: str
    candidates: tuple[Candidate, ...]
    reads: tuple[Reading, ...]
    reads_left: int


@dataclass(frozen=True, slots=True)
class Decision:
    kind: str
    candidate: str | None = None
    source: str | None = None


def posterior(view: View, candidate: Candidate) -> float:
    witnesses = {item.id for item in view.reads if candidate.id in item.references}
    odds = PRIOR / (1 - PRIOR)
    odds *= 1 + LEXICAL_ODDS_WEIGHT * candidate.lexical
    odds *= 1 + INDEGREE_ODDS_WEIGHT * min(candidate.incoming, INDEGREE_CAP)
    if candidate.court == view.court:
        odds *= MATCH_COURT_MULTIPLIER
    odds *= FOLLOW_ODDS_MULTIPLIER ** len(witnesses)
    return odds / (1 + odds)


def _score(policy: str, view: View, item: Candidate) -> float:
    if policy == "chronological":
        return 0.0
    if policy == "lexical":
        return item.lexical
    if policy == "graph":
        return float(item.incoming)
    if policy == "sequential":
        p = posterior(view, item)
        entropy = -p * log(p) - (1 - p) * log(1 - p)
        return p + UNCERTAINTY_WEIGHT * entropy
    raise ValueError(f"Unknown policy {policy}")


def rank(policy: str, view: View) -> tuple[str, ...]:
    consumed = {item.id for item in view.reads}
    ordered = sorted(
        (item for item in view.candidates if item.id not in consumed),
        key=lambda item: (item.published, item.id),
        reverse=True,
    )
    ordered.sort(key=lambda item: _score(policy, view, item), reverse=True)
    return tuple(item.id for item in ordered)


def choose(policy: str, view: View) -> Decision:
    if view.reads_left == 0 or (ordered := rank(policy, view)) == ():
        return Decision("stop")
    candidate = ordered[0]
    if policy == "sequential":
        for reading in view.reads:
            if candidate in reading.references:
                return Decision("follow", candidate, reading.id)
    return Decision("read", candidate)
