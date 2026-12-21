#!/usr/bin/env python3
"""Turn approved master SVGs into the full set of files a client needs, zipped.

    python build_package.py --name "Kape Kalye" --out dist \\
        --horizontal h.svg --stacked v.svg --mark mark.svg --wordmark w.svg \\
        --small mark-small.svg --app-bg "#1F3A2E" --on-dark "#1F3A2E=#F4EBDD"

Give at least one lockup. For each: colour, on-dark, black and white versions as SVG, PDF and
transparent PNG. From --small (or --mark): favicon, touch icon, app and maskable icons, avatar.

One-colour versions are made by recolouring. If the checker finds shapes that would fuse or
fill in, the build stops: cut real holes, or pass a hand-drawn master, --mono mark=mark-1c.svg.
Needs: pip install pillow numpy, plus rsvg-convert, cairosvg or inkscape.
"""
from __future__ import annotations

import argparse
import datetime
import re
import shutil
import sys
import zipfile
from pathlib import Path

from PIL import Image

import check_logo
import svgio

LOCKUPS = ("horizontal", "stacked", "mark", "wordmark")
DARK = "#111111"
BLOCK_MONO = {"fake-holes", "mono-merge", "gradient", "effects"}


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "logo"


def pairs(items, what, ap):
    out = {}
    for item in items or []:
        k, sep, v = item.partition("=")
        if not sep:
            ap.error(f"{what} needs the form key=value, got {item!r}")
        out[k.strip()] = v.strip()
    return out


def cmyk(h: str) -> str:
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    k = 1 - max(r, g, b)
    if k == 1:
        return "0 0 0 100"
    return " ".join(str(round(100 * (1 - v - k) / (1 - k))) for v in (r, g, b)) + f" {round(100 * k)}"


def icon(root, size: int, bg: str | None, keep: float, circle: bool) -> Image.Image:
    """Centre the artwork (not its canvas) on a square. circle: fit its diagonal inside the safe circle."""
    w, h = svgio.size_of(root)
    big = svgio.raster(svgio.dump(root), width=round(min(4096, size * 2 * max(1, w / h))))
    big = big.crop(big.getchannel("A").getbbox())
    limit = size * keep
    k = limit / (big.width ** 2 + big.height ** 2) ** 0.5 if circle else limit / max(big.size)
    art = big.resize((max(1, round(big.width * k)), max(1, round(big.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), bg or (0, 0, 0, 0))
    out.alpha_composite(art, ((size - art.width) // 2, (size - art.height) // 2))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True)
    ap.add_argument("--out", type=Path, default=Path("dist"))
    for key in LOCKUPS:
        ap.add_argument(f"--{key}", type=Path, help=f"master SVG of the {key} version")
    ap.add_argument("--small", type=Path, help="simplified symbol for favicons (default: the mark)")
    ap.add_argument("--mono", action="append", metavar="LOCKUP=FILE", help="hand-made one-colour master")
    ap.add_argument("--on-dark", action="append", metavar="#OLD=#NEW", help="colour swap for dark backgrounds")
    ap.add_argument("--app-bg", help="background colour of app icons and avatar (default: main brand colour)")
    ap.add_argument("--font", action="append", default=[], help='font and licence for the README, e.g. "Sora 700, OFL-1.1"')
    ap.add_argument("--png-width", type=int, default=2000)
    a = ap.parse_args()

    masters = {k: getattr(a, k) for k in LOCKUPS if getattr(a, k)}
    if not masters:
        ap.error("give at least one of --horizontal, --stacked, --mark, --wordmark")
    mono = {k: Path(v) for k, v in pairs(a.mono, "--mono", ap).items()}
    swap = {svgio.to_hex(k): svgio.to_hex(v) for k, v in pairs(a.on_dark, "--on-dark", ap).items()}
    if None in swap or None in swap.values():
        ap.error("--on-dark colours must look like #1F3A2E=#FFFFFF")

    # --- refuse to package broken masters ---
    problems = []
    for key, file in {**masters, **({"small": a.small} if a.small else {})}.items():
        for f in check_logo.check(str(file))["findings"]:
            if f["level"] == "ERROR":
                problems.append(f"{file.name}: {f['message']}")
            elif f["code"] in BLOCK_MONO and key not in mono and key != "small":
                problems.append(f"{file.name}: {f['message']} (or pass --mono {key}=FILE)")
    if problems:
        print("Not packaged. Fix these first:\n  - " + "\n  - ".join(problems), file=sys.stderr)
        return 1

    slug = slugify(a.name)
    base = a.out / f"{slug}-logo"
    if base.exists():
        # only ever clear a folder this script made itself
        marker = base / "README.txt"
        if not (marker.is_file() and marker.read_text(errors="ignore").startswith(f"{a.name} - logo files")):
            print(f"{base} exists and was not made by this script. Choose another --out.", file=sys.stderr)
            return 1
        shutil.rmtree(base)
    palette: list[str] = []
    for file in masters.values():
        palette += [c for c in svgio.painted(svgio.load(file)) if c not in palette]
    brand = next((c for c in palette if svgio.luminance(c) < 0.8), palette[0])
    auto = {c: "#ffffff" for c in palette if svgio.contrast(c, DARK) < 3 and c not in swap}
    dark_map = {**auto, **swap}

    # --- lockups ---
    for key, file in masters.items():
        root = svgio.load(file)
        flat = svgio.load(mono[key]) if key in mono else root
        for variant, tree in {
            "color": root,
            "on-dark": svgio.map_colors(root, lambda c: dark_map.get(c, c)),
            "black": svgio.map_colors(flat, lambda c: "#000000"),
            "white": svgio.map_colors(flat, lambda c: "#ffffff"),
        }.items():
            data = file.read_bytes() if variant == "color" else svgio.dump(tree)
            stem = f"{slug}_{key}_{variant}"
            for fmt in ("svg", "pdf", "png"):
                folder = base / fmt
                folder.mkdir(parents=True, exist_ok=True)
                blob = data if fmt == "svg" else svgio.convert(svgio.dump(tree), fmt, width=a.png_width)
                (folder / f"{stem}.{fmt}").write_bytes(blob)

    # --- icons ---
    src = a.small or masters.get("mark")
    if src:
        folder = base / "icons"
        folder.mkdir()
        root = svgio.load(src)
        bg = svgio.to_hex(a.app_bg) if a.app_bg else brand
        if bg is None:
            ap.error("--app-bg must be a colour such as #1F3A2E")
        fg = "#ffffff" if svgio.contrast("#ffffff", bg) >= 3 else "#111111"
        fits = all(svgio.contrast(c, bg) >= 3 for c in svgio.painted(root))
        tile = root if fits else svgio.map_colors(root, lambda c: dark_map[c] if c in swap and
                                                  svgio.contrast(dark_map[c], bg) >= 3 else fg)
        fav = [icon(root, s, None, 1.0, False) for s in (16, 32, 48)]
        fav[-1].save(folder / "favicon.ico", sizes=[(s, s) for s in (16, 32, 48)], append_images=fav[:-1])
        (folder / "favicon.svg").write_bytes(Path(src).read_bytes())
        for name, size, keep, circle in (
            ("apple-touch-icon.png", 180, 0.64, False), ("icon-192.png", 192, 0.64, False),
            ("icon-512.png", 512, 0.64, False), ("icon-maskable-512.png", 512, 0.76, True),
            ("app-store-1024.png", 1024, 0.64, False), ("social-avatar-1024.png", 1024, 0.78, True),
        ):
            icon(tile, size, bg, keep, circle).convert("RGB").save(folder / name)

    # --- readme ---
    rows = []
    for c in palette + [v for v in dict.fromkeys(dark_map.values()) if v not in palette]:
        r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
        rows.append(f"  {c.upper()}   RGB {r} {g} {b}   CMYK (approx.) {cmyk(c)}")
    readme = f"""{a.name} - logo files
Made {datetime.date.today().isoformat()}

WHICH FILE DO I USE?
  Website, app, Canva, Figma ......... svg/   (sharp at any size)
  Printer, sign maker, embroidery .... pdf/   (vector; they may also ask for the svg)
  Word, PowerPoint, email, social .... png/   (transparent, {a.png_width} px wide)
  Browser tab, phone icon, avatar .... icons/

VERSIONS
  Layouts: {', '.join(masters)}
  color    on white or light backgrounds
  on-dark  on black or dark backgrounds
  black    stamps, receipts, one-colour print
  white    on photos or solid colour, engraving, vinyl

COLOURS
{chr(10).join(rows)}
  CMYK values are computed from RGB and are only a starting point. Ask the printer for a proof,
  and pick a Pantone match from a physical swatch book if exact colour matters.
  The PDFs are vector but use RGB colour.
{chr(10) + 'FONTS' + chr(10) + chr(10).join('  ' + f for f in a.font) + chr(10) if a.font else ''}
PLEASE DO NOT
  Stretch, recolour, add shadows or outlines, crowd the logo, or place it on a busy photo.
  Do not retype the name in a similar font: the letters in these files are drawn shapes.
"""
    (base / "README.txt").write_text(readme, encoding="utf-8")
    zip_path = a.out / f"{slug}-logo.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(base.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(a.out))
    n = sum(1 for f in base.rglob("*") if f.is_file())
    print(f"{zip_path}  ({n} files)")
    if auto:
        print("On dark, these colours were too dark and became white: " + ", ".join(auto) +
              ". Choose your own with --on-dark '#OLD=#NEW'.")
    if not src:
        print("No --mark or --small given, so no favicon, app icon or avatar was made.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
