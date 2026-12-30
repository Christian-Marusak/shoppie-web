/* Vyhľadávanie na celom webe (30. 12. 2026): lupa v hlavičke a pole na blogu. Beží celé v prehliadači, bez cudzej služby.
   Zoznam stránok <jazyk>/blog/search.json vytvára _blog/search_index.py; stiahne sa až pri prvom použití.
   Hľadaný výraz ide do Google Analytics len po „Prijať“ (udalosti site_search a site_search_none). */
(function siteSearch() {
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', siteSearch); return; }
  var btn = document.querySelector('.search-btn'), inline = document.querySelector('.blog-search');
  if (!btn && !inline) return;
  var lang = (document.documentElement.lang || 'sk').slice(0, 2);
  var T = {
    sk: { title: 'Hľadať na webe', ph: 'Napríklad mlieko', close: 'Zavrieť', loading: 'Hľadáme…',
          none: 'Nič sme nenašli. Skúste kratšie alebo iné slovo.', error: 'Vyhľadávanie sa nepodarilo načítať. Skúste to znova o chvíľu.',
          near: 'Presnú zhodu sme nenašli. Toto je najbližšie:', elsewhere: 'Inde na webe', articles: 'Články', part: 'V časti', tip: 'Skúste napríklad:',
          tips: ['vajcia', 'zamraziť', 'bloček', 'otváracie hodiny'],
          kinds: { blog: 'Článok', guide: 'Návod', feature: 'Funkcia', tool: 'Nástroj', shelf: 'Trvanlivosť', page: 'Stránka' },
          count: function (n) { return n === 1 ? '1 výsledok' : n < 5 ? n + ' výsledky' : n + ' výsledkov'; } },
    cs: { title: 'Hledat na webu', ph: 'Například mléko', close: 'Zavřít', loading: 'Hledáme…',
          none: 'Nic jsme nenašli. Zkuste kratší nebo jiné slovo.', error: 'Vyhledávání se nepodařilo načíst. Zkuste to za chvíli znovu.',
          near: 'Přesnou shodu jsme nenašli. Tohle je nejblíž:', elsewhere: 'Jinde na webu', articles: 'Články', part: 'V části', tip: 'Zkuste například:',
          tips: ['vejce', 'zamrazit', 'účtenka', 'otevírací doba'],
          kinds: { blog: 'Článek', guide: 'Návod', feature: 'Funkce', tool: 'Nástroj', shelf: 'Trvanlivost', page: 'Stránka' },
          count: function (n) { return n === 1 ? '1 výsledek' : n < 5 ? n + ' výsledky' : n + ' výsledků'; } },
    en: { title: 'Search the website', ph: 'For example milk', close: 'Close', loading: 'Searching…',
          none: 'We found nothing. Try a shorter or different word.', error: 'Search could not be loaded. Please try again in a moment.',
          near: 'No exact match. These are the closest:', elsewhere: 'Elsewhere on the website', articles: 'Articles', part: 'In section', tip: 'Try for example:',
          tips: ['eggs', 'freeze', 'receipt', 'loyalty cards'],
          kinds: { blog: 'Article', guide: 'Guide', feature: 'Feature', tool: 'Tool', shelf: 'Shelf life', page: 'Page' },
          count: function (n) { return n === 1 ? '1 result' : n + ' results'; } },
    de: { title: 'Website durchsuchen', ph: 'Zum Beispiel Milch', close: 'Schließen', loading: 'Suche läuft…',
          none: 'Nichts gefunden. Versuchen Sie ein kürzeres oder anderes Wort.', error: 'Die Suche konnte nicht geladen werden. Bitte versuchen Sie es gleich noch einmal.',
          near: 'Kein genauer Treffer. Das kommt am nächsten:', elsewhere: 'Sonst auf der Website', articles: 'Artikel', part: 'Im Abschnitt', tip: 'Zum Beispiel:',
          tips: ['Eier', 'einfrieren', 'Kassenbon', 'Kundenkarten'],
          kinds: { blog: 'Artikel', guide: 'Anleitung', feature: 'Funktion', tool: 'Tool', shelf: 'Haltbarkeit', page: 'Seite' },
          count: function (n) { return n === 1 ? '1 Treffer' : n + ' Treffer'; } }
  }[lang];
  if (!T) return;

  // Koreň jazyka (…/sk/) podľa adresy tohto skriptu – funguje aj v podpriečinkoch.
  var self = document.querySelector('script[src*="assets/search.js"]');
  var root = new URL('../' + lang + '/', self ? self.src : location.origin + '/assets/search.js').href;

  // ----- Slová: bez diakritiky, bez koncoviek („rezne“ = „rezeň“, „vajcia“ = „vajec“) -----
  function fold(s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss'); }
  function words(s) { return fold(s).match(/[a-z0-9]+/g) || []; }
  var STOP = {
    sk: 'a aj ale ako alebo aky aka ake co cez do dlho ho i ich je na nad o od po pod pre pri s sa si so su to v vo z za ze zo by kolko kedy ci',
    cs: 'a ale aby ani jak jaky jaka jake co do dlouho ho i ich je na nad nebo o od po pod pro pri s se si jsou to v ve z za ze by kolik kdy',
    en: 'a an and are at by can do does for from how i in is it long many much my of on or the to what when with you your',
    de: 'am an auf aus bei das dem den der die ein eine fur im in ist kann man mit oder sie sind und von was wie wann lange viel zu zum zur'
  }[lang].split(' ');
  var END = {
    sk: /(ovania|ovanie|eniach|eniami|enia|enie|iach|iami|ami|emi|eho|emu|ych|ich|ymi|imi|ach|och|om|ov|ej|em|ia|ie|iu|ou|ym|im|it|a|e|i|o|u|y)$/,
    cs: /(ovani|eni|ami|emi|eho|emu|ych|ich|ymi|imi|ach|ech|um|uv|ou|em|ej|ym|im|it|a|e|i|o|u|y)$/,
    en: /(ings|ing|ies|es|ed|s|y|e)$/,
    de: /(ern|en|er|em|es|e|n|s)$/
  }[lang];
  function stem(w) {
    if (w.length < 4 || /\d/.test(w)) return w;
    if (lang === 'cs' && w.indexOf('kure') === 0) return 'kure'; // kuře = kuřecí, ale nie kůra
    var s = w.replace(END, '');
    if (s.length < 3) s = w;
    if (lang === 'sk' || lang === 'cs') {
      s = s.replace(/ie/g, 'e');
      s = lang === 'cs' ? s.replace(/^vajec/, 'vejc') : s.replace(/^kurc$/, 'kurac'); // kurča = kuracie
      if (s.length > 4) s = s.replace(/([^aeiouy])[eo]([^aeiouy])$/, '$1$2'); // vkladné e/o: vajec → vajc, rezen → rezn
    }
    return s;
  }
  function field(s) { return words(s).map(function (w) { return [w, stem(w)]; }); }
  // Ako dobre slovo z otázky (q, qs = kmeň) sedí na slová v poli: 1 presne, menej pri začiatku slova alebo vnútri.
  function hit(q, qs, f) {
    var best = 0;
    for (var i = 0; i < f.length; i++) {
      var w = f[i][0], s = f[i][1], v = 0;
      if (w === q) v = 1;
      else if (s === qs) v = .9;
      else if (w.indexOf(q) === 0) v = q.length > 2 ? .75 : .5;
      else if (qs.length > 3 && s.indexOf(qs) === 0) v = .6;
      else if (lang === 'de' && q.length > 3 && w.indexOf(q) > 0) v = .4; // zložené slová: Käse → Frischkäse
      if (v > best) { best = v; if (v === 1) break; }
    }
    return best;
  }
  function near(a, b) { // najviac jeden preklep
    if (Math.abs(a.length - b.length) > 1) return false;
    var i = 0, x = a.length, y = b.length;
    while (i < x && i < y && a[i] === b[i]) i++;
    while (x > i && y > i && a[x - 1] === b[y - 1]) { x--; y--; }
    if (x - i <= 1 && y - i <= 1) return true;
    return x - i === 2 && y - i === 2 && a[i] === b[i + 1] && a[i + 1] === b[i];
  }

  // ----- Zoznam stránok -----
  var pages = null, wait = null, vocab = null;
  function load() {
    if (!wait) wait = fetch(root + 'blog/search.json').then(function (r) { if (!r.ok) throw r.status; return r.json(); }).then(function (rows) {
      vocab = {};
      pages = rows.map(function (r, i) {
        var p = { url: r[0], kind: r[1], title: r[2], desc: r[3], heads: r[4], i: i, t: field(r[2]), d: field(r[3]), h: r[4].map(field), c: field(r[5]) };
        [p.t, p.d, p.c].concat(p.h).forEach(function (f) { f.forEach(function (w) { if (w[0].length > 3) vocab[w[0]] = 1; }); });
        return p;
      });
    }).catch(function (e) { wait = null; throw e; });
    return wait;
  }
  function run(ws, all) {
    var out = [];
    pages.forEach(function (p) {
      var sum = 0, found = 0, sec = -1, secV = 0;
      ws.forEach(function (q) {
        var qs = stem(q), t = hit(q, qs, p.t) * 10, d = hit(q, qs, p.d) * 3, c = hit(q, qs, p.c) * 3, h = 0;
        p.h.forEach(function (f, i) { var v = hit(q, qs, f) * 4; if (v > h) h = v; if (v > secV && v > t) { secV = v; sec = i; } });
        var v = Math.max(t, d, c, h);
        if (v) { found++; sum += v + (t + d + c + h - v) * .15; }
      });
      if (!found || (all && found < ws.length)) return;
      out.push({ p: p, s: sum * found / ws.length, part: sec >= 0 ? p.heads[sec] : '' });
    });
    return out.sort(function (a, b) { return b.s - a.s || a.p.i - b.p.i; });
  }
  function search(q) {
    var ws = words(q), useful = ws.filter(function (w) { return STOP.indexOf(w) < 0; });
    if (useful.length) ws = useful;
    if (!ws.length) return { list: [], exact: true };
    var r = run(ws, true);
    if (r.length) return { list: r, exact: true };
    // Preklep: slovo, ktoré nikde nie je, nahradíme najbližším zo slovníka webu.
    var fixed = ws.map(function (w) {
      if (w.length < 4 || run([w], true).length) return w;
      for (var v in vocab) if (near(w, v) || near(w, v.slice(0, w.length))) return v;
      return w;
    });
    if (fixed.join() !== ws.join()) { r = run(fixed, true); if (r.length) return { list: r, exact: false }; }
    return { list: ws.length > 1 ? run(fixed, false).slice(0, 8) : [], exact: false };
  }

  // ----- Meranie: len po „Prijať“ a nikdy nie e-maily, adresy ani dlhé čísla -----
  var sent = {};
  function report(q, n) {
    var term = q.trim().toLowerCase().replace(/\s+/g, ' ').slice(0, 60), ok = false;
    try { var c = JSON.parse(localStorage.getItem('shoppie-consent') || 'null'); ok = c && c.choice === 'granted'; } catch (e) { /* bez merania */ }
    if (!ok || !window.shoppieTrack || term.length < 3 || sent[term] || /@|www\.|:\/\/|\d[\d\s\/-]{4,}/.test(term)) return;
    sent[term] = 1;
    window.shoppieTrack(n ? 'site_search' : 'site_search_none', { search_term: term, results: n, page_path: location.pathname });
  }

  // ----- Výsledky -----
  function el(tag, cls, txt) { var x = document.createElement(tag); if (cls) x.className = cls; if (txt) x.textContent = txt; return x; }
  function item(r) {
    var li = el('li'), a = el('a', 'sr-item');
    a.href = root + r.p.url;
    a.appendChild(el('span', 'sr-kind', T.kinds[r.p.kind]));
    a.appendChild(el('span', 'sr-title', r.p.title));
    a.appendChild(el('span', 'sr-desc', r.part ? T.part + ': ' + r.part : r.p.desc));
    li.appendChild(a);
    return li;
  }
  // input, box = kam idú výsledky, live = správa pre čítačky aj oči; group = na blogu najprv články
  function bind(input, box, live, group, onState) {
    var timer, rep, last = '';
    function show() {
      var q = input.value;
      if (q === last) return;
      last = q;
      clearTimeout(rep);
      if (!words(q).length) { box.textContent = ''; live.textContent = ''; onState(false); return; }
      onState(true);
      if (!pages) live.textContent = T.loading;
      load().then(function () {
        if (input.value !== q) return;
        var r = search(q), list = r.list, n = r.exact ? list.length : 0;
        box.textContent = '';
        live.textContent = !list.length ? T.none : r.exact ? T.count(list.length) : T.near;
        function add(rows, title) {
          if (!rows.length) return;
          if (title) box.appendChild(el('h2', 'sr-h', title));
          var ul = el('ul', 'sr-list');
          rows.slice(0, 20).forEach(function (x) { ul.appendChild(item(x)); });
          box.appendChild(ul);
        }
        if (group) {
          var art = list.filter(function (x) { return x.p.kind === 'blog'; });
          var rest = list.filter(function (x) { return x.p.kind !== 'blog'; });
          // Články sú prvé – okrem prípadu, keď hľadané slovo má v nadpise len iná stránka (napr. „maslo“ v Trvanlivosti).
          var swap = rest.length && rest[0].s >= 6 && (!art.length || art[0].s < 6);
          if (swap) add(rest, T.elsewhere);
          add(art, T.articles);
          if (!swap) add(rest, T.elsewhere);
        } else add(list);
        box.scrollTop = 0;
        rep = setTimeout(function () { report(q, n); }, 1800);
        box.onclick = function (e) { if (e.target.closest('a')) report(q, n); };
      }, function () { if (input.value === q) { live.textContent = T.error; last = ''; } });
    }
    input.addEventListener('focus', function () { load().catch(function () {}); });
    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(show, 120); });
    function links() { return [].slice.call(box.querySelectorAll('a')); }
    input.form.addEventListener('submit', function (e) { e.preventDefault(); show(); var l = links()[0]; if (l) l.focus(); else input.blur(); });
    input.form.addEventListener('keydown', function (e) { if (e.key === 'ArrowDown' && e.target === input && links()[0]) { e.preventDefault(); links()[0].focus(); } });
    box.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
      var l = links(), i = l.indexOf(document.activeElement);
      if (i < 0) return;
      e.preventDefault();
      (e.key === 'ArrowUp' && i === 0 ? input : l[Math.min(l.length - 1, i + (e.key === 'ArrowDown' ? 1 : -1))]).focus();
    });
    return show;
  }

  // ----- Okno z hlavičky -----
  if (btn && window.HTMLDialogElement) {
    var dlg;
    var open = function () {
      if (!dlg) {
        dlg = el('dialog', 'search-dlg');
        dlg.setAttribute('aria-label', T.title);
        dlg.innerHTML = '<form class="search-form" role="search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>' +
          '<input type="search" enterkeyhint="search" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="80">' +
          '<button type="button" class="search-close"></button></form>' +
          '<p class="sr-status" role="status"></p><p class="sr-tips"></p><div class="sr-box"></div>';
        var input = dlg.querySelector('input'), tips = dlg.querySelector('.sr-tips'), close = dlg.querySelector('.search-close');
        input.placeholder = T.ph; input.setAttribute('aria-label', T.title); close.textContent = T.close;
        var show = bind(input, dlg.querySelector('.sr-box'), dlg.querySelector('.sr-status'), false, function (on) { tips.hidden = on; });
        tips.appendChild(el('span', '', T.tip));
        T.tips.forEach(function (w) {
          var b = el('button', '', w); b.type = 'button';
          b.onclick = function () { input.value = w; show(); input.focus(); };
          tips.appendChild(b);
        });
        close.onclick = function () { dlg.close(); };
        dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
        dlg.addEventListener('close', function () { document.documentElement.classList.remove('search-open'); btn.focus(); });
        document.body.appendChild(dlg);
      }
      if (dlg.open) return;
      dlg.showModal();
      document.documentElement.classList.add('search-open');
      var i = dlg.querySelector('input'); i.focus(); i.select();
    };
    btn.addEventListener('click', open);
    document.addEventListener('keydown', function (e) {
      if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable) return;
      e.preventDefault(); open();
    });
  } else if (btn) btn.hidden = true;

  // ----- Pole na blogu: kým je v ňom text, výsledky nahradia témy a zoznam článkov -----
  if (inline) {
    var inp = inline.querySelector('input'), page = inline.closest('.blog');
    inp.placeholder = T.ph;
    var refresh = bind(inp, inline.querySelector('.sr-box'), inline.querySelector('.sr-status'), true, function (on) { page.classList.toggle('is-searching', on); });
    if (inp.value) refresh();
    window.addEventListener('pageshow', function () { if (inp.value) refresh(); });
  }
})();
