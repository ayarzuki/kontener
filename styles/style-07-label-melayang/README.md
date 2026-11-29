# Style 07 — Label Melayang

Cerita pendek dengan format "**Apa yang terjadi kalau kamu bisa lihat … semua orang?**". Setiap tokoh punya
**label emas yang melayang di atas kepala** (bab skripsi, status, angka). Gaya ini meniru resep video viral
"lihat gaji semua orang di kantor" (±170 dtk, 60 fps), tapi semua gambarnya dibuat sendiri: tokoh kepala bulat,
lorong kampus, ruang dosen, perpustakaan, kamar kos, layar HP/laptop, dan musik dari kode.

Contoh: `konten/progres-angkatan.json` + `cerita/progres-angkatan.py` (cerita fiksi Laras, Dosenku).

```powershell
python build.py konten\progres-angkatan.json --preview   # 1 PNG per shot + laporan "Cek resep viral"
python build.py konten\progres-angkatan.json             # video tanpa narasi (musik + SFX)
python voice.py konten\progres-angkatan.json             # suara Citra (ElevenLabs) + timing otomatis + render ulang
```

## Resep viral yang dipasang di style ini

| # | Ciri video viral | Cara style-07 menerapkannya |
|---|---|---|
| 1 | Hook "Apa yang terjadi kalau **kamu** …?" mulai di detik 0 | Kalimat narasi pertama `t0 = 0`; frame pertama sudah menampilkan tokoh kaget + label |
| 2 | Satu gimik visual yang dipakai terus | Label melayang (`tag`) di atas kepala: muncul dengan pop, berganti teks (bump + ding), angka berhitung (`counter`), tetap di dalam layar & tidak saling tumpuk |
| 3 | Alur emosi naik-turun | Ekspresi, warna label (emas/merah/hijau/teal), dan SFX mengikuti alur; `MOOD` dipakai musik kalau `"backsound": true` |
| 4 | Produk = senjata tokoh, namanya disembunyikan | Fitur ditampilkan di layar HP/laptop (`ui` kind `hp` / `laptop`); `"cta": {"mode": "kepo"}` menyembunyikan nama sampai CTA |
| 5 | CTA pancing komentar | Kartu "Mau tau nama aplikasinya? Komen SKRIPSI" + pertanyaan "Label di atas kepalamu sekarang apa?" |
| 6 | Potongan cepat, kamera bergerak, subtitle 1–2 kata | Shot rata-rata ≤ 3,2 dtk, setiap shot punya gerak kamera, 60 fps, subtitle besar bergaris di tengah bawah, angka/kata kapital berwarna emas |
| 7 | Tokoh arketipe | Satpam, teman santai yang ternyata sudah Bab 4, yang suka ngeluh tapi sudah sempro, dosen tegas |

`build.py` mencetak **Cek resep viral** setiap kali dijalankan (hook, label di frame pertama, panjang shot, gerak
kamera, subtitle, ajakan komentar, durasi). Semua harus `[OK]` sebelum diunggah.

## Audio

Default **tanpa backsound**: hanya efek suara pop-up (label muncul, ding, notifikasi, stempel, hentakan, ketik).
Tidak ada whoosh di setiap potongan adegan. `voice.py` lalu menempel narasi tanpa ducking supaya efek tetap terdengar.
Kalau suatu saat mau musik latar lagi, tambahkan `"backsound": true` di JSON.

## Mode CTA

- `"mode": "kepo"` (default): nama aplikasi tidak tampil di video, footer hanya "cerita fiksi". Kartu akhir:
  "Mau tau nama aplikasinya? Komen SKRIPSI, nanti aku kirim link-nya". **Wajib** balas komentar (manual atau
  auto-DM) dan pasang dosenku.biz.id di bio / komentar yang disematkan.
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
