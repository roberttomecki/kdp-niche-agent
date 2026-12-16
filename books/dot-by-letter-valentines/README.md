# Cozy Dot by Letter: Valentine's Edition – 8,5 × 11" (KDP paperback) · seria Cozy Dot by Letter, tom 2

**Status:** paperback **Live** (15.12.2026), 9,99 $, **ASIN `B0HW9TD2FL`**; hardcover **Live** (16.12.2026), **ASIN `B0HWDX2BQ4`**;
tom 1 (paperback + hardcover) dodany do serii 15.12.2026 jako Main content; seria „Cozy Dot by Letter”, kolejność: tom 1 → Valentine's, bez numerów.

**Dlaczego:** nisza „dot by letter coloring book for adults” (ocena 76, raport 14.12.2026: 8 nowych książek
sprzedaje, mediana opinii 2,5), a sezonowe tomy sprzedają (Winter Magic BSR 27 tys.). Walentynki 14.02 –
wydanie w oknie 30–90 dni przed szczytem. Tom 2 wspiera sprzedaż tomu 1 (seria).

## Generowanie (kod tomu 1 z parametrami – `books/dot-by-letter/`)

```bash
V=books/dot-by-letter-valentines
python books/dot-by-letter/gen_images.py --subjects $V/subjects.txt --out $V/art/src \
       --extra "Valentine's theme: use red and pink, but NEVER put red next to pink or two pinks side by side – separate them with contrasting colors (white, yellow, turquoise, green, purple, brown)"
python books/dot-by-letter/make_interior.py --art $V/art/src --title "Cozy Dot by Letter" \
       --subtitle "Valentine's Edition" --out $V/output/dot-by-letter-valentines_8.5x11_interior.pdf
python $V/cover/gen_front.py --n 3 --size 2K          # przód: Nano Banana Pro (gemini-3-pro-image), wzór = okładka tomu 1
python books/dot-by-letter/cover/make_cover.py --pages 106 --art $V/art/src --front-image $V/art/cover/front_v1_4k.png \
       --back a_penguin_couple_holding_hands a_fox_holding_a_red_rose a_heart_shaped_hot_air_balloon \
              a_red_panda_holding_a_valentine_card two_kittens_sharing_a_heart a_cupcake_with_a_heart_on_top \
       --spine-text "COZY DOT BY LETTER: VALENTINE'S" \
       --bullet "• 50 Valentine pictures: cuddly animals, hearts, roses and sweet treats" \
       --out $V/output/dot-by-letter-valentines_8.5x11_cover.pdf
```

- Obrazki: 50 z Gemini (`gemini-3.1-flash-image`), 6 powtórzonych (białe tło / za drobne), biedronka – zmieniony temat.
- Okładka: przód **Nano Banana Pro**, wariant v1 (z 3) → wersja 4K (3584 × 4800 px, ~320 dpi), pomniejszony do 95%
  wysokości przodu na czarnym tle (dalej od linii cięcia). Tył i grzbiet – kod. Porównanie z konkurencją:
  `output/cover_variants_lineup.png`.
- Wnętrze: 106 stron, układ jak tom 1 (klucz po lewej, obrazek po prawej, stałe litery A–V), 0 elementów poza strefą.

## Hardcover 8,25 × 11 (prezent)

```bash
DOT_TRIM_W=8.25 python books/dot-by-letter/make_interior.py --art $V/art/src --title "Cozy Dot by Letter" \
       --subtitle "Valentine's Edition" --out $V/output/dot-by-letter-valentines_8.25x11_hardcover_interior.pdf
python books/dot-by-letter/cover/make_cover.py --pages 106 --hardcover 0.428 0.591 0.5905 8.446 11.236 … (te same --art/--front-image/--back/--spine-text/--bullet) \
       --out $V/output/dot-by-letter-valentines_8.25x11_hardcover_cover.pdf
```
Okładka 18,502 × 12,417" (wymiary jak tom 1 – ta sama liczba stron); przód zwężony o strefę zawiasu.
Print Previewer bez uwag 15.12.2026, **ISBN hardcovera 9798152968972**.
KDP: Trim 8.25 × 11, B&W white, Bleed, Matte; cena 22,99 $ / 17,99 £ / 20,99 € (tantiema ~6,30 $).

## Dane do KDP

- **Title:** `Cozy Dot by Letter: Valentine's Edition`
- **Subtitle:** `Coloring Book for Adults with 50 Hidden Pictures on Black Backgrounds: Cute Animals, Hearts, Roses and Sweet Treats`
- **Series:** `Cozy Dot by Letter`, **volume 2** (kolorowanka to nie low-content – seria dozwolona; tom 1 B0HTK3LMKB
  dopisać do serii jako volume 1)
- **Author:** Robert Tomecki
- **Description:**

  > Watch love-themed pictures appear, dot by dot!
  >
  > Every dot has a letter. Find the letter in the key, color the dot – and a cute hidden Valentine picture slowly comes to life on the black page. Relaxing, satisfying and full of hearts.
  >
  > **Inside you will find:**
  > - 50 Valentine hidden pictures: cuddly animals in love, hearts, roses, chocolates and sweet treats
  > - Bright colors that glow on black backgrounds – only the picture is colored, the background stays black
  > - The same letter means the same color in every picture – set up your markers once
  > - A clear color key on the facing page, using colors found in most marker sets
  > - One picture per sheet – marker bleed-through only touches the key page, never a picture
  > - A color test page to try your markers before you start
  > - Large 8.5 × 11 inch pages
  >
  > A sweet Valentine's Day gift for anyone who loves coloring – or a cozy treat for yourself. Volume 2 of the Cozy Dot by Letter series.

- **Keywords (7):**
  1. valentines day coloring book for adults
  2. valentine gifts for women coloring
  3. color by letter mystery coloring book
  4. dot art coloring book hearts love
  5. mystery mosaic color by number valentine
  6. valentines basket stuffers for adults
  7. love coloring book for couples relaxation
- **Categories:** Crafts, Hobbies & Home › Coloring Books for Grown-Ups › Holidays (jeśli brak – Animals);
  … › Coloring Books for Grown-Ups › Pattern; Humor & Entertainment › Puzzles & Games.
- **AI content:** obrazy – tak (Gemini / Nano Banana), tekst – nie.
- **Druk:** czarno-białe, biały papier, **bleed: TAK**, 8,5 × 11", okładka matowa.
- **Cena:** 9,99 $ (tantiema ~3,15 $ jak tom 1), bez Expanded Distribution.

## Po publikacji – checklista

ASIN-y: paperback **ASIN `B0HW9TD2FL`** · hardcover **ASIN `B0HWDX2BQ4`**
(linki: https://www.amazon.com/dp/B0HW9TD2FL · https://www.amazon.com/dp/B0HWDX2BQ4).

1. **Hardcover:** opublikować (ISBN 9798152968972, 22,99 $ / 17,99 £ / 20,99 €), seria `Cozy Dot by Letter` jako tom 2.
2. **Telegram:** `/dodaj B0HW9TD2FL Cozy Dot by Letter Valentine's` oraz `/dodaj B0HWDX2BQ4 Cozy Dot by Letter Valentine's HC`.
3. **A+** (KDP → Marketing → A+ Content Manager): treść `Cozy Dot by Letter – A+` z tomu 1
   (`books/dot-by-letter/marketing/PLAN.md`) → *Edit* → *Apply ASINs* → dopisać `B0HW9TD2FL` i `B0HWDX2BQ4`
   (przy okazji `B0HTT65Q9F` – hardcover tomu 1) → *Submit*. Ta sama treść dla całej serii.
4. **Połączenie formatów:** na stronie paperbacka muszą być oba formaty (Paperback / Hardcover). KDP łączy je sam
   do ~3 dni, gdy tytuł, autor i seria są identyczne; jeśli nie – Help → Contact Us → *Product Page* →
   *Link print formats* z oboma ASIN-ami. Sprawdzić też stronę serii (tom 1 + tom 2).
5. **Author Central:** *Claim* oba nowe ASIN-y.
6. **Reklamy** wg `books/dot-by-letter/marketing/PLAN.md` z frazami walentynkowymi (słowa kluczowe powyżej),
   gdy strona pokazuje „In stock”; **wyłączyć po 14.02**.
