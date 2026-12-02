#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_sebelum_dihitung.py — K32 (owner 2 Des 2026, butir tutup-hari-tablet-staf · TH-3): catatan yang TERLAMBAT diketik bisa ditandai owner
"ini terjadi sebelum dihitung". Dijalankan ASLI di jsc di atas kotak pasir uji_tutup_tablet (ANGKA CONTOH, bukan angka toko) + layar Uang asli + statis.

Kejadian: tablet menghitung laci (mis. 21:00), lalu ada catatan laci yang DIKETIK sesudah jam hitung padahal kejadiannya sebelum dihitung (uangnya sudah ada di
laci saat dihitung) → lembar owner menambahkannya lagi ke "laci sekarang" → LEBIH palsu. Keputusan owner: di lembar Tutup hari (OWNER SAJA; tablet tidak melihat
tombolnya) tiap catatan "tercatat sesudah dihitung" tampil satu baris (jam, jenis, rupiah) dengan tombol "ini terjadi sebelum dihitung" → catatan itu keluar
dari hitungan malam itu; ketuk lagi = dibatalkan; jejak di tutupHari.dariTablet.dikeluarkan [{ id, ids, n, jam, jenis }].

Yang dipegang (kotak pasir 19 Sep, angka contoh):
  S · hitungan tablet 21:00 = seharusnya + 50.000, nota tunai 50.000 diketik 22:05 → tanpa tanda LEBIH 50.000; ditandai → PAS, laci saat ditutup = hitungan, jejak
      memuat id nota; tanda dibatalkan (ketuk lagi) → kembali LEBIH 50.000 dan dokumen byte-sama dengan tanpa tanda; id basi diabaikan; Pakai / Lepas hitungan
      mengosongkan tanda; rekap WA (malam ini & dari dokumen) menyebutnya
  NB · satu nota dua baris = SATU baris daftar (rupiah dijumlah, kedua id), ditandai → n berkurang 2
  K · batal nota yang ditandai SESUDAH tutup: selisih malam itu yang digeser (seperti catatan sebelum hitungan), laci dibawa & patokan tetap; hasil akhirnya SAMA
      dengan jalur tanpa tanda (laci dibawa yang dibetulkan) — selisih +50.000, laci = hitungan, patokan = hitungan
  RU · uang keluar laci 30.000 diketik 22:10 (terjadi sebelum dihitung): tanpa tanda KURANG 30.000 palsu, ditandai PAS; batal lewat Riwayat uang → malam itu
       KURANG 30.000 (selisih digeser), pulihkan → PAS lagi
  CM · (sanggahan K32) jendela berisi catatan yang DITANDAI dan yang TIDAK: batal yang tidak ditandai → jendela tablet (selisih tetap, laci dibawa −30.000);
       batal yang ditandai → selisih malam itu yang digeser — penyusun koreksi mencocokkan PER ID
  TG · (sanggahan K32) tagihan bulanan (baris mesin TANPA id dokumen) 100.000 dibayar dari laci sebelum hitungan, diketik 22:10: id TETAP bb|bulan|pos; ditandai,
       ditutup PAS, lalu DIBATALKAN lewat Riwayat uang → selisih 19 Sep KURANG 100.000, hitungan fisik / laci dibawa / patokan tetap, malam 20 Sep PAS; dipulihkan → PAS
  GJ · (sanggahan K32) sama untuk gaji (bonus lewat Uang › Upah, slip diketik 22:15): id TETAP = id slip; batal & pulih slip; id tetap label "(kotor …)" & tanpa slip
  HB · akur dengan K31: satu id di hariBaru.id malam D DAN di dikeluarkan malam D+1 → malam D tidak ditulis (K31), malam D+1 yang digeser (K32)
  L · LAYAR ASLI Uang › Tutup hari (jsc, pemuat modul ES uji_layar_mulus): owner melihat daftar & tombol, ketuk → PAS, ketuk lagi → LEBIH; akun tablet tidak melihat
      tombol dan ketukannya ditolak; Tutup lewat ketukan asli → dokumen menyimpan jejak, lembar tertutup menyebutnya. Notanya berbentuk seperti data toko
      (sanggahan K32): dua baris, id dokumen angka, tanpa trxId, grupNota = kunci baris ≠ id dokumen; id tombol DIBACA dari HTML yang digambar

    python3 alat-uji/uji_sebelum_dihitung.py              → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_sebelum_dihitung.py --kontrol    → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
"""
import os, sys, json, subprocess, tempfile

SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_uang_baru as UB  # noqa: E402
import uji_tutup_tablet as UT  # noqa: E402
import uji_jual_baru as UJ  # noqa: E402
JSC = UB.JSC
TDL = 'baru/js/layar/tutup-hari-logika.js'; WT = 'baru/js/layar/waktu-tutup-logika.js'; HLL = 'baru/js/layar/tutup-tablet-logika.js'; HLP = 'baru/js/layar/tutup-tablet-panel.js'
RUL = 'baru/js/layar/riwayat-uang-logika.js'; UG = 'baru/js/layar/uang.js'
MODUL = list(dict.fromkeys(UT.MODUL + [RUL] + UJ.MODUL))
STATIS = [UG, HLP]


SKENARIO = r"""
var hasil = []; var J = JSON.stringify;
function cek(nama, ok, ket) { hasil.push({ nama: nama, ok: !!ok, ket: ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket)) }); }
function blok(nama, f) { try { f(); } catch (e) { cek(nama + ': GALAT ' + String((e && e.message) || e), false, String((e && e.stack) || e)); } }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var _id = 0; var idU = function () { return 'k32-' + (++_id); };
var w = function (tgl, jam) { return { tanggal: tgl, jam: jam, kini: new Date(tgl + 'T' + jam + ':00+07:00').toISOString(), idUnik: idU }; };
var kini = function (tgl, jam) { return new Date(tgl + 'T' + jam + ':00'); };
var terap = function (r) { terapkanKeCache((r.dokumen || []).concat((r.hapus || []).map(function (h) { return { koleksi: h.koleksi, hapus: h.id }; }))); };
var dok = function (r, kol, id) { return ((r && r.dokumen) || []).filter(function (x) { return x.koleksi === kol && (id === undefined || String(x.data.id) === String(id)); }).map(function (x) { return x.data; }); };
var AWAL = {}; KOLEKSI.forEach(function (k) { AWAL[k.nama] = cacheMentah(k.cache).slice(); });
var reset = function (tambah) { Object.keys(AWAL).forEach(function (k) { pasok(k, AWAL[k]); }); terapkanKeCache(tambah || []); };
var ALASAN = 'Belum tahu — dicari besok';   // pilihan alasan kotak pasir — dipakai hanya bila selisih di luar yang dimaafkan (tanpa tanda: LEBIH 50.000)
var DRAF = function (p) { return Object.assign({ lembar: {}, receh: 0, alasan: ALASAN, rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: {} }, p || {}); };
var TD_ = function (iso) { return (ambilTutupHari() || []).find(function (x) { return x.tanggal === iso; }) || {}; };
var BEN = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', operatorId: 'o1', uid: 'uid-tablet' };
var I = '2026-09-19'; var K23 = kini(I, '23:00'); var W23 = w(I, '23:00');
var jualTunai = function (id, trx, jam, harga) { return { koleksi: 'penjualan', data: { id: id, trxId: trx, tanggal: I, jam: jam, caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: harga / 14000, beratKarungAcuan: 50, jumlahKarung: harga / 14000 / 50, hargaTotal: harga, hppTotalSaatJual: Math.round(harga * 0.92) } }; };
// hitungan tablet hari I jam 21:00 sebesar `n` (laci dihitung buta, tidak dipindah ke brankas) → persetujuan menunggu; → dokumen persetujuan
var hitungTablet = function (n) {
  var R = hlSusunKirim({ lembar: { 100000: Math.floor(n / 100000) }, receh: String(n % 100000), amankan: 'tidak', timbang: {} }, BEN, w(I, '21:00'));
  var M = R.dokumen ? R.dokumen[0].data : null; if (M) pasok('persetujuan', cacheMentah('persetujuan').concat([M])); return M || R;
};
var pakai = function (M) { var P = hlTerapkan(M.id, { rekening: 'lewat', sisih: 'lewat' }); return P; };
var baris = function (S) { return (S.daftar || []).map(function (x) { return [x.jam, x.jenis, x.rp, x.ids, x.keluar]; }); };

// ==================== S · nota tunai 50.000 diketik 22:05, kejadiannya sebelum hitungan 21:00 ====================
var S_ = {};
blok('S', function () {
  reset(); var RL0 = rumusLaci(I).seharusnya; var X = RL0 + 50000; S_.X = X;
  var M = hitungTablet(X); S_.M = M;
  terapkanKeCache([jualTunai('j-telat', 'trx-telat', '22:05', 50000)]);
  var P = pakai(M); var D0 = DRAF(P.patch); var H0 = hitungTutup(D0, K23); var S0 = H0.tablet.sesudah;
  cek('S0 hitungan tablet 21:00 = seharusnya sebelum nota (' + RL0 + ') + 50.000; Pakai mengosongkan tanda (sesudahKeluar null)', M.hitung === X && P.patch && P.patch.sesudahKeluar === null && H0.hitung === X, [M.hitung, X, P.patch && P.patch.sesudahKeluar]);
  cek('S1 daftar "tercatat sesudah dihitung": SATU baris 22:05 · Jual tunai · +50.000 (id baris = nota trx-telat, id dokumen j-telat), belum ditandai',
    J(baris(S0)) === J([['22:05', 'Jual tunai', 50000, ['j-telat'], false]]) && S0.daftar[0].id === 'trx-telat' && S0.n === 1 && S0.net === 50000 && S0.dikeluarkan.length === 0, S0);
  cek('S2 TANPA tanda: laci sekarang = hitungan + 50.000 → LEBIH Rp50.000 palsu (perilaku lama)', H0.hitungKini === X + 50000 && H0.seharusnya === RL0 + 50000 && H0.selisih === 50000 && /^LEBIH Rp50\.000/.test(H0.selisihTeks), [H0.hitungKini, H0.seharusnya, H0.selisih, H0.selisihTeks]);
  var D1 = Object.assign({}, D0, tdTandaiSebelum(D0, 'trx-telat')); var H1 = hitungTutup(D1, K23); var S1 = H1.tablet.sesudah;
  cek('S3 DITANDAI "ini terjadi sebelum dihitung": catatan keluar dari hitungan malam itu → laci sekarang = hitungan, PAS; net & n 0, dikeluarkan 1 (Rp50.000)',
    J(D1.sesudahKeluar) === J(['trx-telat']) && H1.hitungKini === X && H1.selisih === 0 && /^PAS/.test(H1.selisihTeks) && S1.net === 0 && S1.n === 0 && S1.netTercatat === 50000 && S1.dikeluarkan.length === 1 && S1.rpKeluar === 50000 && S1.daftar[0].keluar === true,
    [D1.sesudahKeluar, H1.hitungKini, H1.selisih, S1]);
  var T1 = susunTutup(D1, W23, false); var t1 = dok(T1, 'tutupHari')[0] || {}; S_.T1 = T1; S_.D1 = D1;
  cek('S4 Tutup: laci saat ditutup = hitungan ' + X + ', selisih 0, dariTablet.sesudah 0, JEJAK dariTablet.dikeluarkan memuat id {id trx-telat, ids [j-telat], n 50.000, jam 22:05, jenis}',
    !T1.tolak && t1.kasFisikLaci === X && t1.selisih === 0 && t1.dariTablet && t1.dariTablet.sesudah === 0 && t1.dariTablet.hitung === X
    && J(t1.dariTablet.dikeluarkan) === J([{ id: 'trx-telat', ids: ['j-telat'], n: 50000, jam: '22:05', jenis: 'Jual tunai' }]) && T1.titik.laci === X, T1.tolak || t1);
  cek('S5 rekap WA/Cetak: "ditandai sebelum dihitung +Rp50.000 tidak ditambah (1 catatan)", tanpa baris "tercatat sesudah dihitung"; kabar menyebutnya',
    /\n  ditandai sebelum dihitung   \+Rp50\.000 tidak ditambah \(1 catatan\)\n/.test(T1.teks) && !/tercatat sesudah dihitung/.test(T1.teks) && /1 catatan sesudah hitungan ditandai terjadi sebelum dihitung/.test(T1.patch.kabar), [T1.teks, T1.patch && T1.patch.kabar]);
  var Hd = tdHitungDariDok(t1); var Td = teksRekap(Hd, I, '23:00');
  cek('S6 rekap dari DOKUMEN (aplikasi dibuka ulang) tetap menyebut catatan yang ditandai; lembar tertutup membaca jejaknya (bacaTutup)', /\n  ditandai sebelum dihitung   \+Rp50\.000 tidak ditambah \(1 catatan\)\n/.test(Td)
    && bacaTutup(t1).tablet && bacaTutup(t1).tablet.dikeluarkan.length === 1, Td);
  var D2 = Object.assign({}, D1, tdTandaiSebelum(D1, 'trx-telat')); var H2 = hitungTutup(D2, K23);
  var _a = _id; var T0 = susunTutup(D0, W23, false); _id = _a; var T2 = susunTutup(D2, W23, false); var t0 = dok(T0, 'tutupHari')[0] || {}; var t2 = dok(T2, 'tutupHari')[0] || {};
  cek('S7 tanda DIBATALKAN (ketuk lagi): kembali LEBIH 50.000; dokumen tutup byte-sama dengan tanpa tanda, tanpa kolom dikeluarkan', J(D2.sesudahKeluar) === J([]) && H2.selisih === 50000 && H2.hitungKini === X + 50000
    && J(t2) === J(t0) && !('dikeluarkan' in (t2.dariTablet || {})) && t0.dariTablet.sesudah === 50000, [D2.sesudahKeluar, H2.selisih, J(t2) === J(t0), t2.dariTablet]);
  var H3 = hitungTutup(DRAF(Object.assign({}, P.patch, { sesudahKeluar: ['bukan-ada', 'trx-lain'] })), K23);
  cek('S8 id yang tidak ada di daftar (catatan sudah dibatalkan / hitungan lain) diabaikan; tanda kosong = tidak ada patch; Lepas hitungan mengosongkan tanda',
    H3.selisih === 50000 && H3.tablet.sesudah.dikeluarkan.length === 0 && J(tdTandaiSebelum(D0, '')) === J({}) && hlLepas({}).sesudahKeluar === null, [H3.selisih, hlLepas({}).sesudahKeluar]);
  cek('S9 tdSesudahHitung (dipakai serah laci & laporan) tidak berubah angkanya: net 50.000, n 1', tdSesudahHitung(I, I, '21:00').net === 50000 && tdSesudahHitung(I, I, '21:00').n === 1, tdSesudahHitung(I, I, '21:00'));
});

// ==================== NB · satu nota DUA baris diketik 22:20 = satu baris daftar ====================
blok('NB', function () {
  reset(); var X = rumusLaci(I).seharusnya + 80000; var M = hitungTablet(X);
  terapkanKeCache([jualTunai('j-telat2a', 'trx-telat2', '22:20', 50000), jualTunai('j-telat2b', 'trx-telat2', '22:20', 30000)]);
  var D0 = DRAF(pakai(M).patch); var S0 = hitungTutup(D0, K23).tablet.sesudah; var H1 = hitungTutup(Object.assign({}, D0, tdTandaiSebelum(D0, 'trx-telat2')), K23);
  cek('NB nota dua baris 22:20 = SATU baris (+80.000, kedua id), n mentah 2; ditandai → n 0, net 0, PAS', J(baris(S0)) === J([['22:20', 'Jual tunai', 80000, ['j-telat2a', 'j-telat2b'], false]]) && S0.n === 2
    && H1.tablet.sesudah.n === 0 && H1.tablet.sesudah.net === 0 && H1.selisih === 0, [baris(S0), S0.n, H1.tablet.sesudah, H1.selisih]);
});

// ==================== K · batal nota yang ditandai SESUDAH tutup — selisih malam itu yang digeser; hasil akhir = jalur tanpa tanda ====================
blok('K', function () {
  var akhir = function (tanda) {
    reset(); var X = rumusLaci(I).seharusnya + 50000; var M = hitungTablet(X); terapkanKeCache([jualTunai('j-telat', 'trx-telat', '22:05', 50000)]);
    var D = DRAF(pakai(M).patch); if (tanda) D = Object.assign({}, D, tdTandaiSebelum(D, 'trx-telat'));
    var T = susunTutup(D, W23, false); terap(T); var t = TD_(I); var awal = { selisih: t.selisih, fisik: t.kasFisikLaci, bawa: t.kasAwalBesokLaci, titik: ambilTitikKas().laci };
    var R = bnSusun({ trxId: 'trx-telat' }, 'salah catat', w('2026-09-20', '09:00')); terap(R); var u = TD_(I);
    return { X: X, tolak: T.tolak || R.tolak || '', awal: awal, sesudah: { selisih: u.selisih, fisik: u.kasFisikLaci, bawa: u.kasAwalBesokLaci, titik: ambilTitikKas().laci, sesudahTablet: (u.dariTablet || {}).sesudah },
      ditulis: dok(R, 'tutupHari').map(function (x) { return x.tanggal; }), patokan: dok(R, 'pengaturan').length, kabar: J(R.patch || {}), jejak: (u.koreksiBatalNota || []).slice(-1)[0] || null };
  };
  var A = akhir(true), B = akhir(false);
  cek('K1 DITANDAI lalu notanya dibatalkan: tutup ' + I + ' yang digeser — selisih 0 → LEBIH 50.000 (hitungan fisik ' + A.X + ' tetap), laci dibawa & patokan tetap, kalimat menyebut tandanya',
    !A.tolak && A.awal.selisih === 0 && A.sesudah.selisih === 50000 && A.sesudah.fisik === A.X && A.sesudah.bawa === A.X && A.sesudah.titik === A.X && A.patokan === 0 && J(A.ditulis) === J([I])
    && /ditandai owner \\"terjadi sebelum dihitung\\" — ikut hitungan malam itu: selisih laci malam itu dibetulkan pas → lebih Rp50\.000/.test(A.kabar), A);
  cek('K2 TANPA tanda lalu notanya dibatalkan (jendela tablet): selisih tetap LEBIH 50.000, laci dibawa & patokan −50.000 — hasil akhir SAMA dengan K1',
    !B.tolak && B.awal.selisih === 50000 && B.sesudah.selisih === 50000 && B.sesudah.fisik === B.X && B.sesudah.bawa === B.X && B.sesudah.titik === B.X
    && J([A.sesudah.selisih, A.sesudah.fisik, A.sesudah.bawa, A.sesudah.titik]) === J([B.sesudah.selisih, B.sesudah.fisik, B.sesudah.bawa, B.sesudah.titik]), [B, A.sesudah]);
});

// ==================== RU · uang keluar laci 30.000 diketik 22:10, terjadi sebelum dihitung — Riwayat uang batal & pulih ====================
blok('RU', function () {
  reset(); var RL0 = rumusLaci(I).seharusnya; var X = RL0 - 30000; var M = hitungTablet(X);
  terapkanKeCache([{ koleksi: 'pengeluaranHarian', data: { id: 'uk-telat', kategori: 'toko', untuk: 'toko', tanggal: I, jam: '22:10', keterangan: 'Beli plastik', nominal: 30000, dari: 'laci' } }]);
  var D0 = DRAF(pakai(M).patch); var H0 = hitungTutup(D0, K23); var S0 = H0.tablet.sesudah;
  var D1 = Object.assign({}, D0, tdTandaiSebelum(D0, S0.daftar[0] && S0.daftar[0].id)); var H1 = hitungTutup(D1, K23);
  cek('RU1 uang keluar 22:10 −30.000: satu baris "Uang keluar toko", tanpa tanda KURANG 30.000 palsu, ditandai PAS', J(baris(S0)) === J([['22:10', 'Uang keluar toko', -30000, ['uk-telat'], false]]) && H0.selisih === -30000 && H1.selisih === 0 && H1.hitungKini === X,
    [baris(S0), H0.selisih, H1.selisih]);
  var T = susunTutup(D1, W23, false); terap(T);
  var B = ruSusunBatal('pengeluaranHarian', 'uk-telat', 'salah catat', w('2026-09-20', '09:00')); terap(B); var s1 = TD_(I).selisih; var idB = (dok(B, 'bukuHapus')[0] || {}).id;
  var Pu = ruSusunPulih(idB, w('2026-09-20', '09:30')); terap(Pu); var s2 = TD_(I).selisih;
  cek('RU2 batal lewat Riwayat uang (id dokumen dikirim): selisih malam itu digeser → KURANG 30.000 (hitungan fisik tetap); pulihkan → PAS lagi',
    !T.tolak && !B.tolak && !Pu.tolak && J(dok(B, 'tutupHari').map(function (x) { return x.tanggal; })) === J([I]) && s1 === -30000 && s2 === 0 && TD_(I).kasFisikLaci === X, [T.tolak, B.tolak, Pu.tolak, s1, s2, dok(B, 'tutupHari')]);
});

// ==================== CM · (sanggahan K32) jendela tablet berisi catatan yang DITANDAI dan yang TIDAK — dicocokkan PER ID ====================
blok('CM', function () {
  reset(); var X = rumusLaci(I).seharusnya + 50000; var M = hitungTablet(X);
  terapkanKeCache([jualTunai('j-a', 'trx-a', '22:05', 50000), jualTunai('j-b', 'trx-b', '22:30', 30000)]);
  var D0 = DRAF(pakai(M).patch); var D1 = Object.assign({}, D0, tdTandaiSebelum(D0, 'trx-a'));
  var T = susunTutup(D1, W23, false); terap(T); var t0 = JSON.parse(J(TD_(I)));
  cek('CM1 nota A 50.000 (22:05) ditandai, nota B 30.000 (22:30) tidak: Tutup PAS, laci saat ditutup = hitungan + 30.000, dariTablet.sesudah 30.000, jejak hanya A',
    !T.tolak && t0.selisih === 0 && t0.kasFisikLaci === X + 30000 && t0.dariTablet.sesudah === 30000 && J((t0.dariTablet.dikeluarkan || []).map(function (e) { return e.id; })) === J(['trx-a']), [T.tolak, t0.selisih, t0.kasFisikLaci, t0.dariTablet]);
  var RB = bnSusun({ trxId: 'trx-b' }, 'salah catat', w('2026-09-20', '09:00')); terap(RB); var u = TD_(I); var kB = J(RB.patch || {});
  cek('CM2 batal nota B (TIDAK ditandai) sesudah tutup = jendela tablet: selisih TETAP 0; laci saat ditutup, laci dibawa, dariTablet.sesudah & patokan −30.000 (laci = hitungan ' + X + '); kalimat tanpa tanda',
    !RB.tolak && u.selisih === 0 && u.kasFisikLaci === X && u.kasAwalBesokLaci === X && u.dariTablet.sesudah === 0 && ambilTitikKas().laci === X && !/ditandai owner/.test(kB) && /selisih malam itu tidak berubah/.test(kB),
    [RB.tolak, u.selisih, u.kasFisikLaci, u.kasAwalBesokLaci, u.dariTablet && u.dariTablet.sesudah, ambilTitikKas().laci, RB.patch && RB.patch.kabar]);
  var RA = bnSusun({ trxId: 'trx-a' }, 'salah catat', w('2026-09-20', '09:10')); terap(RA); var v = TD_(I);
  cek('CM3 lalu batal nota A (ditandai): selisih malam itu yang digeser 0 → LEBIH 50.000; laci saat ditutup, laci dibawa & patokan tetap ' + X,
    !RA.tolak && v.selisih === 50000 && v.kasFisikLaci === X && v.kasAwalBesokLaci === X && ambilTitikKas().laci === X && /ditandai owner/.test(J(RA.patch || {})), [RA.tolak, v.selisih, v.kasFisikLaci, v.kasAwalBesokLaci, ambilTitikKas().laci]);
});

// laci fisik malam 20 Sep = `n` (tidak ada gerakan 20 Sep di kotak pasir) → hitungTutup malam itu (owner menghitung sendiri)
var malam20 = function (n) { return hitungTutup(DRAF({ lembar: { 100000: Math.floor(n / 100000) }, receh: String(n % 100000), status: { laci: 'beres' } }), kini('2026-09-20', '23:00')); };

// ==================== TG · (sanggahan K32) TAGIHAN bulanan (baris mesin tanpa id dokumen) ditandai, lalu dibatalkan & dipulihkan sesudah tutup ====================
blok('TG', function () {
  reset(); var X = rumusLaci(I).seharusnya - 100000; var M = hitungTablet(X); var ID = 'bb|2026-09|internet';
  var BT = susunBayarTagihan('internet', '100000', 'laci', w(I, '22:10')); terap(BT);
  var D0 = DRAF(pakai(M).patch); var H0 = hitungTutup(D0, K23); var S0 = H0.tablet.sesudah; var x0 = S0.daftar[0] || {};
  cek('TG1 tagihan internet 100.000 dari laci, dibayar sebelum hitungan 21:00, diketik 22:10: satu baris id TETAP ' + ID + ' (ids sama); tanpa tanda KURANG 100.000 palsu',
    !BT.tolak && S0.daftar.length === 1 && x0.id === ID && J(x0.ids) === J([ID]) && x0.rp === -100000 && x0.jam === '22:10' && H0.selisih === -100000, [BT.tolak, baris(S0), x0.id, H0.selisih]);
  var T = susunTutup(Object.assign({}, D0, tdTandaiSebelum(D0, x0.id)), W23, false); terap(T); var t0 = JSON.parse(J(TD_(I)));
  cek('TG2 ditandai → Tutup PAS, laci = hitungan ' + X + ', jejak dikeluarkan { id & ids ' + ID + ', n −100.000, 22:10 }',
    !T.tolak && t0.selisih === 0 && t0.kasFisikLaci === X && J((t0.dariTablet.dikeluarkan || []).map(function (e) { return [e.id, e.ids, e.n, e.jam]; })) === J([[ID, [ID], -100000, '22:10']]), [T.tolak, t0.selisih, t0.kasFisikLaci, t0.dariTablet]);
  var B = ruSusunBatal('biayaBulanan', '2026-09|internet', 'salah catat', w('2026-09-20', '09:00')); terap(B); var u = TD_(I); var kb = J(B.patch || {});
  cek('TG3 tagihan yang ditandai DIBATALKAN sesudah tutup: selisih 19 Sep digeser PAS → KURANG 100.000; laci saat ditutup, laci dibawa, dariTablet.sesudah & patokan TETAP (' + X + '); kalimat menyebut tandanya',
    !B.tolak && u.selisih === -100000 && u.kasFisikLaci === X && u.kasAwalBesokLaci === X && u.dariTablet.sesudah === 0 && ambilTitikKas().laci === X && dok(B, 'pengaturan').length === 0
    && /ditandai owner \\"terjadi sebelum dihitung\\" — ikut hitungan malam itu: selisih laci malam itu dibetulkan pas → kurang Rp100\.000/.test(kb) && !/dibawa ke besok dibetulkan/.test(kb),
    [B.tolak, u.selisih, u.kasFisikLaci, u.kasAwalBesokLaci, u.dariTablet, ambilTitikKas().laci, B.patch && B.patch.kabar]);
  var H20 = malam20(X);
  cek('TG4 malam 20 Sep: laci fisik ' + X + ' = seharusnya → PAS (dulu KURANG 100.000 palsu pindah ke malam ini)', H20.hitung === X && H20.selisih === 0, [H20.hitung, H20.seharusnya, H20.selisih]);
  var Pu = ruSusunPulih((dok(B, 'bukuHapus')[0] || {}).id, w('2026-09-20', '09:30')); terap(Pu); var v = TD_(I);
  cek('TG5 dipulihkan → selisih 19 Sep kembali PAS; laci saat ditutup & patokan tetap', !Pu.tolak && v.selisih === 0 && v.kasFisikLaci === X && v.kasAwalBesokLaci === X && ambilTitikKas().laci === X,
    [Pu.tolak, v.selisih, v.kasFisikLaci, ambilTitikKas().laci, Pu.patch && Pu.patch.kabar]);
});

// ==================== GJ · (sanggahan K32) GAJI (bonus lewat Uang › Upah; baris mesin tanpa id dokumen) ditandai, lalu slipnya dibatalkan & dipulihkan ====================
blok('GJ', function () {
  reset(); var X = rumusLaci(I).seharusnya - 100000; var M = hitungTablet(X);
  var BB = susunBonus('Karyawan Contoh', { ketik: '100000', alasan: 'Rajin' }, w(I, '22:15')); terap(BB); var SID = BB.slip ? String(BB.slip.id) : '?'; var KUNCI = BB.slip ? BB.slip.kunci : '?';
  var D0 = DRAF(pakai(M).patch); var H0 = hitungTutup(D0, K23); var S0 = H0.tablet.sesudah; var x0 = S0.daftar[0] || {};
  cek('GJ1 bonus 100.000 dari laci, dibayar sebelum hitungan 21:00, slip diketik 22:15: satu baris id TETAP = id slip (ids sama); tanpa tanda KURANG 100.000 palsu',
    !BB.tolak && S0.daftar.length === 1 && x0.id === SID && J(x0.ids) === J([SID]) && x0.rp === -100000 && x0.jam === '22:15' && H0.selisih === -100000, [BB.tolak, SID, baris(S0), x0.id, H0.selisih]);
  var T = susunTutup(Object.assign({}, D0, tdTandaiSebelum(D0, x0.id)), W23, false); terap(T); var t0 = JSON.parse(J(TD_(I)));
  cek('GJ2 ditandai → Tutup PAS, laci = hitungan, jejak dikeluarkan memuat id slip', !T.tolak && t0.selisih === 0 && t0.kasFisikLaci === X && J((t0.dariTablet.dikeluarkan || []).map(function (e) { return [e.id, e.ids]; })) === J([[SID, [SID]]]),
    [T.tolak, t0.selisih, t0.kasFisikLaci, t0.dariTablet]);
  var B = ruSusunBatal('slipUpah', SID, 'salah catat', w('2026-09-20', '09:00')); terap(B); var u = TD_(I); var kb = J(B.patch || {});
  cek('GJ3 slip yang ditandai DIBATALKAN sesudah tutup: selisih 19 Sep PAS → KURANG 100.000; laci saat ditutup, laci dibawa, dariTablet.sesudah & patokan TETAP; kalimat menyebut tandanya',
    !B.tolak && u.selisih === -100000 && u.kasFisikLaci === X && u.kasAwalBesokLaci === X && u.dariTablet.sesudah === 0 && ambilTitikKas().laci === X && /ditandai owner/.test(kb) && !/dibawa ke besok dibetulkan/.test(kb),
    [B.tolak, u.selisih, u.kasFisikLaci, u.kasAwalBesokLaci, u.dariTablet, ambilTitikKas().laci, B.patch && B.patch.kabar]);
  var H20 = malam20(X);
  cek('GJ4 malam 20 Sep: laci fisik ' + X + ' = seharusnya → PAS', H20.hitung === X && H20.selisih === 0, [H20.hitung, H20.seharusnya, H20.selisih]);
  var Pu = ruSusunPulih((dok(B, 'bukuHapus')[0] || {}).id, w('2026-09-20', '09:30')); terap(Pu); var v = TD_(I);
  cek('GJ5 slip dipulihkan → selisih 19 Sep kembali PAS; laci saat ditutup & patokan tetap', !Pu.tolak && v.selisih === 0 && v.kasFisikLaci === X && ambilTitikKas().laci === X, [Pu.tolak, v.selisih, v.kasFisikLaci, ambilTitikKas().laci]);
  var f = wtIdGerak(); var g1 = f({ t: I, id: 0, label: 'Gaji ' + KUNCI + ' (kotor Rp150.000 − kasbon Rp50.000) — biaya September 2026' });
  var g2 = f({ t: I, id: 0, label: 'Gaji Contoh Lain · 19 Sep 2026 — biaya September 2026' }); var g3 = f({ t: I, id: 0, label: 'Internet / Wifi — biaya September 2026' }); var g4 = f({ t: I, id: 'uk-1', label: 'Harian — x' });
  cek('GJ6 id tetap wtIdGerak: gaji berpotongan kasbon "(kotor …)" → id slip; gaji tanpa slip → bb|2026-09|gaji:<kunci>; tagihan → bb|2026-09|internet; ber-id dokumen → id itu; label lain → kosong',
    g1 === SID && g2 === 'bb|2026-09|gaji:Contoh Lain · 19 Sep 2026' && g3 === 'bb|2026-09|internet' && g4 === 'uk-1' && f({ t: I, id: 0, label: 'Lain-lain' }) === '', [g1, g2, g3, g4]);
});

// ==================== HB · akur dengan K31: satu id di hariBaru.id malam D DAN di dikeluarkan malam D+1 ====================
blok('HB', function () {
  var D = '2026-11-24', E = '2026-11-25';
  reset([{ koleksi: 'pengaturan', data: { id: 'titikKas', tanggal: E, laci: 1000000, brankas: 5000000, rekening: 2000000, amplop: 500000, diubahPada: '2026-11-25T16:00:00.000Z' } },
    { koleksi: 'penjualan', data: { id: 'x25', trxId: 'x25', tanggal: E, jam: '22:05', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 3.5, beratKarungAcuan: 50, jumlahKarung: 0.07, hargaTotal: 50000, hppTotalSaatJual: 46000 } },
    { koleksi: 'tutupHari', data: { id: D, tanggal: D, jam: '04:29', sistemBaru: true, aturanSusulan: 2, selisih: -2500, selisihLaci: -2500, kasFisikLaci: 2897500, kasSeharusnya: 2900000, kasAwalBesokLaci: 2897500,
      hariBaru: { pilih: 'sekarang', net: 50000, n: 1, tanggal: E, jam: '04:25', id: ['x25'] } } },
    { koleksi: 'tutupHari', data: { id: E, tanggal: E, jam: '23:00', sistemBaru: true, aturanSusulan: 2, selisih: 0, selisihLaci: 0, kasFisikLaci: 1000000, kasSeharusnya: 1000000, kasAwalBesokLaci: 1000000,
      dariTablet: { id: 'hl-e', oleh: 'Penjaga A', jam: '21:00', hitung: 1000000, sesudah: 0, amankan: 0, tglTulis: E, dikeluarkan: [{ id: 'x25', ids: ['x25'], n: 50000, jam: '22:05', jenis: 'Jual tunai' }] } } }]);
  var R = bnSusun({ trxId: 'x25' }, 'salah catat', w('2026-11-26', '09:00')); var ditulis = dok(R, 'tutupHari');
  cek('HB batal: malam ' + D + ' (K31, uang hari baru) TIDAK ditulis — malam ' + E + ' (K32, ditandai sebelum dihitung) yang digeser: selisih 0 → +50.000; dua kalimat akibat',
    !R.tolak && J(ditulis.map(function (x) { return x.tanggal; })) === J([E]) && ditulis[0].selisih === 50000 && ditulis[0].kasFisikLaci === 1000000
    && /ikut dipisah sebagai uang hari baru/.test(J(R.patch || {})) && /ditandai owner/.test(J(R.patch || {})), [R.tolak, ditulis, R.patch && R.patch.kabar]);
});
print(J(hasil));
"""


# ---------- L · layar ASLI Uang (pemuat modul ES uji_layar_mulus, DOM longgar — tanpa peramban) ----------
TAMPIL = r"""
__KINI = new __DateAsli('2026-11-24T16:00:00.000Z').getTime();   // 24 Nov 2026 23:00 WIB
var sessionStorage = localStorage;
var DOMM = __E['baru/js/inti/dom.js'], GR = __E['baru/js/inti/gerak.js'], D = __E['baru/js/data/toko.js'];
DOMM.pasang = function (akar, isi) { var s = isi && isi.__mentah ? isi.html : String(isi || ''); akar.__html = s; akar.__ids = {}; akar.firstElementChild = s ? {} : null; };
var DELEGASI_ASLI = DOMM.delegasi; DOMM.delegasi = function (akar, p) { akar.__aksi = p; akar.__kej = []; akar.dispatchEvent = function (e) { akar.__kej.push(e.type); return true; }; DELEGASI_ASLI(akar, p); };
GR.gulirkan = function () {}; GR.sekali = function () {}; GR.terbangkan = function () {};
if (__E['baru/js/layar/adegan.js']) { var AD = __E['baru/js/layar/adegan.js']; Object.keys(AD).forEach(function (k) { if (typeof AD[k] === 'function') AD[k] = function () { return 0; }; }); }
__sambungSemua();
__E['baru/js/inti/kunci.js'].setelKunci(false);
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) D.pasok(n, CAD[n]); });
localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-11-23', laci: 1000000, brankas: 5000000, rekening: 2000000, amplop: 500000, diubahPada: '2026-11-23T14:00:00.000Z' }));
D.setelSumber('firestore', '');
var J = JSON.stringify, H = { cek: [] };
function ok(nama, syarat, ket) { H.cek.push({ nama: nama, ok: !!syarat, ket: syarat ? '' : String(ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket))).slice(0, 900) }); }
var OWNER = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'u-owner', email: 'owner@contoh.invalid' };
var TABLET = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', operatorId: 'o1', uid: 'u-tab' };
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
function pasangLayar(f, nama) { var a = new __El('main'); var L = __E['baru/js/layar/' + f + '.js'][nama](a, opsi); L.tampilkan(true); __tuntas(); __sisa(); return { a: a, L: L, s: function () { return L.keadaan.baca(); }, setel: function (p) { L.keadaan.setel(p); __tuntas(); __sisa(); } }; }
var jual = function (id, jam, harga) { return { koleksi: 'penjualan', data: { id: id, trxId: id, tanggal: '2026-11-24', jam: jam, caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: harga / 14000 / 50, totalKg: harga / 14000, hargaTotal: harga, hppTotalSaatJual: Math.round(harga * 0.92) } }; };
// sanggahan K32: baris nota berbentuk seperti data toko cadangan 2 Des (937 nota banyak baris: id dokumen angka, tanpa trxId, grupNota = kunci nota ≠ id dokumen)
var jualGrup = function (id, grup, jam, harga) { var x = jual(id, jam, harga); delete x.data.trxId; x.data.grupNota = grup; return x; };
var NOTA = 'g-k24t', ID1 = 1795430700001, ID2 = 1795430700002;
// 24 Nov (ANGKA CONTOH): patokan 23 Nov laci 1.000.000 + jual tunai 2.000.000 − bensin 100.000 = seharusnya 2.900.000. Tablet menghitung 21:00 = 2.950.000 (nota 50.000
// yang terjadi ±20:30 sudah di laci), notanya baru diketik 22:05 — dua baris 30.000 + 20.000 satu nota.
D.terapkanKeCache([jual('k24a', '10:00', 2000000),
  { koleksi: 'pengeluaranHarian', data: { id: 'k24h', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-24', jam: '15:00', keterangan: 'Bensin antar', nominal: 100000, dari: 'laci' } },
  jualGrup(ID1, NOTA, '22:05', 30000), jualGrup(ID2, NOTA, '22:05', 20000),
  { koleksi: 'persetujuan', data: { id: 'hl-k32', tindakan: 'hitungLaci', status: 'menunggu', tanggal: '2026-11-24', jam: '21:00', tanggalTulis: '2026-11-24', hitung: 2950000, lembar: { 100000: 29 }, receh: 50000, amankan: 0, kembalian: 192500, timbang: [], cekWadah: { dicek: 0, aktif: 0 }, mintaUid: 'u-tab', dari: 'Penjaga A', peran: 'ben', pada: '2026-11-24T14:00:00.000Z' } }]);
var X = pasangLayar('uang', 'pasangLayarUang');
X.setel({ keluarga: 'tutup', draf: null }); klik(X.a, 'tdHlPakai', { id: 'hl-k32' }); var h1 = X.a.__html || '';
// sanggahan K32: id tombol DIBACA dari HTML yang digambar (ketukan asli mengirim data-id itu), bukan dikodekan mati
var mT = /data-aksi="tdSesudahKeluar" data-id="([^"]*)" data-k="hlt-ss-tombol-0"/.exec(h1); var IDT = mT ? mT[1] : '';
ok('L1 owner Pakai hitungan tablet 21:00: kartu "Tercatat sesudah dihitung (21:00) · 1 catatan" (nota dua baris = satu baris), 22:05 · Jual tunai +Rp50.000 dengan tombol "ini terjadi sebelum dihitung"; selisih LEBIH Rp50.000',
  /data-k="hlt-sesudah"/.test(h1) && /Tercatat sesudah dihitung \(21:00\) · 1 catatan/.test(h1) && /data-k="hlt-ss-0"><span>22:05 · Jual tunai<\/span>.{0,120}<span class="n">\+Rp50\.000<\/span><span class="kaca-btn kecil " data-aksi="tdSesudahKeluar" data-id="[^"]*" data-k="hlt-ss-tombol-0">ini terjadi sebelum dihitung</.test(h1)
  && /LEBIH Rp50\.000/.test(h1) && !/data-k="hlt-ss-hasil"/.test(h1), [X.s().kabar, h1.slice(Math.max(0, h1.indexOf('hlt-sesudah') - 100), h1.indexOf('hlt-sesudah') + 1400)]);
ok('L1b tombol mengirim KUNCI BARIS daftar (kunci nota ' + NOTA + '), bukan id dokumen baris nota (' + ID1 + ' / ' + ID2 + ')', IDT === NOTA, IDT);
klik(X.a, 'tdSesudahKeluar', { id: IDT }); var h2 = X.a.__html || '';
ok('L2 ketuk (id dari tombol) → tombol aktif "✓ terjadi sebelum dihitung", "1 catatan ditandai — +Rp50.000 tidak ditambahkan", selisih PAS; draf menyimpan tanda',
  J(X.s().draf.sesudahKeluar) === J([NOTA]) && /kaca-btn kecil aktif" data-aksi="tdSesudahKeluar" data-id="g-k24t" data-k="hlt-ss-tombol-0">✓ terjadi sebelum dihitung</.test(h2)
  && /data-k="hlt-ss-hasil">1 catatan ditandai — \+Rp50\.000 tidak ditambahkan ke laci sekarang/.test(h2) && /PAS — tidak ada selisih/.test(h2), [X.s().draf.sesudahKeluar, h2.slice(Math.max(0, h2.indexOf('hlt-sesudah')), h2.indexOf('hlt-sesudah') + 1600)]);
klik(X.a, 'tdSesudahKeluar', { id: IDT }); var h3 = X.a.__html || '';
ok('L3 ketuk lagi = dibatalkan → LEBIH Rp50.000 lagi, tombol tidak aktif', J(X.s().draf.sesudahKeluar) === J([]) && /LEBIH Rp50\.000/.test(h3) && /data-k="hlt-ss-tombol-0">ini terjadi sebelum dihitung</.test(h3), X.s().draf.sesudahKeluar);
AKUN = TABLET; X.setel({ kabar: '' }); var h4 = X.a.__html || ''; klik(X.a, 'tdSesudahKeluar', { id: NOTA }); var s4 = X.s();
ok('L4 akun TABLET (bukan owner): daftar & tombol "ini terjadi sebelum dihitung" TIDAK tampil; ketukannya ditolak berkalimat, draf tidak berubah',
  !/data-k="hlt-sesudah"/.test(h4) && !/tdSesudahKeluar/.test(h4) && J(s4.draf.sesudahKeluar) === J([]) && /hanya untuk owner/.test(s4.kabar || '') && s4.kabarAwas === true, [s4.draf.sesudahKeluar, s4.kabar, /tdSesudahKeluar/.test(h4)]);
AKUN = OWNER; X.setel({ kabar: '' }); klik(X.a, 'tdSesudahKeluar', { id: IDT }); klik(X.a, 'tdTutup'); var h5 = X.a.__html || '';
var dk = (D.ambilTutupHari() || []).find(function (t) { return t.tanggal === '2026-11-24'; }) || {};
ok('L5 owner menandai lalu TUTUP lewat ketukan asli → dokumen: selisih 0, laci 2.950.000, dariTablet.dikeluarkan { id kunci nota, ids kedua baris }; lembar tertutup menyebut "Ditandai owner … 22:05 Jual tunai +Rp50.000"',
  dk.selisih === 0 && dk.kasFisikLaci === 2950000 && dk.dariTablet && J(dk.dariTablet.dikeluarkan) === J([{ id: NOTA, ids: [String(ID1), String(ID2)], n: 50000, jam: '22:05', jenis: 'Jual tunai' }])
  && /data-k="tertutup"/.test(h5) && /data-k="st-dikeluarkan">Ditandai owner "terjadi sebelum dihitung" \(tidak ditambahkan ke laci\): 22:05 Jual tunai \+Rp50\.000\./.test(h5),
  [X.s().kabar, dk.selisih, dk.kasFisikLaci, dk.dariTablet, h5.slice(Math.max(0, h5.indexOf('tertutup')), h5.indexOf('tertutup') + 1600)]);
ok('L tidak ada galat tertangkap', __galat.length === 0, __galat.slice(0, 3));
print('@@HASIL@@' + J(H));
"""


# ---------- asap data toko (cadangan lokal _privat/, tidak pernah di git): malam yang ditutup dari hitungan tablet — catatan "tercatat sesudah dihitung" ----------
ASAP = r"""
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
var out = { malam: [], galat: [] };
(ambilTutupHari() || []).filter(function (t) { return t && t.dariTablet && typeof t.dariTablet === 'object' && /^\d\d:\d\d/.test(String(t.dariTablet.jam || '')); }).forEach(function (t) {
  try { var dt = t.dariTablet; var tgl = String(dt.tglTulis || wtSaatTutup(t.tanggal, dt.jam).slice(0, 10)); var x = tdSesudahHitung(t.tanggal, tgl, String(dt.jam).slice(0, 5));
    out.malam.push({ tanggal: t.tanggal, jam: t.jam, jamHitung: dt.jam, n: x.daftar.length, net: x.net, tersimpan: dt.sesudah, daftar: x.daftar.map(function (y) { return y.jam + ' ' + y.jenis + ' ' + y.rp; }), selisih: wtSelisihMalam(t) }); }
  catch (e) { out.galat.push(t.tanggal + ': ' + e); } });
print(JSON.stringify(out));
"""


def baca_semua():
    return dict((b, open(os.path.join(AKAR, b), encoding='utf-8').read()) for b in list(dict.fromkeys(MODUL + STATIS + [TDL, WT, HLL])))


def rakit(t):
    isi = lambda m: t[m] if m in t else open(os.path.join(AKAR, m), encoding='utf-8').read()
    return '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(isi(m)) for m in bundel_baru.lengkapi(MODUL)])


def jalankan(t):
    js = UB.JAM_TETAP + rakit(t) + '\nvar KOTAK = ' + json.dumps(UT.kotak()) + ';\n' + SKENARIO
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    keluar = (r.stdout or '').strip().split('\n')[-1] if r.stdout else ''
    if r.returncode != 0 or not keluar.startswith('['): return [{'nama': 'jsc jalan', 'ok': False, 'ket': ((r.stderr or '') + (r.stdout or ''))[-1500:]}]
    return json.loads(keluar)


def jalankan_tampil(t):
    import modul_es  # noqa: E402
    import uji_layar_mulus as ULM  # noqa: E402
    ganti = {}
    for b in (UG, TDL, WT, HLL):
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


def asap(t):
    import glob
    cad = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')), key=os.path.basename)
    if not cad: return None
    c = json.load(open(cad[-1], encoding='utf-8'))
    js = UB.JAM_TETAP + rakit(t) + '\nvar CAD = ' + json.dumps(c) + ';\n' + ASAP
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    keluar = (r.stdout or '').strip().split('\n')[-1] if r.stdout else ''
    if r.returncode != 0 or not keluar.startswith('{'): return {'berkas': os.path.basename(cad[-1]), 'galat': [((r.stderr or '') + (r.stdout or ''))[-800:]], 'malam': []}
    h = json.loads(keluar); h['berkas'] = os.path.basename(cad[-1]); return h


def periksa_statis(t):
    c = []; ok = lambda n, x, k='': c.append({'nama': 'statis: ' + n, 'ok': bool(x), 'ket': k})
    U = t[UG]
    ok('Uang › Tutup hari: daftar "tercatat sesudah dihitung" di pita hitungan tablet yang dipakai', "${D.map(satu)}${ket}${pakai ? daftarSesudahHitung(H) : ''}" in U)
    ok('tombol "ini terjadi sebelum dihitung" HANYA owner (daftar kosong untuk akun bukan owner)', "if (!S || !Array.isArray(S.daftar) || !S.daftar.length || !akunOwner()) return '';" in U
       and "const akunOwner = () => !bukanOwner(opsi.akun ? opsi.akun() : null);" in U and U.count('data-aksi="tdSesudahKeluar"') == 1)
    ok('penangan tdSesudahKeluar: menolak bukan owner, SINKRON (hanya mengubah draf, tanpa tulis)',
       "tdSesudahKeluar: ({ id }) => { if (!akunOwner()) return set({ kabar: 'Tanda \"terjadi sebelum dihitung\" hanya untuk owner', kabarAwas: true }); ubahDraf(TD.tdTandaiSebelum(draf(), id)); }," in U)
    ok('lembar tablet (tutup-tablet-panel) tidak membawa tombol / daftar ini', 'tdSesudahKeluar' not in t[HLP] and 'sebelum dihitung' not in t[HLP])
    ok('lembar tertutup menyebut catatan yang ditandai (data-k="st-dikeluarkan")', 'data-k="st-dikeluarkan"' in U)
    return c


def periksa(t, diam=False):
    c = jalankan(t) + jalankan_tampil(t) + periksa_statis(t)
    g = [x for x in c if not x['ok']]
    if not diam:
        for x in c: print(('✓ ' if x['ok'] else '✗ ') + x['nama'] + ('' if x['ok'] else ' → ' + str(x['ket'])[:900]))
        print('CATATAN SEBELUM DIHITUNG (K32): %d lulus · %d gagal' % (len(c) - len(g), len(g)))
        h = asap(t)
        if h:
            ada = [m for m in h['malam'] if m['n']]
            print('ASAP DATA TOKO (%s): %d malam ditutup dari hitungan tablet · %d punya catatan "tercatat sesudah dihitung" (bisa ditandai owner) · galat: %s'
                  % (h['berkas'], len(h['malam']), len(ada), h['galat'] or 'nihil'))
            for m in ada: print('   %s tutup %s (dihitung %s) → %d catatan · %+d (tersimpan %s, selisih malam itu %s): %s' % (m['tanggal'], m['jam'], m['jamHitung'], m['n'], m['net'], m['tersimpan'], m['selisih'], '; '.join(m['daftar'])[:300]))
            if h['galat']: g = g + [{'nama': 'asap data toko', 'ok': False, 'ket': h['galat']}]
    return g


def main():
    t = baca_semua()
    if '--kontrol' in sys.argv:
        T = t[TDL]; W_ = t[WT]; L = t[HLL]; U = t[UG]; R = t[RUL]
        rusak = [
            ('D.sesudahKeluar diabaikan (tanda tidak mengurangi laci sekarang)', TDL, T.replace("const pilih = (D && Array.isArray(D.sesudahKeluar) ? D.sesudahKeluar : []).map(String);", "const pilih = [];")),
            ('Uang: tombol tampil di akun bukan owner', UG, U.replace("|| !S.daftar.length || !akunOwner()) return '';", "|| !S.daftar.length) return '';")),
            ('Uang: penangan menerima ketukan akun bukan owner', UG, U.replace("tdSesudahKeluar: ({ id }) => { if (!akunOwner()) return set(", "tdSesudahKeluar: ({ id }) => { if (false) return set(")),
            ('tanda tidak bisa dibatalkan (ketuk lagi tetap ditandai)', TDL, T.replace("const i = a.indexOf(k); if (i >= 0) a.splice(i, 1); else a.push(k);", "const i = a.indexOf(k); if (i < 0) a.push(k);")),
            ('jejak dikeluarkan tidak ditulis ke dokumen tutup', TDL, T.replace("if (H.tablet && tdAdaDikeluarkan(H)) dokTutup.dariTablet.dikeluarkan =", "if (false) dokTutup.dariTablet.dikeluarkan =")),
            ('jejak tanpa id dokumen', TDL, T.replace("({ id: x.id, ids: x.ids.slice(), n: x.rp, jam: x.jam, jenis: x.jenis })", "({ id: x.id, ids: [], n: x.rp, jam: x.jam, jenis: x.jenis })")),
            ('penyusun koreksi mengabaikan tanda (catatan ditandai tetap dilewati seperti jendela tablet)', WT, W_.replace("      if (wtDikeluarkan(dt, ids)) { out.pemuat = P; out.keluar = P; break; }\n", "")),
            ('kalimat akibat tanpa tanda', WT, W_.replace(": M.keluar ? 'Tutup ' + wtNamaTutup(P)", ": false ? 'Tutup ' + wtNamaTutup(P)")),
            ('satu nota banyak baris = banyak baris daftar', TDL, T.replace("catat(nota[sid] || sid || r.label,", "catat(sid || r.label,")),
            ('n tidak dikurangi saat ditandai', TDL, T.replace("n: S.n - dikeluarkan.reduce((a, x) => a + x.baris, 0) });", "n: S.n });")),
            ('Pakai hitungan lain mewarisi tanda', HLL, L.replace("hitungCatatan: b.catatan || null, timbangSistem, sesudahKeluar: null },", "hitungCatatan: b.catatan || null, timbangSistem },")),
            ('Lepas hitungan mewarisi tanda', HLL, L.replace("timbangSistem: null, sesudahKeluar: null };", "timbangSistem: null };")),
            ('rekap tanpa baris "ditandai sebelum dihitung"', TDL, T.replace("...(tdAdaDikeluarkan(H) ? [['  ditandai sebelum dihitung',", "...(false ? [['  ditandai sebelum dihitung',")),
            ('rekap dari dokumen tanpa tanda', TDL, T.replace("const kel = dt && Array.isArray(dt.dikeluarkan) ?", "const kel = false ?")),
            ('Uang: daftar dicabut dari pita hitungan tablet', UG, U.replace("${pakai ? daftarSesudahHitung(H) : ''}", "")),
            ('Uang: lembar tertutup tanpa jejak', UG, U.replace('data-k="st-dikeluarkan">Ditandai owner', 'data-k="st-x">Ditandai owner')),
            # sanggahan K32
            ('id tetap baris mesin dibuang (tagihan & gaji kembali hanya berlabel, ids kosong)', TDL, T.replace("const sid = idGerak(r);", "const sid = r.id === undefined || r.id === null || r.id === 0 ? '' : String(r.id);")),
            ('Riwayat uang: batal tagihan tanpa id tetap (kepala ber-id 0 saja)', RUL, R.replace("id: 0, ids: [wtIdTagihan(T.bulan, T.pos)] });", "id: 0 });")),
            ('Riwayat uang: pulihkan tagihan tanpa id tetap', RUL, R.replace("ruKoreksiDari(ruKepalaPos({ tanggal: b.tanggalBayar, jam: b.jam || '', bulan: b.bulan, pos: b.pos }),", "ruKoreksiDari({ tanggal: b.tanggalBayar, jam: b.jam || '', id: 0 },")),
            ('id tetap gaji bukan id slip (tidak cocok dengan batal / pulih slip)', WT, W_.replace("return P.slipId[String(r.t) + '|' + k] || (bulan ?", "return (bulan ?")),
            ('wtDikeluarkan tidak mencocokkan id (tanda apa pun = semua catatan jendela dianggap ditandai)', WT, W_.replace(
                "  return dt.dikeluarkan.some((e) => e && typeof e === 'object' && ((Array.isArray(e.ids) && e.ids.some((x) => ids.indexOf(String(x)) >= 0)) || ids.indexOf(String(e.id)) >= 0));",
                "  return dt.dikeluarkan.length > 0;")),
            ('Uang: tombol mengirim id DOKUMEN, bukan kunci baris daftar', UG, U.replace('data-aksi="tdSesudahKeluar" data-id="${x.id}"', 'data-aksi="tdSesudahKeluar" data-id="${x.ids[0] || x.id}"')),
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
