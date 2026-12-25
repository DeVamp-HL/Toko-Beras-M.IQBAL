#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_bayar_bon.py — BAYAR BON YANG RAPI (owner 16 Des 2026, rules v31). KOTAK PASIR (nama & angka CONTOH), jsc saja, TANPA peramban.
  BN cocok: pembayaran MENUNJUK NOTA — pilihan kasir menang (lebih dari nota pilihan ditolak, cicilan boleh), pas dengan TEPAT satu nota → ditunjuk sendiri,
     pas dengan dua nota → tidak menebak (tertua dulu + kalimat), pas semua, melebihi semua bon ditolak, uang diterima kemarin tidak menutup nota yang lahir
     sesudahnya.
  SB simpan: dokumen pembayaran (untukNota), sisa per nota berubah tapi TOTAL = mesin (sama dengan pembayaran tanpa tunjuk), catatan SUSULAN (tanggal = hari
     uang diterima, jam kosong, dicatatTanggal / dicatatJam), batas mundur karyawan = setelan owner, masa depan & tanggal rusak ditolak, penjaga KEMBAR dua
     ketukan, dibawa oleh, faktur + nota sekaligus ditolak.
  BKT kertas: bukti bayar (dua tanggal bila susulan, SISA BON / LUNAS, nota belum lunas, baris QR terakhir hanya bila ber-QR), struk sisa bon, teks polos
     ≤ lebar kertas, pesan WhatsApp.
  BP tautan: tautan cek bon lahir sendiri (kode 22 huruf), yang sudah ada dipakai lagi & hanya ditulis bila berubah, bentuknya = penjaga kiriman rules v31
     (cekBonSah), tautan massal hanya untuk yang masih berutang & belum punya, QR struk bon = tautan + kunci nota (≤ batas QR), pemindai mengenalinya.
  PL setelan: batas mundur karyawan & batas kurang bayar receh (bawaan 1 hari, Rp20.000; angka lain ditolak).
  AK penjaga kiriman: ringkasan cek bon dari tablet — bentuk tidak sah / kunci berganti ditahan.
  ST statis: layar Pelanggan, Jual, app.js, rules, penjaga kiriman tersambung.

    python3 alat-uji/uji_bayar_bon.py            → N lulus · 0 gagal
    python3 alat-uji/uji_bayar_bon.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_ambil_bon  # noqa: E402
JSC = uji_ambil_bon.JSC
BN = 'baru/js/layar/bon-logika.js'; BKT = 'baru/js/layar/bukti-bayar-logika.js'; BP = 'baru/js/layar/bon-publik-logika.js'; FK = 'baru/js/layar/faktur-logika.js'
TK = 'baru/js/layar/tanda-kenal-logika.js'; PL = 'baru/js/layar/pelanggan-logika.js'; AK = 'baru/js/data/akses.js'
MODUL = bundel_baru.lengkapi(list(uji_ambil_bon.MODUL) + [BKT])
SUMBER = {'pelanggan': 'baru/js/layar/pelanggan.js', 'jual': 'baru/js/layar/jual.js', 'app': 'baru/js/app.js', 'rules': 'firestore.rules', 'index': 'baru/index.html',
          'pages': '.github/workflows/pages.yml', 'hal': 'baru/js/bon-halaman.js', 'kanvas': 'baru/js/inti/struk-kanvas.js', 'kerangka': 'baru/css/kerangka.css'}
JAM = "var __KINI = new Date('2026-12-16T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"
jual = uji_ambil_bon.jual

KOTAK = {
    'penjualan': [
        jual(101, '2026-11-20', 'Kredit', 'Bu Sari', 'a1', 300000), jual(102, '2026-12-01', 'Kredit', 'Bu Sari', 'a2', 200000), jual(103, '2026-12-10', 'Kredit', 'Bu Sari', 'a3', 150000),
        jual(111, '2026-12-02', 'Kredit', 'Pak Dua', 'b1', 100000), jual(112, '2026-12-05', 'Kredit', 'Pak Dua', 'b2', 100000),
        jual(121, '2026-11-25', 'Kredit', 'Bu Lunas', 'c1', 50000),
        jual(131, '2026-12-01', 'Kredit', 'Pak Baru', 'd0', 250000), jual(132, '2026-12-15', 'Kredit', 'Pak Baru', 'd1', 400000),
        # kurang bayar receh: nota e1 Rp100.000 baru dibayar Rp85.000 (sisa Rp15.000), nota e2 utuh
        jual(141, '2026-12-03', 'Kredit', 'Bu Receh', 'e1', 100000), jual(142, '2026-12-08', 'Kredit', 'Bu Receh', 'e2', 200000),
        # struk: nota TUNAI N1 & nota BON N2 milik Bu Struk yang membayar bon lama sekalian, nota N3 tanpa bon lama
        jual(151, '2026-12-01', 'Kredit', 'Bu Struk', 'f0', 500000),
        jual(152, '2026-12-16', 'Tunai', 'Bu Struk', 'N1', 180000, uangDiterima=200000, kembalian=20000),
        jual(153, '2026-12-16', 'Kredit', 'Bu Struk', 'N2', 90000),
        jual(154, '2026-12-16', 'Tunai', 'Bu Struk', 'N3', 60000, uangDiterima=100000, kembalian=40000),
    ],
    'piutangMutasi': [{'id': 201, 'tanggal': '2026-11-26', 'jam': '10:00', 'tipe': 'bayar', 'namaPelanggan': 'Bu Lunas', 'nominal': 50000, 'caraBayar': 'Tunai'},
                      {'id': 202, 'tanggal': '2026-12-04', 'jam': '10:00', 'tipe': 'bayar', 'namaPelanggan': 'Bu Receh', 'nominal': 85000, 'caraBayar': 'Tunai', 'untukNota': ['n:e1']},
                      {'id': 203, 'tanggal': '2026-12-16', 'jam': '09:00', 'tipe': 'bayar', 'namaPelanggan': 'Bu Struk', 'nominal': 200000, 'caraBayar': 'Tunai', 'untukNota': ['n:f0'], 'bersamaNota': 'N1'},
                      {'id': 204, 'tanggal': '2026-12-16', 'jam': '09:00', 'tipe': 'bayar', 'namaPelanggan': 'Bu Struk', 'nominal': 100000, 'caraBayar': 'Tunai', 'untukNota': ['n:f0'], 'bersamaNota': 'N2'}],
    'pelangganCatatan': [], 'bonPublik': [], 'aturanToko': [], 'ambilBarang': [],
}

SKENARIO = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(typeof ket === 'string' ? ket : JSON.stringify(ket)).slice(0, 700) : '')); }
var J = function (x) { return JSON.stringify(x); };
var KINI = new Date('2026-12-16T10:00:00+07:00'); var nId = 900000;
var W = { tanggal: '2026-12-16', jam: '10:00', kini: '2026-12-16T03:00:00.000Z', idUnik: function () { nId += 1; return nId + 0.5; } };
var segar = function () { var K0 = JSON.parse(J(KOTAK)); Object.keys(K0).forEach(function (n) { pasok(n, K0[n]); }); };
segar(); setelSumber('cadangan', 'kotak pasir');
var sisa = function (k) { var b = semuaBon(KINI).filter(function (x) { return x.kunci === k; })[0]; return b ? Math.round(b.sisa) : null; };
var perNota = function (k) { return bnNotaOrang(KINI, k).map(function (x) { return [x.tanggal, x.sisa]; }); };
var urutan = function (arr) { var i = 0; return function (n) { var b = new Uint8Array(n); for (var j = 0; j < n; j++) { b[j] = arr[i % arr.length]; i++; } return b; }; };

// ==================== BN · PEMBAYARAN MENUNJUK NOTA ====================
var NS = bnNotaOrang(KINI, 'bu sari'); var kA1 = NS[0] && NS[0].kunci, kA2 = NS[1] && NS[1].kunci, kA3 = NS[2] && NS[2].kunci;
ok('BN: nota terbuka tertua dulu, berkunci n:<nota>, sisa per nota', NS.length === 3 && J(NS.map(function (x) { return [x.tanggal, x.sisa]; })) === J([['2026-11-20', 300000], ['2026-12-01', 200000], ['2026-12-10', 150000]]) && NS.every(function (x) { return /^n:./.test(x.kunci); }), NS);
var c0 = bnCocok(KINI, 'bu sari', '', [], {});
ok('BN: belum ada angka & belum ada pilihan → kosong, tidak menolak', c0.jenis === 'kosong' && !c0.tolak && c0.total === 650000 && c0.kena.length === 0, c0);
var c1 = bnCocok(KINI, 'bu sari', '150000', [], {});
ok('BN: pas dengan TEPAT satu nota → nota itu ditunjuk sendiri (bukan tertua dulu)', c1.jenis === 'satu' && J(c1.tuju) === J([kA3]) && c1.pas && c1.kena.length === 1 && c1.kena[0].kunci === kA3 && c1.kena[0].sisaBaru === 0 && c1.sisaBaru === 500000 && c1.sisaNota.length === 2, c1);
var c2 = bnCocok(KINI, 'bu sari', '650000', [], {});
ok('BN: pas dengan semua bon → semua, sisa 0', c2.jenis === 'semua' && c2.tuju.length === 0 && c2.pas && c2.sisaBaru === 0 && c2.sisaNota.length === 0, c2);
var c3 = bnCocok(KINI, 'bu sari', '100000', [], {});
ok('BN: tidak pas dengan satu nota pun → tertua dulu, dan kalimatnya mengatakan itu', c3.jenis === 'tertua' && !c3.tolak && c3.kena.length === 1 && c3.kena[0].kunci === kA1 && c3.kena[0].sisaBaru === 200000 && !c3.pas && /tertua/i.test(c3.teks), c3);
var c4 = bnCocok(KINI, 'bu sari', '200000', [kA2], {}), c4b = bnCocok(KINI, 'bu sari', '250000', [kA2], {}), c4c = bnCocok(KINI, 'bu sari', '50000', [kA2], {}), c4d = bnCocok(KINI, 'bu sari', '', [kA2], {});
ok('BN: pilihan kasir menang — pas dengan nota pilihan', c4.jenis === 'pilih' && c4.pas && !c4.tolak && c4.kena.length === 1 && c4.kena[0].kunci === kA2 && c4.sisaBaru === 450000, c4);
ok('BN: lebih dari sisa nota pilihan DITOLAK (uang tidak pindah diam-diam ke nota lain)', c4b.tolak === true && /Lebih Rp\s?50\.000/.test(c4b.teks) && c4b.kena.length === 0 && c4b.sisaBaru === 650000, c4b);
ok('BN: cicilan untuk nota pilihan — nota itu belum lunas', c4c.jenis === 'pilih' && !c4c.tolak && !c4c.pas && c4c.kena[0].sisaBaru === 150000 && /Cicilan/.test(c4c.teks), c4c);
ok('BN: nota dipilih, angka belum diketik → menyebut sisa nota pilihan, tidak menolak', !c4d.tolak && c4d.sisaPilih === 200000 && /200\.000/.test(c4d.teks), c4d);
var c5 = bnCocok(KINI, 'pak dua', '100000', [], {});
ok('BN: pas dengan DUA nota → tidak menebak: tertua dulu + minta diketuk', c5.jenis === 'tertua' && c5.tuju.length === 0 && /Pas dengan 2 nota/.test(c5.teks) && c5.kena.length === 1 && c5.kena[0].tanggal === '2026-12-02', c5);
var c6 = bnCocok(KINI, 'bu sari', '700000', [], {});
ok('BN: melebihi semua bon → ditolak', c6.tolak === true && /melebihi/.test(c6.teks), c6);
ok('BN: pilihan yang bukan nota orang itu dibuang', bnCocok(KINI, 'bu sari', '150000', ['n:b1', 'ngawur'], {}).jenis === 'satu');
ok('BN: orang tanpa bon terbuka → kosong', bnCocok(KINI, 'bu lunas', '1000', [], {}).jenis === 'kosong' && bnCocok(KINI, 'tidak ada', '1000', [], {}).jenis === 'kosong');
// uang diterima kemarin lusa (14 Des): nota d1 lahir 15 Des — belum ada waktu itu
var NB = bnNotaOrang(KINI, 'pak baru'); var kD0 = NB[0].kunci, kD1 = NB[1].kunci;
var s1 = bnCocok(KINI, 'pak baru', '400000', [kD1], { diterima: '2026-12-14' }), s2 = bnCocok(KINI, 'pak baru', '650000', [], { diterima: '2026-12-14' }), s3 = bnCocok(KINI, 'pak baru', '250000', [], { diterima: '2026-12-14' }), s4 = bnCocok(KINI, 'pak baru', '400000', [kD1], { diterima: '2026-12-15' });
ok('BN susulan: nota yang lahir SESUDAH hari uang diterima tidak bisa dipilih', s1.tolak === true && /lahir sesudah/.test(s1.teks), s1);
ok('BN susulan: jumlah melebihi bon yang sudah ada hari itu → ditolak', s2.tolak === true && /250\.000/.test(s2.teks), s2);
ok('BN susulan: jumlah dalam batas → hanya menutup nota yang sudah ada hari itu', !s3.tolak && s3.kena.length === 1 && s3.kena[0].kunci === kD0 && s3.kena[0].sisaBaru === 0, s3);
ok('BN susulan: nota yang lahir di hari uang diterima boleh', !s4.tolak && s4.pas, s4);
ok('BN: rekap struk sisa bon = sisa + nota terbuka', (function () { var r = bnRekap(KINI, 'bu sari'); return r && r.sisa === 650000 && r.nota.length === 3 && r.nota[0].sisa === 300000 && bnRekap(KINI, 'tidak ada') === null; })());
ok('BN: tanggal pendek di kertas (hari + tanggal + bulan)', /^(Min|Sen|Sel|Rab|Kam|Jum|Sab) 13 Des$/.test(bnHariTgl('2026-12-13', '2026')), bnHariTgl('2026-12-13', '2026'));

// ==================== SB · SIMPAN PEMBAYARAN ====================
var r1 = susunBayarBon(KINI, 'bu sari', '150000', 'Tunai', '', '', W, [], { untukNota: [kA3] }); var d1 = r1.dokumen && r1.dokumen[0].data;
ok('SB: dokumen pembayaran menunjuk nota (untukNota), hari ini, jam sekarang, bukan susulan', !r1.tolak && r1.dokumen.length === 1 && r1.dokumen[0].koleksi === 'piutangMutasi' && d1.tipe === 'bayar' && d1.nominal === 150000 && d1.tanggal === '2026-12-16' && d1.jam === '10:00' && d1.caraBayar === 'Tunai' && J(d1.untukNota) === J([kA3]) && d1.susulan === undefined && d1.dicatatTanggal === undefined, r1);
ok('SB: bukti = bahan struk (sebelum, sesudah, nota yang kena, nota yang tersisa)', r1.bukti && r1.bukti.nominal === 150000 && r1.bukti.sisaSebelum === 650000 && r1.bukti.sisaBaru === 500000 && r1.bukti.kena.length === 1 && r1.bukti.kena[0].sisaBaru === 0 && r1.bukti.sisaNota.length === 2 && r1.bukti.susulan === false && r1.bukti.cara === 'Tunai', r1.bukti);
terapkanKeCache(r1.dokumen);
var tunjuk = perNota('bu sari'), totalTunjuk = sisa('bu sari');
ok('SB: sesudah dicatat — nota yang ditunjuk LUNAS, dua lainnya utuh', J(tunjuk) === J([['2026-11-20', 300000], ['2026-12-01', 200000]]) && totalTunjuk === 500000, [tunjuk, totalTunjuk]);
var kembar = susunBayarBon(KINI, 'bu sari', '150000', 'Tunai', '', '', W, [], {}), kembarYa = susunBayarBon(KINI, 'bu sari', '150000', 'Tunai', '', '', W, [], { yakinKembar: true });
ok('SB kembar: orang, hari & jumlah yang sama sudah tercatat → ditanya dulu (tidak tersimpan)', !!kembar.tolak && kembar.perluYakin === true && kembar.kembar === true && !kembar.dokumen && /SUDAH tercatat/.test(kembar.tolak), kembar);
ok('SB kembar: ketukan kedua (yakin) → tersimpan', !kembarYa.tolak && kembarYa.dokumen.length === 1, kembarYa.tolak);
ok('SB kembar: uang yang terikat ke nota / pesanan / surat jalannya sendiri (dibayar saat beli, uang muka, bayar di tempat) BUKAN kembaran', (function () {
  pasok('piutangMutasi', KOTAK.piutangMutasi.concat([{ id: 301, tipe: 'bayar', namaPelanggan: 'Pak Dua', nominal: 100000, tanggal: '2026-12-16', jam: '08:00', caraBayar: 'Tunai', untukSJ: 'SJ-1' },
    { id: 302, tipe: 'bayar', namaPelanggan: 'Pak Dua', nominal: 100000, tanggal: '2026-12-16', jam: '08:10', caraBayar: 'Tunai', notaTrxId: 'zz' }, { id: 303, tipe: 'bayar', namaPelanggan: 'Pak Dua', nominal: -100000, tanggal: '2026-12-16', jam: '08:20', caraBayar: 'Tunai', untukPesanan: 'P1' }]));
  var x = susunBayarBon(KINI, 'pak dua', '100000', 'Tunai', '', '', W, [], {}); var k = bnKembar('pak dua', '2026-12-16', 100000).length;
  pasok('piutangMutasi', JSON.parse(J(KOTAK.piutangMutasi)).concat([{ id: 304, tipe: 'bayar', namaPelanggan: 'Pak Dua', nominal: 100000, tanggal: '2026-12-16', jam: '08:30', caraBayar: 'Tunai', bersamaNota: 'T9' }]));
  var y = susunBayarBon(KINI, 'pak dua', '100000', 'Tunai', '', '', W, [], {}); pasok('piutangMutasi', JSON.parse(J(KOTAK.piutangMutasi)));
  return !x.tolak && k === 0 && y.kembar === true; })());
ok('SB kembar: jumlah lain di hari yang sama tidak ditanya', !susunBayarBon(KINI, 'bu sari', '100000', 'Tunai', '', '', W, [], {}).tolak);
segar();
var r2 = susunBayarBon(KINI, 'bu sari', '150000', 'Tunai', '', '', W, [], {}); terapkanKeCache(r2.dokumen);
ok('SB: pembayaran TANPA tunjuk (cara lama) → tertua dulu; TOTAL sama dengan yang menunjuk nota (mesin tidak berubah)', r2.dokumen[0].data.untukNota === undefined && J(perNota('bu sari')) === J([['2026-11-20', 150000], ['2026-12-01', 200000], ['2026-12-10', 150000]]) && sisa('bu sari') === totalTunjuk, [perNota('bu sari'), sisa('bu sari')]);
segar();
ok('SB: nol / melebihi sisa bon / nama tidak dikenal ditolak', !!susunBayarBon(KINI, 'bu sari', '0', 'Tunai', '', '', W, [], {}).tolak && /melebihi sisa/.test(susunBayarBon(KINI, 'bu sari', '650001', 'Tunai', '', '', W, [], {}).tolak) && !!susunBayarBon(KINI, 'tidak ada', '1000', 'Tunai', '', '', W, [], {}).tolak);
ok('SB: lebih dari nota pilihan ditolak; nota yang bukan miliknya ditolak; faktur + nota sekaligus ditolak', /Lebih/.test(susunBayarBon(KINI, 'bu sari', '250000', 'Tunai', '', '', W, [], { untukNota: [kA2] }).tolak || '') && /tidak terbuka/.test(susunBayarBon(KINI, 'bu sari', '100000', 'Tunai', '', '', W, [], { untukNota: ['n:b1'] }).tolak || '') && /jangan keduanya/.test(susunBayarBon(KINI, 'bu sari', '100000', 'Tunai', '', '', W, ['F-1'], { untukNota: [kA2] }).tolak || ''));
ok('SB: cara bayar selain Tunai / QRIS / Transfer jatuh ke Tunai; Transfer & QRIS dijaga', susunBayarBon(KINI, 'bu sari', '1000', 'Ngawur', '', '', W, [], {}).dokumen[0].data.caraBayar === 'Tunai' && susunBayarBon(KINI, 'bu sari', '1000', 'Transfer', '', '', W, [], {}).dokumen[0].data.caraBayar === 'Transfer' && susunBayarBon(KINI, 'bu sari', '1000', 'QRIS', '', '', W, [], {}).bukti.cara === 'QRIS');
var bw = susunBayarBon(KINI, 'bu sari', '1000', 'Tunai', 'titip', 'Pak Anak', W, [], {}), bw2 = susunBayarBon(KINI, 'bu sari', '1000', 'Tunai', '', 'bu sari', W, [], {});
ok('SB: dibawa orang lain dicatat; dibawa orangnya sendiri tidak', bw.dokumen[0].data.dibawaOleh === 'Pak Anak' && bw.bukti.dibawaOleh === 'Pak Anak' && bw.dokumen[0].data.catatan === 'titip' && bw2.dokumen[0].data.dibawaOleh === undefined);
// ---- catatan susulan ----
var u1 = susunBayarBon(KINI, 'bu sari', '300000', 'Tunai', '', '', W, [], { diterima: '2026-12-15', staf: true, untukNota: [kA1] }); var du = u1.dokumen && u1.dokumen[0].data;
ok('SB susulan: uang diterima kemarin → tanggal = kemarin (kas hari itu), jam KOSONG, bertanda susulan + kapan dicatat', !u1.tolak && du.tanggal === '2026-12-15' && du.jam === '' && du.susulan === true && du.dicatatTanggal === '2026-12-16' && du.dicatatJam === '10:00' && u1.bukti.susulan === true && u1.bukti.tanggal === '2026-12-15' && /SUSULAN/.test(u1.patch.kabar), u1);
ok('SB susulan: karyawan lewat batas (bawaan 1 hari) ditolak; owner tidak dibatasi', /paling lama 1 hari/.test(susunBayarBon(KINI, 'bu sari', '300000', 'Tunai', '', '', W, [], { diterima: '2026-12-13', staf: true }).tolak || '') && !susunBayarBon(KINI, 'bu sari', '300000', 'Tunai', '', '', W, [], { diterima: '2026-12-13' }).tolak);
ok('SB susulan: tanggal sesudah hari ini & tanggal rusak ditolak', /sesudah hari ini/.test(susunBayarBon(KINI, 'bu sari', '1000', 'Tunai', '', '', W, [], { diterima: '2026-12-17' }).tolak || '') && /tidak terbaca/.test(susunBayarBon(KINI, 'bu sari', '1000', 'Tunai', '', '', W, [], { diterima: '16/12/2026' }).tolak || ''));
ok('SB susulan: uang kemarin tidak menutup nota yang lahir hari ini-kemarin sesudahnya', /lahir sesudah/.test(susunBayarBon(KINI, 'pak baru', '400000', 'Tunai', '', '', W, [], { diterima: '2026-12-14', untukNota: [kD1] }).tolak || ''));
ok('SB susulan: penjaga kembar melihat tanggal uang diterima', (function () { terapkanKeCache(u1.dokumen); var k = susunBayarBon(KINI, 'bu sari', '300000', 'Tunai', '', '', W, [], { diterima: '2026-12-15' }); var lain = susunBayarBon(KINI, 'bu sari', '300000', 'Tunai', '', '', W, [], {}); segar(); return k.kembar === true && !lain.tolak; })());

// ==================== SK · BON LAMA DIBAYAR SEKALIAN DENGAN NOTA (layar Jual) ====================
var TG = function (cara, perlu, uang) { return { cara: cara, perlu: perlu, uang: uang || 0 }; };
var k0 = bnSekalian(KINI, 'Bu Lunas', null, TG('Tunai', 100000)), k00 = bnSekalian(KINI, '', null, TG('Tunai', 100000));
ok('SK: pembeli tanpa bon terbuka / tanpa nama → kotaknya tidak ada', k0.ada === false && k0.bayar === 0 && k00.ada === false, k0);
var k1 = bnSekalian(KINI, 'Bu Sari', null, TG('Tunai', 180000));
ok('SK: bon terbuka, belum ada yang diketuk & tidak ada nota kurang bayar → tidak membayar apa-apa (TERIMA = belanja)', k1.ada && k1.nota.length === 3 && k1.pilih.length === 0 && k1.bayar === 0 && k1.terima === 180000 && !k1.tolak && k1.total === 650000 && k1.otomatis === false, k1);
var kR = bnSekalian(KINI, 'Bu Receh', null, TG('Tunai', 180000));
ok('SK receh: nota kurang bayar (sisa ≤ batas owner Rp20.000) TERPILIH SENDIRI; nota utuh tidak', kR.otomatis === true && kR.batas === 20000 && J(kR.pilih) === J(['n:e1']) && kR.bayar === 15000 && kR.terima === 195000 && kR.sisaBaru === 200000 && kR.nota.filter(function (x) { return x.receh; }).length === 1 && !kR.tolak, kR);
var kR2 = bnSekalian(KINI, 'Bu Receh', { untuk: 'bu receh', nota: [], nominal: '', sentuh: true }, TG('Tunai', 180000));
ok('SK receh: kasir melepasnya → tidak ikut dibayar', kR2.pilih.length === 0 && kR2.bayar === 0 && kR2.terima === 180000 && kR2.otomatis === false, kR2);
ok('SK: pilihan yang tersimpan untuk ORANG LAIN tidak dipakai', (function () { var x = bnSekalian(KINI, 'Bu Sari', { untuk: 'bu receh', nota: [kA2], nominal: '', sentuh: true }, TG('Tunai', 180000)); return x.pilih.length === 0 && x.bayar === 0; })());
var IS = function (nota, nominal) { return { untuk: 'bu sari', nota: nota, nominal: nominal || '', sentuh: true }; };
var k2 = bnSekalian(KINI, 'Bu Sari', IS([kA2]), TG('Tunai', 180000));
ok('SK tunai: nota diketuk, angka kosong → persis nota itu; TERIMA = belanja + bon lama; tanpa uang diterima = pas', k2.bayar === 200000 && k2.sisaPilih === 200000 && k2.belanja === 180000 && k2.terima === 380000 && k2.caraBon === 'Tunai' && k2.kembalian === 0 && k2.uangNota === 0 && k2.sisaBaru === 450000 && !k2.tolak, k2);
var k3 = bnSekalian(KINI, 'Bu Sari', IS([kA2]), TG('Tunai', 180000, 400000));
ok('SK tunai: uang diterima Rp400.000 → kembalian Rp20.000; uang yang diteruskan ke nota = Rp200.000 (bagian belanjanya, kembalian sama)', k3.kembalian === 20000 && k3.uangNota === 200000 && k3.uangNota - k3.belanja === k3.kembalian && !k3.tolak, k3);
var k4 = bnSekalian(KINI, 'Bu Sari', IS([kA2]), TG('Tunai', 180000, 300000));
ok('SK tunai: uang diterima kurang dari belanja + bon lama → DITOLAK (belanja tidak diam-diam jadi bon baru)', /kurang Rp\s?80\.000/.test(k4.tolak) && /kurangi bon lama/.test(k4.tolak), k4);
ok('SK: cicilan (angka diketik < nota) boleh; lebih dari nota yang diketuk ditolak; nol ditolak', (function () { var a = bnSekalian(KINI, 'Bu Sari', IS([kA2], '50000'), TG('Tunai', 180000)), b = bnSekalian(KINI, 'Bu Sari', IS([kA2], '250000'), TG('Tunai', 180000)), c = bnSekalian(KINI, 'Bu Sari', IS([kA2], '0'), TG('Tunai', 180000));
  return a.bayar === 50000 && a.terima === 230000 && !a.tolak && /lebih dari nota/.test(b.tolak) && /Ketik jumlah/.test(c.tolak); })());
var k5 = bnSekalian(KINI, 'Bu Sari', IS([kA1, kA3]), TG('Kredit', 180000));
ok('SK nota BON: belanja tidak dibayar sekarang → TERIMA = bon lama saja, tunai', k5.belanja === 0 && k5.bayar === 450000 && k5.terima === 450000 && k5.caraBon === 'Tunai' && k5.uang === 0 && !k5.tolak, k5);
ok('SK QRIS / Transfer: bon lama ikut cara bayar notanya', bnSekalian(KINI, 'Bu Sari', IS([kA2]), TG('QRIS', 180000)).caraBon === 'QRIS' && bnSekalian(KINI, 'Bu Sari', IS([kA2]), TG('Transfer', 180000)).caraBon === 'Transfer' && bnSekalian(KINI, 'Bu Sari', IS([kA2]), TG('QRIS', 180000)).terima === 380000);
ok('SK: nota yang bukan miliknya / sudah lunas dibuang dari pilihan', bnSekalian(KINI, 'Bu Sari', IS(['n:b1', 'ngawur']), TG('Tunai', 180000)).bayar === 0);
var sk1 = susunBayarSekalian(KINI, 'Bu Sari', IS([kA2]), TG('Tunai', 180000, 400000), W, 'TRX-9'); var dk = sk1.dokumen && sk1.dokumen[0] && sk1.dokumen[0].data;
ok('SK simpan: SATU catatan bayar bon — menunjuk nota, bertaut ke nota barunya (bersamaNota), hari ini, bukan pelunasan nota itu (tanpa notaTrxId)', !sk1.tolak && sk1.dokumen.length === 1 && sk1.dokumen[0].koleksi === 'piutangMutasi' && dk.tipe === 'bayar' && dk.nominal === 200000 && J(dk.untukNota) === J([kA2]) && dk.bersamaNota === 'TRX-9' && dk.notaTrxId === undefined && dk.tanggal === '2026-12-16' && dk.caraBayar === 'Tunai' && dk.susulan === undefined && sk1.bayar === 200000 && sk1.sisaBaru === 450000 && /bon lama dibayar Rp\s?200\.000/.test(sk1.ringkas), sk1);
ok('SK simpan: sesudah masuk buku → nota yang diketuk lunas, lainnya utuh', (function () { terapkanKeCache(sk1.dokumen); var p = perNota('bu sari'), t = sisa('bu sari'); segar(); return J(p) === J([['2026-11-20', 300000], ['2026-12-10', 150000]]) && t === 450000; })());
ok('SK simpan: tidak ada yang dibayar → tidak ada dokumen; ditolak → tidak ada dokumen', susunBayarSekalian(KINI, 'Bu Sari', null, TG('Tunai', 180000), W, 'T').dokumen.length === 0 && !susunBayarSekalian(KINI, 'Bu Lunas', null, TG('Tunai', 1), W, 'T').tolak && !!susunBayarSekalian(KINI, 'Bu Sari', IS([kA2]), TG('Tunai', 180000, 300000), W, 'T').tolak && !susunBayarSekalian(KINI, 'Bu Sari', IS([kA2]), TG('Tunai', 180000, 300000), W, 'T').dokumen);
ok('SK simpan: pembayaran yang sama persis hari ini tidak menghalangi (menunjuk nota, bukan penjaga kembar)', (function () { terapkanKeCache(susunBayarBon(KINI, 'bu sari', '50000', 'Tunai', '', '', W, [], {}).dokumen); var x = susunBayarSekalian(KINI, 'Bu Sari', IS([kA2], '50000'), TG('Tunai', 180000), W, 'T2'); segar(); return !x.tolak && x.dokumen.length === 1; })());
ok('SK setelan: batas kurang bayar 0 = mati (tidak ada yang terpilih sendiri)', (function () { terapkanKeCache(susunAturPelanggan({ bonRecehBatas: '0' }, W).dokumen); var x = bnSekalian(KINI, 'Bu Receh', null, TG('Tunai', 180000)); segar(); return x.pilih.length === 0 && x.otomatis === false && x.bayar === 0; })());
// ---- struk nota ----
var baca = function (trx) { var n = notaDariBaris(KOTAK.penjualan.filter(function (p) { return p.trxId === trx; })); var S0 = susunStruk(n, stAtur(), { kini: '2026-12-16' }); return S0.garis.map(function (x) { return (x.kiri || '') + '|' + (x.kanan || ''); }); };
var g1 = baca('N1'), g2 = baca('N2'), g3 = baca('N3');
ok('SK struk tunai: Bayar bon lama, TERIMA = belanja + bon lama, uang diterima = seluruh uang di meja, kembalian, sisa bon', g1.some(function (x) { return /^Bayar bon lama\|Rp\s?200\.000$/.test(x); }) && g1.some(function (x) { return /^TERIMA\|Rp\s?380\.000$/.test(x); }) && g1.some(function (x) { return /^Uang diterima\|Rp\s?400\.000$/.test(x); }) && g1.some(function (x) { return /^Kembali\|Rp\s?20\.000$/.test(x); }) && g1.some(function (x) { return /^Sisa bon Bu Struk\|Rp\s?290\.000$/.test(x); }), g1);
ok('SK struk bon: Bayar bon lama tercetak di atas Sisa bon (tanpa TERIMA belanja)', (function () { var a = -1, b = -1; g2.forEach(function (x, i) { if (/^Bayar bon lama\|Rp\s?100\.000$/.test(x)) a = i; if (/^Sisa bon Bu Struk\|/.test(x)) b = i; }); return a >= 0 && b > a && !g2.some(function (x) { return /^TERIMA\|/.test(x); }); })(), g2);
ok('SK struk: nota tanpa bon lama tetap seperti dulu (tanpa baris bon lama / TERIMA / sisa bon; uang diterima apa adanya)', !g3.some(function (x) { return /bon lama|^TERIMA|^Sisa bon/.test(x); }) && g3.some(function (x) { return /^Uang diterima\|Rp\s?100\.000$/.test(x); }) && stBonLama({ trxId: 'N3' }) === null && stBonLama({ trxId: '' }) === null && stBonLama({ trxId: 'N1' }).nominal === 200000, g3);
// ---- penjaga kiriman: bon lama lewat nota tetap tindakan terima bon ----
var JD = { koleksi: 'penjualan', data: { id: 1, caraBayar: 'Tunai', hargaTotal: 1000 }, ada: false };
ok('SK hak: kiriman nota + bon lama (bersamaNota) = jual tunai + TERIMA BON; pelunasan nota itu sendiri (notaTrxId) bukan terima bon', J(tindakanKiriman([JD, { koleksi: 'piutangMutasi', data: { tipe: 'bayar', bersamaNota: 'X' }, ada: false }]).sort()) === J(['jualTunai', 'terimaBon']) && J(tindakanKiriman([JD, { koleksi: 'piutangMutasi', data: { tipe: 'bayar', notaTrxId: 'X' }, ada: false }])) === J(['jualTunai']) && J(tindakanKiriman([JD])) === J(['jualTunai']) && J(tindakanKiriman([{ koleksi: 'piutangMutasi', data: { tipe: 'bayar' }, ada: false }])) === J(['terimaBon']), tindakanKiriman([JD, { koleksi: 'piutangMutasi', data: { tipe: 'bayar', bersamaNota: 'X' }, ada: false }]));

// ==================== PL · SETELAN OWNER ====================
var A0 = aturPelanggan();
ok('PL: bawaan — karyawan mundur 1 hari (kemarin), kurang bayar receh Rp20.000', A0.bonMundurStaf === 1 && A0.bonRecehBatas === 20000 && J(PL_MUNDUR_SAH) === J([0, 1, 3, 7]) && J(BN_MUNDUR_PILIHAN.map(function (x) { return x[0]; })) === J(PL_MUNDUR_SAH), A0);
ok('PL: angka di luar pilihan ditolak (mundur 2 hari, receh minus / pecahan / di atas batas)', !!susunAturPelanggan({ bonMundurStaf: '2' }, W).tolak && !!susunAturPelanggan({ bonRecehBatas: '-1' }, W).tolak && !!susunAturPelanggan({ bonRecehBatas: String(PL_RECEH_MAKS + 1) }, W).tolak);
// owner 25 Des 2026: bukti bayar bon keluar sendiri / tidak
(function () {
  var S0 = stAtur(); ok('BO: tanpa setelan → bukti keluar sendiri (seperti dulu)', buktiOto() === true);
  var isi = JSON.parse(JSON.stringify(S0)); isi.kop.nama = 'Toko Contoh'; isi.kertas = 80; isi.oto = { cetak: 'tunai', wa: 'bon' }; isi.perOrang = { 'bu suti': 'wa' };
  terapkanKeCache(susunAturStruk(isi, W).dokumen); ok('BO: setelan lama tanpa pilihan ini tetap keluar sendiri', buktiOto() === true);
  var M = susunBuktiOto('tidak', W); terapkanKeCache(M.dokumen); var A = stAtur();
  ok('BO: dimatikan → tersimpan, setelan struk lain tidak berubah', buktiOto() === false && M.dokumen.length === 1 && A.kop.nama === 'Toko Contoh' && A.kertas === 80 && A.oto.cetak === 'tunai' && A.oto.wa === 'bon' && A.perOrang['bu suti'] === 'wa', A);
  terapkanKeCache(susunAturStruk(isi, W).dokumen); ok('BO: simpan setelan struk tanpa menyebutnya tidak menyalakannya lagi', buktiOto() === false);
  terapkanKeCache(susunBuktiOto('ya', W).dokumen); ok('BO: dinyalakan lagi', buktiOto() === true);
  ok('BO: pilihan asing ditolak', !!susunBuktiOto('kadang', W).tolak);
  terapkanKeCache([{ koleksi: 'aturanToko', hapus: 'struk' }]);
})();
var SA = susunAturPelanggan({ bonMundurStaf: '0', bonRecehBatas: '5000' }, W);
ok('PL: disimpan owner → berlaku', !SA.tolak && (terapkanKeCache(SA.dokumen), aturPelanggan().bonMundurStaf === 0 && aturPelanggan().bonRecehBatas === 5000), SA.tolak);
ok('PL: mundur 0 = karyawan hanya hari ini; owner tetap bebas', /hanya mencatat uang yang diterima hari ini/.test(susunBayarBon(KINI, 'bu sari', '1000', 'Tunai', '', '', W, [], { diterima: '2026-12-15', staf: true }).tolak || '') && !susunBayarBon(KINI, 'bu sari', '1000', 'Tunai', '', '', W, [], { diterima: '2026-12-15' }).tolak);
var SA7 = susunAturPelanggan({ bonMundurStaf: '7' }, W); terapkanKeCache(SA7.dokumen);
ok('PL: mundur 7 hari → karyawan boleh sampai 7 hari, hari ke-8 ditolak', !susunBayarBon(KINI, 'bu sari', '1000', 'Tunai', '', '', W, [], { diterima: '2026-12-09', staf: true }).tolak && /paling lama 7 hari/.test(susunBayarBon(KINI, 'bu sari', '1000', 'Tunai', '', '', W, [], { diterima: '2026-12-08', staf: true }).tolak || ''));
segar();

// ==================== BKT · KERTAS ====================
var ATUR = { kop: { nama: 'TOKO CONTOH', alamat: 'Jl. Contoh 1', telp: '' }, kaki: 'Terima kasih', sertakan: {} };
var G = bktGaris(r1.bukti, ATUR, { penerima: 'UJI B', qr: true }); var T = G.map(function (x) { return x.garis ? '---' : x.kiri + '|' + x.kanan; });
ok('BKT: kop, judul, nama, yang dibayar, sisa bon TEBAL, nota belum lunas, penerima', G[0].kiri === 'TOKO CONTOH' && G[0].tebal && G[0].tengah && T.some(function (x) { return /BUKTI BAYAR BON/.test(x); }) && T.some(function (x) { return /Bu Sari/.test(x); }) && T.some(function (x) { return /^DIBAYAR TUNAI\|Rp\s?150\.000$/.test(x); })
  && G.some(function (x) { return x.kiri === 'SISA BON' && /500\.000/.test(x.kanan) && x.tebal; }) && T.some(function (x) { return /Nota yang belum lunas/.test(x); }) && T.some(function (x) { return /^Diterima oleh\|UJI B$/.test(x); }), T);
ok('BKT: baris QR = baris TERAKHIR, hanya bila struknya ber-QR', /Scan QR/.test(G[G.length - 1].kiri) && !bktGaris(r1.bukti, ATUR, { penerima: 'UJI B' }).some(function (x) { return /Scan QR/.test(x.kiri || ''); }));
var GL = bktGaris(susunBayarBon(KINI, 'bu sari', '650000', 'Transfer', '', '', W, [], {}).bukti, ATUR, {});
ok('BKT: lunas → LUNAS, tanpa daftar nota belum lunas; cara bayar disebut', GL.some(function (x) { return /^LUNAS/.test(x.kiri || ''); }) && !GL.some(function (x) { return x.kiri === 'SISA BON'; }) && !GL.some(function (x) { return /belum lunas/.test(x.kiri || ''); }) && GL.some(function (x) { return x.kiri === 'DIBAYAR TRANSFER'; }), GL);
var GS = bktGaris(u1.bukti, ATUR, {}).map(function (x) { return (x.kiri || '') + '|' + (x.kanan || ''); }).join('\n');
ok('BKT susulan: DUA tanggal di kertas — hari uang diterima & hari dicatat', /15 Des/.test(GS) && /16 Des/.test(GS) && /dicatat/i.test(GS), GS);
var R6 = bnRekap(KINI, 'bu sari'); var GR = bktGarisSisa(R6, ATUR, W, { qr: true }); var TR = GR.map(function (x) { return (x.kiri || '') + '|' + (x.kanan || ''); });
ok('BKT sisa bon: total TEBAL + tiap nota terbuka + baris QR terakhir', GR.some(function (x) { return x.kiri === 'SISA BON' && /650\.000/.test(x.kanan) && x.tebal; }) && TR.filter(function (x) { return /\|Rp\s?(300|200|150)\.000$/.test(x); }).length === 3 && /Scan QR/.test(GR[GR.length - 1].kiri), TR);
var banyak = { kunci: 'x', nama: 'Bu Banyak', sisa: 80000, nota: [1, 2, 3, 4, 5, 6, 7, 8].map(function (i) { return { kunci: 'n:' + i, tanggal: '2026-12-0' + i, sisa: 10000 }; }) };
ok('BKT sisa bon: lebih dari ' + BKT_NOTA_MAKS + ' nota → sisanya diringkas satu baris (kertas tetap pendek), jumlahnya tetap menutup', (function () { var g = bktGarisSisa(banyak, ATUR, W, {}); var b = g.filter(function (x) { return /nota lain/.test(x.kiri || ''); }); return b.length === 1 && /\+ 2 nota lain/.test(b[0].kiri) && /20\.000/.test(b[0].kanan); })());
var TX = bktTeks(G, 32).split('\n');
ok('BKT: teks polos tidak melewati lebar kertas 32 huruf — baris panjang dipatah di spasi, tidak ada kata yang hilang', TX.length > G.length && TX.every(function (x) { return x.length <= 32; }) && TX.join(' ').replace(/\s+/g, ' ').indexOf('Scan QR di bawah: rincian & riwayat bon') >= 0, TX.filter(function (x) { return x.length > 32; }));
var PW = bktPesanWa(r1.bukti, 'https://contoh.test/baru/bon.html#k=KodeContohDuaPuluhDua22');
ok('BKT: pesan WhatsApp — nama, jumlah, sisa, tautan', /Bu Sari/.test(PW) && /150\.000/.test(PW) && /500\.000/.test(PW) && PW.indexOf('https://contoh.test/baru/bon.html#k=KodeContohDuaPuluhDua22') >= 0 && !/undefined|NaN/.test(PW), PW);

// ==================== BP · TAUTAN CEK BON LAHIR SENDIRI ====================
var S1 = bpSusunSegar('Bu Sari', KINI, W, urutan([1, 2, 3, 4, 5]));
ok('BP: belum punya tautan → dibuat (kode 22 huruf = id dokumen, ringkasan + riwayat)', S1.baru === true && /^[A-Za-z0-9]{22}$/.test(S1.kode) && S1.dokumen.length === 1 && S1.dokumen[0].koleksi === 'bonPublik' && S1.dokumen[0].data.id === S1.kode && S1.dokumen[0].data.sisa === 650000 && Array.isArray(S1.dokumen[0].data.riwayat) && S1.dokumen[0].data.diperbarui === W.kini, S1);
ok('BP: dokumen tautan baru lolos penjaga kiriman rules v31 (cekBonSah)', cekBonSah(S1.dokumen[0].data) === true && J(Object.keys(S1.dokumen[0].data).sort()) === J(CEK_BON_KOLOM.slice().sort()), Object.keys(S1.dokumen[0].data));
terapkanKeCache(S1.dokumen);
var S2 = bpSusunSegar('Bu Sari', KINI, W, urutan([9, 9, 9]));
ok('BP: sudah punya & tidak berubah → kode yang SAMA, tidak ditulis ulang', S2.kode === S1.kode && S2.baru === false && S2.dokumen.length === 0, S2);
terapkanKeCache(susunBayarBon(KINI, 'bu sari', '150000', 'Tunai', '', '', W, [], { untukNota: [kA3] }).dokumen);
var S3 = bpSusunSegar('Bu Sari', KINI, W, urutan([9, 9, 9]));
ok('BP: sesudah bayar → dokumen yang sama diperbarui (sisa turun, nota lunas hilang, riwayat memuat pembayarannya)', S3.kode === S1.kode && S3.baru === false && S3.dokumen.length === 1 && S3.dokumen[0].data.id === S1.kode && S3.dokumen[0].data.sisa === 500000 && S3.dokumen[0].data.nota.length === 2 && S3.dokumen[0].data.riwayat.some(function (x) { return x.apa === 'bayar' && x.n === 150000; }) && cekBonSah(S3.dokumen[0].data), S3);
ok('BP: nama tanpa catatan bon → tidak dibuat', bpSusunSegar('Tidak Ada', KINI, W, urutan([1])).dokumen.length === 0 && bpSusunSegar('Tidak Ada', KINI, W, urutan([1])).kode === '');
var PB = bpPerluBuat(KINI, W, 15, urutan([7, 8, 9, 10, 11, 12, 13]));
ok('BP massal: hanya yang MASIH berutang & belum punya tautan (Bu Sari sudah punya, Bu Lunas lunas)', J(PB.map(function (x) { return x.data.kunci; }).sort()) === J(['bu receh', 'bu struk', 'pak baru', 'pak dua']) && PB.every(function (x) { return cekBonSah(x.data) && x.koleksi === 'bonPublik'; }) && PB[0].data.id !== PB[1].data.id, PB.map(function (x) { return x.data.kunci; }));
ok('BP massal: dibatasi per putaran', bpPerluBuat(KINI, W, 1, urutan([7, 8, 9, 10, 11])).length === 1 && bpPerluBuat(KINI, W, 15, urutan([7, 8, 9, 10, 11])).length === 4);
var DASAR = 'https://devamp-hl.github.io/Toko-Beras-M.IQBAL/baru/'; var q1 = bpQr(S1.kode, DASAR, '', 't:a1', 106), q0 = bpQr(S1.kode, DASAR, '', '', 106);
ok('BP QR: tautan halaman cek bon + kunci nota di ekor, muat di QR struk (≤ 106 huruf)', q1 === DASAR + 'bon.html#k=' + S1.kode + '&t:a1' && q1.length <= 106 && q0 === DASAR + 'bon.html#k=' + S1.kode, [q1, q1.length]);
ok('BP QR: ekor terlalu panjang → tautan tanpa ekor; tautan sendiri terlalu panjang → kosong (pemanggil jatuh ke QR WhatsApp); tanpa kode / alamat → kosong', bpQr(S1.kode, DASAR, '', 't:' + 'x'.repeat(40), 106) === q0 && bpQr(S1.kode, DASAR, '', 't:a1', 40) === '' && bpQr('', DASAR, '', '', 106) === '' && bpQr(S1.kode, '', '', '', 106) === '');
// ---- pemindai tablet ----
var U1 = tkUraiPindai(q1), U0 = tkUraiPindai(q0), UN = tkUraiPindai(TK_AWALAN_NOTA + 't:a1');
ok('TK: QR struk bon (tautan + kunci nota) → nota yang sama seperti QR lama, + kode cek bon', U1 && U1.jenis === 'nota' && U1.bon === S1.kode && J(U1.kunci) === J(UN.kunci), [U1, UN]);
ok('TK: QR bukti bayar / struk sisa bon (tautan tanpa kunci nota) → jenis bon + kodenya', U0 && U0.jenis === 'bon' && U0.kode === S1.kode, U0);
ok('TK: tautan proyek uji (&p=…) tetap dikenal; halaman lain / kode pendek bukan cek bon', tkUraiPindai(q0 + '&p=demo-uji').jenis === 'bon' && tkUraiPindai('https://contoh.test/lain.html#k=' + S1.kode).jenis !== 'bon' && tkUraiPindai(DASAR + 'bon.html#k=abc').jenis !== 'bon');
ok('TK: QR lama (MIQ:N:…) tetap dibaca seperti dulu', UN && UN.jenis === 'nota' && UN.bon === undefined);

// ==================== AK · PENJAGA KIRIMAN TABLET (rules v31) ====================
var AKUN = { jenis: 'aktif', peran: 'karyawan', uid: 'uid-uji-k', nama: 'UJI K' };
var HAK = { terimaBon: 'sendiri' };
var baru = S1.dokumen[0].data;
var pk = function (d, ada, lama) { return periksaKiriman(AKUN, [{ koleksi: 'bonPublik', data: d, ada: !!ada, lama: lama || null }], [], HAK, KINI); };
ok('AK: karyawan membuat ringkasan cek bon berbentuk sah → tidak ditahan', bisaBekerja(AKUN) && !pk(baru, false).tolak, pk(baru, false).tolak);
ok('AK: ringkasan membawa kolom lain / atribusi / sisa minus → ditahan di perangkat', !!pk(Object.assign({}, baru, { oleh: 'UJI K' }), false).tolak && !!pk(Object.assign({}, baru, { sisa: -1 }), false).tolak && !!pk(Object.assign({}, baru, { id: 'pendek' }), false).tolak);
ok('AK: memperbarui ringkasan orang yang sama boleh; kunci berganti ditahan', !pk(Object.assign({}, baru, { sisa: 1000 }), true, baru).tolak && !!pk(Object.assign({}, baru, { kunci: 'pak lain' }), true, baru).tolak);
ok('AK: karyawan menghapus ringkasan (cabut tautan) ditahan', !!periksaKiriman(AKUN, [], [{ koleksi: 'bonPublik', id: S1.kode }], HAK, KINI).tolak);
ok('AK: batas penyusun = batas penjaga = batas rules (nota 30, riwayat 12)', BP_NOTA_MAKS === CEK_BON_NOTA_MAKS && BP_RIWAYAT_MAKS === CEK_BON_RIWAYAT_MAKS && CEK_BON_NOTA_MAKS === 30 && CEK_BON_RIWAYAT_MAKS === 12);

print(J({ lulus: lulus, gagal: gagal }));
"""

STATIS = [
    # owner 17 Des 2026 (foto kertas): bukti bayar & sisa bon tercetak tanpa logo dan "Scan QR di bawah" tanpa QR — gaya polos kini berlogo & QR digambar di dalamnya
    ('Pelanggan: bukti bayar / sisa bon dicetak berlogo (setelan struk) dengan QR di DALAM gambar — printer maupun dialog cetak', 'pelanggan',
     ["const pakaiLogo = () => { const A = ST.stAtur(); return !(A.sertakan && A.sertakan.logo === false); };", "PR.cetakGaris(garis, { qr: qr || '', logoToko: pakaiLogo() })",
      "gambarStruk(garis, { kertas, logoToko: pakaiLogo(), qr: qr || '' })", "import { gambarStruk, siapkanHuruf } from '../inti/struk-kanvas.js';"]),
    ('struk-kanvas gaya polos: logo toko + QR digambar (bukan perintah QR printer) dan qrDiGambar dikatakan', 'kanvas',
     ["} else if (o.logoToko) { y += gambarLogoToko(ctx, titik / 2, y, Math.round(150 * U.k)) + U.jarak * 2; }",
      "if (qr.bit[b * qr.modul + kk]) ctx.fillRect(qrX + kk * qrT, y + b * qrT, qrT, qrT);", "const jadi = jadiBit(kanvas, ctx, titik, y); jadi.qrDiGambar = !!qrSisi; return jadi;"]),
    ('Obrolan owner: pilihan Pesan / Tugas / Tugas + wajib foto tidak boleh menciut di bawah daftar obrolan', 'kerangka', [".lo-wadah > .jalur { flex: none; flex-wrap: wrap; overflow: visible; }"]),
    ('Pelanggan: lembar bayar menunjuk nota + uang diterima kapan + dua ketukan kembar', 'pelanggan', ['data-aksi="bayarNota"', 'data-aksi="bayarTerima"', 'untukNota: fk.length ? [] : C.tuju', 'yakinKembar', 'CATAT PEMBAYARAN', 'YA, INI PEMBAYARAN LAIN']),
    ('Pelanggan: bukti keluar sendiri mengikuti setelan owner, saklarnya di lembar bayar (owner saja)', 'pelanggan', ["if (j === 'dialog' || k.susulan || !ST.buktiOto()) {", '${!staf ? h`<div class="ket" data-k="by-bukti-ket">', 'data-aksi="buktiOto"', "buktiOto: ({ v }) => { if (bukanOwner(akunKini())"]),
    ('Jual: Atur struk memuat saklar bukti bayar bon', 'jual', ["pil(a.oto.bukti === v, 'aturStrukOto', { jalur: 'bukti', v }, nm)"]),
    ('Pelanggan: bukti bayar & struk sisa bon bisa dicetak', 'pelanggan', ['data-k="bukti-bayar"', 'data-aksi="buktiCetak"', 'data-aksi="cetakSisaBon"', 'BKT.bktGaris(', 'BKT.bktGarisSisa(']),
    ('Pelanggan: "Terima bayar bon" — cari nama → lembar bayar', 'pelanggan', ['data-aksi="terimaBuka"', 'data-aksi="terimaPilih"', 'data-ketik="terimaKetik"', "if (isi && isi.terima && keluarga === 'bon' && !orang)"]),
    ('Pelanggan: pintu dari Jual tidak menutup lembar yang sudah terbuka', 'pelanggan', ["if (st().orangBon !== orang) AKSI.bukaOrangBon({ kunci: orang });", "if (st().lembarBon !== 'bayar') AKSI.lembarBon({ l: 'bayar' });"]),
    ('Pelanggan: setelan batas mundur & kurang bayar receh ada tempatnya', 'pelanggan', ['atur-bon-receh', 'atur-bon-mundur']),
    ('Jual: tombol Terima bayar bon + tautan di baris bon pembeli (hak terimaBon dijaga)', 'jual', ['data-aksi="terimaBayarBon"', 'data-aksi="bayarBonPembeli"', "terimaBayarBon: () => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon'); if (!tb.boleh) return", "bayarBonPembeli: () => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon'); if (!tb.boleh) return"]),
    ('Jual: struk BON bernama ber-QR halaman cek bon; selain itu QR WhatsApp', 'jual', ["if (!nota || nota.cara !== 'Kredit' || !nota.nama) return wa; const D = BP.bpUntuk(nota.nama); if (!D) return wa;", "BP.bpQr(D.id, dasarTautan(), opsi.proyekId ? opsi.proyekId() : '', k ? k.slice(TK.TK_AWALAN_NOTA.length) : '', TK.TK_QR_WA_MAKS) || wa;"]),
    ('Jual: scan bukti bayar / struk sisa bon → lembar bayar orangnya; kode tak dikenal dikatakan', 'jual', ["if (u.jenis === 'bon') return pindaiBon(u.kode);", "const D = BP.bpSemua().find((d) => String(d.id) === String(kode));", 'kodenya tidak dikenal perangkat ini', "opsi.bukaBayarBon(D.kunci, {});"]),
    ('Jual: scan struk bon meneruskan NOTA-nya ke lembar bayar', 'jual', ["nota: ['n:' + String(n.nota.grupNota || n.nota.trxId || n.nota.id)] });"]),
    ('Jual: kotak bon lama dibayar sekalian — satu kiriman dengan notanya, uang nota = uang diterima dikurangi bon lama, ditolak sebelum menulis', 'jual', ["${bl ? gambarBonLama(s, t, bl) : ''}", 'data-aksi="bonLamaNota"', 'data-ketik="bonLamaKetik"', "if (BL && BL.tolak) return set({ kabar: BL.tolak, kabarAwas: true });", "BL && BL.bayar > 0 ? { uang: BL.uangNota, batasDok: s0.batasDok > 0 ? Math.max(1, s0.batasDok - 1) : s0.batasDok } : {}", "r.dokumen = r.dokumen.concat(sb.dokumen);", "if (!s.pelanggan || s.tukar || s.karcis || !s.keranjang.length || !tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon').boleh) return null;", "set(B && B.bayar > 0 && !B.tolak ? { uang: B.terima } : L.uangPas(s));", "TETAP berlaku"]),
    ('Pelanggan: kabar tolak / tanya kembar tergambar DI DALAM lembar bayar sebelum tombolnya, dan sesudah tercatat layar kembali ke atas (kabar + Cetak bukti terlihat)', 'pelanggan',
     ['${s.kabar && s.kabarAwas ? h`<div class="pita-info awas" data-k="by-kabar">${s.kabar}</div>` : \'\'}\n        <div class="kaca-btn aktif emas" data-aksi="bayarSimpan">', "bukti: Object.assign({}, r.bukti, { penerima: namaPenerima() }) });\n      keAtas();", "const keAtas = () => { try { if (typeof window !== 'undefined' && window.scrollTo) window.scrollTo(0, 0); }"]),
    ('app.js: Jual tahu proyek (tautan cek bon) & tombol Terima bayar bon tersambung', 'app', ["const layar = pasangLayarJual(akar, { proyekId: () => ((fb.proyekUji && fb.proyekUji()) || {}).projectId || '',", "pelanggan.buka('bon', orang, null, orang ? { bayar: isi } : { terima: true });"]),
    ('rules v31: tablet mendaftar & menulis cek bon, hapus owner', 'rules', ["allow list: if owner() || staf(['ben', 'karyawan']);", "allow create: if owner() || stafCekBon(['ben', 'karyawan'], kode);", "&& request.resource.data.kunci == resource.data.kunci);\n      allow delete: if owner();"]),
    ('index.html memuat modul bukti bayar lebih awal', 'index', ['<link rel="modulepreload" href="js/layar/bukti-bayar-logika.js">']),
    ('CI menjalankan alat uji ini + kontrolnya', 'pages', ['python3 alat-uji/uji_bayar_bon.py && python3 alat-uji/uji_bayar_bon.py --kontrol']),
]

# (nama, berkas, a, b): a diganti b di SATU berkas → skenario wajib gagal
RUSAK = [
    ('pilihan kasir boleh dilewati (lebih dari nota pilihan lolos)', BN, "    if (n > sisaPilih) return hasil('pilih', pil, 'Lebih '", "    if (false) return hasil('pilih', pil, 'Lebih '"),
    ('menebak saat dua nota sama-sama pas', BN, "if (pas.length === 1 && !O.tanpaOto) return hasil('satu'", "if (pas.length >= 1 && !O.tanpaOto) return hasil('satu'"),
    ('tidak pernah menunjuk nota yang pas', BN, "if (pas.length === 1 && !O.tanpaOto) return hasil('satu'", "if (false) return hasil('satu'"),
    ('uang kemarin boleh menutup nota yang lahir sesudahnya', BN, "const lahir = (x) => !terima || !bnIsoSah(x.tanggal) || x.tanggal <= terima;", "const lahir = (x) => true;"),
    ('melebihi semua bon lolos di lembar', BN, "  if (n > total) return hasil('tertua', [], 'Jumlah '", "  if (false) return hasil('tertua', [], 'Jumlah '"),
    ('karyawan mencatat mundur tanpa batas', BN, "    if (O.staf && mundur > maks) return { tolak:", "    if (false) return { tolak:"),
    ('tanggal uang diterima boleh sesudah hari ini', BN, "    if (terima > w.tanggal) return { tolak: 'Tanggal uang diterima tidak boleh sesudah hari ini' };", ""),
    ('catatan susulan memakai jam sekarang (jam bohong)', BN, "tanggal: terima, jam: susulan ? '' : w.jam, caraBayar: c,", "tanggal: terima, jam: w.jam, caraBayar: c,"),
    ('catatan susulan jatuh ke kas HARI INI', BN, "tipe: 'bayar', namaPelanggan: b.nama, nominal: n, tanggal: terima,", "tipe: 'bayar', namaPelanggan: b.nama, nominal: n, tanggal: w.tanggal,"),
    ('catatan susulan tanpa tanda kapan dicatat', BN, "  if (susulan) { data.susulan = true; data.dicatatTanggal = w.tanggal; data.dicatatJam = w.jam; }", ""),
    ('nota pilihan tidak ikut ditulis', BN, "  if (pilN.length) data.untukNota = pilN;", ""),
    ('penjaga kembar mati', BN, "  if (K.length && !O.yakinKembar) {", "  if (false) {"),
    ('penjaga kembar ikut menghitung uang bayar di tempat / saat beli (alarm palsu)', BN, "m.tipe === 'bayar' && !terikat(m) && kunciPelanggan(m.namaPelanggan) === kunci", "m.tipe === 'bayar' && kunciPelanggan(m.namaPelanggan) === kunci"),
    ('penjaga kembar tidak melihat bon lama yang dibayar sekalian nota', BN, "const terikat = (m) => [m.notaTrxId, m.untukPesanan, m.untukSJ].some(", "const terikat = (m) => [m.notaTrxId, m.untukPesanan, m.untukSJ, m.bersamaNota].some("),
    ('penjaga kembar tidak bisa dijawab (ketukan kedua tetap ditolak)', BN, "  if (K.length && !O.yakinKembar) {", "  if (K.length) {"),
    ('sekalian: nota kurang bayar tidak terpilih sendiri', BN, "const pilih = I.sentuh ? (Array.isArray(I.nota) ? I.nota : []).map(String).filter((k, i, a) => a.indexOf(k) === i && N.some((x) => x.kunci === k)) : receh;", "const pilih = (Array.isArray(I.nota) ? I.nota : []).map(String).filter((k, i, a) => a.indexOf(k) === i && N.some((x) => x.kunci === k));"),
    ('sekalian: nota utuh ikut terpilih sendiri (batas receh diabaikan)', BN, "const receh = batas > 0 ? N.filter((x) => x.sisa <= batas).map((x) => x.kunci) : [];", "const receh = N.map((x) => x.kunci);"),
    ('sekalian: batas receh 0 tetap memilih', BN, "const receh = batas > 0 ? N.filter((x) => x.sisa <= batas).map((x) => x.kunci) : [];", "const receh = N.filter((x) => x.sisa <= Math.max(batas, 20000)).map((x) => x.kunci);"),
    ('sekalian: pilihan orang lain ikut terpakai', BN, "const I = isi && isi.untuk === kunci ? isi : {};", "const I = isi || {};"),
    ('sekalian: uang kurang tetap lolos (belanja diam-diam jadi bon)', BN, "  else if (bayar > 0 && uang > 0 && uang < terima) tolak =", "  else if (false) tolak ="),
    ('sekalian: lebih dari nota yang diketuk lolos', BN, "  else if (bayar > sisaPilih) tolak = 'Bon lama yang dibayar '", "  else if (false) tolak = 'Bon lama yang dibayar '"),
    ('sekalian: nota BON menagih belanjanya juga', BN, "const belanja = cara === 'Kredit' ? 0 : Math.max(0, Math.round(Number(T.perlu) || 0));", "const belanja = Math.max(0, Math.round(Number(T.perlu) || 0));"),
    ('sekalian: uang nota tidak dikurangi bon lama (kembalian nota salah)', BN, "uangNota: bayar > 0 && uang > 0 ? Math.max(0, uang - bayar) : uang,", "uangNota: uang,"),
    ('sekalian: kembalian dihitung dari belanja saja', BN, "kembalian: uang > 0 ? Math.max(0, uang - terima) : 0,", "kembalian: uang > 0 ? Math.max(0, uang - belanja) : 0,"),
    ('sekalian: QRIS dicatat tunai', BN, "const cara = T.cara; const caraBon = cara === 'QRIS' || cara === 'Transfer' ? cara : 'Tunai';", "const cara = T.cara; const caraBon = 'Tunai';"),
    ('sekalian: catatan tidak bertaut ke notanya', BN, "  r.dokumen[0].data.bersamaNota = String(trxId);", ""),
    ('sekalian: ditulis sebagai pelunasan nota BARU (notaTrxId)', BN, "  r.dokumen[0].data.bersamaNota = String(trxId);", "  r.dokumen[0].data.bersamaNota = String(trxId); r.dokumen[0].data.notaTrxId = String(trxId);"),
    ('sekalian: nota yang ditunjuk tidak ikut (jatuh ke tertua dulu)', BN, "'Dibayar sekalian nota', '', w, [], { untukNota: S.pilih, yakinKembar: true });", "'Dibayar sekalian nota', '', w, [], { yakinKembar: true });"),
    ('sekalian: penjaga kembar menghalangi nota', BN, "'Dibayar sekalian nota', '', w, [], { untukNota: S.pilih, yakinKembar: true });", "'Dibayar sekalian nota', '', w, [], { untukNota: S.pilih });"),
    ('struk: bon lama tidak tercetak di nota tunai', 'baru/js/layar/struk-logika.js', "    if (bonLama) { baris('Bayar bon lama' + (bonLama.cara !== nota.cara ? ' · ' + bonLama.cara : ''), RP(bonLama.nominal), { jenis: 'bayar' });", "    if (false) { baris('Bayar bon lama' + (bonLama.cara !== nota.cara ? ' · ' + bonLama.cara : ''), RP(bonLama.nominal), { jenis: 'bayar' });"),
    ('struk: uang diterima tidak memuat bon lama (struk tidak menutup)', 'baru/js/layar/struk-logika.js', "baris('Uang diterima', RP(nota.uangDiterima + (bonLama ? bonLama.nominal : 0)), { jenis: 'bayar' });", "baris('Uang diterima', RP(nota.uangDiterima), { jenis: 'bayar' });"),
    ('saklar bukti bon tidak dibaca dari setelan tersimpan', 'baru/js/layar/struk-logika.js', "B.oto.bukti = d.oto.bukti; }", "B.oto.bukti = 'ya'; }"),
    ('simpan setelan struk menyalakan lagi bukti bon', 'baru/js/layar/struk-logika.js', "oto.bukti === undefined ? stAtur().oto.bukti : oto.bukti;", "oto.bukti === undefined ? 'ya' : oto.bukti;"),
    ('struk: bon lama tidak tercetak di nota bon', 'baru/js/layar/struk-logika.js', "    if (bonLama) baris('Bayar bon lama' + (bonLama.cara !== 'Tunai' ? ' · ' + bonLama.cara : ''), RP(bonLama.nominal), { jenis: 'bayar' });", ""),
    ('struk: pembayaran bon mana pun dianggap bon lama nota ini', 'baru/js/layar/struk-logika.js', "m.bersamaNota !== undefined && m.bersamaNota !== null && String(m.bersamaNota) === String(nota.trxId));", "true);"),
    ('penjaga: bon lama lewat nota tidak dihitung terima bon', AK, "  if (jual.length && baru.some((x) => x.koleksi === 'piutangMutasi' && x.data && x.data.bersamaNota !== undefined", "  if (false && baru.some((x) => x.koleksi === 'piutangMutasi' && x.data && x.data.bersamaNota !== undefined"),
    ('faktur + nota sekaligus diterima', BN, "  if (pilih.length && pilN.length) return { tolak: 'Pilih faktur ATAU nota yang dibayar, jangan keduanya' };", ""),
    ('pembagi buku bon mengabaikan nota yang ditunjuk', FK, "const nt = Array.isArray(m.untukNota) ? m.untukNota.map(String).filter((k) => /^(n|sa):./.test(k)) : [];", "const nt = [];"),
    ('setelan mundur menerima angka apa pun', PL, "const bm = baca('bonMundurStaf', (n) => PL_MUNDUR_SAH.indexOf(n) >= 0,", "const bm = baca('bonMundurStaf', (n) => n >= 0,"),
    ('setelan receh menerima angka minus', PL, "const br = baca('bonRecehBatas', (n) => Number.isInteger(n) && n >= 0 && n <= PL_RECEH_MAKS,", "const br = baca('bonRecehBatas', (n) => Number.isInteger(n) && n <= PL_RECEH_MAKS,"),
    ('bukti lunas tetap menulis SISA BON', BKT, "  if (b.sisaBaru > 0) B('SISA BON', RP(b.sisaBaru), true); else T('LUNAS — tidak ada bon lagi', true);", "  B('SISA BON', RP(b.sisaBaru), true);"),
    ('baris QR tercetak walau struknya tanpa QR', BKT, "  if (O.qr) g.push({ kiri: 'Scan QR di bawah: rincian & riwayat bon'", "  if (true) g.push({ kiri: 'Scan QR di bawah: rincian & riwayat bon'"),
    ('teks polos tidak mematah baris panjang (terpotong printer)', BKT, "if (!kini) kini = k; else if ((kini + ' ' + k).length <= L) kini += ' ' + k; else { b.push(kini); kini = k; }", "if (!kini) kini = k; else kini += ' ' + k;"),
    ('struk sisa bon tanpa batas jumlah nota', BKT, "export const BKT_NOTA_MAKS = 6;", "export const BKT_NOTA_MAKS = 99;"),
    ('tautan cek bon dibuat baru tiap kali (kode lama ditinggal)', BP, "  const D = bpUntuk(nama);\n  if (D) return { kode: String(D.id), baru: false,", "  const D = null;\n  if (D) return { kode: String(D.id), baru: false,"),
    ('tautan yang tidak berubah tetap ditulis ulang', BP, "dokumen: bpSama(D, R) ? [] : [{ koleksi: BP_KOLEKSI, data: Object.assign({ id: String(D.id) }, R, { diperbarui: w.kini }) }] };", "dokumen: [{ koleksi: BP_KOLEKSI, data: Object.assign({ id: String(D.id) }, R, { diperbarui: w.kini }) }] };"),
    ('tautan massal juga untuk yang sudah lunas / sudah punya', BP, "const calon = semuaBon(kini).filter((b) => b.sisa > 0 && !ada[b.kunci])", "const calon = semuaBon(kini).filter((b) => true)"),
    ('QR cek bon boleh melewati batas panjang QR', BP, "  return e.length <= M ? e : t.length <= M ? t : '';", "  return e;"),
    ('pemindai tidak mengenal tautan cek bon', TK, "  if (bn) { const e = /&([tgi]):([^&\\s]+)/.exec(bn[2] || '');", "  if (false) { const e = /&([tgi]):([^&\\s]+)/.exec(bn[2] || '');"),
    ('pemindai mengabaikan kunci nota di tautan cek bon', TK, "return u && u.jenis === 'nota' ? Object.assign({}, u, { bon: bn[1] }) : { jenis: 'bon', kode: bn[1] }; }", "return { jenis: 'bon', kode: bn[1] }; }"),
    ('penjaga kiriman: kunci ringkasan boleh berganti', AK, "if (!cekBonSah(d) || String(lama.kunci || '') !== String(d.kunci || '')) return { tolak:", "if (!cekBonSah(d)) return { tolak:"),
    ('penjaga kiriman: bentuk ringkasan baru tidak dinilai', AK, "if (x.koleksi === 'bonPublik' && !cekBonSah(d)) return { tolak:", "if (false) return { tolak:"),
]
RUSAK_STATIS = [
    ('bukti bayar tanpa logo di printer (lama)', 'pelanggan', "PR.cetakGaris(garis, { qr: qr || '', logoToko: pakaiLogo() })", "PR.cetakGaris(garis, { qr: qr || '' })"),
    ('gaya polos menyerahkan QR ke perintah printer lagi (lama: "Scan QR di bawah" tanpa QR)', 'kanvas', "const jadi = jadiBit(kanvas, ctx, titik, y); jadi.qrDiGambar = !!qrSisi; return jadi;", "return jadiBit(kanvas, ctx, titik, y);"),
    ('gaya polos tanpa logo toko (lama)', 'kanvas', "} else if (o.logoToko) { y += gambarLogoToko(ctx, titik / 2, y, Math.round(150 * U.k)) + U.jarak * 2; }", "}"),
    ('baris pilihan obrolan boleh menciut lagi (tertutup daftar obrolan)', 'kerangka', ".lo-wadah > .jalur { flex: none; flex-wrap: wrap; overflow: visible; }", ""),
    ('lembar bayar tidak meneruskan nota pilihan', 'pelanggan', 'untukNota: fk.length ? [] : C.tuju', 'untukNota: []'),
    ('kabar tolak / tanya kembar tidak tergambar di lembar bayar (tertinggal di atas layar)', 'pelanggan', '${s.kabar && s.kabarAwas ? h`<div class="pita-info awas" data-k="by-kabar">${s.kabar}</div>` : \'\'}\n', ''),
    ('sesudah tercatat layar tidak kembali ke atas (Cetak bukti tak terlihat)', 'pelanggan', "{ penerima: namaPenerima() }) });\n      keAtas();", "{ penerima: namaPenerima() }) });"),
    ('tombol Terima bayar bon hilang dari Jual', 'jual', 'data-aksi="terimaBayarBon"', 'data-aksi="terimaBayarBonX"'),
    ('struk bon selalu ber-QR WhatsApp', 'jual', "const D = BP.bpUntuk(nota.nama); if (!D) return wa;", "return wa;"),
    ('Jual: bon lama ditulis terpisah dari notanya', 'jual', "r.dokumen = r.dokumen.concat(sb.dokumen);", "await tulisDokumen(sb.dokumen);"),
    ('tombol Terima bayar bon tanpa memeriksa hak akun', 'jual', "terimaBayarBon: () => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });", "terimaBayarBon: () => {"),
    ('tautan "terima bayar bon" di baris bon pembeli tanpa memeriksa hak akun', 'jual', "bayarBonPembeli: () => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });", "bayarBonPembeli: () => {"),
    ('Jual: kotak bon lama juga untuk akun tanpa hak terima bon', 'jual', " || !tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon').boleh) return null;", ") return null;"),
    ('scan bukti bayar tidak ditangani', 'jual', "if (u.jenis === 'bon') return pindaiBon(u.kode);", ""),
    ('tablet boleh mencabut tautan cek bon', 'rules', "&& request.resource.data.kunci == resource.data.kunci);\n      allow delete: if owner();", "&& request.resource.data.kunci == resource.data.kunci);\n      allow delete: if owner() || staf(['ben', 'karyawan']);"),
    ('bukti bon tetap keluar sendiri walau saklarnya mati', 'pelanggan', "k.susulan || !ST.buktiOto()) {", "k.susulan) {"),
    ('CI tidak menjalankan kontrol alat uji ini', 'pages', 'python3 alat-uji/uji_bayar_bon.py && python3 alat-uji/uji_bayar_bon.py --kontrol', 'python3 alat-uji/uji_bayar_bon.py'),
]


def bundel(teks):
    return bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)


def jalan(teks):
    js = JAM + bundel(teks) + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return None, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    return json.loads(out), None


def statis(src):
    g = []
    for nama, berkas, daftar in STATIS:
        kurang = [x for x in daftar if x not in src[berkas]]
        if kurang: g.append(nama + ' → tidak ketemu: ' + kurang[0][:140])
    return len(STATIS) - len(g), g


def muat():
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in MODUL), dict((k, open(os.path.join(AKAR, v), encoding='utf-8').read()) for k, v in SUMBER.items())


if __name__ == '__main__':
    teks, src = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b); h, e = jalan(T); g = e if h is None else h['gagal']
            jatuh = h is None
            print(('JATUH!!  ' if jatuh else 'BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g or jatuh: kode = 3
        for nama, berkas, a, b in RUSAK_STATIS:
            if src[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(src[berkas].count(a)) + '×)'); kode = 3; continue
            S = dict(src); S[berkas] = S[berkas].replace(a, b); n, g = statis(S)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        print('KONTROL LULUS' if kode == 0 else 'KONTROL GAGAL'); sys.exit(kode)
    h, e = jalan(teks)
    if h is None: print(e[0]); sys.exit(2)
    n, g = statis(src)
    print('KOTAK PASIR: %d lulus · %d gagal' % (h['lulus'], len(h['gagal'])))
    for x in h['gagal']: print('   ✗ ' + x)
    print('STATIS: %d lulus · %d gagal' % (n, len(g)))
    for x in g: print('   ✗ ' + x)
    sys.exit(1 if (h['gagal'] or g) else 0)
