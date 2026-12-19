#!/usr/bin/env python3
"""Генерирует welcome.png и logo.png для брендинга Calamares (страницу «Приложения» делает gen_apps.py)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from palette import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BR = os.path.join(ROOT, "pkg-calamares", "data", "branding", "talos")
# логотип и приветственная картинка
src = os.path.join(ROOT, "pkg", "data", "pixmaps", "talos-os.png")
# боковая панель и заголовок окна Calamares тёмные -> светлый (PAPER) вариант логотипа
src_dark = os.path.join(ROOT, "pkg", "data", "pixmaps", "talos-os-dark.png")
Image.open(src_dark).resize((128, 128), Image.LANCZOS).save(os.path.join(BR, "logo.png"))
W, H = 960, 200
im = Image.new("RGB", (W, H), rgb(PAPER)); d = ImageDraw.Draw(im)
for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=rgb("#E1E1DB"))
for yy in range(0, H, 40): d.line([(0, yy), (W, yy)], fill=rgb("#E1E1DB"))
d.rectangle([0, 0, 8, H], fill=rgb(YELLOW))
logo = Image.open(src).convert("RGBA").resize((120, 120), Image.LANCZOS); im.paste(logo, (40, 36), logo)
try:
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 44)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 15)
except Exception: fb = fs = ImageFont.load_default()
d.text((190, 56), "TALOS OS", font=fb, fill=rgb(INK))
d.text((192, 116), "ENDFIELD INDUSTRIES  //  AIC INSTALLER", font=fs, fill=rgb(MID))
bh = 14
for x in range(-bh, W, 28):
    d.polygon([(x, H), (x+14, H), (x+14+bh, H-bh), (x+bh, H-bh)], fill=rgb(YELLOW))
im.save(os.path.join(BR, "welcome.png"))
print("calamares assets OK")
