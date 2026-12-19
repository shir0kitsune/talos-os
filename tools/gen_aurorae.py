#!/usr/bin/env python3
"""Декорация окон KWin (Aurorae) в стиле Plasma-темы Talos OS: TalosEndfield (светлая) и TalosEndfieldDark.

Активный заголовок — светлая «бумага» (в тёмной теме — «чернила») с жёлтой сигнальной линией сверху,
неактивный — цвет окна схемы, без линии. Кнопки плоские, при наведении — жёлтая плашка со срезанным
углом, «закрыть» — красная. Тень рисуется градиентами в отступах (Padding*), окна без скругления.
Результат: pkg/data/aurorae/<Тема>/ → /usr/share/aurorae/themes/<Тема>/
Выбор: kwinrc [org.kde.kdecoration2] library=org.kde.kwin.aurorae, theme=__aurorae__svg__<Тема>
Запуск: python3 tools/gen_aurorae.py (без зависимостей)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from palette import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "pkg", "data", "aurorae")

# геометрия (px при масштабе 1)
PT, PL, PR, PB = 12, 15, 15, 23     # отступы под тень: снизу больше — тень «падает» вниз.
# Размеры угловых элементов (PT+TOPLINE=16, PL+BORDER=16, PB+BORDER=24) кратны 4 — целые пиксели при масштабе
# 125, 150, 175 %: иначе KWin округляет углы иначе, чем стороны, и жёлтая линия в углу съезжает на пиксель.
BORDER = 1                          # рамка слева/справа/снизу
TOPLINE = 4                         # жёлтая линия по верху заголовка; 4 px — целое число пикселей при масштабе 125, 150, 175 % (при 3 px на 125 % линия занимала 3,75 px, и кнопка «Закрыть» налезала на её край)
TITLE_H = 28
BTN_W, BTN_H = 40, TITLE_H

VARIANTS = {
    "TalosEndfield": dict(name="Talos Endfield", desc="Window decoration for Talos OS (Day shift)",
                          title_a="#EDEDE8", title_i="#E2E2DC", text_a=INK, text_i="#7A7A76",
                          border_a="#A8A8A1", border_i="#C6C6BF", glyph_i="#8A8A86", shadow_a=0.36, shadow_i=0.18),
    "TalosEndfieldDark": dict(name="Talos Endfield Dark", desc="Window decoration for Talos OS (Night shift)",
                              title_a="#0A0A0B", title_i="#1B1C1E", text_a="#EDEDE8", text_i="#8A8A86",
                              border_a="#3A3B3F", border_i="#2A2B2F", glyph_i="#6E6E6B", shadow_a=0.55, shadow_i=0.30),
}

def rgba(h, a=255):
    r, g, b = rgb(h); return f"{r},{g},{b},{a}"

# ---------------------------------------------------------------- decoration.svg
def decoration_svg(v):
    defs, body = [], []
    gid = [0]
    def grad(kind, stops, **attrs):
        gid[0] += 1; i = f"g{gid[0]}"
        a = " ".join(f'{k}="{val}"' for k, val in attrs.items())
        st = "".join(f'<stop offset="{o}" stop-color="#000" stop-opacity="{op:.3f}"/>' for o, op in stops)
        defs.append(f'<{kind} id="{i}" {a}>{st}</{kind}>'); return f"url(#{i})"
    def shadow_stops(alpha):          # мягкий спад: максимум у края окна
        return [(0, alpha), (0.35, alpha * 0.45), (0.7, alpha * 0.12), (1, 0)]

    ox = [0]
    def element(eid, w, h, parts):
        """Элемент 9-частной рамки: невидимый прямоугольник задаёт границы, внутри — части."""
        x0 = ox[0]; ox[0] += w + 20
        g = [f'<g id="{eid}" transform="translate({x0},0)">',
             f'<rect x="0" y="0" width="{w}" height="{h}" fill="#000" fill-opacity="0.003"/>']
        g += parts; g.append("</g>"); body.append("\n".join(g))

    def frame(prefix, active):
        sa = v["shadow_a"] if active else v["shadow_i"]
        title = v["title_a"] if active else v["title_i"]
        border = v["border_a"] if active else v["border_i"]
        top_c = YELLOW if active else border
        TH = PT + TOPLINE                        # высота верхних элементов
        LW, RW, BH = PL + BORDER, PR + BORDER, PB + BORDER
        ss = shadow_stops(sa)
        # верх: тень (сверху слабее) + полоса заголовка 3 px (жёлтая у активного)
        gt = grad("linearGradient", list(reversed([(1 - o, op) for o, op in ss])), x1="0", y1="0", x2="0", y2="1")  # тот же спад, что у боков
        top_line = (f'<rect x="0" y="{PT}" width="100" height="{TOPLINE}" fill="{top_c}"/>' if active else
                    f'<rect x="0" y="{PT}" width="100" height="{TOPLINE}" fill="{title}"/>'
                    f'<rect x="0" y="{PT}" width="100" height="1" fill="{border}"/>')
        element(f"{prefix}-top", 100, TH, [f'<rect x="0" y="0" width="100" height="{PT}" fill="{gt}"/>', top_line])
        # Тень в углах считается попиксельно как произведение профилей двух соседних сторон:
        # на стыке с боком и с верхом/низом значения совпадают с градиентами сторон, без ступенек и «вырезов».
        def prof(stops, t):                      # значение линейного градиента в точке t (0..1)
            t = min(max(t, 0), 1)
            for (o0, a0), (o1, a1) in zip(stops, stops[1:]):
                if t <= o1: return a0 + (a1 - a0) * (t - o0) / ((o1 - o0) or 1)
            return stops[-1][1]
        def side_x(px, left):                    # бок: 1 у края окна → 0 снаружи (нормировано на sa)
            return prof(ss, (PL - px - 0.5) / PL if left else (px + 0.5) / PR) / sa
        def pixels(w, h, val):
            out = []
            for yy in range(h):
                for xx in range(w):
                    a_ = val(xx, yy)
                    if a_ > 0.004: out.append(f'<rect x="{xx}" y="{yy}" width="1" height="1" fill="#000" fill-opacity="{a_:.3f}"/>')
            return out
        def top_v(py):                           # верх: как у элемента -top (тот же профиль), рядом с окном — 1
            return 1.0 if py >= PT else prof(ss, (PT - py - 0.5) / PT) / sa
        for side, W_ in (("topleft", LW), ("topright", RW)):
            left = side == "topleft"
            bx = PL if left else 0
            def tv(xx, yy, left=left, bx=bx):
                if xx == bx: return 0 if yy >= PT else top_v(yy) * sa      # над рамкой окна — тень верха
                return side_x(xx if left else xx - BORDER, left) * top_v(yy) * sa
            sh = pixels(W_, TH, tv)
            parts = sh + [f'<rect x="{bx}" y="{PT}" width="{BORDER}" height="{TOPLINE}" fill="{top_c if active else border}"/>']
            element(f"{prefix}-{side}", W_, TH, parts)
        # бока: тень + рамка 1 px
        gl = grad("linearGradient", list(reversed([(1 - o, op) for o, op in ss])), x1="0", y1="0", x2="1", y2="0")
        element(f"{prefix}-left", LW, 100, [f'<rect x="0" y="0" width="{PL}" height="100" fill="{gl}"/>',
                                             f'<rect x="{PL}" y="0" width="{BORDER}" height="100" fill="{border}"/>'])
        gr_ = grad("linearGradient", ss, x1="0", y1="0", x2="1", y2="0")
        element(f"{prefix}-right", RW, 100, [f'<rect x="{BORDER}" y="0" width="{PR}" height="100" fill="{gr_}"/>',
                                              f'<rect x="0" y="0" width="{BORDER}" height="100" fill="{border}"/>'])
        gb = grad("linearGradient", ss, x1="0", y1="0", x2="0", y2="1")
        element(f"{prefix}-bottom", 100, BH, [f'<rect x="0" y="{BORDER}" width="100" height="{PB}" fill="{gb}"/>',
                                               f'<rect x="0" y="0" width="100" height="{BORDER}" fill="{border}"/>'])
        for side, W_, bx in (("bottomleft", LW, PL), ("bottomright", RW, 0)):
            left = side == "bottomleft"
            def bv(xx, yy, left=left):
                if yy < BORDER: return 0
                inside = (left and xx < PL) or (not left and xx >= BORDER)
                fx = side_x(xx if left else xx - BORDER, left) if inside else 1.0
                return fx * prof(ss, (yy - BORDER + 0.5) / PB)
            element(f"{prefix}-{side}", W_, BH, pixels(W_, BH, bv) +
                    [f'<rect x="{bx}" y="0" width="{BORDER}" height="{BORDER}" fill="{border}"/>'])
        # центр: фон заголовка (под окном приложения он не виден)
        element(f"{prefix}-center", 100, 100, [f'<rect x="0" y="0" width="100" height="100" fill="{title}"/>'])

    frame("decoration", True)
    frame("decoration-inactive", False)
    # развёрнутое окно: только центр, без тени и рамки
    element("decoration-maximized-center", 100, 100, [f'<rect width="100" height="100" fill="{v["title_a"]}"/>'])
    element("decoration-maximized-inactive-center", 100, 100, [f'<rect width="100" height="100" fill="{v["title_i"]}"/>'])
    W = ox[0]; H = 140
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
            f'<defs>{"".join(defs)}</defs>\n' + "\n".join(body) + "\n</svg>\n")

# ---------------------------------------------------------------- кнопки
# Значки выровнены по пиксельной сетке (иначе линии размываются на два пикселя):
# центр — целые координаты, прямые линии толщиной 1 px идут по серединам пикселей (x.5), заливки — по целым.
CX, CY, S = BTN_W // 2, BTN_H // 2 + 1, 5        # центр значка и полуразмер (значок 11×11 px)

def glyph(kind, c, sw=1):
    L = f'stroke="{c}" stroke-width="{sw}" fill="none" stroke-linecap="square" stroke-linejoin="miter"'
    x0, x1, y0, y1 = CX - S + 0.5, CX + S - 0.5, CY - S + 0.5, CY + S - 0.5     # контур по серединам пикселей
    if kind == "close":     # диагонали всегда сглаживаются — чуть толще, чтобы вес совпадал с прямыми линиями
        return (f'<path d="M{CX - S + 0.6},{CY - S + 0.6} L{CX + S - 0.6},{CY + S - 0.6} M{CX + S - 0.6},{CY - S + 0.6} '
                f'L{CX - S + 0.6},{CY + S - 0.6}" stroke="{c}" stroke-width="1.35" fill="none" stroke-linecap="butt"/>')
    if kind == "minimize":
        return f'<rect x="{CX - S}" y="{CY + 1}" width="{2 * S}" height="1" fill="{c}"/>'
    if kind == "maximize":
        return (f'<rect x="{x0}" y="{y0}" width="{2 * S - 1}" height="{2 * S - 1}" {L}/>'
                f'<rect x="{CX - S}" y="{CY - S}" width="{2 * S}" height="2" fill="{c}"/>')
    if kind == "restore":
        return (f'<path d="M{x0 + 3},{y0} L{x1},{y0} L{x1},{y1 - 3}" {L}/>'
                f'<rect x="{x0}" y="{y0 + 3}" width="{2 * S - 4}" height="{2 * S - 4}" {L}/>'
                f'<rect x="{CX - S}" y="{CY - S + 3}" width="{2 * S - 3}" height="2" fill="{c}"/>')
    if kind == "alldesktops":
        return "".join(f'<rect x="{CX - S + dx}" y="{CY - S + dy}" width="4" height="4" fill="{c}"/>' for dx in (0, 6) for dy in (0, 6))
    if kind == "keepabove":
        return f'<path d="M{x0},{CY + 2.5} L{CX},{CY - 2.5} L{x1 + 0.5},{CY + 2.5}" {L} stroke-linecap="butt"/><rect x="{CX - S}" y="{CY - S}" width="{2 * S}" height="1" fill="{c}"/>'
    if kind == "keepbelow":
        return f'<path d="M{x0},{CY - 2.5} L{CX},{CY + 2.5} L{x1 + 0.5},{CY - 2.5}" {L} stroke-linecap="butt"/><rect x="{CX - S}" y="{CY + S - 1}" width="{2 * S}" height="1" fill="{c}"/>'
    if kind == "shade":
        return f'<rect x="{CX - S}" y="{CY - S}" width="{2 * S}" height="1" fill="{c}"/><path d="M{x0},{CY + 2.5} L{CX},{CY - 1.5} L{x1 + 0.5},{CY + 2.5}" {L} stroke-linecap="butt"/>'
    if kind == "help":
        return (f'<path d="M{CX - 3.5},{CY - 2.5} C{CX - 3.5},{CY - 7} {CX + 4},{CY - 7} {CX + 3.5},{CY - 2.5} '
                f'C{CX + 3.2},{CY} {CX + 0.5},{CY} {CX + 0.5},{CY + 2}" stroke="{c}" stroke-width="1.3" fill="none"/>'
                f'<rect x="{CX - 0.5}" y="{CY + 3}" width="2" height="2" fill="{c}"/>')
    if kind == "appmenu":
        return "".join(f'<rect x="{CX - S}" y="{CY - S + 1 + i * 4}" width="{2 * S}" height="1" fill="{c}"/>' for i in range(3))
    raise ValueError(kind)

def plate(c, cut=7):
    """Плашка кнопки со срезанным правым верхним углом (мотив Endfield)."""
    w, h = BTN_W, BTN_H
    return f'<path d="M0,0 L{w - cut},0 L{w},{cut} L{w},{h} L0,{h} Z" fill="{c}"/>'

def button_svg(kind, v):
    close = kind == "close"
    hover_bg, hover_fg = (RED, "#FFFFFF") if close else (YELLOW, INK)
    press_bg = "#B8343A" if close else YELLOW_DK
    states = {
        "active":               ("", glyph(kind, v["text_a"])),
        "inactive":             ("", glyph(kind, v["glyph_i"])),
        "hover":                (plate(hover_bg), glyph(kind, hover_fg)),
        "hover-inactive":       (plate(hover_bg), glyph(kind, hover_fg)),
        "pressed":              (plate(press_bg), glyph(kind, hover_fg)),
        "pressed-inactive":     (plate(press_bg), glyph(kind, hover_fg)),
        "deactivated":          ("", glyph(kind, "#55565A")),
        "deactivated-inactive": ("", glyph(kind, v["border_i"])),
    }
    if kind in ("alldesktops", "keepabove", "keepbelow", "shade"):     # переключатели: «нажато» = включено
        states["pressed"] = (plate(YELLOW), glyph(kind, INK))
        states["pressed-inactive"] = (plate(v["glyph_i"]), glyph(kind, v["title_i"]))
    out, x = [], 0
    for st, (bg, fg) in states.items():
        out.append(f'<g id="{st}-center" transform="translate({x},0)">'
                   f'<rect width="{BTN_W}" height="{BTN_H}" fill="#000" fill-opacity="0.003"/>{bg}{fg}</g>')
        x += BTN_W + 10
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{x}" height="{BTN_H}" viewBox="0 0 {x} {BTN_H}">\n'
            + "\n".join(out) + "\n</svg>\n")

BUTTONS = ["close", "minimize", "maximize", "restore", "alldesktops", "keepabove", "keepbelow", "shade", "help", "appmenu"]

def write_theme(tid, v):
    d = os.path.join(OUT, tid); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "decoration.svg"), "w").write(decoration_svg(v))
    for b in BUTTONS:
        open(os.path.join(d, f"{b}.svg"), "w").write(button_svg(b, v))
    open(os.path.join(d, f"{tid}rc"), "w").write(f"""[General]
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=120
ActiveTextColor={rgba(v['text_a'])}
InactiveTextColor={rgba(v['text_i'])}
UseTextShadow=false
HaloActive=false
HaloInactive=false
LeftButtons=M
RightButtons=IAX
Shadow=true
DecorationPosition=0

[Layout]
BorderLeft={BORDER}
BorderRight={BORDER}
BorderBottom={BORDER}
TitleEdgeTop={TOPLINE}
TitleEdgeBottom=0
TitleEdgeLeft=4
TitleEdgeRight=0
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=0
TitleEdgeLeftMaximized=4
TitleEdgeRightMaximized=0
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight={TITLE_H}
ButtonWidth={BTN_W}
ButtonHeight={BTN_H}
ButtonSpacing=0
ButtonMarginTop=0
ExplicitButtonSpacer=10
PaddingTop={PT}
PaddingBottom={PB}
PaddingLeft={PL}
PaddingRight={PR}
""")
    open(os.path.join(d, "metadata.desktop"), "w").write(f"""[Desktop Entry]
Name={v['name']}
Comment={v['desc']}
X-KDE-PluginInfo-Name={tid}
X-KDE-PluginInfo-Author=Talos OS
X-KDE-PluginInfo-Version=0.2.5
X-KDE-PluginInfo-License=GPL-3.0-or-later
X-KDE-PluginInfo-Website=https://archlinux.org
""")
    print("aurorae:", tid)

if __name__ == "__main__":
    for tid, v in VARIANTS.items():
        write_theme(tid, v)
