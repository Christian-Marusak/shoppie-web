/* Cookie lišta a Google Analytics 4.
   GA sa načíta AŽ po kliknutí na „Prijať“. Bez súhlasu sa nič nenačíta a nič sa neukladá okrem voľby
   v localStorage. Voľbu zmeníte odkazom „Cookies“ v pätičke. Meriace ID je nižšie (GA_ID). */
(function () {
  var GA_ID = 'G-L5L1CW94VC';          // napr. 'G-ABC123XYZ' z Google Analytics → Správca → Dátové toky
  var KEY = 'shoppie-consent';
  if (!GA_ID) return;

  var lang = (document.documentElement.lang || 'sk').slice(0, 2);
  var T = {
    sk: { text: 'Smieme použiť analytické cookies Google Analytics? Pomôžu nám zistiť, ktoré stránky sú užitočné. Bez súhlasu sa nenačítajú a súhlas môžete kedykoľvek zmeniť odkazom „Cookies“ v pätičke.',
          yes: 'Prijať', no: 'Odmietnuť', more: 'Viac o cookies', link: 'Cookies' },
    cs: { text: 'Smíme použít analytické cookies Google Analytics? Pomohou nám zjistit, které stránky jsou užitečné. Bez souhlasu se nenačtou a souhlas můžete kdykoli změnit odkazem „Cookies“ v patičce.',
          yes: 'Přijmout', no: 'Odmítnout', more: 'Více o cookies', link: 'Cookies' },
    en: { text: 'May we use Google Analytics cookies? They help us see which pages are useful. Nothing loads without your consent, and you can change it any time with the “Cookies” link in the footer.',
          yes: 'Accept', no: 'Reject', more: 'More about cookies', link: 'Cookies' }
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
