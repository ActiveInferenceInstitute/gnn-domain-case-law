"""Create a blinded worksheet or reconcile two independent, completed copies."""

import argparse
import csv
import hashlib
import sys
from pathlib import Path

from exploratory.open_notice.design import cases
from exploratory.open_notice.score import keybook

HEADER = ["id", "evidence", "answer", "reason"]


def inventory():
    return {
        hashlib.sha256(text.encode()).hexdigest()[:16]: (key, text)
        for key, text in cases()
        if key.count("/") == 2
    }


def worksheet(out):
    w = csv.writer(out, lineterminator="\n")
    w.writerow(HEADER)
    for token, (_, text) in sorted(inventory().items()):
        w.writerow([token, text, "", ""])


def parse(path):
    expected = inventory()
    votes = {}
    with path.open(encoding="utf8", newline="") as f:
        reader = csv.reader(f)
        if next(reader, []) != HEADER:
            raise ValueError("Header mismatch")
        for token, text, answer, reason in reader:
            if token not in expected or token in votes or expected[token][1] != text:
                raise ValueError("Changed or duplicate evidence")
            if not answer.strip() or not reason.strip():
                raise ValueError("Incomplete review")
            votes[token] = answer.strip().lower()
    if set(votes) != set(expected):
        raise ValueError("Missing cases")
    return votes


def reconcile(a, b):
    if a.samefile(b):
        raise ValueError("Two separate reviews required")
    left, right = parse(a), parse(b)
    oracle = {k: truth for k, _, truth, _, _ in keybook()}
    return [
        token
        for token, (key, _) in inventory().items()
        if not left[token] == right[token] == oracle[key]
    ]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("reviews", nargs="*", type=Path)
    files = p.parse_args().reviews
    if not files:
        worksheet(sys.stdout)
    elif len(files) == 2:
        conflicts = reconcile(*files)
        print("Disputed cases:", conflicts)
        sys.exit(bool(conflicts))
    else:
        p.error("Supply zero or two files")
