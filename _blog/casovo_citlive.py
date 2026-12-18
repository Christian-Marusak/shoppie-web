#!/usr/bin/env python3
"""Zoznam článkov s časovo citlivými údajmi (pole "time_sensitive" v _blog/posts/*.json).

Použitie:  python3 _blog/casovo_citlive.py          – aktívne (until chýba/null alebo ešte neprešiel)
           python3 _blog/casovo_citlive.py --vsetky – aj tie, ktorým už skončila platnosť
Večerná Kontrola (social/cloud-ulohy/kontrola.md) každý článok zo zoznamu overí u zdroja a hlási,
čo treba aktualizovať. Opravy robí používateľ s Claudom na Macu (pokyn používateľa 18. 12. 2026).
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://shoppieapp.eu"


def main():
    all_ = "--vsetky" in sys.argv
    today = date.today().isoformat()
    rows = []
    for f in sorted((ROOT / "_blog" / "posts").glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        ts = p.get("time_sensitive")
        if not ts:
            continue
        until = ts.get("until")
        if until and until < today and not all_:
            continue
        rows.append((p, ts, f.name))
    if not rows:
        print("Žiadne aktívne časovo citlivé články.")
        return
    for p, ts, name in rows:
        print(f"## {p['id']}  (súbor {name}, naposledy upravené {p.get('updated', p['date'])}, "
              f"kontrolovať do {ts.get('until') or 'natrvalo'})")
        print(f"- Čo sa môže zmeniť: {ts['what']}")
        for u in ts.get("sources", []):
            print(f"- Overiť: {u}")
        for l, L in p["langs"].items():
            print(f"- {l.upper()}: {SITE}/{l}/blog/{L['slug']}.html")
        print()


if __name__ == "__main__":
    main()
