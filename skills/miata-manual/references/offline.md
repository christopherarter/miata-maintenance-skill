# Build a private Miata manual library

The public skill includes community guides and page maps. To open entire procedures, illustrated parts lists, wiring diagrams and tables offline, give the builder your own copies of the publications. It works locally. It has no download step and never needs a model, account or API key.

## Prepare the inputs

1. Use publications you have permission to use. Check the model year, VIN range, market, equipment and revision. See [where to find the right publication](sources.md).
2. Run the commands below from the installed `miata-manual` folder, next to `SKILL.md`. Use Python 3.7 or later. PDF import needs [Poppler](https://poppler.freedesktop.org/) with `pdfinfo`, `pdftotext` and PNG-capable `pdftoppm` on your PATH. For scans, install [Tesseract](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html) with English language data before importing.
3. Choose a new private destination outside Git and your installed skill. Leave enough space for full-page PNGs and, if selected, a second copy in the ZIP. A large workshop book can take considerable time to render and recognize. Preserve your source files for future builds.

## Make a copy

Supply all the PDFs you want together. A single PDF also works. Paths with spaces need quotes. On macOS or Linux, for example, run the following from the skill folder.

```sh
python3 scripts/build_library.py --output "$HOME/Miata-Offline" --zip "/path/to/workshop.pdf" "/path/to/wiring.pdf"
```

On Windows with the Python launcher, use PowerShell.

```powershell
py -3 scripts/build_library.py --output "$HOME\Miata-Offline" --zip "D:\Manuals\Workshop.pdf"
```

The default `--ocr auto` uses the PDF text layer and runs Tesseract on pages without text if available. `--ocr always` adds OCR even when a page has a partial text layer. `--ocr never` keeps any existing text and still renders every page. Use `--dpi 300` for finer diagrams if the default of 200 DPI loses detail. Higher resolution requires more disk space. Omit `--zip` to save just the folder.

A file with a recognized SHA-256 checksum gets its edition map and links by job. The supported copies are the [1990 combined workshop volume](pages-1990.md), [1999 on-car workshop volume](pages-1999.md), [2000 wiring book](pages-2000.md), [2004 owner's manual](pages-2004.md) and [superseded 2018 bulletin](maintenance/service-offers.md). A new scan, changed cover or edited file gets a `pdf-` identifier. Use its own contents and physical page numbers. No model or page mapping is inferred from its name.

## Read and verify

Open `Miata-Offline/miata-manual/manuals-markdown/reader.html` directly in a current browser. Keep it beside the folders it references. Pick the book, search by keyword, or enter a file page number or locator in the page box and press Enter. The arrow keys move one page at a time. Use the rotate control for sideways sheets and **Text** for search text. On a phone, **Browse** opens the book selector and search. If local scripts or images are blocked, open the Markdown index instead.

In a file browser or Markdown reader, start at `manuals-markdown/README.md`. A book's contents link to its job ranges and every single page. Page files link to the adjacent pages and full-size image. File numbers begin at 1, count covers and blanks, and may differ from the labels printed on the paper.

In the **generated** `miata-manual` directory, run the following. Replace the book ID with one from `books`.

```sh
python3 scripts/manual.py verify
python3 scripts/manual.py books
python3 scripts/manual.py lookup "timing belt" --book 1999
python3 scripts/manual.py page 1999 204
python3 scripts/manual.py page 1999 01-10-6
python3 scripts/manual.py chart P0705
```

Verification checks the saved files against their build checksums. It cannot detect an error already in the source, a missing sheet in the supplied book, an incorrect OCR value or an outdated procedure. When a search misses a diagram, browse the range or try the printed identifier. Verify the entire job, including warnings, units and callouts, on the page images. If a detail is unclear, check the original or current service information.

## Give an assistant access

Copy the **generated** `miata-manual` folder into the harness's skills directory or point it at that folder. Keep a single active copy of the skill. Alternatively, leave the public installation in place and set `MIATA_MANUAL_ROOT` to the absolute path of the generated `miata-manual` folder, which contains `manuals-markdown`. That variable takes precedence over automatic discovery. A harness with only file access can open the Markdown index directly.

Keep the entire generated folder and ZIP private. Neither is encrypted. Avoid committing a private copy, putting it in a shared project or uploading it to a service without checking document permissions and how the service uses files. The public project's license covers its own code and writing. Third-party rights stay with their owners.

## Existing Markdown archives

If you already have a compatible archive with `manuals-markdown/<source>/<revision>/book.json`, per-page checksums, `pages/NNNN.md` and `images/NNNN.png`, use the command below. This route requires only Python and preserves the saved page images exactly.

```sh
python3 scripts/build_library.py --from-markdown "/path/to/manuals-markdown" --output "$HOME/Miata-Offline" --zip
```

This archive importer selects the five recognized editions when present, skips unrelated material and checks each selected page and image against its recorded checksum. It rejects duplicate editions, missing pages and altered files. Other PDF editions can be supplied as additional positional arguments. A folder of arbitrary Markdown files has no such page mapping. To browse an existing library directly without conversion, set `MIATA_MANUAL_ROOT` to the directory containing `manuals-markdown/README.md` and use `python3 scripts/manual.py index`.

## Troubleshooting

- **Destination already exists.** Select a new output folder. A rebuild leaves your existing library and source PDFs untouched.
- **No searchable text.** Check that Tesseract can read English with `tesseract --list-langs`. If the PDF has a partial text layer, try `--ocr always` in a fresh build. The page images remain available without OCR.
- **A locator fails.** Confirm the book ID and revision. Some pages are unnumbered and some scans skip a printed label. Jump by file number in those cases.
- **A page or checksum fails.** Re-extract the entire archive to a fresh location, or rebuild from the source. Check the full path reported by `index` if your assistant keeps opening an older library.

This independent community project provides information as is, without warranty of accuracy, completeness or suitability. AI can make mistakes. Get qualified help for work you cannot verify safely.
