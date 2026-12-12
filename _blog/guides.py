"""Návody Shoppie – generuje {sk,cs,en,de}/navody/ zo súborov _navody/*.json.

Volá ho _blog/build.py (python3 _blog/build.py). Formát návodu:
{
  "id": "zdielat-zoznam", "order": 7, "group": "family", "updated": "RRRR-MM-DD",
  "related": ["odobrat-clena"],                  # „Súvisiace návody“ (zoznam odkazov)
  "recommended": ["spotreba", "funkcie:zaruky"],  # voliteľné: blok „Odporúčame“ na konci (karty s popisom), iné ako related.
                                                 #   id návodu, alebo id funkcie z _funkcie/; „funkcie:<id>“ = vždy funkcia
                                                 #   (napr. „spotreba“ je návod aj funkcia – bez predpony vyhrá návod)
  "feature": "rezim-v-obchode",                  # voliteľné: id funkcie z _funkcie/ → odkaz „Viac o funkcii …“
  "new": "1.2",                                  # voliteľné: štítok „Nové v 1.2“ (návod aj jednotlivý krok)
  "langs": { "sk": { "slug", "old_slugs": [...] (voliteľné – staré adresy, presmerujú sa), "title", "description", "keywords": [...], "summary",
                     "steps": [{"title", "text" (HTML), "img": "07-1" (voliteľné), "new": "1.2" (voliteľné)}],
                     "video": {"url": "https://…", "title": "…"} (voliteľné – len zverejnené video, žiadne vložené skripty),
                     "faq": [{"q", "a"}] }, "cs": {...}, "en": {...}, "de": {...} }
}
Screenshot kroku: assets/navody/<img>-<jazyk>.webp (ak chýba, krok sa zobrazí bez obrázka).
Kontrola všetkých návodov: python3 _blog/check_guides.py
"""
import json
import re
import sys
from pathlib import Path

import build as b

SRC = b.ROOT / "_navody"
FEAT_SRC = b.ROOT / "_funkcie"
IMG = b.ROOT / "assets" / "navody"
e = b.e

G = {
    "sk": dict(nav="Návody", title="Návody na nákupný zoznam Shoppie pre iPhone", h1="Návody", eyebrow="Krok za krokom",
               desc="Krátke návody krok za krokom: ako používať nákupný zoznam Shoppie na iPhone – režim v obchode, vernostné karty, zdieľanie s rodinou, sken bločku a ďalšie.",
               lead="Krátke návody krok za krokom, ako z aplikácie Shoppie vyťažiť čo najviac.",
               step="Krok", steps="krokov", steps_few="kroky", updated="Aktualizované", summary="Stručne",
               faq="Časté otázky", related="Súvisiace návody", back="Všetky návody",
               shot="Snímka obrazovky", more="Ďalšie otázky nájdete na stránke", support="Podpora",
               rec="Odporúčame", kind_guide="Návod", kind_feature="Funkcia", feature_more="Viac o funkcii {name}",
               video="Pozrite si video", video_note="otvorí sa na stránke, kde je video zverejnené",
               groups={"list": "Nákupný zoznam", "shop": "V obchode", "family": "Rodina a domácnosť", "receipts": "Bločky",
                       "money": "Ceny a výdavky", "pantry": "Spotreba a pripomienky", "warranties": "Záruky", "other": "Ostatné"}),
    "cs": dict(nav="Návody", title="Návody k nákupnímu seznamu Shoppie pro iPhone", h1="Návody", eyebrow="Krok za krokem",
               desc="Krátké návody krok za krokem: jak používat nákupní seznam Shoppie na iPhonu – režim v obchodě, věrnostní karty, sdílení s rodinou, sken účtenky a další.",
               lead="Krátké návody krok za krokem, jak z aplikace Shoppie vytěžit co nejvíc.",
               step="Krok", steps="kroků", steps_few="kroky", updated="Aktualizováno", summary="Stručně",
               faq="Časté otázky", related="Související návody", back="Všechny návody",
               shot="Snímek obrazovky", more="Další otázky najdete na stránce", support="Podpora",
               rec="Doporučujeme", kind_guide="Návod", kind_feature="Funkce", feature_more="Více o funkci {name}",
               video="Podívejte se na video", video_note="otevře se na stránce, kde je video zveřejněné",
               groups={"list": "Nákupní seznam", "shop": "V obchodě", "family": "Rodina a domácnost", "receipts": "Účtenky",
                       "money": "Ceny a výdaje", "pantry": "Spotřeba a připomínky", "warranties": "Záruky", "other": "Ostatní"}),
    "en": dict(nav="Guides", title="Shoppie shopping list guides for iPhone", h1="Guides", eyebrow="Step by step",
               desc="Short step-by-step guides to the Shoppie shopping list on iPhone – store mode, loyalty cards, family sharing, receipt scanning, Pantry and more.",
               lead="Short step-by-step guides to get the most out of Shoppie.",
               step="Step", steps="steps", steps_few="steps", updated="Updated", summary="In short",
               faq="Frequently asked questions", related="Related guides", back="All guides",
               shot="Screenshot", more="More questions are answered on the", support="Support page",
               rec="Recommended", kind_guide="Guide", kind_feature="Feature", feature_more="More about {name}",
               video="Watch the video", video_note="opens on the page where the video is published",
               groups={"list": "Shopping list", "shop": "In the shop", "family": "Family and household", "receipts": "Receipts",
                       "money": "Prices and spending", "pantry": "Pantry and reminders", "warranties": "Warranties", "other": "Other"}),
    "de": dict(nav="Anleitungen", title="Anleitungen zur Einkaufsliste Shoppie fürs iPhone", h1="Anleitungen", eyebrow="Schritt für Schritt",
               desc="Anleitungen Schritt für Schritt zur Einkaufsliste Shoppie auf dem iPhone – Einkaufsmodus, Kundenkarten, Teilen mit der Familie, Kassenbon-Scan und mehr.",
               lead="Kurze Anleitungen Schritt für Schritt, damit Sie das Beste aus Shoppie herausholen.",
               step="Schritt", steps="Schritte", steps_few="Schritte", updated="Aktualisiert am", summary="Kurz gesagt",
               faq="Häufige Fragen", related="Ähnliche Anleitungen", back="Alle Anleitungen",
               shot="Bildschirmfoto", more="Weitere Fragen beantworten wir auf der Seite", support="Hilfe",
               rec="Empfehlungen", kind_guide="Anleitung", kind_feature="Funktion", feature_more="Mehr zur Funktion {name}",
               video="Video ansehen", video_note="öffnet sich auf der Seite, auf der das Video veröffentlicht ist",
               groups={"list": "Einkaufsliste", "shop": "Im Geschäft", "family": "Familie und Haushalt", "receipts": "Kassenbons",
                       "money": "Preise und Ausgaben", "pantry": "Vorrat und Erinnerungen", "warranties": "Garantien", "other": "Sonstiges"}),
}
NEW = {"sk": "Nové v {v}", "cs": "Nové ve verzi {v}", "en": "New in {v}", "de": "Neu in {v}"}


def new_badge(item, lang):
    """Štítok „Nové v 1.2“ pri návode alebo kroku s poľom "new": "1.2" (pokyn používateľa 10. 12. 2026)."""
    v = item.get("new")
    return f' <span class="badge-new">{NEW[lang].format(v=v)}</span>' if v else ""


GROUP_ORDER = ("list", "shop", "family", "receipts", "money", "pantry", "warranties", "other")
ALLOWED = {"p", "ul", "ol", "li", "strong", "em", "a", "br", "kbd"}


def load():
    guides = []
    for f in sorted(SRC.glob("*.json")):
        g = json.loads(f.read_text(encoding="utf-8"))
        for l in b.LANGS:
            L = g["langs"].get(l)
            if not L:
                sys.exit(f"{f.name}: chýba jazyk {l}")
            for k in ("slug", "title", "description", "summary", "steps"):
                if not L.get(k):
                    sys.exit(f"{f.name}/{l}: chýba {k}")
        guides.append(g)
    guides.sort(key=lambda g: g["order"])
    return guides


_FEATS = None


def features():
    """Funkcie z _funkcie/*.json podľa id (pre odkazy „Viac o funkcii“ a blok „Odporúčame“)."""
    global _FEATS
    if _FEATS is None:
        _FEATS = {}
        for f in sorted(FEAT_SRC.glob("*.json")):
            p = json.loads(f.read_text(encoding="utf-8"))
            _FEATS[p["id"]] = p
    return _FEATS


def resolve_rec(ref, by_id):
    """Položka z "recommended" → ("guide"|"feature", objekt) alebo None.
    Bez predpony má prednosť návod (napr. „spotreba“), „funkcie:<id>“ je vždy funkcia."""
    if ref.startswith("funkcie:"):
        p = features().get(ref.split(":", 1)[1])
        return ("feature", p) if p else None
    if ref in by_id:
        return "guide", by_id[ref]
    p = features().get(ref)
    return ("feature", p) if p else None


def url(g, lang):
    return f"{b.SITE}/{lang}/navody/{g['langs'][lang]['slug']}.html"


def shot(img, lang):
    if not img:
        return None
    f = IMG / f"{img}-{lang}.webp"
    if not f.is_file() and lang in b.SHOT_LANG:
        f = IMG / f"{img}-{b.SHOT_LANG[lang]}.webp"
    if not f.is_file():
        return None
    from PIL import Image
    w, h = Image.open(f).size
    return f"assets/navody/{f.name}", w, h


def n_steps(n, lang):
    t = G[lang]
    if lang in ("en", "de"):
        return f"{n} {t['steps'] if n != 1 else t['step']}"
    return f"{n} {t['steps_few'] if 2 <= n <= 4 else t['steps']}"


def note_html(lang):
    """Upozornenie, že aplikácia zatiaľ nie je v jazyku stránky (DE do vydania 1.2)."""
    n = G[lang].get("app_note")
    return f'\n      <p class="app-lang-note" role="note">{n}</p>' if n else ""


def build_guide(g, lang, by_id):
    t, L = G[lang], g["langs"][lang]
    canonical = url(g, lang)
    alternates = {l: url(g, l) for l in b.LANGS}
    alt_rel = {l: f"../../{l}/navody/{g['langs'][l]['slug']}.html" for l in b.LANGS}
    steps_html, ld_steps, first_img = [], [], None
    for i, s in enumerate(L["steps"], 1):
        im = shot(s.get("img"), lang)
        fig = ""
        if im:
            load = 'loading="lazy"' if first_img else 'loading="eager" fetchpriority="high"'  # prvá snímka je nad zlomom
            first_img = first_img or im
            fig = (f'\n          <figure class="howto-shot"><img src="../../{im[0]}" alt="{e(t["shot"])}: {e(s["title"])}" '
                   f'width="{im[1]}" height="{im[2]}" {load}></figure>')
        # na počítači text a snímka vedľa seba (2 stĺpce), na mobile pod sebou – CSS .howto-step.has-shot
        steps_html.append(f'''
        <li class="howto-step{' has-shot' if im else ''}" id="krok-{i}">
          <div class="howto-body">
            <h2><span class="howto-num">{t['step']} {i}</span> {e(s['title'])}{new_badge(s, lang)}</h2>
            <div class="howto-text">{s['text']}</div>
          </div>{fig}
        </li>''')
        st = {"@type": "HowToStep", "position": i, "name": s["title"],
              "text": re.sub(r"<[^>]+>", "", s["text"]).strip(), "url": f"{canonical}#krok-{i}"}
        if im:
            st["image"] = f"{b.SITE}/{im[0]}"
        ld_steps.append(st)
    faq = L.get("faq") or []
    ld = [{"@context": "https://schema.org", "@type": "HowTo", "name": L["title"], "description": L["description"],
           "inLanguage": lang, "step": ld_steps,
           "tool": {"@type": "HowToTool", "name": "iPhone + Shoppie"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": b.T[lang]["home"], "item": f"{b.SITE}/{lang}/"},
              {"@type": "ListItem", "position": 2, "name": t["h1"], "item": f"{b.SITE}/{lang}/navody/"},
              {"@type": "ListItem", "position": 3, "name": L["title"], "item": canonical}]}]
    if g.get("updated"):  # rovnaké pole ako viditeľný dátum „Aktualizované“
        ld[0]["datePublished"] = ld[0]["dateModified"] = g["updated"]
    if first_img:
        ld[0]["image"] = f"{b.SITE}/{first_img[0]}"
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q["q"],
             "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", q["a"])}} for q in faq]})
    extra = "".join(b.jsonld(x) for x in ld)
    faq_html = ""
    if faq:
        items = "".join(f'\n        <details><summary>{e(q["q"])}</summary><div class="answer"><p>{q["a"]}</p></div></details>' for q in faq)
        faq_html = f'\n      <section class="post-faq" aria-labelledby="faq-h">\n        <h2 id="faq-h">{t["faq"]}</h2>\n        <div class="card faq">{items}\n        </div>\n      </section>'
    rel = [by_id[r] for r in g.get("related", []) if r in by_id]
    rel_html = ""
    if rel:
        lis = "".join(f'<li><a href="{r["langs"][lang]["slug"]}.html">{e(r["langs"][lang]["title"])}</a></li>' for r in rel)
        rel_html = f'\n      <nav class="howto-related" aria-labelledby="rel-h"><h2 id="rel-h">{t["related"]}</h2><ul>{lis}</ul></nav>'
    rec_html = ""
    cards = []
    for ref in g.get("recommended", []):
        r = resolve_rec(ref, by_id)
        if not r:
            print(f"varovanie: {g['id']}: recommended „{ref}“ neexistuje", file=sys.stderr)
            continue
        kind, obj = r
        R = obj["langs"][lang]
        if kind == "guide":
            href, name, kl = f"{R['slug']}.html", R["title"], t["kind_guide"]
        else:
            href, name, kl = f"../funkcie/{R['slug']}.html", R.get("name") or R["title"], t["kind_feature"]
        cards.append(f'''
          <li><a class="card howto-card rec-card" href="{href}"><span class="rec-kind">{kl}</span><h3>{e(name)}</h3><p>{e(R['description'])}</p></a></li>''')
    # Audit 12. 12. 2026: jeden blok na konci – súvisiace návody pridáme ku kartám „Odporúčame“ (spolu max. 4)
    seen = {r["id"] for r in rel} & set(g.get("recommended", []))
    for r in rel:
        if len(cards) >= 3 or r["id"] in seen or any(f'href="{r["langs"][lang]["slug"]}.html"' in c for c in cards):
            continue
        R = r["langs"][lang]
        cards.append(f'''
          <li><a class="card howto-card rec-card" href="{R['slug']}.html"><span class="rec-kind">{t["kind_guide"]}</span><h3>{e(R['title'])}</h3><p>{e(R['description'])}</p></a></li>''')
    cards = cards[:3]
    if cards:
        rec_html = (f'\n      <section class="howto-rec" aria-labelledby="rec-h">\n        <h2 id="rec-h">{t["rec"]}</h2>'
                    f'\n        <ul class="howto-list">{"".join(cards)}\n        </ul>\n      </section>')
    feat_html = ""
    fp = features().get(g.get("feature") or "")
    if g.get("feature") and not fp:
        print(f"varovanie: {g['id']}: feature „{g['feature']}“ neexistuje", file=sys.stderr)
    if fp:
        F = fp["langs"][lang]
        feat_html = (f'\n      <p class="howto-feature"><a href="../funkcie/{F["slug"]}.html">'
                     f'{e(t["feature_more"].format(name=F.get("name") or F["title"]))} <span aria-hidden="true">→</span></a></p>')
    video_html = ""
    v = L.get("video")
    if v and v.get("url", "").startswith("https://"):
        video_html = (f'\n      <p class="howto-video"><a href="{e(v["url"])}" rel="noopener">'
                      f'<span class="howto-video-icon" aria-hidden="true"></span>'
                      f'<span><strong>{t["video"]}</strong><span class="howto-video-title">{e(v.get("title", ""))}</span>'
                      f'<span class="howto-video-note">{t["video_note"]}</span></span></a></p>')
    upd = g.get("updated")
    meta = f'{t["updated"]} <time datetime="{upd}">{b.fmt_date(upd, lang)}</time> · ' if upd else ""
    return b.head(lang, f'{L["title"]} – Shoppie', L["description"], canonical, alternates, "article", extra) + \
        b.header(lang, "guides", alt_rel, "../") + f"""
<main id="main" class="page post howto">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../">{b.T[lang]['home']}</a> › <a href="./">{t['h1']}</a> › {e(t['groups'][g['group']])}</nav>
    <article>
      <h1>{e(L['title'])}{new_badge(g, lang)}</h1>
      <p class="meta">{meta}{n_steps(len(L['steps']), lang)}</p>
      <aside class="post-summary" aria-label="{t['summary']}"><h2>{t['summary']}</h2><p>{L['summary']}</p></aside>{note_html(lang)}{video_html}{b.app_promo(lang, '../../', ('navod-top-' + g['id'] + '-' + lang)[:40], 'guide')}
      <ol class="howto-steps">{''.join(steps_html)}
      </ol>{feat_html}{faq_html}{rec_html or rel_html}
      <p class="howto-more">{t['more']} <a href="../support.html">{t['support']}</a>.</p>
      <aside class="post-cta">
        {b.cta_logo(lang)}
        <div><h2>{b.T[lang]['cta_h']}</h2><p>{b.T[lang]['cta_p']}</p></div>
        {b.badge(lang, '../../', 'navod-' + g['id'] + '-' + lang)}
      </aside>
    </article>
    <p class="post-back"><a href="./">← {t['back']}</a></p>
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_hub(guides, lang):
    t = G[lang]
    canonical = f"{b.SITE}/{lang}/navody/"
    alternates = {l: f"{b.SITE}/{l}/navody/" for l in b.LANGS}
    alt_rel = {l: f"../../{l}/navody/" for l in b.LANGS}
    sections = []
    for grp in GROUP_ORDER:
        gs = [g for g in guides if g["group"] == grp]
        if not gs:
            continue
        cards = "".join(f"""
          <li><a class="card howto-card" href="{g['langs'][lang]['slug']}.html"><h3>{e(g['langs'][lang]['title'])}{new_badge(g, lang)}</h3><p>{e(g['langs'][lang]['description'])}</p></a></li>""" for g in gs)
        sections.append(f"""
    <section class="howto-group" aria-labelledby="g-{grp}">
      <h2 id="g-{grp}">{t['groups'][grp]}</h2>
      <ul class="howto-list">{cards}
      </ul>
    </section>""")
    ld = b.jsonld({"@context": "https://schema.org", "@type": "ItemList", "name": t["title"],
                   "itemListElement": [{"@type": "ListItem", "position": i, "url": url(g, lang),
                                        "name": g["langs"][lang]["title"]} for i, g in enumerate(guides, 1)]})
    return b.head(lang, t["title"], t["desc"], canonical, alternates, "website", ld) + \
        b.header(lang, "guides", alt_rel, "../") + f"""
<main id="main" class="page howto-hub">
  <div class="wrap">
    <p class="eyebrow">{t['eyebrow']}</p>
    <h1>{t['h1']}</h1>
    <p class="lead">{t['lead']}</p>{note_html(lang)}{''.join(sections)}
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_all():
    guides = load()
    if not guides:
        return [], {}
    by_id = {g["id"]: g for g in guides}
    for lang in b.LANGS:
        d = b.ROOT / lang / "navody"
        d.mkdir(parents=True, exist_ok=True)
        keep = {"index.html"}
        for g in guides:
            name = g["langs"][lang]["slug"] + ".html"
            keep.add(name)
            (d / name).write_text(build_guide(g, lang, by_id), encoding="utf-8")
        b.write_redirects(d, [(g["langs"][lang].get("old_slugs"), g["langs"][lang]["slug"],
                               g["langs"][lang]["title"], url(g, lang)) for g in guides], keep)
        for f in d.glob("*.html"):
            if f.name not in keep:
                f.unlink()
        (d / "index.html").write_text(build_hub(guides, lang), encoding="utf-8")
    groups = [{l: f"{b.SITE}/{l}/navody/" for l in b.LANGS}]
    groups += [{l: url(g, l) for l in b.LANGS} for g in guides]
    return groups, {url(g, l): g.get("updated") for g in guides for l in b.LANGS if g.get("updated")}
