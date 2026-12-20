#!/usr/bin/env python3
"""KDE application artwork for both Talos themes. No downloads or build dependencies."""
from pathlib import Path
from math import cos, sin, pi

ICONS = Path(__file__).resolve().parents[1] / "pkg/data/icons"

# Each name is also an SVG alias. Include the desktop IDs as well as Icon= names.
NAMES = {
    "Dolphin": "dolphin org.kde.dolphin system-file-manager",
    "Konsole": "konsole org.kde.konsole utilities-terminal",
    "Kate": "kate org.kde.kate accessories-text-editor",
    "Ark": "ark org.kde.ark utilities-file-archiver",
    "Gwenview": "gwenview org.kde.gwenview image-viewer",
    "Spectacle": "spectacle org.kde.spectacle applets-screenshooter",
    "Okular": "okular org.kde.okular accessories-document-viewer",
    "System Settings": "systemsettings org.kde.systemsettings systemsettings5",
    "Discover": "plasmadiscover org.kde.discover plasma-discover discover",
    "KCalc": "kcalc org.kde.kcalc accessories-calculator",
    "KDE Connect": "kdeconnect org.kde.kdeconnect.app kdeconnect-app org.kde.kdeconnect-settings org.kde.kdeconnect.nonplasma org.kde.kdeconnect.sms kdeconnect-indicator",
    "KWallet": "kwalletmanager kwalletmanager5 kwalletmanager6 org.kde.kwalletmanager org.kde.kwalletmanager5 org.kde.kwalletmanager6",
    "System Monitor": "plasma-systemmonitor org.kde.plasma-systemmonitor utilities-system-monitor ksysguard org.kde.ksysguard",
    "Info Center": "kinfocenter org.kde.kinfocenter hwinfo",
    "KWrite": "kwrite org.kde.kwrite",
    "Elisa": "elisa org.kde.elisa multimedia-audio-player",
    "Kdenlive": "kdenlive org.kde.kdenlive",
    "Krita": "krita org.kde.krita",
    "Filelight": "filelight org.kde.filelight",
    "Partition Manager": "partitionmanager org.kde.partitionmanager",
    "Haruna": "haruna org.kde.haruna multimedia-video-player",
    "KClock": "kclock org.kde.kclock",
    "KHelpCenter": "khelpcenter org.kde.khelpcenter help-browser system-help",
    "KMenuEdit": "kmenuedit org.kde.kmenuedit",
    "KRunner": "krunner org.kde.krunner",
    "KDialog": "kdialog org.kde.kdialog",
    "KMail": "kmail kmail2 org.kde.kmail org.kde.kmail2",
    "KOrganizer": "korganizer org.kde.korganizer",
    "Merkuro": "merkuro merkuro-calendar org.kde.merkuro.calendar org.kde.merkuro kalendar org.kde.kalendar",
    "KDevelop": "kdevelop org.kde.kdevelop",
    "KTorrent": "ktorrent org.kde.ktorrent",
    "Yakuake": "yakuake org.kde.yakuake",
    "NeoChat": "neochat org.kde.neochat",
    "KolourPaint": "kolourpaint org.kde.kolourpaint",
    "KColorChooser": "kcolorchooser org.kde.kcolorchooser",
    "Kamoso": "kamoso org.kde.kamoso",
    "Skanpage": "skanpage org.kde.skanpage",
    "KCharSelect": "kcharselect org.kde.kcharselect",
    "KPatience": "kpat org.kde.kpat",
    "Dragon Player": "dragonplayer org.kde.dragonplayer dragon",
}

def path(d, c):
    return f'<path d="{d}" fill="{c}" fill-rule="evenodd"/>' if d else ""

def disk(x,y,r):
    return f"M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z"

def polar(r, a):
    return f"{32+r*cos(a):.2f} {32+r*sin(a):.2f}"

def gear(teeth):
    points = [polar(r, (i+offset)*2*pi/teeth) for i in range(teeth)
              for offset,r in [(-.45,14),(-.25,14),(-.19,19),(.19,19),(.25,14),(.45,14)]]
    return "M" + "L".join(points) + "Z" + disk(32,32,8)

def dots(xs, ys, size=5):
    return "".join(f"M{x} {y}h{size}v{size}h-{size}Z" for x in xs for y in ys)

# Each pair contains the main silhouette and a separately inked detail.
def glyphs(p):
    return {
      "Dolphin": (("M14 39Q22 26 31 25L29 20Q37 20 40 25Q47 27 51 35L41 31Q31 29 23 37L24 42 17 40 12 43Z",
                   "M16 45Q23 41 30 44T50 42Q45 50 32 48T16 49Z") if p else
                  ("M13 40 24 28 31 26 29 20 38 22 42 26 49 29 52 35 40 32 31 34 24 40 23 44 17 41 12 44Z",
                   "M22 46 32 41 40 43 51 39 45 46 40 48 32 46 25 50Z")),
      "Konsole": (("M16 20H23L34 32 21 45H14L26 32Z","M32 40H49L45 46H28Z") if p else
                  ("M14 21 19 16 35 32 19 48 14 43 25 32Z","M34 40H51V47H34Z")),
      "Kate": (("M13 50 20 36 27 29 35 27 30 25 42 15 52 13 48 26 39 31H45L37 39 24 41Z",
                "M18 45 39 24 25 42 20 50H13Z") if p else
              ("M15 48 20 29 34 20 44 30 35 44ZM25 34A4 4 0 1 0 33 34A4 4 0 1 0 25 34Z",
               "M36 17 42 11 53 22 47 28ZM27 38 17 49 13 49 24 36Z")),
      "Ark": ("M13 16H51V25H13ZM16 28H48V49H16ZM27 28V43H37V28Z",
              "M28 15H36V24H28ZM29 29H35V33H29ZM29 36H35V40H29Z"),
      "Gwenview": ("M12 46 26 25 36 37 42 30 53 46Z",disk(40,19,6)+("M14 50H46L42 53H11Z" if p else "")),
      "Spectacle": ("M14 15H26V20H19V27H14ZM38 15H50V27H45V20H38ZM14 37H19V44H26V49H14ZM45 37H50V49H38V44H45Z",
                    disk(32,32,10)+disk(32,32,4) if p else "M32 20 44 32 32 44 20 32ZM32 28 28 32 32 36 36 32Z"),
      "Okular": ("M11 28Q32 5 53 28Q32 51 11 28ZM24 28A8 8 0 1 0 40 28A8 8 0 1 0 24 28Z",
                 disk(32,28,5)+"M18 45H46L42 50H18Z"),
      "System Settings": (gear(6 if p else 8),disk(32,32,5) if p else "M27 27H37V37H27Z"),
      "Discover": ("M13 23H51L48 49H16ZM21 22V20A11 10 0 0 1 43 20V22H38V20A6 5 0 0 0 26 20V22Z"
                   "M21 27H43V45H21Z","M32 27 35 33 42 36 35 39 32 45 29 39 22 36 29 33Z"),
      "KCalc": ("M16 14H48V24H16Z"+dots([16,25,34],[28,37,46],5),"M43 28H49V34H43ZM43 37H49V51H43Z"),
      "KDE Connect": ("M12 16H42V23H37V21H17V38H25V43H12ZM23 45H29V49H20Z"
                      "M30 26H51V52H30ZM35 31V45H46V31Z","M20 26H28V29H24V34H20ZM39 47H43V50H39Z"),
      "KWallet": ("M12 21 42 12V20H50V27H32V42H50V49H12ZM20 21H37V17Z","M36 30H52V39H36ZM39 33V36H42V33Z"),
      "System Monitor": ("M12 30H20L26 15 34 39 39 26 44 30H52V36H42L34 52 26 30 24 36H12Z",disk(48,33,5)),
      "Info Center": ("M22 27H36V43H42V49H22V43H28V33H22Z",disk(32,18,5)),
      "KWrite": ("M15 15H42V20H15ZM15 25H33L28 30H15ZM15 35H22V40H15Z","M26 41 44 23 51 30 33 48 23 51Z"),
      "Elisa": ("M14 27H19V38H14ZM23 17H28V47H23ZM32 22H37V42H32Z","M41 14H46V50H41ZM50 27H54V37H50Z"),
      "Kdenlive": ("M12 14H29V23H12ZM12 27H32V36H12ZM12 40H24V49H12Z","M35 17 54 32 35 47Z"),
      "Krita": ("M25 35 45 14Q55 9 50 19L32 40Z","M12 50Q18 48 18 42Q19 35 25 38L30 43Q29 53 12 50Z"),
      "Filelight": ("M29 13A19 19 0 1 0 51 35H44A12 12 0 1 1 29 20Z","M33 12A19 19 0 0 1 52 31H33Z"+disk(29,35,5)),
      "Partition Manager": ("M11 17H53V47H11ZM16 22V42H48V22ZM33 22H37V42H33Z","M19 25H29V39H19Z"),
      "Haruna": (disk(32,32,19)+disk(32,32,14),"M27 23 41 32 27 41Z"),
      "KClock": (disk(32,32,19)+disk(32,32,14),"M29 21H35V31L43 36 40 41 29 35Z"),
      "KHelpCenter": ("M19 26Q19 13 32 13Q46 13 45 25Q45 31 37 35L35 40H28Q27 33 33 30Q44 21 33 20Q26 20 26 26Z",disk(31.5,48,4)),
      "KMenuEdit": (dots([14],[15,26,37],7)+"M25 16H46V21H25ZM25 27H36L31 32H25Z","M28 43 46 25 52 31 34 49 25 51Z"),
      "KRunner": (disk(28,27,13)+disk(28,27,7)+"M38 33 51 46 46 51 33 38Z","M13 45H28V50H13Z"),
      "KDialog": ("M12 15H52V43H32L21 52V43H12ZM16 20V38H48V20Z",dots([21,30,39],[26],5)),
      "KMail": ("M12 23 32 37 52 23V47H12Z","M12 17H52L32 31Z"),
      "KOrganizer": ("M14 18H50V50H14ZM19 28V45H45V28Z"+dots([22,30,38],[31,39],4),"M21 12H26V23H21ZM38 12H43V23H38Z"),
      "Merkuro": ("M13 17H51V49H13ZM18 25V44H46V25Z","M21 34 25 30 30 35 40 25 44 29 30 43Z"),
      "KDevelop": ("M22 20 27 25 19 32 27 39 22 44 10 32ZM42 20 54 32 42 44 37 39 45 32 37 25Z","M34 14H40L30 50H24Z"),
      "KTorrent": ("M13 38H19V44H45V38H51V50H13Z","M29 12H35V30L42 23 46 27 32 41 18 27 22 23 29 30Z"),
      "Yakuake": ("M12 14H52V20H12ZM15 25 20 21 31 33 20 45 15 41 23 33Z","M31 40H48V45H31Z"),
      "NeoChat": ("M12 15H44V36H26L17 43V36H12ZM18 21V25H38V21ZM18 28V31H30V28Z","M47 25H52V48H46V53L38 46H27V40H47Z"),
      "KolourPaint": ("M12 15H41V29H12ZM43 18H50V35H33V40H28V31H45V23H43Z","M26 39H35V52H26Z"),
      "KColorChooser": ("M14 43 33 24 40 31 21 50 12 52ZM20 42 23 45 32 36 29 33Z","M26 21 30 17 35 21 45 11 53 19 43 29 47 34 43 38Z"),
      "Kamoso": ("M13 21H22L26 15H38L42 21H51V47H13Z"+disk(32,33,10),disk(32,33,6)),
      "Skanpage": ("M18 13H40L46 19V28H18ZM18 36H46V51H18ZM22 40V44H40V40Z","M11 30H53V34H11Z"),
      "KCharSelect": ("M12 48 24 15H32L44 48H37L34 40H22L19 48ZM24 34H32L28 23Z","M40 15H52V20H40ZM44 23H49V30H44Z"),
      "KPatience": ("M33 13Q40 22 48 29C56 40 44 48 35 39L39 50H25L29 39C20 48 8 38 16 29Z",disk(32,32,5)),
      "Dragon Player": ("M14 13 47 32 14 51ZM20 23V41L35 32Z","M40 16H49V25H44L40 21ZM40 48 44 39H49V48Z"),
    }

def render(name, pair, perlica, dark):
    paper = "#FFFEFC"
    if perlica:
        edge = "#E8E4FF" if dark else "#292644"
        ink = "#443789" if dark else "#504099"
        hi = "#B9A6FF" if dark else "#9C81FA"
        amber = "#FFDA51"
        front, detail = paper, amber
        if name == "Dolphin":
            back = (path("M3 16 11 8H25L32 15H54L61 22V47L52 56H3Z", edge)
                    + path("M7 17 12 12H23L30 19H7Z", amber)
                    + path("M5 22H59V45L50 54H5Z", ink)
                    + path("M42 54 59 37V44L49 54Z", hi))
        else:
            back = (path("M4 20 20 4H60V44L44 60H4Z", edge)
                    + path("M7 21 21 7H57V43L43 57H7Z", ink)
                    + path("M4 20 20 4H34L29 9H22L4 27ZM44 60 60 44V32L54 38V43L37 60Z", hi)
                    + path("M48 60 60 48V55L55 60Z", amber))
    else:
        edge = "#EEEFE8" if dark else "#17191C"
        ink = "#282D33" if dark else "#20252A"
        amber = "#FFE000"
        front, detail = paper, amber
        if name == "Dolphin":
            front, detail = "#17191C", "#353B43"
            back = (path("M3 8H26L33 15H54L61 22V57H11L3 49Z",edge)
                    + path("M6 11H24L31 18H52L58 24V52H11L6 47Z",ink)
                    + path("M6 23H58V54H13L6 47ZM9 13H23L27 17H9Z",amber)
                    + path("M6 48 10 41H14L9 51ZM11 53 15 46H19L14 54H12Z", ink))
        else:
            back = (path("M4 4H46L60 18V60H16L4 48Z",edge)
                    + path("M7 7H45L57 19V57H17L7 47Z",ink)
                    + path("M4 4H26L21 10H10V35L4 41ZM38 4H46L60 18V26ZM26 60H18L23 54H31ZM38 60H30L35 54H43Z",amber))
    mark = path(pair[0],front)+path(pair[1],detail)
    transform = "translate(4 7) scale(.87 .85)" if name=="Dolphin" else "translate(4 4) scale(.875)"
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            + back + '<g transform="' + transform + '">' + mark + '</g></svg>\n')


def install(root, perlica, dark):
    dest = Path(root) / "apps/scalable"
    dest.mkdir(parents=True, exist_ok=True)
    symbols = glyphs(perlica)
    assert symbols.keys() == NAMES.keys()
    seen = set()
    for name, aliases in NAMES.items():
        icon = render(name, symbols[name], perlica, dark)
        for key in aliases.split():
            assert key not in seen, key
            (dest / (key + ".svg")).write_text(icon, encoding="utf-8", newline="\n")
            seen.add(key)
    return len(seen)


if __name__ == "__main__":
    for family in ("Endfield", "Perlica"):
        for night in (False, True):
            root = ICONS / ("Talos-" + family + ("-Dark" if night else ""))
            print(root.name, install(root, family == "Perlica", night))
