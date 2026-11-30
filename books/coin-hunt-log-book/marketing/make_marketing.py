#!/usr/bin/env python3
"""Pakiet marketingowy „Coin Collecting Treasure Hunt for Kids”.

Użycie:  python marketing/make_marketing.py   (po make_interior.py i cover/make_cover.py)

output/marketing/
  aplus_1_header_1940x1200.jpg     – A+ Standard Image Header With Text
  aplus_2a/2b/2c_square_1200.jpg   – A+ Standard Three Images & Text
  aplus_3_banner_1940x600.jpg      – A+ Standard Image & Dark Text Overlay
  mockup_cover_2000.jpg, mockup_spread_2400x1600.jpg
  pin_1/2/3_1000x1500.jpg          – Pinterest
Tła: ta sama sztuka Golden Hoard (inne seedy). Pomocnicze funkcje mockupów z marketingu książki 4.
"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
ROOT = BOOK.parent.parent
sys.path.insert(0, str(BOOK / "cover"))
from make_cover_golden import render_many  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "gs_mk", ROOT / "books" / "crochet-pattern-notebook" / "marketing" / "make_marketing.py")
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)
page_img, book_mockup, paste_rgba_shadow, spread, shadow_paste, text_block, wrap = (
    gs.page_img, gs.book_mockup, gs.paste_rgba_shadow, gs.spread, gs.shadow_paste, gs.text_block, gs.wrap)

OUT = BOOK / "output" / "marketing"
INTERIOR = BOOK / "output" / "coin-hunt-log-book_8.5x11_interior.pdf"
COVER = BOOK / "output" / "coin-hunt-log-book_8.5x11_cover.pdf"
PAGES = 104
NAVY, CREAM, COPPER, GOLD, MUTED, LIGHT = "#0f2238", "#f7eedd", "#c8692f", "#e0aa34", "#4a5d73", "#d9e2ec"


def font(name, size):
    p = {"Fraunces-ExtraBold": "series/golden-stitch/fonts/Fraunces-ExtraBold.ttf",
         "Fraunces-SemiBold": "series/golden-stitch/fonts/Fraunces-SemiBold.ttf",
         "Jost-Regular": "series/golden-stitch/fonts/Jost-Regular.ttf",
         "Jost-Bold": "series/golden-stitch/fonts/Jost-Bold.ttf"}[name]
    return ImageFont.truetype(str(ROOT / p), size)


def front_cover(dpi=200):
    im = page_img(COVER, 1, dpi)
    x0 = round((0.125 + 8.5 + PAGES * 0.002252) * dpi)
    return im.crop((x0, round(0.125 * dpi), x0 + round(8.5 * dpi), round(11.125 * dpi)))


def reeded(d, x0, x1, y, col, h=8):
    d.line((x0, y, x1, y), fill=col, width=3)
    x = x0
    while x <= x1:
        d.line((x, y - h, x, y + h), fill=col, width=2)
        x += 8


def caption_card(im, title, sub, size=1200):
    band_h = round(size / 1.618 ** 2 * 0.9)
    d = ImageDraw.Draw(im)
    d.rectangle((0, size - band_h, size, size), fill=CREAM)
    reeded(d, 0, size, size - band_h, COPPER)
    ft, fs = font("Fraunces-ExtraBold", 66), font("Jost-Regular", 34)
    d.text((60, size - band_h + 52), title, font=ft, fill=NAVY)
    text_block(d, 60, size - band_h + 140, wrap(d, sub, fs, size - 120), fs, MUTED, 46)
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    art = OUT / "art"
    art.mkdir(exist_ok=True)
    base = {"armsF": 13, "jitter": 0.15, "grain": 1.0, "unitPx": 200, "ground": NAVY, "glow": "#21507a", "scale": 1.55}
    jobs = [
        (dict(base, seed=21, W=1940, H=1200, cx=1500, cy=470, count=380, spacing=58), art / "hdr.png"),
        (dict(base, seed=22, W=1200, H=1200, cx=960, cy=120, count=380, spacing=62), art / "sq.png"),
        (dict(base, seed=23, W=1940, H=600, cx=1960, cy=300, count=330, spacing=52), art / "ban.png"),
        (dict(base, seed=24, W=1000, H=1500, cx=760, cy=300, count=380, spacing=50), art / "pin1.png"),
        (dict(base, seed=25, W=1000, H=1500, cx=180, cy=1320, count=380, spacing=50), art / "pin2.png"),
        (dict(base, seed=26, W=1000, H=1500, cx=880, cy=120, count=380, spacing=50), art / "pin3.png"),
        (dict(base, seed=27, W=2400, H=1600, cx=2050, cy=1350, count=520, spacing=66), art / "spr.png"),
        (dict(base, seed=28, W=2000, H=2000, cx=1500, cy=520, count=520, spacing=70), art / "mock.png"),
    ]
    render_many(jobs)
    A = {p.stem: Image.open(p).convert("RGB") for _, p in jobs}
    cover = front_cover()
    parts, mints = page_img(INTERIOR, 3), page_img(INTERIOR, 4)
    ch1, ch2 = page_img(INTERIOR, 11), page_img(INTERIOR, 12)
    states, star = page_img(INTERIOR, 36), page_img(INTERIOR, 77)

    # --- A+ 1: nagłówek -------------------------------------------------------------------
    im = A["hdr"].copy().convert("RGBA")
    mk = book_mockup(cover, 1000)
    x = 110 + mk.width + 110
    panel = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((x - 50, 170, 1880, 1040), 26, fill=(15, 34, 56, 230))
    im = Image.alpha_composite(im, panel).convert("RGB")
    paste_rgba_shadow(im, mk, (110, 100))
    d = ImageDraw.Draw(im)
    d.text((x, 205), "FOR YOUNG COIN COLLECTORS", font=font("Jost-Bold", 28), fill=GOLD)
    y = text_block(d, x, 270, ["Every coin", "has a story.", "Go find it!"], font("Fraunces-SemiBold", 76), CREAM, 90)
    y += 30
    for ln in ["50 pocket-change challenges", "Quarter & penny checklists", "Mint marks, condition & coin care"]:
        d.ellipse((x, y + 14, x + 16, y + 30), fill=GOLD)
        d.text((x + 34, y), ln, font=font("Jost-Regular", 34), fill=LIGHT)
        y += 54
    im.save(OUT / "aplus_1_header_1940x1200.jpg", quality=92)

    # --- A+ 2: trzy kwadraty --------------------------------------------------------------
    def square(page, box, title, sub, name):
        im = A["sq"].copy()
        pg = page.crop(box)
        pg = pg.resize((980, round(pg.height * 980 / pg.width)), Image.LANCZOS)
        avail = 1200 - round(1200 / 1.618 ** 2 * 0.9) - 60
        if pg.height > avail:
            pg = pg.crop((0, 0, pg.width, avail))
        shadow_paste(im, pg, (110, 60))
        caption_card(im, title, sub).save(OUT / name, quality=92)

    W1, H1 = ch1.size
    square(ch1, (40, 40, W1 - 40, int(H1 * 0.52)), "50 challenges",
           "Earn stars, climb the ranks and become a Master Coin Hunter.", "aplus_2a_square_challenges_1200.jpg")
    square(parts, (40, 40, W1 - 40, int(H1 * 0.62)), "Learn like a pro",
           "Parts of a coin, mint marks, condition grades and how to care for a collection.",
           "aplus_2b_square_learn_1200.jpg")
    square(states, (40, 40, W1 - 40, int(H1 * 0.55)), "Collect them all",
           "State, national park, American Women and 2026 quarters, plus a penny year hunt.",
           "aplus_2c_square_checklists_1200.jpg")

    # --- A+ 3: baner ----------------------------------------------------------------------
    im = A["ban"].copy().convert("RGBA")
    sp = spread(ch1, star, 500)
    x = 60 + sp.width + 70
    panel = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((x - 40, 110, x + 470, 450), 24, fill=(15, 34, 56, 235))
    im = Image.alpha_composite(im, panel).convert("RGB")
    shadow_paste(im, sp, (60, 50))
    d = ImageDraw.Draw(im)
    d.text((x, 150), "Log every", font=font("Fraunces-ExtraBold", 64), fill=CREAM)
    d.text((x, 228), "treasure", font=font("Fraunces-ExtraBold", 64), fill=CREAM)
    text_block(d, x, 330, ["Challenges, rubbings", "and a finds log."], font("Jost-Regular", 32), LIGHT, 44)
    im.save(OUT / "aplus_3_banner_1940x600.jpg", quality=92)

    # --- mockupy -------------------------------------------------------------------------
    im = A["mock"].copy()
    paste_rgba_shadow(im, book_mockup(cover, 1640), (330, 170), blur=40, offset=(26, 34))
    im.save(OUT / "mockup_cover_2000.jpg", quality=92)
    im = A["spr"].copy()
    sp = spread(ch1, ch2, 1360)
    shadow_paste(im, sp, ((2400 - sp.width) // 2, 120), blur=36, offset=(20, 30))
    im.save(OUT / "mockup_spread_2400x1600.jpg", quality=92)

    # --- piny ----------------------------------------------------------------------------
    def pin_band(im, lines, sub, top_y=1010):
        d = ImageDraw.Draw(im)
        d.rectangle((0, top_y, 1000, 1500), fill=CREAM)
        reeded(d, 0, 1000, top_y, COPPER)
        y = text_block(d, 60, top_y + 50, lines, font("Fraunces-ExtraBold", 74), NAVY, 84)
        text_block(d, 60, y + 16, wrap(d, sub, font("Jost-Regular", 34), 880), font("Jost-Regular", 34), MUTED, 46)
        return im

    im = A["pin1"].copy()
    paste_rgba_shadow(im, book_mockup(cover, 860), (200, 80))
    pin_band(im, ["Pocket change is", "hidden treasure"], "50 coin hunt challenges for kids, with checklists and a finds log.")
    im.save(OUT / "pin_1_hidden-treasure_1000x1500.jpg", quality=92)

    im = A["pin2"].copy()
    sp = spread(ch1, ch2, 560)
    sp = sp.resize((900, round(sp.height * 900 / sp.width)), Image.LANCZOS)
    shadow_paste(im, sp, (50, 200))
    ImageDraw.Draw(im).text((60, 70), "Look inside", font=font("Fraunces-ExtraBold", 74), fill=CREAM)
    pin_band(im, ["A coin hunt", "for every week"], "Birthday coins, wheat pennies, W quarters and the new 2026 coins.")
    im.save(OUT / "pin_2_look-inside_1000x1500.jpg", quality=92)

    im = A["pin3"].copy()
    pg = mints.crop((40, 40, mints.width - 40, int(mints.height * 0.6)))
    pg = pg.resize((820, round(pg.height * 820 / pg.width)), Image.LANCZOS)
    shadow_paste(im, pg, (90, 120))
    pin_band(im, ["P, D, S or W?", "Read a mint mark"], "Kids learn where every coin was made, then hunt for each one.")
    im.save(OUT / "pin_3_mint-marks_1000x1500.jpg", quality=92)

    for _, p in jobs:
        p.unlink()
    art.rmdir()
    print("\n".join(sorted(p.name for p in OUT.iterdir())))


if __name__ == "__main__":
    main()
