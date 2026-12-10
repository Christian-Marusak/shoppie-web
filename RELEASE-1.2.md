# Zverejnenie webu pre Shoppie 1.2 – kontrolný zoznam

Vetva `release-1.2` obsahuje pripravené zmeny. Zverejniť **až v deň, keď 1.2 vyjde v App Store**, a až na Christianov pokyn.

## Zapracované (stav 8. 12. 2026)

- **8. 12. 2026: `main` znova zlúčený do vetvy** (nástroje, trvanlivosť, Index košíka, cookie lišta a GA4, päta „Sledujte nás“, x-default `/en/`, O Shoppie, Právne upozornenie, nemčina z `main` vrátane blogu DE, `og-de.png`, odkazy do App Store s kampaňou). Nemčina: rámec stránok (hlavička, menu s blogom, päta, cookie lišta) z `main`, obsah 1.2 z tejto vetvy; jazykové opravy z kontroly 6. 12. (Einkaufslisten-App, Garantie-App, Haltbarkeitsdatum, Gewährleistung 2 Jahre …) prenesené aj do textov 1.2. Odstránené vety „App ist derzeit auf Englisch“ (karta pod článkami, nástroje, návody, úvod). `_blog/check.py`: pravidlá z `main` (DE voliteľná, zdroje EÚ), z `NOT_FEATURES` vyradené widget, poznámky a zamknutá obrazovka, pridané porovnávanie cien. Roadmapa: 1.2 + 1.1 v „Dostupné teraz“, „Pripravujeme“ s tajnými položkami.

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

- **10. 12. 2026: Shoppie 1.2 (build 21) schválená.** `main` znova zlúčený (články zemiaky a chata, súkromie 1.2); nemecké vety „derzeit auf Englisch / kommt bald mit Version 1.2“ v `_blog/build.py`, `guides.py`, `tools.py` vynechané. Stránky O Shoppie: jazyky aplikácie aj s nemčinou. Tlačidlo „Odoslať záznam synchronizácie“ je len v TestFlighte – na webe nie je.

## Pred zverejnením doplniť

- [ ] Snímky 1.2 pre funkcie História nákupov a Spoločná domácnosť (teraz snímka prepínača zoznamov 1.1) a pre nové návody Štítky na zozname a Recept z fotky.

- [x] **Nemecké texty kontroluje chat webu** (`de/*.html`, `"de"` v `_funkcie/*.json` a `_navody/*.json`). Christian nemčinu neovláda a nikoho takého nepozná (9. 12. 2026), kontrolu nerobí. 10. 12.: názvy tlačidiel a cesty v nastaveniach porovnané s nemčinou v aplikácii (build 21) – sedia, opravené „Neuer Tag“.
- [x] Dátum v `sk/cs/en/de/privacy.html`: „Účinné od 18. 11. 2026 · Aktualizované 9. 12. 2026“. Zásady 1.2 pripravené na zverejnenie už pred review (9. 12. 2026), veta o polohe opravená: neukladá sa a nám sa neposiela, obchody v okolí vyhľadajú Apple Mapy (aj v režime v obchode a v DE súkromí).
- [x] Galéria na úvode (10. 12. 2026): 10 obrázkov z App Store 1.2 v SK/CS/EN/DE (`assets/img/<jazyk>/a12_*.webp`, trieda `shots-10`, na širokej obrazovke 2 rady po 5); veta „Die Bildschirmfotos zeigen die englische Version“ odstránená. Ostáva: obrázky telefónov v hlavičke úvodu (`assets/navody/01-1` a `12-1`, DE zatiaľ EN) a iPhone Duo pre DE (`duo_inner/duo_outer`) – sú v zozname snímok `_navody-screens-1.2/ZOZNAM.md` (v hlavnom priečinku webu, mimo gitu). Duo obrázky z App Store sa na 3D model nehodia (majú text). Hlavičku a obrázok do vyhľadávania z App Store na web nepoužívame – zatiaľ ostávajú `og-<jazyk>.png`.
- [x] Oficiálny nemecký odznak „Laden im App Store“ z Apple Marketing Tools (`Download_on_the_App_Store_Badge_DE_RGB_blk_092917`) je v `assets/badges/app-store-de.svg` (10. 12. 2026), `BADGE_LANG` prázdne.
- [x] (10. 12.: odpoveď 200) Pred zverejnením znova overiť, že `https://apps.apple.com/de/app/id6832107172?l=de` funguje (inak použiť `/at/`).
- [ ] Nové návody pre 1.2 (snímky dodá chat aplikácie): režim v obchode, pridanie vernostnej karty a import zo snímok obrazovky, recept zo Safari, nákup na zamknutej obrazovke, widget, odhad nákupu a vlastná cena, štatistiky (aj predpoklad útraty, detail produktu a časť Spotreba), vymazanie viacerých položiek, oprava položky na bločku, zmena jazyka aplikácie. Potom ich doplniť do `"guides"` nových stránok funkcií a k nim snímky (`"shots"`).
- [x] Návody 1–19 v SK/CS/EN: cesty v nastaveniach podľa 1.2 opravené 7. 12. 2026 (pravidelné položky, fotoaparát, pripomienky spotreby, záruky, jazyk, vymazanie údajov).
- [ ] Návody 1–19 v SK/CS/EN: vymeniť snímky za snímky z 1.2 (dodá chat aplikácie). Nemecké návody už opisujú 1.2, ale zatiaľ nemajú snímky (`assets/navody/<krok>-de.webp`).
- [ ] (Voliteľné) „Pripravujeme“ v roadmape má 6 tajných rozmazaných položiek; ak budú skutočné novinky, nahradiť nimi časť z nich.
- [x] Vymazanie uložených predajní aplikácia v 1.2 nemá – na webe ho neuvádzať.
- [x] Mac v „Na akých zariadeniach“ (10. 12.: App Store uvádza Mac a Vision „Designed for iPhone“, netestované – web ho neuvádza, kým Christian nerozhodne) len ak je Shoppie na Macu potvrdene dostupný.
- [x] Potvrdiť, že štítok „Data Not Collected“ v App Store Connect ostáva.
- [x] Pred zverejnením overiť v chate aplikácie, či sa niečo v 1.2 nezmenilo (počet obchodov s kartami, ceny, prístupnosť – napr. kontrast).
- [ ] Tesne pred zverejnením znova zlúčiť `main` (všetko nové od 8. 12. – najmä nové články blogu a ich stránky; generované HTML pri konflikte vziať z `main` a spustiť `python3 _blog/build.py`).
- [x] Interné odkazy len na čisté adresy (`…/`, nie `…/index.html`).
- [x] **Upútavka Shoppie 1.2** (10. 12. 2026): pilulka na úvode „Novinky v Shoppie 1.2“ (DE „Neu in Shoppie 1.2 – jetzt auch auf Deutsch“), stránky `shoppie-1-2.html` prepísané na „Teraz v App Store“, nemčina v prítomnom čase, DE veta „derzeit auf Englisch“ odstránená.
- [x] **Články blogu** (10. 12. 2026): rady „samostatný zoznam / separate list / eigene Liste“ prepísané na štítky v 20 článkoch (SK/CS/EN/DE); v DE vety „derzeit auf Slowakisch, Tschechisch und Englisch“ odstránené, tlačidlá po nemecky (Einkauf abschließen, Vorrat, Verlauf); EN „Consumption“ → Pantry. Nové články z rutiny po zlúčení treba prejsť znova (rutina na `main` píše ešte podľa 1.1).
- [ ] `SHOT_LANG` v `_blog/build.py` – odstrániť, keď budú nemecké snímky návodov (veta o anglických snímkach na úvode a `BADGE_LANG` vybavené 10. 12.).
- [x] Nemecké texty 1.2 (nové funkcie, návody, otázky v `de/support.html`) ešte neprešli jazykovou kontrolou ako texty 1.1 zo 6. 12.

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
