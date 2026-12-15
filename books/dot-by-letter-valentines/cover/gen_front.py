#!/usr/bin/env python3
"""Przód okładki „Cozy Dot by Letter: Valentine's” – Nano Banana Pro (gemini-3-pro-image), wzór: okładka tomu 1.

  python books/dot-by-letter-valentines/cover/gen_front.py --n 3 --size 2K     # warianty do wyboru
  python books/dot-by-letter-valentines/cover/gen_front.py --n 1 --size 4K --tag final

Zapis: art/cover/front_<tag><k>.png. Klucz: jak w books/dot-by-letter/gen_images.py (proxy albo GEMINI_API_KEY).
"""
import argparse
import base64
import os
import sys
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
sys.path.insert(0, str(BOOK.parent / "dot-by-letter"))
from gen_images import URL, extract_image  # noqa: E402

REF = BOOK.parent / "dot-by-letter" / "output" / "dot-by-letter_8.5x11_cover_front.png"
PROMPT = """The attached image is the front cover of volume 1 of my coloring book series. Design the front cover
of VOLUME 2, a Valentine's edition, in the SAME series style and layout, so both look like one series.

Exact text on the cover (spell every word exactly, no other text anywhere):
- "COZY" – very large, built from round colored dots like volume 1, but in Valentine colors (reds, pinks, purples, white)
- "DOT BY LETTER" – bold white, under COZY
- "VALENTINE'S EDITION" – in a warm pink, under it
- two round badges at the bottom corners: "50 HIDDEN PICTURES" and "BLACK BACKGROUNDS"

Artwork: solid black background. In the center a cute teddy bear hugging a big red heart, drawn entirely as a mosaic
of round dots (dot-by-letter coloring style, like the hedgehog on volume 1). A small round magnifier circle shows a
part of the bear as WHITE dots with small black capital letters inside (the uncolored page). A few small hearts made
of dots float around. Flat bright colors, crisp edges, print quality.

Layout: portrait 3:4. Keep all text and important artwork at least 7% away from every edge (the cover is trimmed).
No author name, no barcode, no extra words."""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--size", default="2K", choices=["1K", "2K", "4K"])
    ap.add_argument("--tag", default="v")
    a = ap.parse_args()
    out = BOOK / "art" / "cover"
    out.mkdir(parents=True, exist_ok=True)
    key = os.getenv("GEMINI_API_KEY")
    body = {"contents": [{"parts": [
                {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(REF.read_bytes()).decode()}},
                {"text": PROMPT}]}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "3:4", "imageSize": a.size}}}
    model = os.getenv("GEMINI_COVER_MODEL", "gemini-3-pro-image")
    for k in range(1, a.n + 1):
        r = requests.post(URL.format(model=model), json=body, timeout=300,
                          headers={"x-goog-api-key": key} if key else {})
        img = extract_image(r.json()) if r.status_code == 200 else None
        if not img:
            print(f"wariant {k}: HTTP {r.status_code} {r.text[:200]}")
            continue
        path = out / f"front_{a.tag}{k}.png"
        path.write_bytes(img)
        print(path)


if __name__ == "__main__":
    main()
