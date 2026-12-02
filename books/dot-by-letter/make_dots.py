#!/usr/bin/env python3
"""Dot by Letter: obrazek (płaskie kolory na czarnym tle) → strona z kropkami i literami + klucz kolorów.

Strona: czarne tło na spad (8,5 × 11" + 0,125" spadu), białe kropki w układzie plastra miodu,
w każdej litera koloru; tło obrazka też ma kropki (ciemny kolor), żeby kształt był niespodzianką.
Każdy kolor obrazka trafia do najbliższego koloru z typowego zestawu markerów (PALETTE).

  python books/dot-by-letter/make_dots.py art/src/*.jpg --out output/sample   # strony PDF + podglądy PNG
"""
import argparse
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.colors import black, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[2]
FONT = ROOT / "tools" / "fonts" / "AtkinsonHyperlegibleNext-Bold.ttf"
pdfmetrics.registerFont(TTFont("Atk", str(FONT)))

IN = 72
# DOT_TRIM_W=8.25 – wersja hardcover (KDP nie ma twardej oprawy 8,5 × 11")
TRIM_W, TRIM_H, BLEED = float(os.getenv("DOT_TRIM_W", "8.5")), 11.0, 0.125
PAGE_W, PAGE_H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED
MARGIN, TOP, KEY_H = 0.55, 0.5, 0.6           # cale; obrazek na całą prawą stronę, klucz na lewej
COLS = 40
BG = "BG"                                      # tło obrazka: bez kropek, zostaje czarne (jak u lidera niszy)

# typowe kolory zestawów markerów (nazwy po angielsku – rynek US)
PALETTE = {
    "Red": (220, 30, 45), "Dark Red": (140, 20, 35), "Orange": (250, 120, 20), "Light Orange": (255, 170, 80),
    "Yellow": (255, 210, 20), "Light Yellow": (255, 240, 160), "Lime Green": (150, 210, 50),
    "Green": (30, 160, 70), "Dark Green": (20, 90, 45), "Turquoise": (50, 205, 210), "Light Blue": (160, 210, 245),
    "Blue": (40, 100, 220), "Dark Blue": (20, 35, 110), "Purple": (120, 60, 180), "Lavender": (190, 160, 230),
    "Pink": (250, 130, 190), "Light Pink": (250, 200, 220), "Brown": (150, 80, 40), "Tan": (210, 160, 110),
    "Peach": (250, 205, 170), "White": (255, 255, 255), "Gray": (140, 140, 140),
}
MAX_COLORS = 12
# stałe litery dla całej książki: klient raz opisuje markery (A = Red …) i koloruje bez szukania
LETTERS = {name: chr(65 + i) for i, name in enumerate(PALETTE)}


def _dist(a, b):
    """Odległość kolorów „redmean” – tania i bliższa ludzkiemu oku niż zwykła RGB."""
    r = (a[0] + b[0]) / 2
    d = [a[i] - b[i] for i in range(3)]
    return math.sqrt((2 + r / 256) * d[0] ** 2 + 4 * d[1] ** 2 + (2 + (255 - r) / 256) * d[2] ** 2)


def nearest(rgb, names=PALETTE):
    return min(names, key=lambda n: _dist(rgb, PALETTE[n]))


def layout():
    """Obszar obrazka (x, y, w, h w calach od lewego dolnego rogu strony ze spadem) dla proporcji 3:4."""
    area_w, area_h = TRIM_W - 2 * MARGIN, TRIM_H - TOP - KEY_H
    h = min(area_h, area_w * 4 / 3)
    w = h * 3 / 4
    return BLEED + (TRIM_W - w) / 2, BLEED + KEY_H, w, h


def dot_grid(img: Image.Image, cols: int = COLS):
    """Kropki w układzie plastra miodu: [(x, y, kolor)] we współrzędnych 0..1 obrazka (y od góry)."""
    a = np.asarray(img.convert("RGB"), dtype=np.int32)
    H, W = a.shape[:2]
    s = 1 / cols                                   # odstęp w szerokościach obrazka
    row_h = s * math.sqrt(3) / 2 * W / H           # w wysokościach obrazka
    rows = int(1 / row_h)
    r = max(1, int(W * s * 0.35))                  # promień próbkowania w pikselach
    out = []
    for j in range(rows):
        y = (j + 0.5) * row_h + (1 - rows * row_h) / 2
        off = 0.5 if j % 2 else 0.0
        for i in range(cols - (1 if off else 0)):
            x = (i + 0.5 + off) * s
            px, py = int(x * W), int(y * H)
            patch = a[max(0, py - r):py + r + 1, max(0, px - r):px + r + 1].reshape(-1, 3)
            out.append((x, y, tuple(int(v) for v in np.median(patch, axis=0)), j, i))
    return [d[:3] for d in out], s, [d[3:] for d in out]


def neighbours(j, i):
    """Sąsiedzi w plastrze miodu (wiersze nieparzyste przesunięte o pół kropki w prawo)."""
    side = [(j, i - 1), (j, i + 1)]
    di = (-1, 0) if j % 2 == 0 else (0, 1)
    return side + [(j + dj, i + d) for dj in (-1, 1) for d in di]


def despeckle(names, pos):
    """Kropka bez ani jednego sąsiada w tym samym kolorze to artefakt krawędzi → kolor większości sąsiadów."""
    at = {p: k for k, p in enumerate(pos)}
    out = list(names)
    for k, (j, i) in enumerate(pos):
        nb = [names[at[q]] for q in neighbours(j, i) if q in at]
        if nb and names[k] not in nb:
            out[k] = max(sorted(set(nb)), key=nb.count)   # sorted: ten sam wynik przy każdym uruchomieniu
    return out


def background(dots, pos) -> set[int]:
    """Tło = kolor brzegu obrazka i wszystko z nim połączone (model nie zawsze daje czarne tło),
    plus prawie czarne dziury wewnątrz (np. otwór ucha kubka), gdy tło jest ciemne."""
    at = {p: k for k, p in enumerate(pos)}
    rows = max(j for j, _ in pos)
    edge = [k for k, (j, i) in enumerate(pos) if j in (0, rows) or i == 0 or (j, i + 1) not in at]
    bg = tuple(int(v) for v in np.median([dots[k][2] for k in edge], axis=0))
    close = lambda k: _dist(dots[k][2], bg) < 90
    seen, stack = set(), [k for k in edge if close(k)]
    while stack:
        k = stack.pop()
        if k in seen:
            continue
        seen.add(k)
        stack += [at[q] for q in neighbours(*pos[k]) if q in at and at[q] not in seen and close(at[q])]
    if max(bg) < 60:
        seen |= {k for k, d in enumerate(dots) if max(d[2]) < 45}
    return seen


def assign(dots, pos=None):
    """Kolor każdej kropki → nazwa z palety; tło → BG (bez kropki); maks. MAX_COLORS kolorów.
    Zwraca (names, letters) – letters to stałe litery (LETTERS) tylko użytych kolorów."""
    bg = background(dots, pos) if pos else {k for k, d in enumerate(dots) if max(d[2]) < 45}
    names = [BG if k in bg else nearest(c) for k, (_, _, c) in enumerate(dots)]
    if pos:
        names = despeckle(names, pos)
    counts = {n: names.count(n) for n in sorted(set(names)) if n != BG}
    keep = [n for n in sorted(counts, key=lambda n: -counts[n]) if counts[n] >= 4][:MAX_COLORS]
    names = [n if n == BG or n in keep else nearest(PALETTE[n], keep) for n in names]
    return names, {n: LETTERS[n] for n in set(names) if n != BG}


def draw_key_page(c: canvas.Canvas, letters, number: int):
    """Lewa strona: klucz kolorów do obrazka na stronie obok (przebicie markera trafia tutaj, nie w obrazek)."""
    c.setFillColor(black)
    c.rect(0, 0, PAGE_W * IN, PAGE_H * IN, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Atk", 26)
    c.drawCentredString(PAGE_W / 2 * IN, (BLEED + 8.6) * IN, f"#{number}")
    c.setFont("Atk", 14)
    c.drawCentredString(PAGE_W / 2 * IN, (BLEED + 8.2) * IN, "Color Key")
    entries = sorted(letters.items(), key=lambda kv: kv[1])
    for k, (name, letter) in enumerate(entries):
        cx = (BLEED + 2.0 + (k % 2) * 3.0) * IN
        cy = (BLEED + 7.4 - (k // 2) * 0.62) * IN
        c.setFillColor(white)
        c.circle(cx, cy, 0.2 * IN, stroke=0, fill=1)
        c.setFillColor(black)
        c.setFont("Atk", 15)
        c.drawCentredString(cx, cy - 5.2, letter)
        c.setFillColor(white)
        c.setFont("Atk", 15)
        c.drawString(cx + 0.35 * IN, cy - 5.2, name)


def draw_pdf_page(c: canvas.Canvas, dots, names, letters, s, number: int):
    x0, y0, w, h = layout()
    c.setFillColor(black)
    c.rect(0, 0, PAGE_W * IN, PAGE_H * IN, stroke=0, fill=1)
    d = s * w * 0.86                                # średnica kropki w calach
    c.setFillColor(white)
    pts = [(x, y, n) for (x, y, _), n in zip(dots, names) if n != BG]
    for x, y, n in pts:
        cx, cy = (x0 + x * w) * IN, (y0 + (1 - y) * h) * IN
        c.circle(cx, cy, d / 2 * IN, stroke=0, fill=1)
    fs = d * IN * 0.62
    c.setFillColor(black)
    c.setFont("Atk", fs)
    for x, y, n in pts:
        cx, cy = (x0 + x * w) * IN, (y0 + (1 - y) * h) * IN
        c.drawCentredString(cx, cy - fs * 0.36, letters[n])
    c.setFillColor(white)
    c.setFont("Atk", 10)   # numer w prawym górnym rogu – na dole koliduje z 3. rzędem klucza
    c.drawRightString((BLEED + TRIM_W - MARGIN) * IN, (BLEED + TRIM_H - 0.55) * IN, f"#{number}")


def preview_png(dots, names, letters, s, path: Path, colored: bool, dpi: int = 100):
    """Podgląd strony: colored=False – jak w druku, True – po pokolorowaniu (do sprawdzenia i na okładkę)."""
    W, H = int(PAGE_W * dpi), int(PAGE_H * dpi)
    im = Image.new("RGB", (W, H), "black")
    dr = ImageDraw.Draw(im)
    x0, y0, w, h = layout()
    d = s * w * 0.86 * dpi
    font = ImageFont.truetype(str(FONT), max(6, int(d * 0.62)))
    for (x, y, _), n in zip(dots, names):
        if n == BG:
            continue
        cx, cy = (x0 + x * w) * dpi, H - (y0 + (1 - y) * h) * dpi
        dr.ellipse([cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2], fill=PALETTE[n] if colored else "white")
        if not colored:
            dr.text((cx, cy), letters[n], fill="black", font=font, anchor="mm")
    im.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", default=str(Path(__file__).parent / "output" / "sample"))
    ap.add_argument("--cols", type=int, default=COLS)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(out / "pages.pdf"), pagesize=(PAGE_W * IN, PAGE_H * IN))
    for i, f in enumerate(a.images, 1):
        dots, s, pos = dot_grid(Image.open(f), a.cols)
        names, letters = assign(dots, pos)
        draw_key_page(c, letters, i)
        c.showPage()
        draw_pdf_page(c, dots, names, letters, s, i)
        c.showPage()
        stem = f"{i:02d}_{Path(f).stem}"
        preview_png(dots, names, letters, s, out / f"{stem}_page.png", colored=False)
        preview_png(dots, names, letters, s, out / f"{stem}_colored.png", colored=True)
        print(f"{f}: {len(dots)} kropek, {len(letters)} kolorów: "
              + ", ".join(f"{l}={n}" for n, l in sorted(letters.items(), key=lambda kv: kv[1])))
    c.save()
    print(out / "pages.pdf")


if __name__ == "__main__":
    main()
