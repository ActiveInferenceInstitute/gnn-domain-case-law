"""Keep historical evidence and verify the preprint metadata at release."""

from pathlib import Path
import hashlib
import json
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT / "packages"), str(ROOT)]
from gnn_research import test_publication as previous


class PublicationTests(previous.PublicationTests):
    def test_unreleased_author_metadata(self):
        """Compare the historical reservation with the final DOI and byline."""
        r = json.loads((ROOT / "docs/manuscript/reservation.json").read_bytes())
        self.assertFalse(r["submitted"])
        self.assertEqual(r["file_count"], 0)
        self.assertEqual(
            r["title"], json.loads((ROOT / "evidence/pilot.json").read_bytes())["title"]
        )
        self.assertEqual(r["doi"], "10.5281/zenodo." + str(r["deposition_id"]))
        self.assertEqual(
            r["doi"], json.loads((ROOT / "publication.json").read_bytes())["doi"]
        )
        text = (ROOT / "docs/manuscript/config.yaml").read_text()
        for line in [
            "email: daniel@activeinference.institute",
            "orcid: 0000-0001-6232-9096",
            "release_status: published",
            "doi: " + r["doi"],
        ]:
            self.assertIn(line, text)
        self.assertNotIn("(reserved)", text)
        self.assertNotIn("doi_status:", text)

    def test_citation(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        x = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(project["version"], x["version"])
        for key in ["doi", "version", "title"]:
            self.assertIn(x[key], (ROOT / "CITATION.cff").read_text())
        self.assertEqual(
            (ROOT / "README.md").read_text().splitlines()[0], "# " + x["title"]
        )

    def test_sensitivity_bindings(self):
        data = json.loads((ROOT / "data/measurements.json").read_bytes())
        self.assertIn("exploratory/margins.json", data["exploratory_sources"])
        for k, v in data["exploratory_sources"].items():
            self.assertEqual(
                hashlib.sha256((ROOT / k).read_bytes()).hexdigest(), v["sha256"]
            )
            self.assertEqual(json.loads((ROOT / k).read_bytes()), v["data"])
        if (ROOT / "domain.json").exists():
            for k in ("primary", "second"):
                x = json.loads((ROOT / "exploratory" / (k + ".json")).read_bytes())
                old = json.loads(
                    (ROOT / "evidence" / ("public-" + k + ".json")).read_bytes()
                )
                self.assertEqual(x["labels"], old["labels"])
                self.assertTrue(x["exploratory"])
                self.assertFalse(x["smoke"])
                self.assertEqual(x["n"], 512)
                self.assertEqual(len(x["levels"]) * 2, len(x["cells"]))
                for i, name in ((0, "stress"), (len(x["levels"]) - 1, "restored")):
                    self.assertEqual(
                        x["cells"][i]["gain"], old["phases"][name]["summary"]["gain"]
                    )

    def test_manuscript_presentation_inventory(self):
        import re

        paper = ROOT / "docs/manuscript"
        registry = json.loads(
            (paper / "figures/figure_registry.json").read_bytes()
        )["figures"]
        labels = {row["label"] for row in registry}
        required = {f"fig:panel{i}" for i in range(1, 8)} | {
            "fig:paired",
            "fig:design-protocol",
            "fig:sensitivity-forest",
        }
        self.assertTrue(required <= labels, required - labels)
        body = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(paper.glob("0[0-5]_*.md"))
        )
        for label in labels:
            self.assertIn(label, body)
            self.assertIn(f"[@{label}]", body)
            self.assertTrue(next(row for row in registry if row["label"] == label)["caption"])
            self.assertTrue(
                next(row for row in registry if row["label"] == label)["metadata"]["alt_text"]
            )
        for label in set(re.findall(r"\[@(fig:[A-Za-z0-9_:-]+)\]", body)):
            self.assertIn(label, labels)
        formal = re.findall(
            r"::: \{#((?:def|prop|ex|thm|lem|cor|rem|ax|claim):[\w-]+)\s+\.", body
        )
        self.assertGreaterEqual(len(formal), 9)
        self.assertEqual(len(formal), len(set(formal)))
        for key in formal:
            self.assertIn(f"[@{key}]", body)
        equations = re.findall(r"\{#eq:([\w-]+)\}", body)
        self.assertEqual(len(equations), len(set(equations)))
        for key in equations:
            self.assertIn(f"[@eq:{key}]", body)
        tables = re.findall(r"\{#tbl:([\w-]+)\}", body)
        self.assertEqual(len(tables), len(set(tables)))
        for key in tables:
            self.assertIn(f"[@tbl:{key}]", body)
        self.assertNotRegex(
            body,
            r"\b(?:Definition|Proposition|Example|Theorem|Lemma|Corollary|Remark|Axiom|Claim)\s+\d+\b",
        )
        for path in sorted((paper / "figures").glob("*.png")):
            header = path.read_bytes()[:26]
            self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n", path.name)
            self.assertEqual(header[25], 2, f"{path.name} is not RGB PNG")
        cover_header = (paper / "figures/cover.png").read_bytes()[:24]
        self.assertGreaterEqual(int.from_bytes(cover_header[16:20], "big"), 1800)
        publication = json.loads((ROOT / "publication.json").read_bytes())
        self.assertGreater(len(publication["alt"]), 100)
        self.assertIn("?", publication["heading"])
        config = (paper / "config.yaml").read_text(encoding="utf-8")
        self.assertIn("image: docs/manuscript/figures/cover.png", config)
        self.assertIn(publication["alt"], config)

    def test_validation_provenance_claim(self):
        paths = [
            ROOT / "docs/claims.md",
            ROOT / "docs/manuscript/03_results.md",
            ROOT / "docs/manuscript/05_reproducibility.md",
            ROOT / "paper/gnn-domain-case-law.html",
        ]
        text = " ".join(" ".join(p.read_text().split()) for p in paths).lower()
        for phrase in (
            "uses a separate generator and evaluator",
            "own generator and evaluator",
            "separate generator and evaluator from the public protocol",
        ):
            self.assertNotIn(phrase, text)

    def test_paper_receipt_and_pdf_consistency(self):
        pdf = ROOT / "paper/gnn-domain-case-law.pdf"
        receipt = json.loads((ROOT / "paper/receipt.json").read_bytes())
        self.assertEqual(
            receipt["pdf_sha256"], hashlib.sha256(pdf.read_bytes()).hexdigest()
        )
        self.assertEqual(pdf.read_bytes()[:5], b"%PDF-")
        publication = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(receipt["doi_status"], publication["doi"])
        self.assertEqual(receipt["manuscript_doi"], publication["doi"])
        self.assertEqual(receipt["contact"], "daniel@activeinference.institute")

    def test_component_bindings(self):
        for p, h in json.loads((ROOT / "publication.json").read_bytes())[
            "components"
        ].items():
            self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest(), h, p)


if __name__ == "__main__":
    unittest.main()
