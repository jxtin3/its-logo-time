#!/usr/bin/env python3
"""logokit - construct logos from exact geometry and real letterforms.

Why this exists: typing Bezier coordinates by hand gives lumpy, asymmetric
shapes. Here you describe construction ("a ring minus a wedge, repeated three
times") and get clean filled paths with true holes, so one-colour and reversed
versions work without extra effort.

    from logokit import *

    mark = circle(0, 0, 50) - circle(0, 18, 30)        # a real cut-out
    font = Font("fonts/space-grotesk-700.ttf")
    word = font.text("orbit", size=60, tracking=-10)

    logo = Logo("Orbit").add(mark, "#111111", id="mark")
    logo.add(word.beside(mark, gap=18), "#111111", id="wordmark")
    logo.save("primary.svg", pad=10)

Coordinates follow SVG: x grows right, y grows DOWN, angles are in degrees and
run clockwise from 3 o'clock. Text sits on the baseline y=0, so its body has
negative y. Shapes are immutable: every method returns a new Shape.

Needs: pip install skia-pathops uharfbuzz fonttools
"""
from __future__ import annotations

import math
from pathlib import Path as FilePath
from xml.sax.saxutils import escape, quoteattr

try:
    import pathops
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.svgLib.path import parse_path
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        f"Missing dependency: {exc.name}. Run: pip install skia-pathops uharfbuzz fonttools brotli"
    ) from exc

__all__ = [
    "Shape", "Font", "Logo", "rect", "circle", "ellipse", "polygon", "regular",
    "ring", "sector", "arc", "line", "lens", "squircle", "path", "radial", "union",
]

_K = 0.5522847498307936  # cubic handle length that approximates a quarter circle
_CAPS = {"butt": pathops.LineCap.BUTT_CAP, "round": pathops.LineCap.ROUND_CAP,
         "square": pathops.LineCap.SQUARE_CAP}
_JOINS = {"miter": pathops.LineJoin.MITER_JOIN, "round": pathops.LineJoin.ROUND_JOIN,
          "bevel": pathops.LineJoin.BEVEL_JOIN}


def _fmt(value: float, digits: int) -> str:
    text = f"{value:.{digits}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


class Shape:
    """A filled region. Operators: a+b union, a-b cut b out of a, a&b overlap, a^b xor."""

    __slots__ = ("_p",)

    def __init__(self, p: pathops.Path | None = None):
        self._p = p if p is not None else pathops.Path()

    # -- combining ---------------------------------------------------------
    def _op(self, other: "Shape", op) -> "Shape":
        return Shape(pathops.op(self._p, other._p, op, fix_winding=True))

    def __add__(self, o): return self._op(o, pathops.PathOp.UNION)
    def __sub__(self, o): return self._op(o, pathops.PathOp.DIFFERENCE)
    def __and__(self, o): return self._op(o, pathops.PathOp.INTERSECTION)
    def __xor__(self, o): return self._op(o, pathops.PathOp.XOR)

    # -- transforms --------------------------------------------------------
    def _tf(self, a, b, c, d, e, f) -> "Shape":
        # SVG matrix order. Skia wants scaleX, skewY, skewX, scaleY, transX, transY.
        return Shape(self._p.transform(a, b, c, d, e, f))

    def move(self, dx=0.0, dy=0.0): return self._tf(1, 0, 0, 1, dx, dy)

    def scale(self, sx, sy=None, about=None):
        sy = sx if sy is None else sy
        cx, cy = about or self.center
        return self._tf(sx, 0, 0, sy, cx - sx * cx, cy - sy * cy)

    def rotate(self, degrees, about=None):
        cx, cy = about or self.center
        r = math.radians(degrees)
        c, s = math.cos(r), math.sin(r)
        return self._tf(c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy)

    def skew(self, degrees):
        """Slant like an italic (positive leans right), pivoting on y=0."""
        return self._tf(1, 0, -math.tan(math.radians(degrees)), 1, 0, 0)

    def flip_x(self, x=None):
        """Mirror left-right across the vertical line at x (default: own centre)."""
        x = self.center[0] if x is None else x
        return self._tf(-1, 0, 0, 1, 2 * x, 0)

    def flip_y(self, y=None):
        y = self.center[1] if y is None else y
        return self._tf(1, 0, 0, -1, 0, 2 * y)

    def height_to(self, h): return self.scale(h / self.height, about=(self.left, self.top))
    def width_to(self, w): return self.scale(w / self.width, about=(self.left, self.top))

    def at(self, x, y, anchor="c"):
        """Place by bounding box. anchor: c, l, r, t, b, or a corner such as tl."""
        ax = self.left if "l" in anchor else self.right if "r" in anchor else self.center[0]
        ay = self.top if "t" in anchor else self.bottom if "b" in anchor else self.center[1]
        return self.move(x - ax, y - ay)

    def beside(self, other, gap, align="center"):
        """Place to the right of other. align: center, top, bottom."""
        x = other.right + gap
        if align == "top":
            return self.at(x, other.top, "tl")
        if align == "bottom":
            return self.at(x, other.bottom, "bl")
        return self.at(x, other.center[1], "l")

    def below(self, other, gap, optical=False):
        """Centre underneath other. optical=True centres on visual mass, not the box."""
        placed = self.at(other.center[0], other.bottom + gap, "t")
        if optical:
            placed = placed.move(other.centroid[0] - placed.centroid[0], 0)
        return placed

    # -- weight and corners --------------------------------------------------
    def _band(self, r, join="round") -> "Shape":
        p = pathops.Path(self._p)
        p.stroke(2 * r, pathops.LineCap.ROUND_CAP, _JOINS[join], 4)
        p.convertConicsToQuads()
        p.simplify(fix_winding=True)
        return Shape(p)

    def outset(self, r, join="round"): return self + self._band(r, join)
    def inset(self, r, join="round"): return self - self._band(r, join)

    def soften(self, r):
        """Round the outward corners. Parts thinner than 2r disappear, so keep r small."""
        return self.inset(r, "miter").outset(r)

    def fillet(self, r):
        """Round the inward corners (also fills gaps narrower than 2r)."""
        return self.outset(r, "miter").inset(r)

    def solid(self):
        """The same outline with every hole filled in, e.g. an O or D without its counter."""
        return union(Shape(pathops.Path(c)) for c in self._p.contours)

    # -- measuring ---------------------------------------------------------
    @property
    def bounds(self): return self._p.bounds
    @property
    def left(self): return self.bounds[0]
    @property
    def top(self): return self.bounds[1]
    @property
    def right(self): return self.bounds[2]
    @property
    def bottom(self): return self.bounds[3]
    @property
    def width(self): return self.right - self.left
    @property
    def height(self): return self.bottom - self.top
    @property
    def center(self): return ((self.left + self.right) / 2, (self.top + self.bottom) / 2)
    @property
    def area(self): return abs(sum(_poly_area(c)[0] for c in self._flat()))
    @property
    def empty(self): return not list(self._p.segments)

    @property
    def centroid(self):
        """Centre of visual mass. Use it to centre asymmetric marks by eye."""
        total = mx = my = 0.0
        for contour in self._flat():
            a, x, y = _poly_area(contour)
            total, mx, my = total + a, mx + x, my + y
        return (mx / total, my / total) if abs(total) > 1e-9 else self.center

    def _flat(self, steps=24):
        out, pts, cur = [], [], (0.0, 0.0)
        for verb, args in self._p.segments:
            if verb == "moveTo":
                pts = [args[0]]
                cur = args[0]
            elif verb == "lineTo":
                pts.append(args[0])
                cur = args[0]
            elif verb == "curveTo":
                p0, (p1, p2, p3) = cur, args
                for i in range(1, steps + 1):
                    t = i / steps
                    u = 1 - t
                    pts.append(tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d
                                     for a, b, c, d in zip(p0, p1, p2, p3)))
                cur = p3
            elif verb == "qCurveTo":
                offs, end = list(args[:-1]), args[-1]
                for i, ctrl in enumerate(offs):
                    nxt = end if i == len(offs) - 1 else tuple((a + b) / 2 for a, b in zip(ctrl, offs[i + 1]))
                    for k in range(1, steps + 1):
                        t = k / steps
                        u = 1 - t
                        pts.append(tuple(u * u * a + 2 * u * t * b + t * t * c for a, b, c in zip(cur, ctrl, nxt)))
                    cur = nxt
            elif verb in ("closePath", "endPath"):
                if len(pts) > 2:
                    out.append(pts)
                pts = []
        return out

    # -- output ------------------------------------------------------------
    def d(self, digits=2) -> str:
        """SVG path data."""
        pen = SVGPathPen(None, ntos=lambda v: _fmt(v, digits))
        self._p.draw(pen)
        return pen.getCommands()

    def parts(self) -> list["Shape"]:
        """Split into separate islands (holes stay with their island), left to right."""
        rings = [pathops.Path(c) for c in self._p.contours]
        starts = [next(iter(r.segments))[1][0] for r in rings]
        size = [Shape(r).area for r in rings]
        around = [[j for j, r in enumerate(rings) if j != i and size[j] > size[i] and r.contains(starts[i])]
                  for i in range(len(rings))]
        islands = {i: Shape(rings[i]) for i, a in enumerate(around) if len(a) % 2 == 0}
        for i, a in enumerate(around):
            if len(a) % 2:  # odd nesting depth means this ring is a hole
                owner = min(a, key=lambda j: size[j])
                islands[owner] = islands[owner] - Shape(rings[i])
        return sorted(islands.values(), key=lambda s: s.left)

    def __repr__(self):
        b = ", ".join(f"{v:.1f}" for v in self.bounds)
        return f"<Shape bounds=({b}) {self.width:.1f}x{self.height:.1f}>"


def _poly_area(pts):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    return a / 2, cx / 6, cy / 6


def _pen_shape(draw) -> Shape:
    p = pathops.Path()
    draw(p.getPen())
    return Shape(p)


# -- primitives --------------------------------------------------------------
def rect(x, y, w, h, r=0) -> Shape:
    """Rectangle from its top-left corner, with optional corner radius."""
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    k = r * (1 - _K)

    def draw(p):
        p.moveTo((x + r, y))
        p.lineTo((x + w - r, y))
        p.curveTo((x + w - k, y), (x + w, y + k), (x + w, y + r))
        p.lineTo((x + w, y + h - r))
        p.curveTo((x + w, y + h - k), (x + w - k, y + h), (x + w - r, y + h))
        p.lineTo((x + r, y + h))
        p.curveTo((x + k, y + h), (x, y + h - k), (x, y + h - r))
        p.lineTo((x, y + r))
        p.curveTo((x, y + k), (x + k, y), (x + r, y))
        p.closePath()
    return _pen_shape(draw)


def ellipse(cx, cy, rx, ry) -> Shape:
    kx, ky = rx * _K, ry * _K

    def draw(p):
        p.moveTo((cx, cy - ry))
        p.curveTo((cx + kx, cy - ry), (cx + rx, cy - ky), (cx + rx, cy))
        p.curveTo((cx + rx, cy + ky), (cx + kx, cy + ry), (cx, cy + ry))
        p.curveTo((cx - kx, cy + ry), (cx - rx, cy + ky), (cx - rx, cy))
        p.curveTo((cx - rx, cy - ky), (cx - kx, cy - ry), (cx, cy - ry))
        p.closePath()
    return _pen_shape(draw)


def circle(cx, cy, r) -> Shape: return ellipse(cx, cy, r, r)
def ring(cx, cy, r, width) -> Shape: return circle(cx, cy, r) - circle(cx, cy, r - width)


def polygon(points) -> Shape:
    pts = list(points)

    def draw(p):
        p.moveTo(pts[0])
        for q in pts[1:]:
            p.lineTo(q)
        p.closePath()
    return _pen_shape(draw)


def regular(n, cx, cy, r, rotation=-90) -> Shape:
    """Regular polygon with n sides; the default rotation puts a point at the top."""
    return polygon([(cx + r * math.cos(math.radians(rotation + 360 * i / n)),
                     cy + r * math.sin(math.radians(rotation + 360 * i / n))) for i in range(n)])


def _arc_beziers(cx, cy, r, a0, a1):
    n = max(1, math.ceil(abs(a1 - a0) / 90 - 1e-9))
    step = math.radians((a1 - a0) / n)
    k = 4 / 3 * math.tan(step / 4)
    for i in range(n):
        t0 = math.radians(a0) + i * step
        t1 = t0 + step
        yield ((cx + r * (math.cos(t0) - k * math.sin(t0)), cy + r * (math.sin(t0) + k * math.cos(t0))),
               (cx + r * (math.cos(t1) + k * math.sin(t1)), cy + r * (math.sin(t1) - k * math.cos(t1))),
               (cx + r * math.cos(t1), cy + r * math.sin(t1)))


def sector(cx, cy, r, a0, a1, inner=0) -> Shape:
    """Pie slice from angle a0 to a1 (clockwise). inner > 0 makes it a ring segment."""
    def draw(p):
        p.moveTo((cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))))
        for c in _arc_beziers(cx, cy, r, a0, a1):
            p.curveTo(*c)
        if inner > 0:
            p.lineTo((cx + inner * math.cos(math.radians(a1)), cy + inner * math.sin(math.radians(a1))))
            for c in _arc_beziers(cx, cy, inner, a1, a0):
                p.curveTo(*c)
        else:
            p.lineTo((cx, cy))
        p.closePath()
    return _pen_shape(draw)


def _stroked(draw, width, cap, join) -> Shape:
    p = pathops.Path()
    draw(p.getPen())
    p.stroke(width, _CAPS[cap], _JOINS[join], 4)
    p.convertConicsToQuads()
    p.simplify(fix_winding=True)
    return Shape(p)


def arc(cx, cy, r, a0, a1, width, cap="butt") -> Shape:
    """An arc-shaped bar of constant width, already outlined."""
    def draw(p):
        p.moveTo((cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))))
        for c in _arc_beziers(cx, cy, r, a0, a1):
            p.curveTo(*c)
        p.endPath()
    return _stroked(draw, width, cap, "round")


def line(points, width, cap="butt", join="miter") -> Shape:
    """A bar of constant width through the points, already outlined."""
    pts = list(points)

    def draw(p):
        p.moveTo(pts[0])
        for q in pts[1:]:
            p.lineTo(q)
        p.endPath()
    return _stroked(draw, width, cap, join)


def lens(cx, cy, length, width, rotation=0) -> Shape:
    """Pointed oval (leaf, eye, seed, flame): the overlap of two equal circles."""
    half, sag = length / 2, width / 2
    r = (half * half + sag * sag) / (2 * sag)
    s = circle(cx, cy + r - sag, r) & circle(cx, cy - r + sag, r)
    return s.rotate(rotation, about=(cx, cy)) if rotation else s


def squircle(cx, cy, r, n=5.0, points=72) -> Shape:
    """Superellipse, softer than a rounded square. Good as an app-icon container."""
    def pt(t):
        c, s = math.cos(t), math.sin(t)
        return (cx + r * math.copysign(abs(c) ** (2 / n), c), cy + r * math.copysign(abs(s) ** (2 / n), s))
    pts = [pt(2 * math.pi * i / points) for i in range(points)]

    def draw(p):
        p.moveTo(pts[0])
        for i in range(points):
            p0, p1, p2, p3 = (pts[(i + j) % points] for j in (-1, 0, 1, 2))
            p.curveTo((p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6),
                      (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6), p2)
        p.closePath()
    return _pen_shape(draw)


def path(d: str, width=None, cap="butt", join="miter") -> Shape:
    """Shape from SVG path data. With width, the path is treated as a stroke."""
    p = pathops.Path()
    parse_path(d, p.getPen(allow_open_paths=True))
    if width:
        p.stroke(width, _CAPS[cap], _JOINS[join], 4)
        p.convertConicsToQuads()
    p.simplify(fix_winding=True)
    return Shape(p)


def union(shapes) -> Shape:
    out = Shape()
    for s in shapes:
        out = out + s
    return out


def radial(shape: Shape, n: int, cx=0.0, cy=0.0) -> Shape:
    """Repeat a shape n times around a centre (rotational symmetry)."""
    return union(shape.rotate(360 * i / n, about=(cx, cy)) for i in range(n))


# -- type ----------------------------------------------------------------------
class Font:
    """A font file. Variable fonts take axes by tag: Font("Inter.ttf", wght=650)."""

    def __init__(self, file, **axes):
        try:
            import uharfbuzz as hb
        except ImportError as exc:
            raise SystemExit("Missing dependency: pip install uharfbuzz") from exc
        self._hb = hb
        file = FilePath(file)
        data = file.read_bytes()
        if data[:4] in (b"wOF2", b"wOFF"):
            from io import BytesIO
            from fontTools.ttLib import TTFont
            tt, buf = TTFont(BytesIO(data)), BytesIO()
            tt.flavor = None
            tt.save(buf)
            data = buf.getvalue()
        self._font = hb.Font(hb.Face(data))
        if axes:
            self._font.set_variations(axes)
        self.upem = self._font.face.upem

    def glyphs(self, text, size=100, tracking=0, kern=None, features=None):
        """Letters as a list of (cluster_text, Shape), so any one can be redrawn.

        tracking: extra space between all letters, in 1/1000 em (design-app units).
        kern: manual pair fixes on top of the font's own kerning, {"AV": -30}, same units.
        features: OpenType switches, e.g. {"liga": True, "ss01": True, "smcp": True}.
        """
        hb, kern = self._hb, kern or {}
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        feats = {"kern": True, "liga": tracking == 0}
        feats.update(features or {})
        hb.shape(self._font, buf, feats)
        k = size / self.upem
        infos, poss = buf.glyph_infos, buf.glyph_positions
        missing = [text[i.cluster] for i in infos if i.codepoint == 0 and not text[i.cluster].isspace()]
        if missing:
            raise ValueError(f"Font has no glyph for: {' '.join(sorted(set(missing)))}. "
                             "Pick another font or fetch another subset.")
        out, x = [], 0.0
        for n, (info, pos) in enumerate(zip(infos, poss)):
            nxt = infos[n + 1].cluster if n + 1 < len(infos) else len(text)
            chunk = text[info.cluster:nxt] or text[info.cluster]
            p = pathops.Path()
            self._font.draw_glyph_with_pen(info.codepoint, p.getPen(glyphSet=None, allow_open_paths=True))
            p.simplify(fix_winding=True)
            s = Shape(p)._tf(k, 0, 0, -k, (x + pos.x_offset) * k, -pos.y_offset * k)
            if not s.empty:
                out.append((chunk, s))
            x += pos.x_advance + tracking * self.upem / 1000
            x += kern.get(text[info.cluster:info.cluster + 2], 0) * self.upem / 1000
        return out

    def text(self, text, size=100, tracking=0, kern=None, features=None) -> Shape:
        """The whole word as one shape, baseline at y=0, left edge at x=0."""
        s = union(g for _, g in self.glyphs(text, size, tracking, kern, features))
        return s.move(-s.left, 0)

    def cap_height(self, size=100): return -self.text("H", size).top
    def x_height(self, size=100): return -self.text("x", size).top

    def stem(self, size=100):
        """Vertical stem thickness of a lowercase l. Match your symbol's bars to this."""
        g = self.text("l", size)
        mid = (g.top + g.bottom) / 2
        return (g & rect(g.left - 1, mid, g.width + 2, 0.5)).width


# -- document --------------------------------------------------------------------
class Logo:
    """An ordered stack of coloured shapes that saves to a clean, scalable SVG."""

    def __init__(self, title="Logo", desc=""):
        self.title, self.desc, self.items = title, desc, []

    def add(self, shape: Shape, fill="#000000", id=None) -> "Logo":
        if shape.empty:
            raise ValueError(f"Shape {id or len(self.items)} is empty - a cut may have removed all of it")
        self.items.append((id, shape, fill))
        return self

    def extend(self, other: "Logo") -> "Logo":
        """Add every part of another logo, colours included: lockup.extend(symbol.map(...))"""
        self.items += other.items
        return self

    @property
    def shape(self) -> Shape: return union(s for _, s, _ in self.items)
    @property
    def bounds(self): return self.shape.bounds

    def map(self, fn) -> "Logo":
        """Apply a transform to every part: logo.map(lambda s: s.move(10, 0))"""
        new = Logo(self.title, self.desc)
        new.items = [(i, fn(s), f) for i, s, f in self.items]
        return new

    def recolor(self, mapping: dict) -> "Logo":
        new = Logo(self.title, self.desc)
        new.items = [(i, s, mapping.get(f, mapping.get("*", f))) for i, s, f in self.items]
        return new

    def svg(self, pad=0.0, square=False, digits=2, background=None) -> str:
        l, t, r, b = self.bounds
        w, h = r - l, b - t
        if square:
            side = max(w, h)
            l, t, w, h = l - (side - w) / 2, t - (side - h) / 2, side, side
        l, t, w, h = l - pad, t - pad, w + 2 * pad, h + 2 * pad
        f = lambda v: _fmt(v, digits)
        rows = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" role="img" '
                f'aria-label={quoteattr(self.title)}>', f"  <title>{escape(self.title)}</title>"]
        if self.desc:
            rows.append(f"  <desc>{escape(self.desc)}</desc>")
        if background:
            rows.append(f'  <rect width="{f(w)}" height="{f(h)}" fill={quoteattr(background)}/>')
        for id_, s, fill in self.items:
            tag = f" id={quoteattr(id_)}" if id_ else ""
            rows.append(f'  <path{tag} fill={quoteattr(fill)} d="{s.move(-l, -t).d(digits)}"/>')
        return "\n".join(rows + ["</svg>", ""])

    def save(self, file, **kw) -> FilePath:
        """Write the SVG. Options: pad, square, digits, background."""
        file = FilePath(file)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(self.svg(**kw), encoding="utf-8")
        return file
