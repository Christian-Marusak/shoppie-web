# Zverejnenie webu pre Shoppie 1.2 – kontrolný zoznam

Vetva `release-1.2` obsahuje pripravené zmeny. Zverejniť **až v deň, keď 1.2 vyjde v App Store**.

## Pred zverejnením doplniť

- [ ] Dátum „Účinné od“ v `sk/cs/en/privacy.html` (zástupný text `DÁTUM_VYDANIA_1_2`).
- [ ] (Voliteľné) „Pripravujeme“ v roadmape má zatiaľ 6 tajných rozmazaných položiek; ak budú skutočné novinky, nahradiť nimi časť z nich.
- [ ] Vymazanie uložených predajní: ak ho aplikácia bude mať, doplniť cestu do súkromia (Ako vymazať údaje) a podpory.
- [ ] Nové snímky obrazovky pre 1.2 (galéria na úvode), keď budú hotové.
- [ ] Mac v „Na akých zariadeniach“ len ak je Shoppie na Macu potvrdene dostupný.
- [ ] Potvrdiť, že štítok „Data Not Collected“ v App Store Connect ostáva.
- [ ] Brief z chatu aplikácie (26. 11. 2026): `/Users/christian/Desktop/ClaudeiOS app/Shoppie/AppStore/web-zmeny-1.2.md`. Zapracované: vernostné karty (súkromie, dlaždica, roadmapa, 4 FAQ a veta o logách obchodov), nastavenia Spustenie a Vzdialenosť od obchodu, pýtanie polohy pri prvom spustení, prepínač Na zamknutej obrazovke, nové cesty v nastaveniach a FAQ „Čo je nové v Shoppie 1.2“.
- [ ] Pred zverejnením overiť v chate aplikácie, či sa niečo v 1.2 nezmenilo (napr. počet obchodov pri vernostných kartách, teraz 49).
- [ ] Návody v `_navody/` (verzia 1.1) prepísať na nové cesty v nastaveniach a pridať návody pre 1.2 (pri vydaní majú prioritu).
- [ ] Interné odkazy len na čisté adresy (`…/`, nie `…/index.html`).

## Kontrola pred pushom

```bash
grep -rn "DÁTUM_VYDANIA_1_2" --include=*.html .   # nesmie nič nájsť
grep -rn 'href="[^"]*index\.html' --include=*.html sk cs en   # nesmie nič nájsť
python3 _blog/build.py
```

## Zverejnenie

1. `git switch main && git pull && git merge release-1.2`
2. Zmazať tento súbor (`RELEASE-1.2.md`), commit, push.
3. Overiť na https://shoppieapp.eu (SK, CS, EN: úvod, podpora, súkromie).
