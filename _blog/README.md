# Blog Shoppie – návod na písanie článkov

Tento návod je pre automatickú úlohu (aj pre človeka), ktorá píše články na blog
https://shoppieapp.eu/sk/blog/. Pravidlá tu sú záväzné.

## Ako blog funguje

> **Od 15. 12. 2026 (pokyn používateľa): 1 článok denne, úloha beží len raz o 8:00.** Veta v zadaní úlohy o behu
> „2-krát denne (8:00 a 15:00)“ a o „druhom článku“ už neplatí. Menej článkov = viac času na každý: každé číslo
> over priamo v zdroji, prepočty prepočítaj a odborné slová vysvetli aj v zhrnutí (`summary`). Večer článok kontroluje úloha Kontrola.

- Každý článok je **jeden súbor** `_blog/posts/RRRR-MM-DD-<id>.json` so slovenčinou, češtinou a angličtinou (povinné)
  a **voliteľne nemčinou** (`de`) – len ak téma naozaj platí aj pre čitateľov v Nemecku a Rakúsku
  (pozri sekciu „Nemecká verzia (DE)“ nižšie). Staršie články sa do nemčiny neprekladajú. Nemecké články sú na `/de/blog/`.
- Stránky, zoznam článkov, RSS a `sitemap.xml` vytvára skript: `python3 _blog/build.py`.
  HTML v `sk/blog/`, `cs/blog/`, `en/blog/`, `de/blog/` a `sitemap.xml` **nikdy neupravuj ručne**.
  Kým nie je žiadny nemecký článok, odkaz Blog sa na nemeckom webe nezobrazuje a `/de/blog/` má `noindex`;
  po prvom nemeckom článku ich `build.py` zapne sám.
- Pred zverejnením vždy spusti kontrolu: `python3 _blog/check.py _blog/posts/<súbor>.json`.
  Ak kontrola hlási chybu, oprav ju. Ak ju nevieš opraviť, článok nezverejňuj.

## Formát súboru

```json
{
  "id": "kratky-identifikator",
  "date": "RRRR-MM-DD",
  "time": "HH:MM",
  "category": "storage",
  "langs": {
    "sk": {
      "slug": "url-adresa-clanku-bez-diakritiky",
      "title": "Nadpis s hlavným kľúčovým slovom (max. 65 znakov)",
      "description": "Popis pre Google (110–160 znakov).",
      "keywords": ["hlavné kľúčové slovo", "vedľajšie", "..."],
      "summary": "2–3 vety, priama odpoveď na hlavnú otázku (max. 60 slov).",
      "body": "<p>…</p><h2>…</h2>…",
      "faq": [{"q": "Otázka?", "a": "Krátka odpoveď."}]
    },
    "cs": { … },
    "en": { … },
    "de": { … }   ← len pri téme vhodnej pre DE/AT
  }
}
```

- `time` je čas zverejnenia (miestny čas, `TZ=Europe/Bratislava date +%H:%M`). Články z toho istého dňa
  sa radia podľa neho, najnovší hore. Ak chýba, použije sa čas prvého commitu súboru.
- Voliteľne `"image"` (vytvorí ho `_blog/image.py`) a v každom jazyku `"image_alt"` – popis fotky.
- Voliteľne `"category"` – téma článku pre filter na zozname blogu a štítok pri článku. Jedna hodnota (`"storage"`)
  alebo zoznam (`["holidays", "storage"]`, prvá je hlavná):
  `"app"` = Aplikácia Shoppie, `"storage"` = Skladovanie a trvanlivosť, `"holidays"` = Sviatky, `"saving"` = Šetrenie a nákupy.
  Ak pole chýba, `build.py` ho odvodí (porovnanie aplikácií alebo „shoppie“ v id → app, `"food": true` → storage, inak saving;
  Vianoce/Silvester/Veľká noc v id → aj holidays). Odporúčame ho vyplniť.
- **Časovo citlivé údaje → pole `"time_sensitive"` (pokyn používateľa 18. 12. 2026).** Ak článok obsahuje údaj, ktorý sa
  môže zmeniť bez toho, aby sme o tom vedeli – otváracie hodiny obchodov, ceny (elektrina, aplikácie, potraviny), sadzby,
  návrhy zákonov, štatistiky za mesiac, údaje „k dátumu“, akcie –, pridaj na najvyššiu úroveň:
  `"time_sensitive": {"what": "čo presne sa môže zmeniť (1–2 vety, s číslami z článku)", "sources": ["https://… kde sa to overí"], "until": "RRRR-MM-DD"}`.
  `until` = dokedy má téma zmysel (napr. sviatočné hodiny do 7. 1.), `null` = kontrolovať stále. `check.py` hlási
  chybu, ak článok také údaje má a pole chýba. Zoznam: `python3 _blog/casovo_citlive.py`. Večerná Kontrola ich
  každý deň overí u zdroja a hlási, čo treba aktualizovať; opravy robí používateľ s Claudom na Macu.
- Voliteľne `"related": ["id-clanku", …]` – články do bloku „Mohlo by vás zaujímať“ pod článkom (max. 3). Ak chýba,
  vyberú sa samy podľa spoločnej kategórie.
- **Odkazy na stránky trvanlivosti:** keď článok spomína potravinu, ktorá má stránku v `_trvanlivost/`
  (vajcia, varená ryža, kuracie mäso, polievka a guláš, mäso, ryba a kapor, huby, varené cestoviny, maslo, párky a klobásy),
  pridaj odkaz `../trvanlivost/<slug v danom jazyku>.html` (slug je v `_trvanlivost/*.json`, `langs.<jazyk>.slug`), najlepšie
  na existujúce slová (napr. názov potraviny v tabuľke). Prehľad všetkých potravín: `../trvanlivost/`.
- Tabuľky (`table`) sa na mobile samy posúvajú do strany – stačí bežná tabuľka s prvým riadkom `th`.
- `body` je HTML. Povolené značky: `p, h2, h3, ul, ol, li, strong, em, a, table, tr, th, td, blockquote`.
  Žiadne `h1` (nadpis robí šablóna), žiadne obrázky, skripty ani štýly.
- Obsah článku a kotvy k nadpisom `h2` sa vytvoria automaticky.
- Odkaz na úvod webu: `<a href="../">Shoppie</a>` (nikdy nie `../index.html`, Google to berie ako duplicitu). Odkaz na podporu: `../support.html`.
  Odkaz na iný článok: `iny-slug.html` (len ak ten článok existuje). Odkaz na stránku trvanlivosti: `../trvanlivost/<slug>.html`.
- `date` je dátum zverejnenia. Článok s budúcim dátumom sa nezobrazí, kým ten deň nepríde.

## Postup pri každom článku

1. **Prečítaj si existujúce články** v `_blog/posts/`, aby si neopakoval tému ani hlavné kľúčové slovo.
   Pozri aj stránky trvanlivosti (`_trvanlivost/`), nástroje (`_nastroje/`) a návody (`_navody/`): článok nesmie súťažiť
   o to isté hľadanie (napr. „ako dlho vydržia vajcia“ už má stránka trvanlivosti). Zvoľ iný uhol a na tú stránku odkáž.
   `check.py` to kontroluje (audit 12. 12. 2026).
   **Výber tém (audit 12. 12. 2026):** najviac návštev prinášajú otázky o potravinách, ktoré ľudia naozaj hľadajú
   (najmä v Česku). Uprednostni praktické otázky o potravinách a sezónne témy; články o samotnej aplikácii najviac 1–2 za týždeň
   a len k funkcii, ktorú ľudia hľadajú (zdieľaný zoznam, vernostné karty…). Po 26. 12. prejdi na januárové témy
   (zvyšky po sviatkoch, rozpočet po Vianociach, upratanie chladničky).
   **Schválené témy od používateľa (13. 12. 2026) – ber ich prednostne, v tomto poradí.** Pri každej si aj tak over
   dopyt v Google a prekryv s našimi stránkami (`check.py`). Spracovanú tému už nepíš znova; keď sú všetky hotové, pokračuj bežne.
   1. **Ako dlho vydrží šunka** – otvorená, nakrájaná, z pultu, mimo chladničky (pred Vianocami najaktuálnejšie). Bezpečnosť potravín.
   2. **Ako skladovať cesnak a cibuľu, aby neklíčili** – byt bez pivnice, prečo nie chladnička a nie vedľa zemiakov, čo s naklíčeným;
      olúpaný cesnak v oleji len s jasným bezpečnostným upozornením. Vhodné aj pre DE. Odkáž na článok o zemiakoch.
   3. **Ako dlho vydrží bryndza** – v chladničke, v mrazničke, mimo chladničky, na čo použiť rozmrazenú. Len SK a CS (bez DE);
      v EN len ak dáva zmysel. Článok o syre bryndzu nerieši – odkáž naň.
   4. **Konzervy po dátume minimálnej trvanlivosti: kedy áno a kedy vyhodiť** – vydutá, hrdzavá, preliačená konzerva, orientačne podľa
      druhu, sladené kondenzované mlieko, po otvorení. Iný uhol a iné kľúčové slovo ako článok o dátume minimálnej trvanlivosti, odkáž naň.
   5. **Ako dlho vydrží otvorená smotana, majonéza a tatárska omáčka.**
   6. **Až po 26. 12.: Varenie pre jedného alebo dvoch bez zvyškov** – suroviny do 2–3 jedál, čo kupovať po kusoch, čo zamraziť po porciách;
      ceny len overené.
   **Ďalšie schválené témy (20. 12. 2026, z diskusií `vlakna/inspiracie-2026-12-20.md`), v tomto poradí:**
   7. **Ako dlho vydrží údené mäso** – v chladničke, v mrazničke, uvarené (údené do kapustnice, údené koleno, vákuovo balené,
      zo zabíjačky); rozdiel tepelne opracované vs. len údené (treba variť), mrazenie po porciách. Článok o šunke rieši len nárezovú
      šunku a článok o párkoch klobásy – odkáž na ne.
   8. **Ako dlho vydrží med a prečo kryštalizuje** – kryštalizácia nie je pokazenie, kedy med kvasí, ako ho jemne roztopiť,
      prečo nie do chladničky, dátum na obale vs. med od včelára. Vhodné aj pre DE.
   9. **Zavárané jedlo otočením pohára: prečo kapustnica či guláš v pohári nie sú konzerva** – bezpečnosť potravín; žiadne recepty
      na zaváranie mäsa. Bezpečné možnosti: chladnička, zamrazenie po porciách (odkáž na trvanlivosť polievky a gulášu). Zdroje
      len overené (USDA/CDC k zaváraniu; odkaz bfr.bund.de/cd/128993 NEpoužívať – vracia 404). Odborné slová vysvetli bežne
      („jed, ktorý vzniká v uzavretom pohári a nie je ho cítiť“).
   10. **Až po 26. 12.: Dá sa to zamraziť? Potraviny v jednej tabuľke** – áno/nie, čo sa zmení po rozmrazení (mascarpone, smotana,
      syry, šunka, zemiakový šalát, kapustnica), na čo použiť; odkazy na naše stránky trvanlivosti. Iný uhol ako článok
      „čo zamraziť vopred“ (ten rieši prípravu pred Vianocami).
   **Témy z diskusií 21. 12. 2026 (`vlakna/inspiracie-2026-12-21.md`) – majú termín, preto ich pri danom dátume ber PRED
   bodmi 8–10 (body bez termínu sa posunú o deň):**
   11. **22. 12. (najneskôr 23. 12.): Ako dlho vydrží vyprážaný rezeň** – v chladničke, mimo chladničky (môže stáť cez noc
      na stole? – pravidlo 2 hodín pri izbovej teplote, zdroj EÚ), mrazenie hotových aj obalených surových, ohrev v rúre či
      na panvici, aby bol chrumkavý. Lehoty len z overeného zdroja EÚ. Hlavne CS (dopyt), SK áno. Odkáž na mäso a kuracie mäso.
   12. **26.–27. 12.: Zvyšky z pečenej kačice, husi a krkovičky** – ako dlho vydržia, ako rýchlo schladiť, mrazenie,
      kačací/husací tuk, 4–5 jedál zo zvyškov. Hlavne CS. Odkáž na článok o kačici na Vianoce a trvanlivosť mäsa.
   13. **28.–30. 12.: Ako dlho vydrží otvorené víno a šampanské** – tabuľka podľa druhu (šumivé, biele/ružové, červené,
      dezertné, varené), čo naozaj pomáha (zátka, menšia fľaša) a čo je mýtus (lyžička v hrdle), zvyšky na varenie
      (zamraziť v kockách). Ide o kvalitu, nie bezpečnosť – čísla opatrne a so zdrojmi. Nijako nepropaguj pitie alkoholu.
   14. **Január (2.–9. 1.): Raňajky do téglika na celý pracovný týždeň + hotový nákupný zoznam** – 8–10 kombinácií, koľko
      dní vydrží hotový téglik, čo pripraviť v nedeľu, zoznam na 5 dní pre 1 a 2 osoby; ceny len overené (`time_sensitive`).
      Iný uhol ako jedálniček na týždeň (ten rieši obedy a večere).
   15. **Január: Ako dlho vydrží otvorený jogurt a tvaroh (aj veľké balenie)** – „spotrebujte do“ vs. minimálna
      trvanlivosť, porciovanie čistou lyžicou, srvátka nie je pokazenie, pleseň = vyhodiť, mrazenie tvarohu. Odkáž na DMT.
   16. **29. 12.–2. 1.: Január bez zbytočného míňania – pravidlá, ktoré vydržia, a jedálniček zo zásob** (+ hotový zoznam;
      toto je aj téma „Jeme zo zásob“ zo 6. 12.) – potraviny sa nezakazujú, len plánujú; týždeň 1 jesť zo zásob a mrazničky,
      potom nákup raz týždenne podľa zoznamu; tabuľka výdavkov. Odkáž na koľko minie rodina, metódu obálok, sledovanie
      výdavkov, jedálniček na týždeň. Zdroj diskusie: eMimino „Rok bez utrácení 2027“.
   17. **Január: Zľavnené potraviny pred koncom dátumu – čo sa oplatí kúpiť a čo hneď zamraziť** – čo sa smie predávať po
      DMT a čo nie po „spotrebujte do“ (SK aj CZ pravidlá len z úradných zdrojov), čo zamraziť hneď (pečivo, mäso),
      ako nákup naplánovať, aby sa doma nevyhodil. Čísla o plytvaní len zo zdrojov úradov/EÚ. Odkáž na DMT a trvanlivosť.
   **Nepísať:** vývar a huspenina (vývar už má stránka trvanlivosti o polievke a guláši).
2. **Prieskum (webové vyhľadávanie):**
   - aktuálna sezóna a udalosti na Slovensku a v Česku (sviatky, ceny potravín, zľavové akcie, počasie),
   - **SEO kľúčové slová**: ako sa ľudia pýtajú v Google (návrhy pri písaní, „Ľudia sa tiež pýtajú“, súvisiace hľadania),
     pre každý jazyk zvlášť (SK, CS, EN, DE – nemecké hľadania v Nemecku a Rakúsku),
   - **AIO kľúčové slová**: otázky, na ktoré odpovedajú AI prehľady v Google, ChatGPT a Perplexity.
   Vyber **jedno hlavné kľúčové slovo** na jazyk a 3–5 vedľajších.
3. **Rozhodni, či bude aj nemecká verzia** (sekcia „Nemecká verzia (DE)“). **Napíš článok** v slovenčine, potom v češtine,
   angličtine a prípadne v nemčine. Nie doslovný preklad:
   každý jazyk má vlastné kľúčové slová a miestne reálie (SK: kapustnica, CS: rybí polévka, cukroví; EN: všeobecné;
   DE: Nemecko a Rakúsko – pozri sekciu „Nemecká verzia (DE)“).
4. **Vytvor súbor** článku.
5. **Obrázok k článku o Shoppie** (pokyn používateľa 10. 12. 2026): články o aplikácii (novinky, funkcie, porovnania aplikácií)
   **nedostávajú generovanú fotku** ani koláž snímok. Obrázok tvoria naše ikony (`assets/icons.svg`) v zaoblených dlaždiciach
   „app icon“ na jemnom farebnom pozadí, bez textu: `python3 _blog/app_image.py _blog/posts/<súbor>.json users cart bell zelena`
   (hlavná ikona, 2 bočné, farba témy – zoznam ikon a farieb je v hlavičke skriptu; každý článok inú farbu/ikonu).
   Vytvorí jeden obrázok `assets/blog/<id>.webp` (+ -640, -960, .jpg) a zapíše ho do všetkých jazykov.
   `image_alt` (v každom jazyku) opisuje ikony a tému, napr. „Ikony spoločného nákupného zoznamu: rodina, košík a upozornenie.“
   **Fotka k ostatným článkom** (ak je nastavená premenná `GEMINI_API_KEY`):
   - do každého jazyka (aj `de`) doplň `image_alt` – stručný popis toho, čo je na fotke (max. 200 znakov),
   - spusti `python3 _blog/image.py _blog/posts/<súbor>.json "<popis scény po anglicky>"`.
     Popis opisuje fotku k téme článku (napr. potraviny, kuchyňa, nákup, špajza), stredoeurópske prostredie.
     Pravidlá „bez textu, log, ľudí a telefónov“ pridá skript sám.
   - Pozri si vytvorenú fotku (`assets/blog/<id>.webp`). Ak je na nej text, logo, človek, telefón, alebo nesedí
     k téme či k `image_alt`, spusti skript znova (najviac 2-krát) alebo uprav `image_alt` podľa skutočnej fotky.
   - Ak kľúč chýba (kód 2) alebo Gemini zlyhá, pokračuj bez fotky a napíš to v záverečnej správe.
6. **Príspevok na Facebook a Instagram sa teraz NErobí** (od 30. 11. 2026). Pole `social` ani `_blog/social.py`
   nepoužívaj. Príspevky neskôr vyberieme ručne z článkov, ktoré majú najlepšie výsledky v Search Console.
   Pôvodný postup (keď ho zadanie úlohy znova zapne):
      - spusti `python3 _blog/social.py _blog/posts/<súbor>.json "<scéna po anglicky>" "<nadpis SK>" "<podnadpis SK>"`.
        Nadpis má 3–6 slov (napr. „Upracte chladničku pred Vianocami“), podnadpis 3–7 slov (napr. „5 krokov k voľným policiam“).
        Scéna: fotka k téme, stredoeurópske prostredie, bez ľudí, rúk, telefónov a značiek.
      - Pozri si `assets/social/<id>.jpg` a nadpis aj podnadpis skontroluj **písmeno po písmene** vrátane diakritiky.
        Ak je v nich chyba alebo je na obrázku iný text, spusti skript znova (spolu najviac 3 pokusy). Ak sa nepodarí,
        odstráň pole `social` aj obrázok a napíš to v záverečnej správe.
      - Do poľa `social` v JSON článku doplň `fb` a `ig` (obyčajný text s prázdnymi riadkami `\n\n`, nie HTML):
        - 1. riadok: „Nový článok na blogu“ + emoji a háčik – otázka alebo situácia, ktorú čitateľ pozná,
        - 3–5 krátkych bodov s emoji na začiatku (najdôležitejšie rady z článku, žiadne nové tvrdenia),
        - veta „Celý postup nájdete v našom novom článku.“ (alebo podobná),
        - `fb`: potom `👉 https://shoppieapp.eu/sk/blog/<slovenský slug>.html`, `ig`: `Odkaz nájdete v profile 🔗`,
        - na koniec 5–8 hashtagov bez diakritiky, vždy `#shoppie #slovensko` (napr. `#vianoce #menejodpadu`).
        - Vykanie, spolu najviac 700 znakov; funkcie Shoppie len zo zoznamu nižšie.
7. Spusti `python3 _blog/check.py …` a `python3 _blog/build.py`.
8. Ďalší postup (schválenie alebo zverejnenie) určuje zadanie úlohy.

## Nemecká verzia (DE) – pokyn používateľa 6. 12. 2026

Nemecký web (`/de/`) oslovuje ľudí v **Nemecku a Rakúsku**. Nemčina **nie je povinná**. Píš ju len vtedy, keď téma
naozaj platí aj pre čitateľa v DE/AT:

- **DE áno:** trvanlivosť a skladovanie potravín, mrazenie a rozmrazovanie, menej vyhadzovania jedla, šetrenie pri nákupe,
  plánovanie nákupov a jedálnička, hotové nákupné zoznamy (s nemeckými/rakúskymi jedlami), všeobecné návody
  (napr. „Mindesthaltbarkeitsdatum vs. Verbrauchsdatum“, „Wie lange hält gekochter Reis“, „Wocheneinkauf planen“),
  návody na Shoppie.
- **DE nie:** lokálne slovenské a české témy – ceny a výdavky v SK/CZ (ŠÚ SR, ČSÚ, Index košíka), slovenské/české sviatky,
  zvyky a jedlá (kapustnica, kapor na Štedrý deň ako hlavná téma), otváracie hodiny a akcie slovenských/českých obchodov,
  lehoty či pravidlá podľa slovenského alebo českého práva (napr. vrátenie tovaru, reklamácie).
- Ak je téma len čiastočne vhodná, DE napíš, iba ak z nej vieš urobiť plnohodnotný článok pre DE/AT (vlastné reálie,
  nemecké/rakúske zdroje). Inak DE vynechaj – radšej žiadna nemčina ako preklad slovenských reálií.

Ak článok `"de"` má, platia preň všetky kontroly `check.py` ako pre ostatné jazyky a rovnaké polia (slug bez diakritiky: ä→ae, ö→oe, ü→ue, ß→ss; title max. 65 znakov; popis 110–160; 600–900 slov;
3–5 FAQ; vlastné hlavné kľúčové slovo, ako ho ľudia píšu v Google.de / Google.at).

- **Vykanie „Sie/Ihr/Ihnen“**, nikdy du/dich/dein (`check.py` to kontroluje). O nás „wir“. Úvodzovky „…“,
  čísla po nemecky (2,5 kg; 1.000; 4 °C; 11 %), ceny v **eurách** („12 €“).
- **Obsah prispôsob čitateľom v DE/AT**, nie doslovný preklad: nemecké a rakúske zvyklosti (napr. Plätzchen,
  Stollen, Raclette, Adventskalender; Pfand na fľaše; Mindesthaltbarkeitsdatum vs. Verbrauchsdatum), obchody v DE/AT
  len všeobecne alebo s overeným zdrojom (Aldi, Lidl, Rewe, Edeka, Billa, Spar…), sviatky a otváracie hodiny podľa DE/AT
  (zákon o otváracích hodinách sa líši podľa spolkovej krajiny – nič nepaušalizuj).
- **Slovenské a české údaje** (ceny v SK/CZ, ŠÚ SR, ČSÚ, slovenské zvyky, Index košíka) v nemčine buď vynechaj,
  alebo ich **jasne označ** („in der Slowakei“, „Daten aus der Slowakei und Tschechien“). Nikdy ich nevydávaj za nemecké.
  Ak máš nemecké/rakúske čísla, ber ich z Destatis, Statistik Austria, Eurostat, BMEL/BMLUK, Verbraucherzentrale a uveď odkaz.
- **Jedlo:** platí sekcia „Bezpečnosť potravín“ – len zdroje EÚ. Pre nemčinu sú vhodné **BfR** (bfr.bund.de),
  **BZfE** (bzfe.de), **AGES** (ages.at), BMEL/„Zu gut für die Tonne“ (zugutfuerdietonne.de), Verbraucherzentrale, EFSA.
  Aj nemecká verzia musí mať aspoň 2 odkazy na rôzne zdroje EÚ, ak uvádza teploty alebo lehoty.
- **Aplikácia je od verzie 1.2 aj po nemecky.** Tlačidlá a menu v nemeckom texte píš po nemecky tak, ako sú v aplikácii
  (rovnaké názvy ako v nemeckých návodoch `_navody/*.json`, kľúč `de`). Kartu s App Store pridá šablóna sama.
- Odkazy v nemeckom texte: `../` (úvod), `../support.html`, `../funkcie/<de-slug>.html`, `../navody/<de-slug>.html`,
  iný článok len ak má nemeckú verziu (`<de-slug>.html`).

## Témy (striedaj ich)

1. **Tipy na nákup a šetrenie:** plánovanie, porovnávanie cien, týždenný nákup, nákup pre rodinu, nakupovanie s deťmi.
2. **Zľavy a akcie:** Black Friday, Cyber Monday, povianočné a januárové výpredaje, letáky, ako nakupovať v zľavách
   bez zbytočných nákupov. Píš ich 1–3 týždne pred akciou (Black Friday budúceho roka v októbri).
3. **Ekonomika domácnosti:** rodinný rozpočet na potraviny, koľko stojí jedlo pre domácnosť v SK a CZ, ako znížiť
   výdavky, metóda obálok, koľko eur stojí vyhodené jedlo. Len praktické rady o domácnosti, **žiadne rady o investovaní,
   úveroch ani finančných produktoch.** Shoppie nemá rozpočet. Od 1.2 má štatistiky výdavkov a odhad nákupu (vždy len orientačné, „asi“) – spomeň ich len tak, ako sú opísané nižšie, nikdy ako rozpočet.
4. **Hotové nákupné zoznamy:** „Nákupný zoznam na [Vianoce / guláš / grilovačku / týždenný nákup pre 4-člennú rodinu /
   chatu / sťahovanie …]“. Zoznam ako odrážky `ul` rozdelené podľa kategórií (`h2`/`h3`), s množstvami, ktoré
   si čitateľ upraví. Pridaj aj tip, ako zoznam použiť v Shoppie, ale len funkciami zo zoznamu nižšie
   (napr. štítok „Vianoce“, koliesko obľúbených, pravidelné položky). **Netvrď, že sa zoznam dá do Shoppie
   naimportovať alebo zdieľať z webu** – to zatiaľ nejde.
5. **Spotreba a menej vyhadzovania jedla:** skladovanie, dátumy spotreby, mrazenie, zvyšky.
6. **Sezónne témy** (sviatky, grilovanie, návrat do školy, Veľká noc, chata). Píš ich **2–3 týždne vopred**.
7. **Návody na Shoppie** (ako využiť funkciu na konkrétnu situáciu). Najviac **1 z 5 článkov**.

Pri 1–2 článkoch denne je ľahké písať takmer to isté. Každý článok musí mať **vlastnú otázku a vlastné hlavné
kľúčové slovo**; `check.py` zastaví článok s rovnakým kľúčovým slovom, podobným nadpisom alebo podobným textom.
Ak téma už existuje, zvoľ iný uhol (iná cieľová skupina, iná situácia, iný zoznam) alebo inú tému.

## Kvalita pred počtom (najdôležitejšie pravidlo)

Článok vyjde, len ak je pre čitateľa naozaj hodnotný. Radšej žiadny článok ako priemerný. Google trestá veľa
podobného obsahu bez pridanej hodnoty a slabé články ťahajú dole celý web.

Každý článok musí mať **aspoň 3 z týchto vecí**:
- konkrétny postup, ktorý čitateľ hneď použije (kroky, kontrolný zoznam, hotový zoznam s množstvami),
- vlastnú tabuľku alebo výpočet (napr. koľko stojí, koľko ušetríte, ako dlho vydrží), s uvedeným postupom výpočtu,
- aktuálne čísla pre SK a CZ zo spoľahlivých zdrojov s odkazom,
- miestne reálie (slovenské a české obchody, sviatky, zvyky, ceny v eurách a korunách),
- odpoveď na otázku, ktorú najlepšie články v Google vynechali alebo vysvetľujú zle.

Pred `check.py` si článok prečítaj ako čitateľ a odpovedz si úprimne:
1. Dozvie sa čitateľ niečo, čo v prvých 3 výsledkoch Google nenájde? Čo konkrétne?
2. Je každý odsek užitočný? Vyhoď úvodné frázy, opakovanie a všeobecné rady („plánujte dopredu“) bez konkrétneho návodu.
3. Sedí každé číslo a fakt so zdrojom? Žiadne odhady vydávané za fakty.
4. Odporučil by si ten článok kamarátovi?

Ak je odpoveď na 1 alebo 4 „nie“, článok prepracuj, alebo zvoľ inú tému. Ak ani potom nie je hodnotný,
**nič nezverejňuj** a v správe napíš, prečo si článok vynechal a aké témy navrhuješ.

## Bezpečnosť potravín (pokyn používateľa 6. 12. 2026)

Píšeme pre ľudí na Slovensku a v Česku, preto pri jedle platia **pravidlá a odporúčania EÚ**. Rady z USA alebo
Veľkej Británie u nás nemusia platiť (napr. vajcia sa v USA umývajú, v EÚ nie – iné skladovanie aj lehoty).

- Článok o skladovaní, trvanlivosti, mrazení, rozmrazovaní, príprave alebo surových potravinách má v JSON
  `"food": true`. Web pod ním automaticky zobrazí upozornenie a odkaz na Právne upozornenie (`legal.html`).
- **Čísla o bezpečnosti** (dni v chladničke, teploty, doba v mrazničke, teplota vo vnútri mäsa, „po dátume ešte…“)
  ber **len zo zdrojov EÚ**:
  - EÚ: EFSA (efsa.europa.eu), legislatíva EUR-Lex, Európska komisia (food.ec.europa.eu),
  - SK: ŠVPS SR (svps.sk), ÚVZ SR (uvzsr.sk), MPRV SR; CZ: SZPI (szpi.gov.cz), SZÚ (szu.cz), bezpecnostpotravin.cz,
  - úrady iných štátov EÚ: BfR, AGES, FSAI, ANSES, Livsmedelsverket a pod.
- **Nikdy** nepoužívaj ako zdroj úrady mimo EÚ (USDA/FSIS, FDA, foodsafety.gov, CDC, UK FSA, NHS, Food Standards
  Scotland, Kanada, Austrália…). `check.py` článok s takým odkazom odmietne.
- Článok, ktorý uvádza teploty alebo lehoty skladovania, musí mať v každom jazyku aspoň **2 odkazy na rôzne zdroje EÚ**.
- Ak sa zdroje líšia, uveď **opatrnejšiu hodnotu** (kratšia lehota, vyššia teplota pri tepelnej úprave).
  Ak číslo v zdroji EÚ nenájdeš, neuvádzaj ho – napíš všeobecnú radu a odkáž na pokyny výrobcu na obale.
- Pri surovom mäse, rybách, vajciach, nepasterizovanom mlieku a klíčkoch vždy spomeň rizikové skupiny (tehotné ženy,
  malé deti, starší ľudia, oslabená imunita) a že „spotrebujte do“ na obale má prednosť.
- Nikdy nepíš, že niečo je „určite bezpečné“; píš „podľa odporúčania <úradu>“.

## Štýl

- Dĺžka **600–900 slov** na jazyk (vrátane zhrnutia a FAQ).
  - Výnimka (používateľ 30. 12. 2026): článok, ktorý obsahuje celé recepty (suroviny a postup), má v JSON `"recipes": true`
    a smie mať do 1 400 slov. Pole nepoužívaj na predĺženie iných článkov.
- **Vykanie** v SK aj CS („skontrolujte“, „vaše zásoby“), o nás v množnom čísle („pripravili sme“).
  Nikdy tykanie. V angličtine prirodzené „you“.
- Na začiatku `summary`: krátka, priama odpoveď (tú citujú AI prehľady). Potom úvodný odsek, 4–7 nadpisov `h2`,
  odrážky alebo tabuľka tam, kde pomôžu, a **3–5 otázok vo FAQ** (formulované tak, ako sa ľudia pýtajú).
- **Štruktúra pre AI odpovede (ChatGPT, Perplexity, AI prehľady v Google):**
  - nadpisy `h2` formuluj ako otázky alebo jasné témy, ako ich ľudia hľadajú,
  - **prvý odsek pod každým `h2` je priama odpoveď na 40–60 slov**, ktorá dáva zmysel aj samostatne; detaily až potom,
  - v článku aspoň **2–3 konkrétne čísla so zdrojom** (odkaz), ideálne aktuálne dáta pre SK a CZ
    (Štatistický úrad SR, ČSÚ, Eurostat, ministerstvá, spotrebiteľské organizácie),
  - porovnania a postupy daj do tabuľky alebo číslovaného zoznamu,
  - dátum článku nikdy umelo neposúvaj.
- **Článok musí splniť, čo sľubuje (pokyn používateľa 30. 12. 2026).** Čo sľubuje nadpis, popis, medzinadpis alebo tabuľka,
  to musí v článku naozaj byť, alebo tam musí viesť odkaz. Pred zverejnením to skontroluj v každom jazyku.
  - „Recept“ znamená suroviny s množstvami aj postup. Samotný názov jedla nestačí. Ak recepty nepíšeš, píš „nápady na jedlá“.
  - Názvy jedál v tabuľke odkazujú na recept nižšie (`<h3 id="recept-…">` a `<a href="#recept-…">`).
  - Vzor: `_blog/posts/2026-12-25-zvysky-z-kacice-husi-krkovicky.json`.
- Hlavné kľúčové slovo v nadpise, v popise, v zhrnutí a v prvom odseku. Prirodzene, žiadne „vypchávanie“.
- Konkrétne a užitočné rady. Žiadne vymyslené štatistiky. Ak uvádzaš číslo alebo fakt, musí byť z dôveryhodného
  zdroja a pridaj naň odkaz.
- Shoppie spomeň prirodzene, najčastejšie v poslednej časti. Článok nesmie byť reklama.
- **Zrozumiteľnosť (pokyn používateľa 9. 12. 2026):** píš tak, aby článok pochopil každý bez odborného
  vzdelania – vo všetkých jazykoch, v nadpisoch, zhrnutí, tabuľkách aj FAQ.
  - Odborné a cudzie slová (napr. akrylamid, solanín, glykoalkaloidy, mikroorganizmy) nepoužívaj. Opíš ich
    bežnými slovami a povedz, prečo je to dôležité (namiesto „solanín“: „prirodzený jed v zelených zemiakoch,
    od ktorého môže byť zle od žalúdka“; namiesto „akrylamid“: „látka, ktorá môže škodiť zdraviu a vzniká pri
    pečení a vyprážaní do hneda“).
  - Ak sa slovo nedá vynechať (napr. salmonela), hneď pri ňom krátko vysvetli, čo to je.
  - Čísla zo štúdií (rozsahy percent, mg/kg a pod.) nepreberaj bez vysvetlenia – napíš, čo z nich plynie pre
    čitateľa („šúpanie pomôže, varenie len málo“). Čísla nechaj tam, kde ich človek priamo použije (teplota
    v chladničke, počet dní, gramy na osobu). Zdroj v odkaze ostáva.
  - Pred zverejnením si každý odsek prečítaj očami bežného čitateľa.

## Čo Shoppie naozaj vie (spomínaj LEN toto)

- Nákupný zoznam pre iPhone s iOS 26, zadarmo, bez reklám, bez registrácie.
- Rýchle pridávanie: asi 540 bežných produktov, sám ich zaradí do kategórie, pridáte aj množstvo.
- Koliesko obľúbených (podržanie +), obsah si nastavíte sami. Dva vzhľady: „Viac položiek“ (7) a „Celé názvy“ (5).
- Vymazanie viacerých položiek naraz: ••• → Vybrať → Vymazať vybrané (aj v Spotrebe).
- Návrhy: učí sa z vašich nákupov a navrhne, čo asi dochádza.
- Štítky (od 1.2): jeden zoznam pre celú domácnosť, veci označíte štítkom (napr. 🎄 Vianoce) a jedným ťuknutím nad zoznamom zobrazíte len ich. Viac zoznamov v 1.2 už nie je – **nepíš „samostatný zoznam / separate list / eigene Liste“**, píš „označte štítkom“ (CS „štítkem“, EN „tag“, DE „Tag“).
- Dokončenie nákupu → História (obchod, počet položiek), potiahnutím doprava položku znova pridáte.
- Sken bločku: rozpozná produkty aj ceny vrátane zliav, priamo v iPhone, aj offline. Pri neistom riadku ponúkne
  „Možno niečo iné?“; opravu si pre daný obchod zapamätá (len v tomto iPhone).
- Spotreba: kúpené potraviny sa objavia samy s odhadovaným dátumom spotreby (dá sa upraviť); ráno pripomenie,
  čo treba zjesť; potraviny po dátume môže automaticky odstrániť (vypnuté v predvolenom stave).
- Pravidelné položky: v zvolený deň sa pridajú do zoznamu samy.
- Záruky aj s fotkou bločku a pripomienkou pred koncom.
- Spoločná domácnosť cez iCloud: členovia vidia zoznamy, históriu, Spotrebu, pravidelné položky, predajne,
  vlastné ceny a vernostné karty, zmeny hneď. Keď niekto pridá položky, ostatní dostanú jedno spoločné upozornenie.
- Režim v obchode (od verzie 1.2): v potravinách sa zoznam zoradí podľa oddelení predajne, riadky sa zväčšia,
  obrazovka nezhasne; poradie sa naučí pri každej predajni zvlášť. Predvolene sa spúšťa tlačidlom nad zoznamom
  („Spustiť režim v obchode“), dá sa nastaviť aj automaticky. Poloha len pri otvorenej aplikácii, neukladá sa.
- Nákup na zamknutej obrazovke a v Dynamic Island počas režimu v obchode (ďalšie položky, odškrtnutie bez odomknutia).
- Widget na plochu (malý a veľký), položky sa dajú odškrtnúť priamo z plochy.
- Poznámky k položkám (značka, príchuť).
- Recept do zoznamu: Zdieľať → Shoppie (stránka, odkaz, text, obrázok), suroviny skontrolujete a pridáte; recepty sa neukladajú.
- Odhad nákupu: orientačná cena pod zoznamom (zabudované ceny asi 540 produktov pre SK, CZ v Kč, DE a AT
  s vlastnými € cenami + ceny z bločkov, vlastná cena). Mena podľa krajiny iPhonu.
- Vernostné karty (od 1.2): karty obchodov v Shoppie (Nastavenia → Vernostné karty); pridáte naskenovaním, z fotky
  či snímky obrazovky alebo prepísaním čísla; viac kariet naraz zo snímok obrazovky (napr. z Klarna/Stocard, tie export
  nemajú). V režime v obchode sa pri známom obchode ponúkne „Ukázať kartu …“. 51 obchodov SK/CZ/AT/DE/HU/PL, všetky s logom,
  aj Payback; karty má celá
  domácnosť. Shoppie NIE JE prepojené s vernostnými programami (nezbiera body, nie je partnerom obchodov).
- Štatistiky výdavkov: História → ikona grafu (nákupy, položky, minuté peniaze za mesiac, 3 mesiace, rok; z bločkov,
  nákupy bez bločku odhadne s „asi“; Nastavenia → História → Útrata v štatistikách).
- Slovenčina, čeština, angličtina, nemčina (od 1.2); tmavý režim; VoiceOver a veľké písmo; režim na šírku; iPhone Duo.
- Súkromie: nič nezbiera, žiadne účty ani server, všetko je v iPhone a v súkromnom iCloude.

**Nikdy netvrď**, že Shoppie má: mesačný rozpočet, presné ceny konkrétnych obchodov či porovnávanie cien,
Apple Watch, Android, web, Mac, export, zdieľanie cez odkaz, účet či prihlásenie.
Niektoré z týchto vecí sú v pláne („Čo chystáme“), ale **nesľubuj ich ani nespomínaj ako hotové**.
Odhad nákupu je vždy len orientačný.

## Odkaz na App Store

Šablóna pridá na koniec článku kartu „Vyskúšajte Shoppie“ s odznakom App Store sama. Do textu ho nepridávaj.

## Vyhľadávanie na webe (30. 12. 2026)

Lupa v hlavičke a pole na blogu (`assets/search.js`). Zoznam stránok `<jazyk>/blog/search.json` vytvára `build.py`
automaticky na konci (`_blog/search_index.py`), nič sa nepridáva ručne – pri commite článku ho len pribaľte.
