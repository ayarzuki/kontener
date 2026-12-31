# Style 08 — Label Cepat

Versi **cepat + bermusik** dari style-07 (label melayang). Visualnya sama: cerita "**Apa yang terjadi kalau kamu
bisa lihat … semua orang?**", tokoh kepala bulat dengan **label emas melayang di atas kepala**, kamera bergerak,
60 fps, subtitle 1–2 kata. Bedanya:

| | style-07 | style-08 |
|---|---|---|
| Narasi | tempo normal, jeda naskah | `voice_speed` 1.2 (nada tetap), jeda 0,1 dtk, jeda dalam kalimat dipadatkan |
| Audio | SFX pop-up saja | bed lo-fi pop yang ikut mood + efek musikal (pop bernada, riser/impact, whoosh) |
| Potongan | rata-rata ≤ 3,2 dtk | rata-rata ≤ 2,6 dtk, terpanjang ≤ 4,5 dtk |
| Cek resep | hook, label, shot, kamera, subtitle, CTA | + tempo narasi, jeda, musik |

Dipakai: `konten/progres-angkatan.json` (Laras, progres skripsi satu angkatan, CTA kepo) dan
`konten/saldo-tanggal-tua.json` (saldo di tanggal tua, CTA terbuka). Cerita di `cerita/<nama>.py`.
Kalau `voice_speed` / `jeda` / `jeda_dalam` tidak ditulis di JSON, `voice.py` memakai default style-08 (1.2 / 0.1 / 0.14).

```powershell
python build.py konten\progres-angkatan.json --preview   # 1 PNG per shot + laporan "Cek hook" & "Cek resep viral"
python build.py konten\progres-angkatan.json             # video tanpa narasi (musik + SFX)
python voice.py konten\progres-angkatan.json             # suara ElevenLabs (key dari .env) + tempo + timing otomatis + render ulang
```

## Eksperimen retensi Dosenku (keputusan user 31 Des 2026, mulai episode 1 Jan 2027)

Style-08 dipertahankan untuk produksi harian Dosenku karena bukti views-nya paling kuat: Instagram
tertinggi "Daftar Pustaka 40 vs 25" 1.197 views (17 saves, 5 shares, rata-rata tonton 18 detik),
YouTube skripsi tertinggi "Kuesioner 5 Orang" 1.720 dan "Turnitin 90%" 1.593 views. Yang diubah
adalah struktur dan durasinya, berdasarkan diagnosis performa Instagram/TikTok:

1. **Penonton terlalu cepat pergi.** TikTok median waktu tonton hanya 6 detik, completion 2% pada
   12 video terbaru (contoh: "Salah Tempel" 488 views, rata-rata 7 dari 27 detik; "Tahun Baru vs
   Bab 2" 137 views, 4 dari 25,5 detik). TikTok menyebut watch time dan interaksi sebagai sinyal
   penting rekomendasi (support.tiktok.com/id/using-tiktok/exploring-videos/how-tiktok-recommends-content).
2. **Instagram kekurangan konten yang ingin dibagikan/disimpan.** Median 31 Reel hanya 117 views,
   skip rate median 50%; yang menonjol justru yang layak simpan (daftar pustaka di atas).
3. **Niche belum konsisten.** Konten berita AI umum bersaing dengan konten skripsi (IG: ergonomi AI
   2 views, karier sastra 7 views; topik skripsi konkret seperti kuesioner dan daftar pustaka lebih
   menjanjikan — indikasi, bukan bukti sebab-akibat). Topik harian HANYA masalah skripsi konkret
   mahasiswa S1/S2; berhenti membuat berita AI/karier umum.
4. **Belum ada basis followers** (kedua akun 0 followers), jadi CTA harus memberi alasan mengikuti
   seri, bukan sekadar mengunjungi website.

### Struktur episode eksperimen

- **Durasi total 15–25 detik** termasuk endcard (endcard dosenku.biz.id maksimal ~2 detik).
  Naskah narasi ±200–330 karakter, 4–6 segmen. Tempo narasi Dosenku tetap natural 1.0x
  (override default `voice_speed` 1.2 di JSON): durasi dipersingkat dengan memendekkan naskah,
  bukan mempercepat suara.
- **Detik pertama = konflik konkret**: kalimat narasi pertama dan teks/label besar frame pertama
  langsung konfliknya (nama tokoh + masalah + angka bila ada), bukan judul/pengantar topik.
- **Perkembangan sebelum detik ke-5** (eskalasi: dosbing bertanya, akibat muncul).
- **Payoff cepat**: insight/solusi satu kalimat yang jelas, selesai sebelum ±detik 15.
- **CTA alami Dosenku + alasan mengikuti seri**: label seri konsisten "Seri Skripsi 20 Detik" di
  video/caption dan janji episode besok yang spesifik (mis. "Besok: 3 kalimat Bab 5 yang bikin
  penguji berhenti bertanya. Ikuti Seri Skripsi 20 Detik."), boleh ditambah pertanyaan terbuka yang
  jawabannya bervariasi. JANGAN meminta komentar satu kata yang sama persis secara massal (pola itu
  yang paling mungkin memicu banned permanen @dosenkubiz pada 3 Des 2026).
- **Selang-seling dua format** dari hari ke hari, mulai Format A pada 1 Jan 2027:
  Format A cerita konflik pendek; Format B tips skripsi layak simpan (3 poin checklist/langkah
  konkret terbaca besar di layar, dibuka masalahnya di detik pertama, CTA eksplisit menyimpan video
  dan mengikuti seri).
- **Jangan menghapus atau me-repost video lama.** Format tidak diubah di tengah seri tanpa data
  pengukuran atau keputusan user.

### Pengukuran dan target

Ukur tiap episode setelah ±24 dan ±48 jam (Tebar MCP `get_post_insights`: TikTok views,
average_view_duration, completion_rate, shares, saves, follows; Instagram views, saves, shares,
average_view_duration, skip_rate; followers via `get_account_insights`). Metrik Instagram bisa
terlambat tersinkron — views 0 di pagi hari belum tentu nol beneran. Data hasil ukur menentukan
format selanjutnya.

Target awal internal eksperimen (**bukan jaminan viral**): rata-rata tonton TikTok ≥10 detik,
completion TikTok ≥10%, skip rate IG <40%, serta saves, shares, dan followers naik.

## Resep viral yang dipasang di style ini

| # | Ciri video viral | Cara style-08 menerapkannya |
|---|---|---|
| 1 | Hook "Apa yang terjadi kalau **kamu** …?" mulai di detik 0 | Kalimat narasi pertama `t0 = 0`; frame pertama sudah menampilkan tokoh kaget + label |
| 2 | Satu gimik visual yang dipakai terus | Label melayang (`tag`) di atas kepala: muncul dengan pop, berganti teks (bump + ding), angka berhitung (`counter`), tetap di dalam layar & tidak saling tumpuk |
| 3 | Alur emosi naik-turun | Ekspresi, warna label (emas/merah/hijau/teal), dan SFX mengikuti alur; `MOOD` dipakai musik kalau `"backsound": true` |
| 4 | Produk = senjata tokoh, namanya disembunyikan | Fitur ditampilkan di layar HP/laptop (`ui` kind `hp` / `laptop`); `"cta": {"mode": "kepo"}` menyembunyikan nama sampai CTA |
| 5 | CTA pancing komentar | Pertanyaan terbuka yang jawabannya bervariasi + janji episode besok (lihat eksperimen retensi di atas). JANGAN "Komen SKRIPSI" satu kata massal — pola komentar identik massal itu yang paling mungkin memicu banned @dosenkubiz (3 Des 2026) |
| 6 | Potongan cepat, kamera bergerak, subtitle 1–2 kata | Shot rata-rata ≤ 2,6 dtk (terpanjang ≤ 4,5), setiap shot punya gerak kamera, 60 fps, subtitle besar bergaris di tengah bawah, angka/kata kapital berwarna emas |
| 8 | Narasi cepat & tidak pernah hening | `"voice_speed": 1.2` (≥ 5,2 suku kata/dtk, nada tetap), `"jeda": 0.1` antar kalimat, `"jeda_dalam": 0.14` memadatkan jeda di dalam kalimat, musik + efek mengisi sisa celah |
| 7 | Tokoh arketipe | Satpam, teman santai yang ternyata sudah Bab 4, yang suka ngeluh tapi sudah sempro, dosen tegas |

`build.py` mencetak **Cek resep viral** setiap kali dijalankan (hook, label di frame pertama, panjang shot, tempo
narasi, jeda, musik, gerak kamera, subtitle, ajakan komentar, durasi). Semua harus `[OK]` sebelum diunggah. Tempo &
jeda baru bisa dicek setelah `voice.py` mengisi durasi asli tiap kalimat.

## Audio

`"backsound": true` (default style-08): bed **lo-fi pop** 100 BPM dari kode — Rhodes
hangat, bass, boom-bap lembut, **tanpa melodi utama** (musik pizzicato + bel yang lama sudah dibuang). Musik ikut alur:

- hook: akor tipis ala telepon + riser → potongan pertama = **drop** (drum masuk + impact);
- `MOOD` "tegang": drum hilang, tinggal pad gelap + detak jantung + detak jam (downlifter + boom saat masuk);
- "bangkit" / "menang": riser + impact, drum & clap kembali; "menang" ditambah kilau marimba;
- "duka": pad + Rhodes pelan, tanpa drum/detak/impact — untuk berita duka/topik sensitif (dipakai
  `peran-perundungan`);
- fill kecil tiap 4 bar, penutup akor menggantung.

Efek suara selalu ada: **pop bernada** saat label muncul (C mayor pentatonik; pop beruntun naik seperti tangga
nada), ding, "wah-wah" turun untuk kabar buruk, notifikasi, stempel, hentakan, ketik, whoosh di setiap potongan.
`build.py` juga menyimpan stem `bed.wav` & `sfx.wav` di `output/.<nama>-scenes/`; `voice.py` hanya mengecilkan
(ducking) musik saat narasi, efek pop tetap utuh. Volume musik: `"musik_volume"` (default 0.13).
`"backsound": false` = efek suara saja, tanpa musik & tanpa whoosh potongan.

## Mode CTA

- `"mode": "kepo"`: nama aplikasi tidak tampil di video, footer hanya "cerita fiksi". **Jangan dipakai
  untuk Dosenku**: kartu "Komen SKRIPSI" meminta komentar satu kata identik secara massal, pola yang
  paling mungkin memicu banned permanen @dosenkubiz pada 3 Des 2026. Produksi harian Dosenku memakai
  CTA terbuka/seri seperti di bagian eksperimen retensi di atas.
- `"mode": "terbuka"`: watermark "Dosenku" di kiri atas, footer dari `cta.footer`, kartu akhir "Coba gratis di
  dosenku.biz.id". Pakai ini untuk platform tanpa DM atau kalau tidak sempat membalas komentar. Ganti juga
  kalimat narasi terakhir (mis. "Coba gratis di Dosenku, lalu komen label kamu sekarang.") supaya cocok.

## Menulis cerita baru

`cerita/<nama>.py` berisi `build(ctx)` → `(shots, durasi)` dan (opsional) `MOOD(L, E)`.

- `ctx["L"](i, frac)` = detik di dalam kalimat narasi ke-i; `ctx["E"](i)` = akhir kalimat ke-i. Semua waktu ditulis
  lewat `L`/`E` supaya `voice.py` bisa menggeser timing sesuai durasi suara asli.
- `ctx["look"](...)` membuat tampilan tokoh: `rambut` (pendek/rapi/poni/kuncir/keriting/sanggul/botak/topi/hijab),
  `hijab`, `warna_rambut`, `baju`, `jaket`, `motif` (batik), `kacamata`, `nama` (kartu lanyard), `kulit` 0–3,
  `seragam`, `kumis`.
- Shot: `dict(name, t0, set, cam=[(x, y, zoom), ...], actors=[...], props=[...], ui=[...], shake, sfx, blur)`.
  Set: `lorong`, `ruang_dosen`, `perpus`, `kos`, `meja`. Koordinat dunia: lebar set × 1920, lantai mulai
  y ≈ 1150; kaki di y 1300–1800 (skala tokoh otomatis dari perspektif).
- Tokoh: `dict(id, lk, x, y, face, pose, tag, move, hop, enter)`. `face`/`pose` boleh berupa daftar
  `[(t, nilai), ...]`. Ekspresi: datar, senyum, senang, kaget, sedih, cemas, santai, tegas, marah, bingung,
  bicara, merem, bangga. Pose: turun, hp, kucek, angkat, tunjuk, lipat, garuk, kertas, dagu, ketik.
- Label: `dict(keys=[(t, teks, tier[, sfx])], scale)` atau
  `dict(counter=dict(fmt="KESABARAN {}%", keys=[(t, n), ...], rules=[(30, "merah")]), t0)`.
  Tier: emas, abu, merah, hijau, teal.
- UI layar: `hp` (layar `chat`, `notif`, `judul`, `kerangka`, `rujukan`, item muncul via `n=[(t, jumlah)]`),
  `laptop`, `cta`, `stempel`, `tagbesar`, `pill`, `dim`, `flash`.

Batas teks: label ≤ ±20 huruf, subtitle otomatis 1–2 kata. Kalau label/teks terlihat tabrakan di preview, geser
posisi tokoh atau kamera, bukan mengecilkan huruf.

## Catatan produksi

- Render ±25 ms/frame (60 fps) → video 2 menit ±3–4 menit dengan 2 proses.
- Fitur Dosenku yang boleh ditampilkan: brainstorm judul, kerangka Bab 1–5, rujukan jurnal ber-DOI (bisa dicek
  sendiri), latihan sidang. Posisikan sebagai bimbingan (tokoh tetap menulis sendiri), bukan joki.
- Rujukan di layar sengaja memakai DOI placeholder (`10.xxxx/…`) dan judul generik, bukan rujukan karangan.

## Hook

Hook ada di `voiceover[0]` (t0 0) dengan label sudah terlihat di frame pertama. `cek_viral` ikut mengecek hook.

`build.py` mencetak **Cek hook** (7 aturan, semua style). Rumus, daftar cek manual, dan audit semua konten: `HOOK.md` di root repo. Cek cepat: `python hook.py konten\<nama>.json`.
