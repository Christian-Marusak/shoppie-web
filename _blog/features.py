"""Funkcie Shoppie – generuje {sk,cs,en,de}/funkcie/ zo súborov _funkcie/*.json.

Volá ho _blog/build.py (python3 _blog/build.py). Formát stránky funkcie:
{
  "id": "sken-blocku", "order": 3, "icon": "receipt" (id ikony z assets/icons.svg), "updated": "RRRR-MM-DD",
  "guides": ["sken-blocku", "sken-nerozpoznal"],      # id návodov z _navody/
  "related": ["spotreba"],                             # id iných funkcií
  "new": "1.2" (voliteľné) – štítok „Nové v 1.2“ (stránka aj prehľad, prehľad ich dá do skupiny navrch),
  "improved": "1.2" (voliteľné) – štítok „Vylepšené v 1.2“ pri staršej funkcii s novinkou z 1.2,
  "shots": ["10-3", "12-1"],                           # max. 2 snímky z assets/navody/<id>-<jazyk>.webp
  "langs": { "sk": { "slug", "old_slugs": [...] (voliteľné – staré adresy, presmerujú sa), "name" (krátky názov na kartu), "title", "description", "keywords": [...],
                     "summary", "shots_alt": ["…", "…"], "body" (HTML, h2/h3/p/ul/ol/li/strong/em/a/table…),
                     "faq": [{"q", "a"}] }, "cs": {...}, "en": {...} }
}
Pravidlá obsahu: _blog/README.md (vykanie, len funkcie zo zoznamu „Čo Shoppie naozaj vie“).
Návody: k "guides" sa pridajú aj návody z _navody/, ktoré majú "feature": "<id tejto funkcie>".
"""
import json
import re
import sys
from pathlib import Path

import build as b
import check as c

SRC = b.ROOT / "_funkcie"
IMG = b.ROOT / "assets" / "navody"
e = b.e
ALLOWED = {"p", "h2", "h3", "ul", "ol", "li", "strong", "em", "a", "table", "tr", "th", "td", "blockquote", "br"}

F = {
    "sk": dict(eyebrow="Nákupný zoznam pre iPhone", h1="Funkcie", title="Funkcie Shoppie – nákupný zoznam pre iPhone",
               desc="Čo vie Shoppie: rýchly nákupný zoznam, spoločná domácnosť cez iCloud, sken bločku, "
                    "Spotreba s dátumami spotreby, záruky a ďalšie. Zadarmo a bez registrácie.",
               lead="Všetko, čo Shoppie vie – prehľadne na jednom mieste. Ku každej funkcii nájdete aj návody krok za krokom.",
               summary="Stručne", faq="Časté otázky", guides="Návody krok za krokom", related="Súvisiace funkcie",
               back="Všetky funkcie", more="Zistiť viac", updated="Aktualizované", shot="Snímka obrazovky",
               g_new="Nové vo verzii {v}", g_new_p="Prehľad všetkých noviniek nájdete na stránke <a href=\"../shoppie-1-2.html\">Shoppie 1.2</a>.",
               g_rest="Ďalšie funkcie"),
    "cs": dict(eyebrow="Nákupní seznam pro iPhone", h1="Funkce", title="Funkce Shoppie – nákupní seznam pro iPhone",
               desc="Co všechno Shoppie umí: rychlý nákupní seznam, společná domácnost přes iCloud, sken účtenky, "
                    "Spotřeba s daty spotřeby, záruky a další. Zdarma a bez registrace.",
               lead="Vše, co Shoppie umí – přehledně na jednom místě. Ke každé funkci najdete i návody krok za krokem.",
               summary="Stručně", faq="Časté otázky", guides="Návody krok za krokem", related="Související funkce",
               back="Všechny funkce", more="Zjistit víc", updated="Aktualizováno", shot="Snímek obrazovky",
               g_new="Nové ve verzi {v}", g_new_p="Přehled všech novinek najdete na stránce <a href=\"../shoppie-1-2.html\">Shoppie 1.2</a>.",
               g_rest="Další funkce"),
    "en": dict(eyebrow="The iPhone shopping list", h1="Features", title="Shoppie features – the iPhone shopping list",
               desc="Everything Shoppie can do: fast shopping list, shared household via iCloud, receipt scanning, "
                    "Pantry with best-before dates and warranties. Free, no sign-up.",
               lead="Everything Shoppie can do, in one place. Each feature links to step-by-step guides.",
               summary="In short", faq="Frequently asked questions", guides="Step-by-step guides",
               related="Related features", back="All features", more="Learn more", updated="Updated",
               shot="Screenshot", g_new="New in version {v}",
               g_new_p="See everything that’s new on the <a href=\"../shoppie-1-2.html\">Shoppie 1.2</a> page.",
               g_rest="More features"),
    "de": dict(eyebrow="Die Einkaufsliste fürs iPhone", h1="Funktionen", title="Funktionen von Shoppie – Einkaufsliste fürs iPhone",
               desc="Was Shoppie kann: schnelle Einkaufsliste, gemeinsamer Haushalt per iCloud, Kassenbon-Scan, "
                    "Vorrat mit Haltbarkeitsdaten und Garantien. Gratis, ohne Anmeldung.",
               lead="Alles, was Shoppie kann, übersichtlich an einem Ort. Zu jeder Funktion finden Sie Anleitungen Schritt für Schritt.",
               summary="Kurz gesagt", faq="Häufige Fragen", guides="Anleitungen Schritt für Schritt",
               related="Ähnliche Funktionen", back="Alle Funktionen", more="Mehr erfahren", updated="Aktualisiert am",
               shot="Bildschirmfoto", g_new="Neu in Version {v}",
               g_new_p="Alle Neuerungen finden Sie auf der Seite <a href=\"../shoppie-1-2.html\">Shoppie 1.2</a>.",
               g_rest="Weitere Funktionen"),
}
# Štítky „Nové v 1.2“ / „Vylepšené v 1.2“ – rovnaký text a trieda .badge-new ako v guides.py (new_badge)
NEW = {"sk": "Nové v {v}", "cs": "Nové ve verzi {v}", "en": "New in {v}", "de": "Neu in {v}"}
IMPROVED = {"sk": "Vylepšené v {v}", "cs": "Vylepšeno ve verzi {v}", "en": "Improved in {v}", "de": "Verbessert in {v}"}


def new_badge(item, lang):
    """Štítok pri funkcii (alebo návode) s poľom "new": "1.2"; pri "improved": "1.2" štítok „Vylepšené v 1.2“."""
    if item.get("new"):
        return f' <span class="badge-new">{NEW[lang].format(v=item["new"])}</span>'
    if item.get("improved"):
        return f' <span class="badge-new badge-upd">{IMPROVED[lang].format(v=item["improved"])}</span>'
    return ""


def validate(f, p):
    errs = []
    for k in ("id", "order", "icon", "langs"):
        if k not in p:
            errs.append(f"chýba {k}")
    for l in b.LANGS:
        L = p.get("langs", {}).get(l)
        if not L:
            errs.append(f"[{l}] chýba jazyk")
            continue
        miss = [k for k in ("slug", "name", "title", "description", "keywords", "summary", "body", "faq") if not L.get(k)]
        if miss:
            errs.append(f"[{l}] chýba {', '.join(miss)}")
            continue
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", L["slug"]):
            errs.append(f"[{l}] zlý slug")
        if len(L["title"]) > 60:  # + " – Shoppie" = max. 70 znakov v <title> (Bing)
            errs.append(f"[{l}] nadpis má {len(L['title'])} znakov (max. 60)")
        if not 110 <= len(L["description"]) <= 160:
            errs.append(f"[{l}] popis má {len(L['description'])} znakov (110–160)")
        bad = {t.lower() for t in re.findall(r"</?([a-zA-Z0-9]+)", L["body"])} - ALLOWED
        if bad:
            errs.append(f"[{l}] nepovolené značky: {', '.join(sorted(bad))}")
        if re.search(r'href="[^"]*index\.html', L["body"]):
            errs.append(f"[{l}] odkaz na index.html")
        if L["body"].count("<h2") < 3:
            errs.append(f"[{l}] menej ako 3 nadpisy h2")
        full = " ".join([L["summary"], L["body"]] + [q["q"] + " " + q["a"] for q in L["faq"]])
        if l in c.TYKANIE:
            hits = sorted({m.group(0) for m in re.finditer(c.TYKANIE[l], c.text(full), re.I)})
            if hits:
                errs.append(f"[{l}] možné tykanie: {', '.join(hits)}")
        kw = L["keywords"][0].lower()
        if kw not in (L["title"] + " " + L["description"] + " " + L["summary"]).lower():
            errs.append(f"[{l}] hlavné kľúčové slovo '{kw}' nie je v nadpise, popise ani zhrnutí")
    return [f"{f.name}: {x}" for x in errs]


def load():
    feats, errs = [], []
    for f in sorted(SRC.glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        errs += validate(f, p)
        feats.append(p)
    if errs:
        sys.exit("CHYBY vo funkciách:\n - " + "\n - ".join(errs))
    feats.sort(key=lambda p: p["order"])
    return feats


def url(p, lang):
    return f"{b.SITE}/{lang}/funkcie/{p['langs'][lang]['slug']}.html"


def shot_file(img, lang):
    """Snímka v jazyku stránky; ak chýba, v jazyku z b.SHOT_LANG (DE → EN, aplikácia zatiaľ nie je po nemecky)."""
    f = IMG / f"{img}-{lang}.webp"
    if not f.is_file() and lang in b.SHOT_LANG:
        f = IMG / f"{img}-{b.SHOT_LANG[lang]}.webp"
    return f


def shots_html(p, lang):
    L, out = p["langs"][lang], []
    alts = L.get("shots_alt") or []
    for i, img in enumerate(p.get("shots", [])[:2]):
        f = shot_file(img, lang)
        if not f.is_file():
            continue
        from PIL import Image
        w, h = Image.open(f).size
        alt = alts[i] if i < len(alts) else f"{F[lang]['shot']}: {L['name']}"
        out.append(f'<figure class="howto-shot"><img src="../../assets/navody/{f.name}" alt="{e(alt)}" '
                   f'width="{w}" height="{h}" loading="{"eager" if i == 0 else "lazy"}"></figure>')
    return (f'\n      <div class="feature-shots">{"".join(out)}</div>' if out else ""), \
        [f"{b.SITE}/assets/navody/{shot_file(img, lang).name}" for img in p.get("shots", [])[:2]
         if shot_file(img, lang).is_file()]


def feature_guides(p, guides_by_id):
    """Návody z "guides" (v tomto poradí) + návody, ktoré samy odkazujú na funkciu ("feature": id), podľa poradia."""
    ids = [g for g in p.get("guides", []) if g in guides_by_id]
    auto = sorted((g for g in guides_by_id.values() if g.get("feature") == p["id"] and g["id"] not in ids),
                  key=lambda g: (g.get("order", 999), g["id"]))
    return [guides_by_id[g] for g in ids] + auto


def build_page(p, lang, by_id, guides_by_id):
    t, L = F[lang], p["langs"][lang]
    canonical = url(p, lang)
    alternates = {l: url(p, l) for l in b.LANGS}
    alt_rel = {l: f"../../{l}/funkcie/{p['langs'][l]['slug']}.html" for l in b.LANGS}
    body, _ = b.add_heading_ids(L["body"])
    shots, shot_urls = shots_html(p, lang)
    faq = L["faq"]
    article = {"@context": "https://schema.org", "@type": "Article", "headline": L["title"],
               "description": L["description"], "inLanguage": lang, "url": canonical,
               "author": {"@type": "Organization", "name": "Shoppie", "url": f"{b.SITE}/"},
               "publisher": b.publisher_ld(),
               "about": {"@type": "MobileApplication", "@id": b.APP_ID, "name": "Shoppie"}}
    if p.get("updated"):  # rovnaké pole ako viditeľný dátum „Aktualizované“
        article["datePublished"] = article["dateModified"] = p["updated"]
    if shot_urls:
        article["image"] = shot_urls
    ld = [article,
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q["q"],
               "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", q["a"])}} for q in faq]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": b.T[lang]["home"], "item": f"{b.SITE}/{lang}/"},
              {"@type": "ListItem", "position": 2, "name": t["h1"], "item": f"{b.SITE}/{lang}/funkcie/"},
              {"@type": "ListItem", "position": 3, "name": L["name"], "item": canonical}]}]
    extra = "".join(b.jsonld(x) for x in ld)
    items = "".join(f'\n        <details><summary>{e(q["q"])}</summary><div class="answer"><p>{q["a"]}</p></div></details>'
                    for q in faq)
    faq_html = (f'\n      <section class="post-faq" aria-labelledby="faq-h">\n        <h2 id="faq-h">{t["faq"]}</h2>'
                f'\n        <div class="card faq">{items}\n        </div>\n      </section>')
    gl = feature_guides(p, guides_by_id)
    guides_html = ""
    if gl:
        lis = "".join(f'<li><a href="../navody/{g["langs"][lang]["slug"]}.html">{e(g["langs"][lang]["title"])}</a>'
                      f'{new_badge(g, lang)}</li>' for g in gl)
        guides_html = f'\n      <nav class="howto-related" aria-labelledby="gd-h"><h2 id="gd-h">{t["guides"]}</h2><ul>{lis}</ul></nav>'
    rel = [by_id[r] for r in p.get("related", []) if r in by_id]
    rel_html = ""
    if rel:
        lis = "".join(f'<li><a href="{r["langs"][lang]["slug"]}.html">{e(r["langs"][lang]["name"])}</a></li>'
                      for r in rel)
        rel_html = f'\n      <nav class="howto-related" aria-labelledby="rel-h"><h2 id="rel-h">{t["related"]}</h2><ul>{lis}</ul></nav>'
    upd = p.get("updated")
    meta = f'\n      <p class="meta">{t["updated"]} <time datetime="{upd}">{b.fmt_date(upd, lang)}</time></p>' if upd else ""
    return b.head(lang, f'{L["title"]} – Shoppie', L["description"], canonical, alternates, "article", extra) + \
        b.header(lang, "features", alt_rel, "../") + f"""
<main id="main" class="page post feature">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../">{b.T[lang]['home']}</a> › <a href="./">{t['h1']}</a> › {e(L['name'])}</nav>
    <article>
      <h1>{e(L['title'])}{new_badge(p, lang)}</h1>{meta}
      <aside class="post-summary" aria-label="{t['summary']}"><h2>{t['summary']}</h2><p>{L['summary']}</p></aside>{shots}
      <div class="post-body">{body}</div>{faq_html}{guides_html}{rel_html}
      <aside class="post-cta">
        {b.cta_logo(lang)}
        <div><h2>{b.T[lang]['cta_h']}</h2><p>{b.T[lang]['cta_p']}</p></div>
        {b.badge(lang, '../../', 'funkcia-' + p['id'] + '-' + lang)}
      </aside>
    </article>
    <p class="post-back"><a href="./">← {t['back']}</a></p>
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_hub(feats, lang):
    t = F[lang]
    canonical = f"{b.SITE}/{lang}/funkcie/"
    alternates = {l: f"{b.SITE}/{l}/funkcie/" for l in b.LANGS}
    alt_rel = {l: f"../../{l}/funkcie/" for l in b.LANGS}
    def cards(ps):
        return "".join(f"""
        <li><a class="card howto-card feature-card" href="{p['langs'][lang]['slug']}.html"><span class="feature-icon" aria-hidden="true"><svg class="ico"><use href="../../assets/icons.svg#{p['icon']}"/></svg></span><h3>{e(p['langs'][lang]['name'])}{new_badge(p, lang)}</h3><p>{e(p['langs'][lang]['description'])}</p><span class="post-more" aria-hidden="true">{t['more']} →</span></a></li>"""
                       for p in ps)

    # Skupina „Nové vo verzii 1.2“ navrchu (pokyn používateľa 10. 12. 2026), potom ostatné funkcie
    versions = sorted({p["new"] for p in feats if p.get("new")}, key=lambda v: [int(x) for x in v.split(".")],
                      reverse=True)
    groups = [(f"new-{v.replace('.', '-')}", t["g_new"].format(v=v), t["g_new_p"] if v == "1.2" else "",
               [p for p in feats if p.get("new") == v]) for v in versions]
    groups.append(("rest", t["g_rest"], "", [p for p in feats if not p.get("new")]))
    groups = [g for g in groups if g[3]]
    feats = [p for g in groups for p in g[3]]  # poradie aj pre ItemList v JSON-LD
    sections = "".join(f"""
    <section class="howto-group feature-group{' feature-group-new' if gid.startswith('new') else ''}" aria-labelledby="fg-{gid}">
      <h2 id="fg-{gid}">{name}</h2>{f'{chr(10)}      <p class="feature-group-note">{note}</p>' if note else ''}
      <ul class="howto-list feature-list">{cards(ps)}
      </ul>
    </section>""" for gid, name, note, ps in groups)
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": t["title"], "description": t["desc"],
           "inLanguage": lang, "url": canonical,
           "mainEntity": {"@type": "ItemList", "itemListElement": [
               {"@type": "ListItem", "position": i, "url": url(p, lang), "name": p["langs"][lang]["name"]}
               for i, p in enumerate(feats, 1)]}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": b.T[lang]["home"], "item": f"{b.SITE}/{lang}/"},
              {"@type": "ListItem", "position": 2, "name": t["h1"], "item": canonical}]}]
    return b.head(lang, t["title"], t["desc"], canonical, alternates, "website", "".join(b.jsonld(x) for x in ld)) + \
        b.header(lang, "features", alt_rel, "../") + f"""
<main id="main" class="page howto-hub feature-hub">
  <div class="wrap">
    <p class="eyebrow">{t['eyebrow']}</p>
    <h1>{t['h1']}</h1>
    <p class="lead">{t['lead']}</p>{sections}
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_all(guides):
    feats = load()
    if not feats:
        return [], {}
    by_id = {p["id"]: p for p in feats}
    guides_by_id = {g["id"]: g for g in guides}
    for lang in b.LANGS:
        d = b.ROOT / lang / "funkcie"
        d.mkdir(parents=True, exist_ok=True)
        keep = {"index.html"}
        for p in feats:
            name = p["langs"][lang]["slug"] + ".html"
            keep.add(name)
            (d / name).write_text(build_page(p, lang, by_id, guides_by_id), encoding="utf-8")
        b.write_redirects(d, [(p["langs"][lang].get("old_slugs"), p["langs"][lang]["slug"],
                               p["langs"][lang]["title"], url(p, lang)) for p in feats], keep)
        for f in d.glob("*.html"):
            if f.name not in keep:
                f.unlink()
        (d / "index.html").write_text(build_hub(feats, lang), encoding="utf-8")
    groups = [{l: f"{b.SITE}/{l}/funkcie/" for l in b.LANGS}]
    groups += [{l: url(p, l) for l in b.LANGS} for p in feats]
    return groups, {url(p, l): p["updated"] for p in feats for l in b.LANGS if p.get("updated")}
