# Nemčina na main (6. 12. 2026) – čo urobiť pri zverejnení Shoppie 1.2

Poznámka z vetvy `claude/web-de-2c93e1`. Vetva `release-1.2` sa pri tejto práci NEMENILA.
Po zlúčení tejto vetvy do `main` platí: nemčina `/de/` je na `main` a opisuje **len verziu 1.1**.
Nemecké texty pre 1.2 na `release-1.2` (commit 75cc5d1 a ďalšie) treba pri vydaní 1.2 preniesť **na túto novú nemčinu**,
nie naopak – `main` má navyše nástroje, trvanlivosť, Index košíka, Rechtliche Hinweise, Über Shoppie, Shoppie 1.2,
cookie lištu, pätu „Folgen Sie uns“ a blog DE.

## Pri zlúčení `main` do `release-1.2` (konflikty)

- `_funkcie/*.json`, `_navody/*.json`: kľúč `"de"` je na oboch vetvách. Na `main` je DE podľa 1.1 (tlačidlá a cesty
  v aplikácii **po anglicky**, s nemeckým významom v zátvorke, lebo aplikácia 1.1 nie je po nemecky).
  Pri 1.2 vziať DE z `release-1.2` (nemecké názvy z aplikácie 1.2, nové cesty v Nastaveniach) a skontrolovať,
  či sa od 6. 12. na `main` niečo v DE nezmenilo. Slugy sú na oboch vetvách rovnaké.
- `de/index.html`, `de/support.html`, `de/privacy.html`, `de/accessibility.html`: na `main` sú nové (1.1).
  Obsah 1.2 z `release-1.2` preniesť do nich, ale zachovať z `main`: značky `<!--blog-->`/`<!--blogf-->`,
  päta (Tools, Über Shoppie, Rechtliche Hinweise, Folgen Sie uns), cookie lišta (`consent.js`), odkaz do App Store
  s kampaňou (`pt=…&ct=…`), roadmapa podľa SK/EN na `main` v deň vydania.
- `_blog/build.py`: `main` má `LANGS` so `"de"`, `BLOG_LANGS` = jazyky povinné pre každý článok, `BLOG_EMPTY`
  (skrytie odkazu Blog bez nemeckých článkov), `OG_LANG`, `BADGE_LANG`, `SHOT_LANG`. Verzia z `release-1.2`
  (nemecký web bez blogu) sa NEMÁ použiť – blog DE na `main` existuje. Z `release-1.2` prevziať len `write_redirects()`/`old_slugs`.
- `_blog/check.py`: ponechať `main` (DE voliteľná – len témy vhodné pre DE/AT, nemecké tvary tykania, BfR/BZfE/AGES).
  `NOT_FEATURES` upraviť podľa 1.2 (widget, poznámky, zamknutá obrazovka sú v 1.2 hotové – rovnako pre SK/CS/EN).

## Texty, ktoré pri vydaní 1.2 treba zmeniť (hľadať „Januar 2027“, „1.2“, „auf Englisch“)

```bash
grep -rn "Januar 2027\|auf Englisch\|englische Version\|englischen Version" --include=*.html --include=*.json --include=*.py --include=*.js de _funkcie _navody _nastroje _trvanlivost _blog assets
```

- Veta „Die App ist derzeit auf Englisch verfügbar – die deutsche Version kommt im Januar 2027 mit Version 1.2.“:
  `de/index.html` (2× `app-lang-note`), `T["de"]["cta_p"]` v `_blog/build.py` (karta pod článkami, funkciami, návodmi),
  `N["de"]["cta_p"]` v `_blog/tools.py`, `G["de"]["app_note"]` v `_blog/guides.py` (upozornenie na návodoch) →
  pri 1.2 odstrániť alebo zmeniť na „Shoppie gibt es jetzt auch auf Deutsch“.
- `de/index.html`: pilulka „Shoppie 1.2 kommt im Januar – auch auf Deutsch“, „Und noch mehr“ (jazyky), roadmapa
  (položka „Shoppie auf Deutsch“, Version 1.0 „auf Slowakisch, Tschechisch und Englisch“), veta pod galériou
  „Die Bildschirmfotos zeigen die englische Version der App“, JSON-LD `inLanguage` aplikácie (pridať `"de"`).
- `de/shoppie-1-2.html` (upútavka) → po vydaní ako na SK/EN.
- `de/support.html` (otázka o jazyku), `_navody/17-zmenit-jazyk.json` (`de`), `_funkcie/10-pristupnost.json` a
  `01-nakupny-zoznam.json` (`de`, jazyky aplikácie): prepísať – nemčina je v aplikácii.
- Návody a funkcie DE: anglické názvy tlačidiel (**Finish Shopping**, **Pantry**, **Settings → List** …) nahradiť
  nemeckými z aplikácie 1.2 (sú na `release-1.2`).
- Snímky: DE stránky teraz ukazujú anglické snímky (`SHOT_LANG = {"de": "en"}`, galéria `assets/img/en/`).
  Po dodaní nemeckých snímok (`assets/navody/<krok>-de.webp`, `assets/img/de/`) ich generátor použije sám;
  `SHOT_LANG` potom zmazať. Rovnako `OG_LANG` (po `assets/og-de.png`) a `BADGE_LANG` (po oficiálnom
  `assets/badges/app-store-de.svg` z Apple Marketing Tools).
- Blog: `_blog/README.md` (sekcia „Nemecká verzia (DE)“ a „Čo Shoppie naozaj vie“ – nemčina v aplikácii) a
  zadanie cloudovej blogovej úlohy.
