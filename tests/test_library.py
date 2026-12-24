"""Portable builds use synthetic documents here. No network or external binaries."""

import argparse
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/miata-manual/scripts"
with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    import books
    import build_library as builder


class ReferenceTest(unittest.TestCase):
    def test_job_ranges_and_every_locator_round_trip(self):
        rows = 0
        for key, title, count in books.EDITIONS.values():
            if not key.isdigit():
                continue
            index = []
            self.assertTrue(builder.guide_links(key, count, index))
            ranges = books.sections(key, count)
            rows += len(ranges)
            labels = [
                books.locator(label, n - first)
                for first, last, label, _ in ranges
                for n in range(first, last + 1)
            ]
            book = {"pages": [{"label": value} for value in labels]}
            self.assertEqual(len(labels), count, title)
            for n, value in enumerate(labels, 1):
                self.assertEqual(books.locate(book, str(n)), n)
                if value:
                    self.assertEqual(books.locate(book, value.lower()), n)
            for ref in ("0", str(count + 1), "", "missing"):
                with self.assertRaises(SystemExit):
                    books.locate(book, ref)
        self.assertEqual(rows, 246)

    def test_printed_gaps_insertions_and_diagnostic_variants(self):
        for key, ref, n in [
            ("1990", "S-9", 516),
            ("1990", "Z-24", 833),
            ("1990", "Z-66", 874),
            ("1999", "01-18-2-1", 278),
            ("1999", "01-18-3", 280),
            ("2000", "Z-85", 88),
            ("2004", "3-16", 55),
        ]:
            with self.subTest(key=key, ref=ref), redirect_stdout(io.StringIO()) as out:
                books.public_page(key, ref)
                self.assertIn(f"file p. {n}", out.getvalue())
                self.assertIn("Map only", out.getvalue())
        for key, ref in [
            ("1990", "Z-22"),
            ("1990", "Z-65"),
            ("2000", "Z-1"),
            ("../bad", "2"),
        ]:
            with self.assertRaises(SystemExit):
                books.public_page(key, ref)
        codes = books.charts()
        self.assertEqual(len(codes), 92)
        self.assertEqual(sum(len(r) for r in codes.values()), 93)
        self.assertEqual([row["number"] for row in codes["P0705"]], [101, 429])
        with redirect_stdout(io.StringIO()) as output:
            books.chart_lookup("p0462")
            self.assertIn("96–97", output.getvalue())
            self.assertIn("opposite", output.getvalue())
        with redirect_stdout(io.StringIO()) as output, self.assertRaises(SystemExit):
            books.chart_lookup("P0422")
        self.assertIn("P0442", output.getvalue())

    def test_unknown_pdf_names_cannot_suggest_page_maps(self):
        key, title, count = builder.edition("0" * 64, "1999 Workshop <img>")
        self.assertTrue(key.startswith("pdf-"))
        self.assertNotIn("<", title)
        self.assertIsNone(count)
        self.assertFalse(books.sections(key, 3)[0][2])


class PrivateBuildTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.src = self.root / "My own manual.pdf"
        self.src.write_bytes(b"synthetic source")
        self.out = self.root / "Private collection"
        self.skill = self.out / "miata-manual"
        self.data = self.skill / books.DATA
        self.args = argparse.Namespace(
            output=self.out,
            from_markdown=None,
            pdf=[self.src],
            zip=True,
            dpi=200,
            ocr="never",
        )
        self.img = (
            b"\x89PNG\r\n\x1a\n" + bytes(32) + b"\x00\x00\x00\x00IEND\xaeB\x60\x82"
        )
        self.body = "First\n</script><script>bad()</script>\n~~~~~\f\fDoor latch\f"
        self.numbers = [1, 2, 3]
        self.ocr = []
        fake = patch.object(builder, "run_tool", self.fake_tool)
        fake.start()
        self.addCleanup(fake.stop)
        output = redirect_stdout(io.StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def fake_tool(self, command, *args):
        if command == "pdfinfo":
            return "Title: Example\nPages: 3\n"
        if command == "pdftotext":
            return self.body
        if command == "pdftoppm":
            for n in self.numbers:
                Path(f"{args[-1]}-{n:03}.png").write_bytes(self.img)
            return ""
        if command == "tesseract":
            self.ocr.append(args[0].name)
            return "Scanned page"
        self.fail(command)

    def run_skill(self, *params):
        return subprocess.run(
            [sys.executable, "-B", str(self.skill / "scripts/manual.py"), *params],
            cwd=self.root,
            env={**os.environ, "MIATA_MANUAL_ROOT": ""},
            text=True,
            check=True,
            capture_output=True,
        ).stdout

    def test_standalone_archive_preserves_blank_pages_and_makes_text_inert(self):
        builder.build(self.args)
        self.assertEqual(self.src.read_bytes(), b"synthetic source")
        with zipfile.ZipFile(self.out / "miata-manual-private.zip") as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertIn("miata-manual/SKILL.md", names)
            self.assertTrue(all(n.startswith("miata-manual/") for n in names))
            self.assertFalse(any(n.endswith(".pdf") for n in names))
        catalog = books.catalog(self.data)
        key = next(iter(catalog))
        self.assertEqual(catalog[key]["image_only"], 1)
        self.assertIn("3 Markdown pages", self.run_skill("verify"))
        self.assertEqual(Path(self.run_skill("index").strip()), self.data / "README.md")
        self.assertIn("0003.png", self.run_skill("lookup", "latch", "--book", key))
        self.assertIn("0002.md", self.run_skill("page", key, "2"))
        first = (self.data / key / "pages/0001.md").read_text(encoding="utf-8")
        self.assertIn("~~~~~~text", first)
        self.assertIn("[Next](0002.md)", first)
        self.assertNotIn("[Previous]", first)
        self.assertEqual(books.text_body(self.data / key / "pages/0002.md"), "")
        reader = (self.data / "reader.html").read_text(encoding="utf-8")
        self.assertNotIn("</script><script>bad", reader)
        self.assertIn(r"\u003c/script>", reader)
        self.assertNotIn(str(self.root), reader)
        with self.assertRaisesRegex(ValueError, "exists"):
            builder.build(self.args)

    def test_corruption_and_missing_inventory_are_caught(self):
        builder.build(self.args)
        file = next(self.data.glob("*/images/0002.png"))
        file.write_bytes(b"changed")
        with self.assertRaisesRegex(SystemExit, "0002.png"):
            books.verify(self.data)
        file.unlink()
        with self.assertRaisesRegex(SystemExit, "0002.png"):
            books.verify(self.data)
        (self.data / "checksums.json").write_bytes(b"{}")
        with self.assertRaisesRegex(SystemExit, "inventory"):
            books.verify(self.data)

    def test_bad_renders_never_become_an_installation(self):
        self.numbers = [1, 3]
        with self.assertRaisesRegex(ValueError, "Incomplete PDF render"):
            builder.build(self.args)
        self.numbers = [1, 2, 3]
        self.img = self.img[:-4]
        with self.assertRaisesRegex(ValueError, "Incomplete image"):
            builder.build(self.args)
        self.body = "no page breaks"
        with self.assertRaisesRegex(ValueError, "text boundaries"):
            builder.build(self.args)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_ocr_mode_applies_only_on_request_or_missing_text(self):
        self.args.ocr = "always"
        with (
            patch.object(builder.shutil, "which", return_value=None),
            self.assertRaisesRegex(ValueError, "Tesseract"),
        ):
            builder.build(self.args)
        self.args.ocr = "auto"
        with patch.object(builder.shutil, "which", return_value="tesseract"):
            builder.build(self.args)
        self.assertEqual(self.ocr, ["0002.png"])
        self.assertIn("0002.md", self.run_skill("lookup", "scanned"))

    def test_never_write_into_git_or_duplicate_an_edition(self):
        self.args.pdf.append(self.src)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            builder.build(self.args)
        self.assertFalse(self.skill.exists())
        (self.root / ".git").mkdir()
        with self.assertRaisesRegex(ValueError, "Git checkout"):
            builder.build(self.args)
        self.assertFalse(self.skill.exists())

    def test_archive_input_checksums_links_and_illustrations(self):
        sha = next(h for h, row in books.EDITIONS.items() if row[0] == "tsb-2018")
        source = self.root / "input" / "edition" / "revision"
        (source / "pages").mkdir(parents=True)
        (source / "images").mkdir()
        doc = {
            "source_sha256": sha,
            "extraction": {"complete": True, "sha256": sha},
            "pages": {},
        }
        for n in range(1, 4):
            md, img = books.page_paths(source, n)
            md.write_bytes(
                (
                    f"# Entry\n\n[PDF page {n}](../secret.pdf)\n\nBody {n}\n\n"
                    f"![Original PDF page {n}](../images/{img.name})\n"
                ).encode()
            )
            img.write_bytes(self.img)
            doc["pages"][str(n)] = {
                "image": books.digest(img),
                "markdown": books.digest(md),
            }
        (source / "book.json").write_text(json.dumps(doc), encoding="utf-8")
        (source / "illustration-labels-v2.md").write_bytes(
            b"## [PDF page 1](pages/0001.md)\n\n- <!-- 0 0 1 1 --> Widget\n"
        )
        self.args.from_markdown = self.root / "input"
        self.args.pdf = []
        builder.build(self.args)
        text = (self.data / "tsb-2018/pages/0001.md").read_text(encoding="utf-8")
        self.assertNotIn("secret.pdf", text)
        self.assertIn("Widget", text)
        self.assertEqual(
            (self.data / "tsb-2018/images/0001.png").read_bytes(), self.img
        )
        self.args.output = self.root / "another"
        (source / "pages/0003.md").write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
            builder.build(self.args)
        self.assertFalse((self.args.output / "miata-manual").exists())
