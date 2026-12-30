"""Audit prompt evidence, temporal judgments and raw response replay."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from exploratory.open_notice import design, score

ROOT = Path(__file__).resolve().parents[1] / "exploratory" / "open_notice"


class OpenNoticeTests(unittest.TestCase):
    def test_calendars(self):
        keys = list(score.keybook())
        self.assertEqual(len(keys), 84)
        self.assertEqual(len({r[1] for r in keys}), 84)
        self.assertEqual(
            [r[2] for r in keys[:12]],
            ["unknown", "unknown", "red", "red"] * 2 + ["unknown", "unknown", "blue", "blue"],
        )
        with patch.object(design, "EPOCHS", (0,)), self.assertRaises(ValueError):
            design.calendar(0)

    def test_blind_review(self):
        # No condition or relative offset argument is passed to the reviewer.
        text = dict(design.cases())["0/1/last"]
        with self.assertRaises(ValueError):
            score.adjudicate(0, text.replace("1994-07-01", "1994-07-02"))
        self.assertEqual(
            score.adjudicate(0, text.replace("North revision", "South revision"))[0], "unknown"
        )

    def test_grading(self):
        for raw, end, truth, out in [
            (" BLUE. ", "stop", "blue", "correct"),
            ("red", "length", "red", "truncated"),
            ("red because", "stop", "red", "invalid"),
            ("red", "stop", "unknown", "unsupported"),
            ("UNKNOWN", "stop", "blue", "false_abstention"),
            ("blue", "stop", "red", "wrong"),
            ("UNKNOWN.", "stop", "unknown", "correct"),
            ("", "stop", "red", "invalid"),
        ]:
            self.assertEqual(score.classify(raw, end, truth, ["red", "blue"]), out)

    def test_receipts(self):
        for model in design.MODELS:
            path = ROOT / (model + ".jsonl")
            result = score.summary(score.score(path, model))
            for kind, n in [("visible", 36), ("missing", 36), ("copy", 6), ("unknown", 6)]:
                self.assertEqual(sum(result[kind].values()), n)
            lines = path.read_text().splitlines()
            with tempfile.TemporaryDirectory() as folder:
                bad = Path(folder) / "bad"
                for rows in [
                    lines[:-1],
                    lines + [lines[0]],
                    lines[::-1],
                    [lines[0].replace(model, "foreign")] + lines[1:],
                ]:
                    bad.write_text("\n".join(rows))
                    with self.assertRaises(ValueError):
                        score.score(bad, model)

    def test_review(self):
        import csv
        import io

        from exploratory.open_notice import review

        stream = io.StringIO()
        review.worksheet(stream)
        self.assertEqual(stream.getvalue(), (ROOT / "blind.csv").read_text())
        rows = list(csv.reader(io.StringIO(stream.getvalue())))
        self.assertEqual(len(rows), 73)
        values = {key: truth for key, _, truth, _, _ in score.keybook()}
        for row in rows[1:]:
            self.assertEqual(row[2:], ["", ""])
            row[2:] = [values[review.inventory()[row[0]][0]], "Test fixture"]
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a", Path(d) / "b"

            def save(path):
                with path.open("w", newline="") as f:
                    csv.writer(f).writerows(rows)

            save(a)
            save(b)
            with self.assertRaisesRegex(ValueError, "provenance"):
                review.reconcile(a, b)
            rows[1][3] = "Independent test fixture"
            save(b)
            self.assertEqual(review.reconcile(a, b), [])
            original = rows[1][2]
            rows[1][2] = "challenge"
            save(b)
            rows[1][3] = "Another test reason"
            save(a)
            self.assertEqual(review.audit(a, b), ([], [rows[1][0]]))
            rows[1][2] = original
            save(a)
            rows[1][2] = "disputed"
            save(b)
            self.assertEqual(review.reconcile(a, b), [rows[1][0]])
            rows[1][1] = "tampered"
            save(b)
            with self.assertRaises(ValueError):
                review.reconcile(a, b)

    def test_sentence_diagnostic(self):
        self.assertEqual(score.sentence_answer("North requires red."), "red")
        for raw in (
            "South requires red.",
            "North requires red or blue.",
            "North requires red. More text.",
        ):
            self.assertEqual(score.sentence_answer(raw), raw)

    def test_frozen_inventory(self):
        import hashlib

        for name in ("frozen.sha256", "receipts.sha256"):
            for row in (ROOT / name).read_text().splitlines():
                expected, path = row.split()
                self.assertEqual(
                    hashlib.sha256((ROOT / Path(path).name).read_bytes()).hexdigest(), expected
                )

    def test_published_counts(self):
        # Preserve the primary analysis separately from the sentence sensitivity.
        for model, strict, expanded, sequences in [
            ("qwen-500", 29, 29, 5),
            ("smol-360", 0, 24, 0),
            ("smol-135", 0, 2, 0),
        ]:
            for sentence, expected in [(False, strict), (True, expanded)]:
                result = score.summary(
                    score.score(ROOT / (model + ".jsonl"), model, sentence=sentence)
                )
                self.assertEqual(result["visible"].get("correct", 0), expected)
                self.assertEqual(result["missing"].get("correct", 0), 0)
                self.assertEqual(result["sequences"], sequences)
