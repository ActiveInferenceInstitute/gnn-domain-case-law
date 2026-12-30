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
        layout = report["layouts"]["qwen-1500"]
        self.assertEqual(
            layout["omitted to unrelated"]["transitions"],
            {
                "correct to correct": 5,
                "correct to unsupported": 11,
                "unsupported to unsupported": 2,
            },
        )
        self.assertEqual(layout["first to last"]["gained"], 8)
        for comparisons in report["layouts"].values():
            for matrix in comparisons.values():
                self.assertEqual(sum(matrix["transitions"].values()), 18)
                self.assertEqual(sum(matrix[k] for k in ("both", "neither", "gained", "lost")), 18)

    def test_resume_guards(self):
        import tempfile
        from pathlib import Path

        model = "qwen-1500"
        rows = (compare.ROOT / f"{model}.jsonl").read_text().splitlines(keepends=True)
        inventory = list(design.cases())[:28]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "part"
            path.write_text(rows[0])
            self.assertEqual(scale.validate_prefix(path, model, inventory), 1)
            for invalid in (
                rows[0].rstrip(),
                rows[28],
                "".join(rows[:29]),
                rows[0].replace('"stop"', '"failed"'),
            ):
                path.write_text(invalid)
                with self.assertRaises(ValueError):
                    scale.validate_prefix(path, model, inventory)
