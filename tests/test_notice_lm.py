"""Offline regressions for the matched notice pilot. No inference dependency."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

from exploratory.notice_lm import FIELDS, digest, prompts
from exploratory.score_notice import read, report


class PilotTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "scores.csv"
        self.rows = [[i, s, f, a, digest(p), 100, 1] for i, s, f, a, p in prompts()]

    def replay(self):
        with self.path.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(FIELDS)
            w.writerows(self.rows)
        return read(self.path)

    def test_match(self):
        self.assertEqual(len(self.rows), 168)
        self.assertEqual(len({r[4] for r in self.rows}), 156)
        for _i, _s, _f, arm, p in prompts():
            if arm == "omitted":
                self.assertNotIn("takes effect", p)
            if arm.startswith("placebo"):
                self.assertIn("Zone Y revision", p)
                self.assertNotIn("Zone X revision", p)

    def test_letter_bias(self):
        groups = self.replay()
        for (_, swap, _), g in groups.items():
            self.assertEqual(g["effective"][0], swap)
            self.assertEqual(g["effective"][2], 1 if swap else -1)

    def test_cutoff_and_counterbalance(self):
        for r in self.rows:
            r[-1] = 1 if r[1] == (r[3] == "effective") else -1
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(self.replay())
        self.assertIn("All three dates correct / 24: 24", buf.getvalue())
        self.assertIn("Same semantic answer under label swap / 36: 36", buf.getvalue())

    def test_reject_invalid(self):
        for index, value in ((4, "bad"), (6, 0), (6, "nan"), (6, "inf"), (5, 257)):
            orig = self.rows[0][index]
            self.rows[0][index] = value
            with self.assertRaises(ValueError):
                self.replay()
            self.rows[0][index] = orig
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.replay()

    def test_mismatch(self):
        self.rows[1][5] += 1
        with self.assertRaisesRegex(ValueError, "Unmatched"):
            report(self.replay())

    def test_duplicate(self):
        self.rows[7][-1] = -1
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            self.replay()

    def test_committed_pilot(self):
        root = Path(__file__).resolve().parents[1] / "exploratory"
        for mode in ("fresh", "reuse"):
            records = read(root / f"notice-{mode}.csv")
            self.assertEqual(len(records), 24)
            with contextlib.redirect_stdout(io.StringIO()):
                report(records)

    def test_live_readout_contract(self):
        from types import SimpleNamespace

        from exploratory.notice_lm import margin

        # The high-level scores array is empty in final-token mode.
        fake = SimpleNamespace(
            tokenize=lambda data, **kwargs: list(data),
            eval=lambda tokens: self.assertEqual(tokens, list(b"test")),
            _ctx=SimpleNamespace(get_logits=lambda: {65: 2.0, 66: 3.5}),
        )
        self.assertEqual(margin(fake, "test", False), (4, -1.5))
        self.assertEqual(fake.n_tokens, 0)
