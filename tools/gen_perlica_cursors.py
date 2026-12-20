#!/usr/bin/env python3
"""Render native Xcursor files from vector shapes. Run with PySide6 on little-endian hosts."""
from pathlib import Path
import struct
import sys
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parents[1] / "pkg/data/icons/Talos-Perlica-Cursors"
SIZES = (24, 32, 40, 48, 64, 96)
IMAGE = 0xfffd0002
INK, WHITE, VIOLET = "#19192A", "#FAF9FF", "#C4AEFF"

def shape(d, fill=INK, stroke=WHITE, sw=1.6):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'

def bolt(x, y, s=1):
    return f'<g transform="translate({x} {y}) scale({s})">' + shape("M0-6H5L1-1H5L-4 7-1 1H-5Z", "#FFD448", INK, 1) + "</g>"

def render(body, size):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">{body}</svg>'
    renderer = QSvgRenderer(svg.encode())
    assert renderer.isValid()
    im = QImage(size * 3, size * 3, QImage.Format_ARGB32_Premultiplied)
    im.fill(0)
    painter = QPainter(im)
    renderer.render(painter)
    painter.end()
    from PySide6.QtCore import Qt
    im = im.scaled(size, size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation).convertToFormat(QImage.Format_ARGB32_Premultiplied)
    return bytes(im.constBits())

def cursor(aliases, x, y, body):
    assert sys.byteorder == "little"
    pos = 16 + 12 * len(SIZES)
    toc, chunks = [], []
    for size in SIZES:
        data = render(body, size)
        toc.append(struct.pack("<3I", IMAGE, size, pos))
        chunk = struct.pack("<9I", 36, IMAGE, size, 1, size, size, round(x*size/32), round(y*size/32), 0) + data
        chunks.append(chunk)
        pos += len(chunk)
    raw = struct.pack("<4s3I", b"Xcur", 16, 0x10000, len(SIZES)) + b"".join(toc + chunks)
    for name in aliases.split():
        (ROOT / "cursors" / name).write_bytes(raw)

def build():
    (ROOT / "cursors").mkdir(parents=True, exist_ok=True)
    (ROOT / "index.theme").write_text("[Icon Theme]\nName=Talos · Perlica Cursors\nComment=Electric feather pointers for Talos OS\nInherits=breeze_cursors\n", encoding="utf-8", newline="\n")
    arrow = (shape("M3 2 28 16 15 18 21 28 15 30 9 20 3 26Z")
             + shape("M6 7 19 15H11L6 20Z", VIOLET, "none")
             + shape("M12 19 14 19 19 27 16 28Z", "#FFD448", "none"))
    cursor("left_ptr arrow default top_left_arrow", 3, 2, arrow)
    # Display the same vector as a static preview in the first-run window.
    dest = ROOT.parents[1] / "share/talos/onboarding/Pointer.svg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">{arrow}</svg>\n', encoding="utf-8", newline="\n")
    cursor("pointer hand hand1 hand2 pointing_hand", 12, 4,
           shape("M10 17V6C10 2 15 2 15 6V13Q19 10 20 14Q23 12 24 16Q29 14 28 20L25 29H12L4 18Q3 13 7 15Z") + bolt(18, 21, .8))
    cursor("xterm text ibeam", 16, 16, shape("M9 3H23V7H18V25H23V29H9V25H14V7H9Z") + bolt(16, 16, .86))
    cursor("cross crosshair tcross", 16, 16, shape("M14 2H18V11H14ZM14 21H18V30H14ZM2 14H11V18H2ZM21 14H30V18H21Z") + bolt(16, 16, .62))
    cursor("wait watch", 16, 16, shape("M16 2 28 16 16 30 4 16Z") + bolt(16, 16, 1.65))
    cursor("progress left_ptr_watch half-busy", 3, 2, arrow + bolt(24, 8, 1.1))
    cursor("help question_arrow whats_this", 3, 2, arrow + shape("M20 6Q24-1 29 5Q30 8 26 10V12H22V9L25 6Q24 5 23 7Z", VIOLET, INK, 1))
    cursor("forbidden not-allowed no-drop crossed_circle", 16, 16, shape("M16 2A14 14 0 1 1 15.99 2Z") + shape("M8 11 11 8 24 21 21 24Z", "#FF777B", "none"))
    move = shape("M16 1 23 9H19V13H23V9L31 16 23 23V19H19V23H23L16 31 9 23H13V19H9V23L1 16 9 9V13H13V9H9Z")
    cursor("move fleur all-scroll size_all", 16, 16, move + bolt(16, 16, .75))
    span = shape("M1 16 10 8V13H22V8L31 16 22 24V19H10V24Z") + bolt(16, 16, .8)
    for rot, names in [(0, "ew-resize size_hor h_double_arrow e-resize w-resize left_side right_side col-resize sb_h_double_arrow split_h"),
                       (90, "ns-resize size_ver v_double_arrow n-resize s-resize top_side bottom_side row-resize sb_v_double_arrow split_v"),
                       (45, "nwse-resize size_fdiag nw-resize se-resize top_left_corner bottom_right_corner"),
                       (-45, "nesw-resize size_bdiag ne-resize sw-resize top_right_corner bottom_left_corner")]:
        cursor(names, 16, 16, f'<g transform="rotate({rot} 16 16)">{span}</g>')

if __name__ == "__main__":
    build()
