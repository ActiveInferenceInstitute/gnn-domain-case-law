"""Replay forced choices without model dependencies."""

import csv
import math
import sys
from pathlib import Path
from statistics import mean

from exploratory.notice_lm import FIELDS, digest, prompts


def read(path):
    groups = {}
    seen = {}
    with Path(path).open(encoding="utf-8", newline="") as f:
        table = csv.DictReader(f)
        if table.fieldnames != FIELDS:
            raise ValueError("Unexpected columns")
        for row, (i, swap, first, arm, prompt) in zip(table, prompts(), strict=True):
            key = (i, swap, first)
            if (
                None in row
                or None in row.values()
                or list(row.values())[:5] != [str(i), str(swap), str(first), arm, digest(prompt)]
            ):
                raise ValueError("Prompt mismatch")
            d = float(row["delta_A_B"])
            n = int(row["tokens"])
            if not math.isfinite(d) or d == 0 or not 0 < n <= 256:
                raise ValueError("Invalid or tied score")
            if seen.setdefault(prompt, (n, d)) != (n, d):
                raise ValueError("Conflicting scores for same input")
            groups.setdefault(key, {})[arm] = (int((d < 0) ^ bool(swap)), n, d if swap else -d)
    return groups


def report(groups):
    for arm, control in [
        ("effective", "placebo"),
        ("cutoff", "placebo10"),
        ("pending", "placebo11"),
    ]:
        truth = int(arm == "effective")
        rows = []
        changes = []
        for group in groups.values():
            (x, n, u), (y, m, v) = group[arm], group[control]
            if n != m:
                raise ValueError("Unmatched token counts")
            changes.append((u - v) * (1 if truth else -1))
            rows.append((x == truth, y == truth))
        print(
            arm,
            "correct, placebo correct, rescued, lost:",
            sum(a for a, b in rows),
            sum(b for a, b in rows),
            rows.count((True, False)),
            rows.count((False, True)),
            "mean correct-label margin shift",
            round(mean(changes), 5),
        )
    print(
        "Omitted successor choices / 12:",
        sum(g["omitted"][0] for k, g in groups.items() if not k[2]),
    )
    print(
        "All three dates correct / 24:",
        sum(
            (g["effective"][0], g["cutoff"][0], g["pending"][0]) == (1, 0, 0)
            for g in groups.values()
        ),
    )
    arms = ("effective", "cutoff", "pending")
    print(
        "Same semantic answer under label swap / 36:",
        sum(
            groups[i, 0, first][a][0] == groups[i, 1, first][a][0]
            for i, swap, first in groups
            if not swap
            for a in arms
        ),
    )
    print(
        "Same answer under notice repositioning / 36:",
        sum(
            groups[i, swap, 0][a][0] == groups[i, swap, 1][a][0]
            for i, swap, first in groups
            if not first
            for a in arms
        ),
    )
    # Exploratory sensitivity: cancel a constant preference for the token A.
    # This is an ensemble of two prompts, not a single model decision.
    for a in arms:
        margins = [
            (groups[i, 0, first][a][2] + groups[i, 1, first][a][2]) / 2
            for i, swap, first in groups
            if swap == 0
        ]
        print(
            a,
            "label-averaged correct, tied / 12:",
            sum((m if a == "effective" else -m) > 0 for m in margins),
            margins.count(0),
        )
    for swap in (0, 1):
        print(
            "Successor choices by label",
            "AB"[1 - swap],
            "/ 72:",
            sum(g[a][0] for k, g in groups.items() if k[1] == swap for a in g if a != "omitted"),
        )


if __name__ == "__main__":
    report(read(sys.argv[1]))
