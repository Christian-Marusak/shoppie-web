"""Bezplatné nástroje – generuje {sk,cs,en,de}/nastroje/ zo súborov _nastroje/*.json.

Volá ho _blog/build.py. Nástroj beží celý v prehliadači (assets/tools/<script>.js), nič neposiela na server.
Formát:
{
  "id": "plytvanie-jedlom", "order": 1, "script": "food-waste", "updated": "RRRR-MM-DD",
  "langs": { "sk": { "slug", "name" (na kartu), "title", "description", "h1", "lead",
                     "how" (HTML – ako nástroj počíta, zdroje), "faq": [{"q", "a"}],
                     "cta_h", "cta_p" (voliteľné – výzva na stiahnutie prispôsobená nástroju; inak všeobecná) }, "cs": {...}, "en": {...} }
}
"""
import json
from pathlib import Path

import build as b

SRC = b.ROOT / "_nastroje"
e = b.e

N = {
    "sk": dict(h1="Bezplatné nástroje", title="Bezplatné nástroje na nákupy a potraviny – Shoppie",
               desc="Bezplatné nástroje do prehliadača: koľko jedla vyhadzujete, ako dlho vydržia potraviny "
                    "a nákupný zoznam z receptov. Bez registrácie, nič neukladáme.",
               lead="Praktickí pomocníci na nákupy a potraviny. Fungujú priamo v prehliadači, bez registrácie, "
                    "a to, čo zadáte, neukladáme.",
               eyebrow="Zadarmo, bez registrácie", open="Otvoriť nástroj", all="Všetky nástroje",
               faq="Časté otázky", how="Ako to funguje", detail="Podrobne o jednotlivých potravinách", others="Ďalšie nástroje", updated="Aktualizované",
               noscript="Tento nástroj potrebuje zapnutý JavaScript.",
               private="Všetko sa počíta vo vašom prehliadači a to, čo zadáte, neukladáme. Ak ste v lište povolili meranie, zaznamenáme len to, ako sa nástroj používa (napríklad počet ľudí v domácnosti), nie vaše texty ani recepty.",
               cta_h="Nákupy v poriadku aj v iPhone", cta_p="Shoppie je nákupný zoznam, ktorý sa učí z vašich nákupov "
               "a stráži dátumy spotreby. Zadarmo, bez reklám a bez registrácie."),
    "cs": dict(h1="Nástroje zdarma", title="Nástroje zdarma na nákupy a potraviny – Shoppie",
               desc="Nástroje zdarma v prohlížeči: kolik jídla vyhazujete, jak dlouho vydrží potraviny "
                    "a nákupní seznam z receptů. Bez registrace, nic neukládáme.",
               lead="Praktičtí pomocníci na nákupy a potraviny. Fungují přímo v prohlížeči, bez registrace, "
                    "a to, co zadáte, neukládáme.",
               eyebrow="Zdarma, bez registrace", open="Otevřít nástroj", all="Všechny nástroje",
               faq="Časté otázky", how="Jak to funguje", detail="Podrobně o jednotlivých potravinách", others="Další nástroje", updated="Aktualizováno",
               noscript="Tento nástroj potřebuje zapnutý JavaScript.",
               private="Vše se počítá ve vašem prohlížeči a to, co zadáte, neukládáme. Pokud jste v liště povolili měření, zaznamenáme jen to, jak se nástroj používá (například počet lidí v domácnosti), ne vaše texty ani recepty.",
               cta_h="Nákupy v pořádku i v iPhonu", cta_p="Shoppie je nákupní seznam, který se učí z vašich nákupů "
               "a hlídá data spotřeby. Zdarma, bez reklam a bez registrace."),
    "en": dict(h1="Free tools", title="Free grocery and food tools – Shoppie",
               desc="Free in-browser tools: how much food you throw away, how long food lasts "
                    "and a shopping list from recipes. No sign-up, nothing stored.",
               lead="Practical helpers for shopping and food. They run right in your browser, with no sign-up, "
                    "and we never store what you enter.",
               eyebrow="Free, no sign-up", open="Open tool", all="All tools",
               faq="Frequently asked questions", how="How it works", detail="More detail on each food", others="More tools", updated="Updated",
               noscript="This tool needs JavaScript turned on.",
               private="Everything is calculated in your browser and we never store what you enter. If you allowed measuring in the banner, we only record how the tool is used (for example the number of people in a household), never your text or recipes.",
               cta_h="Keep your shopping in order on iPhone", cta_p="Shoppie is a shopping list that learns from your "
               "shopping and keeps an eye on best-before dates. Free, no ads, no sign-up."),
    "de": dict(h1="Kostenlose Tools", title="Kostenlose Tools für Einkauf und Lebensmittel – Shoppie",
               desc="Kostenlose Tools im Browser: wie viel Essen Sie wegwerfen, wie lange Lebensmittel halten "
                    "und eine Einkaufsliste aus Rezepten. Ohne Anmeldung, ohne Speicherung.",
               lead="Praktische Helfer für Einkauf und Lebensmittel. Sie laufen direkt im Browser, ohne Anmeldung, "
                    "und was Sie eingeben, speichern wir nicht.",
               eyebrow="Kostenlos, ohne Anmeldung", open="Tool öffnen", all="Alle Tools",
               faq="Häufige Fragen", how="So funktioniert es", detail="Mehr zu einzelnen Lebensmitteln", others="Weitere Tools", updated="Aktualisiert am",
               noscript="Dieses Tool benötigt JavaScript.",
               private="Alles wird in Ihrem Browser berechnet, und was Sie eingeben, speichern wir nicht. Wenn Sie im Banner die Messung erlaubt haben, erfassen wir nur, wie das Tool genutzt wird (zum Beispiel die Personenzahl im Haushalt), nie Ihre Texte oder Rezepte.",
               cta_h="Einkäufe im Griff – auch auf dem iPhone", cta_p="Shoppie ist eine Einkaufsliste, die aus Ihren Einkäufen "
               "lernt und Haltbarkeitsdaten im Blick behält. Kostenlos, ohne Werbung und ohne Anmeldung."),
}


def load():
    tools = []
    for f in sorted(SRC.glob("*.json")):
        t = json.loads(f.read_text(encoding="utf-8"))
        if t.get("draft"):
            continue
        tools.append(t)
    return sorted(tools, key=lambda t: t.get("order", 99))


def url(t, lang):
    return f"{b.SITE}/{lang}/nastroje/{t['langs'][lang]['slug']}.html"


def faq_html(faq, lang):
    if not faq:
        return ""
    items = "".join(f'\n        <details><summary>{e(q["q"])}</summary><div class="answer"><p>{q["a"]}</p></div></details>'
                    for q in faq)
    return (f'\n    <section class="post-faq" aria-labelledby="faq-h">\n      <h2 id="faq-h">{N[lang]["faq"]}</h2>'
            f'\n      <div class="card faq">{items}\n      </div>\n    </section>')


def build_page(t, lang, tools):
    n, L = N[lang], t["langs"][lang]
    canonical = url(t, lang)
    alternates = {l: url(t, l) for l in b.LANGS}
    alt_rel = {l: f"../../{l}/nastroje/{t['langs'][l]['slug']}.html" for l in b.LANGS}
    ld = [
        {"@context": "https://schema.org", "@type": "WebApplication", "name": L["h1"], "url": canonical,
         "description": L["description"], "inLanguage": lang, "applicationCategory": "UtilitiesApplication",
         "operatingSystem": "Any", "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
         "publisher": {"@id": f"{b.SITE}/#organization"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": b.T[lang]["home"], "item": f"{b.SITE}/{lang}/"},
            {"@type": "ListItem", "position": 2, "name": n["h1"], "item": f"{b.SITE}/{lang}/nastroje/"},
            {"@type": "ListItem", "position": 3, "name": L["h1"], "item": canonical}]},
    ]
    if L.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": b.re.sub(r"<[^>]+>", "", q["a"])}}
            for q in L["faq"]]})
    foods_html = ""
    if t.get("children") == "foods":
        import foods
        items = foods.load()
        if items:
            lis = "".join(f'<li><a href="../trvanlivost/{f["langs"][lang]["slug"]}.html">{e(f["langs"][lang]["name"])}</a></li>' for f in items)
            foods_html = (f'\n    <section class="tool-others"><h2>{n["detail"]}</h2><ul>{lis}</ul>'
                          f'\n      <p><a href="../trvanlivost/">→ {foods.HUB[lang]["h1"]}</a></p></section>')
    others = [o for o in tools if o["id"] != t["id"]]
    other_html = ""
    if others:
        lis = "".join(f'<li><a href="{o["langs"][lang]["slug"]}.html">{e(o["langs"][lang]["name"])}</a></li>' for o in others)
        other_html = f'\n    <section class="tool-others"><h2>{n["others"]}</h2><ul>{lis}</ul></section>'
    upd = t.get("updated")
    meta = f'\n    <p class="meta">{n["updated"]} <time datetime="{upd}">{b.fmt_date(upd, lang)}</time></p>' if upd else ""
    extra = "".join(b.jsonld(x) for x in ld) + f'  <script src="../../assets/tools/{t["script"]}.js" defer></script>\n'
    return b.head(lang, f'{L["title"]} – Shoppie', L["description"], canonical, alternates, "website", extra) + \
        b.header(lang, "tools", alt_rel, "../") + f"""
<main id="main" class="page tool-page">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../">{b.T[lang]['home']}</a> › <a href="./">{n['h1']}</a></nav>
    <h1>{e(L['h1'])}</h1>
    <p class="lead">{L['lead']}</p>{meta}
    <div class="card tool tool-{t['script']}" id="tool" data-lang="{lang}" data-up="../../">
      <noscript><p>{n['noscript']}</p></noscript>
    </div>
    <p class="tool-private">🔒 {n['private']}</p>{b.app_promo(lang, '../../', ('nastroj-top-' + t['id'] + '-' + lang)[:40], 'shelf') if t.get("children") == "foods" else ""}
    <section class="post-body tool-how" aria-labelledby="how-h">
      <h2 id="how-h">{n['how']}</h2>
{b.wrap_tables(L['how'], lang)}
    </section>{foods_html}{faq_html(L.get('faq'), lang)}{b.food_note(lang, "../", upd) if t.get("children") == "foods" else ""}
    <aside class="post-cta">
      {b.cta_logo(lang)}
      <div><h2>{L.get('cta_h') or n['cta_h']}</h2><p>{L.get('cta_p') or n['cta_p']}</p></div>
      {b.badge(lang, '../../', 'nastroj-' + t['id'] + '-' + lang)}
    </aside>{other_html}
    <p class="post-back"><a href="./">← {n['all']}</a></p>
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_hub(tools, lang):
    n = N[lang]
    canonical = f"{b.SITE}/{lang}/nastroje/"
    alternates = {l: f"{b.SITE}/{l}/nastroje/" for l in b.LANGS}
    alt_rel = {l: f"../../{l}/nastroje/" for l in b.LANGS}
    cards = "".join(f"""
      <li><a class="card howto-card" href="{t['langs'][lang]['slug']}.html"><h2>{e(t['langs'][lang]['name'])}</h2><p>{e(t['langs'][lang]['description'])}</p><span class="post-more" aria-hidden="true">{n['open']} →</span></a></li>"""
                    for t in tools)
    kd = b.ROOT / "_kosik" / "data.json"
    if kd.exists():
        kt = {"sk": ("Index košíka Shoppie", "Koľko stojí týždenný nákup 25 základných potravín na Slovensku a v Česku. Mesačne z oficiálnych cien.", "Pozrieť index"),
              "cs": ("Index košíku Shoppie", "Kolik stojí týdenní nákup 25 základních potravin v Česku a na Slovensku. Měsíčně z oficiálních cen.", "Zobrazit index"),
              "en": ("Shoppie Basket Index", "What a weekly shop of 25 basic foods costs in Slovakia and Czechia. Monthly, from official prices.", "View the index"),
              "de": ("Shoppie Warenkorb-Index", "Was ein Wocheneinkauf mit 25 Grundnahrungsmitteln in der Slowakei und in Tschechien kostet. Monatlich aus amtlichen Preisen.", "Index ansehen")}[lang]
        cards += f"""
      <li><a class="card howto-card" href="../index-kosika/"><h2>{kt[0]}</h2><p>{kt[1]}</p><span class="post-more" aria-hidden="true">{kt[2]} →</span></a></li>"""
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": n["title"], "description": n["desc"],
           "inLanguage": lang, "url": canonical,
           "mainEntity": {"@type": "ItemList", "itemListElement": [
               {"@type": "ListItem", "position": i, "url": url(t, lang), "name": t["langs"][lang]["name"]}
               for i, t in enumerate(tools, 1)]}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": b.T[lang]["home"], "item": f"{b.SITE}/{lang}/"},
              {"@type": "ListItem", "position": 2, "name": n["h1"], "item": canonical}]}]
    return b.head(lang, n["title"], n["desc"], canonical, alternates, "website", "".join(b.jsonld(x) for x in ld)) + \
        b.header(lang, "tools", alt_rel, "../") + f"""
<main id="main" class="page howto-hub">
  <div class="wrap">
    <p class="eyebrow">{n['eyebrow']}</p>
    <h1>{n['h1']}</h1>
    <p class="lead">{n['lead']}</p>
    <ul class="howto-list">{cards}
    </ul>{b.app_promo(lang, '../../', 'nastroje-hub-promo-' + lang, 'general')}
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_all():
    tools = load()
    if not tools:
        return [], {}
    for lang in b.LANGS:
        d = b.ROOT / lang / "nastroje"
        d.mkdir(parents=True, exist_ok=True)
        keep = {"index.html"}
        for t in tools:
            name = t["langs"][lang]["slug"] + ".html"
            keep.add(name)
            (d / name).write_text(build_page(t, lang, tools), encoding="utf-8")
        for f in d.glob("*.html"):
            if f.name not in keep:
                f.unlink()
        (d / "index.html").write_text(build_hub(tools, lang), encoding="utf-8")
    groups = [{l: f"{b.SITE}/{l}/nastroje/" for l in b.LANGS}]
    groups += [{l: url(t, l) for l in b.LANGS} for t in tools]
    return groups, {url(t, l): t["updated"] for t in tools for l in b.LANGS if t.get("updated")}
