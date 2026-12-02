#!/usr/bin/env python3
"""Grafiki A+ Content, mockupy i piny dla „Cozy Dot by Letter” → output/marketing/.

  python books/dot-by-letter/marketing/make_marketing.py

Ten sam zestaw co przy poprzednich książkach (tools/aplus_kit.py): nagłówek 1940×1200, 3 kwadraty 1200,
baner 1940×600, mockup okładki 2000, mockup rozkładówki 2400×1600, 3 piny 1000×1500.
Główny argument: „przed i po” – białe kropki z literami → kolorowy obrazek na czarnym tle.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
sys.path[:0] = [str(BOOK.parent.parent / "tools"), str(BOOK), str(BOOK / "cover")]
from aplus_kit import book_mockup, bullets, font, front_cover, page_img, shadow_paste, spread, wrap  # noqa: E402
from make_cover import dot_picture  # noqa: E402
from make_dots import PALETTE  # noqa: E402

OUT = BOOK / "output" / "marketing"
INTERIOR = BOOK / "output" / "dot-by-letter_8.5x11_interior.pdf"
COVER = BOOK / "output" / "dot-by-letter_8.5x11_cover.pdf"
BG, INK, SUB = (12, 12, 14), "white", (190, 190, 196)
YELLOW, TURQ, PINK = PALETTE["Yellow"], PALETTE["Turquoise"], PALETTE["Pink"]
GALLERY = ["a_bunny_with_a_carrot", "a_red_panda", "a_gingerbread_house", "a_mushroom_house",
           "a_penguin_wearing_a_hat", "a_hot_air_balloon", "a_hedgehog_holding_an_apple", "a_fox_curled_up_sleeping",
           "an_owl_on_a_branch", "a_snowman_with_a_scarf", "a_cupcake_with_sprinkles", "a_sloth_hanging_on_a_branch"]


def canvas(w, h):
    im = Image.new("RGB", (w, h), BG)
    return im, ImageDraw.Draw(im)


def pic(name, height_px, reveal=1.0):
    """Obrazek z kropek o zadanej wysokości (px); reveal<1 – część kropek białych z literami."""
    im = dot_picture(name, 4.0, reveal)
    return im.resize((round(im.width * height_px / im.height), height_px), Image.LANCZOS)


def on_black(img):
    """Obrazek RGBA z kropek na czarnej „kartce” (jak strona w książce)."""
    card = Image.new("RGB", (img.width + 60, img.height + 60), (0, 0, 0))
    card.paste(img, (30, 30), img)
    return card


def arrow(d, x0, y, x1, col):
    d.line((x0, y, x1 - 30, y), fill=col, width=14)
    d.polygon([(x1, y), (x1 - 46, y - 32), (x1 - 46, y + 32)], fill=col)


def band(im, title, sub, accent):
    """Pas z podpisem na dole kwadratu A+."""
    d = ImageDraw.Draw(im)
    h = 330
    d.rectangle((0, im.height - h, im.width, im.height), fill=(24, 24, 28))
    d.rectangle((0, im.height - h, im.width, im.height - h + 10), fill=accent)
    d.text((60, im.height - h + 48), title, font=font("ExtraBold", 64), fill=INK)
    y = im.height - h + 140
    for ln in wrap(d, sub, font("Regular", 36), im.width - 120):
        d.text((60, y), ln, font=font("Regular", 36), fill=SUB)
        y += 48


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cover = front_cover(COVER, 8.5, 11)
    key1, page1 = page_img(INTERIOR, 6), page_img(INTERIOR, 7)
    master = page_img(INTERIOR, 4)
    hero = "a_bunny_with_a_carrot"

    # 1. nagłówek A+ 1940×1200: okładka + przed → po
    im, d = canvas(1940, 1200)
    shadow_paste(im, book_mockup(cover, 1000), (90, 100), opacity=200, rgb=(0, 0, 0))
    d.text((900, 110), "Watch cozy pictures", font=font("ExtraBold", 76), fill=INK)
    d.text((900, 200), "appear, dot by dot!", font=font("ExtraBold", 76), fill=YELLOW)
    h = 560
    w = pic(hero, h).width
    h = min(h, round(h * 340 / w))        # karta (obrazek + 60 px) ≤ 400 px: dwie karty i strzałka mieszczą się w 1000 px
    before, after = on_black(pic(hero, h, reveal=-1)), on_black(pic(hero, h))
    shadow_paste(im, before, (900, 380), opacity=160, rgb=(60, 60, 60))
    arrow(d, 900 + before.width + 25, 380 + before.height // 2, 900 + before.width + 165, YELLOW)
    shadow_paste(im, after, (900 + before.width + 190, 380), opacity=160, rgb=(60, 60, 60))
    d.text((900, 1050), "Color each letter – a hidden picture comes to life", font=font("Bold", 38), fill=SUB)
    assert 900 + 2 * before.width + 190 <= 1900, "nagłówek: obrazki wychodzą poza kadr"
    im.save(OUT / "aplus_1_header_1940x1200.jpg", quality=92)

    # 2a. kwadrat: przed / po na jednym obrazku
    im, d = canvas(1200, 1200)
    half = pic("a_hot_air_balloon", 780, reveal=0.5)
    im.paste(half, ((1200 - half.width) // 2, 50), half)
    band(im, "Before & after", "White dots with letters become a glowing picture. The background stays black – "
                               "you only color the picture.", YELLOW)
    im.save(OUT / "aplus_2a_square_before-after_1200.jpg", quality=92)

    # 2b. kwadrat: rozkładówka – klucz po lewej, obrazek po prawej
    im, d = canvas(1200, 1200)
    sp = spread(key1, page1, 740)
    sp = sp.resize((1100, round(sp.height * 1100 / sp.width)), Image.LANCZOS)
    shadow_paste(im, sp, (50, 90), opacity=200, rgb=(70, 70, 70))
    band(im, "Key on the facing page", "One picture per sheet. Marker bleed-through only touches the key page – "
                                       "never another picture.", TURQ)
    im.save(OUT / "aplus_2b_square_layout_1200.jpg", quality=92)

    # 2c. kwadrat: stałe litery – główny klucz kolorów
    im, d = canvas(1200, 1200)
    mk = master.crop((0, round(master.height * 0.06), master.width, round(master.height * 0.62)))
    mk = mk.resize((1000, round(mk.height * 1000 / mk.width)), Image.LANCZOS)
    shadow_paste(im, mk.crop((0, 0, mk.width, min(mk.height, 800))), (100, 40), opacity=200, rgb=(70, 70, 70))
    band(im, "Same letter, same color", "A = Red in every picture. Set up your markers once with the Color Key "
                                        "and test page, then just color.", PINK)
    im.save(OUT / "aplus_2c_square_color-key_1200.jpg", quality=92)

    # 3. baner 1940×600: galeria obrazków
    im, d = canvas(1940, 600)
    d.text((70, 170), "50 cozy", font=font("ExtraBold", 92), fill=INK)
    d.text((70, 280), "hidden pictures", font=font("ExtraBold", 64), fill=YELLOW)
    d.text((70, 380), "animals · treats · autumn · winter", font=font("Regular", 34), fill=SUB)
    x = 720
    for name in GALLERY:
        p = pic(name, 500)
        if x + p.width > 1900:      # tylko obrazki, które mieszczą się w całości
            break
        im.paste(p, (x, 50), p)
        x += p.width + 18
    im.save(OUT / "aplus_3_banner_1940x600.jpg", quality=92)

    # mockup okładki 2000×2000
    im, d = canvas(2000, 2000)
    m = book_mockup(cover, 1700)
    shadow_paste(im, m, ((2000 - m.width) // 2, 150), blur=40, offset=(24, 30), opacity=220, rgb=(0, 0, 0))
    im.save(OUT / "mockup_cover_2000.jpg", quality=92)

    # mockup rozkładówki 2400×1600
    im, d = canvas(2400, 1600)
    sp = spread(key1, page1, 1440)
    shadow_paste(im, sp, ((2400 - sp.width) // 2, 80), blur=40, opacity=200, rgb=(70, 70, 70))
    im.save(OUT / "mockup_spread_2400x1600.jpg", quality=92)

    # piny 1000×1500
    def pin_title(d, lines, y=60, size=74):
        for i, ln in enumerate(lines):
            d.text((500, y + i * (size + 14)), ln, font=font("ExtraBold", size), fill=YELLOW if i else INK, anchor="ma")

    # pin 1: przed → po
    im, d = canvas(1000, 1500)
    pin_title(d, ["Color the dots…", "find the picture!"])
    b, a = pic("a_penguin_wearing_a_hat", 560, reveal=-1), pic("a_penguin_wearing_a_hat", 560)
    im.paste(b, (250 - b.width // 2 + 10, 330), b)
    im.paste(a, (750 - a.width // 2 - 10, 330), a)
    arrow(d, 440, 610, 560, YELLOW)
    c = book_mockup(cover, 440)
    shadow_paste(im, c, ((1000 - c.width) // 2, 990), opacity=200, rgb=(0, 0, 0))
    im.save(OUT / "pin_1_before-after_1000x1500.jpg", quality=92)

    # pin 2: zajrzyj do środka
    im, d = canvas(1000, 1500)
    pin_title(d, ["Look inside", "Cozy Dot by Letter"])
    sp = spread(key1, page1, 560)
    sp = sp.resize((920, round(sp.height * 920 / sp.width)), Image.LANCZOS)
    shadow_paste(im, sp, (40, 300), opacity=200, rgb=(70, 70, 70))
    bullets(d, 90, 300 + sp.height + 70, ["50 cozy hidden pictures on black backgrounds",
                                         "Key on the facing page, one picture per sheet",
                                         "Same letter = same color in the whole book"],
            font("Bold", 40), INK, YELLOW, 840, 52, gap=22)
    im.save(OUT / "pin_2_look-inside_1000x1500.jpg", quality=92)

    # pin 3: galeria 3×3
    im, d = canvas(1000, 1500)
    pin_title(d, ["50 cozy pictures", "to color dot by dot"], size=68)
    for k, name in enumerate(GALLERY[3:12]):
        p = pic(name, 330)
        cx, cy = 180 + (k % 3) * 320, 300 + (k // 3) * 360
        im.paste(p, (cx - p.width // 2, cy), p)
    d.text((500, 1400), "Cozy Dot by Letter – Coloring Book for Adults", font=font("Bold", 36), fill=SUB, anchor="ma")
    im.save(OUT / "pin_3_gallery_1000x1500.jpg", quality=92)

    for f in sorted(OUT.glob("*.jpg")):
        print(f.relative_to(BOOK), Image.open(f).size)


if __name__ == "__main__":
    main()
