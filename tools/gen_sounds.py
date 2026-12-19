#!/usr/bin/env python3
"""Звуковая тема Talos OS: «грубая-но-стильная» техно-эстетика Endfield —
короткие металлические «шинги», кристальные блипы, механические щелчки.
Всё синтезируется с нуля (numpy), никаких сэмплов из игры."""
import os, shutil, subprocess, wave
import numpy as np

SR = 44100
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "pkg", "data", "sounds", "talos", "stereo")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def t(d): return np.arange(int(SR*d)) / SR

def env(n, a=0.002, decay=6.0):
    e = np.exp(-decay * np.linspace(0, 1, n))
    k = max(1, int(SR*a)); e[:k] *= np.linspace(0, 1, k)
    return e

def tone(f, d, wave="sine", vol=0.5, decay=6.0, a=0.002, fm=0.0, fmr=2.0, glide=None):
    x = t(d)
    fr = f if glide is None else np.linspace(f, glide, len(x))
    ph = 2*np.pi*np.cumsum(np.broadcast_to(fr, x.shape))/SR
    if fm: ph = ph + fm*np.sin(fmr*ph)
    if wave == "sine": s = np.sin(ph)
    elif wave == "tri": s = 2/np.pi*np.arcsin(np.sin(ph))
    elif wave == "sq":  s = np.sign(np.sin(ph))*0.6 + 0.4*np.sin(ph)
    else:               s = 2*((ph/(2*np.pi)) % 1) - 1
    return vol * s * env(len(x), a, decay)

def shing(f, d=0.35, vol=0.4, decay=7.0):
    """металлический «шинг»: неупорядоченные обертоны, как у колокольчика/металла"""
    ratios = [1.0, 2.76, 5.40, 8.93]; amps = [1.0, 0.55, 0.30, 0.15]
    s = sum(a*tone(f*r, d, "sine", 1.0, decay + i*2.5) for i, (r, a) in enumerate(zip(ratios, amps)))
    return vol * s / sum(amps)

def click(d=0.012, vol=0.5, hp=0.9):
    n = int(SR*d); x = rng.standard_normal(n)
    x = np.diff(x, prepend=0) * hp + x*(1-hp)
    return vol * x * np.exp(-np.linspace(0, 8, n))

def thud(f=70, d=0.18, vol=0.7):
    return seq((0, tone(f*2, d, "sine", vol, 9, glide=f)), (0, click(0.01, vol*0.4)))

def noise_sweep(d=0.25, vol=0.3, down=True):
    n = int(SR*d); x = rng.standard_normal(n); out = np.zeros(n)
    a = 0.02 if down else 0.3
    cutoff = np.linspace(0.6, 0.02, n) if down else np.linspace(0.02, 0.6, n)
    y = 0
    for i in range(n):                        # простой 1-полюсный НЧ-фильтр с переменной частотой среза
        y += cutoff[i] * (x[i] - y); out[i] = y
    return vol * out * env(n, 0.005, 3.5)

def seq(*parts, gap=0.0):
    """parts: (start_sec, signal)"""
    L = max(int(SR*s) + len(x) for s, x in parts)
    o = np.zeros(L)
    for s, x in parts:
        i = int(SR*s); o[i:i+len(x)] += x
    return o

def echo(x, delay=0.11, fb=0.35, taps=3):
    o = np.concatenate([x, np.zeros(int(SR*delay*taps))])
    for k in range(1, taps+1):
        i = int(SR*delay*k); o[i:i+len(x)] += x * (fb**k)
    return o

def stereo(x, width=0.012):
    x = x / max(1e-9, np.max(np.abs(x))) * 0.85
    d = int(SR*width)
    l = np.concatenate([x, np.zeros(d)]); r = np.concatenate([np.zeros(d), x])
    return np.stack([l, r], axis=1)

def save(name, x):
    s = stereo(x)
    s[-200:] *= np.linspace(1, 0, 200)[:, None]       # антиклик
    pcm = (s * 32767).astype("<i2")
    wavp = os.path.join(OUT, name + ".wav")
    with wave.open(wavp, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    if shutil.which("ffmpeg"):
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wavp, "-c:a", "libvorbis", "-q:a", "4",
                            os.path.join(OUT, name + ".oga")])
        if r.returncode == 0: os.remove(wavp)

# --- ноты
C5, E5, G5, C6, E6, G6 = 523.25, 659.25, 783.99, 1046.5, 1318.5, 1568.0
A4, A5, A6 = 440.0, 880.0, 1760.0

S = {}
S["bell"]                = seq((0, shing(1320, 0.28, 0.5)), (0, click(0.01, 0.3)))
S["bell-window-system"]  = S["bell"]
S["dialog-information"]  = seq((0, shing(A5, 0.22, 0.35)), (0.08, shing(E6, 0.32, 0.4)))
S["dialog-warning"]      = seq((0, tone(520, 0.14, "sq", 0.28, 5, fm=1.2)), (0.17, tone(520, 0.2, "sq", 0.28, 5, fm=1.2)))
S["dialog-warning-auth"] = seq((0, tone(660, 0.07, "tri", 0.4, 6)), (0.09, tone(990, 0.12, "tri", 0.4, 6)), (0.09, shing(1980, 0.2, 0.18)))
S["dialog-error"]        = seq((0, thud(90, 0.22, 0.7)), (0.0, tone(300, 0.28, "saw", 0.22, 5, glide=190)), (0.14, tone(210, 0.3, "saw", 0.18, 5, glide=130)))
S["window-attention"]    = seq((0, shing(1568, 0.3, 0.4)))
S["window-question"]     = seq((0, tone(659, 0.08, "tri", 0.4, 7)), (0.1, tone(880, 0.16, "tri", 0.4, 6)), (0.1, shing(1760, 0.22, 0.18)))
S["message"]             = seq((0, shing(1568, 0.25, 0.4)))
S["message-new-instant"] = echo(seq((0, shing(G6, 0.22, 0.4)), (0.07, shing(C6*2, 0.3, 0.35))), 0.13, 0.3, 2)
S["message-new-email"]   = echo(seq((0, shing(C6, 0.2, 0.35)), (0.09, shing(E6, 0.2, 0.35)), (0.18, shing(G6, 0.35, 0.4))), 0.14, 0.28, 2)
S["outcome-success"]     = echo(seq((0, tone(C5, 0.1, "tri", 0.4, 6)), (0.07, tone(E5, 0.1, "tri", 0.4, 6)), (0.14, tone(G5, 0.1, "tri", 0.4, 6)),
                                    (0.21, shing(C6, 0.45, 0.5))), 0.12, 0.3, 2)
S["complete"]            = S["outcome-success"]
S["completion-success"]  = S["outcome-success"]
S["outcome-failure"]     = seq((0, tone(392, 0.14, "sq", 0.3, 5)), (0.15, tone(293.7, 0.3, "sq", 0.3, 4, fm=0.8)), (0.15, thud(80, 0.2, 0.5)))
S["completion-fail"]     = S["outcome-failure"]
S["suspend-error"]       = S["outcome-failure"]
S["desktop-login"]       = echo(seq((0.00, tone(110, 0.55, "sine", 0.45, 3, a=0.08, fm=2.0, glide=330)),
                                    (0.00, noise_sweep(0.5, 0.25, down=False)),
                                    (0.50, shing(659, 0.9, 0.45, 5)), (0.56, shing(988, 0.9, 0.35, 5)),
                                    (0.62, shing(1319, 1.1, 0.35, 5)), (0.50, click(0.012, 0.4))), 0.16, 0.3, 3)
S["desktop-logout"]      = echo(seq((0.00, shing(1319, 0.6, 0.35, 7)), (0.08, shing(988, 0.6, 0.35, 7)), (0.16, shing(659, 0.8, 0.4, 6)),
                                    (0.22, tone(330, 0.6, "sine", 0.4, 3.5, fm=1.5, glide=90)), (0.22, noise_sweep(0.5, 0.25, down=True))), 0.15, 0.25, 2)
S["service-login"]       = seq((0, shing(E6, 0.25, 0.35)), (0.08, shing(G6, 0.3, 0.35)))
S["service-logout"]      = seq((0, shing(G6, 0.25, 0.35)), (0.08, shing(E6, 0.3, 0.35)))
S["device-added"]        = seq((0, click(0.01, 0.4)), (0.02, tone(784, 0.07, "tri", 0.4, 6)), (0.1, tone(1175, 0.16, "tri", 0.4, 6)), (0.1, shing(2350, 0.2, 0.12)))
S["device-removed"]      = seq((0, click(0.01, 0.4)), (0.02, tone(1175, 0.07, "tri", 0.4, 6)), (0.1, tone(784, 0.18, "tri", 0.4, 6)))
S["power-plug"]          = seq((0, thud(120, 0.1, 0.55)), (0.04, tone(600, 0.16, "tri", 0.35, 6, glide=1400)))
S["power-unplug"]        = seq((0, thud(120, 0.1, 0.55)), (0.04, tone(1400, 0.16, "tri", 0.35, 6, glide=600)))
S["battery-low"]         = seq(*[(i*0.22, tone(880, 0.12, "sq", 0.28, 6)) for i in range(3)])
S["battery-caution"]     = seq(*[(i*0.16, tone(1000, 0.09, "sq", 0.3, 7)) for i in range(5)])
S["audio-volume-change"] = seq((0, tone(1200, 0.045, "tri", 0.5, 8)), (0, click(0.006, 0.25)))
S["camera-shutter"]      = seq((0, click(0.018, 0.7)), (0.07, click(0.03, 0.6)), (0.0, tone(180, 0.1, "sine", 0.3, 8)))
S["screen-capture"]      = S["camera-shutter"]
S["trash-empty"]         = seq((0, noise_sweep(0.35, 0.5, down=True)), (0.28, thud(60, 0.22, 0.7)))
S["network-connectivity-established"] = seq((0, tone(500, 0.18, "tri", 0.35, 5, glide=1200)), (0.16, shing(1800, 0.3, 0.3)))
S["network-connectivity-lost"]        = seq((0, tone(1200, 0.22, "tri", 0.35, 5, glide=380)), (0.18, thud(90, 0.18, 0.4)))
S["alarm-clock-elapsed"] = seq(*[(k*0.5 + i*0.13, tone(1500, 0.07, "sq", 0.3, 6)) for k in range(4) for i in range(2)])
S["phone-incoming-call"] = echo(seq(*[(k*1.0 + i*0.15, shing([E6, C6][i % 2], 0.3, 0.4)) for k in range(2) for i in range(4)]), 0.15, 0.25, 2)
S["phone-outgoing-busy"] = seq(*[(i*0.4, tone(480, 0.2, "sq", 0.25, 3)) for i in range(3)])

for k, v in S.items(): save(k, v)


# --- пасхалка: звук для talos-priestess (глубокий дрон + далёкие «шинги»)
def priestess():
    d = 6.5
    x = t(d)
    sw = np.minimum(1, x/1.6) * np.exp(-0.45*np.maximum(0, x-1.8))          # медленный подъём и затухание
    drone = sum(a*np.sin(2*np.pi*f*x + 0.4*np.sin(2*np.pi*0.23*x)) for f, a in
                [(55, 0.5), (55.4, 0.35), (82.4, 0.3), (110, 0.25), (164.8, 0.1)])
    out = 0.55 * drone * sw
    for st, f in [(0.9, 1319), (1.9, 1976), (3.0, 1568), (4.0, 2637)]:
        i = int(SR*st); sh = shing(f, 2.2, 0.22, 3.2); out[i:i+len(sh)] += sh[:len(out)-i]
    out = echo(out, 0.37, 0.4, 3)
    out = out / max(1e-9, np.max(np.abs(out)))
    save_to = os.path.join(ROOT, "pkg", "data", "share", "talos", "priestess")
    os.makedirs(save_to, exist_ok=True)
    global OUT
    old = OUT; OUT = save_to
    try: save("priestess", out * 0.8)
    finally: OUT = old
priestess()

open(os.path.join(OUT, "..", "index.theme"), "w").write("""[Sound Theme]
Name=Talos OS // Endfield Industries
Comment=Metallic shings, crystal blips, mechanical clicks
Directories=stereo
Inherits=ocean

[stereo]
OutputProfile=stereo
""")
print("sounds:", len(S), "->", OUT)
