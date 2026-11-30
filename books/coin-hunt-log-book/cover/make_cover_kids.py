#!/usr/bin/env python3
"""Okładka dziecięca „Coin Collecting Treasure Hunt for Kids” – styl ilustrowany (filozofia: cover/PHILOSOPHY.md).

Użycie:  python cover/make_cover_kids.py --pages 104

Cała okładka (tył + grzbiet + przód) to jeden SVG (promienie słońca, skrzynia skarbów, lupa, monety w spirali
złotej proporcji, wypukły tytuł Luckiest Guy) → PNG 300 dpi przez Chromium (Playwright) → PDF dla KDP.
Wymiary KDP: szer. = 0,125 + 8,5 + grzbiet + 8,5 + 0,125; wys. 11,25"; grzbiet = strony × 0,002252".
Fonty: Luckiest Guy (Apache 2.0), Baloo 2 (OFL) w cover/fonts/.
"""
import argparse
import base64
import math
import random
import subprocess
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
FONTS = HERE / "fonts"
DPI = 300
TRIM_W, TRIM_H, BLEED = 8.5, 11.0, 0.125
PHI = (1 + 5 ** 0.5) / 2

NAVY, NAVY2 = "#14234a", "#0b1633"
TEAL_A, TEAL_B = "#1fb2c4", "#1592a8"
SUN, GOLD, COPPER = "#ffd23f", "#f3a712", "#d9733b"
RED, WHITE = "#e63946", "#fffaf0"
METALS = {"gold": ("#fff1a8", "#f3b52b", "#a8680c"),
          "silver": ("#ffffff", "#c9d2db", "#6f7b88"),
          "copper": ("#ffd0a6", "#d9733b", "#7c3412")}


# --- elementy SVG ----------------------------------------------------------------------------
def defs():
    g = []
    for m, (hi, mid, lo) in METALS.items():
        g.append(f'<radialGradient id="m_{m}" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="{hi}"/>'
                 f'<stop offset=".55" stop-color="{mid}"/><stop offset="1" stop-color="{lo}"/></radialGradient>')
        g.append(f'<linearGradient id="e_{m}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mid}"/>'
                 f'<stop offset="1" stop-color="{lo}"/></linearGradient>')
    g.append('<radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff6c2" stop-opacity=".95"/>'
             '<stop offset=".45" stop-color="#ffe066" stop-opacity=".55"/><stop offset="1" stop-color="#ffe066" stop-opacity="0"/></radialGradient>')
    g.append('<radialGradient id="vig" cx="50%" cy="45%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#03122a" stop-opacity=".55"/></radialGradient>')
    g.append('<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b0622b"/>'
             '<stop offset="1" stop-color="#7a3d17"/></linearGradient>')
    g.append('<linearGradient id="woodlid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f4a1e"/>'
             '<stop offset="1" stop-color="#c27032"/></linearGradient>')
    g.append('<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe27a"/>'
             '<stop offset="1" stop-color="#c98a12"/></linearGradient>')
    g.append('<radialGradient id="lens" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#ffffff" stop-opacity=".30"/>'
             '<stop offset="1" stop-color="#bfefff" stop-opacity=".10"/></radialGradient>')
    g.append('<linearGradient id="ribbon" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff5a5f"/>'
             '<stop offset="1" stop-color="#c81d2b"/></linearGradient>')
    g.append('<linearGradient id="parch" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f8e9c4"/>'
             '<stop offset="1" stop-color="#eccf92"/></linearGradient>')
    g.append('<radialGradient id="burn" cx="50%" cy="50%" r="72%"><stop offset=".6" stop-color="#7a4a12" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#6b3c0c" stop-opacity=".55"/></radialGradient>')
    g.append('<radialGradient id="night" cx="50%" cy="62%" r="75%"><stop offset="0" stop-color="#27508f"/>'
             '<stop offset="1" stop-color="#0b1633"/></radialGradient>')
    return "<defs>" + "".join(g) + "</defs>"


def rays(cx, cy, n, R, a, b, rot=0):
    out = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{b}"/>']
    for i in range(n):
        a0 = rot + 2 * math.pi * i / n
        a1 = a0 + math.pi / n
        out.append(f'<path d="M{cx},{cy} L{cx + R * math.cos(a0):.1f},{cy + R * math.sin(a0):.1f} '
                   f'L{cx + R * math.cos(a1):.1f},{cy + R * math.sin(a1):.1f} Z" fill="{a}"/>')
    return "".join(out)


def coin_face(cx, cy, r, metal, rot=0, label=None, ink=NAVY):
    hi, mid, lo = METALS[metal]
    s = [f'<g transform="rotate({rot:.1f} {cx:.1f} {cy:.1f})">',
         f'<circle cx="{cx + r * .06:.1f}" cy="{cy + r * .10:.1f}" r="{r:.1f}" fill="#06122b" opacity=".35"/>',
         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#m_{metal})" stroke="{lo}" stroke-width="{r * .06:.2f}"/>',
         # rant z ząbkami
         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * .9:.1f}" fill="none" stroke="{lo}" stroke-width="{r * .09:.2f}" '
         f'stroke-dasharray="{r * .035:.2f} {r * .035:.2f}" opacity=".75"/>',
         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * .74:.1f}" fill="none" stroke="{hi}" stroke-width="{r * .05:.2f}" opacity=".9"/>',
         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * .70:.1f}" fill="none" stroke="{lo}" stroke-width="{r * .03:.2f}" opacity=".6"/>']
    if label:
        s.append(f'<text x="{cx:.1f}" y="{cy + r * .2:.1f}" text-anchor="middle" font-family="Lucky" font-size="{r * .62:.1f}" '
                 f'fill="{lo}">{label}</text>')
    else:   # stylizowany profil – miękka wypukłość
        s.append(f'<ellipse cx="{cx - r * .05:.1f}" cy="{cy - r * .02:.1f}" rx="{r * .32:.1f}" ry="{r * .42:.1f}" fill="{hi}" opacity=".45"/>')
    # błysk
    s.append(f'<path d="M{cx - r * .62:.1f},{cy - r * .25:.1f} A{r * .68:.1f},{r * .68:.1f} 0 0 1 {cx - r * .15:.1f},{cy - r * .66:.1f}" '
             f'fill="none" stroke="#fff" stroke-width="{r * .07:.2f}" stroke-linecap="round" opacity=".85"/>')
    s.append("</g>")
    return "".join(s)


def coin_flat(cx, cy, r, metal, k=0.42):
    """Moneta leżąca (elipsa z grubością)."""
    hi, mid, lo = METALS[metal]
    ry, t = r * k, r * 0.13
    return (f'<ellipse cx="{cx:.1f}" cy="{cy + t:.1f}" rx="{r:.1f}" ry="{ry:.1f}" fill="url(#e_{metal})" stroke="{lo}" stroke-width="1.2"/>'
            f'<rect x="{cx - r:.1f}" y="{cy:.1f}" width="{2 * r:.1f}" height="{t:.1f}" fill="url(#e_{metal})"/>'
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r:.1f}" ry="{ry:.1f}" fill="url(#m_{metal})" stroke="{lo}" stroke-width="1.2"/>'
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r * .72:.1f}" ry="{ry * .72:.1f}" fill="none" stroke="{hi}" stroke-width="1.2" opacity=".8"/>')


def sparkle(x, y, s, col="#fff"):
    return (f'<path d="M{x},{y - s} Q{x + s * .14},{y - s * .14} {x + s},{y} Q{x + s * .14},{y + s * .14} {x},{y + s} '
            f'Q{x - s * .14},{y + s * .14} {x - s},{y} Q{x - s * .14},{y - s * .14} {x},{y - s} Z" fill="{col}"/>')


def chunky(text, x, y, size, fill, depth=7, anchor="middle", stroke=None, sw=None, font="Lucky", spacing=0, ext=None):
    stroke = stroke or NAVY
    sw = sw or size * 0.16
    common = f'x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" letter-spacing="{spacing}"'
    out = []
    for d in range(depth, 0, -1):       # wytłoczenie 3D
        out.append(f'<text {common} transform="translate({d * .55:.2f},{d:.2f})" fill="{ext or NAVY2}" stroke="{ext or NAVY2}" '
                   f'stroke-width="{sw:.1f}" stroke-linejoin="round">{text}</text>')
    out.append(f'<text {common} fill="{fill}" stroke="{stroke}" stroke-width="{sw:.1f}" stroke-linejoin="round" paint-order="stroke">{text}</text>')
    # połysk na górze liter
    out.append(f'<text {common} fill="#ffffff" opacity=".35" clip-path="url(#none)" '
               f'style="mask:linear-gradient(#000 0 30%,transparent 30%)">{text}</text>')
    return "".join(out)


def ribbon(cx, y, w, h, text, size):
    x0, x1 = cx - w / 2, cx + w / 2
    tail = h * 0.9
    s = [f'<path d="M{x0 - tail},{y + h * .3} L{x0 + 6},{y + h * .3} L{x0 + 6},{y + h * 1.25} L{x0 - tail},{y + h * 1.25} '
         f'L{x0 - tail * .55},{y + h * .78} Z" fill="#a3121f" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round"/>',
         f'<path d="M{x1 + tail},{y + h * .3} L{x1 - 6},{y + h * .3} L{x1 - 6},{y + h * 1.25} L{x1 + tail},{y + h * 1.25} '
         f'L{x1 + tail * .55},{y + h * .78} Z" fill="#a3121f" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round"/>',
         f'<path d="M{x0},{y} Q{cx},{y - h * .28} {x1},{y} L{x1},{y + h} Q{cx},{y + h - h * .28} {x0},{y + h} Z" '
         f'fill="url(#ribbon)" stroke="{NAVY}" stroke-width="4.5" stroke-linejoin="round"/>',
         f'<path id="rbpath" d="M{x0 + 10},{y + h * .72} Q{cx},{y + h * .44} {x1 - 10},{y + h * .72}" fill="none"/>',
         f'<text font-family="Lucky" font-size="{size}" fill="{WHITE}" stroke="{NAVY}" stroke-width="{size * .14:.1f}" '
         f'paint-order="stroke" stroke-linejoin="round" letter-spacing="1.5"><textPath href="#rbpath" startOffset="50%" '
         f'text-anchor="middle">{text}</textPath></text>']
    return "".join(s)


def badge(cx, cy, r, lines, fill=RED, txt=WHITE, n=18):
    pts = []
    for i in range(n * 2):
        a = -math.pi / 2 + math.pi * i / n
        rr = r if i % 2 == 0 else r * 0.84
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    s = [f'<polygon points="{" ".join(pts)}" fill="{NAVY2}" transform="translate(3,5)"/>',
         f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r * .7:.1f}" fill="none" stroke="{WHITE}" stroke-width="1.6" stroke-dasharray="3 3" opacity=".8"/>']
    y = cy - (len(lines) - 1) * r * 0.2
    for t, sz in lines:
        s.append(f'<text x="{cx}" y="{y + sz * .35:.1f}" text-anchor="middle" font-family="Lucky" font-size="{sz}" fill="{txt}">{t}</text>')
        y += r * 0.4
    return "".join(s)


def chest(cx, base, w, rnd):
    """Otwarta skrzynia skarbów z kopcem monet."""
    h = w * 0.44
    x0, x1, top = cx - w / 2, cx + w / 2, base - h
    s = []
    # pokrywa (odchylona do tyłu)
    lid_h = h * 0.78
    s.append(f'<path d="M{x0 + 8},{top - 4} L{x0 - 6},{top - lid_h} Q{cx},{top - lid_h - w * .16} {x1 + 6},{top - lid_h} '
             f'L{x1 - 8},{top - 4} Z" fill="url(#woodlid)" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>')
    s.append(f'<path d="M{x0 + 20},{top - 10} L{x0 + 10},{top - lid_h + 10} Q{cx},{top - lid_h - w * .12} {x1 - 10},{top - lid_h + 10} '
             f'L{x1 - 20},{top - 10} Z" fill="#4a2209" opacity=".75"/>')
    for fx in (0.2, 0.8):
        bx = x0 + w * fx
        s.append(f'<path d="M{bx - 13},{top - 4} L{bx - 16 + (fx - .5) * 30},{top - lid_h - 6 - (8 if fx < .5 else 8)} '
                 f'L{bx + 12 + (fx - .5) * 30},{top - lid_h - 8} L{bx + 13},{top - 4} Z" fill="url(#band)" stroke="{NAVY}" stroke-width="3.5"/>')
    # blask ze środka
    s.append(f'<ellipse cx="{cx}" cy="{top - 10}" rx="{w * .62:.1f}" ry="{w * .42:.1f}" fill="url(#glow)"/>')
    # kopiec monet
    heap = []
    for i in range(70):
        t = rnd.random()
        xx = cx + (t - .5) * w * 0.92
        hump = (1 - ((xx - cx) / (w * .5)) ** 2) * h * 0.55
        yy = top + 6 - rnd.random() * hump
        heap.append((yy, xx))
    for yy, xx in sorted(heap):
        s.append(coin_flat(xx, yy, rnd.uniform(16, 22), rnd.choice(["gold", "gold", "gold", "silver", "copper"])))
    # korpus
    s.append(f'<rect x="{x0}" y="{top}" width="{w}" height="{h}" rx="10" fill="url(#wood)" stroke="{NAVY}" stroke-width="5"/>')
    for k in range(1, 4):
        yy = top + h * k / 4
        s.append(f'<line x1="{x0 + 6}" y1="{yy:.1f}" x2="{x1 - 6}" y2="{yy:.1f}" stroke="#5e2c0f" stroke-width="2.2" opacity=".7"/>')
    s.append(f'<rect x="{x0 - 4}" y="{top - 4}" width="{w + 8}" height="{h * .2:.1f}" rx="6" fill="url(#band)" stroke="{NAVY}" stroke-width="4"/>')
    for fx in (0.2, 0.8):
        bx = x0 + w * fx
        s.append(f'<rect x="{bx - 14}" y="{top - 4}" width="28" height="{h + 8:.1f}" rx="5" fill="url(#band)" stroke="{NAVY}" stroke-width="4"/>')
        for yy in (top + h * .38, top + h * .82):
            s.append(f'<circle cx="{bx}" cy="{yy:.1f}" r="3.2" fill="#8a5a06"/>')
    # zamek
    s.append(f'<rect x="{cx - 26}" y="{top + h * .14:.1f}" width="52" height="58" rx="10" fill="url(#band)" stroke="{NAVY}" stroke-width="4"/>')
    s.append(f'<path d="M{cx},{top + h * .14 + 20:.1f} m-7,0 a7,7 0 1 1 14,0 l-4,20 h-6 Z" fill="{NAVY}"/>')
    # monety wysypane z przodu
    for i in range(9):
        xx = cx + (i - 4) * w * 0.12 + rnd.uniform(-8, 8)
        s.append(coin_flat(xx, base + 10 + rnd.uniform(0, 14), rnd.uniform(15, 21), rnd.choice(["gold", "silver", "copper", "gold"])))
    return "".join(s)


def magnifier(cx, cy, r, hx, hy, metal="silver", ink="#59636e"):
    a = math.atan2(hy - cy, hx - cx)
    sx, sy = cx + math.cos(a) * r * 1.05, cy + math.sin(a) * r * 1.05
    s = [f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{hx}" y2="{hy}" stroke="{NAVY}" stroke-width="34" stroke-linecap="round"/>',
         f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{hx}" y2="{hy}" stroke="{RED}" stroke-width="24" stroke-linecap="round"/>',
         f'<line x1="{sx + 6:.1f}" y1="{sy - 2:.1f}" x2="{hx - 4}" y2="{hy - 8}" stroke="#ff8f94" stroke-width="5" stroke-linecap="round"/>',
         f'<clipPath id="lensclip"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#dff6ff"/>',
         f'<g clip-path="url(#lensclip)">',
         coin_face(cx + r * .05, cy + r * .05, r * 0.86, metal, rot=-8),
         # powiększony znak mennicy i data
         f'<text x="{cx + r * .02:.1f}" y="{cy - r * .02:.1f}" text-anchor="middle" font-family="Lucky" font-size="{r * .30:.1f}" '
         f'fill="{ink}" transform="rotate(-8 {cx} {cy})">LIBERTY</text>',
         f'<text x="{cx + r * .05:.1f}" y="{cy + r * .38:.1f}" text-anchor="middle" font-family="Lucky" font-size="{r * .26:.1f}" '
         f'fill="{ink}" transform="rotate(-8 {cx} {cy})">1776 ~ 2026</text>',
         f'<circle cx="{cx + r * .36:.1f}" cy="{cy + r * .62:.1f}" r="{r * .15:.1f}" fill="none" stroke="{RED}" stroke-width="4"/>',
         f'<text x="{cx + r * .36:.1f}" y="{cy + r * .69:.1f}" text-anchor="middle" font-family="Lucky" font-size="{r * .2:.1f}" '
         f'fill="{NAVY}">D</text>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#lens)"/>',
         f'<path d="M{cx - r * .72:.1f},{cy - r * .2:.1f} A{r * .75:.1f},{r * .75:.1f} 0 0 1 {cx - r * .2:.1f},{cy - r * .72:.1f}" '
         f'fill="none" stroke="#fff" stroke-width="{r * .09:.1f}" stroke-linecap="round" opacity=".9"/>',
         '</g>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{NAVY}" stroke-width="22"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#band)" stroke-width="14"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r + 7}" fill="none" stroke="{NAVY}" stroke-width="2.5"/>']
    return "".join(s)


def spiral_coins(cx, cy, n, start, grow, turn, rnd):
    """Monety wylatujące ze skrzyni po spirali logarytmicznej (wzrost φ na ćwierć obrotu)."""
    out = []
    b = math.log(PHI) / (math.pi / 2)
    for i in range(n):
        th = turn + i * 0.62
        rr = start * math.exp(b * i * 0.62 * 0.62)
        x, y = cx + rr * math.cos(th), cy - abs(rr * math.sin(th)) * 0.9
        size = 9 + grow * i
        out.append((x, y, size))
    return out


def front(fx, spine_w, rnd):
    W, H = TRIM_W * 72 + 9, TRIM_H * 72 + 18
    x0 = fx                   # lewa krawędź przodu (bez spadu)
    cx = x0 + 306
    s = [f'<g>{rays(cx, 520, 28, 900, TEAL_A, TEAL_B, rot=-math.pi / 2)}</g>',
         f'<rect x="{x0 - 2}" y="0" width="{W + 4}" height="{H}" fill="url(#vig)"/>']
    # słoneczna poświata za skrzynią
    s.append(f'<circle cx="{cx - 20}" cy="560" r="300" fill="url(#glow)" opacity=".7"/>')
    # tytuł
    s.append(chunky("COIN", cx, 158, 150, SUN, depth=9, spacing=4))
    s.append(chunky("COLLECTING", cx, 262, 92, SUN, depth=7, spacing=1))
    s.append(ribbon(cx, 285, 360, 66, "TREASURE HUNT", 44))
    s.append(chunky("for Kids", cx, 418, 50, WHITE, depth=4, font="Baloo", sw=8))
    # skrzynia, monety w spirali, lupa
    base = 708
    s.append(chest(cx - 30, base, 300, rnd))
    # monety wyskakujące ze skrzyni – rozmiary rosną o φ, łuk spirali od środka skrzyni
    for (dx, y, r, m) in [(-150, 462, 9, "copper"), (-118, 440, 11, "gold"), (-70, 452, 14, "silver"),
                          (62, 446, 14, "gold"), (104, 462, 11, "copper"), (142, 446, 9, "gold")]:
        s.append(coin_face(cx + dx, y, r, m, rot=rnd.uniform(-30, 30)))
    s.append(magnifier(cx + 168, 586, 82, cx + 262, 744))
    # błyski
    for (dx, dy, sz) in [(-215, 480, 10), (-40, 470, 8), (20, 432, 10), (200, 470, 9), (-230, 520, 7), (250, 440, 7)]:
        s.append(sparkle(cx + dx, dy, sz))
    # odznaka „50 challenges”
    s.append(badge(x0 + 80, 412, 48, [("50", 29), ("CHALLENGES", 10.5), ("INSIDE!", 10.5)]))
    # pasek dolny
    s.append(f'<rect x="{x0 - 2}" y="{H - 58}" width="{W + 4}" height="58" fill="{NAVY}"/>')
    s.append(f'<rect x="{x0 - 2}" y="{H - 62}" width="{W + 4}" height="5" fill="{SUN}"/>')
    s.append(f'<text x="{cx}" y="{H - 26}" text-anchor="middle" font-family="BalooB" font-size="15.5" fill="{WHITE}" '
             f'letter-spacing="1.2">MINT MARKS  •  QUARTER CHECKLISTS  •  COIN LOG  •  NEW 2026 COINS</text>')
    return "".join(s)



# --- warianty (skill graphic-designer: 3 kierunki, 1 kolor dominujący + 1 akcent, max 2 kroje) -------------
SAFE = 36   # lewy margines tekstu od krawędzi cięcia (pt)


def x_mark(x, y, s, col=RED):
    return (f'<path d="M{x - s},{y - s * .8} L{x + s},{y + s * .8} M{x + s},{y - s * .8} L{x - s},{y + s * .8}" '
            f'stroke="{NAVY}" stroke-width="{s * .55:.1f}" stroke-linecap="round"/>'
            f'<path d="M{x - s},{y - s * .8} L{x + s},{y + s * .8} M{x + s},{y - s * .8} L{x - s},{y + s * .8}" '
            f'stroke="{col}" stroke-width="{s * .36:.1f}" stroke-linecap="round"/>')


def compass(cx, cy, r):
    s = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f8e9c4" stroke="{NAVY}" stroke-width="3"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r * .8:.1f}" fill="none" stroke="{NAVY}" stroke-width="1" stroke-dasharray="2 3"/>']
    for k in range(4):
        a = k * math.pi / 2
        tip = (cx + math.cos(a - math.pi / 2) * r * .95, cy + math.sin(a - math.pi / 2) * r * .95)
        l = (cx + math.cos(a - math.pi) * r * .18, cy + math.sin(a - math.pi) * r * .18)
        rr = (cx + math.cos(a) * r * .18, cy + math.sin(a) * r * .18)
        col = RED if k == 0 else NAVY
        s.append(f'<path d="M{tip[0]:.1f},{tip[1]:.1f} L{l[0]:.1f},{l[1]:.1f} L{cx},{cy} Z" fill="{col}"/>'
                 f'<path d="M{tip[0]:.1f},{tip[1]:.1f} L{rr[0]:.1f},{rr[1]:.1f} L{cx},{cy} Z" fill="{col}" opacity=".7"/>')
    s.append(f'<text x="{cx}" y="{cy - r - 6}" text-anchor="middle" font-family="Lucky" font-size="{r * .38:.1f}" fill="{NAVY}">N</text>')
    return "".join(s)


def front_map(fx, spine_w, rnd):
    W, H = TRIM_W * 72 + 9, TRIM_H * 72 + 18
    x0, xl = fx, fx + SAFE + 4
    s = [f'<rect x="{x0 - 2}" y="0" width="{W + 4}" height="{H}" fill="url(#parch)"/>']
    for k in range(0, int(W), 36):
        s.append(f'<line x1="{x0 + k}" y1="0" x2="{x0 + k}" y2="{H}" stroke="#c49a52" stroke-width=".7" opacity=".35"/>')
    for k in range(0, int(H), 36):
        s.append(f'<line x1="{x0}" y1="{k}" x2="{x0 + W}" y2="{k}" stroke="#c49a52" stroke-width=".7" opacity=".35"/>')
    s.append(f'<rect x="{x0 - 2}" y="0" width="{W + 4}" height="{H}" fill="url(#burn)"/>')
    s.append(chunky("COIN", xl, 160, 142, RED, depth=8, anchor="start", spacing=3, ext="#5a2a0a"))
    s.append(chunky("COLLECTING", xl, 252, 80, RED, depth=6, anchor="start", ext="#5a2a0a"))
    s.append(f'<text x="{xl + 2}" y="{312}" font-family="Lucky" font-size="46" fill="{NAVY}" letter-spacing="2">TREASURE HUNT</text>')
    s.append(f'<text x="{xl + 2}" y="{360}" font-family="Baloo" font-size="40" fill="{NAVY}">for Kids</text>')
    s.append(badge(x0 + 520, 118, 54, [("50", 31), ("CHALLENGES", 11), ("INSIDE!", 11)], fill=NAVY))
    # szlak skarbu
    path = (f"M{x0 + 70},{470} C{x0 + 170},{420} {x0 + 230},{520} {x0 + 170},{590} "
            f"S{x0 + 150},{730} {x0 + 230},{715} S{x0 + 290},{690} {x0 + 305},{700}")
    s.append(f'<path d="{path}" fill="none" stroke="{RED}" stroke-width="5" stroke-dasharray="10 9" stroke-linecap="round"/>')
    s.append(compass(x0 + 90, 600, 44))
    for (dx, y, r, m) in [(150, 448, 12, "gold"), (215, 525, 10, "copper"), (128, 672, 13, "silver"), (262, 668, 11, "gold")]:
        s.append(coin_face(x0 + dx, y, r, m, rot=rnd.uniform(-20, 20)))
    s.append(chest(x0 + 465, 715, 230, rnd))
    s.append(x_mark(x0 + 318, 706, 17))
    for (dx, dy, sz) in [(395, 470, 12), (545, 500, 9), (470, 445, 7)]:
        s.append(sparkle(x0 + dx, dy, sz, "#fff6c2"))
    s.append(f'<text x="{xl}" y="{H - 34}" font-family="BalooB" font-size="14" fill="{NAVY}" letter-spacing="1">'
             f'MINT MARKS  •  QUARTER CHECKLISTS  •  COIN LOG  •  NEW 2026 COINS</text>')
    return "".join(s)


def front_detective(fx, spine_w, rnd):
    W, H = TRIM_W * 72 + 9, TRIM_H * 72 + 18
    x0 = fx
    cx = x0 + 306
    s = [f'<rect x="{x0 - 2}" y="0" width="{W + 4}" height="{H}" fill="url(#night)"/>']
    for _ in range(46):
        s.append(sparkle(x0 + rnd.uniform(10, 610), rnd.uniform(20, 800), rnd.uniform(1.5, 4.5), "#cfe3ff"))
    s.append(f'<circle cx="{cx - 16}" cy="585" r="230" fill="url(#glow)" opacity=".45"/>')
    s.append(chunky("COIN", cx, 158, 146, SUN, depth=9, spacing=4))
    s.append(chunky("COLLECTING", cx, 250, 88, SUN, depth=7))
    s.append(f'<text x="{cx}" y="{306}" text-anchor="middle" font-family="Lucky" font-size="44" fill="{WHITE}" letter-spacing="3">TREASURE HUNT</text>')
    s.append(f'<text x="{cx}" y="{350}" text-anchor="middle" font-family="Baloo" font-size="36" fill="{SUN}">for Kids</text>')
    for (dx, y, r, m) in [(-232, 742, 22, "copper"), (-190, 768, 16, "silver"), (-262, 690, 13, "gold")]:
        s.append(coin_face(cx + dx, y, r, m, rot=rnd.uniform(-20, 20)))
    s.append(magnifier(cx - 16, 585, 160, cx + 238, 806, metal="gold", ink="#8a5a06"))
    s.append(badge(x0 + 74, 440, 50, [("50", 29), ("CHALLENGES", 10.5), ("INSIDE!", 10.5)]))
    return "".join(s)


def front_burst(fx, spine_w, rnd):
    W, H = TRIM_W * 72 + 9, TRIM_H * 72 + 18
    x0, xl = fx, fx + SAFE + 4
    s = [rays(x0 + 470, 700, 30, 1000, "#ffd23f", "#ffc21a", rot=-math.pi / 2)]
    s.append(chunky("COIN", xl, 160, 142, NAVY, depth=8, anchor="start", stroke=WHITE, spacing=3, ext="#c98a00"))
    s.append(chunky("COLLECTING", xl, 252, 80, NAVY, depth=6, anchor="start", stroke=WHITE, ext="#c98a00"))
    s.append(f'<rect x="{xl - 4}" y="{272}" width="{372}" height="{58}" rx="14" fill="{NAVY}"/>')
    s.append(f'<text x="{xl + 14}" y="{316}" font-family="Lucky" font-size="42" fill="{WHITE}" letter-spacing="2">TREASURE HUNT</text>')
    s.append(f'<text x="{xl + 2}" y="{378}" font-family="Baloo" font-size="40" fill="{NAVY}">for Kids</text>')
    s.append(badge(x0 + 522, 118, 54, [("50", 31), ("CHALLENGES", 11), ("INSIDE!", 11)], fill=NAVY))
    # fontanna monet (spirala) i wielka moneta
    for (dx, y, r, m) in [(120, 470, 11, "copper"), (178, 432, 14, "gold"), (250, 418, 17, "silver"),
                          (312, 450, 13, "gold"), (84, 532, 9, "gold"), (360, 405, 10, "copper")]:
        s.append(coin_face(x0 + dx, y, r, m, rot=rnd.uniform(-25, 25)))
    gx, gy, gr = x0 + 450, 720, 250
    s.append(coin_face(gx, gy, gr, "silver", rot=-12))
    s.append(f'<text x="{gx - 30}" y="{gy - 70}" text-anchor="middle" font-family="Lucky" font-size="58" fill="#59636e" '
             f'transform="rotate(-12 {gx} {gy})">LIBERTY</text>')
    s.append(f'<text x="{gx - 20}" y="{gy + 8}" text-anchor="middle" font-family="Lucky" font-size="44" fill="#59636e" '
             f'transform="rotate(-12 {gx} {gy})">1776 ~ 2026</text>')
    for (dx, dy, sz) in [(430, 440, 12), (520, 470, 8), (60, 450, 8)]:
        s.append(sparkle(x0 + dx, dy, sz))
    for i, t in enumerate(["MINT MARKS", "CHECKLISTS", "COIN LOG"]):
        s.append(f'<text x="{xl}" y="{H - 72 + i * 19}" font-family="BalooB" font-size="15" fill="{NAVY}" letter-spacing="1">• {t}</text>')
    return "".join(s)


MAIN = "detective"   # wybór Roberta 30.11 – okładka do KDP
FRONTS = {"sunburst": front, "map": front_map, "detective": front_detective, "burst": front_burst}
BACKS = {
    "sunburst": {"bg": lambda W, H, cx: rays(cx, 120, 28, 900, "#1aa0b4", "#14879c", rot=-math.pi / 2)
                 + f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#vig)"/>', "h1": SUN, "h2": WHITE},
    "map": {"bg": lambda W, H, cx: f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#parch)"/>'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#burn)"/>', "h1": RED, "h2": NAVY,
            "ext": "#5a2a0a", "foot": NAVY},
    "detective": {"bg": lambda W, H, cx: f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#night)"/>',
                  "h1": SUN, "h2": WHITE},
    "burst": {"bg": lambda W, H, cx: rays(cx, 120, 30, 1000, "#ffd23f", "#ffc21a", rot=-math.pi / 2),
              "h1": NAVY, "h2": WHITE, "ext": "#c98a00", "foot": NAVY},
}

BLURB = ("Pocket change is full of hidden treasure: silver dimes, wheat pennies, rare W quarters and the brand-new "
         "1776 ~ 2026 coins. This book turns young collectors into real coin detectives!")
BULLETS = ["50 coin hunt challenges with stars, ranks and a certificate",
           "Parts of a coin, mint marks, coin condition and coin care",
           "State, national park, American Women and 2026 quarter checklists",
           "Penny year hunt, special coins and a treasure spotter's guide",
           "Coin finds log, Star Find pages for rubbings and a trade log"]


def wrap_svg(text, max_chars):
    out, line = [], ""
    for w in text.split():
        if len(line) + len(w) + 1 > max_chars:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line]


def back(rnd, v="sunburst"):
    W, H = TRIM_W * 72 + 9, TRIM_H * 72 + 18
    cx = 9 + 306
    pal = BACKS[v]
    s = [pal["bg"](W, H, cx)]
    s.append(chunky("Every coin has a story.", cx, 112, 38, pal["h1"], depth=4, font="Lucky", sw=6, ext=pal.get("ext")))
    s.append(chunky("Go find it!", cx, 160, 38, pal["h2"], depth=4, font="Lucky", sw=6, ext=pal.get("ext")))
    # panel
    px, py, pw, ph = 9 + 45, 195, 522, 440
    s.append(f'<rect x="{px + 5}" y="{py + 8}" width="{pw}" height="{ph}" rx="26" fill="{NAVY2}" opacity=".55"/>')
    s.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="26" fill="{WHITE}" stroke="{NAVY}" stroke-width="5"/>')
    y = py + 44
    for ln in wrap_svg(BLURB, 52):
        s.append(f'<text x="{px + 30}" y="{y}" font-family="Baloo" font-size="17" fill="{NAVY}">{ln}</text>')
        y += 24
    y += 14
    s.append(f'<text x="{px + 30}" y="{y}" font-family="Lucky" font-size="22" fill="{RED}" letter-spacing="1.5">INSIDE YOU WILL FIND</text>')
    y += 34
    for b in BULLETS:
        s.append(coin_face(px + 42, y - 6, 10, "gold"))
        lines = wrap_svg(b, 50)
        for ln in lines:
            s.append(f'<text x="{px + 62}" y="{y}" font-family="BalooB" font-size="15.5" fill="{NAVY}">{ln}</text>')
            y += 21
        y += 9
    # monety dekoracyjne na dole
    for i, (dx, r, m) in enumerate([(-215, 30, "gold"), (-160, 22, "silver"), (-118, 17, "copper")]):
        s.append(coin_face(cx + dx, 712, r, m, rot=rnd.uniform(-20, 20)))
    s.append(f'<text x="{9 + 54}" y="{H - 40}" font-family="Baloo" font-size="11" fill="{pal.get("foot", WHITE)}" opacity=".85">'
             f'8.5 × 11 in  •  for young coin collectors ages 8-12</text>')
    return "".join(s)


def svg(pages, seed, variant="sunburst"):
    spine = pages * 0.002252
    full_w = (BLEED + TRIM_W + spine + TRIM_W + BLEED) * 72
    full_h = (TRIM_H + 2 * BLEED) * 72
    fx = (BLEED + TRIM_W + spine) * 72
    rnd = random.Random(seed)
    fonts = "".join(f'@font-face{{font-family:"{n}";src:url("{(FONTS / f).as_uri()}")}}'
                    for n, f in [("Lucky", "LuckiestGuy-Regular.ttf"), ("Baloo", "Baloo2-ExtraBold.ttf"),
                                 ("BalooB", "Baloo2-Bold.ttf")])
    body = [defs(),
            f'<clipPath id="cback"><rect x="0" y="0" width="{fx - spine * 72:.2f}" height="{full_h}"/></clipPath>',
            f'<clipPath id="cfront"><rect x="{fx:.2f}" y="0" width="{full_w - fx:.2f}" height="{full_h}"/></clipPath>',
            f'<g clip-path="url(#cback)">{back(rnd, variant)}</g>',
            f'<rect x="{fx - spine * 72:.2f}" y="0" width="{spine * 72:.2f}" height="{full_h}" fill="{NAVY}"/>',
            f'<g clip-path="url(#cfront)">{FRONTS[variant](fx, spine * 72, rnd)}</g>']
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {full_w:.2f} {full_h:.2f}" '
           f'width="{full_w:.2f}" height="{full_h:.2f}"><style>{fonts}</style>{"".join(body)}</svg>')
    return doc, full_w, full_h, fx


def render(doc, w_pt, h_pt, out_png):
    scale = DPI / 72
    html = (f'<!DOCTYPE html><html><body style="margin:0">{doc}</body></html>')
    tmp = out_png.with_suffix(".html")
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": round(w_pt), "height": round(h_pt)}, device_scale_factor=scale)
        pg.goto(tmp.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.locator("svg").screenshot(path=str(out_png))
        br.close()
    tmp.unlink()


def build(pages, seed, out, preview, variant="sunburst"):
    doc, w, h, fx = svg(pages, seed, variant)
    png = out.with_name(out.stem + "_art.png")
    render(doc, w, h, png)
    jpg = png.with_suffix(".jpg")
    Image.open(png).convert("RGB").save(jpg, quality=95, subsampling=0, dpi=(DPI, DPI))
    png.unlink()
    c = canvas.Canvas(str(out), pagesize=(w, h))
    c.setTitle("Coin Collecting Treasure Hunt for Kids – cover")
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
    print(f"{out}  {w / 72:.4f} × {h / 72:.2f} in")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=104)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--variant", default=MAIN, choices=sorted(FRONTS))
    a = ap.parse_args()
    o = BOOK / "output"
    if a.variant == MAIN:
        build(a.pages, a.seed, o / "coin-hunt-log-book_8.5x11_cover.pdf", o / "coin-hunt-log-book_8.5x11_cover_preview.png",
              a.variant)
    else:   # warianty do porównania – nie nadpisują okładki do KDP
        v = o / "variants"
        v.mkdir(parents=True, exist_ok=True)
        build(a.pages, a.seed, v / f"cover_{a.variant}.pdf", v / f"cover_{a.variant}_preview.png", a.variant)


if __name__ == "__main__":
    main()
