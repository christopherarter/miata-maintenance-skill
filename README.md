# Miata Maintenance Skill

Ask an AI assistant a Mazda MX-5 Miata question and get a citation you can check in the manual. The **`miata-manual`** skill helps the assistant match the year, market and equipment, read the relevant page and flag details it can't verify.

Use a PDF, a photo of a page, a local Markdown library or an accessible online manual. **No manuals are bundled.** The basic workflow needs no scripts, API key, database or particular AI provider.

## Install

For agents supported by the [Skills CLI](https://github.com/vercel-labs/skills), run this from your project with Node.js 22.20 or later and `npx` available.

```sh
npx skills add christopherarter/miata-maintenance-skill --skill miata-manual
```

Choose your agent if prompted. Add `-g` for a user-wide installation. To preview the available skill first, run `npx skills add christopherarter/miata-maintenance-skill --list`.

**Manual install** works with any harness that loads [Agent Skills](https://agentskills.io/specification). [Download the ZIP](https://github.com/christopherarter/miata-maintenance-skill/archive/refs/heads/main.zip) and extract it, or clone this repository. Copy the entire [`skills/miata-manual`](skills/miata-manual) folder into your harness's skills directory. The resulting path should end in `miata-manual/SKILL.md`. Keep `references/`, `scripts/` and `LICENSE` alongside it.

Reload skills or start a new session if needed. If your assistant doesn't support skill installation, give it [SKILL.md](skills/miata-manual/SKILL.md) and the [source guide](skills/miata-manual/references/sources.md) as instructions for the conversation.

## Try it

Attach [Mazda's 2004 MX-5 owner's manual](https://www.mazdausa.com/siteassets/global-resources/vehicle-resources/owner-manuals/2004/mx-5/2004-mx-5-owners-manual.pdf) to a conversation and try this prompt. If your assistant can open links, you can give it the URL directly.

> Use miata-manual. Where is the fuel door release on a US 2004 MX-5? Cite the printed page and the PDF page.

You should be able to check the answer on [printed page 3-16, PDF page 55](https://www.mazdausa.com/siteassets/global-resources/vehicle-resources/owner-manuals/2004/mx-5/2004-mx-5-owners-manual.pdf#page=55). If the assistant can't read the source, it should ask for the page.

For your own car, start with the [source guide](skills/miata-manual/references/sources.md). Include the year, market and any relevant equipment or driving conditions.

> My 1999 US Miata mostly makes short trips. Using my attached workshop manual, which maintenance schedule applies and where does it say that?

Only share material you have permission to share. For private documents, check how your assistant handles files before attaching them.

## Optional local tools

Run these examples from the installed `miata-manual` folder with Python 3.7 or later. Substitute your Python launcher (such as `py -3` on Windows) and your own paths.

**Search a PDF.** If you have Python 3 and Poppler's `pdftotext` on your PATH, save the example PDF as `owners.pdf` outside this repository and supply its path.

```sh
python3 scripts/manual.py search "/path/to/owners.pdf" "fuel-filler lid release"
```

The helper prints matching PDF page links without saving extracted text. Search is case-insensitive. Scanned pages may need visual inspection or OCR. You can always use your PDF viewer instead.

**Use an existing Markdown library.** Set `MIATA_MANUAL_ROOT` in the assistant's environment to the absolute path of the folder **containing** `manuals-markdown/README.md`. You can check the path in a POSIX shell with this command.

```sh
MIATA_MANUAL_ROOT="/path/to/library" python3 scripts/manual.py index
```

The command prints the contents file's path. Without the variable, it also checks the skill's parent directories. A file-only assistant can read the contents file directly.

**Existing hybrid reader users** can still use `python3 scripts/manual.py hybrid "Where is the fuel door release?" --year 2004`. This executes code from the project explicitly selected by `MIATA_MANUAL_ROOT`. Only point it at a trusted installation with its own `manual_hub` environment, models and `markdown-v13` index. These separate components are optional and aren't distributed here.

## Community information, copyright and safety

This is an independent community project for informational purposes only. It has no affiliation with or endorsement from Mazda. It does not replace the applicable factory service information or a qualified technician's judgment.

**AI can make mistakes.** An assistant can misread a table, confuse units or model years, overlook a warning or cite the wrong page. Scans and OCR can contain errors. The skill and any information it produces are provided **as is, without warranty of any kind**, including accuracy, completeness, currency or fitness for a particular purpose.

Before working on a vehicle, verify the procedure, specifications and safety precautions in the current manufacturer information for your exact car. If anything is unclear or safety is at stake, stop and consult a qualified technician.

All copyright holders retain their rights. Manuals, bulletins, diagrams, images, trademarks and other third-party materials belong to their respective owners. The [MIT license](LICENSE) covers this project's original code and documentation only. Links and citations grant no permission to copy or redistribute third-party material.
