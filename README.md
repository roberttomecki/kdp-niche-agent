# KDP Niche Agent (low-content)

Narzędzie na VPS do szukania nisz na Amazon KDP:

1. **discover** – zbiera frazy z podpowiedzi wyszukiwarki Amazona (dział Books) metodą
   „alphabet soup”: `seed a…z`, `seed 0…9`, `a…z seed` oraz modyfikatory typowe dla
   low-content (`for women`, `large print`, `log book`…). Liczba trafień frazy (`hits`)
   to przybliżenie popularności – Amazon nie udostępnia publicznie wolumenu wyszukiwań.
2. **analyze** – dla najlepszych fraz pobiera wyniki wyszukiwania (liczba wyników, reklamy,
   ceny, opinie) i strony top książek (BSR, liczba stron, data wydania, czy wydawca to
   „Independently published”). Z BSR szacuje sprzedaż/dzień.
3. **Ocena niszy 0–100** – popyt (sprzedaż topu), szerokość popytu (ile książek sprzedaje),
   **„słabi, a sprzedają”** (książki z <50 opiniami i ≥0,5 szt./dzień – główny sygnał, że da
   się wejść), udział indie, minus konkurencja (liczba wyników, mediana opinii).
4. **Warstwa agenta (opcjonalna)** – Claude grupuje frazy w nisze, ocenia je, proponuje tytuły
   i 7 pól słów kluczowych KDP oraz **nowe seedy**, które idą do kolejnej rundy (`--rounds`).
5. **report** – HTML (sortowana tabela, klik w wiersz pokazuje książki z topu), CSV, JSON.
   Historia ocen zostaje w SQLite, więc kolejne uruchomienia pokazują zmiany w czasie.

## Instalacja na VPS (Ubuntu/Debian)

```bash
sudo apt install -y python3-venv
cd ~ && unzip kdp-niche-agent.zip && cd kdp-niche-agent
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
cp .env.example .env && nano .env          # klucz API, opcjonalnie proxy
cp seeds.example.txt seeds.txt && nano seeds.txt
./venv/bin/python -m pytest -q tests       # testy parserów (offline)
```

## Użycie

```bash
set -a; . ./.env; set +a
# szybki test na jednej frazie
./venv/bin/python kdp_agent.py run --seed "gratitude journal" --market us --top 10
# pełny przebieg: 2 rundy (druga na seedach zaproponowanych przez Claude)
./venv/bin/python kdp_agent.py run --seeds seeds.txt --market us de uk --top 30 --rounds 2
# kroki osobno
./venv/bin/python kdp_agent.py discover --seeds seeds.txt --market us --deep
./venv/bin/python kdp_agent.py analyze --market us --top 50 --per-keyword 10
./venv/bin/python kdp_agent.py report --market us --ai
```

Raporty lądują w `reports/`. Żeby obejrzeć HTML z VPS:
`scp vps:~/kdp-niche-agent/reports/*.html .` albo `python3 -m http.server -d reports 8080`
przez tunel SSH (`ssh -L 8080:localhost:8080 vps`).

Na rynkach DE/FR/IT/ES seedy wpisuj w języku rynku (`dankbarkeitstagebuch`, `carnet de gratitude`).

## Sygnały sprzedaży i historia

- **„Kupione/mies.”** – suma odznak Amazona „X+ bought in past month” z topu wyników. To twarda
  (choć zaniżona) informacja o sprzedaży; gdy jest, wzmacnia ocenę popytu.
- **Historia** – przy każdym przebiegu agent zapisuje BSR, opinie, cenę i odznakę każdej książki
  z topu (maks. raz na dobę). Po kilku cotygodniowych przebiegach widać, czy sprzedaż jest stała:
  ```bash
  ./venv/bin/python kdp_agent.py history --keyword "password log book large print"
  ./venv/bin/python kdp_agent.py history --asin B0XXXXXXXX
  ```

## Przesiew i rotacja fraz (domyślnie w run.sh)

- `--rotate 10` – z dużej listy `seeds.txt` agent bierze co tydzień inne 10 fraz bazowych
  (lista ~130 pomysłów w `seeds.example.txt`), więc w kilka tygodni przechodzi setki nisz.
- `--screen 120` – najpierw szybki przesiew 120 fraz: tylko 1 strona wyników na frazę
  (liczba wyników, opinie, ceny, odznaki „bought in past month”), a pełna analiza z BSR
  tylko dla `--top 30` najlepszych. Obciążenie Amazona podobne jak wcześniej.
- Wyniki przesiewu: `kdp przesiew` (albo `kdp_agent.py screens`).
- Zmienne w `.env`: `ROTATE`, `SCREEN`, `TOP`.

## Zysk, świeżość, sezon, nowe tematy

- **Ocena liczy zysk, nie obrót.** Z ceny, liczby stron i formatu agent szacuje tantiemę KDP
  (50% ceny poniżej 9,99 $, 60% od 9,99 $, minus druk; `royalty()` w `kdp/score.py`). Nisza z książkami
  po 5,99 $ traci do 30% oceny. Kolumny raportu: **Zysk $/dzień top**, **Tantiema $/szt.**
- **„Nowe (<1 rok), a sprzedają”** – książki wydane w ostatnim roku, które już mają sprzedaż. Najmocniejszy
  dowód, że nowa pozycja wejdzie; podbija ocenę razem ze „słabymi, a sprzedają”.
- **Kalendarz sezonowy** (`kdp/season.py`): `run` dokłada frazy świąt, które wypadają za 30–90 dni
  (na tyle trzeba wydać przed szczytem). Podgląd: `kdp_agent.py season` albo `/sezon` w Telegramie.
- **Listy Amazona** (`kdp/trending.py`): `run` czyta New Releases i Best Sellers (na US także podkategorie
  z notesami: Crafts, Self-Help, Humor & Entertainment, Children's, Health, Business, Reference), wybiera
  tytuły low-content i robi z nich frazy bazowe (do 10 na przebieg).
  Podkategorie dopisz w `trending.txt` (URL z przeglądarki, jeden na linię). Wyłączenie: `--no-extra`.
- **Rynki**: `run.sh` bada domyślnie `us uk` (zmienna `RESEARCH_MARKETS`). Książka po angielsku i tak
  sprzedaje się w UK, a konkurencja jest tam mniejsza. Obserwacja nisz i Twoich książek dalej
  używa `MARKETS`.
- **Sygnał sprzedaży** w obserwacji nisz liczy też BSR stale odpowiadający ≥1 szt./dzień – wcześniej
  bestsellery bez spadków BSR wypadały jak martwe.

## Okładka kontra konkurencja

Przed publikacją każdej okładki:

```bash
./venv/bin/python tools/cover_lineup.py --keyword "fraza główna" --cover books/<książka>/output/<front>.png
```

Wynik `reports/lineup_<fraza>.png`: nasza okładka w czerwonej ramce obok top 10 wyników, w rozmiarze
desktop (~218 px) i telefon (~110 px). Bez dostępu do Amazona: `--competitors plik1.jpg plik2.jpg …`.

## Twoje książki (watch.txt)

`watch.txt` – Twoje opublikowane książki, jedna na linię: `ASIN nazwa` (wzór: `watch.example.txt`).
Przy każdym przebiegu `run` agent zapisuje ich BSR, opinie i cenę (maks. raz na dobę).
Podgląd: `kdp moje` (albo `kdp_agent.py mine`), ręczny zapis: `kdp_agent.py track`.

## Powiadomienia Telegram

1. W Telegramie: @BotFather → `/newbot` → token; napisz do swojego bota „start”.
2. Na VPS w `.env`: `TELEGRAM_TOKEN=…`, potem `kdp_agent.py telegram` (sam dopisze `TELEGRAM_CHAT_ID` i wyśle test).
3. Cron codziennie: `13 8 * * * /opt/kdp-niche-agent/track.sh` (8:13 UTC).

Powiadomienia: pierwszy BSR (pierwsza sprzedaż), BSR lepszy o ponad połowę (kolejna sprzedaż), nowa opinia.

## Cron (np. co poniedziałek o 3:17)

```
17 3 * * 1  /home/USER/kdp-niche-agent/run.sh
```
`run.sh` czyta z `.env` także `MARKETS="us de"`, `TOP`, `ROUNDS`.

## Blokady Amazona – ważne

- **Autocomplete** to lekki endpoint JSON i zwykle działa z VPS bez problemu.
- **Strony wyszukiwania i produktów** Amazon często blokuje dla adresów IP centrów danych
  (CAPTCHA/503). Narzędzie wykrywa to, zapisuje stronę do `debug/` i po kilku blokadach
  przerywa. Rozwiązania (w `.env`): większe `KDP_DELAY`, `KDP_PROXY` (proxy rezydencjalne)
  albo `KDP_FETCH_TEMPLATE` (np. ScraperAPI, ScrapingBee – płatne, ale stabilne).
- Wszystko jest cache'owane (SERP 24 h, produkty i autocomplete 72 h), więc powtórki są tanie.
- Scrapowanie jest niezgodne z regulaminem Amazona – trzymaj niski wolumen.

Koszt jednej frazy: 1 strona wyszukiwania + do `--per-keyword` stron produktów (z cache'em
dużo mniej, bo te same książki wracają w wielu frazach). 30 fraz × 10 ≈ 300 stron ≈ 25–40 min
przy `KDP_DELAY=5`.

## Bramka domowa: Luckfox Pico Ultra (gdy Amazon blokuje IP VPS-a)

Amazon blokuje adresy serwerowe. Rozwiązanie: mała płytka w domu działa jako proxy,
a cała logika zostaje na VPS. Luckfox sam zestawia **odwrotny tunel SSH** do VPS-a, więc
na routerze nie otwierasz żadnych portów. Na VPS proxy jest dostępne tylko pod
`127.0.0.1:8888`, a konto `kdptunnel` nie ma powłoki i może wystawić wyłącznie ten jeden port.

```
VPS: kdp_agent.py --> 127.0.0.1:8888 ==tunel SSH==> Luckfox: tinyproxy --> Amazon (domowe IP)
```

1. **Luckfox** (obraz Ubuntu, kabel do routera), jako root:
   ```bash
   git clone https://github.com/roberttomecki/kdp-niche-agent.git && cd kdp-niche-agent
   sudo bash deploy/luckfox/setup_luckfox.sh ADRES_IP_VPS
   ```
   Na końcu wypisze komendę z kluczem publicznym – skopiuj ją.
2. **VPS**, jako root, w katalogu `/opt/kdp-niche-agent` (po `git pull`):
   ```bash
   sudo bash deploy/vps/setup_vps_tunnel.sh 'ssh-ed25519 AAAA... kdp-tunnel@luckfox'
   ```
3. **Luckfox**: `systemctl restart kdp-tunnel`
4. **VPS**, test – ma pokazać Twój domowy IP:
   ```bash
   curl -s -x http://127.0.0.1:8888 https://api.ipify.org ; echo
   ```
5. **VPS**: w `.env` ustaw `KDP_PROXY=http://127.0.0.1:8888` i uruchom agenta jak zwykle.

Dostęp do Luckfoxa z VPS (niezależnie od tego, w jakiej sieci stoi): `kdp luckfox`
(albo `ssh luckfox`) – tunel wystawia też jego SSH na VPS pod `127.0.0.1:2222`.

Diagnostyka na Luckfoxie: `systemctl status kdp-tunnel tinyproxy --no-pager`,
`journalctl -u kdp-tunnel -n 50`. Tunel sam się odnawia po zaniku sieci lub restarcie.
Proxy przepuszcza tylko HTTPS (port 443). Nie zmniejszaj `KDP_DELAY` – domowe IP też można
„spalić” zbyt szybkim scrapowaniem.

## Gdy parser przestanie działać

Amazon co jakiś czas zmienia HTML. Objaw: w logu „0 wyników sparsowanych” albo puste BSR.
Poprawki robi się tylko w `kdp/parse.py`; zapisany HTML jest w `debug/`. Dodaj go jako
fixture do `tests/fixtures/` i dopisz test.

## Jak czytać wyniki

- **Ocena** to porównanie nisz między sobą, nie prognoza zarobku. Krzywa BSR→sprzedaż
  (`kdp/score.py`) jest zgrubna; na rynkach poza USA skalowana mnożnikiem z `kdp/markets.py`.
- Najcenniejsza kolumna to **„Słabi, a sprzedają”**: ≥2–3 w top 10 oznacza, że nowa książka
  bez opinii ma realną szansę.
- **Popularność AC** wysoka + mało wyników = długi ogon wart sprawdzenia ręcznie.
- Gdy zaczniesz kampanie Amazon Ads, raport „Search term” daje prawdziwe frazy klientów –
  można je wrzucić jako seedy.

## Struktura

```
kdp_agent.py      CLI
kdp/markets.py    rynki (domena, marketplace id, mnożnik sprzedaży)
kdp/http.py       pobieranie: cache, opóźnienia, retry, CAPTCHA, proxy
kdp/discover.py   autocomplete / alphabet soup
kdp/parse.py      parsery SERP i stron produktów
kdp/score.py      BSR -> sprzedaż, tantiema, ocena niszy
kdp/season.py     kalendarz świąt i sezonów
kdp/trending.py   nowe tematy z list Amazona (New Releases, Best Sellers, podkategorie)
tools/cover_lineup.py  okładka obok top 10 konkurencji
kdp/analyze.py    analiza jednej frazy
kdp/llm.py        warstwa Claude (wnioski + nowe seedy)
kdp/report.py     HTML/CSV/JSON
```

## Bot Telegram – komendy

Po `kdp_agent.py telegram` (token + chat_id w `.env`) zainstaluj bota jako usługę:

    sudo bash /opt/kdp-niche-agent/deploy/vps/install_bot.sh

Komendy w Telegramie: `/sprawdz`, `/moje`, `/raport`, `/przesiew`, `/status`, `/dodaj ASIN nazwa`, `/pomoc`.
Bot odpowiada tylko na Twój czat (TELEGRAM_CHAT_ID). Stan: `kdp bot`, po aktualizacji kodu: `kdp bot restart`.
