/* Cookie lišta a Google Analytics 4 v rozšírenom režime súhlasu (od 10. 12. 2026): GA sa načíta vždy, ale kým
   návštevník neklikne „Prijať“, nepoužíva cookies ani identifikátory (len anonymné signály). Voľba sa ukladá
   v localStorage a zmeníte ju odkazom „Cookies“ v pätičke. Meriace ID je nižšie (GA_ID). */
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
    sk: ['Shoppie je zatiaľ len pre iPhone.', 'Sledujte nás na Facebooku'],
    cs: ['Shoppie je zatím jen pro iPhone.', 'Sledujte nás na Facebooku'],
    en: ['Shoppie is only for iPhone for now.', 'Follow us on Facebook'],
    de: ['Shoppie gibt es derzeit nur fürs iPhone.', 'Folgen Sie uns auf Facebook']
  }[l] || ['Shoppie is only for iPhone for now.', 'Follow us on Facebook'];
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

(function () {
  var GA_ID = 'G-L5L1CW94VC';          // napr. 'G-ABC123XYZ' z Google Analytics → Správca → Dátové toky
  var KEY = 'shoppie-consent';
  if (!GA_ID) return;

  var lang = (document.documentElement.lang || 'sk').slice(0, 2);
  var T = {
    sk: { short: 'Google Analytics nám pomáha zlepšovať web. Údaje nikomu nepredávame.',
          text: 'Cookies nám pomáhajú zistiť, ktoré články a návody vás zaujímajú, aby sme mohli web robiť lepším. Používame na to Google Analytics. Bez súhlasu meriame len anonymne, bez cookies, a údaje nikomu nepredávame. Voľbu môžete kedykoľvek zmeniť odkazom „Cookies“ v pätičke.',
          yes: 'Prijať', no: 'Odmietnuť', more: 'Viac o cookies', link: 'Cookies' },
    cs: { short: 'Google Analytics nám pomáhá zlepšovat web. Údaje nikomu neprodáváme.',
          text: 'Cookies nám pomáhají zjistit, které články a návody vás zajímají, abychom mohli web dělat lepším. Používáme k tomu Google Analytics. Bez souhlasu měříme jen anonymně, bez cookies, a údaje nikomu neprodáváme. Volbu můžete kdykoli změnit odkazem „Cookies“ v patičce.',
          yes: 'Přijmout', no: 'Odmítnout', more: 'Více o cookies', link: 'Cookies' },
    en: { short: 'Google Analytics helps us improve the website. We never sell data.',
          text: 'Cookies help us see which articles and guides you find useful, so we can make the website better. We use Google Analytics for this. Without your consent we only measure anonymously, without cookies, and we never sell data. You can change your choice any time with the “Cookies” link in the footer.',
          yes: 'Accept', no: 'Reject', more: 'More about cookies', link: 'Cookies' },
    de: { short: 'Google Analytics hilft uns, die Website zu verbessern. Wir verkaufen keine Daten.',
          text: 'Cookies helfen uns zu erkennen, welche Artikel und Anleitungen Sie nützlich finden, damit wir die Website verbessern können. Dafür nutzen wir Google Analytics. Ohne Ihre Einwilligung messen wir nur anonym, ohne Cookies, und wir verkaufen keine Daten. Ihre Wahl können Sie jederzeit über den Link „Cookies“ in der Fußzeile ändern.',
          yes: 'Akzeptieren', no: 'Ablehnen', more: 'Mehr zu Cookies', link: 'Cookies' }
  }[lang] || null;
  if (!T) return;

  // Voľba platí 12 mesiacov (odporúčanie Úradu pre reguláciu elektronických komunikácií, 2025), potom sa lišta ukáže znova.
  var VALID_MS = 365 * 24 * 3600 * 1000;
  function get() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (!v || !v.choice || Date.now() - v.at > VALID_MS) return null;
      return v.choice;
    } catch (e) { return null; }
  }
  function set(v) { try { localStorage.setItem(KEY, JSON.stringify({ choice: v, at: Date.now() })); } catch (e) {} }

  // Rozšírený režim súhlasu Google (Consent Mode v2, pokyn používateľa 10. 12. 2026):
  // GA sa načíta vždy, ale bez súhlasu nepoužíva cookies ani identifikátory – posiela len anonymné signály
  // (napr. „niekto zobrazil stránku“), z ktorých Google dopočíta štatistiku. Po „Prijať“ sa povolia cookies GA.
  // Reklamné údaje sú vypnuté vždy (ad_storage, ad_user_data, ad_personalization = denied) – nič nepredávame.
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
  function consent(v) { if (loaded) gtag('consent', 'update', { analytics_storage: v }); }

  function clearGA() {
    // Odstráni cookies Google Analytics (_ga, _ga_XXXX) pre túto doménu.
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (/^_ga/.test(name)) {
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

  // Udalosti pre Google Analytics – bez súhlasu idú ako anonymné signály bez cookies (rozšírený režim súhlasu).
  // Hlavné udalosti v GA: app_store_click, tool_use, social_click (označiť v GA → Správca → Udalosti).
  window.shoppieTrack = function (name, params) {
    if (!loaded) return;
    var p = { page_language: lang };
    for (var k in params || {}) p[k] = params[k];
    gtag('event', name, p);
  };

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
