#!/usr/bin/env python3
"""Wnętrze „Good Old Days Puzzle Book for Seniors” (KDP paperback 8,5 × 11", bez spadu, czarno-białe, LARGE PRINT).

Użycie:  python make_interior.py      → output/puzzles-for-seniors_8.5x11_interior.pdf

Treść: puzzles.txt (40 wykreślanek, 20 krzyżówek, 20 rozsypanek); 30 sudoku generuje kod.
Każda łamigłówka jest sprawdzana przy generowaniu (assert): wykreślanka – wszystkie słowa w siatce,
krzyżówka – siatka zgodna z hasłami, sudoku – dokładnie jedno rozwiązanie. Losowanie ze stałym ziarnem.
Cały tekst ≥ 16 pt. Kroje i marginesy jak w trivia-for-seniors (grzbiet 0,75", reszta 0,6").
"""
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
                ("Sans", "tools/fonts/AtkinsonHyperlegibleNext-Regular"),
                ("Sans-Bold", "tools/fonts/AtkinsonHyperlegibleNext-Bold")]:
    pdfmetrics.registerFont(TTFont(name, str(ROOT / f"{f}.ttf")))

INCH = 72.0
W, H = 8.5 * INCH, 11 * INCH
GUTTER, OUTER, TOP, BOTTOM = 0.75 * INCH, 0.6 * INCH, 0.6 * INCH, 0.6 * INCH
INK, SOFT, LINE, FILL = Color(.08, .08, .1), Color(.3, .3, .33), Color(.55, .55, .58), Color(.86, .86, .86)
MIN_PT = 16
TITLE = "Good Old Days Puzzle Book for Seniors"
SUB = "110 Large Print Word Searches, Crosswords, Sudoku and Word Scrambles from the 1950s, 60s and 70s"
OUT = HERE / "output" / "puzzles-for-seniors_8.5x11_interior.pdf"
WS_N, CW_N = 13, 13          # rozmiar siatki wykreślanki i maksymalny krzyżówki


# ---------- treść ----------

def load():
    sec, data = None, {"WORDSEARCH": [], "CROSSWORD": [], "SCRAMBLE": []}
    for ln in (HERE / "puzzles.txt").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln.startswith("[") and ln.endswith("]"):
            sec = ln[1:-1]
        elif not ln or (ln.startswith("#") and sec != "CROSSWORD") or sec is None:
            continue
        elif sec == "CROSSWORD":
            if ln.startswith("# "):
                data[sec].append((ln[2:], []))
            else:
                a, clue = [x.strip() for x in ln.split("|")]
                data[sec][-1][1].append((a, clue))
        else:
            theme, words = ln.split(":", 1)
            data[sec].append((theme.strip(), [w.strip() for w in words.split(",")]))
    return data


# ---------- wykreślanka ----------

WS_DIRS = [(1, 0), (0, 1), (1, 1), (1, -1)]      # w prawo, w dół, ukosy – bez czytania wspak (dla seniorów)


def make_wordsearch(words, rnd):
    keys = sorted({w.replace(" ", "") for w in words}, key=len, reverse=True)
    for _ in range(500):
        g, where = [[None] * WS_N for _ in range(WS_N)], {}
        for w in keys:
            spots = []
            for dx, dy in WS_DIRS:
                for x in range(WS_N):
                    for y in range(WS_N):
                        cells = [(x + dx * i, y + dy * i) for i in range(len(w))]
                        if all(0 <= a < WS_N and 0 <= b < WS_N and g[b][a] in (None, w[i])
                               for i, (a, b) in enumerate(cells)):
                            spots.append(cells)
            if not spots:
                break
            cells = rnd.choice(spots)
            for i, (a, b) in enumerate(cells):
                g[b][a] = w[i]
            where[w] = cells
        else:
            for row in g:
                for i, ch in enumerate(row):
                    row[i] = ch or rnd.choice("ABCDEFGHIJKLMNOPRSTUVWY")
            for w, cells in where.items():            # self-check
                assert "".join(g[b][a] for a, b in cells) == w
            return g, where
    raise RuntimeError(f"nie mieszczą się: {words}")


# ---------- krzyżówka ----------

def make_crossword(entries, rnd, tries=600):
    words = [(a.replace(" ", ""), a, c) for a, c in entries]
    best = None
    for _ in range(tries):
        order = sorted(words, key=lambda w: -len(w[0]) + rnd.random() * 4)
        g, dirs, placed = {}, {}, []

        def fits(w, x, y, dx, dy):
            if (x - dx, y - dy) in g or (x + dx * len(w), y + dy * len(w)) in g:
                return -1
            cross = 0
            for i, ch in enumerate(w):
                p = (x + dx * i, y + dy * i)
                if not (0 <= p[0] < CW_N and 0 <= p[1] < CW_N):
                    return -1
                if p in g:
                    if g[p] != ch or (dx, dy) in dirs[p]:
                        return -1
                    cross += 1
                elif (p[0] + dy, p[1] + dx) in g or (p[0] - dy, p[1] - dx) in g:
                    return -1                      # sąsiad z boku utworzyłby nieistniejące hasło
            return cross

        def put(w, x, y, dx, dy, item):
            for i, ch in enumerate(w):
                p = (x + dx * i, y + dy * i)
                g[p] = ch
                dirs.setdefault(p, set()).add((dx, dy))
            placed.append((item, x, y, dx, dy))

        first = order[0]
        put(first[0], (CW_N - len(first[0])) // 2, CW_N // 2, 1, 0, first)
        for item in order[1:]:
            w, opts = item[0], []
            for (px, py), ch in list(g.items()):
                for i, wc in enumerate(w):
                    if wc != ch:
                        continue
                    for dx, dy in ((1, 0), (0, 1)):
                        x, y = px - dx * i, py - dy * i
                        k = fits(w, x, y, dx, dy)
                        if k > 0:
                            opts.append((k, rnd.random(), x, y, dx, dy))
            if opts:
                k, _, x, y, dx, dy = max(opts)
                put(w, x, y, dx, dy, item)
        score = (len(placed), sum(len(d) > 1 for d in dirs.values()))
        if best is None or score > best[0]:
            best = (score, dict(g), list(placed))
    _, g, placed = best
    xs, ys = [p[0] for p in g], [p[1] for p in g]
    ox, oy = min(xs), min(ys)
    g = {(x - ox, y - oy): ch for (x, y), ch in g.items()}
    placed = [(it, x - ox, y - oy, dx, dy) for it, x, y, dx, dy in placed]
    cols, rows = max(xs) - ox + 1, max(ys) - oy + 1
    # numeracja: kolejno od lewej-góry, wspólny numer dla poziomego i pionowego z tej samej kratki
    starts = sorted({(y, x) for _, x, y, _, _ in placed})
    num = {(x, y): i + 1 for i, (y, x) in enumerate(starts)}
    across, down = [], []
    for (w, raw, clue), x, y, dx, dy in placed:
        assert "".join(g[(x + dx * i, y + dy * i)] for i in range(len(w))) == w        # self-check
        enum = f" ({', '.join(str(len(p)) for p in raw.split())})" if " " in raw else ""
        (across if dx else down).append((num[(x, y)], clue + enum, w))
    return {"g": g, "cols": cols, "rows": rows, "num": num,
            "across": sorted(across), "down": sorted(down)}


# ---------- sudoku ----------

def sudoku_solutions(b, limit=2):
    """Liczy rozwiązania (do `limit`). b: lista 81 cyfr, 0 = puste."""
    b = b[:]
    count = 0

    def cands(i):
        r, c = divmod(i, 9)
        used = {b[r * 9 + k] for k in range(9)} | {b[k * 9 + c] for k in range(9)}
        br, bc = r // 3 * 3, c // 3 * 3
        used |= {b[(br + a) * 9 + bc + d] for a in range(3) for d in range(3)}
        return [v for v in range(1, 10) if v not in used]

    def go():
        nonlocal count
        empty = [i for i in range(81) if not b[i]]
        if not empty:
            count += 1
            return count >= limit
        i = min(empty, key=lambda k: len(cands(k)))
        for v in cands(i):
            b[i] = v
            if go():
                return True
        b[i] = 0
        return False

    go()
    return count


def make_sudoku(rnd, givens):
    def fill(b):
        i = b.index(0) if 0 in b else -1
        if i < 0:
            return True
        r, c = divmod(i, 9)
        vals = list(range(1, 10))
        rnd.shuffle(vals)
        for v in vals:
            if all(b[r * 9 + k] != v and b[k * 9 + c] != v for k in range(9)) and \
                    all(b[(r // 3 * 3 + a) * 9 + c // 3 * 3 + d] != v for a in range(3) for d in range(3)):
                b[i] = v
                if fill(b):
                    return True
        b[i] = 0
        return False

    sol = [0] * 81
    fill(sol)
    puz = sol[:]
    cells = list(range(41))
    rnd.shuffle(cells)
    for i in cells:                                   # usuwamy parami symetrycznie, póki rozwiązanie jedyne
        if sum(map(bool, puz)) <= givens:
            break
        j = 80 - i
        keep = puz[i], puz[j]
        puz[i] = puz[j] = 0
        if sudoku_solutions(puz) != 1:
            puz[i], puz[j] = keep
    assert sudoku_solutions(puz) == 1
    return puz, sol


# ---------- rozsypanka ----------

def scramble(w, rnd):
    while True:
        s = list(w)
        rnd.shuffle(s)
        s = "".join(s)
        if s != w and s[:2] != w[:2]:
            return s


# ---------- strona ----------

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


def para(c, x, y, text, font, size, width, lead=1.35, color=INK):
    c.setFont(font, size)
    c.setFillColor(color)
    for ln in wrap(text, font, size, width):
        c.drawString(x, y, ln)
        y -= size * lead
    return y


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
        return x0, W - (OUTER if right else GUTTER), BOTTOM, H - TOP

    def next(self):
        self.c.showPage()
        self.n += 1

    def folio(self, label=""):
        x0, x1, y0, _ = self.box()
        c = self.c
        c.setFont("Sans", MIN_PT)
        c.setFillColor(SOFT)
        num, lab = (c.drawRightString, c.drawString) if self.n % 2 else (c.drawString, c.drawRightString)
        num(x1 if self.n % 2 else x0, y0 + 6, str(self.n))
        if label:
            lab(x0 if self.n % 2 else x1, y0 + 6, label)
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


def centered(c, x, y, s, t, font, size):
    """Litera wyśrodkowana w kratce (x, y = lewy dolny róg, s = bok)."""
    c.setFont(font, size)
    c.drawCentredString(x + s / 2, y + s / 2 - size * 0.35, t)


# ---------- rysowanie łamigłówek ----------

def draw_ws(c, g, x, top, s, font, size, where=None):
    c.setFillColor(INK)
    hit = {p for cells in (where or {}).values() for p in cells}
    if where:                                          # rozwiązanie: kapsułki pod słowami
        c.setStrokeColor(FILL)
        c.setLineCap(1)
        c.setLineWidth(s * 0.78)
        for cells in where.values():
            (a, b), (e, f) = cells[0], cells[-1]
            c.line(x + a * s + s / 2, top - b * s - s / 2, x + e * s + s / 2, top - f * s - s / 2)
    for b, row in enumerate(g):
        for a, ch in enumerate(row):
            on = (a, b) in hit
            c.setFillColor(INK if (on or not where) else LINE)
            centered(c, x + a * s, top - (b + 1) * s, s, ch, "Sans-Bold" if on else font, size)
    c.setFillColor(INK)


def draw_cw(c, cw, x, top, s, solved=False):
    c.setStrokeColor(INK)
    c.setLineWidth(1.2)
    for (a, b), ch in cw["g"].items():
        c.rect(x + a * s, top - (b + 1) * s, s, s, stroke=1, fill=0)
        if solved:
            centered(c, x + a * s, top - (b + 1) * s, s, ch, "Sans-Bold", MIN_PT)
        elif (a, b) in cw["num"]:
            c.setFont("Sans", MIN_PT)
            c.drawString(x + a * s + 2.5, top - b * s - MIN_PT + 2, str(cw["num"][(a, b)]))


def draw_sudoku(c, b, x, top, s, size, sol=None):
    c.setFillColor(INK)
    for i, v in enumerate(sol or b):
        r, k = divmod(i, 9)
        if v:
            given = b[i] != 0
            c.setFillColor(INK if given or sol is None else SOFT)
            centered(c, x + k * s, top - (r + 1) * s, s, str(v), "Sans-Bold" if given else "Sans", size)
    c.setFillColor(INK)
    for i in range(10):
        c.setStrokeColor(INK if i % 3 == 0 else LINE)
        c.setLineWidth(2.4 if i % 3 == 0 else 0.8)
        c.line(x + i * s, top, x + i * s, top - 9 * s)
        c.line(x, top - i * s, x + 9 * s, top - i * s)


# ---------- strony ----------

def title_page(b):
    x0, x1, y0, y1 = b.box()
    c, mid = b.c, (x0 + x1) / 2
    c.setFont("Serif-Black", 54)
    for i, t in enumerate(["Good Old Days", "Puzzle Book"]):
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
    lines = [TITLE, SUB, "", "Copyright © 2026 Robert Tomecki. All rights reserved.",
             "", "No part of this book may be reproduced without written permission from the author, "
             "except for brief quotations in reviews.",
             "", "Every puzzle was checked by computer: each sudoku has exactly one solution, and every "
             "word search and crossword matches its answer key. If you spot a mistake, we would be grateful "
             "to hear about it so we can fix it in the next printing.",
             "", "Names mentioned in this book are used only as puzzle words. This book is not affiliated "
             "with or endorsed by any person or company."]
    y = y0 + 6.6 * INCH
    for t in lines:
        y = para(b.c, x0, y, t, "Sans", MIN_PT, x1 - x0, color=SOFT) if t else y - 10


def contents_page(b, toc):
    x0, x1, _, _ = b.box()
    c = b.c
    y = b.header("Contents")
    for label, page, bold in toc:
        f = "Sans-Bold" if bold else "Sans"
        c.setFont(f, 20 if bold else 18)
        c.drawString(x0 + (0 if bold else 24), y, label)
        c.drawRightString(x1, y, str(page))
        y -= 40 if bold else 30


def text_page(b, head, paras):
    x0, x1, _, _ = b.box()
    y = b.header(head)
    for t in paras:
        bold = t.endswith(":")
        y = para(b.c, x0, y, t, "Sans-Bold" if bold else "Sans", 18, x1 - x0, lead=1.4) - 14


WELCOME = ["Remember sock hops, drive-in movies, and the whole family gathered around one TV set? "
           "Every puzzle in this book takes you back to the 1950s, 60s and 70s.",
           "Inside you will find:",
           "• 40 word searches, each with its own theme",
           "• 20 crosswords with friendly, easy clues",
           "• 30 sudoku puzzles, starting easy and getting a little harder",
           "• 20 word scrambles",
           "Everything is printed large and clear, with plenty of room to write. "
           "The solutions are at the back of the book.",
           "There is no time limit and no pressure. Do the puzzles in any order, alone or with a friend, "
           "and enjoy the trip down memory lane!"]

HOWTO = {
    "Word Search": ["Find each word from the list in the grid and circle it. Words run left to right, "
                    "top to bottom, or diagonally. No word is spelled backwards.",
                    "Words with two parts, like HOT DOG, appear in the grid without the space.",
                    "Cross each word off the list when you find it."],
    "Crosswords": ["Each crossword sits on two facing pages: the grid on the left and the clues on the right.",
                   "Write one letter in each square. Numbers in the grid match the clues. "
                   "Across answers go left to right, Down answers go top to bottom.",
                   "When an answer has two words, the clue shows the length of each, like (4, 3)."],
    "Sudoku": ["Fill every empty square with a number from 1 to 9.",
               "Each row, each column and each of the nine 3 × 3 boxes must contain every number from 1 to 9 "
               "exactly once.",
               "The first 15 puzzles are Easy, the last 15 are Medium. Every puzzle has one solution "
               "and can be solved by logic alone, without guessing. Use a pencil!"],
    "Word Scrambles": ["The letters of each word have been mixed up. Put them back in order and write "
                       "the word on the line.",
                       "All the words on a page belong to the theme shown at the top."],
}


def build():
    data = load()
    rnd = random.Random(1950)
    ws = [(t, w, *make_wordsearch(w, rnd)) for t, w in data["WORDSEARCH"]]
    cws = [(t, make_crossword(e, rnd)) for t, e in data["CROSSWORD"]]
    sus = [make_sudoku(rnd, 38 if i < 15 else 31) for i in range(30)]
    scs = [(t, [(w, scramble(w, rnd)) for w in words]) for t, words in data["SCRAMBLE"]]
    assert (len(ws), len(cws), len(sus), len(scs)) == (40, 20, 30, 20)
    for t, cw in cws:
        n = len(cw["across"]) + len(cw["down"])
        assert n >= 12, f"krzyżówka {t}: tylko {n} haseł"

    # plan stron: lista (rysuj, etykieta); numery znane przed rysowaniem → spis treści
    plan, toc = [], []

    def add(fn, label=""):
        plan.append((fn, label))

    def section(name, intro):
        toc.append((name, len(plan) + 1, True))
        add(lambda b: text_page(b, name, intro))

    add(title_page)
    add(lambda b: copyright_page(b))
    add(lambda b: contents_page(b, toc))
    add(lambda b: text_page(b, "Welcome back to the good old days", WELCOME))

    section("Word Search", HOWTO["Word Search"])
    for i, (t, words, g, where) in enumerate(ws, 1):
        def p(b, i=i, t=t, words=words, g=g):
            x0, x1, _, _ = b.box()
            y = b.header(t, f"Word Search {i}")
            s = 0.5 * INCH
            draw_ws(b.c, g, x0 + (x1 - x0 - WS_N * s) / 2, y + 10, s, "Sans", 24)
            y = y + 10 - WS_N * s - 40
            colw = (x1 - x0) / 3
            for k, w in enumerate(sorted(words)):
                b.c.setFont("Sans", 18)
                b.c.drawString(x0 + (k % 3) * colw + 6, y - (k // 3) * 28, w)
        add(p, "Word Search")

    section("Crosswords", HOWTO["Crosswords"])
    if len(plan) % 2 == 0:                             # siatka musi wypaść na stronie parzystej (lewej)
        add(lambda b: (b.header("Notes"),))
    for i, (t, cw) in enumerate(cws, 1):
        def grid(b, i=i, t=t, cw=cw):
            x0, x1, y0, _ = b.box()
            y = b.header(t, f"Crossword {i}")
            s = min((x1 - x0) / cw["cols"], (y - y0 - 40) / cw["rows"], 0.6 * INCH)
            draw_cw(b.c, cw, x0 + (x1 - x0 - cw["cols"] * s) / 2, y + 10, s)

        def clues(b, i=i, t=t, cw=cw):
            x0, x1, y0, _ = b.box()
            y = b.header(f"Clues · {t}", f"Crossword {i}")
            for head, items in (("Across", cw["across"]), ("Down", cw["down"])):
                b.c.setFont("Sans-Bold", 20)
                b.c.drawString(x0, y, head)
                y -= 30
                for n, clue, _ in items:
                    b.c.setFont("Sans-Bold", 18)
                    b.c.drawRightString(x0 + 30, y, str(n))
                    y = para(b.c, x0 + 42, y, clue, "Sans", 18, x1 - x0 - 42, lead=1.3) - 6
                y -= 14
            assert y > y0 + 20, f"podpowiedzi nie mieszczą się: {t}"
        add(grid, "Crosswords")
        add(clues, "Crosswords")

    section("Sudoku", HOWTO["Sudoku"])
    for i, (puz, _) in enumerate(sus, 1):
        def p(b, i=i, puz=puz):
            x0, x1, _, _ = b.box()
            y = b.header(f"Sudoku {i}", "Easy" if i <= 15 else "Medium")
            s = 0.74 * INCH
            draw_sudoku(b.c, puz, x0 + (x1 - x0 - 9 * s) / 2, y - 0.3 * INCH, s, 30)
        add(p, "Sudoku")

    section("Word Scrambles", HOWTO["Word Scrambles"])
    for i, (t, items) in enumerate(scs, 1):
        def p(b, i=i, t=t, items=items):
            x0, x1, _, _ = b.box()
            y = b.header(t, f"Scramble {i}") - 10
            c = b.c
            for k, (_, s) in enumerate(items, 1):
                c.setFont("Sans-Bold", 18)
                c.drawRightString(x0 + 28, y, f"{k}.")
                c.setFont("Sans-Bold", 24)
                c.drawString(x0 + 44, y, " ".join(s))
                c.setStrokeColor(LINE)
                c.setLineWidth(1)
                c.line(x0 + 3.9 * INCH, y - 4, x1, y - 4)
                y -= 0.82 * INCH
        add(p, "Word Scrambles")

    # rozwiązania
    toc.append(("Solutions", len(plan) + 1, True))
    sol_marks = []

    def quad(items, draw, label, per=4):
        sol_marks.append((label, len(plan) + 1))
        for k in range(0, len(items), per):
            def p(b, chunk=items[k:k + per], start=k):
                x0, x1, y0, _ = b.box()
                y = b.header(f"Solutions · {label}")
                cw_, ch_ = (x1 - x0) / 2, (y - y0 - 20) / (per // 2)
                for j, it in enumerate(chunk):
                    cx, cy = x0 + (j % 2) * cw_, y - (j // 2) * ch_
                    b.c.setFont("Sans-Bold", MIN_PT)
                    b.c.setFillColor(INK)
                    b.c.drawString(cx, cy, f"{start + j + 1}. {it[0]}"[:28])
                    draw(b.c, it, cx, cy - 14, cw_ - 14, ch_ - 40)
            add(p, "Solutions")

    def ws_sol(c, it, x, top, w, h):
        _, _, g, where = it
        draw_ws(c, g, x, top, min(w, h) / WS_N, "Sans", MIN_PT, where)

    def cw_sol(c, it, x, top, w, h):
        cw = it[1]
        draw_cw(c, cw, x, top, min(w / cw["cols"], h / cw["rows"]), solved=True)

    def su_sol(c, it, x, top, w, h):
        draw_sudoku(c, it[1], x, top, min(w, h) / 9, MIN_PT, sol=it[2])

    def sc_sol(c, it, x, top, w, h):
        for k, (word, _) in enumerate(it[1], 1):
            c.setFont("Sans", 18)
            c.drawString(x, top - 14 - (k - 1) * 26, f"{k}. {word}")

    quad(ws, ws_sol, "Word Search")
    quad(cws, cw_sol, "Crosswords")
    quad([(f"Sudoku", p, s) for p, s in sus], su_sol, "Sudoku", per=6)
    quad(scs, sc_sol, "Word Scrambles")
    toc.extend((f"{lab} answers", pg, False) for lab, pg in sol_marks)

    b = Book(OUT)
    for k, (fn, label) in enumerate(plan):
        fn(b)
        if k >= 4 and label:
            b.folio(label)
        if k < len(plan) - 1:
            b.next()
    if b.n % 2:                                        # KDP: parzysta liczba stron
        b.next()
    b.c.save()
    print(f"{OUT.name}: {b.n} stron; krzyżówki: hasła "
          + ", ".join(str(len(cw['across']) + len(cw['down'])) for _, cw in cws))


if __name__ == "__main__":
    build()
