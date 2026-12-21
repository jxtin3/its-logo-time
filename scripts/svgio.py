"""Shared helpers: safe SVG parsing, colour handling, rendering. Used by the other scripts."""
from __future__ import annotations

import io
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageColor

SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)

COLOR_PROPS = ("fill", "stroke", "stop-color", "color", "flood-color")
MAX_SVG = 10 * 1024 * 1024
_DECL = re.compile(r"(?<![\w-])(" + "|".join(COLOR_PROPS) + r")\s*:\s*([^;}\"']+)", re.I)


def load(path) -> ET.Element:
    """Parse an SVG that may come from a stranger. Entity tricks and huge files are refused."""
    path = Path(path)
    if path.stat().st_size > MAX_SVG:
        raise SystemExit(f"{path.name} is over 10 MB; that is not a clean logo file.")
    raw = path.read_bytes()
    if b"<!ENTITY" in raw.upper():
        raise SystemExit(f"{path.name} declares XML entities. Re-save it as plain SVG (Illustrator: SVG 1.1, "
                         "untick 'Preserve Illustrator Editing Capabilities').")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        raise SystemExit(f"{path.name} is not valid SVG/XML: {e}")
    if local(root) != "svg":
        raise SystemExit(f"{path.name} is not an SVG file.")
    return root


def dump(root: ET.Element) -> bytes:
    return ET.tostring(root, encoding="utf-8", xml_declaration=False)


def local(el) -> str:
    return el.tag.rsplit("}", 1)[-1] if isinstance(el.tag, str) else ""


def to_hex(value: str) -> str | None:
    """'#abc', 'rgb(1,2,3)', 'navy' -> '#rrggbb'. None for none/url()/currentColor/etc."""
    v = value.strip().lower().replace("!important", "").strip()
    if not v or v in ("none", "transparent", "inherit", "currentcolor", "context-fill", "context-stroke") \
            or v.startswith("url("):
        return None
    try:
        return "#%02x%02x%02x" % ImageColor.getrgb(v)[:3]
    except ValueError:
        return None


def map_colors(root: ET.Element, fn) -> ET.Element:
    """Copy of the tree with every colour passed through fn(hex) -> hex."""
    root = ET.fromstring(ET.tostring(root))

    def decl(m):
        h = to_hex(m.group(2))
        return m.group(0) if h is None else f"{m.group(1)}:{fn(h)}"
    for el in root.iter():
        for prop in COLOR_PROPS:
            if prop in el.attrib:
                h = to_hex(el.attrib[prop])
                if h:
                    el.set(prop, fn(h))
        if "style" in el.attrib:
            el.set("style", _DECL.sub(decl, el.attrib["style"]))
        if local(el) == "style" and el.text:
            el.text = _DECL.sub(decl, el.text)
    if "fill" not in root.attrib and "fill" not in root.get("style", ""):
        root.set("fill", fn("#000000"))  # SVG paints unspecified fills black
    return root


def size_of(root: ET.Element) -> tuple[float, float]:
    vb = root.get("viewBox")
    if vb:
        n = [float(x) for x in re.split(r"[\s,]+", vb.strip())]
        return n[2], n[3]
    num = lambda s: float(re.match(r"[\d.]+", s or "").group()) if re.match(r"[\d.]+", s or "") else 0.0
    return num(root.get("width")), num(root.get("height"))


def view_box(root: ET.Element) -> tuple[float, float, float, float]:
    vb = root.get("viewBox")
    if vb:
        return tuple(float(x) for x in re.split(r"[\s,]+", vb.strip()))
    return (0.0, 0.0, *size_of(root))


def convert(svg: bytes, fmt: str, width: int | None = None, height: int | None = None) -> bytes:
    """Render SVG bytes to png, pdf or eps with whichever engine is installed."""
    if shutil.which("rsvg-convert"):
        cmd = ["rsvg-convert", "-f", fmt]
        if fmt == "png":
            if width:
                cmd += ["-w", str(width)]
            if height:
                cmd += ["-h", str(height)]
        r = subprocess.run(cmd, input=svg, capture_output=True, timeout=120)
        if r.returncode == 0 and r.stdout:
            return r.stdout
        raise RuntimeError(r.stderr.decode(errors="replace").strip() or "rsvg-convert failed")
    try:
        import cairosvg
        fn = {"png": cairosvg.svg2png, "pdf": cairosvg.svg2pdf, "eps": cairosvg.svg2eps}[fmt]
        kw = {"output_width": width, "output_height": height} if fmt == "png" else {}
        return fn(bytestring=svg, **kw)
    except ImportError:
        pass
    if shutil.which("inkscape"):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d, "in.svg"), Path(d, f"out.{fmt}")
            src.write_bytes(svg)
            cmd = ["inkscape", str(src), f"--export-type={fmt}", f"--export-filename={dst}"]
            if width:
                cmd.append(f"--export-width={width}")
            if height:
                cmd.append(f"--export-height={height}")
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
            return dst.read_bytes()
    raise SystemExit("No SVG renderer found. Install one: pip install cairosvg (or librsvg2-bin / inkscape).")


def raster(svg: bytes, width=None, height=None) -> Image.Image:
    return Image.open(io.BytesIO(convert(svg, "png", width, height))).convert("RGBA")


def luminance(hex_: str) -> float:
    c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a: str, b: str) -> float:
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def painted(root: ET.Element) -> list[str]:
    """Distinct colours used, in order of appearance."""
    seen: list[str] = []
    map_colors(root, lambda h: (seen.append(h) or h) if h not in seen else h)
    if not any(k in ET.tostring(root, encoding="unicode") for k in ("fill=", "fill:")):
        return seen
    # drop the implicit black that map_colors reports for an unspecified root fill,
    # unless some drawn element really has no fill of its own
    if "fill" not in root.attrib and seen and seen[-1] == "#000000" and not _implicit_black(root):
        explicit = []
        for el in root.iter():
            for p in COLOR_PROPS:
                h = to_hex(el.attrib.get(p, ""))
                if h:
                    explicit.append(h)
            for m in _DECL.finditer(el.attrib.get("style", "") + (el.text or "" if local(el) == "style" else "")):
                explicit.append(to_hex(m.group(2)))
        if "#000000" not in explicit:
            seen.pop()
    return seen


def _implicit_black(root) -> bool:
    drawn = {"path", "rect", "circle", "ellipse", "polygon", "polyline", "text"}

    def walk(el, has):
        has = has or "fill" in el.attrib or "fill" in el.attrib.get("style", "") or "class" in el.attrib
        if local(el) in drawn and not has:
            return True
        return any(walk(c, has) for c in el if local(c) not in ("defs", "clipPath", "mask"))
    return walk(root, False)
