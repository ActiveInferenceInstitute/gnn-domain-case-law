import json
import unittest
from pathlib import Path

from scripts.extension import recompute


class TimeLockedRankingTests(unittest.TestCase):
    def test_matched_pool_and_lookahead_arms(self):
        raw = recompute()
        evidence = json.loads(raw)
        for cohort in ("starter", "expanded"):
            for row in evidence[cohort]["queries"]:
                for rank in row["ranks"].values():
                    self.assertEqual(len(rank), min(row["budget"], len(row["candidate_ids"])))
                    self.assertEqual(len(set(rank)), len(rank))
                    self.assertTrue(set(rank).issubset(row["candidate_ids"]))
                for opinion in row["candidate_ids"]:
                    degrees = [row["incoming"][arm].get(opinion, 0) for arm in (
                        "graph", "graph_delayed", "graph_retrospective", "graph_label_inclusive"
                    )]
                    self.assertEqual(degrees, sorted(degrees))
        self.assertTrue(evidence["starter_contrasts"]["graph_label_inclusive"]["changed_orders"])
        self.assertEqual(raw, Path("evidence/extension.json").read_bytes())
