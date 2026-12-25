#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_toko_kerja.py — MEJA UANG & GUDANG BERGAMBAR di tablet (owner 25 Des 2026: "layar bergambar tidak didesain penuh"): berkas layar ASLI (jual.js + toko-jualan.js +
toko-kerja.js) dijalankan di jsc TANPA peramban, diketuk seperti orang yang jaga, dengan KOTAK PASIR (angka & nama CONTOH) uji_rak_inkremental.

Yang dipegang:
  · tidak ada mesin catat baru: tiap tombol hijau terakhir = dokumen mesin layar lama, SATU kali, dan LOLOS penjaga kiriman Penjaga laci (akses.js)
  · isi wadah: satu ketukan = satu serok; berhenti di wadah penuh & karung habis; stok berpindah sebanyak yang diserok; buku kurang → ditanya dulu
  · barang datang: jadi bon pemasok, harga sekarung / harga jauh ditanya (harga lama tidak disebut), upah kuli = titipan ke owner
  · bongkar karung: bungkus tidak pernah lebih banyak dari berasnya; sisa besar dikembalikan ke karung, bukan dianggap susut; kantong ikut terpotong
  · bayar utang: yang dicatat paling banyak utangnya, selebihnya kembalian; bayar kembar ditanya
  · uang laci: dalam batas langsung tercatat, lewat batas = ambil sisanya / tanya owner (uang belum keluar), batas kosong = titipan; jawaban owner terbaca
  · balikin beras: paling banyak yang dibeli; uang dibulatkan ke bawah Rp500; jelek → karantina; tukar = satu nota dengan barang barunya
  · tutup toko: hitung buta (tidak ada angka seharusnya), koin ikut, cek wadah tercatat, brankas = hitungan − uang kembalian owner
  · yang belum boleh (peran) dapat halaman sebabnya, bukan tombol mati

    python3 alat-uji/uji_toko_kerja.py            → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_toko_kerja.py --kontrol  → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
SINI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SINI)
import uji_toko_jualan as U, uji_wadah_bernama  # noqa: E402

KJ, KL, TJ, APP, CSS = U.KJ, U.KL, U.TJ, U.APP, U.CSS
AWAL = U.SKENARIO[:U.SKENARIO.index("(async function () {\n  await blok('A isi toko'")]

SKENARIO = AWAL + r"""
var dokLalu = function () { var x = kiriman[kiriman.length - 1]; return x ? x.dok : []; }; var kol = function (n) { return dokLalu().filter(function (x) { return x.koleksi === n; }).map(function (x) { return x.data; }); }; var nKirim = function () { return kiriman.length; };
var tuts = function (t) { String(t).split('').forEach(function (k) { K('tjTuts', k); }); }; var isiK = function () { return S_().tj.k || {}; }; var stokK = function (m) { var s = hitungStokKarungPerMerk()[m]; return s ? Math.round(s.sisaKg * 100) / 100 : 0; };
var kunciAda = function (a) { var o = []; var re = new RegExp('data-aksi="' + a + '" data-v="([^"]*)"', 'g'); var m; while ((m = re.exec(html()))) o.push(m[1].replace(/&amp;/g, '&')); return o; };
var KARYAWAN = { jenis: 'aktif', peran: 'karyawan', nama: 'Jaga Pagi', uid: 'uid-uji-c', operatorId: 'o3' }; var bukti = []; opsi.sesudahBayarBon = function (b, lagi) { bukti.push([b, lagi]); };
(async function () {
  await blok('W isi wadah', async function () {
    terapkanKeCache(wbSusunAktifkan('IR64 Apex', Wt()).dokumen); terapkanKeCache(wbSusunAktifkan('Angsa', Wt()).dokumen); potretkan(); K('tjPergi', 'gudang'); cek('W1 tiap kotak di Gudang membuka wadahnya', kunciAda('tkWadah').length >= 3 && adaTombol('tkMeja', 'masuk') && adaTombol('tkMeja', 'adukan'), kunciAda('tkWadah'));
    K('tkWadah', 'Angsa'); cek('W2 halaman serok menyebut wadahnya', judul() === 'Isi wadah Angsa', judul()); var n0 = nKirim(); await K('tkSerokSelesai'); cek('W3 belum ada serok: SELESAI tidak mencatat apa-apa', nKirim() === n0);
    K('tkKe', 'kKarung'); var P = kunciAda('tkPilihKarung'); cek('W4 karung gudang yang ada saja yang ditawarkan', P.indexOf('Angsa|baru') >= 0 && tkjKarungGudang().every(function (x) { return x.karung >= 1; }), P); K('tkPilihKarung', 'Angsa|baru');
    var a0 = stokK('Angsa'); K('tkSerok', 'Angsa|baru'); K('tkSerok', 'Angsa|baru'); K('tkSerok', 'Angsa|baru'); cek('W5 tiga ketukan = tiga serok', />3 serok</.test(html()), isiK().baris); K('tkSerokKurang'); cek('W6 "kurangi 1" mengurangi satu', />2 serok</.test(html())); K('tkSerokUlang'); cek('W7 "ulang dari 0" kosong', !/ serok</.test(html())); K('tkSerok', 'Angsa|baru'); K('tkSerok', 'Angsa|baru');
    n0 = nKirim(); var i0 = tinggiWadah('Angsa', S_()).sisaNyataKg; await K('tkSerokSelesai'); var tk = kol('wadahLiteran').filter(function (x) { return x.tipe === 'takar'; }); cek('W8 tercatat satu kiriman: 2 serok = 3,6 kg masuk wadah', judul() === 'Sudah tercatat' && nKirim() === n0 + 1 && tk.length === 1 && tk[0].takar === 2 && tk[0].kg === 3.6 && Math.abs(tinggiWadah('Angsa', S_()).sisaNyataKg - i0 - 3.6) < 0.01, [judul(), teks(), tk]);
    K('tjKe', 'gudang'); K('tkWadah', 'Angsa'); var B = karungNama('Angsa'); cek('W9 karung yang tadi dibuka sekarang berdiri di wadahnya, sisanya berkurang', !!B, kunciAda('tkSerok')); if (B) { for (var i = 0; i < 40; i++) K('tkSerok', B); var H = hitungTakar('Angsa', isiK().baris, S_()); cek('W10 40 ketukan: berhenti di wadah penuh / karung habis', H.isiBaru <= H.puncakKg + 0.01 && H.takar < 40 && !H.sumber.some(function (x) { return x.bukaKarung; }) && S_().kabarAwas, [H.takar, H.isiBaru, S_().kabar]);
      K('tkPilihKarung', 'NG|baru'); for (i = 0; i < 40; i++) K('tkSerok', 'NG|baru'); H = hitungTakar('Angsa', isiK().baris, S_()); cek('W10b ditambah karung kedua: berhenti tepat sebelum lewat penuh', !H.lewat && H.isiBaru > H.puncakKg - 1.9 && /sudah penuh/.test(S_().kabar), [H.takar, H.isiBaru, S_().kabar]); }
    pulih(); K('tjPergi', 'gudang'); K('tkWadah', 'Angsa'); K('tkKe', 'kKarung'); K('tkPilihKarung', 'Angsa|baru'); for (i = 0; i < 20; i++) K('tkSerok', 'Angsa|baru'); await K('tkSerokSelesai'); K('tkWadah', 'Angsa'); K('tkKe', 'kKarung'); cek('W10c karung Angsa masih terbuka 14 kilo: karung Angsa baru belum ditawarkan (bukunya sama)', kunciAda('tkPilihKarung').indexOf('Angsa|baru') < 0 && kunciAda('tkPilihKarung').indexOf('NG|baru') >= 0, kunciAda('tkPilihKarung')); K('tjKe', 'kSerok'); B = karungNama('Angsa'); for (i = 0; i < 20; i++) K('tkSerok', B); H = hitungTakar('Angsa', isiK().baris, S_()); cek('W10d yang tercatat tidak pernah melebihi isi karungnya', H.kg <= 14.01 && H.takar >= 1, [H.kg, S_().kabar]);
    K('tjKe', 'gudang'); K('tkWadah', 'Kosong Satu'); cek('W11 wadah yang belum ditandai owner: bukan buntu, ada Kabari owner', judul() === 'Wadahnya belum siap' && adaTombol('tkKabar', 'Tolong tandai isi wadah Kosong Satu'), judul()); await K('tkKabar', 'Tolong tandai isi wadah Kosong Satu'); cek('W12 pesannya sampai', (kol('persetujuan')[0] || {}).teks === 'Tolong tandai isi wadah Kosong Satu', dokLalu());
    _akun = KARYAWAN; K('tjPergi', 'gudang'); K('tkWadah', 'Angsa'); cek('W13 karyawan boleh mengisi wadah', judul() === 'Isi wadah Angsa', judul()); _akun = PENJAGA; pulih();
  });
  await blok('M barang datang', async function () {
    potretkan(); K('tjPergi', 'gudang'); K('tkMeja', 'masuk'); cek('M1 pemasok yang pernah datang + orang lain', adaTombol('tkPemasok', 'PEMASOK CONTOH') && adaTombol('tkTulis', 'pemasok'), kunciAda('tkPemasok')); K('tkPemasok', 'PEMASOK CONTOH');
    cek('M2 merek yang pernah dibawanya, tanpa ukuran', ['NG', 'Kumala', 'Angsa', 'Tawon', 'Beo'].every(function (m) { return adaTombol('tkMerek', m); }) && !kunciAda('tkMerek').some(function (m) { return / (25|50) kg$/.test(m); }), kunciAda('tkMerek'));
    pasok('pengaturan', [{ id: 'jenisBeras', peta: { NG: 'IR64', Kumala: 'Ketan Putih', Angsa: 'IR64', Tawon: 'IR64', Beo: 'Pandan Wangi' } }]); K('tjUlang'); K('tkMeja', 'masuk'); K('tkPemasok', 'PEMASOK CONTOH');
    cek('M2b pilihan jenis beras di atas daftar karung', ['', 'IR64', 'Ketan Putih', 'Pandan Wangi'].every(function (j) { return adaTombol('tkSaringJenis', j); }), kunciAda('tkSaringJenis')); K('tkSaringJenis', 'IR64');
    cek('M2c ketuk IR64 → tinggal karung IR64, "Merek lain" tetap ada', JSON.stringify(kunciAda('tkMerek').sort()) === '["Angsa","NG","Tawon"]' && adaTombol('tkTulis', 'merek'), kunciAda('tkMerek')); cek('M2e petaknya tetap seukuran sebelum disaring', /tj-calon tj-n6"/.test(html()), html().match(/tj-calon [^"]*/)); K('tkMerek', 'NG'); K('tjKe', 'kMerek');
    cek('M2d Mundur: pilihan jenisnya diingat', kunciAda('tkMerek').length === 3, kunciAda('tkMerek')); K('tkSaringJenis', '');
    K('tkMerek', 'Kumala'); K('tkBerat', 50); tuts('70'); K('tkBanyak'); tuts('550'); K('tjTuts', '000'); K('tkHarga'); cek('M3 harga sekarung: ditanya, dihitungkan jadi sekilo', judul() === 'Itu harga sekarung?', judul()); K('tkHargaKarung', 550000); cek('M3b 550.000 sekarung 50 kilo = 11.000 sekilo, 70 karung = 38.500.000', judul() === 'Barang dari PEMASOK CONTOH' && isiK().baris[0].hargaPerKg === 11000 && /Rp38\.500\.000/.test(teks()), [judul(), isiK().baris]); K('tkBuangBaris', 0); K('tkKe', 'kMerek'); K('tkMerek', 'Kumala'); K('tkBerat', 50); tuts('70'); K('tkBanyak');
    K('tjKe', 'kHarga'); for (var i = 0; i < 8; i++) K('tjTuts', 'Hapus'); tuts('16000'); K('tkHarga'); cek('M4 harga jauh dari biasanya: ditanya, harga lama tidak disebut', judul() === 'Lihat lagi notanya' && !/11\.000/.test(teks()), teks()); K('tjKe', 'kHarga'); for (i = 0; i < 8; i++) K('tjTuts', 'Hapus'); tuts('11200'); K('tkHarga');
    cek('M5 daftar: 70 karung × 50 × 11.200', judul() === 'Barang dari PEMASOK CONTOH' && /Rp39\.200\.000/.test(teks()), teks()); K('tkUangDatang', 'kuli'); tuts('60'); K('tjTuts', '000'); K('tkUangDatangJadi'); var n0 = nKirim(), s0 = stokK('Kumala'); await K('tkDatangSimpan');
    var bm = kol('batchMasuk')[0] || {}; cek('M6 satu kiriman: kedatangan = BON, stok bertambah 3.500 kg, kuli = titipan owner', nKirim() === n0 + 1 && bm.caraBayar === 'utang' && bm.dariTablet === true && Math.abs(stokK('Kumala') - s0 - 3500) < 0.01 && kol('persetujuan').some(function (x) { return x.jenis === 'bongkar' && x.nominal === 60000 && x.status === 'menunggu'; }), [teks(), bm, s0, stokK('Kumala')]);
    cek('M7 sesudahnya diajak memotret notanya', judul() === 'Foto notanya' && adaTombol('tkFoto', bm.id), judul()); K('tkSelesai', 'gudang'); K('tkMeja', 'masuk'); K('tkPemasok', 'PEMASOK CONTOH'); K('tkMerek', 'NG'); K('tkBerat', 50); tuts('2'); K('tkBanyak'); tuts('12000'); K('tkHarga'); n0 = nKirim(); await K('tkDatangSimpan'); cek('M8 cuma 2 karung: ditanya sekali, tanpa kalimat "ketuk sekali lagi"', judul() === 'Sudah benar?' && nKirim() === n0 && !/ketuk/i.test(teks()), teks()); await K('tkDatangSimpan'); cek('M9 dijawab benar: tercatat', nKirim() === n0 + 1, S_().tj.kata);
    K('tkSelesai', 'gudang'); K('tkMeja', 'masuk'); K('tkPemasok', 'PEMASOK CONTOH'); K('tkMerek', 'NG'); K('tkBerat', 50); tuts('3'); K('tkBanyak'); tuts('12000'); K('tkHarga'); K('tkBuangKerja', 'gudang'); cek('M10 Batal bertanya dulu', judul() === 'Tidak jadi dicatat?'); K('tkSelesai', 'gudang'); cek('M11 dibuang = kembali ke gudang, tidak ada yang tercatat', judul() === 'Isi wadah yang mana?' && nKirim() === n0 + 1);
    K('tkMeja', 'masuk'); K('tkTulis', 'pemasok'); tulis('PEMASOK'); K('tjHuruf', ' '); tulis('CONTOH'); K('tkTulisJadi'); cek('M12 nama yang ditulis sama dengan yang ada: ejaan yang ada dipakai', isiK().pemasok === 'PEMASOK CONTOH', isiK().pemasok);
    _akun = KARYAWAN; K('tjPergi', 'gudang'); K('tkMeja', 'masuk'); cek('M13 karyawan: halaman "Belum boleh" dengan sebabnya', judul() === 'Belum boleh' && adaTombol('tjKe', 'gudang'), judul()); _akun = PENJAGA; pulih();
  });
  await blok('BT bongkar karung yang sudah terbuka', async function () {
    potretkan(); K('tjPergi', 'gudang'); K('tkWadah', 'Angsa'); K('tkKe', 'kKarung'); K('tkPilihKarung', 'Angsa|baru'); K('tkSerok', 'Angsa|baru'); await K('tkSerokSelesai'); K('tkSelesai', 'gudang'); K('tjPergi', 'gudang'); K('tkMeja', 'adukan');
    var kb = kunciAda('tkBahan').filter(function (m) { return /^Karung belakang .*· Angsa$/.test(m); })[0]; cek('BT1 karung terbuka di belakang wadah tampil dengan nama berasnya, bukan nama bukunya', !!kb && !/Karung belakang/.test(teks()) && /Angsa terbuka, /.test(teks()), [kb, teks().slice(0, 300)]);
    cek('BT2 jenisnya ikut merek karungnya', tjJenisNama(kb) === tjJenisNama('Angsa'), [tjJenisNama(kb), tjJenisNama('Angsa')]); var isi = stokK(kb); K('tkBahan', kb);
    cek('BT3 isinya tidak genap sekarung: pilihannya Semuanya / Ditimbang', judul() === 'Dibongkar berapa?' && adaTombol('tkPakai', isi) && kunciAda('tkPakai').length === 1 && /Semuanya/.test(teks()), [judul(), isi, kunciAda('tkPakai')]);
    K('tkPakai', isi); K('tkNamaJadi', 'Kembang'); K('tkUkuran', 5); var P = kunciAda('tkUnit'); K('tkUnit', P[P.length - 1]); if (judul() === 'Pakai kantong apa?') K('tkKantong', '-'); cek('BT4 daftar & kabarnya memakai nama yang sama', /Karung Angsa \(terbuka\)/.test(teks()) && !/Karung belakang/.test(teks()), teks());
    await K('tkAdukSimpan'); for (var i = 0; i < 3 && judul() === 'Sudah benar?' && adaTombol('tkAdukSimpan'); i++) { cek('BT5 pertanyaan mesin tanpa nama buku', !/Karung belakang/.test(teks()), teks()); await K('tkAdukSimpan'); }
    cek('BT6 tercatat, buku karung terbukanya berkurang', judul() === 'Sudah tercatat' && !/Karung belakang/.test(teks()) && stokK(kb) < isi - 1, [judul(), teks(), stokK(kb), isi]); pulih();
  });
  await blok('B bongkar karung', async function () {
    potretkan(); K('tjPergi', 'gudang'); K('tkMeja', 'adukan'); var ada = kunciAda('tkBahan'); cek('B1 karung yang ada di gudang', ada.indexOf('Tawon') >= 0, ada); K('tkBahan', 'Angsa'); var T0 = stokK('Angsa'); K('tkKe', 'kKiloan'); tuts('9999'); K('tkPakai'); cek('B2 lebih dari isi gudang ditolak', judul() === 'Berasnya kurang' && !(isiK().bahan || []).length, judul()); K('tjKe', 'kPakai'); K('tkPakai', 50); K('tkNamaJadi', 'Kembang'); K('tkUkuran', 5);
    cek('B3 pilihan bungkus tidak lebih dari berasnya, yang terbanyak = 10', kunciAda('tkUnit').map(Number).every(function (n) { return n * 5 <= 50; }) && kunciAda('tkUnit').indexOf('10') >= 0, kunciAda('tkUnit')); K('tkUnit', 11); cek('B4 11 bungkus dari 50 kilo ditolak', judul() === 'Berasnya kurang'); K('tjKe', 'kUnit'); K('tkUnit', 4); cek('B5 ditanya kantongnya, ada jalan tanpa kantong', judul() === 'Pakai kantong apa?' && adaTombol('tkKantong', '-'), judul());
    var kt = kunciAda('tkKantong')[0]; var kt0 = (hitungStokBahanKemasan()[kt] || {}).sisaPcs || 0; K('tkKantong', kt); cek('B6 yang belum dibungkus disebut', /Belum dibungkus 30 kilo/.test(teks()), teks()); var n0 = nKirim(); await K('tkAdukSimpan'); cek('B7 sisa 30 kilo tidak dianggap susut: ditanya', judul() === 'Masih ada beras sisa' && nKirim() === n0, judul()); K('tkSisaBalik'); await K('tkAdukSimpan');
    var pr = kol('produksiKemasan')[0] || {}; cek('B8 tercatat: 20 kg Angsa → 4 × Kembang 5 kg, kantong berkurang 4', judul() === 'Sudah tercatat' && nKirim() === n0 + 1 && pr.namaProduk === 'Kembang' && pr.jumlahUnit === 4 && pr.kgDipakai === 20 && Math.abs(T0 - stokK('Angsa') - 20) < 0.01 && (kt === '-' || (hitungStokBahanKemasan()[kt] || {}).sisaPcs === kt0 - 4), [teks(), pr, T0, stokK('Angsa'), kt0]);
    K('tkSelesai', 'gudang'); K('tkMeja', 'adukan'); K('tkBahan', 'Angsa'); K('tkPakai', 25); K('tkNamaJadi', 'Kembang'); K('tkUkuran', 25); K('tkUnit', 1); if (judul() === 'Pakai kantong apa?') K('tkKantong', '-'); K('tkBuangBahan', 0); n0 = nKirim(); await K('tkAdukSimpan'); cek('B9 bahannya dihapus: tidak bisa dicatat', nKirim() === n0); pulih();
  });
  await blok('U bayar utang', async function () {
    potretkan(); terapkanKeCache([{ koleksi: 'piutangSaldoAwal', data: { id: 88001, tipe: 'saldoAwal', namaPelanggan: 'Bu Contoh', nominal: 60000, tanggal: '2026-09-19', jam: '08:00' } }]); if (!semuaBon(new Date(Date.now())).some(function (o) { return o.sisa > 0; })) terapkanKeCache([{ koleksi: 'piutangMutasi', data: { id: 88002, tipe: 'saldoAwal', namaPelanggan: 'Bu Contoh', nominal: 60000, tanggal: '2026-09-19', jam: '08:00' } }]);
    var sisa = function () { var o = semuaBon(new Date(Date.now())).filter(function (x) { return x.nama === 'Bu Contoh'; })[0]; return o ? Math.round(o.sisa) : null; }; cek('U0 kotak pasir: Bu Contoh berutang 60.000', sisa() === 60000, sisa()); K('tjPergi', 'meja'); K('tkMeja', 'bayarUtang'); var o = kunciAda('tkOrang'); cek('U1 hanya yang masih punya utang', o.length >= 1 && /Bu Contoh/.test(teks()), o); K('tkOrang', kunciPelanggan('Bu Contoh'));
    var n0 = nKirim(); await K('tkBayar', 'Tunai'); cek('U2 uang belum diketuk: tidak mencatat', nKirim() === n0); K('tkUang', 20000); await K('tkBayar', 'Tunai'); var m = kol('piutangMutasi')[0] || {}; cek('U3 cicilan 20.000: sisa 40.000', m.nominal === 20000 && m.caraBayar === 'Tunai' && sisa() === 40000 && /Sisa utang Bu Contoh/.test(teks()) && /Rp40\.000/.test(teks()), [m, sisa(), teks()]); cek('U4 bukti bayar diteruskan sekali', bukti.length === 1 && bukti[0][0].nominal === 20000 && bukti[0][1] === false, bukti);
    K('tkBukti'); cek('U5 Cetak bukti = diminta lagi', bukti.length === 2 && bukti[1][1] === true); K('tkSelesai', 'meja'); K('tkMeja', 'bayarUtang'); K('tkOrang', kunciPelanggan('Bu Contoh')); K('tkUang', 20000); n0 = nKirim(); await K('tkBayar', 'Tunai'); cek('U6 orang & jumlah yang sama hari ini: ditanya dulu', judul() === 'Sudah dicatat tadi' && nKirim() === n0, judul()); await K('tkBayar', 'Tunai!'); cek('U7 memang bayar lagi: tercatat', sisa() === 20000, sisa());
    K('tkSelesai', 'meja'); K('tkMeja', 'bayarUtang'); K('tkOrang', kunciPelanggan('Bu Contoh')); K('tkUang', 50000); cek('U8 uang lebih = kembalian di layar', /Kembalian Rp30\.000/.test(teks()), teks()); await K('tkBayar', 'Tunai!'); m = kol('piutangMutasi')[0] || {}; cek('U9 yang dicatat paling banyak utangnya, sisanya kembalian', m.nominal === 20000 && sisa() !== null && sisa() <= 0 && /sudah LUNAS/.test(teks()) && /Kasih kembalian Rp30\.000/.test(teks()), [m, sisa(), teks()]); pulih();
  });
  await blok('L uang laci', async function () {
    potretkan(); K('tjPergi', 'meja'); K('tkMeja', 'laci'); K('tkBuat', 'bensin'); tuts('20'); K('tjTuts', '000'); await K('tkAmbil'); var p = kol('persetujuan')[0] || {}; cek('L1 batas owner kosong: jadi titipan yang menunggu owner, uang belum dibukukan', judul() === 'Sudah tercatat' && p.status === 'menunggu' && p.nominal === 20000 && !kol('pengeluaranHarian').length, [judul(), p]);
    aturBatas({ sekali: 50000, sehari: 80000, kasbon: 100000, utangBaru: 0, batalMenit: 5 }); if (!ssBatasStaf().sekali) cek('L0 batas tersetel', false, ssBatasStaf()); K('tjPergi', 'meja'); K('tkMeja', 'laci'); K('tkBuat', 'plastik'); tuts('50'); K('tjTuts', '000'); await K('tkAmbil'); cek('L2 dalam batas: langsung tercatat & uangnya dibukukan', kol('pengeluaranHarian').length === 1 && kol('pengeluaranHarian')[0].nominal === 50000 && kol('persetujuan')[0].dalamBatas === true, dokLalu());
    K('tjPergi', 'meja'); K('tkMeja', 'laci'); K('tkBuat', 'kuli'); tuts('45'); K('tjTuts', '000'); var n0 = nKirim(); await K('tkAmbil'); cek('L3 lewat batas sehari: belum tercatat, disebut sisanya 30.000', judul() === 'Harus tanya owner' && nKirim() === n0 && /cuma boleh Rp30\.000/.test(teks()) && /jangan diambil dulu/.test(teks()), teks()); await K('tkAmbilTanya'); p = kol('persetujuan')[0] || {}; cek('L4 tanya owner: bertanda uang belum diambil', p.tungguIzin === true && p.nominal === 45000 && p.status === 'menunggu' && judul() === 'Sudah ditanyakan', [p, judul()]);
    K('tjPergi', 'meja'); K('tkMeja', 'laci'); K('tkBuat', 'kuli'); tuts('45'); K('tjTuts', '000'); await K('tkAmbil'); await K('tkAmbilSisa'); cek('L5 ambil sisanya saja: 30.000', (kol('pengeluaranHarian')[0] || {}).nominal === 30000, dokLalu()); terapkanKeCache([{ koleksi: 'persetujuan', data: Object.assign({}, p, { status: 'disetujui', diputusTanggal: '2026-09-21', diputusJam: '10:05' }) }]);
    K('tjPergi', 'meja'); K('tkMeja', 'laci'); K('tjPergi', 'jual'); cek('L6a tandanya muncul di layar Jualan, tidak usah dicari', html().indexOf('data-aksi="tkBukaJawab"') >= 0 && /Jawaban owner/.test(teks()), teks()); K('tkBukaJawab'); cek('L6 jawaban owner terbaca', /Owner bilang BOLEH/.test(teks()), teks()); K('tkJawab', p.id); cek('L7 boleh = uangnya boleh diambil', /Sekarang ambil uangnya dari laci/.test(teks()) && /Rp45\.000/.test(teks()), teks()); K('tjKe', 'kJawab'); K('tkJawab', p.id); cek('L7b dibuka lagi: diingatkan diambil satu kali saja', /SATU kali saja/.test(teks()), teks()); K('tjPergi', 'jual');
    K('tjPergi', 'meja'); K('tkMeja', 'laci'); K('tkBuat', 'kasbon'); cek('L8 kasbon ditanya orangnya', judul() === 'Siapa yang ambil?' && kunciAda('tkSiapa').length >= 1, judul()); var w = kunciAda('tkSiapa')[0]; K('tkSiapa', w); tuts('100'); K('tjTuts', '000'); await K('tkAmbil'); cek('L9 kasbon dalam batas atas nama orangnya', (kol('kasbonMutasi')[0] || {}).namaPegawai === w && kol('kasbonMutasi')[0].nominal === 100000, dokLalu());
    K('tjPergi', 'meja'); K('tkMeja', 'laci'); K('tkBuat', 'bon'); K('tkSiapa', 'PEMASOK CONTOH'); tuts('500'); K('tjTuts', '000'); await K('tkAmbil'); p = kol('persetujuan')[0] || {}; cek('L10 bayar pemasok selalu lewat owner', p.jenis === 'bayarBon' && p.pemasok === 'PEMASOK CONTOH' && p.status === 'menunggu' && dokLalu().length === 1, dokLalu()); pulih();
  });
  await blok('G ganti orang, barcode, dua kali catat', async function () {
    potretkan(); K('tjPergi', 'gudang'); K('tkMeja', 'masuk'); cek('G1 belum mengisi apa-apa: ganti orang tidak ditanya', !L_.adaIsianLain()); K('tkPemasok', 'PEMASOK CONTOH'); K('tkMerek', 'Kumala'); K('tkBerat', 50); tuts('150'); K('tkBanyak'); cek('G2 150 karung ditanya dulu', judul() === 'Banyak sekali. Sudah benar?', judul()); K('tkBanyak', 150); tuts('11000'); K('tkHarga'); cek('G3 barang datang setengah jalan: ganti orang ditanya', L_.adaIsianLain()); K('tkBuangKerja', 'gudang'); cek('G4 juga waktu di halaman "yakin"', L_.adaIsianLain()); K('tjKe', 'kDatang'); K('tkUangDatang', 'kuli'); tuts('60000'); K('tkUangDatangJadi'); await K('tkDatangSimpan'); cek('G5 sesudah tercatat: tidak ada yang tertinggal', !L_.adaIsianLain(), S_().tj);
    K('tkSelesai', 'gudang'); K('tjPergi', 'meja'); K('tkMeja', 'laci'); K('tkBuat', 'kuli'); cek('G6 kuli yang sudah dicatat waktu barang datang: ditanya supaya tidak dua kali', judul() === 'Yang ini sudah dicatat?' && /Rp60\.000/.test(teks()), teks()); K('tkBuat', 'kuli!'); cek('G7 memang uang lain: jalan terus', judul() === 'Ambil berapa?', judul()); pulih();
    var ap = tjSusun(susunRak(S_()), aturWadah().daftar, tjLaku(S_().sekarang)); var hb = ap.kotak.filter(function (x) { return x.chip.kunci === 'Angsa'; })[0]; if (hb && hb.habis) { K('tjAmbil', hb.id); K('tkWadah', 'Angsa'); K('tkKe', 'kKarung'); K('tkPilihKarung', 'NG|baru'); K('tkSerok', 'NG|baru'); await K('tkSerokSelesai'); cek('G8 mengisi wadah di tengah jualan: tombolnya kembali ke jualan', adaTombol('tjKe', 'beras') && /LANJUT JUALAN/.test(teks()), teks()); } else cek('G8 kotak pasir: Angsa habis', false, hb); K('tkSelesai', 'gudang'); K('tkWadah', 'Angsa'); cek('G9 dari Gudang: mundurnya ke Gudang', adaTombol('tjKe', 'gudang')); pulih();
  });
  await blok('N nota tadi', async function () {
    potretkan(); K('tjAmbil', 'karung|NG|50'); if (judul() !== 'Berapa karung?') { K('tjUlang'); K('tjDekat', 'karung'); K('tjAmbil', 'karung|NG|50'); } K('tjJumlah', 1); K('tjPas'); await K('tjSelesai'); var trx = S_().notaTerakhir.trxId; K('tjUlang'); K('tjPergi', 'meja'); K('tkMeja', 'nota'); var D = kunciAda('tkNota'); cek('N1 nota barusan paling atas', D.length >= 1 && tkjNotaHari('2026-09-21')[0].trxId === trx, D); K('tkNota', D[0]);
    cek('N2 cetak, balikin, batalkan', ['tkCetak', 'tkBalikNota', 'tkBatal'].every(function (a) { return html().indexOf('data-aksi="' + a + '"') >= 0; }) && /NG 50 kg × 1/.test(teks()), teks()); K('tkBalikNota'); cek('N3 balikin dari nota langsung ke barangnya', judul() === 'Yang dibalikin berapa?', judul()); K('tjPergi', 'meja'); K('tkMeja', 'nota'); K('tkNota', D[0]);
    aturBatas({ sekali: 0, sehari: 0, kasbon: 0, utangBaru: 0, batalMenit: 0 }); K('tkBatal'); cek('N4 batas menit kosong: harus tanya owner, mundurnya ke nota itu', judul() === 'Harus tanya owner' && adaTombol('tjKe', 'kNotaIni'), [judul(), teks()]); await K('tjBatalNota', 'tanya'); cek('N5 ditanyakan, notanya tetap berlaku', kol('persetujuan').some(function (x) { return x.tindakan === 'batalNota'; }) && notaDari({ trxId: trx }).berlaku, [judul(), dokLalu()]);
    K('tkSelesai', 'meja'); K('tkMeja', 'nota'); K('tkGantiHari'); cek('N6 nota kemarin', judul() === 'Nota kemarin' && kunciAda('tkNota').length === tkjNotaHari('2026-09-20').length && kunciAda('tkNota').length > 0, kunciAda('tkNota')); pulih();
  });
  await blok('R balikin beras', async function () {
    potretkan(); K('tjPergi', 'meja'); K('tkMeja', 'balikin'); cek('R1 karung & bungkusan dari nota', adaTombol('tkBalik', '5001') && adaTombol('tkBalik', '5004') && !adaTombol('tkBalik', '5005'), kunciAda('tkBalik')); K('tkBalik', '5004'); cek('R2 bungkusan ditanya sudah dibuka belum', judul() === 'Bungkusnya sudah dibuka?'); K('tkDibuka', ''); K('tkBalikBanyak', 3); cek('R3 lebih dari yang dibeli ditolak', judul() === 'Kebanyakan', judul()); K('tjKe', 'kBalikBanyak'); K('tkBalikBanyak', 1); K('tkKenapa', 'salah beli'); K('tkBagus', 'utuh'); K('tkMau', 'uang');
    cek('R4 uang yang dikasih = 72.000 dipecah lembarannya', judul() === 'Kasih uang ke pembeli' && /Rp72\.000/.test(teks()) && /50\.000 20\.000 2\.000/.test(teks()), teks()); var n0 = nKirim(); await K('tkBalikJadi'); var r = kol('retur')[0] || {}; cek('R5 satu catatan retur: 1 bungkus, uang keluar 72.000, kembali ke stok', nKirim() === n0 + 1 && r.nominalRefund === 72000 && r.jumlahUnit === 1 && r.kondisi === 'utuh' && r.notaAsalId === '5004' && !kol('karantina').length && judul() === 'Sudah tercatat', [teks(), r]);
    K('tjKe', 'meja'); K('tkMeja', 'balikin'); K('tkBalik', '5004'); K('tkDibuka', '1'); K('tjTuts', '4'); K('tjTuts', ','); K('tjTuts', '5'); K('tkBalikBanyak'); K('tkKenapa', 'kemasan rusak'); cek('R6 sudah dibuka: tidak ditanya bagus / tidak', judul() === 'Pembeli mau apa?', judul()); K('tkMau', 'uang'); await K('tkBalikJadi'); r = kol('retur')[0] || {}; cek('R7 dibuka 4,5 kg: dibulatkan ke bawah Rp500, masuk karantina', r.nominalRefund === 64500 && r.kemasanDibuka === true && kol('karantina').length === 1 && /TERPISAH/.test(teks()), [r, teks()]);
    K('tjKe', 'meja'); K('tkMeja', 'balikin'); K('tkBalik', '5001'); K('tkBalikBanyak', 50); K('tkKenapa', 'salah beli'); K('tkBagus', 'utuh'); n0 = nKirim(); K('tkMau', 'tukar'); cek('R8 tukar: belum ada yang tercatat, disuruh pilih beras barunya', nKirim() === n0 && judul() === 'Tukar Rp650.000 jadi beras apa?' && /class="tj /.test(html()) && !!S_().tukar, judul());
    K('tjDekat', 'karung'); K('tjAmbil', 'karung|Angsa|50'); K('tjJumlah', 1); var T = hitungTagihan(S_()); cek('R9 yang ditambah pembeli = selisihnya, tidak ada tombol ngutang / minta murah', T.perlu === 50000 && /Tambah Rp50\.000/.test(teks()) && !/tjNgutang|tjMintaMurah/.test(html()), [T, teks()]); K('tjUang', 100000); await K('tjSelesai'); cek('R10 satu kiriman: retur + nota barunya, kembalian 50.000', nKirim() === n0 + 1 && kol('retur').length === 1 && kol('penjualan').length === 1 && kol('penjualan')[0].tukarReturId === String(kol('retur')[0].id) && /Rp50\.000/.test(teks()) && !S_().tukar, [teks(), dokLalu().map(function (x) { return x.koleksi; })]); K('tjUlang');
    K('tjPergi', 'meja'); K('tkMeja', 'balikin'); K('tkBalik', '5002'); K('tkBalikBanyak', 50); K('tkKenapa', 'salah beli'); K('tkBagus', 'utuh'); K('tkMau', 'tukar'); K('tjAmbil', 'literan|IR64 Apex'); K('tjJumlah', 1); cek('R11 beras barunya lebih murah: uang yang dikasih ke pembeli', judul() === 'Berasnya lebih murah' && /Rp638\.000/.test(teks()), teks()); K('tjTanyaBatal'); K('tjBatalSemua'); cek('R12 batal: tukarnya lepas, tidak ada yang tercatat', !S_().tukar && !S_().keranjang.length && judul() === 'Pembeli beli apa?'); pulih();
  });
  await blok('T tutup toko', async function () {
    var siang = S_().sekarang; L_.keadaan.setel({ sekarang: new Date('2026-09-21T17:30:00+07:00') }); potretkan(); K('tjPergi', 'meja'); K('tkMeja', 'tutup'); ['2', '1', '0', '3', '', '5', '1'].forEach(function (n) { if (n) tuts(n); K('tkHitung'); }); cek('T1 sesudah tujuh lembaran: koin', /koin/i.test(judul()) && /8 dari 8/.test(teks()), judul()); tuts('15'); K('tkHitung'); cek('T1b banyaknya koin yang ditulis, bukan rupiahnya: ditahan', judul() === 'Koinnya ditulis rupiahnya', judul()); K('tjKe', 'kHitung'); K('tjTuts', 'Hapus'); K('tjTuts', 'Hapus'); tuts('75'); K('tjTuts', '00'); K('tkHitungMundur'); cek('T2 mundur: angkanya masih ada', /1 lembar/.test(teks()), teks()); K('tkHitung'); cek('T3 koin yang sudah ditulis tidak hilang', /Rp7\.500/.test(teks()), teks()); K('tkHitung');
    for (var i = 0; i < 6 && /^Timbang sisa/.test(judul()); i++) K('tkTimbangLewat'); var belum = wbCekHari('2026-09-21').daftar.filter(function (x) { return x.aktif && !x.dicek; }).length; cek('T4 wadah yang belum dicek ditanyakan dengan gambarnya', belum > 0 ? judul() === 'Wadahnya sama dengan gambar?' && kunciAda('tkBeda').length === belum : judul() === 'Uang di laci', [judul(), belum]); if (belum) { var W = kunciAda('tkBeda')[0]; K('tkBeda', W); await K('tkCek'); cek('T5 yang beda dicatat "lupa", sisanya "sesuai"', kol('wadahLiteran').length === belum && kol('wadahLiteran').every(function (x) { return x.tipe === 'cek' && x.hasil === (x.wadah === W ? 'lupa' : 'sesuai'); }), dokLalu()); K('tjKe', 'kLaci'); }
    cek('T6 jumlahnya benar, tanpa angka seharusnya / selisih', judul() === 'Uang di laci' && /Rp298\.500/.test(teks()) && !/seharusnya|selisih/i.test(teks()), teks()); var adaPindah = adaTombol('tkKirimLaci', 'sudah'); await K('tkKirimLaci', adaPindah ? 'sudah' : ''); var p = kol('persetujuan')[0] || {}; cek('T7 hitungan terkirim ke owner', p.tindakan === 'hitungLaci' && p.hitung === 298500 && p.receh === 7500 && p.lembar['100000'] === 2 && p.status === 'menunggu' && p.tanggal === '2026-09-21' && judul() === 'Toko sudah ditutup', [p, teks()]);
    K('tjKe', 'meja'); K('tkMeja', 'tutup'); cek('T7b sudah dikirim: dibilang, tidak langsung menghitung lagi', judul() === 'Tadi sudah dikirim', judul()); terapkanKeCache([{ koleksi: 'persetujuan', data: Object.assign({}, p, { status: 'ditolak', alasanTolak: 'coba hitung yang 50 ribu' }) }]); K('tjKe', 'meja'); K('tkMeja', 'tutup'); cek('T7c owner minta hitung ulang: alasannya terbaca', judul() === 'Owner minta dihitung lagi' && /coba hitung yang 50 ribu/.test(teks()), teks()); K('tkTutupMulai'); tuts('3'); K('tkHitung'); K('tkHitungUlang'); cek('T7d hitung ulang: angka yang tadi masih ada', /3 lembar/.test(teks()), teks());
    _akun = KARYAWAN; K('tjPergi', 'meja'); K('tkMeja', 'tutup'); cek('T8 karyawan: menghitung laci belum boleh', judul() === 'Belum boleh', judul()); _akun = PENJAGA; pulih(); L_.keadaan.setel({ sekarang: siang });
  });
  await blok('K kabari & pintu lain', async function () {
    potretkan(); K('tjPergi', 'meja'); K('tkMeja', 'kabari'); await K('tkKabar', 'Uang receh habis'); var p = kol('persetujuan')[0] || {}; cek('K1 pesan sampai ke owner', p.tindakan === 'pesan' && p.teks === 'Uang receh habis' && judul() === 'Terkirim', p); K('tjPergi', 'jual'); L_.keadaan.setel({ tj: { layar: 'kSerok' } }); cek('K2 halaman kerja tanpa drafnya tidak menggambar kosong', judul() === 'Meja uang', judul()); pulih();
  });
  cek('Z semua kiriman halaman ini lolos penjaga kiriman', kiriman.length > 15 && !kiriman.some(function (x) { return x.tolak; }), kiriman.filter(function (x) { return x.tolak; }).map(function (x) { return x.tolak; }));
  print(JSON.stringify({ hasil: hasil }));
})();
function karungNama(n) { var b = tkjKarungTerbuka(n).filter(function (x) { return x.sendiri; })[0]; return b ? b.kunci : ''; }
"""


def susun(t):
    """Bundel uji_toko_jualan + gerbang hak ASLI (akses-layar.js) di toko-kerja.js: siapa boleh apa ikut diuji, bukan tiruan "selalu boleh"."""
    js = U.susun(t, SKENARIO); a = open(os.path.join(U.AKAR, 'baru/js/layar/akses-layar.js'), encoding='utf-8').read()
    nama = ('tombolAkun', 'hakAkun', 'hakTabletAkun', 'bukanOwner'); i = js.index('var buatTokoKerja = '); j = js.index('\n})();', i); badan = js[i:j]
    for n in nama:
        badan, x = re.subn(r"^var %s = function .*$" % n, 'var %s = __gerbang.%s;' % (n, n), badan, flags=re.M); assert x == 1, n
    for n in ('batasHasilAdukan', 'batasDokumenKirim'): badan = re.sub(r"^var %s = function .*$" % n, '', badan, flags=re.M)
    asli = re.sub(r'^export \{[^}]*\};', '', a, flags=re.M)
    return js[:i] + 'var __gerbang = (function () {\n' + U.bundel_baru.polos(asli) + '\nreturn { ' + ', '.join('%s: %s' % (n, n) for n in nama) + ' };\n})();\n' + badan + js[j:]


def periksa_statis(t):
    h = []
    def ok(nama, benar, ket=''): h.append({'nama': 'pasang: ' + nama, 'ok': bool(benar), 'ket': ket})
    ok('bukti bayar bon & foto nota lewat jalan layar lama', 'sesudahBayarBon: (bukti, lagi) => pelanggan.buktiDariToko(bukti, lagi)' in t[APP] and re.search(r'fotoNota: \{ ada: .*fb\.simpanFotoBon\(d, t\)', t[APP]))
    return h


def periksa(t, diam=False):
    h, e = uji_wadah_bernama.jalan(susun(t))
    if h is None:
        if not diam: print('GAGAL: jsc tidak jalan —', e)
        return False
    h = h['hasil'] + periksa_statis(t); gagal = [x for x in h if not x['ok']]
    if not diam:
        for x in gagal: print('   ✗ ' + x['nama'] + ' → ' + str(x['ket'])[:700])
        print('MEJA UANG & GUDANG BERGAMBAR: %d lulus · %d gagal' % (len(h) - len(gagal), len(gagal)))
    return not gagal


MUTASI = [
    ('serok lewat dari penuh', KJ, "if (L.hitungTakar(k().W, baris, S()).lewat) return", "if (false) return"),
    ('serok dari karung habis', KJ, "if (!KJ.tkjMasihAda(x.sisaKg, n, H.takarKg)) return", "if (false) return"),
    ('serok kosong dicatat dua kali lipat', KJ, "const baris = L.tambahTakarDari(k().baris || [], x.merk, x.dari); if", "const baris = L.tambahTakarDari(L.tambahTakarDari(k().baris || [], x.merk, x.dari), x.merk, x.dari); if"),
    ('karung yang tidak cukup sekarung ikut ditawarkan', KL, "t.kg + 0.004 >= t.beratKarung", "t.kg > -9999"),
    ('harga sekarung diterima sebagai harga sekilo', KJ, "if (!v && n >= SEKARUNG) return yakin(", "if (false) return yakin("),
    ('harga sekarung salah bagi', KJ, "const n = Number(v) / k().berat;", "const n = Number(v) / 25;"),
    ('karung baru merek sama ditawarkan', KL, "filter((x) => !buka[x.merk])", "filter(() => true)"),
    ('ganti orang membuang isian diam-diam', U.JL, " || !!(TJ.adaIsi && TJ.adaIsi())", ""),
    ('kuli tercatat dua kali tanpa ditanya', KJ, "if (lalu) return yakin(", "if (false) return yakin("),
    ('uang yang sudah diambil terbaca jawaban baru', KJ, "if (boleh || tidak) tandaiDibuka(b.id);", ""),
    ('permintaan hitung ulang owner tidak terbaca', KJ, "bawah: x.alasan ? 'Kata owner: ' + x.alasan : ''", "bawah: ''"),
    ('mengisi wadah melupakan pembeli', KJ, "lanjut: dariJual ? 'LANJUT JUALAN' : 'SELESAI', ke: dariJual ? 'beras' : 'gudang'", "lanjut: 'SELESAI', ke: 'gudang'"),
    ('harga jauh tidak ditanya', KJ, "Math.abs(beda.persen) >= HARGA_JAUH", "false"),
    ('harga lama bocor ke tablet', KJ, "bawah: 'Harganya beda jauh dari biasanya. Sudah benar?'", "bawah: 'Biasanya ' + RP(beda.lalu)"),
    ('upah kuli tidak ikut terkirim', KJ, "bongkar: String(k().kuli || '')", "bongkar: ''"),
    ('kalimat ketuk sekali lagi tampil', KJ, "bawah: KJ.tkjTanpaKetuk(r.tolak)", "bawah: r.tolak"),
    ('nama lama jadi dua ejaan', KJ, "daftar.find((x) => kunciPelanggan(x) === kunciPelanggan(n)) || n", "n"),
    ('karyawan bisa membuka barang datang', KJ, "masuk: () => (tombolAkun(akun(), 'kedatangan').boleh ?", "masuk: () => (true ?"),
    ('bahan lebih dari gudang', KJ, "if (!b || n + sudah > b.sisaKg + 0.004) return", "if (false) return"),
    ('bungkus lebih dari berasnya', KJ, "if (n * x.ukuran > kgLepas() + 0.004) return", "if (false) return"),
    ('sisa besar dianggap susut', KJ, "if (lepas > kgBahan() * A.BATAS_SUSUT_ADUKAN) return ke('kSisa');", ""),
    ('sisa tidak kembali ke karung', KJ, "kg: Math.round((b.kg - c) * 100) / 100 };", "kg: b.kg };"),
    ('kantong tidak ikut terpotong', KJ, "kantongJumlah: x.kantong ? String(x.unit) : ''", "kantongJumlah: ''"),
    ('utang dibayar lebih dari utangnya', KJ, "const n = Math.min(uang, o.sisa);", "const n = uang;"),
    ('bayar kembar tidak ditanya', KJ, "yakinKembar: kedua });", "yakinKembar: true });"),
    ('kembalian salah', KJ, "kembali: cara === 'Tunai' ? uang - n : 0", "kembali: 0"),
    ('bukti bayar tidak diteruskan', KJ, "cetakBukti(bukti, false); }", "}"),
    ('lewat batas langsung diambil', KJ, "if (r.lewat && r.lewat.pakai) return uk({ n, boleh: r.lewat.boleh }, 'kLewat');", ""),
    ('tanya owner tanpa tanda uang belum diambil', KJ, "drafLaci(k().n, { tungguIzin: true })", "drafLaci(k().n)"),
    ('bayar pemasok tanpa nama pemasoknya', KJ, "pemasok: k().jenis === 'bayarBon' ? k().siapa || '' : ''", "pemasok: ''"),
    ('jawaban owner tertukar', KJ, "const boleh = b.status === 'disetujui';", "const boleh = b.status === 'ditolak';"),
    ('retur lebih dari yang dibeli', KJ, "if (q > paling + 0.004) return beri(", "if (false) return beri("),
    ('kemasan dibuka dijual lagi', KJ, "rtKondisi: x.dibuka ? 'tidak_utuh' : x.kondisi || null, rtPerKg: !!x.dibuka", "rtKondisi: 'utuh', rtPerKg: false"),
    ('uang kembali tidak dibulatkan di layar', KJ, "const u = bon ? n.nilai : RT.uangKembaliBulat(n.nilai);", "const u = n.nilai + 1;"),
    ('tukar bisa diutang', TJ, "${k < 0 && !tk ? tb('Ngutang', 'tjNgutang') : ''}", "${k < 0 ? tb('Ngutang', 'tjNgutang') : ''}"),
    ('batal tukar masih terikat', TJ, "keranjang: s.keranjang, tukar: null,", "keranjang: s.keranjang,"),
    ('koin tidak ikut', KJ, "receh: String(k().receh || ''), timbang: k().timbang || {}, amankan: v }", "receh: '', timbang: k().timbang || {}, amankan: v }"),
    ('angka hitungan hilang waktu mundur', KJ, "'kHitung', { ketik: lama ? String(lama) : '' }); },", "'kHitung', { ketik: '' }); },"),
    ('banyaknya koin terhitung rupiah', KJ, "if (v % 100) return beri(", "if (false) return beri("),
    ('wadah beda dicatat sesuai', KJ, "beda[x.W] ? 'lupa' : 'sesuai'", "'sesuai'"),
    ('pilihan jenis di Gudang tidak menyaring', KJ, "KJ.tkjHalaman(Z.daftar, hal,", "KJ.tkjHalaman(daftar, hal,"),
    ('nama buku karung terbuka tampil mentah', KL, "b.jenis === 'belakang' && b.merk ? b.merk", "b.jenis === 'x' && b.merk ? b.merk"),
    ('karung terbuka ditawarkan per karung utuh', KJ, "if (n0.buka) return", "if (false) return"),
    ('petak melar waktu disaring', KJ, "J.tjKisi(banyak || isi.length)", "J.tjKisi(isi.length)"),
    ('pilihan jenis di Gudang hilang', KJ, "'tkTulis', 'merek'), '', J.tjJenisNama)", "'tkTulis', 'merek'))"),
    ('karyawan bisa menutup toko', KJ, "(peranKanon(a.peran) !== 'penjagaLaci' || hakAkun(a, 'hitungLaci') === 'tidak')", "false"),
    ('halaman tanpa draf digambar', TJ, "if (KERJA.LAYAR[nama] && !KERJA.adaDraf()) nama = 'meja';", ""),
    ('gagal menulis dilaporkan tercatat', KJ, "if (r.tolak) { beri({ judul: 'Belum bisa', isi: 'Belum tercatat'", "if (false) { beri({ judul: 'Belum bisa', isi: 'Belum tercatat'"),
]


def main():
    asli = U.baca_semua()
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
