# Miata Maintenance Skill

Use **`miata-manual`** to find a repair procedure, identify a fastener or trace a wiring fault on an early Mazda MX-5 Miata.

**For complete page access**, [build a private copy from your own manuals](#build-your-private-library). It includes one Markdown file and one page image per source page, plus an offline reader with search, zoom and rotation. The finished skill runs without the PDFs, a server or an AI subscription.

**The public install** includes [45 offline Markdown guides](skills/miata-manual/references/README.md), four page maps, a [1999 diagnostic chart finder](skills/miata-manual/references/1999/code-index.md) and the tools to build that private copy. Factory pages, transcriptions and diagrams stay off GitHub. The community guides cover selected jobs.

| Car and source | Examples |
| --- | --- |
| **1990 NA** · Workshop manual | [Service intervals](skills/miata-manual/references/1990/maintenance-schedules.md), [oil and filter changes](skills/miata-manual/references/1990/engine-oil.md), [clutch checks](skills/miata-manual/references/1990/clutch-and-transmission.md) |
| **1999 NB** · Workshop manual | [Crank pulley fasteners](skills/miata-manual/references/1999/engine-mechanical.md), [diagnostic codes](skills/miata-manual/references/1999/trouble-codes.md), [coolant service](skills/miata-manual/references/1999/oil-and-cooling.md) |
| **2000 NB** · Wiring book | [Reading a connector drawing](skills/miata-manual/references/2000/reading-wiring.md), [starting circuit](skills/miata-manual/references/2000/engine-and-chassis.md), [fog lights and switches](skills/miata-manual/references/2000/lights-and-accessories.md) |
| **2004 NB** · Owner's manual | [Standard vs. MAZDASPEED schedules](skills/miata-manual/references/2004/maintenance-schedules.md), [fuses](skills/miata-manual/references/2004/battery-fuses-and-lights.md), [tires and wheels](skills/miata-manual/references/2004/wheels-and-tires.md) |

Also included are a [1990 US parts lookup](skills/miata-manual/references/1990/parts-catalog.md) and a [guide to Mazda's service bulletins on fluid flushes and other add-ons](skills/miata-manual/references/maintenance/service-offers.md).

Browse all 309 topic sections under [`skills/miata-manual/references/`](skills/miata-manual/references/). The page maps cover the entire [1,273-page 1990 file](skills/miata-manual/references/pages-1990.md), [739-page 1999 workshop file](skills/miata-manual/references/pages-1999.md), [89-page 2000 wiring book](skills/miata-manual/references/pages-2000.md) and [283-page 2004 owner's manual](skills/miata-manual/references/pages-2004.md). Other editions can have different page numbers and specifications. Check the [source guide](skills/miata-manual/references/sources.md) for applicability.

## Install

For agents supported by the [Skills CLI](https://github.com/vercel-labs/skills), run this from your project with Node.js 22.20 or later and `npx` available.

```sh
npx skills add christopherarter/miata-maintenance-skill --skill miata-manual
```

Choose your agent if prompted. Add `-g` for a user-wide installation. To preview the available skill first, run `npx skills add christopherarter/miata-maintenance-skill --list`.

**Manual install** works with any harness that loads [Agent Skills](https://agentskills.io/specification). [Download the ZIP](https://github.com/christopherarter/miata-maintenance-skill/archive/refs/heads/main.zip) and extract it, or clone this repository. Copy the entire [`skills/miata-manual`](skills/miata-manual) folder into your harness's skills directory. The resulting path should end in `miata-manual/SKILL.md`. Keep `references/`, `scripts/` and `LICENSE` alongside it.

Reload skills or start a new session if needed. An assistant without a skills installer can use [SKILL.md](skills/miata-manual/SKILL.md) and the [topic index](skills/miata-manual/references/README.md) directly. Give it access to the extracted folder, or attach the matching Markdown guide from the index.

## Build your private library

From the installed `miata-manual` folder, use Python 3.7+ and the [Poppler utilities](https://poppler.freedesktop.org/) `pdfinfo`, `pdftotext` and `pdftoppm`. For scanned books, install [Tesseract](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html) with English data for local text recognition. Substitute paths to publications you have permission to use. You can supply one file or several in the same command.

```sh
python3 scripts/build_library.py --output "$HOME/Miata-Offline" --zip "/path/to/workshop.pdf" "/path/to/wiring.pdf"
```

Open `Miata-Offline/miata-manual/manuals-markdown/reader.html` in a browser, or start at `manuals-markdown/README.md` inside the generated skill. Use the generated `miata-manual` folder in your harness for full page access. Keep the folder and `miata-manual-private.zip` private. Check your harness's file handling before granting it access.

The builder preserves all pages in the input, including blanks. It adds page maps and job links only when the file matches a known edition. Other PDFs still get a reader, numbered pages, images and available text. A page absent from a source file or an overhaul book published separately requires its own source. The 1999 workshop book lists companion publications on file page 2.

See [offline setup and verification](skills/miata-manual/references/offline.md) for Windows, existing Markdown libraries, OCR options, checksums and troubleshooting.

## Try it

Start a new session and try one of these prompts. The guides work without a PDF, network access, Python or a database.

> Use miata-manual offline. Where is the fuel door release on a US 2004 MX-5? Cite the printed page and the PDF page.

The answer should point to the [keys and refueling guide](skills/miata-manual/references/2004/keys-and-refueling.md) and [printed page 3-16, PDF page 55](https://www.mazdausa.com/siteassets/global-resources/vehicle-resources/owner-manuals/2004/mx-5/2004-mx-5-owners-manual.pdf#page=55).

> My 1999 US Miata mostly makes short trips. Which schedule applies, and how often should I change the oil?

> My 2000 Miata has cruise control. Which connector should I look for on the fog light switch diagram?

> The shop quoted a transmission flush. What does Mazda's guidance say, and does the bulletin cover my model year?

Only share material you have permission to share. For private documents, check how your assistant handles files before attaching them.

## Optional local tools

Run these examples from the installed `miata-manual` folder with Python 3.7 or later. Substitute your Python launcher (such as `py -3` on Windows) and your own paths.

**Search the included guides.** Use a few keywords. The command prints the guide, line number and section heading for each match. Read the whole section for conditions and source pages. Omit the year for bulletins and cross-year lookups.

```sh
python3 scripts/manual.py index
python3 scripts/manual.py find "crank pulley" --year 1999
python3 scripts/manual.py find "fuel door" --year 2004
python3 scripts/manual.py find "transmission flush"
python3 scripts/manual.py chart P0705
python3 scripts/manual.py page 1999 01-10-6
```

`chart` covers 92 distinct powertrain codes with diagnostic charts in the 1999 edition. It separates the two P0705 charts by gearbox and flags conflicts such as P0462 and P0463. `page` translates a printed locator or file number using the edition map. Both commands point to the actual pages when a matching private copy is installed.

**Search every page of a private build.** Run these from the generated skill folder. Use a book ID printed by `books`.

```sh
python3 scripts/manual.py books
python3 scripts/manual.py lookup "timing belt" --book 1999
python3 scripts/manual.py verify
```

**Search your own PDF.** If you have Poppler's `pdftotext` on your PATH, supply the path to a searchable PDF.

```sh
python3 scripts/manual.py search "/path/to/owners.pdf" "fuel-filler lid release"
```

The helper prints matching PDF page links without saving extracted text. Search is case-insensitive. Scanned pages may need visual inspection or OCR. You can always use your PDF viewer instead.

**Use an existing Markdown library.** Set `MIATA_MANUAL_ROOT` in the assistant's environment to the absolute path of the folder **containing** `manuals-markdown/README.md`. You can check the path in a POSIX shell with this command.

```sh
MIATA_MANUAL_ROOT="/path/to/library" python3 scripts/manual.py index
```

Without the variable, `index` checks the skill's parent directories for an existing library, then defaults to the included topic index. The `find` command always searches the included guides.

**Existing hybrid reader users** can still use `python3 scripts/manual.py hybrid "Where is the fuel door release?" --year 2004`. This executes code from the project explicitly selected by `MIATA_MANUAL_ROOT`. Only point it at a trusted installation with its own `manual_hub` environment, models and `markdown-v13` index. These separate components are optional and aren't distributed here.

## How the guides are prepared

The guides group related questions by task. The repository excludes PDFs, page images, raw OCR, transcriptions and private search indexes. For repairs, check the complete procedure, safety warnings and illustrations in the publication that matches your car.

Two independent AI reviewers checked each guide and page map against the source material without seeing each other's findings. The checks covered wording, page locations and relevant illustrations, units, model differences, conditions and warnings. Revised passages received independent follow-up checks. Private imports have automated file checks only. Neither process certifies a repair procedure or guarantees that OCR is correct.

When two pages disagree, the guide identifies the conflict so you can check it. See the [1990 spare tire listings](skills/miata-manual/references/1990/wheels-and-steering.md) or the [1999 EVAP code references](skills/miata-manual/references/1999/trouble-codes.md).

If you spot an error, [open an issue](https://github.com/christopherarter/miata-maintenance-skill/issues) with the guide, heading, vehicle details, publication number, page and proposed correction. Please leave copyrighted scans and personal information out of the report.

## Community information, copyright and safety

This is an independent community project for informational purposes only. It has no affiliation with or endorsement from Mazda. It does not replace the applicable factory service information or a qualified technician's judgment.

**AI can make mistakes.** An assistant can misread a table, confuse units or model years, overlook a warning or cite the wrong page. Scans and OCR can contain errors. The skill and any information it produces are provided **as is, without warranty of any kind**, including accuracy, completeness, currency or fitness for a particular purpose.

Before working on a vehicle, verify the procedure, specifications and safety precautions in the current manufacturer information for your exact car. If anything is unclear or safety is at stake, stop and consult a qualified technician.

All copyright holders retain their rights. Manuals, bulletins, diagrams, images, trademarks and other third-party materials belong to their respective owners. The [MIT license](LICENSE) covers this project's original code and documentation only. Links and citations grant no permission to copy or redistribute third-party material.
