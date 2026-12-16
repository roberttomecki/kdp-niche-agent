#!/usr/bin/env python3
"""Ilustracja tła okładki przez Gemini (Nano Banana 2) – BEZ tekstu; typografię dokłada make_cover.py.

  python cover/gen_art.py [--n 3]      → cover/art/front_<k>.png
Tekst z modelu obrazkowego bywa z błędami, a tytuł na okładce musi być dokładny – dlatego tylko obraz.
"""
import argparse
import os
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "dot-by-letter"))
from gen_images import URL, extract_image  # noqa: E402

HERE = Path(__file__).resolve().parent
PROMPT = """A warm, richly detailed retro illustration for the cover of a nostalgic trivia book for seniors
about the 1950s, 1960s and 1970s. Vintage poster style with halftone texture, soft sunburst rays in cream and
mustard behind, warm palette of teal, burnt orange, mustard yellow, cherry red and cream.

Composition (portrait 3:4): the TOP 45% of the image is a calm, plain cream sunburst background with no objects,
reserved for the title. The BOTTOM 55% is a lively, overlapping still-life of nostalgic objects: a glowing
jukebox, a turquoise 1950s convertible car seen from the front, a wooden-cabinet television with rabbit-ear
antenna, a stack of vinyl records and a 45 rpm single, a red rotary telephone, a transistor radio, a milkshake
with two straws, a hula hoop and a box camera. Objects are generic, with no brand names or logos.

Absolutely NO text, letters, numbers or words anywhere in the image (not on the jukebox, records, signs or labels).
No people, no faces, no famous characters. High quality, crisp, print-ready."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3)
    a = ap.parse_args()
    key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")
    body = {"contents": [{"parts": [{"text": PROMPT}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "3:4", "imageSize": "2K"}}}
    (HERE / "art").mkdir(exist_ok=True)
    for k in range(1, a.n + 1):
        r = requests.post(URL.format(model=model), json=body, timeout=240,
                          headers={"x-goog-api-key": key} if key else {})
        if r.status_code != 200:
            raise SystemExit(f"HTTP {r.status_code}: {r.text[:300]}")
        img = extract_image(r.json())
        if img:
            (HERE / "art" / f"front_{k}.png").write_bytes(img)
            print("art/front_%d.png" % k)


if __name__ == "__main__":
    main()
