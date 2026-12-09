#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_brankas_susulan.py — paket brankas & catatan susulan (owner 26 Nov 2026). KOTAK PASIR (angka CONTOH, bukan angka toko), jsc saja, TANPA peramban.
  SU  catatan bertanggal hari tutup yang dicatat SESUDAH tutup (pola kasus 18 Okt: bayar utang ke owner dari brankas; pola kasus 25 Okt: owner mengembalikan kasbon
      ke rekening; + pindah laci → brankas & ambil amplop ke laci sesudah tutup): ugSusulan per tempat, tutup berikutnya MEMBAWANYA — laci seharusnya (kertas
      Σ baris = seharusnya, tidak jadi "kurang kas" palsu), titik brankas / rekening / amplop, Σ fisik − seharusnya = selisih laci; tutup ulang hari yang sama
      ikut catatan sesudah tutup pertama; buku kas harian (khSusulan) satu aturan.
  CI  Catat isi brankas menurut hitungan (pola Catat isi rekening): patokan bertanggal kemarin / hari ini, tempat yang dicatat = angka diketik dikurangi gerakan
      hari ini, tempat lain MEMBAWA catatan susulan patokan lama; laba tidak berubah; ditolak tanpa angka / tanpa patokan; rekening tetap jalan.
  ASAP: cadangan toko lokal (bila ada) — daftar patokan yang dulu kehilangan catatan susulan (tempat & rupiah per hari, dicetak lokal saja), tutup berikutnya
        lama vs baru, Catat isi brankas di angka hitungan = selisih 0.

    python3 alat-uji/uji_brankas_susulan.py            → N lulus · 0 gagal
    python3 alat-uji/uji_brankas_susulan.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_kas_rekening  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
UG = 'baru/js/layar/uang-logika.js'; TH = 'baru/js/layar/tutup-hari-logika.js'; KR = 'baru/js/layar/kas-rekening-logika.js'
MODUL = uji_kas_rekening.MODUL
SUMBER = {'uang': 'baru/js/layar/uang.js', 'pages': '.github/workflows/pages.yml', 'baca': 'baru/BACA-DULU.md', 'rules': 'firestore.rules', 'ug': UG,
          'harga': 'baru/js/layar/harga.js', 'stok': 'baru/js/layar/stok.js', 'dasborL': 'baru/js/layar/dasbor-logika.js', 'menuL': 'baru/js/layar/menu-logika.js',
          'kl': 'baru/js/layar/kpi-laba-logika.js', 'dpb': 'baru/js/layar/dasbor-publik-logika.js', 'kr': KR}
JAM = "var __KINI = new Date('2026-10-19T21:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"

TITIK18 = {'laci': 300000, 'brankas': 20000000, 'rekening': 1000000, 'amplop': 500000}
KOTAK = {
  'tutupHari': [{'id': '2026-10-18', 'tanggal': '2026-10-18', 'jam': '18:05', 'selisihLaci': 0, 'diubahPada': '2026-10-18T11:05:00.000Z', 'sistemBaru': True, 'titik': TITIK18}],
  'pengaturan': [dict(TITIK18, id='titikKas', tanggal='2026-10-18', diubahPada='2026-10-18T11:05:00.000Z')],
  'utangOwnerMutasi': [{'id': 'uo1', 'tanggal': '2026-10-01', 'jam': '09:00', 'tipe': 'saldoAwal', 'pinjaman': True, 'nominal': 10000000},
                       {'id': 'uo2', 'tanggal': '2026-10-18', 'jam': '20:50', 'tipe': 'bayar', 'nominal': 7000000, 'dari': 'brankas', 'catatan': 'Toko mengembalikan pinjaman owner'}],
  'kasbonMutasi': [{'id': 'kb1', 'tanggal': '2026-10-10', 'jam': '09:00', 'tipe': 'ambil', 'namaPegawai': 'Owner', 'owner': True, 'nominal': 450000, 'dari': 'laci'},
                   {'id': 'kb2', 'tanggal': '2026-10-18', 'jam': '21:20', 'tipe': 'bayar', 'namaPegawai': 'Owner', 'owner': True, 'nominal': 450000, 'caraBayar': 'Transfer', 'dari': 'rekening'}],
  'pindahUang': [{'id': 'pd-2026-10-18', 'tanggal': '2026-10-18', 'jam': '18:05', 'dari': 'laci', 'ke': 'brankas', 'nominal': 900000, 'alasan': 'Amankan laci (tutup hari)', 'biayaAdmin': 0},
                 {'id': 'p1', 'tanggal': '2026-10-18', 'jam': '21:00', 'dari': 'laci', 'ke': 'brankas', 'nominal': 100000, 'alasan': 'Amankan ke brankas', 'biayaAdmin': 0}],
  'amplopLaba': [{'id': 'am-2026-10-18', 'tanggal': '2026-10-18', 'jam': '18:05', 'tipe': 'setor', 'nominal': 20000, 'catatan': 'Sisihan tutup hari'},
                 {'id': 'a1', 'tanggal': '2026-10-18', 'jam': '21:10', 'tipe': 'ambil', 'nominal': 50000, 'ke': 'laci', 'catatan': 'Ambil amplop'}],
  'penjualan': [{'id': 1001, 'tanggal': '2026-10-19', 'jam': '10:00', 'caraBayar': 'Tunai', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 25, 'hargaTotal': 500000, 'hppTotalSaatJual': 450000, 'trxId': 't1'},
                {'id': 1000, 'tanggal': '2026-10-18', 'jam': '10:00', 'caraBayar': 'Tunai', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 25, 'hargaTotal': 500000, 'hppTotalSaatJual': 450000, 'trxId': 't0'}],
  'aturanToko': [{'id': 'tutupHari', 'persenSisih': 0, 'kembalian': 500000, 'maafSelisih': 0}],
}

SKENARIO = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
var J = function (x) { return JSON.stringify(x); };
var KINI = new Date('2026-10-19T21:00:00+07:00'); var nId = 900000;
var W = { tanggal: '2026-10-19', jam: '21:00', kini: '2026-10-19T14:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
__dom['jualKarungBerat'] = { value: '50' };
var K0 = JSON.parse(J(KOTAK)); Object.keys(K0).forEach(function (n) { pasok(n, K0[n]); }); setelSumber('cadangan', 'kotak pasir');
var T18 = ambilTitikKas(); var su = ugSusulan(T18);
ok('SU1 catatan sesudah tutup 18 Okt 18.05 per tempat: brankas −7.000.000 (bayar utang) +100.000 (pindah dari laci) · rekening +450.000 (kasbon kembali) · laci −100.000 +50.000 · amplop −50.000; sisihan & amankan tutup itu sendiri TIDAK',
  su.brankas === -6900000 && su.rekening === 450000 && su.laci === -50000 && su.amplop === -50000, J(su));
ok('SU1 buku kas harian memakai aturan yang sama (khSusulan = ugSusulan)', J(khSusulan(T18)) === J(su));
var S1 = saldoKantong('2026-10-19');
ok('SU2 saldoKantong melewati catatan sesudah tutup (sebab cacatnya): brankas tetap 20.000.000, rekening 1.000.000', S1.brankas === 20000000 && S1.rekening === 1000000 && S1.laci === 800000, J(S1));
var RL = rumusLaci('2026-10-19'); var jb = RL.baris.reduce(function (a, b) { return a + (b.arah === 0 ? b.n : b.arah * b.n); }, 0);
ok('SU3 laci seharusnya 19 Okt = 300.000 + jual 500.000 − pindah sesudah tutup 100.000 + ambil amplop sesudah tutup 50.000 = 750.000; kertas Σ baris = seharusnya', RL.seharusnya === 750000 && jb === 750000
  && RL.baris.some(function (b) { return /^Dipindah ke brankas · dicatat sesudah tutup/.test(b.nama) && b.n === 100000; }) && RL.baris.some(function (b) { return /^Diambil dari amplop laba · dicatat sesudah tutup/.test(b.nama) && b.n === 50000; }), J([RL.seharusnya, jb, RL.baris]));
ok('SU3 kas seharusnya total = semua tempat + catatan sesudah tutup = 15.750.000 (uang sungguhan)', RL.kasTotal === 15750000, RL.kasTotal);
var D = { lembar: { 50000: 15 }, receh: 0, status: { laci: 'beres', rekening: 'lewat', sisih: 'lewat', timbang: 'lewat', amankan: 'lewat' }, rekPilih: '', alasan: '' };
var R = susunTutup(D, W); var dt = R.dokumen.find(function (x) { return x.koleksi === 'tutupHari'; }).data; var ti = R.dokumen.find(function (x) { return x.koleksi === 'pengaturan'; }).data;
ok('SU4 tutup 19 Okt: laci dihitung 750.000 = PAS (dulu "kurang 50.000" palsu)', !R.tolak && dt.selisihLaci === 0, J([R.tolak, dt.selisihLaci]));
ok('SU4 titik 19 Okt MEMBAWA catatan sesudah tutup: brankas 13.100.000 · rekening 1.450.000 · amplop 450.000 · laci 750.000', ti.brankas === 13100000 && ti.rekening === 1450000 && ti.amplop === 450000 && ti.laci === 750000, J(ti));
ok('SU4 Σ fisik − seharusnya = selisih laci (dokumen tutup)', dt.kasFisikLaci + dt.kasFisikRekening + dt.kasFisikAmplop + dt.kasFisikBrankas - dt.kasSeharusnya === dt.selisihLaci, J([dt.kasFisikLaci, dt.kasFisikRekening, dt.kasFisikAmplop, dt.kasFisikBrankas, dt.kasSeharusnya]));
terapkanKeCache(R.dokumen);
var S2 = saldoKantong('2026-10-19'); ok('SU5 sesudah tutup 19 Okt: isi tiap tempat = uang sungguhan (total 15.750.000)', S2.total === 15750000 && S2.brankas === 13100000 && S2.rekening === 1450000, J(S2));
// tutup ulang hari yang sama: catatan sesudah tutup pertama ikut
pasok('pengeluaranHarian', [{ id: 'h1', tanggal: '2026-10-19', jam: '22:00', kategori: 'toko', untuk: 'toko', keterangan: 'Bensin', nominal: 30000, dari: 'brankas' }]);
var W2 = Object.assign({}, W, { jam: '22:30', kini: '2026-10-19T15:30:00.000Z' }); var R2 = susunTutup(D, W2, true); var ti2 = R2.dokumen.find(function (x) { return x.koleksi === 'pengaturan'; }).data;
ok('SU6 tutup ulang 19 Okt 22.30: uang keluar brankas 22.00 (sesudah tutup pertama) ikut — brankas 13.070.000', !R2.tolak && ti2.brankas === 13070000, J([R2.tolak, ti2]));
pasok('pengeluaranHarian', []);
// ---------- Catat isi brankas ----------
pasok('pindahUang', cacheMentah('pindahUang').concat([{ id: 'p2', tanggal: '2026-10-19', jam: '22:00', dari: 'brankas', ke: 'rekening', nominal: 1000000, alasan: 'Setor ke bank', biayaAdmin: 0 }]));
pasok('pengeluaranHarian', [{ id: 'h2', tanggal: '2026-10-20', jam: '09:00', kategori: 'toko', untuk: 'toko', keterangan: 'Galon', nominal: 200000, dari: 'brankas' }]);
var W3 = { tanggal: '2026-10-20', jam: '10:00', kini: '2026-10-20T03:00:00.000Z', idUnik: W.idUnik };
var H = hitungTitikTempat('brankas', '11.800.000', W3);
ok('CI1 hitungan brankas sekarang = 13.100.000 − 1.000.000 (pindah sesudah tutup) − 200.000 = 11.900.000; diketik 11.800.000 → turun 100.000', !H.tolak && H.hitungan === 11900000 && H.selisih === -100000, J([H.tolak, H.hitungan, H.selisih]));
ok('CI1 patokan baru bertanggal kemarin (19 Okt): brankas = 11.800.000 + 200.000 (gerakan hari ini) = 12.000.000; rekening MEMBAWA setoran sesudah tutup (1.450.000 + 1.000.000)', H.titik.tanggal === '2026-10-19' && H.titik.brankas === 12000000 && H.titik.rekening === 2450000 && H.titik.laci === 750000 && H.titik.amplop === 450000, J(H.titik));
var Rb = susunTitikBrankas('11.800.000', W3); terapkanKeCache(Rb.dokumen); var S3 = saldoKantong('2026-10-20');
ok('CI2 sesudah dicatat: brankas sekarang = 11.800.000 (angka diketik), rekening 2.450.000 tidak hilang; laba tidak berubah; satu dokumen titikKas saja', S3.brankas === 11800000 && S3.rekening === 2450000 && Rb.dokumen.length === 1 && Rb.dokumen[0].koleksi === 'pengaturan' && /Isi brankas dicatat Rp11\.800\.000/.test(Rb.patch.kabar), J([S3, Rb.patch.kabar]));
// paket A (uang-kas-T1): Catat isi menandai tempat yang DIHITUNG FISIK (dihitungPada), tutup hari berikutnya membawanya ke titik & salinannya (laci = malam itu)
var W4 = { tanggal: '2026-10-20', jam: '21:00', kini: '2026-10-20T14:00:00.000Z', idUnik: W.idUnik };
var R4 = susunTutup(Object.assign({}, D, { alasan: 'uji penanda' }), W4); var ti4 = R4.tolak ? {} : R4.dokumen.find(function (x) { return x.koleksi === 'pengaturan'; }).data; var dt4 = R4.tolak ? {} : R4.dokumen.find(function (x) { return x.koleksi === 'tutupHari'; }).data;
ok('T1 penanda dihitung fisik: Catat isi brankas → titik.dihitungPada.brankas = jam catat; tutup 20 Okt membawanya ke titik & salinan tutupHari.titik, laci = jam tutup',
  Rb.dokumen[0].data.dihitungPada && Rb.dokumen[0].data.dihitungPada.brankas === W3.kini && !R4.tolak && ti4.dihitungPada && ti4.dihitungPada.brankas === W3.kini && ti4.dihitungPada.laci === W4.kini
  && J(dt4.titik.dihitungPada) === J(ti4.dihitungPada), J([Rb.dokumen[0].data.dihitungPada, R4.tolak, ti4.dihitungPada, dt4.titik && dt4.titik.dihitungPada]));
ok('CI3 ditolak tanpa angka / minus; tempat tak dikenal', /Hitung isi brankas/.test(hitungTitikTempat('brankas', '', W3).tolak) && /Hitung isi brankas/.test(hitungTitikTempat('brankas', '-5', W3).tolak) && /tidak dikenal/.test(hitungTitikTempat('laci', '5', W3).tolak));
var Hr = hitungTitikRekening('2.500.000', W3); ok('CI4 Catat isi rekening tetap jalan (pembungkus): rekening naik 50.000, brankas tetap', !Hr.tolak && Hr.selisih === 50000 && Hr.titik.brankas === S3.brankas + 200000 - 0, J([Hr.selisih, Hr.titik]));
// patokan bertanggal hari ini (sesudah tutup) → ditulis ulang dengan angka diketik
var tH = Object.assign({}, ambilTitikKas(), { tanggal: '2026-10-20', diubahPada: '2026-10-20T02:00:00.000Z' }); pasok('pengaturan', [tH]);
var H5 = hitungTitikTempat('brankas', '9.999.000', W3); ok('CI5 patokan sudah bertanggal hari ini: patokan hari ini ditulis ulang, brankas = angka diketik', H5.titik.tanggal === '2026-10-20' && H5.titik.brankas === 9999000, J(H5.titik));
pasok('pengaturan', []); ok('CI6 tanpa patokan kas: ditolak dengan sebabnya', /Titik kas belum disetel/.test(hitungTitikTempat('brankas', '5', W3).tolak));
// ---------- paket A (UK-4): catatan mesin TANPA jam dibaca jamnya dari dokumen asal — kedatangan, tagihan, gaji (dua slip sehari), kantong ber-cap id ----------
(function () {
  var cap = function (s) { return new Date(s).getTime() + 0.25; };
  var K1 = 'Gama Contoh · 2 Nov 2026', K2 = 'Gama Contoh · 2 Nov 2026 · 23:20';
  var T2 = { id: 'titikKas', tanggal: '2026-11-02', laci: 1000000, brankas: 5000000, rekening: 1000000, amplop: 0, diubahPada: '2026-11-02T15:49:00.000Z' };   // tutup 2 Nov 22:49 WIB
  pasok('pengaturan', [T2]); pasok('tutupHari', [{ id: '2026-11-02', tanggal: '2026-11-02', jam: '22:49', selisihLaci: 0, diubahPada: T2.diubahPada, sistemBaru: true, titik: { laci: 1000000, brankas: 5000000, rekening: 1000000, amplop: 0 } }]);
  pasok('batchMasuk', [{ id: 'k9bon', tanggal: '2026-11-02', jam: '23:40', pemasok: 'RODA CONTOH', caraBayar: 'utang', biayaBongkar: 220000, merkList: [{ id: 'k9bon-1', merk: 'Angsa', satuan: 'karung', beratKarung: 50, jumlahKarung: 4, totalKg: 200, hargaPerKg: 12000, subtotalHarga: 2400000 }] },
    { id: 'k9tunai', tanggal: '2026-11-02', jam: '23:45', pemasok: 'TOKO TUNAI', caraBayar: 'tunai', biayaBongkar: 0, merkList: [{ id: 'k9tunai-1', merk: 'Angsa', satuan: 'karung', beratKarung: 25, jumlahKarung: 1, totalKg: 25, hargaPerKg: 12000, subtotalHarga: 300000 }] }]);
  pasok('biayaBulanan', [{ id: '2026-11', bulan: '2026-11', listrik: 150000, akses: 0, keamanan: 0, internet: 0, tanggalBayarPos: { listrik: '2026-11-02' }, dariPos: { listrik: 'laci', ['gaji:' + K1]: 'laci', ['gaji:' + K2]: 'laci' }, jamBayarPos: { listrik: '23:30' },
    gaji: 120000, gajiHariOrang: 0, rincianGaji: [{ nama: K1, hari: 0, gaji: 50000 }, { nama: K2, hari: 0, gaji: 70000 }], tanggalBayarGaji: { [K1]: '2026-11-02', [K2]: '2026-11-02' } }]);
  pasok('slipUpah', [{ id: 's9a', jenis: 'bonus', nama: 'Gama Contoh', tanggal: '2026-11-02', jam: '23:10', kunci: K1, bonus: 50000, diterima: 50000, bulanan: [{ bulan: '2026-11', gaji: 50000, kunci: K1 }] },
    { id: 's9b', jenis: 'bonus', nama: 'Gama Contoh', tanggal: '2026-11-02', jam: '23:20', kunci: K2, bonus: 70000, diterima: 70000, bulanan: [{ bulan: '2026-11', gaji: 70000, kunci: K2 }] }]);
  pasok('stokBahanKemasan', [{ id: cap('2026-11-02T23:20:00+07:00'), tipe: 'beli', jenis: 'kantong5', jumlah: 100, hargaTotal: 60000, tanggal: '2026-11-02' },
    { id: cap('2026-11-03T23:55:00+07:00'), tipe: 'beli', jenis: 'kantong5', jumlah: 50, hargaTotal: 40000, tanggal: '2026-11-02' }]);   // bertanggal mundur, tanpa jam
  pasok('pengeluaranHarian', []); pasok('pindahUang', []); pasok('amplopLaba', []); pasok('utangOwnerMutasi', []); pasok('kasbonMutasi', []); pasok('penjualan', []);
  var jg = ugJamGerak(); var baris = function (re) { return ingatGerakanKas().filter(function (r) { return r.t === '2026-11-02' && re.test(r.label); }); };
  var jam = function (re) { return baris(re).map(function (r) { return jg(r).jam; }).join(','); };
  ok('UK-4 jam dari dokumen asal: bongkar kedatangan bon 23:40 · belanja beras tunai 23:45 · tagihan listrik 23:30 (jamBayarPos) — semuanya sumber "baru"', jam(/^Bongkar — RODA CONTOH/) === '23:40' && jam(/^Belanja beras — TOKO TUNAI/) === '23:45' && jam(/^Listrik — biaya November 2026$/) === '23:30'
    && baris(/^Bongkar/).every(function (r) { return jg(r).sumber === 'baru'; }), J([jam(/^Bongkar/), jam(/^Belanja beras/), jam(/^Listrik/)]));
  ok('UK-4 DUA slip gaji orang yang sama hari itu: tiap baris gaji memakai jam slip berkunci PERSIS sama (23:10 & 23:20)', jam(new RegExp('^Gaji ' + K1 + ' — biaya')) === '23:10' && jam(new RegExp('^Gaji ' + K2.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ' — biaya')) === '23:20', J(baris(/^Gaji/).map(function (r) { return [r.label, jg(r)]; })));
  ok('UK-4 beli kantong tanpa jam: jam dari cap id (23:20); bertanggal mundur (cap 3 Nov) = tidak diketahui', jam(/^Beli kantong kemasan/) === '23:20,', J(baris(/^Beli kantong/).map(function (r) { return jg(r); })));
  ok('UK-4 kejadian jurnal biaya bulanan (id "bb|bulan|pos") dikenali dengan aturan yang sama: tagihan listrik 23:30, gaji per kunci slip', jg({ t: '2026-11-02', id: 'bb|2026-11|listrik' }).jam === '23:30' && jg({ t: '2026-11-02', id: 'bb|2026-11|gaji:' + K2 }).jam === '23:20'
    && jg({ t: '2026-11-02', id: 'bb|2026-11|gaji:' + K1 }).jam === '23:10' && jg({ t: '2026-11-02', id: 'bb|2026-11|internet' }).jam === '', J([jg({ t: '2026-11-02', id: 'bb|2026-11|listrik' }), jg({ t: '2026-11-02', id: 'bb|2026-11|gaji:' + K2 })]));
  var su = ugSusulan(T2);
  ok('UK-4 catatan sesudah tutup 2 Nov 22:49 ikut susulan laci: −220.000 bongkar −300.000 beras −150.000 listrik −50.000 −70.000 gaji −60.000 kantong = −850.000 (kantong bertanggal mundur TIDAK)', su.laci === -850000, J(su));
  var RL = rumusLaci('2026-11-03');
  ok('UK-4 laci seharusnya 3 Nov memuatnya: 1.000.000 − 850.000 = 150.000; kertas menyebut "dicatat sesudah tutup"', RL.seharusnya === 150000 && RL.baris.some(function (b) { return /^Belanja beras & bongkar · dicatat sesudah tutup/.test(b.nama) && b.n === 520000; }) && RL.baris.some(function (b) { return /^Upah · dicatat sesudah tutup/.test(b.nama) && b.n === 120000; }), J([RL.seharusnya, RL.baris]));
  var S23 = ugSesudahTitik(Object.assign({}, T2, { diubahPada: '2026-11-02T16:15:00.000Z' }));   // patokan dipasang 23:15
  ok('UK-4 patokan dipasang 23:15: gaji slip 23:10 SEBELUM, slip 23:20 SESUDAH (jam masing-masing, bukan slip pertama)', !S23(baris(new RegExp('^Gaji ' + K1 + ' — biaya'))[0]) && S23(baris(/^Gaji .* · 23:20 — biaya/)[0]));
})();
// ---------- uang-kas-T2 (perburuan bug 2 Des): isi tempat uang SEKARANG = titik kas + gerakan sesudahnya + catatan sesudah tutup (ugIsiSekarang) ----------
(function () {
  var T25 = { id: 'titikKas', tanggal: '2026-11-25', laci: 0, brankas: 2000000, rekening: 1000000, amplop: 0, diubahPada: '2026-11-25T15:42:00.000Z' };   // tutup 25 Nov 22.42 WIB, laci diamankan semua
  pasok('pengaturan', [T25]); pasok('tutupHari', [{ id: '2026-11-25', tanggal: '2026-11-25', jam: '22:42', selisihLaci: 0, diubahPada: T25.diubahPada, sistemBaru: true, titik: { laci: 0, brankas: 2000000, rekening: 1000000, amplop: 0 } }]);
  ['pengeluaranHarian', 'amplopLaba', 'utangOwnerMutasi', 'kasbonMutasi', 'penjualan', 'biayaBulanan', 'slipUpah', 'stokBahanKemasan', 'utangPemasokMutasi'].forEach(function (k) { pasok(k, []); });
  pasok('batchMasuk', [{ id: 'bt2', tanggal: '2026-11-20', jam: '09:00', pemasok: 'PEMASOK CONTOH', caraBayar: 'utang', biayaBongkar: 0, merkList: [{ id: 'bt2-1', merk: 'Angsa', satuan: 'karung', beratKarung: 50, jumlahKarung: 2, totalKg: 100, hargaPerKg: 12000, subtotalHarga: 1200000 }] }]);
  pasok('absenKaryawan', [{ id: 'gama contoh|2026-11', nama: 'Gama Contoh', bulan: '2026-11', hari: { '2026-11-22': 1, '2026-11-23': 1, '2026-11-24': 1 } }]);
  pasok('pindahUang', [{ id: 'pt2', tanggal: '2026-11-25', jam: '23:00', dari: 'brankas', ke: 'laci', nominal: 500000, alasan: 'Isi laci untuk kembalian', biayaAdmin: 0 },
    { id: 'pt3', tanggal: '2026-11-25', jam: '23:05', dari: 'brankas', ke: 'rekening', nominal: 200000, alasan: 'Setor ke bank', biayaAdmin: 0 }]);
  var K23 = new Date('2026-11-25T23:10:00+07:00'); __KINI = K23.getTime(); var W23 = { tanggal: '2026-11-25', jam: '23:10', kini: '2026-11-25T16:10:00.000Z', idUnik: W.idUnik };
  var S0 = saldoKantong(), S = ugIsiSekarang();
  ok('T2 sesudah tutup 25 Nov (laci 0) laci diisi 500.000 dari brankas pukul 23.00 & setor 200.000: saldoKantong laci 0 (sebab cacatnya), isi sekarang laci 500.000 · brankas 1.300.000 · rekening 1.200.000 · total & cocok mesin tetap', S0.laci === 0 && S.laci === 500000 && S.brankas === 1300000 && S.rekening === 1200000
    && S.total === S0.total && S.cocok === S0.cocok && S.mesin === S0.mesin, J([S0, S]));
  var bensin = function (rp) { return { untuk: 'toko', dari: 'laci', perlu: 'Bensin antar', ketik: rp, nota: 'ada' }; };
  var H1 = hitungKeluar(bensin('100.000'), K23), H6 = hitungKeluar(bensin('600.000'), K23);
  ok('T2 uang keluar bensin 100.000 dari laci LOLOS (dulu "Laci cuma Rp0"); 600.000 ditolak "Laci cuma Rp500.000"', H1.tolak === '' && H1.S.laci === 500000 && /^Laci cuma Rp500\.000 — tidak cukup untuk Rp600\.000$/.test(H6.tolak), J([H1.tolak, H6.tolak]));
  ok('T2 bayar tagihan listrik 100.000 dari laci lolos', !susunBayarTagihan('listrik', '100.000', 'laci', W23).tolak, J(susunBayarTagihan('listrik', '100.000', 'laci', W23).tolak));
  var P1 = hitungPindah({ dari: 'laci', ke: 'brankas', ketik: '100.000', alasan: 'Amankan ke brankas', adminI: -1 }); var RP1 = rutinPindah();
  ok('T2 pindah laci → brankas 100.000 lolos; "pindahkan semua" = 500.000; rutin "isi laci" tidak menawarkan isi lagi (laci sudah 500.000 = uang kembalian)', P1.tolak === '' && P1.semua === 500000 && RP1.S.laci === 500000 && RP1.daftar[1].id === 'isi' && RP1.daftar[1].n === 0, J([P1.tolak, P1.semua, RP1.daftar[1]]));
  var B1 = hitungBayar({ pemasok: 'PEMASOK CONTOH', bonId: 'bt2', ketik: '200.000', dari: 'laci' }, K23, ugIsiSekarang()); var B6 = hitungBayar({ pemasok: 'PEMASOK CONTOH', bonId: 'bt2', ketik: '600.000', dari: 'laci' }, K23, ugIsiSekarang());
  ok('T2 bayar bon pemasok tunai dari laci memakai isi yang sama: 200.000 lolos, 600.000 "Laci cuma Rp500.000"', B1.tolak === '' && B1.kantong === 500000 && /^Laci cuma Rp500\.000/.test(B6.tolak), J([B1.tolak, B6.tolak]));
  var KB = hitungKasbonKaryawan('Gama Contoh', '100.000', 'Berobat', 'laci'); var BN = susunBonus('Gama Contoh', { ketik: '100.000', alasan: 'Rajin' }, W23); var BU = susunBayarUpah('Gama Contoh', 'semua', W23);
  ok('T2 kasbon karyawan, bonus & bayar upah 3 hari (180.000) dari laci lolos; posisi owner memakai isi yang sama', KB.tolak === '' && !BN.tolak && !BU.tolak && posisiOwner(K23).S.laci === 500000, J([KB.tolak, BN.tolak, BU.tolak]));
  var K08 = new Date('2026-11-26T08:00:00+07:00'); __KINI = K08.getTime();
  ok('T2 esok pagi 26 Nov 08.00 (belum tutup lagi): uang keluar 100.000 dari laci masih lolos; setor ke bank & buku rekening ikut isi sekarang', hitungKeluar(bensin('100.000'), K08).tolak === '' && ugSetor().brankas === 1300000 && crRingkas(K08).bukuSekarang === 1200000,
    J([hitungKeluar(bensin('100.000'), K08).tolak, ugSetor().brankas, crRingkas(K08).bukuSekarang]));
  pasok('pengeluaranHarian', [{ id: 'hx', tanggal: '2026-11-25', jam: '23:30', kategori: 'toko', untuk: 'toko', keterangan: 'Bensin antar', nominal: 450000, dari: 'laci' }]);
  ok('T2 kebalikannya: uang keluar 450.000 dari laci sesudah tutup MENGURANGI — 100.000 berikutnya ditolak "Laci cuma Rp50.000" (dulu lolos dari angka lama)', /^Laci cuma Rp50\.000/.test(hitungKeluar(bensin('100.000'), K08).tolak), J(hitungKeluar(bensin('100.000'), K08).tolak));
  ok('T2 pengecualian tetap: Catat isi brankas menghitung dari saldoKantong + susulan sendiri (tidak dobel) — hitungan brankas 1.300.000', hitungTitikTempat('brankas', '1.300.000', { tanggal: '2026-11-26', jam: '08:00', kini: '2026-11-26T01:00:00.000Z', idUnik: W.idUnik }).hitungan === 1300000);
  __KINI = new Date('2026-10-19T21:00:00+07:00').getTime();
})();
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""

ASAP = r"""
var galat = []; var CAD = __CAD__; var hasil = { patokan: [], tutupBerikut: null, catat: null };
try { Object.keys(CAD).forEach(function (k) { if (Array.isArray(CAD[k])) pasok(k, CAD[k]); }); setelSumber('cadangan', 'asap'); } catch (e) { galat.push('muat: ' + e.message); }
var akhir = (function () { var t = ''; (CAD.penjualan || []).forEach(function (p) { if ((p.tanggal || '') > t) t = p.tanggal; }); return t; })();
try { ambilTutupHari().filter(function (d) { return d && d.titik; }).forEach(function (d) { var t = Object.assign({ tanggal: d.tanggal, diubahPada: d.diubahPada }, d.titik); var s = ugSusulan(t);
  var lain = ['brankas', 'rekening', 'amplop'].filter(function (k) { return Math.abs(s[k]) >= 0.5; }); if (lain.length || Math.abs(s.laci) >= 0.5) hasil.patokan.push({ tanggal: d.tanggal, jam: d.jam, laci: s.laci, brankas: s.brankas, rekening: s.rekening, amplop: s.amplop }); }); } catch (e) { galat.push('patokan: ' + e.message); }
try { var T = ambilTitikKas(); var su = ugSusulan(T); var S = saldoKantong(); hasil.tutupBerikut = { titik: T.tanggal, susulan: su, brankasLama: S.brankas, brankasBaru: S.brankas + su.brankas, rekeningLama: S.rekening, rekeningBaru: S.rekening + su.rekening, amplopLama: S.amplop, amplopBaru: S.amplop + su.amplop }; } catch (e) { galat.push('tutup berikut: ' + e.message); }
try { var W = { tanggal: akhir, jam: '20:00', kini: new Date(akhir + 'T20:00:00+07:00').toISOString() }; var S0 = saldoKantong(); var su0 = ugSusulan(ambilTitikKas()); var H = hitungTitikTempat('brankas', String(Math.round(S0.brankas + su0.brankas)), W); hasil.catat = { tolak: H.tolak || '', selisih: H.selisih }; } catch (e) { galat.push('catat isi: ' + e.message); }
print(JSON.stringify({ galat: galat, akhir: akhir, hasil: hasil }));
"""

WT = 'baru/js/layar/waktu-tutup-logika.js'
RUSAK = [
    ('UK-4: jam baris mesin hanya dari r.jam (dokumen asal tidak dibaca)', WT, "if (r.id && P.id[sid]) return P.id[sid];", "if (false) return P.id[sid];"),
    ('UK-4: hanya uang keluar yang dibaca jamnya (kedatangan & kantong/bahan tidak)', WT, "(ambilSemuaBatch() || []).forEach((b) => isi(b, 'baru')); (ambilBahanKemasan() || []).forEach((b) => isi(b, 'baru')); (ambilBahanLiteran() || []).forEach((b) => isi(b, 'baru'));", ""),
    ('UK-4: tagihan & gaji biaya bulanan tanpa jam', WT, "      if (m) { const j = m[1].indexOf('Gaji ') === 0", "      if (false) { const j = m[1].indexOf('Gaji ') === 0"),
    ('UK-4: kejadian jurnal biaya bulanan tidak dikenali', WT, "    if (bb) { const j =", "    if (false) { const j ="),
    ('UK-4: cap id tidak dibaca (kantong tanpa jam)', WT, "if (n >= 1e12) {", "if (false) {"),
    ('UK-4: cap id dipakai walau harinya lain (catatan bertanggal mundur)', WT, " && hariIniIso(d) === String(r.t)) return { jam: jamKini(d), sumber: 'baru' }; }", ") return { jam: jamKini(d), sumber: 'baru' }; }"),
    ('UK-4: gaji dicocokkan "nama slip ada di label" (slip kedua memakai jam slip pertama)', WT, "P.slip[String(r.t) + '|' + m[1].slice(5)]", "((ambilSlipUpah() || []).find((s) => String(s.tanggal) === String(r.t) && m[1].indexOf(String(s.nama)) >= 0) || {}).jam"),
    ('susulan tanpa amplop', UG, "  ambilAmplopLaba().forEach((a) => { if (a.tutupBuku || !susul({ t: a.tanggal, jam: a.jam, id: a.id, jenis: 'amplop' })) return;", "  [].forEach((a) => { if (a.tutupBuku || !susul({ t: a.tanggal, jam: a.jam, id: a.id, jenis: 'amplop' })) return;"),
    ('susulan tanpa pindah', UG, "  ambilPindahUang().forEach((p) => { if (!susul({ t: p.tanggal, jam: p.jam, id: p.id, jenis: 'pindah' })) return;", "  [].forEach((p) => { if (!susul({ t: p.tanggal, jam: p.jam, id: p.id, jenis: 'pindah' })) return;"),
    ('tutup: titik brankas/rekening/amplop tanpa catatan susulan (cacat lama)', TH, "const rekening = S.ada ? S.rekening + su.rekening : 0; const amplop = S.ada ? S.amplop + su.amplop : 0; const brankas = S.ada ? S.brankas + su.brankas : 0;", "const rekening = S.ada ? S.rekening : 0; const amplop = S.ada ? S.amplop : 0; const brankas = S.ada ? S.brankas : 0;"),
    ('tutup: laci seharusnya hanya gerakan susulan (pindah/amplop sesudah tutup jadi kurang kas palsu)', TH, "seharusnya: S1.laci + su.laci, baris, teks: 'seharusnya ' + RP(S1.laci + su.laci)", "seharusnya: S1.laci + nSusul, baris, teks: 'seharusnya ' + RP(S1.laci + nSusul)"),
    ('tutup: kas seharusnya total tanpa susulan tempat lain', TH, "kasTotal: S1.total + suTotal,", "kasTotal: S1.total + nSusul,"),
    ('tutup: baris kertas pindah sesudah tutup hilang', TH, "if (p.dari === 'laci') dorong('Dipindah ke ' + ugNamaTempat(p.ke).toLowerCase() + kataSusul, -1, Number(p.nominal) || 0);", ""),
    ('T1: Catat isi tidak menandai tempat yang dihitung fisik', UG, "  titik.dihitungPada = Object.assign({}, T.dihitungPada && typeof T.dihitungPada === 'object' ? T.dihitungPada : {}, { [tempat]: w.kini });", ""),
    ('T1: tutup hari tidak membawa penanda dihitung fisik', TH, "const dihitungPada = Object.assign({}, tLama && tLama.dihitungPada && typeof tLama.dihitungPada === 'object' ? tLama.dihitungPada : {}, { laci: w.kini });", "const dihitungPada = { laci: w.kini };"),
    ('T1: salinan tutup hari tanpa penanda dihitung fisik', TH, "brankas: titik.brankas, dihitungPada };", "brankas: titik.brankas };"),
    ('catat isi: tempat lain tanpa catatan susulan', UG, "const lain = (k) => Math.round(dasar[k] + su[k]);", "const lain = (k) => Math.round(dasar[k]);"),
    ('catat isi: angka diketik tanpa gerakan hari ini', UG, "isi = n - (S[tempat] - dasar[tempat]);", "isi = n;"),
    ('catat isi: tanpa patokan tidak ditolak', UG, "if (!S.ada) return { n, tolak: 'Titik kas belum disetel — Tutup hari dulu malam ini, sesudahnya isi ' + C.nama + ' bisa dicatat', S, belumPernah: true };", ""),
    ('buku kas harian: aturan susulan sendiri (tanpa amplop/pindah)', KR, "export function khSusulan(t) { return ugSusulan(t); }", "export function khSusulan(t) { const s = ugSusulan(Object.assign({}, t, { diubahPada: '' })); return s; }"),
    # uang-kas-T2 (perburuan bug 2 Des): tiap pemeriksaan "cukup" kembali ke saldoKantong() (kode lama) WAJIB berbunyi
    ('T2: isi sekarang tanpa catatan sesudah tutup', UG, "export function ugIsiSekarang() { return ugSaldoDenganSusulan(); }", "export function ugIsiSekarang() { return saldoKantong(); }"),
    ('T2: uang keluar memeriksa saldoKantong (kode lama)', UG, "const A = aturKeluar(iso); const S = ugIsiSekarang();", "const A = aturKeluar(iso); const S = saldoKantong();"),
    ('T2: bayar tagihan memeriksa saldoKantong', UG, "  const S = ugIsiSekarang(); const c = ugCukup(S, dari, n); if (!c.boleh) return { tolak: c.teks };\n  if (t.jenis === 'tambahan')", "  const S = saldoKantong(); const c = ugCukup(S, dari, n); if (!c.boleh) return { tolak: c.teks };\n  if (t.jenis === 'tambahan')"),
    ('T2: setor ke bank memakai saldoKantong', UG, "  const A = aturPindah(); const S = ugIsiSekarang();\n  const akhir", "  const A = aturPindah(); const S = saldoKantong();\n  const akhir"),
    ('T2: pindah uang memeriksa saldoKantong', UG, "  const S = ugIsiSekarang(); const A = aturPindah(); const n = Math.round(ugAngka(D.ketik));", "  const S = saldoKantong(); const A = aturPindah(); const n = Math.round(ugAngka(D.ketik));"),
    ('T2: rutin pindah memakai saldoKantong', UG, "  const S = ugIsiSekarang(); const A = aturPindah(); if (!S.ada)", "  const S = saldoKantong(); const A = aturPindah(); if (!S.ada)"),
    ('T2: kasbon karyawan memeriksa saldoKantong', 'baru/js/layar/upah-logika.js', "const n = Math.round(ugAngka(ketik)); const S = ugIsiSekarang(); let tolak = '';", "const n = Math.round(ugAngka(ketik)); const S = saldoKantong(); let tolak = '';"),
    ('T2: bayar upah memeriksa saldoKantong', 'baru/js/layar/upah-logika.js', "  const S = ugIsiSekarang(); const c = ugCukup(S, 'laci', H.diterima);", "  const S = saldoKantong(); const c = ugCukup(S, 'laci', H.diterima);"),
    ('T2: bonus memeriksa saldoKantong', 'baru/js/layar/upah-logika.js', "  const S = ugIsiSekarang(); const c = ugCukup(S, 'laci', bonus);", "  const S = saldoKantong(); const c = ugCukup(S, 'laci', bonus);"),
    ('T2: kas owner memakai saldoKantong', 'baru/js/layar/owner-toko-logika.js', "const P = priveBulan(iso); const S = ugIsiSekarang();", "const P = priveBulan(iso); const S = saldoKantong();"),
    ('T2: buku rekening sekarang (cocok rekening) memakai saldoKantong', KR, "const akhir = crSemuaHasil()[0] || null; const S = ugIsiSekarang();", "const akhir = crSemuaHasil()[0] || null; const S = saldoKantong();"),
    ('T2: Catat isi brankas ikut isi sekarang (susulan dobel)', UG, "  const S = saldoKantong(); const n = Math.round(ugAngka(ketik)); const kemarin = ugTambahHari(w.tanggal, -1);", "  const S = ugIsiSekarang(); const n = Math.round(ugAngka(ketik)); const kemarin = ugTambahHari(w.tanggal, -1);"),
]
STATIS = [
    ('Pindah uang: tombol & lembar Catat isi brankas', 'uang', ['data-aksi="puBrkBuka"', 'data-k="lembar-brk"', 'data-aksi="puBrkSimpan"', 'UG.susunTitikBrankas(', "UG.hitungTitikTempat('brankas'"]),
    ('uang-logika: satu aturan susulan dipakai catat isi', 'ug', ['export function ugSusulan(t)', 'export function hitungTitikTempat(tempat, ketik, w)', 'export const susunTitikBrankas']),
    ('pages.yml menjalankan uji ini', 'pages', ['python3 alat-uji/uji_brankas_susulan.py && python3 alat-uji/uji_brankas_susulan.py --kontrol']),
    ('BACA-DULU menyebut paket ini', 'baca', ['## Brankas & catatan sesudah tutup', 'ugSusulan', 'Catat isi brankas']),
    # uang-kas-T2: layar & tampilan isi tempat uang memakai isi SEKARANG (ugIsiSekarang); dua pengecualian tetap saldoKantong
    ('T2: Uang (keluar · upah · pindah) memakai isi sekarang', 'uang', ['    const S = UG.ugIsiSekarang(); const B = UG.bukuKeluar(iso());', "UP.kalenderUpah(nama, kini(), L === 'hp' ? 7 : 14) : []; const S = UG.ugIsiSekarang();", '    const S = UG.ugIsiSekarang(); const p = s.pindah ||']),
    ('T2: Bon pemasok › Bayar memakai isi sekarang', 'harga', ['BP.hitungBayar(st().bayar, kini(), ugIsiSekarang());', 'BP.susunBayar(st().bayar, waktu(), ugIsiSekarang());', '    const S = ugIsiSekarang(); const H = BP.hitungBayar(s.bayar, kini(), S);']),
    ('T2: Barang masuk dibayar sebagian memakai isi sekarang', 'stok', ['C.susunSimpanMasuk(d, waktu(), st().yakinM, ugIsiSekarang());']),
    ('T2: Dasbor memakai isi sekarang', 'dasborL', ['rekapHari(iso); const S = ugIsiSekarang(); const KC = daftarKarcis(kini);']),
    ('T2: Menu memakai isi sekarang (angka = jumlah rinciannya)', 'menuL', ['  const SK = ugIsiSekarang();\n', "RP(SK.ada ? SK.total : kas)"]),
    ('T2: kas minimum memakai isi sekarang', 'kl', ['  const A = klAtur(); const S = ugIsiSekarang(); const tempat =']),
    ('T2: dasbor publik memakai isi sekarang', 'dpb', ['const S = dpbCoba(() => ugIsiSekarang());']),
    ('T2: pengecualian tetap saldoKantong — cocok kas mesin buku kas harian', 'kr', ['let cocokMesin = null; if (hariIni && Z.ada) { const S = saldoKantong();']),
    ('T2: pengecualian Catat isi tempat tetap saldoKantong + susulan sendiri', 'ug', ['  const S = saldoKantong(); const n = Math.round(ugAngka(ketik)); const kemarin = ugTambahHari(w.tanggal, -1);', 'export function ugIsiSekarang() { return ugSaldoDenganSusulan(); }']),
]
RUSAK_STATIS = [
    ('Pindah uang tanpa tombol brankas', 'uang', 'data-aksi="puBrkBuka"', 'data-aksi="x"'),
    ('pages.yml tanpa uji ini', 'pages', 'python3 alat-uji/uji_brankas_susulan.py', 'true'),
    ('rules disentuh', 'rules', 'match /pengaturan/{id} {', 'match /pengaturan/{id} { // brankas'),
    ('T2: Uang › Keluar kembali saldoKantong', 'uang', '    const S = UG.ugIsiSekarang(); const B = UG.bukuKeluar(iso());', '    const S = UG.saldoKantong(); const B = UG.bukuKeluar(iso());'),
    ('T2: Uang › Pindah kembali saldoKantong', 'uang', '    const S = UG.ugIsiSekarang(); const p = s.pindah ||', '    const S = UG.saldoKantong(); const p = s.pindah ||'),
    ('T2: Bon pemasok › simpan bayar kembali saldoKantong', 'harga', 'BP.susunBayar(st().bayar, waktu(), ugIsiSekarang());', 'BP.susunBayar(st().bayar, waktu(), saldoKantong());'),
    ('T2: Barang masuk kembali saldoKantong', 'stok', 'C.susunSimpanMasuk(d, waktu(), st().yakinM, ugIsiSekarang());', 'C.susunSimpanMasuk(d, waktu(), st().yakinM, saldoKantong());'),
    ('T2: Dasbor kembali saldoKantong', 'dasborL', 'rekapHari(iso); const S = ugIsiSekarang();', 'rekapHari(iso); const S = saldoKantong();'),
    ('T2: Menu angka kas mesin, rincian isi sekarang (tidak menutup)', 'menuL', 'RP(SK.ada ? SK.total : kas)', 'RP(kas)'),
    ('T2: kas minimum kembali saldoKantong', 'kl', 'const S = ugIsiSekarang(); const tempat =', 'const S = saldoKantong(); const tempat ='),
    ('T2: dasbor publik kembali saldoKantong', 'dpb', 'dpbCoba(() => ugIsiSekarang())', 'dpbCoba(() => saldoKantong())'),
    ('T2: cocok kas mesin buku kas harian ikut isi sekarang (salah)', 'kr', 'let cocokMesin = null; if (hariIni && Z.ada) { const S = saldoKantong();', 'let cocokMesin = null; if (hariIni && Z.ada) { const S = ugIsiSekarang();'),
]


def bundel(teks):
    return bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in bundel_baru.lengkapi(MODUL))


def jalan(teks, isi=None):
    js = JAM + bundel(teks) + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + (isi or SKENARIO)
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
    if src['rules'].count('match /pengaturan/{id} {') != 1 or 'brankas' in src['rules'].split('match /pengaturan/{id} {')[1][:600]: g.append('rules disentuh — paket ini sengaja tanpa rules baru (pengaturan/titikKas sudah owner)')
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
    print('STATIS: %d lulus · %d gagal' % (ls, len(gs)))
    for x in gs: print('   ✗ ' + x)
    cad = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '..', '..', '..', '_privat', 'backup-batch-*.json')), key=os.path.basename)
    if cad and '--tanpa-asap' not in sys.argv:
        ha, ea = jalan(teks, ASAP.replace('__CAD__', open(cad[-1], encoding='utf-8').read()))
        if ha is None: print('ASAP DATA TOKO: JSC JATUH ' + ea[0][:600]); g = list(g) + ['asap']
        else:
            H = ha['hasil']; beres = not ha['galat'] and H['catat'] and not H['catat']['tolak'] and abs(H['catat']['selisih']) < 0.5
            print('ASAP DATA TOKO (%s, hari terakhir %s): %s — %s · galat %s' % (os.path.basename(cad[-1]), ha['akhir'], 'LULUS' if beres else 'GAGAL', json.dumps(H, ensure_ascii=False), json.dumps(ha['galat'], ensure_ascii=False)))
            if not beres: g = list(g) + ['asap']
    sys.exit(1 if g or gs else 0)
