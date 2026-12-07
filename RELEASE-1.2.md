# Zverejnenie webu pre Shoppie 1.2 – kontrolný zoznam

Vetva `release-1.2` obsahuje pripravené zmeny. Zverejniť **až v deň, keď 1.2 vyjde v App Store**, a až na Christianov pokyn.

## Zapracované (stav 29. 11. 2026)

- Brief z chatu aplikácie: `/Users/christian/Desktop/ClaudeiOS app/Shoppie/AppStore/web-zmeny-1.2.md` (pôvodná správa z 26. 11. aj „Doplnenie z 28. 11. 2026“).
- `main` zlúčený do vetvy 29. 11. (nový dizajn, ikony, stránky funkcií, stránka prístupnosti, odkaz Prístupnosť v päte). Dlaždice 1.2 na úvode majú ikony nového dizajnu a odkazy na stránky funkcií.
- Opravené fakty: 51 obchodov s vernostnými kartami (SK/CZ/AT/DE/HU/PL, všetky s logom, aj Payback); ceny odhadu pre SK, CZ (Kč), DE a AT; dva vzhľady kolieska (Viac položiek / Celé názvy); štatistiky s odhadom („asi“, Nastavenia → História → Útrata v štatistikách); režim v obchode predvolene tlačidlom.
- Súkromie: opravy produktov z bločkov len v tomto iPhone.
- Podpora: 4 nové otázky (vymazanie viacerých položiek, „Možno niečo iné?“, tlačidlo režimu v obchode, zmena jazyka aplikácie).
- Prístupnosť: dve vety pre 1.2 (VoiceOver a čísla kariet, ťuknutie kamkoľvek na riadok v režime v obchode).
- Nové stránky funkcií: režim v obchode, vernostné karty, recept do zoznamu, zamknutá obrazovka a widget, odhad nákupu, štatistiky. Upravené: sken bločku, návrhy a koliesko.
- Nemčina `/de/`: úvod, funkcie, návody, Datenschutz, Hilfe/FAQ, Barrierefreiheit (vykanie „Sie“). DE v prepínači jazykov, v presmerovaní podľa prehliadača (`index.html`, `accessibility.html`), na stránke 404, v hreflang a v `sitemap.xml`. Nemecký web nemá blog (odkaz Blog sa v DE nezobrazuje).
- Doplnenie z 30. 11. 2026: bohatšie štatistiky (predpoklad útraty, pravidelné položky ↻, porovnanie s predchádzajúcim obdobím, kategórie v peniazoch, Spotreba – spotrebované/vyhodené, detail produktu) na stránke funkcie Štatistiky v SK/CS/EN/DE, predpoklad v dlaždici na úvode, nová otázka „Ako Shoppie odhaduje budúcu útratu?“ a oprava pauzy tlačidla režimu v obchode (po Dokončiť nákup 30 minút len pri tom istom obchode).
- Odkaz do App Store pre DE: `https://apps.apple.com/de/app/id6832107172?l=de` (29. 11. overené: stránka existuje, nie 404).
- Doplnenie z 1. 12. 2026: štítky namiesto viacerých zoznamov (nová funkcia Štítky, návod Štítky na zozname s presmerovaním zo starej adresy, funkcia 08 premenovaná na História nákupov s presmerovaním, 5 otázok v podpore), recept z fotky (funkcia Recept do zoznamu, nový návod, súkromie, otázka v podpore), Nastavenia → Vzhľad (koliesko teraz Vzhľad → Podržanie +, svetlý/tmavý, poradie formulára), 3 nové dlaždice na úvode. Presmerovania: pole `old_slugs` v JSON (`write_redirects()` v `_blog/build.py`). Doplnenie z 2. 12.: zmena štítku pri existujúcej položke (ťuknutie / potiahnutie doľava / podržanie → Štítok), sčítanie množstiev pri presune na rovnakú vec, nový člen domácnosti prinesie svoje položky a štítky. Doplnenie zo 7. 12.: prechod do inej domácnosti (podpora, funkcia, návod), vymazanie štítku zachová históriu, Spotrebu a pravidelné položky, poznámky k položkám, ručná oprava pri skene, nemčina v zoznamoch jazykov (SK/CS/EN). Nemecké texty na kontrolu: `RELEASE-1.2-de-kontrola-2026-12-01.md` (necommitnuté).

## Pred zverejnením doplniť

- [ ] Snímky 1.2 pre funkcie História nákupov a Spoločná domácnosť (teraz snímka prepínača zoznamov 1.1) a pre nové návody Štítky na zozname a Recept z fotky.

- [ ] **Christian skontroluje nemecké texty** (`de/*.html`, `"de"` v `_funkcie/*.json` a `_navody/*.json`).
- [ ] Dátum „Účinné od“ v `sk/cs/en/de/privacy.html` (zástupný text `DÁTUM_VYDANIA_1_2`).
- [ ] Galéria na úvode: nové obrázky z App Store 1.2 pre SK/CS/EN/DE (iPhone aj Duo) z `/Users/christian/Desktop/ClaudeiOS app/Shoppie/AppStore/obrazky-1.2-nahlad/<jazyk>-iphone/` a `<jazyk>-duo/`, hlavička a obrázok do vyhľadávania z `…/hlavicka-a-vyhladavanie/`. Nemecký úvod zatiaľ ukazuje anglické obrázky.
- [ ] Nemecký obrázok na zdieľanie `assets/og-de.png` (zatiaľ sa používa `og-en.png`, pozri `OG_LANG` v `_blog/build.py`).
- [ ] Oficiálny nemecký odznak „Laden im App Store“ z Apple Marketing Tools uložiť ako `assets/badges/app-store-de.svg` (teraz je to kópia anglického odznaku).
- [ ] Pred zverejnením znova overiť, že `https://apps.apple.com/de/app/id6832107172?l=de` funguje (inak použiť `/at/`).
- [ ] Nové návody pre 1.2 (snímky dodá chat aplikácie): režim v obchode, pridanie vernostnej karty a import zo snímok obrazovky, recept zo Safari, nákup na zamknutej obrazovke, widget, odhad nákupu a vlastná cena, štatistiky (aj predpoklad útraty, detail produktu a časť Spotreba), vymazanie viacerých položiek, oprava položky na bločku, zmena jazyka aplikácie. Potom ich doplniť do `"guides"` nových stránok funkcií a k nim snímky (`"shots"`).
- [x] Návody 1–19 v SK/CS/EN: cesty v nastaveniach podľa 1.2 opravené 7. 12. 2026 (pravidelné položky, fotoaparát, pripomienky spotreby, záruky, jazyk, vymazanie údajov).
- [ ] Návody 1–19 v SK/CS/EN: vymeniť snímky za snímky z 1.2 (dodá chat aplikácie). Nemecké návody už opisujú 1.2, ale zatiaľ nemajú snímky (`assets/navody/<krok>-de.webp`).
- [ ] (Voliteľné) „Pripravujeme“ v roadmape má 6 tajných rozmazaných položiek; ak budú skutočné novinky, nahradiť nimi časť z nich.
- [ ] Vymazanie uložených predajní aplikácia v 1.2 nemá – na webe ho neuvádzať.
- [ ] Mac v „Na akých zariadeniach“ len ak je Shoppie na Macu potvrdene dostupný.
- [ ] Potvrdiť, že štítok „Data Not Collected“ v App Store Connect ostáva.
- [ ] Pred zverejnením overiť v chate aplikácie, či sa niečo v 1.2 nezmenilo (počet obchodov s kartami, ceny, prístupnosť – napr. kontrast).
- [ ] Znova zlúčiť `main` do `release-1.2` a zachovať všetko nové z `main` (od 29. 11.: nástroje, trvanlivosť, Index košíka, cookie lišta a GA4, päta „Sledujte nás“, x-default `/en/`, nové články blogu). Nemčinu potom doplniť aj do nových častí z `main` (cookie lišta, päta, nástroje), ak sú na stránkach, ktoré má DE.
- [ ] Interné odkazy len na čisté adresy (`…/`, nie `…/index.html`).

## Kontrola pred pushom

```bash
grep -rn "DÁTUM_VYDANIA_1_2" --include=*.html .   # nesmie nič nájsť
grep -rn 'href="[^"]*index\.html' --include=*.html sk cs en de   # nesmie nič nájsť
grep -rniE "Husté|Riedke|49 obchod" --include=*.html sk cs en de   # nesmie nič nájsť
python3 _blog/build.py
for f in _blog/posts/*.json; do python3 _blog/check.py "$f"; done
```

## Zverejnenie

1. `git switch main && git pull && git merge release-1.2`
2. Zmazať tento súbor (`RELEASE-1.2.md`), commit, push.
3. Overiť na https://shoppieapp.eu (SK, CS, EN, DE: úvod, funkcie, návody, podpora, súkromie, prístupnosť; presmerovanie z `/` pri nemeckom prehliadači).
