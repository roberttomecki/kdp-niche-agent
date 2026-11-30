"""Kalendarz sezonowy: które tematy wydać teraz, żeby zdążyć przed szczytem sprzedaży.

Książka potrzebuje ~1–2 tygodni na publikację i indeksowanie oraz kilku tygodni, żeby
złapać pierwsze opinie i pozycję – dlatego bierzemy święta za 30–90 dni.
"""
from datetime import date, timedelta


def easter(y: int) -> date:
    """Wielkanoc (algorytm Meeusa/Jonesa/Butchera)."""
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    return date(y, month, (h + l - 7 * m + 114) % 31 + 1)


def nth_weekday(y: int, month: int, weekday: int, n: int) -> date:
    """n-ty dzień tygodnia w miesiącu (weekday: 0 = poniedziałek)."""
    d = date(y, month, 1)
    return d + timedelta(days=(weekday - d.weekday()) % 7 + 7 * (n - 1))


def events(y: int) -> list[tuple[date, str, list[str]]]:
    """(szczyt sprzedaży, nazwa, frazy bazowe) – rynek USA."""
    return [
        (date(y, 1, 1), "Nowy rok – planery", [f"{y} planner", f"{y} calendar", "habit tracker journal"]),
        (date(y, 2, 14), "Walentynki", ["valentines day coloring book", "couples journal", "love coupon book"]),
        (date(y, 3, 17), "Dzień św. Patryka", ["st patricks day coloring book"]),
        (easter(y), "Wielkanoc", ["easter coloring book", "easter activity book"]),
        (date(y, 4, 15), "Podatki w USA", ["mileage log book", "expense tracker log book", "budget planner"]),
        (nth_weekday(y, 5, 6, 2), "Dzień Matki", ["mom journal", "grandma journal", "mothers day gift book"]),
        (date(y, 5, 5), "Tydzień nauczyciela", ["teacher appreciation journal", "teacher planner"]),
        (date(y, 5, 25), "Zakończenie szkoły", ["graduation guest book", "autograph book"]),
        (nth_weekday(y, 6, 6, 3), "Dzień Ojca", ["dad journal", "fishing log book", "grandpa journal"]),
        (date(y, 7, 1), "Wakacje", ["summer activity book", "travel journal for kids", "camping journal"]),
        (date(y, 8, 15), "Powrót do szkoły", [f"{y}-{y + 1} teacher planner", "homework planner",
                                              f"{y}-{y + 1} student planner"]),
        (date(y, 10, 31), "Halloween", ["halloween coloring book", "spooky activity book"]),
        (nth_weekday(y, 11, 3, 4), "Święto Dziękczynienia", ["gratitude journal", "thanksgiving activity book"]),
        (date(y, 12, 25), "Boże Narodzenie", ["christmas coloring book", "christmas activity book for kids",
                                              "advent journal", "christmas gift log book"]),
    ]


def upcoming(today: date | None = None, lead_min: int = 30, lead_max: int = 90) -> list[tuple[date, str, list[str]]]:
    today = today or date.today()
    out = [e for y in (today.year, today.year + 1) for e in events(y)
           if lead_min <= (e[0] - today).days <= lead_max]
    return sorted(out)


def season_seeds(today: date | None = None) -> list[str]:
    return list(dict.fromkeys(s for _, _, seeds in upcoming(today) for s in seeds))


def season_text(today: date | None = None) -> str:
    rows = upcoming(today, 0, 120)
    if not rows:
        return "Brak świąt w ciągu 120 dni."
    today = today or date.today()
    out = ["Sezon (wydaj 30–90 dni przed szczytem):"]
    for d, name, seeds in rows:
        days = (d - today).days
        tag = "✅ teraz" if 30 <= days <= 90 else ("⏰ za późno na nową książkę" if days < 30 else "🔜 przygotuj")
        out.append(f"• {d:%d.%m} {name} – za {days} dni, {tag}: {', '.join(seeds)}")
    return "\n".join(out)
