"""Szacowanie sprzedaży z BSR i ocena niszy (0-100).

Wszystko tu to heurystyki – służą do porównywania nisz między sobą,
a nie do przewidywania dokładnej sprzedaży.
"""
import math
import re
from datetime import date
from statistics import median

# BSR -> sprzedane egzemplarze/dzień, książki drukowane amazon.com (zgrubne punkty orientacyjne)
BSR_CURVE = [(1, 4000), (10, 1200), (100, 300), (1_000, 70), (5_000, 25), (10_000, 15),
             (50_000, 4), (100_000, 1.5), (200_000, 0.7), (500_000, 0.25),
             (1_000_000, 0.1), (3_000_000, 0.02), (10_000_000, 0.003)]


def sales_per_day(bsr: int | None, factor: float = 1.0) -> float:
    if not bsr or bsr <= 0:
        return 0.0
    pts = BSR_CURVE
    if bsr <= pts[0][0]:
        return pts[0][1] * factor
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if bsr <= x2:  # interpolacja log-log
            t = (math.log(bsr) - math.log(x1)) / (math.log(x2) - math.log(x1))
            return math.exp(math.log(y1) + t * (math.log(y2) - math.log(y1))) * factor
    return pts[-1][1] * factor


def royalty(price: float | None, pages: int | None = None, large: bool = False) -> float:
    """Tantiema KDP za paperback czarno-biały na amazon.com (cennik od czerwca 2025).

    Poniżej 9,99 $ Amazon płaci 50% ceny, od 9,99 $ 60%, minus koszt druku.
    """
    # shortcut: stawki USA stosowane też do UK/DE w lokalnej walucie; przy zmianie cennika KDP poprawić tutaj
    if not price:
        return 0.0
    pages = pages or 120
    if pages <= 108:
        cost = 2.84 if large else 2.30
    else:
        cost = 1.00 + pages * (0.017 if large else 0.012)
    return round(max(0.0, price * (0.6 if price >= 9.99 else 0.5) - cost), 2)


MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}


def age_days(pub_date: str | None, today: date | None = None) -> int | None:
    """Wiek książki w dniach z daty wydania ze strony Amazona („March 3, 2025”, „3 March 2025”)."""
    if not pub_date:
        return None
    today = today or date.today()
    y = re.search(r"(19|20)\d{2}", pub_date)
    if not y:
        return None
    year = int(y.group(0))
    words = re.findall(r"[a-z]+", pub_date.lower())
    month = next((MONTHS[w] for w in words if w in MONTHS), None)
    d = re.search(r"\b(\d{1,2})\b", pub_date)
    # shortcut: niemieckie/francuskie nazwy miesięcy → środek roku; dokładność wystarcza do progu „< 1 rok”
    when = date(year, month or 7, int(d.group(1)) if (month and d and int(d.group(1)) <= 28) else 1)
    return (today - when).days


GENERIC = set("""a an and the for of with to in on by my your our book books log logbook logs journal journals
notebook notebooks planner planners tracker record records diary organizer keeper large print kids kid
teens teen boys girls men women adults adult seniors gift gifts simple small size inch inches pages page
6x9 8.5x11 lined blank""".split())


def _stem(w: str) -> str:
    return w[:5]


def topic_words(keyword: str) -> list[str]:
    """Słowa tematyczne frazy (bez ogólnych typu journal, log, book, for, kids)."""
    return [w for w in re.findall(r"[a-z0-9']+", keyword.lower()) if w not in GENERIC and len(w) > 2]


def relevant(title: str | None, keyword: str | None) -> bool:
    """Czy produkt pasuje do frazy: musi zawierać choć jedno słowo tematyczne frazy.

    „hunting journal for teens” → słowo tematyczne „hunting”; „Kpop Demon Hunters …” nie pasuje
    (hunters ≠ hunting), więc jego odznaka „2000+ bought” nie zawyża popytu niszy.
    """
    if not keyword or not title:
        return True
    topic = topic_words(keyword)
    if not topic:
        return True
    words = {_stem(w) for w in re.findall(r"[a-z0-9']+", title.lower())}
    return any(_stem(w) in words for w in topic)


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def score_niche(products: list[dict], total_results: int | None, factor: float,
                keyword_hits: int = 0, keyword: str | None = None) -> dict:
    """products: organiczne wyniki z top N, każdy z polami bsr, reviews, price, indie."""
    with_bsr = [p for p in products if p.get("bsr")]
    bsrs = [p["bsr"] for p in with_bsr]
    sales = [sales_per_day(b, factor) for b in bsrs]
    reviews = [p.get("reviews") or 0 for p in products]
    prices = [p["price"] for p in products if p.get("price")]

    royalties = [royalty(p.get("price"), p.get("pages"), p.get("large_trim", False))
                 for p in products if p.get("price")]
    med_royalty = median(royalties) if royalties else None
    profit_day = sum(sales_per_day(p.get("bsr"), factor) * royalty(p.get("price"), p.get("pages"),
                                                                    p.get("large_trim", False))
                     for p in with_bsr)
    # „Nowe, a sprzedają”: wydane < rok temu i już się sprzedają – najmocniejszy dowód, że nowa książka wejdzie
    fresh_sellers = 0
    for p in products:
        age = age_days(p.get("pub_date"))
        if age is not None and age <= 365 and (
                sales_per_day(p.get("bsr"), factor) >= 0.3
                or ((p.get("bought_month") or 0) >= 15 and relevant(p.get("title"), keyword))):
            fresh_sellers += 1

    med_bsr = median(bsrs) if bsrs else None
    sellers = sum(1 for s in sales if s >= 0.7)  # ~ BSR 200k na amazon.com
    # „Słabi, a sprzedają”: mało opinii, a dobry BSR -> da się wejść
    weak_sellers = sum(1 for p in products if (p.get("reviews") or 0) < 50 and (
        (p.get("bsr") and sales_per_day(p["bsr"], factor) >= 0.5)
        or ((p.get("bought_month") or 0) >= 15 and relevant(p.get("title"), keyword))))
    badges = [p["bought_month"] for p in products
              if p.get("bought_month") and relevant(p.get("title"), keyword)]
    bought_top = sum(badges)
    med_reviews = median(reviews) if reviews else 0
    indie_share = sum(1 for p in products if p.get("indie")) / len(products) if products else 0

    n = max(len(products), 1)
    demand = clamp(math.log10(1 + sum(sales)) / 2.0)            # ~100 szt./dzień w top N => 1.0
    if badges:  # odznaki „bought in past month” to dolna granica – bierz silniejszy sygnał
        demand = max(demand, clamp(math.log10(1 + bought_top / 30) / 2.0))
    demand_breadth = clamp(sellers / n * 1.5)                     # ilu w top sprzedaje regularnie
    comp_results = clamp((math.log10(total_results) - 2) / 3) if total_results else 0.5  # 100 .. 100k
    comp_reviews = clamp(math.log10(1 + med_reviews) / 3)         # mediana 1000 opinii => 1.0
    opportunity = clamp((weak_sellers + fresh_sellers) / n * 2.5)
    margin = clamp(med_royalty / 4) if med_royalty is not None else 0.5   # tantiema 4 $/szt. => pełna ocena
    popularity = clamp(keyword_hits / 15)                         # z autocomplete

    score = 100 * (0.25 * demand + 0.15 * demand_breadth + 0.25 * opportunity
                   + 0.10 * popularity + 0.10 * indie_share
                   - 0.10 * comp_results - 0.15 * comp_reviews + 0.25) / 1.1
    score *= 0.7 + 0.3 * margin   # nisza z książkami po 5,99 $ daje ~1 $ na sztuce – liczy się zysk, nie obrót
    if total_results and total_results < 300:  # przypadkowa zbitka słów, nie nisza
        score *= max(0.2, total_results / 300)
    score = round(clamp(score, 0, 100), 1)

    return {
        "score": score,
        "total_results": total_results,
        "analyzed": len(products),
        "median_bsr": med_bsr,
        "est_sales_day_top": round(sum(sales), 1),
        "est_sales_day_median": round(median(sales), 2) if sales else 0,
        "sellers_in_top": sellers,
        "weak_sellers": weak_sellers,
        "fresh_sellers": fresh_sellers,
        "median_royalty": med_royalty,
        "est_profit_day_top": round(profit_day, 2),
        "bought_month_top": bought_top,
        "with_badge": len(badges),
        "median_reviews": med_reviews,
        "median_price": round(median(prices), 2) if prices else None,
        "indie_share": round(indie_share, 2),
        "keyword_hits": keyword_hits,
        "verdict": ("za mało wyników" if total_results and total_results < 300
                    else verdict(score, weak_sellers, demand)),
    }


def verdict(score, weak, demand) -> str:
    if demand < 0.2:
        return "brak popytu"
    if score >= 65 and weak >= 2:
        return "dobra nisza"
    if score >= 50:
        return "do sprawdzenia"
    return "nasycona"
