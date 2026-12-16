/* Nákupný zoznam z receptov – beží celý v prehliadači, nič neodosiela.
   Ingrediencie (každá na riadku, aj z viacerých receptov) spojí, sčíta množstvá a zoradí podľa oddelení
   pomocou katalógu potravín z aplikácie Shoppie (assets/tools/catalog.json). */
(function () {
  var root = document.getElementById('tool');
  if (!root) return;
  var lang = root.getAttribute('data-lang') || 'sk';
  var up = root.getAttribute('data-up') || '../../';
  var LI = { sk: 0, cs: 1, en: 2, de: 7 }[lang] || 0;

  var T = {
    sk: {
      label: 'Ingrediencie z receptov (každá na nový riadok, aj z viacerých receptov naraz)',
      ph: '500 g kuracích pŕs\n2 cibule\n200 ml smotany na varenie\n1 cibuľa\n300 g ryže',
      make: 'Vytvoriť nákupný zoznam', example: 'Vyskúšať príklad', clear: 'Vymazať',
      result: 'Váš nákupný zoznam', items: 'položiek', copy: 'Kopírovať zoznam', copied: 'Skopírované ✓',
      print: 'Vytlačiť', empty: 'Najprv vložte aspoň jednu ingredienciu.',
      cats: { produce: 'Ovocie a zelenina', bakery: 'Pečivo', meat: 'Mäso a ryby', dairy: 'Mliečne a vajcia',
        pantry: 'Trvanlivé potraviny', frozen: 'Mrazené', sweets: 'Sladkosti a snacky', drinks: 'Nápoje',
        household: 'Domácnosť', hygiene: 'Drogéria', other: 'Ostatné' },
      units: { pcs: 'ks', tbsp: 'PL', tsp: 'ČL', cup: 'hrnček', pack: 'bal.', can: 'konzerva', clove: 'strúčik', pinch: 'štipka', tub: 'kelímok', bunch: 'zväzok' },
      example_text: '— Kurací paprikáš —\n600 g kuracích stehien\n2 cibule\n1 PL mletej červenej papriky\n200 ml kyslej smotany\n1 PL hladkej múky\n\n— Šalát —\n2 paradajky\n1 uhorka\n1 cibuľa\n\n— Palacinky —\n250 g hladkej múky\n500 ml mlieka\n2 vajcia\nštipka soli'
    },
    cs: {
      label: 'Ingredience z receptů (každá na nový řádek, i z více receptů najednou)',
      ph: '500 g kuřecích prsou\n2 cibule\n200 ml smetany na vaření\n1 cibule\n300 g rýže',
      make: 'Vytvořit nákupní seznam', example: 'Vyzkoušet příklad', clear: 'Smazat',
      result: 'Váš nákupní seznam', items: 'položek', copy: 'Kopírovat seznam', copied: 'Zkopírováno ✓',
      print: 'Vytisknout', empty: 'Nejdřív vložte aspoň jednu ingredienci.',
      cats: { produce: 'Ovoce a zelenina', bakery: 'Pečivo', meat: 'Maso a ryby', dairy: 'Mléčné a vejce',
        pantry: 'Trvanlivé potraviny', frozen: 'Mražené', sweets: 'Sladkosti a snacky', drinks: 'Nápoje',
        household: 'Domácnost', hygiene: 'Drogerie', other: 'Ostatní' },
      units: { pcs: 'ks', tbsp: 'lžíce', tsp: 'lžička', cup: 'hrnek', pack: 'bal.', can: 'konzerva', clove: 'stroužek', pinch: 'špetka', tub: 'kelímek', bunch: 'svazek' },
      example_text: '— Kuře na paprice —\n600 g kuřecích stehen\n2 cibule\n1 lžíce mleté sladké papriky\n200 ml zakysané smetany\n1 lžíce hladké mouky\n\n— Salát —\n2 rajčata\n1 okurka\n1 cibule\n\n— Palačinky —\n250 g hladké mouky\n500 ml mléka\n2 vejce\nšpetka soli'
    },
    en: {
      label: 'Ingredients from your recipes (one per line, from several recipes at once)',
      ph: '500 g chicken breast\n2 onions\n200 ml cooking cream\n1 onion\n300 g rice',
      make: 'Make my shopping list', example: 'Try an example', clear: 'Clear',
      result: 'Your shopping list', items: 'items', copy: 'Copy list', copied: 'Copied ✓',
      print: 'Print', empty: 'Paste at least one ingredient first.',
      cats: { produce: 'Fruit & veg', bakery: 'Bakery', meat: 'Meat & fish', dairy: 'Dairy & eggs',
        pantry: 'Pantry', frozen: 'Frozen', sweets: 'Sweets & snacks', drinks: 'Drinks',
        household: 'Household', hygiene: 'Toiletries', other: 'Other' },
      units: { pcs: 'pcs', tbsp: 'tbsp', tsp: 'tsp', cup: 'cup', pack: 'pack', can: 'can', clove: 'clove', pinch: 'pinch', tub: 'tub', bunch: 'bunch' },
      example_text: '— Chicken paprikash —\n600 g chicken thighs\n2 onions\n1 tbsp sweet paprika\n200 ml sour cream\n1 tbsp plain flour\n\n— Salad —\n2 tomatoes\n1 cucumber\n1 onion\n\n— Pancakes —\n250 g plain flour\n500 ml milk\n2 eggs\na pinch of salt'
    },
    de: {
      label: 'Zutaten aus Ihren Rezepten (eine pro Zeile, auch aus mehreren Rezepten auf einmal)',
      ph: '500 g Hähnchenbrust\n2 Zwiebeln\n200 ml Kochsahne\n1 Zwiebel\n300 g Reis',
      make: 'Einkaufsliste erstellen', example: 'Beispiel ausprobieren', clear: 'Löschen',
      result: 'Ihre Einkaufsliste', items: 'Artikel', copy: 'Liste kopieren', copied: 'Kopiert ✓',
      print: 'Drucken', empty: 'Fügen Sie zuerst mindestens eine Zutat ein.',
      cats: { produce: 'Obst & Gemüse', bakery: 'Brot & Backwaren', meat: 'Fleisch & Fisch', dairy: 'Milchprodukte & Eier',
        pantry: 'Haltbare Lebensmittel', frozen: 'Tiefkühlware', sweets: 'Süßes & Snacks', drinks: 'Getränke',
        household: 'Haushalt', hygiene: 'Drogerie', other: 'Sonstiges' },
      units: { pcs: 'Stück', tbsp: 'EL', tsp: 'TL', cup: 'Tasse', pack: 'Pck.', can: 'Dose', clove: 'Zehe', pinch: 'Prise', tub: 'Becher', bunch: 'Bund' },
      unitsPl: { cup: 'Tassen', can: 'Dosen', clove: 'Zehen', pinch: 'Prisen' },
      example_text: '— Paprikahähnchen —\n600 g Hähnchenschenkel\n2 Zwiebeln\n1 EL Paprikapulver, edelsüß\n200 ml saure Sahne\n1 EL Mehl\n\n— Salat —\n2 Tomaten\n1 Gurke\n1 Zwiebel\n\n— Pfannkuchen —\n250 g Mehl\n500 ml Milch\n2 Eier\n1 Prise Salz'
    }
  }[lang];

  var ORDER = ['produce', 'bakery', 'meat', 'dairy', 'pantry', 'frozen', 'sweets', 'drinks', 'household', 'hygiene', 'other'];

  // Jednotky: [regex, kód, násobok na základnú jednotku]
  var UNITS = [
    [/^(kg|kil[oa]|kilogram\w*)$/, 'g', 1000], [/^(dkg|dag|deka)$/, 'g', 10], [/^(g|gr|gram\w*)$/, 'g', 1],
    [/^(l|lit\w*)$/, 'ml', 1000], [/^(dl|decilit\w*|deci|dezilit\w*)$/, 'ml', 100], [/^(cl)$/, 'ml', 10], [/^(ml|mililit\w*|millilit\w*)$/, 'ml', 1],
    [/^(ks|kus\w*|pcs|pc|piece\w*|stück\w*|stk)$/, 'pcs', 1],
    [/^(čl|cl\.|lyžičk\w*|lžičk\w*|tsp|teaspoon\w*|tl|teelöffel|teel)$/, 'tsp', 1],
    [/^(pl|lyžic\w*|lžic\w*|lžíc\w*|tbsp|tablespoon\w*|el|esslöffel|eßlöffel|essl|eßl)$/, 'tbsp', 1],
    [/^(hrn\w*|šálk\w*|salk\w*|cups?|tassen?)$/, 'cup', 1],
    [/^(bal\.?|balen\w*|balíč\w*|pack\w*|packet\w*|pck|pkg|pkt|päckchen)$/, 'pack', 1],
    [/^(konzerv\w*|plechov\w*|cans?|tins?|dosen?|konserven?)$/, 'can', 1],
    [/^(strúč\w*|struč\w*|strouž\w*|cloves?|zehen?)$/, 'clove', 1],
    [/^(štipk\w*|špetk\w*|pinch\w*|prisen?|msp)$/, 'pinch', 1],
    [/^(becher)$/, 'tub', 1],
    [/^(bund|bunches|bunch)$/, 'bunch', 1]
  ];
  var SKIP = /^(voda|vody|vodu|water|soľ a korenie podľa chuti|salt and pepper to taste|wasser|salz und pfeffer|salz und pfeffer nach geschmack)$/;

  function norm(s) {
    return s.toLowerCase().replace(/ß/g, 'ss').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  // Nemčina mení koniec slova menej (Zwiebel/Zwiebeln, Tomate/Tomaten): stačí odrezať jedno písmeno,
  // inak by sa „Schmand“ zhodol so „Schmalz“.
  function stem(w) { return w.length <= 4 ? w.slice(0, 3) : w.slice(0, Math.max(3, w.length - (lang === 'de' ? 1 : 2))); }

  // Názov v jazyku stránky; ak v riadku katalógu chýba (napr. nemčina), anglický.
  function name(r) { return r[LI] || r[2]; }
  // Nemčina: „Ei“ je jednotné číslo od „Eier“ (kmeň „eie“ by ho nenašiel).
  var ALIAS = lang === 'de' ? { ei: 'eier' } : {};

  var catalog = null, index = [];
  function loadCatalog() {
    return fetch(up + 'assets/tools/catalog.json').then(function (r) { return r.json(); }).then(function (rows) {
      catalog = rows;
      rows.forEach(function (r, i) {
        var words = norm(name(r)).split(' ').filter(Boolean);
        index.push({ i: i, stems: words.map(stem), len: words.join('').length });
      });
    }).catch(function () { catalog = []; });
  }

  function match(name) {
    var words = norm(name).split(' ').filter(Boolean).map(function (w) { return ALIAS[w] || w; });
    if (!words.length) return null;
    var best = null;
    index.forEach(function (it) {
      var ok = it.stems.every(function (s) { return words.some(function (w) { return w.indexOf(s) === 0; }); });
      if (ok && (!best || it.stems.length > best.stems.length || (it.stems.length === best.stems.length && it.len > best.len))) best = it;
    });
    return best ? catalog[best.i] : null;
  }

  function num(s) {
    var frac = { '½': .5, '¼': .25, '¾': .75, '⅓': 1 / 3, '⅔': 2 / 3 };
    if (frac[s]) return frac[s];
    var m = s.match(/^(\d+)\/(\d+)$/);
    if (m) return +m[1] / +m[2];
    return parseFloat(s.replace(',', '.'));
  }

  function parseLine(line) {
    var s = line.replace(/^[\s•\-–—*·]+/, '').replace(/\(.*?\)/g, ' ').trim();
    if (!s || /^[—–-]/.test(line.trim()) && /[—–-]\s*$/.test(line.trim())) return null; // nadpis receptu „— Šalát —“
    s = s.replace(/(\d),(\d)/g, '$1.$2'); // desatinná čiarka „1,5 kg“ nie je oddeľovač
    s = s.split(/[,;]/)[0].trim();
    s = s.replace(/^(\d+)(?:\s+(\d+)\/(\d+)|\s*([½¼¾⅓⅔]))/, function (all, a, b, c, f) { // „1 1/2“, „1½“
      return String(+a + (f ? num(f) : +b / +c));
    });
    var qty = null, unit = null, mult = 1;
    var m = s.match(/^(\d+\/\d+|\d+[.,]?\d*|[½¼¾⅓⅔])\s*(?:-\s*\d+[.,]?\d*\s*)?(.*)$/);
    if (m) {
      qty = num(m[1]); s = m[2];
      var m2 = s.match(/^([^\s\d]+)\s+(.*)$/) || s.match(/^(g|kg|dkg|dag|ml|l|dl|cl)(?![a-zà-žß])(.*)$/i);
      if (m2) {
        var u = m2[1].toLowerCase().replace(/\.$/, '');
        for (var k = 0; k < UNITS.length; k++) {
          if (UNITS[k][0].test(u)) { unit = UNITS[k][1]; mult = UNITS[k][2]; s = m2[2]; break; }
        }
      }
    } else {
      var p = s.match(/^(štipk\w*|špetk\w*|a pinch of|pinch of|eine prise|prise)\s+(.*)$/i);
      if (p) { qty = 1; unit = 'pinch'; s = p[2]; }
    }
    s = s.replace(/^(of|z|zo)\s+/i, '').trim();
    if (!s || SKIP.test(norm(s))) return null;
    return { name: s, qty: qty === null || isNaN(qty) ? null : qty * mult, unit: unit || (qty !== null ? 'pcs' : null) };
  }

  function fmtQty(q, unit) {
    var r = function (x) { return (Math.round(x * 100) / 100).toLocaleString({ en: 'en-GB', de: 'de-DE' }[lang] || lang); };
    if (unit === 'g') return q >= 1000 ? r(q / 1000) + ' kg' : r(q) + ' g';
    if (unit === 'ml') return q >= 1000 ? r(q / 1000) + ' l' : r(q) + ' ml';
    return r(q) + ' ' + ((q !== 1 && T.unitsPl && T.unitsPl[unit]) || T.units[unit] || unit);
  }

  function build(text) {
    var groups = {};
    text.split(/\n+/).forEach(function (line) {
      var p = parseLine(line);
      if (!p) return;
      var c = match(p.name);
      // „1 PL mletej papriky“ je korenie, nie zelenina: pri lyžiciach a štipkách hľadáme trvanlivú verziu.
      var canned = p.unit === 'can' || /\b(konzerv|canned|plechov|steril|dose|konserv)/.test(norm(p.name));
      if (c && c[3] === 'produce' && (canned || /^(tbsp|tsp|pinch)$/.test(p.unit) || /\b(mlet|ground|susen|suse|dried|gemahl|getrockn)/.test(norm(p.name)))) {
        var st = stem(norm(name(c)).split(' ')[0]), alt = null;
        for (var j = 0; j < catalog.length; j++) {
          var nm = norm(name(catalog[j]));
          // Nemčina skladá slová („Dosenmais“, „Paprikapulver“): stačí, že kmeň je kdekoľvek v slove.
          if (catalog[j][3] !== 'pantry' || !nm.split(' ').some(function (w) { return lang === 'de' ? w.indexOf(st) !== -1 : w.indexOf(st) === 0; })) continue;
          if (!canned || /konzerv|canned|tin|dose|konserv/.test(nm)) { alt = catalog[j]; break; }
        }
        if (alt) c = alt;
      }
      // Potravina, ktorú katalóg nemá celú („smotana na šľahanie“): kategóriu určí aspoň prvé slovo.
      var guess = null;
      if (!c) {
        var first = norm(p.name).split(' ')[0];
        for (var g2 = 0; g2 < index.length && first.length > 3; g2++) {
          if (first.indexOf(index[g2].stems[0]) === 0) { guess = catalog[index[g2].i]; break; }
        }
        // Nemčina: „Mehl“ → „Weizenmehl“, „Sahne“ → „Kochsahne“ (zložené slovo končí rovnako).
        if (!guess && lang === 'de') {
          var last = norm(p.name).split(' ').pop();
          for (var g3 = 0; g3 < catalog.length && last.length > 3; g3++) {
            var cn = norm(name(catalog[g3])).replace(/ /g, '');
            if (cn.length > last.length && cn.slice(-last.length) === last) { guess = catalog[g3]; break; }
          }
        }
      }
      var key = c ? 'c:' + c[0] : 'n:' + norm(p.name);
      var cat = c ? c[3] : (guess ? guess[3] : 'other');
      var label = c ? name(c) : p.name.charAt(0).toUpperCase() + p.name.slice(1);
      groups[cat] = groups[cat] || {};
      var it = groups[cat][key] = groups[cat][key] || { label: label, emoji: c ? c[4] : (guess ? guess[4] : ''), q: {} };
      if (p.qty !== null) it.q[p.unit] = (it.q[p.unit] || 0) + p.qty;
    });
    return groups;
  }

  function render(groups) {
    var out = document.getElementById('tl-out');
    var lines = [], html = '', count = 0;
    ORDER.forEach(function (cat) {
      var g = groups[cat];
      if (!g) return;
      var items = Object.keys(g).map(function (k) { return g[k]; }).sort(function (a, b) { return a.label.localeCompare(b.label, lang); });
      html += '<h3>' + T.cats[cat] + '</h3><ul class="tl-list">';
      lines.push(T.cats[cat].toUpperCase());
      items.forEach(function (it) {
        count++;
        var qty = Object.keys(it.q).map(function (u) { return fmtQty(it.q[u], u); }).join(' + ');
        var id = 'tl-' + count;
        html += '<li><input type="checkbox" id="' + id + '"><label for="' + id + '">' + (it.emoji ? '<span aria-hidden="true">' + it.emoji + '</span> ' : '') +
          esc(it.label) + (qty ? ' <span class="tl-qty">' + qty + '</span>' : '') + '</label></li>';
        lines.push('- ' + it.label + (qty ? ' (' + qty + ')' : ''));
      });
      html += '</ul>';
      lines.push('');
    });
    if (!count) { out.innerHTML = '<p role="alert">' + T.empty + '</p>'; return; }
    out.innerHTML = '<h2>' + T.result + ' <span class="tl-count">(' + count + ' ' + T.items + ')</span></h2>' + html +
      '<div class="tool-actions"><button type="button" class="btn" id="tl-copy">' + T.copy + '</button>' +
      '<button type="button" class="btn btn-secondary" id="tl-print">' + T.print + '</button></div>';
    var text = lines.join('\n').trim();
    if (window.shoppieTrack) shoppieTrack('tool_use', {tool: 'recipe_list', action: 'make', items: count});
    document.getElementById('tl-copy').onclick = function () {
      var b = this;
      if (window.shoppieTrack) shoppieTrack('tool_use', {tool: 'recipe_list', action: 'copy'});
      (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(function () {
        b.textContent = T.copied; setTimeout(function () { b.textContent = T.copy; }, 2000);
      }).catch(function () { window.prompt(T.copy, text); });
    };
    document.getElementById('tl-print').onclick = function () { window.print(); };
    out.querySelector('h2').focus && out.querySelector('h2').setAttribute('tabindex', '-1');
    out.querySelector('h2').focus();
  }

  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  root.innerHTML =
    '<label for="tl-in" class="tool-label">' + T.label + '</label>' +
    '<textarea id="tl-in" rows="10" placeholder="' + esc(T.ph) + '"></textarea>' +
    '<div class="tool-actions"><button type="button" class="btn" id="tl-make">' + T.make + '</button>' +
    '<button type="button" class="btn btn-secondary" id="tl-ex">' + T.example + '</button>' +
    '<button type="button" class="btn btn-secondary" id="tl-clear">' + T.clear + '</button></div>' +
    '<div id="tl-out" class="tool-out" aria-live="polite"></div>';

  var ready = loadCatalog();
  var input = document.getElementById('tl-in');
  document.getElementById('tl-make').onclick = function () { ready.then(function () { render(build(input.value)); }); };
  document.getElementById('tl-ex').onclick = function () { input.value = T.example_text; ready.then(function () { render(build(input.value)); }); };
  document.getElementById('tl-clear').onclick = function () { input.value = ''; document.getElementById('tl-out').innerHTML = ''; input.focus(); };
})();
