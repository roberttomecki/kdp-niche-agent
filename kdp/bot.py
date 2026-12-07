"""Bot Telegram: odpowiada na Twoje komendy (/sprawdz, /moje, /raport …).

Działa w pętli (long polling) – uruchamia go usługa systemd kdp-bot.
Odpowiada wyłącznie na wiadomości z czatu TELEGRAM_CHAT_ID; wszystkie inne pomija.
"""
import logging
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

from kdp import notify
from kdp.db import DB
from kdp.http import Fetcher
from kdp.screen import latest_screens
from kdp.watch import add_to_watchlist, load_watchlist, track_watchlist
from kdp.nichewatch import add_niche, niche_trends, remove_niche

log = logging.getLogger("kdp")

COMMANDS = [
    ("sprawdz", "sprawdź teraz moje książki na Amazonie"),
    ("moje", "historia moich książek (BSR, opinie, cena)"),
    ("raport", "najlepsze nisze z ostatniej analizy"),
    ("przesiew", "najlepsze frazy z ostatniego przesiewu"),
    ("status", "czy działa tunel i kiedy był ostatni przebieg"),
    ("dodaj", "dodaj książkę: /dodaj ASIN nazwa"),
    ("nisze", "sygnały sprzedaży w obserwowanych niszach"),
    ("obserwuj", "obserwuj niszę codziennie: /obserwuj fraza"),
    ("przestan", "przestań obserwować: /przestan fraza"),
    ("sezon", "jakie święta/sezony obsłużyć teraz"),
    ("history", "historia topu frazy jako plik: /history fraza"),
    ("lineup", "okładka vs top 10: /lineup katalog-ksiazki fraza"),
    ("skan", "przebieg na nowych frazach: /skan fraza1, fraza2"),
    ("pomoc", "lista komend"),
]
HELP = ("Komendy:\n" + "\n".join(f"/{c} – {d}" for c, d in COMMANDS)
        + "\n\nNazwy możesz pisać bez polskich znaków, np. /sprawdz.")


def _api(method: str, **params):
    url = notify.API.format(token=os.environ["TELEGRAM_TOKEN"], method=method)
    r = requests.post(url, data=params, timeout=params.get("timeout", 0) + 20)
    r.raise_for_status()
    return r.json().get("result")


def _fmt_int(v):
    return f"{v:,}".replace(",", " ") if isinstance(v, (int, float)) and v else "brak"


def _recent(rows, ts_of, days=2):
    """Tylko wyniki z ostatniego przebiegu (± kilka dni), bez starych z całej bazy."""
    if not rows:
        return rows
    newest = max(ts_of(r) for r in rows)
    return [r for r in rows if ts_of(r) >= newest - days * 86400]


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60] or "wynik"


def _tail(path: Path, n: int = 1) -> str:
    try:
        lines = [l for l in path.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
        return "\n".join(lines[-n:]) or "pusty"
    except FileNotFoundError:
        return "brak logu"


class Bot:
    def __init__(self, root: Path, db_path: Path, watch: Path, market: str = "us", niches: Path | None = None):
        self.root, self.db_path, self.watch, self.market = root, db_path, watch, market
        self.niches = niches or root / "nisze.txt"

    def _db(self):
        return DB(self.db_path)

    # --- komendy -------------------------------------------------------------
    def cmd_pomoc(self, arg):
        return HELP

    cmd_start = cmd_pomoc

    def cmd_sprawdz(self, arg):
        books = load_watchlist(self.watch)
        if not books:
            return "Lista książek jest pusta. Dodaj: /dodaj ASIN nazwa"
        notify.send(f"Sprawdzam {len(books)} książk{'ę' if len(books) == 1 else 'i'} na Amazonie, chwilę…")
        db = self._db()
        res = track_watchlist(Fetcher(db, debug_dir=self.root / "debug"), db, self.market, self.watch, ttl_h=0.5)
        out = []
        for r in res:
            if r.get("error"):
                out.append(f"• {r['label']}: {r['error']}")
                continue
            bsr = _fmt_int(r.get("bsr"))
            if not r.get("bsr"):
                bsr += " (jeszcze bez sprzedaży)"
            price = f"${r['price']:.2f}" if r.get("price") else "brak"
            out.append(f"• {r['label']}\n  BSR: {bsr}\n  opinie: {r.get('reviews') or 0}, cena: {price}"
                       f"\n  https://www.amazon.com/dp/{r['asin']}")
        return "\n".join(out) or "Brak wyników."

    def cmd_moje(self, arg):
        books = load_watchlist(self.watch)
        if not books:
            return "Lista książek jest pusta. Dodaj: /dodaj ASIN nazwa"
        db, out = self._db(), []
        for asin, label in books:
            hist = db.product_history(self.market, asin)[-7:]
            out.append(f"📘 {label or asin}")
            if not hist:
                out.append("  brak danych – użyj /sprawdz")
            for ts, bsr, rev, price, _b, _t in hist:
                out.append(f"  {time.strftime('%d.%m', time.localtime(ts))}: BSR {_fmt_int(bsr)}, opinie {rev or 0}")
        return "\n".join(out)

    def cmd_raport(self, arg):
        n = int(arg) if arg.isdigit() else 10
        rows = self._db().latest_niches(self.market)
        rows = _recent(rows, lambda r: time.mktime(time.strptime(r["analyzed_at"], "%Y-%m-%d")))[:n]
        if not rows:
            return "Brak analizy – pełny przebieg robi się w poniedziałki."
        out = [f"Najlepsze nisze (dane z {rows[0].get('analyzed_at', '?')}):"]
        for i, r in enumerate(rows, 1):
            out.append(f"{i}. {r['keyword']} – ocena {r['score']:.0f}, {r.get('verdict', '')}"
                       f"\n   słabi sprzedający: {r.get('weak_sellers', '-')}, mediana opinii: {r.get('median_reviews', '-')}")
        return "\n".join(out)

    def cmd_przesiew(self, arg):
        n = int(arg) if arg.isdigit() else 15
        rows = _recent(latest_screens(self._db(), self.market, 1000), lambda r: r[3])[:n]
        if not rows:
            return "Brak przesiewu."
        out = ["Najlepsze frazy z przesiewu:"]
        for i, (k, s, d, t) in enumerate(rows, 1):
            out.append(f"{i}. {k} – {s:.0f} (kupione/mies.: {d.get('badges_sum', 0)}, słabe: {d.get('low_review_books', 0)})")
        return "\n".join(out)

    def cmd_status(self, arg):
        proxy = os.getenv("KDP_PROXY")
        if proxy:
            try:
                ip = requests.get("https://api.ipify.org", proxies={"http": proxy, "https": proxy}, timeout=15).text
                tunnel = f"działa ✅ (IP {ip})"
            except requests.RequestException:
                tunnel = "NIE DZIAŁA ❌ – sprawdź Luckfoxa"
        else:
            tunnel = "nieustawiony (brak KDP_PROXY)"
        return (f"Tunel przez Luckfoxa: {tunnel}\n\n"
                f"Ostatni przebieg:\n{_tail(self.root / 'logs' / 'run.log')}\n\n"
                f"Ostatnie sprawdzenie książek:\n{_tail(self.root / 'logs' / 'track.log')}")

    def cmd_dodaj(self, arg):
        asin, _, label = arg.strip().partition(" ")
        if not asin:
            return "Użycie: /dodaj ASIN nazwa\nnp. /dodaj B0XXXXXXXX Mileage Log Book"
        return add_to_watchlist(self.watch, asin, label.strip())

    def cmd_nisze(self, arg):
        days = int(arg) if arg.isdigit() else 14
        return niche_trends(self._db(), self.market, self.niches, days)

    def cmd_sezon(self, arg):
        from kdp.season import season_text
        return season_text()

    def cmd_obserwuj(self, arg):
        return add_niche(self.niches, arg)

    def cmd_przestan(self, arg):
        return remove_niche(self.niches, arg)

    # --- polecenia z konsoli (tylko te, żadnej dowolnej powłoki) ------------------
    def _py(self, *args, timeout=900):
        """Uruchom skrypt agenta; argumenty jako lista, więc tekst z czatu nie trafia do powłoki."""
        r = subprocess.run([sys.executable, *args], cwd=self.root, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr

    def cmd_history(self, arg):
        if not arg or len(arg) > 120:
            return "Użycie: /history fraza   albo   /history B0XXXXXXXX"
        flag = "--asin" if re.fullmatch(r"[A-Z0-9]{10}", arg) else "--keyword"
        code, out, err = self._py("kdp_agent.py", "history", flag, arg if flag == "--asin" else arg.lower())
        if code:
            return f"Błąd history:\n{err[-800:]}"
        path = self.root / "reports" / f"history_{_slug(arg)}.txt"
        path.parent.mkdir(exist_ok=True)
        path.write_text(out, encoding="utf-8")
        return None if notify.send_file(path, f"history: {arg}") else "Nie udało się wysłać pliku."

    def cmd_lineup(self, arg):
        book, _, kw = arg.partition(" ")
        # nowe książki przychodzą z GitHuba – pobierz je przed porównaniem (tylko fast-forward)
        subprocess.run(["git", "pull", "--ff-only", "-q"], cwd=self.root, capture_output=True, timeout=60)
        books = sorted(p.name for p in (self.root / "books").iterdir() if p.is_dir())
        if book not in books or not kw.strip():
            return "Użycie: /lineup katalog-ksiazki fraza\nKatalogi: " + ", ".join(books)
        covers = sorted((self.root / "books" / book / "output").glob("*_cover_front.png"))
        if not covers:
            return f"Brak okładki *_cover_front.png w books/{book}/output"
        out = self.root / "reports" / f"lineup_{_slug(kw)}.png"
        notify.send(f"Pobieram top 10 dla „{kw.strip()}”, chwilę…")
        code, _o, err = self._py("tools/cover_lineup.py", "--keyword", kw.strip(), "--cover", str(covers[0]),
                                 "--out", str(out))
        if code:
            return f"Błąd lineup:\n{err[-800:]}"
        return None if notify.send_file(out, f"lineup: {kw.strip()}") else "Nie udało się wysłać pliku."

    def cmd_skan(self, arg):
        seeds = [s.strip().lower() for s in arg.split(",") if s.strip()][:40]
        if not seeds:
            return "Użycie: /skan fraza1, fraza2, …  (do 40 fraz)\nPełny przebieg na tych frazach w tle (~1 h)."
        busy = subprocess.run(["pgrep", "-f", "kdp_agent.py run"], capture_output=True).returncode == 0
        if busy:
            return "Przebieg już trwa – spróbuj, gdy się skończy."
        path = self.root / "seeds_skan.txt"
        path.write_text("\n".join(seeds) + "\n", encoding="utf-8")
        with open(self.root / "seeds.txt", "a", encoding="utf-8") as fh:   # na stałe do rotacji
            fh.write("\n" + "\n".join(seeds) + "\n")
        log_f = open(self.root / "logs" / "run.log", "a")
        subprocess.Popen([sys.executable, "kdp_agent.py", "run", "--seeds", str(path), "--market", self.market,
                          "--top", "30", "--screen", "120", "--rounds", "2"],
                         cwd=self.root, stdout=log_f, stderr=log_f, start_new_session=True)
        return f"Ruszył przebieg na {len(seeds)} frazach (~1 h). Potem: /raport"

    # --- pętla ---------------------------------------------------------------
    def handle(self, text: str) -> str:
        cmd, _, arg = text.strip().partition(" ")
        cmd = cmd.lstrip("/").split("@")[0].lower()
        cmd = cmd.translate(str.maketrans("ąćęłńóśźż", "acelnoszz"))
        fn = getattr(self, f"cmd_{cmd}", None)
        if not fn:
            return "Nie znam tej komendy.\n\n" + HELP
        try:
            return fn(arg.strip())
        except Exception as e:   # bot ma działać dalej mimo błędu jednej komendy
            log.exception("Błąd komendy %s", cmd)
            return f"Błąd: {e}"

    def run(self):
        if not notify.configured():
            raise SystemExit("Brak TELEGRAM_TOKEN / TELEGRAM_CHAT_ID w .env – najpierw: kdp_agent.py telegram")
        owner = str(os.environ["TELEGRAM_CHAT_ID"])
        try:
            import json
            _api("setMyCommands", commands=json.dumps([{"command": c, "description": d} for c, d in COMMANDS]))
        except requests.RequestException as e:
            log.warning("setMyCommands: %s", notify.safe(e))
        log.info("Bot działa – czekam na komendy.")
        offset = None
        while True:
            try:
                params = {"timeout": 50}
                if offset:
                    params["offset"] = offset
                updates = _api("getUpdates", **params) or []
            except requests.RequestException as e:
                log.warning("Telegram: %s – ponawiam za 10 s", notify.safe(e))
                time.sleep(10)
                continue
            for upd in updates:
                offset = upd["update_id"] + 1
                msg = upd.get("message") or {}
                text = msg.get("text")
                if not text:
                    continue
                if str(msg.get("chat", {}).get("id")) != owner:
                    log.warning("Pomijam wiadomość z obcego czatu %s", msg.get("chat", {}).get("id"))
                    continue
                log.info("Komenda: %s", text[:60])
                reply = self.handle(text)
                if not reply:          # komenda sama wysłała plik
                    continue
                for i in range(0, len(reply), 4000):
                    notify.send(reply[i:i + 4000])
