#!/usr/bin/env python3
"""Check whether an SVG is a production-ready logo, not just a nice picture.

    python check_logo.py logo.svg [more.svg ...] [--json]

ERROR = it will break somewhere (exit code 1). WARN = a professional would question it.
INFO = measurements worth knowing. Taste is not measured: look at the proof sheet for that.
Needs: pip install pillow numpy, plus rsvg-convert, cairosvg or inkscape.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

import numpy as np

import svgio

SHAPES = {"path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "text", "use", "image"}
H = 640  # analysis height in pixels


def distance(mask: np.ndarray, reach: int) -> np.ndarray:
    """Distance from each True pixel to the nearest False one, capped at reach."""
    h, w = mask.shape
    far = float(reach + 1)
    col = np.where(mask, far, 0.0)
    for y in range(1, h):
        col[y] = np.minimum(col[y], col[y - 1] + 1)
    for y in range(h - 2, -1, -1):
        col[y] = np.minimum(col[y], col[y + 1] + 1)
    sq = col.astype(np.float32) ** 2
    best = sq.copy()
    for dx in range(1, reach + 1):
        np.minimum(best[:, dx:], sq[:, :-dx] + dx * dx, out=best[:, dx:])
        np.minimum(best[:, :-dx], sq[:, dx:] + dx * dx, out=best[:, :-dx])
    return np.minimum(np.sqrt(best), far)


def thinnest(mask: np.ndarray) -> float | None:
    """Width of the thinnest bar or channel in the mask, in pixels.

    Looks only along centre lines (local maxima of the distance field), so pointed tips and corners,
    which are always thin at the very end, do not count as thin strokes.
    """
    reach = 80
    d = distance(mask, reach)
    peak = d.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            peak = np.maximum(peak, np.roll(d, (dy, dx), (0, 1)))
    ridge = d[mask & (d >= peak - 0.45) & (d < reach)]
    if ridge.size < 8:
        return None
    return max(1.0, float(2 * np.percentile(ridge, 3) - 1))


def check(path: str) -> dict:
    out = {"file": path, "findings": []}
    add = lambda level, code, msg: out["findings"].append({"level": level, "code": code, "message": msg})
    root = svgio.load(path)
    els = [e for e in root.iter() if isinstance(e.tag, str)]
    names = [svgio.local(e) for e in els]
    text = svgio.dump(root).decode()

    # --- things that break ---
    if "text" in names:
        words = " / ".join("".join(e.itertext()).strip() for e in els if svgio.local(e) == "text")[:60]
        add("ERROR", "live-text", f'Live text ("{words}") changes on any device without the font. Convert it to outlines.')
    if "image" in names:
        add("ERROR", "raster", "Contains a bitmap image, so it cannot scale. Redraw it as vector shapes.")
    active = {"script", "foreignObject"} & set(names)
    if active or any(k.lower().startswith("on") for e in els for k in e.attrib):
        add("ERROR", "active-content", "Contains script or event handlers. Remove them; many sites reject such SVGs.")
    refs = [v for e in els for k, v in e.attrib.items() if k.rsplit("}", 1)[-1] == "href" and not v.startswith("#")
            and not v.startswith("data:")]
    if refs or re.search(r"@import|url\(\s*['\"]?https?:", text):
        add("ERROR", "external", "Loads something from outside the file. A logo file must be self-contained.")
    if not root.get("viewBox"):
        add("ERROR", "no-viewbox", "No viewBox, so it crops instead of scaling when resized.")

    # --- things that look amateur or fail in some uses ---
    if {"linearGradient", "radialGradient"} & set(names) or "url(#" in text and "gradient" in text.lower():
        add("WARN", "gradient", "Uses a gradient. Fine as an extra version, but the master must work in flat colour.")
    if {"filter", "mask"} & set(names) or re.search(r"opacity\s*[=:]\s*[\"']?0?\.\d", text):
        add("WARN", "effects", "Uses shadow, blur, mask or transparency. These fail in embroidery, engraving, vinyl and one-colour print.")
    if any(svgio.to_hex(e.attrib.get("stroke", "")) for e in els) or re.search(r"stroke\s*:\s*(?!none)[#a-z]", text):
        add("WARN", "strokes", "Has live strokes. Outline them before delivery so line weight cannot drift when scaled.")
    colors = svgio.painted(root)
    out["colors"] = colors
    if len(colors) > 3:
        add("WARN", "colors", f"{len(colors)} colours ({', '.join(colors[:6])}). One or two is typical; each extra costs money in print.")
    nodes = sum(len(re.findall(r"[MLHVCSQTAZmlhvcsqtaz]", e.get("d", ""))) for e in els)
    out["path_commands"] = nodes
    if nodes > 900:
        add("WARN", "heavy", f"{nodes} path commands. That usually means auto-tracing or too much detail; redraw with fewer points.")
    if not any(n == "title" for n in names) and not root.get("aria-label"):
        add("WARN", "no-title", "No <title>, so screen readers and file browsers get no name.")

    # --- measured on the rendered picture ---
    w, h = svgio.size_of(root)
    if not (w and h) or not SHAPES & set(names):
        add("ERROR", "empty", "Nothing to render (no size or no shapes).")
        return finish(out)
    scale = min(H / h, 2400 / w)
    img = svgio.raster(svgio.dump(root), width=max(1, round(w * scale)))
    px = np.asarray(img).astype(int)
    ink = px[..., 3] > 127
    if not ink.any():
        add("ERROR", "empty", "Renders as completely transparent.")
        return finish(out)
    ys, xs = np.nonzero(ink)
    if ink[0].any() or ink[-1].any() or ink[:, 0].any() or ink[:, -1].any():
        full = ink.mean() > 0.97
        add("WARN", "background" if full else "edge",
            "Has a solid background baked in. Deliver the logo on transparent." if full else
            "Artwork touches the edge of the canvas; it may be clipped. Add padding or check the viewBox.")

    light = [c for c in colors if svgio.luminance(c) > 0.8]
    dark = [c for c in colors if c not in light]
    if light and dark:
        add("WARN", "fake-holes", f"White or pale shapes ({', '.join(light)}) sit on top of colour. They turn into blobs in "
            "one-colour and reversed versions. Cut real holes instead.")
    solid = px[..., 3] > 150  # touching anti-aliased edges leave a slightly transparent seam
    pale = lambda q: q.min(-1) > 215
    for axis in (0, 1):  # look for flat colour A, a 1-2 px seam, then flat colour B
        a = np.moveaxis(px, axis, 0)[..., :3]
        s = np.moveaxis(solid, axis, 0)
        diff = lambda i, j: np.abs(a[i:len(a) - 5 + i] - a[j:len(a) - 5 + j]).sum(-1)
        hit = np.logical_and.reduce([s[k:len(s) - 5 + k] for k in range(6)])
        hit &= (diff(0, 5) > 90) & (diff(0, 1) < 6) & (diff(4, 5) < 6)
        hit &= ~pale(a[:-5]) & ~pale(a[5:])
        if len(dark) > 1 and hit.sum() > 0.08 * h * scale:
            add("WARN", "mono-merge", "Two colours touch or overlap, so they fuse into one blob in a one-colour version. "
                "Leave a gap between them, or draw a separate one-colour master.")
            break

    # thinnest details, relative to the artwork (not the canvas)
    crop = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    art_h = crop.shape[0]
    framed = np.pad(crop, 90)  # room around it, so open space is not mistaken for a narrow gap
    thin, gap = thinnest(framed), thinnest(~framed)
    sizes = []
    for label, t in (("stroke", thin), ("gap", gap)):
        if t and t > 0:
            out[f"thinnest_{label}_pct"] = round(100 * t / art_h, 1)
            sizes.append(art_h / t)
    if sizes:
        limit = int(np.ceil(max(sizes)))
        out["min_height_px"] = limit
        bits = " and ".join(f"{k} is {out[f'thinnest_{k}_pct']}% of the height" for k in ("stroke", "gap")
                            if f"thinnest_{k}_pct" in out)
        add("WARN" if limit > 48 else "INFO", "min-size",
            f"Thinnest {bits}. Details drop below 1 px when the logo is shorter than about {limit} px"
            + ("; make a simplified small version." if limit > 24 else "."))
    out["aspect"] = round(crop.shape[1] / art_h, 2)
    if out["aspect"] > 6:
        add("WARN", "too-wide", f"Very wide ({out['aspect']}:1). It will be tiny in headers and on mobile; provide a stacked version.")
    for c in dark or colors:
        w_, b_ = svgio.contrast(c, "#ffffff"), svgio.contrast(c, "#111111")
        note = " - weak on white" if w_ < 3 else " - weak on dark" if b_ < 3 else ""
        add("INFO", "contrast", f"{c}: {w_:.1f}:1 on white, {b_:.1f}:1 on near-black{note}")
    return finish(out)


def finish(out):
    lv = [f["level"] for f in out["findings"]]
    out["errors"], out["warnings"] = lv.count("ERROR"), lv.count("WARN")
    out["verdict"] = "not ready" if out["errors"] else "review warnings" if out["warnings"] else "technically clean"
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    results = [check(p) for p in a.svg]
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"\n{r['file']}: {r['verdict'].upper()} ({r['errors']} errors, {r['warnings']} warnings)")
            order = {"ERROR": 0, "WARN": 1, "INFO": 2}
            for f in sorted(r["findings"], key=lambda f: order[f["level"]]):
                print(f"  {f['level']:5} [{f['code']}] {f['message']}")
    return 1 if any(r["errors"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
