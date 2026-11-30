#!/usr/bin/env python3
"""Nasza okładka obok top 10 konkurencji, w rozmiarze miniatur z wyników wyszukiwania Amazona.

Klient wybiera książkę z miniatury, więc tak porównujemy: rząd 1 = desktop (~218 px wysokości),
rząd 2 = telefon (~110 px). Nasza okładka stoi pierwsza, w czerwonej ramce.

  python tools/cover_lineup.py --keyword "coin collecting for kids" \\
      --cover books/coin-hunt-log-book/output/coin-hunt-log-book_8.5x11_cover_front.png
  → reports/lineup_coin_collecting_for_kids.png

Na VPS korzysta z bazy i proxy agenta (KDP_PROXY / KDP_FETCH_TEMPLATE), bo Amazon blokuje serwery.
Zamiast pobierania można podać gotowe obrazki konkurencji: --competitors plik1.jpg plik2.jpg …
"""
import argparse
import io
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FONT = ROOT / "tools" / "fonts" / "AtkinsonHyperlegibleNext-Bold.ttf"


def _font(size):
    try:
        return ImageFont.truetype(str(FONT), size)
    except OSError:
        return ImageFont.load_default()


def lineup(ours: list[Image.Image], rivals: list[Image.Image], labels: list[str] | None = None) -> Image.Image:
    """Zestawienie: dwa rzędy (desktop 218 px, telefon 110 px), nasze okładki pierwsze w ramce."""
    covers = [(im, True) for im in ours] + [(im, False) for im in rivals]
    labels = labels or []
    gap, pad = 14, 20
    rows = []
    for h in (218, 110):
        row = [(im.convert("RGB").resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS), mine)
               for im, mine in covers]
        rows.append(row)
    width = pad * 2 + max(sum(im.width for im, _ in r) + gap * (len(r) - 1) for r in rows)
    height = pad * 2 + 218 + 110 + 70 + 40
    out = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(out)
    d.text((pad, 4), "Desktop (~218 px)", fill="#555", font=_font(13))
    y = pad + 4
    for r_i, row in enumerate(rows):
        x = pad
        for i, (im, mine) in enumerate(row):
            out.paste(im, (x, y))
            if mine:
                d.rectangle([x - 4, y - 4, x + im.width + 3, y + im.height + 3], outline="#e00", width=4)
            if r_i == 0:
                label = "NASZA" if mine else (labels[i - len(ours)] if i - len(ours) < len(labels) else f"#{i - len(ours) + 1}")
                d.text((x, y + im.height + 6), label[:int(im.width / 7)], fill="#e00" if mine else "#333", font=_font(12))
            x += im.width + gap
        if r_i == 0:
            y += 218 + 34
            d.text((pad, y - 4), "Telefon (~110 px)", fill="#555", font=_font(13))
            y += 18
    return out


def fetch_rivals(keyword: str, market: str, db_path: Path, n: int) -> tuple[list[Image.Image], list[str]]:
    from kdp.analyze import search_url
    from kdp.db import DB
    from kdp.http import Fetcher
    from kdp.markets import get_market
    from kdp.parse import parse_serp
    m = get_market(market)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    f = Fetcher(DB(db_path))
    html = f.get_html(search_url(m, keyword), m.lang, ttl_h=24)
    if not html:
        sys.exit("Nie udało się pobrać wyników wyszukiwania (blokada Amazona?). Użyj --competitors.")
    items = [i for i in parse_serp(html)["items"] if not i["sponsored"] and i.get("is_book", True) and i.get("img")][:n]
    ims, labels = [], []
    for it in items:
        # większa wersja miniatury (UY218 → UY436), żeby zmniejszenie było ostre
        url = re.sub(r"\._[^/]*_\.", "._AC_UY436_.", it["img"])
        try:
            r = f.s.get(url, timeout=30)
            r.raise_for_status()
            ims.append(Image.open(io.BytesIO(r.content)))
            labels.append(f"{it.get('reviews') or 0} op. · ${it.get('price') or '?'}")
        except Exception as e:   # jedna brakująca okładka nie przerywa zestawienia
            print(f"Pomijam {it['asin']}: {e}")
    return ims, labels


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cover", nargs="+", required=True, help="nasza okładka (front PNG/JPG), może być kilka wariantów")
    ap.add_argument("--keyword", help="fraza – pobierze top konkurencji z Amazona")
    ap.add_argument("--competitors", nargs="*", default=[], help="gotowe obrazki konkurencji zamiast pobierania")
    ap.add_argument("--market", default="us")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--db", default=str(ROOT / "data" / "kdp.sqlite"))
    ap.add_argument("--out")
    a = ap.parse_args()
    if not a.keyword and not a.competitors:
        sys.exit("Podaj --keyword albo --competitors")
    rivals, labels = [Image.open(p) for p in a.competitors], [Path(p).stem for p in a.competitors]
    if a.keyword:
        r, l = fetch_rivals(a.keyword, a.market, Path(a.db), a.top)
        rivals, labels = rivals + r, labels + l
    slug = re.sub(r"[^a-z0-9]+", "_", (a.keyword or "lineup").lower()).strip("_")
    out = Path(a.out or ROOT / "reports" / f"lineup_{slug}.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    lineup([Image.open(p) for p in a.cover], rivals, labels).save(out)
    print(out)


if __name__ == "__main__":
    main()
