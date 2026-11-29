"""Audio style-07: efek suara pop-up dari timeline (cfg["_sfx"]).

Default TANPA backsound (permintaan Zuki: musiknya mengganggu). Musik latar pizzicato + bel 112 BPM yang berganti
suasana (cfg["_mood"]) hanya dipakai kalau JSON berisi "backsound": true.
"""
import wave

import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
LOUDNESS = -16
BPM = 112
PROG = {
    "ceria": [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [57, 60, 64]), (41, [57, 60, 65])],  # C G Am F
    "tegang": [(45, [57, 60, 64]), (41, [57, 60, 65]), (38, [57, 62, 65]), (40, [56, 59, 64])],  # Am F Dm E
    "bangkit": [(41, [57, 60, 65]), (43, [59, 62, 67]), (40, [59, 64, 67]), (45, [57, 60, 64])],  # F G Em Am
    "menang": [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [57, 60, 64]), (41, [57, 60, 65])],
}
MEL = {"ceria": [72, 76, 79, 76, 74, 72, 74, 76], "menang": [79, 76, 72, 76, 79, 84, 83, 79],
       "bangkit": [69, 72, 74, 76, 74, 72, 71, 72], "tegang": [69, 0, 68, 0, 69, 0, 71, 0]}


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def filt(x, f, kind, order=2):
    b, a = butter(order, np.asarray(f, float) / (SR / 2), btype=kind)
    return lfilter(b, a, x)


def tl(d):
    return np.arange(int(d * SR)) / SR


def pizz(m, d=0.32):
    t = tl(d)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    return s * np.exp(-t / 0.09) * np.minimum(1, t / 0.004)


def bell(m, d=1.2):
    t = tl(d)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.2) + \
        0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.08)
    return s * np.exp(-t / 0.45) * np.minimum(1, t / 0.002)


def bass(m, d=0.5):
    t = tl(d)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    return s * np.exp(-t / 0.25) * np.minimum(1, t / 0.01)


def pad(ms, d):
    t = tl(d)
    s = np.zeros_like(t)
    for m in ms:
        for det in (-0.12, 0.12):
            f = mtof(m + det)
            s += 2 * ((t * f) % 1) - 1
    s = filt(s, 900, "low")
    env = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    return s * env / (2 * len(ms))


def backsound_on(cfg):
    return bool(cfg.get("backsound", False))


def audio_filter(cfg):
    """Filter audio akhir di build.py: loudnorm untuk musik; SFX saja cukup volume tetap (tidak dipompa)."""
    return None if backsound_on(cfg) else "volume=1.0"


def make_music(path, total, cuts, cfg=None, seed=21):
    cfg = cfg or {}
    rng = np.random.default_rng(seed)
    n = int((total + 2) * SR)
    L, R = np.zeros(n), np.zeros(n)

    def add(sig, t, g=1.0, pan=0.0):
        i = int(t * SR)
        if i < 0 or i >= n or g == 0:
            return
        j = min(n, i + len(sig))
        L[i:j] += sig[:j - i] * g * (1 - pan)
        R[i:j] += sig[:j - i] * g * (1 + pan)

    def noise(d, lo, hi):
        return filt(rng.uniform(-1, 1, int(d * SR)), [lo, hi], "band")

    backsound = backsound_on(cfg)
    moods = sorted(cfg.get("_mood", [(0, "ceria")]))

    def mood_at(t):
        cur = moods[0][1]
        for tm, md in moods:
            if t + 0.05 >= tm:
                cur = md
        return cur

    beat = 60 / BPM
    bar = 4 * beat
    end_t = total - 0.4
    tb, b = 0.0, 0
    kick_t = tl(0.3)
    kick = np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-kick_t / 0.025)) / SR) * np.exp(-kick_t / 0.14)
    while backsound and tb < end_t:
        md = mood_at(tb)
        root, ch = PROG[md][b % 4]
        hook = tb < (cuts[0] if cuts else 0)
        g = 0.55 if hook else 1.0
        add(bass(root, beat * 1.8), tb, 0.30 * g)
        add(bass(root, beat * 1.8), tb + 2 * beat, 0.22 * g)
        if md == "tegang":
            add(pad([m - 12 for m in ch], bar + 0.3), tb, 0.10)
            for i in range(8):  # jam berdetak
                tt = tb + i * beat / 2
                add(noise(0.02, 2500, 8000) * np.exp(-tl(0.02) / 0.004), tt, 0.10 if i % 2 else 0.16, pan=0.3)
            for i, m in enumerate(MEL[md]):
                if m:
                    add(pizz(m, 0.4), tb + i * beat / 2, 0.10, pan=-0.2)
            add(kick, tb, 0.35)
        else:
            # pizz arpeggio 8-an
            pat = [0, 1, 2, 1, 0, 2, 1, 2]
            for i, j in enumerate(pat):
                add(pizz(ch[j] + 12), tb + i * beat / 2, 0.12 * g * (1.0 if i % 2 == 0 else 0.75), pan=-0.25)
            if not hook:
                for i in range(4):
                    add(kick, tb + i * beat, 0.42 if i in (0, 2) else (0.25 if md != "ceria" else 0.0))
                for i in (1, 3):  # snap / clap
                    sn = noise(0.12, 900, 5000) * np.exp(-tl(0.12) / 0.03)
                    add(sn, tb + i * beat, 0.22 if md in ("bangkit", "menang") else 0.14, pan=0.1)
                for i in range(8):
                    add(noise(0.03, 6000, 12000) * np.exp(-tl(0.03) / 0.008), tb + i * beat / 2,
                        0.05 if i % 2 else 0.035, pan=0.35)
                mel = MEL.get(md, MEL["ceria"])
                if md == "menang" or b % 2 == 1:
                    for i, m in enumerate(mel[(b % 2) * 4:(b % 2) * 4 + 4] if md != "menang" else mel):
                        tt = tb + i * (beat if md != "menang" else beat / 2)
                        add(bell(m), tt, 0.07 if md != "menang" else 0.06, pan=0.25)
        tb += bar
        b += 1
    if backsound:
        for m in (60, 64, 67, 72):
            add(bell(m, 2.5), end_t - 0.2, 0.08)

    # ---------------------------------------------------------- SFX
    last = {}
    for kind, t in cfg.get("_sfx", []):
        gap = {"tick": 0.06, "pop": 0.08, "notif": 0.15}.get(kind, 0.05)
        if t - last.get(kind, -9) < gap:
            continue
        if kind == "whoosh" and not backsound:  # tanpa musik: potongan adegan tidak diberi whoosh
            continue
        last[kind] = t
        if kind == "pop":
            x = tl(0.1)
            add(np.sin(2 * np.pi * np.cumsum(420 + 1100 * x / 0.1) / SR) * np.exp(-x / 0.03), t, 0.26, pan=0.1)
        elif kind == "ding":
            x = tl(1.0)
            add((np.sin(2 * np.pi * 1318 * x) + 0.6 * np.sin(2 * np.pi * 1976 * x)) * np.exp(-x / 0.28), t, 0.16)
            add((np.sin(2 * np.pi * 1976 * x) + 0.4 * np.sin(2 * np.pi * 2637 * x)) * np.exp(-x / 0.3), t + 0.09, 0.12)
        elif kind == "turun":
            x = tl(0.5)
            f = 520 * np.exp(-x / 0.35) + 140
            add(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-x / 0.2) * 0.5, t, 0.10)
        elif kind == "tick":
            add(noise(0.02, 3000, 9000) * np.exp(-tl(0.02) / 0.004), t, 0.16)
        elif kind == "notif":
            x = tl(0.25)
            add(np.sin(2 * np.pi * 988 * x) * np.exp(-x / 0.06), t, 0.18, pan=-0.1)
            add(np.sin(2 * np.pi * 1319 * x) * np.exp(-x / 0.08), t + 0.08, 0.16, pan=0.1)
        elif kind in ("whoosh", "swoosh"):
            d = 0.32 if kind == "whoosh" else 0.45
            x = tl(d)
            env = np.sin(np.pi * x / d) ** 2
            add(noise(d, 500, 5000) * env, t - d * 0.55, 0.09 if kind == "whoosh" else 0.14)
        elif kind == "stamp":
            x = tl(0.3)
            add(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(60 + 120 * np.exp(-x / 0.02)) / SR) * np.exp(-x / 0.08)), t,
                0.45)
            add(noise(0.15, 300, 4000) * np.exp(-tl(0.15) / 0.03), t, 0.3)
        elif kind == "hit":
            x = tl(0.8)
            add(np.sin(2 * np.pi * np.cumsum(40 + 90 * np.exp(-x / 0.05)) / SR) * np.exp(-x / 0.3), t, 0.45)
            add(noise(0.4, 200, 3000) * np.exp(-tl(0.4) / 0.08), t, 0.12)
        elif kind == "type":
            add(noise(0.03, 2000, 7000) * np.exp(-tl(0.03) / 0.006), t, 0.25, pan=-0.1)
        elif kind == "kaget":
            x = tl(0.35)
            add(np.sin(2 * np.pi * np.cumsum(300 + 900 * x / 0.35) / SR) * np.exp(-x / 0.15), t, 0.14)

    mix = np.stack([L, R], 1)
    mix /= max(1e-6, np.abs(mix).max()) / (0.9 if backsound else 0.7)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
