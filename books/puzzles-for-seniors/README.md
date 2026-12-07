# Good Old Days Puzzle Book for Seniors – 8,5 × 11" (KDP paperback, LARGE PRINT) · książka 9

Decyzja 7.12.2026. Nisza: „large print puzzle book for seniors / 3-in-1”. Indie „3-IN-1 Large Print Puzzle Book”
(21 op.) BSR 8 846 ≈ 12/dzień; nowe „all in one” z 0–1 op. nie sprzedają → wyróżnik: tematyka nostalgiczna
lat 50.–70., ta sama seria co książka 7 (Good Old Days Trivia).

## Zawartość (164 strony)

| Sekcja | Ile | Układ |
|---|---|---|
| Wykreślanki | 40 | siatka 13 × 13, litery 24 pt, 12 słów; tylko w prawo, w dół i po skosie (bez czytania wspak) |
| Krzyżówki | 20 | rozkładówka: siatka po lewej, podpowiedzi 18 pt po prawej; 12–16 haseł |
| Sudoku | 30 | 1 na stronę, cyfry 30 pt; 1–15 Easy (38 podpowiedzi), 16–30 Medium (31) |
| Rozsypanki | 20 | 10 słów na temat, litery 24 pt, linia do wpisania |
| Rozwiązania | – | wykreślanki i krzyżówki po 4 na stronę, sudoku po 6, rozsypanki po 4 |

## Generowanie

```bash
python make_interior.py      # output/puzzles-for-seniors_8.5x11_interior.pdf (~10 s)
python ../../series/golden-stitch/check_pdf.py output/puzzles-for-seniors_8.5x11_interior.pdf \
       --gutter 0.75 --outer 0.6 --top 0.6 --bottom 0.6       # 0 poza marginesami, fonty osadzone
```
- Treść w `puzzles.txt`; sudoku generuje kod. Ziarno losowania stałe (1950) → ten sam PDF przy każdym przebiegu.
- Kod sam sprawdza każdą łamigłówkę (assert): słowa w siatce wykreślanki, zgodność krzyżówki z hasłami,
  **jedno** rozwiązanie każdego sudoku, mieszczenie się podpowiedzi. Cały tekst ≥ 16 pt (sprawdzone pdfplumber).
- Słowa bez znaków towarowych; nazwiska (Elvis, Mantle…) tylko jako słowa w łamigłówkach. Bez haseł zdrowotnych.

## Ustawienia w KDP

- **Language:** English. **Low-content book:** NIE. **Large-print book:** TAK
- **Series:** „Good Old Days Trivia” (Book 2)
- **ISBN:** Get a free KDP ISBN
- **Ink and paper:** Black & white, white paper. **Trim:** 8.5 x 11 in. **Bleed:** No Bleed. **Cover finish:** Matte
- **AI-generated content:** Yes – tekst (Claude); obrazy: ilustracja okładki z Gemini, typografia nałożona kodem
- **Cena:** do decyzji. Druk ≈ 2,97 $ (1,00 $ + 164 × 0,012 $).
  12,99 $ → tantiema ≈ 4,82 $; **13,99 $ → ≈ 5,42 $** (jak tom 1 serii).

## Listing

**Title:** Good Old Days Puzzle Book for Seniors
**Subtitle:** 110 Large Print Word Searches, Crosswords, Sudoku and Word Scrambles from the 1950s, 60s and 70s

**Description (HTML):**
```
<p>Remember sock hops, drive-in movies, and the whole family gathered around one TV set? Every puzzle in this book takes you back to those years.</p>
<p><b>Inside you will find:</b></p>
<ul>
<li>40 themed word searches: Soda Fountain, Classic Cars, The Space Race, Main Street Shops, Dance Crazes and many more</li>
<li>20 crosswords with friendly, easy clues, each on two facing pages so the grid and clues are side by side</li>
<li>30 sudoku puzzles, from easy to medium, each with exactly one solution</li>
<li>20 nostalgic word scrambles</li>
<li>Large, clear print in a typeface designed for easy reading, one puzzle per page</li>
<li>All solutions at the back of the book</li>
</ul>
<p>Word searches run only left to right, top to bottom or diagonally, never backwards, so the fun stays relaxing.</p>
<p>A thoughtful gift for parents, grandparents and friends who grew up in the 1950s, 60s and 70s. Pairs perfectly with Good Old Days Trivia for Seniors.</p>
```

**Słowa kluczowe (7 pól):**
1. large print puzzle books for seniors
2. word search crossword sudoku for adults
3. nostalgia gifts for elderly grandparents
4. activity book for older adults
5. 1950s 1960s 1970s puzzles
6. variety puzzle book easy large print
7. brain games for adults large print

**Kategorie (3):**
1. Humor & Entertainment › Puzzles & Games › Word Search
2. Humor & Entertainment › Puzzles & Games › Crosswords
3. Humor & Entertainment › Puzzles & Games › Sudoku

**Uwaga:** bez obietnic zdrowotnych („ćwiczy pamięć”, „pomaga na demencję”) w opisie i słowach kluczowych.

## Okładka

```bash
python cover/make_cover.py --pages 164 [--draft]   # output/…_cover.pdf (17,6193 × 11,25", grzbiet 0,3693")
```
Ilustracja z Gemini bez tekstu (`cover/art/gemini_front_src.jpg`), tytuł, wstęga „PUZZLE BOOK” i teksty nakłada kod
(styl tomu 1). Skrypt wymaga ilustracji ≥ 1700 px szerokości (300 dpi); `--draft` pozwala zrobić podgląd z mniejszej.
**Stan 7.12: ilustracja 896 × 1200 (podgląd) – do podmiany na pełny rozmiar z Gemini.**

## Do zrobienia
- Ilustracja w pełnej rozdzielczości, potem `/lineup puzzles-for-seniors large print puzzle book for seniors`.
- Marketing (A+, mockupy, piny) – wzór `../trivia-for-seniors/marketing/`.
