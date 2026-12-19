#!/usr/bin/env python3
"""Talos OS 0.2.5 — серия обоев в индустриальном стиле Endfield (бумага / чернила / жёлтый сигнал).

Каждые обои — пакет Plasma 6 с двумя вариантами: contents/images (светлый) и contents/images_dark (тёмный);
Plasma сама переключает их вместе с цветовой схемой. Размеры: 16:9 (3840x2160, 1920x1080) и 16:10 (2560x1600).
  Talos-Ridge     — пейзаж: оператор на уступе, хребты в дымке, вышка-ретранслятор на горизонте
  Talos-Outpost   — изометрический аванпост: цеха, конвейеры, опоры ЛЭП
  Talos-Survey    — топографическая съёмка: изолинии, маршрут, точки замера
  Talos-Hazard    — минимализм: диагональная сигнальная полоса и типографика
Запуск: python3 tools/gen_wallpapers.py [имя…]   (нужны python-pillow, python-numpy)
Фигура оператора — оригинальный рисунок для Talos OS (не персонаж игры)."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from palette import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WP = os.path.join(ROOT, "pkg", "data", "wallpapers")
SS = 2                                     # суперсэмплинг: рисуем вдвое крупнее, потом уменьшаем

# ---------------------------------------------------------------- шрифты (сначала то, что есть в Talos OS)
def _font(cands, sz):
    for c in cands:
        try: return ImageFont.truetype(c, sz)
        except Exception: pass
    return ImageFont.load_default()
TITLE = ["/usr/share/fonts/TTF/IBMPlexSansCondensed-Bold.ttf", "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",
         "/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"]
SANS = ["/usr/share/fonts/TTF/IBMPlexSans-SemiBold.ttf", "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
MONO = ["/usr/share/fonts/TTF/JetBrainsMono-Regular.ttf", "/usr/share/fonts/TTF/IBMPlexMono-Regular.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]
MONOB = ["/usr/share/fonts/TTF/JetBrainsMono-Bold.ttf", "/usr/share/fonts/TTF/IBMPlexMono-Bold.ttf",
         "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]
def ftitle(sz): return _font(TITLE, int(sz))
def fsans(sz):  return _font(SANS, int(sz))
def fmono(sz, bold=False): return _font(MONOB if bold else MONO, int(sz))

def mix(a, b, t):
    a, b = rgb(a) if isinstance(a, str) else a, rgb(b) if isinstance(b, str) else b
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))

# ---------------------------------------------------------------- палитры вариантов
def pal(dark):
    if dark:
        return dict(bg=INK, bg2="#151618", grid="#1A1B1D", grid2="#232427", fg=PAPER, sub=MID, faint="#2A2B2F",
                    ink=INK, paper=PAPER, acc=YELLOW, acc_dim="#6E6400", haze="#1E1F22", fig="#050506")
    return dict(bg=PAPER, bg2="#E6E6E0", grid="#E1E1DB", grid2="#D6D6CF", fg=INK, sub=MID, faint="#CFCFC8",
                ink=INK, paper=PAPER, acc=YELLOW, acc_dim="#C9B800", haze="#DADAD3", fig=INK)

# ---------------------------------------------------------------- шум
def fbm1(n, seed, octaves=6, base=3.0):
    rng = np.random.default_rng(seed); x = np.linspace(0, 1, n); y = np.zeros(n); amp = 1.0; tot = 0
    for o in range(octaves):
        k = int(base * 2 ** o) + 2; pts = rng.uniform(-1, 1, k)
        xp = np.linspace(0, 1, k); t = np.interp(x, xp, pts)
        y += amp * t; tot += amp; amp *= 0.5
    return y / tot

def fbm2(h, w, seed, octaves=5, base=3):
    rng = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(octaves):
        k = base * 2 ** o + 2
        g = rng.uniform(-1, 1, (k, k))
        small = Image.fromarray(g.astype(np.float32), mode="F")      # float: без 8-битных ступенек
        big = np.asarray(small.resize((w, h), Image.BICUBIC), dtype=np.float32)
        out += amp * big; tot += amp; amp *= 0.5
    return out / tot

# ---------------------------------------------------------------- общие HUD-элементы
def hazard(d, x0, y0, x1, y1, sw, c1, c2):
    d.rectangle([x0, y0, x1, y1], fill=c2); bh = y1 - y0
    for x in range(int(x0 - bh), int(x1), int(sw * 2)):
        d.polygon([(x, y1), (x + sw, y1), (x + sw + bh, y0), (x + bh, y0)], fill=c1)

def bracket(d, x0, y0, x1, y1, L, w, c):
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y + sy * L), (x, y), (x + sx * L, y)], fill=c, width=w)

def frame(d, W, H, s, p, label, code):
    """Общая рамка серии: жёлтая планка слева, подписи по углам, шкала, сигнальная полоса снизу."""
    d.rectangle([0, 0, 10 * s, H], fill=rgb(p["acc"]))
    d.text((44 * s, 34 * s), "TALOS OS", font=fsans(17 * s), fill=rgb(p["fg"]))
    d.text((44 * s, 58 * s), label, font=fmono(10 * s), fill=rgb(p["sub"]))
    tw = d.textlength(code, font=fmono(11 * s))
    d.text((W - 44 * s - tw, 36 * s), code, font=fmono(11 * s), fill=rgb(p["sub"]))
    t2 = "SIGNAL // NOMINAL"; tw = d.textlength(t2, font=fmono(11 * s, True))
    d.text((W - 44 * s - tw, 54 * s), t2, font=fmono(11 * s, True), fill=rgb(p["fg"]))
    # шкала справа
    for i in range(0, 41):
        y = H * 0.22 + i * H * 0.56 / 40; L = (14 if i % 5 == 0 else 7) * s
        d.line([(W - 22 * s - L, y), (W - 22 * s, y)], fill=rgb(p["sub"]), width=max(1, int(1.2 * s)))
    bh = 22 * s
    hazard(d, 0, H - bh, W, H, 22 * s, rgb(YELLOW), rgb(INK))

def save_pkg(name, title, render, desc):
    base = os.path.join(WP, name)
    for sub, dark in (("images", False), ("images_dark", True)):
        for (w, h) in ((3840, 2160), (2560, 1600)):
            im = render(w * SS, h * SS, dark).resize((w, h), Image.LANCZOS)
            os.makedirs(os.path.join(base, "contents", sub), exist_ok=True)
            im.save(os.path.join(base, "contents", sub, f"{w}x{h}.png"), optimize=True)
            if (w, h) == (3840, 2160):
                im.resize((1920, 1080), Image.LANCZOS).save(os.path.join(base, "contents", sub, "1920x1080.png"), optimize=True)
                if not dark: im.resize((400, 225), Image.LANCZOS).save(os.path.join(base, "contents", "screenshot.png"))
        print("  ", name, sub)
    open(os.path.join(base, "metadata.json"), "w").write(f'''{{
  "KPlugin": {{
    "Authors": [{{ "Name": "Talos OS" }}],
    "Description": "{desc}",
    "Id": "{name}",
    "License": "CC-BY-SA-4.0",
    "Name": "{title}"
  }},
  "KPackageStructure": "Wallpaper/Images"
}}
''')

# ================================================================ 1. RIDGE — оператор на уступе
def bez(p0, p1, p2, p3, n=24):
    return [((1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t*t*p2[0] + t**3*p3[0],
             (1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t*t*p2[1] + t**3*p3[1]) for t in (i / n for i in range(n + 1))]

def path(*segs):
    """Контур из отрезков: точка (x, y) — прямая, кортеж из 3 точек — кривая Безье от предыдущей точки."""
    pts = [segs[0]]
    for sgm in segs[1:]:
        if len(sgm) == 3 and isinstance(sgm[0], tuple):
            pts += bez(pts[-1], *sgm)[1:]
        else:
            pts.append(sgm)
    return pts

def operator_figure():
    """Оригинальная фигура «полевой оператор Talos»: вид со спины в три четверти, лицом вправо.
    Капюшон, длинный плащ, развевающийся влево, рюкзак-ретранслятор с антенной, геодезическая веха в руке.
    Координаты: ступни в (0, 0), рост 1.0, вверх — отрицательный y. Возвращает [(контур, слой)]."""
    P = []
    # ноги и ботинки (видны из-под плаща)
    P.append((path((-0.075, -0.30), (-0.05, -0.30), (-0.035, -0.04), (0.02, -0.035), (0.03, 0.0), (-0.085, 0.0), (-0.09, -0.05)), "body"))
    P.append((path((0.02, -0.30), (0.05, -0.30), (0.085, -0.06), (0.145, -0.045), (0.15, 0.0), (0.055, 0.0), (0.045, -0.05)), "body"))
    # плащ: от плеч вниз, полы уходят влево по ветру, срезанный «рваный» край
    P.append((path((-0.075, -0.80), ((-0.11, -0.70), (-0.16, -0.52), (-0.215, -0.40)),
                   (-0.36, -0.33), (-0.30, -0.315), (-0.44, -0.255), (-0.34, -0.25), (-0.40, -0.205),
                   (-0.20, -0.235), (-0.12, -0.21), (-0.05, -0.27), (0.03, -0.26), (0.09, -0.29),
                   ((0.095, -0.45), (0.09, -0.62), (0.075, -0.80))), "cloak"))
    # корпус под плащом / плечи
    P.append((path((-0.085, -0.82), ((-0.07, -0.86), (0.06, -0.87), (0.085, -0.82)), (0.095, -0.62), (-0.10, -0.60)), "body"))
    # рюкзак-ретранслятор (угловатый короб) и антенна
    P.append((path((-0.145, -0.86), (-0.035, -0.885), (-0.02, -0.60), (-0.15, -0.575), (-0.17, -0.62)), "pack"))
    P.append((path((-0.165, -0.70), (-0.185, -0.70), (-0.19, -0.61), (-0.165, -0.605)), "pack"))
    P.append(([(-0.125, -0.875), (-0.113, -0.878), (-0.155, -1.10), (-0.165, -1.10)], "ant"))
    # капюшон: голова повёрнута вправо, козырёк вперёд, «хвост» капюшона назад
    P.append((path((-0.07, -0.84), ((-0.10, -0.90), (-0.085, -0.985), (-0.02, -1.0)),
                   ((0.035, -1.01), (0.075, -0.975), (0.085, -0.925)), (0.10, -0.905),
                   ((0.07, -0.885), (0.06, -0.86), (0.055, -0.835)), (-0.01, -0.82)), "hood"))
    P.append((path((-0.06, -0.95), (-0.115, -0.935), (-0.15, -0.905), (-0.085, -0.87)), "hood"))
    # правая рука держит веху
    P.append((path((0.06, -0.80), ((0.12, -0.76), (0.15, -0.68), (0.16, -0.62)), (0.19, -0.615), (0.185, -0.585),
                   (0.145, -0.585), ((0.12, -0.66), (0.09, -0.72), (0.045, -0.74))), "body"))
    # веха (геодезический шест) с флажком-меткой
    P.append(([(0.165, -1.12), (0.178, -1.12), (0.20, 0.0), (0.187, 0.0)], "pole"))
    P.append(([(0.168, -1.10), (0.27, -1.075), (0.172, -1.035)], "flag"))
    return P

def ridge_layer(W, H, y_base, amp, seed, rough=6):
    xs = np.arange(W + 1)
    n = fbm1(W + 1, seed, octaves=rough, base=2.5)
    ys = y_base + amp * n
    return [(0, H)] + list(zip(xs.tolist(), ys.tolist())) + [(W, H)]

def render_ridge(W, H, dark):
    p = pal(dark); s = H / 1080
    im = Image.new("RGB", (W, H), rgb(p["bg"]))
    # небо: вертикальный градиент к горизонту
    top, hor = (("#0B0B0C", "#232428") if dark else ("#F3F3EE", "#D9D9D1"))
    g = np.linspace(0, 1, H)[:, None] ** 1.6
    sky = np.array(rgb(top))[None, None, :] * (1 - g[..., None]) + np.array(rgb(hor))[None, None, :] * g[..., None]
    im = Image.fromarray(np.broadcast_to(sky, (H, W, 3)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # тонкая координатная сетка в небе
    step = int(80 * s)
    for x in range(0, W, step): d.line([(x, 0), (x, H * 0.62)], fill=mix(top, hor, 0.25), width=max(1, int(s)))
    for y in range(0, int(H * 0.62), step): d.line([(0, y), (W, y)], fill=mix(top, hor, 0.25), width=max(1, int(s)))
    # диск «звезды» с кольцом-прицелом
    cx, cy, r = W * 0.70, H * 0.34, 150 * s
    glow = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(glow); gr = r * 2.4
    gd.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=70 if dark else 120)
    glow = glow.filter(ImageFilter.GaussianBlur(r * 0.9))
    im = Image.composite(Image.new("RGB", (W, H), rgb("#3A3A33" if dark else "#FFFFFA")), im, glow); d = ImageDraw.Draw(im)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb("#C9C7B4") if dark else rgb("#FFFDF2"))
    for k, rr in enumerate((r * 1.22, r * 1.55)):
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 200 + k * 40, 340 + k * 25, fill=rgb(p["acc"]), width=int((3 - k) * s))
    for a in range(0, 360, 10):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); r1 = r * 1.30; r2 = r1 + (12 if a % 30 == 0 else 6) * s
        d.line([(cx + r1 * ca, cy + r1 * sa), (cx + r2 * ca, cy + r2 * sa)], fill=mix(top, hor, 0.7), width=max(1, int(1.3 * s)))
    # вышка-ретранслятор на дальнем хребте
    tx, tb, th = W * 0.79, H * 0.60, H * 0.36
    tc = rgb("#0C0C0E") if dark else mix(hor, INK, 0.30)
    d.polygon([(tx - 26 * s, tb), (tx - 6 * s, tb - th), (tx + 6 * s, tb - th), (tx + 26 * s, tb)], fill=tc)
    for k in range(4):
        yy = tb - th * (0.35 + k * 0.17); ww = (70 - k * 12) * s
        d.rectangle([tx - ww, yy - 5 * s, tx + ww, yy + 5 * s], fill=tc)
    d.line([(tx, tb - th), (tx, tb - th - 90 * s)], fill=tc, width=int(4 * s))
    lr = 7 * s; d.ellipse([tx - lr, tb - th - 90 * s - lr, tx + lr, tb - th - 90 * s + lr], fill=rgb(p["acc"]))
    # хребты: дальние светлее (дымка), ближние темнее
    layers = 5
    for i in range(layers):
        t = i / (layers - 1)
        if dark: col = mix("#34353A", "#08080A", t ** 0.7)
        else:    col = mix(mix(hor, "#C9C9C1", 0.5), "#3A3B3E", t ** 1.3)
        y_base = H * (0.56 + 0.075 * i); amp = H * (0.05 + 0.025 * i)
        d.polygon(ridge_layer(W, H, y_base, amp, 100 + i * 7, rough=5 + i // 2), fill=col)
        if i == 1:   # опоры ЛЭП на среднем плане: А-образные мачты и провисающие провода
            tops = []
            for k in range(7):
                px = W * (0.04 + 0.15 * k); py = y_base + amp * 0.15 + k * 3 * s; ph = (74 - k * 3) * s; bw = 13 * s
                d.polygon([(px - bw, py), (px - 2 * s, py - ph), (px + 2 * s, py - ph), (px + bw, py),
                           (px + bw - 4 * s, py), (px, py - ph * 0.55), (px - bw + 4 * s, py)], fill=col)
                for yy in (0.82, 0.93):
                    d.line([(px - 20 * s, py - ph * yy), (px + 20 * s, py - ph * yy)], fill=col, width=int(3 * s))
                tops.append((px, py - ph * 0.93))
            for (ax_, ay_), (bx_, by_) in zip(tops, tops[1:]):
                for dx in (-18 * s, 18 * s):
                    pts = [(ax_ + dx + (bx_ - ax_) * t, ay_ + (by_ - ay_) * t + 28 * s * math.sin(math.pi * t)) for t in np.linspace(0, 1, 30)]
                    d.line(pts, fill=col, width=max(1, int(1.4 * s)))
    # дымка между планами
    haze = Image.new("L", (W, H), 0); hd = ImageDraw.Draw(haze)
    for i in range(3):
        y = H * (0.62 + i * 0.07); hd.rectangle([0, y, W, y + 30 * s], fill=40 if dark else 70)
    haze = haze.filter(ImageFilter.GaussianBlur(40 * s))
    im = Image.composite(Image.new("RGB", (W, H), mix(hor, top, 0.1)), im, haze); d = ImageDraw.Draw(im)
    # передний уступ (скала) слева
    fg_col = rgb(p["fig"])
    rnd = random.Random(7)
    ledge = [(0, H * 0.70)]
    for t in np.linspace(0, 1, 40):                       # верх уступа: почти ровный, к краю обламывается
        ledge.append((W * 0.34 * t, H * (0.70 + 0.012 * t ** 3) + rnd.uniform(-1.5, 1.5) * s))
    for t in np.linspace(0, 1, 26):                       # обрыв: ступенчатые сколы
        x = W * (0.34 + 0.14 * t ** 1.4) + rnd.uniform(-9, 9) * s * (t > 0.05)
        ledge.append((x, H * (0.712 + 0.29 * t)))
    ledge += [(W * 0.49, H), (0, H)]
    d.polygon(ledge, fill=fg_col)
    d.line([(W * 0.05, H * 0.70), (W * 0.33, H * 0.71)], fill=rgb(p["acc"]) if dark else mix(INK, PAPER, 0.25), width=max(1, int(1.5 * s)))
    # фигура
    fx, fy, fh = W * 0.235, H * 0.703, H * 0.33
    polys = [([(fx + x * fh, fy + y * fh) for x, y in poly], kind) for poly, kind in operator_figure()]
    if dark:      # контровой свет со стороны диска: сдвинутая светлая копия под фигурой
        rim = mix(top, "#C9C7B4", 0.45)
        for pts, kind in polys:
            if kind != "flag": d.polygon([(x + 2.2 * s, y - 1.2 * s) for x, y in pts], fill=rim)
    for pts, kind in polys:
        d.polygon(pts, fill=rgb(p["acc"]) if kind == "flag" else fg_col)
    ax, ay = fx - 0.16 * fh, fy - 1.10 * fh; lr = 5 * s
    d.ellipse([ax - lr, ay - lr, ax + lr, ay + lr], fill=rgb(p["acc"]))
    # HUD-цель вокруг фигуры
    bx0, by0, bx1, by1 = fx - 0.52 * fh, fy - 1.28 * fh, fx + 0.42 * fh, fy + 0.05 * fh
    bracket(d, bx0, by0, bx1, by1, 26 * s, max(2, int(2.2 * s)), rgb(p["acc"]))
    lx = bx1 + 18 * s
    d.text((lx, by0), "FIELD UNIT // 01", font=fmono(13 * s, True), fill=rgb(p["fg"] if not dark else PAPER))
    d.text((lx, by0 + 20 * s), "STATUS  ON SURVEY", font=fmono(10 * s), fill=rgb(p["sub"]))
    d.text((lx, by0 + 36 * s), "RELAY   LINKED  ▲ 3.4 km", font=fmono(10 * s), fill=rgb(p["sub"]))
    d.line([(lx, by0 + 58 * s), (lx + 180 * s, by0 + 58 * s)], fill=rgb(p["acc"]), width=max(1, int(2 * s)))
    # пеленг от вехи к вышке
    d.line([(fx + 0.2 * fh, fy - 1.10 * fh), (tx - 30 * s, tb - th * 0.5)], fill=mix(hor if dark else INK, top, 0.5 if dark else 0.55), width=max(1, int(s)))
    # крупный заголовок
    f = ftitle(210 * s); title = "TALOS"; tw = d.textlength(title, font=f)
    tl = Image.new("L", (W, H), 0); ImageDraw.Draw(tl).text((W - 90 * s - tw, H - 310 * s), title, font=f, fill=46 if dark else 70)
    im = Image.composite(Image.new("RGB", (W, H), rgb(PAPER)), im, tl); d = ImageDraw.Draw(im)
    frame(d, W, H, s, p, "FIELD SURVEY // RIDGE SECTOR", "GRID 47-N / 0.2.5")
    return im


# ================================================================ 2. OUTPOST — изометрический аванпост
def render_outpost(W, H, dark):
    p = pal(dark); s = H / 1080
    im = Image.new("RGB", (W, H), rgb(p["bg"])); d = ImageDraw.Draw(im)
    a = 29 * s; c30, s30 = math.cos(math.pi / 6), math.sin(math.pi / 6)
    ox, oy = W - 26 * a * c30 - 120 * s, H * 0.20
    def iso(x, y, z=0): return (ox + (x - y) * a * c30, oy + (x + y) * a * s30 - z * a)
    N = 26
    if dark: top_c, left_c, right_c, line_c, edge = "#2A2B2F", "#151618", "#1E1F22", "#1C1D20", "#34353A"
    else:    top_c, left_c, right_c, line_c, edge = "#F7F7F3", "#C9C9C1", "#DCDCD5", "#DDDDD6", "#B5B5AD"
    # плита основания и сетка
    d.polygon([iso(0, 0), iso(N, 0), iso(N, N), iso(0, N)], fill=mix(p["bg"], line_c, 0.35))
    for i in range(N + 1):
        w_ = max(1, int((2 if i % 5 == 0 else 1) * s))
        d.line([iso(i, 0), iso(i, N)], fill=rgb(line_c if i % 5 else edge), width=w_)
        d.line([iso(0, i), iso(N, i)], fill=rgb(line_c if i % 5 else edge), width=w_)
    # конвейеры: полосы по клеткам + жёлтые шевроны по направлению движения
    belts = [((2, 6), (22, 6)), ((12, 6), (12, 20)), ((12, 20), (24, 20)), ((5, 6), (5, 16)), ((5, 16), (12, 16)), ((18, 6), (18, 13))]
    belt_c = "#0B0B0C" if dark else "#3A3B3E"
    for (x0, y0), (x1, y1) in belts:
        if y0 == y1: q = [iso(x0, y0 - 0.32, 0.05), iso(x1, y0 - 0.32, 0.05), iso(x1, y0 + 0.32, 0.05), iso(x0, y0 + 0.32, 0.05)]
        else:        q = [iso(x0 - 0.32, y0, 0.05), iso(x0 + 0.32, y0, 0.05), iso(x0 + 0.32, y1, 0.05), iso(x0 - 0.32, y1, 0.05)]
        d.polygon(q, fill=rgb(belt_c))
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5)
        for k in range(n):
            t = (k + 0.5) / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
            dx, dy = (0.18, 0) if y0 == y1 else (0, 0.18); px, py = (0, 0.22) if y0 == y1 else (0.22, 0)
            d.polygon([iso(x - dx - px, y - dy - py, 0.06), iso(x + dx, y + dy, 0.06), iso(x - dx + px, y - dy + py, 0.06)], fill=rgb(YELLOW))
    # здания: (x, y, ширина, глубина, высота, тип)
    B = [(1, 1, 4, 4, 3.2, "silo"), (7, 1, 5, 3, 2.0, "hall"), (14, 2, 3, 3, 4.6, "tower"), (19, 1, 5, 4, 2.4, "hall"),
         (7, 8, 4, 5, 2.6, "hall"), (14, 9, 3, 2, 1.6, "box"), (19, 8, 4, 4, 3.4, "core"), (1, 18, 3, 6, 1.4, "box"),
         (14, 14, 6, 4, 2.2, "hall"), (21, 15, 3, 3, 5.2, "tower"), (6, 21, 5, 3, 1.8, "hall"), (15, 22, 4, 3, 2.8, "core")]
    for (x, y, w, dd, h, kind) in sorted(B, key=lambda b: b[0] + b[1] + b[2] + b[3]):
        d.polygon([iso(x, y + dd, 0), iso(x + w, y + dd, 0), iso(x + w, y + dd, h), iso(x, y + dd, h)], fill=rgb(left_c))
        d.polygon([iso(x + w, y, 0), iso(x + w, y + dd, 0), iso(x + w, y + dd, h), iso(x + w, y, h)], fill=rgb(right_c))
        d.polygon([iso(x, y, h), iso(x + w, y, h), iso(x + w, y + dd, h), iso(x, y + dd, h)], fill=rgb(top_c))
        for e in ([iso(x, y + dd, h), iso(x + w, y + dd, h), iso(x + w, y, h)], [iso(x + w, y + dd, 0), iso(x + w, y + dd, h)]):
            d.line(e, fill=rgb(edge), width=max(1, int(1.4 * s)))
        # окна-полосы: днём тёмные, ночью светятся жёлтым
        win = rgb(YELLOW) if dark else rgb("#2A2B2E")
        rows = max(1, int(h / 1.2))
        for r_ in range(rows):
            z = h * (r_ + 0.55) / (rows + 0.2)
            d.line([iso(x + 0.4, y + dd, z), iso(x + w - 0.4, y + dd, z)], fill=win, width=max(1, int(3 * s)))
        # жёлто-чёрная полоса по низу фасада
        hz = 0.28
        for k in range(int(w * 3)):
            x_ = x + k / 3
            if k % 2 == 0:
                d.polygon([iso(x_, y + dd, 0), iso(x_ + 1 / 3, y + dd, 0), iso(x_ + 1 / 3, y + dd, hz), iso(x_, y + dd, hz)], fill=rgb(YELLOW))
        if kind == "silo":          # цилиндры на крыше
            for (cx_, cy_) in ((x + 1.2, y + 1.2), (x + 2.8, y + 2.8)):
                cxp, cyp = iso(cx_, cy_, h); rr = 0.75 * a
                d.rectangle([cxp - rr, cyp - 1.3 * a, cxp + rr, cyp], fill=rgb(right_c))
                d.ellipse([cxp - rr, cyp - 1.3 * a - rr * 0.5, cxp + rr, cyp - 1.3 * a + rr * 0.5], fill=rgb(top_c), outline=rgb(edge))
        if kind in ("tower", "core"):  # мачта с огнём
            mx, my = iso(x + w / 2, y + dd / 2, h)
            d.line([(mx, my), (mx, my - 2.2 * a)], fill=rgb(edge), width=int(3 * s))
            lr = 5 * s; d.ellipse([mx - lr, my - 2.2 * a - lr, mx + lr, my - 2.2 * a + lr], fill=rgb(YELLOW))
        if kind == "core":            # маркер-ромб
            mx, my = iso(x + w / 2, y + dd / 2, h); q = 0.5 * a
            d.polygon([(mx, my - q * 0.6), (mx + q, my), (mx, my + q * 0.6), (mx - q, my)], outline=rgb(YELLOW), width=int(3 * s))
    # опоры ЛЭП по краю площадки
    pylons = [iso(-1.5, k, 0) for k in range(2, N, 6)]
    for px, py in pylons:
        d.line([(px, py), (px, py - 3 * a)], fill=rgb(edge), width=int(3 * s))
        d.line([(px - 0.8 * a, py - 2.7 * a), (px + 0.8 * a, py - 2.7 * a)], fill=rgb(edge), width=int(3 * s))
    for (ax_, ay_), (bx_, by_) in zip(pylons, pylons[1:]):
        for dx in (-0.8 * a, 0.8 * a):
            pts = [(ax_ + dx + (bx_ - ax_) * t, ay_ - 2.7 * a + (by_ - ay_) * t + 18 * s * math.sin(math.pi * t)) for t in np.linspace(0, 1, 30)]
            d.line(pts, fill=rgb(edge), width=max(1, int(1.3 * s)))
    # выноски
    for (bx, by, bz, t1, t2, dxl, dyl) in ((15.5, 3.5, 4.6, "DEPOT TOWER 02", "LOAD 87%", 150, 120),
                                           (21, 10, 3.4, "CORE // PWR", "OUTPUT 412 kW", 230, 40),
                                           (3, 3, 3.2, "SILO A-1", "ORE 3,120 t", -330, 60)):
        px, py = iso(bx, by, bz); lx, ly = px + dxl * s, py - dyl * s
        knee = (lx + 180 * s, ly + 14 * s) if dxl < 0 else (lx - 10 * s, ly + 14 * s)
        d.line([(px, py), knee], fill=rgb(p["fg"]), width=max(1, int(1.4 * s)))
        d.line([(lx - 10 * s, ly + 14 * s), (lx + 180 * s, ly + 14 * s)], fill=rgb(p["fg"]), width=max(1, int(1.4 * s)))
        d.rectangle([px - 4 * s, py - 4 * s, px + 4 * s, py + 4 * s], fill=rgb(YELLOW))
        d.text((lx, ly - 16 * s), t1, font=fmono(12 * s, True), fill=rgb(p["fg"]))
        d.text((lx, ly + 20 * s), t2, font=fmono(10 * s), fill=rgb(p["sub"]))
    # заголовок слева
    d.text((60 * s, H * 0.56), "OUTPOST", font=ftitle(150 * s), fill=rgb(p["fg"]))
    d.text((66 * s, H * 0.56 + 172 * s), "07", font=ftitle(150 * s), fill=rgb(YELLOW))
    d.text((250 * s, H * 0.56 + 196 * s), "AUTOMATED INDUSTRY // SECTOR 7", font=fmono(13 * s, True), fill=rgb(p["fg"]))
    d.text((250 * s, H * 0.56 + 218 * s), "12 модулей · 6 линий · питание в норме", font=fmono(11 * s), fill=rgb(p["sub"]))
    frame(d, W, H, s, p, "AIC // INDUSTRY PLAN", "PLAN 07 / 0.2.5")
    return im

# ================================================================ 3. SURVEY — топографическая съёмка
def render_survey(W, H, dark):
    p = pal(dark); s = H / 1080
    F = fbm2(H, W, 2025, octaves=4, base=2).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    F += 0.55 * np.exp(-(((xx - W * 0.62) / (W * 0.16)) ** 2 + ((yy - H * 0.46) / (H * 0.22)) ** 2))   # вершина
    del xx, yy
    G = F * 26                                       # 26 уровней на весь перепад
    gy, gx = np.gradient(G); grad = np.sqrt(gx * gx + gy * gy) + 1e-6; del gx, gy
    fr = G - np.round(G); dist = np.abs(fr) / grad  # расстояние до ближайшей изолинии, в пикселях
    major = (np.round(G).astype(np.int32) % 5 == 0)
    w1, w2 = 0.9 * s, 2.0 * s
    a_thin = np.clip(1.0 - dist / w1, 0, 1); a_maj = np.clip(1.0 - dist / w2, 0, 1) * major
    del G, fr, dist, grad, major, F
    bg = np.array(rgb(p["bg"]), np.float32)
    thin_c = np.array(rgb("#2E2F34" if dark else "#C6C6BE"), np.float32); idx_c = np.array(rgb("#4A4B52" if dark else "#97978F"), np.float32)
    img = bg + (thin_c - bg) * a_thin[..., None]
    img = img + (idx_c - img) * a_maj[..., None]
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); del img, a_thin, a_maj
    d = ImageDraw.Draw(base)
    # закрытая зона со штриховкой
    zone = [(W * 0.70, H * 0.66), (W * 0.83, H * 0.60), (W * 0.90, H * 0.71), (W * 0.84, H * 0.83), (W * 0.72, H * 0.80)]
    zm = Image.new("L", (W, H), 0); zd = ImageDraw.Draw(zm)
    for x in range(-H, W, int(16 * s)): zd.line([(x, H), (x + H, 0)], fill=255, width=max(1, int(2.5 * s)))
    pm = Image.new("L", (W, H), 0); ImageDraw.Draw(pm).polygon(zone, fill=255)
    from PIL import ImageChops
    base = Image.composite(Image.new("RGB", (W, H), rgb(YELLOW if dark else YELLOW_DK)), base, ImageChops.multiply(zm, pm)); d = ImageDraw.Draw(base)
    d.line(zone + [zone[0]], fill=rgb(YELLOW), width=int(3 * s))
    d.rectangle([W * 0.73, H * 0.685, W * 0.73 + 230 * s, H * 0.69 + 40 * s], fill=rgb(p["bg"]))
    d.text((W * 0.735, H * 0.69), "RESTRICTED", font=fmono(14 * s, True), fill=rgb(p["fg"]))
    d.text((W * 0.735, H * 0.69 + 20 * s), "аномалия // не входить", font=fmono(10 * s), fill=rgb(p["sub"]))
    # маршрут и точки замера
    pts = [(W * 0.18, H * 0.80), (W * 0.31, H * 0.66), (W * 0.42, H * 0.70), (W * 0.52, H * 0.55), (W * 0.62, H * 0.46), (W * 0.75, H * 0.33)]
    route = []
    for a_, b_ in zip(pts, pts[1:]):
        route += [(a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t) for t in np.linspace(0, 1, 40)]
    dash = int(14 * s)
    for i in range(0, len(route) - 1, 2):
        d.line([route[i], route[i + 1]], fill=rgb(p["fg"]), width=int(3 * s))
    for n, (x, y) in enumerate(pts):
        q = 9 * s
        if n == 4:   # вершина — главный маркер
            for rr in (22 * s, 40 * s): d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=rgb(YELLOW), width=int(3 * s))
            d.polygon([(x, y - 12 * s), (x + 11 * s, y + 8 * s), (x - 11 * s, y + 8 * s)], fill=rgb(YELLOW))
            d.rectangle([x + 46 * s, y - 38 * s, x + 270 * s, y + 6 * s], fill=rgb(p["bg"]))
            d.text((x + 52 * s, y - 34 * s), "SUMMIT ▲ 2 418 m", font=fmono(15 * s, True), fill=rgb(p["fg"]))
            d.text((x + 52 * s, y - 12 * s), "триангуляционный пункт", font=fmono(11 * s), fill=rgb(p["sub"]))
        else:
            d.rectangle([x - q, y - q, x + q, y + q], fill=rgb(p["bg"]), outline=rgb(p["fg"]), width=int(3 * s))
            d.rectangle([x - q / 2.5, y - q / 2.5, x + q / 2.5, y + q / 2.5], fill=rgb(YELLOW))
            d.text((x + 16 * s, y + 8 * s), f"SP-{n + 1:02d}", font=fmono(11 * s, True), fill=rgb(p["fg"]))
            d.text((x + 16 * s, y + 24 * s), f"{1180 + n * 240} m", font=fmono(10 * s), fill=rgb(p["sub"]))
    # координатная рамка
    m = 60 * s
    d.rectangle([m, m * 1.6, W - m, H - m * 1.2], outline=rgb(p["fg"]), width=max(1, int(1.6 * s)))
    for i in range(1, 16):
        x = m + (W - 2 * m) * i / 16; d.line([(x, m * 1.6), (x, m * 1.6 + 10 * s)], fill=rgb(p["fg"]), width=max(1, int(1.4 * s)))
        if i % 2 == 0: d.text((x + 4 * s, m * 1.6 + 8 * s), f"{40 + i}°E", font=fmono(9 * s), fill=rgb(p["sub"]))
    for i in range(1, 9):
        y = m * 1.6 + (H - m * 2.8) * i / 9; d.line([(m, y), (m + 10 * s, y)], fill=rgb(p["fg"]), width=max(1, int(1.4 * s)))
        d.text((m + 14 * s, y - 6 * s), f"{58 - i}°N", font=fmono(9 * s), fill=rgb(p["sub"]))
    # масштабная линейка и роза
    sx, sy = m + 40 * s, H - m * 1.2 - 60 * s
    for k in range(5):
        d.rectangle([sx + k * 50 * s, sy, sx + (k + 1) * 50 * s, sy + 8 * s], fill=rgb(p["fg"] if k % 2 == 0 else p["bg"]), outline=rgb(p["fg"]))
    d.text((sx, sy + 14 * s), "0        1        2 km", font=fmono(10 * s), fill=rgb(p["sub"]))
    cx, cy = W - m - 90 * s, m * 1.6 + 100 * s
    d.polygon([(cx, cy - 50 * s), (cx + 12 * s, cy), (cx, cy + 50 * s), (cx - 12 * s, cy)], outline=rgb(p["fg"]), width=int(2 * s))
    d.polygon([(cx, cy - 50 * s), (cx + 12 * s, cy), (cx - 12 * s, cy)], fill=rgb(YELLOW))
    d.text((cx - 6 * s, cy - 76 * s), "N", font=fmono(14 * s, True), fill=rgb(p["fg"]))
    d.rectangle([W * 0.06, H * 0.13 - 10 * s, W * 0.06 + 470 * s, H * 0.13 + 170 * s], fill=rgb(p["bg"]))
    d.rectangle([W * 0.06, H * 0.13 - 10 * s, W * 0.06 + 6 * s, H * 0.13 + 170 * s], fill=rgb(YELLOW))
    d.text((W * 0.06 + 20 * s, H * 0.13), "SURVEY", font=ftitle(120 * s), fill=rgb(p["fg"]))
    d.text((W * 0.06 + 24 * s, H * 0.13 + 140 * s), "SHEET 47-N · 1:25 000 · ИЗОЛИНИИ ЧЕРЕЗ 20 м", font=fmono(12 * s, True), fill=rgb(p["sub"]))
    frame(d, W, H, s, p, "TOPOGRAPHIC SURVEY", "SHEET 47-N / 0.2.5")
    return base

# ================================================================ 4. HAZARD — минимализм
def render_hazard(W, H, dark):
    p = pal(dark); s = H / 1080
    im = Image.new("RGB", (W, H), rgb(p["bg"])); d = ImageDraw.Draw(im)
    for x in range(int(40 * s), W, int(40 * s)):          # точечная сетка
        for y in range(int(40 * s), H, int(40 * s)):
            r = 1.3 * s; d.ellipse([x - r, y - r, x + r, y + r], fill=rgb(p["faint"]))
    # диагональная полоса: жёлтая, с тонкой штриховкой по краям
    bw = H * 0.30; ang = math.radians(-18)
    cx, cy = W * 0.5, H * 0.57
    ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux; L = W
    band = [(cx - ux * L + nx * bw / 2, cy - uy * L + ny * bw / 2), (cx + ux * L + nx * bw / 2, cy + uy * L + ny * bw / 2),
            (cx + ux * L - nx * bw / 2, cy + uy * L - ny * bw / 2), (cx - ux * L - nx * bw / 2, cy - uy * L - ny * bw / 2)]
    d.polygon(band, fill=rgb(YELLOW))
    for side in (1, -1):
        o = side * (bw / 2 + 26 * s)
        stripe = [(cx - ux * L + nx * o, cy - uy * L + ny * o), (cx + ux * L + nx * o, cy + uy * L + ny * o)]
        d.line(stripe, fill=rgb(p["fg"]), width=max(1, int(2 * s)))
        for k in range(-60, 61):
            t = k * 26 * s; o2 = side * (bw / 2 + 8 * s)
            a0 = (cx + ux * t + nx * o2, cy + uy * t + ny * o2); a1 = (a0[0] + nx * side * 12 * s, a0[1] + ny * side * 12 * s)
            d.line([a0, a1], fill=rgb(p["fg"]), width=max(1, int(1.5 * s)))
    # надпись вдоль полосы, повёрнутая
    tile = Image.new("L", (int(W * 1.7), int(bw)), 0); td = ImageDraw.Draw(tile)
    f = ftitle(bw * 0.62); txt = "TALOS  ·  OS  ·  0.2.5"
    l_, t_, r_, b_ = td.textbbox((0, 0), txt, font=f)
    td.text(((tile.width - (r_ - l_)) / 2 - l_, (tile.height - (b_ - t_)) / 2 - t_), txt, font=f, fill=255)
    rot = tile.rotate(-math.degrees(ang), expand=True, resample=Image.BICUBIC)
    mask = Image.new("L", (W, H), 0); mask.paste(rot, (int(cx + ux * W * 0.06 - rot.width / 2), int(cy + uy * W * 0.06 - rot.height / 2)))
    im = Image.composite(Image.new("RGB", (W, H), rgb(INK)), im, mask); d = ImageDraw.Draw(im)
    # штрихкод и блоки текста: в свободных углах (левый верх и правый низ)
    bx, by = W - 420 * s, H * 0.70; rnd = random.Random(5); x = bx
    while x < bx + 300 * s:
        w = rnd.choice((1, 1, 2, 3)) * 2 * s; d.rectangle([x, by, x + w, by + 60 * s], fill=rgb(p["fg"])); x += w + rnd.choice((1, 2, 3)) * 2 * s
    d.text((bx, by + 68 * s), "TLS-0.2.5 // BUILD 2026.12", font=fmono(10 * s), fill=rgb(p["sub"]))
    d.text((bx, by + 110 * s), "КРАЙНЯЯ ГРАНИЦА", font=fsans(26 * s), fill=rgb(p["fg"]))
    d.text((bx, by + 148 * s), "фронтир не ждёт · свет оставлен включённым", font=fmono(11 * s), fill=rgb(p["sub"]))
    d.text((70 * s, H * 0.14), "01", font=ftitle(120 * s), fill=rgb(p["fg"]))
    d.text((74 * s, H * 0.14 + 150 * s), "CAUTION // HIGH VOLTAGE ZONE", font=fmono(12 * s, True), fill=rgb(p["fg"]))
    d.text((74 * s, H * 0.14 + 170 * s), "соблюдайте дистанцию до линии", font=fmono(10 * s), fill=rgb(p["sub"]))
    frame(d, W, H, s, p, "SIGNAL BAND", "ZONE 01 / 0.2.5")
    return im

DESIGNS = {
    "Talos-Ridge":   ("Talos Ridge", render_ridge, "Оператор на уступе над хребтами, вышка-ретранслятор на горизонте"),
    "Talos-Outpost": ("Talos Outpost", render_outpost, "Изометрический план аванпоста: цеха, конвейеры, опоры ЛЭП"),
    "Talos-Survey":  ("Talos Survey", render_survey, "Топографическая съёмка: изолинии, маршрут, точки замера"),
    "Talos-Hazard":  ("Talos Hazard", render_hazard, "Диагональная сигнальная полоса и типографика"),
}

if __name__ == "__main__":
    want = sys.argv[1:] or list(DESIGNS)
    for name in want:
        title, fn, desc = DESIGNS[name]
        save_pkg(name, title, fn, desc)
    print("wallpapers OK")
