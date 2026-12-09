#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_kas_rekening.py — KAS & REKENING (owner 26 Nov 2026, sensus ulang 26 Nov bagian 1c: A35 · A37 · A55 · A84 · A134 · B86 · B128). KOTAK PASIR (nama & angka
CONTOH, bukan angka toko), jsc saja, TANPA peramban. Jam dikunci Kamis 26 Nov 2026 15:00 WIB.
  KK kas kecil: batas per catatan & sehari (tegas >), nota wajib mulai notaMin, tanpa nota = alasan, foto wajib = setelan; hanya untuk toko/karyawan dari LACI;
     setelan menumpang aturanToko/uangKeluar (kolom lain DIBAWA, dua arah); tandai nota catatan yang sudah tersimpan; titipan tablet ditandai.
  ST setor ke bank: bawaan batas 20 jt · sisakan 10 jt; tombol rutin brankas → rekening; pengingat hanya bila brankas > batas; setelan tidak menghapus kolom lain.
  BK buku kas harian semua tempat: awal = akhir kemarin, akhir = patokan terbaru + gerakan + catatan sesudah tutup; tiap tempat MENUTUP (awal + gerak + beda = akhir),
     beda laci = selisih tutup hari; hari ini empat tempat = kas mesin.
  CR cocok rekening: baris rekening dari sumber yang sama dengan saldoKantong (Σ = gerakan rekening — penjaga identitas); QRIS satu nota satu baris; centang per
     bulan (kolom lain dibawa); berkas CSV & teks bebas; cocok persis & QRIS gabung (dipotong MDR); hasil cocok tersimpan, titik kas TIDAK ditulis; bawaan cocok
     sebelumnya; bentuk berkas diingat; riwayat setelan melewati dokumen cocokRek-; pengingat setor & cocok bulanan.
  ASAP: cadangan toko lokal (bila ada) — buku kas 14 hari terakhir menutup tiap tempat, identitas baris rekening, kas kecil & cocok rekening tidak galat.

    python3 alat-uji/uji_kas_rekening.py            → N lulus · 0 gagal
    python3 alat-uji/uji_kas_rekening.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_uang_baru, uji_kunci_periode  # noqa: E402
import uji_periksa_sesudah as PS  # noqa: E402   (perangkat layar Uang ASLI di jsc: MODUL_LAYAR + awal skrip LAYAR S6)
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
UG = 'baru/js/layar/uang-logika.js'; KR = 'baru/js/layar/kas-rekening-logika.js'; RS = 'baru/js/data/riwayat-setelan.js'; WT = 'baru/js/layar/waktu-tutup-logika.js'
MODUL = list(dict.fromkeys(uji_uang_baru.MODUL + [KR, RS]))
SUMBER = {'uang': 'baru/js/layar/uang.js', 'laporan': 'baru/js/layar/laporan.js', 'dasbor': 'baru/js/layar/dasbor.js', 'dasborL': 'baru/js/layar/dasbor-logika.js', 'app': 'baru/js/app.js',
          'index': 'baru/index.html', 'pages': '.github/workflows/pages.yml', 'baca': 'baru/BACA-DULU.md', 'sistem': 'baru/js/layar/sistem-logika.js', 'tutup': 'baru/js/layar/tutup-hari-logika.js',
          'jual': 'baru/js/layar/jual.js', 'rules': 'firestore.rules', 'kr': KR}
JAM = "var __KINI = new Date('2026-11-26T15:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"

KOTAK = {
  'penjualan': [
    {'id': 1001, 'tanggal': '2026-11-25', 'jam': '09:00', 'caraBayar': 'Tunai', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 25, 'hargaTotal': 400000, 'hppTotalSaatJual': 350000, 'trxId': 't1'},
    {'id': 1002, 'tanggal': '2026-11-25', 'jam': '10:00', 'caraBayar': 'QRIS', 'jenis': 'kemasan', 'namaProduk': 'Kembang', 'ukuranKemasan': 5, 'jumlahUnit': 2, 'totalKg': 10, 'hargaTotal': 200000, 'hppTotalSaatJual': 180000, 'trxId': 'q1'},
    {'id': 1003, 'tanggal': '2026-11-25', 'jam': '10:00', 'caraBayar': 'QRIS', 'jenis': 'kemasan', 'namaProduk': 'Kembang', 'ukuranKemasan': 5, 'jumlahUnit': 1, 'totalKg': 5, 'hargaTotal': 100000, 'hppTotalSaatJual': 90000, 'trxId': 'q1'},
    {'id': 1004, 'tanggal': '2026-11-25', 'jam': '11:00', 'caraBayar': 'QRIS', 'jenis': 'literan', 'merkSumber': 'Angsa', 'jumlahLiter': 3, 'totalKg': 2.4, 'hargaTotal': 50000, 'hppTotalSaatJual': 40000, 'trxId': 'q2'},
    {'id': 1005, 'tanggal': '2026-11-25', 'jam': '21:30', 'caraBayar': 'Tunai', 'jenis': 'literan', 'merkSumber': 'Angsa', 'jumlahLiter': 2, 'totalKg': 1.6, 'hargaTotal': 30000, 'hppTotalSaatJual': 25000, 'trxId': 't2'},
    {'id': 1006, 'tanggal': '2026-11-26', 'jam': '10:00', 'caraBayar': 'Transfer', 'namaPelanggan': 'Warung Contoh', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 50, 'hargaTotal': 750000, 'hppTotalSaatJual': 700000, 'trxId': 'tf1'},
    {'id': 1007, 'tanggal': '2026-11-26', 'jam': '11:30', 'caraBayar': 'Tunai', 'jenis': 'literan', 'merkSumber': 'Angsa', 'jumlahLiter': 12, 'totalKg': 9.6, 'hargaTotal': 200000, 'hppTotalSaatJual': 170000, 'trxId': 't3'},
  ],
  'piutangMutasi': [{'id': 2001, 'tanggal': '2026-11-26', 'jam': '11:00', 'tipe': 'bayar', 'namaPelanggan': 'Bu Contoh', 'nominal': 120000, 'caraBayar': 'QRIS'},
                    {'id': 2000, 'tanggal': '2026-11-10', 'jam': '09:00', 'tipe': 'saldoAwal', 'namaPelanggan': 'Bu Contoh', 'nominal': 120000}],
  'pengeluaranHarian': [
    {'id': 'mdr-2026-11-25', 'tanggal': '2026-11-25', 'jam': '21:00', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'Potongan QRIS (MDR) · 2 nota · perkiraan', 'nominal': 4000, 'dari': 'rekening', 'mdr': True},
    {'id': 3001, 'tanggal': '2026-11-25', 'jam': '12:00', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'Tali & plastik', 'nominal': 95000, 'dari': 'laci', 'nota': 'ada'},
    {'id': 3002, 'tanggal': '2026-11-26', 'jam': '09:30', 'kategori': 'toko', 'untuk': 'karyawan', 'keterangan': 'Kopi', 'nominal': 20000, 'dari': 'laci'},
    {'id': 3003, 'tanggal': '2026-11-26', 'jam': '09:40', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'Bensin antar — dari tablet', 'nominal': 80000, 'dari': 'laci', 'oleh': 'Ben'},
    {'id': 3004, 'tanggal': '2026-11-26', 'jam': '09:50', 'kategori': 'toko', 'untuk': 'toko', 'keterangan': 'Galon', 'nominal': 60000, 'dari': 'brankas'},
  ],
  'pindahUang': [{'id': 'pd-2026-11-25', 'tanggal': '2026-11-25', 'jam': '21:00', 'dari': 'laci', 'ke': 'brankas', 'nominal': 500000, 'alasan': 'Amankan laci (tutup hari)', 'biayaAdmin': 0}],
  'amplopLaba': [{'id': 'am-2026-11-25', 'tanggal': '2026-11-25', 'jam': '21:00', 'tipe': 'setor', 'nominal': 10000, 'catatan': 'Sisihan tutup hari'}],
  'tutupHari': [
    {'id': '2026-11-24', 'tanggal': '2026-11-24', 'jam': '21:00', 'selisihLaci': 0, 'diubahPada': '2026-11-24T14:00:00.000Z', 'sistemBaru': True, 'titik': {'laci': 1000000, 'brankas': 25000000, 'rekening': 2000000, 'amplop': 300000}},
    {'id': '2026-11-25', 'tanggal': '2026-11-25', 'jam': '21:00', 'selisihLaci': -5000, 'diubahPada': '2026-11-25T14:00:00.000Z', 'sistemBaru': True, 'titik': {'laci': 790000, 'brankas': 25500000, 'rekening': 2346000, 'amplop': 310000}}],
  'pengaturan': [{'id': 'titikKas', 'tanggal': '2026-11-25', 'laci': 790000, 'brankas': 25500000, 'rekening': 2346000, 'amplop': 310000, 'diubahPada': '2026-11-25T14:00:00.000Z'}],
  'aturanToko': [{'id': 'uangKeluar', 'perluToko': [{'nama': 'Bensin antar', 'biasa': 0}, {'nama': 'Tali & plastik', 'biasa': 0}], 'perluKaryawan': [{'nama': 'Kopi', 'biasa': 20000}], 'perluPribadi': [], 'bulanan': [], 'aman': 0, 'alasan': ['Mendesak keluarga']}],
}
SETOR = {'id': 'st1', 'tanggal': '2026-11-26', 'jam': '12:00', 'dari': 'brankas', 'ke': 'rekening', 'nominal': 15000000, 'alasan': 'Setor ke bank', 'biayaAdmin': 0}
CSV = ('Tanggal,Keterangan,Debet,Kredit,Saldo\n'
       '25/11/2026,"PENCAIRAN GOPAY, MERCHANT",,"346.000,00","2.346.000,00"\n'
       '26/11/2026,TRSF E-BANKING CR DARI CONTOH,,"750.000,00","3.096.000,00"\n'
       '26/11/2026,QRIS BON,,"120.000,00","3.216.000,00"\n'
       '26/11/2026,SETORAN TUNAI,,"15.000.000,00","18.216.000,00"\n'
       '26/11/2026,BIAYA ADM,"2.500,00",,"18.213.500,00"\n'
       '26/11/2026,TARIK PRIBADI,"500.000,00",,"17.713.500,00"\n')
TEKS = ('26/11 TRSF E-BANKING CR 750.000,00 3.096.000,00\n'
        '26/11 BIAYA ADM 2.500,00 DB 18.213.500,00\n'
        'catatan tanpa angka\n'
        '26/11 BARIS TANPA ARAH 1.000,00\n')

SKENARIO = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
var J = function (x) { return JSON.stringify(x); };
var KINI = new Date('2026-11-26T15:00:00+07:00'); var nId = 900000;
var W = { tanggal: '2026-11-26', jam: '15:00', kini: '2026-11-26T08:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
__dom['jualKarungBerat'] = { value: '50' };
var K0 = JSON.parse(J(KOTAK)); Object.keys(K0).forEach(function (n) { pasok(n, K0[n]); }); setelSumber('cadangan', 'kotak pasir');
var atur = function (extra) { pasok('aturanToko', JSON.parse(J(KOTAK.aturanToko)).concat(extra || [])); };
var pindah = function (extra) { pasok('pindahUang', JSON.parse(J(KOTAK.pindahUang)).concat(extra || [])); };
var keluar = function (extra) { pasok('pengeluaranHarian', JSON.parse(J(KOTAK.pengeluaranHarian)).concat(extra || [])); };
var dokAtur = function (r, id) { return (r.dokumen || []).filter(function (x) { return x.koleksi === 'aturanToko' && x.data.id === id; }).map(function (x) { return x.data; })[0] || null; };

// ==================== KK · KAS KECIL ====================
var A0 = aturKasKecil();
ok('KK: bawaan 150.000 per catatan · 300.000 sehari · nota mulai 50.000 · foto tidak wajib', A0.batasCatatan === 150000 && A0.batasHari === 300000 && A0.notaMin === 50000 && A0.fotoWajib === false && !A0.dariOwner, J(A0));
ok('KK: kena = toko/karyawan dari laci; brankas, MDR, tagihan bulanan, dompet, pribadi TIDAK', ksKena({ kategori: 'toko', dari: 'laci' }) && ksKena({ kategori: 'toko' }) && !ksKena({ kategori: 'toko', dari: 'brankas' }) && !ksKena({ kategori: 'toko', dari: 'rekening', mdr: true })
  && !ksKena({ kategori: 'toko', dari: 'laci', keterangan: 'Air (bulanan)' }) && !ksKena({ kategori: 'tokoDompet' }) && !ksKena({ kategori: 'owner', dari: 'laci' }) && !ksKena({ kategori: 'toko', dari: 'laci', dariPindah: 'x' }));
ok('KK: terpakai hari ini = kopi 20.000 + bensin tablet 80.000 (galon dari brankas tidak)', ksTerpakai('2026-11-26') === 100000, ksTerpakai('2026-11-26'));
var P1 = ksPeriksa(150000, '2026-11-26'), P2 = ksPeriksa(150001, '2026-11-26'), P3 = ksPeriksa(140000, '2026-11-26'), P4 = ksPeriksa(200001, '2026-11-26');
ok('KK: batas per catatan TEGAS > (150.000 boleh, 150.001 lewat)', !P1.lewatCatatan && P2.lewatCatatan && /per catatan/.test(P2.teks), J([P1, P2]));
ok('KK: batas sehari: 100.000 + 140.000 = 240.000 aman; + 200.001 = 300.001 lewat', !P3.lewatHari && P3.sesudah === 240000 && P4.lewatHari && P4.sesudah === 300001 && /lewat batas sehari/.test(P4.teks), J([P3, P4]));
ok('KK: nota wajib mulai 50.000 (≥)', ksPeriksa(50000, '2026-11-26').perluNota && !ksPeriksa(49999, '2026-11-26').perluNota);
var D = { untuk: 'toko', dari: 'laci', perlu: 'Bensin antar', ketik: '60000', catatan: '' };
ok('KK: 60.000 dari laci tanpa tanda nota DITOLAK', /ada nota/.test(String(susunKeluar(D, W, null).tolak)), J(susunKeluar(D, W, null)));
ok('KK: "tanpa nota" tanpa alasan DITOLAK', /tulis alasannya/.test(String(susunKeluar(Object.assign({}, D, { nota: 'tanpa' }), W, null).tolak)));
var R1 = susunKeluar(Object.assign({}, D, { nota: 'tanpa', alasanNota: 'warung tidak kasih nota' }), W, null); var d1 = R1.dokumen && R1.dokumen[0].data;
ok('KK: tanpa nota + alasan → pengeluaranHarian bertanda nota tanpa + alasanNota; kabar menyebut kas kecil', d1 && d1.nota === 'tanpa' && d1.alasanNota === 'warung tidak kasih nota' && d1.dari === 'laci' && !d1.fotoNota && /kas kecil hari ini Rp160\.000 dari Rp300\.000/.test(R1.patch.kabar), J(R1));
var R2 = susunKeluar(Object.assign({}, D, { nota: 'ada' }), W, null);
ok('KK: nota ADA, foto tidak wajib → boleh tanpa foto', R2.dokumen && R2.dokumen[0].data.nota === 'ada' && !R2.dokumen[0].data.fotoNota, J(R2));
ok('KK: di bawah notaMin tidak ditanya nota; kolom nota tidak ditulis', (function () { var r = susunKeluar(Object.assign({}, D, { ketik: '30000' }), W, null); return r.dokumen && r.dokumen[0].data.nota === undefined; })());
var DL = Object.assign({}, D, { ketik: '200001', nota: 'ada' });
ok('KK: lewat batas tanpa alasan DITOLAK (kalimat menyebut batasnya)', /Lewat batas kas kecil per catatan Rp150\.000/.test(String(susunKeluar(DL, W, null).tolak)), J(susunKeluar(DL, W, null)));
var R3 = susunKeluar(Object.assign({}, DL, { alasanKas: 'ganti ban motor antar' }), W, null);
ok('KK: lewat batas + alasan → tersimpan dengan alasanKasKecil', R3.dokumen && R3.dokumen[0].data.alasanKasKecil === 'ganti ban motor antar', J(R3));
ok('KK: dari BRANKAS / untuk PRIBADI / dari DOMPET bukan kas kecil (tanpa syarat nota)', (function () { var a = susunKeluar(Object.assign({}, D, { dari: 'brankas' }), W, null), b = hitungKeluar({ untuk: 'pribadi', dari: 'laci', perlu: 'Belanja dapur', ketik: '60000' }, KINI), c = susunKeluar(Object.assign({}, D, { dari: 'dompet' }), W, null);
  return a.dokumen && c.dokumen && b.ks === null && a.dokumen[0].data.nota === undefined && c.dokumen[0].data.nota === undefined; })());
// setelan kas kecil — menumpang aturanToko/uangKeluar, kolom lain DIBAWA
var SK = susunAturKasKecil({ batasCatatan: '100.000', batasHari: '250000', notaMin: '25000', fotoWajib: true }, W); var dk = dokAtur(SK, 'uangKeluar');
ok('KK: simpan setelan kas kecil membawa keperluan & batas aman lama', dk && dk.kasKecil.batasCatatan === 100000 && dk.kasKecil.batasHari === 250000 && dk.kasKecil.notaMin === 25000 && dk.kasKecil.fotoWajib === true && dk.perluToko.length === 2 && dk.perluKaryawan[0].nama === 'Kopi', J(dk));
ok('KK: per catatan > sehari DITOLAK; angka minus / ngawur DITOLAK; kosong = 0 = mati', /lebih besar dari batas sehari/.test(String(susunAturKasKecil({ batasCatatan: '400000', batasHari: '300000' }, W).tolak)) && !!susunAturKasKecil({ batasCatatan: '-5' }, W).tolak
  && dokAtur(susunAturKasKecil({ batasCatatan: '', batasHari: '', notaMin: '' }, W), 'uangKeluar').kasKecil.batasHari === 0);
terapkanKeCache(SK.dokumen);
var A1 = aturKasKecil(); ok('KK: setelan owner terbaca (dariOwner)', A1.batasCatatan === 100000 && A1.fotoWajib && A1.dariOwner, J(A1));
var SA = susunAturKeluar({ perluToko: [{ nama: 'Bensin antar', biasa: '' }], perluKaryawan: [{ nama: 'Kopi', biasa: '20000' }], perluPribadi: [], bulanan: [], aman: '', alasan: ['Mendesak keluarga'] }, W);
ok('KK: simpan aturan uang keluar TIDAK menghapus setelan kas kecil', dokAtur(SA, 'uangKeluar').kasKecil && dokAtur(SA, 'uangKeluar').kasKecil.batasCatatan === 100000, J(dokAtur(SA, 'uangKeluar')));
var DF = Object.assign({}, D, { ketik: '60000', nota: 'ada' });
ok('KK: foto WAJIB → nota ada tanpa foto DITOLAK', /Foto notanya dulu/.test(String(susunKeluar(DF, W, null).tolak)), J(susunKeluar(DF, W, null)));
var R4 = susunKeluar(Object.assign({}, DF, { fotoSiap: true, idDok: 777001, fotoId: 'f-1' }), W, null);
ok('KK: foto siap → id catatan = id yang dipesan untuk foto, fotoNota [id foto]', R4.dokumen && R4.dokumen[0].data.id === 777001 && J(R4.dokumen[0].data.fotoNota) === '["f-1"]' && /\+ foto/.test(R4.patch.kabar), J(R4));
ok('KK: "tanpa nota" tetap boleh walau foto wajib (alasan wajib)', !!susunKeluar(Object.assign({}, DF, { nota: 'tanpa', alasanNota: 'pasar' }), W, null).dokumen);
// catatan yang sudah tersimpan (titipan tablet 80.000 tanpa tanda) — ditandai sesudahnya
var KH = ksHari('2026-11-26');
ok('KK: ringkasan hari: terpakai 100.000 · sisa 150.000 dari batas 250.000 · 1 catatan notanya belum beres (bensin tablet)', KH.terpakai === 100000 && KH.sisa === 150000 && KH.nNotaKurang === 1 && /1 catatan notanya belum beres/.test(KH.teks), J(KH));
ok('KK: buku hari ini menyebut nota yang kurang per baris', (function () { var r = bukuKeluar('2026-11-26').rows.find(function (x) { return x.id === '3003'; }); return r && r.ks && r.notaKurang === 'nota belum ditandai'; })());
ok('KK: tandai ADA tanpa foto padahal foto wajib DITOLAK', /Foto nota diwajibkan/.test(String(susunTandaNota('3003', 'ada', '', null, W).tolak)));
var TN = susunTandaNota('3003', 'ada', '', 'f-9', W); var dn = TN.dokumen && TN.dokumen[0].data;
ok('KK: tandai ADA + foto → salinan catatan utuh + nota + fotoNota, catatan lain tidak disentuh', dn && dn.koleksi === undefined && TN.dokumen[0].koleksi === 'pengeluaranHarian' && dn.id === 3003 && dn.nominal === 80000 && dn.oleh === 'Ben' && dn.nota === 'ada' && J(dn.fotoNota) === '["f-9"]', J(TN));
ok('KK: tandai TANPA butuh alasan; catatan tak dikenal ditolak', /alasannya/.test(String(susunTandaNota('3003', 'tanpa', '', null, W).tolak)) && /tidak ditemukan/.test(String(susunTandaNota('xx', 'ada', '', 'f', W).tolak)));
terapkanKeCache(TN.dokumen); ok('KK: sesudah ditandai, tidak ada nota yang kurang', ksHari('2026-11-26').nNotaKurang === 0, J(ksHari('2026-11-26')));
pasok('persetujuan', [{ id: 'tt9', tindakan: 'uangKeluar', status: 'menunggu', jenis: 'toko', nominal: 200000, tanggal: '2026-11-26', jam: '14:00', dari: 'Ben', mintaUid: 'u', teks: 'ban' }]);
ok('KK: titipan tablet untuk toko yang membuat sehari lewat batas DITANDAI (sebelum disetujui)', (function () { var t = titipanKeluar().find(function (x) { return x.id === 'tt9'; }); return t && t.ks && t.ks.lewatHari && t.ks.perluNota; })(), J(titipanKeluar()));
pasok('persetujuan', []); keluar(); atur();
// UK-9 (perburuan bug 2 Des): uang keluar untuk toko LEWAT AMPLOP LABA bukan kas kecil laci — tidak memakan batas harian, tidak menagih nota
(function () {
  var amp0 = JSON.parse(J(KOTAK.amplopLaba));
  var RA = susunKeluar({ untuk: 'toko', dari: 'amplop', perlu: 'Servis timbangan', ketik: '250000', catatan: '' }, W, null);
  var dA = RA.dokumen && RA.dokumen.filter(function (x) { return x.koleksi === 'pengeluaranHarian'; })[0];
  ok('UK-9: biaya toko 250.000 dari amplop tidak diperiksa kas kecil; tersimpan dari laci BERTANDA lewatAmplop + amplop laba amk-', !RA.tolak && dA && dA.data.dari === 'laci' && dA.data.lewatAmplop === true && dA.data.nota === undefined
    && RA.dokumen.some(function (x) { return x.koleksi === 'amplopLaba' && x.data.id === 'amk-' + dA.data.id; }), J(RA));
  terapkanKeCache(RA.dokumen); var KA = ksHari('2026-11-26');
  ok('UK-9: sesudahnya kas kecil hari ini tetap 100.000 (kopi + bensin), nota kurang tetap 1 (bensin) — catatan amplop tidak dihitung', KA.terpakai === 100000 && KA.nNotaKurang === 1 && /Rp100\.000 dari batas Rp300\.000/.test(KA.teks), J(KA));
  ok('UK-9: buku hari ini: baris lewat amplop bukan kas kecil, tanpa "nota belum ditandai"', (function () { var r = bukuKeluar('2026-11-26').rows.find(function (x) { return x.id === String(dA.data.id); }); return r && !r.ks && r.notaKurang === ''; })());
  var R60 = susunKeluar({ untuk: 'toko', dari: 'laci', perlu: 'Bensin antar', ketik: '60000', catatan: '', nota: 'ada' }, W, null);
  ok('UK-9: uang keluar LACI 60.000 berikutnya tidak diminta alasan lewat batas (kas kecil jadi 160.000)', !R60.tolak && R60.dokumen && /kas kecil hari ini Rp160\.000/.test(R60.patch.kabar), J(R60));
  ok('UK-9: penanda lewatAmplop sendiri cukup (ksKena)', !ksKena({ kategori: 'toko', dari: 'laci', lewatAmplop: true, id: 'x-tanpa-amplop' }) && ksKena({ kategori: 'toko', dari: 'laci', id: 'x-tanpa-amplop' }));
  // catatan amplop LAMA (sebelum tanda lewatAmplop) dikenali dari pasangan amplopLaba 'amk-' + id
  keluar([{ id: 'lama-amp', tanggal: '2026-11-26', jam: '13:00', kategori: 'toko', untuk: 'toko', keterangan: 'Servis timbangan', nominal: 250000, dari: 'laci' }]);
  pasok('amplopLaba', amp0.concat([{ id: 'amk-lama-amp', tanggal: '2026-11-26', jam: '13:00', tipe: 'ambil', nominal: 250000, ke: 'laci', untuk: 'lama-amp', catatan: 'Biaya toko — Servis timbangan' }]));
  var KL = ksHari('2026-11-26');
  ok('UK-9: catatan amplop lama tanpa tanda (pasangan amk- ada) juga bukan kas kecil', KL.terpakai === 100000 && KL.nNotaKurang === 1 && !ksKena(ambilPengeluaranHarian().find(function (h) { return h.id === 'lama-amp'; })), J(KL));
  pasok('amplopLaba', amp0); keluar();
})();

// ==================== ST · SETOR KE BANK ====================
var AP = aturPindah(); var SG = ugSetor();
ok('ST: bawaan batas 20.000.000 · sisakan 10.000.000', AP.setorBatas === 20000000 && AP.setorSisa === 10000000, J(AP));
ok('ST: brankas 25.440.000 (25.500.000 − galon 60.000 dari brankas) > batas → lewat, setor 15.440.000; belum pernah setor', SG.ada && SG.lewat && SG.n === 15440000 && SG.brankas === 25440000 && SG.terakhir === null && /lewat batas Rp20\.000\.000/.test(SG.teks), J(SG));
var RT = rutinPindah().daftar.find(function (r) { return r.id === 'setor'; });
ok('ST: tombol rutin Setor ke bank = brankas → rekening, sisakan 10 jt, alasan "Setor ke bank"', RT && RT.dari === 'brankas' && RT.ke === 'rekening' && RT.n === 15440000 && RT.bisa && RT.alasan === 'Setor ke bank', J(RT));
var PS = susunPindah({ dari: RT.dari, ke: RT.ke, ketik: String(RT.n), alasan: RT.alasan, adminI: -1 }, W);
ok('ST: rutin ditulis sebagai pindahUang biasa (jumlah uang toko tetap)', PS.dokumen && PS.dokumen.length === 1 && PS.dokumen[0].data.ke === 'rekening' && PS.dokumen[0].data.nominal === 15440000, J(PS));
var KP0 = khSumberPengingat(KINI); ok('ST: pengingat setor muncul hari ini (brankas lewat batas)', KP0.some(function (p) { return p.jenis === 'setor' && p.jatuh === '2026-11-26' && p.n === 15440000; }), J(KP0));
pindah([SETOR]); var SG2 = ugSetor();
ok('ST: sesudah setor 15 jt brankas 10.440.000 → tidak lewat; setoran terakhir disebut', SG2.ada && !SG2.lewat && SG2.brankas === 10440000 && SG2.terakhir && SG2.terakhir.n === 15000000 && !khSumberPengingat(KINI).some(function (p) { return p.jenis === 'setor'; }), J(SG2));
var SPx = susunAturPindah({ jaga: '400000', alasan: ['Setor ke bank'], setorBatas: '30.000.000', setorSisa: '5000000' }, W); var dp = dokAtur(SPx, 'pindahUang');
ok('ST: simpan aturan pindah menyimpan batas & sisakan; kolom lama dokumen dibawa', dp && dp.setorBatas === 30000000 && dp.setorSisa === 5000000 && dp.jaga === 400000, J(dp));
ok('ST: sisakan ≥ batas DITOLAK; 0 = pengingat mati', /harus di bawah batas/.test(String(susunAturPindah({ jaga: '0', alasan: ['x'], setorBatas: '1000', setorSisa: '1000' }, W).tolak)) && (function () { atur([{ id: 'pindahUang', jaga: 500000, alasan: ['x'], setorBatas: 0, setorSisa: 0 }]); pindah(); var x = ugSetor(); atur(); return !x.nyala && !x.lewat; })());
atur([{ id: 'pindahUang', jaga: 500000, alasan: ['x'], lainLama: 'tetap' }]); ok('ST: kolom asing di dokumen pindahUang lama DIBAWA saat simpan', dokAtur(susunAturPindah({ jaga: '500000', alasan: ['x'] }, W), 'pindahUang').lainLama === 'tetap'); atur(); pindah([SETOR]);

// ==================== BK · BUKU KAS HARIAN SEMUA TEMPAT ====================
var P25 = khPosisi('2026-11-25');
ok('BK: akhir 25 Nov = hitungan tutup hari 25 + nota tunai 21.30 yang dicatat SESUDAH tutup (laci 820.000)', P25.ada && P25.laci === 820000 && P25.brankas === 25500000 && P25.rekening === 2346000 && P25.amplop === 310000 && P25.susulan.laci === 30000, J(P25));
var B25 = khBukuHari('2026-11-25', KINI); var t25 = function (k) { return B25.tempat.find(function (x) { return x.id === k; }); };
ok('BK: 25 Nov laci: awal 1.000.000 + masuk 430.000 − keluar 95.000 − pindah 510.000 → beda −5.000 = selisih tutup hari → akhir 820.000',
  t25('laci').awal === 1000000 && t25('laci').masuk === 430000 && t25('laci').keluar === 95000 && t25('laci').pindahKeluar === 510000 && t25('laci').beda === -5000 && /selisih hitungan laci/.test(t25('laci').sebab) && t25('laci').akhir === 820000, J(t25('laci')));
ok('BK: 25 Nov rekening: 2.000.000 + QRIS 350.000 − potongan 4.000 = 2.346.000, beda 0; brankas +500.000; amplop +10.000', t25('rekening').masuk === 350000 && t25('rekening').keluar === 4000 && t25('rekening').beda === 0 && t25('brankas').pindahMasuk === 500000 && t25('brankas').beda === 0 && t25('amplop').pindahMasuk === 10000 && t25('amplop').beda === 0, J(B25.tempat));
ok('BK: TIAP tempat menutup: awal + masuk − keluar ± pindah + beda = akhir; Σ empat = jumlah', B25.tempat.every(function (x) { return Math.abs(x.awal + x.masuk - x.keluar + x.pindahMasuk - x.pindahKeluar + x.beda - x.akhir) < 0.5; }) && B25.total.akhir === 820000 + 25500000 + 2346000 + 310000 && B25.total.awal === 28300000, J(B25.total));
var B26 = khBukuHari('2026-11-26', KINI); var t26 = function (k) { return B26.tempat.find(function (x) { return x.id === k; }); };
ok('BK: hari ini laci 820.000 + 200.000 − 20.000 − 80.000 = 920.000; brankas 25.500.000 − galon 60.000 − setor 15.000.000; rekening + transfer + bon QRIS + setoran', t26('laci').akhir === 920000 && t26('brankas').akhir === 10440000 && t26('rekening').akhir === 2346000 + 750000 + 120000 + 15000000 && B26.tempat.every(function (x) { return x.beda === 0; }), J(B26.tempat));
ok('BK: hari ini empat tempat (tanpa catatan sesudah tutup) = kas mesin', B26.hariIni && B26.cocokMesin === true, J([B26.cocokMesin, saldoKantong().total, saldoKantong().mesin]));
// paket A (UK-10): malam bertutup ulang — selisih malam = dokumen + riwayat (wtSelisihMalam), satu aturan dengan laba, alarm selisih laci & jurnal
ok('BK: malam 25 Nov bertutup ulang (20.30 kurang 3.000, 21.00 kurang 2.000) — beda laci −5.000 dikenali sebagai selisih tutup hari = jumlah kedua tutup', (function () {
  var T = JSON.parse(J(KOTAK.tutupHari)); var t = T[1]; t.riwayat = [Object.assign({}, t, { jam: '20:30', selisihLaci: -3000, digantiPada: '2026-11-25T14:00:00.000Z' })]; t.selisihLaci = -2000; pasok('tutupHari', T);
  var B = khBukuHari('2026-11-25', KINI); var l = B.tempat.find(function (x) { return x.id === 'laci'; }); pasok('tutupHari', JSON.parse(J(KOTAK.tutupHari)));
  return l.beda === -5000 && /selisih hitungan laci/.test(l.sebab) && B.tutup && B.tutup.selisihLaci === -5000; })());
var B23 = khBukuHari('2026-11-23', KINI);
ok('BK: hari sebelum ada patokan → belum bisa dihitung (disebut, tidak 0)', B23.tempat.every(function (x) { return x.awal === null && x.akhir === null && x.beda === null; }) && B23.total.akhir === null && /belum ada hitungan tutup hari/.test(B23.teksAwal), J(B23));
ok('BK: patokan disetel ulang (catat isi rekening) → beda rekening DISEBUT', (function () { pasok('pengaturan', [{ id: 'titikKas', tanggal: '2026-11-26', laci: 920000, brankas: 10440000, rekening: 18000000, amplop: 310000, diubahPada: '2026-11-26T07:00:00.000Z' }]);
  var B = khBukuHari('2026-11-26', KINI); var r = B.tempat.find(function (x) { return x.id === 'rekening'; }); pasok('pengaturan', JSON.parse(J(KOTAK.pengaturan))); return r.beda === 18000000 - 18216000 && /patokan/.test(r.sebab); })());

// ==================== paket A (UK-11, uang-kas-T1): patokan dari SALINAN tutup hari — jam pasang dari jam tutup, jejak koreksi patokan, tempat yang dihitung fisik ====================
(function () {
  var simpan = { tutupHari: ambilTutupHari().slice(), pengaturan: cacheMentah('pengaturan').slice(), pengeluaranHarian: cacheMentah('harian').slice(), aturanToko: cacheMentah('aturan').slice() };
  var td = function (tgl, jam, titik, x) { return Object.assign({ id: tgl, tanggal: tgl, jam: jam, selisih: 0, selisihLaci: 0, diubahPada: new Date(tgl + 'T' + (jam < '12:00' ? '23:59' : jam) + ':00').toISOString(), sistemBaru: true, aturanSusulan: 2, titik: titik }, x || {}); };
  var tk = function (tgl, titik, x) { return Object.assign({ id: 'titikKas', tanggal: tgl }, titik, x || {}); };
  var isi = function (laci, brankas) { return { laci: laci, brankas: brankas, rekening: 1000000, amplop: 0 }; };
  var uk = function (id, tgl, jam, n, dari) { return { id: id, tanggal: tgl, jam: jam, kategori: 'toko', untuk: 'toko', keterangan: 'uji patokan', nominal: n, dari: dari }; };
  // ---- UK-11: tutup 20 Nov 21:00 (laci 500.000) + uang keluar laci 21:40 Rp30.000 dicatat SESUDAH tutup
  pasok('aturanToko', simpan.aturanToko.filter(function (d) { return d.id !== 'koreksiPatokan'; }));
  pasok('pengeluaranHarian', [uk('pk1', '2026-11-20', '21:40', 30000, 'laci')]);
  pasok('tutupHari', [td('2026-11-20', '21:00', isi(500000, 2000000)), td('2026-11-21', '21:00', isi(470000, 2000000))]); pasok('pengaturan', [tk('2026-11-21', isi(470000, 2000000), { diubahPada: '2026-11-21T14:00:30.000Z' })]);
  var a0 = khPosisi('2026-11-20');
  ok('UK-11: tutup 20 Nov 21:00 laci 500.000 + uang keluar laci 21:40 (dicatat sesudah tutup) → akhir 20 Nov laci 470.000; jam pasang salinan = jam tutup', a0.ada && a0.laci === 470000 && a0.susulan.laci === -30000 && khPatokan('2026-11-20').dipasangPada === '2026-11-20T14:00:00.000Z', J(a0));
  // dokumen tutup 20 Nov ditulis ulang 29 Nov (penjelasan selisih) — diubahPada dicap ulang
  pasok('tutupHari', [td('2026-11-20', '21:00', isi(500000, 2000000), { diubahPada: '2026-11-29T02:00:00.000Z', penjelasan: { teks: 'uji penjelasan', tanggal: '2026-11-29', jam: '09:00' } }), td('2026-11-21', '21:00', isi(470000, 2000000))]);
  var a1 = khPosisi('2026-11-20');
  ok('UK-11: sesudah dokumen tutup 20 Nov ditulis ulang (diubahPada 29 Nov), akhir 20 Nov TETAP 470.000 — catatan susulan tidak hilang; buku kas 21 Nov tidak "beda" palsu', a1.laci === 470000 && khBukuHari('2026-11-21', KINI).tempat.find(function (x) { return x.id === 'laci'; }).beda === 0, J([a1, khBukuHari('2026-11-21', KINI).tempat[0]]));
  // tutup lewat tengah malam (20 Nov jam 00:30 = 21 Nov dini hari): uang keluar 21:40 termuat hitungannya → tanpa susulan
  pasok('tutupHari', [td('2026-11-20', '00:30', isi(470000, 2000000)), td('2026-11-21', '21:00', isi(470000, 2000000))]);
  var a2 = khPosisi('2026-11-20');
  ok('UK-11: tutup 20 Nov jam 00:30 (dini hari 21 Nov) → uang keluar 21:40 sudah termuat hitungan, tanpa susulan (laci 470.000)', a2.laci === 470000 && a2.susulan.laci === 0 && khPatokan('2026-11-20').dipasangPada === '2026-11-20T17:30:00.000Z', J(a2));
  // Catat isi brankas 22 Nov 10:00 (patokan bertanggal kemarin 21 Nov), dokumen tutup 21 Nov ditulis ulang 23 Nov → patokan SEKARANG yang dipakai
  pasok('tutupHari', [td('2026-11-21', '21:00', isi(470000, 2000000), { diubahPada: '2026-11-23T02:00:00.000Z' })]);
  pasok('pengaturan', [tk('2026-11-21', isi(470000, 1500000), { diubahPada: '2026-11-22T03:00:00.000Z', dihitungPada: { laci: '2026-11-21T14:00:30.000Z', brankas: '2026-11-22T03:00:00.000Z' } })]);
  var p3 = khPatokan('2026-11-21');
  ok('UK-11: Catat isi brankas (patokan 21 Nov, dipasang 22 Nov 10:00) vs tutup 21 Nov yang ditulis ulang 23 Nov → patokan kas sekarang menang (brankas 1.500.000)', p3 && /patokan kas/.test(p3.sumber) && p3.brankas === 1500000 && khPosisi('2026-11-21').brankas === 1500000, J(p3));
  // seri: tutup hari menulis patokan & salinan pada jam yang sama — patokan sekarang (yang dikoreksi langsung) menang
  pasok('tutupHari', [td('2026-11-21', '21:00', isi(470000, 2000000))]); pasok('pengaturan', [tk('2026-11-21', isi(470000, 2080000), { diubahPada: '2026-11-21T14:00:00.000Z', dipasangPada: '2026-11-21T14:00:00.000Z' })]);
  ok('UK-11: seri (salinan & patokan dipasang 21:00 yang sama) → patokan kas sekarang menang (brankas 2.080.000, sudah dikoreksi)', khPatokan('2026-11-21').brankas === 2080000 && /patokan kas/.test(khPatokan('2026-11-21').sumber), J(khPatokan('2026-11-21')));
  // ---- uang-kas-T1: uang keluar BRANKAS 18 Nov 10:00 Rp100.000, tiga tutup hari sesudahnya (salinan memuatnya), lalu dibatalkan 21 Nov 10:00
  pasok('pengeluaranHarian', [uk('pk2', '2026-11-18', '10:00', 100000, 'brankas')]);
  pasok('tutupHari', [td('2026-11-18', '21:00', isi(500000, 1900000)), td('2026-11-19', '21:00', isi(500000, 1900000)), td('2026-11-20', '21:00', isi(500000, 1900000))]);
  pasok('pengaturan', [tk('2026-11-20', isi(500000, 1900000), { diubahPada: '2026-11-20T14:00:00.000Z' })]);
  var kepala = { tanggal: '2026-11-18', jam: '10:00', id: 'pk2', sumberJam: 'lama', nama: 'catatan ini' };
  var KB = wtSusunKoreksi(kepala, { brankas: 100000 }, { batal: 'bt-pk2', geser: 0, arah: 'batal' }, 'koreksiBatal', '2026-11-21T03:00:00.000Z');
  terapkanKeCache(KB.dokumen.concat([{ koleksi: 'pengeluaranHarian', hapus: 'pk2' }]));
  var b20 = khBukuHari('2026-11-20', KINI).tempat.find(function (x) { return x.id === 'brankas'; });
  ok('T1: batal uang keluar brankas 18 Nov sesudah tiga tutup → patokan sekarang 2.000.000; buku kas 20 Nov brankas beda 0 (tanpa "muncul +100.000"); posisi 19 Nov naik 100.000',
    !KB.tolak && ambilTitikKas().brankas === 2000000 && b20.beda === 0 && khPosisi('2026-11-19').brankas === 2000000 && khPosisi('2026-11-18').brankas === 2000000 && khPatokan('2026-11-19').koreksi.brankas === 100000, J([KB.tolak, b20, khPosisi('2026-11-19')]));
  // salinan yang dipasang SESUDAH koreksi (tutup 21 Nov 21:00) sudah dihitung tanpa catatan itu → tidak berubah
  terapkanKeCache([{ koleksi: 'tutupHari', data: td('2026-11-21', '21:00', isi(500000, 2000000)) }]);
  ok('T1: salinan tutup 21 Nov (dipasang sesudah koreksi) tidak diberi jejak — brankas 2.000.000', wtPatokanDariTutup(ambilTutupHari().find(function (d) { return d.id === '2026-11-21'; })).brankas === 2000000, J(khPatokan('2026-11-21')));
  // pulih 22 Nov 10:00 — catatan kembali; entri balik membuat salinan sebelum batal kembali, salinan antara batal & pulih ikut turun
  var KP = wtSusunKoreksi(kepala, { brankas: -100000 }, { batal: 'bt-pk2', geser: 0, arah: 'pulih' }, 'koreksiBatal', '2026-11-22T03:00:00.000Z');
  terapkanKeCache(KP.dokumen.concat([{ koleksi: 'pengeluaranHarian', data: uk('pk2', '2026-11-18', '10:00', 100000, 'brankas') }]));
  var sal = function (id) { return wtPatokanDariTutup(ambilTutupHari().find(function (d) { return d.id === id; })).brankas; };
  ok('T1: sesudah pulih semua kembali — salinan 18/19/20 Nov 1.900.000, salinan 21 Nov (antara batal & pulih) 1.900.000, patokan sekarang 1.900.000; buku kas 20 & 21 Nov brankas beda 0',
    !KP.tolak && sal('2026-11-18') === 1900000 && sal('2026-11-19') === 1900000 && sal('2026-11-20') === 1900000 && sal('2026-11-21') === 1900000 && ambilTitikKas().brankas === 1900000
    && khBukuHari('2026-11-20', KINI).tempat.find(function (x) { return x.id === 'brankas'; }).beda === 0, J([sal('2026-11-18'), sal('2026-11-21'), ambilTitikKas().brankas]));
  // Catat isi brankas DI ANTARA catatan dan koreksi (19 Nov 22:00): salinan sesudahnya & patokan sekarang = hitungan fisik, tidak digeser
  pasok('aturanToko', simpan.aturanToko.filter(function (d) { return d.id !== 'koreksiPatokan'; }));
  var hit = { brankas: '2026-11-19T15:00:00.000Z' };
  pasok('tutupHari', [td('2026-11-18', '21:00', isi(500000, 1900000)), td('2026-11-19', '21:00', isi(500000, 1900000)), td('2026-11-20', '21:00', Object.assign(isi(500000, 1950000), { dihitungPada: hit }))]);
  pasok('pengaturan', [tk('2026-11-20', isi(500000, 1950000), { diubahPada: '2026-11-20T14:00:00.000Z', dihitungPada: hit })]);
  var KC = wtSusunKoreksi(kepala, { brankas: 100000 }, { batal: 'bt-pk2b', geser: 0, arah: 'batal' }, 'koreksiBatal', '2026-11-21T03:00:00.000Z'); terapkanKeCache(KC.dokumen.concat([{ koleksi: 'pengeluaranHarian', hapus: 'pk2' }]));
  ok('T1: Catat isi brankas 19 Nov 22:00 di antara catatan & koreksi → patokan sekarang TIDAK dikoreksi (disebut), salinan 20 Nov tetap 1.950.000, salinan 19 Nov (sebelum dihitung) +100.000',
    !KC.tolak && !KC.dokumen.some(function (x) { return x.koleksi === 'pengaturan'; }) && KC.akibat.some(function (x) { return /Brankas sudah dihitung ulang sesudah catatan ini — patokannya tidak diubah/.test(x); })
    && ambilTitikKas().brankas === 1950000 && sal('2026-11-20') === 1950000 && sal('2026-11-19') === 2000000, J([KC.akibat, KC.dokumen.map(function (x) { return x.koleksi; }), sal('2026-11-20'), sal('2026-11-19')]));
  ok('T1: riwayat setelan MELEWATI aturanToko/koreksiPatokan (jejak koreksi = catatan, bukan setelan)', !rsdDicatat('aturanToko', 'koreksiPatokan', true) && rsdDicatat('aturanToko', 'rekening', true));
  pasok('tutupHari', simpan.tutupHari); pasok('pengaturan', simpan.pengaturan); pasok('pengeluaranHarian', simpan.pengeluaranHarian); pasok('aturanToko', simpan.aturanToko);
})();

// ==================== CR · COCOK REKENING ====================
var CB = crBaris('2026-11-25', '2026-11-26'); var kb = function (k) { return CB.find(function (x) { return x.kunci === k; }); };
ok('CR: QRIS satu NOTA satu baris (q1 = 2 baris penjualan 300.000), transfer, bon QRIS, potongan QRIS, setoran', CB.length === 6 && kb('n:q1').n === 300000 && kb('n:q1').jenis === 'qris' && kb('n:q2').n === 50000 && kb('n:tf1').jenis === 'transfer'
  && kb('g:2001:m').jenis === 'qris' && /Bayar bon/.test(kb('g:2001:m').ket) && kb('g:mdr-2026-11-25:k').jenis === 'mdr' && kb('g:mdr-2026-11-25:k').arah === 'keluar' && kb('p:st1:m').n === 15000000, J(CB));
var net = CB.reduce(function (a, x) { return a + (x.arah === 'masuk' ? x.n : -x.n); }, 0); var dRek = khPosisi('2026-11-26').rekening - khPosisi('2026-11-24').rekening;
ok('CR: IDENTITAS Σ baris rekening 25–26 Nov = gerakan rekening saldoKantong (16.216.000)', Math.abs(net - dRek) < 0.5 && net === 16216000, J([net, dRek]));
ok('CR: tunai, laci, brankas, amplop laci TIDAK ikut', !CB.some(function (x) { return x.kunci === 'n:t1' || x.kunci === 'g:3002:k' || x.kunci === 'p:pd-2026-11-25:k'; }));
var C1 = crSusunCentang([kb('n:q1')], true, W, 'tangan'); var dc = dokAtur(C1, 'cocokRek-2026-11');
ok('CR: centang = dokumen aturanToko/cocokRek-2026-11 { cek: { kunci: { t, cara } } }', dc && dc.bulan === '2026-11' && dc.cek['n:q1'].t === '2026-11-26' && dc.cek['n:q1'].cara === 'tangan', J(C1));
terapkanKeCache(C1.dokumen); var C2 = crSusunCentang([kb('n:q2')], true, W, 'tangan'); var dc2 = dokAtur(C2, 'cocokRek-2026-11');
ok('CR: centang kedua MEMBAWA centang lama', dc2.cek['n:q1'] && dc2.cek['n:q2'], J(dc2));
terapkanKeCache(C2.dokumen); ok('CR: crCek & crBarisCek membaca centang', !!crCek()['n:q1'] && crBarisCek('2026-11-25', '2026-11-26').filter(function (x) { return x.cek; }).length === 2);
var C3 = crSusunCentang([kb('n:q1')], false, W, 'tangan'); terapkanKeCache(C3.dokumen); ok('CR: lepas centang menghapus satu kunci saja', !crCek()['n:q1'] && !!crCek()['n:q2']);
var H0 = crHitungHasil({ tanggal: '2026-11-26', saldoBank: '18216000' }, KINI);
ok('CR: baris buku yang BELUM dicek = "ada di buku, belum ada di mutasi": bank = buku tapi 5 baris belum dicek → belum terjelaskan +16.166.000 (minta dicentang)', !H0.tolak && H0.selisih === 0 && H0.belum.length === 5 && H0.rpBelum === 16166000 && H0.sisa === 16166000 && !H0.terjelaskan, J(H0));
ok('CR: riwayat setelan MELEWATI cocokRek- (catatan), tetap mencatat aturanToko/rekening (setelan)', !rsdDicatat('aturanToko', 'cocokRek-2026-11', true) && rsdDicatat('aturanToko', 'rekening', true));
// angka & tanggal
ok('CR: rupiah 1.234.567,00 · 1,234,567.00 · Rp 50.000 · (25.000) · 2.500,00 DB · 750 CR', crAngka('1.234.567,00', '').n === 1234567 && crAngka('1,234,567.00', '').n === 1234567 && crAngka('Rp 50.000', '').n === 50000 && crAngka('(25.000)', '').tanda === -1
  && crAngka('2.500,00 DB', '').tanda === -1 && crAngka('2.500,00 DB', '').n === 2500 && crAngka('750 CR', '').tanda === 1 && crAngka('abc', '') === null && crAngka('12,5', '').n === 12.5);
ok('CR: tanggal 26/11/2026 · 2026-11-26 · 26-11-26 · 26 Nov 2026 · 26/11 (tahun bawaan) · mdy · tanggal mustahil ditolak', crTanggal('26/11/2026', 'dmy', 2026) === '2026-11-26' && crTanggal('2026-11-26', 'dmy') === '2026-11-26' && crTanggal('26-11-26', 'dmy') === '2026-11-26'
  && crTanggal('26 Nov 2026', 'dmy') === '2026-11-26' && crTanggal('26/11', 'dmy', 2026) === '2026-11-26' && crTanggal('11/26/2026', 'mdy') === '2026-11-26' && crTanggal('31/02/2026', 'dmy') === '' && crTanggal('Keterangan', 'dmy') === '');
// UK-8 (paket E): tanggal TANPA tahun yang dibaca di bulan Januari = Desember TAHUN LALU (cocok akhir Desember dikerjakan di Januari); yang ≤ hari ini tetap tahun ini
var J3 = new Date('2027-01-03T10:00:00+07:00'); var MJ = crBacaMutasi('29/12 SETOR TUNAI 1.250.000,00 CR\n30-12 BIAYA ADM 2.500,00 DB\n31 Des TRANSFER 500.000,00 DB\n02/01 SETOR 100.000,00 CR', null, J3);
ok('CR UK-8: dibaca 3 Jan 2027 — 29/12 · 30-12 · 31 Des = 2026-12-29..31, 02/01 = 2027-01-02; rentang buku 2026; tahun tertulis tidak diubah; angka tahun saja (bentuk lama) apa adanya',
  J(MJ.baris.map(function (b) { return b.tanggal; })) === J(['2026-12-29', '2026-12-30', '2026-12-31', '2027-01-02']) && crRentangBuku(MJ.baris).dari.slice(0, 4) === '2026'
  && crTanggal('29/12/2027', 'dmy', '2027-01-03') === '2027-12-29' && crTanggal('29/12', 'dmy', '2027-01-03') === '2026-12-29' && crTanggal('03/01', 'dmy', '2027-01-03') === '2027-01-03'
  && crTanggal('12/29', 'mdy', '2027-01-03') === '2026-12-29' && crTanggal('29/12', 'dmy', 2027) === '2027-12-29', J([MJ.baris.map(function (b) { return b.tanggal; }), MJ.lewat]));
ok('CR E-R4a: angka sesudah nama bulan yang = nominal (15.000 · 250.000 · 50.000,00) / jam (14:05) BUKAN tahun — tanggal terdekat ≤ hari ini; tahun 4 angka / 2 angka tertulis tetap dibaca',
  crTanggal('29 Des 15.000 CR', 'dmy', '2027-01-03') === '2026-12-29' && crTanggal('3 Jan 20.000 DB', 'dmy', '2027-01-03') === '2027-01-03' && crTanggal('29 Des 250.000 CR', 'dmy', '2027-01-03') === '2026-12-29'
  && crTanggal('29 Des 50.000,00 CR', 'dmy', '2027-01-03') === '2026-12-29' && crTanggal('29 Des, 14:05 Rp15.000', 'dmy', '2027-01-03') === '2026-12-29' && crTanggal('26 Nov 2026 50.000', 'dmy') === '2026-11-26' && crTanggal('26-Nov-26', 'dmy') === '2026-11-26'
  && J(crBacaMutasi('29 Des 15.000 CR\n31 Des 2026 TRANSFER 500.000,00 DB', null, J3).baris.map(function (b) { return b.tanggal + ':' + b.n; })) === J(['2026-12-29:15000', '2026-12-31:500000']),
  J([crTanggal('29 Des 15.000 CR', 'dmy', '2027-01-03'), crTanggal('3 Jan 20.000 DB', 'dmy', '2027-01-03'), crTanggal('29 Des 250.000 CR', 'dmy', '2027-01-03')]));
var CA = denganCacheSementara([{ koleksi: 'batchMasuk', data: { id: 'er4-tb', tanggal: '2027-01-01', jam: '00:00', pemasok: 'TUTUP BUKU 2026', stokAwal: true, tutupBuku: true, tahunDari: 2026, merkList: [] } }, { koleksi: 'tutupBukuAcara', data: { id: '2026', tahun: 2026, status: 'terkunci' } }],
  function () { return crCocokkan(MJ.baris, [], crAtur()); });
var CA0 = crCocokkan(MJ.baris, [], crAtur());
ok('CR E-R4b: sesudah tutup buku 2026, mutasi Desember tanpa pasangan dipisah ("tahun itu sudah ditutup buku") — bukan "tidak ada di buku"; sebelum tutup buku tetap "tidak ada di buku"',
  (CA.arsip || []).length === 3 && CA.mutasiSaja.length === 1 && MJ.baris[CA.mutasiSaja[0]].tanggal === '2027-01-02' && J(CA.arsipTahun) === J(['2026']) && (CA0.arsip || []).length === 0 && CA0.mutasiSaja.length === 4, J([CA.arsip, CA.mutasiSaja, CA0.mutasiSaja]));
var M = crBacaMutasi(CSV, null, KINI);
ok('CR: CSV berkepala dibaca: tanggal, keterangan (koma di dalam kutip), debet/kredit, saldo', M.mode === 'tabel' && M.baris.length === 6 && M.baris[0].tanggal === '2026-11-25' && M.baris[0].n === 346000 && M.baris[0].arah === 'masuk' && /GOPAY, MERCHANT/.test(M.baris[0].ket)
  && M.baris[4].arah === 'keluar' && M.baris[4].n === 2500 && M.baris[5].saldo === 17713500 && M.bentuk.kolom.keluar === 2 && M.bentuk.kolom.masuk === 3 && !M.lewat.length, J(M));
// UK-16 (perburuan bug 2 Des): saldo terakhir berkas = transaksi TERAKHIR menurut tanggal, berkas urut naik maupun turun (terbaru di atas)
var barCsv = CSV.split('\n').filter(Boolean); var CSVr = [barCsv[0]].concat(barCsv.slice(1).reverse()).join('\n') + '\n'; var Mr = crBacaMutasi(CSVr, null, KINI);
var Z1 = crSaldoAkhirBerkas(M.baris), Z2 = crSaldoAkhirBerkas(Mr.baris);
ok('UK-16: berkas urut naik & DIBALIK (terbaru di atas) sama-sama memberi 26 Nov saldo 17.713.500 (dibalik dulu: 25 Nov 2.346.000)', Z1 && Z1.baris.tanggal === '2026-11-26' && Z1.baris.saldo === 17713500 && Z1.arah === 'naik'
  && Z2 && Z2.baris.tanggal === '2026-11-26' && Z2.baris.saldo === 17713500 && Z2.arah === 'turun' && !Z2.urutTakTerbaca && Mr.baris[0].saldo === 17713500, J([Z1, Z2]));
ok('UK-16: berkas tanpa saldo → null (layar minta ketik saldo)', crSaldoAkhirBerkas(crBacaMutasi(TEKS, null, KINI).baris.map(function (b) { return Object.assign({}, b, { saldo: null }); })) === null && crSaldoAkhirBerkas([]) === null);
ok('UK-16: tanggal terakhir cuma satu baris → baris itu, di mana pun letaknya', (function () { var z = crSaldoAkhirBerkas([{ tanggal: '2026-11-27', n: 10, arah: 'masuk', saldo: 110 }, { tanggal: '2026-11-25', n: 5, arah: 'masuk', saldo: 100 }]); return z.baris.saldo === 110; })());
// satu hari saja (tanggal tidak bisa menolong): terbaru di atas, baris ke-2 tanpa saldo, saldo dibulatkan bank (beda 0,3)
var RB = [{ tanggal: '2026-11-26', n: 100, arah: 'keluar', saldo: 1049.8 }, { tanggal: '2026-11-26', n: 50, arah: 'masuk', saldo: null }, { tanggal: '2026-11-26', n: 100, arah: 'masuk', saldo: 1100.3 }, { tanggal: '2026-11-26', n: 1000, arah: 'masuk', saldo: 1000 }];
ok('UK-16: rantai saldo memaafkan baris tanpa saldo (tempelan PDF) & beda pembulatan ≤ 0,5 — urut turun, saldo 1.049,8', (function () { var z = crSaldoAkhirBerkas(RB); return z.arah === 'turun' && z.baris.saldo === 1049.8 && !z.urutTakTerbaca; })(), J(crSaldoAkhirBerkas(RB)));
ok('UK-16: rantai tidak terbaca → tanggal baris pertama > terakhir = urut turun', (function () { var z = crSaldoAkhirBerkas([{ tanggal: '2026-11-27', n: 1, arah: 'masuk', saldo: 500 }, { tanggal: '2026-11-27', n: 1, arah: 'masuk', saldo: 300 }, { tanggal: '2026-11-20', n: 1, arah: 'masuk', saldo: 100 }]); return z.arah === 'turun' && z.baris.saldo === 500; })());
ok('UK-16: rantai & tanggal sama-sama tidak menentukan → baris bersaldo terakhir berkas + urutTakTerbaca', (function () { var z = crSaldoAkhirBerkas([{ tanggal: '2026-11-27', n: 1, arah: 'masuk', saldo: 500 }, { tanggal: '2026-11-27', n: 1, arah: 'masuk', saldo: 300 }]); return z.arah === '' && z.urutTakTerbaca && z.baris.saldo === 300; })());
var buku = crBarisCek(crRentangBuku(M.baris).dari, crRentangBuku(M.baris).sampai); var CC = crCocokkan(M.baris, buku, crAtur());
ok('CR: cocok PERSIS transfer, bon QRIS, setoran; QRIS GABUNG pencairan 346.000 = 300.000 + 50.000 − potongan 4.000', CC.pasang.length === 4 && CC.pasang.filter(function (p) { return p.cara === 'gabung'; }).length === 1
  && J(CC.pasang.find(function (p) { return p.cara === 'gabung'; }).kunci.slice().sort()) === J(['g:mdr-2026-11-25:k', 'n:q1', 'n:q2']) && CC.mutasiSaja.length === 2 && CC.bukuSaja.length === 0, J(CC));
var tgl = {}; var pilih = []; CC.pasang.forEach(function (p) { p.kunci.forEach(function (k) { var b = buku.find(function (x) { return x.kunci === k; }); if (b && !b.cek) { pilih.push(b); tgl[k] = M.baris[p.m].tanggal; } }); });
var CT = crSusunCentang(pilih, true, W, 'berkas', tgl); terapkanKeCache(CT.dokumen);
ok('CR: terapkan dari berkas: semua baris buku 25–26 Nov tercentang, cara berkas + tanggal mutasi', crBarisCek('2026-11-25', '2026-11-26').every(function (x) { return x.cek; }) && crCek()['n:tf1'].cara === 'berkas' && crCek()['n:tf1'].m === '2026-11-26', J(crCek()));
var T2 = crBacaMutasi(TEKS, null, KINI);
ok('CR: teks bebas (salinan PDF): tanggal di depan, nominal = angka sebelum saldo, arah CR/DB; baris tanpa angka / arah DILEWATI dengan sebabnya', T2.mode === 'teks' && T2.baris.length === 2 && T2.baris[0].n === 750000 && T2.baris[0].arah === 'masuk' && T2.baris[1].arah === 'keluar' && T2.baris[1].n === 2500
  && T2.lewat.some(function (x) { return /arah/.test(x.sebab); }), J(T2));
// bentuk berkas diingat
var SB = crSusunBentuk(M.bentuk, 'Mutasi contoh', W); terapkanKeCache(SB.dokumen); var M2 = crBacaMutasi(CSV, null, KINI);
ok('CR: bentuk diingat → berkas berkepala sama DIKENALI; tanpa kepala tidak bisa diingat', M2.dikenali === 'Mutasi contoh' && crAtur().bentuk.length === 1 && !!crSusunBentuk(T2.bentuk, 'x', W).tolak, J([M2.dikenali, crAtur().bentuk]));
var BB = JSON.parse(J(M.bentuk)); BB.kolom.ket = 0; var M3 = crBacaMutasi(CSV, BB, KINI); ok('CR: bentuk yang diubah owner (kolom keterangan) dipakai', /^\d/.test(M3.baris[0].ket), J(M3.baris[0]));
ok('CR: setelan cocok (toleransi, jenis) membawa bentuk tersimpan; angka ngawur ditolak', (function () { var r = crSusunAtur({ toleransiHari: '2', toleransiRp: '0', jenis: ['Uang pribadi owner', 'Biaya bank / admin'] }, W); var d = dokAtur(r, 'rekening'); return d && d.toleransiHari === 2 && d.bentuk.length === 1 && d.jenis.length === 2 && !!crSusunAtur({ toleransiHari: '99' }, W).tolak; })());
// hasil cocok saldo
var DRAF = { tanggal: '2026-11-26', saldoBank: '17.713.500', tambahan: [{ ket: 'biaya adm', n: '-2500', jenis: 'Biaya bank / admin' }, { ket: 'tarik pribadi', n: '-500000', jenis: 'Uang pribadi owner' }] };
var H = crHitungHasil(DRAF, KINI);
ok('CR: bank 17.713.500 − buku 18.216.000 = −502.500, dijelaskan biaya bank 2.500 + pribadi 500.000 → TERJELASKAN', !H.tolak && H.buku === 18216000 && H.selisih === -502500 && H.bawaan === 0 && H.rpBelum === 0 && H.rpTambah === -502500 && H.sisa === 0 && H.terjelaskan && H.dari === '2026-11-01', J(H));
ok('CR: tanpa penjelasan → sisa belum terjelaskan −502.500', crHitungHasil({ tanggal: '2026-11-26', saldoBank: '17713500' }, KINI).sisa === -502500);
ok('CR: saldo bank kosong / ngawur / tanggal tanpa patokan DITOLAK dengan sebabnya', /Ketik saldo/.test(crHitungHasil({ tanggal: '2026-11-26', saldoBank: '' }, KINI).tolak) && /tidak terbaca/.test(crHitungHasil({ tanggal: '2026-11-26', saldoBank: 'abc' }, KINI).tolak)
  && /belum bisa dihitung/.test(crHitungHasil({ tanggal: '2026-11-20', saldoBank: '1' }, KINI).tolak));
var CS = crSusunHasil(DRAF, W, KINI); var dh = dokAtur(CS, 'cocokRek-2026-11');
ok('CR: hasil cocok DISIMPAN di dokumen bulan itu (centang ikut dibawa) — patokan kas TIDAK ditulis', dh && dh.hasil.saldoBank === 17713500 && dh.hasil.sisa === 0 && dh.hasil.tambahan.length === 2 && Object.keys(dh.cek).length >= 6 && !CS.dokumen.some(function (x) { return x.koleksi === 'pengaturan'; }) && /Patokan kas tidak diubah/.test(CS.patch.kabar), J(CS));
terapkanKeCache(CS.dokumen);
ok('CR: ringkasan: terakhir dicocokkan 26 Nov, selisih disebut; semua baris sejak awal bulan lalu sudah dicek', (function () { var R = crRingkas(KINI); return R.akhir && R.akhir.tanggal === '2026-11-26' && /Terakhir dicocokkan 26 Nov/.test(R.teks) && R.nBelum === 0 && R.nBaris === 6 && R.dari === '2026-10-01' && /sudah dicek/.test(R.teks); })(), J(crRingkas(KINI)));
var CS2 = crSusunHasil(Object.assign({}, DRAF, { tambahan: [] }), W, KINI); terapkanKeCache(CS2.dokumen); var dh2 = dokAtur(CS2, 'cocokRek-2026-11');
ok('CR: cocok ulang hari yang sama: hasil lama turun ke riwayatHasil (tidak hilang)', dh2.riwayatHasil.length === 1 && dh2.riwayatHasil[0].sisa === 0 && dh2.hasil.sisa === -502500 && crSemuaHasil().length === 2);
// UK-7 (perburuan bug 2 Des): yang DIBAWA ke cocok berikutnya = penjelasan yang sudah tercatat (selisih bank − buku menumpuk), bukan sisa cocok sebelumnya
var simpanHasil = function (draf, jam, dicatat) { var r = crSusunHasil(draf, Object.assign({}, W, { jam: jam }, dicatat ? { tanggal: dicatat } : {}), KINI); terapkanKeCache(r.dokumen); return r; };
var K27 = new Date('2026-11-27T10:00:00+07:00'); var tanpaKejadian = { tanggal: '2026-11-27', saldoBank: '17713500' };
var H3 = crHitungHasil({ tanggal: '2026-11-28', saldoBank: '17713500' }, new Date('2026-11-28T10:00:00+07:00'));
ok('CR: cocok sesudahnya: baris dari sehari sesudah cocok terakhir; cocok terakhir tanpa penjelasan → tidak ada yang dibawa (sisanya muncul lagi sendiri: −502.500)', !H3.tolak && H3.dari === '2026-11-27' && H3.bawaan === 0 && H3.prev.tanggal === '2026-11-26' && H3.sisa === -502500, J(H3));
simpanHasil(DRAF, '15:05'); var U7a = crHitungHasil(tanpaKejadian, K27);
ok('UK-7: 26 Nov dijelaskan (biaya bank + uang pribadi), 27 Nov tanpa kejadian → penjelasan −502.500 DIBAWA, sisa 0, tetap terjelaskan', !U7a.tolak && U7a.bawaan === -502500 && U7a.selisih === -502500 && U7a.sisa === 0 && U7a.terjelaskan && U7a.dari === '2026-11-27' && !U7a.patokanRek, J(U7a));
simpanHasil(Object.assign({}, DRAF, { tambahan: [DRAF.tambahan[0]] }), '15:10'); var U7b = crHitungHasil(tanpaKejadian, K27);
ok('UK-7: 26 Nov cuma biaya bank 2.500 yang dijelaskan (belum terjelaskan −500.000) → 27 Nov yang belum dijelaskan MUNCUL LAGI −500.000, biaya bank tidak', U7b.bawaan === -2500 && U7b.sisa === -500000 && !U7b.terjelaskan, J(U7b));
simpanHasil(Object.assign({}, DRAF, { tambahan: [DRAF.tambahan[0], { ket: 'transfer belum dicatat', n: '-500000', jenis: 'Belum dicatat di buku' }] }), '15:15'); var U7s = crHitungHasil(tanpaKejadian, K27);
ok('UK-7: penjelasan "Belum dicatat di buku" sementara — tidak dibawa, muncul lagi sebagai pengingat (−500.000)', U7s.bawaan === -2500 && U7s.sisa === -500000, J(U7s));
var tf = crBarisCek('2026-11-26', '2026-11-26').filter(function (x) { return x.kunci === 'n:tf1'; }); terapkanKeCache(crSusunCentang(tf, false, W, 'tangan').dokumen);
var U7c0 = simpanHasil(DRAF, '15:20').H; terapkanKeCache(crSusunCentang(tf, true, W, 'tangan').dokumen); var U7c = crHitungHasil(tanpaKejadian, K27);
ok('UK-7: baris buku 26 Nov yang TIDAK dicentang saat cocok (transfer 750.000, sisa +750.000) lalu dicentang → 27 Nov tidak jadi sisa palsu, terjelaskan', U7c0.sisa === 750000 && U7c.bawaan === -502500 && U7c.sisa === 0 && U7c.terjelaskan, J([U7c0.sisa, U7c]));
// sesudah Catat isi rekening (buku = bank) penjelasan lama sudah terserap — tidak dibawa
pasok('pengaturan', [{ id: 'titikKas', tanggal: '2026-11-27', laci: 920000, brankas: 10440000, rekening: 17713500, amplop: 310000, diubahPada: '2026-11-28T02:00:00.000Z', dihitungPada: { rekening: '2026-11-28T02:00:00.000Z' } }]);
var U7d = crHitungHasil({ tanggal: '2026-11-28', saldoBank: '17713500' }, new Date('2026-11-28T10:00:00+07:00'));
var U7e = crHitungHasil({ tanggal: '2026-11-28', saldoBank: '17713500', tambahan: [{ ket: 'tarik pribadi', n: '-500000', jenis: 'Uang pribadi owner', tanggal: '2026-11-26' }] }, new Date('2026-11-28T10:00:00+07:00'));
ok('UK-7: sesudah Catat isi rekening 28 Nov (= bank) cocok 28 Nov PAS & terjelaskan — penjelasan 26 Nov tidak dibawa lagi (dulu jadi sisa terbalik +502.500); baris mulai hari hitungan',
  !U7d.tolak && U7d.selisih === 0 && U7d.bawaan === 0 && U7d.sisa === 0 && U7d.terjelaskan && U7d.dari === '2026-11-28' && U7d.patokanRek && U7d.patokanRek.tanggal === '2026-11-28' && U7d.terserap.length === 0, J(U7d));
ok('UK-7: penjelasan bertanggal SEBELUM isi rekening dicatat disebut terserap', U7e.terserap.length === 1 && U7e.terserap[0].ket === 'tarik pribadi' && U7e.hitungRek === '2026-11-28', J(U7e));
ok('UK-7: cocok yang dicatat SESUDAH rekening dihitung (hitungan sebelum akhir hari cocok itu) tetap membawa penjelasannya', (function () {
  pasok('pengaturan', [{ id: 'titikKas', tanggal: '2026-11-25', laci: 790000, brankas: 25500000, rekening: 2346000, amplop: 310000, diubahPada: '2026-11-25T14:00:00.000Z', dihitungPada: { rekening: '2026-11-26T06:00:00.000Z' } }]);
  var x = crHitungHasil(tanpaKejadian, K27); pasok('pengaturan', JSON.parse(J(KOTAK.pengaturan))); return x.bawaan === -502500 && x.sisa === 0 && !x.patokanRek; })());
ok('UK-7: rekening dihitung 26 Nov 16.00 — SESUDAH cocok 26 Nov dicatat (15.20), sebelum akhir harinya → penjelasan cocok itu sudah terserap, cocok 27 Nov PAS tanpa bawaan', (function () {
  pasok('pengaturan', [{ id: 'titikKas', tanggal: '2026-11-25', laci: 790000, brankas: 25500000, rekening: 1843500, amplop: 310000, diubahPada: '2026-11-26T09:00:00.000Z', dihitungPada: { rekening: '2026-11-26T09:00:00.000Z' } }]);
  var x = crHitungHasil(tanpaKejadian, K27); pasok('pengaturan', JSON.parse(J(KOTAK.pengaturan))); return x.selisih === 0 && x.bawaan === 0 && x.sisa === 0 && x.patokanRek && x.dari === '2026-11-26'; })());
simpanHasil(DRAF, '16:00', '2026-11-29');
pasok('pengaturan', [{ id: 'titikKas', tanggal: '2026-11-27', laci: 920000, brankas: 10440000, rekening: 17713500, amplop: 310000, diubahPada: '2026-11-28T02:00:00.000Z', dihitungPada: { rekening: '2026-11-28T02:00:00.000Z' } }]);
var U7g = crHitungHasil({ tanggal: '2026-11-28', saldoBank: '17713500' }, new Date('2026-11-28T10:00:00+07:00'));
ok('UK-7: cocok 26 Nov yang baru DICATAT 29 Nov, rekening dihitung 28 Nov → hitungan sesudah akhir hari cocok itu menang: tanpa bawaan, PAS', U7g.bawaan === 0 && U7g.sisa === 0 && !!U7g.patokanRek, J(U7g));
pasok('pengaturan', JSON.parse(J(KOTAK.pengaturan)));
// UK-7 susulan (tinjauan 9 Des): cocok tanggal yang SAMA diulang & disimpan ESOK PAGI — jamnya lebih pagi dari simpanan lama yang kini di riwayatHasil.
// Yang dibawa wajib penjelasan simpanan TERAKHIR (hasil yang berlaku di dokumen), bukan simpanan lama yang jamnya lebih siang.
simpanHasil(Object.assign({}, DRAF, { tambahan: [DRAF.tambahan[0]] }), '17:00', '2026-11-29'); var U7h0 = crHitungHasil(tanpaKejadian, K27);
simpanHasil(DRAF, '09:00', '2026-11-30'); var U7h = crHitungHasil(tanpaKejadian, K27); var dh7 = crDokBulan('2026-11');
ok('UK-7: cocok 26 Nov disimpan 29 Nov 17.00 (cuma biaya bank) lalu diulang esok pagi 30 Nov 09.00 (lengkap) → cocok berikutnya membawa penjelasan TERAKHIR −502.500, sisa 0, terjelaskan',
  U7h0.bawaan === -2500 && U7h0.sisa === -500000 && dh7.hasil.dicatat === '2026-11-30' && dh7.hasil.jam === '09:00' && !!dh7.riwayatHasil && !!dh7.riwayatHasil[0] && dh7.riwayatHasil[0].jam === '17:00'
  && U7h.prev && U7h.prev.dicatat === '2026-11-30' && U7h.prev.jam === '09:00' && U7h.bawaan === -502500 && U7h.sisa === 0 && U7h.terjelaskan,
  J([U7h0.bawaan, U7h.prev && { jam: U7h.prev.jam, dicatat: U7h.prev.dicatat, rpTambah: U7h.prev.rpTambah }, U7h.bawaan, U7h.sisa]));
ok('UK-7: cocok terakhir (ringkasan Dasbor & hero Uang, urutan riwayat cocok) = hasil yang berlaku di dokumen, bukan simpanan lama berjam lebih siang', (function () {
  var A = crSemuaHasil(); var R = crRingkas(K27); return A[0].dicatat === '2026-11-30' && A[0].jam === '09:00' && A[1].jam === '17:00' && R.akhir && R.akhir.dicatat === '2026-11-30' && R.akhir.jam === '09:00'; })(),
  J(crSemuaHasil().slice(0, 3).map(function (x) { return [x.tanggal, x.dicatat, x.jam]; })));
// pengingat cocok bulanan
var KP = khSumberPengingat(KINI);
ok('CR: pengingat: Oktober belum dicocokkan (jatuh 31 Okt) · November sudah → tidak ada pengingat November', KP.some(function (p) { return p.id === 'rekening|2026-10' && p.jatuh === '2026-10-31'; }) && !KP.some(function (p) { return p.id === 'rekening|2026-11'; }), J(KP));
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""

ASAP = r"""
var galat = []; var CAD = __CAD__; var hasil = { tempat: 0, hari: 0, tidakMenutup: [], identitas: null, ks: null, cr: null };
try { Object.keys(CAD).forEach(function (k) { if (Array.isArray(CAD[k])) pasok(k, CAD[k]); }); setelSumber('cadangan', 'asap'); } catch (e) { galat.push('muat: ' + e.message); }
var akhir = (function () { var t = ''; (CAD.penjualan || []).forEach(function (p) { if ((p.tanggal || '') > t) t = p.tanggal; }); return t; })(); var KINI = new Date(akhir + 'T20:00:00+07:00');
try { for (var i = 0; i < 14; i++) { var t = new Date(Date.parse(akhir + 'T00:00:00Z') - i * 86400000).toISOString().slice(0, 10); var B = khBukuHari(t, KINI); hasil.hari++;
  B.tempat.forEach(function (x) { if (x.awal === null || x.akhir === null) return; hasil.tempat++; if (Math.abs(x.awal + x.masuk - x.keluar + x.pindahMasuk - x.pindahKeluar + x.beda - x.akhir) >= 0.5) hasil.tidakMenutup.push(t + ':' + x.id); }); } } catch (e) { galat.push('buku kas: ' + e.message); }
try { var T = ambilTitikKas(); if (T) { var dari = new Date(Date.parse(T.tanggal + 'T00:00:00Z') + 86400000).toISOString().slice(0, 10); var C = crBaris(dari, akhir); var net = C.reduce(function (a, x) { return a + (x.arah === 'masuk' ? x.n : -x.n); }, 0);
  var S = saldoKantong(akhir); hasil.identitas = { baris: C.length, cocok: Math.abs((T.rekening + net) - S.rekening) < 0.5 }; } } catch (e) { galat.push('baris rekening: ' + e.message); }
try { var K = ksHari(akhir); hasil.ks = { n: K.n, lewat: K.lewat, kurang: K.nNotaKurang }; } catch (e) { galat.push('kas kecil: ' + e.message); }
try { var R = crRingkas(KINI); hasil.cr = { baris: R.nBaris, belum: R.nBelum }; var Bk = crBaris(akhir.slice(0, 7) + '-01', akhir); hasil.crBulan = Bk.length; } catch (e) { galat.push('cocok rekening: ' + e.message); }
try { var SG = ugSetor(); hasil.setor = { nyala: SG.nyala, lewat: SG.lewat }; khSumberPengingat(KINI); } catch (e) { galat.push('setor: ' + e.message); }
print(JSON.stringify({ galat: galat, akhir: akhir, hasil: hasil }));
"""

# ---- layar Uang › Rekening ASLI di jsc (uang.js + modul impornya; peramban tidak dinyalakan) — perangkatnya dipinjam dari uji_periksa_sesudah (S6)
UANG = 'baru/js/layar/uang.js'
LAYAR = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 500) : '')); }
var J = function (x) { return JSON.stringify(x); };
var K0 = JSON.parse(J(KOTAK)); Object.keys(K0).forEach(function (n) { pasok(n, K0[n]); }); setelSumber('cadangan', 'kotak pasir');
var __AKSI = null; delegasi = function (akar, A) { __AKSI = A; };
U = buatU(); U.tampilkan(true);
var tempel = function (teks) { return gambarU({ keluarga: 'rekening', crBerkas: { nama: 'tempelan', teks: teks, bentuk: null, namaBentuk: '' } }); };
var nCocok = function (t) { var m = /data-k="cr-hasil-cocok">(\d+) mutasi cocok/.exec(t); return m ? Number(m[1]) : -1; };
// UK-15 (perburuan bug 2 Des): angka di TENGAH tempelan (lewat 200 huruf pertama) dibetulkan, panjang sama — hasil baca WAJIB ikut berubah
var baris = CSV.split('\n'); var qris = baris.filter(function (b) { return /QRIS BON/.test(b); })[0];
var T1 = baris.filter(function (b) { return b !== qris && b; }).concat([qris, '']).join('\n'); var T2 = T1.replace('"120.000,00"', '"130.000,00"');
var g1 = tempel(T1), g2 = tempel(T2), g3 = tempel(T1);
ok('UK-15: tempelan dibaca: QRIS bon 120.000 (di baris terakhir, lewat 200 huruf pertama) cocok dengan buku', T1.indexOf('"120.000,00"') > 200 && T2.length === T1.length && nCocok(g1) === 3, J([T1.indexOf('"120.000,00"'), nCocok(g1)]));
ok('UK-15: 120.000 dibetulkan jadi 130.000 (panjang sama) → hasil baca BARU: QRIS bon tidak cocok lagi; dikembalikan → cocok lagi', nCocok(g2) === 2 && nCocok(g3) === 3, J([nCocok(g2), nCocok(g3)]));
var rentang = function (t) { return (/data-k="cr-hasil-cocok">[^<]*\(([^)]*)\)/.exec(t) || ['', ''])[1]; };
var T3 = '27/11 SETORAN CONTOH 100.000,00 CR\n'; var h26 = tempel(T3); __KINI = new Date('2026-11-28T10:00:00+07:00').getTime(); var h28 = tempel(T3); __KINI = new Date('2026-11-26T15:00:00+07:00').getTime();
ok('UK-15: teks yang SAMA dibaca ulang saat hari berganti — "27/11" tanpa tahun dibaca 26 Nov 2026 = 2025, dibaca 28 Nov 2026 = 2026', /27 Nov 2025/.test(rentang(h26)) && /27 Nov 2026/.test(rentang(h28)), J([rentang(h26), rentang(h28)]));
// UK-16: tombol "pakai saldo terakhir berkas" pada berkas yang terbaru di ATAS mengisi 26 Nov · 17.713.500 (bukan 25 Nov · 2.346.000)
var barC = CSV.split('\n').filter(Boolean); tempel([barC[0]].concat(barC.slice(1).reverse()).join('\n') + '\n'); __AKSI.crSaldoBerkas(); var DR = U.keadaan.baca().crDraf || {};
ok('UK-16: layar — "pakai saldo terakhir berkas" (berkas terbaru di atas) mengisi tanggal 26 Nov & saldo 17.713.500', DR.tanggal === '2026-11-26' && DR.saldoBank === '17713500' && DR.sumber === 'berkas', J(DR));
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""


def bundel_layar(ganti=None):
    bagian = [bundel_baru.PRELUDE]
    for m in PS.MODUL_LAYAR:
        t = (ganti or {}).get(m) or open(os.path.join(AKAR, m), encoding='utf-8').read()
        t = re.sub(r"^(\s*import\s[^;\n]*;)\s*//.*$", r"\1", t, flags=re.M)
        bagian.append('\n// ===== ' + m + ' =====\n' + bundel_baru.polos(t))
    return uji_kunci_periode.satu_lingkup('\n'.join(bagian))


def jalan_layar(ganti=None):
    js = JAM + bundel_layar(ganti) + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\nvar CSV = ' + json.dumps(CSV) + ';\n' + PS.LAYAR.split("coba('S6',")[0] + LAYAR
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return None, ['LAYAR JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    return json.loads(out), None


# kerusakan layar yang WAJIB membuat uji layar gagal
RUSAK_LAYAR = [
    ('UK-15: hasil baca mutasi diingat per panjang + 200 huruf pertama (kode lama persis)', UANG,
     "  let crMemo = { teks: null, k: '', M: null };\n  const crMutasi = () => { const B = st().crBerkas; if (!B || !String(B.teks || '').trim()) return null; const k = JSON.stringify(B.bentuk || null) + '|' + KR.crAtur().bentuk.length + '|' + iso();\n    if (crMemo.teks !== B.teks || crMemo.k !== k) crMemo = { teks: B.teks, k, M: KR.crBacaMutasi(B.teks, B.bentuk || null, kini()) }; return crMemo.M; };",
     "  let crMemo = { k: '', M: null };\n  const crMutasi = () => { const B = st().crBerkas; if (!B || !String(B.teks || '').trim()) return null; const k = B.teks.length + '|' + B.teks.slice(0, 200) + '|' + JSON.stringify(B.bentuk || null) + '|' + KR.crAtur().bentuk.length;\n    if (crMemo.k !== k) crMemo = { k, M: KR.crBacaMutasi(B.teks, B.bentuk || null, kini()) }; return crMemo.M; };"),
    ('UK-16: tombol saldo berkas kembali ke baris terakhir berkas (kode lama)', UANG, "const Z = KR.crSaldoAkhirBerkas(C.M.baris); const z = Z ? Z.baris : null;", "const ada = C.M.baris.filter((m) => m.saldo !== null && m.saldo !== undefined); const Z = { urutTakTerbaca: false }; const z = ada[ada.length - 1];"),
    ('UK-15: teks sama dianggap sama walau hari berganti (tanggal tanpa tahun basi)', UANG, "KR.crAtur().bentuk.length + '|' + iso();", "KR.crAtur().bentuk.length;"),
]

# kerusakan yang WAJIB membuat uji gagal (kontrol positif)
RUSAK = [
    ('UK-8: tanggal tanpa tahun tidak dimundurkan ke tahun lalu', KR, "return iso && hari && tanpaTahun(yAsli) && iso > hari ? jadi0(Number(y) - 1, m, d) : iso;", "return iso;"),
    ('UK-8: crBacaMutasi memberi angka tahun (bentuk lama)', KR, "const tahun = hariIniIso(kini || new Date());", "const tahun = Number(hariIniIso(kini || new Date()).slice(0, 4));"),
    ('kas kecil: brankas ikut dihitung', UG, "String(h.dari || 'laci') === 'laci' && !h.lewatAmplop", "!h.lewatAmplop"),
    ('kas kecil: batas per catatan ≥ (150.000 lewat)', UG, "const lewatCatatan = A.batasCatatan > 0 && n > A.batasCatatan;", "const lewatCatatan = A.batasCatatan > 0 && n >= A.batasCatatan;"),
    ('kas kecil: nota tidak wajib', UG, "else if (ks.perluNota && !notaPilih) tolak =", "else if (false) tolak ="),
    ('kas kecil: foto wajib diabaikan', UG, "else if (notaPilih === 'ada' && ks.perluNota && ks.fotoWajib && !D.fotoSiap) tolak =", "else if (false) tolak ="),
    ('kas kecil: aturan uang keluar menghapus kas kecil', UG, "}, ksLama ? { kasKecil: ksLama } : {}) }],", "}, {}) }],"),
    ('kas kecil: setelan kas kecil menghapus kolom lain', UG, "const lama = ugAturDok('uangKeluar') || {}; const data = Object.assign({}, lama, { id: 'uangKeluar',", "const lama = {}; const data = Object.assign({}, lama, { id: 'uangKeluar',"),
    ('kas kecil: id foto tidak dipakai (foto yatim)', UG, "const idDok = D.fotoId && D.idDok !== undefined && D.idDok !== null && String(D.idDok) !== '' ? D.idDok : w.idUnik();", "const idDok = w.idUnik();"),
    # UK-9 (perburuan bug 2 Des)
    ('UK-9: catatan bertanda lewatAmplop ikut kas kecil', UG, "&& !h.lewatAmplop && !ksIdAmplop()[String(h.id)] &&", "&& !ksIdAmplop()[String(h.id)] &&"),
    ('UK-9: catatan amplop lama (pasangan amk-) ikut kas kecil', UG, "&& !h.lewatAmplop && !ksIdAmplop()[String(h.id)] &&", "&& !h.lewatAmplop &&"),
    ('UK-9: susunKeluar tidak menandai uang keluar lewat amplop', UG, "  if (lewat) data.lewatAmplop = true;", "  if (false) data.lewatAmplop = true;"),
    ('kas kecil: titipan tablet tidak ditandai', UG, "ks: b.jenis === 'toko' || b.jenis === 'karyawan' ? ksPeriksa(", "ks: false ? ksPeriksa("),
    ('setor: brankas tepat di batas dianggap lewat / pakai total', UG, "const lewat = dasar.nyala && S.brankas > A.setorBatas;", "const lewat = dasar.nyala && S.total > A.setorBatas;"),
    ('setor: rutin menyetor semua brankas (tanpa sisakan)', UG, "n: Math.max(0, Math.round(S.brankas - A.setorSisa)), bisa: S.brankas - A.setorSisa >= 1,", "n: Math.max(0, Math.round(S.brankas)), bisa: S.brankas >= 1,"),
    ('setor: aturan pindah menghapus kolom lama', UG, "data: Object.assign({}, lama, { id: 'pindahUang',", "data: Object.assign({}, {}, { id: 'pindahUang',"),
    ('buku kas: catatan sesudah tutup tidak dihitung', UG, "  ingatGerakanKas().forEach((r) => { if (!susul(r)) return; const k = tempat(r); if (s[k] === undefined) return; if (r.masuk > 0) s[k] += r.masuk; if (r.keluar > 0) s[k] -= r.keluar; });\n", ""),   # 26 Nov 2026: aturan susulan pindah ke uang-logika ugSusulan
    ('buku kas: selisih malam bertutup ulang dibaca dari dokumen saja (UK-10)', KR, "const selLaci = T ? wtSelisihMalam(T) || 0 : 0;", "const selLaci = T ? wtSelisih(T) || 0 : 0;"),
    # paket A (UK-11, uang-kas-T1)
    ('UK-11: salinan tutup hari memakai diubahPada sebagai jam pasang (dokumen ditulis ulang → susulan hilang)', KR, "const P = wtPatokanDariTutup(d); if (P) ada.push({ P, urut: Date.parse(P.dipasangPada) || khMs(P.tanggal, '23:59'), kini: 0 });", "const P = wtPatokanDariTutup(d); if (P) { P.dipasangPada = String(d.diubahPada || ''); ada.push({ P, urut: Date.parse(P.dipasangPada) || 0, kini: 0 }); }"),
    ('UK-11: urutan patokan bertanggal sama memakai diubahPada salinan (Catat isi kalah)', KR, "if (P) ada.push({ P, urut: Date.parse(P.dipasangPada) || khMs(P.tanggal, '23:59'), kini: 0 });", "if (P) ada.push({ P, urut: Date.parse(d.diubahPada) || 0, kini: 0 });"),
    ('UK-11: seri — salinan tutup hari menang atas patokan sekarang', KR, "a.P.tanggal.localeCompare(b.P.tanggal) || a.urut - b.urut || a.kini - b.kini", "a.P.tanggal.localeCompare(b.P.tanggal) || a.urut - b.urut || b.kini - a.kini"),
    ('T1: salinan tutup hari tanpa jejak koreksi patokan', WT, "function wtJejakPatokan() { const d = wtDokJejak(); return d && Array.isArray(d.daftar) ? d.daftar : []; }", "function wtJejakPatokan() { return []; }"),
    ('T1: jejak diterapkan juga ke salinan yang dipasang sesudah koreksi', WT, "!(Date.parse(String(e.pada || '')) > pasang)) return;", "false) return;"),
    ('T1: penanda dihitungPada diabaikan di salinan', WT, "if (!d || wtDihitungSesudah(P, k, e.tanggalDok, e.jamDok)) return;", "if (!d) return;"),
    ('T1: penanda dihitungPada diabaikan di patokan sekarang', WT, "const dihitung = lain.filter((k) => wtDihitungSesudah(t, k, tgl, jamDok));", "const dihitung = [];"),
    ('buku kas: beda dihitung dengan tanda terbalik', KR, "Math.round(akhir - awal - gerak)", "Math.round(awal + gerak - akhir)"),
    ('buku kas: patokan = titik kas sekarang saja (tutup hari lampau diabaikan)', KR, "  ambilTutupHari().forEach((d) => { if (!d || !khIsoSah(d.tanggal)) return; const P = wtPatokanDariTutup(d);", "  [].forEach((d) => { if (!d || !khIsoSah(d.tanggal)) return; const P = wtPatokanDariTutup(d);"),
    ('rekening: QRIS per baris penjualan, bukan per nota', KR, "dorong('n:' + kunciNota(p), r.t,", "dorong('n:' + p.id, r.t,"),
    ('rekening: pindah ke rekening tidak ikut (identitas)', KR, "    if (p.ke === 'rekening') dorong('p:' + p.id + ':m',", "    if (false) dorong('p:' + p.id + ':m',"),
    ('rekening: centang menimpa centang lama', KR, "const cek = Object.assign({}, lama.cek || {});", "const cek = {};"),
    ('rekening: QRIS gabung tanpa potongan MDR', KR, "if (d.length && Math.abs(kotor - pot - m.n) <= tolRp + 0.001)", "if (false)"),
    ('rekening: baris belum dicek bertanda terbalik di persamaan', KR, "const sisa = Math.round((selisih - bawaan - rpTambah + rpBelum) * 100) / 100;", "const sisa = Math.round((selisih - bawaan - rpTambah - rpBelum) * 100) / 100;"),
    ('rekening: hasil cocok tanpa bawaan sebelumnya', KR, "const bawaan = PK.bawaan;", "const bawaan = 0;"),
    # UK-7 (perburuan bug 2 Des)
    ('UK-7: yang dibawa kembali SISA cocok sebelumnya', KR, "return { prev, bawaan, dari: ugTambahHari(prev.tanggal, 1), patokanRek: null, hitungRek };", "return { prev, bawaan: Number(prev.sisa) || 0, dari: ugTambahHari(prev.tanggal, 1), patokanRek: null, hitungRek };"),
    ('UK-7: penjelasan sementara "Belum dicatat di buku" ikut dibawa', KR, ".filter((x) => x && x.jenis === CR_JENIS_SEMENTARA)", ".filter((x) => false)"),
    ('UK-7: pangkal Catat isi rekening diabaikan (penjelasan terserap dibawa lagi)', KR, "if (hitungRek && hMs > prevMs) return", "if (false) return"),
    ('UK-7: pangkal memakai yang lebih AKHIR di antara saat dicatat & akhir hari cocok', KR, "const prevMs = Math.min(khMs(ugTambahHari(prev.tanggal, 1), '00:00'), catat);", "const prevMs = Math.max(khMs(ugTambahHari(prev.tanggal, 1), '00:00'), catat);"),
    ('UK-7: pangkal mengabaikan saat cocok dicatat', KR, "const prevMs = Math.min(khMs(ugTambahHari(prev.tanggal, 1), '00:00'), catat);", "const prevMs = khMs(ugTambahHari(prev.tanggal, 1), '00:00');"),
    ('UK-7 susulan: hasil cocok kembali diurutkan menurut tanggal + jam simpan saja (kode lama — cocok yang diulang esok pagi kalah urut)', KR,
     "return out.sort((a, b) => String(b.h.tanggal).localeCompare(String(a.h.tanggal)) || a.urut - b.urut).map((x) => x.h);",
     "return out.map((x) => x.h).sort((a, b) => String(b.tanggal + ' ' + (b.jam || '')).localeCompare(String(a.tanggal + ' ' + (a.jam || ''))));"),
    ('UK-7 susulan: tanggal sama — riwayatHasil (simpanan lama) menang atas hasil yang berlaku', KR, "|| a.urut - b.urut).map((x) => x.h);", "|| b.urut - a.urut).map((x) => x.h);"),
    ('UK-7: penjelasan terserap tidak disebut', KR, "const terserap = PK.hitungRek ? tambahan.filter((x) => x.tanggal && x.tanggal < PK.hitungRek) : [];", "const terserap = [];"),
    ('rekening: hasil lama di bulan yang sama hilang', KR, "const riwayatHasil = (lama.hasil ? [lama.hasil] : []).concat(", "const riwayatHasil = [].concat("),
    ('rekening: desimal koma ditebak titik', KR, "d = /^\\d{1,3}(\\.\\d{3})+(,\\d{1,2})?$/.test(s) || /^\\d+,\\d{1,2}$/.test(s) ? ',' :", "d = false ? ',' :"),
    ('E-R4a: angka sesudah nama bulan dibaca sebagai tahun', KR, "(?:[\\s\\-/.,]*(\\d{4}|\\d{2})(?!\\d|[.,]\\d|:))?/);", "[\\s\\-/.,]*(\\d{2,4})?/);"),
    # UK-16 (perburuan bug 2 Des)
    ('UK-16: saldo terakhir berkas = baris terakhir berkas (urutan diabaikan)', KR, "  return { baris: (arah === 'turun' ? calon[0] : calon[calon.length - 1]).m, arah, urutTakTerbaca: !arah };", "  return { baris: ada[ada.length - 1].m, arah, urutTakTerbaca: !arah };"),
    ('UK-16: tanggal terakhir diabaikan (baris terakhir berkas)', KR, "const calon = ada.filter((x) => x.m.tanggal === tAkhir);", "const calon = ada.slice(-1);"),
    ('UK-16: rantai saldo tidak memaafkan beda pembulatan', KR, "if (Math.abs(beda - d(b)) <= 0.5) naik += 1; if (Math.abs(beda + d(a)) <= 0.5) turun += 1;", "if (beda === d(b)) naik += 1; if (beda === -d(a)) turun += 1;"),
    ('UK-16: tanpa cadangan tanggal bila rantai tidak menentukan', KR, ": tgl.length && tgl[0] < tgl[tgl.length - 1] ? 'naik' : tgl.length && tgl[0] > tgl[tgl.length - 1] ? 'turun' : '';", ": '';"),
    ('E-R4b: mutasi tahun diarsip ikut "tidak ada di buku"', KR, "const arsip = mutasiSaja.filter((i) => tahunDiarsip(mutasi[i].tanggal));", "const arsip = [];"),
    ('rekening: tanggal dd/mm dibaca mm/dd', KR, "jadi(th(m[3]), m[2], m[1], m[3]);\n", "jadi(th(m[3]), m[1], m[2], m[3]);\n"),   # UK-8: jadi() kini membawa tahun asli (m[3])
    ('rekening: bentuk tersimpan tidak dikenali', KR, "const ingat = !bentuk && tanda ? A.bentuk.find((b) => b.tanda === tanda) || null : null;", "const ingat = null;"),
    ('rekening: pengingat bulan lalu hilang', KR, "  if (!sudah(lalu.slice(0, 7))) out.push(", "  if (false) out.push("),
    ('T1: riwayat setelan mencatat jejak koreksi patokan', RS, "'aturanToko/acuanTarik', 'aturanToko/koreksiPatokan'];", "'aturanToko/acuanTarik'];"),
    ('riwayat setelan: cocokRek- ikut dicatat', RS, "&& !RSD_LEWAT_AWALAN.some((a) => (koleksi + '/' + String(id)).indexOf(a) === 0)", ""),
]
STATIS = [
    ('Uang: keluarga Rekening & gambarnya', 'uang', ["s.keluarga === 'rekening' ? gambarRekening(s, L)", 'data-k="k-rek"', 'data-k="cr-cocok"', 'data-k="cr-berkas"', 'data-berkas-mutasi', 'data-aksi="crTerapkan"', 'data-aksi="crSimpan"', 'data-aksi="crCentang"']),
    ('Uang: kas kecil di isian, buku & atur; foto nota dulu baru catatan', 'uang', ['${H.ks ? kartuKasKecil(s, H) : \'\'}', '${barisNota(s, r)}', 'aturKasKecil(s)', 'data-foto-nota="catat"', 'data-foto-nota="tanda"', "const F = await kirimFotoNota(fotoNota, idDok, w0);", "r = UG.susunKeluar(Object.assign({}, D, { idDok, fotoId: F.id }), waktu(), null);"]),
    ('Uang: setor ke bank di Pindah uang (info + atur)', 'uang', ['data-k="setor"', 'data-k="atur-setor"', 'data-kolom="setorBatas"', 'data-kolom="setorSisa"']),
    ('Laporan › Harian: buku kas semua tempat', 'laporan', ['kartuBukuTempat(t)', 'data-k="buku-tempat"', 'KR.khBukuHari(t, kini())']),
    ('Dasbor: awal hari, kas kecil, setor, rekening', 'dasbor', ['data-k="db-awal-hari"', 'data-k="db-kas-kecil"', 'data-k="db-setor"', 'data-k="db-rekening"']),
    ('Dasbor logika: angka apa adanya dari sumbernya', 'dasborL', ['kasKecil: dbCoba(() => ksHari(iso))', 'rekening: dbCoba(() => crRingkas(kini))', 'setor: dbCoba(() => ugSetor())']),
    ('app.js: pengingat uang owner lewat lokal.uang; foto Uang', 'app', ['return khSumberPengingat(sekarangCadangan || new Date());', "foto: { ada: () => sumberData().jenis === 'firestore', baca: (idBon) => fb.bacaFotoBon(idBon)"]),
    ('sistem-logika: tiga jenis pengingat baru', 'sistem', ["['setor', 'Setor ke bank (brankas lewat batas)', 'hariSetor']", "['rekening', 'Cocok saldo rekening usaha akhir bulan', 'hariRekening']", "['tagih', 'Hari tagih bon pelanggan', 'hariTagih']", "p.jenis === 'setor' || p.jenis === 'rekening'"]),
    ('bluBCA → rekening usaha (owner 26 Nov)', 'tutup', ['cocokkan dengan mutasi rekening usaha']),
    ('modul dipramuat', 'index', ['<link rel="modulepreload" href="js/layar/kas-rekening-logika.js">']),
    ('pages.yml menjalankan uji ini', 'pages', ['python3 alat-uji/uji_kas_rekening.py && python3 alat-uji/uji_kas_rekening.py --kontrol']),
    ('BACA-DULU menyebut paket ini', 'baca', ['## Kas & rekening + bon pelanggan eceran', 'kas-rekening-logika.js', 'cocokRek-']),
    ('UK-16: "pakai saldo terakhir berkas" memakai transaksi terakhir menurut tanggal', 'uang', ['const Z = KR.crSaldoAkhirBerkas(C.M.baris); const z = Z ? Z.baris : null;', 'Z.urutTakTerbaca ? { kabar:']),
    ('UK-7: Uang › Rekening menyebut penjelasan yang dibawa, patokan rekening & penjelasan terserap', 'uang', ['<br>penjelasan dibawa dari cocok ${tanggalPendek(H.prev.tanggal)}', '${H.patokanRek ? h`<br>isi rekening dicatat', 'data-k="cr-terserap"']),
]
RUSAK_STATIS = [
    ('Uang tanpa keluarga Rekening', 'uang', "s.keluarga === 'rekening' ? gambarRekening(s, L)", "false ? gambarRekening(s, L)"),
    ('foto ditulis SESUDAH catatan (urutan tulis)', 'uang', "const F = await kirimFotoNota(fotoNota, idDok, w0);", "const F = { ok: true };"),
    ('Laporan tanpa buku kas semua tempat', 'laporan', 'kartuBukuTempat(t)', "''"),
    ('pages.yml tanpa uji ini', 'pages', 'python3 alat-uji/uji_kas_rekening.py', 'true'),
    ('bluBCA kembali', 'tutup', 'cocokkan dengan mutasi rekening usaha', 'cocokkan dengan mutasi bluBCA'),
    ('UK-16: layar kembali mengambil baris terakhir berkas', 'uang', 'const Z = KR.crSaldoAkhirBerkas(C.M.baris); const z = Z ? Z.baris : null;', 'const Z = null; const ada = C.M.baris.filter((m) => m.saldo !== null); const z = ada[ada.length - 1];'),
    ('UK-7: kalimat lama "bawaan cocok" (sisa) kembali', 'uang', '<br>penjelasan dibawa dari cocok ${tanggalPendek(H.prev.tanggal)}', '<br>bawaan cocok ${tanggalPendek(H.prev.tanggal)}'),
    ('UK-7: patokan rekening tidak disebut', 'uang', '${H.patokanRek ? h`<br>isi rekening dicatat', '${false ? h`<br>isi rekening dicatat'),
]


def bundel(teks):
    js = bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in bundel_baru.lengkapi(MODUL))
    return js


def jalan(teks, isi=None):
    js = JAM + bundel(teks) + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\nvar CSV = ' + json.dumps(CSV) + ';\nvar TEKS = ' + json.dumps(TEKS) + ';\nvar SETOR = ' + json.dumps(SETOR) + ';\n' + (isi or SKENARIO)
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
    kr = src['kr']
    if 'document.' in kr or 'tulisDokumen' in kr: g.append('kas-rekening-logika menyentuh DOM / menulis langsung — modul ini cuma menyusun')
    if "koleksi: 'pengaturan'" in kr: g.append('kas-rekening-logika menulis pengaturan (titik kas) — hasil cocok TIDAK boleh menimpa titik kas')
    if src['rules'].count('cocokRek') or src['rules'].count('kasKecil'): g.append('rules disentuh — paket ini sengaja tanpa rules baru')
    return len(STATIS) - len(g), g


def muat():
    sumber = set(bundel_baru.lengkapi(MODUL))
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in sumber), dict((k, open(os.path.join(AKAR, v), encoding='utf-8').read()) for k, v in SUMBER.items())


if __name__ == '__main__':
    teks, src = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b); h, e = jalan(T); g = e if h is None else h['gagal']
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_LAYAR:
            asli = open(os.path.join(AKAR, berkas), encoding='utf-8').read()
            if asli.count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(asli.count(a)) + '×)'); kode = 3; continue
            h, e = jalan_layar({berkas: asli.replace(a, b)}); g = e if h is None else h['gagal']
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_STATIS:
            if src[berkas].count(a) < 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            S = dict(src); S[berkas] = S[berkas].replace(a, b); l, g = statis(S)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    h, e = jalan(teks); ls, gs = statis(src)
    g = e if h is None else h['gagal']
    print('KOTAK PASIR: %d lulus · %d gagal' % (0 if h is None else h['lulus'], len(g)))
    for x in g: print('   ✗ ' + x)
    hl, el = jalan_layar(); gl = el if hl is None else hl['gagal']
    print('LAYAR UANG › REKENING (jsc, tanpa peramban): %d lulus · %d gagal' % (0 if hl is None else hl['lulus'], len(gl)))
    for x in gl: print('   ✗ ' + x)
    g = list(g) + list(gl)
    print('STATIS: %d lulus · %d gagal' % (ls, len(gs)))
    for x in gs: print('   ✗ ' + x)
    cad = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '..', '..', '..', '_privat', 'backup-batch-*.json')), key=os.path.basename)
    if cad and '--tanpa-asap' not in sys.argv:
        ha, ea = jalan(teks, ASAP.replace('__CAD__', open(cad[-1], encoding='utf-8').read()))
        if ha is None: print('ASAP DATA TOKO: JSC JATUH ' + ea[0][:600]); g = list(g) + ['asap']
        else:
            H = ha['hasil']; beres = not ha['galat'] and not H['tidakMenutup'] and (H['identitas'] is None or H['identitas']['cocok'])
            print('ASAP DATA TOKO (%s, hari terakhir %s): %s — %d tempat-hari menutup dari %d hari · identitas baris rekening %s · galat %s'
                  % (os.path.basename(cad[-1]), ha['akhir'], 'LULUS' if beres else 'GAGAL', H['tempat'], H['hari'], json.dumps(H['identitas']), json.dumps(ha['galat'], ensure_ascii=False)))
            if not beres: g = list(g) + ['asap: ' + json.dumps(H['tidakMenutup'][:5]) + ' ' + json.dumps(ha['galat'], ensure_ascii=False)]
    sys.exit(1 if g or gs else 0)
