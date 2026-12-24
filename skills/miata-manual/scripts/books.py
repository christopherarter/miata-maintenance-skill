"""Read the portable manual format. Local paths come from validated IDs and numbers."""

import hashlib
import json
import math
import re
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
DATA = "manuals-markdown"
CATALOG = "catalog.json"
VERSION = 1


# These identifiers select navigation aids, never a download or a guessed model year.
EDITIONS = {
    "e50f60ffb4bb397c87995835b461623f5423ff9b531ca745fc9fcfceeecb7af4": (
        "1990",
        "1990 workshop file · 1193-10-89C, wiring insert and US parts",
        1273,
    ),
    "c1038856441d3d6e26e5c74b177dc692e00122c3e897bd828c952ca1309d9149": (
        "1999",
        "1999 workshop manual · 1593-10-97K",
        739,
    ),
    "5fd649627f1b657f009a7fb96ade57799a37d11eddcf8f488e8ac6a4c022b8df": (
        "2000",
        "2000 wiring diagram · 5455-1U-99G",
        89,
    ),
    "01917ffb707c339278c819144813dd0075e1da510882099be1a65d058b0acea6": (
        "2004",
        "2004 owner's manual · 8T02-EA-03L",
        283,
    ),
    "11f740c93fd1434e1c8125774384412ef17ac39523b0bbab53f9a21bc6983003": (
        "tsb-2018",
        "Superseded maintenance bulletin · 00-001/18",
        3,
    ),
}


def sections(key, count):
    """Load the same Markdown map that a file-only assistant can read."""
    if key == "tsb-2018":
        return [(1, count, "", "Historical bulletin. See service offers for updates.")]
    if key.startswith("pdf-"):
        return [(1, count, "", "User-supplied edition. Check its own contents.")]
    source = SKILL / "references" / f"pages-{key}.md"
    rows = []
    expected = 1
    for line in source.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\| \d", line):
            continue
        span, label, topic = [s.strip() for s in line.strip("|").split("|")]
        bounds = span.split("–")
        first, last = int(bounds[0]), int(bounds[-1])
        if first != expected or last < first:
            raise ValueError(f"Unexpected page range {span} in {source.name}")
        rows.append((first, last, "" if label == "—" else label, topic))
        expected = last + 1
    if expected != count + 1:
        raise ValueError(f"Check page count for {source.name}")
    return rows


def locator(label, delta):
    if not label:
        return ""
    base, number = label.rsplit("-", 1)
    return f"{base}-{int(number) + delta}"


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as data:
        for block in iter(lambda: data.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def charts():
    """Index actual chart starts, even if the scan's OCR mangled the code."""
    source = SKILL / "references/1999/code-index.md"
    rows = {}
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| P"):
            continue
        codes, pos, detail = [cell.strip() for cell in line.strip("|").split("|")]
        for code in codes.split():
            if not re.fullmatch("P[0-9]{4}", code):
                raise ValueError(f"Invalid diagnostic code {code}")
            rows.setdefault(code, []).append(
                {"number": int(pos), "topic": f"{codes} · {detail}"}
            )
    return rows


def chart_lookup(code, directory=None):
    code = code.upper().strip()
    rows = charts().get(code, [])
    if code in {
        "P0422",
        "P0442",
        "P0462",
        "P0463",
        "P0705",
        "P0100",
        "P0120",
        "P0504",
        "P0500",
    }:
        source = (SKILL / "references/1999/code-index.md").read_text(encoding="utf-8")
        for line in source.splitlines():
            if line.startswith("**") and code in line:
                print(line.replace("**", ""))
    if not rows:
        raise SystemExit(
            "No matching chart in this index. Verify the code and edition."
        )
    books = catalog(directory) if directory and (directory / CATALOG).is_file() else {}
    print("1999 workshop · 1593-10-97K · chart starts only. Check all continuations.")
    for row in rows:
        print(f"File p. {row['number']}  {row['topic']}")
        if "1999" in books:
            print(describe(directory, "1999", books["1999"], row["number"]))


def public_page(key, reference):
    """Use edition metadata only when the private copy is unavailable."""
    known = {book[0]: book for book in EDITIONS.values()}
    if key not in known:
        raise SystemExit("Choose an edition from " + ", ".join(known))
    _, title, count = known[key]
    pages = [
        {"label": locator(label, n - first), "section": topic}
        for first, last, label, topic in sections(key, count)
        for n in range(first, last + 1)
    ]
    n = locate({"pages": pages}, reference)
    hint = " · locator " + pages[n - 1]["label"] if pages[n - 1]["label"] else ""
    print(f"{title} · file p. {n}{hint}\n{pages[n - 1]['section']}")
    print("Map only. Open the matching publication to verify the page.")


def page_paths(folder, number):
    return folder / f"pages/{number:04}.md", folder / f"images/{number:04}.png"


def catalog(directory):
    path = directory / CATALOG
    if not path.is_file():
        raise SystemExit(
            "No portable catalog here. Open the library's README.md or use "
            "scripts/build_library.py to make a private skill."
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("format") != VERSION or not data.get("books"):
        raise SystemExit("Unsupported or empty manual catalog.")
    for key, book in data["books"].items():
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", key) or not book["pages"]:
            raise SystemExit("Invalid book ID or empty book.")
    return data["books"]


def select(books, key):
    if key is None:
        return books
    if key not in books:
        raise SystemExit("Choose a book ID from " + ", ".join(books))
    return {key: books[key]}


def locate(book, reference):
    """A bare integer means file position. Section labels are navigation hints."""
    label = reference.strip().upper().replace("–", "-").replace("—", "-")
    if re.fullmatch(r"[0-9]+", label):
        number = int(label)
        if 1 <= number <= len(book["pages"]):
            return number
    elif label:
        matches = [
            n for n, page in enumerate(book["pages"], 1) if page["label"] == label
        ]
        if len(matches) == 1:
            return matches[0]
    raise SystemExit(
        f"Unknown or ambiguous locator. Choose a file page from 1 to {len(book['pages'])} "
        "or check the edition index."
    )


def describe(directory, key, book, number):
    page = book["pages"][number - 1]
    md, img = page_paths(directory / key, number)
    if not md.is_file() or not img.is_file():
        raise SystemExit(f"Incomplete copy of {key} page {number}. Run verify.")
    hint = " · locator " + page["label"] if page["label"] else ""
    return (
        f"{book['title']} · file p. {number}{hint} · {page['heading']}\n  {md}\n  {img}"
    )


def text_body(path):
    text = path.read_text(encoding="utf-8")
    content = text.partition("<!-- search-text -->\n")[2]
    return content.partition("\n")[2].rstrip().rsplit("\n", 1)[0]


def rank(directory, books, query, keywords):
    """Rank keyword matches across complete page text. Never use OCR as evidence."""
    terms = keywords(query)
    if not terms:
        raise SystemExit("Enter keywords, a part number or a diagnostic code.")
    phrase = " ".join(query.casefold().split())
    scores = []
    hits = {t: 0 for t in terms}
    count = 0
    for key, book in books.items():
        for n, page in enumerate(book["pages"], 1):
            count += 1
            path, _ = page_paths(directory / key, n)
            body = text_body(path)
            heading = keywords(page["heading"])
            jobs = terms & keywords(" ".join(page.get("jobs", [])))
            section = jobs | (terms & keywords(page["section"]))
            words = terms & (keywords(body) | heading)
            if not words and not section:
                continue
            for term in words | section:
                hits[term] += 1
            exact = phrase in " ".join(body.casefold().split())
            scores.append(
                (key, n, words, (heading & terms) | jobs, section - words, exact)
            )
    weights = {t: math.log1p(count / (hits[t] + 1)) for t in terms}

    def score(hit):
        _, _, words, heading, extra, exact = hit
        value = sum(weights[t] for t in words) + 0.25 * sum(weights[t] for t in extra)
        return (
            len(words | extra) == len(terms),
            len(words) + 0.7 * len(heading),
            exact,
            value,
            len(words),
        )

    return sorted(scores, key=score, reverse=True)


def verify(directory):
    """Detect any missing or changed pages, images, indexes and reader files."""
    records = json.loads((directory / "checksums.json").read_text(encoding="utf-8"))
    required = {CATALOG, "README.md", "reader.html"}
    books = catalog(directory)
    for key, book in books.items():
        required.add(f"{key}/README.md")
        for n in range(1, len(book["pages"]) + 1):
            for path in page_paths(directory / key, n):
                required.add(path.relative_to(directory).as_posix())
    if set(records) != required:
        raise SystemExit("The file inventory does not match the catalog.")
    for name in sorted(required):
        path = directory / name
        if not path.is_file() or digest(path) != records[name]:
            raise SystemExit(f"Missing or changed file: {name}")
    total = sum(len(b["pages"]) for b in books.values())
    print(
        f"Verified {len(books)} books, {total} Markdown pages and {total} page images."
    )


def run(args, root, keywords):
    directory = root / DATA
    if args.command == "verify":
        return verify(directory)
    books = select(catalog(directory), getattr(args, "book", None))
    if args.command == "books":
        for key, book in books.items():
            print(f"{key}  {book['title']}  ({len(book['pages'])} pages)")
        print(directory / "reader.html")
    elif args.command == "page":
        book = books[args.book]
        number = locate(book, args.reference)
        print(describe(directory, args.book, book, number))
    else:
        if args.limit < 1:
            raise SystemExit("Use a positive result limit.")
        if "1999" in books and re.fullmatch(r"[Pp][0-9]{4}", args.keywords.strip()):
            if (
                args.keywords.strip().upper() in charts()
                or args.keywords.strip().upper() in {"P0422", "P0100", "P0120", "P0504"}
            ):
                return chart_lookup(args.keywords, directory)
        results = rank(directory, books, args.keywords, keywords)
        if not results:
            raise SystemExit(
                "No match in text. Try fewer keywords or browse the drawings."
            )
        print(
            "Search leads only. Check each page image, its neighbors and any warnings."
        )
        for key, n, words, _, extra, _ in results[: args.limit]:
            print(describe(directory, key, books[key], n))
            missing = keywords(args.keywords) - words
            if missing:
                print("  Absent from page text: " + ", ".join(sorted(missing)))
