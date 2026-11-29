"""Gambar untuk style-08 (salinan style-07, label melayang). Semua digambar kode: tokoh kepala bulat, label emas, HP, latar 2.5D.

Satuan "unit" = piksel layar saat kamera zoom 1. Sprite tokoh dibuat 2 px/unit (M) supaya tetap tajam saat close-up,
digambar 2x lagi lalu diperkecil (anti-alias). Jangkar tokoh = titik tengah kaki.
"""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FD = ROOT / "assets" / "fonts"
M = 2  # px per unit pada sprite master
SS = 2  # supersample saat menggambar

INK = (38, 30, 28)
WHITE = (255, 255, 255)
CREAM = (252, 246, 234)
GOLD_T, GOLD_B, GOLD_O = (255, 222, 112), (241, 168, 52), (92, 58, 16)
TEAL = (15, 118, 110)
TEAL_L = (45, 170, 156)
RED = (226, 72, 58)
SKINS = [(247, 214, 186), (236, 190, 152), (214, 160, 118), (190, 136, 96)]

_fc = {}


def F(size, name="Bold"):
    k = (name, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(str(FD / f"Poppins-{name}.ttf"), max(1, int(size)))
    return _fc[k]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def mix(a, b, u):
    return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


class Pen:
    """Kanvas dengan satuan unit; k = piksel per unit (sudah termasuk supersample)."""

    def __init__(self, w, h, k, ox=0.0, oy=0.0, mode="RGBA", bg=(0, 0, 0, 0)):
        self.w, self.h, self.k, self.ox, self.oy = w, h, k, ox, oy
        self.im = Image.new(mode, (int(round(w * k)), int(round(h * k))), bg)
        self.d = ImageDraw.Draw(self.im)

    def P(self, x, y):
        return ((x + self.ox) * self.k, (y + self.oy) * self.k)

    def B(self, box):
        x0, y0 = self.P(box[0], box[1])
        x1, y1 = self.P(box[2], box[3])
        return [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]

    def W(self, w):
        return max(1, int(round(w * self.k)))

    def rect(self, box, fill, r=0, ol=INK, w=5):
        self.d.rounded_rectangle(self.B(box), r * self.k, fill=fill, outline=ol if ol else None,
                                 width=self.W(w) if ol else 0)

    def ell(self, box, fill, ol=INK, w=5):
        self.d.ellipse(self.B(box), fill=fill, outline=ol if ol else None, width=self.W(w) if ol else 0)

    def circ(self, x, y, r, fill, ol=INK, w=5):
        self.ell((x - r, y - r, x + r, y + r), fill, ol, w)

    def poly(self, pts, fill, ol=INK, w=5):
        p = [self.P(x, y) for x, y in pts]
        if fill is not None:
            self.d.polygon(p, fill=fill)
        if ol:
            self.d.line(p + [p[0]], fill=ol, width=self.W(w), joint="curve")

    def line(self, pts, col=INK, w=5, caps=True):
        p = [self.P(x, y) for x, y in pts]
        self.d.line(p, fill=col, width=self.W(w), joint="curve")
        if caps:
            r = w / 2
            for x, y in (pts[0], pts[-1]):
                self.d.ellipse(self.B((x - r, y - r, x + r, y + r)), fill=col)

    def arc(self, box, a0, a1, col=INK, w=5):
        self.d.arc(self.B(box), a0, a1, fill=col, width=self.W(w))

    def chord(self, box, a0, a1, fill, ol=INK, w=4):
        self.d.chord(self.B(box), a0, a1, fill=fill, outline=ol, width=self.W(w))

    def text(self, xy, s, size, col=INK, anchor="mm", name="Bold", stroke=0, scol=None):
        self.d.text(self.P(*xy), s, font=F(size * self.k, name), fill=col, anchor=anchor,
                    stroke_width=int(stroke * self.k), stroke_fill=scol or col)

    def tlen(self, s, size, name="Bold"):
        return F(size * self.k, name).getlength(s) / self.k

    def layer(self):
        return Pen(self.w, self.h, self.k, self.ox, self.oy)

    def paste_masked(self, lay, mask_pts=None, mask_ell=None):
        """Tempel layer lain, dipotong oleh poligon / elips (dalam unit)."""
        m = Image.new("L", self.im.size, 0)
        md = ImageDraw.Draw(m)
        if mask_pts:
            md.polygon([self.P(x, y) for x, y in mask_pts], fill=255)
        if mask_ell:
            md.ellipse(self.B(mask_ell), fill=255)
        a = np.minimum(np.asarray(lay.im.getchannel("A")), np.asarray(m))
        lay.im.putalpha(Image.fromarray(a))
        self.im.alpha_composite(lay.im)

    def done(self, scale):
        """Perkecil ke `scale` px/unit."""
        return self.im.resize((int(round(self.w * scale)), int(round(self.h * scale))), Image.LANCZOS)


def vgrad(w, h, c0, c1):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c0, float) * (1 - y) + np.array(c1, float) * y
    return Image.fromarray(np.broadcast_to(a, (h, w, 3)).astype(np.uint8))


# ====================================================================== TOKOH
# geometri (unit, asal = tengah kaki, y ke atas negatif)
HEAD_Y, HEAD_R = -458, 118
SHO_Y, HIP_Y = -352, -168
CW, CH, AX, AY = 520, 760, 260, 730  # kanvas sprite & posisi jangkar kaki di kanvas


def look(**kw):
    """Tampilan tokoh sebagai tuple hashable (dipakai cache)."""
    return tuple(sorted(kw.items()))


def tag_anchor_y(lk):
    """Jarak (unit, negatif) dari kaki ke puncak kepala + rambut, untuk posisi label."""
    d = dict(lk)
    if d.get("jenis") == "kucing":
        return -330
    top = HEAD_Y - HEAD_R
    extra = {"hijab": 30, "pendek": 26, "keriting": 30, "sanggul": 52, "kuncir": 8, "topi": 34}.get(d.get("rambut"), 6)
    return top - extra


POSES = {
    "turun": ([(-74, -335), (-96, -258), (-92, -188)], [(74, -335), (96, -258), (92, -188)]),
    "hp": ([(-74, -335), (-86, -262), (-34, -270)], [(74, -335), (86, -262), (34, -270)]),
    "kucek": ([(-74, -335), (-96, -258), (-92, -188)], [(74, -335), (112, -330), (44, -470)]),
    "angkat": ([(-74, -335), (-138, -420), (-160, -528)], [(74, -335), (138, -420), (160, -528)]),
    "tunjuk": ([(-74, -335), (-96, -258), (-92, -188)], [(74, -335), (160, -372), (236, -392)]),
    "lipat": ([(-74, -335), (-70, -252), (42, -262)], [(74, -335), (70, -266), (-42, -252)]),
    "garuk": ([(-74, -335), (-96, -258), (-92, -188)], [(74, -335), (150, -420), (104, -548)]),
    "kertas": ([(-74, -335), (-84, -262), (-52, -268)], [(74, -335), (84, -262), (52, -268)]),
    "dagu": ([(-74, -335), (-70, -252), (42, -262)], [(74, -335), (92, -300), (36, -372)]),
    "ketik": ([(-74, -335), (-92, -250), (-56, -214)], [(74, -335), (92, -250), (56, -214)]),
    "kopi": ([(-74, -335), (-96, -258), (-92, -188)], [(74, -335), (98, -262), (46, -286)]),
    "gelas": ([(-74, -335), (-96, -258), (-92, -188)], [(74, -335), (98, -262), (46, -286)]),
    "tumbler": ([(-74, -335), (-96, -258), (-92, -188)], [(74, -335), (98, -262), (46, -286)]),
    "bekal": ([(-74, -335), (-86, -258), (-58, -252)], [(74, -335), (86, -258), (58, -252)]),
}


def _cap(p, col, box, edge, arc):
    """Topi rambut: elips `box` dipotong di bawah garis `edge` (kiri->kanan), plus garis tepi."""
    lay = p.layer()
    lay.ell(box, col, None)
    top = min(box[1], box[3]) - 80
    p.paste_masked(lay, edge + [(edge[-1][0] + 60, edge[-1][1]), (edge[-1][0] + 60, top), (edge[0][0] - 60, top),
                                (edge[0][0] - 60, edge[0][1])])
    p.arc(box, arc[0], arc[1], INK, 6)
    p.line(edge, INK, 5)


def _hair_cap(p, kind, col, cx, cy, R):
    """Rambut depan (setelah kepala, sebelum wajah)."""
    if kind == "pendek":
        for i in range(7):
            a = math.radians(200 + i * 23)
            sp = [(cx + (R - 6) * math.cos(a - 0.2), cy - 4 + (R - 6) * math.sin(a - 0.2)),
                  (cx + (R + 36) * math.cos(a), cy - 4 + (R + 36) * math.sin(a)),
                  (cx + (R - 6) * math.cos(a + 0.2), cy - 4 + (R - 6) * math.sin(a + 0.2))]
            p.poly(sp, col, INK, 5)
        edge = [(cx - R - 5, cy - 12), (cx - 80, cy - 56), (cx - 44, cy - 66), (cx - 12, cy - 56), (cx + 22, cy - 76),
                (cx + 56, cy - 60), (cx + 88, cy - 72), (cx + R + 5, cy - 18)]
        _cap(p, col, (cx - R - 6, cy - R - 10, cx + R + 6, cy + R), edge, (184, 356))
    elif kind == "rapi":
        edge = [(cx - R - 5, cy - 8), (cx - 80, cy - 40), (cx - 34, cy - 70), (cx + 30, cy - 82), (cx + 82, cy - 76),
                (cx + R + 5, cy - 40)]
        _cap(p, col, (cx - R - 6, cy - R - 8, cx + R + 6, cy + R), edge, (182, 340))
        p.line([(cx - 18, cy - R + 2), (cx - 44, cy - 72)], shade(col, 0.55), 5)
    elif kind in ("poni", "kuncir"):
        edge = [(cx - R - 6, cy + 22), (cx - R + 10, cy + 22), (cx - R + 18, cy - 60), (cx + R - 18, cy - 60),
                (cx + R - 10, cy + 22), (cx + R + 6, cy + 22)]
        _cap(p, col, (cx - R - 8, cy - R - 8, cx + R + 8, cy + R + 4), edge, (170, 370))
    elif kind == "keriting":
        for i in range(9):
            a = math.radians(188 + i * 20.5)
            p.circ(cx + (R + 2) * math.cos(a), cy + (R + 2) * math.sin(a), 30, col, INK, 5)
        lay = p.layer()
        lay.ell((cx - R - 4, cy - R - 4, cx + R + 4, cy + R), col, None)
        p.paste_masked(lay, [(cx - R - 30, cy - 24), (cx - 40, cy - 58), (cx + 40, cy - 58), (cx + R + 30, cy - 24),
                             (cx + R + 40, cy - R - 60), (cx - R - 40, cy - R - 60)])
        p.line([(cx - R + 6, cy - 34), (cx - 40, cy - 58), (cx + 40, cy - 58), (cx + R - 6, cy - 34)], INK, 5)
    elif kind == "sanggul":
        edge = [(cx - R - 5, cy - 10), (cx - 60, cy - 60), (cx + 60, cy - 60), (cx + R + 5, cy - 10)]
        _cap(p, col, (cx - R - 6, cy - R - 8, cx + R + 6, cy + R), edge, (184, 356))
    elif kind == "botak":
        for sx in (-1, 1):
            p.poly([(cx + sx * 96, cy - 50), (cx + sx * 122, cy - 18), (cx + sx * 120, cy + 26), (cx + sx * 98, cy + 10)],
                   col, INK, 4)
    elif kind == "topi":
        p.chord((cx - R - 4, cy - R - 44, cx + R + 4, cy - 10), 180, 360, col, INK, 5)
        p.rect((cx - R - 6, cy - 82, cx + R + 6, cy - 60), shade(col, 0.8), 10, INK, 5)
        p.poly([(cx - 66, cy - 62), (cx + 66, cy - 62), (cx + 86, cy - 40), (cx - 86, cy - 40)], shade(col, 0.55), INK, 5)
        p.circ(cx, cy - 118, 17, (240, 196, 70), INK, 4)


def _face(p, cx, cy, face, blink, skin):
    ey, my = cy - 12, cy + 44
    closed = blink or face in ("senang", "bangga", "merem")
    # alis
    brow = {"kaget": (-14, 0), "sedih": (10, -14), "cemas": (10, -14), "tegas": (-12, 12), "marah": (-14, 16),
            "santai": (0, 0), "datar": (0, 0), "senyum": (0, 0), "bicara": (0, 0), "senang": (0, 0),
            "bangga": (0, 0), "merem": (0, 0), "bingung": (-8, 10)}.get(face, (0, 0))
    by = ey - 42 + (brow[0] if face == "kaget" else 0)
    for sx in (-1, 1):
        inner, outer = brow[1] if sx < 0 else brow[1], brow[0]
        if face == "bingung":
            inner = 12 if sx < 0 else -10
        p.line([(cx + sx * 58, by + (outer if face != "kaget" else 0)), (cx + sx * 22, by - inner * 0.6)], INK, 7)
    # mata
    if closed and face in ("senang", "bangga"):
        for sx in (-1, 1):
            p.arc((cx + sx * 40 - 18, ey - 8, cx + sx * 40 + 18, ey + 22), 200, 340, INK, 6)
    elif closed:
        for sx in (-1, 1):
            p.line([(cx + sx * 40 - 15, ey + 4), (cx + sx * 40 + 15, ey + 4)], INK, 6)
    elif face == "kaget":
        for sx in (-1, 1):
            p.circ(cx + sx * 42, ey, 23, WHITE, INK, 5)
            p.circ(cx + sx * 42, ey + 2, 9, INK, None)
    elif face == "santai":
        for sx in (-1, 1):
            p.chord((cx + sx * 40 - 13, ey - 14, cx + sx * 40 + 13, ey + 16), 0, 180, INK, None)
            p.line([(cx + sx * 40 - 19, ey - 1), (cx + sx * 40 + 19, ey - 1)], INK, 5)
    else:
        for sx in (-1, 1):
            p.ell((cx + sx * 40 - 9, ey - 14, cx + sx * 40 + 9, ey + 14), INK, None)
            p.circ(cx + sx * 40 + 3, ey - 6, 3.2, WHITE, None)
    # mulut
    if face in ("senyum", "santai_senyum"):
        p.arc((cx - 26, my - 26, cx + 26, my + 8), 20, 160, INK, 6)
    elif face in ("senang", "bangga"):
        p.chord((cx - 30, my - 22, cx + 30, my + 26), 0, 180, (160, 52, 52), INK, 5)
        p.chord((cx - 18, my + 6, cx + 18, my + 26), 180, 360, (232, 120, 120), None)
    elif face == "kaget":
        p.ell((cx - 15, my - 14, cx + 15, my + 20), (140, 44, 44), INK, 5)
    elif face == "bicara":
        p.ell((cx - 17, my - 8, cx + 17, my + 14), (150, 48, 48), INK, 5)
    elif face == "sedih":
        p.arc((cx - 24, my - 2, cx + 24, my + 28), 200, 340, INK, 6)
    elif face == "cemas":
        p.line([(cx - 26, my + 6), (cx - 13, my - 2), (cx, my + 6), (cx + 13, my - 2), (cx + 26, my + 6)], INK, 5)
    elif face == "santai":
        p.arc((cx - 8, my - 26, cx + 34, my + 6), 30, 150, INK, 6)
    elif face in ("tegas", "marah"):
        p.line([(cx - 20, my + 4), (cx + 20, my + 4)], INK, 6)
    elif face == "bingung":
        p.line([(cx - 20, my + 6), (cx + 18, my - 2)], INK, 6)
    else:  # datar, merem
        p.line([(cx - 16, my), (cx + 16, my)], INK, 6)
    if face in ("senang", "bangga", "senyum", "malu"):
        for sx in (-1, 1):
            lay = p.layer()
            lay.ell((cx + sx * 74 - 20, my - 24, cx + sx * 74 + 20, my - 6), (240, 120, 120, 150), None)
            p.im.alpha_composite(lay.im)
    if face == "cemas":
        p.poly([(cx + 98, cy - 92), (cx + 84, cy - 58), (cx + 98, cy - 46), (cx + 112, cy - 58)], (150, 210, 245), INK,
               4)


def _kucing(bulu, face, blink):
    """Kucing duduk menghadap kamera, kanvas & jangkar sama dengan tokoh."""
    p = Pen(CW, CH, M * SS, ox=AX, oy=AY)
    sh = p.layer()
    sh.ell((-110, -18, 110, 16), (0, 0, 0, 70), None)
    sh.im = sh.im.filter(ImageFilter.GaussianBlur(8 * p.k))
    p.im.alpha_composite(sh.im)
    dark = shade(bulu, 0.72)
    p.line([(70, -20), (130, -40), (140, -110), (112, -150)], INK, 26)
    p.line([(70, -20), (130, -40), (140, -110), (112, -150)], bulu, 18)
    p.ell((-92, -200, 92, 0), bulu, INK, 5)
    p.ell((-46, -150, 46, -10), (252, 236, 214), None)
    for sx in (-1, 1):
        p.ell((sx * 44 - 26, -34, sx * 44 + 26, 4), bulu, INK, 4)
    cy = -246
    for sx in (-1, 1):
        p.poly([(sx * 30, cy - 62), (sx * 78, cy - 104), (sx * 82, cy - 34)], bulu, INK, 5)
        p.poly([(sx * 44, cy - 60), (sx * 72, cy - 86), (sx * 74, cy - 46)], (240, 170, 170), None)
    p.ell((-92, cy - 76, 92, cy + 70), bulu, INK, 5)
    for i in (-1, 0, 1):
        p.line([(i * 22, cy - 74), (i * 18, cy - 46)], dark, 7)
    closed = blink or face in ("senang", "merem", "bangga")
    for sx in (-1, 1):
        if closed:
            p.arc((sx * 34 - 16, cy - 12, sx * 34 + 16, cy + 14), 200, 340, INK, 6)
        else:
            p.ell((sx * 34 - 10, cy - 14, sx * 34 + 10, cy + 12), INK, None)
            p.circ(sx * 34 + 3, cy - 6, 3, WHITE, None)
    p.poly([(-9, cy + 22), (9, cy + 22), (0, cy + 32)], (230, 120, 130), INK, 3)
    p.arc((-18, cy + 22, 2, cy + 44), 20, 160, INK, 4)
    p.arc((-2, cy + 22, 18, cy + 44), 20, 160, INK, 4)
    for sx in (-1, 1):
        for dy in (-6, 8):
            p.line([(sx * 40, cy + 28 + dy * 0.3), (sx * 104, cy + 20 + dy)], INK, 3)
    return p.done(M)


@lru_cache(maxsize=None)
def orang(lk, face="datar", pose="turun", blink=False):
    """Tokoh kepala bulat. lk = look(...). Kanvas CW x CH unit, kaki di (AX, AY)."""
    d = dict(lk)
    if d.get("jenis") == "kucing":
        return _kucing(d.get("bulu", (232, 150, 70)), face, blink)
    skin = SKINS[d.get("kulit", 1)]
    rambut = d.get("rambut", "pendek")
    hcol = d.get("warna_rambut", (44, 34, 30))
    baju = d.get("baju", (90, 130, 190))
    jaket = d.get("jaket")
    celana = d.get("celana", (52, 58, 74))
    p = Pen(CW, CH, M * SS, ox=AX, oy=AY)
    cx, cy = 0, HEAD_Y
    # bayangan
    sh = p.layer()
    sh.ell((-120, -22, 120, 18), (0, 0, 0, 70), None)
    sh.im = sh.im.filter(ImageFilter.GaussianBlur(10 * p.k))
    p.im.alpha_composite(sh.im)
    # rambut belakang
    if rambut == "kuncir":
        p.circ(cx + 104, cy - 70, 44, hcol, INK, 5)
    if rambut == "sanggul":
        p.circ(cx, cy - HEAD_R - 26, 48, hcol, INK, 5)
    if rambut == "hijab":
        hj = d.get("hijab", (200, 120, 130))
        p.ell((cx - HEAD_R - 26, cy - HEAD_R - 30, cx + HEAD_R + 26, cy + HEAD_R + 30), hj, INK, 5)
        p.poly([(cx - 132, cy + 10), (cx + 132, cy + 10), (cx + 118, SHO_Y + 36), (cx - 118, SHO_Y + 36)], hj, None)
        p.line([(cx - 132, cy + 10), (cx - 118, SHO_Y + 36)], INK, 5)
        p.line([(cx + 132, cy + 10), (cx + 118, SHO_Y + 36)], INK, 5)
    # kaki
    for sx in (-1, 1):
        p.line([(sx * 32, HIP_Y + 6), (sx * 36, -16)], celana, 16)
        p.ell((sx * 40 - 26, -26, sx * 40 + 22, 0), (40, 36, 40), INK, 4)
    if d.get("rok"):
        p.poly([(-86, HIP_Y - 10), (86, HIP_Y - 10), (104, -70), (-104, -70)], d["rok"], INK, 5)
    # badan
    p.rect((-84, SHO_Y - 8, 84, HIP_Y + 4), baju, 50, INK, 5)
    motif = d.get("motif")
    if motif:  # batik sederhana
        lay = p.layer()
        for yy in range(SHO_Y, HIP_Y + 10, 34):
            for xx in range(-90, 100, 34):
                ox = 17 if ((yy - SHO_Y) // 34) % 2 else 0
                lay.circ(xx + ox, yy, 9, motif, None)
                lay.arc((xx + ox - 15, yy - 15, xx + ox + 15, yy + 15), 200, 340, motif, 3)
        p.paste_masked(lay, [(-80, SHO_Y), (80, SHO_Y), (80, HIP_Y), (-80, HIP_Y)])
        p.rect((-84, SHO_Y - 8, 84, HIP_Y + 4), None, 50, INK, 5)
    if jaket:
        p.rect((-88, SHO_Y - 10, 88, HIP_Y + 6), jaket, 50, INK, 5)
        p.poly([(-30, SHO_Y - 8), (30, SHO_Y - 8), (12, HIP_Y + 4), (-12, HIP_Y + 4)], baju, INK, 4)
        p.poly([(-30, SHO_Y - 8), (-6, SHO_Y + 64), (-40, SHO_Y + 40)], shade(jaket, 0.82), INK, 4)
        p.poly([(30, SHO_Y - 8), (6, SHO_Y + 64), (40, SHO_Y + 40)], shade(jaket, 0.82), INK, 4)
    if rambut == "hijab":
        hj = d.get("hijab", (200, 120, 130))
        p.poly([(-104, SHO_Y - 14), (104, SHO_Y - 14), (70, SHO_Y + 70), (0, SHO_Y + 96), (-70, SHO_Y + 70)], hj, INK, 5)
    if d.get("seragam"):  # satpam: saku + lencana
        for sx in (-1, 1):
            p.rect((sx * 46 - 24, SHO_Y + 40, sx * 46 + 24, SHO_Y + 82), shade(baju, 0.9), 6, INK, 3)
        p.poly([(-56, SHO_Y + 10), (-36, SHO_Y + 2), (-30, SHO_Y + 26), (-50, SHO_Y + 32)], (240, 196, 70), INK, 3)
    # lanyard + kartu nama
    nama = d.get("nama")
    if nama:
        lc = d.get("tali", (200, 50, 50))
        p.line([(-34, SHO_Y - 4), (-6, SHO_Y + 96)], lc, 7)
        p.line([(34, SHO_Y - 4), (6, SHO_Y + 96)], lc, 7)
        p.rect((-40, SHO_Y + 92, 40, SHO_Y + 152), WHITE, 8, INK, 4)
        p.rect((-40, SHO_Y + 92, 40, SHO_Y + 110), lc, 8, INK, 4)
        sz = 17
        while sz > 9 and p.tlen(nama, sz) > 70:
            sz -= 1
        p.text((0, SHO_Y + 130), nama, sz, INK)
    # lengan belakang dulu (tangan kiri), kepala, lalu lengan kanan supaya 'kucek' di depan wajah
    sleeve = jaket or baju
    L, R = POSES.get(pose, POSES["turun"])

    def arm(pts):
        p.line(pts, INK, 19)
        p.line(pts, sleeve, 12)
        hx, hy = pts[-1]
        p.circ(hx, hy, 15, skin, INK, 4)

    front_r = pose in ("kucek", "garuk", "dagu")
    arm(L)
    if not front_r:
        arm(R)
    # leher + kepala
    p.rect((-20, cy + HEAD_R - 30, 20, SHO_Y + 6), shade(skin, 0.9), 8, None)
    if rambut == "hijab":
        p.circ(cx, cy + 6, HEAD_R - 14, skin, INK, 5)
        hj = d.get("hijab", (200, 120, 130))
        lay = p.layer()
        lay.ell((cx - HEAD_R - 26, cy - HEAD_R - 30, cx + HEAD_R + 26, cy + HEAD_R + 30), hj, None)
        curve = [(x, cy - 46 - 26 * math.cos(math.pi * x / 220)) for x in range(-130, 131, 10)]
        p.paste_masked(lay, curve + [(cx + 200, cy - 300), (cx - 200, cy - 300)])
        p.line([(x, y) for x, y in curve if abs(x) <= 86], INK, 5)
        p.arc((cx - HEAD_R - 26, cy - HEAD_R - 30, cx + HEAD_R + 26, cy + HEAD_R + 30), 180, 360, INK, 5)
    else:
        for sx in (-1, 1):
            p.circ(cx + sx * HEAD_R, cy + 10, 20, skin, INK, 5)
        p.circ(cx, cy, HEAD_R, skin, INK, 6)
        _hair_cap(p, rambut, d.get("topi", (44, 56, 90)) if rambut == "topi" else hcol, cx, cy, HEAD_R)
    if rambut == "botak" and d.get("kumis"):
        p.chord((cx - 34, cy + 22, cx + 34, cy + 48), 180, 360, (60, 50, 46), None)
    _face(p, cx, cy + (8 if rambut == "hijab" else 0), face, blink, skin)
    if d.get("kacamata"):
        ey = cy - 12 + (8 if rambut == "hijab" else 0)
        for sx in (-1, 1):
            p.circ(cx + sx * 42, ey, 30, None, d.get("kacamata") if isinstance(d.get("kacamata"), tuple) else INK, 5)
        p.line([(cx - 12, ey - 4), (cx + 12, ey - 4)], INK, 5)
    if front_r:
        arm(R)
    # benda di tangan
    if pose == "hp":
        p.rect((-30, -318, 30, -228), (30, 32, 40), 10, INK, 4)
        p.rect((-24, -310, 24, -238), (120, 220, 210), 6, None)
        arm(L)
        arm(R)
    elif pose in ("kopi", "gelas", "tumbler"):
        if pose == "kopi":
            p.poly([(22, -330), (70, -330), (64, -262), (28, -262)], (250, 248, 242), INK, 4)
            p.rect((18, -344, 74, -326), (110, 70, 44), 5, INK, 4)
            p.rect((26, -312, 66, -288), (176, 120, 72), 3, None)
        elif pose == "gelas":
            p.poly([(24, -328), (68, -328), (62, -262), (30, -262)], (214, 238, 250), INK, 4)
            p.poly([(28, -306), (64, -306), (62, -264), (30, -264)], (170, 214, 240), None)
        else:
            p.rect((26, -362, 66, -258), TEAL_L, 12, INK, 4)
            p.rect((26, -376, 66, -350), (60, 64, 72), 6, INK, 4)
        arm(R)
    elif pose == "bekal":
        p.rect((-74, -300, 74, -232), (120, 190, 120), 10, INK, 4)
        p.rect((-80, -312, 80, -292), (90, 160, 96), 8, INK, 4)
        p.line([(-74, -266), (74, -266)], (90, 160, 96), 4, caps=False)
        arm(L)
        arm(R)
    elif pose == "kertas":
        p.rect((-66, -340, 66, -196), WHITE, 6, INK, 4)
        for i in range(5):
            p.line([(-48, -316 + i * 22), (48 - (30 if i == 4 else 0), -316 + i * 22)], (170, 170, 180), 4)
        arm(L)
        arm(R)
    return p.done(M)


# ====================================================================== LABEL
TIERS = {
    "emas": (GOLD_T, GOLD_B, GOLD_O, (70, 40, 8)),
    "abu": ((228, 228, 232), (176, 176, 186), (70, 70, 80), (60, 60, 70)),
    "merah": ((255, 150, 130), (220, 60, 50), (100, 20, 16), WHITE),
    "teal": ((100, 210, 196), (15, 118, 110), (8, 60, 56), WHITE),
    "hijau": ((150, 230, 150), (46, 160, 80), (20, 70, 30), WHITE),
}


@lru_cache(maxsize=512)
def label(text, tier="emas", size=46):
    """Label melayang: kotak membulat bergradasi (tanpa tali; tali digambar renderer). Sprite M px/unit."""
    t, b, ol, tc = TIERS.get(tier, TIERS["emas"])
    k = M * SS
    tw = F(size * k).getlength(text) / k
    w, h = tw + size * 1.3, size * 1.62
    p = Pen(w + 12, h + 12, k, ox=6, oy=6)
    g = vgrad(int(w * k), int(h * k), t, b)
    m = Image.new("L", g.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, g.width - 1, g.height - 1), int(h * 0.32 * k), fill=255)
    gi = g.convert("RGBA")
    gi.putalpha(m)
    p.im.alpha_composite(gi, (int(6 * k), int(6 * k)))
    p.rect((0, 0, w, h), None, h * 0.32, ol, 4.5)
    lay = p.layer()
    lay.rect((h * 0.25, h * 0.1, w - h * 0.25, h * 0.36), (255, 255, 255, 70), h * 0.12, None)
    p.im.alpha_composite(lay.im)
    p.text((w / 2, h * 0.53), text, size, tc, name="Bold")
    return p.done(M)


def tier_ink(tier):
    return TIERS.get(tier, TIERS["emas"])[2]


# ====================================================================== HP & LAYAR APLIKASI
PHW, PHH = 600, 1200  # unit layar HP


def _screen_base(p, title, sub=None, dark=False, app=True):
    bg = (246, 248, 248) if not dark else (24, 26, 34)
    p.rect((0, 0, PHW, PHH), bg, 70, None)
    # status bar
    p.text((70, 52), "09.41", 26, INK if not dark else WHITE, anchor="lm")
    for i in range(3):
        p.rect((PHW - 120 + i * 18, 60 - i * 7, PHW - 108 + i * 18, 64), INK if not dark else WHITE, 2, None)
    p.rect((PHW - 64, 44, PHW - 30, 64), None, 5, INK if not dark else WHITE, 3)
    p.rect((PHW / 2 - 70, 26, PHW / 2 + 70, 62), (10, 10, 12), 18, None)
    if app:
        p.rect((0, 88, PHW, 196), TEAL, 0, None)
        _cap_icon(p, 70, 142, 30, WHITE)
        p.text((120, 142), title, 34, WHITE, anchor="lm")
        if sub:
            p.text((PHW - 36, 142), sub, 24, (200, 240, 232), anchor="rm", name="Medium")


def _cap_icon(p, x, y, r, col):
    """Ikon toga sederhana (bukan logo pihak lain)."""
    p.poly([(x - r, y - r * 0.15), (x, y - r * 0.6), (x + r, y - r * 0.15), (x, y + r * 0.3)], col, None)
    p.rect((x - r * 0.55, y, x + r * 0.55, y + r * 0.55), col, r * 0.2, None)
    p.line([(x + r * 0.8, y - r * 0.1), (x + r * 0.8, y + r * 0.6)], col, max(2, r * 0.12))


def _check(p, x, y, s, col=TEAL):
    p.circ(x, y, s, col, None)
    p.line([(x - s * 0.45, y + s * 0.02), (x - s * 0.1, y + s * 0.36), (x + s * 0.5, y - s * 0.34)], WHITE, s * 0.24)


def _wrap(p, text, size, maxw, name="Medium"):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        c = (cur + " " + w_).strip()
        if p.tlen(c, size, name) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = c
    if cur:
        lines.append(cur)
    return lines


@lru_cache(maxsize=256)
def layar(kind, data, n):
    """Isi layar HP. kind: chat / judul / kerangka / rujukan / notif. data = tuple; n = berapa item terlihat."""
    k = 2 * SS
    p = Pen(PHW, PHH, k)
    if kind == "chat":
        title, msgs = data
        p.rect((0, 0, PHW, PHH), (236, 229, 221), 70, None)
        _screen_base(p, "", app=False)
        p.rect((0, 88, PHW, 196), (52, 74, 86), 0, None)
        p.circ(80, 142, 32, (120, 160, 180), None)
        p.text((80, 142), "22", 24, WHITE)
        p.text((130, 128), title, 30, WHITE, anchor="lm")
        p.text((130, 162), "38 anggota", 20, (190, 210, 220), anchor="lm", name="Medium")
        y = 232
        for i, (who, msg, col) in enumerate(msgs[:n]):
            lines = _wrap(p, msg, 28, 380)
            hh = 58 + 38 * len(lines)
            me = who == "Kamu"
            x0 = PHW - 40 - 440 if me else 34
            p.rect((x0, y, x0 + 440, y + hh), (214, 246, 200) if me else WHITE, 22, None)
            p.text((x0 + 24, y + 26), who, 22, col, anchor="lm")
            for j, ln in enumerate(lines):
                p.text((x0 + 24, y + 64 + j * 38), ln, 28, INK, anchor="lm", name="Medium")
            y += hh + 18
    elif kind == "notif":
        title, msgs = data[0], data[1]
        tanggal, jam = (data[2], data[3]) if len(data) > 3 else ("Sabtu, 14 Juni", "21.07")
        im = vgrad(int(PHW * k), int(PHH * k), (44, 60, 120), (150, 90, 130)).convert("RGBA")
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), int(70 * k), fill=255)
        im.putalpha(m)
        p.im.alpha_composite(im)
        _screen_base(p, "", dark=True, app=False)
        p.text((PHW / 2, 190), tanggal, 28, WHITE, name="Medium")
        p.text((PHW / 2, 290), jam, 120, WHITE)
        y = 420
        for i, (who, msg, col) in enumerate(msgs[:n]):
            lines = _wrap(p, msg, 25, 470)
            hh = 96 + 34 * len(lines)
            lay = p.layer()
            lay.rect((30, y, PHW - 30, y + hh), (255, 255, 255, 215), 30, None)
            p.im.alpha_composite(lay.im)
            p.rect((54, y + 22, 90, y + 58), (52, 74, 86), 10, None)
            p.text((104, y + 32), title.upper(), 19, (90, 90, 100), anchor="lm", name="Medium")
            p.text((PHW - 54, y + 32), "sekarang", 19, (90, 90, 100), anchor="rm", name="Medium")
            p.text((104, y + 66), who, 25, INK, anchor="lm")
            for j, ln in enumerate(lines):
                p.text((54, y + 106 + j * 34), ln, 25, (40, 40, 48), anchor="lm", name="Medium")
            y += hh + 16
    elif kind == "judul":
        topik, opsi, pilih = data
        _screen_base(p, "Brainstorm judul")
        p.text((40, 250), "Topik kamu", 24, (110, 120, 120), anchor="lm", name="Medium")
        p.rect((34, 276, PHW - 34, 360), WHITE, 18, (200, 210, 210), 3)
        p.text((60, 318), topik, 28, INK, anchor="lm", name="Medium")
        y = 400
        if n > 0:
            p.text((40, y), "Ide judul yang bisa dipilih", 24, (110, 120, 120), anchor="lm", name="Medium")
        y += 30
        for i, o in enumerate(opsi[:n]):
            lines = _wrap(p, o, 27, 420)
            hh = 50 + 38 * len(lines)
            on = pilih is not None and i == pilih and n > len(opsi)
            p.rect((34, y, PHW - 34, y + hh), (226, 245, 241) if on else WHITE, 20, TEAL if on else (210, 216, 216),
                   4 if on else 3)
            for j, ln in enumerate(lines):
                p.text((64, y + 44 + j * 38), ln, 27, INK, anchor="lm", name="Medium")
            if on:
                _check(p, PHW - 70, y + hh / 2, 22)
            y += hh + 18
    elif kind == "kerangka":
        bab = data[0]
        _screen_base(p, "Kerangka skripsi", "Bab 1–5")
        y = 236
        for i, (b, isi) in enumerate(bab):
            done = i < n
            p.rect((34, y, PHW - 34, y + 150), WHITE, 22, TEAL if done else (210, 216, 216), 4 if done else 3)
            p.text((64, y + 42), b, 30, TEAL if done else INK, anchor="lm")
            for j, ln in enumerate(_wrap(p, isi, 23, 400)[:2]):
                p.text((64, y + 86 + j * 32), ln, 23, (100, 108, 110), anchor="lm", name="Medium")
            if done:
                _check(p, PHW - 72, y + 46, 22)
            y += 168
    elif kind == "rujukan":
        items = data[0]
        _screen_base(p, "Rujukan jurnal", "ber-DOI")
        y = 236
        for i, (judul, th) in enumerate(items[:n]):
            p.rect((34, y, PHW - 34, y + 236), WHITE, 22, (210, 216, 216), 3)
            for j, ln in enumerate(_wrap(p, judul, 26, 470, "Bold")[:2]):
                p.text((60, y + 42 + j * 36), ln, 26, INK, anchor="lm")
            p.text((60, y + 122), f"Jurnal nasional terakreditasi • {th}", 21, (110, 118, 120), anchor="lm",
                   name="Medium")
            p.rect((60, y + 156, 150, y + 198), (226, 245, 241), 12, TEAL, 3)
            p.text((105, y + 177), "DOI", 22, TEAL)
            p.rect((166, y + 156, 420, y + 198), (244, 246, 246), 12, (210, 216, 216), 3)
            p.text((182, y + 177), "doi.org/10.xxxx/…", 20, (120, 128, 130), anchor="lm", name="Medium")
            p.text((PHW - 60, y + 177), "Cek", 24, TEAL, anchor="rm")
            y += 254
    elif kind == "dompet":
        saldo, items, tot_label, tot = data
        p.rect((0, 0, PHW, PHH), (244, 245, 248), 70, None)
        _screen_base(p, "", app=False)
        p.rect((0, 88, PHW, 330), (44, 52, 64), 0, None)
        p.rect((40, 116, 96, 160), (240, 190, 80), 10, None)
        p.rect((40, 116, 96, 128), (200, 150, 50), 4, None)
        p.text((112, 138), "Dompet digital", 28, WHITE, anchor="lm")
        p.text((40, 206), "Saldo", 22, (190, 200, 210), anchor="lm", name="Medium")
        p.text((40, 262), saldo, 58, WHITE, anchor="lm")
        p.text((40, 372), "Riwayat bulan ini", 26, INK, anchor="lm")
        y = 404
        for i, it in enumerate(items[:n]):
            lab, sub, amt, col = it if len(it) == 4 else (it[0], None, it[1], it[2])
            p.rect((30, y, PHW - 30, y + 112), WHITE, 20, (222, 226, 232), 3)
            p.circ(84, y + 56, 30, col, None)
            p.text((130, y + (40 if sub else 56)), lab, 24, INK, anchor="lm")
            if sub:
                p.text((130, y + 76), sub, 22, (120, 126, 134), anchor="lm", name="Medium")
            p.text((PHW - 50, y + 56), amt, 27, RED, anchor="rm")
            y += 128
        if n > len(items) and tot_label:
            p.rect((30, y + 10, PHW - 30, y + 140), (255, 232, 228), 22, RED, 4)
            p.text((60, y + 52), tot_label, 25, (150, 40, 30), anchor="lm", name="Medium")
            p.text((60, y + 102), tot, 44, RED, anchor="lm")
    return p.done(2)


def phone(screen):
    """Bingkai HP di sekeliling layar (screen: RGBA 2px/unit)."""
    k = 2
    pad = 22
    w, h = PHW + pad * 2, PHH + pad * 2
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), 90 * k, fill=(28, 30, 38), outline=(70, 74, 86), width=4 * k)
    im.alpha_composite(screen, (pad * k, pad * k))
    return im


# ====================================================================== KARTU CTA & STEMPEL
@lru_cache(maxsize=16)
def kartu_cta(l1, kata, l3, size=50):
    k = 2 * SS
    p0 = Pen(10, 10, k)
    w = max(p0.tlen(l1, size * 0.8) + 120, p0.tlen("Komen " + kata, size * 1.5) + 160, p0.tlen(l3, size * 0.7) + 120)
    h = size * 6.2
    p = Pen(w + 30, h + 30, k, ox=15, oy=15)
    sh = p.layer()
    sh.rect((6, 14, w + 6, h + 14), (0, 0, 0, 90), 44, None)
    sh.im = sh.im.filter(ImageFilter.GaussianBlur(10 * k))
    p.im.alpha_composite(sh.im)
    p.rect((0, 0, w, h), (255, 253, 248), 44, (220, 210, 200), 4)
    p.text((w / 2, size * 1.25), l1, size * 0.8, INK)
    big = size * 1.5
    tw1 = p.tlen("Komen ", big)
    tw2 = p.tlen(kata, big)
    x0 = w / 2 - (tw1 + tw2 + 40) / 2
    p.text((x0, size * 3.05), "Komen", big, INK, anchor="lm")
    p.rect((x0 + tw1, size * 3.05 - big * 0.72, x0 + tw1 + tw2 + 40, size * 3.05 + big * 0.62), RED, 22, (120, 30, 24),
           4)
    p.text((x0 + tw1 + 20 + tw2 / 2, size * 3.0), kata, big, WHITE)
    p.text((w / 2, size * 4.75), l3, size * 0.7, (90, 80, 76), name="Medium")
    return p.done(1)


@lru_cache(maxsize=16)
def stempel(text, col=(200, 40, 40), size=110):
    k = 2 * SS
    p0 = Pen(10, 10, k)
    w = p0.tlen(text, size) + size * 0.9
    h = size * 1.6
    p = Pen(w + 20, h + 20, k, ox=10, oy=10)
    p.rect((0, 0, w, h), None, 22, col, 12)
    p.rect((16, 16, w - 16, h - 16), None, 14, col, 5)
    p.text((w / 2, h * 0.54), text, size, col)
    return p.done(1).rotate(-12, resample=Image.BICUBIC, expand=True)


LAPTOP_ROWS = {
    "kerangka": ("Kerangka skripsi", ["Bab 1  Pendahuluan", "Bab 2  Tinjauan Pustaka", "Bab 3  Metode Penelitian",
                                      "Bab 4  Hasil & Pembahasan"]),
    "rujukan": ("Rujukan jurnal", ["Jurnal Manajemen • 2023 • DOI", "Jurnal Ekonomi Digital • 2022 • DOI",
                                   "Jurnal Komunikasi • 2024 • DOI", "Jurnal Bisnis UMKM • 2023 • DOI"]),
}


@lru_cache(maxsize=32)
def laptop_layar(kind, n):
    """Layar laptop (prop close-up) berisi UI aplikasi; n = jumlah baris yang sudah dicentang."""
    k = 2 * SS
    w, h = 460, 290
    title, rows = LAPTOP_ROWS.get(kind, LAPTOP_ROWS["kerangka"])
    p = Pen(w, h, k)
    p.rect((0, 0, w, h), (246, 248, 248), 14, None)
    p.rect((0, 0, w, 46), TEAL, 14, None)
    p.rect((0, 30, w, 46), TEAL, 0, None)
    _cap_icon(p, 30, 23, 13, WHITE)
    p.text((54, 23), title, 18, WHITE, anchor="lm")
    for i, row in enumerate(rows):
        y = 62 + i * 55
        on = i < n
        p.rect((16, y, w - 16, y + 46), (226, 245, 241) if on else WHITE, 10, TEAL if on else (214, 220, 220), 2)
        p.text((32, y + 23), row, 16, INK if on else (120, 126, 128), anchor="lm", name="Medium")
        if on:
            _check(p, w - 38, y + 23, 12)
    return p.done(2)
