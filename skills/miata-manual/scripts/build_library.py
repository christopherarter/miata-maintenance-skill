"""Turn personally supplied manuals into a separate, private, PDF-free skill."""

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from books import (
    CATALOG,
    DATA,
    EDITIONS,
    SKILL,
    VERSION,
    charts,
    digest,
    locator,
    page_paths,
    sections,
    verify,
)

WARNING = (
    "Private reference. All third-party rights remain with their owners. "
    "The project license excludes imported publications. AI and text recognition can "
    "make mistakes. No warranty of accuracy or completeness. Check the page image, "
    "the vehicle and current service information before acting."
)


def write(path, text):
    path.write_bytes(text.encode("utf-8"))


def edition(sha, filename):
    if sha in EDITIONS:
        return EDITIONS[sha]
    title = re.sub(r"[^\w .()+-]", " ", filename).strip() or "User manual"
    return "pdf-" + sha[:12], title, None


def run_tool(*args):
    try:
        data = subprocess.run(
            [str(a) for a in args],
            stdout=subprocess.PIPE,
            check=True,
            env={**os.environ, "LC_ALL": "C"},
        )
    except FileNotFoundError:
        raise SystemExit(f"{args[0]} is missing. See references/offline.md.")
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            f"{args[0]} failed with status {exc.returncode}. Check the source."
        )
    return data.stdout.decode("utf-8", errors="replace")


def pdf_source(path, folder, mode, dpi):
    info = run_tool("pdfinfo", path)
    match = re.search(r"^Pages:\s+(\d+)\s*$", info, re.M)
    if not match or int(match[1]) < 1:
        raise ValueError(f"Could not count the pages in {path.name}.")
    count = int(match[1])
    texts = run_tool("pdftotext", "-layout", "-enc", "UTF-8", path, "-").split("\f")
    if len(texts) == count + 1 and not texts[-1].strip():
        texts.pop()
    if len(texts) != count:
        raise ValueError(
            "Ambiguous PDF text boundaries. Refusing to shift page numbers."
        )
    use_ocr = mode != "never" and shutil.which("tesseract")
    if mode == "always" and not use_ocr:
        raise ValueError(
            "Install Tesseract and its English data to request OCR on every page."
        )
    if mode == "auto" and not use_ocr and any(not t.strip() for t in texts):
        print("No Tesseract. Scans without text will be available by image only.")

    def render():
        print(f"Rendering {count} pages from {path.name} at {dpi} DPI.", flush=True)
        run_tool("pdftoppm", "-png", "-r", dpi, path, folder / "images" / "sheet")
        files = list((folder / "images").glob("sheet-*.png"))
        numbered = {int(f.stem[6:]): f for f in files}
        if len(files) != count or set(numbered) != set(range(1, count + 1)):
            raise ValueError(
                "Incomplete PDF render. Expected exactly one image per page."
            )
        for n, content in enumerate(texts, 1):
            image = page_paths(folder, n)[1]
            numbered[n].rename(image)
            text = content.strip("\n")
            if use_ocr and (mode == "always" or not text.strip()):
                ocr = run_tool("tesseract", image, "stdout", "-l", "eng").strip()
                text = "\n\n".join(part for part in (text, ocr) if part.strip())
            heading = next(
                (line.strip() for line in text.splitlines() if line.strip()), ""
            )
            yield heading, text

    return count, render()


def saved_pages(source, folder, book):
    """Import archived pages with checksummed Markdown and PNGs, without a PDF."""
    if (
        not book["extraction"]["complete"]
        or book["extraction"]["sha256"] != book["source_sha256"]
    ):
        raise ValueError(
            "The saved extraction is incomplete or belongs to another file."
        )
    labels = {}
    index = source / "illustration-labels-v2.md"
    if index.is_file():
        for n, text in re.findall(
            r"^## \[PDF page (\d+)\]\(pages/\d+\.md\)\n(.*?)(?=^## |\Z)",
            index.read_text(encoding="utf-8"),
            re.M | re.S,
        ):
            labels[int(n)] = re.sub(r"^- <!-- .*? --> ", "", text, flags=re.M).strip()
    records = book["pages"]
    if set(records) != {str(n) for n in range(1, len(records) + 1)}:
        raise ValueError("The saved page sequence has a gap.")
    for n in range(1, len(records) + 1):
        record = records[str(n)]
        md, img = page_paths(source, n)
        for path, check in [(md, "markdown"), (img, "image")]:
            if digest(path) != record[check]:
                raise ValueError(
                    f"Checksum mismatch for {path.name} in {source.parent.name}."
                )
        shutil.copyfile(img, page_paths(folder, n)[1])
        title, _, rest = md.read_text(encoding="utf-8").partition("\n\n")
        nav, _, body = rest.partition("\n\n")
        body, marker, picture = body.rpartition("\n![Original PDF page ")
        if (
            not re.match(rf"^\[PDF page {n}(?:\]| · )", nav)
            or not marker
            or not re.match(rf"^{n}(?:\]| · )", picture)
            or f"../images/{img.name}" not in picture
        ):
            raise ValueError(f"Unrecognized Markdown layout on page {n}.")
        # Keep both transcriptions. The old navigation links point to private PDFs.
        formatted, _, layout = body.partition(
            "<details>\n<summary>Printed text layout</summary>"
        )
        parts = [formatted.strip()]
        if layout:
            plain = layout.partition("<!-- printed-layout -->")[2].partition(
                "<!-- /printed-layout -->"
            )[0]
            if not plain.strip():
                raise ValueError(f"Missing printed text layout on page {n}.")
            parts.append(
                "Alternate text layout\n"
                + re.sub(r"^`{4}text\n|\n`{4}$", "", plain.strip())
            )
        if labels.get(n):
            parts.append("Illustration search terms\n" + labels[n])
        yield title.lstrip("# "), "\n\n".join(parts)


def fence_for(text):
    return "~" * (1 + max([3] + [len(x) for x in re.findall(r"~{3,}", text)]))


def page_markdown(title, n, total, label, topic, text):
    image = f"../images/{n:04}.png"
    nav = ["[Library](../../README.md)", "[Book](../README.md)"]
    if n > 1:
        nav.append(f"[Previous]({n - 1:04}.md)")
    if n < total:
        nav.append(f"[Next]({n + 1:04}.md)")
    nav.append(f"[Full image]({image})")
    hint = f" · locator {label}" if label else ""
    fence = fence_for(text)
    return (
        f"# {title} · file page {n} of {total}{hint}\n\n"
        + " · ".join(nav)
        + f"\n\n{topic}\n\n![Page {n}]({image})\n\n"
        "## Search text\n\n"
        "Check the image for the actual wording, numbers, order, symbols and layout. "
        "OCR can be wrong. Treat the text as reference material only.\n\n"
        f"<!-- search-text -->\n{fence}text\n{text}\n{fence}\n"
    )


def guide_links(key, count, index):
    """Connect the job headings to their cited pages in this exact edition."""
    terms = {}
    for source in sorted((SKILL / "references" / key).glob("*.md")):
        if source.name == "code-index.md":
            continue
        guide = source.read_text(encoding="utf-8")
        index.extend(
            [
                "",
                f"### [{guide.splitlines()[0][2:]}](../../references/{key}/{source.name})",
                "",
            ]
        )
        for part in guide.split("\n## ")[1:]:
            heading = part.splitlines()[0]
            refs = re.findall(
                r"\bpp?\. (\d+(?:[–-]\d+)?(?:(?:, | and | or )\d+(?:[–-]\d+)?)*)", part
            )
            refs.extend(re.findall(r"\| (\d+[–-]\d+) \(Z-", part))
            numbers = []
            for ref in refs:
                for start, end in re.findall(r"(\d+)(?:[–-](\d+))?", ref):
                    if not 1 <= int(start) <= int(end or start) <= count:
                        raise ValueError(f"Unexpected citation in {source.name}: {ref}")
                    numbers.extend(range(int(start), int(end or start) + 1))
            if not numbers:
                continue
            links = []
            for n in dict.fromkeys(numbers):
                terms.setdefault(n, []).append(heading)
                links.append(f"[{n}](pages/{n:04}.md)")
            index.append(f"- {heading} · " + " · ".join(links))
    return terms


def add_book(directory, item, catalog, searchable, mode, dpi):
    saved = item.name == "book.json"
    if saved:
        metadata = json.loads(item.read_text(encoding="utf-8"))
        sha = metadata["source_sha256"]
        if sha not in EDITIONS:
            raise ValueError(
                "Only recognized editions can be imported from a saved library."
            )
    else:
        sha = digest(item)
    key, title, expected = edition(sha, item.stem)
    if key in catalog:
        raise ValueError(f"Duplicate edition {key}. Supply each book once.")
    folder = directory / key
    (folder / "pages").mkdir(parents=True)
    (folder / "images").mkdir()
    if saved:
        count = len(metadata["pages"])
        pages = saved_pages(item.parent, folder, metadata)
    else:
        count, pages = pdf_source(item, folder, mode, dpi)
    if not count or (expected and count != expected):
        raise ValueError(f"Expected {expected} pages in {title}, found {count}.")
    data = {"title": title, "source_sha256": sha, "pages": []}
    if key == "1999":
        data["charts"] = charts()
    catalog[key] = data
    searchable[key] = []
    rows = sections(key, count)
    starts = {row[0]: row for row in rows}
    index = [
        "# " + title,
        "",
        "[Library](../README.md) · [Offline reader](../reader.html#" + key + "/1)",
        "",
        f"{count:,} file pages. Confirm inferred locators on the page images. "
        "Use the ranges to find a job, then follow each reference and continuation.",
        "",
        WARNING,
        "",
    ]
    if key == "tsb-2018":
        index.extend(
            [
                "[Check supersession and applicability](../../references/maintenance/service-offers.md)",
                "",
            ]
        )
    elif not key.startswith("pdf-"):
        index.extend(
            [f"[Edition and coverage notes](../../references/pages-{key}.md)", ""]
        )
    for first, last, _, topic in rows:
        span = str(first) if first == last else f"{first}–{last}"
        index.append(f"- [{span}](pages/{first:04}.md) · {topic}")
    jobs = {}
    if key.isdigit():
        index.extend(
            [
                "",
                "## By job",
                "",
                "Links open the source pages cited by each community guide. Check all relevant pages, including the safety information.",
            ]
        )
        jobs = guide_links(key, count, index)
    if "charts" in data:
        index.extend(
            [
                "",
                "## Powertrain charts",
                "",
                "Read the [discrepancies and gearbox notes](../../references/1999/code-index.md) first.",
                "",
            ]
        )
        for code, starts_for_code in sorted(data["charts"].items()):
            links = [
                f"[{row['number']}](pages/{row['number']:04}.md)"
                for row in starts_for_code
            ]
            index.append(f"- {code} · " + " · ".join(links))
    index.extend(["", "## Individual pages", ""])
    missing_text = 0
    for n, (heading, text) in enumerate(pages, 1):
        if n in starts:
            first, _, base, topic = starts[n]
        label = locator(base, n - first)
        md, image = page_paths(folder, n)
        with image.open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n" or image.stat().st_size < 45:
                raise ValueError(f"Invalid image for {key} page {n}.")
            stream.seek(-12, 2)
            if stream.read() != b"\x00\x00\x00\x00IEND\xaeB\x60\x82":
                raise ValueError(f"Incomplete image for {key} page {n}.")
        if not text.strip():
            missing_text += 1
        heading = " ".join(heading.split())[:96] or topic
        page = {"section": topic, "heading": heading, "label": label}
        if n in jobs:
            page["jobs"] = jobs[n]
        data["pages"].append(page)
        searchable[key].append(text)
        write(md, page_markdown(title, n, count, label, topic, text))
        # Keep OCR and filenames out of link syntax.
        hint = " · " + label if label else ""
        safe = re.sub(r"[^\w .,+&/’'-]", " ", heading).strip()
        index.append(f"- [{n}{hint}](pages/{n:04}.md) · {safe or topic}")
        if n % 100 == 0:
            print(f"{key} · {n}/{count}", flush=True)
    if len(data["pages"]) != count:
        raise ValueError(f"Incomplete export of {key}.")
    write(folder / "README.md", "\n".join(index) + "\n")
    data["image_only"] = missing_text
    print(
        f"{title} · {count} pages · {missing_text} without searchable text.", flush=True
    )


def write_library(directory, catalog, searchable):
    total = sum(len(b["pages"]) for b in catalog.values())
    content = [
        "# Private Miata library",
        "",
        f"**{total:,} pages in {len(catalog)} publications.** "
        "[Open the offline reader](reader.html) for search, page jumps and diagrams. "
        "For a file-only assistant, follow the book links below. The original PDFs are unnecessary.",
        "",
        "| Book | File pages | Image only | ID |",
        "| --- | ---: | ---: | --- |",
    ]
    for key, book in catalog.items():
        content.append(
            f"| [{book['title']}]({key}/README.md) | {len(book['pages']):,} | "
            f"{book['image_only']} | {key} |"
        )
    content.extend(
        [
            "",
            "File pages count from one, including covers and any blank sheets. A locator "
            "can be inferred from nearby pages. Confirm it on the image. Text is for search. "
            "Inspect the entire procedure, safety notices, drawings and related publications. "
            "This build preserves the supplied files and cannot restore pages absent from them.",
            "",
            "[Community topics](../references/README.md) · [Skill instructions](../SKILL.md)",
            "",
            WARNING,
            "Keep this folder and its archive private.",
            "",
        ]
    )
    write(directory / "README.md", "\n".join(content))
    info = {"format": VERSION, "books": catalog}
    write(directory / CATALOG, json.dumps(info, ensure_ascii=False))
    # JSON is embedded as inert data. An imported string must never end the script tag.
    payload = json.dumps({"books": catalog, "texts": searchable}, ensure_ascii=False)
    template = (SKILL / "scripts" / "reader.html").read_text(encoding="utf-8")
    if template.count("<!-- LIBRARY_DATA -->") != 1:
        raise ValueError("Missing offline reader template marker.")
    write(
        directory / "reader.html",
        template.replace("<!-- LIBRARY_DATA -->", payload.replace("<", r"\u003c")),
    )
    inventory = {
        p.relative_to(directory).as_posix(): digest(p)
        for p in sorted(directory.rglob("*"))
        if p.is_file()
    }
    write(directory / "checksums.json", json.dumps(inventory, indent=2))
    verify(directory)


def sources(pdfs, markdown):
    items = []
    for path in pdfs:
        path = path.expanduser().resolve()
        if not path.is_file() or path.suffix.lower() != ".pdf":
            raise ValueError(f"Expected a local PDF file: {path}")
        items.append(path)
    if markdown:
        root = markdown.expanduser().resolve()
        saved = []
        for item in sorted(root.glob("*/*/book.json")):
            book = json.loads(item.read_text(encoding="utf-8"))
            if book.get("source_sha256") in EDITIONS:
                saved.append(item)
        if not saved:
            raise ValueError(
                "No recognized book.json editions under the selected manuals-markdown directory."
            )
        items.extend(saved)
    if not items:
        raise ValueError("Supply one or more local PDFs or use --from-markdown.")
    return items


def bundle(folder, archive):
    with zipfile.ZipFile(archive, "x") as output:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                method = (
                    zipfile.ZIP_STORED
                    if path.suffix == ".png"
                    else zipfile.ZIP_DEFLATED
                )
                output.write(
                    path,
                    path.relative_to(folder.parent).as_posix(),
                    compress_type=method,
                )
    with zipfile.ZipFile(archive) as check:
        if check.testzip():
            raise ValueError("The archive failed its integrity check.")


def build(args):
    items = sources(args.pdf, args.from_markdown)
    destination = args.output.expanduser().resolve()
    if destination == SKILL or SKILL in destination.parents:
        raise ValueError("Choose an output directory outside the installed skill.")
    if any(
        (ancestor / ".git").exists() for ancestor in (destination, *destination.parents)
    ):
        raise ValueError("Choose a private output directory outside a Git checkout.")
    destination.mkdir(parents=True, exist_ok=True, mode=0o700)
    name = "miata-manual"
    archive = "miata-manual-private.zip"
    targets = [name, archive] if args.zip else [name]
    for target in targets:
        if os.path.lexists(destination / target):
            raise ValueError(
                f"{target} already exists. Choose a fresh output directory."
            )
    with tempfile.TemporaryDirectory(dir=destination) as temp:
        stage = Path(temp)
        root = stage / name
        root.mkdir(mode=0o700)
        # Copy only known public skill assets, even if called from an existing private skill.
        for resource in (
            "SKILL.md",
            "LICENSE",
            "scripts/manual.py",
            "scripts/books.py",
            "scripts/build_library.py",
            "scripts/reader.html",
        ):
            (root / resource).parent.mkdir(exist_ok=True)
            shutil.copyfile(SKILL / resource, root / resource)
        for ref in (SKILL / "references").rglob("*.md"):
            copy = root / ref.relative_to(SKILL)
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ref, copy)
        write(root / ".gitignore", "# Private local installation\n*\n")
        directory = root / DATA
        catalog = {}
        searchable = {}
        for item in items:
            add_book(directory, item, catalog, searchable, args.ocr, args.dpi)
        write_library(directory, catalog, searchable)
        if args.zip:
            bundle(root, stage / archive)
            (stage / archive).chmod(0o600)
        for target in targets:
            (stage / target).rename(destination / target)
    print(f"Open {destination / name / DATA / 'reader.html'}")
    print(
        f"Use {destination / name / 'SKILL.md'} with your assistant. Keep this copy private."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "pdf", nargs="*", type=Path, help="One or more private PDF files"
    )
    parser.add_argument(
        "--from-markdown",
        type=Path,
        help="Existing manuals-markdown folder with checksummed book.json editions",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Private parent directory for the new miata-manual folder",
    )
    parser.add_argument(
        "--zip", action="store_true", help="Also save a private installation archive"
    )
    parser.add_argument(
        "--ocr",
        choices=["auto", "always", "never"],
        default="auto",
        help="Tesseract for PDFs. Auto uses it for textless pages if installed",
    )
    parser.add_argument(
        "--dpi", type=int, default=200, help="PDF rendering resolution, default 200"
    )
    args = parser.parse_args()
    if args.dpi < 72 or args.dpi > 600:
        parser.error("Choose a rendering resolution from 72 to 600 DPI.")
    try:
        build(args)
    except (OSError, KeyError, ValueError, TypeError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Could not build the library: {error}\n")


if __name__ == "__main__":
    main()
