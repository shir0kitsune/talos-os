"""Единая палитра Talos OS (стиль Endfield: бумага / чернила / жёлтый сигнал)."""
YELLOW = "#FFE600"
YELLOW_DK = "#B8A600"
INK    = "#0F0F10"
INK2   = "#1B1C1E"
INK3   = "#26272A"
PAPER  = "#EDEDE8"
PAPER2 = "#E2E2DC"
PAPER3 = "#D4D4CD"
MID    = "#8A8A86"
RED    = "#E5484D"
GREEN  = "#2FA36B"
BLUE   = "#3B82C4"

def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def kde(h):
    return ",".join(str(c) for c in rgb(h))
