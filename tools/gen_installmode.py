#!/usr/bin/env python3
"""Картинки для страницы «Способ установки» Calamares (packagechooser@installmode).
→ pkg-calamares/data/config/images/install-{online,offline}.png  (нужен python-pillow)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from palette import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "pkg-calamares", "data", "config", "images")
W, H, SS = 640, 360, 3

def font(sz, bold=False):
    for f in (["/usr/share/fonts/TTF/JetBrainsMono-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"] if bold else
              ["/usr/share/fonts/TTF/JetBrainsMono-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]):
        try: return ImageFont.truetype(f, int(sz * SS))
        except Exception: pass
    return ImageFont.load_default()

def base(title, sub, code):
    im = Image.new("RGB", (W * SS, H * SS), rgb(INK)); d = ImageDraw.Draw(im)
    s = SS
    for x in range(0, W, 32): d.line([(x * s, 0), (x * s, H * s)], fill=rgb("#18191B"), width=s)
    for y in range(0, H, 32): d.line([(0, y * s), (W * s, y * s)], fill=rgb("#18191B"), width=s)
    d.rectangle([0, 0, 6 * s, H * s], fill=rgb(YELLOW))
    d.text((28 * s, 22 * s), title, font=font(22, True), fill=rgb(PAPER))
    d.text((28 * s, 52 * s), sub, font=font(11), fill=rgb(MID))
    d.text((W * s - 28 * s - d.textlength(code, font=font(10)), 26 * s), code, font=font(10), fill=rgb(MID))
    bh = 12
    for x in range(-bh, W, 24):
        d.polygon([(x * s, H * s), ((x + 12) * s, H * s), ((x + 12 + bh) * s, (H - bh) * s), ((x + bh) * s, (H - bh) * s)], fill=rgb(YELLOW))
    return im, d

def online():
    im, d = base("ONLINE", "свежие пакеты из репозиториев Arch", "SYNC // MIRROR")
    s = SS; cx, cy = 320, 196
    # «узел-зеркало» сверху, поток пакетов вниз к диску
    d.rectangle([(cx - 90) * s, (cy - 92) * s, (cx + 90) * s, (cy - 56) * s], outline=rgb(PAPER), width=2 * s)
    for i in range(3): d.rectangle([(cx - 78 + i * 14) * s, (cy - 80) * s, (cx - 70 + i * 14) * s, (cy - 68) * s], fill=rgb(YELLOW))
    d.text(((cx - 20) * s, (cy - 82) * s), "MIRROR", font=font(10, True), fill=rgb(PAPER))
    for i, y in enumerate(range(cy - 46, cy + 14, 14)):
        w = 10 if i % 2 == 0 else 6
        d.rectangle([(cx - w) * s, y * s, (cx + w) * s, (y + 8) * s], fill=rgb(YELLOW if i % 2 == 0 else MID))
    d.polygon([((cx - 22) * s, (cy + 18) * s), ((cx + 22) * s, (cy + 18) * s), (cx * s, (cy + 40) * s)], fill=rgb(YELLOW))
    d.rectangle([(cx - 120) * s, (cy + 48) * s, (cx + 120) * s, (cy + 96) * s], outline=rgb(PAPER), width=2 * s)
    d.rectangle([(cx - 120) * s, (cy + 48) * s, (cx + 60) * s, (cy + 96) * s], fill=rgb("#26272A"))
    d.text(((cx - 108) * s, (cy + 64) * s), "TARGET  ▮▮▮▮▮▮▮▮▯▯  2.4 GB", font=font(11), fill=rgb(PAPER))
    return im

def offline():
    im, d = base("OFFLINE", "система с установочного носителя", "LOCAL // IMAGE")
    s = SS; cx, cy = 320, 196
    # носитель → диск
    x0, y0 = cx - 210, cy - 50
    d.polygon([(x0 * s, y0 * s), ((x0 + 120) * s, y0 * s), ((x0 + 120) * s, (y0 + 80) * s), ((x0 + 10) * s, (y0 + 80) * s), (x0 * s, (y0 + 70) * s)],
              outline=rgb(PAPER), width=2 * s)
    d.rectangle([(x0 + 120) * s, (y0 + 24) * s, (x0 + 140) * s, (y0 + 56) * s], outline=rgb(PAPER), width=2 * s)
    d.rectangle([(x0 + 16) * s, (y0 + 16) * s, (x0 + 30) * s, (y0 + 30) * s], fill=rgb(YELLOW))
    d.text(((x0 + 16) * s, (y0 + 46) * s), "TALOS.ISO", font=font(10, True), fill=rgb(PAPER))
    for i in range(5):
        x = cx - 50 + i * 20
        d.polygon([(x * s, (cy - 22) * s), ((x + 10) * s, (cy - 10) * s), (x * s, (cy + 2) * s), ((x - 4) * s, (cy + 2) * s), ((x + 6) * s, (cy - 10) * s), ((x - 4) * s, (cy - 22) * s)],
                  fill=rgb(YELLOW if i % 2 == 0 else MID))
    x1 = cx + 80
    d.rectangle([x1 * s, (cy - 50) * s, (x1 + 130) * s, (cy + 30) * s], outline=rgb(PAPER), width=2 * s)
    for i in range(4): d.line([((x1 + 14) * s, (cy - 34 + i * 16) * s), ((x1 + 116) * s, (cy - 34 + i * 16) * s)], fill=rgb("#3A3B3F"), width=2 * s)
    d.rectangle([(x1 + 100) * s, (cy + 14) * s, (x1 + 116) * s, (cy + 22) * s], fill=rgb(YELLOW))
    d.text(((cx - 120) * s, (cy + 64) * s), "БЕЗ СЕТИ · БЫСТРО", font=font(13, True), fill=rgb(PAPER))
    return im

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("install-online", online), ("install-offline", offline)):
        fn().resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name + ".png"), optimize=True)
    print("install-mode images OK")
