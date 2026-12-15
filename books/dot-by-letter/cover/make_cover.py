#!/usr/bin/env python3
"""Okładka „Cozy Dot by Letter” (KDP paperback 8,5 × 11", ze spadem), raster 300 dpi → PDF.

  python books/dot-by-letter/cover/make_cover.py --pages 106

Szerokość = 0,125 + 8,5 + grzbiet + 8,5 + 0,125; wysokość 11,25"; grzbiet = strony × 0,002252" (papier biały).
Przód: tytuł „COZY” z kolorowych kropek, główny obrazek pokolorowany do połowy (druga połowa – białe kropki
z literami, jak w książce), etykiety. Tył: 6 pokolorowanych obrazków, opis, miejsce na kod kreskowy.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
sys.path.insert(0, str(BOOK))
from make_dots import BG, PALETTE, assign, dot_grid  # noqa: E402

FONTS = BOOK.parent.parent / "tools" / "fonts"
XB, BOLD, REG = (str(FONTS / f"AtkinsonHyperlegibleNext-{w}.ttf") for w in ("ExtraBold", "Bold", "Regular"))
DPI = 300
TRIM_W, TRIM_H, BLEED = 8.5, 11.0, 0.125
RAINBOW = [PALETTE[n] for n in ("Red", "Orange", "Yellow", "Lime Green", "Turquoise", "Blue", "Purple", "Pink")]
FRONT_MAIN = "a_hedgehog_holding_an_apple"
ART = BOOK / "art" / "src"          # obrazki tomu; inny tom: --art
BACK = ["a_bunny_with_a_carrot", "a_red_panda", "a_gingerbread_house", "a_mushroom_house",
        "a_penguin_wearing_a_hat", "a_hot_air_balloon"]


def px(inches):
    return round(inches * DPI)


def font(path, size_in):
    return ImageFont.truetype(path, px(size_in))


def dot_picture(name: str, width_in: float, reveal: float = 1.0) -> Image.Image:
    """Obrazek z kropek (tło bez kropek); kropki z x > reveal są białe z literą (niepokolorowane)."""
    dots, s, pos = dot_grid(Image.open(ART / f"{name}.png"))
    names, letters = assign(dots, pos)
    rows = max(j for j, _ in pos) + 1
    w = px(width_in)
    step = w * s
    h = round(rows * step * 0.866 + step)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    d = step * 0.88
    f = ImageFont.truetype(BOLD, max(6, round(d * 0.6)))
    y0 = (h - rows * step * 0.866) / 2
    for (x, _, _), (j, _), n in zip(dots, pos, names):
        if n == BG:          # tło bez kropek – jak we wnętrzu książki
            continue
        cx, cy = x * w, y0 + (j + 0.5) * step * 0.866
        box = [cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2]
        if x <= reveal:
            dr.ellipse(box, fill=PALETTE[n])
        else:
            dr.ellipse(box, fill="white")
            dr.text((cx, cy), letters[n], fill="black", font=f, anchor="mm")
    return im


def dot_text(text: str, height_in: float, cols_per_in: float = 9.0) -> Image.Image:
    """Napis z kolorowych kropek (tęcza po przekątnej) – tytuł w stylu książki."""
    f = ImageFont.truetype(XB, 400)
    l, t, r, b = f.getbbox(text)
    mask = Image.new("L", (r - l + 20, b - t + 20), 0)
    ImageDraw.Draw(mask).text((10 - l, 10 - t), text, font=f, fill=255)
    H = px(height_in)
    W = round(mask.width * H / mask.height)
    step = DPI / cols_per_in
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    j = 0
    y = step / 2
    while y < H:
        x = step / 2 + (step / 2 if j % 2 else 0)
        while x < W:
            if mask.getpixel((int(x * mask.width / W), int(y * mask.height / H))) > 128:
                col = RAINBOW[int((x + y) / (W + H) * len(RAINBOW) * 1.6) % len(RAINBOW)]
                dr.ellipse([x - step * 0.44, y - step * 0.44, x + step * 0.44, y + step * 0.44], fill=col)
            x += step
        y += step * 0.866
        j += 1
    return out


def magnifier(name: str, center: tuple[float, float], zoom_width_in: float, r_in: float) -> Image.Image:
    """Okrągła „lupa”: fragment obrazka jako białe kropki z literami (tak wygląda strona przed kolorowaniem)."""
    big = dot_picture(name, zoom_width_in, reveal=-1)
    cx, cy = center[0] * big.width, center[1] * big.height
    r = px(r_in)
    crop = big.crop((round(cx - r), round(cy - r), round(cx + r), round(cy + r)))
    disc = Image.new("RGBA", crop.size, (0, 0, 0, 255))
    disc.alpha_composite(crop)
    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    ring = px(0.07)
    out = Image.new("RGBA", (2 * r + 2 * ring, 2 * r + 2 * ring), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse([0, 0, out.width - 1, out.height - 1], fill=PALETTE["Yellow"])
    out.paste(disc, (ring, ring), mask)
    return out


def badge(dr, cx, cy, r, lines, fill, ink="black"):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    sizes = [0.36, 0.17, 0.17][:len(lines)]
    total = sum(px(s) * 1.05 for s in sizes)
    y = cy - total / 2
    for text, s in zip(lines, sizes):
        dr.text((cx, y + px(s) / 2), text, font=font(XB, s), fill=ink, anchor="mm")
        y += px(s) * 1.05


def draw_front(im, dr, fx, fcx, edge_y, panel_w, panel_h, hinge):
    """Przód tomu 1: tytuł z kropek, jeż, lupa, etykiety."""
    title = dot_text("COZY", 2.0)
    im.paste(title, (fcx - title.width // 2, px(edge_y + 0.55)), title)
    dr.text((fcx, px(edge_y + 2.95)), "DOT BY LETTER", font=font(XB, 0.78), fill="white", anchor="mm")
    dr.text((fcx, px(edge_y + 3.6)), "COLORING BOOK FOR ADULTS", font=font(BOLD, 0.3), fill=PALETTE["Light Yellow"],
            anchor="mm")
    pic = dot_picture(FRONT_MAIN, 5.0)
    im.paste(pic, (fcx - pic.width // 2, px(edge_y + 3.85)), pic)
    lens = magnifier(FRONT_MAIN, (0.5, 0.42), 11.0, 0.95)
    im.paste(lens, (px(fx + panel_w - 0.45) - lens.width, px(edge_y + 4.1)), lens)
    badge(dr, px(fx + hinge + 1.25), px(edge_y + 9.25), px(0.85), ["50", "HIDDEN", "PICTURES"], PALETTE["Yellow"])
    badge(dr, px(fx + panel_w - 1.25), px(edge_y + 9.25), px(0.85), ["", "BLACK", "BACKGROUNDS"], PALETTE["Turquoise"])
    dr.text((fcx, px(edge_y + panel_h - 0.6)), "Cute Animals · Cozy Treats · Seasonal Scenes · One-Sided Pages",
            font=font(BOLD, 0.2), fill="white", anchor="mm")


def build(pages: int, out_pdf: Path, preview: Path, author: str, spine: float | None = None,
          edge_x: float = BLEED, edge_y: float = BLEED, panel_w: float = TRIM_W, panel_h: float = TRIM_H,
          hinge: float = 0.0, trim: str = "8.5 × 11", front_image: str | None = None, back: list | None = None,
          spine_text: str = "COZY DOT BY LETTER",
          bullet: str = "• 50 cozy pictures: animals in scarves, sweet treats, autumn and winter"):
    """Paperback: domyślne wartości. Hardcover: edge_* = zawinięcie na tekturę, panel_* i spine z szablonu KDP."""
    spine = pages * 0.002252 if spine is None else spine
    full_w, full_h = 2 * edge_x + 2 * panel_w + spine, panel_h + 2 * edge_y
    im = Image.new("RGB", (px(full_w), px(full_h)), "black")
    dr = ImageDraw.Draw(im)
    fx = edge_x + panel_w + spine                       # lewa krawędź przodu (po przycięciu)
    fcx = px(fx + panel_w / 2)

    # --- przód
    if front_image:   # gotowy przód (np. Nano Banana): 95% wysokości panelu, reszta czarna – z dala od linii cięcia
        art = Image.open(front_image).convert("RGB")
        # twarda oprawa: grafika węższa o zawias z obu stron (minus ~0,2" własnego marginesu grafiki)
        # shortcut: zakłada ≥0,2" pustego tła przy krawędziach grafiki z Nano Banana – sprawdzać na podglądzie ze strefami
        avail_w = panel_w - 2 * max(0.0, hinge - 0.2)
        h = px(min(panel_h * 0.95, avail_w * art.height / art.width))
        art = art.resize((round(art.width * h / art.height), h), Image.LANCZOS)
        im.paste(art, (fcx - art.width // 2, px(edge_y + panel_h / 2) - h // 2))
    else:
        draw_front(im, dr, fx, fcx, edge_y, panel_w, panel_h, hinge)

    # --- tył
    bx = edge_x
    bcx = px(bx + panel_w / 2)
    dr.text((bcx, px(edge_y + 0.85)), "Watch cozy pictures appear, dot by dot!", font=font(XB, 0.36), fill="white",
            anchor="mm")
    tw = 2.15
    for k, name in enumerate(back or BACK):
        t = dot_picture(name, tw)
        x = px(bx + 0.75 + (k % 3) * (tw + 0.35))
        y = px(edge_y + 1.35 + (k // 3) * 3.0)
        im.paste(t, (x, y), t)
    blurb = ["Every dot has a letter. Color each letter with its color from the key,",
             "and a cute hidden picture slowly comes to life on the black page.",
             "", bullet,
             "• Bright colors glow on black backgrounds – no background to color",
             "• Same letter = same color in the whole book",
             "• Key on the facing page – bleed-through never touches a picture",
             f"• Large {trim} in pages, color test page included"]
    for k, line in enumerate(blurb):
        dr.text((px(bx + 0.75), px(edge_y + 7.55 + k * 0.29)), line, font=font(REG, 0.19), fill="white")
    # KDP drukuje kod kreskowy w prawym dolnym rogu tyłu (ok. 2 × 1,2") – to pole zostaje puste

    # --- grzbiet (≥ 79 stron: tekst dozwolony, 0,0625" odstępu od krawędzi grzbietu)
    if pages >= 79:
        sp = Image.new("RGBA", (px(panel_h - 1.0), px(spine - 0.125)), (0, 0, 0, 0))
        ImageDraw.Draw(sp).text((sp.width // 2, sp.height // 2), f"{spine_text}  ·  {author.upper()}",
                                font=font(XB, (spine - 0.125) * 0.8), fill="white", anchor="mm")
        sp = sp.rotate(-90, expand=True)
        im.paste(sp, (px(edge_x + panel_w + 0.0625), px(edge_y + 0.5)), sp)

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_pdf, "PDF", resolution=DPI)
    front = im.crop((px(fx), px(edge_y), px(fx + panel_w), px(edge_y + panel_h)))
    front.save(preview.with_name(preview.stem.replace("_preview", "_front") + ".png"))
    front.resize((160, round(160 * panel_h / panel_w)), Image.LANCZOS).save(
        preview.with_name(preview.stem.replace("_preview", "_thumb160") + ".png"))
    im.resize((im.width // 4, im.height // 4), Image.LANCZOS).save(preview)
    print(f"{out_pdf}\n  okładka {full_w:.4f} × {full_h:.2f} in, grzbiet {spine:.4f} in")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pages", type=int, default=106)
    ap.add_argument("--author", default="Robert Tomecki")
    ap.add_argument("--hardcover", nargs=5, type=float, metavar=("SPINE", "EDGE_X", "EDGE_Y", "PANEL_W", "PANEL_H"),
                    help="wymiary z kalkulatora KDP dla twardej oprawy (cale); 8,25×11, 106 str.: 0.428 0.591 0.5905 8.446 11.236 (= 18,502 × 12,417 z kalkulatora)")
    ap.add_argument("--front-image", help="gotowy przód okładki (PNG), zamiast rysowanego")
    ap.add_argument("--art", help="katalog obrazków tomu (miniatury na tyle)")
    ap.add_argument("--back", nargs=6, help="6 nazw obrazków (bez .png) na tył")
    ap.add_argument("--spine-text", default="COZY DOT BY LETTER")
    ap.add_argument("--bullet", default="• 50 cozy pictures: animals in scarves, sweet treats, autumn and winter")
    ap.add_argument("--out", help="ścieżka PDF okładki innego tomu (podglądy obok)")
    a = ap.parse_args()
    global ART
    if a.art:
        ART = Path(a.art)
    if a.out:
        out = Path(a.out)
        hc = {}
        if a.hardcover:
            sp, ex, ey, pw, ph = a.hardcover
            hc = dict(spine=sp, edge_x=ex, edge_y=ey, panel_w=pw, panel_h=ph, hinge=0.394 + 0.125, trim="8.25 × 11")
        build(a.pages, out, out.with_name(out.stem + "_preview.png"), a.author, front_image=a.front_image,
              back=a.back, spine_text=a.spine_text, bullet=a.bullet, **hc)
        return
    out = BOOK / "output" / "dot-by-letter_8.5x11_cover.pdf"
    if a.hardcover:
        sp, ex, ey, pw, ph = a.hardcover
        out = out.with_name("dot-by-letter_8.25x11_hardcover_cover.pdf")
        build(a.pages, out, out.with_name("dot-by-letter_8.25x11_hardcover_cover_preview.png"), a.author,
              sp, ex, ey, pw, ph, hinge=0.394 + 0.125, trim="8.25 × 11")   # zawias + margines z kalkulatora KDP
    else:
        build(a.pages, out, out.with_name("dot-by-letter_8.5x11_cover_preview.png"), a.author)


if __name__ == "__main__":
    main()
