#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_tutup_tablet.py — TUTUP HARI dari tablet (owner 22 Nov 2026, paket ④; rules v16), dijalankan ASLI di jsc di atas data contoh uji_uang_baru.py (hari ini
19 Sep; penjualan tunai/QRIS/bon pagi), titik kas dokumen 15 Sep, setelan tutup hari owner (kembalian Rp192.500), ditambah pemeriksaan pemasangannya.

Kenapa ada: hitungan laci dari tablet menentukan SELISIH LACI, uang yang dipindah ke brankas, dan TITIK KAS yang jadi patokan besok. Yang paling mahal kalau salah:
tablet yang membocorkan angka "seharusnya" (hitung buta jadi tidak buta), uang ke brankas yang memakai angka kembalian bawaan (bukan angka owner), catatan
yang masuk SESUDAH dihitung (nota jam 21.30 sesudah hitungan 21.00) yang mengubah selisih, brankas yang ditulis padahal Ben tidak memindah uangnya, dan
hitungan yang tetap "menunggu" sesudah hari ditutup.

Yang dipegang:
  · tablet: hitungan per pecahan + receh, TANPA seharusnya / selisih; pindah ke brankas = hitungan − kembalian owner; setelan owner tak terbaca = tidak ditebak
  · kiriman = satu persetujuan hitungLaci (bentuk rules v16), tanggal = hari yang DITUTUP (lewat tengah malam = kemarin); karyawan / kisi "tidak" ditolak
  · owner Pakai → lembar terisi (laci, timbang, amankan; cek QRIS tidak disentuh); laci sekarang = hitungan + uang laci sesudah jam hitung; selisih TIDAK
    berubah oleh catatan sesudah hitungan; brankas = angka tablet; Ben tidak memindah = amankan dilewati (tanpa pindah uang)
  · Tutup: hitungan dipakai = disetujui, hitungan lain hari itu = dibaca; owner menutup sendiri = semuanya dibaca; hitungan yang sudah ditolak tidak bisa dipakai
  · minta hitung ulang = ditolak beralasan, terbaca di tablet; papan Persetujuan tidak bisa "menyetujui" hitungan (hari tidak tertutup diam-diam)
  · Penjaga laci mendengar aturanToko/tutupHari (karyawan tidak); kabar dalam aplikasi & push HP mengenal hitungan laci

    python3 alat-uji/uji_tutup_tablet.py            → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_tutup_tablet.py --kontrol  → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
"""
import os, re, sys, json, copy, subprocess, tempfile

SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_uang_baru as UB  # noqa: E402
JSC = UB.JSC
HLL = 'baru/js/layar/tutup-tablet-logika.js'; HLP = 'baru/js/layar/tutup-tablet-panel.js'; TDL = 'baru/js/layar/tutup-hari-logika.js'; AK = 'baru/js/data/akses.js'
SL = 'baru/js/layar/sistem-logika.js'; KB = 'baru/js/layar/kabar-baru-logika.js'; UG = 'baru/js/layar/uang.js'; MN = 'baru/js/layar/menu.js'; IDX = 'baru/index.html'
FN = 'functions/pesan.js'; RULES = 'firestore.rules'
# modul Uang (uji_uang_baru, harga-logika ikut — aturTutup memakai aturHarga) + akses, sistem (papan Persetujuan), kabar, logika tablet
MODUL = list(dict.fromkeys(UB.MODUL + ['baru/js/data/hemat-baca.js', 'baru/js/layar/titipan-logika.js', AK, SL, KB, HLL]))
STATIS = [HLP, UG, MN, IDX, FN, RULES]


def kotak():
    K = copy.deepcopy(UB.KOTAK)
    K['pengaturan'] = [{'id': 'titikKas', 'tanggal': '2026-09-15', 'laci': 2000000, 'brankas': 10000000, 'rekening': 3000000, 'amplop': 1000000, 'diubahPada': '2026-09-15T14:00:00.000Z'}]
    # setelan tutup hari OWNER (bukan bawaan 500.000) — angka sungguhan toko 22 Nov 2026: kembalian 192.500, sisihkan 50 %, dimaafkan 5.000
    K['aturanToko'] = [{'id': 'tutupHari', 'tanggal': '2026-09-01', 'jam': '09:00', 'persenSisih': 50, 'kembalian': 192500, 'maafSelisih': 5000, 'alasan': ['Salah kasih kembalian', 'Belum tahu — dicari besok']}]
    K['aksesAkun'] = [{'id': 'uid-tablet', 'uid': 'uid-tablet', 'nama': 'Tablet', 'email': 'tablet@contoh.com', 'peran': 'ben', 'aktif': True}]
    return K


SKENARIO = r"""
var hasil = []; var J = JSON.stringify;
function cek(nama, ok, ket) { hasil.push({ nama: nama, ok: !!ok, ket: ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket)) }); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var _id = 0; var idU = function () { return 'hl' + (++_id); };
var W = { tanggal: '2026-09-19', jam: '21:00', kini: '2026-09-19T14:00:00.000Z', idUnik: idU };
var WO = { tanggal: '2026-09-19', jam: '22:00', kini: '2026-09-19T15:00:00.000Z', idUnik: idU };   // owner menutup
var K21 = new Date('2026-09-19T21:00:00'); var K22 = new Date('2026-09-19T22:00:00');
var BEN = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', operatorId: 'o1', uid: 'uid-tablet' };
var KRY = { jenis: 'aktif', peran: 'karyawan', nama: 'Orang B', uid: 'uid-k' };
var HAK = { hitungLaci: 'sendiri', uangKeluar: 'owner' }; var HAK_TIDAK = { hitungLaci: 'tidak', uangKeluar: 'owner' };
var kirim = function (akun, data, hak) { return periksaKiriman(akun, [{ koleksi: 'persetujuan', data: data, ada: false }], [], hak); };
var simpan = function (r) { (r.dokumen || []).forEach(function (x) { if (x.koleksi !== 'persetujuan') return; var a = cacheMentah('persetujuan').slice(); var i = a.findIndex(function (d) { return String(d.id) === String(x.data.id); }); if (i >= 0) a[i] = x.data; else a.push(x.data); pasok('persetujuan', a); }); };
var dok = function (r, kol, id) { return ((r && r.dokumen) || []).filter(function (x) { return x.koleksi === kol && (id === undefined || String(x.data.id) === String(id)); }).map(function (x) { return x.data; }); };
var DRAF_OWNER = function (p) { return Object.assign({ lembar: {}, receh: 0, alasan: '', rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: {} }, p || {}); };
var ALASAN = 'Belum tahu — dicari besok';

// ---------- tablet: hitung buta ----------
var D1 = { lembar: { 100000: 5, 50000: 2, 2000: 3 }, receh: '1.500', timbang: {}, amankan: '' };
var H1 = hlHitung(D1, K21);
cek('tablet: hitungan 5×100.000 + 2×50.000 + 3×2.000 + receh 1.500 = Rp607.500, hari 19 Sep', H1.hitung === 607500 && H1.iso === '2026-09-19', [H1.hitung, H1.iso]);
cek('tablet: pindah ke brankas = hitungan − kembalian OWNER 192.500 = Rp415.000 (bukan bawaan 500.000)', H1.amankanBisa === true && H1.kembalian === 192500 && H1.pindah === 415000, [H1.amankanBisa, H1.kembalian, H1.pindah]);
cek('HITUNG BUTA: lembar tablet tidak membawa angka seharusnya / selisih', J(H1).indexOf('seharusnya') < 0 && J(H1).indexOf('selisih') < 0 && !('RL' in H1), Object.keys(H1));
var TB = barangTimbang('2026-09-19').map(function (m) { return m.merk; });
cek('tablet: timbang cepat = barang karung yang keluar hari itu (sama dengan lembar owner)', J(H1.timbang.map(function (m) { return m.merk; })) === J(TB) && TB.indexOf('Angsa') >= 0, [TB, H1.timbang]);
var Rk = hlSusunKirim(D1, BEN, W);
cek('kirim tanpa memilih "sudah / tidak dipindah" ditolak dengan kalimat', /Amankan laci/.test(Rk.tolak || ''), Rk.tolak || Rk);
var D1b = Object.assign({}, D1, { amankan: 'sudah', timbang: { Angsa: '30,5' } });
var R1 = hlSusunKirim(D1b, BEN, W); var M1 = R1.dokumen ? R1.dokumen[0].data : {};
cek('kiriman: SATU persetujuan hitungLaci menunggu, atas nama yang jaga', R1.dokumen && R1.dokumen.length === 1 && R1.dokumen[0].koleksi === 'persetujuan' && M1.tindakan === 'hitungLaci' && M1.status === 'menunggu' && M1.mintaUid === 'uid-tablet' && M1.dari === 'Penjaga A', R1.tolak || M1);
cek('kiriman: hari 19 Sep 21:00, hitungan 607.500, brankas 415.000, lembar & receh, kembalian owner, timbang Angsa 30,5 kg, cek wadah', M1.tanggal === '2026-09-19' && M1.jam === '21:00' && M1.tanggalTulis === '2026-09-19' && M1.hitung === 607500 && M1.amankan === 415000
  && J(M1.lembar) === J({ 100000: 5, 50000: 2, 2000: 3 }) && M1.receh === 1500 && M1.kembalian === 192500 && M1.timbang.length === 1 && M1.timbang[0].merk === 'Angsa' && M1.timbang[0].fisik === 30.5 && !!M1.cekWadah, M1);
cek('kiriman: tanpa kolom keputusan & tanpa angka seharusnya', !['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'balasan', 'koreksiOwner', 'seharusnya', 'selisih'].some(function (k) { return k in M1; }), Object.keys(M1));
cek('penjaga kiriman (= rules v16): Penjaga laci lolos', !kirim(BEN, M1, HAK).tolak, kirim(BEN, M1, HAK));
cek('penjaga kiriman: karyawan ditolak (walau kisinya "sendiri"); kisi hitungLaci "tidak" ditolak', !!kirim(KRY, Object.assign({}, M1, { mintaUid: 'uid-k' }), HAK).tolak && !!kirim(BEN, M1, HAK_TIDAK).tolak);
cek('penjaga kiriman: brankas > hitungan, hitungan 0, pecahan rupiah, kolom keputusan, atas nama orang lain → ditolak',
  !!kirim(BEN, Object.assign({}, M1, { amankan: 700000 }), HAK).tolak && !!kirim(BEN, Object.assign({}, M1, { hitung: 0, amankan: 0 }), HAK).tolak && !!kirim(BEN, Object.assign({}, M1, { hitung: 607500.5 }), HAK).tolak
  && !!kirim(BEN, Object.assign({}, M1, { diputusTanggal: '2026-09-19' }), HAK).tolak && !!kirim(BEN, Object.assign({}, M1, { mintaUid: 'uid-lain' }), HAK).tolak);
cek('logika tablet: karyawan tidak bisa menyusun hitungan', /Penjaga laci/.test(hlSusunKirim(D1b, KRY, W).tolak || ''));
simpan(R1);
cek('hitungan yang sama tidak dikirim dua kali', /masih menunggu owner/.test(hlSusunKirim(D1b, BEN, W).tolak || ''));
// lewat tengah malam: 20 Sep 00.30 = masih menutup hari 19 Sep
var W0 = { tanggal: '2026-09-20', jam: '00:30', kini: '2026-09-19T17:30:00.000Z', idUnik: idU };
var R0 = hlSusunKirim({ lembar: { 100000: 6 }, receh: '', amankan: 'sudah' }, BEN, W0); var M0 = R0.dokumen ? R0.dokumen[0].data : {};
cek('lewat tengah malam (20 Sep 00.30): hitungan untuk hari 19 Sep, tanggal tulis 20 Sep', M0.tanggal === '2026-09-19' && M0.tanggalTulis === '2026-09-20' && M0.hitung === 600000 && M0.amankan === 407500, R0.tolak || M0);
simpan(R0);
// setelan owner tidak terbaca (sebelum rules v16 / belum disimpan owner) → tidak ditebak dari angka bawaan
var AT = cacheMentah('aturan').slice(); pasok('aturanToko', AT.filter(function (d) { return d.id !== 'tutupHari'; }));
var Hx = hlHitung(D1b, K21); var Rx = hlSusunKirim(Object.assign({}, D1b, { amankan: '' }), BEN, Object.assign({}, W, { jam: '21:05' }));
cek('setelan tutup hari owner tak terbaca: amankan tidak ditebak (0), kiriman tetap jalan tanpa memilih', Hx.amankanBisa === false && Hx.pindah === 0 && Rx.dokumen && Rx.dokumen[0].data.amankan === 0 && Rx.dokumen[0].data.kembalian === null, [Hx.amankanBisa, Hx.pindah, Rx.tolak || (Rx.dokumen && Rx.dokumen[0].data)]);
pasok('aturanToko', AT);

// ---------- owner: Pakai hitungan ini ----------
var LM = hlMenungguHari('2026-09-19');
cek('owner: dua hitungan menunggu untuk 19 Sep, terbaru (00.30) di atas', LM.length === 2 && LM[0].id === M0.id && LM[1].id === M1.id && hlMenungguSemua().length === 2, LM.map(function (b) { return b.jam; }));
var P = hlTerapkan(M1.id, { rekening: 'belum' });
cek('Pakai: lembar, receh, timbang & jam hitung dari tablet; laci & amankan beres; cek QRIS tidak disentuh', P.patch && P.patch.lembar[100000] === 5 && P.patch.receh === 1500 && P.patch.timbang.Angsa === '30,5' && P.patch.status.laci === 'beres'
  && P.patch.status.amankan === 'beres' && P.patch.status.rekening === 'belum' && P.patch.amankanTetap === 415000 && P.patch.dariHitung === M1.id && P.patch.hitungJam === '21:00' && P.patch.hitungTgl === '2026-09-19', P.tolak || P.patch);
var D = DRAF_OWNER(Object.assign({}, P.patch, { alasan: ALASAN }));
var RLs = rumusLaci('2026-09-19').seharusnya; var H = hitungTutup(D, K22); var sel0 = H.selisih;
cek('lembar owner: laci 607.500 dari tablet, selisih = hitungan − seharusnya, brankas 415.000 (angka tablet), laci tinggal 192.500', H.hitung === 607500 && H.hitungKini === 607500 && H.tablet && H.tablet.id === M1.id
  && H.selisih === 607500 - RLs && H.amankanN === 415000 && H.laciAkhir === 192500, [H.hitung, H.hitungKini, RLs, H.selisih, H.amankanN, H.laciAkhir]);
// nota tunai Rp50.000 jam 21.30 — SESUDAH dihitung 21.00
var jual = cacheMentah('penjualan').slice(); var j4 = jual.find(function (p) { return String(p.id) === 'j4'; });
pasok('penjualan', jual.concat([Object.assign({}, j4, { id: 'j-sesudah', jam: '21:30', totalKg: 3.5, jumlahKarung: 0.07, hargaTotal: 50000, hppTotalSaatJual: 45500 })]));
var SH = tdSesudahHitung('2026-09-19', '2026-09-19', '21:00');
cek('uang laci sesudah jam hitung: nota tunai 21.30 = +Rp50.000 (1 catatan)', SH.net === 50000 && SH.n === 1, SH);
cek('hitungan lewat tengah malam: catatan hari itu semuanya SEBELUM hitungan (tidak ditambah)', tdSesudahHitung('2026-09-19', '2026-09-20', '00:30').net === 0);
var H2 = hitungTutup(D, K22);
cek('catatan SESUDAH dihitung tidak mengubah selisih: laci sekarang 657.500, selisih sama persis', H2.hitungKini === 657500 && H2.selisih === sel0 && rumusLaci('2026-09-19').seharusnya === RLs + 50000, [H2.hitungKini, H2.selisih, sel0]);
cek('brankas tetap angka tablet 415.000 (bukan rumus 657.500 − 192.500); laci tinggal 242.500', H2.amankanN === 415000 && H2.laciAkhir === 242500, [H2.amankanN, H2.laciAkhir]);
cek('rekap menyebut siapa & jam hitung, dan uang yang tercatat sesudahnya', rekapTutup(H2).some(function (r) { return r.a === 'Laci dihitung Penjaga A 21:00' && r.b === 'Rp607.500'; }) && rekapTutup(H2).some(function (r) { return /tercatat sesudah dihitung/.test(r.a) && r.b === '+Rp50.000'; }), rekapTutup(H2).slice(6, 12));
cek('tutup tanpa tablet tidak berubah: laci = hitungan, tanpa tanda tablet', (function () { var x = hitungTutup(DRAF_OWNER({ lembar: { 100000: 6 }, status: { laci: 'beres' } }), K22); return x.hitungKini === 600000 && x.tablet === null && x.amankanTetap === null; })());

// ---------- owner: Tutup ----------
var T1 = susunTutup(D, WO, true); var th = dok(T1, 'tutupHari')[0] || {};
cek('Tutup: tutupHari laci saat ditutup 657.500 (Σ fisik − seharusnya = selisih), tanda tablet (siapa, jam, hitungan asli, sesudahnya, brankas)', th.kasFisikLaci === 657500 && th.selisih === sel0 && th.dariTablet && th.dariTablet.id === M1.id
  && th.dariTablet.hitung === 607500 && th.dariTablet.sesudah === 50000 && th.dariTablet.amankan === 415000 && th.dariTablet.oleh === 'Penjaga A', T1.tolak || th);
cek('Tutup: pindah uang laci → brankas 415.000; titik kas laci 242.500', (dok(T1, 'pindahUang', 'pd-2026-09-19')[0] || {}).nominal === 415000 && T1.titik && T1.titik.laci === 242500, [dok(T1, 'pindahUang'), T1.titik]);
var p1 = dok(T1, 'persetujuan', M1.id)[0] || {}; var p0 = dok(T1, 'persetujuan', M0.id)[0] || {};
cek('Tutup: hitungan yang dipakai = disetujui (jam tutup); hitungan lain hari itu = dibaca, tidak dipakai', p1.status === 'disetujui' && p1.tutupJam === '22:00' && p1.diputusTanggal === '2026-09-19' && p0.status === 'dibaca' && /Tidak dipakai/.test(p0.balasan || ''), [p1.status, p0.status, p0.balasan]);
cek('Tutup: timbang Angsa dari tablet jadi penyesuaian stok (bila beda)', (function () { var m = H2.timbang.find(function (x) { return x.merk === 'Angsa'; }); var ps = dok(T1, 'penyesuaianStok').filter(function (x) { return x.merk === 'Angsa'; });
  return D.status.timbang !== 'beres' || (m && (m.beda === 0 ? ps.length === 0 : ps.length === 1 && ps[0].kgFisik === 30.5)); })(), [D.status, dok(T1, 'penyesuaianStok')]);
var T2 = susunTutup(DRAF_OWNER({ lembar: { 100000: 6 }, status: { laci: 'beres' }, alasan: ALASAN }), WO, true);
cek('owner menutup sendiri: semua hitungan tablet hari itu = dibaca ("owner menghitung sendiri"), tanpa tanda tablet', !T2.tolak && dok(T2, 'persetujuan').length === 2 && dok(T2, 'persetujuan').every(function (x) { return x.status === 'dibaca' && /sendiri/.test(x.balasan); }) && !(dok(T2, 'tutupHari')[0] || {}).dariTablet, T2.tolak || dok(T2, 'persetujuan'));

// ---------- minta hitung ulang ----------
cek('minta hitung ulang tanpa alasan ditolak', /alasan/.test(hlSusunTolak(M1.id, '  ', WO).tolak || ''));
var TL = hlSusunTolak(M1.id, 'Pecahan 50 ribu dihitung ulang', WO); var t1 = TL.dokumen ? TL.dokumen[0].data : {};
cek('minta hitung ulang = ditolak beralasan', t1.status === 'ditolak' && t1.alasanTolak === 'Pecahan 50 ribu dihitung ulang' && t1.diputusJam === '22:00', TL.tolak || t1);
simpan(TL);
var b1 = hlMilikSaya(BEN, '2026-09-19').find(function (b) { return b.id === M1.id; }) || {};
cek('tablet membaca: "owner minta hitung ulang" + alasannya', b1.namaStatus === 'owner minta hitung ulang' && b1.alasan === 'Pecahan 50 ribu dihitung ulang', b1);
cek('hitungan yang sudah ditolak tidak bisa dipakai / ditutup', /sudah tidak menunggu/.test(susunTutup(D, WO, true).tolak || '') && !!hlTerapkan(M1.id, {}).tolak, susunTutup(D, WO, true).tolak);

// ---------- Ben TIDAK memindah ke brankas ----------
var R3 = hlSusunKirim({ lembar: { 100000: 7 }, receh: '', amankan: 'tidak' }, BEN, Object.assign({}, W, { jam: '21:10' })); var M3 = R3.dokumen ? R3.dokumen[0].data : {};
cek('Ben "tidak dipindah": hitungan tanpa brankas', M3.hitung === 700000 && M3.amankan === 0, R3.tolak || M3); simpan(R3);
var P3 = hlTerapkan(M3.id, {}); var T3 = susunTutup(DRAF_OWNER(Object.assign({}, P3.patch || {}, { alasan: ALASAN })), WO, true);
cek('owner Pakai hitungan tanpa brankas: amankan DILEWATI, tidak ada pindah uang, titik laci = 700.000 + 50.000 sesudahnya', P3.patch && P3.patch.status.amankan === 'lewat' && P3.patch.amankanTetap === null && !dok(T3, 'pindahUang').length && T3.titik && T3.titik.laci === 750000, [P3.patch && P3.patch.status, dok(T3, 'pindahUang'), T3.tolak || T3.titik]);
cek('hitungan lebih kecil dari yang sudah di brankas ditolak', /lebih kecil dari yang sudah dipindah ke brankas/.test(hitungTutup(DRAF_OWNER({ lembar: { 100000: 2 }, status: { laci: 'beres', amankan: 'beres' }, dariHitung: M3.id, hitungTgl: '2026-09-19', hitungJam: '21:10', amankanTetap: 900000 }), K22).tolakLaci));

// ---------- papan Persetujuan, kabar, pendengar, cetak ----------
cek('papan Persetujuan: "Setujui" hitungan laci ditolak (diselesaikan di Tutup hari)', /Tutup hari/.test(susunPutusPersetujuan(M0.id, true, '', WO).tolak || ''));
cek('papan Persetujuan: Tolak = minta hitung ulang (ditolak beralasan)', ((susunPutusPersetujuan(M0.id, false, 'hitung lagi', WO).dokumen || [])[0] || { data: {} }).data.status === 'ditolak');
var PS = ssPersetujuan(new Date(WO.kini)).menunggu.find(function (m) { return m.id === M0.id; }) || {};
cek('papan Persetujuan: hitungan tidak ikut "setujui sekaligus", kalimatnya menyebut hitungan', PS.sekaligus === false && PS.n === 0 && /Hitungan laci/.test(PS.teks || ''), PS);
cek('kabar dalam aplikasi: "laci … dihitung Rp600.000 · Rp407.500 ke brankas"', /laci .* dihitung Rp600\.000 · Rp407\.500 ke brankas/.test(kbIsi(M0)), kbIsi(M0));
var dl = function (a) { var x = pendengarPeran(a).find(function (p) { return p.nama === 'aturanToko'; }); return (x && x.dok) || []; };
cek('Penjaga laci mendengar aturanToko/tutupHari (rules v16); karyawan tidak', dl(BEN).indexOf('tutupHari') >= 0 && dl(KRY).indexOf('tutupHari') < 0 && dl(KRY).indexOf('produkArsip') >= 0, [dl(BEN), dl(KRY)]);
var CT = hlTeksCetak(hlBaris(M1), { nama: 'Toko Contoh' }, { tanggal: '2026-09-19', jam: '21:01', oleh: 'Penjaga A' });
cek('slip hitungan: jumlah, brankas, sisa laci, timbang; tanpa seharusnya / selisih', /JUMLAH DIHITUNG  Rp607\.500/.test(CT) && /Dipindah ke brankas  Rp415\.000/.test(CT) && /Tinggal di laci  Rp192\.500/.test(CT) && /Angsa  30,5 kg/.test(CT) && !/seharusnya|selisih/i.test(CT), CT);

// ---------- paket A (UK-5, TH-2): uang yang keluar laci SESUDAH hitungan tablet — baris mesin tanpa jam dibaca jamnya dari dokumen asal ----------
(function () {
  var I = '2026-09-21'; var cap = function (s) { return new Date(s).getTime() + 0.25; }; var KG = 'Uji Gaji · 21 Sep 2026';
  terapkanKeCache([{ koleksi: 'pengeluaranHarian', data: { id: 'tt-tanpa', kategori: 'toko', untuk: 'toko', tanggal: I, keterangan: 'Bensin (tanpa jam)', nominal: 10000, dari: 'laci' } }]);
  var RL0 = rumusLaci(I).seharusnya; var lb = {}; lb[100000] = Math.floor(RL0 / 100000);
  var Rt = hlSusunKirim({ lembar: lb, receh: String(RL0 - lb[100000] * 100000), amankan: 'tidak' }, BEN, { tanggal: I, jam: '21:00', kini: '2026-09-21T14:00:00.000Z', idUnik: idU }); var Mt = Rt.dokumen ? Rt.dokumen[0].data : {}; simpan(Rt);
  cek('paket A: hitungan tablet 21 Sep 21:00 PAS dengan laci seharusnya (' + RL0 + ')', RL0 > 100000 && Mt.hitung === RL0, Rt.tolak || Mt);
  var b9 = JSON.parse(J(ambilBiayaBulanan().find(function (b) { return b.bulan === '2026-09'; }) || { id: '2026-09', bulan: '2026-09', listrik: 0, akses: 0, keamanan: 0, internet: 0, gaji: 0, gajiHariOrang: 0, rincianGaji: [] }));
  b9.keamanan = 150000; b9.tanggalBayarPos = Object.assign({}, b9.tanggalBayarPos || {}, { keamanan: I }); b9.dariPos = Object.assign({}, b9.dariPos || {}, { keamanan: 'laci' }); b9.dariPos['gaji:' + KG] = 'laci';
  b9.jamBayarPos = Object.assign({}, b9.jamBayarPos || {}, { keamanan: '22:10' }); b9.rincianGaji = (b9.rincianGaji || []).concat([{ nama: KG, hari: 0, gaji: 100000 }]); b9.gaji = (Number(b9.gaji) || 0) + 100000;
  b9.tanggalBayarGaji = Object.assign({}, b9.tanggalBayarGaji || {}); b9.tanggalBayarGaji[KG] = I;
  terapkanKeCache([{ koleksi: 'pengeluaranHarian', data: { id: 'tt-prive', kategori: 'owner', tanggal: I, jam: '22:05', keterangan: 'Ambil pribadi', nominal: 300000, dari: 'laci' } }, { koleksi: 'biayaBulanan', data: b9 },
    { koleksi: 'slipUpah', data: { id: 'tt-slip', jenis: 'bonus', nama: 'Uji Gaji', tanggal: I, jam: '22:15', kunci: KG, bonus: 100000, diterima: 100000, bulanan: [{ bulan: '2026-09', gaji: 100000, kunci: KG }] } },
    { koleksi: 'batchMasuk', data: { id: 'tt-kd', tanggal: I, jam: '22:20', pemasok: 'TOKO TUNAI', caraBayar: 'tunai', biayaBongkar: 0, merkList: [{ id: 'tt-kd-1', merk: 'Angsa', satuan: 'karung', beratKarung: 50, jumlahKarung: 1, totalKg: 50, hargaPerKg: 10000, subtotalHarga: 500000 }] } },
    { koleksi: 'stokBahanKemasan', data: { id: cap('2026-09-21T22:25:00+07:00'), tipe: 'beli', jenis: 'kantong5', jumlah: 10, hargaTotal: 25000, tanggal: I } }]);
  var SH9 = tdSesudahHitung(I, I, '21:00');
  cek('paket A: uang laci sesudah hitungan 21:00 = prive 300.000 (22:05) + keamanan 150.000 (22:10) + gaji 100.000 (22:15) + beras tunai 500.000 (22:20) + kantong 25.000 (cap 22:25) = 5 catatan; 1 catatan laci tanpa jam dianggap sebelum',
    SH9.keluar === 1075000 && SH9.masuk === 0 && SH9.n === 5 && SH9.net === -1075000 && SH9.nTakBerjam === 1, SH9);
  cek('paket A: hitungan lewat tengah malam (tanggal tulis 22 Sep) tetap nol (K32: daftar kosong)', J(tdSesudahHitung(I, '2026-09-22', '00:30')) === J({ masuk: 0, keluar: 0, n: 0, net: 0, nTakBerjam: 0, daftar: [] }), tdSesudahHitung(I, '2026-09-22', '00:30'));
  var Pt = hlTerapkan(Mt.id, {}); var Dt = DRAF_OWNER(Pt.patch || {}); var Ht = hitungTutup(Dt, new Date(I + 'T23:00:00'));
  cek('paket A: lembar owner — laci sekarang = hitungan − 1.075.000 dan seharusnya ikut turun → selisih PAS (dulu LEBIH Rp1.075.000)', Ht.hitung === RL0 && Ht.hitungKini === RL0 - 1075000 && Ht.seharusnya === RL0 - 1075000 && Ht.selisih === 0, [RL0, Ht.hitung, Ht.hitungKini, Ht.seharusnya, Ht.selisih]);
  var Tt = susunTutup(Dt, { tanggal: I, jam: '23:00', kini: '2026-09-21T16:00:00.000Z', idUnik: idU }, true); var tht = dok(Tt, 'tutupHari')[0] || {};
  cek('paket A: Tutup — selisih 0, titik laci = laci sekarang, dariTablet.sesudah −1.075.000, tanda aturanSusulan 2', !Tt.tolak && tht.selisih === 0 && Tt.titik && Tt.titik.laci === RL0 - 1075000 && tht.dariTablet && tht.dariTablet.sesudah === -1075000 && tht.aturanSusulan === 2,
    Tt.tolak || [tht.selisih, Tt.titik, tht.dariTablet, tht.aturanSusulan]);
  cek('paket A (JI-1): tutupHari.dariTablet menyimpan hari hitungan DITULIS (tglTulis) — penyusun koreksi mengenali jendela hitungan tablet', tht.dariTablet && tht.dariTablet.tglTulis === I, tht.dariTablet);
})();

// ---------- paket A (TH-4, TH-5, TH-6): amankan dari tablet tidak terbalik · tutup ulang tidak menghapus timbang · timbang tablet dibanding buku SAAT ditimbang ----------
(function () {
  var I = '2026-09-25'; var simpanC = {}; ['penjualan', 'batchMasuk', 'penyesuaianStok', 'tutupHari', 'persetujuan', 'pindahUang', 'amplopLaba', 'pengaturan', 'setoranKas', 'modalOwner', 'pengeluaranHarian'].forEach(function (k) { simpanC[k] = cacheMentah((KOLEKSI.find(function (x) { return x.nama === k; }) || {}).cache).slice(); });
  var w5 = function (jam) { return { tanggal: I, jam: jam, kini: new Date(I + 'T' + jam + ':00+07:00').toISOString(), idUnik: idU }; };
  var terap = function (r) { terapkanKeCache((r.dokumen || []).concat((r.hapus || []).map(function (h) { return { koleksi: h.koleksi, hapus: h.id }; }))); };
  var buku = function (m) { return Math.round(((ingatStokKarung(I)[m] || {}).sisaKg || 0) * 10) / 10; };
  var jualK = function (id, m, kg, jam) { return { koleksi: 'penjualan', data: { id: id, trxId: id, tanggal: I, jam: jam || '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: m, beratKarungAcuan: 50, jumlahKarung: kg / 50, totalKg: kg, hargaTotal: kg * 14000, hppTotalSaatJual: kg * 13000 } }; };
  var py = function (m) { return ambilPenyesuaianStok().filter(function (x) { return x.dariTutup === I && (!m || x.merk === m); }); };
  var reset = function () { Object.keys(simpanC).forEach(function (k) { pasok(k, simpanC[k]); });
    terapkanKeCache([{ koleksi: 'batchMasuk', data: { id: 'th5b', tanggal: '2026-09-22', jam: '08:00', pemasok: 'TOKO TUNAI', caraBayar: 'tunai', biayaBongkar: 0, merkList: ['Beo', 'Cendana', 'Delima'].map(function (m, i) { return { id: 'th5b' + i, merk: m, satuan: 'karung', beratKarung: 50, jumlahKarung: 10, totalKg: 500, hargaPerKg: 13000, subtotalHarga: 6500000 }; }) } },
      jualK('th5j1', 'IR64 Apex', 40), jualK('th5j2', 'Beo', 30), jualK('th5j3', 'Cendana', 25)]); };
  var DT = function (p) { return DRAF_OWNER(Object.assign({ receh: 1000000, alasan: ALASAN }, p)); };
  // ---- TH-5: tutup ulang & timbang
  reset(); var B0 = buku('IR64 Apex'); var TB0 = barangTimbang(I).map(function (m) { return m.merk; });
  var T1 = susunTutup(DT({ status: { laci: 'beres', timbang: 'beres' }, timbang: { 'IR64 Apex': String(B0 - 1).replace('.', ',') } }), w5('21:00'), false); terap(T1);
  cek('TH-5 (a) tutup 25 Sep 21:00 timbang IR64 Apex ' + (B0 - 1) + ' (buku ' + B0 + ') → penyesuaian −1, buku ' + (B0 - 1) + '; tiga besar Apex/Beo/Cendana', !T1.tolak && J(TB0) === J(['IR64 Apex', 'Beo', 'Cendana']) && py('IR64 Apex').length === 1 && py('IR64 Apex')[0].selisihKg === -1 && buku('IR64 Apex') === B0 - 1, [T1.tolak, TB0, py(), buku('IR64 Apex')]);
  var T2 = susunTutup(DT({ status: { laci: 'beres' } }), w5('22:00'), true); var d2 = dok(T2, 'tutupHari')[0] || {};
  cek('TH-5 (b) tutup ULANG hanya laci (timbang tidak diulang): penyesuaian tadi TIDAK dihapus, baris timbangnya dibawa ("dari tutup jam 21:00"), timbang bukan "tidak dikerjakan"', !T2.tolak && !(T2.hapus || []).some(function (h) { return h.koleksi === 'penyesuaianStok'; })
    && d2.timbang.length === 1 && d2.timbang[0].merk === 'IR64 Apex' && d2.timbang[0].dibawa === '21:00' && d2.dilewati.indexOf('Timbang cepat') < 0 && /Timbang cepat\s+dari tutup jam 21:00: IR64 Apex kurang 1 kg/.test(T2.teks), [T2.tolak, T2.hapus, d2.timbang, d2.dilewati, T2.teks]);
  terap(T2); cek('TH-5 (b) sesudah tutup ulang: buku Apex tetap ' + (B0 - 1) + ' (dulu kembali ' + B0 + ')', buku('IR64 Apex') === B0 - 1 && py('IR64 Apex').length === 1, [buku('IR64 Apex'), py()]);
  // penyesuaian lama diberi jejak koreksi riwayat barang (koreksiBatal) → ikut ke penggantinya
  var pL = py('IR64 Apex')[0]; terapkanKeCache([{ koleksi: 'penyesuaianStok', data: Object.assign({}, pL, { koreksiBatal: [{ batal: 'bt-uji', geser: 0, arah: 'batal', pada: '2026-09-25T15:10:00.000Z', sebelum: {} }] }) }]);
  var T3 = susunTutup(DT({ status: { laci: 'beres', timbang: 'beres' }, timbang: { 'IR64 Apex': String(B0 - 1).replace('.', ',') } }), w5('22:30'), true); var n3 = dok(T3, 'penyesuaianStok').filter(function (x) { return x.merk === 'IR64 Apex'; });
  cek('TH-5 (c) tutup ulang timbang Apex ' + (B0 - 1) + ' lagi: sistem = buku − penyesuaian lama (' + B0 + ') → penyesuaian lama DIGANTI −1, jejak koreksiBatal-nya dibawa', !T3.tolak && T3.hapus.some(function (h) { return h.koleksi === 'penyesuaianStok' && h.id === pL.id; })
    && n3.length === 1 && n3[0].selisihKg === -1 && n3[0].kgSistem === B0 && Array.isArray(n3[0].koreksiBatal) && n3[0].koreksiBatal[0].batal === 'bt-uji', [T3.tolak, T3.hapus, n3]);
  terap(T3); cek('TH-5 (c) buku Apex tetap ' + (B0 - 1), buku('IR64 Apex') === B0 - 1 && py('IR64 Apex').length === 1, [buku('IR64 Apex'), py()]);
  var T4 = susunTutup(DT({ status: { laci: 'beres', timbang: 'beres' }, timbang: { 'IR64 Apex': String(B0 - 2).replace('.', ',') } }), w5('23:00'), true); terap(T4);
  cek('TH-5 (d) tutup ulang timbang Apex ' + (B0 - 2) + ' → penyesuaian −2 menggantikan, buku ' + (B0 - 2), !T4.tolak && py('IR64 Apex').length === 1 && py('IR64 Apex')[0].selisihKg === -2 && buku('IR64 Apex') === B0 - 2, [T4.tolak, py(), buku('IR64 Apex')]);
  // tiga besar berubah: A/B/C (Beo −1) → A/C/D; merek yang keluar dari tiga besar (Beo) tidak ditimbang ulang → penyesuaiannya tetap
  reset(); var Bb = buku('Beo'), Ba = buku('IR64 Apex'), Bc = buku('Cendana');
  var T5 = susunTutup(DT({ status: { laci: 'beres', timbang: 'beres' }, timbang: { 'IR64 Apex': String(Ba), Beo: String(Bb - 1), Cendana: String(Bc) } }), w5('21:00'), false); terap(T5);
  terapkanKeCache([jualK('th5j4', 'Delima', 60, '21:30'), jualK('th5j5', 'Cendana', 20, '21:40')]); var TB1 = barangTimbang(I).map(function (m) { return m.merk; });
  var Bd = buku('Delima'), Bc2 = buku('Cendana'), Ba2 = buku('IR64 Apex');
  var T6 = susunTutup(DT({ status: { laci: 'beres', timbang: 'beres' }, timbang: { 'IR64 Apex': String(Ba2), Cendana: String(Bc2), Delima: String(Bd) } }), w5('22:00'), true); var d6 = dok(T6, 'tutupHari')[0] || {};
  cek('TH-5 (e) tiga besar Apex/Beo/Cendana (Beo −1) → tutup ulang Apex/Cendana/Delima: penyesuaian Beo TIDAK dihapus, baris Beo dibawa "dari tutup jam 21:00"; buku Beo tetap ' + (Bb - 1),
    !T5.tolak && !T6.tolak && J(TB1.slice().sort()) === J(['Cendana', 'Delima', 'IR64 Apex']) && !(T6.hapus || []).some(function (h) { return h.koleksi === 'penyesuaianStok'; }) && d6.timbang.some(function (x) { return x.merk === 'Beo' && x.dibawa === '21:00'; })
    && /dari tutup jam 21:00: Beo kurang 1 kg/.test(T6.teks) && (terap(T6), buku('Beo') === Bb - 1 && py('Beo').length === 1), [T5.tolak, T6.tolak, TB1, T6.hapus, d6.timbang, buku('Beo'), py()]);
  // ---- TH-6: timbang tablet 21:00 dibanding buku SAAT ditimbang; jualan 21:30 sesudahnya
  reset(); var Bt = buku('IR64 Apex');
  var kirimT = function (kg, jam) { var lb = { 100000: 24 }; var r = hlSusunKirim({ lembar: lb, receh: '80.000', amankan: 'tidak', timbang: { 'IR64 Apex': String(kg).replace('.', ',') } }, BEN, w5(jam)); simpan(r); return r.dokumen ? r.dokumen[0].data : {}; };
  var M6 = kirimT(Bt, '21:00'); terapkanKeCache([jualK('th6j1', 'IR64 Apex', 25, '21:30')]);
  var P6 = hlTerapkan(M6.id, {}); var D6 = DT(Object.assign({}, P6.patch, { status: Object.assign({}, P6.patch.status, { timbang: 'beres' }) })); var H6 = hitungTutup(D6, new Date(I + 'T22:00:00'));
  var m6 = H6.timbang.find(function (x) { return x.merk === 'IR64 Apex'; }) || {};
  cek('TH-6 tablet 21:00 Apex ' + Bt + ' = buku saat ditimbang; jual 25 kg 21:30 → sistem pembanding ' + Bt + ' (bukan ' + (Bt - 25) + '), beda 0, tanpa penyesuaian; buku tetap ' + (Bt - 25),
    P6.patch && P6.patch.timbangSistem && P6.patch.timbangSistem['IR64 Apex'] === Bt && m6.sistem === Bt && m6.beda === 0 && (function () { var T = susunTutup(D6, w5('22:00'), false); terap(T); return !T.tolak && !dok(T, 'penyesuaianStok').length && buku('IR64 Apex') === Bt - 25; })(), [P6.patch && P6.patch.timbangSistem, m6, buku('IR64 Apex')]);
  reset(); var M7 = kirimT(Bt - 1, '21:00'); terapkanKeCache([jualK('th6j1', 'IR64 Apex', 25, '21:30')]); var P7 = hlTerapkan(M7.id, {});
  var D7 = DT(Object.assign({}, P7.patch, { status: Object.assign({}, P7.patch.status, { timbang: 'beres' }) })); var T7 = susunTutup(D7, w5('22:00'), false); var n7 = dok(T7, 'penyesuaianStok'); terap(T7);
  cek('TH-6 tablet Apex ' + (Bt - 1) + ' lalu jual 25 kg → penyesuaian −1 (kgSistem ' + Bt + '), buku ' + (Bt - 26), !T7.tolak && n7.length === 1 && n7[0].selisihKg === -1 && n7[0].kgSistem === Bt && buku('IR64 Apex') === Bt - 26, [T7.tolak, n7, buku('IR64 Apex')]);
  var L7 = Object.assign({}, D7, hlLepas(D7.status), { timbang: { 'IR64 Apex': String(Bt - 26) }, status: { laci: 'beres', timbang: 'beres' }, receh: 1000000 }); var H7 = hitungTutup(L7, new Date(I + 'T22:30:00'));
  cek('TH-6 hitungan tablet dilepas: pembanding kembali buku sekarang (timbangSistem kosong)', hlLepas({}).timbangSistem === null && (H7.timbang.find(function (x) { return x.merk === 'IR64 Apex'; }) || {}).sistem === Math.round((buku('IR64 Apex') + 1) * 10) / 10, [hlLepas({}).timbangSistem, H7.timbang]);
  // ---- TH-5 + TH-6: tutup ULANG memakai hitungan tablet — sistem tablet dikurangi penyesuaian lama hanya bila ditimbang SESUDAH tutup sebelumnya
  var ulangTablet = function (jamTablet, sebelumTutup) {
    reset(); var B = buku('IR64 Apex'); var rT = null;
    if (sebelumTutup) rT = hlSusunKirim({ lembar: { 100000: 24 }, receh: '80.000', amankan: 'tidak', timbang: { 'IR64 Apex': String(B - 1) } }, BEN, w5(jamTablet));   // tersusun di tablet, belum sampai (luring)
    var Ta = susunTutup(DT({ status: { laci: 'beres', timbang: 'beres' }, timbang: { 'IR64 Apex': String(B - 1) } }), w5('21:00'), false); terap(Ta);
    if (!sebelumTutup) rT = hlSusunKirim({ lembar: { 100000: 24 }, receh: '80.000', amankan: 'tidak', timbang: { 'IR64 Apex': String(B - 1) } }, BEN, w5(jamTablet));
    simpan(rT); var Mx = rT.dokumen ? rT.dokumen[0].data : {}; var Px = hlTerapkan(Mx.id, {});
    var Tb = susunTutup(DT(Object.assign({}, Px.patch, { status: Object.assign({}, Px.patch.status, { timbang: 'beres' }) })), w5('22:00'), true); terap(Tb);
    return { B: B, sistemTablet: (Mx.timbang || [])[0] && Mx.timbang[0].sistem, tolak: Ta.tolak || Tb.tolak, buku: buku('IR64 Apex'), py: py('IR64 Apex').map(function (x) { return x.selisihKg; }) }; };
  var U1 = ulangTablet('21:30', false);
  cek('TH-5/6 tutup ulang dengan timbang tablet 21:30 (SESUDAH tutup 21:00 yang menulis −1): sistem tablet ' + (U1.B - 1) + ' sudah memuat −1 → dikurangi → penyesuaian diganti −1, buku ' + (U1.B - 1), !U1.tolak && U1.sistemTablet === U1.B - 1 && J(U1.py) === J([-1]) && U1.buku === U1.B - 1, U1);
  var U2 = ulangTablet('20:30', true);
  cek('TH-5/6 tutup ulang dengan timbang tablet 20:30 (tersusun SEBELUM tutup 21:00, sampai sesudahnya): sistem tablet ' + U2.B + ' belum memuat −1 → tidak dikurangi → penyesuaian −1, buku ' + (U2.B - 1), !U2.tolak && U2.sistemTablet === U2.B && J(U2.py) === J([-1]) && U2.buku === U2.B - 1, U2);
  // ---- TH-4: uang yang SUDAH dipindah ke brankas di tablet tidak terbalik walau status langkah amankan tergeser ke "belum"
  reset(); var r8 = hlSusunKirim({ lembar: { 100000: 24 }, receh: '80.000', amankan: 'sudah' }, BEN, w5('21:00')); simpan(r8); var M8 = r8.dokumen ? r8.dokumen[0].data : {};
  var P8 = hlTerapkan(M8.id, {}); var D8 = DT(Object.assign({}, P8.patch, { status: Object.assign({}, P8.patch.status, { amankan: 'belum' }) })); var H8 = hitungTutup(D8, new Date(I + 'T22:00:00')); var T8 = susunTutup(D8, w5('22:00'), false);
  var pd8 = dok(T8, 'pindahUang', 'pd-' + I)[0] || {}; var S8 = saldoKantong(I);
  cek('TH-4 tablet memindah Rp2.287.500 (hitungan 2.480.000 − kembalian 192.500); status amankan tergeser "belum" → tetap ditulis pindahUang 2.287.500, laci = laci sekarang − 2.287.500, brankas +2.287.500, bukan "tidak dikerjakan"',
    M8.amankan === 2287500 && !T8.tolak && pd8.nominal === 2287500 && H8.amankanJadi === 2287500 && T8.titik.laci === H8.hitungKini - 2287500 && T8.titik.brankas === Math.round(S8.brankas + (H8.RL.susulan ? H8.RL.susulan.brankas : 0)) + 2287500
    && H8.dilewati.indexOf('Amankan laci') < 0 && (H8.status.find(function (s) { return s.id === 'amankan'; }) || {}).st === 'beres', [M8.amankan, T8.tolak, pd8, H8.amankanJadi, T8.titik, H8.hitungKini, H8.dilewati]);
  Object.keys(simpanC).forEach(function (k) { pasok(k, simpanC[k]); });
})();
print(J(hasil));
"""


def baca_semua():
    return dict((b, open(os.path.join(AKAR, b), encoding='utf-8').read()) for b in list(dict.fromkeys(MODUL + STATIS)))


def rakit(t):
    isi = lambda m: t[m] if m in t else open(os.path.join(AKAR, m), encoding='utf-8').read()
    return '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(isi(m)) for m in bundel_baru.lengkapi(MODUL)])


def jalankan(t):
    js = UB.JAM_TETAP + rakit(t) + '\nvar KOTAK = ' + json.dumps(kotak()) + ';\n' + SKENARIO
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    keluar = (r.stdout or '').strip().split('\n')[-1] if r.stdout else ''
    if r.returncode != 0 or not keluar.startswith('['): return [{'nama': 'jsc jalan', 'ok': False, 'ket': ((r.stderr or '') + (r.stdout or ''))[-1500:]}]
    return json.loads(keluar)


def tanpa_komentar_js(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return '\n'.join(re.sub(r'(^|\s)//.*$', '', x) for x in s.split('\n'))


def periksa_statis(t):
    c = []; ok = lambda n, x, k='': c.append({'nama': 'statis: ' + n, 'ok': bool(x), 'ket': k})
    buta = [b for b in (HLP, HLL) if re.search(r'seharusnya|selisih|rumusLaci|ringkasHari|hitungTutup|saldoKantong', tanpa_komentar_js(t[b]))]
    ok('HITUNG BUTA: panel & logika tablet tidak menyentuh seharusnya / selisih / rumus laci', not buta, buta)
    ok('logika & panel tablet tidak menulis sendiri (hanya menyusun; tulis lewat penulis layar)', not re.search(r'tulisDokumen|setDoc|writeBatch|import .*firebase', t[HLL] + t[HLP]))
    M = t[MN]
    ok('Menu akun tablet: kartu Tutup hari untuk Penjaga laci (hlTampil) + aksinya', "${hlTampil(akunM) ? kartuTutupTablet(s, { akun: akunM, kini: kini() }) : ''}" in M and "aksiTutupTablet({ set, st, tulis, akun: opsi.akun, waktu })" in M)
    ok('kartu tablet hanya untuk Penjaga laci yang kisi hitungLaci-nya bukan "tidak"', "akun.peran === 'ben' && hakAkun(akun, 'hitungLaci') !== 'tidak'" in t[HLP])
    U = t[UG]
    ok('Uang › Tutup hari: hitungan tablet di blok laci & di lembar yang sudah tertutup (tutup ulang)', "const laci = h`<div>${pitaHitungTablet(s, d, H, false)}" in U and "${pitaHitungTablet(s, d, H, true)}" in U and 'data-aksi="tdHlPakai"' in U and 'data-aksi="tdHlTolakBuka"' in U)
    ok('Uang › Uang keluar: pita hitungan laci menunggu → buka Tutup hari', 'data-k="hl-pita"' in U and 'data-aksi="tdHlKeTutup"' in U)
    # paket A (TH-4 / TH-2 / UK-5 tampilan, 2 Des 2026): langkah amankan terkunci selama hitungan tablet dipakai + pita catatan laci tanpa jam
    tl = re.search(r"tdLangkah: \(\{ kLangkah: k, st: nilai \}\) => \{(.*?)\n", U); tl = tl.group(1) if tl else ''
    ok('tdLangkah memeriksa amankanTetap SEBELUM mengubah status (langkah amankan dari tablet tidak bisa dibuka)', 0 <= tl.find("if (k === 'amankan' && H.amankanTetap) return set(") < tl.find('ubahDraf(') , tl[:160])
    ok('tombol amankan terkunci berlabel "✓ Sudah dipindah di tablet Rp…" tanpa "ketuk untuk membuka lagi"', "(k === 'amankan' && H.amankanTetap ? '✓ Sudah dipindah di tablet ' + RP(H.amankanTetap) : '✓ ' + label + ' — ketuk untuk membuka lagi')" in U)
    ok('pita hitungan tablet menyebut catatan laci hari ini tanpa jam (dianggap sebelum dihitung)', "H.tablet.sesudah.nTakBerjam + ' catatan laci hari ini tanpa jam — dianggap sebelum dihitung'" in U)
    ok('papan Persetujuan menolak "Setujui" hitungan laci; tindakan sama dengan tutup-hari-logika', "if (m.tindakan === SS_HITUNG_LACI && setuju) return { tolak:" in t[SL] and "export const SS_HITUNG_LACI = 'hitungLaci';" in t[SL] and "export const HL_TINDAKAN = 'hitungLaci';" in t[TDL])
    ok('kabar dalam aplikasi → layar Uang untuk hitungan laci', "hitungLaci: 'Hitungan laci dari tablet'" in t[KB] and "m.tindakan === 'hitungLaci' ? 'uang' : 'menu'" in t[KB])
    ok('push HP menyebut hitungan laci & membuka Uang', "hitungLaci: 'Hitungan laci'" in t[FN] and "t === 'barangMasuk' || t === 'hitungLaci' ? 'uang' : 'menu'" in t[FN])
    ok('index.html memuat logika & panel tutup hari tablet (modulepreload)', '<link rel="modulepreload" href="js/layar/tutup-tablet-logika.js">' in t[IDX] and '<link rel="modulepreload" href="js/layar/tutup-tablet-panel.js">' in t[IDX])
    ok('rules v16: hitungan lewat stafHitungLaci([ben]) && tglStaf; aturanToko/tutupHari terbaca ben', "(stafHitungLaci(['ben']) && tglStaf('tanggal'))" in t[RULES] and ("(id == 'tutupHari' && staf(['ben']))" in t[RULES] or "(id in ['tutupHari', 'kepatuhan'] && staf(['ben']))" in t[RULES]))   # v22 (26 Nov 2026): + kalender kepatuhan di baris yang sama
    return c


def periksa(t, diam=False):
    c = jalankan(t) + periksa_statis(t)
    g = [x for x in c if not x['ok']]
    if not diam:
        for x in c: print(('✓ ' if x['ok'] else '✗ ') + x['nama'] + ('' if x['ok'] else ' → ' + str(x['ket'])[:700]))
        print('TUTUP HARI DARI TABLET: %d lulus · %d gagal' % (len(c) - len(g), len(g)))
    return g


def main():
    t = baca_semua()
    if '--kontrol' in sys.argv:
        L = t[HLL]; P = t[HLP]; T = t[TDL]; A = t[AK]; S = t[SL]; R = t[RULES]
        rusak = [
            ('tablet menampilkan angka seharusnya (hitung buta bocor)', HLP, P.replace('<div class="th-baris jumlah"><span>Dihitung</span>', '<div class="th-baris jumlah"><span>Dihitung · seharusnya ${RP(rumusLaci(H.iso).seharusnya)}</span>')),
            ('lembar tablet membawa seharusnya', HLL, L.replace("  return { iso, A, pecahan, receh:", "  return { seharusnya: 0, iso, A, pecahan, receh:")),
            ('pindah ke brankas memakai kembalian bawaan, bukan angka owner', HLL, L.replace("const kembalian = A.kembalian;", "const kembalian = 500000;")),
            ('amankan ditebak walau setelan owner tak terbaca', HLL, L.replace("const amankanBisa = A.dariOwner;", "const amankanBisa = true;")),
            ('hitungan bertanggal tulis, bukan hari yang ditutup', HLL, L.replace("tanggal: H.iso, jam: w.jam, tanggalTulis: w.tanggal", "tanggal: w.tanggal, jam: w.jam, tanggalTulis: w.tanggal")),
            ('Ben tidak memindah tapi amankan dianggap beres', HLL, L.replace("amankan: b.amankan > 0 ? 'beres' : 'lewat'", "amankan: 'beres'")),
            ('karyawan boleh mengirim hitungan (penjaga kiriman)', AK, A.replace("if (P !== 'ben' || (hak.hitungLaci || 'tidak') === 'tidak'", "if ((hak.hitungLaci || 'tidak') === 'tidak'")),
            ('akun tablet tidak mendengar setelan tutup hari', AK, A.replace(".concat(akun.peran === 'ben' ? (DOK_BEN[n] || []).concat(DOK_BEN_PATUH[n] || []) : [])", ".concat(akun.peran === 'ben' ? (DOK_BEN_PATUH[n] || []) : [])")),   # v22: DOK_BEN (tutup hari) hilang, kalender tetap
            # paket A (TH-4, TH-5, TH-6)
            ('TH-4: amankan dari tablet mengikuti status langkah (pindah uang tidak ditulis, titik laci kelebihan)', TDL, T.replace("const st = amankanKunci ? Object.assign({}, D.status || {}, { amankan: 'beres' }) : (D.status || {});", "const st = D.status || {};")),
            ('TH-5: tutup ulang menghapus penyesuaian timbang tanpa syarat', TDL, T.replace("if (x.dariTutup !== iso || !ditimbangUlang[x.merk]) return;", "if (x.dariTutup !== iso) return;")),
            ('TH-5: tutup ulang bertimbang menghapus penyesuaian SEMUA merek (merek yang keluar dari tiga besar hilang)', TDL, T.replace("if (x.dariTutup !== iso || !ditimbangUlang[x.merk]) return;", "if (x.dariTutup !== iso || !(D.status && D.status.timbang === 'beres')) return;")),
            ('TH-5: sistem tutup ulang tanpa mengurangi penyesuaian lama (timbang ulang angka sama = penyesuaian hilang)', TDL, T.replace("tdB1(m.sistem - (pyLama[m.merk] || 0) - kgPakai)", "tdB1(m.sistem - kgPakai)")),   # K31: pembanding juga dikurangi beras hari baru
            ('TH-5: jejak koreksiBatal penyesuaian yang diganti tidak dibawa', TDL, T.replace("jejakLama[m.merk] ? { koreksiBatal: jejakLama[m.merk] } : {}", "{}")),
            ('TH-5: timbang tutup sebelumnya tidak dibawa (tutup ulang menyebutnya dilewati)', TDL, T.replace("!(l[0] === 'timbang' && timbangDibawa.length)", "true")),
            ('TH-5/6: sistem tablet selalu dikurangi penyesuaian lama (timbangan sebelum tutup ikut dikurangi)', TDL, T.replace("const tabletSesudahTutup = !!(D.dariHitung && R.sudah && wtSaatCatatan(D.hitungTgl || iso, D.hitungJam) > wtSaatTutup(R.sudah.tanggal, R.sudah.jam));", "const tabletSesudahTutup = !!(D.dariHitung && R.sudah);")),
            ('TH-5/6: sistem tablet tidak pernah dikurangi penyesuaian lama', TDL, T.replace("const tabletSesudahTutup = !!(D.dariHitung && R.sudah && wtSaatCatatan(D.hitungTgl || iso, D.hitungJam) > wtSaatTutup(R.sudah.tanggal, R.sudah.jam));", "const tabletSesudahTutup = false;")),
            ('TH-6: sistem timbang tablet diabaikan (jualan sesudah ditimbang jadi lebih palsu)', TDL, T.replace("const ts = D.dariHitung && D.timbangSistem && typeof D.timbangSistem[m.merk] === 'number' && isFinite(D.timbangSistem[m.merk]) ? D.timbangSistem[m.merk] : null;", "const ts = null;")),
            ('TH-6: Pakai hitungan tidak membawa sistem saat ditimbang', HLL, L.replace("hitungCatatan: b.catatan || null, timbangSistem, sesudahKeluar: null },", "hitungCatatan: b.catatan || null, sesudahKeluar: null },")),
            ('TH-6: Lepas hitungan tidak mengosongkan sistem saat ditimbang', HLL, L.replace("hitungCatatan: null, timbangSistem: null, sesudahKeluar: null };", "hitungCatatan: null, sesudahKeluar: null };")),
            ('catatan sesudah hitungan tidak dihitung (selisih berubah)', TDL, T.replace("const hitungKini = hitung + (tablet ? tablet.sesudah.net : 0);", "const hitungKini = hitung;")),
            ('paket A: uang laci sesudah hitungan hanya membaca jam baris mesin (prive, tagihan, gaji, kedatangan, kantong = LEBIH palsu)', TDL, T.replace("const j = jamGerak(r).jam; if (!j) { out.nTakBerjam++; return; }", "const j = String(r.jam || '').slice(0, 5); if (!j) { out.nTakBerjam++; return; }")),
            ('paket A: dariTablet tanpa hari hitungan ditulis (jendela tablet tidak dikenali)', TDL, T.replace(", amankan: H.amankanTetap || 0, tglTulis: String(D.hitungTgl || iso) };", ", amankan: H.amankanTetap || 0 };")),
            ('paket A: penutupan tanpa tanda aturanSusulan', TDL, T.replace("sistemBaru: true, aturanSusulan: 2, dihitung:", "sistemBaru: true, dihitung:")),
            ('hitungan lewat tengah malam ikut ditambah catatan sesudahnya', TDL, T.replace("if (!/^\\d\\d:\\d\\d$/.test(J) || String(tglTulis || '') !== String(iso)) return out;", "if (!/^\\d\\d:\\d\\d$/.test(J)) return out;")),
            ('laci tutupHari = hitungan tablet, bukan laci saat ditutup', TDL, T.replace("kasFisikLaci: H.laciBuku,", "kasFisikLaci: H.hitung,")),   # K31: laci saat ditutup = laciBuku (hitungKini − uang hari baru yang dipisah)
            ('paket A: langkah amankan dari tablet bisa dibuka lagi (penjaga dicabut)', UG, t[UG].replace("if (k === 'amankan' && H.amankanTetap) return set(", "if (false) return set(")),
            ('paket A: label amankan terkunci kembali "ketuk untuk membuka lagi"', UG, t[UG].replace("(k === 'amankan' && H.amankanTetap ? '✓ Sudah dipindah di tablet ' + RP(H.amankanTetap) : '✓ ' + label + ' — ketuk untuk membuka lagi')", "'✓ ' + label + ' — ketuk untuk membuka lagi'")),
            ('paket A: pita tanpa kalimat catatan tanpa jam', UG, t[UG].replace("' catatan laci hari ini tanpa jam — dianggap sebelum dihitung'", "''")),
            ('brankas tablet diganti rumus', TDL, T.replace("amankanTetap !== null ? amankanTetap : Math.max(", "false ? amankanTetap : Math.max(")),
            ('hitungan dipakai tidak ditandai disetujui', TDL, T.replace("dipakai ? { status: 'disetujui', tutupJam: w.jam } :", "dipakai ? { status: 'menunggu' } :")),
            ('hitungan lain hari itu tetap menunggu', TDL, T.replace("(m.status || 'menunggu') === 'menunggu' && String(m.tanggal || '') === iso).forEach(", "(m.status || 'menunggu') === 'menunggu' && String(m.tanggal || '') === iso && H.tablet && String(m.id) === H.tablet.id).forEach(")),
            ('hitungan yang sudah ditolak masih bisa ditutup', TDL, T.replace("  if (H.tablet && (!hlPakai || (hlPakai.status || 'menunggu') !== 'menunggu')) return", "  if (false) return")),
            ('papan Persetujuan menyetujui hitungan (hari tidak tertutup)', SL, S.replace("  if (m.tindakan === SS_HITUNG_LACI && setuju) return { tolak:", "  if (false) return { tolak:")),
            ('rules: hitungan laci dibuka untuk karyawan', RULES, R.replace("(stafHitungLaci(['ben']) && tglStaf('tanggal'))", "(stafHitungLaci(['ben', 'karyawan']) && tglStaf('tanggal'))")),
        ]
        kode = 0
        for nama, berkas, isi in rusak:
            if isi == t[berkas]: print('KONTROL BASI  ' + nama); kode = 3; continue
            t2 = dict(t); t2[berkas] = isi; g = periksa(t2, diam=True)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + (' → ' + g[0]['nama'][:100] if g else ''))
            if not g: kode = 3
        print('KONTROL: %d kerusakan' % len(rusak)); sys.exit(kode)
    sys.exit(1 if periksa(t) else 0)


if __name__ == '__main__':
    main()
