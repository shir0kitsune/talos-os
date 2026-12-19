#!/usr/bin/env python3
"""Тёмные темы загрузки Talos OS: GRUB (меню загрузчика) и Plymouth (заставка загрузки и ввод пароля LUKS).
Фон — «чернила» #0A0A0B, текст — «бумага», метки и полосы — жёлтый сигнал (как Night-вариант темы).
→ pkg/data/grub/talos/*  и  pkg/data/plymouth/talos/*   (нужен python-pillow)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from palette import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "pkg", "data")
BG = "#0A0A0B"          # фон загрузки (темнее INK, без «серой засветки» на мониторах)
GRID = "#141517"
LINE = "#26272A"
TEXT = "#E8E8E3"
DIM = "#6E6E6B"

def out(*p):
    path = os.path.join(DATA, *p); os.makedirs(os.path.dirname(path), exist_ok=True); return path

def font(sz, bold=False):
    for f in ((["/usr/share/fonts/TTF/JetBrainsMono-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]) if bold else
              (["/usr/share/fonts/TTF/JetBrainsMono-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"])):
        try: return ImageFont.truetype(f, int(sz))
        except Exception: pass
    return ImageFont.load_default()

def draw_logo(d, cx, cy, r, fg, accent):
    pts = [(cx - r, cy - r * 0.55), (cx - r * 0.55, cy - r), (cx + r, cy - r), (cx + r, cy + r * 0.55),
           (cx + r * 0.55, cy + r), (cx - r, cy + r)]
    d.polygon(pts, outline=fg, width=max(2, int(r * 0.07)))
    w = r * 0.28
    d.rectangle([cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy - r * 0.6 + w], fill=fg)
    d.rectangle([cx - w / 2, cy - r * 0.6, cx + w / 2, cy + r * 0.6], fill=fg)
    d.rectangle([cx + r * 0.1, cy + r * 0.3, cx + r * 0.6, cy + r * 0.6], fill=accent)

def hazard(d, W, H, bh, sw):
    y0 = H - bh
    d.rectangle([0, y0, W, H], fill=rgb(INK))
    for x in range(-bh, W, sw * 2):
        d.polygon([(x, H), (x + sw, H), (x + sw + bh, y0), (x + bh, y0)], fill=rgb(YELLOW))

# ================================================================ GRUB
def grub():
    SS = 2; W, H = 1920 * SS, 1080 * SS; s = SS
    im = Image.new("RGB", (W, H), rgb(BG)); d = ImageDraw.Draw(im)
    step = 40 * s
    for x in range(0, W, step): d.line([(x, 0), (x, H)], fill=rgb(GRID), width=s)
    for y in range(0, H, step): d.line([(0, y), (W, y)], fill=rgb(GRID), width=s)
    d.rectangle([0, 0, 10 * s, H], fill=rgb(YELLOW))                         # планка слева
    # шапка: логотип и название (меню GRUB рисуется ниже, на 28 %)
    draw_logo(d, 230 * s + 40 * s, 120 * s, 40 * s, rgb(TEXT), rgb(YELLOW))
    d.text((340 * s, 86 * s), "TALOS OS", font=font(40 * s, True), fill=rgb(TEXT))
    d.text((342 * s, 136 * s), "ENDFIELD INDUSTRIES  //  BOOT SELECTOR", font=font(14 * s), fill=rgb(DIM))
    # рамка-подложка меню (совпадает с boot_menu: left 12 %, top 28 %, width 40 %, height 46 %)
    x0, y0, x1, y1 = int(W * 0.12) - 16 * s, int(H * 0.28) - 16 * s, int(W * 0.52) + 16 * s, int(H * 0.74) + 16 * s
    c = 14 * s
    d.polygon([(x0 + c, y0), (x1, y0), (x1, y1 - c), (x1 - c, y1), (x0, y1), (x0, y0 + c)], fill=rgb("#111214"), outline=rgb(LINE))
    d.rectangle([x1 - 40 * s, y0, x1, y0 + 4 * s], fill=rgb(YELLOW))
    # справа — справка по клавишам
    hx = int(W * 0.60)
    d.text((hx, int(H * 0.30)), "CONTROLS", font=font(14 * s, True), fill=rgb(TEXT))
    for i, (k, t) in enumerate((("↑ ↓", "выбор"), ("Enter", "загрузить"), ("E", "изменить параметры"), ("C", "командная строка"))):
        y = int(H * 0.30) + (34 + i * 28) * s
        d.text((hx, y), k, font=font(13 * s, True), fill=rgb(YELLOW))
        d.text((hx + 90 * s, y), t, font=font(13 * s), fill=rgb(DIM))
    d.text((W - 300 * s, H - 70 * s), "NODE // TALOS-OS 0.2.5", font=font(12 * s), fill=rgb(DIM))
    hazard(d, W, H, 22 * s, 22 * s)
    im.resize((1920, 1080), Image.LANCZOS).save(out("grub/talos/background.png"))
    Image.new("RGBA", (8, 8), rgb(YELLOW) + (255,)).save(out("grub/talos/select_c.png"))
    open(out("grub/talos/theme.txt"), "w").write(f"""# Talos OS GRUB theme (тёмная, генерирует tools/gen_boot.py)
title-text: ""
desktop-image: "background.png"
desktop-color: "{BG}"
terminal-font: "Unifont Regular 16"

+ boot_menu {{
    left = 12%
    top = 28%
    width = 40%
    height = 46%
    item_font = "Unifont Regular 16"
    item_color = "{TEXT}"
    selected_item_font = "Unifont Regular 16"
    selected_item_color = "{INK}"
    item_height = 34
    item_padding = 10
    item_spacing = 6
    selected_item_pixmap_style = "select_*.png"
    icon_width = 0
    icon_height = 0
    scrollbar = false
}}

+ label {{
    left = 12%
    top = 22%
    width = 40%
    height = 30
    text = "SELECT BOOT TARGET"
    font = "Unifont Regular 16"
    color = "{DIM}"
}}

+ progress_bar {{
    id = "__timeout__"
    left = 12%
    top = 80%
    width = 40%
    height = 6
    show_text = false
    fg_color = "{YELLOW}"
    bg_color = "{LINE}"
    border_color = "{LINE}"
}}

+ label {{
    left = 12%
    top = 83%
    width = 40%
    height = 20
    id = "__timeout__"
    text = "AUTO-BOOT IN %d s"
    font = "Unifont Regular 16"
    color = "{DIM}"
}}
""")

# ================================================================ Plymouth
def plymouth():
    size = 256
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    draw_logo(d, size, size, size * 0.84, rgb(TEXT), rgb(YELLOW))
    im.resize((size, size), Image.LANCZOS).save(out("plymouth/talos/logo.png"))
    Image.new("RGBA", (420, 6), rgb(LINE) + (255,)).save(out("plymouth/talos/bar-bg.png"))
    Image.new("RGBA", (420, 6), rgb(YELLOW) + (255,)).save(out("plymouth/talos/bar-fill.png"))
    Image.new("RGBA", (8, 8), rgb(INK) + (255,)).save(out("plymouth/talos/ink.png"))
    # полоса «осторожно» внизу — готовой картинкой (в скрипте Plymouth косые полосы не нарисовать)
    tile = Image.new("RGB", (52, 26), rgb(INK)); td = ImageDraw.Draw(tile)
    for x in (-26, 26):
        td.polygon([(x, 26), (x + 26, 26), (x + 52, 0), (x + 26, 0)], fill=rgb(YELLOW))
    tile.save(out("plymouth/talos/hazard.png"))
    r, g, b = (c / 255 for c in rgb(BG)); tr, tg, tb = (c / 255 for c in rgb(TEXT)); dr, dg, db = (c / 255 for c in rgb(DIM))
    open(out("plymouth/talos/talos.script"), "w").write(f"""# Talos OS boot splash (тёмная, генерирует tools/gen_boot.py)
Window.SetBackgroundTopColor({r:.3f}, {g:.3f}, {b:.3f});
Window.SetBackgroundBottomColor({r:.3f}, {g:.3f}, {b:.3f});

sw = Window.GetWidth();
sh = Window.GetHeight();

logo.image  = Image("logo.png");
logo.sprite = Sprite(logo.image);
logo.sprite.SetX(sw / 2 - logo.image.GetWidth() / 2);
logo.sprite.SetY(sh / 2 - logo.image.GetHeight() / 2 - 60);

title.image  = Image.Text("TALOS OS  //  ENDFIELD INDUSTRIES", {tr:.3f}, {tg:.3f}, {tb:.3f}, 1, "Monospace Bold 14");
title.sprite = Sprite(title.image);
title.sprite.SetX(sw / 2 - title.image.GetWidth() / 2);
title.sprite.SetY(sh / 2 + 90);

bg.image  = Image("bar-bg.png");
bg.sprite = Sprite(bg.image);
bg.sprite.SetX(sw / 2 - bg.image.GetWidth() / 2);
bg.sprite.SetY(sh / 2 + 140);

fill.src = Image("bar-fill.png");
fill.sprite = Sprite();
fill.sprite.SetX(sw / 2 - fill.src.GetWidth() / 2);
fill.sprite.SetY(sh / 2 + 140);

# полоса «осторожно» внизу: плитка повторяется по ширине экрана
haz.tile = Image("hazard.png");
haz.n = Math.Int(sw / haz.tile.GetWidth()) + 2;
for (i = 0; i < haz.n; i++) {{
    hazs[i] = Sprite(haz.tile);
    hazs[i].SetX(i * haz.tile.GetWidth());
    hazs[i].SetY(sh - haz.tile.GetHeight());
}}

fun progress_callback(duration, progress) {{
    w = Math.Int(fill.src.GetWidth() * progress);
    if (w < 1) w = 1;
    fill.sprite.SetImage(fill.src.Scale(w, fill.src.GetHeight()));
}}
Plymouth.SetBootProgressFunction(progress_callback);

# Запрос пароля шифрования диска (LUKS)
prompt.sprite = Sprite();
bullets.sprite = Sprite();
fun display_password_callback(prompt_text, bullet_count) {{
    p = Image.Text("ACCESS KEY REQUIRED", 1.0, 0.902, 0.0, 1, "Monospace Bold 14");
    prompt.sprite.SetImage(p);
    prompt.sprite.SetX(sw / 2 - p.GetWidth() / 2);
    prompt.sprite.SetY(sh / 2 + 180);
    prompt.sprite.SetOpacity(1);
    s = "";
    for (i = 0; i < bullet_count; i++) s += "■ ";
    b = Image.Text(s + "_", {tr:.3f}, {tg:.3f}, {tb:.3f}, 1, "Monospace 14");
    bullets.sprite.SetImage(b);
    bullets.sprite.SetX(sw / 2 - b.GetWidth() / 2);
    bullets.sprite.SetY(sh / 2 + 215);
    bullets.sprite.SetOpacity(1);
}}
Plymouth.SetDisplayPasswordFunction(display_password_callback);

fun display_normal_callback() {{
    prompt.sprite.SetOpacity(0);
    bullets.sprite.SetOpacity(0);
}}
Plymouth.SetDisplayNormalFunction(display_normal_callback);

# сообщения (например, о проверке диска) — приглушённым текстом внизу
msg.sprite = Sprite();
fun message_callback(text) {{
    m = Image.Text(text, {dr:.3f}, {dg:.3f}, {db:.3f}, 1, "Monospace 11");
    msg.sprite.SetImage(m);
    msg.sprite.SetX(sw / 2 - m.GetWidth() / 2);
    msg.sprite.SetY(sh - 70);
}}
Plymouth.SetMessageFunction(message_callback);
""")
    print("plymouth OK")

if __name__ == "__main__":
    grub(); plymouth(); print("grub OK")
