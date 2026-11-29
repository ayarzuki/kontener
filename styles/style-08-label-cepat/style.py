"""Style 08 — Label Cepat: style-07 (label melayang) versi tempo cepat + musik lo-fi yang ikut mood.
(resep video "apa yang terjadi kalau kamu bisa lihat ... semua orang").

Resep yang ditiru dari video viral (lihat README):
  1. Hook "Apa yang terjadi kalau kamu ...?" di detik 0, tokoh + label sudah terlihat di frame pertama.
  2. Satu gimik visual yang dipakai terus: label emas melayang di atas kepala (angka/bab/status).
  3. Alur emosi: penasaran -> tidak adil -> konflik -> senjata -> menang -> validasi.
  4. Produk = senjata tokoh (fitur ditunjukkan di layar HP/laptop), namanya bisa disembunyikan sampai CTA.
  5. CTA pancing komentar ("Komen SKRIPSI").
  6. Potongan cepat (rata-rata <= 2.6 dtk), kamera selalu bergerak, 60 fps, subtitle 1-2 kata besar di tengah.
  7. Narasi cepat (>= 5.2 suku kata/dtk, jeda 0.1 dtk) dan tidak pernah hening: bed musik + efek musikal.

Cerita (shot, kamera, tokoh, label, UI) ditulis di cerita/<nama>.py -> build(ctx) -> (shots, durasi).
Narasi + subtitle dari `voiceover` di JSON (t0/dur disesuaikan otomatis oleh voice.py).
"""
import importlib.util
import math
import re
import sys
import zlib
from collections import OrderedDict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import art  # noqa: E402
import sets  # noqa: E402

W, H, FPS = 1080, 1920, 60
CAP_Y = 1330
Y_NEAR = 1800  # y kaki dengan skala 1.0
CLOSED = {"senang", "bangga", "merem"}


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ease_io(u):
    u = min(1.0, max(0.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def back(u, k=1.9):
    u = min(1.0, max(0.0, u))
    return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2


def load_story(name):
    path = HERE / "cerita" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"cerita7_{name.replace('-', '_')}", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def keyed(v, t, default=None):
    """Nilai bertahap: v bisa skalar atau list [(t, nilai, ...)]; ambil entri terakhir dengan t <= waktu."""
    if not isinstance(v, list):
        return v if v is not None else default
    cur = default
    for item in v:
        if t >= item[0]:
            cur = item[1] if len(item) == 2 else item[1:]
    return cur


class LRU(OrderedDict):
    def __init__(self, n):
        super().__init__()
        self.n = n

    def get2(self, k, fn):
        if k in self:
            self.move_to_end(k)
            return self[k]
        v = fn()
        self[k] = v
        if len(self) > self.n:
            self.popitem(last=False)
        return v


class Renderer:
    def __init__(self, cfg):
        self.cfg = cfg
        self.cps = float(cfg.get("caption_cps", 13.3))
        self.vo = cfg.get("voiceover", [])
        self.cta = cfg.get("cta", {})
        self.kepo = self.cta.get("mode", "kepo") == "kepo"
        self.story = load_story(cfg["story"])
        ctx = dict(L=self.L, D=self.D, E=self.E, cfg=cfg, look=art.look, kepo=self.kepo)
        self.shots, self.dur = self.story.build(ctx)
        self.shots.sort(key=lambda s_: s_["t0"])
        bounds = [s_["t0"] for s_ in self.shots[1:]] + [self.dur]
        for s_, b in zip(self.shots, bounds):
            s_["t1"] = b
        self.scenes, self.starts = [], []
        for s_ in self.shots:
            a, b = int(round(s_["t0"] * FPS)), int(round(s_["t1"] * FPS))
            self.starts.append(a)
            self.scenes.append((s_["name"], b - a))
        self.total = int(round(self.dur * FPS))
        self._sets = {}
        self._spr = LRU(400)
        self._ui = LRU(120)
        self.caps = self.build_captions()
        self.vig = self.make_vignette()
        cfg["_sfx"] = self.sfx_events()
        cfg["_mood"] = getattr(self.story, "MOOD", lambda L, E: [(0, "ceria")])(self.L, self.E)

    # ---------------------------------------------------------------- waktu narasi
    def D(self, i):
        v = self.vo[i]
        import re
        return float(v.get("dur", len(re.sub(r"\[[^\]]*\]\s*", "", v.get("tts", v["text"]))) / self.cps))

    def L(self, i, frac=0.0):
        return float(self.vo[i]["t0"]) + frac * self.D(i)

    def E(self, i, back_s=0.0):
        """Akhir kalimat i (dikurangi back_s)."""
        return self.L(i) + self.D(i) - back_s

    def cut_times(self):
        return [s_["t0"] for s_ in self.shots[1:]]

    # ---------------------------------------------------------------- set & kamera
    def set(self, name):
        if name not in self._sets:
            self._sets[name] = sets.build(name)
        return self._sets[name]

    def cam(self, sh, t):
        keys = sh.get("cam", [(540, 960, 1.0)])
        if len(keys[0]) == 3:
            n = len(keys)
            keys = [(sh["t0"] + (sh["t1"] - sh["t0"]) * (i / max(1, n - 1)),) + tuple(k) for i, k in enumerate(keys)]
        if t <= keys[0][0]:
            c = keys[0][1:]
        elif t >= keys[-1][0]:
            c = keys[-1][1:]
        else:
            for a, b in zip(keys[:-1], keys[1:]):
                if a[0] <= t <= b[0]:
                    u = ease_io((t - a[0]) / max(1e-6, b[0] - a[0]))
                    c = tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
                    break
        cx, cy, z = c
        for (ts, amp, dd) in sh.get("shake", []):
            if ts <= t < ts + dd:
                k = (1 - (t - ts) / dd) * amp
                cx += math.sin(t * 91) * k
                cy += math.cos(t * 73) * k
        meta = self.set(sh["set"])
        z = max(z, W / meta["w"], H / meta["h"])
        hw, hh = W / (2 * z), H / (2 * z)
        cx = min(max(cx, hw), meta["w"] - hw)
        cy = min(max(cy, hh), meta["h"] - hh)
        return cx, cy, z

    def background(self, sh, cx, cy, z):
        meta = self.set(sh["set"])
        if sh.get("blur"):
            src, sc = meta["blur"], 1
        elif z >= 1.3:
            src, sc = meta["m2"], 2
        else:
            src, sc = meta["m1"], 1
        hw, hh = W / (2 * z), H / (2 * z)
        box = ((cx - hw) * sc, (cy - hh) * sc, (cx + hw) * sc, (cy + hh) * sc)
        return src.resize((W, H), Image.BILINEAR, box=box)

    # ---------------------------------------------------------------- sprite
    def sprite(self, spec):
        def mk():
            kind = spec[0]
            if kind == "orang":
                return art.orang(*spec[1:])
            if kind == "label":
                return art.label(*spec[1:])
            return getattr(sets, kind)(*spec[1:])
        return self._spr.get2(spec, mk)

    def scaled(self, spec, f):
        f = round(f, 4)
        im = self.sprite(spec)
        if abs(f - 1) < 1e-3:
            return im
        return self._spr.get2((spec, f), lambda: im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))),
                                                          Image.BILINEAR))

    @staticmethod
    def paste(base, im, x, y):
        base.paste(im, (int(round(x)), int(round(y))), im)

    def actor_state(self, a, t, sh):
        x, y = a["x"], a["y"]
        mv = a.get("move")
        walking = False
        if mv:
            if t <= mv[0][0]:
                x, y = mv[0][1], mv[0][2]
            elif t >= mv[-1][0]:
                x, y = mv[-1][1], mv[-1][2]
            else:
                for p_, q in zip(mv[:-1], mv[1:]):
                    if p_[0] <= t <= q[0]:
                        u = ease((t - p_[0]) / max(1e-6, q[0] - p_[0]))
                        x, y = p_[1] + (q[1] - p_[1]) * u, p_[2] + (q[2] - p_[2]) * u
                        walking = (p_[1], p_[2]) != (q[1], q[2])
                        break
        hz = self.set(sh["set"])["horizon"]
        s = a.get("s") or max(0.2, (y - hz) / (Y_NEAR - hz))
        dy = 0.0
        if walking:
            dy -= abs(math.sin(t * 9)) * 14
        for h0, h1 in a.get("hop", []):
            if h0 <= t < h1:
                dy -= abs(math.sin((t - h0) * 8)) * 40
        return x, y + dy, s

    # ---------------------------------------------------------------- tokoh & label
    def draw_things(self, base, sh, t, cx, cy, z):
        things = []
        for a in sh.get("actors", []):
            if t < a.get("t0", -1) or t >= a.get("t1", 1e9):
                continue
            x, y, s = self.actor_state(a, t, sh)
            things.append((a.get("z", y), "a", a, x, y, s))
        for pr in sh.get("props", []):
            things.append((pr.get("z", pr["y"]), "p", pr, pr["x"], pr["y"], pr.get("s", 1.0)))
        things.sort(key=lambda v: v[0])
        tags = []
        for _, kind, obj, x, y, s in things:
            sx, sy = (x - cx) * z + W / 2, (y - cy) * z + H / 2
            f = s * z / art.M
            if kind == "a":
                face = keyed(obj.get("face", "datar"), t, "datar")
                pose = keyed(obj.get("pose", "turun"), t, "turun")
                ph = (zlib.crc32(str(obj.get("id", "x")).encode()) % 100) / 100 * 3.4
                blink = face not in CLOSED and ((t + ph) % 3.4) < 0.11
                spec = ("orang", obj["lk"], face, pose, blink)
                im = self.scaled(spec, f)
                pop = 1.0
                if "enter" in obj and t < obj["enter"] + 0.3:
                    pop = back((t - obj["enter"]) / 0.3)
                    if pop <= 0.01:
                        continue
                    im = im.resize((max(1, int(im.width * pop)), max(1, int(im.height * pop))), Image.BILINEAR)
                self.paste(base, im, sx - art.AX * art.M * f * pop, sy - art.AY * art.M * f * pop)
                if obj.get("tag"):
                    hy = sy + art.tag_anchor_y(obj["lk"]) * s * z * pop
                    tags.append((obj, sx, hy, s * z))
            else:
                im = self.scaled(("%s" % obj["art"][0],) + tuple(obj["art"][1:]), f)
                self.paste(base, im, sx - im.width / 2, sy - im.height + 10 * s * z)
        self.draw_tags(base, tags, t)

    def tag_state(self, tg, t):
        """(teks, tier, bump) label pada waktu t."""
        if "counter" in tg:
            c = tg["counter"]
            ks = c["keys"]
            n = ks[0][1]
            bump = 0.0
            for a, b in zip(ks[:-1], ks[1:]):
                if t >= b[0]:
                    n = b[1]
                elif t >= a[0]:
                    u = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
                    n = a[1] + (b[1] - a[1]) * u
                    bump = 0.08 * math.sin(u * math.pi)
                    break
            n = int(round(n))
            tier = c.get("tier", "emas")
            for lim, tr in c.get("rules", []):
                if n <= lim:
                    tier = tr
                    break
            nt = f"{n:,}".replace(",", ".") if c.get("ribuan") else n
            return c["fmt"].format(nt), tier, bump
        ks = tg["keys"]
        txt, tier, bump = ks[0][1], ks[0][2] if len(ks[0]) > 2 else "emas", 0.0
        for k in ks:
            if t >= k[0]:
                txt, tier = k[1], (k[2] if len(k) > 2 else "emas")
                if k is not ks[0] and t < k[0] + 0.3:
                    bump = 0.35 * math.sin((t - k[0]) / 0.3 * math.pi)
        return txt, tier, bump

    @staticmethod
    def tag_on(a):
        """Waktu label muncul: t0 eksplisit, atau kunci pertama, atau saat tokoh muncul."""
        tg = a["tag"]
        if "t0" in tg:
            return tg["t0"]
        ks = tg.get("keys") or []
        if ks and ks[0][0] > -1:
            return ks[0][0]
        return a.get("enter", -1)

    def draw_tags(self, base, tags, t):
        """Tata letak label: tetap di dalam layar, tidak saling tumpuk (digeser naik dengan halus), lalu tali."""
        items = []
        for a, sx, hy, sz in tags:
            tg = a["tag"]
            t_on = self.tag_on(a)
            if t < t_on:
                continue
            txt, tier, bump = self.tag_state(tg, t)
            if not txt:
                continue
            pop = back((t - t_on) / 0.3) if t_on >= 0 else 1.0
            sc = max(sz, tg.get("min", 0.62)) * tg.get("scale", 1.0) * (pop + bump)
            if tier == "merah" and "counter" in tg:
                sc *= 1 + 0.04 * math.sin(t * 14)
            if sc <= 0.02 or sx < -40 or sx > W + 40:
                continue
            im = self.scaled(("label", txt, tier, tg.get("size", 46)), sc / art.M)
            if im.width > W - 36:  # label panjang: perkecil supaya muat di layar
                sc *= (W - 36) / im.width
                im = self.scaled(("label", txt, tier, tg.get("size", 46)), sc / art.M)
            ph = (zlib.crc32(str(a.get("id", "x")).encode()) % 100) / 100 * 6.28
            bob = math.sin(t * 2.3 + ph) * 5
            gap = 36 * max(sz, 0.62)
            x0 = min(max(sx - im.width / 2, 18), W - 18 - im.width)
            y1 = hy - gap
            items.append(dict(im=im, sx=sx, hy=hy, x0=x0, y1=y1, w=im.width, h=im.height, sz=sz, bob=bob,
                              ink=art.tier_ink(tier), sc=sc))
        placed = []
        for it in sorted(items, key=lambda d: -d["sz"]):
            for o in placed:
                ox = min(it["x0"] + it["w"], o["x0"] + o["w"]) - max(it["x0"], o["x0"])
                if ox <= 0:
                    continue
                need = it["y1"] - (o["y1"] - o["h"] - 10)
                if need > 0 and it["y1"] - it["h"] < o["y1"] + 10:
                    it["y1"] -= need * min(1.0, ox / 30)
            placed.append(it)
        d = ImageDraw.Draw(base)
        for it in items:
            bx = it["x0"] + it["w"] / 2
            by = it["y1"] + it["bob"] - 4
            lw = max(2, int(round(3.4 * it["sc"])))
            d.line([(it["sx"], it["hy"] - 6 * it["sz"]), (bx, by)], fill=it["ink"], width=lw)
            r = max(2, 4 * it["sc"])
            d.ellipse((it["sx"] - r, it["hy"] - 6 * it["sz"] - r, it["sx"] + r, it["hy"] - 6 * it["sz"] + r),
                      fill=it["ink"])
        for it in items:
            self.paste(base, it["im"], it["x0"], it["y1"] - it["h"] + it["bob"])

    # ---------------------------------------------------------------- UI layar
    def ui_img(self, key, fn):
        return self._ui.get2(key, fn)

    def draw_ui(self, base, sh, t):
        for e in sh.get("ui", []):
            t0, t1 = e.get("t0", sh["t0"]), e.get("t1", sh["t1"])
            if not (t0 <= t < t1):
                continue
            k = e["kind"]
            u = t - t0
            if k == "dim":
                a = int(e.get("alpha", 120) * ease(u / 0.25))
                base.paste((10, 12, 20), (0, 0, W, H), Image.new("L", (W, H), a))
            elif k == "flash":
                a = int(255 * max(0.0, 1 - u / e.get("dur", 0.25)))
                if a > 0:
                    base.paste((255, 255, 255), (0, 0, W, H), Image.new("L", (W, H), a))
            elif k in ("hp", "laptop"):
                n = keyed(e.get("n", 99), t, 0)
                if isinstance(n, tuple):
                    n = n[0]
                scr = e["screen"]
                s = e.get("s", 0.56)
                rot = e.get("rot", 0)

                def mk():
                    if k == "hp":
                        im = art.phone(art.layar(scr[0], scr[1], n))
                    else:
                        im = self.laptop_frame(art.laptop_layar(scr[0], n))
                    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
                    if rot:
                        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
                    return im
                im = self.ui_img((k, scr, n, s, rot), mk)
                dy = (1 - ease(u / 0.35)) * 1300 if e.get("enter", True) else 0
                x, y = e.get("x", W / 2), e.get("y", H / 2 - 40)
                push = 1.0 + e.get("push", 0.0) * min(1.0, u / max(1e-6, t1 - t0))
                if abs(push - 1) > 1e-3:
                    im = im.resize((int(im.width * push), int(im.height * push)), Image.BILINEAR)
                self.paste(base, im, x - im.width / 2, y - im.height / 2 + dy)
            elif k == "cta":
                im = self.ui_img(("cta",) + tuple(e["text"]), lambda: art.kartu_cta(*e["text"]))
                s = back(u / 0.35)
                if s > 0.02:
                    im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
                    self.paste(base, im2, W / 2 - im2.width / 2, e.get("y", 560) - im2.height / 2)
            elif k == "stempel":
                im = self.ui_img(("st", e["text"]), lambda: art.stempel(e["text"], tuple(e.get("col", (200, 40, 40)))))
                s = 1 + 1.2 * (1 - ease(u / 0.16))
                im2 = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
                a = min(1.0, u / 0.08)
                if a < 1:
                    im2.putalpha(im2.getchannel("A").point(lambda v: int(v * a)))
                self.paste(base, im2, e["x"] - im2.width / 2, e["y"] - im2.height / 2)
            elif k == "tagbesar":
                kv = keyed(e["keys"], t)
                if kv is None:  # kunci pertama belum tiba
                    continue
                txt, tier = kv
                im = self.ui_img(("tb", txt, tier), lambda: art.label(txt, tier, e.get("size", 46)))
                s = back(u / 0.35) * e.get("s", 1.6) / art.M
                s = min(s, (W - 80) / im.width * back(u / 0.35))
                if s > 0.01:
                    im2 = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
                    bob = math.sin(t * 2.3) * 8
                    self.paste(base, im2, W / 2 - im2.width / 2, e.get("y", 700) - im2.height / 2 + bob)
            elif k == "pill":
                im = self.ui_img(("pill", e["text"]), lambda: self.pill(e["text"], e.get("col", (24, 26, 34))))
                s = back(u / 0.3)
                if s > 0.02:
                    im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
                    self.paste(base, im2, W / 2 - im2.width / 2, e.get("y", 230) - im2.height / 2)

    @staticmethod
    def pill(text, col):
        f = art.F(44)
        w = int(f.getlength(text) + 80)
        im = Image.new("RGBA", (w, 96), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 95), 48, fill=col + (235,))
        d.text((w / 2, 48), text, font=f, fill=(255, 255, 255), anchor="mm")
        return im

    @staticmethod
    def laptop_frame(scr):
        pad = 28
        w, h = scr.width + pad * 2, scr.height + pad * 2
        im = Image.new("RGBA", (w + 120, h + 70), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((60, 0, 60 + w, h), 26, fill=(36, 38, 46), outline=(80, 84, 96), width=4)
        im.alpha_composite(scr, (60 + pad, pad))
        d.polygon([(0, h + 10), (w + 120, h + 10), (w + 80, h + 66), (40, h + 66)], fill=(190, 196, 206),
                  outline=(80, 84, 96))
        return im

    # ---------------------------------------------------------------- subtitle
    def build_captions(self):
        """Potongan 1-2 kata (maks 3 kata pendek), waktu per kata dari panjang huruf.
        Angka menempel ke kata sebelumnya ("Bab 1"), "Bu"/"Pak" menempel ke nama sesudahnya."""
        caps = []
        for i, v in enumerate(self.vo):
            if v.get("caption") is False:
                continue
            t0, dur = float(v["t0"]), self.D(i)
            words = v["text"].split()
            wts = [len(w_) + 2 for w_ in words]
            tot = sum(wts)
            items, tt = [], t0
            for w_, wt in zip(words, wts):
                dd = dur * wt / tot
                items.append((tt, tt + dd, w_))
                tt += dd
            units, j = [], 0
            while j < len(items):
                u = [items[j]]
                while j + 1 < len(items) and u[-1][2][-1] not in ".,:?!" and (
                        u[-1][2] in ("Bu", "Pak") or items[j + 1][2][0].isdigit()):
                    j += 1
                    u.append(items[j])
                units.append((u[0][0], u[-1][1], " ".join(x[2] for x in u), len(u)))
                j += 1
            chunk = []
            for un in units:
                if chunk:
                    cand = chunk + [un]
                    nw = sum(c[3] for c in cand)
                    short = all(len(w_) <= 4 for c in cand for w_ in c[2].split())
                    ln = sum(len(c[2]) for c in cand)
                    if nw > (3 if short else 2) or ln > 16 or chunk[-1][2][-1] in ".,:?!":
                        caps.append(chunk)
                        chunk = []
                chunk.append(un)
            if chunk:
                caps.append(chunk)
        # tampil sampai potongan berikutnya mulai (maks +0.25 dtk)
        out = []
        for j, ch in enumerate(caps):
            a = ch[0][0]
            b = ch[-1][1] + 0.25
            if j + 1 < len(caps):
                b = min(b, caps[j + 1][0][0])
            out.append((a, b, " ".join(c[2] for c in ch)))
        return out

    def cap_img(self, text):
        def mk():
            f = art.F(84)
            words = text.split()
            sp = f.getlength(" ")
            ws = [f.getlength(w_) for w_ in words]
            tot = sum(ws) + sp * (len(words) - 1)
            im = Image.new("RGBA", (int(tot) + 60, 150), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            x = 30
            for w_, ww in zip(words, ws):
                core = w_.strip(".,:?!\"'")
                hl = any(c.isdigit() for c in core) or (len(core) >= 2 and core.isupper())
                col = (255, 214, 80) if hl else (255, 255, 255)
                d.text((x, 75), w_, font=f, fill=col, anchor="lm", stroke_width=10, stroke_fill=(20, 16, 14))
                x += ww + sp
            if im.width > W - 40:
                r = (W - 40) / im.width
                im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
            return im
        return self.ui_img(("cap", text), mk)

    def draw_caption(self, base, t):
        for a, b, text in self.caps:
            if a <= t < b:
                im = self.cap_img(text)
                s = 1.0 + 0.14 * (1 - ease((t - a) / 0.1))
                if s > 1.001:
                    im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
                self.paste(base, im, W / 2 - im.width / 2, CAP_Y - im.height / 2)
                return

    # ---------------------------------------------------------------- akhir frame
    def make_vignette(self):
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        a = np.clip((r - 0.55) / 0.6, 0, 1) ** 1.6 * 150
        return Image.fromarray(a.astype(np.uint8))

    def overlay(self, base, t):
        base.paste((8, 6, 10), (0, 0, W, H), self.vig)
        foot = self.cfg.get("footer") or ("cerita fiksi" if self.kepo else
                                           self.cta.get("footer", "Dosenku • cerita fiksi • dosenku.biz.id"))
        d = ImageDraw.Draw(base)
        d.text((W / 2, 1872), foot, font=art.F(26, "Medium"), fill=(235, 230, 222), anchor="mm",
               stroke_width=3, stroke_fill=(30, 26, 24))
        if not self.kepo:
            d.text((44, 70), "Dosenku", font=art.F(34), fill=(255, 255, 255), anchor="lm",
                   stroke_width=4, stroke_fill=art.TEAL)

    def shot_at(self, t):
        for i in range(len(self.shots) - 1, -1, -1):
            if t >= self.shots[i]["t0"]:
                return self.shots[i]
        return self.shots[0]

    def frame(self, g):
        t = g / FPS
        sh = self.shot_at(t)
        cx, cy, z = self.cam(sh, t)
        base = self.background(sh, cx, cy, z)
        self.draw_things(base, sh, t, cx, cy, z)
        self.overlay(base, t)
        self.draw_ui(base, sh, t)
        self.draw_caption(base, t)
        return np.asarray(base)

    # ---------------------------------------------------------------- sfx
    def sfx_events(self):
        ev = [("whoosh", t) for t in self.cut_times()]
        for sh in self.shots:
            for a in sh.get("actors", []):
                tg = a.get("tag")
                if "enter" in a and a["enter"] >= sh["t0"]:
                    ev.append(("pop", a["enter"]))
                if not tg:
                    continue
                t_on = self.tag_on(a)
                if t_on >= sh["t0"] and tg.get("sfx", True):
                    ev.append(("pop", t_on))
                for k in tg.get("keys", [])[1:]:
                    snd = k[3] if len(k) > 3 else ("ding" if (k[2] if len(k) > 2 else "emas") != "merah" else "turun")
                    if snd and sh["t0"] <= k[0] < sh["t1"]:
                        ev.append((snd, k[0]))
                if "counter" in tg:
                    ks = tg["counter"]["keys"]
                    for a_, b_ in zip(ks[:-1], ks[1:]):
                        if not (sh["t0"] <= a_[0] < sh["t1"]) or a_[1] == b_[1]:
                            continue
                        ev.append(("turun" if b_[1] < a_[1] else "ding", a_[0]))
                        tt = a_[0]
                        while tt < b_[0]:
                            ev.append(("tick", tt))
                            tt += 0.07
            for e in sh.get("ui", []):
                k, t0 = e["kind"], e.get("t0", sh["t0"])
                if e.get("sfx") is False:
                    continue
                if k in ("hp", "laptop"):
                    ev.append(("swoosh", t0))
                    for kk in (e.get("n") if isinstance(e.get("n"), list) else [])[1:]:
                        ev.append(("notif" if e["screen"][0] in ("chat", "notif") else "pop", kk[0]))
                elif k == "stempel":
                    ev.append(("stamp", t0))
                elif k in ("cta", "tagbesar", "pill"):
                    ev.append(("pop", t0))
                    if k == "cta":
                        ev.append(("ding", t0 + 0.15))
                elif k == "flash":
                    ev.append(("hit", t0))
            for (ts, amp, dd) in sh.get("shake", []):
                ev.append(("hit", ts))
            for snd, ts in sh.get("sfx", []):
                ev.append((snd, ts))
        return sorted(ev, key=lambda x: x[1])

    # ---------------------------------------------------------------- cek resep viral
    def cek_viral(self):
        """Laporan resep viral (ASCII supaya aman di konsol Windows)."""
        rep = []

        def r(ok, msg):
            rep.append(("[OK] " if ok else "[!!] ") + msg)

        v0 = self.vo[0] if self.vo else {"text": "", "t0": 9}
        txt0 = v0["text"].lower()
        r(float(v0["t0"]) <= 0.2, f"hook mulai di detik {float(v0['t0']):.1f} (target <= 0.2)")
        r("kamu" in txt0 and txt0.strip().endswith("?"), "hook berupa pertanyaan yang menyebut 'kamu'")
        r(len(v0["text"]) <= 95, f"hook {len(v0['text'])} huruf (target <= 95, selesai < 6 dtk)")
        sh0 = self.shots[0]
        has_tag = any(a.get("tag") and self.tag_on(a) <= 0.05 for a in sh0.get("actors", []))
        r(has_tag, "label melayang sudah terlihat di frame pertama")
        lens = [s_["t1"] - s_["t0"] for s_ in self.shots]
        body = lens[:-1] if len(lens) > 1 else lens
        avg = sum(body) / len(body)
        r(avg <= 2.6, f"rata-rata panjang shot {avg:.2f} dtk (target <= 2.6)")
        longest = max(body)
        r(longest <= 4.5, f"shot terpanjang {longest:.2f} dtk (target <= 4.5, selain penutup)")
        if self.vo and all("dur" in v for v in self.vo):
            # tempo narasi: video viral ~5.3+ suku kata/dtk, nyaris tanpa jeda antar kalimat
            syl = sum(len(re.findall(r"[aiueo]+", re.sub(r"\[[^\]]*\]", "", v.get("tts", v["text"])).lower()))
                      for v in self.vo)
            talk = sum(float(v["dur"]) for v in self.vo)
            r(syl / talk >= 5.2, f"tempo narasi {syl / talk:.1f} suku kata/dtk (target >= 5.2, atur voice_speed)")
            gaps = [float(b["t0"]) - float(a["t0"]) - float(a["dur"]) for a, b in zip(self.vo, self.vo[1:])]
            if gaps:
                r(sum(gaps) / len(gaps) <= 0.2,
                  f"jeda antar kalimat rata-rata {sum(gaps) / len(gaps):.2f} dtk (target <= 0.2, atur \"jeda\")")
        r(bool(self.cfg.get("backsound", True)), "musik latar + efek mengisi jeda (video viral tidak pernah hening)")
        moving = sum(1 for s_ in self.shots if len(s_.get("cam", [])) > 1)
        r(moving >= 0.8 * len(self.shots), f"kamera bergerak di {moving}/{len(self.shots)} shot")
        multi = sum(1 for a, b, tx in self.caps if len(tx.split()) > 2)
        r(multi <= 0.1 * max(1, len(self.caps)), f"subtitle 1-2 kata ({multi} potongan > 2 kata)")
        last = self.vo[-1]["text"].lower() if self.vo else ""
        r("komen" in last, "kalimat terakhir mengajak komentar")
        r(30 <= self.dur <= 180, f"durasi {self.dur:.1f} dtk (30-180)")
        return rep
