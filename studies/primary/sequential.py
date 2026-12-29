"""Dated catalogue and paid clue releases for new primary-study traces."""

from copy import deepcopy

from .operators import FAMILIES, SPEC


def observe(world, p):
    """Project the eligible edition of each opinion without opening it."""
    catalogue = []
    for row in world["records"]:
        if row["published"] < p["cutoff"]:
            edition = "revised" if row["revision_day"] < p["cutoff"] else "original"
            catalogue.append(dict(name=row["name"], side=row["side"], words=list(row[edition])))
    return dict(query=list(world["query"]), family=world["family"], catalogue=catalogue, opened=[])


def decide(obs, p, arm):
    """Select the next name using only clues from previous opens."""
    if len(obs["opened"]) >= min(len(obs["catalogue"]), p["read_budget"]):
        return None
    query = set(obs["query"])
    vocab = FAMILIES[obs["family"]]
    overlap = [len(query.intersection(terms)) for terms in vocab]
    odds = 2.0 ** (overlap[1] - overlap[0])
    opened = set()
    for name, clue in obs["opened"]:
        opened.add(name)
        if arm == "clue_replan":
            q = p["assumed_accuracy"]
            odds *= q / (1 - q) if clue else (1 - q) / q

    def rank(row):
        lexical = len(query.intersection(row["words"]))
        if arm == "family_term_rank":
            return lexical, row["name"]
        probability = odds / (1 + odds) if row["side"] else 1 / (1 + odds)
        return 0.14 + 0.64 * probability, lexical, row["name"]

    unread = (row for row in obs["catalogue"] if row["name"] not in opened)
    return max(unread, key=rank)["name"]


def play(world, p, arm):
    """Spend one read on an eligible, unopened record before releasing its clue."""
    if arm not in (SPEC["baseline"], SPEC["proposal"]):
        raise ValueError("unknown arm")
    budget = p["read_budget"]
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid read budget")
    obs = observe(world, p)
    remaining = {row["name"]: row for row in world["records"] if row["published"] < p["cutoff"]}
    if len(remaining) != len(obs["catalogue"]):
        raise ValueError("ambiguous catalogue name")
    reads = []
    while remaining and len(reads) < budget:
        name = decide(deepcopy(obs), p.copy(), arm)
        if name not in remaining:
            raise ValueError("unavailable or repeated open")
        row = remaining.pop(name)
        reads.append(name)
        obs["opened"].append([name, row["clue"]])
    return obs, dict(reads=reads)
