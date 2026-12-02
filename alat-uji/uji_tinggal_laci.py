#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_tinggal_laci.py — K33 (owner 2 Des 2026, butir tutup-hari-tablet-staf · TH-7): isian "tinggal di laci malam ini" di langkah Amankan laci (lembar owner).
Dijalankan ASLI di jsc di atas kotak pasir uji_tutup_tablet (ANGKA CONTOH, bukan angka toko) + layar Uang asli + statis.

Kejadian: jumlah yang dipindah ke brankas selalu = hitungan − sisihan − setelan kembalian (aturanToko/tutupHari.kembalian); owner kadang meninggalkan jumlah
lain di laci malam itu — brankas & patokan laci jadi tidak sesuai uangnya. Keputusan owner: ISIAN PER MALAM "tinggal di laci malam ini" (kosong = setelan
kembalian), hanya berlaku malam itu. Setelan kembalian TIDAK disentuh dan angkanya tidak diubah / disarankan. Tablet tetap memakai setelan kembalian.

Yang dipegang (kotak pasir 19 Sep, setelan kembalian CONTOH Rp500.000):
  A  · hitungan 2.480.000 tanpa sisih, isian 190.000 → dipindah 2.290.000, titik laci 190.000, jejak tutupHari.tinggalDiminta, kiriman TANPA dokumen aturanToko;
       sesudahnya setelan tetap 500.000, hitungan tablet (hlHitung) tetap memakai 500.000, malam berikutnya kembali ke setelan; rekap (malam ini & dari dokumen)
  B  · isian kosong (tanpa kolom / null / '' / spasi) → keluaran byte-sama satu sama lain, tanpa kolom tinggalDiminta, rekap & kabar tanpa isian (perilaku lama);
       --banding REV membandingkan dengan versi git sebelum K33
  C  · uang sudah dipindah di tablet (amankanTetap, K16/K25) → isian diabaikan (juga isian salah), dokumen byte-sama dengan tanpa isian
  D  · isian ditolak berkalimat: bukan angka, minus, lebih dari uang di laci (juga sesudah sisihan); Tutup ditahan selama Amankan beres; 0 boleh; bentuk rupiah
  E  · akur K31 (lewat 00.00, pilihan SEKARANG): isian = isi laci FISIK sesudah tutup; buku laci = isian − uang hari baru; pilihan SEBELUM = laci buku = isian
  F  · sanggahan K33 — TUTUP ULANG malam yang sama: isian kosong = isian tutup tadi (bukan setelan; tidak menyarankan memindah lagi), jejak isian dibawa ke
       dokumen baru bila tidak ada pemindahan baru (rekap, rekap dari dokumen, bacaTutup); isian diketik menang; tutup pertama tanpa isian tetap setelan;
       hitungan tablet yang memindah uang tidak membawa isian tadi
  G  · sanggahan K33 — hitungan tablet TIDAK dipindah (amankanTetap null) + catatan tunai sesudah jam hitung: dipindah & batas "lebih" dari laci SEKARANG
  L  · LAYAR ASLI Uang › Tutup hari (jsc, pemuat modul ES uji_layar_mulus): isian tampil di Amankan laci, ketik → angka berubah & langkah dibuka lagi,
       isian salah menolak langkah (dan blok Amankan tidak menulis rencana dari isian yang ditolak), mengosongkan isian sesudah ditandai membuka langkah lagi,
       Tutup lewat ketukan asli → dokumen & lembar tertutup menyebutnya, setelan tetap; tutup ulang (petunjuk "tadi malam ini", jejak tetap), isian 0 di lembar
       tertutup; hitungan tablet tidak dipindah → isian tampil, dipindah dari laci SEKARANG

    python3 alat-uji/uji_tinggal_laci.py               → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_tinggal_laci.py --kontrol     → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
    python3 alat-uji/uji_tinggal_laci.py --banding REV → keluaran tutup TANPA isian dibanding versi REV (git) — byte-sama
"""
import os, sys, json, copy, subprocess, tempfile

SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_uang_baru as UB  # noqa: E402
import uji_tutup_tablet as UT  # noqa: E402
JSC = UB.JSC
TDL = 'baru/js/layar/tutup-hari-logika.js'; HLL = 'baru/js/layar/tutup-tablet-logika.js'; HLP = 'baru/js/layar/tutup-tablet-panel.js'; UG = 'baru/js/layar/uang.js'
MODUL = UT.MODUL
STATIS = [UG, HLP]


def kotak():
    K = UT.kotak()
    # setelan tutup hari owner CONTOH: kembalian 500.000 (bukan angka toko)
    K['aturanToko'] = [dict(K['aturanToko'][0], kembalian=500000)]
    return K


SKENARIO = r"""
var hasil = []; var J = JSON.stringify;
function cek(nama, ok, ket) { hasil.push({ nama: nama, ok: !!ok, ket: ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket)) }); }
function blok(nama, f) { try { f(); } catch (e) { cek(nama + ': GALAT ' + String((e && e.message) || e), false, String((e && e.stack) || e)); } }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var _id = 0; var idU = function () { return 'k33-' + (++_id); };
var w = function (tgl, jam) { return { tanggal: tgl, jam: jam, kini: new Date(tgl + 'T' + jam + ':00+07:00').toISOString(), idUnik: idU }; };
var kini = function (tgl, jam) { return new Date(tgl + 'T' + jam + ':00'); };
var terap = function (r) { terapkanKeCache((r.dokumen || []).concat((r.hapus || []).map(function (h) { return { koleksi: h.koleksi, hapus: h.id }; }))); };
var dok = function (r, kol, id) { return ((r && r.dokumen) || []).filter(function (x) { return x.koleksi === kol && (id === undefined || String(x.data.id) === String(id)); }).map(function (x) { return x.data; }); };
var AWAL = {}; KOLEKSI.forEach(function (k) { AWAL[k.nama] = cacheMentah(k.cache).slice(); });
var reset = function (tambah) { Object.keys(AWAL).forEach(function (k) { pasok(k, AWAL[k]); }); terapkanKeCache(tambah || []); };
var ALASAN = 'Belum tahu — dicari besok';
var I = '2026-09-19'; var K23 = kini(I, '23:00'); var W23 = w(I, '23:00');
var LEMBAR = { 100000: 24, 50000: 1, 20000: 1, 10000: 1 };   // 2.480.000
var DRAF = function (p) { return Object.assign({ lembar: LEMBAR, receh: 0, alasan: ALASAN, rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'beres' } }, p || {}); };
var susun = function (D, ww) { _id = 0; return susunTutup(D, ww || W23, false); };
var TD_ = function (iso) { return (ambilTutupHari() || []).find(function (x) { return x.tanggal === iso; }) || {}; };
var BEN = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', operatorId: 'o1', uid: 'uid-tablet' };
var adaKolom = function (o, k) { return !!o && Object.prototype.hasOwnProperty.call(o, k); };
var kirim = function (T) { return J({ tolak: T.tolak, dokumen: T.dokumen, hapus: T.hapus, titik: T.titik, teks: T.teks, patch: T.patch }); };   // kiriman tanpa H (H membawa isian draf apa adanya)
var BARIS_ISIAN = /\n  tinggal di laci malam ini   Rp190\.000 \(isian owner, bukan setelan kembalian\)\n/;

// ==================== A · isian 190.000, setelan 500.000 ====================
blok('A', function () {
  reset(); var AT0 = J(cacheMentah('aturan')); var tk0 = ambilTitikKas();
  var H0 = hitungTutup(DRAF(), K23); var H1 = hitungTutup(DRAF({ tinggal: '190.000' }), K23);
  cek('A0 setelan kembalian kotak pasir = 500.000; hitungan 2.480.000; isian kosong: dipindah 1.980.000, laci tinggal 500.000 (perilaku lama)',
    aturTutup().kembalian === 500000 && H0.hitung === 2480000 && H0.amankanN === 1980000 && H0.laciAkhir === 500000 && H0.tinggal === 500000 && H0.tinggalDiminta === null && H0.tinggalDipakai === null && H0.tolakTinggal === '',
    [aturTutup().kembalian, H0.hitung, H0.amankanN, H0.laciAkhir, H0.tinggal, H0.tinggalDiminta]);
  cek('A1 isian "190.000": dipindah = 2.480.000 − 0 − 190.000 = 2.290.000, laci tinggal 190.000, langkah Amankan boleh ditandai',
    H1.amankanN === 2290000 && H1.amankanBaru === 2290000 && H1.laciAkhir === 190000 && H1.tinggal === 190000 && H1.tinggalDiminta === 190000 && H1.tinggalDipakai === 190000 && H1.tolakTinggal === '' && H1.tolakAman === '' && H1.tolakTutup === '',
    [H1.amankanN, H1.laciAkhir, H1.tinggal, H1.tolakTinggal, H1.tolakAman, H1.tolakTutup]);
  var T1 = susun(DRAF({ tinggal: '190.000' })); var t1 = dok(T1, 'tutupHari')[0] || {}; var pd = dok(T1, 'pindahUang', 'pd-' + I)[0] || {};
  cek('A2 Tutup: laci dihitung 2.480.000, amankanJadi 2.290.000, laci dibawa ke besok 190.000, jejak tinggalDiminta 190.000; pindah uang laci → brankas 2.290.000',
    !T1.tolak && t1.kasFisikLaci === 2480000 && t1.amankanJadi === 2290000 && t1.kasAwalBesokLaci === 190000 && t1.tinggalDiminta === 190000 && pd.dari === 'laci' && pd.ke === 'brankas' && pd.nominal === 2290000,
    [T1.tolak, t1.kasFisikLaci, t1.amankanJadi, t1.kasAwalBesokLaci, t1.tinggalDiminta, pd]);
  cek('A3 titik kas (patokan besok): laci 190.000, brankas bertambah 2.290.000', T1.titik.laci === 190000 && T1.titik.brankas === tk0.brankas + 2290000 && t1.titik.laci === 190000, [T1.titik, tk0]);
  var kol = (T1.dokumen || []).map(function (x) { return x.koleksi; });
  cek('A4 kiriman TANPA dokumen aturanToko (setelan kembalian tidak ditulis)', kol.indexOf('aturanToko') < 0 && kol.indexOf('aturan') < 0 && !(T1.hapus || []).some(function (x) { return x.koleksi === 'aturanToko'; }), kol);
  cek('A5 rekap WA/Cetak menyebut isian; "Tinggal di laci" Rp190.000; kabar "laci ditinggal Rp190.000 (malam ini saja)"', BARIS_ISIAN.test(T1.teks) && /\nTinggal di laci               Rp190\.000\n/.test(T1.teks)
    && /\nDiamankan ke brankas          Rp2\.290\.000\n/.test(T1.teks) && / · laci ditinggal Rp190\.000 \(malam ini saja\)/.test(T1.patch.kabar), [T1.teks, T1.patch && T1.patch.kabar]);
  terap(T1);
  var Hd = tdHitungDariDok(TD_(I)); var Td = teksRekap(Hd, I, '23:00');
  cek('A6 rekap dari DOKUMEN (aplikasi dibuka ulang) menyebut isian; lembar tertutup membaca jejaknya (bacaTutup)', BARIS_ISIAN.test(Td) && Hd.tinggalDipakai === 190000 && bacaTutup(TD_(I)).tinggalDiminta === 190000
    && riwayatTutup(3)[0].tinggalDiminta === 190000, [Td, bacaTutup(TD_(I)).tinggalDiminta]);
  var Ht = hlHitung({ lembar: { 100000: 10 }, receh: '', timbang: {}, amankan: '' }, kini('2026-09-20', '21:00'));
  cek('A7 sesudah tutup: setelan kembalian TETAP 500.000 (aturanToko tidak berubah), hitungan tablet tetap memakai 500.000 (pindah 1.000.000 − 500.000)',
    aturTutup().kembalian === 500000 && J(cacheMentah('aturan')) === AT0 && Ht.kembalian === 500000 && Ht.pindah === 500000 && ambilTitikKas().laci === 190000, [aturTutup().kembalian, Ht.kembalian, Ht.pindah, ambilTitikKas().laci]);
  var H20 = hitungTutup({ lembar: { 100000: 10 }, receh: 0, alasan: ALASAN, sisih: null, timbang: {}, status: { laci: 'beres', amankan: 'beres' } }, kini('2026-09-20', '23:00'));
  cek('A8 malam berikutnya (draf baru, isian kosong) kembali ke setelan: laci 1.000.000 → dipindah 500.000, tinggal 500.000', H20.tinggal === 500000 && H20.amankanN === 500000 && H20.tinggalDiminta === null, [H20.tinggal, H20.amankanN]);
});

// ==================== B · isian kosong = perilaku lama byte-sama ====================
blok('B', function () {
  reset(); var dasar = DRAF(); delete dasar.tinggal;
  var V = [dasar, DRAF({ tinggal: null }), DRAF({ tinggal: '' }), DRAF({ tinggal: '   ' }), DRAF({ tinggal: undefined })].map(function (D) { return J(susun(D)); });
  var T = JSON.parse(V[0]); var t = dok(T, 'tutupHari')[0] || {};
  cek('B1 tanpa kolom / null / "" / spasi / undefined → kiriman, titik, rekap & kabar BYTE-SAMA', V.every(function (x) { return x === V[0]; }), V.map(function (x) { return x.length; }));
  cek('B2 isian kosong: dipindah 1.980.000, laci dibawa 500.000, TANPA kolom tinggalDiminta, rekap & kabar tanpa isian', !T.tolak && t.amankanJadi === 1980000 && t.kasAwalBesokLaci === 500000 && !adaKolom(t, 'tinggalDiminta')
    && !/tinggal di laci malam ini/.test(T.teks) && !/laci ditinggal/.test(T.patch.kabar) && T.titik.laci === 500000, [T.tolak, t.amankanJadi, t.kasAwalBesokLaci, Object.keys(t)]);
  var L = susun(DRAF({ tinggal: '190.000', status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' } })); var tl = dok(L, 'tutupHari')[0] || {};
  var L0 = susun(DRAF({ status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' } }));
  cek('B3 Amankan DILEWATI: isian tidak dipakai — tanpa pindah uang, tanpa jejak, kiriman byte-sama dengan tanpa isian', !L.tolak && !adaKolom(tl, 'tinggalDiminta') && dok(L, 'pindahUang').length === 0 && kirim(L) === kirim(L0), [L.tolak, Object.keys(tl)]);
});

// ==================== C · uang sudah dipindah di tablet (amankanTetap) — isian diabaikan ====================
blok('C', function () {
  reset();
  var R = hlSusunKirim({ lembar: LEMBAR, receh: '', amankan: 'sudah', timbang: {} }, BEN, w(I, '21:00')); var M = R.dokumen ? R.dokumen[0].data : null;
  if (M) pasok('persetujuan', cacheMentah('persetujuan').concat([M]));
  var P = hlTerapkan(M && M.id, { rekening: 'lewat', sisih: 'lewat', timbang: 'lewat' });
  var D0 = DRAF(Object.assign({}, P.patch, { alasan: ALASAN })); var D1 = Object.assign({}, D0, { tinggal: '190.000' }); var D2 = Object.assign({}, D0, { tinggal: 'abc' });
  var H0 = hitungTutup(D0, K23), H1 = hitungTutup(D1, K23), H2 = hitungTutup(D2, K23);
  cek('C1 tablet memindah hitungan − setelan 500.000 = 1.980.000 (amankanTetap); isian 190.000 DIABAIKAN: dipindah tetap 1.980.000, tanpa isian dipakai',
    M && M.amankan === 1980000 && M.kembalian === 500000 && P.patch.amankanTetap === 1980000 && H1.amankanN === 1980000 && H1.laciAkhir === 500000 && H1.tinggalDiminta === null && H1.tinggalDipakai === null && H1.tinggal === 500000 && H1.tolakTinggal === '',
    [M && M.amankan, P.patch && P.patch.amankanTetap, H1.amankanN, H1.laciAkhir, H1.tinggalDiminta]);
  cek('C2 isian SALAH ("abc") juga diabaikan — tidak menahan langkah maupun Tutup', H2.tolakTinggal === '' && H2.tolakAman === '' && H2.tolakTutup === '' && H2.amankanN === 1980000, [H2.tolakTinggal, H2.tolakAman, H2.tolakTutup]);
  var T0 = susun(D0), T1 = susun(D1), T2 = susun(D2);
  cek('C3 Tutup dari hitungan tablet: dokumen byte-sama dengan / tanpa isian (benar maupun salah), tanpa kolom tinggalDiminta', !T0.tolak && kirim(T1) === kirim(T0) && kirim(T2) === kirim(T0) && !adaKolom(dok(T1, 'tutupHari')[0], 'tinggalDiminta'),
    [T0.tolak, T1.tolak, T2.tolak]);
});

// ==================== D · isian ditolak berkalimat; bentuk rupiah ====================
blok('D', function () {
  reset();
  var tolakDari = function (v, p) { var D = DRAF(Object.assign({ tinggal: v }, p || {})); var H = hitungTutup(D, K23); var T = susun(D); return { tt: H.tolakTinggal, ta: H.tolakAman, tu: H.tolakTutup, tolak: T.tolak || '' }; };
  var a = tolakDari('abc'), b = tolakDari('-190000'), b2 = tolakDari('−190.000'), c = tolakDari('2.500.000');
  cek('D1 bukan angka: "Tinggal di laci hanya angka rupiah bulat (mis. 190000 atau 190.000)" — langkah Amankan & Tutup ditolak berkalimat sama', /^Tinggal di laci hanya angka rupiah bulat \(mis\. 190000 atau 190\.000\)$/.test(a.tt) && a.ta === a.tt && a.tu === a.tt && a.tolak === a.tt, a);
  cek('D2 minus (tanda - atau −): "tidak boleh minus — isi 0 bila laci dikosongkan"; ditolak', /^Tinggal di laci tidak boleh minus — isi 0 bila laci dikosongkan$/.test(b.tt) && b.tolak === b.tt && b2.tt === b.tt, [b, b2]);
  cek('D3 lebih dari uang di laci: "Tinggal di laci Rp2.500.000 lebih dari uang yang ada di laci (Rp2.480.000)"; Tutup ditolak', c.tt === 'Tinggal di laci Rp2.500.000 lebih dari uang yang ada di laci (Rp2.480.000)' && c.ta === c.tt && c.tolak === c.tt, c);
  var sis = { sisih: '100000', status: { laci: 'beres', rekening: 'lewat', sisih: 'beres', timbang: 'lewat', amankan: 'beres' } };
  var d = tolakDari('2.400.000', sis); var Hs = hitungTutup(DRAF(Object.assign({ tinggal: '190.000' }, sis)), K23);
  cek('D4 sesudah sisihan 100.000: isian 2.400.000 > 2.380.000 ditolak "(Rp2.380.000 sesudah disisihkan Rp100.000)"; isian 190.000 → dipindah 2.190.000, laci tinggal 190.000',
    d.tt === 'Tinggal di laci Rp2.400.000 lebih dari uang yang ada di laci (Rp2.380.000 sesudah disisihkan Rp100.000)' && d.tolak === d.tt && Hs.amankanN === 2190000 && Hs.laciAkhir === 190000 && Hs.sisihJadi === 100000, [d, Hs.amankanN, Hs.laciAkhir]);
  var lw = tolakDari('abc', { status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' } });
  cek('D5 isian salah tapi Amankan DILEWATI: kalimatnya tampil, Tutup TIDAK ditahan (isian tidak dipakai)', lw.tt !== '' && lw.tu === '' && lw.tolak === '', lw);
  var Z = susun(DRAF({ tinggal: '0' })); var z = dok(Z, 'tutupHari')[0] || {};
  cek('D6 isian 0 (laci dikosongkan) boleh: dipindah semua 2.480.000, laci dibawa 0, jejak tinggalDiminta 0', !Z.tolak && z.amankanJadi === 2480000 && z.kasAwalBesokLaci === 0 && z.tinggalDiminta === 0 && Z.titik.laci === 0, [Z.tolak, z.amankanJadi, z.tinggalDiminta]);
  // sanggahan K33: Rp0 adalah isian, bukan "kosong" — tidak boleh hilang di rekap, kabar, rekap dari dokumen, bacaTutup (pemeriksaan nilai-benar, bukan truthy)
  cek('D6b isian 0 di rekap WA/Cetak "  tinggal di laci malam ini   Rp0 (isian owner, bukan setelan kembalian)" dan kabar "· laci ditinggal Rp0 (malam ini saja)"',
    /\n  tinggal di laci malam ini   Rp0 \(isian owner, bukan setelan kembalian\)\n/.test(Z.teks) && / · laci ditinggal Rp0 \(malam ini saja\)/.test(Z.patch.kabar), [Z.teks, Z.patch && Z.patch.kabar]);
  terap(Z); var Hz = tdHitungDariDok(TD_(I)); var Tz = teksRekap(Hz, I, '23:00');
  cek('D6c isian 0 dari DOKUMEN: tdHitungDariDok.tinggalDipakai 0, rekap dari dokumen memuat baris Rp0, bacaTutup & riwayatTutup tinggalDiminta 0',
    Hz.tinggalDipakai === 0 && /\n  tinggal di laci malam ini   Rp0 \(isian owner, bukan setelan kembalian\)\n/.test(Tz) && bacaTutup(TD_(I)).tinggalDiminta === 0 && riwayatTutup(3)[0].tinggalDiminta === 0,
    [Hz.tinggalDipakai, bacaTutup(TD_(I)).tinggalDiminta, Tz]);
  reset();
  var Hp = hitungTutup(DRAF({ tinggal: '2.480.000' }), K23); var Tp = susun(DRAF({ tinggal: '2.480.000' })); var tp = dok(Tp, 'tutupHari')[0] || {};
  cek('D7 isian = seluruh laci: tidak ada yang dipindah — langkah ditolak "Isi laci tidak lebih dari yang ditinggal malam ini Rp2.480.000"', Hp.amankanN === 0 && Hp.tolakTinggal === '' && Hp.tolakAman === 'Isi laci tidak lebih dari yang ditinggal malam ini Rp2.480.000', [Hp.amankanN, Hp.tolakAman]);
  cek('D7b Tutup dengan isian itu (Amankan tertanda tapi tidak ada yang dipindah): tanpa pindah uang, TANPA jejak tinggalDiminta', !Tp.tolak && dok(Tp, 'pindahUang').length === 0 && !adaKolom(tp, 'tinggalDiminta') && tp.kasAwalBesokLaci === 2480000,
    [Tp.tolak, Object.keys(tp), dok(Tp, 'pindahUang')]);
  var Hk = hitungTutup(DRAF({ tinggal: null }), K23); var Hb = hitungTutup(DRAF({ lembar: { 100000: 5 } }), K23);
  cek('D8 isian kosong & laci ≤ setelan: kalimat lama "Isi laci tidak lebih dari uang kembalian Rp500.000"', Hk.tolakAman === '' && Hb.tolakAman === 'Isi laci tidak lebih dari uang kembalian Rp500.000', [Hk.tolakAman, Hb.tolakAman]);
  var bentuk = ['190000', '190.000', 'Rp 190.000', 'rp190.000', '190.000,-', '190.000,00', ' 190000 '].map(function (v) { return tdTinggalBaca(v).n; });
  var salah = ['19,5', '190.00', '1.90.000', '190k', '19O000'].map(function (v) { return tdTinggalBaca(v).tolak !== ''; });
  cek('D9 bentuk rupiah: 190000 / 190.000 / Rp 190.000 / 190.000,- / 190.000,00 = 190.000; "19,5", "190.00", "1.90.000", "190k", "19O000" ditolak', bentuk.every(function (n) { return n === 190000; }) && salah.every(Boolean), [bentuk, salah]);
  var Hn = hitungTutup(DRAF({ lembar: {}, tinggal: '9.000.000', status: {} }), K23);
  cek('D10 laci belum dihitung: isian besar belum dibandingkan (tanpa kalimat "lebih"), langkah Amankan "Hitung laci dulu"', Hn.tolakTinggal === '' && Hn.tolakAman === 'Hitung laci dulu', [Hn.tolakTinggal, Hn.tolakAman]);
});

// ==================== E · akur K31: tutup lewat 00.00 dengan uang hari baru ====================
blok('E', function () {
  reset([{ koleksi: 'penjualan', data: { id: 'j-hb', trxId: 'trx-hb', tanggal: '2026-09-20', jam: '00:30', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 3.5, beratKarungAcuan: 50, jumlahKarung: 0.07, hargaTotal: 50000, hppTotalSaatJual: 46000 } }]);
  var K1 = kini('2026-09-20', '01:00'); var W1 = w('2026-09-20', '01:00');
  var L2 = { 100000: 25, 20000: 1, 10000: 1 };   // 2.530.000 = 2.480.000 hari 19 Sep + 50.000 jualan 00.30
  var D = function (p) { return DRAF(Object.assign({ lembar: L2, laciSaat: '2026-09-20 00:50', tinggal: '190.000' }, p)); };
  var S = hitungTutup(D({ hariBaru: 'sekarang' }), K1); var T = susun(D({ hariBaru: 'sekarang' }), W1); var t = dok(T, 'tutupHari')[0] || {};
  cek('E1 SEKARANG: uang hari baru +50.000 dipisah (laci hari 19 Sep 2.480.000); isian dari uang FISIK: dipindah 2.530.000 − 190.000 = 2.340.000',
    S.hariBaru && S.hariBaru.net === 50000 && S.laciBuku === 2480000 && S.hitungKini === 2530000 && S.amankanN === 2340000, [S.hariBaru && S.hariBaru.net, S.laciBuku, S.amankanN]);
  cek('E2 SEKARANG: buku laci dibawa = 190.000 − 50.000 = 140.000; "di laci sebenarnya" Rp190.000 = isian; jejak tinggalDiminta 190.000',
    !T.tolak && t.kasAwalBesokLaci === 140000 && T.titik.laci === 140000 && t.tinggalDiminta === 190000 && /\n  di laci sebenarnya +Rp190\.000\n/.test(T.teks) && BARIS_ISIAN.test(T.teks), [T.tolak, t.kasAwalBesokLaci, t.tinggalDiminta, T.teks]);
  var B = hitungTutup(D({ hariBaru: 'sebelum' }), K1);
  cek('E3 SEBELUM 00.00: tidak ada yang dipisah — dipindah 2.340.000, laci dibawa 190.000', B.laciBuku === 2530000 && B.amankanN === 2340000 && B.laciAkhir === 190000, [B.laciBuku, B.amankanN, B.laciAkhir]);
  var Bd = hitungTutup(D({ hariBaru: 'sekarang', tinggal: '2.500.000' }), K1);
  cek('E4 batas "lebih dari uang yang ada" memakai uang FISIK (2.530.000): isian 2.500.000 boleh, 2.600.000 ditolak', Bd.tolakTinggal === '' && Bd.amankanN === 30000
    && hitungTutup(D({ hariBaru: 'sekarang', tinggal: '2.600.000' }), K1).tolakTinggal === 'Tinggal di laci Rp2.600.000 lebih dari uang yang ada di laci (Rp2.530.000)', [Bd.tolakTinggal, Bd.amankanN]);
});
// ==================== F · sanggahan K33: TUTUP ULANG di malam yang sama ====================
blok('F', function () {
  reset();
  var T1 = susun(DRAF({ tinggal: '900.000' })); var t1 = dok(T1, 'tutupHari')[0] || {}; terap(T1);
  var K2330 = kini(I, '23:30'), W2330 = w(I, '23:30'); var LEWAT = { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' };
  // draf tutup ulang = draf baru (uang.js mengosongkan draf sesudah Tutup); laci dihitung lagi 900.000, tidak ada catatan baru
  var DU = function (p) { return Object.assign({ lembar: { 100000: 9 }, receh: 0, alasan: ALASAN, rekPilih: '', rekNyata: '', sisih: null, tinggal: null, timbang: {}, status: LEWAT }, p || {}); };
  var ulang = function (D) { _id = 0; return susunTutup(D, W2330, true); };
  var ISIAN900 = /\n  tinggal di laci malam ini   Rp900\.000 \(isian owner, bukan setelan kembalian\)\n/;
  cek('F0 tutup 23:00 dengan isian 900.000 (setelan 500.000): dipindah 1.580.000, laci dibawa 900.000, jejak 900.000', !T1.tolak && t1.amankanJadi === 1580000 && t1.kasAwalBesokLaci === 900000 && t1.tinggalDiminta === 900000,
    [T1.tolak, t1.amankanJadi, t1.kasAwalBesokLaci, t1.tinggalDiminta]);
  var Hu = hitungTutup(DU(), K2330);
  cek('F1 TUTUP ULANG 23:30, isian kosong, laci 900.000: bawaan = isian tadi 900.000 (bukan setelan 500.000) — tidak menyarankan memindah 400.000 lagi; langkah Amankan ditolak "… Rp900.000 (isian tutup jam 23:00)"',
    Hu.koreksi && Hu.tinggalTadi === 900000 && Hu.tinggalBawaan === 900000 && Hu.tinggalDiminta === null && Hu.tinggal === 900000 && Hu.amankanN === 0 && Hu.tolakTinggal === ''
    && Hu.tolakAman === 'Isi laci tidak lebih dari yang ditinggal malam ini Rp900.000 (isian tutup jam 23:00)', [Hu.tinggalBawaan, Hu.tinggal, Hu.amankanN, Hu.tolakAman]);
  var Tb = ulang(DU()); var tb = dok(Tb, 'tutupHari')[0] || {};
  cek('F2 tutup ulang, Amankan dilewati: brankas malam ini tetap 1.580.000, laci dibawa 900.000; jejak isian DIBAWA (tinggalDiminta 900.000, riwayat[0] 900.000); rekap & kabar menyebut isian',
    !Tb.tolak && tb.amankanJadi === 1580000 && (dok(Tb, 'pindahUang', 'pd-' + I)[0] || {}).nominal === 1580000 && tb.kasAwalBesokLaci === 900000 && Tb.titik.laci === 900000 && tb.tinggalDiminta === 900000
    && (tb.riwayat || []).length === 1 && tb.riwayat[0].tinggalDiminta === 900000 && ISIAN900.test(Tb.teks) && / · laci ditinggal Rp900\.000 \(malam ini saja\)/.test(Tb.patch.kabar),
    [Tb.tolak, tb.amankanJadi, tb.kasAwalBesokLaci, tb.tinggalDiminta, (tb.riwayat || []).length, Tb.teks, Tb.patch && Tb.patch.kabar]);
  terap(Tb); var Hd = tdHitungDariDok(TD_(I)); var Td = teksRekap(Hd, I, '23:30');
  cek('F3 sesudah tutup ulang: rekap dari DOKUMEN, bacaTutup (lembar tertutup) & riwayatTutup masih menyebut isian 900.000', Hd.tinggalDipakai === 900000 && ISIAN900.test(Td)
    && bacaTutup(TD_(I)).tinggalDiminta === 900000 && riwayatTutup(3)[0].tinggalDiminta === 900000, [Hd.tinggalDipakai, bacaTutup(TD_(I)).tinggalDiminta, Td]);
  // penjaga: jejak hanya dibawa bila uang malam ini memang sudah diamankan (amankanLama > 0). Riwayat uang menolak membatalkan pd-tanggal ("betulkan lewat tutup
  // ulang"), jadi ini hanya untuk data tanpa dokumen pemindahan — tanpa uang di brankas, baris "isian owner" bertentangan dengan "Diamankan … dilewati"
  var tanpaPd = [{ koleksi: 'pindahUang', hapus: 'pd-' + I }]; terapkanKeCache(tanpaPd); var Hn = hitungTutup(DU(), K2330); var tn = dok(ulang(DU()), 'tutupHari')[0] || {};
  cek('F3b data tanpa pemindahan malam itu (pd-tanggal tidak ada): jejak TIDAK dibawa (tidak ada uang di brankas karena isian)', Hn.amankanLama === 0 && Hn.tinggalDipakai === null && !adaKolom(tn, 'tinggalDiminta'),
    [Hn.amankanLama, Hn.tinggalDipakai, Object.keys(tn)]);
  terap(Tb);
  var D4 = DU({ tinggal: '300.000', status: Object.assign({}, LEWAT, { amankan: 'beres' }) }); var H4 = hitungTutup(D4, K2330); var T4 = ulang(D4); var t4 = dok(T4, 'tutupHari')[0] || {};
  cek('F4 isian BARU 300.000 saat tutup ulang (yang diketik menang atas isian tadi): pindah tambahan 600.000, brankas malam ini 2.180.000, laci dibawa 300.000, jejak 300.000; isian 950.000 ditolak "(Rp900.000)"',
    H4.tinggal === 300000 && H4.amankanN === 600000 && !T4.tolak && t4.amankanJadi === 2180000 && t4.kasAwalBesokLaci === 300000 && t4.tinggalDiminta === 300000
    && hitungTutup(DU({ tinggal: '950.000' }), K2330).tolakTinggal === 'Tinggal di laci Rp950.000 lebih dari uang yang ada di laci (Rp900.000)', [H4.tinggal, H4.amankanN, T4.tolak, t4.amankanJadi, t4.kasAwalBesokLaci, t4.tinggalDiminta]);
  var D4b = DU({ tinggal: '300.000' }); var t4b = dok(ulang(D4b), 'tutupHari')[0] || {};
  cek('F4b isian baru 300.000 tapi Amankan DILEWATI: isian baru tidak dipakai — jejak tetap isian tadi 900.000 (uang di brankas dipindah karenanya)', t4b.tinggalDiminta === 900000 && t4b.amankanJadi === 1580000, [t4b.tinggalDiminta, t4b.amankanJadi]);
  // tutup pertama TANPA isian (setelan): tutup ulang tetap seperti dulu
  reset(); var S1 = susun(DRAF()); terap(S1);
  var D5 = DU({ lembar: { 100000: 5 } }); var H5 = hitungTutup(D5, K2330); var T5 = ulang(D5); var t5 = dok(T5, 'tutupHari')[0] || {};
  cek('F5 tutup pertama tanpa isian: tutup ulang tetap memakai setelan 500.000 — tanpa bawaan, tanpa jejak, kalimat lama "uang kembalian Rp500.000"',
    H5.tinggalTadi === null && H5.tinggalBawaan === null && H5.tinggal === 500000 && H5.amankanN === 0 && H5.tolakAman === 'Isi laci tidak lebih dari uang kembalian Rp500.000' && !T5.tolak
    && !adaKolom(t5, 'tinggalDiminta') && !/tinggal di laci malam ini/.test(T5.teks), [H5.tinggalBawaan, H5.tinggal, H5.tolakAman, T5.tolak, Object.keys(t5)]);
  // hitungan tablet SESUDAH tutup dengan isian: tablet memindah hitungan − setelan (angka tablet = fakta) — isian tadi tidak dipakai & tidak dibawa
  reset(); var T7a = susun(DRAF({ tinggal: '900.000' })); terap(T7a);
  var R7 = hlSusunKirim({ lembar: { 100000: 9 }, receh: '', amankan: 'sudah', timbang: {} }, BEN, w(I, '23:40')); var M7 = R7.dokumen ? R7.dokumen[0].data : null;
  if (M7) pasok('persetujuan', cacheMentah('persetujuan').concat([M7]));
  var P7 = hlTerapkan(M7 && M7.id, { rekening: 'lewat', sisih: 'lewat', timbang: 'lewat' }); var D7 = DRAF(Object.assign({}, P7.patch, { alasan: ALASAN }));
  var H7 = hitungTutup(D7, kini(I, '23:45')); _id = 0; var T7 = susunTutup(D7, w(I, '23:45'), true); var t7 = dok(T7, 'tutupHari')[0] || {};
  cek('F6 hitungan tablet 23:40 sesudah tutup dengan isian 900.000: tablet memindah 900.000 − setelan 500.000 = 400.000; tutup ulang dari hitungan itu TANPA bawaan & TANPA jejak isian',
    M7 && M7.amankan === 400000 && H7.amankanTetap === 400000 && H7.tinggalBawaan === null && H7.tinggalDipakai === null && !T7.tolak && !adaKolom(t7, 'tinggalDiminta') && t7.amankanJadi === 1980000 && t7.kasAwalBesokLaci === 500000,
    [M7 && M7.amankan, H7.amankanTetap, H7.tinggalBawaan, H7.tinggalDipakai, T7.tolak, t7.amankanJadi, t7.kasAwalBesokLaci, Object.keys(t7)]);
});

// ==================== G · sanggahan K33: hitungan tablet TIDAK dipindah + catatan tunai sesudah jam hitung ====================
blok('G', function () {
  reset([{ koleksi: 'penjualan', data: { id: 'j-sesudah', trxId: 'trx-sesudah', tanggal: I, jam: '21:30', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 21, beratKarungAcuan: 50, jumlahKarung: 0.42, hargaTotal: 300000, hppTotalSaatJual: 276000 } }]);
  var R = hlSusunKirim({ lembar: LEMBAR, receh: '', amankan: 'tidak', timbang: {} }, BEN, w(I, '21:00')); var M = R.dokumen ? R.dokumen[0].data : null;
  if (M) pasok('persetujuan', cacheMentah('persetujuan').concat([M]));
  var P = hlTerapkan(M && M.id, { rekening: 'lewat', sisih: 'lewat', timbang: 'lewat' });
  var DG = function (p) { return DRAF(Object.assign({}, P.patch, { alasan: ALASAN, status: Object.assign({}, (P.patch || {}).status, { laci: 'beres', amankan: 'beres' }) }, p || {})); };
  var H = hitungTutup(DG({ tinggal: '2.700.000' }), K23);
  cek('G1 tablet menghitung 2.480.000 jam 21:00 TIDAK dipindah (amankanTetap null), jual tunai 300.000 jam 21:30 → laci SEKARANG 2.780.000; isian 2.700.000 → dipindah 80.000, laci tinggal 2.700.000, tanpa tolak',
    !!M && M.amankan === 0 && P.patch.amankanTetap === null && H.amankanTetap === null && H.hitung === 2480000 && H.hitungKini === 2780000 && H.amankanN === 80000 && H.laciAkhir === 2700000
    && H.tolakTinggal === '' && H.tolakAman === '' && H.tolakTutup === '' && H.tinggalDipakai === 2700000, [M && M.amankan, H.hitung, H.hitungKini, H.amankanN, H.laciAkhir, H.tolakTinggal, H.tolakAman]);
  var Hl = hitungTutup(DG({ tinggal: '2.790.000' }), K23);
  cek('G2 batas "lebih" dari laci SEKARANG (hitungan + catatan sesudahnya): isian 2.790.000 ditolak "(Rp2.780.000)"', Hl.tolakTinggal === 'Tinggal di laci Rp2.790.000 lebih dari uang yang ada di laci (Rp2.780.000)', Hl.tolakTinggal);
  var T = susun(DG({ tinggal: '2.700.000' })); var t = dok(T, 'tutupHari')[0] || {};
  cek('G3 Tutup: pindah uang 80.000, laci dibawa 2.700.000, jejak 2.700.000, hitungan tablet asli 2.480.000 (tidak dipindah) di dariTablet', !T.tolak && (dok(T, 'pindahUang', 'pd-' + I)[0] || {}).nominal === 80000
    && t.kasAwalBesokLaci === 2700000 && t.tinggalDiminta === 2700000 && !!t.dariTablet && t.dariTablet.hitung === 2480000 && t.dariTablet.amankan === 0, [T.tolak, t.kasAwalBesokLaci, t.tinggalDiminta, t.dariTablet]);
});
print(J(hasil));
"""


# keluaran tutup TANPA isian untuk dibandingkan dengan versi git sebelum K33 (--banding REV): harus byte-sama
BANDING = r"""
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var _id = 0; var idU = function () { return 'k33-' + (++_id); };
var w = function (tgl, jam) { return { tanggal: tgl, jam: jam, kini: new Date(tgl + 'T' + jam + ':00+07:00').toISOString(), idUnik: idU }; };
var kini = function (tgl, jam) { return new Date(tgl + 'T' + jam + ':00'); };
var I = '2026-09-19'; var LEMBAR = { 100000: 24, 50000: 1, 20000: 1, 10000: 1 }; var ALASAN = 'Belum tahu — dicari besok';
var DRAF = function (p) { return Object.assign({ lembar: LEMBAR, receh: 0, alasan: ALASAN, rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'beres' } }, p || {}); };
var out = {};
var satu = function (nama, D, ww, k) { _id = 0; var T = susunTutup(D, ww, false); var H = hitungTutup(D, k); var t = ((T.dokumen || []).filter(function (x) { return x.koleksi === 'tutupHari'; })[0] || {}).data;
  out[nama] = { T: { tolak: T.tolak, perluYakin: T.perluYakin, dokumen: T.dokumen, hapus: T.hapus, titik: T.titik, teks: T.teks, patch: T.patch }, H: { amankanN: H.amankanN, laciAkhir: H.laciAkhir, tolakAman: H.tolakAman, tolakTutup: H.tolakTutup, rekap: rekapTutup(H) }, dariDok: t ? teksRekap(tdHitungDariDok(t), I, ww.jam) : null }; };
satu('biasa', DRAF(), w(I, '23:00'), kini(I, '23:00'));
satu('biasaNull', DRAF({ tinggal: null }), w(I, '23:00'), kini(I, '23:00'));
satu('biasaKosong', DRAF({ tinggal: '' }), w(I, '23:00'), kini(I, '23:00'));
satu('sisih', DRAF({ sisih: '100000', status: { laci: 'beres', sisih: 'beres', amankan: 'beres' } }), w(I, '23:00'), kini(I, '23:00'));
satu('amankanLewat', DRAF({ status: { laci: 'beres', amankan: 'lewat' } }), w(I, '23:00'), kini(I, '23:00'));
satu('lebihKecil', DRAF({ lembar: { 100000: 4 } }), w(I, '23:00'), kini(I, '23:00'));
var R = hlSusunKirim({ lembar: LEMBAR, receh: '', amankan: 'sudah', timbang: {} }, { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', operatorId: 'o1', uid: 'uid-tablet' }, w(I, '21:00'));
var M = R.dokumen ? R.dokumen[0].data : null; if (M) pasok('persetujuan', cacheMentah('persetujuan').concat([M]));
satu('tablet', DRAF(Object.assign({}, hlTerapkan(M && M.id, { rekening: 'lewat' }).patch, { alasan: ALASAN })), w(I, '23:00'), kini(I, '23:00'));
pasok('persetujuan', KOTAK.persetujuan || []);
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'j-hb', trxId: 'trx-hb', tanggal: '2026-09-20', jam: '00:30', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 3.5, beratKarungAcuan: 50, jumlahKarung: 0.07, hargaTotal: 50000, hppTotalSaatJual: 46000 } }]);
satu('lewatSekarang', DRAF({ lembar: { 100000: 25, 20000: 1, 10000: 1 }, laciSaat: '2026-09-20 00:50', hariBaru: 'sekarang' }), w('2026-09-20', '01:00'), kini('2026-09-20', '01:00'));
satu('lewatSebelum', DRAF({ lembar: { 100000: 25, 20000: 1, 10000: 1 }, laciSaat: '2026-09-20 00:50', hariBaru: 'sebelum' }), w('2026-09-20', '01:00'), kini('2026-09-20', '01:00'));
print(JSON.stringify(out));
"""


# ---------- L · layar ASLI Uang (pemuat modul ES uji_layar_mulus, DOM longgar — tanpa peramban) ----------
TAMPIL = r"""
__KINI = new __DateAsli('2026-11-24T16:00:00.000Z').getTime();   // 24 Nov 2026 23:00 WIB
var sessionStorage = localStorage;
var DOMM = __E['baru/js/inti/dom.js'], GR = __E['baru/js/inti/gerak.js'], D = __E['baru/js/data/toko.js'], TDX = __E['baru/js/layar/tutup-hari-logika.js'];
DOMM.pasang = function (akar, isi) { var s = isi && isi.__mentah ? isi.html : String(isi || ''); akar.__html = s; akar.__ids = {}; akar.firstElementChild = s ? {} : null; };
var DELEGASI_ASLI = DOMM.delegasi; DOMM.delegasi = function (akar, p) { akar.__aksi = p; akar.__kej = []; akar.dispatchEvent = function (e) { akar.__kej.push(e.type); return true; }; DELEGASI_ASLI(akar, p); };
GR.gulirkan = function () {}; GR.sekali = function () {}; GR.terbangkan = function () {};
if (__E['baru/js/layar/adegan.js']) { var AD = __E['baru/js/layar/adegan.js']; Object.keys(AD).forEach(function (k) { if (typeof AD[k] === 'function') AD[k] = function () { return 0; }; }); }
__sambungSemua();
__E['baru/js/inti/kunci.js'].setelKunci(false);
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) D.pasok(n, CAD[n]); });
localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-11-23', laci: 500000, brankas: 5000000, rekening: 2000000, amplop: 500000, diubahPada: '2026-11-23T14:00:00.000Z' }));
D.setelSumber('firestore', '');
var J = JSON.stringify, H = { cek: [] };
function ok(nama, syarat, ket) { H.cek.push({ nama: nama, ok: !!syarat, ket: syarat ? '' : String(ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket))).slice(0, 900) }); }
var OWNER = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'u-owner', email: 'owner@contoh.invalid' };
var AKUN = OWNER;
var __versi = 0; D.dengarkan(function () { __versi += 1; });
var opsi = { akun: function () { return AKUN; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, sekarang: function () { return null; }, statusRingkas: function () { return 'OWNER'; },
  pindah: function () {}, keTujuan: function () {}, versiData: function () { return __versi; }, keranjangJual: function () { return { keranjang: [], antrean: [], aktifId: null, sekarang: null }; },
  bukaHarga: function () {}, bukaStok: function () {}, bukaPelanggan: function () {}, bukaUang: function () {}, bukaLaporan: function () {}, bukaJual: function () {},
  periksaSambungan: function () { return Promise.resolve(true); }, setelLokasi: function () {}, namaiPerangkat: function () {}, antreLokal: function () { return { belum: [], ditolak: [] }; },
  buangDitolak: function () {}, tulisUlangDitolak: function () {}, statusTeks: function () { return ''; }, statusAwas: function () { return false; }, pemegang: function () { return null; },
  lokal: function () { return { antre: [], menunggu: 0, idPerangkat: 'p-mac', namaPerangkat: 'Mac', pemegang: null, offline: false, antreLokal: { belum: [], ditolak: [] }, parkir: [] }; } };
function __tuntas() { __kurasMikro(); __bingkai(); __kurasMikro(); }
function __sisa() { for (var i = 0; i < 200 && (__raf.length || __timer.length); i++) { if (__raf.length) __bingkai(); else { __jam += 100; __jalanTimer(__jam); } } }
var PENULIS = { tulis: function (daftar, hapus) { var ops = (daftar || []).concat((hapus || []).map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); D.terapkanKeCache(ops); return Promise.resolve({ antre: true }); },
  hapus: function (daftar) { return PENULIS.tulis([], daftar); } };
D.setelPenulis(PENULIS);
function elDari(ds, nilai, rute) { var el = new __El(); el.dataset = ds; el.value = nilai || ''; el.closest = function (sel) { return sel === '[data-' + rute + ']' ? el : null; }; return el; }
function klik(akar, nama, ds) { var el = elDari(Object.assign({ aksi: nama }, ds || {}), '', 'aksi');
  (akar.__dengar.click || []).forEach(function (f) { f({ target: el, preventDefault: function () {}, stopPropagation: function () {} }); }); __kurasMikro(); __tuntas(); __sisa(); }
function ketik(akar, nama, ds, v) { var f = akar.__aksi && akar.__aksi[nama]; if (!f) throw new Error('ketik tidak ada: ' + nama); var el = elDari(Object.assign({ ketik: nama }, ds || {}), v, 'ketik'); var r = f(v, el); __kurasMikro(); __tuntas(); __sisa(); return r; }
function pasangLayar(f, nama) { var a = new __El('main'); var L = __E['baru/js/layar/' + f + '.js'][nama](a, opsi); L.tampilkan(true); __tuntas(); __sisa(); return { a: a, L: L, s: function () { return L.keadaan.baca(); }, setel: function (p) { L.keadaan.setel(p); __tuntas(); __sisa(); } }; }
// 24 Nov (ANGKA CONTOH): patokan 23 Nov laci 500.000 + jual tunai 1.980.000 = seharusnya 2.480.000; setelan kembalian CONTOH 500.000
D.terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'k33a', trxId: 'k33a', tanggal: '2026-11-24', jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 1980000 / 14000 / 50, totalKg: 1980000 / 14000, hargaTotal: 1980000, hppTotalSaatJual: 1821600 } },
  { koleksi: 'aturanToko', data: { id: 'tutupHari', tanggal: '2026-09-01', jam: '09:00', persenSisih: 10, kembalian: 500000, maafSelisih: 5000, alasan: ['Salah kasih kembalian', 'Belum tahu — dicari besok'] } }]);
var AT0 = J(D.cacheMentah('aturan'));
var X = pasangLayar('uang', 'pasangLayarUang');
X.setel({ keluarga: 'tutup', draf: null });
[['100000', '24'], ['50000', '1'], ['20000', '1'], ['10000', '1']].forEach(function (x) { ketik(X.a, 'tdPecahanKetik', { p: x[0] }, x[1]); });
klik(X.a, 'tdLangkah', { kLangkah: 'laci', st: 'beres' }); klik(X.a, 'tdLangkah', { kLangkah: 'sisih', st: 'lewat' });
var h0 = X.a.__html || ''; var blokA = function (h) { var i = h.indexOf('data-k="blok-amankan"'); return i < 0 ? '' : h.slice(i, h.indexOf('data-k="blok-rekap"', i)); };
var a0 = blokA(h0);
ok('L1 owner menghitung 2.480.000 (PAS): blok Amankan laci memuat isian "Tinggal di laci malam ini" (kosong, petunjuk setelan kembalian Rp500.000); dipindah Rp1.980.000, laci tinggal Rp500.000',
  X.s().draf.status.laci === 'beres' && /PAS — tidak ada selisih/.test(h0) && /data-k="td-tinggal"><div class="label" style="font-size: 9\.5px;">Tinggal di laci malam ini<\/div><input class="ketik-nama" type="text" inputmode="numeric" placeholder="setelan kembalian Rp500\.000" value="" data-ketik="tdTinggal" data-k="td-tinggal-ketik">/.test(a0)
  && /data-k="td-tinggal-ket">Kosong = setelan kembalian Rp500\.000 · isi bila malam ini mau meninggalkan jumlah lain \(hanya malam ini\)</.test(a0)
  && /Dipindah ke brankas<\/span><span class="n" style="font-size: 18px;">Rp1\.980\.000</.test(a0) && /laci tinggal Rp500\.000 untuk kembalian besok/.test(a0) && /PINDAHKAN Rp1\.980\.000 ke brankas/.test(a0), [X.s().kabar, a0.slice(0, 1800)]);
klik(X.a, 'tdLangkah', { kLangkah: 'amankan', st: 'beres' }); var s1 = X.s().draf.status.amankan;
ketik(X.a, 'tdTinggal', {}, '190.000'); var a2 = blokA(X.a.__html || ''); var d2 = X.s().draf;
ok('L2 Amankan ditandai, lalu isian diketik "190.000": draf.tinggal "190.000", langkah DIBUKA LAGI (belum), dipindah Rp2.290.000, laci tinggal Rp190.000, "Hanya malam ini — setelan kembalian Rp500.000 tidak berubah"',
  s1 === 'beres' && d2.tinggal === '190.000' && d2.status.amankan === 'belum' && /Dipindah ke brankas<\/span><span class="n" style="font-size: 18px;">Rp2\.290\.000</.test(a2) && /value="190\.000" data-ketik="tdTinggal"/.test(a2)
  && /laci tinggal Rp190\.000 untuk kembalian besok/.test(a2) && /data-k="td-tinggal-ket">Hanya malam ini — setelan kembalian Rp500\.000 tidak berubah</.test(a2) && /PINDAHKAN Rp2\.290\.000 ke brankas/.test(a2) && J(D.cacheMentah('aturan')) === AT0,
  [s1, d2.tinggal, d2.status, a2.slice(0, 1800)]);
ketik(X.a, 'tdTinggal', {}, 'abc'); var a3 = blokA(X.a.__html || ''); klik(X.a, 'tdLangkah', { kLangkah: 'amankan', st: 'beres' }); var s3 = X.s();
ok('L3 isian "abc": kalimat merah di bawah isian, ketuk PINDAHKAN ditolak berkalimat, langkah tetap belum', /data-k="td-tinggal-ket">Tinggal di laci hanya angka rupiah bulat \(mis\. 190000 atau 190\.000\)</.test(a3) && /class="ket awas-teks"/.test(a3)
  && s3.draf.status.amankan !== 'beres' && /hanya angka rupiah bulat/.test(s3.kabar || '') && s3.kabarAwas === true, [s3.draf.status, s3.kabar, a3.slice(0, 1600)]);
// sanggahan K33: isian DITOLAK → jumlah dipindah belum bisa dihitung; blok tidak menulis rencana dari isian yang ditolak (atau dari setelan)
var BELUM = /Dipindah ke brankas<\/span><span class="n" style="font-size: 18px;">—<\/span>/; var BELUM_ARTI = /<b>Amankan laci<\/b> — belum bisa dihitung: betulkan isian tinggal di laci dulu, atau kosongkan/;
ketik(X.a, 'tdTinggal', {}, '2.500.000'); var a3b = blokA(X.a.__html || ''); ketik(X.a, 'tdTinggal', {}, '-190000'); var a3c = blokA(X.a.__html || '');
ok('L3b isian ditolak ("abc", "2.500.000" lebih dari laci 2.480.000, "-190000"): "Dipindah ke brankas —", "belum bisa dihitung"; TIDAK menulis "laci tinggal Rp…" / "brankas bertambah Rp…" / "Rp1.980.000"',
  [a3, a3b, a3c].every(function (a) { return BELUM.test(a) && BELUM_ARTI.test(a) && !/laci tinggal Rp/.test(a) && !/brankas bertambah Rp/.test(a) && !/Dipindah ke brankas<\/span><span class="n" style="font-size: 18px;">Rp/.test(a); })
  && /lebih dari uang yang ada di laci \(Rp2\.480\.000\)/.test(a3b) && /tidak boleh minus/.test(a3c), [a3.slice(0, 1400), a3b.slice(0, 1400), a3c.slice(0, 1400)]);
ketik(X.a, 'tdTinggal', {}, ''); var d4 = X.s().draf; ketik(X.a, 'tdTinggal', {}, '190.000');
klik(X.a, 'tdLangkah', { kLangkah: 'amankan', st: 'beres' }); var s5 = X.s().draf.status.amankan;
ok('L4 isian dikosongkan = kembali ke setelan (tinggal null); diketik lagi 190.000 → PINDAHKAN ditandai beres', d4.tinggal === null && s5 === 'beres', [d4.tinggal, s5]);
// sanggahan K33: isian DIKOSONGKAN sesudah langkah ditandai → jumlah dipindah turun ke setelan (1.980.000), langkah wajib dibuka lagi
ketik(X.a, 'tdTinggal', {}, ''); var d4b = X.s().draf; var a4b = blokA(X.a.__html || '');
ok('L4b Amankan ditandai dengan isian 190.000, lalu isian DIKOSONGKAN → langkah dibuka lagi (belum), PINDAHKAN kembali Rp1.980.000 (setelan)',
  d4b.tinggal === null && d4b.status.amankan === 'belum' && /PINDAHKAN Rp1\.980\.000 ke brankas/.test(a4b) && /Dipindah ke brankas<\/span><span class="n" style="font-size: 18px;">Rp1\.980\.000</.test(a4b), [d4b.tinggal, d4b.status, a4b.slice(0, 1400)]);
ketik(X.a, 'tdTinggal', {}, '190.000'); klik(X.a, 'tdLangkah', { kLangkah: 'amankan', st: 'beres' });
klik(X.a, 'tdTutup'); var h6 = X.a.__html || '';
var dk = (D.ambilTutupHari() || []).find(function (t) { return t.tanggal === '2026-11-24'; }) || {}; var pd = (D.ambilPindahUang() || []).find(function (p) { return String(p.id) === 'pd-2026-11-24'; }) || {};
ok('L5 TUTUP lewat ketukan asli: dokumen laci 2.480.000, amankanJadi 2.290.000, laci dibawa 190.000, tinggalDiminta 190.000; pindah uang 2.290.000; patokan laci 190.000',
  dk.kasFisikLaci === 2480000 && dk.selisih === 0 && dk.amankanJadi === 2290000 && dk.kasAwalBesokLaci === 190000 && dk.tinggalDiminta === 190000 && pd.nominal === 2290000 && D.ambilTitikKas().laci === 190000,
  [X.s().kabar, dk.kasFisikLaci, dk.amankanJadi, dk.kasAwalBesokLaci, dk.tinggalDiminta, pd, D.ambilTitikKas()]);
ok('L6 setelan kembalian TIDAK berubah (aturanToko sama persis, aturTutup 500.000); rekap WA menyebut isian; kabar "laci ditinggal Rp190.000 (malam ini saja)"',
  J(D.cacheMentah('aturan')) === AT0 && TDX.aturTutup().kembalian === 500000 && /\n  tinggal di laci malam ini   Rp190\.000 \(isian owner, bukan setelan kembalian\)\n/.test(X.s().rekapTeks || '')
  && /laci ditinggal Rp190\.000 \(malam ini saja\)/.test(X.s().kabar || ''), [TDX.aturTutup().kembalian, X.s().rekapTeks, X.s().kabar]);
ok('L7 lembar tertutup menyebut "Laci ditinggal Rp190.000 malam itu (isian owner malam itu, bukan setelan kembalian — setelannya tidak diubah)."',
  /data-k="tertutup"/.test(h6) && /data-k="st-tinggal">Laci ditinggal Rp190\.000 malam itu \(isian owner malam itu, bukan setelan kembalian — setelannya tidak diubah\)\.<\/div>/.test(h6), h6.slice(Math.max(0, h6.indexOf('tertutup')), h6.indexOf('tertutup') + 1800));
// ---------- sanggahan K33: TUTUP ULANG malam yang sama (23:30) lewat ketukan asli — laci dihitung lagi 190.000 ----------
var hitung190 = function () { [['100000', '1'], ['50000', '1'], ['20000', '2']].forEach(function (x) { ketik(X.a, 'tdPecahanKetik', { p: x[0] }, x[1]); }); klik(X.a, 'tdLangkah', { kLangkah: 'laci', st: 'beres' }); };
var dok24 = function () { return (D.ambilTutupHari() || []).find(function (t) { return t.tanggal === '2026-11-24'; }) || {}; };
__KINI = new __DateAsli('2026-11-24T16:30:00.000Z').getTime();
klik(X.a, 'tdKoreksi'); hitung190(); var a8 = blokA(X.a.__html || ''); var d8 = X.s().draf;
ok('L8 Tutup ulang (draf baru, isian kosong): petunjuk "tadi malam ini Rp190.000" & "Kosong = isian tadi malam ini Rp190.000 (tutup jam 23:00)"; dipindah Rp0, laci tinggal Rp190.000; langkah ditolak (bukan PINDAHKAN Rp…)',
  d8.tinggal === null && d8.status.laci === 'beres' && /placeholder="tadi malam ini Rp190\.000" value="" data-ketik="tdTinggal"/.test(a8)
  && /data-k="td-tinggal-ket">Kosong = isian tadi malam ini Rp190\.000 \(tutup jam 23:00\) · setelan kembalian Rp500\.000 tidak berubah</.test(a8)
  && /Dipindah ke brankas<\/span><span class="n" style="font-size: 18px;">Rp0</.test(a8) && /laci tinggal Rp190\.000 untuk kembalian besok/.test(a8) && /malam ini sudah diamankan Rp2\.290\.000/.test(a8)
  && /Isi laci tidak lebih dari yang ditinggal malam ini Rp190\.000 \(isian tutup jam 23:00\)/.test(a8) && !/PINDAHKAN Rp/.test(a8), [d8.tinggal, d8.status, a8.slice(0, 2200)]);
klik(X.a, 'tdLangkah', { kLangkah: 'amankan', st: 'lewat' }); klik(X.a, 'tdTutup'); klik(X.a, 'tdTutup'); var h9 = X.a.__html || ''; var d9 = dok24();
ok('L9 Tutup ulang (Amankan dilewati) lewat ketukan asli: brankas malam ini tetap 2.290.000, laci dibawa 190.000, jejak tinggalDiminta 190.000 DIBAWA; lembar tertutup & rekap WA tetap menyebut isian',
  d9.amankanJadi === 2290000 && d9.kasAwalBesokLaci === 190000 && d9.tinggalDiminta === 190000 && (d9.riwayat || []).length === 1 && /data-k="tertutup"/.test(h9)
  && /data-k="st-tinggal">Laci ditinggal Rp190\.000 malam itu/.test(h9) && /\n  tinggal di laci malam ini   Rp190\.000 \(isian owner, bukan setelan kembalian\)\n/.test(X.s().rekapTeks || '') && J(D.cacheMentah('aturan')) === AT0,
  [X.s().kabar, d9.amankanJadi, d9.kasAwalBesokLaci, d9.tinggalDiminta, (d9.riwayat || []).length, X.s().rekapTeks]);
// tutup ulang lagi 23:40: laci DIKOSONGKAN (isian 0) — lembar tertutup wajib menyebut Rp0 (bukan dianggap kosong)
__KINI = new __DateAsli('2026-11-24T16:40:00.000Z').getTime();
klik(X.a, 'tdKoreksi'); hitung190(); ketik(X.a, 'tdTinggal', {}, '0'); var a10 = blokA(X.a.__html || ''); klik(X.a, 'tdLangkah', { kLangkah: 'amankan', st: 'beres' }); klik(X.a, 'tdTutup'); klik(X.a, 'tdTutup');
var h10 = X.a.__html || ''; var d10 = dok24();
ok('L10 tutup ulang dengan isian "0": PINDAHKAN Rp190.000; dokumen tinggalDiminta 0, brankas malam ini 2.480.000, laci dibawa 0; lembar tertutup "Laci ditinggal Rp0 malam itu"; rekap WA baris Rp0',
  /PINDAHKAN Rp190\.000 ke brankas/.test(a10) && d10.tinggalDiminta === 0 && d10.amankanJadi === 2480000 && d10.kasAwalBesokLaci === 0 && D.ambilTitikKas().laci === 0
  && /data-k="st-tinggal">Laci ditinggal Rp0 malam itu \(isian owner malam itu, bukan setelan kembalian — setelannya tidak diubah\)\.<\/div>/.test(h10)
  && /\n  tinggal di laci malam ini   Rp0 \(isian owner, bukan setelan kembalian\)\n/.test(X.s().rekapTeks || ''), [X.s().kabar, d10.tinggalDiminta, d10.amankanJadi, d10.kasAwalBesokLaci, a10.slice(0, 1200)]);
// ---------- sanggahan K33: hari 25 Nov — hitungan tablet TIDAK dipindah (amankanTetap null) + jual tunai SESUDAH jam hitung ----------
// patokan sesudah 24 Nov: laci 0. 25 Nov (ANGKA CONTOH): jual tunai 1.000.000 jam 10:00, tablet menghitung 1.000.000 jam 21:00 (tidak dipindah), jual tunai 300.000 jam 21:30
__KINI = new __DateAsli('2026-11-25T16:00:00.000Z').getTime();
var jual25 = function (id, jam, harga) { return { koleksi: 'penjualan', data: { id: id, trxId: id, tanggal: '2026-11-25', jam: jam, caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: harga / 14000 / 50, totalKg: harga / 14000, hargaTotal: harga, hppTotalSaatJual: Math.round(harga * 0.92) } }; };
D.terapkanKeCache([jual25('k33b', '10:00', 1000000), jual25('k33c', '21:30', 300000),
  { koleksi: 'persetujuan', data: { id: 'hl-k33', tindakan: 'hitungLaci', status: 'menunggu', tanggal: '2026-11-25', jam: '21:00', tanggalTulis: '2026-11-25', hitung: 1000000, lembar: { 100000: 10 }, receh: 0, amankan: 0, kembalian: 500000, timbang: [], cekWadah: { dicek: 0, aktif: 0 }, mintaUid: 'u-tab', dari: 'Penjaga A', peran: 'ben', pada: '2026-11-25T14:00:00.000Z' } }]);
X.setel({ keluarga: 'tutup', draf: null, koreksi: false, yakinUlang: false }); klik(X.a, 'tdHlPakai', { id: 'hl-k33' }); var a11 = blokA(X.a.__html || ''); var d11 = X.s().draf;
ketik(X.a, 'tdTinggal', {}, '1.200.000'); var a12 = blokA(X.a.__html || ''); ketik(X.a, 'tdTinggal', {}, '1.350.000'); var a13 = blokA(X.a.__html || '');
ok('L11 hitungan tablet 21:00 Rp1.000.000 TIDAK dipindah dipakai (amankanTetap null) + jual 300.000 jam 21:30: isian TAMPIL; kosong → dipindah 1.300.000 − 500.000 = Rp800.000; isian 1.200.000 → Rp100.000 (dari laci SEKARANG); 1.350.000 ditolak "(Rp1.300.000)"',
  d11.dariHitung === 'hl-k33' && (d11.amankanTetap === null || d11.amankanTetap === undefined) && /data-k="td-tinggal"/.test(a11) && /Dipindah ke brankas<\/span><span class="n" style="font-size: 18px;">Rp800\.000</.test(a11)
  && /Dipindah ke brankas<\/span><span class="n" style="font-size: 18px;">Rp100\.000</.test(a12) && /laci tinggal Rp1\.200\.000 untuk kembalian besok/.test(a12) && !/lebih dari uang/.test(a12)
  && /data-k="td-tinggal-ket">Tinggal di laci Rp1\.350\.000 lebih dari uang yang ada di laci \(Rp1\.300\.000\)</.test(a13), [X.s().kabar, d11.dariHitung, d11.amankanTetap, a11.slice(0, 1200), a12.slice(0, 1200), a13.slice(0, 1200)]);
ok('L tidak ada galat tertangkap', __galat.length === 0, __galat.slice(0, 3));
print('@@HASIL@@' + J(H));
"""


def baca_semua():
    return dict((b, open(os.path.join(AKAR, b), encoding='utf-8').read()) for b in list(dict.fromkeys(MODUL + STATIS + [TDL, HLL])))


def rakit(t):
    isi = lambda m: t[m] if m in t else open(os.path.join(AKAR, m), encoding='utf-8').read()
    return '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(isi(m)) for m in bundel_baru.lengkapi(MODUL)])


def jalankan(t, skenario=SKENARIO, mentah=False):
    js = UB.JAM_TETAP + rakit(t) + '\nvar KOTAK = ' + json.dumps(kotak()) + ';\n' + skenario
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    keluar = (r.stdout or '').strip().split('\n')[-1] if r.stdout else ''
    if mentah: return keluar if r.returncode == 0 and keluar.startswith('{') else 'GALAT ' + ((r.stderr or '') + (r.stdout or ''))[-1500:]
    if r.returncode != 0 or not keluar.startswith('['): return [{'nama': 'jsc jalan', 'ok': False, 'ket': ((r.stderr or '') + (r.stdout or ''))[-1500:]}]
    return json.loads(keluar)


def jalankan_tampil(t):
    import modul_es  # noqa: E402
    import uji_layar_mulus as ULM  # noqa: E402
    ganti = {}
    for b in (UG, TDL, HLL):
        asli = open(os.path.join(AKAR, b), encoding='utf-8').read()
        if t.get(b, asli) != asli: ganti[b] = [(asli, t[b])]
    js, peta, urut = modul_es.bundel([UG], ULM.LINGKUNGAN, ganti or None)
    kode = js + '\nvar CAD = ' + json.dumps(ULM.kotak()) + ';\nvar JAM = ' + json.dumps(ULM.JAM) + ';\n' + TAMPIL
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(kode); p = f.name
    try: r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=600)
    finally: os.unlink(p)
    out = r.stdout or ''; i = out.find('@@HASIL@@')
    if i < 0: return [{'nama': 'L layar asli jalan', 'ok': False, 'ket': (r.stderr or out)[-1500:]}]
    return json.loads(out[i + 9:].strip().split('\n')[0])['cek']


def periksa_statis(t):
    c = []; ok = lambda n, x, k='': c.append({'nama': 'statis: ' + n, 'ok': bool(x), 'ket': k})
    U = t[UG]; T = t[TDL]; L = t[HLL]
    ok('Uang: draf kosong membawa tinggal: null (draf per malam — malam berikutnya kembali ke setelan)', "sisih: null, tinggal: null, timbang: {}, status: {} });" in U)
    ok('Uang: SATU isian tdTinggal, di blok Amankan laci, tidak tampil bila uang sudah dipindah di tablet', U.count('data-ketik="tdTinggal"') == 1 and "const tinggalIsian = H.amankanTetap ? '' : h`" in U
       and "${amankanBelum ? '—' : RP(H.amankanN)}</span></div>${tinggalIsian}<div class=\"ug-arti\">" in U)
    i = U.find('    tdTinggal: (v) =>'); j = U.find('\n    tdTimbang:', i); P = U[i:j] if i >= 0 and j > i else ''
    ok('Uang: penangan tdTinggal hanya mengubah draf (tidak menulis, tidak menyentuh setelan)', P != '' and 'ubahDraf(' in P and 'tulis(' not in P and 'susunAturTutup' not in P and 'aturT' not in P, P[:300])
    ok('tablet tetap memakai setelan kembalian: logika & panel tablet tidak membaca isian', 'tdTinggal' not in L and 'D.tinggal' not in L and 'tinggalDiminta' not in L and 'tdTinggal' not in t[HLP]
       and 'const amankanBisa = A.dariOwner; const kembalian = A.kembalian; const pindah = amankanBisa ? Math.max(0, hitung - kembalian) : 0;' in L)
    ok('logika tutup hari: setelan kembalian hanya ditulis lewat susunAturTutup (Atur), bukan saat Tutup', T.count("koleksi: 'aturanToko'") == 1 and "{ koleksi: 'aturanToko', data: { id: 'tutupHari'" in T)
    return c


def periksa(t, diam=False):
    c = jalankan(t) + jalankan_tampil(t) + periksa_statis(t)
    g = [x for x in c if not x['ok']]
    if not diam:
        for x in c: print(('✓ ' if x['ok'] else '✗ ') + x['nama'] + ('' if x['ok'] else ' → ' + str(x['ket'])[:900]))
        print('TINGGAL DI LACI MALAM INI (K33): %d lulus · %d gagal' % (len(c) - len(g), len(g)))
    return g


def banding(rev):
    t = baca_semua(); lama = dict(t)
    for b in (TDL, HLL):
        r = subprocess.run(['git', '-C', AKAR, 'show', rev + ':' + b], capture_output=True, text=True)
        if r.returncode != 0: print('git show gagal: ' + b + ' ' + r.stderr); sys.exit(1)
        lama[b] = r.stdout
    a = jalankan(lama, BANDING, mentah=True); b = jalankan(t, BANDING, mentah=True)
    if a.startswith('GALAT') or b.startswith('GALAT'): print(a[:800]); print(b[:800]); sys.exit(1)
    A = json.loads(a); B = json.loads(b); kode = 0
    for k in A:
        sama = json.dumps(A[k], sort_keys=True, ensure_ascii=False) == json.dumps(B[k], sort_keys=True, ensure_ascii=False)
        print(('SAMA     ' if sama else 'BERBEDA  ') + k + ' (' + rev + ' vs pohon kerja; ' + str(len(json.dumps(A[k]))) + ' byte)')
        if not sama: kode = 1; print('  lama: ' + json.dumps(A[k], ensure_ascii=False)[:1500]); print('  baru: ' + json.dumps(B[k], ensure_ascii=False)[:1500])
    sys.exit(kode)


def main():
    if '--banding' in sys.argv:
        i = sys.argv.index('--banding'); banding(sys.argv[i + 1] if i + 1 < len(sys.argv) else 'HEAD')
    t = baca_semua()
    if '--kontrol' in sys.argv:
        T = t[TDL]; U = t[UG]
        rusak = [
            ('D.tinggal diabaikan (isian tidak dipakai — dipindah tetap hitungan − setelan)', TDL, T.replace("tdTinggalBaca(D.tinggal);", "tdTinggalBaca(null);")),
            ('isian menulis aturanToko (setelan kembalian ikut diubah saat Tutup)', TDL, T.replace(
                "  if (H.tinggalDipakai !== null) dokTutup.tinggalDiminta = H.tinggalDipakai;\n",
                "  if (H.tinggalDipakai !== null) dokTutup.tinggalDiminta = H.tinggalDipakai;\n  const _k33 = []; if (H.tinggalDipakai !== null) _k33.push({ koleksi: 'aturanToko', data: Object.assign({}, ugAturDok('tutupHari') || { id: 'tutupHari' }, { kembalian: H.tinggalDipakai }) });\n")
             .replace("  const hapus = [];\n  if (H.mdrDicatat", "  const hapus = []; _k33.forEach((x) => dokumen.push(x));\n  if (H.mdrDicatat")),
            ('isian tetap dipakai walau uang sudah dipindah di tablet (amankanTetap)', TDL, T.replace("const TB = amankanTetap !== null ? { n: null, tolak: '' } : tdTinggalBaca(D.tinggal);", "const TB = tdTinggalBaca(D.tinggal);")),
            ('minus diterima (dijepit ke angka)', TDL, T.replace("  if (/^[-−]/.test(t)) return { n: null, tolak: 'Tinggal di laci tidak boleh minus — isi 0 bila laci dikosongkan' };\n", "")),
            ('bukan angka dijepit diam-diam ke 0', TDL, T.replace("if (!m) return { n: null, tolak: 'Tinggal di laci hanya angka rupiah bulat (mis. 190000 atau 190.000)' };", "if (!m) return { n: 0, tolak: '' };")),
            ('lebih dari uang di laci tidak ditolak', TDL, T.replace("tinggalDiminta > hitungKini - sisihBaru ?", "false ?")),
            ('batas "lebih" tidak memotong sisihan', TDL, T.replace("tinggalDiminta > hitungKini - sisihBaru ?", "tinggalDiminta > hitungKini ?")),
            ('langkah Amankan boleh ditandai dengan isian salah', TDL, T.replace("amankanTetap !== null ? '' : tolakTinggal ? tolakTinggal : !(amankanN > 0)", "amankanTetap !== null ? '' : !(amankanN > 0)")),
            ('Tutup tidak ditahan isian salah', TDL, T.replace("tolakTutup: tolakTutup || tolakTinggalTutup,", "tolakTutup,")),
            ('jejak tinggalDiminta tidak ditulis', TDL, T.replace("  if (H.tinggalDipakai !== null) dokTutup.tinggalDiminta = H.tinggalDipakai;\n", "")),
            ('jejak ditulis walau isian kosong (dokumen tidak byte-sama)', TDL, T.replace("  if (H.tinggalDipakai !== null) dokTutup.tinggalDiminta = H.tinggalDipakai;\n", "  dokTutup.tinggalDiminta = H.tinggalDipakai;\n")),
            ('jejak ditulis walau Amankan dilewati', TDL, T.replace(": amankanLama > 0 ? tinggalTadi : null;", ": amankanLama > 0 ? tinggalTadi : tinggalDiminta;")),
            ('rekap tanpa baris isian', TDL, T.replace("...(H.tinggalDipakai !== null && H.tinggalDipakai !== undefined ? [['  tinggal di laci malam ini',", "...(false ? [['  tinggal di laci malam ini',")),
            ('rekap dari dokumen tanpa isian', TDL, T.replace("tinggalDipakai: typeof dok.tinggalDiminta === 'number' && isFinite(dok.tinggalDiminta) ? dok.tinggalDiminta : null };", "tinggalDipakai: null };")),
            ('isian dari laci BUKU (tanpa uang hari baru), bukan uang fisik — tidak akur K31', TDL, T.replace("Math.max(0, hitungKini - sisihBaru - tinggal)", "Math.max(0, laciBuku - sisihBaru - tinggal)")),
            ('kalimat lama "uang kembalian" dipakai untuk isian', TDL, T.replace("(tinggalIsian !== null ? 'Isi laci tidak lebih dari yang ditinggal malam ini ' + RP(tinggalIsian) + (tinggalDiminta === null ? ' (isian tutup jam ' + String(R.sudah.jam || '') + ')' : '') : 'Isi laci tidak lebih dari uang kembalian ' + RP(A.kembalian))", "'Isi laci tidak lebih dari uang kembalian ' + RP(A.kembalian)")),
            ('Uang: isian dicabut dari langkah Amankan laci', UG, U.replace("${amankanBelum ? '—' : RP(H.amankanN)}</span></div>${tinggalIsian}<div class=\"ug-arti\">", "${amankanBelum ? '—' : RP(H.amankanN)}</span></div><div class=\"ug-arti\">")),
            ('Uang: ketikan tidak membuka langkah Amankan lagi', UG, U.replace("ubahDraf(Object.assign({ tinggal: t }, buka ?", "ubahDraf(Object.assign({ tinggal: t }, false ?")),
            ('Uang: isian kosong disimpan "" (bukan null — kembali ke setelan tidak jelas)', UG, U.replace("const t = String(v).trim() === '' ? null : String(v).slice(0, 16);", "const t = String(v).slice(0, 16);")),
            ('Uang: penangan menulis setelan kembalian', UG, U.replace("ubahDraf(Object.assign({ tinggal: t }, buka ?", "tulis(TD.susunAturTutup(Object.assign({}, TD.aturTutup(), { kembalian: t }), waktu())); ubahDraf(Object.assign({ tinggal: t }, buka ?")),
            ('Uang: "laci tinggal" tetap angka setelan', UG, U.replace("laci tinggal ${RP(H.tinggal)} untuk kembalian besok", "laci tinggal ${RP(H.A.kembalian)} untuk kembalian besok")),
            ('Uang: lembar tertutup tanpa jejak', UG, U.replace('data-k="st-tinggal">Laci ditinggal', 'data-k="st-x">Laci ditinggal')),
            ('Uang: draf kosong tanpa tinggal: null', UG, U.replace("sisih: null, tinggal: null, timbang: {}, status: {} });", "sisih: null, timbang: {}, status: {} });")),
            # --- sanggahan K33 ---
            ('tutup ulang melupakan isian tadi (bawaan R.sudah dicabut — kembali ke setelan)', TDL, T.replace("const tinggalBawaan = amankanTetap === null && tinggalDiminta === null ? tinggalTadi : null;", "const tinggalBawaan = null;")),
            ('tutup ulang tanpa isian tadi sama sekali (bawaan & jejak dari R.sudah dicabut)', TDL, T.replace("const tinggalTadi = R.sudah && typeof R.sudah.tinggalDiminta === 'number' && isFinite(R.sudah.tinggalDiminta) ? R.sudah.tinggalDiminta : null;", "const tinggalTadi = null;")),
            ('tutup ulang tanpa pemindahan baru tidak membawa jejak isian tadi', TDL, T.replace(": amankanLama > 0 ? tinggalTadi : null;", ": null;")),
            ('jejak isian tadi dibawa walau tutup pertama tidak memindah uang (amankanLama tidak diperiksa)', TDL, T.replace(": amankanLama > 0 ? tinggalTadi : null;", ": tinggalTadi;")),
            ('isian yang diketik kalah dari isian tadi saat tutup ulang', TDL, T.replace("const tinggalIsian = tinggalDiminta !== null ? tinggalDiminta : tinggalBawaan;", "const tinggalIsian = tinggalTadi !== null && amankanTetap === null ? tinggalTadi : tinggalDiminta !== null ? tinggalDiminta : tinggalBawaan;")),
            ('hitungan tablet yang memindah uang ikut membawa jejak isian tadi', TDL, T.replace("(amankanTetap === null ? tinggalIsian : null)", "(amankanTetap === null ? tinggalIsian : tinggalTadi)")),
            ('kalimat tolak tutup ulang tanpa jam isian tadi', TDL, T.replace("(tinggalDiminta === null ? ' (isian tutup jam ' + String(R.sudah.jam || '') + ')' : '')", "''")),
            ('jejak ditulis walau langkah tertanda tapi tidak ada yang dipindah (M6)', TDL, T.replace("const tinggalDipakai = amankanBaru > 0 ?", "const tinggalDipakai = beres('amankan') ?")),
            ('batas "lebih" memakai hitungan tablet, bukan laci SEKARANG (M4)', TDL, T.replace("tinggalDiminta > hitungKini - sisihBaru ?", "tinggalDiminta > hitung - sisihBaru ?")),
            ('dipindah dari hitungan tablet, bukan laci SEKARANG (M5)', TDL, T.replace("Math.max(0, hitungKini - sisihBaru - tinggal)", "Math.max(0, hitung - sisihBaru - tinggal)")),
            ('rekap membuang isian 0 (truthy, M1)', TDL, T.replace("...(H.tinggalDipakai !== null && H.tinggalDipakai !== undefined ? [['  tinggal di laci malam ini',", "...(H.tinggalDipakai ? [['  tinggal di laci malam ini',")),
            ('kabar membuang isian 0 (truthy, M2)', TDL, T.replace("(H.tinggalDipakai !== null ? ' · laci ditinggal '", "(H.tinggalDipakai ? ' · laci ditinggal '")),
            ('bacaTutup membuang jejak 0 (M7)', TDL, T.replace("tinggalDiminta: typeof dok.tinggalDiminta === 'number' && isFinite(dok.tinggalDiminta) ? dok.tinggalDiminta : null };", "tinggalDiminta: dok.tinggalDiminta || null };")),
            ('rekap dari dokumen membuang jejak 0 (M12)', TDL, T.replace("tinggalDipakai: typeof dok.tinggalDiminta === 'number' && isFinite(dok.tinggalDiminta) ? dok.tinggalDiminta : null };", "tinggalDipakai: dok.tinggalDiminta || null };")),
            ('Uang: lembar tertutup membuang isian 0 (truthy, M3)', UG, U.replace("${sudah.tinggalDiminta !== null ? h`", "${sudah.tinggalDiminta ? h`")),
            ('Uang: mengosongkan isian sesudah ditandai tidak membuka langkah (M11)', UG, U.replace("ubahDraf(Object.assign({ tinggal: t }, buka ?", "ubahDraf(Object.assign({ tinggal: t }, buka && t !== null ?")),
            ('Uang: isian ditolak tetap menulis angka dipindah', UG, U.replace("${amankanBelum ? '—' : RP(H.amankanN)}</span>", "${RP(H.amankanN)}</span>")),
            ('Uang: isian ditolak tetap menulis rencana (laci tinggal / brankas bertambah)', UG, U.replace("const amankanBelum = !!H.tolakTinggal;", "const amankanBelum = false;")),
            ('Uang: petunjuk tutup ulang tidak menyebut isian tadi', UG, U.replace("const tadi = H.tinggalBawaan !== null && H.tinggalBawaan !== undefined ?", "const tadi = false ?")),
            ('Uang: isian disembunyikan juga saat hitungan tablet TIDAK dipindah', UG, U.replace("const tinggalIsian = H.amankanTetap ? '' : h`", "const tinggalIsian = H.tablet ? '' : h`")),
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
