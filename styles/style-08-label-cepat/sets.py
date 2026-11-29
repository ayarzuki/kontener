"""Latar 2.5D (dinding, lantai berperspektif, cahaya) untuk style-08 (salinan style-07). Digambar 3 px/unit, lalu diperkecil.

Setiap set: dict(w, h, horizon, floor) + gambar RGB 2 px/unit dan 1 px/unit (mip) + versi blur.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from art import F, INK, Pen, TEAL, shade, mix, vgrad

K = 3  # px/unit saat menggambar


def _grad(p, box, c0, c1):
    x0, y0, x1, y1 = [int(round(v * p.k)) for v in box]
    p.im.paste(vgrad(max(1, x1 - x0), max(1, y1 - y0), c0, c1), (x0, y0))


def _glow(p, x, y, rx, ry, col, a=120, blur=40):
    """Cahaya lembut; hanya area sekitar elips yang diblur (cepat)."""
    m = blur * 3
    x0, y0 = int(max(0, (x - rx - m) * p.k)), int(max(0, (y - ry - m) * p.k))
    x1, y1 = int(min(p.im.width, (x + rx + m) * p.k)), int(min(p.im.height, (y + ry + m) * p.k))
    if x1 <= x0 or y1 <= y0:
        return
    lay = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(lay).ellipse([(x - rx) * p.k - x0, (y - ry) * p.k - y0, (x + rx) * p.k - x0, (y + ry) * p.k - y0],
                                fill=a)
    lay = lay.filter(ImageFilter.GaussianBlur(blur * p.k))
    region = p.im.crop((x0, y0, x1, y1))
    region.paste(Image.new("RGB", region.size, col), (0, 0), lay)
    p.im.paste(region, (x0, y0))


def _floor(p, w, y0, y1, hz, vx, c0, c1, line, n=14, planks=False):
    _grad(p, (0, y0, w, y1), c0, c1)
    d = p.d
    if planks:
        for i in range(-30, 31):
            xb = vx + i * 120
            xt = vx + (xb - vx) * (y0 - hz) / (y1 - hz)
            d.line([p.P(xt, y0), p.P(xb, y1)], fill=line, width=p.W(3))
    else:
        for i in range(-30, 31):
            xb = vx + i * 150
            xt = vx + (xb - vx) * (y0 - hz) / (y1 - hz)
            d.line([p.P(xt, y0), p.P(xb, y1)], fill=line, width=p.W(3))
        # garis melintang dengan jarak perspektif
        dmin, dmax = (y1 - hz), (y0 - hz)
        for j in range(1, 40):
            yy = hz + dmin / (1 + j * 0.16)
            if yy <= y0:
                break
            d.line([p.P(0, yy), p.P(w, yy)], fill=line, width=p.W(3))


def _window(p, box, sky=((150, 200, 240), (220, 238, 250)), night=False):
    x0, y0, x1, y1 = box
    p.rect((x0 - 14, y0 - 14, x1 + 14, y1 + 14), (250, 248, 240) if not night else (60, 62, 80), 6, INK, 4)
    _grad(p, box, *sky)
    if night:
        p.circ(x1 - 80, y0 + 90, 34, (250, 240, 200), None)
        for i in range(18):
            bx = x0 + 20 + (i * 53) % max(60, int(x1 - x0 - 60))
            bh = 60 + (i * 37) % 160
            p.rect((bx, y1 - bh, bx + 44, y1), (40, 44, 70), 0, None)
            for j in range(3):
                if (i + j) % 2 == 0:
                    p.rect((bx + 10, y1 - bh + 18 + j * 34, bx + 22, y1 - bh + 30 + j * 34), (250, 210, 120), 0, None)
    else:
        for cx_, cy_, r in ((x0 + 90, y1 - 60, 90), (x0 + 210, y1 - 30, 110), (x1 - 100, y1 - 70, 100)):
            p.circ(cx_, cy_, r, (120, 170, 100), None)
            p.circ(cx_ - r * 0.3, cy_ - r * 0.3, r * 0.6, (140, 190, 115), None)
        p.ell((x0 + 60, y0 + 50, x0 + 200, y0 + 100), (255, 255, 255), None)
        p.ell((x0 + 120, y0 + 30, x0 + 230, y0 + 90), (255, 255, 255), None)
    mx = (x0 + x1) / 2
    p.rect((mx - 7, y0, mx + 7, y1), (250, 248, 240) if not night else (60, 62, 80), 0, INK, 3)


def _door(p, x, y_floor, label, col=(150, 100, 62)):
    w, h = 230, 520
    p.rect((x - w / 2 - 16, y_floor - h - 16, x + w / 2 + 16, y_floor), (230, 220, 200), 6, INK, 4)
    p.rect((x - w / 2, y_floor - h, x + w / 2, y_floor), col, 4, INK, 4)
    p.rect((x - w / 2 + 34, y_floor - h + 50, x + w / 2 - 34, y_floor - h + 200), (190, 220, 235), 4, INK, 4)
    p.circ(x + w / 2 - 30, y_floor - h / 2, 11, (230, 190, 80), INK, 3)
    p.rect((x - 70, y_floor - h - 90, x + 70, y_floor - h - 40), (40, 70, 80), 8, INK, 3)
    p.text((x, y_floor - h - 65), label, 26, (240, 240, 230))


def _board(p, box):
    x0, y0, x1, y1 = box
    p.rect((x0 - 16, y0 - 16, x1 + 16, y1 + 16), (150, 100, 62), 8, INK, 4)
    p.rect(box, (200, 160, 110), 4, INK, 3)
    p.text(((x0 + x1) / 2, y0 + 40), "PENGUMUMAN", 34, INK)
    cols = [(255, 250, 230), (255, 236, 150), (210, 236, 255), (255, 214, 214), (230, 255, 220)]
    for i in range(6):
        px = x0 + 30 + (i % 3) * ((x1 - x0 - 60) / 3)
        py = y0 + 80 + (i // 3) * 150
        p.rect((px, py, px + 150, py + 130), cols[i % len(cols)], 3, (120, 100, 80), 2)
        for j in range(4):
            p.line([(px + 16, py + 30 + j * 24), (px + 130 - (40 if j == 3 else 0), py + 30 + j * 24)], (150, 140, 130),
                   4, caps=False)
        p.circ(px + 75, py + 6, 7, (220, 60, 50), None)
    p.rect((x0 + 40, y0 + 60, x0 + 300, y0 + 70), (0, 0, 0), 0, None)
    p.rect((x0 + 40, y0 + 60, x0 + 300, y0 + 70), (200, 160, 110), 0, None)


def _plant(p, x, yb, s=1.0):
    p.rect((x - 46 * s, yb - 90 * s, x + 46 * s, yb), (200, 110, 70), 10, INK, 4)
    for a, l in ((-60, 170), (-25, 210), (5, 230), (35, 200), (70, 160)):
        r = math.radians(a - 90)
        ex, ey = x + math.cos(r) * l * s, yb - 90 * s + math.sin(r) * l * s
        p.poly([(x, yb - 90 * s), (ex - 26 * s, ey + 30 * s), (ex, ey), (ex + 26 * s, ey + 30 * s)], (70, 150, 90), INK,
               3)


def _books(p, x0, y0, x1, h, seed):
    rng = np.random.default_rng(seed)
    cols = [(196, 80, 70), (70, 110, 170), (230, 180, 70), (90, 150, 110), (150, 100, 160), (230, 230, 220),
            (60, 70, 90), (200, 130, 80)]
    x = x0
    while x < x1 - 20:
        bw = rng.uniform(18, 34)
        bh = h * rng.uniform(0.72, 0.98)
        c = cols[int(rng.integers(len(cols)))]
        p.rect((x, y0 + h - bh, x + bw, y0 + h), c, 3, INK, 2.5)
        p.line([(x + 5, y0 + h - bh + 16), (x + bw - 5, y0 + h - bh + 16)], shade(c, 0.7), 3, caps=False)
        x += bw + 2


def _shelf(p, x0, y0, x1, y1, seed=1):
    p.rect((x0 - 12, y0 - 12, x1 + 12, y1), (130, 86, 52), 6, INK, 4)
    p.rect((x0, y0, x1, y1), (90, 58, 36), 0, None)
    rows = int((y1 - y0) // 160)
    hh = (y1 - y0) / rows
    for r in range(rows):
        yy = y0 + r * hh
        _books(p, x0 + 8, yy + 10, x1 - 8, hh - 26, seed * 31 + r)
        p.rect((x0 - 6, yy + hh - 16, x1 + 6, yy + hh), (150, 100, 62), 2, INK, 3)


# ---------------------------------------------------------------------------------------------- set
def set_lorong():
    w, h, wall_b = 1700, 1920, 1150
    p = Pen(w, h, K, mode="RGB", bg=(0, 0, 0))
    _grad(p, (0, 0, w, 250), (196, 186, 172), (226, 216, 200))
    _grad(p, (0, 250, w, wall_b), (246, 236, 216), (236, 220, 194))
    p.rect((0, 236, w, 262), (210, 196, 176), 0, INK, 3)
    for lx in (250, 850, 1450):
        p.rect((lx - 90, 216, lx + 90, 236), (255, 252, 236), 6, INK, 3)
    _grad(p, (0, 930, w, wall_b), (178, 148, 114), (160, 128, 96))
    p.line([(0, 930), (w, 930)], INK, 4, caps=False)
    _window(p, (90, 360, 430, 780))
    _door(p, 640, wall_b, "R. 3.04")
    _board(p, (830, 430, 1240, 790))
    _door(p, 1450, wall_b, "R. 3.05", (120, 86, 60))
    _floor(p, w, wall_b, h, 760, w / 2, (222, 214, 200), (200, 190, 174), (186, 176, 160))
    p.line([(0, wall_b), (w, wall_b)], INK, 5, caps=False)
    _plant(p, 1640, wall_b + 20, 0.8)
    for lx in (250, 850, 1450):
        _glow(p, lx, 300, 260, 120, (255, 246, 210), 90, 50)
        _glow(p, lx, wall_b + 260, 300, 80, (255, 250, 230), 70, 40)
    return p, dict(w=w, h=h, horizon=760, floor=wall_b)


def set_ruang_dosen():
    w, h, wall_b = 1300, 1920, 1180
    p = Pen(w, h, K, mode="RGB", bg=(0, 0, 0))
    _grad(p, (0, 0, w, wall_b), (214, 222, 214), (196, 204, 192))
    _grad(p, (0, 0, w, 200), (180, 186, 178), (205, 212, 204))
    _shelf(p, 60, 300, 520, 1100, seed=3)
    _window(p, (760, 330, 1180, 800))
    for i in range(10):  # tirai
        y = 340 + i * 44
        p.rect((760, y, 1180, y + 14), (240, 236, 226), 2, (180, 176, 166), 2)
    p.rect((610, 380, 700, 470), (250, 250, 250), 45, INK, 4)  # jam
    p.line([(655, 425), (655, 395)], INK, 5)
    p.line([(655, 425), (680, 432)], INK, 5)
    p.rect((570, 560, 720, 690), (240, 230, 200), 4, (150, 110, 60), 6)  # sertifikat
    p.text((645, 600), "SERTIFIKAT", 16, (120, 90, 50))
    for j in range(3):
        p.line([(595, 630 + j * 16), (695, 630 + j * 16)], (180, 160, 130), 3, caps=False)
    _floor(p, w, wall_b, h, 760, w / 2, (176, 128, 88), (150, 104, 68), (128, 88, 56), planks=True)
    p.line([(0, wall_b), (w, wall_b)], INK, 5, caps=False)
    _plant(p, 1250, wall_b + 10, 0.8)
    _glow(p, 970, 560, 340, 300, (255, 246, 220), 70, 60)
    return p, dict(w=w, h=h, horizon=760, floor=wall_b)


def set_perpus():
    w, h, wall_b = 1500, 1920, 1160
    p = Pen(w, h, K, mode="RGB", bg=(0, 0, 0))
    _grad(p, (0, 0, w, wall_b), (120, 86, 60), (96, 66, 44))
    for i, x0 in enumerate((40, 520, 1000)):
        _shelf(p, x0, 260, x0 + 440, 1130, seed=10 + i)
    for lx in (280, 760, 1240):
        p.line([(lx, 0), (lx, 150)], INK, 4, caps=False)
        p.poly([(lx - 70, 210), (lx + 70, 210), (lx + 40, 150), (lx - 40, 150)], (60, 90, 80), INK, 4)
    p.rect((560, 170, 940, 236), (250, 244, 226), 8, INK, 4)
    p.text((750, 203), "HARAP TENANG", 32, (90, 60, 40))
    _floor(p, w, wall_b, h, 760, w / 2, (150, 70, 60), (120, 54, 46), (110, 48, 40), planks=True)
    p.line([(0, wall_b), (w, wall_b)], INK, 5, caps=False)
    for lx in (280, 760, 1240):
        _glow(p, lx, 330, 220, 200, (255, 220, 150), 110, 50)
        _glow(p, lx, wall_b + 300, 300, 100, (255, 210, 140), 60, 40)
    return p, dict(w=w, h=h, horizon=760, floor=wall_b)


def set_kos():
    w, h, wall_b = 1300, 1920, 1170
    p = Pen(w, h, K, mode="RGB", bg=(0, 0, 0))
    _grad(p, (0, 0, w, wall_b), (66, 72, 104), (52, 56, 84))
    _window(p, (120, 320, 560, 820), sky=((20, 26, 60), (60, 60, 110)), night=True)
    p.rect((700, 360, 980, 700), (230, 210, 170), 4, INK, 4)  # poster
    p.text((840, 420), "TARGET", 34, (150, 60, 50))
    p.text((840, 480), "LULUS", 44, (60, 60, 70))
    p.text((840, 540), "TAHUN INI", 30, (60, 60, 70))
    p.rect((760, 590, 920, 660), (246, 200, 80), 6, INK, 3)
    p.text((840, 625), "SEMANGAT", 22, INK)
    pts = [(40 + i * 61, 250 + 26 * math.sin(i * 0.9)) for i in range(21)]
    p.line(pts, (40, 40, 40), 3, caps=False)
    for i, (x, y) in enumerate(pts[1::2]):
        p.circ(x, y + 14, 9, [(255, 210, 120), (255, 160, 120), (200, 240, 160)][i % 3], None)
    _floor(p, w, wall_b, h, 760, w / 2, (120, 96, 84), (96, 76, 66), (86, 66, 58), planks=True)
    p.line([(0, wall_b), (w, wall_b)], INK, 5, caps=False)
    p.rect((1010, 900, 1300, 1240), (140, 160, 200), 20, INK, 4)  # kasur
    p.rect((1030, 860, 1220, 940), (240, 240, 250), 30, INK, 4)
    for x, y in pts[1::2]:
        _glow(p, x, y + 14, 40, 40, (255, 210, 140), 70, 18)
    _glow(p, 650, 1000, 420, 360, (255, 190, 120), 60, 80)
    return p, dict(w=w, h=h, horizon=760, floor=wall_b)


def set_meja():
    w, h = 1300, 1920
    p = Pen(w, h, K, mode="RGB", bg=(0, 0, 0))
    _grad(p, (0, 0, w, h), (170, 118, 76), (140, 94, 58))
    rng = np.random.default_rng(4)
    for i in range(90):  # serat kayu
        y = rng.uniform(0, h)
        p.line([(0, y), (w, y + rng.uniform(-30, 30))], (150, 102, 64), rng.uniform(2, 5), caps=False)
    p.rect((60, 120, 520, 700), (250, 250, 246), 4, (180, 170, 160), 3)  # kertas
    for j in range(14):
        p.line([(100, 180 + j * 36), (480 - (90 if j % 4 == 3 else 0), 180 + j * 36)], (190, 190, 200), 5, caps=False)
    p.text((290, 160), "REVISI", 30, (200, 50, 50))
    p.circ(1100, 300, 120, (240, 240, 236), INK, 5)  # gelas kopi
    p.circ(1100, 300, 92, (110, 70, 40), None)
    p.rect((860, 1500, 1240, 1840), (255, 236, 140), 4, (200, 170, 60), 3)
    p.text((1050, 1580), "BAB 2", 40, (120, 90, 30))
    p.line([(150, 1700), (520, 1560)], (40, 90, 170), 14)
    _glow(p, 650, 900, 600, 700, (255, 240, 210), 60, 120)
    return p, dict(w=w, h=h, horizon=760, floor=h)


def set_kafe():
    w, h, wall_b = 1500, 1920, 1150
    p = Pen(w, h, K, mode="RGB", bg=(0, 0, 0))
    _grad(p, (0, 0, w, wall_b), (236, 220, 196), (222, 202, 174))
    _grad(p, (0, 0, w, 220), (120, 84, 60), (150, 108, 78))
    # dinding bata di kiri
    p.rect((0, 260, 640, wall_b), (178, 96, 70), 0, None)
    for r in range(int((wall_b - 260) // 44)):
        y = 260 + r * 44
        off = 0 if r % 2 else 60
        for c in range(-1, 6):
            x = c * 120 + off
            if x + 4 >= 636:
                continue
            p.rect((max(0, x + 4), y + 4, min(x + 116, 636), y + 40), (196, 112, 82) if (r + c) % 3 else (184, 102, 74),
                   4, None)
    _window(p, (90, 360, 520, 840))
    p.rect((80, 840, 530, 870), (120, 84, 60), 4, INK, 3)
    # papan menu
    p.rect((860, 300, 1420, 640), (40, 44, 40), 12, (120, 84, 60), 10)
    p.text((1140, 350), "MENU", 40, (250, 240, 210))
    rows = [("Kopi susu aren", "55K"), ("Americano", "35K"), ("Teh manis", "15K"), ("Air putih", "GRATIS")]
    for i, (a_, b_) in enumerate(rows):
        y = 420 + i * 54
        p.text((900, y), a_, 28, (240, 236, 220), anchor="lm", name="Medium")
        p.text((1380, y), b_, 28, (250, 210, 110), anchor="rm")
    # meja bar
    p.rect((800, 880, w + 10, 920), (120, 80, 52), 6, INK, 4)
    p.rect((820, 918, w + 10, wall_b), (90, 120, 116), 0, INK, 4)
    for x in range(860, w, 90):
        p.line([(x, 930), (x, wall_b - 12)], (78, 106, 102), 6, caps=False)
    p.rect((960, 740, 1160, 880), (200, 206, 214), 14, INK, 4)  # mesin kopi
    p.rect((990, 770, 1130, 820), (60, 64, 72), 6, INK, 3)
    for x in (1010, 1090):
        p.rect((x, 820, x + 24, 856), (90, 94, 100), 4, INK, 3)
    p.rect((1240, 800, 1360, 880), (60, 64, 72), 8, INK, 4)  # kasir
    for i, x in enumerate((860, 900, 1200)):
        p.poly([(x, 880), (x + 30, 880), (x + 26, 840), (x + 4, 840)], (250, 248, 242), INK, 3)
    _floor(p, w, wall_b, h, 760, w / 2, (196, 150, 110), (176, 128, 90), (160, 116, 80))
    p.line([(0, wall_b), (w, wall_b)], INK, 5, caps=False)
    for lx in (300, 1000, 1300):
        p.line([(lx, 0), (lx, 170)], INK, 4, caps=False)
        p.poly([(lx - 50, 230), (lx + 50, 230), (lx + 30, 170), (lx - 30, 170)], (40, 40, 44), INK, 4)
        _glow(p, lx, 280, 200, 160, (255, 220, 160), 110, 46)
    _glow(p, 750, wall_b + 300, 520, 140, (255, 220, 170), 60, 50)
    return p, dict(w=w, h=h, horizon=760, floor=wall_b)


def meja_kafe():
    p = _prop_pen(360, 360)
    p.ell((-150, -300, 150, -262), (150, 104, 68), INK, 5)
    p.rect((-150, -290, 150, -268), (150, 104, 68), 0, None)
    p.arc((-150, -300, 150, -262), 0, 180, INK, 5)
    p.rect((-14, -270, 14, -30), (60, 60, 64), 4, INK, 4)
    p.ell((-80, -40, 80, -10), (60, 60, 64), INK, 4)
    p.poly([(-70, -322), (-40, -322), (-44, -290), (-66, -290)], (250, 248, 242), INK, 3)
    p.rect((40, -300, 110, -290), (40, 44, 52), 3, INK, 2)
    return p.done(2)


SETS = dict(lorong=set_lorong, ruang_dosen=set_ruang_dosen, perpus=set_perpus, kos=set_kos, meja=set_meja,
            kafe=set_kafe)


def build(name):
    """Kembalikan dict meta + 'm2' (2 px/unit), 'm1' (1 px/unit), 'blur' (1 px/unit diburamkan)."""
    p, meta = SETS[name]()
    im = p.im
    m2 = im.resize((meta["w"] * 2, meta["h"] * 2), Image.LANCZOS)
    m1 = im.resize((meta["w"], meta["h"]), Image.LANCZOS)
    meta.update(m2=m2, m1=m1, blur=m1.filter(ImageFilter.GaussianBlur(14)))
    return meta


# ---------------------------------------------------------------------------------------------- prop
def _prop_pen(w, h):
    return Pen(w, h, 2 * 2, ox=w / 2, oy=h - 10)


def meja_dosen(nama="Bu Ratna"):
    p = _prop_pen(760, 480)
    p.rect((-370, -330, 370, -290), (150, 100, 62), 8, INK, 5)
    p.rect((-350, -292, 350, -10), (126, 82, 50), 6, INK, 5)
    p.rect((-320, -260, 320, -40), (140, 92, 58), 4, INK, 3)
    y = -330
    for x, ww, hh, c in ((-310, 130, 46, (200, 80, 70)), (-300, 116, 36, (70, 110, 170)), (-296, 104, 32, (230, 180, 70))):
        p.rect((x, y - hh, x + ww, y), c, 4, INK, 3)
        y -= hh
    p.rect((150, -360, 320, -330), (250, 250, 246), 3, INK, 3)
    p.rect((-90, -380, 90, -332), (40, 40, 44), 6, INK, 3)
    p.text((0, -356), nama, 20, (240, 220, 160))
    return p.done(2)


def meja_panjang():
    p = _prop_pen(1000, 360)
    p.rect((-480, -300, 480, -258), (170, 116, 70), 8, INK, 5)
    for sx in (-1, 1):
        p.rect((sx * 440 - 22, -260, sx * 440 + 22, -10), (130, 86, 52), 4, INK, 4)
    p.rect((-200, -330, -60, -300), (70, 110, 170), 3, INK, 3)
    p.rect((120, -322, 300, -300), (250, 250, 246), 3, INK, 3)
    return p.done(2)


def meja_kos():
    p = _prop_pen(820, 640)
    p.rect((-400, -330, 400, -290), (190, 150, 110), 8, INK, 5)
    for sx in (-1, 1):
        p.rect((sx * 360 - 22, -292, sx * 360 + 22, -10), (150, 112, 80), 4, INK, 4)
    # laptop dari belakang
    p.poly([(-170, -330), (170, -330), (156, -462), (-156, -462)], (190, 196, 206), INK, 5)
    p.circ(0, -396, 16, (230, 236, 240), INK, 3)
    # lampu meja
    p.line([(300, -330), (270, -470), (330, -540)], (60, 60, 64), 8)
    p.poly([(300, -560), (370, -520), (340, -480), (280, -520)], (240, 200, 90), INK, 4)
    p.rect((240, -338, 360, -326), (60, 60, 64), 4, INK, 3)
    p.circ(-300, -350, 26, (240, 240, 236), INK, 4)
    return p.done(2)
