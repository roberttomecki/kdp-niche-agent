#!/usr/bin/env python3
"""Okładka „Coin Collecting Treasure Hunt for Kids” (KDP paperback 8,5 × 11", ze spadem).

Użycie:  python cover/make_cover.py --pages 104 [--seed 3]

Grafika: cover/golden_hoard.js (p5.js) – monety w spirali Vogla, nominał wg n mod F + rundy Fibonacciego.
Układ jak w rodzinie Golden Stitch: dolny kremowy pas = 11"/φ² ≈ 4,2", środek spirali w złotym punkcie przodu.
Okładka KDP: szerokość = 0,125 + 8,5 + grzbiet + 8,5 + 0,125; wysokość 11,25"; grzbiet = strony × 0,002252".
"""
import argparse
import base64
import json
import subprocess
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
ROOT = BOOK.parent.parent
SERIES = ROOT / "series" / "golden-stitch"
for name, f in [("Serif", "series/golden-stitch/fonts/Fraunces-SemiBold"),
                ("Serif-Black", "series/golden-stitch/fonts/Fraunces-ExtraBold"),
                ("Serif-It", "series/golden-stitch/fonts/Fraunces-Italic"),
                ("Sans", "tools/fonts/AtkinsonHyperlegibleNext-Regular"),
                ("Sans-Bold", "tools/fonts/AtkinsonHyperlegibleNext-Bold"),
                ("Sans-Black", "tools/fonts/AtkinsonHyperlegibleNext-ExtraBold"),
                ("Kick", "series/golden-stitch/fonts/Jost-Bold")]:
    pdfmetrics.registerFont(TTFont(name, str(ROOT / f"{f}.ttf")))

PHI = (1 + 5 ** 0.5) / 2
IN = 72.0
DPI = 300
TRIM_W, TRIM_H, BLEED = 8.5, 11.0, 0.125
BAND = TRIM_H / PHI ** 2
GROUND = "#0f2238"   # granat
GLOW = "#21507a"
CREAM = "#f7eedd"
COPPER = "#c8692f"
GOLD = "#e0aa34"
NAVY = HexColor(GROUND)
SOFT = HexColor("#4a5d73")

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<script src="{p5}"></script><script src="{js}"></script></head><body style="margin:0">
<script>window.CFG={cfg};
new p5(function(p){{p.setup=function(){{p.pixelDensity(1);p.createCanvas(CFG.W,CFG.H);p.noLoop();
GoldenHoard.render(p,CFG);window.PNG=p.canvas.toDataURL('image/png');}};}});</script></body></html>"""


def render_many(jobs):
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page()
        for cfg, out in jobs:
            tmp = Path(out).with_suffix(".html")
            tmp.write_text(PAGE.format(p5=(SERIES / "p5.min.js").as_uri(), js=(HERE / "golden_hoard.js").as_uri(),
                                       cfg=json.dumps(cfg)), encoding="utf-8")
            pg.goto(tmp.as_uri())
            pg.wait_for_function("window.PNG !== undefined", timeout=600_000)
            Path(out).write_bytes(base64.b64decode(pg.evaluate("window.PNG").split(",", 1)[1]))
            tmp.unlink()
        br.close()


def art_jobs(seed, out_dir, panel_w, panel_h):
    s = DPI
    front = {"seed": seed, "W": round(panel_w * s), "H": round(panel_h * s),
             "cx": (TRIM_W / PHI) * s, "cy": (panel_h - (BLEED + BAND + (TRIM_H - BAND) / PHI)) * s,
             "count": 330, "spacing": 0.38 * s, "armsF": 13, "jitter": 0.15, "scale": 1.55, "unitPx": s, "grain": 1.0,
             "ground": GROUND, "glow": GLOW}
    back = dict(front, seed=seed + 1000, cx=(BLEED + 1.0) * s, cy=(BLEED + 1.1) * s, count=120,
                spacing=0.27 * s, glow="#173a5a")
    return [(front, out_dir / f"front_s{seed}.png"), (back, out_dir / f"back_s{seed}.png")]


def to_jpeg(png):
    jpg = png.with_suffix(".jpg")
    Image.open(png).convert("RGB").save(jpg, quality=95, subsampling=0, dpi=(DPI, DPI))
    return jpg


def reeded_line(c, x0, x1, y, col, h=5.0):
    c.setStrokeColor(col)
    c.setLineWidth(1.6)
    c.line(x0, y, x1, y)
    c.setLineWidth(1.0)
    x = x0
    while x <= x1:
        c.line(x, y - h, x, y + h)
        x += 4.2


def phi_mark(c, x, y, r, col):
    c.setStrokeColor(col)
    c.setLineWidth(r * 0.22)
    c.ellipse(x - r * 0.78, y - r * 0.62, x + r * 0.78, y + r * 0.62, stroke=1, fill=0)
    c.line(x, y - r * 1.15, x, y + r * 1.15)


def fit(text, font, max_w, start):
    size = start
    while pdfmetrics.stringWidth(text, font, size) > max_w and size > 6:
        size -= 0.5
    return size


def spaced(c, x, y, text, font, size, tracking, align="left"):
    w = sum(pdfmetrics.stringWidth(ch, font, size) for ch in text) + tracking * (len(text) - 1)
    x -= w / 2 if align == "center" else (w if align == "right" else 0)
    c.setFont(font, size)
    for ch in text:
        c.drawString(x, y, ch)
        x += pdfmetrics.stringWidth(ch, font, size) + tracking


def wrap(text, font, size, width):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= width:
            line = t
        else:
            out.append(line)
            line = w
    return out + ([line] if line else [])


def front_text(c, fx, band_top):
    x0, x1 = fx + 0.6 * IN, fx + TRIM_W * IN - 0.6 * IN
    reeded_line(c, fx - BLEED * IN, fx + (TRIM_W + BLEED) * IN, band_top, HexColor(COPPER))
    y = band_top - 0.75 * IN
    c.setFillColor(HexColor(COPPER))
    spaced(c, x0, y, "50 POCKET-CHANGE CHALLENGES", "Kick", 10.5, 2.0)
    spaced(c, x1, y, "AGES 8-12", "Kick", 10.5, 2.0, align="right")
    c.setFillColor(NAVY)
    size = fit("Coin Collecting", "Serif-Black", x1 - x0, 110)
    yt = y - 0.3 * IN - size * 0.72
    c.setFont("Serif-Black", size)
    c.drawString(x0 - size * 0.03, yt, "Coin Collecting")
    size2 = fit("Treasure Hunt for Kids", "Serif", x1 - x0, 58)
    yt2 = yt - size2 * 1.15
    c.setFont("Serif", size2)
    c.drawString(x0, yt2, "Treasure Hunt for Kids")
    c.setFillColor(SOFT)
    spaced(c, x0, yt2 - 0.45 * IN, "MINT MARKS  ·  QUARTER CHECKLISTS  ·  COIN CONDITION  ·  FINDS LOG",
           "Kick", 9.8, 1.1)
    # wyróżnik: nowe monety 2026 (koło-moneta + tekst)
    yb = BLEED * IN + 0.55 * IN
    c.setFillColor(HexColor(GOLD))
    c.circle(x0 + 9, yb + 4, 9, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.setFont("Kick", 8)
    c.drawCentredString(x0 + 9, yb + 1.2, "250")
    c.setFillColor(HexColor(COPPER))
    spaced(c, x0 + 26, yb, "INCLUDES THE NEW 1776 ~ 2026 COINS", "Kick", 10.5, 1.6)


BACK_HEAD = ("Every coin has a story.", "Go find it!")
BACK_TEXT = ("Pocket change is full of hidden treasure: silver dimes, wheat pennies, W quarters and the brand-new "
             "1776 ~ 2026 coins. This book turns young collectors into real coin detectives, with simple "
             "lessons, exciting challenges and a place to record every find.")
BULLETS = [
    "50 coin hunt challenges with stars, ranks and a Master Coin Hunter certificate",
    "How to read a coin, find the mint mark, judge condition and care for a collection",
    "Checklists: 50 state quarters, national park quarters, American Women and 2026 quarters",
    "Penny year hunt 1959-2025, special coins to spot and a treasure spotter's guide",
    "Coin finds log, 20 Star Find pages for rubbings, trade log and wish list",
]


def back_text(c, bx, band_top):
    x0, x1 = bx + 0.6 * IN, bx + TRIM_W * IN - 0.6 * IN
    reeded_line(c, bx - BLEED * IN, bx + TRIM_W * IN, band_top, HexColor(COPPER))
    c.setFillColor(HexColor(CREAM))
    y = band_top + 2.7 * IN
    for ln in BACK_HEAD:
        c.setFont("Serif-Black", 28)
        c.drawString(x0, y, ln)
        y -= 33
    y -= 6
    c.setFillColor(HexColor("#d9e2ec"))
    for ln in wrap(BACK_TEXT, "Sans", 12.5, x1 - x0):
        c.setFont("Sans", 12.5)
        c.drawString(x0, y, ln)
        y -= 17.5
    c.setFillColor(NAVY)
    y = band_top - 0.5 * IN
    spaced(c, x0, y, "INSIDE", "Kick", 10, 2.2)
    y -= 22
    for item in BULLETS:
        c.setFillColor(HexColor(GOLD))
        c.circle(x0 + 3.5, y + 3.6, 3.4, stroke=0, fill=1)
        c.setFillColor(NAVY)
        for ln in wrap(item, "Sans", 11.2, x1 - x0 - 16):
            c.setFont("Sans", 11.2)
            c.drawString(x0 + 14, y, ln)
            y -= 14.5
        y -= 4.5
    yb = BLEED * IN + 0.45 * IN
    phi_mark(c, x0 + 7, yb + 4, 8.5, NAVY)
    c.setFont("Sans", 8.5)
    c.setFillColor(SOFT)
    c.drawString(x0 + 22, yb, "8.5 × 11 in  ·  black and white interior  ·  for young coin collectors")


def build(pages, seed, out, art_dir, preview, skip_render=False):
    spine = pages * 0.002252
    full_w = BLEED + TRIM_W + spine + TRIM_W + BLEED
    full_h = TRIM_H + 2 * BLEED
    front_x = BLEED + TRIM_W + spine
    jobs = art_jobs(seed, art_dir, TRIM_W + BLEED, full_h)
    if not skip_render:
        render_many(jobs)
    front_jpg, back_jpg = (to_jpeg(p) for _, p in jobs)
    c = canvas.Canvas(str(out), pagesize=(full_w * IN, full_h * IN), initialFontName="Sans")
    c.setTitle("Coin Collecting Treasure Hunt for Kids – cover")
    c.setAuthor("Robert Tomecki")
    c.setFillColor(NAVY)
    c.rect(0, 0, full_w * IN, full_h * IN, stroke=0, fill=1)
    c.drawImage(str(back_jpg), 0, 0, (BLEED + TRIM_W) * IN, full_h * IN)
    c.drawImage(str(front_jpg), front_x * IN, 0, (TRIM_W + BLEED) * IN, full_h * IN)
    band_top = (BLEED + BAND) * IN
    c.setFillColor(HexColor(CREAM))
    c.rect(0, 0, full_w * IN, band_top, stroke=0, fill=1)
    front_text(c, front_x * IN, band_top)
    back_text(c, BLEED * IN, band_top)
    c.showPage()
    c.save()
    subprocess.run(["pdftoppm", "-r", "60", "-png", "-singlefile", str(out), str(preview.with_suffix(""))], check=True)
    im = Image.open(preview)
    fx0 = round(front_x * 60)
    front = im.crop((fx0, round(BLEED * 60), fx0 + round(TRIM_W * 60), round((BLEED + TRIM_H) * 60)))
    front.resize((160, round(160 * TRIM_H / TRIM_W)), Image.LANCZOS).save(
        preview.with_name(preview.stem.replace("_preview", "_thumb160") + ".png"))
    front.save(preview.with_name(preview.stem.replace("_preview", "_front") + ".png"))
    print(f"{out}\n  okładka {full_w:.4f} × {full_h:.2f} in, grzbiet {spine:.4f} in")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=104)
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--skip-render", action="store_true")
    a = ap.parse_args()
    out_dir = BOOK / "output"
    art = out_dir / "art"
    art.mkdir(parents=True, exist_ok=True)
    build(a.pages, a.seed, out_dir / "coin-hunt-log-book_8.5x11_cover.pdf", art,
          out_dir / "coin-hunt-log-book_8.5x11_cover_preview.png", a.skip_render)


if __name__ == "__main__":
    main()
