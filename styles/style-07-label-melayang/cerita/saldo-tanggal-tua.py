"""Cerita fiksi: "Apa yang terjadi kalau kamu bisa lihat saldo semua orang di tanggal tua?"

Laras (seri Label Melayang) melihat saldo di atas kepala semua orang di kafe tanggal 27. Saldonya sendiri Rp86.000.
Riwayat dompet menunjukkan bocor halus Rp679.000; bulan berikutnya dia meniru Sinta dan saldonya jadi Rp610.000.
Penutup: label berganti "saldo waktu skripsi" -> jembatan ke Dosenku. Semua angka ilustrasi (lihat
`hitungan_ilustrasi` di konten/saldo-tanggal-tua.json), bukan nasihat keuangan.
"""


def build(ctx):
    L, E, look = ctx["L"], ctx["E"], ctx["look"]

    LARAS = look(rambut="hijab", hijab=(214, 128, 142), baju=(250, 244, 232), jaket=(236, 176, 64), nama="LARAS",
                 kulit=1)
    RAKA = look(rambut="rapi", baju=(84, 132, 206), kacamata=True, nama="RAKA", kulit=2)
    SINTA = look(rambut="kuncir", baju=(150, 108, 200), nama="SINTA", kulit=0, warna_rambut=(70, 44, 30))
    DIMAS = look(rambut="keriting", baju=(70, 150, 104), jaket=(60, 120, 84), nama="DIMAS", kulit=3)
    KUCING = look(jenis="kucing")
    E1 = look(rambut="pendek", baju=(220, 120, 90), kulit=1)
    E2 = look(rambut="poni", baju=(90, 170, 190), kulit=0, warna_rambut=(50, 36, 30))
    E3 = look(rambut="sanggul", baju=(230, 190, 90), kulit=2)
    E4 = look(rambut="hijab", hijab=(90, 130, 190), baju=(240, 240, 240), jaket=(120, 120, 130), kulit=0)

    def A(id_, lk, x, y, face="datar", pose="turun", tag=None, **kw):
        d = dict(id=id_, lk=lk, x=x, y=y, face=face, pose=pose, **kw)
        if tag:
            d["tag"] = tag
        return d

    def T(*keys, **kw):
        return dict(keys=[k if isinstance(k, tuple) else (-1, k) for k in keys], **kw)

    def S(name, t0, set_, cam, actors=(), props=(), ui=(), **kw):
        return dict(name=name, t0=t0, set=set_, cam=list(cam), actors=list(actors), props=list(props), ui=list(ui),
                    **kw)

    def meja(x, y, s=0.62):
        return dict(art=("meja_kafe",), x=x, y=y, s=s)

    def barisan(t_pop=None):
        """Pengunjung kafe berbaris dengan label saldo (shot geser)."""
        rows = [("b1", E1, "Rp23.000", "emas", "datar", "hp"), ("raka", RAKA, "Rp12.400", "merah", "senang", "kopi"),
                ("b2", E3, "Rp1.050.000", "hijau", "senyum", "turun"), ("dimas", DIMAS, "Rp0", "merah", "santai", "hp"),
                ("b3", E2, "Rp310.000", "emas", "datar", "kopi"), ("sinta", SINTA, "Rp740.000", "hijau", "senyum",
                                                                    "bekal"),
                ("b4", E4, "Rp4.500", "merah", "cemas", "turun")]
        out = []
        for k, (i, lk, tx, tr, f, po) in enumerate(rows):
            tg = T((-1, tx, tr))
            if t_pop is not None:
                tg = T((t_pop + 0.16 * k, tx, tr))
            out.append(A(i, lk, 120 + 210 * k, 1420 + (30 if k % 2 else 0), f, po, tg))
        return out

    def near(scale=1.0):
        rows = [("b3", E2, 550, 1290, "Rp310.000", "emas", "datar", "kopi"),
                ("dimas", DIMAS, 960, 1280, "Rp0 • PAYLATER", "merah", "santai", "hp"),
                ("raka", RAKA, 460, 1430, "Rp12.400", "merah", "senang", "kopi"),
                ("sinta", SINTA, 1050, 1410, "Rp740.000", "hijau", "senyum", "bekal")]
        return [A(i, lk, x, y, f, po, T((-1, tx, tr), scale=scale)) for i, lk, x, y, tx, tr, f, po in rows]

    dompet_items = (("Kopi susu aren", "8 transaksi", "-Rp440.000", (176, 120, 72)),
                    ("Ongkir makanan", "12 transaksi", "-Rp180.000", (230, 140, 60)),
                    ("Langganan aplikasi", "jarang dipakai", "-Rp59.000", (120, 110, 200)))
    dompet = ("dompet", ("Rp86.000", dompet_items, "Bocor halus bulan ini", "Rp679.000"))

    shots = []
    # ================================================================== 0. hook
    shots.append(S("hook", 0.0, "kafe", [(750, 1330, 1.6), (750, 1340, 1.72)],
                   near(scale=1.3) + [A("laras", LARAS, 750, 1650, "kaget", "turun")]))
    shots.append(S("hook-label", L(0, 0.5), "kafe", [(500, 1235, 1.65), (1010, 1235, 1.65)], barisan()))
    # ================================================================== 1. masuk kafe
    shots.append(S("masuk", L(1), "kafe", [(620, 1100, 1.05), (780, 1150, 1.12)],
                   barisan(t_pop=L(1, 0.55)) + [A("laras", LARAS, 260, 1730, "datar", "turun",
                                                  move=[(L(1), 180, 1730), (L(1, 0.5), 720, 1710)])],
                   ui=[dict(kind="pill", text="TANGGAL 27", t0=L(1, 0.04), t1=L(1, 0.5))]))
    shots.append(S("label-semua", L(1, 0.64), "kafe", [(1010, 1210, 1.5), (500, 1235, 1.65)], barisan()))
    # ================================================================== 2. kucing
    shots.append(S("kucing", L(2), "kafe", [(330, 1180, 1.55), (300, 1170, 1.7)],
                   [A("kucing", KUCING, 270, 1300, "datar", "turun", T((L(2, 0.22), "Rp0", "abu"), scale=1.1))]))
    shots.append(S("kucing-tenang", L(2, 0.5), "kafe", [(270, 1170, 2.1), (270, 1180, 2.3)],
                   [A("kucing", KUCING, 270, 1300, [(L(2, 0.5), "datar"), (L(2, 0.58), "senang")], "turun",
                      T((-1, "Rp0", "abu"), (L(2, 0.6), "Rp0 • HIDUP TENANG", "hijau"), scale=1.1))]))
    # ================================================================== 3-4. raka
    shots.append(S("raka", L(3), "kafe", [(1060, 1250, 1.5), (1090, 1240, 1.62)],
                   [A("barista", E3, 1300, 1260, "senyum", "turun"),
                    A("raka", RAKA, 1080, 1500, "senyum", [(L(3), "turun"), (L(3, 0.3), "kopi")])]))
    shots.append(S("raka-story", L(3, 0.52), "kafe", [(1080, 1200, 1.85), (1070, 1210, 1.98)],
                   [A("raka", RAKA, 1080, 1500, "senang", "kopi")]))
    shots.append(S("raka-saldo", L(4), "kafe", [(1080, 1190, 1.9), (1080, 1175, 2.05)],
                   [A("raka", RAKA, 1080, 1500, "senang", "kopi",
                      T((L(4, 0.22), "Rp12.400", "merah"), scale=1.15, sfx=True))],
                   shake=[(L(4, 0.25), 12, 0.3)]))
    # ================================================================== 5. dimas
    shots.append(S("dimas", L(5), "kafe", [(430, 1250, 1.45), (450, 1240, 1.6)],
                   [A("dimas", DIMAS, 430, 1440, "senyum", "hp")], props=[meja(430, 1520)]))
    shots.append(S("dimas-saldo", L(5, 0.5), "kafe", [(430, 1170, 1.9), (430, 1180, 2.05)],
                   [A("dimas", DIMAS, 430, 1440, [(L(5, 0.5), "santai"), (L(5, 0.8), "cemas")], "hp",
                      T((L(5, 0.55), "SALDO Rp0", "merah"), (L(5, 0.8), "Rp0 • SISANYA PAYLATER", "merah", "turun"),
                        scale=1.1, sfx=True))], props=[meja(430, 1520)]))
    # ================================================================== 6. sinta
    shots.append(S("sinta", L(6), "kafe", [(1080, 1280, 1.4), (1060, 1270, 1.55)],
                   [A("sinta", SINTA, 1080, 1520, "senyum", "bekal")], props=[meja(1080, 1600, 0.7)]))
    shots.append(S("sinta-saldo", L(6, 0.5), "kafe", [(1080, 1200, 1.85), (1080, 1190, 2.0)],
                   [A("sinta", SINTA, 1080, 1520, [(L(6, 0.5), "senyum"), (L(6, 0.65), "senang")], "bekal",
                      T((L(6, 0.6), "Rp740.000", "hijau"), scale=1.15, sfx=True))], props=[meja(1080, 1600, 0.7)]))
    # ================================================================== 7-8. saldo sendiri
    shots.append(S("lihat-atas", L(7), "kafe", [(750, 1300, 1.8), (750, 1150, 1.8)],
                   [A("laras", LARAS, 750, 1650, [(L(7), "datar"), (L(7, 0.5), "bingung")], "turun")]))
    shots.append(S("saldo-laras", L(8), "kafe", [(750, 1235, 2.0), (750, 1250, 2.12)],
                   [A("laras", LARAS, 750, 1650, [(L(8), "kaget"), (L(8, 0.5), "sedih")], "turun",
                      T((L(8), "Rp86.000", "abu"), (L(8, 0.45), "Rp86.000 • KIRIMAN H-4", "merah", "turun"),
                        scale=1.15, sfx=True))],
                   shake=[(L(8), 14, 0.35)]))
    # ================================================================== 9-14. riwayat dompet
    meja_k = dict(art=("meja_kos",), x=640, y=1660, s=0.74)
    shots.append(S("kos", L(9), "kos", [(650, 1150, 1.1), (650, 1180, 1.25)],
                   [A("laras", LARAS, 640, 1530, [(L(9), "datar"), (L(9, 0.6), "cemas")], "hp",
                      T((-1, "Rp86.000 • KIRIMAN H-4", "merah")))], props=[meja_k],
                   ui=[dict(kind="pill", text="MALAMNYA", t0=L(9, 0.04), t1=L(9, 0.6))]))
    reaksi = ["cemas", "kaget", "sedih"]
    for j, (nm, rot, s) in enumerate((("dompet-kopi", -3, 0.56), ("dompet-ongkir", 2, 0.58), ("dompet-langganan", -2, 0.6))):
        i = 10 + j
        shots.append(S(nm, L(i), "kos", [(650, 960, 1.0), (650, 960, 1.04)], blur=True,
                       ui=[dict(kind="hp", screen=dompet, rot=rot, s=s, push=0.03, enter=(j == 0),
                                n=[(L(i), j), (L(i, 0.28), j + 1)])]))
        shots.append(S(nm + "-reaksi", L(i, 0.66), "kos", [(640, 1130, 1.7 + 0.08 * j), (640, 1120, 1.82 + 0.08 * j)],
                       [A("laras", LARAS, 640, 1530, reaksi[j], "hp", T((-1, "Rp86.000 • KIRIMAN H-4", "merah")))],
                       props=[meja_k]))
    shots.append(S("dompet-total", L(13), "kos", [(650, 960, 1.04), (650, 960, 1.0)], blur=True,
                   ui=[dict(kind="hp", screen=dompet, rot=0, s=0.6, push=0.05, enter=False, y=800,
                            n=[(L(13), 3), (L(13, 0.12), 4)])],
                   sfx=[("hit", L(13, 0.12))]))
    shots.append(S("bocor", L(13, 0.55), "kos", [(640, 1120, 1.75), (640, 1100, 1.9)],
                   [A("laras", LARAS, 640, 1530, "kaget", "hp",
                      T((-1, "Rp86.000 • KIRIMAN H-4", "merah"), (L(13, 0.6), "BOCOR Rp679.000", "merah", "turun"),
                        scale=1.1))], props=[meja_k], shake=[(L(13, 0.6), 12, 0.35)]))
    shots.append(S("halus", L(14), "kos", [(640, 1150, 1.5), (640, 1150, 1.62)],
                   [A("laras", LARAS, 640, 1530, "sedih", "hp", T((-1, "BOCOR Rp679.000", "merah")))],
                   props=[meja_k]))
    notif = ("notif", ("Dompet digital", (
        ("Pembayaran berhasil", "Kopi susu aren • Rp55.000", (176, 120, 72)),
        ("Pembayaran berhasil", "Ongkir makanan • Rp15.000", (230, 140, 60)),
        ("Pembayaran berhasil", "Kopi susu aren • Rp55.000", (176, 120, 72)),
        ("Tagihan otomatis", "Langganan aplikasi • Rp59.000", (120, 110, 200))), "Kamis, 12", "12.40"))
    shots.append(S("tiap-hari", L(14, 0.5), "meja", [(650, 960, 1.0), (650, 960, 1.05)],
                   ui=[dict(kind="hp", screen=notif, rot=-3, s=0.56, push=0.03,
                            n=[(L(14, 0.5), 0)] + [(L(14, 0.58 + 0.1 * k), k + 1) for k in range(4)])]))
    # ================================================================== 15-17. bulan berikutnya
    shots.append(S("cara-sinta", L(15), "lorong", [(850, 1250, 1.5), (850, 1265, 1.62)],
                   [A("laras", LARAS, 740, 1650, "senyum", "bekal", T((-1, "MODE HEMAT: ON", "teal"))),
                    A("sinta", SINTA, 990, 1630, "senang", "bekal", T((-1, "GURU HEMAT", "emas")))],
                   ui=[dict(kind="pill", text="BULAN BERIKUTNYA", t0=L(15, 0.04), t1=L(16) - 0.05)]))
    shots.append(S("kopi-2x", L(16), "kafe", [(750, 1260, 1.55), (750, 1250, 1.68)],
                   [A("laras", LARAS, 750, 1650, "senyum", "kopi",
                      T((-1, "KOPI: 1/2", "emas"), (L(16, 0.25), "KOPI: 2/2", "emas"), scale=1.1))]))
    shots.append(S("tumbler", L(16, 0.5), "kafe", [(750, 1220, 1.85), (750, 1210, 2.0)],
                   [A("laras", LARAS, 750, 1650, [(L(16, 0.5), "senyum"), (L(16, 0.6), "senang")], "tumbler",
                      T((-1, "KOPI: 2/2", "emas"), (L(16, 0.6), "SISANYA TUMBLER", "teal"), scale=1.1))]))
    shots.append(S("masak", L(17), "kos", [(640, 1180, 1.2), (660, 1190, 1.3)],
                   [A("laras", LARAS, 520, 1640, "senang", "bekal", T((-1, "ONGKIR CUMA 3×", "emas"))),
                    A("teman", E4, 790, 1650, "senyum", "bekal", T((-1, "TEMAN MASAK", "teal")))]))
    langganan = ("dompet", ("Rp••••••", (("Langganan aplikasi", "jarang dipakai", "-Rp59.000", (120, 110, 200)),),
                            None, None))
    shots.append(S("matikan", L(17, 0.55), "meja", [(650, 960, 1.05), (650, 960, 1.0)],
                   ui=[dict(kind="hp", screen=langganan, rot=2, s=0.56, n=1),
                       dict(kind="stempel", text="DIMATIKAN", col=(15, 118, 110), t0=L(17, 0.72), x=540, y=1020)]))
    # ================================================================== 18-20. tanggal 27 lagi
    shots.append(S("masuk-lagi", L(18), "kafe", [(620, 1100, 1.05), (780, 1150, 1.12)],
                   barisan() + [A("laras", LARAS, 260, 1730, "senyum", "turun",
                                  move=[(L(18), 180, 1730), (L(18, 0.5), 720, 1710)])],
                   ui=[dict(kind="pill", text="TANGGAL 27 LAGI", t0=L(18, 0.04), t1=L(18, 0.55))]))
    shots.append(S("saldo-baru", L(19), "kafe", [(750, 1240, 1.9), (750, 1215, 2.05)],
                   [A("laras", LARAS, 750, 1650, [(L(19), "datar"), (L(19, 0.35), "senang")],
                      [(L(19), "turun"), (L(19, 0.35), "angkat")],
                      T((L(19, 0.3), "Rp610.000", "hijau"), scale=1.2, sfx=True),
                      hop=[(L(19, 0.35), L(19, 0.35) + 0.8)])],
                   ui=[dict(kind="flash", t0=L(19, 0.3), t1=L(19, 0.3) + 0.25)]))
    shots.append(S("raka-dekat", L(20), "kafe", [(800, 1260, 1.35), (840, 1250, 1.45)],
                   [A("laras", LARAS, 640, 1690, "senyum", "tumbler", T((-1, "Rp610.000", "hijau"))),
                    A("raka", RAKA, 1000, 1650, "cemas", "turun", T((-1, "Rp9.800", "merah")),
                      move=[(L(20), 1300, 1650), (L(20, 0.45), 1000, 1650)])]))
    shots.append(S("air-putih", L(20, 0.62), "kafe", [(980, 1180, 1.9), (980, 1190, 2.05)],
                   [A("raka", RAKA, 980, 1650, [(L(20, 0.62), "bingung"), (L(20, 0.82), "senyum")], "gelas",
                      T((-1, "Rp9.800", "merah"), (L(20, 0.8), "Rp9.800 + AIR PUTIH", "emas"), scale=1.1))]))
    # ================================================================== 21-22. jembatan Dosenku
    shots.append(S("saldo-waktu-a", L(21), "kafe", [(750, 1290, 1.45), (750, 1270, 1.55)],
                   [A("laras", LARAS, 750, 1650, "senang", "tumbler", T((-1, "Rp610.000", "hijau")))] + near()[:2]))
    shots.append(S("saldo-waktu", L(21, 0.42), "kafe", [(750, 1240, 1.8), (750, 1225, 1.98)],
                   [A("laras", LARAS, 750, 1650, [(L(21, 0.42), "senang"), (L(21, 0.55), "kaget")], "tumbler",
                      T((-1, "Rp610.000", "hijau"), (L(21, 0.55), "SALDO WAKTU SKRIPSI: 41 HARI", "merah", "turun"),
                        scale=1.05))],
                   shake=[(L(21, 0.55), 12, 0.35)]))
    kerangka = ("kerangka", ((("Bab 1  Pendahuluan", "Latar belakang, rumusan masalah, tujuan"),
                              ("Bab 2  Tinjauan Pustaka", "Teori, penelitian terdahulu, kerangka pikir"),
                              ("Bab 3  Metode", "Pendekatan, sampel, teknik analisis data"),
                              ("Bab 4  Hasil & Pembahasan", "Temuan dan diskusi"),
                              ("Bab 5  Penutup", "Kesimpulan dan saran")),))
    shots.append(S("bisa-diatur", L(22), "kafe", [(750, 1250, 1.6), (750, 1260, 1.72)],
                   [A("laras", LARAS, 750, 1650, [(L(22), "datar"), (L(22, 0.25), "senyum")], "hp",
                      T((-1, "SALDO WAKTU SKRIPSI: 41 HARI", "merah"), scale=1.05))]))
    shots.append(S("dosenku", L(22, 0.42), "kafe", [(750, 960, 1.0), (750, 960, 1.04)], blur=True,
                   ui=[dict(kind="dim", alpha=80, sfx=False),
                       dict(kind="hp", screen=kerangka, rot=-2, s=0.54, push=0.03, y=1000,
                            n=[(L(22, 0.42), 0)] + [(L(22, 0.5 + 0.1 * k), k + 1) for k in range(5)]),
                       dict(kind="pill", text="dosenku.biz.id • gratis untuk mulai", col=(15, 118, 110),
                            t0=L(22, 0.5), y=170)]))
    # ================================================================== 23. CTA
    shots.append(S("cta", L(23), "kafe", [(780, 1300, 1.4), (780, 1305, 1.48)],
                   [A("laras", LARAS, 590, 1700, "senang", "bekal", T((-1, "TIM BEKAL", "teal"), scale=0.95)),
                    A("raka", RAKA, 975, 1700, "senang", "kopi", T((-1, "TIM KOPI 55RB", "emas"), scale=0.95))],
                   ui=[dict(kind="cta", text=("Kamu tim yang mana?", ctx["cfg"]["cta"].get("kata", "KOPI / BEKAL"),
                                              "tulis di komen"), t0=L(23, 0.05), y=290)]))
    return shots, E(23) + 2.2


def MOOD(L, E):
    return [(0, "ceria"), (L(9), "tegang"), (L(15), "bangkit"), (L(19), "menang")]
