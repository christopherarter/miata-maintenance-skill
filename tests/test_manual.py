"""Run locally with python3 -m unittest discover -s tests. No network or PDFs needed."""

import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/miata-manual/scripts/manual.py"
spec = importlib.util.spec_from_file_location("manual", SCRIPT)
manual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manual)


class BundledGuideTest(unittest.TestCase):
    def test_index_exists_in_the_skill_without_private_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            install = Path(tmp).resolve() / "My skills" / "miata-manual"
            shutil.copytree(manual.SKILL, install)
            script = install / "scripts" / "manual.py"

            def run(*args):
                return subprocess.run(
                    [sys.executable, str(script), *args],
                    check=True,
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    env={**os.environ, "MIATA_MANUAL_ROOT": ""},
                ).stdout.strip()

            self.assertIn(
                "keys-and-refueling.md", run("find", "fuel door", "--year", "2004")
            )
            index = Path(run("index"))
            self.assertEqual(index, install / "references" / "README.md")
            self.assertTrue(index.is_file())

    def test_offline_lookup_stays_in_the_right_year_and_section(self):
        cases = [
            (1990, "oil filter", "engine-oil.md"),
            (1990, "lug nut torque", "wheels-and-steering.md"),
            (1990, "NA01-34-550", "parts-catalog.md"),
            (1999, "crank pulley torque", "engine-mechanical.md"),
            (1999, "P0741", "trouble-codes.md"),
            (1999, "OBD2 drive cycle", "engine-diagnostics.md"),
            (1999, "A/C compressor", "air-conditioning.md"),
            (1999, "brake pad thickness", "brakes.md"),
            (2000, "fog light cruise", "lights-and-accessories.md"),
            (2000, "airbag", "reading-wiring.md"),
            (2004, "gas door", "keys-and-refueling.md"),
            (2004, "MAZDASPEED differential", "driveline-and-hydraulics.md"),
            (2004, "lug nut torque", "wheels-and-tires.md"),
        ]
        for year, query, filename in cases:
            with self.subTest(year=year, query=query):
                results = manual.find_sections(query, year)
                self.assertIn(filename, [path.name for _, path, _, _ in results])
                for _, path, line, heading in results:
                    self.assertEqual(path.parent.name, str(year))
                    actual = path.read_text(encoding="utf-8").splitlines()[line - 1]
                    self.assertEqual(actual, "## " + heading)
        self.assertEqual(manual.find_sections("crank pulley", 1998), [])
        self.assertEqual(manual.find_sections("P0741", 1990), [])
        self.assertEqual(manual.find_sections("transmission flush", 1999), [])
        self.assertEqual(manual.find_sections("transmission flush", 2004), [])
        self.assertEqual(
            manual.find_sections("transmission flush")[0][1].name, "service-offers.md"
        )
        with self.assertRaises(SystemExit):
            manual.find_sections("  ")

    def test_contents_and_citations_survive_packaging(self):
        docs = manual.REFERENCES
        contents = (docs / "README.md").read_text(encoding="utf-8")
        for path in docs.glob("*/*.md"):
            with self.subTest(guide=path.name):
                self.assertIn(f"]({path.relative_to(docs).as_posix()})", contents)
                body = path.read_text(encoding="utf-8")
                sections = body.split("\n## ")[1:]
                self.assertTrue(sections)
                for section in sections:
                    self.assertRegex(
                        section, r"\bpp?\. \d+|#page=\d+|\| \d+[–-]\d+ \(Z-"
                    )
        for path in manual.SKILL.rglob("*.md"):
            body = path.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)]+)\)", body):
                if target.startswith("https://"):
                    continue
                dest = (path.parent / target.split("#")[0]).resolve()
                self.assertIn(manual.SKILL, dest.parents, target)
                self.assertTrue(dest.is_file(), (path, target))

    def test_public_readme_links_and_skill_payload(self):
        root = manual.SKILL.parents[1]
        readme = (root / "README.md").read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)", readme):
            if not target.startswith("https://"):
                self.assertTrue((root / target.split("#")[0]).exists(), target)
        for path in manual.REFERENCES.rglob("*"):
            if path.is_file() and not path.name.startswith("."):
                self.assertEqual(path.suffix, ".md", path)
                parts = path.relative_to(manual.REFERENCES).parts
                self.assertNotIn("pages", parts)
                self.assertNotIn("manuals-markdown", parts)

    def test_readme_reports_the_number_of_bundled_topics(self):
        readme = (manual.SKILL.parents[1] / "README.md").read_text(encoding="utf-8")
        guides = list(manual.REFERENCES.glob("*/*.md"))
        sections = sum(
            path.read_text(encoding="utf-8").count("\n## ") for path in guides
        )
        self.assertIn(f"{len(guides)} offline Markdown guides", readme)
        self.assertIn(f"{sections} topic sections", readme)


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
