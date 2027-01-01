#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_evaluasi.py — EVALUASI USAHA (owner 2 Jan 2027, dari catatan "Pelaku Usaha Harus Paham Ini"): Laporan › Evaluasi, per kuartal & tahun, akun owner saja.
KOTAK PASIR (nama & angka CONTOH, semua angka dihitung TANGAN di bawah), jsc saja, TANPA peramban.
  periode: tahun yang mulai di tengah, kuartal selesai / berjalan, bawaan, urutan; margin usaha = Σ laba usaha ÷ Σ omzet & bantal omzet;
  hasil atas modal: plus (rata-rata dua ujung), NOL & MINUS = "belum bisa" (bukan persen), kapan jadi plus / tidak akan; uang bebas TIDAK bergerak saat owner setor,
  pinjam, ambil, tarik, kasbon, dibayar; asal uang menutup sampai rupiah (laba · stok · bon · piutang · kasbon · waktu bayar · laci), awal sistem digeser & disebut;
  peringatan bila uangnya dari stok / bon, bukan laba; produk: beli lagi = hari berbeda, dua baris sehari bukan; laku tanpa potongan; tim: owner tidak dinilai;
  rencana B: batas mati = diam, tegas, bulan berjalan tidak dihitung; simpan: putusan wajib, periode berjalan ditolak, angka BEKU tidak ikut berubah, hapus dua ketukan,
  dua dokumen terpisah; tahun diarsip = disebut "belum bisa", bukan Rp0; pengingat 14 hari, owner saja; staf tidak bisa membaca / membuka.

    python3 alat-uji/uji_evaluasi.py            → N lulus · 0 gagal (+ asap data toko bila ada cadangan lokal)
    python3 alat-uji/uji_evaluasi.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json, glob
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import uji_pondasi  # noqa: E402
EV = 'baru/js/layar/evaluasi-logika.js'; EP = 'baru/js/layar/evaluasi-panel.js'; LG = 'baru/js/layar/laporan-logika.js'; UG = 'baru/js/layar/uang-logika.js'; SS = 'baru/js/layar/sistem-logika.js'; PJ = 'baru/js/layar/pajak-logika.js'
if EV not in uji_pondasi.MODUL: uji_pondasi.MODUL.append(EV)
SUMBER = {'ev': EV, 'panel': EP, 'laporan': 'baru/js/layar/laporan.js', 'lg': LG, 'ss': SS, 'app': 'baru/js/app.js', 'akses': 'baru/js/data/akses.js', 'rules': 'firestore.rules', 'index': 'baru/index.html', 'pages': '.github/workflows/pages.yml', 'css': 'baru/css/laporan.css', 'baca': 'baru/BACA-DULU.md'}


def jual(i, tgl, **k):
    d = {'id': 'j%d' % i, 'trxId': 't%d' % i, 'grupNota': 'g%d' % i, 'tanggal': tgl, 'jam': '09:00', 'caraBayar': 'Tunai', 'namaPelanggan': '', 'jenis': 'karung', 'merkSumber': 'Angsa', 'beratKarungAcuan': 50,
         'jumlahKarung': 10, 'totalKg': 500, 'hargaTotal': 6600000, 'hppTotalSaatJual': 6000000, 'hargaAsliSatuan': 660000, 'negoSelisih': 0, 'oleh': 'Pegawai Contoh'}
    d.update(k); return d


def tutup(tgl, laci, oleh='Pegawai Contoh'):
    return {'id': 'th-' + tgl, 'tanggal': tgl, 'jam': '21:00', 'oleh': oleh, 'selisih': 0, 'selisihLaci': 0, 'titik': {'laci': laci, 'brankas': 0, 'rekening': 0, 'amplop': 0}}


SEP = dict(jumlahKarung=1, totalKg=50, hargaTotal=660000, hppTotalSaatJual=600000)
# Toko contoh mulai 1 Jul 2026: owner setor 70 jt, beli tunai 100 karung @600 rb (60 jt). Tiap bulan laku 10 karung @660 rb, biaya toko 200 rb.
# K3: uang 70 − 60 + 19,8 − 0,6 = 29,2 jt; stok 70 karung = 42 jt → modal bersih 71,2 jt (= 70 jt + laba 1,2 jt).
# K4: beli bon 20 karung = 12 jt (baru dibayar 5 jt), setor 2 jt, pinjaman 0,5 jt (dikembalikan), ambil 1 jt, tarik 0,4 jt, kasbon owner 0,3 jt (kembali 0,1 jt), kasbon pegawai 0,15 jt, satu karung
#     dibon 0,66 jt → uang bebas 19,14 − 5 − 0,6 − 0,15 = 13,39 jt; uang 29,2 + 13,79 = 42,99 jt; harta 80 jt − utang 7 jt = modal bersih 73 jt.
KOTAK = {
    'batchMasuk': [{'id': 'b1', 'tanggal': '2026-07-01', 'jam': '08:00', 'pemasok': 'Sumber Contoh', 'caraBayar': 'tunai', 'biayaBongkar': 0, 'merkList': [{'merk': 'Angsa', 'satuan': 'karung', 'beratKarung': 50, 'jumlahKarung': 100, 'totalKg': 5000, 'subtotalHarga': 60000000, 'hargaPerKg': 12000}]},
                   {'id': 'b2', 'tanggal': '2026-10-05', 'jam': '08:00', 'pemasok': 'Roda Contoh', 'caraBayar': 'utang', 'biayaBongkar': 0, 'merkList': [{'merk': 'Angsa', 'satuan': 'karung', 'beratKarung': 50, 'jumlahKarung': 20, 'totalKg': 1000, 'subtotalHarga': 12000000, 'hargaPerKg': 12000}]}],
    'penjualan': [jual(1, '2026-07-10'), jual(2, '2026-08-10'), jual(3, '2026-09-10'),
                  jual(4, '2026-10-10', jumlahKarung=7, totalKg=350, hargaTotal=4620000, hppTotalSaatJual=4200000), jual(5, '2026-10-11', namaPelanggan='Bu Suti', **SEP), jual(6, '2026-10-12', namaPelanggan='Pak Contoh', **SEP), jual(7, '2026-10-12', namaPelanggan='Pak Contoh', **SEP),
                  jual(8, '2026-11-10', jumlahKarung=9, totalKg=450, hargaTotal=5940000, hppTotalSaatJual=5400000), jual(9, '2026-11-11', namaPelanggan='Bu Suti', hargaAsliSatuan=670000, negoSelisih=-10000, oleh='Owner', **SEP),
                  jual(10, '2026-12-10', jumlahKarung=9, totalKg=450, hargaTotal=5940000, hppTotalSaatJual=5400000), jual(11, '2026-12-20', namaPelanggan='Mbak Contoh', caraBayar='Kredit', **SEP)],
    'pengeluaranHarian': [{'id': 'h%d' % m, 'tanggal': '2026-%02d-15' % m, 'jam': '11:00', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'listrik', 'nominal': 200000, 'dari': 'laci'} for m in range(7, 13)] + [{'id': 'hp', 'tanggal': '2026-11-10', 'jam': '11:00', 'kategori': 'owner', 'keterangan': 'ambil pribadi', 'nominal': 1000000, 'dari': 'laci'}],
    'modalOwner': [{'id': 'm1', 'tipe': 'setor', 'nominal': 70000000, 'tanggal': '2026-07-01', 'jam': '07:00', 'kantong': 'laci'}, {'id': 'm2', 'tipe': 'setor', 'nominal': 2000000, 'tanggal': '2026-11-01', 'jam': '07:00', 'kantong': 'laci'},
                   {'id': 'm3', 'tipe': 'setor', 'pinjaman': True, 'nominal': 500000, 'tanggal': '2026-11-03', 'jam': '07:00', 'kantong': 'laci'}, {'id': 'm4', 'tipe': 'tarik', 'nominal': 400000, 'tanggal': '2026-12-02', 'jam': '07:00', 'kantong': 'laci'}],
    'utangOwnerMutasi': [{'id': 'u1', 'tipe': 'saldoAwal', 'pinjaman': True, 'nominal': 500000, 'tanggal': '2026-11-03', 'jam': '07:00'}, {'id': 'u2', 'tipe': 'bayar', 'nominal': 500000, 'tanggal': '2026-12-03', 'jam': '07:00', 'dari': 'laci'}],
    'kasbonMutasi': [{'id': 1, 'tipe': 'ambil', 'namaPegawai': 'Owner', 'nominal': 300000, 'tanggal': '2026-11-12', 'jam': '10:00'}, {'id': 2, 'tipe': 'bayar', 'namaPegawai': 'Owner', 'nominal': 100000, 'caraBayar': 'Tunai', 'tanggal': '2026-12-01', 'jam': '10:00'},
                     {'id': 3, 'tipe': 'ambil', 'namaPegawai': 'Pegawai Contoh', 'nominal': 150000, 'tanggal': '2026-12-05', 'jam': '10:00'}],
    'utangPemasokMutasi': [{'id': 'p1', 'tipe': 'bayar', 'pemasok': 'Roda Contoh', 'nominal': 5000000, 'bonId': 'b2', 'tanggal': '2026-11-05', 'jam': '10:00'}],
    'tutupHari': [tutup('2026-09-30', 29200000), tutup('2026-12-31', 42990000, 'Owner')],
}

SKENARIO = r"""
var lulus = 0, gagal = []; var J = function (x) { return JSON.stringify(x); };
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
var KINI = new Date('2027-01-02T10:00:00+07:00'); var W = { tanggal: '2027-01-02', jam: '10:00', kini: '2027-01-02T03:00:00.000Z', idUnik: function () { return 1; } };
var ATUR = [{ id: 'harga', targetPerKg: 1000 }]; var atur = []; var aturDengan = function (x) { atur = x || []; pasok('aturanToko', JSON.parse(J(ATUR.concat(atur)))); };
var SEMUA = ['batchMasuk', 'penjualan', 'pengeluaranHarian', 'modalOwner', 'utangOwnerMutasi', 'kasbonMutasi', 'utangPemasokMutasi', 'tutupHari'];
var pasang = function (ubah) { var K = JSON.parse(J(KOTAK)); if (ubah) ubah(K); SEMUA.forEach(function (n) { pasok(n, K[n]); }); pasok('pengaturan', [{ id: 'titikKas', tanggal: '2026-12-31', laci: 42990000, brankas: 0, rekening: 0, amplop: 0, diubahPada: '2026-12-31T14:00:00.000Z' }]); };
setelSumber('cadangan', 'kotak pasir'); pasang(); aturDengan([]);
var dekat = function (a, b) { return a !== null && a !== undefined && Math.abs(a - b) < 0.5; }; var baris = function (A, id) { var b = A.baris.find(function (x) { return x.id === id; }); return b ? b.n : 0; };

// ---- periode
ok('periode: yang ada catatannya saja, terbaru dulu, tahun lalu kuartalnya', J(evDaftar(KINI).map(function (p) { return p.key; })) === J(['2027', '2027-K1', '2026', '2026-K4', '2026-K3']), J(evDaftar(KINI).map(function (p) { return p.key; })));
var P26 = evPeriode('2026', KINI), K4 = evPeriode('2026-K4', KINI), K1 = evPeriode('2027-K1', KINI);
ok('tahun 2026 mulai di tengah (catatan pertama 1 Jul), selesai, 6 bulan', P26.dari === '2026-07-01' && P26.sampai === '2026-12-31' && P26.tengah && P26.selesai && P26.bulan.length === 6 && !P26.arsip, J(P26));
ok('K4 utuh 92 hari; K1 2027 berjalan sampai hari ini, belum selesai', K4.nHari === 92 && !K4.tengah && K4.selesai && K1.berjalan && !K1.selesai && K1.sampai === '2027-01-02', J([K4, K1]));
ok('bawaan: Januari = tahun lalu; sesudah tahunnya dievaluasi = kuartal lalu; pertengahan kuartal = kuartal lalu', evBawaan(KINI) === '2026' && evBawaan(new Date('2026-10-20T10:00:00+07:00')) === '2026-K3' && evBawaan(new Date('2026-08-20T10:00:00+07:00')) === '2026-K3');
ok('kunci aneh bukan periode', !evSah('2026-K5') && !evSah('26') && !evSah('') && evSah('2026') && evSah('2026-K1'));

// ---- angka K4 (tangan, lihat KOTAK)
var A = evAngka('2026-K4', KINI); var M = A.margin, D = A.modal, U = A.uang;
ok('margin K4: omzet 19,8 jt · laba kotor 1,8 jt · biaya 0,6 jt → laba usaha 1,2 jt = 6,06 %', M.ada && dekat(M.omzet, 19800000) && dekat(M.kotor, 1800000) && dekat(M.usaha, 1200000) && M.pct === 6.06, J(M));
ok('bantal: omzet boleh turun 1,2 ÷ 1,8 = 66,7 % sebelum rugi', M.bantal === 66.7 && M.kurangOmzet === null, J(M));
ok('tren per bulan = tiga bulan, tiap bulan 0,4 ÷ 6,6 jt', M.bulan.length === 3 && M.bulan.every(function (b) { return b.pct === 6.06; }), J(M.bulan));
ok('margin evaluasi = Σ Laporan › Laba (klMarginBulan) dan laba bersih = Laporan › Kuartal', dekat(M.bersih, kwRekap('2026-K4', KINI).labaBersih) && dekat(M.usaha, ['2026-10', '2026-11', '2026-12'].reduce(function (a, k) { return a + klMarginBulan(k, KINI).labaUsaha; }, 0)));
ok('modal bersih: awal 71,2 jt → akhir 73 jt (harta 80 jt − utang 7 jt)', D.ada && dekat(D.awal, 71200000) && dekat(D.akhir, 73000000) && dekat(D.aset, 80000000) && dekat(D.kewajiban, 7000000), J(D));
ok('hasil atas modal = 1,2 jt ÷ rata-rata 72,1 jt = 1,7 %, setahun 6,6 %; hasil atas harta 1,5 %; utang 8,8 %', D.roe === 1.7 && D.roeTahun === 6.6 && D.hasilHarta === 1.5 && D.utangPct === 8.8, J(D));
ok('ambil pribadi 1 jt + tarik 0,4 jt = 1,4 jt → tinggal −0,2 jt; kasbon owner belum kembali 0,2 jt', dekat(D.prive, 1400000) && dekat(D.tinggal, -200000) && dekat(D.kasbon, 200000), J(D));
ok('UANG BEBAS K4 = 19,14 − 5 − 0,6 − 0,15 = 13,39 jt; kas bersih 13,79 jt − dari owner 2,6 jt + ke owner 2,2 jt', dekat(U.bebas, 13390000) && dekat(U.kasBersih, 13790000) && dekat(U.dariOwner, 2600000) && dekat(U.keOwner, 2200000), J(U));
ok('kas bersih yang dipakai = arus kas mesin (Laporan)', dekat(U.kasBersih, hitungArusKasInti(function (t) { return t >= '2026-10-01' && t <= '2026-12-31'; }, ugBayaran()).bersih));
var S = U.asal;
ok('asal: laba 1,2 · stok +6 · bon +7 · piutang −0,66 · kasbon pegawai −0,15 · belum terjelaskan 0', S.ada && !S.digeser && dekat(baris(S, 'laba'), 1200000) && dekat(baris(S, 'stok'), 6000000) && dekat(baris(S, 'bon'), 7000000) && dekat(baris(S, 'piutang'), -660000) && dekat(baris(S, 'kasbon'), -150000) && S.lain === 0, J(S));
ok('asal menutup sampai rupiah: Σ baris = uang bebas', S.baris.reduce(function (a, b) { return a + b.n; }, 0) === S.bebas && S.bebas === U.bebas, J(S));
ok('kalimat: uang dari stok & bon (13 jt) lebih besar dari laba = AWAS, dua-duanya disebut', /Awas: sumber terbesarnya stok yang menipis \(Rp6\.000\.000\) dan bon pemasok yang bertambah \(Rp7\.000\.000\), sedangkan labanya cuma Rp1\.200\.000/.test(evKalimatUang(U)), evKalimatUang(U));
ok('kalimat: laba yang jadi sumber terbesar = tidak ada awas', !/Awas/.test(evKalimatUang({ ada: true, bebas: 100, asal: { ada: true, bebas: 100, baris: [{ id: 'laba', n: 70 }, { id: 'stok', n: 60 }] } })) && /labanya minus Rp20/.test(evKalimatUang({ ada: true, bebas: 100, asal: { ada: true, bebas: 100, baris: [{ id: 'laba', n: -20 }, { id: 'stok', n: 120 }] } })));

// ---- uang bebas tidak ikut bergerak bersama uang owner
var bebas0 = U.bebas; var coba = function (nama, koleksi, dok) { pasang(function (K) { K[koleksi].push(dok); }); var X = evAngka('2026-K4', KINI).uang; ok('uang bebas tetap saat owner ' + nama, dekat(X.bebas, bebas0) && !dekat(X.kasBersih, U.kasBersih), J([X.bebas, X.kasBersih])); };
coba('setor modal', 'modalOwner', { id: 'x', tipe: 'setor', nominal: 9000000, tanggal: '2026-11-20', jam: '08:00', kantong: 'laci' });
coba('meminjamkan uang ke toko', 'modalOwner', { id: 'x', tipe: 'setor', pinjaman: true, nominal: 9000000, tanggal: '2026-11-20', jam: '08:00', kantong: 'laci' });
coba('tarik modal', 'modalOwner', { id: 'x', tipe: 'tarik', nominal: 9000000, tanggal: '2026-11-20', jam: '08:00', kantong: 'laci' });
coba('ambil pribadi', 'pengeluaranHarian', { id: 'x', tanggal: '2026-11-20', jam: '08:00', kategori: 'owner', keterangan: 'x', nominal: 9000000, dari: 'laci' });
coba('kasbon', 'kasbonMutasi', { id: 9, tipe: 'ambil', namaPegawai: 'owner', nominal: 9000000, tanggal: '2026-11-20', jam: '08:00' });
coba('mengembalikan kasbon tunai', 'kasbonMutasi', { id: 9, tipe: 'bayar', namaPegawai: 'Owner', caraBayar: 'Tunai', nominal: 150000, tanggal: '2026-12-20', jam: '08:00' });
coba('dibayar utangnya', 'utangOwnerMutasi', { id: 'x', tipe: 'bayar', nominal: 9000000, tanggal: '2026-12-20', jam: '08:00', dari: 'laci' });
pasang(function (K) { K.kasbonMutasi.push({ id: 9, tipe: 'ambil', namaPegawai: 'Pegawai Contoh', nominal: 400000, tanggal: '2026-12-20', jam: '08:00' }); }); ok('kasbon PEGAWAI memotong uang bebas (bukan uang owner)', dekat(evAngka('2026-K4', KINI).uang.bebas, bebas0 - 400000));
pasang(function (K) { K.kasbonMutasi.push({ id: 9, tipe: 'bayar', namaPegawai: 'Owner', caraBayar: 'Potong gaji', alih: 'prive', nominal: 200000, tanggal: '2026-12-20', jam: '08:00' }); });
var X9 = evAngka('2026-K4', KINI); ok('kasbon owner yang dijadikan ambil pribadi tidak memindahkan uang: uang bebas & kas bersih tetap, ambil pribadi naik', dekat(X9.uang.bebas, bebas0) && dekat(X9.uang.kasBersih, U.kasBersih) && dekat(X9.modal.prive, 1600000), J(X9.uang));
pasang();

// ---- awal sistem: posisi awal tidak tercatat → digeser & disebut
var B = evAngka('2026-K3', KINI).uang; ok('K3 (bulan pertama sistem): uang bebas periode penuh −40,8 jt (beli stok 60 jt), asalnya sejak 1 Agu = 12,8 jt, menutup', dekat(B.bebas, -40800000) && B.asal.digeser && B.asal.dari === '2026-08-01' && dekat(B.asal.bebas, 12800000) && B.asal.lain === 0, J(B));
ok('kalimat K3 menyebut rentang yang digeser terpisah dari angka periode penuh', /kekurangan uang Rp40\.800\.000/.test(evKalimatUang(B)) && /Sejak 1 Agu 2026 saja: Rp12\.800\.000/.test(evKalimatUang(B)), evKalimatUang(B));
ok('K3: modal awal belum tercatat → hasil atas modal dibagi modal akhir saja (1,2 ÷ 71,2 jt = 1,7 %)', evAngka('2026-K3', KINI).modal.awal === null && evAngka('2026-K3', KINI).modal.roe === 1.7, J(evAngka('2026-K3', KINI).modal));
ok('tahun = K3 + K4 (omzet, laba usaha, laba bersih, uang bebas)', (function () { var T = evAngka('2026', KINI), a = evAngka('2026-K3', KINI), b = evAngka('2026-K4', KINI); return ['omzet', 'usaha', 'bersih'].every(function (k) { return dekat(T.margin[k], a.margin[k] + b.margin[k]); }) && dekat(T.uang.bebas, a.uang.bebas + b.uang.bebas); })());

// ---- modal bersih minus / nol
var utang = function (n, lain) { pasang(function (K) { K.utangPemasokMutasi.push({ id: 'sa', tipe: 'saldoAwal', pemasok: 'Lama Contoh', nominal: n, bonTanggal: '2026-06-20', tanggal: '2026-07-01', jam: '07:00' }); if (lain) lain(K); }); return evAngka('2026-K4', KINI).modal; };
var D1 = utang(99000000); ok('modal bersih MINUS 26 jt: tidak ada persen, kurangnya disebut', D1.ada && dekat(D1.akhir, -26000000) && D1.roe === null && D1.roeTahun === null && dekat(D1.kurang, 26000000) && /lebih besar Rp26\.000\.000 dari hartanya/.test(evKalimatModal(D1)) && !/%/.test(evKalimatModal(D1)), J(D1) + evKalimatModal(D1));
ok('diambil lebih besar dari laba → "tidak akan jadi plus", tanpa tebakan bulan', D1.bulanPlus === null && /tidak akan jadi plus/.test(evKalimatModal(D1)), evKalimatModal(D1));
var D2 = utang(99000000, function (K) { K.pengeluaranHarian = K.pengeluaranHarian.filter(function (h) { return h.kategori !== 'owner'; }); K.modalOwner = K.modalOwner.filter(function (m) { return m.tipe !== 'tarik'; }); });
ok('tanpa ambil pribadi: 26 jt ÷ (1,2 jt ÷ 92 × 30) = 66,4 → 67 bulan (±5,6 tahun)', D2.bulanPlus === 67 && /±5,6 tahun/.test(evKalimatModal(D2)), J(D2) + evKalimatModal(D2));
var D0 = utang(73000000); ok('modal bersih NOL: belum bisa (bukan persen tak hingga)', D0.akhir === 0 && D0.roe === null && D0.kurang === 0 && /persis sebesar hartanya/.test(evKalimatModal(D0)), J(D0) + evKalimatModal(D0));
var D3 = utang(72000000); ok('modal bersih tipis tapi rata-ratanya minus → tidak memakai pembagi minus', D3.akhir > 0 && (D3.roe === null || D3.roe > 0), J(D3));
ok('utang lebih dari separuh harta: kalimat mengingatkan persennya terlihat tinggi', /terlihat tinggi/.test(evKalimatModal({ ada: true, aset: 100, kewajiban: 80, akhir: 20, roe: 30, roeTahun: 90, utangPct: 80, laba: 6, prive: 0, tinggal: 6 })));
pasang(function (K) { K.tutupHari = []; }); var D4 = evAngka('2026-K4', KINI).modal; ok('tanpa hitungan tutup hari akhir kuartal: disebut sebabnya, laba & ambil pribadi tetap tampil', !D4.ada && /tutup hari/.test(D4.kenapa) && dekat(D4.laba, 1200000) && dekat(D4.prive, 1400000), J(D4)); pasang();

// ---- produk & tim
var R = A.produk; var g = R.merek[0];
ok('produk: karung terbuka & utuh Angsa satu merek; 3 pembeli bernama, 1 beli lagi (Bu Suti 2 hari; Pak Contoh 2 baris SEHARI bukan)', R.ada && R.n === 1 && g.merek === 'Angsa' && g.pembeli === 3 && g.ulang === 1 && g.ulangPct === 33.3, J(R));
ok('laku tanpa potongan: 7 dari 8 baris (satu dinego turun) = 87,5 %', g.tanpaPotonganPct === 87.5 && g.nBaris === 8, J(g));
ok('cakupan pembeli bernama = 5 × 660 rb ÷ 19,8 jt = 16,7 % omzet; untung Rp1.200/kg ≥ target Rp1.000', R.cakupan === 16.7 && g.untungKg === 1200 && g.status === 'capai' && R.targetKg === 1000, J(R));
var PB = pjPotonganBulan('2026-11'); ok('potongan per baris = potongan per bulan (satu rumus): tawar Nov 10 rb', PB.tawar === 10000 && PB.nota === 0 && PB.n === 1 && pjPotonganHarian('2026-11').tawar === 10000, J(PB));
ok('tim: nota per orang; lembar tulis tidak menilai Owner', A.tim.orang.length === 2 && A.tim.orang.find(function (o) { return o.nama === 'Pegawai Contoh'; }).nota === 7 && J(Object.keys(evDraf('2026-K4', KINI).orang)) === J(['Pegawai Contoh']), J(A.tim));
ok('Organisasi 30 hari = angka yang sama dari fungsi berentang', J(pdOrganisasi(KINI).orang) === J(pdOrangRentang('2026-12-04', '2027-01-02').daftar) && pdOrganisasi(KINI).nBerlaku === 2, J(pdOrganisasi(KINI)));

// ---- periode yang baru jalan
var Z = evAngka('2027-K1', KINI); ok('periode baru 2 hari ditandai dini; tanpa omzet = belum bisa, bukan 0 %', Z.dini && Z.berjalan && !Z.margin.ada && Z.margin.pct === undefined && !evAngka('2026-K4', KINI).dini, J(Z.margin));
ok('bantal paling besar 100 %', (function () { pasok('penyesuaianStok', [{ id: 's1', tanggal: '2026-12-08', jam: '10:00', merk: 'Angsa', selisihKg: 500, nilaiRp: 6000000 }]); var b = evAngka('2026-K4', KINI).margin; pasok('penyesuaianStok', []); return b.usaha > b.kotor && b.bantal === 100; })());

// ---- simpan: aturan & pembekuan
var tl = function (d, kini) { return susunEvaluasi(d, W, kini || KINI).tolak || ''; };
ok('simpan ditolak: tanpa putusan, periode berjalan, periode tak dikenal, tanpa catatan, terlalu panjang', /putusan/.test(tl({ key: '2026-K4', putusan: ' ' })) && /masih berjalan/.test(tl({ key: '2027-K1', putusan: 'lanjut' })) && /tidak dikenal/.test(tl({ key: '2026-K9', putusan: 'lanjut' })) && /belum punya catatan/.test(tl({ key: '2025', putusan: 'lanjut' })) && /paling panjang/.test(tl({ key: '2026-K4', putusan: Array(900).join('x') })));
var r1 = susunEvaluasi({ key: '2026-K4', jalan: ' ramai ', macet: '', putusan: 'Belanja seharga yang laku', orang: { 'Pegawai Contoh': { bagus: 'teliti', latih: '', janji: 'diajari tutup hari' }, 'Kosong': { bagus: ' ', latih: '', janji: '' } } }, W, KINI);
var dok = r1.dokumen[0].data; ok('satu dokumen aturanToko/evaluasi, rapi, orang tanpa catatan tidak disimpan, angka ikut dibekukan', !r1.tolak && r1.dokumen.length === 1 && r1.dokumen[0].koleksi === 'aturanToko' && dok.id === 'evaluasi' && dok.daftar.length === 1 && dok.daftar[0].jalan === 'ramai' && J(Object.keys(dok.daftar[0].orang)) === J(['Pegawai Contoh']) && dekat(dok.daftar[0].angka.uang.bebas, 13390000), J(dok).slice(0, 500));
ok('isi dokumen sah untuk server: tidak ada undefined / NaN / larik di dalam larik', (function () { var s = true; (function jalan(x, diLarik) { if (x === undefined || (typeof x === 'number' && !isFinite(x))) { s = false; return; } if (Array.isArray(x)) { if (diLarik) s = false; x.forEach(function (y) { jalan(y, true); }); return; } if (x && typeof x === 'object') Object.keys(x).forEach(function (k) { jalan(x[k], false); }); })(dok, false); return s; })());
aturDengan([dok]); pasang(function (K) { K.pengeluaranHarian.push({ id: 'tambah', tanggal: '2026-12-18', jam: '11:00', kategori: 'toko', untuk: 'toko', keterangan: 'susulan', nominal: 800000, dari: 'laci' }); });
ok('BEKU: catatan lama berubah → hitungan hidup ikut, angka tersimpan TIDAK', dekat(evAngka('2026-K4', KINI).uang.bebas, 12590000) && dekat(evSimpanan('2026-K4').angka.uang.bebas, 13390000), J([evAngka('2026-K4', KINI).uang.bebas]));
var r2 = susunEvaluasi({ key: '2026-K4', jalan: 'ramai', macet: '', putusan: 'Diubah', orang: evSimpanan('2026-K4').orang }, W, KINI); ok('mengubah tulisan tidak mengganti angka beku', dekat(r2.dokumen[0].data.daftar[0].angka.uang.bebas, 13390000) && r2.dokumen[0].data.daftar[0].putusan === 'Diubah' && /tetap yang dibekukan/.test(r2.patch.kabar), J(r2.patch));
ok('tanpa perubahan = ditolak (tidak menulis kosong)', /Tidak ada yang diubah/.test(tl({ key: '2026-K4', jalan: 'ramai', macet: '', putusan: 'Belanja seharga yang laku', orang: evSimpanan('2026-K4').orang })));
var r3 = susunEvaluasi({ key: '2026', putusan: 'Tahun depan satu pintu belanja', orang: {} }, W, KINI); ok('evaluasi lain tidak hilang saat menyimpan yang baru', r3.dokumen[0].data.daftar.length === 2); aturDengan([r3.dokumen[0].data]);
ok('urut terbaru dulu, tahun di atas kuartal terakhirnya; bawaan pindah ke periode yang belum', J(evSemua().map(function (x) { return x.key; })) === J(['2026', '2026-K4']) && evBawaan(KINI) === '2026');
ok('hapus butuh dua ketukan dan hanya menghapus yang dipilih', susunHapusEvaluasi('2026', W, false).perluYakin && J(susunHapusEvaluasi('2026', W, true).dokumen[0].data.daftar.map(function (x) { return x.key; })) === J(['2026-K4']));
var q3 = { id: 'evaluasi', daftar: [{ key: '2026-K3', tanggal: '2026-10-03', jam: '20:00', orang: { 'Pegawai Contoh': { janji: 'naik jatah nego' } }, jalan: '', macet: '', putusan: 'Cek literan', angka: null }] }; aturDengan([q3]);
ok('janji & putusan periode sebelumnya ditagih di periode berikutnya; periode itu sendiri tidak menagih dirinya', evSebelum('2026-K4', KINI).key === '2026-K3' && evSebelum('2026-K4', KINI).orang['Pegawai Contoh'].janji === 'naik jatah nego' && evSebelum('2026', KINI).key === '2026-K3' && evSebelum('2026-K3', KINI) === null);
pasang(); aturDengan([]);

// ---- rencana B
ok('rencana B bawaan kosong & semua batas mati: tidak ada yang kena', !evRencana().ada && evKena(KINI).length === 0);
ok('rencana B menolak angka aneh & "Lain" tanpa isi', /angka bulat/.test(susunRencana({ rugiBulan: 'dua' }, W).tolak) && /angka bulat/.test(susunRencana({ turunKuartal: '99' }, W).tolak) && /perlu ditulis/.test(susunRencana({ tujuan: 'lain' }, W).tolak));
var rb = susunRencana({ tujuan: 'besar', teks: ' dua cabang ', syarat: '', rugiBulan: '2', merekBulan: '', turunKuartal: '' }, W).dokumen; ok('rencana B = dokumennya sendiri (menyimpan evaluasi tidak menimpanya)', rb.length === 1 && rb[0].data.id === 'evaluasiRencana' && rb[0].data.batas.rugiBulan === 2 && rb[0].data.batas.merekBulan === 0 && rb[0].data.teks === 'dua cabang', J(rb));
var batas = function (b) { aturDengan([{ id: 'evaluasiRencana', batas: b }]); return evKena(KINI).map(function (k) { return k.id + (k.merek ? ':' + k.merek : ''); }).join(','); };
var rugi = function (bulan) { pasang(function (K) { bulan.forEach(function (m) { K.pengeluaranHarian.push({ id: 'r' + m, tanggal: '2026-' + m + '-20', jam: '11:00', kategori: 'toko', untuk: 'toko', keterangan: 'x', nominal: 900000, dari: 'laci' }); }); }); };
rugi(['11', '12']); ok('laba usaha minus Nov & Des: batas 2 kena, batas 3 tidak (Okt untung); Januari berjalan tidak dihitung', batas({ rugiBulan: 2 }) === 'rugiBulan' && batas({ rugiBulan: 3 }) === '' && batas({ rugiBulan: 0 }) === '', batas({ rugiBulan: 2 }));
rugi(['10', '11']); ok('minus yang sudah putus (Des untung) tidak kena', batas({ rugiBulan: 2 }) === '' && batas({ rugiBulan: 1 }) === '');
pasang(); ok('batas lebih panjang dari umur catatan = belum bisa dinilai, tidak kena', (function () { rugi(['07', '08', '09', '10', '11', '12']); var x = batas({ rugiBulan: 6 }) + '|' + batas({ rugiBulan: 7 }); pasang(); return x === 'rugiBulan|'; })());
ATUR = [{ id: 'harga', targetPerKg: 1500 }]; ok('merek: untung Rp1.200/kg di bawah target Rp1.500 tiga bulan = kena, menyebut mereknya', batas({ merekBulan: 3 }) === 'merekBulan:Angsa'); ATUR = [{ id: 'harga', targetPerKg: 1200 }]; ok('merek: tepat di target = TIDAK kena (tegas di bawah)', batas({ merekBulan: 3 }) === ''); ATUR = [{ id: 'harga', targetPerKg: 1000 }];
ok('modal bersih naik 71,2 → 73 jt: tidak kena; turun: kena', batas({ turunKuartal: 1 }) === '' && (function () { pasang(function (K) { K.tutupHari[1].titik.laci = 30000000; }); var x = batas({ turunKuartal: 1 }); var y = batas({ turunKuartal: 2 }); pasang(); return x === 'turunKuartal' && y === ''; })());
aturDengan([]);

// ---- tahun yang sudah diarsip tutup buku: disebut, bukan Rp0
var PA = Object.assign({}, K4, { arsip: true }); var ar = [evUang(PA, KINI), evProduk(PA), evTim(PA)];
ok('arsip: uang bebas, produk & tim = belum bisa + sebab, tanpa satu angka pun', ar.every(function (x) { return x.ada === false && /diarsip/.test(x.kenapa) && Object.keys(x).length === 2; }) && evModal(PA, M, KINI).prive === null, J(ar));
ok('kalimat arsip menyebut sebabnya', /belum bisa dihitung — .*diarsip/.test(evKalimatUang(ar[0])));

// ---- pengingat
var png = function (t) { return evSumberPengingat(new Date(t + 'T10:00:00+07:00')).map(function (x) { return x.id; }).join(','); };
ok('pengingat: Januari = SATU tagihan (tahun, bukan tahun + K4), menyebut sebelum tutup buku', png('2027-01-02') === 'evaluasi|2026' && /SEBELUM tutup buku 2026/.test(evSumberPengingat(KINI)[0].ket) && evSumberPengingat(KINI)[0].jatuh === '2027-01-01', png('2027-01-02'));
ok('pengingat: 14 hari pertama saja; Oktober = K3', png('2027-01-14') === 'evaluasi|2026' && png('2027-01-15') === '' && png('2026-10-05') === 'evaluasi|2026-K3', [png('2027-01-14'), png('2027-01-15'), png('2026-10-05')].join(' / '));
aturDengan([r3.dokumen[0].data]); ok('pengingat hilang sesudah evaluasinya ditulis', png('2027-01-02') === '');
rugi(['11', '12']); aturDengan([r3.dokumen[0].data, { id: 'evaluasiRencana', batas: { rugiBulan: 2 } }]); ok('batas yang kena ikut diingatkan 14 hari pertama bulan', png('2027-01-02') === 'evaluasi|batas|rugiBulan|2026-12' && png('2027-01-20') === '', png('2027-01-02')); pasang(); aturDengan([]);
var SB = ssSumberPengingat(KINI, { peringatan: evSumberPengingat(KINI) }).filter(function (x) { return x.jenis === 'evaluasi'; }), SK = ssSumberPengingat(KINI, {}).filter(function (x) { return x.jenis === 'evaluasi'; });
ok('pengingat evaluasi hanya lewat lokal.peringatan (owner); tanpa itu (tablet / staf) tidak ada', SB.length === 1 && SK.length === 0);
ok('jenis evaluasi khusus owner: tidak di daftar tablet, tidak ikut salinan setelan tablet, bawaan menyala ke Owner', SS_PENGINGAT_KHUSUS_OWNER.indexOf('evaluasi') >= 0 && !ssPengingatTablet('evaluasi') && !('evaluasi' in ssSalinanPengingatTablet(ssAtur('pengingat')).nyala) && SS_ATUR_BAWAAN.pengingat.nyala.evaluasi === true && J(SS_ATUR_BAWAAN.pengingat.ke.evaluasi) === '["Owner"]');
ok('membaca saja: menghitung tidak mengubah satu pun catatan', (function () { var a = J(SEMUA.map(function (n) { return KOTAK[n]; })); pasang(); evAngka('2026', KINI); return a === J(SEMUA.map(function (n) { return KOTAK[n]; })); })());
print(J({ lulus: lulus, gagal: gagal }));
"""

# yang TIDAK boleh ada di evaluasi-logika: DOM, tulisan langsung, mesin uang beku, pembaca koleksi uang mentah (angka lewat fungsi sumber)
TERLARANG = ['document.', 'tulisDokumen', "from '../mesin/", 'ambilPengeluaranHarian', 'ambilUtangPemasokMutasi', 'ambilKasbonMutasi', 'ambilPiutangMutasi', 'hitungLaba', 'hitungArusKas', 'cacheMentah']
STATIS = [
    ('tab Evaluasi terdaftar di Laporan', 'lg', ["['pondasi', 'Pondasi'], ['evaluasi', 'Evaluasi'], ['dokumen', 'Dokumen']"]),
    ('layar Laporan memasang panel, aksi, keadaan & penjaga isian', 'laporan', ["import { gambarEvaluasi, aksiPanelEvaluasi } from './evaluasi-panel.js';", "s.keluarga === 'evaluasi' ? gambarEvaluasi(s, L, kini(), grid)", 'aksiPanelEvaluasi({ set, st, tulis, waktu, kini })', 'evKey: null, evDraf: null, evRencanaDraf: null, yakinEv: null, evBuka: {}', "'evDraf', 'evRencanaDraf'], []);"]),
    ('tiga angka, produk, tim, rencana B, putusan tergambar di HP dan di layar lebar', 'panel', ['${kepala}${T.modal}${T.margin}${T.uang}${evpProduk(A, s)}${evpTim(A, S, lalu)}${evpRencana(s, kini)}${evpPutusan(s, S)}', '${kepala}${T.modal}${evpPutusan(s, S)}', '${T.margin}${T.uang}${evpRencana(s, kini)}', '${evpProduk(A, s)}${evpTim(A, S, lalu)}']),
    ('periode tersimpan digambar dari angka beku; beda dengan sekarang disebut', 'panel', ['S && S.angka ? S.angka : evAngka(key, kini)', 'evpGeser(S, kini)', 'Kalau dihitung ulang sekarang']),
    ('app.js: pengingat evaluasi hanya dihitung untuk owner', 'app', ["if (!a || a.jenis !== 'owner') return []; try { return pwSumberPengingat(sekarangCadangan || new Date()).concat(sumberLaci(), sumberEvaluasi());", 'function sumberEvaluasi()', "LC_JENIS.push('evaluasi');"]),
    ('sistem-logika: jenis evaluasi khusus owner', 'ss', ["SS_JENIS_EVALUASI.indexOf(p.jenis) >= 0 && /", '.concat(SS_JENIS_PERINGATAN, SS_JENIS_LACI, SS_JENIS_EVALUASI);']),
    ('server: aturanToko dibaca staf per id, owner saja yang menulis', 'rules', ["match /aturanToko/{id} {", "allow read: if owner() || (id in ["]),
    ('index.html memuat dua modul di muka', 'index', ['js/layar/evaluasi-logika.js', 'js/layar/evaluasi-panel.js']),
    ('gerak + hormat pengurang gerak', 'css', ['@keyframes evDenyut', '.ev-batang u, .layar-laporan .ev-asal u { transition: none; }']),
    ('pages.yml menjalankan uji ini', 'pages', ['python3 alat-uji/uji_evaluasi.py && python3 alat-uji/uji_evaluasi.py --kontrol']),
    ('BACA-DULU menjelaskan layarnya', 'baca', ['Evaluasi usaha', 'evaluasiRencana', 'uji_evaluasi.py']),
]

RUSAK = [
    ('uang bebas: modal dari owner dihitung hasil usaha', EV, "const bebas = a.bersih - jml(masukOwner) + jml(keOwner);", "const bebas = a.bersih + jml(keOwner);"),
    ('uang bebas: ambil pribadi memotong', EV, "const bebas = a.bersih - jml(masukOwner) + jml(keOwner);", "const bebas = a.bersih - jml(masukOwner);"),
    ('kasbon owner: potong gaji dikira uang masuk', UG, "m.tipe === 'bayar' && !kasbonPotongGaji(m)) kembali += n;", "m.tipe === 'bayar') kembali += n;"),
    ('kasbon pegawai ikut dikeluarkan', UG, "if (!ugKasbonOwner(m) || !m.tanggal || m.tanggal < awal", "if (!m.tanggal || m.tanggal < awal"),
    ('asal: stok terbalik tanda', EV, "a.stok - b.stok],", "b.stok - a.stok],"),
    ('asal: sisa disembunyikan', EV, "const lain = bebas - baris.reduce((x, r) => x + r.n, 0);", "const lain = 1;"),
    ('asal: awal sistem tidak digeser', EV, "const geser = p && P.dari <= p;", "const geser = false;"),
    ('awas walau laba sumber terbesar', EV, "jml >= A.bebas / 2 && jml > Math.max(0, n('laba'))", "jml >= A.bebas / 2"),
    ('modal minus tetap diberi persen', EV, "const bisa = akhir > 0 && pembagi > 0 && evBil(laba);", "const bisa = evBil(laba);"),
    ('modal: awal periode diabaikan', EV, "const pembagi = awal === null ? akhir : (awal + akhir) / 2;", "const pembagi = akhir;"),
    ('kapan plus: ditebak walau modalnya mengecil', EV, "kurang > 0 && perBulan > 0 ? Math.ceil(kurang / perBulan) : null", "kurang > 0 ? Math.ceil(kurang / Math.abs(perBulan)) : null"),
    ('bantal dibagi omzet', EV, "usaha / kotor * 100)) : null", "usaha / omzet * 100)) : null"),
    ('bantal tanpa batas 100', EV, "evSatu(Math.min(100, usaha / kotor * 100))", "evSatu(usaha / kotor * 100)"),
    ('beli lagi: dua baris sehari dihitung', LG, "(g.orang[k] = g.orang[k] || {})[p.tanggal] = 1;", "(g.orang[k] = g.orang[k] || {})[p.id] = 1;"),
    ('tawar tidak terbaca sebagai potongan', PJ, "asli > 0 && sel < 0 && asli + sel > 0 && dasar > 0 ? Math.round(dasar * -sel / (asli + sel)) : 0, adaDaftar", "0, adaDaftar"),
    ('owner ikut dinilai', EV, ".filter((n) => !evOwner(n))", ""),
    ('periode berjalan boleh disimpan', EV, "if (!P.selesai) return { tolak:", "if (false) return { tolak:"),
    ('putusan boleh kosong', EV, "if (putusan.length < 3) return", "if (false) return"),
    ('angka beku diganti saat tulisan diubah', EV, "const angka = lama && lama.angka ? lama.angka : evSalin(evAngka(key, kini));", "const angka = evSalin(evAngka(key, kini));"),
    ('menyimpan satu menghapus yang lain', EV, "const daftar = [x].concat(evSemua().filter((y) => y.key !== key));", "const daftar = [x];"),
    ('hapus sekali ketuk', EV, "if (!yakin) return { perluYakin: true, tolak: 'Hapus evaluasi '", "if (false) return { perluYakin: true, tolak: 'Hapus evaluasi '"),
    ('batas: bulan berjalan ikut', EV, "const bulanLalu = geserBulan(iso.slice(0, 7), -1); const p = lpPertama(); const out = [];", "const bulanLalu = iso.slice(0, 7); const p = lpPertama(); const out = [];"),
    ('batas: satu bulan minus sudah kena', EV, "M.every((m) => !m.tanpaCatatan && m.labaUsaha < 0)", "M.some((m) => !m.tanpaCatatan && m.labaUsaha < 0)"),
    ('batas modal: naik dikira turun', EV, "k.bersih < K[i + 1].bersih", "k.bersih !== K[i + 1].bersih"),
    ('arsip: produk dihitung dari catatan yang sudah pindah', EV, "if (P.arsip) return { ada: false, kenapa: 'nota tahun ini sudah diarsip tutup buku' };", ""),
    ('pengingat abadi', EV, "evHari(jatuh, iso) <= EV_SUSUL && !evSimpanan(key)", "!evSimpanan(key)"),
    ('pengingat Januari menagih K4, bukan tahunnya', EV, "const key = /-K4$/.test(lalu) ? lalu.slice(0, 4) : lalu;", "const key = lalu;"),
    ('pengingat evaluasi bocor ke tablet', SS, "'banding', 'bandingBulan'];\nexport const SS_PENGINGAT_KHUSUS_OWNER", "'banding', 'bandingBulan', 'evaluasi'];\nexport const SS_PENGINGAT_KHUSUS_OWNER"),
]
RUSAK_STATIS = [
    ('dokumen evaluasi dibuka untuk staf (rules)', 'rules', "'bukuPegangan', 'rutin'] && staf(['ben', 'karyawan'])", "'bukuPegangan', 'rutin', 'evaluasi'] && staf(['ben', 'karyawan'])"),
    ('tablet mendengar dokumen evaluasi', 'akses', "'bukuPegangan'], pengaturan:", "'bukuPegangan', 'evaluasiRencana'], pengaturan:"),
    ('Laporan dibuka untuk staf', 'akses', "export const LAYAR_STAF = ['jual', 'pelanggan', 'stok', 'menu'];", "export const LAYAR_STAF = ['jual', 'pelanggan', 'stok', 'menu', 'laporan'];"),
    ('pengingat dihitung untuk semua akun', 'app', "concat(sumberLaci(), sumberEvaluasi());", "concat(sumberLaci());"),
    ('logika menyentuh mesin uang', 'ev', "import { RP, geserBulan", "import { hitungNeraca } from '../mesin/beku.js'; import { RP, geserBulan"),
    ('logika menulis ke koleksi lain', 'ev', "{ koleksi: 'aturanToko', data: { id: EV_RENCANA_ID", "{ koleksi: 'modalOwner', data: { id: EV_RENCANA_ID"),
    ('panel selalu memakai hitungan hidup', 'panel', "S && S.angka ? S.angka : evAngka(key, kini)", "evAngka(key, kini)"),
]

ASAP = r"""
var out = { galat: null };
try {
  Object.keys(CAD.data || CAD).forEach(function (n) { var d = (CAD.data || CAD)[n]; if (Array.isArray(d)) pasok(n, d); }); setelSumber('cadangan', 'asap');
  var akhir = ''; ambilPenjualan().forEach(function (p) { if ((p.tanggal || '') > akhir) akhir = p.tanggal; }); out.akhir = akhir; var K = new Date(akhir + 'T20:00:00+07:00'); var dk = function (a, b) { return Math.abs((a || 0) - (b || 0)) < 2; };
  out.periode = evDaftar(K).map(function (P) { var t = Date.now(); var A = evAngka(P.key, K); var S = A.uang.asal || {}; var ada = !A.arsip; var a = ada ? hitungArusKasInti(function (x) { return !!x && x >= P.dari && x <= P.sampai; }, ugBayaran()) : null;
    return { key: P.key, ms: Date.now() - t, galat: ['margin', 'modal', 'uang', 'produk', 'tim'].filter(function (k) { return A[k] && A[k].galat; }), laba: dk(A.margin.bersih, P.bulan.reduce(function (x, k) { return x + klMarginBulan(k, K).labaBersih; }, 0)), kas: !ada || dk(A.uang.kasBersih, a.bersih), tutup: !S.ada || S.baris.reduce(function (x, b) { return x + b.n; }, 0) === S.bebas, persenPalsu: !!(A.modal.ada && A.modal.akhir <= 0 && A.modal.roe !== null), besar: JSON.stringify(A).length }; });
  var th = evDaftar(K).filter(function (P) { return P.jenis === 'tahun'; }); out.tahunMenutup = th.every(function (T) { var q = evDaftar(K).filter(function (P) { return P.jenis === 'kuartal' && P.key.slice(0, 4) === T.key; }); var A = evAngka(T.key, K); return ['omzet', 'usaha', 'bersih'].every(function (k) { return dk(A.margin[k], q.reduce(function (x, P) { return x + (evAngka(P.key, K).margin[k] || 0); }, 0)); }); });
  out.pengingat = evSumberPengingat(K).length; out.kena = evKena(K).length;
} catch (e) { out.galat = String((e && e.stack) || e).slice(0, 600); }
print(JSON.stringify(out));
"""


def jalan(teks):
    r, out = uji_pondasi.jsc("var __KINI = new Date('2027-01-02T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n" + uji_pondasi.bundel(teks) + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO)
    if r.returncode != 0 or not out.startswith('{'): return 0, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(out); return h['lulus'], h['gagal']


def statis(src):
    g = []; n = 0
    for nama, berkas, daftar in STATIS:
        kurang = [x for x in daftar if x not in src[berkas]]
        if kurang: g.append(nama + ' → tidak ketemu: ' + kurang[0][:120])
        else: n += 1
    ev = src['ev']
    kena = [x for x in TERLARANG if x in ev]
    if kena: g.append('evaluasi-logika menyentuh ' + kena[0] + ' — angkanya harus lewat fungsi sumber')
    else: n += 1
    if ev.count("koleksi: '") != 2 or ev.count("koleksi: 'aturanToko'") != 2: g.append('evaluasi-logika menulis selain dua dokumen aturanToko miliknya')
    else: n += 1
    # staf: server (daftar baca per id), pendengar perangkat, dan layar
    for berkas in ('rules', 'akses'):
        baris = [b for b in src[berkas].split('\n') if ("aturanToko" in b and not b.strip().startswith('//')) or 'allow read: if owner() || (id in [' in b]
        if any("'evaluasi'" in b or "'evaluasiRencana'" in b for b in baris): g.append('dokumen evaluasi terbaca staf lewat ' + berkas)
        else: n += 1
    if "export const LAYAR_STAF = ['jual', 'pelanggan', 'stok', 'menu'];" not in src['akses']: g.append('layar yang bisa dibuka staf berubah — pastikan Laporan (Evaluasi) tetap tertutup')
    else: n += 1
    return n, g


def muat():
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in uji_pondasi.MODUL), dict((k, open(os.path.join(AKAR, v), encoding='utf-8').read()) for k, v in SUMBER.items())


if __name__ == '__main__':
    teks, src = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b); l, g = jalan(T)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_STATIS:
            if src[berkas].count(a) < 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            S = dict(src); S[berkas] = S[berkas].replace(a, b); l, g = statis(S)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = jalan(teks); ls, gs = statis(src)
    print('KOTAK PASIR: %d lulus · %d gagal' % (l, len(g)))
    for x in g: print('   ✗ ' + x)
    print('STATIS: %d lulus · %d gagal' % (ls, len(gs)))
    for x in gs: print('   ✗ ' + x)
    cad = sorted(glob.glob(os.path.join(AKAR, 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')), key=os.path.basename)
    if cad and '--tanpa-asap' not in sys.argv:
        r, out = uji_pondasi.jsc(uji_pondasi.bundel(teks) + '\nvar CAD = ' + open(cad[-1], encoding='utf-8').read() + ';\n' + ASAP)
        if r.returncode != 0 or not out.startswith('{'): print('ASAP DATA TOKO: JSC JATUH ' + (r.stderr or r.stdout)[-600:]); g.append('asap')
        else:
            h = json.loads(out); beres = not h['galat'] and h['periode'] and h['tahunMenutup'] and all(not p['galat'] and p['laba'] and p['kas'] and p['tutup'] and not p['persenPalsu'] and p['besar'] < 20000 for p in h['periode'])
            print('ASAP DATA TOKO (%s, hari terakhir %s): %s — %s' % (os.path.basename(cad[-1]), h.get('akhir'), 'MENUTUP' if beres else 'GAGAL', json.dumps(h, ensure_ascii=False)))
            if not beres: g.append('asap data toko')
    sys.exit(1 if g or gs else 0)
