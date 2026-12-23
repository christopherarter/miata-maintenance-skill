"""Offline tests using invented text only. Run with python3 -m unittest discover -s tests."""

import importlib.util
import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/miata-manual/scripts/manual.py"
spec = importlib.util.spec_from_file_location("manual", SCRIPT)
manual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manual)


class ManualTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.pdf = self.root / "Manual #1.pdf"
        self.pdf.touch()
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("MIATA_MANUAL_ROOT", None)

    def test_page_numbers_include_blank_pages_and_links_escape_filenames(self):
        text = b"Cover\f\fFuel-Filler\n Lid\fIndex\fFuel-filler lid\f"
        out = io.StringIO()
        with patch.object(subprocess, "run") as run, redirect_stdout(out):
            run.return_value.stdout = text
            manual.search_pdf(self.pdf, "fuel-filler lid")
        self.assertEqual(
            out.getvalue().splitlines(),
            [f"PDF page {n}: {self.pdf.as_uri()}#page={n}" for n in (3, 5)],
        )

    def test_scans_and_unmatched_phrases_are_distinct(self):
        with patch.object(subprocess, "run") as run:
            run.return_value.stdout = b"\f\f"
            with self.assertRaisesRegex(SystemExit, "No text extracted"):
                manual.search_pdf(self.pdf, "console")
            run.return_value.stdout = b"Index\f"
            with self.assertRaisesRegex(SystemExit, "No match"):
                manual.search_pdf(self.pdf, "console")

    def test_missing_poppler_suggests_a_viewer(self):
        with patch.object(subprocess, "run", side_effect=FileNotFoundError):
            with self.assertRaisesRegex(SystemExit, "viewer"):
                manual.search_pdf(self.pdf, "console")

    def test_configured_root_takes_priority_over_ancestor(self):
        for root in (self.root, self.root / "other library"):
            index = root / "manuals-markdown/README.md"
            index.parent.mkdir(parents=True)
            index.touch()
        with patch.object(manual, "__file__", str(self.root / "scripts/manual.py")):
            self.assertEqual(manual.library_root(), self.root)
            os.environ["MIATA_MANUAL_ROOT"] = str(self.root / "other library")
            self.assertEqual(manual.library_root(), self.root / "other library")
            os.environ["MIATA_MANUAL_ROOT"] = str(self.root / "missing")
            with self.assertRaisesRegex(SystemExit, "MIATA_MANUAL_ROOT"):
                manual.library_root()

    def test_hybrid_needs_an_explicit_reader_and_prepared_index(self):
        with self.assertRaisesRegex(SystemExit, "trusted"):
            manual.run_hybrid(None)
        index = self.root / "manuals-markdown/README.md"
        index.parent.mkdir()
        index.touch()
        os.environ["MIATA_MANUAL_ROOT"] = str(self.root)
        with self.assertRaisesRegex(SystemExit, "prepared reader"):
            manual.run_hybrid(None)


if __name__ == "__main__":
    unittest.main()
