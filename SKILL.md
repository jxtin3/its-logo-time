---
name: its-logo-time
description: Use when anyone wants a logo or brand mark made, improved, judged, explained or delivered, from a first-timer's quick idea to paid client work. Covers wordmarks, monograms, symbols, emblems, app icons, favicons, channel and shop logos, logo redesigns, turning a rough or AI-generated logo into clean vector SVG, black, white and dark-background versions, logo file packages, brand guidelines, client briefs, concept presentations and learning logo design step by step. Use it even when the word logo is missing, such as "I need an icon for my shop", "make a brand for my business", "design something for my channel" or "why does my design look amateur". Not for illustrations, posters or full web pages, unless the logo is the part being worked on.
---

# Its logo time

A logo is a small, repeatable sign that people come to recognise. It is judged at 16 pixels, in one
colour, by someone who gives it half a second. Most weak logos, and nearly all quick AI ones, fail for
the same reasons: no single idea, decoration standing in for meaning, and a file that breaks outside
the preview. This skill works against those three.

## Pick the mode

| The person wants | Do this | Read |
|---|---|---|
| A logo made | The making process below | `references/concepts.md`, `references/drawing.md`, `references/type-and-color.md` |
| To learn | Teach at their level, with exercises | `references/learning-path.md`, `references/fundamentals.md` |
| An opinion, or a fix | Critique first, then repair | `references/critique.md` |
| Client work, files, guidelines, rights, pricing | The professional process | `references/professional.md` |

Match depth to the person. Someone who says "a logo for my milk tea stall" gets plain words, few
questions and a finished result. Someone who says "lockups" or "clear space" gets the full system.
When unsure, start simple and offer the next level. Beginners deserve the same quality of logo as
clients; only the conversation is simpler.

## Making a logo

### 1. Brief

Needed: the exact name and spelling, what it does and for whom, and where the logo appears most.
Useful: three words for how it should feel, competitors, colours to use or avoid. Ask at most three
questions, in one message, and only for what is missing. If the person wants to just see something, or
cannot answer now, state your assumptions in one line and go ahead.

### 2. Idea before drawing

Write down, before any shapes:

- **Type of logo**, chosen from the table in `references/fundamentals.md`.
- **One idea in one sentence**: "The K's arm is a steaming cup." If it takes two sentences, it is two logos.
- **The clichés of this industry** (list in `references/concepts.md`), so you can avoid them.

Then apply the swap test: put a competitor's name under the symbol. If it still fits, the idea is
generic, so go back.

For an open request, develop **three directions with different ideas**, not one idea in three styles.
For a narrow request ("just my name, clean"), one well-made answer is better than three.

### 3. Draw in black

Colour hides weak form, so settle the shape first. Set up once:

```bash
SK=<folder of this skill>
pip install -q -r $SK/scripts/requirements.txt        # add --break-system-packages if pip asks for it
python $SK/scripts/fetch_font.py "Sora" --weight 700 --out fonts/
```

Construct with `scripts/logokit.py`: circles, bars, arcs and real letterforms that you add, cut,
overlap, mirror and repeat. Avoid typing long Bezier coordinates by hand. You cannot see while you type
them, and the result is lumpy and lopsided. Geometry gives true symmetry, even weights and real holes.
`references/drawing.md` has the functions, worked recipes and optical corrections.

Text must end up as outlines, never `<text>`, because the font will be missing on the next device.

### 4. Look, then fix

```bash
python $SK/scripts/proof_sheet.py a.svg b.svg c.svg -o concepts.png    # compare directions
python $SK/scripts/proof_sheet.py logo.svg --small mark.svg -o proof.png    # test one
```

Open the image and actually look at it. This step makes the biggest difference to quality, because
coordinates that seem right often are not. Ask, in this order:

1. What would a stranger see first? Symbols easily turn into faces, mushrooms, eyes or letters of
   another script. The accident list in `references/concepts.md` shows how to fix that.
2. Is the idea visible without the explanation?
3. Which part is unnecessary, and what fails at 16 px?
4. Do symbol and letters share the same weight, and do edges line up?

Fix the construction and look again. Two to five rounds are normal. Do not show the person a first render.

### 5. Colour

One main colour, sometimes one accent, plus black and white. Choose for difference from competitors and
for legibility, then meaning. See `references/type-and-color.md`.

### 6. Check and deliver

```bash
python $SK/scripts/check_logo.py logo.svg mark.svg      # fix every ERROR; answer every WARN
python $SK/scripts/build_package.py --name "Name" --horizontal h.svg --stacked v.svg --mark m.svg --out dist
```

- **Quick or concept stage**: send the comparison or proof picture and the SVGs, and say which direction
  you recommend and why, in a sentence or two.
- **Approved logo**: send the zip from `build_package.py`. It holds colour, on-dark, black and white
  versions as SVG, PDF and PNG, plus favicon, app icon, avatar and a plain-language README. Open one on-dark
  file and one icon from the result before sending, because colour swaps are chosen by rule.
- **Client or brand system**: add guidelines and a rights note, following `references/professional.md`.

When presenting, give the idea first, then how it works in use, then what you need from them. Keep
design vocabulary out unless the person uses it.

## Rules that protect the person

- **Original work only.** Do not imitate an existing logo, mascot or character, even "just the style of"
  a named brand. Take the quality behind the reference (bold, minimal, playful) and make something new.
  If your result reminds you of a known logo, change it.
- **Never promise that a logo is unique or can be registered.** You cannot see every trademark. Say that
  a search is needed and point to the steps in `references/professional.md`.
- **Say where things came from**: the fonts and their licences, and any stock or template parts.
- **Give honest criticism.** Name the real problem kindly, with the fix. "Looks great" helps nobody who is
  about to print 500 signs.
- **Say what geometry cannot do.** Detailed mascots, portraits and hand lettering need an illustrator.
  Offer a simplified silhouette or a letter-based idea, and do not deliver a poor drawing.

## If a tool is missing

- No renderer: `pip install cairosvg`.
- No internet for fonts: use installed ones (`fc-list : family | sort -u`) or ask for a font file.
- No Python at all: write the SVG by hand from `<circle>`, `<rect>` and short straight or arc paths. Use a
  `viewBox`, cut holes with `fill-rule="evenodd"`, and tell the person which checks you could not run.

## Common mistakes

| Mistake | Do this instead |
|---|---|
| Gradient ball, swoosh, abstract "tech" shape | An idea that belongs to this name or business |
| Drawing the product literally (tooth for dentist, house for realtor) | Show the benefit, the name or the attitude |
| White shape laid on top to fake a hole | Cut it: `shape - hole` |
| Slogan inside the logo | Leave it out, or make a separate version for large sizes |
| Three fonts, five colours | One font, one or two colours |
| Thin lines next to heavy letters | Match line weight to the letter stems: `font.stem(size)` |
| Showing only the big version | Always show it small and in one colour too |
| Presenting options without a view | Recommend one and give the reason |
