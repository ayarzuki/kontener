"""Style 09 — Anatomi 3D (v2): diorama 3D low-poly sinematik + cutaway + rantai sebab-akibat.

Mendukung kamera 3D penuh (isometrik, cutaway bawah tanah/bawah air, low-angle Dutch roll,
bird's-eye top-down 90°, macro close-up, orbit 180°), kabut atmosferik, hujan/partikel cahaya,
vignette sinematik, callout berjangkar 3D, kartu bukti + baris sumber fakta, stempel dampak,
dan subtitle karaoke kotak gelap + sorotan kuning.
"""
import importlib.util
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FONTS_DIR = ROOT / "assets" / "fonts"
sys.path.insert(0, str(HERE))
import diorama3d as d3  # noqa: E402

W, H, FPS = 1080, 1920, 30
CAP_Y = 1495

STAMP_STYLES = {
    "merah": ((248, 108, 94), (92, 22, 18)),
    "hijau": ((104, 214, 152), (20, 74, 48)),
    "teal":  ((54, 196, 182), (12, 68, 64)),
    "emas":  ((255, 206, 72), (96, 62, 10)),
    "abu":   ((216, 226, 238), (34, 42, 54)),
    "putih": ((255, 255, 255), (26, 34, 46)),
}


def _font(name, size):
    p = FONTS_DIR / name
    if p.is_file():
        return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def load_story(name):
    path = HERE / "cerita" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"cerita9_{name.replace('-', '_')}", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _unpack_cam(k):
    roll = float(k[4]) if len(k) > 4 else 0.0
    return k[0], k[1], k[2], float(k[3]), roll


def _eval_cam(keys, t):
    """Interpolasi kamera 3D [(t, eye, target, fov[, roll]), ...] dengan easing halus."""
    if not keys:
        return (0, 6, 12), (0, 1.5, 0), 36.0, 0.0
    k0 = _unpack_cam(keys[0])
    if len(keys) == 1 or t <= k0[0]:
        return k0[1], k0[2], k0[3], k0[4]
    kl = _unpack_cam(keys[-1])
    if t >= kl[0]:
        return kl[1], kl[2], kl[3], kl[4]
    for a_raw, b_raw in zip(keys[:-1], keys[1:]):
        a, b = _unpack_cam(a_raw), _unpack_cam(b_raw)
        if a[0] <= t <= b[0]:
            u = d3.ease((t - a[0]) / max(1e-6, b[0] - a[0]))
            eye = tuple(d3.lerp(a[1][i], b[1][i], u) for i in range(3))
            tgt = tuple(d3.lerp(a[2][i], b[2][i], u) for i in range(3))
            fov = d3.lerp(a[3], b[3], u)
            roll = d3.lerp(a[4], b[4], u)
            return eye, tgt, fov, roll
    return kl[1], kl[2], kl[3], kl[4]


def _make_vignette_mask(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w * 0.5) / (w * 0.52)
    ny = (yy - h * 0.46) / (h * 0.56)
    r2 = np.clip(nx * nx + ny * ny, 0.0, 2.0)
    return np.clip((r2 - 0.52) / 1.15, 0.0, 1.0)[..., None]


class Renderer:
    def __init__(self, cfg):
        self.cfg = cfg
        self.cps = float(cfg.get("caption_cps", 14.5))
        self.vo = cfg.get("voiceover", [])
        self.story = load_story(cfg["story"])
        ctx = dict(L=self.L, D=self.D, E=self.E, cfg=cfg)
        self.shots, self.dur = self.story.build(ctx)
        self.shots.sort(key=lambda s: s["t0"])
        bounds = [s["t0"] for s in self.shots[1:]] + [self.dur]
        for s, b in zip(self.shots, bounds):
            s["t1"] = b
        self.scenes, self.starts = [], []
        for s in self.shots:
            a, b = int(round(s["t0"] * FPS)), int(round(s["t1"] * FPS))
            self.starts.append(a)
            self.scenes.append((s["name"], max(1, b - a)))
        self.total = int(round(self.dur * FPS))
        self._fonts = {}
        self._vig = _make_vignette_mask(W, H)
        self.caps = self._build_captions()
        cfg["_sfx"] = self._sfx_events()
        cfg["_mood"] = getattr(self.story, "MOOD", lambda L, E: [(0.0, "cerah")])(self.L, self.E)

    # ---------------------------------------------------------------- timing narasi
    def D(self, i):
        v = self.vo[i]
        return float(v.get("dur", len(re.sub(r"\[[^\]]*\]\s*", "", v.get("tts", v["text"]))) / self.cps))

    def L(self, i, frac=0.0):
        return float(self.vo[i]["t0"]) + self.D(i) * float(frac)

    def E(self, i):
        return self.L(i, 1.0)

    def cut_times(self):
        return [s["t0"] for s in self.shots[1:]]

    def shot_at(self, t):
        for s in self.shots:
            if s["t0"] <= t < s["t1"]:
                return s
        return self.shots[-1]

    def fnt(self, name, size):
        k = (name, int(size))
        if k not in self._fonts:
            self._fonts[k] = _font(name, int(size))
        return self._fonts[k]

    # ---------------------------------------------------------------- karaoke captions
    def _build_captions(self):
        chunks = []
        for i, v in enumerate(self.vo):
            txt = re.sub(r"\s+", " ", v.get("text", "")).strip()
            if not txt:
                continue
            t0 = float(v["t0"])
            dur = self.D(i)
            words = txt.split()
            weights = [max(1.5, len(re.sub(r"[^\w]", "", w)) + (1.8 if re.search(r"[.,?!—-]$", w) else 0.0))
                       for w in words]
            tot = sum(weights) or 1.0
            cur = t0
            wt = []
            for w, wg in zip(words, weights):
                wd = dur * (wg / tot)
                wt.append((w, cur, cur + wd))
                cur += wd
            group, glen = [], 0
            for item in wt:
                w = item[0]
                if group and (len(group) >= 4 or glen + len(w) > 22):
                    chunks.append((group[0][1], group[-1][2], group))
                    group, glen = [], 0
                group.append(item)
                glen += len(w) + 1
            if group:
                chunks.append((group[0][1], group[-1][2], group))
        return chunks

    # ---------------------------------------------------------------- efek atmosfer layar
    def _draw_atmosphere(self, draw, sh, t):
        if sh.get("rain"):
            # Hujan lembut merata di seluruh layar (pakai bilangan prima agar tidak pernah sejajar!)
            for i in range(48):
                x = ((i * 211.7 + (i * i * 17.3) + t * 180.0) % (W + 120)) - 60
                y = ((i * 389.1 + t * (1080.0 + (i % 4) * 140.0)) % (H + 200)) - 100
                ln = 32 + (i % 3) * 14
                draw.line([(x, y), (x - 8, y + ln)], fill=(212, 230, 246, 86), width=2)
        if sh.get("motes"):
            # Partikel cahaya hangat melayang naik (suasana harapan/aman)
            for i in range(24):
                seed = i * 53.7
                x = (seed * 41.0 + math.sin(t * 1.1 + i) * 48.0) % W
                y = H - ((seed * 29.0 + t * (52 + (i % 5) * 14)) % (H + 100))
                r = 4 + (i % 3) * 2
                a = int(110 + 70 * math.sin(t * 3.0 + i))
                draw.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 186, max(20, a)))

    # ---------------------------------------------------------------- overlay helpers
    def _draw_series_badge(self, draw):
        sr = self.cfg.get("series") or ["Anatomi", "Skripsi"]
        if isinstance(sr, str):
            parts = sr.split(None, 1)
            w1, w2 = (parts[0], parts[1]) if len(parts) > 1 else (sr, "")
        else:
            w1, w2 = sr[0], (sr[1] if len(sr) > 1 else "")
        f = self.fnt("Poppins-Bold.ttf", 34)
        tw1 = draw.textbbox((0, 0), w1, font=f)[2]
        tw2 = (draw.textbbox((0, 0), " " + w2, font=f)[2]) if w2 else 0
        pad_x, pad_y = 26, 12
        bw = tw1 + tw2 + pad_x * 2
        bh = 58
        x1 = W - 44
        x0 = x1 - bw
        y0 = 66
        draw.rounded_rectangle((x0, y0, x1, y0 + bh), radius=18, fill=(24, 30, 38, 224))
        draw.text((x0 + pad_x, y0 + pad_y - 2), w1, font=f, fill=(255, 255, 255, 255))
        if w2:
            accent = tuple(self.cfg.get("series_accent", [45, 212, 191])) + (255,)
            draw.text((x0 + pad_x + tw1, y0 + pad_y - 2), " " + w2, font=f, fill=accent)

    def _draw_decals(self, draw, scene, cam):
        for pos, text, col, bg, size in scene.decals:
            sx, sy, z = cam.project_one(pos)
            if z <= 0.2 or sx < -160 or sx > W + 160 or sy < -160 or sy > H + 160:
                continue
            f = self.fnt("Poppins-Bold.ttf", max(18, min(68, int(size * (12.0 / max(4.2, z))))))
            bb = draw.textbbox((0, 0), text, font=f)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            if bg is not None:
                px, py = 14, 7
                draw.rounded_rectangle((sx - tw / 2 - px, sy - th / 2 - py,
                                        sx + tw / 2 + px, sy + th / 2 + py),
                                       radius=10, fill=tuple(bg) + (235,))
            draw.text((sx - tw / 2, sy - th / 2 - bb[1] * 0.35), text, font=f,
                      fill=tuple(col) + (255,), stroke_width=2 if bg is None else 0,
                      stroke_fill=(20, 26, 34, 220))

    def _draw_callout(self, draw, c, t, cam):
        t0 = c.get("t0", 0.0)
        t1 = c.get("t1", 1e9)
        if not (t0 <= t <= t1):
            return
        u = d3.ease_back((t - t0) / 0.24)
        if u <= 0.02:
            return
        ax, ay, az = cam.project_one(c["anchor"])
        if az <= 0.2:
            return
        f = self.fnt("Poppins-Bold.ttf", int(c.get("size", 30)))
        txt = c["text"].upper()
        bb = draw.textbbox((0, 0), txt, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        full_pw, full_ph = tw + 42, th + 24
        dx, dy = c.get("offset", (0, -190))
        margin_x = full_pw * 0.5 + 34
        bx = max(margin_x, min(W - margin_x, ax + dx))
        by = max(175, min(CAP_Y - 125, ay + dy))
        pw, ph = full_pw * min(1.0, u), full_ph * min(1.0, u)
        stem_y = by + ph * 0.5 if ay > by else by - ph * 0.5
        line_col = tuple(c.get("line_col", [38, 46, 56])) + (232,)
        draw.line([(ax, ay), (bx, stem_y)], fill=line_col, width=4)
        dot_col = tuple(c.get("dot", [15, 118, 110])) + (255,)
        draw.ellipse((ax - 11, ay - 11, ax + 11, ay + 11), fill=dot_col, outline=(30, 36, 44, 255), width=3)
        x0, y0, x1, y1 = bx - pw * 0.5, by - ph * 0.5, bx + pw * 0.5, by + ph * 0.5
        draw.rounded_rectangle((x0 + 4, y0 + 6, x1 + 4, y1 + 6), radius=14, fill=(14, 20, 28, 56))
        draw.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=(255, 255, 255, 248),
                               outline=(46, 54, 66, 235), width=3)
        if u > 0.45:
            draw.text((bx - tw * 0.5, by - th * 0.5 - bb[1] * 0.3), txt, font=f, fill=(26, 32, 42, 255))

    def _draw_stamp(self, draw, st, t):
        t0 = st["t0"]
        t1 = st.get("t1", t0 + 1.5)
        if not (t0 <= t <= t1):
            return
        dt = t - t0
        sc = d3.ease_back(dt / 0.22, k=2.0)
        fade = 1.0 if t < t1 - 0.18 else max(0.0, (t1 - t) / 0.18)
        size = max(24, int(st.get("size", 112) * sc))
        f = self.fnt("Anton-Regular.ttf", size)
        txt = st["text"].upper()
        bb = draw.textbbox((0, 0), txt, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        cx = st.get("x", W * 0.5)
        cy = st.get("y", 940)
        fill_c, stroke_c = STAMP_STYLES.get(st.get("tier", "merah"), STAMP_STYLES["merah"])
        a = int(255 * fade)
        draw.text((cx - tw * 0.5 + 6, cy - th * 0.5 + 8), txt, font=f,
                  fill=(14, 18, 24, int(115 * fade)), stroke_width=8, stroke_fill=(14, 18, 24, int(115 * fade)))
        draw.text((cx - tw * 0.5, cy - th * 0.5), txt, font=f,
                  fill=fill_c + (a,), stroke_width=8, stroke_fill=stroke_c + (a,))

    def _wrap_text(self, draw, txt, font, max_w):
        lines, cur = [], ""
        for w in txt.split():
            cand = (cur + " " + w).strip()
            if cur and draw.textbbox((0, 0), cand, font=font)[2] > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = cand
        if cur:
            lines.append(cur)
        return lines

    def _draw_proof_card(self, draw, pc, t):
        t0 = pc["t0"]
        t1 = pc.get("t1", t0 + 4.0)
        if not (t0 <= t <= t1):
            return
        u = d3.ease_out((t - t0) / 0.28)
        fade = 1.0 if t < t1 - 0.2 else max(0.0, (t1 - t) / 0.2)
        f_top = self.fnt("Poppins-Bold.ttf", 25)
        f_sub = self.fnt("Poppins-Medium.ttf", 30)
        h1 = pc["title"].upper()
        max_w = W - 180
        body_lines = self._wrap_text(draw, pc["body"], f_sub, max_w)
        w1 = draw.textbbox((0, 0), h1, font=f_top)[2]
        w2 = max(draw.textbbox((0, 0), ln, font=f_sub)[2] for ln in body_lines)
        bw = min(W - 96, max(w1, w2) + 64)
        bh = 74 + len(body_lines) * 42
        x0 = 52 - int((1.0 - u) * 80)
        y0 = pc.get("y", 175)
        accent = tuple(pc.get("accent", [15, 118, 110]))
        a_bg = int(244 * fade)
        draw.rounded_rectangle((x0 + 4, y0 + 6, x0 + bw + 4, y0 + bh + 6), radius=20, fill=(14, 20, 28, int(52 * fade)))
        draw.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=20, fill=(255, 255, 255, a_bg),
                               outline=accent + (int(200 * fade),), width=3)
        draw.text((x0 + 30, y0 + 20), h1, font=f_top, fill=accent + (int(255 * fade),))
        for li, ln in enumerate(body_lines):
            draw.text((x0 + 30, y0 + 58 + li * 42), ln, font=f_sub, fill=(30, 36, 46, int(255 * fade)))

    def _draw_meter(self, draw, mt, t):
        t0, t1 = mt["t0"], mt.get("t1", 1e9)
        if not (t0 <= t <= t1):
            return
        u = d3.ease((t - t0) / max(0.1, mt.get("dur", 1.8)))
        val = int(round(d3.lerp(mt.get("v0", 20), mt.get("v1", 100), u)))
        x0, y0, bw, bh = W - 156, 480, 62, 520
        draw.rounded_rectangle((x0 - 8, y0 - 8, x0 + bw + 8, y0 + bh + 8), radius=22,
                               fill=(24, 30, 38, 210))
        fill_h = int(bh * (val / 100.0))
        inv = mt.get("danger", False)
        if inv:
            col = (242, 88, 78, 255) if val > 65 else (248, 186, 66, 255)
        else:
            col = (242, 102, 90, 255) if val < 50 else ((248, 198, 66, 255) if val < 85 else (38, 196, 174, 255))
        if fill_h > 8:
            draw.rounded_rectangle((x0, y0 + bh - fill_h, x0 + bw, y0 + bh), radius=14, fill=col)
        for k in range(1, 5):
            yy = y0 + int(bh * k / 5)
            draw.line([(x0 + 8, yy), (x0 + bw - 8, yy)], fill=(255, 255, 255, 140), width=3)
        f_num = self.fnt("Anton-Regular.ttf", 58)
        f_lbl = self.fnt("Poppins-Bold.ttf", 24)
        nt = f"{val}%"
        bb = draw.textbbox((0, 0), nt, font=f_num)
        draw.text((x0 + bw * 0.5 - (bb[2] - bb[0]) * 0.5, y0 - 76), nt, font=f_num,
                  fill=(255, 214, 82, 255), stroke_width=5, stroke_fill=(24, 30, 38, 255))
        lb = mt.get("label", "SIAP SIDANG")
        bb2 = draw.textbbox((0, 0), lb, font=f_lbl)
        draw.text((x0 + bw * 0.5 - (bb2[2] - bb2[0]) * 0.5, y0 + bh + 18), lb, font=f_lbl,
                  fill=(255, 255, 255, 245), stroke_width=4, stroke_fill=(24, 30, 38, 230))

    def _draw_cta(self, draw, cta, t):
        t0, t1 = cta["t0"], cta.get("t1", 1e9)
        if not (t0 <= t <= t1):
            return
        u = d3.ease_back((t - t0) / 0.30)
        cx, cy = W * 0.5, cta.get("y", 420)
        bw, bh = int(850 * min(1.0, u)), int(286 * min(1.0, u))
        if bw < 60:
            return
        x0, y0, x1, y1 = cx - bw * 0.5, cy - bh * 0.5, cx + bw * 0.5, cy + bh * 0.5
        draw.rounded_rectangle((x0 + 8, y0 + 10, x1 + 8, y1 + 10), radius=30, fill=(14, 22, 28, 78))
        draw.rounded_rectangle((x0, y0, x1, y1), radius=30, fill=(15, 118, 110, 244),
                               outline=(255, 255, 255, 235), width=5)
        if u < 0.55:
            return
        f_tag = self.fnt("Poppins-Bold.ttf", 28)
        f_url = self.fnt("Anton-Regular.ttf", 72)
        f_sub = self.fnt("Poppins-Medium.ttf", 30)
        top_t = cta.get("kicker", "DOSENKU • GRATIS UNTUK MULAI")
        url_t = cta.get("url", "dosenku.biz.id")
        sub_t = cta.get("sub", "Skripsi terarah. Dosen senang.")
        for txt, f, yy, col in (
            (top_t, f_tag, y0 + 34, (194, 248, 240, 255)),
            (url_t, f_url, y0 + 82, (255, 255, 255, 255)),
            (sub_t, f_sub, y0 + 198, (230, 252, 248, 255)),
        ):
            bb = draw.textbbox((0, 0), txt, font=f)
            draw.text((cx - (bb[2] - bb[0]) * 0.5, yy), txt, font=f, fill=col)

    def _draw_comment_pill(self, draw, cp, t):
        t0, t1 = cp["t0"], cp.get("t1", 1e9)
        if not (t0 <= t <= t1):
            return
        u = d3.ease_back((t - t0) / 0.28)
        f = self.fnt("Poppins-Bold.ttf", int(cp.get("size", 34)))
        txt = cp["text"]
        bb = draw.textbbox((0, 0), txt, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bw, bh = int((tw + 60) * min(1.0, u)), int((th + 34) * min(1.0, u))
        cx, cy = W * 0.5, cp.get("y", 630)
        x0, y0, x1, y1 = cx - bw * 0.5, cy - bh * 0.5, cx + bw * 0.5, cy + bh * 0.5
        draw.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=(255, 210, 74, 248),
                               outline=(32, 38, 48, 245), width=4)
        if u > 0.5:
            draw.text((cx - tw * 0.5, cy - th * 0.5 - bb[1] * 0.3), txt, font=f, fill=(24, 30, 38, 255))

    def _draw_source_bar(self, draw, src):
        if not src:
            return
        f = self.fnt("Poppins-Medium.ttf", 24)
        txt = f"Sumber: {src}"
        bb = draw.textbbox((0, 0), txt, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        cx = W * 0.5
        y0 = H - 142
        draw.rounded_rectangle((cx - tw * 0.5 - 20, y0 - 8, cx + tw * 0.5 + 20, y0 + th + 12),
                               radius=12, fill=(18, 24, 32, 185))
        draw.text((cx - tw * 0.5, y0), txt, font=f, fill=(236, 244, 250, 245))

    def _draw_caption(self, draw, t):
        active = None
        for c0, c1, wt in self.caps:
            if c0 - 0.04 <= t <= c1 + 0.08:
                active = wt
                break
        if not active:
            return
        f = self.fnt("Poppins-Bold.ttf", 48)
        space_w = draw.textbbox((0, 0), " ", font=f)[2]
        lines, cur, cur_w = [], [], 0
        for item in active:
            w = item[0]
            ww = draw.textbbox((0, 0), w, font=f)[2]
            if cur and cur_w + space_w + ww > 780:
                lines.append((cur, cur_w))
                cur, cur_w = [item], ww
            else:
                cur_w = ww if not cur else cur_w + space_w + ww
                cur.append(item)
        if cur:
            lines.append((cur, cur_w))

        line_h = 74
        y_start = CAP_Y - (len(lines) - 1) * (line_h // 2)
        for li, (row, row_w) in enumerate(lines):
            cy = y_start + li * line_h
            pad_x, pad_y = 26, 12
            bx0 = W * 0.5 - row_w * 0.5 - pad_x
            bx1 = W * 0.5 + row_w * 0.5 + pad_x
            by0 = cy - 36
            by1 = cy + 38
            draw.rounded_rectangle((bx0, by0, bx1, by1), radius=18, fill=(18, 24, 32, 224))
            x = W * 0.5 - row_w * 0.5
            for w, wt0, wt1 in row:
                ww = draw.textbbox((0, 0), w, font=f)[2]
                is_hi = wt0 - 0.03 <= t <= wt1 + 0.03
                if is_hi:
                    draw.rounded_rectangle((x - 9, by0 + 5, x + ww + 9, by1 - 5), radius=12,
                                           fill=(248, 202, 58, 255))
                    draw.text((x, by0 + pad_y - 6), w, font=f, fill=(22, 26, 34, 255))
                else:
                    draw.text((x, by0 + pad_y - 6), w, font=f, fill=(252, 254, 255, 255))
                x += ww + space_w

    def _draw_footer(self, draw, t):
        ft = self.cfg.get("footer")
        if not ft:
            return
        if t < 4.0 and "dosenku" in ft.lower():
            return
        f = self.fnt("Poppins-Medium.ttf", 24)
        bb = draw.textbbox((0, 0), ft, font=f)
        draw.text((W * 0.5 - (bb[2] - bb[0]) * 0.5, H - 72), ft, font=f,
                  fill=(240, 246, 250, 210), stroke_width=3, stroke_fill=(20, 28, 36, 175))

    # ---------------------------------------------------------------- frame
    def frame(self, g):
        t = g / FPS
        sh = self.shot_at(t)
        eye, tgt, fov, roll = _eval_cam(sh.get("cam"), t)
        sx_o = sy_o = 0.0
        for ts, amp, dd in sh.get("shake", []):
            if ts <= t < ts + dd:
                u = (t - ts) / dd
                s = amp * (1.0 - u) ** 2
                sx_o += s * math.sin((t - ts) * 68.0)
                sy_o += s * math.cos((t - ts) * 84.0)
        if sx_o or sy_o:
            eye = (eye[0] + sx_o, eye[1] + sy_o, eye[2])
            tgt = (tgt[0] + sx_o * 0.6, tgt[1] + sy_o * 0.6, tgt[2])

        cam = d3.Camera(eye, tgt, fov=fov, roll=roll, w=W, h=H)
        sky = sh.get("sky", ((182, 222, 246), (222, 242, 244), (206, 232, 186)))
        fog = sh.get("fog")
        scene = d3.Scene(
            sun=sh.get("sun", (0.42, 0.72, 0.56)),
            fog_col=fog[0] if fog else None,
            fog_near=fog[1] if fog else 16.0,
            fog_far=fog[2] if fog else 36.0,
            ambient_tint=sh.get("ambient_tint", (1.0, 1.0, 1.0)),
        )
        sh["draw"](scene, t)
        rgb = scene.render(cam, bg_top=sky[0], bg_mid=sky[1], bg_bot=sky[2])

        # Vignette sinematik halus
        vig = float(sh.get("vignette", 0.14))
        if vig > 0.01:
            rgb = np.clip(rgb.astype(np.float32) * (1.0 - self._vig * vig), 0, 255).astype(np.uint8)

        im = Image.fromarray(rgb).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(ov)

        self._draw_atmosphere(draw, sh, t)
        self._draw_decals(draw, scene, cam)
        self._draw_series_badge(draw)
        for c in sh.get("callouts", []):
            self._draw_callout(draw, c, t, cam)
        for pc in sh.get("proof_cards", []):
            self._draw_proof_card(draw, pc, t)
        for mt in sh.get("meters", []):
            self._draw_meter(draw, mt, t)
        for st in sh.get("stamps", []):
            self._draw_stamp(draw, st, t)
        for ct in sh.get("cta_cards", []):
            self._draw_cta(draw, ct, t)
        for cp in sh.get("comment_pills", []):
            self._draw_comment_pill(draw, cp, t)
        self._draw_source_bar(draw, sh.get("source"))
        self._draw_caption(draw, t)
        self._draw_footer(draw, t)

        out = Image.alpha_composite(im, ov).convert("RGB")
        return np.asarray(out)

    # ---------------------------------------------------------------- sfx
    def _sfx_events(self):
        ev = [("whoosh", t) for t in self.cut_times()]
        for sh in self.shots:
            for c in sh.get("callouts", []):
                ev.append(("pop", c.get("t0", sh["t0"])))
            for pc in sh.get("proof_cards", []):
                ev.append(("pop", pc["t0"]))
            for st in sh.get("stamps", []):
                tier = st.get("tier", "merah")
                snd = st.get("sfx") or ("ding" if tier in ("hijau", "teal") else ("fanfare" if tier == "emas" else "crash"))
                ev.append((snd, st["t0"]))
            for ct in sh.get("cta_cards", []):
                ev.append(("ding", ct["t0"]))
            for kind, ts in sh.get("sfx", []):
                ev.append((kind, ts))
        return sorted(ev, key=lambda x: x[1])

    # ---------------------------------------------------------------- cek resep viral
    def cek_viral(self):
        rep = []

        def r(ok, msg):
            rep.append(("[OK] " if ok else "[!!] ") + msg)

        v0 = self.vo[0] if self.vo else {"text": "", "t0": 9}
        txt0 = v0["text"].lower()
        r(float(v0["t0"]) <= 0.2, f"hook mulai di detik {float(v0['t0']):.1f} (target <= 0.2)")
        r("kamu" in txt0, "hook menyapa penonton secara langsung ('kamu')")
        r(len(v0["text"]) <= 95, f"hook {len(v0['text'])} huruf (target <= 95)")

        all_txt = " ".join(v["text"].lower() for v in self.vo)
        n_turn = len(re.findall(r"\b(tapi|padahal|ternyata|artinya|lapisan)\b", all_txt))
        n_act = len(re.findall(r"\b(jadi|pertama|kedua|ketiga|langkah)\b", all_txt))
        r(n_turn >= 3 and n_act >= 3,
          f"alur eskalasi->solusi: {n_turn} belokan & {n_act} aksi nyata (target >= 3)")

        lens = [s["t1"] - s["t0"] for s in self.shots]
        body = lens[:-1] if len(lens) > 1 else lens
        avg = sum(body) / max(1, len(body))
        r(avg <= 4.3, f"rata-rata panjang shot {avg:.2f} dtk (target <= 4.3)")
        moving = sum(1 for s in self.shots if len(s.get("cam", [])) > 1)
        r(moving >= 0.8 * len(self.shots), f"kamera 3D bergerak di {moving}/{len(self.shots)} shot")
        angles = {s.get("angle", "iso") for s in self.shots}
        r(len(angles) >= 4, f"variasi sudut kamera ({len(angles)} tipe): {', '.join(sorted(angles))} (target >= 4)")

        n_callouts = sum(len(s.get("callouts", [])) for s in self.shots)
        n_stamps = sum(len(s.get("stamps", [])) for s in self.shots)
        r(n_callouts >= 3 and n_stamps >= 3,
          f"elemen visual tanpa suara: {n_callouts} callout & {n_stamps} stempel dampak")
        r(bool(self.cfg.get("backsound", True)), "musik latar adaptif + foley fisik aktif")

        last = self.vo[-1]["text"].lower() if self.vo else ""
        r("?" in last or "komen" in last or "komentar" in last,
          "penutup memancing komentar penonton")

        if self.vo and all("dur" in v for v in self.vo):
            gaps = [float(b["t0"]) - float(a["t0"]) - float(a["dur"]) for a, b in zip(self.vo, self.vo[1:])]
            if gaps:
                r(sum(gaps) / len(gaps) <= 0.25,
                  f"jeda antar kalimat rata-rata {sum(gaps) / len(gaps):.2f} dtk (target <= 0.25)")
        return rep
