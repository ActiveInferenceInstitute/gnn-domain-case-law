import json
import unittest
from itertools import combinations
from fractions import Fraction

from scripts.model_study import ROOT, build, random_recall, recompute


class ModelStudyTests(unittest.TestCase):
    def test_future_cutoff_cannot_expose_query_source(self):
        from unittest.mock import patch

        data = json.loads((ROOT / "fixtures/small.json").read_bytes())
        data["queries"][0]["cutoff"] = "2099-01-01"
        with patch("scripts.model_study.json.loads", return_value=data), patch(
            "scripts.model_study.load_corpus"
        ) as loader:
            from types import SimpleNamespace

            loader.return_value = ({data["queries"][0]["source"]: SimpleNamespace(decision="2000-01-01")}, [], "")
            with patch("scripts.model_study.SnapshotCache.build", side_effect=AssertionError("leak")):
                with self.assertRaisesRegex(ValueError, "cutoff after source"):
                    build()

    def test_random_baseline_by_exhaustion(self):
        for budget in range(7):
            sets = list(combinations(range(5), min(5, budget)))
            hits = sum(len(set(row) & {1, 3}) for row in sets)
            self.assertEqual(random_recall(5, budget), Fraction(hits, len(sets) * 2))

    def test_matched_erasures_and_denominators(self):
        data = build()
        self.assertEqual(len(data["queries"]), 5)
        for row in data["queries"]:
            self.assertEqual(len(row["trials"]), sum(len(list(combinations(set(row["terms"]), k))) for k in range(2)))
            for policy in ("lexical", "sequential"):
                for trial in row["trials"]:
                    reads = trial[policy]["order"]
                    self.assertEqual(len(set(reads)), min(3, row["candidates"]))
                    hits = set(reads).intersection(row["references"])
                    score = Fraction(len(hits), len(row["references"])) if row["references"] else None
                    self.assertEqual(trial[policy]["recall"], str(score) if score is not None else None)
        self.assertEqual(recompute(), (ROOT / "evidence/model-study.json").read_bytes())
