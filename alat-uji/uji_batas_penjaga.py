#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_batas_penjaga.py — BATAS PENJAGA (owner 23 Des 2026: "Ya, pakai batas … Biar gua yang setel. dan gua diberi tahu kalo melewati batas", rules v34),
dijalankan ASLI di jsc dengan data tiruan (ANGKA CONTOH), lalu dokumen yang dihasilkan aplikasi dinilai MODEL firestore.rules: yang boleh menurut aplikasi
wajib diterima server, supaya tidak ada catatan yang tertahan di Antrean kirim.

Yang dipegang:
  · angka batas milik owner: kosong / rusak = 0 = selalu tanya owner; teks yang tidak jelas ditolak, bukan ditebak; satu dokumen, berjejak
  · uang laci: dalam batas = persetujuan 'disetujui' + dalamBatas DAN uangnya di satu kiriman; sehari dijumlah; lewat batas = tidak menulis apa pun sebelum
    penjaga memilih (ambil sisanya / tanya owner); yang ditanyakan bertanda tungguIzin dan uangnya bertanggal saat owner MENYETUJUI
  · kasbon: jatah tiap orang sendiri-sendiri; bayar bon pemasok & upah bongkar selalu lewat owner
  · batal nota: hanya nota tunai / QRIS buatan tablet itu, dalam menitnya, laci belum dihitung sesudahnya; kantongnya ikut dicabut; owner dikabari di kiriman
    yang sama; selain itu minta owner, dan menyetujui = nota batal di kiriman yang sama
  · penjaga kiriman (akses.js) menolak bentuk yang sama dengan rules; notifikasi HP owner menyebut LEWAT BATAS

    python3 alat-uji/uji_batas_penjaga.py            → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_batas_penjaga.py --kontrol  → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
"""
import os, sys, json, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
AKAR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundel_baru                       # noqa: E402
import uji_tutup_lewat_malam as UL      # noqa: E402
import periksa_rules as P                # noqa: E402
import rules_mini as RM                  # noqa: E402

JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
# + banding pemasok & karung bekas: dipakai papan Persetujuan dan pembatalan nota
MODUL = list(dict.fromkeys(UL.MODUL + ['baru/js/layar/banding-catat-logika.js', 'baru/js/layar/karung-bekas-logika.js']))
SL = 'baru/js/layar/sistem-logika.js'; TPL = 'baru/js/layar/titipan-logika.js'; TPP = 'baru/js/layar/titipan-panel.js'; AK = 'baru/js/data/akses.js'; BN = 'baru/js/layar/batal-nota-logika.js'
KBL = 'baru/js/layar/kabar-baru-logika.js'; PSN = 'functions/pesan.js'; JL = 'baru/js/layar/jual.js'; MN = 'baru/js/layar/menu.js'; APP = 'baru/js/app.js'; FB = 'baru/js/data/firebase.js'; UG = 'baru/js/layar/uang.js'; RULES = 'firestore.rules'
STATIS = [TPP, PSN, JL, MN, APP, FB, UG, RULES]
for _m in (SL, TPL, AK, BN, KBL): assert _m in MODUL, 'modul uji kurang: ' + _m

SKENARIO = r"""
var hasil = [], kirim = []; var J = JSON.stringify;
function cek(nama, ok, ket) { hasil.push({ nama: nama, ok: !!ok, ket: ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket)) }); }
function blok(nama, f) { try { f(); } catch (e) { cek(nama + ': GALAT ' + String((e && e.message) || e), false, String((e && e.stack) || e)); } }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var HARI = '2026-10-09', T0 = Date.parse('2026-10-09T03:00:00Z'); var _id = 0;
var W = function (menit, tgl) { var ms = T0 + (menit || 0) * 60000; var d = new Date(ms + 7 * 3600000).toISOString(); return { tanggal: tgl || d.slice(0, 10), jam: d.slice(11, 16), kini: new Date(ms).toISOString(), idUnik: function () { _id += 1; return ms + _id / 10000; } }; };
var BEN = { jenis: 'aktif', peran: 'penjagaLaci', nama: 'Jaga Sore', uid: 'uid-uji-b', operatorId: 'o2' }; var KAR = { jenis: 'aktif', peran: 'karyawan', nama: 'Orang B', uid: 'uid-uji-b' };
var terap = function (r) { terapkanKeCache((r.dokumen || []).concat((r.hapus || []).map(function (h) { return { koleksi: h.koleksi, hapus: h.id }; }))); return r; };
var AWAL = {}; KOLEKSI.forEach(function (k) { AWAL[k.nama] = cacheMentah(k.cache).slice(); });
var BATAS = { sekali: 50000, sehari: 120000, kasbon: 100000, batalMenit: 5 };
var KISI = { uangKeluar: 'owner', koreksi: 'owner', hapus: 'owner' };
var reset = function (batas, tambah) { Object.keys(AWAL).forEach(function (k) { pasok(k, AWAL[k]); }); pasok('persetujuan', []); pasok('pengeluaranHarian', []); pasok('kasbonMutasi', []); terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'peran', batasStaf: batas } }].concat(tambah || [])); };
var hak = function (h) { return Object.assign({}, KISI, h || {}, { batasStaf: Object.assign({}, ssBatasStaf(), { sudah: tpSudahDalamBatas }) }); };
// jalur kirim yang sama dengan firebase.js tulisBerkas: ada / lama dari cache → penjaga kiriman → atribusi; yang lolos ikut dinilai model rules (kirim)
var coba = function (r, akun, m, h) { var D = (r.dokumen || []).map(function (x) { var l = dokDiCache(x.koleksi, x.data.id); return { koleksi: x.koleksi, data: x.data, ada: !!l, lama: l }; });
  var H = (r.hapus || []).map(function (x) { return { koleksi: x.koleksi, id: x.id, lama: dokDiCache(x.koleksi, x.id) }; }); return { p: periksaKiriman(akun, D, H, hak(h), new Date(T0 + (m || 0) * 60000)), D: D, H: H }; };
var server = function (nama, r, akun, m, boleh) { var c = coba(r, akun, m); var B = ssBatasStaf();
  kirim.push({ nama: nama, boleh: boleh !== false, aplikasi: !c.p.tolak, sebab: c.p.tolak || '', menit: m || 0, peran: akun.peran, batas: B, accessCall: c.p.accessCall || 0,
    ops: c.D.map(function (x) { return { op: x.ada ? 'update' : 'create', koleksi: x.koleksi, id: String(x.data.id), data: beriAtribusiAkun(x.data, akun, { perangkat: 'Tablet', kini: W(m).kini }, x.ada), lama: x.lama || null }; }).concat(c.H.map(function (x) { return { op: 'delete', koleksi: x.koleksi, id: String(x.id), data: null, lama: x.lama || null }; })) });
  return c.p; };

// ---------- A · angka milik owner ----------
blok('A', function () {
  reset(undefined); cek('A1 belum disetel = nol semua (selalu tanya owner)', J(ssBatasStaf()) === J({ sekali: 0, sehari: 0, kasbon: 0, batalMenit: 0 }), ssBatasStaf());
  reset({ sekali: '50000', sehari: -5, kasbon: 99999999, batalMenit: 2.5 }); cek('A2 isi rusak dibaca 0, teks angka utuh boleh', J(ssBatasStaf()) === J({ sekali: 50000, sehari: 0, kasbon: 0, batalMenit: 0 }), ssBatasStaf());
  cek('A3 angka: 50.000 · Rp 50 000 · kosong = 0; "50rb", "5,5", "50.00", "-1" ditolak (tidak ditebak)', ssAngkaBatas('50.000') === 50000 && ssAngkaBatas('Rp 50 000') === 50000 && ssAngkaBatas('') === 0 && ['50rb', '5,5', '50.00', '-1'].every(function (x) { return ssAngkaBatas(x) === null; }));
  reset(undefined); var r = susunBatasStaf({ sekali: '50.000', sehari: '120.000', kasbon: '100000', batalMenit: '5' }, W());
  cek('A4 simpan: satu dokumen aturanToko/peran, empat angka bulat, berjejak dari → ke', !r.tolak && r.dokumen.length === 1 && r.dokumen[0].koleksi === 'aturanToko' && r.dokumen[0].data.id === 'peran' && J(r.dokumen[0].data.batasStaf) === J(BATAS) && /selalu tanya owner → Rp50\.000/.test(r.dokumen[0].data.jejak[0].teks), r);
  terap(r); cek('A5 sesudah tersimpan berlaku; menyimpan angka yang sama ditolak', J(ssBatasStaf()) === J(BATAS) && /Belum ada batas yang diubah/.test(susunBatasStaf(BATAS, W()).tolak || ''));
  cek('A6 sekali tanpa sehari, sekali > sehari, kelebihan nol, menit > 60 → ditolak dengan sebabnya', /dua-duanya/.test(susunBatasStaf({ sekali: '50000', sehari: '' }, W()).tolak || '') && /lebih besar/.test(susunBatasStaf({ sekali: '200000' }, W()).tolak || '') && /kelebihan angka/.test(susunBatasStaf({ kasbon: '50000000' }, W()).tolak || '') && /60 menit/.test(susunBatasStaf({ batalMenit: '90' }, W()).tolak || ''));
  cek('A7 setelan peran lain tidak membuang batasnya', (function () { var x = susunAturSistem('peran', { hakTablet: ssAtur('peran').hakTablet }, W()); return !x.tolak && J(x.dokumen[0].data.batasStaf) === J(BATAS); })());
});

// ---------- B · uang laci ----------
var draf = function (n, p) { return Object.assign({ jenis: 'toko', nominal: String(n), teks: 'Plastik', nama: '' }, p || {}); };
blok('B', function () {
  reset(undefined); var b0 = tpSusunLangsung(draf(20000), BEN, W(), ssBatasStaf()); cek('B1 batas belum disetel: tidak langsung tercatat (cara lama: titipan menunggu owner)', b0.lewat && b0.lewat.pakai === false && !b0.dokumen, b0);
  reset(BATAS); var r = tpSusunLangsung(draf(50000), BEN, W(), ssBatasStaf()); var m = r.dokumen && r.dokumen[0].data, u = r.dokumen && r.dokumen[1].data;
  cek('B2 tepat di batas: persetujuan disetujui + dalamBatas DAN uangnya di satu kiriman', r.dokumen && r.dokumen.length === 2 && m.status === 'disetujui' && m.dalamBatas === true && !('tungguIzin' in m) && r.dokumen[1].koleksi === 'pengeluaranHarian' && u.nominal === 50000 && u.dari === 'laci' && u.dariPersetujuan === String(m.id) && u.dalamBatas === true && u.kategori === 'toko' && u.tanggal === HARI, r);
  cek('B3 kabarnya: ambil uangnya, sisa batas hari ini Rp70.000', /Ambil uangnya dari laci/.test(r.patch.kabar) && /Rp70\.000/.test(r.patch.kabar), r.patch.kabar);
  var c = server('uang laci dalam batas', r, BEN); cek('B4 penjaga kiriman meloloskan', !c.tolak, c); terap(r);
  cek('B5 Rp1 di atas batas sekali: tidak menulis apa pun, menyebut yang masih boleh', (function () { var x = tpSusunLangsung(draf(50001), BEN, W(1), ssBatasStaf()); return x.lewat && x.lewat.pakai && x.lewat.boleh === 50000 && !x.dokumen; })());
  terap(tpSusunLangsung(draf(50000, { jenis: 'karyawan', teks: 'Makan', nama: 'Orang B' }), BEN, W(2), ssBatasStaf()));
  var B = tpBolehSendiri('toko', '', HARI, ssBatasStaf()); cek('B6 sehari dijumlah (belanja toko + untuk karyawan): sudah 100.000, boleh tinggal 20.000', B.sudah === 100000 && B.boleh === 20000, B);
  cek('B7 lewat sehari walau di bawah batas sekali', !!tpSusunLangsung(draf(30000), BEN, W(3), ssBatasStaf()).lewat);
  cek('B8 besok jatahnya penuh lagi', tpBolehSendiri('toko', '', '2026-10-10', ssBatasStaf()).boleh === 50000);
  var x = tpSusunLangsung(draf(20000), BEN, W(4), ssBatasStaf()); terap(x); cek('B9 ketuk dua kali di menit yang sama tidak dicatat dua kali', /tidak dicatat dua kali|sudah habis/.test(tpSusunLangsung(draf(20000), BEN, W(4), Object.assign({}, BATAS, { sehari: 900000 })).tolak || ''));
  cek('B10 bayar bon pemasok & upah bongkar tidak pernah langsung', tpBolehSendiri('bayarBon', '', HARI, ssBatasStaf()).pakai === false && tpBolehSendiri('bongkar', '', HARI, ssBatasStaf()).pakai === false);
  cek('B11 yang dalam batas tidak masuk daftar tunggu owner & tidak ditagih tutup hari', tpMenungguSampai(HARI).n === 0 && !ssPersetujuan(new Date(T0)).menunggu.length);
});

// ---------- C · kasbon ----------
blok('C', function () {
  reset(BATAS); var r = tpSusunLangsung(draf(100000, { jenis: 'kasbon', nama: 'Orang B', teks: '' }), BEN, W(), ssBatasStaf()); var u = r.dokumen && r.dokumen[1];
  cek('C1 kasbon tepat di batas: kasbonMutasi ambil atas namanya, dari laci', u && u.koleksi === 'kasbonMutasi' && u.data.tipe === 'ambil' && u.data.namaPegawai === 'Orang B' && u.data.nominal === 100000 && u.data.dalamBatas === true, r);
  var c = server('kasbon dalam batas', r, BEN); cek('C2 penjaga kiriman meloloskan', !c.tolak, c); terap(r);
  cek('C3 jatah tiap orang sendiri: Orang B habis (huruf besar-kecil sama saja), Orang C masih penuh, uang laci toko tidak ikut terpakai', tpBolehSendiri('kasbon', 'orang b', HARI, ssBatasStaf()).boleh === 0 && tpBolehSendiri('kasbon', 'Orang C', HARI, ssBatasStaf()).boleh === 100000 && tpBolehSendiri('toko', '', HARI, ssBatasStaf()).boleh === 50000);
  server('karyawan: kasbon dalam batas', tpSusunLangsung(draf(20000, { jenis: 'kasbon', nama: 'Orang C', teks: '' }), KAR, W(1), ssBatasStaf()), KAR, 1);
});

// ---------- D · lewat batas ----------
blok('D', function () {
  reset(BATAS); var r = tpSusunMinta(draf(80000, { tungguIzin: true }), BEN, W()); var m = r.dokumen[0].data;
  cek('D1 lewat batas: menunggu, bertanda tungguIzin, tanpa dokumen uang; kabarnya "jangan diambil dulu"', r.dokumen.length === 1 && m.status === 'menunggu' && m.tungguIzin === true && !m.dalamBatas && /jangan diambil dulu/.test(r.patch.kabar), r);
  var c = server('minta izin lewat batas', r, BEN); cek('D2 penjaga kiriman meloloskan', !c.tolak, c); terap(r);
  var P = ssPersetujuan(new Date(T0)).menunggu[0]; cek('D3 papan owner: LEWAT BATAS, tidak ikut "setujui sekaligus"', P && /^LEWAT BATAS/.test(P.teks) && P.sekaligus === false && /belum diambil/.test(P.saran), P);
  cek('D4 tutup hari: uangnya belum diambil, laci tidak seharusnya berkurang', /belum boleh diambil/.test(tpMenungguSampai(HARI).kalimat), tpMenungguSampai(HARI));
  var s = tpSusunPutus(m.id, 'setuju', {}, W(1500)); cek('D5 disetujui besoknya: uangnya bertanggal saat DISETUJUI, bukan saat ditanyakan', s.dokumen && s.dokumen[1].data.tanggal === '2026-10-10' && s.dokumen[1].data.jam === W(1500).jam && s.dokumen[1].data.nominal === 80000, s);
  var t = tpSusunPutus(m.id, 'tolak', { alasan: 'Tunggu besok' }, W(5)); cek('D6 ditolak: tidak menuduh laci kurang', !/tampak kurang/.test(t.patch.kabar), t.patch.kabar);
});

// ---------- E · penjaga kiriman ----------
blok('E', function () {
  reset(BATAS); var r = tpSusunLangsung(draf(50000), BEN, W(), ssBatasStaf()); var ganti = function (f) { var d = JSON.parse(J(r.dokumen)); f(d); return { dokumen: d }; };
  var tolak = function (nama, x, akun, h) { var c = coba(x, akun || BEN, 0, h); cek('E ' + nama + ' ditolak', !!c.p.tolak, c.p); };
  tolak('uang tanpa persetujuannya', { dokumen: [r.dokumen[1]] }); tolak('persetujuan dalam batas tanpa uangnya', { dokumen: [r.dokumen[0]] });
  tolak('nominal persetujuan ≠ uangnya', ganti(function (d) { d[0].data.nominal = 1000; })); tolak('di atas batas', ganti(function (d) { d[0].data.nominal = d[1].data.nominal = 60000; }));
  tolak('uang dari kas lain', ganti(function (d) { d[1].data.dari = 'kasOwner'; })); tolak('kolom di luar daftar', ganti(function (d) { d[1].data.periode = '2026-10'; }));
  tolak('kisi uang keluar "tidak boleh"', r, BEN, { uangKeluar: 'tidak' }); tolak('dua uang laci sekaligus', { dokumen: r.dokumen.concat(tpSusunLangsung(draf(1000, { teks: 'Lain' }), BEN, W(), ssBatasStaf()).dokumen) });
  terap(tpSusunLangsung(draf(50000, { teks: 'Satu' }), BEN, W(1), ssBatasStaf())); terap(tpSusunLangsung(draf(50000, { teks: 'Dua' }), BEN, W(2), ssBatasStaf())); tolak('jumlah sehari terlampaui (tablet lain lebih dulu)', r);
  reset(undefined); tolak('batas belum disetel owner', r);
});

// ---------- F · batal nota ----------
var nota = function (menit, p) { var id = T0 + menit * 60000 + 0.25; return { koleksi: 'penjualan', data: Object.assign({ id: id, trxId: 'trx' + menit, tanggal: HARI, jam: W(menit).jam, caraBayar: 'Tunai', namaPelanggan: '', jenis: 'literan', namaProduk: 'Angsa (literan)', merkSumber: 'Angsa', jumlahLiter: 5, totalKg: 4.1, hargaTotal: 70000, hppTotalSaatJual: 56000, kemasanLiteran: 'paperbag5l', jumlahKemasanLiteran: 1, oleh: 'Jaga Sore', olehUid: 'uid-uji-b', perangkat: 'Tablet' }, p || {}) }; };
var kantong = function (n, p) { return { koleksi: 'stokBahanLiteran', data: Object.assign({ id: n.data.id + 1, tanggal: HARI, jenis: 'paperbag5l', tipe: 'pakai', jumlah: 1, hargaTotal: 0, olehUid: 'uid-uji-b' }, p || {}) }; };
blok('F', function () {
  var n = nota(-3), k = { trxId: 'trx-3' }; reset(BATAS, [n, kantong(n)]);
  var B = bnStaf(k, BEN, 5, new Date(T0)); cek('F1 nota tunai 3 menit buatan sendiri: boleh sendiri, uang kembali Rp70.000', B.sendiri === true && B.kembali === 70000, B.sebab || B.tolak);
  cek('F2 tanpa alasan ditolak', /kenapa/.test(bnStafSusun(k, '', BEN, 5, W()).tolak || ''));
  var r = bnStafSusun(k, 'Salah catat', BEN, 5, W()); cek('F3 satu kiriman: nota ditandai batal (tidak dihapus) + kabar ke owner; kantongnya dicabut', r.dokumen && r.dokumen.length === 2 && r.dokumen[0].data.dibatalkan === true && r.dokumen[1].koleksi === 'persetujuan' && r.dokumen[1].data.tindakan === 'kabarToko' && r.dokumen[1].data.jenis === 'batalNota' && r.hapus.length === 1 && r.hapus[0].koleksi === 'stokBahanLiteran', r);
  cek('F4 kabarnya: kembalikan uangnya, owner sudah dikabari', /Kembalikan Rp70\.000/.test(r.patch.kabar) && /Owner sudah dikabari/.test(r.patch.kabar), r.patch.kabar);
  var c = server('batal nota dalam batas', r, BEN); cek('F5 penjaga kiriman meloloskan', !c.tolak, c);
  cek('F6 karyawan ditolak penjaga kiriman', !!coba(r, KAR).p.tolak); cek('F7 lewat 24 jam ditolak penjaga kiriman walau aplikasinya terlambat', !!coba(r, BEN, 1500).p.tolak);
  cek('F8 batal sambil mengubah harga ditolak', (function () { var x = JSON.parse(J(r.dokumen)); x[0].data.hargaTotal = 1; return !!coba({ dokumen: x, hapus: r.hapus }, BEN).p.tolak; })());
  cek('F9 menghapus kantong yang bukan milik nota itu ditolak', !!coba({ dokumen: r.dokumen, hapus: [{ koleksi: 'stokBahanLiteran', id: 'l1' }] }, BEN).p.tolak);
  terap(r); cek('F10 sesudahnya nota batal & tidak bisa dibatalkan lagi', /sudah dibatalkan/.test(bnStaf(k, BEN, 5, new Date(T0)).tolak || ''));
  var tanya = function (nama, p, sebab, tambah, akun, menit) { var x = nota(-3, p); reset(BATAS, [x].concat(tambah || [])); var y = bnStaf(k, akun || BEN, menit === undefined ? 5 : menit, new Date(T0)); cek('F ' + nama + ' → tanya owner', y.sendiri === false && sebab.test(y.sebab), y.sebab || y.tolak || 'sendiri'); };
  tanya('batas menit 0', {}, /harus tanya owner/, [], BEN, 0); tanya('nota bon', { caraBayar: 'Kredit', namaPelanggan: 'Deka' }, /utang/); tanya('nota buatan perangkat lain', { olehUid: 'uid-lain' }, /bukan dibuat/);
  tanya('laci sudah dihitung sesudah nota', {}, /Laci sudah dihitung/, [{ koleksi: 'persetujuan', data: { id: T0 - 60000, tindakan: 'hitungLaci', status: 'menunggu', tanggal: HARI, hitung: 500000 } }]);
  tanya('laci diserahkan ke penjaga berikutnya sesudah nota', {}, /Laci sudah dihitung/, [{ koleksi: 'persetujuan', data: { id: T0 - 60000, tindakan: 'kabarToko', jenis: 'serahLaci', status: 'menunggu', tanggal: HARI } }]);
  var l = nota(-6); reset(BATAS, [l]); var y = bnStaf({ trxId: 'trx-6' }, BEN, 5, new Date(T0)); cek('F lewat 5 menit → tanya owner', y.sendiri === false && /lewat 5 menit/.test(y.sebab), y.sebab);
  var q = nota(-3, { caraBayar: 'QRIS' }); reset(BATAS, [q]); var rq = bnStafSusun(k, 'Salah catat', BEN, 5, W()); cek('F QRIS: boleh, tapi uang laci jangan dikeluarkan', rq.dokumen && /jangan kasih uang dari laci/.test(rq.patch.kabar) && !/Kembalikan Rp/.test(rq.patch.kabar), rq.patch || rq); server('batal nota QRIS', rq, BEN);
  var banyak = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(function (i) { var x = nota(-3); x.data = Object.assign({}, x.data, { id: x.data.id + i * 10, kemasanLiteran: null, jumlahKemasanLiteran: 0 }); return x; }); reset(BATAS, banyak);
  var rb = bnStafSusun(k, 'Salah catat', BEN, 5, W()); cek('F nota 9 baris (di atas batas server) → tanya owner, bukan tertahan di antrean', !!rb.tanya, rb);
  reset(BATAS, banyak.slice(0, 7)); rb = bnStafSusun(k, 'Salah catat', BEN, 5, W()); cek('F nota 7 baris masih muat', !!rb.dokumen, rb); server('batal nota 7 baris', rb, BEN);
});

// ---------- G · minta owner membatalkan ----------
blok('G', function () {
  var n = nota(-90), k = { trxId: 'trx-90' }; reset(BATAS, [n, kantong(n)]); var r = bnSusunMinta(k, 'Tidak jadi beli', BEN, W()); var m = r.dokumen && r.dokumen[0].data;
  cek('G1 minta batal: satu persetujuan menunggu, menyebut nota & alasannya, notanya belum berubah', r.dokumen && r.dokumen.length === 1 && m.tindakan === 'batalNota' && m.status === 'menunggu' && m.nota.trxId === 'trx-90' && /Rp70\.000/.test(m.teks) && /jangan dikembalikan dulu/.test(r.patch.kabar), r);
  var c = server('minta batal nota', r, BEN); cek('G2 penjaga kiriman meloloskan', !c.tolak, c); server('karyawan minta batal nota', r, KAR); terap(r);
  cek('G3 ditanyakan dua kali ditolak', /Sudah ditanyakan/.test(bnSusunMinta(k, 'Tidak jadi beli', BEN, W(1)).tolak || ''));
  ssPasangBatalNota(null); cek('G4 penyusun belum dipasang: tidak pura-pura disetujui', !!susunPutusPersetujuan(m.id, true, '', W(2)).tolak);
  ssPasangBatalNota(bnSusun); var s = susunPutusPersetujuan(m.id, true, '', W(2)); cek('G5 owner menyetujui: persetujuan + nota batal di satu kiriman, kantong dicabut', s.dokumen && s.dokumen[0].data.status === 'disetujui' && s.dokumen.some(function (x) { return x.koleksi === 'penjualan' && x.data.dibatalkan === true; }) && (s.hapus || []).length === 1, s);
  var t = susunPutusPersetujuan(m.id, false, 'Sudah dibawa pulang', W(2)); cek('G6 owner menolak: notanya tetap', t.dokumen && t.dokumen.length === 1 && t.dokumen[0].data.status === 'ditolak', t);
  cek('G7 papan owner menjelaskan akibatnya, tidak ikut sekaligus', (function () { var x = ssPersetujuan(new Date(T0)).menunggu[0]; return x && x.sekaligus !== true && /langsung dibatalkan/.test(x.saran || x.arti || J(x)); })(), ssPersetujuan(new Date(T0)).menunggu[0]);
});

// ---------- H · owner diberi tahu ----------
blok('H', function () {
  var PN = __modul.exports.pesanNotif; var a = PN({ tindakan: 'uangKeluar', jenis: 'toko', teks: 'Plastik', nominal: 80000, dari: 'Jaga Sore', tungguIzin: true, status: 'menunggu' }, 'x');
  cek('H1 notifikasi HP owner: LEWAT BATAS di judul, rupiahnya di isi', a && /LEWAT BATAS/.test(a.judul) && /Rp80\.000/.test(a.isi), a);
  cek('H2 titipan biasa tidak disebut lewat batas', !/LEWAT/.test(PN({ tindakan: 'uangKeluar', jenis: 'toko', nominal: 1000, status: 'menunggu' }, 'x').judul));
  cek('H3 yang dalam batas tidak membunyikan HP owner', PN({ tindakan: 'uangKeluar', status: 'disetujui', dalamBatas: true, nominal: 1000 }, 'x') === null);
  cek('H4 minta batal & nota dibatalkan punya judul sendiri', /batalkan nota/i.test(PN({ tindakan: 'batalNota', teks: 'x', status: 'menunggu' }, 'x').judul) && /dibatalkan/i.test(PN({ tindakan: 'kabarToko', jenis: 'batalNota', teks: 'x', status: 'menunggu' }, 'x').judul));
});
print(JSON.stringify({ hasil: hasil, kirim: kirim }));
"""


def bundel(teks):
    js = bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)
    return js + '\nvar __modul = { exports: {} }; (function (module) {\n' + teks[PSN] + '\n})(__modul);\n'


def jalankan(teks):
    js = "Date.now = function () { return Date.parse('2026-10-09T03:00:00Z'); };\n" + bundel(teks) + '\nvar KOTAK = ' + json.dumps(UL.kotak()) + ';\n' + SKENARIO
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    try: r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'))
    finally: os.unlink(p)
    if r.returncode != 0 or not r.stdout.strip(): return None, [], (r.stderr or r.stdout).strip()[-900:]
    o = json.loads(r.stdout.strip().splitlines()[-1]); return o['hasil'], o['kirim'], ''


def periksa_server(kirim, rules):
    """Tiap kiriman yang disusun aplikasi, dinilai model firestore.rules pada jamnya: boleh menurut aplikasi = diterima server, dan access call-nya muat."""
    h = []; M = RM.Rules(rules)
    for k in kirim:
        jam = P.TS(P.JAM_UJI_V7.ms + int(k['menit'] * 60000)); db = dict(P.DB_UJI_V7); akses = dict(db['aksesAkun/uid-uji-b'])
        if k['peran'] == 'karyawan': akses['peran'] = 'karyawan'
        db['aksesAkun/uid-uji-b'] = akses; db['aturanToko/peran'] = {'batasStaf': k['batas']}
        for o in k['ops']:
            if o['lama'] is not None: db[o['koleksi'] + '/' + o['id']] = o['lama']
        db = {a: b for a, b in db.items() if b is not None}
        x = RM.nilai_batch(M, [{'op': o['op'], 'koleksi': o['koleksi'], 'id': o['id'], 'data': o['data']} for o in k['ops']], P.AKUN_UJI['staf'], db, jam)
        salah = [o['koleksi'] + ' ' + o['op'] for o, t in zip(k['ops'], x['tiap']) if not t.boleh]
        beda = sum(len(set(t.jalur)) for t in x['tiap']) + 1   # dokumen yang sama dalam satu penilaian dibaca sekali oleh server (cache); + 1 baris jejak kiriman
        h.append({'nama': 'server menerima: ' + k['nama'], 'ok': k['aplikasi'] and x['boleh'] and beda <= 20, 'ket': (k['sebab'] or '') + ' ' + ', '.join(salah) + ' · %d access call' % beda})
        h.append({'nama': 'access call hitungan aplikasi ≥ hitungan server: ' + k['nama'], 'ok': k['accessCall'] >= beda, 'ket': '%s vs %s · %s' % (k['accessCall'], beda, [sorted(set(t.jalur)) for t in x['tiap']])})
    return h


def periksa_statis(t):
    h = []
    def ok(nama, benar, ket=''): h.append({'nama': 'pasang: ' + nama, 'ok': bool(benar), 'ket': ket})
    ok('app.js memberi batas & jumlah sehari ke penjaga kiriman, dan penyusun batal nota ke papan Persetujuan', '{ batasStaf: Object.assign({}, ssBatasStaf(), { sudah: tpSudahDalamBatas }) }' in t[APP] and 'ssPasangBatalNota(bnSusun)' in t[APP])
    ok('tablet: dalam batas langsung, lewat batas memilih dulu, tanya owner bertanda tungguIzin', 'const L = TP.tpSusunLangsung(d, ak(), w, ssBatasStaf());' in t[TPP] and "if (L.lewat && L.lewat.pakai) return set({ tp: Object.assign(draf(), { lewat: true }), kabar: '' });" in t[TPP] and 'Object.assign({}, d, { tungguIzin: true })' in t[TPP])
    ok('Jual: tombol batal nota untuk Penjaga laci hanya di nota hari ini, dua ketukan', "(bnBolehStaf() && o.tanggal === hariIniIso(s.sekarang))" in t[JL] and "if (sendiri && !b.yakin) return set({ bnBuka: Object.assign({}, b, { yakin: true }), kabar: '' });" in t[JL])
    ok('Jual: nota yang ternyata harus ditanyakan benar-benar jadi permintaan ke owner', 'const sendiri = B.sendiri && !b.paksaTanya;' in t[JL])
    ok('Menu owner: kartu batas + batas orang baru dalam satu tombol simpan', "S.susunBatasStaf(" in t[MN] and 'data-aksi="bsSimpan"' in t[MN] and "'orangBaru'" in t[MN] and '${gambarBatasStaf(s)}' in t[MN])
    ok('Uang owner: yang lewat batas disebut belum diambil', 'LEWAT BATAS' in t[UG] and 'uangnya belum diambil' in t[UG])
    ok('hapus oleh bukan-owner: satu baris jejak, tanpa batu nisan', "    if (!owner) return;" in t[FB] and ', H); b.set(doc(db, KOLEKSI_LOG' in t[FB])
    return h


def baca_semua(): return {p: open(os.path.join(AKAR, p), encoding='utf-8').read() for p in MODUL + [x for x in STATIS if x not in MODUL]}


def periksa(t, diam=False):
    h, kirim, galat = jalankan(t)
    if h is None:
        if not diam: print('GAGAL: jsc tidak jalan —', galat)
        return False
    h += periksa_server(kirim, t[RULES]) + periksa_statis(t); gagal = [x for x in h if not x['ok']]
    if not diam:
        for x in gagal: print('   ✗ ' + x['nama'] + ' → ' + str(x['ket'])[:700])
        print('BATAS PENJAGA: %d lulus · %d gagal' % (len(h) - len(gagal), len(gagal)))
    return not gagal


MUTASI = [
    ('teks angka tidak jelas ditebak', SL, "return null;\n  const n = Number(t.replace(/[. ]/g, ''));", "return 0;\n  const n = Number(t.replace(/[. ]/g, ''));"),
    ('batas sekali boleh lebih besar dari sehari', SL, "if (o.sekali > o.sehari) return", "if (false) return"),
    ('batas sekali tidak ditagih', TPL, "Math.min(sekali, sehari - sudah)", "sehari - sudah"),
    ('jumlah sehari tidak dihitung', TPL, "const sudah = tpSudahDalamBatas(jenis, nama, iso);", "const sudah = 0;"),
    ('kasbon semua orang satu jatah', TPL, "(!kas || kunciPelanggan(m.namaPegawai || '') === k)", "true"),
    ('dalam batas tanpa menulis uangnya', TPL, "return { dokumen: [{ koleksi: 'persetujuan', data: minta }, uang], patch: { kabar: 'Tercatat", "return { dokumen: [{ koleksi: 'persetujuan', data: minta }], patch: { kabar: 'Tercatat"),
    ('bayar bon pemasok ikut langsung', TPL, "TP_JENIS_BATAS = ['toko', 'karyawan', 'kasbon']", "TP_JENIS_BATAS = ['toko', 'karyawan', 'kasbon', 'bayarBon']"),
    ('uang yang menunggu izin bertanggal saat ditanyakan', TPL, "const tgl = m.tungguIzin === true ? w.tanggal :", "const tgl = false ? w.tanggal :"),
    ('lewat batas ikut setujui sekaligus', SL, "Object.assign(b, { teks: 'LEWAT BATAS · ' + b.teks, sekaligus: false,", "Object.assign(b, { teks: 'LEWAT BATAS · ' + b.teks,"),
    ('penjaga kiriman tidak menagih jumlah sehari', AK, "if (sudah + d.nominal > (Number(kas ? BT.kasbon : BT.sehari) || 0))", "if (false)"),
    ('penjaga kiriman menerima uang tanpa persetujuannya', AK, "|| !m || m.data.dalamBatas !== true || m.data.nominal !== d.nominal ||", "|| (m && m.data.nominal !== d.nominal) || (!m && false) || (m || (m = { data: { jenis: kas ? 'kasbon' : 'toko' } }), false) ||"),
    ('batal nota tanpa batas menit', BN, ": umurNota(mulai, kini) > menit * 60000 ?", ": false ?"),
    ('batal nota buatan orang lain', BN, "rows.some((p) => String(p.olehUid || '') !== uid)", "false"),
    ('batal nota sesudah laci dihitung', BN, "|| cacheMentah('persetujuan').some(lacikah)", ""),
    ('batal nota tanpa kabar ke owner', BN, "return { dokumen: r.dokumen.concat([{ koleksi: 'persetujuan', data: kabar }]), hapus,", "return { dokumen: r.dokumen, hapus,"),
    ('nota panjang tidak ditanyakan (ditolak server)', BN, "if ((r.dokumen.length + hapus.length) * 2 + 2 > BATAS_KIRIM_STAF)", "if (false)"),
    ('menyetujui minta batal tanpa membatalkan notanya', SL, "}].concat(B.dokumen || []), hapus: B.hapus || []", "}], hapus: B.hapus || []"),
    ('notifikasi HP tidak menyebut lewat batas', PSN, "d.tungguIzin === true ? 'LEWAT BATAS", "false ? 'LEWAT BATAS"),
    ('rules: batal nota dicabut (aplikasi mengira boleh)', RULES, " || (stafBatalNota(['ben']) && tglStaf('tanggal'));", ";"),
    ('rules: uang laci dicabut (aplikasi mengira boleh)', RULES, " || (stafUangBatas(['ben', 'karyawan']) && tglStaf('tanggal'));", ";"),
    ('rules: kantong tidak bisa dicabut', RULES, " || stafCabutKantong(['ben']);", ";"),
    ('tombol batal penjaga dibandingkan dengan objek hari ini', JL, "o.tanggal === hariIniIso(s.sekarang)", "o.tanggal === L.hariIni(s)"),
]


def main():
    asli = baca_semua()
    if '--kontrol' not in sys.argv: return 0 if periksa(asli) else 1
    def satu(m):
        nama, berkas, lama, baru = m
        if lama not in asli[berkas]: return 'KONTROL BASI: ' + nama, False
        t = dict(asli); t[berkas] = asli[berkas].replace(lama, baru); ok = not periksa(t, diam=True)
        return ('BERBUNYI ' if ok else 'DIAM!!   ') + nama, ok
    with ThreadPoolExecutor(3) as ex: H = list(ex.map(satu, MUTASI))
    for x, _ in H: print(x)
    lolos = [x for x, ok in H if not ok]; utuh = periksa(asli, diam=True)
    print('KONTROL %s %d/%d%s' % ('LULUS' if not lolos and utuh else 'GAGAL', len(H) - len(lolos), len(H), '' if utuh else ' · salinan utuh tidak lulus')); return 0 if not lolos and utuh else 3


if __name__ == '__main__': sys.exit(main())
