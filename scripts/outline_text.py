#!/usr/bin/env python3
"""Quick way to turn a name into an outlined SVG wordmark, without writing Python.

    python outline_text.py "Kape Kalye" --font fonts/sora-700.ttf --tracking -15 --kern "Ka=-20" -o word.svg
    python outline_text.py "Kape Kalye" --font a.ttf --font b.ttf --font c.ttf -o options.svg   # stacked trial

Letters become shapes, so the logo looks the same on every device. Units for tracking and kern
are 1/1000 em, as in design apps.
"""
import argparse
from pathlib import Path

from logokit import Font, Logo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text")
    ap.add_argument("--font", action="append", required=True, help="font file; repeat to compare several")
    ap.add_argument("--size", type=float, default=100)
    ap.add_argument("--tracking", type=float, default=0)
    ap.add_argument("--kern", action="append", default=[], metavar="AV=-30")
    ap.add_argument("--color", default="#111111")
    ap.add_argument("--pad", type=float, default=0)
    ap.add_argument("-o", "--out", default="wordmark.svg")
    a = ap.parse_args()
    kern = {k: float(v) for k, _, v in (p.partition("=") for p in a.kern)}
    logo, y = Logo(a.text), 0.0
    for i, file in enumerate(a.font):
        word = Font(file).text(a.text, a.size, a.tracking, kern)
        word = word.move(0, y - word.top)
        y = word.bottom + a.size * 0.45
        logo.add(word, a.color, id="wordmark" if len(a.font) == 1 else Path(file).stem)
    logo.save(a.out, pad=a.pad)
    print(a.out)


if __name__ == "__main__":
    main()
