#!/usr/bin/env python3
"""Generuje obrazki źródłowe przez Gemini API: jeden prompt, temat podmieniany z subjects.txt.

  GEMINI_API_KEY=... python books/dot-by-letter/gen_images.py            # wszystkie brakujące
  python books/dot-by-letter/gen_images.py --only "a red panda" --redo   # jeden temat od nowa

Zapis: art/src/<temat>.png. Istniejące pliki są pomijane, więc przerwany przebieg można wznowić.
Model: GEMINI_IMAGE_MODEL (domyślnie gemini-3.1-flash-image, ~0,067 $ za obrazek 1K).
"""
import argparse
import base64
import os
import re
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
PROMPT = """Create a cute cartoon illustration for a "color by dots" mystery coloring book.

STRICT STYLE RULES:
- Background: pure solid black (#000000) – NEVER white, no frame or border – completely empty,
  no scenery, no ground, no shadows.
- One isolated subject in the center, filling about 80% of the frame. It must be instantly recognizable.
- Use the subject's NATURAL colors (an orange cat is orange, a fox is orange with white). Add color variety
  with cozy accessories or props in other bright colors (a scarf, a cushion, flowers, a bow, a blanket).
- Faces: big simple eyes and nose in dark brown (never black), large enough to read at low resolution.
- Flat solid colors only: NO gradients, NO shading, NO textures, NO outlines, NO thin lines, NO small details.
- 6 to 10 bright, saturated colors; neighboring areas must clearly differ (never two similar shades side by side).
- Big, bold, chunky shapes – every detail must be large (the image will be converted
  into a grid of about 40 x 60 dots, so anything smaller than 1/40 of the width will disappear).
- Cozy, warm, cute mood. No text, letters, numbers or words anywhere (not even on objects), no logos,
  no famous characters.
- Portrait format 3:4.

Subject: {subject}"""


def slug(subject: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", subject.lower()).strip("_")


def load_subjects(path: Path) -> list[str]:
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def extract_image(resp: dict) -> bytes | None:
    for cand in resp.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            data = (part.get("inlineData") or part.get("inline_data") or {}).get("data")
            if data:
                return base64.b64decode(data)
    return None


def generate(subject: str, model: str, key: str | None) -> bytes:
    body = {"contents": [{"parts": [{"text": PROMPT.format(subject=subject)}]}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "3:4", "imageSize": "1K"}}}
    for attempt in range(5):
        # bez GEMINI_API_KEY nagłówek z kluczem dokłada proxy środowiska chmurowego (Network secrets)
        headers = {"x-goog-api-key": key} if key else {}
        r = requests.post(URL.format(model=model), json=body, timeout=180, headers=headers)
        if r.status_code == 429 and "free_tier" in r.text:   # plan darmowy: limit 0 – ponawianie nic nie da
            raise SystemExit("Gemini: plan darmowy nie generuje obrazków – włącz płatności w aistudio.google.com.")
        if r.status_code in (429, 500, 502, 503, 504):   # limit albo przeciążenie – poczekaj i ponów
            time.sleep(20 * (attempt + 1))
            continue
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
        img = extract_image(r.json())
        if img:
            return img
        time.sleep(5)    # odpowiedź bez obrazka (np. sam tekst) – spróbuj jeszcze raz
    raise RuntimeError("brak obrazka po 5 próbach")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subjects", default=str(HERE / "subjects.txt"))
    ap.add_argument("--out", default=str(HERE / "art" / "src"))
    ap.add_argument("--only", action="append", help="tylko ten temat (można wiele razy)")
    ap.add_argument("--redo", action="store_true", help="nadpisz istniejące pliki")
    ap.add_argument("--extra", default="", help="dodatkowa reguła doklejana do tematu (np. paleta tomu sezonowego)")
    a = ap.parse_args()
    key = os.getenv("GEMINI_API_KEY")   # puste = klucz z proxy (sesja w chmurze)
    model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    subjects = a.only or load_subjects(Path(a.subjects))
    done = failed = 0
    for i, s in enumerate(subjects, 1):
        path = out / f"{slug(s)}.png"
        if path.exists() and not a.redo:
            continue
        try:
            path.write_bytes(generate(f"{s}. {a.extra}" if a.extra else s, model, key))
            done += 1
            print(f"[{i}/{len(subjects)}] {path.name}")
        except Exception as e:   # jeden nieudany temat nie przerywa paczki
            failed += 1
            print(f"[{i}/{len(subjects)}] BŁĄD {s}: {e}")
    print(f"Gotowe: {done} nowych, {failed} błędów → {out}")


if __name__ == "__main__":
    main()
