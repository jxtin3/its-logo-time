#!/usr/bin/env python3
"""Draw a test sheet so a logo can be judged by looking, in the conditions where logos fail.

    python proof_sheet.py logo.svg -o proof.png --brand "#0B3D2E" [--small mark.svg]
    python proof_sheet.py a.svg b.svg c.svg -o concepts.png     # side-by-side comparison

One file gives: large, one-colour black, reversed white, on brand colour, squint (blur) test,
greyscale, avatar circle, app icon, and real pixel sizes. Several files give one row each.
Needs: pip install pillow, plus rsvg-convert, cairosvg or inkscape.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import svgio

INK, DIM, LINE = "#1a1a1a", "#6b6b6b", "#dddddd"


def font(size):
    return ImageFont.load_default(size)


class Art:
    """One SVG, rendered on demand in full colour or in a single flat colour."""

    def __init__(self, path):
        self.name = Path(path).stem
        self.root = svgio.load(path)
        x, y, w, h = svgio.view_box(self.root)
        if not (w and h):
            raise SystemExit(f"{path}: no size. Add a viewBox first.")
        if not self.root.get("viewBox"):
            self.root.set("viewBox", f"{x} {y} {w} {h}")
        self.aspect = w / h
        self.colors = svgio.painted(self.root)
        self.main = next((c for c in self.colors if svgio.luminance(c) < 0.8), "#111111")
        self.cache = {}

    def render(self, box_w, box_h, flat=None) -> Image.Image:
        """Fit inside the box. flat='#hex' paints every shape that one colour, as a stamp or vinyl cutter would."""
        w = max(1, round(min(box_w, box_h * self.aspect)))
        if (w, flat) not in self.cache:
            root = self.root
            if flat:
                root = svgio.map_colors(root, lambda c: flat)
            img = svgio.raster(svgio.dump(root), width=w)
            img = img.crop((0, 0, w, min(img.height, max(1, round(w / self.aspect) + 1))))
            self.cache[(w, flat)] = img
        return self.cache[(w, flat)]


def paste(sheet, img, box):
    x, y, w, h = box
    sheet.paste(img, (round(x + (w - img.width) / 2), round(y + (h - img.height) / 2)), img)


def panel(sheet, d, box, bg, label):
    x, y, w, h = box
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg, outline=LINE if bg == "#ffffff" else None)
    d.text((x, y + h + 6), label, fill=DIM, font=font(17))


def on(bg, art):
    """Colour to use on a background: the logo's own if it is legible there, otherwise white or black."""
    if all(svgio.contrast(c, bg) >= 3 for c in art.colors):
        return None
    return "#ffffff" if svgio.contrast("#ffffff", bg) >= svgio.contrast("#111111", bg) else "#111111"


def single(art: Art, small: Art, brand: str | None) -> Image.Image:
    brand = brand or art.main
    W, M, G = 1600, 40, 24
    sheet = Image.new("RGB", (W, 1500), "#f7f7f5")
    d = ImageDraw.Draw(sheet)
    full = W - 2 * M

    big = (M, M, full, 430)
    panel(sheet, d, big, "#ffffff", "Full size")
    paste(sheet, art.render(full - 220, 300), big)

    y = big[1] + big[3] + 44
    w = (full - 3 * G) / 4
    cells = [("One colour, black", "#ffffff", "#000000"), ("Reversed, white on black", "#111111", "#ffffff"),
             ("On brand colour", brand, on(brand, art)),
             ("Own colours on dark", "#111111", None)]
    for i, (label, bg, flat) in enumerate(cells):
        box = (round(M + i * (w + G)), y, round(w), 230)
        panel(sheet, d, box, bg, label)
        paste(sheet, art.render(box[2] - 60, 150, flat), box)

    y += 230 + 44
    box = (M, y, round(w), 230)
    panel(sheet, d, box, "#ffffff", "Squint test: still recognisable?")
    blur = Image.new("RGBA", (box[2] - 4, box[3] - 4), "#ffffff")
    a = art.render(box[2] - 60, 150)
    blur.paste(a, ((blur.width - a.width) // 2, (blur.height - a.height) // 2), a)
    sheet.paste(blur.filter(ImageFilter.GaussianBlur(7)).convert("RGB"), (box[0] + 2, box[1] + 2))

    box = (round(M + (w + G)), y, round(w), 230)
    panel(sheet, d, box, "#ffffff", "Greyscale: colours still separate?")
    a = art.render(box[2] - 60, 150)
    grey = a.convert("LA").convert("RGBA")
    grey.putalpha(a.getchannel("A"))
    paste(sheet, grey, box)

    for i, (label, radius) in enumerate((("Social avatar", 1.0), ("App icon", 0.45))):
        box = (round(M + (2 + i) * (w + G)), y, round(w), 230)
        panel(sheet, d, box, "#ffffff", label)
        side, ss = 170, 4
        tile = Image.new("L", (side * ss, side * ss), 0)
        ImageDraw.Draw(tile).rounded_rectangle((0, 0, side * ss - 1, side * ss - 1), radius * side * ss / 2, fill=255)
        tile = tile.resize((side, side), Image.LANCZOS)
        x0, y0 = round(box[0] + (box[2] - side) / 2), y + 30
        sheet.paste(Image.new("RGB", (side, side), brand), (x0, y0), tile)
        keep = 0.82 if radius == 1.0 else 0.62
        # in a circle the corners of the artwork must fit too, so limit its diagonal
        fit = keep * side / (1 + small.aspect ** -2) ** 0.5 if radius == 1.0 else keep * side
        paste(sheet, small.render(fit, keep * side, on(brand, small)), (x0, y0, side, side))

    y += 230 + 44
    box = (M, y, full, 330)
    panel(sheet, d, box, "#ffffff", "Real pixel sizes (top) and the same pixels enlarged (bottom): what a browser tab or header really shows")
    x = M + 30
    for px in (96, 64, 48, 32, 24, 16):
        img = small.render(px * 4, px)
        img = img if img.height <= px else img.resize((max(1, round(img.width * px / img.height)), px), Image.LANCZOS)
        zoom = max(1, min(5, 130 // max(1, img.height)))
        zw = img.width * zoom
        if x + zw > W - M - 20:
            break
        sheet.paste(img, (x, round(y + 78 - img.height / 2)), img)
        z = img.resize((zw, img.height * zoom), Image.NEAREST)
        sheet.paste(z, (x, round(y + 225 - z.height / 2)), z)
        d.text((x, y + 302), f"{px}px high", fill=DIM, font=font(15))
        x += max(zw, 90) + 46
    return sheet.crop((0, 0, W, y + 330 + 44))


def compare(arts: list[Art]) -> Image.Image:
    W, M, R = 1600, 40, 330
    sheet = Image.new("RGB", (W, M + len(arts) * (R + 24) + M - 24), "#f7f7f5")
    d = ImageDraw.Draw(sheet)
    for i, art in enumerate(arts):
        y = M + i * (R + 24)
        d.rectangle((M, y, M + 880, y + R), fill="#ffffff", outline=LINE)
        paste(sheet, art.render(660, 210), (M, y, 880, R))
        d.text((M + 18, y + 12), f"{chr(65 + i)}", fill=INK, font=font(34))
        d.text((M + 18, y + R - 32), art.name, fill=DIM, font=font(17))
        x2 = M + 880 + 20
        half = (R - 20) // 2
        for j, (bg, flat) in enumerate((("#ffffff", "#000000"), ("#111111", "#ffffff"))):
            box = (x2, y + j * (half + 20), 370, half)
            d.rectangle((box[0], box[1], box[0] + 370, box[1] + half), fill=bg, outline=LINE)
            paste(sheet, art.render(290, 95, flat), box)
        x3 = x2 + 390
        d.rectangle((x3, y, W - M, y + R), fill="#ffffff", outline=LINE)
        yy = y + 34
        for px in (64, 32, 16):
            img = art.render(W - M - x3 - 30, px)
            paste(sheet, img, (x3, yy, W - M - x3, px))
            d.text((x3 + 12, yy + px + 6), f"{px}px", fill=DIM, font=font(14))
            yy += px + 56
    return sheet


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg", nargs="+")
    ap.add_argument("-o", "--out", default="proof.png")
    ap.add_argument("--brand", help="brand colour for the background panels, e.g. #0B3D2E")
    ap.add_argument("--small", help="symbol-only or simplified SVG for the icon and small-size tests")
    a = ap.parse_args()
    if a.brand:
        a.brand = svgio.to_hex(a.brand) or ap.error("--brand must be a colour such as #0B3D2E")
    arts = [Art(p) for p in a.svg]
    sheet = compare(arts) if len(arts) > 1 else single(arts[0], Art(a.small) if a.small else arts[0], a.brand)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print(f"{a.out}  {sheet.width}x{sheet.height}. Open it and look before showing the logo to anyone.")


if __name__ == "__main__":
    main()
