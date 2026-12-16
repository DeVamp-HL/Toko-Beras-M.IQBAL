# Uji rules v31 di server — bayar bon yang rapi: tablet memperbarui halaman cek bon (DRAF 16 Des 2026)

v31 = v30 FINAL + **tepat dua ubahan di satu blok** (berkas kanonik `firestore.rules`; pembanding `firestore.rules.v30`). `alat-uji/periksa_rules.py` mencabut
balik keduanya (fungsi `stafCekBon`, empat baris list / create / update / delete blok `bonPublik`) lalu membandingkan sisanya huruf demi huruf dengan v30.

## Yang berubah v30 → v31

1. **(v31-1) `bonPublik` list: `owner()` → `owner() || staf(['ben', 'karyawan'])`** — keputusan owner 16 Des 2026 ("pakai cara yang seharusnya": pelanggan
   yang punya bon mendapat struk ber-QR halaman cek bonnya, dari perangkat mana pun). Tablet perlu tahu kode halaman tiap pelanggan untuk mencetaknya di
   struk bon & bukti bayar bon. Isinya ringkasan bon (nama tampil, sisa, nota belum lunas, riwayat terakhir) — data yang sudah dibaca staf dari buku bon.
   Yang TIDAK berubah: `get` per kode ≥ 20 huruf tanpa login (halaman cek bon di HP pelanggan); tamu, kasir@, akun belum terdaftar tetap tidak bisa mendaftar.
2. **(v31-2) `bonPublik` create & update: + `stafCekBon(['ben', 'karyawan'], kode)`** — tablet yang mencatat pembayaran bon memperbarui halaman cek bon orang
   itu saat itu juga, dan membuat halaman bagi pelanggan bon yang belum punya. Fungsi baru `stafCekBon(peranBoleh, kode)` (tepat sesudah `stafAmbilBarang`):
   - akun aktif berperan Penjaga laci / karyawan (`staf`);
   - kode dokumen 20–64 huruf dan sama dengan kolom `id`; `kunci` teks 1–80 huruf; `nama` teks ≤ 60 huruf; `sisa` angka **≥ 0**; `nota` daftar ≤ 30;
     `riwayat` daftar ≤ 12;
   - kolom **hanya** `id · kunci · nama · sisa · nota · riwayat · wa · toko · diperbarui` (`hasOnly`) — atribusi (`oleh`, `olehUid`, …) DITOLAK: dokumen ini
     dibaca tanpa login, nama & uid penulis tidak boleh ikut. Karena itu `staf()`, bukan `stafBuat()`; pembayarannya sendiri (`piutangMutasi`) tetap beratribusi.
   - **update tambahan:** `kunci` tidak boleh berganti — halaman seseorang tidak bisa dialihkan ke orang lain.
   Yang TIDAK berubah: hapus (cabut tautan) tetap owner; owner menulis seperti dulu. Di aplikasi: `akses.js` (`BACA_STAF`, `BUAT_STAF`, `UBAH_STAF`,
   `cekBonSah`) menahan kiriman tablet yang pasti ditolak; `bon-publik-logika.js` menyusun ringkasan dalam batas yang sama.
   Risiko yang diterima (menunggu owner): akun staf aktif bisa menulis ringkasan yang ISINYA salah (angka sisa keliru) untuk kode yang ada — halaman itu
   hanya tampilan, buku bon tidak ikut berubah, dan perangkat mana pun yang terbuka menimpanya lagi dengan hitungan buku bon.

**Terbitkan v31 SEBELUM kode bayar bon yang rapi tayang.** Kalau urutannya meleset (kode tayang dulu): tablet / HP staf ditolak server saat mendengar daftar
cek bon — Jual di perangkat staf memasang pita merah "koleksi ditolak server: bonPublik" tiap dibuka sampai v31 terbit & aplikasi dimuat ulang. Itu
bukan kerusakan penjualan: nota, bayar bon, bukti bayar tetap tercatat & tercetak. Selama itu struk bon & bukti bayar dari tablet memakai QR WhatsApp toko
(bukan halaman cek bon), dan halaman cek bon baru diperbarui saat perangkat owner terbuka (± 8 detik sesudah data berubah, seperti dulu).
Perangkat owner (HP / Mac) tetap jalan seperti dulu.

## Urutan (± 5 menit)

1. Console › Firestore › **Rules** — salin isi `firestore.rules` cabang ini (seluruhnya) ke editor. Periksa **baris 2 editor berbunyi
   `ATURAN FIRESTORE v31 FINAL`** — bukan v30 / aturan lain.
2. Klik **Rules Playground**, jalankan bagian **Wajib owner** di bawah (lima kasus). Hasilnya harus sama dengan kolom Wajib — terutama **★CB2** dan **★CB7**
   (Penjaga laci dengan UID tablet asli): hanya v31 yang meloloskannya. ★CB2 / ★CB7 DITOLAK = isi editor bukan v31 (atau akunnya bukan Penjaga laci
   aktif) → **jangan Publish**.
3. Klik **Publish** — sebelum kode bayar bon yang rapi digabung / tayang.
4. Sesudah tayang: muat ulang aplikasi di tablet → Jual tidak memasang pita merah; Pelanggan › Bon › "Terima bayar bon" → catat satu pembayaran → bukti
   bayar tercetak ber-QR; scan QR itu dari HP → halaman cek bon menunjukkan sisa yang baru.

## Wajib owner (5 kasus — tanpa dokumen uji; dua memakai UID akun tablet asli)

Kasus kasir@ di Playground: Authenticated, penyedia `password`, email `kasir@tokoberasmiqbal.web.app` (seperti ★A1 v7). Tamu: matikan **Authenticated**.

Kasus Penjaga laci (★CB2 & ★CB7, **pembeda v31**): Authenticated, penyedia `password`, **Firebase UID = UID akun tablet Penjaga laci yang AKTIF** (Console ›
Authentication, kolom *User UID*), email apa saja selain owner@ / kasir@. Playground membaca `aksesAkun/<UID itu>` yang sungguhan lewat `get()`, jadi tidak
perlu dokumen uji, dan Playground tidak menulis apa pun. **UID asli jangan disalin ke repo / catatan ini** — di bagian Hasil cukup tulis "UID tablet
Penjaga laci". Di v30 kedua kasus ini DITOLAK; kasus Wajib lain hasilnya sama di v30 & v31.

Isi contoh (nama & angka CONTOH, bukan data toko): `{ id: "Kb7Qp2Xz9LmN4rT8vW1yZa", kunci: "bu contoh", nama: "Bu Contoh", sisa: 150000, nota: [], riwayat: [],
wa: "", toko: "Toko Beras M.IQBAL", diperbarui: "2026-12-16T03:00:00.000Z" }` — `nota` & `riwayat` bertipe **array** (boleh kosong), `sisa` bertipe **number**.

| # | Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|---|
| 1 | ★CB1 | owner@ | create `bonPublik/Kb7Qp2Xz9LmN4rT8vW1yZa` | isi contoh | LOLOS | owner menulis ringkasan seperti dulu (bentuk baru: + riwayat, wa) |
| 2 | ★CB2 | Penjaga laci (UID tablet asli) | create `bonPublik/Kb7Qp2Xz9LmN4rT8vW1yZa` | isi contoh | LOLOS | **pembeda v31** (di v30 DITOLAK): tablet membuat / memperbarui halaman cek bon |
| 3 | ★CB7 | Penjaga laci (UID tablet asli) | list `bonPublik` (jalur `bonPublik/Kb7Qp2Xz9LmN4rT8vW1yZa`, jenis simulasi **list**) | — | LOLOS | **pembeda v31** (di v30 DITOLAK): tablet tahu kode halaman tiap pelanggan |
| 4 | ★CB9 | kasir@ | create `bonPublik/Kb7Qp2Xz9LmN4rT8vW1yZa` | isi contoh | DITOLAK | kasir@ (HP kasir darurat) tidak menyentuh cek bon |
| 5 | ★CB12 | tamu (tanpa login) | create `bonPublik/Kb7Qp2Xz9LmN4rT8vW1yZa` | isi contoh | DITOLAK | siapa pun di internet tidak bisa menulis halaman cek bon |

## Opsional — sudah dinilai model CI & emulator

Kasus di bawah dinilai `alat-uji/periksa_rules.py` (penafsir mini, tiap dorongan) dan `alat-uji/uji_rules_emulator.py` (emulator Firestore di runner) atas
`firestore.rules` (v31) dan atas `firestore.rules.v30` — yang berbeda persis ★CB2, ★CB3, ★CB4, ★CB7, ★CB8. "Isi contoh" = dokumen di atas + satu baris nota
& dua baris riwayat contoh.

| Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|
| ★CB3 | karyawan | create `bonPublik/<kode>` | isi contoh | LOLOS | HP karyawan yang mencatat pembayaran ikut memperbarui (v30: DITOLAK) |
| ★CB4 | Penjaga laci | update `bonPublik/<kode>` (sudah ada, orang yang sama) | isi contoh, `sisa: 100000` | LOLOS | sisa turun sesudah bayar (v30: DITOLAK) |
| ★CB5 | Penjaga laci | update `bonPublik/<kode>` (sudah ada) | `kunci: "pak lain"`, `nama: "Pak Lain"` | DITOLAK | halaman seseorang tidak bisa dialihkan ke orang lain |
| ★CB6 | Penjaga laci | delete `bonPublik/<kode>` | — | DITOLAK | cabut tautan tetap owner |
| ★CB8 | karyawan | list `bonPublik` | — | LOLOS | HP karyawan tahu kode halaman (v30: DITOLAK) |
| ★CB10 | kasir@ | list `bonPublik` | — | DITOLAK | kasir@ tidak mendaftar cek bon |
| ★CB11 | akun belum terdaftar | create `bonPublik/<kode>` | isi contoh | DITOLAK | akun tanpa `aksesAkun` aktif tidak menulis apa pun |
| ★CB13 | tamu | list `bonPublik` | — | DITOLAK | daftar kode tidak terbuka untuk umum |
| ★CB14 | tamu | get `bonPublik/<kode>` | — | LOLOS | halaman cek bon di HP pelanggan — tidak berubah |
| ★CB15 | Penjaga laci | create `bonPublik/Kb7Qp2Xz9L` (kode 10 huruf) | isi contoh, `id` kode pendek itu | DITOLAK | kode pendek bisa ditebak |
| ★CB16 | Penjaga laci | create `bonPublik/<kode>` | `id` bukan kode dokumennya | DITOLAK | id = kode |
| ★CB17 | Penjaga laci | create `bonPublik/<kode>` | + kolom `catatan` | DITOLAK | kolom dibatasi |
| ★CB18 | Penjaga laci | create `bonPublik/<kode>` | + `oleh`, `olehUid` | DITOLAK | nama & uid penulis tidak boleh terbaca tanpa login |
| ★CB19 | Penjaga laci | create `bonPublik/<kode>` | `sisa: "150000"` (teks) | DITOLAK | sisa wajib angka |
| ★CB20 | Penjaga laci | create `bonPublik/<kode>` | `sisa: -1` | DITOLAK | sisa ≥ 0 |
| ★CB21 | Penjaga laci | create `bonPublik/<kode>` | `riwayat` 13 baris | DITOLAK | batas 12 |
| ★CB22 | Penjaga laci | create `bonPublik/<kode>` | `nota: "tidak ada"` | DITOLAK | nota wajib daftar |
| ★CB23 | Penjaga laci | create `bonPublik/<kode>` | `nota` 31 baris | DITOLAK | batas 30 |
| ★CB24 | Penjaga laci | create `bonPublik/<kode>` | `nama` 61 huruf | DITOLAK | batas 60 |
| ★CB25 | Penjaga laci | create `bonPublik/<kode>` | `kunci: ""` | DITOLAK | kunci pelanggan wajib ada |
| ★CB26 | Penjaga laci NONAKTIF | create `bonPublik/<kode>` | isi contoh | DITOLAK | akun dimatikan owner tidak menulis |
| ★CB27 | Penjaga laci NONAKTIF | list `bonPublik` | — | DITOLAK | akun dimatikan owner tidak membaca |
| ★CB28 | owner@ | delete `bonPublik/<kode>` | — | LOLOS | cabut tautan |
| ★CB29 | owner@ | list `bonPublik` | — | LOLOS | tidak berubah |
| ★CB30 | Penjaga laci | update `bonPublik/<kode>` (sudah ada) | + kolom `catatan` | DITOLAK | pembaruan pun dibatasi bentuknya |
| ★CB31 | tamu | get `bonPublik/abc123` | — | DITOLAK | kode pendek (tebakan) — tidak berubah |

## Hasil Playground & terbit

**TERBIT 16 Des 2026 ± 09.27 WIB** (atas perintah owner; Playground & Publish dijalankan Claude lewat Chrome owner). Isi editor sebelum Publish = `firestore.rules`
cabang `fitur/bayar-bon-rapi` (SHA-256 berawalan `a152930d`, 118.216 byte, baris 2 `ATURAN FIRESTORE v31 FINAL`); sesudah halaman dimuat ulang, rules yang
terbit = sidik yang sama. Sebelumnya terpasang v30 (`c38c0998`).

Hasil (daftar, bukan tabel — tabel ★CB di atas tetap satu-satunya sumber kolom Wajib yang dibaca `periksa_rules.py`):
- ★CB1 · owner@ → LOLOS ("Simulated write allowed") — sesuai Wajib.
- ★CB2 · UID tablet Penjaga laci (aktif, peran ben) → LOLOS ("Simulated write allowed") — pembeda v31, sesuai Wajib.
- ★CB7 · **tidak bisa disimulasikan**: Playground Des 2026 hanya punya jenis get / create / update / delete (tanpa list). Dibuktikan emulator CI (PR, job
  `rules`, bagian V31: staf list → LOLOS) — sesuai Wajib.
- ★CB9 · kasir@ (UID contoh tanpa aksesAkun) → "Error running simulation — Null value error" di `akun()` = ditolak server — sesuai Wajib.
- ★CB12 · tamu (Authenticated mati) → "Simulated write denied" — sesuai Wajib.

Dokumen yang dibangun di Playground: isi contoh di atas (`nota` & `riwayat` berisi satu teks kosong — bentuk bawaan isian daftar Playground; tetap daftar ≤ 30 / ≤ 12).
