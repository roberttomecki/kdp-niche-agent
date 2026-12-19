#!/usr/bin/env python3
"""Piny Pinterest 1000×1500 dla serii „Cozy Dot by Letter” (tom 1 – dodatkowe, tom 2 Valentine's – komplet).

  python books/dot-by-letter/marketing/make_pins.py

Tom 1 ma już piny 1–3 (make_marketing.py); tu dochodzą pin 4 (zima) i 5 (twarda oprawa na prezent).
Tom 2: piny 1–5 → books/dot-by-letter-valentines/output/marketing/. Tytuły, opisy i plan: marketing/PINTEREST.md.
"""
from pathlib import Path

from PIL import Image

import make_marketing as mm      # canvas, pic, arrow, on_black + ścieżki tomu 1
import make_cover
from aplus_kit import book_mockup, bullets, font, front_cover, page_img, shadow_paste, spread

V1 = mm.BOOK
V2 = V1.parent / "dot-by-letter-valentines"
RED, PINK, YELLOW, INK, SUB = (230, 57, 70), mm.PINK, mm.YELLOW, mm.INK, mm.SUB


def title(d, lines, colors, y=60, size=74):
    for i, ln in enumerate(lines):
        d.text((500, y + i * (size + 14)), ln, font=font("ExtraBold", size), fill=colors[i], anchor="ma")


def grid(im, names, y0, cell=330, row=360):
    for k, name in enumerate(names):
        p = mm.pic(name, cell)
        if p.width > 300:            # szerokie obrazki – dopasuj do kolumny
            p = p.resize((300, round(p.height * 300 / p.width)), Image.LANCZOS)
        cx, cy = 180 + (k % 3) * 320, y0 + (k // 3) * row + (cell - p.height) // 2
        im.paste(p, (cx - p.width // 2, cy), p)


def footer(d, text, y=1410):
    d.text((500, y), text, font=font("Bold", 36), fill=SUB, anchor="ma")


def save(im, out, name):
    out.mkdir(parents=True, exist_ok=True)
    assert im.size == (1000, 1500)
    im.save(out / name, quality=92)
    print(out / name)


def volume1(cover_pb, cover_hc):
    out = V1 / "output" / "marketing"
    make_cover.ART = V1 / "art" / "src"

    # pin 4: zimowa galeria (sezon grudzień–luty, bez świąt)
    im, d = mm.canvas(1000, 1500)
    title(d, ["Cozy winter pictures", "to color dot by dot"], [INK, mm.TURQ], size=68)
    grid(im, ["a_snowman_with_a_scarf", "a_snow_globe_with_a_little_house", "a_pair_of_mittens",
              "a_penguin_wearing_a_hat", "a_cottage_with_a_smoking_chimney", "a_cup_of_tea_with_a_candy_cane",
              "a_fireplace_with_a_crackling_fire", "a_cozy_knitted_sweater", "a_bear_holding_a_mug"], 300)
    footer(d, "Cozy Dot by Letter – Coloring Book for Adults")
    save(im, out, "pin_4_winter_1000x1500.jpg")

    # pin 5: twarda oprawa – prezent
    im, d = mm.canvas(1000, 1500)
    title(d, ["A cozy gift", "for coloring lovers"], [INK, YELLOW])
    m = book_mockup(cover_hc, 860)
    shadow_paste(im, m, ((1000 - m.width) // 2, 290), blur=30, opacity=220, rgb=(0, 0, 0))
    bullets(d, 120, 1210, ["Now in hardcover – 50 hidden pictures", "Bright colors glow on black pages"],
            font("Bold", 42), INK, YELLOW, 800, 54, gap=18)
    save(im, out, "pin_5_hardcover-gift_1000x1500.jpg")


def volume2(cover2, cover1):
    out = V2 / "output" / "marketing"
    make_cover.ART = V2 / "art" / "src"
    interior = V2 / "output" / "dot-by-letter-valentines_8.5x11_interior.pdf"
    key1, page1 = page_img(interior, 6), page_img(interior, 7)
    gallery = ["two_kittens_sharing_a_heart", "a_fox_holding_a_red_rose", "a_box_of_heart_shaped_chocolates",
               "a_penguin_couple_holding_hands", "a_heart_shaped_hot_air_balloon", "a_cupcake_with_a_heart_on_top",
               "a_pair_of_lovebirds_on_a_branch", "a_bouquet_of_red_roses", "a_hedgehog_hugging_a_heart"]

    # pin 1: przed → po
    im, d = mm.canvas(1000, 1500)
    title(d, ["Color the dots…", "find the Valentine!"], [INK, PINK])
    hero = "a_teddy_bear_holding_a_big_red_heart"
    b, a = mm.pic(hero, 560, reveal=-1), mm.pic(hero, 560)
    s = min(1.0, 420 / b.width)      # dwa obrazki + strzałka w 1000 px
    if s < 1:
        b, a = (x.resize((round(x.width * s), round(x.height * s)), Image.LANCZOS) for x in (b, a))
    im.paste(b, (250 - b.width // 2 + 10, 330 + (560 - b.height) // 2), b)
    im.paste(a, (750 - a.width // 2 - 10, 330 + (560 - a.height) // 2), a)
    mm.arrow(d, 440, 610, 560, PINK)
    c = book_mockup(cover2, 440)
    shadow_paste(im, c, ((1000 - c.width) // 2, 990), opacity=200, rgb=(0, 0, 0))
    save(im, out, "pin_1_before-after_1000x1500.jpg")

    # pin 2: zajrzyj do środka
    im, d = mm.canvas(1000, 1500)
    title(d, ["Look inside", "Valentine's Edition"], [INK, PINK])
    sp = spread(key1, page1, 560)
    sp = sp.resize((920, round(sp.height * 920 / sp.width)), Image.LANCZOS)
    shadow_paste(im, sp, (40, 300), opacity=200, rgb=(70, 70, 70))
    bullets(d, 90, 300 + sp.height + 70, ["50 Valentine hidden pictures on black pages",
                                         "Key on the facing page, one picture per sheet",
                                         "Same letter = same color in the whole book"],
            font("Bold", 40), INK, PINK, 840, 52, gap=22)
    save(im, out, "pin_2_look-inside_1000x1500.jpg")

    # pin 3: galeria 3×3
    im, d = mm.canvas(1000, 1500)
    title(d, ["50 Valentine pictures", "to color dot by dot"], [INK, PINK], size=68)
    grid(im, gallery, 300)
    footer(d, "Cozy Dot by Letter: Valentine's Edition")
    save(im, out, "pin_3_gallery_1000x1500.jpg")

    # pin 4: prezent na walentynki
    im, d = mm.canvas(1000, 1500)
    title(d, ["Valentine's gift idea", "for coloring lovers"], [PINK, INK], size=68)
    m = book_mockup(cover2, 820)
    shadow_paste(im, m, ((1000 - m.width) // 2, 280), blur=30, opacity=220, rgb=(0, 0, 0))
    for k, name in enumerate(["a_puppy_holding_a_heart_balloon", "a_strawberry_dipped_in_chocolate",
                              "a_koala_hugging_a_heart"]):
        p = mm.pic(name, 250)
        if p.width > 280:
            p = p.resize((280, round(p.height * 280 / p.width)), Image.LANCZOS)
        im.paste(p, (180 + k * 320 - p.width // 2, 1150 + (250 - p.height) // 2), p)
    save(im, out, "pin_4_gift_1000x1500.jpg")

    # pin 5: seria – oba tomy
    im, d = mm.canvas(1000, 1500)
    title(d, ["Cozy Dot by Letter", "the coloring series"], [INK, YELLOW], size=70)
    c1, c2 = book_mockup(cover1, 600), book_mockup(cover2, 600)
    shadow_paste(im, c1, (40, 330), blur=26, opacity=220, rgb=(0, 0, 0))
    shadow_paste(im, c2, (960 - c2.width, 430), blur=26, opacity=220, rgb=(0, 0, 0))
    d.text((40 + c1.width // 2, 950), "Vol. 1 – Cozy", font=font("Bold", 38), fill=SUB, anchor="ma")
    d.text((960 - c2.width // 2, 1050), "Vol. 2 – Valentine's", font=font("Bold", 38), fill=PINK, anchor="ma")
    bullets(d, 120, 1160, ["50 hidden pictures in every book", "Same color key – your markers fit both"],
            font("Bold", 42), INK, YELLOW, 800, 54, gap=18)
    save(im, out, "pin_5_series_1000x1500.jpg")


def main():
    cover1 = front_cover(mm.COVER, 8.5, 11)
    cover1_hc = Image.open(V1 / "output" / "dot-by-letter_8.25x11_hardcover_cover_front.png").convert("RGB")
    cover2 = front_cover(V2 / "output" / "dot-by-letter-valentines_8.5x11_cover.pdf", 8.5, 11)
    volume1(cover1, cover1_hc)
    volume2(cover2, cover1)


if __name__ == "__main__":
    main()
