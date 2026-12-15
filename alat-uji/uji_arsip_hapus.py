#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_arsip_hapus.py — 3b (keputusan owner 8 Des 2026): HAPUS PERMANEN nama yang sudah diarsipkan dari daftar Arsip (Katalog harga › Produk arsip).
  · Tanda hapus tinggal di dokumen arsip yang sama (aturanToko/produkArsip): entri bertanda hapus + tanggal, jam, oleh — tidak tampil di Produk arsip,
    tetap menyembunyikan nama itu di semua saringan arsip (rak Jual, katalog harga, katalog HP kasir, Barang masuk, Arsip sekaligus).
  · Saringan TAMBAHAN khusus nama dihapus (dulu tidak membaca arsip): Laporan › Harga beli (kelompok yang semua namanya dihapus; jualannya tetap ikut omzet),
    daftar Stok (daftarBarang: buku nol saja — buku yang berisi lagi tetap tampil), Kelas mutu, Jenis beras, Cari di Menu, Beranda stok minimum.
  · Harga katalognya dibuang + draf/label harganya; jenis beras & kelas mutu TIDAK. Nota, kedatangan, adukan, retur tidak disentuh: laba, neraca, buku stok
    byte-sama.
  · Ditolak SELURUHNYA (dengan sebab & jalan keluar) bila satu saja: belum diarsipkan, buku belum nol (juga buku per ukuran, karung belakang wadah, kemasan
    adukan dibuka), masih di keranjang / nota parkir, pesanan pelanggan belum selesai, order rutin jalan, pesanan ke pemasok menunggu, wadah aktif.
    Dua ketukan; paling banyak AR_HAPUS_MAKS_DOK harga katalog sekali kirim.
  · Pulihkan (Menu › Toko ini › Riwayat & batal › Nama dihapus) = kembali ke Produk arsip, masih diarsipkan; harga katalognya tidak kembali.
  · Layar (statis): Katalog harga memasang centang & "Hapus permanen N" / "YAKIN hapus N nama? KETUK LAGI" dari mesin arsip-logika; penjaga wadah = kode
    arKonteks harga.js yang SAMA (dijalankan di uji ini); Menu punya tab Nama dihapus; Laporan menyebut kelompok yang disembunyikan; gerak + saklar
    tanpa-gerak; rules: produkArsip terbaca staf (tablet), tulisan aturanToko & katalog harga = owner saja (rules TIDAK diubah).
KOTAK PASIR (ANGKA & NAMA CONTOH), jam dikunci 19 Sep 2026 10:00 WIB. ASAP DATA TOKO (baca saja, cadangan terbaru di _privat/): semua nama arsip yang
lolos penjaga dihapus permanen → laba Agu–Des per bulan, neraca tiap akhir bulan, dan buku stok byte-sama; nama yang dihapus (oleh asap ini DAN yang sudah dihapus
owner sebelumnya) hilang dari daftar-daftar itu; yang dihitung "dihapus" cuma hapusan asap ini, daftar diukur sebelum pulihkan. Angka toko hanya dicetak di layar,
tidak pernah ditulis ke repo. ASAP CONTOH (selalu, juga di CI): jalan asap yang sama di kotak pasir yang owner-nya sudah pernah menghapus permanen satu nama.

    python3 alat-uji/uji_arsip_hapus.py            → N lulus · 0 gagal (+ asap data toko bila ada cadangan)
    python3 alat-uji/uji_arsip_hapus.py --kontrol  → logika, jangkar layar, dan kode asap yang dirusak wajib ketahuan (keluar 3 kalau ada yang DIAM / BASI)
"""
import os, re, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_kunci_periode  # noqa: E402  (satu_lingkup)
import uji_arsip_produk  # noqa: E402  (penyusun katalog kasir sistem lama yang terkunci sidik)
import uji_laporan_baru  # noqa: E402  (daftar modul Laporan)
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = list(dict.fromkeys(uji_laporan_baru.MODUL + uji_arsip_produk.MODUL + [
    'baru/js/layar/stok-logika.js', 'baru/js/data/akses.js', 'baru/js/layar/sistem-logika.js', 'baru/js/data/riwayat-setelan.js', 'baru/js/layar/menu-logika.js',
    'baru/js/layar/ringkasan-logika.js', 'baru/js/layar/het-logika.js', 'baru/js/layar/stok-pantau-logika.js', 'baru/js/layar/stok-tempat-logika.js']))
JAM_TETAP = "var __KINI = new Date('2026-09-19T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"
BERKAS = {'harga': 'baru/js/layar/harga.js', 'menu': 'baru/js/layar/menu.js', 'laporan': 'baru/js/layar/laporan.js', 'hcss': 'baru/css/harga.css', 'mcss': 'baru/css/menu.css',
          'tanpa': 'baru/css/tanpa-gerak.css', 'rules': 'firestore.rules', 'akses': 'baru/js/data/akses.js'}


def baris(merk, n, harga, berat=50, **k):
    d = {'id': 'b-' + merk, 'merk': merk, 'satuan': 'karung', 'beratKarung': berat, 'jumlahKarung': n, 'totalKg': n * berat, 'hargaPerKg': harga, 'subtotalHarga': n * berat * harga}
    d.update(k); return d


def jual(i, merk, kg, jenis='karung', tgl='2026-09-15', **k):
    d = {'id': i, 'tanggal': tgl, 'jam': '09:00', 'caraBayar': 'Tunai', 'jenis': jenis, 'merkSumber': merk, 'totalKg': kg, 'hargaTotal': int(kg * 15000), 'hppTotalSaatJual': int(kg * 14000)}
    if jenis == 'karung': d.update({'jumlahKarung': kg / 50, 'beratKarungAcuan': 50})
    d.update(k); return d


NOL = ['Dipesan', 'Rutin', 'Keranjang', 'Parkir', 'Ditunggu', 'Wadahan', 'Langsung', 'Pandan', 'Belakang']   # tiap nama satu karung, habis terjual
KOTAK = {
  'batchMasuk': [{'id': 'b1', 'tanggal': '2026-09-05', 'jam': '08:00', 'pemasok': 'PEMASOK CONTOH', 'caraBayar': 'tunai', 'biayaBongkar': 0,
                  'merkList': [baris('Angsa', 10, 13000), baris('Lama', 2, 14000), baris('Lama 25 kg', 1, 14000, 25, indukUkuran='Lama'), baris('Biru · Royal', 1, 15000),
                               baris('Hijau · Royal', 2, 15200), baris('Sisa', 1, 14000)] + [baris(m, 1, 14000) for m in NOL]
                               + [baris('Karung belakang W1 · Belakang', 1, 14000, karungBelakang='W1', merkAsal='Belakang'), baris('Adukan Kembang 10 kg', 1, 14000, 10, bukuAdukan='Kembang|10')]},
                 {'id': 'b2', 'tanggal': '2026-09-12', 'jam': '08:00', 'pemasok': 'PEMASOK CONTOH', 'caraBayar': 'tunai', 'biayaBongkar': 0, 'merkList': [baris('Lama', 1, 14500)]}],
  'produksiKemasan': [{'id': 'p1', 'tanggal': '2026-09-11', 'namaProduk': 'Kembang', 'ukuranKemasan': 5, 'jumlahUnit': 10, 'hppPerUnit': 66000, 'merkSumber': 'Angsa', 'kgDipakai': 50, 'sumberList': [{'merk': 'Angsa', 'kg': 50}]},
                      {'id': 'p2', 'tanggal': '2026-09-11', 'namaProduk': 'Kembang', 'ukuranKemasan': 10, 'jumlahUnit': 5, 'hppPerUnit': 132000, 'merkSumber': 'Angsa', 'kgDipakai': 50, 'sumberList': [{'merk': 'Angsa', 'kg': 50}]}],
  'penjualan': [jual('j1', 'Lama', 150), jual('j2', 'Lama 25 kg', 25, jumlahKarung=1, beratKarungAcuan=25), jual('j3', 'Biru · Royal', 50), jual('j4', 'Hijau · Royal', 50), jual('j5', 'Angsa', 50),
                jual('j6', 'Sisa', 20, jenis='literan')] + [jual('jn' + str(i), m, 50) for i, m in enumerate(NOL)]
               + [jual('jk1', None, 50, jenis='kemasan', namaProduk='Kembang', ukuranKemasan=5, jumlahUnit=10), jual('jk2', None, 50, jenis='kemasan', namaProduk='Kembang', ukuranKemasan=10, jumlahUnit=5)],
  'katalogHargaKarung': [{'id': m, 'merk': m, 'hargaPerKg': 15500} for m in ['Angsa', 'Lama', 'Biru · Royal', 'Hijau · Royal', 'Sisa'] + NOL],
  'katalogHargaKemasan': [{'id': 'kembang_5kg', 'merk': 'Kembang', 'ukuran': 5, 'hargaPerUnit': 75000}, {'id': 'kembang_10kg', 'merk': 'Kembang', 'ukuran': 10, 'hargaPerUnit': 146000},
                          {'id': 'lama_50kg', 'merk': 'Lama', 'ukuran': 50, 'hargaPerUnit': 750000}],
  'katalogHargaLiteran': [{'id': 'Lama', 'merk': 'Lama', 'hargaPerLiter': 12500}, {'id': 'Angsa', 'merk': 'Angsa', 'hargaPerLiter': 12000}],
  'aturanToko': [{'id': 'hargaLabel', 'daftar': [{'k': 'Lama|S', 'lama': 14800, 'tanggal': '2026-09-12'}, {'k': 'Angsa|S', 'lama': 13800, 'tanggal': '2026-09-12'}]},
                 {'id': 'hargaDraf', 'draf': {'Lama|L': 13000, 'Angsa|S': 14100}}, {'id': 'het', 'peta': {'Lama': 'medium', 'Angsa': 'medium'}},
                 {'id': 'produkArsip', 'tanggal': '2026-09-16', 'jam': '08:00', 'daftar': [{'kunci': 'K:Sisa', 'jenis': 'beras', 'nama': 'Sisa', 'tanggal': '2026-09-16', 'jam': '08:00'}]}],
  'pengaturan': [{'id': 'jenisBeras', 'peta': {'Lama': 'IR64', 'Angsa': 'IR64'}}, {'id': 'tempatSimpan', 'peta': {'K:Lama': 'Rak Contoh', 'M:Kembang|5': 'Rak Contoh', 'K:Angsa': 'Rak Contoh'}}],
  'pesanan': [{'id': 'ps1', 'tanggal': '2026-09-18', 'namaPelanggan': 'Pelanggan Contoh', 'status': 'baru', 'baris': [{'jalur': 'karung', 'kunci': 'Dipesan', 'berat': 50, 'nama': 'Dipesan 50 kg', 'jumlah': 1, 'satuan': 'karung', 'kg': 50}]},
              {'id': 'ps2', 'tanggal': '2026-09-10', 'namaPelanggan': 'Pelanggan Contoh', 'status': 'dibayar', 'baris': [{'jalur': 'karung', 'kunci': 'Lama', 'berat': 50, 'nama': 'Lama 50 kg', 'jumlah': 1, 'satuan': 'karung', 'kg': 50}]}],
  'orderRutin': [{'id': 'or1', 'namaPelanggan': 'Langganan Contoh', 'aktif': True, 'ulang': 'mingguan', 'hari': 1, 'mulai': '2026-09-01', 'baris': [{'jalur': 'karung', 'kunci': 'Rutin', 'berat': 50, 'nama': 'Rutin 50 kg', 'jumlah': 1, 'satuan': 'karung', 'kg': 50}]},
                 {'id': 'or2', 'namaPelanggan': 'Langganan Contoh', 'aktif': False, 'ulang': 'mingguan', 'hari': 2, 'mulai': '2026-09-01', 'baris': [{'jalur': 'karung', 'kunci': 'Lama', 'berat': 50, 'nama': 'Lama 50 kg', 'jumlah': 1, 'satuan': 'karung', 'kg': 50}]}],
  'pesananPemasok': [{'id': 'pp1', 'tanggal': '2026-09-16', 'pemasok': 'PEMASOK CONTOH', 'status': 'menunggu', 'baris': [{'merk': 'Ditunggu', 'karung': 2, 'berat': 50, 'kg': 100}]},
                     {'id': 'pp2', 'tanggal': '2026-09-10', 'pemasok': 'PEMASOK CONTOH', 'status': 'menunggu', 'baris': [{'merk': 'Lama', 'karung': 1, 'berat': 50, 'kg': 50}]}],
  # wadah literan Angsa disamakan 18 Sep: isinya 10 kg Angsa + 3 kg Wadahan (kode arKonteks harga.js yang membacanya)
  'wadahLiteran': [{'id': 'wl1', 'tanggal': '2026-09-18', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'Angsa', 'komposisi': {'Angsa': 10, 'Wadahan': 3}}],
}

# bagian 5: nama kemasan jadi = nama beras. Mawar 3 karung (50 kg jadi 1 kemasan Mawar 50 kg, terjual) → buku beras 100 kg; Melati 1 karung jadi 2 kemasan
# Melati 25 kg, terjual → beras & kemasan nol.
KASUS5 = [{'koleksi': 'batchMasuk', 'data': {'id': 'b5', 'tanggal': '2026-09-13', 'jam': '08:00', 'pemasok': 'PEMASOK CONTOH', 'caraBayar': 'tunai', 'biayaBongkar': 0,
                                            'merkList': [baris('Mawar', 3, 14000), baris('Melati', 1, 14000)]}},
          {'koleksi': 'produksiKemasan', 'data': {'id': 'p5a', 'tanggal': '2026-09-14', 'namaProduk': 'Mawar', 'ukuranKemasan': 50, 'jumlahUnit': 1, 'hppPerUnit': 694000, 'merkSumber': 'Mawar', 'kgDipakai': 50, 'sumberList': [{'merk': 'Mawar', 'kg': 50}]}},
          {'koleksi': 'produksiKemasan', 'data': {'id': 'p5b', 'tanggal': '2026-09-14', 'namaProduk': 'Melati', 'ukuranKemasan': 25, 'jumlahUnit': 2, 'hppPerUnit': 347000, 'merkSumber': 'Melati', 'kgDipakai': 50, 'sumberList': [{'merk': 'Melati', 'kg': 50}]}},
          {'koleksi': 'penjualan', 'data': jual('j5a', None, 50, jenis='kemasan', namaProduk='Mawar', ukuranKemasan=50, jumlahUnit=1)},
          {'koleksi': 'penjualan', 'data': jual('j5b', None, 50, jenis='kemasan', namaProduk='Melati', ukuranKemasan=25, jumlahUnit=2)},
          {'koleksi': 'katalogHargaKarung', 'data': {'id': 'Mawar', 'merk': 'Mawar', 'hargaPerKg': 15500}},
          {'koleksi': 'katalogHargaKarung', 'data': {'id': 'Melati', 'merk': 'Melati', 'hargaPerKg': 15500}},
          {'koleksi': 'katalogHargaKemasan', 'data': {'id': 'mawar_50kg', 'merk': 'Mawar', 'ukuran': 50, 'hargaPerUnit': 742000}},
          {'koleksi': 'katalogHargaKemasan', 'data': {'id': 'melati_25kg', 'merk': 'Melati', 'ukuran': 25, 'hargaPerUnit': 371000}}]

SKENARIO = bundel_baru.TIMBANG_PAS + r"""
var gagal = [], lulus = 0; var J = JSON.stringify;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 600) : '')); }
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
var nId = 9000; var W = { tanggal: '2026-09-19', jam: '10:00', kini: '2026-09-19T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var s = keadaanAwal(); sinkronKeranjang(s);
var uRak = function () { var r = susunRak(s); return [].concat(r.karung, r.literan, r.repack, r.kemasan).map(function (c) { return c.jalur + ':' + c.kunci; }); };
var uHarga = function () { return hgSemua(new Date(Date.now())).baris.map(function (b) { return b.k; }); };
var uTerapkan = function (r) { terapkanKeCache((r && r.dokumen) || []); if (r && r.hapus) terapkanKeCache(r.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); return r; };
var uLaporan = function () { return J({ sep: hitungLabaBersihRentang('2026-09-01', '2026-09-30'), stok: hitungStokKarungPerMerk(), kem: hitungStokKemasan(), neraca: hitungNeraca() }); };
var uBuku = function () { return daftarBarang().map(function (b) { return b.jenis + ':' + b.kunci; }); };
var uHb = function () { return lpHargaBeli('2026-09-01', '2026-09-30', 'laris'); };
var uHbNama = function (H) { return H.baris.map(function (r) { return r.nama; }); };
var uCari = function (q) { return susunCari(new Date(Date.now()), q, function () { return []; }).hasil.filter(function (x) { return x.jenis === 'merek'; }).map(function (x) { return x.judul; }); };
var uHpp = function () { return kartuHpp().kartu.map(function (k) { return k.merk; }).concat(garisWaktu().map(function (g) { return 'garis:' + g.merk; })); };
var uHet = function () { return hetKatalog(hgSemua(new Date(Date.now()))).tidakDipakai; };
var uSmN = function () { var x = susunPerhatian().find(function (p) { return /^Di bawah stok minimum/.test(p.teks); }); return x ? parseInt(x.nilai, 10) : 0; };
// penjaga wadah = kode arKonteks harga.js yang SAMA (disisipkan oleh pengujinya; WB.* = fungsi wadah-bernama di bundel)
""" + "%%AR_KONTEKS%%" + r"""
var KX = arKonteks();
// konteks contoh: Wadahan ada di isi wadah W1, Langsung ditandai owner literan langsung, Pandan = nama wadah
var KC = { wadah: function () { return ['W1', 'Pandan']; }, wadahBerisi: function (m) { return m === 'Wadahan' ? ['W1'] : []; }, literanLangsung: function () { return ['Langsung']; } };

// ---- 0 · arsipkan nama-nama contoh (jalan B3 yang sudah ada)
var A0 = arSusunArsipBanyak(['K:Lama', 'K:Biru · Royal', 'M:Kembang|5', 'M:Kembang|10'].concat(""" + json.dumps(['K:' + m for m in NOL]) + r"""), W);
ok('persiapan: 13 nama contoh habis diarsipkan sekaligus', !A0.tolak && (A0.diarsip || []).length === 13, J(A0.tolak || A0.dilewati));
uTerapkan(A0);
var lap0 = uLaporan(); var nJual0 = cacheMentah('penjualan').length; var H0 = uHb(); var B0 = uBuku(); var sm0 = uSmN(); var HP0 = uHpp(); var HT0 = uHet();

// ---- 1 · penjaga: sebab & jalan keluar
var PH = function (k, X) { return arPenghalangHapus(k, X || KC); };
ok('Lama (diarsipkan, buku nol termasuk buku 25 kg-nya; pesanan lama sudah dibayar, order rutin berhenti, pesanan pemasok sudah datang) → BOLEH dihapus', PH('K:Lama').length === 0, J(PH('K:Lama')));
// buku per UKURAN 'Lama 25 kg' (induk Lama; chip raknya berkunci nama buku itu, harganya dari katalog Lama — temuan peninjau 3b): pesanan, order rutin,
// keranjang, nota parkir, dan isi wadah yang memegangnya ikut menghalangi Lama
var bU = { jalur: 'karung', kunci: 'Lama 25 kg', berat: 25, nama: 'Lama 25 kg', jumlah: 1, satuan: 'karung', kg: 25 }; var tU = { trx: { jenis: 'karung', merkSumber: 'Lama 25 kg', totalKg: 25, jumlahKarung: 1, beratKarungAcuan: 25 } };
terapkanKeCache([{ koleksi: 'pesanan', data: { id: 'ps3', tanggal: '2026-09-18', namaPelanggan: 'Pelanggan Contoh', status: 'baru', baris: [bU] } }]); var PU1 = PH('K:Lama');
terapkanKeCache([{ koleksi: 'pesanan', hapus: 'ps3' }, { koleksi: 'orderRutin', data: { id: 'or3', namaPelanggan: 'Langganan Contoh', aktif: true, ulang: 'mingguan', hari: 3, mulai: '2026-09-01', baris: [bU] } }]); var PU2 = PH('K:Lama');
terapkanKeCache([{ koleksi: 'orderRutin', hapus: 'or3' }]); setelKeranjang([tU], []); var PU3 = PH('K:Lama'); setelKeranjang([], [{ beku: { items: [tU] } }]); var PU4 = PH('K:Lama'); setelKeranjang([], []);
var PU5 = PH('K:Lama', { wadahBerisi: function (m) { return m === 'Lama 25 kg' ? ['W2'] : []; } });
ok('buku per ukuran Lama 25 kg di pesanan belum selesai / order rutin jalan / keranjang / nota parkir / isi wadah → Lama tertahan dengan sebabnya; sesudah dibereskan boleh lagi',
  /pesanan Pelanggan Contoh yang belum selesai/.test(J(PU1)) && /order rutin Langganan Contoh/.test(J(PU2)) && /keranjang Jual/.test(J(PU3)) && /nota yang diparkir/.test(J(PU4)) && /isi wadah W2 masih memuat/.test(J(PU5)) && PH('K:Lama').length === 0, J([PU1, PU2, PU3, PU4, PU5]));
ok('Angsa belum diarsipkan & bukunya 350 kg → dua sebab, dengan jalan keluarnya', PH('K:Angsa').length === 2 && /belum diarsipkan — arsipkan dulu/.test(PH('K:Angsa')[0]) && /bukunya belum nol \(350 kg\) — cocokkan dulu di Stok › Cocokkan/.test(PH('K:Angsa')[1]), J(PH('K:Angsa')));
ok('Sisa diarsipkan tapi bukunya berisi 30 kg (mis. retur nota lama) → ditolak, sisanya disebut', /bukunya belum nol \(30 kg\)/.test(J(PH('K:Sisa'))), J(PH('K:Sisa')));
ok('Belakang: bukunya sendiri nol TAPI karung di belakang wadah W1 masih 50 kg → ditolak, buku itu disebut', /Karung belakang W1 · Belakang 50 kg/.test(J(PH('K:Belakang'))), J(PH('K:Belakang')));
ok('Kembang 10 kg: 0 unit TAPI kemasan adukan yang dibuka masih 10 kg → ditolak', /Adukan Kembang 10 kg 10 kg/.test(J(PH('M:Kembang|10'))), J(PH('M:Kembang|10')));
ok('Dipesan ada di pesanan pelanggan yang belum selesai → ditolak, nama pelanggan & Jual › Pesanan disebut', /pesanan Pelanggan Contoh yang belum selesai — selesaikan atau ubah pesanannya dulu \(Jual › Pesanan\)/.test(J(PH('K:Dipesan'))), J(PH('K:Dipesan')));
ok('Rutin ada di order rutin yang jalan → ditolak', /order rutin Langganan Contoh — ubah barisnya atau hentikan jadwalnya/.test(J(PH('K:Rutin'))), J(PH('K:Rutin')));
ok('Ditunggu ada di pesanan ke pemasok yang belum datang → ditolak (Belanja)', /pesanan ke PEMASOK CONTOH yang menunggu datang — batalkan atau tandai datang dulu/.test(J(PH('K:Ditunggu'))), J(PH('K:Ditunggu')));
ok('wadah aktif: isi W1 memuat Wadahan · Langsung ditandai literan langsung · Pandan = nama wadah → ditolak dengan sebab masing-masing',
  /isi wadah W1 masih memuat beras ini/.test(J(PH('K:Wadahan'))) && /literan langsung/.test(J(PH('K:Langsung'))) && /nama wadah literan/.test(J(PH('K:Pandan'))), J([PH('K:Wadahan'), PH('K:Langsung'), PH('K:Pandan')]));
ok('nama wadah: kalimatnya menyebut sebab (harga liter wadah ikut terbuang) DAN jalan keluarnya (ganti nama wadah di Stok › Wadah literan, atau biarkan di arsip)',
  /harga liter wadahnya tersimpan atas nama ini \(ikut terbuang kalau dihapus\) — ganti dulu nama wadahnya di Stok › Wadah literan › rincian wadah Pandan › ganti nama wadah, atau biarkan nama ini di arsip/.test(J(PH('K:Pandan'))), J(PH('K:Pandan')));
var uTanpaArah = function (D) { return [].concat.apply([], D.map(function (x) { return x.sebabHapus; })).filter(function (t) { return !/ — .*(dulu|biarkan)/.test(t); }); };
ok('SETIAP sebab yang ditulis di baris Produk arsip menyebut jalan keluarnya (" — … dulu / biarkan …")', uTanpaArah(arRingkasHapus(KC)).length === 0 && arRingkasHapus(KC).some(function (x) { return x.kunci === 'K:Pandan' && x.sebabHapus.length; }), J(uTanpaArah(arRingkasHapus(KC))));
setelKeranjang([{ trx: { jenis: 'karung', merkSumber: 'Keranjang', totalKg: 50 } }, { trx: { jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5 } }], [{ beku: { items: [{ trx: { jenis: 'literan', merkSumber: 'Parkir', totalKg: 2 } }] } }]);
ok('keranjang aktif (karung & kemasan) dan nota parkir di perangkat ini → ditolak', /masih ada di keranjang Jual/.test(J(PH('K:Keranjang'))) && /masih ada di keranjang Jual/.test(J(PH('M:Kembang|5'))) && /nota yang diparkir/.test(J(PH('K:Parkir'))), J([PH('K:Keranjang'), PH('K:Parkir')]));
setelKeranjang([], []);
ok('sesudah keranjang & parkir kosong: Keranjang, Parkir, Kembang 5 kg boleh', PH('K:Keranjang').length === 0 && PH('K:Parkir').length === 0 && PH('M:Kembang|5').length === 0, J([PH('K:Keranjang'), PH('M:Kembang|5')]));
ok('penjaga wadah dari KODE harga.js (arKonteks): wadah Angsa yang isinya memuat 3 kg Wadahan menghalangi Wadahan; Langsung (tanpa tanda owner) & Pandan (bukan nama wadah) boleh',
  J(PH('K:Wadahan', KX)) === J(['isi wadah Angsa masih memuat beras ini — cocokkan atau kosongkan wadahnya dulu (Stok › Wadah literan)']) && PH('K:Langsung', KX).length === 0 && PH('K:Pandan', KX).length === 0, J([PH('K:Wadahan', KX), PH('K:Langsung', KX)]));

// ---- 2 · ditolak seluruhnya, dua ketukan, batas sekali kirim
var R2 = arSusunHapusPermanen(['K:Lama', 'K:Dipesan'], W, true, KC, 'Owner Contoh');
ok('satu saja terhalang (Dipesan) → SELURUHNYA ditolak walau yakin, Lama tidak ikut terhapus', !!R2.tolak && !R2.dokumen && !R2.hapus && /Dipesan: masih ada di pesanan/.test(R2.tolak) && J(R2.terhalang) === J(['K:Dipesan']), J(R2));
var R2a = arSusunHapusPermanen(['K:Lama', 'K:Biru · Royal', 'M:Kembang|5', 'K:Lama'], W, false, KC, 'Owner Contoh');
ok('ketukan pertama → ditanya (perluYakin), 3 nama (centang ganda sekali), harga katalog yang akan dibuang disebut', R2a.perluYakin === true && /MENGHAPUS PERMANEN 3 nama/.test(R2a.tolak) && /5 harga katalognya dibuang/.test(R2a.tolak), J(R2a));
var R2b = arSusunHapusPermanen(['K:Lama', 'K:Biru · Royal', 'M:Kembang|5'], W, true, KC, 'Owner Contoh');
var ar2 = (R2b.dokumen || []).find(function (d) { return d.data.id === 'produkArsip'; }); var ent = function (k) { return ar2 ? ar2.data.daftar.find(function (x) { return x.kunci === k; }) : null; };
ok('ketukan kedua: entri arsip DITANDAI (bukan dibuang) hapus + tanggal, jam, oleh; entri lain utuh',
  !!ar2 && ar2.data.daftar.length === 14 && ent('K:Lama').hapus === true && ent('K:Lama').hapusTanggal === '2026-09-19' && ent('K:Lama').hapusJam === '10:00' && ent('K:Lama').hapusOleh === 'Owner Contoh' && ent('K:Lama').tanggal === '2026-09-19'
  && ent('M:Kembang|5').hapus === true && ent('K:Sisa').hapus === undefined && ent('K:Dipesan').hapus === undefined, J(ar2));
ok('harga katalognya dibuang: per kg Lama & Biru · Royal, per liter Lama, karung 50 kg Lama, Kembang 5 kg — Kembang 10 kg & Angsa tetap',
  J((R2b.hapus || []).map(function (x) { return x.koleksi + '/' + x.id; }).sort()) === J(['katalogHargaKarung/Biru · Royal', 'katalogHargaKarung/Lama', 'katalogHargaKemasan/kembang_5kg', 'katalogHargaKemasan/lama_50kg', 'katalogHargaLiteran/Lama']), J(R2b.hapus));
var drf = (R2b.dokumen || []).find(function (d) { return d.data.id === 'hargaDraf'; }), lbl = (R2b.dokumen || []).find(function (d) { return d.data.id === 'hargaLabel'; });
ok('draf & label harga nama itu dibuang (nama lain tetap); jenis beras TIDAK disentuh; tidak ada catatan bertanggal; jejak hapus menyebut namanya',
  !!drf && J(drf.data.draf) === J({ 'Angsa|S': 14100 }) && !!lbl && J(lbl.data.daftar.map(function (x) { return x.k; })) === J(['Angsa|S']) && !(R2b.dokumen || []).some(function (d) { return d.koleksi !== 'aturanToko'; })
  && /hapus permanen nama arsip: Lama, Biru · Royal, Kembang 5 kg/.test(R2b.jejakHapus) && /3 nama dihapus permanen/.test(R2b.patch.kabar), J(R2b.dokumen));
terapkanKeCache([{ koleksi: 'katalogHargaKarung', data: { id: 'Banyak', merk: 'Banyak', hargaPerKg: 15000 } }].concat(Array.apply(null, Array(121)).map(function (_, i) { return { koleksi: 'katalogHargaKemasan', data: { id: 'banyak_' + i, merk: 'Banyak', ukuran: i + 1, hargaPerUnit: 1000 } }; })));
uTerapkan(arSusunArsipBanyak(['K:Banyak'], W)); var R2c = arSusunHapusPermanen(['K:Banyak'], W, true, KC, 'Owner Contoh');
ok('lebih dari ' + AR_HAPUS_MAKS_DOK + ' harga katalog sekali hapus → ditolak (satu kiriman muat), tidak ada yang dibuang', AR_HAPUS_MAKS_DOK === 120 && !!R2c.tolak && /Terlalu banyak sekali hapus: 122 harga katalog/.test(R2c.tolak) && !R2c.hapus, J(R2c.tolak));
uTerapkan(arSusunPulih('K:Banyak', W)); terapkanKeCache([{ koleksi: 'katalogHargaKarung', hapus: 'Banyak' }].concat(Array.apply(null, Array(121)).map(function (_, i) { return { koleksi: 'katalogHargaKemasan', hapus: 'banyak_' + i }; })));

// ---- 3 · sesudah hapus permanen
ok('sebelum: Lama di Laporan › Harga beli (kelompok sendiri, naik dari pemasok), di Stok (buku nol, masih laku), di Beranda stok minimum, Kelas mutu, Jenis beras, Cari',
  uHbNama(H0).indexOf('Lama') >= 0 && H0.naik.some(function (x) { return x.nama === 'Lama'; }) && B0.indexOf('karung:Lama') >= 0 && B0.indexOf('karung:Lama 25 kg') >= 0 && B0.indexOf('kemasan:Kembang|5') >= 0 && sm0 > 0
  && kmDaftar().baris.some(function (b) { return b.merk === 'Lama'; }) && jbDaftar().baris.some(function (b) { return b.merk === 'Lama'; }) && uCari('Lama').indexOf('Lama') >= 0 && H0.tanpaKelas.indexOf('Biru · Royal') >= 0, J([uHbNama(H0), B0, H0.tanpaKelas]));
// Stok › Cocokkan (tumpukan & kemasan), Jual › Retur tanpa nota (pil karung & kemasan), Stok › Kartu stok (pilihan & cari), Stok › Tempat (temuan peninjau 3b)
var uCocok = function () { return barangCocok('tumpukan').map(function (b) { return 'T:' + b.nama; }).concat(barangCocok('kemasan').map(function (b) { return 'M:' + b.nama; })); };
var uRetur = function () { var D = daftarBarangRetur(); return D.karung.map(function (x) { return x.kunci; }).concat(D.kemasan.map(function (x) { return 'M:' + x.kunci; })); };
var uKartu = function () { return sgDaftarKartu().map(function (x) { return x.kunci; }); };
var uTempat = function () { return barangTempat().map(function (b) { return b.kunci; }); };
var L0 = { cocok: uCocok(), retur: uRetur(), kartu: uKartu(), tempat: uTempat() };
var uTanpa = function (a, re) { return J(a.filter(function (x) { return !re.test(x); })); };
ok('sebelum: Lama, Lama 25 kg, Biru · Royal, Kembang 5 kg ada di Cocokkan, Retur tanpa nota, Kartu stok, dan Tempat (Lama & Kembang 5 kg bertempat)',
  ['T:Lama', 'T:Lama 25 kg', 'T:Biru · Royal', 'M:Kembang 5 kg'].every(function (x) { return L0.cocok.indexOf(x) >= 0; }) && ['Lama|50', 'Lama 25 kg|25', 'Biru · Royal|50', 'M:Kembang|5'].every(function (x) { return L0.retur.indexOf(x) >= 0; })
  && ['Lama', 'Lama 25 kg', 'Biru · Royal'].every(function (x) { return L0.kartu.indexOf(x) >= 0; }) && L0.tempat.indexOf('K:Lama') >= 0 && L0.tempat.indexOf('M:Kembang|5') >= 0, J(L0));
uTerapkan(R2b);
var L1 = { cocok: uCocok(), retur: uRetur(), kartu: uKartu(), tempat: uTempat() };
ok('sesudah: Stok › Cocokkan (tumpukan & kemasan) tanpa nama yang dihapus (buku nol); nama lain sama', J(L1.cocok) === uTanpa(L0.cocok, /^T:(Lama|Lama 25 kg|Biru · Royal)$|^M:Kembang 5 kg$/), J(L1.cocok));
ok('sesudah: Jual › Retur tanpa nota (pil karung & kemasan) tanpa nama yang dihapus; nama lain sama', J(L1.retur) === uTanpa(L0.retur, /^(Lama|Lama 25 kg|Biru · Royal)\|\d+$|^M:Kembang\|5$/), J(L1.retur));
ok('sesudah: Stok › Kartu stok (pilihan & cari) tanpa buku nol nama yang dihapus; buku lain sama', J(L1.kartu) === uTanpa(L0.kartu, /^(Lama|Lama 25 kg|Biru · Royal)$/), J(L1.kartu));
ok('sesudah: Stok › Tempat tanpa Lama & Kembang 5 kg walau petanya masih menyebut tempat; Angsa tetap', J(L1.tempat) === uTanpa(L0.tempat, /^K:Lama$|^M:Kembang\|5$/) && L1.tempat.indexOf('K:Angsa') >= 0 && petaTempat()['K:Lama'] === 'Rak Contoh', J(L1.tempat));
var AT = susunAturTempat({ daftar: aturTempat().daftar.filter(function (t) { return t.nama !== 'Rak Contoh'; }), batasTumpuk: '' }, W);
var ATy = susunAturTempat({ daftar: aturTempat().daftar.filter(function (t) { return t.nama !== 'Rak Contoh'; }), batasTumpuk: '', yakin: true }, W);
var ptAT = ((ATy.dokumen || []).find(function (d) { return d.data.id === 'tempatSimpan'; }) || { data: { peta: null } }).data.peta;
ok('Atur tempat: membuang "Rak Contoh" cuma menanyakan Angsa (nama yang dihapus tidak disebut), tapi peta Lama & Kembang 5 kg IKUT dibersihkan — tempatnya tidak hidup lagi dari peta',
  AT.perluYakin === true && /masih berisi 1 barang \(Angsa\)/.test(AT.tolak) && !!ptAT && J(ptAT) === '{}' && /1 barang jadi tanpa tempat/.test(ATy.patch.kabar), J([AT.tolak, ptAT, ATy.patch && ATy.patch.kabar]));
ok('sesudah: Produk arsip tanpa ketiganya (11 nama); daftar Nama dihapus berisi ketiganya; arsip sekaligus & rak Jual tetap tanpa mereka',
  arRingkas().length === 11 && !arRingkas().some(function (x) { return /^K:Lama$|Biru|Kembang\|5/.test(x.kunci); }) && J(arRingkasDihapus().map(function (x) { return x.kunci; }).sort()) === J(['K:Biru · Royal', 'K:Lama', 'M:Kembang|5'])
  && arJumlahArsip() === 11 && !uRak().some(function (x) { return /:Lama$|Biru|Kembang\|5/.test(x); }) && !arSemua(new Date(Date.now()), 30).some(function (x) { return /^K:Lama$|Biru|Kembang\|5/.test(x.kunci); }), J(uRak()));
ok('sesudah: katalog harga & katalog HP kasir tanpa mereka; Barang masuk tidak menawarkannya', !uHarga().some(function (k) { return /^Lama\||^Biru|^Kembang\|K5$/.test(k); })
  && !kkIsi().merkKarung.some(function (m) { return m.merk === 'Lama' || m.merk === 'Biru · Royal'; }) && !kkIsi().kemasan.some(function (k) { return k.kunci === 'Kembang|5'; }) && calonMerkMasuk().indexOf('Lama') < 0, J(uHarga()));
var H1 = uHb(); var B1 = uBuku();
ok('Laporan › Harga beli: kelompok Lama (Lama + buku 25 kg-nya) HILANG, juga dari "Naik dari pemasok" & "tanpa kelas"; kelompok Royal TETAP (Hijau · Royal masih hidup)',
  uHbNama(H1).indexOf('Lama') < 0 && !H1.naik.some(function (x) { return x.nama === 'Lama'; }) && uHbNama(H1).indexOf('tanpa kelas · Royal') >= 0 && H1.tanpaKelas.indexOf('Biru · Royal') < 0 && H1.tanpaKelas.indexOf('Hijau · Royal') >= 0, J([uHbNama(H1), H1.tanpaKelas]));
var omLama = H0.baris.find(function (r) { return r.nama === 'Lama'; }).jual.omzet;
ok('Laporan › Harga beli: jualan kelompok yang disembunyikan tetap ikut omzet & disebut (Σ kelompok + di luar varian + nama dihapus = omzet)',
  H1.dihapus.n === 1 && H1.dihapus.omzet === omLama && omLama > 0 && /1 kelompok yang semua namanya sudah dihapus permanen/.test(H1.dihapusTeks) && H1.total === H0.total && H1.luar === H0.luar, J([H1.dihapus, H1.dihapusTeks]));
ok('Stok (daftarBarang → Gudang, Dasbor, stok minimum, cek pesanan): Lama, Lama 25 kg, Kembang 5 kg (buku nol) hilang; nama lain sama', B1.indexOf('karung:Lama') < 0 && B1.indexOf('karung:Lama 25 kg') < 0 && B1.indexOf('kemasan:Kembang|5') < 0 && B1.indexOf('karung:Biru · Royal') < 0
  && J(B0.filter(function (x) { return !/^karung:Lama$|^karung:Lama 25 kg$|^kemasan:Kembang\|5$|^karung:Biru · Royal$/.test(x); })) === J(B1), J(B1));
ok('Beranda stok minimum (berkurang), Kelas mutu, Jenis beras, Cari di Menu: tanpa nama yang dihapus; jenis berasnya tetap tersimpan', uSmN() < sm0 && !kmDaftar().baris.some(function (b) { return b.merk === 'Lama' || b.merk === 'Biru · Royal'; })
  && !jbDaftar().baris.some(function (b) { return b.merk === 'Lama'; }) && jbDaftar().baris.some(function (b) { return b.merk === 'Angsa'; }) && uCari('Lama').length === 0 && uCari('Kembang').indexOf('Kembang 5 kg') < 0 && uCari('Kembang').indexOf('Kembang 10 kg') >= 0 && ambilPetaJenisBeras().Lama === 'IR64', J([uCari('Lama'), uCari('Kembang'), sm0, uSmN()]));
ok('laba September, buku stok, kemasan, neraca BYTE-SAMA; tidak ada nota yang berubah', uLaporan() === lap0 && cacheMentah('penjualan').length === nJual0);
ok('Stok › HPP (kartu modal & garis waktu): Lama & Biru · Royal ada sebelum, hilang sesudah; nama lain sama', HP0.indexOf('Lama') >= 0 && HP0.indexOf('garis:Lama') >= 0 && HP0.indexOf('Biru · Royal') >= 0
  && uHpp().indexOf('Lama') < 0 && uHpp().indexOf('garis:Lama') < 0 && uHpp().indexOf('Biru · Royal') < 0 && J(HP0.filter(function (m) { return !/^(garis:)?(Lama|Lama 25 kg|Biru · Royal)$/.test(m); })) === J(uHpp()), J([HP0, uHpp()]));
ok('HET: pemetaan Lama (diarsipkan, tanpa baris katalog) ditagih "lepas" sebelum; sesudah dihapus permanen tidak lagi (setelannya tetap)', HT0.indexOf('Lama') >= 0 && uHet().indexOf('Lama') < 0 && hetAtur().peta.Lama === 'medium', J([HT0, uHet()]));
// buku nama yang dihapus berisi lagi (mis. retur nota lama) → tampil lagi di Stok supaya stok tidak bersembunyi; rak Jual tetap menyembunyikan (arsip)
terapkanKeCache([{ koleksi: 'penyesuaianStok', data: { id: 'ps-uji', tanggal: '2026-09-19', merk: 'Lama', selisihKg: 5 } }]);
ok('buku Lama berisi lagi 5 kg → tampil lagi di daftar Stok, Cocokkan, dan Kartu stok; rak Jual tetap tanpa Lama', uBuku().indexOf('karung:Lama') >= 0 && uCocok().indexOf('T:Lama') >= 0 && uKartu().indexOf('Lama') >= 0
  && !uRak().some(function (x) { return /:Lama$/.test(x); }), J(uBuku()));
terapkanKeCache([{ koleksi: 'penyesuaianStok', hapus: 'ps-uji' }]);
ok('hapus permanen lagi nama yang sudah dihapus → ditolak (sudah dihapus permanen)', /sudah dihapus permanen/.test(arSusunHapusPermanen(['K:Lama'], W, true, KC, 'x').tolak || ''));

// ---- 4 · nama yang dihapus datang lagi lewat Barang masuk · pulihkan dari Menu
var M4 = susunSimpanMasuk({ id: null, tanggal: '2026-09-19', pemasok: 'PEMASOK CONTOH', caraBayar: 'tunai', bongkar: '', alasan: '', baris: [{ merk: 'Biru · Royal', jumlahKarung: '1', beratKarung: 50, hargaPerKg: '15000' }] }, W, true);
ok('Barang masuk atas nama yang DIHAPUS PERMANEN → ditanya pulihkan / varian, kalimatnya menyebut hapus permanen', !!M4.tolak && /sudah DIHAPUS PERMANEN dari daftar Arsip — pilih dulu: PULIHKAN/.test(M4.tolak), J(M4.tolak));
var P4 = arSusunPulihHapus('K:Lama', W); uTerapkan(P4);
ok('Pulihkan dari Menu › Nama dihapus: Lama kembali ke Produk arsip (masih diarsipkan — tetap tidak di rak), harga katalognya TIDAK kembali', !P4.tolak && arRingkas().some(function (x) { return x.kunci === 'K:Lama'; })
  && !arRingkasDihapus().some(function (x) { return x.kunci === 'K:Lama'; }) && arPeta()['K:Lama'] === true && !uRak().some(function (x) { return /:Lama$/.test(x); }) && uHarga().indexOf('Lama|S') < 0 && /kembali ke Produk arsip/.test(P4.patch.kabar), J(P4));
ok('Pulihkan nama yang tidak dihapus → ditolak', !!arSusunPulihHapus('K:Angsa', W).tolak);
var RH = arRingkasHapus(KC); var rh = function (k) { return RH.find(function (x) { return x.kunci === k; }) || { sebabHapus: [] }; };
ok('Produk arsip untuk layar: tiap baris membawa bisa/tidak + sebabnya', rh('K:Lama').bisaHapusPermanen === true && rh('K:Dipesan').bisaHapusPermanen === false && /pesanan/.test(rh('K:Dipesan').sebabHapus.join()) && rh('K:Sisa').bisaHapusPermanen === false);
// centang basi (temuan peninjau 3b): Dipesan terhalang, K:Hilang tidak ada di daftar (mis. dipulihkan di perangkat lain), Lama dicentang dua kali
var PS = arPilihHapusSah(['K:Lama', 'K:Dipesan', 'K:Hilang', 'K:Lama'], RH, false), PSy = arPilihHapusSah(['K:Lama', 'K:Dipesan', 'K:Hilang'], RH, true);
var PS0 = arPilihHapusSah(['K:Dipesan'], RH, false), PSok = arPilihHapusSah(['K:Lama'], RH, true);
ok('centang basi dilepas: yang dikirim = yang tampil tercentang (Lama saja); ketukan pertama jalan terus, ketukan YAKIN berhenti dengan kabar (2 dilepas, "Hapus permanen 1")',
  J(PS.pilih) === J(['K:Lama']) && PS.lepas === 2 && PS.berhenti === false && J(PSy.pilih) === J(['K:Lama']) && PSy.berhenti === true && /^2 centang dilepas — .*Periksa lagi, lalu ketuk Hapus permanen 1\./.test(PSy.kabar), J([PS, PSy]));
ok('semua centang basi → berhenti walau belum YAKIN ("Tidak ada yang dihapus"); semua sah → tidak berhenti walau YAKIN', PS0.berhenti === true && J(PS0.pilih) === '[]' && /Tidak ada yang dihapus/.test(PS0.kabar)
  && PSok.berhenti === false && PSok.lepas === 0 && J(PSok.pilih) === J(['K:Lama']), J([PS0, PSok]));

// ---- 5 · kemasan jadi 50/25 kg yang namanya juga nama BERAS (temuan peninjau 3b): dokumen katalog kemasan ukuran itu = harga karung utuh beras senama.
// Mawar: beras HIDUP (buku 100 kg, belum diarsip) + kemasan Mawar 50 kg habis lalu diarsip. Melati: beras & kemasan 25 kg sama-sama habis & diarsip.
var uAtur = function (id) { return cacheMentah('aturan').find(function (x) { return x.id === id; }) || null; };
var uLbl = function () { var d = uAtur('hargaLabel'); return d ? d.daftar.map(function (x) { return x.k; }) : []; };
var uDrf = function () { var d = uAtur('hargaDraf'); return d ? Object.keys(d.draf) : []; };
var uKarungRak = function (m) { return susunRak(s).karung.filter(function (c) { return c.kunci === m; }).map(function (c) { return c.berat + ':' + c.harga; }); };
var uKat = function (R) { return ((R && R.hapus) || []).map(function (x) { return x.koleksi + '/' + x.id; }).sort(); };
terapkanKeCache(""" + json.dumps(KASUS5) + r""".concat([
  { koleksi: 'aturanToko', data: Object.assign({}, uAtur('hargaLabel'), { daftar: uAtur('hargaLabel').daftar.concat([{ k: 'Mawar|K50', lama: 738000, tanggal: '2026-09-12' }, { k: 'Melati|K25', lama: 367000, tanggal: '2026-09-12' }]) }) },
  { koleksi: 'aturanToko', data: Object.assign({}, uAtur('hargaDraf'), { draf: Object.assign({}, uAtur('hargaDraf').draf, { 'Mawar|K50': 746000, 'Melati|K25': 373500 }) }) }]));
var rak5 = uKarungRak('Mawar');
uTerapkan(arSusunArsipBanyak(['M:Mawar|50', 'M:Melati|25', 'K:Melati'], W));
var R5 = arSusunHapusPermanen(['M:Mawar|50'], W, true, KC, 'Owner Contoh');
ok('kemasan Mawar 50 kg dihapus permanen, beras Mawar masih hidup → harga karung 50 kg-nya (katalog kemasan) TIDAK dibuang',
  J(arPenghalangHapus('M:Mawar|50', KC)) === '[]' && J(rak5) === J(['50:742000']) && !R5.tolak && J(uKat(R5)) === '[]' && !/harga katalognya dibuang/.test(R5.patch.kabar), J([rak5, R5.tolak, uKat(R5)]));
uTerapkan(R5);
ok('sesudahnya chip karung Mawar 50 kg tetap Rp742.000 (bukan harga per kg × 50), baris Mawar|K50 tetap di Katalog harga, label & draf Mawar|K50 tetap',
  J(uKarungRak('Mawar')) === J(['50:742000']) && uHarga().indexOf('Mawar|K50') >= 0 && uLbl().indexOf('Mawar|K50') >= 0 && uDrf().indexOf('Mawar|K50') >= 0, J([uKarungRak('Mawar'), uLbl(), uDrf()]));
var R5b = arSusunHapusPermanen(['M:Melati|25'], W, true, KC, 'Owner Contoh'); uTerapkan(R5b);
ok('kemasan Melati 25 kg dihapus dulu, beras Melati masih di arsip (buku & harga per kg) → harga 25 kg & labelnya disimpan untuk berasnya',
  J(uKat(R5b)) === '[]' && cacheMentah('hargaKemasan').some(function (x) { return x.id === 'melati_25kg'; }) && uLbl().indexOf('Melati|K25') >= 0, J([uKat(R5b), uLbl()]));
var R5c = arSusunHapusPermanen(['K:Melati'], W, true, KC, 'Owner Contoh'); uTerapkan(R5c);
ok('lalu beras Melati dihapus permanen → harga 25 kg ikut dibuang (kemasan senamanya sudah dihapus — tidak ada dokumen yatim), juga label & draf Melati|K25',
  J(uKat(R5c)) === J(['katalogHargaKarung/Melati', 'katalogHargaKemasan/melati_25kg']) && uLbl().indexOf('Melati|K25') < 0 && uDrf().indexOf('Melati|K25') < 0 && uLbl().indexOf('Mawar|K50') >= 0, J([uKat(R5c), uLbl(), uDrf()]));

// ---- ASAP DATA TOKO (baca saja)
var uAsap = null;
if (CADANGAN) {
  Object.keys(KOTAK).forEach(function (n) { pasok(n, []); }); Object.keys(CADANGAN).forEach(function (n) { pasok(n, CADANGAN[n]); }); setelKeranjang([], []);
  s = keadaanAwal(); sinkronKeranjang(s);
  var WC = { tanggal: TGL_CAD, jam: '23:50', kini: TGL_CAD + 'T16:50:00.000Z', idUnik: function () { nId += 1; return nId; } };
  var uAkhir = function (b) { return akhirBulanIso(b); };
  var uBulan = ['2026-08', '2026-09', '2026-10', '2026-11', '2026-12'];
  var uLapC = function () { return J({ laba: uBulan.map(function (b) { return hitungLabaBersihRentang(b + '-01', uAkhir(b)); }), neraca: uBulan.map(function (b) { return hitungNeraca(b === '2026-12' ? TGL_CAD : uAkhir(b)); }), stok: hitungStokKarungPerMerk(), kem: hitungStokKemasan() }); };
  var KXC = arKonteks(); var l0 = uLapC(); var nNota0 = cacheMentah('penjualan').length + cacheMentah('batchMasuk').length + cacheMentah('produksiKemasan').length;
  var uSemuaHb = function () { return lpHargaBeli('2026-01-01', TGL_CAD, 'nama'); };
  var uArsipAwal = arRingkasHapus(KXC); var uTanpaArahC = uTanpaArah(uArsipAwal).length; var uBisa = uArsipAwal.filter(function (x) { return x.bisaHapusPermanen; }).map(function (x) { return x.kunci; });
  var uSebab = {}; uArsipAwal.forEach(function (x) { x.sebabHapus.forEach(function (t) { var k = /belum nol/.test(t) ? 'buku belum nol' : /keranjang/.test(t) ? 'keranjang' : /parkir/.test(t) ? 'nota parkir' : /order rutin/.test(t) ? 'order rutin' : /pesanan ke/.test(t) ? 'pesanan ke pemasok' : /pesanan/.test(t) ? 'pesanan pelanggan' : /nama wadah/.test(t) ? 'nama wadah literan' : /isi wadah/.test(t) ? 'isi wadah' : /literan langsung/.test(t) ? 'literan langsung' : 'lain'; uSebab[k] = (uSebab[k] || 0) + 1; }); });
  var uUkurDaftar = function () { return { kat: hgSemua(new Date(TGL_CAD + 'T12:00:00+07:00')).baris.length, db: daftarBarang().length, km: kmDaftar().baris.length, jb: jbDaftar().baris.length }; };
  var hb0 = uSemuaHb(); var uD0 = uUkurDaftar();
  // nama yang SUDAH dihapus permanen sebelum asap ini (owner memakai fiturnya — data toko 12 Des 2026) bukan hapusan asap: dulu ikut dihitung "dihapus"
  // sehingga dihapus ≠ bisa walau tidak ada yang salah (uji penuh 16 Des)
  var uLama = arRingkasDihapus().map(function (x) { return x.kunci; });
  // hapus permanen semua yang lolos penjaga, per kiriman ≤ AR_HAPUS_MAKS_DOK harga katalog (seperti owner mengetuk beberapa kali)
  var uKiriman = 0, uSisaK = uBisa.slice(), uGagalK = '', uUkuran = 12;
  while (uSisaK.length && uKiriman < 200) { var uAmbil = uSisaK.slice(0, uUkuran); var uT = arSusunHapusPermanen(uAmbil, WC, true, KXC, 'Owner');
    if (uT.tolak) { if (/Terlalu banyak/.test(uT.tolak) && uUkuran > 1) { uUkuran = Math.max(1, Math.floor(uUkuran / 2)); continue; } uGagalK = uT.tolak; break; }
    uTerapkan(uT); uSisaK = uSisaK.slice(uAmbil.length); uKiriman += 1; }
  var uDihapus = arRingkasDihapus().map(function (x) { return x.kunci; }); var uBaru = uDihapus.filter(function (k) { return uLama.indexOf(k) < 0; }); var uNamaH = {}; uDihapus.forEach(function (k) { if (k.indexOf('K:') === 0) uNamaH[k.slice(2)] = true; });   // nama BERAS yang dihapus (kemasan senama bukan nama beras)
  var uRakC = uRak(); var hb1 = uSemuaHb(); var uCekH = arPemeriksaHapus();
  var uHbB = hb1.baris.filter(function (r) { var n = (r.anggota || []).concat(r.beli ? [].concat.apply([], r.beli.semua.map(function (x) { return String(x.merk).split(', '); })) : []).filter(Boolean); return n.length && n.every(uCekH); }).length;
  var uDbB = daftarBarang().filter(function (b) { return b.jenis === 'karung' ? uCekH(b.kunci) && Math.abs(b.sisa) < 0.005 : arDihapusKemasan(b.kunci.slice(0, b.kunci.lastIndexOf('|')), Number(b.kunci.slice(b.kunci.lastIndexOf('|') + 1))) && Math.abs(b.sisa) < 0.0005; }).length;
  var uRakB = uRakC.filter(function (x) { var k = x.split(':').slice(1).join(':'); return uNamaH[k] || uDihapus.indexOf('M:' + k) >= 0; }).length;
  var uKatB = hgSemua(new Date(TGL_CAD + 'T12:00:00+07:00')).baris.filter(function (b) { return uNamaH[b.merk] && (b.st.id === 'S' || b.st.id === 'L'); }).length;
  var uKkB = kkIsi().merkKarung.filter(function (m) { return uNamaH[m.merk]; }).length + kkIsi().kemasan.filter(function (k) { return uDihapus.indexOf('M:' + k.kunci) >= 0; }).length;
  var uHppB = kartuHpp().kartu.filter(function (k) { return uCekH(k.merk) && Math.abs(k.sisa) < 0.005; }).length + garisWaktu().filter(function (g) { return uCekH(g.merk) && Math.abs(Number((ingatStokKarung()[g.merk] || {}).sisaKg) || 0) < 0.005; }).length;
  var uNol = function (m) { return Math.abs(Number((ingatStokKarung()[m] || {}).sisaKg) || 0) < 0.005; };
  var uCocokB = barangCocok('tumpukan').filter(function (b) { return uCekH(b.nama) && uNol(b.nama); }).length + barangCocok('kemasan').filter(function (b) { return arDihapusKemasan(b.namaProduk, b.ukuranKemasan) && Math.abs(b.sistem) < 0.0005; }).length;
  var uRtD = daftarBarangRetur(); var uReturB = uRtD.karung.filter(function (x) { return uCekH(x.merk) && uNol(x.merk); }).length + uRtD.kemasan.filter(function (x) { return arDihapusKemasan(x.namaProduk, x.ukuran) && Math.abs(Number((ingatStokKemasan()[x.kunci] || {}).sisaUnit) || 0) < 0.0005; }).length;
  var uKartuB = sgDaftarKartu().filter(function (x) { return uCekH(x.kunci) && Math.abs(x.sisa) < 0.005; }).length;
  var uTempatB = barangTempat().filter(function (b) { return (b.jenis === 'karung' ? uCekH(b.nama) : uDihapus.indexOf(b.kunci) >= 0) && Math.abs(b.sisa) < 0.005; }).length;
  var uPilihB = calonMerkMasuk().filter(function (m) { return uNamaH[m]; }).length + kmDaftar().baris.filter(function (b) { return uNamaH[b.merk]; }).length + jbDaftar().baris.filter(function (b) { return uNamaH[b.merk]; }).length;
  var l1 = uLapC(); var nNota1 = cacheMentah('penjualan').length + cacheMentah('batchMasuk').length + cacheMentah('produksiKemasan').length;
  // daftar diukur SEBELUM pulihkan: dulu diukur sesudahnya, nama yang dipulihkan tampil lagi → daftar Stok / Kelas mutu / Jenis beras tampak "naik"
  var uD1 = uUkurDaftar();
  // pulihkan satu dari Menu: kembali ke Produk arsip (hapusan asap ini dulu; tidak ada → hapusan lama)
  var uPulihOk = null; var uK1 = uBaru[0] || uDihapus[0];
  if (uK1) { uTerapkan(arSusunPulihHapus(uK1, WC)); uPulihOk = arRingkas().some(function (x) { return x.kunci === uK1; }) && !arRingkasDihapus().some(function (x) { return x.kunci === uK1; }) && uLapC() === l0; }
  uAsap = { arsip: uArsipAwal.length, bisa: uBisa.length, sebab: uSebab, lama: uLama.length, baru: uBaru.length, dihapus: uDihapus.length, kiriman: uKiriman, gagalK: uGagalK, sama: l1 === l0, notaSama: nNota1 === nNota0,
    hb: [hb0.baris.length, hb1.baris.length, hb1.dihapus.n], kat: [uD0.kat, uD1.kat], db: [uD0.db, uD1.db], km: [uD0.km, uD1.km], jb: [uD0.jb, uD1.jb],
    bocor: { hb: uHbB, db: uDbB, rak: uRakB, kat: uKatB, kk: uKkB, pilih: uPilihB, hpp: uHppB, cocok: uCocokB, retur: uReturB, kartu: uKartuB, tempat: uTempatB }, pulihOk: uPulihOk, tanpaArah: uTanpaArahC };
}
print(J({ lulus: lulus, gagal: gagal, asap: uAsap }));
"""


def cadangan_toko():
    """Cadangan terbaru di _privat/ repo ini; dari worktree: _privat/ folder kerja utama (git common dir). Baca saja."""
    tempat = [os.path.join(AKAR, '_privat')]
    try:
        g = subprocess.run(['git', '-C', AKAR, 'rev-parse', '--git-common-dir'], capture_output=True, text=True).stdout.strip()
        if g: tempat.append(os.path.join(os.path.dirname(os.path.abspath(os.path.join(AKAR, g))), '_privat'))
    except Exception: pass
    for t in tempat:
        c = sorted(glob.glob(os.path.join(t, 'backup-batch-*.json')), key=os.path.basename)
        if c: return c[-1]
    return None


def ar_konteks(harga):
    """Kode arKonteks harga.js APA ADANYA (WB.* = fungsi wadah-bernama di bundel satu lingkup). None = tidak ketemu."""
    m = re.search(r"^  const arKonteks = \(\) => \{.*?^    return \{ wadah: .*?\} \}; \};$", harga, flags=re.S | re.M)
    return m.group(0).replace('WB.', '').strip() if m else None


# ASAP CONTOH (tanpa cadangan: CI, --kontrol, dan selalu di uji biasa): kotak pasir yang owner-nya SUDAH pernah menghapus permanen satu nama (Lama) — data
# toko 12 Des 2026 juga begitu. Sisa (buku 30 kg) tertahan, Biru · Royal (buku nol) lolos. Asap wajib menghitung hapusannya SENDIRI (1, bukan 2) dan mengukur
# daftar sebelum pulihkan (daftar Stok turun 1, bukan "naik" karena nama yang dipulihkan tampil lagi). Cacat dua-duanya ketahuan uji penuh 16 Des 2026.
CONTOH_ASAP = dict(KOTAK, aturanToko=[x for x in KOTAK['aturanToko'] if x['id'] != 'produkArsip'] + [{'id': 'produkArsip', 'tanggal': '2026-09-17', 'jam': '08:00', 'daftar': [
    {'kunci': 'K:Sisa', 'jenis': 'beras', 'nama': 'Sisa', 'tanggal': '2026-09-16', 'jam': '08:00'},
    {'kunci': 'K:Lama', 'jenis': 'beras', 'nama': 'Lama', 'tanggal': '2026-09-16', 'jam': '08:00', 'hapus': True, 'hapusTanggal': '2026-09-17', 'hapusJam': '08:00', 'hapusOleh': 'Owner Contoh'},
    {'kunci': 'K:Biru · Royal', 'jenis': 'beras', 'nama': 'Biru · Royal', 'tanggal': '2026-09-16', 'jam': '08:00'}]}])
CONTOH_HARAP = {'arsip': 2, 'bisa': 1, 'lama': 1, 'baru': 1, 'sebab': {'buku belum nol': 1}, 'turunStok': 1, 'pulihOk': True}


def asap_gagal(a, contoh=False):
    """Syarat lulus asap (data toko / contoh). '' = lulus."""
    s = []
    if not (a['sama'] and a['notaSama']): s.append('laba/neraca/buku stok atau nota/kedatangan/adukan berubah')
    if a['pulihOk'] is False: s.append('pulihkan dari Menu tidak mengembalikan nama ke Produk arsip')
    if a['gagalK']: s.append('kiriman ditolak: ' + a['gagalK'][:160])
    if a['baru'] != a['bisa']: s.append('%d lolos penjaga tapi %d dihapus permanen oleh asap ini' % (a['bisa'], a['baru']))
    if any(a['bocor'].values()): s.append('nama dihapus masih tampil: ' + json.dumps(dict((k, v) for k, v in a['bocor'].items() if v)))
    if a['tanpaArah']: s.append('%d sebab tertahan tanpa jalan keluar' % a['tanpaArah'])
    naik = [k for k in ('hb', 'kat', 'db', 'km', 'jb') if a[k][1] > a[k][0]]
    if naik: s.append('daftar BERTAMBAH sesudah hapus permanen: ' + ', '.join(naik))
    if contoh:
        dapat = {'arsip': a['arsip'], 'bisa': a['bisa'], 'lama': a['lama'], 'baru': a['baru'], 'sebab': a['sebab'], 'turunStok': a['db'][0] - a['db'][1], 'pulihOk': a['pulihOk']}
        if dapat != CONTOH_HARAP: s.append('contoh: ' + json.dumps(dapat, ensure_ascii=False) + ' ≠ ' + json.dumps(CONTOH_HARAP, ensure_ascii=False))
    return '; '.join(s)


def utama(js, harga, pakai_cadangan, sk=None):
    """pakai_cadangan & ada cadangan → asap DATA TOKO dikembalikan (dinilai pemanggil); selain itu asap CONTOH dinilai di sini sebagai satu pemeriksaan."""
    p = cadangan_toko() if pakai_cadangan else None
    if p:
        d = json.load(open(p, encoding='utf-8')); kol = re.findall(r"\{ nama: '(\w+)'", open(os.path.join(AKAR, 'baru/js/data/koleksi.js'), encoding='utf-8').read())
        cad = json.dumps(dict((n, d[n]) for n in kol if isinstance(d.get(n), list))); tgl = os.path.basename(p).split('miqbal-')[-1][:10]
    else: cad = json.dumps(CONTOH_ASAP); tgl = '2026-09-19'
    lama = uji_arsip_produk.lama_penyusun()
    if not lama: return 0, ['susunIsiKatalogKasir() pembantu.js tidak terkunci sidik — pembanding katalog kasir tidak sah'], None
    kx = ar_konteks(harga)
    if not kx: return 0, ['harga.js: arKonteks (penjaga wadah hapus permanen) tidak ketemu — uji tidak bisa menjalankan kode layarnya'], None
    h, e = uji_arsip_produk.jalan(JAM_TETAP + js + '\n' + lama + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\nvar CADANGAN = ' + cad + ';\nvar TGL_CAD = ' + json.dumps(tgl) + ';\n' + (sk or SKENARIO).replace('%%AR_KONTEKS%%', kx))
    if h is None: return 0, ['JSC JATUH: ' + e], None
    if p: return h['lulus'], h['gagal'], h.get('asap')
    ga = asap_gagal(h['asap'], True) if h.get('asap') else 'asap tidak berjalan'
    return h['lulus'] + (0 if ga else 1), h['gagal'] + (['asap contoh (hapusan lama owner, daftar sebelum pulihkan): ' + ga] if ga else []), None


def periksa_layar(T):
    """Statis: layar memasang mesin arsip-logika (bukan hitungan sendiri), gerak + saklar tanpa-gerak, rules tidak perlu diubah."""
    g = []; H = T['harga']; M = T['menu']
    if 'const D = AR.arRingkasHapus(arKonteks()); const nDihapus = AR.arDaftarDihapus().length;' not in H: g.append('Harga: Produk arsip tidak membaca AR.arRingkasHapus (penjaga hapus per baris)')
    if 'const r = AR.arSusunHapusPermanen(pilih, waktu(), st().arHpYakin, arKonteks(), namaPencatat());' not in H: g.append('Harga: tombol hapus permanen tidak lewat AR.arSusunHapusPermanen (pilihan, ketukan kedua, penjaga wadah, oleh)')
    if 'const P = AR.arPilihHapusSah(st().arHpPilih, AR.arRingkasHapus(arKonteks()), st().arHpYakin); const pilih = P.pilih;' not in H: g.append('Harga: tombol hapus permanen mengirim centang mentah (centang basi ikut)')
    if 'if (P.berhenti) return set({ arHpPilih: pilih, arHpYakin: false, kabar: P.kabar, kabarAwas: true }); if (P.lepas) set({ arHpPilih: pilih });' not in H: g.append('Harga: centang basi di ketukan YAKIN tidak menghentikan / tidak dilepas dari keadaan')
    if 'const pilih = AR.arPilihHapusSah(s.arHpPilih, D).pilih; const nHp = pilih.length;' not in H: g.append('Harga: N di tombol tidak dihitung dengan aturan yang sama dengan yang dikirim')
    if 'const p = AR.arPilihHapusSah(st().arHpPilih, D).pilih; const bisa = D.filter((x) => x.bisaHapusPermanen)' not in H: g.append('Harga: centang semua menambah ke daftar yang masih memuat centang basi')
    if 'if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true, arHpYakin: !!r.perluYakin });' not in H: g.append('Harga: ketukan pertama tidak menyalakan "YAKIN" / tolakan tidak dikabarkan')
    if "${s.arHpYakin ? 'YAKIN hapus ' + nHp + ' nama? KETUK LAGI' : 'Hapus permanen ' + nHp}" not in H: g.append('Harga: tulisan tombol "Hapus permanen N" / "YAKIN hapus N nama? KETUK LAGI" hilang')
    if "const sebab = p.indexOf(kunci) < 0 ? AR.arPenghalangHapus(kunci, arKonteks()) : [];" not in H or "if (sebab.length) return set({ kabar: AR.arKeadaan(kunci).judul + ' belum bisa dihapus permanen: ' + sebab.join('; ') + '.', kabarAwas: true });" not in H: g.append('Harga: baris yang terhalang bisa dicentang tanpa sebab')
    if 'data-aksi="arHpCentang" data-kunci="${x.kunci}" data-k="ard-${x.kunci}" style="--urut: ${Math.min(i, 16)};"' not in H: g.append('Harga: baris Produk arsip tidak bisa dicentang / tanpa giliran masuk')
    if '${x.bisaHapusPermanen ? \'\' : h`<span class="ket awas-teks" data-k="arh-sebab-${x.kunci}">belum bisa dihapus: ${x.sebabHapus.join(\'; \')}</span>`}' not in H: g.append('Harga: sebab terhalang tidak ditulis di barisnya')
    if 'const nArsip = AR.arJumlahArsip(); if (!nArsip && !s.arBuka) return \'\';' not in H: g.append('Harga: pintu Produk arsip menghitung nama yang sudah dihapus')
    if '${gambarProdukArsip(s)}${gambarArsipSekaligus(s)}' not in H: g.append('Harga: Produk arsip tidak dipasang di Katalog harga')
    if "['batal', 'Dibatalkan'], ['nama', 'Nama dihapus']]" not in M: g.append('Menu: tab Riwayat & batal › Nama dihapus tidak ada')
    if "if (tab === 'nama') {\n      const D = AR.arRingkasDihapus();" not in M: g.append('Menu: tab Nama dihapus tidak membaca AR.arRingkasDihapus')
    if "if (st().yakinRu !== 'n:' + kunci) return set({ yakinRu: 'n:' + kunci," not in M or 'await tulis(AR.arSusunPulihHapus(kunci, waktu()));' not in M: g.append('Menu: Pulihkan nama dihapus tanpa ketukan kedua / tidak lewat AR.arSusunPulihHapus')
    if '${H.dihapusTeks ? h`<div class="k2" data-k="hb-dihapus">${H.dihapusTeks}' not in T['laporan']: g.append('Laporan: Harga beli diam soal kelompok yang disembunyikan')
    ab = re.search(r'\.layar-harga \.ar-baris \{[^}]*\}', T['hcss'])
    if not ab or 'animation: masukChip 420ms' not in ab.group(0) or 'animation-delay: calc(var(--urut, 0) * 26ms)' not in ab.group(0): g.append('Gerak: baris Produk arsip tidak masuk bergiliran')
    if '.layar-harga .ar-hp-tombol.yakin { animation: arYakin' not in T['hcss'] or '.layar-harga .ar-lega { animation: arLega' not in T['hcss']: g.append('Gerak: tombol yakin / kabar hasil tidak bergerak')
    if '@media (prefers-reduced-motion: reduce) { .layar-harga .ar-baris, .layar-harga .ar-hp-tombol.yakin, .layar-harga .ar-lega { animation: none; }' not in T['hcss']: g.append('Gerak: "kurangi gerakan" tidak dihormati di Produk arsip')
    if 'html.tanpa-gerak .layar-harga .ar-baris, html.tanpa-gerak .layar-harga .ar-hp-tombol.yakin, html.tanpa-gerak .layar-harga .ar-lega { animation: none; }' not in T['tanpa'] or 'html.tanpa-gerak .layar-menu .nd-baris { animation: none; }' not in T['tanpa']: g.append('Gerak: saklar Animasi (tanpa-gerak.css) belum dibentuk ulang')
    if '.layar-menu .nd-baris { animation-delay: calc(var(--urut, 0) * 28ms);' not in T['mcss']: g.append('Gerak: baris Nama dihapus tidak masuk bergiliran')
    if not re.search(r"match /aturanToko/\{id\} \{\n\s*allow read: if owner\(\) \|\| \(id in \[[^\]]*'produkArsip'[^\]]*\] && staf\(\['ben', 'karyawan'\]\)\)", T['rules']): g.append('Rules: aturanToko/produkArsip tidak terbaca Penjaga laci & karyawan (tablet tidak tahu nama yang dihapus)')
    if not re.search(r"match /aturanToko/\{id\} \{[^}]*allow update: if owner\(\) && \(id != 'kunciPeriode' \|\| kunciGeser\(\)\);", T['rules']) or len(re.findall(r"match /katalogHarga(Karung|Kemasan|Literan)/\{id\} \{\n\s*allow read: if owner\(\) \|\| staf\(\['ben', 'karyawan'\]\);\n\s*allow write: if owner\(\);", T['rules'])) != 3: g.append('Rules: tulisan arsip / katalog harga bukan owner saja')
    if not re.search(r"export const DOK_STAF = \{ aturanToko: \[[^\]]*'produkArsip'", T['akses']): g.append('Akses: tablet tidak mendengar aturanToko/produkArsip')
    return g


RUSAK = {
    'boleh walau belum diarsipkan': ("if (!K.arsip) out.push('belum diarsipkan", "if (false) out.push('belum diarsipkan"),
    'buku belum nol tidak menghalangi': ("const buku = arBukuBelumNol(K); if (buku.length) out.push(", "const buku = []; if (buku.length) out.push("),
    'buku per ukuran / karung belakang tidak dihitung': ("else if ((uk[m] && uk[m].induk === K.nama) || (bw[m] && bw[m].jenis === 'belakang' && bw[m].merk === K.nama))", "else if (false)"),
    'kemasan adukan dibuka tidak dihitung': ("if (Math.abs(sa) >= 0.005) out.push(ad + ' ' + arKG(sa));", ""),
    'keranjang aktif tidak menghalangi': ("if (milik.some((m) => wzDiKeranjangAktif(jalur, m) > 0)) out.push(", "if (false) out.push("),
    'nota parkir tidak menghalangi': ("if (milik.some((m) => wzDiKeranjangParkir(jalur, m) > 0)) out.push(", "if (false) out.push("),
    # temuan peninjau 3b no. 3: buku per ukuran milik nama itu
    'pesanan/keranjang cuma mencocokkan nama induk': ("const milik = K.jenis === 'kemasan' ? [kk] : arBukuMilik(K.nama);", "const milik = K.jenis === 'kemasan' ? [kk] : [K.nama];"),
    'buku milik tanpa buku per ukuran': ("Object.keys(uk).filter((m) => m !== n && uk[m].induk === n), ", ""),
    'isi wadah cuma dibaca untuk nama induk': ("milik.reduce((a, m) => a.concat((X.wadahBerisi(m) || []).filter((W) => a.indexOf(W) < 0)), [])", "X.wadahBerisi(K.nama) || []"),
    'pesanan pelanggan tidak menghalangi': ("const ps = (ambilPesanan() || []).filter(", "const ps = [].filter("),
    'pesanan yang sudah dibayar ikut menghalangi': ("(p) => p && pesananBelumTuntas(p) && (p.baris || []).some(cocokBaris)", "(p) => p && (p.baris || []).some(cocokBaris)"),
    'order rutin tidak menghalangi': ("const rt = (ambilOrderRutin() || []).filter(", "const rt = [].filter("),
    'order rutin yang berhenti ikut menghalangi': ("(j) => j && j.aktif !== false && (j.baris || []).some(cocokBaris)", "(j) => j && (j.baris || []).some(cocokBaris)"),
    'pesanan ke pemasok tidak menghalangi': ("const pp = (ambilPesananPemasok() || []).filter(", "const pp = [].filter("),
    'pesanan pemasok yang sudah datang ikut menghalangi': ("&& !ambilSemuaBatch().some((b) => b.pemasok === p.pemasok", "&& ![].some((b) => b.pemasok === p.pemasok"),
    'isi wadah tidak menghalangi': ("if (isi.length) out.push('isi wadah '", "if (false) out.push('isi wadah '"),
    'literan langsung tidak menghalangi': ("if (ll.indexOf(K.nama) >= 0) out.push(", "if (false) out.push("),
    'nama wadah tidak menghalangi': ("if (W.indexOf(K.nama) >= 0) out.push(", "if (false) out.push("),
    'nama wadah tanpa jalan keluar (kalimat lama)': ("ini juga nama wadah literan yang masih dipakai, dan harga liter wadahnya tersimpan atas nama ini (ikut terbuang kalau dihapus) — ganti dulu nama wadahnya di Stok › Wadah literan › rincian wadah ' + K.nama + ' › ganti nama wadah, atau biarkan nama ini di arsip'", "ini juga nama wadah literan yang masih dipakai — tidak bisa dihapus'"),
    'satu terhalang, sisanya tetap dihapus': ("if (halang.length) return { tolak: 'Belum bisa dihapus permanen — '", "if (false) return { tolak: 'Belum bisa dihapus permanen — '"),
    'tanpa ketukan kedua': ("if (!yakin) return { tolak: 'Ketuk sekali lagi untuk MENGHAPUS PERMANEN '", "if (false) return { tolak: 'Ketuk sekali lagi untuk MENGHAPUS PERMANEN '"),
    'batas sekali kirim diabaikan': ("if (hapus.length > AR_HAPUS_MAKS_DOK) return", "if (false) return"),
    'harga katalog tidak dibuang': ("concat([arTulisDaftar(daftar, w)]), hapus, jejakHapus:", "concat([arTulisDaftar(daftar, w)]), hapus: [], jejakHapus:"),
    'draf & label harga tidak dibuang': ("return { dokumen: arDokSetelanHarga(KK, w).concat([arTulisDaftar(daftar, w)]), hapus,", "return { dokumen: [].concat([arTulisDaftar(daftar, w)]), hapus,"),
    'hapus permanen ikut membuang jenis beras & entri arsip': ("return { dokumen: arDokSetelanHarga(KK, w).concat([arTulisDaftar(daftar, w)]), hapus,", "return { dokumen: arDokSetelanHapus(KK, w), hapus,"),
    'entri dibuang dari daftar (bukan ditandai)': ("const daftar = arDaftar().map((x) => (pilih[String(x.kunci)] ? Object.assign({}, x, { hapus: true,", "const daftar = arDaftar().filter((x) => !pilih[String(x.kunci)]).map((x) => (false ? Object.assign({}, x, { hapus: true,"),
    'jejak tanpa nama owner': ("hapusOleh: siapa }) : x));", "hapusOleh: '' }) : x));"),
    'saringan arsip lama lupa nama yang dihapus': ("function arPeta() { const o = {}; arDaftar().forEach(", "function arPeta() { const o = {}; arDaftar().filter((x) => !x.hapus).forEach("),
    'Produk arsip masih menampilkan yang dihapus': ("return arDaftar().filter((x) => !arEntriDihapus(x)).map((x) => Object.assign({}, arKeadaan(x.kunci), { sejak: x.tanggal || '' }));", "return arDaftar().map((x) => Object.assign({}, arKeadaan(x.kunci), { sejak: x.tanggal || '' }));"),
    'pintu Produk arsip menghitung yang dihapus': ("arJumlahArsip = () => arDaftar().filter((x) => !arEntriDihapus(x)).length;", "arJumlahArsip = () => arDaftar().length;"),
    'Stok tidak menyaring nama dihapus': ("const stokK = arSaringBukuKarung(ingatStokKarung()); const stokM = arSaringBukuKemasan(ingatStokKemasan());", "const stokK = ingatStokKarung(); const stokM = ingatStokKemasan();"),
    'Stok menyembunyikan buku nama dihapus yang berisi lagi': ("if (cek(m) && Math.abs(Number(S[m] && S[m].sisaKg) || 0) < 0.005) { buang = true; return; }", "if (cek(m)) { buang = true; return; }"),
    'Stok: kemasan dihapus tetap tampil': ("if (p['M:' + k] && Math.abs(Number(S[k] && S[k].sisaUnit) || 0) < 0.0005) { buang = true; return; }", "if (false) { buang = true; return; }"),
    'buku per ukuran nama dihapus tetap di Stok': ("const u = uk[m]; if (u && u.induk && p[arKunciBeras(u.induk)]) return true;", "const u = uk[m];"),
    'Laporan Harga beli tidak menyaring': ("if (n.length && n.every(cekH)) { hilang[k] = true;", "if (false) { hilang[k] = true;"),
    'Laporan menyembunyikan kelompok yang masih punya nama hidup': ("if (n.length && n.every(cekH)) { hilang[k] = true;", "if (n.length && n.some(cekH)) { hilang[k] = true;"),
    'Laporan: Naik dari pemasok tidak menyaring': ("naik: H.naik.filter((x) => !hilang[x.kunci])", "naik: H.naik"),
    'Laporan: tanpa kelas tidak menyaring': ("tanpaKelas: H.tanpaKelas.filter((m) => !cekH(m)),", "tanpaKelas: H.tanpaKelas,"),
    'Laporan: omzet kelompok yang disembunyikan tidak disebut': ("hilang[k] = true; omHilang += om(per[k]);", "hilang[k] = true;"),
    'Kelas mutu tidak menyaring': ("kmNamaBerbuku().filter((m) => !cekH(m)).map((m) => {", "kmNamaBerbuku().map((m) => {"),
    'Jenis beras tidak menyaring': ("filter((m) => !bw[m] && !uk[m] && !cekH(m))", "filter((m) => !bw[m] && !uk[m])"),
    'Cari di Menu tidak menyaring': ("const stokK = arSaringBukuKarung(stokMerekSaja(ingatStokKarung())); Object.keys(stokK).forEach((m) => { if (cocok(m))", "const stokK = stokMerekSaja(ingatStokKarung()); Object.keys(stokK).forEach((m) => { if (cocok(m))"),
    'Beranda stok minimum tidak menyaring': ("const laju = lajuLintas(hitungLajuPakai()); const stokK = arSaringBukuKarung(stokMerekSaja(ingatStokKarung())); const stokM = arSaringBukuKemasan(ingatStokKemasan());", "const laju = lajuLintas(hitungLajuPakai()); const stokK = stokMerekSaja(ingatStokKarung()); const stokM = ingatStokKemasan();"),
    'pulihkan dari Menu membuang entri (nama muncul lagi di Jual)': ("const daftar = arDaftar().map((x) => { if (String(x.kunci) !== k) return x; const y = Object.assign({}, x); delete y.hapus;", "const daftar = arDaftar().filter((x) => String(x.kunci) !== k).map((x) => { if (String(x.kunci) !== k) return x; const y = Object.assign({}, x); delete y.hapus;"),
    'Barang masuk diam soal hapus permanen': ("if (diArsip && arDihapusBeras(merk)) vr.dihapus = true;", ""),
    'Stok › HPP: kartu modal tanpa saringan': ("const kartu = Object.keys(arSaringBukuKarung(stokMerekSaja(stok))).sort()", "const kartu = Object.keys(stokMerekSaja(stok)).sort()"),
    'Stok › HPP: garis waktu tanpa saringan': ("return Object.keys(arSaringBukuKarung(stokMerekSaja(stok))).sort().map((merk) => { const r = riwayatModal(merk);", "return Object.keys(stokMerekSaja(stok)).sort().map((merk) => { const r = riwayatModal(merk);"),
    'HET: pemetaan nama dihapus tetap ditagih lepas': ("filter((u) => !units[u] && !cekH(u))", "filter((u) => !units[u])"),
    # temuan peninjau 3b no. 5: centang basi
    'centang basi ikut dikirim': ("const pilih = semua.filter((k) => bisa[k]);", "const pilih = semua;"),
    'centang basi di ketukan YAKIN lolos': ("const berhenti = lepas > 0 && (!!yakin || !pilih.length);", "const berhenti = lepas > 0 && !pilih.length;"),
    'centang terhalang dianggap sah': ("if (x && x.bisaHapusPermanen) bisa[String(x.kunci)] = true;", "if (x) bisa[String(x.kunci)] = true;"),
    # temuan peninjau 3b no. 2: daftar & pilihan Stok / Retur yang dulu tidak disaring
    'Cocokkan tumpukan tidak menyaring': ("Object.keys(arSaringBukuKarung(stokMerekSaja(st))).sort().forEach((m) => { const t = tumpukanGudang(m, siap);", "Object.keys(stokMerekSaja(st)).sort().forEach((m) => { const t = tumpukanGudang(m, siap);"),
    'Cocokkan kemasan tidak menyaring': ("else if (tab === 'kemasan') { const st = arSaringBukuKemasan(ingatStokKemasan());", "else if (tab === 'kemasan') { const st = ingatStokKemasan();"),
    'Retur tanpa nota (karung) tidak menyaring': ("Object.keys(arSaringBukuKarung(stokMerekSaja(ingatStokKarung()))).sort().forEach((merk) => { [50, 25]", "Object.keys(stokMerekSaja(ingatStokKarung())).sort().forEach((merk) => { [50, 25]"),
    'Retur tanpa nota (kemasan) tidak menyaring': ("const sk = arSaringBukuKemasan(ingatStokKemasan());", "const sk = ingatStokKemasan();"),
    'Kartu stok tidak menyaring': ("const st = arSaringBukuKarung(ingatStokKarung()); const bw = petaBukuWadah();", "const st = ingatStokKarung(); const bw = petaBukuWadah();"),
    'Tempat tidak menyaring': ("const lihatK = semua ? stokK : arSaringBukuKarung(stokK); const lihatM = semua ? stokM : arSaringBukuKemasan(stokM);", "const lihatK = stokK; const lihatM = stokM;"),
    'Atur tempat tidak membersihkan peta nama dihapus (tempatnya hidup lagi)': ("const berisi = barangTempat(true).filter(", "const berisi = barangTempat().filter("),
    'Atur tempat menanyakan nama yang dihapus': ("const lihat = barangTempat(); const tampak = berisi.filter((b) => lihat.some((x) => x.kunci === b.kunci));", "const tampak = berisi;"),
    # temuan peninjau 3b no. 1: katalog kemasan ukuran u = juga harga karung utuh beras senama
    'hapus kemasan membuang harga karung utuh beras senama yang hidup': ("Number(K.ukuran) && !arPemilikKemasanHidup(n, K.ukuran, KK, kem)).forEach(", "Number(K.ukuran)).forEach("),
    'hapus kemasan membuang label & draf K<u> beras senama': (": String(k) === awal && !arPemilikKemasanHidup(n, K.ukuran, KK, kem); };", ": String(k) === awal; };"),
    'beras senama yang hidup tidak dianggap pemilik': ("return !!st[n] || Object.keys(uk).some((m) => uk[m].induk === n && !!st[m]) || ambilHargaKarung().some((x) => x.merk === n);", "return false;"),
    'kemasan yang sudah dihapus permanen tetap dianggap pemilik (dokumen yatim)': ("if (kem[kk] && !ph['M:' + kk] && !KK.some(", "if (kem[kk] && !KK.some("),
    'hapus beras kembali ke penjaga lama (cuma buku kemasan)': ("!arPemilikKemasanHidup(n, x.ukuran, KK, kem)).forEach((x) => tambah('katalogHargaKemasan', x.id));", "!kem[kunciKemasan(n, x.ukuran)]).forEach((x) => tambah('katalogHargaKemasan', x.id));"),
}
RUSAK_LAYAR = {
    'Harga: Produk arsip menghitung penjaga sendiri': ('harga', 'const D = AR.arRingkasHapus(arKonteks()); const nDihapus', 'const D = AR.arRingkas().map((x) => Object.assign({}, x, { bisaHapusPermanen: true, sebabHapus: [] })); const nDihapus'),
    'Harga: hapus mengirim centang mentah': ('harga', 'const pilih = P.pilih;', 'const pilih = st().arHpPilih || [];'),
    'Harga: centang basi di ketukan YAKIN tidak menghentikan': ('harga', 'if (P.berhenti) return set({ arHpPilih: pilih,', 'if (false) return set({ arHpPilih: pilih,'),
    'Harga: centang basi tidak dilepas dari keadaan': ('harga', 'if (P.lepas) set({ arHpPilih: pilih });', ''),
    'Harga: N di tombol dari centang mentah': ('harga', 'const pilih = AR.arPilihHapusSah(s.arHpPilih, D).pilih; const nHp', 'const pilih = s.arHpPilih || []; const nHp'),
    'Harga: centang semua menambah ke daftar basi': ('harga', 'const p = AR.arPilihHapusSah(st().arHpPilih, D).pilih;', 'const p = st().arHpPilih || [];'),
    'Harga: hapus tanpa ketukan kedua': ('harga', 'const r = AR.arSusunHapusPermanen(pilih, waktu(), st().arHpYakin, arKonteks(), namaPencatat());', 'const r = AR.arSusunHapusPermanen(pilih, waktu(), true, arKonteks(), namaPencatat());'),
    'Harga: hapus tanpa penjaga wadah': ('harga', 'const r = AR.arSusunHapusPermanen(pilih, waktu(), st().arHpYakin, arKonteks(), namaPencatat());', 'const r = AR.arSusunHapusPermanen(pilih, waktu(), st().arHpYakin, {}, namaPencatat());'),
    'Harga: YAKIN tidak menyala': ('harga', 'if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true, arHpYakin: !!r.perluYakin });', 'if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true });'),
    'Harga: tulisan tombol yakin berubah': ('harga', "'YAKIN hapus ' + nHp + ' nama? KETUK LAGI'", "'YAKIN hapus'"),
    'Harga: baris terhalang bisa dicentang': ('harga', "if (sebab.length) return set({ kabar: AR.arKeadaan(kunci).judul + ' belum bisa", "if (false) return set({ kabar: AR.arKeadaan(kunci).judul + ' belum bisa"),
    'Harga: penjaga centang tanpa wadah': ('harga', "AR.arPenghalangHapus(kunci, arKonteks()) : [];", "AR.arPenghalangHapus(kunci, {}) : [];"),
    'Harga: sebab terhalang tidak ditulis': ('harga', '<span class="ket awas-teks" data-k="arh-sebab-${x.kunci}">belum bisa dihapus: ${x.sebabHapus.join(\'; \')}</span>', ''),
    'Harga: pintu menghitung yang dihapus': ('harga', 'const nArsip = AR.arJumlahArsip();', 'const nArsip = AR.arDaftar().length;'),
    'Harga: penjaga wadah tidak memakai isi wadah': ('harga', 'if (Math.abs(K.bagian[m] || 0) > 0.0005) (isi[m] = isi[m] || []).push(W);', ''),
    'Menu: tab Nama dihapus hilang': ('menu', "['batal', 'Dibatalkan'], ['nama', 'Nama dihapus']]", "['batal', 'Dibatalkan']]"),
    'Menu: pulihkan tanpa ketukan kedua': ('menu', "if (st().yakinRu !== 'n:' + kunci) return set({ yakinRu: 'n:' + kunci,", "if (false) return set({ yakinRu: 'n:' + kunci,"),
    'Laporan: kelompok disembunyikan tanpa kabar': ('laporan', '${H.dihapusTeks ? h`<div class="k2" data-k="hb-dihapus">', '${false ? h`<div class="k2" data-k="hb-dihapus">'),
    'Gerak: baris tidak masuk bergiliran': ('hcss', 'animation: masukChip 420ms cubic-bezier(.2,.8,.2,1) backwards; animation-delay: calc(var(--urut, 0) * 26ms); transition: background-color 220ms ease, box-shadow', 'transition: background-color 220ms ease, box-shadow'),
    'Gerak: "kurangi gerakan" dilupakan': ('hcss', '@media (prefers-reduced-motion: reduce) { .layar-harga .ar-baris, .layar-harga .ar-hp-tombol.yakin, .layar-harga .ar-lega { animation: none; }', '@media (prefers-reduced-motion: reduce) { .layar-harga .ar-lega { animation: none; }'),
    'Gerak: tanpa-gerak.css tidak dibentuk ulang': ('tanpa', 'html.tanpa-gerak .layar-harga .ar-baris, html.tanpa-gerak .layar-harga .ar-hp-tombol.yakin, html.tanpa-gerak .layar-harga .ar-lega { animation: none; }', ''),
    'Rules: produkArsip tidak terbaca staf': ('rules', "'hargaTingkat', 'produkArsip', 'bukuPegangan', 'rutin'] && staf(['ben', 'karyawan'])", "'hargaTingkat', 'bukuPegangan', 'rutin'] && staf(['ben', 'karyawan'])"),
    'Akses: tablet tidak mendengar produkArsip': ('akses', "'hargaTingkat', 'produkArsip', 'bukuPegangan'], pengaturan:", "'hargaTingkat', 'bukuPegangan'], pengaturan:"),
}
# kontrol kode ASAP uji ini sendiri (dijalankan di asap contoh): dua cacat yang membuat asap data toko gagal palsu 16 Des 2026 wajib ketahuan
RUSAK_ASAP = {
    'asap menghitung hapusan lama owner sebagai hapusan asap ini': ("var uBaru = uDihapus.filter(function (k) { return uLama.indexOf(k) < 0; });", "var uBaru = uDihapus;"),
    'asap mengukur daftar sesudah pulihkan (daftar tampak naik)': ("kat: [uD0.kat, uD1.kat], db: [uD0.db, uD1.db], km: [uD0.km, uD1.km], jb: [uD0.jb, uD1.jb],",
                                                                  "kat: [uD0.kat, uUkurDaftar().kat], db: [uD0.db, uUkurDaftar().db], km: [uD0.km, uUkurDaftar().km], jb: [uD0.jb, uUkurDaftar().jb],"),
    'asap memulihkan hapusan lama lalu mengukur daftar': ("var uPulihOk = null; var uK1 = uBaru[0] || uDihapus[0];\n  if (uK1) { uTerapkan(arSusunPulihHapus(uK1, WC));",
                                                         "var uPulihOk = null; var uK1 = uLama[0];\n  if (uK1) { uTerapkan(arSusunPulihHapus(uK1, WC)); uD1 = uUkurDaftar();"),
}


def baca_layar():
    return dict((k, open(os.path.join(AKAR, p), encoding='utf-8').read()) for k, p in BERKAS.items())


if __name__ == '__main__':
    js = uji_kunci_periode.satu_lingkup(bundel_baru.bundel(MODUL))
    T = baca_layar()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, (b, a, ganti) in RUSAK_LAYAR.items():
            if T[b].count(a) != 1: print('KONTROL BASI  ' + nama + ' (jangkar ' + str(T[b].count(a)) + '×)'); kode = 3; continue
            T2 = dict(T); T2[b] = T[b].replace(a, ganti); g = periksa_layar(T2)
            if not g and b == 'harga':   # kode arKonteks harga.js juga DIJALANKAN di uji logika
                _, g, _ = utama(js, T2[b], False)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        for nama, (a, ganti) in RUSAK.items():
            if js.count(a) != 1: print('KONTROL BASI  ' + nama + ' (jangkar ' + str(js.count(a)) + '×)'); kode = 3; continue
            _, g, _ = utama(js.replace(a, ganti), T['harga'], False)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        for nama, (a, ganti) in RUSAK_ASAP.items():
            if SKENARIO.count(a) != 1: print('KONTROL BASI  ' + nama + ' (jangkar ' + str(SKENARIO.count(a)) + '×)'); kode = 3; continue
            _, g, _ = utama(js, T['harga'], False, SKENARIO.replace(a, ganti))
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g, _ = utama(js, T['harga'], False)   # kotak pasir + asap contoh (sama dengan CI)
    gl = periksa_layar(T); g = g + gl; l += len(periksa_layar(dict((k, '') for k in T))) - len(gl)   # tiap pemeriksaan statis yang lulus = satu lulus
    print('HAPUS PERMANEN ARSIP (kotak pasir + asap contoh): %d lulus · %d gagal' % (l, len(g)))
    for x in g: print('   ✗ ' + x)
    p = cadangan_toko()
    if p:
        _, gc, asap = utama(js, T['harga'], True)   # kotak pasirnya sama dengan putaran pertama; yang dipakai cuma asapnya
        if not asap:
            g.append('asap data toko tidak berjalan: ' + '; '.join(gc)[:300]); print('ASAP DATA TOKO: ✗ tidak berjalan — ' + '; '.join(gc)[:300])
        else:
            print('ASAP DATA TOKO (%s, baca saja): %d nama di Produk arsip · %d lolos penjaga → %d dihapus permanen dalam %d kiriman · %d sudah dihapus permanen sebelumnya · sebab tertahan: %s'
                  % (os.path.basename(p), asap['arsip'], asap['bisa'], asap['baru'], asap['kiriman'], asap['lama'], json.dumps(asap['sebab'], ensure_ascii=False)))
            print('   laba Agu–Des per bulan, neraca tiap akhir bulan, buku stok & kemasan byte-sama: %s · nota/kedatangan/adukan utuh: %s · pulihkan satu dari Menu: %s' % (asap['sama'], asap['notaSama'], asap['pulihOk']))
            print('   sebelum → sesudah hapus (diukur sebelum pulihkan): Laporan › Harga beli (semua waktu) %d → %d kelompok (%d disembunyikan) · Katalog harga %d → %d baris · daftar Stok %d → %d · Kelas mutu %d → %d · Jenis beras %d → %d'
                  % (tuple(asap['hb']) + tuple(asap['kat']) + tuple(asap['db']) + tuple(asap['km']) + tuple(asap['jb'])))
            print('   nama dihapus (sebelumnya & oleh asap ini) yang masih tampil — Harga beli %(hb)d · Stok %(db)d · Stok › HPP %(hpp)d · rak Jual %(rak)d · katalog %(kat)d · katalog HP kasir %(kk)d · pilihan (Barang masuk, Kelas mutu, Jenis beras) %(pilih)d · Stok › Cocokkan %(cocok)d · Retur tanpa nota %(retur)d · Kartu stok %(kartu)d · Stok › Tempat %(tempat)d' % asap['bocor'])
            print('   sebab tertahan tanpa jalan keluar: %d' % asap['tanpaArah'])
            ga = asap_gagal(asap)
            if ga: g.append('asap data toko: ' + ga); print('   ✗ asap data toko: ' + ga)
    else:
        print('ASAP DATA TOKO: tidak ada cadangan di _privat/ — dilewati (asap contoh tetap berjalan)')
    sys.exit(2 if g else 0)
