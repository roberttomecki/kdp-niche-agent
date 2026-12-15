# Podsumowanie sesji (30.11–15.12.2026) – do kolejnego czatu

Repo `roberttomecki/kdp-niche-agent`. Zasady pracy: `CLAUDE.md` (zysk > obrót, każdą okładkę porównać
z konkurencją `tools/cover_lineup.py`, promocja tylko zgodna z regulaminem KDP).

## Stan repo i środowiska
- Gałąź robocza `ccr-acbb9801-w2k9ot`: **8 commitów niescalonych z `main`** (tom 2 Valentine's, hardcover,
  parametry skryptów, statusy). `main` ma w międzyczasie pracę z innej sesji (Trivia for Seniors = „książka 7”,
  Puzzle Book for Seniors = „książka 9”, Knitting Notebook) – przed scaleniem: `git merge origin/main`.
  Scalanie do `main` tylko po wyraźnym „scal” od użytkownika.
- Środowisko chmury **kdp-niche-agent**: klucz Gemini jako Network secret (`generativelanguage.googleapis.com`,
  nagłówek `x-goog-api-key`). Raz wrócił plan darmowy (limit 0 obrazków) – wtedy użytkownik musi naprawić
  billing w Google Cloud. Modele: `gemini-3.1-flash-image` (ilustracje), `gemini-3-pro-image` (Nano Banana Pro – okładki).
- Z chmury **nie ma dostępu** do Amazona, kdp.amazon.com ani VPS – dane z VPS i KDP użytkownik wkleja (zrzuty).
- VPS: `/opt/kdp-niche-agent` (cron: `run.sh` poniedziałek, `track.sh` codziennie 8:13), bot Telegram `kdp-bot`.
- Dysk Google: **Komputery › Mój laptop › KDP-materialy › ksiazki** (folder synchronizowany z laptopem).

## Agent nisz – zrobione (PR #1–#7)
Ocena wg zysku (tantiema KDP) i świeżości, kalendarz sezonowy (`kdp_agent.py season`, `/sezon`), listy Amazona
(New Releases/Best Sellers w podkategoriach US), badanie US+UK (`RESEARCH_MARKETS`), stały BSR = sprzedaż,
`/przestan` blokuje niszę na 90 dni, SQLite WAL (skan i cron się nie blokują), token bota ukryty w logach.

## Książki z tej sesji – seria „Cozy Dot by Letter” (kolejność: tom 1, tom 2; bez numerów)
| | Paperback 8,5×11 | Hardcover 8,25×11 |
|---|---|---|
| **Tom 1** `books/dot-by-letter` | Live, **ASIN B0HTK3LMKB**, ISBN 9798148117339, 9,99 $ (tantiema 3,15 $), Expanded Distribution wył. | Live, **ASIN B0HTT65Q9F**, ISBN 9798148121794, 22,99 $ / 17,99 £ / 20,99 € (6,30 $) |
| **Tom 2 Valentine's** `books/dot-by-letter-valentines` | wysłany 15.12 (In review), 9,99 $ | Previewer OK, **ISBN 9798152968972**, do publikacji: 22,99 $ / 17,99 £ / 20,99 € |

- Tom 1: A+ wysłane (paperback; dopisać ASIN hardcovera), grafiki A+/piny: `books/dot-by-letter/output/marketing/`,
  plan marketingu gotowy do wklejenia: `books/dot-by-letter/marketing/PLAN.md` (A+, Amazon Ads, Pinterest, Author Central).
- Tom 2: przód okładki z Nano Banana Pro (wariant v1, 4K), tył/grzbiet kodem; dane KDP w README tomu.

## Do zrobienia (kolejność)
1. Tom 2: po publikacji wpisać ASIN-y (paperback + hardcover) do README, `/dodaj ASIN …` w Telegramie, dodać
   oba ASIN-y do A+ (ta sama treść co tom 1), sprawdzić połączenie formatów.
2. Tom 1: dodać ASIN hardcovera do A+; Author Central (claim wszystkich książek, bio w PLAN.md); Pinterest (3 piny).
3. Amazon Ads wg PLAN.md (auto 5 $/dzień + ręczna 5 $/dzień, próg ACoS 31%); dla tomu 2 frazy walentynkowe,
   **wyłączyć po 14.02**. Przegląd co 7 dni, dobre frazy → `seeds.txt`.
4. Egzemplarz próbny (proof) tomu 1 – papier przy czarnym zadruku, kropki 4 mm.
5. Następne książki (raport 14.12): **szyfrogramy large print** (cały top indie, 6 słabych sprzedaje,
   tantiema ~3,66 $; cytaty tylko z domeny publicznej) ; tom 3 serii sezonowy – **Wielkanoc 28.03.2027**
   (okno wydania od ~28.12 do ~26.02) albo St Patrick's. Seniorzy „all in one” – sprawdzić, czy nie pokrywa
   się z „Puzzle Book for Seniors” z `main`.

## Jak robić kolejny tom serii (wszystko sparametryzowane – patrz README tomu 2)
`gen_images.py --subjects … --out … --extra "…"` → `review.py` (arkusz kontrolny, powtórki `--redo --only`)
→ `make_interior.py --art … --title … --subtitle …` (hardcover: `DOT_TRIM_W=8.25`) → okładka
`<tom>/cover/gen_front.py` (Nano Banana, wzór = okładka tomu 1) → `cover/make_cover.py --front-image … --art …
--back … --spine-text … --bullet … --out …` (hardcover: `--hardcover 0.428 0.591 0.5905 8.446 11.236`)
→ `tools/cover_lineup.py` vs konkurencja → README z danymi KDP → upload na Dysk.

## Pułapki
- KDP: opis wklejać przez **Source** jako HTML (markdown się nie renderuje); papier **White**, nie Groundwood;
  **Bleed (PDF only)**; hardcover tylko **8,25×11**; kolorowanki to nie low-content (seria dozwolona);
  bez eBooka (nie da się kolorować na Kindle).
- Nano Banana dodaje czasem tekst (np. „VOLUME 2”) – sprawdzać pisownię; obrazki z białym tłem zlewają się
  z białymi elementami – powtarzać z `--extra "background MUST be pure black"`.
