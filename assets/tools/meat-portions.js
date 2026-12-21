/* Kalkulačka: koľko mäsa na osobu a pre koľko ľudí stačí kus mäsa. Beží v prehliadači, nič neodosiela.
   Hodnoty (surová váha, ktorú kupujete, na dospelého) z našich overených článkov:
   - Verbraucherzentrale: bez kosti 125–150 g, s kosťou 150–250 g, mleté 100–150 g, celá hydina 250–300 g,
     pri menu s polievkou/predjedlom asi 100 g (články „koľko mäsa na osobu“),
   - kačica a hus: 0,6 kg s bohatými prílohami, 0,9 kg pri malých prílohách (ckbk/James Peterson, MasterClass; článok „kačica na Vianoce“),
   - prílohy na osobu: zemiaky 175–200 g, ryža/cestoviny 60–80 g, zelenina 200–250 g, polievka 250 ml (Bádensko-Württembersko 2026).
   Deti do 10 rokov = polovica porcie dospelého. */
(function () {
  var root = document.getElementById('tool');
  if (!root) return;
  var lang = root.getAttribute('data-lang') || 'sk';

  // [s polievkou/predjedlom], [hlavné jedlo s prílohami], [hlavne mäso, málo príloh] – gramy na dospelého [od, do]
  var G = {
    boneless: [[100, 100], [125, 150], [150, 150]],
    bone: [[150, 150], [150, 250], [250, 250]],
    minced: [[100, 100], [100, 150], [150, 150]],
    poultry: [[250, 250], [250, 300], [300, 300]],
    duck: [[600, 600], [600, 900], [900, 900]]
  };
  var ORDER = ['boneless', 'cutlet', 'bone', 'minced', 'poultry', 'duck'];
  var KIND = { boneless: 'boneless', cutlet: 'boneless', bone: 'bone', minced: 'minced', poultry: 'poultry', duck: 'duck' };

  var T = {
    sk: {
      meat: 'Aké mäso', meats: { boneless: 'Pečienka, roláda, guláš (bez kosti)', cutlet: 'Rezne (bravčové, kuracie, morčacie)', bone: 'Krkovička alebo rebierka s kosťou', minced: 'Mleté mäso, fašírky', poultry: 'Celé kurča alebo morka', duck: 'Kačica alebo hus' },
      mode: 'Čo chcete vypočítať', modes: ['Koľko mäsa kúpiť', 'Pre koľko ľudí stačí'],
      adults: 'Dospelí', kids: 'Deti do 10 rokov', weight: 'Koľko mäsa máte (kg)',
      menu: 'Aké bude jedlo', menus: ['S polievkou alebo predjedlom', 'Hlavné jedlo s prílohami', 'Hlavne mäso, málo príloh'],
      buy: 'Kúpte', perAdult: 'Na dospelého rátame {g}, na dieťa polovicu. Ide o váhu, ktorú kupujete, nie hotové mäso na tanieri.',
      feeds: 'Z {w} kg sa naje', adultsW: ['dospelý', 'dospelí', 'dospelých'], kidsW: ['dieťa', 'deti', 'detí'], or: 'alebo', less: 'Na jedného dospelého to nestačí – potrebuje aspoň {g}.',
      err: 'Zadajte počet ľudí alebo hmotnosť mäsa, napríklad 4 alebo 2,5.',
      sidesH: 'K tomu prílohy pre {p}', sides: [['Zemiaky (príloha)', 175, 200, 'g'], ['alebo ryža či cestoviny (suché)', 60, 80, 'g'], ['Zelenina, kapusta', 200, 250, 'g'], ['Polievka', 250, 250, 'ml']],
      portions: ['porciu', 'porcie', 'porcií'],
      duck: { one: '1 kačica s hmotnosťou asi {kg} kg (alebo 2 menšie)', two: '2 kačice po {kg} kg alebo hus s hmotnosťou asi {all} kg', many: 'hus a kačica spolu, alebo viac kusov (kačice sa predávajú po 1,5–3 kg, husi po 3,5–6 kg)' },
      more: 'Viac v článkoch <a href="../blog/kolko-masa-na-osobu.html">Koľko mäsa na osobu</a> a <a href="../blog/kacica-na-vianoce.html">Kačica na Vianoce</a>.',
      app: 'Vypočítané množstvo si zapíšte do nákupného zoznamu v <a href="../">Shoppie</a> aj s poznámkou, napríklad „bravčové stehno na rezne, 6 plátkov“.'
    },
    cs: {
      meat: 'Jaké maso', meats: { boneless: 'Pečeně, roláda, guláš (bez kosti)', cutlet: 'Řízky (vepřové, kuřecí, krůtí)', bone: 'Krkovice nebo žebírka s kostí', minced: 'Mleté maso, karbanátky', poultry: 'Celé kuře nebo krůta', duck: 'Kachna nebo husa' },
      mode: 'Co chcete spočítat', modes: ['Kolik masa koupit', 'Pro kolik lidí stačí'],
      adults: 'Dospělí', kids: 'Děti do 10 let', weight: 'Kolik masa máte (kg)',
      menu: 'Jaké bude jídlo', menus: ['S polévkou nebo předkrmem', 'Hlavní jídlo s přílohami', 'Hlavně maso, málo příloh'],
      buy: 'Kupte', perAdult: 'Na dospělého počítáme {g}, na dítě polovinu. Jde o váhu, kterou kupujete, ne o hotové maso na talíři.',
      feeds: 'Z {w} kg se nají', adultsW: ['dospělý', 'dospělí', 'dospělých'], kidsW: ['dítě', 'děti', 'dětí'], or: 'nebo', less: 'Na jednoho dospělého to nestačí – potřebuje aspoň {g}.',
      err: 'Zadejte počet lidí nebo hmotnost masa, například 4 nebo 2,5.',
      sidesH: 'K tomu přílohy pro {p}', sides: [['Brambory (příloha)', 175, 200, 'g'], ['nebo rýže či těstoviny (suché)', 60, 80, 'g'], ['Zelenina, zelí', 200, 250, 'g'], ['Polévka', 250, 250, 'ml']],
      portions: ['porci', 'porce', 'porcí'],
      duck: { one: '1 kachna o hmotnosti asi {kg} kg (nebo 2 menší)', two: '2 kachny po {kg} kg nebo husa o hmotnosti asi {all} kg', many: 'husa a kachna dohromady, nebo více kusů (kachny se prodávají po 1,5–3 kg, husy po 3,5–6 kg)' },
      more: 'Více v článcích <a href="../blog/kolik-masa-na-osobu.html">Kolik masa na osobu</a> a <a href="../blog/kachna-na-vanoce.html">Kachna na Vánoce</a>.',
      app: 'Spočítané množství si zapište do nákupního seznamu v <a href="../">Shoppie</a> i s poznámkou, například „vepřová kýta na řízky, 6 plátků“.'
    },
    en: {
      meat: 'Type of meat', meats: { boneless: 'Roast, rolled joint, goulash (boneless)', cutlet: 'Schnitzel, cutlets (pork, chicken, turkey)', bone: 'Pork neck or ribs on the bone', minced: 'Minced meat, meatballs', poultry: 'Whole chicken or turkey', duck: 'Duck or goose' },
      mode: 'What do you want to work out', modes: ['How much meat to buy', 'How many people it feeds'],
      adults: 'Adults', kids: 'Children under 10', weight: 'How much meat you have (kg)',
      menu: 'What kind of meal', menus: ['With soup or a starter', 'Main course with sides', 'Mostly meat, few sides'],
      buy: 'Buy', perAdult: 'We count {g} per adult and half that per child. This is the weight you buy, not cooked meat on the plate.',
      feeds: '{w} kg feeds', adultsW: ['adult', 'adults', 'adults'], kidsW: ['child', 'children', 'children'], or: 'or', less: 'That is not enough for one adult – you need at least {g}.',
      err: 'Please enter the number of people or the weight of meat, for example 4 or 2.5.',
      sidesH: 'Sides for {p}', sides: [['Potatoes (side)', 175, 200, 'g'], ['or rice or pasta (dry)', 60, 80, 'g'], ['Vegetables, cabbage', 200, 250, 'g'], ['Soup', 250, 250, 'ml']],
      portions: ['portion', 'portions', 'portions'],
      duck: { one: '1 duck of about {kg} kg (or 2 smaller ones)', two: '2 ducks of {kg} kg each, or a goose of about {all} kg', many: 'a goose and a duck together, or several birds (ducks usually weigh 1.5–3 kg, geese 3.5–6 kg)' },
      more: 'More in our articles <a href="../blog/how-much-meat-per-person.html">How much meat per person</a> and <a href="../blog/how-much-duck-per-person.html">How much duck per person</a>.',
      app: 'Add the amount to your shopping list in <a href="../">Shoppie</a> with a note, for example “pork leg for schnitzel, 6 slices”.'
    },
    de: {
      meat: 'Welches Fleisch', meats: { boneless: 'Braten, Rouladen, Gulasch (ohne Knochen)', cutlet: 'Schnitzel (Schwein, Hähnchen, Pute)', bone: 'Nacken oder Rippchen mit Knochen', minced: 'Hackfleisch, Frikadellen', poultry: 'Ganzes Hähnchen oder Pute', duck: 'Ente oder Gans' },
      mode: 'Was möchten Sie berechnen', modes: ['Wie viel Fleisch kaufen', 'Für wie viele Personen'],
      adults: 'Erwachsene', kids: 'Kinder unter 10', weight: 'Wie viel Fleisch haben Sie (kg)',
      menu: 'Was für ein Essen', menus: ['Mit Suppe oder Vorspeise', 'Hauptgericht mit Beilagen', 'Vor allem Fleisch, wenig Beilagen'],
      buy: 'Kaufen Sie', perAdult: 'Wir rechnen {g} pro Erwachsenem und die Hälfte pro Kind. Gemeint ist das Einkaufsgewicht, nicht das fertige Fleisch auf dem Teller.',
      feeds: '{w} kg reichen für', adultsW: ['Erwachsenen', 'Erwachsene', 'Erwachsene'], kidsW: ['Kind', 'Kinder', 'Kinder'], or: 'oder', less: 'Das reicht nicht für einen Erwachsenen – nötig sind mindestens {g}.',
      err: 'Bitte geben Sie die Personenzahl oder das Fleischgewicht ein, zum Beispiel 4 oder 2,5.',
      sidesH: 'Beilagen für {p}', sides: [['Kartoffeln (Beilage)', 175, 200, 'g'], ['oder Reis bzw. Nudeln (roh)', 60, 80, 'g'], ['Gemüse, Kraut', 200, 250, 'g'], ['Suppe', 250, 250, 'ml']],
      portions: ['Portion', 'Portionen', 'Portionen'],
      duck: { one: '1 Ente mit etwa {kg} kg (oder 2 kleinere)', two: '2 Enten mit je {kg} kg oder eine Gans mit etwa {all} kg', many: 'Gans und Ente zusammen oder mehrere Tiere (Enten wiegen meist 1,5–3 kg, Gänse 3,5–6 kg)' },
      more: 'Mehr in unseren Artikeln <a href="../blog/wie-viel-fleisch-pro-person.html">Wie viel Fleisch pro Person</a> und <a href="../blog/gans-wie-viel-pro-person.html">Gans und Ente: wie viel pro Person</a>.',
      app: 'Tragen Sie die Menge mit einer Notiz in die Einkaufsliste in <a href="../">Shoppie</a> ein, zum Beispiel „Schweinekeule für Schnitzel, 6 Scheiben“.'
    }
  }[lang];

  var LOC = { en: 'en-GB', de: 'de-DE', cs: 'cs-CZ', sk: 'sk-SK' }[lang];
  function num(n, d) { return n.toLocaleString(LOC, { minimumFractionDigits: d || 0, maximumFractionDigits: d === undefined ? 2 : d }); }
  function plural(n, w) {
    if (lang === 'en' || lang === 'de') return n === 1 ? w[0] : w[1];
    return n === 1 ? w[0] : (n >= 2 && n <= 4 ? w[1] : w[2]);
  }
  function grams(a, b) { return (a === b ? num(a) : num(a) + '–' + num(b)) + ' g'; }
  function kg(x) { return num(Math.ceil(x * 20) / 20, 2).replace(/([,.]\d)0$/, '$1').replace(/[,.]0$/, ''); }
  function kgRange(a, b) { var A = kg(a), B = kg(b); return (A === B ? A : A + '–' + B) + ' kg'; }
  function parse(v) { return parseFloat(String(v).replace(/\s/g, '').replace(',', '.')); }

  root.innerHTML =
    '<div class="tool-grid"><div><label for="mp-m">' + T.meat + '</label><select id="mp-m">' +
    ORDER.map(function (k) { return '<option value="' + k + '"' + (k === 'cutlet' ? ' selected' : '') + '>' + T.meats[k] + '</option>'; }).join('') +
    '</select></div></div>' +
    '<fieldset><legend>' + T.mode + '</legend><div class="choice">' + T.modes.map(function (o, j) {
      return '<label><input type="radio" name="mp-mode" value="' + j + '"' + (j === 0 ? ' checked' : '') + '><span>' + o + '</span></label>';
    }).join('') + '</div></fieldset>' +
    '<div class="tool-grid" id="mp-people">' +
    '<div><label for="mp-a">' + T.adults + '</label><input type="number" id="mp-a" min="0" max="100" value="4" inputmode="numeric"></div>' +
    '<div><label for="mp-k">' + T.kids + '</label><input type="number" id="mp-k" min="0" max="100" value="2" inputmode="numeric"></div></div>' +
    '<div class="tool-grid" id="mp-weight" style="display:none">' +
    '<div><label for="mp-w">' + T.weight + '</label><input type="text" id="mp-w" value="2" inputmode="decimal" autocomplete="off"></div></div>' +
    '<fieldset><legend>' + T.menu + '</legend><div class="choice">' + T.menus.map(function (o, j) {
      return '<label><input type="radio" name="mp-menu" value="' + j + '"' + (j === 1 ? ' checked' : '') + '><span>' + o + '</span></label>';
    }).join('') + '</div></fieldset>' +
    '<div id="mp-out" class="tool-out" aria-live="polite"></div>';

  var tracked = false, ready = false;
  function val(name) { return +(root.querySelector('input[name="' + name + '"]:checked') || { value: 0 }).value; }

  function render() {
    var type = document.getElementById('mp-m').value;
    var mode = val('mp-mode'), menu = val('mp-menu');
    document.getElementById('mp-people').style.display = mode === 0 ? '' : 'none';
    document.getElementById('mp-weight').style.display = mode === 1 ? '' : 'none';
    var g = G[KIND[type]][menu];
    var out = document.getElementById('mp-out');
    var html;
    if (mode === 0) {
      var a = Math.max(0, Math.min(100, parseInt(document.getElementById('mp-a').value, 10) || 0));
      var k = Math.max(0, Math.min(100, parseInt(document.getElementById('mp-k').value, 10) || 0));
      var p = a + k / 2;
      if (!(p > 0)) { out.innerHTML = '<p class="tool-result">' + T.err + '</p>'; return; }
      var lo = p * g[0] / 1000, hi = p * g[1] / 1000;
      html = '<p class="tool-result">' + T.buy + '</p><p class="tool-big">' + kgRange(lo, hi) + '</p>' +
        '<p>' + T.perAdult.replace('{g}', grams(g[0], g[1])) + '</p>';
      if (KIND[type] === 'duck') {
        var d, t5 = Math.ceil(lo * 2) / 2;
        if (t5 <= 3) d = T.duck.one.replace('{kg}', kg(Math.max(1.5, t5)));
        else if (t5 <= 6) d = T.duck.two.replace('{kg}', kg(t5 / 2)).replace('{all}', kg(t5));
        else d = T.duck.many;
        html += '<p>→ ' + d + '</p>';
      }
      var pp = num(p, 1).replace(/[,.]0$/, '');
      html += '<h3>' + T.sidesH.replace('{p}', pp + ' ' + plural(p % 1 ? 2 : p, T.portions)) + '</h3><ul>' +
        T.sides.map(function (s) {
          var x = Math.ceil(p * s[1] / 50) * 50, y = Math.ceil(p * s[2] / 50) * 50, u = s[3];
          var big = y >= 1000, U = big ? (u === 'g' ? ' kg' : ' l') : ' ' + u;
          var f = function (v) { return big ? num(v / 1000, 2).replace(/([,.]\d)0$/, '$1').replace(/[,.]0$/, '') : num(v); };
          return '<li>' + s[0] + ': ' + (x === y ? f(x) : f(x) + '–' + f(y)) + U + '</li>';
        }).join('') + '</ul>';
    } else {
      var w = parse(document.getElementById('mp-w').value);
      if (!(w > 0)) { out.innerHTML = '<p class="tool-result">' + T.err + '</p>'; return; }
      var minA = Math.floor(w * 1000 / g[1] + 1e-9), maxA = Math.floor(w * 1000 / g[0] + 1e-9);
      if (maxA < 1) {
        html = '<p class="tool-result">' + T.less.replace('{g}', grams(g[0], g[0])) + '</p>';
      } else {
        var r = minA === maxA ? String(maxA) : minA + '–' + maxA;
        var rk = minA === maxA ? String(maxA * 2) : (minA * 2) + '–' + (maxA * 2);
        html = '<p class="tool-result">' + T.feeds.replace('{w}', num(w)) + '</p><p class="tool-big">' + r + ' ' + plural(maxA, T.adultsW) + '</p>' +
          '<p>' + T.or + ' ' + rk + ' ' + plural(maxA * 2, T.kidsW) + '. ' + T.perAdult.replace('{g}', grams(g[0], g[1])) + '</p>';
      }
    }
    out.innerHTML = html + '<p class="meta">' + T.more + '</p><p>' + T.app + '</p>';
    if (ready && !tracked && window.shoppieTrack) { tracked = true; shoppieTrack('tool_use', { tool: 'meat_portions', action: mode === 0 ? 'buy' : 'feeds', meat: type }); }
  }

  root.addEventListener('input', render);
  root.addEventListener('change', render);
  render();
  ready = true;
})();
