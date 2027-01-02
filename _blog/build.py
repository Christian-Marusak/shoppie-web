#!/usr/bin/env python3
"""Generátor blogu Shoppie.

Každý článok je jeden súbor _blog/posts/<id>.json so všetkými jazykmi (sk, cs, en povinne; de voliteľne).
Spustenie (z koreňa repozitára):  python3 _blog/build.py

Skript vytvorí/prepíše:
  {sk,cs,en,de}/blog/index.html      – zoznam článkov
  {sk,cs,en}/blog/<slug>.html     – jednotlivé články
  {sk,cs,en}/blog/feed.xml        – RSS
  sitemap.xml                     – mapa celého webu
Návod pre písanie článkov: _blog/README.md
"""
import html
import json
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "_blog" / "posts"
SITE = "https://shoppieapp.eu"
LANGS = ("sk", "cs", "en", "de")  # jazyky webu
BLOG_LANGS = ("sk", "cs", "en")  # jazyky, ktoré musí mať každý článok blogu; "de" je voliteľná (len témy vhodné pre DE/AT)
OG_LANG = {}  # jazyky bez vlastného assets/og-<jazyk>.png (napr. {"xx": "en"})
BADGE_LANG = {}  # jazyky bez vlastného odznaku assets/badges/app-store-<jazyk>.svg (10. 12. 2026: nemecký od Apple doplnený)
SHOT_LANG = {}  # od 1.2 majú všetky jazyky (aj DE) vlastné snímky aplikácie
BLOG_EMPTY = set()  # jazyky, v ktorých zatiaľ nie je žiadny zverejnený článok (odkaz Blog sa v nich nezobrazuje); nastaví main()
TZ = ZoneInfo("Europe/Bratislava")
AUTHOR = "Christián Marušák"
EMAIL = "christianm@outlook.sk"
LOGO = "logo-128.webp"  # assets/<LOGO> – logo v hlavičke a v CTA blokoch (128×128)
LOGO_XMAS = "img/xmas/icon-christmas-128.webp"  # vianočná verzia (data-xmas, prepína assets/xmas.js)
LINKEDIN = "https://www.linkedin.com/in/christi%C3%A1n-maru%C5%A1%C3%A1k-119b5319b/"  # profil autora (údaje o autorovi pre Google)
FOUNDER_ID = "https://shoppieapp.eu/#founder"  # entita autora (Person) – plná definícia na úvode a v about.html
ORG_ID = "https://shoppieapp.eu/#organization"
APP_ID = "https://shoppieapp.eu/#app"
FONTS = ("plus-jakarta-sans-latin.woff2",)  # prednačítané písmo (assets/fonts/); sk/cs aj latin-ext
FONTS_EXT = {"sk": ("plus-jakarta-sans-latin-ext.woff2",), "cs": ("plus-jakarta-sans-latin-ext.woff2",)}

STORE = {
    "sk": "https://apps.apple.com/sk/app/id6832107172?l=sk",
    "cs": "https://apps.apple.com/cz/app/id6832107172?l=cs",
    "en": "https://apps.apple.com/app/id6832107172",  # bez krajiny – App Store otvorí obchod návštevníka (US, CA, UK od 12. 12. 2026)
    "de": "https://apps.apple.com/de/app/id6832107172?l=de",
}
MONTHS = {
    "sk": ["januára", "februára", "marca", "apríla", "mája", "júna", "júla", "augusta",
           "septembra", "októbra", "novembra", "decembra"],
    "cs": ["ledna", "února", "března", "dubna", "května", "června", "července", "srpna",
           "září", "října", "listopadu", "prosince"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
           "September", "Oktober", "November", "Dezember"],
}
T = {
    "sk": dict(
        legal="Právne upozornenie", food_h="Dôležité upozornenie", checked="Obsah sme naposledy skontrolovali", food_more="Viac v časti",
        food_p="Informácie na tejto stránke sú všeobecné a orientačné. Vychádzajú z odporúčaní európskych a národných úradov pre bezpečnosť potravín, ktoré uvádzame v texte. Nenahrádzajú pokyny výrobcu na obale ani radu lekára či iného odborníka. Ak potravina vyzerá, vonia alebo chutí inak ako zvyčajne, nejedzte ju. Tehotné ženy, malé deti, starší ľudia a ľudia s oslabenou imunitou by mali byť pri surových a nedostatočne tepelne upravených potravinách (mäso, ryby, vajcia, nepasterizované mlieko) obzvlášť opatrní.",
        locale="sk_SK", skip="Preskočiť na obsah", menu="Hlavné menu", lang_label="Jazyk",
        home="Úvod", features="Funkcie", roadmap="Čo chystáme", guides="Návody", blog="Blog", support="Podpora", privacy="Súkromie", logo_alt="Logo aplikácie Shoppie", a11y="Prístupnosť", about="O Shoppie", tools="Nástroje", follow="Sledujte nás",
        blog_title="Blog o nákupoch, šetrení a potravinách – Shoppie",
        blog_desc="Tipy na nákupy, šetrenie a menej vyhadzovania jedla od tvorcov aplikácie Shoppie.",
        blog_lead="Tipy na nákupy, šetrenie a menej vyhadzovania jedla. Pravidelne nové články.",
        empty="Prvé články pripravujeme. Čoskoro tu budú.",
        read="min čítania", published="Publikované", updated="Aktualizované",
        summary="Stručne", toc="Obsah článku", faq="Časté otázky", back="Späť na blog",
        read_more="Čítať článok",
        cta_h="Vyskúšajte Shoppie", blog_eyebrow="Tipy na nákupy a domácnosť",
        cta_p="Nákupný zoznam pre iPhone, ktorý sa učí. Zadarmo, bez reklám a bez registrácie.",
        badge_alt="Stiahnuť v App Store", rss="RSS kanál blogu Shoppie",
        og_alt="Shoppie – nákupný zoznam pre iPhone, ukážky aplikácie",
        names={"sk": "Slovenčina", "cs": "Čeština", "en": "English", "de": "Deutsch"},
        by="Autor", burger="Menu",
    ),
    "cs": dict(
        legal="Právní upozornění", food_h="Důležité upozornění", checked="Obsah jsme naposledy zkontrolovali", food_more="Více v části",
        food_p="Informace na této stránce jsou obecné a orientační. Vycházejí z doporučení evropských a národních úřadů pro bezpečnost potravin, které uvádíme v textu. Nenahrazují pokyny výrobce na obalu ani radu lékaře či jiného odborníka. Pokud potravina vypadá, voní nebo chutná jinak než obvykle, nejezte ji. Těhotné ženy, malé děti, starší lidé a lidé s oslabenou imunitou by měli být u syrových a nedostatečně tepelně upravených potravin (maso, ryby, vejce, nepasterované mléko) obzvlášť opatrní.",
        locale="cs_CZ", skip="Přeskočit na obsah", menu="Hlavní menu", lang_label="Jazyk",
        home="Úvod", features="Funkce", roadmap="Co chystáme", guides="Návody", blog="Blog", support="Podpora", privacy="Soukromí", logo_alt="Logo aplikace Shoppie", a11y="Přístupnost", about="O Shoppie", tools="Nástroje", follow="Sledujte nás",
        blog_title="Blog o nakupování, šetření a jídle – Shoppie",
        blog_desc="Tipy na nákupy, šetření a méně vyhazování jídla od tvůrců aplikace Shoppie.",
        blog_lead="Tipy na nákupy, šetření a méně vyhazování jídla. Pravidelně nové články.",
        empty="První články připravujeme. Brzy tu budou.",
        read="min čtení", published="Publikováno", updated="Aktualizováno",
        summary="Stručně", toc="Obsah článku", faq="Časté otázky", back="Zpět na blog",
        read_more="Číst článek",
        cta_h="Vyzkoušejte Shoppie", blog_eyebrow="Tipy na nákupy a domácnost",
        cta_p="Nákupní seznam pro iPhone, který se učí. Zdarma, bez reklam a bez registrace.",
        badge_alt="Stáhnout v App Store", rss="RSS kanál blogu Shoppie",
        og_alt="Shoppie – nákupní seznam pro iPhone, ukázky aplikace",
        names={"sk": "Slovenčina", "cs": "Čeština", "en": "English", "de": "Deutsch"},
        by="Autor", burger="Menu",
    ),
    "en": dict(
        legal="Legal notice", food_h="Important notice", checked="Content last checked on", food_more="More in our",
        food_p="The information on this page is general guidance only. It is based on recommendations from European and national food safety authorities, which we cite in the text. It does not replace the manufacturer’s instructions on the pack or advice from a doctor or other professional. If food looks, smells or tastes different from usual, do not eat it. Pregnant women, young children, older people and people with weakened immunity should take extra care with raw or undercooked food (meat, fish, eggs, unpasteurised milk).",
        locale="en_GB", skip="Skip to content", menu="Main menu", lang_label="Language",
        home="Home", features="Features", roadmap="What’s coming", guides="Guides", blog="Blog", support="Support", privacy="Privacy", logo_alt="Shoppie app logo", a11y="Accessibility", about="About", tools="Tools", follow="Follow us",
        blog_title="Blog on grocery shopping, saving and food – Shoppie",
        blog_desc="Tips on grocery shopping, saving money and wasting less food from the makers of Shoppie.",
        blog_lead="Tips on grocery shopping, saving money and wasting less food. New articles regularly.",
        empty="Our first articles are on the way.",
        read="min read", published="Published", updated="Updated",
        summary="In short", toc="Contents", faq="Frequently asked questions", back="Back to the blog",
        read_more="Read the article",
        cta_h="Try Shoppie", blog_eyebrow="Shopping and household tips",
        cta_p="The iPhone shopping list that learns. Free, no ads and no sign-up.",
        badge_alt="Download on the App Store", rss="Shoppie blog RSS feed",
        og_alt="Shoppie – shopping list for iPhone, app screenshots",
        names={"sk": "Slovenčina", "cs": "Čeština", "en": "English", "de": "Deutsch"},
        by="By", burger="Menu",
    ),
    "de": dict(
        legal="Rechtliche Hinweise", food_h="Wichtiger Hinweis", checked="Inhalt zuletzt geprüft am", food_more="Mehr dazu unter",
        food_p="Die Informationen auf dieser Seite sind allgemein und dienen nur zur Orientierung. Sie beruhen auf Empfehlungen europäischer und nationaler Behörden für Lebensmittelsicherheit, die wir im Text nennen. Sie ersetzen weder die Hinweise des Herstellers auf der Verpackung noch den Rat einer Ärztin, eines Arztes oder anderer Fachleute. Wenn ein Lebensmittel anders aussieht, riecht oder schmeckt als sonst, essen Sie es nicht. Schwangere, kleine Kinder, ältere Menschen und Menschen mit geschwächtem Immunsystem sollten bei rohen oder nicht ausreichend erhitzten Lebensmitteln (Fleisch, Fisch, Eier, Rohmilch) besonders vorsichtig sein.",
        locale="de_DE", skip="Zum Inhalt springen", menu="Hauptmenü", lang_label="Sprache",
        home="Startseite", features="Funktionen", roadmap="Was kommt", guides="Anleitungen", blog="Blog", support="Hilfe", privacy="Datenschutz", logo_alt="Logo der App Shoppie", a11y="Barrierefreiheit", about="Über Shoppie", tools="Tools", follow="Folgen Sie uns",
        blog_title="Blog zu Einkauf, Sparen und Lebensmitteln – Shoppie",
        blog_desc="Tipps zum Einkaufen, Sparen und gegen Lebensmittelverschwendung von den Machern der App Shoppie.",
        blog_lead="Tipps zum Einkaufen, Sparen und gegen Lebensmittelverschwendung. Regelmäßig neue Artikel.",
        empty="Die ersten Artikel auf Deutsch erscheinen in Kürze.",
        read="Min. Lesezeit", published="Veröffentlicht am", updated="Aktualisiert am",
        summary="Kurz gesagt", toc="Inhalt", faq="Häufige Fragen", back="Zurück zum Blog",
        read_more="Artikel lesen",
        cta_h="Shoppie ausprobieren", blog_eyebrow="Tipps für Einkauf und Haushalt",
        cta_p="Die Einkaufsliste fürs iPhone, die dazulernt. Kostenlos, ohne Werbung und ohne Anmeldung.",
        badge_alt="Laden im App Store", rss="RSS-Feed des Shoppie-Blogs",
        og_alt="Shoppie – Einkaufsliste fürs iPhone, Bildschirmfotos der App",
        names={"sk": "Slovenčina", "cs": "Čeština", "en": "English", "de": "Deutsch"},
        by="Autor", burger="Menü",
    ),
}

# Kategórie blogu (pole "category" v článku: reťazec alebo zoznam; prvá je hlavná). Poradie = poradie filtra na zozname.
CATS = {
    "app": {"sk": "Aplikácia Shoppie", "cs": "Aplikace Shoppie", "en": "The Shoppie app", "de": "Die App Shoppie"},
    "storage": {"sk": "Skladovanie a trvanlivosť", "cs": "Skladování a trvanlivost", "en": "Storage and shelf life",
                "de": "Lagerung und Haltbarkeit"},
    "holidays": {"sk": "Sviatky", "cs": "Svátky", "en": "Holidays", "de": "Feiertage"},
    "saving": {"sk": "Šetrenie a nákupy", "cs": "Šetření a nákupy", "en": "Saving and shopping", "de": "Sparen und Einkaufen"},
}
T2 = {
    "sk": dict(all="Všetky", topics="Témy článkov", related="Mohlo by vás zaujímať", table="Tabuľka"),
    "cs": dict(all="Vše", topics="Témata článků", related="Mohlo by vás zajímat", table="Tabulka"),
    "en": dict(all="All", topics="Article topics", related="You might also like", table="Table"),
    "de": dict(all="Alle", topics="Themen", related="Das könnte Sie auch interessieren", table="Tabelle"),
}
PUB = []  # zverejnené články (nastaví main) – pre „Mohlo by vás zaujímať“
HOLIDAY_WORDS = r"vianoc|silvest|velk[aá]-?noc|veľk|easter|christmas|new-year|weihnacht|ostern"


def post_cats(p):
    """Kategórie článku. Pole "category" je voliteľné – ak chýba, odvodí sa:
    porovnanie aplikácií alebo článok o Shoppie → app; "food": true → storage; inak saving; sviatok v id/slugu → aj holidays."""
    c = p.get("category")
    if c:
        cats = [c] if isinstance(c, str) else list(c)
        return [x for x in cats if x in CATS] or ["saving"]
    slug = p["id"] + " " + p["langs"].get("sk", {}).get("slug", "")
    if p.get("type") == "comparison" or "shoppie" in slug:
        cats = ["app"]
    elif p.get("food"):
        cats = ["storage"]
    else:
        cats = ["saving"]
    if re.search(HOLIDAY_WORDS, slug):
        cats.insert(0, "holidays")
    return cats


def wrap_tables(body, lang):
    """Každú tabuľku obalí do posuvného bloku (na mobile sa posúva do strany, tieň ukazuje, že pokračuje).
    Pri 4 a viac stĺpcoch dostane tabuľka minimálnu šírku (--tw), aby sa text v bunkách nelámal po písmenách."""
    def rep(m):
        before = body[:m.start()]
        h = re.findall(r"<h2[^>]*>(.*?)</h2>", before, flags=re.S)
        label = T2[lang]["table"] + (": " + re.sub(r"<[^>]+>", "", h[-1]).strip() if h else "")
        first = re.search(r"<tr>(.*?)</tr>", m.group(0), flags=re.S)
        cols = len(re.findall(r"<t[hd][\s>]", first.group(1))) if first else 0
        style = f' style="--tw: {cols * 8}em"' if cols >= 4 else ""
        # Audit 12. 12. 2026: krátke bunky (čísla, „1–2 mesiace“, „4,80 €“) sa nelámu na dva riadky
        tbl = re.sub(r"<td>([^<]{1,16})</td>", r'<td class="nw">\1</td>', m.group(0))
        return (f'<div class="table-wrap" role="region" aria-label="{e(label)}" tabindex="0"{style}>'
                f'{tbl}</div>')
    return re.sub(r"<table[\s>].*?</table>", rep, body, flags=re.S)


e = html.escape
CUR_PAGE = ' aria-current="page"'
CUR_TRUE = ' aria-current="true"'


def post_langs(p):
    """Jazyky, v ktorých článok existuje (sk, cs, en vždy; de len ak ho článok má)."""
    return [l for l in LANGS if l in p["langs"]]


def fmt_date(d, lang):
    y, m, dd = (int(x) for x in d.split("-"))
    if lang == "en":
        return f"{dd} {MONTHS['en'][m - 1]} {y}"
    return f"{dd}. {MONTHS[lang][m - 1]} {y}"


def slugify(text):
    s = text.lower()
    s = s.replace("ß", "ss")
    table = str.maketrans("áäčďéěíĺľňóôŕřšťúůýžöü", "aacdeeillnoorrstuuyzou")
    s = s.translate(table)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "sekcia"


def words(text):
    return len(re.sub(r"<[^>]+>", " ", text).split())


def load_posts():
    posts = []
    for f in sorted(POSTS.glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        p["_file"] = f.name
        for k in ("id", "date", "langs"):
            if k not in p:
                sys.exit(f"{f.name}: chýba pole '{k}'")
        for l in BLOG_LANGS:
            L = p["langs"].get(l)
            if not L:
                if l in BLOG_LANGS:
                    sys.exit(f"{f.name}: chýba jazyk '{l}'")
                continue
            for k in ("slug", "title", "description", "summary", "body"):
                if not L.get(k):
                    sys.exit(f"{f.name}/{l}: chýba pole '{k}'")
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", L["slug"]):
                sys.exit(f"{f.name}/{l}: slug smie mať len malé písmená bez diakritiky, čísla a pomlčky")
        if p["date"] > date.today().isoformat() and not p.get("draft"):
            pass  # článok s budúcim dátumom sa zverejní, až keď príde jeho deň
        posts.append(p)
    for p in posts:
        p["_time"] = post_time(p)
    # najnovší hore: deň, potom čas zverejnenia v ten deň (pri viacerých článkoch denne)
    posts.sort(key=lambda p: (p["date"], p["_time"], p["id"]), reverse=True)
    return posts


def post_time(p):
    """Čas zverejnenia HH:MM (miestny čas, Europe/Bratislava).

    Berie sa z poľa "time". Ak chýba, použije sa čas prvého commitu súboru v gite,
    a ak súbor ešte nie je commitnutý, aktuálny čas (článok práve vychádza)."""
    t = p.get("time")
    if t:
        return t
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--follow", "--format=%aI", "--", f"_blog/posts/{p['_file']}"],
            cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.split()
    except (OSError, subprocess.SubprocessError):
        out = []
    if out:
        return datetime.fromisoformat(out[-1]).astimezone(TZ).strftime("%H:%M")
    return datetime.now(TZ).strftime("%H:%M")


def visible(posts):
    today = date.today().isoformat()
    return [p for p in posts if not p.get("draft") and p["date"] <= today]


def add_heading_ids(body):
    seen = set()
    toc = []

    def rep(m):
        attrs, inner = m.group(1), m.group(2)
        text = re.sub(r"<[^>]+>", "", inner)
        if "id=" in attrs:
            hid = re.search(r'id="([^"]+)"', attrs).group(1)
        else:
            hid = slugify(text)
            base, n = hid, 2
            while hid in seen:
                hid, n = f"{base}-{n}", n + 1
            attrs = f'{attrs} id="{hid}"'
        seen.add(hid)
        toc.append((hid, text))
        return f"<h2{attrs}>{inner}</h2>"

    body = re.sub(r"<h2([^>]*)>(.*?)</h2>", rep, body, flags=re.S)
    return body, toc


SHELF_NAV = {"sk": "Trvanlivosť", "cs": "Trvanlivost", "en": "Shelf life", "de": "Haltbarkeit"}


# Vyhľadávanie (30. 12. 2026): lupa v hlavičke a pole na blogu; logika v assets/search.js, zoznam stránok v search_index.py
SEARCH = {"sk": "Hľadať na webe", "cs": "Hledat na webu", "en": "Search the website", "de": "Website durchsuchen"}
SEARCH_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>'


def header(lang, current, alt_links, up):
    t = T[lang]
    # Vlna 2 (10. 12. 2026): tlačidlo „Stiahnuť“ v mobilnom menu (ct=web-nav-<jazyk>) a na širokej obrazovke (ct=web-head-<jazyk>)
    get = {"sk": "Stiahnuť", "cs": "Stáhnout", "en": "Download", "de": "Laden"}[lang]
    items = [
        (f"{up or './'}", t["home"], current == "home"),
        (f"{up}funkcie/", t["features"], current == "features"),
        (f"{up}navody/", t["guides"], current == "guides"),
        *([(f"{up}blog/", t["blog"], current == "blog")] if lang not in BLOG_EMPTY else []),
        # Skupina B (11. 12. 2026): Nástroje a Trvanlivosť v hlavnom menu; „Čo chystáme“ a „Súkromie“ ostávajú v päte.
        (f"{up}nastroje/", t["tools"], current == "tools"),
        *([(f"{up}trvanlivost/", SHELF_NAV[lang], current == "shelf")] if (ROOT / lang / "trvanlivost" / "index.html").is_file() else []),
        (f"{up}support.html", t["support"], current == "support"),
    ]
    nav = "".join(
        f'<a href="{h}"{CUR_PAGE if cur else ""}>{e(lbl)}</a>' for h, lbl, cur in items
    )
    langs = "".join(
        f'<li><a href="{alt_links.get(l, f"../{up}{l}/")}" hreflang="{l}" lang="{l}" title="{t["names"][l]}"'
        f'{CUR_TRUE if l == lang else ""}><span aria-hidden="true">{l.upper()}</span>'
        f'<span class="sr-only">{t["names"][l]}</span></a></li>'
        for l in LANGS
    )
    a = "../" + up
    return f"""<a class="skip" href="#main">{t['skip']}</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{up or './'}"><img src="{a}assets/{LOGO}" data-xmas="{a}assets/{LOGO_XMAS}" alt="Shoppie" width="40" height="40"><span aria-hidden="true">Shoppie</span></a>
    <nav class="main-nav" aria-label="{t['menu']}">{nav}</nav>
    <div class="header-end">
      <a class="nav-get" href="{e(store_link(lang, f'web-head-{lang}'))}">{get}<span class="sr-only"> – {t['badge_alt']}</span></a>
      <button type="button" class="search-btn" aria-label="{SEARCH[lang]}">{SEARCH_SVG}</button>
      <nav class="lang-dd" aria-label="{t['lang_label']}">
        <button type="button" class="lang-btn" aria-controls="lang-list" aria-expanded="false" aria-label="{t['lang_label']}: {t['names'][lang]}">{lang.upper()}</button>
        <ul class="lang" id="lang-list">
          {langs}
        </ul>
      </nav>
      <details class="menu-toggle">
        <summary aria-label="{t['burger']}"><span class="burger" aria-hidden="true"></span></summary>
        <div class="menu-panel" onclick="this.parentNode.open = false">
          <nav aria-label="{t['menu']}">{nav}</nav>
          <a class="menu-get" href="{e(store_link(lang, f'web-nav-{lang}'))}"><svg class="menu-get-ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m0 0-4.5-4.5M12 15l4.5-4.5M5 19.5h14"/></svg>{t['badge_alt']}</a>
        </div>
      </details>
    </div>
  </div>
</header>"""


def footer(lang, up):
    t = T[lang]
    # Vlna 2 (10. 12. 2026): päta ako mriežka odkazov s odznakom App Store a sociálnymi sieťami (bez TikToku).
    # consent.js vkladá tlačidlo „Cookies“ do <li class="footer-cookies"> (inak na koniec .site-footer nav).
    f = {
        "sk": dict(app="Aplikácia", help="Pomoc", tips="Tipy a nástroje", legal_h="Súkromie a právne",
                   new="Novinky v 1.2", write="Napíšte nám", kosik="Index košíka", shelf="Trvanlivosť potravín", donate="☕ Podporte Shoppie"),
        "cs": dict(app="Aplikace", help="Pomoc", tips="Tipy a nástroje", legal_h="Soukromí a právní info",
                   new="Novinky ve verzi 1.2", write="Napište nám", kosik="Index košíku", shelf="Trvanlivost potravin", donate="☕ Podpořte Shoppie"),
        "en": dict(app="App", help="Help", tips="Tips and tools", legal_h="Privacy and legal",
                   new="What’s new in 1.2", write="Email us", kosik="Basket Index", shelf="Food shelf life", donate="☕ Support Shoppie"),
        "de": dict(app="App", help="Hilfe und Kontakt", tips="Tipps und Tools", legal_h="Datenschutz und Recht",
                   new="Neu in 1.2", write="Schreiben Sie uns", kosik="Warenkorb-Index", shelf="Haltbarkeit von Lebensmitteln", donate="☕ Shoppie unterstützen"),
    }[lang]
    a = "../" + up
    home = up or "./"
    shelf = ROOT / lang / "trvanlivost" / "index.html"  # rozcestník trvanlivosti (vlna 2 D) – odkaz, len keď existuje

    def col(title, links):
        lis = "".join(f'<li><a href="{h}">{e(l)}</a></li>' for h, l in links)
        return f'\n        <div class="footer-col"><h2 class="footer-h">{e(title)}</h2><ul>{lis}</ul></div>'

    cols = (
        col(f["app"], [(f"{up}funkcie/", t["features"]), (f"{up}shoppie-1-2.html", f["new"]),
                       (f"{home}#roadmap", t["roadmap"]), (f"{up}about.html", t["about"]),
                       *([(f"{up}podporte.html", f["donate"])] if (ROOT / lang / "podporte.html").is_file() else [])])
        + col(f["help"], [(f"{up}navody/", t["guides"]), (f"{up}support.html", t["support"]),
                          (f"{up}accessibility.html", t["a11y"]), (f"mailto:{EMAIL}", f["write"])])
        + col(f["tips"], [*([(f"{up}blog/", t["blog"])] if lang not in BLOG_EMPTY else []),
                          (f"{up}nastroje/", t["tools"]), (f"{up}index-kosika/", f["kosik"]),
                          *([(f"{up}trvanlivost/", f["shelf"])] if shelf.is_file() else [])])
        + col(f["legal_h"], [(f"{up}privacy.html", t["privacy"]), (f"{up}legal.html", t["legal"])])
          .replace("</ul></div>", '<li class="footer-cookies"></li></ul></div>')
    )
    social = (
        '<a href="https://www.facebook.com/profile.php?id=61597168731425" rel="me noopener">Facebook</a>'
        '<a href="https://www.instagram.com/theshoppieapp/" rel="me noopener">Instagram</a>'
        '<a href="https://www.pinterest.com/shoppieapp/" rel="me noopener">Pinterest</a>'
    )
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-about">
        <a class="brand" href="{home}"><img src="{a}assets/{LOGO}" data-xmas="{a}assets/{LOGO_XMAS}" alt="Shoppie" width="40" height="40" loading="lazy">Shoppie</a>
        <p>{t['cta_p']}</p>
        {badge(lang, a, f"web-footer-{lang}")}
        <p class="footer-social"><span>{t['follow']}:</span> {social}</p>
      </div>
      <nav class="footer-nav" aria-label="Shoppie">{cols}
      </nav>
    </div>
    <p class="footer-bottom">© {date.today().year} {AUTHOR} · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  </div>
</footer>"""


def food_note(lang, up, checked=None):
    """Upozornenie pod obsahom o potravinách (články s "food": true, stránky trvanlivosti, nástroj)."""
    t = T[lang]
    when = (f'<p class="meta">{t["checked"]} <time datetime="{checked}">{fmt_date(checked, lang)}</time>.</p>'
            if checked else "")
    # Audit 12. 12. 2026: zbalené – viditeľná prvá veta a „ak potravina vonia inak, nejedzte ju“, zvyšok po ťuknutí.
    sent = re.split(r"(?<=\.)\s+", t["food_p"])
    show = [x for i, x in enumerate(sent) if i in (0, 3)]
    rest = [x for i, x in enumerate(sent) if i not in (0, 3)]
    more = {"sk": "Zobraziť celé upozornenie", "cs": "Zobrazit celé upozornění", "en": "Show the full notice",
            "de": "Ganzen Hinweis anzeigen"}[lang]
    return (f'\n      <details class="food-note"><summary><h2 id="food-note-h">{t["food_h"]}</h2>'
            f'<span class="fn-first">{" ".join(show)}</span><span class="fn-more">{more}</span></summary>'
            f'<div><p>{" ".join(rest)} {t["food_more"]} <a href="{up}legal.html">{t["legal"]}</a>.</p>{when}</div></details>')


LEGAL_UPDATED = "2026-12-06"
LEGAL = {
    "sk": dict(desc="Právne upozornenie webu Shoppie: informatívny charakter obsahu, bezpečnosť potravín, obmedzenie zodpovednosti a nahlásenie chyby.",
               lead="Stručne: obsah webu je informatívny. Pri potravinách majú vždy prednosť pokyny výrobcu na obale a ak si nie ste istí, potravinu nejedzte.",
               upd="Aktualizované", sections=[
        ("Informatívny charakter obsahu", "Články, návody, nástroje a tabuľky na shoppieapp.eu (napríklad trvanlivosť potravín, kalkulačky a Index košíka) majú len informatívny a vzdelávací charakter. Nie sú odbornou, lekárskou, výživovou ani právnou radou."),
        ("Bezpečnosť potravín", "Údaje o skladovaní, trvanlivosti, mrazení, rozmrazovaní a príprave potravín sú orientačné. Vychádzajú z verejných odporúčaní európskych a národných úradov pre bezpečnosť potravín (napríklad EFSA, ŠVPS SR, ÚVZ SR, SZPI), ktoré pri obsahu uvádzame. Skutočná trvanlivosť závisí od konkrétneho výrobku, balenia, teploty a zaobchádzania. Vždy má prednosť dátum a pokyny výrobcu na obale. Ak potravina vyzerá, vonia alebo chutí inak ako zvyčajne, nejedzte ju. Tehotné ženy, malé deti, starší ľudia a ľudia s oslabenou imunitou by mali byť pri surových a nedostatočne tepelne upravených potravinách obzvlášť opatrní a v prípade pochybností sa poradiť s lekárom."),
        ("Ceny a čísla", "Index košíka a ďalšie prepočty sú naše vlastné výpočty z oficiálnych údajov (Štatistický úrad SR, Český statistický úřad, Európska centrálna banka). Nie sú oficiálnou štatistikou a ceny v konkrétnych obchodoch sa môžu líšiť."),
        ("Obmedzenie zodpovednosti", "Obsah pripravujeme starostlivo a pravidelne ho kontrolujeme, nevieme však zaručiť, že je vždy úplný, presný a aktuálny. V rozsahu, ktorý dovoľujú právne predpisy, nezodpovedáme za škodu, ktorá by vznikla použitím informácií z tohto webu. O tom, ako informácie použijete, rozhodujete vy."),
        ("Odkazy na iné weby", "Na zdroje a iné weby odkazujeme pre vaše pohodlie. Za ich obsah a dostupnosť nezodpovedáme."),
        ("Našli ste chybu?", "Napíšte nám na <a href=\"mailto:{email}\">{email}</a>. Chybu preveríme a opravíme čo najskôr."),
        ("Prevádzkovateľ", "Web shoppieapp.eu prevádzkuje {author}. Ako narábame s údajmi, nájdete v časti <a href=\"privacy.html\">Súkromie</a>."),
    ]),
    "cs": dict(desc="Právní upozornění webu Shoppie: informativní povaha obsahu, bezpečnost potravin, omezení odpovědnosti a nahlášení chyby.",
               lead="Stručně: obsah webu je informativní. U potravin mají vždy přednost pokyny výrobce na obalu, a pokud si nejste jisti, potravinu nejezte.",
               upd="Aktualizováno", sections=[
        ("Informativní povaha obsahu", "Články, návody, nástroje a tabulky na shoppieapp.eu (například trvanlivost potravin, kalkulačky a Index košíku) mají pouze informativní a vzdělávací povahu. Nejsou odbornou, lékařskou, výživovou ani právní radou."),
        ("Bezpečnost potravin", "Údaje o skladování, trvanlivosti, mrazení, rozmrazování a přípravě potravin jsou orientační. Vycházejí z veřejných doporučení evropských a národních úřadů pro bezpečnost potravin (například EFSA, SZPI, SZÚ, ŠVPS SR), které u obsahu uvádíme. Skutečná trvanlivost závisí na konkrétním výrobku, balení, teplotě a zacházení. Vždy má přednost datum a pokyny výrobce na obalu. Pokud potravina vypadá, voní nebo chutná jinak než obvykle, nejezte ji. Těhotné ženy, malé děti, starší lidé a lidé s oslabenou imunitou by měli být u syrových a nedostatečně tepelně upravených potravin obzvlášť opatrní a v případě pochybností se poradit s lékařem."),
        ("Ceny a čísla", "Index košíku a další přepočty jsou naše vlastní výpočty z oficiálních údajů (Štatistický úrad SR, Český statistický úřad, Evropská centrální banka). Nejsou oficiální statistikou a ceny v konkrétních obchodech se mohou lišit."),
        ("Omezení odpovědnosti", "Obsah připravujeme pečlivě a pravidelně jej kontrolujeme, nemůžeme však zaručit, že je vždy úplný, přesný a aktuální. V rozsahu, který dovolují právní předpisy, neodpovídáme za škodu, která by vznikla použitím informací z tohoto webu. O tom, jak informace použijete, rozhodujete vy."),
        ("Odkazy na jiné weby", "Na zdroje a jiné weby odkazujeme pro vaše pohodlí. Za jejich obsah a dostupnost neodpovídáme."),
        ("Našli jste chybu?", "Napište nám na <a href=\"mailto:{email}\">{email}</a>. Chybu prověříme a opravíme co nejdříve."),
        ("Provozovatel", "Web shoppieapp.eu provozuje {author}. Jak nakládáme s údaji, najdete v části <a href=\"privacy.html\">Soukromí</a>."),
    ]),
    "en": dict(desc="Shoppie legal notice: informational nature of the content, food safety, limitation of liability and how to report a mistake.",
               lead="In short: the content of this website is for information only. For food, the manufacturer’s instructions on the pack always come first, and if in doubt, do not eat it.",
               upd="Updated", sections=[
        ("Information only", "Articles, guides, tools and tables on shoppieapp.eu (for example food shelf life, calculators and the Basket Index) are for information and education only. They are not professional, medical, nutritional or legal advice."),
        ("Food safety", "Information on storing, shelf life, freezing, thawing and preparing food is guidance only. It is based on public recommendations from European and national food safety authorities (for example EFSA and the Slovak and Czech food authorities), which we cite alongside the content. Actual shelf life depends on the specific product, packaging, temperature and handling. The date and instructions on the pack always come first. If food looks, smells or tastes different from usual, do not eat it. Pregnant women, young children, older people and people with weakened immunity should take extra care with raw or undercooked food and ask a doctor if in doubt."),
        ("Prices and figures", "The Basket Index and other figures are our own calculations from official data (Statistical Office of the Slovak Republic, Czech Statistical Office, European Central Bank). They are not official statistics, and prices in individual shops may differ."),
        ("Limitation of liability", "We prepare the content carefully and review it regularly, but we cannot guarantee that it is always complete, accurate and up to date. To the extent permitted by law, we are not liable for any loss arising from the use of information on this website. How you use the information is your decision."),
        ("Links to other websites", "We link to sources and other websites for your convenience. We are not responsible for their content or availability."),
        ("Found a mistake?", "Email us at <a href=\"mailto:{email}\">{email}</a>. We will check it and fix it as soon as possible."),
        ("Operator", "shoppieapp.eu is run by {author}. How we handle data is described in <a href=\"privacy.html\">Privacy</a>."),
    ]),
    "de": dict(desc="Rechtliche Hinweise der Website Shoppie: informativer Charakter der Inhalte, Lebensmittelsicherheit, Haftungsausschluss und Fehler melden.",
               lead="Kurz gesagt: Die Inhalte dieser Website dienen nur der Information. Bei Lebensmitteln gelten immer zuerst die Hinweise des Herstellers auf der Verpackung – und im Zweifel essen Sie das Lebensmittel nicht.",
               upd="Aktualisiert am", sections=[
        ("Nur zur Information", "Artikel, Anleitungen, Tools und Tabellen auf shoppieapp.eu (zum Beispiel zur Haltbarkeit von Lebensmitteln, Rechner und der Warenkorb-Index) dienen nur der Information und Bildung. Sie sind keine fachliche, medizinische, ernährungsbezogene oder rechtliche Beratung."),
        ("Lebensmittelsicherheit", "Angaben zum Lagern, zur Haltbarkeit, zum Einfrieren, Auftauen und Zubereiten von Lebensmitteln dienen nur zur Orientierung. Sie beruhen auf öffentlichen Empfehlungen europäischer und nationaler Behörden für Lebensmittelsicherheit (zum Beispiel EFSA, BfR und AGES), die wir beim jeweiligen Inhalt nennen. Wie lange ein Lebensmittel tatsächlich hält, hängt vom Produkt, der Verpackung, der Temperatur und dem Umgang damit ab. Datum und Hinweise des Herstellers auf der Verpackung gehen immer vor. Wenn ein Lebensmittel anders aussieht, riecht oder schmeckt als sonst, essen Sie es nicht. Schwangere, kleine Kinder, ältere Menschen und Menschen mit geschwächtem Immunsystem sollten bei rohen oder nicht ausreichend erhitzten Lebensmitteln besonders vorsichtig sein und im Zweifel ärztlichen Rat einholen."),
        ("Preise und Zahlen", "Der Warenkorb-Index und andere Berechnungen sind unsere eigenen Berechnungen auf Grundlage amtlicher Daten (Statistisches Amt der Slowakischen Republik, Tschechisches Statistikamt, Europäische Zentralbank). Sie sind keine amtliche Statistik, und die Preise in einzelnen Geschäften können abweichen."),
        ("Haftungsausschluss", "Wir erstellen die Inhalte sorgfältig und prüfen sie regelmäßig, können aber nicht garantieren, dass sie immer vollständig, richtig und aktuell sind. Soweit gesetzlich zulässig, haften wir nicht für Schäden, die durch die Nutzung der Informationen auf dieser Website entstehen. Wie Sie die Informationen verwenden, entscheiden Sie selbst."),
        ("Links zu anderen Websites", "Auf Quellen und andere Websites verlinken wir zu Ihrer Information. Für deren Inhalt und Verfügbarkeit sind wir nicht verantwortlich."),
        ("Einen Fehler gefunden?", "Schreiben Sie uns an <a href=\"mailto:{email}\">{email}</a>. Wir prüfen den Hinweis und korrigieren den Fehler so schnell wie möglich."),
        ("Betreiber", "Die Website shoppieapp.eu wird von {author} betrieben. Wie wir mit Daten umgehen, lesen Sie unter <a href=\"privacy.html\">Datenschutz</a>."),
    ]),
}


def build_legal(lang):
    t, L = T[lang], LEGAL[lang]
    canonical = f"{SITE}/{lang}/legal.html"
    alternates = {l: f"{SITE}/{l}/legal.html" for l in LANGS}
    secs = "".join(f"\n      <section>\n        <h2>{e(h)}</h2>\n      <p>{txt.format(email=EMAIL, author=AUTHOR)}</p>\n      </section>"
                   for h, txt in L["sections"])
    return head(lang, f'{t["legal"]} – Shoppie', L["desc"], canonical, alternates, "website", up="") + \
        header(lang, "", {l: f"../{l}/legal.html" for l in LANGS}, "") + f"""
<main id="main" class="page">
  <div class="wrap">
    <h1>{t['legal']}</h1>
    <p class="meta">{L['upd']} <time datetime="{LEGAL_UPDATED}">{fmt_date(LEGAL_UPDATED, lang)}</time></p>
    <p class="lead">{L['lead']}</p>
    <article class="card policy">{secs}
    </article>
  </div>
</main>
""" + footer(lang, "") + "\n</body>\n</html>\n"


def head(lang, title, desc, canonical, alternates, og_type, extra="", up="../", og=None):
    t = T[lang]
    if len(title) > 60 and title.endswith(" – Shoppie"):  # Google skracá titulky približne nad 60 znakov
        title = title[: -len(" – Shoppie")]
    a = "../" + up
    alts = "\n".join(f'  <link rel="alternate" hreflang="{l}" href="{u}">' for l, u in alternates.items())
    rss = (f'  <link rel="alternate" type="application/rss+xml" title="{e(t["rss"])}" href="{SITE}/{lang}/blog/feed.xml">\n'
           if lang not in BLOG_EMPTY else "")
    # x-default (jazyk pre ostatných návštevníkov) = anglická verzia, ak existuje (rozhodnutie používateľa 10. 12. 2026)
    xd = alternates.get("en") or alternates.get("sk")
    xdef = f'  <link rel="alternate" hreflang="x-default" href="{xd}">\n' if xd and len(alternates) > 1 else ""
    preload = "".join(f'  <link rel="preload" href="{a}assets/fonts/{f}" as="font" type="font/woff2" crossorigin>\n'
                      for f in FONTS + FONTS_EXT.get(lang, ()))
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="author" content="{AUTHOR}">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#F4F8F4" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#121A14" media="(prefers-color-scheme: dark)">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="Shoppie">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og['url'] if og else f'{SITE}/assets/og-{OG_LANG.get(lang, lang)}.png'}">
  <meta property="og:image:width" content="{og['w'] if og else 1200}">
  <meta property="og:image:height" content="{og['h'] if og else 630}">
  <meta property="og:image:alt" content="{e(og['alt'] if og else t['og_alt'])}">
  <meta name="twitter:card" content="summary_large_image">
  <meta property="og:locale" content="{t['locale']}">
  <meta name="apple-itunes-app" content="app-id=6832107172">
  <link rel="icon" href="{a}favicon.svg" type="image/svg+xml">
  <link rel="icon" href="{a}favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="{a}apple-touch-icon.png">
{alts}
{xdef}{rss}  <link rel="stylesheet" href="{a}assets/style.css">
{preload}  <script src="{a}assets/xmas.js" defer></script>
  <script src="{a}assets/consent.js" defer></script>
  <script src="{a}assets/search.js" defer></script>
{extra}</head>
<body>
"""


def jsonld(obj):
    s = json.dumps(obj, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{s}\n  </script>\n'


def redirect_page(lang, title, target, canonical):
    """Malá stránka, ktorá zo starej adresy (premenovaný slug) presmeruje na novú. GitHub Pages nemá 301."""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <title>{e(title)} – Shoppie</title>
  <link rel="canonical" href="{canonical}">
  <meta http-equiv="refresh" content="0; url={target}">
  <script>location.replace("{target}" + location.hash)</script>
</head>
<body>
  <p><a href="{target}">{e(title)}</a></p>
</body>
</html>
"""


def write_redirects(d, items, keep):
    """items: [(old_slugs, new_slug, title, canonical)] – zapíše presmerovania a pridá ich do keep."""
    for olds, new, title, canonical in items:
        for old in olds or []:
            name = old + ".html"
            if name in keep:
                sys.exit(f"{d}: starý slug {old} koliduje s existujúcou stránkou")
            keep.add(name)
            (d / name).write_text(redirect_page(d.parent.name, title, new + ".html", canonical), encoding="utf-8")


PROVIDER_ID = "129726386"  # App Store Connect → Analytics → Acquisition → Campaigns


def store_link(lang, campaign):
    """App Store link with a campaign tag, so App Store Connect shows downloads per page.
    The campaign (ct) is at most 40 characters."""
    sep = "&" if "?" in STORE[lang] else "?"
    return f"{STORE[lang]}{sep}pt={PROVIDER_ID}&ct={campaign[:40]}&mt=8"


def cta_logo(lang, a="../../"):
    """Logo v bloku „Vyskúšajte Shoppie“ (články, návody, funkcie, nástroje…)."""
    return (f'<img src="{a}assets/{LOGO}" data-xmas="{a}assets/{LOGO_XMAS}" alt="{T[lang]["logo_alt"]}" '
            f'width="64" height="64">')


def author_ld(lang):
    return {"@type": "Person", "@id": FOUNDER_ID, "name": AUTHOR, "url": f"{SITE}/{lang}/about.html", "sameAs": [LINKEDIN]}


def publisher_ld():
    return {"@type": "Organization", "@id": ORG_ID, "name": "Shoppie",
            "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/icon-512.png"}}


def author_html(lang, up="../"):
    """Viditeľný autor do riadku .meta (odkaz na stránku O Shoppie)."""
    return f'{T[lang]["by"]} <a href="{up}about.html" rel="author">{AUTHOR}</a>'


def variant(path, w):
    """assets/blog/x.webp → assets/blog/x-<w>.webp; vytvorí ho (Pillow, WEBP q78), ak ešte neexistuje.
    Vráti cestu alebo None (obrázok je užší alebo Pillow chýba)."""
    src = ROOT / path
    dst = src.with_name(f"{src.stem}-{w}.webp")
    if not dst.is_file():
        try:
            from PIL import Image
            im = Image.open(src)
            if im.width <= w:
                return None
            if im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGB")
            im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save(dst, "WEBP", quality=78, method=6)
        except (ImportError, OSError):
            return None
    return str(dst.relative_to(ROOT))


# Google Play „Čoskoro“ (15. 12. 2026): zošednutý oficiálny odznak vedľa App Store, zatiaľ bez odkazu.
PLAY_SOON = {"sk": ("Čoskoro", "Google Play – čoskoro"), "cs": ("Již brzy", "Google Play – již brzy"),
             "en": ("Coming soon", "Google Play – coming soon"), "de": ("Demnächst", "Google Play – demnächst")}
PLAY_W = {"en": 181}


def badge(lang, a, campaign="web"):
    bl = BADGE_LANG.get(lang, lang)
    soon, alt = PLAY_SOON[bl]
    return (f'<span class="store-pair"><a class="store-badge" href="{e(store_link(lang, campaign))}"><img src="{a}assets/badges/app-store-{bl}.svg" '
            f'alt="{T[lang]["badge_alt"]}" width="162" height="54"></a>'
            f'<span class="play-soon"><img src="{a}assets/badges/google-play-{bl}.png" alt="{alt}" width="{PLAY_W.get(bl, 182)}" height="54"><span>{soon}</span></span></span>')


# Skupina B (11. 12. 2026): krátka ponuka aplikácie priamo v obsahu – nie až na konci stránky.
PROMO = {
    "general": {
        "sk": "Na nákupy aj zásoby doma myslí aplikácia Shoppie: nákupný zoznam pre celú domácnosť, ktorý sa učí z vašich nákupov. Zadarmo pre iPhone.",
        "cs": "Na nákupy i zásoby doma myslí aplikace Shoppie: nákupní seznam pro celou domácnost, který se učí z vašich nákupů. Zdarma pro iPhone.",
        "en": "Shoppie helps with both shopping and what’s already at home: a shopping list for the whole household that learns from what you buy. Free for iPhone.",
        "de": "Shoppie hilft beim Einkaufen und beim Vorrat zu Hause: eine Einkaufsliste für den ganzen Haushalt, die aus Ihren Einkäufen lernt. Kostenlos fürs iPhone.",
    },
    "shelf": {
        "sk": "Shoppie si dátumy spotreby pamätá za vás a ráno pripomenie, čo treba zjesť. Zadarmo pre iPhone.",
        "cs": "Shoppie si data spotřeby pamatuje za vás a ráno připomene, co je třeba sníst. Zdarma pro iPhone.",
        "en": "Shoppie remembers best-before dates for you and reminds you each morning what to eat first. Free for iPhone.",
        "de": "Shoppie merkt sich die Haltbarkeitsdaten für Sie und erinnert Sie morgens, was zuerst gegessen werden sollte. Kostenlos fürs iPhone.",
    },
    "receipt": {
        "sk": "Bloček aj záruku máte v Shoppie: odfoťte ho a nič vám nevybledne. Mesiac pred koncom záruky vám aplikácia pripomenie, že ešte môžete reklamovať. Zadarmo pre iPhone.",
        "cs": "Účtenku i záruku máte v Shoppie: vyfoťte ji a nic vám nevybledne. Měsíc před koncem záruky vám aplikace připomene, že ještě můžete reklamovat. Zdarma pro iPhone.",
        "en": "Keep receipts and warranties in Shoppie: snap a photo and nothing fades. A month before a warranty ends, the app reminds you that you can still claim it. Free for iPhone.",
        "de": "Kassenbon und Garantie in Shoppie: einfach fotografieren, nichts verblasst. Einen Monat vor Ablauf der Garantie erinnert die App Sie daran. Kostenlos fürs iPhone.",
    },
    "recipe": {
        "sk": "Suroviny z receptu pridáte do zoznamu z fotky alebo cez Zdieľať → Shoppie. V obchode sa zoradia podľa oddelení. Zadarmo pre iPhone.",
        "cs": "Suroviny z receptu přidáte na seznam z fotky nebo přes Sdílet → Shoppie. V obchodě se seřadí podle oddělení. Zdarma pro iPhone.",
        "en": "Add a recipe’s ingredients to your list from a photo or via Share → Shoppie. In the store they’re sorted by aisle. Free for iPhone.",
        "de": "Zutaten aus einem Rezept landen per Foto oder über Teilen → Shoppie auf der Liste – im Laden nach Abteilungen sortiert. Kostenlos fürs iPhone.",
    },
    "money": {
        "sk": "Shoppie ukáže, koľko vás nákup asi vyjde, a v štatistikách vidíte, koľko mesačne miniete na jedlo. Zadarmo pre iPhone, bez reklám.",
        "cs": "Shoppie ukáže, kolik vás nákup asi vyjde, a ve statistikách vidíte, kolik měsíčně utratíte za jídlo. Zdarma pro iPhone, bez reklam.",
        "en": "Shoppie shows roughly what your shop will cost, and its statistics show how much you spend on food each month. Free for iPhone, no ads.",
        "de": "Shoppie zeigt, was Ihr Einkauf ungefähr kostet, und in der Statistik sehen Sie, wie viel Sie monatlich für Lebensmittel ausgeben. Kostenlos fürs iPhone, ohne Werbung.",
    },
    # Stránky trvanlivosti: veta s názvom potraviny ({food}) – audit 12. 12. 2026
    "food": {
        "sk": "<strong>{food}:</strong> dátum si pamätať nemusíte. Čo kúpite, sa v Shoppie samo objaví v Spotrebe s dátumom a ráno vám aplikácia pripomenie, čo treba zjesť ako prvé. Zadarmo pre iPhone, bez registrácie.",
        "cs": "<strong>{food}:</strong> datum si pamatovat nemusíte. Co koupíte, se v Shoppie samo objeví ve Spotřebě s datem a ráno vám aplikace připomene, co je potřeba sníst jako první. Zdarma pro iPhone, bez registrace.",
        "en": "<strong>{food}:</strong> no need to remember the date. What you buy appears in Shoppie’s Pantry with a date, and each morning the app reminds you what to eat first. Free for iPhone, no sign-up.",
        "de": "<strong>{food}:</strong> Sie müssen sich das Datum nicht merken. Was Sie kaufen, erscheint in Shoppie automatisch im Vorrat mit Datum, und morgens erinnert die App Sie, was zuerst gegessen werden sollte. Kostenlos fürs iPhone, ohne Anmeldung.",
    },
    "guide": {
        "sk": "<strong>Ešte nemáte Shoppie?</strong> Je zadarmo pre iPhone, bez reklám a bez registrácie.",
        "cs": "<strong>Ještě nemáte Shoppie?</strong> Je zdarma pro iPhone, bez reklam a bez registrace.",
        "en": "<strong>Don’t have Shoppie yet?</strong> It’s free for iPhone, with no ads and no sign-up.",
        "de": "<strong>Noch kein Shoppie?</strong> Kostenlos fürs iPhone, ohne Werbung und ohne Anmeldung.",
    },
}


# Popis obrázka Spotreby v páse aplikácie (Bing Site Scan 17. 12. 2026 hlási prázdne alt ako chýbajúce).
PANTRY_ALT = {
    "sk": "Spotreba v aplikácii Shoppie",
    "cs": "Spotřeba v aplikaci Shoppie",
    "en": "Pantry in the Shoppie app",
    "de": "Vorrat in der Shoppie-App",
}


def app_promo(lang, a, campaign, kind="general", food=None):
    """Malý pás s logom, jednou vetou a tlačidlom App Store (a = cesta ku koreňu webu, napr. "../../").
    kind="food" + food=názov potraviny: veta s potravinou a malý obrázok Spotreby namiesto loga."""
    text = PROMO[kind][lang].replace("{food}", e(food or ""))
    if kind == "food":
        img = f'<img class="promo-shot" src="{a}assets/img/{lang}/pantry-thumb.webp" alt="{PANTRY_ALT[lang]}" width="90" height="114" loading="lazy">'
    else:
        img = f'<img src="{a}assets/{LOGO}" alt="Shoppie" width="44" height="44" loading="lazy">'
    return f'\n<aside class="app-promo app-promo-{kind}">{img}<p>{text}</p>{badge(lang, a, campaign)}</aside>\n'


# Ponuka aplikácie podľa témy článku (audit 12. 12. 2026). Pole "promo" v JSON článku má prednosť.
PROMO_BY_ID = (
    ("receipt", r"blocek|uctenk|vratenie|reklam|zaruk"),
    ("recipe", r"recept|salat|raclette|pecenie|jedalnicek|kacica|silvest"),
    ("money", r"minie|usetrit|vydavk|zlav|shrinkfl|privatne|spotreba-rury|drogeria"),
)


def promo_kind(p):
    if p.get("promo") in PROMO:
        return p["promo"]
    for kind, rx in PROMO_BY_ID:
        if re.search(rx, p["id"]):
            return kind
    return "shelf" if "storage" in post_cats(p) else "general"


def insert_promo(body, html):
    """Vloží ponuku za prvú tabuľku; bez tabuľky za 3. odsek (len pri dlhšom texte)."""
    m = re.search(r"</table>\s*(?:</div>)?", body)
    if m:
        return body[:m.end()] + html + body[m.end():]
    ends = [m.end() for m in re.finditer(r"</p>", body)]
    if len(ends) >= 6:
        return body[:ends[2]] + html + body[ends[2]:]
    return body


def post_url(p, lang):
    return f"{SITE}/{lang}/blog/{p['langs'][lang]['slug']}.html"


def related_posts(p, lang, n=3):
    """„Mohlo by vás zaujímať“: najprv články z poľa "related" (voliteľné, zoznam id), potom podľa spoločných kategórií,
    potom najnovšie. Len zverejnené články v rovnakom jazyku."""
    pool = [o for o in PUB if o["id"] != p["id"] and lang in o["langs"]]
    mine = post_cats(p)
    want = p.get("related") or []
    order = {o["id"]: i for i, o in enumerate(pool)}  # PUB je zoradený od najnovšieho

    def score(o):
        if o["id"] in want:
            return (0, want.index(o["id"]))
        oc = post_cats(o)
        shared = len(set(mine) & set(oc)) + (1 if oc[0] == mine[0] else 0) + (1 if bool(o.get("food")) == bool(p.get("food")) else 0)
        return (1, -shared, order[o["id"]])
    return sorted(pool, key=score)[:n]


# Tlačidlo „Poslať rodine“ (2. 1. 2027) pod zhrnutím článkov a stránok trvanlivosti; klik rieši assets/consent.js.
SHARE = {"sk": ("Poslať rodine", "Odkaz je skopírovaný"), "cs": ("Poslat rodině", "Odkaz je zkopírovaný"),
         "en": ("Send to family", "Link copied"), "de": ("An die Familie senden", "Link kopiert")}


def share_button(lang):
    label, done = SHARE[lang]
    return (f'\n      <p class="share-row"><button type="button" class="share-btn" data-done="{done}">'
            '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3M7.5 7.5 12 3l4.5 4.5M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg>'
            f'<span>{label}</span></button><span class="share-status" role="status"></span></p>')


# Najnovšie články na úvodnej stránke (2. 1. 2027) – Google aj ľudia sa tak k novému článku dostanú priamo z úvodu.
LATEST = {"sk": ("Z blogu", "Najnovšie články", "Všetky články"), "cs": ("Z blogu", "Nejnovější články", "Všechny články"),
          "en": ("From the blog", "Latest articles", "All articles"), "de": ("Aus dem Blog", "Neueste Artikel", "Alle Artikel")}


def latest_html(lang, n=6):
    posts = [p for p in PUB if lang in p["langs"]][:n]
    if not posts:
        return ""
    eyebrow, h, more = LATEST[lang]
    cards = "".join(f"""
        <li class="card post-card">{thumb(p, lang, decorative=True).replace('src="../../', 'src="../')}
          <h3><a href="blog/{p['langs'][lang]['slug']}.html">{e(p['langs'][lang]['title'])}</a></h3>
          <p class="meta">{e(CATS[post_cats(p)[0]][lang])}</p>
        </li>""" for p in posts)
    return f"""
  <section class="latest post-related" aria-labelledby="latest-h">
    <div class="wrap">
      <p class="eyebrow">{eyebrow}</p>
      <h2 id="latest-h">{h}</h2>
      <ul class="post-list">{cards}
      </ul>
      <p class="features-more"><a href="blog/">{more} →</a></p>
    </div>
  </section>
  """


def cat_links(p, lang, cls="post-cats"):
    return (f'<p class="{cls}">' + " ".join(f'<a href="./#cat-{c}">{e(CATS[c][lang])}</a>' for c in post_cats(p)) + "</p>")


def build_article(p, lang):
    t = T[lang]
    L = p["langs"][lang]
    body, toc = add_heading_ids(L["body"])
    body = wrap_tables(body, lang)
    if "app" not in post_cats(p):  # články o aplikácii majú vlastné odkazy
        kind = promo_kind(p)
        body = insert_promo(body, app_promo(lang, "../../", f"blog-inline-{p['id']}-{lang}"[:40], kind))
    faq = L.get("faq") or []
    total_words = words(L["summary"]) + words(body) + sum(words(q["q"]) + words(q["a"]) for q in faq)
    minutes = max(1, round(total_words / 200))
    canonical = post_url(p, lang)
    alternates = {l: post_url(p, l) for l in post_langs(p)}
    updated = p.get("updated")
    ld = [{
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": L["title"],
        "description": L["description"],
        "inLanguage": lang,
        "datePublished": p["date"],
        "dateModified": updated or p["date"],
        "author": author_ld(lang),
        "publisher": publisher_ld(),
        "image": f"{SITE}/{post_image(p, lang).get('share') or post_image(p, lang)['file']}" if post_image(p, lang) else f"{SITE}/assets/og-{OG_LANG.get(lang, lang)}.png",
        "mainEntityOfPage": canonical,
        "keywords": ", ".join(L.get("keywords", [])),
        "articleSection": CATS[post_cats(p)[0]][lang],
        "wordCount": total_words,
    }, {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t["home"], "item": f"{SITE}/{lang}/"},
            {"@type": "ListItem", "position": 2, "name": t["blog"], "item": f"{SITE}/{lang}/blog/"},
            {"@type": "ListItem", "position": 3, "name": L["title"], "item": canonical},
        ],
    }]
    if faq:
        ld.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q["q"],
                            "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", q["a"])}}
                           for q in faq],
        })
    extra = "".join(jsonld(x) for x in ld)
    if p.get("draft"):
        extra += '  <meta name="robots" content="noindex">\n'
    else:
        # Google Discover shows large pictures only with this permission.
        extra += '  <meta name="robots" content="max-image-preview:large">\n'
    alt_rel = {l: f"../../{l}/blog/{p['langs'][l]['slug']}.html" for l in post_langs(p)}
    alt_rel.update({l: f"../../{l}/blog/" for l in LANGS if l not in alt_rel})  # jazyk bez prekladu → zoznam článkov
    toc_html = ""
    if len(toc) >= 3:
        lis = "".join(f'<li><a href="#{hid}">{e(txt)}</a></li>' for hid, txt in toc)
        toc_html = f'\n      <nav class="post-toc" aria-label="{t["toc"]}"><h2>{t["toc"]}</h2><ol>{lis}</ol></nav>'
    faq_html = ""
    if faq:
        items = "".join(
            f'\n        <details><summary>{e(q["q"])}</summary><div class="answer"><p>{q["a"]}</p></div></details>'
            for q in faq)
        faq_html = f'\n      <section class="post-faq" aria-labelledby="faq-h">\n        <h2 id="faq-h">{t["faq"]}</h2>\n        <div class="card faq">{items}\n        </div>\n      </section>'
    img = post_image(p, lang)
    og = hero = None
    if img:
        alt = L.get("image_alt", "")
        og = {"url": f"{SITE}/{img.get('share') or img['file']}", "w": img["width"], "h": img["height"], "alt": alt}
        srcs = [(img.get("thumb"), 640), (variant(img["file"], 960), 960), (variant(img["file"], 1100), 1100), (img["file"], img["width"])]
        srcset = ", ".join(f"../../{f} {w}w" for f, w in srcs if f)
        hero = (f'\n      <figure class="post-hero"><img src="../../{img["file"]}" srcset="{srcset}" '
                f'sizes="(max-width: 800px) calc(100vw - 40px), 720px" alt="{e(alt)}" '
                f'width="{img["width"]}" height="{img["height"]}" fetchpriority="high"></figure>')
    upd = (f' · {t["updated"]} <time datetime="{updated}">{fmt_date(updated, lang)}</time>' if updated else "")
    rel = related_posts(p, lang)
    rel_html = ""
    if rel:
        cards = "".join(
            f"""\n        <li class="card post-card">{thumb(o, lang)}
          <h3><a href="{o['langs'][lang]['slug']}.html">{e(o['langs'][lang]['title'])}</a></h3>
          <p class="meta">{e(CATS[post_cats(o)[0]][lang])}</p>
        </li>""" for o in rel)
        rel_html = (f'\n    <section class="post-related" aria-labelledby="rel-h">\n      <h2 id="rel-h">{T2[lang]["related"]}</h2>'
                    f'\n      <ul class="post-list">{cards}\n      </ul>\n    </section>')
    return head(lang, f'{L["title"]} – Shoppie', L["description"], canonical, alternates, "article", extra, og=og) + \
        header(lang, "blog", alt_rel, "../") + f"""
<main id="main" class="page post">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../">{t['home']}</a> › <a href="./">{t['blog']}</a></nav>
    <article>
      {cat_links(p, lang)}
      <h1>{e(L['title'])}</h1>
      <p class="meta">{author_html(lang)} · {t['published']} <time datetime="{p['date']}">{fmt_date(p['date'], lang)}</time>{upd} · {minutes} {t['read']}</p>{hero or ""}
      <aside class="post-summary" aria-label="{t['summary']}"><h2>{t['summary']}</h2><p>{L['summary']}</p></aside>{share_button(lang)}{toc_html}
      <div class="post-body">
{body}
      </div>{faq_html}{food_note(lang, "../", updated or p["date"]) if p.get("food") else ""}
      <aside class="post-cta">
        {cta_logo(lang)}
        <div><h2>{t['cta_h']}</h2><p>{t['cta_p']}</p></div>
        {badge(lang, '../../', 'blog-' + p['id'] + '-' + lang)}
      </aside>
    </article>{rel_html}
    <p class="post-back"><a href="./">← {t['back']}</a></p>
  </div>
</main>
""" + footer(lang, "../") + "\n</body>\n</html>\n"


def post_image(p, lang):
    """Obrázok článku: jazyková verzia (langs.<jazyk>.image, napr. grafiky z aplikácie) má prednosť pred spoločným."""
    return p["langs"][lang].get("image") or p.get("image")


def thumb(p, lang, i=99, decorative=False):
    """Náhľad na zozname blogu; prvé 2 (i = 0, 1) sú nad zlomom – bez lazy, prvý s fetchpriority="high"."""
    img = post_image(p, lang)
    if not img:
        return ""
    src = img.get("thumb") or img["file"]
    w, h = (640, round(640 * img["height"] / img["width"])) if img.get("thumb") else (img["width"], img["height"])
    alt = "" if decorative else e(p["langs"][lang].get("image_alt", ""))  # v „Mohlo by vás zaujímať“ stačí nadpis
    load = ' fetchpriority="high"' if i == 0 else "" if i == 1 else ' loading="lazy"'
    return f'\n          <img class="post-thumb" src="../../{src}" alt="{alt}" width="{w}" height="{h}"{load}>'


def build_index(posts, lang):
    t = T[lang]
    canonical = f"{SITE}/{lang}/blog/"
    alternates = {l: f"{SITE}/{l}/blog/" for l in LANGS}
    alt_rel = {l: f"../../{l}/blog/" for l in LANGS}
    cards = "".join(
        f"""<li class="card post-card" data-cat="{' '.join(post_cats(p))}">{thumb(p, lang, i)}
          <p class="meta"><time datetime="{p['date']}">{fmt_date(p['date'], lang)}</time> · <span class="post-cat">{e(CATS[post_cats(p)[0]][lang])}</span></p>
          <h2><a href="{p['langs'][lang]['slug']}.html">{e(p['langs'][lang]['title'])}</a></h2>
          <p>{e(p['langs'][lang]['description'])}</p>
          <span class="post-more" aria-hidden="true">{t['read_more']} →</span>
        </li>""" for i, p in enumerate(posts))
    ld = jsonld({
        "@context": "https://schema.org", "@type": "Blog", "name": t["blog_title"],
        "description": t["blog_desc"], "inLanguage": lang, "url": canonical,
        "blogPost": [{"@type": "BlogPosting", "headline": p["langs"][lang]["title"],
                      "datePublished": p["date"], "url": post_url(p, lang)} for p in posts],
    })
    # Filter tém bez JavaScriptu: odkaz #cat-<id> zvýrazní cieľ (:target) a CSS skryje ostatné články.
    counts = {c: sum(c in post_cats(p) for p in posts) for c in CATS}
    used = [c for c in CATS if counts[c]]
    cats_html = ""
    if len(used) > 1:
        targets = "".join(f'<span id="cat-{c}" class="cat-target"></span>' for c in ["all"] + used)
        chips = f'<li><a class="blog-cat blog-cat-all" href="#cat-all">{T2[lang]["all"]} <span class="blog-cat-n">{len(posts)}</span></a></li>' + "".join(
            f'<li><a class="blog-cat" data-cat="{c}" href="#cat-{c}">{e(CATS[c][lang])} <span class="blog-cat-n">{counts[c]}</span></a></li>'
            for c in used)
        cats_html = f'\n    {targets}\n    <nav class="blog-cats" aria-label="{T2[lang]["topics"]}"><ul>{chips}</ul></nav>'
    if not posts:
        ld += '  <meta name="robots" content="noindex">\n'
        alternates = {lang: canonical}
    else:
        alternates = {l: u for l, u in alternates.items() if l not in BLOG_EMPTY}
    return head(lang, t["blog_title"], t["blog_desc"], canonical, alternates, "website", ld) + \
        header(lang, "blog", alt_rel, "../") + f"""
<main id="main" class="page blog">
  <div class="wrap">
    <p class="eyebrow">{t['blog_eyebrow']}</p>
    <h1>{t['blog']}</h1>
    <p class="lead">{t['blog_lead']}</p>
    <div class="blog-search">
      <form class="search-form" role="search">{SEARCH_SVG}<input type="search" aria-label="{SEARCH[lang]}" enterkeyhint="search" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="80"></form>
      <p class="sr-status" role="status"></p>
      <div class="sr-box"></div>
    </div>{cats_html}
    <ul class="post-list">{cards}</ul>
    <p class="post-empty">{t['empty']}</p>
  </div>
</main>
""" + footer(lang, "../") + "\n</body>\n</html>\n"


def rfc822(d, t="08:00"):
    from email.utils import format_datetime
    y, m, dd = (int(x) for x in d.split("-"))
    hh, mm = (int(x) for x in t.split(":"))
    return format_datetime(datetime(y, m, dd, hh, mm, tzinfo=TZ))


def build_feed(posts, lang):
    t = T[lang]
    items = "".join(f"""
    <item>
      <title>{e(p['langs'][lang]['title'])}</title>
      <link>{post_url(p, lang)}</link>
      <guid isPermaLink="true">{post_url(p, lang)}</guid>
      <pubDate>{rfc822(p['date'], p['_time'])}</pubDate>
      <description>{e(p['langs'][lang]['description'])}</description>
    </item>""" for p in posts[:30])
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{e(t['blog_title'])}</title>
    <link>{SITE}/{lang}/blog/</link>
    <description>{e(t['blog_desc'])}</description>
    <language>{lang}</language>
    <atom:link href="{SITE}/{lang}/blog/feed.xml" rel="self" type="application/rss+xml"/>{items}
  </channel>
</rss>
"""


def file_date(rel):
    """Dátum posledného commitu súboru (RRRR-MM-DD); bez gitu alebo pre necommitnutý súbor dátum poslednej zmeny."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel],
                             cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        out = ""
    if out:
        return out
    f = ROOT / rel
    return date.fromtimestamp(f.stat().st_mtime).isoformat() if f.is_file() else None


LASTMOD_CACHE = ROOT / "_blog" / "lastmod.json"


def content_date(url, rel, fallback):
    """Audit 12. 12. 2026: dátum zmeny ručne písanej stránky len pri zmene obsahu (<main>), nie pri zmene
    hlavičky či päty – inak by Google prestal dátumom v sitemap veriť. Odtlačky sú v _blog/lastmod.json."""
    import hashlib, datetime
    try:
        cache = json.loads(LASTMOD_CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    txt = (ROOT / rel).read_text(encoding="utf-8")
    m = re.search(r"<main.*?</main>", txt, flags=re.S)
    h = hashlib.sha1((m.group(0) if m else txt).encode("utf-8")).hexdigest()[:16]
    old = cache.get(url)
    if old and old[0] == h:
        return old[1]
    d = fallback if not old else datetime.date.today().isoformat()
    cache[url] = [h, d]
    LASTMOD_CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True), encoding="utf-8")
    return d


def build_sitemap(posts, extra_groups=(), extra_lastmod=None):
    groups = [{l: f"{SITE}/{l}/" for l in LANGS}]
    for page in ("support", "privacy", "accessibility", "about", "legal", "shoppie-1-2", "podporte"):
        groups.append({l: f"{SITE}/{l}/{page}.html" for l in LANGS})
    groups.append({l: f"{SITE}/{l}/blog/" for l in LANGS if l not in BLOG_EMPTY})
    groups += list(extra_groups)
    lastmod = dict(extra_lastmod or {})
    for p in posts:
        g = {l: post_url(p, l) for l in post_langs(p)}
        groups.append(g)
        for u in g.values():
            lastmod[u] = p.get("updated") or p["date"]
    # ručne písané stránky: dátum posledného commitu; právne upozornenie: viditeľný dátum LEGAL_UPDATED
    for l in LANGS:
        lastmod.setdefault(f"{SITE}/{l}/legal.html", LEGAL_UPDATED)
        for name in STATIC_PAGES:
            u = f"{SITE}/{l}/" + ("" if name == "index.html" else name)
            if u not in lastmod:
                d = content_date(u, f"{l}/{name}", file_date(f"{l}/{name}"))
                if d:
                    lastmod[u] = d
    # zoznamy (…/blog/, …/funkcie/, …/navody/, …/nastroje/): najnovší dátum položky v nich
    for g in groups:
        for u in g.values():
            if u.endswith("/") and u not in lastmod and u.count("/") > 4:
                kids = [d for k, d in lastmod.items() if d and k.startswith(u) and k != u]
                if kids:
                    lastmod[u] = max(kids)
    out = []
    for g in groups:
        alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l, u in g.items())
        xd = g.get("en") or g.get("sk") or next(iter(g.values()))  # x-default = anglická verzia (rozhodnutie 10. 12. 2026)
        alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{xd}"/>'
        for u in g.values():
            lm = f"\n    <lastmod>{lastmod[u]}</lastmod>" if lastmod.get(u) else ""
            out.append(f"  <url>\n    <loc>{u}</loc>{lm}{alts}\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(out) + "\n</urlset>\n")


APP_STORE = "https://apps.apple.com/app/id6832107172"


def build_llms(posts, guides_mod, features_mod, tools_mod, foods_mod):
    """llms.txt (https://llmstxt.org) – stručný prehľad webu pre AI asistentov; generuje sa, aby sa nerozchádzal s webom."""
    en = f"{SITE}/en"

    def link(title, url, desc=""):
        return f"- [{title}]({url})" + (f": {desc}" if desc else "")

    out = ["# Shoppie", "",
           "> Shoppie is a free shopping list app for iPhone (iOS 26) with no ads and no sign-up. "
           "Version 1.2 was released on 10 December 2026; the app and this website are available in Slovak, Czech, "
           "English and German. Shoppie is not related to the Slovak online shop Shoppie.sk.", "",
           "## About Shoppie", "",
           link("About Shoppie", f"{en}/about.html", "who makes the app and why"),
           link("What's new in Shoppie 1.2", f"{en}/shoppie-1-2.html"),
           *(link(f"Home page ({T['en']['names'][l]})", f"{SITE}/{l}/") for l in LANGS),
           link("Shoppie on the App Store", APP_STORE), "",
           "## Features", "",
           link("All features", f"{en}/funkcie/")]
    out += [link(f["langs"]["en"]["name"], features_mod.url(f, "en"), f["langs"]["en"]["description"])
            for f in features_mod.load()]
    out += ["", "## Guides", "", link("All step-by-step guides", f"{en}/navody/")]
    out += [link(g["langs"]["en"]["title"], guides_mod.url(g, "en")) for g in guides_mod.load()]
    out += ["", "## Blog", ""]
    out += [link(f"Blog ({T['en']['names'][l]})", f"{SITE}/{l}/blog/") for l in LANGS if l not in BLOG_EMPTY]
    out += [link(p["langs"]["en"]["title"], post_url(p, "en")) for p in posts if "en" in p["langs"]][:30]
    fl = foods_mod.load()
    out += ["", "## Food shelf life", "",
            link("How long food lasts (all foods by category)", f"{en}/trvanlivost/"),
            link("How long does food last (table of foods)", f"{en}/nastroje/{foods_mod.TOOL['en']}")]
    out += [link(f["langs"]["en"]["title"], foods_mod.url(f, "en")) for f in fl]
    out += ["", "## Tools", "", link("All free tools", f"{en}/nastroje/")]
    out += [link(t["langs"]["en"]["name"], tools_mod.url(t, "en"), t["langs"]["en"]["description"])
            for t in tools_mod.load()]
    out += ["", "## Basket Index", "",
            link("Shoppie Basket Index", f"{en}/index-kosika/",
                 "monthly cost of a weekly shop of 25 basic foods in Slovakia and Czechia, from official prices"),
            "", "## Support and privacy", "",
            link("Support and FAQ", f"{en}/support.html"),
            link("Privacy", f"{en}/privacy.html"),
            link("Accessibility", f"{en}/accessibility.html"),
            link("Legal notice", f"{en}/legal.html"),
            f"- Contact: {EMAIL}", ""]
    return "\n".join(out)


# Stránky s odkazom z App Store / App Store Connect – bez odkazu na podporu kávou (pravidlá Apple 3.1.1/3.1.3)
APPSTORE_PAGES = ("support.html", "accessibility.html", "privacy.html", "index.html")  # index = Marketing URL v App Store Connect (16. 12. 2026)
STATIC_PAGES = ("index.html", "support.html", "privacy.html", "accessibility.html", "about.html", "shoppie-1-2.html", "podporte.html")


def sync_static_blog_links():
    """Ručne písané stránky (úvod, podpora…) majú odkaz Blog medzi značkami <!--blog-->…<!--/blog--> (menu)
    a <!--blogf-->…<!--/blogf--> (päta). V jazyku bez článkov (BLOG_EMPTY) sa odkaz skryje, po prvom článku sa sám objaví."""
    for lang in LANGS:
        on = lang not in BLOG_EMPTY
        link = f'<a href="blog/">{T[lang]["blog"]}</a>'
        for name in STATIC_PAGES:
            f = ROOT / lang / name
            if not f.is_file():
                continue
            s = f.read_text(encoding="utf-8")
            new = re.sub(r"<!--blog-->.*?<!--/blog-->", f"<!--blog-->{link if on else ''}<!--/blog-->", s, flags=re.S)
            new = re.sub(r"<!--blogf-->.*?<!--/blogf-->", f"<!--blogf-->{chr(10) + '      ' + link + ' ·' if on else ''}<!--/blogf-->", new, flags=re.S)
            if name == "index.html":
                new = re.sub(r"<!--latest-->.*?<!--/latest-->", lambda m: f"<!--latest-->{latest_html(lang)}<!--/latest-->", new, flags=re.S)
            if new != s:
                f.write_text(new, encoding="utf-8")


def sync_static_header_footer():
    """Ručne písané stránky (úvod, podpora, súkromie…) dostanú rovnakú hlavičku a pätu ako generované stránky."""
    cur = {"index.html": "home", "support.html": "support"}
    for lang in LANGS:
        for name in STATIC_PAGES:
            f = ROOT / lang / name
            if not f.is_file():
                continue
            s = f.read_text(encoding="utf-8")
            page = "" if name == "index.html" else name
            alt = {l: f"../{l}/{page}" for l in LANGS}
            new = re.sub(r'<a class="skip" href="#main">.*?</header>', lambda m: header(lang, cur.get(name, ""), alt, ""), s, count=1, flags=re.S)
            new = re.sub(r'<footer class="site-footer">.*?</footer>', lambda m: footer(lang, ""), new, count=1, flags=re.S)
            if "assets/search.js" not in new:
                new = new.replace('  <script src="../assets/consent.js" defer></script>\n',
                                  '  <script src="../assets/consent.js" defer></script>\n  <script src="../assets/search.js" defer></script>\n', 1)
            if name in APPSTORE_PAGES:
                # Stránky, na ktoré odkazuje App Store (podpora, prístupnosť, súkromie) – žiadny odkaz na príspevky
                # (pravidlá Apple 3.1.1/3.1.3: recenzent by to mohol brať ako odkaz na platbu mimo App Store)
                new = re.sub(r'<li><a href="podporte\.html">[^<]*</a></li>', "", new)
            if new != s:
                f.write_text(new, encoding="utf-8")


def main():
    posts = load_posts()
    pub = visible(posts)
    PUB[:] = pub
    BLOG_EMPTY.clear()
    BLOG_EMPTY.update(l for l in LANGS if not any(l in p["langs"] for p in pub))
    for lang in LANGS:
        d = ROOT / lang / "blog"
        d.mkdir(parents=True, exist_ok=True)
        keep = {"index.html", "feed.xml"}
        mine = [p for p in posts if lang in p["langs"] and (p in pub or p.get("draft"))]
        for p in mine:
            keep.add(p["langs"][lang]["slug"] + ".html")
            (d / f"{p['langs'][lang]['slug']}.html").write_text(build_article(p, lang), encoding="utf-8")
        # odstráni stránky článkov, ktoré už nemajú zdrojový súbor
        for f in d.glob("*.html"):
            if f.name not in keep:
                f.unlink()
        lpub = [p for p in pub if lang in p["langs"]]
        (d / "index.html").write_text(build_index(lpub, lang), encoding="utf-8")
        (d / "feed.xml").write_text(build_feed(lpub, lang), encoding="utf-8")
    for lang in LANGS:
        (ROOT / lang / "legal.html").write_text(build_legal(lang), encoding="utf-8")
    sync_static_blog_links()
    sync_static_header_footer()
    import guides
    g_groups, g_lastmod = guides.build_all()
    import features
    f_groups, f_lastmod = features.build_all(guides.load())
    import tools
    t_groups, t_lastmod = tools.build_all()
    import foods
    fd_groups, fd_lastmod = foods.build_all()
    import kosik
    k_groups, k_lastmod = kosik.build_all()
    g_groups = f_groups + t_groups + fd_groups + k_groups + g_groups
    g_lastmod = {**g_lastmod, **f_lastmod, **t_lastmod, **fd_lastmod, **k_lastmod}
    (ROOT / "sitemap.xml").write_text(build_sitemap(pub, g_groups, g_lastmod), encoding="utf-8")
    (ROOT / "llms.txt").write_text(build_llms(pub, guides, features, tools, foods), encoding="utf-8")
    import search_index
    search_index.build_all()  # musí byť posledné – číta hotové stránky
    drafts = [p["id"] for p in posts if p.get("draft")]
    print(f"Hotovo: {len(pub)} zverejnených článkov" + (f", koncepty: {', '.join(drafts)}" if drafts else ""))


if __name__ == "__main__":
    sys.modules["build"] = sys.modules[__name__]  # guides, features… robia „import build“ – nech zdieľajú BLOG_EMPTY
    main()
