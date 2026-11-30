# Coin Collecting Treasure Hunt for Kids – 8,5 × 11" (KDP paperback) · książka 5

**Nisza** (obserwacja agenta, `/nisze` 30.11.2026): *coin collecting treasure hunt for kids* – ✅ 6/10 książek
z topu sprzedało, 10 sygnałów w 6 dni (najmocniejsza z pierwszej piątki). `kdp history` 30.11:
poradniki dla dzieci za 13–21 $ z BSR 33–120 tys.; **„The Complete Coin Collecting Handbook for Kids” z 0 opinii
sprzedaje ~2–3 szt./dzień za 12,99 $** (BSR 75–108 tys.). Czysty low-content (word search) leży (BSR 1,8 mln),
więc to **hybryda**: krótki poradnik + wyzwania + listy kontrolne + dziennik. Sygnał „Coin Collecting Mystery”
z `/nisze` to kalendarz adwentowy z monetami (produkt fizyczny) – nie dla nas.

## Generowanie
```bash
python make_interior.py                          # output/…_interior.pdf (104 strony)
python cover/make_cover_kids.py --pages 104      # output/…_cover.pdf – OKŁADKA DO KDP: wariant „detective” (MAIN)
python cover/make_cover_kids.py --variant map    # inne warianty → output/variants/ (sunburst, map, burst)
# (stara wersja φ „Golden Hoard”: cover/make_cover_golden.py – nadpisuje ten sam plik, nie używać do KDP)
python marketing/make_marketing.py               # output/marketing/ – A+, mockupy, piny
python ../../series/golden-stitch/check_pdf.py output/coin-hunt-log-book_8.5x11_interior.pdf \
       --gutter 0.625 --outer 0.5 --top 0.5 --bottom 0.5   # wynik: 0 poza marginesami, fonty osadzone
```
**Fakty o monetach** są w `coin_data.py` (źródła: US Mint – programy ćwierćdolarówek, koniec produkcji centa
12.11.2025, program Semiquincentennial 2026: pięć ćwierćdolarówek Mayflower Compact, Revolutionary War,
Declaration of Independence, U.S. Constitution, Gettysburg Address – ostatnia w obiegu od 21.10.2026).

**Wnętrze (104 strony, czarno-białe):** tytułowa z polem „belongs to”; jak korzystać + rangi; budowa monety
(diagram); znaki mennic P/D/S/W + ćwiczenie; nasze monety (koła w skali 1:1, tabela, „Goodbye penny”, „Happy 250th”);
stan zachowania (5 stopni); zasady opieki + obietnica kolekcjonera; gdzie szukać + zestaw łowcy;
przewodnik po skarbach (srebro, pszeniczne centy, stalowy cent 1943, wojenne 5¢, Bicentennial, W, błędy);
**50 wyzwań** (1–3 gwiazdki, tablica wyników, max 88 gwiazdek, rangi Rookie → Master Coin Hunter), 2 na stronie,
z kołem na odcisk; listy: 50 stanów + D.C. i terytoria (P/D), 56 America the Beautiful, 20 American Women + 5 z 2026,
monety specjalne, centy 1959–2025; **dziennik znalezisk** 34 strony (680 wpisów); **20 stron „Star Find”**
(odciski awersu i rewersu); wymiany (2), coin roll hunts, lista marzeń, notatki, dyplom.
Kroje: Fraunces + Atkinson Hyperlegible Next (OFL). Marginesy: grzbiet 0,625", reszta 0,5".

**OKŁADKA DO KDP (wybór Roberta 30.11): „Detektyw z lupą”** (`--variant detective`, stała `MAIN`): granatowe nocne niebo
z gwiazdkami, żółty wypukły tytuł, „TREASURE HUNT” biały, „for Kids” żółty, ogromna lupa ze złotą monetą „LIBERTY 1776 ~ 2026”
i zaznaczonym znakiem D, czerwona odznaka „50 challenges inside!”. Tył w tym samym granacie.
Warianty powstały wg skilla **graphic-designer** (3 kierunki, 1 kolor dominujący + 1 akcent, 2 kroje, squint test):
`map` (mapa skarbów), `burst` (eksplozja monet), `sunburst` (pierwsza wersja). Porównanie: `output/variants/porownanie_okladek.png`.
Ten sam środek z drugą okładką jako osobna książka = duplikat treści (ryzyko dla konta) – NIE wydajemy. Druga okładka → ewentualny tom 2
z nową treścią (książka z treścią może być w serii KDP).

**Pierwsza wersja ilustrowana (wariant `sunburst`):**
`cover/make_cover_kids.py`, skill canvas-design, filozofia `cover/PHILOSOPHY.md` („Sunburst Hoard”).
Promienie słońca w morskim turkusie, wypukły tytuł „COIN COLLECTING” (Luckiest Guy, żółty z granatowym konturem
i wytłoczeniem 3D), czerwona wstęga „TREASURE HUNT”, „for Kids” (Baloo 2), otwarta skrzynia skarbów z kopcem monet,
lupa z powiększoną monetą „LIBERTY 1776 ~ 2026” i zaznaczonym znakiem mennicy D, odznaka „50 challenges inside!”,
granatowy pasek „Mint marks • Quarter checklists • Coin log • New 2026 coins”. Bez rysowanych dzieci i zwierząt
(postacie rysowane kodem wyglądają karykaturalnie – jeśli Robert dostarczy ilustrację, można ją dodać).
Tył: hasło „Every coin has a story. Go find it!”, panel z opisem i listą. Cała okładka jako SVG → PNG 300 dpi → PDF.
Fonty: `cover/fonts/` (Luckiest Guy – Apache 2.0, Baloo 2 – OFL). Grzbiet granatowy bez tekstu.
Prawy dolny róg tyłu wolny na kod kreskowy.
Poprzednia okładka φ „Golden Hoard” (`cover/golden_hoard.js`, `make_cover_golden.py`) zostaje jako tło grafik marketingowych.

## Ustawienia w KDP
- **Language:** English. **Low-content book: NIE** (jest treść edukacyjna). **Large-print:** NIE
- **ISBN:** to nie jest low-content, więc KDP wymaga ISBN → **„Get a free KDP ISBN”**
- **Reading age:** 8–12. **Author:** Robert Tomecki
- **Series:** brak (opcjonalnie: książki z treścią MOGĄ być w serii KDP – na razie nie zakładamy)
- **Ink and paper:** Black & white, white paper. **Trim:** 8.5 × 11 in. **Bleed:** No bleed. **Cover:** Matte
- **AI-generated content:** Yes – tekst (Claude) i obrazy (okładka i grafiki generowane kodem napisanym przez AI)
- **Cena: 12,99 $** (konkurencja 12,99–21 $). Dokładny koszt druku pokaże KDP w Pricing (8,5 × 11 to duży format,
  104 strony): szacunkowo 2,3–2,9 $, tantiemy ≈ **4,9–5,5 $**
- Kategorie (wpisz w wyszukiwarce kategorii): **Juvenile Nonfiction › Hobbies**, **Juvenile Nonfiction › Activity Books**,
  **Juvenile Nonfiction › Business & Economics** (pieniądze). Jeśli jest „Collecting” – weź ją zamiast trzeciej.

## Listing
**Title:** Coin Collecting Treasure Hunt for Kids
**Subtitle:** A Pocket-Change Coin Hunting Book with 50 Challenges, State and National Park Quarter Checklists, Mint Marks, Coin Condition Guide and Collector's Log

**Description** (wklej w trybie Source jako HTML, żeby punktory były poprawne):
```html
<p><b>Pocket change is full of hidden treasure.</b> Silver dimes, wheat pennies, rare W quarters and the brand-new 1776 ~ 2026 coins are still out there. This book turns young collectors into real coin detectives.</p>
<p><b>Inside:</b></p>
<ul>
<li><b>Coin basics made simple:</b> parts of a coin, mint marks P, D, S and W, real-size coin chart, coin condition from Worn to Uncirculated and golden rules of coin care</li>
<li><b>50 Coin Hunt Challenges</b> from easy to legendary: birthday coins, wheat pennies, war nickels, W quarters and all five 2026 quarters. Earn stars, climb the ranks and win the Master Coin Hunter certificate</li>
<li><b>Checklists:</b> 50 State Quarters with D.C. and territories, all 56 America the Beautiful national park quarters, 20 American Women quarters, the 2026 Semiquincentennial quarters, special coins and a penny year hunt from 1959 to 2025</li>
<li><b>Treasure Spotter's Guide:</b> what to look for in pocket change and coin rolls</li>
<li><b>Coin Finds Log</b> with room for 680 finds, 20 Star Find pages for coin rubbings, a trade log and a wish list</li>
</ul>
<p>8.5 x 11 inches, 104 pages, black and white interior. For ages 8 to 12 and beginner collectors of any age.</p>
<p>A great gift for birthdays and holidays, and a fun way to spend time together with parents and grandparents.</p>
```

**Słowa kluczowe (7 pól):**
1. coin collecting book for kids beginners
2. coin collecting supplies for kids
3. coin collector gifts for boys and girls
4. state quarter collection book
5. penny collecting book error coins
6. coin collecting activity book ages 8-12
7. numismatic journal young collectors

## Marketing (zasada: przy każdej książce)
- **A+** (`output/marketing/`): 1) Standard Image Header With Text → `aplus_1_header_1940x1200.jpg`;
  2) Standard Three Images & Text → `aplus_2a/2b/2c_square_1200.jpg` (podpisy: „50 challenges”, „Learn like a pro”,
  „Collect them all” – teksty jak na grafikach); 3) Standard Image & Dark Text Overlay → `aplus_3_banner_1940x600.jpg`.
- **Mockupy:** `mockup_cover_2000.jpg`, `mockup_spread_2400x1600.jpg`.
- **Pinterest (3 piny 1000×1500):** „Pocket change is hidden treasure”, „Look inside / A coin hunt for every week”,
  „P, D, S or W? Read a mint mark”. Opisy pinów: zdanie z pinu + „Coin collecting book for kids 8–12” + link do Amazona.
- **Po publikacji:** `/dodaj ASIN Coin Collecting Treasure Hunt for Kids` w bocie.
- Sezon: prezenty świąteczne (do ~15.12), potem cały rok (urodziny, wakacje). Amazon Ads: opcjonalnie mała
  kampania auto po pierwszych opiniach.
