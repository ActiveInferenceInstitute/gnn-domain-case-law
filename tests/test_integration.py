"""Repo-local integration checks layered over the pinned research suite."""

from pathlib import Path
import struct
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]

import gnn_research.test_integration as _previous  # noqa: E402

ROOT = base


class PublicationIntegration(_previous.PublicationIntegration):
    def test_all_registered_images(self):
        images = sorted((ROOT / "docs/manuscript/figures").glob("*.png"))
        for f in images:
            png = f.read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            w, h = struct.unpack(">II", png[16:24])
            self.assertGreaterEqual(w, 1800)
            self.assertGreaterEqual(h, 650)
        self.assertEqual(len(images), 11 if (ROOT / "domain.json").exists() else 10)


if __name__ == "__main__":
    unittest.main()
