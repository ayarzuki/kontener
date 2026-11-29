"""Cerita style-09: Anatomi Skripsi — Membangun Menara Bab 1-5 dari Nol.

Mengikuti persis mesin viral 'Anatomi Benda' (Rumah Apung & Tambak Udang):
  - Simulasi 2nd-person ("Kalau kamu tumpuk 100 halaman...")
  - 4 siklus eskalasi TAPI (masalah visual 3D) -> JADI KAMU (solusi rekayasa 3D)
  - Variasi sudut kamera 3D: isometrik, cutaway bawah tanah, cutaway interior, cutaway samping, storm test, orbit emas
  - Produk (Dosenku) muncul alami sebagai alat bimbingan (bukan joki) di bagian akhir + CTA pancing komentar.
"""
import math

import numpy as np

import diorama3d as d3

# Palet pastel cerah ala diorama miniatur Anatomi Benda + aksen brand Dosenku (teal #0f766e)
GRASS = (186, 220, 146)
ROAD = (146, 156, 168)
FLOOR_COLS = [
    (252, 244, 228),  # Bab 1 — krem hangat
    (244, 248, 252),  # Bab 2 — putih salju
    (234, 248, 246),  # Bab 3 — mint lembut
    (250, 244, 234),  # Bab 4 — krem hangat
    (254, 248, 232),  # Bab 5 — gading cerah
]
ROOF_TERRACOTTA = (242, 134, 82)
ROOF_GABLE = (224, 114, 66)
TEAL = (18, 146, 136)
TEAL_BRIGHT = (46, 204, 190)
TEAL_DARK = (14, 102, 96)
CORAL = (242, 98, 86)
GOLD = (250, 204, 62)

SKY_DAY = ((178, 222, 248), (222, 244, 246), (208, 234, 190))
SKY_PROBLEM = ((192, 206, 222), (226, 230, 234), (204, 218, 198))
SKY_STORM = ((96, 112, 138), (138, 154, 174), (160, 174, 166))
SKY_GOLD = ((156, 206, 244), (246, 228, 198), (222, 236, 192))


def MOOD(L, E):
    return [
        (0.0, "cerah"),
        (L(2, 0.0), "masalah"),
        (L(4, 0.0), "solusi"),
        (L(6, 0.0), "masalah"),
        (L(8, 0.0), "solusi"),
        (L(10, 0.0), "masalah"),
        (L(12, 0.0), "solusi"),
        (L(14, 0.0), "ujian"),
        (L(16, 0.0), "solusi"),
        (L(17, 0.5), "menang"),
    ]


# ---------------------------------------------------------------- pembantu bangunan 3D
def draw_landscape(sc, cutaway=False):
    if cutaway:
        sc.soil_cutaway(0.0, 0.0, 12.2, 6.4, top_y=0.0, depth=3.4, grass=GRASS)
        sc.tree((-4.4, 0.0, -2.0), 0.95)
        sc.tree((4.5, 0.0, -1.8), 1.05, leaf_col=(104, 176, 92))
        sc.rock((-3.3, 0.0, 1.4), 0.72)
        sc.rock((3.9, 0.0, 1.2), 0.65)
    else:
        # Lahan hijau luas di layer belakang (-1.2) supaya pohon & tokoh selalu rapi di atasnya
        sc.box((0, -0.30, 0), (22.0, 0.6, 18.0), GRASS, layer=-1.2)
        sc.box((0, 0.01, 5.2), (22.0, 0.04, 2.3), ROAD, layer=-0.95)
        for rx in (-6, -3, 0, 3, 6):
            sc.box((rx, 0.035, 5.2), (1.3, 0.02, 0.14), (244, 248, 250), unlit=True, layer=-0.85)
        sc.tree((-4.6, 0.0, -2.6), 1.05)
        sc.tree((-3.2, 0.0, -4.4), 0.85, leaf_col=(128, 192, 100))
        sc.tree((4.8, 0.0, -2.2), 1.15, leaf_col=(100, 170, 90))
        sc.tree((3.9, 0.0, 2.4), 0.78)
        sc.rock((-3.5, 0.0, 1.8), 0.8)
        sc.rock((3.2, 0.0, -1.4), 0.65)
        sc.rock((-5.2, 0.0, 0.6), 0.7)


def _rot_pt(local, rot):
    v = np.asarray(local, dtype=np.float32)
    return v @ d3.rot_xyz(*rot).T if any(rot) else v


def draw_floor(sc, idx, y_base, w=2.75, h=0.88, d=2.3, x=0.0, z=0.0, rot=(0, 0, 0),
               hollow=False, pillars=0.0, blogs=False, blog_break=0.0, label=True, accent_win=None):
    """Gambar 1 lantai Bab (idx = 0..4)."""
    col = FLOOR_COLS[idx % len(FLOOR_COLS)]
    cy = y_base + h * 0.5
    if hollow:
        sc.hollow_box((x, cy, z), (w, h, d), 0.14, col, (214, 224, 232), rot=rot)
        if blogs:
            for bx, ang in ((-0.75, -14), (0.0, 8), (0.72, -18)):
                fall = blog_break * 0.42
                tilt = ang + blog_break * 42
                sc.box((x + bx, cy - 0.04 - fall, z + 0.18), (0.44, 0.50, 0.08),
                       (246, 152, 92), rot=(blog_break * 22, 0, tilt), layer=0.08)
        if pillars > 0.01:
            for px in (-0.92, -0.31, 0.31, 0.92):
                ph = (h - 0.24) * min(1.0, pillars)
                py_top = y_base + h - 0.12
                sc.cylinder((x + px, py_top - ph, z + 0.35), 0.09, ph, TEAL_BRIGHT, segs=10, layer=0.12)
                sc.cylinder((x + px, py_top - ph, z + 0.35), 0.13, 0.075, GOLD, segs=10, layer=0.14)
    else:
        sc.box((x, cy, z), (w, h, d), col, rot=rot, edge=(198, 202, 206))
        win_col = accent_win or (156, 208, 230)
        # Jendela rata depan dengan layer=+0.22 agar tidak pernah z-fighting dari sudut miring
        for wx in (-0.82, 0.82):
            p = _rot_pt((wx, 0.0, d * 0.5 + 0.03), rot)
            wp = (x + p[0], cy + p[1], z + p[2])
            sc.box(wp, (0.56, 0.40, 0.04), win_col, rot=rot, edge=(255, 255, 255), layer=0.22)
        if label:
            p = _rot_pt((0.0, 0.0, d * 0.5 + 0.12), rot)
            sc.add_decal((x + p[0], cy + p[1], z + p[2]),
                         f"BAB {idx + 1}", color=(28, 42, 52), bg=(255, 255, 255), size=25)


def draw_tower(sc, n_floors=5, y0=0.0, tilt_z=0.0, hollow_set=(), pillars=0.0,
               blogs=False, blog_break=0.0, core_progress=0.0, roof=True,
               foundation="none", found_drop=1.0, offset_x=0.0, floor_drops=None,
               shift_top=0.0, broken_line=False, scan_y=None, shield=0.0, t=0.0):
    """Gambar seluruh Menara Skripsi 5 lantai dengan kondisi struktural tertentu."""
    if foundation == "weak":
        sc.box((offset_x, y0 - 0.18, 0), (0.85, 0.36, 0.85), (186, 170, 152), rot=(0, 0, tilt_z * 0.6))
    elif foundation == "strong":
        fy = d3.lerp(1.4, y0 - 0.45, d3.ease_out(found_drop))
        sc.box((offset_x, fy, 0), (3.9, 0.90, 3.0), TEAL, edge=TEAL_DARK, layer=0.02)
        sc.box((offset_x, fy + 0.48, 0), (4.1, 0.15, 3.2), TEAL_BRIGHT, layer=0.04)
        sc.add_decal((offset_x, fy, 1.56), "JUDUL SPESIFIK", color=(255, 255, 255), bg=TEAL_DARK, size=24)

    sc.disc_shadow((offset_x, max(0.015, y0 + 0.015), 0), 2.15, 1.85, alpha=0.24, layer=-0.65)

    h = 0.88
    for i in range(n_floors):
        drop = floor_drops[i] if floor_drops and i < len(floor_drops) else 1.0
        if drop <= 0.001:
            continue
        extra_y = (1.0 - d3.ease_out(drop)) * 2.2
        fy = y0 + i * h + extra_y
        sx = offset_x + (shift_top if i >= 3 else 0.0)
        if abs(tilt_z) > 0.1:
            rad = math.radians(tilt_z)
            dx_t = -(fy - y0) * math.sin(rad)
            dy_t = (fy - y0) * (math.cos(rad) - 1.0)
            sx += dx_t
            fy += dy_t
        draw_floor(
            sc, i, fy, x=sx, rot=(0, 0, tilt_z),
            hollow=(i in hollow_set),
            pillars=pillars if i in hollow_set else 0.0,
            blogs=blogs and (i in hollow_set),
            blog_break=blog_break,
            label=(i not in hollow_set),
            accent_win=(102, 224, 210) if shield > 0.2 else None,
        )

    if roof and n_floors >= 5:
        top_y = y0 + n_floors * h + 0.52
        sx = offset_x + shift_top
        if abs(tilt_z) > 0.1:
            rad = math.radians(tilt_z)
            sx -= (top_y - y0) * math.sin(rad)
            top_y = y0 + (top_y - y0) * math.cos(rad)
        sc.prism_roof((sx, top_y, 0), (3.25, 1.05, 2.75), ROOF_TERRACOTTA,
                      gable_color=ROOF_GABLE, rot=(0, 0, tilt_z), layer=0.08)

    if broken_line:
        pts = [
            (offset_x - 0.45, y0 + 0.45, 1.38),
            (offset_x - 0.35, y0 + 1.5, 1.38),
            (offset_x + 0.75, y0 + 2.35, 1.38),
            (offset_x + shift_top - 0.55, y0 + 3.15, 1.38),
            (offset_x + shift_top + 0.65, y0 + 4.05, 1.38),
        ]
        for a, b in zip(pts[:-1], pts[1:]):
            sc.beam(a, b, 0.075, CORAL, unlit=True, layer=0.28)

    if core_progress > 0.01:
        ch = (n_floors * h + 0.15) * min(1.0, core_progress)
        # Poros inti teal vertikal di tengah depan + simpul emas di tiap lantai
        sc.cylinder((offset_x, y0 + 0.05, 1.24), 0.14, ch, TEAL_BRIGHT, segs=10, unlit=True, layer=0.25)
        for i in range(n_floors):
            ly = y0 + i * h + 0.44
            if ly - y0 <= ch:
                sc.sphere_lowpoly((offset_x, ly, 1.30), 0.17, GOLD, rings=3, segs=8, unlit=True, layer=0.27)

    if scan_y is not None:
        sc.ring_wave((offset_x, scan_y, 0), 1.9, 2.35, TEAL_BRIGHT, alpha=0.82, layer=0.35)
        sc.ring_wave((offset_x, scan_y + 0.08, 0), 1.5, 1.9, (255, 255, 255), alpha=0.55, layer=0.36)

    if shield > 0.01:
        pulse = 0.08 * math.sin(t * 10.0)
        sc.ring_wave((offset_x, y0 + 2.2, 0), 2.3 + pulse, 2.55 + pulse, TEAL_BRIGHT, alpha=0.52 * shield, layer=0.32)
        sc.ring_wave((offset_x, y0 + 0.4, 0), 2.35 - pulse, 2.6 - pulse, GOLD, alpha=0.45 * shield, layer=0.32)


# ---------------------------------------------------------------- build story
def build(ctx):
    L, E = ctx["L"], ctx["E"]

    def make_shot(name, t0, angle, cam, draw_fn, sky=SKY_DAY, callouts=None, stamps=None,
                  proof_cards=None, meters=None, cta_cards=None, comment_pills=None,
                  shake=None, sfx=None):
        return dict(
            name=name, t0=t0, angle=angle, cam=cam, draw=draw_fn, sky=sky,
            callouts=callouts or [], stamps=stamps or [], proof_cards=proof_cards or [],
            meters=meters or [], cta_cards=cta_cards or [], comment_pills=comment_pills or [],
            shake=shake or [], sfx=sfx or [],
        )

    shots = []

    # ── SHOT 1 (Hook 0..E(0)): Isometrik cerah — balok Bab 1-5 langsung menumpuk sejak frame 0!
    a0, a1 = L(0, 0.0), L(1, 0.0)

    def s01(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=False)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        # Bab 1 & 2 sudah langsung terlihat di frame 0 agar frame pertama langsung jelas!
        drops = [1.0, min(1.0, 0.55 + u * 2.5)] + [min(1.0, max(0.0, (u * 4.5 - i * 0.72) / 0.75)) for i in range(3)]
        draw_tower(sc, n_floors=5, y0=0.0, floor_drops=drops, roof=(u > 0.78), foundation="weak")
        sc.person((-2.6, 0.0, 2.1), facing=38, arm_r=55 + 25 * math.sin(t * 7), scale=1.18)

    shots.append(make_shot(
        "hook-tumpuk", a0, "iso",
        [(a0, (-4.4, 5.1, 11.8), (0.0, 2.1, 0.0), 36),
         (a1, (-3.0, 4.4, 10.6), (0.0, 2.4, 0.0), 35)],
        s01,
        callouts=[dict(text="100 HALAMAN • 5 BAB", anchor=(0.5, 3.8, 1.15), offset=(170, -190), t0=L(0, 0.05), dot=GOLD)],
        sfx=[("block", L(0, 0.08 + i * 0.16)) for i in range(5)],
    ))

    # ── SHOT 2 (L(1)): Tampak gagah rapi banget
    a0, a1 = L(1, 0.0), L(2, 0.0)

    def s02(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=False)
        draw_tower(sc, n_floors=5, y0=0.0, roof=True, foundation="weak")
        sc.person((-2.5, 0.0, 2.3), facing=32, arm_l=35, arm_r=35, hop=0.14 * abs(math.sin(t * 5)), scale=1.18)

    shots.append(make_shot(
        "rapi-banget", a0, "iso",
        [(a0, (4.2, 4.8, 10.8), (0.0, 2.4, 0.0), 35),
         (a1, (2.6, 3.8, 9.8), (0.0, 2.4, 0.0), 34)],
        s02,
    ))

    # ── SHOT 3 (L(2)): TAPI dicek dosen -> Cutaway tanah, pondasi goyang -> AMBRUK!
    a0, a1 = L(2, 0.0), L(3, 0.0)

    def s03(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        if u < 0.42:
            tilt = 4.5 * math.sin(u * 28.0)
        else:
            tilt = -26.0 * d3.ease((u - 0.42) / 0.36)
        draw_tower(sc, n_floors=5, y0=0.0, tilt_z=tilt, roof=True, foundation="weak")
        if u > 0.55:
            p = (u - 0.55) / 0.45
            for px, py, pz in ((-1.3, 0.5, 1.4), (1.1, 0.9, 1.5), (-0.4, 1.2, 1.6), (1.6, 0.4, 1.3)):
                sc.sphere_lowpoly((px * (1 + p * 0.7), max(0.05, py - p * 1.1), pz), 0.14, (214, 200, 184), rings=2, segs=5)

    shots.append(make_shot(
        "ambruk", a0, "cutaway",
        [(a0, (0.0, 1.8, 11.4), (0.0, 1.6, 0.0), 34),
         (a1, (0.0, 1.2, 10.4), (0.0, 1.3, 0.0), 33)],
        s03, sky=SKY_PROBLEM,
        stamps=[dict(text="AMBRUK!", t0=L(2, 0.50), t1=L(3, 0.15), tier="merah", y=930, sfx="crash")],
        shake=[(L(2, 0.48), 0.28, 0.55)],
    ))

    # ── SHOT 4 (L(3)): Close-up pondasi mini di bawah tanah -> judul terlalu luas
    a0, a1 = L(3, 0.0), L(4, 0.0)

    def s04(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        wob = 3.0 * math.sin(t * 14.0)
        draw_tower(sc, n_floors=5, y0=0.0, tilt_z=-19.0 + wob * 0.4, roof=True, foundation="weak")

    shots.append(make_shot(
        "pondasi-kecil", a0, "closeup",
        [(a0, (0.4, 0.5, 7.8), (0.0, 0.1, 0.0), 32),
         (a1, (-0.3, 0.3, 7.0), (0.0, 0.0, 0.0), 31)],
        s04, sky=SKY_PROBLEM,
        callouts=[dict(text="JUDUL TERLALU LUAS", anchor=(0.2, -0.15, 0.45), offset=(160, 220), t0=L(3, 0.12), dot=CORAL)],
    ))

    # ── SHOT 5 (L(4)): JADI KAMU gali pondasi teal lebar -> KOKOH!
    a0, a1 = L(4, 0.0), L(5, 0.0)

    def s05(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        fd = min(1.0, u / 0.52)
        draw_tower(sc, n_floors=1, y0=0.0, roof=False, foundation="strong", found_drop=fd)
        sc.person((-3.0, 0.0, 1.3), facing=55, hat=GOLD, arm_r=65, scale=1.15)

    shots.append(make_shot(
        "pondasi-kokoh", a0, "cutaway",
        [(a0, (0.0, 1.0, 10.4), (0.0, 0.2, 0.0), 33),
         (a1, (0.0, 1.3, 9.8), (0.0, 0.4, 0.0), 33)],
        s05,
        callouts=[dict(text="PONDASI: JUDUL SPESIFIK", anchor=(1.2, -0.42, 1.5), offset=(120, -290), t0=L(4, 0.35), dot=TEAL)],
        stamps=[dict(text="KOKOH!", t0=L(4, 0.65), t1=L(5, 0.2), tier="hijau", y=960, sfx="ding")],
        sfx=[("block", L(4, 0.42))],
    ))

    # ── SHOT 6 (L(5)): Menara berdiri tegak di atas pondasi kuat
    a0, a1 = L(5, 0.0), L(6, 0.0)

    def s06(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        drops = [1.0] + [min(1.0, max(0.0, (u * 4.5 - i * 0.6) / 0.7)) for i in range(4)]
        draw_tower(sc, n_floors=5, y0=0.0, floor_drops=drops, roof=(u > 0.72), foundation="strong")

    shots.append(make_shot(
        "berdiri-tegak", a0, "cutaway",
        [(a0, (-1.8, 2.2, 11.4), (0.0, 2.0, 0.0), 35),
         (a1, (1.4, 2.8, 10.8), (0.0, 2.3, 0.0), 35)],
        s06,
        sfx=[("block", L(5, 0.15 + i * 0.16)) for i in range(4)],
    ))

    # ── SHOT 7 (L(6)): TAPI intip Bab 2 & 3 -> Cutaway interior BOLONG!
    a0, a1 = L(6, 0.0), L(7, 0.0)

    def s07(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        draw_tower(sc, n_floors=5, y0=0.0, hollow_set=(1, 2), blogs=True, blog_break=0.0,
                   roof=True, foundation="strong")

    shots.append(make_shot(
        "bab23-bolong", a0, "interior",
        [(a0, (0.0, 2.2, 10.0), (0.0, 2.0, 0.0), 33),
         (a1, (0.0, 2.1, 8.2), (0.0, 1.9, 0.0), 32)],
        s07, sky=SKY_PROBLEM,
        callouts=[dict(text="BAB 2 & 3: KOSONG", anchor=(1.1, 2.1, 0.9), offset=(160, -220), t0=L(6, 0.25), dot=CORAL)],
        stamps=[dict(text="BOLONG!", t0=L(6, 0.58), t1=L(7, 0.15), tier="merah", y=950, sfx="crumble")],
    ))

    # ── SHOT 8 (L(7)): Sumber blog acak gampang patah
    a0, a1 = L(7, 0.0), L(8, 0.0)

    def s08(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = d3.ease(max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0))))
        draw_tower(sc, n_floors=5, y0=0.0, hollow_set=(1, 2), blogs=True, blog_break=u,
                   roof=True, foundation="strong")

    shots.append(make_shot(
        "blog-patah", a0, "closeup",
        [(a0, (-0.5, 2.0, 7.6), (0.0, 1.85, 0.0), 31),
         (a1, (0.6, 1.8, 7.0), (0.0, 1.75, 0.0), 30)],
        s08, sky=SKY_PROBLEM,
        callouts=[dict(text="SUMBER BLOG ACAK", anchor=(-0.8, 1.7, 0.3), offset=(-120, -230), t0=L(7, 0.1), dot=CORAL)],
        sfx=[("crumble", L(7, 0.25)), ("snap", L(7, 0.65))],
    ))

    # ── SHOT 9 (L(8)): JADI KAMU pasang tiang jurnal asli ber-DOI -> KUAT!
    a0, a1 = L(8, 0.0), L(9, 0.0)

    def s09(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        p = min(1.0, u / 0.58)
        draw_tower(sc, n_floors=5, y0=0.0, hollow_set=(1, 2), pillars=p, roof=True, foundation="strong")

    shots.append(make_shot(
        "tiang-doi", a0, "interior",
        [(a0, (0.0, 2.0, 8.2), (0.0, 1.9, 0.0), 32),
         (a1, (0.0, 2.1, 9.2), (0.0, 1.95, 0.0), 32)],
        s09,
        callouts=[dict(text="TIANG: JURNAL BER-DOI", anchor=(0.92, 1.7, 0.4), offset=(160, 260), t0=L(8, 0.22), dot=TEAL)],
        proof_cards=[dict(title="CROSSREF & OPENALEX", body="Rujukan jurnal asli ber-DOI, bisa dicek sendiri.",
                          t0=L(8, 0.30), t1=L(10, 0.0), y=185)],
        stamps=[dict(text="KUAT!", t0=L(8, 0.68), t1=L(9, 0.25), tier="teal", y=950, sfx="ding")],
        sfx=[("clank", L(8, 0.16)), ("clank", L(8, 0.34)), ("clank", L(8, 0.50))],
    ))

    # ── SHOT 10 (L(9)): Close-up pijakan yang bisa dicek sendiri
    a0, a1 = L(9, 0.0), L(10, 0.0)

    def s10(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        draw_tower(sc, n_floors=5, y0=0.0, hollow_set=(1, 2), pillars=1.0, roof=True, foundation="strong")
        sc.add_decal((0.0, 2.15, 0.8), "DOI: 10.xxxx/...", color=(255, 255, 255), bg=TEAL_DARK, size=25)

    shots.append(make_shot(
        "cek-doi", a0, "closeup",
        [(a0, (-1.2, 2.1, 8.0), (0.0, 1.95, 0.0), 31),
         (a1, (1.2, 2.2, 8.0), (0.0, 1.95, 0.0), 31)],
        s10,
        proof_cards=[dict(title="CROSSREF & OPENALEX", body="Rujukan jurnal asli ber-DOI, bisa dicek sendiri.",
                          t0=a0 - 0.1, t1=a1, y=185)],
    ))

    # ── SHOT 11 (L(10)): TAPI Bab 4 & 5 nggak nyambung sama Bab 1 -> PUTUS!
    a0, a1 = L(10, 0.0), L(11, 0.0)

    def s11(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = d3.ease(max(0.0, min(1.0, (t - t0) / max(0.1, (t1 - t0) * 0.55))))
        draw_tower(sc, n_floors=5, y0=0.0, shift_top=1.18 * u, broken_line=(u > 0.30),
                   roof=True, foundation="strong")

    shots.append(make_shot(
        "tidak-nyambung", a0, "cutaway",
        [(a0, (0.0, 2.5, 11.4), (0.2, 2.3, 0.0), 35),
         (a1, (0.4, 2.8, 10.8), (0.4, 2.5, 0.0), 35)],
        s11, sky=SKY_PROBLEM,
        stamps=[dict(text="PUTUS!", t0=L(10, 0.52), t1=L(11, 0.15), tier="merah", y=920, sfx="snap")],
        shake=[(L(10, 0.50), 0.18, 0.35)],
    ))

    # ── SHOT 12 (L(11)): Pertanyaan di bawah, jawabannya melenceng di atas
    a0, a1 = L(11, 0.0), L(12, 0.0)

    def s12(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        draw_tower(sc, n_floors=5, y0=0.0, shift_top=1.18, broken_line=True, roof=True, foundation="strong")

    shots.append(make_shot(
        "melenceng", a0, "cutaway",
        [(a0, (-0.2, 1.5, 9.8), (0.0, 1.3, 0.0), 34),
         (a1, (1.0, 3.6, 9.8), (0.6, 3.4, 0.0), 34)],
        s12, sky=SKY_PROBLEM,
        callouts=[
            dict(text="RUMUSAN MASALAH", anchor=(-0.45, 0.5, 1.35), offset=(-180, -130), t0=L(11, 0.05), dot=GOLD),
            dict(text="KESIMPULAN MELENCENG", anchor=(1.5, 4.0, 1.35), offset=(40, -180), t0=L(11, 0.40), dot=CORAL),
        ],
    ))

    # ── SHOT 13 (L(12)): JADI KAMU tarik garis lurus kerangka Bab 1-5 -> NYAMBUNG!
    a0, a1 = L(12, 0.0), L(13, 0.0)

    def s13(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        sh_x = 1.18 * (1.0 - d3.ease(min(1.0, u / 0.38)))
        core = max(0.0, (u - 0.22) / 0.52)
        draw_tower(sc, n_floors=5, y0=0.0, shift_top=sh_x, core_progress=core, roof=True, foundation="strong")

    shots.append(make_shot(
        "kerangka-lurus", a0, "cutaway",
        [(a0, (0.2, 2.5, 11.4), (0.0, 2.3, 0.0), 35),
         (a1, (-0.2, 2.6, 10.8), (0.0, 2.4, 0.0), 35)],
        s13,
        callouts=[dict(text="KERANGKA BAB 1-5", anchor=(0.15, 2.6, 1.35), offset=(260, -240), t0=L(12, 0.32), dot=TEAL)],
        stamps=[dict(text="NYAMBUNG!", t0=L(12, 0.72), t1=L(13, 0.25), tier="hijau", y=950, sfx="ding")],
        sfx=[("scan", L(12, 0.25))],
    ))

    # ── SHOT 14 (L(13)): Pulsa cahaya naik dari Bab 1 sampai Bab 5 satu jalur
    a0, a1 = L(13, 0.0), L(14, 0.0)

    def s14(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        draw_tower(sc, n_floors=5, y0=0.0, core_progress=1.0, roof=True, foundation="strong")
        py = 0.4 + 4.0 * d3.ease(u)
        sc.sphere_lowpoly((0.0, py, 1.48), 0.26, (255, 255, 255), rings=3, segs=8, unlit=True, layer=0.35)
        sc.ring_wave((0.0, py, 0.0), 1.6, 1.95, TEAL_BRIGHT, alpha=0.65, layer=0.34)

    shots.append(make_shot(
        "satu-jalur", a0, "cutaway",
        [(a0, (-1.8, 1.5, 9.8), (0.0, 1.5, 0.0), 34),
         (a1, (1.8, 4.0, 9.8), (0.0, 3.5, 0.0), 34)],
        s14,
        sfx=[("pop", L(13, 0.15 + i * 0.18)) for i in range(4)],
    ))

    # ── SHOT 15 (L(14)): TAPI hari sidang datang -> Gempa & gelombang merah UJI SIDANG!
    a0, a1 = L(14, 0.0), L(15, 0.0)

    def s15(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=False)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        sway = 2.4 * math.sin(t * 28.0) * (1.0 - 0.3 * u)
        draw_tower(sc, n_floors=5, y0=0.0, tilt_z=sway, core_progress=1.0, roof=True, foundation="strong")
        for k in range(3):
            r = ((u * 2.2 + k * 0.35) % 1.0)
            rad = 4.5 - r * 2.4
            sc.ring_wave((0, 0.8 + k * 1.4, 0), rad, rad + 0.28, CORAL, alpha=0.82 * (1.0 - abs(r - 0.5)), layer=0.32)

    shots.append(make_shot(
        "gempa-sidang", a0, "iso",
        [(a0, (-4.2, 5.2, 11.8), (0.0, 2.3, 0.0), 36),
         (a1, (3.8, 4.6, 11.0), (0.0, 2.3, 0.0), 36)],
        s15, sky=SKY_STORM,
        stamps=[dict(text="UJI SIDANG!", t0=L(14, 0.35), t1=L(15, 0.12), tier="merah", y=900, sfx="quake")],
        shake=[(L(14, 0.25), 0.25, 1.4)],
    ))

    # ── SHOT 16 (L(15)): Perbandingan menara joki (abu-abu retak miring) vs punyamu
    a0, a1 = L(15, 0.0), L(16, 0.0)

    def s16(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=False)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        tilt_joki = -16.0 * d3.ease(min(1.0, u / 0.7))
        for i in range(5):
            rad = math.radians(tilt_joki)
            fy = i * 0.88
            sx = -2.4 - fy * math.sin(rad)
            sc.box((sx, fy + 0.44, 0), (2.2, 0.84, 1.9), (176, 180, 188), rot=(0, 0, tilt_joki), edge=(124, 128, 136))
        draw_tower(sc, n_floors=5, y0=0.0, offset_x=2.3, core_progress=1.0, roof=True, foundation="strong")

    shots.append(make_shot(
        "banding-joki", a0, "cutaway",
        [(a0, (0.0, 3.6, 13.8), (0.0, 2.2, 0.0), 36),
         (a1, (0.0, 3.2, 13.0), (0.0, 2.2, 0.0), 36)],
        s16, sky=SKY_STORM,
        callouts=[
            dict(text="DIBUAT ORANG LAIN", anchor=(-2.4, 3.8, 0.9), offset=(-40, -170), t0=L(15, 0.1), dot=CORAL),
            dict(text="DIRANCANG SENDIRI", anchor=(2.3, 4.1, 0.9), offset=(40, -170), t0=L(15, 0.35), dot=TEAL),
        ],
        sfx=[("crumble", L(15, 0.55))],
    ))

    # ── SHOT 17 (L(16)): JADI KAMU uji dulu pakai latihan sidang + meteran naik 100%!
    a0, a1 = L(16, 0.0), L(17, 0.0)

    def s17(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=True)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        sy = 0.3 + 4.3 * ((u * 1.4) % 1.0)
        draw_tower(sc, n_floors=5, y0=0.0, core_progress=1.0, roof=True, foundation="strong", scan_y=sy)
        sc.person((-3.0, 0.0, 1.6), facing=48, hat=TEAL_BRIGHT, arm_r=75, scale=1.15)

    shots.append(make_shot(
        "latihan-sidang", a0, "cutaway",
        [(a0, (-1.8, 2.6, 11.4), (0.2, 2.2, 0.0), 35),
         (a1, (0.6, 3.0, 10.8), (0.2, 2.3, 0.0), 35)],
        s17,
        callouts=[dict(text="LATIHAN SIDANG", anchor=(-0.5, 4.1, 1.4), offset=(-180, -200), t0=L(16, 0.15), dot=TEAL)],
        meters=[dict(t0=L(16, 0.1), t1=L(18, 0.0), dur=max(1.2, a1 - a0), v0=30, v1=100, label="SIAP SIDANG")],
        sfx=[("scan", L(16, 0.15)), ("scan", L(16, 0.60))],
    ))

    # ── SHOT 18 (L(17)): Gelombang penguji memantul -> TAHAN BANTING!
    a0, a1 = L(17, 0.0), L(18, 0.0)

    def s18(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=False)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        draw_tower(sc, n_floors=5, y0=0.0, core_progress=1.0, roof=True, foundation="strong", shield=1.0, t=t)
        rad = 2.6 + 2.2 * d3.ease_out(u)
        sc.ring_wave((0, 2.2, 0), rad, rad + 0.25, TEAL_BRIGHT, alpha=0.8 * (1.0 - u), layer=0.35)

    shots.append(make_shot(
        "tahan-banting", a0, "iso",
        [(a0, (3.8, 4.4, 11.0), (0.0, 2.3, 0.0), 35),
         (a1, (-3.2, 4.8, 11.2), (0.0, 2.4, 0.0), 35)],
        s18, sky=SKY_DAY,
        stamps=[dict(text="TAHAN BANTING!", t0=L(17, 0.42), t1=L(18, 0.1), tier="hijau", size=98, y=940, sfx="ding")],
    ))

    # ── SHOT 19 (L(18)): Orbit kemenangan golden-hour + tokoh selebrasi + SELAMAT!
    a0, a1 = L(18, 0.0), L(19, 0.0)

    def s19(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=False)
        draw_tower(sc, n_floors=5, y0=0.0, core_progress=1.0, roof=True, foundation="strong", shield=0.5, t=t)
        sc.person((-2.6, 0.0, 2.6), facing=25, hat=GOLD, arm_l=145, arm_r=145,
                  hop=0.22 * abs(math.sin(t * 7.5)), scale=1.24)

    shots.append(make_shot(
        "selamat", a0, "orbit",
        [(a0, (-3.6, 4.0, 10.6), (0.0, 2.2, 0.0), 35),
         (a1, (3.4, 4.4, 11.0), (0.0, 2.2, 0.0), 35)],
        s19, sky=SKY_GOLD,
        stamps=[dict(text="SELAMAT!", t0=L(18, 0.32), t1=L(19, 0.0), tier="emas", size=124, y=640, sfx="fanfare")],
    ))

    # ── SHOT 20 (L(19)): Jembatan alami ke Dosenku (bimbingan lengkap, gratis mulai)
    a0, a1 = L(19, 0.0), L(20, 0.0)

    def s20(sc, t, t0=a0, t1=a1):
        draw_landscape(sc, cutaway=False)
        draw_tower(sc, n_floors=5, y0=0.0, core_progress=1.0, roof=True, foundation="strong", t=t)
        sc.person((-2.6, 0.0, 2.5), facing=25, hat=TEAL_BRIGHT, arm_r=120, scale=1.2)

    shots.append(make_shot(
        "dosenku-cta", a0, "iso",
        [(a0, (2.6, 4.6, 12.2), (0.0, 2.9, 0.0), 36),
         (a1, (0.0, 5.0, 12.6), (0.0, 2.9, 0.0), 36)],
        s20, sky=SKY_GOLD,
        cta_cards=[dict(t0=L(19, 0.35), t1=E(20) + 1.2, y=380,
                        kicker="DOSENKU • GRATIS UNTUK MULAI",
                        url="dosenku.biz.id",
                        sub="Judul • Kerangka • Jurnal ber-DOI • Latihan Sidang")],
    ))

    # ── SHOT 21 (L(20)): Penutup pancing komentar 1 kata!
    a0 = L(20, 0.0)
    dur = E(20) + 1.4

    def s21(sc, t, t0=a0, t1=dur):
        draw_landscape(sc, cutaway=False)
        draw_tower(sc, n_floors=5, y0=0.0, core_progress=1.0, roof=True, foundation="strong", t=t)
        sc.person((-2.5, 0.0, 2.6), facing=22, hat=GOLD,
                  arm_l=135 + 15 * math.sin(t * 8), arm_r=135 - 15 * math.sin(t * 8),
                  hop=0.16 * abs(math.sin(t * 6)), scale=1.22)

    shots.append(make_shot(
        "komen-lantai", a0, "orbit",
        [(a0, (0.0, 5.0, 12.6), (0.0, 2.8, 0.0), 36),
         (dur, (-1.8, 5.4, 13.0), (0.0, 2.8, 0.0), 36)],
        s21, sky=SKY_GOLD,
        cta_cards=[dict(t0=a0 - 0.1, t1=dur, y=360,
                        kicker="DOSENKU • GRATIS UNTUK MULAI",
                        url="dosenku.biz.id",
                        sub="Skripsi terarah. Dosen senang.")],
        comment_pills=[dict(text="BAB 1  •  BAB 2  •  BAB 3  •  BAB 4  •  BAB 5?", t0=L(20, 0.12), t1=dur, y=585)],
    ))

    return shots, dur
