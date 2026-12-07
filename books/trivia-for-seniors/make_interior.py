#!/usr/bin/env python3
"""Wnętrze „Good Old Days Trivia for Seniors” (KDP paperback 8,5 × 11", bez spadu, czarno-białe, LARGE PRINT).

Użycie:  python make_interior.py      → output/trivia-for-seniors_8.5x11_interior.pdf

Pytania: questions.txt (10 rozdziałów × 30). Po każdym rozdziale odpowiedzi z ciekawostką i miejscem na wynik.
Cały tekst ≥ 16 pt (wymóg KDP dla large print). Kroje: Atkinson Hyperlegible Next (dla słabowidzących) + Fraunces.
Marginesy: grzbiet 0,75", reszta 0,6".
"""
import io
import random
from pathlib import Path

from reportlab.lib.colors import Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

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
GUTTER, OUTER, TOP, BOTTOM = 0.75 * INCH, 0.6 * INCH, 0.6 * INCH, 0.6 * INCH
INK, SOFT, LINE, FILL = Color(.08, .08, .1), Color(.3, .3, .33), Color(.55, .55, .58), Color(.9, .9, .9)
MIN_PT = 16                      # large print: nic mniejszego
TITLE = "Good Old Days Trivia for Seniors"
SUB = "300 Large Print Questions and Fun Facts from the 1950s, 60s and 70s"
OUT = HERE / "output" / "trivia-for-seniors_8.5x11_interior.pdf"


def sw(t, f, s):
    return pdfmetrics.stringWidth(t, f, s)


def wrap(text, font, size, width):
    lines, line = [], ""
    for word in text.split():
        t = (line + " " + word).strip()
        if sw(t, font, size) <= width or not line:
            line = t
        else:
            lines.append(line)
            line = word
    return lines + ([line] if line else [])


def load():
    chapters = []
    for ln in (HERE / "questions.txt").read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            chapters.append((ln[3:].strip(), []))
        elif ln.strip() and not ln.startswith("#"):
            q, a, b, c, d, n, fact = [x.strip() for x in ln.split("|")]
            chapters[-1][1].append({"q": q, "opts": [a, b, c, d], "ok": int(n) - 1, "fact": fact})
    return chapters


def balance(chapters, seed=7):
    """W pliku poprawna odpowiedź to często B. Tasujemy kolejność, żeby A–D wypadały po równo.
    Opcje liczbowe (lata, liczby) zostają rosnąco – tak czyta się je naturalnie."""
    rnd = random.Random(seed)
    k = 0
    for _, qs in chapters:
        for q in qs:
            if all(o.replace(",", "").split()[0].lstrip("$").replace(".", "").isdigit() for o in q["opts"]):
                continue
            right = q["opts"][q["ok"]]
            others = [o for i, o in enumerate(q["opts"]) if i != q["ok"]]
            rnd.shuffle(others)
            pos = k % 4
            k += 1
            others.insert(pos, right)
            q["opts"], q["ok"] = others, pos


class Book:
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.c = canvas.Canvas(str(path), pagesize=(W, H), initialFontName="Sans", initialFontSize=MIN_PT)
        self.c.setTitle(TITLE)
        self.c.setAuthor("Robert Tomecki")
        self.n = 1

    def box(self):
        right = self.n % 2 == 1
        x0 = GUTTER if right else OUTER
        x1 = W - (OUTER if right else GUTTER)
        return x0, x1, BOTTOM, H - TOP

    def next(self):
        self.c.showPage()
        self.n += 1

    def folio(self, label=""):
        x0, x1, y0, _ = self.box()
        y0 += 6                     # ogonki cyfr nie mogą wyjść poza margines
        c = self.c
        c.setFont("Sans", MIN_PT)
        c.setFillColor(SOFT)
        if self.n % 2:
            c.drawRightString(x1, y0, str(self.n))
            if label:
                c.drawString(x0, y0, label)
        else:
            c.drawString(x0, y0, str(self.n))
            if label:
                c.drawRightString(x1, y0, label)
        c.setFillColor(INK)

    def header(self, text, right=""):
        x0, x1, _, y1 = self.box()
        c = self.c
        c.setFillColor(INK)
        c.setFont("Serif", 24)
        c.drawString(x0, y1 - 22, text)
        if right:
            c.setFont("Sans-Bold", MIN_PT)
            c.drawRightString(x1, y1 - 20, right)
        c.setStrokeColor(INK)
        c.setLineWidth(1.5)
        c.line(x0, y1 - 34, x1, y1 - 34)
        return y1 - 70


def para(c, x, y, text, font, size, width, lead=1.35, color=INK):
    c.setFont(font, size)
    c.setFillColor(color)
    for ln in wrap(text, font, size, width):
        c.drawString(x, y, ln)
        y -= size * lead
    return y


def title_page(b):
    x0, x1, y0, y1 = b.box()
    c, mid = b.c, (x0 + x1) / 2
    c.setFont("Serif-Black", 54)
    for i, t in enumerate(["Good Old Days", "Trivia"]):
        c.drawCentredString(mid, y1 - 2.2 * INCH - i * 64, t)
    c.setFont("Serif", 30)
    c.drawCentredString(mid, y1 - 2.2 * INCH - 2 * 64 + 6, "for Seniors")
    y = y1 - 4.6 * INCH
    for ln in wrap(SUB, "Sans", 20, x1 - x0 - INCH):
        c.setFont("Sans", 20)
        c.drawCentredString(mid, y, ln)
        y -= 28
    c.setFont("Sans-Bold", 20)
    c.drawCentredString(mid, y0 + 1.2 * INCH, "Robert Tomecki")


def copyright_page(b):
    x0, x1, y0, _ = b.box()
    lines = [f"{TITLE}", SUB, "", "Copyright © 2026 Robert Tomecki. All rights reserved.",
             "", "No part of this book may be reproduced without written permission from the author, "
             "except for brief quotations in reviews.",
             "", "Every question and answer was checked against reliable sources. "
             "If you spot a mistake, we would be grateful to hear about it so we can fix it in the next printing.",
             "", "Brand names and titles mentioned in this book belong to their owners and are used only "
             "to ask trivia questions. This book is not affiliated with or endorsed by any of them."]
    y = y0 + 6.6 * INCH
    for t in lines:
        y = para(b.c, x0, y, t, "Sans", MIN_PT, x1 - x0, color=SOFT) if t else y - 10


def welcome_page(b):
    x0, x1, y0, y1 = b.box()
    y = b.header("Welcome back to the good old days")
    for t in ["Remember when a stamp cost a nickel, the whole family gathered around one TV, "
              "and the radio played Elvis and the Supremes? This book is a trip back to those years.",
              "Inside are 300 questions in 10 chapters: music, movies, television, sports, news, space, "
              "home life, cars and travel, food, and the toys and fashions we loved.",
              "How to play:",
              "• Read each question and circle the answer you think is right.",
              "• The answers are at the end of each chapter, with a fun fact for every question.",
              "• Write your score on the last answer page of each chapter. There is a score card at the back of the book.",
              "• Play alone, with a partner, or read the questions aloud to family and friends. "
              "Take turns and see who remembers the most!",
              "There is no time limit and no pressure. Some questions are easy, some are tricky, "
              "and many will bring back a memory or two. Enjoy!"]:
        bold = t.endswith(":")
        y = para(b.c, x0, y, t, "Sans-Bold" if bold else "Sans", 18, x1 - x0, lead=1.4) - 14


def contents_page(b, chapters, starts):
    x0, x1, _, _ = b.box()
    c = b.c
    y = b.header("Contents")
    for i, (name, _) in enumerate(chapters):
        c.setFont("Sans-Bold", 20)
        c.drawString(x0, y, f"{i + 1}.  {name}")
        c.setFont("Sans", 20)
        c.drawRightString(x1, y, str(starts[i]))
        c.setDash(1, 4)
        c.setStrokeColor(LINE)
        c.line(x0 + sw(f"{i + 1}.  {name}", "Sans-Bold", 20) + 10, y + 3, x1 - 40, y + 3)
        c.setDash()
        y -= 46
    c.setFont("Sans-Bold", 20)
    c.drawString(x0, y - 10, "Score Card")
    c.setFont("Sans", 20)
    c.drawRightString(x1, y - 10, str(starts[-1]))


def chapter_page(b, i, name):
    x0, x1, y0, y1 = b.box()
    c, mid = b.c, (x0 + x1) / 2
    c.setFillColor(FILL)
    c.circle(mid, y1 - 3.2 * INCH, 1.1 * INCH, stroke=0, fill=1)
    c.setFillColor(INK)
    c.setFont("Serif-Black", 96)
    c.drawCentredString(mid, y1 - 3.2 * INCH - 34, str(i + 1))
    c.setFont("Sans-Bold", 20)
    c.drawCentredString(mid, y1 - 1.6 * INCH, f"CHAPTER {i + 1}")
    c.setFont("Serif-Black", 44)
    c.drawCentredString(mid, y1 - 5.2 * INCH, name)
    c.setFont("Sans", 20)
    c.drawCentredString(mid, y1 - 5.2 * INCH - 46, "30 questions  ·  answers at the end of the chapter")


def draw_q(c, x0, x1, top, q, num):
    """Rysuje pytanie z odpowiedziami od wysokości top; zwraca dolną krawędź."""
    c.setFont("Sans-Black", 20)
    c.setFillColor(INK)
    c.drawString(x0, top, f"{num}.")
    yy = para(c, x0 + 40, top, q["q"], "Sans-Bold", 20, x1 - x0 - 40, lead=1.25) - 10
    colw = (x1 - x0 - 40) / 2
    grid = all(sw(o, "Sans", 19) <= colw - 40 for o in q["opts"])   # krótkie odpowiedzi: 2 × 2
    for j, o in enumerate(q["opts"]):
        ox = x0 + 40 + (colw * (j % 2) if grid else 0)
        oy = yy - (j // 2) * 32 if grid else yy
        c.setStrokeColor(INK)
        c.setLineWidth(1.2)
        c.circle(ox + 12, oy + 6, 11, stroke=1, fill=0)
        c.setFont("Sans-Bold", MIN_PT + 2)
        c.drawCentredString(ox + 12, oy + 0.5, "ABCD"[j])
        end = para(c, ox + 34, oy, o, "Sans", 19, (colw if grid else x1 - x0 - 40) - 34, lead=1.25) - 6
        if not grid:
            yy = end
    return yy - 58 if grid else yy


def draw_a(c, x0, x1, top, q, num):
    head = f"{num}.  {'ABCD'[q['ok']]}  –  "
    c.setFont("Sans-Black", 19)
    c.setFillColor(INK)
    c.drawString(x0, top, head)
    y = para(c, x0 + sw(head, "Sans-Black", 19), top, q["opts"][q["ok"]], "Sans-Bold", 19,
             x1 - x0 - sw(head, "Sans-Black", 19))
    return para(c, x0 + 24, y, q["fact"], "Sans", 17, x1 - x0 - 24, lead=1.3)


SCRATCH = canvas.Canvas(io.BytesIO())        # do mierzenia wysokości bez rysowania na stronie


def packed_pages(b, title, right, items, draw, gap, reserve_last=0):
    """Układa elementy kolejno, ile się zmieści na stronie (ostatnia strona rezerwuje miejsce na wynik)."""
    def fits_alone_short(k):
        """Czy po wstawieniu elementu k na tę stronę ostatni element (k+1) zostałby sam na nowej stronie?"""
        x0, x1, y0, _ = b.box()
        y = y_now[0]
        for m in (k, k + 1):
            y = draw(SCRATCH, x0, x1, y, items[m], m + 1) - gap
        return y < y0 + 34 + reserve_last

    y_now = [0]
    k = 0
    while k < len(items):
        x0, x1, y0, _ = b.box()
        y = b.header(title, right)
        start = k
        y_now[0] = y
        while k < len(items):
            h = y - draw(SCRATCH, x0, x1, y, items[k], k + 1)
            last = k == len(items) - 1
            if k == len(items) - 2 and k > start and fits_alone_short(k):
                break                                # nie zostawiaj jednego elementu na ostatniej stronie
            if y - h < y0 + 34 + (reserve_last if last else 0):
                break
            y = draw(b.c, x0, x1, y, items[k], k + 1) - gap
            k += 1
            y_now[0] = y
        assert k > 0
        if k == len(items) and reserve_last:
            c = b.c
            c.setLineWidth(1.5)
            c.setStrokeColor(INK)
            c.roundRect(x0, y0 + 30, x1 - x0, 64, 10)
            c.setFont("Sans-Black", 22)
            c.drawString(x0 + 20, y0 + 54, "My score:")
            c.setFont("Sans", 22)
            c.drawString(x0 + 150, y0 + 54, "________  out of 30")
        b.folio()
        b.next()


def score_card(b, chapters):
    x0, x1, y0, _ = b.box()
    c = b.c
    y = b.header("Score Card")
    y = para(c, x0, y, "Write your score for each chapter. Play again later and see if you beat it!",
             "Sans", 18, x1 - x0) - 16
    cols = [x0, x0 + (x1 - x0) * 0.52, x0 + (x1 - x0) * 0.76, x1]
    c.setFont("Sans-Bold", 18)
    for t, cx in zip(["Chapter", "1st try", "2nd try"], cols):
        c.drawString(cx + 8, y, t)
    y -= 14
    rh = 44
    for k in range(len(chapters) + 1):
        c.setStrokeColor(INK if k in (0, len(chapters)) else LINE)
        c.line(x0, y - k * rh, x1, y - k * rh)
    for k, (name, _) in enumerate(chapters):
        c.setFont("Sans", 18)
        c.drawString(x0 + 8, y - k * rh - 29, f"{k + 1}. {name}")
        for cx in cols[1:3]:
            c.drawRightString(cx + (x1 - x0) * 0.22, y - k * rh - 29, "/ 30")
    yt = y - len(chapters) * rh - 40
    c.setFont("Sans-Black", 20)
    c.drawString(x0 + 8, yt, "Total")
    for cx in cols[1:3]:
        c.setFont("Sans", 20)
        c.drawRightString(cx + (x1 - x0) * 0.22, yt, "/ 300")


def thanks_page(b):
    x0, x1, y0, y1 = b.box()
    y = b.header("Thank you for playing!")
    for t in ["We hope these questions brought back happy memories and a few good laughs.",
              "If you enjoyed this book, a short review on Amazon would mean a lot. "
              "It helps other readers find it, and every review is read.",
              "Have a question you think we should add, or did you spot a mistake? "
              "Tell us in your review and we will look at it for the next edition."]:
        y = para(b.c, x0, y, t, "Sans", 20, x1 - x0, lead=1.45) - 20
    y -= 10
    b.c.setFont("Sans-Bold", 20)
    b.c.drawString(x0, y, "My notes and favorite memories")
    yl = y - 50
    while yl > y0 + 40:
        b.c.setStrokeColor(LINE)
        b.c.line(x0, yl, x1, yl)
        yl -= 40


def build(out=OUT, starts=None):
    chapters = load()
    balance(chapters)
    b = Book(out)
    title_page(b); b.next()
    copyright_page(b); b.next()
    welcome_page(b); b.folio(); b.next()
    contents_page(b, chapters, starts or [0] * 11); b.folio(); b.next()
    found = []
    for i, (name, qs) in enumerate(chapters):
        found.append(b.n)
        chapter_page(b, i, name); b.next()
        packed_pages(b, name, f"Chapter {i + 1}", qs, draw_q, gap=40)
        packed_pages(b, f"Answers: {name}", f"Chapter {i + 1}", qs, draw_a, gap=14, reserve_last=80)
    found.append(b.n)
    score_card(b, chapters); b.folio(); b.next()
    thanks_page(b); b.folio()
    b.c.save()
    if starts is None:                           # 1. przebieg: tylko numery stron do spisu treści
        return build(out, found)
    print(f"{out}  ({b.n} stron)")
    return b.n


if __name__ == "__main__":
    build()
