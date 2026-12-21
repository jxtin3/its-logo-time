#!/usr/bin/env python3
"""Download an open-licensed font (Google Fonts, via the Fontsource npm packages).

    python fetch_font.py "Space Grotesk" --weight 700 --out fonts/
    python fetch_font.py "Playfair Display" --weight 700 --style italic
    python fetch_font.py "Baloo 2" --list

Saves a .ttf plus the font's licence, because a logo handover should state which
font was used and under what terms. Needs: pip install fonttools brotli
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import re
import sys
import tarfile
import urllib.error
import urllib.request
from pathlib import Path

REGISTRY = "https://registry.npmjs.org/@fontsource/"
MAX_BYTES = 80 * 1024 * 1024
OPEN = {"OFL-1.1", "Apache-2.0", "UFL-1.0", "Ubuntu-font-1.0", "MIT", "CC0-1.0"}


def get(url: str) -> bytes:
    if not url.startswith("https://registry.npmjs.org/"):
        raise SystemExit(f"Refusing to download from an unexpected host: {url}")
    with urllib.request.urlopen(url, timeout=60) as r:
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise SystemExit("Font package is unexpectedly large; stopping.")
    return data


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("family", help='Google Fonts family name, e.g. "Space Grotesk"')
    ap.add_argument("--weight", type=int, default=700)
    ap.add_argument("--style", choices=["normal", "italic"], default="normal")
    ap.add_argument("--subset", default="latin", help="latin, latin-ext, cyrillic, vietnamese, japanese ...")
    ap.add_argument("--out", type=Path, default=Path("fonts"))
    ap.add_argument("--list", action="store_true", help="show available weights and subsets, then stop")
    a = ap.parse_args()

    slug = re.sub(r"[^a-z0-9]+", "-", a.family.lower()).strip("-")
    try:
        meta = json.loads(get(f"{REGISTRY}{slug}/latest"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f'No open font called "{a.family}" (looked for {slug}). Check the spelling on fonts.google.com.',
                  file=sys.stderr)
            return 1
        raise SystemExit(f"Font server answered {e.code}. If this environment blocks downloads, use an installed "
                         "font (fc-list) or ask the user to attach a .ttf/.otf.")
    except urllib.error.URLError as e:
        raise SystemExit(f"Cannot reach the font server ({e.reason}). Use an installed font (fc-list) or ask the "
                         "user to attach a .ttf/.otf.")

    blob = get(meta["dist"]["tarball"])
    algo, _, want = meta["dist"].get("integrity", "").partition("-")
    if algo == "sha512" and base64.b64encode(hashlib.sha512(blob).digest()).decode() != want:
        raise SystemExit("Checksum mismatch on the font package; not using it.")

    # Read members in memory only: nothing from the archive is written under its own name.
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        files = {m.name: m for m in tar.getmembers() if m.isfile()}
        pat = re.compile(rf"package/files/{re.escape(slug)}-(.+)-(\d+)-(normal|italic)\.woff2$")
        have = sorted({p.groups() for p in map(pat.match, files) if p})
        if a.list:
            print(f"{a.family} ({meta.get('license')})")
            for sub in sorted({h[0] for h in have}):
                print(f"  {sub}: " + ", ".join(w + ("i" if s == "italic" else "") for x, w, s in have if x == sub))
            return 0
        if (a.subset, str(a.weight), a.style) not in have:
            opts = ", ".join(w + ("i" if s == "italic" else "") for x, w, s in have if x == a.subset)
            print(f"{a.family} has no {a.weight} {a.style} in {a.subset}. Available: {opts or 'other subsets only'}",
                  file=sys.stderr)
            return 1
        woff = tar.extractfile(files[f"package/files/{slug}-{a.subset}-{a.weight}-{a.style}.woff2"]).read()
        lic = next((tar.extractfile(m).read() for n, m in files.items() if n.upper().endswith("/LICENSE")), b"")

    from fontTools.ttLib import TTFont
    font = TTFont(io.BytesIO(woff))
    font.flavor = None
    a.out.mkdir(parents=True, exist_ok=True)
    tail = "" if a.style == "normal" else "-italic"
    sub = "" if a.subset == "latin" else f"-{a.subset}"
    ttf = a.out / f"{slug}{sub}-{a.weight}{tail}.ttf"
    font.save(ttf)
    (a.out / f"{slug}-LICENSE.txt").write_bytes(lic)
    licence = meta.get("license", "unknown")
    print(f"{ttf}  (licence: {licence})")
    if licence not in OPEN:
        print("Check this licence before using the font in a client logo.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
