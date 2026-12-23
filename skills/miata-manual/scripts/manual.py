"""Find pages in a local PDF or use an existing Miata Markdown library."""

import argparse
import os
import subprocess
from pathlib import Path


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


def library_root():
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
    search = commands.add_parser(
        "search", help="Find a phrase in a local PDF with pdftotext"
    )
    search.add_argument("pdf", type=Path)
    search.add_argument("phrase")
    commands.add_parser("index", help="Print the Markdown library contents path")
    hybrid = commands.add_parser("hybrid", help="Search the prepared local index")
    hybrid.add_argument("question")
    hybrid.add_argument("--year", type=int)
    hybrid.add_argument("--market")
    hybrid.add_argument(
        "--details", help="Known trim, equipment or other vehicle details"
    )
    args = parser.parse_args()

    if args.command == "search":
        search_pdf(args.pdf, args.phrase)
    elif args.command == "index":
        print(library_root() / "manuals-markdown" / "README.md")
    else:
        run_hybrid(args)


if __name__ == "__main__":
    main()
