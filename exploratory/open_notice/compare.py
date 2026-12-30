"""Paired comparisons by family with equal prompt weighting and no independence assumption."""

import json
from collections import Counter
from pathlib import Path

from exploratory.open_notice.score import score, summary

ROOT = Path(__file__).parent
PAIRS = (("qwen-500", "qwen-1500"), ("smol-360", "smol-1700"), ("smol-135", "smol-1700"))


def paired(left, right):
    if left.keys() != right.keys() or any(left[k][0] != right[k][0] for k in left):
        raise ValueError("Unmatched cases")
    result = {}
    for kind in ("visible", "missing"):
        subset = [k for k in left if left[k][0] == kind]
        pairs = [(left[k][1] == "correct", right[k][1] == "correct") for k in subset]
        result[kind] = {
            "gained": pairs.count((False, True)),
            "lost": pairs.count((True, False)),
            "both": pairs.count((True, True)),
            "neither": pairs.count((False, False)),
        }
        result[kind]["item_deltas"] = [
            sum(
                int(right[k][1] == "correct") - int(left[k][1] == "correct")
                for k in subset
                if k.split("/")[0] == str(i)
            )
            for i in range(6)
        ]
    return result


def layouts(rows):
    comparisons = {}
    for a, b in (("first", "last"), ("omitted", "unrelated")):
        pairs = [
            (rows[f"{i}/{d}/{a}"][1], rows[f"{i}/{d}/{b}"][1]) for i in range(6) for d in (-1, 0, 1)
        ]
        comparisons[f"{a} to {b}"] = {
            "gained": sum(x != "correct" and y == "correct" for x, y in pairs),
            "lost": sum(x == "correct" and y != "correct" for x, y in pairs),
            "both": pairs.count(("correct", "correct")),
            "neither": sum(x != "correct" and y != "correct" for x, y in pairs),
            "transitions": dict(Counter(f"{x} to {y}" for x, y in pairs)),
        }
    return comparisons


def report(sentence=False):
    models = sorted({m for pair in PAIRS for m in pair})
    data = {m: score(ROOT / f"{m}.jsonl", m, sentence=sentence) for m in models}
    return {
        "models": {m: summary(d) for m, d in data.items()},
        "layouts": {m: layouts(d) for m, d in data.items()},
        "contrasts": {f"{a} to {b}": paired(data[a], data[b]) for a, b in PAIRS},
    }


if __name__ == "__main__":
    print(json.dumps({"strict": report(), "sentence": report(True)}, indent=2, sort_keys=True))
