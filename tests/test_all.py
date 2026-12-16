import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kdp.parse import parse_serp, parse_product, to_price
from kdp.discover import parse_suggestions, expand_seed
from kdp.score import sales_per_day, score_niche
from kdp.db import DB
from kdp.markets import get_market
from kdp import analyze
from kdp.report import write_html

FX = Path(__file__).parent / "fixtures"

def test_serp():
    r = parse_serp((FX / "serp.html").read_text())
    assert r["total_results"] == 3000
    assert [i["asin"] for i in r["items"]][:2] == ["B0SPONS001", "B0AAAA0001"]
    assert r["items"][0]["sponsored"] and not r["items"][1]["sponsored"]
    assert r["items"][1]["reviews"] == 12345 and r["items"][1]["price"] == 7.99
    assert r["items"][1]["rating"] == 4.7
    assert r["items"][3]["reviews"] == 0

def test_product():
    p = parse_product((FX / "product_us.html").read_text())
    assert p["bsr"] == 48213 and p["pages"] == 120 and p["indie"] and p["reviews"] == 23
    assert "2025" in p["pub_date"]
    d = parse_product((FX / "product_de.html").read_text())
    assert d["bsr"] == 12345 and d["reviews"] == 1204 and d["pages"] == 110

def test_price():
    assert to_price("6,99 €") == 6.99 and to_price("$1,234.50") == 1234.5 and to_price("1.234,50 €") == 1234.5

def test_sales_curve():
    assert 3.5 < sales_per_day(50_000) < 4.5
    assert sales_per_day(10) > sales_per_day(1000) > sales_per_day(1_000_000) > 0
    assert sales_per_day(None) == 0

def test_score_orders_niches():
    easy = [{"bsr": 40_000, "reviews": 10, "price": 9.99, "indie": True}] * 6 + [{"bsr": 900_000, "reviews": 5}] * 4
    hard = [{"bsr": 2_000, "reviews": 5000, "price": 7}] * 10
    dead = [{"bsr": 4_000_000, "reviews": 2}] * 10
    se, sh, sd = (score_niche(x, t, 1.0, 5) for x, t in [(easy, 800), (hard, 60000), (dead, 300)])
    assert se["score"] > sh["score"] and se["verdict"] == "dobra nisza"
    assert sd["verdict"] == "brak popytu"
    cheap = [dict(x, price=5.99) if x.get("price") else x for x in easy]
    assert score_niche(cheap, 800, 1.0, 5)["score"] < se["score"]     # ta sama sprzedaż, mniejszy zysk
    assert se["est_profit_day_top"] > score_niche(cheap, 800, 1.0, 5)["est_profit_day_top"]


def test_royalty_and_freshness():
    from datetime import date
    from kdp.score import age_days, royalty
    assert royalty(9.99, 120) == round(9.99 * 0.6 - 1.00 - 120 * 0.012, 2)
    assert royalty(5.99, 100) < 1 and royalty(None) == 0
    assert royalty(12.99, 120, large=True) < royalty(12.99, 120)
    today = date(2026, 11, 30)
    assert age_days("March 3, 2026", today) == (today - date(2026, 3, 3)).days
    assert age_days("3 March 2020", today) > 365 and age_days("bez daty", today) is None
    new = [{"bsr": 60_000, "reviews": 2, "price": 9.99, "pub_date": "October 1, " + str(date.today().year)}] * 3
    old = [dict(x, pub_date="October 1, 2015") for x in new]
    filler = [{"bsr": 900_000, "reviews": 300, "price": 9.99}] * 7
    fn, fo = score_niche(new + filler, 2000, 1.0, 5), score_niche(old + filler, 2000, 1.0, 5)
    assert fn["fresh_sellers"] == 3 and fo["fresh_sellers"] == 0 and fn["score"] > fo["score"]

class FakeFetcher:
    debug_dir = None
    def get_json(self, url, params, lang, ttl_h=72):
        return (FX / "suggest.json").read_text()
    def get_html(self, url, lang, ttl_h=72):
        return (FX / ("serp.html" if "/s?" in url else "product_us.html")).read_text()

def test_pipeline():
    m = get_market("us")
    found = expand_seed(FakeFetcher(), m, "gratitude journal")
    assert parse_suggestions((FX / "suggest.json").read_text()) == ["gratitude journal for women", "gratitude journal for kids"]
    assert found["gratitude journal for women"]["hits"] > 10
    with tempfile.TemporaryDirectory() as d:
        db = DB(Path(d) / "t.sqlite")
        r = analyze.analyze_keyword(FakeFetcher(), db, m, "gratitude journal for women", hits=20, top_n=10)
        assert r["analyzed"] == 6 and r["sponsored_count"] == 1 and r["median_bsr"] == 48213
        niches = db.latest_niches("us")
        assert niches[0]["keyword"] == "gratitude journal for women"
        out = Path(d) / "r.html"; write_html(out, "us", niches, [("a b", "a", 3, 1)], "## test")
        assert "gratitude journal for women" in out.read_text()
        print(json.dumps({k: v for k, v in r.items() if k != "top_products"}, indent=1))

def test_total_results_ignores_numbers_in_query():
    from bs4 import BeautifulSoup
    from kdp.parse import parse_total_results
    h = '<span data-component-type="s-result-info-bar"><span>1-16 of 612 results for</span> <span>"sudoku large print 2027"</span></span>'
    assert parse_total_results(BeautifulSoup(h, "html.parser")) == 612
    h = '<span data-component-type="s-result-info-bar"><span>1-48 von über 3.000 Ergebnissen für</span> <span>„kalender 2027“</span></span>'
    assert parse_total_results(BeautifulSoup(h, "html.parser")) == 3000

def test_bought_badge():
    from kdp.parse import parse_bought
    assert parse_bought("Large Print 4.6 out of 5 stars 1,234 50+ bought in past month $9.99") == 50
    assert parse_bought("1K+ bought in past month") == 1000
    assert parse_bought("Mehr als 100 Mal im letzten Monat gekauft") == 100
    assert parse_bought("Plus de 50 achetés au cours du mois dernier") == 50
    assert parse_bought("No badge here, 2027 edition") is None

def test_badge_in_serp_and_history():
    html = (FX / "serp.html").read_text().replace(
        "<span>23</span></a>", "<span>23</span></a><span>200+ bought in past month</span>")
    r = parse_serp(html)
    assert [i["bought_month"] for i in r["items"]][:4] == [None, None, 200, None]
    assert r["items"][-1]["is_book"] is False and r["items"][1]["is_book"] is True
    class F(FakeFetcher):
        def get_html(self, url, lang, ttl_h=72):
            return html if "/s?" in url else (FX / "product_us.html").read_text()
    with tempfile.TemporaryDirectory() as d:
        db = DB(Path(d) / "t.sqlite")
        res = analyze.analyze_keyword(F(), db, get_market("us"), "gratitude journal for women", hits=5)
        assert res["bought_month_top"] == 200 and res["with_badge"] == 1
        h = db.product_history("us", "B0BBBB0002")
        assert len(h) == 1 and h[0][4] == 200
        analyze.analyze_keyword(F(), db, get_market("us"), "gratitude journal for kids", hits=5)
        assert len(db.product_history("us", "B0BBBB0002")) == 1  # max 1 wpis na dobę

def test_screen_and_rotation():
    from kdp.screen import screen_score, screen_keywords, latest_screens
    hot = [{"sponsored": False, "reviews": 12, "bought_month": 200}] * 4 + [{"sponsored": False, "reviews": 900}] * 6
    cold = [{"sponsored": False, "reviews": 3000}] * 10
    assert screen_score(hot, 2000, 10)["score"] > screen_score(cold, 60000, 10)["score"]
    with tempfile.TemporaryDirectory() as d:
        db = DB(Path(d) / "s.sqlite")
        ranked = screen_keywords(FakeFetcher(), db, get_market("us"), [("a b", "a", 3, 1), ("c d", "c", 9, 1)])
        assert len(ranked) == 2 and latest_screens(db, "us")[0][0] in ("a b", "c d")
    import types, kdp_agent
    p = Path(d if False else tempfile.mkdtemp()) / "seeds.txt"
    p.write_text("\n".join(f"s{i}" for i in range(25)))
    a = types.SimpleNamespace(seed=None, seeds=str(p), rotate=10)
    got = kdp_agent.load_seeds(a)
    assert len(got) == 10 and len(set(got)) == 10

def test_non_book_results_skipped():
    from kdp.screen import screen_score
    mats = [{"sponsored": False, "reviews": 0, "bought_month": 1000, "is_book": False}] * 10
    assert screen_score(mats, 11, 5)["score"] == 0.0

def test_stale_non_book_niche_removed():
    from kdp.screen import screen_keywords
    html = '<div data-component-type="s-search-result" data-asin="B0X"><h2>Desk mat</h2></div>' * 6
    class F(FakeFetcher):
        def get_html(self, url, lang, ttl_h=72):
            return html
    with tempfile.TemporaryDirectory() as d:
        db = DB(Path(d) / "x.sqlite")
        db.save_niche("us", "coin desk mat", 99, {"verdict": "x"}); db.commit()
        screen_keywords(F(), db, get_market("us"), [("coin desk mat", "coin", 1, 1)])
        assert db.latest_niches("us") == []

def test_tiny_result_sets_penalised():
    from kdp.screen import screen_score
    items = [{"sponsored": False, "reviews": 2, "bought_month": None, "is_book": True}] * 10
    assert screen_score(items, 7, 5)["score"] < screen_score(items, 3000, 5)["score"] / 2

def test_deep_score_tiny_results():
    p = [{"bsr": 40_000, "reviews": 3, "price": 9, "indie": True}] * 8
    r = score_niche(p, 13, 1.0, 5)
    assert r["verdict"] == "za mało wyników" and r["score"] < score_niche(p, 5000, 1.0, 5)["score"]

def test_watchlist_tracking():
    import kdp_agent
    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / "watch.txt"; w.write_text("# x\nb0bbbb0002 Moja książka\n")
        assert kdp_agent.load_watchlist(w) == [("B0BBBB0002", "Moja książka")]
        db = DB(Path(d) / "w.sqlite")
        kdp_agent.track_watchlist(FakeFetcher(), db, "us", w)
        h = db.product_history("us", "B0BBBB0002")
        assert len(h) == 1 and h[0][1] == 48213

def test_book_events():
    from kdp.notify import book_events
    assert "pierwsza sprzedaż" in book_events("PLB", "B0X", (0, None, 0, None, None, ""), {"bsr": 812345, "reviews": 0})[0]
    assert "kolejna" in book_events("PLB", "B0X", (0, 800000, 0, None, None, ""), {"bsr": 90000, "reviews": 0})[0]
    assert "opinia" in book_events("PLB", "B0X", (0, 90000, 0, None, None, ""), {"bsr": 95000, "reviews": 1})[0]
    assert book_events("PLB", "B0X", (0, 90000, 1, None, None, ""), {"bsr": 95000, "reviews": 1}) == []

def test_bot_commands():
    from kdp.bot import Bot
    from kdp.watch import add_to_watchlist
    with tempfile.TemporaryDirectory() as d:
        root = Path(d); w = root / "watch.txt"; w.write_text("B0BBBB0002 Moja książka")
        assert "nie wygląda" in add_to_watchlist(w, "abc", "x")
        assert "Dodane" in add_to_watchlist(w, "b0cccc0003", "Mileage Log Book")
        assert "już jest" in add_to_watchlist(w, "B0CCCC0003", "")
        assert w.read_text().splitlines()[-1] == "B0CCCC0003 Mileage Log Book"
        b = Bot(root, root / "db.sqlite", w)
        DB(root / "db.sqlite")
        assert "Komendy" in b.handle("/pomoc")
        assert "Nie znam" in b.handle("/xyz")
        assert "brak danych" in b.handle("/moje@MyBot")
        assert "Brak analizy" in b.handle("/raport")
        b.cmd_sprawdz = lambda a: "ok"; assert b.handle("/sprawdź") == "ok"   # polskie znaki → /sprawdz
        assert b.handle("/Dodaj").startswith("Użycie")

def test_badge_relevance():
    from kdp.score import relevant
    from kdp.screen import screen_score
    kw = "hunting journal for teens"
    assert not relevant("Horizon Group USA Tab Journal with 5 Dividers, Kpop Demon Hunters HUNTR/X", kw)
    assert relevant("Deer Hunting Log Book: Deer Hunting Journal Notebook", kw)
    assert relevant("Anything at all", "journal for men")      # brak słów tematycznych → bez filtra
    books = [{"sponsored": False, "is_book": True, "title": f"Hunting Journal {i}", "reviews": 3, "bought_month": 0}
             for i in range(6)]
    kpop = {"sponsored": False, "is_book": True, "title": "Kpop Demon Hunters Tab Journal", "reviews": 3, "bought_month": 2000}
    assert screen_score(books + [kpop], 2000, 5, kw)["badges_sum"] == 0
    assert screen_score(books + [kpop], 2000, 5)["badges_sum"] == 2000

def test_niche_watch():
    from kdp.nichewatch import add_niche, load_niche_watch, remove_niche, sale_signals
    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / "nisze.txt"
        assert "Dodane" in add_niche(w, "Golf  Log Book")
        assert "już" in add_niche(w, "golf log book")
        add_niche(w, "hunting journal")
        assert load_niche_watch(w) == ["golf log book", "hunting journal"]
        assert "Usunięte" in remove_niche(w, "golf log book")
        assert load_niche_watch(w) == ["hunting journal"]
    rows = [(1, 500000), (2, 120000), (3, 180000), (4, 260000), (5, 90000)]
    assert sale_signals(rows) == (2, 4)
    assert sale_signals([(1, None), (2, 300000)]) == (1, 1)
    steady = [(1, 40000), (2, 41000), (3, 39000)]          # bestseller: BSR stały, ale sprzedaje codziennie
    assert sale_signals(steady) == (2, 2)
    assert sale_signals(steady, factor=0.1) == (0, 2)        # na małym rynku ten sam BSR to <1 szt./dzień

def test_niche_auto_rotation():
    import time as _t
    from kdp import nichewatch as nw
    with tempfile.TemporaryDirectory() as d:
        root = Path(d); db = DB(root / "db.sqlite")
        watch = root / "watch.txt"; watch.write_text("B0HSCT2JS5 Password Log Book\nB0DEER0001 Deer Hunting Log Book\n")
        niches = root / "nisze.txt"
        def niche(kw, score, verdict="do sprawdzenia", titles=None):
            tops = [{"asin": f"A{kw[:3]}{i}", "title": t, "reviews": 3} for i, t in enumerate(titles or [kw.title()] * 6)]
            db.save_niche("us", kw, score, {"verdict": verdict, "top_products": tops})
        niche("golf log book", 70, "dobra nisza")
        niche("golf log book for men", 69)                       # wariant tej samej frazy
        niche("hunting journal for women", 68)                   # tematyka Twojej książki
        niche("password book small", 66)                          # tematyka Twojej książki
        niche("stamp album keychain", 65, titles=["Leather Wallet Organizer"] * 6)  # w wynikach coś innego
        niche("quilting planner", 64)
        niche("workout log", 40)                                  # za niska ocena
        niche("coin book", 60, "nasycona")
        db.commit()
        assert nw.pick_candidates(db, "us", niches, watch) == ["golf log book", "quilting planner"]
        nw.weekly_rotation(db, "us", niches, watch)
        assert set(nw.load_auto(niches)) == {"golf log book", "quilting planner"}
        assert "Dodane" in nw.add_niche(niches, "quilting planner")          # auto → na stałe
        assert "quilting planner" not in nw.load_auto(niches) and nw.load_manual(niches) == ["quilting planner"]
        auto = nw.load_auto(niches); auto["golf log book"] -= 15 * 86400; nw.save_auto(niches, auto)
        txt = nw.weekly_rotation(db, "us", niches, watch)
        assert "Koniec" in txt and "golf log book" not in nw.load_auto(niches)
        assert "(auto" not in nw.niche_trends(db, "us", niches)


def test_niche_junk_and_book_topics():
    from kdp import nichewatch as nw
    assert not nw.words_in_titles("guitar tab stroller", ["Guitar Tab Book", "Blank Guitar Tablature"])
    assert nw.words_in_titles("coin collecting treasure hunt for kids", ["Coin Collecting for Kids", "Treasure Hunt Coin Book"])
    with tempfile.TemporaryDirectory() as d:
        root = Path(d); (root / "books" / "deer-hunting-log-book").mkdir(parents=True)
        w = root / "watch.txt"; w.write_text("B0HSCT2JS5 Password Log Book\n")
        labels = nw.own_labels(w)
        assert "deer hunting log book" in labels and "password log book" in labels


def test_trending_titles_to_seeds():
    from kdp.trending import parse_list_titles, title_to_seed
    html = ('<div id="gridItemRoot"><img alt="Blood Sugar Log Book: Daily Diabetic Glucose Tracker"></div>'
            '<div id="gridItemRoot"><img alt="The Women: A Novel by Kristin"></div>'
            '<div id="gridItemRoot"><img alt="The Ultimate Password Book for Seniors (Large Print)"></div>')
    titles = parse_list_titles(html)
    assert len(titles) == 3
    assert [title_to_seed(t) for t in titles] == ["blood sugar log book", None, "password book"]
    assert title_to_seed("2027 Weekly Planner: 12 Months") == "weekly planner"


def test_season_calendar():
    from datetime import date
    from kdp.season import easter, season_seeds, upcoming
    assert easter(2027) == date(2027, 3, 28) and easter(2026) == date(2026, 4, 5)
    names = [n for _, n, _ in upcoming(date(2026, 11, 30))]
    assert "Walentynki" in names and "Boże Narodzenie" not in names      # 25 dni – za późno
    assert "valentines day coloring book" in season_seeds(date(2026, 11, 30))


def test_cover_lineup():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    from PIL import Image
    from cover_lineup import lineup
    ours = [Image.new("RGB", (850, 1100), "gold")]
    rivals = [Image.new("RGB", (600, 900), "navy")] * 3
    out = lineup(ours, rivals, ["a", "b", "c"])
    assert out.height > 218 + 110 and out.width > 4 * 100
    assert out.getpixel((20 + 5, 24 + 100)) != (255, 255, 255)        # nasza okładka na pierwszym miejscu


def test_telegram_errors_hide_token(monkeypatch):
    from kdp.notify import safe
    monkeypatch.setenv("TELEGRAM_TOKEN", "123:SECRET")
    assert safe("502 for url: https://api.telegram.org/bot123:SECRET/getUpdates") == \
        "502 for url: https://api.telegram.org/bot***/getUpdates"


def test_db_two_processes_do_not_lock():
    # skan i track.sh z crona piszą równocześnie – niezatwierdzony zapis jednego blokował drugi
    with tempfile.TemporaryDirectory() as d:
        a, b = DB(Path(d) / "t.sqlite"), DB(Path(d) / "t.sqlite")
        b.c.execute("PRAGMA busy_timeout=1000")
        a.save_product("us", "B0X", {"bsr": 1})            # bez commit(), jak w analyze_keyword
        b.cache_put("k", "v")                              # wcześniej: sqlite3.OperationalError: database is locked
        assert b.get_product("us", "B0X", 1)["bsr"] == 1 and a.cache_get("k", 1) == "v"


def test_removed_auto_niche_not_picked_again():
    from kdp import nichewatch as nw
    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / "nisze.txt"
        nw.save_auto(w, {"mazes for kids hana": 1.0})
        assert "nie wróci" in nw.remove_niche(w, "mazes for kids hana")
        assert "mazes for kids hana" in nw.load_done(w) and nw.load_auto(w) == {}


def test_trending_list_urls():
    from kdp.markets import get_market
    from kdp.trending import list_urls
    us, uk = list_urls(get_market("us")), list_urls(get_market("uk"))
    assert "https://www.amazon.com/gp/new-releases/books/48" in us and "https://www.amazon.com/gp/bestsellers/books/4736" in us
    assert not any("movers" in u for u in us + uk)
    assert uk == ["https://www.amazon.co.uk/gp/new-releases/books/", "https://www.amazon.co.uk/gp/bestsellers/books/"]


def test_gemini_image_helpers():
    import base64
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "books" / "dot-by-letter"))
    from gen_images import extract_image, load_subjects, slug
    assert slug("A cup of tea with a candy-cane!") == "a_cup_of_tea_with_a_candy_cane"
    resp = {"candidates": [{"content": {"parts": [{"text": "ok"}, {"inlineData": {"data": base64.b64encode(b"PNG").decode()}}]}}]}
    assert extract_image(resp) == b"PNG" and extract_image({"candidates": []}) is None
    subj = load_subjects(Path(__file__).resolve().parents[1] / "books" / "dot-by-letter" / "subjects.txt")
    assert len(subj) == 50 and len({slug(s) for s in subj}) == 50


def test_bot_console_commands():
    from kdp.bot import Bot, _recent
    assert _recent([("a", 100 * 86400), ("b", 99 * 86400), ("c", 90 * 86400)], lambda r: r[1]) == [("a", 8640000), ("b", 8553600)]
    b = Bot(Path(__file__).resolve().parents[1], Path("/nonexistent.db"), Path("/nonexistent.txt"))
    assert b.cmd_history("").startswith("Użycie") and b.cmd_skan(" , ").startswith("Użycie")
    assert "knitting-pattern-notebook" in b.cmd_lineup("../etc fraza")   # nieznany katalog → lista, bez ścieżek spoza books/
