import unittest

from studies.primary import operators as retrieval
from studies.second import operators as precedent


class RetrievalTests(unittest.TestCase):
    def test_cutoff_and_counterfactual_truth(self):
        p = retrieval.SPEC["parameters"] | {"cutoff": 5}
        row = dict(name="FC1", side=1, published=1, revision_day=5, original=["berth"],
                   revised=["future"], clue=1, relevant=True)
        future = row | dict(name="FC2", published=5)
        world = dict(family=0, issue=1, query=["moor", "filing"], records=[row, future])
        obs = retrieval.observe(world, p)
        self.assertEqual(obs["catalogue"], [dict(name="FC1", side=1, words=["berth"], clue_release=1)])
        self.assertEqual(obs, retrieval.observe(world | {"issue": 0, "records": [row | {"relevant": False}]}, p))
        self.assertEqual(retrieval.score(world, {"reads": ["FC1"]}, p), {"score": 2, "recovery": 0})

    def test_first_read_clue_changes_second_read(self):
        p = retrieval.SPEC["parameters"] | {"read_budget": 2}
        opts = [dict(name=k, side=s, words=["moor", "filing"], clue_release=c)
                for k, s, c in [("Z", 0, 0), ("Y", 1, 1), ("X", 0, 0)]]
        obs = {"query": ["moor", "filing"], "family": 0, "catalogue": opts}
        self.assertEqual(retrieval.decide(obs, p, "family_term_rank")["reads"], ["Z", "Y"])
        self.assertEqual(retrieval.decide(obs, p, "clue_replan")["reads"], ["Z", "X"])
        opts[0]["clue_release"] = 1
        self.assertEqual(retrieval.decide(obs, p, "clue_replan")["reads"], ["Z", "Y"])


class PrecedentTests(unittest.TestCase):
    def test_published_but_not_yet_effective(self):
        p = precedent.SPEC["parameters"] | {"cutoff": 5}
        world = dict(scope=0, rules=[dict(key="S0R0", series=0, published=0),
                                     dict(key="S0R1", series=0, published=2)],
                     notices=[dict(previous="S0R0", successor="S0R1", effective=5, released=2)])
        obs = precedent.observe(world, p)
        self.assertEqual(precedent.score(world, precedent.decide(obs, p, "effective_supersession"), p),
                         {"score": 0.0, "recovery": 0})
        self.assertEqual(precedent.score(world, precedent.decide(obs, p, "latest_publication"), p),
                         {"score": 2.0, "recovery": 1})

    def test_late_notice_is_hidden_but_change_can_exist(self):
        p = precedent.SPEC["parameters"] | {"cutoff": 5}
        world = dict(scope=0, rules=[dict(key="S0R0", series=0, published=0),
                                     dict(key="S0R1", series=0, published=2)],
                     notices=[dict(previous="S0R0", successor="S0R1", effective=4, released=5)])
        obs = precedent.observe(world, p)
        self.assertEqual(obs["notices"], [])
        self.assertEqual(precedent.score(world, {"selected": "S0R0"}, p)["recovery"], 1)
