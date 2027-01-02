"""Index košíka Shoppie – generuje {sk,cs,en,de}/index-kosika/index.html z _kosik/data.json.

Údaje pripraví _blog/kosik_data.py (raz mesačne, po zverejnení cien ŠÚ SR okolo 26. dňa nasledujúceho mesiaca).
Volá ho _blog/build.py.
"""
import json

import build as b
from kosik_data import NAMES_DE

DATA = b.ROOT / "_kosik" / "data.json"
e = b.e
MONTHS = {
    "sk": ["január", "február", "marec", "apríl", "máj", "jún", "júl", "august", "september", "október", "november", "december"],
    "cs": ["leden", "únor", "březen", "duben", "květen", "červen", "červenec", "srpen", "září", "říjen", "listopad", "prosinec"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
}
MONTHS_IN = {  # „v októbri 2026“
    "sk": ["januári", "februári", "marci", "apríli", "máji", "júni", "júli", "auguste", "septembri", "októbri", "novembri", "decembri"],
    "cs": ["lednu", "únoru", "březnu", "dubnu", "květnu", "červnu", "červenci", "srpnu", "září", "říjnu", "listopadu", "prosinci"],
    "en": MONTHS["en"],
    "de": MONTHS["de"],
}
NOTE = {  # krátka poznámka pod grafom (2. 1. 2027)
    "sk": ("Porovnanie krajín je len orientačné, výrobky aj metodika úradov sa môžu líšiť.", "Viac v metodike"),
    "cs": ("Srovnání zemí je jen orientační, výrobky i metodika úřadů se mohou lišit.", "Více v metodice"),
    "en": ("The country comparison is only a rough guide, as products and methods can differ.", "More on the method"),
    "de": ("Der Ländervergleich ist nur ein grober Richtwert, da sich Produkte und Methoden unterscheiden können.", "Mehr zur Methode"),
}
UNIT_DE = {"ks": "Stk.", "×10 ks": "× 10 Stk."}

T = {
    "sk": dict(
        title="Index košíka Shoppie – koľko stojí týždenný nákup", h1="Index košíka Shoppie",
        desc="Koľko stojí týždenný nákup 25 základných potravín pre 4-člennú domácnosť na Slovensku a v Česku. Mesačne z oficiálnych cien ŠÚ SR a ČSÚ.",
        lead="Koľko stojí týždenný nákup 25 základných potravín pre 4-člennú domácnosť? Každý mesiac to počítame z oficiálnych priemerných cien Štatistického úradu SR a Českého statistického úradu.",
        big_sk="Na Slovensku stál košík v {m}", big_cz="V Česku stál košík v {m}",
        mom="oproti predošlému mesiacu", yoy="oproti rovnakému mesiacu minulý rok",
        chart="Vývoj ceny košíka (v eurách)", chart_desc="Graf mesačnej ceny košíka na Slovensku a v Česku od januára 2023.",
        sk_l="Slovensko", cz_l="Česko (prepočet na €)",
        items="Čo je v košíku a ako sa zmenili ceny", item="Potravina", qty="Množstvo za týždeň",
        p_sk="Cena SK", p_cz="Cena CZ", yoy_h="za rok",
        up="Najviac zdraželo na Slovensku", down="Najviac zlacnelo na Slovensku",
        method="Ako index počítame",
        method_html="<p>Košík tvorí 25 bežných potravín v množstvách, ktoré zodpovedajú približne jednému týždňovému nákupu 4-člennej domácnosti (2 dospelí a 2 deti). Zloženie a množstvá sme určili sami, aby sa ceny dali sledovať v čase. Nejde o oficiálnu štatistiku ani o index spotrebiteľských cien.</p><p>Ceny sú mesačné priemerné spotrebiteľské ceny, ktoré zisťujú štatistické úrady v obchodoch po celej krajine. Pri potravinách, ktoré úrad uvádza za balenie (napríklad maslo za 250 g), cenu prepočítavame na kilogram. Slovenské a české položky sa môžu mierne líšiť (napríklad chlieb obyčajný a chléb kmínový), porovnanie krajín je preto orientačné. České ceny prepočítavame na eurá mesačným priemerným kurzom ECB.</p><p><strong>Porovnanie Slovenska a Česka berte len orientačne.</strong> Priemerné ceny v oboch krajinách dnes vychádzajú z pokladničných údajov obchodov, teda zo skutočne zaplatených cien vrátane zliav. Česko na ne prešlo v januári 2026 a spätne ich doplnilo za rok 2025. Staršie české ceny v našom grafe môžu pochádzať z iného zisťovania, preto medzi rokmi 2024 a 2025 môže byť zlom, ktorý nespôsobili obchody. Spôsob zberu cien nie je v EÚ jednotný a <a href=\"https://mfsr.sk/files/archiv/91/Aanalyza-cenoveho-vyvoja-vybranych-potravin-12-2026.pdf\">na vplyv rozdielnej metodiky upozorňuje aj Ministerstvo financií SR</a>. Rozdiel medzi košíkmi preto neznamená, že rovnaký nákup je v Česku presne o toľko lacnejší.</p><p>Index aktualizujeme raz mesačne, keď Štatistický úrad SR zverejní ceny za predošlý mesiac (zvyčajne koncom nasledujúceho mesiaca).</p>",
        sources="Zdroje údajov",
        media="Pre médiá", media_html="<p>Údaje môžete voľne použiť s uvedením zdroja: <strong>Index košíka Shoppie (shoppieapp.eu)</strong> a zdroja cien (Štatistický úrad SR, Český statistický úřad). Celý časový rad si môžete <a href=\"{csv}\">stiahnuť vo formáte CSV</a>. Otázky posielajte na <a href=\"mailto:{mail}\">{mail}</a>.</p>",
        faq_h="Časté otázky", updated="Údaje za", next="Ďalšia aktualizácia koncom nasledujúceho mesiaca.",
        faq=[("Koľko stojí týždenný nákup pre 4-člennú rodinu?", "Podľa Indexu košíka Shoppie stál v {m} týždenný nákup 25 základných potravín pre 4-člennú domácnosť na Slovensku {sk} a v Česku {cz}. Skutočný nákup závisí od toho, čo a kde nakupujete."),
             ("Odkiaľ sú ceny?", "Z oficiálnych priemerných spotrebiteľských cien, ktoré každý mesiac zverejňuje Štatistický úrad SR a Český statistický úřad. Ide o priemery za celú krajinu, nie o ceny z letákov jednotlivých obchodov. Vychádzajú z pokladničných údajov (v Česku od roku 2025), takže sa v nich prejavia aj zľavy."),
             ("Je Index košíka to isté ako inflácia?", "Nie. Inflácia (index spotrebiteľských cien) sleduje stovky položiek s váhami podľa výdavkov domácností. Náš index sleduje jeden konkrétny košík 25 potravín, aby bolo vidieť, koľko stojí bežný týždenný nákup."),
             ("Prečo je nákup v Česku lacnejší?", "Pri prepočte kurzom ECB vychádza český košík lacnejší, hlavne pri mäse, mliečnych výrobkoch a pečive. Výrobky aj metodika úradov sa však v oboch krajinách môžu líšiť, porovnanie je preto len orientačné.")]),
    "cs": dict(
        title="Index košíku Shoppie – kolik stojí týdenní nákup", h1="Index košíku Shoppie",
        desc="Kolik stojí týdenní nákup 25 základních potravin pro čtyřčlennou domácnost v Česku a na Slovensku. Měsíčně z oficiálních cen ČSÚ a ŠÚ SR.",
        lead="Kolik stojí týdenní nákup 25 základních potravin pro čtyřčlennou domácnost? Každý měsíc to počítáme z oficiálních průměrných cen Českého statistického úřadu a Statistického úřadu SR.",
        big_sk="Na Slovensku stál košík v {m}", big_cz="V Česku stál košík v {m}",
        mom="oproti předchozímu měsíci", yoy="oproti stejnému měsíci loni",
        chart="Vývoj ceny košíku (v eurech)", chart_desc="Graf měsíční ceny košíku v Česku a na Slovensku od ledna 2023.",
        sk_l="Slovensko", cz_l="Česko (přepočet na €)",
        items="Co je v košíku a jak se změnily ceny", item="Potravina", qty="Množství za týden",
        p_sk="Cena SK", p_cz="Cena CZ", yoy_h="za rok",
        up="Nejvíc zdražilo v Česku", down="Nejvíc zlevnilo v Česku",
        method="Jak index počítáme",
        method_html="<p>Košík tvoří 25 běžných potravin v množstvích, která odpovídají přibližně jednomu týdennímu nákupu čtyřčlenné domácnosti (2 dospělí a 2 děti). Složení a množství jsme určili sami, aby se ceny daly sledovat v čase. Nejde o oficiální statistiku ČSÚ ani o index spotřebitelských cen, jde o odvozený údaj.</p><p>Ceny jsou měsíční průměrné spotřebitelské ceny, které zjišťují statistické úřady v obchodech po celé zemi. U potravin, které úřad uvádí za balení (například slovenské máslo za 250 g), cenu přepočítáváme na kilogram. České a slovenské položky se mohou mírně lišit (například chléb kmínový a obyčejný), srovnání zemí je proto orientační. České ceny přepočítáváme na eura měsíčním průměrným kurzem ECB.</p><p><strong>Srovnání Česka a Slovenska berte jen orientačně.</strong> Průměrné ceny v obou zemích dnes vycházejí z pokladních dat obchodů, tedy ze skutečně zaplacených cen včetně slev. Česko na ně přešlo v lednu 2026 a zpětně je doplnilo za rok 2025. Starší české ceny v našem grafu mohou pocházet z jiného zjišťování, proto mezi roky 2024 a 2025 může být zlom, který nezpůsobily obchody. Způsob sběru cen není v EU jednotný a <a href=\"https://mfsr.sk/files/archiv/91/Aanalyza-cenoveho-vyvoja-vybranych-potravin-12-2026.pdf\">na vliv rozdílné metodiky upozorňuje i slovenské ministerstvo financí</a>. Rozdíl mezi košíky proto neznamená, že stejný nákup je v Česku přesně o tolik levnější.</p><p>Index aktualizujeme jednou měsíčně, když statistické úřady zveřejní ceny za předchozí měsíc.</p>",
        sources="Zdroje údajů",
        media="Pro média", media_html="<p>Údaje můžete volně použít s uvedením zdroje: <strong>Index košíku Shoppie (shoppieapp.eu)</strong> a zdroje cen (Český statistický úřad, Statistický úřad SR). Celou časovou řadu si můžete <a href=\"{csv}\">stáhnout ve formátu CSV</a>. Dotazy posílejte na <a href=\"mailto:{mail}\">{mail}</a>.</p>",
        faq_h="Časté otázky", updated="Údaje za", next="Další aktualizace koncem následujícího měsíce.",
        faq=[("Kolik stojí týdenní nákup pro čtyřčlennou rodinu?", "Podle Indexu košíku Shoppie stál v {m} týdenní nákup 25 základních potravin pro čtyřčlennou domácnost v Česku {cz} a na Slovensku {sk}. Skutečný nákup záleží na tom, co a kde nakupujete."),
             ("Odkud jsou ceny?", "Z oficiálních průměrných spotřebitelských cen, které každý měsíc zveřejňuje Český statistický úřad a Statistický úřad SR. Jde o průměry za celou zemi, ne o ceny z letáků jednotlivých obchodů. Vycházejí z pokladních dat (v Česku od roku 2025), takže se v nich projeví i slevy."),
             ("Je Index košíku totéž co inflace?", "Ne. Inflace (index spotřebitelských cen) sleduje stovky položek s vahami podle výdajů domácností. Náš index sleduje jeden konkrétní košík 25 potravin, aby bylo vidět, kolik stojí běžný týdenní nákup."),
             ("Proč je nákup v Česku levnější?", "Při přepočtu kurzem ECB vychází český košík levněji, hlavně u masa, mléčných výrobků a pečiva. Výrobky i metodika úřadů se však v obou zemích mohou lišit, srovnání je proto jen orientační.")]),
    "en": dict(
        title="Shoppie Basket Index – the cost of a weekly food shop", h1="Shoppie Basket Index",
        desc="What a weekly shop of 25 basic foods for a family of four costs in Slovakia and Czechia. Updated monthly from official national statistics.",
        lead="What does a weekly shop of 25 basic foods for a family of four cost? Every month we calculate it from official average prices published by the statistical offices of Slovakia and Czechia.",
        big_sk="In Slovakia the basket cost in {m}", big_cz="In Czechia the basket cost in {m}",
        mom="on the previous month", yoy="on the same month last year",
        chart="Basket price over time (in euros)", chart_desc="Chart of the monthly basket price in Slovakia and Czechia since January 2023.",
        sk_l="Slovakia", cz_l="Czechia (converted to €)",
        items="What is in the basket and how prices changed", item="Food", qty="Weekly amount",
        p_sk="Price SK", p_cz="Price CZ", yoy_h="year on year",
        up="Biggest price rises in Slovakia", down="Biggest price falls in Slovakia",
        method="How we calculate the index",
        method_html="<p>The basket holds 25 everyday foods in amounts roughly matching one weekly shop for a family of four (two adults, two children). We chose the items and amounts ourselves so prices can be tracked over time. It is not official statistics and not a consumer price index.</p><p>Prices are monthly average consumer prices collected by the statistical offices in shops across each country. Where an office gives a pack price (such as butter per 250 g), we convert it to a price per kilogram. Slovak and Czech items can differ slightly (for example plain and caraway bread), so the country comparison is indicative. Czech prices are converted to euros at the ECB monthly average rate.</p><p><strong>Treat the comparison between Slovakia and Czechia as a rough guide.</strong> Average prices in both countries now come from shops’ checkout data, meaning prices people actually paid, including discounts. Czechia switched in January 2026 and added the data back to 2025. Older Czech prices in our chart may come from a different survey, so there may be a break between 2024 and 2025 that shops did not cause. Price collection is not uniform across the EU, and <a href=\"https://mfsr.sk/files/archiv/91/Aanalyza-cenoveho-vyvoja-vybranych-potravin-12-2026.pdf\">the Slovak Ministry of Finance also points out the effect of this</a>. The gap between the baskets does not mean the same shop is cheaper in Czechia by exactly that much.</p><p>We update the index once a month, after the Slovak statistical office publishes prices for the previous month (usually at the end of the following month).</p>",
        sources="Data sources",
        media="For journalists", media_html="<p>You are welcome to use the data, crediting <strong>Shoppie Basket Index (shoppieapp.eu)</strong> and the price sources (Statistical Office of the Slovak Republic, Czech Statistical Office). <a href=\"{csv}\">Download the full time series as CSV</a>. Questions: <a href=\"mailto:{mail}\">{mail}</a>.</p>",
        faq_h="Frequently asked questions", updated="Data for", next="Next update at the end of the following month.",
        faq=[("How much does a weekly food shop for a family of four cost?", "According to the Shoppie Basket Index, a weekly shop of 25 basic foods for a family of four cost {sk} in Slovakia and {cz} in Czechia in {m}. Your own shop depends on what and where you buy."),
             ("Where do the prices come from?", "From official average consumer prices published monthly by the Statistical Office of the Slovak Republic and the Czech Statistical Office. They are national averages, not prices from individual shops’ flyers. They come from checkout data (in Czechia since 2025), so they do reflect discounts."),
             ("Is the Basket Index the same as inflation?", "No. Inflation (the consumer price index) tracks hundreds of items weighted by household spending. Our index tracks one fixed basket of 25 foods to show what an ordinary weekly shop costs."),
             ("Why is the shop cheaper in Czechia?", "Converted at the ECB rate, the Czech basket comes out cheaper, mainly for meat, dairy and bread. But both the products and the offices’ methods can differ between the two countries, so the comparison is only a rough guide.")]),
    "de": dict(
        title="Shoppie Warenkorb-Index – was ein Wocheneinkauf kostet", h1="Shoppie Warenkorb-Index",
        desc="Was ein Wocheneinkauf mit 25 Grundnahrungsmitteln für vier Personen in der Slowakei und in Tschechien kostet. Monatlich aus amtlichen Preisen.",
        lead="Was kostet ein Wocheneinkauf mit 25 Grundnahrungsmitteln für einen Vier-Personen-Haushalt? Jeden Monat berechnen wir es aus den amtlichen Durchschnittspreisen der Statistikämter der Slowakei und Tschechiens. Daten für Deutschland und Österreich enthält der Index nicht.",
        big_sk="In der Slowakei kostete der Warenkorb im {m}", big_cz="In Tschechien kostete der Warenkorb im {m}",
        mom="zum Vormonat", yoy="zum Vorjahresmonat",
        chart="Preis des Warenkorbs im Zeitverlauf (in Euro)", chart_desc="Diagramm des monatlichen Warenkorbpreises in der Slowakei und in Tschechien seit Januar 2023.",
        sk_l="Slowakei", cz_l="Tschechien (umgerechnet in €)",
        items="Was im Warenkorb ist und wie sich die Preise verändert haben", item="Lebensmittel", qty="Menge pro Woche",
        p_sk="Preis SK", p_cz="Preis CZ", yoy_h="zum Vorjahr",
        up="Stärkste Preisanstiege in der Slowakei", down="Stärkste Preisrückgänge in der Slowakei",
        method="So berechnen wir den Index",
        method_html="<p>Der Warenkorb besteht aus 25 alltäglichen Lebensmitteln in Mengen, die ungefähr einem Wocheneinkauf eines Vier-Personen-Haushalts (zwei Erwachsene, zwei Kinder) entsprechen. Auswahl und Mengen haben wir selbst festgelegt, damit sich die Preise über die Zeit verfolgen lassen. Es handelt sich weder um eine amtliche Statistik noch um einen Verbraucherpreisindex.</p><p>Die Preise sind monatliche durchschnittliche Verbraucherpreise, die die Statistikämter in Geschäften im ganzen Land erheben. Wenn ein Amt einen Packungspreis angibt (zum Beispiel Butter je 250 g), rechnen wir ihn auf ein Kilogramm um. Slowakische und tschechische Produkte können sich leicht unterscheiden (zum Beispiel einfaches Brot und Kümmelbrot), der Ländervergleich ist daher nur ein Richtwert. Tschechische Preise rechnen wir mit dem monatlichen Durchschnittskurs der EZB in Euro um.</p><p><strong>Der Vergleich zwischen der Slowakei und Tschechien ist nur ein grober Richtwert.</strong> Die Durchschnittspreise beider Länder beruhen heute auf Kassendaten der Geschäfte, also auf tatsächlich bezahlten Preisen einschließlich Rabatten. Tschechien hat im Januar 2026 umgestellt und die Daten rückwirkend für 2025 ergänzt. Ältere tschechische Preise in unserem Diagramm können aus einer anderen Erhebung stammen, zwischen 2024 und 2025 ist daher ein Bruch möglich, der nicht an den Geschäften liegt. Die Preiserhebung ist in der EU nicht einheitlich, <a href=\"https://mfsr.sk/files/archiv/91/Aanalyza-cenoveho-vyvoja-vybranych-potravin-12-2026.pdf\">darauf weist auch das slowakische Finanzministerium hin</a>. Der Unterschied zwischen den Warenkörben bedeutet nicht, dass derselbe Einkauf in Tschechien genau um diesen Betrag günstiger ist.</p><p>Wir aktualisieren den Index einmal im Monat, sobald das slowakische Statistikamt die Preise für den Vormonat veröffentlicht (meist Ende des Folgemonats).</p>",
        sources="Datenquellen",
        media="Für Medien", media_html="<p>Sie dürfen die Daten gern verwenden, wenn Sie die Quelle nennen: <strong>Shoppie Warenkorb-Index (shoppieapp.eu)</strong> sowie die Preisquellen (Statistisches Amt der Slowakischen Republik, Tschechisches Statistikamt). <a href=\"{csv}\">Die gesamte Zeitreihe als CSV herunterladen</a>. Fragen an <a href=\"mailto:{mail}\">{mail}</a>.</p>",
        faq_h="Häufige Fragen", updated="Daten für", next="Nächste Aktualisierung Ende des Folgemonats.",
        faq=[("Was kostet ein Wocheneinkauf für eine vierköpfige Familie in der Slowakei und in Tschechien?", "Laut Shoppie Warenkorb-Index kostete ein Wocheneinkauf mit 25 Grundnahrungsmitteln für einen Vier-Personen-Haushalt im {m} in der Slowakei {sk} und in Tschechien {cz}. Ihr eigener Einkauf hängt davon ab, was und wo Sie einkaufen."),
             ("Woher stammen die Preise?", "Aus den amtlichen durchschnittlichen Verbraucherpreisen, die das Statistische Amt der Slowakischen Republik und das Tschechische Statistikamt jeden Monat veröffentlichen. Es sind landesweite Durchschnittswerte, keine Preise aus Prospekten einzelner Geschäfte. Sie stammen aus Kassendaten (in Tschechien seit 2025), Rabatte sind darin also enthalten."),
             ("Ist der Warenkorb-Index dasselbe wie die Inflation?", "Nein. Die Inflation (der Verbraucherpreisindex) erfasst Hunderte von Waren und Dienstleistungen, gewichtet nach den Ausgaben der Haushalte. Unser Index verfolgt einen festen Warenkorb mit 25 Lebensmitteln, um zu zeigen, was ein gewöhnlicher Wocheneinkauf kostet."),
             ("Gibt es den Index auch für Deutschland oder Österreich?", "Nein, derzeit nicht. Der Index beruht auf den Preisdaten der Statistikämter der Slowakei und Tschechiens.")]),
}

SOURCES = [
    ("Štatistický úrad SR, STATdata: sp1828ms – Priemerné spotrebiteľské ceny vybraných výrobkov", "https://statdata.statistics.sk/public/ui/dc/"),
    ("Český statistický úřad, DataStat: CEN0101N a CEN0101D – Průměrné spotřebitelské ceny vybraných druhů zboží", "https://data.csu.gov.cz/datastat/info/SADA/CEN0101N"),
    ("Ministerstvo financií SR: Analýza cenového vývoja vybraných potravín (12/2026)", "https://mfsr.sk/files/archiv/91/Aanalyza-cenoveho-vyvoja-vybranych-potravin-12-2026.pdf"),
    ("ČSÚ: Změny v cenové statistice od ledna 2026", "https://csu.gov.cz/zmeny-v-cenove-statistice-od-ledna-2026"),
    ("Podmínky pro využívání statistických údajů ČSÚ (CC BY 4.0)", "https://csu.gov.cz/podminky_pro_vyuzivani_a_dalsi_zverejnovani_statistickych_udaju_csu"),
    ({"sk": "ECB: mesačný priemerný kurz CZK/EUR", "cs": "ECB: měsíční průměrný kurz CZK/EUR",
      "en": "ECB: monthly average CZK/EUR exchange rate", "de": "EZB: monatlicher Durchschnittskurs CZK/EUR"},
     "https://data.ecb.europa.eu/data/datasets/EXR/EXR.M.CZK.EUR.SP00.A"),
]


def num(x, lang, d=2):
    if x is None:
        return "–"
    s = f"{x:,.{d}f}"
    return s if lang == "en" else s.replace(",", " ").replace(".", ",")


def eur(x, lang):
    return f"€{num(x, lang)}" if lang == "en" else f"{num(x, lang)} €"


def czk(x, lang):
    return f"CZK {num(x, lang)}" if lang == "en" else f"{num(x, lang)} Kč"


def pct(x, lang):
    if x is None:
        return "–"
    s = ("+" if x > 0 else "−" if x < 0 else "") + num(abs(x), lang, 1)
    return s + ("%" if lang == "en" else " %")


def month(m, lang, inflected=False):
    y, mo = map(int, m.split("-"))
    return f"{(MONTHS_IN if inflected else MONTHS)[lang][mo - 1]} {y}"


def _svg(pts, lang, t, w, h, pl, pr, pt, pb, step, cls, ticks_every=1):
    """Jeden graf. Na mobile sa ukazuje užšia verzia (väčšie písmo v pomere k šírke), na počítači široká."""
    lo = min(min(p["sk"], p["cz_eur"]) for p in pts)
    hi = max(max(p["sk"], p["cz_eur"]) for p in pts)
    lo, hi = (int(lo // step) * step), (int(hi // step) * step + step)
    xs = lambda i: pl + i * (w - pl - pr) / (len(pts) - 1)
    ys = lambda v: pt + (hi - v) * (h - pt - pb) / (hi - lo)
    grid = ""
    for v in range(lo, hi + 1, step):
        grid += f'<line x1="{pl}" x2="{w - pr}" y1="{ys(v):.1f}" y2="{ys(v):.1f}" class="kg-grid"/><text x="{pl - 6}" y="{ys(v) + 4:.1f}" class="kg-ax" text-anchor="end">{v}</text>'
    labels = ""
    years = [i for i, p in enumerate(pts) if p["month"].endswith("-01")]
    for k, i in enumerate(years):
        if k % ticks_every == 0:
            labels += f'<text x="{xs(i):.1f}" y="{h - 10}" class="kg-ax" text-anchor="middle">{pts[i]["month"][:4]}</text>'
    line = lambda k: " ".join(f"{xs(i):.1f},{ys(p[k]):.1f}" for i, p in enumerate(pts))
    last = len(pts) - 1
    a, c = pts[last]["sk"], pts[last]["cz_eur"]
    # hodnoty pri poslednom bode (zaokrúhlené eurá), menšia hodnota pod, väčšia nad čiarou
    ya, yc = ys(a) + (-9 if a >= c else 18), ys(c) + (-9 if c > a else 18)
    money = lambda x: f"€{round(x)}" if lang == "en" else f"{round(x)} €"
    vals = (f'<text x="{xs(last):.1f}" y="{ya:.1f}" class="kg-val kg-val-sk" text-anchor="end">{money(a)}</text>'
            f'<text x="{xs(last):.1f}" y="{yc:.1f}" class="kg-val kg-val-cz" text-anchor="end">{money(c)}</text>')
    return f"""<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(t['chart_desc'])}">
        {grid}{labels}
        <polyline points="{line('sk')}" class="kg-sk"/>
        <polyline points="{line('cz_eur')}" class="kg-cz"/>
        <circle cx="{xs(last):.1f}" cy="{ys(a):.1f}" r="4" class="kg-sk-dot"/>
        <circle cx="{xs(last):.1f}" cy="{ys(c):.1f}" r="4" class="kg-cz-dot"/>
        {vals}
      </svg>"""


def chart(series, lang, t):
    pts = [s for s in series if s.get("sk") and s.get("cz_eur")]
    if len(pts) < 2:
        return ""
    wide = _svg(pts, lang, t, 720, 300, 46, 16, 22, 34, 5, "kg-wide")
    narrow = _svg(pts, lang, t, 360, 260, 34, 10, 22, 30, 10, "kg-narrow")
    return f"""<figure class="kosik-chart">
      <figcaption>{t['chart']}</figcaption>
      {wide}
      {narrow}
      <p class="kosik-legend"><span class="kg-key kg-key-sk"></span>{t['sk_l']} <span class="kg-key kg-key-cz"></span>{t['cz_l']}</p>
    </figure>"""


def iname(i, lang):
    return i["name"].get(lang) or (NAMES_DE.get(i["id"]) if lang == "de" else None) or i["name"]["en"]


def build_page(d, lang):
    t = T[lang]
    canonical = f"{b.SITE}/{lang}/index-kosika/"
    alternates = {l: f"{b.SITE}/{l}/index-kosika/" for l in b.LANGS}
    alt_rel = {l: f"../../{l}/index-kosika/" for l in b.LANGS}
    m_in = month(d["month"], lang, True)
    csv_url = "../../assets/kosik/index-kosika.csv"
    sk_block = f"""<div class="card kosik-stat"><p>{t['big_sk'].format(m=m_in)}</p><p class="tool-big">{eur(d['sk'], lang)}</p>
        <p>{pct(d['sk_mom'], lang)} {t['mom']}<br>{pct(d['sk_yoy'], lang)} {t['yoy']}</p></div>"""
    cz_block = f"""<div class="card kosik-stat"><p>{t['big_cz'].format(m=m_in)}</p><p class="tool-big">{czk(d['cz'], lang)}</p>
        <p class="meta">= {eur(d['cz_eur'], lang)}</p><p>{pct(d['cz_mom'], lang)} {t['mom']}<br>{pct(d['cz_yoy'], lang)} {t['yoy']}</p></div>"""
    stats = cz_block + sk_block if lang == "cs" else sk_block + cz_block
    rows = "".join(
        f"<tr><td>{e(iname(i, lang))}</td><td>{num(i['qty'], lang, 1).rstrip('0').rstrip(',').rstrip('.')} {UNIT_DE.get(i['unit'], i['unit']) if lang == 'de' else i['unit']}</td>"
        f"<td>{eur(i['sk'], lang)}</td><td>{pct(i['sk_yoy'], lang)}</td><td>{czk(i['cz'], lang)}</td><td>{pct(i['cz_yoy'], lang)}</td></tr>"
        for i in d["items"])
    table = (f"<table><tr><th>{t['item']}</th><th>{t['qty']}</th><th>{t['p_sk']}</th><th>{t['yoy_h']}</th>"
             f"<th>{t['p_cz']}</th><th>{t['yoy_h']}</th></tr>{rows}</table>")
    key = "cz_yoy" if lang == "cs" else "sk_yoy"
    movers = sorted([i for i in d["items"] if i[key] is not None], key=lambda i: i[key])
    lst = lambda xs: "".join(f"<li>{e(iname(i, lang))}: {pct(i[key], lang)}</li>" for i in xs)
    movers_html = (f'<div class="tool-grid"><div><h3>{t["up"]}</h3><ul>{lst(movers[::-1][:5])}</ul></div>'
                   f'<div><h3>{t["down"]}</h3><ul>{lst(movers[:5])}</ul></div></div>')
    fill = dict(m=m_in, sk=eur(d["sk"], lang), cz=czk(d["cz"], lang) if lang not in ("en", "de") else czk(d["cz"], lang) + f" ({eur(d['cz_eur'], lang)})")
    faq = [(q, a.format(**fill)) for q, a in t["faq"]]
    faq_html = "".join(f'\n        <details><summary>{e(q)}</summary><div class="answer"><p>{a}</p></div></details>' for q, a in faq)
    src = "".join(f'<li><a href="{u}">{e(n[lang] if isinstance(n, dict) else n)}</a></li>' for n, u in SOURCES)
    ld = [
        {"@context": "https://schema.org", "@type": "Dataset", "name": t["h1"], "description": t["desc"], "url": canonical,
         "inLanguage": lang, "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
         "creator": {"@type": "Organization", "@id": f"{b.SITE}/#organization", "name": "Shoppie", "url": f"{b.SITE}/"}, "temporalCoverage": f"{d['series'][0]['month']}/{d['month']}",
         "spatialCoverage": ["Slovakia", "Czechia"], "dateModified": d["generated"],
         "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{b.SITE}/assets/kosik/index-kosika.csv"}],
         "isBasedOn": [u for _, u in SOURCES[:2]]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": b.re.sub(r"<[^>]+>", "", a)}} for q, a in faq]},
    ]
    return b.head(lang, f"{t['title']}", t["desc"], canonical, alternates, "website", "".join(b.jsonld(x) for x in ld)) + \
        b.header(lang, "tools", alt_rel, "../") + f"""
<main id="main" class="page post kosik">
  <div class="wrap">
    <h1>{t['h1']}</h1>
    <p class="lead">{t['lead']}</p>
    <p class="meta">{t['updated']} {month(d['month'], lang)} · {t['next']}</p>
    <div class="tool-grid kosik-stats">{stats}</div>
    {chart(d['series'], lang, t)}
    <p class="meta">{NOTE[lang][0]} <a href="#metodika">{NOTE[lang][1]}</a></p>
    <section class="post-body">
      <h2>{t['items']}</h2>
      {b.wrap_tables(table, lang)}
      {movers_html}
      <h2 id="metodika">{t['method']}</h2>
      {t['method_html']}
      <h2>{t['media']}</h2>
      {t['media_html'].format(csv=csv_url, mail=b.EMAIL)}
      <h2>{t['sources']}</h2>
      <ul>{src}</ul>
    </section>
    <section class="post-faq" aria-labelledby="faq-h">
      <h2 id="faq-h">{t['faq_h']}</h2>
      <div class="card faq">{faq_html}
      </div>
    </section>
    <aside class="post-cta">
      {b.cta_logo(lang)}
      <div><h2>{b.T[lang]['cta_h']}</h2><p>{b.T[lang]['cta_p']}</p></div>
      {b.badge(lang, '../../', 'index-kosika-' + lang)}
    </aside>
  </div>
</main>
""" + b.footer(lang, "../") + "\n</body>\n</html>\n"


def build_all():
    if not DATA.exists():
        return [], {}
    d = json.loads(DATA.read_text(encoding="utf-8"))
    for lang in b.LANGS:
        p = b.ROOT / lang / "index-kosika"
        p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(build_page(d, lang), encoding="utf-8")
    group = {l: f"{b.SITE}/{l}/index-kosika/" for l in b.LANGS}
    return [group], {u: d["generated"] for u in group.values()}
