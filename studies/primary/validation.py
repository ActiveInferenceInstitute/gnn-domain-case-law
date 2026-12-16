"""Joint archive draw, publication budget audit and held-family transfer check."""
from collections import defaultdict
from itertools import product
from math import sqrt
from random import Random
from statistics import fmean, stdev


LEXICONS = tuple(tuple(tuple(part.split()) for part in line.split("/")) for line in (
    "moor berth/filing hearing", "signal lantern/map boundary", "lease pasture/bridge toll",
    "mill waterwheel/archive seal", "garden nursery/rail depot", "harbor pilot/treaty envoy"))


def _query(rng, p, family):
    issue = rng.getrandbits(1)
    vocab = LEXICONS[family]
    query = [*vocab[issue], vocab[1-issue][0]]
    if rng.random() < p["ambiguity"]:
        query = [pair[0] for pair in vocab]
    n = p["records_per_side"]
    dates = rng.choices(range(1, p["cutoff"]+3), k=2*n)
    rival = rng.choices((True, False), (p["ambiguity"], 1-p["ambiguity"]), k=2*n)
    clues = rng.choices((issue, 1-issue), (p["clue_accuracy"], 1-p["clue_accuracy"]), k=2*n)
    records = []
    for i, day in enumerate(dates):
        side, index = divmod(i, n)
        tokens, alt = vocab[side], vocab[1-side]
        records.append(dict(name=f"FC{side}{index}", side=side, published=day, revision_day=day+2,
                            original=[*tokens, alt[0] if rival[i] else "record"],
                            revised=[*alt, "amendment"], clue=clues[i],
                            relevant=rng.random() < (.78 if issue == side else .14)))
    return dict(family=family, issue=issue, query=query, records=records)


def generate(seed, p):
    rng = Random(seed)
    family = rng.randrange(p["families"])
    return _query(rng, p, family)


def score(world, decision, p):
    opened = set(decision["reads"])
    if len(opened) != len(decision["reads"]) or len(opened) > p["read_budget"]:
        raise ValueError("repeated or excessive opens")
    count = found = missed = 0
    for row in world["records"]:
        if row["published"] < p["cutoff"]:
            read = row["name"] in opened
            count += read
            if row["relevant"]:
                found += read
                missed += not read
    if count != len(opened):
        raise ValueError("opened unavailable record")
    return dict(score=found*(p["hit_reward"]-1)-(count-found),
                recovery=missed, hits=found, opens=count)


def _features(obs, row):
    # No family identities, raw words or released clues in the transferable table.
    q = set(obs["query"])
    words = row["words"]
    return (int("amendment" in words), len(q.intersection(words)), len(q))


def diagnostics(op):
    p = op.SPEC["parameters"] | dict(families=6)
    rng = Random(10031)
    counts = defaultdict(lambda: [1, 2])
    for family in range(4):
        for _ in range(64):
            w = _query(rng, p, family)
            obs = op.observe(w, p)
            labels = {r["name"]: r["relevant"] for r in w["records"]}
            for row in obs["catalogue"]:
                cell = counts[_features(obs, row)]
                cell[0] += labels[row["name"]]
                cell[1] += 1

    def learned(obs, row):
        y, n = counts.get(_features(obs, row), (1, 2))
        return y/n, row["name"]

    results = dict(training_families=4, test_families=2, training_queries=256, test_queries=128)
    tests = [_query(rng, p, family) for family in (4, 5) for _ in range(64)]
    for prefix in ("literal", "alias"):
        gains = defaultdict(list)
        for w in tests:
            obs = op.observe(w, p)
            if prefix == "alias":
                # Vocabulary drift affects document text only, leaving query wording unchanged.
                terms = LEXICONS[w["family"]]
                aliases = {pair[0]: f"alias_{i}" for i, pair in enumerate(terms)}
                for row in obs["catalogue"]:
                    row["words"] = [aliases.get(word, word) for word in row["words"]]
            picks = sorted(obs["catalogue"], key=lambda r: learned(obs, r), reverse=True)
            transferred = dict(reads=[row["name"] for row in picks[:p["read_budget"]]])
            lexical = op.decide(obs, p, op.SPEC["baseline"])
            prior = op.decide(obs, p | dict(assumed_accuracy=.5), op.SPEC["proposal"])
            dynamic = op.decide(obs, p, op.SPEC["proposal"])
            t, x, b, d = [score(w, arm, p)["score"] for arm in (transferred, lexical, prior, dynamic)]
            gains["transfer_over_overlap"].append(t-x)
            gains["prior_over_overlap"].append(b-x)
            gains["clue_over_prior"].append(d-b)
        for key, values in gains.items():
            results[f"{prefix}_{key}"] = fmean(values)
            results[f"{prefix}_{key}_se"] = stdev(values)/sqrt(len(values))
    return results
