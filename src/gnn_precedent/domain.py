"""Execute replayable time-locked retrieval under a common read budget."""

import json
import random
from dataclasses import asdict, fields
from pathlib import Path

from .evaluate import hidden_truth, outcome
from .ranking import (
    ACTIONS,
    FOLLOW_ODDS_MULTIPLIER,
    INDEGREE_CAP,
    INDEGREE_ODDS_WEIGHT,
    LEXICAL_ODDS_WEIGHT,
    MATCH_COURT_MULTIPLIER,
    POLICIES,
    PRIOR,
    UNCERTAINTY_WEIGHT,
    View,
    choose,
)
from .snapshot import (
    COURTS,
    TOPICS,
    Reading,
    Snapshot,
    SnapshotCache,
    digest,
    encode,
    load_corpus,
    strip_citations,
)

ROOT = Path(__file__).resolve().parents[2]
BINDING = {
    "axes": {
        "court": list(COURTS), "topic": list(TOPICS), "reference": ["other", "cited"],
        "action": list(ACTIONS), "policy": list(POLICIES), "read_budget": [3, 10],
    },
    "prior": [1 - PRIOR, PRIOR],
    "factors": {
        "eligibility": "snapshot.SnapshotCache.build",
        "query_observation": "snapshot.strip_citations",
        "candidate_observation": "snapshot.Snapshot.candidates",
        "read_observation": "snapshot.Snapshot.read",
        "candidate_odds": "ranking.posterior",
        "policy_order": "ranking.rank",
        "decision": "ranking.choose",
        "read_transition": "domain.policy_trace",
        "evaluation_only": "evaluate.hidden_truth",
    },
    "uncertainty_weight": UNCERTAINTY_WEIGHT,
    "lexical_odds_weight": LEXICAL_ODDS_WEIGHT,
    "indegree_odds_weight": INDEGREE_ODDS_WEIGHT,
    "indegree_cap": INDEGREE_CAP,
    "match_court_multiplier": MATCH_COURT_MULTIPLIER,
    "follow_odds_multiplier": FOLLOW_ODDS_MULTIPLIER,
    "clock": "strict pre-cutoff ISO calendar days and one discrete document read per retrieval",
    "view": [field.name for field in fields(View)],
}


def check_model() -> str:
    model = ROOT / "models" / "time-locked-precedent.gnn.md"
    model_digest = digest(model.read_bytes())
    binding = json.loads(model.with_name("time-locked-precedent.binding.json").read_bytes())
    if binding["source_sha256"] != model_digest or binding["runtime"] != BINDING:
        raise ValueError("Historical model source and runtime binding differ")
    return model_digest


def policy_trace(
    policy: str, snapshot: Snapshot, terms: tuple[str, ...], court: str, cutoff: str, budget: int,
) -> dict:
    candidates = snapshot.candidates(terms)
    reads: list[Reading] = []
    events = []
    while True:
        view = View(terms, court, cutoff, candidates, tuple(reads), budget - len(reads))
        decision = choose(policy, view)
        event = {"pre_action": asdict(view), "decision": asdict(decision), "cost": 0}
        events.append(event)
        if decision.candidate is None:
            terminal = "budget_exhausted" if view.reads_left == 0 else "candidates_exhausted"
            return {"policy": policy, "events": events, "terminal": terminal}
        reading = snapshot.read(decision.candidate)
        reads.append(reading)
        event.update({"cost": 1, "observation": asdict(reading)})


def simulate(config_path: Path, seed: int, execution: dict | None = None) -> tuple[dict, dict]:
    raw = config_path.read_bytes()
    config = json.loads(raw)
    budget = config["read_budget"]
    if config["schema"] != "gnn-precedent/experiment-v1" or budget not in (3, 10):
        raise ValueError("Expected a v1 three- or ten-read configuration")
    model_hash = check_model()
    opinions, edges, corpus_hash = load_corpus([config_path.parent / name for name in config["corpora"]])
    queries = config["queries"]
    if not queries or len({query["id"] for query in queries}) != len(queries):
        raise ValueError("A nonempty set of distinct query IDs is required")
    random.Random(seed).shuffle(queries)
    cache = SnapshotCache()
    public_cases = []
    audits = []
    for query in queries:
        source = opinions[query["source"]]
        cutoff = query["cutoff"]
        if cutoff > source.decision:
            raise ValueError("Query cutoff after source decision")
        snapshot = cache.build(opinions, edges, cutoff)
        terms = strip_citations(query["text"], tuple(query["aliases"]))
        truth = hidden_truth(source.id, edges, snapshot)
        traces = []
        scores = []
        for policy in POLICIES:
            trace = policy_trace(policy, snapshot, terms, source.court, cutoff, budget)
            traces.append(trace)
            order = [event["decision"]["candidate"] for event in trace["events"] if event["cost"]]
            scores.append({"policy": policy, **outcome(truth, order)})
        public_cases.append({
            "query": query["id"], "cutoff": cutoff, "snapshot_sha256": snapshot.hash,
            "candidate_count": len(snapshot.opinions), "policies": traces,
        })
        audits.append({
            "query": query["id"], "snapshot_sha256": snapshot.hash, **asdict(truth),
            "eligible_metadata": [{
                "id": item.id, "published": item.published, "incoming": snapshot.incoming.get(item.id, 0),
            } for item in snapshot.opinions.values()],
            "frozen_snapshot": json.loads(snapshot.audit_payload),
            "reported_outcomes": scores,
        })
    public = {
        "schema": "gnn-precedent/public-v1", "seed": seed, "config_sha256": digest(raw),
        "model_sha256": model_hash, "corpus_sha256": corpus_hash, "read_budget": budget,
        "time_unit": "ISO calendar day", "cost_unit": "document read", "queries": public_cases,
    }
    evaluator = {
        "schema": "gnn-precedent/evaluator-v1", "public_sha256": digest(encode(public)),
        "opinion_count": len(opinions), "court_count": len({item.court for item in opinions.values()}),
        "topic_count": len({item.topic for item in opinions.values()}),
        "query_count": len(queries), "snapshot_count": len(cache.entries), "queries": audits,
    }
    public["execution"] = execution or {}
    return public, evaluator
