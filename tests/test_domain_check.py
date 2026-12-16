import unittest

from scripts.domain_check import ROOT, build, recompute


class DomainCheckTests(unittest.TestCase):
    def test_candidate_boundary_and_matched_recall(self):
        measures = build()["measures"]
        for row in measures["rows"]:
            self.assertEqual(set(row["historical"]), set(row["neutral"]))
            self.assertEqual(set(row["historical"]), set(row["targeted"]))
            self.assertFalse(any(key.startswith("FUTURE-") for key in row["targeted"]))
        self.assertEqual(measures["scored_perturbations"], 52)
        self.assertEqual(measures["changed_first_choice"], 2)
        self.assertEqual(measures["recall_contrast_range"], ["0", "1/3"])

    def test_chain_text_changes_the_third_choice(self):
        witness = next(row for row in build()["measures"]["rows"]
                       if (row["query"], row["term"], row["injected_count"]) == ("Q-wharf", "chain", 16))
        self.assertEqual(witness["neutral"][:3], ["FC-01", "FC-06", "FC-11"])
        self.assertEqual(witness["targeted"][:3], ["FC-01", "FC-06", "FC-07"])
        self.assertEqual(witness["targeted_recall_delta_at_3"], "1/3")

    def test_saved_evidence(self):
        self.assertEqual(recompute(), (ROOT / "evidence/domain-check.json").read_bytes())
