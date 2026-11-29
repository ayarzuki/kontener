# CLAUDE.md — kontener

Repo ini berisi template video konten pendek (vertikal 1080×1920) untuk marketing **Dosenku**.
Pemilik: Zuki. Bahasa kerja: Indonesia santai. Mesin: Windows (PowerShell), repo di
`C:\Users\PAB-ACDM-NB3299\Documents\kontener`, remote `github.com/ayarzuki/kontener` (private).

## Tentang produk (jangan mengarang fitur lain)

- **Dosenku** = pendamping skripsi berbasis AI untuk mahasiswa Indonesia.
- Fitur: brainstorm judul, kerangka Bab 1–5, rujukan jurnal ber-DOI (Crossref & OpenAlex, bisa dicek sendiri),
  latihan sidang. Gratis untuk mulai.
- URL resmi di video: **dosenku.biz.id** (bukan pages.dev). Tagline: "Skripsi terarah. Dosen senang."
- Warna brand: teal `#0f766e`. Watermark teks "Dosenku".
- Posisikan sebagai alat bimbingan, **bukan joki skripsi**.

## Perintah

```powershell
pip install -r requirements.txt                      # sekali (numpy, pillow, scipy, moderngl)
python build.py konten\<nama>.json --preview         # 1 PNG per scene -> output\<nama>-preview\  (cek dulu!)
python build.py konten\<nama>.json                   # render penuh -> output\<nama>.mp4
python voice.py konten\<nama>.json                   # voice-over (Fish/ElevenLabs) -> output\<nama>-voice.mp4
python voice.py konten\a.json konten\b.json          # beberapa video sekaligus, berurutan
python voice.py konten\<nama>.json --audio-dir <folder>  # pakai rekaman/unduhan sendiri (01.mp3, 02.mp3, ...)
python voice.py konten\<nama>.json --video output\X.mp4   # beri suara ke video tertentu
python voice.py konten\<nama>.json --list-voices     # daftar suara Indonesia + ID
python hook.py konten\*.json                         # audit hook semua konten (7 aturan, lihat HOOK.md)
```

- Butuh `ffmpeg` di PATH (sudah terpasang via winget).
- Set `PYTHONUTF8=1` kalau output di-redirect ke file (konsol Windows cp1252 bikin UnicodeEncodeError).
- API key: `voice.py` mencari env `ELEVENLABS_API_KEY` / `FISH_AUDIO_API_KEY`, lalu file **`.env` di folder repo**
  (Zuki sudah menyimpan `ELEVENLABS_API_KEY` di sana), lalu `~/.config/kontener/*.env`. `.env` & `.env.*` ada di
  `.gitignore`. **Jangan pernah** mencetak, menyalin, membaca isinya ke chat, meng-upload, atau meng-commit key.
- Style-06, style-07, style-08 & style-09: `voice.py` otomatis mengukur durasi asli tiap kalimat, menggeser `t0`/`dur` di JSON, render ulang
  video, lalu menempel suara (satu perintah, tanpa atur timing manual). `--no-sync` untuk mematikan.
- Sandbox Claude & VM laptop (device_bash) belum bisa menjangkau api.elevenlabs.io. Jalur paling simpel: Claude siapkan
  video + JSON (push + sinkron ke laptop), Zuki jalankan satu perintah `python voice.py konten\<nama>.json` di
  PowerShell (key otomatis dari `.env`, tanpa unduh manual). Kalimat yang tidak berubah tidak dibuat ulang (cache).
- Tempo: `"voice_speed": 1.2` (dipercepat tanpa ubah nada; rubberband kalau ada di ffmpeg), `"jeda": 0.1` antar
  kalimat, `"jeda_dalam": 0.14`. Default otomatis di style-08; style lain boleh menulisnya di JSON.
  Video viral ±5,3+ suku kata/dtk dan tidak pernah hening.

## Struktur

- `build.py` — JSON konten → MP4. Memilih style dari key `"style"` (`style-01`, `style-02`, …).
- `voice.py` — TTS Fish Audio / ElevenLabs per kalimat (ada cache), lalu ditempel ke video dengan ducking musik.
- `hook.py` + **`HOOK.md`** — cek hook generik untuk semua style (dicetak `build.py` sebagai "Cek hook") dan panduan
  hook: data, 7 aturan, rumus, field hook per style, audit + usulan hook semua konten.
- `konten/*.json` — satu file = satu video. `_template.json` = template style-01.
- `styles/style-01-synthwave-fakta/` — listicle "N fakta" synthwave + polling A/B. Panduan: README di folder itu.
- `styles/style-02-ps2-cutscene/` — skit komedi 3D low-poly ala cutscene PS2 + subtitle. Koreografi per skit
  ada di `skits/<nama>.py`; teks dialog di JSON. Panduan: README di folder itu.
- `styles/style-03-parchment-explainer/` — penjelas sejarah ala buku cerita (tinta + cat air di perkamen, diorama
  isometrik, Ken Burns, subtitle sobekan kertas). Adegan digambar di `stories/<cerita>.py`; narasi = `voiceover`.
- `styles/style-04-lofi-pixel/` — loop "study with me" pixel art 270×480 (×4): kamar kos hujan, lo-fi, timer pomodoro,
  notifikasi & CTA jendela retro. Font bitmap 5×7 sendiri (kapital saja). Narasi = `voiceover`, subtitle = `captions`.
- `styles/style-05-animasi-3d/` — film pendek 3D sinematik (moderngl): tokoh Nara berhijab di kamar kos, DOF, bloom.
  Shot/pose/cahaya per cerita di `stories/<nama>.py`; overlay data (headline, cards, poll, disclaimer, cta, captions)
  di JSON. Render berat (±15–25 mnt per menit video): render per scene, cek frame per frame.
- `styles/style-06-kartun-flat/` — gaya gambar explainer "money mindset" vektor flat: rumus diketik, angka berhitung,
  stempel istilah, pita subtitle karaoke. Gaya visual saja: jumlah tokoh & alur bebas, ditulis di `cerita/<nama>.py`
  (`build(ctx)` → elemen, potongan, durasi). Render cepat (±30 dtk).
- `styles/style-07-label-melayang/` — cerita "Apa yang terjadi kalau kamu bisa lihat … semua orang?": tokoh kepala
  bulat dengan label emas melayang di atas kepala, kamera bergerak, 60 fps, subtitle 1–2 kata, CTA pancing komentar
  (`"cta": {"mode": "kepo"|"terbuka"}`). Versi awal: tempo narasi normal, default tanpa backsound (SFX pop-up saja).
  Resep dari video viral "gaji kantor"; `build.py` mencetak "Cek resep viral"
  (semua harus [OK]). Cerita di `cerita/<nama>.py`. Render ±25 ms/frame. Panduan: README di folder itu.
- `styles/style-08-label-cepat/` — style-07 versi **cepat + bermusik** (dipakai progres-angkatan & saldo-tanggal-tua):
  default `voice_speed` 1.2, jeda 0,1 dtk, bed lo-fi pop dari kode yang ikut mood + efek musikal (pop bernada,
  riser/impact, whoosh); musik di-duck saat narasi, efek tetap utuh. Cek resep viral lebih ketat (shot ≤ 2,6 dtk,
  tempo ≥ 5,2 suku kata/dtk). Cerita di `cerita/<nama>.py` (terpisah dari style-07). Panduan: README di folder itu.
- `styles/style-09-anatomi-3d/` — **Anatomi 3D (diorama low-poly + cutaway)** hasil analisis video viral vs tidak viral
  di `video_sample/`: hook simulasi orang ke-2 ("Kalau kamu..."), rantai eskalasi "TAPI (masalah 3D) -> JADI KAMU (solusi 3D)",
  kamera 3D dinamis (isometrik, cutaway bawah tanah/interior, close-up, orbit), callout penunjuk putih, stempel dampak
  beroutline, subtitle kotak gelap + sorotan kuning per kata aktif, musik kalimba/marimba + foley fisik pure-NumPy
  (tanpa butuh `moderngl`/`scipy`). Contoh: `konten/anatomi-skripsi.json` + `cerita/menara-skripsi.py`. Panduan: README di folder itu.
- `output/` — hasil render, tidak masuk git.

## Alur membuat video baru

1. **Riset dulu** kalau topiknya berita/tren: cari fakta terbaru, catat sumber + tanggal. Setiap fakta di layar
   wajib punya baris `source`. Angle yang kena untuk penonton Indonesia: kebanggaan lokal, harga dalam rupiah,
   akses/platform di Indonesia, rekor/angka, kebutuhan praktis.
2. Salin JSON contoh dari style yang dipakai (`gta-vi.json` / `_template.json` untuk style-01,
   `sidang-skripsi.json` untuk style-02, `sejarah-rujukan.json` untuk style-03, `lofi-bab2.json` untuk style-04,
   `malam-bimbingan.json` / `anthropic-turun.json` untuk style-05, `mindset-es-teh.json` / `bocor-halus.json` untuk
   style-06, `progres-angkatan.json` / `saldo-tanggal-tua.json` untuk style-08 — untuk style-07 salin yang sama, ganti
   `"style"` ke `style-07` dan hapus `voice_speed`/`jeda`/`jeda_dalam`/`backsound`), isi kontennya.
   Style-05/06/07/08 juga butuh file cerita baru (di folder `cerita/`/`stories/` style itu).
3. **Tulis hook dulu** (HOOK.md: 3 versi, pilih yang terkuat), jalankan `python hook.py konten\<nama>.json` sampai
   7/7, lalu cek daftar manual di HOOK.md (frame pertama, taruhan ≤ 10 dtk, janji dibayar).
   Lalu `--preview`, **lihat PNG-nya** (teks tidak boleh tabrakan/terpotong; PNG pertama = frame hook), baru render penuh.
4. Kalau perlu suara: isi `voiceover` (style-01/03/04/05/06/07) atau pakai `lines` (+ `tts`, `extra_voiceover`) untuk style-02,
   lalu `voice.py`. Pastikan tidak ada peringatan "kalimat … > slot"; kalau ada, padatkan teks atau naikkan
   `voice_speed`.
5. Commit + push (lihat bagian Git).

## Aturan konten

- Semua visual & musik dibuat oleh kode. **Jangan** pakai logo, karakter, key art, footage, atau lagu pihak lain.
  Nama produk/game boleh disebut sebagai teks.
- Batas teks style-01: headline 2 baris, body ±110 karakter, sumber 1 baris.
- Style-02: kalau timing dialog digeser > ±0,3 dtk atau cerita baru, sesuaikan/buat `skits/<nama>.py`
  (SHOTS, pose per waktu). Durasi scene kelipatan 0,5 dtk supaya pas ketukan musik.
- **Brand default semua video = Dosenku** (watermark/footer "Dosenku", CTA dosenku.biz.id, warna teal). Akun lain
  (mis. @kalpitalbiz) hanya kalau Zuki minta eksplisit untuk video itu. Topik umum (berita, ekonomi) tetap ditutup
  dengan jembatan ke skripsi, mis. "cari rujukan jurnal ber-DOI di Dosenku".
- Konten keuangan: selalu tampilkan "bukan nasihat investasi/keuangan"; angka karangan diberi label
  "ilustrasi" dan hitungannya harus konsisten; angka pasar wajib dicek ke sumber + tanggal.
- Hook boleh memancing komentar, tapi jangan pakai stereotip SARA.
- **Topik tragedi/kekerasan nyata** (mis. perundungan yang menewaskan anak): sebut singkat dengan sumber + tanggal,
  tanpa nama/inisial/sekolah anak (UU 11/2012 SPPA), tanpa adegan kekerasan, jangan memanaskan amarah ke pelaku/
  keluarganya, **tanpa promosi produk** (brand cukup watermark), tutup dengan kanal bantuan resmi (SAPA 129: telepon
  129 / WA 08111-129-129; satgas sekolah/kampus). Cerita = fiksi. Musik style-08 pakai mood `"duka"`.
  Contoh: `konten/peran-perundungan.json`.
- **Hook (semua style)**: mulai ≤ 0,5 dtk, teks di layar sejak frame pertama, ≤ 95 huruf / ≤ 6 dtk, sapa penonton
  (kamu/-mu, aku/-ku, POV), ≥ 2 pancingan (pertanyaan, angka, kontras, taruhan), tanpa basa-basi/"ini N fakta",
  merek belum disebut. Detail, rumus, dan usulan perbaikan tiap konten: `HOOK.md`.

## Aturan suara (Fish Audio)

- **Jangan pakai suara tiruan tokoh nyata** (politisi, artis, kreator: Prabowo, Jokowi, Windah, dll.) atau
  karakter berhak cipta. `voice.py` punya filter `AVOID`, tapi tetap cek judul suara yang dipilih.
- ElevenLabs: tulis `"voices": {"narator": "elevenlabs:<voice_id>"}`, model di `"tts_model"` (default `eleven_v4`,
  turun otomatis ke v3/multilingual_v2). Suara Citra (wanita muda, Indonesia) = `elevenlabs:RbNgJzKAV7jpYJNtCBpj`.
  Suara honeypie (wanita muda, Indonesia, ramah) = `elevenlabs:3AwU3nHsI4YWeBJbz6yn` — pilihan Zuki untuk narasi
  style-07/08 (progres-angkatan, saldo-tanggal-tua). Voice Library tidak bisa dipakai via API di akun free tier.
- Suara yang sudah dipakai & aman: narator `248cf6d6ff744c2ba09d379de5c118ae` (Toren),
  wanita `d36af9647ef647118c64b23b97087838` (Narator Indonesia),
  pria paruh baya `6d7909c639cc40499a4e9f8ed219136d` (Agus Iki),
  pria muda `d2a7c0f595dc4004858fe1e7b3898069` (Pria Muda Penjelas).
- Simpan pilihan suara di `"voices"` pada JSON agar konsisten. Model default `s2.1-pro`; emosi pakai tanda
  kurung siku di `tts`, mis. `[whispering]`, `[surprised]`. Angka/singkatan sulit ditulis sebagai ejaan
  (mis. "ber-de-o-i") di field `tts`, subtitle tetap pakai `text`.

## Git

- Commit langsung ke `main` lalu `git push origin main`; pesan commit bahasa Indonesia, singkat.
- Jangan commit `output/`, file `.env`, key, atau file `.bat` lokal (`jalankan-voice.bat`, `daftar-suara.bat`).

## Cara kerja dengan Zuki

- Jalankan perintah lewat CLI, jangan minta/menyuruh pakai kontrol layar.
- Kirim hasil akhir sebagai path file di `output\` + ringkasan singkat; sebutkan sumber fakta yang dipakai.
