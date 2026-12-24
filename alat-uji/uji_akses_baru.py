#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_akses_baru.py — putaran 23 (akun per orang): logika akses sistem baru di jsc, jam dikunci seperti uji lain.
KOTAK PASIR (akun, uid, nama CONTOH — bukan orang toko). Menguji:
  · baru/js/data/akses.js      — keadaan akun (owner lewat EMAIL saja), pendengar/layar/tombol per peran, penjaga kiriman bukan-owner,
                                 atribusi (olehUid), SATU baris jejak per kiriman yang memuat daftar dokumennya;
  · baru/js/data/antre-lokal.js — salinan antre: tahan muat ulang, berbatas, dihapus hanya sesudah server mengaku, yang ditolak ditandai;
                                 katalog kasir (dokumen turunan) tidak ikut menilai kiriman sesudah sinkron (audit 39b no. 18);
                                 perburuan bug 4 Des: kiriman akun lain tidak pernah dicap ditolak (DL-2) — kecuali akun yang sudah DINONAKTIFKAN,
                                 dinilai sesi owner (DL-2 dibetulkan), koleksi yang tidak didengar akun
                                 ini (DL-1) dan ringkasan cek bon / tautan Dasbor (DL-4) tidak ikut menilai kiriman akun sendiri — koleksi yang
                                 pendengarnya DITOLAK rules tetap menilai (DL-1 dibetulkan; cocokkanAntre firebase.js dijalankan di jsc);
                                 tulis ulang kiriman ditolak atas nama owner MEMBAWA pencatat asli (audit 39b no. 45): riwayat, struk, jejak Sistem;
                                 salinan antre menyimpan daftar HAPUS kiriman dan tulis ulang mengirimnya lagi (DL-3: pembatalan tidak setengah jalan);
                                 kalimat "Periksa: sudah sampai semua?" menyebut kiriman yang ditolak & akun berganti (DL-7, kalimatSambungan) serta
                                 kiriman akun lain yang tertahan; hitungan "belum terkirim dari akun ini" per akun (DL-7 dibetulkan, hitungLokal);
  · sistem-logika.js SS2       — daftarkan / tolak / ubah akun (tak pernah owner, dua ketukan);
  · sambungan di firebase.js   — tidak bisa dijalankan di jsc (impor URL Firebase), jadi SUMBERNYA diperiksa: penjaga sebelum kirim,
                                 salinan antre sebelum commit, dihapus hanya di .then, jejak per kiriman bukan-owner, owner via email.
Dasar: docs/peta-hak-akses.md.

    python3 alat-uji/uji_akses_baru.py            → N lulus · 0 gagal
    python3 alat-uji/uji_akses_baru.py --kontrol  → logika yang dirusak wajib ketahuan
"""
import os, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = bundel_baru.MODUL_DATA + ['baru/js/inti/format.js', 'baru/js/data/akses.js', 'baru/js/data/antre-lokal.js', 'baru/js/layar/pelanggan-logika.js', 'baru/js/layar/bon-logika.js',
                                  'baru/js/layar/bon-pemasok-logika.js', 'baru/js/layar/nego-logika.js', 'baru/js/layar/sistem-logika.js',
                                  'baru/js/layar/arsip-logika.js', 'baru/js/layar/jual-logika.js', 'baru/js/layar/wadah-bernama-logika.js', 'baru/js/data/katalog-kasir.js',
                                  'baru/js/layar/struk-logika.js', 'baru/js/layar/retur-logika.js', 'baru/js/layar/riwayat-logika.js']   # 39b no. 37: riwayat memakai rtDasarRetur (retur-logika)
JAM = ("var __RealDate = Date; var __KINI = new __RealDate('2026-09-24T10:00:00+07:00').getTime();\n"
       "Date = function (a, b, c, d, e, f, g) { if (!(this instanceof Date)) return new __RealDate(__KINI).toString(); if (arguments.length === 0) return new __RealDate(__KINI); if (arguments.length === 1) return new __RealDate(a); return new __RealDate(a, b, c === undefined ? 1 : c, d || 0, e || 0, f || 0, g || 0); };\n"
       "Date.prototype = __RealDate.prototype; Date.now = function () { return __KINI; }; Date.UTC = __RealDate.UTC; Date.parse = __RealDate.parse;\n")

SKENARIO = r"""
var gagal = [], lulus = 0;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + ket : '')); }
var W = { tanggal: '2026-09-24', jam: '10:00', kini: '2026-09-24T03:00:00.000Z', idUnik: (function () { var n = 7000; return function () { n += 1; return n; }; })() };
var OWN = keadaanAkun('Owner@TokoBerasMiqbal.web.app', 'uid-owner', null);
var BEN = keadaanAkun('ben.contoh@tokoberasmiqbal.web.app', 'uid-ben', { uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true });
var KRY = keadaanAkun('kry.contoh@tokoberasmiqbal.web.app', 'uid-kry', { uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true });
var HAK_BEN = { jualTunai: 'sendiri', jualBon: 'sendiri', nego: 'owner', terimaBon: 'sendiri', hitungLaci: 'sendiri', uangKeluar: 'owner', adukan: 'sendiri', kedatangan: 'sendiri', hargaBeli: 'tidak', koreksi: 'owner', hapus: 'tidak', pelangganBaru: 'sendiri', atur: 'tidak' };
var HAK_KRY = { jualTunai: 'sendiri', jualBon: 'owner', nego: 'tidak', terimaBon: 'sendiri', hitungLaci: 'tidak', uangKeluar: 'tidak', adukan: 'sendiri', kedatangan: 'sendiri', hargaBeli: 'tidak', koreksi: 'tidak', hapus: 'tidak', pelangganBaru: 'sendiri', atur: 'tidak' };

// ---- 1 · keadaan akun: owner HANYA lewat email; aksesAkun tidak pernah memberi owner
var PALSU = keadaanAkun('nakal.contoh@tokoberasmiqbal.web.app', 'uid-x', { uid: 'uid-x', nama: 'Nakal', peran: 'owner', aktif: true });
ok('akun: email owner (huruf besar-kecil apa saja) = owner walau tanpa aksesAkun; dokumen aksesAkun berperan "owner" TIDAK memberi owner (jadi nonaktif, kalimatnya jujur)',
  OWN.jenis === 'owner' && OWN.nama === 'Owner' && OWN.peran === 'owner' && PALSU.jenis === 'nonaktif' && PALSU.peran === null && /tidak dikenal/.test(PALSU.kalimat), JSON.stringify([OWN, PALSU]));
var BLM = keadaanAkun('baru.contoh@tokoberasmiqbal.web.app', 'uid-baru', null); var NON = keadaanAkun('ben.contoh@tokoberasmiqbal.web.app', 'uid-ben', { peran: 'ben', aktif: false, nama: 'Ben Contoh' });
var KAS = keadaanAkun('kasir@tokoberasmiqbal.web.app', 'uid-kasir', null); var KLR = keadaanAkun('', '', null);
ok('akun: tanpa aksesAkun = "belum didaftarkan owner"; aktif:false = "dinonaktifkan owner"; kasir@ = akun kasir darurat (tidak bisa minta didaftarkan); keluar = tanpa uid; aktif = peran & nama dari dokumen',
  BLM.jenis === 'belum' && BLM.kalimat === 'Akun ini belum didaftarkan owner' && NON.jenis === 'nonaktif' && NON.kalimat === 'Akun ini dinonaktifkan owner' && KAS.jenis === 'kasir' && KLR.jenis === 'keluar'
  && BEN.jenis === 'aktif' && BEN.peran === 'penjagaLaci' && BEN.nama === 'Ben Contoh' && KRY.peran === 'karyawan' && bisaBekerja(BEN) && bisaBekerja(OWN) && !bisaBekerja(BLM) && !bisaBekerja(NON) && !bisaBekerja(KAS));
ok('akun: yang belum terdaftar, nonaktif, kasir@, keluar = NOL pendengar koleksi toko', pendengarPeran(BLM).length === 0 && pendengarPeran(NON).length === 0 && pendengarPeran(KAS).length === 0 && pendengarPeran(KLR).length === 0);

// ---- 2 · pendengar & layar per peran (peta §3)
var PO = pendengarPeran(OWN).map(function (p) { return p.nama; }); var PK = pendengarPeran(KRY); var PKn = PK.map(function (p) { return p.nama; });
var UANG = ['pengeluaranHarian', 'modalOwner', 'amplopLaba', 'setoranKas', 'tutupHari', 'pindahUang', 'kasbonMutasi', 'biayaBulanan', 'slipUpah', 'absenKaryawan', 'utangOwnerMutasi', 'utangPemasokMutasi', 'pemasokCatatan', 'koreksiHpp', 'thrPelanggan', 'logAktivitas', 'cadanganCatatan', 'aksesAkun', 'permintaanAkses'];
ok('pendengar: owner = SEMUA koleksi.js (' + KOLEKSI.length + '); karyawan = daftar peta §3 — nol koleksi uang/HPP/THR/jejak/akun; aturanToko & pengaturan PER DOKUMEN (tanpa upah, identitas, hpp, titikKas, keamanan)',
  PO.length === KOLEKSI.length && PKn.length === BACA_STAF.length + BACA_RUTIN.length + 2 && PKn.indexOf('rutinCek') >= 0 && !PKn.some(function (n) { return UANG.indexOf(n) >= 0; })
  && PK.filter(function (p) { return p.dok; }).length === 2 && PK.find(function (p) { return p.nama === 'aturanToko'; }).dok.indexOf('upah') < 0 && PK.find(function (p) { return p.nama === 'aturanToko'; }).dok.indexOf('hpp') < 0
  && PK.find(function (p) { return p.nama === 'pengaturan'; }).dok.join() === 'tempatSimpan,jenisBeras' && PK.find(function (p) { return p.nama === 'aturanToko'; }).dok.indexOf('peran') >= 0, JSON.stringify(PKn));
// rules v29 (B16, owner 4 Des 2026): penawaran harga owner saja — owner mendengarnya (ikut KOLEKSI), Penjaga laci & karyawan tidak; kiriman staf ke sana ditolak
var PBn = pendengarPeran(BEN).map(function (p) { return p.nama; });
var KPW = [{ koleksi: 'penawaran', data: { id: 'pw1', nomor: 'Q26-XXX-0001', tanggal: W.tanggal, namaPelanggan: 'Contoh', status: 'dibuat' }, ada: false, lama: null }];
ok('pendengar & kiriman: penawaran (rules v29) OWNER SAJA — owner mendengar, Penjaga laci & karyawan tidak; kiriman Penjaga laci / karyawan ditolak, owner tidak dijaga',
  KOLEKSI_OWNER_SAJA.join() === 'penawaran' && PO.indexOf('penawaran') >= 0 && PBn.indexOf('penawaran') < 0 && PKn.indexOf('penawaran') < 0
  && !!periksaKiriman(BEN, KPW, [], HAK_BEN).tolak && !!periksaKiriman(KRY, KPW, [], HAK_KRY).tolak && periksaKiriman(OWN, KPW, [], {}).accessCall === 0, JSON.stringify([PBn, periksaKiriman(BEN, KPW, [], HAK_BEN)]));
ok('layar: karyawan & Ben hanya Jual, Pelanggan, Stok, Menu — layar Uang/Ringkasan/Harga/Laporan tertutup; owner semua; akun belum terdaftar tidak membuka layar apa pun',
  bolehLayar(KRY, 'jual') && bolehLayar(BEN, 'pelanggan') && bolehLayar(KRY, 'stok') && bolehLayar(KRY, 'menu') && !bolehLayar(KRY, 'uang') && !bolehLayar(BEN, 'ringkasan') && !bolehLayar(BEN, 'harga') && !bolehLayar(KRY, 'laporan')
  && bolehLayar(OWN, 'uang') && bolehLayar(OWN, 'laporan') && !bolehLayar(BLM, 'jual'));
ok('angka dari koleksi yang tidak didengarkan TIDAK digambar: karyawan butuh pengeluaranHarian → "tidak termasuk hak Karyawan"; butuh penjualan saja → boleh; owner selalu boleh',
  angkaBoleh(KRY, ['penjualan', 'pengeluaranHarian']) === 'tidak termasuk hak Karyawan' && angkaBoleh(KRY, ['penjualan']) === '' && angkaBoleh(OWN, ['modalOwner']) === '');

// ---- 3 · tombol per tindakan SS2 (kisi × server)
var t1 = tombolTindakan(BEN, 'jualTunai', 'sendiri', 'Jual tunai'), t2 = tombolTindakan(BEN, 'hitungLaci', 'sendiri', 'Hitung & rapikan laci'), t3 = tombolTindakan(KRY, 'jualBon', 'owner', 'Jual dengan bon'),
  t4 = tombolTindakan(KRY, 'hitungLaci', 'tidak', 'Hitung & rapikan laci'), t5 = tombolTindakan(OWN, 'hapus', 'tidak', 'Hapus'), t6 = tombolTindakan(KRY, 'jualBon', 'sendiri', 'Jual dengan bon');
ok('tombol: Ben jual tunai BOLEH; hitung laci (kisi "sendiri" tapi server tertutup, peta §6) MATI "Perlu persetujuan owner — alurnya menyusul"; karyawan jual bon "minta owner" MATI dengan kalimat yang sama; "tidak boleh" = "Peran Karyawan tidak boleh hitung & rapikan laci"; owner selalu boleh; kisi diubah owner jadi "sendiri" tapi server belum membuka → tetap mati',
  t1.boleh && !t2.boleh && t2.kalimat === KALIMAT_MINTA_OWNER && !t3.boleh && t3.kalimat === KALIMAT_MINTA_OWNER && !t4.boleh && t4.kalimat === 'Peran Karyawan tidak boleh hitung & rapikan laci' && t5.boleh && !t6.boleh, JSON.stringify([t2, t4, t6]));

// ---- 4 · atribusi sah (penulis pusat)
var K = { perangkat: 'Tablet toko', lokasi: 'toko-1', kini: '2026-09-24T03:00:00.000Z' };
var aO = beriAtribusiAkun({ id: 1, hargaTotal: 1000 }, OWN, K, false), aB = beriAtribusiAkun({ id: 2, hargaTotal: 1000 }, BEN, K, false);
var LAMA = { id: 'ps1', status: 'dipesan', namaPelanggan: 'Pelanggan Contoh', riwayatStatus: [] };   // dokumen lama: tanpa oleh/perangkat/lokasi
var aU = beriAtribusiAkun(Object.assign({}, LAMA, { status: 'dibayar' }), KRY, K, true), aUO = beriAtribusiAkun(Object.assign({}, LAMA, { status: 'dibayar' }), OWN, K, true);
ok('atribusi: owner → oleh "Owner" (sama dengan index.html) + olehUid; Ben dokumen baru → oleh nama + olehUid = uid-nya; diubahOleh/diubahOlehUid selalu diisi',
  aO.oleh === 'Owner' && aO.olehUid === 'uid-owner' && aO.diubahOlehUid === 'uid-owner' && aB.oleh === 'Ben Contoh' && aB.olehUid === 'uid-ben' && aB.diubahOleh === 'Ben Contoh' && aB.perangkat === 'Tablet toko' && aB.lokasi === 'toko-1', JSON.stringify([aO, aB]));
ok('atribusi: bukan-owner MENGUBAH dokumen lama → TIDAK menambah oleh/olehUid/perangkat/lokasi (kolom pencipta; rules membatasi kolom, peta §5), cuma diubah*; owner tetap mengisi pencipta kosong seperti dulu; dokumen lama tidak ditambal',
  !('oleh' in aU) && !('olehUid' in aU) && !('perangkat' in aU) && !('lokasi' in aU) && aU.diubahOlehUid === 'uid-kry' && aUO.oleh === 'Owner' && aUO.olehUid === 'uid-owner', JSON.stringify(aU));

// ---- 5 · penjaga kiriman bukan-owner (sebelum dikirim) — sama dengan rules v3
var nota = function (cara, n) { var a = []; for (var i = 0; i < n; i++) a.push({ koleksi: 'penjualan', data: { id: 100 + i, tanggal: W.tanggal, caraBayar: cara, jenis: 'literan', hargaTotal: 13500 }, ada: false, lama: null }); return a; };
var p1 = periksaKiriman(KRY, nota('Tunai', 3).concat([{ koleksi: 'stokBahanLiteran', data: { id: 101.5, tanggal: W.tanggal, tipe: 'pakai' }, ada: false }, { koleksi: 'strukKeluar', data: { id: 9 }, ada: false }]), [], HAK_KRY);
var p2 = periksaKiriman(KRY, nota('Kredit', 1), [], HAK_KRY), p2b = periksaKiriman(KRY, nota('Kredit', 1), [], Object.assign({}, HAK_KRY, { jualBon: 'sendiri' })), p3 = periksaKiriman(BEN, nota('Kredit', 1).concat([{ koleksi: 'piutangMutasi', data: { id: 5, tanggal: W.tanggal, tipe: 'bayar' }, ada: false }]), [], HAK_BEN);
ok('kiriman: karyawan nota tunai 3 baris + kantong pakai + struk = 5 dokumen → boleh, access call 6 (dokumen + 1 jejak); karyawan nota KREDIT ditolak ("minta owner"); Ben nota kredit + bayar sebagian → boleh',
  !p1.tolak && p1.accessCall === 6 && p2.tolak === KALIMAT_MINTA_OWNER && p2b.tolak === KALIMAT_MINTA_OWNER && !p3.tolak && p3.accessCall === 3, JSON.stringify([p1, p2, p2b, p3]));
var kr9 = nota('Kredit', 1); kr9[0].data.kreditDibukaOwner = true; var p9a = periksaKiriman(BEN, kr9, [], HAK_BEN), p9b = periksaKiriman(OWN, kr9, [], HAK_BEN);
ok('39b-9: nota Kredit bertanda kreditDibukaOwner (KR1 dilewati) dari Ben → DITOLAK "minta owner" (Ben boleh bon biasa, tapi tidak membuka KR1); owner tetap boleh',
  p9a.tolak === KALIMAT_MINTA_OWNER && !p9b.tolak, JSON.stringify([p9a, p9b]));
var pg22 = nota('Tunai', 1); pg22[0].data.penggantiRetur = true; pg22[0].data.hargaTotal = 0; var pgB = periksaKiriman(BEN, pg22, [], HAK_BEN), pgK = periksaKiriman(KRY, pg22, [], HAK_KRY), pgO = periksaKiriman(OWN, pg22, [], HAK_BEN);
ok('tinjauan no. 22: nota PENGGANTI RETUR (Rp0, barang keluar tanpa uang) dari Ben & karyawan → DITOLAK "minta owner" (retur & tukar = owner saja); owner tetap boleh',
  pgB.tolak === KALIMAT_MINTA_OWNER && pgK.tolak === KALIMAT_MINTA_OWNER && !pgO.tolak, JSON.stringify([pgB, pgK, pgO]));
ok('tinjauan no. 22: jual.js — tombol pengganti retur bukan-owner MATI dengan kalimat (tombolLuarKisi) sebelum menandai',
  SUMBER.layar_jual.indexOf("penggantiRetur: ({ id }) => { const tb = tombolLuarKisi(opsi.akun ? opsi.akun() : null); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); set(L.togglePenggantiRetur(SBN(), id)); },") > 0);
var JL9 = SUMBER.layar_jual, iBK = JL9.indexOf('bukaKredit: () => {'), tubuhBK = iBK > 0 ? JL9.slice(iBK, JL9.indexOf('\n', iBK)) : '';
ok('39b-9: jual.js — tombol "Buka kredit SEKALI" lewat tombolLuarKisi (bukan-owner: MATI dengan kalimatnya), dan aksinya menolak bukan-owner sebelum membuka',
  tubuhBK.indexOf('const tb = tombolLuarKisi(opsi.akun ? opsi.akun() : null); if (!tb.boleh) return set(') > 0 && tubuhBK.indexOf('kreditDibuka: true') > tubuhBK.indexOf('if (!tb.boleh)')
  && JL9.indexOf('${tombolLuarKisi(opsi.akun ? opsi.akun() : null).boleh ? h`<div class="kaca-btn putus" data-aksi="bukaKredit">') > 0 && (JL9.match(/data-aksi="bukaKredit"/g) || []).length === 1, tubuhBK.slice(0, 200));
// ---- 39b no. 37 (owner 2 Okt "37 buka"): retur nota BON = dokumen retur + mutasi piutang tipe 'retur' dalam satu kiriman → OWNER SAJA (rules v6 tidak diubah:
// retur create owner; piutangMutasi bukan-owner hanya tipe bayar) — penulis pusat menolak kiriman bukan-owner sebelum dikirim
var NB37 = [{ koleksi: 'penjualan', data: { id: 'n37', trxId: 'T37', tanggal: '2026-09-23', jam: '09:00', caraBayar: 'Kredit', namaPelanggan: 'Pelanggan Contoh', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 650000 } }];
var RB37 = denganCacheSementara(NB37, function () { return susunRetur(Object.assign(returAwal(), { rtNotaId: 'n37', ketik: '10', rtAlasan: 'kualitas kurang', rtKondisi: 'utuh' }), W); });
var kir37 = (RB37.dokumen || []).map(function (d) { return { koleksi: d.koleksi, data: d.data, ada: false, lama: null }; });
var r37B = periksaKiriman(BEN, kir37, [], HAK_BEN), r37K = periksaKiriman(KRY, kir37, [], HAK_KRY), r37O = periksaKiriman(OWN, kir37, [], HAK_BEN), r37m = periksaKiriman(BEN, kir37.filter(function (x) { return x.koleksi === 'piutangMutasi'; }), [], HAK_BEN);
ok('39b-37 (v33: kisi retur belum boleh sendiri): kiriman retur nota BON (retur + mutasi piutang retur, satu kiriman) dari Ben & karyawan DITOLAK sebelum dikirim; mutasi retur sendirian pun ditolak; owner boleh',
  kir37.length === 2 && kir37[0].koleksi === 'retur' && kir37[1].data.tipe === 'retur' && !!r37B.tolak && !!r37K.tolak && !!r37m.tolak && !r37O.tolak, JSON.stringify([RB37.tolak || '', kir37.map(function (x) { return x.koleksi + ':' + (x.data.tipe || ''); }), r37B, r37K, r37m, r37O]));
// rules v33 (owner 19 Des 2026): retur yang MENUNJUK NOTA dari Penjaga laci (kisi retur "boleh sendiri" — bawaan) LOLOS; tanpa nota & karyawan tetap ditolak
var HAK_BEN_RT = Object.assign({}, HAK_BEN, { retur: 'sendiri' }), HAK_KRY_RT = Object.assign({}, HAK_KRY, { retur: 'sendiri' });
var r33B = periksaKiriman(BEN, kir37, [], HAK_BEN_RT), r33m = periksaKiriman(BEN, kir37.filter(function (x) { return x.koleksi === 'piutangMutasi'; }), [], HAK_BEN_RT), r33K = periksaKiriman(KRY, kir37, [], HAK_KRY_RT);
ok('v33: retur nota BON dari Penjaga laci (kisi retur boleh sendiri) LOLOS, mutasi retur bon sendirian juga; karyawan ditolak walau kisinya diputar (server tidak membuka)',
  !r33B.tolak && !r33m.tolak && !!r33K.tolak, JSON.stringify([r33B, r33m, r33K]));
var NT33 = [{ koleksi: 'penjualan', data: { id: 'n33', trxId: 'T33', tanggal: W.tanggal, jam: '09:00', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 2, totalKg: 10, hargaTotal: 146000, hppTotalSaatJual: 120000 } }];
var RT33 = denganCacheSementara(NT33, function () { return susunRetur(Object.assign(returAwal(), { rtNotaId: 'n33', ketik: '1', rtAlasan: 'kemasan rusak', rtKondisi: 'tidak_utuh', rtPenyelesaian: 'refund' }), W); });
var kir33 = (RT33.dokumen || []).map(function (d) { return { koleksi: d.koleksi, data: d.data, ada: false, lama: null }; });
var q33B = periksaKiriman(BEN, kir33, [], HAK_BEN_RT), q33K = periksaKiriman(KRY, kir33, [], HAK_KRY_RT), q33t = periksaKiriman(BEN, kir33, [], Object.assign({}, HAK_BEN, { retur: 'owner' }));
ok('v33: retur nota tunai uang kembali + barang rusak ke karantina (satu kiriman) dari Penjaga laci LOLOS; kisi diputar owner jadi "minta owner" → ditolak; karyawan ditolak',
  kir33.length === 2 && kir33[0].koleksi === 'retur' && kir33[0].data.penyelesaian === 'refund' && kir33[1].koleksi === 'karantina' && !q33B.tolak && !!q33t.tolak && !!q33K.tolak,
  JSON.stringify([RT33.tolak || '', kir33.map(function (x) { return x.koleksi; }), q33B, q33t, q33K]));
var tn33 = periksaKiriman(BEN, [{ koleksi: 'retur', data: { id: 'rt-tn', tanggal: W.tanggal, tanpaNota: true, penyelesaian: 'refund', nominalRefund: 5000, jenisAsal: 'kemasan' }, ada: false }], [], HAK_BEN_RT);
var kn33 = periksaKiriman(BEN, [{ koleksi: 'karantina', data: { id: 'kr-x', tanggal: W.tanggal, asalRetur: true, statusTindakan: 'dijual_lagi' }, ada: false }], [], HAK_BEN_RT);
var tg33 = periksaKiriman(BEN, [{ koleksi: 'retur', data: Object.assign({}, (kir33[0] || { data: {} }).data, { penggantiDikonfirmasi: { penjualanId: 'x' } }), ada: false }], [], HAK_BEN_RT);
ok('v33: retur TANPA NOTA dari tablet ditolak dengan kalimat "dicatat owner"; karantina yang sudah diputuskan & retur bertanda pengganti ditolak',
  !!tn33.tolak && /tanpa nota dicatat owner/.test(tn33.tolak) && !!kn33.tolak && !!tg33.tolak, JSON.stringify([tn33, kn33, tg33]));
var p4 = periksaKiriman(BEN, [{ koleksi: 'piutangMutasi', data: { id: 6, tanggal: W.tanggal, tipe: 'hapusBuku' }, ada: false }], [], HAK_BEN), p5 = periksaKiriman(BEN, [{ koleksi: 'stokBahanKemasan', data: { id: 7, tanggal: W.tanggal, tipe: 'beli', hargaTotal: 100000 }, ada: false }], [], HAK_BEN),
  p6 = periksaKiriman(BEN, [{ koleksi: 'batchMasuk', data: { id: 8, tanggal: W.tanggal }, ada: false }], [], HAK_BEN), p7 = periksaKiriman(KRY, [{ koleksi: 'batchMasuk', data: { id: 8, tanggal: W.tanggal }, ada: false }], [], HAK_KRY),
  p8 = periksaKiriman(BEN, [{ koleksi: 'pengeluaranHarian', data: { id: 9, tanggal: W.tanggal }, ada: false }], [], HAK_BEN), p9 = periksaKiriman(KRY, [], [{ koleksi: 'penjualan', id: 1 }], HAK_KRY),
  p10 = periksaKiriman(BEN, [{ koleksi: 'penjualan', data: { id: 10, tanggal: W.tanggal, jenis: 'literan', hargaTotal: 13500, dibatalkan: true }, ada: false }], [], HAK_BEN),
  p10k = periksaKiriman(KRY, [{ koleksi: 'penjualan', data: { id: 11, tanggal: W.tanggal, jenis: 'literan', hargaTotal: 13500, dibatalkan: true }, ada: false }], [], HAK_KRY),
  p10d = periksaKiriman(KRY, [{ koleksi: 'penjualan', data: { id: 12, tanggal: W.tanggal, jenis: 'literan', hargaTotal: 13500, dikoreksiOleh: 'Owner' }, ada: false }], [], HAK_KRY);
// tinjauan 10 Des 2026: nota contoh di atas BER-UANG (Rp13.500) — baris Rp0 tanpa tanda karung bekas gratis = nego, jadi tanpa hargaTotal penolakannya datang dari
// aturan nego dan penjaga "dibatalkan / dikoreksiOleh" tidak teruji. Karyawan (koreksi & nego sama-sama "tidak boleh") memisahkan kalimatnya.
// rules v15 (owner 22 Nov 2026): kedatangan dari tablet — Penjaga laci, bentuk stafCatatMasuk (bon, bongkar 0, dariTablet, tanpa kolom koreksi owner)
var BMT = { id: 'bm1', tanggal: W.tanggal, pemasok: 'Pemasok Contoh', caraBayar: 'utang', biayaBongkar: 0, dariTablet: true, merkList: [{ id: '1', merk: 'Angsa', jumlahKarung: 2, beratKarung: 50, totalKg: 100, hargaPerKg: 12000, subtotalHarga: 1200000 }] };
var bmKirim = function (akun, ubahan, hak) { return periksaKiriman(akun, [{ koleksi: 'batchMasuk', data: Object.assign({}, BMT, ubahan || {}), ada: false }], [], hak || HAK_BEN); };
ok('kiriman v15: kedatangan tablet Penjaga laci (bon, bongkar 0, dariTablet) → boleh; karyawan / tunai / ada bongkar / tanpa dariTablet / LAHIR BUKU / tanpa baris / bawa riwayat → ditolak; kisi kedatangan Ben "tidak" → ditolak',
  !bmKirim(BEN).tolak && !!bmKirim(KRY, null, HAK_KRY).tolak && !!bmKirim(BEN, { caraBayar: 'tunai' }).tolak && !!bmKirim(BEN, { biayaBongkar: 50000 }).tolak && !!bmKirim(BEN, { dariTablet: false }).tolak
  && !!bmKirim(BEN, { pemasok: 'LAHIR BUKU' }).tolak && !!bmKirim(BEN, { merkList: [] }).tolak && !!bmKirim(BEN, { riwayat: [] }).tolak && !!bmKirim(BEN, null, Object.assign({}, HAK_BEN, { kedatangan: 'tidak' })).tolak,
  JSON.stringify([bmKirim(BEN), bmKirim(KRY, null, HAK_KRY)]));
var ttKirim = function (d) { return periksaKiriman(BEN, [{ koleksi: 'persetujuan', data: Object.assign({ id: 'tt1', tindakan: 'uangKeluar', status: 'menunggu', nominal: 50000, mintaUid: BEN.uid, teks: 'x' }, d), ada: false }], [], HAK_BEN); };
ok('kiriman v15: titipan upah bongkar (wajib batchId) & bayar bon pemasok (wajib pemasok) → boleh; tanpa batchId / tanpa pemasok → ditolak; kabar barang masuk (menunggu, batchId, atas nama sendiri) → boleh, tanpa batchId / sudah diputus / karyawan → ditolak',
  !ttKirim({ jenis: 'bongkar', batchId: 'bm1' }).tolak && !!ttKirim({ jenis: 'bongkar' }).tolak && !ttKirim({ jenis: 'bayarBon', pemasok: 'Pemasok Contoh' }).tolak && !!ttKirim({ jenis: 'bayarBon' }).tolak
  && !periksaKiriman(BEN, [{ koleksi: 'persetujuan', data: { id: 'kb1', tindakan: 'barangMasuk', status: 'menunggu', batchId: 'bm1', mintaUid: BEN.uid }, ada: false }], [], HAK_BEN).tolak
  && !!periksaKiriman(BEN, [{ koleksi: 'persetujuan', data: { id: 'kb1', tindakan: 'barangMasuk', status: 'menunggu', mintaUid: BEN.uid }, ada: false }], [], HAK_BEN).tolak
  && !!periksaKiriman(BEN, [{ koleksi: 'persetujuan', data: { id: 'kb1', tindakan: 'barangMasuk', status: 'dibaca', diputusTanggal: W.tanggal, batchId: 'bm1', mintaUid: BEN.uid }, ada: false }], [], HAK_BEN).tolak
  && !!periksaKiriman(KRY, [{ koleksi: 'persetujuan', data: { id: 'kb1', tindakan: 'barangMasuk', status: 'menunggu', batchId: 'bm1', mintaUid: KRY.uid }, ada: false }], [], HAK_KRY).tolak,
  JSON.stringify([ttKirim({ jenis: 'bongkar', batchId: 'bm1' }), ttKirim({ jenis: 'bayarBon', pemasok: 'Pemasok Contoh' })]));
ok('kiriman: hapus buku bon, beli kantong (bukan "pakai"), kedatangan (Ben kisi "sendiri" → minta owner, peta §6; karyawan juga), uang keluar, HAPUS apa pun, penjualan bertanda dibatalkan — semua DITOLAK di perangkat',
  !!p4.tolak && !!p5.tolak && p6.tolak === KALIMAT_MINTA_OWNER && p7.tolak === KALIMAT_MINTA_OWNER && p8.tolak === KALIMAT_MINTA_OWNER && p9.tolak === 'Peran Karyawan tidak boleh hapus catatan' && p10.tolak === KALIMAT_MINTA_OWNER
  && p10k.tolak === 'Peran Karyawan tidak boleh koreksi nota yang sudah tersimpan' && p10d.tolak === 'Peran Karyawan tidak boleh koreksi nota yang sudah tersimpan', JSON.stringify([p4, p5, p6, p8, p9, p10, p10k, p10d]));
var PS = { id: 'ps1', status: 'dipesan', namaPelanggan: 'Pelanggan Contoh', nilai: 90000, riwayatStatus: [], oleh: 'Owner' };
var ubahPs = function (tambah, lama) { var d = Object.assign({}, lama || PS, { status: 'dibayar', riwayatStatus: [{ status: 'dibayar', pada: W.kini }], trxIdJual: 5 }, tambah || {}); return [{ koleksi: 'pesanan', data: beriAtribusiAkun(d, KRY, K, true), ada: true, lama: lama || PS }]; };
var q1 = periksaKiriman(KRY, ubahPs(), [], HAK_KRY), q2 = periksaKiriman(KRY, ubahPs({ nilai: 1 }), [], HAK_KRY), q3 = periksaKiriman(KRY, ubahPs(null, Object.assign({}, PS, { status: 'dibayar' })), [], HAK_KRY),
  q4 = periksaKiriman(KRY, [{ koleksi: 'pelangganCatatan', data: { id: 'x', nama: 'X', ciri: 'baru' }, ada: true, lama: { id: 'x', nama: 'X', ciri: '' } }], [], HAK_KRY);
ok('kiriman: pesanan jadi DIBAYAR (status, riwayatStatus, trxIdJual + diubah*) → boleh (peta §5 baris 1); ikut mengubah nilai → ditolak; pesanan yang sudah dibayar → ditolak; mengubah kartu pelanggan yang sudah ada → ditolak',
  !q1.tolak && !!q2.tolak && !!q3.tolak && !!q4.tolak, JSON.stringify([q1, q2, q3, q4]));
var besar = nota('Tunai', 17), lebih = nota('Tunai', 18);
ok('kiriman: 17 dokumen = 18 access call → masih boleh; 18 dokumen (19 access call) → ditolak di perangkat "pecah jadi dua nota, batas 17" (batas batch Firebase 20, sisa 2 — owner 24 Sep, tanpa cache)',
  BATAS_KIRIM_STAF === 18 && periksaKiriman(KRY, besar, [], HAK_KRY).accessCall === 18 && /batas 17\) — pecah jadi dua nota/.test(periksaKiriman(KRY, lebih, [], HAK_KRY).tolak || ''), JSON.stringify(periksaKiriman(KRY, lebih, [], HAK_KRY)));
ok('batas per akun: owner tanpa batas baris/hasil (0); Ben & karyawan 7 baris per nota, 8 hasil per adukan (terburuknya 17 access call — alat-uji/peta_akses.py --kiriman)',
  batasBarisNota(OWN) === 0 && batasHasilAdukan(OWN) === 0 && batasBarisNota(BEN) === 7 && batasBarisNota(KRY) === 7 && batasHasilAdukan(KRY) === 8);
// 39b no. 21: batas DOKUMEN per kiriman (nota & isian takar) = pagar perangkat tanpa baris jejak; kalimat pagar umum mengikuti isi kiriman
var takar18 = []; for (var it = 0; it < 18; it++) takar18.push({ koleksi: 'wadahLiteran', data: { id: 300 + it, tanggal: W.tanggal, tipe: 'karung' }, ada: false });
var pT = periksaKiriman(KRY, takar18, [], HAK_KRY);
ok('39b no. 21: batas dokumen per kiriman owner 0 (tanpa batas), Ben & karyawan 17 (= pagar 18 − 1 baris jejak); kiriman BUKAN nota yang terlalu besar ditolak "catat dalam dua kali" (tanpa kata nota), nota tetap "pecah jadi dua nota"',
  batasDokumenKirim(OWN) === 0 && batasDokumenKirim(BEN) === BATAS_KIRIM_STAF - 1 && batasDokumenKirim(KRY) === 17 && /batas 17\) — catat dalam dua kali$/.test(pT.tolak || '') && !/nota/.test(pT.tolak || ''), JSON.stringify(pT));
ok('kiriman: owner tidak diperiksa (payung owner, 0 access call); akun belum terdaftar ditolak apa pun isinya',
  periksaKiriman(OWN, lebih, [{ koleksi: 'penjualan', id: 1 }], {}).accessCall === 0 && periksaKiriman(BLM, nota('Tunai', 1), [], {}).tolak === 'Akun ini belum didaftarkan owner');

// ---- 6 · SATU baris jejak per kiriman bukan-owner memuat SEMUA dokumennya (owner poin 1-B)
var lima = nota('Tunai', 3).concat([{ koleksi: 'stokBahanLiteran', data: { id: 101.5, tipe: 'pakai' } }, { koleksi: 'strukKeluar', data: { id: 9, total: 40500 } }]);
var JK = jejakKiriman(KRY, lima, { idJejak: 555, kini: K.kini, perangkat: K.perangkat });
ok('jejak: kiriman 5 dokumen → SATU baris yang menyebut 5 (koleksi, id, ringkas), olehUid = uid penulis, ringkasnya "5 catatan"',
  JK.dokumen.length === 5 && JK.dokumen[3].koleksi === 'stokBahanLiteran' && JK.dokumen[3].id === '101.5' && JK.olehUid === 'uid-kry' && JK.oleh === 'Karyawan Contoh' && /^5 catatan/.test(JK.ringkas) && JK.id === 555, JSON.stringify(JK));

// ---- 7 · minta didaftarkan
var M1 = susunPermintaan(BLM, 'Baru Contoh', W.kini), M2 = susunPermintaan(KAS, 'Kasir', W.kini), M3 = susunPermintaan(BLM, 'x', W.kini), M4 = susunPermintaan(BEN, 'Ben', W.kini);
ok('minta didaftarkan: akun belum terdaftar → dokumen persis {uid, email, nama, pada}; kasir@ ditolak; nama < 2 huruf ditolak; akun yang sudah aktif tidak perlu minta',
  M1.data && Object.keys(M1.data).sort().join() === 'email,nama,pada,uid' && M1.data.uid === 'uid-baru' && !!M2.tolak && !!M3.tolak && !!M4.tolak, JSON.stringify([M1, M2.tolak]));

// ---- 8 · salinan antre (7b)
var simpanan = {}; var PENY = { baca: function (k) { return simpanan[k] || null; }, tulis: function (k, v) { simpanan[k] = v; } };
var A1 = buatAntre(PENY, 'sesi-1'); A1.tambah({ id: 'k1', pada: W.kini, akunUid: 'uid-kry', akunNama: 'Karyawan Contoh', peran: 'karyawan', dokumen: [{ koleksi: 'penjualan', data: { id: 1, diubahPada: '2026-09-24T03:00:00.000Z' } }] });
A1.tambah({ id: 'k2', pada: W.kini, akunUid: 'uid-kry', dokumen: [{ koleksi: 'penjualan', data: { id: 2, diubahPada: '2026-09-24T03:00:00.000Z' } }] });
var A2 = buatAntre(PENY, 'sesi-2');   // perangkat dimuat ulang
ok('antre: salinan TAHAN dimuat ulang (sesi baru membaca 2 kiriman); yang masih antre TIDAK bisa dibuang (keluar tidak menghapus diam-diam)', A2.belumTerkirim().length === 2 && A2.buang('k1') === false && A2.belumTerkirim().length === 2);
A2.tandaiDitolak('k2', 'permission-denied', W.kini); A2.konfirmasi('k1');
ok('antre: konfirmasi server → salinan hilang; ditolak → ditandai "ditolak" + alasan, tetap ada sampai owner memutuskan; buang hanya untuk yang ditolak',
  A2.belumTerkirim().length === 0 && A2.ditolak().length === 1 && A2.ditolak()[0].alasan === 'permission-denied' && A2.buang('k2') === true && A2.semua().length === 0);
var A3 = buatAntre(PENY, 'sesi-3'); var penuh = true; for (var i = 0; i < BATAS_ENTRI; i++) penuh = A3.tambah({ id: 'b' + i, dokumen: [] }).ok && penuh;
var lewat = A3.tambah({ id: 'lewat', dokumen: [] });
ok('antre: berbatas — kiriman ke-' + (BATAS_ENTRI + 1) + ' DITOLAK di perangkat, tidak ada salinan lama yang dibuang', penuh && !!lewat.tolak && A3.semua().length === BATAS_ENTRI && !A3.semua().some(function (x) { return x.id === 'lewat'; }));
simpanan = {}; var A4 = buatAntre(PENY, 'lama');
A4.tambah({ id: 'ada', dokumen: [{ koleksi: 'penjualan', data: { id: 11, diubahPada: '2026-09-24T03:00:00.000Z' } }] }); A4.tambah({ id: 'hilang', dokumen: [{ koleksi: 'penjualan', data: { id: 12, diubahPada: '2026-09-24T03:00:00.000Z' } }] });
var A5 = buatAntre(PENY, 'kini'); A5.tambah({ id: 'sesiini', dokumen: [{ koleksi: 'penjualan', data: { id: 13, diubahPada: '2026-09-24T03:00:00.000Z' } }] });
var server = { '11': { id: 11, diubahPada: '2026-09-24T03:00:00.000Z' } };
var H = A5.cocokkanSesudahSinkron(cekDariCache(function (kol, id) { return server[id] || null; }), W.kini);
ok('antre: sesudah sinkron, kiriman SESI LAIN yang dokumennya ada di server → dikonfirmasi; yang TIDAK ada → "ditolak server saat sinkron"; kiriman sesi ini (tab-nya masih menunggu jawaban) tidak disentuh',
  H.dikonfirmasi === 1 && H.ditolak === 1 && A5.ditolak().length === 1 && A5.ditolak()[0].id === 'hilang' && /saat sinkron/.test(A5.ditolak()[0].alasan) && A5.belumTerkirim().length === 1 && A5.belumTerkirim()[0].id === 'sesiini', JSON.stringify(H));
// audit 39b no. 18: kiriman terbit harga = dokumen catatan (ber-diubahPada) + katalog kasir ringkasanKasir/aktif yang ditulis APA ADANYA (kkMentah: tanpa diubahPada,
// tidak didengar koleksi.js → dokDiCache selalu null). Tab mati sebelum commit dijawab, server MENERIMA batch-nya → dulu katalog = false → seluruh kiriman "ditolak server".
simpanan = {}; var A6 = buatAntre(PENY, 'tab-mati'); var P6 = '2026-09-24T03:00:00.000Z';
var KAT6 = { koleksi: KK_KOLEKSI, data: { id: KK_ID, diperbaruiPada: P6, kemasan: [], merkKarung: [], bahanLiteran: {}, piutang: [], bayarBonTerhitung: [], bayarBonSejak: '' } };
A6.tambah({ id: 'terbit', dokumen: [{ koleksi: 'katalogHargaKarung', data: { id: 'Contoh', hargaPerKg: 14500, diubahPada: P6 } }, { koleksi: 'hargaTerbit', data: { id: 21, diubahPada: P6 } }, KAT6] });
A6.tambah({ id: 'terbitTolak', dokumen: [{ koleksi: 'katalogHargaKarung', data: { id: 'Hilang', hargaPerKg: 15000, diubahPada: P6 } }, KAT6] });
A6.tambah({ id: 'terbitTunda', dokumen: [{ koleksi: 'katalogHargaKarung', data: { id: 'Lama', hargaPerKg: 15000, diubahPada: P6 } }, KAT6] });
var server6 = { katalogHargaKarung: { Contoh: { id: 'Contoh', hargaPerKg: 14500, diubahPada: P6 }, Lama: { id: 'Lama', hargaPerKg: 14000 } }, hargaTerbit: { '21': { id: 21, diubahPada: P6 } } };
var ambil6 = function (kol, id) { return KOLEKSI.some(function (k) { return k.nama === kol; }) ? (server6[kol] || {})[id] || null : null; };   // = dokDiCache: koleksi di luar koleksi.js → null
var H6 = buatAntre(PENY, 'tab-baru').cocokkanSesudahSinkron(cekDariCache(ambil6, kkMentah), W.kini); var A7 = buatAntre(PENY, 'lihat');
ok('antre (39b no. 18): kiriman terbit harga dari tab mati yang DITERIMA server (katalog kasir ikut, tanpa diubahPada, tidak di cache) → dikonfirmasi, bukan "ditolak server"; katalog tidak menyelamatkan kiriman yang dokumen catatannya tidak ada di server (tetap ditolak) dan tidak memaksa yang belum bisa dipastikan (tetap menunggu)',
  !KOLEKSI.some(function (k) { return k.nama === KK_KOLEKSI; }) && H6.dikonfirmasi === 1 && H6.ditolak === 1 && H6.ditunda === 1 && A7.ditolak().length === 1 && A7.ditolak()[0].id === 'terbitTolak'
  && A7.belumTerkirim().length === 1 && A7.belumTerkirim()[0].id === 'terbitTunda', JSON.stringify(H6));
// data-lapisan DL-2 (perburuan bug 4 Des): antrean tulisan Firestore PER AKUN. Tablet offline menyimpan nota akun tablet, owner keluar lalu masuk dengan akun
// owner di tablet yang sama dan memuat ulang: nota itu ditahan SDK sampai akun tablet masuk lagi — tidak ada di cache owner, tetapi BUKAN ditolak.
(function () {
  simpanan = {}; var P2 = '2026-09-24T03:00:00.000Z'; var At = buatAntre(PENY, 'sesi-tablet');
  At.tambah({ id: 'notaTablet', pada: P2, akunUid: 'uid-tablet', akunNama: 'Orang Contoh', akunTablet: 'Tablet Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 31, diubahPada: P2 } }] });
  At.tambah({ id: 'notaTablet2', pada: P2, akunUid: 'uid-tablet', akunNama: 'Orang Contoh', akunTablet: 'Tablet Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 32, diubahPada: P2 } }] });
  At.tambah({ id: 'tabletSampai', pada: P2, akunUid: 'uid-tablet', akunNama: 'Orang Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 33, diubahPada: P2 } }] });
  At.tambah({ id: 'tabletTurunan', pada: P2, akunUid: 'uid-tablet', akunNama: 'Orang Contoh', peran: 'ben', dokumen: [{ koleksi: KK_KOLEKSI, data: { id: KK_ID } }] });
  At.tambah({ id: 'ownerAda', pada: P2, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', dokumen: [{ koleksi: 'penjualan', data: { id: 34, diubahPada: P2 } }] });
  At.tambah({ id: 'ownerHilang', pada: P2, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', dokumen: [{ koleksi: 'penjualan', data: { id: 35, diubahPada: P2 } }] });
  At.tambah({ id: 'lamaTanpaUid', pada: P2, akunNama: 'Owner', dokumen: [{ koleksi: 'penjualan', data: { id: 36, diubahPada: P2 } }] });
  var srv = { '33': { id: 33, diubahPada: P2 }, '34': { id: 34, diubahPada: P2 } };
  var Ao = buatAntre(PENY, 'sesi-owner'); var Hd = Ao.cocokkanSesudahSinkron(cekDariCache(function (kol, id) { return srv[id] || null; }, kkMentah), W.kini, 'uid-owner');
  var sisa = Ao.belumTerkirim().map(function (x) { return x.id; }).sort().join(), tolak = Ao.ditolak().map(function (x) { return x.id; }).sort().join();
  ok('antre (DL-2): sesudah sinkron akun OWNER, nota akun tablet yang belum ada di server TETAP menunggu (bukan "DITOLAK server"); nota tablet yang sudah ada di server dikonfirmasi; kiriman akun lain yang tak bisa dinilai (cuma katalog kasir) tidak dianggap sampai',
    sisa === 'notaTablet,notaTablet2,tabletTurunan' && tolak.indexOf('notaTablet') < 0 && tolak.indexOf('tablet') < 0 && Hd.akunLain === 3, JSON.stringify([Hd, sisa, tolak]));
  ok('antre (DL-2): kiriman AKUN SENDIRI tetap dinilai seperti dulu (ada di server → dikonfirmasi, tidak ada → ditolak saat sinkron); entri lama tanpa akunUid juga tetap dinilai',
    Hd.dikonfirmasi === 2 && Hd.ditolak === 2 && tolak === 'lamaTanpaUid,ownerHilang' && /saat sinkron/.test(Ao.ditolak()[0].alasan), JSON.stringify([Hd, tolak]));
  var KL = kalimatAkunLain(Ao.belumTerkirim(), 'uid-owner'), KL0 = kalimatAkunLain(Ao.belumTerkirim(), 'uid-tablet');
  ok('antre (DL-2): kartu Antrean kirim menyebut kiriman akun lain "menunggu akun <akun tablet> masuk lagi di perangkat ini" (satu kalimat per akun); dilihat dari akun tablet sendiri = tidak ada kalimat',
    KL.length === 1 && KL[0] === '3 kiriman menunggu akun Tablet Contoh masuk lagi di perangkat ini' && KL0.length === 0, JSON.stringify([KL, KL0]));
  srv['31'] = { id: 31, diubahPada: P2 };
  var Hb = buatAntre(PENY, 'sesi-tablet-lagi').cocokkanSesudahSinkron(cekDariCache(function (kol, id) { return srv[id] || null; }, kkMentah), W.kini, 'uid-tablet');
  ok('antre (DL-2): akun tablet masuk lagi (sesi baru, antreannya terkirim) → kirimannya dinilai lagi seperti biasa: yang sampai dikonfirmasi, yang tidak ada ditolak',
    Hb.akunLain === 0 && Hb.ditolak === 1 && Hb.dikonfirmasi === 2, JSON.stringify(Hb));
})();
// data-lapisan DL-1 (perburuan bug 4 Des): absen jaga tablet (jagaLog — dibaca owner saja) yang tertunda lalu aplikasinya dibuka ulang: server menerimanya, tetapi
// cache akun tablet tidak pernah memuat jagaLog → dulu dicap "ditolak server saat sinkron". Turunan bawaan (turunanSinkron + pendengarPeran) menyaringnya.
(function () {
  simpanan = {}; var P1 = '2026-09-24T01:00:00.000Z'; var dengarBen = pendengarPeran(BEN).map(function (p) { return p.nama; });
  var Al = buatAntre(PENY, 'sesi-pagi');
  Al.tambah({ id: 'absen', pada: P1, akunUid: 'uid-ben', akunNama: 'Ben Contoh', peran: 'ben', dokumen: [{ koleksi: 'jagaLog', data: { id: 'j1', diubahPada: P1 } }] });
  Al.tambah({ id: 'absenNota', pada: P1, akunUid: 'uid-ben', akunNama: 'Ben Contoh', peran: 'ben', dokumen: [{ koleksi: 'jagaLog', data: { id: 'j2', diubahPada: P1 } }, { koleksi: 'penjualan', data: { id: 41, diubahPada: P1 } }] });
  Al.tambah({ id: 'notaHilang', pada: P1, akunUid: 'uid-ben', akunNama: 'Ben Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 42, diubahPada: P1 } }] });
  Al.tambah({ id: 'absenNotaHilang', pada: P1, akunUid: 'uid-ben', akunNama: 'Ben Contoh', peran: 'ben', dokumen: [{ koleksi: 'jagaLog', data: { id: 'j3', diubahPada: P1 } }, { koleksi: 'penjualan', data: { id: 43, diubahPada: P1 } }] });
  Al.tambah({ id: 'uangOwner', pada: P1, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', dokumen: [{ koleksi: 'pengeluaranHarian', data: { id: 44, diubahPada: P1 } }] });
  var cacheBen = { penjualan: { '41': { id: 41, diubahPada: P1 } } };
  var ambilBen = function (kol, id) { return dengarBen.indexOf(kol) >= 0 ? (cacheBen[kol] || {})[id] || null : null; };   // = dokDiCache akun Ben: koleksi tak didengar → null
  var Hj = buatAntre(PENY, 'sesi-siang').cocokkanSesudahSinkron(cekDariCache(ambilBen, turunanSinkron(kkMentah, dengarBen)), W.kini, 'uid-ben'); var Aj = buatAntre(PENY, 'lihat-dl1');
  var tolakJ = Aj.ditolak().map(function (x) { return x.id; }).sort().join(), sisaJ = Aj.belumTerkirim().map(function (x) { return x.id; }).join();
  ok('antre (DL-1): absen jaga tablet (koleksi yang tidak didengar akun Ben) yang tertunda lalu dibuka ulang → dikonfirmasi, bukan "ditolak server"; absen + nota yang notanya sampai → dikonfirmasi',
    dengarBen.indexOf('jagaLog') < 0 && Hj.dikonfirmasi === 2 && tolakJ.indexOf('absen,') < 0 && tolakJ !== 'absen' && Aj.semua().every(function (x) { return x.id !== 'absen' && x.id !== 'absenNota'; }), JSON.stringify([Hj, tolakJ, sisaJ]));
  ok('antre (DL-1): nota yang TIDAK ada di server tetap ditolak (sendiri atau bersama absen jaga); kiriman owner di tablet (koleksi uang, tidak didengar Ben) TIDAK ikut dianggap sampai — tetap menunggu akun owner',
    Hj.ditolak === 2 && tolakJ === 'absenNotaHilang,notaHilang' && sisaJ === 'uangOwner' && Hj.akunLain === 1, JSON.stringify([Hj, tolakJ, sisaJ]));
  var T0 = turunanSinkron(kkMentah, ['penjualan']);
  ok('antre (DL-1): turunanSinkron — katalog kasir selalu turunan; koleksi tak didengar turunan hanya untuk kiriman akun sendiri; koleksi yang didengar selalu menilai',
    T0(KK_KOLEKSI, false) === true && T0(KK_KOLEKSI, true) === true && T0('jagaLog', false) === true && T0('jagaLog', true) === false && T0('penjualan', false) === false && T0('penjualan', true) === false);
})();
// firebase.js tidak bisa dimuat di jsc (impor URL Firebase): bagian salinan antre-nya (segarkanLokal, cocokkanAntre, antreLokal, buangDitolak, periksaSambungan)
// diambil APA ADANYA dan dijalankan dengan antrean asli, cache asli (toko.js dokDiCache), akses.js & antre-lokal.js asli. waitForPendingWrites tiruan langsung
// selesai; drainMicrotasks() menjalankan .then-nya. setTimeout tiruan: jeda 0 langsung jalan, batas tunggu (ms > 0) tidak pernah habis.
function rakitAntreFb(st, A, sesi) {
  var F0 = SUMBER.firebase, i = F0.indexOf('let _cocokJalan = false;'), j = F0.indexOf('/** Owner menulis ulang kiriman yang ditolak ATAS NAMANYA', i);
  var iS = F0.indexOf('const segarkanLokal = () =>'), jS = F0.indexOf('\n', iS), iP = F0.indexOf('export async function periksaSambungan(ms) {'), jP = F0.indexOf('\n}\n', iP);
  if (i < 0 || j < 0 || iS < 0 || iP < 0 || jP < 0) return null;
  var kode = (F0.slice(iS, jS) + '\n' + F0.slice(i, j) + F0.slice(iP, jP + 2)).replace(/^export /gm, '');
  return new Function('status', 'antre', 'SESI', 'waitForPendingWrites', 'db', 'beriTahu', 'setTimeout',
    kode + '\nreturn { segarkanLokal: segarkanLokal, cocokkanAntre: cocokkanAntre, antreLokal: antreLokal, buangDitolak: buangDitolak, periksaSambungan: periksaSambungan };')
    (st, A, sesi, function () { return Promise.resolve(); }, {}, function () {}, function (f, ms) { if (!ms) f(); return 0; });
}
// data-lapisan DL-1 dibetulkan (tinjauan): pendengar yang DITOLAK rules (status.ditolak) dulu dibuang dari daftar didengar → koleksinya dianggap turunan → kiriman
// akun sendiri yang isinya hanya koleksi itu DIKONFIRMASI dan salinannya dihapus walau server menolaknya. Contoh: karcis ambil nanti (ambilBarang) tayang sebelum
// rules-nya terbit — pendengar & tulisannya sama-sama ditolak; tablet dibuka ulang → karcis lenyap tanpa pil DITOLAK.
(function () {
  simpanan = {}; var P = '2026-09-24T02:30:00.000Z'; var A0 = buatAntre(PENY, 'sesi-tablet-mati');
  A0.tambah({ id: 'karcisAmbil', pada: P, akunUid: 'uid-ben', akunNama: 'Ben Contoh', peran: 'ben', dokumen: [{ koleksi: 'ambilBarang', data: { id: 'ab-contoh', diubahPada: P } }] });
  A0.tambah({ id: 'absenJaga', pada: P, akunUid: 'uid-ben', akunNama: 'Ben Contoh', peran: 'ben', dokumen: [{ koleksi: 'jagaLog', data: { id: 'j-contoh', diubahPada: P } }] });
  pasok('ambilBarang', []);
  var st = { akun: BEN, ditolak: ['ambilBarang'], lokal: {} }, Ab = buatAntre(PENY, 'sesi-tablet-baru'), FB = rakitAntreFb(st, Ab, 'sesi-tablet-baru');
  if (FB) { FB.cocokkanAntre(); drainMicrotasks(); }
  var tolak = Ab.ditolak().map(function (x) { return x.id; }).join(), sisa = Ab.semua().map(function (x) { return x.id + ':' + x.keadaan; }).join();
  ok('DL-1 dibetulkan: kiriman akun sendiri ke koleksi yang pendengarnya DITOLAK rules (karcis ambil nanti, rules belum terbit) dan dokumennya tidak ada di server → tetap "DITOLAK", salinannya tidak dihapus; absen jaga (koleksi yang memang tidak didengar akun ini) tetap dikonfirmasi',
    !!FB && pendengarPeran(BEN).some(function (p) { return p.nama === 'ambilBarang'; }) && tolak === 'karcisAmbil' && /saat sinkron/.test((Ab.ditolak()[0] || {}).alasan || '') && sisa === 'karcisAmbil:ditolak', JSON.stringify([tolak, sisa]));
})();
// data-lapisan DL-2 dibetulkan (tinjauan): HP staf offline mencatat nota, owner menonaktifkan akun staf itu, HP dimuat ulang lalu tersambung — antrean Firestore
// staf terkirim dan DITOLAK rules (aktif false), akunnya sendiri tidak menilai (tanpa pendengar). Dulu (DL-2) owner yang masuk di HP itu cuma membaca "1 kiriman
// menunggu akun Ben Contoh masuk lagi" selamanya: tanpa tulis ulang, tanpa buang, ikut memakan batas 300. Sekarang sesi owner (pendengar aksesAkun) menilainya.
(function () {
  var P = '2026-09-24T02:40:00.000Z';
  var isi = function () { simpanan = {}; var A0 = buatAntre(PENY, 'sesi-hp-staf');
    A0.tambah({ id: 'notaMati', pada: P, akunUid: 'uid-ben', akunNama: 'Ben Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 71, diubahPada: P } }] });
    A0.tambah({ id: 'notaMatiSampai', pada: P, akunUid: 'uid-ben', akunNama: 'Ben Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 72, diubahPada: P } }] });
    A0.tambah({ id: 'notaAktif', pada: P, akunUid: 'uid-kry', akunNama: 'Karyawan Contoh', peran: 'karyawan', dokumen: [{ koleksi: 'penjualan', data: { id: 73, diubahPada: P } }] }); };
  pasok('penjualan', [{ id: 72, diubahPada: P }]);
  // sesi bukan-owner lain (akun tablet) di HP itu: daftar akun tidak terbaca (aksesAkun owner saja) → tidak tahu Ben dinonaktifkan → nota Ben yang belum ada di
  // server tetap menunggu (yang sudah sampai dikonfirmasi seperti DL-2)
  var TAB = keadaanAkun('tablet.contoh@tokoberasmiqbal.web.app', 'uid-tab', { uid: 'uid-tab', nama: 'Tablet Contoh', peran: 'ben', aktif: true });
  isi(); pasok('aksesAkun', []); pasok('penjualan', [{ id: 72, diubahPada: P }, { id: 74, diubahPada: P }]);
  buatAntre(PENY, 'sesi-tablet-lama').tambah({ id: 'notaTab', pada: P, akunUid: 'uid-tab', akunNama: 'Tablet Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 74, diubahPada: P } }] });
  var Ak = buatAntre(PENY, 'sesi-tablet-hp'), FK = rakitAntreFb({ akun: TAB, ditolak: [], lokal: {} }, Ak, 'sesi-tablet-hp'); if (FK) { FK.cocokkanAntre(); drainMicrotasks(); }
  var sisaK = Ak.semua().map(function (x) { return x.id + ':' + x.keadaan; }).join();
  isi(); pasok('penjualan', [{ id: 72, diubahPada: P }]); pasok('aksesAkun', [{ id: 'uid-ben', uid: 'uid-ben', nama: 'Ben Contoh', email: 'ben.contoh@tokoberasmiqbal.web.app', peran: 'ben', aktif: false },
    { id: 'uid-kry', uid: 'uid-kry', nama: 'Karyawan Contoh', email: 'kry.contoh@tokoberasmiqbal.web.app', peran: 'karyawan', aktif: true }]);
  var Ao = buatAntre(PENY, 'sesi-owner-hp'), FO = rakitAntreFb({ akun: OWN, ditolak: [], lokal: {} }, Ao, 'sesi-owner-hp');
  var AL0 = FO ? FO.antreLokal() : { akunLain: [] };
  if (FO) { FO.cocokkanAntre(); drainMicrotasks(); }
  var tolak = Ao.ditolak().map(function (x) { return x.id; }).join(), sisa = Ao.belumTerkirim().map(function (x) { return x.id; }).join(), x = Ao.ditolak()[0] || {}, AL = FO ? FO.antreLokal() : { akunLain: [] };
  ok('DL-2 dibetulkan: sesi bukan-owner (akun tablet lain) di HP itu tidak membaca daftar akun → sesudah menilai kirimannya sendiri, nota Ben yang belum sampai tetap menunggu (tidak ditolak), yang sudah sampai dikonfirmasi, nota akun aktif tetap menunggu',
    !!FK && sisaK === 'notaMati:antre,notaAktif:antre', sisaK);
  ok('DL-2 dibetulkan: owner masuk di HP staf yang akunnya DINONAKTIFKAN — nota akun itu yang tidak ada di server pindah ke daftar DITOLAK (alasan menyebut akunnya dinonaktifkan) dan bisa dibuang; yang sudah sampai dikonfirmasi; kiriman akun yang masih AKTIF tetap menunggu akunnya',
    !!FO && tolak === 'notaMati' && x.alasan === 'akun pengirimnya (Ben Contoh) sudah dinonaktifkan owner — server tidak menerima kirimannya' && sisa === 'notaAktif'
    && AL.akunLain.join('|') === '1 kiriman menunggu akun Karyawan Contoh masuk lagi di perangkat ini' && FO.buangDitolak('notaMati') === true && Ao.semua().length === 1, JSON.stringify([tolak, sisa, x.alasan, AL.akunLain]));
  ok('DL-2 dibetulkan: sebelum dinilai, kartu Antrean kirim tidak menyuruh akun nonaktif "masuk lagi" — kirimannya disebut akan dinilai begitu tersambung',
    AL0.akunLain.join('|') === '2 kiriman akun Ben Contoh yang sudah dinonaktifkan owner — dinilai begitu tersambung, yang tidak sampai pindah ke daftar ditolak|1 kiriman menunggu akun Karyawan Contoh masuk lagi di perangkat ini', JSON.stringify(AL0.akunLain));
  ok('DL-2 dibetulkan (akses.js aksesDicabut): aksesAkun aktif:false atau peran tidak dikenal = dicabut; aktif dengan peran sah = tidak; tanpa dokumen = tidak tahu (false)',
    aksesDicabut({ uid: 'u1', peran: 'ben', aktif: false }) === true && aksesDicabut({ uid: 'u2', peran: 'owner', aktif: true }) === true && aksesDicabut({ uid: 'u3', peran: 'karyawan', aktif: true }) === false
    && aksesDicabut(null) === false && aksesDicabut({ id: 'u4', peran: 'ben' }) === true);
  pasok('aksesAkun', []); pasok('penjualan', []); simpanan = {};
})();
// data-lapisan DL-4 (perburuan bug 4 Des): ringkasan cek bon (bonPublik) & tautan beku Dasbor (dasborPublik) ditulis apa adanya TANPA diubahPada. Aplikasi
// mati sebelum server mengaku → di sesi berikutnya pencocok selalu "belum pasti" walau dokumennya sudah ada di server: "1 belum terkirim" menempel selamanya.
(function () {
  simpanan = {}; var P4 = '2026-09-24T02:00:00.000Z'; var dengarOwn = pendengarPeran(OWN).map(function (p) { return p.nama; });
  var Ab = buatAntre(PENY, 'sesi-hp-mati');
  Ab.tambah({ id: 'cekBon', pada: P4, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', dokumen: [{ koleksi: 'bonPublik', data: { id: 'tautan-contoh', diperbarui: P4, bon: [] } }] });
  Ab.tambah({ id: 'tautanDasbor', pada: P4, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', dokumen: [{ koleksi: 'dasborPublik', data: { id: 'beku-contoh', dibuat: P4 } }] });
  Ab.tambah({ id: 'cekBonNotaHilang', pada: P4, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', dokumen: [{ koleksi: 'penjualan', data: { id: 51, diubahPada: P4 } }, { koleksi: 'bonPublik', data: { id: 'tautan-contoh', diperbarui: P4 } }] });
  Ab.tambah({ id: 'cekBonNotaAda', pada: P4, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', dokumen: [{ koleksi: 'penjualan', data: { id: 52, diubahPada: P4 } }, { koleksi: 'bonPublik', data: { id: 'tautan-contoh', diperbarui: P4 } }] });
  var cacheO = { bonPublik: { 'tautan-contoh': { id: 'tautan-contoh', diperbarui: P4, bon: [] } }, dasborPublik: { 'beku-contoh': { id: 'beku-contoh', dibuat: P4 } }, penjualan: { '52': { id: 52, diubahPada: P4 } } };
  var ambilO = function (kol, id) { return (cacheO[kol] || {})[id] || null; };
  var hasil3 = [0, 1, 2].map(function (i) { return buatAntre(PENY, 'sesi-ke-' + i).cocokkanSesudahSinkron(cekDariCache(ambilO, turunanSinkron(kkMentah, dengarOwn)), W.kini, 'uid-owner'); });
  var Ak = buatAntre(PENY, 'lihat-dl4'); var H4 = hasil3[0];
  ok('antre (DL-4): ringkasan cek bon & tautan Dasbor yang tertinggal di salinan antre (dokumennya ada di server, tanpa diubahPada) → dikonfirmasi di sesi berikutnya, tidak menempel "belum terkirim"; kiriman campuran dinilai dari dokumen catatannya (nota ada → sampai, nota hilang → ditolak)',
    dengarOwn.indexOf('bonPublik') >= 0 && dengarOwn.indexOf('dasborPublik') >= 0 && H4.dikonfirmasi === 3 && H4.ditolak === 1 && H4.ditunda === 0 && Ak.belumTerkirim().length === 0
    && Ak.ditolak().length === 1 && Ak.ditolak()[0].id === 'cekBonNotaHilang' && hasil3[1].dikonfirmasi === 0 && hasil3[2].ditunda === 0, JSON.stringify(hasil3));
  var T4 = turunanSinkron(kkMentah, dengarOwn);
  ok('antre (DL-4): turunanSinkron — bonPublik & dasborPublik turunan untuk kiriman akun sendiri (walau didengar owner), kiriman akun lain tetap dinilai',
    T4('bonPublik', false) === true && T4('dasborPublik', false) === true && T4('bonPublik', true) === false && T4('penjualan', false) === false && TURUNAN_PUBLIK.join() === 'bonPublik,dasborPublik');
})();

// ---- 8a · ARS-3 (perburuan bug 4 Des 2026): kiriman staf yang SUDAH MASUK lalu dikirim ulang Firebase ditolak sebagai UBAH (permission-denied).
// Sebelum dicap ditolak, dokumennya dibaca dari server: 'masuk' HANYA bila semua dokumen catatan ada & isinya SAMA (urutan kolom bebas, capServer tidak ikut).
(function () {
  var P = '2026-09-24T03:00:00.000Z';
  var nota = { id: 9101, trxId: 'T9101', tanggal: '2026-09-24', jam: '10:00', jenis: 'karung', namaProduk: 'Beras Contoh', totalKg: 50, hargaTotal: 600000, caraBayar: 'Tunai',
    baris: [{ merk: 'Beras Contoh', kg: 50, harga: 600000 }], bayar: { tunai: 600000, kembali: 0 }, oleh: 'Ben Contoh', olehUid: 'uid-ben', diubahOleh: 'Ben Contoh', diubahOlehUid: 'uid-ben', diubahPada: P };
  var stok = { id: 9102, tipe: 'pakai', merk: 'Kantong Contoh', jumlah: 2, oleh: 'Ben Contoh', olehUid: 'uid-ben', diubahPada: P };
  var kat = { id: KK_ID, diperbaruiPada: P, kemasan: [], merkKarung: [], bahanLiteran: {}, piutang: [], bayarBonTerhitung: [], bayarBonSejak: '' };
  var KIRIM = [{ koleksi: 'penjualan', data: nota }, { koleksi: 'stokBahanLiteran', data: stok }, { koleksi: KK_KOLEKSI, data: kat }];
  var balik = function (o) { var x = {}; Object.keys(o).reverse().forEach(function (k) { x[k] = JSON.parse(JSON.stringify(o[k])); }); return x; };
  var CAP = { seconds: 1790000000, nanoseconds: 0 };
  var SRV = function () { return { penjualan: { '9101': Object.assign(balik(nota), { capServer: CAP }) }, stokBahanLiteran: { '9102': Object.assign(balik(stok), { capServer: CAP }) } }; };
  var turunan = function (k) { return kkMentah(k) || k === 'bonPublik' || k === 'dasborPublik'; };
  var dibaca = [];
  var pembaca = function (srv, galat) { return function (kol, id) { dibaca.push(kol + '/' + id); if (galat && galat[kol + '/' + id]) return Promise.reject({ code: 'unavailable' }); return Promise.resolve(((srv[kol] || {})[id]) || null); }; };
  var nilai = function (dok, srv, galat, batas) { var h = null; dibaca = []; nilaiKirimanDitolak(dok, pembaca(srv, galat), turunan, batas === undefined ? 17 : batas).then(function (r) { h = r; }, function (e) { h = 'GALAT ' + e; }); drainMicrotasks(); return h; };
  var h1 = nilai(KIRIM, SRV()), baca1 = dibaca.slice();
  ok('ARS-3: kiriman staf ditolak, semua dokumen catatan ADA di server dengan isi SAMA (urutan kolom beda, capServer jam server) → "masuk"; katalog kasir (turunan) tidak dibaca',
    h1 === 'masuk' && baca1.length === 2 && baca1.indexOf(KK_KOLEKSI + '/' + KK_ID) < 0, JSON.stringify([h1, baca1]));
  var s2 = SRV(); delete s2.stokBahanLiteran['9102'];
  var s3 = SRV(); s3.penjualan['9101'].diubahPada = '2026-09-24T05:00:00.000Z'; s3.penjualan['9101'].diubahOleh = 'Owner'; s3.penjualan['9101'].hargaTotal = 590000;
  var s3b = SRV(); s3b.penjualan['9101'].diubahPada = '2026-09-24T05:00:00.000Z';
  var s4 = SRV(); s4.penjualan['9101'].baris = [{ merk: 'Beras Contoh', kg: 25, harga: 600000 }];
  var s5 = SRV(); s5.penjualan['9101'].catatan = 'tambahan owner';
  var h2 = nilai(KIRIM, s2), h3 = nilai(KIRIM, s3), h3b = nilai(KIRIM, s3b), h4 = nilai(KIRIM, s4), h5 = nilai(KIRIM, s5), h6 = nilai(KIRIM, SRV(), { 'stokBahanLiteran/9102': 1 });
  ok('ARS-3: satu dokumen TIDAK ADA di server → "ditolak"; tak terbaca (galat baca) → "ditolak"', h2 === 'ditolak' && h6 === 'ditolak', JSON.stringify([h2, h6]));
  ok('ARS-3: owner sudah mengubah dokumennya (diubahPada server LEBIH BARU) → "ditolak" — ubahan staf yang ditolak sungguhan tidak dianggap masuk; diubahPada lebih baru SAJA pun ditolak (bukan aturan ">=")',
    h3 === 'ditolak' && h3b === 'ditolak', JSON.stringify([h3, h3b]));
  ok('ARS-3: beda di kolom bersarang (baris nota) atau kolom tambahan di server → "ditolak"', h4 === 'ditolak' && h5 === 'ditolak', JSON.stringify([h4, h5]));
  var BANYAK = []; var SB = { penjualan: {} }; for (var i = 0; i < 18; i++) { var d = { id: 9200 + i, diubahPada: P }; BANYAK.push({ koleksi: 'penjualan', data: d }); SB.penjualan[String(9200 + i)] = JSON.parse(JSON.stringify(d)); }
  var h7 = nilai(BANYAK, SB), baca7 = dibaca.length, h7b = nilai(BANYAK.slice(0, 17), SB);
  var h8 = nilai([{ koleksi: KK_KOLEKSI, data: kat }, { koleksi: 'bonPublik', data: { id: 'b1' } }], { bonPublik: { b1: { id: 'b1' } } }), baca8 = dibaca.length;
  ok('ARS-3: lebih dari 17 dokumen (batas kiriman staf) → "ditolak" tanpa membaca server; 17 dokumen sama → "masuk"; kiriman tanpa dokumen catatan (cuma turunan) → "ditolak" tanpa membaca',
    h7 === 'ditolak' && baca7 === 0 && h7b === 'masuk' && h8 === 'ditolak' && baca8 === 0, JSON.stringify([h7, baca7, h7b, h8, baca8]));
  ok('ARS-3: nasibKiriman — dokumen null / undefined / bukan objek → "ditolak"; capServer cuma di kiriman atau cuma di server tidak membedakan; NaN = NaN',
    nasibKiriman([{ koleksi: 'penjualan', data: { id: 1 } }], [null]) === 'ditolak' && nasibKiriman([{ koleksi: 'penjualan', data: { id: 1 } }], [undefined]) === 'ditolak'
    && nasibKiriman([{ koleksi: 'penjualan', data: { id: 1 } }], ['x']) === 'ditolak' && nasibKiriman([], []) === 'ditolak'
    && nasibKiriman([{ koleksi: 'penjualan', data: { id: 1, capServer: { s: 1 } } }], [{ id: 1 }]) === 'masuk' && samaIsiServer({ id: 1, n: NaN }, { n: NaN, id: 1 }) && !samaIsiServer({ id: 1, a: [1, 2] }, { id: 1, a: [2, 1] }));
})();

// ---- 8b · audit 39b no. 45 (owner 30 Sep): kiriman ditolak yang ditulis ulang owner MEMBAWA pencatat asli — owner tercatat sebagai penulis ulang
(function () {
  var kK = { perangkat: 'Tablet Contoh', lokasi: 'toko', kini: '2026-09-24T02:00:00.000Z' }, kO = { perangkat: 'HP Owner Contoh', lokasi: 'toko', kini: W.kini };
  var nota = beriAtribusiAkun({ id: 9031, trxId: 'T9031', tanggal: '2026-09-24', jam: '09:00', jenis: 'karung', namaProduk: 'Beras Contoh', totalKg: 5, hargaTotal: 60000, caraBayar: 'Tunai', namaPelanggan: '' }, KRY, kK, false);
  var pes = beriAtribusiAkun({ id: 9032, status: 'dibayar', oleh: 'Owner', olehUid: 'uid-owner', perangkat: 'HP Owner Contoh' }, KRY, kK, true);
  var dua = beriAtribusiAkun({ id: 9033, oleh: 'Ben Contoh', olehUid: 'uid-ben', pencatatAsli: { nama: 'Ben Contoh', uid: 'uid-ben', peran: 'ben', perangkat: 'Tablet Contoh', pada: '' } }, KRY, kK, true);
  var kat = { id: KK_ID, diperbaruiPada: kK.kini, kemasan: [], merkKarung: [], bahanLiteran: {}, piutang: [], bayarBonTerhitung: [], bayarBonSejak: '' };
  var E = { id: 'k45', pada: kK.kini, akunUid: 'uid-kry', akunNama: 'Karyawan Contoh', peran: 'karyawan', keadaan: 'ditolak', alasan: 'permission-denied',
    dokumen: [{ koleksi: 'penjualan', data: nota }, { koleksi: 'pesanan', data: pes }, { koleksi: KK_KOLEKSI, data: kat }, { koleksi: 'penjualan', data: dua }] };
  var T = susunTulisUlang(E);
  // = penulis pusat tulisBerkas untuk akun owner: katalog kasir apa adanya (kkMentah), selebihnya beriAtribusiAkun + baris jejak per dokumen (jejakTulisUlang)
  var D = T.dokumen.map(function (x) { return kkMentah(x.koleksi) ? x.data : beriAtribusiAkun(x.data, OWN, kO, x.data.id !== 9031); });
  var n = D[0], p = D[1], k = D[2], d2 = D[3], a = n.pencatatAsli || {};
  ok('tulis ulang (39b no. 45): nota karyawan yang ditolak lalu ditulis ulang owner — pencatat (oleh, olehUid, perangkat) TETAP karyawan; owner tercatat sebagai penulis ulang (diubahOleh/Uid/Perangkat); pencatatAsli = akun kiriman (nama, uid, peran, perangkat, jam kirim)',
    n.oleh === 'Karyawan Contoh' && n.olehUid === 'uid-kry' && n.perangkat === 'Tablet Contoh' && n.diubahOleh === 'Owner' && n.diubahOlehUid === 'uid-owner' && n.diubahPerangkat === 'HP Owner Contoh' && n.diubahPada === W.kini
    && a.nama === 'Karyawan Contoh' && a.uid === 'uid-kry' && a.peran === 'karyawan' && a.perangkat === 'Tablet Contoh' && a.pada === kK.kini && JSON.stringify(T.asli) === JSON.stringify(a), JSON.stringify(n));
  ok('tulis ulang (39b no. 45): ubahan pesanan — pencipta pesanan tetap (owner), yang mengubah lewat kiriman ditolak tercatat di pencatatAsli; katalog kasir ditulis APA ADANYA (tanpa pencatatAsli); pencatatAsli yang sudah ada tidak ditimpa',
    p.oleh === 'Owner' && p.olehUid === 'uid-owner' && p.pencatatAsli && p.pencatatAsli.uid === 'uid-kry' && p.diubahOlehUid === 'uid-owner'
    && JSON.stringify(k) === JSON.stringify(kat) && d2.pencatatAsli.uid === 'uid-ben' && d2.diubahOlehUid === 'uid-owner', JSON.stringify([p, k, d2.pencatatAsli]));
  // riwayat (rwSemuaNota) & struk (notaDariBaris → susunStruk, "Dilayani …") membaca kolom oleh
  pasok('penjualan', [n]); var R = rwSemuaNota().find(function (r) { return r.id === '9031'; }) || {};
  var St = susunStruk(notaDariBaris([n]), null, { sertakan: { pelayan: true } }); var teksSt = St ? St.baris ? JSON.stringify(St.baris) : JSON.stringify(St) : '';
  // jejak Sistem (ssJejak): baris jejak owner dari penulis pusat untuk nota itu
  var log = jejakTulisUlang({ id: 9900, pada: W.kini, aksi: 'tulis', koleksi: 'penjualan', idDok: '9031', oleh: n.diubahOleh, olehUid: 'uid-owner', perangkat: kO.perangkat, ringkas: ringkasDok(n) }, T.asli);
  pasok('logAktivitas', [log]); var J = ssJejak(new Date(), [], '').tampil[0] || {};
  ok('tulis ulang (39b no. 45): riwayat penjualan & struk menyebut pencatat asli; jejak Sistem menulis "ditulis ulang owner, pencatat asli …" dengan owner sebagai penulisnya, uid asli di kolom pencatatAsli',
    R.oleh === 'Karyawan Contoh' && teksSt.indexOf('Dilayani: Karyawan Contoh') >= 0 && J.oleh === 'Owner' && /ditulis ulang owner, pencatat asli Karyawan Contoh \(karyawan\)/.test(J.teks)
    && log.pencatatAsli.uid === 'uid-kry' && log.olehUid === 'uid-owner', JSON.stringify([R.oleh, J, teksSt.slice(0, 200)]));
  pasok('penjualan', []); pasok('logAktivitas', []);
})();
// data-lapisan DL-3 (perburuan bug 4 Des): owner membatalkan nota bon yang sudah dibayar sebagian = SATU kiriman (tanda batal + HAPUS pelunasan & kantong). Server
// menolaknya, perangkat dimuat ulang, owner menekan "tulis ulang atas nama owner". Fungsi tulisUlangDitolak diambil dari firebase.js APA ADANYA dan dijalankan
// dengan antrean asli + penjaga bulan terkunci asli; tulisBerkas tiruan = penulis simulasi (tulisDokumen) — panggilan sampai di sana sebelum await pertama.
(function () {
  var F0 = SUMBER.firebase, kepala = 'export async function tulisUlangDitolak(id, ubah) {', iT = F0.indexOf(kepala), tubuh = iT > 0 ? F0.slice(iT + kepala.length, F0.indexOf('\n}\n', iT)) : '';
  var buat = tubuh ? new Function('status', 'antre', 'susunTulisUlang', 'jagaKunci', 'tulisBerkas', 'segarkanLokal', 'beriTahu', 'return async function (id, ubah) {' + tubuh + '\n};') : null;
  var nota = { id: 9051, trxId: 'T9051', tanggal: '2026-09-24', jam: '09:00', jenis: 'karung', namaProduk: 'Beras Contoh', totalKg: 10, hargaTotal: 120000, caraBayar: 'Kredit', namaPelanggan: 'Pelanggan Contoh', oleh: 'Owner', olehUid: 'uid-owner' };
  var bayar = { id: 9052, tanggal: '2026-09-24', tipe: 'bayar', nama: 'Pelanggan Contoh', nominal: 50000, notaId: 9051 }, kantong = { id: 9051.5, tanggal: '2026-09-24', tipe: 'pakai', jumlah: 1 };
  var siapkan = function (bayarTgl) {
    pasok('penjualan', [nota]); pasok('piutangMutasi', [Object.assign({}, bayar, { tanggal: bayarTgl || bayar.tanggal })]); pasok('stokBahanLiteran', [kantong]);
    simpanan = {}; var A0 = buatAntre(PENY, 'sesi-batal');
    A0.tambah({ id: 'k-dl3', pada: W.kini, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', dokumen: [{ koleksi: 'penjualan', data: Object.assign({}, nota, { dibatalkan: true, diubahOleh: 'Owner', diubahPada: W.kini }) }],
      hapus: [{ koleksi: 'piutangMutasi', id: '9052' }, { koleksi: 'stokBahanLiteran', id: '9051.5' }] });
    A0.tandaiDitolak('k-dl3', 'permission-denied', W.kini);
    return buatAntre(PENY, 'sesi-dimuat-ulang');
  };
  var jalankan = function (Ab) { var rekam = []; var fn = buat && buat({ akun: { jenis: 'owner' } }, Ab, susunTulisUlang, jagaKunci, function (d, hp, o) { rekam.push({ d: d, h: hp, o: o }); return tulisDokumen(d, hp, o); }, function () {}, function () {});
    var hasil = null; if (fn) fn('k-dl3').then(function (r) { hasil = r; }); return { rekam: rekam, hasil: function () { return hasil; } }; };
  var B = siapkan(), adaAwal = !!dokDiCache('piutangMutasi', '9052') && !!dokDiCache('stokBahanLiteran', '9051.5'), x = B.ditolak()[0] || {}, R = jalankan(B), rk = R.rekam[0] || { h: [], o: {} };
  var adaBayar = !!dokDiCache('piutangMutasi', '9052'), adaKantong = !!dokDiCache('stokBahanLiteran', '9051.5');   // dokDiCache = nama koleksi Firestore (cacheMentah memakai nama cache)
  var nB = dokDiCache('penjualan', '9051') || {};
  ok('DL-3: salinan antre menyimpan daftar HAPUS kiriman (tahan dimuat ulang, juga sesudah ditolak); tulis ulang atas nama owner mengirim tanda batal BERSAMA pencabutan pelunasan & kantong → nota batal, bayar sebagiannya & kantongnya hilang (tidak setengah jalan); jejak hapus menyebut tulis ulang',
    !!buat && adaAwal && JSON.stringify(x.hapus) === JSON.stringify([{ koleksi: 'piutangMutasi', id: '9052' }, { koleksi: 'stokBahanLiteran', id: '9051.5' }]) && R.rekam.length === 1 && (rk.h || []).length === 2
    && nB.dibatalkan === true && !adaBayar && !adaKantong && /ditulis ulang/.test(String((rk.o || {}).jejakHapus || '')) && !!(rk.o || {}).pencatatAsli, JSON.stringify([x.hapus, rk.h, rk.o, adaBayar, adaKantong]));
  pasok('aturanToko', [{ id: 'kunciPeriode', sampaiBulan: '2026-08' }]);
  var B2 = siapkan('2026-08-30'), R2 = jalankan(B2); var adaBayar2 = !!dokDiCache('piutangMutasi', '9052');
  ok('DL-3: pelunasan yang dicabut ada di BULAN TERKUNCI → penjaga bulan terkunci menilai daftar hapus juga: tidak ada yang dikirim (nota tidak dibatalkan sendirian), kiriman tetap di daftar ditolak',
    R2.rekam.length === 0 && adaBayar2 && B2.ditolak().length === 1 && (dokDiCache('penjualan', '9051') || {}).dibatalkan !== true, JSON.stringify([R2.rekam.length, adaBayar2]));
  pasok('aturanToko', []);
  var lama = susunTulisUlang({ id: 'k-lama', dokumen: [{ koleksi: 'penjualan', data: { id: 1 } }] }), aneh = susunTulisUlang({ dokumen: [], hapus: [{ koleksi: 'retur', id: 7 }, null, { koleksi: '', id: 1 }, { koleksi: 'retur' }, { koleksi: 'retur', id: '' }] });
  ok('DL-3: salinan lama tanpa kolom hapus → hapus [] (ditulis ulang seperti dulu); isian rusak (tanpa koleksi / tanpa id) dibuang, id angka jadi teks',
    Array.isArray(lama.hapus) && lama.hapus.length === 0 && aneh.hapus.length === 1 && aneh.hapus[0].koleksi === 'retur' && aneh.hapus[0].id === '7', JSON.stringify([lama.hapus, aneh.hapus]));
  ok('DL-3: firebase.js menyalin daftar hapus ke salinan antre sebelum dikirim; kartu Antrean kirim menyebut "+ N dihapus" pada kiriman ditolak yang membawa penghapusan',
    F0.indexOf("peran: akun.peran, dokumen: ditulis, hapus: H.map((x) => ({ koleksi: x.koleksi, id: String(x.id) })) });") > 0
    && SUMBER.layar_menu.indexOf("dokumen${(x.hapus || []).length ? ' + ' + x.hapus.length + ' dihapus' : ''} · alasan:") > 0);
  pasok('penjualan', []); pasok('piutangMutasi', []); pasok('stokBahanLiteran', []); simpanan = {};
})();
// data-lapisan DL-7 (perburuan bug 4 Des): tombol "Periksa: sudah sampai semua?". waitForPendingWrites Firestore SELESAI juga untuk tulisan yang DITOLAK
// server dan hanya GAGAL bila akun berganti — dulu: nota ditolak → "Semua catatan perangkat ini sudah sampai server"; ganti akun → "Server menolak".
(function () {
  var s0 = kalimatSambungan('sampai', 0), s1 = kalimatSambungan('sampai', 1), s2 = kalimatSambungan('sampai', '2'), m0 = kalimatSambungan('menunggu', 0), m3 = kalimatSambungan('menunggu', 3),
    g = kalimatSambungan('gagal', 0), b = kalimatSambungan('belum', 0);
  ok('DL-7: server menjawab semua, tidak ada yang ditolak → "Semua catatan perangkat ini sudah sampai server"; ada kiriman ditolak → TIDAK bilang semua sampai, menyebut "N kiriman DITOLAK, lihat kartu di bawah"',
    s0 === 'Semua catatan perangkat ini sudah sampai server' && s1 === 'Server sudah menjawab semua kiriman — 1 kiriman DITOLAK, lihat kartu di bawah' && /— 2 kiriman DITOLAK, lihat kartu di bawah$/.test(s2) && !/sudah sampai/.test(s1 + s2), JSON.stringify([s0, s1, s2]));
  ok('DL-7: janji tunggu GAGAL (akun berganti) → "Akun berganti sebelum selesai — periksa lagi sesudah masuk", bukan "Server menolak"; masih menunggu menyebut yang ditolak bila ada; belum masuk tetap',
    g === 'Akun berganti sebelum selesai — periksa lagi sesudah masuk' && !/menolak/i.test(g) && m0 === 'Masih menunggu server — catatan aman di perangkat, dikirim sendiri begitu tersambung'
    && /tersambung · 3 kiriman DITOLAK, lihat kartu di bawah$/.test(m3) && b === 'Belum masuk / belum tersambung ke Firestore', JSON.stringify([g, m0, m3, b]));
  var F0 = SUMBER.firebase, iP = F0.indexOf('export async function periksaSambungan(ms) {'), tubuh = iP > 0 ? F0.slice(iP, F0.indexOf('\n}\n', iP)) : '';
  var iRace = tubuh.indexOf('const hasil = await Promise.race([tunggu, habis]);'), iJeda = tubuh.indexOf('await new Promise((r) => setTimeout(r, 0));'), iHitung = tubuh.indexOf('const nDitolak = antre.ditolak().length;');
  ok('DL-7: firebase.js periksaSambungan — nilai hasil tetap (sampai / gagal / menunggu; gladi tutup buku membacanya); kiriman ditolak dihitung dari salinan antre SESUDAH satu giliran (tanda ditolak dipasang di .catch commit); kalimat dari kalimatSambungan; "Server menolak — cek jejak" hilang; layar memerahkan kabar bila ada yang ditolak',
    iRace > 0 && iJeda > iRace && iHitung > iJeda && tubuh.indexOf("const tunggu = waitForPendingWrites(db).then(() => 'sampai').catch(() => 'gagal');") > 0 && tubuh.indexOf('return { hasil, nDitolak, teks: kalimatSambungan(hasil, nDitolak, kalimatAkunLain(antre.belumTerkirim(), uidKini(), akunMati)) };') > iHitung
    && tubuh.indexOf("return { hasil: 'belum', nDitolak: 0, teks: kalimatSambungan('belum', 0) };") > 0 && F0.indexOf('Server menolak — cek jejak') < 0
    && SUMBER.layar_menu.indexOf("kabarAwas: r.hasil === 'gagal' || !!r.nDitolak }); },") > 0, tubuh.slice(0, 200));
})();
// data-lapisan DL-7 dibetulkan (tinjauan): waitForPendingWrites hanya menunggu antrean AKUN YANG MASUK. Tablet offline menyimpan 2 nota akun tablet, owner keluar
// lalu masuk dengan akun owner (skenario DL-2): antrean owner kosong → dulu "Semua catatan perangkat ini sudah sampai server", padahal kartu di bawahnya menyebut
// 2 kiriman menunggu akun tablet; pil, pertanyaan Keluar & lembar akun menghitung 2 kiriman itu sebagai "catatan belum terkirim dari akun ini".
(function () {
  var L1 = ['2 kiriman menunggu akun Tablet Contoh masuk lagi di perangkat ini'];
  var a = kalimatSambungan('sampai', 0, L1), b = kalimatSambungan('sampai', 1, L1), c = kalimatSambungan('menunggu', 0, L1), d = kalimatSambungan('sampai', 0, []);
  ok('DL-7 dibetulkan: kalimatSambungan — ada kiriman akun lain → "Semua catatan AKUN INI sudah sampai server · <kalimat akun lain>", bukan "catatan perangkat ini"; ditolak ikut disebut; masih menunggu juga menyebutnya; tanpa akun lain tetap seperti DL-7',
    a === 'Semua catatan akun ini sudah sampai server · 2 kiriman menunggu akun Tablet Contoh masuk lagi di perangkat ini'
    && b === 'Server sudah menjawab semua kiriman akun ini — 1 kiriman DITOLAK, lihat kartu di bawah · 2 kiriman menunggu akun Tablet Contoh masuk lagi di perangkat ini'
    && c === 'Masih menunggu server — catatan aman di perangkat, dikirim sendiri begitu tersambung · 2 kiriman menunggu akun Tablet Contoh masuk lagi di perangkat ini'
    && d === 'Semua catatan perangkat ini sudah sampai server' && kalimatSambungan('sampai', 0) === d, JSON.stringify([a, b, c, d]));
  simpanan = {}; var P = '2026-09-24T02:50:00.000Z'; var At = buatAntre(PENY, 'sesi-tablet-pagi');
  At.tambah({ id: 'tab1', pada: P, akunUid: 'uid-tablet', akunNama: 'Orang Contoh', akunTablet: 'Tablet Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 81, diubahPada: P } }] });
  At.tambah({ id: 'tab2', pada: P, akunUid: 'uid-tablet', akunNama: 'Orang Contoh', akunTablet: 'Tablet Contoh', peran: 'ben', dokumen: [{ koleksi: 'penjualan', data: { id: 82, diubahPada: P } }] });
  At.tambah({ id: 'lama', pada: P, akunNama: 'Owner', dokumen: [{ koleksi: 'penjualan', data: { id: 83, diubahPada: P } }] });
  var st = { akun: OWN, masuk: true, ditolak: [], lokal: {} }, Ao = buatAntre(PENY, 'sesi-owner-tablet'), FO = rakitAntreFb(st, Ao, 'sesi-owner-tablet');
  Ao.tandaiDitolak('lama', 'permission-denied', W.kini);
  var r = null; if (FO) { FO.segarkanLokal(); FO.periksaSambungan(4000).then(function (x) { r = x; }); drainMicrotasks(); }
  var lokalO = JSON.stringify(st.lokal); st.akun = keadaanAkun('tablet.contoh@tokoberasmiqbal.web.app', 'uid-tablet', { uid: 'uid-tablet', nama: 'Tablet Contoh', peran: 'ben', aktif: true }); if (FO) FO.segarkanLokal();
  var lokalT = JSON.stringify(st.lokal);
  ok('DL-7 dibetulkan: firebase.js periksaSambungan (dijalankan di jsc) — owner di tablet yang masih menyimpan 2 nota akun tablet: antrean owner selesai, tetapi kalimatnya TIDAK bilang "Semua catatan perangkat ini sudah sampai server" — menyebut yang ditolak & 2 kiriman yang menunggu akun Tablet Contoh',
    !!r && r.hasil === 'sampai' && r.nDitolak === 1 && r.teks === 'Server sudah menjawab semua kiriman akun ini — 1 kiriman DITOLAK, lihat kartu di bawah · 2 kiriman menunggu akun Tablet Contoh masuk lagi di perangkat ini', JSON.stringify(r));
  ok('DL-7 dibetulkan: status.lokal per akun (segarkanLokal asli) — owner: belum 0 (pil, Keluar & lembar akun tidak menyebut 2 kiriman tablet sebagai "dari akun ini"), akunLain 2, ditolak 1; akun tablet masuk lagi: belum 2, akunLain 0',
    lokalO === '{"belum":0,"akunLain":2,"ditolak":1}' && lokalT === '{"belum":2,"akunLain":0,"ditolak":1}', lokalO + ' ' + lokalT);
  var H0 = hitungLokal([{ keadaan: 'antre' }, { keadaan: 'antre', akunUid: 'uid-owner' }, { keadaan: 'antre', akunUid: 'uid-x' }, { keadaan: 'ditolak', akunUid: 'uid-x' }, null], 'uid-owner'), H1 = hitungLokal(null, 'uid-owner');
  ok('DL-7 dibetulkan: hitungLokal — entri lama tanpa akunUid dihitung milik akun yang masuk; tanpa akun yang masuk = semua "belum"; salinan rusak / kosong tidak jatuh',
    JSON.stringify(H0) === '{"belum":2,"akunLain":1,"ditolak":1}' && JSON.stringify(hitungLokal([{ keadaan: 'antre', akunUid: 'uid-x' }], '')) === '{"belum":1,"akunLain":0,"ditolak":0}' && JSON.stringify(H1) === '{"belum":0,"akunLain":0,"ditolak":0}', JSON.stringify([H0, H1]));
  ok('DL-7 dibetulkan: firebase.js menghitung ulang salinan antre saat akun berganti (terapkan → segarkanLokal); app.js membaca status.lokal.belum untuk pil, pertanyaan Keluar & lembar akun',
    SUMBER.firebase.indexOf("const tadi = status.akun; status.akun = akun; status.masuk = bisaBekerja(akun); status.email = akun.email || ''; segarkanLokal();") > 0
    && SUMBER.app.indexOf("if (L.belum > 0 && !window.confirm('Ada ' + L.belum + ' catatan belum terkirim dari akun ini.") > 0 && SUMBER.app.indexOf("const n = (statusFb.lokal || {}).belum || 0;") > 0
    && SUMBER.app.indexOf("const belum = (statusFb.lokal || {}).belum || 0;") > 0);
  simpanan = {};
})();

// ---- 9 · SS2 akun per orang (owner)
pasok('permintaanAkses', [{ id: 'uid-baru', uid: 'uid-baru', email: 'baru.contoh@tokoberasmiqbal.web.app', nama: 'Baru Contoh', pada: '2026-09-24T02:00:00.000Z' }]);
pasok('aksesAkun', [{ id: 'uid-ben', uid: 'uid-ben', nama: 'Ben Contoh', email: 'ben.contoh@tokoberasmiqbal.web.app', peran: 'ben', aktif: true }]);
var SA = ssAkun(); var D0 = susunDaftarkan('uid-baru', '', W), D1 = susunDaftarkan('uid-baru', 'owner', W), D2 = susunDaftarkan('uid-baru', 'karyawan', W);
ok('SS2: permintaan akses tampil (1) + akun terdaftar (1); daftarkan tanpa peran / sebagai OWNER ditolak; sebagai karyawan → aksesAkun {uid, nama, email, peran, aktif:true} DAN permintaannya dihapus di kiriman yang sama',
  SA.minta.length === 1 && SA.akun.length === 1 && !!D0.tolak && !!D1.tolak && D2.dokumen[0].koleksi === 'aksesAkun' && D2.dokumen[0].data.peran === 'karyawan' && D2.dokumen[0].data.aktif === true && D2.dokumen[0].data.id === 'uid-baru'
  && D2.hapus.length === 1 && D2.hapus[0].koleksi === 'permintaanAkses' && /disetujui/.test(D2.jejakHapus), JSON.stringify(D2));
var T0 = susunTolakAkses('uid-baru', '', W), T1 = susunTolakAkses('uid-baru', 'bukan orang toko', W);
var U0 = susunUbahAkun('uid-ben', { aktif: false }, W, false), U1 = susunUbahAkun('uid-ben', { aktif: false }, W, true), U2 = susunUbahAkun('uid-ben', { peran: 'owner' }, W, true);
ok('SS2: tolak butuh alasan, dicatat di jejak; nonaktifkan = dua ketukan (ketukan pertama ditanya); jadi owner lewat ubah peran ditolak',
  !!T0.tolak && T1.hapus.length === 1 && T1.dokumen.length === 0 && /bukan orang toko/.test(T1.jejakHapus) && U0.perluYakin === true && U1.dokumen[0].data.aktif === false && !!U2.tolak);
(function () { var sebelum = cacheMentah('permintaanAkses').length; tulisDokumen(D2.dokumen, D2.hapus, { jejakHapus: D2.jejakHapus });
  ok('penulis (simulasi): tulis + hapus dalam satu kiriman → aksesAkun masuk, permintaannya hilang', sebelum === 1 && cacheMentah('permintaanAkses').length === 0 && cacheMentah('aksesAkun').some(function (a) { return a.id === 'uid-baru'; })); })();

// ---- 9b · kisi SS2 menampilkan KEBENARAN SERVER (owner 24 Sep, putaran 23c)
var SP = ssPeran(); var sel = function (p, x) { return SP.tampil(p, x); };
ok('kisi SS2: hitung laci (Ben) & kedatangan (karyawan) — kisi "sendiri" tapi server menutup → tampil "tertutup server" beserta sebabnya, BUKAN "boleh sendiri"; kedatangan Ben (rules v15, owner 22 Nov 2026) & jual tunai Ben "boleh sendiri"; owner selalu "boleh sendiri"',
  sel('penjagaLaci', 'hitungLaci').label === 'tertutup server' && /titik kas/.test(sel('penjagaLaci', 'hitungLaci').ket) && sel('penjagaLaci', 'kedatangan').label === 'boleh sendiri' && /Penjaga laci/.test(sel('karyawan', 'kedatangan').ket)
  && sel('karyawan', 'kedatangan').label === 'tertutup server' && sel('penjagaLaci', 'jualTunai').label === 'boleh sendiri' && sel('owner', 'hitungLaci').label === 'boleh sendiri' && sel('karyawan', 'hitungLaci').label === 'tidak boleh', JSON.stringify([sel('penjagaLaci', 'hitungLaci'), sel('karyawan', 'kedatangan')]));
var semuaSendiri = SS_TINDAKAN.filter(function (x) { return ['penjagaLaci', 'karyawan'].some(function (p) { return sel(p, x.id).label === 'boleh sendiri' && (SERVER_BUKA[x.id] || []).indexOf(p) < 0; }); });
ok('kisi SS2: TIDAK ADA sel "boleh sendiri" yang ditutup server (semua ' + SS_TINDAKAN.length + ' tindakan × 2 peran); "minta owner" menyebut alurnya belum ada; ringkasan peran menghitung "tertutup server" terpisah',
  semuaSendiri.length === 0 && /belum ada/.test(sel('penjagaLaci', 'nego').ket) && /1 tertutup server/.test(SP.peran[1].ket) && /1 tertutup server/.test(SP.peran[2].ket), JSON.stringify([semuaSendiri.map(function (x) { return x.id; }), SP.peran[1].ket, SP.peran[2].ket]));

// ---- 10 · sambungan di firebase.js (sumber diperiksa — tidak bisa dijalankan di jsc)
var F = SUMBER.firebase, A = SUMBER.app;
// audit P2 (T6): rules (v7) membuat permintaanAkses sekali saja (tanpa allow update) — menekan "Minta didaftarkan" kedua kali = permission-denied, padahal permintaan
// pertama sudah sampai. Kalimatnya tidak lagi menunjuk "rules v3"; sesudah terkirim tombolnya tidak ditawarkan lagi (juga saat keadaan akun dibunyikan ulang)
var KP1 = kalimatPermintaanGagal('permission-denied'), KP2 = kalimatPermintaanGagal('unavailable'), KP3 = kalimatPermintaanGagal('');
ok('audit P2 · minta didaftarkan gagal: permission-denied → "kalau sudah pernah menekan …, permintaannya sudah sampai — tunggu owner menyetujui (Menu › Toko ini › Peran & persetujuan). Kalau belum pernah, hubungi owner."; kode lain → "gagal terkirim (<kode>) — cek internet, coba lagi"; tanpa nomor versi rules; firebase.js memakainya; tombol & kolom nama disembunyikan sesudah terkirim; kalimat sesudah terkirim menyebut jalan bila owner menolak (muat ulang, minta lagi)',
  /^Permintaan tidak diterima server\. Kalau sudah pernah menekan Minta didaftarkan, permintaannya sudah sampai — tunggu owner menyetujui \(Menu › Toko ini › Peran & persetujuan\)\. Kalau belum pernah, hubungi owner\.$/.test(KP1)
  && A.indexOf("layar ini terbuka sendiri begitu akun lu didaftarkan. Kalau owner menolaknya, muat ulang aplikasi lalu minta lagi.'") > 0 && KP2 === 'Permintaan gagal terkirim (unavailable) — cek internet, coba lagi.' && /\(tanpa kode\)/.test(KP3) && !/rules v\d/.test(KP1 + KP2)
  && F.indexOf("catch (e) { return { gagal: true, pesan: kalimatPermintaanGagal((e && e.code) || e) }; }") > 0 && F.indexOf('rules v3 belum dipasang') < 0
  && A.indexOf("if (!r.gagal) { gerbang.terkirim(); _mintaTerkirim = String((_akunGerbang && _akunGerbang.uid) || ''); document.getElementById('mintaAkun').hidden = true; }") > 0
  && A.indexOf("document.getElementById('mintaAkun').hidden = akun.jenis !== 'belum' || terkirim;") > 0, JSON.stringify([KP1, KP2, KP3]));
var iPeriksa = F.indexOf('periksaKiriman(akun, isi, H'), iBatch = F.indexOf('const b = writeBatch(db); const ditulis = [];'), iAntre = F.indexOf('antre.tambah({ id: idKiriman'), iCommit = F.indexOf('const janji = b.commit().then(() => { antre.konfirmasi(idKiriman)');
ok('firebase.js: penjaga bukan-owner jalan SEBELUM batch dibangun; salinan antre dibuat SEBELUM commit; salinan dihapus HANYA di .then (server mengaku); ditolak → tandaiDitolak',
  iPeriksa > 0 && iBatch > iPeriksa && iAntre > iBatch && iCommit > iAntre && F.indexOf("antre.tandaiDitolak(idKiriman, kode") > iCommit && F.indexOf('antre.konfirmasi(') === iCommit + 'const janji = b.commit().then(() => { '.length);
var iCatch3 = F.indexOf('.catch(async (e) => {', iCommit), iNilai3 = F.indexOf("if (!owner && kode === 'permission-denied' && (await nilaiKirimanDitolak(ditulis, bacaDokServer, turunanKiriman, batasDokumenKirim(akun)).catch(() => 'ditolak')) === 'masuk') { antre.konfirmasi(idKiriman); return { ok: true }; }");
ok('firebase.js (ARS-3): di catch kiriman, akun bukan-owner + permission-denied → dokumennya dibaca dari server DULU (getDocFromServer); semua sama → konfirmasi + { ok: true } tanpa galat; tandaiDitolak baru SESUDAHNYA; turunan = katalog kasir, bonPublik, dasborPublik',
  iCatch3 > iCommit && iNilai3 > iCatch3 && F.indexOf('antre.tandaiDitolak(idKiriman, kode') > iNilai3 && F.indexOf('getDocsFromServer, getDocFromServer, getCountFromServer') > 0
  && F.indexOf("const bacaDokServer = (koleksi, id) => getDocFromServer(doc(db, koleksi, String(id))).then((s) => (s.exists() ? s.data() : null));") > 0
  && F.indexOf("const turunanKiriman = (koleksi) => kkMentah(koleksi) || koleksi === 'bonPublik' || koleksi === 'dasborPublik';") > 0);
ok('firebase.js (39b no. 18 + DL-1): pencocokan sesudah sinkron memakai cekDariCache(dokDiCache, turunanSinkron(kkMentah, didengar)) — katalog kasir & koleksi yang tidak didengar akun ini (pendengarPeran APA ADANYA: pendengar yang ditolak rules tetap menilai, DL-1 dibetulkan) tidak ikut menilai kiriman akun sendiri; akun yang belum bisa bekerja tidak menilai apa pun',
  F.indexOf('antre.cocokkanSesudahSinkron(cekDariCache(dokDiCache, turunanSinkron(kkMentah, didengar)), ') > 0
  && F.indexOf("waitForPendingWrites(db).then(() => { const akun = status.akun; if (!akun || !bisaBekerja(akun)) return;\n    const didengar = pendengarPeran(akun).map((x) => x.nama);\n") > 0 && F.indexOf('status.ditolak.indexOf(n) < 0') < 0);
ok('firebase.js (DL-2 + DL-2 dibetulkan): pencocokan sesudah sinkron menerima uid akun yang sedang masuk & penanda akun nonaktif (akunMati, dari aksesAkun) dan hanya dipicu kiriman AKUN INI / akun nonaktif dari sesi lain; salinan antre menyimpan nama akun tablet; antreLokal() membawa kalimat kiriman akun lain; kartu Antrean kirim (menu.js) menampilkannya',
  /antre\.cocokkanSesudahSinkron\(cekDariCache\([^;]*\), new Date\(\)\.toISOString\(\), String\(akun\.uid \|\| ''\), akunMati\);/.test(F) && F.indexOf("antre.belumTerkirim().some((x) => x.sesi !== SESI && !entriMenunggu(x, uidKini(), akunMati))") > 0
  && F.indexOf("const akunMati = (uid) => aksesDicabut(dokDiCache('aksesAkun', uid));") > 0
  && F.indexOf("akunTablet: akun.operatorId ? String(akun.akunNama || '') : ''") > 0 && F.indexOf('akunLain: kalimatAkunLain(belum, uidKini(), akunMati)') > 0
  && SUMBER.layar_menu.indexOf('${(AL.akunLain || []).map((t, i) => h`<div class="k2" data-k="antre-akun-lain-${i}">${t}</div>`)}') > 0);
ok('firebase.js: bukan-owner = SATU jejakKiriman per kiriman; owner = satu jejak per dokumen dengan olehUid; atribusi lewat beriAtribusiAkun; owner dikenali lewat EMAIL_OWNER, peran lain lewat aksesAkun/{uid} yang didengarkan terus',
  F.indexOf('if (!owner) { const log = jejakKiriman(akun, ditulis') > 0 && F.indexOf('olehUid: akun.uid, perangkat: k.perangkat, ringkas: ringkasDok(d)') > 0 && F.indexOf('beriAtribusiAkun(x.data, akun, k, x.ada)') > 0
  && F.indexOf("if (email === EMAIL_OWNER) return terapkan(keadaanAkun(email, u.uid, null));") > 0 && F.indexOf("onSnapshot(doc(db, 'aksesAkun', u.uid)") > 0 && F.indexOf('EMAIL_TOKO') < 0);
ok('firebase.js (39b no. 45): tulis ulang kiriman ditolak memakai susunTulisUlang (kolom pencipta TIDAK dibuang) dan memberi tahu penulis pusat pencatat aslinya; baris jejak owner lewat jejakTulisUlang',
  F.indexOf('const T = susunTulisUlang(x); let bersih = T.dokumen;') > 0 && F.indexOf("const r = await tulisBerkas(bersih, T.hapus, { pencatatAsli: T.asli, jejakHapus: 'dicabut bersama kiriman yang ditulis ulang' });") > 0 && F.indexOf("'oleh', 'olehUid', 'diubahOleh'") < 0
  && F.indexOf('const logT = opsi && opsi.pencatatAsli ? jejakTulisUlang(log, d.pencatatAsli || opsi.pencatatAsli) : log;\n      b.set(doc(db, KOLEKSI_LOG, String(logT.id)), logT);') > 0);
// tinjauan P45-a: tulis ulang KEDUA kali — kiriman owner (tulis ulang pertama yang ditolak lagi) membawa dokumen yang SUDAH ber-pencatatAsli karyawan. Ekspresi baris
// jejak penulis pusat diambil dari firebase.js APA ADANYA → pencatat asli = karyawan dari dokumennya, bukan Owner pemilik kiriman; kiriman owner murni tetap menyebut Owner
(function () {
  var mT = /const logT = (opsi && opsi\.pencatatAsli \? jejakTulisUlang\(log, [^;]*\) : log);/.exec(F);
  var pusat = mT ? new Function('log', 'd', 'opsi', 'jejakTulisUlang', 'return ' + mT[1] + ';') : null;
  var kO = { perangkat: 'HP Owner Contoh', lokasi: 'toko', kini: W.kini };
  var asliK = { nama: 'Karyawan Contoh', uid: 'uid-kry', peran: 'karyawan', perangkat: 'Tablet Contoh', pada: '2026-09-24T02:00:00.000Z' };
  var nota1 = { id: 9041, trxId: 'T9041', tanggal: '2026-09-24', jam: '09:00', jenis: 'karung', namaProduk: 'Beras Contoh', totalKg: 5, hargaTotal: 60000, caraBayar: 'Tunai', namaPelanggan: '',
    oleh: 'Karyawan Contoh', olehUid: 'uid-kry', perangkat: 'Tablet Contoh', pencatatAsli: asliK, diubahOleh: 'Owner', diubahOlehUid: 'uid-owner', diubahPerangkat: 'HP Owner Contoh', diubahPada: '2026-09-24T03:00:00.000Z' };
  var E2 = { id: 'k45b', pada: '2026-09-24T03:00:00.000Z', akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', keadaan: 'ditolak', alasan: 'permission-denied', dokumen: [{ koleksi: 'penjualan', data: nota1 }] };
  var T2 = susunTulisUlang(E2); var d2 = beriAtribusiAkun(T2.dokumen[0].data, OWN, kO, true);
  var log2 = { id: 9901, pada: W.kini, aksi: 'tulis', koleksi: 'penjualan', idDok: '9041', oleh: d2.diubahOleh, olehUid: 'uid-owner', perangkat: kO.perangkat, ringkas: ringkasDok(d2) };
  var nota3 = beriAtribusiAkun({ id: 9042, trxId: 'T9042', tanggal: '2026-09-24', jam: '10:00', jenis: 'karung', namaProduk: 'Beras Contoh', totalKg: 5, hargaTotal: 60000, caraBayar: 'Tunai', namaPelanggan: '' }, OWN, kO, false);
  var T3 = susunTulisUlang({ id: 'k45c', pada: W.kini, akunUid: 'uid-owner', akunNama: 'Owner', peran: 'owner', keadaan: 'ditolak', dokumen: [{ koleksi: 'penjualan', data: nota3 }] }); var d3 = beriAtribusiAkun(T3.dokumen[0].data, OWN, kO, true);
  var L2 = pusat && pusat(log2, d2, { pencatatAsli: T2.asli }, jejakTulisUlang), L3 = pusat && pusat(Object.assign({}, log2, { id: 9902, idDok: '9042', ringkas: ringkasDok(d3) }), d3, { pencatatAsli: T3.asli }, jejakTulisUlang);
  ok('tinjauan P45-a: tulis ulang kedua kali (kiriman owner yang ditolak lagi, dokumennya sudah ber-pencatatAsli karyawan) — baris jejak penulis pusat firebase.js: "pencatat asli Karyawan Contoh (karyawan)", uid asli karyawan, owner tetap penulisnya; kiriman owner murni (dokumen tanpa pencatatAsli) tetap "pencatat asli Owner (owner)"',
    !!L2 && T2.asli.uid === 'uid-owner' && d2.pencatatAsli.uid === 'uid-kry' && / · ditulis ulang owner, pencatat asli Karyawan Contoh \(karyawan\)$/.test(L2.ringkas) && L2.pencatatAsli.uid === 'uid-kry' && L2.olehUid === 'uid-owner'
    && / · ditulis ulang owner, pencatat asli Owner \(owner\)$/.test(L3.ringkas) && L3.pencatatAsli.uid === 'uid-owner', JSON.stringify([mT && mT[1], L2, L3 && L3.ringkas]));
})();
ok('firebase.js: bukan-owner tidak pernah HAPUS / bersihkan / arsip / BACA foto (owner 7 Okt: baca · hapus fotoBon owner saja; paket P8 rules v26: SIMPAN foto nota kedatangan juga Penjaga laci, berbentuk = rules; rules v27 28 Nov 2026: BACA foto nota juga akun Penjaga laci bertanda hakFotoNota, foto bukti tugas dibaca owner saja) · baca log & foto per bulan owner saja; nonaktif = cabut SEMUA pendengar; satu pendengar ditolak tidak mematikan aplikasi (status.masuk tidak dimatikan)',
  F.indexOf("if (!owner) { const p = periksaKiriman(akun, isi, H.map((x) => ({ koleksi: x.koleksi, id: x.id, lama: dokDiCache(x.koleksi, x.id) })), _sumberHak(), new Date()); if (p.tolak) return { gagal: true, pesan: p.tolak }; }") > 0 && (F.match(/if \(pemilikSaja\(\)\)/g) || []).length === 7
  && F.indexOf("export async function bacaFotoBon(idBon) {") > 0 && F.slice(F.indexOf('export async function bacaFotoBon(idBon) {'), F.indexOf('export async function bacaFotoBon(idBon) {') + 400).indexOf("if (pemilikSaja() && !(status.akun && status.akun.jenis === 'aktif' && status.akun.hakFotoNota === true)) throw") > 0
  && ['bacaFotoBukti(tugasId)', 'hapusFotoBon(id, idBon)', 'bacaFotoBulan(key)', 'bacaLog(saring, batas)'].every(function (f) { var i = F.indexOf('export async function ' + f); return i > 0 && F.slice(i, i + 220).indexOf('if (pemilikSaja())') > 0; })
  && (function () { var i = F.indexOf('export async function simpanFotoBon(data, tanda)'); var b = i > 0 ? F.slice(i, i + 900) : ''; return b.indexOf('if (!owner0 && !bolehFotoNota(akun0))') > 0 && b.indexOf('if (!owner0 && (!fotoNotaSah(d) || (t && !tandaFotoSah(t))))') > 0; })()
  && F.indexOf('} else { cabutPendengar(); }') > 0 && F.indexOf("includes('permission-denied')) { status.masuk = false; }") < 0);
ok('app.js: pemilih pemegang hilang; formulir = email + sandi, sandi readonly sampai diketuk (tidak diisi otomatis), email terakhir bisa dilupakan satu ketukan; Keluar menanyakan catatan yang belum terkirim; menu menyembunyikan layar bukan-hak (rules v27: Harga & Pemasok untuk staf yang diizinkan owner)',
  A.indexOf('setelPemegang') < 0 && /<input id="isianSandi" type="password" class="ketik-nama" placeholder="[^"]*" autocomplete="off" readonly>/.test(SUMBER.html) && A.indexOf('lupakanEmail') > 0
  && A.indexOf("catatan belum terkirim dari akun ini") > 0 && A.indexOf("el.hidden = !!a && !bolehLayarIni(a, el.dataset.tujuan)") > 0 && A.indexOf("const bolehLayarIni = (a, t) => bolehLayar(a, t) || (t === 'harga' &&") > 0 && SUMBER.html.indexOf('id="tombolKeluar"') > 0);
// ---- 11 · TIRAI (putaran 23c): sebelum masuk / belum disetujui / nonaktif, layar di belakang formulir Masuk KOSONG (uji peramban: uji_layar_kunci.py)
var LT = ['jual', 'ringkasan', 'stok', 'pelanggan', 'menu', 'harga', 'uang', 'laporan'];
var tanpaGerbang = LT.filter(function (n) { var s = SUMBER['layar_' + n]; return s.indexOf("import { terkunci } from '../inti/kunci.js';") < 0 || !/if \((!tampil \|\| )?terkunci\(\)\) (return;|\{ _kotor = true; return; \})/.test(s); });
ok('tirai: KEDELAPAN layar memeriksa terkunci() sebelum menggambar; bawaan terkunci (sebelum Firebase menjawab); app.js membuka hanya untuk owner / akun aktif (bisaBekerja) atau mode cadangan, dan saat menutup MENGOSONGKAN tiap <main>',
  tanpaGerbang.length === 0 && SUMBER.kunci.indexOf('let _kunci = true;') >= 0 && A.indexOf("const kunci = !q.get('cadangan') && !bisaBekerja(akun);") > 0 && A.indexOf("if (kunci) { Object.keys(LAYAR_ADA).forEach((k) => { LAYAR_ADA[k].innerHTML = ''; });") > 0
  && A.indexOf('function gambarAkun(akun) {\n  jagaIsian(akun);\n  terapkanKunci(akun);') > 0 && A.indexOf('terapkanKunci(null);') > 0 && SUMBER.layar_ringkasan.indexOf("if (!tampil || terkunci() || !$('rkJam')) return;") > 0, JSON.stringify(tanpaGerbang));
// ---- 12 · GANTI ORANG (putaran 23c): keranjang Jual tidak terbawa ke akun berikutnya (uji peramban: uji_layar_kunci.py bagian 2)
var iTanya = A.indexOf("(await tanyaIsian(daftar, B, hanyaKeranjang)) !== 'kosongkan'"), iLupa = A.indexOf("lupakanSemua(); uidKeranjang = '';\n  await fb.keluar();"), iBelum = A.indexOf('catatan belum terkirim dari akun ini');
ok('ganti orang (23c keranjang → 23d semua isian): Keluar dengan isian DITANYA dulu (sebelum pertanyaan catatan belum terkirim), isian ketujuh layar dilupakan tepat sebelum keluar; keluar dari tempat lain / nonaktif / akun berbeda = dilupakan tanpa ditanya; kalimat owner persis',
  iTanya > 0 && iBelum > iTanya && iLupa > iBelum && A.indexOf("if (!akun || akun.jenis === 'keluar' || !bisaBekerja(akun)) { lupakanSemua(); uidKeranjang = ''; return; }") > 0 && A.indexOf('if (uidKeranjang && uidKeranjang !== akun.uid) lupakanSemua();') > 0
  && A.indexOf("const LAYAR_ISIAN = () => [['Jual', 'jual', layar], ['Stok', 'stok', stok], ['Pelanggan', 'pelanggan', pelanggan], ['Harga', 'harga', harga], ['Uang', 'uang', uang], ['Laporan', 'laporan', laporan], ['Menu', 'menu', menu]];") > 0
  && SUMBER.layar_jual.indexOf('lupakanOrang: () => { lupakanSimpanan(); K.setel((s) => L.keadaanOrangBerikutnya(s)); }') > 0 && SUMBER.html.indexOf('id="modalKeranjang"') > 0);   // owner 7 Okt: simpanan keranjang tab ini ikut dilupakan
// ---- 13 · PIL AKUN (owner 24 Sep): nama yang masuk SELALU terlihat di pil kepala; Keluar satu ketukan lewat pil; tirai menutup lembar akun (uji peramban: uji_layar_kunci.py)
var iRingkas = A.indexOf('function statusRingkas() {'), tubuhRingkas = iRingkas > 0 ? A.slice(iRingkas, A.indexOf('\n}', iRingkas)) : '';
ok('pil akun: nama yang masuk selalu di depan (juga saat memuat / tanpa internet / menunggu server) — satu-satunya jalan keluar statusRingkas; tirai menutup lembar akun; kedelapan layar memasang pil data-pil-akun',
  tubuhRingkas.indexOf('return labelAkun() + tambah;') > 0 && (tubuhRingkas.match(/return /g) || []).length === 1 && A.indexOf("document.getElementById('lembarAkun').classList.remove('buka'); return; }") > 0
  && LT.every(function (n) { return SUMBER['layar_' + n].indexOf('data-pil-akun') > 0; }) && SUMBER.html.indexOf('id="lembarAkun"') > 0, tubuhRingkas.slice(0, 160));
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""


LAYAR_TIRAI = ['jual', 'ringkasan', 'stok', 'pelanggan', 'menu', 'harga', 'uang', 'laporan']


def sumber():
    b = lambda p: open(os.path.join(AKAR, p), encoding='utf-8').read()
    s = {'firebase': b('baru/js/data/firebase.js'), 'app': b('baru/js/app.js'), 'html': b('baru/index.html'), 'kunci': b('baru/js/inti/kunci.js')}
    for n in LAYAR_TIRAI: s['layar_' + n] = b('baru/js/layar/' + n + '.js')
    return s


def jalan(js):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    if r.returncode != 0 or not r.stdout.strip().startswith('{'): return None, (r.stderr or r.stdout)[:900]
    return json.loads(r.stdout.strip().split('\n')[-1]), ''


def utama(js, src=None):
    h, e = jalan(JAM + js + '\nvar SUMBER = ' + json.dumps(src or sumber()) + ';\n' + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + e]
    return h['lulus'], h['gagal']


if __name__ == '__main__':
    js = bundel_baru.bundel(MODUL); S = sumber()
    if '--kontrol' in sys.argv:
        ganti = lambda kunci, a, b: dict(S, **{kunci: S[kunci].replace(a, b)})
        rusak = {
            'audit P2: permintaan kedua (permission-denied) disebut gagal biasa / rules lama': (js.replace("  if (/permission-denied/.test(k)) return 'Permintaan tidak diterima server.", "  if (false) return 'Permintaan tidak diterima server."), S),
            'audit P2: firebase.js kembali ke kalimat "rules v3 belum dipasang"': (js, ganti('firebase', "catch (e) { return { gagal: true, pesan: kalimatPermintaanGagal((e && e.code) || e) }; }", "catch (e) { return { gagal: true, pesan: 'Permintaan ditolak server (' + String((e && e.code) || e) + '). Mungkin rules v3 belum dipasang — hubungi owner.' }; }")),
            'audit P2: tombol Minta didaftarkan muncul lagi sesudah terkirim': (js, ganti('app', "document.getElementById('mintaAkun').hidden = akun.jenis !== 'belum' || terkirim;", "document.getElementById('mintaAkun').hidden = akun.jenis !== 'belum';")),
            'sanggahan #121: permission-denied tanpa jalan untuk akun yang belum pernah meminta': (js.replace(" Kalau belum pernah, hubungi owner.';", "';"), S),
            'sanggahan #121: kalimat "sudah terkirim" tanpa jalan bila owner menolak': (js, ganti('app', " Kalau owner menolaknya, muat ulang aplikasi lalu minta lagi.'", "'")),
            'peran dari dokumen bisa menjadi owner': (js.replace("if (PERAN_BUKAN_OWNER.indexOf(peran) < 0) return { jenis: 'nonaktif'", "if (peran === 'owner') return { jenis: 'owner', peran: 'owner', nama: 'Owner', uid, email: e }; if (PERAN_BUKAN_OWNER.indexOf(peran) < 0) return { jenis: 'nonaktif'"), S),
            'akun tanpa aksesAkun tetap mendengarkan koleksi': (js.replace("if (!bisaBekerja(akun)) return [];\n  if (akun.jenis === 'owner') return KOLEKSI.map", "if (akun.jenis === 'owner') return KOLEKSI.map"), S),
            'karyawan melihat layar uang': (js.replace("const LAYAR_STAF = ['jual', 'pelanggan', 'stok', 'menu'];", "const LAYAR_STAF = ['jual', 'pelanggan', 'stok', 'menu', 'uang'];"), S),
            'karyawan mendengarkan koleksi uang': (js.replace("'suratJalan', 'orderRutin', 'cekGudang', 'ambilBarang', 'bonPublik'];", "'suratJalan', 'orderRutin', 'cekGudang', 'ambilBarang', 'bonPublik', 'pengeluaranHarian'];"), S),   # rules v19: + cekGudang
            'Penjaga laci mendengarkan penawaran (rules v29: owner saja)': (js.replace("const BACA_BEN = ['kepatuhanCek'];", "const BACA_BEN = ['kepatuhanCek', 'penawaran'];"), S),
            'Penjaga laci boleh membuat penawaran (rules v29: owner saja)': (js.replace("jagaLog: ['penjagaLaci', 'karyawan'], fotoBukti: ['penjagaLaci', 'karyawan'] };", "jagaLog: ['penjagaLaci', 'karyawan'], fotoBukti: ['penjagaLaci', 'karyawan'], penawaran: ['penjagaLaci'] };"), S),
            'setelan didengar seluruh koleksi (tarif upah bocor)': (js.replace("'peran', 'perangkat', 'hargaTingkat', 'produkArsip', 'bukuPegangan']", "'peran', 'perangkat', 'hargaTingkat', 'produkArsip', 'bukuPegangan', 'upah']"), S),
            'tulisan tanpa olehUid lolos': (js.replace("if (!d.oleh) { d.oleh = akun.nama; d.olehUid = akun.uid; if (akun.operatorId) d.operatorId = akun.operatorId; }", "if (!d.oleh) { d.oleh = akun.nama; if (akun.operatorId) d.operatorId = akun.operatorId; }"), S),   # T1-3: baris pencipta membawa operatorId
            'update bukan-owner menambah kolom pencipta': (js.replace("const isiPencipta = akun.jenis === 'owner' || !ada;", "const isiPencipta = true;"), S),
            'tombol ikut kisi saja, server diabaikan': (js.replace("const buka = SERVER_BUKA[tindakan] || []; if (buka.indexOf(peranKanon(akun.peran)) < 0) return { boleh: false, kalimat: KALIMAT_MINTA_OWNER };", ""), S),
            'karyawan boleh jual bon': (js.replace("const KREDIT_STAF = ['penjagaLaci'];", "const KREDIT_STAF = ['penjagaLaci', 'karyawan'];").replace("jualBon: ['penjagaLaci'], terimaBon:", "jualBon: ['penjagaLaci', 'karyawan'], terimaBon:"), S),
            'staf boleh menulis nota bertanda dibatalkan / dikoreksiOleh (tinjauan 10 Des 2026)': (js.replace("        if (d.dibatalkan || d.dikoreksiOleh) return { tolak: tolakTindakan('koreksi') };\n", ""), S),
            'staf boleh menulis nota bertanda dibatalkan': (js.replace("        if (d.dibatalkan || d.dikoreksiOleh) return { tolak: tolakTindakan('koreksi') };\n", "        if (d.dikoreksiOleh) return { tolak: tolakTindakan('koreksi') };\n"), S),
            'staf boleh menulis nota bertanda dikoreksiOleh': (js.replace("        if (d.dibatalkan || d.dikoreksiOleh) return { tolak: tolakTindakan('koreksi') };\n", "        if (d.dibatalkan) return { tolak: tolakTindakan('koreksi') };\n"), S),
            'tinjauan no. 22: staf boleh menulis nota pengganti retur': (js.replace("        if (d.penggantiRetur) return { tolak: KALIMAT_MINTA_OWNER };\n", ""), S),
            'tinjauan no. 22: tombol pengganti retur tanpa memeriksa akun': (js, ganti('layar_jual', "penggantiRetur: ({ id }) => { const tb = tombolLuarKisi(opsi.akun ? opsi.akun() : null); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); set(L.togglePenggantiRetur(SBN(), id)); },", "penggantiRetur: ({ id }) => { set(L.togglePenggantiRetur(SBN(), id)); },")),
            '39b-9: Ben boleh menulis tanda kreditDibukaOwner': (js.replace("        if (d.kreditDibukaOwner) return { tolak: KALIMAT_MINTA_OWNER };\n", ""), S),
            '39b-9: tombol buka kredit tampil untuk bukan-owner': (js, ganti('layar_jual', '${tombolLuarKisi(opsi.akun ? opsi.akun() : null).boleh ? h`<div class="kaca-btn putus" data-aksi="bukaKredit">', '${true ? h`<div class="kaca-btn putus" data-aksi="bukaKredit">')),
            '39b-9: aksi buka kredit tanpa memeriksa akun': (js, ganti('layar_jual', 'const tb = tombolLuarKisi(opsi.akun ? opsi.akun() : null); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); set({ kreditDibuka: true,', 'set({ kreditDibuka: true,')),
            'bukan-owner boleh hapus buku bon': (js.replace("if (x.koleksi === 'piutangMutasi' && d.tipe !== 'bayar' && !(d.tipe === 'retur' && BUAT_STAF.retur.indexOf(P) >= 0 && returBonSah(d))) return", "if (false) return"), S),
            '39b-37 / v33: karyawan boleh menulis retur nota bon (BUAT_STAF & SERVER_BUKA retur ikut karyawan)': (js.replace("retur: ['penjagaLaci'], karantina: ['penjagaLaci'],", "retur: ['penjagaLaci', 'karyawan'], karantina: ['penjagaLaci'],").replace("terimaBon: ['penjagaLaci', 'karyawan'], retur: ['penjagaLaci'], adukan:", "terimaBon: ['penjagaLaci', 'karyawan'], retur: ['penjagaLaci', 'karyawan'], adukan:"), S),
            'bukan-owner boleh beli kantong': (js.replace("if ((x.koleksi === 'stokBahanLiteran' || x.koleksi === 'stokBahanKemasan') && d.tipe !== 'pakai') return", "if (false) return"), S),
            'bukan-owner boleh hapus': (js.replace("if (H.length) { const milikNota", "if (false) { const milikNota"), S),
            'update pesanan boleh mengubah kolom mana saja': (js.replace("const liar = berubah.filter((kk) => u.kolom.indexOf(kk) < 0); if (liar.length) return { tolak: tolakTindakan('koreksi') };", "").replace("if (d.status === 'dibayar') { if (berubah.some((kk) => KOLOM_JADI_NOTA.concat(KOLOM_ATRIBUSI_UBAH).indexOf(kk) < 0)) return { tolak: tolakTindakan('koreksi') }; }", "if (d.status === 'dibayar') { }"), S),
            'pesanan yang sudah dibayar bisa diubah lagi': (js.replace("        if (['dibayar', 'batal'].indexOf(String(lama.status || '')) >= 0) return { tolak: tolakTindakan('koreksi') };\n", ""), S),
            'batas access call dilewati': (js.replace("if (accessCall > BATAS_KIRIM_STAF) return", "if (accessCall > 99) return"), S),
            'pagar perangkat tanpa sisa 2': (js.replace("const BATAS_KIRIM_STAF = BATAS_ACCESS_CALL - CADANGAN_ACCESS_CALL;", "const BATAS_KIRIM_STAF = BATAS_ACCESS_CALL;"), S),
            '39b no. 21: batas dokumen akun = pagar penuh (tanpa baris jejak)': (js.replace("BATAS_KIRIM_STAF - 1 : 0);", "BATAS_KIRIM_STAF : 0);"), S),
            '39b no. 21: pagar umum berkata "nota" untuk isian takar': (js.replace("D.some((x) => x.koleksi === 'penjualan') ? 'pecah jadi dua nota' : 'catat dalam dua kali')", "'pecah jadi dua nota')"), S),
            'kisi SS2 memajang "boleh sendiri" yang ditutup server': (js.replace("if (nilai === 'sendiri' && (SERVER_BUKA[tindakan] || []).indexOf(peran) < 0) return", "if (false) return"), S),
            'jejak kiriman cuma menyebut dokumen pertama': (js.replace("const daftar = (dokumen || []).map((x) => ({ koleksi: x.koleksi,", "const daftar = (dokumen || []).slice(0, 1).map((x) => ({ koleksi: x.koleksi,"), S),
            'kasir@ bisa minta didaftarkan': (js.replace("if (e === EMAIL_KASIR) return { jenis: 'kasir'", "if (false) return { jenis: 'kasir'"), S),
            'antre tidak tahan dimuat ulang': (js.replace("const v = penyimpan.baca(KUNCI_ANTRE); const a = v ? JSON.parse(v) : [];", "const a = [];"), S),
            'antre membuang yang belum terkirim': (js.replace("if (!x || x.keadaan !== 'ditolak') return false;", "if (!x) return false;"), S),
            'antre penuh membuang salinan lama': (js.replace("if (a.length >= BATAS_ENTRI) return { tolak:", "if (a.length >= BATAS_ENTRI) a.shift(); if (false) return { tolak:"), S),
            'sinkron menyentuh kiriman sesi ini': (js.replace("baca().filter((x) => x.keadaan === 'antre' && x.sesi !== (sesi || ''))", "baca().filter((x) => x.keadaan === 'antre')"), S),
            'dokumen hilang dianggap terkirim': (js.replace("const d = ambilDok(koleksi, id); if (!d) return false;", "const d = ambilDok(koleksi, id); if (!d) return true;"), S),
            'sinkron: katalog kasir ikut menilai kiriman (39b no. 18)': (js.replace("if (turunan && turunan(koleksi, lain)) return undefined; ", ""), S),
            'sinkron: dokumen turunan menutupi dokumen catatan': (js.replace("if (turunan && turunan(koleksi, lain)) return undefined; ", "if (turunan) return undefined; "), S),
            '39b-45: tulis ulang membuang pencatat asli (cara lama)': (js.replace("['diubahOleh', 'diubahOlehUid', 'diubahPerangkat', 'diubahPada'].forEach((k) => delete data[k]);", "['oleh', 'olehUid', 'diubahOleh', 'diubahOlehUid', 'diubahPerangkat', 'diubahPada'].forEach((k) => delete data[k]);"), S),
            '39b-45: tulis ulang tanpa kolom pencatatAsli': (js.replace("&& !data.pencatatAsli) data.pencatatAsli = Object.assign({}, asli);", "&& false) data.pencatatAsli = Object.assign({}, asli);"), S),
            '39b-45: pencatatAsli yang sudah ada ditimpa': (js.replace("&& !data.pencatatAsli) data.pencatatAsli = Object.assign({}, asli);", ") data.pencatatAsli = Object.assign({}, asli);"), S),
            '39b-45: katalog kasir ikut diberi pencatatAsli': (js.replace("if ((data.oleh !== undefined || data.diubahOleh !== undefined) && !data.pencatatAsli)", "if (!data.pencatatAsli)"), S),
            '39b-45: jejak tulis ulang tanpa nama asli': (js.replace("'ditulis ulang owner, pencatat asli ' + (a.nama || '?')", "'ditulis ulang owner'"), S),
            '39b-45 firebase: tulis ulang cara lama (kolom pencipta dibuang)': (js, ganti('firebase', 'const T = susunTulisUlang(x); let bersih = T.dokumen;', "const T = { asli: null }; let bersih = (x.dokumen || []).map((d) => { const data = Object.assign({}, d.data); ['oleh', 'olehUid', 'diubahOleh', 'diubahOlehUid', 'diubahPerangkat', 'diubahPada'].forEach((k) => delete data[k]); return { koleksi: d.koleksi, data }; });")),
            'P45-a firebase: jejak tulis ulang kedua kali memakai akun kiriman (Owner), bukan pencatat asli dokumennya': (js, ganti('firebase', 'jejakTulisUlang(log, d.pencatatAsli || opsi.pencatatAsli)', 'jejakTulisUlang(log, opsi.pencatatAsli)')),
            'ARS-3: pembanding diganti ">=" diubahPada (ubahan staf yang ditolak sungguhan dianggap masuk)': (js.replace("return D.every((d, i) => S[i] !== null && S[i] !== undefined && samaIsiServer(d.data, S[i])) ? 'masuk' : 'ditolak';", "return D.every((d, i) => S[i] !== null && S[i] !== undefined && String(S[i].diubahPada || '') >= String((d.data || {}).diubahPada || '')) ? 'masuk' : 'ditolak';"), S),
            'ARS-3: nasibKiriman selalu "ditolak"': (js.replace("samaIsiServer(d.data, S[i])) ? 'masuk' : 'ditolak';", "samaIsiServer(d.data, S[i])) ? 'ditolak' : 'ditolak';"), S),
            'ARS-3: capServer (jam server) ikut dibandingkan': (js.replace("const x = Object.assign({}, o); delete x[KOLOM_JAM_SERVER]; return x;", "return Object.assign({}, o);"), S),
            'ARS-3: urutan kolom ikut dibandingkan (teks JSON)': (js.replace("return samaNilai(kupas(dikirim), kupas(diServer));", "return JSON.stringify(kupas(dikirim)) === JSON.stringify(kupas(diServer));"), S),
            'ARS-3: isi larik bersarang tidak dibandingkan': (js.replace("if (Array.isArray(a)) return a.length === b.length && a.every((x, i) => samaNilai(x, b[i]));", "if (Array.isArray(a)) return a.length === b.length;"), S),
            'ARS-3: dokumen turunan ikut dibaca & menilai': (js.replace("const D = (dokumen || []).filter((d) => !(turunan && turunan(d.koleksi)));", "const D = (dokumen || []);"), S),
            'ARS-3: tanpa batas jumlah dokumen yang dibaca': (js.replace("if (!D.length || D.length > (batas || 0)) return 'ditolak';", "if (!D.length) return 'ditolak';"), S),
            'ARS-3: dokumen tak terbaca dianggap sama': (js.replace("bacaServer(d.koleksi, String(d.data && d.data.id))).catch(() => undefined)));", "bacaServer(d.koleksi, String(d.data && d.data.id))).catch(() => d.data)));"), S),
            'ARS-3 firebase: catch langsung tandaiDitolak tanpa baca server (cara lama)': (js, ganti('firebase', "      if (!owner && kode === 'permission-denied' && (await nilaiKirimanDitolak(ditulis, bacaDokServer, turunanKiriman, batasDokumenKirim(akun)).catch(() => 'ditolak')) === 'masuk') { antre.konfirmasi(idKiriman); return { ok: true }; }\n", '')),
            'ARS-3 firebase: dokumen turunan ikut menilai di catch': (js, ganti('firebase', "const turunanKiriman = (koleksi) => kkMentah(koleksi) || koleksi === 'bonPublik' || koleksi === 'dasborPublik';", "const turunanKiriman = (koleksi) => kkMentah(koleksi);")),
            '39b-45 firebase: jejak owner tanpa pencatat asli': (js, ganti('firebase', "const r = await tulisBerkas(bersih, T.hapus, { pencatatAsli: T.asli, jejakHapus:", "const r = await tulisBerkas(bersih, T.hapus, { jejakHapus:")),
            'DL-3 firebase: tulis ulang tanpa daftar hapus (cara lama — pembatalan setengah jalan)': (js, ganti('firebase', 'const r = await tulisBerkas(bersih, T.hapus, {', 'const r = await tulisBerkas(bersih, [], {')),
            'DL-3 firebase: penjaga bulan terkunci tidak menilai daftar hapus': (js, ganti('firebase', 'const j = jagaKunci(bersih, T.hapus); if (j) return j;', 'const j = jagaKunci(bersih, []); if (j) return j;')),
            'DL-3 firebase: salinan antre tanpa daftar hapus': (js, ganti('firebase', ', dokumen: ditulis, hapus: H.map((x) => ({ koleksi: x.koleksi, id: String(x.id) })) });', ', dokumen: ditulis });')),
            'DL-3: susunTulisUlang membuang daftar hapus': (js.replace('return { dokumen, asli, hapus };', 'return { dokumen, asli, hapus: [] };'), S),
            'DL-3: salinan lama tanpa kolom hapus jatuh': (js.replace('const hapus = (Array.isArray(x.hapus) ? x.hapus : []).filter(', 'const hapus = x.hapus.filter('), S),
            'DL-3 menu: kartu ditolak tidak menyebut penghapusan': (js, ganti('layar_menu', "${(x.hapus || []).length ? ' + ' + x.hapus.length + ' dihapus' : ''}", '')),
            'DL-7: kalimat lama — "semua sampai" walau ada yang ditolak': (js.replace("if (hasil === 'sampai') return n ? 'Server sudah menjawab semua kiriman — ' + tolak : 'Semua catatan perangkat ini sudah sampai server';", "if (hasil === 'sampai') return 'Semua catatan perangkat ini sudah sampai server';"), S),
            'DL-7: janji gagal (akun berganti) disebut server menolak': (js.replace("if (hasil === 'gagal') return 'Akun berganti sebelum selesai — periksa lagi sesudah masuk';", "if (hasil === 'gagal') return 'Server menolak — cek jejak';"), S),
            'DL-7: masih menunggu tidak menyebut yang ditolak': (js.replace("dikirim sendiri begitu tersambung' + (n ? ' · ' + tolak : '') + ekor;", "dikirim sendiri begitu tersambung' + ekor;"), S),
            'DL-7 firebase: kalimat lama tanpa menghitung yang ditolak': (js, ganti('firebase', 'return { hasil, nDitolak, teks: kalimatSambungan(hasil, nDitolak, kalimatAkunLain(antre.belumTerkirim(), uidKini(), akunMati)) };', "return { hasil, teks: hasil === 'sampai' ? 'Semua catatan perangkat ini sudah sampai server' : hasil === 'menunggu' ? 'Masih menunggu server — catatan aman di perangkat, dikirim sendiri begitu tersambung' : 'Server menolak — cek jejak' };")),
            'DL-7 firebase: yang ditolak dihitung tanpa menunggu satu giliran': (js, ganti('firebase', '  await new Promise((r) => setTimeout(r, 0));\n  const nDitolak = antre.ditolak().length;', '  const nDitolak = antre.ditolak().length;')),
            'DL-7 dibetulkan: kiriman akun lain diabaikan (tetap "Semua catatan perangkat ini sudah sampai server")': (js.replace("  if (hasil === 'sampai' && lain.length) return (n ? 'Server sudah menjawab semua kiriman akun ini — ' + tolak : 'Semua catatan akun ini sudah sampai server') + ekor;\n", ''), S),
            'DL-7 dibetulkan: masih menunggu tanpa kalimat akun lain': (js.replace("dikirim sendiri begitu tersambung' + (n ? ' · ' + tolak : '') + ekor;", "dikirim sendiri begitu tersambung' + (n ? ' · ' + tolak : '');"), S),
            'DL-7 dibetulkan firebase: periksaSambungan tanpa kiriman akun lain': (js, ganti('firebase', 'teks: kalimatSambungan(hasil, nDitolak, kalimatAkunLain(antre.belumTerkirim(), uidKini(), akunMati)) };', 'teks: kalimatSambungan(hasil, nDitolak) };')),
            'DL-7 dibetulkan: hitungan lokal "belum" = semua entri antre (cara lama)': (js.replace("return { belum: antre.length - lain, akunLain: lain,", "return { belum: antre.length, akunLain: lain,"), S),
            'DL-7 dibetulkan firebase: segarkanLokal cara lama (tanpa akun)': (js, ganti('firebase', "const segarkanLokal = () => { status.lokal = hitungLokal(antre.semua(), String((status.akun && status.akun.uid) || '')); };", "const segarkanLokal = () => { status.lokal = { belum: antre.belumTerkirim().length, ditolak: antre.ditolak().length }; };")),
            'DL-7 dibetulkan firebase: ganti akun tidak menghitung ulang salinan antre': (js, ganti('firebase', "status.email = akun.email || ''; segarkanLokal();", "status.email = akun.email || '';")),
            'DL-7 menu: kabar tidak merah walau ada yang ditolak': (js, ganti('layar_menu', "kabarAwas: r.hasil === 'gagal' || !!r.nDitolak }); },", "kabarAwas: r.hasil === 'gagal' }); },")),
            'firebase: pencocokan sinkron tanpa kkMentah': (js, ganti('firebase', 'antre.cocokkanSesudahSinkron(cekDariCache(dokDiCache, turunanSinkron(kkMentah, didengar)), ', 'antre.cocokkanSesudahSinkron(cekDariCache(dokDiCache, turunanSinkron(null, didengar)), ')),
            'DL-1 firebase: pencocokan tanpa saringan koleksi yang didengar (cara lama)': (js, ganti('firebase', 'antre.cocokkanSesudahSinkron(cekDariCache(dokDiCache, turunanSinkron(kkMentah, didengar)), ', 'antre.cocokkanSesudahSinkron(cekDariCache(dokDiCache, kkMentah), ')),
            'DL-1 firebase: akun keluar / belum disetujui menilai semua kiriman sampai': (js, ganti('firebase', "const akun = status.akun; if (!akun || !bisaBekerja(akun)) return;", "const akun = status.akun || {};")),
            'DL-1 dibetulkan firebase: pendengar yang ditolak rules dibuang dari didengar (karcis yang ditolak server dikonfirmasi)': (js, ganti('firebase', 'const didengar = pendengarPeran(akun).map((x) => x.nama);', 'const didengar = pendengarPeran(akun).map((x) => x.nama).filter((n) => status.ditolak.indexOf(n) < 0);')),
            'DL-1: koleksi yang tidak didengar tetap menilai (absen jaga dicap ditolak)': (js.replace("(!lain && (TURUNAN_PUBLIK.indexOf(koleksi) >= 0 || !D[koleksi]));", "(!lain && (TURUNAN_PUBLIK.indexOf(koleksi) >= 0));"), S),
            'DL-1: saringan koleksi tak didengar berlaku juga untuk kiriman akun lain': (js.replace("(!lain && (TURUNAN_PUBLIK.indexOf(koleksi) >= 0 || !D[koleksi]));", "(TURUNAN_PUBLIK.indexOf(koleksi) >= 0 || !D[koleksi]);"), S),
            'DL-4: ringkasan cek bon & tautan Dasbor ikut menilai (menempel "belum terkirim")': (js.replace("(!lain && (TURUNAN_PUBLIK.indexOf(koleksi) >= 0 || !D[koleksi]));", "(!lain && !D[koleksi]);"), S),
            'DL-4: tautan Dasbor tidak masuk daftar turunan': (js.replace("const TURUNAN_PUBLIK = ['bonPublik', 'dasborPublik'];", "const TURUNAN_PUBLIK = ['bonPublik'];"), S),
            'DL-4: turunan publik menutupi dokumen catatan di kiriman yang sama': (js.replace("if (cek.some((c) => c === null)) { hasil.ditunda += 1; return; }", "if (cek.some((c) => c === null)) { hasil.ditunda += 1; return; } if (x.dokumen.some((d) => TURUNAN_PUBLIK.indexOf(d.koleksi) >= 0)) { api.konfirmasi(x.id); hasil.dikonfirmasi += 1; return; }"), S),
            'DL-2: saringan akunUid dibuang (kiriman akun lain dicap ditolak)': (js.replace("const entriAkunLain = (x, akunUid) => !!akunUid && ", "const entriAkunLain = (x, akunUid) => false && "), S),
            'DL-2: kiriman akun lain yang tak bisa dinilai dianggap sampai': (js.replace("if (lain) { if (cek.length && cek.every((c) => c === true))", "if (lain) { if (cek.every((c) => c === true))"), S),
            'DL-2: kiriman akun lain tidak pernah dikonfirmasi walau sudah sampai': (js.replace("if (lain) { if (cek.length && cek.every((c) => c === true))", "if (lain) { if (false)"), S),
            'DL-2: kalimat akun lain menyebut orang jaga, bukan akun tablet': (js.replace("if (x.akunTablet) per[k].tablet = String(x.akunTablet); else if (x.akunNama)", "if (x.akunNama)"), S),
            'DL-2 firebase: pencocokan dipicu kiriman akun lain (berulang tiap kabar data)': (js, ganti('firebase', "antre.belumTerkirim().some((x) => x.sesi !== SESI && !entriMenunggu(x, uidKini(), akunMati))", "antre.belumTerkirim().some((x) => x.sesi !== SESI)")),
            'DL-2 firebase: pencocokan tanpa uid akun yang masuk': (js, ganti('firebase', "new Date().toISOString(), String(akun.uid || ''), akunMati); segarkanLokal();", "new Date().toISOString(), '', akunMati); segarkanLokal();")),
            'DL-2 dibetulkan: kiriman akun nonaktif tetap "menunggu akunnya masuk lagi"': (js.replace("=> entriAkunLain(x, akunUid) && !(akunMati && akunMati(String(x.akunUid)));", "=> entriAkunLain(x, akunUid);"), S),
            'DL-2 dibetulkan akses: aksesAkun nonaktif dianggap masih bisa mengirim': (js.replace("const aksesDicabut = (dok) => !!dok && ", "const aksesDicabut = (dok) => false && "), S),
            'DL-2 dibetulkan: alasan ditolak kiriman akun nonaktif = alasan umum': (js.replace("const alasan = entriAkunLain(x, akunUid) ? 'akun pengirimnya (' + namaAkunEntri(x) + ') sudah dinonaktifkan owner — server tidak menerima kirimannya' : ", "const alasan = "), S),
            'DL-2 dibetulkan: kartu menyuruh akun nonaktif masuk lagi': (js.replace("return p.mati ? p.n + ' kiriman akun ' + nama + ", "return false ? p.n + ' kiriman akun ' + nama + "), S),
            'DL-2 dibetulkan firebase: pencocok tanpa penanda akun nonaktif': (js, ganti('firebase', "const akunMati = (uid) => aksesDicabut(dokDiCache('aksesAkun', uid));", "const akunMati = () => false;")),
            'DL-2 dibetulkan firebase: pencocokan tidak dipicu kiriman akun nonaktif': (js, ganti('firebase', "antre.belumTerkirim().some((x) => x.sesi !== SESI && !entriMenunggu(x, uidKini(), akunMati))", "antre.belumTerkirim().some((x) => x.sesi !== SESI && !entriAkunLain(x, uidKini()))")),
            'DL-2 dibetulkan firebase: kartu tanpa penanda akun nonaktif': (js, ganti('firebase', 'akunLain: kalimatAkunLain(belum, uidKini(), akunMati)', 'akunLain: kalimatAkunLain(belum, uidKini())')),
            'DL-2 firebase: kartu Antrean kirim tanpa kalimat akun lain': (js, ganti('layar_menu', '${(AL.akunLain || []).map((t, i) => h`<div class="k2" data-k="antre-akun-lain-${i}">${t}</div>`)}', '')),
            'SS2 akun bisa didaftarkan sebagai owner': (js.replace("const SS_PERAN_AKUN = SS_PERAN.filter((p) => p.id !== 'owner');", "const SS_PERAN_AKUN = SS_PERAN;"), S),
            'SS2 nonaktifkan tanpa ketukan kedua': (js.replace("if (U.aktif !== undefined && !yakin) return", "if (false) return"), S),
            'SS2 daftarkan tanpa menghapus permintaan': (js.replace("return { dokumen: [{ koleksi: 'aksesAkun', data }], hapus: [{ koleksi: 'permintaanAkses', id: m.uid }],", "return { dokumen: [{ koleksi: 'aksesAkun', data }], hapus: [],"), S),
            'firebase: salinan antre dihapus sebelum server mengaku': (js, ganti('firebase', "const janji = b.commit().then(() => { antre.konfirmasi(idKiriman); return { ok: true }; })", "antre.konfirmasi(idKiriman); const janji = b.commit().then(() => { return { ok: true }; })")),
            'firebase: penjaga bukan-owner dilewati': (js, ganti('firebase', "if (!owner) { const p = periksaKiriman(akun, isi, H.map((x) => ({ koleksi: x.koleksi, id: x.id, lama: dokDiCache(x.koleksi, x.id) })), _sumberHak(), new Date()); if (p.tolak) return { gagal: true, pesan: p.tolak }; }", "")),
            'firebase: jejak per dokumen untuk bukan-owner': (js, ganti('firebase', "if (!owner) { const log = jejakKiriman(akun, ditulis", "if (false) { const log = jejakKiriman(akun, ditulis")),
            'firebase: satu pendengar ditolak mematikan aplikasi': (js, ganti('firebase', "}, (err) => tolak(k.nama, err));", "}, (err) => { if (String(err && err.code || '').includes('permission-denied')) { status.masuk = false; } tolak(k.nama, err); });")),
            'app: sandi boleh diisi otomatis': (js, ganti('html', 'placeholder="Ketik sandi lu" autocomplete="off" readonly', 'placeholder="Ketik sandi lu" autocomplete="current-password"')),
            'app: keluar tanpa menanyakan yang belum terkirim': (js, ganti('app', "catatan belum terkirim dari akun ini", "catatan")),
            'tirai: layar Uang menggambar walau terkunci': (js, ganti('layar_uang', 'if (!tampil || terkunci()) { _kotor = true; return; }', 'if (!tampil) { _kotor = true; return; }')),
            'tirai: bawaan terbuka sebelum Firebase menjawab': (js, ganti('kunci', 'let _kunci = true;', 'let _kunci = false;')),
            'tirai: menutup tanpa mengosongkan <main>': (js, ganti('app', "if (kunci) { Object.keys(LAYAR_ADA).forEach((k) => { LAYAR_ADA[k].innerHTML = ''; });", "if (kunci) {")),
            'tirai: akun belum disetujui ikut membuka': (js, ganti('app', "const kunci = !q.get('cadangan') && !bisaBekerja(akun);", "const kunci = !q.get('cadangan') && !akun;")),
            'ganti orang: Keluar tanpa menanyakan isian': (js, ganti('app', "(await tanyaIsian(daftar, B, hanyaKeranjang)) !== 'kosongkan'", "false")),
            'ganti orang: akun berbeda mewarisi isian': (js, ganti('app', 'if (uidKeranjang && uidKeranjang !== akun.uid) lupakanSemua();', '')),
            'ganti orang: akun nonaktif menyimpan isian sampai Keluar': (js, ganti('app', "if (!akun || akun.jenis === 'keluar' || !bisaBekerja(akun)) { lupakanSemua();", "if (!bisaBekerja(akun)) return; if (!akun || akun.jenis === 'keluar') { lupakanSemua();")),
            'ganti orang: satu layar tidak ikut daftar isian': (js, ganti('app', "['Laporan', 'laporan', laporan], ", '')),
            'pil akun: saat memuat pil tanpa nama': (js, ganti('app', "const tambah = statusFb.koleksiSiap < statusFb.koleksiTotal && !statusFb.offline ? ' · memuat…' :", "if (statusFb.koleksiSiap < statusFb.koleksiTotal && !statusFb.offline) return 'memuat…';\n  const tambah =")),
            'pil akun: tirai tidak menutup lembar akun': (js, ganti('app', "document.getElementById('lembarAkun').classList.remove('buka'); return; }", "return; }")),
        }
        kode = 0
        for nama, (isi, src) in rusak.items():
            if isi == js and src == S: print('KONTROL BASI  ' + nama); kode = 3; continue
            l, g = utama(isi, src)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:120] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = utama(js, S)
    print('KOTAK PASIR: %d lulus · %d gagal' % (l, len(g))); [print('   ✗ ' + x) for x in g]
    sys.exit(2 if g else 0)
