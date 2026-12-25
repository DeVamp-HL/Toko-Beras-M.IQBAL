#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_mulus_android_4.py — MULUS ANDROID PAKET 4 (kartu Kelancaran CPad 25 Des 2026: 1.101 tersendat, 995 "macet", penyebab skrip 96%).
Sebab terukur: tiap kabar server (satu nota = 2–3 kabar) membaca ulang SELURUH koleksi & membuang semua ingatan hitungan, walau isinya sama persis; lonceng, halaman
cek bon, dan kabar toko dihitung tepat saat kasir mengetuk; tombol Antar & Titipan menyisir 14.200 baris penjualan di tiap gambar layar Jual.
  · BACA KOLEKSI (data/baca-koleksi.js, snapshot Firestore tiruan): kabar pertama dibaca penuh; pengakuan server (cap jam server terisi, tanda antre hilang) =
    berubah false & objeknya tetap; satu dokumen berubah = satu data() saja; urutan & isi = baca ulang penuh sesudah 300 langkah acak; catatan perubahan yang
    bolong → baca penuh.
  · INGATAN: kabar koleksi ringan (persetujuan, struk, …) hanya membasikan hitungan yang membacanya; kabar penjualan membiarkan yang tidak membacanya; tanda server
    (menunggu server / salinan perangkat) membasikan pembacanya; rak Jual TIDAK membaca satu pun koleksi ringan (syarat versiIsi).
  · SAMA DENGAN HITUNG ULANG: langit-langit stok = mesin (stokMaksJalur) untuk semua merek & kemasan dengan keranjang + struk parkir; baris per nota, daftar antar,
    titipan, karung tertinggal, tugas staf, ringkasan cek bon = tanpa ingatan.
  · PEKERJAAN LATAR (inti/luang.js, jam tiruan): digabung, menunggu jari diam, satu langkah per giliran, batas paling lambat, renggang & mendesak, galat tidak memutus.
  · STATIS: sambungannya di firebase.js & app.js.

    python3 alat-uji/uji_mulus_android_4.py            → N lulus · 0 gagal
    python3 alat-uji/uji_mulus_android_4.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import modul_es  # noqa: E402
import uji_layar_mulus as ULM  # noqa: E402

TK, BC, LU, FB, AP = 'baru/js/data/toko.js', 'baru/js/data/baca-koleksi.js', 'baru/js/inti/luang.js', 'baru/js/data/firebase.js', 'baru/js/app.js'
JL, AJ, AB, WB, BP, TS = ('baru/js/layar/' + x + '.js' for x in ('jual-logika', 'antar-logika', 'ambil-logika', 'wadah-bernama-logika', 'bon-publik-logika', 'tugas-staf-logika'))
MODUL = [BC, JL, AJ, AB, WB, BP, TS]

SKENARIO = r"""
__KINI = new __DateAsli(JAM).getTime();
var D = __E['baru/js/data/toko.js'], F = __E['baru/js/inti/format.js'], BK = __E['baru/js/mesin/beku.js'], R = __E['baru/js/data/baca-koleksi.js'];
var L = __E['baru/js/layar/jual-logika.js'], AJ = __E['baru/js/layar/antar-logika.js'], AB = __E['baru/js/layar/ambil-logika.js'], WB = __E['baru/js/layar/wadah-bernama-logika.js'],
  BP = __E['baru/js/layar/bon-publik-logika.js'], TS = __E['baru/js/layar/tugas-staf-logika.js'];
var __n = {}; ['hitungStokKarungPerMerk', 'hitungStokKemasan', 'hitungStokBahanLiteran'].forEach(function (f) { var asli = BK[f]; BK[f] = function () { __n[f] = (__n[f] || 0) + 1; return asli.apply(this, arguments); }; });
__sambungSemua();
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) D.pasok(n, CAD[n]); });
D.setelSumber('firestore', '');
var J = JSON.stringify, H = { cek: [] };
function ok(nama, syarat, ket) { H.cek.push({ nama: nama, ok: !!syarat, ket: syarat ? '' : String(ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket))).slice(0, 500) }); }
var acak = (function () { var x = 11; return function () { x = (Math.imul(x, 1103515245) + 12345) | 0; return ((x >>> 8) & 0xffffff) / 0x1000000; }; })();

// ================= 1. BACA KOLEKSI =================
var nBaca = 0;
function cap(ms) { return ms === null ? null : { toMillis: function () { return ms; }, seconds: ms / 1000 }; }
/** Koleksi server tiruan: peta id → { isi, tunda }. snap() = QuerySnapshot tiruan; docChanges = beda terhadap snap sebelumnya (added / modified / removed; tanda saja = metadata). */
function koleksiTiruan() {
  var kini = {}, lalu = null;
  return { isi: kini, snap: function (bolong) {
    var ids = Object.keys(kini).sort(); var salin = {}; ids.forEach(function (id) { salin[id] = { isi: kini[id].isi, tunda: !!kini[id].tunda }; });
    var dok = function (id, s) { return { id: id, metadata: { hasPendingWrites: s.tunda }, data: function () { nBaca++; return Object.assign({}, s.isi); } }; };
    var D0 = lalu; lalu = salin; var daftar = ids.map(function (id) { return dok(id, salin[id]); });
    return { size: ids.length, forEach: function (f) { daftar.forEach(f); }, docs: daftar, metadata: { fromCache: false }, docChanges: function (o) { var c = [];
      ids.forEach(function (id) { if (!D0 || !D0[id]) { c.push({ type: 'added', doc: dok(id, salin[id]) }); return; }
        if (D0[id].isi !== salin[id].isi) c.push({ type: 'modified', doc: dok(id, salin[id]) }); else if (D0[id].tunda !== salin[id].tunda && o && o.includeMetadataChanges) c.push({ type: 'modified', doc: dok(id, salin[id]) }); });
      Object.keys(D0 || {}).forEach(function (id) { if (!salin[id]) c.push({ type: 'removed', doc: dok(id, D0[id]) }); });
      if (!bolong) return c; var i0 = c.findIndex(function (x) { return x.type !== 'modified'; }); return c.filter(function (x, i) { return i !== i0; }); } }; } };
}
var tanda = function (id, x) { return { koleksi: 'penjualan', id: id, ringkas: String(x.nama) }; };
(function () {
  var K = koleksiTiruan(); for (var i = 0; i < 40; i++) K.isi['d' + (100 + i)] = { isi: { id: i, nama: 'b' + i, capServer: cap(1000 + i) } };
  var baca = R.pembacaKoleksi(tanda); nBaca = 0; var a = baca(K.snap());
  ok('baca: kabar pertama = semua dokumen, capServer dikupas ke peta samping', a.berubah && a.daftar.length === 40 && nBaca === 40 && a.daftar[3].capServer === undefined && a.cap.d103 === 1003 && a.tunda.length === 0, [a.berubah, nBaca, a.cap.d103]);
  var tetap = a.daftar[5];
  // tulisan perangkat ini: cap jam server belum terisi, menunggu server
  K.isi.d200 = { isi: { id: 200, nama: 'nota', capServer: null }, tunda: true }; nBaca = 0; var b = baca(K.snap());
  ok('baca: catatan baru dari perangkat ini — hanya SATU dokumen dibaca, masuk antrean', b.berubah && nBaca === 1 && b.daftar.length === 41 && b.daftar[40].nama === 'nota' && b.tunda.length === 1 && b.tunda[0].id === 'd200' && b.daftar[5] === tetap, [b.berubah, nBaca, b.tunda]);
  var nota = b.daftar[40];
  K.isi.d200 = { isi: { id: 200, nama: 'nota', capServer: cap(9000) }, tunda: false }; nBaca = 0; var c = baca(K.snap());
  ok('baca: PENGAKUAN server (isi sama, cap jam terisi, antrean kosong) = tidak berubah', c.berubah === false && c.daftar === null && nBaca === 1 && c.tunda.length === 0 && c.cap.d200 === 9000, [c.berubah, nBaca, c.tunda, c.cap.d200]);
  nBaca = 0; var d = baca(K.snap());
  ok('baca: kabar tanpa perubahan apa pun (salinan perangkat → jawaban server) = 0 dokumen dibaca', d.berubah === false && nBaca === 0, nBaca);
  K.isi.d105 = { isi: { id: 5, nama: 'diubah', capServer: cap(1005) } }; var e = baca(K.snap());
  ok('baca: isi berubah → objek baru, dokumen lain tetap objek yang sama', e.berubah && e.daftar[5].nama === 'diubah' && e.daftar[40] === nota, [e.berubah, e.daftar && e.daftar[5]]);
  delete K.isi.d110; var f = baca(K.snap());
  ok('baca: dokumen dihapus → hilang dari daftar & cap', f.berubah && f.daftar.length === 40 && f.cap.d110 === undefined && !f.daftar.some(function (x) { return x.id === 10; }), f.daftar && f.daftar.length);
  // 300 langkah acak = baca ulang penuh
  var beda = '', nTetap = 0; var kini = f.daftar;
  for (var s = 0; s < 300 && !beda; s++) { var r = acak(); var ids = Object.keys(K.isi); var id = ids[Math.floor(acak() * ids.length)];
    if (r < 0.3) K.isi['n' + (1000 + s)] = { isi: { id: 1000 + s, nama: 'n' + s, capServer: null }, tunda: true };
    else if (r < 0.5) K.isi[id] = { isi: Object.assign({}, K.isi[id].isi, { nama: 'u' + s }), tunda: acak() < 0.5 };
    else if (r < 0.75) K.isi[id] = { isi: Object.assign({}, K.isi[id].isi, { capServer: cap(5000 + s) }), tunda: false };
    else if (r < 0.9 && ids.length > 5) delete K.isi[id];
    var g = baca(K.snap(acak() < 0.1)); if (g.berubah) kini = g.daftar; else nTetap++;
    var penuh = Object.keys(K.isi).sort().map(function (i2) { var x = Object.assign({}, K.isi[i2].isi); delete x.capServer; return x; });
    var tt = Object.keys(K.isi).sort().filter(function (i2) { return K.isi[i2].tunda; });
    if (J(kini) !== J(penuh)) beda = 'isi langkah ' + s; else if (J(g.tunda.map(function (x) { return x.id; })) !== J(tt)) beda = 'antrean langkah ' + s + ' ' + J(g.tunda.map(function (x) { return x.id; })) + ' vs ' + J(tt); }
  ok('baca: 300 langkah acak (tambah, ubah, akui, hapus, catatan perubahan bolong) = baca ulang penuh; sebagian besar pengakuan tidak berbunyi', !beda && nTetap >= 60, beda || nTetap);
})();

// ================= 2. INGATAN PER KOLEKSI =================
(function () {
  var c = { stok: 0, setuju: 0, wadah: 0, tanda: 0 };
  var stok = function () { return D.ingatPerVersi('u4|stok', function () { c.stok++; return D.ambilPenjualan().length; }); };
  var setuju = function () { return D.ingatPerVersi('u4|setuju', function () { c.setuju++; return D.cacheMentah('persetujuan').length; }); };
  var wadah = function () { return D.ingatPerVersi('u4|wadah', function () { c.wadah++; return D.ambilWadahLiteran().length; }); };
  var td = function () { return D.ingatPerVersi('u4|tanda', function () { c.tanda++; return D.dokTertunda('penjualan', 'x1') + '|' + D.koleksiDariCache('penjualan'); }); };
  var semua = function () { return [stok(), setuju(), wadah(), td()]; }; semua();
  var vi = D.versiIsi(); D.pasok('persetujuan', D.cacheMentah('persetujuan').concat([{ id: 'u4', tindakan: 'pesan' }])); var s1 = setuju(); semua();
  ok('ingatan: kabar permintaan ke owner — hanya pembacanya dihitung ulang (segar), stok & wadah tetap, rak tidak basi', c.setuju === 2 && c.stok === 1 && c.wadah === 1 && s1 === D.cacheMentah('persetujuan').length && D.versiIsi() === vi, [c, vi, D.versiIsi()]);
  D.pasok('strukKeluar', D.ambilStrukKeluar().slice()); D.pasok('jagaLog', []); semua();
  ok('ingatan: struk keluar & absen jaga tidak membasikan apa pun di sini', c.stok === 1 && c.setuju === 2 && c.wadah === 1, c);
  D.pasok('penjualan', D.ambilPenjualanSemua().slice()); semua();
  ok('ingatan: nota baru — yang membaca penjualan dihitung ulang, wadah & permintaan tetap; rak basi (versiIsi naik)', c.stok === 2 && c.wadah === 1 && c.setuju === 2 && D.versiIsi() > vi, [c, vi, D.versiIsi()]);
  D.pasok('wadahLiteran', D.ambilWadahLiteran().slice()); semua();
  ok('ingatan: koleksi yang tidak dilacak (wadah literan) membuang semuanya', c.stok === 3 && c.wadah === 2 && c.setuju === 3, c);
  var n0 = c.tanda, t0 = td(); D.setelTertunda('penjualan', ['x1']); var t1 = td(); D.setelTertunda('penjualan', ['x1']); td(); var n2 = c.tanda; D.setelDariCache('penjualan', true); var t3 = td(); semua();
  ok('ingatan: tanda server (menunggu server / salinan perangkat) membasikan pembacanya saja, dan hanya bila tandanya berubah', t0 === 'false|false' && t1 === 'true|false' && n2 === n0 + 1 && t3 === 'true|true' && c.stok === 3, [t0, t1, t3, c]);
  D.setelTertunda('penjualan', []); D.setelDariCache('penjualan', false);
})();

// ================= 3. RAK & LANGIT-LANGIT =================
var s0 = Object.assign(L.keadaanAwal(), { sekarang: new Date() }); L.sinkronKeranjang(s0);
var r0 = L.susunRak(s0); var isi = function (chip, n, s) { var m = L.masukkan(Object.assign({}, s, { pilih: chip }), n); return m.keranjang ? Object.assign({}, s, { keranjang: m.keranjang, urutBaris: m.urutBaris }) : s; };
var ada = function (d) { return (d || []).filter(function (c) { return c.sisa >= 2; })[0]; };
var s1 = s0; ['karung', 'kemasan', 'literan'].forEach(function (j) { var c = ada(r0[j]); if (c) s1 = isi(c, 1, s1); });
var sP = Object.assign({}, s1, L.parkir(s1)); L.sinkronKeranjang(sP); var s2 = sP; ['karung', 'kemasan'].forEach(function (j) { var c = ada(L.susunRak(s2)[j]); if (c) s2 = isi(c, 1, s2); }); L.sinkronKeranjang(s2);
ok('rak: bahan uji lengkap (keranjang & struk parkir terisi)', s1.keranjang.length >= 2 && (s2.antrean || []).length === 1 && s2.keranjang.length >= 1, [s1.keranjang.length, (s2.antrean || []).length, s2.keranjang.length]);
(function () {
  var baca = {}; [s0, s1, s2, Object.assign({}, s2, { pelanggan: 'Bu Contoh' })].forEach(function (s, i) { L.sinkronKeranjang(s); D.setelIngatan({}); D.ingatPerVersi('u4|rak' + i, function () { return L.susunRak(s).karung.length; }); D.isiIngatan()['u4|rak' + i].baca.forEach(function (c) { baca[c] = 1; }); });
  ok('rak Jual tidak membaca satu pun koleksi ringan (syarat versiIsi tidak naik oleh kabarnya)', Object.keys(baca).filter(function (c) { return c !== 'penjualan'; }).length === 0 && baca.penjualan === 1, baca);
})();
(function () {
  L.sinkronKeranjang(s2); var el = { value: '50' }, asliEl = document.getElementById; document.getElementById = function (id) { return id === 'jualKarungBerat' ? el : asliEl.call(document, id); }; var beda = [], n = 0;
  Object.keys(BK.hitungStokKarungPerMerk()).forEach(function (m) { [50, 25].forEach(function (b) { el.value = String(b); n++; var a = BK.stokMaksJalur('karung', m), z = L.stokMaks('karung', m, b); if (a !== z) beda.push([m, b, a, z]); }); });
  Object.keys(BK.hitungStokKemasan()).forEach(function (k) { n++; var a = BK.stokMaksJalur('kemasan', k), z = L.stokMaks('kemasan', k); if (a !== z) beda.push([k, a, z]); }); document.getElementById = asliEl;
  ok('langit-langit stok = mesin beku untuk semua merek & kemasan, dengan keranjang + struk parkir', n >= 6 && !beda.length && L.stokMaks('karung', 'tidak ada', 50) === BK.stokMaksJalur('karung', 'tidak ada') && L.stokMaks('karung', '') === null, [n, beda.slice(0, 4)]);
  D.setelIngatan({}); L.susunRak(s2); __n = {}; D.pasok('persetujuan', D.cacheMentah('persetujuan').slice()); L.susunRak(s2);
  ok('rak disusun ulang sesudah kabar permintaan ke owner: 0 hitungan buku stok', !__n.hitungStokKarungPerMerk && !__n.hitungStokKemasan && !__n.hitungStokBahanLiteran, __n);
  __n = {}; D.pasok('penjualan', D.ambilPenjualanSemua().slice()); L.susunRak(s2);
  ok('rak sesudah nota baru: tiap buku stok dihitung SEKALI (dulu sekali per chip)', __n.hitungStokKarungPerMerk === 1 && __n.hitungStokKemasan === 1, __n);
})();

// ================= 4. SAMA DENGAN HITUNG ULANG =================
(function () {
  var P = D.ambilPenjualanSemua(); var iso = F.hariIniIso(new Date()); var trx = {}; P.forEach(function (p) { trx[String(p.trxId || '')] = 1; }); var beda = 0;
  Object.keys(trx).concat(['tidak-ada']).forEach(function (t) { if (J(D.barisNota(t)) !== J(P.filter(function (p) { return String(p.trxId || '') === t; }))) beda++; });
  ok('baris per nota = menyisir seluruh penjualan (' + Object.keys(trx).length + ' nota)', beda === 0 && Object.keys(trx).length > 3, beda);
  // surat jalan & titipan yang menunjuk nota sungguhan (berlaku, dibatalkan) dan nota yang tidak ada
  var tr = Object.keys(trx).filter(Boolean).slice(0, 2); var batalId = 'u4-batal'; D.pasok('penjualan', P.concat([Object.assign({}, P[0], { id: 870001, trxId: batalId, dibatalkan: true })]));
  D.pasok('suratJalan', tr.concat([batalId, 'hilang']).map(function (t, i) { return { id: 'sj' + i, noSJ: 'SJ-' + i, trxIdJual: t, status: 'berangkat', tanggal: iso, jam: '08:0' + i, namaPelanggan: 'Bu Contoh', bayarDiTempat: i === 0, tagihRp: 50000, baris: [] }; }));
  D.pasok('ambilBarang', tr.concat([batalId]).map(function (t, i) { return { id: 'ab' + i, trxId: t, jenis: 'titip', nama: 'Pak Contoh', tanggal: iso, jam: '09:0' + i, isi: [{ idBaris: 'b' + i, jenis: 'karung', nama: 'Beras Contoh', jumlah: 2, satuan: 'karung' }] }; }));
  var sama = function (f) { var a = J(f()), b = J(D.tanpaIngatan(f)); return a === b ? '' : a.slice(0, 200) + ' ≠ ' + b.slice(0, 200); };
  var aj = sama(function () { return AJ.ajDaftar(iso, ''); }), aj2 = sama(function () { return AJ.ajDaftar(iso, 'SJ-1'); }); var A = AJ.ajDaftar(iso, '');
  ok('antar: daftar surat jalan = hitung ulang (dengan & tanpa saringan), 4 surat terbaca, saringan nomor = 1', !aj && !aj2 && A.semua.length === 4 && AJ.ajDaftar(iso, 'SJ-1').semua.length === 1, [aj, aj2, A.semua.length]);
  var T = AB.abDaftar(); ok('titipan: = hitung ulang; titipan nota yang dibatalkan tidak tampil', !sama(AB.abDaftar) && T.length === 2, [sama(AB.abDaftar), T.length]);
  ok('karung tertinggal di belakang wadah = hitung ulang', !sama(WB.wbKarungTertinggal), sama(WB.wbKarungTertinggal));
  var AK = { jenis: 'aktif', peran: 'penjagaLaci', nama: 'Ben', uid: 'u-tab', operatorId: 'o1' }, AK2 = { jenis: 'aktif', peran: 'karyawan', nama: 'Staf', uid: 'u-tab', operatorId: 'o2' };
  var k = new Date(); var t1 = J(TS.tsTugas(k, AK)), t2 = J(D.tanpaIngatan(function () { return TS.tsTugas(k, AK); })), t3 = J(TS.tsTugas(k, AK2)), t4 = J(D.tanpaIngatan(function () { return TS.tsTugas(k, AK2); }));
  ok('tugas staf = hitung ulang, dan orang lain di tablet yang sama mendapat tugasnya sendiri', t1 === t2 && t3 === t4, [t1.slice(0, 160), t2.slice(0, 160)]);
  var w = { kini: '2026-12-25T03:00:00.000Z' }; var buat = BP.bpPerluBuat(k, w, 15, function (n) { var b = []; for (var i = 0; i < n; i++) b.push(Math.floor(acak() * 256)); return b; }); D.pasok('bonPublik', buat.map(function (d, i) { return Object.assign({}, d.data, i % 2 ? {} : { sisa: 1 }); }));
  var tulis = BP.bpPerluTulis(k, w); var satu = BP.bpSemua().map(function (d) { return BP.bpRingkas(d.kunci || d.nama, k); });
  ok('cek bon: ringkasan yang ditulis ulang = ringkasan yang dihitung satu per satu, hanya yang isinya beda', buat.length >= 1 && tulis.length === Math.ceil(buat.length / 2) && tulis.every(function (d) { var R1 = satu.filter(function (x) { return x && x.kunci === d.data.kunci; })[0]; return R1 && R1.sisa === d.data.sisa && J(R1.nota) === J(d.data.nota) && J(R1.riwayat) === J(d.data.riwayat); }), [buat.length, tulis.length]);
})();
print('@@HASIL@@' + J(H));
"""

# pekerjaan latar: jam, setTimeout, requestIdleCallback, dan ketukan tiruan
LATAR = r"""
var __t = 1000000, __antre = [], __no = 0, __ketuk = null; Date.now = function () { return __t; };
var setTimeout = function (f, ms) { __no++; __antre.push({ no: __no, pada: __t + (ms || 0), f: f }); return __no; }; var clearTimeout = function (n) { __antre = __antre.filter(function (x) { return x.no !== n; }); };
var requestIdleCallback = function (f) { return setTimeout(f, 1); }; var console = { error: function () { __galat++; } }; var __galat = 0;
var document = { addEventListener: function (n, f) { if (n === 'pointerdown') __ketuk = f; } };
var maju = function (ms) { var akhir = __t + ms; while (true) { var c = __antre.filter(function (x) { return x.pada <= akhir; }).sort(function (a, b) { return a.pada - b.pada || a.no - b.no; })[0]; if (!c) break; __antre = __antre.filter(function (x) { return x !== c; }); __t = Math.max(__t, c.pada); c.f(); } __t = akhir; };
"""
LATAR_UJI = r"""
var H = { cek: [] }; var ok = function (n, s, k) { H.cek.push({ nama: n, ok: !!s, ket: s ? '' : JSON.stringify(k === undefined ? '' : k).slice(0, 300) }); };
(function () { var log = []; var minta = pekerjaanLuang(function () { return [function () { log.push('a' + __t); }, function () { log.push('b' + __t); }]; }, { jeda: 1000, diam: 500, paling: 5000 });
  minta(); maju(400); minta(); maju(400); minta(); maju(900); var belum = log.length; maju(300); ok('latar: kabar beruntun digabung — satu kali kerja sesudah jeda tenang, dua langkah di giliran terpisah', belum === 0 && log.length === 2 && log[0].slice(1) !== log[1].slice(1), [belum, log]); })();
(function () { var log = []; var minta = pekerjaanLuang(function () { return [function () { log.push(__t); }]; }, { jeda: 100, diam: 1000, paling: 5000 }); maju(3000);
  minta(); var mulai = __t; for (var i = 0; i < 8; i++) { __ketuk(); maju(300); } var selama = log.length; maju(1200); ok('latar: menunggu jari diam', selama === 0 && log.length === 1, [selama, log.length]);
  minta(); mulai = __t; for (i = 0; i < 30 && log.length < 2; i++) { __ketuk(); maju(300); } ok('latar: jari tidak pernah diam → tetap jalan paling lambat ±5 detik', log.length === 2 && log[1] - mulai >= 4500 && log[1] - mulai <= 5600, [log.length, log[1] - mulai]); })();
(function () { var log = []; var minta; minta = pekerjaanLuang(function () { return [function () { log.push('1'); if (log.length === 1) minta(); }, function () { log.push('2'); }]; }, { jeda: 100, diam: 0, paling: 5000 });
  minta(); maju(2000); ok('latar: data berubah di tengah jalan → mulai ulang dari langkah pertama, langkah lama tidak diteruskan', log.join('') === '112', log); })();
(function () { var log = []; __galat = 0; var minta = pekerjaanLuang(function () { return [function () { throw new Error('x'); }, function () { log.push('lanjut'); }]; }, { jeda: 10, diam: 0 }); minta(); maju(500); ok('latar: galat satu langkah tidak memutus langkah berikutnya', log.length === 1 && __galat === 1, [log, __galat]); })();
(function () { var log = []; var minta = pekerjaanLuang(function () { return [function () { log.push(__t); }]; }, { jeda: 100, diam: 0, paling: 60000, renggang: 10000 });
  minta(); maju(500); minta(); maju(5000); var tahan = log.length; maju(6000); var kedua = log.length; minta(); maju(200); var tahan2 = log.length; minta(true); maju(300);
  ok('latar: renggang menahan pekerjaan yang baru saja selesai, mendesak melewatinya', tahan === 1 && kedua === 2 && tahan2 === 2 && log.length === 3 && log[1] - log[0] >= 10000, [tahan, kedua, tahan2, log.length]); })();
print('@@HASIL@@' + JSON.stringify(H));
"""


def _jsc(js):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([ULM.JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    b = [x for x in (r.stdout or '').split('\n') if x.startswith('@@HASIL@@')]
    return (json.loads(b[-1][9:]), '') if b else (None, ((r.stderr or '') + (r.stdout or ''))[-700:])


def berkas(p, ganti=None):
    s = open(os.path.join(AKAR, p), encoding='utf-8').read()
    for lama, baru in (ganti or {}).get(p, []):
        assert s.count(lama) >= 1, 'jangkar kontrol hilang: ' + p + ' · ' + lama[:80]
        s = s.replace(lama, baru, 1)
    return s


def latar(ganti=None):
    return _jsc(LATAR + re.sub(r'^export ', '', berkas(LU, ganti), flags=re.M) + LATAR_UJI)


def statis(ganti=None):
    fb, ap, out = berkas(FB, ganti), berkas(AP, ganti), []
    ok = lambda n, c: out.append({'nama': 'statis · ' + n, 'ok': bool(c), 'ket': ''})
    ok('firebase.js: tiap pendengar koleksi punya pembacanya sendiri, dan memori hanya diganti bila isinya berubah',
       'const dengarK = () => { const baca = pembacaKoleksi(' in fb and 'const B = baca(snap); const tunda = B.tunda;' in fb and 'if (B.berubah) pasok(k.nama, B.daftar);' in fb and 'pasok(k.nama, daftar)' not in fb)
    ok('firebase.js: jawaban server yang isinya sama tetap memperbarui antrean, tanda salinan, siap, dan gerbang katalog kasir',
       fb.find('setelTertunda(k.nama, tunda.map((t) => t.id));') < fb.find('if (B.berubah) pasok(k.nama, B.daftar);') < fb.find('else if (_kkDipasang) jadwalkanKatalog();') < fb.find('tandaiSiap(k.nama);\n      // dariCache'))
    ok('firebase.js: setelan per dokumen (akun staf) yang isinya sama tidak dikabarkan', 'if (!sama) pasok(p.nama, Object.keys(perDok[p.nama])' in fb and 'let pertama = true;' in fb)
    ok('app.js: pengingat lonceng dihitung langsung hanya sekali per akun & hari, sesudahnya di latar per langkah, nama orang ikut kunci ingatan',
       'const u = pgUntuk(a); if (_pgAda.untuk !== u) _pgAda = { untuk: u, isi: pengingatLoncengHitung(a) };' in ap and 'const pengingatDiLatar = pekerjaanLuang(' in ap and '.concat(opnameLangkah(), [() => opnamePenuh()' in ap
       and "+ '|' + (a.uid || '') + '|' + nama, () => ssPengingat(k, bahan || {" in ap and "setTimeout(() => segarkanPengingat(nama), 0);" in ap)
    ok('app.js: cek bon & kabar toko di latar, hanya oleh kabar yang menyangkut', "const sinkronCekBon = pekerjaanLuang(" in ap and "else if (nama === 'penjualan') kabarTokoDiLatar();" in ap and "if (!koleksiRingan(nama) || nama === BP.BP_KOLEKSI) sinkronCekBon();" in ap)
    return out


def layar(ganti=None):
    g = {k: v for k, v in (ganti or {}).items() if k not in (LU, FB, AP)} or None
    for f, pasang in (g or {}).items():
        t = berkas(f)
        for lama, _ in pasang: assert lama in t, 'jangkar kontrol hilang: ' + f + ' · ' + lama[:80]
    js, peta, urut = modul_es.bundel(MODUL, ULM.LINGKUNGAN, g)
    return _jsc(js + '\nvar CAD = ' + json.dumps(ULM.kotak()) + ';\nvar JAM = ' + json.dumps(ULM.JAM) + ';\n' + SKENARIO)


def semua(ganti=None):
    """ganti = kerusakan kontrol → hanya bagian yang memuat berkas rusak itu yang dijalankan (kontrol cepat)."""
    kena = set(ganti or {}); out = []
    if not ganti or kena - {LU, FB, AP}:
        H, e = layar(ganti); out += H['cek'] if H else [{'nama': 'JSC layar JATUH', 'ok': False, 'ket': e}]
    if not ganti or LU in kena:
        H, e = latar(ganti); out += H['cek'] if H else [{'nama': 'JSC latar JATUH', 'ok': False, 'ket': e}]
    if not ganti or kena & {FB, AP}: out += statis(ganti)
    return out


# (nama, {berkas: [(lama, baru)]})
RUSAK = [
    ('pengakuan server dianggap perubahan isi (cara lama)', {BC: [('if (lama !== undefined && hbSidik(lama) === hbSidik(x)) return;', '')]}),
    ('catatan perubahan yang bolong dipercaya', {BC: [('if (isi.size !== snap.size) { penuh(snap); berubah = true; }', '')]}),
    ('dokumen yang diakui server tetap di antrean', {BC: [('else tunda.delete(id);', '')]}),
    ('dokumen terhapus tertinggal di memori', {BC: [("if (c.type === 'removed') { if (isi.delete(id)) berubah = true;", "if (c.type === 'removed') { if (isi.size < 0) berubah = true;"), ('if (isi.size !== snap.size) { penuh(snap); berubah = true; }', '')]}),   # penjaga ukuran ikut dicabut: ia menutup kerusakan ini
    ('kabar koleksi ringan kembali membuang semua ingatan', {TK: [('if (!b) { _versiBerat += 1; return; }', '_versiBerat += 1; if (!b) return;')]}),
    ('kabar koleksi ringan tidak membasikan pembacanya', {TK: [('if (ada && ringanSama(ada))', 'if (ada)')]}),
    ('kabar penjualan tidak membasikan rak', {TK: [('if (!koleksiRingan(namaKoleksi)) _versiIsi += 1;', "if (!_bitKoleksi[namaKoleksi]) _versiIsi += 1;")]}),
    ('tanda menunggu server tidak membasikan pembacanya', {TK: [("export function dokTertunda(koleksi, id) { tandaiBaca('__tanda');", 'export function dokTertunda(koleksi, id) {'), ("export function koleksiDariCache(koleksi) { tandaiBaca('__tanda');", 'export function koleksiDariCache(koleksi) {')]}),
    ('langit-langit karung lupa struk parkir', {JL: [('const pegang = wzDiKeranjangAktif(jalur, kunci) + wzDiKeranjangParkir(jalur, kunci);', 'const pegang = wzDiKeranjangAktif(jalur, kunci);')]}),
    ('langit-langit karung selalu 50 kg', {JL: [('(parseFloat(berat) || 50) * 2) / 2)', '50 * 2) / 2)')]}),
    ('rak membaca permintaan ke owner', {JL: [('  const stokKemasan = ingatStokKemasan();\n  const hargaKemasan', "  const stokKemasan = ingatStokKemasan(); cacheMentah('persetujuan');\n  const hargaKemasan")]}),
    ('baris per nota membuang yang dibatalkan', {TK: [('ambilPenjualanSemua().forEach((p) => { const k = String((p && p.trxId)', 'ambilPenjualan().forEach((p) => { const k = String((p && p.trxId)')]}),
    ('daftar antar tidak membedakan saringan', {AJ: [("ingatPerVersi('ajDaftar|' + String(hariIni) + '|' + k,", "ingatPerVersi('ajDaftar|' + String(hariIni),")]}),
    ('tugas staf tertukar antar-orang', {TS: [("a.uid || '', a.jenis || '', a.peran || '', a.nama || '', a.operatorId || ''].join('|')", "a.uid || ''].join('|')")]}),
    ('cek bon memakai ringkasan orang lain', {BP: [('const P = siap ? siap.P : pnNota(kini, B);', 'const P = siap ? { nota: [] } : pnNota(kini, B);')]}),
    ('pekerjaan latar tidak menunggu jari diam', {LU: [('if (sisaDiam > 0 && Date.now() - sejak < o.paling)', 'if (false)')]}),
    ('pekerjaan latar bisa tertunda selamanya', {LU: [('if (sisaDiam > 0 && Date.now() - sejak < o.paling)', 'if (sisaDiam > 0)')]}),
    ('langkah lama diteruskan walau data berubah', {LU: [('if (t !== token) return;   // langkah barusan', '// langkah barusan'), ("  const jalan = (t, daftar, i) => {\n    if (t !== token) return;", '  const jalan = (t, daftar, i) => {'), ('    giliranLuang(() => {\n      if (t !== token) return;', '    giliranLuang(() => {')]}),
    ('semua langkah dalam satu giliran', {LU: [('if (i < D.length) D[i]();', 'for (; i < D.length; i++) D[i]();')]}),
    ('renggang diabaikan', {LU: [('const tunggu = segera || !selesai ? 0 :', 'const tunggu = true ? 0 :')]}),
    ('memori diganti di tiap kabar server', {FB: [('if (B.berubah) pasok(k.nama, B.daftar);', 'pasok(k.nama, B.daftar || cacheMentah(k.cache));')]}),
    ('gerbang katalog kasir tidak dibuka jawaban server yang isinya sama', {FB: [('else if (_kkDipasang) jadwalkanKatalog();', '')]}),
    ('lonceng dihitung ulang di tiap kabar', {AP: [('if (_pgAda.untuk !== u) _pgAda = { untuk: u, isi: pengingatLoncengHitung(a) };', '_pgAda = { untuk: u, isi: pengingatLoncengHitung(a) };')]}),
]


def main():
    if '--kontrol' not in sys.argv:
        S = semua()
        for c in S: print(('✓ ' if c['ok'] else '✗ ') + c['nama'] + ('' if c['ok'] else ' → ' + c['ket']))
        g = sum(1 for c in S if not c['ok']); print('MULUS ANDROID 4: %d lulus · %d gagal' % (len(S) - g, g)); sys.exit(1 if g else 0)
    diam = 0
    with ThreadPoolExecutor(max_workers=3) as pool: hasil = list(pool.map(lambda r: _aman(r[1]), RUSAK))
    for (nama, _), S in zip(RUSAK, hasil):
        j = [c['nama'] for c in S if not c['ok']]; print(('BERBUNYI ' if j else 'DIAM!!   ') + nama + ' → ' + (j[0][:140] if j else '-')); diam += 0 if j else 1
    print('KONTROL MULUS ANDROID 4: %d/%d ketahuan' % (len(RUSAK) - diam, len(RUSAK))); sys.exit(3 if diam else 0)


def _aman(ganti):
    try: return semua(ganti)
    except AssertionError as e: print('KONTROL BASI ' + str(e)); return []


if __name__ == '__main__':
    main()
