"""Purchase reads of versioned fictional opinions under a historical cutoff."""

from collections import Counter
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import fsum, log1p

from gnn_research.probability import posterior
from gnn_research.runtime import rng
from src.gnn_precedent.snapshot import Edge, Opinion, SnapshotCache, words

SPEC = {
    "question": "When do the clues and links obtained from a historical read justify a second read?",
    "finding": "Budget-matched historical retrieval separates static term ranking, cheaper citation following, and adaptation.",
    "limitation": "Fictional authored citations and a two-topic clue model measure coverage and purchasing behavior, not authority or relevance.",
    "unit": "net retrieval credits per query",
    "baseline": "historical_bm25",
    "proposal": "adaptive_purchase",
    "direction": "max",
    "development": "starter_archive",
    "heldout": "expanded_archive",
    "roles": {
        "issue": "HiddenState", "clue": "Observation", "operation": "Action", "cutoff": "Time",
        "prior": "Prior",
    },
    "parameters": {
        "starter_documents": 10, "expanded_documents": 14, "budget": 7,
        "open_cost": 2, "follow_cost": 1, "hit_reward": 4, "clue_accuracy": 0.8,
        "heldout_clue_accuracy": 0.72, "match_probability": 0.85, "other_probability": 0.15,
        "issue_prior": 0.55,
    },
}
P = SPEC["parameters"]
CUTOFF = "2028-02-15"
GROUPS = ("Mooring", "Permit")
QUERY = words("mooring clearance permit notice")
CONDITIONS = {
    "starter_archive": (P["starter_documents"], P["clue_accuracy"]),
    "expanded_archive": (P["expanded_documents"], P["heldout_clue_accuracy"]),
}
POLICIES = ("historical_bm25", "fixed_purchase", "adaptive_purchase")


@dataclass(frozen=True)
class Version:
    opinion: str
    available: str
    text: str


def as_of(opinions, edges, revisions, cutoff):
    """Project both publication and text revision through the same strict cutoff."""
    latest = {}
    for version in sorted(revisions, key=lambda item: (item.available, item.opinion)):
        if version.available >= cutoff:
            continue
        opinion = opinions[version.opinion]
        if opinion.published is not None and opinion.published <= version.available < cutoff:
            previous = latest.get(version.opinion)
            if previous is not None and previous.available == version.available:
                raise ValueError("Ambiguous same-day opinion revisions")
            latest[version.opinion] = version
    indexed = {
        key: replace(opinion, text=latest[key].text) if key in latest else opinion
        for key, opinion in opinions.items()
    }
    return SnapshotCache().build(indexed, tuple(edges), cutoff)


def index_scores(snapshot, query):
    documents = {key: Counter(words(row.text)) for key, row in snapshot.opinions.items()}
    if not documents:
        return {}
    length = {key: token_count.total() for key, token_count in documents.items()}
    average = sum(length.values()) / len(documents) or 1
    frequency = {term: sum(term in doc for doc in documents.values()) for term in sorted(set(query))}
    result = {}
    for key, doc in documents.items():
        normalizer = 1.2 * (0.25 + 0.75 * length[key] / average)
        result[key] = fsum(
            log1p((len(documents) - count + 0.5) / (count + 0.5))
            * 2.2 * doc[term] / (doc[term] + normalizer)
            for term, count in frequency.items()
        )
    return result


def generate(seed, scenario):
    size, clue_accuracy = CONDITIONS[scenario]
    issue = int(rng(seed, "issue").random() >= P["issue_prior"])
    opinions, labels, clues = {}, set(), {}
    edges, revisions = [], []
    for i in range(size + 1):
        key = f"FC-{i + 1:02}"
        group = i % 2
        published = (date(2028, 1, 1) + timedelta(days=i)).isoformat() if i < size else CUTOFF
        technical = ("mooring", "clearance", "berth", "chain") if group == 0 else (
            "permit", "notice", "filing", "hearing",
        )
        sample = rng(seed, "catalogue", key)
        text = " ".join(sample.choices(technical, k=6) + sample.choices(QUERY, k=2))
        opinions[key] = Opinion(
            id=key, title=f"{GROUPS[group]} opinion {i + 1}", court="Lark" if i % 3 else "Mica",
            decision=published, published=published, topic="moorings" if group == 0 else "permits",
            text=text,
        )
        hit_probability = P["match_probability"] if group == issue else P["other_probability"]
        if rng(seed, "authored_citations", key).random() < hit_probability:
            labels.add(key)
        right = rng(seed, "document_clue", key).random() < clue_accuracy
        clues[key] = issue if right else 1 - issue
        if i > 0:
            targets = rng(seed, "links", key).sample(range(i), min(2, i))
            edges.extend(Edge(key, f"FC-{target + 1:02}", published) for target in targets)
        if i % 4 == 0 and i < size:
            revisions.extend((
                Version(key, "2028-02-01", text + " hearing record"),
                Version(key, CUTOFF, "notice permit mooring clearance " * 8),
            ))
    snapshot = as_of(opinions, edges, revisions, CUTOFF)
    return snapshot, issue, labels.intersection(snapshot.opinions), clues


def update_issue(belief, clue):
    accuracy = P["clue_accuracy"]
    return posterior(belief, (accuracy, 1 - accuracy) if clue == 0 else (1 - accuracy, accuracy))


def expected_net(belief, group, cost):
    hit = belief[group] * P["match_probability"] + belief[1 - group] * P["other_probability"]
    return P["hit_reward"] * hit - cost


def select(policy, catalogue, links, visited, remaining, belief):
    feasible = []
    for key, item in catalogue.items():
        if key in visited:
            continue
        source = links.get(key)
        cost = P["follow_cost"] if source else P["open_cost"]
        if cost > remaining:
            continue
        net = expected_net(belief, item["group"], cost)
        priority = item["bm25"] if policy == "historical_bm25" else net
        feasible.append((priority, item["published"], key, source, cost, net))
    if not feasible:
        return None
    _, _, key, source, cost, net = max(feasible)
    if policy != "historical_bm25" and net <= 0:
        return None
    return {"operation": "follow" if source else "read", "candidate": key, "source": source, "cost": cost}


def replay(snapshot, policy, clues, budget=P["budget"]):
    index = index_scores(snapshot, QUERY)
    catalogue = {
        key: {"group": GROUPS.index(item.title.split()[0]), "published": item.published, "bm25": index[key]}
        for key, item in snapshot.opinions.items()
    }
    remaining = budget
    visited, links, actions = set(), {}, []
    belief = (P["issue_prior"], 1 - P["issue_prior"])
    while True:
        decision = select(policy, catalogue, links, visited, remaining, belief)
        if decision is None:
            actions.append({"operation": "stop", "budget_before": remaining, "belief_before": belief})
            return actions, visited, budget - remaining
        key = decision["candidate"]
        seen = snapshot.read(key)
        observed = clues[key]
        actions.append({
            **decision, "budget_before": remaining, "belief_before": belief,
            "observed_clue": observed, "observed_links": seen.references,
        })
        visited.add(key)
        for target in seen.references:
            links.setdefault(target, key)
        remaining -= decision["cost"]
        if policy == "adaptive_purchase":
            belief = update_issue(belief, observed)


def world(seed, scenario):
    if scenario not in CONDITIONS:
        raise ValueError(f"Unknown archive scenario {scenario!r}")
    snapshot, issue, references, clues = generate(seed, scenario)
    plays = {policy: replay(snapshot, policy, clues) for policy in POLICIES}
    scores, recovery, truth = {}, {}, {}
    for policy, (_, opened, spent) in plays.items():
        hits = len(opened & references)
        scores[policy] = P["hit_reward"] * hits - spent
        recovery[policy] = len(references) - hits
        truth[policy] = {"hits": hits, "spent": spent, "recall": hits / len(references) if references else None}
    return {
        "scores": scores, "recovery": recovery,
        "public": {
            "snapshot": snapshot.hash, "cutoff": CUTOFF, "query_terms": QUERY,
            "arms": {policy: trace for policy, (trace, _, _) in plays.items()},
        },
        "truth": {"issue": issue, "eligible_references": sorted(references), "outcomes": truth},
    }


def microcase():
    belief = update_issue((0.5, 0.5), 0)
    opinion = Opinion("FC-01", "Mooring opinion", "Lark", "2028-01-01", "2028-01-02",
                      "moorings", "mooring clearance")
    historical = as_of(
        {opinion.id: opinion}, (),
        (Version(opinion.id, "2028-02-01", "mooring permit"),
         Version(opinion.id, CUTOFF, "judgment")), CUTOFF,
    )
    return {
        "issue_probability_after_clue": belief[0],
        "matched_follow_net_credits": expected_net(belief, 0, P["follow_cost"]),
        "cutoff_tokens_withheld": int("judgment" not in words(historical.opinions[opinion.id].text)),
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=SPEC["question"])
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument("--scenario", choices=(SPEC["development"], SPEC["heldout"]),
                        default=SPEC["development"])
    args = parser.parse_args()
    print(json.dumps(world(args.seed, args.scenario), indent=2, allow_nan=False))
