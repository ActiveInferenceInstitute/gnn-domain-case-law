"""Repo-local manuscript edition checks layered over the pinned research suite."""

from pathlib import Path
import json
import math
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]

import gnn_research.test_edition as _previous  # noqa: E402

PAPER = base / "docs/manuscript"


class ManuscriptTests(_previous.ManuscriptTests):
    def test_publication_inputs(self) -> None:
        pilot = json.loads((base / "evidence/pilot.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())[
            "figures"
        ]
        from gnn_research.publication import comparison

        held = comparison(json.loads((base / "evidence/generative.json").read_bytes()))
        by_label = {row["label"]: row for row in rows}
        self.assertEqual(len(by_label), len(rows))
        if (base / "domain.json").exists():
            paired = rows[-1]
            self.assertEqual(paired["filename"], "paired.png")
            self.assertEqual(paired["label"], "fig:paired")
            text = (PAPER / "04_discussion.md").read_text()
            for field in (paired["label"], paired["caption"], paired["metadata"]["alt_text"]):
                self.assertIn(field, text)
        panel_rows = [row for row in rows if row["filename"] != "paired.png"][:7]
        self.assertEqual(len(panel_rows), 7)
        self.assertEqual(len(pilot["panels"]), 4)
        extra = json.loads((base / "evidence/robustness.json").read_text())
        sources = (
            pilot["panels"]
            + [extra["panel"], json.loads((base / "evidence/extension.json").read_text())["plot"], held]
        )
        for i, (panel, row) in enumerate(zip(sources, panel_rows, strict=True), 1):
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(panel["values"])
            self.assertTrue(
                all(
                    type(n) in (int, float) and math.isfinite(n)
                    for n in panel["values"]
                )
            )
            self.assertTrue(row["caption"].strip())
            self.assertGreater(len(row["metadata"].get("alt_text", "")), 30)
            self.assertGreater((PAPER / "figures" / row["filename"]).stat().st_size, 3000)
            chapter = (
                PAPER
                / (
                    "00" + chr(96 + i) + "_plate.md"
                    if i < 5
                    else "03_results.md"
                    if i < 7
                    else "05_reproducibility.md"
                )
            ).read_text()
            self.assertIn(row["label"], chapter)
            self.assertIn(row["caption"], chapter)
            self.assertIn(row["metadata"]["alt_text"], chapter)
        for label, filename, chapter in (
            ("fig:design-protocol", "design.png", "02_methods.md"),
            ("fig:sensitivity-forest", "sensitivity.png", "04_discussion.md"),
        ):
            row = by_label[label]
            self.assertEqual(row["filename"], filename)
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            self.assertGreater(len(row["caption"].strip()), 40)
            self.assertGreater(len(row["metadata"]["alt_text"].strip()), 80)
            text = (PAPER / chapter).read_text()
            for field in (row["label"], row["caption"], row["metadata"]["alt_text"]):
                self.assertIn(field, text)
            self.assertGreater((PAPER / "figures" / filename).stat().st_size, 3000)
        self.assertTrue((PAPER / "figures/cover.png").is_file())


if __name__ == "__main__":
    unittest.main()
