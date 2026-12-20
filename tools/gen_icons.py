#!/usr/bin/env python3
"""Talos icons for Plasma. Endfield uses industrial plates and yellow crates.
Perlica keeps the original outlined renderer and applies its own overrides.
Both sets share aliases, accessibility symbols and the 22 px status grid."""
from endfield_icons import Endfield, FOLDER_MARKS
from gen_kde_apps import install as install_kde
import os, shutil
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ICONS = os.path.join(ROOT, "pkg", "data", "icons")
# значения цветов — запасные, если перекраски нет (чужие тулкиты, превью)
VARIANTS = {"Talos-Endfield": ("#0F0F10", "#FFE600", "breeze,hicolor", "Talos Endfield"),
            "Talos-Endfield-Dark": ("#E8E8E3", "#FFE600", "breeze-dark,breeze,hicolor", "Talos Endfield Dark")}
STYLE = ""
def set_style(ink, acc):
    global STYLE
    STYLE = ('<style type="text/css" id="current-color-scheme">'
             f'.ColorScheme-Text{{color:{ink}}}.ColorScheme-Highlight{{color:{acc}}}</style>')

def icon(ink="", acc="", fill=""):
    """ink — контуры (stroke 3), fill — сплошные элементы цветом текста, acc — сплошные жёлтые метки."""
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">{STYLE}']
    if ink:
        parts.append('<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="3" '
                     f'stroke-linejoin="miter" stroke-linecap="butt">{ink}</g>')
    if fill:
        parts.append(f'<g class="ColorScheme-Text" fill="currentColor" stroke="none">{fill}</g>')
    if acc:
        parts.append(f'<g class="ColorScheme-Highlight" fill="currentColor" stroke="none">{acc}</g>')
    return "".join(parts) + "</svg>"

# ================================================================ приложения: рамка со срезами + метка
APP_FRAME = '<polygon points="12,6 58,6 58,52 52,58 6,58 6,12"/>'
APP_TAB = '<rect x="36" y="3" width="22" height="6"/>'
def app(ink, acc="", fill=""):
    return icon(APP_FRAME + ink, APP_TAB + acc, fill)

# глифы в области ~16..48
G = {
 "terminal":   ('<polyline points="18,24 28,33 18,42"/>', '<rect x="32" y="40" width="14" height="5"/>'),
 "files":      ('<path d="M17 24 h11 l4 4 h15 v18 h-30 z"/>', '<rect x="17" y="24" width="11" height="4"/>'),
 "editor":     ('<line x1="18" y1="25" x2="46" y2="25"/><line x1="18" y1="33" x2="46" y2="33"/><line x1="18" y1="41" x2="34" y2="41"/>',
                '<rect x="38" y="38" width="8" height="6"/>'),
 "settings":   ('<line x1="17" y1="26" x2="47" y2="26"/><line x1="17" y1="34" x2="47" y2="34"/><line x1="17" y1="42" x2="47" y2="42"/>',
                '<rect x="38" y="22" width="6" height="8"/><rect x="22" y="30" width="6" height="8"/><rect x="34" y="38" width="6" height="8"/>'),
 "install":    ('<line x1="32" y1="19" x2="32" y2="37"/><polyline points="23,29 32,38 41,29"/><polyline points="18,40 18,47 46,47 46,40"/>',
                '<rect x="28" y="44" width="8" height="5"/>'),
 "archive":    ('<rect x="17" y="22" width="30" height="24"/><line x1="17" y1="29" x2="47" y2="29"/>',
                '<rect x="29" y="22" width="6" height="7"/><rect x="29" y="33" width="6" height="3"/><rect x="29" y="39" width="6" height="3"/>'),
 "image":      ('<rect x="16" y="20" width="32" height="26"/><polyline points="16,44 26,32 33,40 38,35 48,44"/>', '<rect x="38" y="24" width="6" height="6"/>'),
 "screenshot": ('<polyline points="16,27 16,20 23,20"/><polyline points="41,20 48,20 48,27"/><polyline points="48,39 48,46 41,46"/>'
                '<polyline points="23,46 16,46 16,39"/>', '<rect x="27" y="28" width="10" height="10"/>'),
 "reader":     ('<path d="M18 18 h16 l7 7 v12"/><path d="M18 18 v30 h12"/><circle cx="38" cy="41" r="6"/><line x1="42" y1="45" x2="48" y2="51"/>',
                '<rect x="21" y="25" width="9" height="3"/>'),
 "info":       ('<rect x="17" y="19" width="30" height="30"/>', '<rect x="30" y="23" width="5" height="5"/>',
                '<rect x="30" y="31" width="5" height="13"/>'),
 "monitor":    ('<polyline points="16,46 16,20"/><polyline points="16,46 48,46"/>',
                '<rect x="20" y="36" width="5" height="8"/><rect x="28" y="28" width="5" height="16"/><rect x="36" y="32" width="5" height="12"/><rect x="44" y="22" width="3" height="22"/>'),
 "calculator": ('<rect x="19" y="17" width="26" height="32"/><line x1="19" y1="27" x2="45" y2="27"/>',
                '<rect x="35" y="20" width="7" height="4"/>',
                '<rect x="23" y="31" width="4" height="4"/><rect x="30" y="31" width="4" height="4"/><rect x="37" y="31" width="4" height="4"/>'
                '<rect x="23" y="38" width="4" height="4"/><rect x="30" y="38" width="4" height="4"/><rect x="37" y="38" width="4" height="8"/>'
                '<rect x="23" y="45" width="11" height="1"/>'),
 "store":      ('<path d="M18 26 h28 l-3 22 h-22 z"/><path d="M25 26 v-4 a7 7 0 0 1 14 0 v4"/>', '<rect x="28" y="34" width="8" height="8"/>'),
 "disk-usage": ('<circle cx="32" cy="34" r="14"/><circle cx="32" cy="34" r="5"/>', '<polygon points="32,20 32,29 37,34 46,34 46,20"/>'),
 "wallet":     ('<circle cx="24" cy="34" r="7"/><polyline points="31,34 47,34 47,40"/><line x1="41" y1="34" x2="41" y2="39"/>', '<rect x="21" y="31" width="6" height="6"/>'),
 "connect":    ('<rect x="20" y="17" width="15" height="28"/><polyline points="40,25 46,31 40,37"/><line x1="46" y1="31" x2="38" y2="31"/>',
                '<rect x="24" y="40" width="7" height="2"/>'),
 "music":      ('<polyline points="27,43 27,21 43,18 43,40"/><rect x="19" y="40" width="9" height="7"/><rect x="35" y="37" width="9" height="7"/>', '<rect x="27" y="20" width="16" height="4"/>'),
 "video":      ('<rect x="16" y="20" width="32" height="26"/>', '<polygon points="28,27 28,39 38,33"/>'),
 "partition":  ('<rect x="16" y="22" width="32" height="22"/><line x1="27" y1="22" x2="27" y2="44"/><line x1="39" y1="22" x2="39" y2="44"/>',
                '<rect x="18" y="24" width="8" height="18"/>'),
 "help":       ('<circle cx="32" cy="34" r="14"/><path d="M27 30 a5 5 0 1 1 7 4.5 c-1.5 0.8 -2 1.8 -2 3.5"/>', '<rect x="30" y="40" width="4" height="4"/>'),
 "browser":    ('<circle cx="32" cy="34" r="14"/><ellipse cx="32" cy="34" rx="6" ry="14"/><line x1="18" y1="34" x2="46" y2="34"/>', '<rect x="40" y="20" width="6" height="6"/>'),
 "games":      ('<path d="M17 28 h30 l4 15 h-9 l-4 -6 h-12 l-4 6 h-9 z"/><line x1="25" y1="31" x2="25" y2="37"/><line x1="22" y1="34" x2="28" y2="34"/>',
                '<rect x="38" y="30" width="4" height="4"/><rect x="43" y="34" width="4" height="4"/>'),
 "dev":        ('<polyline points="26,25 17,33 26,41"/><polyline points="38,25 47,33 38,41"/><line x1="35" y1="23" x2="29" y2="43"/>', ''),
 "graphics":   ('<polygon points="16,44 28,27 36,38 42,31 50,44"/>', '<rect x="38" y="20" width="7" height="7"/>'),
 "media":      ('<polygon points="25,23 25,45 45,34"/>', ''),
 "office":     ('<path d="M21 20 h15 l9 9 v22 h-24 z"/><line x1="26" y1="36" x2="40" y2="36"/><line x1="26" y1="43" x2="40" y2="43"/>', '<rect x="36" y="20" width="9" height="9"/>'),
 "utilities":  ('<polygon points="32,21 43,27.5 43,40.5 32,47 21,40.5 21,27.5"/><circle cx="32" cy="34" r="4"/>', ''),
 "education":  ('<polygon points="14,28 32,20 50,28 32,36"/><path d="M21 31 v9 c6 5 16 5 22 0 v-9"/>', '<rect x="45" y="29" width="3" height="12"/>'),
 "science":    ('<path d="M27 18 v12 l-10 16 h30 l-10 -16 v-12"/><line x1="24" y1="18" x2="40" y2="18"/>', '<polygon points="21,41 43,41 46,46 18,46"/>'),
 "other":      ('<rect x="17" y="19" width="12" height="12"/><rect x="35" y="19" width="12" height="12"/><rect x="17" y="37" width="12" height="12"/>',
                '<rect x="35" y="37" width="12" height="12"/>'),
 "system":     ('<rect x="17" y="18" width="30" height="20"/><line x1="24" y1="46" x2="40" y2="46"/><line x1="32" y1="38" x2="32" y2="46"/>',
                '<rect x="21" y="22" width="9" height="4"/>'),
 "clock":      ('<circle cx="32" cy="34" r="14"/><polyline points="32,25 32,34 39,38"/>', '<rect x="30" y="17" width="4" height="4"/>'),
 "lock":       ('<rect x="19" y="30" width="26" height="18"/><path d="M24 30 v-5 a8 8 0 0 1 16 0 v5"/>', '<rect x="30" y="36" width="4" height="7"/>'),
 "gpu":        ('<rect x="15" y="22" width="34" height="22"/><circle cx="37" cy="33" r="6"/><line x1="15" y1="44" x2="15" y2="50"/>',
                '<rect x="20" y="27" width="6" height="12"/>'),
}

# ---- разделы «Параметров системы» (имена значков KCM)
G.update({
 "mouse":      ('<path d="M24 26 a8 8 0 0 1 16 0 v12 a8 8 0 0 1 -16 0 z"/><line x1="32" y1="18" x2="32" y2="28"/><line x1="24" y1="28" x2="40" y2="28"/>', '<rect x="30" y="21" width="4" height="5"/>'),
 "touchpad":   ('<rect x="16" y="20" width="32" height="26"/><line x1="16" y1="38" x2="48" y2="38"/><line x1="32" y1="38" x2="32" y2="46"/>', '<rect x="27" y="26" width="6" height="6"/>'),
 "keyboard":   ('<rect x="15" y="24" width="34" height="20"/>', '<rect x="22" y="38" width="20" height="3"/>',
                ''.join(f'<rect x="{19 + i * 6}" y="{28 + j * 5}" width="3" height="3"/>' for i in range(5) for j in range(2))),
 "sound":      ('<polygon points="17,29 23,29 31,22 31,46 23,39 17,39"/><path d="M36 28 a8 8 0 0 1 0 12"/><path d="M40 23 a14 14 0 0 1 0 22"/>', '<rect x="17" y="29" width="6" height="10"/>'),
 "display":    ('<rect x="15" y="19" width="34" height="22"/><line x1="32" y1="41" x2="32" y2="47"/><line x1="23" y1="48" x2="41" y2="48"/>', '<rect x="19" y="23" width="10" height="4"/>'),
 "a11y":       ('<circle cx="32" cy="34" r="14"/><line x1="23" y1="30" x2="41" y2="30"/><polyline points="27,46 32,36 37,46"/><line x1="32" y1="30" x2="32" y2="37"/>', '<rect x="30" y="23" width="4" height="4"/>'),
 "bluetooth":  ('<polyline points="24,26 40,40 32,47 32,21 40,28 24,42"/>', '<rect x="42" y="32" width="4" height="4"/>'),
 "disks":      ('<polygon points="16,22 48,22 48,42 44,46 16,46"/><line x1="16" y1="38" x2="48" y2="38"/>', '<rect x="20" y="41" width="8" height="3"/>'),
 "wifi":       ('<path d="M17 29 a21 21 0 0 1 30 0"/><path d="M22 35 a14 14 0 0 1 20 0"/><path d="M27 41 a7 7 0 0 1 10 0"/>', '<rect x="30" y="44" width="4" height="4"/>'),
 "theme":      ('<circle cx="32" cy="34" r="14"/>', '<path d="M32 20 a14 14 0 0 1 0 28 z"/>'),
 "fonts":      ('<polyline points="18,46 27,22 31,22 40,46"/><line x1="21" y1="38" x2="37" y2="38"/>', '<rect x="40" y="38" width="7" height="8"/>'),
 "bell":       ('<path d="M22 42 v-10 a10 10 0 0 1 20 0 v10 l3 3 h-26 z"/>', '<rect x="29" y="45" width="6" height="4"/>'),
 "users":      ('<circle cx="32" cy="27" r="7"/><path d="M19 48 c1 -12 25 -12 26 0"/>', '<rect x="40" y="18" width="6" height="6"/>'),
 "power":      ('<rect x="15" y="25" width="30" height="18"/><line x1="49" y1="30" x2="49" y2="38"/>', '<polygon points="31,27 23,35 29,35 27,41 35,33 29,33"/>'),
 "session":    ('<path d="M24 24 a12 12 0 1 0 16 0"/><line x1="32" y1="18" x2="32" y2="32"/>', '<rect x="30" y="18" width="4" height="6"/>'),
 "windows":    ('<rect x="16" y="20" width="22" height="18"/><polyline points="26,38 26,46 48,46 48,28 38,28"/>', '<rect x="16" y="20" width="22" height="4"/>'),
 "shortcuts":  ('<rect x="15" y="24" width="14" height="14"/><rect x="35" y="24" width="14" height="14"/><line x1="29" y1="31" x2="35" y2="31"/>', '<rect x="19" y="42" width="26" height="4"/>'),
 "locale":     ('<line x1="20" y1="18" x2="20" y2="48"/><polygon points="20,20 46,20 40,28 46,36 20,36"/>', '<rect x="22" y="22" width="8" height="6"/>'),
 "printer":    ('<rect x="15" y="28" width="34" height="14"/><polyline points="22,28 22,19 42,19 42,28"/><rect x="22" y="37" width="20" height="11"/>', '<rect x="42" y="31" width="4" height="3"/>'),
 "default":    ('<polygon points="32,18 36,28 47,29 39,36 41,47 32,41 23,47 25,36 17,29 28,28"/>', '<rect x="30" y="31" width="4" height="4"/>'),
 "night":      ('<path d="M38 20 a14 14 0 1 0 8 22 a11 11 0 0 1 -8 -22 z"/>', '<rect x="40" y="22" width="4" height="4"/>'),
 "desktops":   ('<rect x="16" y="20" width="13" height="11"/><rect x="35" y="20" width="13" height="11"/><rect x="16" y="37" width="13" height="11"/><rect x="35" y="37" width="13" height="11"/>', '<rect x="16" y="20" width="13" height="11"/>'),
 "search":     ('<circle cx="29" cy="31" r="10"/><line x1="36" y1="38" x2="46" y2="48"/>', '<rect x="25" y="27" width="8" height="8"/>'),
 "camera":     ('<polygon points="15,25 23,25 26,20 38,20 41,25 49,25 49,46 15,46"/><circle cx="32" cy="35" r="7"/>', '<rect x="42" y="28" width="4" height="3"/>'),
 "accounts":   ('<path d="M18 40 h24 a6 6 0 0 0 0 -12 a8 8 0 0 0 -15 -2 a7 7 0 0 0 -9 14 z"/>', '<rect x="28" y="33" width="8" height="4"/>'),
 "effects":    ('<polygon points="30,18 33,28 43,31 33,34 30,44 27,34 17,31 27,28"/>', '<rect x="40" y="38" width="6" height="6"/>'),
 "gamepad":    ('<path d="M17 28 h30 l4 15 h-9 l-4 -6 h-12 l-4 6 h-9 z"/><line x1="25" y1="31" x2="25" y2="37"/><line x1="22" y1="34" x2="28" y2="34"/>', '<rect x="38" y="31" width="4" height="4"/>'),
 "tablet":     ('<rect x="16" y="20" width="32" height="26"/><line x1="24" y1="40" x2="38" y2="26"/>', '<polygon points="38,26 42,22 44,24 40,28"/>'),
 "firewall":   ('<path d="M32 18 l14 5 v10 c0 8 -6 13 -14 16 c-8 -3 -14 -8 -14 -16 v-10 z"/>', '<rect x="29" y="28" width="6" height="10"/>'),
 "activities": ('<polygon points="32,19 45,26.5 45,41.5 32,49 19,41.5 19,26.5"/>', '<polygon points="32,27 38,30.5 38,37.5 32,41 26,37.5 26,30.5"/>'),
})
G.update({   # дополнительные разделы настроек
 "shield":     ('<path d="M32 18 l14 5 v10 c0 9 -6 14 -14 17 c-8 -3 -14 -8 -14 -17 v-10 z"/>', '<rect x="29" y="29" width="6" height="9"/>'),
 "spell":      ('<polyline points="15,42 22,22 26,22 33,42"/><line x1="17.5" y1="35" x2="30.5" y2="35"/>', '<polygon points="34,40 37,37 40,40 47,31 50,34 40,46"/>'),
 "feedback":   ('<polygon points="16,20 48,20 48,40 30,40 22,47 22,40 16,40"/>', '<rect x="23" y="28" width="4" height="4"/><rect x="30" y="28" width="4" height="4"/><rect x="37" y="28" width="4" height="4"/>'),
 "history":    ('<path d="M21 28 a13 13 0 1 1 -1 10"/><polyline points="33,27 33,34 38,37"/>', '<polygon points="15,26 25,26 20,33"/>'),
 "iconset":    ('<rect x="18" y="20" width="11" height="11"/><rect x="35" y="20" width="11" height="11"/><rect x="18" y="37" width="11" height="11"/>', '<rect x="35" y="37" width="11" height="11"/>'),
 "cursor":     ('<polygon points="24,18 24,44 30,38 34,47 38,45 34,36 42,36"/>', '<rect x="42" y="18" width="5" height="5"/>'),
 "splash":     ('<rect x="15" y="19" width="34" height="26"/><line x1="22" y1="41" x2="42" y2="41"/>', '<polygon points="32,24 37,30 32,36 27,30"/>'),
})

SETTINGS = {
 # Общие имена preferences-desktop / preferences-system нужны самим Параметрам системы (значок приложения
 # и «Основные параметры»). Из-за отбрасывания частей имени после дефиса они подхватывают любой раздел,
 # которого нет в теме, поэтому ниже перечислены все известные разделы Plasma 6 — до общего значка
 # доходят только неизвестные.
 "settings":   ["preferences-system", "preferences-desktop", "preferences-other", "preferences-desktop-quicksettings",
                "preferences-system-quicksettings", "systemsettings-quicksettings", "preferences-desktop-peripherals"],
 "shield":     ["preferences-security", "preferences-system-privacy", "preferences-security-privacy", "preferences-desktop-permissions",
                "preferences-system-permissions", "preferences-desktop-privacy"],
 "spell":      ["tools-check-spelling", "preferences-desktop-spellcheck", "preferences-desktop-spellchecking"],
 "feedback":   ["preferences-desktop-feedback", "preferences-desktop-user-feedback", "preferences-system-feedback", "user-feedback"],
 "history":    ["document-open-recent", "preferences-desktop-recent", "preferences-desktop-recent-files", "preferences-system-recent-files"],
 "iconset":    ["preferences-desktop-icons", "preferences-desktop-emoticons"],
 "cursor":     ["preferences-cursors", "preferences-desktop-cursors", "preferences-desktop-cursor"],
 "splash":     ["preferences-system-splash", "preferences-desktop-splash"],
 "mouse":      ["preferences-desktop-mouse", "input-mouse-settings"],
 "touchpad":   ["preferences-desktop-touchpad", "input-touchpad"],
 "keyboard":   ["preferences-desktop-keyboard", "input-keyboard-settings"],
 "sound":      ["preferences-desktop-sound", "audio-speakers", "audio-card", "preferences-sound"],
 "display":    ["preferences-desktop-display", "preferences-desktop-display-randr", "preferences-desktop-remote-desktop",
                "preferences-desktop-display-color", "preferences-system-screen-edges", "preferences-desktop-screen-edges"],
 "a11y":       ["preferences-desktop-accessibility", "preferences-desktop-accessibility-symbolic"],
 "bluetooth":  ["preferences-system-bluetooth", "preferences-bluetooth"],
 "disks":      ["preferences-system-disks", "preferences-devices-disks", "drive-harddisk-settings"],
 "wifi":       ["preferences-system-network", "preferences-system-network-wireless", "preferences-system-network-connection",
                "preferences-network", "network-wireless-settings"],
 "theme":      ["preferences-desktop-theme", "preferences-desktop-theme-global", "preferences-desktop-color",
                "preferences-desktop-theme-applications", "preferences-desktop-plasma-theme", "preferences-desktop-theme-windowdecorations"],
 "image":      ["preferences-desktop-wallpaper"],
 "fonts":      ["preferences-desktop-font", "preferences-desktop-font-installer", "preferences-desktop-text"],
 "bell":       ["preferences-desktop-notification", "preferences-desktop-notification-bell", "preferences-notifications"],
 "users":      ["preferences-system-users", "system-users", "preferences-desktop-user", "preferences-desktop-user-password"],
 "power":      ["preferences-system-power-management", "preferences-system-power", "preferences-power"],
 "session":    ["preferences-system-login", "preferences-system-session", "preferences-system-session-services",
                "preferences-system-startup", "preferences-desktop-launch-feedback"],
 "windows":    ["preferences-system-windows", "preferences-system-windows-actions", "preferences-system-windows-behavior",
                "preferences-system-windows-move", "preferences-system-windows-effect", "preferences-desktop-tasks"],
 "shortcuts":  ["preferences-desktop-keyboard-shortcut", "preferences-desktop-keyboard-shortcuts", "configure-shortcuts"],
 "locale":     ["preferences-desktop-locale", "preferences-desktop-locale-language", "preferences-region"],
 "printer":    ["preferences-devices-printer", "printer-settings"],
 "info":       ["preferences-system-about", "computer-info", "help-about", "preferences-system-information"],
 "default":    ["preferences-desktop-default-applications", "preferences-desktop-filetype-association", "preferences-desktop-filetypes"],
 "night":      ["preferences-desktop-display-nightcolor", "redshift", "night-light"],
 "lock":       ["preferences-desktop-screensaver", "preferences-system-screen-locking"],
 "desktops":   ["preferences-desktop-virtual", "preferences-system-desktop-virtual", "preferences-desktop-workspaces"],
 "search":     ["preferences-system-search", "preferences-desktop-search", "baloo"],
 "store":      ["preferences-system-software-update", "system-software-update-settings"],
 "camera":     ["preferences-devices-camera", "camera-settings"],
 "accounts":   ["preferences-online-accounts", "preferences-web-accounts", "goa-panel"],
 "effects":    ["preferences-desktop-effects", "preferences-desktop-animations"],
 "gamepad":    ["preferences-desktop-gaming", "input-gaming-settings", "preferences-system-gamecontroller"],
 "tablet":     ["preferences-desktop-tablet", "input-tablet-settings", "preferences-desktop-touchscreen"],
 "firewall":   ["preferences-security-firewall", "preferences-system-firewall", "firewall-config"],
 "activities": ["preferences-activities", "activities"],
 "connect":    ["preferences-kdeconnect"],
}

def ga(name): g = G[name]; return app(g[0], g[1], g[2] if len(g) > 2 else "")

APPS = {
 "terminal":   ["utilities-terminal", "org.kde.konsole", "konsole"],
 "files":      ["system-file-manager", "org.kde.dolphin", "dolphin"],
 "editor":     ["accessories-text-editor", "org.kde.kate", "kate", "org.kde.kwrite", "kwrite"],
 "settings":   ["org.kde.systemsettings", "systemsettings"],
 "install":    ["system-software-install", "calamares", "talos-apps"],
 "archive":    ["utilities-file-archiver", "org.kde.ark", "ark"],
 "image":      ["org.kde.gwenview", "gwenview", "image-viewer"],
 "screenshot": ["org.kde.spectacle", "spectacle", "applets-screenshooter"],
 "reader":     ["org.kde.okular", "okular", "accessories-document-viewer"],
 "info":       ["org.kde.kinfocenter", "kinfocenter", "hwinfo"],
 "monitor":    ["utilities-system-monitor", "org.kde.plasma-systemmonitor", "plasma-systemmonitor", "ksysguard"],
 "calculator": ["accessories-calculator", "org.kde.kcalc", "kcalc"],
 "store":      ["org.kde.discover", "plasmadiscover", "system-software-update"],
 "disk-usage": ["org.kde.filelight", "filelight"],
 "wallet":     ["org.kde.kwalletmanager", "kwalletmanager", "kwalletmanager2"],
 "connect":    ["org.kde.kdeconnect.app", "kdeconnect", "kdeconnect-app"],
 "music":      ["org.kde.elisa", "elisa", "multimedia-audio-player"],
 "video":      ["org.kde.haruna", "haruna", "multimedia-video-player"],
 "partition":  ["org.kde.partitionmanager", "partitionmanager"],
 "help":       ["help-browser", "system-help", "org.kde.khelpcenter", "khelpcenter"],
 "browser":    ["web-browser", "internet-web-browser"],
 "clock":      ["preferences-system-time", "org.kde.kclock"],
 "lock":       ["system-lock-screen"],
 "gpu":        ["talos-gpu"],
}
CATS = {
 "games": ["applications-games"], "dev": ["applications-development"], "graphics": ["applications-graphics"],
 "media": ["applications-multimedia"], "browser": ["applications-internet"], "office": ["applications-office"],
 "utilities": ["applications-utilities", "applications-accessories"], "system": ["applications-system"],
 "education": ["applications-education"], "science": ["applications-science"], "other": ["applications-other"],
 "settings": ["applications-settings"],
}

# ================================================================ логотип Talos
def LOGO(): return icon('<polygon points="8,22 22,8 56,8 56,42 42,56 8,56"/>', '<rect x="36" y="38" width="12" height="7"/>',
            '<rect x="18" y="19" width="28" height="7"/><rect x="28" y="19" width="8" height="26"/>')

# ================================================================ места
def folder(inner="", acc="", fill=""):
    return icon('<path d="M6 14 h20 l6 6 h26 v34 h-52 z"/>' + inner, '<rect x="6" y="14" width="20" height="5"/>' + acc, fill)
def make_places(icon=icon, folder=folder):
    trash = '<line x1="14" y1="19" x2="50" y2="19"/><polyline points="26,19 26,12 38,12 38,19"/><path d="M18 19 l3 36 h22 l3 -36"/>'
    return {
     ("folder", "inode-directory"): folder(),
     ("folder-open",): icon('<path d="M6 16 h18 l6 6 h22 v8"/><polygon points="12,30 60,30 52,54 6,54"/>', '<rect x="6" y="16" width="18" height="5"/>'),
     ("folder-documents",): folder('<line x1="18" y1="32" x2="46" y2="32"/><line x1="18" y1="40" x2="46" y2="40"/>'),
     ("folder-download", "folder-downloads"): folder('<line x1="32" y1="28" x2="32" y2="44"/><polyline points="24,37 32,45 40,37"/>'),
     ("folder-music", "folder-sound"): folder('<polyline points="30,46 30,30 42,28 42,43"/>', '', '<rect x="24" y="42" width="7" height="5"/><rect x="36" y="40" width="7" height="5"/>'),
     ("folder-pictures", "folder-image", "folder-images"): folder('<polyline points="16,48 28,34 36,43 42,38 50,48"/>'),
     ("folder-videos", "folder-video"): folder('', '', '<polygon points="27,30 27,46 42,38"/>'),
     ("folder-templates",): folder('<rect x="20" y="29" width="24" height="17" stroke-dasharray="4 3"/>'),
     ("folder-publicshare", "folder-public"): folder('<circle cx="24" cy="38" r="4"/><circle cx="41" cy="31" r="4"/><circle cx="41" cy="45" r="4"/>'
                                                    '<line x1="28" y1="36" x2="37" y2="32"/><line x1="28" y1="40" x2="37" y2="44"/>'),
     ("folder-cloud",): folder('<path d="M22 46 h21 a6 6 0 0 0 0 -12 a8 8 0 0 0 -15 -1 a6 6 0 0 0 -6 13 z"/>'),
     ("folder-development", "folder-script", "folder-code"): folder('<polyline points="26,30 19,38 26,46"/><polyline points="38,30 45,38 38,46"/>'),
     ("folder-games",): folder('<path d="M17 33 h30 l3 12 h-8 l-3 -4 h-14 l-3 4 h-8 z"/>'),
     ("folder-important",): folder('<line x1="32" y1="28" x2="32" y2="39"/>', '', '<rect x="30" y="43" width="4" height="4"/>'),
     ("folder-root", "folder-red"): folder('<rect x="23" y="35" width="18" height="12"/><path d="M26 35 v-3 a6 6 0 0 1 12 0 v3"/>'),
     ("folder-remote", "folder-network"): folder('<circle cx="32" cy="37" r="9"/><line x1="23" y1="37" x2="41" y2="37"/><ellipse cx="32" cy="37" rx="4" ry="9"/>'),
     ("folder-recent",): folder('<circle cx="32" cy="38" r="9"/><polyline points="32,33 32,38 36,41"/>'),
     ("user-home", "folder-home"): icon('<polyline points="12,34 32,16 52,34"/><path d="M17 31 v21 h30 v-21"/>', '<rect x="27" y="38" width="10" height="14"/>'),
     ("user-desktop", "folder-desktop"): icon('<rect x="10" y="14" width="44" height="30"/><line x1="32" y1="44" x2="32" y2="52"/><line x1="20" y1="52" x2="44" y2="52"/>',
                                             '<rect x="10" y="14" width="44" height="5"/>'),
     ("user-trash", "trash-empty"): icon(trash + '<line x1="28" y1="28" x2="28" y2="46"/><line x1="36" y1="28" x2="36" y2="46"/>'),
     ("user-trash-full", "trash-full"): icon(trash + '<line x1="28" y1="28" x2="28" y2="46"/><line x1="36" y1="28" x2="36" y2="46"/>', '<rect x="22" y="12" width="20" height="5"/>'),
     ("network-workgroup", "network-server"): icon('<rect x="14" y="10" width="36" height="14"/><rect x="14" y="30" width="36" height="14"/>'
                                                   '<line x1="32" y1="44" x2="32" y2="54"/><line x1="18" y1="54" x2="46" y2="54"/>',
                                                   '<rect x="18" y="15" width="8" height="4"/><rect x="18" y="35" width="8" height="4"/>'),
     ("bookmarks-organize",): icon('<path d="M18 8 h28 v48 l-14 -12 l-14 12 z"/>', '<rect x="18" y="8" width="28" height="6"/>'),
    }

# ================================================================ устройства
def make_devices(icon=icon):
    return {
     ("drive-harddisk", "drive-harddisk-root", "drive-multidisk"): icon(
        '<polygon points="10,14 54,14 54,46 48,52 10,52"/><circle cx="32" cy="31" r="10"/><line x1="32" y1="31" x2="44" y2="44"/>',
        '<rect x="14" y="44" width="10" height="4"/>'),
     ("drive-harddisk-solidstate", "drive-harddisk-ssd"): icon(
        '<polygon points="10,16 54,16 54,44 48,50 10,50"/><line x1="18" y1="26" x2="46" y2="26"/><line x1="18" y1="33" x2="38" y2="33"/>',
        '<rect x="14" y="40" width="10" height="5"/>'),
     ("drive-removable-media", "drive-removable-media-usb", "drive-removable-media-usb-pendrive", "media-flash"): icon(
        '<polygon points="20,22 44,22 44,54 26,54 20,48"/><rect x="25" y="8" width="14" height="14"/>',
        '<rect x="28" y="12" width="3" height="4"/><rect x="33" y="12" width="3" height="4"/><rect x="26" y="34" width="12" height="5"/>'),
     ("media-optical", "drive-optical", "media-optical-cd", "media-optical-dvd"): icon(
        '<circle cx="32" cy="32" r="22"/><circle cx="32" cy="32" r="6"/>', '<polygon points="32,10 32,20 44,26 52,18"/>'),
     ("computer", "computer-desktop"): icon('<rect x="8" y="12" width="48" height="32"/><line x1="32" y1="44" x2="32" y2="52"/><line x1="18" y1="53" x2="46" y2="53"/>',
                                           '<rect x="44" y="38" width="8" height="3"/>'),
     ("computer-laptop", "laptop"): icon('<rect x="12" y="14" width="40" height="28"/><polygon points="6,46 58,46 54,52 10,52"/>', '<rect x="28" y="46" width="8" height="3"/>'),
     ("pda",): icon('<polygon points="20,6 44,6 44,54 38,58 20,58"/><line x1="20" y1="14" x2="44" y2="14"/><line x1="20" y1="48" x2="44" y2="48"/>',
                                         '<rect x="28" y="51" width="8" height="3"/>'),
     ("input-keyboard",): icon('<rect x="6" y="18" width="52" height="28"/>', '<rect x="20" y="37" width="24" height="4"/>',
        ''.join(f'<rect x="{12 + i * 8}" y="{24 + j * 6}" width="4" height="3"/>' for i in range(6) for j in range(2))),
     ("input-mouse",): icon('<path d="M20 22 a12 12 0 0 1 24 0 v18 a12 12 0 0 1 -24 0 z"/><line x1="32" y1="10" x2="32" y2="26"/><line x1="20" y1="26" x2="44" y2="26"/>',
                            '<rect x="30" y="14" width="4" height="8"/>'),
     ("audio-headphones-generic",): icon('<path d="M12 40 v-8 a20 20 0 0 1 40 0 v8"/><rect x="10" y="38" width="10" height="16"/><rect x="44" y="38" width="10" height="16"/>',
                                                 '<rect x="12" y="44" width="6" height="8"/>'),
     ("camera-photo-generic",): icon('<polygon points="8,20 22,20 26,14 38,14 42,20 56,20 56,50 8,50"/><circle cx="32" cy="35" r="9"/>', '<rect x="46" y="24" width="6" height="4"/>'),
     ("printer-generic",): icon('<rect x="8" y="24" width="48" height="20"/><polyline points="18,24 18,10 46,10 46,24"/><rect x="18" y="38" width="28" height="16"/>',
                        '<rect x="46" y="29" width="5" height="4"/>'),
     ("network-card",): icon('<rect x="14" y="16" width="36" height="28"/><polyline points="24,44 24,54 40,54 40,44"/>',
                                             '<rect x="20" y="22" width="4" height="8"/><rect x="28" y="22" width="4" height="8"/><rect x="36" y="22" width="4" height="8"/>'),
     ("battery-generic",): icon('<rect x="8" y="20" width="44" height="24"/><line x1="56" y1="28" x2="56" y2="36"/>', '<rect x="13" y="25" width="22" height="14"/>'),
     ("video-display",): icon('<rect x="8" y="12" width="48" height="32"/><line x1="32" y1="44" x2="32" y2="52"/><line x1="18" y1="53" x2="46" y2="53"/>'),
    }

# ================================================================ типы файлов: лист со срезанным углом
DOC = '<polygon points="12,6 40,6 52,18 52,58 12,58"/><polyline points="40,6 40,18 52,18"/>'
DOC_TAB = '<polygon points="40,6 52,18 40,18"/>'
def doc(ink="", acc="", fill=""):
    return icon(DOC + ink, DOC_TAB + acc, fill)
def lines(n=3, y0=28, x0=19, x1=45, step=7, last=None):
    out = ""
    for i in range(n):
        xe = last if (last and i == n - 1) else x1
        out += f'<line x1="{x0}" y1="{y0 + i * step}" x2="{xe}" y2="{y0 + i * step}"/>'
    return out

def make_mimetypes(doc=doc):
    code = doc('<polyline points="26,32 19,39 26,46"/><polyline points="38,32 45,39 38,46"/>')
    return {
     ("text-plain", "text-x-generic", "text-x-log", "text-x-readme", "text-x-changelog", "text-x-copying", "text-x-authors"):
        doc(lines(4, 26, last=34)),
     ("text-markdown", "text-x-markdown"): doc('<polyline points="18,48 18,30 25,39 32,30 32,48"/><line x1="41" y1="30" x2="41" y2="46"/><polyline points="36,41 41,47 46,41"/>'),
     ("text-html", "application-xhtml+xml", "text-x-html"): doc('<circle cx="32" cy="38" r="12"/><ellipse cx="32" cy="38" rx="5" ry="12"/><line x1="20" y1="38" x2="44" y2="38"/>'),
     ("text-x-script", "application-x-shellscript", "text-x-python", "text-x-python3", "text-x-csrc", "text-x-c++src", "text-x-chdr",
      "text-x-c++hdr", "text-x-java", "application-javascript", "text-javascript", "text-x-rust", "text-x-go", "text-x-makefile",
      "text-x-cmake", "application-x-perl", "application-x-ruby", "text-x-lua", "application-x-php", "text-css", "text-x-qml",
      "application-typescript", "text-x-sql", "application-sql"): code,
     ("application-json", "application-xml", "text-xml", "application-x-yaml", "application-yaml", "text-x-yaml", "application-toml",
      "text-x-toml", "application-x-desktop-config", "text-x-ini"):
        doc('<path d="M27 30 h-3 a3 3 0 0 0 -3 3 v2 l-3 3 l3 3 v2 a3 3 0 0 0 3 3 h3"/><path d="M37 30 h3 a3 3 0 0 1 3 3 v2 l3 3 l-3 3 v2 a3 3 0 0 1 -3 3 h-3"/>'),
     ("text-csv", "text-tab-separated-values"): doc('<rect x="18" y="26" width="28" height="24"/><line x1="18" y1="34" x2="46" y2="34"/>'
                                                    '<line x1="18" y1="42" x2="46" y2="42"/><line x1="30" y1="26" x2="30" y2="50"/>'),
     ("application-pdf", "application-x-pdf", "application-postscript"): doc(lines(2, 26, last=38), '<rect x="18" y="38" width="28" height="12"/>'),
     ("image-x-generic", "image-png", "image-jpeg", "image-gif", "image-webp", "image-bmp", "image-tiff", "image-x-icon", "image-heif",
      "image-avif", "image-jxl", "image-x-xcf", "image-x-krita", "image-vnd.microsoft.icon"):
        doc('<polyline points="18,50 27,38 33,45 38,40 46,50"/>', '<rect x="20" y="26" width="6" height="6"/>'),
     ("image-svg+xml", "image-svg+xml-compressed", "image-x-eps"): doc('<path d="M18 48 c4 -20 24 -20 28 -18"/><rect x="16" y="45" width="5" height="5"/><rect x="43" y="27" width="5" height="5"/>'),
     ("video-x-generic", "video-mp4", "video-x-matroska", "video-webm", "video-x-msvideo", "video-quicktime", "video-mpeg", "video-ogg"):
        doc('<rect x="18" y="28" width="28" height="22"/>', '<polygon points="28,33 28,45 38,39"/>'),
     ("audio-x-generic", "audio-mpeg", "audio-flac", "audio-x-flac", "audio-x-wav", "audio-wav", "audio-ogg", "audio-x-vorbis+ogg",
      "audio-x-opus+ogg", "audio-aac", "audio-mp4", "audio-x-m4a", "audio-x-mpegurl", "audio-x-scpls"):
        doc('<polyline points="28,48 28,30 42,27 42,45"/>', '', '<rect x="21" y="44" width="8" height="6"/><rect x="35" y="41" width="8" height="6"/>'),
     ("package-x-generic", "application-zip", "application-x-tar", "application-x-compressed-tar", "application-x-7z-compressed",
      "application-x-rar", "application-vnd.rar", "application-gzip", "application-x-gzip", "application-x-bzip", "application-x-bzip2",
      "application-x-bzip-compressed-tar", "application-x-xz", "application-x-xz-compressed-tar", "application-zstd",
      "application-x-zstd-compressed-tar", "application-x-lzma", "application-x-archive", "application-x-cpio", "application-java-archive",
      "application-x-alpm-package", "application-x-arch-package", "application-vnd.debian.binary-package", "application-x-deb",
      "application-x-rpm", "application-x-flatpak", "application-vnd.flatpak.ref", "application-vnd.appimage", "application-x-appimage"):
        doc('<rect x="18" y="28" width="28" height="22"/><line x1="18" y1="34" x2="46" y2="34"/>',
            '<rect x="29" y="28" width="6" height="6"/><rect x="29" y="38" width="6" height="3"/><rect x="29" y="44" width="6" height="3"/>'),
     ("application-x-cd-image", "application-x-iso9660-image", "application-x-raw-disk-image", "application-x-qemu-disk"):
        doc('<circle cx="32" cy="38" r="12"/><circle cx="32" cy="38" r="3"/>', '<polygon points="32,26 32,33 39,35 43,29"/>'),
     ("x-office-document", "application-vnd.oasis.opendocument.text", "application-msword", "application-rtf", "text-rtf",
      "application-vnd.openxmlformats-officedocument.wordprocessingml.document", "application-vnd.oasis.opendocument.text-template"):
        doc(lines(3, 34, last=36), '<rect x="18" y="24" width="18" height="5"/>'),
     ("x-office-spreadsheet", "application-vnd.oasis.opendocument.spreadsheet", "application-vnd.ms-excel",
      "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet"):
        doc('<rect x="18" y="26" width="28" height="24"/><line x1="18" y1="34" x2="46" y2="34"/><line x1="18" y1="42" x2="46" y2="42"/>'
            '<line x1="27" y1="26" x2="27" y2="50"/><line x1="36" y1="26" x2="36" y2="50"/>', '<rect x="36" y="42" width="10" height="8"/>'),
     ("x-office-presentation", "application-vnd.oasis.opendocument.presentation", "application-vnd.ms-powerpoint",
      "application-vnd.openxmlformats-officedocument.presentationml.presentation"):
        doc('<rect x="17" y="27" width="30" height="20"/><line x1="32" y1="47" x2="32" y2="52"/>',
            '<rect x="21" y="38" width="5" height="6"/><rect x="29" y="34" width="5" height="10"/><rect x="37" y="31" width="5" height="13"/>'),
     ("font-x-generic", "font-ttf", "font-otf", "font-woff", "font-woff2", "application-x-font-ttf", "application-x-font-otf", "application-vnd.ms-opentype"):
        doc('<polyline points="20,50 30,26 34,26 44,50"/><line x1="24" y1="42" x2="40" y2="42"/>'),
     ("application-x-executable", "application-x-sharedlib", "application-x-object", "application-x-pie-executable", "application-x-elf"):
        doc('<polygon points="32,27 42,33 42,45 32,51 22,45 22,33"/>', '<rect x="29" y="36" width="6" height="6"/>'),
     ("application-x-desktop", "application-x-kde-desktop"): doc('<rect x="18" y="28" width="28" height="20"/>', '<rect x="18" y="28" width="28" height="5"/>'),
     ("application-x-bittorrent",): doc('<line x1="26" y1="28" x2="26" y2="48"/><polyline points="20,34 26,28 32,34"/><line x1="38" y1="28" x2="38" y2="48"/><polyline points="32,42 38,48 44,42"/>'),
     ("application-epub+zip", "application-x-mobipocket-ebook", "application-x-fictionbook+xml", "application-vnd.amazon.mobi8-ebook", "application-x-cbz", "application-x-cbr"):
        doc('<path d="M18 30 c5 -2 10 -2 14 2 c4 -4 9 -4 14 -2 v18 c-5 -2 -10 -2 -14 2 c-4 -4 -9 -4 -14 -2 z"/><line x1="32" y1="32" x2="32" y2="50"/>'),
     ("application-x-sqlite3", "application-vnd.sqlite3", "application-x-sqlite2"):
        doc('<ellipse cx="32" cy="29" rx="12" ry="4"/><path d="M20 29 v17 c0 5 24 5 24 0 v-17"/><path d="M20 38 c0 5 24 5 24 0"/>'),
     ("text-calendar", "text-x-vcalendar"): doc('<rect x="18" y="28" width="28" height="22"/><line x1="18" y1="35" x2="46" y2="35"/>', '<rect x="34" y="40" width="7" height="6"/>'),
     ("text-vcard", "text-x-vcard", "text-directory"): doc('<circle cx="32" cy="34" r="5"/><path d="M21 50 c1 -10 21 -10 22 0"/>'),
     ("application-octet-stream", "unknown", "application-x-zerosize"):
        doc('<path d="M27 33 a5 5 0 1 1 7 4.5 c-1.5 0.8 -2 1.8 -2 3.5"/>', '<rect x="30" y="45" width="4" height="4"/>'),
     ("application-x-trash",): doc('<line x1="20" y1="30" x2="44" y2="30"/><path d="M23 30 l2 20 h14 l2 -20"/>'),
     ("application-x-theme", "application-x-plasma"): doc('<polygon points="20,48 32,26 44,48"/>', '<rect x="29" y="40" width="6" height="5"/>'),
     ("inode-symlink",): doc('<path d="M20 48 v-8 a8 8 0 0 1 8 -8 h14"/><polyline points="37,27 43,32 37,37"/>'),
     ("x-scheme-handler", "text-x-url", "application-x-mswinurl"): doc('<path d="M28 38 l8 -8 a5 5 0 0 1 7 7 l-5 5"/><path d="M36 38 l-8 8 a5 5 0 0 1 -7 -7 l5 -5"/>'),
     ("application-x-ms-dos-executable", "application-x-msi", "application-x-ms-shortcut", "application-x-msdownload"):
        doc('<rect x="19" y="27" width="11" height="11"/><rect x="34" y="27" width="11" height="11"/><rect x="19" y="41" width="11" height="9"/><rect x="34" y="41" width="11" height="9"/>'),
    }


# ================================================================ трей (status): сетка 22×22, линии 2 px по целым пикселям
# Монохром цветом текста панели (ColorScheme-Text), приглушённые части — прозрачность 0,3, метки — жёлтым
# (ColorScheme-Highlight), критическое — красным (ColorScheme-NegativeText). Каждый значок — и с суффиксом -symbolic.
def tray(body):
    st = STYLE.replace("</style>", ".ColorScheme-NegativeText{color:#E5484D}</style>") if STYLE else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 22" width="22" height="22">{st}{body}</svg>'
def T(parts, op=1):   # сплошные фигуры цветом текста
    return f'<g class="ColorScheme-Text" fill="currentColor"' + (f' fill-opacity="{op}"' if op != 1 else "") + f'>{parts}</g>'
def TS(parts, op=1):  # контуры цветом текста
    return (f'<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" stroke-linejoin="miter"'
            + (f' stroke-opacity="{op}"' if op != 1 else "") + f'>{parts}</g>')
def HL(parts): return f'<g class="ColorScheme-Highlight" fill="currentColor">{parts}</g>'
def NEG(parts): return f'<g class="ColorScheme-NegativeText" fill="currentColor">{parts}</g>'
def r(x, y, w, h): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>'
SLASH = '<polygon points="3,4 4,3 19,18 18,19"/>'

# --- Wi-Fi: угловые «шевроны» вместо дуг, точка внизу; уровень 0..4
WIFI = ['<polyline points="2,9 11,3 20,9"/>', '<polyline points="5,12 11,8 17,12"/>', '<polyline points="8,15 11,13 14,15"/>']
def wifi(level, extra=""):
    on = "".join(WIFI[3 - level:]) if level > 0 else ""
    off = "".join(WIFI[:3 - level]) if level < 3 else ""
    return tray(TS(off, 0.3) + TS(on) + T(r(10, 17, 2, 2)) + extra)
# --- сотовая/проводная/VPN
def bars(level):
    return tray("".join(T(r(3 + i * 5, 17 - (i + 1) * 4, 3, (i + 1) * 4 + 1), 1 if i < level else 0.3) for i in range(4)))
WIRED = TS('<rect x="4" y="5" width="14" height="10"/><polyline points="8,15 8,18 14,18 14,15"/>') + T(r(7, 8, 2, 3) + r(10, 8, 2, 3) + r(13, 8, 2, 3))
VPN = TS('<rect x="5" y="10" width="12" height="9"/><path d="M8 10 v-3 a3 3 0 0 1 6 0 v3"/>') + HL(r(10, 13, 2, 3))
PLANE = T('<polygon points="10,2 12,2 12,8 20,13 20,15 12,12 12,17 15,19 15,20 7,20 7,19 10,17 10,12 2,15 2,13 10,8"/>')

# --- звук: угловой динамик + столбики громкости (вместо дуг)
SPK = '<polygon points="2,8 6,8 11,3 11,19 6,14 2,14"/>'
def vol(n, warn=False, muted=False):
    b = T(SPK)
    if muted:
        return tray(b + T('<polygon points="13,8 14,7 20,13 19,14"/><polygon points="19,7 20,8 14,14 13,13"/>'))
    b += "".join(T(r(13 + i * 3, 11 - (i + 1) * 2, 2, (i + 1) * 4), 1 if i < n else 0.3) for i in range(3))
    if warn: b += HL(r(13, 18, 8, 2))
    return tray(b)

# --- батарея: корпус со срезанным углом, заливка по уровню; низкий — красным, заряд — жёлтым
def battery(pct, charging=False, missing=False):
    # Корпус выше прежнего (внутри 12×10 px), чтобы молния помещалась внутрь, как в Android.
    # Молния делится по краю заливки: над заливкой — чёрная, на пустой части — цветом текста.
    body = TS('<polygon points="2,5 17,5 17,17 15,19 2,19"/>') + T(r(18, 9, 2, 6))
    if missing:
        return tray(body + T(r(9, 8, 2, 5) + r(9, 14, 2, 2)))
    # заливка с зазором 1 px от рамки со всех сторон (внутри x 4..15, y 7..17) и со срезанным
    # нижним правым углом параллельно срезу корпуса — иначе полная батарея упиралась в рамку
    w = round(11 * pct / 100)
    if w:
        xe = 4 + w
        if xe > 13:
            fill = f'<polygon points="4,7 {xe},7 {xe},{30 - xe} 13,17 4,17"/>'
        else:
            fill = r(4, 7, w, 10)
        body += HL(fill) if charging else (NEG(fill) if pct <= 10 else T(fill))
    if charging:
        bolt = '<polygon points="11,7 6,13 9,13 8,17 14,11 11,11 12,7"/>'
        x = 4 + w
        defs = (f'<defs><clipPath id="on"><rect x="0" y="0" width="{x}" height="22"/></clipPath>'
                f'<clipPath id="off"><rect x="{x}" y="0" width="{22 - x}" height="22"/></clipPath></defs>')
        body += defs + f'<g clip-path="url(#off)">{T(bolt)}</g>' + f'<g clip-path="url(#on)" fill="#0F0F10">{bolt}</g>'
    elif pct <= 10:
        body += NEG(r(9, 1, 2, 2))
    return tray(body)

# --- Bluetooth: угловая руна
RUNE = '<polyline points="5,7 15,15 11,19 11,3 15,7 5,15"/>'
def bt(state):
    if state == "off": return tray(TS(RUNE, 0.3) + T(SLASH))
    if state == "connected": return tray(TS(RUNE) + HL(r(17, 9, 3, 3)))
    return tray(TS(RUNE))

def make_status():
    S = {}
    def add(names, svgtxt):
        for n in names:
            S[n] = svgtxt; S[n + "-symbolic"] = svgtxt
    # Wi-Fi
    lv = {"none": 0, "weak": 1, "ok": 2, "good": 2, "excellent": 3}
    for k, l in lv.items():
        add([f"network-wireless-signal-{k}"], wifi(l))
    for pct, l in ((0, 0), (20, 1), (25, 1), (40, 1), (50, 2), (60, 2), (75, 3), (80, 3), (100, 3)):
        add([f"network-wireless-connected-{pct:02d}" if pct < 100 else "network-wireless-connected-100",
             f"network-wireless-{pct}", f"network-wireless-{pct}-locked"], wifi(l))
    add(["network-wireless", "network-wireless-online", "network-wireless-on"], wifi(3))
    add(["network-wireless-disconnected", "network-wireless-offline", "network-wireless-off", "network-wireless-0-locked"], wifi(0, T(SLASH)))
    add(["network-wireless-acquiring", "network-wireless-connecting"], wifi(0, HL(r(10, 17, 2, 2))))
    add(["network-wireless-hotspot"], wifi(3, HL(r(16, 2, 4, 4))))
    add(["network-wireless-connected-limited", "network-limited", "network-wireless-limited"], wifi(3, HL(r(17, 14, 3, 5))))
    # проводная, сотовая, VPN, режим полёта
    add(["network-wired", "network-wired-activated", "network-wired-connected", "network-connect"], tray(WIRED))
    add(["network-wired-disconnected", "network-wired-offline", "network-disconnect", "network-offline"], tray(TS('<rect x="4" y="5" width="14" height="10"/><polyline points="8,15 8,18 14,18 14,15"/>', 0.3) + T(SLASH)))
    add(["network-wired-acquiring", "network-wired-connecting"], tray(WIRED + HL(r(16, 2, 4, 3))))
    add(["network-wired-limited"], tray(WIRED + HL(r(17, 16, 3, 4))))
    for pct, l in ((0, 0), (20, 1), (40, 2), (60, 3), (80, 4), (100, 4)):
        add([f"network-mobile-{pct}"], bars(l))
    add(["network-mobile-off", "network-mobile-disconnected"], tray(bars(0)[:-6] + T(SLASH) + "</svg>"))
    add(["network-vpn", "network-vpn-connected"], tray(VPN))
    add(["network-vpn-acquiring", "network-vpn-disconnected"], tray(TS('<rect x="5" y="10" width="12" height="9"/><path d="M8 10 v-3 a3 3 0 0 1 6 0 v3"/>', 0.3)))
    add(["airplane-mode", "network-flightmode-on", "airplane-mode-on"], tray(PLANE))
    # звук
    add(["audio-volume-muted", "audio-volume-off", "audio-volume-zero"], vol(0, muted=True))
    add(["audio-volume-low"], vol(1)); add(["audio-volume-medium"], vol(2)); add(["audio-volume-high"], vol(3))
    add(["audio-volume-high-warning", "audio-volume-high-danger", "audio-volume-overamplified"], vol(3, warn=True))
    # батарея
    names = {0: ["battery-empty"], 10: ["battery-caution"], 20: ["battery-low"], 60: ["battery-good"], 100: ["battery-full"]}
    for pct in range(0, 101, 10):
        base = [f"battery-{pct:03d}"] + names.get(pct, [])
        add(base, battery(pct))
        add([n + "-charging" for n in base], battery(pct, charging=True))
    add(["battery-full-charged", "battery-100-charged"], battery(100, charging=True))
    add(["battery-missing", "battery-ac-adapter-missing"], battery(0, missing=True))
    add(["battery-ac-adapter", "ac-adapter"], tray(T('<polygon points="12,2 6,12 10,12 9,20 16,9 12,9 13,2"/>')))
    # Bluetooth
    add(["bluetooth-active", "bluetooth-online", "network-bluetooth", "preferences-system-bluetooth-activated", "bluetooth"], bt("on"))
    add(["bluetooth-paired", "network-bluetooth-activated", "bluetooth-connected"], bt("connected"))
    add(["bluetooth-disabled", "bluetooth-offline", "bluetooth-inactive", "network-bluetooth-inactive",
         "preferences-system-bluetooth-inactive", "bluetooth-hardware-disabled"], bt("off"))
    return S


# --- остальные стандартные элементы трея KDE
def sun(level):   # level: 0 — тускло, 1 — половина, 2 — ярко
    core = '<rect x="8" y="8" width="6" height="6"/>'
    rays = (r(10, 2, 2, 3) + r(10, 17, 2, 3) + r(2, 10, 3, 2) + r(17, 10, 3, 2)
            + r(4, 4, 2, 2) + r(16, 4, 2, 2) + r(4, 16, 2, 2) + r(16, 16, 2, 2))
    if level == 2: return tray(T(core) + T(rays))
    if level == 1: return tray(TS('<rect x="8" y="8" width="6" height="6"/>') + T(r(8, 8, 3, 6)) + T(rays))
    return tray(TS('<rect x="8" y="8" width="6" height="6"/>') + T(rays, 0.3))
MOON = '<polygon points="14,2 8,3 4,7 3,11 4,15 8,19 14,20 19,17 13,16 9,13 8,11 9,8 13,5 19,4"/>'
def moon(state):
    if state == "on": return tray(T(MOON) + HL(r(16, 9, 3, 3)))
    if state == "off": return tray(T(MOON, 0.3) + T(SLASH))
    return tray(T(MOON))
CLIP = TS('<polyline points="7,4 4,4 4,20 18,20 18,4 15,4"/>') + T(r(8, 2, 6, 4)) + T(r(7, 9, 8, 2) + r(7, 13, 8, 2) + r(7, 17, 5, 1))
EJECT = T('<polygon points="11,3 19,12 3,12"/>' + r(3, 15, 16, 3))
BELL = '<polygon points="6,15 6,9 9,5 13,5 16,9 16,15 18,17 4,17"/>'
def bell(state):
    b = T(r(10, 2, 2, 2)) + T(r(9, 18, 4, 2))
    if state == "off": return tray(TS(BELL, 0.3) + T(r(10, 2, 2, 2) + r(9, 18, 4, 2), 0.3) + T(SLASH))
    if state == "new": return tray(TS(BELL) + b + HL(r(15, 1, 6, 6)))
    if state == "progress": return tray(TS(BELL) + b + HL(r(8, 11, 6, 2)))
    return tray(TS(BELL) + b)
def mic(level, muted=False):
    base = (TS('<rect x="8" y="3" width="6" height="10"/><polyline points="4,9 4,16 18,16 18,9"/>')
            + T(r(10, 17, 2, 2) + r(7, 19, 8, 2)))
    if muted: return tray(f'<g opacity="0.3">{base}</g>' + T(SLASH))
    h = (0, 2, 4, 6)[level]
    return tray(base + (T(r(10, 11 - h, 2, h)) if h else ""))
ARROW = '<polygon points="10,2 12,2 12,11 16,7 17,8 11,14 5,8 6,7 10,11"/>'
def update(state):
    b = T(ARROW) + T(r(3, 17, 16, 3))
    if state == "low": b += HL(r(16, 2, 4, 4))
    if state == "high": b += NEG(r(16, 2, 4, 4))
    return tray(b)
def media(state):
    if state == "play": return tray(T('<polygon points="6,3 18,11 6,19"/>'))
    if state == "pause": return tray(T(r(5, 4, 4, 14) + r(13, 4, 4, 14)))
    return tray(T(r(5, 5, 12, 12)))
def lock_ind(ch):   # Caps/Num Lock: рамка и метка
    inner = {"caps": '<polygon points="11,5 16,11 13,11 13,15 9,15 9,11 6,11"/>',
             "num": r(9, 6, 2, 10) + r(7, 6, 3, 2) + r(7, 14, 6, 2)}[ch]
    return tray(TS('<rect x="3" y="3" width="16" height="16"/>') + T(inner) + HL(r(5, 17, 12, 1)))

def make_status_extra():
    S = {}
    def add(names, svgtxt):
        for n in names:
            S[n] = svgtxt; S[n + "-symbolic"] = svgtxt
    # яркость и ночная цветовая схема
    add(["brightness-high", "display-brightness", "display-brightness-high", "video-display-brightness", "high-brightness",
         "keyboard-brightness", "keyboard-brightness-high"], sun(2))
    add(["brightness-medium", "display-brightness-medium", "keyboard-brightness-medium"], sun(1))
    add(["brightness-low", "display-brightness-low", "display-brightness-off", "low-brightness",
         "keyboard-brightness-low", "keyboard-brightness-off"], sun(0))
    add(["redshift-status-on", "night-light", "night-light-on", "nightcolor-on"], moon("on"))
    add(["redshift-status-day", "night-light-day"], moon("idle"))
    add(["redshift-status-off", "night-light-off", "night-light-disabled", "nightcolor-off"], moon("off"))
    # буфер обмена, устройства
    add(["klipper", "klipper-symbolic-panel", "clipboard", "org.kde.klipper"], tray(CLIP))
    add(["device-notifier", "device-notifier-active", "device-notifier-panel"], tray(EJECT))
    # уведомления
    add(["notification-inactive", "notification-empty", "notifications", "notification-none"], bell("idle"))
    add(["notification-active", "notification-new", "notifications-new", "notification-unread"], bell("new"))
    add(["notification-disabled", "notifications-disabled", "notification-inactive-dnd", "notifications-dnd"], bell("off"))
    add(["notification-progress-active", "notification-progress-inactive"], bell("progress"))
    # микрофон
    add(["microphone-sensitivity-muted", "audio-input-microphone-muted", "mic-off", "microphone-disabled"], mic(0, muted=True))
    add(["microphone-sensitivity-low"], mic(1)); add(["microphone-sensitivity-medium"], mic(2))
    add(["microphone-sensitivity-high", "mic-on", "mic-ready", "audio-input-microphone-high"], mic(3))
    # обновления (Discover)
    add(["update-none"], update("none")); add(["update-low", "update-medium"], update("low"))
    add(["update-high", "system-reboot-update"], update("high"))
    # медиаплеер
    add(["media-playback-playing"], media("play")); add(["media-playback-paused"], media("pause"))
    add(["media-playback-stopped"], media("stop"))
    # индикаторы клавиатуры
    add(["input-caps-on", "capslock-enabled"], lock_ind("caps")); add(["input-num-on", "numlock-enabled"], lock_ind("num"))
    return S


# --- погода (плазмоид org.talos.weather, кнопки смены и др.): солнце — жёлтым, остальное цветом текста
SUNRAYS = (r(10, 1, 2, 3) + r(10, 18, 2, 3) + r(1, 10, 3, 2) + r(18, 10, 3, 2)
           + r(4, 4, 2, 2) + r(16, 4, 2, 2) + r(4, 16, 2, 2) + r(16, 16, 2, 2))
CL = '<polygon points="3,18 3,13 6,10 9,10 11,6 16,6 19,10 19,18"/>'          # облако
CLH = '<polygon points="3,14 3,9 6,6 9,6 11,2 16,2 19,6 19,14"/>'             # облако выше (под осадки)
CLS = '<polygon points="8,19 8,15 10,13 12,13 14,10 17,10 20,13 20,19"/>'    # облачко справа внизу
MOONS = '<polygon points="9,1 5,2 2,5 2,9 5,12 9,13 12,10 8,9 6,7 6,5 8,3 12,2"/>'   # месяц маленький
def sun_small(): return HL(r(3, 3, 6, 6)) + T(r(5, 0, 2, 2) + r(0, 5, 2, 2) + r(10, 1, 2, 2) + r(1, 10, 2, 2))
def drops(n): return T("".join(r(x, y, 2, 4) for x, y in ((6, 16), (10, 18), (14, 16), (8, 20))[:n]))
def flakes(n): return T("".join(r(x, y, 2, 2) for x, y in ((6, 17), (10, 19), (14, 17), (10, 16))[:n]))
BOLT = '<polygon points="12,13 8,18 11,18 9,22 15,16 12,16 14,13"/>'

def make_weather():
    S = {}
    def add(names, body):
        for n in names:
            S[n] = tray(body); S[n + "-symbolic"] = tray(body)
    add(["weather-clear"], HL(r(8, 8, 6, 6)) + T(SUNRAYS))
    add(["weather-clear-night"], T(MOON))
    add(["weather-few-clouds"], sun_small() + TS(CLS))
    add(["weather-few-clouds-night"], T(MOONS) + TS(CLS))
    add(["weather-clouds"], HL(r(2, 3, 5, 5)) + TS(CL))
    add(["weather-clouds-night"], T('<polygon points="6,1 3,2 1,4 1,7 3,9 6,9 4,7 4,4"/>') + TS(CL))
    add(["weather-overcast", "weather-many-clouds"], T(CL))
    add(["weather-showers", "weather-showers-day", "weather-showers-night", "weather-rain"], T(CLH) + drops(3))
    add(["weather-showers-scattered", "weather-showers-scattered-day", "weather-showers-scattered-night"], TS(CLH) + drops(2))
    add(["weather-snow", "weather-snow-day", "weather-snow-night"], T(CLH) + flakes(4))
    add(["weather-snow-scattered", "weather-snow-scattered-day", "weather-snow-scattered-night"], TS(CLH) + flakes(2))
    add(["weather-snow-rain", "weather-freezing-rain", "weather-hail"], TS(CLH) + T(r(6, 16, 2, 4) + r(14, 16, 2, 4)) + T(r(10, 18, 2, 2)))
    add(["weather-storm", "weather-storm-day", "weather-storm-night"], T(CLH) + HL(BOLT))
    add(["weather-fog", "weather-mist"], T(r(3, 6, 16, 2) + r(5, 10, 14, 2) + r(3, 14, 16, 2)) + HL(r(7, 18, 8, 2)))
    add(["weather-none-available"], TS(CL, 0.3) + T(r(10, 12, 2, 2)))
    return S

# ================================================================ сборка
CTX = {"apps": "Applications", "categories": "Applications", "places": "Places", "devices": "Devices", "mimetypes": "MimeTypes"}

def build(name, ink, acc, inherits, title):
    set_style(ink, acc)
    style = Endfield(name.endswith("-Dark")) if name in VARIANTS else None
    def glyph(key):
        return style.app(key, G[key]) if style else ga(key)
    TH = os.path.join(ICONS, name)
    shutil.rmtree(TH, ignore_errors=True)
    count = 0
    def w(ctx, n, s):
        nonlocal count
        p = os.path.join(TH, ctx, "scalable", n + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
        count += 1
    for g, names in APPS.items():
        for n in names: w("apps", n, glyph(g))
    for g, names in CATS.items():
        for n in names: w("categories", n, glyph(g))
    for g, names in SETTINGS.items():
        for n in names: w("apps", n, glyph(g))
    # аватар по умолчанию: без плитки и рамки — KDE сам обрезает аватар кругом и рисует круглую рамку;
    # силуэт в центре, целиком внутри вписанного круга
    avatar = icon("", '<rect x="27" y="44" width="10" height="4"/>',
                  '<rect x="24" y="15" width="16" height="16"/><polygon points="14,52 18,40 24,36 40,36 46,40 50,52"/>')
    for n in ("user-identity", "avatar-default", "user-avatar", "user-default-avatar"):
        w("apps", n, style.avatar() if style else avatar)
    logo = style.logo() if style else LOGO()
    for n in ("talos-os", "start-here-kde-plasma", "start-here-kde", "start-here", "distributor-logo", "distributor-logo-archlinux"):
        w("apps", n, logo)
    if style:
        w("apps", "talos-onboarding", logo)
        places = make_places(style.device, lambda *args: style.folder("", *args))
        devices = make_devices(style.device)
        docs = make_mimetypes(style.doc)
    else:
        places, devices, docs = make_places(), make_devices(), make_mimetypes()
    for ctx, table in (("places", places), ("devices", devices), ("mimetypes", docs)):
        for names, s in table.items():
            if style and ctx == "places" and names[0] in FOLDER_MARKS:
                s = style.folder(names[0])
            if style and ctx in ("places", "devices"):
                s = style.hardware(names[0], s)
            for n in names:
                w("mimetypes" if n == "inode-directory" else ctx, n, s)
    for n, txt in {**make_status(), **make_status_extra(), **make_weather()}.items():
        p = os.path.join(TH, "status", "22", n + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        count += 1
    dirs = [f"{c}/scalable" for c in ("apps", "categories", "places", "devices", "mimetypes")] + ["status/22"]
    idx = (f"[Icon Theme]\nName={title}\nComment=Outlined industrial icons with a signal-yellow accent\nInherits={inherits}\n"
           "# значки Breeze перекрашиваются под фон (вход, выход, блокировка) только при FollowsColorScheme=true\n"
           "FollowsColorScheme=true\nDirectories=" + ",".join(dirs) + "\n\n")
    for d in dirs:
        if d == "status/22":       # значки трея нарисованы под 22 px (чётко на 16–24 px, крупнее — масштабируются)
            idx += f"[{d}]\nSize=22\nMinSize=16\nMaxSize=256\nType=Scalable\nContext=Status\n\n"
        else:
            idx += f"[{d}]\nSize=64\nMinSize=8\nMaxSize=512\nType=Scalable\nContext={CTX[d.split('/')[0]]}\n\n"
    if style:
        idx = idx.replace("Outlined industrial icons with a signal-yellow accent",
                          "Endfield · Graphite panels and signal-yellow cargo folders")
    with open(os.path.join(TH, "index.theme"), "w", encoding="utf-8", newline="\n") as f:
        f.write(idx)
    if style:
        install_kde(TH, False, style.dark)
    return sum(len(files) for _, _, files in os.walk(TH)) - 1

if __name__ == "__main__":
    for name, (ink, acc, inh, title) in VARIANTS.items():
        print(name, "файлов:", build(name, ink, acc, inh, title))
    HI = os.path.join(ICONS, "hicolor", "scalable", "apps"); os.makedirs(HI, exist_ok=True)
    with open(os.path.join(HI, "talos-os.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(Endfield(False).logo())
