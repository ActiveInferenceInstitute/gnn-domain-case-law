"""Historical retrieval tests using fictional inputs only."""

import json
import sys
import tempfile
import unittest
from dataclasses import FrozenInstanceError, fields, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from independent_score import score
from gnn_precedent.domain import ROOT, check_model, policy_trace, simulate
from gnn_precedent.evaluate import Truth, outcome
from gnn_precedent.ranking import POLICIES, Decision, View, choose, posterior, rank
from gnn_precedent.snapshot import (
    Candidate,
    Edge,
    Opinion,
    Reading,
    SnapshotCache,
    digest,
    encode,
    load_corpus,
    strip_citations,
)

SMALL = ROOT / "fixtures" / "small.json"
EXPANDED = ROOT / "fixtures" / "expanded.json"


class TestHistoricalRetrieval(unittest.TestCase):
    def setUp(self) -> None:
        self.opinions, self.edges, _ = load_corpus([SMALL.with_name("corpus.json")])
        self.cache = SnapshotCache()

    def test_hand_calculated_score_and_action(self) -> None:
        a = Candidate("A", "A", "Mica", "2001-01-01", "2001-01-02", 1 / 3, 0)
        b = Candidate("B", "B", "Mica", "2001-01-02", "2001-01-03", 1 / 2, 0)
        view = View(("moorings",), "Lark", "2001-02-01", (a, b), (), 2)
        self.assertAlmostEqual(posterior(view, a), 1 / 3)
        self.assertEqual(choose("sequential", view).candidate, "B")
        witness = Reading("W", "moorings", "Anchor condition", ("A",))
        updated = replace(view, reads=(witness,), reads_left=1)
        self.assertAlmostEqual(posterior(updated, a), 1 / 2)
        decision = choose("sequential", updated)
        self.assertEqual((decision.kind, decision.candidate, decision.source), ("follow", "A", "W"))
        self.assertEqual(rank("lexical", updated), ("B", "A"))
        self.assertEqual(
            outcome(Truth("Q", ("A", "D", "F"), ("A", "D"), ("A",)), ["B", "A", "C"]),
            {
                "eligible_metric": "defined", "reads": 3, "hits": ["A"],
                "recall": 0.5, "reciprocal_rank": 0.5, "rare_recall": 1.0,
            },
        )

    def test_policy_validation_occurs_only_when_scoring(self) -> None:
        item = Candidate("A", "A", "Mica", "2001-01-01", "2001-01-02", 0.0, 0)
        view = View((), "Lark", "2001-08-01", (item,), (), 1)
        zero = replace(view, reads_left=0)
        consumed = replace(view, reads=(Reading("A", "moorings", "", ()),))
        for name in ("unsupported", "Graph"):
            with self.subTest(policy=name):
                for active in (view, zero):
                    with self.assertRaisesRegex(ValueError, f"^Unknown policy {name}$"):
                        rank(name, active)
                with self.assertRaisesRegex(ValueError, f"^Unknown policy {name}$"):
                    choose(name, view)
                self.assertEqual(choose(name, zero), Decision("stop"))
                for exhausted in (consumed, replace(view, candidates=())):
                    self.assertEqual(rank(name, exhausted), ())
                    self.assertEqual(choose(name, exhausted), Decision("stop"))

    def test_score_ties_use_newer_publication_then_descending_id(self) -> None:
        old = Candidate("Z", "Z", "Mica", "2001-01-01", "2001-01-02", 0.0, 0)
        a = replace(old, id="A", published="2001-01-03")
        b = replace(a, id="B")
        view = View((), "Lark", "2001-08-01", (old, a, b), (), 1)
        for policy in POLICIES:
            with self.subTest(policy=policy):
                self.assertEqual(rank(policy, view), ("B", "A", "Z"))
                self.assertEqual(choose(policy, view), Decision("read", "B"))

    def test_mooring_example_stops_with_unread_candidates(self) -> None:
        config = json.loads(SMALL.read_bytes())
        query = next(q for q in config["queries"] if q["id"] == "Q-mooring")
        cutoff = query["cutoff"]
        snapshot = self.cache.build(self.opinions, self.edges, cutoff)
        terms = strip_citations(query["text"], tuple(query["aliases"]))
        court = self.opinions[query["source"]].court
        self.assertEqual(self.opinions["FC-06"].published, cutoff)
        self.assertNotIn("FC-06", snapshot.opinions)
        reads = tuple(snapshot.read(key) for key in ("FC-01", "FC-04", "FC-05"))
        trace = policy_trace("lexical", snapshot, terms, court, cutoff, config["read_budget"])
        self.assertEqual([e["cost"] for e in trace["events"]], [1, 1, 1, 0])
        self.assertEqual(
            [e["decision"]["candidate"] for e in trace["events"]],
            [r.id for r in reads] + [None],
        )
        self.assertEqual(trace["terminal"], "budget_exhausted")
        view = View(terms, court, cutoff, snapshot.candidates(terms), reads, 0)
        self.assertEqual(rank("lexical", view), ("FC-03", "FC-02"))
        self.assertEqual(choose("lexical", view), Decision("stop"))

    def test_future_landmark_cannot_change_historical_rankings(self) -> None:
        cutoff = "2001-08-01"
        baseline = self.cache.build(self.opinions, self.edges, cutoff)
        landmark = Opinion(
            "FC-90", "Egret Basin Precedent", "Lark", "2010-01-01", "2010-01-02",
            "moorings", "Mooring basin anchor berth fixtures flood inspection",
        )
        opinions = {**self.opinions, landmark.id: landmark}
        # An ineligible future source would change the graph rank if
        # incoming links were counted before filtering the edge endpoints.
        edges = self.edges + (Edge(landmark.id, "FC-03", "2010-01-02"),) + tuple(
            Edge(f"FC-{number:02}", "FC-03", "2010-01-02") for number in (1, 2, 4, 6, 7, 8)
        )
        rebuilt = SnapshotCache().build(opinions, edges, cutoff)
        self.assertEqual(baseline.hash, rebuilt.hash)
        self.assertIs(self.cache.build(opinions, edges, cutoff), baseline)
        for policy in POLICIES:
            args = (("mooring", "basin", "anchors"), "Lark", cutoff, 3)
            self.assertEqual(
                encode(policy_trace(policy, baseline, *args)),
                encode(policy_trace(policy, rebuilt, *args)),
            )
        future_counts = {key: sum(edge.target == key for edge in edges) for key in baseline.opinions}
        leaked = tuple(replace(item, incoming=future_counts[item.id]) for item in baseline.candidates(()))
        clean_view = View((), "Lark", cutoff, baseline.candidates(()), (), 3)
        self.assertEqual(rank("graph", clean_view)[0], "FC-02")
        self.assertEqual(rank("graph", replace(clean_view, candidates=leaked))[0], "FC-03")

    def test_cutoff_and_delayed_edges(self) -> None:
        unknown = replace(self.opinions["FC-01"], id="FC-99", published=None)
        corpus = {**self.opinions, unknown.id: unknown}
        edges = self.edges + (Edge("FC-02", "FC-01", None),)
        august = self.cache.build(corpus, edges, "2001-08-01")
        self.assertNotIn("FC-06", august.opinions)
        self.assertNotIn("FC-11", august.opinions)
        self.assertNotIn("FC-99", august.opinions)
        self.assertEqual(august.read("FC-04").references, ("FC-02",))
        self.assertEqual(august.read("FC-02").references, ())
        september = self.cache.build(corpus, edges, "2001-09-01")
        self.assertIn("FC-06", september.opinions)
        self.assertEqual(september.read("FC-04").references, ("FC-02",))
        visible = self.cache.build(corpus, edges, "2001-09-02")
        self.assertEqual(visible.read("FC-04").references, ("FC-01", "FC-02"))
        self.assertNotEqual(september.hash, visible.hash)

    def test_allowed_change_invalidates_cached_snapshot(self) -> None:
        cutoff = "2001-08-01"
        original = self.cache.build(self.opinions, self.edges, cutoff)
        other = dict(reversed(list(self.opinions.items())))
        self.assertIs(self.cache.build(other, self.edges[::-1], cutoff), original)
        other["FC-01"] = replace(other["FC-01"], text="Exclusive geothermal clause")
        updated = self.cache.build(other, self.edges, cutoff)
        self.assertNotEqual(updated.hash, original.hash)
        self.assertEqual({item.id: item.lexical for item in original.candidates(("geothermal",))}["FC-01"], 0)
        self.assertEqual({item.id: item.lexical for item in updated.candidates(("geothermal",))}["FC-01"], 1)

    def test_redaction_and_hidden_access(self) -> None:
        query = "Signal visibility, (12 F.R. 42) FC-07 and Moth—Pier Stones. Moth."
        self.assertEqual(strip_citations(query, ("moth pier stones",)), ("signal", "visibility", "moth"))
        public, _ = simulate(SMALL, 17)
        view_keys = {field.name for field in fields(View)}
        for case in public["queries"]:
            for trace in case["policies"]:
                for event in trace["events"]:
                    self.assertEqual(set(event["pre_action"]), view_keys)
                    self.assertFalse({"eligible_references", "all_references", "source_opinion"} & event.keys())
        view = View((), "Mica", "2001-08-01", (), (), 3)
        with self.assertRaises(AttributeError):
            getattr(view, "all_references")
        with self.assertRaises((AttributeError, TypeError, FrozenInstanceError)):
            setattr(view, "all_references", ("FC-01",))
        with self.assertRaises(TypeError):
            View(**{**{key: getattr(view, key) for key in view_keys}, "all_references": ("FC-01",)})

    def test_small_and_expanded_with_independent_replay(self) -> None:
        for path, opinion_count, budget in ((SMALL, 12, 3), (EXPANDED, 16, 10)):
            with self.subTest(path=path):
                first, truth = simulate(path, 17, {"revision": "first"})
                second, other_truth = simulate(path, 17, {"revision": "second"})
                first.pop("execution")
                second.pop("execution")
                self.assertEqual(encode(first), encode(second))
                self.assertEqual(encode(truth), encode(other_truth))
                self.assertEqual(digest(encode(first)), truth["public_sha256"])
                self.assertEqual(first["model_sha256"], check_model())
                self.assertEqual(first["read_budget"], budget)
                self.assertEqual(truth["opinion_count"], opinion_count)
                self.assertEqual((truth["court_count"], truth["topic_count"]), (2, 3))
                replayed = score(json.loads(encode(first)), json.loads(encode(truth)))
                reported = {
                    (case["query"], result["policy"]): {
                        name: value for name, value in result.items() if name != "policy"
                    }
                    for case in truth["queries"] for result in case["reported_outcomes"]
                }
                self.assertEqual(replayed, reported)
                if budget == 3:
                    self.assertEqual(replayed["Q-zero", "graph"]["eligible_metric"], "undefined")
                    self.assertIsNone(replayed["Q-zero", "graph"]["recall"])
                else:
                    self.assertTrue(all(result["reads"] == 10 for result in replayed.values()))

    def test_independent_replay_rejects_invalid_action(self) -> None:
        public, truth = simulate(SMALL, 17)
        public = json.loads(encode(public))
        event = public["queries"][0]["policies"][0]["events"][0]
        event["decision"]["candidate"] = "FC-90"
        with self.assertRaisesRegex(ValueError, "Invalid read"):
            score(public, truth)

    def test_independent_replay_rejects_corrupt_observation_and_history(self) -> None:
        public, truth = simulate(SMALL, 17)
        public = json.loads(encode(public))
        case = next(row for row in public["queries"] if row["query"] == "Q-mooring")
        events = case["policies"][0]["events"]
        for field, value in (
            ("references", ["FC-12"]), ("text", "Substituted text"), ("topic", "signals"),
        ):
            with self.subTest(field=field):
                copy = json.loads(encode(public))
                edited = next(row for row in copy["queries"] if row["query"] == "Q-mooring")
                altered = edited["policies"][0]["events"]
                altered[0]["observation"][field] = value
                for later in altered[1:]:
                    later["pre_action"]["reads"][0][field] = value
                with self.assertRaisesRegex(ValueError, "observation disagrees"):
                    score(copy, truth)
        events[2]["pre_action"]["reads"].reverse()
        with self.assertRaisesRegex(ValueError, "history disagrees"):
            score(public, truth)

    def test_independent_replay_requires_one_final_stop(self) -> None:
        public, truth = simulate(SMALL, 17)
        public = json.loads(encode(public))
        case = next(row for row in public["queries"] if row["query"] == "Q-mooring")
        trace = case["policies"][0]
        last = trace["events"].pop()
        with self.assertRaisesRegex(ValueError, "one final stop"):
            score(public, truth)
        trace["events"].extend((last, last))
        with self.assertRaisesRegex(ValueError, "one final stop"):
            score(public, truth)

    def test_independent_replay_checks_audit_edge_dates(self) -> None:
        public, truth = simulate(SMALL, 17)
        public = json.loads(encode(public))
        case = next(row for row in public["queries"] if row["query"] == "Q-mooring")
        audit = next(row for row in truth["queries"] if row["query"] == "Q-mooring")
        audit["frozen_snapshot"]["edges"].append(["FC-02", "FC-01", case["cutoff"]])
        with self.assertRaisesRegex(ValueError, "snapshot disagrees"):
            score(public, truth)
        new_digest = digest(encode(audit["frozen_snapshot"]))
        audit["snapshot_sha256"] = case["snapshot_sha256"] = new_digest
        with self.assertRaisesRegex(ValueError, "Invalid frozen reference"):
            score(public, truth)

    def test_cutoff_later_than_source_decision_is_rejected(self) -> None:
        config = json.loads(SMALL.read_bytes())
        config["queries"][0]["cutoff"] = "2001-01-04"
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            path = Path(temporary) / "config.json"
            config["corpora"] = [str(SMALL.with_name("corpus.json"))]
            path.write_bytes(encode(config))
            with self.assertRaisesRegex(ValueError, "cutoff after"):
                simulate(path, 17)
