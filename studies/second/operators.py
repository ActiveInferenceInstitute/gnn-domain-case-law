"""Historical validity with explicit fictional supersession effective dates."""

from random import Random

SPEC = dict(
    name="Historical validity under supersession",
    question="Can a time-aware supersession graph recover the operative fictional rule more reliably than recency?",
    unit="retrieval error with invalid-authority penalty", direction="min",
    baseline="latest_publication", proposal="effective_supersession",
    latent="operative_rule", observation="published_rule_notices", action="rule_selection",
    mechanism="Follow only released and effective successor edges in the query's fictional scope.",
    stress="Increase delayed effective dates and withhold some notices until after the query date.",
    recovery="Indicator that the selected rule differs from the operative rule.",
    limitation="One ordered lineage per scope and no ambiguity in authored supersession statements.",
    parameters=dict(scopes=3, rules=5, cutoff=10, lag=2, withheld_rate=0.12, wrong_penalty=2.0),
    settings=dict(development={}, mechanism=dict(lag=0, withheld_rate=0.0),
                  stress=dict(cutoff=9, lag=4, withheld_rate=0.35)),
)


def generate(seed, p):
    rng = Random(seed)
    scope = rng.randrange(p["scopes"])
    rules, notices = [], []
    for series in range(p["scopes"]):
        for version in range(p["rules"]):
            key = f"S{series}R{version}"
            published = 0 if version == 0 else 2 * version + rng.randrange(2)
            rules.append(dict(key=key, series=series, published=published))
            if version:
                effective = published + rng.randint(0, p["lag"])
                released = p["cutoff"] + 1 if rng.random() < p["withheld_rate"] else published
                notices.append(dict(previous=f"S{series}R{version - 1}", successor=key,
                                    effective=effective, released=released))
    # A withheld notice concerns an effective change known to the evaluator only.
    return dict(scope=scope, rules=rules, notices=notices)


def observe(world, p):
    cutoff = p["cutoff"]
    visible = [row.copy() for row in world["rules"] if row["published"] < cutoff]
    keys = {row["key"] for row in visible}
    notices = [row.copy() for row in world["notices"] if row["released"] < cutoff
               and row["previous"] in keys and row["successor"] in keys]
    return dict(rules=visible, notices=notices, scope=world["scope"])


def decide(obs, p, arm):
    in_scope = [row for row in obs["rules"] if row["series"] == obs["scope"]]
    if arm == "latest_publication":
        key = max(in_scope, key=lambda row: row["published"])["key"]
    else:
        successors = {row["previous"]: row["successor"] for row in obs["notices"]
                      if row["effective"] < p["cutoff"]}
        key = min(in_scope, key=lambda row: row["published"])["key"]
        while key in successors:
            key = successors[key]
    return dict(selected=key)


def score(world, decision, p):
    key = f"S{world['scope']}R0"
    applicable = {row["successor"]: row["effective"] for row in world["notices"]}
    # A scheduled successor requires the entire preceding chain to have taken effect.
    for rule in world["rules"]:
        if rule["series"] != world["scope"] or rule["key"] == key:
            continue
        if max(rule["published"], applicable[rule["key"]]) >= p["cutoff"]:
            break
        key = rule["key"]
    wrong = int(decision["selected"] != key)
    return dict(score=p["wrong_penalty"] * wrong, recovery=wrong)
