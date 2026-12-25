#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_toko_jualan.py — LAYAR JUALAN TABLET "layar = toko" (owner 23–24 Des 2026): berkas layar ASLI (jual.js + toko-jualan.js) dijalankan di jsc TANPA peramban,
diketuk seperti orang yang jaga, dengan KOTAK PASIR (angka & nama CONTOH) uji_rak_inkremental.

Yang dipegang:
  · layar ini cuma pembungkus: nota yang tercatat = nota mesin Jual, SATU kali per ketukan SELESAI (ketuk dua kali tidak menggandakan), stok berkurang,
    uang kembalian = uang − total, dan tiap kiriman LOLOS penjaga kiriman Penjaga laci (akses.js) — tidak ada catatan yang tertahan
  · isi toko dari stok yang hidup: kotak = urutan wadah owner, yang habis tetap tampil tapi tidak bisa dijual, daftar lain = yang ada stoknya, paling laku duluan
  · jumlah lewat stok ditolak dengan sisa yang benar, keranjang tidak berubah
  · harga yang diketik hanya menebak barang yang harganya PERSIS segitu dan stoknya cukup
  · minta murah: hanya dalam jatah nego yang jaga, harga tidak pernah di bawah batasnya; total = harga pilihan, pas ke rupiahnya
  · ngutang: orang baru wajib bernama & ada batasnya; dalam batas langsung tercatat; lewat batas = tambah uang ATAU tanya owner (belanjaan diparkir, belum jadi
    nota); owner bilang boleh → dicatat dengan persetujuannya; owner bilang tidak → tidak bisa dicatat sebagai utang; uang yang sudah diketuk tidak hilang
  · salah catat: dalam batas menit owner batal sendiri, selain itu ditanyakan dan notanya tetap berlaku
  · saklar: bawaan MATI; owner tidak pernah dapat layar ini; layar sempit = tampilan lama; belanjaan sama di dua tampilan

    python3 alat-uji/uji_toko_jualan.py            → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_toko_jualan.py --kontrol  → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
"""
import os, re, sys, json
from concurrent.futures import ThreadPoolExecutor
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_wadah_bernama, uji_cache_chip_literan as C, uji_rak_inkremental as RI  # noqa: E402

TJ = 'baru/js/layar/toko-jualan.js'; TL = 'baru/js/layar/toko-jualan-logika.js'; TG = 'baru/js/layar/toko-gambar.js'; SL = 'baru/js/layar/sistem-logika.js'; BC = 'baru/js/layar/banding-catat-logika.js'
JL = 'baru/js/layar/jual.js'; APP = 'baru/js/app.js'; MN = 'baru/js/layar/menu.js'; HTML = 'baru/index.html'; CSS = 'baru/css/toko-jualan.css'
KJ = 'baru/js/layar/toko-kerja.js'; KL = 'baru/js/layar/toko-kerja-logika.js'   # owner 25 Des 2026: Meja uang & Gudang bergambar (isinya diuji uji_toko_kerja.py)
BERKAS = [TJ, TL, TG, SL, BC, JL, APP, MN, HTML, CSS, KJ, KL]
PENDUKUNG = ['baru/js/layar/tablet-logika.js', 'baru/js/layar/tutup-tablet-logika.js', 'baru/js/layar/masuk-tablet-logika.js']   # mesin yang dipanggil toko-kerja.js, belum ada di bundel dasar

# new Date() tanpa isi di jsc = jam sungguhan → ikut jam yang dikunci (batas menit batal nota, jawaban owner hari ini)
JAM_KUNCI = "Date = (function (D) { var K = class extends D { constructor() { if (arguments.length) super(...arguments); else super(D.now()); } }; K.now = function () { return __KINI; }; return K; })(Date);\n"

SKENARIO = RI.BANTU + r"""
var hasil = []; function cek(nama, ok, ket) { hasil.push({ nama: nama, ok: !!ok, ket: ket === undefined ? '' : (typeof ket === 'string' ? ket : JSON.stringify(ket)).slice(0, 700) }); }
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(JSON.stringify(KOTAK[n]))); });
setelSumber('cadangan', 'kotak pasir');
var PENJAGA = { jenis: 'aktif', peran: 'penjagaLaci', nama: 'Jaga Sore', uid: 'uid-uji-b', operatorId: 'o2' }; var _awas = ''; var _akun = PENJAGA; var _nyala = true; var kiriman = [];
var _nw = 0; var Wt = function () { return { tanggal: '2026-09-21', jam: '10:00', kini: new Date(Date.now()).toISOString(), idUnik: function () { _nw += 1; return 700000 + _nw; } }; };
var hakPenjaga = function () { return Object.assign({}, (ssAtur('peran').hak || {}).penjagaLaci || {}, { jatahNego: ngJatah(PENJAGA) }, { batasStaf: Object.assign({}, ssBatasStaf(), { sudah: 0 }) }); };
// tiap kiriman layar dinilai penjaga kiriman yang asli (akses.js), dengan akun orang yang jaga
tulisDokumen = (function (f) { return function (dok, hapus, o) { var D = (dok || []).map(function (x) { var l = dokDiCache(x.koleksi, x.data.id); return { koleksi: x.koleksi, data: x.data, ada: !!l, lama: l || null }; });
  var H = (hapus || []).map(function (x) { return { koleksi: x.koleksi, id: x.id, lama: dokDiCache(x.koleksi, x.id) }; });
  kiriman.push({ dok: dok || [], tolak: periksaKiriman(PENJAGA, D, H, hakPenjaga(), new Date(Date.now())).tolak || '' }); return f(dok, hapus, o); }; })(tulisDokumen);
var opsi = { akun: function () { return _akun; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, statusTeks: function () { return ''; }, statusAwas: function () { return _awas; }, statusRingkas: function () { return ''; },
  versiData: function () { return __versi; }, pemegang: function () { return null; }, bukaStok: null, layarToko: function () { return _nyala; }, simulasi: function () { return true; }, bolehMinta: function () { return { boleh: true }; } };
var akar = __akar(); var L_ = pasangLayarJual(akar, opsi); L_.keadaan.setel({ sekarang: new Date(Date.now()) }); if (L_.tampilkan) L_.tampilkan(true);
var S_ = function () { return L_.keadaan.baca(); }; var html = function () { return String(akar.__html || ''); }; var K = function (a, v) { return akar.__aksi[a]({ v: v === undefined ? '' : String(v) }); };
var judul = function () { var m = html().match(/<h1>([\s\S]*?)<\/h1>/); return m ? m[1].replace(/<[^>]*>/g, '').trim() : ''; }; var teks = function () { return html().replace(/<svg[\s\S]*?<\/svg>/g, ' ').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' '); };
var adaTombol = function (a, v) { return html().indexOf('data-aksi="' + a + '" data-v="' + (v === undefined ? '' : v) + '"') >= 0; };
var jual = function () { return cacheMentah('penjualan'); }; var jumlahNota = function () { return jual().filter(function (p) { return p.trxId && !p.dibatalkan; }).map(function (p) { return p.trxId; }).filter(function (x, i, a) { return a.indexOf(x) === i; }).length; };
var notaKini = function () { var n = S_().notaTerakhir; return n ? jual().filter(function (p) { return p.trxId === n.trxId; }) : []; };
var bersih = function () { S_().keranjang.length && K('tjBatalSemua'); K('tjUlang'); }; var uang = function (daftar) { daftar.forEach(function (n) { K('tjUang', n); }); };
var tulis = function (nama) { nama.split('').forEach(function (k) { K('tjHuruf', k); }); };
var aturPl = function (isi) { var r = susunAturPelanggan(isi, Wt()); if (r.dokumen) terapkanKeCache(r.dokumen); return r; };
var aturBatas = function (isi) { var r = susunBatasStaf(isi, Wt()); if (r.dokumen) terapkanKeCache(r.dokumen); return r; };
var potret = {}; var potretkan = function () { KOLEKSI.forEach(function (k) { potret[k.nama] = JSON.stringify(cacheMentah(k.cache)); }); }; var pulih = function () { KOLEKSI.forEach(function (k) { if (JSON.stringify(cacheMentah(k.cache)) !== potret[k.nama]) pasok(k.nama, JSON.parse(potret[k.nama])); }); K('tjBatalSemua'); K('tjUlang'); };
var blok = async function (nama, f) { try { await f(); } catch (e) { cek(nama + ': GALAT ' + String((e && e.message) || e), false, String((e && e.stack) || e)); } };

(async function () {
  await blok('A isi toko', async function () {
    cek('A1 layar toko tampil: depan toko', /class="tj /.test(html()) && judul() === 'Pembeli beli apa?', html().slice(0, 300));
    var T = tjSusun(susunRak(S_()), aturWadah().daftar, tjLaku(S_().sekarang)); var id = function (x) { return x.id; };
    cek('A2 kotak kayu = urutan wadah yang disetel owner', JSON.stringify(T.kotak.map(function (x) { return x.chip.kunci; })) === JSON.stringify(aturWadah().daftar.filter(function (w) { return T.kotak.some(function (x) { return x.chip.kunci === w; }); })) && T.kotak.length >= 3, T.kotak.map(id));
    cek('A3 kotak yang habis tetap tampil bertulisan HABIS', T.kotak.some(function (x) { return x.habis; }) && />HABIS</.test(html()), T.kotak.map(function (x) { return [x.id, x.sisa]; }));
    var h = T.kotak.filter(function (x) { return x.habis; })[0]; K('tjAmbil', h.id); cek('A4 mengetuk kotak habis: disuruh isi wadahnya / pilih yang lain, tidak masuk belanjaan', judul() === 'Berasnya habis' && /Isi dulu wadahnya/.test(teks()) && !S_().keranjang.length, teks()); K('tjUlang');
    cek('A5 karung & bungkusan: hanya yang ada stoknya', T.karung.length > 0 && T.bungkus.length > 0 && T.karung.concat(T.bungkus, T.buka, T.liter).every(function (x) { return !x.habis && x.sisa > 0 && x.harga > 0; }));
    var tiru = tjSusun({ literan: [], karung: [{ jalur: 'karung', kunci: 'X', nama: 'X', berat: 50, harga: 1000, sisa: 0 }, { jalur: 'karung', kunci: 'Y', nama: 'Y', berat: 50, harga: 1000, sisa: 2 }], kemasan: [] }, [], {}); cek('A5b karung yang stoknya nol tidak ditawarkan; tebakan tidak melebihi stok', tiru.karung.length === 1 && tiru.karung[0].chip.kunci === 'Y' && tjTebak(tiru, 2000).length === 1 && !tjTebak(tiru, 3000).length, tiru.karung);
    var urut = T.karung.map(function (x) { return x.laku.baru; }); cek('A6 paling laku 14 hari duluan', urut.every(function (n, i) { return !i || urut[i - 1] >= n; }) && T.karung[0].chip.kunci === 'NG', T.karung.map(function (x) { return [x.id, x.laku.baru]; }));
    var naik = function (d) { return d.every(function (x, i) { var y = d[i - 1]; return !i || y.kg < x.kg || (y.kg === x.kg && y.harga <= x.harga); }); };
    var sama = function (a, b) { return JSON.stringify(a.map(id).sort()) === JSON.stringify(b.map(id).sort()); };
    var acak = [[50, 790], [25, 395], [50, 670], [5, 105], [25, 385], [5, 73]].map(function (p, i) { return { id: 'a' + i, nama: 'A' + i, kg: p[0], harga: p[1] }; }); var jj = tjJajar(acak);
    cek('A9 satu halaman berjajar ukuran kecil → besar lalu murah → mahal; isinya tetap, daftar asal tidak diubah', JSON.stringify(jj.map(function (x) { return x.harga; })) === '[73,105,385,395,670,790]' && sama(jj, acak) && acak[0].harga === 790, jj);
    ['karung'].forEach(function (j) { K('tjDekat', j); var P0 = tjHalaman(T[j], 0).isi; var L = P0.slice().sort(function (a, b) { return a.kg - b.kg || a.harga - b.harga || a.nama.localeCompare(b.nama); }).map(id);
      var tampil = (html().match(/data-aksi="tjAmbil"[^>]*data-v="[^"]*"|data-v="[^"]*"[^>]*data-aksi="tjAmbil"/g) || []).map(function (s) { return /data-v="([^"]*)"/.exec(s)[1]; });
      cek('A9b layar ' + j + ': yang paling laku tetap di halaman pertama, jajarannya urut', tampil.length > 1 && naik(L.map(function (v) { return tjCari(T, v); })) && JSON.stringify(tampil) === JSON.stringify(L), { tampil: tampil, L: L }); K('tjKe', 'beras'); });
    cek('G1 karung terbuka & tertutup merek yang sama berlabel warna yang sama', ['Pamanukan · Royal', 'Kumala', 'Kembang Mekar · Grand', 'KM · Classic', 'Merek Baru'].every(function (n) { return karungBuka(n, '').indexOf('fill="' + warnaKarung(n) + '"') > 0; }));
    // satu merek = satu petak, lalu ukurannya; saringan jenis beras
    var bk = function (n, kg, harga, sisa) { return { jalur: 'kemasan', kunci: n + '|' + kg, nama: n, ukuranKg: kg, harga: harga, sisa: sisa }; };
    var TM = tjSusun({ literan: [], karung: [], kemasan: [bk('Mahal', 10, 210000, 1), bk('Murah', 20, 290000, 4), bk('Murah', 5, 73000, 4), bk('Murah', 25, 360000, 0), bk('Kosong', 50, 700000, 0)] }, [], {}); var M = tjMerek(TM);
    cek('E1 bungkusan satu petak per merek, termurah per kilo dulu; merek yang habis semua tidak tampil', JSON.stringify(M.map(function (m) { return m.nama; })) === '["Murah","Mahal"]', M);
    cek('E2 ukuran kecil → besar; yang habis tetap disebut tapi bukan yang ada', JSON.stringify(M[0].isi.map(function (x) { return [x.kg, x.habis]; })) === '[[5,false],[20,false],[25,true]]' && M[0].ada.length === 2, M[0]);
    var nm = ['IR64 A', 'IR64 B', 'IR64 C', 'Ketan Putih A', 'Pandan Wangi A', 'Entah']; var jd = function (n) { return tjJenisNama(n); }; var Z = tjSaring(nm, jd, 'IR64');
    cek('E3 pilihan jenis: Semua dulu, IR64, sisanya abjad, yang belum diisi paling belakang; banyaknya cocok; disaring', JSON.stringify(Z.pil) === JSON.stringify([['', 6], ['IR64', 3], ['Ketan Putih', 1], ['Pandan Wangi', 1], [JB_BELUM, 1]]) && Z.daftar.length === 3 && tjTeksJenis(JB_BELUM) === 'Lain-lain', Z);
    cek('E4 jenis yang tidak ada lagi = semua tampil; daftar pendek / satu jenis tidak disaring', tjSaring(nm, jd, 'IR42').daftar.length === 6 && !tjSaring(nm.slice(1, 5), jd, 'IR64').pil.length && !tjSaring(['IR64 1', 'IR64 2', 'IR64 3', 'IR64 4', 'IR64 5'], jd, '').pil.length);
    K('tjDekat', 'bungkus'); cek('E5 layar Bungkusan: mereknya, bukan tiap ukuran', judul() === 'Bungkusan yang mana?' && tjMerek(T).every(function (m) { return adaTombol('tjMerek', m.nama); }) && html().indexOf('data-aksi="tjAmbil"') < 0, teks());
    K('tjMerek', 'Hemat'); cek('E5b merek yang ukurannya cuma satu langsung ke jumlah; Mundur = daftar merek', judul() === 'Berapa bungkus?' && adaTombol('tjKe', 'dekat'), teks()); K('tjKe', 'dekat');
    var tambahK = function (kg, unit, harga) { var p = JSON.parse(JSON.stringify(KOTAK.produksiKemasan)); p.push({ id: 'pE' + kg, tanggal: '2026-09-11', namaProduk: 'Kembang', ukuranKemasan: kg, jumlahUnit: unit, hppPerUnit: harga - 6000, merkSumber: 'Tawon', kgDipakai: 0 }); pasok('produksiKemasan', p);
      pasok('katalogHargaKemasan', JSON.parse(JSON.stringify(KOTAK.katalogHargaKemasan)).filter(function (x) { return !(x.merk === 'Kembang' && Number(x.ukuran) === kg); }).concat([{ id: 'hmE' + kg, merk: 'Kembang', ukuran: kg, hargaPerUnit: harga }])); };
    tambahK(10, 3, 144000); K('tjUlang'); K('tjDekat', 'bungkus');
    K('tjMerek', 'Kembang'); cek('E6 ketuk Kembang → pilih ukuran', judul() === 'Kembang yang berapa kilo?' && adaTombol('tjAmbil', 'kemasan|Kembang|5') && adaTombol('tjAmbil', 'kemasan|Kembang|10'), teks());
    K('tjAmbil', 'kemasan|Kembang|10'); cek('E7 ukuran → jumlah; Mundur kembali ke ukurannya', judul() === 'Berapa bungkus?' && adaTombol('tjMerek', 'Kembang'), teks()); K('tjMerek', 'Kembang'); K('tjKe', 'dekat'); cek('E8 Mundur dari ukuran = daftar merek', judul() === 'Bungkusan yang mana?', judul());
    pasok('produksiKemasan', JSON.parse(JSON.stringify(KOTAK.produksiKemasan))); pasok('katalogHargaKemasan', JSON.parse(JSON.stringify(KOTAK.katalogHargaKemasan))); K('tjUlang');
    // Mundur dari jumlah ke rak barang itu sendiri, walau yang terakhir dibuka rak lain
    K('tjDekat', 'bungkus'); K('tjMerek', 'Hemat'); K('tjJumlah', 1); K('tjKe', 'beras'); K('tjDekat', 'karung'); K('tjAmbil', 'karung|NG|50'); K('tjJumlah', 1); K('tjMundurUang'); K('tjKe', 'uang'); K('tjMundurUang');
    cek('E9 karung dibatalkan, bungkusan sebelumnya dibatalkan juga: Mundur ke Bungkusan, bukan ke Karung', judul() === 'Berapa bungkus?' && adaTombol('tjDekat', 'bungkus') && !adaTombol('tjKe', 'dekat'), teks()); bersih();
    // Jual lama: yang habis di belakang, tapi TIDAK pindah waktu habisnya karena keranjang yang sedang diisi
    var kmUrut = function () { return (html().match(/data-k="km-[^"]*"/g) || []).filter(function (k) { return !/km-belah/.test(k); }).map(function (k) { return k.slice(11, -1); }).join('|'); };
    L_.keadaan.setel({ tjLama: true, jalur: 'kemasan' }); var u0 = kmUrut(); K('tjDekat', 'bungkus'); K('tjMerek', 'Hemat'); K('tjJumlah', 3); L_.keadaan.setel({ tjLama: true, jalur: 'kemasan' }); var u1 = kmUrut();
    cek('A11 Jual lama: barang terakhir masuk keranjang → kartunya diam di tempat', u0 === 'Hemat|Kembang' && u1 === u0 && /km-Hemat[\s\S]*?habis/.test(html()), [u0, u1]);
    bersih(); var pk = JSON.parse(JSON.stringify(KOTAK.produksiKemasan)); pk[1].jumlahUnit = 0; pasok('produksiKemasan', pk); L_.keadaan.setel({ tjLama: true, jalur: 'kemasan' }); var u2 = kmUrut();
    cek('A12 benar-benar habis & keranjang kosong → pindah ke belakang', u2 === 'Kembang|Hemat' || u2 === 'Kembang', u2); pasok('produksiKemasan', JSON.parse(JSON.stringify(KOTAK.produksiKemasan))); L_.keadaan.setel({ tjLama: false, jalur: 'sering' }); K('tjUlang');
    var hb = habisDiBelakang([{ n: 1, sisa: 0 }, { n: 2, sisa: 3 }, { n: 3, sisa: 0, tanpaBatas: true }, { n: 4, sisa: 0 }, { n: 5, sisa: 1 }], chipAda).map(function (x) { return x.n; }).join('');
    cek('A10 layar Jual lama: yang habis paling belakang, urutan lainnya tetap', hb === '23514', hb);
    _awas = 'TANPA INTERNET — angka dari simpanan perangkat, catatan mengantre'; K('tjUlang'); cek('A8 internet mati: kalimat biasa, tetap bisa jualan', /Internet mati\. Tetap bisa jualan/.test(teks()) && !/mengantre/.test(teks()) && judul() === 'Pembeli beli apa?', teks().slice(0, 200));
    _awas = '1 DITOLAK server'; K('tjUlang'); cek('A8b sebab lain tetap tampil apa adanya', /1 DITOLAK server/.test(teks()), teks().slice(0, 200)); _awas = ''; K('tjUlang');
    var P = Array.from({ length: 25 }, function (_, i) { return i; }); cek('A7 halaman 11 + lain; barang ke-12 tidak disembunyikan; tidak ada yang hilang', tjHalaman(P, 0).isi.length === 11 && tjHalaman(P, 0).lain === 14 && tjHalaman(P, 2).isi.length === 3 && tjHalaman(P.slice(0, 12), 0).lain === 0
      && [0, 1, 2].reduce(function (a, i) { return a.concat(tjHalaman(P, i).isi); }, []).length === 25);
  });
  await blok('B jual tunai', async function () {
    K('tjDekat', 'bungkus'); cek('B1 rak bungkusan', judul() === 'Bungkusan yang mana?' && adaTombol('tjMerek', 'Kembang'), teks()); K('tjAmbil', 'kemasan|Kembang|5'); cek('B2 halaman jumlah', judul() === 'Berapa bungkus?', judul());
    var sisa = maksUntuk(tjCari(tjSusun(susunRak(S_()), aturWadah().daftar, {}), 'kemasan|Kembang|5').chip); K('tjLain'); String(sisa + 1).split('').forEach(function (k) { K('tjTuts', k); }); K('tjPakaiLain');
    cek('B3 lewat stok: ditolak dengan sisa yang benar, belanjaan tetap kosong', judul() === 'Berasnya kurang' && teks().indexOf('Tinggal ' + sisa + ' bungkus') >= 0 && !S_().keranjang.length, teks()); K('tjKe', 'jumlah');
    K('tjJumlah', 2); var b = S_().keranjang[0]; cek('B4 masuk belanjaan lewat mesin Jual, pindah ke halaman uang', b && b.trx.jenis === 'kemasan' && b.trx.jumlahUnit === 2 && b.trx.hargaTotal === 144000 && judul() === 'Pembeli kasih uang berapa?', b);
    uang([100000]); await K('tjSelesai'); cek('B5 uang kurang: tidak dicatat, disebut kurangnya', judul() === 'Uangnya kurang' && /Rp44\.000/.test(teks()), teks()); K('tjKe', 'uang'); cek('B6 lembaran yang sudah diketuk tidak hilang', S_().uang === 100000 && /1×/.test(teks()), S_().uang);
    uang([50000]); cek('B7 kembalian tampil sebelum dicatat', /Kembalian Rp6\.000/.test(teks()), teks()); var n0 = jumlahNota(), k0 = kiriman.length; var p1 = K('tjSelesai'), p2 = K('tjSelesai'); await p1; await p2; var n = notaKini();
    cek('B8 SELESAI diketuk dua kali = SATU nota', jumlahNota() === n0 + 1 && n.length === 1 && n[0].caraBayar === 'Tunai' && n[0].hargaTotal === 144000, [n0, jumlahNota(), n]);
    cek('B9 halaman kembalian: Rp6.000 = 5.000 + 1.000', judul() === 'Sudah tercatat' && /Kasih kembalian Rp6\.000/.test(teks()) && /5\.000 1\.000/.test(teks()), teks());
    cek('B10 kirimannya lolos penjaga kiriman Penjaga laci', kiriman.length > k0 && !kiriman.slice(k0).some(function (x) { return x.tolak; }), kiriman.slice(k0).map(function (x) { return x.tolak; })); K('tjUlang');
    cek('B11 pembeli berikutnya: belanjaan & uang kosong, stok berkurang 2', !S_().keranjang.length && !S_().uang && maksUntuk(tjCari(tjSusun(susunRak(S_()), aturWadah().daftar, {}), 'kemasan|Kembang|5').chip) === sisa - 2);
  });
  await blok('C mundur, tambah, QRIS', async function () {
    K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 5); K('tjKe', 'beras'); cek('C1 + Beras: judulnya menambah, ada tombol batal', judul() === 'Tambah beras apa?' && adaTombol('tjTanyaBatal')); K('tjDekat', 'karung'); K('tjAmbil', 'karung|NG|50'); K('tjJumlah', 1);
    cek('C2 dua barang di struk', S_().keranjang.length === 2 && /IR64 Apex × 5 liter/.test(teks()) && /NG 50 kg × 1/.test(teks()), teks()); K('tjMundurUang'); cek('C3 Mundur = barang terakhir keluar, kembali ke jumlahnya', S_().keranjang.length === 1 && judul() === 'Berapa karung?', judul());
    K('tjKe', 'uang'); K('tjKe', 'qris'); cek('C4 QRIS: sebutkan angka yang harus dilihat di HP pembeli', judul() === 'Bayar pakai HP' && /Rp60\.000/.test(teks()), teks()); var n0 = jumlahNota(); await K('tjQrisJadi'); cek('C5 tercatat QRIS', jumlahNota() === n0 + 1 && notaKini()[0].caraBayar === 'QRIS' && judul() === 'Sudah tercatat' && !/kembalian/i.test(teks()), teks());
    K('tjUlang'); K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 1); K('tjTanyaBatal'); cek('C6 batal ditanya dulu', S_().keranjang.length === 1 && /Batalkan semua/.test(judul())); K('tjBatalSemua'); cek('C7 dibatalkan: tidak ada yang tercatat', !S_().keranjang.length && jumlahNota() === n0 + 1);
    K('tjDekat', 'karung'); K('tjAmbil', 'karung|NG|50'); K('tjLain'); ['1', ',', '3'].forEach(function (k) { K('tjTuts', k); }); K('tjPakaiLain'); cek('C8 karung 1,3 ditolak (utuh atau setengah)', !S_().keranjang.length && judul() === 'Tidak bisa', judul()); bersih();
  });
  await blok('P nota layar toko = nota layar lama', async function () {
    potretkan();
    // penjualan yang sama lewat dua layar dari keadaan toko yang SAMA → dokumen yang dikirim harus sama persis (harga, modal FIFO, stok, kantong, bon), kecuali nomor & jamnya
    var bersihkan = function (x) { var nomor = {}; return JSON.stringify(x, function (k, v) { if (/^(id|trxId|grupNota|jam|diubahPada|waktu|takaranId)$/.test(k) && v !== null && v !== undefined && v !== '') { var t = k + ':' + v; if (!nomor[t]) nomor[t] = k + '#' + (Object.keys(nomor).length + 1); return k === 'jam' || k === 'diubahPada' || k === 'waktu' ? k : nomor[t]; } return v; }).replace(/ id \d{10,}(\.\d+)?/g, ' id #'); };
    var X = function (a, o) { return akar.__aksi[a](o || {}); };
    var JUALAN = [['literan 5 L tunai', [['literan', 'IR64 Apex', '', 5]]], ['karung 1', [['karung', 'NG', '50', 1]]], ['karung setengah', [['karung', 'NG', '50', 0.5]]], ['karung 1½', [['karung', 'NG', '50', 1.5]]], ['bungkus 2', [['kemasan', 'Kembang|5', '', 2]]], ['tiga macam sekaligus', [['literan', 'IR64 Apex', '', 1.5], ['karung', 'NG', '50', 1], ['kemasan', 'Kembang|5', '', 1]]], ['bernama', [['literan', 'IR64 Apex', '', 3]], 'Bu Contoh'], ['QRIS', [['literan', 'IR64 Apex', '', 2]], '', 'QRIS']];
    for (var i = 0; i < JUALAN.length; i += 1) { var u = JUALAN[i]; var id = function (b) { return b[0] + '|' + b[1] + (b[2] ? '|' + b[2] : ''); };
      pulih(); _nyala = true; u[1].forEach(function (b) { K('tjAmbil', id(b)); K('tjJumlah', b[3]); }); if (u[2]) { K('tjNama'); K('tjOrang', u[2]); } var totalToko = hitungTagihan(S_()).total; var k0 = kiriman.length; if (u[3]) { K('tjKe', 'qris'); await K('tjQrisJadi'); } else { K('tjPas'); await K('tjSelesai'); } var A = kiriman.slice(k0).map(function (k) { return k.dok; }); var jA = judul();
      pulih(); _nyala = false; if (u[2]) X('pilihPelanggan', { nama: u[2] }); u[1].forEach(function (b) { X('chip', { jalur: b[0], kunci: b[1], berat: b[2] }); X('preset', { n: String(b[3]) }); }); if (u[3]) X('cara', { cara: u[3] }); else X('uangPas'); k0 = kiriman.length; await X('catatNota'); var B = kiriman.slice(k0).map(function (k) { return k.dok; }); _nyala = true;
      var a = bersihkan(A), b2 = bersihkan(B), c = 0; while (c < a.length && a[c] === b2[c]) c += 1; cek('P' + (i + 1) + ' ' + u[0] + ': dokumennya sama dengan layar lama', A.length > 0 && A[0].length > 0 && jA === 'Sudah tercatat' && a === b2, [jA, A.length, B.length, a.slice(Math.max(0, c - 160), c + 120), b2.slice(Math.max(0, c - 60), c + 120)]);
      if (i === 2) cek('P3b harga ½ karung di tombol = yang ditagih', tjBulat(0.5 * tjCari(tjSusun(susunRak(S_()), aturWadah().daftar, {}), 'karung|NG|50').harga) === totalToko, totalToko); }
    pulih();
  });
  await blok('N nama pembeli untuk nota tunai', async function () {
    K('tjDekat', 'karung'); K('tjAmbil', 'karung|NG|50'); cek('N0 setengah karung ada di pilihan utama', adaTombol('tjJumlah', '0.5') && adaTombol('tjJumlah', '1.5')); K('tjJumlah', 1); K('tjPas'); K('tjNama');
    cek('N1 halaman memilih pembeli, bukan ngutang', judul() === 'Siapa pembelinya?' && !/Utang/.test(teks()), teks()); cek('N2 uang pas dihitung ulang karena harganya bisa ikut pembeli', S_().uang === 0); K('tjOrang', 'Bu Contoh');
    cek('N3 kembali ke halaman uang dengan namanya', judul() === 'Pembeli kasih uang berapa?' && /Pembeli: Bu Contoh/.test(teks()) && adaTombol('tjNama') && /Ganti nama/.test(teks()), teks()); K('tjPas'); await K('tjSelesai'); var n = notaKini();
    cek('N4 tercatat tunai atas namanya', n.length === 1 && n[0].caraBayar === 'Tunai' && n[0].namaPelanggan === 'Bu Contoh', n); K('tjUlang'); cek('N5 pembeli berikutnya tanpa nama', !S_().pelanggan);
    K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 1); K('tjNama'); K('tjOrangLain'); tulis('IBU COBA'); K('tjPakaiNama'); cek('N6 nama baru untuk nota tunai: kembali ke uang, bukan ke halaman utang', judul() === 'Pembeli kasih uang berapa?' && !!S_().pelanggan, [judul(), S_().pelanggan]);
    K('tjNama'); K('tjKe', 'uang'); cek('N7 ganti nama lalu mundur = tanpa nama', !S_().pelanggan && judul() === 'Pembeli kasih uang berapa?'); K('tjNgutang'); cek('N8 ngutang tetap ke halaman ngutang', judul() === 'Siapa yang ngutang?', judul()); bersih();
    var T = tjSusun(susunRak(S_()), aturWadah().daftar, tjLaku(S_().sekarang)); var hs = tjBulat(0.5 * tjCari(T, 'karung|NG|50').harga); cek('N9 ketik harga setengah karung → ditebak', tjTebak(T, hs).some(function (c) { return c.x.id === 'karung|NG|50' && c.q === 0.5; }), [hs, tjTebak(T, hs).map(function (c) { return [c.x.id, c.q]; })]);
    K('tjPergi', 'meja'); K('tkMeja', 'kabari'); cek('N10 Kabari owner: pesan cepat & pintu ke obrolan', adaTombol('tkKabar', 'Beras mau habis') && /data-lonceng="obrolan"/.test(html())); K('tjKe', 'meja'); K('tjPergi', 'jual'); pulih();
  });
  await blok('Y karyawan giliran', async function () {
    _akun = { jenis: 'aktif', peran: 'karyawan', nama: 'Jaga Pagi', uid: 'uid-uji-c', operatorId: 'o3' }; potretkan(); var n0 = jumlahNota(); K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 2); K('tjPas'); await K('tjSelesai');
    cek('Y1 karyawan bisa jualan tunai sendiri', judul() === 'Sudah tercatat' && jumlahNota() === n0 + 1, [judul(), S_().kabar]); K('tjUlang'); K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 1); K('tjNgutang');
    cek('Y2 karyawan yang belum boleh memberi utang: disuruh bayar dulu, tidak buntu', judul() === 'Harus bayar dulu' ? adaTombol('tjKe', 'uang') : judul() === 'Siapa yang ngutang?', judul()); pulih(); _akun = PENJAGA;
  });
  await blok('D ketik harga', async function () {
    var T = tjSusun(susunRak(S_()), aturWadah().daftar, tjLaku(S_().sekarang)); var a = tjTebak(T, 144000); cek('D1 144.000 → Kembang 5 kg × 2', a.length >= 1 && a[0].x.id === 'kemasan|Kembang|5' && a[0].q === 2, a.map(function (c) { return [c.x.id, c.q]; }));
    cek('D2 tiap tebakan harganya persis & stoknya cukup, tidak ada yang habis', [36000, 60000, 72000, 650000, 144000, 6000].every(function (n) { return tjTebak(T, n).every(function (c) { return tjBulat(c.x.harga * c.q) === n && c.q <= c.x.sisa && !c.x.habis; }); }));
    K('tjKetik'); '100000'.split('').forEach(function (k) { K('tjTuts', k); }); K('tjPakaiHarga'); cek('D2b papan harga di tebakan = harga seliter seperti di depan toko, jumlahnya di tulisan', !/>[\d,½]+ L</.test(html()) && (!tjTebak(T, 60000).length || (function () { K('tjKetik'); '60000'.split('').forEach(function (k) { K('tjTuts', k); }); K('tjPakaiHarga'); return />12\.000</.test(html()) && /5 liter/.test(teks()); })()), teks()); K('tjKe', 'beras');
    K('tjKetik'); '7'.split('').forEach(function (k) { K('tjTuts', k); }); K('tjPakaiHarga'); cek('D3 harga yang tidak ada: dibilang tidak ada, ada jalan pilih dari toko', /Tidak ada beras yang pas Rp7/.test(judul()) && adaTombol('tjKe', 'beras'), judul());
    K('tjKetik'); ['1', '4', '4', '000'].forEach(function (k) { K('tjTuts', k); }); K('tjPakaiHarga'); K('tjCalon', 'kemasan|Kembang|5#2'); cek('D4 tebakan diketuk → langsung ke uang', judul() === 'Pembeli kasih uang berapa?' && S_().keranjang[0].trx.jumlahUnit === 2); bersih();
  });
  await blok('E minta murah', async function () {
    K('tjDekat', 'karung'); K('tjAmbil', 'karung|NG|50'); K('tjJumlah', 2); K('tjMintaMurah'); var t0 = S_().keranjang[0].trx; var M = tjMurah(S_().keranjang, PENJAGA); var batas = ngBatas(t0.hargaAsli, ngModalSatuan(t0), ngJatah(PENJAGA), ngAtur().langkah);
    cek('E1 ada pilihan potongan & semuanya di dalam jatah yang jaga', M.pilihan.length > 0 && M.pilihan.every(function (n) { return (M.asli - n) / 2 >= batas; }) && M.pilihan.length <= 4, [M, batas]); cek('E2 modal & batas tidak ditulis di layar', teks().indexOf(String(ngModalSatuan(t0))) < 0 && !/modal/i.test(teks()), teks());
    cek('E2b potongan yang tidak ditawarkan ditolak', tjBagiPotongan(S_().keranjang, 750, PENJAGA) === null); var n = M.pilihan[M.pilihan.length - 1]; K('tjKurangi', n); var t = S_().keranjang[0].trx; cek('E3 total = harga pilihan, pas ke rupiahnya; tercatat sebagai nego dalam jatah', hitungTagihan(S_()).total === M.asli - n && t.nego === true && t.negoStatus === 'jatah' && !S_().negoMinta && t.hargaTotal / 2 >= batas, [t, M.asli - n]);
    var k0 = kiriman.length; K('tjPas'); await K('tjSelesai'); cek('E4 tercatat & lolos penjaga kiriman', notaKini()[0].hargaTotal === M.asli - n && !kiriman.slice(k0).some(function (x) { return x.tolak; }), [notaKini(), kiriman.slice(k0).map(function (x) { return x.tolak; })]); K('tjUlang');
    // potongan yang tidak habis dibagi jumlahnya: 3 karung dikurangi 1.000 = pecahan per karung → harga baris pas
    K('tjDekat', 'karung'); K('tjAmbil', 'karung|NG|50'); K('tjJumlah', 3); K('tjMintaMurah'); var M3 = tjMurah(S_().keranjang, PENJAGA); var n3 = M3.pilihan.filter(function (x) { return x % 3; })[0]; K('tjKurangi', n3); var t3 = S_().keranjang[0].trx; cek('E5 potongan yang tidak habis dibagi 3 karung: total turun tepat segitu', n3 > 0 && hitungTagihan(S_()).total === M3.asli - n3 && t3.hargaTotal === M3.asli - n3, [M3, n3, t3]);
    k0 = kiriman.length; K('tjPas'); await K('tjSelesai'); cek('E6 baris berharga pas lolos penjaga kiriman', judul() === 'Sudah tercatat' && kiriman.length > k0 && !kiriman.slice(k0).some(function (x) { return x.tolak; }), [judul(), kiriman.slice(k0).map(function (x) { return x.tolak; })]); K('tjUlang');
    K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 5); K('tjMintaMurah'); if (tjMurah(S_().keranjang, PENJAGA).pilihan.length) { K('tjKurangi', tjMurah(S_().keranjang, PENJAGA).pilihan[0]); } else K('tjKe', 'uang'); K('tjKe', 'beras'); K('tjDekat', 'bungkus'); K('tjAmbil', 'kemasan|Kembang|5'); K('tjJumlah', 1);
    cek('E7 barang ditambah → potongan lama lepas, harga kembali ke katalog', S_().keranjang.every(function (b) { return !b.trx.nego && b.trx.hargaSatuan === b.trx.hargaAsli; }), S_().keranjang.map(function (b) { return [b.trx.nego, b.trx.hargaSatuan, b.trx.hargaAsli]; })); bersih();
    var nol = { jatah: { owner: 100, penjagaLaci: 0, karyawan: 0 }, jatahAkun: {}, langkah: 500, bawahModal: [] }; K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 5); cek('E8 jatah 0 → tidak ada pilihan sama sekali; potongan yang tidak ditawarkan ditolak', !tjMurah(S_().keranjang, PENJAGA, nol).pilihan.length && tjBagiPotongan(S_().keranjang, 99999, PENJAGA) === null); bersih();
  });
  await blok('F ngutang', async function () {
    aturPl({ batasOrangBaru: '100000' }); K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 5); K('tjNgutang'); cek('F1 ditanya siapa', judul() === 'Siapa yang ngutang?'); K('tjOrangLain'); tulis('B'); await K('tjPakaiNama'); cek('F2 nama tidak jelas ditolak', judul() === 'Namanya belum jelas' && !S_().pelanggan, judul()); K('tjKe', 'namaBaru');
    K('tjHuruf', 'Hapus'); K('tjHuruf', 'Bu'); tulis('CONTOH'); cek('F3 ejaan rapi', S_().tj.nama === 'Bu Contoh', S_().tj.nama); K('tjPakaiNama'); cek('F4 dalam batas orang baru: boleh, batasnya disebut', judul() === 'Boleh ngutang' && /Rp60\.000/.test(teks()) && /Paling banyak Rp100\.000/.test(teks()), teks());
    var k0 = kiriman.length, n0 = jumlahNota(); await K('tjCatatUtang'); cek('F5 utang tercatat atas namanya & lolos penjaga kiriman', jumlahNota() === n0 + 1 && notaKini()[0].caraBayar === 'Kredit' && notaKini()[0].namaPelanggan === 'Bu Contoh' && !kiriman.slice(k0).some(function (x) { return x.tolak; }) && /Utang Rp60\.000/.test(teks()), [notaKini(), kiriman.slice(k0).map(function (x) { return x.tolak; })]);
    K('tjUlang'); K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 5); uang([10000]); K('tjNgutang'); K('tjOrang', 'Bu Contoh'); cek('F6 lewat batas: disuruh tambah uang sebesar kelebihannya; uang yang sudah diketuk tetap', judul() === 'Utangnya lewat batas' && /harus tambah uang Rp10\.000/.test(teks()) && /Utang lamanya Rp60\.000/.test(teks()) && S_().uang === 10000, [teks(), S_().uang]);
    n0 = jumlahNota(); await K('tjCatatUtang'); cek('F7 dipaksa mencatat: tetap ditolak mesin', jumlahNota() === n0 && judul() === 'Belum tercatat', judul()); K('tjKe', 'uang'); cek('F8 uangnya masih ada', S_().uang === 10000, S_().uang);
    uang([10000]); K('tjNgutang'); cek('F9 ditambah Rp10.000: sekarang boleh', judul() === 'Boleh ngutang' && /Rp40\.000/.test(teks()), teks()); K('tjMundurUang'); bersih();
  });
  await blok('G tanya owner', async function () {
    aturPl({ batasOrangBaru: '0' }); var mulai = async function (nama) { K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 5); K('tjNgutang'); K('tjOrangLain'); K('tjHuruf', 'Pak'); tulis(nama); K('tjPakaiNama'); };
    await mulai('SATU'); cek('G1 belum ada batas: harus bayar dulu, tapi ada jalan tanya owner', judul() === 'Belum boleh ngutang' && adaTombol('tjTanyaBon') && /belum bisa ngutang/i.test(teks()), teks()); var n0 = jumlahNota(), k0 = kiriman.length; await K('tjTanyaBon');
    var m = cacheMentah('persetujuan').slice(-1)[0]; cek('G2 permintaan terkirim & lolos penjaga; belanjaan diparkir, BUKAN nota', judul() === 'Sudah ditanyakan' && m && m.status === 'menunggu' && Math.round(m.nominal) === 60000 && jumlahNota() === n0 && S_().antrean.length === 1 && !S_().keranjang.length && !kiriman.slice(k0).some(function (x) { return x.tolak; }), [judul(), m, kiriman.slice(k0).map(function (x) { return x.tolak; })]);
    K('tjUlang'); cek('G3 bisa melayani pembeli lain, tandanya di atas', judul() === 'Pembeli beli apa?' && /Menunggu owner \(1\)/.test(teks()), teks()); K('tjTunggu'); cek('G4 belum dijawab: berasnya jangan dibawa', judul() === 'Menunggu owner' && /jangan dibawa dulu/.test(teks()) && !adaTombol('tjJalankan', S_().antrean[0].id));
    var ya = susunPutusPersetujuan(m.id, true, '', Wt()); cek('G5a owner bisa menyetujui permintaannya', !!ya.dokumen, ya); terapkanKeCache(ya.dokumen || []); K('tjUlang'); cek('G5 sesudah owner menjawab, layar bilang sudah dijawab', /Owner sudah jawab/.test(teks()), teks()); K('tjTunggu'); cek('G6 BOLEH', judul() === 'Owner bilang BOLEH'); var id = S_().antrean[0].id; await K('tjJalankan', id);
    cek('G7 dicatat dengan persetujuannya; antrean kosong', jumlahNota() === n0 + 1 && notaKini()[0].caraBayar === 'Kredit' && String(notaKini()[0].kreditSetujuId || '') === String(m.id) && !S_().antrean.length, [notaKini()[0], S_().antrean.length]); K('tjUlang');
    await mulai('DUA'); await K('tjTanyaBon'); var m2 = cacheMentah('persetujuan').filter(function (x) { return x.pelanggan === 'Pak Dua'; })[0]; var tdk = susunPutusPersetujuan(m2.id, false, 'Belum kenal', Wt()); cek('G8a owner bisa menolaknya', !!tdk.dokumen, [m2, tdk]); terapkanKeCache(tdk.dokumen || []); K('tjTunggu'); cek('G8 TIDAK: alasannya ditulis, tidak ada tombol catat utang', judul() === 'Owner bilang TIDAK' && /Belum kenal/.test(teks()) && !/CATAT UTANG/.test(teks()), teks());
    n0 = jumlahNota(); K('tjBayarSaja', S_().antrean[0].id); cek('G9 bayar saja: belanjaannya kembali, namanya lepas, uang mulai dari nol', judul() === 'Pembeli kasih uang berapa?' && S_().keranjang.length === 1 && !S_().pelanggan && !S_().uang); K('tjPas'); await K('tjSelesai'); cek('G10 tercatat tunai', jumlahNota() === n0 + 1 && notaKini()[0].caraBayar === 'Tunai'); K('tjUlang');
  });
  await blok('H salah catat', async function () {
    var jualSatu = async function () { K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 1); K('tjPas'); await K('tjSelesai'); }; aturBatas({ batalMenit: '10' }); await jualSatu(); notaKini().forEach(function (p) { terapkanKeCache([{ koleksi: 'penjualan', data: Object.assign({}, p, { olehUid: PENJAGA.uid }) }]); });
    var trx = S_().notaTerakhir.trxId; var batal = function () { return jual().filter(function (p) { return p.trxId === trx; }).every(function (p) { return p.dibatalkan; }); }; K('tjTanyaBatalNota'); cek('H1 dalam batas: ditanya sekali lagi, menyebut uang yang dikembalikan', judul() === 'Batalkan nota ini?' && /Kembalikan uang pembeli Rp12\.000/.test(teks()) && !batal(), teks());
    await K('tjBatalNota', 'ya'); cek('H2 batal & owner dikabari', judul() === 'Dibatalkan' && batal() && cacheMentah('persetujuan').some(function (p) { return p.jenis === 'batalNota'; }), [judul(), batal()]); K('tjUlang');
    await jualSatu(); trx = S_().notaTerakhir.trxId; K('tjTanyaBatalNota'); cek('H3 di luar batas (bukan buatan tablet ini): harus tanya owner', judul() === 'Harus tanya owner' && adaTombol('tjBatalNota', 'tanya'), judul()); await K('tjBatalNota', 'tanya'); cek('H4 ditanyakan; notanya tetap berlaku', judul() === 'Sudah ditanyakan' && !batal() && /jangan dikembalikan dulu/.test(teks()), teks()); K('tjUlang');
    await jualSatu(); trx = S_().notaTerakhir.trxId; K('tjTanyaBatalNota'); await K('tjBatalNota', 'ya'); cek('H5 batasnya lewat tepat sebelum diketuk: yang dilaporkan keadaan notanya (cuma ditanyakan), uang tidak disuruh dikembalikan', !batal() && judul() === 'Sudah ditanyakan' && !/Kembalikan uangnya/.test(teks()), teks()); K('tjUlang');
  });
  await blok('I dua tampilan', async function () {
    K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 2); K('tjPergi', 'meja'); cek('I1 Meja uang: enam pekerjaan', ['bayarUtang', 'laci', 'nota', 'balikin', 'kabari', 'tutup'].every(function (v) { return adaTombol('tkMeja', v); })); K('tkMeja', 'lain'); K('tkLama', 'jual'); cek('I2 Kerjaan lain → tampilan lama, belanjaan tetap', !/class="tj /.test(html()) && S_().keranjang.length === 1 && /data-aksi="tjKembali"/.test(html())); K('tjKembali');
    cek('I3 kembali ke layar toko dengan belanjaan yang sama', /class="tj /.test(html()) && S_().keranjang.length === 1); bersih(); _nyala = false; L_.keadaan.setel({}); cek('I4 saklar mati: tampilan lama, tanpa tombol ke layar toko', !/class="tj /.test(html()) && !/tjKembali/.test(html())); _nyala = true; __lebar.matches = false; L_.keadaan.setel({}); cek('I5 layar sempit / berdiri: tampilan lama', !/class="tj /.test(html())); __lebar.matches = true; L_.keadaan.setel({});
    K('tjPergi', 'gudang'); cek('I6 Gudang: kotak yang habis bertanda ISI!', judul() === 'Isi wadah yang mana?' && /ISI!/.test(html()));
    cek('I7 saklar bawaan mati; nyala hanya sesudah owner menyetel', ssLayarToko() === false && (function () { var r = susunLayarToko(true, Wt()); terapkanKeCache(r.dokumen); return ssLayarToko() === true; })() && (function () { terapkanKeCache(susunLayarToko(false, Wt()).dokumen); return ssLayarToko() === false; })());
    cek('I8 nama berisi tanda kurung sudut tidak jadi markup', tjInisial('<b>') !== '' && typeof kotakKayu === 'function' && kotakKayu('<img src=x>', 0.5, '1').indexOf('<img') < 0);
  });
  cek('Z semua kiriman layar ini lolos penjaga kiriman', kiriman.length > 8 && !kiriman.some(function (x) { return x.tolak; }), kiriman.filter(function (x) { return x.tolak; }).map(function (x) { return x.tolak; }));
  print(JSON.stringify({ hasil: hasil }));
})();
"""


def baca_semua(): return {p: open(os.path.join(AKAR, p), encoding='utf-8').read() for p in BERKAS}


def sendiri(teks):
    """Modul dalam lingkupnya sendiri (nama pribadinya boleh sama dengan modul lain); yang diekspor jadi global."""
    n = re.findall(r'^export\s+(?:async\s+)?(?:const|let|function)\s+(\w+)', teks, flags=re.M)
    return '\nvar %s; (function () {\n%s\n%s\n})();\n' % (', '.join('__x_' + x for x in n), bundel_baru.polos(teks), ' '.join('__x_%s = %s;' % (x, x) for x in n)) + ' '.join('var %s = __x_%s;' % (x, x) for x in n) + '\n'


def susun(t, skenario=None):
    """Bundel layar Jual tiruan (uji_cache_chip_literan) + layar toko ASLI. Isi berkas dari t (kontrol mengubahnya di sana, bukan di disk)."""
    js, lay, _ = C.bundel()
    for p in (SL, BC):   # belum ada di bundel dasar
        assert '// ===== ' + p + ' =====' not in js, p + ' sudah dibundel: kontrol tidak akan sampai'
        js += '\n// ===== ' + p + ' =====\n' + bundel_baru.polos(t[p])
    js += ''.join(sendiri(open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in PENDUKUNG) + ''.join(sendiri(t[p]) for p in (TG, TL, KL))
    polos = lambda x: bundel_baru.polos(re.sub(r"^import\s[^;]*;.*$", '', x, flags=re.M)); badan = ''
    for p, nama in ((KJ, 'buatTokoKerja'), (TJ, 'buatTokoJualan')):
        asli = open(os.path.join(AKAR, p), encoding='utf-8').read(); b = C.bungkus(p, nama, '')
        if t[p] != asli:   # C.bungkus membaca disk → badan modulnya diganti salinan yang dirusak
            assert polos(asli) in b; b = b.replace(polos(asli), polos(t[p]))
        badan += b
    lay = re.sub(r"var buatTokoJualan = function \(\) \{.*\};\n", '', lay)   # tiruannya dilepas: yang asli dipakai
    asliJ = open(os.path.join(AKAR, JL), encoding='utf-8').read()
    if t[JL] != asliJ:
        assert polos(asliJ) in lay; lay = lay.replace(polos(asliJ), polos(t[JL]))
    lay = badan + lay
    lay = lay.replace("var bukanOwner = function () { return false; };", "var bukanOwner = function (a) { return !!a && a.jenis !== 'owner'; };")
    for lama, baru in (("var bolehMintaOwner = function () { return ''; };", "var bolehMintaOwner = function () { return { boleh: true, kalimat: '' }; };"), ("var hakAkun = function () { return ''; };", "var hakAkun = function () { return 'owner'; };")):
        assert lama in lay, lama; lay = lay.replace(lama, baru)
    lay = lay.replace("var setTimeout = function () { return 0; };", "var setTimeout = function (f, ms) { if (!ms) Promise.resolve().then(f); return 0; };")
    return ("var __lebar = { matches: true }; var matchMedia = function () { return __lebar; };\n" + RI.JAM_TETAP + JAM_KUNCI + js + C.PROKSI + lay + '\nvar KOTAK = ' + json.dumps(RI.KOTAK) + ';\n' + (skenario or SKENARIO))


def periksa_statis(t):
    h = []
    def ok(nama, benar, ket=''): h.append({'nama': 'pasang: ' + nama, 'ok': bool(benar), 'ket': ket})
    ok('app.js: layar toko hanya untuk akun aktif bukan-owner saat saklar owner nyala; ?toko & ?sebagai hanya di mode cadangan', "layarToko: () => { if (q.get('cadangan')) return q.get('toko') === '1'; const a = akunKini(); return !!a && a.jenis !== 'owner' && bisaBekerja(a) && ssLayarToko(); }" in t[APP] and "const p = q.get('cadangan') ? String(q.get('sebagai') || '') : '';" in t[APP])
    ok('Jual lama: habis di belakang di Kemasan, Karung & rak biasa (Sering tetap paling laku); saringan jenis di atas Cek wadah', 'L.habisDiBelakang(kelompok, (g) => g.daftar.some(ada1))' in t[JL] and "s.jalur === 'karung' ? Object.assign(g, { daftar: L.habisDiBelakang(g.daftar, ada1) })" in t[JL] and "s.jalur === 'sering' ? daftarJ : L.habisDiBelakang(daftarJ, ada1)" in t[JL] and '${barisJenis}${tombolCek}' in t[JL])
    ok('kartu halaman "Yang lain" seukuran halaman pertama (3 baris tetap)', re.search(r'\.tj \.tj-rak \{[^}]*grid-template-rows: repeat\(3,', t[CSS]))
    ok('Menu owner punya saklarnya', 'data-aksi="layarTokoPutar"' in t[MN] and 'S.susunLayarToko(' in t[MN])
    ok('tombol pulang: ada di index.html, disegarkan tiap pindah layar, hilang saat saklar mati', 'id="pulangToko" class="tj-pulang" hidden' in t[HTML] and "pulangToko.hidden = !tabKini || tabKini === 'jual' || !layar.layarToko()" in t[APP] and 'window.scrollTo(0, 0); segarkanPulang();' in t[APP] and 'layarToko: () => TJ.bisa()' in t[JL])
    ok('papan ketik Android tidak mengganti layar (tinggi perangkat, bukan tinggi halaman)', '(min-device-height: 540px)' in t[TJ] and '(min-height:' not in t[TJ])
    ok('index.html memuat CSS layar toko sebelum tanpa-gerak.css', 0 < t[HTML].find('css/toko-jualan.css') < t[HTML].find('css/tanpa-gerak.css'))
    css = re.sub(r'/\*.*?\*/', '', t[CSS], flags=re.S); lepas = [s.strip() for blok in re.findall(r'(?:^|\})([^{}@]+)\{', css) for s in blok.split(',') if s.strip() and not re.match(r'^(\.tj(?![\w-])|\.tj-pulang|body\.terkunci \.tj-pulang|body\.toko-nyala|html[.\w-]* |from|to|\d+%)', s.strip())]
    ok('CSS layar toko tidak keluar dari layarnya', not lepas, ', '.join(lepas[:6])); ok('gerak berhenti kalau animasi dimatikan', 'prefers-reduced-motion' in css)
    return h


def periksa(t, diam=False):
    h, e = uji_wadah_bernama.jalan(susun(t))
    if h is None:
        if not diam: print('GAGAL: jsc tidak jalan —', e)
        return False
    h = h['hasil'] + periksa_statis(t); gagal = [x for x in h if not x['ok']]
    if not diam:
        for x in gagal: print('   ✗ ' + x['nama'] + ' → ' + str(x['ket'])[:700])
        print('LAYAR TOKO JUALAN: %d lulus · %d gagal' % (len(h) - len(gagal), len(gagal)))
    return not gagal


MUTASI = [
    ('kotak yang habis bisa dijual', TJ, "if (x.habis) stokKurang(x, 0); else ke('jumlah', { ketik: '' });", "ke('jumlah', { ketik: '' });"),
    ('jumlah lewat stok tidak ditahan', TJ, "if (q > sisa) return stokKurang(x, sisa);", ""),
    ('karung 1,3 boleh', TJ, "if (x.jenis === 'karung' && (q * 2) % 1 !== 0) return", "if (false) return"),
    ('kotak wadah tidak ikut urutan owner', TL, ".sort((a, b) => urutan.indexOf(a.chip.kunci) - urutan.indexOf(b.chip.kunci))", ".sort((a, b) => b.nama.localeCompare(a.nama))"),
    ('barang habis ikut di rak', TL, ".filter((x) => !x.habis).sort(urutLaku);\n  const bungkusHabis", ".sort(urutLaku);\n  const bungkusHabis"),
    ('urutan laku terbalik', TL, "b.laku.baru - a.laku.baru ||", "a.laku.baru - b.laku.baru ||"),
    ('barang ke-12 hilang di halaman lain', TL, "awal += TJ_DEPAN;", "awal += TJ_DEPAN + 1;"),
    ('uang kurang tetap dicatat', TJ, "if (terima() < T.perlu) { ke('uangKurang'); return; }", ""),
    ('lembaran hilang sesudah uang kurang', TJ, "  const ke = (layar, isi) => set({ tj: Object.assign({}, tj(), { layar, dari: tj().layar === 'kabar' ? tj().dari : tj().layar }, isi || {}),", "  const ke = (layar, isi) => set({ uang: 0, tj: Object.assign({}, tj(), { layar, dari: tj().layar === 'kabar' ? tj().dari : tj().layar }, isi || {}),"),
    ('belum tercatat dilaporkan tercatat', TJ, "if (n && n.trxId && n.trxId !== lama) {", "if (true) {"),
    ('tebakan dari harga yang mirip saja', TL, "if (tjBulat(x.harga * q) !== h || x.habis", "if (Math.abs(tjBulat(x.harga * q) - h) > 5000 || x.habis"),
    ('tebakan melebihi stok', TL, " || q > x.sisa + 1e-9) return;", ") return;"),
    ('minta murah tidak melihat batas', TL, "Math.max(0, Math.floor((Number(t.hargaAsli) || 0) * j - batas * j + 1e-6))", "Math.floor((Number(t.hargaAsli) || 0) * j)"),
    ('potongan tidak pas ke rupiahnya', TJ, "{ hargaPas: x.pas }) } : b));", "{}) } : b));"),
    ('potongan lama ikut sesudah barang ditambah', TJ, "keranjang: lepasMurah(s), pilih: x.chip", "pilih: x.chip"),
    ('potongan yang tidak ditawarkan diterima', TL, "if (M.pilihan.indexOf(Number(n)) < 0) return null;", ""),
    ('nama tidak jelas diterima', TJ, "if (FK.fkTolakNamaBaru(n)) return beri(", "if (false) return beri("),
    ('uang hilang sesudah pilih nama', TJ, "cara: 'Tunai', uang, bonLama:", "cara: 'Tunai', uang: 0, bonLama:"),
    ('uang yang harus ditambah salah', TJ, "tambah: J.tjBulat(kur - lagi) };", "tambah: J.tjBulat(kur) };"),
    ('lewat batas dibilang boleh', TJ, "const boleh = !L.alasanKunciKredit(s, kur);", "const boleh = true;"),
    ('tanya owner tanpa memarkir belanjaan', TJ, "set(L.parkir(S())); beri({ judul: 'Sudah ditanyakan'", "beri({ judul: 'Sudah ditanyakan'"),
    ('ditolak owner masih bisa dicatat', TJ, "status: boleh ? 'boleh' : cocok && cocok.status === 'ditolak' ? 'tidak'", "status: boleh || (cocok && cocok.status === 'ditolak') ? 'boleh' : false ? 'tidak'"),
    ('bayar saja masih atas nama yang ditolak', TJ, "set(p); pakaiNama(''); set({ uang: 0,", "set(p); set({ uang: 0,"),
    ('di luar batas menit dibilang batal', TJ, "isi: B.sebab, angka: RP(H.total), bawah: 'Notanya belum batal sampai owner menjawab.', ya: 'TANYA OWNER', aksi: 'tjBatalNota', v: 'tanya'", "isi: B.sebab, angka: RP(H.total), bawah: 'Notanya belum batal sampai owner menjawab.', ya: 'TANYA OWNER', aksi: 'tjBatalNota', v: 'ya'"),
    ('melaporkan batal padahal cuma ditanyakan', TJ, "const batalJadi = !n || !n.berlaku;", "const batalJadi = v !== 'tanya';"),
    ('batal nota tanpa melihat batas owner', TJ, "ssBatasStaf().batalMenit, new Date()) : { sendiri: true };", "999, new Date()), Q = { sendiri: true };"),
    ('saklar mati tetap menampilkan layar toko', TJ, "return !!d.nyala() && lebar.matches && !s.tjLama", "return lebar.matches && !s.tjLama"),
    ('layar sempit ikut layar toko', TJ, "return !!d.nyala() && lebar.matches && !s.tjLama", "return !!d.nyala() && !s.tjLama"),
    ('saklar bawaan nyala', SL, "layarToko: false", "layarToko: true"),
    ('nama barang jadi markup', TG, '${FN}>${esc(nama)}</text>\n    <g transform="rotate(-2 150 60)">', '${FN}>${nama}</text>\n    <g transform="rotate(-2 150 60)">'),
    ('owner ikut dapat layar toko', APP, "return !!a && a.jenis !== 'owner' && bisaBekerja(a) && ssLayarToko();", "return !!a && bisaBekerja(a) && ssLayarToko();"),
    ('setengah karung hilang dari pilihan', TL, "karung: [1, 2, 3, 4, 5, 10, 0.5, 1.5]", "karung: [1, 2, 3, 4, 5, 6, 8, 10]"),
    ('nama nota tunai nyasar ke halaman utang', TJ, "if (tj().untuk === 'nama') ke('uang', { untuk: '' }); else", ""),
    ('jumlah yang masuk nota beda dari yang diketuk', TJ, "pilih: x.chip, ketik: '' }), q);", "pilih: x.chip, ketik: '' }), Math.ceil(q));"),
    ('layar berganti saat papan ketik muncul', TJ, "min-device-height", "min-height"),
    ('pita internet mati kembali ke bahasa mesin', TJ, "/^TANPA INTERNET/.test(awas) ?", "/^TIDAK PERNAH/.test(awas) ?"),
    ('halaman karung kembali tidak urut', TJ, " if (!M) P.isi = J.tjJajar(P.isi);", ""),
    ('jajaran mahal dulu', TL, "a.kg - b.kg || a.harga - b.harga", "a.kg - b.kg || b.harga - a.harga"),
    ('jajaran karung besar dulu', TL, "a.kg - b.kg || a.harga - b.harga", "b.kg - a.kg || a.harga - b.harga"),
    ('Jual lama: karung habis kembali di tengah', JL, "(s.jalur === 'karung' ? Object.assign", "(s.jalur === 'x' ? Object.assign"),
    ('Jual lama: Sering ikut diacak', JL, "s.jalur === 'sering' ? daftarJ : L.habis", "L.habis"),
    ('kartu Yang lain melar lagi', CSS, "repeat(4,minmax(0,1fr)); grid-template-rows: repeat(3,minmax(0,1fr)); ", "repeat(4,minmax(0,1fr)); "),
    ('Jual lama: kartu pindah di tengah transaksi', JL, "if (!s.keranjang.length || !_habisUrut) {", "if (true) {"),
    ('Mundur dari jumlah ke rak yang salah', TJ, "dariToko || tj().jenis === x.jenis ? tb(", "true ? tb("),
    ('warna karung terbuka beda dari yang tertutup', TG, "c = kenal(CAT, nama) || warnaKarung(nama),", "c = warnaCat(nama),"),
    ('merek termahal di depan', TL, "a.perKg - b.perKg", "b.perKg - a.perKg"),
    ('ukuran yang habis tidak disebut', TL, "tjJajar(m.ada.concat(m.isi))", "tjJajar(m.ada)"),
    ('jenis dipilih tapi tidak menyaring', TL, "daftar: aktif ? daftar.filter((x) => jenisDari(x) === aktif) : daftar", "daftar"),
    ('ukuran cuma satu tetap ditanya', TJ, "if (m.isi.length === 1) return aksi.tjAmbil({ v: m.isi[0].id }); ", ""),
    ('Mundur dari jumlah melewati pilihan ukuran', TJ, "banyakUkuran(x) ? tb('← Mundur', 'tjMerek'", "false ? tb('← Mundur', 'tjMerek'"),
    ('CSS bocor ke layar lain', CSS, ".tj .tj-rak {", ".tj-rak {"),
]


def main():
    asli = baca_semua()
    if '--kontrol' not in sys.argv: return 0 if periksa(asli) else 1
    def satu(m):
        nama, berkas, lama, baru = m
        if asli[berkas].count(lama) != 1: return 'KONTROL BASI: ' + nama, False
        t = dict(asli); t[berkas] = asli[berkas].replace(lama, baru); ok = not periksa(t, diam=True)
        return ('BERBUNYI ' if ok else 'DIAM!!   ') + nama, ok
    with ThreadPoolExecutor(3) as ex: H = list(ex.map(satu, MUTASI))
    for x, _ in H: print(x)
    lolos = [x for x, ok in H if not ok]; utuh = periksa(asli, diam=True)
    print('KONTROL %s %d/%d%s' % ('LULUS' if not lolos and utuh else 'GAGAL', len(H) - len(lolos), len(H), '' if utuh else ' · salinan utuh tidak lulus')); return 0 if not lolos and utuh else 3


if __name__ == '__main__': sys.exit(main())
