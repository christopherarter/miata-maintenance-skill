"""Read an offline manual, search the community guides or check a local PDF."""

import argparse
import os
import re
import subprocess
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
REFERENCES = SKILL / "references"


def keywords(text):
    """Normalize punctuation, common names and simple plurals for lookup."""
    text = text.casefold().replace("crankshaft", "crank")
    text = re.sub(
        r"\b(?:gas|fuel)[ -](?:filler[ -])?(?:door|lid)\b", "fuel filler lid", text
    )
    text = re.sub(r"\bair[ -]?bags?\b", "airbag", text)
    text = re.sub(r"\bobd[ -]?(?:ii|2)\b", "obd2", text)
    text = re.sub(r"\b(?:wheel[ -])?lug(?:[ -]?nuts?)?\b", "wheel nut", text)
    text = re.sub(r"\bn·m\b", "torque n·m", text)
    text = re.sub(r"\b(?:a/c|air[ -]conditioning)\b", "ac", text)
    return {
        word[:-1]
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss")
        else word
        for word in re.findall(r"\w+", text)
    }


def find_sections(query, year=None):
    """Rank sections that contain all keywords, favoring heading matches."""
    terms = keywords(query)
    if not terms:
        raise SystemExit("Enter one or more keywords.")
    results = []
    related = []
    for path in sorted(REFERENCES.glob("*/*.md")):
        if year is not None and path.parent.name != str(year):
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        title = keywords(lines[0]) if lines else set()
        starts = [i for i, line in enumerate(lines) if line.startswith("## ")]
        for first, end in zip(starts, starts[1:] + [len(lines)]):
            heading = lines[first][3:]
            section = keywords(" ".join(lines[first:end]))
            score = len(terms & keywords(heading))
            if terms <= section:
                results.append((score, path, first + 1, heading))
            elif score and terms <= (section | title):
                # A guide about brakes may only say "pad thickness" in the section.
                related.append((score, path, first + 1, heading))
    return sorted(results or related, key=lambda result: -result[0])


def find_guides(query, year):
    results = find_sections(query, year)
    if not results:
        raise SystemExit(
            "No matching guide section. Try fewer keywords or consult the correct manual."
        )
    for _, path, line, heading in results:
        print(f"{path.relative_to(SKILL)}:{line}  {heading}")


def normalize(text):
    return " ".join(text.casefold().split())


def search_pdf(path, phrase):
    """Print candidate physical page numbers without saving extracted text."""
    query = normalize(phrase)
    if not query:
        raise SystemExit("Enter a nonempty phrase to find.")
    path = path.expanduser().resolve()
    if not path.is_file():
        raise SystemExit(f"PDF not found: {path}")
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"],
            stdout=subprocess.PIPE,
            check=True,
        )
    except FileNotFoundError:
        raise SystemExit("Install Poppler's pdftotext or search the PDF in a viewer.")
    except subprocess.CalledProcessError:
        raise SystemExit("Could not extract text. Open the PDF in a viewer.")

    # Poppler separates physical pages with form feeds, including blank pages.
    pages = result.stdout.decode("utf-8", errors="replace").split("\f")
    if not any(page.strip() for page in pages):
        raise SystemExit("No text extracted. Inspect the scanned pages or use OCR.")
    found = False
    for number, page in enumerate(pages, start=1):
        if query in normalize(page):
            print(f"PDF page {number}: {path.as_uri()}#page={number}")
            found = True
    if not found:
        raise SystemExit(
            "No match in extracted text. Try a shorter phrase or check the scan."
        )


def library_root(*, required=True):
    configured = os.environ.get("MIATA_MANUAL_ROOT")
    if configured and not Path(configured).expanduser().is_absolute():
        raise SystemExit("MIATA_MANUAL_ROOT must be an absolute path.")
    candidates = (
        [Path(configured).expanduser().resolve()]
        if configured
        else Path(__file__).resolve().parents
    )
    for root in candidates:
        if (root / "manuals-markdown" / "README.md").is_file():
            return root
    if not required and not configured:
        return None
    raise SystemExit(
        "Set MIATA_MANUAL_ROOT to the manual project containing manuals-markdown/README.md."
    )


def run_hybrid(args):
    # Never launch Python from a project discovered by walking parent directories.
    if not os.environ.get("MIATA_MANUAL_ROOT"):
        raise SystemExit(
            "Hybrid requires MIATA_MANUAL_ROOT set to a trusted reader project."
        )
    root = library_root()
    build = "markdown-v13"
    executable = "Scripts/python.exe" if os.name == "nt" else "bin/python"
    python = root / ".venv" / executable
    database = root / ".manual-data" / build / "manuals.lancedb"
    if not python.is_file() or not database.is_dir():
        raise SystemExit(
            f"Hybrid search requires the prepared reader and {build} index in {root}. "
            "Use the index command to browse the Markdown library."
        )
    options = []
    for name in ("year", "market", "details"):
        value = getattr(args, name)
        if value is not None:
            options.extend([f"--{name}", str(value)])
    # The reader resolves its model configuration from the project directory.
    os.chdir(root)
    command = [str(python), "-m", "manual_hub", "--build", build, "search"]
    os.execv(python, [*command, "--mode", "hybrid", *options, "--", args.question])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("find", help="Find sections in the bundled guides")
    find.add_argument("keywords", help="One or more keywords, e.g. 'crank pulley'")
    find.add_argument("--year", type=int, help="Restrict to an exact model year")
    search = commands.add_parser(
        "search", help="Find a phrase in a local PDF with pdftotext"
    )
    search.add_argument("pdf", type=Path)
    search.add_argument("phrase")
    commands.add_parser("index", help="Print the local or bundled Markdown index path")
    commands.add_parser("books", help="List private book IDs and the offline reader")
    chart = commands.add_parser("chart", help="Locate 1999 diagnostic chart starts")
    chart.add_argument("code", help="Powertrain code, e.g. P0705")
    page = commands.add_parser("page", help="Open a file-page or printed-page locator")
    page.add_argument("book", help="ID from books")
    page.add_argument(
        "reference", help="File number or section label, e.g. 204 or 01-10-6"
    )
    lookup = commands.add_parser(
        "lookup", help="Rank pages in the full private library"
    )
    lookup.add_argument("keywords")
    lookup.add_argument("--book", help="Restrict to one book ID")
    lookup.add_argument("--limit", type=int, default=5)
    commands.add_parser(
        "verify", help="Check a private library against its original build"
    )
    hybrid = commands.add_parser("hybrid", help="Search the prepared local index")
    hybrid.add_argument("question")
    hybrid.add_argument("--year", type=int)
    hybrid.add_argument("--market")
    hybrid.add_argument(
        "--details", help="Known trim, equipment or other vehicle details"
    )
    args = parser.parse_args()

    if args.command == "find":
        find_guides(args.keywords, args.year)
    elif args.command == "search":
        search_pdf(args.pdf, args.phrase)
    elif args.command == "index":
        root = library_root(required=False)
        directory = root / "manuals-markdown" if root else REFERENCES
        print(directory / "README.md")
    elif args.command in {"books", "page", "lookup", "verify", "chart"}:
        import books

        root = library_root(required=False)
        directory = root / books.DATA if root else None
        if args.command == "chart":
            return books.chart_lookup(args.code, directory)
        if args.command == "page" and (
            not directory or not (directory / books.CATALOG).is_file()
        ):
            return books.public_page(args.book, args.reference)
        if not root:
            raise SystemExit(
                "No private library. See references/offline.md for setup "
                "or use find for community guides."
            )
        try:
            books.run(args, root, keywords)
        except (OSError, KeyError, TypeError, ValueError) as error:
            raise SystemExit(f"Cannot read the private library: {error}")
    else:
        run_hybrid(args)


if __name__ == "__main__":
    main()
