/* Teaser Shoppie 1.2 (do vydania v januári 2027):
   – nálepky sa po ťuknutí otočia a ukážu novinku,
   – odpočet do januára (podľa hodín návštevníka), po 1. 1. sa schová,
   – ak sekciu pri načítaní ešte nevidno, nálepky sa pri prvom zobrazení „rozdajú“. */
(function () {
  var box = document.querySelector('.teaser');
  if (!box) return;

  // 1) otáčanie nálepiek
  var cards = box.querySelectorAll('.tz');
  for (var i = 0; i < cards.length; i++) {
    cards[i].addEventListener('click', function () {
      this.setAttribute('aria-pressed', this.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
    });
  }

  // 2) odpočet
  var cd = box.querySelector('.teaser-count');
  if (cd) {
    var to = new Date(cd.getAttribute('data-to')).getTime();
    var el = {};
    ['d', 'h', 'm', 's'].forEach(function (u) { el[u] = cd.querySelector('[data-u="' + u + '"]'); });
    var dl = cd.querySelector('[data-forms]'), forms = dl.getAttribute('data-forms').split('|');
    var pad = function (n) { return (n < 10 ? '0' : '') + n; };
    var timer;
    var tick = function () {
      var left = Math.floor((to - Date.now()) / 1000);
      if (!(left > 0)) { cd.hidden = true; if (timer) clearInterval(timer); return false; }
      var d = Math.floor(left / 86400);
      el.d.textContent = d;
      el.h.textContent = pad(Math.floor(left % 86400 / 3600));
      el.m.textContent = pad(Math.floor(left % 3600 / 60));
      el.s.textContent = pad(left % 60);
      dl.textContent = d === 1 ? forms[0] : (d >= 2 && d <= 4 ? forms[1] : forms[2]);
      return true;
    };
    if (tick()) { cd.hidden = false; timer = setInterval(tick, 1000); }
  }

  // 3) „rozdanie“ nálepiek
  var list = box.querySelector('.teaser-cards');
  if (!list || !('IntersectionObserver' in window)) return;
  if (list.getBoundingClientRect().top < window.innerHeight) return; // už je vidno – nič neskrývať
  box.classList.add('will-deal');
  var io;
  var check = function () { if (list.getBoundingClientRect().top < window.innerHeight * 0.9) show(); };
  var show = function () {
    box.classList.add('is-in');
    if (io) io.disconnect();
    window.removeEventListener('scroll', check);
  };
  io = new IntersectionObserver(function (entries) {
    if (entries.some(function (e) { return e.isIntersecting; })) show();
  }, { rootMargin: '0px 0px -10% 0px' });
  io.observe(list);
  window.addEventListener('scroll', check, { passive: true }); // poistka, ak by observer nezareagoval
})();
