# Drawing the mark (intermediate to advanced)

Contents: 1 Toolkit · 2 Recipes · 3 Lockups · 4 Optical corrections · 5 Small sizes · 6 Repairing outside files

Work in black. Every recipe below runs as shown once `SK` is this skill's folder and the font is fetched.

## 1. Toolkit

```python
import sys; sys.path.insert(0, f"{SK}/scripts")
from logokit import *
```

| Make | |
|---|---|
| `circle(cx,cy,r)` `ellipse` `ring(cx,cy,r,width)` | round forms |
| `rect(x,y,w,h,r=0)` `squircle(cx,cy,r)` | square forms, `r` rounds corners |
| `regular(n,cx,cy,r)` `polygon([(x,y),...])` | straight-sided forms |
| `sector(cx,cy,r,a0,a1,inner=0)` | pie slice or ring segment |
| `arc(cx,cy,r,a0,a1,width,cap)` `line(points,width,cap,join)` | bars of constant weight, already outlined |
| `lens(cx,cy,length,width,rotation)` | leaf, eye, flame, seed, petal |
| `path("M...", width=None)` | short custom curve; give `width` to outline it as a stroke |
| `Font(file).text("name", size, tracking, kern)` | the word as one shape |
| `Font(file).glyphs(...)` | list of (letter, shape), to change one letter |

| Change | |
|---|---|
| `a + b`, `a - b`, `a & b`, `a ^ b` | join, cut, overlap, all but the overlap |
| `.move .scale .rotate(deg, about) .flip_x(x) .flip_y(y) .skew(deg)` | transform |
| `radial(shape, n, cx, cy)` | repeat around a centre |
| `.outset(r) .inset(r)` | make heavier or lighter |
| `.soften(r) .fillet(r)` | round outer corners, round inner corners |
| `.solid()` | fill the holes |
| `.at(x,y,anchor) .beside(other,gap) .below(other,gap,optical) .height_to(h)` | place and size |
| `.bounds .width .height .center .centroid .area .parts()` | measure, split into islands |
| `font.stem(size) font.cap_height(size) font.x_height(size)` | match the symbol to the letters |

Angles are in degrees, clockwise from 3 o'clock, and y grows downward. Text sits on y=0.

## 2. Recipes

Use these as methods, not as ready-made logos. Copying one gives every client the same mark.

**Cut a picture out of a letter.** `solid()` fills the letter's own opening, then you cut yours. The hole is
real, so it works in one colour.

```python
f = Font("fonts/sora-700.ttf")
d = f.text("D", 200)
x, y = d.center
mark = d.solid() - lens(x + 6, y, 104, 50, rotation=-60)
Logo("Cut letter").add(mark).save("cut.svg", pad=12)
```

**Interlock two shapes with an even gap.** Better than overlapping two colours, which fuse in black.

```python
a = ring(0, 0, 60, 22)
b = ring(62, 0, 60, 22)
front = a & rect(-70, -70, 200, 70)                 # a passes over at the top, under at the bottom
gap = 7
mark = (a - (b - front.outset(gap)).outset(gap)) + front + (b - front.outset(gap))
Logo("Interlock").add(mark).save("interlock.svg", pad=12)
```

**Repeat one unit around a centre.** Leave clear space in the middle so points do not clog.

```python
petal = lens(0, -44, 56, 30, rotation=90)
mark = radial(petal, 5) - circle(0, 0, 13)
Logo("Radial").add(mark).save("radial.svg", pad=12)
```

**Build on a grid.** One unit decides every size and gap, so the parts belong together.

```python
u, gap = 50, 6
def tile(col, row, corner):                          # quarter circle centred on one corner of its cell
    x, y = col * (u + gap), row * (u + gap)
    cx, cy, a0 = {"tl": (x, y, 0), "tr": (x + u, y, 90), "br": (x + u, y + u, 180), "bl": (x, y + u, 270)}[corner]
    return sector(cx, cy, u, a0, a0 + 90)
mark = tile(0, 0, "br") + tile(1, 0, "bl") + tile(0, 1, "bl") + tile(1, 1, "tl")
Logo("Grid").add(mark).save("grid.svg", pad=12)
```

**Own one letter in a wordmark.** Change exactly one thing and leave the rest quiet. `parts()` splits a letter,
here into stem and dot.

```python
letters = f.glyphs("lumio", size=120, tracking=-12)
stem, dot = sorted(letters[3][1].parts(), key=lambda p: -p.height)
new_dot = sector(dot.left, dot.bottom, dot.width * 1.15, -90, 0)
word = union(s for i, (ch, s) in enumerate(letters) if i != 3) + stem + new_dot
Logo("One letter").add(word).save("letter.svg", pad=12)
```

**Justify a two-line name.** Lines of different length look accidental. Choose the heights so both lines end on
the same edge, and the name becomes one block.

```python
one, two = f.text("NORTH", 100), f.text("BAY", 100)
H, gap = 170, 14
r1, r2 = one.width / one.height, two.width / two.height
h2 = (H - gap) * r1 / (r1 + r2)
block = one.height_to(H - gap - h2).at(0, 0, "tl") + two.height_to(h2).at(0, H, "bl")
Logo("Block").add(block).save("block.svg", pad=12)
```

**Real objects.** Reduce the thing to three to six basic shapes, exaggerate its most recognisable part and
drop the rest. If it needs more than about eight shapes, it is an illustration. Choose another idea.

## 3. Lockups

Build the symbol and the word once, then arrange them. Keep the parts in separate `Logo.add` calls with ids.

```python
word = f.text("lumio", 60, tracking=-10)
symbol = radial(lens(0, -44, 56, 30, 90), 5) - circle(0, 0, 13)
cap = f.cap_height(60)

side = symbol.height_to(cap * 1.7)                              # symbol 1.4 to 2 cap heights tall
Logo("Lumio").add(side, id="symbol").add(
    word.beside(side, gap=cap * 0.45), id="wordmark").save("horizontal.svg", pad=cap / 2)

top = symbol.height_to(cap * 2.6)
Logo("Lumio").add(top, id="symbol").add(
    word.below(top, gap=cap * 0.6, optical=True), id="wordmark").save("stacked.svg", pad=cap / 2)

Logo("Lumio").add(symbol, id="symbol").save("mark.svg", pad=6, square=True)
```

A symbol with several colours is easiest as its own `Logo`. Resize and place all parts together, from one fixed
point, so they stay aligned:

```python
sym = Logo("Lumio").add(circle(0, -30, 26), "#F0562B").add(sector(0, 0, 50, 0, 180), "#0F5147")
k = cap * 1.7 / sym.shape.height
placed = sym.map(lambda s: s.scale(k, about=(0, 0)))
Logo("Lumio").extend(placed).add(word.beside(placed.shape, gap=cap * 0.45), "#0F5147").save("two-colour.svg", pad=cap / 2)
```

`beside()` centres on the word's box, so descenders (g, p, y) push it up. For such names, align to the
middle of the x-height instead: `word.move(side.right + gap - word.left, side.center[1] + f.x_height(60) / 2)`.

The gap between symbol and word should be about the width of a normal letter: less looks stuck, more looks
like two logos.

## 4. Optical corrections

Mathematics is the start, and the eye decides. Correct these:

| Problem | Correction |
|---|---|
| Circles and points look smaller than squares of equal height | Make them 2 to 4 % taller (overshoot) |
| Horizontal bars look thicker than vertical ones | Make horizontals 3 to 7 % thinner |
| The exact middle looks low | Raise crossbars and inner shapes 1 to 3 % |
| Triangles and asymmetric marks look off-centre in a circle or square | Centre by `.centroid`, not by box |
| Joints look dark and clogged | Cut a small notch or thin the strokes where they meet |
| A curve meeting a straight line shows a bump | Use one arc, or give the curve more length |
| White on black looks heavier than black on white | Reversed version: `.inset()` by about 1 % of the height |
| A tight gap closes when small | Make every gap at least as wide as half the main stroke |

Overlap or separate, never almost touch. When `check_logo.py` reports a tiny gap in a heavy wordmark, two letters
are nearly colliding (often K and A, or r and t). Open the pair with `kern`, or join them on purpose.

Symbol and letters look related when they share stroke weight (`font.stem`), corner radius, stroke ends
(all flat or all round) and angles (reuse the diagonal of a K, A or V).

## 5. Small sizes

`check_logo.py` reports the height below which details drop under one pixel. If that is above 24 px, draw a
small version instead of shrinking the big one: fewer parts, wider gaps, heavier strokes, no text. For 16 px,
work on a 16-unit grid with edges on whole units, and give each gap at least 1.5 units.

Responsive set, from large to small: full lockup with descriptor, normal lockup, symbol, simplified symbol.

## 6. Repairing outside files

- **Live text**: find the font, rebuild the words with `Font.text`, and match position and size. If the font is
  unknown, say so and propose the closest open one.
- **Strokes**: `path(d, width=...)` outlines them. For a whole file, `picosvg in.svg` (pip install picosvg)
  turns strokes and basic shapes into plain filled paths.
- **PNG or JPG only**: redraw it with geometry over the picture. Auto-trace is a rough guide at best, because it
  leaves hundreds of points and wobbly curves.
- **Fake white holes**: rebuild the shape as `shape - hole`.
- **No viewBox**: add `viewBox="0 0 width height"` and remove the fixed width and height.
