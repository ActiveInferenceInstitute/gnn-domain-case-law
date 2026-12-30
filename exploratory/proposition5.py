"""Matched, synthetic one-edge probes of the unchanged Study II operators."""

import csv
import sys
from itertools import product

from studies.second import operators

CUTOFF = 10
ARMS = ("latest_publication", "effective_supersession")


def fixture(effective, released, placebo=False, cutoff=CUTOFF):
    """Both scopes have fixed visible texts. Only scope zero is queried."""
    if cutoff < 3 or min(effective, released) < 1:
        raise ValueError("Both successors must be published before observation or effect")
    rules = [
        {"key": f"S{s}R{v}", "series": s, "published": v} for s, v in product(range(2), repeat=2)
    ]
    notices = [
        {"previous": "S0R0", "successor": "S0R1", "effective": effective, "released": released},
        {
            "previous": "S1R0",
            "successor": "S1R1",
            "effective": cutoff - 1,
            "released": cutoff - 1 if placebo else cutoff + 1,
        },
    ]
    return {"scope": 0, "rules": rules, "notices": notices}


def probe(effective, released, placebo=False, cutoff=CUTOFF, penalty=2):
    if penalty <= 0:
        raise ValueError("Proposition 5 requires a positive penalty")
    world = fixture(effective, released, placebo, cutoff)
    params = {"cutoff": cutoff, "wrong_penalty": penalty}
    view = operators.observe(world, params)
    row = {
        "effective": effective,
        "released": released,
        "placebo": int(placebo),
        "visible": len(view["notices"]),
        "target": int(effective < cutoff),
    }
    for policy in ARMS:
        action = operators.decide(view, params, policy)
        result = operators.score(world, action, params)
        row[policy] = ("S0R0", "S0R1").index(action["selected"])
        row[policy + "_loss"] = result["score"]
    row["gain"] = row["latest_publication_loss"] - row["effective_supersession_loss"]
    return row


def matrix():
    dates = range(CUTOFF - 1, CUTOFF + 2)
    for e, r, noise in product(dates, dates, (False, True)):
        yield probe(e, r, noise)


if __name__ == "__main__":
    rows = list(matrix())
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
