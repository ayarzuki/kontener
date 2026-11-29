"""Cerita fiksi: "Apa yang terjadi kalau kamu bisa lihat progres skripsi semua orang di angkatanmu?"

Laras (semester 7, masih Bab 1) melihat label progres di atas kepala semua orang. Bimbingan gagal (label
kesabaran Bu Ratna turun), lalu dia meniru cara Raka menyiapkan bimbingan pakai aplikasi (Dosenku, namanya
disembunyikan sampai CTA). Labelnya naik sampai SIAP SEMPRO; label Bu Ratna jadi DOSEN SENANG.

Indeks kalimat = urutan `voiceover` di konten/progres-angkatan.json.
"""


def build(ctx):
    L, E, look = ctx["L"], ctx["E"], ctx["look"]

    # ------------------------------------------------------------------ tokoh
    LARAS = look(rambut="hijab", hijab=(214, 128, 142), baju=(250, 244, 232), jaket=(236, 176, 64), nama="LARAS",
                 kulit=1)
    RAKA = look(rambut="rapi", baju=(84, 132, 206), kacamata=True, nama="RAKA", kulit=2)
    SINTA = look(rambut="kuncir", baju=(150, 108, 200), nama="SINTA", kulit=0, warna_rambut=(70, 44, 30))
    DIMAS = look(rambut="keriting", baju=(70, 150, 104), jaket=(60, 120, 84), nama="DIMAS", kulit=3)
    SATPAM = look(rambut="topi", baju=(150, 146, 132), seragam=True, kulit=2, topi=(40, 50, 80), celana=(40, 44, 60))
    RATNA = look(rambut="hijab", hijab=(120, 40, 62), baju=(240, 236, 228), jaket=(66, 64, 88), kacamata=True,
                 kulit=1)
    E1 = look(rambut="pendek", baju=(220, 120, 90), kulit=1)
    E2 = look(rambut="poni", baju=(90, 170, 190), kulit=0, warna_rambut=(50, 36, 30))
    E3 = look(rambut="sanggul", baju=(230, 190, 90), kulit=2)
    E4 = look(rambut="hijab", hijab=(90, 130, 190), baju=(240, 240, 240), jaket=(120, 120, 130), kulit=0)
    E5 = look(rambut="rapi", baju=(120, 120, 130), kacamata=True, kulit=3)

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

    def crowd(t_pop=None):
        """Mahasiswa di lorong (latar), masing-masing dengan label."""
        rows = [("e1", E1, 200, 1300, "BAB 2", "emas"), ("raka", RAKA, 470, 1350, "BAB 4", "emas"),
                ("dimas", DIMAS, 1180, 1320, "JUDUL ACC", "emas"), ("e2", E2, 1440, 1290, "REVISI 4×", "merah"),
                ("sinta", SINTA, 1620, 1360, "SUDAH SEMPRO", "hijau")]
        out = []
        for i, (id_, lk, x, y, txt, tier) in enumerate(rows):
            kw = {}
            tg = T((-1, txt, tier))
            if t_pop is not None:
                tg["t0"] = t_pop + 0.18 * i
                tg["keys"] = [(tg["t0"], txt, tier)]
            face = ["datar", "santai", "santai", "cemas", "senyum"][i]
            pose = ["turun", "hp", "lipat", "kertas", "turun"][i]
            out.append(A(id_, lk, x, y, face, pose, tg, **kw))
        return out

    def barisan():
        """Barisan mahasiswa berlabel untuk shot geser (pan) di lorong."""
        rows = [("b1", E1, "BAB 2", "emas", "datar", "turun"), ("raka", RAKA, "BAB 4", "emas", "santai", "hp"),
                ("b2", E3, "CUTI DULU", "abu", "cemas", "turun"), ("dimas", DIMAS, "JUDUL ACC", "emas", "santai", "lipat"),
                ("e2", E2, "REVISI 4×", "merah", "cemas", "kertas"), ("sinta", SINTA, "SUDAH SEMPRO", "hijau", "senyum",
                                                                     "turun"),
                ("b3", E4, "BAB 3", "emas", "datar", "hp")]
        return [A(i, lk, 130 + 240 * k, 1420 + (30 if k % 2 else 0), f, po, T((-1, tx, tr)))
                for k, (i, lk, tx, tr, f, po) in enumerate(rows)]

    def near(*skip, scale=1.0):
        """Teman di sekitar Laras untuk shot close-up/medium (tetap terlihat di dalam frame)."""
        rows = [("e2", E2, 650, 1290, "REVISI 4×", "merah", "cemas", "kertas"),
                ("dimas", DIMAS, 1060, 1280, "JUDUL ACC", "emas", "santai", "lipat"),
                ("raka", RAKA, 560, 1430, "BAB 4", "emas", "santai", "hp"),
                ("sinta", SINTA, 1150, 1410, "SUDAH SEMPRO", "hijau", "senyum", "turun")]
        return [A(i, lk, x, y, f, po, T((-1, tx, tr), scale=scale)) for i, lk, x, y, tx, tr, f, po in rows
                if i not in skip]

    meja_d = dict(art=("meja_dosen", "Bu Ratna"), x=820, y=1600, s=0.62)

    def ratna(face, tag, x=820, y=1490, **kw):
        return A("ratna", RATNA, x, y, face, "turun", tag, **kw)

    def sabar(keys, t0=-1):
        return dict(counter=dict(fmt="KESABARAN {}%", keys=keys, rules=[(30, "merah")]), t0=t0)

    shots = []
    # ================================================================== HOOK (0)
    shots.append(S("hook", 0.0, "lorong", [(850, 1330, 1.6), (850, 1340, 1.72)],
                   near(scale=1.35) + [A("laras", LARAS, 850, 1650, "kaget", "turun")]))
    shots.append(S("hook-label", L(0, 0.5), "lorong", [(580, 1235, 1.65), (1120, 1235, 1.65)], barisan()))
    # ================================================================== 1. masuk kampus
    shots.append(S("masuk", L(1), "lorong", [(700, 1100, 1.05), (900, 1150, 1.12)],
                   crowd(t_pop=L(1, 0.55)) + [
                       A("laras", LARAS, 300, 1720, "datar", "turun",
                         move=[(L(1), 260, 1720), (L(1, 0.5), 820, 1700)])],
                   ui=[dict(kind="pill", text="SENIN, 07.30", t0=L(1, 0.05), t1=L(1, 0.5))]))
    shots.append(S("label-semua", L(1, 0.62), "lorong", [(1120, 1210, 1.5), (580, 1235, 1.65)], barisan()))
    # ================================================================== 2. satpam
    shots.append(S("satpam", L(2), "lorong", [(1150, 1300, 1.7), (1150, 1320, 1.9)],
                   [A("satpam", SATPAM, 1150, 1700, "senyum", "turun",
                      T((L(2, 0.25), "SUDAH LULUS 2009", "hijau"), sfx=True))]))
    # ================================================================== 3. kucek mata
    shots.append(S("kucek", L(3), "lorong", [(850, 1280, 1.55), (850, 1290, 1.7)],
                   near() + [A("laras", LARAS, 850, 1650, [(L(3), "merem")], "kucek")]))
    shots.append(S("masih-ada", L(3, 0.5), "lorong", [(850, 1200, 1.35), (850, 1160, 1.2)],
                   near() + [A("laras", LARAS, 850, 1650, "kaget", "turun")], sfx=[("kaget", L(3, 0.5))]))
    # ================================================================== 4-5. label sendiri
    shots.append(S("lihat-atas", L(4), "lorong", [(850, 1300, 1.8), (850, 1150, 1.8)],
                   [A("laras", LARAS, 850, 1650, [(L(4), "datar"), (L(4, 0.5), "bingung")], "turun")]))
    shots.append(S("bab1", L(5), "lorong", [(850, 1235, 2.0), (850, 1250, 2.12)],
                   [A("laras", LARAS, 850, 1650, "kaget", "turun",
                      T((L(5), "BAB 1", "abu"), scale=1.15, sfx=True))],
                   shake=[(L(5), 14, 0.35)]))
    shots.append(S("semester7", L(5, 0.38), "lorong", [(850, 1230, 1.6), (850, 1250, 1.75)],
                   near() + [A("laras", LARAS, 850, 1650, "sedih", "turun",
                                T((-1, "BAB 1", "abu"), (L(5, 0.55), "BAB 1 • SEMESTER 7", "abu", "turun")))]))
    # ================================================================== 6. grup angkatan
    chat1 = ("chat", ("Skripsi Angkatan 22", (
        ("Raka", "santai guys, aku juga belum mulai", (40, 110, 200)),
        ("Sinta", "sama, belum ngapa-ngapain", (150, 80, 190)),
        ("Dimas", "wkwk aman lah, masih lama", (40, 140, 90)),
        ("Kamu", "syukurlah, kirain cuma aku", (40, 120, 60)))))
    shots.append(S("grup", L(6), "meja", [(650, 960, 1.0), (650, 960, 1.05)],
                   ui=[dict(kind="hp", screen=chat1, rot=-3, s=0.56, push=0.03,
                            n=[(L(6), 0), (L(6, 0.15), 1), (L(6, 0.42), 2)])]))
    # potong ke dekat (punch-in) supaya shot tidak > 5 dtk
    shots.append(S("grup-dekat", L(6, 0.55), "meja", [(600, 900, 1.15), (620, 880, 1.22)],
                   ui=[dict(kind="hp", screen=chat1, rot=2, s=0.68, push=0.04, enter=False, y=900,
                            n=[(L(6, 0.55), 2), (L(6, 0.66), 3), (L(6, 0.86), 4)])]))
    # ================================================================== 7-9. reveal teman
    shots.append(S("raka", L(7), "lorong", [(520, 1250, 1.7), (520, 1270, 1.95)],
                   [A("e1", E1, 260, 1330, "datar", "turun", T("BAB 2")),
                    A("raka", RAKA, 520, 1640, "santai", "hp", T((L(7, 0.45), "BAB 4", "emas"), scale=1.1, sfx=True))],
                   shake=[(L(7, 0.6), 10, 0.3)]))
    shots.append(S("sinta", L(8), "lorong", [(1180, 1260, 1.6), (1200, 1250, 1.8)],
                   [A("e2", E2, 1450, 1320, "cemas", "kertas", T((-1, "REVISI 4×", "merah"))),
                    A("sinta", SINTA, 1180, 1660, [(L(8), "cemas"), (L(8, 0.55), "senang")], "turun",
                      T((L(8, 0.62), "SUDAH SEMPRO", "hijau"), scale=1.1, sfx=True))]))
    shots.append(S("dimas", L(9), "lorong", [(760, 1240, 1.65), (740, 1260, 1.85)],
                   [A("dimas", DIMAS, 760, 1650, [(L(9), "santai"), (L(9, 0.6), "senyum")], "lipat",
                      T((L(9, 0.62), "JUDUL ACC", "emas"), scale=1.1, sfx=True))]))
    # ================================================================== 10. satu angkatan lari
    shots.append(S("angkatan", L(10), "lorong", [(850, 1150, 1.45), (850, 1060, 1.05)],
                   crowd() + [A("laras", LARAS, 850, 1650, "sedih", "turun", T((-1, "BAB 1", "abu")))]))
    shots.append(S("garis-start", L(10, 0.5), "lorong", [(850, 1000, 1.0), (850, 1230, 1.55)],
                   [A("laras", LARAS, 850, 1650, "sedih", "turun", T((-1, "BAB 1", "abu")))]))
    # ================================================================== 11-17. bimbingan
    shots.append(S("ruang-dosen", L(11), "ruang_dosen", [(650, 1180, 1.12), (700, 1200, 1.2)],
                   [ratna("datar", None), A("laras", LARAS, 300, 1760, "cemas", "kertas", T((-1, "BAB 1", "abu")),
                                             move=[(L(11), 120, 1760), (L(11, 0.7), 380, 1760)])],
                   props=[meja_d], sfx=[("swoosh", L(11, 0.1))]))
    shots.append(S("ratna-a", L(12), "ruang_dosen", [(700, 1230, 1.3), (740, 1215, 1.42)],
                   [ratna("tegas", None), A("laras", LARAS, 380, 1760, "cemas", "kertas", T((-1, "BAB 1", "abu")))],
                   props=[meja_d]))
    shots.append(S("kesabaran", L(12, 0.48), "ruang_dosen", [(820, 1180, 1.75), (820, 1150, 1.95)],
                   [ratna("tegas", sabar([(L(12, 0.62), 100)], t0=L(12, 0.62)))], props=[meja_d]))
    shots.append(S("tanya-data", L(13), "ruang_dosen", [(600, 1250, 1.22), (630, 1240, 1.32)],
                   [ratna("tegas", sabar([(L(13), 100), (L(13, 0.55), 100), (L(13, 0.8), 70)])),
                    A("laras", LARAS, 380, 1760, [(L(13), "datar"), (L(13, 0.5), "cemas")], "kertas",
                      T((-1, "BAB 1", "abu")))], props=[meja_d]))
    shots.append(S("tanya-rujukan", L(14), "ruang_dosen", [(820, 1170, 1.8), (820, 1185, 2.0)],
                   [ratna([(L(14), "bicara"), (L(14, 0.5), "tegas")],
                          sabar([(L(14), 70), (L(14, 0.62), 70), (L(14, 0.85), 35)]))], props=[meja_d]))
    shots.append(S("tanya-judul", L(15), "ruang_dosen", [(620, 1260, 1.2), (640, 1230, 1.4)],
                   [ratna("marah", sabar([(L(15), 35), (L(15, 0.55), 35), (L(15, 0.8), 8)])),
                    A("laras", LARAS, 380, 1760, [(L(15), "cemas"), (L(15, 0.6), "kaget")], "kertas",
                      T((-1, "BAB 1", "abu")))], props=[meja_d], shake=[(L(15, 0.8), 10, 0.3)]))
    shots.append(S("minggu-depan", L(16), "ruang_dosen", [(820, 1160, 1.85), (820, 1160, 2.0)],
                   [ratna([(L(16), "datar"), (L(16, 0.5), "bicara"), (L(16, 0.8), "datar")], sabar([(L(16), 8)]))],
                   props=[meja_d]))
    shots.append(S("raka-masuk", L(17), "ruang_dosen", [(640, 1200, 1.15), (700, 1210, 1.2)],
                   [ratna("datar", sabar([(L(17), 8)])),
                    A("laras", LARAS, 380, 1760, "sedih", "turun", T((-1, "BAB 1", "abu")),
                      move=[(L(17), 380, 1760), (L(17, 0.45), 60, 1760)]),
                    A("raka", RAKA, 1260, 1740, "senyum", "kertas", T((-1, "BAB 4", "emas")),
                      move=[(L(17), 1300, 1740), (L(17, 0.4), 1000, 1740)])], props=[meja_d]))
    shots.append(S("penuh-lagi", L(17, 0.48), "ruang_dosen", [(820, 1180, 1.8), (820, 1160, 1.95)],
                   [ratna([(L(17, 0.48), "datar"), (L(17, 0.62), "senyum")],
                          sabar([(L(17, 0.48), 8), (L(17, 0.6), 8), (L(17, 0.85), 100)]))], props=[meja_d]))
    shots.append(S("kok-bisa", L(18), "lorong", [(850, 1220, 1.9), (850, 1260, 2.25)],
                   [A("laras", LARAS, 850, 1650, "kaget", "turun", T((-1, "BAB 1", "abu")))],
                   shake=[(L(18), 12, 0.4)], sfx=[("kaget", L(18))]))
    # ================================================================== 19-20. perpus
    meja_p = dict(art=("meja_panjang",), x=640, y=1620, s=0.72)
    shots.append(S("perpus", L(19), "perpus", [(800, 1180, 1.15), (900, 1200, 1.25)],
                   [A("raka", RAKA, 600, 1520, "senyum", "ketik", T((-1, "BAB 4", "emas"))),
                    A("laras", LARAS, 1250, 1740, [(L(19), "datar"), (L(19, 0.5), "bingung")], "dagu",
                      T((-1, "BAB 1", "abu")), move=[(L(19), 1420, 1760), (L(19, 0.55), 1180, 1740)])],
                   props=[meja_p]))
    shots.append(S("intip", L(19, 0.6), "perpus", [(750, 960, 1.0), (750, 960, 1.04)], blur=True,
                   ui=[dict(kind="dim", alpha=90, sfx=False),
                       dict(kind="laptop", screen=("kerangka",), s=0.85, y=880, push=0.03,
                            n=[(L(19, 0.6), 1), (L(19, 0.75), 2), (L(19, 0.9), 3)])]))
    shots.append(S("bukan-joki", L(20), "perpus", [(600, 1200, 1.7), (620, 1210, 1.85)],
                   [A("raka", RAKA, 600, 1520, [(L(20), "senyum"), (L(20, 0.4), "bicara")], "ketik",
                      T((-1, "BAB 4", "emas")))], props=[meja_p]))
    shots.append(S("siapin", L(20, 0.48), "perpus", [(750, 960, 1.0), (750, 960, 1.04)], blur=True,
                   ui=[dict(kind="dim", alpha=90, sfx=False),
                       dict(kind="laptop", screen=("rujukan",), s=0.85, y=880, push=0.03,
                            n=[(L(20, 0.48), 0), (L(20, 0.6), 1), (L(20, 0.72), 2), (L(20, 0.84), 3),
                               (L(20, 0.94), 4)])]))
    # ================================================================== 21-25. malam, pakai aplikasi
    meja_k = dict(art=("meja_kos",), x=640, y=1660, s=0.74)
    shots.append(S("kos", L(21), "kos", [(650, 1150, 1.1), (650, 1180, 1.25)],
                   [A("laras", LARAS, 640, 1530, [(L(21), "datar"), (L(21, 0.55), "senyum")], "hp",
                      T((-1, "BAB 1", "abu")))], props=[meja_k],
                   ui=[dict(kind="pill", text="MALAMNYA", t0=L(21, 0.05), t1=L(21, 0.6))]))
    judul = ("judul", ("UMKM & media sosial", (
        "Pengaruh konten Instagram terhadap penjualan UMKM kuliner",
        "Strategi pemasaran TikTok pada UMKM fesyen lokal",
        "Literasi digital pelaku UMKM dan omzet usaha"), 0))
    shots.append(S("app-judul", L(22), "kos", [(650, 960, 1.0), (650, 960, 1.04)], blur=True,
                   ui=[dict(kind="hp", screen=judul, rot=2, s=0.56, push=0.03,
                            n=[(L(22), 0), (L(22, 0.42), 1), (L(22, 0.56), 2), (L(22, 0.7), 3), (L(22, 0.88), 4)])],
                   sfx=[("type", L(22, 0.05 + 0.03 * i)) for i in range(8)]))
    kerangka = ("kerangka", ((("Bab 1  Pendahuluan", "Latar belakang, rumusan masalah, tujuan"),
                              ("Bab 2  Tinjauan Pustaka", "Teori, penelitian terdahulu, kerangka pikir"),
                              ("Bab 3  Metode", "Pendekatan, sampel, teknik analisis data"),
                              ("Bab 4  Hasil & Pembahasan", "Temuan dan diskusi"),
                              ("Bab 5  Penutup", "Kesimpulan dan saran")),))
    shots.append(S("app-kerangka", L(23), "kos", [(650, 960, 1.04), (650, 960, 1.0)], blur=True,
                   ui=[dict(kind="hp", screen=kerangka, rot=-2, s=0.56, push=0.03,
                            n=[(L(23), 0)] + [(L(23, 0.2 + 0.15 * i), i + 1) for i in range(5)])]))
    rujukan = ("rujukan", ((("Pengaruh media sosial terhadap kinerja pemasaran UMKM", "2023"),
                            ("Adopsi pemasaran digital pada usaha kecil di Indonesia", "2022"),
                            ("Konten visual dan keputusan pembelian konsumen muda", "2024")),))
    shots.append(S("app-rujukan", L(24), "kos", [(650, 960, 1.0), (650, 960, 1.04)], blur=True,
                   ui=[dict(kind="hp", screen=rujukan, rot=2, s=0.56, push=0.03,
                            n=[(L(24), 0), (L(24, 0.15), 1), (L(24, 0.32), 2), (L(24, 0.5), 3)])]))
    shots.append(S("nulis", L(25), "kos", [(640, 1150, 1.5), (640, 1150, 1.62)],
                   [A("laras", LARAS, 640, 1530, "tegas", "ketik", T((-1, "BAB 1", "abu")))], props=[meja_k]))
    shots.append(S("naik", L(25, 0.55), "kos", [(640, 1120, 1.75), (640, 1100, 1.9)],
                   [A("laras", LARAS, 640, 1530, [(L(25, 0.55), "tegas"), (L(25, 0.8), "senyum")], "ketik",
                      T((-1, "BAB 1", "abu"), (L(25, 0.68), "BAB 2", "emas"), (L(25, 0.86), "BAB 3", "emas"),
                        scale=1.1))], props=[meja_k],
                   ui=[dict(kind="pill", text="3 MINGGU KEMUDIAN", t0=L(25, 0.6), t1=L(26) - 0.05)]))
    # ================================================================== 26-29. bimbingan lagi
    shots.append(S("datang-lagi", L(26), "ruang_dosen", [(650, 1200, 1.15), (680, 1220, 1.25)],
                   [ratna("datar", sabar([(L(26), 100)])),
                    A("laras", LARAS, 380, 1760, "senyum", "kertas", T((-1, "BAB 3", "emas")),
                      move=[(L(26), 120, 1760), (L(26, 0.6), 380, 1760)])], props=[meja_d]))
    shots.append(S("tetap-penuh", L(27), "ruang_dosen", [(820, 1170, 1.8), (820, 1180, 1.95)],
                   [ratna([(L(27), "datar"), (L(27, 0.6), "senyum")], sabar([(L(27), 100)]))], props=[meja_d]))
    shots.append(S("acc", L(28), "ruang_dosen", [(620, 1240, 1.25), (640, 1230, 1.38)],
                   [ratna([(L(28), "bicara"), (L(28, 0.65), "senang")],
                          T((-1, "KESABARAN 100%", "emas"), (L(28, 0.72), "DOSEN SENANG", "hijau"), sfx=False)),
                    A("laras", LARAS, 380, 1760, [(L(28), "senyum"), (L(28, 0.7), "senang")], "kertas",
                      T((-1, "BAB 3", "emas")))], props=[meja_d],
                   ui=[dict(kind="stempel", text="ACC", t0=L(28, 0.62), x=800, y=1530)]))
    shots.append(S("siap-sempro", L(29), "lorong", [(850, 1200, 1.7), (850, 1180, 1.9)],
                   near() + [A("laras", LARAS, 850, 1650, [(L(29), "senyum"), (L(29, 0.5), "senang")],
                                [(L(29), "turun"), (L(29, 0.5), "angkat")],
                                T((-1, "BAB 3", "emas"), (L(29, 0.5), "SIAP SEMPRO", "teal"), scale=1.15),
                                hop=[(L(29, 0.5), L(29, 0.5) + 0.8)])],
                   ui=[dict(kind="flash", t0=L(29, 0.5), t1=L(29, 0.5) + 0.25)]))
    # ================================================================== 30. grup rame
    notif = ("notif", ("Skripsi Angkatan 22", (
        ("Sinta", "LARAS KOK CEPET BANGET??", (150, 80, 190)),
        ("Dimas", "pakai apa woy, bagi dong", (40, 140, 90)),
        ("Nisa", "ajarin dongg, aku masih bab 2", (200, 90, 60)),
        ("Raka", "akhirnya wkwk, gas sempro bareng", (40, 110, 200)))))
    shots.append(S("rame", L(30), "meja", [(650, 960, 1.05), (650, 960, 1.0)],
                   ui=[dict(kind="hp", screen=notif, rot=-3, s=0.56, push=0.03,
                            n=[(L(30), 0), (L(30, 0.12), 1), (L(30, 0.35), 2), (L(30, 0.58), 3), (L(30, 0.78), 4)])]))
    # ================================================================== 31-32. CTA
    shots.append(S("labelmu", L(31), "lorong", [(850, 960, 1.0), (850, 960, 1.06)], crowd(), blur=True,
                   ui=[dict(kind="dim", alpha=110, sfx=False),
                       dict(kind="tagbesar", keys=[(L(31), "LABELMU: ???", "emas"), (L(31, 0.62), "TULIS DI KOMEN", "teal")],
                            s=2.6, y=760)]))
    kata = ctx["cfg"].get("cta", {}).get("kata", "SKRIPSI")
    if ctx["kepo"]:
        cta_txt = ("Mau tau nama aplikasinya?", kata, "nanti aku kirim link-nya")
    else:
        cta_txt = ("Coba gratis di dosenku.biz.id", kata, "label kamu sekarang apa?")
    shots.append(S("cta", L(32), "lorong", [(850, 1290, 1.45), (850, 1300, 1.55)],
                   near("e2", "dimas") + [A("laras", LARAS, 850, 1700, "senyum", "hp",
                                             T((-1, "SIAP SEMPRO", "teal")))],
                   ui=[dict(kind="cta", text=cta_txt, t0=L(32, 0.05), y=300)]))
    return shots, E(32) + 2.2


def MOOD(L, E):
    return [(0, "ceria"), (L(10), "tegang"), (L(19), "bangkit"), (L(28), "menang")]
