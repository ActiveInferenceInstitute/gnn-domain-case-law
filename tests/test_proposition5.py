"""Independent boundary expectations and observable-information checks."""

import shutil
import subprocess
import unittest
from itertools import product
from pathlib import Path

from exploratory.proposition5 import fixture, matrix, probe
from studies.second import operators


class MatchedNoticeTests(unittest.TestCase):
    def test_strict_boundaries(self):
        for t, penalty in product((3, 10, 57), (0.5, 2, 7)):
            for e, r, noise in product(range(t - 1, t + 2), range(t - 1, t + 2), (False, True)):
                with self.subTest(t=t, e=e, r=r, noise=noise, penalty=penalty):
                    row = probe(e, r, noise, t, penalty)
                    self.assertEqual(row["visible"], int(r < t) + noise)
                    self.assertEqual(row["target"], int(e < t))
                    self.assertEqual(row["latest_publication"], 1)
                    self.assertEqual(row["effective_supersession"], int(max(e, r) < t))
                    self.assertEqual(row["latest_publication_loss"], penalty if e >= t else 0)
                    hidden = e < t <= r
                    self.assertEqual(row["effective_supersession_loss"], penalty if hidden else 0)
                    expected = penalty if e >= t else (-penalty if hidden else 0)
                    self.assertEqual(row["gain"], expected)

    def test_no_leakage(self):
        def view(e, r, noise=False):
            return operators.observe(fixture(e, r, noise), {"cutoff": 10})

        for noise in (False, True):
            self.assertEqual(view(9, 10, noise), view(11, 11, noise))
            self.assertNotEqual(view(9, 9, noise), view(11, 9, noise))
        signal, placebo = view(9, 9), view(9, 10, True)
        self.assertEqual(signal["rules"], placebo["rules"])
        self.assertEqual(len(signal["notices"]), len(placebo["notices"]))
        self.assertEqual(signal["notices"][0]["successor"], "S0R1")
        self.assertEqual(placebo["notices"][0]["successor"], "S1R1")

    def test_design(self):
        rows = list(matrix())
        self.assertEqual(len(rows), 18)
        self.assertEqual([r["gain"] for r in rows], [0] * 2 + [-2] * 4 + [2] * 12)
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                probe(9, 9, penalty=bad)

    @unittest.skipUnless(shutil.which("lean"), "Lean unavailable")
    def test_lean_agreement(self):
        source = Path(__file__).resolve().parents[1] / "formal" / "MatchedNotice.lean"
        checks = [source.read_text(encoding="utf-8")]
        for row in matrix():
            dates = f"{row['effective']} {row['released']} 10"
            latest = str(bool(row["latest_publication_loss"])).lower()
            chain = str(bool(row["effective_supersession_loss"])).lower()
            checks.append(f"#guard MatchedNotice.errors {dates} == ({latest}, {chain})")
            checks.append(f"#guard MatchedNotice.gain {dates} 2 == ({row['gain']})")
        result = subprocess.run(
            ["lean", "--stdin"],
            input="\n".join(checks),
            text=True,
            capture_output=True,
            check=False,
            timeout=90,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
