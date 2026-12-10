#!/usr/bin/env python3
"""Kontrola návodov _navody/*.json (pred buildom a pred zverejnením).

Použitie:
  python3 _blog/check_guides.py                    # všetky návody
  python3 _blog/check_guides.py _navody/21-*.json  # len vybrané (odkazy sa overujú voči všetkým)

Kontroluje:
- povinné polia vo všetkých jazykoch webu (slug, title, description, keywords, summary, steps s title a text),
- titul max. 60 znakov, description 110–160 znakov, slug bez diakritiky, jedinečné id, order a slugy,
- id v related / recommended / feature existujú (návody v _navody, funkcie v _funkcie, „funkcie:<id>“),
- odkazy v texte (kroky, zhrnutie, FAQ): <slug>.html = návod v tom istom jazyku, ../funkcie/<slug>.html = funkcia,
  ../blog/<slug>.html = článok v tom jazyku (už zverejnený), ostatné relatívne odkazy = existujúci súbor,
- snímky krokov assets/navody/<img>-<jazyk>.webp existujú,
- povolené HTML značky a ich párovanie, video len https,
- CS bez „ťukn…“ (česky „klepnout“), SK/CS bez tykania a DE bez „du“ (text mimo <strong>/<em> a „úvodzoviek“ –
  tam bývajú názvy z aplikácie, ktorá zámerne tyká).
Návratový kód 1, ak je nejaká chyba.
"""
import json
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ("sk", "cs", "en", "de")
ALLOWED = {"p", "ul", "ol", "li", "strong", "em", "a", "br", "kbd"}
VOID = {"br"}
TYKANIE = {
    "sk": r"\b(ťukni|klikni|otvor|vyber|pozri|skontroluj|nastav|pridaj|zadaj|zapni|vypni|potiahni|podrž|tvoj\w*|tvoj|tebe|teba|máš|chceš|môžeš|vieš|nájdeš|uvidíš)\b",
    "cs": r"\b(klepni|ťukni|klikni|otevři|vyber|podívej|zkontroluj|nastav|přidej|zadej|zapni|vypni|přetáhni|podrž|tvůj|tvoj\w*|tvé|tvá|tebe|tobě|máš|chceš|můžeš|víš|najdeš|uvidíš)\b",
    "de": r"\b(du|dich|dir|dein\w*)\b",
}


def load_dir(d):
    out = {}
    for f in sorted((ROOT / d).glob("*.json")):
        try:
            out[f] = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as ex:
            out[f] = ex
    return out


def blog_slugs():
    """Slugy zverejnených článkov podľa jazyka (dátum ≤ dnes, nie draft)."""
    s = {l: set() for l in LANGS}
    today = date.today().isoformat()
    for f in (ROOT / "_blog" / "posts").glob("*.json"):
        p = json.loads(f.read_text(encoding="utf-8"))
        if p.get("draft") or p.get("date", "9999") > today:
            continue
        for l, L in p.get("langs", {}).items():
            if l in s and L.get("slug"):
                s[l].add(L["slug"])
    return s


class TagCheck(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.links = [], [], []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED:
            self.errors.append(f"nepovolená značka <{tag}>")
        if tag == "a":
            href = dict(attrs).get("href")
            if not href:
                self.errors.append("odkaz <a> bez href")
            else:
                self.links.append(href)
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"nespárovaná značka </{tag}>")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()

    def close(self):
        super().close()
        if self.stack:
            self.errors.append("neuzavreté značky: " + ", ".join(f"<{t}>" for t in self.stack))


def plain_for_tone(html):
    """Text bez názvov z aplikácie (<strong>, <em>, „…“, "…") – na kontrolu tykania."""
    t = re.sub(r"<(strong|em|kbd)>.*?</\1>", " ", html, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"„[^“]*“|“[^”]*”|\"[^\"]*\"", " ", t)
    return t


def main(argv):
    guides_all = load_dir("_navody")
    feats_all = load_dir("_funkcie")
    errors = []

    for f, g in list(guides_all.items()) + list(feats_all.items()):
        if isinstance(g, Exception):
            errors.append(f"{f.name}: neplatný JSON – {g}")
    guides = {f: g for f, g in guides_all.items() if not isinstance(g, Exception)}
    feats = {f: g for f, g in feats_all.items() if not isinstance(g, Exception)}

    gid = {g["id"]: g for g in guides.values() if "id" in g}
    fid = {p["id"]: p for p in feats.values() if "id" in p}
    gslug = {l: {g["langs"][l]["slug"] for g in guides.values() if g.get("langs", {}).get(l, {}).get("slug")} for l in LANGS}
    fslug = {l: {p["langs"][l]["slug"] for p in feats.values() if p.get("langs", {}).get(l, {}).get("slug")} for l in LANGS}
    bslug = blog_slugs()

    # jedinečnosť id, order a slugov (vo všetkých návodoch)
    seen = {}
    for f, g in guides.items():
        for key in ("id", "order"):
            v = g.get(key)
            if (key, v) in seen:
                errors.append(f"{f.name}: {key} „{v}“ už má {seen[(key, v)]}")
            seen[(key, v)] = f.name
        for l in LANGS:
            s = g.get("langs", {}).get(l, {}).get("slug")
            if s and ("slug", l, s) in seen:
                errors.append(f"{f.name}/{l}: slug „{s}“ už má {seen[('slug', l, s)]}")
            seen[("slug", l, s)] = f.name

    if argv:
        want = {Path(a).resolve() for a in argv}
        targets = {f: g for f, g in guides.items() if f.resolve() in want}
        missing = want - {f.resolve() for f in targets}
        errors += [f"{m}: súbor nenájdený" for m in missing]
    else:
        targets = guides

    for f, g in targets.items():
        n = f.name
        for k in ("id", "order", "group", "langs"):
            if k not in g:
                errors.append(f"{n}: chýba pole „{k}“")
        for r in g.get("related", []):
            if r not in gid:
                errors.append(f"{n}: related „{r}“ nie je id žiadneho návodu")
        rel = set(g.get("related", []))
        for r in g.get("recommended", []):
            if r.startswith("funkcie:"):
                if r.split(":", 1)[1] not in fid:
                    errors.append(f"{n}: recommended „{r}“ – taká funkcia neexistuje")
            elif r not in gid and r not in fid:
                errors.append(f"{n}: recommended „{r}“ nie je id návodu ani funkcie")
            if r in rel:
                errors.append(f"{n}: „{r}“ je v related aj v recommended (recommended má byť iné)")
            if r == g.get("id"):
                errors.append(f"{n}: recommended odkazuje sám na seba")
        if g.get("feature") and g["feature"] not in fid:
            errors.append(f"{n}: feature „{g['feature']}“ nie je id funkcie z _funkcie/")
        if g.get("updated") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", g["updated"]):
            errors.append(f"{n}: updated má byť RRRR-MM-DD")

        for l in LANGS:
            L = g.get("langs", {}).get(l)
            p = f"{n}/{l}"
            if not L:
                errors.append(f"{p}: chýba jazyk")
                continue
            for k in ("slug", "title", "description", "keywords", "summary", "steps"):
                if not L.get(k):
                    errors.append(f"{p}: chýba „{k}“")
            slug, title, desc = L.get("slug", ""), L.get("title", ""), L.get("description", "")
            if slug and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
                errors.append(f"{p}: slug len malé písmená bez diakritiky, čísla a pomlčky")
            if len(title) > 60:
                errors.append(f"{p}: titul má {len(title)} znakov (max. 60)")
            if desc and not 110 <= len(desc) <= 160:
                errors.append(f"{p}: description má {len(desc)} znakov (110–160)")
            v = L.get("video")
            if v and not (v.get("url", "").startswith("https://") and v.get("title")):
                errors.append(f"{p}: video potrebuje url (https://) a title")

            parts = [("zhrnutie", L.get("summary", ""))]
            for i, s in enumerate(L.get("steps", []), 1):
                if not s.get("title") or not s.get("text"):
                    errors.append(f"{p}: krok {i} bez title alebo text")
                parts.append((f"krok {i}", s.get("text", "")))
                parts.append((f"krok {i} nadpis", s.get("title", "")))
                img = s.get("img")
                if img and not (ROOT / "assets" / "navody" / f"{img}-{l}.webp").is_file():
                    errors.append(f"{p}: krok {i} – chýba snímka assets/navody/{img}-{l}.webp")
            for i, q in enumerate(L.get("faq", []), 1):
                parts.append((f"FAQ {i} otázka", q.get("q", "")))
                parts.append((f"FAQ {i} odpoveď", q.get("a", "")))

            for where, html in parts:
                tc = TagCheck()
                tc.feed(html)
                tc.close()
                errors += [f"{p} ({where}): {x}" for x in tc.errors]
                for href in tc.links:
                    h = href.split("#")[0]
                    if href.startswith(("https://", "mailto:")) or href.startswith("#"):
                        continue
                    if href.startswith("http://"):
                        errors.append(f"{p} ({where}): odkaz cez http:// – použite https:// ({href})")
                    elif re.fullmatch(r"[a-z0-9-]+\.html", h):
                        if h[:-5] not in gslug[l]:
                            errors.append(f"{p} ({where}): odkaz {href} – návod s takým slugom v jazyku {l} neexistuje")
                    elif re.fullmatch(r"\.\./funkcie/[a-z0-9-]+\.html", h):
                        if h[11:-5] not in fslug[l]:
                            errors.append(f"{p} ({where}): odkaz {href} – funkcia s takým slugom v jazyku {l} neexistuje")
                    elif re.fullmatch(r"\.\./blog/[a-z0-9-]+\.html", h):
                        if h[8:-5] not in bslug[l]:
                            errors.append(f"{p} ({where}): odkaz {href} – zverejnený článok v jazyku {l} neexistuje")
                    elif h.endswith("index.html"):
                        errors.append(f"{p} ({where}): odkaz na …/index.html – použite čistú adresu ({href})")
                    else:
                        target = (ROOT / l / "navody" / h).resolve()
                        if not (target.is_file() or target.is_dir()):
                            errors.append(f"{p} ({where}): odkaz {href} vedie na neexistujúci súbor")
                text = re.sub(r"<[^>]+>", " ", html)
                if l == "cs" and re.search(r"ťukn|ťuk", text, re.I):
                    errors.append(f"{p} ({where}): „ťuknout“ – česky „klepnout“")
                if l in TYKANIE:
                    m = re.search(TYKANIE[l], plain_for_tone(html), re.I)
                    if m:
                        errors.append(f"{p} ({where}): asi tykanie – „{m.group(0)}“ (web vyká)")

    if errors:
        print(f"CHYBY ({len(errors)}):")
        for x in errors:
            print(" -", x)
        return 1
    print(f"OK – {len(targets)} návodov bez chýb.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
