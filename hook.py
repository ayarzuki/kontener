"""Cek hook generik untuk SEMUA style (panduan lengkap: HOOK.md).

build.py memanggil `laporan(cfg)` setiap render/preview dan mencetak "Cek hook". Bisa juga dijalankan sendiri:

  python hook.py konten\\progres-angkatan.json     # satu konten
  python hook.py konten\\*.json                    # audit semua konten (ringkasan di akhir)

Yang dicek (otomatis, tidak memblokir render):
  1. Hook mulai <= 0,5 dtk (suara atau teks layar).
  2. Teks hook terlihat di layar sejak awal (banyak orang menonton tanpa suara).
  3. Pendek: <= 95 huruf dan <= 6 dtk diucapkan.
  4. Menyapa penonton: "kamu/-mu", "aku/-ku" (pengakuan), atau "POV".
  5. Pancingan penasaran (minimal 2): pertanyaan, angka, kontras (tapi/padahal/kok/cuma ...), taruhan
     (sidang/revisi/besok/habis/anjlok ...).
  6. Tanpa basa-basi atau pengumuman ("halo", "di video ini", "ini 5 fakta", "temani aku" ...).
  7. Belum menyebut merek (Dosenku muncul setelah penonton peduli, bukan di detik pertama).
Yang tidak bisa dicek mesin (taruhan <= 10 dtk, visual frame pertama, janji ditepati) ada di daftar HOOK.md.
"""
import glob
import json
import re
import sys
from pathlib import Path

HOOK_WINDOW = 3.0  # suara/teks yang MULAI sebelum detik ini dianggap bagian hook (aturan 3 detik)
AUTO_CAPTION = {"style-03", "style-06", "style-07", "style-08", "style-09"}  # subtitle otomatis dari voiceover
MEREK = ("dosenku", "dosenku.biz.id")

SAPA = re.compile(r"(?<![\w-])(kamu|kau|lo|lu|aku|gue|gw|pov)(?![\w-])|\b\w{2,}(mu|ku)\b", re.I)  # "LO-FI" bukan sapaan
# kata biasa yang kebetulan berakhiran -mu/-ku (bukan "punyamu/punyaku")
SAPA_PALSU = {"ilmu", "temu", "bertemu", "jamu", "tamu", "semu", "jemu", "buku", "kuku", "saku", "suku", "paku",
              "baku", "kaku", "laku", "liku", "siku", "beku", "peku", "ragamu"}
ANGKA = re.compile(r"\d|\b(satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh|sebelas|\w+belas|\w*puluh|"
                   r"\w*ratus|ribu|juta|miliar|triliun|persen|separuh|setengah|semua orang)\b", re.I)
TARUHAN = re.compile(r"\b(besok|deadline|h-\d+|sidang|sempro|revisi|ditolak|telat|terakhir|gagal|habis|kosong|"
                     r"tanggal tua|anjlok|rugi|hilang|fiktif|penguji|bimbingan|drop ?out|nganggur|bangkrut)\b", re.I)
KONTRAS = re.compile(r"\b(tapi|padahal|ternyata|kok|cuma|hanya|bukan|malah|justru|kalau|bagaimana kalau|"
                     r"apa yang terjadi|kenapa|gimana|beda|sama|pernah|jangan|stop|salah|fiktif|bohong|rahasia)\b",
                     re.I)
BASA_BASI = re.compile(r"^\s*(halo|hai|hi|hey|assalamu|selamat (pagi|siang|sore|malam)|hari ini|di video ini|"
                       r"video ini|kali ini|oke|ok\b|jadi\b|nah\b|yuk|guys|gaes|welcome|perkenalkan|temani aku|"
                       r"temenin aku|langsung aja|sebelum mulai)", re.I)
PENGUMUMAN = re.compile(r"\b(ini (\d+|\w+) (fakta|tips|cara|hal|alasan))\b|\bdi video ini\b|\bakan (aku|kita) bahas\b",
                        re.I)


def _clean(t):
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", str(t or ""))).strip()


def _suku(t):
    return len(re.findall(r"[aiueo]+", _clean(t).lower())) + 2 * len(re.findall(r"\d", t or ""))


def bagian(cfg):
    """(spoken, screen, auto_caption). spoken = [(t0, teks), ...] kalimat suara/dialog berurutan;
    screen = [(t0, teks), ...] teks hook di layar (judul, POV, headline)."""
    st = cfg.get("style", "style-01")
    src = [v for v in (cfg.get("voiceover") or []) if _clean(v.get("text"))] or \
        [v for v in (cfg.get("lines") or []) if _clean(v.get("text"))]
    spoken = sorted((float(v.get("t0", 0)), _clean(v["text"])) for v in src)
    screen = []
    h = cfg.get("hook")
    if isinstance(h, dict):
        if st == "style-01":
            parts = [h.get(k) for k in ("title", "headline", "pill") if h.get(k)]
            screen.append((0.0, _clean(" ".join(parts))))
        elif h.get("text"):
            screen.append((float(h.get("t0", 0)), _clean(h["text"])))
    for k in ("headline", "pov"):
        v = cfg.get(k)
        if isinstance(v, dict) and v.get("text"):
            screen.append((float(v.get("t0", 0)), _clean(v["text"])))
    if st == "style-04":
        caps = cfg.get("captions") or []
        if caps and isinstance(caps, list):
            screen.append((float(caps[0].get("t0", 0)), _clean(" ".join(caps[0].get("lines", [])))))
        tt = cfg.get("title")
        if isinstance(tt, dict):
            screen.append((0.0, _clean(" ".join(str(tt.get(k, "")) for k in ("line1", "line2")))))
    auto = st in AUTO_CAPTION or (st in ("style-02", "style-05") and bool(cfg.get("captions", st == "style-02")))
    return spoken, screen, auto


def cek(cfg):
    """Daftar (ok, pesan). Dipakai laporan() & audit."""
    spoken, screen, auto = bagian(cfg)
    hooks = [(t, x) for t, x in spoken + screen if t <= HOOK_WINDOW and x]
    first = spoken[0] if spoken and spoken[0][0] <= HOOK_WINDOW else None
    res = []

    def r(ok, msg):
        res.append((bool(ok), msg))

    if not hooks:
        r(False, f"tidak ada suara/teks dalam {HOOK_WINDOW:.1f} dtk pertama: isi hook di detik 0")
        return res
    t_first = min(t for t, _ in hooks)
    r(t_first <= 0.5, f"hook mulai di detik {t_first:.2f} (target <= 0.5)")
    on_screen = any(t <= 0.5 for t, _ in screen) or (auto and first is not None and first[0] <= 0.5)
    r(on_screen, "teks hook terlihat di layar sejak awal (banyak yang menonton tanpa suara)")
    utama = first[1] if first else max((x for t, x in screen if t <= HOOK_WINDOW), key=len)
    dtk = _suku(utama) / 5.0
    r(len(utama) <= 95 and dtk <= 6.0,
      f"pendek: {len(utama)} huruf, ±{dtk:.1f} dtk diucapkan (target <= 95 huruf, <= 6 dtk)")
    semua = " ".join(x for _, x in hooks)
    sapa = [m.group(0) for m in SAPA.finditer(semua) if m.group(0).lower() not in SAPA_PALSU]
    r(bool(sapa), "menyapa penonton (" + (", ".join(dict.fromkeys(s.lower() for s in sapa)) if sapa else
                                           "belum ada 'kamu/-mu', 'aku/-ku', atau 'POV'") + ")")
    pancing = [n for n, ok in (("pertanyaan", "?" in semua), ("angka", ANGKA.search(semua)),
                               ("kontras", KONTRAS.search(semua)), ("taruhan", TARUHAN.search(semua))) if ok]
    r(len(pancing) >= 2, "pancingan penasaran: " + (", ".join(pancing) or "tidak ada") +
      " (target >= 2 dari pertanyaan/angka/kontras/taruhan)")
    basa = [x for _, x in hooks if BASA_BASI.search(x)] + [x for _, x in hooks if PENGUMUMAN.search(x)]
    r(not basa, "tanpa basa-basi/pengumuman di awal" + (f" (ganti: \"{basa[0][:40]}…\")" if basa else ""))
    r(not any(m in semua.lower() for m in MEREK), "belum menyebut merek di hook (Dosenku muncul setelah penonton peduli)")
    return res


def laporan(cfg):
    """Baris siap cetak untuk build.py."""
    return [("[OK] " if ok else "[!!] ") + msg for ok, msg in cek(cfg)]


def _main(paths):
    files = sorted({p for a in paths for p in (glob.glob(a) or [a])})
    rows = []
    for p in files:
        if Path(p).name.startswith("_"):
            continue
        cfg = json.loads(Path(p).read_text(encoding="utf-8"))
        res = cek(cfg)
        spoken, screen, _ = bagian(cfg)
        teks = " / ".join(x for t, x in sorted(spoken + screen) if t <= HOOK_WINDOW)
        print(f"\n{Path(p).stem}  ({cfg.get('style', 'style-01')})\n  hook 0-3 dtk: {teks}")
        for ok, msg in res:
            print(("  [OK] " if ok else "  [!!] ") + msg)
        rows.append((Path(p).stem, sum(ok for ok, _ in res), len(res)))
    if len(rows) > 1:
        print("\nRingkasan skor hook:")
        for n, s, t in sorted(rows, key=lambda x: x[1]):
            print(f"  {s}/{t}  {n}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    _main(sys.argv[1:])
