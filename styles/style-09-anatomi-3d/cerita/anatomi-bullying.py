"""Cerita style-09: Anatomi Bullying — Pelajaran dari Tragedi Malang (Nov 2026).

Pendekatan hormat, empatik, berbasis data terverifikasi, tanpa menampilkan kekerasan grafis
maupun membuka nama anak:
  - 8 variasi kamera & dunia 3D: Macro domino jatuh, hujan halaman sekolah, menyelam bawah air
    gunung es (underwater iceberg cutaway), grafik batang 3D bertumbuh (JPPI 2020-2025),
    Dutch-angle low-shot, tangki kaca tekanan batin retak, bird's-eye top-down 90° lingkaran
    bystander, transformasi HP bukti resmi, gedung sekolah berperisai TPPK/SAPA 129, orbit senja.
  - Musik hormat (duka -> tegang -> harapan, TANPA drum ceria).
  - Setiap fakta disertai sumber + tanggal di layar; ditutup jembatan akademik ke Dosenku + CTA komentar.
"""
import math

import diorama3d as d3

# Palet emosional: muram hujan -> biru dalam bawah air -> tegang gelap -> fajar hangat & teal harapan
SKY_RAIN = ((66, 80, 98), (104, 118, 136), (86, 98, 114))
SKY_OCEAN_TOP = ((156, 206, 236), (206, 234, 246), (112, 188, 218))
SKY_UNDERWATER = ((34, 96, 138), (22, 68, 106), (14, 42, 72))
SKY_DATA = ((42, 54, 72), (68, 84, 108), (52, 64, 82))
SKY_TENSE = ((56, 52, 68), (88, 76, 94), (66, 62, 76))
SKY_OVERHEAD = ((78, 92, 108), (94, 108, 124), (82, 96, 112))
SKY_DAWN = ((132, 186, 226), (236, 214, 188), (206, 224, 186))
SKY_GOLD = ((152, 206, 242), (248, 226, 194), (218, 236, 192))

TEAL = (18, 148, 138)
TEAL_BRIGHT = (48, 208, 192)
TEAL_DARK = (14, 102, 96)
CORAL = (238, 92, 82)
GOLD = (250, 204, 66)
SLATE_DARK = (62, 72, 86)
UNIFORM_TOP = (242, 246, 250)
UNIFORM_SMA = (142, 154, 170)
HIJAB_SOFT = (234, 238, 244)


def MOOD(L, E):
    return [
        (0.0, "duka"),
        (L(3, 0.0), "tegang"),
        (L(10, 0.25), "harapan"),
    ]


# ---------------------------------------------------------------- pembantu set 3D
def draw_courtyard(sc, dark=False, hills=True, t=0.0):
    floor_c = (118, 128, 138) if dark else (184, 218, 148)
    tile_c = (138, 148, 158) if dark else (228, 222, 208)
    sc.box((0, -0.30, 0), (26.0, 0.6, 26.0), floor_c, layer=-1.5)
    # Lapangan / koridor sekolah berubin rapi
    sc.box((0, 0.01, 0), (9.6, 0.05, 9.6), tile_c, edge=(186, 182, 174) if not dark else (106, 114, 126), layer=-1.1)
    if hills:
        hc = (82, 96, 112) if dark else (154, 194, 144)
        sc.distant_hills(y0=-0.1, z=-13.5, color=hc)
        cc = (150, 162, 178) if dark else (248, 252, 255)
        sc.cloud((-4.5 + 0.15 * t, 6.2, -10.0), 1.15, color=cc, alpha=0.72)
        sc.cloud((4.8 - 0.12 * t, 6.8, -11.5), 1.35, color=cc, alpha=0.68)


def draw_school_building(sc, cx=0.0, cz=-3.2, shield=0.0, t=0.0):
    """Gedung sekolah miniatur 3D yang bersih & ramah (atap terakota, gerbang, jendela)."""
    # Sayap kiri, tengah, kanan
    sc.box((cx, 1.35, cz), (5.6, 2.7, 2.2), (248, 240, 226), edge=(198, 192, 182), layer=0.0)
    sc.prism_roof((cx, 3.20, cz), (6.1, 1.05, 2.6), (236, 128, 80), gable_color=(216, 108, 66), layer=0.06)
    # Pintu gerbang depan + tangga
    sc.box((cx, 0.72, cz + 1.13), (1.15, 1.44, 0.08), TEAL, edge=(255, 255, 255), layer=0.18)
    sc.box((cx, 0.08, cz + 1.35), (1.7, 0.16, 0.5), (218, 214, 204), layer=0.05)
    # Jendela sekolah 2 lantai
    for wy in (0.95, 1.95):
        for wx in (-2.0, -1.15, 1.15, 2.0):
            sc.box((cx + wx, wy, cz + 1.13), (0.58, 0.48, 0.05), (156, 208, 232), edge=(255, 255, 255), layer=0.18)
    # Papan nama sekolah
    sc.add_decal((cx, 2.52, cz + 1.18), "SEKOLAH AMAN", color=(255, 255, 255), bg=TEAL_DARK, size=24)
    # Pohon di kiri kanan
    sc.tree((cx - 4.0, 0.0, cz + 0.8), 1.05)
    sc.tree((cx + 4.1, 0.0, cz + 0.7), 1.10, leaf_col=(98, 174, 92))
    # Perisai pelindung TPPK / SAPA 129
    if shield > 0.05:
        p = 0.08 * math.sin(t * 6.0)
        sc.ring_wave((cx, 0.35, cz + 0.2), 3.3 + p, 3.62 + p, TEAL_BRIGHT, alpha=0.68 * shield, segs=6, layer=0.30)
        sc.ring_wave((cx, 1.75, cz + 0.2), 3.4 - p, 3.72 - p, TEAL_BRIGHT, alpha=0.52 * shield, segs=6, layer=0.30)
        sc.ring_wave((cx, 3.10, cz + 0.2), 2.8 + p, 3.10 + p, GOLD, alpha=0.45 * shield, segs=6, layer=0.30)


# ---------------------------------------------------------------- build story (19 shots)
def build(ctx):
    L, E = ctx["L"], ctx["E"]

    def make_shot(name, t0, angle, cam, draw_fn, sky=SKY_RAIN, fog=None, vignette=0.18,
                  rain=False, motes=False, callouts=None, stamps=None, proof_cards=None,
                  meters=None, cta_cards=None, comment_pills=None, source=None,
                  shake=None, sfx=None):
        return dict(
            name=name, t0=t0, angle=angle, cam=cam, draw=draw_fn, sky=sky, fog=fog,
            vignette=vignette, rain=rain, motes=motes,
            callouts=callouts or [], stamps=stamps or [], proof_cards=proof_cards or [],
            meters=meters or [], cta_cards=cta_cards or [], comment_pills=comment_pills or [],
            source=source, shake=shake or [], sfx=sfx or [],
        )

    shots = []

    # ── SHOT 1 (Hook 0): Macro 3D Domino Chain (kiri -> kanan, semua 5 label terpisah rapi!)
    a0, a1 = L(0, 0.0), L(1, 0.0)

    def s01(sc, t, t0=a0, t1=a1):
        draw_courtyard(sc, dark=True, hills=True, t=t)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        labels = ["EJEKAN", "DIAM", "REKAM", "BERULANG", "FATAL"]
        cols = [(222, 226, 232), (208, 214, 222), (192, 198, 210), (176, 178, 190), (232, 108, 96)]
        # Domino berjejer kiri -> kanan dengan jarak rapi agar kelima label muat lega di layar
        for i in range(5):
            bx = -2.1 + i * 1.05
            bz = -0.6 + i * 0.25
            start_i = i * 0.16
            ui = max(0.0, min(1.0, (u - start_i) / 0.24))
            tilt_z = -56.0 * d3.ease_in(ui) if i < 4 else -18.0 * d3.ease_in(ui)
            sc.domino((bx, 0.0, bz), w=0.24, h=2.10, d=1.05, tilt_z=tilt_z,
                      color=cols[i], accent=CORAL if i >= 2 else (96, 108, 126),
                      label=labels[i], layer=0.05 + i * 0.02)

    shots.append(make_shot(
        "hook-domino", a0, "macro",
        [(a0, (-1.4, 3.3, 11.4), (0.0, 1.15, 0.0), 38, -2.0),
         (a1, (1.2, 2.9, 10.6), (0.1, 1.10, 0.0), 37, 1.5)],
        s01, sky=SKY_RAIN, fog=(SKY_RAIN[1], 12.0, 30.0), vignette=0.26, rain=True,
        sfx=[("domino", L(0, 0.10 + i * 0.18)) for i in range(4)],
    ))

    # ── SHOT 2 (L(1)): Tragedi Malang 25 Nov 2026 — Meja sekolah kosong di tengah hujan + cahaya hangat
    a0, a1 = L(1, 0.0), L(2, 0.0)

    def s02(sc, t, t0=a0, t1=a1):
        draw_courtyard(sc, dark=True, hills=True, t=t)
        # Bangku & meja kayu sekolah tunggal yang kosong + buku & lentera cahaya hangat (penghormatan)
        sc.disc_shadow((0.0, 0.03, 0.0), 1.65, 1.35, color=(40, 48, 60), alpha=0.40)
        # Meja kayu
        sc.box((0.0, 1.12, 0.0), (1.75, 0.12, 1.10), (192, 152, 108), edge=(148, 112, 74), layer=0.08)
        for lx in (-0.75, 0.75):
            for lz in (-0.44, 0.44):
                sc.box((lx, 0.56, lz), (0.10, 1.12, 0.10), (126, 134, 146), layer=0.05)
        # Kursi kayu kosong sedikit tergeser
        sc.box((0.0, 0.62, 0.92), (0.92, 0.10, 0.76), (176, 136, 94), rot=(0, 14, 0), layer=0.08)
        sc.box((0.08, 1.08, 1.26), (0.92, 0.62, 0.09), (176, 136, 94), rot=(0, 14, 0), layer=0.08)
        # Buku & lilin/cahaya penghormatan di atas meja
        sc.box((-0.38, 1.24, -0.10), (0.48, 0.10, 0.62), TEAL, rot=(0, -12, 0), layer=0.14)
        sc.cylinder((0.35, 1.18, 0.05), 0.10, 0.34, (248, 244, 232), segs=8, layer=0.14)
        flick = 0.02 * math.sin(t * 15.0)
        sc.sphere_lowpoly((0.35, 1.60 + flick, 0.05), 0.11, (255, 224, 116), rings=3, segs=7, unlit=True, layer=0.22)
        sc.ring_wave((0.35, 1.60, 0.05), 0.16, 0.42 + flick, (255, 224, 130), alpha=0.30, layer=0.20)

    shots.append(make_shot(
        "malang-fakta", a0, "low_angle",
        [(a0, (-2.6, 1.9, 6.2), (0.0, 1.1, 0.1), 35, 0.0),
         (a1, (2.2, 2.2, 5.8), (0.0, 1.1, 0.1), 34, 0.0)],
        s02, sky=SKY_RAIN, fog=(SKY_RAIN[1], 9.0, 26.0), vignette=0.32, rain=True,
        proof_cards=[dict(title="MALANG • 25 NOVEMBER 2026",
                          body="Siswi SMA (17) meninggal usai pengeroyokan. Polisi tetapkan 4 remaja sebagai ABH.",
                          t0=L(1, 0.10), t1=L(2, 0.05), y=185, accent=CORAL)],
        source="Detik, Kompas, Tirto (25–28 Nov 2026)",
    ))

    # ── SHOT 3 (L(2)): Permukaan Laut — Hanya puncak kecil gunung es terlihat di luar
    a0, a1 = L(2, 0.0), L(3, 0.0)

    def s03(sc, t, t0=a0, t1=a1):
        sc.cloud((-3.4 + 0.18 * t, 3.8, -5.5), 1.0, alpha=0.82)
        sc.cloud((3.6 - 0.14 * t, 4.2, -6.5), 1.15, alpha=0.78)
        sc.iceberg(0.0, 0.0, water_y=0.0, t=t)

    shots.append(make_shot(
        "dua-video", a0, "cutaway",
        [(a0, (-1.8, 1.9, 9.6), (0.0, 0.55, 0.0), 34),
         (a1, (0.6, 1.2, 9.2), (0.0, -0.35, 0.0), 34)],
        s03, sky=SKY_OCEAN_TOP, vignette=0.14,
        callouts=[dict(text="YANG TERLIHAT DI LUAR", anchor=(0.2, 0.85, 0.5), offset=(110, -210), t0=L(2, 0.15), dot=GOLD)],
        proof_cards=[dict(title="TEMUAN POLDA JATIM",
                          body="Ditemukan 2 rekaman kekerasan lain terhadap korban sebelum malam kejadian.",
                          t0=L(2, 0.25), t1=L(3, 0.10), y=185, accent=CORAL)],
        source="Kompas & VIVA (Nov 2026)",
        sfx=[("drop", L(2, 0.72))],
    ))

    # ── SHOT 4 (L(3)): KAMERA MENYELAM BAWAH AIR!! Bongkahan raksasa GUNUNG ES terungkap!
    a0, a1 = L(3, 0.0), L(4, 0.0)

    def s04(sc, t, t0=a0, t1=a1):
        sc.iceberg(0.0, 0.0, water_y=0.0, t=t)
        # Gelembung bawah air naik perlahan
        for bi in range(10):
            bx = -3.8 + (bi * 0.86)
            by = -6.0 + ((t * (0.6 + 0.1 * (bi % 3)) + bi * 0.7) % 5.8)
            sc.sphere_lowpoly((bx, by, 2.2), 0.09 + 0.03 * (bi % 2), (206, 240, 255),
                              rings=2, segs=6, alpha=0.58, unlit=True, layer=0.35)

    shots.append(make_shot(
        "gunung-es", a0, "underwater",
        [(a0, (0.6, 0.6, 9.4), (0.0, -0.8, 0.0), 34),
         (a1, (-0.8, -3.1, 10.6), (0.0, -2.9, 0.0), 36)],
        s04, sky=SKY_UNDERWATER, fog=((20, 62, 98), 8.5, 22.0), vignette=0.34,
        callouts=[
            dict(text="2 VIDEO SEBELUMNYA", anchor=(-1.6, -1.7, 0.8), offset=(-140, -140), t0=L(3, 0.20), dot=CORAL),
            dict(text="TAKUT LAPOR & DIANCAM", anchor=(1.4, -3.8, 0.8), offset=(130, 80), t0=L(3, 0.48), dot=GOLD),
        ],
        stamps=[dict(text="GUNUNG ES!", t0=L(3, 0.60), t1=L(4, 0.12), tier="merah", y=900, sfx="drop")],
        source="KPAI & JPPI — Fenomena Gunung Es Perundungan",
    ))

    # ── SHOT 5 (L(4)): Grafik Batang 3D Arsitektural JPPI 2020 -> 2025 (91 -> 641 kasus!)
    a0, a1 = L(4, 0.0), L(5, 0.0)

    def s05(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        # Lantai grid gelap modern
        sc.box((0, -0.20, 0), (14.0, 0.4, 8.0), (54, 66, 84), layer=-1.2)
        for gx in (-4, -2, 0, 2, 4):
            sc.add_line3d((gx, 0.02, -3.5), (gx, 0.02, 3.5), (84, 100, 122), width=2, alpha=0.5)
        data = [
            ("2020", 91,  (124, 174, 212)),
            ("2021", 142, (134, 178, 206)),
            ("2022", 194, (166, 178, 194)),
            ("2023", 285, (238, 186, 104)),
            ("2024", 573, (244, 128, 86)),
            ("2025", 641, (238, 76, 72)),
        ]
        for i, (yr, val, col) in enumerate(data):
            x = -3.25 + i * 1.30
            ui = max(0.0, min(1.0, (u * 2.1 - i * 0.16) / 0.55))
            h = max(0.12, (val / 641.0) * 5.2 * d3.ease_out(ui))
            sc.box((x, h * 0.5, 0.0), (0.88, h, 0.88), col, edge=(255, 255, 255) if i >= 4 else (180, 196, 212), layer=0.05)
            sc.add_decal((x, -0.45, 0.65), yr, color=(216, 228, 240), bg=None, size=22)
            if ui > 0.55:
                sc.add_decal((x, h + 0.42, 0.0), str(val), color=(255, 255, 255),
                             bg=col if i >= 4 else (42, 52, 68), size=26 if i >= 4 else 22)

    shots.append(make_shot(
        "grafik-jppi", a0, "chart3d",
        [(a0, (-3.6, 2.2, 11.2), (-0.4, 1.5, 0.0), 36),
         (a1, (2.6, 4.4, 10.6), (1.2, 2.9, 0.0), 35)],
        s05, sky=SKY_DATA, fog=(SKY_DATA[1], 14.0, 32.0), vignette=0.22,
        proof_cards=[dict(title="DATA JPPI (2020–2025)",
                          body="Kekerasan di satuan pendidikan melonjak 7x lipat: 91 ke 641 kasus.",
                          t0=L(4, 0.12), t1=L(5, 0.05), y=180, accent=CORAL)],
        source="JPPI / GoodStats (2025)",
        sfx=[("pop", L(4, 0.14 + i * 0.12)) for i in range(6)],
    ))

    # ── SHOT 6 (L(5)): Tangki Kaca Tekanan Batin — Pembuka Anatomi
    a0, a1 = L(5, 0.0), L(6, 0.0)

    def s06(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        sc.box((0, -0.55, 0), (16.0, 0.4, 14.0), (62, 72, 86), layer=-1.2)
        sc.pressure_tank((0.0, 0.0, 0.0), level=0.22 + 0.18 * u, cracks=0.0, t=t)

    shots.append(make_shot(
        "tangki-tekanan", a0, "cutaway",
        [(a0, (-2.8, 2.6, 8.8), (0.0, 1.65, 0.0), 35),
         (a1, (2.4, 2.3, 8.2), (0.0, 1.65, 0.0), 34)],
        s06, sky=SKY_TENSE, vignette=0.26,
        callouts=[dict(text="TEKANAN YANG TAK TERLIHAT", anchor=(1.2, 1.7, 0.8), offset=(110, -240), t0=L(5, 0.25), dot=GOLD)],
        sfx=[("drop", L(5, 0.35))],
    ))

    # ── SHOT 7 (L(6)): Lapisan 1 — Dutch-Angle Low-Shot (roll=-7.5°): 3 figur mengepung 1 siswa menunduk
    a0, a1 = L(6, 0.0), L(7, 0.0)

    def s07(sc, t, t0=a0, t1=a1):
        draw_courtyard(sc, dark=True, hills=False, t=t)
        # 1 siswa berseragam menunduk sendiri di tengah (hijab putih-abu + tas)
        sc.person((0.0, 0.0, 0.2), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT,
                  hat=None, backpack=TEAL_DARK, slump=0.85, head_pitch=22.0, facing=0.0, scale=1.12)
        # 3 figur gelap menjulang sedikit lebih besar di sekeliling (rasa terintimidasi dari low-angle!)
        for px, pz, fac in ((-1.9, -0.7, 55), (1.9, -0.6, -55), (-1.5, 1.5, 130)):
            sc.person((px, 0.0, pz), shirt=(56, 62, 74), pants=(38, 42, 52), skin=(180, 168, 162),
                      hair="short", hair_col=(36, 38, 46), hat=None, facing=fac, arm_r=52, scale=1.28)

    shots.append(make_shot(
        "lapisan-1-ejekan", a0, "dutch_low",
        [(a0, (-0.4, 0.95, 5.6), (0.0, 1.15, 0.0), 39, -6.5),
         (a1, (0.5, 0.85, 5.0), (0.0, 1.12, 0.0), 38, -8.0)],
        s07, sky=SKY_TENSE, fog=(SKY_TENSE[1], 7.0, 20.0), vignette=0.38,
        callouts=[dict(text="LAPISAN 1: DIANGGAP 'BERCANDA'", anchor=(0.0, 1.45, 0.2), offset=(30, -250), t0=L(6, 0.15), dot=CORAL)],
        sfx=[("heart", L(6, 0.2)), ("heart", L(6, 0.9))],
    ))

    # ── SHOT 8 (L(7)): Lapisan 2 — Smartphone raksasa REC mengelilingi & menyebar gelombang merah
    a0, a1 = L(7, 0.0), L(8, 0.0)

    def s08(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        draw_courtyard(sc, dark=True, hills=False, t=t)
        # 3 smartphone 3D melayang mengelilingi layar!
        sc.phone_3d((0.0, 2.2, 0.0), scale=1.18, rot=(4, -18 + 36 * u, 0), rec=True, t=t)
        sc.phone_3d((-2.5, 1.7, -1.6), scale=0.82, rot=(6, 26, -6), rec=True, t=t)
        sc.phone_3d((2.6, 1.8, -1.5), scale=0.82, rot=(6, -28, 6), rec=True, t=t)
        for k in range(3):
            rr = ((u * 2.2 + k * 0.33) % 1.0)
            rad = 0.8 + rr * 3.8
            sc.ring_wave((0.0, 2.1, 0.0), rad, rad + 0.16, CORAL, alpha=0.72 * (1.0 - rr), layer=0.25)

    shots.append(make_shot(
        "lapisan-2-rekam", a0, "orbit",
        [(a0, (-2.6, 2.5, 8.8), (0.0, 2.1, 0.0), 36, 3.0),
         (a1, (2.6, 2.3, 8.0), (0.0, 2.1, 0.0), 35, -3.0)],
        s08, sky=SKY_TENSE, vignette=0.32,
        stamps=[dict(text="DIAM & REKAM!", t0=L(7, 0.48), t1=L(8, 0.12), tier="merah", size=104, y=930, sfx="notif")],
        sfx=[("notif", L(7, 0.14)), ("notif", L(7, 0.34)), ("notif", L(7, 0.72))],
    ))

    # ── SHOT 9 (L(8)): Lapisan 3 — Tangki Kaca Tekanan Batin penuh 96% & RETAK 3D!
    a0, a1 = L(8, 0.0), L(9, 0.0)

    def s09(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        sc.box((0, -0.55, 0), (16.0, 0.4, 14.0), (54, 60, 72), layer=-1.2)
        lv = 0.65 + 0.31 * d3.ease(u)
        cr = max(0.0, (u - 0.32) / 0.55)
        sc.pressure_tank((0.0, 0.0, 0.0), level=lv, cracks=cr, t=t)

    shots.append(make_shot(
        "lapisan-3-retak", a0, "macro",
        [(a0, (0.0, 1.9, 7.6), (0.0, 1.7, 0.0), 34),
         (a1, (0.2, 1.8, 6.2), (0.0, 1.7, 0.0), 33)],
        s09, sky=SKY_TENSE, vignette=0.38,
        meters=[dict(t0=L(8, 0.05), t1=L(9, 0.0), dur=max(1.2, a1 - a0), v0=62, v1=96, label="TEKANAN", danger=True)],
        stamps=[dict(text="TERISOLASI!", t0=L(8, 0.52), t1=L(9, 0.10), tier="merah", size=106, y=940, sfx="crack")],
        shake=[(L(8, 0.48), 0.18, 0.45)],
        sfx=[("crack", L(8, 0.36))],
    ))

    # ── SHOT 10 (L(9)): SUDUT 90° BIRD'S-EYE TOP-DOWN!! Lingkaran Penonton Diam!
    a0, a1 = L(9, 0.0), L(10, 0.0)

    def s10(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        draw_courtyard(sc, dark=True, hills=False, t=t)
        # Cincin gelap melingkupi tengah
        sc.ring_wave((0, 0.05, 0), 1.65, 1.88, CORAL, alpha=0.68, segs=24, layer=-0.3)
        sc.ring_wave((0, 0.05, 0), 3.35, 3.65, (86, 98, 114), alpha=0.72, segs=28, layer=-0.3)
        # Korban di pusat (putih terang)
        sc.person((0, 0, 0), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT, hat=None, slump=0.8, scale=1.05)
        # 3 pelaku di cincin dalam (merah)
        for k in range(3):
            ang = math.radians(k * 120 + 20)
            sc.person((1.75 * math.cos(ang), 0, 1.75 * math.sin(ang)), shirt=CORAL, pants=(52, 46, 54),
                      hat=None, hair="short", facing=math.degrees(math.atan2(-math.cos(ang), -math.sin(ang))), scale=1.08)
        # 10 penonton diam di cincin luar (abu-abu dingin, sebagian pegang HP!)
        for k in range(10):
            ang = math.radians(k * 36 + u * 8)
            rx, rz = 3.5 * math.cos(ang), 3.5 * math.sin(ang)
            sc.person((rx, 0, rz), shirt=(126, 134, 146), pants=(82, 90, 102), skin=(188, 184, 182),
                      hat=None, hair="short", holding_phone=(k % 3 == 0),
                      facing=math.degrees(math.atan2(-rx, -rz)), scale=1.02)

    shots.append(make_shot(
        "lingkaran-diam", a0, "overhead",
        [(a0, (0.0, 15.8, 0.55), (0.0, 0.0, 0.0), 38),
         (a1, (0.0, 13.4, 1.25), (0.0, 0.0, 0.0), 38)],
        s10, sky=SKY_OVERHEAD, vignette=0.30,
        callouts=[
            dict(text="LINGKARAN PENONTON DIAM", anchor=(3.4, 0.5, -0.5), offset=(-140, -250), t0=L(9, 0.25), dot=CORAL),
        ],
    ))

    # ── SHOT 11 (L(10)): SWOOP dari Bird's-Eye -> Eye-Level! SATU figur TEAL keluar memecah lingkaran!
    a0, a1 = L(10, 0.0), L(11, 0.0)

    def s11(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        step = d3.ease(min(1.0, u / 0.65))
        draw_courtyard(sc, dark=(u < 0.45), hills=True, t=t)
        # Gelombang teal hangat memutus lingkaran gelap!
        if u > 0.25:
            rw = (u - 0.25) / 0.75
            rad = 0.6 + rw * 4.5
            sc.ring_wave((0, 0.08, 0), rad, rad + 0.34, TEAL_BRIGHT, alpha=0.82 * (1.0 - 0.4 * rw), segs=24, layer=-0.1)
        # Korban di pusat mulai menegakkan badan!
        sc.person((0.0, 0.0, 0.0), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT,
                  hat=None, slump=0.8 * (1.0 - step), scale=1.08)
        # 1 SAKSI BERANI menyala TEAL melangkah maju berdiri di samping korban!
        hx = d3.lerp(0.0, 0.78, step)
        hz = d3.lerp(3.5, 0.35, step)
        sc.person((hx, 0.0, hz), shirt=TEAL_BRIGHT, pants=(46, 66, 86), hat=GOLD,
                  facing=180 if step < 0.8 else 0, walk=t * 9.0 if step < 0.95 else 0.0,
                  arm_l=45 * step, scale=1.14)
        # Pelaku merah mundur menjauh saat ada saksi melangkah!
        back_d = 1.75 + 1.8 * step
        for k in range(3):
            ang = math.radians(k * 120 + 20)
            sc.person((back_d * math.cos(ang), 0, back_d * math.sin(ang)), shirt=CORAL, pants=(52, 46, 54),
                      hat=None, hair="short", facing=0, scale=1.04)
        # Penonton luar lain tetap di pinggir
        for k in range(1, 10):
            ang = math.radians(k * 36 + 90)
            sc.person((3.7 * math.cos(ang), 0, 3.7 * math.sin(ang)), shirt=(142, 150, 162), pants=(92, 100, 112),
                      hat=None, hair="short", facing=0, scale=1.0)

    shots.append(make_shot(
        "satu-orang-ubah", a0, "swoop",
        [(a0, (0.0, 13.0, 2.2), (0.0, 0.4, 0.0), 38),
         (a1, (-2.2, 3.2, 7.6), (0.3, 0.9, 0.0), 35)],
        s11, sky=SKY_DAWN, vignette=0.16, motes=True,
        stamps=[dict(text="RANTAI PUTUS!", t0=L(10, 0.52), t1=L(11, 0.15), tier="teal", size=104, y=920, sfx="shield")],
    ))

    # ── SHOT 12 (L(11)): Macro Domino — Perisai TEAL turun di antara domino 2 & 3 menghentikan rantai!
    a0, a1 = L(11, 0.0), L(12, 0.0)

    def s12(sc, t, t0=a0, t1=a1):
        draw_courtyard(sc, dark=False, hills=True, t=t)
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        labels = ["EJEKAN", "DIAM", "BERHENTI", "AMAN", "SELAMAT"]
        for i in range(5):
            bx = -2.1 + i * 1.05
            bz = -0.5 + i * 0.22
            tilt_z = -44.0 if i == 0 else (-26.0 * min(1.0, u / 0.35) if i == 1 else 0.0)
            col = (212, 218, 226) if i < 2 else (232, 248, 246)
            acc = CORAL if i < 2 else TEAL
            sc.domino((bx, 0.0, bz), w=0.24, h=2.10, d=1.05, tilt_z=tilt_z,
                      color=col, accent=acc, label=labels[i], layer=0.05 + i * 0.02)
        # Dinding perisai TEAL turun tegas di antara domino 1 & 2 (x = -0.52)!
        sh_y = d3.lerp(4.4, 1.25, d3.ease_out(min(1.0, u / 0.38)))
        sc.box((-0.52, sh_y, -0.15), (0.22, 2.45, 2.0), TEAL_BRIGHT, alpha=0.88, edge=(255, 255, 255), layer=0.28)
        sc.add_decal((-0.52, sh_y + 1.45, 0.2), "3 LANGKAH NYATA", color=(255, 255, 255), bg=TEAL_DARK, size=24)

    shots.append(make_shot(
        "stop-domino", a0, "macro",
        [(a0, (-1.0, 3.3, 11.4), (0.0, 1.2, 0.0), 37),
         (a1, (0.6, 3.0, 10.8), (0.0, 1.2, 0.0), 36)],
        s12, sky=SKY_DAWN, vignette=0.14, motes=True,
        sfx=[("clank", L(11, 0.28)), ("ding", L(11, 0.42))],
    ))

    # ── SHOT 13 (L(12)): Langkah 1 — Temani & ajak pindah ke tempat aman
    a0, a1 = L(12, 0.0), L(13, 0.0)

    def s13(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        draw_courtyard(sc, dark=False, hills=True, t=t)
        # Sisi kiri gelap (bayangan), sisi kanan hangat terang (jalur aman)
        sc.box((-4.5, 0.04, 0), (5.5, 0.04, 8.0), (112, 122, 136), alpha=0.55, unlit=True, layer=-0.8)
        sc.box((2.5, 0.04, 0), (6.5, 0.04, 8.0), (244, 236, 206), alpha=0.55, unlit=True, layer=-0.8)
        sc.tree((4.2, 0.0, -2.5), 1.1)
        wx = d3.lerp(-1.6, 1.8, d3.ease(u))
        sc.person((wx - 0.55, 0.0, 0.3), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT,
                  hat=None, backpack=TEAL_DARK, facing=78, walk=t * 7.5, scale=1.18)
        sc.person((wx + 0.35, 0.0, -0.2), shirt=TEAL_BRIGHT, pants=(46, 66, 86), hat=GOLD,
                  facing=78, walk=t * 7.5 + 1.2, arm_r=38, scale=1.20)

    shots.append(make_shot(
        "langkah-1-temani", a0, "iso",
        [(a0, (-0.8, 3.2, 8.6), (0.0, 1.0, 0.0), 35),
         (a1, (1.4, 3.0, 8.2), (1.0, 1.0, 0.0), 35)],
        s13, sky=SKY_DAWN, vignette=0.12, motes=True,
        callouts=[dict(text="1. TEMANI & AJAK KE TEMPAT AMAN", anchor=(0.6, 1.55, 0.0), offset=(0, -240), t0=L(12, 0.18), dot=TEAL)],
    ))

    # ── SHOT 14 (L(13)): Langkah 2 — Smartphone berputar 180° dari REC merah -> BUKTI RESMI teal!
    a0, a1 = L(13, 0.0), L(14, 0.0)

    def s14(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        draw_courtyard(sc, dark=False, hills=True, t=t)
        # Putar cepat di 40% pertama -> berubah jadi layar BUKTI RESMI teal!
        ang = 180.0 * d3.ease(min(1.0, u / 0.42))
        is_safe = (u >= 0.21)
        rot_y_v = (ang - 180.0) if is_safe else ang
        sc.phone_3d((0.0, 2.35, 0.0), scale=1.28, rot=(4, rot_y_v, 0),
                    screen_col=(18, 62, 64) if is_safe else (58, 34, 42),
                    rec=(not is_safe), shield_mode=is_safe, t=t)
        if is_safe:
            sc.ring_wave((0.0, 2.35, 0.0), 1.85, 2.08, TEAL_BRIGHT, alpha=0.65, segs=6, layer=0.25)

    shots.append(make_shot(
        "langkah-2-bukti", a0, "macro",
        [(a0, (-1.8, 2.5, 8.2), (0.0, 2.3, 0.0), 35),
         (a1, (1.6, 2.5, 7.6), (0.0, 2.3, 0.0), 35)],
        s14, sky=SKY_DAWN, vignette=0.14, motes=True,
        callouts=[dict(text="2. BUKTI RESMI • BUKAN MAIN HAKIM SENDIRI", anchor=(0.0, 3.8, 0.1), offset=(0, -150), t0=L(13, 0.30), dot=TEAL)],
        sfx=[("shield", L(13, 0.22))],
    ))

    # ── SHOT 15 (L(14)): Langkah 3 — Gedung Sekolah Berperisai TPPK & SAPA 129!
    a0, a1 = L(14, 0.0), L(15, 0.0)

    def s15(sc, t, t0=a0, t1=a1):
        u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
        draw_courtyard(sc, dark=False, hills=True, t=t)
        draw_school_building(sc, cx=0.0, cz=-1.2, shield=d3.ease_out(min(1.0, u / 0.45)), t=t)
        sc.person((-1.3, 0.0, 1.8), shirt=TEAL_BRIGHT, pants=(46, 66, 86), hat=GOLD, facing=160, scale=1.08)
        sc.person((1.3, 0.0, 1.8), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT, hat=None, facing=-160, scale=1.05)

    shots.append(make_shot(
        "langkah-3-tppk", a0, "iso",
        [(a0, (-3.6, 4.2, 10.6), (0.0, 1.7, -0.6), 36),
         (a1, (3.2, 3.8, 10.0), (0.0, 1.7, -0.6), 36)],
        s15, sky=SKY_GOLD, vignette=0.10, motes=True,
        proof_cards=[dict(title="PERMENDIKBUDRISTEK 46/2023 & KEMENPPPA",
                          body="Lapor: TPPK Sekolah • Call Center SAPA 129 • WA 08111-129-129",
                          t0=L(14, 0.12), t1=L(15, 0.08), y=180, accent=TEAL)],
        callouts=[dict(text="3. LAPOR TPPK / SAPA 129", anchor=(0.0, 3.3, -0.4), offset=(140, -170), t0=L(14, 0.35), dot=TEAL)],
        source="Permendikbudristek No. 46/2023 & KemenPPPA",
        sfx=[("shield", L(14, 0.20)), ("ding", L(14, 0.55))],
    ))

    # ── SHOT 16 (L(15)): Peran Orang Tua & Guru — Bangku Taman Senja "Ruang Aman Bercerita"
    a0, a1 = L(15, 0.0), L(16, 0.0)

    def s16(sc, t, t0=a0, t1=a1):
        draw_courtyard(sc, dark=False, hills=True, t=t)
        sc.tree((-2.8, 0.0, -1.6), 1.35, leaf_col=(118, 186, 102))
        sc.tree((3.4, 0.0, -2.2), 1.10)
        # Bangku kayu taman hangat
        sc.box((0.0, 0.55, 0.0), (2.8, 0.14, 0.88), (194, 144, 96), edge=(148, 104, 66), layer=0.04)
        sc.box((0.0, 1.02, -0.38), (2.8, 0.58, 0.12), (194, 144, 96), edge=(148, 104, 66), layer=0.04)
        for bx in (-1.15, 1.15):
            sc.box((bx, 0.28, 0.0), (0.14, 0.56, 0.72), (76, 84, 96), layer=0.02)
        # Orang tua / guru (kiri, hangat) + anak (kanan) duduk rapi di depan bangku
        sc.person((-0.65, 0.0, 0.52), shirt=(198, 134, 88), pants=(64, 72, 86),
                  hair="short", hair_col=(62, 54, 52), hat=None, facing=32, arm_r=30, scale=1.24, layer_off=0.12)
        sc.person((0.55, 0.0, 0.52), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT,
                  hat=None, facing=-32, arm_l=24, scale=1.10, layer_off=0.12)

    shots.append(make_shot(
        "peran-orangtua", a0, "closeup",
        [(a0, (-1.8, 2.2, 6.8), (0.0, 1.15, 0.0), 34),
         (a1, (1.6, 2.1, 6.4), (0.0, 1.15, 0.0), 34)],
        s16, sky=SKY_GOLD, vignette=0.12, motes=True,
        callouts=[dict(text="RUANG AMAN BERCERITA", anchor=(0.0, 1.75, 0.1), offset=(0, -220), t0=L(15, 0.22), dot=GOLD)],
    ))

    # ── SHOT 17 (L(16)): Orbit 180° Harapan Senja — Sekolah Aman & JANGAN DIAM!
    a0, a1 = L(16, 0.0), L(17, 0.0)

    def s17(sc, t, t0=a0, t1=a1):
        draw_courtyard(sc, dark=False, hills=True, t=t)
        draw_school_building(sc, cx=0.0, cz=-2.2, shield=0.85, t=t)
        # Beberapa siswa berdiri hangat bersama dengan perisai pelindung
        sc.person((-1.4, 0.0, 1.6), shirt=TEAL_BRIGHT, pants=(46, 66, 86), hat=GOLD, facing=18, arm_l=90, scale=1.14)
        sc.person((0.0, 0.0, 1.8), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT, hat=None, facing=0, arm_r=80, scale=1.12)
        sc.person((1.4, 0.0, 1.6), shirt=(236, 172, 82), pants=(58, 72, 92), hair="short", hat=None, facing=-18, arm_r=90, scale=1.14)

    shots.append(make_shot(
        "harapan-orbit", a0, "orbit",
        [(a0, (-4.2, 3.6, 9.6), (0.0, 1.5, -0.4), 35),
         (a1, (4.2, 3.8, 9.6), (0.0, 1.5, -0.4), 35)],
        s17, sky=SKY_GOLD, vignette=0.10, motes=True,
        stamps=[dict(text="JANGAN DIAM!", t0=L(16, 0.42), t1=L(17, 0.10), tier="teal", size=112, y=600, sfx="shield")],
    ))

    # ── SHOT 18 (L(17)): Jembatan Akademik Hormat ke Dosenku (rujukan jurnal ber-DOI!)
    a0, a1 = L(17, 0.0), L(18, 0.0)

    def s18(sc, t, t0=a0, t1=a1):
        draw_courtyard(sc, dark=False, hills=True, t=t)
        draw_school_building(sc, cx=0.0, cz=-2.6, shield=0.45, t=t)
        sc.person((-0.6, 0.0, 1.6), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT, hat=None, facing=14, scale=1.10)
        sc.person((0.7, 0.0, 1.6), shirt=TEAL_BRIGHT, pants=(46, 66, 86), hat=GOLD, facing=-14, scale=1.12)

    shots.append(make_shot(
        "jembatan-dosenku", a0, "iso",
        [(a0, (2.4, 4.2, 11.4), (0.0, 2.2, -0.8), 36),
         (a1, (0.0, 4.4, 11.8), (0.0, 2.2, -0.8), 36)],
        s18, sky=SKY_GOLD, vignette=0.10, motes=True,
        cta_cards=[dict(t0=L(17, 0.30), t1=E(18) + 1.4, y=380,
                        kicker="RISET & SKRIPSI • DOSENKU",
                        url="dosenku.biz.id",
                        sub="Rujukan jurnal asli ber-DOI (Crossref & OpenAlex)")],
    ))

    # ── SHOT 19 (L(18)): Penutup Pancing Diskusi Bermakna di Komentar
    a0 = L(18, 0.0)
    dur = E(18) + 1.5

    def s19(sc, t, t0=a0, t1=dur):
        draw_courtyard(sc, dark=False, hills=True, t=t)
        draw_school_building(sc, cx=0.0, cz=-2.6, shield=0.55, t=t)
        sc.person((-0.6, 0.0, 1.6), shirt=UNIFORM_TOP, pants=UNIFORM_SMA, hijab=HIJAB_SOFT, hat=None, facing=10, scale=1.10)
        sc.person((0.7, 0.0, 1.6), shirt=TEAL_BRIGHT, pants=(46, 66, 86), hat=GOLD, facing=-10, scale=1.12)

    shots.append(make_shot(
        "penutup-komen", a0, "orbit",
        [(a0, (0.0, 4.4, 11.8), (0.0, 2.1, -0.8), 36),
         (dur, (-1.8, 4.6, 12.2), (0.0, 2.1, -0.8), 36)],
        s19, sky=SKY_GOLD, vignette=0.10, motes=True,
        cta_cards=[dict(t0=a0 - 0.1, t1=dur, y=360,
                        kicker="RISET & SKRIPSI • DOSENKU",
                        url="dosenku.biz.id",
                        sub="Skripsi terarah. Dosen senang.")],
        comment_pills=[dict(text="PENGAWASAN • SANKSI • KANAL LAPOR • POLA ASUH?", t0=L(18, 0.10), t1=dur, y=585, size=29)],
    ))

    return shots, dur
