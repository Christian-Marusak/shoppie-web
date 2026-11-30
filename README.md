# Shoppie – web

Statický web pre iOS appku Shoppie (úvod, podpora, ochrana súkromia) v slovenčine, češtine a angličtine.
Čisté HTML + `assets/style.css`. Google Analytics 4 sa načíta len po súhlase v cookie lište (`assets/consent.js`); písma sú uložené na webe.

- `index.html` – presmeruje podľa jazyka prehliadača na `sk/`, `cs/` alebo `en/`
- `sk/`, `cs/`, `en/` – `index.html`, `support.html`, `privacy.html`
- `404.html` – stránka pre neexistujúce adresy
- `CNAME` – vlastná doména pre GitHub Pages: **https://shoppieapp.eu**
