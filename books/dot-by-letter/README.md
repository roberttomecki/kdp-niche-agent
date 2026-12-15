# Cozy Dot by Letter – 8,5 × 11" (KDP paperback) · książka 6

**Status:** paperback **Live**, **ASIN B0HTK3LMKB**, ISBN 9798148117339, cena 9,99 $, Expanded Distribution wyłączone.
Hardcover 8,25 × 11: **Live** (04.12.2026), **ASIN B0HTT65Q9F**, ISBN 9798148121794, cena 22,99 $ (druk 7,49 $, tantiema 6,30 $),
UK 17,99 £, EUR 20,99 €. Bez eBooka (kolorowanki nie da się kolorować na Kindle → złe opinie dla wszystkich wersji).
Pliki wysłane do KDP = `output/dot-by-letter_8.5x11_interior.pdf` i `…_cover.pdf` z commita „układ jak u lidera”.

**Nisza** (agent, raport 01.12.2026): *dot by letter coloring book for adults* – ocena 76 (najwyższa),
5 słabych książek się sprzedaje, **8 nowych (< 1 rok) już sprzedaje**, mediana 16,5 opinii, tantiema ~3,15 $.
Najlepsze nowości mają czarne tła i motyw „cozy” (Cozy Mystery Dot: 10.11.2026, 20 opinii, BSR 28 tys.).
Konkurencja: 9,99–13,29 $, 50–100 obrazków, 88–209 stron.

## Generowanie

```bash
python books/dot-by-letter/gen_images.py            # 50 obrazków źródłowych (Gemini API, ~0,067 $/szt.)
python books/dot-by-letter/review.py books/dot-by-letter/art/src/*.png --out kontrola.png   # obrazek ↔ kropki
python books/dot-by-letter/make_interior.py         # output/…_interior.pdf (106 stron)
python books/dot-by-letter/cover/make_cover.py --pages 106   # output/…_cover.pdf (17,4887 × 11,25", grzbiet 0,2387")
python tools/cover_lineup.py --keyword "dot by letter coloring book for adults" \
       --cover books/dot-by-letter/output/dot-by-letter_8.5x11_cover_front.png   # na VPS: porównanie z top 10
```

- **Hardcover – format 8,25 × 11"** (KDP nie ma twardej oprawy 8,5 × 11), osobne wnętrze i okładka:
  ```bash
  DOT_TRIM_W=8.25 python make_interior.py --out output/dot-by-letter_8.25x11_hardcover_interior.pdf
  python cover/make_cover.py --pages 106 --hardcover 0.428 0.591 0.5905 8.446 11.236
  ```
  Wymiary z kalkulatora KDP (02.12.2026, B&W, white, 106 str.): okładka 18,502 × 12,417", grzbiet 0,428",
  zawinięcie 0,591", zawias 0,394", margines 0,125". Lewy badge odsunięty o zawias + margines.
- Obrazki: `subjects.txt` → `gen_images.py` (prompt: naturalne kolory, czarne tło, bez napisów) → `art/src/`.
- `make_dots.py`: siatka plastra miodu 40 kolumn, obrazek na całą stronę (7,4 × 9,87", kropka ~4,0 mm),
  kolory przypisane do 22 typowych kolorów markerów ze **stałymi literami A–V dla całej książki**, maks. 12
  na obrazek, czyszczenie pojedynczych kropek. **Tło obrazka bez kropek** – zostaje czarne (kolor brzegu
  i wszystko z nim połączone), kropki ma tylko obiekt. Układ wzorowany na liderze niszy (tył jego okładki, 02.12.2026).
- **Wnętrze (106 stron, wszystko czarne na spad):** tytuł, prawa autorskie (z informacją o AI), jak kolorować,
  główny klucz kolorów (A–V + linia na własny marker), test markerów (22 kolory × 8 kropek), 50 rozkładówek –
  **lewa: klucz do obrazka, prawa: obrazek** (przebicie markera trafia w klucz), podziękowanie z prośbą o opinię. Kontrola: 0 elementów w strefie 0,375" od
  przycięcia, font Atkinson Hyperlegible osadzony.
- **Okładka:** tytuł „COZY” z kolorowych kropek, jeż w pełni pokolorowany, lupa z kropkami i literami,
  etykiety „50 Hidden Pictures” i „Black Backgrounds”; tył – 6 pokolorowanych obrazków i lista zalet;
  pole kodu kreskowego (prawy dół tyłu) puste. Porównanie z konkurencją: `output/lineup_vs_competitors.png`.

## Dane do KDP

- **Title:** Cozy Dot by Letter
- **Subtitle:** Coloring Book for Adults with 50 Hidden Pictures on Black Backgrounds: Cute Animals, Cozy Treats and Seasonal Scenes
- **Author:** Robert Tomecki
- **Description:**

  > Watch cozy pictures appear, dot by dot!
  >
  > Every dot has a letter. Find the letter in the key, color the dot – and a cute hidden picture slowly comes to life on the black page. Relaxing, satisfying and a little bit magical.
  >
  > **Inside you will find:**
  > - 50 cozy hidden pictures: animals in warm scarves, sweet treats, autumn leaves, winter evenings and snug little houses
  > - Bright colors that glow on black backgrounds – only the picture is colored, the background stays black
  > - The same letter means the same color in every picture – set up your markers once
  > - A clear color key on the facing page, using colors found in most marker sets
  > - One picture per sheet – marker bleed-through only touches the key page, never a picture
  > - A color test page to try your markers before you start
  > - Large 8.5 × 11 inch pages
  >
  > A perfect gift for anyone who loves coloring, puzzles and calm evenings – or a little treat for yourself.

- **Keywords (7):**
  1. color by letter mystery coloring book
  2. dot art coloring book for adults relaxation
  3. mystery mosaic color by number dots
  4. hidden picture coloring book black pages
  5. cute animal coloring book gift for women
  6. christmas stocking stuffer for adults coloring
  7. stress relief activity book for seniors
- **Categories:** Crafts, Hobbies & Home › Coloring Books for Grown-Ups › Animals; … › Coloring Books for
  Grown-Ups › Pattern; Humor & Entertainment › Puzzles & Games.
- **AI content:** obrazy – tak (wygenerowane przez AI – Gemini, potem przetworzone na łamigłówki z kropek);
  tekst – nie.
- **Druk:** czarno-białe wnętrze, biały papier, **bleed: TAK**, 8,5 × 11", okładka matowa.
- **Cena:** 9,99 $ (60%): tantiema **3,15 $** (druk wg KDP 2,84 $). Rynki UK/DE/… – KDP
  przelicza automatycznie, zaokrąglić do x,99.
- **Seria:** „Cozy Dot by Letter” (od 15.12.2026, razem z tomem 2 Valentine's, kolejność Un-ordered). Nie używać słów z tytułów konkurencji („Cozy Mystery”, „Whimsy Escape” itp.).

**Po publikacji:** w Telegramie `/dodaj ASIN Cozy Dot by Letter`; Author Central – dodaj książkę.
**A+ i piny:** `python books/dot-by-letter/marketing/make_marketing.py` → `output/marketing/` (nagłówek
1940×1200, 3 kwadraty 1200, baner 1940×600, mockup okładki 2000, rozkładówka 2400×1600, 3 piny 1000×1500).
Nie porównane z A+ konkurencji (brak dostępu do stron Amazona z sesji) – porównać po publikacji.
**Do zrobienia:** zamówić egzemplarz próbny (proof) – sprawdzić papier przy mocnym czarnym zadruku,
kropki 4 mm i markery. (`output/sample/` to wczesna próbka starego układu.)
