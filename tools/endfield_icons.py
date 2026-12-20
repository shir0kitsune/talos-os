"""Endfield industrial icons on Talos' 64-unit grid. No external SVG assets."""
from dataclasses import dataclass

INK = "#17191C"
CHALK = "#FAFAF4"
SIGNAL = "#FFE000"


def svg(body):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">' + body + '</svg>\n'


def paint(d, color):
    return f'<path fill="{color}" fill-rule="evenodd" d="{d}"/>' if d else ""


def group(paths, color, width=0):
    if not paths:
        return ""
    if width:
        return f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="miter">{paths}</g>'
    return f'<g fill="{color}">{paths}</g>'


# White functional silhouette, yellow detail. Other settings use Talos glyphs.
MARKS = {
    "terminal": ("M15 22 20 17 36 32 20 47 15 42 26 32Z", "M34 40H50V47H34Z"),
    "browser": ("M32 13A19 19 0 1 1 31.99 13ZM32 18A14 14 0 1 0 32.01 18Z",
                "M43 21 36 36 21 43 28 28ZM32 29 29 32 32 35 35 32Z"),
    "settings": ("M14 18H46V23H14ZM14 30H48V35H14ZM14 42H48V47H14Z",
                 "M30 15H39V26H30ZM19 27H28V38H19ZM35 39H44V50H35Z"),
    "editor": ("M15 17H39V22H15ZM15 28H32L27 33H15ZM15 39H21V44H15Z",
               "M27 39 42 24 48 30 33 45 24 48ZM44 22 47 19 53 25 50 28Z"),
    "archive": ("M14 17H49V25H14ZM16 28H47V48H16ZM25 32V38H38V32Z",
                "M28 17H35V25H28ZM28 33H35V36H28Z"),
    "image": ("M12 46 26 26 35 38 41 31 52 46Z", "M40 16A6 6 0 1 1 39.99 16Z"),
    "screenshot": ("M14 15H27V20H19V27H14ZM37 15H50V27H45V20H37ZM14 37H19V44H27V49H14ZM45 37H50V49H37V44H45Z",
                   "M32 23 41 32 32 41 23 32ZM32 29 29 32 32 35 35 32Z"),
    "store": ("M14 24H50L47 49H17ZM22 22V20A10 10 0 0 1 42 20V22H37V20A5 5 0 0 0 27 20V22Z"
              "M23 33H41V39H23Z", "M26 34H38V38H26Z"),
    "install": ("M14 37H20V44H44V37H50V50H14Z", "M29 13H35V29L42 22 46 26 32 40 18 26 22 22 29 29Z"),
    "monitor": ("M14 31H20V46H14ZM24 21H30V46H24ZM34 27H40V46H34Z", "M44 19H50V46H44Z"),
    "video": ("M13 16H51V48H13ZM18 21V43H46V21Z", "M27 24 40 32 27 40Z"),
    "music": ("M23 22 44 17V40H39V26L28 29V44H23Z",
              "M21 37A7 6 0 1 1 20.99 37ZM37 33A7 6 0 1 1 36.99 33Z"),
    "clock": ("M32 13A19 19 0 1 1 31.99 13ZM32 18A14 14 0 1 0 32.01 18Z",
              "M30 21H35V31L42 35 39 39 30 34Z"),
    "dev": ("M23 20 27 24 19 32 27 40 23 44 11 32ZM41 20 53 32 41 44 37 40 45 32 37 24Z",
            "M34 16H39L30 48H25Z"),
    "lock": ("M17 28H47V49H17ZM21 25V22A11 11 0 1 1 43 22V25H38V22A6 6 0 0 0 26 22V25Z"
             "M28 32H36V44H28Z", "M30 34H34V42H30Z"),
    "gpu": ("M11 20H51V43H11ZM24 24A7.5 7.5 0 1 0 24.01 24ZM37 26H47V29H37ZM37 34H47V37H37Z",
            "M24 28A3.5 3.5 0 1 1 23.99 28ZM18 45H37V49H18ZM40 45H45V49H40Z"),
    "media": ("M14 17H19V47H14Z", "M26 15 51 32 26 49Z"),
    "info": ("M29 28H36V44H41V49H23V44H29V33H24V28Z", "M28 15H36V23H28Z"),
}


# Cut a handle out of the top and the signature two notches out of the lower left.
FOLDER_MARKS = {
    "folder": "M20 31H28L36 39 28 47H20L28 39ZM33 31H41L49 39 41 47H33L41 39Z",
    "folder-open": "M19 36H26L33 43 26 50H19L26 43ZM31 36H38L45 43 38 50H31L38 43Z",
    "folder-documents": "M21 28H38L44 34V49H21ZM26 35V38H39V35ZM26 41V44H36V41Z",
    "folder-download": "M30 27H36V38L42 32 46 36 33 49 20 36 24 32 30 38Z",
    "folder-pictures": "M17 47 28 31 36 41 41 35 50 47ZM41 27A3.5 3.5 0 1 1 40.99 27Z",
    "folder-music": "M28 31 44 27V43A5 5 0 1 1 40 38V33L32 35V45A5 5 0 1 1 28 40Z",
    "folder-games": "M22 31H45L49 47H42L38 42H29L25 47H18ZM26 34V36H24V39H26V41H29V39H31V36H29V34ZM38 35V39H42V35Z",
    "folder-videos": "M26 27 44 38 26 49Z",
    "folder-development": "M25 28 29 32 22 39 29 46 25 50 14 39ZM41 28 52 39 41 50 37 46 44 39 37 32Z",
    "folder-root": "M22 36H44V50H22ZM27 35V32A6 6 0 0 1 39 32V35H35V32A2 2 0 0 0 31 32V35ZM31 40V46H35V40Z",
    "user-home": "M17 38 33 26 49 38H45V49H36V41H30V49H21V38Z",
    "user-desktop": "M19 28H47V44H35V46H42V49H24V46H31V44H19ZM23 32V40H43V32Z",
}


@dataclass(frozen=True)
class Endfield:
    dark: bool

    @property
    def edge(self):
        return "#E3E4DA" if self.dark else INK

    @property
    def panel(self):
        return "#2B3036" if self.dark else "#22262A"

    def logo(self):
        # The T from Talos in a high visibility, corner-cut plate.
        return svg(paint("M4 5H45L60 20V59H18L4 45Z", self.edge)
                   + paint("M8 9H43L56 22V55H20L8 43Z", SIGNAL)
                   + paint("M15 19H43L49 25V27H36V46H27V27H15ZM40 46 45 37H50L45 46Z", INK))

    def app(self, name, glyph):
        if name == "files":
            return self.folder("folder")
        back = (paint("M4 5H48L60 17V59H16L4 47Z", self.edge)
                + paint("M7 8H46L57 19V56H18L7 45Z", self.panel)
                + paint("M35 5H48L60 17V29L54 23V20L45 11H41Z", SIGNAL)
                + paint("M4 36 10 42V45L18 53H21L27 59H16L4 47Z", SIGNAL))
        if name in MARKS:
            white, yellow = MARKS[name]
            mark = paint(white, CHALK) + paint(yellow, SIGNAL)
        else:
            mark = group(glyph[0], CHALK, 3.8) + group(glyph[2] if len(glyph) > 2 else "", CHALK)
            mark += group(glyph[1], SIGNAL)
        if name not in ("terminal", "browser", "settings", "monitor", "clock", "image"):
            mark = '<g transform="translate(2 2) scale(.9375)">' + mark + '</g>'
        return svg(back + mark)

    def avatar(self):
        return svg(paint("M22 14H37L42 19V32H22ZM12 51V43L19 36H45L52 43V51Z", self.edge)
                   + paint("M32 41H46V46H32Z", SIGNAL))

    def folder(self, name, inner="", acc="", fill=""):
        back = (paint("M3 8H25L32 15H54L61 22V57H11L3 49Z", self.edge)
                + paint("M7 12H23L30 19H52L57 24V52H12L7 47Z", self.panel)
                + paint("M9 13H22L26 17H9Z", SIGNAL))
        if name == "folder-open":
            front = (paint("M3 29H63L57 58H11L3 50Z", INK)
                     + paint("M6 32H59L54 55H12L6 49Z", SIGNAL))
        else:
            front = (paint("M5 22H23L26 25H40L43 22H59V55H12L5 48Z", SIGNAL)
                     + paint("M6 49 10 42H14L9 52ZM11 54 15 47H19L14 55H12Z", INK))
        if name in FOLDER_MARKS:
            mark = paint(FOLDER_MARKS[name], INK)
        else:
            mark = group(inner, INK, 3.6) + group(acc + fill, INK)
        return svg(back + front + '<g transform="translate(3 1) scale(.94 .96)">' + mark + '</g>')

    def doc(self, ink="", acc="", fill=""):
        # A folded label with a graphite header and black-on-yellow hazard stripes.
        return svg(paint("M8 3H40L56 19V61H14L8 55Z", self.edge)
                   + paint("M11 6H39L53 20V58H15L11 54Z", "#F7F7EB" if self.dark else "#FFFDF1")
                   + paint("M11 6H39L53 20H11Z", self.panel)
                   + paint("M16 10H21L18 16H13ZM24 10H29L26 16H21ZM37 5H40L55 20H37Z", SIGNAL)
                   + group(ink, INK, 3.6) + group(fill, INK) + group(acc, "#A16100"))

    def device(self, ink="", acc="", fill=""):
        return svg(group(ink, self.edge, 4.3) + group(fill, self.edge)
                   + group(acc, SIGNAL if self.dark else "#AA7100"))

    def hardware(self, name, fallback):
        if name == "battery-generic":
            return svg(paint("M4 16H47L54 23V26H60V38H54V48H4Z", self.edge)
                       + paint("M8 20H45L50 25V44H8Z", self.panel)
                       + paint("M12 24H20V40H12ZM24 24H32V40H24ZM36 24H44V40H36Z", SIGNAL))
        if name == "input-keyboard":
            return svg(paint("M3 13H52L61 22V51H3Z", self.edge)
                       + paint("M6 16H51L58 23V48H6Z", self.panel)
                       + group("".join(f'<rect x="{10+i*8}" y="{22+j*8}" width="5" height="5"/>'
                                       for i in range(6) for j in range(2)), CHALK)
                       + paint("M18 39H46V44H18Z", SIGNAL))
        if name == "pda":
            return svg(paint("M14 3H43L50 10V61H14Z", self.edge)
                       + paint("M18 7H41L46 12V57H18Z", self.panel)
                       + paint("M22 14H42V44H22Z", CHALK)
                       + paint("M26 48H38V53H26Z", SIGNAL))
        if name == "camera-photo-generic":
            return svg(paint("M4 17H19L23 10H41L45 17H53L60 24V53H4Z", self.edge)
                       + paint("M7 20H21L25 13H39L43 20H52L57 25V50H7Z", self.panel)
                       + paint("M32 22A12 12 0 1 1 31.99 22ZM32 27A7 7 0 1 0 32.01 27Z", CHALK)
                       + paint("M10 24H18V29H10ZM33 31H35V35H31Z", SIGNAL))
        if name == "printer-generic":
            return svg(paint("M6 20H16V6H48V20H52L58 26V46H48V59H16V46H6Z", self.edge)
                       + paint("M9 23H51L55 27V43H9Z", self.panel)
                       + paint("M20 10H44V20H20ZM20 36H44V55H20Z", CHALK)
                       + paint("M24 40H40V43H24ZM24 47H35V50H24Z", INK)
                       + paint("M13 27H23V32H13Z", SIGNAL))
        if name == "network-card":
            return svg(paint("M9 10H46L55 19V47H42V55H22V47H9Z", self.edge)
                       + paint("M13 14H45L51 20V43H38V51H26V43H13Z", self.panel)
                       + paint("M18 21H24V33H18ZM29 21H35V33H29ZM40 21H46V33H40Z", SIGNAL))
        if name == "media-optical":
            return svg(paint("M32 5A27 27 0 1 1 31.99 5ZM32 26A6 6 0 1 0 32.01 26Z", self.edge)
                       + paint("M32 8A24 24 0 1 1 31.99 8ZM32 22A10 10 0 1 0 32.01 22Z", self.panel)
                       + paint("M32 8A24 24 0 0 1 53 20L42 26 32 20ZM11 44 22 38 32 44V56A24 24 0 0 1 11 44Z", SIGNAL))
        if name in ("drive-harddisk", "drive-harddisk-solidstate"):
            plate = (paint("M6 9H49L58 18V55H15L6 46Z", self.edge)
                     + paint("M9 12H47L55 20V52H16L9 45Z", self.panel)
                     + paint("M14 41H31V46H14ZM34 41H39V46H34Z", SIGNAL))
            if name == "drive-harddisk":
                return svg(plate + paint("M36 16A11 11 0 1 1 35.99 16ZM36 20A7 7 0 1 0 36.01 20Z", CHALK)
                           + paint("M37 26 50 42 46 45 34 29Z", SIGNAL))
            return svg(plate + paint("M15 20H23V34H15ZM27 20H35V34H27ZM39 20H47V34H39Z", CHALK))
        if name == "drive-removable-media":
            return svg(paint("M20 3H44V21H50V61H22L14 53V21H20Z", self.edge)
                       + paint("M24 7H40V21H24Z", "#969C9E")
                       + paint("M26 10H30V16H26ZM34 10H38V16H34Z", INK)
                       + paint("M17 24H47V58H23L17 52Z", SIGNAL)
                       + paint("M22 30H42V35H22ZM22 40H34V45H22Z", INK))
        if name in ("computer", "video-display", "computer-laptop"):
            return svg(paint("M4 8H51L60 17V46H4Z", self.edge)
                       + paint("M8 12H49L56 19V42H8Z", self.panel)
                       + paint("M13 18H27L23 24H9ZM29 18H36L32 24H25Z", SIGNAL)
                       + paint("M2 49H62L56 55H8Z" if name == "computer-laptop" else "M28 45H36V51H48V56H16V51H28Z", self.edge))
        if name in ("user-trash", "user-trash-full"):
            return svg(paint("M10 15H23V8H41V15H54V21H10ZM15 24H49L45 58H20Z", self.edge)
                       + paint("M19 27H45L42 55H23Z", SIGNAL if name == "user-trash-full" else self.panel)
                       + paint("M25 31H29L30 50H26ZM35 31H39L38 50H34Z", INK if name == "user-trash-full" else CHALK)
                       + paint("M15 16H49V20H15Z", SIGNAL))
        if name == "network-workgroup":
            return svg(paint("M9 6H49L55 12V26H9ZM9 29H49L55 35V49H9ZM29 48H35V53H49V58H15V53H29Z", self.edge)
                       + paint("M12 9H47L52 14V23H12ZM12 32H47L52 37V46H12Z", self.panel)
                       + paint("M17 14H29V19H17ZM17 37H29V42H17Z", SIGNAL))
        if name == "bookmarks-organize":
            return svg(paint("M13 5H43L51 13V60L32 48 13 60Z", self.edge)
                       + paint("M17 9H41L47 15V53L32 43 17 53Z", SIGNAL)
                       + paint("M22 18H42V23H22ZM22 28H35V33H22Z", INK))
        return fallback
