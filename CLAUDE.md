# Zasady projektu KDP

Cel: maksymalny zysk ze sprzedaży książek na Amazon KDP (nie obrót, nie liczba tytułów).

## Grafiki – zawsze porównuj z konkurencją
- Każdą okładkę (i jej warianty) przed uznaniem za gotową zestaw z top 10 konkurencji dla głównej frazy:
  `python tools/cover_lineup.py --keyword "<fraza>" --cover <front.png>` (bez dostępu do Amazona:
  `--competitors` z pobranymi okładkami). Obejrzyj wynik i oceń w rozmiarze miniatury (desktop i telefon):
  czytelność tytułu, kontrast, czy wyróżnia się w rzędzie, czy wygląda co najmniej tak profesjonalnie jak top 3.
- Jeśli okładka przegrywa z konkurencją – popraw ją przed publikacją i powtórz porównanie.
- To samo dla grafik A+ i pinów: porównaj z A+ książek z topu, jeśli są dostępne.

## Promocja – tylko zgodnie z regulaminem KDP
- Wolno: Amazon Ads (frazy z raportu „Search term” wracają do seeds.txt), A+ Content, Author Central,
  dodatkowe formaty (twarda oprawa, inny rozmiar), Pinterest/social, testy ceny, rynki UK/CA/AU/DE.
- Nigdy: kupowane lub wymieniane opinie, znaki towarowe w tytule/słowach kluczowych, upychanie słów
  kluczowych w tytule, wprowadzające w błąd opisy. Grozi to zamknięciem konta.

## Wybór niszy
- Ranking agenta liczy zysk (tantiema × sprzedaż), świeże książki, które sprzedają, i sezon (`kdp_agent.py season`).
- Książki sezonowe wydawaj 30–90 dni przed szczytem.
