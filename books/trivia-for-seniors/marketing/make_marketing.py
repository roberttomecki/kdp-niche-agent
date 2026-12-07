#!/usr/bin/env python3
"""Pakiet marketingowy „Good Old Days Trivia for Seniors” (ASIN B0HV4JC72S).

Użycie:  python marketing/make_marketing.py
Tła: ilustracja z okładki (cover/art/front_art.jpg), strony: prawdziwe strony z PDF wnętrza.

output/marketing/
  aplus_1_header_1940x1200.jpg     – A+ „Standard Image Header With Text”
  aplus_2a/2b/2c_square_1200.jpg   – A+ „Standard Three Images & Text”
  aplus_3_banner_1940x600.jpg      – A+ „Standard Image & Dark Text Overlay” (tekst w module pusty)
  mockup_cover_2000.jpg, mockup_spread_2400x1600.jpg
  pin_1/2/3_1000x1500.jpg          – Pinterest (2:3)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
sys.path.insert(0, str(BOOK.parent.parent / "tools"))
from aplus_kit import (book_mockup, bullets, caption_square, font, front_cover, page_img,  # noqa: E402
                       shadow_paste, spread, text_lines, wrap)

OUT = BOOK / "output" / "marketing"
INTERIOR = BOOK / "output" / "trivia-for-seniors_8.5x11_interior.pdf"
COVER = BOOK / "output" / "trivia-for-seniors_8.5x11_cover.pdf"
ART = BOOK / "cover" / "art" / "front_art.jpg"
TEAL, ORANGE, RED, CREAM, INK = "#1d4e5f", "#e07a2e", "#c8423a", "#f8ecd1", "#1d2327"
P_QUESTIONS, P_ANSWERS, P_SCORE = 6, 15, 144


def bg(w, h, top=True, blur=0, fade=0):
    """Wycinek ilustracji (promienie u góry albo przedmioty u dołu) dopasowany do w × h."""
    art = Image.open(ART).convert("RGB")
    part = art.crop((0, 0, art.width, art.height // 2)) if top else art.crop((0, art.height // 2, art.width, art.height))
    im = ImageOps.fit(part, (w, h), Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    if fade:
        im = Image.blend(im, Image.new("RGB", im.size, CREAM), fade)
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cover = front_cover(COVER, 8.5, 11)
    q, a, sc = (page_img(INTERIOR, p) for p in (P_QUESTIONS, P_ANSWERS, P_SCORE))
    h1, h2 = font("ExtraBold", 74), font("Regular", 38)

    # A+ nagłówek: okładka + rozkładówka pytania/odpowiedzi, tekst po prawej
    im = bg(1940, 1200, blur=2, fade=0.35)
    mk = book_mockup(cover, 980)
    shadow_paste(im, mk, (90, 110), blur=30, offset=(20, 26), opacity=150)
    d = ImageDraw.Draw(im)
    x = 1010
    y = text_lines(d, x, 150, ["300 questions.", "300 happy memories."], h1, TEAL, 92) + 30
    bullets(d, x, y, ["Music, movies, TV, sports, news, home life, food and toys of the 1950s, 60s and 70s",
                      "A fun fact with every answer",
                      "Large, clear print that is easy on the eyes",
                      "Answers at the end of each chapter and a score card at the back"],
            font("Bold", 40), INK, ORANGE, 840, 54, gap=22)
    im.save(OUT / "aplus_1_header_1940x1200.jpg", quality=92)

    # A+ trzy kwadraty
    sq_bg = bg(1200, 1200, blur=3, fade=0.45)
    for name, page, crop, title, sub in [
        ("aplus_2a_square_questions_1200.jpg", q, (0.04, 0.03, 0.96, 0.52), "300 questions",
         "Ten chapters, from rock and roll to the Moon landing."),
        ("aplus_2b_square_answers_1200.jpg", a, (0.04, 0.03, 0.96, 0.52), "A fun fact with every answer",
         "Each answer tells a little story you can share."),
        ("aplus_2c_square_score_1200.jpg", sc, (0.04, 0.03, 0.96, 0.6), "Play together",
         "A score card for two tries, alone or with family."),
    ]:
        caption_square(sq_bg, page, crop, title, sub, TEAL, CREAM, "#d9e6e8", ORANGE).save(OUT / name, quality=92)

    # A+ baner: przedmioty z okładki + kremowy panel z tekstem po lewej
    im = bg(1940, 600, top=False)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((50, 60, 980, 540), 30, fill=(248, 236, 209, 238))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    text_lines(d, 100, 110, ["Remember when...?"], font("ExtraBold", 76), TEAL, 90)
    text_lines(d, 100, 230, wrap(d, "Read the questions aloud at dinner, on a road trip or on a quiet afternoon. "
                                     "A thoughtful gift for parents and grandparents.", font("Regular", 38), 820),
               font("Regular", 38), INK, 52)
    im.save(OUT / "aplus_3_banner_1940x600.jpg", quality=92)

    # mockupy
    im = bg(2000, 2000, blur=4, fade=0.3)
    mk = book_mockup(cover, 1600)
    shadow_paste(im, mk, ((2000 - mk.width) // 2, 200), blur=40, offset=(26, 34), opacity=150)
    im.save(OUT / "mockup_cover_2000.jpg", quality=92)
    im = bg(2400, 1600, blur=4, fade=0.4)
    sp = spread(q, a, 1300)
    shadow_paste(im, sp, ((2400 - sp.width) // 2, 150), blur=36, offset=(20, 30), opacity=140)
    im.save(OUT / "mockup_spread_2400x1600.jpg", quality=92)

    # piny 1000 × 1500
    def pin(title, sub, picture, fname):
        im = bg(1000, 1500, blur=2, fade=0.25)
        shadow_paste(im, picture, ((1000 - picture.width) // 2, 70), blur=26, opacity=150)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 1040, 1000, 1500), fill=TEAL)
        d.rectangle((0, 1040, 1000, 1052), fill=ORANGE)
        y = text_lines(d, 60, 1090, title, font("ExtraBold", 70), CREAM, 82) + 14
        text_lines(d, 60, y, wrap(d, sub, font("Regular", 36), 880), font("Regular", 36), "#d9e6e8", 48)
        im.save(OUT / fname, quality=92)

    pin(["Remember the", "good old days?"], "300 large print trivia questions from the 1950s, 60s and 70s.",
        book_mockup(cover, 930), "pin_1_remember-when_1000x1500.jpg")
    qq = q.crop((0, 0, q.width, q.height // 2)).resize((860, round(q.height / 2 * 860 / q.width)), Image.LANCZOS)
    pin(["Can you answer", "these?"], "Music, movies, TV and more. Answers with fun facts in every chapter.",
        qq, "pin_2_try-these_1000x1500.jpg")
    aa = a.crop((0, 0, a.width, a.height // 2)).resize((860, round(a.height / 2 * 860 / a.width)), Image.LANCZOS)
    pin(["A gift for", "grandparents"], "Easy-to-read trivia that brings back happy memories.",
        aa, "pin_3_gift-for-grandparents_1000x1500.jpg")
    print("\n".join(sorted(p.name for p in OUT.iterdir())))


if __name__ == "__main__":
    main()
