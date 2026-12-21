# Judging and repairing a logo

Read this for "what do you think", "why does it look amateur", "fix this" and before showing your own work.

## Order of work

1. **Look first.** Render it and note the first three things you see, before reading any explanation.
2. **Run the checker**: `check_logo.py file.svg`. It finds technical faults, not taste. For a PNG or JPG, say that
   it is a picture and not a master file, and judge the design from the image.
3. **Run the proof sheet** for small, one-colour, dark and avatar use.
4. **Score** with the table below.
5. **Decide the depth**: polish, rebuild or restart.

## Score, 0 to 2 each

| Area | 0 | 1 | 2 |
|---|---|---|---|
| Idea | None, or could belong to anyone | Present but common | One clear idea that belongs to this name |
| Recognition | Crowded or shapeless | Recognisable when large | Clear after a squint |
| Legibility | Name misread | Reads with effort | Reads instantly, also small |
| Type | Default, uneven spacing | Suitable, small spacing faults | Suitable, even, one owned detail |
| Balance | Parts fight in weight or size | Slightly off | Symbol and word feel like one thing |
| Colour | Weak contrast or too many | Works in some places | Works on light, dark and in one colour |
| Craft | Bumpy, off-centre, live text | Minor faults | Clean, few points, true holes |
| Scale | Fails under 64 px | Works at 32 px | Works at 16 px, or has a small version |

13 to 16: polish. 8 to 12: rebuild the weak areas and keep the idea. 0 to 7, or 0 for Idea: restart from
the brief. Polishing a logo without an idea gives a tidy logo without an idea.

## How to say it

One sentence on what works and why. Then the most important problem, with its effect in real life and the
fix. Then at most three smaller ones. Someone's money or feelings are usually in it, so be kind about the
person and exact about the work.

> The name reads well and the green suits you. The main problem is the thin swoosh: on your sticker it will
> print as a broken line, and in the browser tab it is gone. I would remove it and let the cut in the B carry
> the idea. After that, close the gap between "r" and "a", and outline the text so printers get the right font.

Avoid "it is subjective". Taste is, but readability, contrast and scaling can be tested.

## Quick repairs, by symptom

| Symptom | Likely cause | Repair |
|---|---|---|
| Looks amateur, hard to say why | Uneven spacing, default font size relations | Kern it; make symbol 1.4 to 2 cap heights; align edges |
| Looks like a template | Stock icon plus popular font | Take the idea from the name instead |
| Looks dated | Bevel, gloss, shadow, swoosh | Flatten it, then see if an idea is left |
| Symbol and name feel separate | Different weight, corners or stroke ends | Match them to the letter stems |
| Weak from a distance | Thin strokes, wide tracking, pale colour | Heavier weight, tighter spacing, darker colour |
| Messy when small | Too many parts or small gaps | Simplified small version |
| Vanishes on dark | Dark colour only | Add an on-dark version |
| Turns into a blob in black | White shapes on top, touching colours | Real holes, gaps between colours |
| Off-centre in the avatar | Centred by box, not by weight | Centre by `.centroid` |

## Redesigning a known logo

Find out what people already recognise (colour, one shape, the letters) and keep at least one of those. Change
in proportion to the need: refresh when it is only dated, redesign when the business has changed. Show old and
new side by side at the same size, and list what was kept, simplified and removed.
