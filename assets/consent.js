/* Cookie lišta a Google Analytics 4.
   GA sa načíta AŽ po kliknutí na „Prijať“. Bez súhlasu sa nič nenačíta a nič sa neukladá okrem voľby
   v localStorage. Voľbu zmeníte odkazom „Cookies“ v pätičke. Meriace ID je nižšie (GA_ID). */
(function () {
  var GA_ID = 'G-L5L1CW94VC';          // napr. 'G-ABC123XYZ' z Google Analytics → Správca → Dátové toky
  var KEY = 'shoppie-consent';
  if (!GA_ID) return;

  var lang = (document.documentElement.lang || 'sk').slice(0, 2);
  var T = {
    sk: { text: 'Používame cookies Google Analytics, aby sme videli, ktoré stránky vám pomáhajú. Spustia sa len s vaším súhlasom.',
          yes: 'Prijať', no: 'Odmietnuť', more: 'Viac', link: 'Cookies' },
    cs: { text: 'Používáme cookies Google Analytics, abychom viděli, které stránky vám pomáhají. Spustí se jen s vaším souhlasem.',
          yes: 'Přijmout', no: 'Odmítnout', more: 'Více', link: 'Cookies' },
    en: { text: 'We use Google Analytics cookies to see which pages help you. They only run with your consent.',
          yes: 'Accept', no: 'Decline', more: 'More', link: 'Cookies' }
  }[lang] || null;
  if (!T) return;

  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  var loaded = false;
  function loadGA() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date());
    gtag('config', GA_ID, { anonymize_ip: true });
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
