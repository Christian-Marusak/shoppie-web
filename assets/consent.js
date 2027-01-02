/* Cookie lišta, Google Analytics 4 a Microsoft Clarity. Od 16. 12. 2026 (pokyn používateľa) POKROČILÝ režim súhlasu:
   GA sa načíta vždy, bez súhlasu posiela len signály bez cookies (analytics_storage denied), po „Prijať“ s cookies.
   Microsoft Clarity sa načíta LEN po „Prijať“. Voľba sa ukladá
   v localStorage na 12 mesiacov a zmeníte ju odkazom „Cookies“ v pätičke. Meriace ID sú nižšie (GA_ID, CLARITY_ID). */
/* Výber jazyka: z tlačidiel SK/CS/EN/DE urobí rozbaľovacie menu (6. 12. 2026, aby sa hlavička zmestila na mobil). */
(function langMenu() {
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', langMenu); return; }
  var ul = document.querySelector('nav ul.lang');
  if (!ul) return;
  var cur = ul.querySelector('a[aria-current="true"]');
  var code = cur ? (cur.querySelector('[aria-hidden="true"]') || cur).textContent.trim() : 'Lang';
  var nav = ul.parentNode;
  // Tlačidlo už býva priamo v HTML (build.py, 12. 12. 2026 – hlavička neposkočí); inak ho vytvoríme.
  var btn = nav.querySelector('.lang-btn') || document.createElement('button');
  btn.type = 'button'; btn.className = 'lang-btn';
  // Vzor „disclosure“: tlačidlo len ukáže/skryje zoznam odkazov (nie je to menu s šípkami, preto bez aria-haspopup).
  if (!ul.id) ul.id = 'lang-list';
  btn.setAttribute('aria-controls', ul.id); btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-label', (nav.getAttribute('aria-label') || 'Language') + ': ' + (cur ? cur.title : code));
  btn.textContent = code;
  nav.classList.add('lang-dd');
  if (!btn.parentNode) nav.insertBefore(btn, ul);
  function set(open) { ul.classList.toggle('open', open); btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  btn.addEventListener('click', function (e) { e.stopPropagation(); set(!ul.classList.contains('open')); });
  document.addEventListener('click', function (e) { if (!nav.contains(e.target)) set(false); });
  // Escape zatvorí zoznam a vráti fokus na tlačidlo – len keď je zoznam otvorený (inak by kradol fokus z iných prvkov).
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && ul.classList.contains('open')) { set(false); btn.focus(); }
  });
  // Keď fokus (klávesom Tab) odíde mimo výberu jazyka, zoznam sa zatvorí.
  nav.addEventListener('focusout', function (e) {
    if (e.relatedTarget && !nav.contains(e.relatedTarget)) set(false);
  });
})();

/* Obrázky na pozadí, ktoré sú ďaleko dole (napr. iPhone Duo na úvodnej stránke), sa stiahnu až keď
   sa k nim návštevník priblíži – nebrzdia zobrazenie vrchu stránky (11. 12. 2026). */
(function lazyStyles() {
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', lazyStyles); return; }
  var els = document.querySelectorAll('[data-lazy-style]');
  if (!els.length) return;
  function apply(el) { el.setAttribute('style', el.getAttribute('data-lazy-style')); el.removeAttribute('data-lazy-style'); }
  if (!('IntersectionObserver' in window)) { for (var i = 0; i < els.length; i++) apply(els[i]); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { apply(e.target); io.unobserve(e.target); } });
  }, { rootMargin: '900px 0px' });
  for (var j = 0; j < els.length; j++) io.observe(els[j]);
})();

/* Návštevníci s Androidom (11. 12. 2026): pri tlačidlách App Store vysvetlíme, že Shoppie je zatiaľ len pre iPhone,
   a ponúkneme Facebook – inak by ťukli na App Store a odišli bez odpovede. */
(function androidNote() {
  if (!/Android/i.test(navigator.userAgent)) return;
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', androidNote); return; }
  var l = (document.documentElement.lang || 'sk').slice(0, 2);
  var FB = 'https://www.facebook.com/profile.php?id=61597168731425';
  var t = {
    sk: ['Shoppie je zatiaľ len pre iPhone, verziu pre Android pripravujeme.', 'Dáme vedieť na Facebooku'],
    cs: ['Shoppie je zatím jen pro iPhone, verzi pro Android připravujeme.', 'Dáme vědět na Facebooku'],
    en: ['Shoppie is only for iPhone for now. An Android version is on the way.', 'Get news on Facebook'],
    de: ['Shoppie gibt es derzeit nur fürs iPhone. Die Android-Version ist in Arbeit.', 'Neuigkeiten auf Facebook']
  }[l] || ['Shoppie is only for iPhone for now. An Android version is on the way.', 'Get news on Facebook'];
  document.documentElement.classList.add('is-android');
  // Len pri prvom tlačidle na stránke (audit 12. 12. 2026: trikrát tá istá veta pôsobila ako spam).
  var badges = [document.querySelector('main .store-badge') || document.querySelector('.site-footer .store-badge')].filter(Boolean);
  for (var i = 0; i < badges.length; i++) {
    var p = document.createElement('p');
    p.className = 'android-note';
    p.innerHTML = t[0] + ' <a href="' + FB + '" rel="noopener">' + t[1] + '</a>';
    (badges[i].closest('.store-pair') || badges[i]).insertAdjacentElement('afterend', p);
  }
})();

/* Najnovšie články na spodku úvodu (2. 1. 2027): pri priblížení sa k nim sa načítajú z blog/feed.xml, ktorý vzniká s každým
   článkom. Úloha blogu tak nemusí meniť úvodnú stránku. Ak to zlyhá, zostane zoznam uložený v HTML (build.py, latest_html). */
(function latestPosts() {
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', latestPosts); return; }
  var ul = document.querySelector('.latest ul');
  if (!ul || !window.fetch || !window.DOMParser || !('IntersectionObserver' in window)) return;
  var n = ul.children.length;
  var io = new IntersectionObserver(function (entries) {
    if (!entries.some(function (e) { return e.isIntersecting; })) return;
    io.disconnect();
    fetch('blog/feed.xml').then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (xml) {
      var items = [].slice.call(new DOMParser().parseFromString(xml, 'application/xml').querySelectorAll('item'), 0, n);
      var frag = document.createDocumentFragment();
      items.forEach(function (it) {
        var title = it.querySelector('title').textContent.trim();
        var file = it.querySelector('link').textContent.trim().split('/').pop();
        if (!title || !/^[a-z0-9-]+\.html$/.test(file)) throw 0;
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = 'blog/' + file; a.textContent = title;
        li.appendChild(a); frag.appendChild(li);
      });
      if (items.length === n) { ul.textContent = ''; ul.appendChild(frag); }
    }).catch(function () {});
  }, { rootMargin: '600px 0px' });
  io.observe(ul);
})();

/* „Poslať rodine“ (2. 1. 2027): na mobile otvorí zdieľanie (WhatsApp, Messenger, Správy…), inde skopíruje odkaz.
   Meria sa len udalosť share_click (bez údajov o príjemcovi) a návštevy z odkazu cez utm_source=share. */
document.addEventListener('click', function (e) {
  var btn = e.target.closest && e.target.closest('.share-btn');
  if (!btn) return;
  var c = document.querySelector('link[rel="canonical"]');
  var url = (c ? c.href : location.origin + location.pathname) + '?utm_source=share&utm_medium=referral&utm_campaign=poslat-rodine';
  var h1 = document.querySelector('main h1');
  var status = btn.parentNode.querySelector('.share-status');
  function log(method) { if (window.shoppieTrack) window.shoppieTrack('share_click', { method: method, page_path: location.pathname }); }
  function copied() {
    log('copy');
    status.textContent = btn.getAttribute('data-done');
    setTimeout(function () { status.textContent = ''; }, 4000);
  }
  function copy() {
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(copied, old); else old();
  }
  function old() {
    var i = document.createElement('input');
    i.value = url; i.readOnly = true; i.style.cssText = 'position:fixed;top:0;opacity:0';
    document.body.appendChild(i); i.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (err) {}
    i.remove(); btn.focus();
    if (ok) copied(); else status.textContent = url;
  }
  if (navigator.share && window.matchMedia('(pointer: coarse)').matches) {
    navigator.share({ title: h1 ? h1.textContent.trim() : document.title, url: url })
      .then(function () { log('share'); }, function (err) { if (err && err.name !== 'AbortError') copy(); });
  } else copy();
});

(function () {
  var GA_ID = 'G-L5L1CW94VC';
  // Microsoft Clarity (mapy kliknutí a záznamy návštev, napísaný text skrýva) – načíta sa LEN po „Prijať“.
  // ID projektu (krátky kód, napr. 'abcd1234ef') z clarity.microsoft.com → Settings → Overview.
  var CLARITY_ID = 'ztw441e9m2';          // Microsoft Clarity, projekt „Shoppie web“ (16. 12. 2026)
  var KEY = 'shoppie-consent';
  if (!GA_ID) return;

  var lang = (document.documentElement.lang || 'sk').slice(0, 2);
  var T = {
    sk: { text: 'Shoppie s vaším súhlasom používa analytické cookies (Google Analytics, Microsoft Clarity) na meranie návštevnosti. Bez súhlasu dostane Google len základné údaje bez cookies. Súhlas môžete kedykoľvek zmeniť v pätičke.',
          short: 'Shoppie s vaším súhlasom používa analytické cookies (Google Analytics, Microsoft Clarity) na meranie návštevnosti. Bez súhlasu dostane Google len základné údaje bez cookies. Súhlas môžete kedykoľvek zmeniť v pätičke.',
          yes: 'Prijať', no: 'Odmietnuť', more: 'Viac o cookies', link: 'Cookies' },
    cs: { text: 'Shoppie s vaším souhlasem používá analytické cookies (Google Analytics, Microsoft Clarity) k měření návštěvnosti. Bez souhlasu dostane Google jen základní údaje bez cookies. Souhlas můžete kdykoli změnit v patičce.',
          short: 'Shoppie s vaším souhlasem používá analytické cookies (Google Analytics, Microsoft Clarity) k měření návštěvnosti. Bez souhlasu dostane Google jen základní údaje bez cookies. Souhlas můžete kdykoli změnit v patičce.',
          yes: 'Přijmout', no: 'Odmítnout', more: 'Více o cookies', link: 'Cookies' },
    en: { text: 'With your consent, Shoppie uses analytics cookies (Google Analytics, Microsoft Clarity) to measure visits. Without consent, Google only receives basic data without cookies. You can change your consent any time in the footer.',
          short: 'With your consent, Shoppie uses analytics cookies (Google Analytics, Microsoft Clarity) to measure visits. Without consent, Google only receives basic data without cookies. You can change your consent any time in the footer.',
          yes: 'Accept', no: 'Reject', more: 'More about cookies', link: 'Cookies' },
    de: { text: 'Mit Ihrer Einwilligung verwendet Shoppie Analyse-Cookies (Google Analytics, Microsoft Clarity) zur Besuchsmessung. Ohne Einwilligung erhält Google nur Basisdaten ohne Cookies. Ihre Einwilligung können Sie jederzeit in der Fußzeile ändern.',
          short: 'Mit Ihrer Einwilligung verwendet Shoppie Analyse-Cookies (Google Analytics, Microsoft Clarity) zur Besuchsmessung. Ohne Einwilligung erhält Google nur Basisdaten ohne Cookies. Ihre Einwilligung können Sie jederzeit in der Fußzeile ändern.',
          yes: 'Akzeptieren', no: 'Ablehnen', more: 'Mehr zu Cookies', link: 'Cookies' }
  }[lang] || null;
  if (!T) return;
  // Krátke texty lišty po právnej kontrole (16. 12. 2026): text = počítač, short = mobil.

  // Voľba platí 12 mesiacov (bežná lehota), potom sa lišta ukáže znova.
  var VALID_MS = 365 * 24 * 3600 * 1000;
  function get() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (!v || !v.choice || Date.now() - v.at > VALID_MS) return null;
      return v.choice;
    } catch (e) { return null; }
  }
  function set(v) { try { localStorage.setItem(KEY, JSON.stringify({ choice: v, at: Date.now() })); } catch (e) {} }

  // Pokročilý režim súhlasu (16. 12. 2026, pokyn používateľa): GA sa načíta vždy; bez „Prijať“ posiela
  // len signály bez cookies a bez identifikátora (Google z nich dopočítava štatistiky). Reklamné údaje sú vypnuté vždy (ad_storage, ad_user_data, ad_personalization = denied).
  var loaded = false;
  function loadGA() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('consent', 'default', {
      analytics_storage: get() === 'granted' ? 'granted' : 'denied',
      ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
      functionality_storage: 'denied', personalization_storage: 'denied', security_storage: 'granted'
    });
    gtag('set', 'ads_data_redaction', true);
    gtag('js', new Date());
    gtag('config', GA_ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
    // Samotný skript gtag.js (~186 KB) sa stiahne až po načítaní stránky, keď je prehliadač voľný,
    // alebo pri prvom posune (nie pri ťuknutí – nebrzdí ho) – aby nebrzdil zobrazenie webu (11. 12. 2026). Udalosti dovtedy čakajú v dataLayer.
    var injected = false;
    function inject() {
      if (injected) return;
      injected = true;
      var s = document.createElement('script');
      s.async = true;
      s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
      document.head.appendChild(s);
    }
    ['keydown', 'scroll'].forEach(function (ev) {
      window.addEventListener(ev, inject, { once: true, passive: true });
    });
    function idle() { (window.requestIdleCallback || function (f) { setTimeout(f, 1500); })(inject, { timeout: 3000 }); }
    if (document.readyState === 'complete') idle(); else window.addEventListener('load', idle);
  }
  function consent(v) {
    if (v === 'granted') { if (loaded) gtag('consent', 'update', { analytics_storage: 'granted' }); else loadGA(); if (window.clarity) clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'granted' }); else loadClarity(); }
    else if (loaded) gtag('consent', 'update', { analytics_storage: 'denied' });
    if (v === 'granted') return;
    if (window.clarity) { clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'denied' }); clarity('consent', false); }
  }
  function loadClarity() {
    if (!CLARITY_ID || window.clarity) return;
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = 'https://www.clarity.ms/tag/' + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(window, document, 'clarity', 'script', CLARITY_ID);
    clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'granted' });
  }

  function clearGA() {
    // Odstráni cookies Google Analytics (_ga, _ga_XXXX) a Microsoft Clarity (_clck, _clsk) pre túto doménu.
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (/^(_ga|_cl)/.test(name)) {
        ['', '; domain=' + location.hostname, '; domain=.' + location.hostname.replace(/^www\./, '')].forEach(function (d) {
          document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d;
        });
      }
    });
  }

  function privacyHref() {
    var a = document.querySelector('.site-footer a[href$="privacy.html"]');
    return a ? a.getAttribute('href') + '#web' : '/' + lang + '/privacy.html#web';
  }

  var bar;
  function show() {
    if (bar) { bar.hidden = false; return; }
    bar = document.createElement('div');
    bar.className = 'consent';
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', 'Cookies');
    bar.innerHTML =
      '<p><span class="c-long">' + T.text + '</span><span class="c-short">' + T.short + '</span> <a href="' + privacyHref() + '">' + T.more + '</a></p>' +
      '<div class="consent-buttons">' +
      '<button type="button" class="consent-no">' + T.no + '</button>' +
      '<button type="button" class="consent-yes">' + T.yes + '</button></div>';
    bar.querySelector('.consent-yes').onclick = function () { set('granted'); bar.hidden = true; consent('granted'); };
    bar.querySelector('.consent-no').onclick = function () {
      set('denied'); bar.hidden = true; consent('denied'); clearGA();
    };
    // Lišta je hore v poradí pre klávesnicu a čítačky (hneď za odkazom „Preskočiť na obsah“), vizuálne ostáva dole.
    var skip = document.querySelector('body > a.skip');
    if (skip) skip.insertAdjacentElement('afterend', bar);
    else document.body.insertBefore(bar, document.body.firstChild);
  }

  loadGA();

  // Udalosti pre Google Analytics – bez súhlasu ako signály bez cookies, po „Prijať“ s cookies.
  // Hlavné udalosti v GA: app_store_click, tool_use, social_click (označiť v GA → Správca → Udalosti).
  window.shoppieTrack = function (name, params) {
    if (!loaded) return;
    var p = { page_language: lang };
    for (var k in params || {}) p[k] = params[k];
    gtag('event', name, p);
  };
  var track = window.shoppieTrack;

  // ===== Viac údajov z webu (16. 12. 2026, pokyn používateľa): čo ľudí zaujíma, kde sa zasekávajú, čo chcú v aplikácii.
  // Všetko ide do Google Analytics rovnako ako app_store_click – len po súhlase.
  // Žiadne mená, e-maily ani voľný text od návštevníka (v nástroji Trvanlivosť len názov potraviny zo zoznamu).
  var is404 = !!document.querySelector('meta[name="shoppie-page"][content="404"]');
  function area(el) {
    if (el.closest('.lang, .lang-dd')) return 'lang';
    if (el.closest('.site-header, header')) return 'header';
    if (el.closest('.site-footer')) return 'footer';
    if (el.closest('.howto-rec, .rec-card, .related, .post-related, [class*="rec-"]')) return 'recommended';
    if (el.closest('.app-promo, .post-cta, .hero-cta, .get-app, .get-row')) return 'cta';
    return 'content';
  }
  // A1 Google Play „Čoskoro“ – záujem o Android. A5 kliknutia na odkazy v menu, pätičke, odporúčaných článkoch a jazyk.
  document.addEventListener('click', function (e) {
    if (!e.target.closest) return;
    var soon = e.target.closest('.play-soon');
    if (soon) { track('play_soon_click', { area: area(soon), page_path: location.pathname }); return; }
    var a = e.target.closest('a[href]');
    if (!a || a.href.indexOf('apps.apple.com/') !== -1) return;
    var u;
    try { u = new URL(a.href, location.href); } catch (err) { return; }
    if (u.protocol === 'mailto:') { track('contact_click', { area: area(a), page_path: location.pathname }); return; }
    if (u.host !== location.host) return;
    if (u.pathname === location.pathname && u.hash) return;
    track('nav_click', { area: area(a), link_path: u.pathname, page_path: location.pathname, transport_type: 'beacon' });
  }, true);

  // A3 Videá (keď pribudnú): spustenie a dopozeranie.
  ['play', 'ended'].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      var v = e.target;
      if (!v || v.tagName !== 'VIDEO' || (ev === 'play' && v._shoppiePlayed)) return;
      if (ev === 'play') v._shoppiePlayed = true;
      var src = (v.currentSrc || v.src || '').split('/').pop().split('?')[0];
      track(ev === 'play' ? 'video_start' : 'video_complete', { video: src, page_path: location.pathname });
    }, true);
  });

  // A4 Ako ďaleko ľudia čítajú (25 / 50 / 75 / 100 % stránky), každý prah raz za návštevu stránky.
  (function readDepth() {
    var marks = [25, 50, 75, 100], sent = {}, ticking = false;
    function check() {
      ticking = false;
      var h = document.documentElement.scrollHeight - window.innerHeight;
      if (h < 200) return;
      var pct = Math.round(window.scrollY / h * 100);
      marks.forEach(function (m) {
        if (pct >= m - (m === 100 ? 2 : 0) && !sent[m]) { sent[m] = true; track('read_depth', { percent: m, page_path: location.pathname }); }
      });
    }
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(check); } }, { passive: true });
  })();

  // A7 Stránka sa nenašla – kam chceli ísť a odkiaľ prišli.
  if (is404) {
    var ref = '';
    try { if (document.referrer) { var r = new URL(document.referrer); ref = r.host + r.pathname; } } catch (err) {}
    track('not_found', { page_path: location.pathname, from: ref });
  }

  var LS = function (k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (err) { return null; } };

  // A2 „Pomohol vám tento návod?“ pod každým návodom. Pri „Nie“ ešte dôvod (len výber, bez písania).
  // Odpoveď sa odošle len so súhlasom; bez neho sa otázka aj tak zobrazí a poďakuje (nič sa nemeria).
  (function guideFeedback() {
    var main = document.querySelector('main.howto');
    var art = main && main.querySelector('article');
    if (!art) return;
    var G = {
      sk: ['Pomohol vám tento návod?', 'Áno', 'Nie', 'Čo nebolo v poriadku?', ['Chýba mi tu odpoveď', 'V aplikácii to vyzerá inak', 'Je to príliš zložité', 'Funkcia mi nefunguje'], 'Ďakujeme, pomôže nám to zlepšiť návody aj aplikáciu.', 'Nepýtame sa na meno ani e-mail.'],
      cs: ['Pomohl vám tento návod?', 'Ano', 'Ne', 'Co nebylo v pořádku?', ['Chybí mi tu odpověď', 'V aplikaci to vypadá jinak', 'Je to příliš složité', 'Funkce mi nefunguje'], 'Děkujeme, pomůže nám to zlepšit návody i aplikaci.', 'Neptáme se na jméno ani e-mail.'],
      en: ['Did this guide help you?', 'Yes', 'No', 'What went wrong?', ['My question isn’t answered', 'The app looks different', 'It’s too complicated', 'The feature doesn’t work for me'], 'Thank you – this helps us improve the guides and the app.', 'We don’t ask for your name or email.'],
      de: ['Hat Ihnen diese Anleitung geholfen?', 'Ja', 'Nein', 'Was hat nicht gepasst?', ['Meine Frage wird nicht beantwortet', 'In der App sieht es anders aus', 'Es ist zu kompliziert', 'Die Funktion funktioniert bei mir nicht'], 'Danke – das hilft uns, die Anleitungen und die App zu verbessern.', 'Wir fragen nicht nach Namen oder E-Mail.']
    }[lang];
    if (!G) return;
    var key = 'shoppie-guide:' + location.pathname;
    var box = document.createElement('section');
    box.className = 'guide-feedback card';
    box.setAttribute('aria-label', G[0]);
    function thanks() { box.innerHTML = '<p class="gf-thanks" role="status">' + G[5] + '</p>'; }
    if (LS(key)) thanks();
    else {
      box.innerHTML = '<p class="gf-q">' + G[0] + '</p><div class="gf-buttons"><button type="button" class="btn btn-secondary" data-v="yes">' + G[1] +
        '</button><button type="button" class="btn btn-secondary" data-v="no">' + G[2] + '</button></div><p class="gf-note">' + G[6] + '</p>';
      box.addEventListener('click', function (e) {
        var b = e.target.closest && e.target.closest('button');
        if (!b) return;
        if (b.dataset.v === 'yes') { track('guide_feedback', { helpful: 'yes', question: 'Pomohol návod?', answer: 'Áno', page_path: location.pathname }); LS(key, 'yes'); thanks(); return; }
        if (b.dataset.v === 'no') {
          track('guide_feedback', { helpful: 'no', question: 'Pomohol návod?', answer: 'Nie', page_path: location.pathname }); LS(key, 'no');
          box.innerHTML = '<p class="gf-q">' + G[3] + '</p><div class="gf-buttons gf-reasons">' + G[4].map(function (t, i) {
            return '<button type="button" class="btn btn-secondary" data-r="' + ['no_answer', 'app_differs', 'too_complicated', 'not_working'][i] + '">' + t + '</button>';
          }).join('') + '</div>';
          box.querySelector('button').focus();
          return;
        }
        if (b.dataset.r) { track('guide_feedback_reason', { reason: b.dataset.r, page_path: location.pathname }); thanks(); box.querySelector('.gf-thanks').setAttribute('tabindex', '-1'); box.querySelector('.gf-thanks').focus(); }
      });
    }
    var rec = art.querySelector('.howto-rec');
    if (rec) rec.parentNode.insertBefore(box, rec); else art.appendChild(box);
  })();

  // Anketa „Čo by ste chceli v Shoppie?“ (úvodná stránka, časť Čo chystáme) – len výber možností, odošle sa len so súhlasom.
  (function survey() {
    var slot = document.getElementById('anketa');
    if (!slot) return;
    var S = {
      sk: ['Čo by ste chceli v Shoppie ako ďalšie?', 'Vyberte jednu alebo viac možností. Nepýtame sa na meno ani e-mail.', ['Verziu pre Android', 'Apple Watch', 'Mesačný rozpočet', 'Plánovanie jedál na týždeň', 'Porovnanie cien medzi obchodmi', 'Viac receptov a nápadov na varenie'], 'Odoslať', 'Ďakujeme! Vaše hlasy nám pomôžu rozhodnúť, čo urobíme skôr.', 'Vyberte aspoň jednu možnosť.'],
      cs: ['Co byste chtěli v Shoppie jako další?', 'Vyberte jednu nebo více možností. Neptáme se na jméno ani e-mail.', ['Verzi pro Android', 'Apple Watch', 'Měsíční rozpočet', 'Plánování jídel na týden', 'Porovnání cen mezi obchody', 'Více receptů a nápadů na vaření'], 'Odeslat', 'Děkujeme! Vaše hlasy nám pomohou rozhodnout, co uděláme dřív.', 'Vyberte aspoň jednu možnost.'],
      en: ['What would you like in Shoppie next?', 'Pick one or more. We don’t ask for your name or email.', ['An Android version', 'Apple Watch', 'A monthly budget', 'Weekly meal planning', 'Price comparison between shops', 'More recipes and cooking ideas'], 'Send', 'Thank you! Your votes help us decide what to build first.', 'Please pick at least one option.'],
      de: ['Was wünschen Sie sich als Nächstes in Shoppie?', 'Wählen Sie eine oder mehrere Möglichkeiten. Wir fragen nicht nach Namen oder E-Mail.', ['Eine Android-Version', 'Apple Watch', 'Ein Monatsbudget', 'Wochenplanung für Mahlzeiten', 'Preisvergleich zwischen Geschäften', 'Mehr Rezepte und Kochideen'], 'Senden', 'Danke! Ihre Stimmen helfen uns zu entscheiden, was wir zuerst bauen.', 'Bitte wählen Sie mindestens eine Möglichkeit.']
    }[lang];
    if (!S) return;
    var keys = ['android', 'apple_watch', 'budget', 'meal_plan', 'price_compare', 'recipes'];
    var S_SK = { android: 'Verzia pre Android', apple_watch: 'Apple Watch', budget: 'Mesačný rozpočet', meal_plan: 'Plán jedál', price_compare: 'Porovnanie cien', recipes: 'Viac receptov' };
    slot.className = 'rm-survey card';
    function thanks() { slot.innerHTML = '<h3>' + S[0] + '</h3><p class="gf-thanks" role="status" tabindex="-1">' + S[4] + '</p>'; }
    if (LS('shoppie-survey')) { thanks(); return; }
    slot.innerHTML = '<form><fieldset><legend><h3>' + S[0] + '</h3></legend><p class="meta">' + S[1] + '</p><div class="survey-options">' +
      S[2].map(function (t, i) { return '<label><input type="checkbox" value="' + keys[i] + '"> <span>' + t + '</span></label>'; }).join('') +
      '</div></fieldset><p class="survey-err" role="alert"></p><button type="submit" class="btn">' + S[3] + '</button></form>';
    slot.querySelector('form').addEventListener('change', function () { slot.querySelector('.survey-err').textContent = ''; });
    slot.querySelector('form').addEventListener('submit', function (e) {
      e.preventDefault();
      var picked = [].slice.call(slot.querySelectorAll('input:checked')).map(function (i) { return i.value; });
      if (!picked.length) { slot.querySelector('.survey-err').textContent = S[5]; return; }
      picked.forEach(function (k) { track('survey_vote', { choice: k, question: 'Čo chcú v Shoppie (úvodná stránka)', answer: S_SK[k] || k }); });
      LS('shoppie-survey', picked.join(','));
      thanks();
      slot.querySelector('.gf-thanks').focus();
    });
  })();

  // Ankety pod článkami blogu (30. 12. 2026, pokyn používateľa): vždy jedna otázka, odpoveď sa odošle ťuknutím a ukáže sa ďalšia.
  // Udalosť article_poll; question a answer sú vždy po slovensky (vo všetkých jazykoch webu), aby boli v GA čitateľné a spočítali sa spolu.
  (function articlePolls() {
    var art = document.querySelector('main.post article');
    if (!art) return;
    var P = {
      sk: { label: 'Krátka otázka', note: 'Nepýtame sa na meno ani e-mail.', next: 'Ďakujeme! Ešte jedna otázka:', done: 'Ďakujeme, vaše odpovede nám pomôžu.',
        wish: ['Čo by vám pri nákupoch najviac pomohlo?', 'Porovnanie cien medzi obchodmi', 'Plán jedál na týždeň', 'Mesačný rozpočet', 'Verzia pre Android'],
        list: ['Ako si doma píšete nákupný zoznam?', 'Na papier', 'Do mobilu', 'Držím ho v hlave', 'Nepíšem si ho'],
        found: ['Našli ste v článku, čo ste hľadali?', 'Áno', 'Nie'] },
      cs: { label: 'Krátká otázka', note: 'Neptáme se na jméno ani e-mail.', next: 'Děkujeme! Ještě jedna otázka:', done: 'Děkujeme, vaše odpovědi nám pomohou.',
        wish: ['Co by vám při nákupech nejvíc pomohlo?', 'Porovnání cen mezi obchody', 'Plán jídel na týden', 'Měsíční rozpočet', 'Verze pro Android'],
        list: ['Jak si doma píšete nákupní seznam?', 'Na papír', 'Do mobilu', 'Držím ho v hlavě', 'Nepíšu si ho'],
        found: ['Našli jste v článku, co jste hledali?', 'Ano', 'Ne'] },
      en: { label: 'Quick question', note: 'We don’t ask for your name or email.', next: 'Thank you! One more question:', done: 'Thank you, your answers help us.',
        wish: ['What would help you most with grocery shopping?', 'Comparing prices between shops', 'A weekly meal plan', 'A monthly budget', 'An Android version'],
        list: ['How do you write your shopping list?', 'On paper', 'On my phone', 'I keep it in my head', 'I don’t make one'],
        found: ['Did you find what you were looking for?', 'Yes', 'No'] },
      de: { label: 'Kurze Frage', note: 'Wir fragen nicht nach Namen oder E-Mail.', next: 'Danke! Noch eine Frage:', done: 'Danke, Ihre Antworten helfen uns.',
        wish: ['Was würde Ihnen beim Einkaufen am meisten helfen?', 'Preisvergleich zwischen Geschäften', 'Essensplan für die Woche', 'Ein Monatsbudget', 'Eine Android-Version'],
        list: ['Wie schreiben Sie Ihre Einkaufsliste?', 'Auf Papier', 'Auf dem Handy', 'Ich habe sie im Kopf', 'Ich schreibe keine'],
        found: ['Haben Sie im Artikel gefunden, was Sie gesucht haben?', 'Ja', 'Nein'] }
    }[lang];
    if (!P) return;
    var GA = {
      wish: ['Čo by pomohlo pri nákupoch', 'Porovnanie cien', 'Plán jedál', 'Mesačný rozpočet', 'Verzia pre Android'],
      list: ['Ako si píšu nákupný zoznam', 'Na papier', 'Do mobilu', 'V hlave', 'Nepíšu si ho'],
      found: ['Našli v článku, čo hľadali', 'Áno', 'Nie']
    };
    // Prvé dve otázky dostane každý raz pre celý web, tretiu raz pri každom článku.
    function key(q) { return 'shoppie-poll-' + q + (q === 'found' ? ':' + location.pathname : ''); }
    var queue = ['wish', 'list', 'found'].filter(function (q) { return !LS(key(q)); });
    if (!queue.length) return;
    var box = document.createElement('section');
    box.className = 'guide-feedback article-poll card';
    box.setAttribute('aria-label', P.label);
    function ask(first) {
      var q = queue[0];
      box.innerHTML = (first ? '' : '<p class="gf-note ap-next">' + P.next + '</p>') + '<p class="gf-q" tabindex="-1">' + P[q][0] + '</p><div class="gf-buttons">' +
        P[q].slice(1).map(function (t, i) { return '<button type="button" class="btn btn-secondary" data-i="' + (i + 1) + '">' + t + '</button>'; }).join('') +
        '</div><p class="gf-note">' + P.note + '</p>';
    }
    box.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('button');
      if (!b || !queue.length) return;
      var q = queue.shift(), i = +b.dataset.i;
      track('article_poll', { question: GA[q][0], answer: GA[q][i], page_path: location.pathname });
      LS(key(q), '1');
      if (queue.length) { ask(false); box.querySelector('.gf-q').focus({ preventScroll: true }); }
      else { box.innerHTML = '<p class="gf-thanks" role="status" tabindex="-1">' + P.done + '</p>'; box.querySelector('.gf-thanks').focus({ preventScroll: true }); }
    });
    ask(true);
    var before = art.querySelector('.food-note') || art.querySelector('.post-cta');
    if (before) before.parentNode.insertBefore(box, before); else art.appendChild(box);
  })();

  // Kliknutie na App Store (len aplikácia Shoppie) → app_store_click; campaign = parameter ct (napr. web-home-hero-de).
  // Na iPhone sa App Store otvorí hneď a stránka zanikne skôr, než sa udalosť odošle – preto navigáciu
  // pozdržíme, kým GA potvrdí odoslanie (najviac 400 ms).
  document.addEventListener('click', function (e) {
    if (!loaded || !e.target.closest) return;
    var a = e.target.closest('a[href]');
    if (!a) return;
    var href = a.href;
    var social = (href.match(/^https:\/\/(?:www\.)?(facebook|instagram|pinterest|tiktok)\.com\//) || [])[1];
    if (social) { gtag('event', 'social_click', { network: social, page_language: lang, transport_type: 'beacon' }); return; }
    if (href.indexOf('apps.apple.com/') === -1 || href.indexOf('id6832107172') === -1) return;
    var ct = (href.match(/[?&]ct=([^&#]*)/) || [])[1] || '';
    var plain = e.button === 0 && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey && (!a.target || a.target === '_self');
    var done = false;
    function go() { if (!done) { done = true; location.href = href; } }
    var params = { campaign: decodeURIComponent(ct), page_language: lang, transport_type: 'beacon' };
    if (plain) { e.preventDefault(); params.event_callback = go; setTimeout(go, 400); }
    gtag('event', 'app_store_click', params);
  }, true);

  // Skript sa načítava s „defer“ – DOM už môže byť hotový, preto nečakáme slepo na DOMContentLoaded.
  function onReady() {
    if (get() === 'granted') (window.requestIdleCallback || function (f) { setTimeout(f, 2000); })(loadClarity);
    if (is404) return;  // stránka 404 nemá štýly ani pätičku – lištu neukazujeme, meria sa len pri skoršom „Prijať“
    if (!get()) show();
    // Päta (vlna 2): tlačidlo patrí do <li class="footer-cookies"> v stĺpci Súkromie; staršia päta – na koniec .site-footer nav.
    var slot = document.querySelector('.site-footer .footer-cookies');
    var nav = slot || document.querySelector('.site-footer nav');
    if (nav) {
      // „Cookies“ otvára lištu, nikam nevedie – preto tlačidlo (vyzerá ako odkaz), nie <a href="#">.
      var link = document.createElement('button');
      link.type = 'button';
      link.className = 'link-btn';
      link.textContent = T.link;
      link.onclick = function () { show(); var b = bar && bar.querySelector('button'); if (b) b.focus(); };
      if (!slot) nav.appendChild(document.createTextNode(' · '));
      nav.appendChild(link);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', onReady);
  else onReady();
})();

/* Široké tabuľky (napr. Index košíka): keď sa na displej nezmestia, nad tabuľkou sa ukáže „posuňte do strany“ –
   jemný tieň na okraji ľudia prehliadali a mysleli si, že tabuľka je orezaná. */
(function tableHint() {
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', tableHint); return; }
  var l = (document.documentElement.lang || 'sk').slice(0, 2);
  var txt = { sk: 'Tabuľku posuňte do strany →', cs: 'Tabulku posuňte do strany →', en: 'Swipe the table sideways →', de: 'Tabelle zur Seite wischen →' }[l] || 'Swipe the table sideways →';
  function check() {
    var ws = document.querySelectorAll('.table-wrap');
    for (var i = 0; i < ws.length; i++) {
      var w = ws[i], n = w.previousElementSibling, has = n && n.classList.contains('table-hint');
      var over = w.scrollWidth > w.clientWidth + 4;
      if (over && !has) { var p = document.createElement('p'); p.className = 'table-hint'; p.textContent = txt; w.parentNode.insertBefore(p, w); }
      else if (!over && has) n.remove();
    }
  }
  check();
  var t; window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(check, 200); });
})();
