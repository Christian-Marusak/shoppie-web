#!/usr/bin/env python3
"""Úvodný obrázok článku o Shoppie: ikony v zaoblených „app icon“ dlaždiciach na jemnom farebnom pozadí
(pokyn používateľa 10. 12. 2026: na články o Shoppie žiadne generované fotky ani koláže snímok,
ale pekné ikonky na peknom pozadí). Bez textu – obrázok je rovnaký pre všetky jazyky.

Použitie:
  python3 _blog/app_image.py _blog/posts/<subor>.json                      # predvoľba podľa id (PRESETS nižšie)
  python3 _blog/app_image.py _blog/posts/<subor>.json users cart bell zelena  # hlavná ikona, 2 bočné, farba

Ikony sú naše vlastné z assets/icons.svg (cart, wheel, sparkles, receipt, pantry, repeat, shield, users,
history, lists, lock, access, check, phone, note, chart, euro, bulb, book, store, card, recipe, bell, widget, tag)
+ EXTRA nižšie (bottle). Farby: pozri THEMES. Vykreslenie SVG cez macOS (Swift/AppKit, skompiluje sa raz).

Vytvorí assets/blog/<id>.webp (1600×900), -640.webp, -960.webp a .jpg a zapíše langs.<jazyk>.image
do všetkých jazykov článku (ostatné polia JSON nemení). image_alt treba napísať ručne (opis ikon).
"""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT_W, OUT_H = 1600, 900
S = 2                      # kreslí sa v 2× rozlíšení a zmenší (vyhladenie)
W, H = OUT_W * S, OUT_H * S

# vlastné ikony navyše (rovnaký štýl ako assets/icons.svg: 24 × 24, čiarové)
EXTRA = {
    "bottle": '<path d="M12 6V3.2h3.6"/><rect x="10" y="6" width="4" height="2.6" rx=".6"/>'
              '<path d="M8.3 8.6h7.4a1.6 1.6 0 0 1 1.6 1.6v9.2a2 2 0 0 1-2 2H8.7a2 2 0 0 1-2-2v-9.2a1.6 1.6 0 0 1 1.6-1.6z"/>'
              '<path d="M12 12.6c1.3 1.5 1.9 2.4 1.9 3.3a1.9 1.9 0 0 1-3.8 0c0-.9.6-1.8 1.9-3.3z"/>',
}

# farba: (svetlý roh dlaždice, tmavý roh dlaždice) – ako ikona aplikácie, svetlá vľavo hore
THEMES = {
    "zelena": ("#8BD49A", "#23803F"), "modra": ("#8CCBF5", "#2470B8"), "oranzova": ("#FFC07A", "#E2661A"),
    "cervena": ("#FF9A8A", "#CF3B35"), "smaragd": ("#7DDDB3", "#0E7A57"), "piesok": ("#EBC47A", "#A86E12"),
    "tyrkys": ("#7FD9D0", "#127A72"), "limetka": ("#A9D86A", "#4E8A1A"), "fialova": ("#C7B0F6", "#6B48C0"),
    "ruzova": ("#FFA9BC", "#C7426A"), "zlata": ("#FFCB45", "#D98706"), "indigo": ("#A3B2F7", "#3D4FB8"),
}

# predvoľby článkov o Shoppie: id → (hlavná ikona, bočná, bočná, farba)
PRESETS = {
    "spolocny-nakupny-zoznam": ("users", "cart", "bell", "zelena"),
    "nakupny-zoznam-v-pripomienkach": ("check", "users", "lists", "modra"),
    "nakupny-zoznam-podla-oddeleni": ("store", "cart", "check", "oranzova"),
    "nakupny-zoznam-z-receptu": ("recipe", "note", "cart", "cervena"),
    "nakupny-zoznam-bez-reklam": ("shield", "check", "lock", "smaragd"),
    "vyblednuty-blocek": ("receipt", "history", "euro", "piesok"),
    "sledovat-vydavky-na-potraviny": ("chart", "euro", "receipt", "tyrkys"),
    "prehlad-potravin-doma": ("pantry", "bell", "check", "limetka"),
    "nakupny-zoznam-drogeria": ("bottle", "repeat", "tag", "fialova"),
    "nakupny-zoznam-pre-seniorov": ("access", "users", "lock", "ruzova"),
    "shoppie-1-2-novinky": ("sparkles", "card", "recipe", "zlata"),
    "aplikacia-na-vernostne-karty": ("card", "store", "phone", "indigo"),
}

SWIFT = r'''
import AppKit
let a = CommandLine.arguments
let size = Int(a[3])!
guard let img = NSImage(contentsOf: URL(fileURLWithPath: a[1])) else { exit(1) }
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: size, pixelsHigh: size, bitsPerSample: 8,
  samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
img.draw(in: NSRect(x: 0, y: 0, width: size, height: size))
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
'''
TMP = Path(tempfile.gettempdir()) / "shoppie-app-image"


def renderer():
    TMP.mkdir(exist_ok=True)
    exe = TMP / ("svg2png-" + hashlib.sha1(SWIFT.encode()).hexdigest()[:10])
    if not exe.exists():
        src = TMP / "svg2png.swift"
        src.write_text(SWIFT)
        subprocess.run(["swiftc", "-O", str(src), "-o", str(exe)], check=True)
    return exe


def symbols():
    s = dict(re.findall(r'<symbol id="([^"]+)" viewBox="0 0 24 24">(.*?)</symbol>',
                        (ROOT / "assets" / "icons.svg").read_text(encoding="utf-8")))
    s.update(EXTRA)
    return s


SYMS = symbols()


def glyph(name, size, color):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none" '
           f'stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{SYMS[name]}</svg>')
    exe = renderer()
    f = TMP / f"g-{name}-{size}-{color.strip('#')}"
    f.with_suffix(".svg").write_text(svg)
    subprocess.run([str(exe), str(f.with_suffix(".svg")), str(f.with_suffix(".png")), str(size)], check=True)
    return Image.open(f.with_suffix(".png")).convert("RGBA")


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def diag(size, c1, c2):
    """Uhlopriečny prechod (svetlá vľavo hore → tmavá vpravo dole)."""
    small = Image.new("RGB", (64, 64))
    px = small.load()
    for y in range(64):
        for x in range(64):
            px[x, y] = mix(c1, c2, (x + y) / 126)
    return small.resize(size, Image.BILINEAR)


def squircle(size):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=round(size * 0.2237), fill=255)
    return m


def tile(size, c1, c2, icon, glyph_color, glyph_scale=0.54):
    t = diag((size, size), c1, c2).convert("RGBA")
    gs = round(size * glyph_scale)
    g = glyph(icon, gs, glyph_color)
    off = (size - gs) // 2
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
    sh.putalpha(g.getchannel("A").point(lambda a: round(a * 0.16)))
    t.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.012)), (off, off + round(size * 0.012)))
    t.alpha_composite(g, (off, off))
    t.putalpha(squircle(size))
    return t


def place(canvas, im, cx, cy, rot, blur, alpha, dy, color):
    """Vloží dlaždicu s mäkkým tieňom (tieň má odtieň farby témy, nie šedý)."""
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    blur, dy = blur * S, dy * S
    pad = blur * 3
    al = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    al.paste(im.getchannel("A").point(lambda v: round(v * alpha)), (pad, pad))
    sh = Image.new("RGBA", al.size, color + (255,))
    sh.putalpha(al.filter(ImageFilter.GaussianBlur(blur)))
    canvas.alpha_composite(sh, (round(cx - im.width / 2 - pad), round(cy - im.height / 2 - pad + dy)))
    canvas.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


def blob(canvas, cx, cy, r, color, alpha):
    q = 8
    m = Image.new("L", (canvas.width // q, canvas.height // q), 0)
    ImageDraw.Draw(m).ellipse([(cx - r) / q, (cy - r) / q, (cx + r) / q, (cy + r) / q], fill=round(255 * alpha))
    m = m.filter(ImageFilter.GaussianBlur(r / q * 0.5)).resize(canvas.size, Image.BILINEAR)
    canvas.paste(Image.new("RGBA", canvas.size, color + (255,)), (0, 0), m)


def logo(size):
    im = Image.open(ROOT / "assets" / "icon-512.png").convert("RGBA").resize((size, size), Image.LANCZOS)
    im.putalpha(squircle(size))
    return im


def compose(main, side1, side2, theme):
    c1, c2 = (rgb(x) for x in THEMES[theme])
    white = (255, 255, 255)
    deep = tuple(round(v * 0.35) for v in c2)   # odtieň tieňov
    bg = diag((W, H), mix(c1, white, 0.86), mix(c1, white, 0.72)).convert("RGBA")
    blob(bg, int(W * .16), int(H * .18), int(H * .6), mix(c1, white, .5), .5)
    blob(bg, int(W * .88), int(H * .9), int(H * .62), (255, 228, 196), .5)       # teplý akcent
    blob(bg, int(W * .5), int(H * .52), int(H * .5), white, .65)                  # svetlo za dlaždicou
    for icon, dx, rot in ((side1, -360, 9), (side2, 360, -9)):
        t = tile(250 * S, white, mix(c1, white, .8), icon, "#%02x%02x%02x" % c2, 0.52)
        place(bg, t, W / 2 + dx * S, H * .535, rot, 26, .22, 16, deep)
    place(bg, tile(430 * S, c1, c2, main, "#ffffff"), W / 2, H / 2, 0, 44, .42, 30, deep)
    place(bg, logo(64 * S), W - 72 * S, H - 72 * S, 0, 8, .25, 3, deep)
    return bg.convert("RGB").resize((OUT_W, OUT_H), Image.LANCZOS)


def save(im, post_id):
    out = ROOT / "assets" / "blog"
    im.save(out / f"{post_id}.webp", "WEBP", quality=86, method=6)
    for w in (640, 960):
        im.resize((w, round(w * OUT_H / OUT_W)), Image.LANCZOS).save(out / f"{post_id}-{w}.webp", "WEBP", quality=82, method=6)
    im.save(out / f"{post_id}.jpg", "JPEG", quality=88, optimize=True, progressive=True)
    return {"file": f"assets/blog/{post_id}.webp", "thumb": f"assets/blog/{post_id}-640.webp",
            "share": f"assets/blog/{post_id}.jpg", "width": OUT_W, "height": OUT_H}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    post_path = Path(sys.argv[1])
    post = json.loads(post_path.read_text(encoding="utf-8"))
    args = sys.argv[2:]
    if len(args) == 4:
        spec = tuple(args)
    elif not args and post["id"] in PRESETS:
        spec = PRESETS[post["id"]]
    else:
        sys.exit("Zadajte 3 ikony a farbu (alebo doplňte PRESETS).\n" + __doc__)
    for name in spec[:3]:
        if name not in SYMS:
            sys.exit(f"Neznáma ikona {name}: {', '.join(sorted(SYMS))}")
    if spec[3] not in THEMES:
        sys.exit(f"Neznáma farba {spec[3]}: {', '.join(THEMES)}")
    img = save(compose(*spec), post["id"])
    # zapisuje len pole image (súbor sa číta tesne pred zápisom, aby sa nestratili iné zmeny)
    post = json.loads(post_path.read_text(encoding="utf-8"))
    for L in post["langs"].values():
        L["image"] = dict(img)
    post.pop("image", None)
    post_path.write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK {img['file']}")


if __name__ == "__main__":
    main()
