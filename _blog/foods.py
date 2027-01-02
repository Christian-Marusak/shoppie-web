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
Voliteľne "group": "meat" | "dairy" | "cooked" | "veg" (sekcia na rozcestníku /<jazyk>/trvanlivost/; ak chýba, použije sa GROUP_OF
podľa id, inak "cooked"). Rozcestník (index.html) generuje build_hub().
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


GROUPS = {  # sekcie rozcestníka v tomto poradí
    "meat": {"sk": "Mäso, ryby a údeniny", "cs": "Maso, ryby a uzeniny", "en": "Meat, fish and sausages", "de": "Fleisch, Fisch und Wurst"},
    "dairy": {"sk": "Vajcia a mliečne výrobky", "cs": "Vejce a mléčné výrobky", "en": "Eggs and dairy", "de": "Eier und Milchprodukte"},
    "cooked": {"sk": "Uvarené jedlá a prílohy", "cs": "Uvařená jídla a přílohy", "en": "Cooked food and sides", "de": "Gekochtes und Beilagen"},
    "veg": {"sk": "Zelenina a huby", "cs": "Zelenina a houby", "en": "Vegetables and mushrooms", "de": "Gemüse und Pilze"},
}
GROUP_OF = {"vajcia": "dairy", "maslo": "dairy", "kuracie-maso": "meat", "maso": "meat", "ryba-kapor": "meat",
            "parky-klobasy": "meat", "varena-ryza": "cooked", "polievka-gulas": "cooked", "cestoviny": "cooked", "huby": "veg"}
HUB = {
    "sk": dict(h1="Ako dlho vydržia potraviny", title="Ako dlho vydržia potraviny v chladničke a mrazničke",
               desc="Ako dlho vydrží mäso, ryba, vajcia, maslo či uvarená ryža v chladničke a v mrazničke. Prehľad podľa odporúčaní úradov EÚ.",
               eyebrow="Trvanlivosť potravín",
               lead="Koľko dní vydrží mäso alebo uvarená ryža v chladničke a koľko mesiacov v mrazničke? Pri každej potravine nájdete "
                    "tabuľku časov, ako ju skladovať a ako spoznať, že sa pokazila. Vychádzame z odporúčaní európskych úradov pre bezpečnosť potravín.",
               tool="Hľadáte rýchlu odpoveď pre inú potravinu? V nástroji <a href=\"../nastroje/{tool}\">Ako dlho vydrží potravina</a> "
                    "vyhľadáte desiatky potravín naraz.", read="Čítať"),
    "cs": dict(h1="Jak dlouho vydrží potraviny", title="Jak dlouho vydrží potraviny v lednici a mrazáku",
               desc="Jak dlouho vydrží maso, ryba, vejce, máslo nebo vařená rýže v lednici a v mrazáku. Přehled podle doporučení úřadů EU.",
               eyebrow="Trvanlivost potravin",
               lead="Kolik dní vydrží maso nebo vařená rýže v lednici a kolik měsíců v mrazáku? U každé potraviny najdete "
                    "tabulku časů, jak ji skladovat a jak poznat, že se zkazila. Vycházíme z doporučení evropských úřadů pro bezpečnost potravin.",
               tool="Hledáte rychlou odpověď pro jinou potravinu? V nástroji <a href=\"../nastroje/{tool}\">Jak dlouho vydrží potravina</a> "
                    "vyhledáte desítky potravin najednou.", read="Číst"),
    "en": dict(h1="How long food lasts", title="How long food lasts in the fridge and freezer",
               desc="How long meat, fish, eggs, butter and cooked rice last in the fridge and freezer. A guide based on EU food safety advice.",
               eyebrow="Food shelf life",
               lead="How many days do meat or cooked rice keep in the fridge, and how many months in the freezer? For each food you will find "
                    "a table of times, how to store it and how to tell it has gone off. We follow the advice of European food safety authorities.",
               tool="Need a quick answer for another food? The <a href=\"../nastroje/{tool}\">How long does food last</a> tool "
                    "lets you search dozens of foods at once.", read="Read"),
    "de": dict(h1="Wie lange Lebensmittel halten", title="Wie lange Lebensmittel im Kühlschrank und Gefrierschrank halten",
               desc="Wie lange Fleisch, Fisch, Eier, Butter und gekochter Reis im Kühlschrank und Gefrierschrank halten. Übersicht nach Empfehlungen von EU-Behörden.",
               eyebrow="Haltbarkeit von Lebensmitteln",
               lead="Wie viele Tage halten Fleisch oder gekochter Reis im Kühlschrank und wie viele Monate im Gefrierschrank? Zu jedem Lebensmittel "
                    "finden Sie eine Tabelle mit Zeiten, Tipps zur Lagerung und woran Sie erkennen, dass es verdorben ist. Grundlage sind Empfehlungen "
                    "europäischer Behörden für Lebensmittelsicherheit.",
               tool="Sie suchen eine schnelle Antwort für ein anderes Lebensmittel? Im Tool <a href=\"../nastroje/{tool}\">Wie lange halten Lebensmittel</a> "
                    "finden Sie Dutzende Lebensmittel auf einen Blick.", read="Lesen"),
}
# Výzva na stiahnutie prispôsobená trvanlivosti (stránky potravín a rozcestník)
CTA = {
    "sk": ("Shoppie vám pripomenie, čo treba zjesť", "Kúpené potraviny sa v Shoppie objavia v Spotrebe s odhadovaným dátumom spotreby "
           "a ráno vám aplikácia pripomenie, čo treba zjesť. Zadarmo, bez reklám a bez registrácie."),
    "cs": ("Shoppie vám připomene, co je potřeba sníst", "Koupené potraviny se v Shoppie objeví ve Spotřebě s odhadovaným datem spotřeby "
           "a ráno vám aplikace připomene, co je potřeba sníst. Zdarma, bez reklam a bez registrace."),
    "en": ("Shoppie reminds you what to eat first", "Food you buy appears in Shoppie’s Pantry with an estimated use-by date, "
           "and each morning the app reminds you what to eat first. Free, no ads, no sign-up."),
    "de": ("Shoppie erinnert Sie, was zuerst gegessen werden sollte", "Gekaufte Lebensmittel erscheinen in Shoppie im Vorrat mit einem "
           "geschätzten Ablaufdatum, und morgens erinnert Sie die App daran, was Sie zuerst essen sollten. Kostenlos, ohne Werbung und ohne Anmeldung."),
}


# Súvisiace články z blogu (2. 1. 2027): id z _blog/posts, ukážu sa len zverejnené v danom jazyku.
READ = {
    "vajcia": ["ako-dlho-vydrzia-vajcia", "datum-minimalnej-trvanlivosti", "da-sa-to-zamrazit", "ako-dlho-vydrzi-otvorena-majoneza"],
    "varena-ryza": ["ako-dlho-vydrzi-jedlo-v-chladnicke", "varenie-pre-jedneho", "da-sa-to-zamrazit", "jedalnicek-na-tyzden"],
    "kuracie-maso": ["ako-rozmrazit-maso", "ako-dlho-vydrzi-vyprazany-rezen", "zvysky-z-kacice-husi-krkovicky", "zlavnene-potraviny-pred-koncom-datumu"],
    "polievka-gulas": ["ako-dlho-vydrzi-jedlo-v-chladnicke", "zavaranie-otocenim-pohara", "ako-dlho-vydrzi-udene-maso", "sosovica-na-novy-rok"],
    "maso": ["ako-rozmrazit-maso", "ako-dlho-vydrzi-udene-maso", "ako-dlho-vydrzi-vyprazany-rezen", "kolko-masa-na-osobu"],
    "ryba-kapor": ["ako-rozmrazit-maso", "da-sa-to-zamrazit", "konzervy-po-datume-minimalnej-trvanlivosti", "ako-dlho-vydrzi-jedlo-v-chladnicke"],
    "huby": ["da-sa-to-zamrazit", "ako-skladovat-zemiaky", "ako-skladovat-cesnak-a-cibulu", "zlavnene-potraviny-pred-koncom-datumu"],
    "cestoviny": ["ako-dlho-vydrzi-jedlo-v-chladnicke", "varenie-pre-jedneho", "da-sa-to-zamrazit", "jedalnicek-na-tyzden"],
    "maslo": ["ako-dlho-vydrzi-otvorene-mlieko", "ako-dlho-vydrzi-otvoreny-jogurt", "ako-skladovat-syr", "ako-dlho-vydrzi-otvorena-majoneza"],
    "parky-klobasy": ["ako-dlho-vydrzi-sunka", "ako-dlho-vydrzi-udene-maso", "da-sa-to-zamrazit", "datum-minimalnej-trvanlivosti"],
}
# Rozcestník: otvorené a skladované potraviny, ktoré majú vlastný článok
READ_HUB = ["ako-dlho-vydrzi-otvoreny-jogurt", "ako-dlho-vydrzi-otvorene-mlieko", "ako-dlho-vydrzi-sunka", "ako-dlho-vydrzi-udene-maso",
            "ako-dlho-vydrzi-vyprazany-rezen", "ako-dlho-vydrzi-otvorena-majoneza", "ako-dlho-vydrzi-otvorene-vino", "ako-dlho-vydrzi-bryndza",
            "ako-dlho-vydrzi-med", "ako-skladovat-syr", "ako-skladovat-jablka", "ako-skladovat-chlieb", "da-sa-to-zamrazit"]
READ_H = {"sk": "Prečítajte si aj", "cs": "Přečtěte si také", "en": "Read next", "de": "Lesen Sie auch"}


def articles(ids, lang):
    by_id = {p["id"]: p for p in b.PUB if lang in p["langs"]}
    lis = "".join(f'<li><a href="../blog/{by_id[i]["langs"][lang]["slug"]}.html">{e(by_id[i]["langs"][lang]["title"])}</a></li>'
                  for i in ids if i in by_id)
    return f'\n    <section class="tool-others food-read"><h2>{READ_H[lang]}</h2><ul>{lis}</ul></section>' if lis else ""


def group(p):
    g = p.get("group") or GROUP_OF.get(p["id"], "cooked")
    return g if g in GROUPS else "cooked"


def hub_url(lang):
    return f"{b.SITE}/{lang}/trvanlivost/"


def cta(lang, campaign):
    h, txt = CTA[lang]
    return f"""<aside class="post-cta">
        {b.cta_logo(lang)}
        <div><h2>{h}</h2><p>{txt}</p></div>
        {b.badge(lang, '../../', campaign)}
      </aside>"""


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
    body = b.wrap_tables(body, lang)
    body = b.insert_promo(body, b.app_promo(lang, '../../', ('trv-' + p['id'] + '-' + lang)[:40], 'food', p['langs'][lang]['name']))
    tool_url = f"{b.SITE}/{lang}/nastroje/{TOOL[lang]}"
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": L["title"], "description": L["description"],
         "inLanguage": lang, "url": canonical, "datePublished": p.get("updated"), "dateModified": p.get("updated"),
         "author": b.author_ld(lang), "publisher": {"@id": b.ORG_ID}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": b.T[lang]["home"], "item": f"{b.SITE}/{lang}/"},
            {"@type": "ListItem", "position": 2, "name": HUB[lang]["h1"], "item": hub_url(lang)},
            {"@type": "ListItem", "position": 3, "name": L["name"], "item": canonical}]},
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
    # Audit 12. 12. 2026: viditeľný autor aj na stránkach trvanlivosti (ako pri článkoch)
    meta = (f'<p class="meta">{b.author_html(lang, "../")} · {t["updated"]} <time datetime="{upd}">{b.fmt_date(upd, lang)}</time></p>'
            if upd else f'<p class="meta">{b.author_html(lang, "../")}</p>')
    return b.head(lang, f'{L["title"]} – Shoppie', L["description"], canonical, alternates, "article",
                  "".join(b.jsonld(x) for x in ld)) + b.header(lang, "shelf", alt_rel, "../") + f"""
<main id="main" class="page post">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../">{b.T[lang]['home']}</a> › <a href="./">{HUB[lang]['h1']}</a></nav>
    <article>
      <h1>{e(L['title'])}</h1>
      {meta}
      <aside class="post-summary" aria-label="{t['summary']}"><h2>{t['summary']}</h2><p>{L['summary']}</p></aside>{b.share_button(lang)}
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
      {cta(lang, 'trvanlivost-' + p['id'] + '-' + lang)}
    </article>{articles(READ.get(p["id"], []), lang)}
    <section class="tool-others"><h2>{t['more']}</h2><ul>{others}</ul>
      <p><a href="./">→ {HUB[lang]['h1']}</a><br><a href="../nastroje/{TOOL[lang]}">→ {t['all']}</a></p></section>
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_hub(items, lang):
    h = HUB[lang]
    canonical = hub_url(lang)
    alternates = {l: hub_url(l) for l in b.LANGS}
    alt_rel = {l: f"../../{l}/trvanlivost/" for l in b.LANGS}
    sections = ""
    for g, names in GROUPS.items():
        gi = [p for p in items if group(p) == g]
        if not gi:
            continue
        cards = "".join(f"""
        <li><a class="card howto-card" href="{p['langs'][lang]['slug']}.html"><h3>{e(p['langs'][lang]['name'])}</h3><p>{e(p['langs'][lang]['description'])}</p><span class="post-more" aria-hidden="true">{h['read']} →</span></a></li>"""
                        for p in gi)
        sections += f"""
    <section class="food-group" aria-labelledby="g-{g}">
      <h2 id="g-{g}">{names[lang]}</h2>
      <ul class="howto-list">{cards}
      </ul>
    </section>"""
    upd = max((p.get("updated") or "" for p in items), default="")
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": h["title"], "description": h["desc"],
           "inLanguage": lang, "url": canonical, **({"dateModified": upd} if upd else {}),
           "publisher": {"@id": b.ORG_ID},
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
               {"@type": "ListItem", "position": i, "url": url(p, lang), "name": p["langs"][lang]["title"]}
               for i, p in enumerate(sorted(items, key=lambda p: list(GROUPS).index(group(p))), 1)]}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": b.T[lang]["home"], "item": f"{b.SITE}/{lang}/"},
              {"@type": "ListItem", "position": 2, "name": h["h1"], "item": canonical}]}]
    return b.head(lang, f'{h["title"]} – Shoppie', h["desc"], canonical, alternates, "website",
                  "".join(b.jsonld(x) for x in ld)) + b.header(lang, "shelf", alt_rel, "../") + f"""
<main id="main" class="page howto-hub food-hub">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../">{b.T[lang]['home']}</a> › <span aria-current="page">{HUB[lang]['h1']}</span></nav>
    <p class="eyebrow">{h['eyebrow']}</p>
    <h1>{h['h1']}</h1>
    <p class="lead">{h['lead']}</p>
    <p class="food-hub-tool card">🔎 {h['tool'].format(tool=TOOL[lang])}</p>{b.app_promo(lang, '../../', 'trvanlivost-hub-promo-' + lang, 'shelf')}{sections}
    <p class="meta">{S[lang]['note']}</p>{b.food_note(lang, "../", upd or None)}
    {cta(lang, 'trvanlivost-rozcestnik-' + lang)}{articles(READ_HUB, lang)}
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
        keep = {"index.html"}
        (d / "index.html").write_text(build_hub(items, lang), encoding="utf-8")
        for p in items:
            name = p["langs"][lang]["slug"] + ".html"
            keep.add(name)
            (d / name).write_text(build_page(p, lang, items), encoding="utf-8")
        for f in d.glob("*.html"):
            if f.name not in keep:
                f.unlink()
    groups = [{l: hub_url(l) for l in b.LANGS}] + [{l: url(p, l) for l in b.LANGS} for p in items]
    lastmod = {url(p, l): p["updated"] for p in items for l in b.LANGS if p.get("updated")}
    upd = max((p.get("updated") or "" for p in items), default="")
    if upd:
        lastmod.update({hub_url(l): upd for l in b.LANGS})
    return groups, lastmod
