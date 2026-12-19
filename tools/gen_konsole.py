#!/usr/bin/env python3
"""Схемы Konsole Endfield (Day) и EndfieldDark (Night): все 16+ цветов гарантированно читаемы на фоне (>= 4.5)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from audit_contrast import fit, D, MIN_TEXT
K = os.path.join(D, "konsole")
# базовая палитра: имя -> (обычный, faint, intense), цвета ANSI 0..7
ANSI = {0: ((15,15,16), (60,60,62), (94,94,90)), 1: ((200,50,56), (160,60,64), (229,72,77)),
        2: ((30,130,84), (60,110,86), (47,163,107)), 3: ((184,166,0), (150,140,40), (230,200,0)),
        4: ((40,100,160), (70,100,140), (59,130,196)), 5: ((120,90,170), (110,90,140), (150,120,200)),
        6: ((30,130,140), (60,110,115), (50,165,175)), 7: ((200,200,194), (180,180,175), (246,246,242))}
THEMES = {"Endfield":     dict(desc="Endfield Light", bg=(237,237,232), bgf=(237,237,232), bgi=(246,246,242), fg=(15,15,16), fgf=(94,94,90), fgi=(0,0,0)),
          "EndfieldDark": dict(desc="Endfield Dark",  bg=(15,15,16),    bgf=(15,15,16),    bgi=(27,28,30),    fg=(232,232,227), fgf=(160,160,155), fgi=(255,255,250))}
def fmt(c): return ",".join(map(str, c))
for name, t in THEMES.items():
    dark = t["bg"][0] < 128
    out = []
    def sec(n, c): out.append(f"[{n}]\nColor={fmt(c)}")
    sec("Background", t["bg"]); sec("BackgroundFaint", t["bgf"]); sec("BackgroundIntense", t["bgi"])
    sec("Foreground", t["fg"]); sec("ForegroundFaint", fit(t["fgf"], [t["bg"]], MIN_TEXT)); sec("ForegroundIntense", t["fgi"])
    for i, trio in ANSI.items():
        if dark and i == 0: trio = ((110,110,106), (95,95,92), (140,140,135))   # «чёрный» на тёмном фоне — серый
        if not dark and i == 7: trio = ((94,94,90), (110,110,105), (60,60,58))   # «белый» на светлом — тёмно-серый
        for suf, c in zip(("", "Faint", "Intense"), trio):
            sec(f"Color{i}{suf}", fit(c, [t["bg"]], MIN_TEXT)); out.append("")
    out.append(f"[General]\nDescription={t['desc']}\nOpacity=1\nWallpaper=")
    open(os.path.join(K, name + ".colorscheme"), "w").write("\n".join(l for l in out) + "\n")
base = open(os.path.join(K, "Talos.profile")).read()
open(os.path.join(K, "TalosDark.profile"), "w").write(
    base.replace("ColorScheme=Endfield", "ColorScheme=EndfieldDark").replace("Name=Talos", "Name=Talos Dark").replace("CustomCursorTextColor=15,15,16", "CustomCursorTextColor=15,15,16"))
print("konsole schemes OK")
