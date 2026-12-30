#!/usr/bin/env python3
"""Kontrola článku pred zverejnením.

Použitie:  python3 _blog/check.py _blog/posts/<subor>.json
Výsledok:  "OK" a kód 0, alebo zoznam CHÝB a kód 1.
Pravidlá sú v _blog/README.md.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "_blog" / "posts"
LANGS = ("sk", "cs", "en", "de")
REQUIRED = ("sk", "cs", "en")  # každý článok; "de" je voliteľná – len pri témach vhodných pre DE/AT (pokyn používateľa 6. 12. 2026)
# Kategórie blogu (rovnaké ako CATS v build.py): app = Aplikácia Shoppie, storage = Skladovanie a trvanlivosť,
# holidays = Sviatky, saving = Šetrenie a nákupy
CATEGORIES = ("app", "storage", "holidays", "saving")
ALLOWED_TAGS = {"p", "h2", "h3", "ul", "ol", "li", "strong", "em", "a", "table", "tr", "th", "td", "blockquote", "br"}

# Tykanie (2. osoba jednotného čísla) – časté tvary
TYKANIE = {
    "sk": r"\b(tvoj\w*|tvoj|tebe|teba|tebou|máš|môžeš|chceš|potrebuješ|vieš|budeš|urob|skús|nezabudni|pridaj|kúp|ulož|"
          r"skontroluj|napíš|pozri|vyskúšaj|stiahni|otvor|zapni|vypni|zisti|nakupuj|plánuj|zamraz)\b",
    "cs": r"\b(tvůj|tvoje|tvého|tvému|tvých|tebe|tebou|máš|můžeš|chceš|potřebuješ|víš|budeš|udělej|zkus|nezapomeň|"
          r"přidej|kup|ulož|zkontroluj|napiš|podívej|vyzkoušej|stáhni|otevři|zapni|vypni|zjisti|nakupuj|plánuj|zamraz)\b",
    "de": r"\b(du|dich|dir|dein|deine|deinen|deinem|deiner|deines)\b",  # po nemecky vykáme („Sie“)
}
# Funkcie, ktoré Shoppie NEMÁ – nesmú sa spomínať v súvislosti s aplikáciou
NOT_FEATURES = r"(rozpočet|rozpočt|budget|porovn\w* cien|porovn\w* ceny|srovn\w* cen|compare prices|price comparison|preisvergleich|" \
               r"apple watch|android|export|mac\b|webov[áa] verzi|web version|prihlás|přihláš|sign in|log in|účet|account|" \
               r"haushaltsbuch|webversion|einloggen|konto|samostatn\w* (?:zoznam|seznam)|separate[^.]{0,20}list|eigene\w* liste)"
APP_WORDS = r"(shoppie|aplikáci|aplikaci|the app\b|in the app|die app\b|der app\b)"


# Bezpečnosť potravín (pokyn používateľa 6. 12. 2026): čísla o skladovaní, teplotách a príprave len zo zdrojov EÚ.
FOOD_WORDS = r"(°C|chladnič|chladnick|lednic|mrazni|mrazák|mrazak|mrazen|mrazit|zamraz|rozmraz|surov|syrov|trvanliv|baktéri|bakteri|salmonel|listéri|listeri|fridge|freez|thaw|raw |shelf life|bacteria|kühlschrank|gefrier|einfrier|auftau|haltbarkeit|bakterien|salmonell)"
# Oficiálne zdroje EÚ a členských štátov (úrady pre potraviny, zdravie, legislatíva)
EU_SOURCES = ("efsa.europa.eu", "eur-lex.europa.eu", "food.ec.europa.eu", "ec.europa.eu", "europa.eu",
              "svps.sk", "uvzsr.sk", "mpsr.sk", "szpi.gov.cz", "szu.cz", "szu.gov.cz", "bezpecnostpotravin.cz", "mze.gov.cz",
              "bfr.bund.de", "bmel.de", "verbraucherzentrale.de", "ages.at", "baes.gv.at", "fsai.ie", "anses.fr",
              "livsmedelsverket.se", "foedevarestyrelsen.dk", "ruokavirasto.fi", "voedingscentrum.nl", "nvwa.nl",
              "afsca.be", "aesan.gob.es", "salute.gov.it", "nebih.gov.hu", "gov.pl", "berlin.de",
              "bzfe.de", "ble.de", "zugutfuerdietonne.de", "lgl.bayern.de", "lebensmittelklarheit.de",
              "sozialministerium.at", "oesterreich.gv.at", "bmluk.gv.at", "bml.gv.at")
# Úrady mimo EÚ – nesmú byť zdrojom čísel o bezpečnosti potravín
NON_EU_FOOD = ("usda.gov", "fsis.usda.gov", "fda.gov", "foodsafety.gov", "cdc.gov", "food.gov.uk", "nhs.uk",
               "foodstandards.gov.scot", "inspection.canada.ca", "canada.ca", "foodstandards.gov.au",
               "foodsafety.asn.au", "mpi.govt.nz")


def _host(url):
    m = re.match(r"https?://([^/]+)", url)
    return m.group(1).lower().removeprefix("www.") if m else ""


def check_food(p):
    """Články o potravinách: povinné "food": true, aspoň 2 odkazy na zdroje EÚ, žiadne úrady mimo EÚ."""
    errors = []
    L = p["langs"].get("sk", {})
    blob = L.get("body", "") + " " + " ".join(q.get("a", "") for q in L.get("faq", []))
    hits = len(re.findall(FOOD_WORDS, text(blob), re.I))
    if hits >= 6 and not p.get("food"):
        errors.append(f"článok je o potravinách ({hits} výrazov ako chladnička/mraznička/°C) – doplňte \"food\": true")
    if not p.get("food"):
        return errors
    durations = len(re.findall(r"\d+\s*(?:[–-]|až)?\s*\d*\s*(?:dní|dni|dňa|dňoch|týžd\w*|mesiac\w*|hodín|hodiny|hodinu)\b", text(blob)))
    strict = "°C" in blob or durations >= 3  # článok uvádza teploty alebo lehoty skladovania
    for l in langs_of(p):
        Lx = p["langs"].get(l, {})
        links = re.findall(r'href="(https?://[^"]+)"', Lx.get("body", "") + " ".join(q.get("a", "") for q in Lx.get("faq", [])))
        hosts = [_host(u) for u in links]
        eu = {h for h in hosts if any(h == d or h.endswith("." + d) for d in EU_SOURCES)}
        bad = sorted({h for h in hosts if any(h == d or h.endswith("." + d) for d in NON_EU_FOOD)})
        if strict and len(eu) < 2:
            errors.append(f"[{l}] článok o potravinách potrebuje aspoň 2 odkazy na rôzne zdroje EÚ (EFSA, EUR-Lex, ŠVPS SR, ÚVZ SR, SZPI, SZÚ, BfR, AGES, BZfE, FSAI…), má {len(eu)}")
        if bad:
            errors.append(f"[{l}] zdroj mimo EÚ pri článku o potravinách: {', '.join(bad)} – nahraďte zdrojom EÚ")
    return errors


def langs_of(p):
    """Jazyky, ktoré sa kontrolujú: sk, cs, en vždy; de len ak ju článok má (potom pre ňu platia všetky kontroly)."""
    return [l for l in LANGS if l in REQUIRED or l in p.get("langs", {})]


def text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def check(path):
    errors = []
    p = json.loads(Path(path).read_text(encoding="utf-8"))
    for k in ("id", "date", "langs"):
        if k not in p:
            errors.append(f"chýba pole '{k}'")
    if errors:
        return errors
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", p["date"]):
        errors.append("date musí byť RRRR-MM-DD")
    if "time" in p and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(p["time"])):
        errors.append("time musí byť HH:MM (24 h, miestny čas)")
    others = {}
    for f in POSTS.glob("*.json"):
        if f.resolve() != Path(path).resolve():
            o = json.loads(f.read_text(encoding="utf-8"))
            others[o["id"]] = o
    img = p.get("image")
    if img:
        for k in ("file", "thumb", "share"):
            if not (ROOT / img.get(k, "")).is_file():
                errors.append(f"obrázok '{img.get(k)}' neexistuje")
        for l in langs_of(p):
            alt = p["langs"].get(l, {}).get("image_alt", "")
            if not alt or len(alt) > 200:
                errors.append(f"[{l}] image_alt chýba alebo je dlhší ako 200 znakov")
    # Voliteľné: "category" (reťazec alebo zoznam z CATEGORIES, prvá je hlavná) a "related" (id iných článkov)
    cat = p.get("category")
    if cat is not None:
        cats = [cat] if isinstance(cat, str) else cat
        if not isinstance(cats, list) or not cats or any(c not in CATEGORIES for c in cats):
            errors.append(f"category musí byť jedna alebo viac z: {', '.join(CATEGORIES)} (napr. \"storage\" alebo [\"holidays\", \"storage\"])")
    for rid in p.get("related") or []:
        if rid not in others:
            errors.append(f"related: článok s id '{rid}' neexistuje")
    # "type": "comparison" = porovnanie aplikácií: dlhší text, tabuľka, iné appky sa môžu spomínať s ich funkciami.
    comparison = p.get("type") == "comparison"
    if p["id"] in others:
        errors.append(f"id '{p['id']}' už existuje")
    for l in langs_of(p):
        L = p["langs"].get(l)
        if not L:
            errors.append(f"[{l}] chýba jazyk")
            continue
        missing = [k for k in ("slug", "title", "description", "keywords", "summary", "body", "faq") if not L.get(k)]
        if missing:
            errors.extend(f"[{l}] chýba '{k}'" for k in missing)
            continue
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", L["slug"]):
            errors.append(f"[{l}] slug: len malé písmená bez diakritiky, čísla a pomlčky")
        for o in others.values():
            if o["langs"].get(l, {}).get("slug") == L["slug"]:
                errors.append(f"[{l}] slug '{L['slug']}' už používa článok '{o['id']}'")
        if len(L["title"]) > 65:
            errors.append(f"[{l}] nadpis má {len(L['title'])} znakov (max. 65)")
        if not 110 <= len(L["description"]) <= 160:
            errors.append(f"[{l}] popis má {len(L['description'])} znakov (110–160)")
        sw = len(text(L["summary"]).split())
        if sw > 60:
            errors.append(f"[{l}] zhrnutie má {sw} slov (max. 60)")
        if not 3 <= len(L["faq"]) <= 5:
            errors.append(f"[{l}] FAQ má {len(L['faq'])} otázok (3–5)")
        full = " ".join([L["summary"], L["body"]] + [q["q"] + " " + q["a"] for q in L["faq"]])
        words = len(text(full).split())
        # "recipes": true = článok s celými receptami (suroviny a postup) smie mať do 1400 slov (používateľ 30. 12. 2026)
        recipes = p.get("recipes") is True
        lo, hi = (800, 2200) if comparison else (550, 1400) if recipes else (550, 1000)
        if not lo <= words <= hi:
            errors.append(f"[{l}] dĺžka {words} slov (cieľ {'900–2000' if comparison else '600–1400' if recipes else '600–900'})")
        tags = {t.lower() for t in re.findall(r"</?([a-zA-Z0-9]+)", L["body"])}
        bad = tags - ALLOWED_TAGS
        if bad:
            errors.append(f"[{l}] nepovolené HTML značky: {', '.join(sorted(bad))}")
        if re.search(r'href="[^"]*index\.html', L["body"]):
            errors.append(f"[{l}] odkaz na …/index.html – použite čistú adresu (napr. ../ alebo ../navody/)")
        if L["body"].count("<h2") < 3:
            errors.append(f"[{l}] článok má menej ako 3 nadpisy h2")
        main_kw = L["keywords"][0].lower()
        if main_kw not in (L["title"] + " " + L["description"] + " " + L["summary"]).lower():
            errors.append(f"[{l}] hlavné kľúčové slovo '{main_kw}' nie je v nadpise, popise ani zhrnutí")
        if l in TYKANIE:
            hits = sorted({m.group(0) for m in re.finditer(TYKANIE[l], text(full), re.I)})
            if hits:
                errors.append(f"[{l}] možné tykanie: {', '.join(hits)}")
        for sent in re.split(r"(?<=[.!?])\s+", text(full)):
            # V porovnaní aplikácií sa iné appky (Android, účet…) spomínajú bežne – kontrolujú sa len vety o Shoppie.
            app_words = r"shoppie" if comparison else APP_WORDS
            if re.search(app_words, sent, re.I) and re.search(NOT_FEATURES, sent, re.I):
                errors.append(f"[{l}] veta spomína funkciu, ktorú Shoppie nemá: „{sent[:120]}“")
        for href in re.findall(r'href="([^"]+)"', L["body"]):
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = (ROOT / l / "blog" / href).resolve()
            slugs = {o["langs"][l]["slug"] + ".html" for o in others.values() if l in o["langs"]}
            if not target.exists() and Path(href).name not in slugs:
                errors.append(f"[{l}] neplatný odkaz: {href}")
    errors += check_duplicates(p, others)
    errors += check_pages(p)
    errors += check_social(p)
    errors += check_food(p)
    errors += check_time_sensitive(p)
    return errors


# Časovo citlivé údaje (pokyn používateľa 18. 12. 2026): otváracie hodiny, ceny, sadzby, návrhy zákonov, údaje „k dátumu“
# – článok musí mať pole "time_sensitive" ({"what": "...", "sources": ["https://..."], "until": "RRRR-MM-DD" alebo null}).
# Večerná Kontrola ich podľa zoznamu z _blog/casovo_citlive.py overuje u zdroja a hlási, čo treba aktualizovať.
TIME_WORDS = (r"(zatiaľ neozn[aá]m|zatím neozn[aá]m|not yet announced|noch nicht bekannt|"
              r"\b[Kk] \d{1,2}\. ?\d{1,2}\. ?20\d\d|\bas of \d{1,2} \w+ 20\d\d|"
              r"otváracie hodiny reťaz|otevírací doba řetěz|chain hours|"
              r"návrh (?:zákona|poslancov)|druhého čítania|€ za kWh|Kč za kWh)")


def check_time_sensitive(p):
    errors = []
    ts = p.get("time_sensitive")
    if ts is not None:
        if not isinstance(ts, dict) or not str(ts.get("what", "")).strip():
            errors.append('time_sensitive: musí byť {"what": "čo sa môže zmeniť", "sources": [...], "until": ...}')
        else:
            src = ts.get("sources")
            if not isinstance(src, list) or not src or any(not str(u).startswith("http") for u in src):
                errors.append("time_sensitive.sources: aspoň jeden odkaz (https://…), kde sa údaj overí")
            until = ts.get("until")
            if until is not None and not re.fullmatch(r"20\d\d-\d\d-\d\d", str(until)):
                errors.append("time_sensitive.until: dátum RRRR-MM-DD alebo null (kontrolovať stále)")
        return errors
    for l in langs_of(p):
        L = p["langs"].get(l) or {}
        m = re.search(TIME_WORDS, re.sub(r"<[^>]+>", " ", L.get("body", "")))
        if m:
            errors.append(f"[{l}] článok má časovo citlivý údaj („{m.group(0)}“) – doplňte pole \"time_sensitive\" (README)")
            break
    return errors


STOP = {"a", "aj", "na", "v", "vo", "do", "s", "so", "z", "zo", "k", "ku", "o", "pre", "pri", "po", "ako", "čo", "co",
        "je", "sa", "si", "a", "i", "the", "and", "or", "of", "to", "in", "for", "on", "with", "how", "what", "your",
        "vaše", "váš", "vás", "jak", "pro", "se", "ve", "za", "od", "bez", "kde", "kedy", "kdy", "2026", "2027"}


def _words(s):
    return {w for w in re.findall(r"\w+", s.lower()) if w not in STOP and len(w) > 2}


def _similar(a, b):
    a, b = _words(a), _words(b)
    return len(a & b) / len(a | b) if a and b else 0.0


def check_duplicates(p, others):
    """Blokuje článok, ktorý je takmer rovnaký ako existujúci (rovnaké kľúčové slovo, podobný nadpis alebo text).
    Google trestá množstvo podobných stránok bez pridanej hodnoty."""
    errors = []
    for l in langs_of(p):
        L = p["langs"].get(l) or {}
        if not L.get("keywords") or not L.get("title"):
            continue
        kw = L["keywords"][0].strip().lower()
        body = _words(text(L.get("body", "")))
        for o in others.values():
            O = o["langs"].get(l) or {}
            if not O.get("keywords"):
                continue
            if O["keywords"][0].strip().lower() == kw:
                errors.append(f"[{l}] hlavné kľúčové slovo '{kw}' už má článok '{o['id']}'")
            if _similar(L["title"], O.get("title", "")) >= 0.6:
                errors.append(f"[{l}] nadpis je príliš podobný článku '{o['id']}': „{O.get('title')}“")
            ob = _words(text(O.get("body", "")))
            if body and ob and len(body & ob) / len(body | ob) >= 0.5:
                errors.append(f"[{l}] text je príliš podobný článku '{o['id']}' (rovnaká téma) – vyberte inú tému alebo uhol")
    return errors


def check_pages(p):
    """Audit 12. 12. 2026: článok nesmie súťažiť so stránkou trvanlivosti, nástrojom ani návodom o tú istú tému
    (Google potom nevie, ktorú ukázať, a obe sú nižšie). Vtedy treba iný uhol a odkaz na tú stránku."""
    errors = []
    pages = []
    for folder, kind in (("_trvanlivost", "trvanlivosť"), ("_nastroje", "nástroj"), ("_navody", "návod")):
        for f in sorted((ROOT / folder).glob("*.json")):
            try:
                pages.append((kind, json.loads(f.read_text(encoding="utf-8"))))
            except ValueError:
                continue
    for l in langs_of(p):
        L = p["langs"].get(l) or {}
        if not L.get("title"):
            continue
        kw = (L.get("keywords") or [""])[0].strip().lower()
        for kind, o in pages:
            O = (o.get("langs") or {}).get(l) or {}
            t = O.get("title") or O.get("h1") or ""
            if not t:
                continue
            if _similar(L["title"], t) >= 0.5 or (kw and _similar(kw, t) >= 0.75):
                errors.append(f"[{l}] téma sa kryje so stránkou ({kind}) „{t}“ – zvoľte iný uhol a na tú stránku odkážte")
    return errors


def check_social(p):
    """Príspevok na Facebook a Instagram (pole "social", nepovinné)."""
    s = p.get("social")
    if s is None:
        return []
    errors = []
    for k in ("headline", "subline", "image", "fb", "ig"):
        if not isinstance(s.get(k), str) or not s.get(k).strip():
            errors.append(f"[social] chýba pole '{k}'")
    if errors:
        return errors
    if not (ROOT / s["image"]).exists():
        errors.append(f"[social] obrázok '{s['image']}' neexistuje")
    url = f"https://shoppieapp.eu/sk/blog/{p['langs']['sk']['slug']}.html"
    if url not in s["fb"]:
        errors.append(f"[social] fb musí obsahovať odkaz {url}")
    if "Odkaz nájdete v profile" not in s["ig"] or "http" in s["ig"]:
        errors.append("[social] ig musí mať „Odkaz nájdete v profile 🔗“ a žiadny odkaz")
    for k in ("fb", "ig"):
        t = s[k]
        if len(t) > 900:
            errors.append(f"[social] {k} má {len(t)} znakov (max. 900)")
        if re.search(r"<[a-z/][^>]*>", t):
            errors.append(f"[social] {k} obsahuje HTML")
        if "#shoppie" not in t:
            errors.append(f"[social] {k} nemá hashtag #shoppie")
        hits = sorted({m.group(0) for m in re.finditer(TYKANIE["sk"], t, re.I)})
        if hits:
            errors.append(f"[social] {k} – možné tykanie: {', '.join(hits)}")
        for sent in re.split(r"(?<=[.!?\n])\s+", t):
            if re.search(APP_WORDS, sent, re.I) and re.search(NOT_FEATURES, sent, re.I):
                errors.append(f"[social] {k} spomína funkciu, ktorú Shoppie nemá: „{sent[:100]}“")
    return errors


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    errs = check(sys.argv[1])
    if errs:
        print("CHYBY:")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print("OK")
