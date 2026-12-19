#!/usr/bin/env python3
"""Аудит контраста цветовых схем (WCAG): каждая пара «Foreground* на Background*» внутри набора Colors:*.
Использование: audit_contrast.py [файл.colors ...]; код возврата 1, если есть пары ниже порога."""
import configparser, glob, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(ROOT, "pkg", "data")
MIN_TEXT, MIN_DECO = 4.5, 3.0     # текст / декоративные акценты (DecorationFocus)

def lum(c):
    f = lambda v: (v/255/12.92) if v/255 <= 0.03928 else (((v/255)+0.055)/1.055)**2.4
    r, g, b = map(f, c); return 0.2126*r + 0.7152*g + 0.0722*b
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la+0.05)/(lb+0.05)

import colorsys
def fit(c, bgs, need):
    """Сдвигает яркость c так, чтобы контраст со всеми bgs >= need (в сторону, противоположную фону)."""
    if all(ratio(c, b) >= need for b in bgs): return c
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in c))
    avg = sum(sum(b) / 3 for b in bgs) / len(bgs)
    step = -0.01 if avg > 127 else 0.01
    for _ in range(100):
        l = min(1, max(0, l + step))
        n = tuple(round(x * 255) for x in colorsys.hls_to_rgb(h, l, s))
        if all(ratio(n, b) >= need for b in bgs): return n
    return (0, 0, 0) if avg > 127 else (255, 255, 255)

def audit(path, quiet=False):
    cp = configparser.ConfigParser(interpolation=None); cp.optionxform = str; cp.read(path)
    bad = []
    for sec in cp.sections():
        if not sec.startswith("Colors:"): continue
        s = {k: tuple(map(int, v.split(","))) for k, v in cp[sec].items()}
        for bgk in ("BackgroundNormal", "BackgroundAlternate"):
            for k, v in s.items():
                if k.startswith("Foreground"): need = MIN_TEXT
                elif k.startswith("Decoration"): need = MIN_DECO
                else: continue
                r = ratio(v, s[bgk])
                if r < need - 1e-9: bad.append((sec, k, bgk, round(r, 2), need))
    if not quiet:
        print(f"{os.path.relpath(path, ROOT)}: " + ("OK" if not bad else f"{len(bad)} проблем"))
        for b in bad: print("   %-18s %-18s на %-17s %.2f < %.1f" % b)
    return bad

if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(D + "/color-schemes/*.colors"))
    sys.exit(1 if any([audit(f) for f in files]) else 0)
