#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_jurnal_aset.py — modul ERP no. 70 ASET TETAP & PENYUSUTAN (owner 26 Nov 2026, sensus ulang 26 Nov bagian 2). KOTAK PASIR (nama & angka CONTOH, bukan angka
toko), jsc saja, TANPA peramban. Jam dikunci Minggu 20 Des 2026 10:00 WIB. Angka harapan penyusutan dihitung TERPISAH (Python, rumus garis lurus harian) dan
ditanam sebagai angka.
  AS0 daftar kosong: laba & neraca byte-sama (tanpa kolom baru); isian lama tetap dipakai Neraca sampai daftar punya satu barang.
  AS1 susut harian: hari beli, akhir umur, sesudah umur, nilai sisa; Σ hari = bulan persis; sebelum tanggal mulai (bawaan 1 Des 2026) TIDAK memotong laba.
  AS2 laba: ugLabaBersih = laba mesin ± lebih/kurang kas − penyusutan + uang keluar yang ditunjuk (≤ nominal catatan, di bulan catatannya).
  AS3 neraca: nilai buku per tanggal, isian lama diganti, kekayaan ikut, seimbang, catatan menyebut aset bawaan & penyusutan sebelum mulai.
  AS4 semua identitas laba yang disusun ulang dari bagiannya menutup: Ke mana laba kotor, Kendali biaya, KPI laba usaha, terjun Laba, laba-rugi berkop.
  AS5 tunjuk Uang keluar: hanya biaya toko (bukan ambil pribadi / potongan QRIS), harga ≤ nominal, satu catatan satu aset, tanggal ikut catatan.
  AS6 bulan terkunci: simpan / hapus / ganti tanggal mulai yang menggeser laba bulan terkunci DITOLAK; yang tidak menggeser boleh.
  AS7 isian: nama, jenis, harga bulat, tanggal ≤ hari ini, umur 1–600 (kosong = bawaan jenis), sisa 0..< harga; hapus dua ketukan; dokumen membawa kolom lain.
  ASAP: cadangan toko lokal (bila ada) — tanpa aset byte-sama; dengan aset contoh (menunjuk uang keluar toko terbesar bulan terakhir + barang bawaan) semua
        identitas laba menutup, neraca seimbang, berkop baris terakhir = laba bersih.

    python3 alat-uji/uji_jurnal_aset.py            → N lulus · 0 gagal
    python3 alat-uji/uji_jurnal_aset.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_kpi_laba, uji_kunci_periode, uji_ringkasan_baru  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
AS = 'baru/js/layar/aset-tetap-logika.js'; UG = 'baru/js/layar/uang-logika.js'; LG = 'baru/js/layar/laporan-logika.js'; KB = 'baru/js/layar/kendali-biaya-logika.js'
KL = 'baru/js/layar/kpi-laba-logika.js'; JL = 'baru/js/layar/jurnal-logika.js'; WT = 'baru/js/layar/waktu-tutup-logika.js'
# TB-5: panel jurnal ikut dijalankan di jsc (h dari dom.js) — lampu & Neraca saldo diperiksa dari HTML-nya
JP = 'baru/js/layar/jurnal-panel.js'
# T1 (tutup buku): panel aset tetap ikut dijalankan di jsc — pita "menunjuk uang keluar yang sudah tidak ada" & lembar ubah sesudah tutup buku
AP = 'baru/js/layar/aset-panel.js'
MODUL = bundel_baru.lengkapi(list(dict.fromkeys(uji_kpi_laba.MODUL + [AS, JL, 'baru/js/inti/dom.js', JP, AP])))
SUMBER = {'laporan': 'baru/js/layar/laporan.js', 'panel': 'baru/js/layar/aset-panel.js', 'as': AS, 'index': 'baru/index.html', 'pages': '.github/workflows/pages.yml', 'baca': 'baru/BACA-DULU.md',
          'rules': 'firestore.rules', 'css': 'baru/css/laporan.css', 'peta': 'alat-uji/peta_akses.py', 'bundel': 'alat-uji/bundel_baru.py', 'lg': LG, 'jl': JL, 'jp': 'baru/js/layar/jurnal-panel.js'}
JAM = "var __KINI = new Date('2026-12-20T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"

KOTAK = {
  'penjualan': [
    {'id': 1001, 'tanggal': '2026-11-20', 'jam': '09:00', 'caraBayar': 'Tunai', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 50, 'hargaTotal': 1000000, 'hppTotalSaatJual': 900000, 'trxId': 't1'},
    {'id': 1002, 'tanggal': '2026-12-03', 'jam': '10:00', 'caraBayar': 'Tunai', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 100, 'hargaTotal': 2000000, 'hppTotalSaatJual': 1700000, 'trxId': 't2'},
    {'id': 1003, 'tanggal': '2026-12-10', 'jam': '11:00', 'caraBayar': 'QRIS', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 25, 'hargaTotal': 500000, 'hppTotalSaatJual': 420000, 'trxId': 'q1'},
  ],
  'pengeluaranHarian': [
    {'id': 3001, 'tanggal': '2026-11-10', 'jam': '12:00', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'Timbangan duduk 150 kg', 'nominal': 1500000, 'dari': 'laci'},
    {'id': 3002, 'tanggal': '2026-12-05', 'jam': '12:00', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'Plastik', 'nominal': 50000, 'dari': 'laci'},
    {'id': 3003, 'tanggal': '2026-12-06', 'jam': '12:00', 'kategori': 'owner', 'keterangan': 'Makan', 'nominal': 200000, 'dari': 'laci'},
    {'id': 'mdr-2026-12-10', 'tanggal': '2026-12-10', 'jam': '21:00', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'Potongan QRIS (MDR)', 'nominal': 3500, 'dari': 'rekening', 'mdr': True},
    {'id': 3005, 'tanggal': '2026-12-07', 'jam': '12:00', 'kategori': 'tokoDompet', 'untuk': 'toko', 'keterangan': 'Rak besi', 'nominal': 900000},
    {'id': 3006, 'tanggal': '2026-11-12', 'jam': '12:00', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'Etalase kaca', 'nominal': 700000, 'dari': 'laci'},
  ],
  'pengaturan': [{'id': 'titikKas', 'tanggal': '2026-11-01', 'laci': 3000000, 'brankas': 0, 'rekening': 0, 'amplop': 0, 'diubahPada': '2026-11-01T14:00:00.000Z'}],
  'aturanToko': [],
}
# angka harapan (Python, terpisah dari kode): garis lurus harian, round half up — A1 Timbangan 4.800.000 beli 15 Jan 2026 umur 48 bln (1.461 hari),
# A2 Timbangan duduk dari uang keluar 3001 1.500.000 beli 10 Nov 2026 umur 48 bln (1.461 hari)
HARAP = {'A1': {'2026-01-15': 3285, '2026-11-26': 1038193, '2026-11-30': 1051335, '2026-12-20': 1117043, '2026-12-31': 1153183, '2030-01-14': 4800000},
         'A2': {'2026-11-30': 21561, '2026-12-20': 42094, '2026-12-31': 53388},
         'A1des20': 65708, 'A1des': 101848, 'duaDes20': 86241, 'duaDes': 133675, 'rakDes': 10267, 'tigaDes': 143942, 'bukuA1': 3682957, 'bukuA2': 1457906}


# ---------- JURNAL (modul ERP no. 69): kotak pasir kaya = kotak uji_laporan_baru (jam 19 Sep 2026) + catatan yang menyentuh semua jalur jurnal ----------
import copy, uji_laporan_baru  # noqa: E402
KOTAK_JR = copy.deepcopy(uji_laporan_baru.KOTAK)
KOTAK_JR['penjualan'] += [
  {'id': 'k1', 'tanggal': '2026-09-11', 'jam': '10:00', 'caraBayar': 'Kredit', 'namaPelanggan': 'Pak Lebih', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 20, 'hargaTotal': 300000, 'hppTotalSaatJual': 260000, 'trxId': 'k1'},
  {'id': 'q9', 'tanggal': '2026-09-18', 'jam': '10:00', 'caraBayar': 'QRIS', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 8, 'hargaTotal': 120000, 'hppTotalSaatJual': 100000, 'trxId': 'q9'},
  {'id': 'k9', 'tanggal': '2026-09-18', 'jam': '11:00', 'caraBayar': 'Kredit', 'namaPelanggan': '', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 5, 'hargaTotal': 80000, 'hppTotalSaatJual': 70000, 'trxId': 'k9'},
  {'id': 'n9', 'tanggal': '2026-09-18', 'jam': '12:00', 'caraBayar': 'Tunai', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 4, 'hargaTotal': 60000, 'trxId': 'n9'}]
KOTAK_JR['piutangMutasi'] += [{'id': 802, 'tipe': 'bayar', 'namaPelanggan': 'Pak Lebih', 'nominal': 350000, 'tanggal': '2026-09-12', 'jam': '10:00', 'caraBayar': 'QRIS'},
  {'id': 803, 'tipe': 'saldoAwal', 'namaPelanggan': 'Bu Hapus', 'nominal': 200000, 'tanggal': '2026-08-15'}, {'id': 804, 'tipe': 'hapusBuku', 'namaPelanggan': 'Bu Hapus', 'nominal': 150000, 'tanggal': '2026-09-14', 'alasan': 'pindah kota'}]
KOTAK_JR['retur'] = [{'id': 'r1', 'tanggal': '2026-09-13', 'jam': '12:00', 'kondisi': 'utuh', 'jenisAsal': 'karung', 'merkSumber': 'Angsa', 'totalKg': 10, 'nominalRefund': 140000, 'hppKembali': 130000},
  {'id': 'r2', 'tanggal': '2026-09-14', 'jam': '12:00', 'kondisi': 'tidak_utuh', 'jenisAsal': 'karung', 'merkSumber': 'IR64 Apex', 'totalKg': 2, 'nominalRefund': 0, 'selisihHargaTukar': -25000, 'tukarModel': 'kreditBarang'}]
KOTAK_JR['kasbonMutasi'] += [{'id': 702, 'tipe': 'bayar', 'namaPegawai': 'Alfa Contoh', 'nominal': 50000, 'tanggal': '2026-09-12', 'caraBayar': 'Tunai'}, {'id': 703, 'tipe': 'bayar', 'namaPegawai': 'Alfa Contoh', 'nominal': 100000, 'tanggal': '2026-08-31', 'caraBayar': 'Potong gaji'}]
KOTAK_JR['modalOwner'] += [{'id': 'm2', 'tanggal': '2026-09-15', 'jam': '09:00', 'tipe': 'tarik', 'nominal': 1000000, 'tempat': 'brankas', 'catatan': 'Usaha lain'},
  {'id': 'm3', 'tanggal': '2026-09-16', 'jam': '09:00', 'tipe': 'setor', 'pinjaman': True, 'pasangan': 'uo1', 'nominal': 2000000, 'tempat': 'rekening', 'catatan': 'Pinjaman owner ke toko (bukan modal)'}]
KOTAK_JR['utangOwnerMutasi'] = [{'id': 'uo1', 'tanggal': '2026-09-16', 'jam': '09:00', 'tipe': 'saldoAwal', 'pinjaman': True, 'nominal': 2000000}, {'id': 'uo2', 'tanggal': '2026-09-18', 'jam': '09:00', 'tipe': 'bayar', 'nominal': 500000, 'dari': 'laci'}]
KOTAK_JR['pengeluaranHarian'] += [{'id': 'h9', 'kategori': 'tokoDompet', 'tanggal': '2026-09-17', 'jam': '09:00', 'keterangan': 'Timbangan', 'nominal': 1200000}]
KOTAK_JR['batchMasuk'] += [{'id': 'b2', 'tanggal': '2026-09-05', 'jam': '08:00', 'pemasok': 'TOKO TUNAI', 'caraBayar': 'tunai', 'biayaBongkar': 50000, 'merkList': [{'id': 'b20', 'merk': 'Angsa', 'satuan': 'karung', 'beratKarung': 50, 'jumlahKarung': 4, 'totalKg': 200, 'hargaPerKg': 13200, 'subtotalHarga': 2640000}]},
  {'id': 'b0', 'tanggal': '2026-08-08', 'jam': '07:00', 'pemasok': 'STOK AWAL', 'stokAwal': True, 'biayaBongkar': 0, 'merkList': [{'id': 'b00', 'merk': 'Kembang', 'satuan': 'karung', 'beratKarung': 25, 'jumlahKarung': 4, 'totalKg': 100, 'hargaPerKg': 12000, 'subtotalHarga': 1200000}]}]
KOTAK_JR['utangPemasokMutasi'] += [{'id': 902, 'tipe': 'saldoAwal', 'pemasok': 'SEJATI CONTOH', 'nominal': 3000000, 'bonTanggal': '2026-07-31', 'tanggal': '2026-08-08'}]
KOTAK_JR['stokBahanKemasan'] = [{'id': 'bk1', 'tipe': 'beli', 'jenis': 'kantong5', 'jumlah': 100, 'hargaTotal': 150000, 'tanggal': '2026-09-06'}]
KOTAK_JR['tutupHari'] = [{'id': '2026-09-15', 'tanggal': '2026-09-15', 'jam': '21:00', 'selisihLaci': 0, 'diubahPada': '2026-09-15T14:00:00.000Z', 'sistemBaru': True, 'titik': {'laci': 2000000, 'brankas': 10000000, 'rekening': 3000000, 'amplop': 1000000}},
  {'id': '2026-09-16', 'tanggal': '2026-09-16', 'jam': '21:05', 'selisihLaci': 0}, {'id': '2026-09-17', 'tanggal': '2026-09-17', 'jam': '21:00', 'selisihLaci': -5000, 'diubahPada': '2026-09-17T14:10:00.000Z', 'sistemBaru': True, 'titik': {'laci': 2500000, 'brankas': 9000000, 'rekening': 5100000, 'amplop': 1050000}}]
KOTAK_JR['pengaturan'] = [{'id': 'titikKas', 'tanggal': '2026-09-17', 'laci': 2500000, 'brankas': 9000000, 'rekening': 5100000, 'amplop': 1050000, 'diubahPada': '2026-09-17T14:10:00.000Z'}]
KOTAK_JR['pindahUang'] = [{'id': 'pd1', 'tanggal': '2026-09-18', 'jam': '10:00', 'dari': 'laci', 'ke': 'brankas', 'nominal': 300000, 'alasan': 'Amankan laci', 'biayaAdmin': 0}]
KOTAK_JR['amplopLaba'] += [{'id': 'am2', 'tanggal': '2026-09-18', 'jam': '11:00', 'tipe': 'ambil', 'nominal': 20000, 'ke': 'laci'}]
KOTAK_JR['aturanToko'] = [{'id': 'asetTetap', 'mulai': '2026-09-01', 'aset': [{'id': 'as1', 'nama': 'Rak besi', 'jenis': 'kecil', 'harga': 2400000, 'tanggalBeli': '2026-06-01', 'umurBulan': 48, 'sisa': 0},
  {'id': 'as2', 'nama': 'Timbangan', 'jenis': 'kecil', 'harga': 1200000, 'tanggalBeli': '2026-09-17', 'umurBulan': 48, 'sisa': 0, 'dariKeluar': 'h9'}]}]
JAM_JR = "var __KINI = new Date('2026-09-19T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"

SKENARIO_JR = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
var J = function (x) { return JSON.stringify(x); };
var KINI = new Date('2026-09-19T10:00:00+07:00'); var nId = 950000;
var W = { tanggal: '2026-09-19', jam: '10:00', kini: '2026-09-19T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
__dom['jualKarungBerat'] = { value: '50' };
var K0 = JSON.parse(J(KOTAK_JR)); Object.keys(K0).forEach(function (n) { pasok(n, K0[n]); }); setelSumber('cadangan', 'kotak pasir jurnal');
var E = jrKejadian(); var jml = function (e) { return e.b.reduce(function (a, x) { return a + x[1]; }, 0); };
ok('JR1 tiap entri kejadian seimbang (Σ debit = Σ kredit)', E.length > 20 && E.every(function (e) { return Math.abs(jml(e)) < 0.005; }), J(E.filter(function (e) { return Math.abs(jml(e)) >= 0.005; }).slice(0, 3)));
// baris uang tiap kejadian = gerakan kas mesin + amplop + pindah, per hari per tempat (penentu tempat yang sama)
var place = kantongGerakan(); var G = {}, Jm = {}; var tambah = function (M, t, k, n) { var key = t + '|' + k; M[key] = (M[key] || 0) + n; };
ingatGerakanKas().forEach(function (r) { tambah(G, r.t, place(r), (r.masuk || 0) - (r.keluar || 0)); });
ambilAmplopLaba().forEach(function (a) { if (a.tutupBuku) return; var n = Number(a.nominal) || 0, l = ugAmplopLawan(a); if (a.tipe === 'ambil') { tambah(G, a.tanggal, 'amplop', -n); tambah(G, a.tanggal, l, n); } else { tambah(G, a.tanggal, l, -n); tambah(G, a.tanggal, 'amplop', n); } });
ambilPindahUang().forEach(function (p) { var n = Number(p.nominal) || 0; tambah(G, p.tanggal, p.dari, -n); tambah(G, p.tanggal, p.ke, n); });
E.forEach(function (e) { if (e.k === 'tutup') return; e.b.forEach(function (x) { if (JR_UANG.indexOf(x[0]) >= 0) tambah(Jm, e.t, x[0], x[1]); }); });
var beda = Object.keys(G).concat(Object.keys(Jm)).filter(function (k, i, a) { return a.indexOf(k) === i && Math.abs((G[k] || 0) - (Jm[k] || 0)) >= 0.5; });
ok('JR2 baris uang jurnal = gerakan kas mesin + amplop + pindah, per hari per tempat', beda.length === 0 && Object.keys(G).length > 10, J(beda.map(function (k) { return [k, G[k], Jm[k]]; })));
var jrCari = function (id) { return E.find(function (e) { return e.id === String(id); }); }; var akun = function (e) { return e ? e.b.map(function (x) { return x[0] + ':' + x[1]; }).join(' ') : 'tidak ada'; };
// paket A (UK-10): malam 17 Sep bertutup ulang (20.30 kurang 3.000, 21.00 kurang 2.000) — kejadian tutup jurnal = selisih malam (dokumen + riwayat), laba jurnal = Laporan
(function () {
  var T = JSON.parse(J(KOTAK_JR.tutupHari)); var t17 = T.find(function (d) { return d.tanggal === '2026-09-17'; }); t17.riwayat = [Object.assign({}, t17, { jam: '20:30', selisihLaci: -3000, digantiPada: '2026-09-17T14:10:00.000Z' })]; t17.selisihLaci = -2000; pasok('tutupHari', T);
  var e17 = jrKejadian().find(function (e) { return e.id === 'th|2026-09-17'; }); var L = jrLaba('2026-09-01', '2026-09-19');
  ok('JR3 tutup ulang (UK-10): kejadian tutup 17 Sep = laci −5.000 / lebih-kurang kas +5.000 (jumlah kedua tutup) & laba jurnal = Laporan', akun(e17) === 'laci:-5000 lebihKurang:5000' && L.cocok && L.laba === ugLabaBersih('2026-09-01', '2026-09-19').labaBersih, akun(e17) + ' | ' + J([L.laba, L.laporan]));
  pasok('tutupHari', JSON.parse(J(KOTAK_JR.tutupHari)));
})();
ok('JR3 nota bon bernama: piutang + / penjualan − / HPP + / persediaan −', akun(jrCari('k1')) === 'piutang:300000 penjualan:-300000 hpp:260000 persediaan:-260000', akun(jrCari('k1')));
ok('JR3 nota QRIS masuk rekening; bon tanpa nama ke "bon tanpa nama"; nota tanpa modal ke "penjualan tanpa harga modal" (di luar laba)', akun(jrCari('q9')) === 'rekening:120000 penjualan:-120000 hpp:100000 persediaan:-100000' && /^bonTanpaNama:80000 penjualan:-80000/.test(akun(jrCari('k9'))) && akun(jrCari('n9')) === 'laci:60000 jualTanpaModal:-60000', [akun(jrCari('q9')), akun(jrCari('k9')), akun(jrCari('n9'))].join(' | '));
ok('JR3 pinjaman owner: uang masuk rekening ↔ akun antara ↔ utang ke owner (antara nol)', akun(jrCari('m3')) === 'rekening:2000000 antara:-2000000' && akun(jrCari('uo1')) === 'antara:2000000 utangOwner:-2000000', akun(jrCari('m3')) + ' | ' + akun(jrCari('uo1')));
ok('JR3 kasbon potong gaji = upah belum dibayar berkurang (bukan uang masuk); belanja dompet owner = utang ke owner', akun(jrCari(703)) === 'biayaBelum:100000 kasbon:-100000' && akun(jrCari('h9')) === 'biayaHarian:1200000 utangOwner:-1200000', akun(jrCari(703)) + ' | ' + akun(jrCari('h9')));
ok('JR3 retur: uang kembali dari laci + modal kembali ke stok; tukar tambah = uang masuk di luar laba', /^retur:140000 laci:-140000 persediaan:\d+ hppKembali:-\d+$/.test(akun(jrCari('r1'))) && akun(jrCari('r2')) === 'laci:25000 tukarTambah:-25000', akun(jrCari('r1')) + ' | ' + akun(jrCari('r2')));
ok('JR3 stok awal & bon pemasok lama = saldo awal; beras tunai + bongkar dari laci', akun(jrCari('b0')) === 'persediaan:1200000 saldoAwal:-1200000' && akun(jrCari(902)) === 'saldoAwal:3000000 utangPemasok:-3000000' && akun(jrCari('b2')) === 'persediaan:2690000 laci:-2690000', [akun(jrCari('b0')), akun(jrCari(902)), akun(jrCari('b2'))].join(' | '));
ok('JR3 aset: barang bawaan = modal berupa barang; barang dari uang keluar dompet = keluar dari biaya', akun(jrCari('as1')) === 'asetTetap:2400000 asetBawaan:-2400000' && akun(jrCari('as2')) === 'asetTetap:1200000 biayaJadiAset:-1200000', akun(jrCari('as1')) + ' | ' + akun(jrCari('as2')));
['2026-08', '2026-09'].forEach(function (k) {
  var sampai = k === '2026-09' ? '2026-09-19' : '2026-08-31'; var P = jrPeriode(k + '-01', sampai); var L = jrLaba(k + '-01', sampai);
  ok('JR4 ' + k + ': semua entri seimbang, saldo awal + entri = saldo akhir tiap akun, Σ saldo = 0', P.seimbang && P.menutup && P.awalNol && P.akhirNol && P.debit === P.kredit, J([P.tidakSeimbang, P.tidakMenutup.slice(0, 3)]));
  ok('JR5 ' + k + ': laba jurnal = laba Laporan (ugLabaBersih) sampai rupiah, termasuk penyusutan & uang keluar yang jadi aset', L.cocok && L.laba === ugLabaBersih(k + '-01', sampai).labaBersih, J([L.laba, L.laporan, L.beda]));
});
var Lag = jrLaba('2026-08-01', '2026-08-31'); ok('JR5 Agustus: penyusutan sebelum mulai (1 Sep) TIDAK di laba — masuk "penyusutan sebelum mulai"', !Lag.rinci.find(function (r) { return r.akun === 'penyusutan'; }).n && jrPeriode('2026-08-01', '2026-08-31').baris.find(function (r) { return r.akun === 'susutSebelum'; }).debit > 0);
var C = jrCocok('2026-09-19', KINI);
ok('JR6 uang per tempat jurnal = saldoKantong (laci · brankas · rekening · amplop)', C.uangAda && C.uangCocok && C.uang.every(function (u) { return u.mesin !== null; }), J(C.uang));
ok('JR7 neraca: tiap baris bersama = Neraca Laporan (uang, stok, piutang, kasbon, piutang pemasok, aset tetap, utang pemasok, utang owner, modal)', C.bersamaCocok && C.bersama.every(function (r) { return r.laporan !== null; }), J(C.bersama));
ok('JR7 beda "belum terjelaskan" Neraca terurai PERSIS jadi baris bernama; beda buku pembantu 0; akun antara 0', C.pecahCocok && C.bedaBuku === 0 && C.antara === 0 && C.selisihBuku !== null, J([C.selisihBuku, C.pecahanJumlah, C.pecahan]));
ok('JR7 uang dihitung ulang dipecah: patokan pertama 15 Sep (posisi uang awal) + sesudahnya; jumlah keduanya = akun', C.uangPertama && C.uangPertama.tanggal === '2026-09-15' && C.pecahan.some(function (r) { return /patokan pertama 15 Sep 2026/.test(r.nama); }) && Math.abs(C.pecahan.filter(function (r) { return /^Uang /.test(r.nama); }).reduce(function (a, r) { return a + r.n; }, 0) - C.penyesuaian.find(function (r) { return r.akun === 'kasDihitung'; }).n) < 1, J([C.uangPertama, C.pecahan]));
ok('JR7 baris khusus: kelebihan bayar Pak Lebih 50.000 (kewajiban), bon tanpa nama 80.000 (harta), upah belum dibayar muncul', C.khusus.some(function (r) { return r.akun === 'lebihPelanggan' && r.n === 50000; }) && C.khusus.some(function (r) { return r.akun === 'bonTanpaNama' && r.n === 80000; }), J(C.khusus));
ok('JR7 stok jurnal = stok Neraca (dinilai ulang ke harga modal terakhir; selisihnya di "selisih nilai persediaan")', C.bersama[1].jurnal === C.NP.N.stok && C.penyesuaian.some(function (r) { return r.akun === 'nilaiStok'; }), J(C.penyesuaian));
var B = jrBukuBesar('laci', '2026-09-01', '2026-09-19'); ok('JR8 buku besar uang di laci: saldo berjalan = saldo akhir', B.cocok && B.baris.length > 3, J([B.awal, B.akhir, B.baris.length]));
var C8 = jrCocok('2026-08-31', KINI); ok('JR8 neraca 31 Agu (sebelum ada patokan uang): uang belum bisa dicocokkan, baris lain tetap sama; beda buku BELUM BISA DIHITUNG (pecahCocok null, bukan false — TB-5)', !C8.uangAda && C8.bersama.filter(function (r) { return r.laporan !== null; }).every(function (r) { return r.cocok; }) && C8.selisihBuku === null && C8.pecahCocok === null, J([C8.selisihBuku, C8.pecahCocok, C8.bersama]));
// TB-5: bulan sebelum patokan uang pertama — lampu uang & neraca NETRAL (titik redup), bukan merah "baris sama"; Neraca saldo menandai uang yang dihitung dari nol
(function () {
  var nyala = function (L, id) { return L.find(function (x) { return x.id === id; }).nyala; };
  var L8 = jrLampu(jrBulan('2026-08', KINI)), L9 = jrLampu(jrBulan('2026-09', KINI));
  ok('TB-5 lampu Agustus (sebelum patokan): uang & neraca null (netral), seimbang & laba hijau · September (berpatokan): keempatnya hijau', nyala(L8, 'uang') === null && nyala(L8, 'neraca') === null && nyala(L8, 'seimbang') === true && nyala(L8, 'laba') === true && L9.every(function (x) { return x.nyala === true; }), J([L8, L9]));
  var gambar = function (key, tab) { return gambarJurnal({ bulanJr: key, tabJr: tab }, 'hp', KINI, [{ key: key, pendek: key }], function (L, a) { return a; }).html; };
  var lampu = function (html, id) { var m = html.match(new RegExp('<div class="([a-z]*)" data-aksi="jrTab" data-t="cocok" data-k="jl-' + id + '"><i></i><span>[^<]*</span><b>([^<]*)</b>')); return m ? [m[1], m[2]] : null; };
  var g8 = gambar('2026-08', 'saldo'), g9 = gambar('2026-09', 'saldo'), c8 = gambar('2026-08', 'cocok');
  ok('TB-5 panel Agustus: lampu uang & neraca TANPA kelas merah ("belum ada patokan" · "baris sama · beda buku belum bisa dihitung"); September tetap hijau', J(lampu(g8, 'uang')) === J(['', 'belum ada patokan']) && J(lampu(g8, 'neraca')) === J(['', 'baris sama · beda buku belum bisa dihitung']) && J(lampu(g9, 'uang')) === J(['hijau', 'empat tempat cocok']) && J(lampu(g9, 'neraca')) === J(['hijau', 'beda buku terurai']) && !/class="merah"/.test(g8), J([lampu(g8, 'uang'), lampu(g8, 'neraca'), lampu(g9, 'uang'), lampu(g9, 'neraca')]));
  var nama = function (html, k) { var i = html.indexOf('data-k="ja-' + k + '"'); return i < 0 ? null : html.slice(i, html.indexOf('</span>', i)); };
  var ada = JR_UANG.filter(function (k) { return nama(g8, k) !== null; }); var tanda = /belum ada patokan — dihitung dari nol/;
  var cek8 = (c8.match(/class="jr-cek ([a-z]*)" data-k="jcu-/g) || []);
  ok('TB-5 Neraca saldo Agustus: tiap baris uang bertanda "belum ada patokan — dihitung dari nol" (baris lain tidak); September tanpa tanda · Cocokkan Agustus: baris uang tanpa pembanding netral', ada.length > 0 && ada.every(function (k) { return tanda.test(nama(g8, k)); }) && g8.split('dihitung dari nol').length - 1 === ada.length && !tanda.test(g9)
    && cek8.length === 4 && cek8.every(function (x) { return x === 'class="jr-cek " data-k="jcu-'; }), J([ada, ada.map(function (k) { return nama(g8, k); }), cek8]));
})();
// paket A (TB-4): catatan yang dicatat SESUDAH patokan 17 Sep (tutup 21:00, patokan kas dipasang 21:10) — jurnal = buku kas harian (khPosisi), setel patokan tidak
// "membuang" catatan susulan. Satu kasus per jenis catatan; jam dari dokumen asal (nota, bayar ke owner) atau baris kas mesin (kedatangan, tagihan, gaji, kantong).
(function () {
  var simpan = {}; ['penjualan', 'utangOwnerMutasi', 'batchMasuk', 'biayaBulanan', 'slipUpah', 'stokBahanKemasan', 'pindahUang'].forEach(function (k) { simpan[k] = cacheMentah((KOLEKSI.find(function (x) { return x.nama === k; }) || {}).cache).slice(); });
  var pk0 = function () { var P = jrPeriode('2026-09-01', '2026-09-19'); return { P: P, e: P.entri.find(function (e) { return e.id === 'pk|2026-09-17'; }) || null }; };
  var B0 = pk0(); var setel0 = J(B0.e ? B0.e.b : null);
  var kasus = function (nama, dok, tempat, n) {
    terapkanKeCache(dok); var Z = jrSaldo('2026-09-17'), K = khPosisi('2026-09-17'); var B = pk0();
    ok('TB-4 ' + nama + ': saldo jurnal 17 Sep = buku kas harian (' + tempat + ' ' + (n > 0 ? '+' : '−') + Math.abs(n) + ' sesudah patokan), entri "Uang disetel" 17 Sep TIDAK berubah, jurnal September tetap seimbang & menutup',
      ['laci', 'brankas', 'rekening', 'amplop'].every(function (k) { return Math.abs(Z.saldo[k] - K[k]) < 0.5; }) && Math.abs(K.susulan[tempat] - n) < 0.5 && J(B.e ? B.e.b : null) === setel0 && B.P.seimbang && B.P.menutup,
      J([Z.saldo.laci, Z.saldo.brankas, K.laci, K.brankas, K.susulan, B.e && B.e.b, setel0, B.P.tidakMenutup.slice(0, 2)]));
    Object.keys(simpan).forEach(function (k) { pasok(k, simpan[k]); }); };
  kasus('nota tunai 21:30', [{ koleksi: 'penjualan', data: { id: 'tb4n', trxId: 'tb4n', tanggal: '2026-09-17', jam: '21:30', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: 100000, hppTotalSaatJual: 90000 } }], 'laci', 100000);
  var Cn = (function () { terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'tb4n', trxId: 'tb4n', tanggal: '2026-09-17', jam: '21:30', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: 100000, hppTotalSaatJual: 90000 } }]);
    var C1 = jrCocok('2026-09-17', KINI); pasok('penjualan', simpan.penjualan); return C1; })();
  ok('TB-4 nota tunai 21:30: neraca jurnal 17 Sep cocok — uang per tempat = buku kas harian (khPosisi, bukan saldoKantong tanpa susulan)', Cn.uangAda && Cn.uangCocok, J(Cn.uang));
  kasus('bayar utang ke owner dari brankas 22:00 (pola 18 Okt)', [{ koleksi: 'utangOwnerMutasi', data: { id: 'tb4o', tanggal: '2026-09-17', jam: '22:00', tipe: 'bayar', nominal: 300000, dari: 'brankas' } }], 'brankas', -300000);
  kasus('bongkar kedatangan bon 23:40 (baris mesin tanpa jam)', [{ koleksi: 'batchMasuk', data: { id: 'tb4b', tanggal: '2026-09-17', jam: '23:40', pemasok: 'RODA CONTOH', caraBayar: 'utang', biayaBongkar: 50000, merkList: [{ id: 'tb4b0', merk: 'Angsa', satuan: 'karung', beratKarung: 50, jumlahKarung: 1, totalKg: 50, hargaPerKg: 13000, subtotalHarga: 650000 }] } }], 'laci', -50000);
  var b9 = JSON.parse(J(simpan.biayaBulanan.find(function (x) { return x.bulan === '2026-09'; })));
  kasus('tagihan internet dibayar 22:30 (jamBayarPos)', [{ koleksi: 'biayaBulanan', data: Object.assign({}, b9, { internet: 250000, tanggalBayarPos: { internet: '2026-09-17' }, dariPos: { internet: 'laci' }, jamBayarPos: { internet: '22:30' } }) }], 'laci', -250000);
  var KG = 'Gama · 17 Sep 2026';
  kasus('gaji dibayar 22:40 (slip upah)', [{ koleksi: 'biayaBulanan', data: Object.assign({}, b9, { gaji: 120000, rincianGaji: [{ nama: KG, hari: 2, gaji: 120000 }], tanggalBayarGaji: { [KG]: '2026-09-17' }, dariPos: { ['gaji:' + KG]: 'laci' } }) },
    { koleksi: 'slipUpah', data: { id: 'tb4s', jenis: 'upah', nama: 'Gama', tanggal: '2026-09-17', jam: '22:40', kunci: KG, upah: 120000, diterima: 120000, bulanan: [{ bulan: '2026-09', gaji: 120000, kunci: KG }] } }], 'laci', -120000);
  kasus('pindah laci → brankas 22:15', [{ koleksi: 'pindahUang', data: { id: 'tb4p', tanggal: '2026-09-17', jam: '22:15', dari: 'laci', ke: 'brankas', nominal: 200000, alasan: 'Amankan ke brankas', biayaAdmin: 0 } }], 'brankas', 200000);
  kasus('beli kantong 23:00 (cap waktu id)', [{ koleksi: 'stokBahanKemasan', data: { id: new Date('2026-09-17T23:00:00+07:00').getTime() + 0.25, tipe: 'beli', jenis: 'kantong5', jumlah: 10, hargaTotal: 20000, tanggal: '2026-09-17' } }], 'laci', -20000);
})();
// koreksi owner
var tolakK = function (d) { return susunKoreksi(d, W, KINI).tolak || ''; };
var dK = { tanggal: '2026-09-18', ket: 'Upah lembur lupa dicatat', baris: [{ akun: 'labaKoreksi', d: '75.000', k: '' }, { akun: 'utangLain', d: '', k: '75.000' }] };
ok('JR9 koreksi: akun uang / stok / piutang ditolak; tidak seimbang ditolak; dua sisi di satu baris ditolak; alasan wajib', /tidak bisa dikoreksi/.test(tolakK({ tanggal: '2026-09-18', ket: 'x uji', baris: [{ akun: 'laci', d: '1000' }, { akun: 'labaKoreksi', k: '1000' }] })) && /tidak bisa dikoreksi/.test(tolakK({ tanggal: '2026-09-18', ket: 'x uji', baris: [{ akun: 'persediaan', d: '1000' }, { akun: 'labaKoreksi', k: '1000' }] }))
  && /Belum seimbang/.test(tolakK({ tanggal: '2026-09-18', ket: 'x uji', baris: [{ akun: 'labaKoreksi', d: '1000' }, { akun: 'utangLain', k: '900' }] })) && /SATU sisi/.test(tolakK({ tanggal: '2026-09-18', ket: 'x uji', baris: [{ akun: 'labaKoreksi', d: '1000', k: '1000' }, { akun: 'utangLain', k: '0' }] })) && /alasan/.test(tolakK({ tanggal: '2026-09-18', ket: '', baris: dK.baris })));
pasok('aturanToko', cacheMentah('aturan').concat([{ id: 'kunciPeriode', sampaiBulan: '2026-08', riwayat: [] }]));
ok('JR9 koreksi bertanggal bulan terkunci ditolak', /sudah dikunci/.test(tolakK(Object.assign({}, dK, { tanggal: '2026-08-20' }))));
var LL = ugLabaBersih('2026-09-01', '2026-09-19').labaBersih; var RK = susunKoreksi(dK, W, KINI); terapkanKeCache(RK.dokumen);
var Lk = jrLaba('2026-09-01', '2026-09-19'); var Ck = jrCocok('2026-09-19', KINI);
ok('JR9 sesudah koreksi: laba JURNAL turun 75.000, laba Laporan TETAP; selisihnya disebut sebagai koreksi; neraca tetap terurai', Lk.cocok && Lk.koreksi === -75000 && Lk.laba === LL - 75000 && ugLabaBersih('2026-09-01', '2026-09-19').labaBersih === LL && Ck.cocok && Ck.khusus.some(function (r) { return r.akun === 'utangLain' && r.n === 75000; }) && /laba JURNAL September 2026 turun Rp75\.000/.test(RK.patch.kabar), J([Lk, RK.patch.kabar]));
var idK = jrKoreksi().entri[0].id; var Hy = susunHapusKoreksi(idK, W, false); ok('JR9 hapus koreksi: ketukan pertama minta yakin, kedua menghapus', Hy.perluYakin && !Hy.dokumen && susunHapusKoreksi(idK, W, true).dokumen[0].data.entri.length === 0);
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""

SKENARIO = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
var J = function (x) { return JSON.stringify(x); };
var KINI = new Date('2026-12-20T10:00:00+07:00'); var nId = 900000;
var W = { tanggal: '2026-12-20', jam: '10:00', kini: '2026-12-20T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
__dom['jualKarungBerat'] = { value: '50' };
var K0 = JSON.parse(J(KOTAK)); Object.keys(K0).forEach(function (n) { pasok(n, K0[n]); }); setelSumber('cadangan', 'kotak pasir');
var dokAs = function (r) { var d = r && r.dokumen ? r.dokumen.find(function (x) { return x.koleksi === 'aturanToko' && x.data.id === 'asetTetap'; }) : null; return d ? d.data : null; };
var pakai = function (r) { terapkanKeCache(r.dokumen); return r; };
var aturan = function (daftar) { pasok('aturanToko', daftar); };
var draf = function (o) { return Object.assign({ nama: 'Timbangan', jenis: 'kecil', harga: '4.800.000', tanggalBeli: '2026-01-15', umurBulan: '', sisa: '', dariKeluar: '', catatan: '' }, o || {}); };
var bulanL = function (k) { return ugLabaBersih(k + '-01', akhirBulanIso(k)); };

// ---------- AS0 daftar kosong ----------
var L0n = J(bulanL('2026-11')), L0d = J(bulanL('2026-12')), N0 = J(neracaPada(null, KINI));
ok('AS0 tanpa dokumen: laba tanpa kolom penyusutan / asetDariBiaya', !('penyusutan' in bulanL('2026-12')) && !('asetDariBiaya' in bulanL('2026-11')));
aturan([{ id: 'asetTetap', mulai: '2026-12-01', aset: [] }]);
ok('AS0 daftar kosong: laba & neraca byte-sama dengan tanpa dokumen', J(bulanL('2026-11')) === L0n && J(bulanL('2026-12')) === L0d && J(neracaPada(null, KINI)) === N0);
aturan([{ id: 'laporan', asetTetap: 5000000, asetKet: 'isian lama' }]); var NL = neracaPada(null, KINI);
ok('AS0 isian lama dipakai Neraca selama daftar kosong (baris "isian owner")', NL.asetTetap === 5000000 && NL.harta.some(function (r) { return /isian owner: isian lama/.test(r.nama) && r.n === 5000000; }), J(NL.harta));

// ---------- AS1 susut harian ----------
var A1 = { id: 'x', harga: 4800000, sisa: 0, tanggalBeli: '2026-01-15', umurBulan: 48 };
ok('AS1 susut terkumpul A1 persis rumus garis lurus harian (hari beli, 26 Nov, 30 Nov, 20 Des, 31 Des, hari terakhir umur)', astSusut(A1, '2026-01-14') === 0 && astSusut(A1, '2026-01-15') === HARAP.A1['2026-01-15'] && astSusut(A1, '2026-11-26') === HARAP.A1['2026-11-26']
  && astSusut(A1, '2026-11-30') === HARAP.A1['2026-11-30'] && astSusut(A1, '2026-12-20') === HARAP.A1['2026-12-20'] && astSusut(A1, '2026-12-31') === HARAP.A1['2026-12-31'] && astSusut(A1, '2030-01-14') === 4800000 && astSusut(A1, '2031-06-01') === 4800000,
  J([astSusut(A1, '2026-01-15'), astSusut(A1, '2026-11-30'), astSusut(A1, '2026-12-31'), astSusut(A1, '2030-01-14')]));
var A1s = Object.assign({}, A1, { sisa: 800000 });
ok('AS1 nilai sisa: berhenti di harga − sisa (4.000.000), bukan nol', astSusut(A1s, '2031-01-01') === 4000000 && astSusut(A1s, '2026-11-30') === Math.round(4000000 * 320 / 1461), J([astSusut(A1s, '2031-01-01'), astSusut(A1s, '2026-11-30')]));
ok('AS1 tambah bulan menjepit akhir bulan (31 Jan + 1 = 28 Feb · 29 Feb 2028 + 12 = 28 Feb 2029) & habis = hari terakhir umur', astTambahBulan('2027-01-31', 1) === '2027-02-28' && astTambahBulan('2028-02-29', 12) === '2029-02-28' && astHabis(A1) === '2030-01-14');
pakai(susunAset(draf({}), W, KINI));
var dA = cacheMentah('aturan').find(function (d) { return d.id === 'asetTetap'; });
ok('AS1 simpan A1: dokumen asetTetap menyimpan tanggal mulai bawaan 1 Des 2026, umur bawaan 48, sisa 0, tanpa tunjuk', dA && dA.mulai === '2026-12-01' && dA.aset.length === 1 && dA.aset[0].harga === 4800000 && dA.aset[0].umurBulan === 48 && dA.aset[0].sisa === 0 && !('dariKeluar' in dA.aset[0]), J(dA));
var EN = astEfekLaba('2026-11-01', '2026-11-30'), ED = astEfekLaba('2026-12-01', '2026-12-31'), ED20 = astEfekLaba('2026-12-01', '2026-12-20');
ok('AS1 November (sebelum mulai) penyusutan 0; bagian sebelum mulai November = 30 Nov − 31 Okt', EN.penyusutan === 0 && EN.sebelum === HARAP.A1['2026-11-30'] - astSusut(A1, '2026-10-31'), J(EN));
ok('AS1 Desember penuh 101.848 · 1–20 Des 65.708', ED.penyusutan === HARAP.A1des && ED20.penyusutan === HARAP.A1des20, J([ED, ED20]));
var sumHari = 0; for (var d = 1; d <= 31; d++) { var t = '2026-12-' + (d < 10 ? '0' : '') + d; sumHari += ugLabaBersih(t, t).penyusutan; }
ok('AS1 Σ penyusutan per hari Desember (ugLabaBersih harian) = Desember sebulan persis', sumHari === HARAP.A1des, sumHari);
ok('AS1 rentang menyeberang mulai: 15 Nov – 10 Des = penyusutan 1–10 Des saja', astEfekLaba('2026-11-15', '2026-12-10').penyusutan === astSusut(A1, '2026-12-10') - astSusut(A1, '2026-11-30'));

// ---------- AS2 laba ----------
var LD = bulanL('2026-12');
ok('AS2 laba Desember = laba mesin ± lebih/kurang kas − penyusutan; kolom penyusutan & asetDariBiaya ada', LD.penyusutan === HARAP.A1des && LD.asetDariBiaya === 0 && LD.labaBersih === LD.labaMesin + LD.lebihKurangKas - HARAP.A1des && ugEfekAset(LD) === -HARAP.A1des, J([LD.labaMesin, LD.lebihKurangKas, LD.labaBersih]));
ok('AS2 laba November tidak bergeser (penyusutan sebelum mulai)', bulanL('2026-11').labaBersih === JSON.parse(L0n).labaBersih && bulanL('2026-11').penyusutan === 0);

// ---------- AS5 tunjuk uang keluar ----------
ok('AS5 harga melebihi nominal catatan ditolak', /tidak boleh lebih besar dari catatan uang keluarnya \(Rp1\.500\.000\)/.test(susunAset(draf({ nama: 'Timbangan duduk', harga: '2.000.000', dariKeluar: '3001' }), W, KINI).tolak || ''));
ok('AS5 ambil pribadi & potongan QRIS tidak bisa ditunjuk', /hanya uang keluar untuk toko/.test(susunAset(draf({ dariKeluar: '3003' }), W, KINI).tolak || '') && /hanya uang keluar untuk toko/.test(susunAset(draf({ harga: '3.500', dariKeluar: 'mdr-2026-12-10' }), W, KINI).tolak || ''));
ok('AS5 catatan yang tidak ada ditolak', /sudah tidak ada/.test(susunAset(draf({ dariKeluar: '9999' }), W, KINI).tolak || ''));
var R2 = susunAset(draf({ nama: 'Timbangan duduk', harga: '1.500.000', tanggalBeli: '2025-01-01', dariKeluar: '3001' }), W, KINI); var d2 = dokAs(R2);
ok('AS5 tunjuk 3001: tanggal beli IKUT catatan (10 Nov), dariKeluar tersimpan, kabar menyebut laba Nov naik Rp1.500.000', d2 && d2.aset.length === 2 && d2.aset[1].tanggalBeli === '2026-11-10' && d2.aset[1].dariKeluar === '3001' && /laba Nov 2026 naik Rp1\.500\.000/.test(R2.patch.kabar), J([d2 && d2.aset[1], R2.patch && R2.patch.kabar]));
pakai(R2);
ok('AS5 catatan yang sama tidak bisa ditunjuk aset kedua', /sudah ditunjuk oleh aset "Timbangan duduk"/.test(susunAset(draf({ nama: 'Lain', harga: '100.000', dariKeluar: '3001' }), W, KINI).tolak || ''));
var LN = bulanL('2026-11'), LD2 = bulanL('2026-12');
ok('AS2 November: uang keluar 3001 keluar dari biaya — laba naik 1.500.000, penyusutan tetap 0', LN.asetDariBiaya === 1500000 && LN.nAsetDariBiaya === 1 && LN.penyusutan === 0 && LN.labaBersih === JSON.parse(L0n).labaBersih + 1500000, J([LN.asetDariBiaya, LN.labaBersih]));
ok('AS2 Desember: penyusutan dua barang 133.675 (1–20 Des 86.241)', LD2.penyusutan === HARAP.duaDes && astEfekLaba('2026-12-01', '2026-12-20').penyusutan === HARAP.duaDes20, J([LD2.penyusutan]));
pakai(susunAset(draf({ nama: 'Rak besi', harga: '600.000', dariKeluar: '3005' }), W, KINI));
ok('AS5 harga di bawah nominal (dompet owner 900.000 → aset 600.000): yang keluar dari biaya = 600.000 saja', bulanL('2026-12').asetDariBiaya === 600000, bulanL('2026-12').asetDariBiaya);
var C = astCalon('', null, 30); var c6 = C.find(function (x) { return x.id === '3006'; }), c1 = C.find(function (x) { return x.id === '3001'; });
ok('AS5 calon: biaya toko & dompet saja (tanpa pribadi/QRIS), terbesar dulu, yang sudah ditunjuk diberi nama asetnya', !C.some(function (x) { return x.id === '3003' || x.id === 'mdr-2026-12-10'; }) && c6 && !c6.dipakai && c1 && c1.dipakai === 'Timbangan duduk' && C[0].id === '3001' && C.every(function (x, i) { return i === 0 || C[i - 1].nominal >= x.nominal; }), J(C));

// ---------- AS3 neraca ----------
var NP = neracaPada(null, KINI); var ra = NP.harta.find(function (r) { return /^Aset tetap \(/.test(r.nama); });
var bukuRak = 600000 - astSusut({ harga: 600000, sisa: 0, tanggalBeli: '2026-12-07', umurBulan: 48 }, '2026-12-20');
ok('AS3 neraca 20 Des: satu baris aset tetap (3 barang) = nilai buku Σ; isian lama TIDAK dipakai lagi', ra && /3 barang · harga beli Rp6\.900\.000/.test(ra.nama) && ra.n === HARAP.bukuA1 + HARAP.bukuA2 + bukuRak && NP.asetTetap === ra.n && !NP.harta.some(function (r) { return /isian owner/.test(r.nama); }), J([ra, NP.asetTetap]));
ok('AS3 neraca seimbang; kekayaan (total) = mesin + nilai buku', NP.seimbang && NP.total === ingatNeraca().total + ra.n, J([NP.total, ingatNeraca().total, ra && ra.n]));
var NP26 = neracaPada('2026-11-26', KINI); var ra26 = NP26.harta.find(function (r) { return /^Aset tetap \(/.test(r.nama); });
ok('AS3 neraca 26 Nov (sebelum mulai): nilai buku sudah dikurangi penyusutan sejak beli (dua barang)', ra26 && /2 barang/.test(ra26.nama) && ra26.n === 4800000 - HARAP.A1['2026-11-26'] + 1500000 - astSusut({ harga: 1500000, sisa: 0, tanggalBeli: '2026-11-10', umurBulan: 48 }, '2026-11-26'), J(ra26));
ok('AS3 catatan neraca menyebut aset bawaan owner & penyusutan sebelum mulai (ikut beda belum terjelaskan)', /Aset tetap: Rp4\.800\.000 dibawa owner \/ dibeli sebelum sistem, penyusutan sebelum 1 Des 2026 Rp/.test(NP.catatan), NP.catatan);
var PS = astPada('2026-12-20'); ok('AS3 astPada: sebelum mulai = susut s.d. 30 Nov, dibawa = barang tanpa tunjuk', PS.sebelum === HARAP.A1['2026-11-30'] + HARAP.A2['2026-11-30'] && PS.dibawa === 4800000 && PS.dariBiaya === 2100000, J([PS.sebelum, PS.dibawa, PS.dariBiaya]));

// ---------- AS4 identitas ----------
['2026-11', '2026-12'].forEach(function (k) {
  var KM = keManaLabaKotor(k, KINI); ok('AS4 Ke mana laba kotor ' + k + ' menutup sampai rupiah', KM.menutup, J(KM.baris));
  var KK = kendaliBulan(k, KINI); ok('AS4 Kendali biaya ' + k + ' menutup', KK.menutup, J([KK.margin, KK.biayaToko, KK.labaBersih]));
  var M = klMarginBulan(k, KINI); ok('AS4 KPI laba ' + k + ': laba usaha → laba bersih menutup', M.tutupUsaha, J(M.identitas));
  var B = labaBulan(k, KINI); var i0 = B.terjun.findIndex(function (r) { return r.nama === 'Margin kotor'; }); var jml = B.terjun.slice(i0, B.terjun.length - 1).reduce(function (a, r) { return a + r.n; }, 0);
  ok('AS4 terjun Laba ' + k + ': margin kotor + baris di bawahnya = laba bersih', Math.abs(jml - B.labaBersih) < 0.5, J(B.terjun));
});
var KMn = keManaLabaKotor('2026-11', KINI), KMd = keManaLabaKotor('2026-12', KINI);
ok('AS4 baris Ke mana: Nov "Uang keluar dipindah jadi aset tetap" +1.500.000 · Des "Penyusutan aset tetap" −143.942 (tiga barang; rak 7 Des = 10.267)', KMn.baris.some(function (r) { return r.id === 'asetBiaya' && r.n === 1500000; }) && KMd.baris.some(function (r) { return r.id === 'penyusutan' && r.n === -HARAP.tigaDes; }), J(KMd.baris));
var BDA = bandingLabaRugi('2026-12', '2026-11', KINI); var tutupBD = function (c) { var g = function (k) { var r = BDA.baris.find(function (x) { return x.nama === k; }); return r ? r[c] : 0; }; return g('Laba kotor') - g('Biaya, hapus buku & susut') + g('Lebih/kurang kas') + g('Aset tetap · uang keluar jadi aset − penyusutan') - g('Laba bersih'); };
ok('LH-7 banding laba-rugi dua bulan MENUTUP sesudah aset tetap diisi (baris "Aset tetap · uang keluar jadi aset − penyusutan" muncul)', Math.abs(tutupBD('a')) < 0.5 && Math.abs(tutupBD('b')) < 0.5 && BDA.baris.some(function (r) { return /^Aset tetap/.test(r.nama); }), J(BDA.baris.map(function (r) { return [r.nama, r.a, r.b]; })));
var DB = laporanBerkop('labarugi', '2026-12', 1, KINI); var bAkhir = DB.baris[DB.baris.length - 1];
ok('AS4 laba-rugi berkop Desember: baris penyusutan & uang keluar dipindah, baris terakhir = laba bersih, catatan menyebut penyusutan', DB.baris.some(function (r) { return r.nama === 'Penyusutan aset tetap' && r.n === -HARAP.tigaDes; }) && DB.baris.some(function (r) { return r.nama === 'Uang keluar dipindah jadi aset tetap' && r.n === 600000; }) && bAkhir.n === bulanL('2026-12').labaBersih && /penyusutan aset tetap/.test(DB.catatan), J(DB.baris.slice(-5)));
var TI = titikImpas(kendaliBulan('2026-12', KINI), KINI); ok('AS4 titik impas: biaya di bawah margin ikut penyusutan & tanpa uang keluar yang dipindah', TI.biaya === kendaliBulan('2026-12', KINI).semuaBiaya + HARAP.tigaDes - 600000, J([TI.biaya]));

// ---------- AS6 bulan terkunci ----------
var atDok = function () { return cacheMentah('aturan').filter(function (d) { return d.id === 'asetTetap'; }); };
aturan(atDok().concat([{ id: 'kunciPeriode', sampaiBulan: '2026-11', riwayat: [] }]));
ok('AS6 Nov terkunci: menunjuk uang keluar November DITOLAK menyebut bulannya', /Laba Nov 2026 akan berubah/.test(susunAset(draf({ nama: 'Etalase kaca', harga: '700.000', dariKeluar: '3006' }), W, KINI).tolak || ''));
ok('AS6 Nov terkunci: tanggal mulai dimundurkan ke 1 Nov DITOLAK; tetap 1 Des boleh', /Laba Nov 2026 akan berubah/.test(susunAturAset({ mulai: '2026-11-01' }, W).tolak || '') && !susunAturAset({ mulai: '2026-12-01' }, W).tolak);
var idA2 = astAtur().aset.find(function (a) { return a.dariKeluar === '3001'; }).id;
ok('AS6 Nov terkunci: hapus aset yang menunjuk uang keluar November DITOLAK', /Laba Nov 2026 akan berubah/.test(susunHapusAset(idA2, W, true).tolak || ''));
var idA1 = astAtur().aset.find(function (a) { return a.nama === 'Timbangan'; }).id;
ok('AS6 Nov terkunci: ubah harga barang bawaan (penyusutan Nov tetap 0) BOLEH', !susunAset(draf({ id: idA1, harga: '5.000.000' }), W, KINI).tolak);
ok('AS6 calon: uang keluar di bulan terkunci diberi tanda terkunci', astCalon('etalase', null, 10)[0].terkunci === true);
aturan(atDok());

// ---------- AS7 isian ----------
var tolak = function (o) { return susunAset(draf(o), W, KINI).tolak || ''; };
ok('AS7 isian ngawur ditolak dengan sebabnya (nama, jenis, harga pecahan, tanggal depan, umur, sisa)', /Ketik nama/.test(tolak({ nama: 'x' })) && /Pilih jenis/.test(tolak({ jenis: 'mobil' })) && /rupiah bulat/.test(tolak({ harga: '1500,5' }))
  && /tidak boleh sesudah hari ini/.test(tolak({ tanggalBeli: '2026-12-21' })) && /Umur harus/.test(tolak({ umurBulan: '0' })) && /Umur harus/.test(tolak({ umurBulan: '601' })) && /Nilai sisa/.test(tolak({ sisa: '4.800.000' })));
ok('AS7 umur kosong = bawaan jenis (kendaraan 96 bulan, bangunan 240)', dokAs(susunAset(draf({ nama: 'Motor antar', jenis: 'kendaraan' }), W, KINI)).aset.slice(-1)[0].umurBulan === 96 && dokAs(susunAset(draf({ nama: 'Renovasi', jenis: 'bangunan' }), W, KINI)).aset.slice(-1)[0].umurBulan === 240);
var Rs = susunAset(draf({ id: idA1, harga: '5.000.000', sisa: '500.000', umurBulan: '60' }), W, KINI); var ds = dokAs(Rs).aset.find(function (a) { return a.id === idA1; });
ok('AS7 ubah barang: id & tanggal dicatat tetap, kolom baru tersimpan', ds.harga === 5000000 && ds.sisa === 500000 && ds.umurBulan === 60 && ds.dicatat === '2026-12-20' && dokAs(Rs).aset.length === 3, J(ds));
aturan(atDok().map(function (d) { return Object.assign({}, d, { catatanLain: 'tetap' }); }));
var Ry = susunHapusAset(idA1, W, false); ok('AS7 hapus ketukan pertama = minta yakin (tidak menulis)', Ry.perluYakin && !Ry.dokumen);
var Rh = susunHapusAset(idA1, W, true); ok('AS7 hapus ketukan kedua menulis daftar tanpa barang itu; kolom lain dokumen DIBAWA', dokAs(Rh).aset.length === 2 && !dokAs(Rh).aset.some(function (a) { return a.id === idA1; }) && dokAs(Rh).catatanLain === 'tetap');
var Rm = susunAturAset({ mulai: '2027-01-01' }, W); ok('AS7 atur mulai menyimpan tanggal pilihan owner + daftar apa adanya', dokAs(Rm).mulai === '2027-01-01' && dokAs(Rm).aset.length === 3);
ok('AS7 tanggal mulai ngawur ditolak', /belum benar/.test(susunAturAset({ mulai: '01-12-2026' }, W).tolak || ''));

// ---------- AS5b (T1) tutup buku 2026 memindah uang keluar ≤ 31 Des ke arsip: barang yang menunjuknya TETAP dari uang toko ----------
(function () {
  var b0 = cacheMentah('batch').slice(), k0 = cacheMentah('harian').slice(), t0 = cacheMentah('tutupBukuAcara').slice();
  var KINI2 = new Date('2027-01-05T10:00:00+07:00'); var W2 = { tanggal: '2027-01-05', jam: '10:00', kini: '2027-01-05T03:00:00.000Z', idUnik: W.idUnik };
  var tutup = function (acara) { pasok('batchMasuk', b0.concat([{ id: 'pembuka-2026', tanggal: '2027-01-01', pemasok: 'TUTUP BUKU 2026', biayaBongkar: 0, stokAwal: true, merkList: [], tutupBuku: true, tahunDari: 2026 }]));
    pasok('tutupBukuAcara', acara ? [acara] : []); pasok('pengeluaranHarian', k0.filter(function (x) { return String(x.tanggal) > '2026-12-31'; })); };
  try {
    var A0 = astAtur().aset; var aT = A0.find(function (a) { return a.dariKeluar === '3001'; }), aR = A0.find(function (a) { return a.dariKeluar === '3005'; }), aB = A0.find(function (a) { return !a.dariKeluar; });
    var draf2 = function (o) { return Object.assign({ id: aT.id, nama: aT.nama, jenis: aT.jenis, harga: String(aT.harga), tanggalBeli: '', umurBulan: String(aT.umurBulan), sisa: '', dariKeluar: '3001', catatan: '' }, o || {}); };
    // T1 susulan: laba 90 hari terakhir per 5 Jan 2027 (rumus Dasbor › Pondasi L90) menyentuh Nov–Des 2026. Sebelum arsip: kedua uang keluar ditunjuk aset (2.100.000)
    var awal90 = ugTambahHari('2027-01-05', -89); var Lsebelum = ugLabaBersih(awal90, '2027-01-05');
    // pembanding: era 2026 dari saldo pembuka TANPA berita acara sistem ini (tahun tidak diarsip) — perilaku lama tetap: catatan yang hilang = pita awas, barang bawaan
    tutup(null); var Rl = astRingkas(KINI2);
    ok('AS5b pembanding: era 2026 tanpa berita acara (tidak diarsip sistem ini) — uang keluar yang hilang tetap "tidak ada" (pita awas, dibawa owner)', eraBuku() === 2026 && !tahunDiarsip(2026) && Rl.tunjukHilang.length === 2 && astPada('2027-01-05').dibawa === aB.harga + aT.harga + aR.harga, J([eraBuku(), Rl.tunjukHilang]));
    tutup({ id: '2026', tahun: 2026, status: 'terkunci' }); var R = astRingkas(KINI2); var DB = astDariBiaya(); var P = astPada('2027-01-05');
    var dT = DB.find(function (x) { return x.idKeluar === '3001'; }), dR = DB.find(function (x) { return x.idKeluar === '3005'; }); var pT = P.daftar.find(function (a) { return a.id === aT.id; });
    ok('AS5b sesudah tutup buku 2026 (diarsip): tanpa pita "tidak ada"; tunjuk tetap sah dari barangnya (tanggal beli, harga); dibawa = barang bawaan saja; dari uang keluar 2.100.000', tahunDiarsip(2026) && R.tunjukHilang.length === 0
      && dT && dT.ada && dT.diarsip && dT.tanggal === '2026-11-10' && dT.n === 1500000 && dR && dR.ada && dR.tanggal === '2026-12-07' && dR.n === 600000 && P.dibawa === aB.harga && P.dariBiaya === 2100000 && pT.tunjuk && pT.tunjuk.diarsip, J([R.tunjukHilang, DB, P.dibawa, P.dariBiaya]));
    var Rn = susunAset(draf2({ nama: 'Timbangan duduk besar', tanggalBeli: '2025-01-01' }), W2, KINI2); var dn = dokAs(Rn); var an = dn ? dn.aset.find(function (a) { return a.id === aT.id; }) : null;
    ok('AS5b ubah NAMA barang yang catatannya diarsip: TIDAK ditolak, tunjuk & tanggal beli tetap (isian tanggal diabaikan), kabar "tetap dari uang keluar … diarsip" (bukan "laba … naik")', !Rn.tolak && an && an.nama === 'Timbangan duduk besar' && an.dariKeluar === '3001' && an.tanggalBeli === '2026-11-10' && an.harga === 1500000
      && /tetap dari uang keluar 10 Nov 2026 — catatannya sudah diarsip tutup buku 2026/.test(Rn.patch.kabar) && !/laba .* naik/.test(Rn.patch.kabar), J([Rn.tolak, an, Rn.patch && Rn.patch.kabar]));
    ok('AS5b ubah UMUR (penyusutan Des 2026 bergeser) DITOLAK karena bulan terkunci — bukan "sudah tidak ada"; harga di atas harga lama ditolak; barang BARU tidak bisa menunjuk catatan yang sudah diarsip',
      /Laba Des 2026 akan berubah/.test(susunAset(draf2({ umurBulan: '60' }), W2, KINI2).tolak || '') && /tidak boleh lebih besar dari catatan uang keluarnya \(Rp1\.500\.000\)/.test(susunAset(draf2({ harga: '1.600.000' }), W2, KINI2).tolak || '')
      && /sudah tidak ada/.test(susunAset(draf2({ id: '', nama: 'Lain' }), W2, KINI2).tolak || ''), J([susunAset(draf2({ umurBulan: '60' }), W2, KINI2).tolak, susunAset(draf2({ id: '' }), W2, KINI2).tolak]));
    // T1 susulan: laba rentang yang menyentuh tahun diarsip TIDAK lagi ditambah "uang keluar dipindah jadi aset" dari catatan yang sudah diarsip (catatan uang keluar
    // pengimbangnya ikut pindah ke arsip; laba tahun itu dibaca dari potret). Bulan terkunci tetap dijaga DENGAN tunjuk diarsip: turunkan harga = laba Nov berubah.
    var Lsesudah = ugLabaBersih(awal90, '2027-01-05'); var tHarga = susunAset(draf2({ harga: '1.400.000' }), W2, KINI2).tolak || ''; var tHapus = susunHapusAset(aT.id, W2, true).tolak || '';
    ok('AS5b laba bersih 90 hari terakhir (Dasbor › Pondasi) sesudah tutup buku 2026: uang keluar yang sudah diarsip TIDAK ditambahkan lagi sebagai "dipindah jadi aset" (sebelum arsip 2.100.000, sesudah 0); turunkan harga / hapus barang diarsip tetap DITOLAK "Laba Nov 2026"',
      awal90 === '2026-10-08' && Lsebelum.asetDariBiaya === 2100000 && Lsebelum.nAsetDariBiaya === 2 && Lsesudah.asetDariBiaya === 0 && Lsesudah.nAsetDariBiaya === 0 && Lsesudah.penyusutan === Lsebelum.penyusutan
      && /Laba Nov 2026 akan berubah/.test(tHarga) && /Laba Nov 2026 akan berubah/.test(tHapus), J([awal90, Lsebelum.asetDariBiaya, Lsesudah.asetDariBiaya, Lsesudah.nAsetDariBiaya, Lsebelum.penyusutan, Lsesudah.penyusutan, tHarga, tHapus]));
    var eT = jrKejadian().find(function (e) { return e.k === 'aset' && e.id === aT.id; });
    ok('AS5b jurnal: perolehan barang yang catatannya diarsip tetap "uang keluar dipindah jadi aset" (biayaJadiAset), bukan aset bawaan owner', eT && eT.t === '2026-11-10' && eT.b.some(function (x) { return x[0] === 'biayaJadiAset' && x[1] === -1500000; }) && !eT.b.some(function (x) { return x[0] === 'asetBawaan'; }), J(eT));
    var grid = function (L, a) { return a; }; var g0 = gambarAset({}, 'hp', KINI2, grid, null).html; var gL = gambarAset({ drafAs: asDrafDari(aT), cariAs: '', hariAs: '2027-01-05' }, 'hp', KINI2, grid, null).html;
    ok('AS5b panel: tanpa pita awas, baris barang menyebut "catatannya sudah diarsip tutup buku 2026"; lembar ubah menggambar catatan terpilih (tanpa diminta memilih ulang) & pratinjau tanpa "laba … naik"',
      g0.indexOf('data-k="as-hilang"') < 0 && /dari uang keluar 10 Nov 2026 \(Rp1\.500\.000 · catatannya sudah diarsip tutup buku 2026\) — bukan biaya lagi/.test(g0)
      && /Dipilih: 10 Nov 2026 · catatannya sudah diarsip tutup buku 2026 · Rp1\.500\.000/.test(gL) && /paling besar Rp1\.500\.000 \(harga yang sudah tercatat — catatannya diarsip\)/.test(gL) && /data-k="as-pratinjau">[^<]*tetap dari uang keluar 10 Nov 2026/.test(gL) && !/data-k="as-pratinjau">[^<]*naik/.test(gL), J([(g0.match(/dari uang keluar[^<]*/g) || []), (gL.match(/Dipilih:[^<]*/) || [''])[0], (gL.match(/data-k="as-pratinjau">[^<]*/) || [''])[0]]));
  } catch (e) { gagal.push('AS5b JATUH: ' + (e && e.message) + ' ' + String(e && e.stack).slice(0, 300)); }
  pasok('batchMasuk', b0); pasok('tutupBukuAcara', t0); pasok('pengeluaranHarian', k0);
})();
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""

ASAP = r"""
var galat = []; var CAD = __CAD__; var hasil = {};
try { Object.keys(CAD).forEach(function (k) { if (Array.isArray(CAD[k])) pasok(k, CAD[k]); }); setelSumber('cadangan', 'asap'); } catch (e) { galat.push('muat: ' + e.message); }
var akhir = (function () { var t = ''; (CAD.penjualan || []).forEach(function (p) { if ((p.tanggal || '') > t) t = p.tanggal; }); return t; })(); var KINI = new Date(akhir + 'T20:00:00+07:00');
var W = { tanggal: akhir, jam: '20:00', kini: KINI.toISOString(), idUnik: (function () { var n = 0; return function () { n += 1; return 'asap' + n; }; })() };
var key = akhir.slice(0, 7); var aw = key + '-01'; var J = function (x) { return JSON.stringify(x); };
try {
  var L0 = J(ugLabaBersih(aw, akhir)), N0 = J(neracaPada(null, KINI)); var at0 = cacheMentah('aturan').slice();
  pasok('aturanToko', at0.concat([{ id: 'asetTetap', mulai: '2026-12-01', aset: [] }])); hasil.kosongSama = J(ugLabaBersih(aw, akhir)) === L0 && J(neracaPada(null, KINI)) === N0;
  var calon = astCalon('', null, 400).filter(function (c) { return c.tanggal >= aw && !c.terkunci && !c.dipakai; }).sort(function (a, b) { return b.nominal - a.nominal; })[0] || null;
  hasil.calon = calon ? { tanggal: calon.tanggal, nominal: calon.nominal } : null;
  var r1 = susunAset({ nama: 'Contoh bawaan', jenis: 'besar', harga: '10.000.000', tanggalBeli: '2025-06-01', umurBulan: '', sisa: '', dariKeluar: '' }, W, KINI); if (r1.tolak) galat.push('aset bawaan: ' + r1.tolak); else terapkanKeCache(r1.dokumen);
  if (calon) { var r2 = susunAset({ nama: 'Contoh dari uang keluar', jenis: 'kecil', harga: String(calon.nominal), tanggalBeli: '', umurBulan: '', sisa: '', dariKeluar: calon.id }, W, KINI); if (r2.tolak) galat.push('aset tunjuk: ' + r2.tolak); else terapkanKeCache(r2.dokumen); }
  // penyusutan memotong laba DI BULAN cadangan (mulai = awal bulan cadangan) supaya semua jalur penyusutan teruji pada data toko
  var r3 = susunAturAset({ mulai: aw }, W); if (r3.tolak) galat.push('mulai: ' + r3.tolak); else terapkanKeCache(r3.dokumen);
  var L1 = ugLabaBersih(aw, akhir); var Lm = JSON.parse(L0);
  hasil.laba = { mesin: Lm.labaBersih, sesudah: L1.labaBersih, penyusutan: L1.penyusutan, dariBiaya: L1.asetDariBiaya, cocok: L1.labaBersih === Lm.labaBersih - L1.penyusutan + L1.asetDariBiaya && L1.asetDariBiaya === (calon ? calon.nominal : 0) };
  var KM = keManaLabaKotor(key, KINI), KK = kendaliBulan(key, KINI), M = klMarginBulan(key, KINI), B = labaBulan(key, KINI); var i0 = B.terjun.findIndex(function (r) { return r.nama === 'Margin kotor'; });
  var DB = laporanBerkop('labarugi', key, 1, KINI); var NP = neracaPada(null, KINI);
  hasil.menutup = { keMana: KM.menutup, kendali: KK.menutup, kpi: M.tutupUsaha, terjun: Math.abs(B.terjun.slice(i0, B.terjun.length - 1).reduce(function (a, r) { return a + r.n; }, 0) - B.labaBersih) < 0.5,
    berkop: DB.baris[DB.baris.length - 1].n === ugLabaBersih(aw, akhirBulanIso(key)).labaBersih, neraca: NP.seimbang, asetNeraca: NP.asetTetap === astPada(akhir).buku };
} catch (e) { galat.push(e.message + ' ' + (e.stack || '').split('\n').slice(0, 2).join(' / ')); }
// JURNAL di data toko (aset contoh di atas ikut): tiap entri seimbang, tiap bulan menutup & laba = Laporan, uang per tempat & neraca = Laporan, beda terurai
try {
  var E = jrKejadian(); var takSeimbang = E.filter(function (e) { return Math.abs(e.b.reduce(function (a, x) { return a + x[1]; }, 0)) >= 0.005; }).length;
  var place = kantongGerakan(); var G = {}, Jm = {}; var tb = function (M, t, k, n) { var kk = t + '|' + k; M[kk] = (M[kk] || 0) + n; };
  ingatGerakanKas().forEach(function (r) { tb(G, r.t, place(r), (r.masuk || 0) - (r.keluar || 0)); });
  ambilAmplopLaba().forEach(function (a) { if (a.tutupBuku) return; var n = Number(a.nominal) || 0, l = ugAmplopLawan(a); if (a.tipe === 'ambil') { tb(G, a.tanggal, 'amplop', -n); tb(G, a.tanggal, l, n); } else { tb(G, a.tanggal, l, -n); tb(G, a.tanggal, 'amplop', n); } });
  ambilPindahUang().forEach(function (p) { var n = Number(p.nominal) || 0; if (JR_UANG.indexOf(p.dari) >= 0) tb(G, p.tanggal, p.dari, -n); if (JR_UANG.indexOf(p.ke) >= 0) tb(G, p.tanggal, p.ke, n); });
  E.forEach(function (e) { if (e.k === 'tutup') return; e.b.forEach(function (x) { if (JR_UANG.indexOf(x[0]) >= 0) tb(Jm, e.t, x[0], x[1]); }); });
  var bedaUang = Object.keys(G).concat(Object.keys(Jm)).filter(function (k, i, a) { return a.indexOf(k) === i && Math.abs((G[k] || 0) - (Jm[k] || 0)) >= 0.5; });
  var bulan = []; var k = catatanPertama().slice(0, 7); for (var i = 0; i < 36 && k <= key; i++) { var sp = k === key ? akhir : akhirBulanIso(k); var P = jrPeriode(k + '-01', sp), Lj = jrLaba(k + '-01', sp);
    bulan.push({ k: k, entri: P.entri.length, seimbang: P.seimbang, menutup: P.menutup, laba: Lj.laba, laporan: Lj.laporan, cocok: Lj.cocok }); k = astTambahBulan(k + '-01', 1).slice(0, 7); }
  var C = jrCocok(akhir, KINI);
  hasil.jurnal = { kejadian: E.length, takSeimbang: takSeimbang, bedaUang: bedaUang.slice(0, 5), bulan: bulan, uangCocok: C.uangCocok, bersamaCocok: C.bersamaCocok, pecahCocok: C.pecahCocok, selisihBuku: C.selisihBuku, bedaBuku: C.bedaBuku, antara: C.antara,
    pecahan: C.pecahan.map(function (r) { return [r.nama.slice(0, 40), r.n]; }), khusus: C.khusus.map(function (r) { return [r.akun, r.n]; }) };
} catch (e) { galat.push('jurnal: ' + e.message + ' ' + (e.stack || '').split('\n').slice(0, 2).join(' / ')); }
print(JSON.stringify({ galat: galat, akhir: akhir, hasil: hasil }));
"""

# kerusakan yang WAJIB membuat uji gagal (kontrol positif)
RUSAK = [
    # T1 (tutup buku): uang keluar yang ditunjuk aset dipindah ke arsip
    ('T1: tunjuk ke catatan yang diarsip tutup buku dianggap hilang (barang bawaan, pita awas)', AS, "if (astTunjukArsip(a)) { out.push(", "if (false) { out.push("),
    ('T1: barang lama yang catatannya diarsip tidak bisa diubah ("sudah tidak ada")', AS, "const h = astPetaKeluar()[String(D.dariKeluar)] || astTunjukDiarsip(D, A);", "const h = astPetaKeluar()[String(D.dariKeluar)];"),
    ('T1: diarsip dinilai dari era saja (saldo pembuka sistem lama ikut dianggap arsip)', AS, "astIso(a.tanggalBeli) && tahunDiarsip(a.tanggalBeli);", "astIso(a.tanggalBeli) && eraBuku() !== null && Number(a.tanggalBeli.slice(0, 4)) <= eraBuku();"),
    ('T1: barang BARU boleh menunjuk catatan yang sudah diarsip (dicari lewat catatannya, bukan barangnya)', AS, "const lama = D.id ? A.aset.find((a) => a.id === String(D.id)) : null;", "const lama = A.aset.find((a) => a.dariKeluar === id);"),
    ('T1: kabar ubah barang diarsip tetap "laba … naik"', AS, "  if (T.diarsip) return 'tetap dari uang keluar '", "  if (false) return 'tetap dari uang keluar '"),
    ('T1: lembar ubah meminta pilih ulang (catatan diarsip tidak tergambar terpilih)', AP, "|| (arsip ? { id: arsip.id,", "|| (false ? { id: arsip.id,"),
    ('T1: petunjuk harga lembar ubah menyebut "nominal catatannya" untuk catatan yang diarsip', AP, "(pilih.arsip ? ' (harga yang sudah tercatat — catatannya diarsip)' : ' (nominal catatannya)')", "' (nominal catatannya)'"),
    ('T1 susulan: laba rentang yang menyentuh tahun diarsip ditambah lagi uang keluar yang sudah diarsip (Pondasi 30/90 hari naik palsu)', AS, "if (x.ada && (denganArsip || !x.diarsip) && x.tanggal >= dari", "if (x.ada && x.tanggal >= dari"),
    ('T1 susulan: astEfekLaba (pintu laba) ikut menghitung tunjuk diarsip', AS, "return astEfekInti(dari, sampai, A0, false); }", "return astEfekInti(dari, sampai, A0, true); }"),
    ('T1 susulan: penjaga bulan terkunci tanpa tunjuk diarsip (turunkan harga / hapus barang diarsip tidak menyebut bulan belinya)', AS, "const e1 = astEfekInti(a, b, A1, true), e2 = astEfekInti(a, b, A2, true);", "const e1 = astEfekLaba(a, b, A1), e2 = astEfekLaba(a, b, A2);"),
    ('T1: baris daftar tidak menyebut catatan diarsip', AP, "(a.tunjuk.diarsip ? ' · catatannya sudah diarsip tutup buku ' + a.tunjuk.tanggal.slice(0, 4) : '')", "''"),
    ('LH-7: banding laba-rugi tanpa baris aset tetap (tidak menutup)', LG, ".concat(A1.aset || A2.aset ? [['Aset tetap · uang keluar jadi aset − penyusutan', 'aset']] : [])", ""),
    ('laba: penyusutan tidak dipotong', UG, "labaBersih: L.labaBersih + K.n - AS.penyusutan + AS.dariBiaya }", "labaBersih: L.labaBersih + K.n + AS.dariBiaya }"),
    ('laba: uang keluar yang ditunjuk tetap jadi biaya', UG, "labaBersih: L.labaBersih + K.n - AS.penyusutan + AS.dariBiaya }", "labaBersih: L.labaBersih + K.n - AS.penyusutan }"),
    ('laba: daftar kosong tetap menambah kolom', UG, "AS.ada ? { penyusutan:", "true ? { penyusutan:"),
    ('penyusutan sebelum tanggal mulai ikut memotong laba', AS, "const awal = dari > m ? dari : m;", "const awal = dari;"),
    ('susut harian meleset sehari', AS, "const k = astHari(t) - h0 + 1;", "const k = astHari(t) - h0;"),
    ('nilai sisa diabaikan', AS, "const dep = Math.max(0, a.harga - a.sisa); if (!dep) return 0;", "const dep = Math.max(0, a.harga); if (!dep) return 0;"),
    ('bulan terkunci tidak dijaga', AS, "    if (!astTerkunci(k)) continue;", "    if (true) continue;"),
    ('harga aset boleh melebihi catatan uang keluar', AS, "  if (harga > batasHarga) return", "  if (false) return"),
    ('ambil pribadi boleh ditunjuk', AS, "if (AST_KATEGORI_TUNJUK.indexOf(h.kategori) < 0 || h.mdr) return { tolak:", "if (h.mdr) return { tolak:"),
    ('uang keluar dipindah tanpa batas harga aset', AS, "n: sah ? Math.min(a.harga, Math.round(Number(h.nominal) || 0)) : 0", "n: sah ? Math.round(Number(h.nominal) || 0) : 0"),
    ('satu catatan ditunjuk dua aset', AS, "if (lain) return { tolak:", "if (false) return { tolak:"),
    ('tanggal beli tidak ikut catatan yang ditunjuk', AS, "    tanggal = h.tanggal; batasHarga =", "    batasHarga ="),
    ('hapus tanpa ketukan yakin', AS, "  if (!yakin) return { perluYakin: true,", "  if (false) return { perluYakin: true,"),
    ('tanggal mulai pilihan owner tidak disimpan', AS, "return { dokumen: astDokumen(A, A.aset, m, w)", "return { dokumen: astDokumen(A, A.aset, A.mulai, w)"),
    ('dokumen aset membuang kolom lain', AS, "Object.assign({}, A.dok || {}, { id: AST_ID,", "Object.assign({}, {}, { id: AST_ID,"),
    ('neraca tetap memakai isian lama', LG, "const AT = AS.ada ? { asetTetap: AS.buku, asetKet: '' } : AT0;", "const AT = AT0;"),
    ('kekayaan tanpa aset tetap', LG, "total: AS.ada && N.total !== null ? N.total + AS.buku : N.total,", "total: N.total,"),
    ('Ke mana laba kotor tidak menutup', LG, "+ L.lebihKurangKas + EA) - L.labaBersih) < 0.5", "+ L.lebihKurangKas) - L.labaBersih) < 0.5"),
    ('laba-rugi berkop tanpa baris penyusutan', LG, ".concat(L.penyusutan ? [{ nama: 'Penyusutan aset tetap', n: -L.penyusutan }] : []).concat([{ nama: 'Laba bersih', n: L.labaBersih, kelas: 'jumlah' }]);", ".concat([{ nama: 'Laba bersih', n: L.labaBersih, kelas: 'jumlah' }]);"),
    ('terjun Laba tanpa baris penyusutan', LG, ".concat(L.penyusutan ? [['Penyusutan aset tetap', -L.penyusutan]] : []).concat([['Laba bersih', L.labaBersih, 'jumlah']])", ".concat([['Laba bersih', L.labaBersih, 'jumlah']])"),
    ('kendali biaya tidak menutup', KB, "+ L.lebihKurangKas + ugEfekAset(L) - L.labaBersih) < 0.5", "+ L.lebihKurangKas - L.labaBersih) < 0.5"),
    ('titik impas tanpa penyusutan', KB, "const biaya = K.semuaBiaya - ugEfekAset(K.L);", "const biaya = K.semuaBiaya;"),
    ('KPI laba usaha tanpa penyusutan', KL, "+ K.susut - asetPen + asetDari;", "+ K.susut;"),
    ('jurnal: nota QRIS / transfer masuk laci', JL, "const kantongBayar = (x) => (caraBayarKunci(x) === 'qris' || caraBayarKunci(x) === 'transfer' ? 'rekening' : 'laci');", "const kantongBayar = (x) => 'laci';"),
    ('jurnal: HPP tanpa pasangan persediaan (entri tidak seimbang)', JL, "if (ber) { const h = jrN(p.hppTotalSaatJual); b.push(['hpp', h], ['persediaan', -h]); }", "if (ber) { const h = jrN(p.hppTotalSaatJual); b.push(['hpp', h]); }"),
    ('jurnal: bayar biaya bulanan langsung jadi biaya (dua kali dengan jatah)', JL, "[['biayaBelum', x.nominal], [kas(0,", "[['biayaBulanan', x.nominal], [kas(0,"),
    ('jurnal: kasbon potong gaji dianggap uang masuk', JL, "        if (kasbonPotongGaji(m)) {", "        if (false) {"),
    ('jurnal: belanja dompet owner keluar dari laci', JL, "[['biayaHarian', n], ['utangOwner', -n]]", "[['biayaHarian', n], ['laci', -n]]"),
    ('jurnal: uang tidak disetel ke patokan', JL, "if (v) b.push([k, v], ['kasDihitung', -v]);", "if (false) b.push([k, v], ['kasDihitung', -v]);"),
    ('jurnal: jatah biaya bulanan tidak dibukukan per periode', JL, "jrJatah(dari, sampai).forEach((x) => E.push(", "[].forEach((x) => E.push("),
    ('jurnal: kelebihan bayar pelanggan tidak dipisah', JL, "sub('piutang', hitungPiutang(s), 'lebihPelanggan');", "sub('piutang', hitungPiutang(s).filter((x) => x.sisa > 0), 'lebihPelanggan');"),
    ('jurnal: pecahan beda tanpa penyesuaian modal', JL, "['Ambil pribadi mesin − jurnal', NP.prive - priveJ]].concat(penjelas)", "['Ambil pribadi mesin − jurnal', NP.prive - priveJ]].concat([])"),
    ('jurnal: uang patokan pertama dipecah tanpa sisanya', JL, "uangPertama.n], ['Uang dihitung ulang sesudah '", "uangPertama.n], ['Uang dihitung ulang sesudah ' + '', 0], ['x'"),
    ('jurnal: lebih/kurang laci bertanda terbalik', JL, "[['laci', s], ['lebihKurang', -s]]", "[['laci', -s], ['lebihKurang', s]]"),
    # paket A (TB-4): catatan susulan patokan di jurnal
    ('TB-4: jurnal tanpa catatan susulan (hanya bertanggal sesudah patokan)', JL, "const lewat = !P || e.t > P.tanggal || (e.t === P.tanggal && susul(e.r));", "const lewat = !P || e.t > P.tanggal;"),
    ('TB-4: setel patokan jurnal tanpa catatan susulan', JL, "const sasaran = jrN(p[k]) + su[k];", "const sasaran = jrN(p[k]);"),
    ('TB-4: pembanding uang kembali saldoKantong (tanpa susulan)', JL, "const P = Z.patokan; const SK = P ? khPosisi(s) : null;", "const P = Z.patokan; const SK = P ? saldoKantong(s, P) : null;"),
    ('TB-4: penentu susulan memakai jam entri jurnal saja (tanpa baris kas mesin)', JL, "const lewat = !P || e.t > P.tanggal || (e.t === P.tanggal && susul(e.r));", "const lewat = !P || e.t > P.tanggal || (e.t === P.tanggal && susul({ t: e.t, jam: e.j }));"),
    ('jurnal: selisih malam bertutup ulang dibaca dari dokumen saja (UK-10)', JL, "const s = wtSelisihMalam(t) || 0; if (!s) return;", "const s = wtSelisih(t) || 0; if (!s) return;"),
    ('jurnal: penyusutan sebelum mulai masuk laba', JL, "sebelum += pre; laba += tot - pre;", "sebelum += 0; laba += tot;"),
    ('jurnal: koreksi tidak ikut jurnal', JL, "    jrKoreksi().entri.forEach((x) => dorong(", "    [].forEach((x) => dorong("),
    ('jurnal: pinjaman owner dibukukan sebagai modal', JL, "      else if (x.pinjaman) dorong(", "      else if (false) dorong("),
    ('jurnal: stok tidak dinilai ulang ke nilai Neraca', JL, "r.stok = Math.round(N.stok - (S.persediaan || 0)); b.push(['persediaan', r.stok], ['nilaiStok', -r.stok]);", "r.stok = 0;"),
    ('jurnal: tambah uang tukar dianggap penjualan', JL, "if (sel < 0) b.push([kas(r.id, '', -sel, 0), -sel], ['tukarTambah', sel]);", "if (sel < 0) b.push([kas(r.id, '', -sel, 0), -sel], ['penjualan', sel]);"),
    # TB-5: lampu tiga keadaan — belum bisa dihitung = netral, bukan merah
    ('TB-5: beda buku yang belum bisa dihitung dianggap tidak menutup (false)', JL, "const pecahCocok = ada ? Math.abs(jumlah - NP.selisihBuku) < 1 : null;", "const pecahCocok = ada && Math.abs(jumlah - NP.selisihBuku) < 1;"),
    ('TB-5: lampu uang tanpa patokan merah', JL, "nyala: uangBisa ? C.uangCocok : null,", "nyala: C.uangCocok,"),
    ('TB-5: lampu neraca baris sama tapi beda buku belum bisa dihitung merah', JL, "const neraca = C.bersamaCocok ? C.pecahCocok : false;", "const neraca = C.bersamaCocok && C.pecahCocok !== null ? C.pecahCocok : false;"),
    ('TB-5: panel menggambar lampu null sebagai merah', JP, "const jrpKelas = (n) => (n === null ? '' : n ? 'hijau' : 'merah');", "const jrpKelas = (n) => (n ? 'hijau' : 'merah');"),
    ('TB-5: Neraca saldo tanpa tanda "belum ada patokan"', JP, "const tanpaPatokan = !B.J.akhir.uangAda;", "const tanpaPatokan = false;"),
    ('TB-5: baris uang Cocokkan tanpa pembanding merah', JP, "${u.mesin === null ? '' : ok(u.cocok)}", "${ok(u.cocok)}"),
    ('koreksi: akun uang & stok boleh dikoreksi', JL, "export const JR_AKUN_KOREKSI = JR_AKUN.filter((a) => a.kel === 'laba' || a.sifat === 'koreksi').map((a) => a.id);", "export const JR_AKUN_KOREKSI = JR_AKUN.map((a) => a.id);"),
    ('koreksi: tidak seimbang boleh', JL, "if (sd !== sk) return { tolak:", "if (false) return { tolak:"),
    ('koreksi: bulan terkunci boleh', JL, "  if (jrTerkunci(t)) return { tolak: 'Bulan '", "  if (false) return { tolak: 'Bulan '"),
]
STATIS = [
    ('Laporan: keluarga Aset tetap terdaftar & digambar panelnya', 'laporan', ["import { gambarAset, aksiPanelAset } from './aset-panel.js';", "s.keluarga === 'aset' ? gambarAset(s, L, kini(), grid, LP.aturLaporan())", 'Object.assign(AKSI, aksiPanelAset({ set, st, tulis, waktu, kini, iso }));']),
    ('Laporan › Neraca: tombol membuka daftar aset (isian satu angka dicabut)', 'laporan', ['data-aksi="keluarga" data-nama="aset" data-k="aturN-buka"']),
    ('laporan-logika: keluarga aset di daftar', 'lg', ["['neraca', 'Neraca'], ['aset', 'Aset tetap'], ['jurnal', 'Jurnal'], ['pondasi', 'Pondasi']"]),
    ('panel: gerak (gulir, pita, baris bergiliran) & tiga jalur tulis', 'panel', ['data-gulir="${P.buku}"', 'class="lp-pita"', '--urut:', 'susunAset(', 'susunHapusAset(', 'susunAturAset(']),
    ('CSS: baris bergiliran & hormati gerak dikurangi', 'css', ['.layar-laporan .as-baris {', 'animation-delay: calc(var(--urut, 0) * 40ms)', '@media (prefers-reduced-motion: reduce) { .layar-laporan .as-baris']),
    ('modul dipramuat', 'index', ['<link rel="modulepreload" href="js/layar/aset-tetap-logika.js">', '<link rel="modulepreload" href="js/layar/aset-panel.js">']),
    ('bundel uji: modul daun ikut di depan uang-logika', 'bundel', ["AS_MODUL = 'baru/js/layar/aset-tetap-logika.js'", "ASP_MODUL = 'baru/js/layar/aset-panel.js'"]),
    ('peta akses: jalur tulis aset terdaftar', 'peta', ["'susunAset'", "'susunHapusAset'", "'susunAturAset'"]),
    ('pages.yml menjalankan uji ini', 'pages', ['python3 alat-uji/uji_jurnal_aset.py && python3 alat-uji/uji_jurnal_aset.py --kontrol']),
    ('BACA-DULU menyebut modul ini', 'baca', ['## Aset tetap & penyusutan', 'aset-tetap-logika.js', 'aturanToko/asetTetap']),
    ('Laporan: keluarga Jurnal terdaftar & digambar panelnya', 'laporan', ["import { gambarJurnal, aksiPanelJurnal } from './jurnal-panel.js';", "s.keluarga === 'jurnal' ? gambarJurnal(s, L, kini(), LP.daftarBulan(kini(), 24), grid)", 'Object.assign(AKSI, aksiPanelJurnal({ set, st, tulis, waktu, kini, iso }));']),
    ('panel jurnal: gerak (gulir, pita debit/kredit, baris bergiliran, lampu penjaga) & satu jalur tulis (koreksi)', 'jp', ['data-gulir="${B.J.debit}"', 'class="jr-pita"', '--urut:', 'class="jr-lampu"', 'susunKoreksi(', 'susunHapusKoreksi(']),
    ('CSS jurnal: gerak, hover hanya di penunjuk, gerak dikurangi', 'css', ['.layar-laporan .jr-pita i {', '@media (hover: hover) and (pointer: fine) { .layar-laporan .jr-akun:hover', '@media (prefers-reduced-motion: reduce) { .layar-laporan .jr-akun']),
    ('modul jurnal dipramuat & ikut bundel layar', 'index', ['<link rel="modulepreload" href="js/layar/jurnal-logika.js">', '<link rel="modulepreload" href="js/layar/jurnal-panel.js">']),
    ('peta akses: jalur tulis koreksi terdaftar', 'peta', ["'susunKoreksi'", "'susunHapusKoreksi'"]),
    ('BACA-DULU menyebut jurnal', 'baca', ['## Jurnal berpasangan', 'jurnal-logika.js', 'aturanToko/jurnalKoreksi']),
]
RUSAK_STATIS = [
    ('Laporan tanpa keluarga Aset tetap', 'laporan', "s.keluarga === 'aset' ? gambarAset(s, L, kini(), grid, LP.aturLaporan())", "false ? gambarAset(s, L, kini(), grid, LP.aturLaporan())"),
    ('pages.yml tanpa uji ini', 'pages', 'python3 alat-uji/uji_jurnal_aset.py', 'true'),
    ('modul daun mengimpor uang-logika (lingkar)', 'as', "import { RP, hariIniIso, tanggalPendek } from '../inti/format.js';", "import { RP, hariIniIso, tanggalPendek } from '../inti/format.js';\nimport { ugAngka } from './uang-logika.js';"),
    ('rules disentuh', 'rules', 'match /aturanToko/{id} {', 'match /aturanToko/{id} { // asetTetap'),
]


def bundel(teks):
    js = bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)
    js = uji_kunci_periode.satu_lingkup(js)   # tabrakan nama lama bundel Dasbor (sama dengan uji_kpi_laba): stok-hpp teksMargin & susunBon bon pemasok
    B = uji_ringkasan_baru.BON_PEMASOK_LAMA
    return js.replace(B, B.replace('susunBon(', 'bpSusunBon(')) if js.count(B) == 1 else js


def jalan(teks, isi=None, jam=None):
    js = (jam or JAM) + bundel(teks) + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\nvar HARAP = ' + json.dumps(HARAP) + ';\nvar KOTAK_JR = ' + json.dumps(KOTAK_JR) + ';\n' + (isi or SKENARIO)
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return None, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    return json.loads(out), None


def statis(src):
    g = []
    for nama, berkas, daftar in STATIS:
        kurang = [x for x in daftar if x not in src[berkas]]
        if kurang: g.append(nama + ' → tidak ketemu: ' + kurang[0][:120])
    a = src['as']
    if 'document.' in a or 'tulisDokumen' in a: g.append('aset-tetap-logika menyentuh DOM / menulis langsung — modul ini cuma menyusun')
    imp = [l for l in a.split('\n') if l.startswith('import ')]
    if any("from '../data/toko.js'" not in l and "from '../inti/format.js'" not in l for l in imp): g.append('aset-tetap-logika bukan modul daun lagi: ' + ' | '.join(imp)[:160])
    if 'asetTetap' in src['rules'] or 'jurnalKoreksi' in src['rules'] or src['rules'].count('match /aturanToko/{id} {') != 1: g.append('rules disentuh — modul ini sengaja tanpa rules baru (aturanToko sudah owner saja)')
    j = src['jl']
    if 'document.' in j or 'tulisDokumen' in j: g.append('jurnal-logika menyentuh DOM / menulis langsung — jurnal hanya menyusun')
    if j.count("koleksi: 'aturanToko'") != 2 or re.search(r"koleksi: '(?!aturanToko)", j): g.append('jurnal-logika menulis selain aturanToko/jurnalKoreksi — jurnal TURUNAN tidak boleh menulis catatan')
    return len(STATIS) - len(g), g


def muat():
    sumber = set(MODUL)
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in sumber), dict((k, open(os.path.join(AKAR, v), encoding='utf-8').read()) for k, v in SUMBER.items())


if __name__ == '__main__':
    teks, src = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b); h, e = jalan(T); g = e if h is None else h['gagal']
            if not g: h, e = jalan(T, SKENARIO_JR, JAM_JR); g = e if h is None else h['gagal']
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_STATIS:
            if src[berkas].count(a) < 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            S = dict(src); S[berkas] = S[berkas].replace(a, b); l, g = statis(S)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    h, e = jalan(teks); ls, gs = statis(src)
    g = e if h is None else h['gagal']
    print('KOTAK PASIR aset tetap: %d lulus · %d gagal' % (0 if h is None else h['lulus'], len(g)))
    for x in g: print('   ✗ ' + x)
    hj, ej = jalan(teks, SKENARIO_JR, JAM_JR); gj = ej if hj is None else hj['gagal']
    print('KOTAK PASIR jurnal: %d lulus · %d gagal' % (0 if hj is None else hj['lulus'], len(gj)))
    for x in gj: print('   ✗ ' + x)
    g = list(g) + list(gj)
    print('STATIS: %d lulus · %d gagal' % (ls, len(gs)))
    for x in gs: print('   ✗ ' + x)
    cad = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '..', '..', '..', '_privat', 'backup-batch-*.json')), key=os.path.basename)
    if cad and '--tanpa-asap' not in sys.argv:
        ha, ea = jalan(teks, ASAP.replace('__CAD__', open(cad[-1], encoding='utf-8').read()))
        if ha is None: print('ASAP DATA TOKO: JSC JATUH ' + ea[0][:600]); g = list(g) + ['asap']
        else:
            H = ha['hasil']; M = H.get('menutup') or {}; JJ = H.get('jurnal') or {}
            beres = (not ha['galat'] and H.get('kosongSama') and (H.get('laba') or {}).get('cocok') and M and all(M.values()) and JJ.get('takSeimbang') == 0 and not JJ.get('bedaUang')
                     and all(b['seimbang'] and b['menutup'] and b['cocok'] for b in JJ.get('bulan', [])) and JJ.get('uangCocok') and JJ.get('bersamaCocok') and JJ.get('pecahCocok') and JJ.get('antara') == 0)
            print('ASAP DATA TOKO (%s, hari terakhir %s): %s — %s · galat %s' % (os.path.basename(cad[-1]), ha['akhir'], 'LULUS' if beres else 'GAGAL', json.dumps(H, ensure_ascii=False), json.dumps(ha['galat'], ensure_ascii=False)))
            if not beres: g = list(g) + ['asap']
    sys.exit(1 if g or gs else 0)
