# Zverejnenie webu pre Shoppie 1.2 – kontrolný zoznam

Vetva `release-1.2` obsahuje pripravené zmeny. Zverejniť **až v deň, keď 1.2 vyjde v App Store**.

## Pred zverejnením doplniť

- [ ] Dátum „Účinné od“ v `sk/cs/en/privacy.html` (zástupný text `DÁTUM_VYDANIA_1_2`).
- [ ] „Pripravujeme“ v roadmape `sk/cs/en/index.html` (zástupný text `DOPLNIŤ_NOVINKY`), podklady pošle chat s aplikáciou.
- [ ] Vymazanie uložených predajní: ak ho aplikácia bude mať, doplniť cestu do súkromia (Ako vymazať údaje) a podpory.
- [ ] Nové snímky obrazovky pre 1.2 (galéria na úvode), keď budú hotové.
- [ ] Mac v „Na akých zariadeniach“ len ak je Shoppie na Macu potvrdene dostupný.
- [ ] Potvrdiť, že štítok „Data Not Collected“ v App Store Connect ostáva.

## Kontrola pred pushom

```bash
grep -rn "DÁTUM_VYDANIA_1_2\|DOPLNIŤ_NOVINKY" --include=*.html .   # nesmie nič nájsť
python3 _blog/build.py
```

## Zverejnenie

1. `git switch main && git pull && git merge release-1.2`
2. Zmazať tento súbor (`RELEASE-1.2.md`), commit, push.
3. Overiť na https://shoppieapp.eu (SK, CS, EN: úvod, podpora, súkromie).
