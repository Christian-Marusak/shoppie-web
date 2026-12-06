#!/usr/bin/env python3
"""Index košíka Shoppie – stiahne oficiálne priemerné ceny potravín a vypočíta cenu týždenného košíka.

Použitie:  python3 _blog/kosik_data.py
Zdroje (všetky voľne dostupné, CC BY 4.0):
  - Štatistický úrad SR, STATdata, sp1828ms – Priemerné spotrebiteľské ceny vybraných výrobkov (mesačne, od 2023)
  - Český statistický úřad, DataStat, CEN0101N (od 2026) a CEN0101D (do 2025) – Průměrné spotřebitelské ceny
  - ECB – mesačný priemerný kurz CZK/EUR (EXR.M.CZK.EUR.SP00.A)
Výsledok: _kosik/data.json (zdroj pre stránku, generuje _blog/kosik.py) a assets/kosik/index-kosika.csv (na stiahnutie).
Košík a množstvá sú NAŠA voľba (týždenný nákup 4-člennej domácnosti), nie oficiálna štatistika – stránka to tak aj uvádza.
"""
import csv
import io
import json
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_kosik" / "data.json"
CSV_OUT = ROOT / "assets" / "kosik" / "index-kosika.csv"

SK_URL = "https://statdata.statistics.sk/public/api/dc/opendata/cube/dataset/sp1828ms/download?lang=SK&type=CSV"
CZ_URLS = ["https://data.csu.gov.cz/opendata/sady/CEN0101D/distribuce/csv",
           "https://data.csu.gov.cz/opendata/sady/CEN0101N/distribuce/csv"]
ECB_URL = "https://data-api.ecb.europa.eu/service/data/EXR/M.CZK.EUR.SP00.A?format=csvdata&startPeriod=2023-01"

# id, množstvo za týždeň, jednotka, názvy SK/CS/EN,
# SK kód (sp1828ms) a násobok ceny na 1 jednotku košíka, CZ názov (ČSÚ) a násobok
BASKET = [
    ("chlieb", 1.5, "kg", "Chlieb", "Chléb", "Bread", "0111310001", 1, "Chléb konzumní kmínový [1 kg]", 1),
    ("pecivo", 1.0, "kg", "Pečivo (rožky)", "Pečivo (rohlíky)", "Bread rolls", "0111330001", 25, "Pečivo pšeničné bílé [1 kg]", 1),
    ("mlieko", 7.0, "l", "Mlieko polotučné", "Mléko polotučné", "Semi-skimmed milk", "0114210001", 1, "Mléko polotučné pasterované [1 l]", 1),
    ("maslo", 0.5, "kg", "Maslo", "Máslo", "Butter", "0115110001", 4, "Máslo [1 kg]", 1),
    ("vajcia", 2.0, "×10 ks", "Vajcia", "Vejce", "Eggs", "0114720002", 1, "Vejce slepičí čerstvá [10 ks]", 1),
    ("eidam", 0.4, "kg", "Syr eidam", "Sýr eidam", "Edam cheese", "0114550001", 1, "Eidamská cihla [1 kg]", 1),
    ("tvaroh", 0.5, "kg", "Tvaroh", "Tvaroh", "Quark", "0114510002", 4, "Tvaroh měkký konzumní [1 kg]", 1),
    ("jogurt", 8.0, "ks", "Ovocný jogurt (150 g)", "Ovocný jogurt (150 g)", "Fruit yogurt (150 g)", "0114420001", 1, "Smetanový jogurt ovocný [150 g]", 1),
    ("kura", 1.5, "kg", "Kurča celé", "Kuře celé", "Whole chicken", "0112410001", 1, "Kuřata kuchaná celá [1 kg]", 1),
    ("bravcove", 1.0, "kg", "Bravčová krkovička", "Vepřová krkovice", "Pork neck", "0112210001", 1, "Vepřová krkovice [1 kg]", 1),
    ("sunka", 0.3, "kg", "Šunka", "Šunka", "Ham", "0112710001", 1, "Šunka vepřová [1 kg]", 1),
    ("parky", 0.5, "kg", "Párky", "Párky", "Frankfurters", "0112720002", 1, "Párky [1 kg]", 1),
    ("zemiaky", 2.5, "kg", "Zemiaky", "Brambory", "Potatoes", "0117410001", 1, "Konzumní brambory [1 kg]", 1),
    ("cibula", 1.0, "kg", "Cibuľa", "Cibule", "Onions", "0117120001", 1, "Cibule suchá [1 kg]", 1),
    ("mrkva", 1.0, "kg", "Mrkva", "Mrkev", "Carrots", "0117110002", 1, "Mrkev [1 kg]", 1),
    ("paradajky", 1.0, "kg", "Paradajky", "Rajčata", "Tomatoes", "0117150001", 4, "Rajská jablka červená kulatá [1 kg]", 1),
    ("paprika", 0.5, "kg", "Paprika", "Paprika", "Peppers", "0117150002", 1, "Papriky [1 kg]", 1),
    ("uhorka", 0.5, "kg", "Uhorka šalátová", "Okurka salátová", "Cucumber", "0117150003", 1, "Okurky salátové [1 kg]", 1),
    ("jablka", 2.0, "kg", "Jablká", "Jablka", "Apples", "0116110001", 1, "Jablka konzumní [1 kg]", 1),
    ("banany", 1.5, "kg", "Banány", "Banány", "Bananas", "0116130001", 1, "Banány žluté [1 kg]", 1),
    ("ryza", 0.5, "kg", "Ryža", "Rýže", "Rice", "0111110001", 1, "Rýže loupaná dlouhozrnná [1 kg]", 1),
    ("cestoviny", 0.5, "kg", "Cestoviny vaječné", "Těstoviny vaječné", "Egg pasta", "0111610001", 2, "Těstoviny vaječné [1 kg]", 1),
    ("muka", 1.0, "kg", "Múka hladká", "Mouka hladká", "Plain flour", "0111210001", 1, "Pšeničná mouka hladká [1 kg]", 1),
    ("olej", 0.5, "l", "Olej", "Olej", "Cooking oil", "0115410001", 1, "Olej rostlinný [1 l]", 1),
    ("cukor", 0.5, "kg", "Cukor", "Cukr", "Sugar", "0118110001", 1, "Cukr krystalový [1 kg]", 1),
]


# Nemecké názvy pre /de/index-kosika/ (id → názov)
NAMES_DE = {
    "chlieb": "Brot", "pecivo": "Brötchen", "mlieko": "Teilentrahmte Milch", "maslo": "Butter", "vajcia": "Eier",
    "eidam": "Edamer", "tvaroh": "Quark", "jogurt": "Fruchtjoghurt (150 g)", "kura": "Ganzes Hähnchen",
    "bravcove": "Schweinenacken", "sunka": "Schinken", "parky": "Würstchen", "zemiaky": "Kartoffeln", "cibula": "Zwiebeln",
    "mrkva": "Karotten", "paradajky": "Tomaten", "paprika": "Paprika", "uhorka": "Salatgurke", "jablka": "Äpfel",
    "banany": "Bananen", "ryza": "Reis", "cestoviny": "Eiernudeln", "muka": "Weizenmehl (Type 405 / glatt)", "olej": "Speiseöl",
    "cukor": "Zucker",
}


def get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": "shoppieapp.eu basket index (open data)"})
    return urllib.request.urlopen(req, timeout=timeout).read()


def sk_prices():
    z = zipfile.ZipFile(io.BytesIO(get(SK_URL)))
    name = next(n for n in z.namelist() if n.endswith(".csv") and "sp1828ms" in n)
    rows = csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig")))
    p = {}
    for r in rows:
        v = r["hodnota"].strip()
        if v in (".", ""):
            continue
        code = r["e_coicop_code"].replace("CP_", "")
        m = f"{int(r['e_year'])}-{int(r['e_month'].rstrip('.')):02d}"
        p.setdefault(code, {})[m] = float(v.replace(",", "."))
    return p


def cz_prices():
    p = {}
    for url in CZ_URLS:
        for r in csv.DictReader(io.StringIO(get(url).decode("utf-8-sig"))):
            if r.get("Uz0", "CZ") != "CZ" or not r["Hodnota"]:
                continue
            p.setdefault(r["Druh zboží"], {})[r["CasM"]] = float(r["Hodnota"])
    return p


def ecb():
    rows = csv.DictReader(io.StringIO(get(ECB_URL).decode("utf-8")))
    return {r["TIME_PERIOD"]: float(r["OBS_VALUE"]) for r in rows}


def pct(a, b):
    return round((a / b - 1) * 100, 1) if a and b else None


def main():
    sk, cz, fx = sk_prices(), cz_prices(), ecb()
    months = sorted(m for m in {m for b in BASKET for m in sk.get(b[6], {})} if m >= "2023-01")
    series = []
    for m in months:
        rec = {"month": m, "sk": 0.0, "cz": 0.0, "items": {}}
        ok_sk = ok_cz = True
        for (bid, qty, unit, *_names, skc, skx, czn, czx) in BASKET:
            ps = sk.get(skc, {}).get(m)
            pc = cz.get(czn, {}).get(m)
            if ps is None:
                ok_sk = False
            if pc is None:
                ok_cz = False
            rec["items"][bid] = {"sk": round(ps * skx, 4) if ps is not None else None,
                                 "cz": round(pc * czx, 4) if pc is not None else None}
            rec["sk"] += (ps or 0) * skx * qty
            rec["cz"] += (pc or 0) * czx * qty
        rec["sk"] = round(rec["sk"], 2) if ok_sk else None
        rec["cz"] = round(rec["cz"], 2) if ok_cz else None
        rec["fx"] = fx.get(m)
        rec["cz_eur"] = round(rec["cz"] / rec["fx"], 2) if rec["cz"] and rec.get("fx") else None
        series.append(rec)
    series = [s for s in series if s["sk"] is not None]
    last = series[-1]
    by_m = {s["month"]: s for s in series}
    y, mo = map(int, last["month"].split("-"))
    prev_m = f"{y if mo > 1 else y - 1}-{(mo - 1 or 12):02d}"
    year_m = f"{y - 1}-{mo:02d}"
    items = []
    for (bid, qty, unit, nsk, ncs, nen, *_r) in BASKET:
        cur, yr = last["items"][bid], by_m.get(year_m, {}).get("items", {}).get(bid, {})
        items.append({"id": bid, "qty": qty, "unit": unit, "name": {"sk": nsk, "cs": ncs, "en": nen, "de": NAMES_DE.get(bid, nen)},
                      "sk": cur["sk"], "cz": cur["cz"], "sk_yoy": pct(cur["sk"], yr.get("sk")), "cz_yoy": pct(cur["cz"], yr.get("cz"))})
    data = {
        "generated": str(date.today()), "month": last["month"],
        "sk": last["sk"], "cz": last["cz"], "cz_eur": last["cz_eur"], "fx": last["fx"],
        "sk_mom": pct(last["sk"], by_m.get(prev_m, {}).get("sk")), "sk_yoy": pct(last["sk"], by_m.get(year_m, {}).get("sk")),
        "cz_mom": pct(last["cz"], by_m.get(prev_m, {}).get("cz")), "cz_yoy": pct(last["cz"], by_m.get(year_m, {}).get("cz")),
        "items": items,
        "series": [{k: s[k] for k in ("month", "sk", "cz", "cz_eur", "fx")} for s in series],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    CSV_OUT.parent.mkdir(parents=True, exist_ok=True)
    with CSV_OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["mesiac", "kosik_SK_EUR", "kosik_CZ_CZK", "kosik_CZ_EUR", "kurz_CZK_EUR"])
        for s in data["series"]:
            w.writerow([s["month"], s["sk"], s["cz"], s["cz_eur"], s["fx"]])
    print(f"Index košíka {data['month']}: SK {data['sk']} € ({data['sk_mom']} % m/m, {data['sk_yoy']} % r/r), "
          f"CZ {data['cz']} Kč = {data['cz_eur']} € ({data['cz_mom']} % m/m, {data['cz_yoy']} % r/r)")


if __name__ == "__main__":
    main()
