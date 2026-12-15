#!/usr/bin/env python3
"""Wnętrze „Cozy Dot by Letter” – KDP paperback 8,5 × 11", czarno-białe, ze spadem (0,125").

  python books/dot-by-letter/make_interior.py      # output/dot-by-letter_8.5x11_interior.pdf

Układ (jak u lidera niszy): tytuł, prawa autorskie, jak kolorować, główny klucz kolorów (stałe litery
A–V dla całej książki), test markerów, potem 50 rozkładówek – lewa: klucz do obrazka, prawa: obrazek na
całą stronę (kropki tylko na obiekcie, tło czarne); przebicie markera trafia w klucz, nie w obrazek.
Na końcu podziękowanie. Obrazki: art/src/*.png (kolejność przemieszana stałym ziarnem, żeby tematy się przeplatały).
"""
import argparse
import random
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import Color, black, white
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from make_dots import (BLEED, IN, LETTERS, PAGE_H, PAGE_W, TRIM_H, TRIM_W, assign, dot_grid,
                       draw_key_page, draw_pdf_page)

HERE = Path(__file__).resolve().parent
TITLE = "Cozy Dot by Letter"
SUBTITLE = "Coloring Book for Adults"
TAGLINE = "50 Hidden Pictures on Black Backgrounds"
GRAY = Color(0.62, 0.62, 0.62)
CX = PAGE_W / 2 * IN


def wrap(text, size, width_in, font="Atk"):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if stringWidth(t, font, size) > width_in * IN and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


def bg(c):
    c.setFillColor(black)
    c.rect(0, 0, PAGE_W * IN, PAGE_H * IN, stroke=0, fill=1)


def centered(c, y_in, text, font="Atk", size=12, col=white):
    c.setFillColor(col)
    c.setFont(font, size)
    c.drawCentredString(CX, (BLEED + y_in) * IN, text)


def dot_row(c, y_in, n=9, r=0.16):
    """Ozdobny rząd kropek z literami – „logo” wnętrza (druk czarno-biały)."""
    x0 = CX - (n - 1) * r * 2.4 / 2 * IN
    for k in range(n):
        x = x0 + k * r * 2.4 * IN
        c.setFillColor(white)
        c.circle(x, (BLEED + y_in) * IN, r * IN, stroke=0, fill=1)
        c.setFillColor(black)
        c.setFont("Atk", r * IN * 1.1)
        c.drawCentredString(x, (BLEED + y_in) * IN - r * IN * 0.4, "COZYDOTS!"[k % 9])


def title_page(c, author):
    bg(c)
    dot_row(c, 7.9)
    centered(c, 6.6, TITLE, size=40)
    centered(c, 5.95, SUBTITLE, size=22)
    centered(c, 5.2, TAGLINE, size=14, col=GRAY)
    centered(c, 1.4, author, size=14)


def copyright_page(c, author, year):
    bg(c)
    lines = [f"{TITLE} – {SUBTITLE}", f"Copyright © {year} {author}. All rights reserved.", "",
             "No part of this book may be reproduced or distributed in any form without",
             "the prior written permission of the author, except for personal use",
             "(you may photocopy pages to color them again).", "",
             "Illustrations were created with the help of AI image tools and then",
             "redrawn as dot puzzles by the author."]
    for k, t in enumerate(lines):
        centered(c, 3.2 - k * 0.24, t, size=10, col=GRAY if k > 1 else white)


def how_to_page(c):
    bg(c)
    centered(c, 9.7, "How to Color", size=28)
    steps = [
        ("1", "Every dot has a letter. Each letter is always the same color in the whole book – see the "
              "Color Key on the next page."),
        ("2", "The key for each picture is on the left page, the picture on the right page."),
        ("3", "Color each dot with the color of its letter. Work one color at a time – it is faster."),
        ("4", "The background stays black – no need to color it. Watch the picture glow!"),
    ]
    tips = ["Fine-tip markers, gel pens or colored pencils work best.",
            "Test your markers on the Color Test Page before you start.",
            "Each picture has its own sheet. If your markers bleed through,",
            "only the key page behind it gets marked – never the next picture.",
            "Use colors from the key or pick your own – there are no wrong colors!"]
    y = 8.6
    for num, text in steps:
        c.setFillColor(white)
        c.circle((BLEED + 1.1) * IN, (BLEED + y) * IN + 4, 0.2 * IN, stroke=0, fill=1)
        c.setFillColor(black)
        c.setFont("Atk", 14)
        c.drawCentredString((BLEED + 1.1) * IN, (BLEED + y) * IN - 1, num)
        c.setFillColor(white)
        c.setFont("Atk", 13)
        lines = wrap(text, 13, 6.2)          # 1,5" od lewej + 6,2" = 7,7" < 8,5 − 0,375
        for k, line in enumerate(lines):
            c.drawString((BLEED + 1.5) * IN, (BLEED + y - k * 0.24) * IN, line)
        y -= 0.5 + 0.24 * len(lines)
    centered(c, y - 0.3, "Tips", size=18)
    for k, t in enumerate(tips):
        centered(c, y - 0.8 - k * 0.32, t, size=12, col=GRAY)
    dot_row(c, 1.2)


def letter_dot(c, x_in, y_in, letter, r=0.17):
    c.setFillColor(white)
    c.circle((BLEED + x_in) * IN, (BLEED + y_in) * IN, r * IN, stroke=0, fill=1)
    c.setFillColor(black)
    c.setFont("Atk", r * IN * 0.95)
    c.drawCentredString((BLEED + x_in) * IN, (BLEED + y_in) * IN - r * IN * 0.33, letter)


def master_key_page(c):
    """Główny klucz: stała litera każdego koloru + linia na numer własnego markera."""
    bg(c)
    centered(c, 10.0, "Color Key", size=26)
    centered(c, 9.6, "The same letters are used in every picture. Write your marker next to each color.",
             size=11, col=GRAY)
    for k, (name, letter) in enumerate(LETTERS.items()):
        x, y = 1.0 + (k % 2) * 3.6, 8.9 - (k // 2) * 0.72
        letter_dot(c, x, y, letter, 0.22)
        c.setFillColor(white)
        c.setFont("Atk", 14)
        c.drawString((BLEED + x + 0.38) * IN, (BLEED + y - 0.07) * IN, name)
        c.setStrokeColor(GRAY)
        c.line((BLEED + x + 1.9) * IN, (BLEED + y - 0.12) * IN, (BLEED + x + 3.0) * IN, (BLEED + y - 0.12) * IN)


def color_test_page(c):
    """Test markerów: każdy kolor z klucza i 8 pustych kropek do próby."""
    bg(c)
    centered(c, 10.2, "Color Test Page", size=24)
    centered(c, 9.85, "Try each marker here before you start.", size=11, col=GRAY)
    col_w, row_h = 3.9, 0.78
    for k, (name, letter) in enumerate(LETTERS.items()):
        x = BLEED + 0.45 + (k % 2) * col_w
        y = BLEED + 9.25 - (k // 2) * row_h
        c.setFillColor(white)
        c.setFont("Atk", 11)
        c.drawString(x * IN, y * IN, f"{letter}  {name}")
        for d in range(8):
            c.circle((x + 0.12 + d * 0.42) * IN, (y - 0.3) * IN, 0.15 * IN, stroke=0, fill=1)


def thanks_page(c):
    bg(c)
    dot_row(c, 7.2)
    centered(c, 6.0, "Thank you for coloring with us!", size=24)
    for k, t in enumerate(["If you enjoyed these hidden pictures, a short review on Amazon",
                           "helps other colorists find this book – and means a lot to us."]):
        centered(c, 5.3 - k * 0.3, t, size=13, col=GRAY)


def build(out: Path, author: str, year: int, images: list[Path]):
    c = canvas.Canvas(str(out), pagesize=(PAGE_W * IN, PAGE_H * IN))
    c.setTitle(f"{TITLE} – {SUBTITLE}")
    c.setAuthor(author)
    # 5 stron wstępu, żeby klucz wypadał na lewej (parzystej), a obrazek na prawej (nieparzystej) stronie
    for page in (lambda: title_page(c, author), lambda: copyright_page(c, author, year),
                 lambda: how_to_page(c), lambda: master_key_page(c), lambda: color_test_page(c)):
        page()
        c.showPage()
    for n, f in enumerate(images, 1):
        dots, s, pos = dot_grid(Image.open(f))
        names, letters = assign(dots, pos)
        draw_key_page(c, letters, n)
        c.showPage()
        draw_pdf_page(c, dots, names, letters, s, n)
        c.showPage()
    thanks_page(c)
    c.showPage()
    c.save()
    pages = 5 + 2 * len(images) + 1
    print(f"{out}: {pages} stron, {len(images)} obrazków")
    return pages


def main():
    global TITLE, SUBTITLE   # tytuł tomu trafia do stron tytułowej i praw autorskich
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--author", default="Robert Tomecki")
    ap.add_argument("--year", type=int, default=2026)
    ap.add_argument("--out", default=str(HERE / "output" / "dot-by-letter_8.5x11_interior.pdf"))
    ap.add_argument("--art", default=str(HERE / "art" / "src"), help="katalog obrazków (inny tom serii)")
    ap.add_argument("--title", default=TITLE)
    ap.add_argument("--subtitle", default=SUBTITLE)
    a = ap.parse_args()
    TITLE, SUBTITLE = a.title, a.subtitle
    images = sorted(Path(a.art).glob("*.png"))
    random.Random(7).shuffle(images)   # tematy (zwierzęta, jedzenie, zima…) przeplatają się
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    build(Path(a.out), a.author, a.year, images)


if __name__ == "__main__":
    main()
