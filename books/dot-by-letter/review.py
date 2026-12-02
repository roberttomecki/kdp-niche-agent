#!/usr/bin/env python3
"""Arkusz kontrolny: obrazek źródłowy obok wersji z kropkami po pokolorowaniu, po kilka w rzędzie.

  python books/dot-by-letter/review.py art/src/*.png --out output/review.png
"""
import argparse
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from make_dots import assign, dot_grid, preview_png

TILE_H = 300


def tile(src: Path) -> Image.Image:
    dots, s, pos = dot_grid(Image.open(src))
    names, letters = assign(dots, pos)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "c.png"
        preview_png(dots, names, letters, s, p, colored=True, dpi=40)
        dotted = Image.open(p).convert("RGB")
    a = Image.open(src).convert("RGB")
    a = a.resize((round(a.width * TILE_H / a.height), TILE_H))
    b = dotted.resize((round(dotted.width * TILE_H / dotted.height), TILE_H))
    t = Image.new("RGB", (a.width + b.width + 6, TILE_H + 22), "white")
    t.paste(a, (0, 0))
    t.paste(b, (a.width + 6, 0))
    ImageDraw.Draw(t).text((4, TILE_H + 4), f"{src.stem[:40]}  ({len(letters)} kol.)", fill="black")
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-row", type=int, default=4)
    a = ap.parse_args()
    tiles = [tile(Path(f)) for f in sorted(a.images)]
    w, h = max(t.width for t in tiles), tiles[0].height
    rows = (len(tiles) + a.per_row - 1) // a.per_row
    sheet = Image.new("RGB", (w * a.per_row + 10 * (a.per_row - 1), rows * (h + 10)), "#888")
    for k, t in enumerate(tiles):
        sheet.paste(t, ((k % a.per_row) * (w + 10), (k // a.per_row) * (h + 10)))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
