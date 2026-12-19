#!/usr/bin/env python3
"""Генерирует все графические ресурсы и цветовые схемы Talos OS."""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from palette import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "pkg", "data")
def out(*p):
    path = os.path.join(SRC, *p); os.makedirs(os.path.dirname(path), exist_ok=True); return path

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
def font(sz, bold=False):
    try: return ImageFont.truetype(MONOB if bold else MONO, sz)
    except Exception: return ImageFont.load_default()

# ---------------------------------------------------------------- цветовые схемы KDE
def scheme(name, dark):
    if dark:
        win_bg, win_fg, view_bg, alt_bg, btn_bg = INK2, "#E8E8E3", INK, INK3, INK3
        fg_inact, line = "#8D8D88", "#3A3B3F"
    else:
        win_bg, win_fg, view_bg, alt_bg, btn_bg = PAPER, INK, "#F6F6F2", PAPER2, PAPER2
        fg_inact, line = "#5E5E5A", PAPER3
    def block(title, bg, alt, fg, sel_like=False):
        deco_focus = YELLOW_DK if not dark else YELLOW
        return f"""[Colors:{title}]
BackgroundAlternate={kde(alt)}
BackgroundNormal={kde(bg)}
DecorationFocus={kde(deco_focus)}
DecorationHover={kde(YELLOW)}
ForegroundActive={kde(YELLOW_DK if not dark else YELLOW)}
ForegroundInactive={kde(fg_inact)}
ForegroundLink={kde(BLUE)}
ForegroundNegative={kde(RED)}
ForegroundNeutral={kde("#E08A00")}
ForegroundNormal={kde(fg)}
ForegroundPositive={kde(GREEN)}
ForegroundVisited={kde("#8B6FC4")}
"""
    sel = f"""[Colors:Selection]
BackgroundAlternate={kde("#F2D800")}
BackgroundNormal={kde(YELLOW)}
DecorationFocus={kde(INK)}
DecorationHover={kde(INK)}
ForegroundActive={kde(INK)}
ForegroundInactive={kde("#3A3A2A")}
ForegroundLink={kde(INK)}
ForegroundNegative={kde("#8A1C20")}
ForegroundNeutral={kde("#5A3A00")}
ForegroundNormal={kde(INK)}
ForegroundPositive={kde("#0B5A36")}
ForegroundVisited={kde(INK)}
"""
    tooltip_bg = INK if not dark else PAPER
    tooltip_fg = PAPER if not dark else INK
    s = block("Button", btn_bg, alt_bg, win_fg) + "\n" + block("Complementary", INK2, INK3, "#E8E8E3") + "\n" \
        + block("Header", INK if not dark else "#0A0A0B", INK2, "#E8E8E3") + "\n" + sel + "\n" \
        + block("Tooltip", tooltip_bg, tooltip_bg, tooltip_fg) + "\n" \
        + block("View", view_bg, alt_bg, win_fg) + "\n" + block("Window", win_bg, alt_bg, win_fg)
    s += f"""
[ColorEffects:Disabled]
Color={kde(MID)}
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color={kde(MID)}
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0

[General]
ColorScheme={name}
Name={'Endfield Dark (Night Shift)' if dark else 'Endfield Light (Day Shift)'}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={kde(INK)}
activeBlend={kde(INK)}
activeForeground={kde(PAPER)}
inactiveBackground={kde(PAPER2 if not dark else INK2)}
inactiveBlend={kde(PAPER2 if not dark else INK2)}
inactiveForeground={kde(MID)}
"""
    return s

for nm, dk in (("EndfieldLight", False), ("EndfieldDark", True)):
    with open(out("color-schemes", nm + ".colors"), "w") as f: f.write(scheme(nm, dk))

# Plasma-темы talos-endfield / talos-endfield-dark генерирует tools/gen_plasmatheme.py

# ---------------------------------------------------------------- эмблема (оригинальная, не логотип игры)
def draw_logo(d, cx, cy, r, fg, accent):
    pts = [(cx - r, cy - r*0.55), (cx - r*0.55, cy - r), (cx + r, cy - r), (cx + r, cy + r*0.55),
           (cx + r*0.55, cy + r), (cx - r, cy + r)]
    d.polygon(pts, outline=fg, width=max(2, int(r*0.07)))
    w = r*0.28
    d.rectangle([cx - r*0.6, cy - r*0.6, cx + r*0.6, cy - r*0.6 + w], fill=fg)        # перекладина T
    d.rectangle([cx - w/2, cy - r*0.6, cx + w/2, cy + r*0.6], fill=fg)                   # ножка T
    d.rectangle([cx + r*0.1, cy + r*0.3, cx + r*0.6, cy + r*0.6], fill=accent)           # жёлтая метка

def logo_png(path, size, fg, accent, bg=None):
    im = Image.new("RGBA", (size, size), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    draw_logo(d, size/2, size/2, size*0.42, fg, accent); im.save(path)
logo_png(out("pixmaps/talos-os.png"), 256, rgb(INK), rgb(YELLOW))
logo_png(out("pixmaps/talos-os-dark.png"), 256, rgb(PAPER), rgb(YELLOW))

# ---------------------------------------------------------------- обои
def contour_rings(d, cx, cy, n, r0, step, color, rnd, width):
    for i in range(n):
        r = r0 + i*step; k = 28 + i
        pts = []
        for j in range(k):
            a = 2*math.pi*j/k
            wob = 1 + 0.18*math.sin(3*a + i*0.3) + 0.10*math.sin(5*a - i*0.5) + rnd.uniform(-0.02, 0.02)
            pts.append((cx + r*wob*math.cos(a)*1.35, cy + r*wob*math.sin(a)))
        d.line(pts + [pts[0]], fill=color, width=width, joint="curve")

def wallpaper(dark, W=7680, H=4320):
    s = W/1920
    bg, grid, grid2, cont, text_big, fg = ((INK, "#1A1B1D", "#26272A", "#2B2C30", "#17181A", PAPER) if dark
                                          else (PAPER, "#E1E1DB", "#D3D3CC", "#D0D0C8", "#E3E3DD", INK))
    im = Image.new("RGB", (W, H), rgb(bg)); d = ImageDraw.Draw(im)
    step = int(40*s)
    for x in range(0, W, step): d.line([(x, 0), (x, H)], fill=rgb(grid2 if (x//step) % 5 == 0 else grid), width=max(1, int(s)))
    for y in range(0, H, step): d.line([(0, y), (W, y)], fill=rgb(grid2 if (y//step) % 5 == 0 else grid), width=max(1, int(s)))
    for x in range(0, W, step*5):                      # крестики на пересечениях
        for y in range(0, H, step*5):
            a = int(5*s); d.line([(x-a, y), (x+a, y)], fill=rgb(MID), width=max(1, int(s))); d.line([(x, y-a), (x, y+a)], fill=rgb(MID), width=max(1, int(s)))
    rnd = random.Random(42)
    cx, cy = W*0.70, H*0.52
    contour_rings(d, cx, cy, 16, 40*s, 26*s, rgb(cont), rnd, max(2, int(1.6*s)))
    # маркер «Valley No.4»
    r = 22*s; d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=rgb(YELLOW), width=int(4*s))
    d.line([(cx-60*s, cy), (cx-r-6*s, cy)], fill=rgb(YELLOW), width=int(3*s)); d.line([(cx+r+6*s, cy), (cx+60*s, cy)], fill=rgb(YELLOW), width=int(3*s))
    d.line([(cx, cy-60*s), (cx, cy-r-6*s)], fill=rgb(YELLOW), width=int(3*s)); d.line([(cx, cy+r+6*s), (cx, cy+60*s)], fill=rgb(YELLOW), width=int(3*s))
    d.rectangle([cx-4*s, cy-4*s, cx+4*s, cy+4*s], fill=rgb(YELLOW))
    d.text((cx+30*s, cy-52*s), "VALLEY // 04", font=font(int(13*s), True), fill=rgb(fg))
    d.text((cx+30*s, cy-36*s), "ORIGINIUM RELAY ONLINE", font=font(int(10*s)), fill=rgb(MID))
    if dark:   # едва заметная отсылка: «гало» из кубов над маркером и строка в углу
        hx, hy, hr = cx, cy - 150*s, 46*s
        for k in range(8):
            a = 2*math.pi*k/8
            px, py = hx + hr*math.cos(a), hy + hr*math.sin(a)*0.45
            q = 6*s; d.rectangle([px-q, py-q, px+q, py+q], outline=rgb("#2A2B2F"), width=max(1, int(1.5*s)))
        d.text((W-640*s, H-62*s), "PRTS // ARCHIVE 0x00  свет оставлен включённым", font=font(int(10*s)), fill=rgb("#1D1E21"))
    # крупный контурный заголовок
    f = font(int(190*s), True); d.text((70*s, H-430*s), "TALOS-II", font=f, fill=rgb(text_big))
    # жёлтая вертикальная планка слева + подписи
    d.rectangle([0, 0, 10*s, H], fill=rgb(YELLOW))
    d.text((44*s, 36*s), "ENDFIELD INDUSTRIES", font=font(int(15*s), True), fill=rgb(fg))
    d.text((44*s, 58*s), "AIC // AUTOMATED INDUSTRY COMPLEX", font=font(int(10*s)), fill=rgb(MID))
    d.text((W-330*s, 36*s), "NODE  TALOS-OS / 0.1", font=font(int(11*s)), fill=rgb(MID))
    d.text((W-330*s, 54*s), "STATUS  ONLINE", font=font(int(11*s), True), fill=rgb(fg))
    # hazard-полоса снизу
    bh = int(26*s); y0 = H - bh
    d.rectangle([0, y0, W, H], fill=rgb(INK))
    sw = int(26*s)
    for x in range(-bh, W, sw*2):
        d.polygon([(x, H), (x+sw, H), (x+sw+bh, y0), (x+bh, y0)], fill=rgb(YELLOW))
    d.rectangle([0, y0-int(2*s), W, y0], fill=rgb(INK))
    return im

for nm, dk in (("TalosII-Day", False), ("TalosII-Night", True)):
    big = wallpaper(dk)
    for (w, h, tag) in ((3840, 2160, "3840x2160"), (1920, 1080, "1920x1080")):
        big.resize((w, h), Image.LANCZOS).save(out("wallpapers", nm, "contents/images", tag + ".png"), optimize=True)
    big.resize((400, 225), Image.LANCZOS).save(out("wallpapers", nm, "contents/screenshot.png"))
    open(out("wallpapers", nm, "metadata.json"), "w").write(f'''{{
  "KPlugin": {{
    "Authors": [{{ "Name": "Talos OS" }}],
    "Id": "TalosII-{'Night' if dk else 'Day'}",
    "License": "CC-BY-SA-4.0",
    "Name": "Talos-II {'Night Shift' if dk else 'Day Shift'}"
  }},
  "KPackageStructure": "Wallpaper/Images"
}}
''')

# ---------------------------------------------------------------- Plymouth
# ---------------------------------------------------------------- GRUB
# Plymouth и GRUB (тёмные) генерирует tools/gen_boot.py
print("assets OK")
