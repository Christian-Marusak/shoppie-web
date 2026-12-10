#!/usr/bin/env python3
"""Úvodný obrázok článku o Shoppie z grafík aplikácie (pokyn používateľa 10. 12. 2026:
na články o Shoppie negenerovať fotky, použiť grafiky z aplikácie).

Použitie:  python3 _blog/app_image.py _blog/posts/<subor>.json 02 01 08
Čísla sú grafiky assets/img/<jazyk>/a12_<číslo>_*.webp (01 zoznam, 02 obchod, 03 koliesko, 04 karta,
05 recept, 06 sken, 07 spotreba, 08 zamknutá obrazovka, 09 história, 10 pravidelné). Prvá je v strede.
Pre každý jazyk článku vytvorí assets/blog/<id>-<jazyk>.webp (+ -640.webp a .jpg) a zapíše langs.<jazyk>.image.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
W, H = 1600, 900
TOP, DEEP = (62, 150, 84), (24, 92, 46)  # --green, --green-strong


def background():
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(TOP, DEEP)))
    return bg


def card(path, height):
    im = Image.open(path).convert("RGB")
    w = round(im.width * height / im.height)
    im = im.resize((w, height), Image.LANCZOS)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, height - 1], radius=round(height * 0.035), fill=255)
    return im, mask


def compose(files):
    bg = background()
    n = len(files)
    sizes = [800] if n == 1 else ([780, 700] if n == 2 else [800, 690, 690])
    cards = [card(f, h) for f, h in zip(files, sizes)]
    gap = 60
    widths = [c[0].width for c in cards]
    # poradie zľava: druhá, prvá (stred), tretia
    order = [1, 0, 2][:n] if n > 1 else [0]
    if n == 2:
        order = [1, 0]
    total = sum(widths[i] for i in order) + gap * (n - 1)
    x = (W - total) // 2
    pos = {}
    for i in order:
        pos[i] = x
        x += widths[i] + gap
    # tiene
    shadow = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shadow)
    for i, (im, _) in enumerate(cards):
        y = (H - im.height) // 2 + 14
        sd.rounded_rectangle([pos[i], y, pos[i] + im.width, y + im.height], radius=30, fill=120)
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    bg.paste(Image.new("RGB", (W, H), (10, 40, 20)), (0, 0), shadow)
    for i in sorted(range(n), key=lambda i: i == 0):  # stredná navrch
        im, mask = cards[i]
        bg.paste(im, (pos[i], (H - im.height) // 2), mask)
    return bg


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    post_path = Path(sys.argv[1])
    post = json.loads(post_path.read_text(encoding="utf-8"))
    nums = sys.argv[2:5]
    out = ROOT / "assets" / "blog"
    for lang, L in post["langs"].items():
        files = []
        for n in nums:
            hit = sorted((ROOT / "assets" / "img" / lang).glob(f"a12_{n}_*.webp"))
            if not hit:
                sys.exit(f"Chýba grafika a12_{n} pre {lang}")
            files.append(hit[0])
        im = compose(files)
        base = f"{post['id']}-{lang}"
        im.save(out / f"{base}.webp", "WEBP", quality=84, method=6)
        im.resize((640, 360), Image.LANCZOS).save(out / f"{base}-640.webp", "WEBP", quality=82, method=6)
        im.save(out / f"{base}.jpg", "JPEG", quality=86, optimize=True, progressive=True)
        L["image"] = {"file": f"assets/blog/{base}.webp", "thumb": f"assets/blog/{base}-640.webp",
                      "share": f"assets/blog/{base}.jpg", "width": W, "height": H}
        print(f"OK assets/blog/{base}.webp")
    post.pop("image", None)
    post_path.write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
