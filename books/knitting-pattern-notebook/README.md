# Knitting Pattern Notebook – 8,5 × 11" (KDP paperback) · seria **Golden Stitch** #2

Nisza z obserwacji agenta (`watch-niches`, 6.12.2026): **knitting pattern notebook** – wynik 58,5 (crochet 62,7).
Sprzedają indie z 8–15 opiniami (Knitting And Crochet Project Journal, My Knitting Journal, Colorwork Graph Paper,
BSR 92–217 tys.) oraz papiery w kratkę dla dziewiarzy z 12–129 opiniami. Temat bez daty + prezenty świąteczne.

**Wyróżnik:** 10 stron **papieru dziewiarskiego 5:4** (oczko prawe jest szersze niż wyższe, więc wzór żakardowy
na kwadratowej kratce wychodzi na dzianinie spłaszczony). Konkurencyjne dzienniki mają zwykłą kratkę.

Druga książka marki **Golden Stitch Notebooks** – ten sam algorytm co Crochet (`series/golden-stitch/`),
tu z jednostką `unit: 'knit'` (oczko w kształcie V z dwóch skręconych nóżek), tło głęboki morski turkus.

## Generowanie

```bash
python make_interior.py                          # output/…_interior.pdf (106 stron)
python cover/make_cover.py --pages 106 --seed 1  # output/…_cover.pdf (17,4887 × 11,25", grzbiet 0,2387")
python marketing/make_marketing.py               # output/marketing/ – A+, mockupy, piny
python ../../series/golden-stitch/check_pdf.py output/knitting-pattern-notebook_8.5x11_interior.pdf \
       --gutter 0.625 --outer 0.5 --top 0.5 --bottom 0.5    # 0 elementów poza marginesami, fonty osadzone
```

**Wnętrze (106 stron):** strona tytułowa z emblematem, jak korzystać, skróty z odpowiednikami UK (22 pozycje),
rozmiary drutów (mm/US) i grubości włóczki, moje druty (proste / z żyłką / skarpetkowe), zapas włóczki (2),
spis projektów (2), **40 rozkładówek** (karta projektu z drutami i próbką + licznik rzędów 1–60, 24 wiersze
instrukcji, zamykanie, szwy i blokowanie), 10 stron papieru 5:4 (0,2" × 0,16", co 5 pogrubione),
wzory do zrobienia (2), dziennik prezentów (2), notatki (3).

**Okładka:** tło #16323a, przędza musztardowa, rdzawa, kremowa i różana; kremowy pas tytułu 11"/φ².
Obok Crochet (śliwka) wyglądają jak seria, a różnią się kolorem tła i kształtem oczka.

## Ustawienia w KDP

- **Language:** English. **Low-content book:** TAK. **Large-print book:** NIE
- **Author:** Robert Tomecki. **Series:** BRAK (low-content nie może być w serii)
- **ISBN:** Publish without an ISBN
- **Ink and paper:** Black & white interior, white paper
- **Trim size:** 8.5 x 11 in. **Bleed:** No Bleed. **Cover finish:** Matte
- **AI-generated content:** Yes – tekst i obrazy (okładka generowana kodem napisanym przez AI)
- **Cena:** 9,99 $ (druk ~2,27 $, tantiemy ~3,72 $)

## Listing

**Title:** Knitting Pattern Notebook
**Subtitle:** Knitting Journal and Project Log Book with Row Counter, Gauge, Yarn and Needle Tracker, Abbreviations and Knitter's Graph Paper for 40 Projects

**Description:**
```
You finished the sweater. A year later someone asks for one in green, and you cannot remember the needles, the yarn or what you changed in the yoke. This notebook keeps all of it, so every pattern you love can be knit again.

Inside:
• 40 two-page project spreads: a project card on the left, a row and round tracker on the right
• Project card: pattern and source, made for, start and finish dates, skill level, up to 3 yarns with colour and dye lot, needles, pattern gauge and your gauge, blocking, finished size, stitches used, notions, a box for a photo, yarn label or swatch, notes and a 5-star rating
• Tick-off row counter for rows 1–60, cast-on notes and 24 lines of instructions with stitch counts
• Knitting abbreviations with UK terms, needle size chart and yarn weight chart
• My needles (straight, circular and DPN), yarn stash inventory and a project index
• 10 pages of knitter's graph paper in the 5:4 shape of a real knit stitch, so colorwork, cable and lace charts look on paper the way they knit up
• Patterns to try and a gift log to remember who received what you made

8.5 x 11 inches, 106 pages, matte paperback with plenty of room to write.

A thoughtful gift for knitters, from beginners on their first scarf to sweater, sock and fair isle lovers.
```

**Słowa kluczowe (7 pól):**
1. knitting journal project planner
2. gifts for knitters women mom grandma
3. knitters graph paper 5:4 ratio
4. yarn stash organizer tracker
5. row counter log book for knitting
6. fair isle colorwork chart paper
7. knitting and crochet record keeper

**Kategorie (3):**
1. Crafts, Hobbies & Home → Crafts & Hobbies → Needlecrafts & Textile Crafts → Knitting
2. Crafts, Hobbies & Home → Crafts & Hobbies → Needlecrafts & Textile Crafts → Needlework
3. Self-Help → Journal Writing

## Marketing

Pliki w `output/marketing/` – ten sam układ co Crochet.

| Plik | Gdzie użyć |
|---|---|
| `aplus_1_header_1940x1200.jpg` | A+ **Standard Image Header With Text** |
| `aplus_2a/2b/2c_square_1200.jpg` | A+ **Standard Three Images & Text** |
| `aplus_3_banner_1940x600.jpg` | A+ **Standard Image & Dark Text Overlay** (tekst pusty) |
| `mockup_cover_2000.jpg`, `mockup_spread_2400x1600.jpg` | Author Central, social media |
| `pin_1/2/3_1000x1500.jpg` | Pinterest |

Teksty A+ pod kwadratami:
- *Project card* – Pattern source, yarn and dye lot, needles, gauge, size and stitches, all in one place.
- *Row counter* – Tick off rows 1–60 as you go, with 24 lines of instructions per project.
- *Knitter's graph paper* – Cells in the 5:4 shape of a real stitch, so colorwork charts knit up as drawn.
Alt-tekst: „Knitting Pattern Notebook project card page”, „row counter page”, „knitter's graph paper page”.

**Pinterest:**
1. *Never lose a knitting pattern again* – „Write down the needles, yarn, gauge and every row you changed. 40 project spreads with a tick-off row counter. #knitting #knittingjournal #giftsforknitters”
2. *Look inside: 40 knitting project spreads* – „Project card on the left, row counter on the right. 8.5 × 11 knitting log book with yarn stash and needle chart. #knittersofinstagram #knittingpattern”
3. *Square graph paper lies to knitters* – „A knit stitch is wider than it is tall. This 5:4 grid shows your colorwork the way it will really look. #fairisle #colorworkknitting #knittingchart”

**Po publikacji:** `/dodaj ASIN Knitting Pattern Notebook` w Telegramie; A+ przypisz do ASIN-u.
