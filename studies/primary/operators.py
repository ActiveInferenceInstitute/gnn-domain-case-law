"""Historical retrieval over multiple entirely fictional query families."""

from random import Random

FAMILIES = (
    (("moor", "berth"), ("filing", "hearing")),
    (("signal", "lantern"), ("map", "boundary")),
    (("lease", "pasture"), ("bridge", "toll")),
    (("mill", "waterwheel"), ("archive", "seal")),
    (("garden", "nursery"), ("rail", "depot")),
    (("harbor", "pilot"), ("treaty", "envoy")),
)

SPEC = dict(
    name="Time-locked retrieval across query families",
    question="Does query-family transfer from opened clues improve retrieval under ambiguous fictional vocabularies?",
    unit="net fictional citation credits per query", direction="max",
    baseline="family_term_rank", proposal="clue_replan",
    latent="target_issue", observation="dated_catalogue", action="read_schedule",
    mechanism="Re-rank eligible opinions using clues released by previous opens under the same reading budget.",
    stress="Expand query families and increase cross-issue lexical ambiguity and clue error.",
    recovery="Eligible authored citations that were left unread.",
    limitation="Fictional authorship labels encode a designed retrieval target with no legal interpretation.",
    parameters=dict(families=3, records_per_side=5, cutoff=9, read_budget=4, hit_reward=3,
                    ambiguity=0.24, clue_accuracy=0.84, assumed_accuracy=0.82),
    settings=dict(development={}, mechanism=dict(families=4, ambiguity=0.42),
                  stress=dict(families=6, cutoff=8, ambiguity=0.66, clue_accuracy=0.64)),
)


def generate(seed, p):
    rng = Random(seed)
    family = rng.randrange(p["families"])
    issue = rng.randrange(2)
    tokens = FAMILIES[family]
    query = [*tokens[0], tokens[1][0]] if issue == 0 else [*tokens[1], tokens[0][0]]
    if rng.random() < p["ambiguity"]:
        query = [tokens[0][0], tokens[1][0]]
    records = []
    for side in (0, 1):
        for index in range(p["records_per_side"]):
            # Some versions and even initial publications occur at or after cutoff.
            name = f"FC{side}{index}"
            day = rng.randint(1, p["cutoff"] + 2)
            rival = rng.random() < p["ambiguity"]
            words = [*tokens[side], tokens[1 - side][0] if rival else "record"]
            amendment = [*tokens[1 - side], "amendment"]
            clue = issue if rng.random() < p["clue_accuracy"] else 1 - issue
            relevant = rng.random() < (0.78 if side == issue else 0.14)
            records.append(dict(name=name, side=side, published=day, revision_day=day + 2,
                                original=words, revised=amendment, clue=clue, relevant=relevant))
    return dict(family=family, issue=issue, query=query, records=records)


def observe(world, p):
    catalogue = []
    for row in world["records"]:
        if row["published"] >= p["cutoff"]:
            continue
        words = row["revised"] if row["revision_day"] < p["cutoff"] else row["original"]
        catalogue.append(dict(name=row["name"], side=row["side"], words=words, clue_release=row["clue"]))
    return dict(query=world["query"], family=world["family"], catalogue=catalogue)


def decide(obs, p, arm):
    query = set(obs["query"])
    remaining = {row["name"]: row for row in obs["catalogue"]}
    vocab = FAMILIES[obs["family"]]
    overlap = [len(query.intersection(terms)) for terms in vocab]
    signal = overlap[1] - overlap[0]
    odds = 2.0 ** signal
    reads = []
    while remaining and len(reads) < p["read_budget"]:
        def rank(row):
            lexical = len(query.intersection(row["words"]))
            if arm == "family_term_rank":
                return lexical, row["name"]
            issue_probability = odds / (1 + odds) if row["side"] else 1 / (1 + odds)
            return 0.14 + 0.64 * issue_probability, lexical, row["name"]

        choice = max(remaining.values(), key=rank)
        name = choice["name"]
        reads.append(name)
        del remaining[name]
        if arm == "clue_replan":
            quality = p["assumed_accuracy"]
            odds *= quality / (1 - quality) if choice["clue_release"] else (1 - quality) / quality
    return dict(reads=reads)


def score(world, decision, p):
    eligible = {row["name"] for row in world["records"] if row["published"] < p["cutoff"] and row["relevant"]}
    found = len(eligible.intersection(decision["reads"]))
    return dict(score=p["hit_reward"] * found - len(decision["reads"]), recovery=len(eligible) - found)
