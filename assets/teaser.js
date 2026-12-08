/* Teaser Shoppie 1.2 (do vydania):
   – nálepky sa po ťuknutí otočia a ukážu novinku,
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

  // 2) „rozdanie“ nálepiek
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
