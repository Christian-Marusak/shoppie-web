/* Ako dlho vydrží potravina – vyhľadávanie v tabuľke. Údaje: odporúčania úradov EÚ (EFSA, Ruokavirasto, BfR, FSAI, AGES), kde číslo z EÚ nie je, „podľa údajov na obale“ (kód label: neotvorené balenie podľa dátumu, otvorené podľa údaja „po otvorení spotrebujte do…“). Hodnoty pri ovocí, zelenine a v mrazničke sú odporúčania pre kvalitu. Beží v prehliadači. */
(function () {
  var root = document.getElementById('tool');
  if (!root) return;
  var lang = root.getAttribute('data-lang') || 'sk';
  var up = root.getAttribute('data-up') || '../../';
  var LI = { sk: 0, cs: 1, en: 2, de: 7 }[lang] || 0;

  var T = {
    sk: {
      label: 'Hľadať potravinu', cat: 'Kategória', err: 'Vyhľadávanie sa nepodarilo načítať. Celú tabuľku nájdete nižšie.', ph: 'napr. šunka, ryža, jogurt…', all: 'Všetko',
      cats: { dairy: 'Mliečne a vajcia', meat: 'Mäso a ryby', cooked: 'Uvarené jedlo', bakery: 'Pečivo', produce: 'Ovocie a zelenina', pantry: 'Otvorené balenia' },
      fridge: 'Chladnička', freezer: 'Mraznička', pantry: 'Pri izbovej teplote', food: 'Potravina',
      label_txt: 'podľa údajov na obale', months: 'niekoľko mesiacov', no: 'neodporúča sa', ripe: 'kým nedozrejú', ripe7: 'po dozretí asi 7 dní', none: '—',
      none_found: 'Takú potravinu v tabuľke zatiaľ nemáme.', more: 'Podrobne', count: 'Počet potravín:',
      u: { d: ['deň', 'dni', 'dní'], w: ['týždeň', 'týždne', 'týždňov'], m: ['mesiac', 'mesiace', 'mesiacov'], y: ['rok', 'roky', 'rokov'] }
    },
    cs: {
      label: 'Hledat potravinu', cat: 'Kategorie', err: 'Vyhledávání se nepodařilo načíst. Celou tabulku najdete níže.', ph: 'např. šunka, rýže, jogurt…', all: 'Vše',
      cats: { dairy: 'Mléčné a vejce', meat: 'Maso a ryby', cooked: 'Uvařené jídlo', bakery: 'Pečivo', produce: 'Ovoce a zelenina', pantry: 'Otevřená balení' },
      fridge: 'Lednice', freezer: 'Mrazák', pantry: 'Při pokojové teplotě', food: 'Potravina',
      label_txt: 'podle údajů na obalu', months: 'několik měsíců', no: 'nedoporučuje se', ripe: 'dokud nedozrají', ripe7: 'po dozrání asi 7 dní', none: '—',
      none_found: 'Takovou potravinu v tabulce zatím nemáme.', more: 'Podrobně', count: 'Počet potravin:',
      u: { d: ['den', 'dny', 'dní'], w: ['týden', 'týdny', 'týdnů'], m: ['měsíc', 'měsíce', 'měsíců'], y: ['rok', 'roky', 'let'] }
    },
    en: {
      label: 'Search for a food', cat: 'Category', err: 'The search could not be loaded. You will find the full table below.', ph: 'e.g. ham, rice, yogurt…', all: 'All',
      cats: { dairy: 'Dairy & eggs', meat: 'Meat & fish', cooked: 'Cooked food', bakery: 'Bakery', produce: 'Fruit & veg', pantry: 'Opened packs' },
      fridge: 'Fridge', freezer: 'Freezer', pantry: 'Room temperature', food: 'Food',
      label_txt: 'as stated on the pack', months: 'several months', no: 'not recommended', ripe: 'until ripe', ripe7: 'about 7 days once ripe', none: '—',
      none_found: 'We don’t have that food in the table yet.', more: 'More', count: 'Foods:',
      u: { d: ['day', 'days', 'days'], w: ['week', 'weeks', 'weeks'], m: ['month', 'months', 'months'], y: ['year', 'years', 'years'] }
    },
    de: {
      label: 'Lebensmittel suchen', cat: 'Kategorie', err: 'Die Suche konnte nicht geladen werden. Die ganze Tabelle finden Sie weiter unten.', ph: 'z. B. Schinken, Reis, Joghurt…', all: 'Alle',
      cats: { dairy: 'Milchprodukte & Eier', meat: 'Fleisch & Fisch', cooked: 'Gekochtes', bakery: 'Brot & Backwaren', produce: 'Obst & Gemüse', pantry: 'Geöffnete Packungen' },
      fridge: 'Kühlschrank', freezer: 'Gefrierschrank', pantry: 'Raumtemperatur', food: 'Lebensmittel',
      label_txt: 'laut Angabe auf der Packung', months: 'mehrere Monate', no: 'nicht empfohlen', ripe: 'bis sie reif sind', ripe7: 'reif etwa 7 Tage', none: '—',
      none_found: 'Dieses Lebensmittel haben wir noch nicht in der Tabelle.', more: 'Mehr dazu', count: 'Lebensmittel:',
      u: { d: ['Tag', 'Tage', 'Tage'], w: ['Woche', 'Wochen', 'Wochen'], m: ['Monat', 'Monate', 'Monate'], y: ['Jahr', 'Jahre', 'Jahre'] }
    }
  }[lang];
  var CATS = ['dairy', 'meat', 'cooked', 'bakery', 'produce', 'pantry'];

  function plural(n, f) { return n === 1 ? f[0] : ((lang === 'sk' || lang === 'cs') && n >= 5 ? f[2] : f[1]); }
  function dur(code) {
    if (!code) return T.none;
    if (code === 'label') return T.label_txt;
    if (code === 'months') return T.months;
    if (code === 'no') return T.no;
    if (code === 'ripe') return T.ripe;
    if (code === 'ripe7') return T.ripe7;
    var m = code.match(/^(\d+)(?:-(\d+))?([dwmy])$/);
    if (!m) return code;
    var hi = +(m[2] || m[1]);
    return (m[2] ? m[1] + '–' + m[2] : m[1]) + ' ' + plural(hi, T.u[m[3]]);
  }
  function norm(s) { return s.toLowerCase().replace(/ß/g, 'ss').normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  // Názov v jazyku stránky; ak chýba (napr. nový riadok bez nemčiny), anglický.
  function name(r) { return r[LI] || r[2]; }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  var data = [], cat = '';
  root.innerHTML =
    '<label for="sl-q" class="tool-label">' + T.label + '</label>' +
    '<input type="search" id="sl-q" placeholder="' + T.ph + '" autocomplete="off">' +
    '<div class="choice" role="group" aria-label="' + T.cat + '" style="margin-top:12px">' +
    ['', ].concat(CATS).map(function (c, i) {
      return '<label><input type="radio" name="sl-cat" value="' + c + '"' + (i === 0 ? ' checked' : '') + '><span>' + (c ? T.cats[c] : T.all) + '</span></label>';
    }).join('') + '</div>' +
    '<p id="sl-status" class="meta" role="status" aria-live="polite"></p>' +
    '<div id="sl-out" class="tool-out post-body"></div>';

  var tracked = false, picked = false, qTimer, lastQ = '';
  function render() {
    // Čo ľudia hľadajú (16. 12. 2026, po právnej kontrole): NIKDY nie napísaný text – len názov prvej nájdenej potraviny
    // zo zoznamu, alebo „nenájdené“. Po 1,5 s bez písania, bez opakovania. Odíde len so súhlasom (shoppieTrack).
    clearTimeout(qTimer);
    qTimer = setTimeout(function () {
      var first = document.querySelector('#sl-out tr:nth-child(2) strong');
      var hit = first ? first.textContent.slice(0, 40) : '(nenájdené)';
      var n = Math.max(0, document.querySelectorAll('#sl-out tr').length - 1);
      if (document.getElementById('sl-q').value.trim().length >= 2 && hit !== lastQ && window.shoppieTrack) { lastQ = hit; shoppieTrack('shelf_life_search', {food: hit, results: n}); }
    }, 1500);
    if (!tracked && document.getElementById('sl-q').value.trim()) { tracked = true; if (window.shoppieTrack) shoppieTrack('tool_use', {tool: 'shelf_life', action: 'search'}); }
    var q = norm(document.getElementById('sl-q').value.trim());
    var out = document.getElementById('sl-out');
    // Audit 12. 12. 2026: kým nič nehľadáte ani nevyberiete kategóriu, zoznam sa neukazuje (stránka by poskočila
    // o 43 kariet a celá tabuľka je aj nižšie v časti „Ako to funguje“).
    if (!q && !cat && !picked) { out.innerHTML = ''; document.getElementById('sl-status').textContent = ''; return; }
    var rows = data.filter(function (r) {
      return (!cat || r[3] === cat) && (!q || norm(r[0] + ' ' + r[1] + ' ' + r[2] + ' ' + (r[7] || '')).indexOf(q) !== -1);
    });
    // Čítačka obrazovky ohlási len krátku správu s počtom výsledkov, nie celú tabuľku.
    document.getElementById('sl-status').textContent = rows.length ? T.count + ' ' + rows.length : T.none_found;
    if (!rows.length) { out.innerHTML = ''; return; }
    out.innerHTML = '<table><tr><th>' + T.food + '</th><th>' + T.fridge + '</th><th>' + T.freezer + '</th><th>' + T.pantry + '</th></tr>' +
      rows.map(function (r) {
        // r[8] = rada, ako skladovať [sk, cs, en, de]; r[9] = odkaz na podrobný článok podľa jazyka
        var TI = { sk: 0, cs: 1, en: 2, de: 3 }[lang] || 0;
        var tip = r[8] && r[8][TI] ? '<br><span class="meta">' + esc(r[8][TI]) + '</span>' : '';
        var link = r[9] && r[9][lang] ? ' <a href="' + r[9][lang] + '">' + T.more + ' →</a>' : '';
        return '<tr><td><strong>' + esc(name(r)) + '</strong>' + tip + link + '</td><td data-l="' + T.fridge + '">' + dur(r[4]) + '</td><td data-l="' + T.freezer + '">' + dur(r[5]) + '</td><td data-l="' + T.pantry + '">' + dur(r[6]) + '</td></tr>';
      }).join('') + '</table>';
  }

  document.getElementById('sl-q').addEventListener('input', render);
  Array.prototype.forEach.call(root.querySelectorAll('input[name="sl-cat"]'), function (r) {
    r.addEventListener('change', function () { cat = this.value; picked = true; render(); });
    r.addEventListener('click', function () { if (!picked) { picked = true; render(); } });
  });
  fetch(up + 'assets/tools/shelf-life.json').then(function (r) {
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.json();
  }).then(function (d) {
    data = d.sort(function (a, b) { return CATS.indexOf(a[3]) - CATS.indexOf(b[3]) || name(a).localeCompare(name(b), lang); });
    render();
    // Statická tabuľka pod nástrojom (pre vyhľadávače a bez JavaScriptu) je zbytočná až vtedy, keď nástroj naozaj načítal údaje.
    var st = document.querySelector('.tool-how table');
    if (st) { if (st.previousElementSibling && st.previousElementSibling.tagName === 'H3') st.previousElementSibling.remove(); st.remove(); }
  }).catch(function () {
    // Údaje sa nenačítali: vyhľadávanie skryjeme a statická tabuľka pod nástrojom ostane.
    root.innerHTML = '<p>' + T.err + '</p>';
  });
})();
