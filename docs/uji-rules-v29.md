# Uji rules v29 di server — gabungan paket 8 Des 2026 (DRAF 9 Des 2026)

v29 = v28 FINAL + **tepat tiga ubahan** (+ ubahan keempat ARS-3, commit terpisah yang bisa dibuang bila owner menolak) (berkas kanonik `firestore.rules`; pembanding `firestore.rules.v28`). `alat-uji/periksa_rules.py` mencabut balik
ketiganya (keempatnya selama commit ARS-3 terpasang) lalu membandingkan sisanya huruf demi huruf dengan v28; potongan kasir@ juga dibandingkan huruf demi huruf (komentar ikut) dengan
`alat-uji/uji_rules_kasir_karcis.py`.

## Yang berubah v28 → v29

1. **(v29-1) blok `penawaran`: `allow read, write: if owner();`** — keputusan owner 4 Des 2026 (B16, "Bikin yang sederhana"): penawaran harga (quotation)
   per pelanggan usaha dibuat dari form Pesanan, harga pembeli itu (eceran / tingkat / khusus) **dibekukan** di dokumen, dikirim lewat WhatsApp atau dicetak
   berlogo, ditandai diterima / ditolak / batal, dan satu ketukan menjadikannya pesanan. Penawaran **owner saja**:
   - owner membaca, membuat, mengubah status, dan menghapus;
   - Penjaga laci, karyawan (juga yang bertanda baca uang), kasir@, dan akun belum terdaftar **ditolak** untuk semua operasi. Di aplikasi, tablet tidak
     mendengarkan koleksi ini (tidak ada di `BACA_STAF` / `BUAT_STAF` / `UBAH_STAF` `akses.js`, dicatat di `KOLEKSI_OWNER_SAJA`) dan tidak punya tombolnya;
   - bukan uang & bukan stok: tidak ada kunci periode dan tidak ikut pintu tutup buku.
2. **(v29-2) karcis kasir@ hanya bentuk karcis HP penjaga** — keputusan owner 4 Des 2026 (KD-2, "perketat kasir@ di rules v29"). Sampai v28 cabang kasir@ di
   create `penjualan` hanya menilai bulan (`tglBaru`): siapa pun yang memegang sandi toko bisa mengirim nota bentuk apa saja lewat REST — potongan Rp−500.000
   Tunai (kas tercatat turun), nota bertanda dibatalkan, HPP minus, tanggal bulan depan. v29: `(kasir() && kasirBuatJual() && tglBaru('tanggal'))` — tiga
   fungsi baru (`hariNilai`, `besokWib`, `kasirBuatJual`, tepat sebelum `stafJejak`) disalin PERSIS dari `alat-uji/uji_rules_kasir_karcis.py`:
   - `jenis` hanya `kasir_darurat_nominal` (angka polos) / `kemasan` (tuts kemasan) / `karung` (tuts karung); `hargaTotal` angka ≥ 0; `caraBayar` Tunai / QRIS /
     Kredit; kolom = kolom karcis SEMUA versi kasir darurat (`operator` sebelum KD-8, `capServer` sejak kasir-v33) — tanpa kolom batal / koreksi;
   - HPP (kalau ada) angka ≥ 0; jumlah & berat (`totalKg`, `jumlahUnit`, `jumlahKarung`, `ukuranKemasan`, `beratKarungAcuan`, kalau ada) angka > 0 dan
     `pembulatan` (kalau ada) angka ≥ 0 — HP selalu menulis angka positif; tanpa syarat ini karcis karung `totalKg` minus menaikkan stok merek itu dan
     `jumlahUnit` berupa teks membuat sisa stok NaN (tinjauan gabungan 8 Des); `capServer` (kalau ada) = jam server permintaan itu;
   - tanggal `YYYY-MM-DD` paling lambat **besok** menurut WIB (HP yang jamnya sedikit lebih cepat di pergantian hari tetap masuk); lusa & bulan depan ditolak;
   - cabang owner & staf tidak berubah. Yang tetap terbuka tanpa `get()` ke katalog: HPP, jumlah & berat karangan yang bernilai positif, nama pelanggan Kredit karangan.
3. **(v29-3) `pengaturan/jenisBeras` dibaca Penjaga laci & karyawan** — owner 8 Des 2026 (B1): tab Kemasan / Karung / Repack di Jual tablet mengelompokkan rak
   per jenis beras. Baris baca `pengaturan`: `id == 'tempatSimpan'` → `id in ['tempatSimpan', 'jenisBeras']` untuk `staf(['ben', 'karyawan'])` (= `akses.js`
   `DOK_STAF`). Dokumen pengaturan lain (keamanan, aksesKasir, pintuBuku, titikKas) dan semua tulis tetap owner.
4. **(v29-4) ARS-3 — absen jaga & foto bukti buatan sendiri dibaca staf** (usul tinjauan 9 Des 2026; **commit terpisah**, bisa dibuang bila owner menolak —
   `periksa_rules.py` menerima v29 dengan atau tanpa potongan ini). Fungsi baru `stafMilikSendiri(peranBoleh)` (= `staf(peranBoleh)` dan `olehUid` dokumen = uid
   peminta) sesudah `hakDari`, plus `allow get: if stafMilikSendiri(['ben', 'karyawan'])` di `jagaLog` dan `fotoBukti`. Gunanya: kiriman ulang absen jaga
   yang sebenarnya sudah masuk (internet putus-sambung) dibaca dulu dari server sebelum dicap "ditolak server" — kode ARS-3 di `firebase.js` sudah siap, tanpa
   ubahan lagi. Daftar (list), dokumen orang lain, akun nonaktif, dan ubah tetap ditolak.

**Terbitkan v29 SEBELUM kode paket 8 Des tayang** (B16 penawaran, KD kasir darurat, B1 jenis beras). Kalau urutannya meleset (kode tayang dulu), pendengar
`penawaran` di HP / Mac owner ditolak server dan itu **terlihat di layar Jual owner**: di bawah judul Jual muncul **pita merah `koleksi ditolak server: penawaran`**,
menetap tiap Jual dibuka sampai v29 terbit dan aplikasi dimuat ulang; juga disebut di Menu › Toko ini › Perangkat & antrean. **Pita itu bukan kerusakan penjualan**:
nota tetap tercatat dan terkirim. Bagian Penawaran harga di lembar Pesanan memasang pita "Daftar penawaran belum terbaca dari server — rules v29 belum terbit …"
(bukan "belum ada penawaran"), dan "simpan sebagai penawaran" DITAHAN di perangkat sebelum menulis (nomor lama tidak terbaca → nomor baru bisa kembar); kiriman
yang tetap sampai ke server ditolak dengan kabar "DITOLAK: … rules v29 belum terbit …". Selama pendengar `penawaran` ditolak, **katalog harga kasir tidak terbit
otomatis** dari HP / Mac owner (gerbang `kkBolehTerbit`: "ada koleksi yang ditolak server") — satu alasan lagi menerbitkan v29 dulu. Di tablet, rak Jual menyebut
bahwa aturan server yang baru belum diterbitkan owner dan memakai tebakan nama untuk jenis beras (pendengar `pengaturan/jenisBeras` ditolak). Karcis HP penjaga
tetap masuk seperti dulu sebelum maupun sesudah v29 (bentuknya sudah karcis). Pita itu muncul → terbitkan v29 (urutan di bawah), lalu muat ulang aplikasi
(pendengar yang sudah ditolak tidak hidup lagi tanpa muat ulang).

## Urutan (± 10 menit)

1. Console › Firestore › **Rules** — salin isi `firestore.rules` cabang ini (seluruhnya) ke editor.
2. Klik **Rules Playground**, jalankan bagian **Wajib owner** di bawah (empat kasus). Hasilnya harus sama dengan kolom Wajib.
3. Klik **Publish** — sebelum kode paket 8 Des digabung / tayang.
4. Sesudah tayang: buka Jual di HP owner → tidak ada pita `koleksi ditolak server: penawaran`; Jual › Pesanan › form pesanan → "Simpan sebagai penawaran"
   tersimpan dan kartunya muncul di bagian Penawaran. Di tablet Penjaga laci: tab Kemasan / Karung di Jual mengelompokkan rak per jenis beras (bukan "Belum
   diisi jenisnya"). Satu karcis dari HP penjaga (kasir darurat) tetap masuk dan tampil di Jual › Karcis kasir.

## Wajib owner (4 kasus — tanpa dokumen uji staf)

Kasus kasir@ di Playground: Authenticated, penyedia `password`, email `kasir@tokoberasmiqbal.web.app` (seperti ★A1 v7). `<hari ini>` = tanggal hari ini
`YYYY-MM-DD`.

| # | Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|---|
| 1 | ★PW1 | owner@ | create `penawaran/pw-uji-1` | penawaran contoh (dokumen kosong pun boleh — owner tidak dibatasi bentuk) | LOLOS | owner membuat penawaran |
| 2 | ★PW2 | owner@ | get `penawaran/pw-uji-1` | — | LOLOS | owner membaca penawaran |
| 3 | ★KD1 | kasir@ | create `penjualan/uji-v29-karcis` | `{ id: "uji-v29-karcis", tanggal: <hari ini>, jam: "10:00", jenis: "kasir_darurat_nominal", namaProduk: "(tidak tercatat — kasir darurat)", hargaTotal: 15000, caraBayar: "Tunai", namaPelanggan: "", grupNota: 1760000000000.5, oleh: "(darurat tanpa nama)", perangkat: "d-contoh-1" }` | LOLOS | karcis HP penjaga tetap masuk |
| 4 | ★KD9 | kasir@ | create `penjualan/uji-v29-karcis` | isi ★KD1 dengan `jenis: "potongan"`, `hargaTotal: -500000` | DITOLAK | kasir@ tidak bisa lagi membuat potongan minus |

## Opsional — sudah dinilai model CI & emulator

Kasus staf butuh akun uji staf aktif (U11 dari `docs/uji-rules-v7.md`: `aksesAkun/uid-uji-b`, peran ben; kasus karyawan = peran diganti karyawan; kasus
bertanda baca uang = `bacaUang: true`). Tanpa itu cukup percaya bukti emulator di bawah (mesin rules yang sama dengan server). Isi karcis ★KD = isi ★KD1 dengan
ubahan yang disebut; karcis tuts kemasan = `jenis: "kemasan"`, `namaProduk`, `ukuranKemasan: 5`, `jumlahUnit: 1`, `totalKg: 5`, `hargaTotal: 76000`,
`hppTotalSaatJual: 65000`, `viaDarurat: true`, `pembulatan: 250`; tuts karung = `jenis: "karung"`, `merkSumber`, `jumlahKarung: 1`, `beratKarungAcuan: 50`,
`totalKg: 50`, `hargaTotal: 700000`, `hppTotalSaatJual: 640000`, `viaDarurat: true`. Bercap = `capServer` = jam server (hanya emulator; Playground tidak bisa).

| Kasus | Akun | Operasi · jalur | Isi | Wajib |
|---|---|---|---|---|
| ★PW3 | owner@ | update `penawaran/pw-uji-1` | owner menandai penawaran terkirim | LOLOS |
| ★PW4 | owner@ | list `penawaran` | owner mendengar seluruh koleksi penawaran | LOLOS |
| ★PW5 | owner@ | delete `penawaran/pw-uji-1` | owner menghapus penawaran | LOLOS |
| ★PW6 | Penjaga laci | get `penawaran/pw-uji-1` | Penjaga laci membaca penawaran | DITOLAK |
| ★PW7 | Penjaga laci | list `penawaran` | Penjaga laci mendengar koleksi penawaran | DITOLAK |
| ★PW8 | Penjaga laci | create `penawaran/pw-uji-1` | Penjaga laci membuat penawaran atas namanya | DITOLAK |
| ★PW9 | Penjaga laci | update `penawaran/pw-uji-1` | Penjaga laci menandai penawaran diterima | DITOLAK |
| ★PW10 | Penjaga laci | delete `penawaran/pw-uji-1` | Penjaga laci menghapus penawaran | DITOLAK |
| ★PW11 | karyawan | get `penawaran/pw-uji-1` | karyawan membaca penawaran | DITOLAK |
| ★PW12 | karyawan | create `penawaran/pw-uji-1` | karyawan membuat penawaran | DITOLAK |
| ★PW13 | Penjaga laci bertanda baca uang | get `penawaran/pw-uji-1` | tanda baca uang tidak membuka penawaran | DITOLAK |
| ★PW14 | kasir@ | get `penawaran/pw-uji-1` | kasir@ membaca penawaran | DITOLAK |
| ★PW15 | akun belum terdaftar | get `penawaran/pw-uji-1` | akun belum terdaftar membaca penawaran | DITOLAK |
| ★KD2 | kasir@ | create `penjualan/uji-v29-karcis` | karcis angka polos bercap jam server (kasir-v33+) | LOLOS |
| ★KD3 | kasir@ | create `penjualan/uji-v29-karcis` | karcis tuts kemasan tanpa cap | LOLOS |
| ★KD4 | kasir@ | create `penjualan/uji-v29-karcis` | karcis tuts kemasan bercap jam server | LOLOS |
| ★KD5 | kasir@ | create `penjualan/uji-v29-karcis` | karcis tuts karung utuh tanpa cap | LOLOS |
| ★KD6 | kasir@ | create `penjualan/uji-v29-karcis` | karcis tuts karung utuh bercap jam server | LOLOS |
| ★KD7 | kasir@ | create `penjualan/uji-v29-karcis` | karcis bertanggal BESOK (jam HP sedikit lebih cepat) | LOLOS |
| ★KD8 | kasir@ | create `penjualan/uji-v29-karcis` | angka polos `hargaTotal: -500000` | DITOLAK |
| ★KD10 | kasir@ | create `penjualan/uji-v29-karcis` | karcis bertanda `dibatalkan: true` | DITOLAK |
| ★KD11 | kasir@ | create `penjualan/uji-v29-karcis` | karcis bertanggal LUSA | DITOLAK |
| ★KD12 | kasir@ | create `penjualan/uji-v29-karcis` | karcis bertanggal bulan depan | DITOLAK |
| ★KD13 | owner@ | create `penjualan/uji-v29-karcis` | owner: potongan Rp−500.000 dengan kolom koreksi (cabang owner tidak dibatasi bentuk) | LOLOS |
| ★KD14 | kasir@ | create `penjualan/uji-v29-karcis` | karcis tuts karung dengan `totalKg: -1000` (stok merek itu naik) | DITOLAK |
| ★KD15 | kasir@ | create `penjualan/uji-v29-karcis` | karcis tuts kemasan dengan `jumlahUnit: "satu"` (teks — sisa stok jadi NaN) | DITOLAK |
| ★KD16 | kasir@ | create `penjualan/uji-v29-karcis` | karcis tuts kemasan dengan `pembulatan: -250` | DITOLAK |
| ★JB1 | Penjaga laci | get `pengaturan/jenisBeras` | Penjaga laci membaca jenis beras (rak Jual tablet) | LOLOS |
| ★JB2 | karyawan | get `pengaturan/jenisBeras` | karyawan membaca jenis beras | LOLOS |
| ★JB3 | Penjaga laci | update `pengaturan/jenisBeras` | Penjaga laci mengubah jenis beras | DITOLAK |
| ★JB4 | karyawan | create `pengaturan/jenisBeras` | karyawan membuat dokumen jenis beras | DITOLAK |
| ★JB5 | Penjaga laci | get `pengaturan/keamanan` | dokumen pengaturan lain tetap owner | DITOLAK |
| ★JB6 | kasir@ | get `pengaturan/jenisBeras` | kasir@ membaca jenis beras | DITOLAK |
| ★JB7 | owner@ | update `pengaturan/jenisBeras` | owner menulis jenis beras | LOLOS |
| ★AR1 | Penjaga laci | get `jagaLog/jg-uji-1` | absen jaga buatannya sendiri (`olehUid` = uid-uji-b) | LOLOS |
| ★AR2 | karyawan | get `jagaLog/jg-uji-1` | absen jaga buatannya sendiri | LOLOS |
| ★AR3 | Penjaga laci | get `jagaLog/jg-uji-2` | absen jaga orang lain | DITOLAK |
| ★AR4 | Penjaga laci | list `jagaLog` | seluruh absen jaga (daftar) | DITOLAK |
| ★AR5 | Penjaga laci | get `fotoBukti/fb-uji-1` | foto bukti buatannya sendiri | LOLOS |
| ★AR6 | Penjaga laci | get `fotoBukti/fb-uji-2` | foto bukti orang lain | DITOLAK |
| ★AR7 | Penjaga laci | update `jagaLog/jg-uji-1` | mengubah absen jaga buatannya sendiri | DITOLAK |
| ★AR8 | Penjaga laci NONAKTIF | get `jagaLog/jg-uji-1` | akun yang sudah dinonaktifkan owner | DITOLAK |
| ★AR9 | Penjaga laci | get `jagaLog/jg-uji-9` | absen jaga yang belum ada | DITOLAK |
| ★AR10 | owner@ | get `jagaLog/jg-uji-2` | owner membaca absen jaga (tidak berubah) | LOLOS |

Di **v28**: ★PW1 sampai ★PW5 DITOLAK (koleksi `penawaran` belum punya blok, jadi tertutup untuk siapa pun); ★KD8 sampai ★KD12 dan ★KD14 sampai ★KD16 LOLOS
(kasir@ hanya dinilai bulannya); ★JB1 & ★JB2 DITOLAK (staf hanya membaca `tempatSimpan`); ★AR1, ★AR2, ★AR5 DITOLAK (absen jaga & foto bukti dibaca owner saja).
Kasus lain sama hasilnya. Kasus ★AR hanya berlaku selama commit ARS-3 terpasang.

## Bukti emulator

`alat-uji/uji_rules_emulator.py` bagian **V29** (workflow *Uji rules di emulator*, jalan otomatis di PR yang mengubah `firestore.rules`; TIDAK dijalankan di Mac
owner): semua kasus di atas atas `firestore.rules` (v29) dan atas `firestore.rules.v28` — yang berbeda wajib persis ★PW1–★PW5, ★KD8–★KD12, ★KD14–★KD16, ★JB1, ★JB2 (+ ★AR1, ★AR2, ★AR5
selama commit ARS-3 terpasang) — plus kontrol (blok penawaran dicabut / dilonggarkan, potongan kasir@ dicabut atau syaratnya dilonggarkan, baca jenisBeras
dicabut / diperluas; selama ARS-3 terpasang juga: baris get milik sendiri dicabut, olehUid tidak dibandingkan, get jadi read, akun nonaktif ikut membaca →
kasus sasarannya wajib berbalik). Tanggal besok / lusa / bulan depan digeser ke jam runner. Semua kasus v28 sampai v7 lama tetap dijalankan atas v29 dan wajib sama hasilnya
(★A1 & S-A1 v7 kini berisi karcis berbentuk HP penjaga — `jenis` & `caraBayar` — hasilnya tetap LOLOS). Di Mac: `python3 alat-uji/uji_rules_emulator.py --periksa`
(model + jangkar kontrol V29, tanpa emulator), `python3 alat-uji/periksa_rules.py` (bentuk, salinan persis potongan kasir@, cermin `akses.js`, model ★PW ★KD ★JB, + ★AR selama ARS-3 terpasang)
dan `python3 alat-uji/uji_rules_kasir_karcis.py` (penafsir mini atas semua bentuk karcis + karcis HP penjaga di cadangan toko, lokal saja).

## Hasil Playground & terbit

**TERBIT 10 Des 2026 ± 08.24 WIB** (riwayat versi Console), atas perintah owner, sebelum PR #253 digabung.

- Isi yang diterbitkan: sidik SHA-256 `bb95e490…`, 109.897 byte = `firestore.rules` di main sesudah #253 (dibandingkan langsung dari isi editor Console
  sebelum dan sesudah Publish). Versi sebelumnya di Console = v28 (`firestore.rules.v28`: `07ac71ab…`, 102.639 byte — sidik berkas repo, isi editor
  sebelum ditempel tidak tercatat karena v29 sudah tertempel sebagai draf saat Publish diketuk).
- Bukti emulator: cek CI `rules` PR #253 (uji_rules_emulator.py --emulator) LULUS di ujung `2dec7475`.
- Playground **Wajib owner** — dijalankan SESUDAH Publish (urutan di atas meminta sebelumnya; hasilnya menilai rules yang sudah berlaku):

| # | Kasus | Wajib | Hasil Playground |
|---|---|---|---|
| 1 | ★PW1 owner create `penawaran/pw-uji-1` (dokumen kosong) | LOLOS | Simulated write allowed |
| 2 | ★PW2 owner get `penawaran/pw-uji-1` | LOLOS | Simulated read allowed |
| 3 | ★KD1 kasir@ (password) create `penjualan/uji-v29-karcis`, isi persis seperti tabel Wajib owner (hargaTotal int64, grupNota double) | LOLOS | Simulated write allowed |
| 4 | ★KD9 isi ★KD1 dengan `jenis: "potongan"`, `hargaTotal: -500000` | DITOLAK | DITOLAK — kasirBuatJual salah, lalu cabang staf berhenti dengan galat `get` aksesAkun path kosong (uid Playground kosong); galat = tolak, sama dengan server |
