#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_riwayat_uang.py — RIWAYAT & BATAL UANG (owner 22 Nov 2026, paket riwayat & pembatalan tahap 1), dijalankan ASLI di jsc di atas data contoh uji_uang_baru.py
+ titik kas 15 Sep, penutupan 15 Sep 21.00 (selisih +50.000), dan catatan uang buatan uji. Ditambah pemeriksaan pemasangan di Menu.

Kenapa ada: membatalkan catatan uang mengubah laci, rekening, brankas, amplop, bon, kasbon — dan, untuk hari yang sudah ditutup, selisih laci malam itu & patokan
kas. Yang paling mahal kalau salah: laba kena dua kali (biaya hilang tapi "lebih kas" malam itu tetap), patokan rekening yang tetap memuat catatan yang dibatalkan,
pendamping (biaya admin, amplop, pasangan pinjaman) yang tertinggal, kasbon yang jadi minus, titipan tablet yang tetap "disetujui", catatan buatan tutup hari /
nota yang dibatalkan lewat pintu yang salah, dan pulihkan yang tidak membalik semuanya.

    python3 alat-uji/uji_riwayat_uang.py            → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_riwayat_uang.py --kontrol  → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
"""
import os, re, sys, json, copy, subprocess, tempfile

SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_uang_baru as UB  # noqa: E402
JSC = UB.JSC
RUL = 'baru/js/layar/riwayat-uang-logika.js'; UPL = 'baru/js/layar/upah-logika.js'; TK = 'baru/js/data/toko.js'; MN = 'baru/js/layar/menu.js'; ML = 'baru/js/layar/menu-logika.js'; IDX = 'baru/index.html'
MODUL = list(dict.fromkeys(UB.MODUL + ['baru/js/data/hemat-baca.js', 'baru/js/layar/titipan-logika.js', RUL, 'baru/js/data/akses.js']))   # akses.js: cap ulang beriAtribusiAkun (paket A · UK-3)
WT = 'baru/js/layar/waktu-tutup-logika.js'
STATIS = [MN, ML, IDX]


def kotak():
    K = copy.deepcopy(UB.KOTAK)
    K['pengaturan'] = [{'id': 'titikKas', 'tanggal': '2026-09-15', 'laci': 2000000, 'brankas': 10000000, 'rekening': 3000000, 'amplop': 1000000, 'diubahPada': '2026-09-15T14:00:00.000Z'}]
    K['tutupHari'] = [{'id': '2026-09-15', 'tanggal': '2026-09-15', 'jam': '21:00', 'selisih': 50000, 'selisihLaci': 50000, 'kasSeharusnya': 15950000, 'kasFisikLaci': 2000000, 'sistemBaru': True, 'aturanSusulan': 2}]
    hk = lambda i, tgl, jam, n, **x: dict({'id': i, 'kategori': 'toko', 'untuk': 'toko', 'tanggal': tgl, 'jam': jam, 'keterangan': 'uji ' + i, 'nominal': n, 'dari': 'laci', 'oleh': 'Owner'}, **x)
    K['pengeluaranHarian'] = K.get('pengeluaranHarian', []) + [
        hk('ru-h1', '2026-09-15', '10:00', 50000),                                     # laci, hari tertutup (penutupan 21.00)
        hk('ru-h2', '2026-09-15', '10:30', 200000, dari='rekening'),                   # rekening, termuat titik 15 Sep
        hk('ru-h3', '2026-09-19', '11:00', 30000, dariPersetujuan='ru-tt', oleh='Ben (disetujui owner)'),   # dari titipan tablet
        hk('ru-h4', '2026-09-19', '11:30', 40000),                                     # dibiayai amplop ('amk-ru-h4')
        hk('ru-adm', '2026-09-19', '12:00', 2500, dari='laci', dariPindah='ru-p2', keterangan='Biaya admin'),
        hk('mdr-2026-09-15', '2026-09-15', '21:00', 1800, dari='rekening', mdr=True)]
    K['amplopLaba'] = K.get('amplopLaba', []) + [{'id': 'amk-ru-h4', 'tanggal': '2026-09-19', 'jam': '11:30', 'tipe': 'ambil', 'nominal': 40000, 'ke': 'laci', 'untuk': 'ru-h4'}]
    K['pindahUang'] = [{'id': 'ru-p2', 'tanggal': '2026-09-19', 'jam': '12:00', 'dari': 'laci', 'ke': 'rekening', 'nominal': 100000, 'biayaAdmin': 2500, 'adminNama': 'transfer', 'oleh': 'Owner'}]
    K['kasbonMutasi'] = K.get('kasbonMutasi', []) + [
        {'id': 'ru-k1', 'tipe': 'ambil', 'namaPegawai': 'Pegawai Uji', 'nominal': 100000, 'tanggal': '2026-09-19', 'jam': '09:00', 'dari': 'laci', 'oleh': 'Owner'},
        {'id': 'ru-k2', 'tipe': 'bayar', 'namaPegawai': 'Pegawai Uji', 'nominal': 60000, 'tanggal': '2026-09-19', 'jam': '13:00', 'caraBayar': 'Tunai', 'oleh': 'Owner'}]
    K['utangOwnerMutasi'] = K.get('utangOwnerMutasi', []) + [{'id': 'ru-u1', 'tipe': 'saldoAwal', 'pinjaman': True, 'nominal': 500000, 'tanggal': '2026-09-19', 'jam': '14:00', 'catatan': 'Pinjaman owner ke toko — uji'}]
    K['modalOwner'] = K.get('modalOwner', []) + [{'id': 'ru-m1', 'tipe': 'setor', 'pinjaman': True, 'pasangan': 'ru-u1', 'nominal': 500000, 'tanggal': '2026-09-19', 'jam': '14:00', 'catatan': 'Pinjaman owner', 'tempat': 'laci'}]
    K['piutangMutasi'] = K.get('piutangMutasi', []) + [{'id': 'ru-b1', 'tipe': 'bayar', 'namaPelanggan': 'Bu Uji', 'nominal': 75000, 'tanggal': '2026-09-19', 'jam': '15:00', 'caraBayar': 'Tunai', 'notaTrxId': 'trx-9'}]
    K['persetujuan'] = K.get('persetujuan', []) + [{'id': 'ru-tt', 'tindakan': 'uangKeluar', 'status': 'disetujui', 'jenis': 'toko', 'nominal': 30000, 'teks': 'bensin', 'mintaUid': 'uid-tablet', 'dari': 'Ben', 'tanggal': '2026-09-19', 'jam': '11:00'}]
    K['bukuHapus'] = [{'id': 'bh-lama', 'tanggal': '2026-09-10', 'jam': '09:00', 'koleksi': 'batchMasuk', 'idDok': 'b9', 'tanggalDok': '2026-09-01', 'ringkas': 'kedatangan lama', 'alasan': 'salah'}]
    # upah & tagihan bulanan (owner 23 Nov 2026): satu karyawan uji, hari kerja 1–18 Sep, kasbon 50.000 (dipotong di slip pertama)
    K['absenKaryawan'] = K.get('absenKaryawan', []) + [UB.absen('Karyawan Uji', '2026-09', {('2026-09-%02d' % d): 1 for d in range(1, 19)})]
    K['kasbonMutasi'] = K['kasbonMutasi'] + [{'id': 'ru-ka', 'tipe': 'ambil', 'namaPegawai': 'Karyawan Uji', 'nominal': 50000, 'tanggal': '2026-09-10', 'jam': '10:00', 'dari': 'laci', 'oleh': 'Owner'}]
    return K


SKENARIO = r"""
var hasil = []; var J = JSON.stringify;
function cek(nama, ok, ket) { hasil.push({ nama: nama, ok: !!ok, ket: ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket)) }); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var _id = 0; var W = { tanggal: '2026-09-19', jam: '16:00', kini: '2026-09-19T09:00:00.000Z', idUnik: function () { return 'u' + (++_id); } };
var cacheDari = function (k) { return (KOLEKSI.find(function (x) { return x.nama === k; }) || {}).cache; };
var terap = function (r) {
  (r.hapus || []).forEach(function (x) { pasok(x.koleksi, cacheMentah(cacheDari(x.koleksi)).filter(function (d) { return String(d.id) !== String(x.id); })); });
  (r.dokumen || []).forEach(function (x) { var a = cacheMentah(cacheDari(x.koleksi)).slice(); var i = a.findIndex(function (d) { return String(d.id) === String(x.data.id); }); if (i >= 0) a[i] = x.data; else a.push(x.data); pasok(x.koleksi, a); });
};
var ada = function (k, id) { return cacheMentah(cacheDari(k)).some(function (d) { return String(d.id) === String(id); }); };
var tutup15 = function () { return ambilTutupHari().find(function (t) { return t.tanggal === '2026-09-15'; }); };

// ---------- daftar ----------
var D19 = ruDaftar('2026-09-19', ''); var kunci19 = D19.map(function (b) { return b.kunci; });
cek('daftar 19 Sep: kepala kelompok saja — admin pindah & amplop pendamping & pasangan pinjaman tidak tampil sendiri', kunci19.indexOf('pindahUang|ru-p2') >= 0 && kunci19.indexOf('pengeluaranHarian|ru-adm') < 0
  && kunci19.indexOf('amplopLaba|amk-ru-h4') < 0 && kunci19.indexOf('utangOwnerMutasi|ru-u1') >= 0 && kunci19.indexOf('modalOwner|ru-m1') < 0, kunci19);
var bP = D19.find(function (b) { return b.id === 'ru-p2'; }); var bH4 = D19.find(function (b) { return b.id === 'ru-h4'; });
cek('kelompok: pindah uang + biaya admin; uang keluar + ambilan amplop', bP && bP.anggota === 1 && bH4 && bH4.anggota === 1, [bP && bP.anggota, bH4 && bH4.anggota]);
var bB = D19.find(function (b) { return b.id === 'ru-b1'; });
cek('bayar bon bersama nota → tidak di sini (batal nota)', bB && !bB.bisa && /Jual › Riwayat/.test(bB.sebab), bB);
var bM = ruDaftar('2026-09-15', '').find(function (b) { return b.id === 'mdr-2026-09-15'; });
cek('potongan QRIS tutup hari → tutup ulang, bukan batal', bM && !bM.bisa && /tutup ulang/.test(bM.sebab) && !!ruSusunBatal('pengeluaranHarian', 'mdr-2026-09-15', 'salah', W).tolak, bM);
cek('saring per orang', ruDaftar('2026-09-19', 'Ben (disetujui owner)').every(function (b) { return b.oleh === 'Ben (disetujui owner)'; }) && ruOrang('2026-09-19').indexOf('Owner') >= 0);
cek('membatalkan butuh alasan', /alasan/.test(ruSusunBatal('pengeluaranHarian', 'ru-h4', '  ', W).tolak || ''));

// ---------- uang keluar laci di hari yang SUDAH DITUTUP ----------
var R1 = ruSusunBatal('pengeluaranHarian', 'ru-h1', 'Salah catat', W);
var A1 = R1.dokumen ? R1.dokumen[0].data : {}; var T1 = (R1.dokumen || []).filter(function (x) { return x.koleksi === 'tutupHari'; })[0];
cek('batal uang keluar laci hari tertutup: arsip bukuHapus berisi salinan utuh + alasan; catatan dihapus dari buku', A1.jenisBatal === 'uang' && A1.dokumen.length === 1 && A1.dokumen[0].data.id === 'ru-h1' && A1.alasan === 'Salah catat'
  && J(R1.hapus) === J([{ koleksi: 'pengeluaranHarian', id: 'ru-h1' }]), A1);
cek('hari tertutup: selisih malam 15 Sep +50.000 → 0 (uang tidak pernah keluar), kasSeharusnya +50.000, jejak koreksiBatal', T1 && T1.data.selisih === 0 && T1.data.selisihLaci === 0 && T1.data.kasSeharusnya === 16000000
  && T1.data.koreksiBatal.length === 1 && T1.data.koreksiBatal[0].geser === -50000, T1 && T1.data);
cek('laci tidak menyentuh patokan kas (hitungan fisik tetap)', !(R1.dokumen || []).some(function (x) { return x.koleksi === 'pengaturan'; }));
terap(R1);
cek('sesudah batal: catatan hilang dari buku, arsip ada di daftar Dibatalkan', !ada('pengeluaranHarian', 'ru-h1') && ruDibatalkan().some(function (x) { return x.id === A1.id && x.bisaPulih; }));
var P1 = ruSusunPulih(A1.id, W); terap(P1);
cek('pulihkan: catatan kembali (id sama), selisih 15 Sep kembali +50.000, arsip hilang', ada('pengeluaranHarian', 'ru-h1') && tutup15().selisih === 50000 && tutup15().kasSeharusnya === 15950000 && !ada('bukuHapus', A1.id), tutup15());
cek('pulihkan dua kali ditolak', !!ruSusunPulih(A1.id, W).tolak);

// ---------- uang keluar REKENING termuat patokan kas ----------
var R2 = ruSusunBatal('pengeluaranHarian', 'ru-h2', 'Salah catat', W); var TK = (R2.dokumen || []).filter(function (x) { return x.koleksi === 'pengaturan'; })[0];
cek('batal uang keluar rekening sebelum titik: patokan rekening +200.000, diubahPada maju 1 ms (dokumen menang di semua perangkat), tanpa geser selisih laci',
  TK && TK.data.rekening === 3200000 && TK.data.laci === 2000000 && TK.data.diubahPada === '2026-09-15T14:00:00.001Z' && !(R2.dokumen || []).some(function (x) { return x.koleksi === 'tutupHari'; }), TK && TK.data);
terap(R2); var S2 = saldoKantong('2026-09-19');
var P2 = ruSusunPulih(R2.dokumen[0].data.id, W); terap(P2);
cek('pulihkan rekening: patokan rekening kembali 3.000.000', ambilTitikKas().rekening === 3000000, ambilTitikKas());

// ---------- kelompok: pindah uang + admin, uang keluar + amplop ----------
var R3 = ruSusunBatal('pindahUang', 'ru-p2', 'Dobel', W);
cek('batal pindah uang ikut biaya adminnya (satu arsip, dua catatan dihapus)', J(R3.hapus.map(function (x) { return x.id; }).sort()) === J(['ru-adm', 'ru-p2']) && R3.dokumen[0].data.dokumen.length === 2, R3.hapus);
var R4 = ruSusunBatal('pengeluaranHarian', 'ru-h4', 'Salah', W);
cek('batal uang keluar ikut ambilan amplop pembiayaannya', J(R4.hapus.map(function (x) { return x.id; }).sort()) === J(['amk-ru-h4', 'ru-h4']), R4.hapus);
var R5 = ruSusunBatal('utangOwnerMutasi', 'ru-u1', 'Salah', W);
cek('batal pinjaman owner ikut pasangan modalnya', J(R5.hapus.map(function (x) { return x.id; }).sort()) === J(['ru-m1', 'ru-u1']), R5.hapus);
cek('pendamping dibatalkan lewat kepalanya (admin pindah → kelompok pindah)', J(ruSusunBatal('pengeluaranHarian', 'ru-adm', 'x', W).hapus.map(function (x) { return x.id; }).sort()) === J(['ru-adm', 'ru-p2']));

// ---------- kasbon: tidak boleh minus ----------
cek('batal kasbon yang sudah dicicil ditolak (sisa minus)', /dicicil/.test(ruSusunBatal('kasbonMutasi', 'ru-k1', 'x', W).tolak || ''));
terap(ruSusunBatal('kasbonMutasi', 'ru-k2', 'Salah', W));
cek('sesudah cicilannya dibatalkan, kasbonnya boleh dibatalkan', !ruSusunBatal('kasbonMutasi', 'ru-k1', 'x', W).tolak);

// ---------- titipan tablet ----------
var R6 = ruSusunBatal('pengeluaranHarian', 'ru-h3', 'Bukan uang toko', W); var tt = (R6.dokumen || []).filter(function (x) { return x.koleksi === 'persetujuan'; })[0];
cek('batal uang dari titipan: titipan tablet ikut ditandai dibatalkan owner (status ditolak + alasan + tanda batalOwner)', tt && tt.data.status === 'ditolak' && /^Dibatalkan owner: Bukan uang toko/.test(tt.data.alasanTolak) && tt.data.batalOwner === R6.dokumen[0].data.id, tt && tt.data);
terap(R6); terap(ruSusunPulih(R6.dokumen[0].data.id, W));
cek('pulihkan: titipan kembali disetujui seperti semula', (cacheMentah('persetujuan').find(function (m) { return m.id === 'ru-tt'; }) || {}).status === 'disetujui' && ada('pengeluaranHarian', 'ru-h3'));

// ---------- hapus permanen & bulan terkunci ----------
var R7 = ruSusunBatal('pengeluaranHarian', 'ru-h4', 'Salah', W); terap(R7); var idA = R7.dokumen[0].data.id;
var H7 = ruSusunHapusPermanen(idA);
cek('hapus permanen = hanya baris Dibatalkan yang hilang', J(H7.hapus) === J([{ koleksi: 'bukuHapus', id: idA }]) && !H7.dokumen);
cek('baris Dibatalkan lama (hapus kedatangan tanpa salinan) tampil, tidak bisa dipulihkan, bisa dihapus permanen', (function () { var x = ruDibatalkan().find(function (b) { return b.id === 'bh-lama'; }); return x && !x.bisaPulih && !!ruSusunPulih('bh-lama', W).tolak && !ruSusunHapusPermanen('bh-lama').tolak; })());
/*TAMPILAN*/
// arsip masih ada TAPI catatan bernomor sama sudah tertulis lagi (perangkat lain menulis ulang salinan lamanya) → pulihkan ditolak (tidak ditulis dua kali)
var R8 = ruSusunBatal('pindahUang', 'ru-p2', 'Dobel', W); terap(R8);
terap({ dokumen: [{ koleksi: 'pindahUang', data: R8.dokumen[0].data.dokumen.filter(function (x) { return x.koleksi === 'pindahUang'; })[0].data }] });
cek('pulihkan ditolak bila catatan bernomor sama sudah ada lagi', /sudah ada lagi/.test(ruSusunPulih(R8.dokumen[0].data.id, W).tolak || ''));

// ---------- UPAH (slip) & TAGIHAN BULANAN (owner 23 Nov 2026: "Dua-duanya bisa") — dokumen ditulis penulis ASLI (susunBayarUpah / susunBonus / susunBayarTagihan) ----------
var rapi = function (v) { if (Array.isArray(v)) return v.map(rapi); if (v && typeof v === 'object') { var o = {}; Object.keys(v).sort().forEach(function (f) { o[f] = rapi(v[f]); }); return o; } return v; };
var dokBln = function (b) { return ambilBiayaBulanan().find(function (x) { return x.bulan === b; }); };
var W15 = { tanggal: '2026-09-15', jam: '11:00', kini: '2026-09-15T04:00:00.000Z', idUnik: W.idUnik };
var BU1 = susunBayarUpah('Karyawan Uji', 'semua', W15); cek('kotak: upah pertama dibayar 15 Sep 11.00 (hari 1–14 Sep, kasbon 50.000 dipotong)', !BU1.tolak && BU1.slip && BU1.slip.potong === 50000, BU1.tolak || BU1.slip);
terap(BU1); var S1 = BU1.slip; var KP = cacheMentah(cacheDari('kasbonMutasi')).find(function (m) { return m.caraBayar === 'Dipotong upah' && m.namaPegawai === 'Karyawan Uji'; });
var BT = susunBayarTagihan('listrik', '150000', 'rekening', W); terap(BT);
cek('bayar tagihan kini mencatat jam bayar per pos (jamBayarPos) — pembatalannya membetulkan penutupan yang memuatnya', !BT.tolak && dokBln('2026-09').jamBayarPos && dokBln('2026-09').jamBayarPos.listrik === '16:00', BT.tolak || dokBln('2026-09'));
// tagihan lama tanpa jam, dari laci, di hari yang sudah ditutup (15 Sep)
(function () { var d = JSON.parse(J(dokBln('2026-09'))); d.internet = 100000; d.tanggalBayarPos.internet = '2026-09-15'; d.dariPos = Object.assign({}, d.dariPos, { internet: 'laci' }); terap({ dokumen: [{ koleksi: 'biayaBulanan', data: d }] }); })();
var BB = susunBonus('Karyawan Uji', { ketik: '25000', alasan: 'Rajin' }, W); terap(BB); var SB = BB.slip;
var BU2 = susunBayarUpah('Karyawan Uji', 'semua', { tanggal: '2026-09-19', jam: '15:30', kini: '2026-09-19T08:30:00.000Z', idUnik: W.idUnik }); terap(BU2); var S2 = BU2.slip;
cek('kotak: upah kedua 19 Sep 15.30 (hari 16–18 Sep — slip pertama sampai 15 Sep yang sudah terisi; tanpa potongan)', !BU2.tolak && S2 && S2.dari === '2026-09-16' && S2.sampai === '2026-09-18' && !(S2.potong > 0), BU2.tolak || S2);

var D15 = ruDaftar('2026-09-15', ''); var bS1 = D15.find(function (b) { return b.id === String(S1.id); }); var bInt = D15.find(function (b) { return b.kunci === 'biayaBulanan|2026-09|internet'; });
cek('upah: slip lama TIDAK bisa dibatalkan selagi ada slip sesudahnya (hari itu tetap tertutup tanpa uangnya)', bS1 && !bS1.bisa && /sesudahnya/.test(bS1.sebab), bS1);
cek('upah: potongan kasbon slip = pendamping, tidak tampil sendiri; dibatalkan sendiri DITOLAK', !D15.some(function (b) { return b.id === String(KP.id); }) && /ikut batal bersama slip/.test(ruPeriksa('kasbonMutasi', KP.id).tolak || ''), D15.map(function (b) { return b.kunci; }));
cek('tagihan: internet 15 Sep tampil di hari bayarnya, bisa dibatalkan', bInt && bInt.bisa && bInt.nominal === 100000 && /Internet/.test(bInt.jenis), bInt);
var D19u = ruDaftar('2026-09-19', ''); var bS2 = D19u.find(function (b) { return b.id === String(S2.id); }); var bSB = D19u.find(function (b) { return b.id === String(SB.id); }); var bL = D19u.find(function (b) { return b.kunci === 'biayaBulanan|2026-09|listrik'; });
cek('upah: slip terakhir & slip bonus bisa dibatalkan; tagihan listrik (rekening) bisa', bS2 && bS2.bisa && bS2.anggota === 1 && bSB && bSB.bisa && bL && bL.bisa && /Rekening −/.test(bL.teksEfek) && bL.jam === '16:00', [bS2, bSB, bL]);

// slip terakhir: batal → hari 16–18 kembali belum dibayar, slip pertama jadi bisa; pulihkan → persis
var awal2 = J(rapi([dokBln('2026-09'), ambilSlipUpah()]));
var RS2 = ruSusunBatal('slipUpah', String(S2.id), 'Salah catat', W); var bb2 = (RS2.dokumen || []).filter(function (x) { return x.koleksi === 'biayaBulanan'; })[0];
cek('batal slip: arsip bentuk upah (slip utuh + bagian baris gaji), baris gaji hilang dari biaya bulan itu (gaji dijumlah ulang, tanggal & tempat bayarnya ikut hilang)', !RS2.tolak && RS2.dokumen[0].data.bentuk === 'upah' && RS2.dokumen[0].data.bagian.length === 1
  && bb2 && !bb2.data.rincianGaji.some(function (r) { return r.nama === S2.kunci; }) && bb2.data.gaji === bb2.data.rincianGaji.reduce(function (a, r) { return a + r.gaji; }, 0) && !(S2.kunci in bb2.data.tanggalBayarGaji) && !(('gaji:' + S2.kunci) in bb2.data.dariPos)
  && bb2.data.listrik === 150000 && J(RS2.hapus) === J([{ koleksi: 'slipUpah', id: String(S2.id) }]), RS2.tolak || RS2);
terap(RS2);
cek('sesudah batal slip terakhir: hari kerja 16–18 Sep kembali belum dibayar; slip sebelumnya kini bisa dibatalkan', mulaiUpah('Karyawan Uji', '2026-09-19').mulai === '2026-09-16'
  && ruDaftar('2026-09-15', '').find(function (b) { return b.id === String(S1.id); }).bisa, mulaiUpah('Karyawan Uji', '2026-09-19'));
var PS2 = ruSusunPulih(RS2.dokumen[0].data.id, W); terap(PS2);
cek('pulihkan slip: slip & baris gaji kembali PERSIS (urutan baris, tanggal & tempat bayar), arsip hilang', !PS2.tolak && J(rapi([dokBln('2026-09'), ambilSlipUpah()])) === awal2 && !ada('bukuHapus', RS2.dokumen[0].data.id), PS2.tolak || dokBln('2026-09'));
terap(ruSusunBatal('slipUpah', String(S2.id), 'Salah catat', W));

// slip pertama (hari tertutup 15 Sep, ada potongan kasbon): laci malam itu dibetulkan sebesar yang diterima karyawan
var awal1 = J(rapi([dokBln('2026-09'), ambilSlipUpah(), cacheMentah(cacheDari('kasbonMutasi')), tutup15()]));
var RS1 = ruSusunBatal('slipUpah', String(S1.id), 'Dobel', W); var T15 = (RS1.dokumen || []).filter(function (x) { return x.koleksi === 'tutupHari'; })[0];
cek('batal slip berpotongan: slip + potongan kasbon dihapus bersama', !RS1.tolak && J(RS1.hapus.map(function (h) { return h.id; }).sort()) === J([String(KP.id), String(S1.id)].sort()), RS1.tolak || RS1.hapus);
cek('batal slip di hari tertutup: selisih malam 15 Sep digeser −yang diterima (upah − potongan), kasSeharusnya +yang diterima', T15 && T15.data.selisih === 50000 - S1.diterima && T15.data.kasSeharusnya === 15950000 + S1.diterima, [S1.diterima, T15 && T15.data]);
terap(RS1);
cek('sesudah batal slip pertama: sisa kasbon naik lagi 50.000, hari kerja sejak 1 Sep belum dibayar', hitungUpah('Karyawan Uji', new Date('2026-09-19T10:00:00+07:00'), 'semua').sisaKasbon === 50000 && mulaiUpah('Karyawan Uji', '2026-09-19').mulai === '2026-09-01');
var PS1 = ruSusunPulih(RS1.dokumen[0].data.id, W); terap(PS1);
cek('pulihkan slip pertama: slip, baris gaji, potongan kasbon, dan selisih 15 Sep kembali PERSIS', !PS1.tolak && J(rapi([dokBln('2026-09'), ambilSlipUpah(), cacheMentah(cacheDari('kasbonMutasi')), tutup15()]).map(function (x, i) {
  return i === 3 ? Object.assign({}, x, { koreksiBatal: undefined }) : x; })) === J(JSON.parse(awal1).map(function (x, i) { return i === 3 ? Object.assign({}, x, { koreksiBatal: undefined }) : x; })), PS1.tolak || tutup15());
// dibayar lagi sesudah dibatalkan → pulihkan DITOLAK (tidak dibayar dua kali)
var RS1b = ruSusunBatal('slipUpah', String(S1.id), 'Dobel', W); terap(RS1b);
var BU3 = susunBayarUpah('Karyawan Uji', 'semua', W); terap(BU3);
cek('upah dibayar lagi sesudah dibatalkan → pulihkan slip lama DITOLAK (tidak dibayar dua kali)', !BU3.tolak && /sudah dibayar lagi/.test(ruSusunPulih(RS1b.dokumen[0].data.id, W).tolak || ''), BU3.tolak || ruSusunPulih(RS1b.dokumen[0].data.id, W));
// slip bonus: bebas, baris upah tidak tersentuh
var RSB = ruSusunBatal('slipUpah', String(SB.id), 'Salah', W); var bbB = (RSB.dokumen || []).filter(function (x) { return x.koleksi === 'biayaBulanan'; })[0];
cek('batal slip bonus: hanya baris bonusnya yang hilang, upah lain tetap', !RSB.tolak && bbB && !bbB.data.rincianGaji.some(function (r) { return r.nama === SB.kunci; }) && bbB.data.rincianGaji.some(function (r) { return r.nama === BU3.slip.kunci; }), RSB.tolak || bbB);

// tagihan listrik (rekening, setelah titik): batal → belum dibayar, pos lain & gaji tidak tersentuh, rekening +150.000; pulihkan persis
var sebelumL = J(rapi(dokBln('2026-09'))); var rekAwal = saldoKantong('2026-09-19').rekening;
var RL = ruSusunBatal('biayaBulanan', '2026-09|listrik', 'Salah catat', W); var bL2 = (RL.dokumen || []).filter(function (x) { return x.koleksi === 'biayaBulanan'; })[0];
cek('batal tagihan: listrik 0, tanggal/tempat/jam bayarnya hilang; internet & gaji bulan itu tetap; tidak ada catatan yang dihapus', !RL.tolak && bL2 && bL2.data.listrik === 0 && !('listrik' in bL2.data.tanggalBayarPos) && !('listrik' in bL2.data.dariPos)
  && !('listrik' in (bL2.data.jamBayarPos || {})) && bL2.data.internet === 100000 && bL2.data.tanggalBayarPos.internet === '2026-09-15' && J(bL2.data.rincianGaji) === J(dokBln('2026-09').rincianGaji) && J(RL.hapus) === '[]'
  && RL.dokumen[0].data.bentuk === 'tagihan', RL.tolak || RL);
terap(RL);
cek('sesudah batal tagihan: Uang › Tagihan menyebut listrik belum dibayar; rekening +150.000', !tagihanBulan('2026-09-19').daftar.find(function (t) { return t.kunci === 'listrik'; }).lunas && saldoKantong('2026-09-19').rekening === rekAwal + 150000, saldoKantong('2026-09-19'));
terap(ruSusunPulih(RL.dokumen[0].data.id, W));
cek('pulihkan tagihan: dokumen bulan kembali PERSIS', J(rapi(dokBln('2026-09'))) === sebelumL, dokBln('2026-09'));
var RL2 = ruSusunBatal('biayaBulanan', '2026-09|listrik', 'Salah', W); terap(RL2); terap(susunBayarTagihan('listrik', '120000', 'laci', W));
cek('tagihan dibayar ulang sesudah dibatalkan → pulihkan DITOLAK (tidak dihitung dua kali)', /sudah dibayar lagi/.test(ruSusunPulih(RL2.dokumen[0].data.id, W).tolak || ''));
// tagihan lama tanpa jam di hari tertutup → penutupan hari itu dibetulkan, akibatnya ditulis
var sel15 = tutup15().selisih; var PI = ruPeriksa('biayaBulanan', '2026-09|internet'); var RI = ruSusunBatal('biayaBulanan', '2026-09|internet', 'Salah', W); var TI = (RI.dokumen || []).filter(function (x) { return x.koleksi === 'tutupHari'; })[0];
cek('batal tagihan tanpa jam di hari tertutup: selisih 15 Sep −100.000, akibat menyebut jamnya tidak tercatat', !RI.tolak && TI && TI.data.selisih === sel15 - 100000 && (PI.akibat || []).some(function (t) { return /Jam bayarnya tidak tercatat/.test(t); }), [RI.tolak, TI && TI.data, PI]);
terap(RI); terap(ruSusunPulih(RI.dokumen[0].data.id, W));
cek('pulihkan tagihan tanpa jam: selisih 15 Sep kembali seperti sebelum dibatalkan', tutup15().selisih === sel15, [sel15, tutup15()]);
cek('Dibatalkan: arsip upah & tagihan tampil dengan Pulihkan (yang dibayar lagi tetap tampil, pulihkannya ditolak di pintu masuk)', ruDibatalkan().some(function (x) { return x.id === RS1b.dokumen[0].data.id && x.bisaPulih; })
  && ruDibatalkan().some(function (x) { return x.id === RL2.dokumen[0].data.id && x.bisaPulih; }));
/*TAMPILAN2*/
// ---------- tahun yang sudah ditutup buku (gladi ulang 23 Nov 2026, keputusan owner K-B) ----------
// Dulu: sesudah tutup buku 2026, pindah uang 2026 (tidak ikut diarsip) masih bertombol Batalkan dan membatalkannya menulis ulang patokan kas 31 Des (kas pembuka
// tahun baru); salinan di Dibatalkan masih bisa dipulihkan ke tahun yang sudah ditutup. Era 2026 = ada saldo pembuka bertanda tutup buku tahunDari 2026.
var modalAsli = cacheMentah(cacheDari('modalOwner')).slice();
pasok('modalOwner', modalAsli.concat([{ id: 'ru-pembuka26', tanggal: '2026-12-31', jam: '00:00', nominal: 1000000, tutupBuku: true, tahunDari: 2026, catatan: 'Saldo pembuka modal owner (kotak pasir)' }]));
pasok('pengeluaranHarian', cacheMentah(cacheDari('pengeluaranHarian')).concat([{ id: 'ru-h27', tanggal: '2027-01-04', jam: '09:00', kategori: 'toko', keterangan: 'Plastik (kotak pasir)', nominal: 5000, dari: 'laci', oleh: 'Owner' }]));
var bT = ruDaftar('2026-09-19', '').find(function (b) { return b.id === 'ru-p2'; });
cek('tahun ditutup: baris pindah uang 2026 tanpa tombol Batalkan, sebabnya ditulis', eraBuku() === 2026 && bT && !bT.bisa && /2026 sudah ditutup buku/.test(bT.sebab), [eraBuku(), bT]);
var tT = ruSusunBatal('pindahUang', 'ru-p2', 'Salah', W).tolak || '';
cek('tahun ditutup: batal pindah uang 2026 DITOLAK di pintu masuk (patokan kas 31 Des tidak ditulis ulang)', /2026 sudah ditutup buku/.test(tT) && /catatan hari ini/.test(tT), tT);
var dA = ruDibatalkan().find(function (b) { return b.id === idA; }); var pT = ruSusunPulih(idA, W).tolak || '';
cek('tahun ditutup: salinan 2026 di Dibatalkan tanpa tombol Pulihkan, pulihkan DITOLAK di pintu masuk', dA && !dA.bisaPulih && /ditutup buku/.test(dA.sebabTidakPulih) && /2026 sudah ditutup buku/.test(pT), [dA, pT]);
var bU = ruDaftar('2026-09-19', '').find(function (b) { return b.id === String(BU3.slip.id); }); var bLt = ruDaftar('2026-09-19', '').find(function (b) { return b.kunci === 'biayaBulanan|2026-09|listrik'; });
var aU = ruDibatalkan().find(function (x) { return x.id === RS1b.dokumen[0].data.id; }); var tU = ruSusunBatal('slipUpah', String(BU3.slip.id), 'Salah', W).tolak || ''; var tL = ruSusunBatal('biayaBulanan', '2026-09|listrik', 'Salah', W).tolak || '';
cek('tahun ditutup: upah & tagihan 2026 tanpa tombol Batalkan, ditolak di pintu masuk; arsip upah 2026 tanpa Pulihkan', bU && !bU.bisa && /2026 sudah ditutup buku/.test(bU.sebab) && bLt && !bLt.bisa
  && /2026 sudah ditutup buku/.test(tU) && /2026 sudah ditutup buku/.test(tL) && aU && !aU.bisaPulih && /2026 sudah ditutup buku/.test(ruSusunPulih(aU.id, W).tolak || ''), [bU, bLt, tU, tL, aU]);
var aT = ruDibatalkan().find(function (x) { return x.id === RL2.dokumen[0].data.id; });
cek('tahun ditutup: arsip tagihan 2026 tanpa Pulihkan, pulihkan DITOLAK di pintu masuk', aT && !aT.bisaPulih && /ditutup buku/.test(aT.sebabTidakPulih) && /2026 sudah ditutup buku/.test(ruSusunPulih(aT.id, W).tolak || ''), [aT, ruSusunPulih(RL2.dokumen[0].data.id, W)]);
var b27 = ruDaftar('2027-01-04', '').find(function (b) { return b.id === 'ru-h27'; }); var r27 = ruSusunBatal('pengeluaranHarian', 'ru-h27', 'Salah', W);
cek('tahun berjalan (2027) tetap bisa dibatalkan', b27 && b27.bisa && !r27.tolak && r27.hapus.some(function (h) { return h.id === 'ru-h27'; }), [b27, r27.tolak]);
pasok('modalOwner', modalAsli); pasok('pengeluaranHarian', cacheMentah(cacheDari('pengeluaranHarian')).filter(function (d) { return d.id !== 'ru-h27'; }));
cek('tanpa tutup buku: 2026 kembali bisa dibatalkan', eraBuku() === null && !ruSusunBatal('pindahUang', 'ru-p2', 'Salah', W).tolak, eraBuku());
pasok('aturanToko', cacheMentah('aturan').concat([{ id: 'kunciPeriode', sampaiBulan: '2026-09', riwayat: [] }]));
cek('bulan terkunci: batal & pulihkan ditolak', !!ruSusunBatal('pengeluaranHarian', 'ru-h3', 'x', W).tolak && !!ruSusunPulih(idA, W).tolak);
cek('bulan terkunci: batal upah & tagihan, pulihkan tagihan ditolak', /dikunci/.test(ruSusunBatal('slipUpah', String(BU3.slip.id), 'x', W).tolak || '') && /dikunci/.test(ruSusunBatal('biayaBulanan', '2026-09|internet', 'x', W).tolak || '')
  && !!ruSusunPulih(RL2.dokumen[0].data.id, W).tolak);
// ---------- paket B (2 Des 2026, UP-1): dua bonus orang yang sama di HARI YANG SAMA — batal / pulih slip menyentuh barisnya sendiri saja ----------
// Dulu kunci baris gaji = nama + tanggal: bonus kedua MENGGANTI baris bonus pertama, dan batal slip pertama ikut menghapus baris kedua. Kotak pasir, angka contoh.
pasok('aturanToko', cacheMentah('aturan').filter(function (a) { return a.id !== 'kunciPeriode'; }));
(function () {
  var NB = 'Pekerja Bonus', WB = { tanggal: '2026-09-19', jam: '17:00', kini: '2026-09-19T10:00:00.000Z', idUnik: W.idUnik };
  var baris = function () { return (dokBln('2026-09').rincianGaji || []).filter(function (r) { return r.orang === NB; }).map(function (r) { return [r.nama, r.gaji]; }); };
  var B1 = susunBonus(NB, { ketik: '50000', alasan: 'Rajin' }, WB); terap(B1); var B2 = susunBonus(NB, { ketik: '30000', alasan: 'Rajin' }, WB); terap(B2);
  cek('UP-1 dua bonus hari yang sama: DUA baris gaji (50.000 & 30.000); kunci slip pertama bentuk lama, yang kedua berakhiran jam',
    !B1.tolak && !B2.tolak && B1.slip.kunci === NB + ' · bonus · 19 Sep 2026' && B2.slip.kunci === NB + ' · bonus · 19 Sep 2026 · 17:00' && J(baris()) === J([[B1.slip.kunci, 50000], [B2.slip.kunci, 30000]]),
    [B1.tolak || B1.slip.kunci, B2.tolak || B2.slip.kunci, baris()]);
  var kas0 = kasPada(); var RB1 = ruSusunBatal('slipUpah', String(B1.slip.id), 'Salah catat', W); terap(RB1);
  cek('UP-1 batal slip bonus PERTAMA: hanya barisnya yang hilang, baris bonus kedua utuh; kas berbalik sebesar slip pertama saja (+50.000)',
    !RB1.tolak && J(baris()) === J([[B2.slip.kunci, 30000]]) && kasPada() === kas0 + 50000, [RB1.tolak, baris(), kasPada() - kas0]);
  var PB1 = ruSusunPulih(RB1.dokumen[0].data.id, W); terap(PB1);
  cek('UP-1 pulihkan slip pertama: kembali tanpa tolakan, dua baris lagi, kas kembali', !PB1.tolak && baris().length === 2 && kasPada() === kas0, [PB1.tolak, baris()]);
  var RB1b = ruSusunBatal('slipUpah', String(B1.slip.id), 'Salah catat', W); terap(RB1b);
  var B3 = susunBonus(NB, { ketik: '20000', alasan: 'Rajin' }, WB); terap(B3); var PB1b = ruSusunPulih(RB1b.dokumen[0].data.id, W); if (!PB1b.tolak) terap(PB1b);
  cek('UP-1 batal slip #1, bonus lain di hari & menit yang sama, lalu pulihkan #1: bonus baru TIDAK memakai kunci #1 (salinan di daftar Dibatalkan ikut dihitung), pulihkan berhasil → tiga baris',
    !B3.tolak && B3.slip.kunci === NB + ' · bonus · 19 Sep 2026 · 17:00 · 2' && !PB1b.tolak && baris().length === 3, [B3.tolak || B3.slip.kunci, PB1b.tolak, baris()]);
})();
// ---------- paket A (UK-3): patokan yang dikoreksi MEMBAWA jam pasang aslinya — cap ulang diubahPada saat ditulis tidak menghapus catatan susulan ----------
(function () {
  var simpan = {}; ['pengaturan', 'pengeluaranHarian', 'tutupHari', 'bukuHapus'].forEach(function (k) { simpan[k] = cacheMentah(cacheDari(k)).slice(); });
  var T28 = { id: 'titikKas', tanggal: '2026-11-28', laci: 1000000, brankas: 5000000, rekening: 1000000, amplop: 0, diubahPada: '2026-11-28T15:42:00.000Z' };   // tutup 28 Nov 22:42 WIB
  pasok('pengaturan', [T28]); pasok('tutupHari', simpan.tutupHari.concat([{ id: '2026-11-28', tanggal: '2026-11-28', jam: '22:42', selisih: 0, selisihLaci: 0, diubahPada: T28.diubahPada, sistemBaru: true, aturanSusulan: 2 }]));
  pasok('pengeluaranHarian', simpan.pengeluaranHarian.concat([{ id: 'ua3-laci', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-28', jam: '23:10', keterangan: 'uji susulan', nominal: 50000, dari: 'laci', oleh: 'Owner' },
    { id: 'ua3-brk', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-27', jam: '10:00', keterangan: 'uji brankas', nominal: 80000, dari: 'brankas', oleh: 'Owner' }]));
  var akO = { jenis: 'owner', nama: 'Owner', uid: 'uid-owner' }; var W29 = { tanggal: '2026-11-29', jam: '09:00', kini: '2026-11-29T02:00:00.000Z', idUnik: W.idUnik };
  // tulis seperti layar: tiap dokumen dicap ulang beriAtribusiAkun (diubahPada = jam kirim)
  var tulisCap = function (r) { terap({ hapus: r.hapus, dokumen: (r.dokumen || []).map(function (x) { return { koleksi: x.koleksi, data: beriAtribusiAkun(x.data, akO, { perangkat: 'uji', kini: W29.kini }, true) }; }) }); };
  var RL29 = rumusLaci('2026-11-29').seharusnya; var su0 = ugSusulan(ambilTitikKas()).laci;
  var R = ruSusunBatal('pengeluaranHarian', 'ua3-brk', 'Salah catat', W29); var TK = (R.dokumen || []).filter(function (x) { return x.koleksi === 'pengaturan'; })[0];
  cek('UK-3 batal uang keluar BRANKAS 27 Nov: patokan 28 Nov brankas +80.000 dan MEMBAWA jam pasang aslinya (dipasangPada 22:42 WIB)', !R.tolak && TK && TK.data.brankas === 5080000 && TK.data.dipasangPada === '2026-11-28T15:42:00.000Z' && su0 === -50000, R.tolak || [TK, su0]);
  tulisCap(R); var tA = ambilTitikKas();
  cek('UK-3 sesudah dicap ulang (diubahPada 29 Nov 09:00): jam pasang tetap 22:42, uang keluar laci 23:10 tetap catatan susulan, laci seharusnya 29 Nov tidak bergeser', tA.diubahPada === W29.kini && ugJamPasang(tA) === '22:42'
    && ugSusulan(tA).laci === -50000 && rumusLaci('2026-11-29').seharusnya === RL29, [tA, ugJamPasang(tA), ugSusulan(tA), rumusLaci('2026-11-29').seharusnya, RL29]);
  var P = ruSusunPulih(R.dokumen[0].data.id, W29); tulisCap(P); var tB = ambilTitikKas();
  cek('UK-3 pulihkan: brankas kembali 5.000.000, jam pasang tetap 22:42, susulan & laci seharusnya tetap', !P.tolak && tB.brankas === 5000000 && ugJamPasang(tB) === '22:42' && ugSusulan(tB).laci === -50000 && rumusLaci('2026-11-29').seharusnya === RL29, P.tolak || [tB, ugSusulan(tB)]);
  Object.keys(simpan).forEach(function (k) { pasok(k, simpan[k]); });
})();
// ---------- paket A (uang-kas-T1): jejak koreksi patokan yang AWET — aturanToko/koreksiPatokan ikut kiriman batal & pulih, hapus permanen tidak menyentuhnya ----------
(function () {
  var simpan = {}; ['pengaturan', 'pengeluaranHarian', 'tutupHari', 'bukuHapus', 'aturanToko'].forEach(function (k) { simpan[k] = cacheMentah(cacheDari(k)).slice(); });
  var T28 = { id: 'titikKas', tanggal: '2026-11-28', laci: 1000000, brankas: 5000000, rekening: 1000000, amplop: 0, diubahPada: '2026-11-28T15:42:00.000Z' };
  pasok('pengaturan', [T28]); pasok('aturanToko', simpan.aturanToko.filter(function (d) { return String(d.id) !== 'koreksiPatokan'; }));
  pasok('pengeluaranHarian', simpan.pengeluaranHarian.concat([{ id: 'ut1-brk', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-27', jam: '10:00', keterangan: 'uji jejak', nominal: 80000, dari: 'brankas', oleh: 'Owner' },
    { id: 'ut1-laci', kategori: 'toko', untuk: 'toko', tanggal: '2026-11-27', jam: '11:00', keterangan: 'uji laci', nominal: 30000, dari: 'laci', oleh: 'Owner' }]));
  var W29 = { tanggal: '2026-11-29', jam: '09:00', kini: '2026-11-29T02:00:00.000Z', idUnik: W.idUnik }; var W30 = { tanggal: '2026-11-30', jam: '09:00', kini: '2026-11-30T02:00:00.000Z', idUnik: W.idUnik };
  var jejak = function (R) { return ((R.dokumen || []).filter(function (x) { return x.koleksi === 'aturanToko' && x.data.id === 'koreksiPatokan'; })[0] || {}).data; };
  var R = ruSusunBatal('pengeluaranHarian', 'ut1-brk', 'Salah catat', W29); var J1 = jejak(R); var e1 = J1 && J1.daftar[J1.daftar.length - 1];
  cek('T1 batal uang keluar BRANKAS 27 Nov 10:00: kiriman memuat aturanToko/koreksiPatokan SATU entri {id = id batal, arah batal, tanggalDok, jamDok, ubah brankas +80.000, pada}', !R.tolak && J1 && J1.daftar.length === 1
    && e1.id === R.dokumen[0].data.id && e1.arah === 'batal' && e1.tanggalDok === '2026-11-27' && e1.jamDok === '10:00' && J(e1.ubah) === J({ brankas: 80000 }) && e1.pada === W29.kini
    && J(R.dokumen.map(function (x) { return x.koleksi; })) === J(['bukuHapus', 'pengaturan', 'aturanToko']), R.tolak || R.dokumen);
  var Rl = ruSusunBatal('pengeluaranHarian', 'ut1-laci', 'Salah catat', W29);
  cek('T1 batal uang keluar LACI: tanpa jejak koreksi patokan (laci = hitungan fisik, pembetulannya di selisih / patokan laci)', !Rl.tolak && !jejak(Rl), Rl.tolak || Rl.dokumen);
  terap(R); var P = ruSusunPulih(R.dokumen[0].data.id, W30); var J2 = jejak(P); var e2 = J2 && J2.daftar[J2.daftar.length - 1];
  cek('T1 pulihkan: entri BALIK ditambahkan (arah pulih, ubah brankas −80.000), entri batal dibawa', !P.tolak && J2 && J2.daftar.length === 2 && J2.daftar[0].arah === 'batal' && e2.arah === 'pulih' && J(e2.ubah) === J({ brankas: -80000 }) && e2.pada === W30.kini, P.tolak || J2);
  terap(P); var R2 = ruSusunBatal('pengeluaranHarian', 'ut1-brk', 'Salah catat lagi', W30); terap(R2); var H = ruSusunHapusPermanen(R2.dokumen[0].data.id);
  cek('T1 hapus permanen tidak menyentuh jejak koreksi patokan (hanya baris bukuHapus)', !H.tolak && !(H.dokumen || []).length && J(H.hapus) === J([{ koleksi: 'bukuHapus', id: R2.dokumen[0].data.id }]), H);
  Object.keys(simpan).forEach(function (k) { pasok(k, simpan[k]); });
})();
// ---------- paket A (UK-1, UK-2): batal & pulih uang memakai penyusun koreksi bersama — waktu SEBENARNYA penutupan, hari tanpa tutup, patokan hasil hitungan ----------
(function () {
  var simpan = {}; ['pengaturan', 'pengeluaranHarian', 'tutupHari', 'bukuHapus'].forEach(function (k) { simpan[k] = cacheMentah(cacheDari(k)).slice(); });
  var Wn = { tanggal: '2026-11-30', jam: '10:00', kini: '2026-11-30T03:00:00.000Z', idUnik: W.idUnik };
  var hk = function (i, tgl, jam, n, dari) { return { id: i, kategori: 'toko', untuk: 'toko', tanggal: tgl, jam: jam, keterangan: 'uji ' + i, nominal: n, dari: dari || 'laci', oleh: 'Owner' }; };
  var td = function (tgl, jam, sel, x) { return Object.assign({ id: tgl, tanggal: tgl, jam: jam, selisih: sel, selisihLaci: sel, kasSeharusnya: 900000, kasFisikLaci: 900000 + sel, sistemBaru: true, aturanSusulan: 2 }, x || {}); };
  var dT = function (R, id) { return (R.dokumen || []).filter(function (x) { return x.koleksi === 'tutupHari' && x.data.id === id; }).map(function (x) { return x.data; })[0]; };
  var dP = function (R) { return (R.dokumen || []).filter(function (x) { return x.koleksi === 'pengaturan'; }).map(function (x) { return x.data; })[0]; };
  var mulai = function (tutup, titik, catat) { pasok('tutupHari', tutup); pasok('pengaturan', titik ? [titik] : []); pasok('pengeluaranHarian', simpan.pengeluaranHarian.concat(catat)); pasok('bukuHapus', simpan.bukuHapus); };
  // UK-1: tutup 15 Nov ditulis 16 Nov 00:32 memuat uang keluar laci 15 Nov 14:00
  mulai([td('2026-11-15', '00:32', 100000)], null, [hk('ua-1', '2026-11-15', '14:00', 100000)]);
  var R1 = ruSusunBatal('pengeluaranHarian', 'ua-1', 'Salah catat', Wn); var t1 = dT(R1, '2026-11-15') || {};
  cek('UK-1 tutup 15 Nov jam 00:32 MEMUAT uang keluar 14:00: kiriman [bukuHapus, tutupHari], selisih +100.000 → 0, geser −100.000, arsip koreksi.tutup bertanggal 15 Nov', !R1.tolak && J(R1.dokumen.map(function (x) { return x.koleksi; })) === J(['bukuHapus', 'tutupHari'])
    && t1.selisih === 0 && t1.selisihLaci === 0 && t1.koreksiBatal[0].geser === -100000 && t1.koreksiBatal[0].tanggalTutup === '2026-11-15' && t1.koreksiBatal[0].jamTutup === '00:32' && R1.dokumen[0].data.koreksi.tutup.tanggal === '2026-11-15'
    && /jam 00:32 \(16 Nov dini hari\)/.test(R1.patch.kabar), R1.tolak || [R1.dokumen, R1.patch.kabar]);
  terap(R1); var P1 = ruSusunPulih(R1.dokumen[0].data.id, Wn); terap(P1);
  cek('UK-1 pulihkan: selisih 15 Nov kembali +100.000', !P1.tolak && ambilTutupHari().find(function (d) { return d.id === '2026-11-15'; }).selisih === 100000, P1.tolak || ambilTutupHari());
  // tutup ulang 21:00 → 00:40, catatan 22:00 → tutup 00:40 (dokumen)
  mulai([td('2026-11-15', '00:40', 40000, { riwayat: [td('2026-11-15', '21:00', -5000)] })], null, [hk('ua-2', '2026-11-15', '22:00', 40000)]);
  var R2 = ruSusunBatal('pengeluaranHarian', 'ua-2', 'Salah catat', Wn); var t2 = dT(R2, '2026-11-15') || {};
  cek('UK-1 tutup ulang 21:00 → 00:40: uang keluar 22:00 membetulkan tutup 00:40 (dokumen), tutup 21:00 (riwayat) tidak', !R2.tolak && t2.selisih === 0 && t2.riwayat[0].selisih === -5000, R2.tolak || t2);
  // UK-2 (a): 20 & 21 Nov tidak ditutup → tutup 22 Nov
  mulai([td('2026-11-19', '22:00', 0), td('2026-11-22', '22:00', 100000)], null, [hk('ua-3', '2026-11-20', '10:00', 100000)]);
  var R3 = ruSusunBatal('pengeluaranHarian', 'ua-3', 'Salah catat', Wn); var t3 = dT(R3, '2026-11-22') || {};
  cek('UK-2 (a) uang keluar 20 Nov, 20 & 21 Nov tidak ditutup: tutup 22 Nov dibetulkan +100.000 → 0, tutup 19 Nov tidak', !R3.tolak && t3.selisih === 0 && !dT(R3, '2026-11-19'), R3.tolak || R3.dokumen);
  terap(R3); var P3 = ruSusunPulih(R3.dokumen[0].data.id, Wn); terap(P3);
  cek('UK-2 (d) pulihkan (a): selisih 22 Nov kembali +100.000', !P3.tolak && ambilTutupHari().find(function (d) { return d.id === '2026-11-22'; }).selisih === 100000, P3.tolak);
  // UK-2 (b): dicatat sesudah tutup 19 Nov 22:00 → tutup 20 Nov
  mulai([td('2026-11-19', '22:00', 0), td('2026-11-20', '22:00', 100000)], null, [hk('ua-4', '2026-11-19', '23:00', 100000)]);
  var R4 = ruSusunBatal('pengeluaranHarian', 'ua-4', 'Salah catat', Wn); var t4 = dT(R4, '2026-11-20') || {};
  cek('UK-2 (b) uang keluar 19 Nov 23:00 sesudah tutup 22:00: tutup 20 Nov dibetulkan, tutup 19 Nov tidak; kalimat "dicatat sesudah tutup"', !R4.tolak && t4.selisih === 0 && !dT(R4, '2026-11-19') && /dicatat sesudah tutup 19 Nov 2026 22:00/.test(R4.patch.kabar), R4.tolak || [R4.dokumen, R4.patch.kabar]);
  // UK-2 (c): Catat isi brankas sesudah catatan, belum ada tutup sesudahnya → patokan laci (hitungan) dibetulkan
  mulai([td('2026-11-19', '22:00', 0, { titik: { laci: 900000, brankas: 2000000, rekening: 0, amplop: 0 } })], { id: 'titikKas', tanggal: '2026-11-19', laci: 900000, brankas: 2000000, rekening: 0, amplop: 0, diubahPada: '2026-11-19T15:00:00.000Z' }, [hk('ua-5', '2026-11-19', '23:00', 100000)]);
  var CI = susunTitikBrankas('2.000.000', { tanggal: '2026-11-20', jam: '09:00', kini: '2026-11-20T02:00:00.000Z', idUnik: W.idUnik }); terap(CI); var tCI = ambilTitikKas();
  var R5 = ruSusunBatal('pengeluaranHarian', 'ua-5', 'Salah catat', Wn); var p5 = dP(R5) || {};
  cek('UK-2 (c) Catat isi brankas sesudah catatan (patokan laci = hitungan), belum ada tutup sesudahnya: patokan laci +100.000, tanpa tutupHari', !CI.tolak && !R5.tolak && !(R5.dokumen || []).some(function (x) { return x.koleksi === 'tutupHari'; })
    && p5.laci === tCI.laci + 100000 && p5.brankas === tCI.brankas && R5.dokumen[0].data.koreksi.titik.laci === 100000, [CI.tolak, R5.tolak || R5.dokumen, tCI]);
  terap(R5); var P5 = ruSusunPulih(R5.dokumen[0].data.id, Wn); terap(P5);
  cek('UK-2 (d) pulihkan (c): patokan laci kembali', !P5.tolak && ambilTitikKas().laci === tCI.laci, P5.tolak || ambilTitikKas());
  // jendela tablet: uang keluar laci 22:05 sesudah hitungan tablet 21:00, tutup 23:00, tutup berikutnya 27 Nov
  var tab = td('2026-11-26', '23:00', -20000, { kasFisikLaci: 880000, kasSeharusnya: 900000, kasAwalBesokLaci: 880000, titik: { laci: 880000, brankas: 0, rekening: 0, amplop: 0 }, dariTablet: { id: 'hl-y', oleh: 'Penjaga', jam: '21:00', hitung: 960000, sesudah: -80000, amankan: 0, tglTulis: '2026-11-26' } });
  mulai([tab, td('2026-11-27', '22:00', 80000)], null, [hk('ua-6', '2026-11-26', '22:05', 80000)]);
  var R6 = ruSusunBatal('pengeluaranHarian', 'ua-6', 'Salah catat', Wn); var t26 = dT(R6, '2026-11-26') || {}; var t27 = dT(R6, '2026-11-27') || {};
  cek('UK-2 jendela tablet: selisih 26 Nov TETAP, laci saat ditutup & dibawa ke besok +80.000; tutup 27 Nov dibetulkan +80.000 → 0', !R6.tolak && t26.selisih === -20000 && t26.kasFisikLaci === 960000 && t26.kasAwalBesokLaci === 960000 && t26.titik.laci === 960000
    && t26.dariTablet.sesudah === 0 && t27.selisih === 0, R6.tolak || [t26, t27]);
  // bentuk dokumen DATA TOKO 22 Nov (sebelum paket ini, dariTablet tanpa tglTulis): laci dihitung di tablet 23 Nov 02:35, tutup 02:38 — uang keluar laci 22 Nov
  // 15:00 sudah ada di hitungan itu, jadi selisih 22 Nov yang dibetulkan (bukan laci dibawa ke besok + lebih palsu di tutup 23 Nov)
  var tab22 = td('2026-11-22', '02:38', 50000, { kasFisikLaci: 950000, kasSeharusnya: 900000, kasAwalBesokLaci: 950000, titik: { laci: 950000, brankas: 0, rekening: 0, amplop: 0 }, aturanSusulan: undefined,
    dariTablet: { id: 'hl-z', oleh: 'Penjaga', jam: '02:35', hitung: 950000, sesudah: 0, amankan: 0 } });
  mulai([tab22, td('2026-11-23', '23:00', 0)], null, [hk('ua-7', '2026-11-22', '15:00', 50000)]);
  var R7 = ruSusunBatal('pengeluaranHarian', 'ua-7', 'Salah catat', Wn); var t22 = dT(R7, '2026-11-22') || {};
  cek('UK-2 dokumen lama 22 Nov (hitung tablet 02:35 = 23 Nov dini hari, tanpa tglTulis): batal uang keluar 22 Nov 15:00 membetulkan selisih 22 Nov +50.000 → 0; laci dibawa ke besok tetap; tutup 23 Nov tidak disentuh',
    !R7.tolak && t22.selisih === 0 && t22.kasFisikLaci === 950000 && t22.kasAwalBesokLaci === 950000 && t22.titik.laci === 950000 && !dT(R7, '2026-11-23') && !t22.koreksiBatal[0].jendela
    && !/dihitung di tablet/.test(R7.patch.kabar), R7.tolak || [t22, dT(R7, '2026-11-23'), R7.patch.kabar]);
  terap(R7); var P7 = ruSusunPulih(R7.dokumen[0].data.id, Wn); terap(P7); var t22p = ambilTutupHari().find(function (d) { return d.id === '2026-11-22'; }) || {};
  cek('UK-2 dokumen lama 22 Nov: pulihkan mengembalikan selisih 22 Nov +50.000, laci dibawa ke besok tetap', !P7.tolak && t22p.selisih === 50000 && t22p.kasAwalBesokLaci === 950000, P7.tolak || t22p);
  Object.keys(simpan).forEach(function (k) { pasok(k, simpan[k]); });
})();
print(J(hasil));
"""


def baca_semua():
    return dict((b, open(os.path.join(AKAR, b), encoding='utf-8').read()) for b in list(dict.fromkeys(MODUL + STATIS)))


def rakit(t):
    isi = lambda m: t[m] if m in t else open(os.path.join(AKAR, m), encoding='utf-8').read()
    return '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(isi(m)) for m in bundel_baru.lengkapi(MODUL)])


def tampilan(t):
    """Panel Menu dijalankan ASLI di jsc: gambarRiwayat dipotong dari menu.js, h/esc dari inti/dom.js (keduanya hanya string), RU = fungsi logika di bundel."""
    M = t[MN]; i = M.find('  function gambarRiwayat(s, tab) {'); j = M.find('  function gambarPengingat(', i)
    if i < 0 or j < 0: return "cek('tampilan: gambarRiwayat ada di menu.js', false);"
    D = open(os.path.join(AKAR, 'baru/js/inti/dom.js'), encoding='utf-8').read(); a = D.find('export const esc'); b = D.find('export const mentah')
    dom = D[a:b].replace('export ', '')
    return ("(function () {\n" + dom + "\nvar RU = { RU_ALASAN: RU_ALASAN, ruDaftar: ruDaftar, ruOrang: ruOrang, ruPeriksa: ruPeriksa, ruDibatalkan: ruDibatalkan };\n"
            "var kini = function () { return new Date('2026-09-19T12:00:00'); };\n" + M[i:j] + r"""
try {
  var g1 = gambarRiwayat({ ruHari: '2026-09-19', ruSaring: '', ruBuka: 'pengeluaranHarian|ru-h3', ruAlasan: 'Salah catat', yakinRu: 'b:pengeluaranHarian|ru-h3' }, 'uang').html;
  cek('tampilan Uang: baris catatan + tombol Batalkan, alasan, akibat, ketukan kedua', /data-aksi="ruBuka" data-k-ru="pengeluaranHarian\|ru-h3"/.test(g1) && /KETUK LAGI · BATALKAN/.test(g1)
    && /data-aksi="ruAlasan" data-a="Salah catat"/.test(g1) && /data-ketik="ruAlasanKetik"/.test(g1) && /data-k="ru-buka"/.test(g1) && !/undefined|NaN|\[object/.test(g1), g1.slice(0, 600));
  var g0 = gambarRiwayat({ ruHari: '', ruSaring: '', ruBuka: null, ruAlasan: '', yakinRu: null }, 'uang').html;
  cek('tampilan Uang tanpa hari pilihan = hari ini (19 Sep), tanpa tombol "hari ini"', /data-aksi="ruGeser" data-d="1"/.test(g0) && !/data-d="0"/.test(g0) && !/undefined|NaN/.test(g0), g0.slice(0, 300));
  var g2 = gambarRiwayat({ yakinRu: 'h:bh-lama' }, 'batal').html;
  cek('tampilan Dibatalkan: baris arsip + Pulihkan (batal uang) + Hapus permanen (ketukan kedua)', /data-aksi="ruPulih"/.test(g2) && /data-aksi="ruHapus" data-id="bh-lama"/.test(g2)
    && /KETUK LAGI · hapus permanen/.test(g2) && !/undefined|NaN|\[object/.test(g2), g2.slice(0, 600));
} catch (e) { cek('tampilan: gambarRiwayat jalan tanpa galat', false, String(e && e.stack || e)); }
})();
""")


def tampilan2(t):
    """Upah & tagihan (23 Nov 2026): baris slip & tagihan di panel ASLI — tombol Batalkan, alasan, akibat (hari kerja kembali belum dibayar), tanpa undefined."""
    M = t[MN]; i = M.find('  function gambarRiwayat(s, tab) {'); j = M.find('  function gambarPengingat(', i)
    if i < 0 or j < 0: return "cek('tampilan upah: gambarRiwayat ada di menu.js', false);"
    D = open(os.path.join(AKAR, 'baru/js/inti/dom.js'), encoding='utf-8').read(); a = D.find('export const esc'); b = D.find('export const mentah')
    return ("(function () {\n" + D[a:b].replace('export ', '') + "\nvar RU = { RU_ALASAN: RU_ALASAN, ruDaftar: ruDaftar, ruOrang: ruOrang, ruPeriksa: ruPeriksa, ruDibatalkan: ruDibatalkan };\n"
            "var kini = function () { return new Date('2026-09-19T12:00:00'); };\n" + M[i:j] + r"""
try {
  var k3 = 'slipUpah|' + String(BU3.slip.id);
  var g3 = gambarRiwayat({ ruHari: '2026-09-19', ruSaring: '', ruBuka: k3, ruAlasan: 'Salah catat', yakinRu: null }, 'uang').html;
  cek('tampilan upah: baris Upah bertombol Batalkan, akibat "belum dibayar" tergambar; baris tagihan bertombol Batalkan', g3.indexOf('data-k-ru="' + k3 + '"') >= 0 && /belum dibayar/.test(g3)
    && /data-k-ru="biayaBulanan\|2026-09\|listrik"/.test(g3) && /Tagihan Listrik/.test(g3) && !/undefined|NaN|\[object/.test(g3), g3.slice(0, 900));
  var g4 = gambarRiwayat({ yakinRu: null }, 'batal').html;
  cek('tampilan Dibatalkan: arsip upah & tagihan bertombol Pulihkan', g4.indexOf('data-id="' + RS1b.dokumen[0].data.id + '"') >= 0 && g4.indexOf('data-id="' + RL2.dokumen[0].data.id + '"') >= 0 && !/undefined|NaN|\[object/.test(g4), g4.slice(0, 600));
} catch (e) { cek('tampilan upah: gambarRiwayat jalan tanpa galat', false, String(e && e.stack || e)); }
})();
""")


def jalankan(t):
    js = UB.JAM_TETAP + rakit(t) + '\nvar KOTAK = ' + json.dumps(kotak()) + ';\n' + SKENARIO.replace('/*TAMPILAN*/', tampilan(t)).replace('/*TAMPILAN2*/', tampilan2(t))
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    keluar = (r.stdout or '').strip().split('\n')[-1] if r.stdout else ''
    if r.returncode != 0 or not keluar.startswith('['): return [{'nama': 'jsc jalan', 'ok': False, 'ket': ((r.stderr or '') + (r.stdout or ''))[-1500:]}]
    return json.loads(keluar)


def periksa_statis(t):
    c = []; ok = lambda n, x, k='': c.append({'nama': 'statis: ' + n, 'ok': bool(x), 'ket': k})
    M = t[MN]
    ok('Menu: panel Riwayat & batal (Uang · Dibatalkan) hanya untuk owner', "riwayat: [['uang', 'Uang'], ['barang', 'Barang'], ['setelan', 'Setelan & harga'], ['batal', 'Dibatalkan']]" in M and "s.sistem === 'riwayat' ? gambarRiwayat(s, tab)" in M)
    ok('Menu: batal = alasan + ketukan kedua; pulihkan; hapus permanen = ketukan kedua', 'data-aksi="ruBatal"' in M and 'data-aksi="ruPulih"' in M and 'data-aksi="ruHapus"' in M
       and "(brg ? RB.rbSusunBatal : RU.ruSusunBatal)(" in M and ": RU.ruSusunPulih)(id, waktu())" in M and "RU.ruSusunHapusPermanen(" in M and 'yakinRu' in M)
    ok('Menu laci Toko ini: baris Riwayat & batal', "baris('riwayat'," in t[ML] and "sistem: 'riwayat'" in t[ML])
    ok('index.html memuat riwayat-uang-logika (modulepreload)', '<link rel="modulepreload" href="js/layar/riwayat-uang-logika.js">' in t[IDX])
    ok('logika riwayat tidak menulis sendiri', not re.search(r'tulisDokumen|setDoc|writeBatch|import .*firebase', t[RUL]))
    return c


ASAP = r"""
var hasil = []; var J = JSON.stringify;
var cacheDari = function (k) { return (KOLEKSI.find(function (x) { return x.nama === k; }) || {}).cache; };
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
var terap = function (r) {
  (r.hapus || []).forEach(function (x) { pasok(x.koleksi, cacheMentah(cacheDari(x.koleksi)).filter(function (d) { return String(d.id) !== String(x.id); })); });
  (r.dokumen || []).forEach(function (x) { var a = cacheMentah(cacheDari(x.koleksi)).slice(); var i = a.findIndex(function (d) { return String(d.id) === String(x.data.id); }); if (i >= 0) a[i] = x.data; else a.push(x.data); pasok(x.koleksi, a); });
};
var KOL = ['pengeluaranHarian', 'pindahUang', 'kasbonMutasi', 'utangOwnerMutasi', 'modalOwner', 'amplopLaba', 'utangPemasokMutasi', 'piutangMutasi', 'tutupHari', 'pengaturan', 'persetujuan', 'bukuHapus',
  'biayaBulanan', 'slipUpah'];   // 23 Nov 2026: upah & tagihan bulanan ikut bolak-balik
var BUANG = { koreksiBatal: 1, diubahPada: 1, dipasangPada: 1 };
// paket A (UK-3): patokan kas yang dikoreksi menulis jam pasangnya EKSPLISIT (dipasangPada) — yang dinilai = JAM PASANG patokan (wtPasangDari), wajib sama persis
// urutan kunci di dalam peta (tanggalBayarGaji, dariPos, …) tidak berarti — disusun ulang di semua tingkat; urutan larik (rincianGaji) TETAP dinilai
var rapi = function (v) { if (Array.isArray(v)) return v.map(rapi); if (v && typeof v === 'object') { var o = {}; Object.keys(v).sort().forEach(function (f) { o[f] = rapi(v[f]); }); return o; } return v; };
var potret = function () { return J(KOL.map(function (k) { return cacheMentah(cacheDari(k)).map(function (d) { var o = {}; Object.keys(d).sort().forEach(function (f) { if (!BUANG[f]) o[f] = rapi(d[f]); }); if (k === 'pengaturan' && String(d.id) === 'titikKas') o.__pasang = wtPasangDari(d); return o; })
  .sort(function (a, b) { return String(a.id).localeCompare(String(b.id)); }); })); };
var samar = function (t) { return String(t).replace(/^Kasbon .*? ini /, 'Kasbon (nama) ini ').slice(0, 60); };   // keluaran tanpa nama orang
var hari = {}; KOL.slice(0, 8).concat(['slipUpah']).forEach(function (k) { cacheMentah(cacheDari(k)).forEach(function (d) { if (d.tanggal) hari[String(d.tanggal).slice(0, 10)] = 1; }); });
cacheMentah(cacheDari('biayaBulanan')).forEach(function (d) { var p = d.tanggalBayarPos || {}; Object.keys(p).forEach(function (k) { if (p[k]) hari[String(p[k]).slice(0, 10)] = 1; }); if (d.tanggalBayar) hari[String(d.tanggalBayar).slice(0, 10)] = 1; });
var H = Object.keys(hari).sort(); var perKol = {}; var baris = 0, bisa = 0, galat = [], bolak = 0, tolakSusun = {}, tertutup = 0;
H.forEach(function (iso) {
  var D; try { D = ruDaftar(iso, ''); } catch (e) { galat.push(iso + ' ruDaftar: ' + e); return; }
  D.forEach(function (b) { baris++; if (!b.bisa) return; bisa++;
    try {
      var P = ruPeriksa(b.koleksi, b.id); if (P.tolak) { tolakSusun[samar(P.tolak)] = (tolakSusun[samar(P.tolak)] || 0) + 1; return; }
      var awal = potret(); var R = ruSusunBatal(b.koleksi, b.id, 'asap', { tanggal: '2026-12-31', jam: '23:00', kini: '2026-12-31T16:00:00.000Z', idUnik: function () { return 'asap-' + b.kunci; } });
      if (R.tolak) { tolakSusun[samar(R.tolak)] = (tolakSusun[samar(R.tolak)] || 0) + 1; return; }
      if ((R.dokumen || []).some(function (x) { return x.koleksi === 'tutupHari'; })) tertutup++;
      terap(R); var Pl = ruSusunPulih(R.dokumen[0].data.id, { tanggal: '2026-12-31', jam: '23:01', kini: '2026-12-31T16:01:00.000Z', idUnik: function () { return 'x'; } });
      if (Pl.tolak) { galat.push(b.kunci + ' pulih ditolak: ' + Pl.tolak); return; }
      terap(Pl); if (potret() !== awal) galat.push(b.kunci + ' batal → pulihkan TIDAK kembali persis'); else { bolak++; perKol[b.koleksi] = (perKol[b.koleksi] || 0) + 1; }
    } catch (e) { galat.push(b.kunci + ': ' + (e && e.stack || e)); }
  });
});
var DB; try { DB = ruDibatalkan().length; } catch (e) { galat.push('ruDibatalkan: ' + e); }
print(J({ hari: H.length, baris: baris, bisa: bisa, bolak: bolak, tertutup: tertutup, tolak: tolakSusun, dibatalkan: DB, perKol: perKol, galat: galat.slice(0, 8), nGalat: galat.length }));
"""


def asap(t):
    """Data toko asli (cadangan lokal di _privat/ atau _arsip-mockup/, tidak pernah di git): tiap catatan uang yang bisa dibatalkan → batal lalu pulihkan wajib kembali PERSIS
    (abaikan jejak koreksiBatal & cap diubahPada). Hanya dihitung di cache uji — tidak menulis apa pun."""
    import glob
    cad = sorted(glob.glob(os.path.join(AKAR, 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '_arsip-mockup', 'backup-batch-*.json')), key=os.path.basename)
    if not cad: return [], None
    c = json.load(open(cad[-1], encoding='utf-8'))
    js = UB.JAM_TETAP + rakit(t) + '\nvar CAD = ' + json.dumps(c) + ';\n' + ASAP
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    keluar = (r.stdout or '').strip().split('\n')[-1] if r.stdout else ''
    if r.returncode != 0 or not keluar.startswith('{'): return [{'nama': 'asap data toko: jsc jalan', 'ok': False, 'ket': ((r.stderr or '') + (r.stdout or ''))[-1500:]}], None
    h = json.loads(keluar)
    return [{'nama': 'asap data toko: semua catatan uang tergambar & batal → pulihkan kembali persis', 'ok': h['nGalat'] == 0 and h['bolak'] > 0, 'ket': h['galat']}], (os.path.basename(cad[-1]), h)


def periksa(t, diam=False):
    c = jalankan(t) + periksa_statis(t)
    g = [x for x in c if not x['ok']]
    if not diam:
        for x in c: print(('✓ ' if x['ok'] else '✗ ') + x['nama'] + ('' if x['ok'] else ' → ' + str(x['ket'])[:700]))
        print('RIWAYAT & BATAL UANG: %d lulus · %d gagal' % (len(c) - len(g), len(g)))
        a, info = asap(t)
        for x in a: print(('✓ ' if x['ok'] else '✗ ') + x['nama'] + ('' if x['ok'] else ' → ' + str(x['ket'])[:900]))
        g = g + [x for x in a if not x['ok']]
        if info:
            for x in []: print(('✓ ' if x['ok'] else '✗ ') + x['nama'] + ('' if x['ok'] else ' → ' + str(x['ket'])[:900]))
            n, h = info
            print('ASAP DATA TOKO (%s): %d hari · %d catatan uang · %d bisa dibatalkan · %d bolak-balik persis (%d menyentuh hari tertutup) · ditolak: %s · Dibatalkan %s · bolak-balik per koleksi: %s'
                  % (n, h['hari'], h['baris'], h['bisa'], h['bolak'], h['tertutup'], json.dumps(h['tolak'], ensure_ascii=False), h['dibatalkan'], json.dumps(h.get('perKol', {}))))
    return g


def main():
    t = baca_semua()
    if '--kontrol' in sys.argv:
        R = t[RUL]
        rusak = [
            ('hari tertutup: selisih malam itu tidak dibetulkan (laba kena dua kali)', WT, t[WT].replace("        if (lama === null) out.akibat.push(", "        if (true) out.akibat.push(")),
            ('selisih digeser ke arah yang salah', RUL, R.replace("const ubah = {}; RU_TEMPAT.forEach((k) => { ubah[k] = arah < 0 ? -(e[k] || 0) : (e[k] || 0); });", "const ubah = {}; RU_TEMPAT.forEach((k) => { ubah[k] = arah < 0 ? (e[k] || 0) : -(e[k] || 0); });")),
            ('patokan rekening tidak dibetulkan', WT, t[WT].replace("  if (lain.length && wtDalamPatokan(K)) {", "  if (false) {")),
            ('T1: jejak koreksi patokan tidak ditulis', WT, t[WT].replace("  if (jejakP) { out.dokumen.push(", "  if (false) { out.dokumen.push(")),
            ('T1: jejak koreksi patokan menimpa entri lama', WT, t[WT].replace("daftar: wtJejakPatokan().concat([jejakP])", "daftar: [jejakP]")),
            ('UK-3: patokan dikoreksi tanpa dipasangPada (jam pasang ikut cap ulang, catatan susulan hilang)', WT, t[WT].replace("pasang ? { dipasangPada: pasang } : {}, T.diubahPada ?", "{}, T.diubahPada ?")),
            ('patokan dibetulkan tanpa memajukan diubahPada (salinan perangkat lama menang)', WT, t[WT].replace("T.diubahPada ? { diubahPada: isFinite(ms) ? new Date(ms + 1).toISOString() : T.diubahPada } : {});", "{});")),
            ('biaya admin tertinggal saat pindah uang dibatalkan', RUL, R.replace("if (koleksi === 'pindahUang' && String(h.dariPindah || '') === sid) out.push", "if (false) out.push")),
            ('ambilan amplop tertinggal', RUL, R.replace("ambilAmplopLaba().forEach((a) => { if (String(a.id) === 'amk-' + sid) out.push", "ambilAmplopLaba().forEach((a) => { if (false) out.push")),
            ('pasangan pinjaman tertinggal', RUL, R.replace("if (koleksi === 'utangOwnerMutasi' && k.pinjaman) ambilModalOwner()", "if (false) ambilModalOwner()")),
            ('kasbon boleh jadi minus', RUL, R.replace("if (sisa - ruN(kb.data.nominal) < -0.5) return", "if (false) return")),
            ('titipan tablet tetap disetujui', RUL, R.replace("tt.map((p) => ({ koleksi: 'persetujuan', data: Object.assign({}, p, { status: 'ditolak',", "[].map((p) => ({ koleksi: 'persetujuan', data: Object.assign({}, p, { status: 'ditolak',")),
            ('potongan QRIS tutup hari boleh dibatalkan di sini', RUL, R.replace("if (koleksi === 'pengeluaranHarian' && (d.mdr || /^mdr-/.test(id))) return", "if (false) return")),
            ('pembayaran bersama nota boleh dibatalkan di sini', RUL, R.replace("if (koleksi === 'piutangMutasi' && (d.notaTrxId || d.dariNota)) return", "if (false) return")),
            ('pulihkan tidak membalik selisih', RUL, R.replace("Object.assign(ruKosong(), x.efek || {}), +1, String(x.id), kini, K[0].koleksi);", "ruKosong(), +1, String(x.id), kini, K[0].koleksi);")),
            ('pulihkan boleh dua kali', RUL, R.replace("if (ruCari(d.koleksi, d.data.id)) return { tolak:", "if (false) return { tolak:")),
            ('bulan terkunci boleh dibatalkan', RUL, R.replace("for (const x of K) { const k = tolakKunci(x.koleksi, x.data, 'bulan itu sudah dikunci — catatan tidak bisa dibatalkan lagi') || tolakBukuDitutup(x.data, 'catatan tidak dibatalkan lagi'); if (k) return { tolak: k }; }", "")),
            # gladi ulang 23 Nov 2026 (K-B): tahun yang sudah ditutup buku
            ('tahun ditutup: batal pindah uang 2026 diterima (patokan kas 31 Des ditulis ulang)', RUL, R.replace(" || tolakBukuDitutup(x.data, 'catatan tidak dibatalkan lagi'); if (k) return { tolak: k }; }", "; if (k) return { tolak: k }; }")),
            ('tahun ditutup: tombol Batalkan tetap hidup', RUL, R.replace("const sebab = ruBukanTangan(koleksi, d) || tolakBukuDitutup(d, 'tidak dibatalkan lagi');", "const sebab = ruBukanTangan(koleksi, d);")),
            ('tahun ditutup: pulihkan ke tahun yang sudah ditutup diterima', RUL, R.replace(" || tolakBukuDitutup(d.data, 'catatannya tidak dipulihkan lagi'); if (k) return { tolak: k };", "; if (k) return { tolak: k };")),
            ('tahun ditutup: tombol Pulihkan tetap tampil', RUL, R.replace("bisaPulih: salinan && !ditutup,", "bisaPulih: salinan,")),
            ('penjaga tahun ditutup memakai tahun yang salah (2027 ikut ditolak)', TK, t[TK].replace("&& tahunDitutup(t) ?", "&& (tahunDitutup(t) || tahunDitutup(String(Number(t.slice(0, 4)) - 1))) ?")),
            ('batal tanpa alasan', RUL, R.replace("if (!a) return { tolak: 'Membatalkan butuh alasan' };", "")),
            # upah & tagihan bulanan (owner 23 Nov 2026)
            ('upah: potongan kasbon slip tertinggal di buku', RUL, R.replace("hapus: [{ koleksi: 'slipUpah', id: String(s.id) }].concat(kb ? [{ koleksi: 'kasbonMutasi', id: String(kb.id) }] : []),", "hapus: [{ koleksi: 'slipUpah', id: String(s.id) }],")),
            ('upah: slip lama boleh dibatalkan selagi ada slip sesudahnya', RUL, R.replace("    if (sesudah) return 'ada slip upah", "    if (false) return 'ada slip upah")),
            ('upah: baris gaji tetap di biaya bulanan', RUL, R.replace("d.rincianGaji = d.rincianGaji.filter((r) => r.nama !== kunci); ruHitungGaji(d);", "ruHitungGaji(d);")),
            ('upah: hari tertutup tidak dibetulkan', RUL, R.replace("const R = ruKoreksiDari(s, e, -1, idBatal, w.kini, 'slipUpah'); const kunci = String(s.kunci);", "const R = ruKoreksiDari(s, ruKosong(), -1, idBatal, w.kini, 'slipUpah'); const kunci = String(s.kunci);")),
            ('UK-1: teks jam satu tanggal — tutup 00:32 tidak ketemu', WT, t[WT].replace("    if (!(P.tanggal > tgl || P.saat >= wtSaatCatatan(tgl, jam))) { out.sebelum = P; continue; }", "    if (P.tanggal !== tgl || !(P.jam >= jam)) { if (P.tanggal === tgl) out.sebelum = P; continue; }")),
            ('UK-2: hanya tutup bertanggal sama yang dicari (hari tanpa tutup / sesudah tutup tidak membetulkan apa pun)', WT, t[WT].replace("    if (!(P.tanggal > tgl || P.saat >= wtSaatCatatan(tgl, jam))) { out.sebelum = P; continue; }", "    if (P.tanggal !== tgl || P.saat < wtSaatCatatan(tgl, jam)) { if (P.tanggal === tgl) out.sebelum = P; continue; }")),
            ('UK-2 (c): patokan hasil hitungan tidak dibetulkan lacinya', WT, t[WT].replace("      } else if (wtDalamPatokan(K)) patokan.laci = U.laci;", "      } else if (false) patokan.laci = U.laci;")),
            ('UK-2: jendela hitungan tablet tidak dikenali', WT, t[WT].replace("      out.lewat.push(P); continue;\n", "")),
            ('UK-2: dokumen tutup lama tanpa dariTablet.tglTulis dianggap dihitung di hari tutupnya (hitungan lewat tengah malam jadi jendela tablet)', WT, t[WT].replace("String(dt.tglTulis || wtSaatTutup(P.tanggal, jt).slice(0, 10))", "String(dt.tglTulis || P.tanggal)")),
            ('upah: pengaruh slip lupa potongan kasbon (selisih malam itu salah)', RUL, R.replace("  return kb ? ruJumlah(e, ruEfek('kasbonMutasi', kb)) : e;", "  return e;")),
            ('upah: pulihkan walau hari kerjanya sudah dibayar lagi', RUL, R.replace("    if (lain) return { tolak: 'Hari kerja '", "    if (false) return { tolak: 'Hari kerja '")),
            ('upah: pulihkan menaruh baris gaji di ujung (urutan berubah)', RUL, R.replace("d.rincianGaji = sisa.slice(0, i).concat([b.baris], sisa.slice(i));", "d.rincianGaji = sisa.concat([b.baris]);")),
            ('upah: potongan kasbon slip boleh dibatalkan sendiri', RUL, R.replace("  if (koleksi === 'kasbonMutasi' && String(d.caraBayar || '') === RU_DIPOTONG) return", "  if (false) return")),
            ('upah: bulan terkunci boleh dibatalkan', RUL, R.replace("const k = tolakKunci(x.koleksi, x.data, 'bulan itu sudah dikunci — upah tidak bisa dibatalkan lagi') ||", "const k =")),
            ('upah: tahun ditutup tetap bertombol', RUL, R.replace("const sebab = ruSlipDitutup(s, 'tidak dibatalkan lagi') || ruSebabSlip(s);", "const sebab = ruSebabSlip(s);")),
            ('tagihan: pos lain bulan itu ikut dikosongkan', RUL, R.replace("const d = ruPetaPos(T.dok); d[T.pos] = 0;", "const d = ruPetaPos(T.dok); POS_BIAYA_BULANAN.forEach((q) => { d[q.kunci] = 0; });")),
            ('tagihan: tanggal bayar tertinggal', RUL, R.replace("const peta = Object.assign({}, d.tanggalBayarPos); delete peta[T.pos];", "const peta = Object.assign({}, d.tanggalBayarPos);")),
            ('tagihan tanpa jam: hari tertutup tidak dibetulkan', RUL, R.replace("const ruKepalaPos = (T) => ({ tanggal: T.tanggal, jam: T.jam, id: 0, ids: [wtIdTagihan(T.bulan, T.pos)] });", "const ruKepalaPos = (T) => ({ tanggal: T.tanggal, jam: T.jam || '23:59', id: 0, ids: [wtIdTagihan(T.bulan, T.pos)] });")),
            ('tagihan: pulihkan walau sudah dibayar lagi', RUL, R.replace("if (kini && ruN(kini[b.pos]) > 0 && ruTglPos(kini, b.pos)) return", "if (false) return")),
            ('tagihan/upah: tempat uang diabaikan (semua dianggap laci)', RUL, R.replace("ingatGerakanKas().forEach((r) => { if (r.id || !cocok(r)) return; const k = tempatnya(r);", "ingatGerakanKas().forEach((r) => { if (r.id || !cocok(r)) return; const k = 'laci';")),
            ('tagihan: tahun ditutup tetap bisa dipulihkan', RUL, R.replace("|| bagian.map((b) => tolakBukuDitutup({ bulan: b && b.bulan }, 'catatannya tidak dipulihkan lagi') || tolakBukuDitutup({ tanggal: b && b.tanggalBayar }, 'catatannya tidak dipulihkan lagi')).find(Boolean) || '';", "|| '';")
             .replace("|| ruPosDitutup(b.bulan, b.tanggalBayar, 'catatannya tidak dipulihkan lagi');\n  if (k) return { tolak: k };", ";\n  if (k) return { tolak: k };")),
            # paket B (2 Des 2026, UP-1): kunci baris gaji pembayaran kedua hari yang sama
            ('UP-1: kunci baris gaji tidak membaca salinan slip yang dibatalkan (pulihkan bertabrakan)', UPL, t[UPL].replace("  (cacheMentah('bukuHapus') || []).forEach((x) => {", "  [].forEach((x) => {")),
            ('UP-1: kunci baris gaji selalu nama + tanggal (pembayaran kedua menimpa yang pertama)', UPL, t[UPL].replace("  if (!pakai.has(dasar)) return dasar;", "  return dasar;")),
            ('bayar tagihan tanpa jam bayar', 'baru/js/layar/uang-logika.js', t['baru/js/layar/uang-logika.js'].replace("  if (w.jam) data.jamBayarPos = ", "  if (false) data.jamBayarPos = ")),
            ('tombol Batalkan tidak tergambar', MN, t[MN].replace('data-aksi="ruBuka" data-k-ru=', 'data-k-ru=')),
            ('panel memakai nama yang tidak ada (layar jatuh)', MN, t[MN].replace("{ daftar: RU.ruDaftar, orang: RU.ruOrang, periksa: RU.ruPeriksa }", "{ daftar: RU.ruDaftarX, orang: RU.ruOrang, periksa: RU.ruPeriksa }")),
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
