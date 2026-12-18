# Uji rules v32 di server — peran bernama jabatan, fase 1 dari 3 (DRAF 18 Des 2026)

v32 = v31 FINAL + **tepat satu fungsi baru dan enam pemakaiannya** (berkas kanonik `firestore.rules`; pembanding `firestore.rules.v31`).
`alat-uji/periksa_rules.py` mencabut balik keduanya (fungsi `peranTermasuk`, enam baris yang memakainya) lalu membandingkan sisanya huruf demi huruf dengan v31.

## Yang berubah v31 → v32

1. **(v32-1) `peranTermasuk(p, daftar) = p in daftar || (p == 'penjagaLaci' && 'ben' in daftar)`**, tepat sesudah `aktifDengan`. Keputusan owner 18 Des 2026:
   id peran `'ben'` memakai nama orang (UTANG yang dicatat owner 24 Sep). Id baru memakai nama jabatan, `'penjagaLaci'`. Nama tampil "Penjaga laci" tetap.
   `'karyawan'` TIDAK diganti karena itu nama golongan. Fungsi ini dipakai di enam tempat yang dulu membandingkan peran langsung:
   - `aktifDengan`: semua `staf(...)` / `stafBuat(...)` / fungsi staf lain;
   - `hakDari` (hak foto nota) dan `bacaUangDari` (Ringkas hari ini);
   - `stafJaga`: kolom `peran` absen jaga;
   - `stafBuatJual`: daftar peran jual Kredit;
   - `aksesAkun` create / update: peran yang ditulis owner.

   Akibatnya, **di setiap daftar peran yang memuat `'ben'`, akun berperan `'penjagaLaci'` mendapat hak yang SAMA PERSIS**: tidak ada hak yang bertambah atau
   berkurang, dan tidak ada `get()` tambahan. Akun lama (`'ben'`) tetap jalan seperti dulu. `'karyawan'` tidak berubah, salah eja (`'penjagalaci'`) ditolak, dan
   aksesAkun tetap tidak pernah bisa berperan owner. Daftar peran di rules sengaja tetap ber-`'ben'` sampai v33, supaya aliasnya ada di SATU tempat.

**Bukti "sama persis" (model CI):** `periksa_rules.py` menilai ulang SETIAP kasus model v7–v31 dengan akun & absen ber-id `'penjagaLaci'` (kembaran). Hasilnya wajib
sama dengan akun ber-`'ben'`, termasuk jumlah access call. Kasus yang sama atas v31 dan v32 juga wajib sama untuk akun lama. Emulator mengulang kasus ★PJ di runner.

**Terbitkan v32 SEBELUM kode peran bernama jabatan tayang.** Kalau urutannya meleset (kode tayang dulu): aplikasi baru menulis id `'penjagaLaci'` di absen jaga,
dan server v31 menolaknya. Absen tertahan di Antrean kirim (Menu › Toko ini › Perangkat & antrean). Simpan akun berperan Penjaga laci dari Menu ditolak dengan kabar
"rules v32 belum terbit", begitu juga tombol "Rapikan nama peran". Bukan kerusakan penjualan: selama data belum dirapikan, akun tablet masih berperan `'ben'`,
jadi nota, bon, hitung laci, foto nota, dan catatan lain tetap masuk.

## Tiga fase (tablet Penjaga laci tidak boleh kehilangan akses di tengah jalan)

1. **Fase 1 (v32 + kode):** terbitkan v32 → gabung kode. Aplikasi membaca id lama & baru lewat `akses.js` `peranKanon`, dan semua daftar & bawaan memakai id jabatan.
   Fungsi server `kabarPatuh` mencari `peran in ['ben', 'penjagaLaci']`, dipasang owner lewat `functions/pasang.sh` di Cloud Shell.
2. **Fase 2 (owner, malam sesudah tutup, BUKAN 18 Des 2026):** unduh cadangan manual dulu, lalu Menu › Toko ini › Peran & persetujuan › **Rapikan nama peran**
   (dua ketukan). Data hidup ditulis ulang: `aksesAkun.peran`, `aturanToko/peran` (hak, hakTablet, jatahBen → jatahPenjagaLaci, bawahModal, operator). Riwayat
   (`jagaLog`, `persetujuan`) dan cadangan TIDAK ditulis ulang, tetapi dibaca lewat penerjemah. Idempoten: sesudah rapi, kartunya hilang dan tidak ada yang ditulis.
   Di kartu Akun terdaftar ada tombol "ganti nama": akun tablet bersama jadi **"POS + Kasir"**, dan layar masuk tablet menampilkan "AKUN TABLET · POS + KASIR".
   Sesudahnya masuk ulang di tablet, lalu cek jual tunai, jual bon, hitung laci, foto nota, pengingat tablet, buku pegangan, dan absen jaga.
3. **Fase 3 (rules v33, beberapa hari sesudah fase 2 stabil):** `'ben'` dibuang dari rules (daftar peran jadi ber-`'penjagaLaci'`, `peranTermasuk` dicabut). Baris UTANG
   di kepala `firestore.rules` & `akses.js` dihapus. Penerjemah `peranKanon` tetap ada untuk riwayat & cadangan lama. Catatan ujinya: `docs/uji-rules-v33.md` (belum ada).

## Urutan (± 5 menit)

1. Console › Firestore › **Rules**: salin isi `firestore.rules` cabang ini (seluruhnya) ke editor. Periksa **baris 2 editor berbunyi
   `ATURAN FIRESTORE v32 FINAL`**, bukan v31 / aturan lain.
2. Klik **Rules Playground**, lalu jalankan bagian **Wajib owner** di bawah (lima kasus). Hasilnya harus sama dengan kolom Wajib, terutama **★PJ1**: hanya v32 yang
   meloloskan akun berperan `penjagaLaci`. ★PJ1 DITOLAK = isi editor bukan v32 → **jangan Publish**.
3. Klik **Publish** sebelum kode peran bernama jabatan digabung / tayang.
4. Sesudah tayang: muat ulang aplikasi di tablet → PIN → jual satu nota tunai, lalu lihat Antrean kirim kosong (absen jaga ber-id baru masuk).

## Wajib owner (5 kasus — tanpa dokumen uji; satu memakai UID akun tablet asli)

Kasus kasir@ di Playground: Authenticated, penyedia `password`, email `kasir@tokoberasmiqbal.web.app`. Owner: email `owner@tokoberasmiqbal.web.app`.
Kasus Penjaga laci (★PJ4): Authenticated, **Firebase UID = UID akun tablet Penjaga laci yang AKTIF** (Console › Authentication, kolom *User UID*). Playground membaca
`aksesAkun/<UID itu>` yang sungguhan (masih berperan `ben` sebelum fase 2). **UID asli jangan disalin ke repo / catatan ini.**

Isi akun contoh (CONTOH, bukan data toko): `{ id: "uid-contoh-pj", uid: "uid-contoh-pj", nama: "POS + Kasir", email: "pos.contoh@contoh.com", peran: "penjagaLaci",
aktif: true }` dengan `aktif` bertipe **boolean**. Playground tidak menulis apa pun. Nota contoh ★PJ4: `{ id: "uji-v32-jual", tanggal: "<hari ini YYYY-MM-DD>",
hargaTotal: 1000, caraBayar: "Tunai", olehUid: "<UID yang sama dengan kolom Firebase UID>" }`.

| # | Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|---|
| 1 | ★PJ1 | owner@ | create `aksesAkun/uid-contoh-pj` | akun contoh | LOLOS | **pembeda v32** (di v31 DITOLAK): owner menulis akun berperan jabatan |
| 2 | ★PJ2 | owner@ | create `aksesAkun/uid-contoh-pj` | akun contoh, `peran: "ben"` | LOLOS | masa peralihan: id lama tetap diterima sampai v33 |
| 3 | ★PJ3 | owner@ | create `aksesAkun/uid-contoh-pj` | akun contoh, `peran: "owner"` | DITOLAK | akun tidak pernah bisa jadi owner |
| 4 | ★PJ4 | Penjaga laci (UID tablet asli) | create `penjualan/uji-v32-jual` | nota contoh | LOLOS | tablet yang belum dirapikan tetap jualan seperti dulu |
| 5 | ★PJ5 | kasir@ | create `aksesAkun/uid-contoh-pj` | akun contoh | DITOLAK | hanya owner yang menulis akun |

## Opsional — sudah dinilai model CI & emulator

Kasus di bawah dinilai `alat-uji/periksa_rules.py` (penafsir mini, tiap dorongan) dan `alat-uji/uji_rules_emulator.py` (emulator Firestore di runner). Keduanya
menilai atas `firestore.rules` (v32) dan atas `firestore.rules.v31`; yang berbeda tepat ★PJ1, ★PJ6, ★PJ7, ★PJ9, ★PJ10, ★PJ11, ★PJ13, ★PJ15, ★PJ16.
"Akun penjagaLaci" = `aksesAkun/<uid>` berperan `penjagaLaci`, aktif.

| Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|
| ★PJ6 | akun penjagaLaci | create `penjualan/<id>` | nota tunai | LOLOS | sama dengan Penjaga laci lama (v31: DITOLAK) |
| ★PJ7 | akun penjagaLaci | create `penjualan/<id>` | nota `caraBayar: "Kredit"` | LOLOS | jual bon tetap hak Penjaga laci (v31: DITOLAK) |
| ★PJ8 | karyawan | create `penjualan/<id>` | nota `caraBayar: "Kredit"` | DITOLAK | karyawan tetap tidak menjual bon |
| ★PJ9 | akun penjagaLaci | get `strukKeluar/<id>` | — | LOLOS | baca staf (Penjaga laci & karyawan) (v31: DITOLAK) |
| ★PJ10 | akun penjagaLaci | get `aturanToko/tutupHari` | — | LOLOS | bacaan khusus Penjaga laci (v31: DITOLAK) |
| ★PJ11 | akun penjagaLaci bertanda `bacaUang` | get `pengeluaranHarian/<id>` | — | LOLOS | Ringkas hari ini tetap jalan (v31: DITOLAK) |
| ★PJ12 | akun penjagaLaci tanpa tanda | get `pengeluaranHarian/<id>` | — | DITOLAK | uang tetap butuh tanda owner |
| ★PJ13 | akun penjagaLaci bertanda `hakFotoNota` | get `fotoBon/<id>` | — | LOLOS | foto nota tetap jalan (v31: DITOLAK) |
| ★PJ14 | akun penjagaLaci tanpa tanda | get `fotoBon/<id>` | — | DITOLAK | foto nota tetap butuh tanda owner |
| ★PJ15 | Penjaga laci lama (`ben`) | create `jagaLog/<id>` | absen `peran: "penjagaLaci"` | LOLOS | absen dari aplikasi baru sebelum data dirapikan (v31: DITOLAK) |
| ★PJ16 | akun penjagaLaci | create `jagaLog/<id>` | absen `peran: "penjagaLaci"` | LOLOS | absen sesudah data dirapikan (v31: DITOLAK) |
| ★PJ17 | akun penjagaLaci | create `jagaLog/<id>` | absen `peran: "kasir"` | DITOLAK | peran absen yang tidak dikenal |
| ★PJ18 | akun penjagaLaci NONAKTIF | create `penjualan/<id>` | nota tunai | DITOLAK | akun dimatikan owner tidak menulis |
| ★PJ19 | akun berperan `penjagalaci` (salah eja) | create `penjualan/<id>` | nota tunai | DITOLAK | alias hanya untuk id yang persis |
| ★PJ20 | akun yang dokumennya berperan `owner` | create `penjualan/<id>` | nota tunai | DITOLAK | peran owner hanya lewat email |
| ★PJ21 | owner@ | create `aksesAkun/<uid>` | akun contoh, `peran: "karyawan"` | LOLOS | karyawan tidak berubah |
| ★PJ22 | owner@ | create `aksesAkun/<uid>` | akun contoh, `peran: "penjagalaci"` | DITOLAK | salah eja ditolak |

## Hasil Playground & terbit

**TERBIT 19 Des 2026 ± 02.49 WIB** (riwayat versi Console: "Today • 2:49 AM"), atas perintah owner ("terbitkan rulesnya"). Urutannya meleset dari
rencana: kode peran bernama jabatan (#269) sudah digabung lebih dulu, owner 19 Des. Selama jeda itu yang ditolak server hanya absen jaga ber-id baru dan
tombol owner yang menulis peran `penjagaLaci` (lihat "Yang berubah"); jualan tetap jalan.

- Isi yang diterbitkan: sidik SHA-256 `fcc83a64…`, 120.926 byte = `firestore.rules` di main `5ebd19d0` (diunduh dari GitHub ke editor Console, dicocokkan
  sidiknya sebelum Playground, sebelum Publish, dan sesudah halaman dimuat ulang). Baris 2 editor: `ATURAN FIRESTORE v32 FINAL`. Versi sebelumnya di Console
  = v31 (`a152930d…`, 118.216 byte — dibaca dari editor sebelum v32 ditempel).
- Akun Penjaga laci: satu-satunya dokumen `aksesAkun` (aktif, peran `ben`) — UID-nya tidak dicatat di sini.
- Playground **Wajib owner** — dijalankan SEBELUM Publish atas isi editor v32 (belum terbit). Penyedia `password`; `aktif` bertipe boolean, `hargaTotal`
  int64; `tanggal` 2026-12-19. Dokumen akun contoh berisi `uid`, `peran`, `aktif` (kolom yang dinilai rules).

| # | Kasus | Wajib | Hasil Playground |
|---|---|---|---|
| 1 | ★PJ1 owner@ create `aksesAkun/uid-contoh-pj`, `peran: "penjagaLaci"` | LOLOS | Simulated write allowed (pembeda v32) |
| 2 | ★PJ2 owner@ create `aksesAkun/uid-contoh-pj`, `peran: "ben"` | LOLOS | Simulated write allowed |
| 3 | ★PJ3 owner@ create `aksesAkun/uid-contoh-pj`, `peran: "owner"` | DITOLAK | Simulated write denied |
| 4 | ★PJ4 Penjaga laci (UID tablet asli) create `penjualan/uji-v32-jual`, nota tunai | LOLOS | Simulated write allowed (membaca `aksesAkun` asli berperan `ben`) |
| 5 | ★PJ5 kasir@ create `aksesAkun/uid-contoh-pj`, `peran: "penjagaLaci"` | DITOLAK | Simulated write denied |

Playground tidak menulis apa pun; tidak ada dokumen uji yang perlu dihapus.
