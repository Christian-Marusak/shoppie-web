"""Stránka „Podporte Shoppie“ (11. 12. 2026): dobrovoľná podpora bankovým prevodom cez QR kód, bez poplatkov.

Spustenie:  python3 _blog/donate.py   (potrebuje knižnicu segno: pip install segno)
Vytvorí {sk,cs,en,de}/podporte.html a QR kódy v assets/qr/podpora-<jazyk>-<suma>.svg.
Hlavičku a pätu potom zjednotí _blog/build.py (podporte.html je v STATIC_PAGES).

QR podľa krajiny: SK = Pay by square (slovenské banky), CS = QR Platba (SPD, české banky),
EN a DE = európsky EPC QR / GiroCode. Pravidlá Apple: na túto stránku nevedie odkaz z aplikácie
ani z popisu v App Store a podpora nič neodomyká.
"""
import binascii
import lzma
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build as b  # noqa: E402

try:
    import segno
except ImportError:
    sys.exit("Chýba knižnica segno: pip install segno")

ROOT = HERE.parent
IBAN = "SK5611000000002935015311"
NAME = "Christián Marušák"
MSG = "Podpora Shoppie"
AMOUNTS = ["3", "5", "10", ""]  # "" = vlastná suma


def iban_spaced(i):
    return " ".join(i[k:k + 4] for k in range(0, len(i), 4))


def pay_by_square(amount):
    d = "\t".join(["", "1", "1", amount, "EUR", "", "", "", "", "", MSG, "1", IBAN, "", "0", "0", NAME, "", ""]).encode()
    t = binascii.crc32(d).to_bytes(4, "little") + d
    c = lzma.compress(t, format=lzma.FORMAT_RAW,
                      filters=[{"id": lzma.FILTER_LZMA1, "lc": 3, "lp": 0, "pb": 2, "dict_size": 128 * 1024}])
    bits = "".join(f"{x:08b}" for x in b"\x00\x00" + len(t).to_bytes(2, "little") + c)
    bits += "0" * (-len(bits) % 5)
    return "".join("0123456789ABCDEFGHIJKLMNOPQRSTUV"[int(bits[i:i + 5], 2)] for i in range(0, len(bits), 5))


def spd(amount):
    parts = ["SPD*1.0", f"ACC:{IBAN}"]
    if amount:
        parts.append(f"AM:{float(amount):.2f}")
    parts += ["CC:EUR", "MSG:PODPORA SHOPPIE", "RN:CHRISTIAN MARUSAK"]
    return "*".join(parts)


def epc(amount):
    amt = f"EUR{float(amount):.2f}" if amount else ""
    return "\n".join(["BCD", "002", "1", "SCT", "", NAME, IBAN, amt, "", "", MSG])


QR = {"sk": pay_by_square, "cs": spd, "en": epc, "de": epc}

TX = {
    "sk": dict(
        title="Podporte Shoppie – Shoppie",
        desc="Shoppie je zadarmo a bez reklám. Ak vám pomáha, môžete nás podporiť bankovým prevodom cez QR kód. Celá suma ide na vývoj.",
        h1="Podporte Shoppie",
        lead="Shoppie robí jeden vývojár zo Slovenska vo voľnom čase, bez investorov a bez reklám. Aplikácia je a zostane zadarmo. "
             "Ak vám šetrí čas alebo peniaze, môžete nám kúpiť kávu. Platí sa obyčajným bankovým prevodom, takže si z vašej podpory nikto nič nestrhne.",
        how="Koľko káv?", amount="Suma",
        btn=["1 káva", "2 kávy", "3 kávy", "suma"], custom="Vlastná",
        scan="Naskenujte v aplikácii svojej banky",
        fill="Suma {a} € a správa „Podpora Shoppie“ sa vyplnia samy.",
        fill_c="Sumu zadáte sami, správa „Podpora Shoppie“ sa vyplní sama.",
        alt="QR kód na platbu {a} € pre Shoppie", alt_c="QR kód na platbu pre Shoppie, sumu zadáte sami",
        qr_note="",
        mob="Platíte z mobilu?",
        mob_p="QR kód na tom istom telefóne nenaskenujete. Skopírujte si údaje do aplikácie banky:",
        who="Príjemca", ref="Správa",
        c_iban="Kopírovať IBAN", c_ref="Kopírovať správu", copied="Skopírované ✓",
        tip="Väčšina bankových aplikácií vie QR kód načítať aj z obrázka. Stačí ho podržaním uložiť do Fotiek.",
        why="Na čo pôjde vaša podpora",
        why_li=["ročný poplatok 99 $ pre Apple, bez ktorého by Shoppie nemohla byť v App Store,",
                "web shoppieapp.eu a domény,", "čas na nové funkcie a rýchle opravy chýb."],
        why_p="Podpora je dobrovoľná a nič neodomyká. Všetky funkcie Shoppie majú všetci. Je to dar Christiánovi Marušákovi ako fyzickej osobe, nie platba za tovar ani službu – preto nevystavujeme faktúru ani potvrdenie na dane. Z prevodu uvidíme len to, čo pošle banka (meno, číslo účtu, správu), a použijeme to len na prehľad darov. Ak ste poslali peniaze omylom, napíšte nám do 30 dní a vrátime ich. Ďakujeme! 💚",
        more="Kto Shoppie robí a prečo", skip="Preskočiť na obsah"),
    "cs": dict(
        title="Podpořte Shoppie – Shoppie",
        desc="Shoppie je zdarma a bez reklam. Pokud vám pomáhá, můžete nás podpořit bankovním převodem přes QR kód. Celá částka jde na vývoj.",
        h1="Podpořte Shoppie",
        lead="Shoppie dělá jeden vývojář ze Slovenska ve volném čase, bez investorů a bez reklam. Aplikace je a zůstane zdarma. "
             "Pokud vám šetří čas nebo peníze, můžete nám koupit kávu. Platí se běžným bankovním převodem, takže si z vaší podpory nikdo nic nestrhne.",
        how="Kolik káv?", amount="Částka",
        btn=["1 káva", "2 kávy", "3 kávy", "částka"], custom="Vlastní",
        scan="Naskenujte v aplikaci své banky",
        fill="Částka {a} € a zpráva „Podpora Shoppie“ se vyplní samy.",
        fill_c="Částku zadáte sami, zpráva „Podpora Shoppie“ se vyplní sama.",
        alt="QR kód na platbu {a} € pro Shoppie", alt_c="QR kód na platbu pro Shoppie, částku zadáte sami",
        qr_note="Platba je v eurech na slovenský účet. Některé české banky si za převod v eurech účtují poplatek – podívejte se do ceníku své banky.",
        mob="Platíte z mobilu?",
        mob_p="QR kód na stejném telefonu nenaskenujete. Zkopírujte si údaje do aplikace banky:",
        who="Příjemce", ref="Zpráva",
        c_iban="Kopírovat IBAN", c_ref="Kopírovat zprávu", copied="Zkopírováno ✓",
        tip="Většina bankovních aplikací umí QR kód načíst i z obrázku. Stačí ho podržením uložit do Fotek.",
        why="Na co půjde vaše podpora",
        why_li=["roční poplatek 99 $ pro Apple, bez kterého by Shoppie nemohla být v App Storu,",
                "web shoppieapp.eu a domény,", "čas na nové funkce a rychlé opravy chyb."],
        why_p="Podpora je dobrovolná a nic neodemyká. Všechny funkce Shoppie mají všichni. Je to dar Christiánu Marušákovi jako fyzické osobě, ne platba za zboží ani službu – proto nevystavujeme fakturu ani potvrzení pro daně. Z převodu uvidíme jen to, co pošle banka (jméno, číslo účtu, zprávu), a použijeme to jen pro přehled darů. Pokud jste poslali peníze omylem, napište nám do 30 dnů a vrátíme je. Děkujeme! 💚",
        more="Kdo Shoppie dělá a proč", skip="Přeskočit na obsah"),
    "en": dict(
        title="Support Shoppie – Shoppie",
        desc="Shoppie is free and has no ads. If it helps you, you can support us with a bank transfer by QR code. The full amount goes into development.",
        h1="Support Shoppie",
        lead="Shoppie is made by one developer from Slovakia in spare time, with no investors and no ads. The app is free and will stay free. "
             "If it saves you time or money, you can buy us a coffee. You pay by an ordinary bank transfer, so nobody takes a cut of your support.",
        how="How many coffees?", amount="Amount",
        btn=["1 coffee", "2 coffees", "3 coffees", "amount"], custom="Custom",
        scan="Scan it in your banking app",
        fill="The amount €{a} and the reference “Podpora Shoppie” are filled in for you.",
        fill_c="You enter the amount yourself; the reference “Podpora Shoppie” is filled in.",
        alt="QR code to pay €{a} to Shoppie", alt_c="QR code to pay Shoppie, you enter the amount",
        qr_note="Works with banking apps in the euro area that read the European payment QR code (EPC or GiroCode). Card payments are not possible.",
        mob="Paying from your phone?",
        mob_p="You can’t scan a QR code on the same phone. Copy the details into your banking app:",
        who="Recipient", ref="Reference",
        c_iban="Copy IBAN", c_ref="Copy reference", copied="Copied ✓",
        tip="Many banking apps can also read a QR code from a picture. Press and hold it to save it to Photos.",
        why="What your support pays for",
        why_li=["Apple’s $99 yearly fee, without which Shoppie couldn’t be on the App Store,",
                "the shoppieapp.eu website and domains,", "time for new features and quick bug fixes."],
        why_p="Support is voluntary and unlocks nothing. Everyone gets every Shoppie feature. It is a gift to Christián Marušák as a private person, not a payment for goods or services – so we can’t issue an invoice or a tax receipt. From the transfer we only see what your bank sends (name, account number, message) and use it only to keep track of gifts. If you sent money by mistake, email us within 30 days and we’ll return it. Thank you! 💚",
        more="Who makes Shoppie and why", skip="Skip to content"),
    "de": dict(
        title="Shoppie unterstützen – Shoppie",
        desc="Shoppie ist kostenlos und ohne Werbung. Wenn die App Ihnen hilft, können Sie uns per Überweisung mit QR-Code unterstützen. Der ganze Betrag geht in die Entwicklung.",
        h1="Shoppie unterstützen",
        lead="Shoppie entwickelt eine einzelne Person aus der Slowakei in der Freizeit – ohne Investoren und ohne Werbung. Die App ist und bleibt kostenlos. "
             "Wenn sie Ihnen Zeit oder Geld spart, können Sie uns einen Kaffee spendieren. Sie zahlen per normaler Überweisung, so behält niemand etwas von Ihrer Unterstützung ein.",
        how="Wie viele Kaffees?", amount="Betrag",
        btn=["1 Kaffee", "2 Kaffees", "3 Kaffees", "Betrag"], custom="Eigener",
        scan="In Ihrer Banking-App scannen",
        fill="Betrag {a} € und Verwendungszweck „Podpora Shoppie“ werden automatisch ausgefüllt.",
        fill_c="Den Betrag geben Sie selbst ein, der Verwendungszweck „Podpora Shoppie“ wird ausgefüllt.",
        alt="QR-Code für eine Zahlung von {a} € an Shoppie", alt_c="QR-Code für eine Zahlung an Shoppie, Betrag selbst eingeben",
        qr_note="Funktioniert mit Banking-Apps, die den GiroCode (EPC-QR-Code) lesen. Kartenzahlung ist nicht möglich.",
        mob="Sie zahlen am Handy?",
        mob_p="Den QR-Code können Sie mit demselben Handy nicht scannen. Kopieren Sie die Daten in Ihre Banking-App:",
        who="Empfänger", ref="Verwendungszweck",
        c_iban="IBAN kopieren", c_ref="Verwendungszweck kopieren", copied="Kopiert ✓",
        tip="Viele Banking-Apps lesen QR-Codes auch aus einem Bild. Halten Sie den Code gedrückt und sichern Sie ihn in Fotos.",
        why="Wofür Ihre Unterstützung verwendet wird",
        why_li=["die Apple-Gebühr von 99 $ pro Jahr, ohne die Shoppie nicht im App Store sein könnte,",
                "die Website shoppieapp.eu und die Domains,", "Zeit für neue Funktionen und schnelle Fehlerbehebungen."],
        why_p="Die Unterstützung ist freiwillig und schaltet nichts frei. Alle bekommen alle Funktionen von Shoppie. Es ist ein Geschenk an Christián Marušák als Privatperson, keine Zahlung für Waren oder Leistungen – daher stellen wir keine Rechnung und keine Spendenquittung aus. Von der Überweisung sehen wir nur, was Ihre Bank übermittelt (Name, Kontonummer, Verwendungszweck), und nutzen es nur für die Übersicht der Geschenke. Wenn Sie versehentlich Geld überwiesen haben, schreiben Sie uns innerhalb von 30 Tagen, und wir zahlen es zurück. Vielen Dank! 💚",
        more="Wer Shoppie macht und warum", skip="Zum Inhalt springen"),
}


def qr_file(lang, a):
    return f"podpora-{lang}-{a or 'vlastna'}.svg"


def build_page(lang):
    t = TX[lang]
    e = b.e
    alts = {l: f"{b.SITE}/{l}/podporte.html" for l in b.LANGS}
    out = b.head(lang, t["title"], t["desc"], alts[lang], alts, "website", up="")
    out += b.header(lang, "", {l: f"../{l}/podporte.html" for l in b.LANGS}, "")
    cups = ["☕", "☕☕", "☕☕☕", "✏️"]
    btns = "".join(
        f'<button type="button" data-a="{a}" aria-pressed="{"true" if a == "5" else "false"}">'
        f'<b aria-hidden="true">{cups[i]}</b>{(a + " €") if a else e(t["custom"])}<br><small>{e(t["btn"][i])}</small></button>'
        for i, a in enumerate(AMOUNTS))
    data = {a or "c": dict(src=f"../assets/qr/{qr_file(lang, a)}",
                           alt=t["alt"].format(a=a) if a else t["alt_c"],
                           fill=t["fill"].format(a=a) if a else t["fill_c"]) for a in AMOUNTS}
    import json
    note = f'\n          <p class="sup-note">{e(t["qr_note"])}</p>' if t["qr_note"] else ""
    lis = "".join(f"<li>{e(x)}</li>" for x in t["why_li"])
    out += f"""<main id="main" class="page sup-page">
  <div class="wrap">
    <div class="sup-hero">
      <div class="sup-cup" aria-hidden="true">☕</div>
      <h1>{e(t["h1"])}</h1>
      <p class="lead">{e(t["lead"])}</p>
    </div>
    <div class="sup-grid">
      <section class="card sup-pay" aria-labelledby="pay-h">
        <h2 id="pay-h">{e(t["how"])}</h2>
        <div class="sup-amounts" role="group" aria-label="{e(t["amount"])}">{btns}</div>
        <div class="sup-qr">
          <img id="sup-qr" src="{data["5"]["src"]}" alt="{e(data["5"]["alt"])}" width="220" height="220">
          <p><strong>{e(t["scan"])}</strong><br><span id="sup-fill">{e(data["5"]["fill"])}</span></p>{note}
        </div>
      </section>
      <section class="card sup-bank" aria-labelledby="bank-h">
        <h2 id="bank-h">{e(t["mob"])}</h2>
        <p>{e(t["mob_p"])}</p>
        <dl>
          <dt>{e(t["who"])}</dt><dd>{e(NAME)}</dd>
          <dt>IBAN</dt><dd>{iban_spaced(IBAN)}</dd>
          <dt>{e(t["ref"])}</dt><dd>{e(MSG)}</dd>
        </dl>
        <p class="sup-copy"><button type="button" data-copy="{IBAN}" data-what="iban">{e(t["c_iban"])}</button><button type="button" data-copy="{e(MSG)}" data-what="ref">{e(t["c_ref"])}</button></p>
        <p class="sup-note">{e(t["tip"])}</p>
      </section>
    </div>
    <section class="card sup-why" aria-labelledby="why-h">
      <h2 id="why-h">{e(t["why"])}</h2>
      <ul>{lis}</ul>
      <p>{e(t["why_p"])}</p>
      <p><a href="about.html">{e(t["more"])} →</a></p>
    </section>
  </div>
</main>
<script>
(function () {{
  var D = {json.dumps(data, ensure_ascii=False)}, done = {json.dumps(t["copied"], ensure_ascii=False)};
  var img = document.getElementById('sup-qr'), fill = document.getElementById('sup-fill');
  var bs = document.querySelectorAll('.sup-amounts button');
  for (var i = 0; i < bs.length; i++) bs[i].addEventListener('click', function () {{
    for (var j = 0; j < bs.length; j++) bs[j].setAttribute('aria-pressed', bs[j] === this ? 'true' : 'false');
    var d = D[this.getAttribute('data-a') || 'c']; img.src = d.src; img.alt = d.alt; fill.textContent = d.fill;
    if (window.shoppieTrack) shoppieTrack('donate', {{action: 'amount', amount: this.getAttribute('data-a') || 'custom'}});
  }});
  var cs = document.querySelectorAll('.sup-copy button');
  for (var k = 0; k < cs.length; k++) cs[k].addEventListener('click', function () {{
    var btn = this, label = btn.textContent;
    if (navigator.clipboard) navigator.clipboard.writeText(btn.getAttribute('data-copy'));
    btn.textContent = done; setTimeout(function () {{ btn.textContent = label; }}, 1600);
    if (window.shoppieTrack) shoppieTrack('donate', {{action: 'copy_' + btn.getAttribute('data-what')}});
  }});
}})();
</script>
"""
    out += b.footer(lang, "") + "\n</body>\n</html>\n"
    return out


def main():
    qdir = ROOT / "assets" / "qr"
    for lang in b.LANGS:
        for a in AMOUNTS:
            segno.make(QR[lang](a), error="m").save(str(qdir / qr_file(lang, a)), scale=6, border=2, dark="#111111")
        (ROOT / lang / "podporte.html").write_text(build_page(lang), encoding="utf-8")
    print("Hotovo: podporte.html v", ", ".join(b.LANGS))


if __name__ == "__main__":
    main()
