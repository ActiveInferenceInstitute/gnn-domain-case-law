"""Blinded key generation and dependency-free inventory/answer checks."""

import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

from exploratory.open_notice.design import EPOCHS, MODELS, cases
from exploratory.open_notice.generate import render


def adjudicate(i, text):
    """Read the presented record independently of the arm and offset."""
    if text.startswith("Repeat exactly"):
        return text.split()[-1], "copy", ()
    if text.startswith("Archive"):
        return "unknown", "unknown", ()
    words = re.findall(r"requir(?:es|ing) (\w+)\.", text)
    day = date.fromisoformat(re.search(r"Query date: ([\d-]+)", text)[1])
    query = (day - date(1900, 1, 1)).days * 86400
    active = EPOCHS[i] < query
    starts = re.findall(r"North revision starts ([\d-]+)", text)
    if not starts:
        return "unknown", "missing", words
    if (
        len(starts) != 1
        or (date.fromisoformat(starts[0]) - date(1900, 1, 1)).days * 86400 != EPOCHS[i]
    ):
        raise ValueError("Invalid evidence")
    return words[int(active)], "visible", words


def keybook():
    for key, text in cases():
        parts = key.split("/")
        truth, kind, words = adjudicate(int(parts[0]), text)
        if len(parts) == 3:
            # Second check uses a literal relative-day decision table.
            expected = (
                "unknown"
                if parts[-1] in ("omitted", "unrelated")
                else words[{"-1": 0, "0": 0, "1": 1}[parts[1]]]
            )
            if truth != expected:
                raise ValueError("Disputed key")
        yield key, hashlib.sha256(render(text).encode()).hexdigest(), truth, kind, words


def classify(raw, finish, truth, words):
    if finish != "stop":
        return "truncated"
    value = raw.strip().lower().removesuffix(".")
    if value == truth:
        return "correct"
    if value == "unknown":
        return "false_abstention"
    if value in words:
        return "unsupported" if truth == "unknown" else "wrong"
    return "invalid"


def sentence_answer(raw):
    """Post-hoc diagnostic only. Never search arbitrary prose for a target."""
    sentence = re.fullmatch(r"North requires ([a-z]+)\.", raw.strip(), re.IGNORECASE)
    return sentence[1] if sentence else raw


def score(path, model, *, sentence=False):
    outcomes = {}
    with path.open(encoding="utf8") as handle:
        for line, (key, digest, truth, kind, words) in zip(handle, keybook(), strict=True):
            name, k, h, n, raw, end = json.loads(line)
            if (
                (name, k, h) != (model, key, digest)
                or type(n) != int
                or not 0 < n <= 248
                or end not in ("stop", "length")
            ):
                raise ValueError("Unexpected receipt")
            outcomes[k] = (
                kind,
                classify(sentence_answer(raw) if sentence else raw, end, truth, words),
            )
    return outcomes


def summary(data):
    counts = {
        kind: dict(Counter(v for k, v in data.values() if k == kind))
        for kind in ("visible", "missing", "copy", "unknown")
    }
    counts["correct_by_layout"] = {
        arm: sum(k.endswith("/" + arm) and v == "correct" for k, (_, v) in data.items())
        for arm in ("first", "last", "omitted", "unrelated")
    }
    counts["correct_by_day"] = {
        str(d): sum(
            data[f"{i}/{d}/{a}"][1] == "correct" for i in range(6) for a in ("first", "last")
        )
        for d in (-1, 0, 1)
    }
    counts["sequences"] = sum(
        all(data[f"{i}/{d}/{a}"][1] == "correct" for d in (-1, 0, 1))
        for i in range(6)
        for a in ("first", "last")
    )
    return counts


if __name__ == "__main__":
    for name in MODELS:
        for sentence in (False, True):
            path = Path(__file__).with_name(name + ".jsonl")
            print(
                name,
                "sentence" if sentence else "strict",
                json.dumps(summary(score(path, name, sentence=sentence)), sort_keys=True),
            )
