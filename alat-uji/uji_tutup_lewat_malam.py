#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_tutup_lewat_malam.py — K31 (owner 2 Des 2026, "TANYA TIAP KALI"): tutup hari LEWAT TENGAH MALAM, uang & beras HARI BARU dipisah.
Dijalankan ASLI di jsc di atas kotak pasir uji_uang_baru / uji_tutup_tablet (ANGKA CONTOH, bukan angka toko) + pemeriksaan pemasangan di layar.

Kejadian toko (perburuan bug 2 Des, TH-1 + TH-T1): tutup 24 Nov dilakukan 25 Nov ±04.29; laci yang dihitung sudah memuat catatan 25 Nov 03.35–04.17
(jual, bayar bon, kasbon) → malam 24 Nov LEBIH, malam 25 Nov KURANG sebesar itu (uangnya dihitung di laci 24 Nov DAN ikut "seharusnya" 25 Nov). Timbang
pagi sesudah ada jualan hari baru = penyesuaian stok palsu.

Yang dipegang (kotak pasir, pola 24 Nov — angka contoh):
  A · tutup 24 Nov pada 25 Nov 04:29, laci dihitung 04:25, catatan 25 Nov 03:35 jual tunai (satu nota dua baris) · 03:50 bayar bon · 04:17 kasbon keluar
      (+ 04:27 & 05:00 sesudah dihitung): belum memilih → Tutup & langkah laci DITOLAK berkalimat; (a) SEKARANG → laci 24 Nov = hitungan − uang hari baru,
      selisih kecil yang benar, saran amankan dari uang fisik, titik laci tanpa uang hari baru, laci seharusnya 25 Nov = laci sebenarnya (tidak dobel),
      jejak tutupHari.hariBaru, rekap WA menyebut uang hari baru; (b) SEBELUM 00.00 = perilaku lama (selisih LEBIH, 25 Nov dobel)
  B · hitungan TABLET 22 Nov 02:35 untuk hari 21 Nov → otomatis seperti (a), tanpa bertanya; catatan 03:00 (sesudah dihitung) tidak ikut; timbang tablet
      dibanding buku dikurangi beras terjual sesudah 00.00; kiriman tablet tidak berubah
  C · stok: tutup 27 Nov pada 28 Nov 08:50, IR64 Apex terjual 24,8 kg 07:30, ditimbang 08:40 (jual 08:45 tidak ikut) → (a) tanpa penyesuaian palsu,
      (b) penyesuaian −24,8 kg (perilaku lama)
  CK · tombol "Cocok" diketuk sebelum memilih lalu pilihan berubah: angka Cocok ikut catatan baru (tdPilihHariBaru), tanpa penyesuaian palsu; angka yang
       diketik tetap (sanggahan K31)
  TB · tinjauan K31–K34 (temuan 1): hitungan TABLET dipakai (24 Nov 21:00 sebelum 00.00, atau 25 Nov 02:35), owner menimbang Angsa SENDIRI 04:20 sesudah jual
       03:35 → DITANYA "ditimbang SEKARANG / SEBELUM 00.00" (Tutup ditolak sampai dipilih, langkah laci tidak); SEKARANG = tanpa penyesuaian palsu (dulu −50 kg,
       karung terpotong dua kali), SEBELUM = −50 kg; Cocok ikut pilihan; "Pakai hitungan" mengosongkan Cocok, jam timbang & pilihan; tutup ulang = otomatis
  CL · (temuan 2) Cocok → Pakai hitungan tablet → Lepas → SEKARANG: timbang yang sudah dikosongkan tidak terisi lagi (dulu "semua cocok" padahal dilewati)
  HB2 · (temuan 3) dua tagihan / dua upah pada menit yang sama = dua catatan uang hari baru (id tetap wtIdGerak), bukan satu
  D · batal nota hari baru yang IKUT dikurangkan — KEPUTUSAN OWNER "selisih malam 24 Nov tetap, hari berikutnya digeser": tutup 24 Nov tidak ditulis (kalimat
      akibat menyebutnya), laci seharusnya 25 Nov turun; bila 25 Nov sudah ditutup, tutup 25 Nov yang digeser. (Sanggahan K31: rancangan K31 lama membetulkan
      malam itu — benar untuk nota hantu, salah untuk batal + catat ulang (U), ditolak bulan terkunci (K), rantai tutup ulang (R), karcis dua langkah (KC).)
  E · tutup SEBELUM tengah malam: isian K31 di draf tidak berpengaruh sama sekali (byte-sama), tanpa kolom hariBaru
  F · tutup ULANG malam yang sama (05:10) lalu batal nota hari baru: malam 24 Nov tidak ditulis, kalimat menyebut tutup pertama yang memisahkannya
  UL · tutup ULANG sesudah tutup lewat 00.00 (tutup pertama SEKARANG atau SEBELUM): otomatis SEKARANG tanpa bertanya — satu-satunya jawaban yang benar karena
       patokannya dipasang sesudah 00.00; tutup pertama SEBELUM 00.00 lalu tutup ulang lewat 00.00 tetap ditanya (sanggahan K31)
  G · batal & pulih kasbon hari baru lewat Riwayat uang: malam 24 Nov tidak ditulis
  N · uang hari baru MINUS (uang keluar laci 00:30): tombol TUTUP & kartu berkalimat searah ("sudah keluar dari laci", "malam KURANG dan besok LEBIH"),
      SEKARANG = pas, SEBELUM = KURANG; rekap "uang hari baru keluar laci +Rp…" (sanggahan K31; layar asli L6)
  U · nota hari baru SUNGGUHAN dibatalkan lalu dicatat ulang: 24 Nov tetap, 25 Nov pas · K · November dikunci, nota 1 Des dibatalkan: lolos (tutup 1 Des)
  R · rantai tutup → tutup ulang → tutup 25 Nov → batal: jumlah dua malam naik 100.000 · KC · perbaikan karcis sekali = dua langkah
  T · batal tagihan & slip upah hari baru (baris mesin tanpa id) = aturan yang sama dengan uang keluar ber-id
  H · rekap WA / Cetak dari DOKUMEN (aplikasi dibuka ulang) menyebut uang hari baru & laci sebenarnya
  L · LAYAR ASLI Uang › Tutup hari (jsc, pemuat modul ES uji_layar_mulus, DOM longgar, jam palsu 25 Nov 04:29): pertanyaan, daftar, dua pilihan, pita "ditolak
      sampai dipilih", ketuk SEKARANG → baris laci 24 Nov, Tutup lewat ketukan asli → lembar tertutup menyebut uang hari baru; hitungan tablet 22 Nov 02:35 → pita otomatis

    python3 alat-uji/uji_tutup_lewat_malam.py              → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_tutup_lewat_malam.py --kontrol    → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
    python3 alat-uji/uji_tutup_lewat_malam.py --banding REV → keluaran susunTutup sebelum 00.00 & pilihan (b) dibanding versi REV (git) — byte-sama
"""
import os, re, sys, json, copy, subprocess, tempfile

SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_uang_baru as UB  # noqa: E402
import uji_tutup_tablet as UT  # noqa: E402
import uji_jual_baru as UJ  # noqa: E402
JSC = UB.JSC
TDL = 'baru/js/layar/tutup-hari-logika.js'; WT = 'baru/js/layar/waktu-tutup-logika.js'; HLL = 'baru/js/layar/tutup-tablet-logika.js'; HLP = 'baru/js/layar/tutup-tablet-panel.js'
BN = 'baru/js/layar/batal-nota-logika.js'; KC = 'baru/js/layar/karcis-logika.js'; RUL = 'baru/js/layar/riwayat-uang-logika.js'; UG = 'baru/js/layar/uang.js'
# modul tutup hari dari tablet (uji_tutup_tablet) + riwayat uang + jalur batal nota (uji_jual_baru) — satu lingkup
MODUL = list(dict.fromkeys(UT.MODUL + [RUL] + UJ.MODUL))
STATIS = [UG, HLP, KC, RUL, BN]


def kotak():
    return UT.kotak()


AWAL_JS = r"""
var hasil = []; var J = JSON.stringify;
function cek(nama, ok, ket) { hasil.push({ nama: nama, ok: !!ok, ket: ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket)) }); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var _id = 0; var idU = function () { return 'k31-' + (++_id); };
var w = function (tgl, jam) { return { tanggal: tgl, jam: jam, kini: new Date(tgl + 'T' + jam + ':00+07:00').toISOString(), idUnik: idU }; };
var kini = function (tgl, jam) { return new Date(tgl + 'T' + jam + ':00'); };
var terap = function (r) { terapkanKeCache((r.dokumen || []).concat((r.hapus || []).map(function (h) { return { koleksi: h.koleksi, hapus: h.id }; }))); };
var dok = function (r, kol, id) { return ((r && r.dokumen) || []).filter(function (x) { return x.koleksi === kol && (id === undefined || String(x.data.id) === String(id)); }).map(function (x) { return x.data; }); };
var jual = function (id, trx, tgl, jam, cara, merk, kg, harga) { return { koleksi: 'penjualan', data: { id: id, trxId: trx, tanggal: tgl, jam: jam, caraBayar: cara, jenis: 'karung', merkSumber: merk, beratKarungAcuan: 50, jumlahKarung: kg / 50, totalKg: kg, hargaTotal: harga, hppTotalSaatJual: Math.round(harga * 0.92) } }; };
var titik = function (tgl, laci, pada) { return { koleksi: 'pengaturan', data: { id: 'titikKas', tanggal: tgl, laci: laci, brankas: 5000000, rekening: 2000000, amplop: 500000, diubahPada: pada } }; };
var AWAL = {}; KOLEKSI.forEach(function (k) { AWAL[k.nama] = cacheMentah(k.cache).slice(); });
var reset = function (tambah) { Object.keys(AWAL).forEach(function (k) { pasok(k, AWAL[k]); }); terapkanKeCache(tambah || []); };
var DRAF = function (p) { return Object.assign({ lembar: {}, receh: 0, alasan: '', rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: {} }, p || {}); };
var LEWAT = { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'beres' };
var bulat = function (x) { return Math.round(x * 10) / 10; };
var buku = function (m, iso) { return bulat(((ingatStokKarung(iso)[m] || {}).sisaKg) || 0); };
var ALASAN = 'Belum tahu — dicari besok';
// ---- pola 24 Nov (ANGKA CONTOH). Patokan 23 Nov 21:00: laci 1.000.000. 24 Nov: jual tunai 2.000.000 (10:00), bensin −100.000 (15:00) → seharusnya 2.900.000.
//      25 Nov (hari baru): 03:35 jual tunai 1.200.000 (satu nota dua baris) · 03:50 bayar bon tunai 300.000 · 04:17 kasbon keluar 122.500 = +1.377.500 sampai
//      laci dihitung 04:25; sesudahnya 04:27 jual 30.000 & 05:00 jual 50.000. Laci dihitung 4.275.000 = 2.900.000 + 1.377.500 − 2.500 (kurang kecil sungguhan).
var DATA_A = [titik('2026-11-23', 1000000, '2026-11-23T14:00:00.000Z'),
  jual('k24a', 'k24a', '2026-11-24', '10:00', 'Tunai', 'Angsa', 140, 2000000),
  { koleksi: 'pengeluaranHarian', data: { id: 'k24h', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-24', jam: '15:00', keterangan: 'Bensin antar', nominal: 100000, dari: 'laci' } },
  jual('k25a1', 'k25a', '2026-11-25', '03:35', 'Tunai', 'Angsa', 50, 700000), jual('k25a2', 'k25a', '2026-11-25', '03:35', 'Tunai', 'IR64 Apex', 34, 500000),
  { koleksi: 'piutangMutasi', data: { id: 'k25b', tipe: 'bayar', namaPelanggan: 'Bu Contoh', nominal: 300000, tanggal: '2026-11-25', jam: '03:50', caraBayar: 'Tunai' } },
  { koleksi: 'kasbonMutasi', data: { id: 'k25c', tipe: 'ambil', namaPegawai: 'Karyawan Contoh', nominal: 122500, tanggal: '2026-11-25', jam: '04:17', catatan: 'Kasbon' } },
  jual('k25f', 'k25f', '2026-11-25', '04:27', 'Tunai', 'Angsa', 2, 30000),
  jual('k25d', 'k25d', '2026-11-25', '05:00', 'Tunai', 'Angsa', 3.5, 50000)];
function blok(nama, f) { try { f(); } catch (e) { cek(nama + ': GALAT ' + String((e && e.message) || e), false, String((e && e.stack) || e)); } }
var DRAF_A = function (p) { return DRAF(Object.assign({ lembar: { 100000: 42 }, receh: 75000, status: LEWAT, laciSaat: '2026-11-25 04:25' }, p || {})); };
"""

SKENARIO = AWAL_JS + r"""
// ==================== A · pola 24 Nov ====================
blok('A', function () {
  reset(DATA_A); var K = kini('2026-11-25', '04:29'); var W = w('2026-11-25', '04:29');
  var D0 = DRAF_A(); var H0 = hitungTutup(D0, K); var B = H0.hariBaru || {};
  cek('A0 tutup 25 Nov 04:29 menutup hari 24 Nov; laci dihitung 4.275.000, seharusnya 2.900.000', H0.iso === '2026-11-24' && H0.lewatMalam && H0.hitung === 4275000 && H0.seharusnya === 2900000, [H0.iso, H0.lewatMalam, H0.hitung, H0.seharusnya]);
  cek('A1 uang hari baru sampai laci dihitung 04:25 = 3 catatan +1.377.500 (nota dua baris = satu catatan; 04:27 & 05:00 tidak ikut), jenis & jam disebut',
    B.tanya === true && B.tablet === false && B.n === 3 && B.net === 1377500 && B.masuk === 1500000 && B.keluar === 122500 && B.jam === '04:25' && B.tanggal === '2026-11-25'
    && J(B.daftar.map(function (x) { return [x.jam, x.nama, x.n]; })) === J([['03:35', 'Jual tunai', 1200000], ['03:50', 'Bon dibayar tunai', 300000], ['04:17', 'Kasbon karyawan/owner', -122500]])
    && J(B.id.slice().sort()) === J(['k25a1', 'k25a2', 'k25b', 'k25c']), B);
  var T0 = susunTutup(D0, W, false);
  cek('A1 BELUM memilih: Tutup DITOLAK berkalimat, langkah laci ditolak, alasan selisih belum ditanya', /pilih dulu: dihitung SEKARANG atau SEBELUM 00\.00/.test(H0.tolakTutup) && /uang hari baru Rp1\.377\.500 \(3 catatan sesudah 00\.00\)/.test(H0.tolakTutup)
    && /pilih dulu/.test(H0.tolakLaci) && !H0.perluAlasan && /pilih dulu/.test(T0.tolak || '') && !T0.dokumen, [H0.tolakTutup, H0.tolakLaci, T0.tolak]);
  // (a) SEKARANG
  var Da = DRAF_A({ hariBaru: 'sekarang' }); var Ha = hitungTutup(Da, K);
  cek('A2 (a) SEKARANG: laci 24 Nov = 4.275.000 − 1.377.500 = 2.897.500 → selisih −2.500 (dimaafkan); saran amankan dari uang FISIK 4.275.000 − kembalian 192.500 = 4.082.500; titik laci = 2.897.500 − 4.082.500',
    Ha.laciBuku === 2897500 && Ha.hitungKini === 4275000 && Ha.selisih === -2500 && Ha.dimaafkan && Ha.amankanN === 4082500 && Ha.laciAkhir === 2897500 - 4082500 && !Ha.tolakTutup && !Ha.tolakLaci,
    [Ha.laciBuku, Ha.selisih, Ha.amankanN, Ha.laciAkhir, Ha.tolakTutup]);
  var Ta = susunTutup(Da, W, false); var ta = dok(Ta, 'tutupHari')[0] || {};
  cek('A3 (a) dokumen: kasFisikLaci = laci 24 Nov, selisih −2.500, laci dibawa & titik tanpa uang hari baru, amankan 4.082.500, jejak hariBaru {pilih, net, n, tanggal, jam, id[]}',
    !Ta.tolak && ta.kasFisikLaci === 2897500 && ta.selisih === -2500 && ta.selisihLaci === -2500 && ta.kasAwalBesokLaci === -1185000 && ta.titik && ta.titik.laci === -1185000 && Ta.titik.laci === -1185000
    && (dok(Ta, 'pindahUang', 'pd-2026-11-24')[0] || {}).nominal === 4082500
    && J(Object.assign({}, ta.hariBaru, { id: (ta.hariBaru || {}).id && ta.hariBaru.id.slice().sort() })) === J({ pilih: 'sekarang', net: 1377500, n: 3, tanggal: '2026-11-25', jam: '04:25', id: ['k25a1', 'k25a2', 'k25b', 'k25c'] }), Ta.tolak || ta);
  cek('A4 (a) rekap WA/Cetak: "uang hari baru di laci −Rp1.377.500 (00.00–04:25, 3 catatan)", selisih −Rp2.500, tinggal di laci (tanpa uang hari baru) & di laci sebenarnya Rp192.500; kabar menyebutnya',
    /\n  uang hari baru di laci\s+−Rp1\.377\.500 \(00\.00–04:25, 3 catatan\)\n/.test(Ta.teks) && /\nSelisih laci\s+−Rp2\.500/.test(Ta.teks) && /\nTinggal di laci\s+−Rp1\.185\.000 \(tanpa uang hari baru\)\n  di laci sebenarnya\s+Rp192\.500/.test(Ta.teks)
    && /uang hari baru Rp1\.377\.500 \(3 catatan sesudah 00\.00\) dipisah ke 25 Nov/.test(Ta.patch.kabar), [Ta.teks, Ta.patch && Ta.patch.kabar]);
  terap(Ta);
  var R25 = rumusLaci('2026-11-25');
  cek('A5 (a) laci seharusnya 25 Nov = titik −1.185.000 + catatan 25 Nov 1.457.500 = 272.500 = laci sebenarnya (192.500 + 30.000 jam 04:27 + 50.000 jam 05:00) — TIDAK dobel',
    R25.seharusnya === 272500, R25.seharusnya);
  // rekap dari DOKUMEN (aplikasi dibuka ulang, draf sudah dibuang)
  var Hd = tdHitungDariDok(ta); var Td = teksRekap(Hd, '2026-11-24', '04:29');
  cek('H rekap dari dokumen: laci dihitung Rp4.275.000 (fisik), uang hari baru −Rp1.377.500 (00.00–04:25, 3 catatan), di laci sebenarnya Rp192.500; lembar tertutup membaca jejaknya',
    /\nLaci dihitung\s+Rp4\.275\.000\n/.test(Td) && /\n  uang hari baru di laci\s+−Rp1\.377\.500 \(00\.00–04:25, 3 catatan\)\n/.test(Td) && /\n  di laci sebenarnya\s+Rp192\.500/.test(Td)
    && bacaTutup(ta).hariBaru && bacaTutup(ta).hariBaru.net === 1377500, Td);
  // (b) SEBELUM 00.00
  reset(DATA_A); var Db = DRAF_A({ hariBaru: 'sebelum', alasan: ALASAN }); var Hb = hitungTutup(Db, K); var Tb = susunTutup(Db, W, false); var tb = dok(Tb, 'tutupHari')[0] || {};
  cek('A6 (b) SEBELUM 00.00 = perilaku lama: tanpa pengurangan, selisih LEBIH 1.375.000, titik laci 192.500; jejak pilihan & yang diabaikan disimpan, tanpa id',
    Hb.laciBuku === 4275000 && Hb.selisih === 1375000 && Hb.laciAkhir === 192500 && !Tb.tolak && tb.kasFisikLaci === 4275000 && tb.selisih === 1375000 && Tb.titik.laci === 192500
    && J(tb.hariBaru) === J({ pilih: 'sebelum', net: 0, n: 0, tanggal: '2026-11-25', jam: '04:25', id: [], diabaikan: { net: 1377500, n: 3 } }) && !/uang hari baru di laci/.test(Tb.teks), [Hb.selisih, tb.hariBaru, Tb.titik]);
  terap(Tb);
  cek('A7 (b) laci seharusnya 25 Nov = 192.500 + 1.457.500 = 1.650.000 — dobel 1.377.500 dari laci sebenarnya 272.500 (karena itu owner ditanya)', rumusLaci('2026-11-25').seharusnya === 1650000, rumusLaci('2026-11-25').seharusnya);
});

// ==================== B · hitungan TABLET 22 Nov 02:35 untuk hari 21 Nov — otomatis ====================
blok('B', function () {
  reset([titik('2026-11-20', 1000000, '2026-11-20T14:00:00.000Z'), jual('t21a', 't21a', '2026-11-21', '10:00', 'Tunai', 'Angsa', 28, 400000),
    jual('t22a', 't22a', '2026-11-22', '01:50', 'Tunai', 'Angsa', 14, 200000), jual('t22b', 't22b', '2026-11-22', '03:00', 'Tunai', 'Angsa', 5, 70000)]);
  var BEN = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', operatorId: 'o1', uid: 'uid-tablet' };
  var B21 = buku('Angsa', '2026-11-21'); var kgT = String(bulat(B21 - 14)).replace('.', ',');
  var HL1 = hlHitung({ lembar: { 100000: 16 }, receh: '', timbang: { Angsa: kgT }, amankan: '' }, kini('2026-11-22', '02:35')); var tA = (HL1.timbang || []).find(function (m) { return m.merk === 'Angsa'; }) || {};
  cek('B1 lembar tablet 22 Nov 02:35: hari 21 Nov, Angsa "terjual sesudah 00.00 14 kg" disebut, catatan tetap buku 21 Nov', HL1.iso === '2026-11-21' && tA.hariBaru === 14 && tA.sistem === B21, [HL1.iso, tA]);
  var R = hlSusunKirim({ lembar: { 100000: 16 }, receh: '', amankan: 'tidak', timbang: { Angsa: kgT } }, BEN, w('2026-11-22', '02:35')); var M = R.dokumen ? R.dokumen[0].data : {};
  pasok('persetujuan', cacheMentah('persetujuan').concat([M]));
  cek('B2 kiriman tablet TIDAK berubah bentuknya (hari 21 Nov, tulis 22 Nov 02:35, hitungan 1.600.000, sistem timbang = buku 21 Nov, tanpa kolom baru)',
    M.tanggal === '2026-11-21' && M.tanggalTulis === '2026-11-22' && M.jam === '02:35' && M.hitung === 1600000 && M.timbang.length === 1 && M.timbang[0].sistem === B21 && J(Object.keys(M.timbang[0]).sort()) === J(['fisik', 'merk', 'sistem']), R.tolak || M);
  var P = hlTerapkan(M.id, { rekening: 'lewat', sisih: 'lewat' }); var D = DRAF(P.patch); var H = hitungTutup(D, kini('2026-11-22', '04:00')); var B = H.hariBaru || {};
  var mA = (H.timbang || []).find(function (m) { return m.merk === 'Angsa'; }) || {};
  cek('B3 OTOMATIS tanpa bertanya: uang hari baru 01:50 Rp200.000 (catatan 03:00 sesudah dihitung tidak ikut) dipisah → laci 21 Nov 1.400.000, selisih 0; Tutup tidak ditolak',
    B.tablet === true && B.tanya === false && B.pilih === 'tablet' && B.terapkan && B.n === 1 && B.net === 200000 && J(B.id) === J(['t22a']) && H.laciBuku === 1400000 && H.selisih === 0 && !H.tolakTutup && !H.tolakHariBaru, [B, H.laciBuku, H.selisih, H.tolakTutup]);
  cek('B4 timbang tablet: pembanding = buku 21 Nov − 14 kg terjual 01:50 → beda 0 (dulu kurang 14 kg palsu)', mA.kgHariBaru === 14 && mA.sistem === bulat(B21 - 14) && mA.beda === 0, mA);
  var T = susunTutup(D, w('2026-11-22', '04:00'), false); var td = dok(T, 'tutupHari')[0] || {};
  cek('B5 dokumen: hariBaru tablet {net 200.000, n 1, jam 02:35, id [t22a]}, laci 21 Nov 1.400.000, hitungan tablet asli 1.600.000, tanpa penyesuaian stok, baris timbang membawa 14 kg',
    !T.tolak && J(td.hariBaru) === J({ pilih: 'tablet', net: 200000, n: 1, tanggal: '2026-11-22', jam: '02:35', id: ['t22a'], kg: [{ merk: 'Angsa', kg: 14, dipakai: true }] }) && td.kasFisikLaci === 1400000 && td.selisih === 0
    && td.dariTablet && td.dariTablet.hitung === 1600000 && !dok(T, 'penyesuaianStok').length && td.timbang[0].hariBaru === 14, T.tolak || td);
});

// ==================== C · beras: tutup 27 Nov pada 28 Nov 08:50, ditimbang 08:40 ====================
blok('C', function () {
  reset([titik('2026-11-26', 1000000, '2026-11-26T14:00:00.000Z'), jual('s27a', 's27a', '2026-11-27', '14:00', 'Tunai', 'IR64 Apex', 40, 600000),
    jual('s28a', 's28a', '2026-11-28', '07:30', 'Tunai', 'IR64 Apex', 24.8, 372000), jual('s28b', 's28b', '2026-11-28', '08:45', 'Tunai', 'IR64 Apex', 10, 150000)]);
  var B27 = buku('IR64 Apex', '2026-11-27'); var fisik = bulat(B27 - 24.8);
  var Dc = function (p) { return DRAF(Object.assign({ lembar: { 100000: 19 }, receh: 72000, laciSaat: '2026-11-28 08:35', timbang: { 'IR64 Apex': String(fisik).replace('.', ',') }, timbangSaat: { 'IR64 Apex': '2026-11-28 08:40' },
    status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'beres', amankan: 'lewat' } }, p || {})); };
  var K = kini('2026-11-28', '08:50'); var W = w('2026-11-28', '08:50');
  var H0 = hitungTutup(Dc(), K);
  cek('C1 belum memilih: ditanya (uang 07:30 & beras terjual sebelum ditimbang), Tutup ditolak', H0.hariBaru && H0.hariBaru.tanya && /pilih dulu/.test(H0.tolakTutup) && /beras terjual sesudah 00\.00 sebelum ditimbang/.test(H0.tolakTutup)
    && J(H0.hariBaru.kg) === J([{ merk: 'IR64 Apex', kg: 24.8, dipakai: false }]), [H0.hariBaru, H0.tolakTutup]);
  var Ha = hitungTutup(Dc({ hariBaru: 'sekarang' }), K); var m = (Ha.timbang || []).find(function (x) { return x.merk === 'IR64 Apex'; }) || {};
  var Ta = susunTutup(Dc({ hariBaru: 'sekarang' }), W, false); var ta = dok(Ta, 'tutupHari')[0] || {};
  cek('C2 (a) ditimbang 08:40 = buku 27 Nov − 24,8 kg (jual 07:30; jual 08:45 sesudah ditimbang TIDAK ikut) → cocok, TANPA penyesuaian palsu; laci pas',
    m.kgHariBaru === 24.8 && m.sistem === fisik && m.beda === 0 && !Ta.tolak && !dok(Ta, 'penyesuaianStok').length && ta.selisih === 0 && ta.timbang[0].hariBaru === 24.8
    && /terjual sesudah 00\.00 sebelum ditimbang: IR64 Apex 24,8 kg/.test(Ta.teks), [m, Ta.tolak, dok(Ta, 'penyesuaianStok'), ta.selisih, Ta.teks]);
  var Tb = susunTutup(Dc({ hariBaru: 'sebelum', alasan: ALASAN }), W, false); var pb = dok(Tb, 'penyesuaianStok');
  cek('C3 (b) SEBELUM 00.00 = perilaku lama: penyesuaian −24,8 kg (palsu bila sebenarnya ditimbang pagi)', !Tb.tolak && pb.length === 1 && pb[0].selisihKg === -24.8 && pb[0].kgSistem === B27, Tb.tolak || pb);
});

// ==================== CK · tombol "Cocok" diketuk SEBELUM memilih, lalu pilihan berubah (sanggahan K31: penyesuaian stok palsu ±24,8 kg) ====================
blok('CK', function () {
  reset([titik('2026-11-26', 1000000, '2026-11-26T14:00:00.000Z'), jual('s27a', 's27a', '2026-11-27', '14:00', 'Tunai', 'IR64 Apex', 40, 600000), jual('s28a', 's28a', '2026-11-28', '07:30', 'QRIS', 'IR64 Apex', 24.8, 372000)]);
  var K = kini('2026-11-28', '08:50'); var W = w('2026-11-28', '08:50'); var B27 = buku('IR64 Apex', '2026-11-27'); var koma = function (x) { return String(x).replace('.', ','); };
  var dasar = DRAF({ lembar: { 100000: 16 }, receh: 0, laciSaat: '2026-11-28 08:35', alasan: ALASAN, status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'beres', amankan: 'lewat' } });
  var H0 = hitungTutup(dasar, K); var m0 = (H0.timbang || []).find(function (x) { return x.merk === 'IR64 Apex'; }) || {};
  // = tdTimbangCocok: angka catatan yang tampil saat itu + tanda Cocok
  var D1 = Object.assign({}, dasar, { timbang: { 'IR64 Apex': koma(m0.sistem) }, timbangSaat: { 'IR64 Apex': '2026-11-28 08:40' }, timbangCocok: { 'IR64 Apex': true } });
  var P1 = tdPilihHariBaru(D1, 'sekarang', K); var D2 = Object.assign({}, D1, P1); var T2 = susunTutup(D2, W, false);
  var P3 = tdPilihHariBaru(D2, 'sebelum', K); var D3 = Object.assign({}, D2, P3); var T3 = susunTutup(D3, W, false);
  cek('CK1 Cocok diketuk sebelum memilih (catatan ' + koma(m0.sistem) + ' kg = buku 27 Nov) lalu SEKARANG: angka Cocok ikut catatan baru ' + koma(bulat(B27 - 24.8)) + ' → TANPA penyesuaian palsu; balik ke SEBELUM: ikut lagi ' + koma(B27) + ', tanpa penyesuaian',
    m0.sistem === B27 && P1.hariBaru === 'sekarang' && P1.timbang && P1.timbang['IR64 Apex'] === koma(bulat(B27 - 24.8)) && !T2.tolak && !dok(T2, 'penyesuaianStok').length
    && P3.timbang && P3.timbang['IR64 Apex'] === koma(B27) && !T3.tolak && !dok(T3, 'penyesuaianStok').length, [m0.sistem, P1, T2.tolak, dok(T2, 'penyesuaianStok'), P3, dok(T3, 'penyesuaianStok')]);
  // angka timbangan yang DIKETIK tetap (tanpa tanda Cocok): SEKARANG = cocok, SEBELUM = kurang 24,8 kg (perilaku C2/C3)
  var D4 = Object.assign({}, dasar, { timbang: { 'IR64 Apex': koma(bulat(B27 - 24.8)) }, timbangSaat: { 'IR64 Apex': '2026-11-28 08:40' } });
  var P4 = tdPilihHariBaru(D4, 'sekarang', K); var T4 = susunTutup(Object.assign({}, D4, P4), W, false);
  cek('CK2 angka yang diketik tidak diubah pilihan (patch hanya hariBaru), SEKARANG tanpa penyesuaian', J(P4) === J({ hariBaru: 'sekarang' }) && !T4.tolak && !dok(T4, 'penyesuaianStok').length, [P4, T4.tolak, dok(T4, 'penyesuaianStok')]);
});

// ==================== TB · hitungan TABLET dipakai, owner menimbang SENDIRI sesudah 00.00 (tinjauan K31–K34, temuan 1) ====================
var BEN_T = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', operatorId: 'o1', uid: 'uid-tablet' };
var koma = function (x) { return String(x).replace('.', ','); };
var mAngsa = function (H) { return ((H && H.timbang) || []).find(function (m) { return m.merk === 'Angsa'; }) || {}; };
// tablet mengirim hitungan laci 2.900.000 (29 lembar, tidak dipindah) pada tgl / jam tulis; timbang = kiriman tablet (boleh kosong) → persetujuan menunggu
var kirimHL = function (tgl, jam, timbang) { var R = hlSusunKirim({ lembar: { 100000: 29 }, receh: '0', amankan: 'tidak', timbang: timbang || {} }, BEN_T, w(tgl, jam));
  var M = R.dokumen ? R.dokumen[0].data : null; if (M) pasok('persetujuan', cacheMentah('persetujuan').concat([M])); return M || { id: 'GAGAL ' + R.tolak }; };
blok('TB', function () {
  var K = kini('2026-11-25', '04:29'); var W = w('2026-11-25', '04:29');
  // owner memakai hitungan tablet lalu menimbang Angsa SENDIRI 25 Nov 04:20 (jual Angsa 50 kg 03:35 hari baru): angka timbangan = buku 24 Nov − 50 kg
  var pakai = function (tgl, jam, p) { reset(DATA_A); var M = kirimHL(tgl, jam); var P = hlTerapkan(M.id, { rekening: 'lewat', sisih: 'lewat' }); var B24 = buku('Angsa', '2026-11-24');
    return DRAF(Object.assign({}, P.patch, { alasan: ALASAN, timbang: { Angsa: koma(bulat(B24 - 50)) }, timbangSaat: { Angsa: '2026-11-25 04:20' }, status: Object.assign({}, P.patch.status, { timbang: 'beres' }) }, p || {})); };
  var B24 = (reset(DATA_A), buku('Angsa', '2026-11-24'));
  // (a) hitungan tablet 24 Nov 21:00 — SEBELUM 00.00
  var D0 = pakai('2026-11-24', '21:00'); var H0 = hitungTutup(D0, K); var T0 = susunTutup(D0, W, false);
  cek('TB1 tablet 24 Nov 21:00 (sebelum 00.00) + owner menimbang Angsa sendiri 04:20: DITANYA — Tutup ditolak "beras terjual sesudah 00.00 sebelum ditimbang (Angsa 50 kg) — pilih dulu: ditimbang SEKARANG atau SEBELUM 00.00"; langkah laci TIDAK ditolak, uang hari baru tidak ada (laci dari tablet)',
    H0.hariBaru && H0.hariBaru.kgTanya === true && H0.hariBaru.tablet === false && H0.hariBaru.n === 0 && H0.hariBaru.pilih === '' && /^Tutup lewat tengah malam: beras terjual sesudah 00\.00 sebelum ditimbang \(Angsa 50 kg\) — pilih dulu: ditimbang SEKARANG atau SEBELUM 00\.00$/.test(H0.tolakTutup)
    && !H0.tolakLaci && H0.laciBuku === 2900000 && H0.selisih === 0 && mAngsa(H0).kgHariBaruAda === 50 && mAngsa(H0).kgHariBaru === 0 && /pilih dulu: ditimbang SEKARANG/.test(T0.tolak || '') && !T0.dokumen,
    [H0.hariBaru, H0.tolakTutup, H0.tolakLaci, T0.tolak]);
  var Ta = susunTutup(pakai('2026-11-24', '21:00', { hariBaru: 'sekarang' }), W, false); var ta = dok(Ta, 'tutupHari')[0] || {}; var tb = (ta.timbang || []).find(function (x) { return x.merk === 'Angsa'; }) || {};
  cek('TB2 (a) "Ditimbang SEKARANG": pembanding = buku 24 Nov − 50 kg → cocok, TANPA penyesuaian stok (dulu −50 kg bertanggal 24 Nov); laci = hitungan tablet 2.900.000 pas; jejak hariBaru { pilih "", net 0, n 0, id [], kgPilih sekarang, kgOwner Angsa 50 kg 04:20 }, baris timbang hariBaru 50; rekap menyebut beras hari baru',
    !Ta.tolak && !dok(Ta, 'penyesuaianStok').length && ta.kasFisikLaci === 2900000 && ta.selisih === 0 && ta.hariBaru && ta.hariBaru.pilih === '' && ta.hariBaru.net === 0 && ta.hariBaru.n === 0 && J(ta.hariBaru.id) === '[]'
    && ta.hariBaru.kgPilih === 'sekarang' && J(ta.hariBaru.kgOwner) === J([{ merk: 'Angsa', kg: 50, saat: '2026-11-25 04:20' }]) && !('kgOtomatis' in ta.hariBaru) && tb.hariBaru === 50 && tb.sistem === bulat(B24 - 50)
    && /\nTimbang cepat\s+semua cocok · terjual sesudah 00\.00 sebelum ditimbang: Angsa 50 kg\n/.test(Ta.teks || '') && !/uang hari baru di laci/.test(Ta.teks || ''), Ta.tolak || [ta.hariBaru, dok(Ta, 'penyesuaianStok'), ta.timbang, Ta.teks]);
  terap(Ta);
  cek('TB3 (a) buku Angsa akhir 25 Nov = isi karung sebenarnya ' + koma(bulat(B24 - 55.5)) + ' kg (dulu turun 50 kg lagi: dipotong dua kali)', buku('Angsa', '2026-11-25') === bulat(B24 - 55.5), [buku('Angsa', '2026-11-25'), bulat(B24 - 55.5)]);
  var Tb = susunTutup(pakai('2026-11-24', '21:00', { hariBaru: 'sebelum' }), W, false); var pb = dok(Tb, 'penyesuaianStok'); var tbb = dok(Tb, 'tutupHari')[0] || {};
  cek('TB4 (a) "Ditimbang SEBELUM 00.00" (ditimbang sebelum tengah malam, angkanya diketik belakangan) = pembanding buku 24 Nov → penyesuaian −50 kg (pilihan owner), jejak kgPilih sebelum',
    !Tb.tolak && pb.length === 1 && pb[0].selisihKg === -50 && pb[0].kgSistem === B24 && tbb.hariBaru && tbb.hariBaru.kgPilih === 'sebelum' && !('hariBaru' in ((tbb.timbang || [])[0] || {})), Tb.tolak || [pb, tbb.hariBaru]);
  // (b) hitungan tablet 25 Nov 02:35 — SESUDAH 00.00 (uang otomatis seperti dulu), owner menimbang 04:20
  var Db = pakai('2026-11-25', '02:35'); var Hb = hitungTutup(Db, K); var Tb2 = susunTutup(Object.assign({}, Db, { hariBaru: 'sekarang' }), W, false); var tb2 = dok(Tb2, 'tutupHari')[0] || {};
  cek('TB5 (b) tablet 25 Nov 02:35 + owner menimbang 04:20: uang tetap otomatis (pilih tablet, jam 02:35), beras DITANYA (dulu memakai jam 02:35 → −50 kg palsu); SEKARANG → tanpa penyesuaian, jejak pilih tablet + kgPilih sekarang',
    Hb.hariBaru && Hb.hariBaru.tablet === true && Hb.hariBaru.pilih === 'tablet' && Hb.hariBaru.kgTanya === true && /ditimbang SEKARANG atau SEBELUM 00\.00$/.test(Hb.tolakTutup) && !Hb.tolakLaci
    && !Tb2.tolak && !dok(Tb2, 'penyesuaianStok').length && tb2.hariBaru && tb2.hariBaru.pilih === 'tablet' && tb2.hariBaru.kgPilih === 'sekarang' && tb2.selisih === 0, [Hb.hariBaru, Hb.tolakTutup, Tb2.tolak, dok(Tb2, 'penyesuaianStok'), tb2.hariBaru]);
  // Cocok di lembar tablet: catatan yang tampil sebelum memilih = buku 24 Nov; "Ditimbang SEKARANG" menggeser angka Cocok ke catatan baru
  var Dc0 = pakai('2026-11-24', '21:00', { timbang: {}, timbangSaat: {} }); var mc0 = mAngsa(hitungTutup(Dc0, K));
  var Dc1 = Object.assign({}, Dc0, { timbang: { Angsa: koma(mc0.sistem) }, timbangSaat: { Angsa: '2026-11-25 04:20' }, timbangCocok: { Angsa: true } });   // = tdTimbangCocok
  var Pc = tdPilihHariBaru(Dc1, 'sekarang', K); var Tc = susunTutup(Object.assign({}, Dc1, Pc), W, false);
  cek('TB6 Cocok Angsa di lembar tablet (catatan ' + koma(mc0.sistem) + ' kg) lalu "Ditimbang SEKARANG": angka Cocok ikut catatan baru ' + koma(bulat(B24 - 50)) + ' → tanpa penyesuaian',
    mc0.sistem === B24 && Pc.hariBaru === 'sekarang' && Pc.timbang && Pc.timbang.Angsa === koma(bulat(B24 - 50)) && !Tc.tolak && !dok(Tc, 'penyesuaianStok').length, [mc0, Pc, Tc.tolak, dok(Tc, 'penyesuaianStok')]);
  // "Pakai hitungan ini" mengosongkan isian K31 lembar owner: (1) jam timbang & Cocok — angka KIRIMAN tablet (02:35) memakai jam hitungan, otomatis; (2) pilihan
  reset(DATA_A); var Md = kirimHL('2026-11-25', '02:35', { Angsa: koma(B24) });
  var Do = DRAF_A({ hariBaru: 'sekarang', timbang: { Angsa: koma(bulat(B24 - 50)) }, timbangSaat: { Angsa: '2026-11-25 04:20' }, timbangCocok: { Angsa: true } });
  var Pd = hlTerapkan(Md.id, Do.status); var Hd = hitungTutup(Object.assign({}, Do, Pd.patch, { alasan: ALASAN }), K); var md = mAngsa(Hd);
  cek('TB7 Cocok & SEKARANG di lembar owner lalu "Pakai hitungan" 25 Nov 02:35 yang menimbang Angsa: tanda Cocok, jam timbang & pilihan dikosongkan; angka kiriman tablet memakai jam hitungan 02:35 (otomatis, tidak ditanya), cocok',
    Pd.patch && Pd.patch.timbangCocok === null && Pd.patch.timbangSaat === null && Pd.patch.hariBaru === null && md.nyata === B24 && md.kgHariBaru === 0 && md.beda === 0 && !(Hd.hariBaru && Hd.hariBaru.kgTanya) && !Hd.tolakTutup,
    [Pd.patch && [Pd.patch.timbangCocok, Pd.patch.timbangSaat, Pd.patch.hariBaru], md, Hd.hariBaru, Hd.tolakTutup]);
  reset(DATA_A); var Me = kirimHL('2026-11-24', '21:00');
  var De = Object.assign({}, DRAF_A({ hariBaru: 'sekarang' }), hlTerapkan(Me.id, LEWAT).patch, { alasan: ALASAN }); De.timbang = { Angsa: koma(bulat(B24 - 50)) }; De.timbangSaat = { Angsa: '2026-11-25 04:20' };
  var He = hitungTutup(De, K);
  cek('TB8 pilihan SEKARANG milik hitungan laci owner TIDAK terbawa ke hitungan tablet: beras yang lalu ditimbang owner tetap DITANYA', He.hariBaru && He.hariBaru.kgTanya === true && He.hariBaru.kgPilih === '' && /pilih dulu: ditimbang SEKARANG/.test(He.tolakTutup),
    [He.hariBaru, He.tolakTutup]);
  // tutup ULANG sesudah tutup lewat 00.00: hitungan tablet baru 25 Nov 05:00, owner menimbang Angsa 05:05 → otomatis SEKARANG (timbang sekarang pasti sesudah 00.00)
  reset(DATA_A); terap(susunTutup(DRAF_A({ hariBaru: 'sekarang', alasan: ALASAN }), W, false)); var Mu = kirimHL('2026-11-25', '05:00');
  var Du = DRAF(Object.assign({}, hlTerapkan(Mu.id, LEWAT).patch, { alasan: ALASAN, timbang: { Angsa: koma(bulat(B24 - 55.5)) }, timbangSaat: { Angsa: '2026-11-25 05:05' } }));
  Du.status = Object.assign({}, Du.status, { timbang: 'beres' }); var Hu = hitungTutup(Du, kini('2026-11-25', '05:10')); var Tu = susunTutup(Du, w('2026-11-25', '05:10'), true); var tu = dok(Tu, 'tutupHari')[0] || {};
  cek('TB9 tutup ULANG 05:10 (tutup pertama 04:29) dengan hitungan tablet 05:00 & timbang owner 05:05: tidak ditanya, beras 55,5 kg dikurangkan otomatis, tanpa penyesuaian; jejak kgOtomatis ulang',
    Hu.hariBaru && Hu.hariBaru.kgTanya === false && Hu.hariBaru.kgPilih === 'sekarang' && mAngsa(Hu).kgHariBaru === 55.5 && mAngsa(Hu).beda === 0 && !Tu.tolak && !dok(Tu, 'penyesuaianStok').length && tu.hariBaru && tu.hariBaru.kgOtomatis === 'ulang',
    [Hu.hariBaru, mAngsa(Hu), Tu.tolak, tu.hariBaru]);
});

// ==================== CL · Cocok → Pakai hitungan tablet → Lepas → SEKARANG (tinjauan K31–K34, temuan 2) ====================
blok('CL', function () {
  reset(DATA_A); var K = kini('2026-11-25', '04:29'); var W = w('2026-11-25', '04:29'); var M = kirimHL('2026-11-24', '21:00');
  var a0 = mAngsa(hitungTutup(DRAF_A(), K));
  var D0 = DRAF_A({ timbang: { Angsa: koma(a0.sistem) }, timbangCocok: { Angsa: true }, timbangSaat: { Angsa: '2026-11-25 04:20' } });   // = tdTimbangCocok
  var D1 = Object.assign({}, D0, hlTerapkan(M.id, D0.status).patch); var D2 = Object.assign({}, D1, hlLepas(D1.status));
  var D3 = Object.assign({}, D2, { lembar: { 100000: 42 }, receh: 75000, laciSaat: '2026-11-25 04:25', status: LEWAT, alasan: ALASAN });
  var P = tdPilihHariBaru(D3, 'sekarang', K); var T = susunTutup(Object.assign({}, D3, P), W, false); var t = dok(T, 'tutupHari')[0] || {};
  cek('CL1 Cocok → Pakai hitungan tablet → Lepas: tanda Cocok, jam timbang & pilihan ikut kosong; SEKARANG tidak mengisi lagi timbang yang kosong — dokumen tanpa baris timbang, rekap "Timbang cepat dilewati" (dulu "semua cocok" ' + koma(bulat(a0.sistem - 50)) + ' kg)',
    D2.timbangCocok === null && D2.timbangSaat === null && D2.hariBaru === null && J(D2.timbang) === '{}' && J(P) === J({ hariBaru: 'sekarang' }) && !T.tolak && J(t.timbang) === '[]' && /\nTimbang cepat\s+dilewati\n/.test(T.teks || '') && !/semua cocok/.test(T.teks || ''),
    [D2.timbangCocok, D2.timbangSaat, D2.hariBaru, P, T.tolak, t.timbang, (T.teks || '').split('\n').filter(function (x) { return /Timbang/.test(x); })]);
  var P2 = tdPilihHariBaru(DRAF_A({ timbang: { Angsa: '' }, timbangCocok: { Angsa: true }, timbangSaat: { Angsa: '2026-11-25 04:20' } }), 'sekarang', K);
  cek('CL2 tanda Cocok tanpa angka timbang (draf lama) → pilihan hanya menyimpan hariBaru, timbang tetap kosong', J(P2) === J({ hariBaru: 'sekarang' }), P2);
  // Pakai hitungan tablet → owner menekan Cocok Angsa & "Ditimbang SEKARANG" di lembar tablet → Lepas → menghitung laci sendiri
  reset(DATA_A); var M3 = kirimHL('2026-11-24', '21:00'); var E1 = Object.assign({}, DRAF_A(), hlTerapkan(M3.id, LEWAT).patch); var e1 = mAngsa(hitungTutup(E1, K));
  var E2 = Object.assign({}, E1, { timbang: { Angsa: koma(e1.sistem) }, timbangSaat: { Angsa: '2026-11-25 04:20' }, timbangCocok: { Angsa: true } }); E2 = Object.assign({}, E2, tdPilihHariBaru(E2, 'sekarang', K));
  var E3 = Object.assign({}, E2, hlLepas(E2.status), { lembar: { 100000: 42 }, receh: 75000, laciSaat: '2026-11-25 04:25', status: LEWAT, alasan: ALASAN }); var H3 = hitungTutup(E3, K);
  cek('CL3 Pakai → Cocok & "Ditimbang SEKARANG" di lembar tablet → Lepas: tanda Cocok, jam timbang & pilihan ikut kosong; hitungan sendiri sesudahnya DITANYA lagi (uang hari baru Rp1.377.500), timbang kosong',
    E2.hariBaru === 'sekarang' && E3.timbangCocok === null && E3.timbangSaat === null && E3.hariBaru === null && J(E3.timbang) === '{}' && H3.hariBaru && H3.hariBaru.tanya === true && H3.hariBaru.net === 1377500
    && /pilih dulu: dihitung SEKARANG atau SEBELUM 00\.00/.test(H3.tolakTutup), [E2.hariBaru, E3.timbangCocok, E3.timbangSaat, E3.hariBaru, E3.timbang, H3.hariBaru && H3.hariBaru.tanya, H3.tolakTutup]);
});

// ==================== HB2 · dua tagihan / dua upah pada menit yang sama = dua catatan uang hari baru (tinjauan K31–K34, temuan 3) ====================
blok('HB2', function () {
  reset(DATA_A); terap(susunBayarTagihan('listrik', '150000', 'laci', w('2026-11-25', '03:00'))); terap(susunBayarTagihan('internet', '100000', 'laci', w('2026-11-25', '03:00')));
  var HB = tdHariBaru('2026-11-24', '2026-11-25', '04:25'); var T = susunTutup(DRAF_A({ hariBaru: 'sekarang', alasan: ALASAN }), w('2026-11-25', '04:29'), false); var t = dok(T, 'tutupHari')[0] || {};
  cek('HB2 tagihan listrik Rp150.000 + internet Rp100.000 dibayar dari laci 25 Nov 03:00: DUA catatan (5, dulu satu baris −250.000 & 4), rekap "(00.00–04:25, 5 catatan)"; jumlah tetap +1.127.500; hariBaru.id tanpa id tetap',
    HB.n === 5 && HB.net === 1127500 && J(HB.daftar.filter(function (x) { return x.jam === '03:00'; }).map(function (x) { return [x.nama, x.n]; })) === J([['Biaya bulanan', -150000], ['Biaya bulanan', -100000]])
    && !T.tolak && t.hariBaru.n === 5 && t.hariBaru.net === 1127500 && /\(00\.00–04:25, 5 catatan\)/.test(T.teks || '') && J(t.hariBaru.id.slice().sort()) === J(['k25a1', 'k25a2', 'k25b', 'k25c']), [HB.n, HB.daftar, T.tolak, t.hariBaru]);
  reset(DATA_A); var hari = { '2026-11-20': 1, '2026-11-21': 1, '2026-11-22': 1, '2026-11-23': 1, '2026-11-24': 1 };
  pasok('absenKaryawan', ambilAbsenKaryawan().concat([{ id: 'karyawan uji|2026-11', nama: 'Karyawan Uji', bulan: '2026-11', hari: hari }, { id: 'karyawan dua|2026-11', nama: 'Karyawan Dua', bulan: '2026-11', hari: hari }]));
  var U1 = susunBayarUpah('Karyawan Uji', 'semua', w('2026-11-25', '02:00')); terap(U1); var U2 = susunBayarUpah('Karyawan Dua', 'semua', w('2026-11-25', '02:00')); terap(U2);
  var HU = tdHariBaru('2026-11-24', '2026-11-25', '04:25'); var S = tdSesudahHitung('2026-11-25', '2026-11-25', '01:00');
  cek('HB3 dua upah Rp300.000 dibayar bersamaan 02:00: dua baris "Upah" (5 catatan), sama dengan daftar K32 (tdSesudahHitung) untuk baris yang sama',
    !U1.tolak && !U2.tolak && HU.n === 5 && J(HU.daftar.filter(function (x) { return x.jam === '02:00'; }).map(function (x) { return [x.nama, x.n]; })) === J([['Upah', -300000], ['Upah', -300000]])
    && S.daftar.filter(function (x) { return x.jam === '02:00'; }).length === 2, [U1.tolak, U2.tolak, HU.n, HU.daftar, S.daftar]);
});

// ==================== D · batal nota hari baru yang ikut dikurangkan — KEPUTUSAN OWNER: selisih malam itu TETAP, hari berikutnya digeser ====================
var NOTA_SALAH = jual('k25e', 'k25e', '2026-11-25', '04:00', 'Tunai', 'Angsa', 7, 100000);   // salah catat: uangnya tidak pernah ada di laci (nota hantu)
var tutupA = function (tambah) { reset(DATA_A.concat([NOTA_SALAH]).concat(tambah || [])); var T = susunTutup(DRAF_A({ hariBaru: 'sekarang', alasan: ALASAN }), w('2026-11-25', '04:29'), false); terap(T); return T; };
var TD_ = function (iso) { return (ambilTutupHari() || []).find(function (x) { return x.tanggal === iso; }) || {}; };
var ST_L = { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' };
var tutup25 = function (jam) { var T = susunTutup(DRAF({ lembar: { 100000: 2 }, receh: 72500, alasan: ALASAN, status: ST_L }), w('2026-11-25', jam || '21:00'), false); terap(T); return T; };
var dokKoreksi = function (R) { return (R.dokumen || []).filter(function (x) { return x.koleksi === 'tutupHari' || x.koleksi === 'pengaturan'; }).map(function (x) { return x.koleksi + ':' + (x.data.tanggal || x.data.id); }); };
blok('D', function () {
  var T = tutupA(); var t0 = dok(T, 'tutupHari')[0] || {};
  cek('D0 nota salah catat 04:00 ikut uang hari baru (1.477.500, 4 catatan) → malam 24 Nov KURANG 102.500 (owner mencarinya)', t0.selisih === -102500 && t0.hariBaru.net === 1477500 && t0.hariBaru.n === 4 && t0.hariBaru.id.indexOf('k25e') >= 0 && t0.kasAwalBesokLaci === -1285000, t0);
  var P = bnPeriksa({ trxId: 'k25e' }); var R = bnSusun({ trxId: 'k25e' }, 'salah catat', w('2026-11-25', '10:00'));
  cek('D1 batal: malam 24 Nov DILEWATI — tidak ada dokumen tutup 24 Nov maupun patokan yang ditulis (selisih −102.500, laci & laci dibawa tetap)',
    !R.tolak && !dok(R, 'tutupHari').length && !dok(R, 'pengaturan').length, R.tolak || dokKoreksi(R));
  cek('D2 kalimat: nota ini ikut uang hari baru malam 24 Nov — selisih malam itu tetap; 25 Nov belum ditutup, tutup berikutnya menghitungnya sendiri',
    P.akibat && P.akibat.some(function (x) { return /^Tutup 24 Nov 2026 04:29 \(25 Nov dini hari\): nota ini dicatat sesudah 00\.00 dan uangnya ikut dipisah sebagai uang hari baru 25 Nov — selisih laci malam itu tetap kurang Rp102\.500$/.test(x); })
    && P.akibat.some(function (x) { return /^Hari 25 Nov 2026 belum ditutup — belum ada tutup hari yang memuat nota ini/.test(x); }), P.akibat);
  terap(R);
  cek('D3 sesudah batal: malam 24 Nov tetap −102.500; laci seharusnya 25 Nov = patokan −1.285.000 + catatan 25 Nov 1.457.500 = 172.500 (nota hantu: 25 Nov akan LEBIH 100.000 — pilihan owner)',
    wtSelisihMalam(TD_('2026-11-24')) === -102500 && rumusLaci('2026-11-25').seharusnya === 172500, [wtSelisihMalam(TD_('2026-11-24')), rumusLaci('2026-11-25').seharusnya]);
});
blok('D4', function () {
  // 25 Nov SUDAH ditutup (21:00, laci sebenarnya 272.500 → pas) sebelum nota salah itu dibatalkan
  tutupA(); var s25 = (dok(tutup25(), 'tutupHari')[0] || {}).selisih;
  var R = bnSusun({ trxId: 'k25e' }, 'salah catat', w('2026-11-26', '09:00')); var d25 = dok(R, 'tutupHari', '2026-11-25')[0] || {};
  cek('D4 25 Nov sudah ditutup (pas): batal nota hari baru TIDAK menulis tutup 24 Nov, menggeser tutup 25 Nov 0 → LEBIH 100.000 — jumlah dua malam −2.500 (sungguhan)',
    s25 === 0 && !R.tolak && !dok(R, 'tutupHari', '2026-11-24').length && d25.selisih === 100000 && wtSelisihMalam(TD_('2026-11-24')) + d25.selisih === -2500, [s25, R.tolak, dokKoreksi(R), d25.selisih]);
});

// ==================== F · tutup ULANG malam yang sama lalu batal ====================
blok('F', function () {
  tutupA(); var T2 = susunTutup(DRAF({ lembar: { 100000: 2 }, receh: 72500, laciSaat: '2026-11-25 05:05', hariBaru: 'sekarang', status: ST_L }), w('2026-11-25', '05:10'), true);
  var t2 = dok(T2, 'tutupHari')[0] || {}; terap(T2);
  cek('F0 tutup ulang 05:10: laci sebenarnya 272.500 − uang hari baru 1.557.500 (6 catatan) = −1.285.000 = patokan tutup 04:29 → selisih 0; selisih satu malam −102.500', !T2.tolak && t2.selisih === 0 && t2.hariBaru.n === 6 && t2.riwayat.length === 1 && wtSelisihMalam(t2) === -102500, T2.tolak || [t2.selisih, t2.hariBaru, wtSelisihMalam(t2)]);
  var R = bnSusun({ trxId: 'k25e' }, 'salah catat', w('2026-11-25', '10:00')); var P = bnPeriksa({ trxId: 'k25e' });
  cek('F1 batal: dokumen tutup 24 Nov (tutup 04:29 & tutup ulang 05:10) TIDAK ditulis, selisih satu malam tetap −102.500; kalimat menyebut tutup PERTAMA yang memisahkannya (04:29)',
    !R.tolak && !dok(R, 'tutupHari').length && !dok(R, 'pengaturan').length && P.akibat.some(function (x) { return /^Tutup 24 Nov 2026 04:29 \(25 Nov dini hari\): nota ini .* tetap kurang Rp102\.500$/.test(x); }), R.tolak || [dokKoreksi(R), P.akibat]);
});

// ==================== UL · tutup ULANG sesudah tutup lewat 00.00: otomatis SEKARANG, tanpa bertanya (sanggahan K31) ====================
blok('UL', function () {
  var D2 = function (p) { return DRAF(Object.assign({ lembar: { 100000: 2 }, receh: 72500, laciSaat: '2026-11-25 05:05', alasan: ALASAN, status: ST_L }, p || {})); };
  var jalan = function (pertama) {
    reset(DATA_A); terap(susunTutup(DRAF_A({ hariBaru: pertama, alasan: ALASAN }), w('2026-11-25', '04:29'), false));
    var H = hitungTutup(D2(), kini('2026-11-25', '05:10')); var T = susunTutup(D2({ hariBaru: 'sebelum' }), w('2026-11-25', '05:10'), true); var t = dok(T, 'tutupHari')[0] || {}; terap(T);
    return { H: H, T: T, t: t, malam: wtSelisihMalam(TD_('2026-11-24')), titik: T.titik && T.titik.laci, s25: rumusLaci('2026-11-25').seharusnya }; };
  var a = jalan('sekarang'); var B = a.H.hariBaru || {};
  cek('UL1 tutup 04:29 SEKARANG, tutup ulang 05:10 (laci 272.500 dihitung 05:05): TIDAK ditanya, otomatis SEKARANG (pilihan "sebelum" di draf diabaikan) — 5 catatan 1.457.500 dikurangkan, selisih 0, malam 24 Nov −2.500, titik −1.185.000, laci seharusnya 25 Nov 272.500 = laci sebenarnya',
    B.tanya === false && B.ulang === '04:29' && B.pilih === 'sekarang' && B.n === 5 && B.net === 1457500 && !a.H.tolakTutup && !a.H.tolakLaci && !a.T.tolak && a.t.selisih === 0 && a.malam === -2500 && a.titik === -1185000 && a.s25 === 272500
    && a.t.hariBaru.pilih === 'sekarang' && a.t.hariBaru.otomatis === 'ulang', [B, a.H.tolakTutup, a.T.tolak, a.t.selisih, a.malam, a.titik, a.s25, a.t.hariBaru]);
  var b = jalan('sebelum');
  cek('UL2 tutup 04:29 SEBELUM 00.00, tutup ulang 05:10: otomatis SEKARANG → selisih tutup ulang −1.377.500, malam 24 Nov −2.500, laci seharusnya 25 Nov 272.500 (dulu SEBELUM: +1.455.000 / 1.730.000)',
    !b.T.tolak && b.t.selisih === -1377500 && b.malam === -2500 && b.s25 === 272500, [b.T.tolak, b.t.selisih, b.malam, b.s25]);
  // tutup pertama SEBELUM tengah malam (24 Nov 23:00, laci pas), tutup ulang 25 Nov 04:29: hitungan bisa saja sebelum 00.00 → tetap DITANYA
  reset(DATA_A); terap(susunTutup(DRAF({ lembar: { 100000: 29 }, receh: 0, status: ST_L }), w('2026-11-24', '23:00'), false));
  var Hc = hitungTutup(DRAF_A({ alasan: ALASAN }), kini('2026-11-25', '04:29')); var Bc = Hc.hariBaru || {};
  cek('UL3 tutup pertama 23:00 (sebelum 00.00), tutup ulang 25 Nov 04:29: tetap DITANYA, Tutup ditolak sampai dipilih', Bc.tanya === true && !Bc.ulang && /pilih dulu/.test(Hc.tolakTutup), [Bc.tanya, Bc.ulang, Hc.tolakTutup]);
});

// ==================== N · uang hari baru MINUS (lebih banyak keluar): kalimat searah (sanggahan K31 — data toko: 4 dari 9 malam bernilai minus) ====================
blok('N', function () {
  var DATA_N = [titik('2026-11-23', 1000000, '2026-11-23T14:00:00.000Z'), jual('k24a', 'k24a', '2026-11-24', '10:00', 'Tunai', 'Angsa', 140, 2000000),
    { koleksi: 'pengeluaranHarian', data: { id: 'k24h', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-24', jam: '15:00', keterangan: 'Bensin antar', nominal: 100000, dari: 'laci' } },
    { koleksi: 'pengeluaranHarian', data: { id: 'k25h', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-25', jam: '00:30', keterangan: 'Beli lakban', nominal: 45000, dari: 'laci' } }];
  reset(DATA_N); var K = kini('2026-11-25', '00:44');
  var Dn = function (p) { return DRAF(Object.assign({ lembar: { 100000: 28 }, receh: 55000, laciSaat: '2026-11-25 00:40', status: ST_L }, p || {})); };
  var H0 = hitungTutup(Dn(), K); var Ha = hitungTutup(Dn({ hariBaru: 'sekarang' }), K); var Hb = hitungTutup(Dn({ hariBaru: 'sebelum', alasan: ALASAN }), K);
  var Ta = susunTutup(Dn({ hariBaru: 'sekarang' }), w('2026-11-25', '00:44'), false);
  cek('N uang keluar laci 25 Nov 00:30 Rp45.000, laci dihitung 00:40 = 2.855.000: Tutup ditolak "uang hari baru Rp45.000 (1 catatan sesudah 00.00) sudah keluar dari laci"; SEKARANG → laci 24 Nov 2.900.000 pas; SEBELUM → KURANG 45.000; rekap "uang hari baru keluar laci +Rp45.000"',
    H0.hariBaru && H0.hariBaru.net === -45000 && /^Tutup lewat tengah malam: uang hari baru Rp45\.000 \(1 catatan sesudah 00\.00\) sudah keluar dari laci — pilih dulu/.test(H0.tolakTutup)
    && Ha.laciBuku === 2900000 && Ha.selisih === 0 && Hb.selisih === -45000 && /\n  uang hari baru keluar laci\s+\+Rp45\.000 \(00\.00–00:40, 1 catatan\)\n/.test(Ta.teks || ''), [H0.tolakTutup, Ha.laciBuku, Ha.selisih, Hb.selisih, Ta.tolak, Ta.teks]);
});

// ==================== G · batal & pulih kasbon hari baru lewat Riwayat uang ====================
blok('G', function () {
  reset(DATA_A.concat([{ koleksi: 'kasbonMutasi', data: { id: 'k25g', tipe: 'ambil', namaPegawai: 'Karyawan Contoh', nominal: 50000, tanggal: '2026-11-25', jam: '04:10', catatan: 'salah catat' } }]));
  var T = susunTutup(DRAF_A({ hariBaru: 'sekarang', alasan: ALASAN }), w('2026-11-25', '04:29'), false); terap(T); var t0 = dok(T, 'tutupHari')[0] || {};
  var R = ruSusunBatal('kasbonMutasi', 'k25g', 'salah catat', w('2026-11-25', '10:00'));
  cek('G kasbon 04:10 Rp50.000 yang salah catat ikut dikurangkan → malam 24 Nov LEBIH 47.500; batal lewat Riwayat uang → malam 24 Nov TIDAK ditulis (tetap lebih 47.500), kabar menyebutnya',
    t0.selisih === 47500 && !R.tolak && !dok(R, 'tutupHari').length && /selisih laci malam itu tetap lebih Rp47\.500/.test((R.patch && R.patch.kabar) || ''), R.tolak || [t0.selisih, dokKoreksi(R), R.patch && R.patch.kabar]);
  terap(R); var bh = (dok(R, 'bukuHapus')[0] || {}).id; var Q = ruSusunPulih(bh, w('2026-11-25', '11:00'));
  cek('G pulihkan kasbon itu → malam 24 Nov juga tidak ditulis', !!bh && !Q.tolak && !dok(Q, 'tutupHari').length, Q.tolak || [bh, dokKoreksi(Q)]);
});

// ==================== U · nota hari baru SUNGGUHAN dibatalkan lalu dicatat ulang (sanggahan K31: rancangan K31 lama membuat 24 Nov LEBIH, 25 Nov KURANG) ====================
blok('U', function () {
  reset(DATA_A.concat([NOTA_SALAH]));   // nota 04:00 Rp100.000 yang uangnya ADA di laci (barangnya salah ketik): laci dihitung 4.375.000
  var T = susunTutup(DRAF_A({ lembar: { 100000: 43 }, receh: 75000, hariBaru: 'sekarang', alasan: ALASAN }), w('2026-11-25', '04:29'), false); var t0 = dok(T, 'tutupHari')[0] || {}; terap(T);
  var R = bnSusun({ trxId: 'k25e' }, 'salah catat', w('2026-11-25', '10:00')); terap(R);
  terapkanKeCache([jual('k25e2', 'k25e2', '2026-11-25', '10:00', 'Tunai', 'IR64 Apex', 7, 100000)]);
  var s25 = (dok(tutup25(), 'tutupHari')[0] || {}).selisih;
  cek('U batal + catat ulang Rp100.000 (25 Nov 10:00): malam 24 Nov tetap −2.500, laci seharusnya 25 Nov 272.500 = laci sebenarnya, tutup 25 Nov PAS',
    t0.selisih === -2500 && !R.tolak && !dok(R, 'tutupHari').length && wtSelisihMalam(TD_('2026-11-24')) === -2500 && s25 === 0, [t0.selisih, R.tolak, dokKoreksi(R), wtSelisihMalam(TD_('2026-11-24')), s25]);
});

// ==================== K · pergantian bulan: tutup 30 Nov lewat 00.00, November dikunci, nota 1 Des dibatalkan (sanggahan K31: batal DITOLAK) ====================
blok('K', function () {
  reset([titik('2026-11-29', 1000000, '2026-11-29T14:00:00.000Z'), jual('n30', 'n30', '2026-11-30', '10:00', 'Tunai', 'Angsa', 140, 2000000), jual('d01', 'd01', '2026-12-01', '00:30', 'Tunai', 'Angsa', 7, 100000)]);
  var T30 = susunTutup(DRAF({ lembar: { 100000: 31 }, receh: 0, laciSaat: '2026-12-01 00:55', hariBaru: 'sekarang', alasan: ALASAN, status: ST_L }), w('2026-12-01', '01:00'), false); var t30 = dok(T30, 'tutupHari')[0] || {}; terap(T30);
  var T1 = susunTutup(DRAF({ lembar: { 100000: 31 }, receh: 0, alasan: ALASAN, status: ST_L }), w('2026-12-01', '21:00'), false); terap(T1);
  terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'kunciPeriode', sampaiBulan: '2026-11' } }]);
  var R = bnSusun({ trxId: 'd01' }, 'salah catat', w('2026-12-03', '10:00')); var j = jagaKunci(R.dokumen || [], R.hapus || []);
  cek('K tutup 30 Nov (1 Des 01:00, SEKARANG) memisahkan nota 1 Des 00:30; November dikunci; batal nota itu 3 Des LOLOS — koreksi jatuh ke tutup 1 Des, tutup 30 Nov (terkunci) tidak disentuh',
    !T30.tolak && J(t30.hariBaru.id) === J(['d01']) && kunciSampai() === '2026-11' && !R.tolak && !j && J(dokKoreksi(R)) === J(['tutupHari:2026-12-01']), [T30.tolak, t30.hariBaru, R.tolak, j && j.pesan, dokKoreksi(R)]);
});

// ==================== R · rantai: tutup SEKARANG → tutup ulang → tutup 25 Nov → batal (sanggahan K31: jumlah selisih tidak berubah) ====================
blok('R', function () {
  tutupA(); var T2 = susunTutup(DRAF({ lembar: { 100000: 2 }, receh: 72500, laciSaat: '2026-11-25 05:05', hariBaru: 'sebelum', alasan: ALASAN, status: ST_L }), w('2026-11-25', '05:10'), true); terap(T2); tutup25();
  var jml = function () { return wtSelisihMalam(TD_('2026-11-24')) + wtSelisihMalam(TD_('2026-11-25')); }; var a = jml();
  var R = bnSusun({ trxId: 'k25e' }, 'salah catat', w('2026-11-26', '09:00')); terap(R);
  cek('R batal nota hantu 26 Nov: tutup 25 Nov yang digeser (24 Nov tidak), jumlah dua malam naik 100.000 → −2.500 (hitungan fisik tetap, Rp100.000 hantu keluar dari buku)',
    !R.tolak && J(dokKoreksi(R)) === J(['tutupHari:2026-11-25']) && jml() - a === 100000 && jml() === -2500, [R.tolak, dokKoreksi(R), a, jml()]);
});

// ==================== KC · karcis 25 Nov 03:40 "Tunai" yang dibayar QRIS: sekali perbaikan vs dua langkah (karcis pengganti ber-id baru) — hasilnya SAMA ====================
blok('KC', function () {
  var KARCIS = { koleksi: 'penjualan', data: { id: 'k25k', tanggal: '2026-11-25', jam: '03:40', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 100000, namaPelanggan: '' } };
  var mulai = function () { reset(DATA_A.concat([KARCIS])); var T = susunTutup(DRAF_A({ hariBaru: 'sekarang', alasan: ALASAN }), w('2026-11-25', '04:29'), false); terap(T); return dok(T, 'tutupHari')[0] || {}; };
  var t0 = mulai(); var P1 = susunPerbaikanKarcis({ karcis: { id: 'k25k', nominal: 100000 }, cara: 'QRIS', pelanggan: '', keranjang: [] }, w('2026-11-25', '09:00')); terap(P1);
  var j1 = [wtSelisihMalam(TD_('2026-11-24')), rumusLaci('2026-11-25').seharusnya];
  mulai(); var P2a = susunPerbaikanKarcis({ karcis: { id: 'k25k', nominal: 100000 }, cara: 'Tunai', pelanggan: 'Pembeli Contoh', keranjang: [] }, w('2026-11-25', '09:00')); terap(P2a);
  var ganti = ((P2a.dokumen || []).find(function (x) { return x.koleksi === 'penjualan' && x.data.koreksiDari === 'k25k'; }) || {}).data || {};
  var P2b = susunPerbaikanKarcis({ karcis: { id: String(ganti.id), nominal: 100000 }, cara: 'QRIS', pelanggan: 'Pembeli Contoh', keranjang: [] }, w('2026-11-25', '09:05')); terap(P2b);
  var j2 = [wtSelisihMalam(TD_('2026-11-24')), rumusLaci('2026-11-25').seharusnya];
  cek('KC perbaikan karcis jadi QRIS: sekali perbaikan = dua langkah (pengganti ' + ganti.id + ') — malam 24 Nov tetap −102.500, laci seharusnya 25 Nov 172.500 di kedua jalur',
    t0.selisih === -102500 && !P1.tolak && !P2a.tolak && !P2b.tolak && J(j1) === J([-102500, 172500]) && J(j2) === J(j1), [t0.selisih, P1.tolak, P2a.tolak, P2b.tolak, j1, j2]);
});

// ==================== T · tagihan & slip upah hari baru (baris mesin tanpa id) dibatalkan — aturan SAMA dengan uang keluar ber-id ====================
blok('T', function () {
  var cara = [
    ['uang keluar', 150000, function () { terapkanKeCache([{ koleksi: 'pengeluaranHarian', data: { id: 'k25x', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-25', jam: '03:00', keterangan: 'Salah catat', nominal: 150000, dari: 'laci' } }]); return function () { return ruSusunBatal('pengeluaranHarian', 'k25x', 'salah catat', w('2026-11-25', '10:00')); }; }],
    ['tagihan listrik', 150000, function () { var B = susunBayarTagihan('listrik', '150000', 'laci', w('2026-11-25', '03:00')); terap(B); return function () { return ruSusunBatal('biayaBulanan', '2026-11|listrik', 'salah catat', w('2026-11-25', '10:00')); }; }],
    ['slip upah', 300000, function () { pasok('absenKaryawan', ambilAbsenKaryawan().concat([{ id: 'karyawan uji|2026-11', nama: 'Karyawan Uji', bulan: '2026-11', hari: { '2026-11-20': 1, '2026-11-21': 1, '2026-11-22': 1, '2026-11-23': 1, '2026-11-24': 1 } }]));
      var B = susunBayarUpah('Karyawan Uji', 'semua', w('2026-11-25', '02:00')); terap(B); return function () { return ruSusunBatal('slipUpah', String(B.slip.id), 'salah catat', w('2026-11-25', '10:00')); }; }]];
  var hasil = cara.map(function (c) { reset(DATA_A); var batal = c[2](); var T = susunTutup(DRAF_A({ hariBaru: 'sekarang', alasan: ALASAN }), w('2026-11-25', '04:29'), false); terap(T); var t0 = dok(T, 'tutupHari')[0] || {};
    var R = batal(); terap(R); return { nama: c[0], selisih: t0.selisih, tolak: R.tolak || '', ditulis: dokKoreksi(R), malam24: wtSelisihMalam(TD_('2026-11-24')), seharusnya25: rumusLaci('2026-11-25').seharusnya, harap: [-2500 + c[1], 272500 + c[1]] }; });
  cek('T uang keluar, tagihan & slip upah 25 Nov dini hari (salah catat, ikut dikurangkan) dibatalkan: ketiganya malam 24 Nov TETAP (tidak ditulis), laci seharusnya 25 Nov naik sebesar catatannya',
    hasil.every(function (x) { return !x.tolak && !x.ditulis.length && x.selisih === x.harap[0] && x.malam24 === x.harap[0] && x.seharusnya25 === x.harap[1]; }), hasil);
});

// ==================== E · tutup SEBELUM tengah malam: tanpa pertanyaan, tanpa pengurangan, byte-sama ====================
blok('E', function () {
  reset(DATA_A); var B = buku('Angsa', '2026-11-24'); var W = w('2026-11-24', '23:30'); var K = kini('2026-11-24', '23:30');
  var dasar = { lembar: { 100000: 29 }, receh: 0, timbang: { Angsa: String(bulat(B - 1)).replace('.', ',') }, status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'beres', amankan: 'beres' } };
  var _a = _id; var T1 = susunTutup(DRAF(dasar), W, false); _id = _a; var T2 = susunTutup(DRAF(Object.assign({}, dasar, { hariBaru: 'sekarang', laciSaat: '2026-11-24 23:20', timbangSaat: { Angsa: '2026-11-24 23:25' } })), W, false);
  var H = hitungTutup(DRAF(Object.assign({}, dasar, { hariBaru: 'sekarang' })), K); var t1 = dok(T1, 'tutupHari')[0] || {};
  cek('E sebelum 00.00: tidak ditanya (hariBaru null), laci = hitungan, isian K31 di draf tidak mengubah SATU byte keluaran, dokumen tanpa kolom hariBaru',
    H.hariBaru === null && H.laciBuku === H.hitungKini && !H.lewatMalam && !H.tolakTutup && J(T1) === J(T2) && !('hariBaru' in t1) && t1.kasFisikLaci === 2900000 && J(t1.timbang[0]) === J({ merk: 'Angsa', sistem: B, fisik: bulat(B - 1) }), [H.hariBaru, J(T1) === J(T2), t1]);
});
print(J(hasil));
"""

BANDING = AWAL_JS + r"""
// hanya fungsi yang ada di versi lama & baru: susunTutup (draf dengan isian K31 — versi lama mengabaikannya)
reset(DATA_A); var B = buku('Angsa', '2026-11-24'); var out = {};
var dasar = { lembar: { 100000: 29 }, receh: 0, timbang: { Angsa: String(bulat(B - 1)).replace('.', ',') }, status: { laci: 'beres', rekening: 'beres', rekPilih: 'sudah', sisih: 'beres', timbang: 'beres', amankan: 'beres' }, rekPilih: 'sudah', hariBaru: 'sekarang', laciSaat: '2026-11-24 23:20' };
out.sebelum = susunTutup(DRAF(dasar), w('2026-11-24', '23:30'), false);
out.sebelumAlasan = susunTutup(DRAF(Object.assign({}, dasar, { lembar: { 100000: 30 }, alasan: ALASAN })), w('2026-11-24', '22:00'), false);
var lewat = susunTutup(DRAF_A({ hariBaru: 'sebelum', alasan: ALASAN }), w('2026-11-25', '04:29'), false);
(lewat.dokumen || []).forEach(function (x) { if (x.koleksi === 'tutupHari') delete x.data.hariBaru; }); out.lewatSebelum = lewat;
// yang DITULIS / dikirim / ditampilkan: dokumen, hapus, titik, teks rekap, kabar — H (objek hitungan di memori) tidak ikut
Object.keys(out).forEach(function (k) { delete out[k].H; });
print(J(out));
"""


# ---------- L · layar ASLI Uang (pemuat modul ES, DOM longgar — tanpa peramban) ----------
TAMPIL = r"""
__KINI = new __DateAsli('2026-11-24T21:29:00.000Z').getTime();   // 25 Nov 2026 04:29 WIB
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
function ok(nama, syarat, ket) { H.cek.push({ nama: nama, ok: !!syarat, ket: syarat ? '' : String(ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket))).slice(0, 700) }); }
var OWNER = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'u-owner', email: 'owner@contoh.invalid' };
var __versi = 0; D.dengarkan(function () { __versi += 1; });
var opsi = { akun: function () { return OWNER; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, sekarang: function () { return null; }, statusRingkas: function () { return 'OWNER'; },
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
var jual = function (id, trx, tgl, jam, cara, merk, kg, harga) { return { koleksi: 'penjualan', data: { id: id, trxId: trx, tanggal: tgl, jam: jam, caraBayar: cara, jenis: 'karung', merkSumber: merk, beratKarungAcuan: 50, jumlahKarung: kg / 50, totalKg: kg, hargaTotal: harga, hppTotalSaatJual: Math.round(harga * 0.92) } }; };
D.terapkanKeCache([jual('k24a', 'k24a', '2026-11-24', '10:00', 'Tunai', 'Angsa', 140, 2000000),
  { koleksi: 'pengeluaranHarian', data: { id: 'k24h', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-24', jam: '15:00', keterangan: 'Bensin antar', nominal: 100000, dari: 'laci' } },
  jual('k25a1', 'k25a', '2026-11-25', '03:35', 'Tunai', 'Angsa', 50, 700000), jual('k25a2', 'k25a', '2026-11-25', '03:35', 'Tunai', 'Angsa', 34, 500000),
  { koleksi: 'piutangMutasi', data: { id: 'k25b', tipe: 'bayar', namaPelanggan: 'Pembeli Contoh', nominal: 300000, tanggal: '2026-11-25', jam: '03:50', caraBayar: 'Tunai' } },
  { koleksi: 'kasbonMutasi', data: { id: 'k25c', tipe: 'ambil', namaPegawai: 'Karyawan Contoh', nominal: 122500, tanggal: '2026-11-25', jam: '04:17', catatan: 'Kasbon' } }]);
var X = pasangLayar('uang', 'pasangLayarUang');
var draf = { iso: '2026-11-24', lembar: { 100000: 42 }, receh: 77500, alasan: '', rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' }, laciSaat: '2026-11-25 04:25' };
X.setel({ keluarga: 'tutup', draf: draf });
var h1 = X.a.__html || '';
ok('L1 layar Uang › Tutup hari 25 Nov 04:29 (menutup 24 Nov): kartu "Lewat tengah malam — kapan laci dihitung?" di blok laci, daftar 03:35 Jual tunai +Rp1.200.000 · 03:50 Bon dibayar tunai +Rp300.000 · 04:17 Kasbon −Rp122.500, dua pilihan, pita ditolak sampai dipilih; tombol TUTUP berkalimat',
  /data-k="k5-hari-baru"/.test(h1) && /Lewat tengah malam — kapan laci dihitung\?/.test(h1) && /03:35 · Jual tunai<\/span><span class="n">\+Rp1\.200\.000/.test(h1) && /03:50 · Bon dibayar tunai<\/span><span class="n">\+Rp300\.000/.test(h1)
  && /04:17 · Kasbon karyawan\/owner<\/span><span class="n">−Rp122\.500/.test(h1) && /data-p="sekarang" data-k="hb-sekarang">Dihitung SEKARANG — termasuk Rp1\.377\.500 dari 3 catatan sesudah 00\.00</.test(h1)
  && /data-p="sebelum" data-k="hb-sebelum">Dihitung SEBELUM 00\.00</.test(h1) && /data-k="hb-belum"/.test(h1) && /data-aksi="tdTutup">Tutup lewat tengah malam: uang hari baru Rp1\.377\.500 \(3 catatan sesudah 00\.00\) sudah di laci — pilih dulu/.test(h1)
  && /Lewat tengah malam: pilih dulu kapan laci dihitung/.test(h1), h1.slice(Math.max(0, h1.indexOf('k5-hari-baru') - 200), h1.indexOf('k5-hari-baru') + 2600));
var mS = h1.match(/data-aksi="tdTimbangCocok" data-merk="Angsa" data-sistem="([^"]+)"/); var sAngsa = mS ? Number(mS[1]) : NaN;
klik(X.a, 'tdTimbangCocok', { merk: 'Angsa', sistem: mS ? mS[1] : '' }); klik(X.a, 'tdHariBaru', { p: 'sekarang' }); var dC = X.s().draf || {}; var hC = X.a.__html || '';
ok('L1b Cocok Angsa (catatan ' + sAngsa + ' kg) diketuk SEBELUM memilih, lalu SEKARANG lewat ketukan asli: angka Cocok ikut catatan baru (− 84 kg terjual 03:35), tombol Cocok tetap aktif',
  isFinite(sAngsa) && dC.hariBaru === 'sekarang' && dC.timbangCocok && dC.timbangCocok.Angsa === true && dC.timbang.Angsa === String(Math.round((sAngsa - 84) * 10) / 10).replace('.', ',')
  && /kaca-btn kecil aktif" data-aksi="tdTimbangCocok" data-merk="Angsa"/.test(hC), [sAngsa, dC.timbang, dC.timbangCocok, dC.hariBaru]);
X.setel({ draf: draf });
klik(X.a, 'tdHariBaru', { p: 'sekarang' }); var h2 = X.a.__html || '';
ok('L2 ketuk SEKARANG → pilihan aktif, baris "Laci 24 Nov 2026 = Rp4.277.500 − uang hari baru Rp1.377.500 · Rp2.900.000", pita ditolak hilang, selisih PAS',
  /seg aktif" data-aksi="tdHariBaru" data-p="sekarang"/.test(h2) && /data-k="hb-hasil"><span>Laci 24 Nov 2026 = Rp4\.277\.500 − uang hari baru Rp1\.377\.500<\/span><span class="n">Rp2\.900\.000/.test(h2) && !/data-k="hb-belum"/.test(h2)
  && /PAS — tidak ada selisih/.test(h2) && X.s().draf.hariBaru === 'sekarang', h2.slice(Math.max(0, h2.indexOf('hb-hasil') - 300), h2.indexOf('hb-hasil') + 600));
klik(X.a, 'tdTutup'); var h3 = X.a.__html || ''; var dok = (D.ambilTutupHari() || []).find(function (t) { return t.tanggal === '2026-11-24'; }) || {};
ok('L3 TUTUP lewat ketukan asli → dokumen menyimpan hariBaru; lembar tertutup: Laci dihitung Rp4.277.500 · Uang hari baru dipisah (00.00–04:25, 3 catatan) −Rp1.377.500 · Tinggal di laci · tanpa uang hari baru',
  dok.hariBaru && dok.hariBaru.pilih === 'sekarang' && dok.kasFisikLaci === 2900000 && /data-k="tertutup"/.test(h3) && /data-k="st-0"><span>Laci dihitung<\/span><span class="n">Rp4\.277\.500/.test(h3)
  && /data-k="st-1"><span>Uang hari baru dipisah \(00\.00–04:25, 3 catatan\)<\/span><span class="n">−Rp1\.377\.500/.test(h3) && /<span>Tinggal di laci · tanpa uang hari baru<\/span>/.test(h3), [dok.hariBaru, dok.kasFisikLaci, X.s().kabar, h3.slice(Math.max(0, h3.indexOf('tertutup')), h3.indexOf('tertutup') + 1800)]);
// sanggahan K31: tutup ULANG 05:10 sesudah tutup 04:29 (lewat 00.00) — pita otomatis, tanpa dua pilihan
__KINI = new __DateAsli('2026-11-24T22:10:00.000Z').getTime();   // 25 Nov 2026 05:10 WIB
X.setel({ koreksi: true, draf: { iso: '2026-11-24', lembar: { 100000: 2 }, receh: 72500, alasan: '', rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' }, laciSaat: '2026-11-25 05:05' } });
var h5 = X.a.__html || '';
ok('L5 tutup ulang 05:10 sesudah tutup 04:29: pita "Tutup ulang … sudah ditutup jam 04:29 (sesudah 00.00) … dipisah otomatis", tanpa pilihan SEKARANG / SEBELUM, tanpa pita ditolak',
  /data-k="k5-hari-baru-ulang">Tutup ulang: malam ini sudah ditutup jam 04:29 \(sesudah 00\.00\) — patokannya dipasang sesudah 00\.00, jadi laci yang dihitung sekarang pasti sesudah 00\.00\. Catatan sesudah 00\.00 sampai 05:05 \(3 catatan, Rp1\.377\.500\) dipisah otomatis dari laci 24 Nov 2026\./.test(h5)
  && !/data-k="hb-sekarang"/.test(h5) && !/data-k="hb-belum"/.test(h5), h5.slice(Math.max(0, h5.indexOf('k5-hari-baru') - 100), h5.indexOf('k5-hari-baru') + 900));
X.setel({ koreksi: false });
// hitungan tablet 22 Nov 02:35 untuk hari 21 Nov — owner membuka lembar 22 Nov 04:00: pita otomatis, tanpa pilihan
__KINI = new __DateAsli('2026-11-21T21:00:00.000Z').getTime();
D.terapkanKeCache([jual('t21a', 't21a', '2026-11-21', '10:00', 'Tunai', 'Angsa', 28, 400000), jual('t22a', 't22a', '2026-11-22', '01:50', 'Tunai', 'Angsa', 14, 200000),
  { koleksi: 'persetujuan', data: { id: 'hl-uji', tindakan: 'hitungLaci', status: 'menunggu', tanggal: '2026-11-21', jam: '02:35', tanggalTulis: '2026-11-22', hitung: 1600000, lembar: { 100000: 16 }, receh: 0, amankan: 0, kembalian: 192500, timbang: [], cekWadah: { dicek: 0, aktif: 0 }, mintaUid: 'u-tab', dari: 'Penjaga A', peran: 'ben', pada: '2026-11-21T19:35:00.000Z' } }]);
X.setel({ draf: null, keluarga: 'tutup' }); klik(X.a, 'tdHlPakai', { id: 'hl-uji' }); var h4 = X.a.__html || '';
ok('L4 hitungan tablet 22 Nov 02:35 dipakai → pita "dipisah otomatis" (tanpa pilihan), baris 01:50 Jual tunai +Rp200.000, laci 21 Nov = Rp1.600.000 − Rp200.000',
  /data-k="k5-hari-baru-tablet">Laci dihitung di tablet 22 Nov 2026 02:35 \(sesudah 00\.00\) — uang hari baru 00\.00–02:35 Rp200\.000 \(1 catatan\) dipisah otomatis dari laci 21 Nov 2026\./.test(h4)
  && /01:50 · Jual tunai<\/span><span class="n">\+Rp200\.000/.test(h4) && /data-k="hb-hasil"><span>Laci 21 Nov 2026 = Rp1\.600\.000 − uang hari baru Rp200\.000<\/span><span class="n">Rp1\.400\.000/.test(h4) && !/data-k="hb-sekarang"/.test(h4),
  [X.s().kabar, h4.slice(Math.max(0, h4.indexOf('k5-hari-baru') - 100), h4.indexOf('k5-hari-baru') + 900)]);
// sanggahan K31: uang hari baru MINUS — 28 Nov 00:44 menutup 27 Nov, uang keluar laci 28 Nov 00:30 Rp45.000, laci dihitung 00:40
__KINI = new __DateAsli('2026-11-27T17:44:00.000Z').getTime();
D.terapkanKeCache([jual('n27a', 'n27a', '2026-11-27', '10:00', 'Tunai', 'Angsa', 14, 200000),
  { koleksi: 'pengeluaranHarian', data: { id: 'n28h', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-28', jam: '00:30', keterangan: 'Beli lakban', nominal: 45000, dari: 'laci' } }]);
X.setel({ koreksi: false, draf: { iso: '2026-11-27', lembar: { 100000: 3 }, receh: 0, alasan: '', rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' }, laciSaat: '2026-11-28 00:40' } });
var h6 = X.a.__html || ''; klik(X.a, 'tdHariBaru', { p: 'sekarang' }); var h7 = X.a.__html || '';
ok('L6 uang hari baru MINUS (uang keluar 00:30 Rp45.000): kartu "Kalau laci dihitung sesudah uangnya keluar … malam 27 Nov 2026 KURANG dan besok LEBIH", pilihan "Dihitung SEKARANG — sesudah Rp45.000 keluar (1 catatan …)", tombol TUTUP "sudah keluar dari laci"; SEKARANG → "+ uang hari baru yang keluar Rp45.000"',
  /Kalau laci dihitung sesudah uangnya keluar, pisahkan — kalau tidak, malam 27 Nov 2026 KURANG dan besok LEBIH sebesar itu\./.test(h6) && !/27 Nov 2026 LEBIH dan besok KURANG/.test(h6)
  && /data-k="hb-sekarang">Dihitung SEKARANG — sesudah Rp45\.000 keluar \(1 catatan sesudah 00\.00\)</.test(h6) && /data-aksi="tdTutup">Tutup lewat tengah malam: uang hari baru Rp45\.000 \(1 catatan sesudah 00\.00\) sudah keluar dari laci — pilih dulu/.test(h6)
  && /data-k="hb-hasil"><span>Laci 27 Nov 2026 = Rp300\.000 \+ uang hari baru yang keluar Rp45\.000<\/span>/.test(h7), [h6.slice(Math.max(0, h6.indexOf('k5-hari-baru') - 50), h6.indexOf('k5-hari-baru') + 1400), (h7.match(/data-k="hb-hasil">.{0,160}/) || [''])[0]]);
// tinjauan K31–K34 (temuan 1): hitungan TABLET 29 Nov 21:00 (sebelum 00.00) dipakai 30 Nov 04:29, owner MENGETIK timbang Angsa sendiri (jual Angsa 20 kg 03:00)
function ketik(akar, nama, ds, v) { var f = akar.__aksi && akar.__aksi[nama]; if (!f) throw new Error('ketik tidak ada: ' + nama); var el = elDari(Object.assign({ ketik: nama }, ds || {}), v, 'ketik'); var r = f(v, el); __kurasMikro(); __tuntas(); __sisa(); return r; }
__KINI = new __DateAsli('2026-11-29T21:29:00.000Z').getTime();   // 30 Nov 2026 04:29 WIB
D.terapkanKeCache([jual('p29a', 'p29a', '2026-11-29', '10:00', 'Tunai', 'Angsa', 14, 200000), jual('p30a', 'p30a', '2026-11-30', '03:00', 'Tunai', 'Angsa', 20, 280000),
  { koleksi: 'persetujuan', data: { id: 'hl-uji2', tindakan: 'hitungLaci', status: 'menunggu', tanggal: '2026-11-29', jam: '21:00', tanggalTulis: '2026-11-29', hitung: 1000000, lembar: { 100000: 10 }, receh: 0, amankan: 0, kembalian: 192500, timbang: [], cekWadah: { dicek: 0, aktif: 0 }, mintaUid: 'u-tab', dari: 'Penjaga A', peran: 'ben', pada: '2026-11-29T14:00:00.000Z' } }]);
X.setel({ draf: null, keluarga: 'tutup', koreksi: false }); klik(X.a, 'tdHlPakai', { id: 'hl-uji2' }); ketik(X.a, 'tdTimbang', { merk: 'Angsa' }, '100'); var h8 = X.a.__html || ''; var d8 = X.s().draf || {};
ok('L7 hitungan tablet 29 Nov 21:00 dipakai 30 Nov 04:29, owner mengetik timbang Angsa: kartu "Lewat tengah malam — kapan beras ditimbang?" (Angsa 20 kg) di blok Timbang, dua pilihan, pita ditolak; tanpa kartu uang "kapan laci dihitung"; tombol TUTUP berkalimat',
  d8.dariHitung === 'hl-uji2' && d8.timbangSaat && d8.timbangSaat.Angsa === '2026-11-30 04:29' && /data-k="k5-hari-baru-kg"/.test(h8) && /Lewat tengah malam — kapan beras ditimbang\?/.test(h8) && /sebelum ditimbang: Angsa 20 kg\./.test(h8)
  && /data-p="sekarang" data-k="hbk-sekarang">Ditimbang SEKARANG</.test(h8) && /data-p="sebelum" data-k="hbk-sebelum">Ditimbang SEBELUM 00\.00</.test(h8) && /data-k="hbk-belum"/.test(h8)
  && !/data-k="k5-hari-baru"/.test(h8) && !/kapan laci dihitung/.test(h8) && /data-aksi="tdTutup">Tutup lewat tengah malam: beras terjual sesudah 00\.00 sebelum ditimbang \(Angsa 20 kg\) — pilih dulu: ditimbang SEKARANG atau SEBELUM 00\.00/.test(h8)
  && h8.indexOf('data-k="blok-timbang"') >= 0 && h8.indexOf('k5-hari-baru-kg') > h8.indexOf('data-k="blok-timbang"'), [d8.dariHitung, d8.timbangSaat, h8.slice(Math.max(0, h8.indexOf('k5-hari-baru-kg') - 100), h8.indexOf('k5-hari-baru-kg') + 1200)]);
klik(X.a, 'tdHariBaru', { p: 'sekarang' }); var h9 = X.a.__html || '';
ok('L7b ketuk "Ditimbang SEKARANG" → pilihan aktif, pita ditolak hilang, baris timbang "20 kg terjual sesudah 00.00 sudah dikurangkan"',
  X.s().draf.hariBaru === 'sekarang' && /seg aktif" data-aksi="tdHariBaru" data-p="sekarang" data-k="hbk-sekarang"/.test(h9) && !/data-k="hbk-belum"/.test(h9) && /20 kg terjual sesudah 00\.00 sudah dikurangkan/.test(h9),
  h9.slice(Math.max(0, h9.indexOf('k5-hari-baru-kg') - 600), h9.indexOf('k5-hari-baru-kg') + 1000));
ok('L tidak ada galat tertangkap', __galat.length === 0, __galat.slice(0, 3));
print('@@HASIL@@' + J(H));
"""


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


# ---------- asap data toko (cadangan lokal _privat/, tidak pernah di git): malam yang ditutup lewat 00.00 — berapa uang hari baru yang AKAN ditanyakan ----------
ASAP = r"""
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
var out = { malam: [], galat: [] };
(ambilTutupHari() || []).filter(function (t) { return t && t.tanggal >= WT_AWAL && /^\d\d:\d\d/.test(String(t.jam || '')) && Number(String(t.jam).slice(0, 2)) < 12; }).forEach(function (t) {
  try { var dt = t.dariTablet && typeof t.dariTablet === 'object' ? t.dariTablet : null; var tgl = dt ? String(dt.tglTulis || wtSaatTutup(t.tanggal, dt.jam).slice(0, 10)) : wtSaatTutup(t.tanggal, t.jam).slice(0, 10);
    var jam = dt ? String(dt.jam || '') : String(t.jam).slice(0, 5); var x = tdHariBaru(t.tanggal, tgl, jam);
    out.malam.push({ tanggal: t.tanggal, jam: t.jam, tablet: !!dt, cut: tgl + ' ' + jam, n: x.n, net: x.net, nTakBerjam: x.nTakBerjam, selisih: wtSelisihMalam(t), punyaJejak: 'hariBaru' in t }); }
  catch (e) { out.galat.push(t.tanggal + ': ' + e); } });
print(JSON.stringify(out));
"""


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


def baca_semua():
    return dict((b, open(os.path.join(AKAR, b), encoding='utf-8').read()) for b in list(dict.fromkeys(MODUL + STATIS + [TDL, WT, HLL])))


def rakit(t):
    isi = lambda m: t[m] if m in t else open(os.path.join(AKAR, m), encoding='utf-8').read()
    return '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(isi(m)) for m in bundel_baru.lengkapi(MODUL)])


def jalankan(t, skenario=SKENARIO, mentah=False):
    js = UB.JAM_TETAP + rakit(t) + '\nvar KOTAK = ' + json.dumps(kotak()) + ';\n' + skenario
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    keluar = (r.stdout or '').strip().split('\n')[-1] if r.stdout else ''
    if mentah: return keluar if r.returncode == 0 else 'GALAT ' + ((r.stderr or '') + (r.stdout or ''))[-1500:]
    if r.returncode != 0 or not keluar.startswith('['): return [{'nama': 'jsc jalan', 'ok': False, 'ket': ((r.stderr or '') + (r.stdout or ''))[-1500:]}]
    return json.loads(keluar)


def periksa_statis(t):
    c = []; ok = lambda n, x, k='': c.append({'nama': 'statis: ' + n, 'ok': bool(x), 'ket': k})
    U = t[UG]
    ok('Uang › Tutup hari: blok "Lewat tengah malam — kapan laci dihitung?" di bawah baris Dihitung (blok laci)', "<span class=\"n\" style=\"font-size: 18px;\" data-gulir=\"${H.hitung}\">${RP(H.hitung)}</span></div>${blokHariBaru(d, H)}" in U and 'Lewat tengah malam — kapan laci dihitung?' in U)
    ok('dua pilihan WAJIB: SEKARANG (termasuk Rp X dari n catatan sesudah 00.00) & SEBELUM 00.00, aksinya menyimpan pilihan di draf',
       'data-aksi="tdHariBaru" data-p="sekarang"' in U and 'data-aksi="tdHariBaru" data-p="sebelum"' in U and "'Dihitung SEKARANG' + (B.n ? (keluar ? ' — sesudah ' + RP(-B.net) + ' keluar (' + B.n + ' catatan sesudah 00.00)' : ' — termasuk ' + uang(B.net) + ' dari ' + B.n + ' catatan sesudah 00.00')" in U
       and "tdHariBaru: ({ p }) => ubahDraf(TD.tdPilihHariBaru(draf(), p, kini()))," in U)
    ok('daftar catatan hari baru (jam · jenis · rupiah) & pita "tutup ditolak sampai dipilih"', 'data-k="hb-${i}"' in U and '${x.jam} · ${x.nama}</span><span class="n">${rp(x.n)}</span>' in U and 'Pilih salah satu — tutup hari ditolak sampai dipilih.' in U)
    ok('hitungan tablet sesudah 00.00: pita otomatis tanpa pilihan', 'data-k="k5-hari-baru-tablet"' in U)
    ok('tutup ulang sesudah tutup lewat 00.00: pita otomatis tanpa pilihan (sanggahan K31)', 'data-k="k5-hari-baru-ulang"' in U and 'if (B.ulang) return h`' in U)
    ok('jam laci dihitung (laciSaat) dicatat di ketiga isian pecahan & receh', U.count("laciSaat: TD.tdSaat(kini())") == 3)
    ok('jam timbang (timbangSaat) dicatat saat kg diketik & tombol Cocok', U.count("j[el.dataset.merk] = TD.tdSaat(kini());") == 1 and U.count("j[merk] = TD.tdSaat(kini());") == 1 and U.count("timbangSaat: j") == 2)
    ok('tombol Cocok menandai timbangCocok, mengetik angka menghapus tandanya (sanggahan K31)', "c[merk] = true; ubahDraf({ timbang: t, timbangSaat: j, timbangCocok: c });" in U and "delete c[el.dataset.merk]; ubahDraf({ timbang: t, timbangSaat: j, timbangCocok: c });" in U)
    ok('baris timbang menyebut beras terjual sesudah 00.00 (dikurangkan / belum)', "' terjual sesudah 00.00 sudah dikurangkan'" in U and "' terjual sesudah 00.00 (belum dikurangkan)'" in U)
    ok('lembar tertutup: laci dihitung fisik + baris uang hari baru dipisah (tdBarisTertutup)', '${tdBarisTertutup(sudah, [[\'Laci dihitung\', RP(sudah.laci)]' in U and "'Uang hari baru dipisah (00.00–'" in U)
    ok('tinjauan K31–K34 (temuan 1): kartu beras lembar tablet "kapan beras ditimbang?" di blok Timbang; kartu uang "kapan laci dihitung" tidak tampil di lembar tablet tanpa uang hari baru',
       '${blokKgTablet(d, H)}<div class="ket" style="font-size: 11px;">${H.belumTimbang' in U and "if (!B || (H.tablet && !B.tablet)) return '';" in U and 'data-k="k5-hari-baru-kg"' in U)
    ok('panel tablet: beras terjual sesudah 00.00 disebut di timbang cepat', 'data-k="hl-tb-hari-baru"' in t[HLP] and 'terjual sesudah 00.00 (sudah keluar dari karung)' in t[HLP])
    ok('batal nota, karcis & Riwayat uang mengirim id catatan ke penyusun koreksi (uang hari baru dikenali)',
       "tglTulis: nota.tanggalTulis || undefined, ids, sumberJam: 'lama'" in t[BN] and "{ tanggal: p.tanggal, jam: p.jam, ids: [String(p.id)], sumberJam: 'lama', nama: 'karcis ini' }" in t[KC]
       and "ids: K.map((x) => x.data && x.data.id)" in t[RUL] and "ids: Array.isArray(kepala.ids) ? kepala.ids : undefined" in t[RUL])
    return c


def periksa(t, diam=False):
    c = jalankan(t) + jalankan_tampil(t) + periksa_statis(t)
    g = [x for x in c if not x['ok']]
    if not diam:
        for x in c: print(('✓ ' if x['ok'] else '✗ ') + x['nama'] + ('' if x['ok'] else ' → ' + str(x['ket'])[:900]))
        print('TUTUP LEWAT TENGAH MALAM (K31): %d lulus · %d gagal' % (len(c) - len(g), len(g)))
        h = asap(t)
        if h:
            ada = [m for m in h['malam'] if m['n']]
            print('ASAP DATA TOKO (%s): %d malam ditutup lewat 00.00 · %d akan ditanya / dipisah otomatis (uang hari baru sampai jam tutup/hitungan) · jejak hariBaru di dokumen lama: %d · galat: %s'
                  % (h['berkas'], len(h['malam']), len(ada), sum(1 for m in h['malam'] if m['punyaJejak']), h['galat'] or 'nihil'))
            for m in ada: print('   %s tutup %s%s → %d catatan · %+d (selisih malam itu tercatat %s)%s' % (m['tanggal'], m['jam'], ' (tablet ' + m['cut'] + ')' if m['tablet'] else '', m['n'], m['net'], m['selisih'], (' · %d tanpa jam' % m['nTakBerjam']) if m['nTakBerjam'] else ''))
            if h['galat']: g = g + [{'nama': 'asap data toko', 'ok': False, 'ket': h['galat']}]
    return g


def banding(rev):
    t = baca_semua(); lama = dict(t)
    for b in (TDL, WT, HLL, BN, KC, RUL):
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
        T = t[TDL]; W_ = t[WT]; L = t[HLL]; U = t[UG]; P = t[HLP]
        rusak = [
            ('pengurangan uang hari baru dimatikan (laci 24 Nov = hitungan)', TDL, T.replace("const laciBuku = hitungKini - (terapHB ? HB.net : 0);", "const laciBuku = hitungKini;")),
            ('id hariBaru diabaikan penyusun koreksi (batal nota hari baru menggeser hari berikutnya)', WT, W_.replace("const HB = U.laci ? wtHariBaruMemuat(K) : null;", "const HB = null;")),
            ('pertanyaan tidak wajib (Tutup tidak ditolak sebelum memilih)', TDL, T.replace("const tolakTutup = !beres('laci') ? 'Hitung uang di laci dulu — cuma itu yang tidak boleh dilewati' : tolakHariBaru;", "const tolakTutup = !beres('laci') ? 'Hitung uang di laci dulu — cuma itu yang tidak boleh dilewati' : '';")),
            ('langkah laci boleh ditandai sebelum memilih', TDL, T.replace("const tolakHBLaci = tolakUangHB && HB.n > 0 ? tolakUangHB : '';", "const tolakHBLaci = '';")),
            ('tutup ulang sesudah tutup lewat 00.00 ditanya lagi (pilihan SEBELUM membatalkan pemisahan)', TDL, T.replace("const hbUlang = hbBoleh && !hbTablet && !!R.sudah && ", "const hbUlang = false && !!R.sudah && ")),
            ('Uang: pita tutup ulang otomatis dicabut', UG, U.replace('if (B.ulang) return h`', 'if (false) return h`')),
            ('hitungan tablet sesudah 00.00 tidak otomatis', TDL, T.replace("const hbTablet = !!tablet && /^\\d{4}-\\d\\d-\\d\\d$/.test(String(D.hitungTgl || '')) && String(D.hitungTgl) > iso;", "const hbTablet = false;")),
            ('beras hari baru tidak dikurangkan dari pembanding timbang', TDL, T.replace(" : terapHB ? kgAda : 0;", " : 0;")),
            ('jam laci dihitung diabaikan (catatan sesudah dihitung ikut dikurangkan)', TDL, T.replace("TD_SAAT.test(String(D.laciSaat || '')) && String(D.laciSaat) <= saatTutup ? String(D.laciSaat) : saatTutup;", "saatTutup;")),
            ('jam timbang diabaikan (jual sesudah ditimbang ikut dikurangkan)', TDL, T.replace("const s = kir ? saatHitung : tdJamTimbang(merk) || saatTutup;", "const s = kir ? saatHitung : saatTutup;")),
            ('catatan sesudah jam hitung ikut uang hari baru', TDL, T.replace("const sampai = (t, j) => /^\\d\\d:\\d\\d$/.test(String(j || '').slice(0, 5)) && wtSaatCatatan(t, j) <= batas;", "const sampai = (t, j) => /^\\d\\d:\\d\\d$/.test(String(j || '').slice(0, 5));")),
            ('saran amankan dari laci buku, bukan uang fisik', TDL, T.replace("Math.max(0, hitungKini - sisihBaru - tinggal)", "Math.max(0, laciBuku - sisihBaru - tinggal)")),
            ('titik laci dari hitungan fisik (uang hari baru dobel besok)', TDL, T.replace("const laciAkhir = laciBuku - sisihBaru - amankanBaru;", "const laciAkhir = hitungKini - sisihBaru - amankanBaru;")),
            ('kasFisikLaci = hitungan fisik (selisih dokumen ≠ laci − seharusnya)', TDL, T.replace("kasFisikLaci: H.laciBuku,", "kasFisikLaci: H.hitungKini,")),
            ('dokumen tanpa jejak hariBaru', TDL, T.replace("if (H.hariBaru) { const B = H.hariBaru; dokTutup.hariBaru", "if (false) { const B = H.hariBaru; dokTutup.hariBaru")),
            ('rekap WA tanpa baris uang hari baru', TDL, T.replace("...(tdHbDipisah(H) ? [[H.hariBaru.net < 0 ?", "...(false ? [[H.hariBaru.net < 0 ?")),
            ('uang hari baru minus: tombol TUTUP "−Rp… sudah di laci" (kalimat lama)', TDL, T.replace("sudah ' + (HB.net < 0 ? 'keluar dari laci' : 'di laci')", "sudah di laci'")),
            ('Uang: uang hari baru minus berkalimat "malam LEBIH dan besok KURANG" (salah arah)', UG, U.replace("(keluar ? ' Kalau laci dihitung sesudah uangnya keluar,", "(false ? ' Kalau laci dihitung sesudah uangnya keluar,")),
            ('rekap dari dokumen: laci dihitung tanpa uang hari baru', TDL, T.replace("const hitungKini = laciBuku + (hariBaru ? hariBaru.net : 0);", "const hitungKini = laciBuku;")),
            # sanggahan K31 (keputusan owner): malam yang memisahkan uang hari baru TIDAK ditulis saat catatannya dibatalkan / dipulihkan; hari catatan itu dicari biasa
            ('koreksi uang hari baru menulis malam itu (rancangan K31 lama: selisih malam itu dibetulkan)', WT, W_.replace("out.hariBaru = { tanggal: HB.tanggal, jam: HB.jam };", "out.hariBaru = { tanggal: HB.tanggal, jam: HB.jam }; ubahEntri(HB, (x) => { angka(x, 'selisih', -U.laci); angka(x, 'selisihLaci', -U.laci); angka(x, 'kasFisikLaci', -U.laci); angka(x, 'kasAwalBesokLaci', -U.laci); });")),
            ('catatan uang hari baru: hari catatan itu tidak dicari (tutup berikutnya tidak digeser)', WT, W_.replace("  if (U.laci) {\n    const M = wtPenutupanMemuat(K);", "  if (U.laci && !HB) {\n    const M = wtPenutupanMemuat(K);")),
            ('batal nota tanpa id baris (uang hari baru tidak dikenali)', BN, t[BN].replace("tglTulis: nota.tanggalTulis || undefined, ids, sumberJam: 'lama'", "tglTulis: nota.tanggalTulis || undefined, sumberJam: 'lama'")),
            ('karcis tanpa id', KC, t[KC].replace("ids: [String(p.id)], sumberJam: 'lama', nama: 'karcis ini'", "sumberJam: 'lama', nama: 'karcis ini'")),
            ('tablet: beras terjual sesudah 00.00 tidak disebut', HLL, L.replace("hariBaru: kgHb[m.merk] || 0, fisik,", "hariBaru: 0, fisik,")),
            ('Uang: pilihan dicabut dari blok laci', UG, U.replace("${RP(H.hitung)}</span></div>${blokHariBaru(d, H)}", "${RP(H.hitung)}</span></div>")),
            ('Uang: jam laci dihitung tidak dicatat saat pecahan diketik', UG, U.replace("ubahDraf({ lembar: l, laciSaat: TD.tdSaat(kini()) }); },\n    tdPecahanKetik", "ubahDraf({ lembar: l }); },\n    tdPecahanKetik")),
            ('panel tablet tanpa beras hari baru', HLP, P.replace('data-k="hl-tb-hari-baru"', 'data-k="hl-tb-x"')),
            ('Uang: ketuk pilihan tidak tersimpan di draf', UG, U.replace("tdHariBaru: ({ p }) => ubahDraf(TD.tdPilihHariBaru(draf(), p, kini())),", "tdHariBaru: ({ p }) => ubahDraf({}),")),
            ('Cocok = angka beku (pilihan tidak menggeser angka Cocok → penyesuaian stok palsu)', TDL, T.replace("if (ubah) patch.timbang = t; return patch;", "return patch;")),
            ('Uang: ketuk pilihan tanpa menggeser angka Cocok', UG, U.replace("tdHariBaru: ({ p }) => ubahDraf(TD.tdPilihHariBaru(draf(), p, kini())),", "tdHariBaru: ({ p }) => ubahDraf({ hariBaru: p }),")),
            ('Uang: Cocok tanpa tanda', UG, U.replace("c[merk] = true; ubahDraf({ timbang: t, timbangSaat: j, timbangCocok: c });", "ubahDraf({ timbang: t, timbangSaat: j, timbangCocok: c });")),
            ('Uang: lembar tertutup tanpa baris uang hari baru', UG, U.replace("const B = sudah.hariBaru; if (!B ||", "const B = null; if (!B ||")),
            # tinjauan K31–K34 (temuan 1, 2, 3)
            ('temuan 1: jam timbang owner diabaikan di lembar tablet (angka owner dianggap kiriman tablet)', TDL, T.replace("const kgKiriman = (merk) => !!tablet && !tdJamTimbang(merk) && !ugKosong((D.timbang || {})[merk]);", "const kgKiriman = (merk) => !!tablet;")),
            ('temuan 1: beras timbang owner di lembar tablet dikurangkan otomatis tanpa ditanya', TDL, T.replace("(pilihKg === 'sekarang' ? kgAda : 0)", "kgAda")),
            ('temuan 1: pertanyaan beras lembar tablet tidak menahan Tutup', TDL, T.replace("const tolakHariBaru = tolakUangHB || tolakKgHB;", "const tolakHariBaru = tolakUangHB;")),
            ('temuan 1: pertanyaan beras lembar tablet menahan langkah laci', TDL, T.replace("const tolakHBLaci = tolakUangHB && HB.n > 0 ? tolakUangHB : '';", "const tolakHBLaci = tolakHariBaru;")),
            ('temuan 1: tutup ulang lembar tablet ditanya lagi', TDL, T.replace("const kgUlang = kgOwnerTablet && !!R.sudah && ", "const kgUlang = false && !!R.sudah && ")),
            ('temuan 1: dokumen tanpa jejak kgPilih / kgOwner', TDL, T.replace("B.kgOwner ? { kgPilih: B.kgPilih,", "false ? { kgPilih: B.kgPilih,")),
            ('temuan 1: Pakai hitungan tidak mengosongkan jam timbang owner', HLL, L.replace("sesudahKeluar: null,\n    timbangCocok: null, timbangSaat: null, hariBaru: null },\n    kabar:", "sesudahKeluar: null,\n    timbangCocok: null, hariBaru: null },\n    kabar:")),
            ('temuan 1: Pakai hitungan membawa pilihan SEKARANG lembar owner', HLL, L.replace("sesudahKeluar: null,\n    timbangCocok: null, timbangSaat: null, hariBaru: null },\n    kabar:", "sesudahKeluar: null,\n    timbangCocok: null, timbangSaat: null },\n    kabar:")),
            ('temuan 2: Lepas tidak mengosongkan tanda Cocok & jam timbang', HLL, L.replace("    timbangCocok: null, timbangSaat: null, hariBaru: null };\n}", "    hariBaru: null };\n}")),
            ('temuan 2: Lepas membawa pilihan SEKARANG / SEBELUM', HLL, L.replace("    timbangCocok: null, timbangSaat: null, hariBaru: null };\n}", "    timbangCocok: null, timbangSaat: null };\n}")),
            ('temuan 2: pilihan mengisi lagi timbang yang kosong (tanda Cocok tanpa angka)', TDL, T.replace(" || ugKosong(t[m.merk])) return;", ") return;")),
            ('temuan 3: kunci uang hari baru = id dokumen (tagihan / gaji ber-id 0 semenit tergabung)', TDL, T.replace("const sid = idGerak(r); const kunci = nota[sid]", "const sid = r.id === undefined || r.id === null ? '' : String(r.id); const kunci = nota[sid]")),
            ('Uang: kartu beras lembar tablet dicabut dari blok Timbang', UG, U.replace('${blokKgTablet(d, H)}<div class="ket"', '<div class="ket"')),
            ('Uang: kartu uang "kapan laci dihitung" tampil di lembar tablet sebelum 00.00', UG, U.replace("if (!B || (H.tablet && !B.tablet)) return '';", "if (!B) return '';")),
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
