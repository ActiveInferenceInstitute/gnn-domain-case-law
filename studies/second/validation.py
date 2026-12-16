"""Fictional dated archives and an exact prefix reliability calculation."""
from itertools import product
from math import prod
from random import Random


def generate(seed, p):
    rng = Random(seed)
    scope = rng.randrange(p["scopes"])
    rules, notices = [], []
    for s in range(p["scopes"]):
        n = p["rules"]-1
        dates = [0] + [2*i+j for i,j in enumerate(rng.choices((0, 1), k=n), 1)]
        delays = rng.choices(range(p["lag"]+1), k=n)
        late = rng.choices((True, False), (p["withheld_rate"], 1-p["withheld_rate"]), k=n)
        for i, date in enumerate(dates):
            name = f"S{s}R{i}"
            if i:
                notices.append(dict(previous=rules[-1]["key"], successor=name,
                                    effective=date+delays[i-1], released=p["cutoff"]+1 if late[i-1] else date))
            rules.append(dict(key=name, series=s, published=date))
    return dict(scope=scope, rules=rules, notices=notices)


def score(world, decision, p):
    current = f"S{world['scope']}R0"
    visible = {row["key"] for row in world["rules"]
               if row["series"] == world["scope"] and row["published"] < p["cutoff"]}
    if decision["selected"] not in visible:
        raise ValueError("selected invisible rule")
    transitions = {row["previous"]: row["successor"] for row in world["notices"]
                   if row["effective"] < p["cutoff"] and row["successor"] in visible}
    visited = set()
    while current in transitions:
        if current in visited:
            raise ValueError("invalid cycle")
        visited.add(current)
        current = transitions[current]
    miss = int(current != decision["selected"])
    return dict(recovery=miss, score=miss*p["wrong_penalty"], effective_changes=len(visited))


def _exact(p):
    # Each edge has four possible states, from unpublished to effective and disclosed.
    probabilities = []
    for v in range(1, p["rules"]):
        probs = [0.]*4
        for day, delay in product((2*v, 2*v+1), range(p["lag"]+1)):
            mass = .5/(p["lag"]+1)
            if day >= p["cutoff"]:
                probs[0] += mass
            elif day+delay >= p["cutoff"]:
                probs[1] += mass
            else:
                probs[2] += mass*p["withheld_rate"]
                probs[3] += mass*(1-p["withheld_rate"])
        probabilities.append(probs)
    total = modern = graph = 0.
    for states in product(range(4), repeat=len(probabilities)):
        mass = prod(probs[k] for probs, k in zip(probabilities, states))
        # Prefix length equals the first offset that fails the threshold.
        published, effective, known = [next((i for i, k in enumerate(states) if k < level),
                                             len(states)) for level in (1, 2, 3)]
        total += mass
        modern += mass*(published != effective)
        graph += mass*(known != effective)
    if abs(total-1) > 1e-10:
        raise ArithmeticError("prefix law")
    return modern, graph


def diagnostics(op):
    p = op.SPEC["parameters"]
    output = {}
    for lag, missing in product((0, 2, 4), (0., .12, .35)):
        recent, graph = _exact(p | dict(lag=lag, withheld_rate=missing))
        prefix = f"lag{lag}_missing{missing}_"
        output[prefix+"recency_error"] = recent
        output[prefix+"graph_error"] = graph
    return output
