# HOOK.md — Panduan hook untuk semua style

Hook = semua yang dilihat & didengar penonton di **0–3 detik pertama**. Di TikTok, Reels, dan Shorts, penonton
memutuskan lanjut atau geser di rentang ini. Video sebagus apa pun tidak ditonton kalau hook-nya gagal.

`build.py` mencetak **Cek hook** setiap render/preview, untuk semua style. Audit semua konten sekaligus:

```powershell
python hook.py konten\*.json          # skor 7 aturan per konten + ringkasan
python hook.py konten\<nama>.json     # satu konten (jalankan SEBELUM render & sebelum bikin suara)
```

## Kenapa ini penting (data)

- **TikTok**: panduan kreatif TikTok for Business menyarankan pesan utama muncul di 3 detik pertama. Video iklan
  dengan klik tertinggi kebanyakan menaruh pesan/produk di 3 detik pertama.
- **YouTube Shorts**: YouTube Studio punya metrik **"Viewed vs. swiped away"** (berapa yang menonton vs langsung
  geser). Ini skor hook kita di Shorts.
- **Instagram**: Adam Mosseri (kepala Instagram) menyebut 3 detik pertama Reels sebagai hook dan menyarankan
  **teks di video**, karena banyak yang menonton tanpa suara.
- **Data kita sendiri** (analisis 2 video di repo ini):

| | "Gaji kantor" (viral) | "Warung Buah" (tidak viral) |
|---|---|---|
| Kalimat pertama | "Apa yang terjadi kalau **kamu** bisa lihat gaji semua orang di kantormu?" | "Di warung buah itu ada karung bertuliskan pisang tahanan…" |
| Frame pertama | Tokoh + angka gaji besar, langsung terbaca | Warung dari jauh, label kecil baru terbaca di detik ke-2 |
| Kenapa peduli | Gaji, ketidakadilan: semua pernah merasakan | Cara mematangkan buah: tidak menyangkut hidup penonton |
| Taruhan | Jelas sejak detik ±20, ada "penjahat" | Baru muncul di detik ±38 |
| Penutup | "Komen KEPO" | Berhenti begitu saja |

  Produksi keduanya setara (cut ±3 dtk, subtitle, −14 LUFS). Bedanya **konsep, hook, dan taruhan**.
- **Format cerita** (catatan Hanif, 26 Nov 2026): cerita pendek lebih gampang dapat views daripada eksplainer, tapi
  penentunya tetap hook + naskah. Untuk Dosenku, cerita jadi format tambahan di samping edukasi.

## 7 aturan yang dicek otomatis (`hook.py`)

| # | Aturan | Kenapa | Buruk → Bagus |
|---|---|---|---|
| 1 | Mulai ≤ 0,5 dtk | Detik kosong = geser | Intro logo 1 dtk → kalimat pertama di t0 0–0,3 |
| 2 | Teks hook di layar sejak awal | Banyak yang menonton tanpa suara | Hook hanya di suara → subtitle/judul besar di frame pertama |
| 3 | Pendek: ≤ 95 huruf, ≤ 6 dtk diucapkan | Harus paham sekali dengar | 2 kalimat panjang → 1 kalimat + 1 pertanyaan |
| 4 | Menyapa penonton: **kamu/-mu**, **aku/-ku**, atau **POV** | Penonton membayangkan dirinya | "Tiga AI ditanya…" → "Kamu tanya 3 AI hal yang sama…" |
| 5 | ≥ 2 pancingan: **pertanyaan**, **angka**, **kontras** (tapi/padahal/kok/cuma), **taruhan** (sidang/revisi/besok/habis) | Membuka "lubang" penasaran | "GTA 6 akhirnya rilis!" → "Live GTA 6 paling rame sedunia ternyata dari Indonesia?" |
| 6 | Tanpa basa-basi/pengumuman | "Halo guys", "di video ini", "ini 5 fakta", "temani aku" = alasan geser | "Ini 5 fakta GTA 6" → langsung fakta paling mengejutkan |
| 7 | Belum menyebut merek | Merek di detik 0 = terasa iklan | Dosenku muncul setelah penonton peduli (≥ 60% durasi, atau sebagai "senjata" tokoh) |

## Wajib dicek manual (mesin tidak bisa)

- [ ] **Frame pertama bisa dipahami tanpa suara**: tokoh dekat kamera + angka/label besar, bukan pemandangan jauh.
      Lihat PNG pertama dari `--preview`.
- [ ] **Ada gerak di 1 dtk pertama**: pop-in, zoom, label muncul. Frame diam = geser.
- [ ] **Taruhan jelas ≤ 10 dtk**: apa yang bisa hilang/didapat tokoh (sidang, saldo, kiriman, revisi).
- [ ] **Janji hook dibayar**: pertanyaan di hook dijawab, angka di hook muncul lagi. Clickbait palsu = komentar
      negatif + retensi anjlok.
- [ ] **Teks hook di area aman**: tengah atas (y 250–700), tidak tertutup tombol/caption platform di bawah.
- [ ] **Ajakan komentar satu kata** di akhir (KOPI/BEKAL, SKRIPSI, A/B, 1–4).
- [ ] **Aturan konten**: tanpa SARA/stereotip, Dosenku = bimbingan (bukan joki), konten keuangan diberi label
      "ilustrasi, bukan nasihat keuangan", fakta berita punya sumber + tanggal.

## Rumus hook (isi titik-titiknya)

| Rumus | Contoh untuk kita |
|---|---|
| **Bagaimana kalau** + hal tabu | "Apa yang terjadi kalau kamu bisa lihat ___ semua orang di ___?" (gaji, saldo, progres skripsi, nilai) |
| **Sama tapi beda** + angka | "Modal sama Rp1 juta, hasilnya beda 33 kali lipat. Kamu yang mana?" |
| **Pengakuan aku** + keanehan | "Enam bulan, dosen pembimbingku cuma membalas satu kata." |
| **POV** + taruhan + waktu | "POV: jam 23.47, bimbingan jam 8 pagi, Bab 2 masih kosong." |
| **Tantangan ke penonton** | "Daftar pustakamu ada lima puluh judul. Berapa yang benar-benar ada?" |
| **Perbandingan sosial** | "Anak kelas 5 SD sekarang belajar AI. Kamu semester berapa?" |
| **Mulai dari akhir** | Detik 0 = klimaks (satu kelas mengernyit makan rujak), lalu "3 hari sebelumnya…" |
| **Berita + dampak ke kamu** | "Kamu pakai Claude? Perusahaannya anjlok 8,5% di hari kedua IPO." |
| **Kesalahan umum** (hati-hati, harus benar) | "Kalau rujukan skripsimu dari blog, ini yang biasanya terjadi di sidang." |
| **Angka absurd** | "Biaya pegawai Rp310 juta per orang sebulan. Menurutmu wajar?" |

Cara pakai: **tulis hook dulu, baru naskah.** Buat 3 versi hook, jalankan `hook.py`, pilih yang paling kuat. Kalau
ragu, hook yang memakai "kamu" + angka + pertanyaan hampir selalu lebih kuat daripada pengumuman topik.

## Per style: di mana hook ditulis

| Style | Field hook | Tips |
|---|---|---|
| 01 synthwave-fakta | `hook` {tag, title, headline, line, pill} + `voiceover[0]` | Jangan "ini N fakta". `title` = fakta paling mengejutkan, `pill` = pertanyaan ke penonton |
| 02 ps2-cutscene | `pov` + `lines` pertama | Dialog pertama = ancaman/taruhan ("Daftar pustakamu… separuhnya fiktif") |
| 03 parchment-explainer | scene `hook` + `voiceover[0]` (t0 ≤ 0,3) | Masalah penonton dulu, sejarah belakangan |
| 04 lofi-pixel | `captions[0]`, `title`, `voiceover[0]` | Study-with-me tetap butuh taruhan: timer + target ("Bab 2 harus nyambung sebelum timer habis") |
| 05 animasi-3d | `hook` / `headline` (teks POV, t0 0) | Frame pertama: Nara dekat kamera, ekspresi jelas; POV dengan jam/tanggal |
| 06 kartun-flat | `voiceover[0]` + `hooktitle` di cerita | Layar gelap 0–4 dtk berisi judul = thumbnail. Pertanyaan + angka |
| 07 label-melayang / 08 label-cepat | `voiceover[0]` di t0 0 | Label sudah terlihat di frame pertama; `cek_viral` ikut mengecek hook |

## Audit konten yang ada (29 Nov 2026)

Skor = jumlah aturan otomatis yang lolos (dari 7). "Usulan" belum diterapkan: mengganti hook berarti render ulang +
suara baru (kredit ElevenLabs/Fish). Terapkan saat konten itu mau diunggah ulang.

| Konten | Style | Skor | Masalah | Usulan hook |
|---|---|---|---|---|
| gta-vi | 01 | 4/7 | Pengumuman "ini 5 fakta", tanpa "kamu", 1 pancingan | "Live GTA 6 paling rame sedunia ternyata dari Indonesia. Kamu nonton siapa?" (`title` "NO.1 DUNIA", `headline` "NGALAHIN ISHOWSPEED") |
| lofi-bab2 | 04 | 5/7 | "Temani aku" = basa-basi, tidak ada taruhan, mulai 0,8 dtk | "25 menit. Bab 2 harus nyambung sebelum timer ini habis. Kamu ikut?" |
| ai-beda-jawaban | 06 | 6/7 | Tidak menyapa penonton | "Kamu tanya 3 AI hal yang sama. Jawabannya beda semua. Mana yang berani kamu kutip?" |
| anthropic-turun | 05 | 6/7 | Tidak menyapa; angka baru di detik 2,9 | "Kamu pakai Claude? Perusahaannya anjlok 8,5% di hari kedua IPO." (`headline` tetap "SEMUA IKUT TURUN") |
| bocor-halus | 06 | 6/7 | Tidak menyapa | "Kopi Rp25 ribu sehari. Setahun, uangmu bocor Rp6,6 juta?" |
| danantara-gaji | 06 | 6/7 | Tidak menyapa, tanpa angka di hook | "Biaya pegawai Rp310 juta per orang sebulan. Menurutmu wajar?" (judul layar: "ANAK USAHA DANANTARA") |
| mindset-es-teh | 06 | 6/7 | Tidak menyapa | "Modal sama Rp1 juta, hasilnya beda 33 kali lipat. Kamu yang mana?" |
| mindset-gaji | 06 | 6/7 | Tidak menyapa | "Gajimu Rp5 juta. Lima tahun lagi, tabunganmu Rp0 atau Rp115 juta?" |
| sejarah-rujukan | 03 | 7/7 | Mulai tepat di 0,5 dtk | Majukan `t0` ke 0,2 |
| malam-bimbingan | 05 | 7/7 | POV belum spesifik | "POV: jam 23.47, bimbingan jam 8 pagi, Bab 2 masih kosong" |
| dosbing-satu-kata | 06 | 7/7 | – | Pertahankan (pola pengakuan + misteri) |
| sekolah-coding-ai | 06 | 7/7 | – | Pertahankan (perbandingan sosial + pertanyaan) |
| sidang-skripsi | 02 | 7/7 | – | Pertahankan (POV + ancaman di dialog pertama) |
| progres-angkatan | 08 | 7/7 | – | Pertahankan (rumus "bagaimana kalau" dari video viral) |
| saldo-tanggal-tua | 08 | 7/7 | – | Pertahankan |
| peran-perundungan | 08 | 7/7 | – | Pertahankan (rumus "bagaimana kalau" + taruhan nyata di kalimat ke-2) |

Semua usulan lolos 7/7 di `hook.py`. Angkanya sudah dicocokkan dengan isi video masing-masing (Rp15 jt vs Rp495 jt
= 33×; Rp0 vs Rp115 jt; Rp310 jt = rata-rata **total biaya pegawai**, bukan gaji yang dibawa pulang, sama seperti di
video; anjlok 8,5% di hari kedua IPO).

## Mengukur hook setelah posting

- **YouTube Shorts**: Studio → Analytics → konten → *Viewed vs. swiped away*. Bandingkan antarvideo kita sendiri;
  YouTube tidak menerbitkan angka patokan resmi.
- **TikTok**: Analytics video → grafik retensi. Turun tajam di 0–3 dtk = hook yang gagal; turun di tengah = naskah/tempo.
- **Instagram**: Insights Reels → lama tonton & retensi.
- Catat hasilnya di tabel audit di atas (kolom baru "Viewed %" / "retensi 3 dtk") supaya rumus yang menang bisa
  dipakai lagi.

## Sumber

- [TikTok 3-second rule, mengutip panduan kreatif TikTok for Business (Teleprompter.com)](https://teleprompter.com/blog/tiktok-3-second-rule)
- [Data creative guide TikTok: >63% video CTR tertinggi menaruh pesan di 3 detik pertama (Influencer Marketing Hub)](https://influencermarketinghub.com/?p=237448)
- [YouTube Help: Viewed (vs. Swiped away) di analitik Shorts](https://support.google.com/youtube/answer/12220281)
- [Mosseri soal 3 detik pertama Reels & teks di video (Inman, Mar 2025)](https://www.inman.com/2025/03/07/head-of-instagram-reveals-secrets-to-social-media-success/)
- Analisis internal: video "gaji kantor" vs "Warung Buah" (Nov 2026), catatan @hanifproduktif (26 Nov 2026).
