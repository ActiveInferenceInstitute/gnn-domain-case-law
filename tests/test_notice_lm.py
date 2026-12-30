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

    def test_reported_outcomes(self):
        """Pin both raw receipts and the decision counts behind the paper trail."""
        import hashlib

        root = Path(__file__).resolve().parents[1] / "exploratory"
        for mode, checksum, count in [
            ("fresh", "6517f4a87c879da5ff5c1f6f4cc5f441ddcccc3d72f7019b5cec3e7cad2b9a41", 153),
            ("reuse", "1634c014f5720036473670222001708ba177106553f90911d71077b9491b1a22", 152),
        ]:
            path = root / f"notice-{mode}.csv"
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), checksum)
            with path.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            labels = {r["prompt_sha256"]: float(r["delta_A_B"]) > 0 for r in rows}
            self.assertEqual((len(labels), sum(labels.values())), (156, count))
            groups = read(path)
            for arm in ("effective", "cutoff", "pending"):
                self.assertEqual(sum(g[arm][0] for g in groups.values()), 12)
                for (_, swap, _), group in groups.items():
                    self.assertEqual(group[arm][0], swap)

    def test_trailing_and_reordered_rows(self):
        self.rows.append(self.rows[-1])
        with self.assertRaises(ValueError):
            self.replay()
        self.rows.pop()
        self.rows[0], self.rows[1] = self.rows[1], self.rows[0]
        with self.assertRaises(ValueError):
            self.replay()
