"""Stránky „Ako dlho vydrží …“ – generuje {sk,cs,en,de}/trvanlivost/ zo súborov _trvanlivost/*.json.

Volá ho _blog/build.py. Každá stránka patrí k nástroju „Ako dlho vydrží potravina“ (nastroje/trvanlivost-potravin.html).
Formát:
{
  "id": "vajcia", "order": 1, "updated": "RRRR-MM-DD",
  "sources": [{"name": "EFSA: Food date labelling (Safe2Eat)", "url": "https://www.efsa.europa.eu/en/safe2eat/food-date-labelling"}, ...],
  "langs": { "sk": { "slug", "name" (krátky názov do zoznamov), "title" (max. 65 znakov), "description" (110–160),
                     "summary" (priama odpoveď, max. 60 slov), "body" (HTML, aspoň 3× h2, tabuľka časov), "faq": [{"q","a"}] },
             "cs": {...}, "en": {...} }
}
Pravidlá: vykanie, žiadne vymyslené čísla – lehoty a teploty len zo zdrojov EÚ (EFSA, Ruokavirasto, BfR, FSAI, AGES, EUR-Lex,
bezpecnostpotravin.cz…), nikdy USDA/FDA/UK; kde EÚ číslo nedáva, „podľa dátumu na obale“. Každá stránka musí mať vlastný užitočný obsah
(ako skladovať, ako spoznať pokazené, mrazenie) – žiadne šablónové vety bez obsahu.
"""
import json
import re
import sys

import build as b
import check as c

SRC = b.ROOT / "_trvanlivost"
e = b.e
TOOL = {"sk": "trvanlivost-potravin.html", "cs": "trvanlivost-potravin.html", "en": "how-long-does-food-last.html",
        "de": "wie-lange-halten-lebensmittel.html"}
S = {
    "sk": dict(tools="Nástroje", tool="Ako dlho vydrží potravina", summary="Stručne", faq="Časté otázky",
               sources="Zdroje", updated="Aktualizované", more="Ďalšie potraviny", all="Všetky potraviny v tabuľke",
               note="Časy platia pre chladničku do 5 °C (ideálne okolo 4 °C) a mrazničku pri −18 °C. Dátum „spotrebujte do“ na obale má vždy prednosť."),
    "cs": dict(tools="Nástroje", tool="Jak dlouho vydrží potravina", summary="Stručně", faq="Časté otázky",
               sources="Zdroje", updated="Aktualizováno", more="Další potraviny", all="Všechny potraviny v tabulce",
               note="Časy platí pro lednici do 5 °C (ideálně kolem 4 °C) a mrazák při −18 °C. Datum „spotřebujte do“ na obalu má vždy přednost."),
    "en": dict(tools="Tools", tool="How long does food last", summary="In short", faq="Frequently asked questions",
               sources="Sources", updated="Updated", more="More foods", all="All foods in the table",
               note="Times assume a fridge at 5 °C or below (ideally around 4 °C) and a freezer at −18 °C. A “use by” date on the pack always comes first."),
    "de": dict(tools="Tools", tool="Wie lange halten Lebensmittel", summary="Kurz gesagt", faq="Häufige Fragen",
               sources="Quellen", updated="Aktualisiert am", more="Weitere Lebensmittel", all="Alle Lebensmittel in der Tabelle",
               note="Die Zeiten gelten für einen Kühlschrank mit höchstens 5 °C (ideal sind etwa 4 °C) und einen Gefrierschrank mit −18 °C. Ein Verbrauchsdatum („zu verbrauchen bis“) auf der Verpackung geht immer vor."),
}


def load():
    items = []
    for f in sorted(SRC.glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        if not p.get("draft"):
            items.append(p)
    return sorted(items, key=lambda p: p.get("order", 99))


def url(p, lang):
    return f"{b.SITE}/{lang}/trvanlivost/{p['langs'][lang]['slug']}.html"


def validate(items):
    errors = []
    slugs = {l: set() for l in b.LANGS}
    for p in items:
        for l in b.LANGS:
            L = p["langs"].get(l) or {}
            for k in ("slug", "name", "title", "description", "summary", "body", "faq"):
                if not L.get(k):
                    errors.append(f"{p['id']} [{l}] chýba {k}")
            if errors:
                continue
            if L["slug"] in slugs[l]:
                errors.append(f"{p['id']} [{l}] duplicitný slug")
            slugs[l].add(L["slug"])
            if len(L["title"]) > 65:
                errors.append(f"{p['id']} [{l}] nadpis má {len(L['title'])} znakov (max. 65)")
            if not 100 <= len(L["description"]) <= 160:
                errors.append(f"{p['id']} [{l}] popis má {len(L['description'])} znakov (100–160)")
            full = c.text(" ".join([L["summary"], L["body"]] + [q["q"] + " " + q["a"] for q in L["faq"]]))
            if len(full.split()) < 230:
                errors.append(f"{p['id']} [{l}] len {len(full.split())} slov – stránka musí mať vlastný obsah (min. 230)")
            if L["body"].count("<h2") < 3 or "<table" not in L["body"]:
                errors.append(f"{p['id']} [{l}] chýba tabuľka alebo aspoň 3 nadpisy h2")
            if l in c.TYKANIE:
                hits = sorted({m.group(0) for m in re.finditer(c.TYKANIE[l], full, re.I)})
                if hits:
                    errors.append(f"{p['id']} [{l}] možné tykanie: {', '.join(hits)}")
    return errors


def build_page(p, lang, items):
    t, L = S[lang], p["langs"][lang]
    canonical = url(p, lang)
    alternates = {l: url(p, l) for l in b.LANGS}
    alt_rel = {l: f"../../{l}/trvanlivost/{p['langs'][l]['slug']}.html" for l in b.LANGS}
    body, _ = b.add_heading_ids(L["body"])
    tool_url = f"{b.SITE}/{lang}/nastroje/{TOOL[lang]}"
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": L["title"], "description": L["description"],
         "inLanguage": lang, "url": canonical, "dateModified": p.get("updated"),
         "author": {"@type": "Person", "name": b.AUTHOR}, "publisher": {"@id": f"{b.SITE}/#organization"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": b.T[lang]["home"], "item": f"{b.SITE}/{lang}/"},
            {"@type": "ListItem", "position": 2, "name": t["tools"], "item": f"{b.SITE}/{lang}/nastroje/"},
            {"@type": "ListItem", "position": 3, "name": t["tool"], "item": tool_url},
            {"@type": "ListItem", "position": 4, "name": L["name"], "item": canonical}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", q["a"])}}
            for q in L["faq"]]},
    ]
    faq = "".join(f'\n        <details><summary>{e(q["q"])}</summary><div class="answer"><p>{q["a"]}</p></div></details>'
                  for q in L["faq"])
    src = "".join(f'<li><a href="{s["url"]}">{e(s.get("name_" + lang) or s["name"])}</a></li>' for s in p.get("sources", []))
    others = "".join(f'<li><a href="{o["langs"][lang]["slug"]}.html">{e(o["langs"][lang]["name"])}</a></li>'
                     for o in items if o["id"] != p["id"])
    upd = p.get("updated")
    meta = f'<p class="meta">{t["updated"]} <time datetime="{upd}">{b.fmt_date(upd, lang)}</time></p>' if upd else ""
    return b.head(lang, f'{L["title"]} – Shoppie', L["description"], canonical, alternates, "article",
                  "".join(b.jsonld(x) for x in ld)) + b.header(lang, "tools", alt_rel, "../") + f"""
<main id="main" class="page post">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../">{b.T[lang]['home']}</a> › <a href="../nastroje/">{t['tools']}</a> › <a href="../nastroje/{TOOL[lang]}">{t['tool']}</a></nav>
    <article>
      <h1>{e(L['title'])}</h1>
      {meta}
      <aside class="post-summary" aria-label="{t['summary']}"><h2>{t['summary']}</h2><p>{L['summary']}</p></aside>
      <div class="post-body">
{body}
      <p class="meta">{t['note']}</p>
      </div>
      <section class="post-faq" aria-labelledby="faq-h">
        <h2 id="faq-h">{t['faq']}</h2>
        <div class="card faq">{faq}
        </div>
      </section>
      <section class="post-body"><h2>{t['sources']}</h2><ul>{src}</ul></section>{b.food_note(lang, "../", upd)}
      <aside class="post-cta">
        <img src="../../assets/logo.svg" data-xmas="../../assets/img/xmas/icon-christmas.png" alt="{b.T[lang]['logo_alt']}" width="64" height="64">
        <div><h2>{b.T[lang]['cta_h']}</h2><p>{b.T[lang]['cta_p']}</p></div>
        {b.badge(lang, '../../', 'trvanlivost-' + p['id'] + '-' + lang)}
      </aside>
    </article>
    <section class="tool-others"><h2>{t['more']}</h2><ul>{others}</ul>
      <p><a href="../nastroje/{TOOL[lang]}">→ {t['all']}</a></p></section>
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_all():
    items = load()
    if not items:
        return [], {}
    errors = validate(items)
    if errors:
        sys.exit("Trvanlivosť – chyby:\n - " + "\n - ".join(errors))
    for lang in b.LANGS:
        d = b.ROOT / lang / "trvanlivost"
        d.mkdir(parents=True, exist_ok=True)
        keep = set()
        for p in items:
            name = p["langs"][lang]["slug"] + ".html"
            keep.add(name)
            (d / name).write_text(build_page(p, lang, items), encoding="utf-8")
        for f in d.glob("*.html"):
            if f.name not in keep:
                f.unlink()
    groups = [{l: url(p, l) for l in b.LANGS} for p in items]
    return groups, {url(p, l): p["updated"] for p in items for l in b.LANGS if p.get("updated")}
