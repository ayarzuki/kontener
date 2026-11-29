"""Audio style-08: bed musik lo-fi pop + efek suara musikal dari timeline (cfg["_sfx"], cfg["_mood"]).

"backsound": true  (default) -> bed musik (Rhodes hangat, bass, boom-bap lembut, TANPA melodi utama) yang ikut suasana:
                      hook = akor tipis + riser, potongan pertama = "drop" (drum masuk), "tegang" = drum hilang
                      (detak jam + pad gelap), "duka" = pad + Rhodes pelan tanpa drum/detak (topik sensitif), "bangkit"/"menang" = riser + impact, drum & clap kembali.
"backsound": false -> efek suara saja (pop bernada, ding, notif, dll.), tanpa musik & tanpa whoosh potongan.

Semua bunyi dibuat dengan kode (tanpa sampel/lagu pihak lain). Semua nada di kunci C mayor supaya efek pop
"nyambung" dengan musik. Selain music.wav (campuran), ditulis juga stem bed.wav & sfx.wav di folder yang sama:
voice.py memakai stem itu supaya hanya musik yang mengecil saat narasi, efek pop tetap terdengar.
"""
import wave

import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
LOUDNESS = -16
BPM = 100
STEP = 60 / BPM / 4  # 1/16

# (akar bass, voicing Rhodes) — 4 akor per suasana, satu akor per bar
PROG = {
    "ceria": [(48, [52, 55, 59, 64]), (45, [55, 60, 64, 67]), (41, [53, 57, 60, 64]), (43, [55, 59, 62, 64])],
    # Cmaj7 Am7 Fmaj7 G6
    "tegang": [(45, [55, 60, 64, 67]), (41, [53, 57, 60, 64]), (38, [53, 57, 60, 62]), (40, [52, 56, 59, 62])],
    # Am7 Fmaj7 Dm7 E7
    "bangkit": [(41, [53, 57, 60, 64]), (43, [55, 59, 62, 65]), (40, [52, 55, 59, 62]), (45, [55, 60, 64, 67])],
    # Fmaj7 G7 Em7 Am7
    "menang": [(48, [55, 59, 64, 67]), (45, [57, 60, 64, 67]), (41, [57, 60, 64, 69]), (43, [55, 59, 62, 67])],
    # Am(add9) Fmaj7 Cmaj7 G6 — pelan & hormat (berita duka, topik sensitif)
    "duka": [(45, [55, 59, 60, 64]), (41, [53, 57, 60, 64]), (48, [52, 55, 59, 64]), (43, [55, 59, 62, 64])],
}
PENTA = [72, 74, 76, 79, 81, 84, 86, 88, 91]  # C mayor pentatonik — nada pop label


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def filt(x, f, kind, order=2):
    b, a = butter(order, np.asarray(f, float) / (SR / 2), btype=kind)
    return lfilter(b, a, x)


def tl(d):
    return np.arange(max(1, int(d * SR))) / SR


def backsound_on(cfg):
    return bool(cfg.get("backsound", True))  # style-08: musik default menyala


def audio_filter(cfg):
    """Filter audio akhir di build.py: loudnorm kalau ada musik; SFX saja cukup volume tetap (tidak dipompa)."""
    return None if backsound_on(cfg) else "volume=1.0"


# ---------------------------------------------------------------- instrumen
def rhodes(m, d, vel=1.0):
    """Electric piano FM: lembut, sedikit 'bark' di serangan."""
    t = tl(d + 0.3)
    f = mtof(m)
    idx = (1.5 * vel) * np.exp(-t / 0.3) + 0.2
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    s += 0.06 * vel * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t / 0.025)
    env = np.minimum(1, t / 0.005) * np.exp(-t / 1.8) * np.clip((d + 0.3 - t) / 0.3, 0, 1)
    return s * env * vel


def bass(m, d):
    t = tl(d + 0.06)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    return s * np.minimum(1, t / 0.008) * np.exp(-t / 0.7) * np.clip((d + 0.06 - t) / 0.06, 0, 1)


def marimba(m, d=0.35):
    t = tl(d)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.03)
    return s * np.minimum(1, t / 0.002) * np.exp(-t / 0.12)


def pad(ms, d):
    t = tl(d)
    s = np.zeros_like(t)
    for m in ms:
        for det in (-0.08, 0.08):
            f = mtof(m + det)
            s += 2 * ((t * f) % 1) - 1
    s = filt(s, 700, "low")
    env = np.minimum(1, t / 0.5) * np.minimum(1, np.maximum(0, d - t) / 0.5)
    return s * env / (2 * len(ms))


def _sweep(noise, f0, f1, q=0.6):
    """Noise lewat band-pass yang frekuensinya bergeser f0 -> f1 (state-variable filter)."""
    n = len(noise)
    fc = np.geomspace(f0, f1, n)
    g = 2 * np.sin(np.pi * fc / SR)
    out = np.empty(n)
    lp = bp = 0.0
    for i in range(n):
        hp = noise[i] - lp - q * bp
        bp += g[i] * hp
        lp += g[i] * bp
        out[i] = bp
    return out


class Kit:
    def __init__(self, rng):
        self.rng = rng
        t = tl(0.4)
        k = np.sin(2 * np.pi * np.cumsum(47 + 125 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.2)
        k += 0.25 * filt(rng.uniform(-1, 1, len(t)), 3500, "low") * np.exp(-t / 0.003)
        self.kick = np.tanh(1.6 * k) / np.tanh(1.6)
        t = tl(0.25)
        sn = filt(rng.uniform(-1, 1, len(t)), [1200, 7000], "band") * np.exp(-t / 0.1) * 0.9
        sn += np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.04) * 0.5 + np.sin(2 * np.pi * 330 * t) * np.exp(-t / 0.03) * 0.25
        self.snare = filt(sn, 8000, "low")
        t = tl(0.3)
        cl = np.zeros_like(t)
        for j, dt in enumerate((0, 0.011, 0.023)):
            i = int(dt * SR)
            b = filt(rng.uniform(-1, 1, len(t) - i), [900, 3800], "band") * np.exp(-t[:len(t) - i] / (0.009 if j < 2 else 0.09))
            cl[i:] += b
        self.clap = cl * 0.8
        t = tl(0.06)
        self.hat = filt(rng.uniform(-1, 1, len(t)), 7000, "high") * np.exp(-t / 0.022)
        t = tl(0.3)
        self.ohat = filt(rng.uniform(-1, 1, len(t)), 6500, "high") * np.exp(-t / 0.11)
        t = tl(0.03)
        self.tick = filt(rng.uniform(-1, 1, len(t)), [2500, 8000], "band") * np.exp(-t / 0.004)
        t = tl(0.5)
        self.heart = np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-t / 0.04)) / SR) * np.exp(-t / 0.12)
        # transisi
        d = 1.5
        t = tl(d)
        rz = _sweep(rng.uniform(-1, 1, len(t)), 300, 6000) * (t / d) ** 2.2
        rz += 0.25 * np.sin(2 * np.pi * np.cumsum(220 * 2 ** (2.3 * t / d)) / SR) * (t / d) ** 2
        self.riser = rz / np.abs(rz).max()
        t = tl(1.4)
        im = np.sin(2 * np.pi * np.cumsum(32 + 60 * np.exp(-t / 0.06)) / SR) * np.exp(-t / 0.5)
        im += 0.35 * filt(rng.uniform(-1, 1, len(t)), 2500, "high") * np.exp(-t / 0.6)
        self.impact = im / np.abs(im).max()
        d = 1.0
        t = tl(d)
        dl = _sweep(rng.uniform(-1, 1, len(t)), 5000, 250) * (1 - t / d) ** 1.5
        self.down = dl / np.abs(dl).max()
        d = 0.3
        t = tl(d)
        wh = _sweep(rng.uniform(-1, 1, len(t)), 700, 4500, q=0.9) * np.sin(np.pi * t / d) ** 2
        self.whoosh = wh / np.abs(wh).max()
        d = 0.5
        t = tl(d)
        sw = _sweep(rng.uniform(-1, 1, len(t)), 400, 3000, q=0.9) * np.sin(np.pi * t / d) ** 2
        self.swoosh = sw / np.abs(sw).max()


def pop_note(m):
    """Pop label bernada: blip naik + marimba — nada pentatonik supaya terdengar musikal."""
    t = tl(0.16)
    f = mtof(m)
    fr = f * (0.62 + 0.38 * np.minimum(1, t / 0.028))
    s = (np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.2 * np.sin(4 * np.pi * np.cumsum(fr) / SR)) * np.exp(-t / 0.045)
    m2 = marimba(m, 0.16)
    return 0.8 * s + 0.45 * m2[:len(s)]


# ---------------------------------------------------------------- utama
def make_music(path, total, cuts, cfg=None, seed=21):
    cfg = cfg or {}
    rng = np.random.default_rng(seed)
    n = int((total + 2) * SR)
    BL, BR = np.zeros(n), np.zeros(n)  # bed musik
    SL, SR_ = np.zeros(n), np.zeros(n)  # efek suara

    def put(LL, RR, sig, t, g=1.0, pan=0.0):
        i = int(round(t * SR))
        if g == 0 or i >= n:
            return
        if i < 0:
            sig, i = sig[-i:], 0
        j = min(n, i + len(sig))
        LL[i:j] += sig[:j - i] * g * (1 - pan)
        RR[i:j] += sig[:j - i] * g * (1 + pan)

    def bed(sig, t, g=1.0, pan=0.0):
        put(BL, BR, sig, t, g, pan)

    def fx(sig, t, g=1.0, pan=0.0):
        put(SL, SR_, sig, t, g, pan)

    kit = Kit(rng)
    backsound = backsound_on(cfg)
    moods = sorted(cfg.get("_mood", [(0, "ceria")]))

    def mood_at(t):
        cur = moods[0][1]
        for tm, md in moods:
            if t + 0.02 >= tm:
                cur = md
        return cur

    end_t = total - 0.3
    drop = cuts[0] if cuts else min(3.0, total / 4)

    if backsound:
        # ---- intro hook: akor tipis (telepon) + riser ke drop
        intro = np.zeros(int((drop + 0.5) * SR))
        for m in PROG["ceria"][0][1]:
            r = rhodes(m + 12, drop + 0.2, 0.6)
            intro[:len(r)] += r[:len(intro)]
        intro = filt(intro, [500, 2200], "band")
        bed(intro, 0, 0.11)
        if drop > 1.2:
            bed(kit.riser, drop - len(kit.riser) / SR, 0.16)
        bed(kit.impact, drop, 0.30)

        # ---- groove di grid 1/16 mulai dari drop
        chords = np.zeros(n)
        step, bar_i = 0, 0
        t = drop
        fin = end_t - 1.6
        while t < fin:
            s16 = step % 16
            if s16 == 0 and step:
                bar_i += 1
            md = mood_at(t)
            root, ch = PROG[md][bar_i % 4]
            hum = rng.normal(0, 0.004)
            fill = bar_i % 4 == 3
            if md == "duka":  # tanpa drum, tanpa detak: pad + Rhodes pelan satu kali per bar
                if s16 == 0:
                    put(BL, BR, pad([m - 12 for m in ch], 16 * STEP + 0.4), t, 0.13)
                    bed(bass(root, 14 * STEP), t, 0.12)
                    for k_, m in enumerate(ch):
                        r = rhodes(m, 12 * STEP, 0.42)
                        i0 = int((t + 0.03 * k_) * SR)
                        j0 = min(n, i0 + len(r))
                        chords[i0:j0] += r[:j0 - i0]
            elif md == "tegang":
                if s16 == 0:
                    p = pad([m - 12 for m in ch], 16 * STEP + 0.4)
                    put(BL, BR, p, t, 0.16)
                    bed(bass(root, 8 * STEP), t, 0.18)
                if s16 in (0, 3):  # detak jantung
                    bed(kit.heart, t, 0.5 if s16 == 0 else 0.32)
                if s16 % 4 == 0:  # jam berdetak
                    bed(kit.tick, t, 0.11 if s16 % 8 else 0.16, pan=0.3)
                if s16 in (0, 10):
                    for m in ch[1:]:
                        r = rhodes(m, 4 * STEP, 0.5)
                        chords[int(t * SR):int(t * SR) + len(r)] += r[:max(0, n - int(t * SR))]
            else:
                full = md in ("bangkit", "menang")
                # Rhodes
                for st, dur, vel in ((0, 6, 1.0), (7, 3, 0.65), (10, 5, 0.85)):
                    if s16 == st:
                        for k_, m in enumerate(ch):
                            r = rhodes(m, dur * STEP, vel * rng.uniform(0.9, 1.0))
                            i0 = int((t + hum + k_ * 0.006) * SR)
                            j0 = min(n, i0 + len(r))
                            chords[i0:j0] += r[:j0 - i0]
                # bass
                for st, dur, iv in ((0, 5, 0), (6, 3, 0), (10, 3, 7), (14, 2, 12)):
                    if s16 == st:
                        bed(bass(root + iv, dur * STEP), t, 0.26)
                # drum boom-bap
                if s16 in (0, 6, 10) or (fill and s16 == 14):
                    bed(kit.kick, t + hum, 0.55 if s16 == 0 else 0.45)
                if s16 in (4, 12):
                    bed(kit.snare, t + hum, 0.24)
                    if full:
                        bed(kit.clap, t + hum + 0.004, 0.16, pan=-0.1)
                if fill and s16 == 15:
                    bed(kit.snare, t, 0.12)
                if s16 % 2 == 0:
                    sw = 0.022 if s16 % 4 == 2 else 0.0  # swing
                    bed(kit.hat, t + sw, (0.06 if s16 % 4 == 0 else 0.04), pan=0.35)
                elif md == "menang":
                    bed(kit.hat, t, 0.02, pan=0.35)
                if fill and s16 == 14:
                    bed(kit.ohat, t, 0.05, pan=0.35)
                # kilau marimba saat menang
                if md == "menang" and s16 % 2 == 0:
                    m = ch[(s16 // 2) % len(ch)] + 12
                    bed(marimba(m, 0.3), t + 0.01, 0.07, pan=0.25)
            step += 1
            t += STEP
        # tremolo stereo halus + hangatkan Rhodes
        chords = filt(chords, 3200, "low")
        tt = np.arange(n) / SR
        trem = 0.12 * np.sin(2 * np.pi * 4.2 * tt)
        BL += chords * 0.13 * (1 + trem)
        BR += chords * 0.13 * (1 - trem)

        # ---- transisi suasana
        prev = moods[0][1]
        for tm, md in moods:
            if tm <= drop + 0.5 or md == prev:
                prev = md
                continue
            if md == "duka":
                bed(kit.down, tm - len(kit.down) / SR, 0.08)
            elif md == "tegang":
                bed(kit.down, tm - len(kit.down) / SR, 0.14)
                bed(kit.impact, tm, 0.24)
            else:
                bed(kit.riser, tm - len(kit.riser) / SR, 0.15)
                bed(kit.impact, tm, 0.28)
            prev = md
        # ---- penutup: akor menggantung + kilau
        root, ch = PROG[mood_at(fin)][0]
        for m in ch:
            r = rhodes(m, 1.6, 0.8)
            bed(filt(r, 3200, "low"), fin, 0.13)
        bed(bass(root, 1.4), fin, 0.24)
        bed(kit.kick, fin, 0.5)
        for i, m in enumerate((79, 84, 88)):
            bed(marimba(m, 0.6), fin + 0.12 * i, 0.08, pan=0.2)

    # ---------------------------------------------------------- SFX
    last, pidx, plast, pcnt = {}, 0, -9.0, 0
    for kind, t in cfg.get("_sfx", []):
        gap = {"tick": 0.06, "pop": 0.08, "notif": 0.15}.get(kind, 0.05)
        if t - last.get(kind, -9) < gap:
            continue
        if kind == "whoosh" and not backsound:  # tanpa musik: potongan adegan tidak diberi whoosh
            continue
        last[kind] = t
        if kind == "pop":
            if t - plast < 1.6:  # pop beruntun = nada naik (seperti tangga lagu)
                pidx = min(pidx + 1, len(PENTA) - 1)
            else:
                pidx, pcnt = (0, 2, 1, 3)[pcnt % 4], pcnt + 1
            plast = t
            fx(pop_note(PENTA[pidx]), t, 0.24, pan=0.1)
        elif kind == "ding":
            x = tl(1.0)
            fx((np.sin(2 * np.pi * 1318.5 * x) + 0.5 * np.sin(2 * np.pi * 1318.5 * 2.76 * x) * np.exp(-x / 0.08))
               * np.exp(-x / 0.3), t, 0.13)
            fx(np.sin(2 * np.pi * 1975.5 * x) * np.exp(-x / 0.32), t + 0.08, 0.11)
        elif kind == "turun":  # "wah-wah" turun dua nada (gagal / kabar buruk)
            for (m, dt, d, vib) in ((64, 0.0, 0.2, 0.0), (60, 0.17, 0.38, 0.012)):
                x = tl(d)
                ph = 2 * np.pi * np.cumsum(mtof(m) * (1 + vib * np.sin(2 * np.pi * 6 * x))) / SR
                tone = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
                env = np.minimum(1, x / 0.012) * np.exp(-x / (0.12 if not vib else 0.2))
                fx(filt(tone * env, 1800, "low"), t + dt, 0.15)
        elif kind == "tick":
            fx(kit.tick, t, 0.16)
        elif kind == "notif":
            x = tl(0.25)
            fx(np.sin(2 * np.pi * 987.8 * x) * np.exp(-x / 0.06), t, 0.17, pan=-0.1)
            fx(np.sin(2 * np.pi * 1318.5 * x) * np.exp(-x / 0.08), t + 0.08, 0.15, pan=0.1)
        elif kind == "whoosh":
            fx(kit.whoosh, t - 0.2, 0.08)
        elif kind == "swoosh":
            fx(kit.swoosh, t - 0.28, 0.12)
        elif kind == "stamp":
            x = tl(0.3)
            fx(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(60 + 120 * np.exp(-x / 0.02)) / SR) * np.exp(-x / 0.08)), t,
               0.42)
            fx(filt(rng.uniform(-1, 1, len(tl(0.15))), [300, 4000], "band") * np.exp(-tl(0.15) / 0.03), t, 0.3)
        elif kind == "hit":
            fx(kit.impact[:int(0.8 * SR)] * np.exp(-tl(0.8) / 0.4), t, 0.34)
        elif kind == "type":
            fx(filt(rng.uniform(-1, 1, len(tl(0.03))), [2000, 7000], "band") * np.exp(-tl(0.03) / 0.006), t, 0.25,
               pan=-0.1)
        elif kind == "kaget":
            x = tl(0.35)
            fx(np.sin(2 * np.pi * np.cumsum(300 + 900 * x / 0.35) / SR) * np.exp(-x / 0.15), t, 0.14)

    bedm = np.stack([BL, BR], 1)
    sfxm = np.stack([SL, SR_], 1)
    mix = bedm + sfxm
    k = (0.9 if backsound else 0.7) / max(1e-6, np.abs(mix).max())
    write(path, mix * k)
    ln = int(total * SR)
    write(path.parent / "bed.wav", bedm[:ln] * k)
    write(path.parent / "sfx.wav", sfxm[:ln] * k)


def write(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
