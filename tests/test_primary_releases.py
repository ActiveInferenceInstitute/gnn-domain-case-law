"""Check the dated catalogue, release order and per-arm input fingerprints."""

import unittest
from copy import deepcopy
from unittest.mock import patch

from examples.trace import primary_trace
from studies.primary import operators as op
from studies.primary import sequential as seq


class ClueReleases(unittest.TestCase):
    def setUp(self):
        self.p = op.SPEC["parameters"] | {"read_budget": 2}

        def record(name, side, published, revision_day):
            return dict(
                name=name,
                side=side,
                published=published,
                revision_day=revision_day,
                original=["moor"],
                revised=["filing"],
                clue=1,
                relevant=False,
            )

        self.world = dict(
            family=0,
            query=["moor", "filing"],
            records=[
                record("A", 0, 3, 9),
                record("B", 1, 3, 8),
                record("C", 0, 3, 10),
                record("D", 1, 9, 11),
            ],
        )

    def test_cutoff_and_no_pre_read_clues(self):
        obs = seq.observe(self.world, self.p)
        self.assertEqual(obs["opened"], [])
        self.assertEqual(
            obs["catalogue"],
            [
                dict(name="A", side=0, words=["moor"]),
                dict(name="B", side=1, words=["filing"]),
                dict(name="C", side=0, words=["moor"]),
            ],
        )
        trace = primary_trace(self.world, self.p)
        for result in trace["arms"].values():
            self.assertEqual(result["decision"], {"reads": ["C", "B"]})
            self.assertEqual(result["observation"]["opened"], [["C", 1], ["B", 1]])
        changed = deepcopy(self.world)
        changed["records"][0]["clue"] = 0
        changed["records"][3]["clue"] = 0
        self.assertEqual(seq.observe(changed, self.p), obs)
        self.assertEqual(primary_trace(changed, self.p), trace)
        del changed["records"][0]["clue"]
        self.assertEqual(primary_trace(changed, self.p), trace)

    def test_first_paid_clue_only_affects_later_ranking(self):
        before = primary_trace(self.world, self.p)["arms"]
        self.world["records"][2]["clue"] = 0
        with patch.object(seq, "decide", wraps=seq.decide) as decide:
            _, decision = seq.play(self.world, self.p, "clue_replan")
        self.assertEqual(decide.call_args_list[0].args[0]["opened"], [])
        self.assertEqual(decide.call_args_list[1].args[0]["opened"], [["C", 0]])
        self.assertEqual(decision["reads"], ["C", "A"])
        after = primary_trace(self.world, self.p)["arms"]
        self.assertNotEqual(before["clue_replan"]["inputs"], after["clue_replan"]["inputs"])
        self.assertEqual(before["family_term_rank"]["action"], after["family_term_rank"]["action"])

    def test_budget_eligibility_and_repeat_opens_are_enforced_by_the_runner(self):
        with patch.object(seq, "decide") as decide:
            obs, decision = seq.play(self.world, self.p | {"read_budget": 0}, "clue_replan")
            self.assertEqual((obs["opened"], decision["reads"]), ([], []))
            decide.assert_not_called()
        for names in (["D"], ["C", "C"]):
            with self.subTest(names=names), patch.object(seq, "decide", side_effect=names):
                with self.assertRaises(ValueError):
                    seq.play(self.world, self.p, "clue_replan")

    def test_the_policy_cannot_rewrite_the_budget_or_public_history(self):
        choices = iter(["C", "A"])

        def choose(obs, p, arm):
            p["read_budget"] = 99
            obs["opened"].clear()
            obs["catalogue"].clear()
            return next(choices)

        with patch.object(seq, "decide", choose):
            history, decision = seq.play(self.world, self.p, "clue_replan")
        self.assertEqual(self.p["read_budget"], 2)
        self.assertEqual(decision["reads"], ["C", "A"])
        self.assertEqual(history["opened"], [["C", 1], ["A", 1]])
        self.assertIsNone(seq.decide(history, self.p, "clue_replan"))

    def test_registered_ranking_is_preserved(self):
        for setting in op.SPEC["settings"].values():
            p = op.SPEC["parameters"] | setting
            for seed in range(8):
                world = op.generate(seed, p)
                for arm in ("family_term_rank", "clue_replan"):
                    _, decision = seq.play(world, p, arm)
                    self.assertEqual(decision, op.decide(op.observe(world, p), p, arm))
