"""Independent hand examples for temporal retrieval and action costs."""

from itertools import accumulate
import unittest

from scripts.generative import (
    CUTOFF, P, SPEC, Version, as_of, generate, microcase, replay, select, world,
)
from src.gnn_precedent.snapshot import Opinion


class PrecedentGenerativeTests(unittest.TestCase):
    def test_future_opinion_is_never_resolved(self):
        self.assertEqual(as_of({}, (), (Version("future", CUTOFF, "text"),), CUTOFF),
                         as_of({}, (), (), CUTOFF))

    def test_known_posteriors_and_credit(self):
        got = microcase()
        self.assertAlmostEqual(got["issue_probability_after_clue"], 0.4 / (0.4 + 0.1))
        self.assertAlmostEqual(got["matched_follow_net_credits"], 4 * (0.8 * 0.85 + 0.2 * 0.15) - 1)
        self.assertEqual(got["cutoff_tokens_withheld"], 1)

    def test_strict_publication_and_revision_boundary(self):
        a = Opinion("a", "Mooring", "Lark", "2028-01-01", "2028-01-02", "moorings", "old")
        b = Opinion("b", "Permit", "Lark", "2028-01-03", CUTOFF, "permits", "today")
        start = (Version("a", "2028-02-05", "eligible"),)
        late = start + (Version("a", CUTOFF, "ineligible"), Version("a", "2028-03-01", "future"))
        clean = as_of({"a": a}, (), start, CUTOFF)
        mutated = as_of({"a": a, "b": b}, (), late, CUTOFF)
        self.assertEqual(clean.hash, mutated.hash)
        self.assertEqual(mutated.read("a").text, "eligible")
        self.assertEqual(set(mutated.opinions), {"a"})

    def test_disclosed_follow_is_cheaper_and_can_cross_stop_threshold(self):
        catalogue = {"a": {"group": 0, "published": "2028-01-02", "bm25": 2.0}}
        self.assertIsNone(select("adaptive_purchase", catalogue, {}, set(), 2, (0.45, 0.55)))
        got = select("adaptive_purchase", catalogue, {"a": "b"}, {"b"}, 1, (0.45, 0.55))
        self.assertEqual(got, {"operation": "follow", "candidate": "a", "source": "b", "cost": 1})

    def test_first_action_cannot_access_unread_clues(self):
        snapshot, _, _, clues = generate(1000, SPEC["development"])
        inverted = {key: 1 - clue for key, clue in clues.items()}
        trace_a, _, _ = replay(snapshot, "adaptive_purchase", clues)
        trace_b, _, _ = replay(snapshot, "adaptive_purchase", inverted)
        fields = ("operation", "candidate", "source", "cost", "belief_before")
        self.assertEqual(tuple(trace_a[0][f] for f in fields), tuple(trace_b[0][f] for f in fields))
        self.assertNotEqual(trace_a[0]["observed_clue"], trace_b[0]["observed_clue"])
        self.assertNotEqual(trace_a[1]["belief_before"], trace_b[1]["belief_before"])

    def test_trace_and_credits(self):
        row = world(50002, SPEC["heldout"])
        labels = set(row["truth"]["eligible_references"])
        for arm, steps in row["public"]["arms"].items():
            self.assertEqual(steps[-1]["operation"], "stop")
            opened = {}
            for step in steps[:-1]:
                self.assertNotIn(step["candidate"], opened)
                if step["operation"] == "follow":
                    self.assertIn(step["candidate"], opened[step["source"]])
                opened[step["candidate"]] = step["observed_links"]
            spending = list(accumulate((step["cost"] for step in steps[:-1]), initial=0))
            self.assertLessEqual(spending[-1], P["budget"])
            self.assertEqual(row["scores"][arm], 4 * len(labels & opened.keys()) - spending[-1])
            self.assertEqual(row["recovery"][arm], len(labels - opened.keys()))
