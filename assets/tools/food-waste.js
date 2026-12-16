/* Kalkulačka: koľko jedla vyhadzuje domácnosť (v eurách / korunách za rok). Beží v prehliadači, nič neodosiela.
   Odhad: výdavky na potraviny × podiel vyhodeného jedla. Východisko 11 % (WRAP UK 2021/22: ~12 %, JRC EÚ),
   upravené podľa návykov. Hmotnosť ≈ suma / 2,5 €/kg (FUSIONS 2016 ~2,1 €/kg v cenách 2012, upravené o infláciu). */
(function () {
  var root = document.getElementById('tool');
  if (!root) return;
  var lang = root.getAttribute('data-lang') || 'sk';

  var T = {
    sk: {
      cur: '€', perKg: 2.5, spend: 112,
      people: 'Koľko ľudí je v domácnosti', spendL: 'Koľko minie jeden človek mesačne na potraviny (€)',
      spendHint: 'Priemer na Slovensku je 112 € (Štatistický úrad SR, 2025).',
      q: [
        ['Ako často vyhodíte pečivo alebo chlieb?', ['Skoro nikdy', 'Občas', 'Často']],
        ['Ako často sa vám pokazí ovocie alebo zelenina?', ['Skoro nikdy', 'Občas', 'Často']],
        ['Ako často vyhodíte zvyšky uvareného jedla?', ['Skoro nikdy', 'Občas', 'Často']],
        ['Pred nákupom si pozriete chladničku a píšete zoznam?', ['Vždy', 'Občas', 'Skoro nikdy']]
      ],
      calc: 'Vypočítať', err: 'Zadajte sumu, ktorú minie jeden človek mesačne na potraviny, napríklad 112.',
      res: 'Vaša domácnosť podľa odhadu vyhodí jedlo za', year: 'ročne', perPerson: 'na osobu', month: 'mesačne',
      kg: 'To je asi {kg} kg jedla na osobu za rok.',
      cmp: 'Pre porovnanie: podľa Eurostatu vyhodila domácnosť na Slovensku v roku 2024 priemerne 49 kg jedla na osobu (v predošlých rokoch 65 kg), v Česku 60 kg a v EÚ 69 kg.',
      share: 'Odhad: približne {p} % z toho, čo minete na potraviny.',
      tipsH: 'Kde ušetríte najviac',
      tips: [
        'Pečivo zamrazte hneď po kúpe a rozmrazujte po kúskoch. Chlieb v mrazničke vydrží asi 3 mesiace.',
        'Ovocie a zeleninu kupujte na 2–3 dni a mäkké plody dajte navrch. Pozrite si, <a href="trvanlivost-potravin.html">ako dlho vydrží</a> ktorá potravina.',
        'Varte menšie porcie. Uvarené jedlo zjedzte do 2 dní, alebo ho dovtedy zamrazte.',
        'Pred nákupom pozrite do chladničky a píšte si zoznam. Pomôže aj <a href="nakupny-zoznam-z-receptov.html">nákupný zoznam z receptov</a> na celý týždeň.'
      ],
      app: 'V aplikácii Shoppie vidíte v časti <a href="../funkcie/spotreba.html">Spotreba</a>, čo treba zjesť najskôr, a ráno vám to pripomenie.',
      note: 'Ide o odhad, nie o meranie. Presnejšie číslo zistíte, ak si týždeň zapisujete, čo vyhodíte.'
    },
    cs: {
      cur: 'Kč', perKg: 62, spend: 3340,
      people: 'Kolik lidí je v domácnosti', spendL: 'Kolik utratí jeden člověk měsíčně za potraviny (Kč)',
      spendHint: 'Průměr v Česku je asi 3 340 Kč (ČSÚ, rodinné účty 2025).',
      q: [
        ['Jak často vyhodíte pečivo nebo chleba?', ['Skoro nikdy', 'Občas', 'Často']],
        ['Jak často se vám zkazí ovoce nebo zelenina?', ['Skoro nikdy', 'Občas', 'Často']],
        ['Jak často vyhodíte zbytky uvařeného jídla?', ['Skoro nikdy', 'Občas', 'Často']],
        ['Před nákupem se podíváte do lednice a píšete seznam?', ['Vždy', 'Občas', 'Skoro nikdy']]
      ],
      calc: 'Spočítat', err: 'Zadejte částku, kterou utratí jeden člověk měsíčně za potraviny, například 3 340.',
      res: 'Vaše domácnost podle odhadu vyhodí jídlo za', year: 'ročně', perPerson: 'na osobu', month: 'měsíčně',
      kg: 'To je asi {kg} kg jídla na osobu za rok.',
      cmp: 'Pro srovnání: podle Eurostatu vyhodila domácnost v Česku v roce 2024 průměrně 60 kg jídla na osobu, na Slovensku 49 kg a v EU 69 kg.',
      share: 'Odhad: přibližně {p} % z toho, co utratíte za potraviny.',
      tipsH: 'Kde ušetříte nejvíc',
      tips: [
        'Pečivo zamrazte hned po nákupu a rozmrazujte po kouscích. Chléb v mrazáku vydrží asi 3 měsíce.',
        'Ovoce a zeleninu kupujte na 2–3 dny a měkké plody dejte navrch. Podívejte se, <a href="trvanlivost-potravin.html">jak dlouho vydrží</a> která potravina.',
        'Vařte menší porce. Uvařené jídlo snězte do 2 dnů, nebo ho do té doby zamrazte.',
        'Před nákupem se podívejte do lednice a pište si seznam. Pomůže i <a href="nakupni-seznam-z-receptu.html">nákupní seznam z receptů</a> na celý týden.'
      ],
      app: 'V aplikaci Shoppie vidíte v části <a href="../funkcie/spotreba.html">Spotřeba</a>, co je potřeba sníst nejdřív, a ráno vám to připomene.',
      note: 'Jde o odhad, ne o měření. Přesnější číslo zjistíte, když si týden zapisujete, co vyhodíte.'
    },
    en: {
      cur: '€', perKg: 2.5, spend: 112,
      people: 'How many people live in your household', spendL: 'How much one person spends on food per month (€)',
      spendHint: 'The Slovak average is €112 (Statistical Office of the Slovak Republic, 2025).',
      q: [
        ['How often do you throw away bread or pastries?', ['Hardly ever', 'Sometimes', 'Often']],
        ['How often does fruit or veg go off?', ['Hardly ever', 'Sometimes', 'Often']],
        ['How often do you throw away cooked leftovers?', ['Hardly ever', 'Sometimes', 'Often']],
        ['Do you check the fridge and write a list before shopping?', ['Always', 'Sometimes', 'Hardly ever']]
      ],
      calc: 'Calculate', err: 'Please enter how much one person spends on food per month, for example 112.',
      res: 'Your household throws away food worth an estimated', year: 'a year', perPerson: 'per person', month: 'a month',
      kg: 'That is about {kg} kg of food per person a year.',
      cmp: 'For comparison, Eurostat puts average household food waste in 2024 at 69 kg per person in the EU, 60 kg in Czechia and 49 kg in Slovakia.',
      share: 'Estimate: about {p}% of what you spend on food.',
      tipsH: 'Where you can save the most',
      tips: [
        'Freeze bread straight after buying and thaw it slice by slice. Bread keeps about 3 months in the freezer.',
        'Buy fruit and veg for 2–3 days at a time and keep soft fruit on top. Check <a href="how-long-does-food-last.html">how long each food lasts</a>.',
        'Cook smaller portions. Eat cooked food within 2 days, or freeze it before then.',
        'Check the fridge and write a list before you shop. A <a href="shopping-list-from-recipes.html">shopping list from recipes</a> for the whole week helps too.'
      ],
      app: 'In the Shoppie app, <a href="../funkcie/food-expiry-tracker.html">Pantry</a> shows what to eat first and reminds you in the morning.',
      note: 'This is an estimate, not a measurement. Note down what you throw away for a week for a more accurate figure.'
    },
    de: {
      cur: '€', perKg: 2.5, spend: 167,
      people: 'Wie viele Personen leben in Ihrem Haushalt?', spendL: 'Wie viel gibt eine Person im Monat für Lebensmittel aus (€)?',
      spendHint: 'In Deutschland sind es im Schnitt rund 167 € pro Person: 335 € je Haushalt und Monat für Nahrungsmittel (Destatis, EVS 2023) bei 2,01 Personen je Haushalt (Destatis, Mikrozensus 2025).',
      q: [
        ['Wie oft werfen Sie Brot oder Brötchen weg?', ['Fast nie', 'Manchmal', 'Oft']],
        ['Wie oft verdirbt bei Ihnen Obst oder Gemüse?', ['Fast nie', 'Manchmal', 'Oft']],
        ['Wie oft werfen Sie gekochte Reste weg?', ['Fast nie', 'Manchmal', 'Oft']],
        ['Schauen Sie vor dem Einkauf in den Kühlschrank und schreiben eine Liste?', ['Immer', 'Manchmal', 'Fast nie']]
      ],
      calc: 'Berechnen', err: 'Bitte geben Sie ein, wie viel eine Person im Monat für Lebensmittel ausgibt, zum Beispiel 167.',
      res: 'Ihr Haushalt wirft nach unserer Schätzung Lebensmittel in diesem Wert weg:', year: 'pro Jahr', perPerson: 'pro Person', month: 'pro Monat',
      kg: 'Das sind etwa {kg} kg Lebensmittel pro Person und Jahr.',
      cmp: 'Zum Vergleich: Laut Eurostat warfen Haushalte in der EU 2024 im Schnitt 69 kg Lebensmittel pro Person weg, in Österreich ebenfalls 69 kg. Für Deutschland gibt es für 2024 noch keinen Wert, 2023 waren es 76 kg.',
      share: 'Schätzung: etwa {p} % dessen, was Sie für Lebensmittel ausgeben.',
      tipsH: 'Wo Sie am meisten sparen',
      tips: [
        'Frieren Sie Brot gleich nach dem Kauf ein und tauen Sie es scheibenweise auf. Im Gefrierfach hält Brot etwa 3 Monate.',
        'Kaufen Sie Obst und Gemüse für 2–3 Tage und legen Sie weiche Früchte nach oben. Sehen Sie nach, <a href="wie-lange-halten-lebensmittel.html">wie lange welches Lebensmittel hält</a>.',
        'Kochen Sie kleinere Portionen und frieren Sie Reste rechtzeitig ein. Gekochtes hält im Kühlschrank etwa 2 Tage.',
        'Schauen Sie vor dem Einkauf in den Kühlschrank und schreiben Sie eine Liste. Auch eine <a href="einkaufsliste-aus-rezepten.html">Einkaufsliste aus Rezepten</a> für die ganze Woche hilft.'
      ],
      app: 'In der Shoppie-App zeigt Ihnen der <a href="../funkcie/vorrat-ablaufdatum.html">Vorrat</a> (<strong>Pantry</strong>), was Sie zuerst essen sollten, und erinnert Sie morgens daran.',
      note: 'Das ist eine Schätzung, keine Messung. Genauer wird es, wenn Sie eine Woche lang notieren, was Sie wegwerfen.'
    }
  }[lang];

  // Úprava podielu vyhodeného jedla (percentuálne body) podľa odpovedí
  var ADJ = [[-1, 0, 3], [-2, 0, 4], [-1, 0, 3], [-2, 0, 2]];
  var BASE = 11;

  function fmt(n) { return Math.round(n).toLocaleString({ en: 'en-GB', de: 'de-DE' }[lang] || lang); }
  function money(n) { return lang === 'en' ? T.cur + fmt(n) : fmt(n) + ' ' + T.cur; }

  root.innerHTML =
    '<div class="tool-grid">' +
    '<div><label for="fw-p">' + T.people + '</label><input type="number" id="fw-p" min="1" max="15" value="2" inputmode="numeric"></div>' +
    '<div><label for="fw-s">' + T.spendL + '</label><input type="text" id="fw-s" value="' + T.spend + '" inputmode="decimal" autocomplete="off" aria-describedby="fw-sh">' +
    '<p class="meta" id="fw-sh">' + T.spendHint + '</p></div></div>' +
    T.q.map(function (q, i) {
      return '<fieldset><legend>' + q[0] + '</legend><div class="choice">' + q[1].map(function (o, j) {
        return '<label><input type="radio" name="fw-q' + i + '" value="' + j + '"' + (j === 1 ? ' checked' : '') + '><span>' + o + '</span></label>';
      }).join('') + '</div></fieldset>';
    }).join('') +
    '<div class="tool-actions"><button type="button" class="btn" id="fw-go">' + T.calc + '</button></div>' +
    '<div id="fw-out" class="tool-out"></div>';

  document.getElementById('fw-go').onclick = function () {
    var people = Math.max(1, Math.min(15, parseInt(document.getElementById('fw-p').value, 10) || 1));
    // Sumu berieme s desatinnou čiarkou aj bodkou (12,50 aj 12.50); medzery medzi tisícami ignorujeme.
    var spendIn = document.getElementById('fw-s');
    var spend = parseFloat(String(spendIn.value).replace(/\s/g, '').replace(',', '.'));
    var out = document.getElementById('fw-out');
    if (!(spend > 0)) {
      // Výsledok aj chybu ohlásime raz – presunom fokusu na krátku správu (bez aria-live, aby sa neohlasovalo dvakrát).
      spendIn.setAttribute('aria-invalid', 'true');
      out.innerHTML = '<p class="tool-result" id="fw-err" tabindex="-1">' + T.err + '</p>';
      out.querySelector('#fw-err').focus();
      return;
    }
    spendIn.removeAttribute('aria-invalid');
    if (window.shoppieTrack) shoppieTrack('tool_use', {tool: 'food_waste', action: 'calculate', people: people, spend_eur: (function (e) { return e < 100 ? 'do 100' : e < 200 ? '100-199' : e < 400 ? '200-399' : '400+'; })(T.cur === '€' ? spend : spend / 25)});
    var share = BASE, worst = -1, worstAdj = -99, ans = [];
    for (var i = 0; i < 4; i++) {
      var v = +(root.querySelector('input[name="fw-q' + i + '"]:checked') || { value: 1 }).value;
      ans.push(v);
      share += ADJ[i][v];
      if (ADJ[i][v] > worstAdj) { worstAdj = ADJ[i][v]; worst = i; }
    }
    share = Math.max(4, Math.min(25, share));
    var yearly = people * spend * 12 * share / 100;
    if (window.shoppieTrack) shoppieTrack('tool_result', {tool: 'food_waste', share: Math.round(share)});
    var perPerson = yearly / people;
    var kg = perPerson / T.perKg;
    // Tipy: najprv oblasť s najhoršou odpoveďou, potom ostatné „často“ / „skoro nikdy“
    var order = [worst].concat([0, 1, 2, 3].filter(function (i) { return i !== worst && ans[i] === 2; }));
    if (order.length < 2) order = order.concat([0, 1, 2, 3].filter(function (i) { return order.indexOf(i) === -1; }).slice(0, 2 - order.length));
    out.innerHTML = '<p class="tool-result">' + T.res + '</p>' +
      '<p class="tool-big">' + money(yearly) + ' <span class="tl-count">' + T.year + '</span></p>' +
      '<p class="tool-result">' + money(yearly / 12) + ' ' + T.month + ' · ' + money(perPerson) + ' ' + T.perPerson + ' ' + T.year + '</p>' +
      '<p>' + T.share.replace('{p}', share) + ' ' + T.kg.replace('{kg}', fmt(kg)) + '</p>' +
      '<p class="meta">' + T.cmp + '</p>' +
      '<h3>' + T.tipsH + '</h3><ul>' + order.map(function (i) { return '<li>' + T.tips[i] + '</li>'; }).join('') + '</ul>' +
      '<p>' + T.app + '</p><p class="meta">' + T.note + '</p>';
    out.querySelector('.tool-big').setAttribute('tabindex', '-1');
    out.querySelector('.tool-big').focus();
  };
})();
