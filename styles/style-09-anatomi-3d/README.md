# Style 09 — Anatomi 3D (Diorama Low-Poly & Cutaway)

Style video vertikal (1080×1920, 30 fps) yang lahir langsung dari bedah perbandingan **video viral vs tidak viral** di folder `video_sample/`.

## Pelajaran dari `video_sample/` (Viral vs Tidak Viral)

| Aspek | Viral (`Anatomi Benda`: Tambak Udang & Rumah Apung) | Tidak Viral (Kopi Tertukar & Bersin Ditahan) |
|---|---|---|
| **Hook 0–3 dtk** | Simulasi orang ke-2 langsung aksi: *"Kalau **kamu** gali tanah di bawah rumahmu..."* / *"...400.000 bayi udang"* | Orang ke-3 pasif (*"Tiap pagi, Laras..."*) atau klise/basa-basi (*"Pernah kepikiran nggak..."*) |
| **Struktur cerita** | **Rantai sebab-akibat "TAPI... JADI KAMU..."**: setiap solusi memicu masalah baru pada objek yang sama sampai klimaks | Daftar textbook (*"AKIBAT 1, 2, 3"*) atau melodrama lambat yang baru masuk konflik di detik ke-28 |
| **Visual & kamera** | Diorama **3D low-poly cerah + potongan melintang (cutaway)** bawah tanah & interior; kamera terus ganti sudut (isometrik → cutaway → close-up → orbit) | 2D kaku berulang, atau **71% durasi** menatap 1 diagram gelap yang hampir diam (detik 0:04–0:37) |
| **Baca tanpa suara** | Label penunjuk putih + titik jangkar, stempel dampak berwarna (`TENGGELAM`, `NGAPUNG!`, `PUTUS!`), kartu sumber, subtitle kotak gelap + **sorotan kuning per kata aktif** | Tanpa callout fungsional, warna monoton |
| **Audio** | Musik ringan + **foley fisik yang renyah** (gali, cipratan, benturan, pompa, ding) | Musik datar atau efek minimal |
| **Penutup (CTA)** | Kemenangan (`SELAMAT!`) + pertanyaan ringan yang gampang dijawab di komentar (*"Habis ini mau kita bongkar apa lagi?"*) | Pesan moral datar (*"Oh, jadi gini"*) — tidak ada alasan untuk berkomentar |

## Cara kerja `style-09`

- **`diorama3d.py`** — Mesin 3D low-poly + cutaway murni NumPy + OpenCV (tanpa butuh GPU/`moderngl` atau `scipy`). Mendukung kamera 3D ber-keyframe, pencahayaan pastel cerah, bayangan kontak, potongan tanah berlapis (`soil_cutaway`), ruangan terbuka (`hollow_box`), tokoh miniatur 3D, cincin gelombang/scan, dan stiker teks 3D (`add_decal`).
- **`style.py`** — `Renderer(cfg)` dengan pil seri kanan atas, callout putih berjangkar 3D, stempel dampak beroutline, kartu bukti, meteran vertikal animasi, subtitle karaoke kotak gelap + sorotan kuning, dan `cek_viral()`.
- **`music.py`** — Generator audio 100% pure-NumPy: bed kalimba/Rhodes/groove yang ikut `MOOD` + foley fisik (`block`, `crash`, `crumble`, `clank`, `snap`, `ding`, `scan`, `quake`, `whoosh`, `fanfare`). Menulis stem terpisah `bed.wav` & `sfx.wav` untuk ducking otomatis di `voice.py`.
- **`cerita/<nama>.py`** — Berisi `build(ctx) -> (shots, durasi)` dan `MOOD(L, E)`.

## Perintah

```powershell
python hook.py konten\anatomi-skripsi.json                # cek 7 aturan hook
python build.py konten\anatomi-skripsi.json --preview     # 1 PNG per shot + Cek hook & Cek resep viral
python build.py konten\anatomi-skripsi.json               # render MP4 penuh (musik + foley)
python voice.py konten\anatomi-skripsi.json               # TTS ElevenLabs + sinkron timing + render ulang + mix
```

Contoh pertama: `konten/anatomi-skripsi.json` + `cerita/menara-skripsi.py`.
