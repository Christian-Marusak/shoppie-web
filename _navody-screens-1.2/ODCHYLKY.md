# Odchýlky – snímky návodov Shoppie 1.2

Stav: **SK, CS, EN a DE hotové (po 56 snímok)**, vrátane nových 07-1 a 08-1 a nových 13-2 a 23-1 s normálnou ikonou. Časť C (Duo, DE) hotová: `de/duo_inner-de.png` a `de/duo_outer-de.png`.

## Ako sa fotilo

- Kód z tagu `v1.2` (Debug build v dočasnom priečinku, pracovný strom Shoppie sa nemenil), vzorové dáta `-showcase`.
- Vlastný simulátor „Shoppie 1.2 navody“ (typ iPhone 18 Pro, iOS 27.2), svetlý vzhľad, 9:41, plná batéria.
- Pred každým jazykom sa simulátor vymazal a prepol na daný jazyk. Druhý jazyk systému je English (pri EN Deutsch),
  aby v Nastaveniach iPhonu bol pri Shoppie riadok Jazyk (17-2).
- Vianočný vzhľad v appke je vypnutý. Ikona appky je v 1.2 vianočná (s čiapkou), ale 13-2 a 23-1 sú odfotené
  s normálnou ikonou (bez čiapky), akú bude mať appka po odstránení vianočného vzhľadu v januári.
  Ikona je vymenená len v kópii kódu na fotenie. Na ostatných snímkach ikona appky nie je.
- Len v kópii kódu na fotenie (nie v Shoppie): vzorové dáta majú navyše 5 vernostných kariet generických obchodov
  a prepínač, ktorý namiesto spusteného režimu v obchode ukáže ponuku nad zoznamom (21-1).
- Zdieľaná domácnosť (07-1, 08-1) je tiež nasimulovaná len v kópii kódu na fotenie, bez iCloudu: rovnaké riadky
  a texty ako v appke, s vymyslenými menami členov.

## Odchýlky od popisu

| Snímka | Čo je na snímke a prečo |
|---|---|
| 03-1 | V 1.2 je riadok „Možno ti chýba“ **pod** položkami (nad košíkom), nie hore. Snímka je preto posunutá nižšie. |
| 07-1 | Časť **Zdieľanie** s tlačidlom **Pozvať do domácnosti**, ale **bez členov**. Kým nie je odoslaná žiadna pozvánka, appka ukazuje len tlačidlo **Pozvať do domácnosti**. Po prvej pozvánke sa nadpis zmení na **Členovia domácnosti**, tlačidlo na **Pozvať ďalšieho** a ukážu sa pozvaní, aj tí, čo ešte neprijali (08-1). Tlačidlo Pozvať do domácnosti a členovia preto naraz na jednej obrazovke byť nemôžu. |
| 08-1 | **Členovia domácnosti** s dvoma vymyslenými členmi: SK a CS Jana a Tomáš, EN Anna a Tom, DE Anna a Thomas. Druhý ešte neprijal pozvánku. Menu **⋯** má len **Odstrániť z domácnosti**. **Zrušiť zdieľanie** nie je v menu, ale je to samostatné červené tlačidlo pod členmi (na snímke je vidieť). Otvorené je menu druhého člena: iOS kreslí menu cez riadok, ku ktorému patrí, takže pri prvom by zakrylo meno. Prvý člen s ⋯ je tak vidieť celý; menu prekrýva riadok druhého člena a sčasti aj Pozvať ďalšieho. |
| 09-1 | Bez iCloudu je koliesko obnovenia v strede hore, nie vľavo. |
| 10-3 | Pri bločku z galérie simulátora appka ukáže dnešný dátum (10. 12. 2026), nie dátum vytlačený na bločku. |
| 13-2 | Notifikácia je poslaná cez `simctl push` s rovnakým textom, aký posiela appka („Čoskoro spotrebuj …“). Je to banner na ploche (prvá strana plochy). Ikona je normálna, bez čiapky. |
| 20-2 | Recept je fotka zo galérie (vzorová strana „Palacinky“), nie z fotoaparátu. Simulátor nemá kameru. |
| 21-1 | Ponuka „Si v obchode Supermarket – Spustiť režim v obchode“ nad zoznamom. V simulátore nie je skutočná poloha, preto ju zapína prepínač vo fotiacej kópii. |
| 22-1 | Je tam 6 kariet, nie 3–4. Pod kartami je v appke časť „Obchody“ s logami skutočných reťazcov. Viac kariet ju posunie mimo obrazovky, takže na snímke nie je žiadne skutočné logo. „Pridať kartu“ je vidieť. |
| 22-2 | Formulár „Nová karta“ (Z fotky alebo snímky obrazovky / Zadať číslo). Simulátor nemá kameru a výber reťazca by ukázal skutočné logá. |
| 22-3 | Prázdna obrazovka „Import kariet“: čítanie čiarových kódov v simulátore nefunguje. V texte appky je meno „Klarna“; je to text samotnej appky, nie logo. |
| 23-1, 23-2 | Vlastná vzorová stránka s receptom (Hovädzí guláš) z lokálneho servera. Na hárku je preto adresa 127.0.0.1. |
| 24-1 | Dátum na zamknutej obrazovke dáva simulátor sám a v každom jazyku iný: SK a CS „so 1. 1.“, DE „Sa. 1. Jan.“, EN „Sun 10 Dec“. Čas 9:41 je správny; dátum sa v simulátore nastaviť nedá. |
| 24-2 | Dynamic Island so Shoppie (vozík a 7) je na prvej strane plochy. Bežná snímka simulátora ostrov nekreslí, preto je ostrov vložený z druhej snímky toho istého okamihu (s maskou displeja). Rohy obrazovky ostali hranaté ako na ostatných snímkach. |
| 25-1 | Malý aj veľký widget Shoppie na prvej strane plochy, pridané ručne cez Upraviť → Pridať widget. Vedľa je widget Mapy (je tam v predvolenom stave simulátora). |
| 26-2 | Vlastná cena sa v 1.2 zadáva v „Odhade nákupu“ (ťuknutie na položku → Cena za 1 kg), nie vo formulári položky. |

## Odchýlky podľa jazyka

CS nemá oproti SK žiadne ďalšie odchýlky.

| Jazyk | Snímka | Čo je na snímke a prečo |
|---|---|---|
| EN | 10-3, 11-1 | Pole s obchodom je prázdne. Z anglického vzorového bločku („SUPERMARKET, 12 High Street“) appka meno obchodu neprečíta; skúšané 3-krát. V ostatných jazykoch je tam Supermarket. |
| EN | 23-1, 23-2 | Riadky receptu na vzorovej stránke sú upravené: „1 red bell pepper“ a „1 tsp caraway seeds“, bez riadku so sladkou paprikou. Pôvodné „1 red pepper“ appka priradila k čiernemu koreniu a „sweet paprika“ k zeleninovej paprike. To je chyba katalógu v appke, nie snímky. |
| DE | 23-1, 23-2 | Riadok „2 EL Paprikapulver“ namiesto „2 EL edelsüßes Paprikapulver“: s prívlastkom ho appka zlúčila so zeleninovou paprikou (rovnaká chyba katalógu ako v EN). |
| EN, DE | 22-1 | Kartu kaviarne volá vzorový obchod „Coffee Shop“ / „Kaffeebar“ (v SK „Kaviareň“, v CS „Kavárna“), aby bolo na kruhu jedno písmeno ako pri ostatných kartách. |
| DE | 17-2 | Odfotené ručne: Nastavenia iPhonu → Apps → Shoppie → Sprache. Preto vľavo hore chýba odkaz „◂ Shoppie“, ktorý majú ostatné jazyky. Obsah obrazovky je rovnaký. |

## Časť C – iPhone Duo (DE)

Obe snímky sú v priečinku `de/` a majú rovnakú veľkosť ako anglické predlohy:
`duo_inner-de.png` 1400 × 985 (vnútorný displej, Duo otvorené naplocho) a `duo_outer-de.png` 700 × 1018 (vonkajší displej, Duo zatvorené).
Fotené vo vlastnom simulátore iPhone Duo, rovnaké vzorové dáta, 9:41, svetlý vzhľad.

| Snímka | Čo je inak ako na predlohe |
|---|---|
| obe | Predlohy (`assets/img/en/duo_*.jpg`) sú z appky 1.1, tieto z 1.2. Nadpis „Lebensmittel“ je bez šípky výberu zoznamu, riadok „Vielleicht brauchst du“ je v 1.2 pod zoznamom, nie hore, a v bočnom paneli pribudla ikona receptu (príbor). Úvod v SK, CS a EN tak ukazuje staršiu appku ako DE. |
| `duo_outer-de.png` | Tlačidlo „Abschließen“ je na úzkom displeji len ikona (kruh s fajkou), v predlohe je pri ňom aj text. |

