# Uji rules v28 di server — pengingat dibaca Penjaga laci (DRAF 3 Des 2026, K34)

v28 = v27 FINAL + **satu baris baca yang diperluas di blok `pengingat`** (berkas kanonik `firestore.rules`; pembanding `firestore.rules.v27`). Tidak ada fungsi
baru, tidak ada blok baru, tidak ada yang lain berubah — `alat-uji/periksa_rules.py` mencabut balik ubahan itu lalu membandingkan sisanya huruf demi huruf dengan v27.

## Yang berubah v27 → v28

1. **(v28-1) `pengingat` read: + Penjaga laci (`staf(['ben'])`)** — keputusan owner 2 Des 2026 (butir sistem-lonceng · SL-4): pengingat **diselesaikan dan ditunda
   owner saja**. Dulu tablet melihat tombol SELESAI / tunda / kirim WA yang selalu ditolak server (tulis pengingat = owner), dan pengingat yang sudah dibereskan
   owner tidak hilang di tablet karena tablet tidak boleh membaca keadaannya. Sekarang:
   - read: owner, atau Penjaga laci yang aktif **untuk dokumen bertanda `tablet: true` saja** — tablet Penjaga laci mendengar koleksi `pengingat` dengan saringan
     `tablet == true`, jadi yang sudah selesai / ditunda owner ikut hilang dari lonceng dan lembar Pengingat tablet. **Karyawan TIDAK**, akun nonaktif tidak, kasir@ tidak;
   - tulis (selesai / tunda / WA hari ini) & hapus: **tetap owner saja**. Di aplikasi, tombolnya di tablet diganti kalimat "Pengingat ini diselesaikan atau
     ditunda owner. Kalau sudah beres, kabari owner lewat Obrolan di lonceng." dan penangannya menolak akun bukan owner sebelum menyusun dokumen.

**Ditutup lebih rapat (owner 3 Des 2026):** yang terbaca Penjaga laci hanya dokumen `pengingat` bertanda `tablet: true` (jenis, tanggal jatuh, kalimat pengingat,
catatan owner saat menyelesaikan, jumlah tunda). Tanda itu ditulis aplikasi owner tiap kali menyelesaikan / menunda / mengirim WA, menurut jenisnya
(`sistem-logika.js` `SS_PENGINGAT_TABLET` = jenis yang tablet hitung sendiri). Pengingat yang dihitung untuk owner saja — **pajak, setor ke bank & cocok rekening,
peringatan uang (anggaran, susut, modal per kg, harga minimum, untung per kg, kas), selisih laci, opname kejutan** — bertanda `tablet: false`, jadi server menolaknya
untuk akun tablet, juga kalau tabletnya dioprek dengan alat developer. Pendengar tablet **wajib** menyaring `tablet == true`: rules bukan penyaring, kueri tanpa
saringan ditolak utuh (★PG15). Dokumen lama yang ditulis sebelum tanda ini ada (tanpa kolom `tablet`) juga tertutup bagi tablet (★PG14); yang jenisnya untuk tablet
diberi tanda lewat pembetulan data K35 sesudah kode tayang.

**Terbitkan v28 SEBELUM kode K34 tayang** (cabang `perbaikan/paket-abc`, PR #246, digabung). Kalau urutannya meleset (kode tayang dulu), pendengar `pengingat` di tablet
Penjaga laci ditolak server dan itu **terlihat di layar Jual tablet**: di bawah judul Jual muncul **pita merah `koleksi ditolak server: pengingat`** (kalimat yang
sama di baris bawah judul Jual dan di lembar akun), menetap tiap Jual dibuka sampai v28 terbit dan aplikasi tablet dimuat ulang; juga disebut di Menu › Toko ini ›
Perangkat & antrean. **Pita itu bukan kerusakan penjualan**: nota tetap tercatat dan terkirim, hanya keadaan pengingat yang tidak terbaca (pengingat yang sudah
dibereskan owner tetap tampil di lonceng tablet). Pita itu muncul → terbitkan v28 (urutan di bawah), lalu muat ulang tablet. Karyawan tidak kena (tidak mendengar
`pengingat`).

## Urutan (± 5 menit)

1. Console › Firestore › **Rules** — salin isi `firestore.rules` cabang ini (seluruhnya) ke editor.
2. Klik **Rules Playground**, jalankan bagian **Wajib owner** di bawah (dua kasus). Hasilnya harus sama dengan kolom Wajib.
3. Klik **Publish** — sebelum kode K34 digabung / tayang.
4. Sesudah tayang: buka tablet Penjaga laci → Menu › Toko ini › Perangkat & antrean tidak menyebut `pengingat` ditolak; pengingat yang lu selesaikan di HP hilang
   dari lonceng tablet.

## Wajib owner (2 kasus — tanpa dokumen uji staf)

| # | Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|---|
| 1 | ★PG1 | owner@ | get `pengingat/pg-uji-1` | — | LOLOS | owner tetap membaca pengingat |
| 2 | ★PG2 | owner@ | create `pengingat/pg-uji-1` | keadaan pengingat (dokumen kosong — owner tidak dibatasi bentuk) | LOLOS | owner tetap menyelesaikan / menunda |

## Opsional — sudah dinilai model CI & emulator

Kasus staf butuh akun uji staf aktif (U11 dari `docs/uji-rules-v7.md`: `aksesAkun/uid-uji-b`, peran ben; kasus karyawan = peran diganti karyawan; kasus nonaktif =
`aktif: false`). Tanpa itu cukup percaya bukti emulator di bawah (mesin rules yang sama dengan server).

| Kasus | Akun | Operasi · jalur | Isi | Wajib |
|---|---|---|---|---|
| ★PG3 | Penjaga laci | get `pengingat/pg-uji-1` | Penjaga laci membaca keadaan pengingat | LOLOS |
| ★PG4 | Penjaga laci | list `pengingat` where `tablet == true` | Penjaga laci mendengar pengingat bertanda tablet (pendengar tablet) | LOLOS |
| ★PG5 | karyawan | get `pengingat/pg-uji-1` | karyawan membaca pengingat | DITOLAK |
| ★PG6 | karyawan | list `pengingat` | karyawan mendengar seluruh koleksi pengingat | DITOLAK |
| ★PG7 | Penjaga laci nonaktif | get `pengingat/pg-uji-1` | Penjaga laci NONAKTIF membaca pengingat | DITOLAK |
| ★PG8 | Penjaga laci | create `pengingat/pg-uji-1` | Penjaga laci menyelesaikan pengingat (create) | DITOLAK |
| ★PG9 | Penjaga laci | update `pengingat/pg-uji-1` | Penjaga laci menunda pengingat (update) | DITOLAK |
| ★PG10 | Penjaga laci | delete `pengingat/pg-uji-1` | Penjaga laci menghapus pengingat | DITOLAK |
| ★PG11 | kasir@ | get `pengingat/pg-uji-1` | kasir@ membaca pengingat | DITOLAK |
| ★PG12 | akun belum terdaftar | get `pengingat/pg-uji-1` | akun belum terdaftar membaca pengingat | DITOLAK |
| ★PG13 | Penjaga laci | get `pengingat/pg-uji-2` | Penjaga laci membaca pengingat KHUSUS OWNER (pajak, `tablet: false`) | DITOLAK |
| ★PG14 | Penjaga laci | get `pengingat/pg-uji-3` | Penjaga laci membaca pengingat LAMA tanpa kolom `tablet` | DITOLAK |
| ★PG15 | Penjaga laci | list `pengingat` (tanpa saringan) | Penjaga laci mendengar koleksi pengingat tanpa saringan tablet | DITOLAK |
| ★PG16 | owner@ | list `pengingat` (tanpa saringan) | owner mendengar seluruh koleksi pengingat | LOLOS |

Di **v27** kasus ★PG3 dan ★PG4 DITOLAK (`pengingat` owner saja); kasus lain sama hasilnya.

## Bukti emulator

`alat-uji/uji_rules_emulator.py` bagian **V28** (workflow *Uji rules di emulator*, jalan otomatis di PR yang mengubah `firestore.rules`): keenam belas kasus di atas
atas `firestore.rules` (v28) dan atas `firestore.rules.v27` — yang berbeda wajib persis ★PG3 & ★PG4 — plus kontrol (ubahan v28 dirusak → kasus sasarannya wajib
berbalik). Semua kasus v27 sampai v7 lama tetap dijalankan atas v28 dan wajib sama hasilnya. Di Mac: `python3 alat-uji/uji_rules_emulator.py` (model + jangkar
kontrol V28, tanpa emulator) dan `python3 alat-uji/periksa_rules.py` (bentuk, cermin `akses.js`, model ★PG).

## Hasil Playground & terbit

**TERBIT 3 Des 2026 08.12 WIB** (Console › Firestore › Rules, riwayat versi "Today • 8:12 AM"), atas izin owner ("Lanjut terbitin"), sesudah CI commit `de71b7b`
hijau semua (termasuk *Uji rules di emulator*: keenam belas kasus ★PG + kontrol V28).

- Isi editor SEBELUM ditempel = v27 persis (SHA-256 berawalan `2bf063ec`, 100.631 byte = `firestore.rules.v27`).
- Isi yang ditempel = `firestore.rules` commit `de71b7b` (SHA-256 berawalan `07ac71ab`, 102.639 byte), dicocokkan lagi di editor sebelum Playground dan sebelum Publish.
- ★PG1 owner@ get `pengingat/pg-uji-1` → **Simulated read allowed** (LOLOS, sesuai Wajib).
- ★PG2 owner@ create `pengingat/pg-uji-1` (dokumen kosong) → **Simulated write allowed** (LOLOS, sesuai Wajib).
- Sesudah Publish halaman dimuat ulang: rules di server = `07ac71ab`, 102.639 byte, baris 2 `ATURAN FIRESTORE v28 FINAL`, tanpa "unpublished changes".
- Kasus staf (★PG3–★PG16) tidak diulang di Playground (butuh akun uji staf & dokumen uji); dinilai emulator di CI.
