#!/usr/bin/env python3
"""Zoznam stránok pre vyhľadávanie na webe (30. 12. 2026) → <jazyk>/blog/search.json, číta ho assets/search.js.

Volá ho build.py na konci. Číta hotové HTML stránky, takže nové články, návody, nástroje… pribudnú samy.
Súbor je v priečinku blogu, lebo cloudová úloha „Shoppie blog“ smie commitovať práve ten.
Riadok: [adresa od koreňa jazyka, druh, nadpis, popis, medzititulky, slová z prvého stĺpca tabuliek]
"""
import collections
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ("sk", "cs", "en", "de")
KINDS = {"blog": "blog", "navody": "guide", "funkcie": "feature", "nastroje": "tool", "trvanlivost": "shelf", "index-kosika": "tool"}
# Stránka príspevkov sa do vyhľadávania nedáva: lupa je aj na stránkach, na ktoré vedie App Store (pravidlá Apple 3.1.1).
SKIP = {"podporte.html"}


def text(s):
    s = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
    return re.sub(r" ([.,?!])", r"\1", s)


def build(lang):
    pages = []
    for f in sorted((ROOT / lang).rglob("*.html")):
        rel = f.relative_to(ROOT / lang).as_posix()
        s = f.read_text(encoding="utf-8")
        m = re.search(r"<main.*?</main>", s, flags=re.S)
        if rel in SKIP or not m or re.search(r'name="robots"[^>]*noindex|http-equiv="refresh"', s):
            continue
        body = m.group(0)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", body, flags=re.S)
        desc = re.search(r'<meta name="description" content="([^"]*)"', s)
        if not h1:
            continue
        date = re.search(r'<time datetime="([\d-]+)', body)
        if rel == "index.html":
            title = "Shoppie – " + text(h1.group(1))
        else:
            title = text(re.sub(r'<span class="badge-new.*?</span>', "", h1.group(1), flags=re.S))
        cells = []
        for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", body, flags=re.S):
            c = re.match(r"\s*<t[dh]\b[^>]*>(.*?)</t[dh]>", row, flags=re.S)
            if c and 2 < len(text(c.group(1))) < 60 and text(c.group(1)) not in cells:
                cells.append(text(c.group(1)))
        pages.append(dict(
            url=re.sub(r"index\.html$", "", rel), kind=KINDS.get(rel.split("/")[0], "page") if "/" in rel else "page",
            title=title, desc=html.unescape(desc.group(1)) if desc else "",
            heads=[text(h) for h in re.findall(r"<h[23][^>]*>(.*?)</h[23]>", body, flags=re.S)],
            cells=cells, date=date.group(1) if date and rel.startswith("blog/") and not rel.endswith("index.html") else ""))
    # Medzititulky, ktoré sa opakujú na viacerých stránkach („Stručne“, „Zdroje“), a nadpisy odporúčaných stránok nehľadáme.
    count = collections.Counter(h for p in pages for h in set(p["heads"]))
    titles = {p["title"] for p in pages}
    pages.sort(key=lambda p: p["date"], reverse=True)
    rows = [[p["url"], p["kind"], p["title"], p["desc"],
             [h for h in dict.fromkeys(p["heads"]) if h and count[h] < 4 and h not in titles],
             " · ".join(p["cells"])] for p in pages]
    out = ROOT / lang / "blog" / "search.json"
    out.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]\n", encoding="utf-8")
    return len(rows)


def build_all():
    return {l: build(l) for l in LANGS}


if __name__ == "__main__":
    print(build_all())
