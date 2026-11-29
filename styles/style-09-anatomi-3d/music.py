"""Audio style-09 (Anatomi 3D): musik adaptif (cerah/eksplainer MAUPUN duka/empati/harapan) + foley fisik.

100% pure-NumPy (tanpa scipy, tanpa sampel pihak lain).
Menulis `music.wav` + stem `bed.wav` & `sfx.wav` supaya `voice.py` hanya mengecilkan (ducking)
musik saat narasi, sedangkan efek foley fisik tetap tajam.
"""
import math
import wave

import numpy as np

SR = 44100
LOUDNESS = -15
BPM = 104
STEP = 60.0 / BPM / 4.0

PROG = {
    # Mode ceria / rekayasa (Anatomi Skripsi, dll.)
    "cerah":   [(43, [55, 59, 62, 66]), (40, [52, 55, 59, 64]), (48, [55, 60, 64, 67]), (50, [54, 57, 62, 66])],
    "masalah": [(40, [52, 55, 59, 62]), (48, [52, 55, 60, 64]), (45, [52, 57, 60, 64]), (47, [54, 57, 59, 63])],
    "solusi":  [(48, [55, 60, 64, 67]), (50, [54, 57, 62, 66]), (47, [54, 59, 62, 66]), (40, [55, 59, 64, 67])],
    "ujian":   [(40, [52, 55, 59, 62]), (45, [52, 57, 60, 64]), (48, [52, 55, 60, 64]), (50, [54, 57, 60, 62])],
    "menang":  [(43, [55, 59, 62, 67]), (48, [55, 60, 64, 67]), (50, [54, 57, 62, 69]), (43, [59, 62, 67, 71])],
    # Mode hormat & reflektif (untuk topik sensitif / duka / bullying — TANPA drum ceria!)
    "duka":    [(40, [52, 55, 59, 64]), (36, [48, 55, 59, 64]), (45, [52, 57, 60, 64]), (47, [54, 59, 62, 66])],
    "tegang":  [(40, [52, 55, 59, 62]), (38, [50, 55, 57, 62]), (36, [48, 52, 55, 60]), (35, [47, 52, 54, 59])],
    "harapan": [(36, [55, 60, 64, 67]), (43, [55, 59, 62, 67]), (45, [55, 60, 64, 69]), (38, [54, 57, 62, 66])],
}
PENTA_G = [67, 69, 71, 74, 76, 79, 81, 83, 86]


def mtof(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def tl(d):
    return np.arange(max(1, int(d * SR)), dtype=np.float64) / SR


def fft_band(x, low=None, high=None):
    n = len(x)
    if n < 4:
        return x
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    mask = np.ones_like(f)
    if low is not None:
        mask *= 1.0 / np.sqrt(1.0 + (low / np.maximum(f, 1e-3)) ** 4)
    if high is not None:
        mask *= 1.0 / np.sqrt(1.0 + (f / max(high, 1e-3)) ** 4)
    return np.fft.irfft(X * mask, n=n)


def backsound_on(cfg):
    return bool((cfg or {}).get("backsound", True))


def audio_filter(cfg):
    return None if backsound_on(cfg) else "volume=1.0"


# ---------------------------------------------------------------- instrumen
def kalimba(m, d=0.45, vel=1.0):
    t = tl(d)
    f = mtof(m)
    s = (np.sin(2 * np.pi * f * t)
         + 0.28 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.07)
         + 0.14 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / 0.025))
    env = np.minimum(1.0, t / 0.003) * np.exp(-t / 0.18)
    return s * env * vel


def felt_piano(m, d=1.8, vel=1.0):
    """Piano felt lembut & hangat untuk topik empatik/reflektif."""
    t = tl(d + 0.35)
    f = mtof(m)
    s = (np.sin(2 * np.pi * f * t)
         + 0.22 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.45)
         + 0.06 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.15))
    env = np.minimum(1.0, t / 0.012) * np.exp(-t / 1.35) * np.clip((d + 0.35 - t) / 0.35, 0.0, 1.0)
    return s * env * vel


def rhodes(m, d=1.2, vel=1.0):
    t = tl(d + 0.25)
    f = mtof(m)
    idx = (1.1 * vel) * np.exp(-t / 0.28) + 0.15
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    env = np.minimum(1.0, t / 0.006) * np.exp(-t / 1.5) * np.clip((d + 0.25 - t) / 0.25, 0.0, 1.0)
    return s * env * vel


def bass(m, d=0.55):
    t = tl(d + 0.05)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.28 * np.sin(4 * np.pi * f * t)
    env = np.minimum(1.0, t / 0.007) * np.exp(-t / 0.55) * np.clip((d + 0.05 - t) / 0.05, 0.0, 1.0)
    return s * env


def cello_pad(ms, d):
    """Pad hangat seperti cello/string lembut tanpa bunyi kasar."""
    t = tl(d)
    s = np.zeros_like(t)
    for m in ms:
        f = mtof(m)
        vib = 1.0 + 0.0025 * np.sin(2 * np.pi * 4.2 * t)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        s += 0.72 * np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    env = np.minimum(1.0, t / 0.55) * np.minimum(1.0, np.maximum(0.0, d - t) / 0.55)
    return s * env / (1.3 * len(ms))


# ---------------------------------------------------------------- SFX kit
class Kit:
    def __init__(self, rng):
        self.rng = rng
        t = tl(0.28)
        k = np.sin(2 * np.pi * np.cumsum(52 + 115 * np.exp(-t / 0.025)) / SR) * np.exp(-t / 0.16)
        self.kick = np.tanh(1.4 * k) / np.tanh(1.4)

        t = tl(0.08)
        self.rim = (np.sin(2 * np.pi * 620 * t) * np.exp(-t / 0.012)
                    + 0.45 * fft_band(rng.uniform(-1, 1, len(t)), 1400, 5000) * np.exp(-t / 0.016))

        t = tl(0.05)
        self.shaker = fft_band(rng.uniform(-1, 1, len(t)), 5500, 13000) * np.exp(-t / 0.015)

        t = tl(0.03)
        self.tick = fft_band(rng.uniform(-1, 1, len(t)), 2400, 7500) * np.exp(-t / 0.004)

        t = tl(0.45)
        self.heart = np.sin(2 * np.pi * np.cumsum(38 + 44 * np.exp(-t / 0.035)) / SR) * np.exp(-t / 0.12)

        t = tl(0.14)
        self.block = (np.sin(2 * np.pi * np.cumsum(240 + 180 * np.exp(-t / 0.015)) / SR) * np.exp(-t / 0.045)
                      + 0.35 * fft_band(rng.uniform(-1, 1, len(t)), 400, 2200) * np.exp(-t / 0.02))

        t = tl(0.12)
        self.domino = (np.sin(2 * np.pi * 520 * t) * np.exp(-t / 0.015)
                       + 0.5 * fft_band(rng.uniform(-1, 1, len(t)), 800, 3800) * np.exp(-t / 0.022))

        t = tl(0.75)
        thud = np.sin(2 * np.pi * np.cumsum(38 + 95 * np.exp(-t / 0.04)) / SR) * np.exp(-t / 0.25)
        rubble = fft_band(rng.uniform(-1, 1, len(t)), 160, 1800) * np.exp(-t / 0.22) * (0.6 + 0.4 * np.sin(2 * np.pi * 24 * t) ** 2)
        self.crash = np.tanh(1.8 * (0.8 * thud + 0.65 * rubble))

        t = tl(0.38)
        cr = fft_band(rng.uniform(-1, 1, len(t)), 900, 4800)
        pulses = np.exp(-((t - 0.03) / 0.02) ** 2) + 0.8 * np.exp(-((t - 0.12) / 0.025) ** 2) + 0.6 * np.exp(-((t - 0.23) / 0.03) ** 2)
        self.crumble = cr * pulses * 0.9

        # Retakan kaca tajam (tangki tekanan batin)
        t = tl(0.45)
        gl = fft_band(rng.uniform(-1, 1, len(t)), 2400, 9800)
        gp = np.exp(-((t - 0.02) / 0.012) ** 2) + 0.85 * np.exp(-((t - 0.11) / 0.015) ** 2) + 0.65 * np.exp(-((t - 0.24) / 0.018) ** 2)
        self.crack = gl * gp * 0.85 + 0.25 * np.sin(2 * np.pi * 3100 * t) * np.exp(-t / 0.08)

        # Tetesan air dalam (menyelam bawah air / gunung es)
        t = tl(0.35)
        fd = 240 + 480 * np.exp(-t / 0.05)
        self.drop = np.sin(2 * np.pi * np.cumsum(fd) / SR) * np.minimum(1.0, t / 0.006) * np.exp(-t / 0.09)

        # Notifikasi / kamera rekam HP
        t = tl(0.18)
        self.notif = (0.55 * np.sin(2 * np.pi * 1180 * t) * np.exp(-t / 0.045)
                      + 0.45 * np.sin(2 * np.pi * 1560 * np.maximum(0, t - 0.05)) * np.exp(-np.maximum(0, t - 0.05) / 0.06) * (t >= 0.05))

        t = tl(0.32)
        self.clank = (0.55 * np.sin(2 * np.pi * 440 * t) * np.exp(-t / 0.09)
                      + 0.45 * np.sin(2 * np.pi * 880 * 1.41 * t) * np.exp(-t / 0.06)
                      + 0.35 * np.sin(2 * np.pi * 1520 * t) * np.exp(-t / 0.04))

        t = tl(0.28)
        self.snap = (0.7 * fft_band(rng.uniform(-1, 1, len(t)), 1500, 7000) * np.exp(-t / 0.018)
                     + 0.55 * np.sin(2 * np.pi * np.cumsum(520 * np.exp(-t / 0.14)) / SR) * np.exp(-t / 0.16))

        t = tl(0.55)
        self.ding = (0.55 * np.sin(2 * np.pi * mtof(79) * t) * np.exp(-t / 0.26)
                     + 0.45 * np.sin(2 * np.pi * mtof(83) * t) * np.exp(-np.maximum(0, t - 0.055) / 0.28) * (t >= 0.055)
                     + 0.35 * np.sin(2 * np.pi * mtof(86) * t) * np.exp(-np.maximum(0, t - 0.11) / 0.30) * (t >= 0.11))

        # Perisai hangat menyala (saat saksi keluar dari diam / TPPK shield)
        t = tl(0.85)
        sh = np.zeros_like(t)
        for m in (60, 67, 71, 74):
            sh += np.sin(2 * np.pi * mtof(m) * t)
        self.shield = (sh / 4.0) * np.minimum(1.0, t / 0.14) * np.exp(-t / 0.45)

        t = tl(0.55)
        f_sw = np.geomspace(380, 1280, len(t))
        self.scan = (np.sin(2 * np.pi * np.cumsum(f_sw) / SR)
                     + 0.35 * np.sin(4 * np.pi * np.cumsum(f_sw) / SR)) * np.sin(np.pi * t / 0.55) ** 1.4 * 0.6

        t = tl(1.1)
        q_n = fft_band(rng.uniform(-1, 1, len(t)), 35, 190)
        self.quake = (q_n * 1.4 + np.sin(2 * np.pi * 46 * t) * 0.5) * np.sin(np.pi * t / 1.1) ** 0.7

        t = tl(0.24)
        self.whoosh = fft_band(rng.uniform(-1, 1, len(t)), 450, 2600) * np.sin(np.pi * t / 0.24) ** 2 * 0.55

        t = tl(1.1)
        fn = np.zeros_like(t)
        for j, m in enumerate((74, 79, 83, 86)):
            dt = j * 0.075
            u = np.maximum(0.0, t - dt)
            fn += (t >= dt) * (np.sin(2 * np.pi * mtof(m) * u) + 0.22 * np.sin(4 * np.pi * mtof(m) * u)) * np.exp(-u / 0.5)
        self.fanfare = fn * 0.38

    def pop(self, step_idx=0):
        m = PENTA_G[step_idx % len(PENTA_G)]
        t = tl(0.11)
        f0 = mtof(m) * 0.72
        f1 = mtof(m) * 1.18
        fc = f0 + (f1 - f0) * np.minimum(1.0, t / 0.045)
        return np.sin(2 * np.pi * np.cumsum(fc) / SR) * np.minimum(1.0, t / 0.004) * np.exp(-t / 0.036)


def add_stereo(buf, sig, t0, gain=1.0, pan=0.0):
    i = int(round(t0 * SR))
    if i >= len(buf) or i + len(sig) <= 0:
        return
    a = max(0, i)
    b = min(len(buf), i + len(sig))
    s = sig[a - i:b - i] * gain
    gl = math.cos((pan + 1.0) * math.pi * 0.25) * math.sqrt(2.0)
    gr = math.sin((pan + 1.0) * math.pi * 0.25) * math.sqrt(2.0)
    buf[a:b, 0] += s * gl
    buf[a:b, 1] += s * gr


def _write_wav(path, stereo):
    peak = float(np.abs(stereo).max()) or 1.0
    if peak > 0.94:
        stereo = stereo * (0.94 / peak)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def make_music(path, total, cuts, cfg=None):
    cfg = cfg or {}
    rng = np.random.default_rng(909)
    kit = Kit(rng)
    N = int((total + 0.5) * SR)
    bed = np.zeros((N, 2), dtype=np.float64)
    sfx = np.zeros((N, 2), dtype=np.float64)

    moods = sorted(cfg.get("_mood") or [(0.0, "cerah")], key=lambda x: x[0])

    def mood_at(t):
        m = moods[0][1]
        for tm, name in moods:
            if t >= tm:
                m = name
        return m

    if backsound_on(cfg):
        bar_len = STEP * 16
        n_bars = int(total / bar_len) + 2
        for bi in range(n_bars):
            bt = bi * bar_len
            if bt >= total:
                break
            md = mood_at(bt)
            prog = PROG.get(md, PROG["cerah"])
            root, chord = prog[bi % len(prog)]

            if md == "duka":
                # Hormat, tenang, emosional — cello pad + piano felt lembut, TANPA drum!
                add_stereo(bed, cello_pad(chord, bar_len * 1.05), bt, gain=0.16)
                add_stereo(bed, felt_piano(root + 12, bar_len * 0.9, 0.8), bt, gain=0.13)
                for ni, nm in enumerate(chord[:3]):
                    add_stereo(bed, felt_piano(nm, bar_len * 0.7, 0.65),
                               bt + (ni * 4 + 2) * STEP, gain=0.095, pan=(ni - 1) * 0.25)
            elif md == "tegang":
                # Ketegangan tertahan (bukan heboh): cello gelap + detak lembut + nada tinggi jarang
                add_stereo(bed, cello_pad(chord, bar_len * 1.05), bt, gain=0.17)
                add_stereo(bed, kit.heart, bt, gain=0.19)
                add_stereo(bed, kit.heart, bt + 0.24, gain=0.11)
                add_stereo(bed, kit.heart, bt + 8 * STEP, gain=0.17)
                add_stereo(bed, felt_piano(chord[-1] + 12, 0.9, 0.55), bt + 6 * STEP, gain=0.07, pan=0.2)
            elif md == "harapan":
                # Hangat & membangun harapan (felt piano + pad lembut + pulsa halus)
                add_stereo(bed, cello_pad(chord, bar_len * 1.05), bt, gain=0.14)
                for ni, nm in enumerate(chord):
                    add_stereo(bed, felt_piano(nm, bar_len * 0.85, 0.75),
                               bt + ni * 3 * STEP, gain=0.09, pan=(ni - 1.5) * 0.22)
                add_stereo(bed, bass(root, STEP * 8), bt, gain=0.13)
                add_stereo(bed, kit.kick, bt, gain=0.09)
                add_stereo(bed, kit.shaker, bt + 8 * STEP, gain=0.04, pan=-0.15)
            else:
                # Mode explainer cerah / masalah / solusi / ujian / menang
                if md in ("masalah", "ujian"):
                    add_stereo(bed, cello_pad(chord, bar_len), bt, gain=0.14)
                else:
                    for ni, nm in enumerate(chord):
                        add_stereo(bed, rhodes(nm, bar_len * 0.92, 0.7), bt + ni * 0.015, gain=0.075, pan=(ni - 1.5) * 0.22)
                if md == "ujian":
                    for stp in (0, 6, 10):
                        add_stereo(bed, bass(root, STEP * 4), bt + stp * STEP, gain=0.18)
                else:
                    for stp, dur_s in ((0, 5), (6, 4), (10, 4)):
                        add_stereo(bed, bass(root, STEP * dur_s), bt + stp * STEP, gain=0.15)
                if md in ("cerah", "solusi", "menang"):
                    for k_i, stp in enumerate((0, 3, 6, 8, 11, 14)):
                        nm = chord[k_i % len(chord)] + (12 if md == "menang" and k_i % 2 else 0)
                        add_stereo(bed, kalimba(nm, 0.35, 0.65), bt + stp * STEP, gain=0.08, pan=-0.25 if k_i % 2 else 0.25)
                if md == "ujian":
                    for stp in range(0, 16, 2):
                        add_stereo(bed, kit.tick, bt + stp * STEP, gain=0.09)
                elif md != "masalah":
                    for stp in (0, 8, 10):
                        add_stereo(bed, kit.kick, bt + stp * STEP, gain=0.16)
                    for stp in (4, 12):
                        add_stereo(bed, kit.rim, bt + stp * STEP, gain=0.11, pan=0.12)
                    for stp in range(0, 16, 2):
                        add_stereo(bed, kit.shaker, bt + stp * STEP, gain=0.045 if stp % 4 else 0.07, pan=-0.15)

        f0 = max(0, int((total - 1.5) * SR))
        f1 = min(N, int(total * SR))
        if f1 > f0:
            bed[f0:f1] *= np.linspace(1.0, 0.0, f1 - f0)[:, None]
        bed[f1:] = 0.0

    # Foley & SFX timeline
    pop_i = 0
    for kind, ts in sorted(cfg.get("_sfx") or [], key=lambda x: x[1]):
        if ts < 0 or ts > total:
            continue
        if kind == "pop":
            add_stereo(sfx, kit.pop(pop_i), ts, gain=0.30, pan=0.1 if pop_i % 2 else -0.1)
            pop_i += 1
        elif kind == "block":
            add_stereo(sfx, kit.block, ts, gain=0.40)
        elif kind == "domino":
            add_stereo(sfx, kit.domino, ts, gain=0.36)
        elif kind == "crash":
            add_stereo(sfx, kit.crash, ts, gain=0.52)
        elif kind == "crumble":
            add_stereo(sfx, kit.crumble, ts, gain=0.42)
        elif kind == "crack":
            add_stereo(sfx, kit.crack, ts, gain=0.44)
        elif kind == "drop":
            add_stereo(sfx, kit.drop, ts, gain=0.38)
        elif kind == "notif":
            add_stereo(sfx, kit.notif, ts, gain=0.32)
        elif kind == "clank":
            add_stereo(sfx, kit.clank, ts, gain=0.44)
        elif kind == "snap":
            add_stereo(sfx, kit.snap, ts, gain=0.44)
        elif kind == "ding":
            add_stereo(sfx, kit.ding, ts, gain=0.36)
        elif kind == "shield":
            add_stereo(sfx, kit.shield, ts, gain=0.42)
        elif kind == "heart":
            add_stereo(sfx, kit.heart, ts, gain=0.46)
        elif kind == "scan":
            add_stereo(sfx, kit.scan, ts, gain=0.32)
        elif kind == "quake":
            add_stereo(sfx, kit.quake, ts, gain=0.44)
        elif kind == "whoosh":
            if backsound_on(cfg):
                add_stereo(sfx, kit.whoosh, ts, gain=0.18)
        elif kind == "fanfare":
            add_stereo(sfx, kit.fanfare, ts, gain=0.42)

    _write_wav(path.with_name("bed.wav"), bed)
    _write_wav(path.with_name("sfx.wav"), sfx)
    _write_wav(path, bed * 0.45 + sfx * 0.95)
