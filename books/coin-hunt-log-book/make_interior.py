#!/usr/bin/env python3
"""Wnętrze „Coin Collecting Treasure Hunt for Kids” (KDP paperback, 8,5 × 11", bez spadu, czarno-białe).

Użycie:  python make_interior.py

Część poradnikowa (budowa monety, znaki mennic, stan zachowania, zasady, gdzie szukać, co jest cenne),
50 wyzwań z punktami i rangami, listy kontrolne serii ćwierćdolarówek i centów, dziennik znalezisk,
strony „Star Find” z kołami do odcisku monety, wymiany, lista marzeń, dyplom. Fakty: coin_data.py.

Marginesy: grzbiet 0,625", reszta 0,5". Fonty osadzone (Fraunces + Atkinson Hyperlegible Next, OFL).
"""
import math
from pathlib import Path

from reportlab.lib.colors import Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

import coin_data as D

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for name, f in [("Serif", "series/golden-stitch/fonts/Fraunces-SemiBold"),
                ("Serif-Black", "series/golden-stitch/fonts/Fraunces-ExtraBold"),
                ("Serif-It", "series/golden-stitch/fonts/Fraunces-Italic"),
                ("Sans", "tools/fonts/AtkinsonHyperlegibleNext-Regular"),
                ("Sans-Bold", "tools/fonts/AtkinsonHyperlegibleNext-Bold"),
                ("Sans-Black", "tools/fonts/AtkinsonHyperlegibleNext-ExtraBold")]:
    pdfmetrics.registerFont(TTFont(name, str(ROOT / f"{f}.ttf")))

INCH = 72.0
W, H = 8.5 * INCH, 11 * INCH
GUTTER, OUTER, TOP, BOTTOM = 0.625 * INCH, 0.5 * INCH, 0.5 * INCH, 0.5 * INCH
INK = Color(0.10, 0.12, 0.16)
SOFT = Color(0.40, 0.42, 0.46)
LINE = Color(0.62, 0.63, 0.66)
FILL = Color(0.92, 0.92, 0.93)
TITLE = "Coin Collecting Treasure Hunt for Kids"
OUT = HERE / "output" / "coin-hunt-log-book_8.5x11_interior.pdf"

LOG_PAGES = 34
STAR_PAGES = 20


def sw(t, f, s):
    return pdfmetrics.stringWidth(t, f, s)


def wrap(text, font, size, width):
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split():
            t = (line + " " + word).strip()
            if sw(t, font, size) <= width:
                line = t
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


class Book:
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.c = canvas.Canvas(str(path), pagesize=(W, H), initialFontName="Sans")
        self.c.setTitle(TITLE)
        self.c.setAuthor("Robert Tomecki")
        self.page = 1

    def box(self):
        if self.page % 2:
            return GUTTER, BOTTOM, W - OUTER, H - TOP
        return OUTER, BOTTOM, W - GUTTER, H - TOP

    def next(self):
        self.c.showPage()
        self.page += 1

    def header(self, title, kicker=None, size=26):
        x0, _, x1, y1 = self.box()
        c = self.c
        y = y1
        if kicker:
            c.setFont("Sans-Bold", 9)
            c.setFillColor(SOFT)
            c.drawString(x0, y - 9, kicker.upper())
            y -= 15
        c.setFillColor(INK)
        c.setFont("Serif-Black", size)
        c.drawString(x0, y - size * 0.82, title)
        y -= size * 0.82 + 10
        reeded(c, x0, x1, y)
        return y - 20

    def folio(self):
        x0, y0, x1, _ = self.box()
        c = self.c
        c.setFont("Sans", 8)
        c.setFillColor(SOFT)
        (c.drawRightString(x1, y0 + 4, str(self.page)) if self.page % 2 else c.drawString(x0, y0 + 4, str(self.page)))

    def para(self, x, y, text, width, size=11, font="Sans", lead=1.4, col=INK):
        c = self.c
        c.setFont(font, size)
        c.setFillColor(col)
        for ln in wrap(text, font, size, width):
            c.drawString(x, y, ln)
            y -= size * lead
        return y


# --- elementy graficzne -------------------------------------------------------------
def reeded(c, x0, x1, y):
    """Linia jak rant monety: cienka kreska z gęstymi ząbkami."""
    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(x0, y, x1, y)
    c.setLineWidth(0.5)
    x = x0
    while x <= x1:
        c.line(x, y - 2.2, x, y + 2.2)
        x += 3.2


def coin(c, cx, cy, r, label=None, detail=1.0, rays=True, font="Serif-Black"):
    """Prosta moneta: rant z ząbkami, obwódka, gwiazdki; `detail` 0–1 = jak bardzo starta."""
    c.setStrokeColor(INK)
    c.setFillColor(white)
    c.setLineWidth(1.2)
    c.circle(cx, cy, r, stroke=1, fill=1)
    if rays:
        c.setLineWidth(0.4)
        n = max(40, int(r * 1.6))
        for i in range(n):
            a = 2 * math.pi * i / n
            c.line(cx + math.cos(a) * r * 0.93, cy + math.sin(a) * r * 0.93,
                   cx + math.cos(a) * r, cy + math.sin(a) * r)
    g = 1 - 0.55 * detail
    c.setStrokeColor(Color(g, g, g + 0.02))
    c.setLineWidth(0.8)
    c.circle(cx, cy, r * 0.84, stroke=1, fill=0)
    if detail > 0.25:
        c.setFillColor(Color(g, g, g + 0.02))
        for i in range(13):
            a = math.pi * (0.15 + 0.7 * i / 12)
            c.circle(cx + math.cos(a) * r * 0.74, cy + math.sin(a) * r * 0.74, max(0.6, r * 0.022), stroke=0, fill=1)
    if label:
        c.setFillColor(Color(g * 0.6, g * 0.6, g * 0.6))
        size = r * 0.42
        c.setFont(font, size)
        c.drawCentredString(cx, cy - size * 0.33, label)


def checkbox(c, x, y, s=8.0):
    c.setStrokeColor(SOFT)
    c.setLineWidth(0.8)
    c.rect(x, y, s, s, stroke=1, fill=0)


def stars(c, x, y, n, r=4.2, total=3):
    for i in range(total):
        cx = x + i * (r * 2.4)
        pts = []
        for k in range(10):
            rr = r if k % 2 == 0 else r * 0.42
            a = math.pi / 2 + k * math.pi / 5
            pts.append((cx + rr * math.cos(a), y + rr * math.sin(a)))
        p = c.beginPath()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        p.close()
        c.setStrokeColor(INK)
        c.setLineWidth(0.6)
        c.setFillColor(INK if i < n else white)
        c.drawPath(p, stroke=1, fill=1)


def field(c, x, y, label, x_end, size=9.5):
    c.setFillColor(INK)
    c.setFont("Sans-Bold", size)
    c.drawString(x, y, label)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(x + sw(label, "Sans-Bold", size) + 5, y - 2, x_end, y - 2)


def boxed(c, x, y, w, h, title=None, fill=True):
    c.setStrokeColor(INK)
    c.setLineWidth(0.9)
    c.setFillColor(FILL if fill else white)
    c.roundRect(x, y, w, h, 8, stroke=1, fill=1)
    if title:
        c.setFillColor(INK)
        c.setFont("Sans-Black", 10)
        c.drawString(x + 12, y + h - 18, title.upper())


# --- strony ---------------------------------------------------------------------------
def title_page(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    mid = (x0 + x1) / 2
    for i, (dx, dy, r, lab) in enumerate([(-95, 70, 52, "1¢"), (0, 95, 70, "25¢"), (98, 62, 48, "10¢"),
                                          (-40, -10, 40, "5¢"), (55, -20, 44, "50¢")]):
        coin(c, mid + dx, y1 - 190 + dy, r, lab)
    c.setFillColor(INK)
    c.setFont("Serif-Black", 40)
    c.drawCentredString(mid, y1 - 330, "Coin Collecting")
    c.drawCentredString(mid, y1 - 375, "Treasure Hunt")
    c.setFont("Serif-It", 24)
    c.drawCentredString(mid, y1 - 412, "for Kids")
    reeded(c, mid - 150, mid + 150, y1 - 440)
    c.setFont("Sans", 12.5)
    c.setFillColor(SOFT)
    for i, t in enumerate(["50 pocket-change challenges  •  quarter and penny checklists",
                           "mint marks, coin condition and care  •  a log for every find"]):
        c.drawCentredString(mid, y1 - 470 - i * 18, t)
    # właściciel
    by = y0 + 30
    boxed(c, mid - 200, by, 400, 120, "This treasure hunt log belongs to")
    field(c, mid - 185, by + 70, "Name", mid + 185, 11)
    field(c, mid - 185, by + 40, "Age", mid - 20, 11)
    field(c, mid, by + 40, "Started on", mid + 185, 11)
    field(c, mid - 185, by + 12, "My first coin goal", mid + 185, 11)


def how_to_use(b):
    x0, y0, x1, y1 = b.box()
    y = b.header("How to Use This Book", "Start here")
    wd = x1 - x0
    steps = [
        ("Learn the basics", "Pages 3 to 9 show you how to read a coin, where to find the mint mark, how to tell "
         "how worn a coin is and how to take care of your finds."),
        ("Take on the challenges", "There are 50 Coin Hunt Challenges. Each one gives 1, 2 or 3 stars. When you "
         "complete one, write the date and the coin, then add the stars to your scoreboard."),
        ("Check off the collections", "Use the checklists for state quarters, national park quarters, American Women "
         "quarters, the 2026 coins and more. Each box is waiting for a coin."),
        ("Log every find", "Write down every interesting coin in the Coin Finds Log. Real collectors always keep "
         "records. Your log will become your own collection catalog."),
        ("Celebrate star finds", "When you find something special, give it a Star Find page. Make a rubbing of the "
         "coin: put paper over it and gently rub with the side of a pencil."),
    ]
    for i, (t, txt) in enumerate(steps, 1):
        coin(b.c, x0 + 22, y - 12, 20, str(i), rays=False)
        b.c.setFont("Sans-Black", 13)
        b.c.setFillColor(INK)
        b.c.drawString(x0 + 56, y - 6, t)
        yy = b.para(x0 + 56, y - 24, txt, wd - 56, 11)
        y = min(yy, y - 50) - 18
    # rangi
    h = 130
    boxed(b.c, x0, y0 + 20, wd, h, "Your coin hunter rank")
    b.para(x0 + 14, y0 + 20 + h - 38, "Add up the stars from the challenges you completed. Your rank grows as you hunt!",
           wd - 28, 10.5)
    cw = (wd - 28) / 4
    for i, (pts, name) in enumerate(D.RANKS):
        cx = x0 + 14 + cw * i + cw / 2
        coin(b.c, cx, y0 + 62, 20, str(i + 1), rays=False)
        b.c.setFont("Sans-Bold", 9.5)
        b.c.setFillColor(INK)
        b.c.drawCentredString(cx, y0 + 30, name)
        b.c.setFont("Sans", 8.5)
        b.c.setFillColor(SOFT)
        b.c.drawCentredString(cx, y0 + 88, f"{pts}+ stars")


def parts_of_coin(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("Parts of a Coin", "Coin basics")
    y = b.para(x0, y, "Every coin has two sides and an edge. Collectors use special words for each part. "
               "Learn them and you will talk like a real numismatist (say it: new-MIZ-ma-tist), "
               "which means a person who studies and collects coins.", x1 - x0, 11.5)
    cx, cy, r = (x0 + x1) / 2, y - 190, 120
    coin(c, cx, cy, r, None)
    c.setFillColor(SOFT)
    c.setFont("Serif-Black", 26)
    c.drawCentredString(cx, cy + 14, "LIBERTY")
    c.setFont("Sans-Black", 22)
    c.drawString(cx + 34, cy - 58, "2026")
    c.setFont("Sans-Black", 14)
    c.drawString(cx + 40, cy - 80, "D")
    c.setFont("Sans", 10)
    c.drawCentredString(cx - 40, cy - 40, "IN GOD WE TRUST")
    labels = [("RIM", "the raised border", cx - r * 0.97, cy + r * 0.25, x0 + 10, cy + 115),
              ("FIELD", "the flat, empty part", cx - r * 0.5, cy + r * 0.45, x0 + 10, cy + 55),
              ("LEGEND", "the words on the coin", cx - 15, cy + 22, x0 + 10, cy - 5),
              ("MOTTO", "a saying, like In God We Trust", cx - 70, cy - 38, x0 + 10, cy - 65),
              ("DATE", "the year it was made", cx + 60, cy - 50, x1 - 150, cy - 130),
              ("MINT MARK", "letter for the factory", cx + 46, cy - 76, x1 - 150, cy - 175),
              ("EDGE", "the outside rim you can roll on", cx + r * 0.98, cy + r * 0.2, x1 - 150, cy + 100)]
    for name, desc, px, py, lx, ly in labels:
        c.setStrokeColor(INK)
        c.setLineWidth(0.7)
        tx = lx + 140 if lx < cx else lx - 6
        c.line(px, py, tx, ly + 4)
        c.setFillColor(INK)
        c.circle(px, py, 2, stroke=0, fill=1)
        c.setFont("Sans-Black", 10.5)
        c.drawString(lx, ly + 6, name)
        c.setFont("Sans", 9)
        c.setFillColor(SOFT)
        c.drawString(lx, ly - 6, desc)
    y = cy - r - 60
    hw = (x1 - x0 - 16) / 2
    for i, (t, txt) in enumerate([("OBVERSE = HEADS", "The front side. On most U.S. coins it shows a person's portrait, "
                                   "the date and the word LIBERTY."),
                                  ("REVERSE = TAILS", "The back side. It often shows a building, an animal, a place "
                                   "or a symbol, plus the coin's value.")]):
        bx = x0 + i * (hw + 16)
        boxed(c, bx, y - 100, hw, 100, t)
        b.para(bx + 12, y - 40, txt, hw - 24, 10.5)
    y -= 130
    b.para(x0, y, "Fun fact: the tiny letters you sometimes see near a portrait are the designer's initials. "
           "Grab a magnifying glass and see if you can find some!", x1 - x0, 10.5, "Serif-It")


def mint_marks(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("Where Was My Coin Made?", "Mint marks")
    y = b.para(x0, y, "U.S. coins are made in factories called mints. A small letter on the coin, the mint mark, "
               "tells you which mint made it. On most modern coins you will find it on the heads side, "
               "close to the date or near the portrait.", x1 - x0, 11.5)
    y -= 14
    mints = [("P", "Philadelphia, Pennsylvania", "The oldest U.S. mint, making coins since 1793. Pennies from "
              "Philadelphia have NO letter, except in 2017."),
             ("D", "Denver, Colorado", "Makes billions of coins for everyday use, just like Philadelphia."),
             ("S", "San Francisco, California", "Today it mostly makes special proof coins for collectors. "
              "An S coin in your change is a lucky find."),
             ("W", "West Point, New York", "Makes coins for collectors. In 2019 and 2020 it made W quarters "
              "that went into circulation. They are rare and fun to find!")]
    for m, city, txt in mints:
        coin(c, x0 + 34, y - 30, 30, m, rays=True, font="Sans-Black")
        c.setFont("Sans-Black", 14)
        c.setFillColor(INK)
        c.drawString(x0 + 80, y - 14, city)
        b.para(x0 + 80, y - 32, txt, x1 - x0 - 80, 10.5)
        y -= 84
    y -= 6
    boxed(c, x0, y - 150, x1 - x0, 150, "Practice: find the mint mark")
    b.para(x0 + 14, y - 40, "Take four coins from a pocket or a jar. Write the date and the mint mark of each. "
           "No letter? Write \"none\". That usually means Philadelphia.", x1 - x0 - 28, 10.5)
    cw = (x1 - x0 - 28) / 4
    for i in range(4):
        bx = x0 + 14 + i * cw
        coin(c, bx + 26, y - 110, 22, None, detail=0.4, rays=True)
        field(c, bx + 54, y - 96, "Date", bx + cw - 8, 9)
        field(c, bx + 54, y - 122, "Mark", bx + cw - 8, 9)


def meet_coins(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("Meet Your Coins", "U.S. coins")
    y = b.para(x0, y, "These are the coins you can find in change. Real size from smallest to biggest: "
               "dime, penny, nickel, quarter, dollar, half dollar.", x1 - x0, 11.5) - 6
    sizes = [("Dime", 17.91), ("Penny", 19.05), ("Nickel", 21.21), ("Quarter", 24.26), ("Dollar", 26.49),
             ("Half", 30.61)]
    mm = INCH / 25.4
    total = sum(s * mm for _, s in sizes) + 5 * 12
    x = (x0 + x1 - total) / 2
    cy = y - 50
    for name, s in sizes:
        r = s * mm / 2
        coin(c, x + r, cy, r, None, rays=True)
        c.setFont("Sans-Bold", 9)
        c.setFillColor(INK)
        c.drawCentredString(x + r, cy - 52, name)
        x += 2 * r + 12
    c.setFont("Sans", 8)
    c.setFillColor(SOFT)
    c.drawCentredString((x0 + x1) / 2, cy - 66, "Circles shown at real size. Place a coin on top to check!")
    y = cy - 92
    cols = [x0, x0 + 170, x0 + 360]
    c.setFont("Sans-Black", 10)
    c.setFillColor(INK)
    for xx, t in zip(cols, ["COIN", "USUALLY ON HEADS", "SIZE"]):
        c.drawString(xx, y, t)
    y -= 8
    reeded(c, x0, x1, y)
    y -= 20
    for name, who, mmv in D.COINS:
        c.setFont("Sans-Bold", 11)
        c.setFillColor(INK)
        c.drawString(cols[0], y, name)
        c.setFont("Sans", 11)
        c.drawString(cols[1], y, who)
        c.drawString(cols[2], y, f"{mmv} mm")
        c.setStrokeColor(FILL)
        c.setLineWidth(0.6)
        c.line(x0, y - 8, x1, y - 8)
        y -= 26
    y -= 8
    boxed(c, x0, y - 118, (x1 - x0 - 14) / 2, 118, "Goodbye, penny!")
    b.para(x0 + 12, y - 38, "The U.S. Mint made its last pennies for everyday use in November 2025, after more "
           "than 230 years. Pennies are still real money, so keep looking: every year they get harder to find.",
           (x1 - x0 - 14) / 2 - 24, 10)
    bx = x0 + (x1 - x0 + 14) / 2
    boxed(c, bx, y - 118, (x1 - x0 - 14) / 2, 118, "Happy 250th, America!")
    b.para(bx + 12, y - 38, "For one year only, coins made in 2026 carry two dates: 1776 ~ 2026. There are five "
           "different quarters, plus a new dime, nickel and half dollar. Try to find them all!",
           (x1 - x0 - 14) / 2 - 24, 10)


def condition(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("How Worn Is My Coin?", "Coin condition")
    y = b.para(x0, y, "Every time a coin goes from hand to hand it rubs a little. Collectors call this wear. "
               "The less wear, the better the condition. Professionals use a scale from 1 to 70, but this "
               "simple five-step scale works great for hunters.", x1 - x0, 11.5) - 10
    grades = [("WORN", "W", 0.1, "Very smooth. The date can still be read, but most details are gone."),
              ("FINE", "F", 0.35, "Main design is clear, but small details and edges are worn down."),
              ("VERY FINE", "VF", 0.6, "Most details are sharp. Wear only on the highest spots."),
              ("ABOUT UNCIRCULATED", "AU", 0.82, "Almost like new. A tiny bit of rubbing, some shine is left."),
              ("UNCIRCULATED", "UNC", 1.0, "No wear at all. Looks like it just left the mint.")]
    for name, ab, det, txt in grades:
        coin(c, x0 + 34, y - 28, 28, ab, detail=det, rays=det > 0.3, font="Sans-Black")
        c.setFont("Sans-Black", 12.5)
        c.setFillColor(INK)
        c.drawString(x0 + 78, y - 16, name)
        b.para(x0 + 78, y - 33, txt, x1 - x0 - 78, 10.5)
        y -= 72
    y -= 4
    boxed(c, x0, y0 + 20, x1 - x0, y - y0 - 30, "Detective tips")
    b.para(x0 + 14, y - 40, "Look at the highest points first: hair, cheek and collar on the heads side. Those spots "
           "wear out first.\nTilt the coin under a lamp. Shiny \"mint luster\" moves like a wheel of light on "
           "coins that were never spent.\nCompare two coins of the same kind side by side. The difference is "
           "easier to see.", x1 - x0 - 28, 10.5)


def care(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("Golden Rules of Coin Care", "Be a careful collector")
    rules = [("Never clean a coin", "Cleaning scratches the surface and can take away most of its value to "
              "collectors. Old coins should look old!"),
             ("Hold coins by the edge", "Your fingers leave oils that can stain a coin. Hold it by the rim, "
              "between your thumb and finger."),
             ("Work over something soft", "Put a towel or a soft cloth on the table. A dropped coin will not get "
              "dinged."),
             ("Give each coin a home", "Use coin flips, folders or small bags. Write the date and the place you "
              "found it on the holder."),
             ("Keep them dry", "Store your collection in a dry place, away from sunlight and the bathroom."),
             ("Ask before you keep", "Coins in the family jar belong to someone. Ask a grown-up first, and offer "
              "to swap your find for another coin of the same value."),
             ("Stay safe", "Never put coins in your mouth, and keep them away from little brothers and sisters.")]
    for i, (t, txt) in enumerate(rules, 1):
        coin(c, x0 + 20, y - 12, 18, str(i), rays=False, font="Sans-Black")
        c.setFont("Sans-Black", 12.5)
        c.setFillColor(INK)
        c.drawString(x0 + 50, y - 7, t)
        yy = b.para(x0 + 50, y - 24, txt, x1 - x0 - 50, 10.5)
        y = min(yy, y - 46) - 14
    boxed(c, x0, y0 + 20, x1 - x0, y - y0 - 34, "My collector's promise")
    b.para(x0 + 14, y - 58, "I promise to handle my coins with care, to keep good records and to have fun hunting!",
           x1 - x0 - 28, 11, "Serif-It")
    field(c, x0 + 14, y0 + 40, "Signed", x1 - 14, 11)


def where_to_hunt(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("Where to Hunt for Coins", "Treasure maps")
    places = [("Pocket change", "Check the change from every purchase. Ask your family to save their coins for you."),
              ("The family coin jar", "Old jars and piggy banks hide coins from years ago. Ask permission, then sort!"),
              ("Coin roll hunting", "With a grown-up, ask a bank for a roll of pennies, nickels, dimes or quarters. "
               "Search every coin, keep the good ones (swap them with your own money) and return the rest."),
              ("Travel", "Coins move around the country. A trip is a great time to look for new state quarters."),
              ("Friends and relatives", "Grandparents often have old coins and great stories. Ask them!"),
              ("Trading", "Swap your extra coins with other young collectors. Log every trade.")]
    for t, txt in places:
        c.setFont("Sans-Black", 12.5)
        c.setFillColor(INK)
        c.drawString(x0 + 26, y - 7, t)
        coin(c, x0 + 8, y - 3, 7, None, rays=False)
        yy = b.para(x0 + 26, y - 24, txt, x1 - x0 - 26, 10.5)
        y = min(yy, y - 44) - 12
    y -= 6
    boxed(c, x0, y0 + 20, x1 - x0, y - y0 - 20, "Coin hunter's toolkit")
    tools = ["Magnifying glass (5x or 10x)", "Soft cloth or towel", "Coin flips or a coin folder", "Pencil for rubbings",
             "This log book", "A small box or bag for finds", "A lamp or flashlight", "A grown-up helper!"]
    cw = (x1 - x0 - 28) / 2
    ty = y - 48
    for i, t in enumerate(tools):
        tx = x0 + 14 + (i % 2) * cw
        checkbox(c, tx, ty - (i // 2) * 26)
        c.setFont("Sans", 11)
        c.setFillColor(INK)
        c.drawString(tx + 16, ty - (i // 2) * 26, t)


def spotter_guide(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("Treasure Spotter's Guide", "What to look for")
    y = b.para(x0, y, "Most coins in your change are common, and that is fine: every one counts in your "
               "collection. But keep your eyes open for these special finds!", x1 - x0, 11.5) - 8
    finds = [("Silver coins", "Dimes, quarters and half dollars dated 1964 or earlier are 90% silver. Look at the "
              "edge: silver coins have no copper-colored stripe."),
             ("Wheat pennies", "Pennies from 1909 to 1958 have two wheat stalks on the back."),
             ("Steel penny", "In 1943, during World War II, pennies were made of steel. They look gray and stick "
              "to a magnet."),
             ("War nickels", "Nickels from 1942 to 1945 have a big mint mark above the building on the back. "
              "They contain silver."),
             ("Bicentennial coins", "Quarters, half dollars and dollars dated 1776-1976 celebrate America's 200th "
              "birthday."),
             ("W quarters", "In 2019 and 2020, quarters with a W mint mark went into circulation."),
             ("Error coins", "Mistakes from the mint: doubled letters, an off-center design or a missing piece. "
              "Most are tiny, so use a magnifier. Real errors are rare, so ask an expert before you get excited!")]
    for t, txt in finds:
        c.setFont("Sans-Black", 12)
        c.setFillColor(INK)
        c.drawString(x0 + 26, y - 7, t)
        stars(c, x0 + 6, y - 3, 1, r=5, total=1)
        yy = b.para(x0 + 26, y - 23, txt, x1 - x0 - 26, 10.5)
        y = min(yy, y - 42) - 12
    b.para(x0, y - 4, "Remember: a coin's value depends on its date, mint mark and condition. If you think you found "
           "something rare, ask a grown-up to help you check a coin price guide or visit a coin shop.",
           x1 - x0, 10, "Serif-It", col=SOFT)


def challenges_intro(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("The 50 Coin Hunt Challenges", "Let the hunt begin")
    y = b.para(x0, y, "Each challenge is worth 1, 2 or 3 stars. Easy challenges can be done with a handful of "
               "change. Three-star challenges may take months, so do not give up! When you finish one, "
               "check the box, write the date and describe the coin you found. Then color in its stars on "
               "the scoreboard below.", x1 - x0, 11.5) - 12
    c.setFont("Sans-Black", 11)
    c.setFillColor(INK)
    c.drawString(x0, y, "SCOREBOARD")
    y -= 14
    cols, rows = 5, 10
    cw = (x1 - x0) / cols
    rh = 30
    for i, (t, _, n) in enumerate(D.CHALLENGES):
        col, row = i // rows, i % rows
        bx = x0 + col * cw
        by = y - row * rh
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.rect(bx + 2, by - rh + 4, cw - 4, rh - 4, stroke=1, fill=0)
        c.setFont("Sans-Bold", 9)
        c.setFillColor(INK)
        c.drawString(bx + 8, by - 14, f"#{i + 1}")
        stars(c, bx + 40, by - 11, 0, r=4.6, total=n)
    y -= rows * rh + 20
    boxed(c, x0, y0 + 20, x1 - x0, y - y0 - 26, "My stars")
    field(c, x0 + 14, y - 48, "Total stars", x0 + 220, 11)
    field(c, x0 + 240, y - 48, "My rank", x1 - 14, 11)
    rr = "    ".join(f"{p}+ {n}" for p, n in D.RANKS)
    c.setFont("Sans", 9.5)
    c.setFillColor(SOFT)
    c.drawString(x0 + 14, y - 74, rr + f"    (all 50 challenges = {sum(n for *_, n in D.CHALLENGES)} stars)")


def challenge_pages(b):
    per = 2
    for p in range(0, len(D.CHALLENGES), per):
        x0, y0, x1, y1 = b.box()
        c = b.c
        y = b.header(f"Challenges {p + 1}-{p + per}", "Coin hunt challenges", size=22)
        hh = (y - y0 - 30) / per
        for k in range(per):
            i = p + k
            t, hint, n = D.CHALLENGES[i]
            top = y - k * hh
            bot = top - hh + 14
            c.setStrokeColor(INK)
            c.setLineWidth(1)
            c.roundRect(x0, bot, x1 - x0, hh - 14, 10, stroke=1, fill=0)
            coin(c, x0 + 40, top - 42, 28, str(i + 1), rays=True, font="Sans-Black")
            c.setFont("Serif-Black", 19)
            c.setFillColor(INK)
            c.drawString(x0 + 82, top - 34, t)
            stars(c, x1 - 52, top - 28, n, r=6.5)
            b.para(x0 + 82, top - 54, hint, x1 - x0 - 100, 11.5)
            fy = top - 100
            checkbox(c, x0 + 82, fy - 1, 10)
            c.setFont("Sans-Bold", 10.5)
            c.drawString(x0 + 98, fy, "Done!")
            field(c, x0 + 150, fy, "Date", x0 + 300, 10.5)
            field(c, x0 + 314, fy, "Stars earned", x1 - 16, 10.5)
            field(c, x0 + 16, fy - 30, "Coin found (year, mint mark, type)", x1 - 16, 10.5)
            field(c, x0 + 16, fy - 58, "Where I found it", x1 - 16, 10.5)
            # odcisk monety + notatki
            r = min(52, (fy - 84 - bot - 14) / 2)
            cy = bot + 14 + r
            c.setDash(3, 3)
            c.setStrokeColor(SOFT)
            c.circle(x0 + 16 + r, cy, r, stroke=1, fill=0)
            c.setDash()
            c.setFont("Sans", 7.5)
            c.setFillColor(SOFT)
            c.drawCentredString(x0 + 16 + r, cy - 3, "rubbing")
            ny = fy - 86
            c.setFont("Sans-Bold", 10)
            c.setFillColor(INK)
            c.drawString(x0 + 40 + 2 * r, ny, "How I found it / notes")
            c.setStrokeColor(LINE)
            c.setLineWidth(0.6)
            ly = ny - 22
            while ly > bot + 12:
                c.line(x0 + 40 + 2 * r, ly, x1 - 16, ly)
                ly -= 22
        b.folio()
        b.next()


def checklist_rows(b, x0, x1, y, rows, label_w, marks=("P", "D"), rh=19.5):
    """Wiersz: [rok] nazwa ...... [P] [D]; zwraca y."""
    c = b.c
    for yr, name in rows:
        c.setFont("Sans", 8.5)
        c.setFillColor(SOFT)
        c.drawString(x0, y, str(yr))
        c.setFont("Sans-Bold", 10.5)
        c.setFillColor(INK)
        caron = name.find("Š")
        c.drawString(x0 + 34, y, name.replace("Š", "S"))
        if caron >= 0:
            sx = x0 + 34 + sw(name[:caron], "Sans-Bold", 10.5)
            cw_ = sw("S", "Sans-Bold", 10.5)
            c.setStrokeColor(INK)
            c.setLineWidth(0.9)
            c.lines([(sx + cw_ * 0.25, y + 10.2, sx + cw_ * 0.5, y + 8.4), (sx + cw_ * 0.5, y + 8.4, sx + cw_ * 0.75, y + 10.2)])
        for j, m in enumerate(marks):
            mw = max(30, sw(max(marks, key=len), "Sans", 7.5) + 18)
            bx = x1 - (len(marks) - j) * mw + 4
            checkbox(c, bx, y - 1, 9)
            c.setFont("Sans", 7.5)
            c.setFillColor(SOFT)
            c.drawString(bx + 12, y, m)
        c.setStrokeColor(FILL)
        c.setLineWidth(0.5)
        c.line(x0, y - 6, x1, y - 6)
        y -= rh
    return y


def two_col_checklist(b, title, kicker, intro, rows, marks=("P", "D")):
    x0, y0, x1, y1 = b.box()
    y = b.header(title, kicker, size=22)
    y = b.para(x0, y, intro, x1 - x0, 10.5) - 8
    half = (len(rows) + 1) // 2
    cw = (x1 - x0 - 24) / 2
    rh = min(40, (y - y0 - 30) / half)
    checklist_rows(b, x0, x0 + cw, y, rows[:half], cw, marks, rh)
    checklist_rows(b, x0 + cw + 24, x1, y, rows[half:], cw, marks, rh)
    b.folio()
    b.next()


def checklists(b):
    sq = [(yr, s) for yr, states in D.STATE_QUARTERS for s in states]
    two_col_checklist(b, "50 State Quarters (1999-2008)", "Checklist",
                      "Five states a year, in the order they joined the Union. Check P or D for each coin you "
                      "find. Can you find both?", sq[:26])
    two_col_checklist(b, "50 State Quarters, continued", "Checklist",
                      "Keep going! Then add the six 2009 quarters for D.C. and the U.S. territories.",
                      sq[26:] + [(2009, n) for n in D.DC_TERRITORIES])
    atb = [(yr, f"{place} ({st})") for yr, place, st in D.AMERICA_THE_BEAUTIFUL]
    two_col_checklist(b, "National Park Quarters, part 1", "America the Beautiful (2010-2021)",
                      "56 quarters show national parks and other special places, one for every state and territory "
                      "and D.C. The two letters show where each place is.", atb[:28])
    two_col_checklist(b, "National Park Quarters, part 2", "America the Beautiful (2010-2021)",
                      "In 2019 and 2020 some of these quarters were also made with a W mint mark. Mark a W find in "
                      "your Coin Finds Log!", atb[28:])
    aw = [(yr, n) for yr, names in D.AMERICAN_WOMEN for n in names]
    two_col_checklist(b, "American Women & 2026 Quarters", "Checklist",
                      "From 2022 to 2025, quarters honored 20 amazing American women. In 2026, five quarters "
                      "dated 1776 ~ 2026 celebrate America's 250th birthday.",
                      aw + [(2026, n) for n in D.SEMIQ_2026_QUARTERS])
    # monety specjalne
    x0, y0, x1, y1 = b.box()
    y = b.header("Special Coins Checklist", "Checklist", size=22)
    y = b.para(b.box()[0], y, "Special designs that appeared for just one or two years. Check a box when you find one.",
               x1 - x0, 10.5) - 8
    rows = [(yr, n) for n, yr in D.SPECIAL_COINS]
    checklist_rows(b, x0, x1, y, rows, x1 - x0, marks=("Found",), rh=38)
    b.folio()
    b.next()
    # centy rok po roku
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header("Penny Year Hunt", "Lincoln cents 1959-2025", size=22)
    y = b.para(x0, y, "Pennies are easy to find and they changed a lot. Try to find one from every year! Check "
               "\"no\" for a coin with no mint mark (Philadelphia) and \"D\" for Denver.", x1 - x0, 10.5) - 10
    years = list(range(1959, 2026))
    cols = 4
    per = math.ceil(len(years) / cols)
    cw = (x1 - x0) / cols
    for i, yr in enumerate(years):
        col, row = i // per, i % per
        bx, by = x0 + col * cw, y - row * 30
        c.setFont("Sans-Bold", 10.5)
        c.setFillColor(INK)
        c.drawString(bx, by, str(yr))
        checkbox(c, bx + 42, by - 1, 9)
        c.setFont("Sans", 7.5)
        c.setFillColor(SOFT)
        c.drawString(bx + 54, by, "no")
        checkbox(c, bx + 72, by - 1, 9)
        c.drawString(bx + 84, by, "D")
    yb = y - per * 30 - 6
    b.para(x0, yb, "Lincoln Memorial back: 1959-2008.  Four special backs: 2009.  Shield back: 2010-2025. "
           "Made of mostly copper until 1982, copper-plated zinc after.", x1 - x0, 9, "Serif-It", col=SOFT)
    b.folio()
    b.next()


def log_pages(b):
    cols = [("#", 26), ("Date found", 62), ("Coin", 96), ("Year", 44), ("Mint", 36),
            ("Condition", 62), ("Where I found it", 0)]
    n = 1
    for p in range(LOG_PAGES):
        x0, y0, x1, y1 = b.box()
        c = b.c
        y = b.header("Coin Finds Log", f"Page {p + 1} of {LOG_PAGES}", size=22)
        widths = [w for _, w in cols]
        widths[-1] = (x1 - x0) - sum(widths[:-1])
        c.setFillColor(FILL)
        c.rect(x0, y - 18, x1 - x0, 22, stroke=0, fill=1)
        xx = x0
        c.setFont("Sans-Bold", 8.5)
        c.setFillColor(INK)
        for (t, _), w in zip(cols, widths):
            c.drawString(xx + 4, y - 11, t.upper())
            xx += w
        rh = (y - 18 - y0 - 20) / 20
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        for r in range(21):
            ry = y - 18 - r * rh
            c.line(x0, ry, x1, ry)
        xx = x0
        for w in widths[:-1]:
            xx += w
            c.line(xx, y + 4, xx, y - 18 - 20 * rh)
        c.setFont("Sans", 7.5)
        c.setFillColor(SOFT)
        for r in range(20):
            c.drawString(x0 + 4, y - 18 - r * rh - rh / 2 - 3, str(n))
            n += 1
        c.setFont("Sans", 7.5)
        c.drawString(x0, y0 + 8, "Condition: W worn  •  F fine  •  VF very fine  •  AU about uncirculated  •  UNC uncirculated")
        b.folio()
        b.next()


def star_pages(b):
    for p in range(STAR_PAGES):
        x0, y0, x1, y1 = b.box()
        c = b.c
        y = b.header("Star Find", f"Star find no. {p + 1}", size=24)
        r = 66
        mid = (x0 + x1) / 2
        for i, lab in enumerate(["HEADS", "TAILS"]):
            cx = mid + (-1 if i == 0 else 1) * (r + 22)
            c.setDash(4, 3)
            c.setStrokeColor(SOFT)
            c.setLineWidth(1)
            c.circle(cx, y - r - 6, r, stroke=1, fill=0)
            c.setDash()
            c.setFont("Sans-Bold", 8)
            c.setFillColor(SOFT)
            c.drawCentredString(cx, y - 2 * r - 22, f"{lab}: rubbing or drawing")
        y -= 2 * r + 50
        fields = [("Coin", "Year"), ("Mint mark", "Condition"), ("Date found", "Where found")]
        hw = (x1 - x0 - 20) / 2
        for a, bb in fields:
            field(c, x0, y, a, x0 + hw, 11)
            field(c, x0 + hw + 20, y, bb, x1, 11)
            y -= 30
        field(c, x0, y, "Why it is special", x1, 11)
        y -= 30
        c.setFont("Sans-Bold", 11)
        c.setFillColor(INK)
        c.drawString(x0, y, "How rare is it?")
        stars(c, x0 + 110, y + 4, 0, r=7, total=5)
        y -= 34
        c.drawString(x0, y, "The story of my find")
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        y -= 24
        while y > y0 + 20:
            c.line(x0, y, x1, y)
            y -= 24
        b.folio()
        b.next()


def table_page(b, title, kicker, cols, rows=18, note=None):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header(title, kicker, size=22)
    if note:
        y = b.para(x0, y, note, x1 - x0, 10.5) - 6
    widths = [w for _, w in cols]
    widths[-1] = (x1 - x0) - sum(widths[:-1])
    c.setFillColor(FILL)
    c.rect(x0, y - 18, x1 - x0, 22, stroke=0, fill=1)
    xx = x0
    c.setFont("Sans-Bold", 8.5)
    c.setFillColor(INK)
    for (t, _), w in zip(cols, widths):
        c.drawString(xx + 4, y - 11, t.upper())
        xx += w
    rh = (y - 18 - y0 - 10) / rows
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    for r in range(rows + 1):
        c.line(x0, y - 18 - r * rh, x1, y - 18 - r * rh)
    xx = x0
    for w in widths[:-1]:
        xx += w
        c.line(xx, y + 4, xx, y - 18 - rows * rh)
    b.folio()
    b.next()


def lined_page(b, title, kicker):
    x0, y0, x1, y1 = b.box()
    c = b.c
    y = b.header(title, kicker, size=22) - 10
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    while y > y0 + 20:
        c.line(x0, y, x1, y)
        y -= 26
    b.folio()
    b.next()


def certificate(b):
    x0, y0, x1, y1 = b.box()
    c = b.c
    mid = (x0 + x1) / 2
    c.setStrokeColor(INK)
    c.setLineWidth(2)
    c.roundRect(x0 + 10, y0 + 60, x1 - x0 - 20, y1 - y0 - 120, 16, stroke=1, fill=0)
    c.setLineWidth(0.6)
    c.roundRect(x0 + 18, y0 + 68, x1 - x0 - 36, y1 - y0 - 136, 12, stroke=1, fill=0)
    coin(c, mid, y1 - 170, 62, None)
    stars(c, mid, y1 - 170, 1, r=26, total=1)
    c.setFillColor(INK)
    c.setFont("Sans-Bold", 12)
    c.drawCentredString(mid, y1 - 270, "CERTIFICATE OF ACHIEVEMENT")
    c.setFont("Serif-Black", 34)
    c.drawCentredString(mid, y1 - 320, "Master Coin Hunter")
    c.setFont("Sans", 12)
    c.drawCentredString(mid, y1 - 360, "This certifies that")
    c.setStrokeColor(LINE)
    c.line(mid - 160, y1 - 405, mid + 160, y1 - 405)
    c.setFillColor(INK)
    c.setFont("Sans", 12)
    for i, t in enumerate(["completed the Coin Hunt Challenges,", "kept careful records of every find",
                           "and treated every coin with care."]):
        c.drawCentredString(mid, y1 - 440 - i * 18, t)
    field(c, mid - 180, y1 - 540, "Stars", mid - 20, 11)
    field(c, mid + 10, y1 - 540, "Date", mid + 180, 11)
    field(c, mid - 180, y1 - 580, "Signed by", mid + 180, 11)


def build(out=OUT):
    b = Book(out)
    title_page(b); b.next()
    how_to_use(b); b.folio(); b.next()
    for f in (parts_of_coin, mint_marks, meet_coins, condition, care, where_to_hunt, spotter_guide):
        f(b); b.folio(); b.next()
    challenges_intro(b); b.folio(); b.next()
    challenge_pages(b)
    checklists(b)
    log_pages(b)
    star_pages(b)
    for i in range(2):
        table_page(b, "Trade Log", "Swaps with friends and family",
                   [("Date", 60), ("Traded with", 110), ("I gave", 130), ("I got", 0)])
    table_page(b, "Coin Roll Hunts", "Bank rolls searched with a grown-up",
               [("Date", 60), ("Coin type", 80), ("How many", 64), ("Best finds", 0)],
               note="Ask a grown-up to help you get rolls from a bank. Keep your good finds, swap them with your "
                    "own coins of the same value, and return the rest.")
    table_page(b, "My Wish List", "Coins I still want to find",
               [("Coin", 150), ("Year / mint", 90), ("Found!", 50), ("Notes", 0)])
    for i in range(3):
        lined_page(b, "Notes", "Notes and discoveries")
    if b.page % 2 == 1:      # certyfikat na stronie parzystej → po nim koniec
        lined_page(b, "Notes", "Notes and discoveries")
    certificate(b)
    b.c.showPage()
    b.c.save()
    return b.page


if __name__ == "__main__":
    n = build()
    print(f"{OUT}  ({n} stron)")
