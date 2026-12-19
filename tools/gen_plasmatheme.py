#!/usr/bin/env python3
"""Plasma 6 темы Talos OS: talos-endfield (Day) и talos-endfield-dark (Night).

Мотив: «бумага / чернила / жёлтый сигнал», прямые углы со срезами (левый верхний и правый нижний),
тонкие линии 1 px, жёлтые метки. Все элементы — 9-частные рамки (KSvg FrameSvg):
  dialogs/background (+ opaque, translucent; с тенью)   widgets/panel-background (метка на внутреннем углу)
  widgets/background  widgets/tooltip (с тенью)  widgets/tasks  widgets/button (+ toolbutton-*)
  widgets/lineedit  widgets/viewitem  widgets/frame  widgets/plasmoidheading  widgets/tabbar
  widgets/scrollbar  widgets/slider  widgets/progressbar  widgets/bar_meter_horizontal  widgets/line
Цвета (colors) — копия цветовых схем Endfield. Размытие и «контраст» под панелями выключены (plasmarc):
тема непрозрачная, как и интерфейс Endfield.
Запуск: python3 tools/gen_plasmatheme.py (без зависимостей)."""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from palette import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "pkg", "data")

THEMES = {
    "talos-endfield": dict(name="Endfield Industries (Day)", dark=False, scheme="EndfieldLight",
        bg=PAPER, bg2=PAPER2, view="#F6F6F2", line="#BDBDB6", line_strong=INK, fg=INK, sub=MID,
        hover="#E2E2DC", tip_bg="#F6F6F2", tip_line=INK, panel=PAPER, panel_line="#BDBDB6",
        acc=YELLOW, acc_dk=YELLOW_DK, shadow=0.22,
        # светлые подсказки Plasma: цвета группы [Colors:Tooltip] в colors темы
        tooltip_colors=dict(BackgroundNormal="246,246,242", BackgroundAlternate="237,237,232",
                            ForegroundNormal="15,15,16", ForegroundInactive="94,94,90")),
    "talos-endfield-dark": dict(name="Endfield Industries (Night)", dark=True, scheme="EndfieldDark",
        bg=INK2, bg2=INK3, view=INK, line="#3A3B3F", line_strong="#55565A", fg="#E8E8E3", sub=MID,
        hover="#2E2F33", tip_bg="#26272A", tip_line="#3A3B3F", panel=INK, panel_line="#2A2B2F",
        acc=YELLOW, acc_dk=YELLOW_DK, shadow=0.55),
}

# ---------------------------------------------------------------- построитель SVG
class Doc:
    def __init__(self):
        self.parts, self.defs, self.x, self.y, self.row_h, self.n = [], [], 0, 0, 0, 0
    def grad(self, kind, stops, **a):
        self.n += 1; gid = f"g{self.n}"
        attrs = " ".join(f'{k}="{v}"' for k, v in a.items())
        st = "".join(f'<stop offset="{o}" stop-color="#000" stop-opacity="{op:.3f}"/>' for o, op in stops)
        self.defs.append(f'<{kind} id="{gid}" {attrs}>{st}</{kind}>'); return f"url(#{gid})"
    def el(self, eid, w, h, inner=""):
        """Элемент с id и точными границами (невидимый прямоугольник), внутри — рисунок в координатах 0..w, 0..h."""
        if self.x > 900: self.x, self.y, self.row_h = 0, self.y + self.row_h + 10, 0
        self.parts.append(f'<g id="{eid}" transform="translate({self.x},{self.y})">'
                          f'<rect width="{w}" height="{h}" fill="#000" fill-opacity="0.003"/>{inner}</g>')
        self.x += w + 10; self.row_h = max(self.row_h, h)
    def hint(self, eid, w, h):
        self.parts.append(f'<rect id="{eid}" x="{self.x}" y="{self.y}" width="{w}" height="{h}" fill="none"/>'); self.x += w + 10
    def newrow(self):
        self.x, self.y, self.row_h = 0, self.y + self.row_h + 10, 0
    def svg(self):
        W, H = 1000, self.y + self.row_h + 10
        return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                f'viewBox="0 0 {W} {H}">\n<defs>{"".join(self.defs)}</defs>\n' + "\n".join(self.parts) + "\n</svg>\n")

def R(x, y, w, h, c, op=1):
    if c in (None, "none"): return ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"' + (f' fill-opacity="{op}"' if op != 1 else "") + "/>"
def P(pts, c, op=1):
    if c in (None, "none"): return ""
    return f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{c}"' + (f' fill-opacity="{op}"' if op != 1 else "") + "/>"

def frame(d, pre, c, fill, line=None, lw=1, cut_tl=0, cut_br=0, fill_op=1, marks=(), margins=None, sides="tlbr", bottom_bar=None, ring=0, gap=0):
    """9-частная рамка. c — размер угла; line — цвет обводки (по сторонам из sides); cut_* — срезанные углы;
    marks — жёлтые метки [(элемент, x, y, w, h, цвет)]; bottom_bar — (цвет, толщина) полоса по низу;
    margins — подсказки отступов содержимого (t, l, r, b)."""
    p = f"{pre}-" if pre else ""
    S = 16                                                    # длина повторяемых сторон / центра
    def piece(name, w, h, body):
        extra = "".join(R(x, y, mw, mh, col) for (en, x, y, mw, mh, col) in marks if en == name)
        body += extra
        if gap and name != "center":   # прозрачные поля слева и справа (зазор между соседними элементами)
            dxg = gap if "left" in name else 0
            if "left" in name or "right" in name: w += gap
            body = f'<g transform="translate({dxg},0)">{body}</g>'
        if ring:   # прозрачное внешнее кольцо: рисунок сдвигается внутрь, наружные элементы шире на ring
            dx = ring if name in ("left", "topleft", "bottomleft") else 0
            dy = ring if name in ("top", "topleft", "topright") else 0
            if name != "center":
                w += ring if ("left" in name or "right" in name) else 0
                h += ring if ("top" in name or "bottom" in name) else 0
            body = f'<g transform="translate({dx},{dy})">{body}</g>'
        d.el(p + name, w, h, body)
    L = line if line else None
    bb = bottom_bar
    # центр
    piece("center", S, S, R(0, 0, S, S, fill, fill_op))
    # стороны
    piece("top", S, c, R(0, 0, S, c, fill, fill_op) + (R(0, 0, S, lw, L) if "t" in sides else ""))
    piece("bottom", S, c, R(0, 0, S, c, fill, fill_op) + (R(0, c - lw, S, lw, L) if "b" in sides else "")
          + (R(0, c - bb[1], S, bb[1], bb[0]) if bb else ""))
    piece("left", c, S, R(0, 0, c, S, fill, fill_op) + (R(0, 0, lw, S, L) if "l" in sides else ""))
    piece("right", c, S, R(0, 0, c, S, fill, fill_op) + (R(c - lw, 0, lw, S, L) if "r" in sides else ""))
    # углы
    def corner(name, cut, at):
        if cut and at == "tl":
            body = P([(cut, 0), (c, 0), (c, c), (0, c), (0, cut)], fill, fill_op)
            if L: body += (R(cut, 0, c - cut, lw, L) + R(0, cut, lw, c - cut, L) +
                           f'<line x1="0" y1="{cut + 0.35}" x2="{cut + 0.35}" y2="0" stroke="{L}" stroke-width="{lw}"/>')
        elif cut and at == "br":
            body = P([(0, 0), (c, 0), (c, c - cut), (c - cut, c), (0, c)], fill, fill_op)
            if L: body += (R(0, c - lw, c - cut, lw, L) + R(c - lw, 0, lw, c - cut, L) +
                           f'<line x1="{c}" y1="{c - cut - 0.35}" x2="{c - cut - 0.35}" y2="{c}" stroke="{L}" stroke-width="{lw}"/>')
        else:
            body = R(0, 0, c, c, fill, fill_op)
            if L:
                if at[0] == "t" and "t" in sides: body += R(0, 0, c, lw, L)
                if at[0] == "b" and "b" in sides: body += R(0, c - lw, c, lw, L)
                if at[1] == "l" and "l" in sides: body += R(0, 0, lw, c, L)
                if at[1] == "r" and "r" in sides: body += R(c - lw, 0, lw, c, L)
        if bb and at[0] == "b":
            if cut and at == "br": body += P([(0, c - bb[1]), (c - cut + 0, c - bb[1]), (c - cut + 0, c), (0, c)], bb[0])
            else: body += R(0, c - bb[1], c, bb[1], bb[0])
        piece(name, c, c, body)
    corner("topleft", cut_tl, "tl"); corner("topright", 0, "tr")
    corner("bottomleft", 0, "bl"); corner("bottomright", cut_br, "br")
    if margins:
        t, l, r, b = margins
        d.hint(p + "hint-top-margin", 1, t); d.hint(p + "hint-left-margin", l, 1)
        d.hint(p + "hint-right-margin", r, 1); d.hint(p + "hint-bottom-margin", 1, b)
    d.newrow()

def shadows(d, alpha, s=14, sb=20):
    """Тень для диалогов и подсказок: элементы shadow-* + shadow-hint-*-margin."""
    st = [(0, alpha), (0.4, alpha * 0.4), (0.75, alpha * 0.1), (1, 0)]
    d.el("shadow-top", 16, s, R(0, 0, 16, s, d.grad("linearGradient", [(0, 0), (1, alpha * 0.45)], x1=0, y1=0, x2=0, y2=1)))
    d.el("shadow-bottom", 16, sb, R(0, 0, 16, sb, d.grad("linearGradient", st, x1=0, y1=0, x2=0, y2=1)))
    d.el("shadow-left", s, 16, R(0, 0, s, 16, d.grad("linearGradient", [(1 - o, a) for o, a in reversed(st)], x1=0, y1=0, x2=1, y2=0)))
    d.el("shadow-right", s, 16, R(0, 0, s, 16, d.grad("linearGradient", st, x1=0, y1=0, x2=1, y2=0)))
    for name, w, h, cx, cy, r in (("shadow-topleft", s, s, s, s, s), ("shadow-topright", s, s, 0, s, s),
                                  ("shadow-bottomleft", s, sb, s, 0, sb), ("shadow-bottomright", s, sb, 0, 0, sb)):
        top = name.startswith("shadow-top")
        stops = [(0, alpha * (0.45 if top else 1)), (0.5, alpha * (0.12 if top else 0.25)), (1, 0)]
        d.el(name, w, h, R(0, 0, w, h, d.grad("radialGradient", stops, cx=cx, cy=cy, r=r, gradientUnits="userSpaceOnUse")))
    d.hint("shadow-hint-top-margin", 1, s - 6); d.hint("shadow-hint-bottom-margin", 1, sb - 4)
    d.hint("shadow-hint-left-margin", s - 4, 1); d.hint("shadow-hint-right-margin", s - 4, 1)
    d.newrow()

# ---------------------------------------------------------------- отдельные файлы
def dialog_svg(t, tooltip=False):
    d = Doc()
    fill = t["tip_bg"] if tooltip else t["bg"]
    line = dialog_line(t, tooltip)
    c = 10
    frame(d, "", c, fill, line, cut_tl=7, cut_br=7, margins=(8, 10, 10, 8) if tooltip else (10, 10, 10, 10),
          marks=[("topright", c - 9, 0, 9, 3, t["acc"])])
    shadows(d, t["shadow"])
    return d.svg()

def panel_svg(t):
    """Панель: обводка 1 px, жёлтая метка на углу, обращённом к рабочему столу. Разные префиксы — для
    положения панели; рёбра у края экрана Plasma не рисует, у плавающей панели видны все."""
    d = Doc(); c = 24; A = t["acc"]
    marks = {"": [("topleft", 0, 0, 24, 3, A)], "south": [("topleft", 0, 0, 24, 3, A)],
             "north": [("bottomleft", 0, c - 3, 24, 3, A)], "west": [("topright", c - 3, 0, 3, 24, A)],
             "east": [("topleft", 0, 0, 3, 24, A)]}
    for pre, mk in marks.items():
        frame(d, pre, c, t["panel"], t["panel_line"], marks=mk, margins=(4, 6, 6, 4))
    return d.svg()

def background_svg(t):
    d = Doc(); c = 10
    frame(d, "", c, t["bg"], t["line"], cut_tl=7, cut_br=7, margins=(10, 10, 10, 10),
          marks=[("topright", c - 9, 0, 9, 3, t["acc"])])
    shadows(d, t["shadow"] * 0.7)
    return d.svg()

def tasks_svg(t):
    d = Doc(); c = 4
    # запущенная задача (normal) — серая полоса снизу, свёрнутая — бледная, активная — жёлтая;
    # закреплённый, но не запущенный значок рисуется без рамки (у Plasma для него нет префикса)
    for pre, fill, op, bar in (("normal", None, 1, (t["sub"], 2)), ("hover", t["hover"], 1, (t["sub"], 2)),
                               ("focus", t["bg2"] if not t["dark"] else t["hover"], 1, (t["acc"], 3)),
                               ("attention", t["acc"], 0.30, (t["acc"], 3)), ("minimized", None, 1, (t["line"] if not t["dark"] else "#55565A", 2))):
        frame(d, pre, c, fill if fill else "#000", None, fill_op=op if fill else 0, bottom_bar=bar, margins=(3, 6, 6, 3), gap=2)   # 2+2 px между кнопками задач
    # Несколько окон у приложения: Plasma рисует элемент group-expander-<край> у кнопки сгруппированной задачи.
    # Две метки цветом текста; со стороны края панели оставлено поле под полосу состояния (до 3 px).
    fg = t["fg"]
    d.el("group-expander-bottom", 12, 7, R(1, 0, 4, 3, fg) + R(7, 0, 4, 3, fg))
    d.el("group-expander-top", 12, 7, R(1, 4, 4, 3, fg) + R(7, 4, 4, 3, fg))
    d.el("group-expander-left", 7, 12, R(4, 1, 3, 4, fg) + R(4, 7, 3, 4, fg))
    d.el("group-expander-right", 7, 12, R(0, 1, 3, 4, fg) + R(0, 7, 3, 4, fg))
    d.newrow()
    return d.svg()

def button_svg(t):
    d = Doc(); c = 6; dk = t["dark"]
    bfill = t["bg2"]; bline = t["line"] if not dk else "#45464C"
    frame(d, "normal", c, bfill, bline, cut_br=4, margins=(5, 8, 8, 5))
    # hover и focus Plasma рисует ЗА пределами кнопки на величину их отступов (задумано под «свечение»).
    # Чтобы кнопка не «увеличивалась» при наведении, отступы у них 1 px, а этот 1 px — прозрачное кольцо:
    # видимая рамка совпадает с краем кнопки.
    frame(d, "hover", c, bfill, t["acc_dk"] if not dk else t["acc"], cut_br=4, margins=(1, 1, 1, 1), ring=1,
          marks=[("topleft", 0, 0, 6, 2, t["acc"])])
    # нажатая/включённая кнопка: в светлой теме — жёлтая заливка (текст тёмный), в тёмной — тёмная плашка
    # с жёлтой рамкой и полосой (текст в тёмной схеме светлый: на жёлтом его было бы не прочитать)
    if dk:
        frame(d, "pressed", c, t["hover"], t["acc"], cut_br=4, bottom_bar=(t["acc"], 3), margins=(5, 8, 8, 5))
    else:
        frame(d, "pressed", c, t["acc"], t["acc_dk"], cut_br=4, margins=(5, 8, 8, 5))
    frame(d, "focus", c, "#000", t["acc"], lw=2, fill_op=0, cut_br=4, margins=(1, 1, 1, 1), ring=1)
    frame(d, "shadow", c, "#000", None, fill_op=0)
    # плоские кнопки (панель, заголовки виджетов)
    frame(d, "toolbutton-hover", c, t["hover"], None, bottom_bar=(t["acc"], 2), margins=(4, 6, 6, 4))
    if dk: frame(d, "toolbutton-pressed", c, t["hover"], None, bottom_bar=(t["acc"], 3), margins=(4, 6, 6, 4))
    else:  frame(d, "toolbutton-pressed", c, t["acc"], None, fill_op=0.55, margins=(4, 6, 6, 4))
    frame(d, "toolbutton-focus", c, "#000", t["acc"], lw=2, fill_op=0, margins=(1, 1, 1, 1), ring=1)
    return d.svg()

def lineedit_svg(t):
    d = Doc(); c = 6
    frame(d, "base", c, t["view"], t["line"], margins=(5, 7, 7, 5))
    # hover/focus Plasma рисует снаружи поля на величину их отступов (без подсказок — размер угла, 6 px):
    # рамка отходила от поля. Отступ 1 px + прозрачное кольцо 1 px — рамка ложится точно по краю поля.
    frame(d, "hover", c, "#000", t["acc_dk"] if not t["dark"] else t["sub"], fill_op=0, margins=(1, 1, 1, 1), ring=1)
    frame(d, "focus", c, "#000", t["acc"] if t["dark"] else t["acc_dk"], fill_op=0, bottom_bar=(t["acc"], 2),
          margins=(1, 1, 1, 1), ring=1)
    return d.svg()

def viewitem_svg(t):
    d = Doc(); c = 6; A = t["acc"]
    frame(d, "hover", c, t["hover"], None, marks=[("left", 0, 0, 3, 16, t["acc_dk"])] + [("topleft", 0, 0, 3, c, t["acc_dk"]), ("bottomleft", 0, 0, 3, c, t["acc_dk"])],
          margins=(4, 8, 6, 4))
    frame(d, "selected", c, A, None, fill_op=0.32, marks=[("left", 0, 0, 3, 16, A), ("topleft", 0, 0, 3, c, A), ("bottomleft", 0, 0, 3, c, A)],
          margins=(4, 8, 6, 4))
    frame(d, "selected+hover", c, A, None, fill_op=0.45, marks=[("left", 0, 0, 3, 16, A), ("topleft", 0, 0, 3, c, A), ("bottomleft", 0, 0, 3, c, A)],
          margins=(4, 8, 6, 4))
    return d.svg()

def frame_file_svg(t):
    d = Doc(); c = 6
    frame(d, "plain", c, "#000", t["line"], fill_op=0, margins=(4, 4, 4, 4))
    frame(d, "raised", c, t["bg2"], t["line"], cut_br=4, margins=(4, 4, 4, 4))
    frame(d, "sunken", c, t["view"], t["line"], margins=(4, 4, 4, 4))
    return d.svg()

def dialog_line(t, tooltip=False):
    return t["tip_line"] if tooltip else t["line_strong"] if not t["dark"] else t["line"]

def heading_svg(t):
    """Шапка и подвал всплывающих окон (PlasmoidHeading).
    Одни апплеты растягивают шапку на отступы диалога (Bluetooth, сети), и она перекрывает его рамку,
    другие — нет (календарь часов: leftInset/rightInset = 0), и шапка стоит внутри окна. Поэтому своей
    рамки у шапки нет: по внешнему краю (верх, бока) — прозрачная полоса 1 px и срез угла чуть больше, чем
    у диалога. Растянутая шапка показывает сквозь них рамку, срез и жёлтую метку самого диалога,
    нерастянутая — просто плашка без двойной рамки и второй метки."""
    # Фон — цвет самого диалога: шапка, не растянутая на поля (календарь часов растягивает её только вверх),
    # оставляла по бокам полосы другого оттенка. Шапку отделяет линия-разделитель.
    # Фон шапки прозрачный: под ней и так фон диалога, а сквозь прозрачную шапку целиком видны рамка, срез
    # угла и метка окна — никаких краёв шапки ни при растянутой, ни при вставленной внутрь шапке.
    d = Doc(); c = 10; S = 16; F = "none"; L = t["line"]; A = t["acc"]
    def pieces(pre, edge_top):
        p = pre + "-"
        # edge_top: внешний край сверху (шапка) или снизу (подвал); разделитель — с противоположной стороны
        y0, y1 = (1, c) if edge_top else (0, c - 1)          # заливка по вертикали в угловых/верх-низ элементах
        d.el(p + "center", S, S, R(0, 0, S, S, F))
        d.el(p + "left", c, S, R(1, 0, c - 1, S, F))
        d.el(p + "right", c, S, R(0, 0, c - 1, S, F))
        outer = "top" if edge_top else "bottom"; inner = "bottom" if edge_top else "top"
        sep_y = c - 1 if edge_top else 0
        d.el(p + outer, S, c, R(0, y0, S, y1 - y0, F))
        d.el(p + inner, S, c, R(0, 0, S, c, F) + R(0, sep_y, S, 1, L))
        k = 8                                                 # срез угла (у диалога 7)
        if edge_top:
            d.el(p + "topleft", c, c, P([(k, 1), (c, 1), (c, c), (1, c), (1, k)], F))
            # под жёлтой меткой диалога (9×3 в углу) — прозрачная выемка: у растянутой шапки видна метка
            # диалога, у шапки внутри окна — маленький вырез вместо второй метки
            d.el(p + "topright", c, c, R(0, 3, c - 1, c - 3, F) + R(0, 1, c - 9, 2, F))
            d.el(p + "bottomleft", c, c, R(1, 0, c - 1, c, F) + R(1, sep_y, c - 1, 1, L))
            d.el(p + "bottomright", c, c, R(0, 0, c - 1, c, F) + R(0, sep_y, c - 1, 1, L))
        else:
            d.el(p + "topleft", c, c, R(1, 0, c - 1, c, F) + R(1, sep_y, c - 1, 1, L))
            d.el(p + "topright", c, c, R(0, 0, c - 1, c, F) + R(0, sep_y, c - 1, 1, L))
            d.el(p + "bottomleft", c, c, R(1, 0, c - 1, c - 1, F))
            d.el(p + "bottomright", c, c, P([(0, 0), (c - 1, 0), (c - 1, c - k), (c - k, c - 1), (0, c - 1)], F))
        d.hint(p + "hint-top-margin", 1, 6); d.hint(p + "hint-left-margin", 8, 1)
        d.hint(p + "hint-right-margin", 8, 1); d.hint(p + "hint-bottom-margin", 1, 6)
        d.newrow()
    pieces("header", True)
    pieces("footer", False)
    return d.svg()

def tabbar_svg(t):
    """Активная вкладка; её же использует панель как подсветку раскрытого апплета/значка трея.
    Системный трей растягивает этот элемент шире самого значка, поэтому видимая плашка отступает
    от краёв вдоль панели на INS px прозрачного поля — иначе она заходит на соседние значки.
    Подсветку трея и кнопок апплетов (меню приложений и т. п.) тема различить не может: это один элемент,
    поэтому INS — компромисс: в трее плашка не достаёт до соседних значков, у кнопки меню — почти во всю ширину."""
    # Плашка полупрозрачная (цвет текста поверх панели ≈ цвет hover): некоторые апплеты, например
    # «Показать рабочий стол», рисуют эту подсветку ПОВЕРХ своего значка — непрозрачная плашка его закрывала.
    d = Doc(); A = t["acc"]; S = 16; INS = 3; c = INS + 2; BAR = 3
    FOP = 0.13 if t["dark"] else 0.07
    for side in ("north", "south", "west", "east"):
        p = f"{side}-active-tab-"
        horiz = side in ("north", "south")              # панель горизонтальная → поля слева/справа
        def piece(name, w, h, fx, fy, fw, fh, bar):
            body = R(fx, fy, fw, fh, t["fg"], FOP)
            if bar: body += R(*bar, A)
            d.el(p + name, w, h, body)
        # полоса — у края панели: south (панель снизу) → сверху плашки, north → снизу, west → справа, east → слева
        for name, w, h in (("center", S, S), ("top", S, c), ("bottom", S, c), ("left", c, S), ("right", c, S),
                           ("topleft", c, c), ("topright", c, c), ("bottomleft", c, c), ("bottomright", c, c)):
            # видимая область внутри элемента
            fx, fy, fw, fh = 0, 0, w, h
            if horiz:
                if "left" in name: fx, fw = INS, w - INS
                if "right" in name: fw = w - INS
            else:
                if "top" in name: fy, fh = INS, h - INS
                if "bottom" in name: fh = h - INS
            bar = None
            if side == "south" and name in ("top", "topleft", "topright"): bar = (fx, 0, fw, BAR)
            if side == "north" and name in ("bottom", "bottomleft", "bottomright"): bar = (fx, h - BAR, fw, BAR)
            if side == "west" and name in ("right", "topright", "bottomright"): bar = (w - BAR, fy, BAR, fh)
            if side == "east" and name in ("left", "topleft", "bottomleft"): bar = (0, fy, BAR, fh)
            piece(name, w, h, fx, fy, fw, fh, bar)
        d.hint(p + "hint-top-margin", 1, 4); d.hint(p + "hint-bottom-margin", 1, 4)
        d.hint(p + "hint-left-margin", INS + 4 if horiz else 8, 1); d.hint(p + "hint-right-margin", INS + 4 if horiz else 8, 1)
        d.newrow()
    return d.svg()

def scrollbar_svg(t):
    d = Doc(); c = 2
    frame(d, "slider", c, t["sub"], None, fill_op=0.75)
    frame(d, "mouseover-slider", c, t["acc_dk"] if not t["dark"] else t["acc"], None)
    frame(d, "sunken-slider", c, t["acc"], None)
    frame(d, "background-vertical", c, "#000", None, fill_op=0)
    frame(d, "background-horizontal", c, "#000", None, fill_op=0)
    d.hint("hint-scrollbar-size", 8, 8)
    return d.svg()

def slider_svg(t):
    d = Doc(); c = 2
    frame(d, "groove", c, t["line"] if not t["dark"] else "#45464C", None)
    frame(d, "groove-highlight", c, t["acc"] if t["dark"] else t["acc_dk"], None)
    S = 16; cut = 5
    shape = [(0, 0), (S, 0), (S, S - cut), (S - cut, S), (0, S)]
    edge = t["fg"]
    def handle(fill, stroke, w=1.2):
        return (f'<polygon points="{" ".join(f"{x},{y}" for x, y in shape)}" fill="{fill}"/>'
                f'<polygon points="{" ".join(f"{x + 0.6},{y + 0.6}" if (x, y) == (0, 0) else f"{min(x, S - 0.6)},{min(y, S - 0.6)}" for x, y in shape)}" '
                f'fill="none" stroke="{stroke}" stroke-width="{w}"/>')
    for o in ("horizontal", "vertical"):
        d.el(f"{o}-slider-handle", S, S, handle(t["view"], edge))
        d.el(f"{o}-slider-hover", S, S, handle(t["view"], t["acc_dk"] if not t["dark"] else t["acc"], 2))
        d.el(f"{o}-slider-focus", S, S, handle(t["acc"], t["acc_dk"], 1.4))
        d.el(f"{o}-slider-shadow", S, S, "")
    d.newrow()
    return d.svg()

def progress_svg(t, names):
    d = Doc(); c = 2
    frame(d, names[0], c, t["line"] if not t["dark"] else "#2E2F33", None)
    frame(d, names[1], c, t["acc"], None)
    if names[0] == "bar-inactive":
        d.hint("hint-bar-stretch", 1, 1)
    return d.svg()

def line_svg(t):
    d = Doc()
    d.el("horizontal-line", 32, 1, R(0, 0, 32, 1, t["line"]))
    d.el("vertical-line", 1, 32, R(0, 0, 1, 32, t["line"]))
    return d.svg()

# ---------------------------------------------------------------- сборка темы
def build(tid, t):
    base = os.path.join(DATA, "plasma", "desktoptheme", tid)
    if os.path.isdir(base): shutil.rmtree(base)
    def w(rel, s):
        p = os.path.join(base, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(s)
    dlg = dialog_svg(t)
    for rel in ("dialogs/background.svg", "opaque/dialogs/background.svg", "translucent/dialogs/background.svg"):
        w(rel, dlg)
    w("widgets/tooltip.svg", dialog_svg(t, tooltip=True))
    w("opaque/widgets/tooltip.svg", dialog_svg(t, tooltip=True))
    pnl = panel_svg(t)
    for rel in ("widgets/panel-background.svg", "opaque/widgets/panel-background.svg", "translucent/widgets/panel-background.svg"):
        w(rel, pnl)
    w("widgets/background.svg", background_svg(t)); w("translucent/widgets/background.svg", background_svg(t))
    w("widgets/tasks.svg", tasks_svg(t))
    w("widgets/button.svg", button_svg(t))
    w("widgets/lineedit.svg", lineedit_svg(t))
    w("widgets/viewitem.svg", viewitem_svg(t))
    w("widgets/frame.svg", frame_file_svg(t))
    w("widgets/plasmoidheading.svg", heading_svg(t))
    w("widgets/tabbar.svg", tabbar_svg(t))
    w("widgets/scrollbar.svg", scrollbar_svg(t))
    w("widgets/slider.svg", slider_svg(t))
    w("widgets/progressbar.svg", progress_svg(t, ("background", "bar")))
    w("widgets/bar_meter_horizontal.svg", progress_svg(t, ("bar-inactive", "bar-active")))
    w("widgets/line.svg", line_svg(t))
    colors = open(os.path.join(DATA, "color-schemes", t["scheme"] + ".colors")).read()
    if t.get("tooltip_colors"):          # переопределить цвета подсказок только в Plasma-теме
        import re
        def fix(m):
            block = m.group(0)
            for k, v in t["tooltip_colors"].items():
                block = re.sub(rf"(?m)^{k}=.*$", f"{k}={v}", block)
            return block
        colors = re.sub(r"(?ms)^\[Colors:Tooltip\].*?(?=^\[|\Z)", fix, colors)
    w("colors", colors)
    w("plasmarc", "[ContrastEffect]\nenabled=false\n\n[BlurBehindEffect]\nenabled=false\n\n[AdaptiveTransparency]\nenabled=false\n")
    w("metadata.json", f'''{{
  "KPackageStructure": "Plasma/Theme",
  "KPlugin": {{
    "Authors": [{{ "Name": "Talos OS" }}],
    "Description": "Cut-corner industrial Plasma theme inspired by Endfield: paper, ink and signal yellow",
    "Id": "{tid}",
    "License": "GPL-3.0+",
    "Name": "{t['name']}",
    "Version": "0.2.5"
  }},
  "X-Plasma-API": "5.0"
}}
''')
    print("plasma theme:", tid)

if __name__ == "__main__":
    for tid, t in THEMES.items():
        build(tid, t)
