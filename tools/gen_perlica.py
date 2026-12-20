#!/usr/bin/env python3
"""Day/Night Perlica resources. Reuse Talos' SVG geometry and all KDE icon aliases."""
import json
import re
from pathlib import Path
import gen_icons as icons
from gen_kde_apps import install as install_kde
import gen_aurorae as windows
import gen_plasmatheme as plasma
from palette import kde

DATA = Path(__file__).resolve().parents[1] / "pkg/data"
IRIS = "#5745BB"
LILAC = "#C2A6FF"
GRAPHITE = "#20202F"

def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")

def paint(s):
    # Shared neutral ramp. Retain the meaning of ANSI colours and warnings.
    colors = {"0A0A0B":"14141E", "0F0F10":"20202F", "1B1C1E":"1D1D2C", "26272A":"2C2B40",
              "F6F6F2":"FCFCFF", "EDEDE8":"F1F1F8", "E2E2DC":"E2E2EF", "E8E8E3":"F1F0FC",
              "5E5E5A":"53556C", "8F8F8B":"B4B5CB", "FFE600":"C2A6FF", "F2D800":"A68AEF",
              "EBD400":"C8BCFF", "DEC400":"BDA4FF", "B8A600":"9383EB", "8F8100":"5745BB",
              "6B6100":"44378F", "3A3A2A":"393255", "2F689D":"4634A6", "5693CC":"ADC2FF"}
    for src, dst in colors.items():
        s = s.replace("=" + kde(src) + "\n", "=" + kde(dst) + "\n")
    return s

def svg(body):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">' + body + '</svg>\n'

def path(d, color):
    return f'<path fill="{color}" d="{d}"/>'

def emblem(ink, accent):
    # Swept Liberi wing: two flight feathers, a split vane and a flash of signal yellow.
    return svg(path("M4 13H60L50 24H23L30 31H18ZM18 29H28L36 37H26Z", ink) +
               path("M30 28H49L37 40H45L22 61L29 45H18Z", accent) +
               path("M6 4H31L37 10H12Z", "#FFCA32"))

def variants(dark):
    suffix = "Dark" if dark else "Light"
    day = "Night" if dark else "Day"
    name = "Perlica" + suffix
    original = "Endfield" + suffix
    theme = "talos-perlica" + ("-dark" if dark else "")
    iconid = "Talos-Perlica" + ("-Dark" if dark else "")
    ink = "#F1F0FC" if dark else GRAPHITE
    accent = LILAC if dark else IRIS
    scheme = DATA / "color-schemes"
    content = paint((scheme / (original + ".colors")).read_text())
    content = content.replace(original, name).replace("Endfield ", "Perlica ")
    if not dark:
        head = content.split("[Colors:Header]")[1].split("[Colors:Selection]")[0]
        content = content.replace(head, head.replace("147,131,235", "70,52,166").replace("133,133,128", "83,85,108"))
    put(scheme / (name + ".colors"), content)
    if not dark:
        put(DATA / "plasma/look-and-feel/org.talos.perlica.desktop/contents/colors", content)

    base = plasma.THEMES[theme.replace("perlica", "endfield")]
    t = dict(base, name=f"Talos · Perlica ({day})", scheme=name, acc=LILAC, acc_dk="#8565DA", fg=ink)
    if dark:
        t.update(bg="#1D1D2C", bg2="#2C2B40", view=GRAPHITE, line="#474761", line_strong="#696B8A",
                 sub="#B4B5CB", hover="#3B3657", tip_bg="#2C2B40", tip_line="#474761",
                 panel="#14141E", panel_line="#3E3D53")
    else:
        t.update(bg="#F1F1F8", bg2="#E2E2EF", view="#FCFCFF", line="#C3C4DA", line_strong=GRAPHITE,
                 sub="#53556C", hover="#E2E2EF", tip_bg="#FCFCFF", tip_line=GRAPHITE, panel="#F1F1F8",
                 panel_line="#C3C4DA", tooltip_colors=dict(BackgroundNormal="252,252,255",
                 BackgroundAlternate="241,241,248", ForegroundNormal="32,32,47", ForegroundInactive="83,85,108"))
    plasma.build(theme, t)
    # Endfield safety mark at the edge of each panel, separate from the selection color.
    for bg in (DATA / "plasma/desktoptheme" / theme).rglob("panel-background.svg"):
        put(bg, bg.read_text().replace(LILAC, "#FFD448"))
    meta = DATA / "plasma/desktoptheme" / theme / "metadata.json"
    info = json.loads(meta.read_text())
    info["KPlugin"].update(Description="Perlica · Pearl, graphite and electric violet", Version="0.3.3")
    put(meta, json.dumps(info, indent=2, ensure_ascii=False) + "\n")

    dec = "TalosPerlica" + ("Dark" if dark else "")
    windows.YELLOW, windows.YELLOW_DK, windows.INK = LILAC, "#9983EC", GRAPHITE
    v = dict(windows.VARIANTS[dec.replace("Perlica", "Endfield")], name=t["name"],
             title_a=t["panel"], title_i=t["bg"] if dark else t["bg2"], text_a=ink, text_i=t["sub"],
             glyph_i=t["sub"], border_i=t["line"], border_a=t["line"])
    windows.write_theme(dec, v)

    kon = DATA / "konsole"
    old = "Dark" if dark else ""
    put(kon / (name + ".colorscheme"), paint((kon / ("Endfield" + old + ".colorscheme")).read_text()).replace("Endfield ", "Perlica "))
    profile = (kon / ("Talos" + old + ".profile")).read_text()
    profile = re.sub(r"ColorScheme=.*", "ColorScheme=" + name, profile)
    profile = re.sub(r"Name=.*", "Name=Perlica " + day, profile)
    profile = paint(profile)
    if not dark:
        profile = profile.replace("CustomCursorColor=194,166,255", "CustomCursorColor=87,69,187")
        profile = profile.replace("CustomCursorTextColor=32,32,47", "CustomCursorTextColor=252,252,255")
    put(kon / (name + ".profile"), profile)

    inherit = "breeze-dark,breeze,hicolor" if dark else "breeze,hicolor"
    icons.build(iconid, ink, accent, inherit, f"Talos · Perlica ({day})")
    root = DATA / "icons" / iconid
    idx = root / "index.theme"
    put(idx, idx.read_text().replace("Outlined industrial icons with a signal-yellow accent", "Perlica · Feather marks and electric violet"))
    def write(ctx, aliases, body):
        for alias in aliases.split():
            put(root / ctx / "scalable" / (alias + ".svg"), body)
    logo = emblem(ink, accent)
    write("apps", "talos-os talos-onboarding start-here-kde-plasma start-here-kde start-here distributor-logo distributor-logo-archlinux", logo)
    put(DATA / "icons/hicolor/scalable/apps/talos-onboarding.svg", emblem(GRAPHITE, IRIS))
    # Folder silhouettes, raised tabs, bright corner and contrasting glyphs.
    folder = path("M4 13 9 8H25L32 15H55L60 20V50L54 56H4Z", ink) + path("M8 16 11 13H23L29 19H8Z", "#FFD448")
    folder += path("M4 23H60V50L54 56H4Z", "#5D54AC" if not dark else "#55499B")
    folder += path("M47 56 60 43V50L54 56Z", "#FFD448")
    flash = path("M33 26H44L34 36H42L23 53 29 41H21Z", "#FCFAFF")
    write("places", "folder folder-root", svg(folder + flash))
    write("mimetypes", "inode-directory", svg(folder + flash))
    write("places", "folder-open", svg(folder + path("M3 32H62L54 56H4Z", IRIS) + flash))
    for aliases, d in {
        "folder-download folder-downloads": "M30 28H34V40L40 34 43 37 32 48 21 37 24 34 30 40Z",
        "folder-documents folder-templates": "M21 31H43V34H21ZM21 38H43V41H21ZM21 45H35V48H21Z",
        "folder-music folder-sound": "M28 34 42 29V44A5 5 0 1 1 39 40V35L31 38V46A5 5 0 1 1 28 42Z",
        "folder-pictures folder-image folder-images": "M17 47 29 32 36 41 41 36 49 47ZM41 27A3 3 0 1 1 40.99 27Z",
        "folder-home user-home": "M18 39 32 27 46 39H42V49H35V41H29V49H22V39Z",
        "folder-video folder-videos": "M26 28 43 39 26 50Z",
        "folder-script folder-code folder-development": "M25 29 28 32 20 39 28 46 25 49 14 39ZM39 29 36 32 44 39 36 46 39 49 50 39Z"
    }.items():
        write("places", aliases, svg(folder + path(d, "#F8F8FF")))
    install_kde(root, True, dark)

if __name__ == "__main__":
    for night in (False, True):
        variants(night)
