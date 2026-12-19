#!/usr/bin/env python3
"""Доводит цветовые схемы EndfieldLight/Dark до читаемого контраста и синхронизирует colors Plasma-тем.
Оттенок сохраняется, меняется только яркость. Идемпотентно. Проверка: tools/audit_contrast.py"""
import configparser, os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from audit_contrast import ratio, fit, D, MIN_TEXT, MIN_DECO

def parse(s): return tuple(int(x) for x in s.split(","))
def fmt(c): return ",".join(str(x) for x in c)

def fix(path, tooltip_dark=False):
    cp = configparser.ConfigParser(interpolation=None); cp.optionxform = str; cp.read(path)
    if tooltip_dark:   # тёмная тема: тёмная подсказка со светлым текстом (раньше была светлой с жёлтым текстом)
        t = cp["Colors:Tooltip"]
        t["BackgroundNormal"] = t["BackgroundAlternate"] = "38,39,42"; t["ForegroundNormal"] = "232,232,227"
    for sec in cp.sections():
        if not sec.startswith("Colors:"): continue
        s = cp[sec]; bgs = [parse(s["BackgroundNormal"]), parse(s["BackgroundAlternate"])]
        for k in list(s):
            if k.startswith("Foreground"): s[k] = fmt(fit(parse(s[k]), bgs, MIN_TEXT))
            elif k.startswith("Decoration"): s[k] = fmt(fit(parse(s[k]), bgs, MIN_DECO))
    # заголовок окна: неактивный текст читаем
    w = cp["WM"]
    w["inactiveForeground"] = fmt(fit(parse(w["inactiveForeground"]), [parse(w["inactiveBackground"])], MIN_TEXT))
    with open(path, "w") as f: cp.write(f, space_around_delimiters=False)

C = os.path.join(D, "color-schemes"); P = os.path.join(D, "plasma", "desktoptheme")
fix(os.path.join(C, "EndfieldLight.colors")); fix(os.path.join(C, "EndfieldDark.colors"), tooltip_dark=True)
shutil.copy(os.path.join(C, "EndfieldLight.colors"), os.path.join(P, "talos-endfield", "colors"))
shutil.copy(os.path.join(C, "EndfieldDark.colors"),  os.path.join(P, "talos-endfield-dark", "colors"))
print("schemes fixed + synced")
