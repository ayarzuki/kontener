"""Cerita fiksi: "Apa yang terjadi kalau kamu bisa lihat peran semua orang saat ada yang dirundung?"

Konteks nyata (disebut singkat, tanpa nama/sekolah/adegan): siswi 17 tahun di Kota Malang meninggal 25 Nov 2026,
diduga dirundung teman sebaya (CNN Indonesia, 29 Nov 2026). Cerita Kevin & Bima FIKSI, latar kampus.

Label = peran dalam perundungan (Salmivalli dkk.): CUMA BERCANDA -> PELAKU, IKUT KETAWA, PENONTON, SENDIRIAN.
Laras (kamu) ternyata berlabel PENONTON; setelah tahu data riset (85% ada penonton; 57% berhenti dalam 10 dtk
kalau ada yang membela), dia duduk di sebelah Bima -> PEMBELA, penonton lain ikut berubah, lalu lapor ke satgas.
Penutup: kanal lapor resmi (SAPA 129, satgas sekolah/kampus) + ajakan komen PEMBELA. Tanpa promosi produk.

Indeks kalimat = urutan `voiceover` di konten/peran-perundungan.json.
"""

TEAL = (15, 118, 110)


def build(ctx):
    L, E, look = ctx["L"], ctx["E"], ctx["look"]

    # ------------------------------------------------------------------ tokoh (fiksi)
    LARAS = look(rambut="hijab", hijab=(214, 128, 142), baju=(250, 244, 232), jaket=(236, 176, 64), nama="LARAS",
                 kulit=1)
    BIMA = look(rambut="pendek", baju=(132, 140, 156), nama="BIMA", kulit=1, warna_rambut=(40, 30, 24))
    KEVIN = look(rambut="rapi", baju=(225, 225, 230), jaket=(52, 56, 70), nama="KEVIN", kulit=0)
    K1 = look(rambut="keriting", baju=(200, 90, 80), kulit=3)          # ikut ketawa
    K2 = look(rambut="poni", baju=(230, 170, 70), kulit=1, warna_rambut=(50, 36, 30))  # ikut ketawa
    P1 = look(rambut="sanggul", baju=(120, 170, 200), kulit=2)         # penonton
    P2 = look(rambut="hijab", hijab=(90, 130, 190), baju=(240, 240, 240), jaket=(120, 120, 130), kulit=0)
    P3 = look(rambut="rapi", baju=(110, 160, 110), kacamata=True, kulit=3)
    RATNA = look(rambut="hijab", hijab=(120, 40, 62), baju=(240, 236, 228), jaket=(66, 64, 88), kacamata=True,
                 kulit=1)

    def A(id_, lk, x, y, face="datar", pose="turun", tag=None, **kw):
        d = dict(id=id_, lk=lk, x=x, y=y, face=face, pose=pose, **kw)
        if tag:
            d["tag"] = tag
        return d

    def T(*keys, **kw):
        """Kunci label: "TEKS", (teks, tier), atau (t, teks, tier[, bunyi]). Tanpa waktu = sejak awal shot."""
        out = []
        for key in keys:
            if not isinstance(key, tuple):
                key = (-1, key)
            elif isinstance(key[0], str):
                key = (-1,) + key
            out.append(key)
        return dict(keys=out, **kw)

    def S(name, t0, set_, cam, actors=(), props=(), ui=(), **kw):
        return dict(name=name, t0=t0, set=set_, cam=list(cam), actors=list(actors), props=list(props), ui=list(ui),
                    **kw)

    def pill(text, t0, t1=None, y=230, col=(24, 26, 34), sfx=True):
        d = dict(kind="pill", text=text, t0=t0, y=y, col=col)
        if not sfx:
            d["sfx"] = False
        if t1 is not None:
            d["t1"] = t1
        return d

    # label peran (tier) — dipakai berulang supaya konsisten
    BERCANDA = ("CUMA BERCANDA", "emas")
    PELAKU = ("PELAKU", "merah")
    KETAWA = ("IKUT KETAWA", "merah")
    NONTON = ("PENONTON", "abu")
    SENDIRI = ("SENDIRIAN", "abu")
    BELA = ("PEMBELA", "teal")
    TEMAN = ("PUNYA TEMAN", "hijau")
    DIAM = ("DIAM", "abu")
    SENDIRI40 = ("40 HARI SENDIRIAN", "abu")
    # bunyi saat label berganti: tanpa "wah-wah" lucu di topik ini
    POP, DING, HIT = ("pop",), ("ding",), ("hit",)

    def k(lab, t=-1, *extra):
        return (t,) + lab + extra

    def near(scale=1.0, **over):
        """Kerumunan dekat Laras (shot close-up/medium) dengan label peran masing-masing."""
        rows = [("k1", K1, 640, 1290, KETAWA, "senang", "turun"),
                ("kevin", KEVIN, 1050, 1280, BERCANDA, "senang", "hp"),
                ("bima", BIMA, 560, 1430, SENDIRI, "sedih", "turun"),
                ("p1", P1, 1150, 1420, NONTON, "datar", "hp")]
        out = []
        for i, lk, x, y, lab, f, po in rows:
            lab = over.get(i, lab)
            out.append(A(i, lk, x, y, f, po, T(k(lab), scale=scale)))
        return out

    def barisan(labels=None, t_pop=None, faces=None):
        """Barisan mahasiswa berlabel untuk shot geser (pan) di lorong."""
        rows = [("k1", K1, KETAWA, "senang", "turun"), ("kevin", KEVIN, BERCANDA, "senang", "hp"),
                ("k2", K2, KETAWA, "senang", "hp"), ("bima", BIMA, SENDIRI, "sedih", "turun"),
                ("p1", P1, NONTON, "datar", "hp"), ("p2", P2, NONTON, "datar", "turun"),
                ("p3", P3, NONTON, "datar", "lipat")]
        out = []
        for j, (i, lk, lab, f, po) in enumerate(rows):
            if labels and i in labels:
                lab = labels[i]
            if faces and i in faces:
                f = faces[i]
            tg = T(k(lab)) if t_pop is None else T(k(lab, t_pop + 0.16 * j))
            out.append(A(i, lk, 130 + 240 * j, 1420 + (30 if j % 2 else 0), f, po, tg))
        return out

    shots = []
    # ================================================================== 0. HOOK
    shots.append(S("hook", 0.0, "lorong", [(850, 1330, 1.6), (850, 1340, 1.72)],
                   near(scale=1.3) + [A("laras", LARAS, 850, 1650, "kaget", "turun")]))
    shots.append(S("hook-label", L(0, 0.5), "lorong", [(580, 1235, 1.65), (1120, 1235, 1.65)], barisan()))
    # ================================================================== 1. konteks nyata (hormat, tanpa adegan)
    shots.append(S("berita", L(1), "lorong", [(850, 1100, 1.0), (850, 1120, 1.08)],
                   ui=[dict(kind="dim", alpha=165, sfx=False),
                       dict(kind="tagbesar", keys=[(L(1, 0.05), "MALANG BERDUKA", "abu")], y=640, s=1.5, sfx=False),
                       pill("Sumber: CNN Indonesia, 29 Nov 2026", L(1, 0.1), y=1700, sfx=False)]))
    shots.append(S("berita-2", L(1, 0.5), "lorong", [(1000, 1050, 1.25), (1000, 1060, 1.33)],
                   ui=[dict(kind="dim", alpha=165, sfx=False),
                       dict(kind="tagbesar", keys=[(-1, "SISWI 17 TAHUN", "abu")], y=640, s=1.4, sfx=False),
                       pill("25 Nov 2026 • diduga dirundung", L(1, 0.52), y=760, sfx=False),
                       pill("Sumber: CNN Indonesia, 29 Nov 2026", -1, y=1700, sfx=False)]))
    # ================================================================== 2. dimulai dari candaan
    shots.append(S("candaan", L(2), "lorong", [(1050, 1220, 1.7), (1050, 1235, 1.85)],
                   [A("kevin", KEVIN, 1050, 1650, [(L(2), "senang"), (L(2, 0.3), "bicara")], "tunjuk",
                      T((L(2, 0.35),) + BERCANDA, scale=1.15, sfx=True))]))
    shots.append(S("yang-diam", L(2, 0.55), "lorong", [(760, 1180, 1.3), (900, 1190, 1.38)],
                   [A("p1", P1, 600, 1330, "datar", "hp", T(DIAM)),
                    A("p2", P2, 900, 1300, "datar", "turun", T(DIAM)),
                    A("p3", P3, 1200, 1340, "datar", "lipat", T(DIAM))]))
    # ================================================================== 3. masuk kampus (fiksi dimulai)
    shots.append(S("masuk", L(3), "lorong", [(700, 1100, 1.05), (900, 1150, 1.12)],
                   barisan(t_pop=L(3, 0.55)) + [
                       A("laras", LARAS, 300, 1720, "datar", "turun",
                         move=[(L(3), 260, 1720), (L(3, 0.5), 820, 1700)])],
                   ui=[pill("CERITA FIKSI • SENIN, 07.30", L(3, 0.04), L(3, 0.6))]))
    shots.append(S("label-semua", L(3, 0.66), "lorong", [(1120, 1210, 1.5), (580, 1235, 1.65)], barisan()))
    # ================================================================== 4. Kevin
    shots.append(S("kevin", L(4), "lorong", [(1050, 1210, 1.8), (1050, 1190, 1.95)],
                   [A("kevin", KEVIN, 1050, 1650, [(L(4), "senyum"), (L(4, 0.5), "senang")], "hp",
                      T((L(4, 0.5),) + BERCANDA, scale=1.15, sfx=True)),
                    A("k1", K1, 1330, 1340, "senang", "turun", T(k(KETAWA)))]))
    # ================================================================== 5. Bima
    shots.append(S("bima", L(5), "lorong", [(560, 1260, 1.6), (560, 1250, 1.75)],
                   [A("bima", BIMA, 560, 1640, "sedih", "lipat")]))
    shots.append(S("bima-label", L(5, 0.55), "lorong", [(560, 1200, 1.9), (560, 1190, 2.05)],
                   [A("bima", BIMA, 560, 1640, "sedih", "lipat",
                      T((L(5, 0.62), "40 HARI SENDIRIAN", "abu"), scale=1.12, sfx=True))]))
    # ================================================================== 6-7. direkam, dikirim ke grup
    shots.append(S("rekam", L(6), "lorong", [(800, 1230, 1.45), (840, 1240, 1.55)],
                   [A("bima", BIMA, 560, 1640, "sedih", "lipat", T(SENDIRI40)),
                    A("kevin", KEVIN, 1080, 1660, [(L(6), "santai"), (L(6, 0.5), "senang")], "hp",
                      T(k(BERCANDA)))]))
    chat = ("chat", ("Grup Kelas B", (
        ("Kevin", "liat nih si Bima wkwk [video]", (200, 60, 60)),
        ("Dio", "wkwkwk parah", (200, 90, 80)),
        ("Nia", "wkwk kasian tapi lucu", (200, 140, 40)),
        ("Rio", "wkwkwkwk", (90, 110, 180)))))
    shots.append(S("grup", L(6, 0.55), "meja", [(650, 960, 1.0), (650, 960, 1.05)],
                   ui=[dict(kind="hp", screen=chat, rot=-3, s=0.56, push=0.03,
                            n=[(L(6, 0.55), 0), (L(6, 0.75), 1)])]))
    shots.append(S("grup-dekat", L(7), "meja", [(600, 900, 1.15), (620, 880, 1.22)],
                   ui=[dict(kind="hp", screen=chat, rot=2, s=0.6, push=0.03, enter=False, y=1030,
                            n=[(L(7), 1), (L(7, 0.3), 2)]),
                       dict(kind="tagbesar", keys=[(L(7, 0.08), "DIBACA 37", "abu"), (L(7, 0.42), "TERTAWA 12", "merah")],
                            y=150, s=1.2)]))
    shots.append(S("grup-sepi", L(7, 0.52), "meja", [(680, 920, 1.25), (700, 900, 1.32)],
                   ui=[dict(kind="hp", screen=chat, rot=-2, s=0.62, push=0.04, enter=False, y=1040,
                            n=[(L(7, 0.52), 2), (L(7, 0.56), 3), (L(7, 0.66), 4)]),
                       dict(kind="tagbesar", keys=[(L(7, 0.52), "TERTAWA 12", "merah"),
                                                   (L(7, 0.74), "BILANG BERHENTI: 0", "merah")], y=150, s=1.2)]))
    # ================================================================== 8. label berubah
    shots.append(S("ikut-ketawa", L(8), "lorong", [(700, 1230, 1.55), (760, 1240, 1.65)],
                   [A("k1", K1, 560, 1600, "senang", "turun", T(("TEMAN", "abu"), (L(8, 0.3),) + KETAWA + POP)),
                    A("k2", K2, 900, 1620, "senang", "hp", T(("TEMAN", "abu"), (L(8, 0.36),) + KETAWA + POP))]))
    shots.append(S("penonton", L(8, 0.55), "lorong", [(850, 1200, 1.3), (900, 1210, 1.38)],
                   [A("p1", P1, 560, 1330, "datar", "hp", T(DIAM, (L(8, 0.68),) + NONTON + POP)),
                    A("p2", P2, 880, 1300, "datar", "turun", T(DIAM, (L(8, 0.74),) + NONTON + POP)),
                    A("p3", P3, 1200, 1340, "datar", "lipat", T(DIAM, (L(8, 0.8),) + NONTON + POP))]))
    # ================================================================== 9-10. label sendiri
    shots.append(S("lihat-atas", L(9), "lorong", [(850, 1300, 1.8), (850, 1150, 1.8)],
                   [A("laras", LARAS, 850, 1650, [(L(9), "datar"), (L(9, 0.5), "bingung")], "turun")]))
    shots.append(S("penonton-laras", L(10), "lorong", [(850, 1235, 2.0), (850, 1250, 2.12)],
                   [A("laras", LARAS, 850, 1650, [(L(10), "kaget"), (L(10, 0.6), "sedih")], "turun",
                      T((L(10),) + NONTON, scale=1.18, sfx=True))],
                   shake=[(L(10), 14, 0.35)]))
    # ================================================================== 11-12. data riset
    semua_nonton = {i: NONTON for i in ("k1", "kevin", "k2", "p1", "p2", "p3")}
    semua_nonton["bima"] = SENDIRI
    tenang = {"kevin": "datar", "k1": "datar", "k2": "datar"}
    shots.append(S("riset-85", L(11), "lorong", [(850, 1000, 1.0), (850, 1040, 1.06)],
                   barisan(labels=semua_nonton, faces=tenang) +
                   [A("laras", LARAS, 850, 1700, "sedih", "turun", T(k(NONTON)))]))
    shots.append(S("riset-85b", L(11, 0.48), "lorong", [(580, 1235, 1.5), (1120, 1235, 1.5)],
                   barisan(labels=semua_nonton, faces=tenang),
                   ui=[dict(kind="tagbesar", keys=[(L(11, 0.5), "85% ADA PENONTON", "abu")], y=230, s=1.45),
                       pill("Craig & Pepler, 1997", L(11, 0.56), y=345)]))
    shots.append(S("riset-10", L(12), "lorong", [(850, 1200, 1.4), (850, 1190, 1.5)],
                   near(kevin=NONTON, k1=NONTON) + [A("laras", LARAS, 850, 1650, "bingung", "turun", T(k(NONTON)))],
                   ui=[dict(kind="dim", alpha=70, sfx=False),
                       dict(kind="tagbesar", keys=[(L(12, 0.15), "1 ORANG MEMBELA", "teal")], y=360, s=1.3)]))
    shots.append(S("riset-10b", L(12, 0.5), "lorong", [(850, 1230, 1.85), (850, 1215, 2.0)],
                   [A("laras", LARAS, 850, 1650, [(L(12, 0.5), "bingung"), (L(12, 0.75), "tegas")], "turun",
                      T(k(NONTON)))],
                   ui=[dict(kind="dim", alpha=70, sfx=False),
                       dict(kind="tagbesar", keys=[(L(12, 0.55), "57% BERHENTI < 10 DTK", "teal")], y=330, s=1.3),
                       pill("Hawkins, Pepler & Craig, 2001", L(12, 0.6), y=450)]))
    # ================================================================== 13-14. besoknya: kamu tidak diam
    shots.append(S("mulai-lagi", L(13), "lorong", [(900, 1230, 1.5), (940, 1240, 1.6)],
                   [A("bima", BIMA, 620, 1640, "cemas", "lipat", T(SENDIRI40)),
                    A("kevin", KEVIN, 1120, 1660, "senang", "hp", T(k(BERCANDA)))],
                   ui=[pill("BESOKNYA", L(13, 0.04), L(14))]))
    shots.append(S("duduk", L(14), "lorong", [(700, 1240, 1.5), (720, 1230, 1.62)],
                   [A("bima", BIMA, 560, 1640, [(L(14), "cemas"), (L(14, 0.75), "bingung")], "lipat",
                      T(SENDIRI40)),
                    A("laras", LARAS, 1300, 1660, "tegas", "turun",
                      T(k(NONTON), (L(14, 0.7),) + BELA + DING),
                      move=[(L(14), 1300, 1660), (L(14, 0.6), 850, 1650)])]))
    # ================================================================== 15. bukan bercanda
    shots.append(S("bercanda-doang", L(15), "lorong", [(1080, 1210, 1.8), (1080, 1220, 1.95)],
                   [A("kevin", KEVIN, 1080, 1650, [(L(15), "santai"), (L(15, 0.15), "bicara")], "turun",
                      T(k(BERCANDA), scale=1.1))]))
    shots.append(S("bukan-bercanda", L(15, 0.36), "lorong", [(850, 1220, 1.85), (850, 1230, 2.0)],
                   [A("laras", LARAS, 850, 1650, [(L(15, 0.36), "tegas"), (L(15, 0.5), "bicara")], "tunjuk",
                      T(k(BELA), scale=1.1))]))
    shots.append(S("pelaku", L(15, 0.8), "lorong", [(1080, 1200, 1.95), (1080, 1190, 2.1)],
                   [A("kevin", KEVIN, 1080, 1650, [(L(15, 0.8), "kaget"), (L(15, 0.95), "cemas")], "turun",
                      T(k(BERCANDA), (L(15, 0.86),) + PELAKU + HIT, scale=1.15))],
                   shake=[(L(15, 0.86), 12, 0.3)]))
    # ================================================================== 16. penonton -> pembela
    flip = (("p3", P3, NONTON, BELA, "tegas", "lipat"), ("p2", P2, NONTON, BELA, "tegas", "turun"),
            ("bima", BIMA, SENDIRI40, TEMAN, "senyum", "turun"), ("laras", LARAS, BELA, None, "senyum", "turun"),
            ("p1", P1, NONTON, BELA, "tegas", "hp"), ("k2", K2, KETAWA, NONTON, "cemas", "hp"),
            ("kevin", KEVIN, PELAKU, None, "cemas", "turun"))
    shots.append(S("satu-per-satu", L(16), "lorong", [(580, 1235, 1.65), (1120, 1235, 1.65)],
                   [A(i, lk, 130 + 240 * j, 1420 + (30 if j % 2 else 0), f, po,
                      T(k(lab0)) if lab1 is None else T(k(lab0), (L(16, 0.1 + 0.12 * j),) + lab1 + DING))
                    for j, (i, lk, lab0, lab1, f, po) in enumerate(flip)]))
    shots.append(S("punya-teman", L(16, 0.72), "lorong", [(700, 1230, 1.7), (700, 1220, 1.85)],
                   [A("bima", BIMA, 560, 1640, [(L(16, 0.72), "senyum"), (L(16, 0.85), "senang")], "turun",
                      T(k(TEMAN), scale=1.1)),
                    A("laras", LARAS, 860, 1650, "senyum", "turun", T(k(BELA)))]))
    # ================================================================== 17. lapor bareng
    meja_d = dict(art=("meja_dosen", "Satgas"), x=820, y=1600, s=0.62)
    shots.append(S("lapor", L(17), "ruang_dosen", [(650, 1200, 1.15), (690, 1215, 1.24)],
                   [A("ratna", RATNA, 820, 1490, [(L(17), "datar"), (L(17, 0.5), "senyum")], "turun",
                      T(("SATGAS KAMPUS", "teal"))),
                    A("laras", LARAS, 300, 1760, "tegas", "kertas", T(k(BELA)),
                      move=[(L(17), 100, 1760), (L(17, 0.6), 340, 1760)]),
                    A("bima", BIMA, 560, 1780, "senyum", "turun", T(k(TEMAN)),
                      move=[(L(17), 300, 1780), (L(17, 0.6), 580, 1780)])],
                   props=[meja_d], ui=[pill("SORENYA", L(17, 0.04), L(17, 0.5))], sfx=[("swoosh", L(17, 0.1))]))
    shots.append(S("diterima", L(17, 0.55), "ruang_dosen", [(820, 1180, 1.75), (820, 1165, 1.9)],
                   [A("ratna", RATNA, 820, 1490, [(L(17, 0.55), "senyum"), (L(17, 0.7), "tegas")], "kertas",
                      T(("SATGAS KAMPUS", "teal")))], props=[meja_d],
                   ui=[dict(kind="stempel", text="DITERIMA", col=TEAL, t0=L(17, 0.68), x=600, y=1560)]))
    # ================================================================== 18. kanal lapor resmi
    shots.append(S("kanal", L(18), "lorong", [(850, 1100, 1.05), (850, 1120, 1.12)],
                   [A("laras", LARAS, 700, 1650, "tegas", "hp", T(k(BELA))),
                    A("bima", BIMA, 1000, 1660, "senyum", "turun", T(k(TEMAN)))],
                   ui=[dict(kind="dim", alpha=60, sfx=False),
                       dict(kind="tagbesar", keys=[(L(18, 0.08), "JANGAN DIAM", "merah")], y=330, s=1.4)]))
    shots.append(S("sapa", L(18, 0.42), "lorong", [(850, 1000, 1.0), (850, 1010, 1.05)], blur=True,
                   ui=[dict(kind="dim", alpha=120, sfx=False),
                       dict(kind="tagbesar", keys=[(L(18, 0.45), "SAPA 129", "teal")], y=560, s=1.7),
                       pill("Telepon 129 • WhatsApp 08111-129-129", L(18, 0.52), y=700, col=TEAL),
                       pill("atau satgas sekolah & kampus", L(18, 0.7), y=800)]))
    # ================================================================== 19. CTA
    shots.append(S("cta", L(19), "lorong", [(850, 1300, 1.4), (850, 1305, 1.48)],
                   [A("laras", LARAS, 660, 1700, "senyum", "turun", T(k(BELA), scale=0.95)),
                    A("bima", BIMA, 1040, 1700, "senang", "turun", T(k(TEMAN), scale=0.95))],
                   ui=[dict(kind="cta", text=("Kamu pilih jadi apa?", ctx["cfg"]["cta"].get("kata", "PEMBELA"),
                                              "tulis di komen"), t0=L(19, 0.05), y=290)]))
    # label besar (tagbesar) muncul tepat di kunci pertamanya (bunyi pop ikut di waktu itu)
    for sh in shots:
        for e in sh["ui"]:
            if e["kind"] == "tagbesar" and "t0" not in e and e["keys"][0][0] >= 0:
                e["t0"] = max(sh["t0"], e["keys"][0][0])
    return shots, E(19) + 2.4


def MOOD(L, E):
    # hook tegang -> berita: duka (tanpa drum) -> cerita: tegang -> kamu bertindak: bangkit (tanpa pesta "menang")
    return [(0, "tegang"), (L(1), "duka"), (L(3), "tegang"), (L(14, 0.6), "bangkit")]
