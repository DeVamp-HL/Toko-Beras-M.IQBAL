#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_menu_baru.py — uji logika layar MENU & SISTEM sistem baru (baru/js/layar/menu-logika.js + sistem-logika.js) di jsc.
KOTAK PASIR (NAMA & ANGKA CONTOH, bukan pelanggan/pemasok toko), jam dikunci 19 Sep 2026 10:00 WIB (Sabtu, pagi).
Kalau ada backup-batch-*.json lokal (asap): angka laci = mesin beku; berkas cadangan sistem baru memuat SEMUA koleksi cadangan lama.
K34 (owner 2 Des 2026, sistem-lonceng · SL-4): pengingat diselesaikan / ditunda OWNER saja — logika (ssPengingatOwner, pendengar pengingat Penjaga laci = rules
v28), LAYAR Menu ASLI di jsc (pemuat modul ES uji_layar_mulus) sebagai tablet / karyawan / owner (L1–L9), statis penolak langkah pertama penangan.

    python3 alat-uji/uji_menu_baru.py            → N lulus · 0 gagal
    python3 alat-uji/uji_menu_baru.py --kontrol  → logika yang dirusak wajib ketahuan (jalankan HANYA sesudah 0 gagal)
"""
import os, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = bundel_baru.MODUL_DATA + ['baru/js/inti/format.js', 'baru/js/layar/pelanggan-logika.js', 'baru/js/layar/bon-logika.js', 'baru/js/layar/bon-pemasok-logika.js', 'baru/js/layar/uang-logika.js', 'baru/js/data/akses.js', 'baru/js/layar/nego-logika.js', 'baru/js/layar/wadah-jual-logika.js', 'baru/js/layar/sistem-logika.js', 'baru/js/layar/menu-logika.js',
         'baru/js/data/riwayat-setelan.js']   # sistem-lonceng-T1 · betulkan: pencatat riwayat setelan (firebase.js) untuk dokumen Peran yang ikut ditulis Aturan pengingat
def kunci_jam(iso):
    return ("var __RealDate = Date; var __KINI = new __RealDate('%s').getTime();\n"
            "Date = function (a, b, c, d, e, f, g) { if (!(this instanceof Date)) return new __RealDate(__KINI).toString(); if (arguments.length === 0) return new __RealDate(__KINI); if (arguments.length === 1) return new __RealDate(a); return new __RealDate(a, b, c === undefined ? 1 : c, d || 0, e || 0, f || 0, g || 0); };\n"
            "Date.prototype = __RealDate.prototype; Date.now = function () { return __KINI; }; Date.UTC = __RealDate.UTC; Date.parse = __RealDate.parse;\n") % iso
JAM_TETAP = kunci_jam('2026-09-19T10:00:00+07:00')


def jual(id, tgl, jam, nama, jenis, **k):
    d = {'id': id, 'tanggal': tgl, 'jam': jam, 'namaPelanggan': nama, 'caraBayar': k.pop('cara', 'Tunai'), 'jenis': jenis, 'hargaTotal': k.pop('n', 0), 'hppTotalSaatJual': k.pop('hpp', 0), 'oleh': k.pop('oleh', 'Owner')}
    d.update(k); return d
def literan(id, tgl, jam, nama, merk, liter, n, **k): return jual(id, tgl, jam, nama, 'literan', merkSumber=merk, jumlahLiter=liter, totalKg=round(liter * 0.82, 2), n=n, **k)
def karung(id, tgl, jam, nama, merk, jml, n, **k): return jual(id, tgl, jam, nama, 'karung', merkSumber=merk, namaProduk=merk + ' (karung utuh)', jumlahKarung=jml, beratKarungAcuan=50, totalKg=50 * jml, n=n, **k)
def batch(id, tgl, pemasok, cara, merk, kg, harga): return {'id': id, 'tanggal': tgl, 'jam': '10:00', 'pemasok': pemasok, 'caraBayar': cara, 'biayaBongkar': 0, 'merkList': [{'id': id * 10, 'merk': merk, 'satuan': 'karung', 'jumlahKarung': kg // 50, 'beratKarung': 50, 'totalKg': kg, 'hargaPerKg': harga, 'subtotalHarga': kg * harga}]}


KOTAK = {
  'penjualan': [
    literan(301, '2026-08-03', '08:10', 'Bu Rahma', 'Angsa', 3, 37500, hpp=30000),                                       # catatan pertama 3 Agu → Agustus TIDAK utuh
    karung(302, '2026-09-10', '09:00', 'Pak Darto', 'Angsa', 1, 690000, cara='Kredit', hpp=600000), karung(303, '2026-09-12', '16:10', 'Pak Darto', 'Angsa', 1, 690000, cara='Kredit', hpp=600000),
    karung(304, '2026-09-15', '16:00', '', 'IR42 Select', 2, 1560000, hpp=1400000),
    literan(305, '2026-09-16', '12:30', 'Mbak Yuni', 'IR64 Apex', 10, 130000, cara='QRIS', hpp=110000),
    literan(306, '2026-09-17', '07:30', 'Bu Sri', 'Angsa', 8, 100000, hpp=85000, dirinciPada='2026-09-17T13:15:00+07:00'),   # karcis: jam meja 07, disalin 13
    karung(307, '2026-09-18', '16:20', 'Uda Feri', 'IR42 Select', 1, 780000, cara='Kredit', hpp=700000, oleh='Ben'),
    karung(308, '2026-09-18', '16:40', '', 'Angsa', 2, 1380000, hpp=1250000, lokasi='gudang'),                            # dicatat perangkat di lokasi gudang
    literan(309, '2026-09-19', '08:15', '', 'Angsa', 3, 37500, hpp=30000),
    literan(310, '2026-09-01', '11:00', 'Mas Bimo', 'Angsa', 5, 70000, cara='Kredit', hpp=60000),
  ],
  'batchMasuk': [batch(401, '2026-08-20', 'CV Padi Jaya', 'utang', 'Angsa', 3000, 12000), batch(402, '2026-09-05', 'CV Padi Jaya', 'utang', 'IR42 Select', 1500, 14000), batch(403, '2026-09-01', 'UD Beras Makmur', 'tunai', 'IR64 Apex', 1000, 11500)],
  'utangPemasokMutasi': [{'id': 501, 'tipe': 'bayar', 'pemasok': 'CV Padi Jaya', 'nominal': 10000000, 'tanggal': '2026-09-08', 'jam': '19:00', 'bonId': '401'}],
  'katalogHargaKarung': [{'merk': 'Angsa', 'hargaPerKg': 12500}, {'merk': 'IR42 Select', 'hargaPerKg': 13800}, {'merk': 'IR64 Apex', 'hargaPerKg': 12000}],
  'katalogHargaKemasan': [{'id': 1, 'merk': 'Angsa', 'ukuran': 5, 'harga': 70000, 'diubahPada': '2026-09-15T12:10:00+07:00'}],
  'katalogHargaLiteran': [{'merk': 'Angsa', 'hargaPerLiter': 12500, 'diubahPada': '2026-09-15T12:20:00+07:00'}],
  'piutangMutasi': [
    {'id': 601, 'tipe': 'saldoAwal', 'namaPelanggan': 'Pak Hartawan', 'nominal': 250000, 'tanggal': '2022-07-15', 'catatan': 'Sisa dari catatan lama', 'dicatatDi': 'sistem'},
    {'id': 602, 'tipe': 'bayar', 'namaPelanggan': 'Mas Bimo', 'nominal': 20000, 'tanggal': '2026-09-14', 'jam': '17:00', 'caraBayar': 'Tunai', 'catatan': '', 'dicatatDi': 'sistem'},
  ],
  'tagihPelanggan': [{'id': 'tg1', 'kunci': 'pak darto', 'nama': 'Pak Darto', 'tanggal': '2026-09-14', 'jam': '10:00', 'janji': '2026-09-17', 'sisa': 1380000}, {'id': 'tg2', 'kunci': 'mas bimo', 'nama': 'Mas Bimo', 'tanggal': '2026-09-08', 'jam': '10:00', 'janji': '2026-09-12', 'sisa': 70000}],
  'pelangganCatatan': [{'id': 'pak darto', 'nama': 'Pak Darto', 'catatan': '', 'ciri': 'bapak-bapak', 'rute': '', 'cip': ['bapak-bapak'], 'kontak': '0813 0000 2290'}],
  'penyesuaianStok': [{'id': 701, 'merk': 'Angsa', 'tanggal': '2026-08-30', 'jam': '19:00', 'kgSistem': 100, 'kgFisik': 98, 'selisihKg': -2, 'alasan': 'susut'}, {'id': 702, 'merk': 'Angsa', 'tanggal': '2026-09-02', 'jam': '19:30', 'kgSistem': 90, 'kgFisik': 90, 'selisihKg': 0, 'nilaiRp': 0, 'alasan': ''}],
  'produksiKemasan': [{'id': 801, 'batchProduksi': 'p1', 'tanggal': '2026-09-10', 'jam': '10:00', 'merkTujuan': 'Angsa', 'namaProduk': 'Angsa', 'ukuranKemasan': 5, 'jumlahUnit': 20, 'kgDipakai': 100, 'sumberList': [{'merk': 'Angsa', 'kg': 100}], 'hppSumberPerKgDipakai': 12000, 'hppTotalBahan': 1200000, 'biayaTotal': 1200000}],
  'stokBahanKemasan': [{'id': 901, 'tipe': 'beli', 'jenis': '5kg_kembangbmw', 'jumlah': 200, 'hargaTotal': 400000, 'tanggal': '2026-08-15'}, {'id': 902, 'tipe': 'pakai', 'jenis': '5kg_kembangbmw', 'jumlah': 140, 'hargaTotal': 0, 'tanggal': '2026-09-10'},
                       {'id': 903, 'tipe': 'beli', 'jenis': '10kg_kembangbmw', 'jumlah': 100, 'hargaTotal': 300000, 'tanggal': '2026-08-15'}],
  'kasbonMutasi': [{'id': 1001, 'tipe': 'ambil', 'namaPegawai': 'Ben', 'nominal': 500000, 'tanggal': '2026-09-01'}, {'id': 1002, 'tipe': 'ambil', 'namaPegawai': 'Gama', 'nominal': 300000, 'tanggal': '2026-08-20'}, {'id': 1003, 'tipe': 'bayar', 'namaPegawai': 'Gama', 'nominal': 300000, 'tanggal': '2026-09-05'}],
  'perangkatStatus': [{'id': 'p-a1', 'nama': 'HP owner', 'aplikasi': 'baru', 'pada': '2026-09-19T02:55:00.000Z', 'antrean': 0, 'pemegang': 'Owner', 'lokasi': 'toko'}, {'id': 'p-b2', 'nama': '', 'aplikasi': 'sistem', 'pada': '2026-09-18T12:00:00.000Z', 'antrean': 2}],
  'logAktivitas': [{'id': 1101, 'pada': '2026-09-19T01:30:00.000Z', 'aksi': 'tulis', 'koleksi': 'penjualan', 'idDok': '309', 'oleh': 'Owner', 'perangkat': 'HP owner', 'ringkas': 'Angsa · Rp37.500'},
                   {'id': 1102, 'pada': '2026-09-18T09:40:00.000Z', 'aksi': 'tulis', 'koleksi': 'penjualan', 'idDok': '307', 'oleh': 'Ben', 'perangkat': 'Mac toko', 'ringkas': 'Uda Feri'},
                   {'id': 1103, 'pada': '2026-09-19T02:50:00.000Z', 'aksi': 'tulis', 'koleksi': 'piutangMutasi', 'idDok': '999', 'oleh': 'Owner', 'perangkat': 'HP owner', 'ringkas': 'x'}],
  'cadanganCatatan': [{'id': 1201, 'tanggal': '2026-09-09', 'jam': '20:00', 'perangkat': 'HP owner', 'nama': 'backup-batch-miqbal-2026-09-09.json', 'ukuranKb': 3200, 'dokumen': 1500, 'koleksi': 30, 'jenis': 'manual', 'ok': True}],
  # paket KPI laba (owner 24 Nov 2026): cek mingguan gudang terakhir 13 Sep → berikutnya 20 Sep (+1, belum aktif hari ini)
  'cekGudang': [{'id': 'cg-2026-09-13-1', 'tanggal': '2026-09-13', 'jam': '08:00', 'minggu': '2026-09-13', 'cek': {'timbangan': True, 'palet': True, 'bocor': True, 'lembap': True, 'kutu': True}, 'catatan': ''}],
  'pengingat': [{'id': 'cadangan|2026-09-16', 'jenis': 'cadangan', 'jatuh': '2026-09-16', 'status': 'selesai', 'catatan': 'sudah diunduh ke laptop'}, {'id': 'opname|2026-09-13', 'jenis': 'opname', 'jatuh': '2026-09-13', 'status': 'tunda', 'tundaHari': 2, 'tundaKali': 1}],
  # owner 26 Nov 2026: hari tagih tetap (bawaan Sabtu) DIMATIKAN di kotak ini — KINI 19 Sep 2026 = Sabtu; kalender pengingat di bawah menguji jadwal lama.
  # Pengingat hari tagih dijaga uji_bon_eceran.py.
  'aturanToko': [{'id': 'pelanggan', 'hariTagih': -1}, {'id': 'lokasi', 'daftar': [{'id': 'toko', 'nama': 'Toko M.IQBAL', 'alamat': '', 'utama': True}, {'id': 'gudang', 'nama': 'Gudang belakang', 'alamat': 'belakang toko', 'utama': False}], 'pengantar': ['Ben', 'Gama']}, {'id': 'catatStok', 'tempoHari': 21, 'minKarung': 60, 'batasSelisih': 3, 'ambangSusutPositif': 250000}],
  'pindahStok': [{'id': 1301, 'pasangan': 1301, 'tipe': 'keluar', 'lokasi': 'toko', 'dari': 'toko', 'ke': 'gudang', 'merk': 'Angsa', 'kg': 200, 'pengantar': 'Ben', 'tanggal': '2026-09-11', 'jam': '09:00'}, {'id': 1302, 'pasangan': 1301, 'tipe': 'masuk', 'lokasi': 'gudang', 'dari': 'toko', 'ke': 'gudang', 'merk': 'Angsa', 'kg': 200, 'pengantar': 'Ben', 'tanggal': '2026-09-11', 'jam': '09:00'}],
  'persetujuan': [{'id': 'm1', 'dari': 'Ben', 'peran': 'ben', 'tindakan': 'nego', 'teks': 'Nego 1 karung Angsa', 'nominal': 630000, 'tanggal': '2026-09-19', 'jam': '09:12', 'status': 'menunggu', 'pada': '2026-09-19T02:12:00.000Z'},
                  {'id': 'm2', 'dari': 'Gama', 'peran': 'karyawan', 'tindakan': 'jualBon', 'teks': 'Bon Warung Sari', 'nominal': 260000, 'tanggal': '2026-09-19', 'jam': '09:05', 'status': 'menunggu', 'pada': '2026-09-19T02:05:00.000Z'},
                  {'id': 'm0', 'dari': 'Ben', 'peran': 'ben', 'tindakan': 'koreksi', 'teks': 'Koreksi nota lama', 'nominal': 0, 'tanggal': '2026-09-18', 'jam': '15:00', 'status': 'disetujui', 'diputusTanggal': '2026-09-18', 'pada': '2026-09-18T08:00:00.000Z'}],
  'pemasokCatatan': [],
}

SKENARIO = r"""
var gagal = [], lulus = 0;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + ket : '')); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var KINI = new Date(Date.now()); var W = { tanggal: '2026-09-19', jam: '10:00', kini: '2026-09-19T03:00:00.000Z', idUnik: (function () { var n = 9000; return function () { n += 1; return n; }; })() };
var ANTRE = [{ koleksi: 'piutangMutasi', id: '999', ringkas: 'x', pada: '2026-09-19T02:50:00.000Z' }]; var LOKAL = { antre: ANTRE, idPerangkat: 'p-a1', lsKb: 4300, autoTanggal: null };
var J = function (x) { return JSON.stringify(x); };
// ---- PITA JAM (N9) & silang jam
var SL = mnSilangJam(); var sj = function (id) { return SL.find(function (k) { return k.id === id; }); };
ok('silang: nota meja = jam di nota TANPA karcis (306 dirinci tidak ikut): pagi 3 · tengah 2 · sore 4 dari 9; karcis 1 di tengah hari (jam disalin 13); harga 2 tulisan berjam di tengah hari (katalog karung tanpa cap waktu tidak dihitung); opname 2 di malam',
  J(sj('jual').sel) === '[0,3,2,4,0]' && sj('jual').n === 9 && J(sj('karcis').sel) === '[0,0,1,0,0]' && J(sj('harga').sel) === '[0,0,2,0,0]' && sj('harga').n === 2 && sj('harga').tot === 5 && J(sj('opname').sel) === '[0,0,0,0,2]', J(SL.map(function (k) { return k.id + ':' + J(k.sel); })));
var PT = susunPita(KINI);
ok('pita: jam 10 = Pagi; tujuh baris SELALU tujuh dan urutannya tetap (jual, karcis, tutup, belanja, bon, opname, harga) walau nol; jual 3 tulisan = 33,3% dari 9', PT.bagian.nama === 'Pagi' && PT.isi.length === 7 && J(PT.isi.map(function (b) { return b.id; })) === '["jual","karcis","tutup","belanja","bon","opname","harga"]' && PT.isi[0].angka === '3' && /33,3%/.test(PT.isi[0].sub) && PT.isi[2].angka === '0', J(PT.isi.map(function (b) { return b.id + '=' + b.angka; })));
ok('pita: ganti bagian ke Sore → jual 4 (PUNCAKNYA), buku bon 1 di urutan KELIMA (urutan tetap, bukan menurut jumlah); daftar bagian 5, yang sekarang Pagi', susunPita(KINI, 3).isi[0].angka === '4' && /PUNCAKNYA/.test(susunPita(KINI, 3).isi[0].sub) && susunPita(KINI, 3).isi[4].id === 'bon' && susunPita(KINI, 3).isi[4].angka === '1' && susunPita(KINI, 3).isi[1].id === 'karcis' && PT.daftarBagian.length === 5 && PT.daftarBagian[1].sekarang === true && PT.sekarang === 1, J(susunPita(KINI, 3).isi[0]));
ok('jam: mnJam membaca HH:MM, HH.MM, ISO (jam setempat) dan menolak sampah', mnJam('16:20') === 16 && mnJam('07.05') === 7 && mnJam('2026-09-17T13:15:00+07:00') === 13 && mnJam('') === null && mnJam('abc') === null && mnBagianDari(5) === 0 && mnBagianDari(23) === 4);
// ---- LACI (N1 + Sistem)
var LC = susunLaci(KINI, LOKAL); var br = function (id) { var r = null; LC.forEach(function (g) { g.isi.forEach(function (b) { if (b.id === id) r = b; }); }); return r; };
var UP = hitungUtangPemasok(); var totalUP = UP.reduce(function (a, x) { return a + x.totalUtang; }, 0);
ok('laci: tiga kelompok 3 · 4 · 9 baris (Buku besar, Alat toko, Toko ini + Lokasi, Pengingat, Target & ambang, Rutin, Buku pegangan & Riwayat — paket P6: + Rutin)', LC.length === 3 && J(LC.map(function (g) { return g.isi.length; })) === '[3,4,9]', J(LC.map(function (g) { return g.id + ':' + g.isi.length; })));
ok('laci pemasok: angka = mesin beku (26 jt + 21 jt = 47 jt), 1 pemasok, 2 bon terbuka; bon 20 Agu lewat tempo 21 hari (tempo umum, kartu kosong) → AWAS, tujuan layar Harga & Pemasok → Bon', totalUP === 47000000 && br('pemasok').angka === 'Rp47.000.000' && /1 pemasok · 2 bon terbuka · 1 lewat tempo/.test(br('pemasok').sub) && br('pemasok').awas && br('pemasok').tujuan.ke === 'harga' && br('pemasok').tujuan.keluarga === 'bon', J(br('pemasok')) + ' ' + totalUP);
var PI = hitungPiutang().filter(function (x) { return x.sisa > 0; }); var totalPI = PI.reduce(function (a, x) { return a + x.sisa; }, 0);
ok('laci pelanggan: angka = mesin beku piutang; Pak Hartawan (2022, tanpa bayar) macet → AWAS; tujuan Pelanggan → Bon', br('pelanggan').angka === RP(totalPI) && /macet/.test(br('pelanggan').sub) && br('pelanggan').awas && br('pelanggan').tujuan.keluarga === 'bon', J(br('pelanggan')) + ' ' + totalPI);
ok('laci laporan: umur buku 48 hari sejak 3 Agu; sub menyebut laba bersih bulan ini; tujuan Laporan → Laba (putaran 19)', br('laporan').angka === '48 hari' && /catatan pertama 3 Agu 2026/.test(br('laporan').sub) && /laba bersih bulan ini/.test(br('laporan').sub) && br('laporan').tujuan.ke === 'laporan' && br('laporan').tujuan.keluarga === 'laba', J(br('laporan')));
ok('laci harga: 5 baris (karung 3 · kemasan 1 · literan 1); IR42 Select dijual 13.800 di bawah modal 14.000 → "1 merek karung di bawah modal", AWAS', br('harga').angka === '5 baris' && br('harga').cap === 'karung 3 · kemasan 1 · literan 1' && /1 merek karung di bawah modal/.test(br('harga').sub) && br('harga').awas, J(br('harga')));
ok('laci opname: 2 catatan, terakhir 2 Sep (17 hari) → AWAS (≥ 14 hari); 1 catatan lama tanpa kolom rupiah disebut; tujuan Stok → Cocokkan', br('opname').angka === '2 catatan' && /17 hari lalu/.test(br('opname').cap) && br('opname').awas && /1 catatan lama tanpa kolom rupiah/.test(br('opname').sub) && br('opname').tujuan.lembar === 'cocok', J(br('opname')));
ok('laci produksi: 1 adukan bulan ini; tutup buku: belum pernah (era kosong), tidak awas karena bukunya baru tahun ini', br('produksi').angka === '1 adukan' && br('tutupBuku').angka === 'belum pernah' && br('tutupBuku').awas === false && br('tutupBuku').tujuan.ke === 'uang' && br('tutupBuku').tujuan.keluarga === 'buku', J([br('produksi'), br('tutupBuku')]));
ok('laci perangkat: 2 perangkat (1 bernama · 1 belum), 1 berdenyut hari ini, 1 catatan perangkat ini belum sampai + 2 menunggu di perangkat lain → AWAS', br('perangkat').angka === '2 perangkat' && br('perangkat').cap === '1 bernama · 1 belum dinamai' && /1 berdenyut hari ini · 1 catatan perangkat ini belum sampai server · 2 menunggu di perangkat lain/.test(br('perangkat').sub) && br('perangkat').awas, J(br('perangkat')));
ok('laci peran: 2 permintaan menunggu owner → AWAS; cadangan terakhir 9 Sep (10 hari, lebih dari jadwal 7) → AWAS; lokasi 2, utama Toko; pengingat menyebut yang lewat', br('peran').angka === '2 menunggu' && br('peran').awas && br('cadangan').angka === '9 Sep 2026' && br('cadangan').awas && br('lokasi').angka === '2 lokasi' && br('lokasi').cap === 'utama: Toko M.IQBAL' && br('pengingat').awas && /lewat/.test(br('pengingat').cap), J([br('peran'), br('cadangan'), br('lokasi'), br('pengingat')]));
// ---- TANYA (N2)
var TQ = susunTanya(KINI); var tq = function (id) { return TQ.find(function (t) { return t.id === id; }); };
ok('tanya: sepuluh pertanyaan, semuanya punya angka & jawaban', TQ.length === 10 && TQ.every(function (t) { return t.angka && t.sub && t.tujuan && t.tujuan.teks; }), J(TQ.map(function (t) { return t.id + '=' + t.angka; })));
ok('tanya utang: angka = mesin, jawaban menyebut pemasok & bon lewat tempo; bon berikutnya = bon 20 Agu jatuh 10 Sep (sudah lewat 9 hari) — bukan bon yang jatuh 26 Sep', tq('utang').angka === 'Rp47.000.000' && /CV Padi Jaya Rp47.000.000/.test(tq('utang').sub) && /1 bon lewat tempo/.test(tq('utang').sub) && tq('jatuh').angka === '10 Sep 2026' && /sudah lewat 9 hari/.test(tq('jatuh').sub) && tq('jatuh').awas, J([tq('utang'), tq('jatuh')]));
// Paket F1 (owner 8 Okt 2026): bon lama BERGULIR (kartu pemasok "bon lama ikut kedatangan terakhir") — Menu & Pengingat memakai aturan yang sama dengan Bon pemasok
var LAMA_F1 = { koleksi: 'utangPemasokMutasi', data: { id: 9701, tipe: 'saldoAwal', pemasok: 'UD Beras Makmur', nominal: 5000000, tanggal: '2026-08-25', jam: '23:02', bonTanggal: '2026-07-01', catatan: 'bon lama bergulir (contoh)' } };
var KARTU_F1 = { koleksi: 'pemasokCatatan', data: { id: 'ud beras makmur', nama: 'UD Beras Makmur', kontak: '', catatan: '', orang: '', tempo: 0, bonLamaBergulir: true } };
var F1A = denganCacheSementara([LAMA_F1], function () { var T = susunTanya(KINI).find(function (t) { return t.id === 'utang'; }); var P = ssSumberPengingat(KINI, LOKAL).find(function (x) { return x.id === 'bon|9701'; }); return { utang: T.sub, p: P }; });
var F1B = denganCacheSementara([LAMA_F1, KARTU_F1], function () { var T = susunTanya(KINI).find(function (t) { return t.id === 'utang'; }); var P = ssSumberPengingat(KINI, LOKAL).find(function (x) { return x.id === 'bon|9701'; }); return { utang: T.sub, p: P }; });
ok('F1 Menu & Pengingat: bon lama 1 Jul (tempo umum 21) LEWAT → 2 bon lewat tempo, pengingat jatuh 22 Jul; kartu dicentang "ikut kedatangan terakhir" (UD Beras Makmur datang 1 Sep) → jatuh 22 Sep, tidak lewat, 1 bon lewat tempo, ket "bon lama bergulir"',
  /2 bon lewat tempo/.test(F1A.utang) && F1A.p && F1A.p.jatuh === '2026-07-22' && /1 bon lewat tempo/.test(F1B.utang) && F1B.p && F1B.p.jatuh === '2026-09-22' && /bon lama bergulir · ikut kedatangan 1 Sep/.test(F1B.p.ket), J([F1A, F1B]));
ok('tanya kas & kekayaan: titik kas belum disetel → "belum bisa dihitung" (tidak ditebak), dua-duanya', tq('kas').angka === 'belum bisa dihitung' && /Titik kas belum disetel/.test(tq('kas').sub) && tq('kaya').angka === 'belum bisa dihitung', J([tq('kas'), tq('kaya')]));
var LB = hitungLabaBersihRentang('2026-09-01', '2026-09-19');
ok('tanya laba: angka = laba bersih bulan ini dari mesin; jawaban menyebut margin kotor & biaya toko', tq('laba').angka === RP(LB.labaBersih) && /margin kotor/.test(tq('laba').sub) && /biaya toko/.test(tq('laba').sub), J(tq('laba')) + ' ' + LB.labaBersih);
// 39b no. 38 (owner 30 Sep): selisih laci tutup hari = baris lebih/kurang kas di laba — "Bulan ini toko untung berapa?" & laci Laporan memakai laba yang sama dengan Laporan
var TH38 = [{ koleksi: 'tutupHari', data: { id: '2026-09-15', tanggal: '2026-09-15', jam: '21:00', sistemBaru: true, selisih: 40000, selisihLaci: 40000, alasanSelisih: 'Ada penjualan belum dicatat' } }];
ok('39b-38 tanya laba & laci Laporan dengan LEBIH 40.000 (15 Sep): angka = laba mesin + 40.000; jawaban menyebut "± lebih/kurang kas Rp40.000"; tanpa selisih kalimatnya tidak menyebutnya',
  !/lebih\/kurang kas/.test(tq('laba').sub) && denganCacheSementara(TH38, function () { var t = susunTanya(KINI).find(function (x) { return x.id === 'laba'; }); var b = null; susunLaci(KINI, LOKAL).forEach(function (g) { g.isi.forEach(function (x) { if (x.id === 'laporan') b = x; }); });
    return t.angka === RP(LB.labaBersih + 40000) && /± lebih\/kurang kas Rp40\.000/.test(t.sub) && b.sub.indexOf('laba bersih bulan ini sampai hari ini ' + RP(LB.labaBersih + 40000)) >= 0; }),
  J(denganCacheSementara(TH38, function () { return susunTanya(KINI).find(function (x) { return x.id === 'laba'; }); })));
ok('tanya piutang: angka = mesin; menyebut jumlah nama & macet; tanya lantai: merek paling tipis IR42 Select −Rp200/kg, 1 merek di bawah modal, AWAS', tq('piutang').angka === RP(totalPI) && /nama\./.test(tq('piutang').sub) && /macet/.test(tq('piutang').sub) && tq('lantai').angka === '−Rp200/kg' && /IR42 Select/.test(tq('lantai').sub) && /1 merek sudah berdiri di bawah modalnya/.test(tq('lantai').sub) && tq('lantai').awas, J([tq('piutang'), tq('lantai')]));
// PRM-12 (sisa bug 4 Des 2026): kalimat Menu › Tanya menyebut SUMBER angka yang dipakai — tempo dari tempoPemasok (kartu > tempo umum), tanggal DASAR bon yang
// bergulir (kedatangan terakhir), dan modal FIFO (karung berikutnya) vs rata-rata menurut saklar. Angkanya tidak berubah, hanya kalimatnya.
var KARTU_P12 = { koleksi: 'pemasokCatatan', data: { id: 'cv padi jaya', nama: 'CV Padi Jaya', kontak: '', catatan: '', orang: '', tempo: 14, bonLamaBergulir: false } };
var P12A = denganCacheSementara([KARTU_P12], function () { return susunTanya(KINI).find(function (t) { return t.id === 'jatuh'; }); });
ok('PRM-12 jatuh: kartu CV Padi Jaya tempo 14 → bon 20 Agu jatuh 3 Sep DAN kalimatnya "tempo 14 hari (kartu pemasok) → sudah lewat 16 hari" (bukan tempo Atur pencatatan stok); tanpa kartu: "tempo umum 21 hari"',
  P12A.angka === '3 Sep 2026' && /dari 20 Agu 2026 — tempo 14 hari \(kartu pemasok\) → sudah lewat 16 hari/.test(P12A.sub) && !/Atur pencatatan stok/.test(P12A.sub) && /dari 20 Agu 2026 — tempo umum 21 hari/.test(tq('jatuh').sub) && !/Atur pencatatan stok/.test(tq('jatuh').sub), J([P12A, tq('jatuh')]));
var KARTU_P12B = { koleksi: 'pemasokCatatan', data: { id: 'ud beras makmur', nama: 'UD Beras Makmur', kontak: '', catatan: '', orang: '', tempo: 3, bonLamaBergulir: true } };
var P12B = denganCacheSementara([LAMA_F1, KARTU_P12B], function () { return susunTanya(KINI).find(function (t) { return t.id === 'jatuh'; }); });
ok('PRM-12 jatuh bon lama BERGULIR (kartu tempo 3, kedatangan terakhir 1 Sep): jatuh 4 Sep dan kalimatnya menyebut dasar 1 Sep + "bon 1 Jul 2026 bergulir ikut kedatangan terakhir" + tempo kartu',
  P12B.angka === '4 Sep 2026' && /Bon UD Beras Makmur Rp5\.000\.000 dari 1 Sep 2026 \(bon 1 Jul 2026 bergulir ikut kedatangan terakhir\) — tempo 3 hari \(kartu pemasok\) → sudah lewat 15 hari/.test(P12B.sub), J(P12B));
var FIFO_P12 = { koleksi: 'aturanToko', data: { id: 'catatStok', tempoHari: 21, minKarung: 60, batasSelisih: 3, ambangSusutPositif: 250000, modalFifoMulai: '2026-08-01' } };
var P12C = denganCacheSementara([FIFO_P12], function () { return susunTanya(KINI).find(function (t) { return t.id === 'lantai'; }); });
ok('PRM-12 lantai: saklar FIFO nyala (catatStok.modalFifoMulai) → "di atas modal karung berikutnya (FIFO)", angka tetap −Rp200/kg; saklar mati → "di atas modal rata-rata" tanpa kata FIFO',
  P12C.angka === '−Rp200/kg' && /IR42 Select \(untung −Rp200\/kg di atas modal karung berikutnya \(FIFO\)\)/.test(P12C.sub) && !/rata-rata/.test(P12C.sub) && /di atas modal rata-rata\)/.test(tq('lantai').sub) && !/FIFO/.test(tq('lantai').sub), J([P12C, tq('lantai')]));
ok('tanya jam: margin 30 hari terbesar jam 16 (160.000 + 90.000 + 80.000 + 130.000 = 460.000 dari 4 baris), kedua jam 09 (90.000)', tq('jam').angka === '16:00' && /Rp460.000 dari 4 baris/.test(tq('jam').sub) && /Kedua: 09:00 \(Rp90.000\)/.test(tq('jam').sub), J(tq('jam')));
var tJ = denganCacheSementara([{ koleksi: 'penjualan', data: { id: 399, tanggal: '2026-09-18', jam: '10:05', jenis: 'kasir_darurat_nominal', hargaTotal: 900000, caraBayar: 'Tunai', namaPelanggan: '' } }], function () { return susunTanya(KINI).find(function (x) { return x.id === 'jam'; }); });
ok('LBH-5 / PRM-6 tanya jam: karcis kasir darurat belum dirinci (tanpa modal) TIDAK dihitung untung penuh — jam 16 tetap teratas, disebut "1 baris tanpa modal (Rp900.000 …) tidak ikut"', tJ.angka === '16:00' && /Rp460\.000 dari 4 baris/.test(tJ.sub) && /1 baris tanpa modal \(Rp900\.000, mis\. karcis darurat belum dirinci\) tidak ikut\./.test(tJ.sub), J(tJ));
ok('tanya rak & saksi: merek dengan nilai rak terbesar disebut dengan persennya (desimal KOMA); QRIS 130.000 dari omzet semua nota 5.475.000 = 2,4% → AWAS (< 10%)', /\d,\d% nilai rak beras di Angsa/.test(tq('rak').sub) && tq('saksi').angka === '2,4%' && tq('saksi').awas && /Rp130.000 dari Rp5.475.000/.test(tq('saksi').sub), J([tq('rak'), tq('saksi')]));
// ---- 39b no. 4: kelebihan bayar pelanggan disebut di laci & jawaban (dulu disaring sisa > 0 dengan diam); angka bon tetap mesin
(function () {
  ok('39b-4 tanpa sisa negatif: laci & jawaban piutang tidak menyebut kelebihan bayar', !/kelebihan bayar/i.test(br('pelanggan').sub) && !/Kelebihan bayar/.test(tq('piutang').sub), J([br('pelanggan').sub, tq('piutang').sub]));
  var piu0 = cacheMentah('piutang').slice();
  pasok('piutangMutasi', piu0.concat([{ id: 691, tipe: 'saldoAwal', namaPelanggan: 'Bu Wati', nominal: 50000, tanggal: '2026-09-18', catatan: '', dicatatDi: 'sistem' }, { id: 692, tipe: 'bayar', namaPelanggan: 'Bu Wati', nominal: 80000, tanggal: '2026-09-19', jam: '09:00', caraBayar: 'Tunai', catatan: '', dicatatDi: 'kasir' }]));
  var LC4 = susunLaci(KINI, LOKAL); var pl = null; LC4.forEach(function (g) { g.isi.forEach(function (b) { if (b.id === 'pelanggan') pl = b; }); }); var TQ4 = susunTanya(KINI); var tp = TQ4.find(function (t) { return t.id === 'piutang'; }), tk = TQ4.find(function (t) { return t.id === 'kaya'; });
  ok('39b-4 laci Pelanggan & piutang: sub menyebut " · kelebihan bayar Rp30.000", AWAS; angkanya TETAP piutang mesin (sisa > 0)', pl && / · kelebihan bayar Rp30\.000/.test(pl.sub) && pl.awas && pl.angka === RP(totalPI), J(pl));
  ok('39b-4 tanya piutang: "Kelebihan bayar pelanggan Rp30.000 (Bu Wati) — uang pelanggan dipegang toko.", AWAS; tanya kaya ikut AWAS', tp && / Kelebihan bayar pelanggan Rp30\.000 \(Bu Wati\) — uang pelanggan dipegang toko\.$/.test(tp.sub) && tp.awas && tp.angka === RP(totalPI) && tk && tk.awas, J([tp, tk]));
  var OR4 = susunMenurutOrang(KINI); var pb4 = (OR4.find(function (g) { return g.id === 'pembeli'; }) || { isi: [] }); var rw = pb4.isi.find(function (b) { return b.id === 'pl-bu wati'; });
  ok('39b-4 B3 menu Orang › Pembeli: baris "Bu Wati · kelebihan bayar Rp30.000 — uang pelanggan dipegang toko" AWAS menuju bukunya; ket menyebut "1 nama sisa bonnya di bawah nol"', rw && rw.sub === 'kelebihan bayar Rp30.000 — uang pelanggan dipegang toko' && rw.awas && rw.tujuan.keluarga === 'bon' && rw.tujuan.orang === 'bu wati' && / · 1 nama sisa bonnya di bawah nol$/.test(pb4.ket), J(pb4));
ok('PRM-7 cari: "harian" & "buku kas" menemukan Laporan › Harian (dulu entrinya tertelan komentar)', susunCari(KINI, 'harian').hasil.some(function (r) { return r.judul === 'Harian' && r.tujuan && r.tujuan.keluarga === 'harian'; }) && susunCari(KINI, 'buku kas').hasil.some(function (r) { return r.judul === 'Harian'; }), J(susunCari(KINI, 'harian').hasil.map(function (r) { return r.judul; })));
  var CR4 = susunCari(KINI, 'wati'); var cw = CR4.hasil.find(function (h) { return h.jenis === 'orang' && h.judul === 'Bu Wati'; });
  ok('39b-4 B3 cari "wati": sub "kelebihan bayar Rp30.000 · … kali datang"', cw && /^kelebihan bayar Rp30\.000 · \d+ kali datang$/.test(cw.sub), J(CR4.hasil));
  ok('39b-4 B4 tanya kaya: kalimat kelebihan bayar ADA juga saat kas belum terhitung ("begitu kas bisa dihitung …") atau saat terhitung ("kekayaan ini lebih besar …")', tk && (tk.angka === 'belum bisa dihitung' ? /Kelebihan bayar pelanggan Rp30\.000 belum dihitung sebagai kewajiban — begitu kas bisa dihitung, kekayaan akan terbaca lebih besar sebesar itu\.$/.test(tk.sub) : /Kelebihan bayar pelanggan Rp30\.000 belum dihitung sebagai kewajiban — kekayaan ini lebih besar sebesar itu\./.test(tk.sub)), J(tk));
  pasok('piutangMutasi', piu0.concat([{ id: 693, tipe: 'saldoAwal', namaPelanggan: 'Pak Yoga', nominal: 100000, tanggal: '2026-09-10', catatan: '', dicatatDi: 'sistem' }, { id: 694, tipe: 'hapusBuku', namaPelanggan: 'Pak Yoga', nominal: 100000, alasan: 'pindah', tanggal: '2026-09-18', dicatatDi: 'sistem' }, { id: 695, tipe: 'bayar', namaPelanggan: 'Pak Yoga', nominal: 100000, tanggal: '2026-09-19', jam: '09:10', caraBayar: 'Tunai', catatan: '', dicatatDi: 'kasir' }]));
  var tp5 = susunTanya(KINI).find(function (t) { return t.id === 'piutang'; }), tk5 = susunTanya(KINI).find(function (t) { return t.id === 'kaya'; });
  ok('39b-4 B1 hapus buku 100.000 lalu dibayar 100.000: jawaban piutang "Hapus buku yang ternyata dibayar Rp100.000 (Pak Yoga) — hapus bukunya perlu dibalik, bukan uang pelanggan." — BUKAN kelebihan bayar; kaya TIDAK menyebut kekayaan lebih besar', tp5 && / Hapus buku yang ternyata dibayar Rp100\.000 \(Pak Yoga\) — hapus bukunya perlu dibalik, bukan uang pelanggan\.$/.test(tp5.sub) && !/Kelebihan bayar/.test(tp5.sub) && !/Kelebihan bayar/.test(tk5.sub), J([tp5, tk5]));
  pasok('piutangMutasi', piu0);
})();
// ---- JAM (N5) · ORANG (N6) · TERTUTUP (N8)
var MJ = susunMenurutJam(KINI);
ok('menurut jam: lima laci, Pagi bertanda sekarang, isi diurut dari yang terbanyak (Pagi: jual 3 di atas)', MJ.length === 5 && MJ[1].sekarang && MJ[1].isi[0].id === 'jual-1' && MJ[1].isi[0].angka === '3' && MJ[1].isi.length === 7, J(MJ.map(function (g) { return g.nama + ':' + g.isi[0].id; })));
var MO = susunMenurutOrang(KINI); var mo = function (id) { return MO.find(function (g) { return g.id === id; }); };
ok('menurut orang: Ben (kasbon 500.000 belum kembali) berdiri di dua sisi buku; Gama lunas persis di Pegawai; pemasok CV Padi Jaya; pembeli terbesar Pak Darto → tujuan bonnya; penulis: Owner terbanyak, Ben 1 baris',
  mo('duaSisi') && mo('duaSisi').isi[0].judul === 'Ben' && mo('duaSisi').isi[0].angka === 'Rp500.000' && mo('pegawai').isi[0].judul === 'Gama' && mo('pemasok').isi[0].judul === 'CV Padi Jaya' && mo('pembeli').isi[0].judul === 'Pak Darto' && mo('pembeli').isi[0].tujuan.orang === 'pak darto' && mo('penulis').isi[0].judul === 'Owner' && mo('penulis').isi.some(function (b) { return b.judul === 'Ben' && b.angka === '1'; }), J(MO.map(function (g) { return g.id + ':' + g.isi.map(function (b) { return b.judul; }).join('/'); })));
var TT = susunTertutup(KINI)[0]; var tt = function (id) { return TT.isi.find(function (p) { return p.id === id; }); };
ok('tertutup: tutup buku T (era kosong) · bulan penuh T (catatan mulai 3 Agu, Agustus tidak utuh) · opname rupiah TERBUKA (1 dari 2 punya rupiah) · kartu pemasok T (nol) · hapus buku TERBUKA · telusur T; kepala "4 dari 6 pintu"',
  tt('tutupBuku').tertutup && tt('bulanPenuh').tertutup && !tt('opnameRupiah').tertutup && tt('kartuPemasok').tertutup && !tt('hapusBuku').tertutup && tt('telusur').tertutup && /^4 dari 6 pintu/.test(TT.ket), J(TT.isi.map(function (p) { return p.id + '=' + p.tertutup; })) + ' ' + TT.ket);
// ---- CARI
ok('cari: "angsa" → merek beras & kemasan; "bon" → layar; "darto" → orang (tujuan kartunya); satu huruf → tidak mencari', susunCari(KINI, 'angsa').hasil.some(function (r) { return r.jenis === 'merek' && r.judul === 'Angsa'; }) && susunCari(KINI, 'bon').hasil.some(function (r) { return r.jenis === 'layar'; }) && susunCari(KINI, 'darto').hasil.some(function (r) { return r.jenis === 'orang' && r.tujuan.orang === 'pak darto'; }) && susunCari(KINI, 'a').hasil.length === 0 && susunCari(KINI, 'zzzz').kosong, J(susunCari(KINI, 'angsa').hasil.map(function (r) { return r.jenis + ':' + r.judul; })));
// audit P2 (K5): laci itu bernama "Toko ini" (N1 dikunci, nama tidak diganti) — kata "sistem" (nama lamanya) tetap menemukannya di Menu
var CRs = susunCari(KINI, 'sistem'); var lacT = LC.filter(function (g) { return g.id === 'toko'; })[0];
ok('audit P2 · cari "sistem" → Perangkat & antrean, Peran & persetujuan, Cadangan & simpanan (laci Toko ini, tujuan layar Sistem); keterangan laci Toko ini menyebut sistem',
  ['Perangkat & antrean', 'Peran & persetujuan', 'Cadangan & simpanan'].every(function (n) { return CRs.hasil.some(function (r) { return r.jenis === 'layar' && r.judul === n && r.tujuan.ke === 'sistem'; }); })
  && !!lacT && lacT.nama === 'Toko ini' && /sistem/.test(lacT.ket), J([CRs.hasil.map(function (r) { return r.judul; }), lacT && lacT.ket]));
// ---- SS1 PERANGKAT & JEJAK
var PR = ssPerangkat(KINI, ANTRE, 'p-a1');
ok('perangkat: HP owner (denyut 5 menit lalu) HIDUP & perangkat ini; perangkat tanpa nama denyut kemarin tidak hidup, 2 antrean di sana; antrean perangkat ini 1, umur 10 menit (belum lama, batas 30)', PR.daftar[0].ini && PR.daftar[0].hidup && PR.daftar[0].menitLalu === 5 && PR.daftar[1].nama === '(belum dinamai)' && !PR.daftar[1].hidup && PR.lainAntre === 2 && PR.nAntre === 1 && PR.antre[0].lama === 10 && PR.antre[0].terlalu === false && PR.antre[0].nama === 'Buku bon', J(PR.daftar.map(function (d) { return d.nama + ':' + d.menitLalu + ':' + d.hidup; })) + ' ' + J(PR.antre));
ok('perangkat: antrean berumur 40 menit ditandai LAMA (batas 30 menit dari Atur)', ssPerangkat(KINI, [{ koleksi: 'penjualan', id: '1', pada: '2026-09-19T02:20:00.000Z' }], 'p-a1').antre[0].terlalu === true);
var JK = ssJejak(KINI, ANTRE, '');
ok('jejak: 3 tulisan, 2 hari ini; yang masih di antrean (piutangMutasi 999) BELUM sampai, nota 309 sampai; terbaru dulu; saring Ben → 1', JK.semua === 3 && JK.hariIni === 2 && JK.belumSampai === 1 && JK.tampil[0].id === '1103' && JK.tampil[0].sampai === false && JK.tampil[1].sampai === true && ssJejak(KINI, ANTRE, 'Ben').tampil.length === 1 && JK.perOrang[0].nama === 'Owner', J(JK.tampil.map(function (l) { return l.id + ':' + l.sampai + ':' + l.jam; })));
// ---- SS2 PERAN & PERSETUJUAN
var PN = ssPeran();
ok('peran: bawaan desain — Ben 12 sendiri · 4 minta owner · 3 tidak; karyawan 7 · 1 · 11 (nilai kisi tersimpan tetap); YANG DIGAMBAR = kebenaran server (23c): Ben 11 boleh · 1 tertutup server (hitung laci; kedatangan dibuka rules v15, owner 22 Nov 2026) · 4 · 3, karyawan 6 · 1 tertutup server (kedatangan) · 1 · 11 (rules v33 19 Des 2026: + retur dari nota — Penjaga laci sendiri, karyawan tidak; B3 18 Nov: + antar — Ben sendiri, karyawan tidak; + terima antar — keduanya sendiri; B4 18 Nov: + pesanan — Ben sendiri, karyawan tidak); owner semua boleh (B1 16 Nov: + hargaPelanggan — Ben minta owner, karyawan tidak boleh)',
  PN.peran[1].ket === '11 boleh sendiri · 1 tertutup server · 4 minta owner · 3 tidak boleh' && PN.peran[2].ket === '6 boleh sendiri · 1 tertutup server · 1 minta owner · 11 tidak boleh' && PN.hak('ben', 'retur') === 'sendiri' && PN.hak('karyawan', 'retur') === 'tidak' && PN.hak('ben', 'hitungLaci') === 'sendiri' && PN.hak('karyawan', 'kedatangan') === 'sendiri' && PN.hak('owner', 'hapus') === 'sendiri' && PN.hak('karyawan', 'isiUlang') === 'sendiri', J(PN.peran));   // putaran 39: + isiUlang (rules v5) → Ben 8 sendiri, karyawan 6
var PH = susunPutarHak('ben', 'nego', W);
ok('putar hak: Ben nego "minta owner" → "tidak boleh" (putaran sendiri → owner → tidak), dokumen aturanToko/peran menyimpan jejaknya; hak owner DITOLAK', PH.dokumen && PH.dokumen[0].data.id === 'peran' && PH.dokumen[0].data.hak.penjagaLaci.nego === 'tidak' && PH.dokumen[0].data.hak.karyawan.jualBon === 'owner' && PH.dokumen[0].data.jejak.length === 1 && /minta owner → tidak boleh/.test(PH.dokumen[0].data.jejak[0].teks) && !!susunPutarHak('owner', 'nego', W).tolak && /owner/i.test(susunAturSistem('peran', { hak: { owner: { nego: 'tidak' } } }, W).tolak || ''), J(PH));
pasok('aturanToko', KOTAK.aturanToko.concat([PH.dokumen[0].data])); var PH2 = susunPutarHak('ben', 'nego', W); ok('putar hak lagi: tidak boleh → boleh sendiri; jejak jadi 2', PH2.dokumen[0].data.hak.penjagaLaci.nego === 'sendiri' && PH2.dokumen[0].data.jejak.length === 2, J(PH2)); pasok('aturanToko', KOTAK.aturanToko);
var PS = ssPersetujuan(KINI);
ok('persetujuan: 2 menunggu (terbaru dulu: m1 lalu m2), 1 riwayat; yang kecil (≤ 300.000) cuma m2; saran m2: karyawan bon = minta owner memang', PS.menunggu.length === 2 && PS.menunggu[0].id === 'm1' && PS.riwayat.length === 1 && PS.kecil === 1 && /memang minta owner/.test(PS.menunggu[1].saran), J(PS.menunggu.map(function (m) { return m.id + ':' + m.saran; })));
ok('putus: menolak tanpa alasan DITOLAK; menolak beralasan → status ditolak + alasan; menyetujui → disetujui; yang sudah diputus ditolak lagi', !!susunPutusPersetujuan('m1', false, '', W).tolak && susunPutusPersetujuan('m1', false, 'jatah habis', W).dokumen[0].data.status === 'ditolak' && susunPutusPersetujuan('m1', false, 'jatah habis', W).dokumen[0].data.alasanTolak === 'jatah habis' && susunPutusPersetujuan('m2', true, '', W).dokumen[0].data.status === 'disetujui' && !!susunPutusPersetujuan('m0', true, '', W).tolak);
// sanggahan rules 7 Okt: permintaan NEGO (m1) tidak pernah ikut setujui sekaligus — dilihat satu per satu, angkanya dihitung ulang owner (bukan nominal kiriman)
ok('setujui semua yang kecil: hanya m2 (260.000); m1 (nego) tetap menunggu — dilihat satu per satu', susunSetujuiKecil(W).dokumen.length === 1 && susunSetujuiKecil(W).dokumen[0].data.id === 'm2' && /1 permintaan nego dilihat satu per satu/.test(susunSetujuiKecil(W).patch.kabar), J(susunSetujuiKecil(W)));
// paket C (2 Des 2026): SATU gerbang hak tablet per AKUN (ssHakTabletAkun → akses-layar hakTabletAkun, dipakai harga.js) — bentuk aturanToko/peran.hakTablet data toko 28 Nov
var HK = { karyawan: { fotoNota: true }, ben: { hargaJual: true, notaPemasok: true, belanja: true, harga: true, catatHargaBeli: true, fotoNota: true } };
var HTA = function (hak, f) { return denganCacheSementara([{ koleksi: 'aturanToko', data: { id: 'peran', hakTablet: hak } }], f); };
var BENa = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', uid: 'u-ben' }, KRYa = { jenis: 'aktif', peran: 'karyawan', nama: 'Orang B', uid: 'u-kry' };
var hk1 = HTA(HK, function () { return [ssHakTabletAkun(null, 'hargaBeli'), ssHakTabletAkun({ jenis: 'owner', nama: 'Owner' }, 'hargaBeli'), ssHakTabletAkun(BENa, 'hargaBeli'), ssHakTabletAkun(BENa, 'harga'), ssHakTabletAkun(KRYa, 'fotoNota')]; });
var hk2 = HTA({ karyawan: {}, ben: Object.assign({}, HK.ben, { hargaBeli: true }) }, function () { return ssHakTabletAkun(BENa, 'hargaBeli'); });
ok('hak tablet per akun (satu gerbang): tanpa akun / owner selalu boleh; Penjaga laci tanpa "harga beli" → TIDAK, dengan → boleh; Karyawan + foto nota (khusus Penjaga laci) → TIDAK', J(hk1) === J([true, true, false, true, false]) && hk2 === true, J([hk1, hk2]));
// ---- SS3 CADANGAN
var BK = ssBerkasCadangan(KINI);
ok('berkas cadangan: versi 5 bentuk sistem lama + koleksi baru; penjualan 10, batchMasuk 3; jejak & denyut TIDAK ikut; era null; nama berkas bertanggal', BK.isi.versi === 5 && BK.isi.penjualan.length === 10 && BK.isi.batchMasuk.length === 3 && BK.isi.logAktivitas === undefined && BK.isi.perangkatStatus === undefined && BK.isi.eraTutupBuku === null && BK.nama === 'backup-batch-miqbal-2026-09-19.json' && BK.isi.pindahStok.length === 2, J(Object.keys(BK.isi)) + ' ' + BK.dokumen);
var CC = susunCatatCadangan(BK, 2048 * 1024, W, 'HP owner');
ok('catat cadangan: dokumen cadanganCatatan 2.048 KB, jumlah catatan = berkas, ok', CC.dokumen[0].koleksi === 'cadanganCatatan' && CC.dokumen[0].data.ukuranKb === 2048 && CC.dokumen[0].data.dokumen === BK.dokumen && CC.dokumen[0].data.ok === true && CC.dokumen[0].data.perangkat === 'HP owner', J(CC));
var BKg = Object.assign({}, BK, { log: null, isi: Object.assign({}, BK.isi, { logRentang: { gagal: 'Limit value 20000 for argument "limit" exceeds the maximum value of 10000.', n: 0 } }) });
var BKp = Object.assign({}, BK, { log: 10000, isi: Object.assign({}, BK.isi, { logRentang: { n: 10000, terpotong: true } }) });
var CCg = susunCatatCadangan(BKg, 2048 * 1024, W, 'HP owner'), CCp = susunCatatCadangan(BKp, 2048 * 1024, W, 'HP owner');
ok('LL-1 catat cadangan: log 30 hari yang GAGAL terbaca / terpotong disebut di kabar (awas); cadangan tanpa log (tutup buku) tetap seperti biasa', /log 30 hari TIDAK ikut \(Limit value/.test(CCg.patch.kabar) && CCg.patch.kabarAwas === true && /log 30 hari TERPOTONG di 10\.000 tulisan/.test(CCp.patch.kabar) && CCp.patch.kabarAwas === true && CC.patch.kabarAwas === false && !/log 30 hari/.test(CC.patch.kabar), J([CCg.patch, CCp.patch]));
var CD = ssCadangan(KINI, LOKAL);
ok('cadangan: terakhir 9 Sep (10 hari, TELAT dari jadwal 7); kalender 14 hari, hari ini terakhir & aktif; kuota 4.300 dari 5.120 KB = 84% ≥ ambang 80 → AWAS; sisa ±13 hari', CD.terakhir.tanggal === '2026-09-09' && CD.umurHari === 10 && CD.telat && CD.kalender.length === 14 && CD.kalender[13].ini && CD.kalender[13].aktif && CD.kalender[3].keadaan === 'ok' && CD.kuota.pct === 84 && CD.kuota.awas && CD.kuota.sisaHari === 13, J(CD.kalender.map(function (k) { return k.tgl + k.keadaan; })) + ' ' + J(CD.kuota));
ok('cadangan: cap otomatis sistem lama hari ini ikut jadi cadangan (sumber sistem lama) → tidak telat; kuota tak terbaca → dikatakan', ssCadangan(KINI, { autoTanggal: '2026-09-19' }).umurHari === 0 && ssCadangan(KINI, { autoTanggal: '2026-09-19' }).terakhir.sumber === 'sistem lama' && !ssCadangan(KINI, { autoTanggal: '2026-09-19' }).telat && /tidak bisa dibaca/.test(ssCadangan(KINI, {}).kuota.teks));
// ---- SS4 LOKASI
var SLK = ssStokLokasi(); var stokK = hitungStokKarungPerMerk();
ok('stok per lokasi: Angsa buku = toko + gudang (200 kg pindah); semua merek menutup buku', Math.abs(SLK.Angsa.toko + SLK.Angsa.gudang - stokK.Angsa.sisaKg) < 0.01 && SLK.Angsa.gudang === 200 && Object.keys(SLK).every(function (m) { return Math.abs(Object.keys(SLK[m]).reduce(function (a, k) { return a + SLK[m][k]; }, 0) - stokK[m].sisaKg) < 0.01; }), J(SLK) + ' ' + stokK.Angsa.sisaKg);
var LP = ssLaporLokasi(KINI);
ok('laporan lokasi: nota 308 (lokasi gudang) masuk omzet gudang 1.380.000; nota tanpa lokasi di toko; perangkat HP owner di toko', LP.lapor[1].id === 'gudang' && LP.lapor[1].omzetBulan === 1380000 && LP.lapor[0].omzetBulan === 5475000 - 1380000 - 37500 - 0 && LP.lapor[0].perangkat.indexOf('HP owner') >= 0, J(LP.lapor.map(function (l) { return l.id + ':' + l.omzetBulan + ':' + l.kg; })));
ok('39b-19 omzet per lokasi = penjualan − uang retur lokasi itu: retur 50.000 di gudang (18 Sep) & 20.000 tanpa lokasi (= toko utama) mengurangi omzet bulan masing-masing',
  denganCacheSementara([{ koleksi: 'retur', data: { id: 'rtLk1', tanggal: '2026-09-18', jam: '17:00', nominalRefund: 50000, kondisi: 'utuh', lokasi: 'gudang' } }, { koleksi: 'retur', data: { id: 'rtLk2', tanggal: '2026-09-18', jam: '17:05', nominalRefund: 20000, kondisi: 'utuh' } }],
    function () { var L2 = ssLaporLokasi(KINI); return L2.lapor[1].omzetBulan === LP.lapor[1].omzetBulan - 50000 && L2.lapor[0].omzetBulan === LP.lapor[0].omzetBulan - 20000; }),
  J(denganCacheSementara([{ koleksi: 'retur', data: { id: 'rtLk1', tanggal: '2026-09-18', jam: '17:00', nominalRefund: 50000, kondisi: 'utuh', lokasi: 'gudang' } }], function () { return ssLaporLokasi(KINI).lapor.map(function (l) { return l.id + ':' + l.omzetBulan; }); })));
ok('39b-19 tinjauan v2: retur hari ini di toko senilai penjualannya → omzet hari Rp0 tapi nota hari ini tetap 1; notaBulan dihitung (dasar "belum ada" = ada-tidaknya nota, bukan nilai omzet)',
  denganCacheSementara([{ koleksi: 'retur', data: { id: 'rtLk3', tanggal: '2026-09-19', jam: '09:30', nominalRefund: LP.lapor[0].omzetHari, kondisi: 'utuh' } }], function () { var L3 = ssLaporLokasi(KINI).lapor[0]; return LP.lapor[0].omzetHari > 0 && L3.omzetHari === 0 && L3.notaHari === LP.lapor[0].notaHari && L3.notaHari > 0 && L3.notaBulan > 0; }),
  J(denganCacheSementara([{ koleksi: 'retur', data: { id: 'rtLk3', tanggal: '2026-09-19', jam: '09:30', nominalRefund: LP.lapor[0].omzetHari, kondisi: 'utuh' } }], function () { var L3 = ssLaporLokasi(KINI).lapor[0]; return [L3.omzetHari, L3.notaHari, L3.notaBulan]; })));
ok('pindah stok: tanpa merek / kg / pengantar / melebihi stok DITOLAK menyebut sebabnya; sah → DUA dokumen (keluar di asal, masuk di tujuan) satu pasangan, buku tidak disentuh', /Pilih mereknya/.test(susunPindahStok('', 'toko', 'gudang', 10, 'Ben', W).tolak) && /Ketik berapa kg/.test(susunPindahStok('Angsa', 'toko', 'gudang', '', 'Ben', W).tolak) && /Siapa yang mengantar/.test(susunPindahStok('Angsa', 'toko', 'gudang', 10, 'Udin', W).tolak) && /Cuma ada/.test(susunPindahStok('Angsa', 'toko', 'gudang', 999999, 'Ben', W).tolak)
  && (function () { var r = susunPindahStok('Angsa', 'toko', 'gudang', 50, 'Ben', W); return r.dokumen && r.dokumen.length === 2 && r.dokumen[0].data.tipe === 'keluar' && r.dokumen[0].data.lokasi === 'toko' && r.dokumen[1].data.tipe === 'masuk' && r.dokumen[1].data.lokasi === 'gudang' && r.dokumen[1].data.pasangan === r.dokumen[0].data.id && r.dokumen.every(function (d) { return d.koleksi === 'pindahStok'; }); })(), J(susunPindahStok('Angsa', 'toko', 'gudang', 50, 'Ben', W)));
// PRM-11 (sisa bug 4 Des 2026): asal & tujuan yang MENYALA sebagai bawaan di Menu › Lokasi › Pindah stok = yang DIKIRIM PINDAHKAN (dulu pilihan mentah ''
// terkirim → "Lokasi asal / tujuan tidak dikenal" walau dua tombol sudah tampak terpilih)
var PB0 = ssPindahBawaan({ merk: 'Angsa', dari: '', ke: '', kg: '10', pengantar: 'Ben' }), PB1 = ssPindahBawaan({ dari: 'gudang', ke: '' }), PB2 = ssPindahBawaan({ dari: 'gudang', ke: 'gudang' }), PB3 = ssPindahBawaan({ dari: 'entah', ke: 'hilang' });
var PB4 = denganCacheSementara([{ koleksi: 'aturanToko', data: { id: 'lokasi', daftar: [{ id: 'toko', nama: 'Toko Contoh', alamat: '', utama: true }], pengantar: ['Ben'] } }], function () { return ssPindahBawaan({ dari: '', ke: '' }); });
ok('PRM-11 pindah stok: bawaan kosong = toko → gudang dan PINDAHKAN dengan bawaan itu DITERIMA (pilihan mentah \'\' tetap ditolak); asal gudang → tujuan toko; tujuan gudang lalu asal gudang → tujuan toko; lokasi tak dikenal → bawaan; satu lokasi → tujuan kosong',
  PB0.dari === 'toko' && PB0.ke === 'gudang' && !!susunPindahStok('Angsa', PB0.dari, PB0.ke, 10, 'Ben', W).dokumen && /tidak dikenal/.test(susunPindahStok('Angsa', '', '', 10, 'Ben', W).tolak)
  && PB1.dari === 'gudang' && PB1.ke === 'toko' && PB2.dari === 'gudang' && PB2.ke === 'toko' && PB3.dari === 'toko' && PB3.ke === 'gudang' && PB4.dari === 'toko' && PB4.ke === '', J([PB0, PB1, PB2, PB3, PB4]));
ok('jadikan utama: gudang → dokumen lokasi dengan tepat satu utama; utama sekarang ditolak', susunJadikanUtama('gudang', W).dokumen[0].data.daftar.filter(function (l) { return l.utama; }).length === 1 && susunJadikanUtama('gudang', W).dokumen[0].data.daftar[1].utama && !!susunJadikanUtama('toko', W).tolak);
ok('atur lokasi: dua utama DITOLAK; tanpa utama DITOLAK; menghapus gudang yang masih berisi 200 kg DITOLAK; nama kosong DITOLAK', /tepat satu/.test(susunAturSistem('lokasi', { daftar: [{ id: 'toko', nama: 'A', utama: true }, { id: 'gudang', nama: 'B', utama: true }] }, W).tolak) && /tepat satu/.test(susunAturSistem('lokasi', { daftar: [{ id: 'toko', nama: 'A', utama: false }] }, W).tolak) && /Masih ada 200 kg/.test(susunAturSistem('lokasi', { daftar: [{ id: 'toko', nama: 'Toko', utama: true }] }, W).tolak) && /belum bernama/.test(susunAturSistem('lokasi', { daftar: [{ id: 'toko', nama: '', utama: true }] }, W).tolak));
ok('atur perangkat: Owner tidak bisa dihapus dari pencatat; batas antrean 0 ditolak; sah → dokumen aturanToko/perangkat', /Owner tidak bisa dihapus/.test(susunAturSistem('perangkat', { pemegang: ['Ben'] }, W).tolak) && /batasAntre harus/.test(susunAturSistem('perangkat', { batasAntre: 0 }, W).tolak) && susunAturSistem('perangkat', { batasAntre: 45, pemegang: ['Owner', 'Ben', 'Hana'] }, W).dokumen[0].data.pemegang.length === 3);
// ---- SS5 PENGINGAT
var PG = ssPengingat(KINI, LOKAL); var pg = function (id) { return PG.sumber.find(function (p) { return p.id === id; }); };
ok('pengingat sumber: bon 401 jatuh 10 Sep (lewat 9) & bon 402 jatuh 26 Sep (7 hari lagi, di luar 3 hari sebelum → tidak aktif); janji Pak Darto lewat 2 hari; Mas Bimo (sudah bayar sesudah ditagih) TIDAK ada; kantong 5 kg cukup 6 hari (laju 10/hari) aktif; kantong 10 kg tanpa laju TIDAK ditebak',
  pg('bon|401') && pg('bon|401').sisa === -9 && pg('bon|402') && pg('bon|402').sisa === 7 && !PG.aktif.some(function (p) { return p.id === 'bon|402'; }) && pg('janji|pak darto|2026-09-17') && pg('janji|pak darto|2026-09-17').sisa === -2 && !PG.sumber.some(function (p) { return p.kunci === 'mas bimo'; }) && PG.sumber.some(function (p) { return p.jenis === 'kantong' && p.kunci === '5kg_kembangbmw' && p.sisa === 6; }) && !PG.sumber.some(function (p) { return p.kunci === '10kg_kembangbmw'; }), J(PG.sumber.map(function (p) { return p.id + ':' + p.sisa; })));
ok('pengingat keadaan: opname PENUH terakhir 30 Agu (2 Sep hanya Angsa, IR64 Apex berisi tidak dihitung = sebagian — owner 18 Des 2026) → jatuh 13 Sep, ditunda 2 hari → sisa −4 (masih lewat), tundaKali 1; cadangan 16 Sep SELESAI → tidak aktif; ringkas menyebut bon pemasok lewat Rp26.000.000; banding pemasok minggu 14 Sep (Jumat 18 Sep, belum 3 pemasok berharga) ikut lewat (paket Banding pemasok 26 Nov 2026)', pg('opname|2026-09-13').sisa === -4 && pg('opname|2026-09-13').tundaKali === 1 && pg('cadangan|2026-09-16').selesai && !PG.aktif.some(function (p) { return p.jenis === 'cadangan'; }) && /bon pemasok lewat Rp26.000.000/.test(PG.ringkas) && pg('banding|2026-09-14') && pg('banding|2026-09-14').jatuh === '2026-09-18' && PG.lewat.length === 4, J(PG.aktif.map(function (p) { return p.id + ':' + p.sisa; })) + ' ' + PG.ringkas);
ok('pengingat kalender: 14 hari (−3 … +10), hari ini di indeks 3 & bertanda; +1 punya 1 (cek gudang 20 Sep); +6 punya 1 (kantong); hariDaftar hari ini kosong → judul "tidak ada"', PG.kalender.length === 14 && PG.kalender[3].ini && PG.kalender[4].n === 1 && pg('gudang|2026-09-20') && PG.kalender[9].n === 1 && /tidak ada/.test(PG.hariJudul), J(PG.kalender.map(function (k) { return k.h + '=' + k.n; })));
ok('selesai: yang lewat tanpa catatan DITOLAK; dengan catatan → dokumen pengingat status selesai; kabar bon menyebut pembayarannya dicatat di tempat lain', /butuh catatan/.test(susunSelesaiPengingat(pg('bon|401'), '', W).tolak) && susunSelesaiPengingat(pg('bon|401'), 'sudah dibayar 18 Sep', W).dokumen[0].data.status === 'selesai' && susunSelesaiPengingat(pg('bon|401'), 'sudah', W).dokumen[0].data.id === 'bon|401' && /bon pemasok/.test(susunSelesaiPengingat(pg('bon|401'), 'sudah', W).patch.kabar) && susunSelesaiPengingat(pg('bon|402'), '', W).dokumen !== undefined);
ok('tunda: bon 401 ditunda 2 hari (ke-1 dari 2); opname sudah ditunda 1 kali → ditunda lagi = terakhir; sesudah 2 kali DITOLAK', susunTundaPengingat(pg('bon|401'), W).dokumen[0].data.tundaHari === 2 && susunTundaPengingat(pg('bon|401'), W).dokumen[0].data.tundaKali === 1 && /tundaan terakhir/.test(susunTundaPengingat(pg('opname|2026-09-13'), W).patch.kabar) && !!susunTundaPengingat(Object.assign({}, pg('opname|2026-09-13'), { tundaKali: 2 }), W).tolak);
var WA = susunWaPengingat(KINI, pg('janji|pak darto|2026-09-17'), W, false);
ok('WA janji: url wa.me ke 62813… dengan kalimat tagihan yang sama; mencatat waTanggal; kedua kali sehari perlu YAKIN; bukan janji ditolak', /^https:\/\/wa\.me\/6281300002290\?text=/.test(WA.url) && /TOKO%20BERAS%20M\.IQBAL/.test(WA.url) && WA.dokumen[0].data.waTanggal === '2026-09-19' && susunWaPengingat(KINI, Object.assign({}, pg('janji|pak darto|2026-09-17'), { waHari: true }), W, false).perluYakin === true && !!susunWaPengingat(KINI, pg('bon|401'), W, false).tolak, J(WA));
ok('aturan pengingat: saklar bon → mati (dokumen nyala.bon=false), yang lewat tetap tercatat; penerima: melepas satu-satunya penerima DITOLAK, menambah Ben → 2', susunSaklarPengingat('bon', W).dokumen[0].data.nyala.bon === false && !!susunKePengingat('bon', 'Owner', W).tolak && J(susunKePengingat('bon', 'Ben', W).dokumen[0].data.ke.bon) === '["Owner","Ben"]' && susunKePengingat('bon', 'Ben', W).dokumen[0].data.ke.janji.length === 2);
pasok('aturanToko', KOTAK.aturanToko.concat([susunSaklarPengingat('bon', W).dokumen[0].data])); ok('pengingat jenis mati tidak lagi aktif (bon hilang dari aktif) tapi sumbernya tetap ada', !ssPengingat(KINI, LOKAL).aktif.some(function (p) { return p.jenis === 'bon'; }) && ssPengingat(KINI, LOKAL).sumber.some(function (p) { return p.jenis === 'bon'; })); pasok('aturanToko', KOTAK.aturanToko);
ok('atur pengingat: hariBon 99 ditolak; nyala tanpa penerima ditolak; sah menyimpan opnameTiap 7', /hariBon harus/.test(susunAturSistem('pengingat', { hariBon: 99 }, W).tolak) && /Minimal satu orang/.test(susunAturSistem('pengingat', { ke: { bon: [] } }, W).tolak) && susunAturSistem('pengingat', { opnameTiap: 7 }, W).dokumen[0].data.opnameTiap === 7);
// ---- putaran 24: pengingat PAJAK — sumbernya dari modul pajak (owner saja) lewat lokal.pajak; H-3 sebelum tanggal 15
var LP_PJ = Object.assign({}, LOKAL, { pajak: [{ id: 'pajak|2026-08', jenis: 'pajak', kunci: '2026-08', teks: 'Setor PPh final Agustus 2026', siapa: 'pajak', jatuh: '2026-09-21', n: 350000, ket: 'perkiraan' }] });
var PGP = ssPengingat(KINI, LP_PJ); var pp = PGP.sumber.find(function (p) { return p.id === 'pajak|2026-08'; });
ok('pengingat pajak: jenis baru "Setoran PPh final bulan lalu" (H-3, penerima Owner); jatuh 21 Sep = 2 hari lagi → aktif; tanpa lokal.pajak (bukan owner / sudah disetor) → tidak ada; jatuh 25 Sep (6 hari) → belum berbunyi',
  SS_JENIS_PENGINGAT.some(function (j) { return j.id === 'pajak' && j.kunci === 'hariPajak'; }) && ssAtur('pengingat').hariPajak === 3 && J(ssAtur('pengingat').ke.pajak) === '["Owner"]' && pp && pp.sisa === 2 && PGP.aktif.some(function (p) { return p.id === 'pajak|2026-08'; })
  && !ssPengingat(KINI, LOKAL).sumber.some(function (p) { return p.jenis === 'pajak'; }) && !ssPengingat(KINI, Object.assign({}, LOKAL, { pajak: [Object.assign({}, LP_PJ.pajak[0], { jatuh: '2026-09-25' })] })).aktif.some(function (p) { return p.jenis === 'pajak'; })
  && /hariPajak/.test(susunAturSistem('pengingat', { hariPajak: 30 }, W).tolak || ''), J(pp));
// ---- SL-5 (sisa bug 4 Des 2026): nama pelanggan bergaris miring ("Pak/Bu …") → id pengingat = nama dokumen keadaan TANPA '/' (Firestore menolak alamat bersegmen ganjil)
var SL5_JUAL = { koleksi: 'penjualan', data: { id: 9811, tanggal: '2026-09-15', jam: '09:00', namaPelanggan: 'Pak/Bu Contoh', caraBayar: 'Kredit', jenis: 'karung', merkSumber: 'Angsa', namaProduk: 'Angsa (karung utuh)', jumlahKarung: 1, beratKarungAcuan: 50, totalKg: 50, hargaTotal: 250000, hppTotalSaatJual: 200000, oleh: 'Owner' } };
var SL5_TAGIH = { koleksi: 'tagihPelanggan', data: { id: 'tg-sl5', kunci: 'pak/bu contoh', nama: 'Pak/Bu Contoh', tanggal: '2026-09-16', jam: '10:00', janji: '2026-09-18', sisa: 250000 } };
var SL5_GD = { id: 'kemasan|5kg/contoh|2026-09-19', jenis: 'kemasan', kunci: '5kg/contoh', teks: 'Kemasan contoh', siapa: 'gudang', jatuh: '2026-09-19', n: 0, ket: 'contoh' };
var SL5 = denganCacheSementara([SL5_JUAL, SL5_TAGIH], function () {
  var L5 = Object.assign({}, LOKAL, { gudang: [SL5_GD] }); var S = ssSumberPengingat(KINI, L5);
  var j = S.find(function (p) { return p.jenis === 'janji' && p.kunci === 'pak/bu contoh'; }); var g = S.find(function (p) { return p.jenis === 'kemasan'; });
  var P = ssPengingat(KINI, L5).sumber.find(function (p) { return p.jenis === 'janji' && p.kunci === 'pak/bu contoh'; });
  var R = P ? susunSelesaiPengingat(P, 'sudah bayar', W) : null; var d = R && R.dokumen ? R.dokumen[0].data : null;
  var sesudah = d ? denganCacheSementara([{ koleksi: 'pengingat', data: d }], function () { var Q = ssPengingat(KINI, L5).sumber.find(function (p) { return p.id === d.id; }); return Q ? Q.selesai : 'hilang'; }) : 'tanpa dokumen';
  return { id: j ? j.id : null, gid: g ? g.id : null, gAsli: SL5_GD.id, dokId: d ? d.id : null, kunci: d ? d.kunci : null, sesudah: sesudah, darto: S.some(function (p) { return p.id === 'janji|pak darto|2026-09-17'; }) };
});
ok('SL-5 "Pak/Bu Contoh" berjanji bayar: id pengingat & id dokumen SELESAI tanpa garis miring (janji|pak∕bu contoh|…), dokumen keadaannya terbaca lagi = selesai; kunci pelanggan di dokumen tetap asli; '
  + 'pengingat lokal.gudang bergaris miring ikut diganti TANPA mengubah objek asalnya; id tanpa garis miring (Pak Darto) tetap',
  SL5.id === 'janji|pak∕bu contoh|2026-09-18' && SL5.dokId === SL5.id && SL5.dokId.indexOf('/') < 0 && SL5.kunci === 'pak/bu contoh' && SL5.sesudah === true
  && SL5.gid === 'kemasan|5kg∕contoh|2026-09-19' && SL5.gAsli === 'kemasan|5kg/contoh|2026-09-19' && SL5.darto === true, J(SL5));
// ---- sistem-lonceng-T1 (sisa bug 4 Des 2026; owner 4 Des: "salinan kecil tanpa rules"): tablet tidak boleh membaca aturanToko/pengingat → Aturan pengingat owner
// ikut menulis SALINAN kecilnya (jenis tablet saja) ke aturanToko/peran.pengingatTablet, dokumen yang dibaca tablet. Lonceng tablet = ssPengingat + saringan
// app.js pengingatLonceng (akun 'aktif': jenis lonceng, sudah jatuh, nama depan akun ada di p.ke) — ditiru di t1Lonceng.
var T1_PATUH = { id: 'patuh|contoh|2026-09-19', jenis: 'patuh', kunci: 'contoh', teks: 'Lapor contoh', siapa: 'patuh', jatuh: '2026-09-19', n: 0, ket: 'contoh' };
var T1_KEMAS = { id: 'kemasan|contoh|2026-09-19', jenis: 'kemasan', kunci: 'contoh', teks: 'Kemasan contoh dekat baik dipakai sebelum', siapa: 'gudang', jatuh: '2026-09-19', n: 0, ket: 'contoh' };
var T1_LOKAL = Object.assign({}, LOKAL, { patuh: [T1_PATUH], gudang: [T1_KEMAS] });
var t1Lonceng = function (nama) { return ssPengingat(KINI, T1_LOKAL).aktif.filter(function (p) { return ['patuh', 'kemasan', 'minus'].indexOf(p.jenis) >= 0 && p.sisa <= 0
  && (p.ke || []).some(function (n) { return String(n || '').trim().split(/\s+/)[0].toLowerCase() === nama; }); }).map(function (p) { return p.jenis; }).sort(); };
var T1bawaan = t1Lonceng('ben');
var T1 = susunAturSistem('pengingat', { nyala: { kemasan: false }, ke: { patuh: ['Owner'] }, hariKemasan: '5' }, W); var T1D = T1.dokumen || []; var T1P = (T1D[1] || {}).data || {}; var T1S = T1P.pengingatTablet || { nyala: {}, ke: {} };
var T1tab = denganCacheSementara([{ koleksi: 'aturanToko', data: T1P }], function () { var A = ssAtur('pengingat'); return { kemasan: A.nyala.kemasan, patuh: A.ke.patuh, hari: A.hariKemasan, ben: t1Lonceng('ben'), owner: t1Lonceng('owner') }; });
ok('sistem-lonceng-T1 bug: tanpa salinan, tablet Penjaga laci memakai BAWAAN (kemasan & kalender kepatuhan berbunyi untuknya)', J(T1bawaan) === J(['kemasan', 'patuh']), J(T1bawaan));
ok('sistem-lonceng-T1 simpan: Aturan pengingat (kemasan MATI, Penjaga laci dicabut dari kalender kepatuhan) = SATU kiriman dua dokumen — aturanToko/pengingat & aturanToko/peran bersalinan',
  !T1.tolak && T1D.length === 2 && T1D[0].data.id === 'pengingat' && T1D[1].koleksi === 'aturanToko' && T1P.id === 'peran' && T1S.nyala && T1S.nyala.kemasan === false && J(T1S.ke.patuh) === J(['Owner']) && T1S.hariKemasan === 5,
  J([T1.tolak, T1D.map(function (d) { return d.koleksi + ':' + d.data.id; }), T1S]));
ok('sistem-lonceng-T1 salinan KECIL: hanya jenis tablet (nyala & siapa ' + SS_PENGINGAT_TABLET.length + ' jenis, hari sebelum, selang opname & cek gudang); jenis khusus owner (pajak, setor, kas, laci, kejutan…) & tunda tidak ikut',
  Object.keys(T1S.nyala).length === SS_PENGINGAT_TABLET.length && Object.keys(T1S.nyala).concat(Object.keys(T1S.ke)).every(ssPengingatTablet) && T1S.opnameTiap === 14 && T1S.gudangTiap === 7
  && ['hariPajak', 'hariSetor', 'hariKas', 'hariLaci', 'hariKejutan', 'tundaHari', 'maksTunda'].every(function (k) { return !(k in T1S); })
  && Object.keys(T1S).every(function (k) { return k === 'nyala' || k === 'ke' || SS_PENGINGAT_SALINAN_SELANG.indexOf(k) >= 0 || SS_JENIS_PENGINGAT.some(function (j) { return j.kunci === k && ssPengingatTablet(j.id); }); }), J(Object.keys(T1S)));
ok('sistem-lonceng-T1 tablet: cache TANPA dokumen pengingat + dokumen Peran bersalinan → setelan owner berlaku (kemasan mati, kalender kepatuhan ke Owner saja, hari 5); lonceng Penjaga laci DIAM, Owner tetap menerima kalender kepatuhan',
  T1tab.kemasan === false && J(T1tab.patuh) === J(['Owner']) && T1tab.hari === 5 && J(T1tab.ben) === '[]' && J(T1tab.owner) === J(['patuh']), J(T1tab));
// simpan Peran (dokumen DITIMPA utuh) di perangkat owner: salinan ikut — dari aturan pengingat yang terbaca, juga kalau dokumen Peran lama belum bersalinan
var T1peran = denganCacheSementara([T1D[0], { koleksi: 'aturanToko', data: { id: 'peran', jatahBen: 10 } }], function () { var r = susunAturSistem('peran', { jatahPenjagaLaci: 12 }, W); return r.dokumen ? r.dokumen[0].data : r; });
ok('sistem-lonceng-T1 simpan Peran (mis. jatah nego) di perangkat owner: salinan pengingat untuk tablet tetap ikut, disusun dari aturan pengingat yang tersimpan (dokumen Peran lama tanpa salinan ikut terisi)',
  T1peran.jatahPenjagaLaci === 12 && J(T1peran.pengingatTablet) === J(T1S), J(T1peran.pengingatTablet));
var T1tolak = denganCacheSementara([{ koleksi: 'aturanToko', data: { id: 'peran', ringkasOrang: 'oxxx9' } }], function () { return susunAturSistem('pengingat', { nyala: { kemasan: false } }, W); });
ok('sistem-lonceng-T1: setelan Peran yang ditolak = Aturan pengingat TIDAK disimpan setengah (tanpa salinan tablet) dan sebabnya disebut',
  !T1tolak.dokumen && /^Aturan pengingat belum tersimpan: salinannya untuk tablet ikut setelan Peran/.test(T1tolak.tolak || '') && /Ringkas hari ini/.test(T1tolak.tolak || ''), J(T1tolak));
var T1kotor = denganCacheSementara([{ koleksi: 'aturanToko', data: { id: 'peran', pengingatTablet: { nyala: { kemasan: false, pajak: false, kas: false }, ke: { patuh: ['Owner'], laci: ['Ben'] }, hariKemasan: 'x', hariPajak: 9, opnameTiap: 0 } } }],
  function () { var A = ssAtur('pengingat'); return { kemasan: A.nyala.kemasan, pajak: A.nyala.pajak, kas: A.nyala.kas, patuh: A.ke.patuh, laci: A.ke.laci, hariKemasan: A.hariKemasan, hariPajak: A.hariPajak, opnameTiap: A.opnameTiap }; });
ok('sistem-lonceng-T1 baca salinan: disaring lagi di tablet — jenis khusus owner & angka tidak sah dibuang, bawaannya tetap',
  T1kotor.kemasan === false && J(T1kotor.patuh) === J(['Owner']) && T1kotor.pajak === true && T1kotor.kas === true && J(T1kotor.laci) === J(['Owner']) && T1kotor.hariKemasan === 0 && T1kotor.hariPajak === 3 && T1kotor.opnameTiap === 14, J(T1kotor));
// ---- sistem-lonceng-T1 · betulkan (tinjauan 9 Des 2026): tiap simpan Aturan pengingat dulu menimpa aturanToko/peran utuh, lalu pencatat riwayat (firebase.js →
// rsdSertakan) membandingkan Peran dari cache (urutan kunci peta milik Firestore) dengan Peran yang disusun ulang (urutan bawaan) → hak.*, hakTablet.*, operator.*
// selalu "berubah" walau isinya sama; ±11 simpan pengingat menggeser riwayat Peran yang asli keluar dari 30 entri. Sekarang: Peran ditulis HANYA bila salinannya
// berubah, dan pencatat membandingkan peta dengan kunci diurutkan. Dokumen "dari server" ditiru dengan membalik urutan kunci tiap peta (isi sama).
var T1B_balik = function (x) { return Array.isArray(x) ? x.map(T1B_balik) : x && typeof x === 'object' ? Object.keys(x).reverse().reduce(function (o, k) { o[k] = T1B_balik(x[k]); return o; }, {}) : x; };
var T1B_OP = { ocontoh1: { nama: 'Contoh Satu', peran: 'ben', aktif: true, garam: 'g0123456789abcdef0123456789abcdef', acak: '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef', iterasi: 100000, dibuat: '2026-11-01', diubah: '2026-11-02' } };
var T1B_AKUN = { jenis: 'owner', nama: 'Owner', uid: 'u-owner' };
var T1B_tulis = function (d, lama) { return rsdSertakan('aturanToko', beriAtribusiAkun(d, T1B_AKUN, { perangkat: 'HP owner', lokasi: 'toko', kini: W.kini }, !!lama), lama, true, W.kini); };
var T1B_P0 = susunAturSistem('peran', { operator: T1B_OP, hakTablet: { ben: { harga: true, notaPemasok: true, fotoNota: true } } }, W).dokumen[0].data;
var T1B_SRV = T1B_balik(Object.assign(beriAtribusiAkun(T1B_P0, T1B_AKUN, { perangkat: 'HP owner', lokasi: 'toko', kini: W.kini }, false),
  { riwayatUbah: [{ pada: '2026-11-26T02:00:00.000Z', tanggal: '2026-11-26', jam: '09:00', oleh: 'Owner', perangkat: 'HP owner', ubah: [{ k: 'hakTablet.ben', dari: '{}', ke: '{"fotoNota":true}' }] }] }));
var T1B = denganCacheSementara([{ koleksi: 'aturanToko', data: T1B_SRV }], function () {
  var ids = function (r) { return r.tolak ? 'DITOLAK: ' + r.tolak : r.dokumen.map(function (d) { return d.data.id; }).join('+'); };
  var kemas = susunSaklarPengingat('kemasan', W); var pk = (kemas.dokumen || []).filter(function (d) { return d.data.id === 'peran'; })[0];
  var rw = pk ? T1B_tulis(pk.data, T1B_SRV) : null;
  return { pajak: ids(susunSaklarPengingat('pajak', W)), hariPajak: ids(susunAturSistem('pengingat', { hariPajak: '5' }, W)), ulang: ids(susunAturSistem('pengingat', {}, W)), kemasan: ids(kemas),
    salinanKemasan: pk ? pk.data.pengingatTablet.nyala.kemasan : null, riwayat: rw ? rw.riwayatUbah.length : -1, ubahBaru: rw && rw.riwayatUbah.length > 1 ? rw.riwayatUbah[rw.riwayatUbah.length - 1].ubah.map(function (u) { return u.k; }) : [] };
});
ok('sistem-lonceng-T1 betulkan: salinan tablet yang TERSIMPAN sama (urutan kunci server beda) → saklar pajak (jenis khusus owner), ganti hari pajak & simpan ulang tanpa perubahan menulis aturanToko/pengingat SAJA — dokumen Peran tidak ditimpa',
  T1B.pajak === 'pengingat' && T1B.hariPajak === 'pengingat' && T1B.ulang === 'pengingat', J(T1B));
ok('sistem-lonceng-T1 betulkan: jenis tablet berubah (kemasan dimatikan) → Peran tetap ikut dengan salinan baru, dan riwayat Peran TIDAK bertambah (hak, hak tablet & orang di tablet isinya sama; salinan tercatat di Pengingat)',
  T1B.kemasan === 'pengingat+peran' && T1B.salinanKemasan === false && T1B.riwayat === 1 && !T1B.ubahBaru.length, J(T1B));
var T1B_rp = T1B_tulis(Object.assign({}, T1B_P0, { hak: Object.assign({}, T1B_P0.hak, { penjagaLaci: Object.assign({}, T1B_P0.hak.penjagaLaci, { nego: T1B_P0.hak.penjagaLaci.nego === 'tidak' ? 'owner' : 'tidak' }) }) }), T1B_SRV);
ok('sistem-lonceng-T1 betulkan: perubahan Peran yang SUNGGUH dibuat owner (satu hak Penjaga laci) tetap tercatat — hanya kolom itu', (T1B_rp.riwayatUbah || []).length === 2 && J(T1B_rp.riwayatUbah[1].ubah.map(function (u) { return u.k; })) === J(['hak.penjagaLaci']), J(T1B_rp.riwayatUbah));
var T1B_tolak = denganCacheSementara([{ koleksi: 'aturanToko', data: Object.assign({}, T1B_SRV, { ringkasOrang: 'oxxx9' }) }], function () { var r = susunSaklarPengingat('pajak', W); return r.tolak ? 'DITOLAK' : r.dokumen.map(function (d) { return d.data.id; }).join('+'); });
ok('sistem-lonceng-T1 betulkan: salinan sama → saklar jenis khusus owner tersimpan walau setelan Peran sekarang ditolak (Peran tidak disentuh)', T1B_tolak === 'pengingat', T1B_tolak);
// ---- bentuk dokumen: semua yang ditulis punya id & koleksi yang dikenal koleksi.js
var semuaDok = [].concat(PH.dokumen, CC.dokumen, susunPindahStok('Angsa', 'toko', 'gudang', 50, 'Ben', W).dokumen, susunSelesaiPengingat(pg('bon|402'), '', W).dokumen, susunPutusPersetujuan('m2', true, '', W).dokumen, susunAturSistem('cadangan', { simpanHari: 60 }, W).dokumen);
ok('dokumen: semua punya id & koleksi yang ada di koleksi.js', semuaDok.every(function (d) { return d.data && d.data.id !== undefined && KOLEKSI.some(function (k) { return k.nama === d.koleksi; }); }), J(semuaDok.map(function (d) { return d.koleksi + ':' + d.data.id; })));
// ---- K34 (owner 2 Des 2026, sistem-lonceng · SL-4): pengingat diselesaikan / ditunda OWNER saja; tablet Penjaga laci MEMBACA keadaannya (rules v28)
var BEN34 = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', uid: 'u-b' }, KRY34 = { jenis: 'aktif', peran: 'karyawan', nama: 'Karyawan A', uid: 'u-k' }, OWN34 = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'u-o' };
ok('K34: yang menyelesaikan / menunda / mengatur pengingat = owner (tanpa akun = owner, membaca cadangan); Penjaga laci & karyawan tidak; kalimatnya menyuruh mengabari owner',
  ssPengingatOwner(OWN34) && ssPengingatOwner(null) && !ssPengingatOwner(BEN34) && !ssPengingatOwner(KRY34)
  && /diselesaikan atau ditunda owner/.test(SS_PENGINGAT_OWNER) && /kabari owner lewat Obrolan di lonceng/.test(SS_PENGINGAT_OWNER) && /diatur owner/.test(SS_PENGINGAT_ATUR_OWNER));
var nmP34 = function (a) { return pendengarPeran(a).map(function (p) { return p.nama; }); };
ok('K34 (rules v28): tablet Penjaga laci mendengar koleksi pengingat (sekali); karyawan TIDAK; owner tetap',
  nmP34(BEN34).filter(function (n) { return n === 'pengingat'; }).length === 1 && nmP34(KRY34).indexOf('pengingat') < 0 && nmP34(OWN34).indexOf('pengingat') >= 0, J([nmP34(BEN34).length, nmP34(KRY34).length]));
// K34-T (owner 3 Des 2026, "tutup lebih rapat"): server hanya memberi tablet keadaan pengingat bertanda tablet == true → pendengar tablet WAJIB menyaring
var sr34 = function (a) { var p = pendengarPeran(a).filter(function (x) { return x.nama === 'pengingat'; })[0]; return p ? p.saring || null : 'tidak ada'; };
ok('K34-T pendengar: pengingat di tablet Penjaga laci disaring tablet == true (tanpa saringan server menolak seluruh pendengar); pendengar owner tanpa saringan',
  J(sr34(BEN34)) === J({ kolom: 'tablet', nilai: true }) && sr34(OWN34) === null, J([sr34(BEN34), sr34(OWN34)]));
var dobel34 = SS_JENIS_PENGINGAT.filter(function (j) { return (SS_PENGINGAT_TABLET.indexOf(j.id) >= 0) === (SS_PENGINGAT_KHUSUS_OWNER.indexOf(j.id) >= 0); }).map(function (j) { return j.id; });
ok('K34-T daftar: tiap jenis pengingat ada di TEPAT SATU daftar (tablet / owner saja) — jenis baru tanpa tempat = gagal; uang & laci & pajak & kejutan owner saja',
  dobel34.length === 0 && SS_PENGINGAT_TABLET.concat(SS_PENGINGAT_KHUSUS_OWNER).every(function (id) { return SS_JENIS_PENGINGAT.some(function (j) { return j.id === id; }); })
  && ['pajak', 'setor', 'rekening', 'kejutan', 'anggaran', 'susut', 'hpp', 'harga', 'untungKg', 'kas', 'laci', 'jelaskan'].every(function (id) { return SS_PENGINGAT_KHUSUS_OWNER.indexOf(id) >= 0 && !ssPengingatTablet(id); }), J(dobel34));
var pgT34 = function (id, jenis) { return { id: id, jenis: jenis, kunci: id, jatuh: '2026-09-21', teks: 'Uji ' + jenis, sisa: 0, tunda: 0, tundaKali: 0, selesai: false }; };
var tb34 = function (r) { return r && r.dokumen ? r.dokumen[0].data.tablet : 'tolak'; };
ok('K34-T dokumen: selesai / tunda / WA menulis tablet true untuk jenis tablet (bon, kemasan, cadangan, janji) dan false untuk jenis owner (pajak, kas, laci)',
  tb34(susunSelesaiPengingat(pgT34('kemasan|x', 'kemasan'), '', W)) === true && tb34(susunTundaPengingat(pgT34('cadangan|x', 'cadangan'), W)) === true && tb34(susunTundaPengingat(pg('bon|401'), W)) === true
  && tb34(susunWaPengingat(KINI, pg('janji|pak darto|2026-09-17'), W, false)) === true
  && tb34(susunSelesaiPengingat(pgT34('pajak|x', 'pajak'), '', W)) === false && tb34(susunTundaPengingat(pgT34('kas|x', 'kas'), W)) === false && tb34(susunSelesaiPengingat(pgT34('laci|x', 'laci'), '', W)) === false,
  J([tb34(susunSelesaiPengingat(pgT34('kemasan|x', 'kemasan'), '', W)), tb34(susunSelesaiPengingat(pgT34('pajak|x', 'pajak'), '', W))]));
// keadaan yang terbaca = pengingat yang dibereskan owner hilang dari daftar aktif (tablet sebelum v28 tidak punya keadaan: tetap tampil)
var PG34 = cacheMentah('pengingat').slice(); var adaCad34 = function () { return ssPengingat(KINI, LOKAL).aktif.some(function (p) { return p.id === 'cadangan|2026-09-16'; }); };
var sudah34 = adaCad34(); pasok('pengingat', []); var tanpa34 = adaCad34(); pasok('pengingat', PG34);
ok('K34: pengingat cadangan 16 Sep yang diselesaikan owner hilang dari daftar aktif bila keadaannya terbaca; tanpa keadaan (tablet sebelum v28) tetap tampil', !sudah34 && tanpa34 && !adaCad34(), J([sudah34, tanpa34]));
// sanggahan K34 (3 Des 2026): kalimat tablet tetap menunjuk tempat mencatat UANG (bayaran pelanggan → Pelanggan → Bon, hak tablet BUAT_STAF.piutangMutasi) dan yang
// Penjaga laci ISI sendiri di lembar Pengingat (cek gudang & kalender kepatuhan, BUAT_STAF.cekGudang / kepatuhanCek) — dulu "tablet hanya melihat" menghapus keduanya
var kal34 = function (jenis, a) { return ssPengingatKalimatLihat({ jenis: jenis }, a); };
ok('sanggahan K34: panel tablet untuk uang PELANGGAN (janji bayar, faktur, hari tagih) = catat dulu bayarannya di Pelanggan → Bon, lalu kabari owner; jenis lain (bon pemasok, cadangan, gudang…) = kalimat owner biasa',
  ['janji', 'faktur', 'tagih'].every(function (j) { return kal34(j, BEN34) === SS_PENGINGAT_BAYAR_PELANGGAN && kal34(j, KRY34) === SS_PENGINGAT_BAYAR_PELANGGAN; })
  && ['bon', 'cadangan', 'opname', 'kantong', 'pajak'].every(function (j) { return kal34(j, BEN34) === SS_PENGINGAT_OWNER; })
  && /catat dulu bayarannya di Pelanggan → Bon/.test(SS_PENGINGAT_BAYAR_PELANGGAN) && /diselesaikan atau ditunda owner/.test(SS_PENGINGAT_BAYAR_PELANGGAN) && /kabari owner lewat Obrolan di lonceng/.test(SS_PENGINGAT_BAYAR_PELANGGAN)
  && BUAT_STAF.piutangMutasi.indexOf('penjagaLaci') >= 0 && BUAT_STAF.piutangMutasi.indexOf('karyawan') >= 0, J([kal34('janji', BEN34), kal34('bon', BEN34)]));
var kk34B = ssPengingatKakiLihat(BEN34), kk34K = ssPengingatKakiLihat(KRY34);
ok('sanggahan K34: kaki tab Kalender — Penjaga laci: cek timbangan & gudang DAN kalender kepatuhan diisi di sini; karyawan: tidak (hak ben, rules v19 / v22); keduanya: bayaran pelanggan di Pelanggan → Bon; tidak ada "hanya melihat"',
  /^Cek timbangan & gudang dan kalender kepatuhan diisi di sini — pilih barisnya\. Pengingat lain diselesaikan atau ditunda owner\./.test(kk34B) && !/gudang|kepatuhan/.test(kk34K) && /^Pengingat diselesaikan atau ditunda owner\./.test(kk34K)
  && [kk34B, kk34K].every(function (k) { return /Bayaran pelanggan tetap dicatat di Pelanggan → Bon\.$/.test(k) && !/hanya melihat/.test(k); })
  && BUAT_STAF.cekGudang.join() === 'penjagaLaci' && BUAT_STAF.kepatuhanCek.join() === 'penjagaLaci', J([kk34B, kk34K]));
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""

ASAP = r"""
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
var KINI = new Date(Date.now()); var LC = susunLaci(KINI, {}); var br = function (id) { var r = null; LC.forEach(function (g) { g.isi.forEach(function (b) { if (b.id === id) r = b; }); }); return r; };
var up = hitungUtangPemasok().reduce(function (a, x) { return a + x.totalUtang; }, 0); var pi = hitungPiutang().filter(function (x) { return x.sisa > 0; }).reduce(function (a, x) { return a + x.sisa; }, 0);
var PT = susunPita(KINI); var SL = mnSilangJam(); var jumlahPita = PT.isi.reduce(function (a, b) { return a + b.n; }, 0); var jumlahSilang = SL.reduce(function (a, k) { return a + k.sel[PT.terbuka]; }, 0);
// sistem-lonceng-T1: Aturan pengingat disimpan ulang apa adanya di atas dokumen Peran toko yang asli → tidak ditolak, salinan tablet = setelan owner sesudah simpan
// betulkan (tinjauan 9 Des 2026): Peran ikut ditulis HANYA bila salinannya berubah (di cadangan sebelum salinan pertama tertulis: ikut). Pencatat riwayat
// (firebase.js → rsdSertakan) di atas Peran asli: yang boleh tercatat cuma kolom yang BELUM ADA di dokumen asli (bawaan dimunculkan sekali, mis. naik cepat) —
// kolom yang sudah ada (hak, hak tablet, orang di tablet) isinya sama, jadi tidak tercatat. Lalu dokumen itu kembali dari server (urutan kunci lain): saklar pajak
// (jenis khusus owner) = pengingat saja, dan simpan ulang Peran tanpa perubahan = riwayat tidak bertambah.
var WT1 = { tanggal: hariIniIso(KINI), jam: '20:00', kini: KINI.toISOString(), idUnik: function () { return 1; } }; var ST1 = susunAturSistem('pengingat', {}, WT1);
var urutT1 = function (x) { return Array.isArray(x) ? x.map(urutT1) : x && typeof x === 'object' ? Object.keys(x).sort().reduce(function (o, k) { o[k] = urutT1(x[k]); return o; }, {}) : x; };
var balikT1 = function (x) { return Array.isArray(x) ? x.map(balikT1) : x && typeof x === 'object' ? Object.keys(x).reverse().reduce(function (o, k) { o[k] = balikT1(x[k]); return o; }, {}) : x; };
var PRT1 = cacheMentah('aturan').find(function (x) { return String(x.id) === 'peran'; }) || null; var dPT1 = (ST1.dokumen || []).filter(function (d) { return d.data.id === 'peran'; })[0] || null;
var salinanT1 = ST1.tolak ? 'DITOLAK: ' + ST1.tolak : (ST1.dokumen[0].data.id === 'pengingat' && (dPT1 || (PRT1 && PRT1.pengingatTablet)) && JSON.stringify(urutT1((dPT1 ? dPT1.data : PRT1).pengingatTablet)) === JSON.stringify(urutT1(denganCacheSementara(ST1.dokumen, function () { return ssSalinanPengingatTablet(ssAtur('pengingat')); }))) ? 'sama' : 'BEDA');
var AKUN_T1 = { jenis: 'owner', nama: 'Owner', uid: 'u-uji' };
var tulisT1 = function (d, lama) { return rsdSertakan('aturanToko', beriAtribusiAkun(d, AKUN_T1, { perangkat: 'HP uji', lokasi: lama && lama.lokasi, kini: WT1.kini }, !!lama), lama, true, WT1.kini); };
var nR = function (d) { return ((d && d.riwayatUbah) || []).length; };
// rules v33 (19 Des 2026): pencatat membandingkan per peta (hak.penjagaLaci, hak.karyawan) — baris kisi baru (retur) yang belum ada di Peran asli muncul sebagai
// peta lama + KUNCI BARU. Itu kemunculan bawaan sekali (boleh tercatat, sama dengan kolom yang belum ada); peta yang isinya sama persis tetap = riwayat palsu.
// (nilai di riwayat dipotong 300 huruf — dibandingkan dengan dokumen lama A & baru B lewat jalur kolomnya)
var jalurT1 = function (o, k) { return String(k).split('.').reduce(function (x, n) { return x && typeof x === 'object' ? x[n] : undefined; }, o); };
var tambahT1 = function (u, A, B) { if (u.dari === null) return [u.k]; try { var a = jalurT1(A, u.k), b = jalurT1(B, u.k);
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) || Array.isArray(b)) return null; var ka = Object.keys(a);
  if (ka.some(function (k) { return JSON.stringify(urutT1(a[k])) !== JSON.stringify(urutT1(b[k])); })) return null;
  var kb = Object.keys(b).filter(function (k) { return ka.indexOf(k) < 0; }); return kb.length ? kb.map(function (k) { return u.k + '.' + k; }) : null; } catch (e) { return null; } };
var R1T1 = dPT1 ? tulisT1(dPT1.data, PRT1) : PRT1; var e1T1 = dPT1 && PRT1 && nR(R1T1) > nR(PRT1) ? R1T1.riwayatUbah[nR(R1T1) - 1].ubah : [];
var SRVT1 = R1T1 ? balikT1(R1T1) : null;
var L2T1 = SRVT1 ? denganCacheSementara([ST1.dokumen[0], { koleksi: 'aturanToko', data: SRVT1 }], function () { var s = susunSaklarPengingat('pajak', WT1); var p = susunAturSistem('peran', {}, WT1);
  // rules v33 (19 Des 2026): baris kisi baru (retur) belum ada di Peran asli → simpanan pertama sesudahnya MEMUNCULKAN bawaannya sekali (dari: null) — itu boleh
  // tercatat (aturan yang sama dengan langkah pertama). Yang dihitung "ulang" = entri yang mencatat kolom LAMA berisi sama (dari ≠ null).
  var bR = p.tolak ? null : tulisT1(p.dokumen[0].data, SRVT1), eR = bR ? ((bR.riwayatUbah || []).slice(nR(SRVT1))) : [];
  return { pajak: s.tolak ? 'DITOLAK: ' + s.tolak : s.dokumen.map(function (d) { return d.data.id; }).join('+'), ulang: p.tolak ? -1 : eR.filter(function (e) { return (e.ubah || []).some(function (u) { return !tambahT1(u, SRVT1, bR); }); }).length,
    ulangMuncul: [].concat.apply([], eR.map(function (e) { return [].concat.apply([], (e.ubah || []).map(function (u) { return tambahT1(u, SRVT1, bR) || []; })); })),
    ulangKolom: [].concat.apply([], eR.map(function (e) { return (e.ubah || []).filter(function (u) { return !tambahT1(u, SRVT1, bR); }).map(function (u) { return u.k + ': ' + JSON.stringify(u.dari).slice(0, 160) + ' → ' + JSON.stringify(u.ke).slice(0, 160); }); })) }; }) : { pajak: 'tanpa Peran', ulang: 0, ulangMuncul: [], ulangKolom: [] };
var peranT1 = { palsu: e1T1.filter(function (u) { return !tambahT1(u, PRT1, R1T1); }).map(function (u) { return u.k; }), muncul: [].concat.apply([], e1T1.map(function (u) { return tambahT1(u, PRT1, R1T1) || []; })), pajak: L2T1.pajak, ulang: L2T1.ulang, ulangMuncul: L2T1.ulangMuncul, ulangKolom: L2T1.ulangKolom };
// jejak pencatat & denyut SENGAJA tidak dicadangkan (SS_TAK_DICADANGKAN sejak putaran 14; kontrol kotak pasir "jejak & denyut ikut ke berkas cadangan") — bukan hilang
var BK = ssBerkasCadangan(KINI); var TAK_CAD = { logAktivitas: 1, perangkatStatus: 1 }; var hilang = Object.keys(CAD).filter(function (k) { return Array.isArray(CAD[k]) && !Array.isArray(BK.isi[k]) && !TAK_CAD[k]; }); var beda = Object.keys(CAD).filter(function (k) { return Array.isArray(CAD[k]) && Array.isArray(BK.isi[k]) && BK.isi[k].length !== CAD[k].length; });
print(JSON.stringify({ laci: LC.map(function (g) { return g.isi.length; }), pemasokCocok: br('pemasok').angka === (up ? RP(up) : 'nihil'), pelangganCocok: br('pelanggan').angka === (pi ? RP(pi) : 'nihil'), tanya: susunTanya(KINI).length, tertutup: susunTertutup(KINI)[0].ket, pitaCocok: jumlahPita === jumlahSilang, pitaBagian: PT.bagian.nama,
  cariAngsa: susunCari(KINI, 'angsa').hasil.length, orang: susunMenurutOrang(KINI).length, hilang: hilang, beda: beda, koleksiBerkas: BK.koleksi, dokumenBerkas: BK.dokumen, pengingat: ssPengingat(KINI, {}).ringkas.replace(/Rp[\d.]+/g, 'Rp…'), salinanTablet: salinanT1, peranT1: peranT1 }));
"""


def jalan(js):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    if r.returncode != 0 or not r.stdout.strip().startswith('{'): return None, (r.stderr or r.stdout)[:700]
    return json.loads(r.stdout.strip().split('\n')[-1]), ''


def utama(js):
    h, e = jalan(JAM_TETAP + js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + e]
    return h['lulus'], h['gagal']


def jalur_menu(ganti=None):
    """Audit P2 (K5): tiap jalur "Menu › …" di kode /baru/ (bukan komentar) menunjuk laci, baris & tab yang SUNGGUH ada — laci dari menu-logika.js, baris dari
    menu.js JUDUL_SISTEM, tab dari menu.js TAB_SISTEM (+ tombol "Atur"); "Sistem ›" (jalur lama yang tidak ada di layar) tidak boleh ada di kalimat layar.
    ganti = {berkas: teks} untuk kontrol. → daftar temuan."""
    import re
    baca = lambda f: (ganti or {}).get(f) if (ganti or {}).get(f) is not None else open(os.path.join(AKAR, f), encoding='utf-8').read()
    menu = baca('baru/js/layar/menu.js'); logika = baca('baru/js/layar/menu-logika.js'); out = []
    mj = re.search(r'const JUDUL_SISTEM = \{([^}]*)\}', menu); mt = re.search(r'const TAB_SISTEM = \{(.*?)\};', menu)
    if not mj or not mt: return ['menu.js: JUDUL_SISTEM / TAB_SISTEM tidak terbaca']
    judul = dict(re.findall(r"(\w+): '([^']+)'", mj.group(1)))
    tab = {k: [l for _, l in re.findall(r"\['(\w+)', '([^']+)'\]", v)] for k, v in re.findall(r"(\w+): \[((?:\['\w+', '[^']+'\](?:, )?)*)\]", mt.group(1))}
    laci = re.findall(r"\{ id: '\w+', nama: '([^']+)', ket:", logika)
    if 'Toko ini' not in laci or len(judul) < 5: return ['menu-logika.js / menu.js: laci "Toko ini" atau JUDUL_SISTEM tidak terbaca']
    n = 0
    for f in sorted(glob.glob(os.path.join(AKAR, 'baru', 'js', '**', '*.js'), recursive=True)):
        rel = os.path.relpath(f, AKAR); teks = baca(rel)
        for i, baris in enumerate(teks.split('\n'), 1):
            s = baris.strip()
            if s.startswith('//') or s.startswith('*') or s.startswith('/*'): continue
            kode = re.sub(r'\s//\s.*$', '', baris)
            if re.search(r'(^|[^›] )Sistem ›|Menu › Sistem', kode): out.append(rel + ':' + str(i) + ': jalur lama "Sistem ›" (laci itu bernama Toko ini)')
            for m in re.finditer(r'Menu › ([^\'"`()<.,;:\\]+)', kode):
                # nama laci / baris / tab harus PERSIS (satu-satunya kata sambung yang boleh menempel di ujung kalimat: "dulu")
                seg = [x.strip() for x in m.group(1).split(' › ')]; seg[-1] = re.sub(r' dulu$', '', seg[-1].split(' — ')[0].strip()); n += 1
                if seg[0] not in laci: out.append(rel + ':' + str(i) + ': laci "' + seg[0] + '" tidak ada di Menu'); continue
                if seg[0] != 'Toko ini' or len(seg) < 2: continue
                k = next((k for k, v in judul.items() if seg[1] == v), None)
                if k is None: out.append(rel + ':' + str(i) + ': baris "' + seg[1] + '" tidak ada di laci Toko ini'); continue
                if len(seg) > 2 and seg[2] not in tab.get(k, []) + ['Atur']: out.append(rel + ':' + str(i) + ': tab "' + seg[2] + '" tidak ada di ' + judul[k])
    if n < 10: out.append('jalur "Menu › …" yang terbaca cuma ' + str(n) + ' — pemeriksa tidak melihat kalimat layar (lulus kosong)')
    return out



# ---------- K34 · LAYAR ASLI Menu › Toko ini › Pengingat (pemuat modul ES uji_layar_mulus, DOM longgar — tanpa peramban), kotak pasir di atas ----------
MN = 'baru/js/layar/menu.js'; SSL = 'baru/js/layar/sistem-logika.js'
TAMPIL_K34 = r"""
__KINI = new __DateAsli('2026-09-19T03:00:00.000Z').getTime();   // 19 Sep 2026 10:00 WIB = jam kotak pasir
var sessionStorage = localStorage;
var DOMM = __E['baru/js/inti/dom.js'], GR = __E['baru/js/inti/gerak.js'], D = __E['baru/js/data/toko.js'], SL = __E['baru/js/layar/sistem-logika.js'];
DOMM.pasang = function (akar, isi) { var s = isi && isi.__mentah ? isi.html : String(isi || ''); akar.__html = s; akar.__ids = {}; akar.firstElementChild = s ? {} : null; };
var DELEGASI_ASLI = DOMM.delegasi; DOMM.delegasi = function (akar, p) { akar.__aksi = p; DELEGASI_ASLI(akar, p); };
GR.gulirkan = function () {}; GR.sekali = function () {}; GR.terbangkan = function () {};
// penghitung penyusun dokumen pengingat yang dipanggil layar (S.susun…): menolak SEBELUM menyusun = 0 panggilan
var SUSUN = {}; ['susunSelesaiPengingat', 'susunTundaPengingat', 'susunWaPengingat', 'susunSaklarPengingat', 'susunKePengingat'].forEach(function (f) { var asli = SL[f]; SL[f] = function () { SUSUN[f] = (SUSUN[f] || 0) + 1; return asli.apply(this, arguments); }; });
__sambungSemua();
__E['baru/js/inti/kunci.js'].setelKunci(false);
Object.keys(KOTAK).forEach(function (n) { D.pasok(n, KOTAK[n]); });
D.setelSumber('firestore', '');
var TULIS = []; D.setelPenulis({ tulis: function (daftar, hapus) { TULIS.push((daftar || []).map(function (x) { return x.koleksi + ':' + (x.data && x.data.id); })); D.terapkanKeCache((daftar || []).concat((hapus || []).map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }))); return Promise.resolve({ ok: true }); },
  hapus: function () { return Promise.resolve({ ok: true }); } });
var J = JSON.stringify, H = { cek: [] };
function ok(nama, syarat, ket) { H.cek.push({ nama: nama, ok: !!syarat, ket: syarat ? '' : String(ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket))).slice(0, 900) }); }
function blok(nama, f) { try { f(); } catch (e) { ok(nama + ': GALAT ' + String((e && e.message) || e), false, String((e && e.stack) || e)); } }
var OWNER = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'u-owner', email: 'owner@contoh.invalid' };
var BEN = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', uid: 'u-tab', operatorId: 'o1', email: 'tablet@contoh.invalid' };
var KRY = { jenis: 'aktif', peran: 'karyawan', nama: 'Karyawan A', uid: 'u-kry', operatorId: 'o2', email: 'karyawan@contoh.invalid' };
var AKUN = BEN;
var LOK = function () { return { antre: [], idPerangkat: 'p-tab', namaPerangkat: 'Tablet', pemegang: null, lokasi: null, koleksiSiap: 56, koleksiTotal: 56, offline: false, pajak: [], uang: [], peringatan: [], patuh: [], gudang: [] }; };
var opsi = { akun: function () { return AKUN; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, sekarang: function () { return null; }, statusRingkas: function () { return 'UJI'; },
  pindah: function () {}, lokal: LOK, antreLokal: function () { return { belum: [], ditolak: [] }; }, statusUang: function () { return null; } };
function __tuntas() { __kurasMikro(); __bingkai(); __kurasMikro(); }
function __sisa() { for (var i = 0; i < 200 && (__raf.length || __timer.length); i++) { if (__raf.length) __bingkai(); else { __jam += 100; __jalanTimer(__jam); } } }
var PG_AWAL = D.cacheMentah('pengingat').slice(), AT_AWAL = D.cacheMentah('aturan').slice();
function pasangMenu(akun) { AKUN = akun; D.pasok('pengingat', PG_AWAL); D.pasok('aturanToko', AT_AWAL); TULIS = []; SUSUN = {};
  var a = new __El('main'); var L = __E['baru/js/layar/menu.js'].pasangLayarMenu(a, opsi); L.tampilkan(true); __tuntas(); __sisa(); L.buka('pengingat'); __tuntas(); __sisa();
  return { a: a, L: L, s: function () { return L.keadaan.baca(); }, setel: function (p) { L.keadaan.setel(p); __tuntas(); __sisa(); }, html: function () { return a.__html || ''; } }; }
function aksi(X, nama, ds) { var r = X.a.__aksi[nama](ds || {}); __kurasMikro(); __tuntas(); __sisa(); return r; }
function ketik(X, nama, v) { X.a.__aksi[nama](v, { dataset: {} }); __tuntas(); __sisa(); }
function selesaikan(r) { var hasil = null; Promise.resolve(r).then(function () { hasil = 'ok'; }, function (e) { hasil = 'galat ' + e; }); __kurasMikro(); __tuntas(); __sisa(); __kurasMikro(); return hasil; }
var JANJI = 'janji|pak darto|2026-09-17', BON = 'bon|401';
var TOMBOL = ['data-aksi="selesaiG"', 'data-aksi="tundaG"', 'data-aksi="waG"', 'data-ketik="catatanG"'];
var ATUR = ['data-aksi="saklarG"', 'data-aksi="keG"', 'data-aksi="bukaAtur"'];
var ada = function (h, xs) { return xs.filter(function (x) { return h.indexOf(x) >= 0; }); };
var panel = function (h) { var i = h.indexOf('data-k="panel-g"'); return i < 0 ? '' : h.slice(i, h.indexOf('data-k="ket-kal"', i)); };
var kakiKal = function (h) { var i = h.indexOf('data-k="ket-kal"'); return i < 0 ? '' : h.slice(i, h.indexOf('</div>', i)); };
var ESC = DOMM.esc;

// ==================== L1–L4 · TABLET Penjaga laci: kalimat, bukan tombol; aksi menolak SEBELUM menyusun ====================
blok('L1', function () {
  var X = pasangMenu(BEN); var h0 = X.html();
  ok('L1a tablet: lembar Pengingat terbuka (kalender & daftar), janji bayar Pak Darto ada di daftar; tanpa pintu Atur, kaki tab = kalimat akun bukan owner (ssPengingatKakiLihat)',
    h0.indexOf('data-k="kal-g"') >= 0 && h0.indexOf('data-k="g-' + JANJI + '"') >= 0 && ada(h0, ATUR).length === 0
    && h0.indexOf('data-k="ket-kal" style="font-size: 11px;">' + ESC(SL.ssPengingatKakiLihat(BEN)) + '</div>') >= 0, [ada(h0, ATUR), kakiKal(h0)]);
  var k0 = kakiKal(h0);
  ok('L1a2 (sanggahan K34) kaki tab Kalender Penjaga laci: cek timbangan & gudang dan kalender kepatuhan DIISI di sini, bayaran pelanggan dicatat di Pelanggan → Bon; tidak menulis "tablet hanya melihat"',
    k0.indexOf('Cek timbangan &amp; gudang dan kalender kepatuhan diisi di sini') >= 0 && k0.indexOf('Pelanggan → Bon') >= 0 && h0.indexOf('tablet hanya melihat') < 0, k0);
  aksi(X, 'pilihG', { id: JANJI }); var h1 = X.html(); var p1 = panel(h1);
  ok('L1b tablet memilih janji bayar (jenis yang dulu punya SELESAI · tunda · kirim WA): panel tanpa kotak catatan & tanpa tombol, berisi kalimat owner — sanggahan K34: '
    + 'panelnya sendiri menyuruh mencatat bayaran pelanggan dulu di Pelanggan → Bon (tablet boleh: BUAT_STAF.piutangMutasi)',
    X.s().pilihG === JANJI && p1 !== '' && ada(h1, TOMBOL).length === 0 && p1.indexOf('data-k="pg-owner"') >= 0 && p1.indexOf(SL.SS_PENGINGAT_BAYAR_PELANGGAN) >= 0
    && p1.indexOf('catat dulu bayarannya di Pelanggan → Bon') >= 0 && p1.indexOf('diselesaikan atau ditunda owner') >= 0, [ada(h1, TOMBOL), p1.slice(0, 600)]);
  aksi(X, 'pilihG', { id: BON }); var h2 = X.html();
  ok('L1c tablet memilih bon pemasok (SELESAI · tunda): juga kalimat owner, tanpa tombol; bukan uang pelanggan = tanpa Pelanggan → Bon', X.s().pilihG === BON && ada(h2, TOMBOL).length === 0
    && panel(h2).indexOf(SL.SS_PENGINGAT_OWNER) >= 0 && panel(h2).indexOf('Pelanggan → Bon') < 0, [ada(h2, TOMBOL), panel(h2).slice(0, 400)]);
});
blok('L2', function () {
  var X = pasangMenu(BEN); aksi(X, 'pilihG', { id: JANJI }); ketik(X, 'catatanG', 'sudah bayar');
  var hasil = ['selesaiG', 'tundaG', 'waG'].map(function (n) { X.setel({ kabar: '', kabarAwas: false }); var r = aksi(X, n); var st = selesaikan(r); return { n: n, janji: typeof (r && r.then) === 'function', st: st, kabar: X.s().kabar, awas: X.s().kabarAwas, pilih: X.s().pilihG }; });
  ok('L2 tablet mengetuk SELESAI / tunda / kirim WA lewat penangan aslinya: ditolak berkalimat owner, penyusun dokumen pengingat TIDAK dipanggil, tidak ada yang ditulis, pilihan tetap',
    hasil.every(function (x) { return x.janji && x.st === 'ok' && x.kabar === SL.SS_PENGINGAT_OWNER && x.awas === true && x.pilih === JANJI; }) && J(SUSUN) === '{}' && TULIS.length === 0
    && !D.cacheMentah('pengingat').some(function (p) { return String(p.id) === JANJI; }), [hasil, SUSUN, TULIS]);
});
blok('L3', function () {
  var X = pasangMenu(BEN); X.setel({ tabS: { pengingat: 'aturan' } }); var h = X.html();
  ok('L3a tablet di tab Aturan: saklar & penerima tanpa ketukan, tanpa pintu Atur; kalimat "diatur owner"',
    h.indexOf('data-k="aturan-g"') >= 0 && ada(h, ATUR).length === 0 && h.indexOf('data-k="atur-owner"') >= 0 && h.indexOf(SL.SS_PENGINGAT_ATUR_OWNER) >= 0 && h.indexOf('class="pg-saklar') >= 0, ada(h, ATUR));
  var kelasA = h.match(/class="pg-aturan [^"]*"/g) || [];
  ok('L3c (sanggahan K34) tablet di tab Aturan: kalimat "diatur owner" di ATAS baris pertama (dulu sesudah 27 baris), tiap baris bertanda terkunci (kelas lihat → menu.css tanpa ketukan)',
    h.indexOf('data-k="atur-owner"') >= 0 && h.indexOf('data-k="atur-owner"') < h.indexOf('class="pg-aturan') && kelasA.length > 20 && kelasA.every(function (k) { return / lihat"$/.test(k); }),
    [h.indexOf('data-k="atur-owner"'), h.indexOf('class="pg-aturan'), kelasA.length, kelasA.filter(function (k) { return !/ lihat"$/.test(k); }).slice(0, 3)]);
  var hasil = [['saklarG', { jenis: 'bon' }], ['keG', { jenis: 'bon', nama: 'Owner' }], ['bukaAtur', {}]].map(function (x) { X.setel({ kabar: '' }); selesaikan(aksi(X, x[0], x[1])); return { n: x[0], kabar: X.s().kabar, atur: X.s().atur }; });
  ok('L3b tablet memanggil saklar / penerima / Atur lewat penangan aslinya: ditolak berkalimat, penyusun tidak dipanggil, tidak ada yang ditulis, lembar Atur tidak terbuka',
    hasil.every(function (x) { return x.kabar === SL.SS_PENGINGAT_ATUR_OWNER && !x.atur; }) && J(SUSUN) === '{}' && TULIS.length === 0, [hasil, SUSUN, TULIS]);
});
blok('L4', function () {
  var X = pasangMenu(KRY); aksi(X, 'pilihG', { id: JANJI }); var h = X.html(); selesaikan(aksi(X, 'selesaiG'));
  ok('L4 akun karyawan: sama — kalimat owner (janji bayar: catat bayarannya dulu di Pelanggan → Bon, karyawan boleh), tanpa tombol, SELESAI ditolak sebelum menyusun',
    ada(h, TOMBOL).length === 0 && panel(h).indexOf(SL.SS_PENGINGAT_BAYAR_PELANGGAN) >= 0
    && X.s().kabar === SL.SS_PENGINGAT_OWNER && J(SUSUN) === '{}' && TULIS.length === 0, [ada(h, TOMBOL), SUSUN, panel(h).slice(0, 400)]);
  var k4 = kakiKal(h);
  ok('L4b (sanggahan K34) kaki tab Kalender karyawan: bayaran pelanggan di Pelanggan → Bon; TIDAK menyebut cek gudang / kalender kepatuhan (hak Penjaga laci, rules v19 / v22)',
    k4.indexOf('>' + ESC(SL.ssPengingatKakiLihat(KRY))) >= 0 && k4.indexOf('Pelanggan → Bon') >= 0 && !/gudang|kepatuhan/.test(k4) && h.indexOf('tablet hanya melihat') < 0, k4);
});
// ==================== L5 · keadaan pengingat terbaca di tablet (rules v28) = yang dibereskan owner hilang ====================
blok('L5', function () {
  var X = pasangMenu(BEN); var h0 = X.html();
  D.terapkanKeCache([{ koleksi: 'pengingat', data: { id: JANJI, jenis: 'janji', kunci: 'pak darto', jatuh: '2026-09-17', teks: 'contoh', tanggal: '2026-09-19', jam: '09:55', status: 'selesai', catatan: 'dibayar', tundaHari: 0, tundaKali: 0 } }]); __tuntas(); __sisa();
  var h1 = X.html(); aksi(X, 'pilihG', { id: JANJI }); var p1 = panel(X.html());
  ok('L5 owner menyelesaikan janji Pak Darto di HP → tablet yang membaca keadaannya tidak lagi mendaftarnya; dipilih = "Sudah selesai · dibayar", tanpa kalimat & tanpa tombol',
    h0.indexOf('data-k="g-' + JANJI + '"') >= 0 && h1.indexOf('data-k="g-' + JANJI + '"') < 0 && /Sudah selesai · dibayar/.test(p1) && p1.indexOf('data-k="pg-owner"') < 0 && ada(p1, TOMBOL).length === 0, p1.slice(0, 400));
});
// ==================== L6–L9 · OWNER: lembar & penangan seperti sebelum K34 ====================
blok('L6', function () {
  var X = pasangMenu(OWNER); var h0 = X.html(); aksi(X, 'pilihG', { id: JANJI }); var h1 = X.html(); var p1 = panel(h1);
  ok('L6 owner: pintu Atur ada; janji bayar dipilih = kotak catatan + SELESAI + tunda + kirim WA; tanpa kalimat tablet',
    h0.indexOf('data-aksi="bukaAtur"') >= 0 && ada(p1, TOMBOL).length === 4 && p1.indexOf('data-k="pg-owner"') < 0 && h1.indexOf(SL.SS_PENGINGAT_OWNER) < 0
    && h0.indexOf('Yang lewat tidak bisa dihapus — diselesaikan dengan catatan') >= 0, [ada(p1, TOMBOL), p1.slice(0, 500)]);
});
blok('L7', function () {
  var X = pasangMenu(OWNER); aksi(X, 'pilihG', { id: JANJI }); ketik(X, 'catatanG', 'dibayar tunai'); var st = selesaikan(aksi(X, 'selesaiG'));
  var d = D.cacheMentah('pengingat').find(function (p) { return String(p.id) === JANJI; }) || {};
  ok('L7 owner SELESAI janji bayar: penyusun dipanggil sekali, satu dokumen pengingat ditulis (status selesai, catatan), pilihan ditutup',
    st === 'ok' && SUSUN.susunSelesaiPengingat === 1 && J(TULIS) === J([['pengingat:' + JANJI]]) && d.status === 'selesai' && d.catatan === 'dibayar tunai' && X.s().pilihG === null, [SUSUN, TULIS, d, X.s().kabar]);
});
blok('L8', function () {
  var X = pasangMenu(OWNER); aksi(X, 'pilihG', { id: BON }); var st = selesaikan(aksi(X, 'tundaG'));
  var d = D.cacheMentah('pengingat').find(function (p) { return String(p.id) === BON; }) || {};
  ok('L8 owner tunda bon pemasok: penyusun dipanggil sekali, dokumen pengingat status tunda (tundaKali 1)', st === 'ok' && SUSUN.susunTundaPengingat === 1 && J(TULIS) === J([['pengingat:' + BON]]) && d.status === 'tunda' && d.tundaKali === 1, [SUSUN, TULIS, d]);
});
blok('L9', function () {
  var X = pasangMenu(OWNER); X.setel({ tabS: { pengingat: 'aturan' } }); var h = X.html();
  ok('L9a owner di tab Aturan: saklar, penerima & pintu Atur bisa diketuk; tanpa kalimat tablet & tanpa tanda terkunci', ada(h, ATUR).length === 3 && h.indexOf('data-k="atur-owner"') < 0 && h.indexOf(' lihat"') < 0, ada(h, ATUR));
  var st = selesaikan(aksi(X, 'saklarG', { jenis: 'bon' })); var tulisSaklar = J(TULIS); aksi(X, 'bukaAtur');
  ok('L9b owner saklar bon pemasok: penyusun dipanggil, aturanToko/pengingat ditulis bersama salinannya untuk tablet (aturanToko/peran, sistem-lonceng-T1) dalam SATU kiriman; Atur pengingat terbuka', st === 'ok' && SUSUN.susunSaklarPengingat === 1 && tulisSaklar === J([['aturanToko:pengingat', 'aturanToko:peran']]) && X.s().atur && X.s().atur.id === 'pengingat', [SUSUN, tulisSaklar, X.s().atur]);
});
// ==================== L10 · sanggahan K34: Penjaga laci MENYELESAIKAN cek gudang yang lewat di lembar yang sama (kakinya tidak boleh bilang "hanya melihat") ====================
blok('L10', function () {
  __KINI = new __DateAsli('2026-09-23T03:00:00.000Z').getTime();   // 23 Sep 2026 10:00 WIB: cek terakhir 13 Sep + 7 hari = lewat 3 hari
  try {
    var GD = 'gudang|2026-09-20'; var X = pasangMenu(BEN); var h0 = X.html(); var k0 = kakiKal(h0); var i0 = h0.indexOf('data-k="g-' + GD + '"');
    aksi(X, 'pilihG', { id: GD }); var h1 = X.html();
    ['timbangan', 'palet', 'bocor', 'lembap', 'kutu'].forEach(function (x) { aksi(X, 'cgHal', { hal: x, v: '1' }); }); var st = selesaikan(aksi(X, 'cgSimpan')); var h2 = X.html();
    ok('L10 (sanggahan K34) 23 Sep: cek gudang lewat 3 hari di daftar Penjaga laci; kaki tab = "cek timbangan & gudang … diisi di sini" (bukan "hanya melihat"); dipilih = SIMPAN CEK; '
      + 'disimpan = satu dokumen cekGudang & barisnya hilang',
      i0 >= 0 && /lewat 3 hari/.test(h0.slice(i0, h0.indexOf('</div></div>', i0))) && k0.indexOf('Cek timbangan &amp; gudang') >= 0 && k0.indexOf('hanya melihat') < 0
      && h1.indexOf('data-aksi="cgSimpan"') >= 0 && st === 'ok' && TULIS.length === 1 && TULIS[0].length === 1 && /^cekGudang:cg-2026-09-23-/.test(TULIS[0][0])
      && /^Cek timbangan & gudang tersimpan — semua beres/.test(X.s().kabar) && h2.indexOf('data-k="g-' + GD + '"') < 0, [i0, k0, st, TULIS, X.s().kabar]);
  } finally { __KINI = new __DateAsli('2026-09-19T03:00:00.000Z').getTime(); }
});
print('@@HASIL@@' + J(H));
"""


def layar_pengingat(ganti=None):
    """K34 · layar Menu ASLI di jsc (pemuat modul ES uji_layar_mulus) di atas KOTAK: tablet / karyawan / owner. → (cek [(nama, ok, ket)], galat)."""
    import modul_es  # noqa: E402
    import uji_layar_mulus as ULM  # noqa: E402
    try: js, peta, urut = modul_es.bundel([MN], ULM.LINGKUNGAN, ganti or None)
    except AssertionError as e: return [], 'KONTROL BASI: ' + str(e)[:200]
    kode = js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + TAMPIL_K34
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(kode); p = f.name
    try: r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=600)
    finally: os.unlink(p)
    out = r.stdout or ''; i = out.find('@@HASIL@@')
    if i < 0: return [], 'JSC JATUH (layar Pengingat): ' + (r.stderr or out)[-900:]
    return [(c['nama'], c['ok'], c['ket']) for c in json.loads(out[i + 9:].strip().split('\n')[0])['cek']], ''


def statis_k34(teks=None):
    """K34 · statis menu.js: tiap penangan selesaiG / tundaG / waG / saklarG / keG MENOLAK bukan owner sebagai langkah PERTAMA (sebelum S.ssPengingat / S.susun…)."""
    t = teks if teks is not None else open(os.path.join(AKAR, MN), encoding='utf-8').read(); g = []
    for n, kal in (('selesaiG', 'SS_PENGINGAT_OWNER'), ('tundaG', 'SS_PENGINGAT_OWNER'), ('waG', 'SS_PENGINGAT_OWNER'), ('saklarG', 'SS_PENGINGAT_ATUR_OWNER'), ('keG', 'SS_PENGINGAT_ATUR_OWNER')):
        i = t.find('    ' + n + ': async ('); b = t[i:t.find('\n', i)] if i >= 0 else ''
        p = b.find('{ if (pgBukanOwner()) return set({ kabar: S.' + kal + ', kabarAwas: true });'); s = b.find('S.susun'); q = b.find('S.ssPengingat(')
        if p < 0 or (s >= 0 and s < p) or (q >= 0 and q < p): g.append('menu.js ' + n + ': penolak bukan owner bukan langkah pertama (sebelum menyusun)')
    if "const pgBukanOwner = () => !S.ssPengingatOwner(opsi.akun ? opsi.akun() : null);" not in t: g.append('menu.js: pgBukanOwner tidak memakai ssPengingatOwner akun yang masuk')
    if "if (id === 'pengingat' && pgBukanOwner()) return set({ kabar: S.SS_PENGINGAT_ATUR_OWNER, kabarAwas: true });" not in t: g.append('menu.js bukaAtur: Atur pengingat tidak menolak bukan owner')
    return g

CSS_MN = 'baru/css/menu.css'
ATURAN_LIHAT_CSS = '.pg-aturan.lihat .pg-saklar, .pg-aturan.lihat .seg { cursor: default; pointer-events: none; opacity: 0.55; }'


def statis_k34_css(teks=None):
    """Sanggahan K34 · menu.css: saklar & penerima tab Aturan di akun bukan owner (kelas lihat) tampak TERKUNCI — tanpa kursor tangan, tanpa ketukan, redup.
    Tanpa aturan ini 27 saklar & 54 pil tetap berbentuk tombol (.pg-saklar / .seg = cursor: pointer) padahal ketukannya diam."""
    t = teks if teks is not None else open(os.path.join(AKAR, CSS_MN), encoding='utf-8').read()
    return [] if ATURAN_LIHAT_CSS in t else ['menu.css: saklar & penerima tab Aturan pengingat (akun bukan owner, kelas lihat) tidak bertanda terkunci: ' + ATURAN_LIHAT_CSS[:60]]


def lokasi_belum_ada(teks=None):
    """39b-19 tinjauan v2: Menu › Lokasi — omzet Rp0 / minus karena retur tidak boleh ditulis "belum ada" kalau notanya ada (tiga keadaan kosong)."""
    t = teks if teks is not None else open(os.path.join(AKAR, 'baru/js/layar/menu.js'), encoding='utf-8').read(); g = []
    if "${l.notaHari || l.omzetHari ? RP(l.omzetHari) : 'belum ada'}" not in t: g.append('Lokasi: omzet hari ini Rp0 karena retur ditulis "belum ada" padahal ada nota')
    if "${l.notaBulan || l.omzetBulan ? RP(l.omzetBulan) : 'belum ada'}" not in t: g.append('Lokasi: omzet bulan ini Rp0 karena retur ditulis "belum ada" padahal ada nota')
    return g



def pindah_bawaan(teks=None):
    """PRM-11: Menu › Lokasi › Pindah stok — tombol yang menyala (gambar) dan yang dikirim (pindahSimpan) memakai SATU bawaan: ssPindahBawaan."""
    t = teks if teks is not None else open(os.path.join(AKAR, 'baru/js/layar/menu.js'), encoding='utf-8').read(); g = []
    if "pindahSimpan: async () => { const p = st().pindah; const B = S.ssPindahBawaan(p); if (await tulis(S.susunPindahStok(p.merk, B.dari, B.ke, p.kg, p.pengantar, waktu())))" not in t:
        g.append('Pindah stok: PINDAHKAN tidak mengirim asal/tujuan bawaan yang menyala (ssPindahBawaan)')
    if "const { dari, ke } = S.ssPindahBawaan(p);" not in t: g.append('Pindah stok: tombol asal/tujuan yang menyala tidak dari ssPindahBawaan')
    return g

if __name__ == '__main__':
    js = bundel_baru.bundel(MODUL)
    if '--kontrol' in sys.argv:
        rusak = {
            'PRM-7: entri Harian tertelan komentar': js.replace("'buka Laporan → Biaya' } }, { nama: 'Harian',", "'buka Laporan → Biaya' } },   // putaran 38 { nama: 'Harian',"),
            'LBH-5 / PRM-6: karcis tanpa modal ikut margin jam': js.replace("if (!hppTercatat(p)) { jamTanpaN += 1; jamTanpaRp += Number(p.hargaTotal) || 0; return; } ", ""),
            'LL-1: cadangan tanpa log tetap berkabar hijau': js.replace("kabarAwas: logGagal || logPotong } };", "kabarAwas: false } };"),
            'audit P2: cari "sistem" tidak menemukan Perangkat & antrean': js.replace("sub: 'sistem · siapa memegang alat mana,", "sub: 'siapa memegang alat mana,"),
            '39b-19: omzet lokasi tidak mengurangi retur': js.replace("omzetHari: hariIni.reduce((a, p) => a + (p.hargaTotal || 0), 0) - uangR((t) => t === iso),", "omzetHari: hariIni.reduce((a, p) => a + (p.hargaTotal || 0), 0),").replace("omzetBulan: bulanIni.reduce((a, p) => a + (p.hargaTotal || 0), 0) - uangR((t) => t.slice(0, 7) === bulan),", "omzetBulan: bulanIni.reduce((a, p) => a + (p.hargaTotal || 0), 0),"),
            'no.4: laci Pelanggan diam soal kelebihan bayar': js.replace("(macet ? ' · ' + macet + ' macet' : '') + (LB.n ? ' · ' + ringkasLebih({ uang: LB.uang.jumlah, hapus: LB.hapus.jumlah }) : '')", "(macet ? ' · ' + macet + ' macet' : '')"),
            'no.4: jawaban piutang diam soal kelebihan bayar': js.replace("const kataLB = (LB.uang.n ?", "const kataLB = (false ?"),
            'no.4 B1: hapus buku terbayar tidak disebut di jawaban piutang': js.replace("+ (LB.hapus.n ? ' Hapus buku yang ternyata dibayar '", "+ (false ? ' Hapus buku yang ternyata dibayar '"),
            'no.4 B3: kelompok Pembeli diam soal sisa di bawah nol': js.replace("isi: LBo.orang.map((x) => baris('pl-' + x.kunci,", "isi: [].map((x) => baris('pl-' + x.kunci,"),
            'no.4 B3: cari nama tanpa kelebihan bayar': js.replace(": o.lebih > 0 ? ringkasLebih({ uang: o.lebihUang, hapus: o.lebihHapus }) + ' · ' : '') + o.kunjungan", ": '') + o.kunjungan"),
            'no.4 B4: kaya diam soal kelebihan bayar saat kas belum terhitung': js.replace("jadi kekayaannya pun belum.' + (LB.uang.n ?", "jadi kekayaannya pun belum.' + (false ?"),
            'SL-5: garis miring tetap di id pengingat (nama "Pak/Bu …" = alamat dokumen rusak)': js.replace("  for (let i = 0; i < out.length; i++) { const id = String(out[i].id); if (id.indexOf('/') >= 0) out[i] = Object.assign({}, out[i], { id: id.replace(/\\//g, '∕') }); }\n", ""),
            'SL-5: id diganti DI TEMPAT (objek lokal.* milik modul lain ikut berubah)': js.replace("if (id.indexOf('/') >= 0) out[i] = Object.assign({}, out[i], { id: id.replace(/\\//g, '∕') }); }", "if (id.indexOf('/') >= 0) out[i].id = id.replace(/\\//g, '∕'); }"),
            'sistem-lonceng-T1: Aturan pengingat tanpa salinan untuk tablet (dokumen Peran tidak ikut dikirim)': js.replace("    dokumen.push(P.dokumen[0]); }", "    }"),
            'sistem-lonceng-T1: tablet mengabaikan salinan (ssAtur pengingat jatuh ke bawaan)': js.replace("|| (id === 'pengingat' ? ssSalinanPengingatTerbaca() : null) || null;", "|| null;"),
            'sistem-lonceng-T1: simpan Peran mengosongkan salinan (dokumen Peran ditimpa utuh)': js.replace("? isi.pengingatTablet : ssAtur('pengingat'));", "? isi.pengingatTablet : {});"),
            'sistem-lonceng-T1: salinan memuat jenis khusus owner (pajak, kas, laci terbaca tablet)': js.replace("SS_JENIS_PENGINGAT.forEach((j) => { if (!ssPengingatTablet(j.id)) return;\n", "SS_JENIS_PENGINGAT.forEach((j) => {\n"),
            'sistem-lonceng-T1: salinan dari isian saja (hari yang tidak diisi hilang, beda dengan setelan sesudah simpan)': js.replace("const S = ssSalinanPengingatTablet(Object.assign(ssSalin(SS_ATUR_BAWAAN.pengingat), o));", "const S = ssSalinanPengingatTablet(o);"),
            'sistem-lonceng-T1: Peran ditolak tetapi Aturan pengingat tetap tersimpan tanpa salinan': js.replace("    if (P.tolak) return { tolak: 'Aturan pengingat belum tersimpan:", "    if (P.tolak) return { dokumen, patch: {}, tolakDiam: 'Aturan pengingat belum tersimpan:"),
            'sistem-lonceng-T1: salinan tersimpan dipakai mentah di tablet (tidak disaring)': js.replace("? ssSalinanPengingatTablet(p.pengingatTablet) : null;", "? p.pengingatTablet : null;"),
            'sistem-lonceng-T1 betulkan: Peran selalu ditimpa tiap simpan Aturan pengingat (salinan tidak dibandingkan)': js.replace("    if (!ssSalinanPengingatSama(S)) {", "    if (true) {"),
            'sistem-lonceng-T1 betulkan: salinan dibandingkan dengan JSON apa adanya (urutan kunci server = beda)': js.replace("JSON.stringify(ssUrutKunci(p.pengingatTablet)) === JSON.stringify(ssUrutKunci(S))", "JSON.stringify(p.pengingatTablet) === JSON.stringify(S)"),
            'sistem-lonceng-T1 betulkan: salinan dianggap sama walau isinya beda (Peran tidak pernah ditulis lagi)': js.replace("typeof p.pengingatTablet === 'object' && JSON.stringify(ssUrutKunci(p.pengingatTablet)) === JSON.stringify(ssUrutKunci(S));", "typeof p.pengingatTablet === 'object';"),
            'sistem-lonceng-T1 betulkan: pencatat riwayat membandingkan peta dengan JSON apa adanya': js.replace("kunci.filter((k) => rsdJ(a[k]) !== rsdJ(b[k]))", "kunci.filter((k) => JSON.stringify(a[k]) !== JSON.stringify(b[k]))"),
            'pengingat pajak dari modul pajak diabaikan': js.replace("(lokal && Array.isArray(lokal.pajak) ? lokal.pajak : []).forEach(", "([]).forEach("),
            'pengingat pajak tanpa tenggang H-3 (bawaan 0)': js.replace("hariCadangan: 0, hariPajak: 3,", "hariCadangan: 0, hariPajak: 0,"),
            'F1 Menu: bon lama bergulir diramal dari tanggal bon asli': js.replace("const d = gulirBon(G, px.pemasok, b) || b.tanggal; bon.push(", "const d = b.tanggal; bon.push("),
            'F1 Pengingat: bon lama bergulir diramal dari tanggal bon asli': js.replace("const g = gulirBon(G, px.pemasok, b); const d = g || b.tanggal; if (!d", "const g = ''; const d = g || b.tanggal; if (!d"),
            'PRM-12: kalimat jatuh kembali menyebut tempo Atur pencatatan stok': js.replace("' — ' + bk.tempoTeks + ' → '", "' — tempo 21 hari (Atur pencatatan stok) → '"),
            'PRM-12: kalimat jatuh menyebut tanggal bon asli, bukan dasar gulirnya': js.replace("' dari ' + tanggalPendek(bk.dasar) + (bk.dasar !== bk.tanggal ?", "' dari ' + tanggalPendek(bk.tanggal) + (false ?"),
            'PRM-12: kalimat lantai selalu "modal rata-rata"': js.replace("(t0.fifo ? 'modal karung berikutnya (FIFO)' : 'modal rata-rata')", "'modal rata-rata'"),
            'PRM-12: kalimat lantai selalu "FIFO" walau saklar mati': js.replace("fifo: !!(stokK[h.merk] && stokK[h.merk].metode === 'fifo')", "fifo: true"),
            'tempo bon pemasok tidak dipakai (jatuh = tanggal bon)': js.replace("jatuh: d && T.hari > 0 ? ssTambahHari(d, T.hari) : ''", "jatuh: d ? d : ''"),
            'baris pita berpindah tempat (diurut menurut jumlah)': js.replace("awas: false, tujuan: k.tujuan, n: k.sel[b] }));", "awas: false, tujuan: k.tujuan, n: k.sel[b] })).sort((p, q) => q.n - p.n);"),
            'nota karcis dihitung sebagai nota meja': js.replace("jual: (d) => (d.dirinciPada ? null : mnJam(d.jam))", "jual: (d) => mnJam(d.jam)"),
            'laci pemasok tidak menyala saat bon lewat tempo': js.replace("U.lewat.length > 0 || U.tekor > 0, { ke: 'harga', keluarga: 'bon'", "false, { ke: 'harga', keluarga: 'bon'"),
            'laci opname tidak menyala walau 14 hari tidak dicocokkan': js.replace("opUmur === null || opUmur >= 14, { ke: 'stok', lembar: 'cocok'", "false, { ke: 'stok', lembar: 'cocok'"),
            'kas ditebak walau titik kas belum disetel': js.replace("kas === null ? 'belum bisa dihitung' : RP(SK.ada ? SK.total : kas)", "RP(kas || 0)"),
            'kekayaan ditebak walau kas belum bisa dihitung': js.replace("N.total === null ? 'belum bisa dihitung' : RP(N.total)", "RP(N.total || 0)"),
            'merek di bawah modal tidak dihitung rugi': js.replace("rugi: tipis.filter((x) => x.untung < 0).length };", "rugi: 0 };"),
            'saksi menghitung semua cara bayar sebagai QRIS': js.replace("if (/qris/i.test(String(p.caraBayar || ''))) qris += p.hargaTotal || 0;", "qris += p.hargaTotal || 0;"),
            'pintu hapus buku dinyatakan tertutup': js.replace("pintu('hapusBuku', 'hapus', 'Hapus buku piutang mati', false,", "pintu('hapusBuku', 'hapus', 'Hapus buku piutang mati', true,"),
            'bulan penuh dihitung walau catatan mulai di tengah bulan': js.replace("if (awal >= pertama) bulanPenuh += 1;", "bulanPenuh += 1;"),
            'cari mengabaikan nama orang': js.replace("(orang ? orang() : semuaOrang(kini)).forEach((o) => { if (cocok(o.nama) || cocok(o.namaSimpan) || cocok(o.asli))", "[].forEach((o) => { if (cocok(o.nama) || cocok(o.namaSimpan) || cocok(o.asli))"),   # B2 (8 Des): nama tercatat ikut dicari
            'perangkat dianggap hidup tanpa batas denyut': js.replace("hidup: menit !== null && menit <= A.batasDenyut,", "hidup: menit !== null,"),
            'antrean lama tidak ditandai': js.replace("terlalu: lama !== null && lama > A.batasAntre,", "terlalu: false,"),
            'jejak "sampai" walau masih di antrean': js.replace("sampai: !tunda.has((l.koleksi || '') + '|' + String(l.idDok || ''))", "sampai: true"),
            'hak owner bisa diubah (dua penjaga dilepas)': js.replace("if (peran === 'owner') return { tolak: 'Hak owner tidak diubah", "if (false) return { tolak: 'Hak owner tidak diubah").replace("if (p === 'owner' || !SS_HAK_BAWAAN[p]) { tolak = tolak || 'Hak owner tidak diubah — owner selalu boleh semuanya'; return; }", "if (!SS_HAK_BAWAAN[p]) { o.hak[p] = {}; }"),
            'menolak permintaan tanpa alasan diterima': js.replace("if (!setuju && ssKosong(alasan)) return { tolak:", "if (false) return { tolak:"),
            'hak tablet per akun selalu boleh (satu gerbang dibuka)': js.replace("function ssHakTabletAkun(akun, id) { return !akun || akun.jenis === 'owner' || ssHakTablet(akun.peran, id); }", "function ssHakTabletAkun(akun, id) { return true; }"),
            'hak tablet per akun: owner ditanya per peran': js.replace("function ssHakTabletAkun(akun, id) { return !akun || akun.jenis === 'owner' || ssHakTablet(akun.peran, id); }", "function ssHakTabletAkun(akun, id) { return !akun || ssHakTablet(akun.peran, id); }"),
            'setujui sekaligus melampaui batas': js.replace("const kecil = P.menunggu.filter((m) => m.sekaligus && m.n <= P.batas);", "const kecil = P.menunggu;"),
            'jejak & denyut ikut ke berkas cadangan': js.replace("if (SS_TAK_DICADANGKAN[k.nama]) return; isi[k.nama]", "isi[k.nama]"),
            'kuota tidak memperingatkan di atas ambang': js.replace("awas: pct !== null && pct >= A.ambangKuota, sisaHari", "awas: false, sisaHari"),
            '39b-19: nota hari ini dihitung dari omzet (retur penuh → nota 0)': js.replace("notaHari: new Set(hariIni.map((p) => p.grupNota || p.trxId || p.id)).size,", "notaHari: hariIni.reduce((a, p) => a + (p.hargaTotal || 0), 0) - uangR((t) => t === iso) > 0 ? 1 : 0,"),
            '39b-19: notaBulan hilang': js.replace(" notaBulan: new Set(bulanIni.map((p) => p.grupNota || p.trxId || p.id)).size,", ""),
            'PRM-11: bawaan asal kosong (yang menyala ≠ yang dikirim)': js.replace("const dari = ada(q.dari) ? q.dari : (utama ? utama.id : '');", "const dari = ada(q.dari) ? q.dari : '';"),
            'PRM-11: tujuan boleh sama dengan asal (tujuan yang tersembunyi tetap terkirim)': js.replace("const ke = ada(q.ke) && q.ke !== dari ? q.ke :", "const ke = ada(q.ke) ? q.ke :"),
            'pindah stok melebihi stok asal diterima': js.replace("if (n > ada + 0.005) return { tolak: 'Cuma ada '", "if (false) return { tolak: 'Cuma ada '"),
            'pindah stok cuma satu catatan (sisi masuk hilang)': js.replace(", { koleksi: 'pindahStok', data: Object.assign({ id: id + 1, tipe: 'masuk', lokasi: ke }, dasar) }", ""),
            'lokasi yang masih berisi stok bisa dihapus': js.replace("if (kg > 0.05) tolak = 'Masih ada '", "if (false) tolak = 'Masih ada '"),
            'dua lokasi utama diterima': js.replace("daftar.filter((l) => l.utama).length !== 1) tolak = 'Harus ada tepat satu", "daftar.filter((l) => l.utama).length < 1) tolak = 'Harus ada tepat satu"),
            'stok per lokasi tidak menutup buku (masuk & keluar sama tanda)': js.replace("(p.tipe === 'masuk' ? kg : -kg)", "kg"),
            'pengingat lewat selesai tanpa catatan': js.replace("if (p.sisa < 0 && ssKosong(catatan)) return { tolak:", "if (false) return { tolak:"),
            'tunda tanpa batas': js.replace("if (p.tundaKali >= A.maksTunda) return { tolak:", "if (false) return { tolak:"),
            'pengingat yang dimatikan tetap aktif': js.replace("const aktif = sumber.filter((p) => p.nyala && !p.selesai && p.sisa <= p.hariSebelum)", "const aktif = sumber.filter((p) => !p.selesai && p.sisa <= p.hariSebelum)"),
            'janji yang sudah dibayar sesudah ditagih tetap diingatkan': js.replace(" || (b.status !== 'menunggu' && b.status !== 'janjiLewat')) return;", ") return;"),
            'kantong tanpa laju ditebak': js.replace("const laju = (pakai[j] || 0) / 14; if (!(laju > 0)) return;", "const laju = (pakai[j] || 0) / 14 || 1;"),
            'WA kedua kali sehari tanpa ditanya': js.replace("if (p.waHari && !yakin) return { perluYakin: true,", "if (false) return { perluYakin: true,"),
            'Owner bisa dihapus dari daftar pencatat': js.replace("if (!tolak && !o.pemegang.some((x) => x.toLowerCase() === 'owner'))", "if (false)"),
            # ---- 39b no. 38 (owner 30 Sep): selisih laci = baris lebih/kurang kas di laba
            '39b-38: Menu memakai laba mesin (tanpa lebih/kurang kas)': js.replace("const laba = ugLabaBersih(mnAwalBulan(iso), iso);\n", "const laba = Object.assign(ugLabaBersih(mnAwalBulan(iso), iso), {}); laba.labaBersih = laba.labaMesin; laba.lebihKurangKas = 0;\n"),
            '39b-38: laci Laporan memakai laba mesin': js.replace("+ 1 : 0; const laba = ugLabaBersih(mnAwalBulan(iso), iso);", "+ 1 : 0; const laba = { labaBersih: ugLabaBersih(mnAwalBulan(iso), iso).labaMesin };"),
        }
        kode = 0
        # audit P2 (K5): pemeriksa jalur Menu berbunyi untuk jalur lama, baris yang diganti nama, dan tab yang tidak ada
        tb = open(os.path.join(AKAR, 'baru/js/layar/tutup-buku-logika.js'), encoding='utf-8').read(); mn = open(os.path.join(AKAR, 'baru/js/layar/menu.js'), encoding='utf-8').read()
        for nmK, gK in [('jalur lama "Menu › Sistem › Perangkat" kembali di kalimat tutup buku', {'baru/js/layar/tutup-buku-logika.js': tb.replace('(Menu › Toko ini › Perangkat & antrean › Antrean kirim)', '(Menu › Sistem › Perangkat)', 1)}),
                        ('baris "Perangkat & antrean" diganti nama di Menu tanpa kalimat layar ikut', {'baru/js/layar/menu.js': mn.replace("perangkat: 'Perangkat & antrean',", "perangkat: 'Perangkat',", 1)}),
                        ('tab "Antrean kirim" tidak ada lagi tapi kalimat layar menunjuknya', {'baru/js/layar/menu.js': mn.replace("['antrean', 'Antrean kirim']", "['antrean', 'Antrean']", 1)})]:
            basi = list(gK.values())[0] == open(os.path.join(AKAR, list(gK)[0]), encoding='utf-8').read()
            gJ = [] if basi else jalur_menu(gK)
            print(('KONTROL BASI  ' if basi else 'BERBUNYI ' if gJ else 'DIAM!!   ') + 'audit P2: ' + nmK + ' → ' + (gJ[0] if gJ else '-'))
            if basi or not gJ: kode = 3
        T = open(os.path.join(AKAR, 'baru/js/layar/menu.js'), encoding='utf-8').read(); Tr = T.replace("${l.notaHari || l.omzetHari ? RP(l.omzetHari) : 'belum ada'}", "${l.omzetHari ? RP(l.omzetHari) : 'belum ada'}", 1)
        gL = lokasi_belum_ada(Tr) if Tr != T else ['BASI']
        for nmP, aP, bP in [('PINDAHKAN kembali mengirim pilihan mentah p.dari/p.ke', "S.susunPindahStok(p.merk, B.dari, B.ke, p.kg,", "S.susunPindahStok(p.merk, p.dari, p.ke, p.kg,"),
                            ('tombol menyala kembali dihitung sendiri di layar', "const { dari, ke } = S.ssPindahBawaan(p);", "const dari = p.dari || 'toko'; const ke = p.ke || 'gudang';")]:
            TrP = T.replace(aP, bP, 1); gP = pindah_bawaan(TrP) if TrP != T else ['BASI']
            print(('KONTROL BASI  ' if gP == ['BASI'] else 'BERBUNYI ' if gP else 'DIAM!!   ') + 'PRM-11: ' + nmP + ' → ' + (gP[0] if gP else '-'))
            if not gP or gP == ['BASI']: kode = 3
        print(('BERBUNYI ' if gL and gL != ['BASI'] else 'DIAM!!   ') + '39b-19: Lokasi menulis "belum ada" untuk omzet Rp0 bernota → ' + (gL[0] if gL else '-'))
        if not gL or gL == ['BASI']: kode = 3
        # K34 (owner 2 Des 2026): pengingat owner saja — layar asli (modul_es, jangkar wajib tepat 1×), statis penangan, logika & pendengar
        rusak['K34: penyelesai pengingat = siapa saja (ssPengingatOwner selalu benar)'] = js.replace("const ssPengingatOwner = (akun) => !akun || akun.jenis === 'owner';", "const ssPengingatOwner = (akun) => true;")
        rusak['K34: tablet Penjaga laci tidak mendengar pengingat (pendengarPeran)'] = js.replace("\n  if (pj) BACA_BEN_PENGINGAT.forEach((n) => out.push({ nama: n, saring: PENGINGAT_SARING }));", "")
        # K34-T (owner 3 Des 2026, rules v28 "tutup lebih rapat"): saringan pendengar tablet & tanda tablet di dokumen pengingat
        rusak['K34-T: pendengar pengingat tablet tanpa saringan tablet == true'] = js.replace("BACA_BEN_PENGINGAT.forEach((n) => out.push({ nama: n, saring: PENGINGAT_SARING }));", "BACA_BEN_PENGINGAT.forEach((n) => out.push({ nama: n }));")
        rusak['K34-T: opname kejutan (owner saja) ikut daftar tablet'] = js.replace("const SS_PENGINGAT_TABLET = ['bon',", "const SS_PENGINGAT_TABLET = ['kejutan', 'bon',")
        rusak['K34-T: dokumen pengingat tanpa tanda tablet'] = js.replace("tambahan, { tablet: ssPengingatTablet(p.jenis) }) });", "tambahan) });")
        rusak['K34-T: semua dokumen pengingat bertanda tablet (pajak & uang ikut terbaca)'] = js.replace("{ tablet: ssPengingatTablet(p.jenis) }", "{ tablet: true }")
        rusak['K34: karyawan ikut mendengar pengingat'] = js.replace("if (pj) BACA_BEN_PENGINGAT.forEach(", "BACA_BEN_PENGINGAT.forEach(")
        # sanggahan K34 (3 Des 2026): petunjuk uang pelanggan & tugas Penjaga laci di kalimat tablet
        rusak['sanggahan K34: panel tablet tanpa Pelanggan → Bon (kalimat owner untuk semua jenis)'] = js.replace("const ssPengingatKalimatLihat = (p, akun) => (p && SS_PENGINGAT_UANG_PELANGGAN.indexOf(p.jenis) >= 0 && ssBuatStaf(akun, 'piutangMutasi') ? SS_PENGINGAT_BAYAR_PELANGGAN : SS_PENGINGAT_OWNER);", "const ssPengingatKalimatLihat = (p, akun) => SS_PENGINGAT_OWNER;")
        rusak['sanggahan K34: faktur pelanggan tidak dianggap uang pelanggan'] = js.replace("const SS_PENGINGAT_UANG_PELANGGAN = ['janji', 'faktur', 'tagih'];", "const SS_PENGINGAT_UANG_PELANGGAN = ['janji', 'tagih'];")
        rusak['sanggahan K34: kaki Penjaga laci tanpa cek gudang'] = js.replace("ssBuatStaf(akun, 'cekGudang') ? 'cek timbangan & gudang' : ''", "''")
        rusak['sanggahan K34: kaki karyawan ikut menyebut cek gudang'] = js.replace("ssBuatStaf(akun, 'cekGudang') ? 'cek timbangan & gudang' : ''", "'cek timbangan & gudang'")
        rusak['sanggahan K34: kaki tanpa Pelanggan → Bon'] = js.replace("(ssBuatStaf(akun, 'piutangMutasi') ? ' Bayaran pelanggan tetap dicatat di Pelanggan → Bon.' : '')", "''")
        mnT = open(os.path.join(AKAR, MN), encoding='utf-8').read()
        PANEL_K34 = " : lihat ? h`<div class=\"pita-info\" data-k=\"pg-owner\" style=\"font-size: 12px;\">${S.ssPengingatKalimatLihat(p, akunPg)}</div>` : h`<input class=\"ketik-nama\""
        KAKI_K34 = "<div class=\"ket\" data-k=\"ket-kal\" style=\"font-size: 11px;\">${S.ssPengingatKakiLihat(akunPg)}</div>"
        ATUR_ATAS_K34 = "${lihat ? h`<div class=\"pita-info\" data-k=\"atur-owner\" style=\"font-size: 12px;\">${S.SS_PENGINGAT_ATUR_OWNER}</div>` : ''}"
        for nmK, gK in [('cabang bukan owner dibuang dari panel (kotak catatan & tombol kembali di tablet)', {MN: [(PANEL_K34, " : h`<input class=\"ketik-nama\"")]}),
                        ('kalimat owner hilang dari panel tablet (diganti kosong)', {MN: [("data-k=\"pg-owner\" style=\"font-size: 12px;\">${S.ssPengingatKalimatLihat(p, akunPg)}</div>", "data-k=\"pg-owner\" style=\"font-size: 12px;\"></div>")]}),
                        # sanggahan K34 (3 Des 2026): Pelanggan → Bon di panel, kaki tab yang benar per akun, tab Aturan bertanda terkunci dengan kalimat di atas
                        ('panel tablet kembali ke kalimat owner tanpa Pelanggan → Bon', {MN: [("${S.ssPengingatKalimatLihat(p, akunPg)}", "${S.SS_PENGINGAT_OWNER}")]}),
                        ('kaki tab Kalender tablet kembali "tablet hanya melihat"', {MN: [(KAKI_K34, "<div class=\"ket\" data-k=\"ket-kal\" style=\"font-size: 11px;\">Pengingat yang lewat diselesaikan atau ditunda owner — tablet hanya melihat.</div>")]}),
                        ('kaki tab Kalender dihitung untuk owner (akun yang masuk diabaikan)', {MN: [(KAKI_K34, "<div class=\"ket\" data-k=\"ket-kal\" style=\"font-size: 11px;\">${S.ssPengingatKakiLihat(null)}</div>")]}),
                        ('kalimat "diatur owner" kembali ke BAWAH daftar tab Aturan', {MN: [(ATUR_ATAS_K34, ''), ("      ${lihat ? '' : pintuAtur('Atur hari sebelum, lama & batas tunda',", "      ${lihat ? h`<div class=\"ket\" data-k=\"atur-owner\" style=\"font-size: 11px;\">${S.SS_PENGINGAT_ATUR_OWNER}</div>` : pintuAtur('Atur hari sebelum, lama & batas tunda',")]}),
                        ('baris tab Aturan tablet tanpa tanda terkunci (kelas lihat)', {MN: [("${a.nyala ? '' : 'mati'}${lihat ? ' lihat' : ''}", "${a.nyala ? '' : 'mati'}")]}),
                        ('kalimat Pelanggan → Bon ditempel ke panel owner juga (lembar owner berubah)', {SSL: [("export const SS_PENGINGAT_UANG_PELANGGAN = ['janji', 'faktur', 'tagih'];", "export const SS_PENGINGAT_UANG_PELANGGAN = ['janji', 'faktur', 'tagih', 'bon'];")]}),
                        ('saklar tab Aturan tetap bisa diketuk tablet', {MN: [("${lihat ? h`<span class=\"pg-saklar ${a.nyala ? 'nyala' : ''}\"></span>` : h`", "${false ? h`<span class=\"pg-saklar ${a.nyala ? 'nyala' : ''}\"></span>` : h`")]}),
                        ('pintu Atur tetap tampil di tablet (kaki tab Kalender)', {MN: [("      ${lihat ? h`<div class=\"ket\" data-k=\"ket-kal\"", "      ${false ? h`<div class=\"ket\" data-k=\"ket-kal\"")]}),
                        ('selesaiG tanpa penolak bukan owner', {MN: [("    selesaiG: async () => { if (pgBukanOwner()) return set({ kabar: S.SS_PENGINGAT_OWNER, kabarAwas: true }); ", "    selesaiG: async () => { ")]}),
                        ('tundaG menolak SESUDAH menyusun dokumen', {MN: [("    tundaG: async () => { if (pgBukanOwner()) return set({ kabar: S.SS_PENGINGAT_OWNER, kabarAwas: true }); const p = S.ssPengingat(kini(), lokal()).sumber.find((x) => x.id === st().pilihG); ",
                                                                         "    tundaG: async () => { const p = S.ssPengingat(kini(), lokal()).sumber.find((x) => x.id === st().pilihG); S.susunTundaPengingat(p, waktu()); if (pgBukanOwner()) return set({ kabar: S.SS_PENGINGAT_OWNER, kabarAwas: true }); ")]}),
                        ('waG tanpa penolak bukan owner', {MN: [("    waG: async () => { if (pgBukanOwner()) return set({ kabar: S.SS_PENGINGAT_OWNER, kabarAwas: true }); ", "    waG: async () => { ")]}),
                        ('saklarG tanpa penolak bukan owner', {MN: [("    saklarG: async ({ jenis }) => { if (pgBukanOwner()) return set({ kabar: S.SS_PENGINGAT_ATUR_OWNER, kabarAwas: true }); ", "    saklarG: async ({ jenis }) => { ")]}),
                        ('Atur pengingat terbuka untuk tablet', {MN: [("if (id === 'pengingat' && pgBukanOwner()) return set({ kabar: S.SS_PENGINGAT_ATUR_OWNER, kabarAwas: true }); ", "")]}),
                        ('owner kehilangan tombol (semua akun dianggap hanya melihat)', {MN: [("    const lihat = pgBukanOwner(); const akunPg", "    const lihat = true; const akunPg")]}),
                        ('penolak memakai akun owner saja tanpa melihat akun yang masuk', {MN: [("  const pgBukanOwner = () => !S.ssPengingatOwner(opsi.akun ? opsi.akun() : null);", "  const pgBukanOwner = () => !S.ssPengingatOwner(null);")]}),
                        ('ssPengingatOwner menganggap Penjaga laci owner', {SSL: [("export const ssPengingatOwner = (akun) => !akun || akun.jenis === 'owner';", "export const ssPengingatOwner = (akun) => !akun || akun.jenis === 'owner' || akun.peran === 'ben';")]})]:
            cK, eK = layar_pengingat(gK); basi = eK.startswith('KONTROL BASI'); gagalK = [n for n, okK, _ in cK if not okK] + ([eK] if eK and not basi else [])
            if MN in gK and not basi:   # pemeriksa statis ikut menilai menu.js yang dirusak
                mnR = mnT
                for lama, baru in gK[MN]: mnR = mnR.replace(lama, baru, 1)
                gagalK += statis_k34(mnR)
            print(('KONTROL BASI  ' if basi else 'BERBUNYI ' if gagalK else 'DIAM!!   ') + 'K34: ' + nmK + ' → ' + ((eK if basi else gagalK[0]) if (basi or gagalK) else '-')[:140])
            if basi or not gagalK: kode = 3
        cssT = open(os.path.join(AKAR, CSS_MN), encoding='utf-8').read()
        for nmC, cssR in [('gaya terkunci saklar & penerima tab Aturan dibuang', cssT.replace(ATURAN_LIHAT_CSS + '\n', '', 1)),
                          ('saklar tab Aturan tablet kembali berkursor tangan & bisa diketuk', cssT.replace(ATURAN_LIHAT_CSS, '.pg-aturan.lihat .pg-saklar, .pg-aturan.lihat .seg { opacity: 0.55; }', 1))]:
            gC = ['BASI'] if cssR == cssT else statis_k34_css(cssR)
            print(('KONTROL BASI  ' if gC == ['BASI'] else 'BERBUNYI ' if gC else 'DIAM!!   ') + 'sanggahan K34: ' + nmC + ' → ' + (gC[0][:120] if gC else '-'))
            if not gC or gC == ['BASI']: kode = 3
        for nama, isi in rusak.items():
            if isi == js: print('KONTROL BASI  ' + nama); kode = 3; continue
            l, g = utama(isi)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:120] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = utama(js)
    tL = lokasi_belum_ada(); g = g + ['39b-19: ' + x for x in tL]; l = l + (0 if tL else 1)
    tJ = jalur_menu(); g = g + ['audit P2 jalur Menu: ' + x for x in tJ]; l = l + (0 if tJ else 1)
    tP = pindah_bawaan(); g = g + ['PRM-11: ' + x for x in tP]; l = l + (0 if tP else 1)
    # K34 (owner 2 Des 2026): layar Pengingat ASLI (tablet / karyawan / owner) + penolak sebagai langkah pertama penangan
    cL, eL = layar_pengingat(); g = g + ['K34 layar: ' + n + ' → ' + k for n, okL, k in cL if not okL] + ([eL] if eL else []); l = l + sum(1 for c in cL if c[1])
    tS = statis_k34(); g = g + ['K34 statis: ' + x for x in tS]; l = l + (0 if tS else 1)
    tC = statis_k34_css(); g = g + ['sanggahan K34 statis: ' + x for x in tC]; l = l + (0 if tC else 1)
    print('KOTAK PASIR: %d lulus · %d gagal' % (l, len(g))); [print('   ✗ ' + x) for x in g]
    cad = sorted(glob.glob(os.path.join(AKAR, 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '_arsip-mockup', 'backup-batch-*.json')), key=os.path.basename)
    if cad:
        c = json.load(open(cad[-1], encoding='utf-8')); tgl = os.path.basename(cad[-1]).split('miqbal-')[-1][:10]
        h, e = jalan(kunci_jam(tgl + 'T20:00:00+07:00') + js + '\nvar CAD = ' + json.dumps(c) + ';\n' + ASAP)
        if h is None: print('ASAP DATA TOKO: JSC JATUH ' + e); g.append('asap')
        else:
            print('ASAP DATA TOKO (%s): laci %s · pemasok = mesin: %s · piutang = mesin: %s · tanya %d · %s · pita (%s) = silang: %s · cari "angsa" %d · orang %d kelompok · pengingat: %s · salinan pengingat tablet (sistem-lonceng-T1): %s'
                  % (os.path.basename(cad[-1]), h['laci'], h['pemasokCocok'], h['pelangganCocok'], h['tanya'], h['tertutup'], h['pitaBagian'], h['pitaCocok'], h['cariAngsa'], h['orang'], h['pengingat'], h['salinanTablet']))
            print('ASAP DATA TOKO: berkas cadangan sistem baru memuat %d koleksi · %d catatan · koleksi cadangan lama yang HILANG: %s · yang jumlahnya beda: %s' % (h['koleksiBerkas'], h['dokumenBerkas'], h['hilang'] or 'tidak ada', h['beda'] or 'tidak ada'))
            if not (h['pemasokCocok'] and h['pelangganCocok'] and h['pitaCocok'] and h['tanya'] == 10 and h['laci'] == [3, 4, 9]) or h['hilang'] or h['beda']: g.append('asap: angka layar tidak cocok dengan mesin / berkas cadangan tidak utuh')
            if h['salinanTablet'] != 'sama': g.append('asap sistem-lonceng-T1: Aturan pengingat di atas data toko → salinan tablet ' + h['salinanTablet'])
            pT = h['peranT1']
            print('ASAP DATA TOKO (sistem-lonceng-T1 betulkan): simpan Aturan pengingat di atas Peran asli → riwayat Peran mencatat kolom lama yang isinya sama: %s · kolom bawaan yang baru dimunculkan: %s · sesudah kembali dari server: saklar pajak menulis %s · simpan ulang Peran menambah %d entri riwayat berisi kolom lama (kolom bawaan baru yang dimunculkan: %s)'
                  % (pT['palsu'] or 'tidak ada', pT['muncul'] or 'tidak ada', pT['pajak'], pT['ulang'], pT['ulangMuncul'] or 'tidak ada'))
            if pT['ulang']: print('   ✗ kolom lama yang tercatat ulang: ' + ' | '.join(pT['ulangKolom']))
            if pT['palsu'] or pT['pajak'] != 'pengingat' or pT['ulang'] != 0: g.append('asap sistem-lonceng-T1 betulkan: riwayat Peran palsu / Peran ikut ditimpa ' + json.dumps(pT, ensure_ascii=False))
    sys.exit(2 if g else 0)
