#!/usr/bin/env python3
"""Pošle adresy webu cez IndexNow (Bing, Seznam, Yandex a ďalší). Google IndexNow nepoužíva.

Použitie:
  python3 _blog/indexnow.py                 # všetky adresy zo sitemap.xml
  python3 _blog/indexnow.py <url> [<url>…]  # len vybrané adresy (napr. nový článok v SK, CS, EN)
Kľúč je súbor <kľúč>.txt v koreni webu (musí byť naživo).
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST = "shoppieapp.eu"


def key():
    for f in ROOT.glob("*.txt"):
        if re.fullmatch(r"[0-9a-f]{32}", f.stem) and f.read_text().strip() == f.stem:
            return f.stem
    sys.exit("Kľúč IndexNow (<hex>.txt v koreni) sa nenašiel.")


def main():
    urls = sys.argv[1:] or re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text())
    k = key()
    body = {"host": HOST, "key": k, "keyLocation": f"https://{HOST}/{k}.txt", "urlList": urls}
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: {r.status} ({len(urls)} adries)")
    except urllib.error.HTTPError as e:
        sys.exit(f"IndexNow: chyba {e.code} {e.read()[:200]!r}")


if __name__ == "__main__":
    main()
