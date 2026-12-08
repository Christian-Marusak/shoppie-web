/* Cookie lišta a Google Analytics 4.
   GA sa načíta AŽ po kliknutí na „Prijať“. Bez súhlasu sa nič nenačíta a nič sa neukladá okrem voľby
   v localStorage. Voľbu zmeníte odkazom „Cookies“ v pätičke. Meriace ID je nižšie (GA_ID). */
/* Výber jazyka: z tlačidiel SK/CS/EN/DE urobí rozbaľovacie menu (6. 12. 2026, aby sa hlavička zmestila na mobil). */
(function langMenu() {
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', langMenu); return; }
  var ul = document.querySelector('nav ul.lang');
  if (!ul) return;
  var cur = ul.querySelector('a[aria-current="true"]');
  var code = cur ? (cur.querySelector('[aria-hidden="true"]') || cur).textContent.trim() : 'Lang';
  var nav = ul.parentNode;
  var btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'lang-btn';
  btn.setAttribute('aria-haspopup', 'true'); btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-label', (nav.getAttribute('aria-label') || 'Language') + ': ' + (cur ? cur.title : code));
  btn.textContent = code;
  nav.classList.add('lang-dd');
  nav.insertBefore(btn, ul);
  function set(open) { ul.classList.toggle('open', open); btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  btn.addEventListener('click', function (e) { e.stopPropagation(); set(!ul.classList.contains('open')); });
  document.addEventListener('click', function (e) { if (!nav.contains(e.target)) set(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { set(false); btn.focus(); } });
})();

(function () {
  var GA_ID = 'G-L5L1CW94VC';          // napr. 'G-ABC123XYZ' z Google Analytics → Správca → Dátové toky
  var KEY = 'shoppie-consent';
  if (!GA_ID) return;

  var lang = (document.documentElement.lang || 'sk').slice(0, 2);
  var T = {
    sk: { text: 'Cookies nám pomáhajú zistiť, ktoré články a návody vás zaujímajú, aby sme mohli web robiť lepším. Používame na to Google Analytics. Voľbu môžete kedykoľvek zmeniť odkazom „Cookies“ v pätičke.',
          yes: 'Prijať', no: 'Odmietnuť', more: 'Viac o cookies', link: 'Cookies' },
    cs: { text: 'Cookies nám pomáhají zjistit, které články a návody vás zajímají, abychom mohli web dělat lepším. Používáme k tomu Google Analytics. Volbu můžete kdykoli změnit odkazem „Cookies“ v patičce.',
          yes: 'Přijmout', no: 'Odmítnout', more: 'Více o cookies', link: 'Cookies' },
    en: { text: 'Cookies help us see which articles and guides you find useful, so we can make the website better. We use Google Analytics for this. You can change your choice any time with the “Cookies” link in the footer.',
          yes: 'Accept', no: 'Reject', more: 'More about cookies', link: 'Cookies' },
    de: { text: 'Cookies helfen uns zu erkennen, welche Artikel und Anleitungen Sie nützlich finden, damit wir die Website verbessern können. Dafür nutzen wir Google Analytics. Ihre Wahl können Sie jederzeit über den Link „Cookies“ in der Fußzeile ändern.',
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

  var loaded = false;
  function loadGA() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date());
    gtag('config', GA_ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
  }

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
      '<p>' + T.text + ' <a href="' + privacyHref() + '">' + T.more + '</a></p>' +
      '<div class="consent-buttons">' +
      '<button type="button" class="consent-no">' + T.no + '</button>' +
      '<button type="button" class="consent-yes">' + T.yes + '</button></div>';
    bar.querySelector('.consent-yes').onclick = function () { set('granted'); bar.hidden = true; loadGA(); };
    bar.querySelector('.consent-no').onclick = function () {
      var was = get() === 'granted';
      set('denied'); bar.hidden = true; clearGA();
      if (was && loaded) location.reload();
    };
    document.body.appendChild(bar);
  }

  if (get() === 'granted') loadGA();

  // Kliknutie na tlačidlo App Store (len aplikácia Shoppie) → udalosť app_store_click, v GA označená ako hlavná udalosť.
  // Posiela sa len so súhlasom (gtag existuje až po loadGA). campaign = parameter ct z odkazu, napr. web-home-hero-de.
  document.addEventListener('click', function (e) {
    if (!loaded || !e.target.closest) return;
    var a = e.target.closest('a[href*="apps.apple.com/"]');
    if (!a || a.href.indexOf('id6832107172') === -1) return;
    var ct = (a.href.match(/[?&]ct=([^&#]*)/) || [])[1] || '';
    gtag('event', 'app_store_click', { campaign: decodeURIComponent(ct), page_language: lang, transport_type: 'beacon' });
  }, true);

  document.addEventListener('DOMContentLoaded', function () {
    if (!get()) show();
    var nav = document.querySelector('.site-footer nav');
    if (nav) {
      var link = document.createElement('a');
      link.href = '#';
      link.textContent = T.link;
      link.onclick = function (e) { e.preventDefault(); show(); };
      nav.insertBefore(document.createTextNode(' · '), null);
      nav.appendChild(link);
    }
  });
})();
