# Good Old Days Trivia for Seniors – 8,5 × 11" (KDP paperback, LARGE PRINT) · książka 7

✅ **Opublikowana 7.12.2026 – ASIN B0HV4JC72S**, ISBN 9798149729951, seria „Good Old Days Trivia” (Book 1).
Kategorie faktyczne: Humor & Entertainment › Puzzles & Games › Trivia; Pop Culture; trzecia: Health › Aging (albo History › US › 20th Century).

Nisza z przebiegu na seedach „z treścią” (7.12.2026): **trivia book for seniors** – ocena 78, 3 słabe książki sprzedają.
`/history` 7.12: liderzy BSR 1,5–10 tys. (10–50 szt./dzień), „WE LIVED IT!” (B0HM…, ~2 mies., 39 op.) BSR 13,8 tys. (~8/dzień),
nowa z 1 opinią (B0HD…) BSR 189 tys. Ceny 12,99–14,99 $. Prezent (szczyt w grudniu) + cały rok.

Pierwsza **książka z treścią** (nie low-content): 300 pytań wielokrotnego wyboru, odpowiedzi z ciekawostką.

## Generowanie

```bash
python make_interior.py                 # output/…_interior.pdf (145 stron); spis treści liczony w 2 przebiegach
python cover/make_cover.py --pages 145  # output/…_cover.pdf (17,5765 × 11,25", grzbiet 0,3265", tekst na grzbiecie)
python ../../series/golden-stitch/check_pdf.py output/trivia-for-seniors_8.5x11_interior.pdf \
       --gutter 0.75 --outer 0.6 --top 0.6 --bottom 0.6       # 0 poza marginesami, fonty osadzone
```
- **Pytania:** `questions.txt` (10 rozdziałów × 30; format `pytanie | A | B | C | D | nr | ciekawostka`).
  Tylko dobrze udokumentowane fakty; każdą zmianę sprawdzić ze źródłem. Kolejność odpowiedzi tasuje `balance()`
  (A–D po równo; opcje liczbowe zostają rosnąco).
- **Large print:** cały tekst ≥ 16 pt (sprawdzone pdfplumber). Krój Atkinson Hyperlegible Next (dla słabowidzących) + Fraunces.
- **Okładka:** ilustracja z Gemini bez tekstu (`cover/art/gemini_front_src.jpg`, prompt w `cover/gen_art.py`) + tytuł nakładany kodem.
  Gdy pliku brak – wersja wektorowa: (kremowe promienie, musztardowe słońce, tytuł z pomarańczowym
  cieniem, czerwona wstęga TRIVIA, płyta 45 RPM, telewizor z anteną, telefon z tarczą). Bez osób i znaków towarowych.

## Ustawienia w KDP

- **Language:** English. **Low-content book:** NIE. **Large-print book:** TAK (cały tekst ≥ 16 pt)
- **Series:** „Good Old Days Trivia” (Book 1) – książka z treścią może być w serii
- **ISBN:** Get a free KDP ISBN
- **Ink and paper:** Black & white, white paper. **Trim:** 8.5 x 11 in. **Bleed:** No Bleed. **Cover finish:** Matte
- **AI-generated content:** Yes – tekst (Claude); obrazy: ilustracja okładki z Gemini (Nano Banana), typografia nałożona kodem
- **Cena:** **13,99 $**. Druk ≈ 2,74 $ (1,00 $ + 145 × 0,012 $), tantiemy ≈ **5,65 $**

## Listing

**Title:** Good Old Days Trivia for Seniors
**Subtitle:** 300 Large Print Questions and Fun Facts from the 1950s, 60s and 70s

**Description (HTML):**
```
<p>Remember when a stamp cost a nickel, the whole family gathered around one TV set, and Elvis was on every radio? This book brings those years back, one question at a time.</p>
<p><b>Inside you will find:</b></p>
<ul>
<li>300 multiple-choice questions in 10 chapters: Music Memories, At the Movies, On Television, Sports Legends, Headlines and History, Space and Science, Home and Everyday Life, Cars, Planes and Travel, Food and Treats, and Fads, Toys and Fashion</li>
<li>A fun fact with every answer, so each question tells a little story</li>
<li>Large, clear print in a typeface designed for easy reading</li>
<li>Answers at the end of each chapter, so you are never tempted to peek</li>
<li>A score card to play alone, with a partner, or with the whole family</li>
</ul>
<p>Some questions are easy, some are tricky, and many will bring back a memory or two. Read them aloud at the dinner table, on a road trip, or on a quiet afternoon.</p>
<p>A thoughtful gift for parents, grandparents and friends who grew up in the 1950s, 60s and 70s.</p>
```

**Słowa kluczowe (7 pól):**
1. trivia books for seniors large print
2. nostalgia gifts for elderly grandparents
3. baby boomer trivia questions and answers
4. 1950s 1960s 1970s trivia
5. activity book for older adults
6. brain games for adults large print
7. memory lane questions for seniors

**Kategorie (3):**
1. Humor & Entertainment › Puzzles & Games › Trivia & Fun Facts
2. Humor & Entertainment › Pop Culture › General
3. Reference › Questions & Answers

**Uwaga:** bez obietnic zdrowotnych („pomaga na demencję” itp.) w opisie i słowach kluczowych.

## Marketing (`python marketing/make_marketing.py` → `output/marketing/`)

| Plik | Gdzie |
|---|---|
| `aplus_1_header_1940x1200.jpg` | A+ **Standard Image Header With Text** |
| `aplus_2a/2b/2c_square_1200.jpg` | A+ **Standard Three Images & Text** |
| `aplus_3_banner_1940x600.jpg` | A+ **Standard Image & Dark Text Overlay** (tekst pusty) |
| `mockup_cover_2000.jpg`, `mockup_spread_2400x1600.jpg` | Author Central, social media |
| `pin_1/2/3_1000x1500.jpg` | Pinterest |

Teksty A+ pod kwadratami: *300 questions* – Ten chapters, from rock and roll to the Moon landing. ·
*A fun fact with every answer* – Each answer tells a little story you can share. ·
*Play together* – A score card for two tries, alone or with family.
