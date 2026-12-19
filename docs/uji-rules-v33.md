# Uji rules v33 di server — retur dari tablet Penjaga laci (DRAF 19 Des 2026)

v33 = v32 FINAL + **tepat tiga fungsi baru dan tiga sambungan create** (berkas kanonik `firestore.rules`; pembanding `firestore.rules.v32`).
`alat-uji/periksa_rules.py` mencabut balik keduanya (fungsi `stafBuatRetur`, `stafKarantinaRetur`, `stafReturBon`; sambungan create retur, karantina,
piutangMutasi) lalu membandingkan sisanya huruf demi huruf dengan v32.

## Yang berubah v32 → v33

Keputusan owner 19 Des 2026 (hak retur dibuka untuk Penjaga laci): Penjaga laci boleh mencatat retur yang **menunjuk nota** dan memasukkan barang retur yang rusak ke
karantina. Retur **tanpa nota** (nominal uang kembali diketik tangan) tetap owner. Karyawan tidak mendapat hak retur.

1. **(v33-1) create `retur`: + `stafBuatRetur(['ben'])`** dengan tanggal dalam masa tenggang (`tglStaf`). Bentuknya dibatasi: `notaAsalId` terisi, bukan
   `tanpaNota`, `penyelesaian` salah satu dari `refund` (uang kembali), `potongBon` (nota bon memotong bonnya), `tukar` (lahir bersama nota penggantinya), dan
   tanpa tanda pengganti tukar yatim (`penggantiDikonfirmasi`). Update & delete retur tetap owner.
2. **(v33-2) `karantina`: `allow write: if owner()` dipecah** → create `owner() || stafKarantinaRetur(['ben'])`, update & delete `owner()`. Dari tablet hanya
   bentuk asal retur: `asalRetur: true`, `statusTindakan: "belum_diputuskan"`. Keputusan barang karantina (dijual lagi, dibuang) tetap owner.
3. **(v33-3) create `piutangMutasi`: + `stafReturBon(['ben'])`**: retur nota bon memotong bon pembeli — tipe `retur`, `returId` angka > 0 atau teks terisi (id retur dari aplikasi berupa angka), `nominal` angka > 0.
   Tipe lain (hapus buku, saldo awal, koreksi) tetap owner; tipe `bayar` tetap Penjaga laci & karyawan.

Di aplikasi: kisi Menu › Toko ini › Peran & persetujuan mendapat baris **Retur barang dari nota** (bawaan: Penjaga laci "boleh sendiri", karyawan "tidak boleh";
owner bisa memutarnya). Tombol "Tidak ada notanya? Retur ketik tangan" di tablet menyuruh mengabari owner.

**Bukti "hak lain tidak berubah" (model CI):** `periksa_rules.py` menilai ulang SETIAP kasus model v7–v32 atas v33 dan v32 — hasilnya wajib sama, dan jalur yang
lolos wajib sama jumlah `get()`-nya. Fase 3 peran bernama jabatan (membuang `'ben'` dari rules) pindah ke v34.

**Terbitkan v33 SEBELUM kode retur tablet tayang.** Kalau urutannya meleset (kode tayang dulu): retur dari tablet ditolak server dan tablet menulis kabar
"Perlu persetujuan owner" seperti sekarang; kiriman retur tertahan di Antrean kirim (Menu › Toko ini › Perangkat & antrean) sampai v33 terbit. Bukan kerusakan penjualan:
nota, bon, bayar bon, dan catatan lain tetap masuk.

## Urutan (± 5 menit)

1. Console › Firestore › **Rules**: salin isi `firestore.rules` cabang ini (seluruhnya) ke editor. Periksa **baris 2 editor berbunyi
   `ATURAN FIRESTORE v33 FINAL`**, bukan v32 / aturan lain.
2. Klik **Rules Playground**, lalu jalankan bagian **Wajib owner** di bawah (lima kasus). Hasilnya harus sama dengan kolom Wajib, terutama **★RT1**: hanya v33 yang
   meloloskan retur dari tablet. ★RT1 DITOLAK = isi editor bukan v33 → **jangan Publish**.
3. Klik **Publish** sebelum kode retur tablet digabung / tayang.
4. Sesudah tayang: muat ulang aplikasi di tablet → PIN → Jual › Retur → pilih satu nota contoh → isi 0 dulu untuk melihat lembarnya (tidak perlu mencatat retur sungguhan).

## Wajib owner (5 kasus — tanpa dokumen uji; semuanya memakai UID akun tablet asli)

Authenticated, penyedia `password`, **Firebase UID = UID akun tablet Penjaga laci yang AKTIF** (Console › Authentication, kolom *User UID*). Playground membaca
`aksesAkun/<UID itu>` yang sungguhan. **UID asli jangan disalin ke repo / catatan ini.** Isi `olehUid` = UID yang sama, `tanggal` = hari ini (YYYY-MM-DD).

Retur contoh (CONTOH, bukan data toko): `{ id: "uji-v33-retur", tanggal: "<hari ini>", notaAsalId: "uji-v33-nota", penyelesaian: "refund", jenisAsal: "kemasan",
jumlahDikembalikan: 1, nominalRefund: 73000, kondisi: "utuh", catatan: "salah beli", olehUid: "<UID>" }`. Karantina contoh: `{ id: "uji-v33-retur",
tanggal: "<hari ini>", asalRetur: true, jenisAsal: "kemasan", totalKg: 5, catatan: "kemasan rusak", statusTindakan: "belum_diputuskan", olehUid: "<UID>" }`
(`asalRetur` bertipe **boolean**). Mutasi contoh: `{ id: "uji-v33-pm", tipe: "retur", namaPelanggan: "UJI", nominal: 73000, tanggal: "<hari ini>",
returId: 1765000000000.25, olehUid: "<UID>" }` (`nominal` & `returId` bertipe angka).

| # | Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|---|
| 1 | ★RT1 | Penjaga laci (UID tablet asli) | create `retur/uji-v33-retur` | retur contoh | LOLOS | **pembeda v33** (di v32 DITOLAK): retur dari nota, uang kembali |
| 2 | ★RT4 | Penjaga laci (UID tablet asli) | create `retur/uji-v33-retur` | retur contoh tanpa `notaAsalId`, `tanpaNota: true` | DITOLAK | retur tanpa nota tetap owner |
| 3 | ★RT13 | Penjaga laci (UID tablet asli) | create `karantina/uji-v33-retur` | karantina contoh | LOLOS | **pembeda v33**: barang retur rusak ke karantina |
| 4 | ★RT19 | Penjaga laci (UID tablet asli) | create `piutangMutasi/uji-v33-pm` | mutasi contoh | LOLOS | **pembeda v33**: retur nota bon memotong bon |
| 5 | ★RT23 | Penjaga laci (UID tablet asli) | create `piutangMutasi/uji-v33-pm` | mutasi contoh, `tipe: "hapusBuku"` | DITOLAK | hapus buku bon tetap owner |

## Opsional — sudah dinilai model CI & emulator

Kasus di bawah dinilai `alat-uji/periksa_rules.py` (penafsir mini, tiap dorongan). Model menilai atas `firestore.rules` (v33) dan atas `firestore.rules.v32`;
yang berbeda tepat ★RT1, ★RT2, ★RT3, ★RT13, ★RT19, ★RT26. "Akun penjagaLaci" = `aksesAkun/<uid>` berperan `penjagaLaci`, aktif.

| Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|
| ★RT2 | akun penjagaLaci | create `retur/<id>` | retur `penyelesaian: "potongBon"` | LOLOS | retur nota bon (v32: DITOLAK) |
| ★RT3 | akun penjagaLaci | create `retur/<id>` | retur `penyelesaian: "tukar"` | LOLOS | tukar barang bersama nota penggantinya (v32: DITOLAK) |
| ★RT5 | Penjaga laci | create `retur/<id>` | retur tanpa `notaAsalId` | DITOLAK | retur wajib menunjuk nota |
| ★RT6 | Penjaga laci | create `retur/<id>` | `notaAsalId: ""` | DITOLAK | nota kosong bukan nota |
| ★RT7 | Penjaga laci | create `retur/<id>` | menunjuk nota + `tanpaNota: true` | DITOLAK | tanda tanpa nota tetap owner |
| ★RT8 | Penjaga laci | create `retur/<id>` | `penyelesaian: "hapus"` | DITOLAK | penyelesaian di luar daftar |
| ★RT9 | karyawan | create `retur/<id>` | retur contoh | DITOLAK | karyawan tidak mencatat retur |
| ★RT10 | Penjaga laci | create `retur/<id>` | `olehUid` orang lain | DITOLAK | retur atas nama penulisnya |
| ★RT11 | Penjaga laci | create `retur/<id>` | `tanggal: "2026-08-15"` | DITOLAK | bulan yang lewat masa tenggang = owner |
| ★RT12 | Penjaga laci | update `retur/<id>` | + `penggantiDikonfirmasi` | DITOLAK | tanda pengganti tukar yatim tetap owner |
| ★RT14 | Penjaga laci | create `karantina/<id>` | `statusTindakan: "dijual_lagi"` | DITOLAK | keputusan karantina tetap owner |
| ★RT15 | Penjaga laci | create `karantina/<id>` | tanpa `asalRetur` | DITOLAK | karantina dari tablet hanya asal retur |
| ★RT16 | karyawan | create `karantina/<id>` | karantina contoh | DITOLAK | karyawan tidak mencatat karantina |
| ★RT17 | Penjaga laci | update `karantina/<id>` | `statusTindakan: "dijual_lagi"` | DITOLAK | memutus karantina tetap owner |
| ★RT18 | owner@ | create `karantina/<id>` | karantina contoh | LOLOS | owner tidak berubah |
| ★RT20 | Penjaga laci | create `piutangMutasi/<id>` | mutasi `nominal: 0` | DITOLAK | potongan bon wajib > 0 |
| ★RT21 | Penjaga laci | create `piutangMutasi/<id>` | mutasi tanpa `returId` | DITOLAK | potongan bon wajib menunjuk returnya |
| ★RT26 | Penjaga laci | create `piutangMutasi/<id>` | mutasi `returId: "uji-v33-retur"` (teks) | LOLOS | id retur bentuk teks tetap diterima (v32: DITOLAK) |
| ★RT27 | Penjaga laci | create `piutangMutasi/<id>` | mutasi `returId: 0` | DITOLAK | id retur kosong bukan retur |
| ★RT22 | karyawan | create `piutangMutasi/<id>` | mutasi contoh | DITOLAK | karyawan tidak memotong bon |
| ★RT24 | karyawan | create `piutangMutasi/<id>` | `tipe: "bayar"` | LOLOS | bayar bon karyawan tidak berubah |
| ★RT25 | owner@ | create `retur/<id>` | retur tanpa nota, `tanpaNota: true` | LOLOS | owner tetap mencatat retur tanpa nota |

## Hasil Playground & terbit

**TERBIT 19 Des 2026 ± 14.18 WIB** lewat Console, atas perintah owner ("terbitkan rules melalui chrome"). Urutannya sesuai rencana: rules lebih dulu,
kode retur tablet (cabang `fitur/retur-penjaga-laci`) belum digabung saat terbit.

- Isi yang diterbitkan: sidik SHA-256 `40b27a6a…`, 124.584 byte = `firestore.rules` commit `f6bef218` (diunggah dari berkas lokal ke editor Console,
  dicocokkan sidiknya sebelum Playground, sebelum Publish, dan sesudah halaman dimuat ulang). Baris 2 editor: `ATURAN FIRESTORE v33 FINAL`. Versi sebelumnya
  di Console = v32 (`fcc83a64…`, 120.926 byte — dibaca dari editor sebelum v33 ditempel, sama dengan `firestore.rules.v32`).
- Akun Penjaga laci: dokumen `aksesAkun` yang aktif berperan `penjagaLaci` — UID-nya tidak dicatat di sini.
- Playground **Wajib owner** — dijalankan SEBELUM Publish atas isi editor v33 (belum terbit). Penyedia `password`, Firebase UID = UID tablet asli,
  `olehUid` = UID yang sama, `tanggal` 2026-12-19. Dokumen memuat kolom yang dinilai rules saja (kolom lain contoh tidak diperiksa rules):
  - ★RT1 create `retur/uji-v33-retur` {`id`, `tanggal`, `notaAsalId: "uji-v33-nota"`, `penyelesaian: "refund"`, `olehUid`} — wajib LOLOS →
    **Simulated write allowed** (pembeda v33).
  - ★RT4 create `retur/uji-v33-retur` {`id`, `tanggal`, `penyelesaian: "refund"`, `tanpaNota: true` (boolean), `olehUid`}, tanpa `notaAsalId` — wajib
    DITOLAK → **Simulated write denied**.
  - ★RT13 create `karantina/uji-v33-retur` {`id`, `tanggal`, `asalRetur: true` (boolean), `statusTindakan: "belum_diputuskan"`, `olehUid`} — wajib LOLOS →
    **Simulated write allowed** (lewat `stafKarantinaRetur`).
  - ★RT19 create `piutangMutasi/uji-v33-pm` {`id`, `tanggal`, `tipe: "retur"`, `nominal: 73000` (int64), `returId: 1765000000000.25` (double), `olehUid`} —
    wajib LOLOS → **Simulated write allowed**.
  - ★RT23 dokumen ★RT19 dengan `tipe: "hapusBuku"` — wajib DITOLAK → **Simulated write denied**.

Playground tidak menulis apa pun; tidak ada dokumen uji yang perlu dihapus.
