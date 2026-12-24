# Uji rules v34 di server — batas penjaga (disusun 23 Des 2026, TERBIT 24 Des 2026)

v34 = v33 FINAL + **enam fungsi baru, satu tindakan baru, dan sambungannya** (berkas kanonik `firestore.rules`; pembanding `firestore.rules.v33`).
`alat-uji/periksa_rules.py` mencabut balik semuanya lalu membandingkan sisanya huruf demi huruf dengan v33.

## Yang berubah v33 → v34

Keputusan owner 23 Des 2026: penjaga tidak perlu menunggu owner untuk hal kecil, **sampai batas yang disetel owner sendiri** (Menu › Toko ini › Peran & persetujuan ›
Persetujuan › Batas penjaga). Batas yang tidak diisi = 0 = selalu tanya owner. Lewat batas = minta owner, dan HP owner dikabari.

1. **(v34-1) uang laci & kasbon.** create `pengeluaranHarian`: + `stafUangBatas(['ben', 'karyawan'])`; create `kasbonMutasi`: + `stafKasbonBatas(['ben', 'karyawan'])`,
   keduanya dengan `tglStaf`. Nominal bulat, lebih dari 0, tidak lebih dari `aturanToko/peran.batasStaf.sekali` / `.kasbon`; dari laci; bertanda `dalamBatas`; menunjuk
   persetujuannya; kolom dibatasi. Persetujuan kembarannya `disetujui` + `dalamBatas` (`stafCatatBatas`). Jumlah **sehari** ditagih aplikasi, karena rules tidak bisa
   menjumlah dokumen. Penulis boleh membaca satu dokumen uang buatannya sendiri (`allow get`), bukan daftarnya. Ubah & hapus tetap owner.
2. **(v34-2) batal nota.** update `penjualan`: + `stafBatalNota(['ben'])`: nota buatan sendiri, tunai / QRIS, belum batal, berumur paling lama 24 jam menurut jam server,
   hanya kolom tanda batal yang berubah, dan hanya selama `batasStaf.batalMenit` > 0. Batas **menitnya** ditagih aplikasi (pembatalan yang dibuat saat internet mati
   baru sampai belakangan). delete `stokBahanLiteran` & `stokBahanKemasan`: + `stafCabutKantong(['ben'])`: pemakaian kantong nota itu. Karyawan tidak mendapat hak ini.
3. **(v34-3) minta batal nota.** `stafUsulTablet` + tindakan `batalNota` (di luar batas: owner yang membatalkan).

Hak yang sudah ada tidak berubah: semua kasus model v7–v33 dinilai ulang atas v34 dan hasilnya wajib sama, dan jalur yang lolos wajib sama jumlah `get()`-nya.
Fase 3 peran bernama jabatan (membuang `'ben'` dari rules) pindah ke v35.

**Terbitkan v34 SEBELUM kode batas penjaga tayang.** Kalau urutannya meleset (kode tayang dulu, lalu owner mengisi batas): uang laci dalam batas dan batal nota dari
tablet ditolak server dan tertahan di Antrean kirim (Menu › Toko ini › Perangkat & antrean) sampai v34 terbit. Selama batasnya belum diisi, tablet tetap minta owner
seperti dulu. Bukan kerusakan penjualan: nota, bon, dan bayar bon tetap masuk.

## Urutan (± 5 menit)

1. Console › Firestore › **Rules**: salin isi `firestore.rules` cabang ini (seluruhnya) ke editor. Periksa **baris 2 editor berbunyi
   `ATURAN FIRESTORE v34 FINAL`**, bukan v33 / aturan lain.
2. Klik **Rules Playground**, lalu jalankan bagian **Wajib owner** di bawah (lima kasus). Hasilnya harus sama dengan kolom Wajib, terutama **★BT1**: hanya v34 yang
   meloloskannya. ★BT1 DITOLAK = isi editor bukan v34 → **jangan Publish**.
3. Klik **Publish** sebelum kode batas penjaga digabung / tayang.
4. Sesudah tayang: owner mengisi Batas penjaga, lalu coba satu uang laci kecil dari tablet.

## Wajib owner (5 kasus — tanpa dokumen uji; semuanya memakai UID akun tablet asli)

Authenticated, penyedia `password`, **Firebase UID = UID akun tablet Penjaga laci yang AKTIF** (Console › Authentication, kolom *User UID*). Playground membaca
`aksesAkun/<UID itu>` dan `aturanToko/peran` yang sungguhan; kelima kasus ini hasilnya sama walau batasnya belum diisi. **UID asli jangan disalin ke repo / catatan
ini.** Isi `olehUid` dan `mintaUid` = UID yang sama, `tanggal` = hari ini (YYYY-MM-DD).

Persetujuan contoh (CONTOH, bukan data toko): `{ id: "uji-v34-minta", tindakan: "uangKeluar", status: "disetujui", dalamBatas: true, jenis: "toko", nominal: 20000,
teks: "uji", tanggal: "<hari ini>", mintaUid: "<UID>", olehUid: "<UID>" }`. Minta batal contoh: `{ id: "uji-v34-batal", tindakan: "batalNota", status: "menunggu",
teks: "uji", tanggal: "<hari ini>", mintaUid: "<UID>", olehUid: "<UID>" }`. Uang contoh: `{ id: "uji-v34-uang", kategori: "toko", untuk: "toko", tanggal: "<hari ini>",
jam: "10:00", keterangan: "uji", nominal: 6000000, dari: "laci", dariPersetujuan: "uji-v34-minta", dalamBatas: true, olehUid: "<UID>" }`. Kasbon contoh:
`{ id: "uji-v34-kasbon", tipe: "ambil", namaPegawai: "UJI", nominal: 6000000, tanggal: "<hari ini>", jam: "10:00", catatan: "uji", dari: "laci",
dariPersetujuan: "uji-v34-minta", dalamBatas: true, olehUid: "<UID>" }` (`dalamBatas` bertipe **boolean**, `nominal` bertipe **int64**).

| # | Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|---|
| 1 | ★BT1 | Penjaga laci (UID tablet asli) | create `persetujuan/uji-v34-minta` | persetujuan contoh | LOLOS | **pembeda v34** (di v33 DITOLAK): uang laci dalam batas |
| 2 | ★BT2 | Penjaga laci (UID tablet asli) | create `persetujuan/uji-v34-batal` | minta batal contoh | LOLOS | **pembeda v34**: minta owner membatalkan nota |
| 3 | ★BT3 | Penjaga laci (UID tablet asli) | create `pengeluaranHarian/uji-v34-uang` | uang contoh, `nominal: 6000000` | DITOLAK | di atas batas mana pun (batas paling besar Rp5.000.000) |
| 4 | ★BT4 | Penjaga laci (UID tablet asli) | create `persetujuan/uji-v34-minta` | persetujuan contoh tanpa `dalamBatas` | DITOLAK | tablet tidak bisa menyetujui permintaannya sendiri |
| 5 | ★BT5 | Penjaga laci (UID tablet asli) | create `kasbonMutasi/uji-v34-kasbon` | kasbon contoh, `nominal: 6000000` | DITOLAK | di atas batas mana pun |

## Opsional — sudah dinilai model CI

Kasus di bawah dinilai `alat-uji/periksa_rules.py` (penafsir mini, tiap dorongan). Angka batas di model = CONTOH (sekali 50.000, sehari 100.000, kasbon 100.000,
batal 5 menit), bukan setelan toko. Model menilai atas `firestore.rules` (v34) dan `firestore.rules.v33`; yang berbeda tepat ★BT1, ★BT2, ★BT6, ★BT14, ★BT15, ★BT21, ★BT24, ★BT33, ★BT34, ★BT38.

| Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|
| ★BT6 | Penjaga laci | create `pengeluaranHarian/<id>` | `nominal: 50000` | LOLOS | tepat di batas sekali (v33: DITOLAK) |
| ★BT7 | Penjaga laci | create `pengeluaranHarian/<id>` | `nominal: 50001` | DITOLAK | Rp1 di atas batas sekali |
| ★BT8 | Penjaga laci | create `pengeluaranHarian/<id>` | `nominal: 1000`, batas belum diisi owner | DITOLAK | tidak diisi = selalu tanya owner |
| ★BT9 | Penjaga laci | create `pengeluaranHarian/<id>` | tanpa `dalamBatas` | DITOLAK | tanda wajib |
| ★BT10 | Penjaga laci | create `pengeluaranHarian/<id>` | `dari: "kasOwner"` | DITOLAK | hanya uang laci |
| ★BT11 | Penjaga laci | create `pengeluaranHarian/<id>` | `nominal: -50000` | DITOLAK | nominal wajib > 0 |
| ★BT12 | Penjaga laci | create `pengeluaranHarian/<id>` | `olehUid` orang lain | DITOLAK | atas nama penulisnya |
| ★BT13 | Penjaga laci | create `pengeluaranHarian/<id>` | + kolom `periode` | DITOLAK | kolom dibatasi |
| ★BT14 | karyawan | create `pengeluaranHarian/<id>` | `nominal: 50000` | LOLOS | karyawan ikut batas yang sama (v33: DITOLAK) |
| ★BT15 | Penjaga laci | create `kasbonMutasi/<id>` | `nominal: 100000` | LOLOS | tepat di batas kasbon (v33: DITOLAK) |
| ★BT16 | Penjaga laci | create `kasbonMutasi/<id>` | `nominal: 100001` | DITOLAK | Rp1 di atas batas kasbon |
| ★BT17 | Penjaga laci | create `kasbonMutasi/<id>` | `tipe: "bayar"` | DITOLAK | bayar kasbon tetap owner |
| ★BT18 | Penjaga laci | create `pengeluaranHarian/<id>` | `tanggal: "2021-06-15"` | DITOLAK | bulan yang lewat masa tenggang = owner |
| ★BT19 | Penjaga laci | update `pengeluaranHarian/<id>` | `nominal` diganti | DITOLAK | ubah uang tetap owner |
| ★BT20 | Penjaga laci | delete `pengeluaranHarian/<id>` | — | DITOLAK | hapus uang tetap owner |
| ★BT21 | Penjaga laci | get `pengeluaranHarian/<id>` | buatan sendiri | LOLOS | memeriksa kiriman ulang (v33: DITOLAK) |
| ★BT22 | Penjaga laci | get `pengeluaranHarian/<id>` | buatan orang lain | DITOLAK | hanya buatan sendiri |
| ★BT23 | Penjaga laci | list `pengeluaranHarian` | — | DITOLAK | daftar uang tetap owner / yang diberi hak bacaUang |
| ★BT24 | Penjaga laci | update `penjualan/<id>` | tanda batal, nota tunai 2 menit | LOLOS | batal nota buatan sendiri (v33: DITOLAK) |
| ★BT25 | Penjaga laci | update `penjualan/<id>` | tanda batal, nota > 24 jam | DITOLAK | nota lama = owner |
| ★BT26 | Penjaga laci | update `penjualan/<id>` | nota buatan orang lain | DITOLAK | hanya nota buatan sendiri |
| ★BT27 | Penjaga laci | update `penjualan/<id>` | nota `caraBayar: "Kredit"` | DITOLAK | nota bon = owner |
| ★BT28 | Penjaga laci | update `penjualan/<id>` | tanda batal + `hargaTotal` diganti | DITOLAK | hanya kolom tanda batal |
| ★BT29 | Penjaga laci | update `penjualan/<id>` | tanda batal, batas belum diisi | DITOLAK | tidak diisi = selalu tanya owner |
| ★BT30 | karyawan | update `penjualan/<id>` | tanda batal | DITOLAK | karyawan tidak membatalkan nota |
| ★BT31 | Penjaga laci | update `penjualan/<id>` | `dibatalkan: false` | DITOLAK | nota batal tidak dihidupkan lagi |
| ★BT32 | Penjaga laci | delete `penjualan/<id>` | — | DITOLAK | nota tidak pernah dihapus tablet |
| ★BT33 | Penjaga laci | delete `stokBahanLiteran/<id>` | kantong tipe `pakai` buatan sendiri | LOLOS | kantong nota yang dibatalkan (v33: DITOLAK) |
| ★BT34 | Penjaga laci | delete `stokBahanKemasan/<id>` | kantong tipe `pakai` buatan sendiri | LOLOS | kantong nota yang dibatalkan (v33: DITOLAK) |
| ★BT35 | Penjaga laci | delete `stokBahanLiteran/<id>` | tipe `beli` | DITOLAK | catatan beli tetap owner |
| ★BT36 | Penjaga laci | delete `stokBahanLiteran/<id>` | pemakaian > 24 jam | DITOLAK | yang lama tetap owner |
| ★BT37 | karyawan | delete `stokBahanLiteran/<id>` | tipe `pakai` | DITOLAK | karyawan tidak membatalkan nota |
| ★BT38 | karyawan | create `persetujuan/<id>` | minta batal contoh | LOLOS | karyawan boleh minta owner (v33: DITOLAK) |
| ★BT39 | Penjaga laci | create `persetujuan/<id>` | persetujuan contoh + `diputusPada` | DITOLAK | kolom keputusan tetap milik owner |
| ★BT40 | owner@ | create `pengeluaranHarian/<id>` | `nominal: 6000000` | LOLOS | owner tidak kena batas |
| ★BT41 | Penjaga laci | update `aturanToko/peran` | `batasStaf` diganti | DITOLAK | batas hanya disetel owner |

## Hasil Playground & terbit

Playground 24 Des 2026 dini hari (isi editor = `firestore.rules` cabang ini, sidik SHA-256 berawalan `4c37820f`; akun = tablet Penjaga laci yang aktif). Kelima
kasus wajib sesuai kolomnya:

- BT1 uang laci dalam batas: Simulated write allowed (LOLOS)
- BT2 minta batalkan nota: Simulated write allowed (LOLOS)
- BT3 uang laci Rp6.000.000: Simulated write denied (DITOLAK)
- BT4 persetujuan tanpa tanda `dalamBatas`: Simulated write denied (DITOLAK)
- BT5 kasbon Rp6.000.000: Simulated write denied (DITOLAK)

**TERBIT 24 Des 2026 ± 00.57 WIB** lewat Console, atas perintah owner ("Terbitkan"). Urutannya sesuai rencana: rules lebih dulu, kode batas penjaga
(cabang `fitur/batas-ben`) belum digabung saat terbit.

- Sebelum terbit, yang tayang = v33 (sidik berawalan `40b27a6a`). Sesudah Publish halaman dimuat ulang: yang tayang = `4c37820f…`, sama persis dengan
  `firestore.rules` cabang ini.
- Kalau harus mundur: tempel `firestore.rules.v33`, lalu Publish. Selama batas penjaga masih kosong, v33 dan v34 terasa sama di tablet.
