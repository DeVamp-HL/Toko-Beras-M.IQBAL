#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_dokumen_sisa.py — PAKET DOKUMEN & SISA (owner 7 Okt 2026: "harus selesai semua sebelum tanggal 13"). jsc (kotak pasir, ANGKA CONTOH) + statis.

D1 PUSAT DOKUMEN — yang kurang dari visi owner 17 Sep, dibangun di Laporan › Dokumen › Dokumen kecil (pola kertas berkop yang sama: cetak/PDF/WA, bernomor):
  · DAFTAR HARGA untuk pelanggan = katalog yang SEDANG dipakai kasir (sudah terbit; draf tidak ikut, jumlah drafnya disebut), dikelompokkan per merek,
    pilihan kelompok (semua / per kg / per liter / kemasan & karung utuh) dengan jumlah harga (bukan rupiah).
  · HARGA YANG NAIK = katalog sekarang dibanding harga sebelum periode (riwayat terbit `hargaTerbit`): hanya yang naik; turun / kembali / baru diberi
    harga dihitung & disebut; barang baru yang lalu dinaikkan dibanding harga pertamanya; periode 7/30/90 hari/sejak awal tahun; riwayat yang mulai di
    dalam periode disebut; tanpa riwayat sama sekali → ditolak dengan sebabnya. Teks WA: "(+RpX)", bukan "(saldo …)".
  · kop ringkas (DOKUMEN_KOP 'harga'); paket bank: SEMUA nomor dihitung dulu (susunPaketCetakan, urut dari nomor berikut, bentuk = susunCetakan).
  · jalan pintas: Harga › WA → dokumen harga/naik; Pelanggan › lembar bon → Kartu piutang dengan nama itu terpilih (app.js meneruskan keTujuan,
    Laporan.buka menerima `pilih`); pilihan bukan-rupiah digambar teksN.
D3 SISA PENSIUN SISTEM LAMA (#103):
  · tombol bersihkan simpanan lokal sistem lama (Menu › Toko ini › Cadangan & simpanan): daftar kunci DIBEKUKAN dari tag sistem-lama-terakhir (dicocokkan
    kalau tag ada; CI mengambil tag dulu lalu memakai --wajib-tag → tanpa tag GAGAL, bukan dilewati), TIDAK memuat kunci /baru/ maupun kasir darurat;
    antrean lama yang masih berisi DIJAGA sampai salinannya diunduh DAN berkasnya dinyatakan tersimpan (unduhan sendiri tidak memasang penanda); berkas
    unduhan tanpa salinan PIN owner; dua ketukan; layar hanya membaca/menghapus kunci dari daftar itu, dan menghitungnya saat lembar dibuka — bukan tiap
    Menu digambar.
  · tinjauan 7 Okt: tombol kartu piutang di lembar bon hanya untuk akun yang boleh membuka Laporan (bolehBukaLayar); peringatan kuota menunjuk tombol
    bersihkan hanya kalau ada sisa lama (ada/tidak dari JUMLAH simpanan, bukan KB yang dibulatkan); kalimat layar tanpa jalur berkas repo.
  · kalimat layar yang menyuruh "lewat sistem lama" (uang, harga, pelanggan, menu, akses-kasir-logika, sistem-logika) sudah diganti jalan di /baru/ atau
    kalimat jujur.
PROSEDUR PULIH DARURAT (audit akhir P1, sanggahan 8 Okt 2026) — docs/prosedur-pulih-darurat.md dikerjakan owner sendiri sejak 13 Okt, dan dulu tidak ada
uji yang membacanya: sidik firestore.rules (awalan & byte) dan firestore.rules.v3 = shasum berkas repo; baris 2 yang dikutip = baris 2 firestore.rules;
tidak ada jalur "Menu › Sistem …" selain kalimat penjelas; langkah 4 tanpa uji-rules-v6 / "17 kasus"; aturan berhenti langkah 4 TIDAK berlaku selama
baris 2 bukan v7 (aturan darurat tidak boleh tertinggal); kutipan pita arsip = teks pita di layar; nama laci / tombol / butir yang disebut ada di layar.
(D2 Safari = uji_safari_webkit.py; tab Kasir & PIN = uji_operator_pin.py; 404.html = uji_csp.py & uji_pensiun_sistem_lama.py.)

    python3 alat-uji/uji_dokumen_sisa.py            → N lulus · 0 gagal
    python3 alat-uji/uji_dokumen_sisa.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
    --wajib-tag (CI)                                 → tag sistem-lama-terakhir WAJIB ada: tanpa tag pencocokan daftar beku GAGAL, bukan dilewati
"""
import os, re, sys, json, glob, subprocess, tempfile, copy, hashlib
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_laporan_baru as UL  # noqa: E402  (kotak pasir & daftar modul laporan yang sama)
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = list(dict.fromkeys(UL.MODUL + ['baru/js/data/akses.js', 'baru/js/layar/sistem-logika.js', 'baru/js/layar/akses-layar.js']))
WAJIB_TAG = '--wajib-tag' in sys.argv
AKL = 'baru/js/layar/akses-layar.js'
LL = 'baru/js/layar/laporan-logika.js'; LAP = 'baru/js/layar/laporan.js'; SL = 'baru/js/layar/sistem-logika.js'; MENU = 'baru/js/layar/menu.js'
HARGA = 'baru/js/layar/harga.js'; PEL = 'baru/js/layar/pelanggan.js'; PLL = 'baru/js/layar/pelanggan-logika.js'; APP = 'baru/js/app.js'; UANG = 'baru/js/layar/uang.js'; AKP = 'baru/js/layar/akses-kasir-logika.js'
DARURAT = 'kasir-darurat-nominal.html'
PROS = 'docs/prosedur-pulih-darurat.md'; RULES = 'firestore.rules'; RULES3 = 'firestore.rules.v3'; TBL = 'baru/js/layar/tutup-buku-logika.js'
KPL = 'baru/js/layar/kunci-periode-logika.js'
# nama laci / tab / tombol / butir / pil yang disebut prosedur dan harus ada di kalimat layar /baru/ (huruf besar-kecil diabaikan, komentar // tidak dihitung)
# owner 9 Okt 2026 (Blaze, hemat baca MATI SELAMANYA): tombol hemat baca yang hanya berguna saat menyala ("baca penuh sekarang", "saya baru mengubah data
# lewat Console", "minta semua perangkat baca penuh", pil "memeriksa data") tidak lagi disebut prosedur — yang tersisa: tab Hemat baca & tombol mematikannya
LABEL_PROSEDUR = ['Toko ini', 'Perangkat & antrean', 'Cadangan & simpanan', 'Hemat baca', 'Antrean kirim',
                  'matikan hemat baca di perangkat ini', 'Perkiraan kuota Firestore', 'Muat dalam kuota satu hari', 'MEPET',
                  'TIDAK MUAT', 'unduh hasil pemeriksaan (berkas)', 'Simpan putusan', 'Tidak ada notanya? Retur ketik tangan', 'Uang kembali', 'Catat pembayaran',
                  'Semua perangkat berdenyut dalam 24 jam terakhir', 'Tidak ada perangkat yang masih menyimpan antrean', 'sudah tidak dipakai',
                  'Ada pengeluaran belum dicatat', 'memuat…', 'semua sampai', 'ditolak server', 'terkunci dan arsipnya habis']

# ---- KOTAK PASIR tambahan (ANGKA CONTOH): katalog terbit + riwayat terbit + satu draf + kop lengkap. Jam dikunci 19 Sep 2026 (uji_laporan_baru).
#   t1 25 Agu: Angsa/kg 14.000 → 14.200 · IR64 Apex/kg baru diberi harga 15.000
#   t2 10 Sep: Angsa/kg 14.200 → 14.500 · Angsa 5 kg 70.000 → 73.000
#   t3 15 Sep: Angsa 5 kg 73.000 → 72.000 (turun sebagian)
#   t4 18 Sep: IR64 Apex/kg 15.000 → 15.200
#   katalog sekarang: Angsa/kg 14.500 (draf 14.800 belum terbit) · Angsa 5 kg 72.000 · IR64 Apex/kg 15.200
KOTAK = copy.deepcopy(UL.KOTAK)
KOTAK['katalogHargaKarung'] = [{'id': 'Angsa', 'merk': 'Angsa', 'hargaPerKg': 14500}, {'id': 'IR64 Apex', 'merk': 'IR64 Apex', 'hargaPerKg': 15200}]
KOTAK['katalogHargaKemasan'] = [{'id': 'angsa_5kg', 'merk': 'Angsa', 'ukuran': 5, 'hargaPerUnit': 72000}]
KOTAK['hargaTerbit'] = [
    {'id': 101, 'tanggal': '2026-08-25', 'jam': '09:00', 'n': 2, 'daftar': [{'kunci': 'Angsa|S', 'nama': 'Angsa · Karung per kg', 'lama': 14000, 'baru': 14200}, {'kunci': 'IR64 Apex|S', 'nama': 'IR64 Apex · Karung per kg', 'lama': 0, 'baru': 15000}]},
    {'id': 102, 'tanggal': '2026-09-10', 'jam': '10:00', 'n': 2, 'daftar': [{'kunci': 'Angsa|S', 'nama': 'Angsa · Karung per kg', 'lama': 14200, 'baru': 14500}, {'kunci': 'Angsa|K5', 'nama': 'Angsa · Kemasan 5 kg', 'lama': 70000, 'baru': 73000}]},
    {'id': 103, 'tanggal': '2026-09-15', 'jam': '10:00', 'n': 1, 'daftar': [{'kunci': 'Angsa|K5', 'nama': 'Angsa · Kemasan 5 kg', 'lama': 73000, 'baru': 72000}]},
    {'id': 104, 'tanggal': '2026-09-18', 'jam': '08:00', 'n': 1, 'daftar': [{'kunci': 'IR64 Apex|S', 'nama': 'IR64 Apex · Karung per kg', 'lama': 15000, 'baru': 15200}]}]
KOTAK['aturanToko'] = [{'id': 'hargaDraf', 'tanggal': '2026-09-19', 'jam': '09:00', 'draf': {'Angsa|S': 14800}},
                       {'id': 'identitas', 'tanggal': '2026-09-19', 'jam': '09:00', 'versi': 1, 'riwayat': [], 'nama': 'Toko Contoh', 'alamat': 'Jl. Contoh 1', 'telepon': '', 'npwp': '', 'nib': '', 'slogan': '', 'gaya': 'kiri'}]
KOTAK['dokumenCetak'] = [{'id': 'dc-1', 'nomor': 4, 'jenis': 'harian', 'judul': 'Rekap harian', 'periode': '', 'cara': 'cetak', 'kopVersi': 1, 'draf': False, 'tanggal': '2026-09-18', 'jam': '20:00'}]

SKENARIO = r"""
var gagal = [], lulus = 0; var J = JSON.stringify;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 600) : '')); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var KINI = new Date(Date.now()); var W = { tanggal: '2026-09-19', jam: '10:00', kini: '2026-09-19T03:00:00.000Z', idUnik: (function () { var n = 7000; return function () { n += 1; return n; }; })() };
var nm = function (D) { return D.baris.map(function (b) { return (b.kelas === 'kel' ? '#' : '') + b.nama + (b.teks ? '=' + b.teks : '') + (b.teksSaldo ? '|' + b.teksSaldo : ''); }); };
try {
  // ==================== D1 · DAFTAR HARGA ====================
  var DH = dokumenKecil('harga', null, '', KINI);
  ok('daftar harga: katalog yang DIPAKAI kasir (draf Angsa 14.800 belum terbit TIDAK ikut), per merek (urutan katalog: kemasan lalu per kg), satuan bahasa pembeli',
     J(nm(DH)) === J(['#Angsa', 'kemasan 5 kg=Rp72.000', 'per kg=Rp14.500', '#IR64 Apex', 'per kg=Rp15.200']) && DH.judul === 'Daftar Harga' && !DH.tolak, J(nm(DH)) + ' ' + DH.tolak);
  ok('daftar harga: jumlah draf yang belum ikut disebut; kop ringkas (setelan dokumen "harga")', /1 perubahan yang masih draf belum ikut/.test(DH.identitas) && DH.ragam === 'ringkas' && DH.kop.ragam === 'ringkas' && pakaiKop().pakai.harga === 'ringkas', DH.identitas);
  ok('daftar harga: pilihan kelompok = semua · per kg · kemasan (literan kosong tidak ditawarkan), angkanya JUMLAH harga (teksN), bukan rupiah',
     J(DH.pilihan.map(function (p) { return p.id + ':' + p.teksN + ':' + p.n; })) === J(['semua:3 harga:null', 'kg:2 harga:null', 'kemasan:1 harga:null']), J(DH.pilihan));
  var DK = dokumenKecil('harga', 'kemasan', '', KINI);
  ok('daftar harga kelompok kemasan: hanya kemasan, sub menyebut kelompoknya', J(nm(DK)) === J(['#Angsa', 'kemasan 5 kg=Rp72.000']) && /kemasan & karung utuh · 1 harga/.test(DK.sub), J(nm(DK)) + ' ' + DK.sub);
  // ==================== D1 · HARGA YANG NAIK ====================
  var N30 = dokumenKecil('naik', null, '', KINI);
  ok('harga naik 30 hari (bawaan): Angsa/kg 14.000 → 14.500 (+500, naik terakhir 10 Sep) · Angsa 5 kg 70.000 → 72.000 (+2.000; turun sebagian 15 Sep tidak menghapus naiknya) · IR64 Apex baru diberi harga 15.000 lalu 15.200 (+200)',
     J(nm(N30)) === J(['#Angsa', 'kemasan 5 kg · naik 10 Sep 2026=Rp70.000 → Rp72.000|+Rp2.000', 'per kg · naik 10 Sep 2026=Rp14.000 → Rp14.500|+Rp500', '#IR64 Apex', 'per kg · naik 18 Sep 2026=Rp15.000 → Rp15.200|+Rp200']) && N30.adaSaldo && N30.saldoPolos && !N30.tolak, J(nm(N30)) + ' ' + N30.tolak);
  ok('harga naik: kalimat jujur — riwayat tercatat sejak 25 Agu (periode 30 hari mulai 21 Agu), draf tidak ikut', /Riwayat harga tercatat sejak 25 Agu/.test(N30.identitas) && /Draf belum ikut/.test(N30.identitas) && /sejak 21 Agu/.test(N30.sub), N30.identitas + ' | ' + N30.sub);
  var N7 = dokumenKecil('naik', 'h7', '', KINI);
  ok('harga naik 7 hari (sejak 13 Sep): hanya IR64 Apex 15.000 → 15.200; Angsa 5 kg TURUN (73.000 → 72.000) dihitung, tidak dicantumkan; tanpa kalimat riwayat',
     J(nm(N7)) === J(['#IR64 Apex', 'per kg · naik 18 Sep 2026=Rp15.000 → Rp15.200|+Rp200']) && /1 harga turun/.test(N7.identitas) && !/Riwayat harga tercatat/.test(N7.identitas), J(nm(N7)) + ' ' + N7.identitas);
  ok('harga naik: pilihan periode = 30 · 7 · 90 hari · sejak awal tahun dengan jumlah yang naik (teksN)', J(N30.pilihan.map(function (p) { return p.id + ':' + p.teksN; })) === J(['h30:3 naik', 'h7:1 naik', 'h90:3 naik', 'tahun:3 naik']), J(N30.pilihan));
  var TX = teksDokumen(N30, 12, '2026-09-19');
  ok('harga naik WA: "(+Rp500)" — bukan "(saldo …)" seperti kartu piutang; kop & nomor ikut', /\(\+Rp500\)/.test(TX) && !/saldo/.test(TX) && /No\. 12/.test(TX) && /TOKO CONTOH/.test(TX), TX);
  var HN = hargaNaik('2026-09-01', KINI);
  ok('hargaNaik langsung: sejak 1 Sep — Angsa/kg 14.200 → 14.500 · Angsa 5 kg 70.000 → 72.000 · IR64 Apex 15.000 → 15.200; tidak ada yang "baru"/"tetap"',
     J(HN.naik.map(function (x) { return x.k + ':' + x.awal + '>' + x.n; })) === J(['Angsa|K5:70000>72000', 'Angsa|S:14200>14500', 'IR64 Apex|S:15000>15200']) && HN.nBaru === 0 && HN.nTetap === 0 && HN.pertama === '2026-08-25' && !HN.sebelumRiwayat, J(HN));
  pasok('hargaTerbit', KOTAK.hargaTerbit.concat([{ id: 105, tanggal: '2026-09-19', jam: '09:30', n: 1, daftar: [{ kunci: 'Angsa|K5', nama: 'Angsa · Kemasan 5 kg', lama: 72000, baru: 72000 }] }]));
  var HT = hargaNaik('2026-09-19', KINI);
  ok('harga naik: terbit hari ini dengan harga sama (72.000 → 72.000) dihitung "kembali ke harga semula", tidak dicantumkan', HT.nTetap === 1 && HT.naik.length === 0 && HT.nTurun === 0, J(HT));
  pasok('hargaTerbit', []);
  var N0 = dokumenKecil('naik', null, '', KINI);
  ok('harga naik tanpa riwayat terbit sama sekali: DITOLAK dengan sebabnya (bukan kertas kosong yang seolah "tidak ada yang naik")', /Belum ada riwayat harga/.test(N0.tolak), N0.tolak);
  pasok('hargaTerbit', KOTAK.hargaTerbit);
  pasok('katalogHargaKarung', []); pasok('katalogHargaKemasan', []);
  ok('daftar harga tanpa satu pun harga terbit: DITOLAK dengan arahan ke Katalog', /Belum ada harga yang terbit/.test(dokumenKecil('harga', null, '', KINI).tolak), dokumenKecil('harga', null, '', KINI).tolak);
  pasok('katalogHargaKarung', KOTAK.katalogHargaKarung); pasok('katalogHargaKemasan', KOTAK.katalogHargaKemasan);
  // ==================== D1/D2 · PAKET BANK: nomor dihitung dulu ====================
  var PK = susunPaketCetakan([{ jenis: 'labarugi', judul: 'Laporan Laba-Rugi', periode: 'Jul – Sep 26' }, { jenis: 'neraca', judul: 'Laporan Neraca', periode: 'Sep 2026' }, { jenis: 'omzet', judul: 'Rekap Omzet Bulanan', periode: '12 bulan' }], W);
  var C1 = susunCetakan({ jenis: 'labarugi', judul: 'Laporan Laba-Rugi', periode: 'Jul – Sep 26' }, 'pdf', W);
  ok('paket bank: nomor urut dari nomor berikut (cetakan terakhir No. 4 → 5, 6, 7), satu dokumenCetak per kertas, bentuk = susunCetakan (cara pdf)',
     PK.nomor === 5 && PK.nomorAkhir === 7 && J(PK.dokumen.map(function (d) { return d.data.nomor; })) === J([5, 6, 7]) && PK.dokumen.every(function (d) { return d.koleksi === 'dokumenCetak' && d.data.cara === 'pdf' && J(Object.keys(d.data)) === J(Object.keys(C1.dokumen[0].data)); })
     && PK.dokumen[2].data.jenis === 'omzet' && new Set(PK.dokumen.map(function (d) { return d.data.id; })).size === 3, J(PK));
  ok('paket bank kosong ditolak', !!susunPaketCetakan([], W).tolak);
  // ==================== D3 · SISA SIMPANAN SISTEM LAMA ====================
  var ISI = { miqbal_penjualan_v1: '\u0001LZ' + new Array(3001).join('x'), miqbal_antrean_tunda_v1: '[{"koleksi":"penjualan"},{"koleksi":"retur"}]', kasir_antrean_v1: '[]', kasir_gagal_v1: 'rusak{',
    miqbal_baru_antre_v1: '[1,2,3]', kasir_auth_v1: '{"u":1}', kasir_ringkasan_v1: '{}', miqbal_titik_kas_v1: '{}', miqbal_perangkat_v1: 'p-1', miqbal_jenis_beras_v1: '{}', darurat_antrean_v1: '[1]' };
  var L1 = ssSimpananLama(ISI, false);
  ok('sisa sistem lama: hanya kunci dari daftar beku — kunci /baru/, titik kas, perangkat, jenis beras & kasir darurat TIDAK terbaca walau ada',
     J(L1.ada.map(function (x) { return x.kunci; }).sort()) === J(['kasir_antrean_v1', 'kasir_gagal_v1', 'miqbal_antrean_tunda_v1', 'miqbal_penjualan_v1']), J(L1.ada));
  ok('antrean lama yang masih berisi (2 catatan) & yang tidak terbaca (dianggap berisi) DIJAGA sebelum salinan diunduh; antrean kosong & cache ikut dibersihkan',
     J(L1.dibersihkan.slice().sort()) === J(['kasir_antrean_v1', 'miqbal_penjualan_v1']) && L1.nCatatan === 3 && L1.dijaga.length === 2 && L1.kbBersih > 5 && L1.kb > L1.kbBersih, J([L1.dibersihkan, L1.nCatatan, L1.kb, L1.kbBersih]));
  var L2 = ssSimpananLama(ISI, true);
  ok('sesudah salinan diunduh: semua sisa sistem lama boleh dibersihkan (tetap hanya kunci daftar beku)', J(L2.dibersihkan.slice().sort()) === J(['kasir_antrean_v1', 'kasir_gagal_v1', 'miqbal_antrean_tunda_v1', 'miqbal_penjualan_v1']) && L2.dijaga.length === 0, J(L2.dibersihkan));
  ok('tanpa sisa: kalimatnya bilang tidak ada', ssSimpananLama({}, false).ada.length === 0 && /Tidak ada sisa/.test(ssSimpananLama({}, false).teks));
  var ISIP = Object.assign({}, ISI, { miqbal_pin_owner_v1: '{"garam":"g1","acak":"ab12"}', miqbal_pin_percobaan_v1: '{"salah":2}', miqbal_owner_unlock: '1' });
  var SP = ssSalinanLama(ISIP); var LP2 = ssSimpananLama(ISIP, true);
  ok('berkas "unduh salinannya": salinan PIN owner, hitungan PIN salah & penanda gembok TIDAK ikut berkas (tetap ikut dibersihkan); antrean & cache lama ikut apa adanya; kunci /baru/ & kasir darurat tidak',
     J(Object.keys(SP.isi).sort()) === J(['kasir_antrean_v1', 'kasir_gagal_v1', 'miqbal_antrean_tunda_v1', 'miqbal_penjualan_v1']) && SP.n === 4 && J(SP.dibuang.slice().sort()) === J(['miqbal_owner_unlock', 'miqbal_pin_owner_v1', 'miqbal_pin_percobaan_v1'])
     && SP.isi.miqbal_antrean_tunda_v1 === ISI.miqbal_antrean_tunda_v1 && ['miqbal_owner_unlock', 'miqbal_pin_owner_v1', 'miqbal_pin_percobaan_v1'].every(function (k) { return LP2.dibersihkan.indexOf(k) >= 0; }), J([SP, LP2.dibersihkan]));
  // ==================== tinjauan 7 Okt · tombol yang membuka layar lain ====================
  var STAF = { jenis: 'aktif', peran: 'ben', nama: 'Staf', uid: 'u1' };
  ok('kartu piutang berkop: staf (Laporan bukan haknya) tidak diberi tombol; owner, akun yang belum bisa bekerja & mode cadangan tidak disaring (= gerbang pindah() app.js)',
     bolehBukaLayar(STAF, 'laporan') === false && bolehBukaLayar(STAF, 'pelanggan') === true && bolehBukaLayar({ jenis: 'owner', peran: 'owner' }, 'laporan') === true
     && bolehBukaLayar(null, 'laporan') === true && bolehBukaLayar({ jenis: 'belum', uid: 'u2' }, 'laporan') === true, J([bolehBukaLayar(STAF, 'laporan'), bolehBukaLayar(STAF, 'pelanggan')]));
  var CD = ssCadangan(KINI, { lsKb: 4300, lamaKb: 3900 }); var CD0 = ssCadangan(KINI, { lsKb: 300, lamaKb: 0 });
  ok('kuota: kalimatnya menyebut sisa sistem lama yang TIDAK bertambah lagi (bukan ramalan "hari lagi penuh"); peringatan menunjuk tombol bersihkan, bukan "Setelan sistem lama"',
     /3\.900 KB di antaranya sisa sistem lama/.test(CD.kuota.ket) && !/hari lagi penuh/.test(CD.kuota.ket) && /bersihkan sisa sistem lama dengan tombol di bawah/.test(CD.kuota.awasTeks) && !/Setelan sistem lama/.test(CD.kuota.awasTeks) && /tidak ada lagi sisa sistem lama/.test(CD0.kuota.ket), J([CD.kuota.ket, CD.kuota.awasTeks, CD0.kuota.ket]));
  var CDK = ssCadangan(KINI, { lsKb: 4300, lamaKb: 0, lamaN: 0 });
  ok('kuota di atas ambang TANPA sisa lama: peringatan tidak menunjuk tombol bersihkan yang tidak ada (kartunya "tidak ada sisa"), menyebut simpanan sistem baru & kasir darurat sendiri',
     CDK.kuota.awas && !/tombol di bawah/.test(CDK.kuota.awasTeks) && /sisa sistem lama sudah tidak ada/.test(CDK.kuota.awasTeks) && /tidak ada lagi sisa sistem lama/.test(CDK.kuota.ket), J([CDK.kuota.awasTeks, CDK.kuota.ket]));
  var CDS = ssCadangan(KINI, { lsKb: 4300, lamaKb: 0.2, lamaN: 1 }); var CDN = ssCadangan(KINI, { lsKb: 4300, lamaKb: null, lamaN: null });
  ok('kuota: sisa lama < 0,5 KB (1 simpanan) tetap disebut ADA ("kurang dari 1 KB"), bukan "tidak ada lagi"; belum/tidak terbaca = tidak mengaku apa pun',
     /kurang dari 1 KB di antaranya sisa sistem lama/.test(CDS.kuota.ket) && /tombol di bawah/.test(CDS.kuota.awasTeks) && CDN.kuota.ket === '' && /belum terbaca/.test(CDN.kuota.awasTeks) && !/tombol di bawah/.test(CDN.kuota.awasTeks), J([CDS.kuota.ket, CDN.kuota.ket, CDN.kuota.awasTeks]));
} catch (e) { gagal.push('JATUH: ' + (e && (e.stack || e.message) || e)); }
print(J({ lulus: lulus, gagal: gagal }));
"""


def baca(ganti=None):
    t = {}
    for p in sorted(glob.glob(os.path.join(AKAR, 'baru/js/**/*.js'), recursive=True)) + [os.path.join(AKAR, 'baru/index.html'), os.path.join(AKAR, DARURAT)]:
        t[os.path.relpath(p, AKAR)] = open(p, encoding='utf-8').read()
    for b in (PROS, RULES, RULES3):   # newline='' → isi persis berkasnya (sidik dihitung dari sini)
        with open(os.path.join(AKAR, b), encoding='utf-8', newline='') as f: t[b] = f.read()
    for b, pasangan in (ganti or {}).items():
        for lama, baru in pasangan:
            assert t[b].count(lama) == 1, 'kontrol basi: ' + b + ' · ' + lama[:80] + ' (' + str(t[b].count(lama)) + '×)'
            t[b] = t[b].replace(lama, baru, 1)
    return t


def jalan_jsc(t):
    js = '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(t[m]) for m in MODUL])
    isi = UL.JAM_TETAP + js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(isi); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    baris = (r.stdout or '').strip().split('\n')
    if r.returncode != 0 or not baris[-1].startswith('{'): return 0, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(baris[-1]); return h['lulus'], h['gagal']


def kunci_lama(t):
    m = re.search(r'export const SS_KUNCI_LAMA = \[(.*?)\];', t[SL], re.S)
    return re.findall(r"'([^']+)'", m.group(1)) if m else []


def kunci_baru(t):
    """Kunci simpanan yang dipakai /baru/: literal 'miqbal_…' di baru/js (kecuali daftar beku sistem lama itu sendiri) & script sebaris index.html."""
    out = set()
    for b, isi in t.items():
        if not (b.startswith('baru/js/') or b == 'baru/index.html'): continue
        if b == SL: isi = re.sub(r'export const SS_KUNCI_LAMA(?:_ANTREAN|_TAK_DIUNDUH)? = \[.*?\];', '', isi, flags=re.S)
        isi = re.sub(r'^\s*//.*$', '', isi, flags=re.M)
        out |= set(re.findall(r"""['"`](miqbal_[A-Za-z0-9_]+)['"`]""", isi))
    return out


def kunci_darurat(t):
    return set(re.findall(r"""['"`]((?:miqbal|kasir|darurat)_[A-Za-z0-9_]+)['"`]""", t[DARURAT])) - {'kasir_darurat_nominal'}


def kunci_tag():
    """Kunci simpanan sistem lama dari tag git sistem-lama-terakhir (index.html & kasir.html) — None kalau tag tidak ada (CI: checkout dangkal)."""
    out = set()
    for b in ('index.html', 'kasir.html'):
        r = subprocess.run(['git', '-C', AKAR, 'show', 'sistem-lama-terakhir:' + b], capture_output=True, text=True)
        if r.returncode != 0: return None
        out |= set(re.findall(r"""['"`]((?:miqbal|kasir)_[A-Za-z0-9_]+)['"`]""", r.stdout))
    return out - {'kasir_darurat_nominal'}


def potong(teks, pola):
    m = re.search(pola, teks, re.S | re.M); return m.group(0) if m else ''


def periksa_statis(t):
    out = []; ok = lambda n, c, k='': out.append(('statis · ' + n, bool(c), k))
    # ---- D1 jalan pintas & gambar
    lap = t[LAP]
    ok('laporan.js: pilihan dokumen kecil yang bukan rupiah digambar teksN (jumlah harga / jumlah naik), sisanya tetap rupiah', "${p.teksN !== undefined ? p.teksN : RP(p.n)}" in lap)
    ok('laporan.js: buka(dokumen, { jenis, pilih }) memilih nama/periode yang dibawa (kartu piutang dari Pelanggan)', "if (t && t.jenis && t.pilih && keluarga === 'dokumen') set({ pilihK: Object.assign({}, st().pilihK, { [t.jenis]: t.pilih })" in lap)
    ok('harga.js: lembar WA punya jalan ke kertas berkop Daftar harga & Harga yang naik (Laporan › Dokumen)', "opsi.keTujuan({ ke: 'laporan', keluarga: 'dokumen', jenis: jenis === 'naik' ? 'naik' : 'harga' })" in t[HARGA]
       and 'data-aksi="hgKertas" data-jenis="harga"' in t[HARGA] and 'data-aksi="hgKertas" data-jenis="naik"' in t[HARGA])
    ok('pelanggan.js: lembar bon → Kartu piutang dengan nama itu terpilih; app.js meneruskan keTujuan ke Pelanggan',
       "opsi.keTujuan({ ke: 'laporan', keluarga: 'dokumen', jenis: 'piutang', pilih: kunci })" in t[PEL] and 'data-aksi="kartuPiutang" data-kunci="${O.kunci}"' in t[PEL]
       and re.search(r"const pelanggan = pasangLayarPelanggan\([^;]*keTujuan: \(t\) => keTujuan\(t\)", t[APP], re.S))
    ok("laporan-logika.js: JENIS_KECIL memuat 'harga' & 'naik'; DOKUMEN_KOP memuat 'harga' (ringkas)", "['harga', 'Daftar harga'," in t[LL] and "['naik', 'Harga yang naik'," in t[LL] and "['harga', 'Daftar harga & harga yang naik', 'ringkas']" in t[LL])
    # ---- D3 daftar kunci sistem lama
    KL = kunci_lama(t); KB = kunci_baru(t); KD = kunci_darurat(t)
    ok('daftar kunci sistem lama terbaca (' + str(len(KL)) + ' kunci), tanpa kembar', len(KL) >= 40 and len(KL) == len(set(KL)), KL[:5])
    ok('daftar kunci sistem lama TIDAK memuat kunci yang dipakai /baru/ (nomor & nama perangkat, titik kas, jenis beras, miqbal_baru_* …)', not (set(KL) & KB), sorted(set(KL) & KB))
    ok('daftar kunci sistem lama TIDAK memuat kunci kasir darurat (akun, operator, katalog HP kasir, antrean darurat …)', not (set(KL) & KD), sorted(set(KL) & KD))
    tag = kunci_tag()
    if tag is None and WAJIB_TAG:
        ok('daftar kunci = kunci sistem lama di tag sistem-lama-terakhir — tag WAJIB ada (--wajib-tag; CI mengambilnya di langkah sebelumnya)', False, 'tag sistem-lama-terakhir tidak ada di checkout ini')
    elif tag is None:
        ok('daftar kunci = kunci sistem lama di tag sistem-lama-terakhir dikurangi /baru/ & kasir darurat — DILEWATI (tag tidak ada di checkout ini; CI memakai --wajib-tag)', True)
    else:
        harap = tag - KB - KD
        ok('daftar kunci = kunci sistem lama di tag sistem-lama-terakhir (index.html & kasir.html) dikurangi /baru/ & kasir darurat (' + str(len(harap)) + ')', set(KL) == harap,
           {'kurang': sorted(harap - set(KL)), 'lebih': sorted(set(KL) - harap)})
    mn = t[MENU]
    ok('menu.js: layar hanya membaca kunci dari daftar beku (bacaLama → S.SS_KUNCI_LAMA)', "const bacaLama = () => { const o = {}; S.SS_KUNCI_LAMA.forEach((k) => { try { o[k] = localStorage.getItem(k); }" in mn)
    bersih = potong(mn, r"^    lamaBersih: \(\) => \{.*?ukurSimpanan\(\); \},$")
    i_yakin = bersih.find("if (st().yakinBuang !== 'lama') return set("); i_hapus = bersih.find('localStorage.removeItem(')
    ok('menu.js: BERSIHKAN = dua ketukan; yang dihapus hanya L.dibersihkan dari S.ssSimpananLama(bacaLama(), …)',
       bool(bersih) and 0 <= i_yakin < i_hapus and 'const L = S.ssSimpananLama(bacaLama(), st().lamaDiunduh);' in bersih and 'L.dibersihkan.forEach((k) => { try { localStorage.removeItem(k);' in bersih
       and bersih.count('localStorage.removeItem(') == 1, bersih[:200])
    unduh = potong(mn, r"^    lamaUnduh: \(\) => \{.*?(?=^    lamaTersimpan:)"); simpan = potong(mn, r"^    lamaTersimpan: \(\) => \{.*?(?=^    lamaBersih:)")
    ok('menu.js: unduhan TIDAK memasang penanda lamaDiunduh (a.click() tidak memberi tahu berkasnya tersimpan); tombol "berkasnya sudah tersimpan" yang memasangnya, dan hanya sesudah ada unduhan',
       bool(unduh) and 'lamaDiunduh: true' not in unduh and "lamaBerkas: nama" in unduh and bool(simpan) and "if (!st().lamaBerkas) return set(" in simpan and "set({ lamaDiunduh: true," in simpan
       and mn.count('lamaDiunduh: true') == 1 and 'data-aksi="lamaUnduh"' in mn and 'data-aksi="lamaBersih"' in mn
       and '${s.lamaBerkas && !s.lamaDiunduh && LM.dijaga.length ? h`<div class="pita-info" data-k="lama-periksa">' in mn and 'data-aksi="lamaTersimpan"' in mn, unduh[:200])
    ok('menu.js: berkas unduhan = S.ssSalinanLama (tanpa salinan PIN owner), bukan isi mentah', 'const B = S.ssSalinanLama(o);' in unduh and 'simpananSistemLama: B.isi' in unduh)
    gambar = re.findall(r'^  function gambar\w*\(.*?(?=^  function |^  return \{)', mn, re.S | re.M)
    baca_gambar = [g.split('(')[0].split()[-1] for g in gambar if re.search(r'bacaLama\(|hitungLama\(|localStorage\.|ssSimpananLama\(', g)]
    ok('menu.js: sisa lama dihitung saat lembar dibuka (ukurSimpanan → hitungLama → lamaInfo) — TIDAK ada fungsi gambar* yang membaca localStorage / menghitung sisa lama',
       len(gambar) >= 5 and not baca_gambar and 'beda({ lsKb: ls, autoTanggal: auto, lamaInfo: hitungLama() });' in mn and '${(() => { const LM = s.lamaInfo;' in mn, baca_gambar)
    pel = t[PEL]
    ok('pelanggan.js: tombol "Kartu piutang berkop" hanya untuk akun yang boleh membuka Laporan (bolehBukaLayar), aksinya ikut menjaga',
       "${opsi.keTujuan && bolehBukaLayar(opsi.akun ? opsi.akun() : null, 'laporan') ? h`<div class=\"tombol-baris\" data-k=\"kartu-piutang\">" in pel
       and "kartuPiutang: ({ kunci }) => { if (!bolehBukaLayar(opsi.akun ? opsi.akun() : null, 'laporan')) return set(" in pel
       and re.search(r"import \{[^}]*\bbolehBukaLayar\b[^}]*\} from '\./akses-layar\.js';", pel))
    # ---- D3 kalimat layar "lewat sistem lama"
    LARANG = [r'lewat sistem lama', r'bereskan di sistem lama', r'tetap di sistem lama', r'Setelan sistem lama', r'bon pemasok \(sistem lama\)', r'gembok sistem lama',
              r'karcis darurat belum dirinci[^<]{0,12}\(sistem lama\)', r'kasir sistem lama', r'yang dicatat di sistem lama', r'sistem lama & baru', r'minta Claude',
              r'docs/prosedur', r'prosedur-pulih-darurat\.md', r'repo toko', r'tidak dibaca siapa pun', r'tidak dibaca sistem mana pun',
              r'Sistem baru belum punya tombol']   # UK-14: Riwayat & batal sudah bisa membatalkan uang keluar & bayar bon
    temu = []
    for b in (UANG, HARGA, PEL, PLL, MENU, AKP, SL, LAP):   # PLL: kalimat pratinjau Bersihkan ciri disusun di pelanggan-logika sejak PBP-8 tinjauan 9 Des
        isi = re.sub(r'^\s*//.*$', '', t[b], flags=re.M)
        for pola in LARANG:
            for m in re.finditer(pola, isi): temu.append(b.split('/')[-1] + ':' + str(isi[:m.start()].count('\n') + 1) + ' «' + m.group(0) + '»')
    ok('kalimat layar tidak lagi menyuruh lewat sistem lama / minta Claude / menyebut jalur berkas repo / "tidak dibaca siapa pun" (uang, harga, pelanggan, pelanggan-logika, menu, akses-kasir-logika, sistem-logika, laporan)', not temu, temu)
    # UK-14 (perburuan bug 2 Des): lewat 90 detik → tunjuk jalan batal yang ada (Menu › Toko ini › Riwayat & batal › Uang), bukan "belum punya tombol"
    ok('uang.js & harga.js: sesudah 90 detik kabar menunjuk Menu › Toko ini › Riwayat & batal › Uang (bayar bon: biaya admin ikut dibatalkan)',
       "'Sudah lewat 90 detik — catatannya tetap. Kalau salah catat, batalkan lewat Menu › Toko ini › Riwayat & batal › Uang (pilih harinya)'" in t[UANG]
       and "'Sudah lewat 90 detik — pembayaran tadi tetap tercatat. Kalau salah, batalkan lewat Menu › Toko ini › Riwayat & batal › Uang (pilih harinya); biaya admin banknya, bila ada, baris tersendiri — batalkan juga'" in t[HARGA])
    return out


def periksa_prosedur(t):
    """docs/prosedur-pulih-darurat.md — yang bisa basi tanpa ada yang berbunyi (sanggahan audit akhir P1, 8 Okt 2026)."""
    out = []; ok = lambda n, c, k='': out.append(('prosedur · ' + n, bool(c), k))
    p = t[PROS]; r7 = t[RULES].encode('utf-8'); r3 = t[RULES3].encode('utf-8')
    s7 = hashlib.sha256(r7).hexdigest(); s3 = hashlib.sha256(r3).hexdigest()
    m7 = re.findall(r'berawalan `([0-9a-f]{8})`, ([\d.]+) byte', p)
    ok('langkah 3: sidik firestore.rules yang ditulis (awalan SHA-256 & ukuran byte) = berkas repo — rules berubah → prosedur ikut diperbarui',
       len(m7) == 1 and m7[0][0] == s7[:8] and int(m7[0][1].replace('.', '')) == len(r7), {'prosedur': m7, 'berkas': [s7[:8], len(r7)]})
    m3 = re.findall(r'SHA-256 berawalan `([0-9a-f]{8})`', p)
    ok('langkah 1: sidik firestore.rules.v3 (aturan darurat) = berkas repo', len(m3) == 1 and m3[0] == s3[:8], {'prosedur': m3, 'berkas': s3[:8]})
    b2 = (t[RULES].split('\n') + ['', ''])[1]; v = re.search(r'ATURAN FIRESTORE v\d+ FINAL', b2); sebut = re.findall(r'ATURAN FIRESTORE v\d+ FINAL', p)
    ok('baris 2 yang dikutip prosedur (langkah 3, 4 & Buntu Januari 2028) = baris 2 firestore.rules', v and len(sebut) >= 4 and set(sebut) == {v.group(0)},
       {'baris2': b2[:80], 'prosedur': sorted(set(sebut)), 'n': len(sebut)})
    sisa = p.replace('yang masih menulis "Menu › Sistem › Perangkat …" menunjuk tempat yang sama', '')
    ok('tidak ada jalur "Menu › Sistem …" selain kalimat penjelasnya (laci sekarang Menu › Toko ini)', 'Menu › Sistem' not in sisa,
       [x.strip()[:140] for x in sisa.split('\n') if 'Menu › Sistem' in x])
    l4 = potong(p, r'^4\. \*\*Periksa aturan yang berlaku.*?(?=^5\. \*\*)')
    ok('langkah 4: kasus Playground dari docs/uji-rules-v7.md — tanpa uji-rules-v6 / "17 kasus"', bool(l4) and 'uji-rules-v7.md' in l4 and 'uji-rules-v6' not in l4 and '17 kasus' not in l4,
       re.findall(r'uji-rules-v\d[^\s`]*|17 kasus', l4))
    i_x = l4.find('baris 2 BUKAN `ATURAN FIRESTORE'); i_v7 = l4.find('Baris 2 = `ATURAN FIRESTORE'); i_stop = l4.find('berhenti menempel')
    ok('langkah 4 (sanggahan 8 Okt, sedang): baris 2 BUKAN v7 → JANGAN berhenti, salin ulang firestore.rules (bukan .v3) sampai v7 terbit; "berhenti menempel" hanya sesudah baris 2 = v7',
       0 <= i_x < i_v7 < i_stop and l4.count('berhenti menempel') == 1
       and re.search(r'baris 2 BUKAN `ATURAN FIRESTORE v\d+ FINAL`.*?JANGAN berhenti.*?`git show origin/main:firestore\.rules \| LANG=en_US\.UTF-8 pbcopy`.*?ulangi sampai baris 2', l4[i_x:i_v7], re.S),
       {'BUKAN v7': i_x, 'baris 2 = v7': i_v7, 'berhenti menempel': i_stop})
    lama = re.findall(r'"arsip habis"', p); pita = re.findall(r'"Tahun \d{4} terkunci dan arsipnya habis"', p)
    ok('kutipan pita arsip = teks pita di layar ("Tahun <tahun> terkunci dan arsipnya habis"), bukan "arsip habis"',
       not lama and len(pita) >= 2 and "'Tahun ' + tahun + ' terkunci dan arsipnya habis. '" in t[TBL], {'lama': lama, 'pita': pita})
    js = '\n'.join(re.sub(r'^\s*//.*$', '', isi, flags=re.M) for b, isi in t.items() if b.startswith('baru/js/')).lower()
    tdk_dok = [x for x in LABEL_PROSEDUR if x.lower() not in p.lower()]; tdk_layar = [x for x in LABEL_PROSEDUR if x.lower() not in js]
    ok('nama laci / tab / tombol / butir / pil yang disebut prosedur ada di layar /baru/ (' + str(len(LABEL_PROSEDUR)) + ')', not tdk_dok and not tdk_layar,
       {'tidak di prosedur': tdk_dok, 'tidak di layar': tdk_layar})
    return out


def semua(ganti=None, bagian=('statis', 'jsc', 'prosedur')):
    t = baca(ganti); out = []
    if 'statis' in bagian: out += periksa_statis(t)
    if 'prosedur' in bagian: out += periksa_prosedur(t)
    if 'jsc' in bagian:
        l, g = jalan_jsc(t); out += [('jsc · ' + x, False, '') for x in g] + [('__jsc', not g, l)]
    return out


KONTROL = [
    ('daftar harga memakai harga draf', {LL: [("const semua = S.baris.filter((b) => b.lamaN > 0).map((b) => ({ k: b.k, merk: b.merk, satuan: lpSatuanPembeli(b.st), kelompok: lpKelompokHarga(b.st), n: b.lamaN, draf: b.adaDraf }));",
                                            "const semua = S.baris.filter((b) => b.n > 0).map((b) => ({ k: b.k, merk: b.merk, satuan: lpSatuanPembeli(b.st), kelompok: lpKelompokHarga(b.st), n: b.n, draf: b.adaDraf }));")]}, ('jsc',)),
    ('harga naik: harga sebelum diambil dari terbit TERAKHIR (bukan pertama) di periode', {LL: [("const baru0 = !(E[0].lama > 0); const awal = baru0 ? E[0].baru : E[0].lama;", "const baru0 = !(E[E.length - 1].lama > 0); const awal = baru0 ? E[E.length - 1].baru : E[E.length - 1].lama;")]}, ('jsc',)),
    ('harga naik: yang turun ikut dicantumkan', {LL: [("    if (b.n > awal) { const nk", "    if (b.n !== awal) { const nk")]}, ('jsc',)),
    ('harga naik: barang yang baru diberi harga lalu dinaikkan dibuang (dianggap "baru")', {LL: [("const awal = baru0 ? E[0].baru : E[0].lama;", "const awal = baru0 ? 0 : E[0].lama;")]}, ('jsc',)),
    ('harga naik: periode tidak menyaring tanggal (semua riwayat ikut)', {LL: [("T.forEach((t) => { if (String(t.tanggal || '') < sejak) return;", "T.forEach((t) => {")]}, ('jsc',)),
    ('harga naik: tanpa riwayat tidak ditolak (kertas kosong seolah "tidak ada yang naik")', {LL: [("saldoPolos = true; if (!X.pertama) tolak =", "saldoPolos = true; if (false) tolak =")]}, ('jsc',)),
    ('harga naik: kalimat riwayat yang mulai di dalam periode hilang', {LL: [("(X.sebelumRiwayat ? ' Riwayat harga tercatat sejak '", "(false ? ' Riwayat harga tercatat sejak '")]}, ('jsc',)),
    ('harga naik WA kembali menyebut "saldo"', {LL: [("(D.saldoPolos ? '  (' + b.teksSaldo + ')' : '  (saldo ' + b.teksSaldo + ')')", "'  (saldo ' + b.teksSaldo + ')'")]}, ('jsc',)),
    ('daftar harga: jumlah draf yang belum ikut tidak disebut', {LL: [("(H.nDraf ? '; ' + H.nDraf + ' perubahan yang masih draf belum ikut' : '')", "''")]}, ('jsc',)),
    ('paket bank: semua kertas memakai nomor yang sama', {LL: [("r.dokumen[0].data.nomor = awal + i;", "r.dokumen[0].data.nomor = awal;")]}, ('jsc',)),
    ('sisa lama: antrean berisi ikut dibersihkan sebelum salinan diunduh', {SL: [("const dijaga = ada.filter((x) => x.antrean && x.n > 0 && !sudahUnduh);", "const dijaga = [];")]}, ('jsc',)),
    ('sisa lama: antrean yang tidak terbaca dianggap kosong', {SL: [("} catch (e) { n = s.trim() ? 1 : 0; } }", "} catch (e) { n = 0; } }")]}, ('jsc',)),
    ('sisa lama: kunci titik kas masuk daftar (titik kas /baru/ ikut terhapus)', {SL: [("'miqbal_tukar_setengah_v1', 'miqbal_tutup_hari_v1',", "'miqbal_tukar_setengah_v1', 'miqbal_titik_kas_v1', 'miqbal_tutup_hari_v1',")]}, ('statis', 'jsc')),
    ('sisa lama: kunci akun kasir darurat masuk daftar', {SL: [("'kasir_antrean_v1', 'kasir_bayar_bon_v1',", "'kasir_antrean_v1', 'kasir_auth_v1', 'kasir_bayar_bon_v1',")]}, ('statis', 'jsc')),
    ('sisa lama: satu kunci sistem lama hilang dari daftar (sisanya tidak pernah dibersihkan)', {SL: [("'miqbal_penjualan_v1', ", "")]}, ('statis', 'jsc')),
    ('kuota: kembali meramal "hari lagi penuh" padahal sistem lama sudah pensiun', {SL: [("ket: lsKb === null || adaLama === null ? '' : adaLama ?", "ket: lsKb === null || adaLama === null ? '' : true ? 'hari lagi penuh' : adaLama ?")]}, ('jsc',)),
    ('kuota: peringatan menunjuk tombol bersihkan walau tidak ada sisa lama (tombolnya tidak ada)', {SL: [("+ (adaLama ? 'bersihkan sisa sistem lama dengan tombol di bawah'", "+ (true ? 'bersihkan sisa sistem lama dengan tombol di bawah'")]}, ('jsc',)),
    ('kuota: ada/tidak ada sisa lama dari KB yang dibulatkan (sisa < 0,5 KB ditulis "tidak ada lagi")', {SL: [("const adaLama = L.lamaN !== undefined && L.lamaN !== null ? Number(L.lamaN) > 0 : L.lamaKb === undefined || L.lamaKb === null ? null : Number(L.lamaKb) > 0;",
                                                                                                     "const adaLama = L.lamaKb === undefined || L.lamaKb === null ? null : Math.round(Number(L.lamaKb)) > 0;")]}, ('jsc',)),
    ('berkas unduhan memuat salinan PIN owner', {SL: [("if (SS_KUNCI_LAMA_TAK_DIUNDUH.indexOf(k) >= 0) { dibuang.push(k); return; } ", "")]}, ('jsc',)),
    ('menu: berkas unduhan = isi mentah daftar beku (PIN ikut)', {MENU: [("simpananSistemLama: B.isi }", "simpananSistemLama: o }")]}, ('statis',)),
    ('menu: unduhan langsung memasang penanda "sudah diunduh" (sebelum owner menyatakan berkasnya tersimpan)', {MENU: [("set({ lamaBerkas: nama, yakinBuang: null,", "set({ lamaBerkas: nama, lamaDiunduh: true, yakinBuang: null,")]}, ('statis',)),
    ('menu: "berkasnya sudah tersimpan" boleh diketuk walau belum ada unduhan', {MENU: [("    lamaTersimpan: () => { if (!st().lamaBerkas) return set({ kabar: 'Unduh salinannya dulu', kabarAwas: true });\n", "    lamaTersimpan: () => {\n")]}, ('statis',)),
    ('menu: gambar kembali menghitung sisa lama (50× getItem tiap Menu digambar)', {MENU: [("${(() => { const LM = s.lamaInfo;", "${(() => { const LM = S.ssSimpananLama(bacaLama(), s.lamaDiunduh);")]}, ('statis',)),
    ('pelanggan: kartu piutang tampil untuk semua akun (staf tanpa Laporan)', {PEL: [("${opsi.keTujuan && bolehBukaLayar(opsi.akun ? opsi.akun() : null, 'laporan') ? h`", "${opsi.keTujuan ? h`")]}, ('statis',)),
    ('akses-layar: bolehBukaLayar meloloskan staf ke Laporan', {AKL: [("|| bolehLayar(akun, layar);", "|| true;")]}, ('jsc',)),
    ('laporan: kalimat layar kembali menyebut jalur berkas repo', {LAP: [('langkahnya tertulis di catatan "Prosedur pulih darurat" yang disimpan bersama kode aplikasi toko di GitHub.', 'langkahnya tertulis di docs/prosedur-pulih-darurat.md (repo toko).')]}, ('statis',)),
    ('sistem: kalimat sisa lama kembali "tidak dibaca siapa pun"', {SL: [("Sejak pensiun 3 Okt tidak ada aplikasi di perangkat ini yang membacanya lagi,", "Sejak pensiun 3 Okt tidak dibaca siapa pun,")]}, ('statis',)),
    # hanya pencocokan tag yang melihat ini (jsc tidak memakai miqbal_tema_v1) — butuh tag; tanpa tag & tanpa --wajib-tag kontrol ini DILEWATI dan disebut
    ('sisa lama: kunci sistem lama yang tidak dipakai kotak pasir hilang dari daftar (hanya pencocokan tag yang melihat)', {SL: [("'miqbal_tema_v1', ", "")]}, ('statis', 'tag')),
    ('menu: BERSIHKAN tanpa ketukan kedua', {MENU: [("      if (st().yakinBuang !== 'lama') return set(", "      if (false) return set(")]}, ('statis',)),
    ('menu: layar membaca seluruh localStorage, bukan hanya daftar beku', {MENU: [("S.SS_KUNCI_LAMA.forEach((k) => { try { o[k] = localStorage.getItem(k); }", "Object.keys(localStorage).forEach((k) => { try { o[k] = localStorage.getItem(k); }")]}, ('statis',)),
    ('laporan: pilihan bukan rupiah digambar sebagai rupiah lagi', {LAP: [("${p.teksN !== undefined ? p.teksN : RP(p.n)}", "${RP(p.n)}")]}, ('statis',)),
    ('laporan: buka() mengabaikan nama yang dibawa', {LAP: [("if (t && t.jenis && t.pilih && keluarga === 'dokumen') set({ pilihK: Object.assign({}, st().pilihK, { [t.jenis]: t.pilih }), kabar: '' }); ", "")]}, ('statis',)),
    ('app.js: Pelanggan tanpa keTujuan (tombol kartu piutang tidak tampil)', {APP: [("statusRingkas, pindah: (t) => pindah(t),\n  keTujuan: (t) => keTujuan(t) });   // owner 7 Okt: lembar bon", "statusRingkas, pindah: (t) => pindah(t) });   // owner 7 Okt: lembar bon")]}, ('statis',)),
    ('uang: kalimat "hapus lewat sistem lama" kembali', {UANG: [("Kalau salah catat, batalkan lewat Menu › Toko ini › Riwayat & batal › Uang (pilih harinya)", "kalau salah, hapus lewat sistem lama")]}, ('statis',)),
    ('UK-14: uang keluar lewat 90 detik kembali "belum punya tombol"', {UANG: [("Kalau salah catat, batalkan lewat Menu › Toko ini › Riwayat & batal › Uang (pilih harinya)", "Sistem baru belum punya tombol menghapus uang keluar yang lebih lama dari 90 detik")]}, ('statis',)),
    ('UK-14: bayar bon lewat 90 detik kembali "belum punya tombol"', {HARGA: [("Kalau salah, batalkan lewat Menu › Toko ini › Riwayat & batal › Uang (pilih harinya); biaya admin banknya, bila ada, baris tersendiri — batalkan juga", "Sistem baru belum punya tombol membatalkan pembayaran bon yang lebih lama dari 90 detik")]}, ('statis',)),
    ('UK-14: bayar bon tidak menyebut biaya admin ikut dibatalkan', {HARGA: [("; biaya admin banknya, bila ada, baris tersendiri — batalkan juga'", "'")]}, ('statis',)),
    ('menu: "bayar bon pemasok tetap di sistem lama" kembali', {MENU: [("bayar bon pemasok di Harga & Pemasok → Bon pemasok, bayar pelanggan", "bayar bon pemasok tetap di sistem lama, bayar pelanggan")]}, ('statis',)),
    ('sistem: "bersihkan dari Setelan sistem lama" kembali', {SL: [("bersihkan sisa sistem lama dengan tombol di bawah' :", "bersihkan cadangan lokalnya dari Setelan sistem lama' :")]}, ('statis', 'jsc')),
    ('pelanggan: "kasir sistem lama" kembali', {PLL: [("jadi tetap dikenali di Jual.'", "jadi tetap dikenal di kasir sistem lama.'")]}, ('statis',)),   # jangkar pindah ke pelanggan-logika (PBP-8 tinjauan 9 Des)
    # ---- prosedur pulih darurat (sanggahan audit akhir P1, 8 Okt 2026)
    ('prosedur: firestore.rules berubah (ukuran sama), sidik di langkah 3 tidak diperbarui', {RULES: [('DRAF 7 Okt 2026 — owner menerbitkan SEKALI', 'DRAF 8 Okt 2026 — owner menerbitkan SEKALI')]}, ('prosedur',)),
    ('prosedur: sidik aturan darurat v3 salah ketik', {PROS: [('SHA-256 berawalan `32c55d58`', 'SHA-256 berawalan `32c55d59`')]}, ('prosedur',)),
    ('prosedur: satu kutipan baris 2 masih menyebut versi lama (rules v32 peran bernama jabatan)', {PROS: [('(b) Baris 2 editor berbunyi `ATURAN FIRESTORE v32 FINAL`', '(b) Baris 2 editor berbunyi `ATURAN FIRESTORE v31 FINAL`')]}, ('prosedur',)),
    ('prosedur: jalur "Menu › Sistem › Perangkat" kembali', {PROS: [('31 Des malam: Menu › Toko ini › Perangkat & antrean', '31 Des malam: Menu › Sistem › Perangkat')]}, ('prosedur',)),
    ('prosedur: langkah 4 kembali menunjuk kasus uji-rules-v6.md', {PROS: [('Isian & akunnya di `docs/uji-rules-v7.md`', 'Isian & akunnya di `docs/uji-rules-v6.md`')]}, ('prosedur',)),
    ('prosedur: langkah 4 berhenti walau baris 2 bukan v7 (aturan darurat tertinggal — sanggahan 8 Okt, sedang)',
     {PROS: [('**(b) baris 2 BUKAN `ATURAN FIRESTORE v32 FINAL`** (aturan darurat atau aturan lain masih terpasang) → JANGAN berhenti.', '(b) baris 2 berbeda → sama seperti di bawah.')]}, ('prosedur',)),
    ('prosedur: langkah 4 menyalin ulang firestore.rules.v3 (aturan darurat) saat baris 2 bukan v7',
     {PROS: [('`git show origin/main:firestore.rules | LANG=en_US.UTF-8 pbcopy`, tempel, Publish', '`git show origin/main:firestore.rules.v3 | LANG=en_US.UTF-8 pbcopy`, tempel, Publish')]}, ('prosedur',)),
    ('prosedur: kutipan pita "arsip habis" kembali (teks layar: "Tahun 2026 terkunci dan arsipnya habis")', {PROS: [('jangan dibuka sampai pita "Tahun 2026 terkunci dan arsipnya habis"', 'jangan dibuka sampai pita "arsip habis"')]}, ('prosedur',)),
    ('prosedur: butir kunci bulan yang disebut prosedur berganti nama di layar', {KPL: [("teks: 'Tidak ada perangkat yang masih menyimpan antrean'", "teks: 'Tidak ada perangkat dengan antrean'")]}, ('prosedur',)),
]


if __name__ == '__main__':
    if '--kontrol' in sys.argv:
        diam = []; lewat = []; dasar = {x[0] for x in semua() if x[1]}
        ada_tag = kunci_tag() is not None
        for nama, ganti, bagian in KONTROL:
            if 'tag' in bagian and not ada_tag and not WAJIB_TAG:
                print('DILEWATI ' + nama + ' → tag sistem-lama-terakhir tidak ada di checkout ini (CI memakai --wajib-tag)'); lewat.append(nama); continue
            try: h = semua(ganti, bagian)
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' · ' + str(e)[:160]); diam.append(nama); continue
            g = [x for x in h if not x[1] and (x[0] in dasar or x[0].startswith('jsc · '))]
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][0][:140] if g else '-'))
            if not g: diam.append(nama)
        print('kontrol: %d/%d berbunyi' % (len(KONTROL) - len(diam) - len(lewat), len(KONTROL) - len(lewat)) + (' · %d dilewati (tanpa tag)' % len(lewat) if lewat else '')); sys.exit(3 if diam else 0)
    h = semua(); g = [x for x in h if not x[1]]
    n = sum(1 for x in h if x[1] and x[0] != '__jsc') + next((x[2] for x in h if x[0] == '__jsc'), 0)
    for x in h:
        if x[0].startswith('statis · ') and x[1] and 'DILEWATI' in x[0]: print('   · ' + x[0])
    for x in g: print('   ✗ ' + x[0] + (' → ' + json.dumps(x[2], ensure_ascii=False)[:400] if x[2] not in ('', None) else ''))
    print('DOKUMEN & SISA (owner 7 Okt): %d lulus · %d gagal' % (n, len(g)))
    sys.exit(1 if g else 0)
