#!/usr/bin/env python3
"""Okładka „Good Old Days Puzzle Book for Seniors” – tom 2 serii, ten sam styl co trivia-for-seniors.

Użycie:  python cover/make_cover.py --pages 164

Ilustracja z Gemini (cover/art/gemini_front_src.jpg, bez tekstu) + tytuł i teksty nakładane kodem w SVG
→ PNG 300 dpi przez Chromium (Playwright) → PDF dla KDP. Szer. = 0,125 + 8,5 + grzbiet + 8,5 + 0,125; wys. 11,25".
Fonty: Fraunces (OFL), Atkinson Hyperlegible Next (OFL) z repo.
"""
import argparse
import subprocess
from pathlib import Path

from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
ROOT = BOOK.parent.parent
DPI = 300
TRIM_W, TRIM_H, BLEED = 8.5, 11.0, 0.125
CREAM, CREAM2 = "#f8ecd1", "#f1dfb8"
TEAL, TEAL2 = "#1d4e5f", "#123844"
ORANGE, MUSTARD, RED = "#e07a2e", "#f2b632", "#c8423a"
INK = "#1d2327"
FONTS = {"Fr": "series/golden-stitch/fonts/Fraunces-ExtraBold.ttf",
         "FrS": "series/golden-stitch/fonts/Fraunces-SemiBold.ttf",
         "FrI": "series/golden-stitch/fonts/Fraunces-Italic.ttf",
         "At": "tools/fonts/AtkinsonHyperlegibleNext-Regular.ttf",
         "AtB": "tools/fonts/AtkinsonHyperlegibleNext-Bold.ttf",
         "AtX": "tools/fonts/AtkinsonHyperlegibleNext-ExtraBold.ttf"}


def T(x, y, s, size, font="Fr", fill=INK, anchor="middle", extra=""):
    s = s.replace("&", "&amp;")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{s}</text>')


def shadow_text(x, y, s, size, fill, shade, d=5, font="Fr", spacing=0):
    ls = f'letter-spacing="{spacing}"'
    return (T(x + d, y + d, s, size, font, shade, extra=ls) + T(x, y, s, size, font, fill, extra=ls))



DRAFT = False                                      # --draft: podgląd układu z ilustracji w niskiej rozdzielczości
SRC_ART = HERE / "art" / "gemini_front_src.jpg"     # ilustracja z Gemini (Nano Banana), bez tekstu


def prep_art():
    """Dopasuj ilustrację do przodu ze spadem (8,625 × 11,25") w 300 dpi.
    Nadmiar wysokości tniemy z góry (tam są tylko promienie), żeby przedmioty zostały w całości."""
    im = Image.open(SRC_ART).convert("RGB")
    w, h = im.size
    assert DRAFT or min(w, h * 3 / 4) >= 1700, f"ilustracja {w}×{h} za mała do druku 300 dpi – pobierz pełny rozmiar z Gemini"
    W, H = round((TRIM_W + BLEED) * DPI), round((TRIM_H + 2 * BLEED) * DPI)
    im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 1.0))
    out = HERE / "art" / "front_art.jpg"
    im.save(out, quality=95, dpi=(DPI, DPI))
    return out


def front_art(fx):
    """Przód z ilustracją Gemini: tytuł w górnej części z promieniami, wąski pas na dole."""
    W, H = TRIM_W * 72, TRIM_H * 72 + 2 * BLEED * 72
    cx = fx + W / 2
    art = prep_art()
    g = [f'<image href="{art.as_uri()}" x="{fx:.2f}" y="0" width="{W + BLEED * 72:.2f}" height="{H:.2f}" preserveAspectRatio="none"/>',
         shadow_text(cx, 122, "GOOD OLD", 90, TEAL, ORANGE, d=6, spacing=1),
         shadow_text(cx, 222, "DAYS", 110, TEAL, ORANGE, d=7, spacing=3)]
    by, bw, bh = 244, W * .78, 80
    g += [f'<path d="M{cx - bw / 2 - 46:.1f},{by + 16} l46,0 0,{bh - 6} -46,0 18,-{(bh - 6) / 2:.1f} Z" fill="#9c2f29"/>',
          f'<path d="M{cx + bw / 2 + 46:.1f},{by + 16} l-46,0 0,{bh - 6} 46,0 -18,-{(bh - 6) / 2:.1f} Z" fill="#9c2f29"/>',
          f'<rect x="{cx - bw / 2:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" fill="{RED}" stroke="{INK}" stroke-width="4"/>',
          T(cx, by + bh - 19, "PUZZLE BOOK", 58, "Fr", CREAM, extra='letter-spacing="4"')]
    py = by + bh + 14
    g += [f'<rect x="{cx - 170:.1f}" y="{py}" width="340" height="66" rx="33" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>',
          T(cx, py + 49, "for Seniors", 50, "FrI", INK)]
    # odznaka: konkurencja w topie pokazuje LARGE PRINT i liczbę łamigłówek w miniaturze
    bx, byy = fx + W * .855, 448
    g += [f'<circle cx="{bx:.1f}" cy="{byy}" r="62" fill="{RED}" stroke="{CREAM}" stroke-width="5"/>',
          T(bx, byy - 18, "LARGE", 21, "AtX", CREAM), T(bx, byy + 5, "PRINT", 21, "AtX", CREAM),
          T(bx, byy + 34, "110 puzzles", 15, "AtB", MUSTARD)]
    yb = H - BLEED * 72 - 74
    g += [f'<rect x="{fx}" y="{yb:.1f}" width="{W + 20}" height="{H - yb + 2:.1f}" fill="{TEAL}"/>',
          T(cx, yb + 32, "Word Search · Crosswords · Sudoku · Scrambles", 24, "AtX", CREAM),
          T(cx, yb + 60, "110 LARGE PRINT PUZZLES  ·  1950s · 60s · 70s  ·  SOLUTIONS INCLUDED", 16, "AtB", MUSTARD,
            extra='letter-spacing="0.5"')]
    return "".join(g)



BLURB = ("Remember sock hops, drive-in movies and the whole family gathered around one TV set? "
         "Every puzzle in this book takes you back to the 1950s, 60s and 70s.")
BULLETS = ["40 themed word searches, never spelled backwards",
           "20 crosswords with friendly clues, grid and clues side by side",
           "30 sudoku puzzles from easy to medium",
           "20 nostalgic word scrambles",
           "Large, clear print, one puzzle per page",
           "All solutions at the back of the book"]


def wrap(text, n):
    out, line = [], ""
    for w in text.split():
        if len(line) + len(w) + 1 > n:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line]


def back(bw):
    H = TRIM_H * 72 + 2 * BLEED * 72
    x0 = BLEED * 72 + 54
    g = [f'<rect x="0" y="0" width="{bw + 2}" height="{H}" fill="{CREAM}"/>',
         f'<rect x="0" y="0" width="{bw + 2}" height="{BLEED * 72 + 58:.1f}" fill="{TEAL}"/>',
         T(bw / 2, BLEED * 72 + 40, "GOOD OLD DAYS PUZZLE BOOK FOR SENIORS", 17, "AtX", CREAM, extra='letter-spacing="1.5"'),
         T(x0, 140, "Pencils ready?", 46, "Fr", TEAL, "start")]
    y = 186
    for ln in wrap(BLURB, 52):
        g.append(T(x0, y, ln, 19, "At", INK, "start"))
        y += 28
    y += 16
    for b in BULLETS:
        g.append(f'<circle cx="{x0 + 7}" cy="{y - 6}" r="5.5" fill="{ORANGE}"/>')
        for ln in wrap(b, 50):
            g.append(T(x0 + 24, y, ln, 18, "AtB", INK, "start"))
            y += 26
        y += 6
    # przykładowe pytanie – w lewej części, bo prawy dolny róg (ok. 2 × 1,2") zajmie kod kreskowy KDP
    y += 10
    bar_x = bw - 0.25 * 72 - 2.0 * 72
    bxw = bar_x - x0 - 18
    g += [f'<rect x="{x0}" y="{y}" width="{bxw:.1f}" height="150" rx="14" fill="#ffffff" stroke="{TEAL}" stroke-width="3"/>',
          T(x0 + 18, y + 28, "TRY ONE:", 16, "AtX", ORANGE, "start"),
          T(x0 + 18, y + 56, "Unscramble this coin-operated", 17, "AtB", INK, "start"),
          T(x0 + 18, y + 79, "music machine:", 17, "AtB", INK, "start"),
          T(x0 + 18, y + 112, "X O K E B U J", 24, "AtX", TEAL, "start", 'letter-spacing="2"'),
          T(x0 + 18, y + 138, "Answer: JUKEBOX", 15, "FrI", TEAL, "start")]
    assert y + 150 < H - BLEED * 72 - 0.4 * 72, "Tekst wychodzi poza dół okładki"
    return "".join(g)


def spine_g(sx, sw):
    H = TRIM_H * 72 + 2 * BLEED * 72
    g = [f'<rect x="{sx:.1f}" y="0" width="{sw:.1f}" height="{H}" fill="{TEAL}"/>']
    if sw >= 0.25 * 72:                          # tekst na grzbiecie tylko przy szerokim grzbiecie
        cx = sx + sw / 2
        size = min(13, sw * .5)
        g.append(f'<g transform="rotate(90 {cx:.1f} {H / 2:.1f})">'
                 + T(cx, H / 2 + size * .35, "GOOD OLD DAYS PUZZLE BOOK FOR SENIORS", size, "AtX", CREAM,
                     extra='letter-spacing="1.5"') + "</g>")
    return "".join(g)


def svg(pages):
    spine = pages * 0.002252 * 72
    full_w = (BLEED + TRIM_W) * 144 + spine
    full_h = (TRIM_H + 2 * BLEED) * 72
    bw = (BLEED + TRIM_W) * 72
    fx = bw + spine
    fonts = "".join(f'@font-face{{font-family:"{n}";src:url("{(ROOT / f).as_uri()}")}}' for n, f in FONTS.items())
    body = (f'<clipPath id="cb"><rect x="0" y="0" width="{bw:.2f}" height="{full_h}"/></clipPath>'
            f'<clipPath id="cf"><rect x="{fx:.2f}" y="0" width="{full_w - fx:.2f}" height="{full_h}"/></clipPath>'
            f'<g clip-path="url(#cb)">{back(bw)}</g>{spine_g(bw, spine)}<g clip-path="url(#cf)">{front_art(fx)}</g>')
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {full_w:.2f} {full_h:.2f}" '
           f'width="{full_w:.2f}" height="{full_h:.2f}"><style>{fonts}</style>{body}</svg>')
    return doc, full_w, full_h, fx


def render(doc, w_pt, h_pt, out_png):
    tmp = out_png.with_suffix(".html")
    tmp.write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:0">{doc}</body></html>', encoding="utf-8")
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": round(w_pt), "height": round(h_pt)}, device_scale_factor=DPI / 72)
        pg.goto(tmp.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.locator("svg").screenshot(path=str(out_png))
        br.close()
    tmp.unlink()


def build(pages, out, preview):
    doc, w, h, fx = svg(pages)
    png = out.with_name(out.stem + "_art.png")
    render(doc, w, h, png)
    jpg = png.with_suffix(".jpg")
    Image.open(png).convert("RGB").save(jpg, quality=95, subsampling=0, dpi=(DPI, DPI))
    png.unlink()
    c = canvas.Canvas(str(out), pagesize=(w, h))
    c.setTitle("Good Old Days Puzzle Book for Seniors – cover")
    c.setAuthor("Robert Tomecki")
    c.drawImage(str(jpg), 0, 0, w, h)
    c.showPage()
    c.save()
    jpg.unlink()
    subprocess.run(["pdftoppm", "-r", "60", "-png", "-singlefile", str(out), str(preview.with_suffix(""))], check=True)
    im = Image.open(preview)
    f0 = round(fx / 72 * 60)
    fr = im.crop((f0, round(BLEED * 60), f0 + round(TRIM_W * 60), round((BLEED + TRIM_H) * 60)))
    fr.resize((160, round(160 * TRIM_H / TRIM_W)), Image.LANCZOS).save(preview.with_name(preview.stem.replace("_preview", "_thumb160") + ".png"))
    fr.save(preview.with_name(preview.stem.replace("_preview", "_front") + ".png"))
    print(f"{out}  {w / 72:.4f} × {h / 72:.2f} in, grzbiet {pages * 0.002252:.4f} in")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, required=True)
    ap.add_argument("--draft", action="store_true")
    a = ap.parse_args()
    global DRAFT
    DRAFT = a.draft
    o = BOOK / "output"
    o.mkdir(exist_ok=True)
    build(a.pages, o / "puzzles-for-seniors_8.5x11_cover.pdf", o / "puzzles-for-seniors_8.5x11_cover_preview.png")


if __name__ == "__main__":
    main()
