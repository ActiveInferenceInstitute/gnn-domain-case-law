"""The scale extension must preserve prompt identity and all failed answers."""

import hashlib
import json
import unittest

from exploratory.open_notice import compare, design, generate, scale
from exploratory.open_notice.score import score


class ScaleTests(unittest.TestCase):
    def test_receipts(self):
        self.assertFalse(scale.WEIGHTS.keys() & design.MODELS.keys())
        for name in scale.WEIGHTS:
            path = compare.ROOT / f"{name}.jsonl"
            rows = [json.loads(row) for row in path.read_text().splitlines()]
            self.assertEqual(len(rows), 84)
            for row, (key, text) in zip(rows, design.cases(), strict=True):
                self.assertEqual(
                    row[:3], [name, key, hashlib.sha256(generate.render(text).encode()).hexdigest()]
                )
            self.assertEqual(len(score(path, name)), 84)

    def test_balance(self):
        for sentence in (False, True):
            report = compare.report(sentence)
            self.assertEqual(len(report["models"]), 5)
            for a, b in compare.PAIRS:
                for kind in ("visible", "missing"):
                    pair = report["contrasts"][f"{a} to {b}"][kind]
                    self.assertEqual(
                        sum(pair[k] for k in ("both", "gained", "lost", "neither")), 36
                    )
                    delta = pair["gained"] - pair["lost"]
                    self.assertEqual(delta, sum(pair["item_deltas"]))
                    self.assertEqual(
                        delta,
                        report["models"][b][kind].get("correct", 0)
                        - report["models"][a][kind].get("correct", 0),
                    )

    def test_no_silent_unpairing(self):
        with self.assertRaises(ValueError):
            compare.paired({"x": ("visible", "wrong")}, {})
        with self.assertRaises(ValueError):
            compare.paired({"x": ("visible", "wrong")}, {"x": ("missing", "correct")})

    def test_fixed_artifacts(self):
        for line in (compare.ROOT / "scale.sha256").read_text().splitlines():
            expected, filename = line.split()
            path = compare.ROOT / filename.split("/")[-1]
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected)

    def test_results(self):
        report = compare.report()
        for name, visible, missing, sequences in [
            ("qwen-1500", 22, 21, 4),
            ("smol-1700", 17, 0, 0),
        ]:
            row = report["models"][name]
            self.assertEqual(row["visible"]["correct"], visible)
            self.assertEqual(row["missing"].get("correct", 0), missing)
            self.assertEqual(row["sequences"], sequences)
        self.assertEqual(
            report["layouts"]["qwen-1500"]["omitted to unrelated"],
            {"both": 5, "lost": 11, "gained": 0},
        )
        self.assertEqual(
            report["layouts"]["qwen-1500"]["first to last"], {"both": 7, "lost": 0, "gained": 8}
        )
