import json
import unittest
from fractions import Fraction

from scripts.robustness import ROOT, build, measure


class RetrievalFrontierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = build()

    def test_frontier_matches_pilot_at_established_budgets(self):
        pilot = json.loads((ROOT / "evidence" / "pilot.json").read_bytes())
        for cohort, budget in (("starter", 3), ("expanded", 10)):
            for policy, values in pilot[cohort]["summaries"].items():
                for metric, expected in values.items():
                    value = self.record[cohort]["summaries"][policy][budget][metric]
                    self.assertAlmostEqual(float(Fraction(value)), expected)

    def test_rare_reference_disagreement_and_undefined_query(self):
        starter = self.record["starter"]
        self.assertEqual(starter["summaries"]["lexical"][1]["rare_recall"], "3/4")
        self.assertEqual(starter["summaries"]["sequential"][1]["rare_recall"], "3/8")
        zero = next(query for query in starter["queries"] if query["query"] == "Q-zero")
        tail = zero["policies"]["lexical"][-1]
        self.assertEqual(len(tail["read_order"]), 1)
        self.assertEqual(tail["terminal"], "candidates_exhausted")
        self.assertIsNone(tail["recall"])
        self.assertEqual(measure(["old"], ["old"], []), {
            "recall": "1", "reciprocal_rank": "1", "rare_recall": None,
        })

    def test_last_missing_starter_reference_appears_at_read_four(self):
        wharf = next(query for query in self.record["starter"]["queries"] if query["query"] == "Q-wharf")
        for policy in ("lexical", "sequential"):
            history = wharf["policies"][policy]
            self.assertNotIn("FC-07", history[3]["read_order"])
            self.assertEqual(history[4]["read_order"][-1], "FC-07")
            self.assertEqual(history[4]["read_order"][:3], history[3]["read_order"])
