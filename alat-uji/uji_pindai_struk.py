#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_pindai_struk.py — QR SATU PINTU bagian B (owner 26 Nov 2026): struk di-scan di tablet → keadaan nota MENURUT DATA TOKO (pindai-logika.js). KOTAK PASIR
(nama & angka CONTOH, bukan angka toko), jsc saja, TANPA peramban. Jam dikunci Sabtu 28 Nov 2026 10:00 WIB.
  KN keadaan: berlaku / dibatalkan / dikoreksi, tanggal & umur, total yang tercatat, retur yang sudah terjadi (notaAsalId), lunas saat beli.
  BN bon: sisa nota ini = pembagian buku bon (pnNota, menutup ke mesin) · faktur = sisa fakturnya · nota yang sudah tertutup · tanpa nama = tidak ada bon;
     isian bayar: orang, faktur terpilih, nominal HANYA bila jelas (faktur, atau bon eceran yang memang tertua — bayar bon menutup yang tertua dulu).
  SJ surat jalan: keadaan antar & uang bayar di tempat yang belum pulang. PRM-3: gagal antar tidak pernah "uang belum pulang" (pengantar tidak membawa
     uang) — merah selama notanya belum dibatalkan / diretur; sesudah semua barangnya diretur tidak merah, sisa ongkir disebut sebagai bon nota.
  AB titipan (PRM-4): titipan yang habis karena barangnya diretur disebut "habis — diambil / dikembalikan lewat retur", bukan "sudah diambil semua".
  ST setelan struk: nomor WhatsApp toko dibakukan (0858… → 62…), salah ketik ditolak, kosong = QR lama.

    python3 alat-uji/uji_pindai_struk.py            → N lulus · 0 gagal
    python3 alat-uji/uji_pindai_struk.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_faktur  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
PD = 'baru/js/layar/pindai-logika.js'; STL = 'baru/js/layar/struk-logika.js'
RW = 'baru/js/layar/riwayat-logika.js'   # paket QR kedua: retur sekali scan memakai rwNotaLengkap
MODUL = bundel_baru.lengkapi([m for m in uji_faktur.MODUL if m != RW] + [RW, PD])
SUMBER = {'pages': '.github/workflows/pages.yml', 'baca': 'baru/BACA-DULU.md', 'rules': 'firestore.rules'}
JAM = "var __KINI = new Date('2026-11-28T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"


def jual(i, tgl, cara, nama, trx, n, **x):
    d = {'id': i, 'tanggal': tgl, 'jam': '09:00', 'caraBayar': cara, 'namaPelanggan': nama, 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 10, 'hargaTotal': n,
         'hppTotalSaatJual': round(n * 0.9), 'trxId': trx}
    d.update(x); return d


KOTAK = {
    'penjualan': [
        jual(102, '2026-10-20', 'Kredit', 'Bu Sari', 'a1', 200000), jual(103, '2026-10-20', 'Kredit', 'Bu Sari', 'a1', 100000),
        jual(104, '2026-11-10', 'Kredit', 'Bu Sari', 'a2', 200000), jual(105, '2026-11-20', 'Kredit', 'Bu Sari', 'a3', 150000),
        jual(106, '2026-11-25', 'Tunai', 'Pak Budi', 't1', 90000),
        jual(107, '2026-11-26', 'Tunai', 'Pak Budi', 'x1', 45000, dibatalkan=True, dibatalkanPada='2026-11-26T03:00:00.000Z'),
        jual(108, '2026-11-26', 'Kredit', 'Bu Sari', 'x2', 70000, dibatalkan=True, dibatalkanPada='2026-11-26T04:00:00.000Z'),
        jual(109, '2026-11-27', 'Kredit', 'Warung Contoh', 'f1', 500000, noFaktur='F26-TES-0001', jatuhTempo='2026-12-27', tempoHari=30),
        jual(110, '2026-08-15', 'Tunai', 'Warung Contoh', 'f0', 500000), jual(111, '2026-10-15', 'Tunai', 'Warung Contoh', 'f9', 500000),
        jual(112, '2026-11-27', 'Kredit', 'Pak Budi', 'd1', 120000, noSJ='SJ26-AB-0001', bayarDiTempat=True),
        jual(113, '2026-11-28', 'Kredit', '', 'k1', 30000),
        # JLC-1 · nota SEBAGIAN: (sb1) satu baris karung dikoreksi — uang diterima menempel di baris itu — satu masih berlaku; (sb2) nota bon bernama, satu baris
        # dibatalkan; (sb3) pengganti koreksi lama di nota YANG SAMA (baris lama dikoreksiOleh → baris pengganti bertrxId sama)
        jual(120, '2026-11-27', 'Tunai', 'Pembeli Contoh', 'sb1', 100000, uangDiterima=100000, kembalian=0, dikoreksiOleh='9120'),
        jual(121, '2026-11-27', 'Tunai', 'Pembeli Contoh', 'sb1', 100000),
        jual(122, '2026-11-27', 'Kredit', 'Pak Contoh', 'sb2', 40000, dibatalkan=True, dibatalkanPada='2026-11-27T04:00:00.000Z'),
        jual(123, '2026-11-27', 'Kredit', 'Pak Contoh', 'sb2', 60000),
        jual(124, '2026-11-27', 'Tunai', '', 'sb3', 100000, dikoreksiOleh='125'),
        jual(125, '2026-11-27', 'Tunai', '', 'sb3', 120000, koreksiDari='124'),
        # JLC-1 betulkan · uang nota sebagian dibayar atas total SAAT BELI: (sb4) satu baris dibatalkan, uang diterima & kembalian menempel di baris yang hidup
        # (uang − kembali = total saat beli ≠ TOTAL); (sb5) pengganti koreksi di nota yang sama mengubah nominal, uang tersalin ke penggantinya
        jual(126, '2026-11-27', 'Tunai', '', 'sb4', 150000, uangDiterima=300000, kembalian=50000),
        jual(127, '2026-11-27', 'Tunai', '', 'sb4', 100000, dibatalkan=True, dibatalkanPada='2026-11-27T05:00:00.000Z'),
        jual(128, '2026-11-27', 'Tunai', '', 'sb5', 100000, uangDiterima=100000, kembalian=0, dikoreksiOleh='129'),
        jual(129, '2026-11-27', 'Tunai', '', 'sb5', 90000, uangDiterima=100000, kembalian=0, koreksiDari='128'),
        # PRM-4: nota "diambil nanti" yang barangnya diretur semua sebelum diambil
        jual(114, '2026-11-27', 'Tunai', 'Pembeli Contoh', 'tt', 1400000, totalKg=100, jumlahKarung=2, beratKarungAcuan=50),
        # PRM-3: bayar di tempat 1 karung + ongkir, GAGAL antar (barangnya kembali ke toko)
        jual(115, '2026-11-27', 'Kredit', 'Pembeli Antar', 'd9', 700000, totalKg=50, jumlahKarung=1, beratKarungAcuan=50, ongkirAntar=10000, noSJ='SJ26-AB-0009', bayarDiTempat=True),
    ],
    'piutangMutasi': [
        {'id': 201, 'tanggal': '2026-11-12', 'jam': '10:00', 'tipe': 'bayar', 'namaPelanggan': 'Bu Sari', 'nominal': 350000, 'caraBayar': 'Tunai'},
    ],
    'retur': [{'id': 301, 'tanggal': '2026-11-26', 'jam': '11:00', 'notaAsalId': '106', 'namaPelanggan': 'Pak Budi', 'nominalRefund': 9000}],
    'suratJalan': [{'id': 'sj1', 'noSJ': 'SJ26-AB-0001', 'trxIdJual': 'd1', 'namaPelanggan': 'Pak Budi', 'tanggal': '2026-11-27', 'jam': '09:00', 'status': 'diterima',
                    'bayarDiTempat': True, 'tagihRp': 120000, 'isi': [], 'riwayatStatus': [{'status': 'berangkat'}, {'status': 'diterima'}]},
                   {'id': 'sj9', 'noSJ': 'SJ26-AB-0009', 'trxIdJual': 'd9', 'namaPelanggan': 'Pembeli Antar', 'tanggal': '2026-11-27', 'jam': '09:00', 'status': 'gagal',
                    'alasanGagal': 'toko tutup', 'bayarDiTempat': True, 'tagihRp': 700000, 'isi': [], 'riwayatStatus': [{'status': 'berangkat'}, {'status': 'gagal'}]}],
    'pelangganCatatan': [{'id': 'bu sari', 'nama': 'Bu Sari', 'catatan': 'warung gang masjid'}, {'id': 'pak budi', 'nama': 'Pak Budi', 'catatan': 'tukang'},
                         {'id': 'warung contoh', 'nama': 'Warung Contoh', 'catatan': 'usaha'}],
    'aturanToko': [],
}

SKENARIO = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
var J = function (x) { return JSON.stringify(x); };
var KINI = new Date('2026-11-28T10:00:00+07:00'); var nId = 900000;
var W = { tanggal: '2026-11-28', jam: '10:00', kini: '2026-11-28T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var K0 = JSON.parse(J(KOTAK)); Object.keys(K0).forEach(function (n) { pasok(n, K0[n]); }); setelSumber('cadangan', 'kotak pasir');
var K = function (trx) { return spKeadaanNota(notaDari({ trxId: trx }), KINI); };
var ada = function (k, re) { return k && k.baris.some(function (t) { return re.test(t); }); };

// ==================== KN · KEADAAN ====================
ok('KN: umur nota dalam kata', spUmurKata('2026-11-28', '2026-11-28') === 'hari ini' && spUmurKata('2026-11-27', '2026-11-28') === 'kemarin' && spUmurKata('2026-11-10', '2026-11-28') === '18 hari lalu' && spUmurKata('', '2026-11-28') === '');
var T1 = K('t1');
ok('KN: nota tunai berlaku = ASLI & masih berlaku, dibeli + umur + nama, total menurut data', T1 && T1.status === 'berlaku' && !T1.awas && /NOTA ASLI/.test(T1.judul) && ada(T1, /^Dibeli .*09:00 \(3 hari lalu\) · Pak Budi$/) && ada(T1, /Total menurut data toko Rp ?90\.000/), J(T1));
ok('KN: lunas saat beli disebut; tidak ada isian bayar', ada(T1, /^Dibayar Tunai saat beli$/) && T1.bayar === null && T1.bon === null, J(T1));
ok('KN: retur yang sudah terjadi dari nota ini disebut (1 kali, tanggalnya)', T1.retur === 1 && ada(T1, /Sudah 1 kali retur dari nota ini · terakhir .*26/), J(T1.baris));
var X1 = K('x1');
ok('KN: nota DIBATALKAN = awas, tidak berlaku, kertasnya tidak bisa dipakai; tanpa isian bayar', X1 && X1.status === 'batal' && X1.awas && /DIBATALKAN/.test(X1.judul) && ada(X1, /tidak bisa dipakai untuk retur atau tagihan/) && X1.bayar === null, J(X1));
ok('KN: retur nota lain tidak ikut terhitung', X1.retur === 0 && K('a2').retur === 0);
var X2 = K('x2');
ok('KN: nota BON yang dibatalkan tidak menawarkan bayar walau orangnya masih punya bon (bonnya sudah dicabut pembatalan)', X2 && X2.status === 'batal' && X2.bayar === null && X2.bon === null && !ada(X2, /^Bon nota ini/), J(X2));
ok('KN: tanpa nota → null', spKeadaanNota(null, KINI) === null);

// ==================== BN · BON ====================
var A2 = K('a2'), A3 = K('a3'), A1 = K('a1');
ok('BN: Bu Sari bayar 350.000 menutup nota 20 Okt + 50.000 nota 10 Nov → nota 10 Nov sisa 150.000, semua bon 300.000', A2.bon && A2.bon.sisaNota === 150000 && A2.bon.sisaOrang === 300000 && ada(A2, /^Bon nota ini: sisa Rp ?150\.000 · LEWAT jatuh tempo 4 hari · semua bon Bu Sari Rp ?300\.000$/), J(A2));
ok('BN: lewat jatuh tempo = awas', A2.awas === true && A3.awas === false, J([A2.awas, A3.awas]));
ok('BN: nota TERTUA → isian bayar terisi sisa nota itu (bayar menutup yang tertua dulu)', A2.bon.tertua && A2.bayar && A2.bayar.orang === 'bu sari' && A2.bayar.nominal === '150000' && J(A2.bayar.faktur) === '[]' && /^Scan struk nota No\. /.test(A2.bayar.catatan), J(A2.bayar));
ok('BN: nota BUKAN tertua → nominal kosong + kalimat sebabnya', !A3.bon.tertua && A3.bayar && A3.bayar.nominal === '' && ada(A3, /menutup nota TERTUA dulu/), J(A3));
ok('BN: nota yang sudah tertutup disebut tertutup (bukan "lunas dibayar"), bon lain orangnya disebut, tetap bisa bayar bon lain', A1.bon.sisaNota === 0 && ada(A1, /^Bon nota ini sudah tertutup · Bu Sari masih punya bon lain Rp ?300\.000$/) && A1.bayar && A1.bayar.nominal === '', J(A1));
var F1 = K('f1');
ok('BN: faktur → sisa FAKTURNYA, faktur terpilih, nominal = sisa faktur', F1.bon.faktur === 'F26-TES-0001' && ada(F1, /^Faktur F26-TES-0001: sisa Rp ?500\.000/) && J(F1.bayar.faktur) === '["F26-TES-0001"]' && F1.bayar.nominal === '500000' && F1.bayar.orang === 'warung contoh', J(F1));
var Kt = K('k1');
ok('BN: nota bon tanpa nama pembeli → tidak ada bon yang bisa dibayar dari sini', ada(Kt, /tanpa nama pembeli/) && Kt.bayar === null, J(Kt));
// pembayaran baru masuk → keadaan dihitung ulang (ingatan per versi data)
terapkanKeCache([{ koleksi: 'piutangMutasi', data: { id: 202, tanggal: '2026-11-28', jam: '09:30', tipe: 'bayar', namaPelanggan: 'Bu Sari', nominal: 150000, caraBayar: 'Tunai' } }]);
var A2b = K('a2'), A3b = K('a3');
ok('BN: sesudah pembayaran 150.000 nota 10 Nov tertutup, nota 20 Nov jadi yang tertua (nominal terisi)', A2b.bon.sisaNota === 0 && A3b.bon.tertua && A3b.bayar.nominal === '150000', J([A2b.bon, A3b.bayar]));

// ==================== RT · RETUR SEKALI SCAN (paket QR kedua) ====================
ok('RT: baris karung nota tunai berlaku ikut daftar retur pita (bisa / sebabnya) dengan id baris aslinya', T1.barisRetur.length === 1 && T1.barisRetur[0].id === '106' && /karung 50 kg/.test(T1.barisRetur[0].teks) && (T1.barisRetur[0].bisa || T1.barisRetur[0].sebab !== ''), J(T1.barisRetur));
ok('RT: baris yang TIDAK bisa diretur tetap disebut beserta sebabnya (nota bon tanpa nama)', Kt.barisRetur.length === 1 && Kt.barisRetur[0].bisa === false && /tanpa nama pembeli/.test(Kt.barisRetur[0].sebab), J(Kt.barisRetur));
ok('RT: nota dibatalkan tidak menawarkan retur', X1.barisRetur.length === 0 && X2.barisRetur.length === 0, J([X1.barisRetur, X2.barisRetur]));
ok('RT: daftar retur = penyusun Riwayat yang sama (rwNotaLengkap), bukan hitungan baru', (function () { var L = rwNotaLengkap(rwKunci(notaDari({ trxId: 't1' }).baris[0])); var b = L.baris[0]; return T1.barisRetur[0].bisa === !!b.bisaRetur && T1.barisRetur[0].sebab === (b.bisaRetur ? '' : String(b.sebabRetur || '')); })());

// ==================== SJ · SURAT JALAN ====================
var D1 = K('d1');
ok('SJ: nota diantar menyebut surat jalan, keadaannya, dan uang bayar di tempat yang belum pulang (awas)', ada(D1, /^Diantar · surat jalan SJ26-AB-0001 · diterima · uang bayar di tempat belum pulang Rp ?120\.000$/) && D1.awas, J(D1));
// PRM-3: gagal antar = barangnya kembali, pengantar TIDAK membawa uang — tidak pernah "uang bayar di tempat belum pulang"
var G0 = K('d9');
ok('SJ (PRM-3): gagal antar belum dibereskan → merah "barangnya kembali, notanya belum dibatalkan / diretur", BUKAN "uang bayar di tempat belum pulang"',
  ada(G0, /^Diantar · surat jalan SJ26-AB-0009 · gagal antar · barangnya kembali, notanya belum dibatalkan \/ diretur$/) && !ada(G0, /belum pulang/) && G0.awas, J(G0.baris));
var RG = susunRetur(Object.assign(returAwal(), { rtNotaId: '115', ketik: '50', rtAlasan: 'gagal antar', rtKondisi: 'utuh', rtPenyelesaian: 'refund' }), W); if (RG.dokumen) terapkanKeCache(RG.dokumen);
var G1 = K('d9'), KG1 = ajKeadaan(ajUntukNota('d9')[0], '2026-11-28');
ok('SJ (PRM-3): semua barangnya diretur → beres; sisa ongkir 10.000 tinggal bon biasa — scan TIDAK merah, tidak "belum pulang" atas nama pengantar, bon nota menyebut sisanya',
  !RG.tolak && !KG1.gagalBelumBeres && KG1.sisaTagih === 10000 && !G1.awas && ada(G1, /^Diantar · surat jalan SJ26-AB-0009 · gagal antar$/) && !ada(G1, /belum pulang|belum dibatalkan/) && ada(G1, /^Bon nota ini: sisa Rp ?10\.000/),
  J([RG.tolak, KG1.gagalBelumBeres, KG1.sisaTagih, G1.awas, G1.baris]));

// ==================== AB · TITIPAN YANG DIRETUR (PRM-4) ====================
var dTT = abSusunTitip('tt', 'Pembeli Contoh', abIsiTitip(ambilPenjualanSemua().filter(function (p) { return String(p.trxId) === 'tt'; })), W); terapkanKeCache([dTT]);
var TT0 = K('tt');
ok('AB: scan struk titipan yang belum diambil → DITITIP + sisanya, tombol serahkan', ada(TT0, /^DITITIP — belum diambil: Angsa karung 50 kg 2 karung$/) && TT0.titip && TT0.titip.trxId === 'tt', J(TT0.baris));
var RTT = susunRetur(Object.assign(returAwal(), { rtNotaId: '114', ketik: '100', rtAlasan: 'batal beli', rtKondisi: 'utuh', rtPenyelesaian: 'refund' }), W); if (RTT.dokumen) terapkanKeCache(RTT.dokumen);
var TT1 = K('tt'), KT1 = abKeadaan('tt');
ok('AB (PRM-4): titip 2 karung, belum ada yang diambil, keduanya DIRETUR → scan menyebut habis lewat retur (bukan "sudah diambil semua"), tanpa tombol serahkan',
  !RTT.tolak && KT1.habis && KT1.diretur === 2 && KT1.isi[0].diambil === 0 && ada(TT1, /^Barang titipan sudah habis — diambil \/ dikembalikan lewat retur$/) && !ada(TT1, /sudah diambil semua/) && TT1.titip === null,
  J([RTT.tolak, KT1, TT1.baris]));

// ==================== SB · NOTA SEBAGIAN (JLC-1) ====================
var barang = function (st) { return st.kertas.filter(function (t) { return /^Angsa karung 50 kg/.test(t); }).length; };
var N1 = notaDari({ trxId: 'sb1' }), S1s = susunStruk(N1, stAtur(), { kini: '2026-11-28' }), R1 = rwNotaLengkap(rwKunci(N1.baris[0])), P1 = K('sb1');
ok('SB: nota sebagian (1 baris dikoreksi): total = baris yang hidup = total Riwayat; totalAsli = semua baris; berlaku tetap false (batal nota / ganti pembeli tetap menolak); kunci nota tetap',
  N1.sebagian === true && N1.berlaku === false && N1.total === 100000 && N1.totalAsli === 200000 && N1.nMati === 1 && N1.baris.length === 2 && N1.barisHidup.length === 1 && N1.trxId === 'sb1' && String(N1.id) === '120'
  && R1.status === 'sebagian' && R1.total === N1.total, J([N1.total, N1.totalAsli, N1.nMati, R1.status, R1.total]));
ok('SB: struk nota sebagian: TOTAL Rp100.000 (bukan 200.000), uang diterima Rp100.000, satu baris barang, "(1 baris sudah dikoreksi — tidak dihitung)", tanpa "(catatan ini sudah …)"',
  /TOTAL\s+Rp100\.000/.test(S1s.teks) && /Uang diterima\s+Rp100\.000/.test(S1s.teks) && barang(S1s) === 1 && S1s.kertas.indexOf('(1 baris sudah dikoreksi — tidak dihitung)') >= 0 && !/catatan ini sudah/.test(S1s.teks) && S1s.total === 100000, S1s.teks);
ok('SB: pita scan nota sebagian: status sebagian (awas), judul NOTA ASLI · sebagian, total data toko 100.000, baris yang mati disebut; retur ditawarkan untuk baris yang HIDUP saja',
  P1.status === 'sebagian' && P1.awas && /^NOTA ASLI — sebagian barisnya sudah dikoreksi/.test(P1.judul) && ada(P1, /^Total menurut data toko Rp ?100\.000/) && ada(P1, /^1 baris di nota ini sudah dikoreksi — tidak dihitung/)
  && !ada(P1, /tidak bisa dipakai untuk retur atau tagihan/) && P1.barisRetur.length === 1 && P1.barisRetur[0].id === '121', J(P1));
var N2 = notaDari({ trxId: 'sb2' }), S2s = susunStruk(N2, stAtur(), { kini: '2026-11-28' }), P2 = K('sb2');
ok('SB: nota BON sebagian (1 baris dibatalkan): struk TOTAL Rp60.000 + "(1 baris sudah dibatalkan — tidak dihitung)"; pita menawarkan bayar bon nota ini (sisa 60.000, tertua) & retur baris hidup saja',
  N2.total === 60000 && /TOTAL\s+Rp60\.000/.test(S2s.teks) && S2s.kertas.indexOf('(1 baris sudah dibatalkan — tidak dihitung)') >= 0 && P2.status === 'sebagian' && /sudah dibatalkan/.test(P2.judul)
  && P2.bon && P2.bon.sisaNota === 60000 && P2.bayar && P2.bayar.orang === 'pak contoh' && P2.bayar.nominal === '60000' && P2.barisRetur.length === 1 && P2.barisRetur[0].id === '123', J([S2s.teks, P2]));
var N3 = notaDari({ trxId: 'sb3' }), S3s = susunStruk(N3, stAtur(), { kini: '2026-11-28' });
ok('SB: pengganti koreksi di nota YANG SAMA: TOTAL = baris pengganti saja (Rp120.000, bukan lama + pengganti Rp220.000), rincian satu baris',
  N3.total === 120000 && N3.totalAsli === 220000 && /TOTAL\s+Rp120\.000/.test(S3s.teks) && barang(S3s) === 1 && !/Rp220\.000/.test(S3s.teks), S3s.teks);
ok('SB: nota yang SELURUHNYA dibatalkan tetap "(catatan ini sudah dibatalkan)", total semua barisnya, pita batal (bukan sebagian)', (function () { var x = notaDari({ trxId: 'x1' }); var st = susunStruk(x, stAtur(), {});
  return !x.sebagian && x.nMati === 0 && x.total === 45000 && /catatan ini sudah dibatalkan/.test(st.teks) && !/tidak dihitung/.test(st.teks) && K('x1').status === 'batal'; })());
// JLC-1 betulkan: uang diterima & kembalian nota sebagian dibayar atas total SAAT BELI — struk menyebut total itu supaya angkanya tetap menutup
var rpDi = function (st, label) { var t = st.kertas.filter(function (x) { return x.indexOf(label) === 0; })[0]; var m = t ? /Rp([\d.]+)\s*$/.exec(t) : null; return m ? Number(m[1].replace(/\./g, '')) : null; };
var iDi = function (st, label) { for (var i = 0; i < st.kertas.length; i++) if (st.kertas[i].indexOf(label) === 0) return i; return -1; };
var N4 = notaDari({ trxId: 'sb4' }), S4s = susunStruk(N4, stAtur(), { kini: '2026-11-28' });
ok('SB: nota sebagian, uang diterima di baris yang hidup: TOTAL Rp150.000 tetap, "Total saat beli Rp250.000" tepat di atas Uang diterima Rp300.000 · Kembali Rp50.000 — uang diterima − kembali = total saat beli (struk menutup)',
  N4.sebagian && N4.total === 150000 && N4.totalSaatBeli === 250000 && /TOTAL\s+Rp150\.000/.test(S4s.teks) && rpDi(S4s, 'Total saat beli') === 250000 && rpDi(S4s, 'Uang diterima') === 300000 && rpDi(S4s, 'Kembali') === 50000
  && rpDi(S4s, 'Uang diterima') - rpDi(S4s, 'Kembali') === rpDi(S4s, 'Total saat beli') && iDi(S4s, 'Total saat beli') + 1 === iDi(S4s, 'Uang diterima') && iDi(S4s, 'Uang diterima') + 1 === iDi(S4s, 'Kembali')
  && S4s.kertas.indexOf('(1 baris sudah dibatalkan — tidak dihitung)') >= 0 && /Total saat beli\s+Rp250\.000/.test(S4s.wa), S4s.teks);
var N5 = notaDari({ trxId: 'sb5' }), S5s = susunStruk(N5, stAtur(), { kini: '2026-11-28' });
ok('SB: pengganti koreksi di nota yang sama mengubah nominal: total saat beli = baris yang lahir saat beli (Rp100.000), bukan lama + pengganti (Rp190.000); TOTAL Rp90.000',
  N5.total === 90000 && N5.totalAsli === 190000 && N5.totalSaatBeli === 100000 && /TOTAL\s+Rp90\.000/.test(S5s.teks) && rpDi(S5s, 'Total saat beli') === 100000 && rpDi(S5s, 'Uang diterima') === 100000 && !/Rp190\.000/.test(S5s.teks), S5s.teks);
ok('SB: "Total saat beli" TIDAK tercetak bila uang diterima − kembali sudah sama dengan TOTAL (nota sebagian sb1) atau nota seluruhnya berlaku (t1)',
  !/Total saat beli/.test(S1s.teks) && !/Total saat beli/.test(susunStruk(notaDari({ trxId: 't1' }), stAtur(), {}).teks) && !/Total saat beli/.test(S3s.teks), S1s.teks);

// ==================== ST · SETELAN STRUK ====================
var S1 = susunAturStruk({ kop: { nama: 'Toko Contoh', wa: '0812 0000 1111' }, kertas: 80, oto: { cetak: 'tidak', wa: 'tidak' } }, W);
ok('ST: nomor WA toko disimpan dalam bentuk wa.me', S1.dokumen && S1.dokumen[0].data.kop.wa === '6281200001111', J(S1));
ok('ST: nomor WA salah ketik DITOLAK dengan kalimat (tidak disimpan diam-diam)', /Nomor WhatsApp toko "abc" tidak dikenali/.test(String(susunAturStruk({ kop: { nama: 'Toko Contoh', wa: 'abc' }, kertas: 80, oto: { cetak: 'tidak', wa: 'tidak' } }, W).tolak)));
ok('ST: nomor WA kosong boleh (QR lama)', susunAturStruk({ kop: { nama: 'Toko Contoh', wa: '' }, kertas: 80, oto: { cetak: 'tidak', wa: 'tidak' } }, W).dokumen[0].data.kop.wa === '');
terapkanKeCache(S1.dokumen);
ok('ST: tersimpan → terbaca stAtur (kop.wa) → QR struk ber-WA', stAtur().kop.wa === '6281200001111' && tkQrStruk(notaDari({ trxId: 't1' }), { wa: stAtur().kop.wa, no: stNoNota(notaDari({ trxId: 't1' })), tgl: '2026-11-25' }).indexOf('https://wa.me/6281200001111?text=') === 0, stAtur().kop.wa);
ok('ST: bawaan tanpa setelan = kosong', (function () { pasok('aturanToko', []); return stAtur().kop.wa === ''; })());
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""

RUSAK = [
    ('bayar: nominal diisi walau nota bukan yang tertua', PD, "sisaNota > 0 && tertua ? String(Math.min(sisaNota, sisaOrang)) : ''", "sisaNota > 0 ? String(Math.min(sisaNota, sisaOrang)) : ''"),
    ('bayar: faktur diabaikan', PD, "const fBuka = F && F.sisa > 0.5 ? F : null;", "const fBuka = null;"),
    ('retur: semua retur dihitung milik nota ini', PD, "&& ids.has(String(r.notaAsalId)))", ")"),
    ('keadaan: nota batal dianggap berlaku', PD, "const status = nota.berlaku ? 'berlaku' : nota.sebagian ? 'sebagian' : nota.dibatalkan ? 'batal' : 'koreksi';", "const status = 'berlaku';"),
    ('JLC-1: nota sebagian dipetakan ke koreksi / batal (retur & bon tertutup)', PD, "const status = nota.berlaku ? 'berlaku' : nota.sebagian ? 'sebagian' : nota.dibatalkan ? 'batal' : 'koreksi';", "const status = nota.berlaku ? 'berlaku' : nota.dibatalkan ? 'batal' : 'koreksi';"),
    ('JLC-1: retur sekali scan kembali hanya untuk nota yang SELURUHNYA berlaku', PD, "  const L = hidup && (nota.baris || []).length ? rwNotaLengkap(", "  const L = status === 'berlaku' && (nota.baris || []).length ? rwNotaLengkap("),
    ('JLC-1: struk menjumlah TOTAL dari semua baris (yang mati ikut)', STL, "total: pakai.reduce((a, x) => a + (x.hargaTotal || 0), 0),", "total: rows.reduce((a, x) => a + (x.hargaTotal || 0), 0),"),
    ('JLC-1: rincian struk dari semua baris (baris lama + pengganti tercetak dua-duanya)', STL, "    gabungTakaran(hidup).forEach((p) => {", "    gabungTakaran(nota.baris).forEach((p) => {"),
    ('JLC-1: nota sebagian kembali "(catatan ini sudah dikoreksi)"', STL, "  if (nota.sebagian) baris('(' + nota.nMati + ' baris sudah '", "  if (false) baris('(' + nota.nMati + ' baris sudah '"),
    ('JLC-1 betulkan: struk nota sebagian tanpa "Total saat beli" (uang diterima − kembali ≠ TOTAL, tidak menutup)', STL, " baris('Total saat beli', RP(nota.totalSaatBeli), { jenis: 'bayar' });", " null;"),
    ('JLC-1 betulkan: total saat beli = semua baris (pengganti koreksi di nota yang sama ikut terjumlah)', STL, "totalSaatBeli: rows.filter((x) => x.koreksiDari === undefined || x.koreksiDari === null).reduce(", "totalSaatBeli: rows.filter((x) => true).reduce("),
    ('JLC-1 betulkan: "Total saat beli" tercetak walau uang sudah menutup ke TOTAL', STL, " && Math.abs(dibayarMeja - nota.total) >= 1", ""),
    ('surat jalan: uang bayar di tempat belum pulang tidak awas', PD, "    if (U.awas) awas = true;\n", ""),
    ('PRM-3: sisa tagih gagal antar disebut "uang bayar di tempat belum pulang"', PD, "(U.uang > 0 ? ' · uang bayar di tempat belum pulang ' + RP(U.uang) : '')", "(K.sisaTagih > 0 ? ' · uang bayar di tempat belum pulang ' + RP(K.sisaTagih) : '')"),
    ('PRM-3: scan diam soal gagal antar yang belum dibereskan', PD, " + (U.gagal ? ' · ' + U.gagal : '')", ""),
    ('PRM-3: gagal antar merah walau sudah beres (awas = ada sisa tagih)', PD, "    if (U.awas) awas = true;\n", "    if (K && K.sisaTagih > 0 && K.status !== 'berangkat') awas = true;\n"),
    ('bon: lewat jatuh tempo tidak awas', PD, "      if (lewat) awas = true;\n", ""),
    ('bayar: nota batal tetap menawarkan bayar', PD, "else if (hidup && kunciPelanggan(nota.nama)) {", "else if (kunciPelanggan(nota.nama)) {"),
    ('bon: sisa nota memakai sisa semua bon', PD, "const sisaNota = x ? Math.round(x.sisa) : 0;", "const sisaNota = b ? Math.round(b.sisa) : 0;"),
    ('ingatan: keadaan tidak dihitung ulang sesudah data berubah', PD, "return ingatPerVersi('spKeadaan|' + kunci + '|' + iso, () => spHitung(nota, iso, kini || new Date()));", "if (!spKeadaanNota._i) spKeadaanNota._i = {}; return spKeadaanNota._i[kunci] || (spKeadaanNota._i[kunci] = spHitung(nota, iso, kini || new Date()));"),
    ('retur: sebab tidak bisa retur dibuang', PD, "sebab: b.bisaRetur ? '' : String(b.sebabRetur || '') }))", "sebab: '' }))"),
    ('PRM-4: scan struk menyebut titipan yang habis karena retur "sudah diambil semua"', PD, "baris.push(T.habis ? 'Barang titipan ' + abKataHabis(T) :", "baris.push(T.habis ? 'Barang titipan sudah diambil semua' :"),
    ('setelan: nomor WA disimpan apa adanya', STL, "const wa = waKetik ? tkWaNomor(waKetik) : '';", "const wa = waKetik;"),
    ('setelan: nomor WA salah ketik diterima', STL, "  if (waKetik && !wa) return { tolak:", "  if (false) return { tolak:"),
]
STATIS = [
    ('pages.yml menjalankan uji ini', 'pages', ['python3 alat-uji/uji_pindai_struk.py && python3 alat-uji/uji_pindai_struk.py --kontrol']),
    ('BACA-DULU menyebut QR satu pintu', 'baca', ['QR satu pintu', 'spKeadaanNota', 'tkQrStruk', 'tkQrSJ', 'MIQ:J:']),
]
RUSAK_STATIS = [
    ('pages.yml tanpa uji ini', 'pages', 'python3 alat-uji/uji_pindai_struk.py', 'true'),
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
        if kurang: g.append(nama + ' → tidak ketemu: ' + kurang[0][:120])
    if 'tkWaNomor' in src['rules'] or 'MIQ:J' in src['rules']: g.append('rules disentuh — paket ini sengaja tanpa rules baru')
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
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_STATIS:
            if src[berkas].count(a) < 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            S = dict(src); S[berkas] = S[berkas].replace(a, b); l, g = statis(S)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        print('KONTROL ' + ('LULUS' if kode == 0 else 'GAGAL'))
        sys.exit(kode)
    h, e = jalan(teks); ls, gs = statis(src)
    g = e if h is None else h['gagal']
    print('KOTAK PASIR: %d lulus · %d gagal' % (0 if h is None else h['lulus'], len(g)))
    for x in g: print('   ✗ ' + x)
    print('STATIS: %d lulus · %d gagal' % (ls, len(gs)))
    for x in gs: print('   ✗ ' + x)
    sys.exit(1 if g or gs else 0)
