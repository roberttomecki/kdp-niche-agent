#!/usr/bin/env python3
"""Okładka „Good Old Days Trivia for Seniors” – retro lata 50.–70. (konwencja kategorii: ciepła, czytelna, nostalgiczna).

Użycie:  python cover/make_cover.py --pages 145

Cała okładka to jeden SVG (promienie słońca, płyta winylowa, telewizor z anteną, telefon z tarczą, tytuł z cieniem)
→ PNG 300 dpi przez Chromium (Playwright) → PDF dla KDP. Szer. = 0,125 + 8,5 + grzbiet + 8,5 + 0,125; wys. 11,25".
Fonty: Fraunces (OFL), Atkinson Hyperlegible Next (OFL) z repo.
"""
import argparse
import math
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


def sunburst(cx, cy, R, n=28):
    out = []
    for k in range(n):
        if k % 2:
            continue
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        out.append(f'<path d="M{cx},{cy} L{cx + R * math.cos(a0):.1f},{cy + R * math.sin(a0):.1f} '
                   f'L{cx + R * math.cos(a1):.1f},{cy + R * math.sin(a1):.1f} Z" fill="{CREAM2}"/>')
    return "".join(out)


def vinyl(cx, cy, r):
    g = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#16181b"/>']
    for k in range(6, 20, 2):
        g.append(f'<circle cx="{cx}" cy="{cy}" r="{r * k / 20:.1f}" fill="none" stroke="#2c3036" stroke-width="1.6"/>')
    g.append(f'<path d="M{cx - r * .75:.1f},{cy - r * .35:.1f} A{r * .82:.1f},{r * .82:.1f} 0 0 1 {cx - r * .2:.1f},{cy - r * .8:.1f}" '
             f'stroke="#4b525b" stroke-width="5" fill="none" stroke-linecap="round"/>')
    g.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .32:.1f}" fill="{RED}"/>')
    g.append(T(cx, cy - r * .08, "45", r * .16, "AtX", CREAM))
    g.append(T(cx, cy + r * .17, "RPM", r * .09, "AtB", CREAM))
    g.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .04:.1f}" fill="{CREAM}"/>')
    return "".join(g)


def tv(cx, cy, w):
    h = w * .78
    x, y = cx - w / 2, cy - h / 2
    g = [f'<line x1="{cx}" y1="{y + 4}" x2="{cx - w * .28:.1f}" y2="{y - h * .26:.1f}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>',
         f'<line x1="{cx}" y1="{y + 4}" x2="{cx + w * .3:.1f}" y2="{y - h * .24:.1f}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>',
         f'<circle cx="{cx}" cy="{y + 2}" r="9" fill="{INK}"/>',
         f'<rect x="{x - 8:.1f}" y="{y + 8:.1f}" width="{w + 16:.1f}" height="{h:.1f}" rx="26" fill="{ORANGE}" stroke="{INK}" stroke-width="5"/>',
         f'<rect x="{x + w * .08:.1f}" y="{y + h * .14:.1f}" width="{w * .64:.1f}" height="{h * .72:.1f}" rx="34" fill="#cfe3e2" stroke="{INK}" stroke-width="5"/>',
         f'<path d="M{x + w * .14:.1f},{y + h * .3:.1f} q{w * .1:.1f},-{h * .1:.1f} {w * .22:.1f},-{h * .06:.1f}" stroke="#ffffff" stroke-width="8" fill="none" stroke-linecap="round"/>']
    for k, yy in enumerate((.32, .55)):
        g.append(f'<circle cx="{x + w * .86:.1f}" cy="{y + h * yy:.1f}" r="{w * .055:.1f}" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>')
    for k in range(3):
        g.append(f'<line x1="{x + w * .8:.1f}" y1="{y + h * (.72 + k * .06):.1f}" x2="{x + w * .93:.1f}" y2="{y + h * (.72 + k * .06):.1f}" stroke="{INK}" stroke-width="4"/>')
    for sx in (.15, .85):
        g.append(f'<line x1="{x + w * sx:.1f}" y1="{y + h + 8:.1f}" x2="{x + w * sx + (-12 if sx < .5 else 12):.1f}" y2="{y + h + 40:.1f}" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    return "".join(g)


def phone(cx, cy, w):
    h = w * .62
    g = [f'<path d="M{cx - w / 2:.1f},{cy + h / 2:.1f} L{cx - w * .36:.1f},{cy - h * .2:.1f} '
         f'L{cx + w * .36:.1f},{cy - h * .2:.1f} L{cx + w / 2:.1f},{cy + h / 2:.1f} Z" fill="{TEAL}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>',
         f'<rect x="{cx - w * .52:.1f}" y="{cy - h * .62:.1f}" width="{w * 1.04:.1f}" height="{h * .3:.1f}" rx="{h * .15:.1f}" fill="{TEAL}" stroke="{INK}" stroke-width="5"/>']
    r = w * .24
    dy = cy + h * .16
    g.append(f'<circle cx="{cx}" cy="{dy:.1f}" r="{r:.1f}" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>')
    for k in range(10):
        a = math.radians(-60 + k * 27)
        g.append(f'<circle cx="{cx + r * .68 * math.cos(a):.1f}" cy="{dy + r * .68 * math.sin(a):.1f}" r="{r * .13:.1f}" fill="{INK}"/>')
    g.append(f'<circle cx="{cx}" cy="{dy:.1f}" r="{r * .3:.1f}" fill="{MUSTARD}" stroke="{INK}" stroke-width="3"/>')
    return "".join(g)


SRC_ART = HERE / "art" / "gemini_front_src.jpg"     # ilustracja z Gemini (Nano Banana), bez tekstu


def prep_art():
    """Utnij turkusową ramkę z Gemini i dopasuj do przodu ze spadem (8,625 × 11,25") w 300 dpi.
    Nadmiar wysokości tniemy z góry (tam są tylko promienie), żeby przedmioty zostały w całości."""
    im = Image.open(SRC_ART).convert("RGB")
    w, h = im.size
    im = im.crop((44, 44, w - 44, h))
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
    by, bw, bh = 244, W * .7, 80
    g += [f'<path d="M{cx - bw / 2 - 46:.1f},{by + 16} l46,0 0,{bh - 6} -46,0 18,-{(bh - 6) / 2:.1f} Z" fill="#9c2f29"/>',
          f'<path d="M{cx + bw / 2 + 46:.1f},{by + 16} l-46,0 0,{bh - 6} 46,0 -18,-{(bh - 6) / 2:.1f} Z" fill="#9c2f29"/>',
          f'<rect x="{cx - bw / 2:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" fill="{RED}" stroke="{INK}" stroke-width="4"/>',
          T(cx, by + bh - 16, "TRIVIA", 72, "Fr", CREAM, extra='letter-spacing="8"')]
    py = by + bh + 14
    g += [f'<rect x="{cx - 170:.1f}" y="{py}" width="340" height="66" rx="33" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>',
          T(cx, py + 49, "for Seniors", 50, "FrI", INK)]
    yb = H - BLEED * 72 - 40
    g += [f'<rect x="{fx}" y="{yb:.1f}" width="{W + 20}" height="{H - yb + 2:.1f}" fill="{TEAL}"/>',
          T(cx, yb + 28, "300 LARGE PRINT QUESTIONS  ·  1950s · 60s · 70s", 19, "AtX", CREAM,
            extra='letter-spacing="1"')]
    return "".join(g)


def front(fx):
    W, H = TRIM_W * 72, TRIM_H * 72 + 2 * BLEED * 72
    cx = fx + W / 2
    g = [f'<rect x="{fx}" y="0" width="{W + BLEED * 72 + 2}" height="{H}" fill="{CREAM}"/>',
         sunburst(cx, H * .58, W * 1.1),
         f'<circle cx="{cx}" cy="{H * .58:.1f}" r="{W * .36:.1f}" fill="{MUSTARD}" opacity=".9"/>',
         # górny pasek
         f'<rect x="{fx}" y="0" width="{W + 20}" height="{BLEED * 72 + 58:.1f}" fill="{TEAL}"/>',
         T(cx, BLEED * 72 + 40, "300 LARGE PRINT QUESTIONS  ·  FUN FACTS INSIDE", 17, "AtX", CREAM,
           extra='letter-spacing="1.5"'),
         shadow_text(cx, 205, "GOOD OLD", 92, TEAL, ORANGE, d=6, spacing=1),
         shadow_text(cx, 300, "DAYS", 112, TEAL, ORANGE, d=7, spacing=3)]
    # wstęga TRIVIA
    by, bw, bh = 330, W * .7, 86
    g += [f'<path d="M{cx - bw / 2 - 46:.1f},{by + 18} l46,0 0,{bh - 6} -46,0 18,-{(bh - 6) / 2:.1f} Z" fill="#9c2f29"/>',
          f'<path d="M{cx + bw / 2 + 46:.1f},{by + 18} l-46,0 0,{bh - 6} 46,0 -18,-{(bh - 6) / 2:.1f} Z" fill="#9c2f29"/>',
          f'<rect x="{cx - bw / 2:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" fill="{RED}" stroke="{INK}" stroke-width="4"/>',
          T(cx, by + bh - 18, "TRIVIA", 76, "Fr", CREAM, extra='letter-spacing="8"'),
          T(cx, by + bh + 64, "for Seniors", 56, "FrI", INK)]
    # przedmioty
    g += [vinyl(fx + W * .19, H * .735, 88), tv(cx + 4, H * .735, 176), phone(fx + W * .82, H * .775, 140)]
    # odznaka dekad
    bx, byy = fx + W * .855, 468
    g += [f'<circle cx="{bx:.1f}" cy="{byy}" r="58" fill="{TEAL}" stroke="{CREAM}" stroke-width="5"/>',
          T(bx, byy - 12, "1950s", 20, "AtX", CREAM), T(bx, byy + 11, "60s", 20, "AtX", CREAM),
          T(bx, byy + 34, "70s", 20, "AtX", CREAM)]
    # dolny pas
    g += [f'<rect x="{fx}" y="{H - BLEED * 72 - 92:.1f}" width="{W + 20}" height="{BLEED * 72 + 92:.1f}" fill="{TEAL}"/>',
          T(cx, H - BLEED * 72 - 52, "Music · Movies · TV · Sports · History · Food · Toys", 23, "AtB", CREAM),
          T(cx, H - BLEED * 72 - 20, "Easy-to-read print  ·  Answers at the end of each chapter", 18, "At", MUSTARD)]
    return "".join(g)


BLURB = ("Remember when a stamp cost a nickel, the whole family gathered around one TV set, "
         "and Elvis was on every radio? This book brings those years back, one question at a time.")
BULLETS = ["300 multiple-choice questions in 10 chapters",
           "A fun fact with every answer",
           "Large, clear print that is easy on the eyes",
           "Music, movies, TV, sports, news, space, home life, cars, food, toys and fashion",
           "Score card to play alone, with a partner or with the whole family",
           "A thoughtful gift for parents, grandparents and friends"]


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
         T(bw / 2, BLEED * 72 + 40, "GOOD OLD DAYS TRIVIA FOR SENIORS", 17, "AtX", CREAM, extra='letter-spacing="1.5"'),
         T(x0, 140, "Remember when...?", 46, "Fr", TEAL, "start")]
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
          T(x0 + 18, y + 54, "In what year did the Beatles first", 17, "AtB", INK, "start"),
          T(x0 + 18, y + 77, "appear on The Ed Sullivan Show?", 17, "AtB", INK, "start"),
          T(x0 + 18, y + 106, "A. 1962\u2003\u2003B. 1964\u2003\u2003C. 1966\u2003\u2003D. 1968", 17, "At", INK, "start"),
          T(x0 + 18, y + 134, "Answer: B. About 73 million people watched.", 15, "FrI", TEAL, "start")]
    assert y + 150 < H - BLEED * 72 - 0.4 * 72, "Tekst wychodzi poza dół okładki"
    return "".join(g)


def spine_g(sx, sw):
    H = TRIM_H * 72 + 2 * BLEED * 72
    g = [f'<rect x="{sx:.1f}" y="0" width="{sw:.1f}" height="{H}" fill="{TEAL}"/>']
    if sw >= 0.25 * 72:                          # tekst na grzbiecie tylko przy szerokim grzbiecie
        cx = sx + sw / 2
        size = min(13, sw * .5)
        g.append(f'<g transform="rotate(90 {cx:.1f} {H / 2:.1f})">'
                 + T(cx, H / 2 + size * .35, "GOOD OLD DAYS TRIVIA FOR SENIORS", size, "AtX", CREAM,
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
            f'<g clip-path="url(#cb)">{back(bw)}</g>{spine_g(bw, spine)}<g clip-path="url(#cf)">{(front_art if SRC_ART.exists() else front)(fx)}</g>')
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
    c.setTitle("Good Old Days Trivia for Seniors – cover")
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
    a = ap.parse_args()
    o = BOOK / "output"
    o.mkdir(exist_ok=True)
    build(a.pages, o / "trivia-for-seniors_8.5x11_cover.pdf", o / "trivia-for-seniors_8.5x11_cover_preview.png")


if __name__ == "__main__":
    main()
