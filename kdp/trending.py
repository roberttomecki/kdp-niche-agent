"""Nowe tematy z list Amazona: New Releases i Best Sellers (dział Books i podkategorie low-content).

Z tytułów książek low-content (journal, log book, planner…) robi frazy bazowe dla autocomplete,
więc agent trafia na rosnące tematy, których nie ma w seeds.txt.
Własne listy (np. podkategorie z przeglądarki) dopisz w trending.txt, jeden URL na linię.
"""
import logging
import re
from pathlib import Path

from bs4 import BeautifulSoup

from .http import Blocked

log = logging.getLogger("kdp")

# Movers & Shakers pominięte: tytuły ładuje dopiero JavaScript (obrazki mają puste alt), parser ich nie widzi.
DEFAULT_PATHS = ("/gp/new-releases/books/", "/gp/bestsellers/books/")
# Lista całego działu Books to powieści i poradniki – notesy są w podkategoriach.
# Numery z amazon.com (12.2026); UK/DE mają inne numery, tam tylko lista ogólna.
US_NODES = {"48": "Crafts, Hobbies & Home", "86": "Humor & Entertainment", "4736": "Self-Help",
            "4": "Children's Books", "10": "Health, Fitness & Dieting", "3": "Business & Money", "21": "Reference"}
LOW_CONTENT = re.compile(
    r"\b(journal|log ?book|logbook|notebook|planner|tracker|diary|organizer|coloring book|activity book"
    r"|workbook|sketchbook|puzzle|sudoku|word search|crossword|record book|keeper|password book)\b", re.I)


def parse_list_titles(html: str) -> list[str]:
    """Tytuły z listy Amazona. Tytuł jest w alt okładki – to najstabilniejszy element tych stron."""
    soup = BeautifulSoup(html, "html.parser")
    imgs = soup.select("div[id^=gridItemRoot] img[alt], div[id^=p13n-asin-index] img[alt], img.p13n-product-image[alt]")
    titles = [i["alt"].strip() for i in imgs if len(i["alt"].strip()) > 10]
    return list(dict.fromkeys(titles))


def title_to_seed(title: str) -> str | None:
    """„Blood Sugar Log Book: Daily Diabetic…” → „blood sugar log book”. None, gdy to nie low-content."""
    head = re.split(r"[:|(\[–—]| - ", title, maxsplit=1)[0].lower()
    m = LOW_CONTENT.search(head)
    if not m:
        return None
    words = re.findall(r"[a-z0-9']+", head[:m.end()])
    words = [w for w in words if not re.fullmatch(r"(19|20)\d\d|\d+", w)]
    while words and words[0] in ("the", "a", "an", "my", "our", "ultimate", "simple", "large", "big"):
        words.pop(0)
    seed = " ".join(words[-5:])
    return seed if len(seed.split()) >= 2 else None


def list_urls(m) -> list[str]:
    nodes = list(US_NODES) if m.code == "us" else []
    return [m.base_url + p + n for n in nodes for p in DEFAULT_PATHS] + [m.base_url + p for p in DEFAULT_PATHS]


def trending_seeds(f, m, known: list[str], path: Path | None = None, limit: int = 10) -> list[str]:
    urls = list_urls(m)
    if path and path.exists():
        urls += [l.strip() for l in path.read_text(encoding="utf-8").splitlines()
                 if l.strip().startswith("http")]
    from .score import relevant
    out = []
    for url in urls:
        try:
            html = f.get_html(url, m.lang, ttl_h=24)
        except Blocked as e:
            log.warning("[%s] Listy Amazona: blokada (%s) – pomijam.", m.code, e)
            break
        for t in parse_list_titles(html or ""):
            s = title_to_seed(t)
            # pomiń tematy już znane (ten sam temat = wzajemnie „relevant”)
            if s and not any(relevant(s, k) and relevant(k, s) for k in known + out):
                out.append(s)
    log.info("[%s] Nowe tematy z list Amazona: %s", m.code, ", ".join(out[:limit]) or "brak")
    return out[:limit]
