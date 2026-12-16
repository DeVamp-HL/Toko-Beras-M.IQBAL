#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_ketuk_ganda.py — paket B (2 Des 2026): ketukan ganda pada tombol simpan, UJUNG KE UJUNG. Layar ASLI (Stok, Pelanggan, Harga, Uang, Laporan, Jual
beserta panel Pesanan, Antar, Aset tetap & Jurnal) dimuat lewat pemuat modul ES (modul_es.py) di lingkungan jsc uji_layar_mulus (DOM longgar, jam palsu);
delegasi ASLI inti/dom.js tetap dipasang (pasang & gerak saja yang ditiru), jadi ketukan berjalan lewat pendengar 'click' / 'keydown' yang sungguhan.
KOTAK PASIR = kotak uji_layar_mulus (nama & angka CONTOH, bukan data toko), jam 21 Sep 2026 10:00 WIB.
  · Penulis Firestore tiruan (setelPenulis): dokumen masuk tembolok perangkat 50 ms kemudian (onSnapshot lokal), jawaban server {antre} sesudah 1.500 ms
    jam palsu (batas tunggu firebase.js). Dua ketukan tanpa jeda = ketukan ganda.
  · Tiap kasus: tombol yang sama diketuk dua kali selama kiriman menunggu → SATU kiriman, ketukan kedua hanya mengirim 'aksi-ditahan'; tombol lain / data-*
    lain tidak ikut ditahan; kiriman ditolak → ketukan berikutnya jalan lagi; mode cadangan (tanpa penulis) → ketukan kedua bertemu draf kosong.
  · Stok › Barang masuk (owner & akun tablet Penjaga laci, termasuk kedatangan < 60 karung yang minta "ketuk sekali lagi"), Buka karung, Adukan;
    Pelanggan › bayar bon & hapus dari buku; Harga › bayar bon pemasok; Uang › uang keluar, pindah uang, kasbon, sel hari kerja; Laporan › aset tetap &
    koreksi jurnal; Jual › batal karcis, batalkan nota, retur tanpa nota, retur BERNOTA sebagian, MINTA OWNER nego (akun tablet), catat pesanan, uang muka
    (Enter lalu ketuk), setor menyusul surat jalan, dan TANDA TERIMA antar (SIMPAN · DITERIMA): bukti tiruan (opsi.bukti seperti app.js) mengunggah
    foto / tanda tangan selama 20.000 ms jam palsu (batas tunggu simpanBuktiTerima) baru pelunasan bayar di tempat ditulis — cara KERTAS (foto lembar toko
    lewat pengecil foto, owner), cara LAYAR (goresan di kanvas tiruan, akun karyawan), dan bukti DITOLAK server → ketukan berikutnya mengunggah lagi;
    T1: bukti TERKIRIM lalu tanda terima DITOLAK → foto tetap diingat, ketukan berikutnya memakai bukti yang sama tanpa mengunggah ulang.

    python3 alat-uji/uji_ketuk_ganda.py            → N lulus · 0 gagal
    python3 alat-uji/uji_ketuk_ganda.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam; kerusakan bertanda 'wajib' harus
                                                       menjatuhkan kasus yang disebut, bukan sembarang kasus)
"""
import os, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import modul_es  # noqa: E402
import uji_layar_mulus as ULM  # noqa: E402

LAYAR = ['baru/js/layar/%s.js' % n for n in ['stok', 'pelanggan', 'harga', 'uang', 'laporan', 'jual']]
DOM, JUAL = 'baru/js/inti/dom.js', 'baru/js/layar/jual.js'

SKENARIO = r"""
__KINI = new __DateAsli(JAM).getTime();
var sessionStorage = localStorage;
var DOMM = __E['baru/js/inti/dom.js'], GR = __E['baru/js/inti/gerak.js'], D = __E['baru/js/data/toko.js'];
DOMM.pasang = function (akar, isi) { var s = isi && isi.__mentah ? isi.html : String(isi || ''); akar.__html = s; akar.__ids = {}; akar.firstElementChild = s ? {} : null; };
// delegasi ASLI tetap dipasang; peta penangannya juga disimpan (untuk ketikan yang tidak diuji lewat pendengar)
var DELEGASI_ASLI = DOMM.delegasi;
DOMM.delegasi = function (akar, p) { akar.__aksi = p; akar.__kej = []; akar.dispatchEvent = function (e) { akar.__kej.push(e.type); return true; }; DELEGASI_ASLI(akar, p); };
GR.gulirkan = function () {}; GR.sekali = function () {}; GR.terbangkan = function () {};
if (__E['baru/js/layar/adegan.js']) { var AD = __E['baru/js/layar/adegan.js']; Object.keys(AD).forEach(function (k) { if (typeof AD[k] === 'function') AD[k] = function () { return 0; }; }); }
__sambungSemua();
__E['baru/js/inti/kunci.js'].setelKunci(false);
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) D.pasok(n, CAD[n]); });
localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(TITIK));
D.setelSumber('firestore', '');
var J = JSON.stringify, H = { cek: [] };
function ok(nama, syarat, ket) { H.cek.push({ nama: nama, ok: !!syarat, ket: syarat ? '' : String(ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket))).slice(0, 500) }); }
var OWNER = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'u-owner', email: 'owner@contoh.invalid' };
var TABLET = { jenis: 'aktif', peran: 'ben', nama: 'Tablet', uid: 'u-tab', operatorId: 'o1', email: 'tablet@contoh.invalid' };
var KARYAWAN = { jenis: 'aktif', peran: 'karyawan', nama: 'Karyawan Contoh', uid: 'u-kry', operatorId: 'o2', email: 'karyawan@contoh.invalid' };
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

// ---- penulis tiruan: tembolok perangkat 50 ms kemudian, jawaban server {antre} sesudah 1.500 ms jam palsu; TOLAK = server menolak seketika
var TULISAN = [], TOLAK = false;
var PENULIS = { tulis: function (daftar, hapus) { TULISAN.push({ dok: (daftar || []).slice(), hapus: (hapus || []).slice() });
    if (TOLAK) return Promise.resolve({ gagal: true, pesan: 'uji: ditolak server' });
    var ops = (daftar || []).concat((hapus || []).map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));
    setTimeout(function () { D.terapkanKeCache(ops); }, 50);
    return new Promise(function (r) { setTimeout(function () { r({ antre: true }); }, 1500); }); },
  hapus: function (daftar) { return PENULIS.tulis([], daftar); } };
D.setelPenulis(PENULIS);
function kiriman(kol) { return TULISAN.filter(function (x) { return x.dok.some(function (d) { return d.koleksi === kol; }) || x.hapus.some(function (d) { return d.koleksi === kol; }); }).length; }
function dok(kol, f) { var t = 0; TULISAN.forEach(function (x) { x.dok.forEach(function (d) { if (d.koleksi === kol && (!f || f(d.data || {}))) t++; }); }); return t; }
function baru() { TULISAN = []; }

// ---- ketukan lewat pendengar delegasi yang sungguhan
function elDari(ds, nilai, rute) { var el = new __El(); el.dataset = ds; el.value = nilai || ''; el.closest = function (sel) { return sel === '[data-' + rute + ']' ? el : null; }; return el; }
function klik(akar, nama, ds) { var el = elDari(Object.assign({ aksi: nama }, ds || {}), '', 'aksi');
  (akar.__dengar.click || []).forEach(function (f) { f({ target: el, preventDefault: function () {}, stopPropagation: function () {} }); }); __kurasMikro(); }
function enter(akar, nama, ds, nilai) { var el = elDari(Object.assign({ enter: nama }, ds || {}), nilai, 'enter');
  (akar.__dengar.keydown || []).forEach(function (f) { f({ key: 'Enter', target: el, preventDefault: function () {} }); }); __kurasMikro(); }
function maju(ms) { var akhir = __jam + ms; while (__jam < akhir) { __jam = Math.min(akhir, __jam + 50); __jalanTimer(__jam); __kurasMikro(); } __tuntas(); }
function ditahan(akar) { return akar.__kej.filter(function (k) { return k === 'aksi-ditahan'; }).length; }
function pasangLayar(f, nama) { var a = new __El('main'); var L = __E['baru/js/layar/' + f + '.js'][nama](a, opsi); L.tampilkan(true); __tuntas(); __sisa(); return { a: a, L: L, s: function () { return L.keadaan.baca(); }, setel: function (p) { L.keadaan.setel(p); __tuntas(); } }; }
var ANTRE = D.KABAR_ANTRE;

// ================= STOK (owner) =================
var ST = pasangLayar('stok', 'pasangLayarStok');
function drafMasuk(X, karung, tambah) { klik(X.a, 'bukaMasuk'); __tuntas(); var d = JSON.parse(J(X.s().masuk)); d.pemasok = 'Pemasok Contoh'; d.caraBayar = 'utang';   // bon: laci kotak pasir tetap cukup untuk kasus Uang & Harga
  d.baris[0] = Object.assign(d.baris[0], { merk: 'Angsa', jumlahKarung: String(karung), beratKarung: 50, hargaPerKg: '13.750', timbangKg: String(karung * 50) }); Object.assign(d, tambah || {}); X.setel({ masuk: d, yakinM: false }); }
(function () {
  baru(); drafMasuk(ST, 70); var t0 = ditahan(ST.a);
  klik(ST.a, 'mSimpan'); klik(ST.a, 'mSimpan'); var n1 = kiriman('batchMasuk'), t1 = ditahan(ST.a) - t0;
  maju(1500); var k1 = ST.s().kabar, kosong = !ST.s().masuk.pemasok;
  klik(ST.a, 'mSimpan'); maju(1500);
  ok('Stok › Barang masuk (owner): SIMPAN diketuk dua kali selama kiriman menunggu → SATU kedatangan, ketukan kedua ditahan ("aksi-ditahan"); sesudah selesai draf kosong, ketukan susulan tidak menulis',
    n1 === 1 && t1 === 1 && kosong && k1.indexOf(ANTRE) === 0 && kiriman('batchMasuk') === 1 && /belum diisi/.test(ST.s().kabar), [n1, t1, kosong, k1, kiriman('batchMasuk'), ST.s().kabar]);
})();
(function () {   // SCM-8: kedatangan < 60 karung — ketuk 1 minta yakin, ketuk 2 menulis, ketuk 3 selama menunggu ditahan
  baru(); drafMasuk(ST, 20); var t0 = ditahan(ST.a);
  klik(ST.a, 'mSimpan'); var y = ST.s().yakinM, n0 = kiriman('batchMasuk');
  klik(ST.a, 'mSimpan'); klik(ST.a, 'mSimpan'); var n1 = kiriman('batchMasuk'), t1 = ditahan(ST.a) - t0; maju(1500);
  ok('Stok › Barang masuk < 60 karung (owner): ketuk 1 minta "ketuk sekali lagi", ketuk 2 menulis, ketuk 3 selama menunggu ditahan → SATU kedatangan',
    y === true && n0 === 0 && n1 === 1 && t1 === 1 && kiriman('batchMasuk') === 1, [y, n0, n1, t1]);
})();
(function () {   // kiriman ditolak server → penahan lepas, ketukan berikutnya jalan
  baru(); drafMasuk(ST, 70); TOLAK = true;
  klik(ST.a, 'mSimpan'); var k1 = ST.s().kabar; klik(ST.a, 'mSimpan'); TOLAK = false;
  ok('Stok › Barang masuk: kiriman DITOLAK server → kabar DITOLAK, penahan lepas, ketukan berikutnya menjalankan simpan lagi (2 kiriman, bukan tombol mati)',
    /^DITOLAK/.test(k1) && TULISAN.length === 2, [k1, TULISAN.length]);
  maju(1500); klik(ST.a, 'mBaru'); __tuntas();
})();
(function () {   // Buka karung: data-merk ikut kunci
  baru(); var t0 = ditahan(ST.a);
  klik(ST.a, 'bukaKarung', { merk: 'Angsa' }); klik(ST.a, 'bukaKarung', { merk: 'Angsa' }); var n1 = TULISAN.length, t1 = ditahan(ST.a) - t0;
  klik(ST.a, 'bukaKarung', { merk: 'Kumala' }); var n2 = TULISAN.length; maju(1500);
  ok('Stok › Buka karung Angsa dua kali selama menunggu → SATU karung dibuka; Buka karung Kumala sesudahnya TETAP jalan (data-merk lain = kunci lain)',
    n1 === 1 && t1 === 1 && n2 === 2 && kiriman('wadahLiteran') === 2, [n1, t1, n2, TULISAN.map(function (x) { return x.dok.map(function (d) { return d.koleksi; }); })]);
})();
(function () {   // Adukan
  baru(); klik(ST.a, 'bukaAdukan'); __tuntas();
  ST.setel({ adukan: { tanggal: '2026-09-21', bahan: [{ merk: 'Angsa', kg: '50' }], bahanKemasan: [], hasil: [{ nama: 'Angsa', ukuran: '5', unit: '10', kantongJenis: '', kantongJumlah: '' }], upah: '' }, yakinA: false });
  klik(ST.a, 'aSimpan'); klik(ST.a, 'aSimpan'); var n1 = TULISAN.length; maju(1500);
  ok('Stok › Adukan: SIMPAN diketuk dua kali → SATU adukan', n1 === 1 && /Adukan tersimpan/.test(ST.s().kabar), [n1, ST.s().kabar]);
})();
(function () {   // mode cadangan: tanpa penulis, kiriman selesai seketika → ketukan kedua bertemu draf kosong
  baru(); D.setelPenulis(null); var b0 = D.ambilSemuaBatch().length; drafMasuk(ST, 70);
  klik(ST.a, 'mSimpan'); __tuntas(); var b1 = D.ambilSemuaBatch().length, k1 = ST.s().kabar;
  klik(ST.a, 'mSimpan'); __tuntas(); var b2 = D.ambilSemuaBatch().length;
  ok('Stok › Barang masuk, mode cadangan: kiriman selesai sebelum ketukan kedua → ketukan kedua bertemu draf KOSONG, tidak menulis, kabarnya menyebut isian yang kosong',
    b1 === b0 + 1 && /^SIMULASI/.test(k1) && b2 === b1 && /belum diisi/.test(ST.s().kabar), [b0, b1, b2, k1, ST.s().kabar]);
  D.setelPenulis(PENULIS);
})();

// ================= STOK (akun tablet Penjaga laci) =================
(function () {
  AKUN = TABLET; var X = pasangLayar('stok', 'pasangLayarStok');
  baru(); drafMasuk(X, 70, { bongkar: '50.000', bayarSupir: '100.000' }); var t0 = ditahan(X.a);
  klik(X.a, 'mSimpan'); klik(X.a, 'mSimpan'); var n1 = TULISAN.length, t1 = ditahan(X.a) - t0; maju(1500);
  ok('Stok › Barang masuk dari akun TABLET: SIMPAN dua kali → SATU kiriman (1 kedatangan bon + titipan bongkar & supir sekali, bukan dua)',
    n1 === 1 && t1 === 1 && dok('batchMasuk') === 1 && dok('persetujuan') === TULISAN[0].dok.filter(function (d) { return d.koleksi === 'persetujuan'; }).length && dok('persetujuan') >= 2, [n1, t1, dok('batchMasuk'), dok('persetujuan')]);
  baru(); drafMasuk(X, 20);
  klik(X.a, 'mSimpan'); var y = X.s().yakinM; klik(X.a, 'mSimpan'); klik(X.a, 'mSimpan'); var n2 = kiriman('batchMasuk'); maju(1500);
  ok('Stok › Barang masuk < 60 karung dari akun TABLET: ketuk 1 minta yakin, ketuk 2 menulis, ketuk 3 ditahan → SATU kedatangan', y === true && n2 === 1 && kiriman('batchMasuk') === 1, [y, n2]);
  AKUN = OWNER;
})();

// ================= PELANGGAN =================
(function () {
  var M = __E['baru/js/mesin/beku.js']; var X = pasangLayar('pelanggan', 'pasangLayarPelanggan');
  var o = M.hitungPiutang().filter(function (x) { return x.sisa > 50000; })[0]; var sisa = function () { return M.hitungPiutang().filter(function (x) { return x.kunci === o.kunci; })[0].sisa; };
  baru(); klik(X.a, 'keBon', { kunci: o.kunci }); klik(X.a, 'lembarBon', { l: 'bayar' }); X.setel({ bayar: { nominal: '30.000', cara: 'Tunai', catatan: '', pengantar: '' } });
  var s0 = sisa(); var t0 = ditahan(X.a);
  klik(X.a, 'bayarSimpan'); klik(X.a, 'bayarSimpan'); var n1 = kiriman('piutangMutasi'), t1 = ditahan(X.a) - t0; maju(1500);
  ok('Pelanggan › CATAT PEMBAYARAN Rp30.000 diketuk dua kali → SATU pembayaran, sisa bon turun 30.000 sekali (bukan 60.000)', n1 === 1 && t1 === 1 && sisa() === s0 - 30000, [n1, t1, s0, sisa()]);
  baru(); klik(X.a, 'lembarBon', { l: 'hapus' }); X.setel({ hapusIsi: { nominal: '10.000', alasan: 'Uji' } });
  klik(X.a, 'hapusSimpan'); var y = X.s().yakinHapus; klik(X.a, 'hapusSimpan'); klik(X.a, 'hapusSimpan'); var n2 = kiriman('piutangMutasi'); maju(1500);
  ok('Pelanggan › HAPUS DARI BUKU: ketuk 1 minta yakin, ketuk 2 menulis, ketuk 3 selama menunggu ditahan → SATU hapus', y === true && n2 === 1 && kiriman('piutangMutasi') === 1, [y, n2]);
})();

// ================= HARGA › Bon pemasok =================
(function () {
  var X = pasangLayar('harga', 'pasangLayarHarga'); var BP = __E['baru/js/layar/bon-pemasok-logika.js'];
  var b = BP.susunBon(new Date()).bon[0];
  baru(); klik(X.a, 'bpBayarBuka', { pemasok: b.pemasok }); X.setel({ bayar: Object.assign({}, X.s().bayar, { ketik: '100.000', dari: 'laci' }) });
  klik(X.a, 'bpSimpanBayar'); klik(X.a, 'bpSimpanBayar'); var n1 = kiriman('utangPemasokMutasi'); maju(1500);
  var id = TULISAN.length ? TULISAN[0].dok[0].data.id : null; var u = X.s().urung;
  ok('Harga › Bon pemasok: BAYAR diketuk dua kali → SATU pembayaran, dan "batalkan pembayaran tadi" menunjuk pembayaran yang tertulis itu',
    n1 === 1 && TULISAN.length === 1 && !!u && String(u.id) === String(id), [n1, TULISAN.length, id, u]);
})();

// ================= UANG =================
(function () {
  var X = pasangLayar('uang', 'pasangLayarUang');
  baru(); X.setel({ tabK: 'catat', catat: { untuk: 'toko', dari: 'laci', perlu: 'Bensin antar', ketik: '30.000', catatan: '', nota: '', alasanKas: '', alasanNota: '' } });
  klik(X.a, 'ukSimpan'); klik(X.a, 'ukSimpan'); var n1 = TULISAN.length; maju(1500);
  ok('Uang › uang keluar Rp30.000 diketuk dua kali → SATU catatan pengeluaran', n1 === 1 && kiriman('pengeluaranHarian') === 1, [n1, X.s().kabar]);
  baru(); X.setel({ pindah: { dari: 'laci', ke: 'brankas', ketik: '200.000', alasan: 'Simpan aman', adminI: -1 } });
  klik(X.a, 'puSimpan'); klik(X.a, 'puSimpan'); var n2 = TULISAN.length; maju(1500);
  ok('Uang › pindah uang laci → brankas diketuk dua kali → SATU pindahan', n2 === 1 && kiriman('pindahUang') === 1, [n2, X.s().kabar]);
  baru(); X.setel({ orangU: 'Pekerja A', lembarU: 'kasbon', kasbonK: { ketik: '20.000', alasan: 'Uji', dari: 'laci' } });
  klik(X.a, 'upKasbonSimpan'); klik(X.a, 'upKasbonSimpan'); var n3 = TULISAN.length; maju(1500);
  ok('Uang › kasbon karyawan diketuk dua kali → SATU kasbon', n3 === 1 && kiriman('kasbonMutasi') === 1, [n3, X.s().kabar]);
  baru(); var t0 = ditahan(X.a);
  klik(X.a, 'upHari', { nama: 'Pekerja A', iso: '2026-09-20', nilai: '' }); maju(100); klik(X.a, 'upHari', { nama: 'Pekerja A', iso: '2026-09-18', nilai: '' }); maju(1500);
  var ab = D.ambilAbsenKaryawan().filter(function (a) { return a.id === 'pekerja a|2026-09'; })[0] || {};
  ok('Uang › sel hari kerja: dua sel BERBEDA diketuk beruntun → dua-duanya tertulis (data-iso lain = kunci lain, tidak ditahan)',
    TULISAN.length === 2 && ditahan(X.a) === t0 && ab.hari && ab.hari['2026-09-20'] !== undefined && ab.hari['2026-09-18'] !== undefined, [TULISAN.length, ab.hari]);
})();

// ================= LAPORAN › Aset tetap & Jurnal =================
(function () {
  var X = pasangLayar('laporan', 'pasangLayarLaporan');
  baru(); X.setel({ drafAs: { id: '', nama: 'Timbangan duduk', jenis: 'kecil', harga: '2.400.000', tanggalBeli: '2026-09-10', umurBulan: '', sisa: '', dariKeluar: '', catatan: '', bayar: 'owner' }, yakinAs: null });
  klik(X.a, 'asSimpan'); klik(X.a, 'asSimpan'); var n1 = TULISAN.length, k1 = X.s().kabar; maju(1500);
  ok('Laporan › Aset tetap "dibawa owner": SIMPAN diketuk dua kali → SATU kiriman aset', n1 === 1 && X.s().drafAs === null, [n1, k1, X.s().kabar]);
  baru(); X.setel({ drafJk: { id: '', tanggal: '2026-09-18', ket: 'Upah lembur lupa dicatat', baris: [{ akun: 'labaKoreksi', d: '75.000', k: '' }, { akun: 'utangLain', d: '', k: '75.000' }] }, yakinJk: null });
  klik(X.a, 'jkSimpan'); klik(X.a, 'jkSimpan'); var n2 = TULISAN.length; maju(1500);
  ok('Laporan › Jurnal: koreksi jurnal diketuk dua kali → SATU kiriman koreksi', n2 === 1 && X.s().drafJk === null, [n2, X.s().kabar]);
})();

// ================= JUAL (+ panel Pesanan & Antar) =================
var JL = __E['baru/js/layar/jual-logika.js'], AJL = __E['baru/js/layar/antar-logika.js'], PO = __E['baru/js/layar/pesanan-logika.js'], RT = __E['baru/js/layar/retur-logika.js'];
// bukti terima tiruan (bentuk opsi.bukti app.js: ada/baca/simpan) — dipasang SEBELUM layar Jual dibuat (buatPanelAntar membaca opsi.bukti sekali).
// simpan = simpanBuktiTerima: unggahan menggantung 20.000 ms jam palsu (batas tungguServer) lalu {antre}; BUKTI_TOLAK = server menolak seketika.
var UNGGAH = [], BUKTI_TOLAK = false;
opsi.bukti = { ada: function () { return true; }, baca: function () { return Promise.resolve([]); },
  simpan: function (daftar) { UNGGAH.push((daftar || []).map(function (x) { return x.jenisBukti + ':' + x.isiBukti; }));
    if (BUKTI_TOLAK) return Promise.resolve({ gagal: true, pesan: 'uji: bukti ditolak server' });
    return new Promise(function (r) { setTimeout(function () { r({ antre: true }); }, 20000); }); } };
var JX = pasangLayar('jual', 'pasangLayarJual');
(function () {   // batal karcis kasir darurat
  var c = D.cacheMentah('penjualan').filter(function (p) { return !p.dibatalkan && !p.dikoreksiOleh && p.hargaTotal > 0; })[0];
  var kc = Object.assign({}, c, { id: 8400000000001, grupNota: 'gUjiKC', trxId: 'tUjiKC', jenis: 'kasir_darurat_nominal', tanggal: '2026-09-21', jam: '09:00', hargaTotal: 15000 });
  delete kc.dibatalkan; delete kc.dikoreksiOleh; D.pasok('penjualan', D.cacheMentah('penjualan').concat([kc]));
  baru(); JX.setel({ kcBatal: { id: String(kc.id), alasan: 'salah ketik, contoh uji' } }); var t0 = ditahan(JX.a);
  klik(JX.a, 'kcBatalSimpan'); klik(JX.a, 'kcBatalSimpan'); var n1 = TULISAN.length, t1 = ditahan(JX.a) - t0; maju(1500);
  ok('Jual › batal karcis kasir darurat diketuk dua kali → SATU kiriman, ketukan kedua ditahan', n1 === 1 && t1 === 1 && JX.s().kcBatal === null, [n1, t1, JX.s().kabar]);
})();
(function () {   // batalkan nota terakhir
  var p = D.cacheMentah('penjualan').filter(function (x) { return !x.dibatalkan && !x.dikoreksiOleh && x.trxId && x.jenis !== 'kasir_darurat_nominal'; })[0];
  var ids = D.cacheMentah('penjualan').filter(function (x) { return String(x.trxId) === String(p.trxId) && !x.dibatalkan; }).map(function (x) { return x.id; });
  baru(); JX.setel({ notaTerakhir: { trxId: p.trxId, idPenjualan: ids, pada: Date.now(), ringkas: 'nota contoh' } });
  klik(JX.a, 'batalkanNota'); klik(JX.a, 'batalkanNota'); var n1 = TULISAN.length; maju(1500);
  ok('Jual › Batalkan nota terakhir diketuk dua kali → SATU kiriman pembatalan', n1 === 1 && JX.s().notaTerakhir === null && /Nota dibatalkan/.test(JX.s().kabar), [n1, JX.s().kabar]);
})();
(function () {   // retur tanpa nota
  var B = RT.daftarBarangRetur().karung[0];
  baru(); JX.setel({ lembar: 'returTanpa', rtJenis: 'karung', rtBarang: B.kunci, ketik: '1', rtAlasan: 'Salah beli', rtKondisi: 'utuh', rtPenyelesaian: 'refund', rtNominal: '100.000', rtYakin: true });
  klik(JX.a, 'catatReturTanpa'); klik(JX.a, 'catatReturTanpa'); var n1 = kiriman('retur'); maju(1500);
  ok('Jual › retur TANPA nota diketuk dua kali → SATU retur', n1 === 1 && TULISAN.length === 1 && /Retur TANPA NOTA dicatat/.test(JX.s().kabar), [n1, TULISAN.length, JX.s().kabar]);
})();
(function () {   // JLC-2: retur BERNOTA sebagian — nota karung tunai, sebagian kecil isinya kembali (susunRetur cabang refund, bukan bon)
  var pilih = null;
  D.cacheMentah('penjualan').some(function (p) {
    if (p.dibatalkan || p.dikoreksiOleh || p.jenis === 'kemasan') return false;
    var n = RT.notaDitunjuk(Object.assign(RT.returAwal(), { rtNotaId: p.id, ketik: '10' }));
    if (n && !n.hilang && n.d && n.d.ok && !n.bon && n.d.satuan !== 'unit' && n.d.sisa > 10) { pilih = { id: p.id, sisa: n.d.sisa }; return true; } return false; });
  baru(); JX.setel(Object.assign(RT.returAwal(), { lembar: 'retur', rtNotaId: pilih ? pilih.id : null, ketik: '10', rtAlasan: 'Kelebihan beli', rtKondisi: 'utuh', rtPenyelesaian: 'refund' }));
  var t0 = ditahan(JX.a);
  klik(JX.a, 'catatRetur'); klik(JX.a, 'catatRetur'); var n1 = kiriman('retur'), t1 = ditahan(JX.a) - t0; maju(1500);
  var r = TULISAN.length ? (TULISAN[0].dok.filter(function (d) { return d.koleksi === 'retur'; })[0] || { data: {} }).data : {};
  ok('Jual › retur BERNOTA sebagian (10 kg dari satu nota karung) diketuk dua kali → SATU retur, ketukan kedua ditahan',
    !!pilih && n1 === 1 && t1 === 1 && TULISAN.length === 1 && r.jumlahDikembalikan === 10 && String(r.notaAsalId) === String(pilih.id) && /Retur dicatat/.test(JX.s().kabar),
    [pilih, n1, t1, TULISAN.length, r.jumlahDikembalikan, JX.s().kabar]);
})();
(function () {   // JLC-2: MINTA OWNER nego dari akun tablet — satu permintaan persetujuan, bukan dua
  AKUN = TABLET; var AS = __E['baru/js/layar/akses-layar.js'];
  var s0 = Object.assign({}, JX.s(), { keranjang: [], negoMinta: null });
  var c = JL.susunRak(s0).karung.filter(function (x) { return x.kunci === 'Angsa'; })[0];
  var pK = c ? JL.masukkan(Object.assign({}, s0, { pilih: c }), 2) : {}; JX.setel({ keranjang: pK.keranjang || [], negoMinta: null });
  var b = JX.s().keranjang[0]; var harga = 0;
  var sb = Object.assign({}, JX.s(), { negoAkun: TABLET, negoHak: AS.hakAkun(TABLET, 'nego'), negoBisaMinta: !!(AS.bolehMintaOwner(TABLET) || {}).boleh });
  for (var hg = b ? b.trx.hargaSatuan - 500 : 0; hg > 0; hg -= 500) { var p = JL.putusNego(sb, b.id, hg); if (p && p.status === 'minta') { harga = hg; break; } }
  JX.setel({ negoId: b ? b.id : null, lembar: 'nego', ketik: String(harga) }); klik(JX.a, 'terapkanNego'); var m = JX.s().negoMinta;
  baru(); var t0 = ditahan(JX.a);
  klik(JX.a, 'mintaOwnerNego'); klik(JX.a, 'mintaOwnerNego'); var n1 = kiriman('persetujuan'), t1 = ditahan(JX.a) - t0; maju(1500);
  ok('Jual › MINTA OWNER nego (akun tablet) diketuk dua kali → SATU permintaan persetujuan, ketukan kedua ditahan',
    !!m && n1 === 1 && t1 === 1 && TULISAN.length === 1 && dok('persetujuan') === 1 && JX.s().negoMinta === null, [harga, m, n1, t1, TULISAN.length, JX.s().kabar]);
  JX.setel({ keranjang: [], negoId: null, negoMinta: null, lembar: null, ketik: '' }); AKUN = OWNER;
})();
var PS = null;
(function () {   // panel Pesanan: CATAT PESANAN, lalu uang muka lewat Enter + ketuk
  var A = JX.a.__aksi; var c = JL.susunRak(JX.s()).karung.filter(function (x) { return x.kunci === 'Kumala'; })[0];
  baru(); A.psBaru(); A.psKetik('Pembeli Contoh', { dataset: { kolom: 'nama' } }); A.psKetik('2026-09-23', { dataset: { kolom: 'tanggalKirim' } });
  A.psPilihChip({ jalur: 'karung', kunci: c.kunci, berat: String(c.berat) }); A.psJumlah('2'); A.psTambah(); __tuntas();
  klik(JX.a, 'psSimpan'); klik(JX.a, 'psSimpan'); var n1 = kiriman('pesanan'); maju(1500);
  PS = (TULISAN[0] && TULISAN[0].dok.filter(function (d) { return d.koleksi === 'pesanan'; })[0] || { data: {} }).data;
  ok('Jual › panel Pesanan: CATAT PESANAN diketuk dua kali → SATU pesanan', n1 === 1 && TULISAN.length === 1 && JX.s().psDraf === null, [n1, TULISAN.length, JX.s().kabar]);
  baru(); klik(JX.a, 'psDpBuka', { id: String(PS.id) }); A.psDpKetik('50.000'); __tuntas(); var t0 = ditahan(JX.a);
  enter(JX.a, 'psDpSimpan', { ketik: 'psDpKetik' }, '50.000'); klik(JX.a, 'psDpSimpan'); var n2 = kiriman('piutangMutasi'), t2 = ditahan(JX.a) - t0; maju(1500);
  var um = PO.poUangMuka(String(PS.id));
  ok('Jual › panel Pesanan: Enter di kotak uang muka lalu ketuk SIMPAN UANG MUKA → SATU uang muka, total uang muka Rp50.000 (bukan Rp100.000)',
    n2 === 1 && t2 === 1 && um.total === 50000 && um.daftar.length === 1, [n2, t2, um]);
})();
// surat jalan BAYAR DI TEMPAT baru (1 karung Kumala) langsung di tembolok — status 'berangkat'. Nama pengantar = nama contoh di luar daftar (kurir lepas boleh).
var WA = { tanggal: '2026-09-21', jam: '10:00', kini: new Date().toISOString(), kodePerangkat: 'TES', idUnik: function () { return 'u' + Math.random(); } };
function sjBaru(nama) {
  var s = JL.keadaanAwal(); s.sekarang = new Date();
  var terap = function (p) { s = Object.assign({}, s, p); JL.sinkronKeranjang(s); };
  var c = JL.susunRak(s).karung.filter(function (x) { return x.kunci === 'Kumala'; })[0];
  terap(JL.ketukChip(s, c)); terap({ ketik: '1' }); terap(JL.masukkan(s));
  terap({ pelanggan: nama, antar: Object.assign(AJL.ajDrafBaru(nama), { ongkir: '0', alamat: 'Gang Contoh 2', pengantar: 'Pengantar Contoh' }) }); terap(AJL.ajSetelCod(s, true));
  var N = JL.susunNotaDokumen(s, WA); if (N.dokumen) D.terapkanKeCache(N.dokumen);
  return { sj: N.dokumen ? N.dokumen.filter(function (x) { return x.koleksi === 'suratJalan'; })[0].data : null, tolak: N.tolak || JL.alasanTolak(s) };
}
(function () {   // panel Antar: setor menyusul SEBAGIAN untuk surat jalan bayar di tempat
  var B = sjBaru('Pembeli Antar'); var sj = B.sj;
  var R = sj ? AJL.ajSusunTerima(AJL.ajCari(sj.id), { ttdId: 'T1', fotoId: '', uang: '100000', caraUang: 'Tunai', penerima: 'Pembeli Antar', oleh: 'Owner' }, WA) : { tolak: 'tanpa surat jalan' };
  if (R.dokumen) D.terapkanKeCache(R.dokumen);
  baru(); klik(JX.a, 'ajBukaDaftar'); klik(JX.a, 'ajSetorBuka', { id: sj ? String(sj.id) : '' }); JX.a.__aksi.ajSetorKetik('50000'); __tuntas();
  klik(JX.a, 'ajSetorSimpan'); klik(JX.a, 'ajSetorSimpan'); var n1 = kiriman('piutangMutasi'); maju(1500);
  ok('Jual › panel Antar: setor menyusul SEBAGIAN (Rp50.000) diketuk dua kali → SATU setoran',
    !!sj && !R.tolak && n1 === 1 && TULISAN.length === 1 && JX.s().ajSetor === null, [B.tolak, R.tolak, n1, TULISAN.length, JX.s().kabar]);
})();

// ---- PRM-2: SIMPAN · DITERIMA (ajTerimaSimpan). Jendela terpanjang: bukti diunggah dulu (sampai 20 dtk), baru pelunasan & surat jalan ditulis.
// Kanvas tiruan: kotak tanda tangan (canvas[data-ttd]) & kanvas pengecil foto (document.createElement('canvas')) — getContext diam, toDataURL ±150 byte.
function kanvasTiruan() { var c = new __El('canvas'); c.width = 600; c.height = 200; c.setPointerCapture = function () {};
  c.getContext = function () { var f = function () {}; return { fillRect: f, beginPath: f, moveTo: f, lineTo: f, stroke: f, drawImage: f }; };
  c.toDataURL = function (jenis) { return 'data:' + (jenis || 'image/png') + ';base64,' + 'QUJD'.repeat(50); };
  c.closest = function (sel) { return sel === 'canvas[data-ttd]' ? c : null; }; return c; }
var KANVAS = kanvasTiruan();
var __buatAsli = document.createElement; document.createElement = function (t) { return t === 'canvas' ? kanvasTiruan() : __buatAsli.call(document, t); };
var __qsAsli = document.querySelector; document.querySelector = function (sel) { return sel === 'canvas[data-ttd]' ? KANVAS : __qsAsli.call(document, sel); };
var __qsAkar = JX.a.querySelector; JX.a.querySelector = function (sel) { return sel === 'canvas[data-ttd]' ? KANVAS : __qsAkar.call(JX.a, sel); };
var createImageBitmap = function () { return Promise.resolve({ width: 1600, height: 1200 }); };
// foto lembar toko: peristiwa 'change' pada input data-aj-foto (pendengar ASLI panel Antar) → pengecil foto bon → foto diingat panel
function pilihFoto(akar) { var el = new __El('input'); el.files = [{ name: 'lembar-toko.jpg', type: 'image/jpeg', size: 2400000 }];
  el.closest = function (sel) { return sel === '[data-aj-foto]' ? el : null; };
  (akar.__dengar.change || []).forEach(function (f) { f({ target: el }); }); for (var i = 0; i < 6; i++) __kurasMikro(); __tuntas(); }
// tanda tangan di layar: pointerdown + 20 pointermove + pointerup di kanvas (pendengar ASLI panel Antar) → 21 titik goresan (cukup ≥ 12)
function goresTtd(akar) { var ev = function (x, y) { return { target: KANVAS, pointerId: 1, clientX: x, clientY: y, preventDefault: function () {} }; };
  (akar.__dengar.pointerdown || []).forEach(function (f) { f(ev(10, 50)); });
  for (var i = 1; i <= 20; i++) (akar.__dengar.pointermove || []).forEach(function (f) { f(ev(10 + i * 12, 50 + (i % 5) * 9)); });
  (akar.__dengar.pointerup || []).forEach(function (f) { f(ev(250, 60)); }); __tuntas(); }
function bukaTerima(sj) { klik(JX.a, 'ajBukaDaftar'); klik(JX.a, 'ajTerimaBuka', { id: sj ? String(sj.id) : '' }); __tuntas(); }
var untukSJ = function (sj) { return function (d) { return !!sj && d.untukSJ === String(sj.noSJ); }; };
var sjDiterima = function (sj) { return function (d) { return !!sj && String(d.id) === String(sj.id) && d.status === 'diterima'; }; };
(function () {   // cara KERTAS (cara utama, owner): foto lembar toko yang ditandatangani
  var B = sjBaru('Pembeli Kertas'); var sj = B.sj;
  baru(); UNGGAH = []; bukaTerima(sj); pilihFoto(JX.a); var siap = /Foto siap/.test(JX.s().kabar); var t0 = ditahan(JX.a);
  klik(JX.a, 'ajTerimaSimpan'); klik(JX.a, 'ajTerimaSimpan'); var u1 = UNGGAH.length, n1 = TULISAN.length, t1 = ditahan(JX.a) - t0;
  maju(10000); klik(JX.a, 'ajTerimaSimpan'); var u2 = UNGGAH.length, t2 = ditahan(JX.a) - t0;   // detik ke-10: unggahan belum selesai → tetap ditahan
  maju(10000); maju(1500);
  ok('Jual › panel Antar: tanda terima cara KERTAS — SIMPAN · DITERIMA diketuk dua kali, lalu sekali lagi di detik ke-10 selama foto diunggah (20 dtk) → foto diunggah SEKALI, SATU pelunasan bayar di tempat, surat jalan diterima sekali',
    !!sj && siap && u1 === 1 && n1 === 0 && t1 === 1 && u2 === 1 && t2 === 2 && UNGGAH.length === 1 && UNGGAH[0].join() === 'foto:kertas'
      && dok('piutangMutasi', untukSJ(sj)) === 1 && dok('suratJalan', sjDiterima(sj)) === 1 && TULISAN.length === 1 && JX.s().lembar === 'antar',
    [B.tolak, siap, u1, n1, t1, u2, t2, UNGGAH, dok('piutangMutasi', untukSJ(sj)), TULISAN.length, JX.s().kabar]);
})();
(function () {   // cara LAYAR dari akun karyawan (staf): tanda tangan di kotak putih, tanpa foto
  AKUN = KARYAWAN; var B = sjBaru('Pembeli Layar'); var sj = B.sj;
  baru(); UNGGAH = []; bukaTerima(sj); klik(JX.a, 'ajCaraTerima', { c: 'layar' }); goresTtd(JX.a); var titik = JX.s().ajTtdN; var t0 = ditahan(JX.a);
  klik(JX.a, 'ajTerimaSimpan'); klik(JX.a, 'ajTerimaSimpan'); var u1 = UNGGAH.length, n1 = TULISAN.length, t1 = ditahan(JX.a) - t0;
  maju(20000); maju(1500);
  var d = TULISAN.length ? (TULISAN[0].dok.filter(function (x) { return x.koleksi === 'suratJalan'; })[0] || { data: {} }).data : {};
  ok('Jual › panel Antar: tanda terima cara LAYAR dari akun KARYAWAN — diketuk dua kali selama tanda tangan diunggah → tanda tangan diunggah SEKALI, SATU kiriman (pelunasan + surat jalan), ditandai atas nama karyawan',
    !!sj && titik >= 12 && u1 === 1 && n1 === 0 && t1 === 1 && UNGGAH.length === 1 && UNGGAH[0].join() === 'ttd:layar'
      && TULISAN.length === 1 && dok('piutangMutasi', untukSJ(sj)) === 1 && dok('suratJalan', sjDiterima(sj)) === 1 && d.ditandaiOleh === KARYAWAN.nama,
    [B.tolak, titik, u1, n1, t1, UNGGAH, TULISAN.length, d.ditandaiOleh, JX.s().kabar]);
  AKUN = OWNER;
})();
(function () {   // bukti DITOLAK server → tidak ada yang ditulis, penahan lepas, foto tetap diingat, ketukan berikutnya mengunggah lagi
  var B = sjBaru('Pembeli Tolak'); var sj = B.sj;
  baru(); UNGGAH = []; bukaTerima(sj); pilihFoto(JX.a);
  BUKTI_TOLAK = true; klik(JX.a, 'ajTerimaSimpan'); var k1 = JX.s().kabar, u1 = UNGGAH.length, n1 = TULISAN.length; BUKTI_TOLAK = false;
  var t0 = ditahan(JX.a); klik(JX.a, 'ajTerimaSimpan'); var u2 = UNGGAH.length, t2 = ditahan(JX.a) - t0;
  maju(20000); maju(1500);
  ok('Jual › panel Antar: tanda terima — bukti DITOLAK server → kabar "TIDAK tersimpan", tidak ada yang ditulis; penahan lepas, ketukan berikutnya mengunggah lagi → SATU pelunasan',
    !!sj && /TIDAK tersimpan/.test(k1) && u1 === 1 && n1 === 0 && u2 === 2 && t2 === 0 && dok('piutangMutasi', untukSJ(sj)) === 1 && TULISAN.length === 1,
    [B.tolak, k1, u1, n1, u2, t2, TULISAN.length, JX.s().kabar]);
})();
(function () {   // T1: foto lembar SUDAH terkirim, lalu tanda terima DITOLAK server → foto tetap diingat (tombol tetap SIMPAN), ketukan berikutnya tidak mengunggah ulang
  var B = sjBaru('Pembeli Ulang'); var sj = B.sj;
  baru(); UNGGAH = []; bukaTerima(sj); pilihFoto(JX.a);
  TOLAK = true; klik(JX.a, 'ajTerimaSimpan'); maju(20000); maju(100); TOLAK = false;
  var k1 = JX.s().kabar, u1 = UNGGAH.length, n1 = TULISAN.length, lembar1 = JX.s().lembar, html1 = String(JX.a.innerHTML || '');
  var idFoto = function (i) { var d = TULISAN[i] ? (TULISAN[i].dok.filter(function (x) { return x.koleksi === 'suratJalan'; })[0] || { data: {} }).data : {}; return (d.buktiFoto || [])[0] || ''; };
  klik(JX.a, 'ajTerimaSimpan'); maju(20000); maju(1500);
  ok('Jual › panel Antar (T1): foto lembar terkirim lalu tanda terima DITOLAK → lembar tetap terbuka dengan foto (tombol SIMPAN · DITERIMA, bukan "Foto lembar dulu"); ketukan berikutnya TIDAK mengunggah ulang, memakai foto yang sama → tersimpan',
    !!sj && /^DITOLAK/.test(k1) && u1 === 1 && n1 === 1 && lembar1 === 'antarTerima' && html1.indexOf('SIMPAN · DITERIMA') >= 0 && html1.indexOf('Foto lembar dulu') < 0
      && UNGGAH.length === 1 && TULISAN.length === 2 && !!idFoto(0) && idFoto(0) === idFoto(1) && JX.s().lembar === 'antar',
    [B.tolak, k1, u1, n1, lembar1, html1.indexOf('SIMPAN · DITERIMA'), html1.indexOf('Foto lembar dulu'), UNGGAH.length, TULISAN.length, idFoto(0), idFoto(1), JX.s().kabar]);
})();
ok('tidak ada galat tertangkap selama rangkaian', __galat.length === 0, __galat.slice(0, 3));
print('@@HASIL@@' + J(H));
"""


def jalankan(ganti=None):
    js, peta, urut = modul_es.bundel(LAYAR, ULM.LINGKUNGAN, ganti)
    # owner 16 Des 2026 (bayar bon yang rapi): sesudah CATAT PEMBAYARAN halaman cek bon orang itu dibuat (kode acak — crypto.getRandomValues, tidak ada di jsc)
    acak = "var __acakN = 0; var crypto = { getRandomValues: function (b) { for (var i = 0; i < b.length; i++) { __acakN = (__acakN * 1103515245 + 12345) % 2147483648; b[i] = (__acakN >> 8) % 248; } return b; } };\n"
    kode = acak + js + '\nvar CAD = ' + json.dumps(ULM.kotak()) + ';\nvar JAM = ' + json.dumps(ULM.JAM) + ';\nvar TITIK = ' + json.dumps(ULM.TITIK_KOTAK) + ';\n' + SKENARIO
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(kode); p = f.name
    try: r = subprocess.run([ULM.JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=600)
    finally: os.unlink(p)
    out = r.stdout or ''; i = out.find('@@HASIL@@')
    if i < 0:
        b = 0
        try: b = int(__import__('re').search(r':(\d+):\d+', r.stderr or '').group(1))
        except Exception: pass
        f, n = modul_es.petakan(peta, b) if b else (None, 0)
        return None, 'JSC JATUH (%s)%s: %s' % (r.returncode, (' di %s:%d' % (f, n)) if f else '', (r.stderr or out)[-1200:])
    return json.loads(out[i + 9:].strip().split('\n')[0]), ''


# (nama, ganti[, wajib]) — wajib = potongan nama kasus yang HARUS ikut jatuh (bukan cukup sembarang kasus): kerusakan itu wajib ketahuan di jalur itu juga
TERIMA = ['tanda terima cara KERTAS', 'tanda terima cara LAYAR']
RUSAK = [
    ('penahan di dom.js dibuang (cek kunci yang masih berjalan) — tanda terima Antar (unggah bukti 20 dtk), retur BERNOTA & MINTA OWNER nego wajib ikut jatuh',
     {DOM: [('if (kunci !== null && jalan.has(kunci)) {', 'if (false) {')]}, TERIMA + ['retur BERNOTA', 'MINTA OWNER nego']),
    ('kunci ketukan = nama aksi saja (data-* tidak ikut)', {DOM: [("return String(nama) + '|' + JSON.stringify(isi);", 'return String(nama);')]}),
    ("'return' di kcBatalSimpan dicabut", {JUAL: [('const b = S().kcBatal; if (!b) return; return tulisUmum(KC.susunBatalKarcis(', 'const b = S().kcBatal; if (!b) return; tulisUmum(KC.susunBatalKarcis(')]}),
    ("'return' di psDpSimpan dicabut", {'baru/js/layar/pesanan-panel.js': [("if (!s.psBuka || tahan()) return; return tulis(PO.poSusunUangMuka(", "if (!s.psBuka || tahan()) return; tulis(PO.poSusunUangMuka(")]}),
    ("'return' di ajSetorSimpan dicabut", {'baru/js/layar/antar-panel.js': [('if (!X) return; return tulis(AJ.ajSusunSetor(', 'if (!X) return; tulis(AJ.ajSusunSetor(')]}),
    ('pembungkus retur tanpa nota yang membuang janji disisipkan sebelum delegasi(akar, aksi)', {JUAL: [('  delegasi(akar, aksi);\n', '  { const asal = aksi.catatReturTanpa; aksi.catatReturTanpa = (a, el, ev) => { asal(a, el, ev); }; }\n  delegasi(akar, aksi);\n')]}),
    ('Enter memakai kunci kosong (tidak pernah ditahan)', {DOM: [('jalankan(el.dataset.enter, f, [el.value, el, ev], kunciKetukan(el.dataset.enter, el.dataset));', 'jalankan(el.dataset.enter, f, [el.value, el, ev], null);')]}),
    ('penahan hanya lepas bila kiriman berhasil', {DOM: [('r.then(lepas, (e) => { lepas(); lapor(e); });', 'r.then((v) => { if (v && !v.gagal) lepas(); }, (e) => { lepas(); lapor(e); });')]},
     ['bukti DITOLAK server']),
    ('pembungkus tanda terima Antar yang membuang janji disisipkan sebelum delegasi(akar, aksi)',
     {JUAL: [('  delegasi(akar, aksi);\n', '  { const asal = aksi.ajTerimaSimpan; aksi.ajTerimaSimpan = (a, el, ev) => { asal(a, el, ev); }; }\n  delegasi(akar, aksi);\n')]}, TERIMA),
    ("'return' di mintaOwnerNego dicabut", {JUAL: [('return tulisUmum(L.susunMintaNego(', 'tulisUmum(L.susunMintaNego(')]}, ['MINTA OWNER nego']),
    ('T1: foto & goresan dilepas SEBELUM tanda terima tersimpan (urutan lama)', {'baru/js/layar/antar-panel.js': [("if (await tulis(r, { lembar: 'antar', ajBuka: null, ajTerima: null, ajTtdN: 0 })) {\n        gores = []; foto = null; ttdUntuk = ''; terkirim = null;", "gores = []; foto = null; ttdUntuk = ''; terkirim = null;\n      if (await tulis(r, { lembar: 'antar', ajBuka: null, ajTerima: null, ajTtdN: 0 })) {")]}, ['panel Antar (T1)']),
    ('T1: bukti yang sudah terkirim diunggah ulang (tidak dipakai lagi)', {'baru/js/layar/antar-panel.js': [('const ulang = terkirim && terkirim.sjId === String(sj.id) && terkirim.kunci === kunci ? terkirim : null;', 'const ulang = null;')]}, ['panel Antar (T1)']),
]


def main():
    if '--kontrol' in sys.argv:
        diam = []
        for r in RUSAK:
            nama, ganti, wajib = r[0], r[1], (r[2] if len(r) > 2 else [])
            try: H, galat = jalankan(ganti)
            except AssertionError as e: print('✗ KONTROL BASI · ' + nama + ' — ' + str(e)); diam.append(nama); continue
            jatuh = [c for c in (H['cek'] if H else []) if not c['ok']]
            luput = [] if galat else [w for w in wajib if not any(w in c['nama'] for c in jatuh)]
            bunyi = bool(jatuh or galat) and not luput
            ket = galat or (jatuh[0]['nama'][:120] if jatuh else '')
            if luput: ket = 'kasus wajib TIDAK jatuh: ' + ', '.join(luput)
            elif wajib and not galat: ket = 'jatuh juga: ' + ', '.join(wajib) + ' · ' + ket
            print(('BERBUNYI ' if bunyi else 'DIAM!!   ') + nama + ('  → ' + ket if ket else ''))
            if not bunyi: diam.append(nama)
        print('kontrol: %d/%d berbunyi' % (len(RUSAK) - len(diam), len(RUSAK)))
        return 3 if diam else 0
    H, galat = jalankan()
    if galat: print('✗ ' + galat); return 2
    for c in H['cek']:
        if not c['ok']: print('✗ ' + c['nama'] + ' → ' + c['ket'])
    lulus = sum(1 for c in H['cek'] if c['ok'])
    print('KETUKAN GANDA UJUNG KE UJUNG (kotak pasir, layar asli + delegasi asli): %d lulus · %d gagal' % (lulus, len(H['cek']) - lulus))
    return 0 if lulus == len(H['cek']) else 1


if __name__ == '__main__':
    sys.exit(main())
