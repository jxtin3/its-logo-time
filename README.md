# its-logo-time

A skill for Claude that makes, judges, repairs and delivers logos. It works for a first small-shop logo and for paid client work, and it can teach logo design from zero.

![Sample logos made with this skill: a coffee cart wordmark, a client logo set, and a repaired tutoring logo](docs/samples.png)

*Samples made while testing the skill. All business names are invented.*

## What it does

- Starts from an idea that belongs to the name or business, and lists the clichés to avoid in 16 industries
- Draws with exact geometry and real letterforms, and saves clean SVG with the text converted to shapes
- Tests every logo at small sizes, in one colour, on dark backgrounds and as an avatar
- Finds the faults that make printers reject a file: live text, missing viewBox, hairlines, fake white holes
- Exports a client zip with SVG, PDF, PNG, favicon, app icons and a plain-language guide
- Teaches in four levels, from beginner to professional, with exercises

## Install

**Claude Code**

```bash
git clone https://github.com/jxtin3/its-logo-time ~/.claude/skills/its-logo-time
```

**Claude app**

1. Choose **Code**, then **Download ZIP** on this page, and unzip it.
2. Rename the folder from `its-logo-time-main` to `its-logo-time`. The folder name has to match the skill name.
3. Zip that folder and add it to [your skills](https://claude.ai/customize/skills/yours).

## Use

Ask in plain words:

- "Make a logo for Kape Kalye, a coffee cart for students."
- "Is this logo any good? The print shop says they can't use it."
- "Finish this logo for my client and give me all the files."
- "Teach me logo design from zero."

## Use the tools without Claude

The scripts also run on their own with Python 3.

```bash
pip install -r scripts/requirements.txt
python scripts/fetch_font.py "Sora" --weight 700 --out fonts
python scripts/outline_text.py "My Shop" --font fonts/sora-700.ttf --pad 20 -o wordmark.svg
python scripts/check_logo.py wordmark.svg
python scripts/proof_sheet.py wordmark.svg -o proof.png
python scripts/build_package.py --name "My Shop" --wordmark wordmark.svg --out dist
```

| Script | Purpose |
|---|---|
| `logokit.py` | Python library for building shapes, letters and lockups |
| `fetch_font.py` | Downloads an open-licensed font together with its licence |
| `outline_text.py` | Turns a name into an outlined SVG |
| `check_logo.py` | Reports production faults and the smallest safe size |
| `proof_sheet.py` | Draws the test sheet, or compares several logos |
| `build_package.py` | Exports the full client package |

## Guides

| Level | File |
|---|---|
| Beginner | [Fundamentals](references/fundamentals.md), [Learning path](references/learning-path.md) |
| Intermediate | [Finding the idea](references/concepts.md), [Type and colour](references/type-and-color.md) |
| Advanced | [Drawing the mark](references/drawing.md), [Judging and repairing](references/critique.md) |
| Professional | [Client work, files and rights](references/professional.md) |

## Limits

- It does not draw detailed mascots, portraits or hand lettering.
- It cannot tell you that a logo is unique. Search trademarks before you use one.
- The PDFs are vector but use RGB colour, so ask your printer for a proof.
