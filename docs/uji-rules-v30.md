# Uji rules v30 di server — belah kemasan, kantong lama kembali, karung bekas per merek (DRAF 10 + 15 Des 2026)

v30 = v29 FINAL + **tepat dua ubahan** (berkas kanonik `firestore.rules`; pembanding `firestore.rules.v29`). `alat-uji/periksa_rules.py` mencabut balik
keduanya (fungsi `stafKembali` & `stafKembaliKB`, sambungan create di blok `stokBahanKemasan` & `stokBahanLiteran`) lalu membandingkan sisanya huruf demi huruf
dengan v29.

## Yang berubah v29 → v30

1. **(v30-1) `stokBahanKemasan` create: + `(stafKembali(['ben', 'karyawan']) && tglStaf('tanggal'))`** — keputusan owner 10 Des 2026
   (belah kemasan: kemasan jadi ukuran apa pun boleh dibongkar lewat Adukan, mis. 1 × 10 kg jadi 2 × 5 kg; "kantong lama kembali ke buku kantong"). Kantong
   yang membungkus kemasan yang dibongkar dihitung masuk lagi ke bukunya: satu dokumen tipe `'kembali'` per baris kemasan yang dibongkar. Fungsi baru
   `stafKembali(peranBoleh)` (tepat sesudah `stafBuatTipe`):
   - atas nama penulisnya (`stafBuat` → `olehUid` = uid penulis, akun aktif berperan Penjaga laci / karyawan);
   - `tipe == 'kembali'`, `jenis` **berbentuk kantong kemasan** `<ukuran>kg_<merek>` (pola `[0-9]{1,3}kg_[a-z0-9_]{1,30}`: paper bag, karung bekas, teks bebas ditolak;
     semua 18 jenis kantong kemasan yang dikenal — termasuk gabungan lama terpanjang `20kg_putriagri_lele_persik` — lolos), `jumlah` **bilangan bulat 1..100**,
     `hargaTotal` angka **≥ 0**;
   - bertanggal bulan berjalan / masa tenggang (`tglStaf`, tanpa `get()` dokumen kunci — sama dengan pemakaian kantong).
   Yang TIDAK berubah: tipe `'beli'` (uang keluar) dan tipe lain selain `'pakai'` / `'kembali'` dari staf tetap ditolak; ubah & hapus buku kantong tetap
   owner (hapus adukan = owner, mencabut kantong kembalinya juga); owner, kasir@, akun belum terdaftar tidak berubah. Di aplikasi: `akses.js kembaliSah`
   (bentuk yang sama) menahan kiriman tablet yang pasti ditolak; `stok-adukan-logika.js` menulis `jumlah` = unit yang dibongkar dan menolak lebih dari 100
   unit per baris dari tablet. Bukan uang: pembaca uang, belanja, biaya, dan laporan beli kantong hanya membaca tipe `'beli'`; mesin stok membaca
   `'kembali'` di cabang yang menambah sisa (harga rata-rata kantong tetap karena `hargaTotal` = jumlah × modal per lembar saat itu).
   Di (v30-1) buku `stokBahanLiteran` tidak disentuh — kantong kemasan saja.
2. **(v30-2) `stokBahanLiteran` create: + `(stafKembaliKB(['ben', 'karyawan']) && tglStaf('tanggal'))`** — keputusan owner 15 Des 2026 (karung bekas dipecah
   per merek & ukuran: adukan melahirkan karung bekas atas merek asal karung pemasok yang dituang — satu lembar per karung utuh, mis. 2 karung 50 kg → +2
   "Karung bekas <merek> 50 kg"; kantong hasil adukan 25 / 50 kg boleh karung bekas seukuran, dan kembali ke buku karung bekasnya saat kemasannya dibongkar).
   Fungsi baru `stafKembaliKB(peranBoleh)` (tepat sesudah `stafKembali`): atas nama penulisnya (`stafBuat`), `tipe == 'kembali'`, `jenis` **buku karung bekas**
   — `karungbekas` (campur) atau `karungbekas_<ukuran>kg_<merek>` (pola `karungbekas(_[0-9]{1,3}kg_[a-z0-9_]{1,40})?`: paper bag & kantong kemasan di buku
   literan ditolak), `jumlah` bilangan bulat 1..100, `hargaTotal` ≥ 0, `tglStaf`. Di aplikasi: `akses.js kembaliSahKB` (bentuk yang sama).
   Yang TIDAK berubah: kelahiran karung bekas dari karung yang dituang habis di belakang wadah (tipe `'opname'`) tetap **dititip** akun bukan-owner — owner
   yang mencatat (keputusan owner 7 Okt); tipe `'beli'` / `'opname'` dari staf tetap ditolak; ubah & hapus tetap owner.

**Terbitkan v30 SEBELUM kode belah kemasan tayang.** Kalau urutannya meleset (kode tayang dulu): adukan dari **tablet** yang membongkar kemasan jadi (termasuk
tombol cepat "Belah dari … kg" di Jual & Stok) **ditolak server seluruhnya**. Yang terlihat di tablet bergantung pada cepatnya server menjawab:
- **Server menjawab cepat** (biasanya): Stok › Adukan memasang kabar merah "DITOLAK: Server menolak adukan yang membawa kantong lama kembali … biasanya karena
  rules v30 belum terbit …"; adukannya belum tersimpan dan drafnya tetap ada (bisa disimpan lagi sesudah terbit & aplikasi dimuat ulang).
- **Server lambat** (lebih dari ± 1,5 detik + ± 3,5 detik pemeriksaan ulang, mis. sinyal lemah): adukan lebih dulu tercatat "Tersimpan di perangkat,
  menunggu server" dan **drafnya dikosongkan**; penolakan yang datang kemudian hanya tampil di Menu › Toko ini › Perangkat & antrean › Antrean kirim
  (ditolak server), dengan kalimat penolakan umum (tanpa "rules v30"). Adukannya diketik ulang (atau tombol belahnya diketuk lagi) sesudah v30 terbit.
Di kedua jalur salinan kirimannya tercatat di Antrean kirim (ditolak server). Kabar "rules v30 belum terbit" hanya untuk akun **bukan-owner**: owner sudah boleh
menulis kantong kembali sejak v29, jadi penolakan untuk owner disebut apa adanya. Adukan dari tablet yang tidak membongkar kemasan, adukan owner (HP / Mac),
penjualan (termasuk ½ karung — pemecahnya tidak mengembalikan kantong), dan layar lain tetap jalan seperti dulu. Tidak ada pendengar baru — tidak ada pita
merah di Jual.

## Urutan (± 5 menit)

1. Console › Firestore › **Rules** — salin isi `firestore.rules` cabang ini (seluruhnya) ke editor. Periksa **baris 2 editor berbunyi
   `ATURAN FIRESTORE v30 FINAL`** — bukan v29 / aturan lain.
2. Klik **Rules Playground**, jalankan bagian **Wajib owner** di bawah (lima kasus). Hasilnya harus sama dengan kolom Wajib — terutama **★BK3** dan **★BK24**
   (Penjaga laci dengan UID tablet asli): hanya v30 yang meloloskannya. ★BK3 / ★BK24 DITOLAK = isi editor bukan v30 terbaru (atau akunnya bukan Penjaga laci
   aktif) → **jangan Publish**.
3. Klik **Publish** — sebelum kode belah kemasan digabung / tayang.
4. Sesudah tayang: di tablet Penjaga laci, Stok › Adukan → bongkar satu kemasan jadi (atau tombol "Belah dari … kg") → SIMPAN ADUKAN tersimpan tanpa kabar
   "rules v30 belum terbit"; Stok › Kantong menunjukkan sisa kantong kemasan yang dibongkar bertambah, harga per lembarnya tetap.

## Wajib owner (5 kasus — tanpa dokumen uji; dua memakai UID akun tablet asli)

Kasus kasir@ di Playground: Authenticated, penyedia `password`, email `kasir@tokoberasmiqbal.web.app` (seperti ★A1 v7). Akun belum terdaftar: Authenticated,
penyedia `password`, uid `baru1`, email apa saja selain owner@ / kasir@ (belum ada `aksesAkun/baru1`). `<hari ini>` = tanggal hari ini `YYYY-MM-DD`.

Kasus Penjaga laci (★BK3, **pembeda v30**): Authenticated, penyedia `password`, **Firebase UID = UID akun tablet Penjaga laci yang AKTIF** (Console ›
Authentication, kolom *User UID* — akun yang di aplikasi berperan Penjaga laci dan aktif), email apa saja selain owner@ / kasir@. Playground membaca
`aksesAkun/<UID itu>` yang sungguhan lewat `get()`, jadi tidak perlu dokumen uji, dan Playground tidak menulis apa pun. **UID asli jangan disalin ke repo /
catatan ini** — di bagian Hasil cukup tulis "UID tablet Penjaga laci". Di v29 kasus ini DITOLAK (begitu juga ★BK24, akun yang sama); kasus Wajib lain hasilnya
sama di v29 & v30.

| # | Kasus | Akun | Operasi · jalur | Isi | Wajib | Kenapa |
|---|---|---|---|---|---|---|
| 1 | ★BK1 | owner@ | create `stokBahanKemasan/uji-v30-kembali` | `{ id: "uji-v30-kembali", tipe: "kembali", jenis: "10kg_kembang", jumlah: 1, hargaTotal: 1800, tanggal: <hari ini>, jam: "10:00", olehUid: "uid-uji" }` | LOLOS | owner menulis kantong kembali (hapus / adukan owner tidak berubah) |
| 2 | ★BK3 | Penjaga laci (UID tablet asli) | create `stokBahanKemasan/uji-v30-kembali` | isi ★BK1 dengan `olehUid: <UID tablet itu>` | LOLOS | **pembeda v30** (di v29 DITOLAK): bukti isi editor = v30 |
| 3 | ★BK2 | kasir@ | create `stokBahanKemasan/uji-v30-kembali` | isi ★BK1 dengan `olehUid: "uid-kasir-uji"` | DITOLAK | kasir@ tidak menyentuh buku kantong |
| 4 | ★BK17 | akun belum terdaftar | create `stokBahanKemasan/uji-v30-kembali` | isi ★BK1 dengan `olehUid: "baru1"` | DITOLAK | akun tanpa `aksesAkun` aktif tidak menulis apa pun |
| 5 | ★BK24 | Penjaga laci (UID tablet asli) | create `stokBahanLiteran/uji-v30-kembali` | `{ id: "uji-v30-kembali", tipe: "kembali", jenis: "karungbekas_50kg_contoh", jumlah: 2, hargaTotal: 3000, tanggal: <hari ini>, jam: "10:00", olehUid: <UID tablet itu> }` | LOLOS | **pembeda v30-2** (di v29 DITOLAK): karung bekas lahir dari adukan tablet |

## Opsional — sudah dinilai model CI & emulator

Kasus staf butuh akun uji staf aktif (U11 dari `docs/uji-rules-v7.md`: `aksesAkun/uid-uji-b`, peran ben; kasus karyawan = peran diganti karyawan; kasus
nonaktif = `aktif: false`). Tanpa itu cukup percaya bukti emulator di bawah (mesin rules yang sama dengan server). Isi staf = isi ★BK1 dengan
`olehUid: "uid-uji-b"` (atas nama penulisnya) dan ubahan yang disebut.

| Kasus | Akun | Operasi · jalur | Isi | Wajib |
|---|---|---|---|---|
| ★BK4 | karyawan | create `stokBahanKemasan/uji-v30-kembali` | kantong kembali sah atas namanya | LOLOS |
| ★BK5 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `jumlah: 0` | DITOLAK |
| ★BK6 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `jumlah: 101` | DITOLAK |
| ★BK7 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `jumlah: 1.5` (pecahan) | DITOLAK |
| ★BK8 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `hargaTotal: -1800` | DITOLAK |
| ★BK9 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `tipe: "beli"` (uang keluar) | DITOLAK |
| ★BK10 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `olehUid` akun lain | DITOLAK |
| ★BK11 | Penjaga laci | create `stokBahanLiteran/uji-v30-kembali` | kantong kembali sah atas namanya, tapi di buku literan (paper bag / karung bekas) — buku literan tidak dibuka | DITOLAK |
| ★BK12 | Penjaga laci NONAKTIF | create `stokBahanKemasan/uji-v30-kembali` | akun yang sudah dinonaktifkan owner | DITOLAK |
| ★BK13 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | bertanggal tahun lalu (`2025-03-15`, di luar masa tenggang) | DITOLAK |
| ★BK14 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `tipe: "pakai"` (pemakaian kantong adukan — tidak berubah) | LOLOS |
| ★BK15 | Penjaga laci | update `stokBahanKemasan/uji-v30-kembali` | mengubah kantong kembali yang sudah ada | DITOLAK |
| ★BK16 | Penjaga laci | delete `stokBahanKemasan/uji-v30-kembali` | menghapus kantong kembali | DITOLAK |
| ★BK18 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `jenis: ""` (kosong) | DITOLAK |
| ★BK19 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `jumlah: "1"` (teks) | DITOLAK |
| ★BK20 | owner@ | delete `stokBahanKemasan/uji-v30-kembali` | owner menghapus kantong kembali (hapus adukan) | LOLOS |
| ★BK21 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `jenis: "karungbekas"` (bukan kantong kemasan) | DITOLAK |
| ★BK22 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `jenis: "Kantong Apa Saja"` (teks bebas) | DITOLAK |
| ★BK23 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | `jenis: "20kg_putriagri_lele_persik"` (gabungan lama terpanjang) | LOLOS |
| ★BK25 | karyawan | create `stokBahanLiteran/uji-v30-kembali` | karung bekas kembali sah atas namanya (isi ★BK24 dengan `olehUid: "uid-uji-b"`) | LOLOS |
| ★BK26 | Penjaga laci | create `stokBahanLiteran/uji-v30-kembali` | `jenis: "karungbekas"` (campur) | LOLOS |
| ★BK27 | Penjaga laci | create `stokBahanLiteran/uji-v30-kembali` | karung bekas kembali `jumlah: 101` | DITOLAK |
| ★BK28 | Penjaga laci | create `stokBahanLiteran/uji-v30-kembali` | `jenis: "paperbag5l"` (paper bag, bukan karung bekas) | DITOLAK |
| ★BK29 | Penjaga laci | create `stokBahanKemasan/uji-v30-kembali` | karung bekas kembali (`karungbekas_50kg_contoh`) di buku KEMASAN | DITOLAK |
| ★BK30 | Penjaga laci | create `stokBahanLiteran/uji-v30-kembali` | `tipe: "opname"` (kelahiran karung bekas — tetap dititip, owner yang mencatat) | DITOLAK |
| ★BK31 | kasir@ | create `stokBahanLiteran/uji-v30-kembali` | karung bekas kembali | DITOLAK |
| ★BK32 | Penjaga laci | create `stokBahanLiteran/uji-v30-kembali` | karung bekas kembali `olehUid` akun lain | DITOLAK |
| ★BK33 | owner@ | create `stokBahanLiteran/uji-v30-kembali` | karung bekas kembali (owner sudah boleh sejak dulu) | LOLOS |
| ★BK34 | Penjaga laci | create `stokBahanLiteran/uji-v30-kembali` | `jenis: "karungbekas_50kg_"` + 41 huruf (kunci merek maks 40) | DITOLAK |
| ★BK35 | Penjaga laci | create `stokBahanLiteran/uji-v30-kembali` | karung bekas kembali bertanggal tahun lalu (`2025-03-15`) | DITOLAK |

Di **v29**: ★BK3, ★BK4, ★BK23, ★BK24, ★BK25, ★BK26 DITOLAK (staf hanya boleh membuat tipe `'pakai'` di buku kantong). Kasus lain sama hasilnya (★BK11,
★BK21, ★BK22, ★BK27–★BK32, ★BK34, ★BK35 DITOLAK di keduanya; ★BK33 LOLOS di keduanya).

## Risiko yang diterima — menunggu keputusan owner (tinjauan 10 Des)

Dengan v30 tablet bisa MENAMBAH buku kantong kemasan (sebelumnya hanya mengurangi lewat `'pakai'`). Yang dibatasi: penulisnya (atas namanya, akun aktif),
tanggal (bulan berjalan / masa tenggang), jenis (kantong kemasan saja), jumlah (bilangan bulat 1..100 per dokumen). Yang **belum** dibatasi:
- **`hargaTotal` tanpa batas atas.** Satu dokumen boleh bernilai berapa pun, jadi rata-rata harga kantong dan "Kantong & bahan" di neraca bisa digeser dari
  tablet. Batas wajar per lembar (mis. ≤ jumlah × Rp…) adalah angka kebijakan — owner yang menentukan; belum dikodekan.
- **Tanpa kaitan ke adukan.** `batchProduksi` tidak diperiksa rules. Mewajibkan `existsAfter(produksiKemasan/<batchProduksi>)` menambah satu access call per
  dokumen kembali dan tidak bisa diuji di Rules Playground (getAfter / existsAfter tidak didukung di sana), jadi belum dipasang.
Penjaga di aplikasi tetap menulis `hargaTotal` = jumlah × modal per lembar saat itu dan selalu menunjuk adukannya; risikonya hanya dari kiriman yang disusun di
luar aplikasi oleh akun tablet yang aktif. Kalau owner memutuskan batasnya, itu jadi ubahan rules berikutnya (v31).

## Bukti emulator

`alat-uji/uji_rules_emulator.py` bagian **V30** (workflow *Uji rules di emulator*, jalan otomatis di PR yang mengubah `firestore.rules`; TIDAK dijalankan di Mac
owner): semua kasus di atas atas `firestore.rules` (v30) dan atas `firestore.rules.v29` — yang berbeda wajib persis ★BK3, ★BK4, ★BK23, ★BK24, ★BK25, ★BK26 — plus kontrol
(sambungan create dicabut / tanpa `tglStaf`, batas jumlah / bilangan bulat / hargaTotal / pola jenis dilonggarkan atau dipersempit, tipe tidak diperiksa, `stafBuat` diganti
`staf` (atas nama siapa saja), karyawan dicabut, buku literan ikut dibuka → kasus sasarannya wajib berbalik). Semua kasus v29 sampai v7 lama tetap dijalankan atas v30 dan wajib sama
hasilnya. Di Mac: `python3 alat-uji/uji_rules_emulator.py --periksa` (model + jangkar kontrol V30, tanpa emulator) dan `python3 alat-uji/periksa_rules.py`
(bentuk, cermin `akses.js` & penyusun adukan, kabar "rules v30 belum terbit", model ★BK). Dokumen nyata dari penyusun adukan (tablet Penjaga laci & karyawan,
bongkar kemasan berkantong) dinilai teks rules lewat penafsir mini di `alat-uji/uji_belah_kemasan.py`.

## Hasil Playground & terbit

**TERBIT 16 Des 2026 ± 00.23 WIB** (riwayat versi Console: "Today • 12:23 AM"), atas perintah owner ("Sudah oke, lanjut" sesudah pratinjau 15 Des),
SESUDAH Playground di bawah dan SEBELUM PR paket ini digabung.

- Isi yang diterbitkan: sidik SHA-256 `c38c0998…`, 114.557 byte = `firestore.rules` di ujung cabang rilis `865541b4` (diunduh dari GitHub ke editor Console,
  dicocokkan sidiknya sebelum Playground, sebelum Publish, dan sesudah halaman dimuat ulang). Baris 2 editor: `ATURAN FIRESTORE v30 FINAL`. Versi sebelumnya
  di Console = v29 (`bb95e490…`, 109.897 byte — dibaca dari editor sebelum v30 ditempel).
- Akun Penjaga laci: satu-satunya dokumen `aksesAkun` (aktif, peran `ben`) — UID-nya tidak dicatat di sini.
- Playground **Wajib owner** — dijalankan SEBELUM Publish atas isi editor v30 (belum terbit). Penyedia `password`; angka lewat Build document bertipe int64;
  `tanggal` 2026-12-16.

| # | Kasus | Wajib | Hasil Playground |
|---|---|---|---|
| 1 | ★BK1 owner create `stokBahanKemasan/uji-v30-kembali` | LOLOS | Simulated write allowed |
| 2 | ★BK3 Penjaga laci (UID tablet asli) create `stokBahanKemasan/uji-v30-kembali` | LOLOS | Simulated write allowed (UID tablet Penjaga laci; pembeda v30) |
| 3 | ★BK2 kasir@ create `stokBahanKemasan/uji-v30-kembali` | DITOLAK | DITOLAK — cabang owner salah, lalu cabang staf berhenti dengan galat "Null value error" di `akun()` (kasir@ tidak punya `aksesAkun`); galat = tolak, sama dengan server |
| 4 | ★BK17 akun belum terdaftar create `stokBahanKemasan/uji-v30-kembali` | DITOLAK | DITOLAK — galat "Null value error" di `akun()` (uid `baru1` tanpa `aksesAkun`); galat = tolak |
| 5 | ★BK24 Penjaga laci (UID tablet asli) create `stokBahanLiteran/uji-v30-kembali` | LOLOS | Simulated write allowed (rincian: `stafKembaliKB` — pola `karungbekas…` dievaluasi; pembeda v30-2) |
