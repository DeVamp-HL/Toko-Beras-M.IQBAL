#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_jual_baru.py — uji logika layar JUAL sistem baru (baru/js/layar/jual-logika.js) di jsc, tanpa peramban.
Data = KOTAK PASIR kecil (ANGKA CONTOH) supaya bisa jalan di CI; kalau ada backup-batch-*.json lokal,
ditambah uji asap atas data toko (rak terisi, tidak melempar).

    python3 alat-uji/uji_jual_baru.py            → 0 lulus · 2 gagal
    python3 alat-uji/uji_jual_baru.py --kontrol  → kontrol positif: logika yang dirusak wajib ketahuan
"""
import os, re, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = bundel_baru.MODUL_DATA + ['baru/js/inti/format.js', 'baru/js/layar/arsip-logika.js', 'baru/js/layar/retur-logika.js', 'baru/js/layar/wadah-jual-logika.js', 'baru/js/layar/struk-logika.js', 'baru/js/layar/nego-logika.js', 'baru/js/layar/harga-tingkat-logika.js', 'baru/js/layar/faktur-logika.js', 'baru/js/layar/antar-logika.js', 'baru/js/layar/pesanan-logika.js', 'baru/js/layar/jual-logika.js', 'baru/js/layar/wadah-bernama-logika.js', 'baru/js/layar/stok-adukan-logika.js', 'baru/js/layar/setengah-logika.js', 'baru/js/layar/karcis-logika.js', 'baru/js/layar/batal-nota-logika.js', 'baru/js/layar/ganti-pembeli-logika.js', 'baru/js/layar/kg-liter-logika.js', 'baru/js/inti/struk-model.js']

# KOTAK PASIR — angka contoh, bukan angka toko
KOTAK = {
  'batchMasuk': [
    {'id': 'b1', 'tanggal': '2026-09-01', 'caraBayar': 'utang', 'biayaBongkar': 100000, 'merkList': [
      {'merk': 'Angsa', 'satuan': 'karung', 'beratKarung': 50, 'totalKg': 500, 'subtotalHarga': 6500000, 'hargaPerKg': 13000},
      {'merk': 'Angsa', 'satuan': 'karung', 'beratKarung': 25, 'totalKg': 250, 'subtotalHarga': 3300000, 'hargaPerKg': 13200},
      {'merk': 'IR64 Apex', 'satuan': 'karung', 'beratKarung': 50, 'totalKg': 300, 'subtotalHarga': 4200000, 'hargaPerKg': 14000}]},
  ],
  'katalogHargaKarung': [{'id': 'hk1', 'merk': 'Angsa', 'hargaPerKg': 13800}, {'id': 'hk2', 'merk': 'IR64 Apex', 'hargaPerKg': 14600}],
  'katalogHargaKemasan': [{'id': 'hm1', 'merk': 'Kembang', 'ukuran': 5, 'hargaPerUnit': 72000}, {'id': 'hm2', 'merk': 'Angsa', 'ukuran': 25, 'hargaPerUnit': 340000}],
  'katalogHargaLiteran': [{'id': 'hl1', 'merk': 'Angsa', 'hargaPerLiter': 13500}],
  'produksiKemasan': [{'id': 'p1', 'tanggal': '2026-09-02', 'namaProduk': 'Kembang', 'ukuranKemasan': 5, 'jumlahUnit': 40, 'hppPerUnit': 66000, 'merkSumber': 'IR64 Apex', 'kgDipakai': 200}],
  'stokBahanLiteran': [{'id': 'l1', 'tanggal': '2026-09-01', 'jenis': 'paperbag5l', 'tipe': 'beli', 'jumlah': 100, 'hargaTotal': 30500},
                       {'id': 'l2', 'tanggal': '2026-09-01', 'jenis': 'paperbag10l', 'tipe': 'beli', 'jumlah': 100, 'hargaTotal': 39500},
                       # karung bekas tercatat "beli" 1.000 lembar Rp1.000 → modal Rp1/lembar (pola salah satuan yang ada di buku toko; ANGKA CONTOH)
                       {'id': 'l3', 'tanggal': '2026-09-01', 'jenis': 'karungbekas', 'tipe': 'beli', 'jumlah': 1000, 'hargaTotal': 1000}],
  # putaran 15 — kantong kosong (wadah): 5 kg Kembang dibeli 100 lembar Rp112.500 (Rp1.125/lembar), 10 terpakai; 5 kg Putri Agri cuma opname 20 (tanpa harga beli)
  'stokBahanKemasan': [{'id': 'k1', 'tanggal': '2026-09-01', 'jenis': '5kg_kembang', 'tipe': 'beli', 'jumlah': 100, 'hargaTotal': 112500},
                       {'id': 'k2', 'tanggal': '2026-09-02', 'jenis': '5kg_kembang', 'tipe': 'pakai', 'jumlah': 10, 'hargaTotal': 0},
                       {'id': 'k3', 'tanggal': '2026-09-02', 'jenis': '5kg_putriagri', 'tipe': 'opname', 'jumlah': 20, 'hargaTotal': 0}],
  # harga jual wadah per lembar (katalog baru, id = jenis): kantong 5 kg Kembang Rp2.000, karung bekas Rp1.500, 5 kg Putri Agri Rp2.500; paper bag 10 L TIDAK diberi harga
  'hargaWadah': [{'id': '5kg_kembang', 'jenis': '5kg_kembang', 'harga': 2000, 'tanggal': '2026-09-10'}, {'id': 'karungbekas', 'jenis': 'karungbekas', 'harga': 1500, 'tanggal': '2026-09-10'},
                 {'id': '5kg_putriagri', 'jenis': '5kg_putriagri', 'harga': 2500, 'tanggal': '2026-09-10'}],
  'penjualan': [
    {'id': 's1', 'tanggal': '2026-09-19', 'jam': '08:10', 'caraBayar': 'Tunai', 'namaPelanggan': 'Bu Suti', 'jenis': 'kemasan', 'namaProduk': 'Kembang', 'ukuranKemasan': 5, 'jumlahUnit': 2, 'totalKg': 10, 'hargaTotal': 144000, 'hppTotalSaatJual': 132000, 'grupNota': 'g1'},
    {'id': 's2', 'tanggal': '2026-09-19', 'jam': '09:00', 'caraBayar': 'Kredit', 'namaPelanggan': 'Deka', 'jenis': 'karung', 'merkSumber': 'Angsa', 'beratKarungAcuan': 50, 'jumlahKarung': 1, 'totalKg': 50, 'hargaTotal': 690000, 'hppTotalSaatJual': 660000, 'grupNota': 'g2'},
    {'id': 's3', 'tanggal': '2026-09-18', 'jam': '10:00', 'caraBayar': 'Tunai', 'namaPelanggan': 'Bu Suti', 'jenis': 'kemasan', 'namaProduk': 'Kembang', 'ukuranKemasan': 5, 'jumlahUnit': 1, 'totalKg': 5, 'hargaTotal': 72000, 'hppTotalSaatJual': 66000, 'grupNota': 'g3'},
    {'id': 's4', 'tanggal': '2026-09-19', 'jam': '11:00', 'caraBayar': 'Tunai', 'namaPelanggan': '', 'jenis': 'literan', 'merkSumber': 'Angsa', 'jumlahLiter': 3, 'totalKg': 2.46, 'hargaTotal': 40500, 'hppTotalSaatJual': 32000, 'grupNota': 'g4', 'dibatalkan': True},
  ],
  'piutangMutasi': [{'id': 'm1', 'tanggal': '2026-08-20', 'namaPelanggan': 'Deka', 'tipe': 'saldoAwal', 'nominal': 200000}],
  'pelangganCatatan': [{'id': 'bu suti', 'nama': 'Bu Suti', 'catatan': 'warung depan pasar'}],
}

SKENARIO = r"""
var gagal = [], lulus = 0;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + ket : '')); }
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
setelSumber('cadangan', 'kotak pasir');
var s = keadaanAwal(); s.sekarang = new Date('2026-09-19T10:00:00');
function terap(p) { s = Object.assign({}, s, p); sinkronKeranjang(s); return p; }
function cacheAda(koleksi, id) { return cacheMentah(({ retur: 'retur', karantina: 'karantina' })[koleksi] || koleksi).some(function (d) { return String(d.id) === String(id); }); }
function chip(jalur, kunci, berat) { var r = susunRak(s); return r[jalur].find(function (c) { return c.kunci === kunci && (!berat || c.berat === berat); }); }

// ---- rak dibaca dari mesin (bukan hitungan sendiri)
var rak = susunRak(s);
ok('rak karung: tiga chip berharga, per ukuran (50 dulu) lalu TERMURAH dulu: Angsa 50 (690.000) · Apex 50 (730.000) · Angsa 25', rak.karung.length === 3 && rak.karung.map(function (c) { return c.nama + c.berat; }).join() === 'Angsa50,IR64 Apex50,Angsa25', JSON.stringify(rak.karung.map(function (c) { return c.nama + c.berat; })));
ok('harga karung Angsa 25 dari katalog KEMASAN (menang atas per kg): 340.000; Angsa 50 = 13.800 × 50', chip('karung', 'Angsa', 25).harga === 340000 && chip('karung', 'Angsa', 50).harga === 690000, chip('karung', 'Angsa', 50).harga);
ok('sisa Angsa: (750 − 50 terjual) / 50 = 14 karung; per 25 = 28', chip('karung', 'Angsa', 50).sisa === 14 && chip('karung', 'Angsa', 25).sisa === 28, chip('karung', 'Angsa', 50).sisa + '/' + chip('karung', 'Angsa', 25).sisa);
ok('kemasan Kembang 5: 40 dibuat − 3 terjual = 37, harga 72.000', rak.kemasan.length === 1 && rak.kemasan[0].sisa === 37 && rak.kemasan[0].harga === 72000, JSON.stringify(rak.kemasan));
ok('literan Angsa 13.500/L, sisa ±853 L (700 kg / 0,82)', rak.literan.length === 1 && rak.literan[0].harga === 13500 && rak.literan[0].sisa === 853.6, JSON.stringify(rak.literan));
ok('sering tanpa nama = yang laku 28 hari (Kembang 5 kg 2×, Angsa 50 1×; yang dibatalkan tidak dihitung)', rak.sering.length === 2 && rak.sering[0].nama === 'Kembang' && rak.sering[0].kali === 2, JSON.stringify(rak.sering.map(function (c) { return c.nama + ':' + c.kali; })));
terap({ pelanggan: 'bu suti' }); ok('sering untuk Bu Suti (kunci nama tak peduli huruf besar): Kembang 5 kg 2×', susunRak(s).sering.length === 1 && susunRak(s).sering[0].kali === 2); terap({ pelanggan: '' });

// ---- keranjang: ketuk chip → jumlah → masuk
terap(ketukChip(s, chip('karung', 'Angsa', 50))); ok('ketuk chip membuka lembar jumlah', s.lembar === 'jumlah' && s.pilih.kunci === 'Angsa');
terap(tekanTuts(s, '2')); terap(masukkan(s));
ok('2 karung Angsa 50 masuk: hargaTotal 1.380.000, totalKg 100, hpp dari mesin', s.keranjang.length === 1 && s.keranjang[0].trx.hargaTotal === 1380000 && s.keranjang[0].trx.totalKg === 100 && s.keranjang[0].trx.hppTotalSaatJual > 0 && s.keranjang[0].trx.jenis === 'karung', JSON.stringify(s.keranjang[0]));
ok('sesudah masuk, chip Angsa 50 bebas tinggal 12 (langit-langit ikut keranjang aktif)', chip('karung', 'Angsa', 50).sisa === 12, chip('karung', 'Angsa', 50).sisa);
terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '13' }); var p = masukkan(s);
ok('minta 13 padahal bebas 12 → DITOLAK, kalimat menyebut yang bebas', s.keranjang.length === 1 && /bebas dijual sekarang 12 karung/.test(p.kabar) && p.kabarAwas, p.kabar); terap(p);
terap({ ketik: '1,5' }); terap(masukkan(s)); ok('1,5 karung boleh (setengah sack) → baris kedua 75 kg', s.keranjang.length === 2 && s.keranjang[1].trx.totalKg === 75, JSON.stringify(s.keranjang.map(function (b) { return b.trx.totalKg; })));
terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '0,3' }); p = masukkan(s); ok('0,3 karung ditolak (bukan kelipatan setengah)', s.keranjang.length === 2 && /setengah/.test(p.kabar), p.kabar);
ok('tuts koma BOLEH untuk karung (setengah karung, owner 22 Sep) dan literan, TIDAK untuk kemasan', tekanTuts(Object.assign({}, s, { ketik: '1' }), ',').ketik === '1,' && tekanTuts(Object.assign({}, s, { ketik: '1', pilih: rak.kemasan[0] }), ',').ketik === undefined && tekanTuts(Object.assign({}, s, { ketik: '1,', pilih: rak.literan[0] }), ',').ketik === undefined, JSON.stringify(tekanTuts(Object.assign({}, s, { ketik: '1' }), ',')));
terap({ lembar: null, pilih: null, ketik: '' });

// ---- tagihan & pembulatan (Tunai + Bon dibulatkan, QRIS persis)
terap({ keranjang: [], potongan: 0 }); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '1,3' }); terap(masukkan(s));
var t = hitungTagihan(s);
ok('1,3 L × 13.500 = 17.550 → tunai ditagih 18.000 (bulat +450)', t.subtotal === 17550 && t.bulat === 450 && t.total === 18000, JSON.stringify(t));
ok('literan 1,3 L: totalKg = 1,3 × 0,82 = 1,066; di bawah 5 L tanpa kantong', s.keranjang[0].trx.totalKg === 1.066 && !s.keranjang[0].trx.kemasanLiteran, JSON.stringify(s.keranjang[0].trx));
terap(pilihCara(s, 'Kredit')); t = hitungTagihan(s); ok('BON ikut dibulatkan: 18.000', t.total === 18000 && t.bulat === 450);
terap(pilihCara(s, 'QRIS')); t = hitungTagihan(s); ok('QRIS persis 17.550', t.total === 17550 && t.bulat === 0);
terap(pilihCara(s, 'Tunai')); terap(setelPotongan(s, 2550)); t = hitungTagihan(s); ok('potongan 2.550 → bersih 15.000, pas bulat, total 15.000', t.potongan === 2550 && t.bersih === 15000 && t.bulat === 0 && t.total === 15000, JSON.stringify(t));
terap(setelPotongan(s, 99999999)); ok('potongan dijepit ke subtotal (tidak bisa minus)', hitungTagihan(s).potongan === 17550); terap(setelPotongan(s, 0));

// ---- literan ≥ 5 L membawa kantong (biaya masuk HPP, bukan harga)
terap({ keranjang: [] }); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '6' }); terap(masukkan(s));
ok('6 L: kantong 10 L × 1 masuk HPP (395), harga tetap 6 × 13.500', s.keranjang[0].trx.kemasanLiteran === 'paperbag10l' && s.keranjang[0].trx.biayaKemasanLiteran === 395 && s.keranjang[0].trx.hargaTotal === 81000 && s.keranjang[0].trx.hppTotalSaatJual - Math.round(chip('literan', 'Angsa').hppPerKg * s.keranjang[0].trx.totalKg) === 395, JSON.stringify(s.keranjang[0].trx));

// ---- uang, kembalian, kurang → sisa jadi bon
terap({ keranjang: [] }); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '3' }); terap(masukkan(s)); // 216.000
terap(tambahUang(s, 100000)); terap(tambahUang(s, 100000)); t = hitungTagihan(s);
ok('bayar 200.000 dari 216.000 → kurang 16.000, sisa jadi bon', t.kurang === 16000 && t.sisaJadiBon === true && t.kembalian === 0, JSON.stringify(t));
ok('tanpa nama: nota DITAHAN, alasannya sisa jadi bon', /sisanya jadi bon/.test(alasanTolak(s)), alasanTolak(s));
terap({ pelanggan: 'Deka' }); ok('B2: ada nama tapi belum terdaftar → sisa jadi bon kena KR1 (owner 17 Nov: bayar kurang ikut batas)', /kurang Rp16\.000 \(jadi bon\).*belum terdaftar/.test(alasanTolak(s)), alasanTolak(s));
terap({ kreditDibuka: true }); ok('ada nama + owner membuka kredit sekali: sah', alasanTolak(s) === '', alasanTolak(s));
ok('nama ada → simpanNota sah (dokumen tersusun)', !simpanNota(s, { tanggal: '2026-09-19', jam: '10:00', idUnik: function () { return 1; } }).tolak);
terap({ kreditDibuka: false });
terap(uangPas(s)); t = hitungTagihan(s); ok('PAS → kembalian 0, tidak kurang', t.uang === 216000 && t.kembalian === 0 && t.kurang === 0);
terap({ uang: 0 }); terap(tambahUang(s, 100000)); terap(tambahUang(s, 100000)); terap(tambahUang(s, 20000)); ok('220.000 → kembalian 4.000', hitungTagihan(s).kembalian === 4000);
terap({ uang: 0 }); ok('tunai tanpa uang diterima ditolak', /uang yang diterima/.test(alasanTolak(s)));
terap(pilihCara(s, 'Kredit')); terap({ pelanggan: '' }); ok('bon tanpa nama ditolak', /nama/.test(alasanTolak(s))); terap({ pelanggan: 'Deka' }); ok('bon Deka dikunci KR1 — belum terdaftar di buku Pelanggan', /belum terdaftar/.test(alasanTolak(s)), alasanTolak(s)); terap({ kreditDibuka: true }); ok('owner buka kredit sekali → sah', alasanTolak(s) === ''); terap({ kreditDibuka: false });
// rata 90 hari (infoKreditPelanggan) memakai jam ASLI (Date.now). Nota Deka bertanggal 19 Sep 2026 → sejak 18 Des 2026 WIB keluar jendela 90 hari
// dan uji gagal palsu (PR #265). Jam dikunci ke 1 Des 2026 seperti kasus C di bawah, lalu dikembalikan.
var jamAsliI = Date.now; Date.now = function () { return new Date('2026-12-01T10:00:00').getTime(); };
var info = infoPelanggan('Deka'); Date.now = jamAsliI; ok('info kredit Deka: sisa bon 890.000 (saldo awal 200.000 + kredit 690.000), rata 90 hari dari mesin', info.sisa === 890000 && info.rataBulanan === 230000, JSON.stringify(info));

// ---- nego
terap(pilihCara(s, 'Tunai')); var id = s.keranjang[0].id;
p = terapkanNego(s, id, 200); ok('nego di bawah lantai Rp500 ditolak', /paling rendah Rp500/.test(p.kabar) && s.keranjang[0].trx.hargaSatuan === 72000);
terap(terapkanNego(s, id, 70000)); ok('nego 70.000 → total 210.000, ditandai nego', s.keranjang[0].trx.hargaTotal === 210000 && s.keranjang[0].trx.nego === true && !s.kabarAwas);
// owner 7 Okt (JS2-C dikunci 18 Sep): di bawah modal hanya yang diizinkan (bawaan: owner) DENGAN alasan — tanpa alasan harganya tidak berubah
p = terapkanNego(s, id, 60000); ok('nego di bawah modal (66.000) tanpa alasan DITAHAN: harga tetap, kalimat minta alasan & menyebut modalnya (owner)', s.keranjang[0].trx.hargaTotal === 210000 && p.kabarAwas && /di bawah modal Rp66\.000/.test(p.kabar) && /alasan/.test(p.kabar) && !p.keranjang, p.kabar);
terap({ negoAlasan: 'karung sobek' }); terap(terapkanNego(s, id, 60000)); ok('nego di bawah modal DENGAN alasan → dipakai & DIBERI TAHU (rugi per kemasan, alasannya tercatat di baris)', s.keranjang[0].trx.hargaTotal === 180000 && s.kabarAwas && /di bawah modal/.test(s.kabar) && s.keranjang[0].trx.negoStatus === 'bawahModal' && s.keranjang[0].trx.negoAlasan === 'karung sobek' && s.negoAlasan === '', s.kabar + ' · ' + JSON.stringify(s.keranjang[0].trx));
terap(ubahJumlahBaris(s, id, 1)); ok('+1 unit memakai harga nego: 4 × 60.000', s.keranjang[0].trx.jumlah === 4 && s.keranjang[0].trx.hargaTotal === 240000, JSON.stringify(s.keranjang[0].trx));
terap(ubahJumlahBaris(s, id, -4)); ok('−4 → baris hilang', s.keranjang.length === 0);

// ---- antrean: parkir MEMEGANG stok
terap({ keranjang: [], pelanggan: 'Bu Ani', uang: 0, cara: 'Tunai' }); terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '5' }); terap(masukkan(s));
terap(parkir(s)); ok('parkir: keranjang kosong, antrean 1 bernama, id aktif baru', s.keranjang.length === 0 && s.antrean.length === 1 && s.antrean[0].beku.pelanggan === 'Bu Ani' && s.aktifId === 2 && s.pelanggan === '');
ok('chip Angsa 50 sekarang bebas 9 (14 − 5 yang dipegang Bu Ani) dan menyebut yang dipegang', chip('karung', 'Angsa', 50).sisa === 9 && chip('karung', 'Angsa', 50).dipegang === 250, chip('karung', 'Angsa', 50).sisa + '/' + chip('karung', 'Angsa', 50).dipegang);
terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '10' }); p = masukkan(s);
ok('Pak Budi minta 10 → ditolak, kalimat menyebut BU ANI memegang 250 kg', /bebas dijual sekarang 9 karung/.test(p.kabar) && /Bu Ani masih memegang 250 kg/.test(p.kabar), p.kabar);
terap({ ketik: '3' }); terap(masukkan(s)); ok('3 karung boleh untuk pembeli kedua', s.keranjang.length === 1);
ok('literan Angsa juga berkurang karena kolam kg sama: (700 − 250 − 150) / 0,82', chip('literan', 'Angsa').sisa === Math.floor(300 / 0.82 * 10) / 10, chip('literan', 'Angsa').sisa);
terap(pakaiAntrean(s, 1)); ok('membuka struk Bu Ani MEMARKIR yang sedang jalan (bukan dibuang) dan memulihkan 5 karung', s.keranjang.length === 1 && s.keranjang[0].trx.jumlahKarung === 5 && s.pelanggan === 'Bu Ani' && s.antrean.length === 1 && s.antrean[0].beku.items[0].trx.jumlahKarung === 3, JSON.stringify(s.antrean));
terap(buangAntrean(s, s.antrean.length ? s.antrean[0].id : 0)); ok('buang struk → stoknya bebas lagi: 14 − 5 aktif = 9', s.antrean.length === 0 && chip('karung', 'Angsa', 50).sisa === 9);
terap(pembeliLain(s)); ok('pembeli lain = parkir', s.antrean.length === 1 && s.keranjang.length === 0);

// ---- pelanggan & hari ini
var d = daftarPelanggan(''); ok('daftar pelanggan: Bu Suti (terdaftar ✓, 2× belanja) & Deka (bon 890.000)', d.length === 2 && d.find(function (o) { return o.nama === 'Bu Suti'; }).terdaftar === true && d.find(function (o) { return o.nama === 'Deka'; }).sisaBon === 890000, JSON.stringify(d));
ok('cari "dek" menyempit', daftarPelanggan('dek').length === 1);
var hi = hariIni(s); ok('hari ini 19 Sep: 2 baris, 2 nota, omzet 834.000, Tunai 144.000 · Kredit 690.000', hi.baris === 2 && hi.nota === 2 && hi.omzet === 834000 && hi.perCara.Tunai === 144000 && hi.perCara.Kredit === 690000, JSON.stringify(hi))
ok('39b-19 retur hari ini 30.000 (refund 25.000 + selisih tukar 5.000): omzet "Hari ini" 804.000 (penjualan − uang retur, = omzet mesin laba / Laporan), per cara bayar tetap penjualan, retur disebut sendiri → Σ menutup',
  denganCacheSementara([{ koleksi: 'retur', data: { id: 'rtJ19', tanggal: '2026-09-19', jam: '11:00', nominalRefund: 25000, selisihHargaTukar: 5000, kondisi: 'utuh' } }], function () { var h = hariIni(s);
    return h.omzet === 804000 && h.retur === 30000 && h.perCara.Tunai === 144000 && h.perCara.Kredit === 690000 && h.perCara.Tunai + h.perCara.Kredit - h.retur === h.omzet && h.omzet === hitungLabaRentang(function (t) { return t === '2026-09-19'; }).omzetPenuh; }),
  JSON.stringify(denganCacheSementara([{ koleksi: 'retur', data: { id: 'rtJ19', tanggal: '2026-09-19', jam: '11:00', nominalRefund: 25000, selisihHargaTukar: 5000, kondisi: 'utuh' } }], function () { return hariIni(s); })));;

// ================= PUTARAN 2: MENCATAT NOTA (bentuk dokumen = simpanKeranjangJual index.html) =================
var __id = 1000; var W = { tanggal: '2026-09-19', jam: '10:15', idUnik: function () { __id += 1; return __id; } };
function mulaiNota() { terap({ tukar: null, keranjang: [], pelanggan: '', cara: 'Tunai', uang: 0, potongan: 0, kreditDibuka: false, antrean: [], lembar: null, notaTerakhir: null, pesananId: null, namaRepack: '', penggantiTanya: null, ketik: '' }); }
// A. tunai + potongan + pembulatan: literan 1,3 L (17.550) + Kembang 5 kg (72.000) = 89.550; potongan 1.000 → 88.550 → bulat +450 = 89.000; uang 100.000
mulaiNota(); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '1,3' }); terap(masukkan(s)); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s));
terap(setelPotongan(s, 1000)); terap(tambahUang(s, 100000));
var N = susunNotaDokumen(s, W); var pj = N.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).map(function (x) { return x.data; });
ok('A: dua dokumen penjualan, tidak ada dokumen lain (1,3 L tanpa kantong)', N.dokumen.length === 2 && pj.length === 2, JSON.stringify(N.dokumen.map(function (x) { return x.koleksi; })));
ok('A: potongan proporsional — 196 ke literan, sisa 804 ke Kembang (jumlahnya PERSIS 1.000)', pj[0].potonganTransaksi === 196 && pj[1].potonganTransaksi === 804, JSON.stringify([pj[0].potonganTransaksi, pj[1].potonganTransaksi]));
ok('A: pembulatan 450 melekat ke baris TERAKHIR: 72.000 − 804 + 450 = 71.646; literan 17.354; total 89.000', pj[1].pembulatan === 450 && pj[1].hargaTotal === 71646 && pj[0].hargaTotal === 17354 && !pj[0].pembulatan && N.totalBayar === 89000, JSON.stringify(pj.map(function (p) { return p.hargaTotal; })));
ok('A: tiap baris membawa uangDiterima 100.000 & kembalian 11.000, caraBayar Tunai, trxId sama, id unik, tanggal/jam tetap', pj.every(function (p) { return p.uangDiterima === 100000 && p.kembalian === 11000 && p.caraBayar === 'Tunai' && p.trxId === N.trxId && p.tanggal === '2026-09-19' && p.jam === '10:15'; }) && pj[0].id !== pj[1].id, JSON.stringify(pj));
ok('A: bentuk baris = index.html: literan {jenis, merkSumber, jumlahLiter, rasioPakai, totalKg, namaProduk, hppTotalSaatJual, hargaTotal, hargaAsliSatuan}; tanpa sisa isian layar', ['jenis', 'merkSumber', 'jumlahLiter', 'rasioPakai', 'totalKg', 'namaProduk', 'hppTotalSaatJual', 'hargaTotal', 'hargaAsliSatuan', 'namaPelanggan'].every(function (k) { return k in pj[0]; }) && ['label', 'satuan', 'jumlah', 'hargaSatuan', 'hargaAsli', 'nego'].every(function (k) { return !(k in pj[0]); }), JSON.stringify(Object.keys(pj[0])));
ok('A: kemasan {namaProduk, ukuranKemasan, jumlahUnit, totalKg}; hargaAsliSatuan = harga daftar 72.000; tanpa negoSelisih', pj[1].jenis === 'kemasan' && pj[1].ukuranKemasan === 5 && pj[1].jumlahUnit === 1 && pj[1].totalKg === 5 && pj[1].hargaAsliSatuan === 72000 && !('negoSelisih' in pj[1]), JSON.stringify(pj[1]));
ok('A: ringkasannya menyebut potongan, pembulatan, kembalian', /potongan Rp1\.000/.test(N.ringkas) && /dibulatkan \+Rp450/.test(N.ringkas) && /kembalian Rp11\.000/.test(N.ringkas), N.ringkas);
// B. bayar sebagian: Kembang × 3 = 216.000, uang 200.000, Deka (belum terdaftar). B2 (owner 17 Nov 2026): sisa yang jadi bon IKUT KR1 / batas kredit
// (dulu lolos — celah bayar-kurang-Rp1.000) → ditolak; owner membuka kredit sekali → sah
mulaiNota(); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '3' }); terap(masukkan(s)); terap(tambahUang(s, 200000)); terap({ pelanggan: 'Deka' });
var R0 = simpanNota(s, W); ok('B2: bayar kurang Deka (belum terdaftar) DITOLAK KR1 — kekurangan 16.000 jadi bon ikut batas', !!R0.tolak && /kurang Rp16\.000/.test(R0.tolak) && /belum terdaftar/.test(R0.tolak), R0.tolak);
terap({ kreditDibuka: true });
var R = simpanNota(s, W); ok('B: sah sesudah owner membuka kredit sekali (tanda kreditDibukaOwner di nota)', !R.tolak, R.tolak);
N = R.nota; pj = N.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).map(function (x) { return x.data; }); var pt = N.dokumen.filter(function (x) { return x.koleksi === 'piutangMutasi'; }).map(function (x) { return x.data; });
ok('B: baris jadi KREDIT penuh 216.000 tanpa uangDiterima; satu pelunasan piutang 200.000 caraBayar Tunai, dicatatDi sistem', pj[0].caraBayar === 'Kredit' && pj[0].hargaTotal === 216000 && !('uangDiterima' in pj[0]) && pt.length === 1 && pt[0].tipe === 'bayar' && pt[0].nominal === 200000 && pt[0].caraBayar === 'Tunai' && pt[0].namaPelanggan === 'Deka' && pt[0].dicatatDi === 'sistem' && /sisa Rp16\.000 jadi piutang/.test(pt[0].catatan), JSON.stringify(N.dokumen));
ok('B: ringkasan menyebut dibayar & BON atas nama', /dibayar Rp200\.000 · BON Rp16\.000 atas nama Deka/.test(N.ringkas), N.ringkas);
var utangSebelum = hitungPiutang().find(function (x) { return x.kunci === 'deka'; }).sisa; var stokSebelum = chip('kemasan', 'Kembang|5').sisa;
terapkanKeCache(N.dokumen); terap(R.patch);
ok('B: sesudah dicatat — bon Deka naik 16.000; stok Kembang 5 tetap 34 (3 pindah dari keranjang ke terjual); keranjang kosong, notaTerakhir terisi', hitungPiutang().find(function (x) { return x.kunci === 'deka'; }).sisa === utangSebelum + 16000 && chip('kemasan', 'Kembang|5').sisa === stokSebelum && stokSebelum === 34 && s.keranjang.length === 0 && s.notaTerakhir && s.notaTerakhir.idPenjualan.length === 1, hitungPiutang().find(function (x) { return x.kunci === 'deka'; }).sisa + ' / ' + chip('kemasan', 'Kembang|5').sisa);
ok('B: Hari ini ikut naik: 3 baris, omzet 834.000 + 216.000', hariIni(s).baris === 3 && hariIni(s).omzet === 1050000, JSON.stringify(hariIni(s)));
// G. batalkan nota barusan: baris ditandai dibatalkan, pelunasan sebagiannya dilepas → angka pulih
var P = susunPembatalan(s.notaTerakhir, 'uji'); ok('G: pembatalan = 1 dokumen penjualan bertanda dibatalkan + hapus 1 pelunasan piutang', P.dokumen.length === 1 && P.dokumen[0].data.dibatalkan === true && P.dokumen[0].data.alasanKoreksi === 'uji' && P.hapus.length === 1 && P.hapus[0].koleksi === 'piutangMutasi', JSON.stringify(P));
terapkanKeCache(P.dokumen); terapkanKeCache(P.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));
ok('G: sesudah dibatalkan — bon Deka pulih, stok Kembang kembali 37, omzet hari ini kembali', hitungPiutang().find(function (x) { return x.kunci === 'deka'; }).sisa === utangSebelum && chip('kemasan', 'Kembang|5').sisa === stokSebelum + 3 && hariIni(s).omzet === 834000, hitungPiutang().find(function (x) { return x.kunci === 'deka'; }).sisa + ' / ' + chip('kemasan', 'Kembang|5').sisa);
// C. KR1 untuk bon murni
mulaiNota(); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); terap(pilihCara(s, 'Kredit')); terap({ pelanggan: 'Deka' });
ok('C: Deka belum terdaftar → KR1 mengunci bon', /belum terdaftar/.test(alasanTolak(s)), alasanTolak(s));
terap({ kreditDibuka: true }); R = simpanNota(s, W); ok('C: owner membuka kredit sekali → sah, baris membawa kreditDibukaOwner', !R.tolak && R.nota.dokumen[0].data.kreditDibukaOwner === true, R.tolak);
// syarat bon (kunciKr1 → fkSyaratBon) memakai jam ASLI (Date.now), bukan s.sekarang: "≥ 2 nota dalam 90 hari" DAN "langganan ≥ 1 bulan". Nota Bu Suti
// bertanggal 18 & 19 Sep 2026 — dulu lulus karena jam asli kebetulan di antara 18 Okt dan 16 Des 2026; sejak 17 Des gagal palsu. Jam dikunci ke 1 Des 2026
// (langganan 2½ bulan, kedua nota masih dalam 90 hari) selama dua kasus berikut, lalu dikembalikan.
var jamAsliC = Date.now; Date.now = function () { return new Date('2026-12-01T10:00:00').getTime(); };
terap({ kreditDibuka: false, pelanggan: 'Bu Suti' }); ok('C: Bu Suti terdaftar, batas 2× belanja bulanan (rata 72.000 → 144.000): 72.000 boleh', alasanTolak(s) === '', alasanTolak(s));
terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '2' }); terap(masukkan(s)); ok('C: 216.000 melewati batas 144.000 → dikunci', /Melewati batas kredit Rp144\.000/.test(alasanTolak(s)), alasanTolak(s));
Date.now = jamAsliC;
// 39b no. 9: "buka kredit SEKALI" milik STRUK — ikut diparkir, tidak bocor ke pembeli berikutnya, pulih saat struknya dibuka lagi
mulaiNota(); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); terap(pilihCara(s, 'Kredit')); terap({ pelanggan: 'Deka', kreditDibuka: true });
ok('39b-9: bon Deka (belum terdaftar) dibuka owner → sah', alasanTolak(s) === '', alasanTolak(s));
terap(pembeliLain(s)); var idK9 = s.antrean.length ? s.antrean[0].id : -1;
ok('39b-9: sesudah Pembeli lain, keranjang baru TIDAK mewarisi buka kredit; struk Deka yang diparkir membawanya', s.kreditDibuka === false && s.antrean.length === 1 && s.antrean[0].beku.kreditDibuka === true, JSON.stringify([s.kreditDibuka, s.antrean.map(function (a) { return a.beku.kreditDibuka; })]));
terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); terap(pilihCara(s, 'Kredit')); terap({ pelanggan: 'Eko Contoh' });
ok('39b-9: pembeli berikutnya (belum terdaftar, bon murni) tetap dikunci KR1', /belum terdaftar/.test(alasanTolak(s)), alasanTolak(s));
terap({ kreditDibuka: false }); terap(pakaiAntrean(s, idK9));
ok('39b-9: struk Deka dibuka lagi → buka kreditnya pulih (sah tanpa diketuk ulang); struk Eko yang ikut diparkir tidak bertanda', s.pelanggan === 'Deka' && s.kreditDibuka === true && alasanTolak(s) === '' && s.antrean.length === 1 && s.antrean[0].beku.kreditDibuka === false, JSON.stringify([s.pelanggan, s.kreditDibuka, alasanTolak(s), s.antrean.map(function (a) { return a.beku.kreditDibuka; })]));
mulaiNota(); terap({ kreditDibuka: false });
// D. literan ≥ 5 L: dokumen pemakaian kantong ikut, id = id + 1
mulaiNota(); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '6' }); terap(masukkan(s)); terap(uangPas(s));
N = susunNotaDokumen(s, W); var bh = N.dokumen.filter(function (x) { return x.koleksi === 'stokBahanLiteran'; })[0]; pj = N.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; })[0].data;
ok('D: dokumen stokBahanLiteran {id: id+1, tipe pakai, jenis paperbag10l, jumlah 1, hargaTotal 0}', bh && bh.data.id === pj.id + 1 && bh.data.tipe === 'pakai' && bh.data.jenis === 'paperbag10l' && bh.data.jumlah === 1 && bh.data.hargaTotal === 0 && /penjualan literan id/.test(bh.data.catatan), JSON.stringify(bh));
ok('D: Tunai PAS → uangDiterima = total, kembalian 0; pembulatan 0 (81.000 pas)', pj.uangDiterima === 81000 && pj.kembalian === 0 && !pj.pembulatan, JSON.stringify(pj));
// E. nego: hargaAsliSatuan tetap harga daftar, negoSelisih negatif
mulaiNota(); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '2' }); terap(masukkan(s)); terap(terapkanNego(s, s.keranjang[0].id, 70000)); terap(uangPas(s));
pj = susunNotaDokumen(s, W).dokumen[0].data; ok('E: nego 70.000: hargaTotal 140.000, hargaAsliSatuan 72.000, negoSelisih −2.000', pj.hargaTotal === 140000 && pj.hargaAsliSatuan === 72000 && pj.negoSelisih === -2000, JSON.stringify(pj));
// F. stok dicek ulang saat mencatat: penjualan lain masuk sesudah keranjang diisi
mulaiNota(); terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '14' }); terap(masukkan(s)); terap(uangPas(s)); ok('F: 14 karung sah sekarang', !simpanNota(s, W).tolak);
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'sX', tanggal: '2026-09-19', jam: '10:20', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 2, totalKg: 100, hargaTotal: 1380000, hppTotalSaatJual: 1300000 } }]);
R = simpanNota(s, W); ok('F: 2 karung terjual di perangkat lain → mencatat 14 DITAHAN: bebas tinggal 12', /bebas dijual tinggal 12 karung/.test(R.tolak || ''), R.tolak);
terapkanKeCache([{ koleksi: 'penjualan', hapus: 'sX' }]);

// ================= PUTARAN 3: paritas Jual lama =================
W.kini = '2026-09-19T03:15:00.000Z';
// H. REPACKING DADAKAN: kg bebas dari kolam karung, harga per kg katalog, nama jual bebas
mulaiNota(); rak = susunRak(s);
ok('H: rak repack = merek berharga per kg: Angsa 13.800/kg & Apex 14.600/kg, satuan kg, sisa Angsa ±700 kg', rak.repack.length === 2 && rak.repack[0].kunci === 'Angsa' && rak.repack[0].harga === 13800 && rak.repack[0].satuan === 'kg' && rak.repack[0].sisa === 700, JSON.stringify(rak.repack));
terap(ketukChip(s, chip('repack', 'Angsa'))); terap(tekanTuts(s, '1')); terap(tekanTuts(s, '2')); terap(tekanTuts(s, ',')); terap(tekanTuts(s, '5'));
ok('H: tuts koma boleh untuk repack (12,5)', s.ketik === '12,5', s.ketik);
terap({ namaRepack: 'Angsa eceran 12,5' }); terap(masukkan(s));
ok('H: baris repacking {jenis repacking, merkSumber Angsa, namaProduk dari ketikan, totalKg 12,5, hargaTotal 172.500, HPP 12,5 × hpp/kg}', s.keranjang.length === 1 && s.keranjang[0].trx.jenis === 'repacking' && s.keranjang[0].trx.merkSumber === 'Angsa' && s.keranjang[0].trx.namaProduk === 'Angsa eceran 12,5' && s.keranjang[0].trx.totalKg === 12.5 && s.keranjang[0].trx.hargaTotal === 172500 && s.keranjang[0].trx.hppTotalSaatJual === Math.round(chip('repack', 'Angsa').hppPerKg * 12.5) && s.namaRepack === '', JSON.stringify(s.keranjang[0].trx));
ok('H: kolam kg SAMA — chip karung Angsa 50 bebas 13 (687,5 kg), literan & repack ikut turun', chip('karung', 'Angsa', 50).sisa === 13.5 && chip('repack', 'Angsa').sisa === 687.5 && chip('literan', 'Angsa').sisa === Math.floor(687.5 / 0.82 * 10) / 10, chip('karung', 'Angsa', 50).sisa + '/' + chip('repack', 'Angsa').sisa);
terap(ketukChip(s, chip('repack', 'Angsa'))); terap({ ketik: '700' }); p = masukkan(s); ok('H: minta 700 kg padahal bebas 687,5 → ditolak', s.keranjang.length === 1 && /bebas dijual sekarang 687,5 kg/.test(p.kabar), p.kabar); terap({ lembar: null, pilih: null, ketik: '' });
terap(ubahJumlahBaris(s, s.keranjang[0].id, 1)); ok('H: +1 kg → 13,5 kg, nama jual dipertahankan', s.keranjang[0].trx.totalKg === 13.5 && s.keranjang[0].trx.namaProduk === 'Angsa eceran 12,5' && s.keranjang[0].trx.hargaTotal === 186300, JSON.stringify(s.keranjang[0].trx));
terap(uangPas(s)); pj = susunNotaDokumen(s, W).dokumen[0].data;
ok('H: dokumen repacking = bentuk index.html 19333: {jenis, merkSumber, namaProduk, totalKg, hppTotalSaatJual, hargaTotal, hargaAsliSatuan} tanpa jumlahKarung/jumlahLiter', pj.jenis === 'repacking' && pj.totalKg === 13.5 && pj.hargaAsliSatuan === 13800 && !('jumlahKarung' in pj) && !('jumlahLiter' in pj) && !('jumlah' in pj) && !('label' in pj), JSON.stringify(pj));
terap(ketukChip(s, chip('repack', 'IR64 Apex'))); terap({ ketik: '5' }); terap(masukkan(s)); ok('H: tanpa nama ketikan → nama jual = merek', s.keranjang[1].trx.namaProduk === 'IR64 Apex' && s.keranjang[1].trx.label === 'Repack IR64 Apex', s.keranjang[1].trx.label);
ok('H: ringkasan hari ini mengenal repacking', /^Repack /.test((function () { terapkanKeCache([{ koleksi: 'penjualan', data: Object.assign({}, pj, { id: 'sR', tanggal: '2026-09-19' }) }]); var r = hariIni(s).terakhir.find(function (x) { return /Repack/.test(x.teks); }); terapkanKeCache([{ koleksi: 'penjualan', hapus: 'sR' }]); return r ? r.teks : ''; })()));
// I. BONUS kemasan +1: stok & HPP ikut, uang tidak
mulaiNota(); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '10' }); terap(masukkan(s)); id = s.keranjang[0].id;
terap(toggleBonus(s, id)); var tb = s.keranjang[0].trx;
ok('I: bonus → jumlahUnit 11, totalKg 55, HPP 11 × 66.000, hargaTotal TETAP 10 × 72.000, bonusUnit 1', tb.jumlahUnit === 11 && tb.totalKg === 55 && tb.hppTotalSaatJual === 726000 && tb.hargaTotal === 720000 && tb.bonusUnit === 1 && tb.jumlah === 10, JSON.stringify(tb));
ok('I: stok Kembang bebas 37 − 11 = 26 (bonus memotong stok)', chip('kemasan', 'Kembang|5').sisa === 26, chip('kemasan', 'Kembang|5').sisa);
terap(ubahJumlahBaris(s, id, 1)); ok('I: +1 unit bayar → 11 bayar + 1 bonus = 12 unit, uang 11 × 72.000', s.keranjang[0].trx.jumlahUnit === 12 && s.keranjang[0].trx.hargaTotal === 792000 && s.keranjang[0].trx.bonusUnit === 1, JSON.stringify(s.keranjang[0].trx));
terap(ubahJumlahBaris(s, id, 25)); ok('I: 36 bayar + 1 bonus = 37 = pas stok → boleh', s.keranjang[0].trx.jumlahUnit === 37, JSON.stringify(s.keranjang[0].trx));
p = ubahJumlahBaris(s, id, 1); ok('I: 37 bayar + bonus = 38 > 37 → ditolak, kalimat menyebut termasuk bonus', /termasuk bonus/.test(p.kabar) && s.keranjang[0].trx.jumlahUnit === 37, p.kabar);
terap(toggleBonus(s, id)); ok('I: bonus dilepas → 36 unit, tanpa bonusUnit', s.keranjang[0].trx.jumlahUnit === 36 && !('bonusUnit' in s.keranjang[0].trx), JSON.stringify(s.keranjang[0].trx));
terap(ubahJumlahBaris(s, id, 1)); p = toggleBonus(s, id); ok('I: 37 bayar, minta bonus → stok tidak cukup, ditolak', /Bonus butuh 1 unit lagi/.test(p.kabar) && !s.keranjang[0].trx.bonusUnit, p.kabar);
terap(ubahJumlahBaris(s, id, -35)); terap(toggleBonus(s, id)); p = terapkanNego(s, id, 70000);
// tinjauan 7 Okt: modal per satuan BAYAR — 2 dibayar + 1 bonus, modal 198.000 ÷ 2 = 99.000/kemasan → 70.000 di bawah modal: owner pun wajib alasan
ok('I: nego pada baris berbonus di bawah modal per satuan bayar TANPA alasan → ditolak, harga tetap katalog', !p.keranjang && /tulis alasannya/.test(p.kabar || '') && s.keranjang[0].trx.hargaSatuan === 72000, JSON.stringify(p));
terap({ negoAlasan: 'bonus langganan' }); terap(terapkanNego(s, id, 70000)); ok('I: nego pada baris berbonus (dengan alasan): uang 2 × 70.000, unit tetap 3, status di bawah modal', s.keranjang[0].trx.hargaTotal === 140000 && s.keranjang[0].trx.jumlahUnit === 3 && s.keranjang[0].trx.negoStatus === 'bawahModal', JSON.stringify(s.keranjang[0].trx));
terap(uangPas(s)); pj = susunNotaDokumen(s, W).dokumen[0].data; ok('I: dokumen membawa bonusUnit 1, jumlahUnit 3, hargaTotal 140.000, negoSelisih −2.000', pj.bonusUnit === 1 && pj.jumlahUnit === 3 && pj.hargaTotal === 140000 && pj.negoSelisih === -2000, JSON.stringify(pj));
ok('I: 140.000 pas; stok cukup → periksaStokKeranjang diam', periksaStokKeranjang(s) === '' && !simpanNota(s, W).tolak);
terap(ubahJumlahBaris(s, id, 34)); terap(uangPas(s)); ok('I: 36 bayar + 1 bonus = 37 = pas stok', s.keranjang[0].trx.jumlahUnit === 37);
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'sY', tanggal: '2026-09-19', jam: '10:20', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: 72000, hppTotalSaatJual: 66000 } }]);
ok('I: 1 unit terjual di perangkat lain → 36 bayar + bonus = 37 > 36: mencatat DITAHAN, kalimat menyebut termasuk bonus', /termasuk bonus/.test(simpanNota(s, W).tolak || '') && /tinggal 36 kemasan/.test(simpanNota(s, W).tolak || ''), simpanNota(s, W).tolak);
terapkanKeCache([{ koleksi: 'penjualan', hapus: 'sY' }]);
// J. PENGGANTI RETUR: omzet & kas Rp0, nilai barang jadi jejak, HPP tetap, tanpa pembulatan
mulaiNota(); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '1,3' }); terap(masukkan(s)); id = s.keranjang[0].id;
terap(togglePenggantiRetur(s, id)); var tp = s.keranjang[0].trx;
ok('J: hargaTotal 0, nilaiBarangPengganti 17.550, penggantiRetur true, HPP tetap', tp.hargaTotal === 0 && tp.nilaiBarangPengganti === 17550 && tp.penggantiRetur === true && tp.hppTotalSaatJual > 0, JSON.stringify(tp));
t = hitungTagihan(s); ok('J: tagihan 0 → tanpa pembulatan; nota tunai tanpa uang SAH (tidak ada yang ditagih)', t.total === 0 && t.bulat === 0 && alasanTolak(s) === '', alasanTolak(s));
terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); terap(uangPas(s)); N = susunNotaDokumen(s, W); pj = N.dokumen.map(function (x) { return x.data; });
ok('J: pembulatan 0 (72.000 pas); baris pengganti tidak dapat potongan/pembulatan; baris kemasan normal', pj[0].hargaTotal === 0 && !('pembulatan' in pj[0]) && pj[1].hargaTotal === 72000 && N.totalBayar === 72000, JSON.stringify(pj));
terap(setelPotongan(s, 1000)); N = susunNotaDokumen(s, W); pj = N.dokumen.map(function (x) { return x.data; });
ok('J: potongan 1.000 semua ke baris bernilai (72.000 → 71.000), baris Rp0 tetap 0; bulat +0 (71.000 pas)', !('potonganTransaksi' in pj[0]) && pj[1].potonganTransaksi === 1000 && pj[1].hargaTotal === 71000 && /1 pengganti retur Rp0/.test(N.ringkas), JSON.stringify(pj) + N.ringkas);
terap(terapkanNego(s, id, 13000)); ok('J: nego pada baris pengganti: nilai jejak ikut 16.900, uang tetap 0', s.keranjang[0].trx.nilaiBarangPengganti === 16900 && s.keranjang[0].trx.hargaTotal === 0, JSON.stringify(s.keranjang[0].trx));
terap(togglePenggantiRetur(s, id)); ok('J: dilepas → dijual penuh 16.900 (harga nego), jejak hilang', s.keranjang[0].trx.hargaTotal === 16900 && !('nilaiBarangPengganti' in s.keranjang[0].trx) && !('penggantiRetur' in s.keranjang[0].trx), JSON.stringify(s.keranjang[0].trx));
terapkanKeCache([{ koleksi: 'retur', data: { id: 'rB', tanggal: '2026-09-19', tukarModel: 'kreditBarang', nominalRefund: 50000 } }]);
p = togglePenggantiRetur(s, id); ok('J: hari ini ada tukar BERNOTA → ketukan pertama cuma memperingatkan (penjaga model B)', /MENUNJUK NOTA/.test(p.kabar) && p.penggantiTanya === id && !s.keranjang[0].trx.penggantiRetur, p.kabar); terap(p);
terap(togglePenggantiRetur(s, id)); ok('J: ketukan kedua pada baris yang sama → jadi pengganti', s.keranjang[0].trx.penggantiRetur === true && s.penggantiTanya === null);
terapkanKeCache([{ koleksi: 'retur', hapus: 'rB' }]);
// ---- JI-7 (sisa bug 4 Des 2026) · potongan nota dibagi HANYA ke baris bernilai: Σ potongan = potongan persis, tidak ada baris minus, nota = tagihan di layar.
// Dulu sisa pembulatan jatuh ke baris TERAKHIR apa pun (pengganti retur Rp0 jadi −Rp1) dan sisa minus dilewati (nota Rp1 lebih kecil dari yang ditagih)
var cekPot = function (nKembang, pot, ekor) {
  mulaiNota(); for (var i = 0; i < nKembang; i++) { terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); }
  if (ekor) { terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '1' }); terap(masukkan(s)); if (ekor === 'pengganti') terap(togglePenggantiRetur(s, s.keranjang[s.keranjang.length - 1].id)); }
  terap(pilihCara(s, 'QRIS')); terap(setelPotongan(s, pot));
  var Np = susunNotaDokumen(s, W); var rows = Np.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).map(function (x) { return x.data; });
  return { n: s.keranjang.length, pot: rows.map(function (p) { return p.potonganTransaksi || 0; }), sumPot: rows.reduce(function (a, p) { return a + (p.potonganTransaksi || 0); }, 0),
    minus: rows.some(function (p) { return p.hargaTotal < 0; }), total: Np.totalBayar, tagih: hitungTagihan(s).total, peng: rows.filter(function (p) { return p.penggantiRetur; }) };
};
var PA7 = cekPot(3, 1000, 'pengganti');
ok('JI-7 (a): 3 × Kembang + pengganti retur di akhir, potongan 1.000 → Σ potongan 1.000, pengganti tetap Rp0 tanpa potongan, tidak ada baris minus, nota 215.000 = tagihan',
  PA7.n === 4 && PA7.sumPot === 1000 && !PA7.minus && PA7.peng.length === 1 && PA7.peng[0].hargaTotal === 0 && !('potonganTransaksi' in PA7.peng[0]) && PA7.total === 215000 && PA7.tagih === 215000, JSON.stringify(PA7));
var PB7 = cekPot(2, 5001, 'pengganti');
ok('JI-7 (b): 2 × Kembang + pengganti, potongan 5.001 QRIS → nota 138.999 = yang ditagih layar (bukan 138.998), Σ potongan 5.001', PB7.n === 3 && PB7.sumPot === 5001 && !PB7.minus && PB7.total === 138999 && PB7.tagih === 138999, JSON.stringify(PB7));
var PC7 = cekPot(4, 2, '');
ok('JI-7 (c): 4 baris sama, potongan Rp2 → Σ potongan 2 (bukan 3), nota 287.998 = tagihan', PC7.n === 4 && PC7.sumPot === 2 && !PC7.minus && PC7.total === 287998 && PC7.tagih === 287998, JSON.stringify(PC7));
var PE7 = cekPot(3, 229492, 'literan');
ok('JI-7 (e): potongan hampir seluruh nota (229.492 dari 229.500): sisa 13.501 > baris terakhir 13.500 → kelebihannya mengisi baris sebelumnya; tidak ada baris minus, Σ potongan persis, nota 8 = tagihan',
  PE7.n === 4 && PE7.sumPot === 229492 && !PE7.minus && PE7.total === 8 && PE7.tagih === 8, JSON.stringify(PE7));
var PD7 = cekPot(2, 1000, '');
ok('JI-7 (d): keranjang biasa tidak berubah: 2 × 72.000 potongan 1.000 → 500 + 500', PD7.sumPot === 1000 && PD7.pot.join() === '500,500' && PD7.total === 143000, JSON.stringify(PD7));
mulaiNota();
// K. PESANAN: dipesan → diantar → JADI NOTA (data 'dibayar') hanya lewat nota; ikatan ikut parkir; batal nota memulihkan
// pesanan bentuk LAMA (isian teks; 5 dari 7 dokumen pesanan toko masih begini) — isian pesanan Jual lama dibuang (PRM-9), panel Pesanan B4 tetap membacanya
mulaiNota(); var PS = { dokumen: [{ koleksi: 'pesanan', data: { id: W.idUnik(), tanggal: W.tanggal, jam: W.jam, namaPelanggan: 'Bu Ani', isi: '2 karung Angsa', alamat: 'Jl. Melati 3', nilaiPerkiraan: 1380000, status: 'dipesan', trxIdJual: null, riwayatStatus: [{ status: 'dipesan', pada: W.kini }] } }], patch: {} };
terapkanKeCache(PS.dokumen); terap(PS.patch); var psId = PS.dokumen[0].data.id;
ok('K: daftar pesanan aktif memuat Bu Ani; saring "dek" kosong', daftarPesanan('').length === 1 && daftarPesanan('')[0].nama === 'Bu Ani' && daftarPesanan('dek').length === 0);
ok('K: pesanan BUKAN uang & BUKAN stok: omzet hari ini & stok Angsa tidak berubah', hariIni(s).omzet === 834000 && chip('karung', 'Angsa', 50).sisa === 14);
var PA = susunPesananAntar(psId, W); ok('K: antar → status diantar, riwayat 2', PA.dokumen[0].data.status === 'diantar' && PA.dokumen[0].data.riwayatStatus.length === 2, JSON.stringify(PA)); terapkanKeCache(PA.dokumen);
ok('K: antar dua kali ditolak (sudah DIANTAR)', /sudah DIANTAR/.test(susunPesananAntar(psId, W).tolak || ''), JSON.stringify(susunPesananAntar(psId, W)));
terap(ikatPesanan(s, psId)); ok('K: ikat → nama Bu Ani terisi, pesananId terpasang', s.pesananId === String(psId) && s.pelanggan === 'Bu Ani');
terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '2' }); terap(masukkan(s));
terap(parkir(s)); ok('K: parkir membawa ikatan pesanan; keranjang baru tanpa ikatan', s.pesananId === null && s.antrean[0].beku.pesananId === String(psId));
terap(pakaiAntrean(s, s.antrean[0].id)); ok('K: buka lagi → ikatan kembali', s.pesananId === String(psId) && s.pelanggan === 'Bu Ani');
terap(uangPas(s)); R = simpanNota(s, W); ok('K: nota sah', !R.tolak, R.tolak); N = R.nota;
var dps = N.dokumen.filter(function (x) { return x.koleksi === 'pesanan'; });
ok('K: satu dokumen pesanan (data status dibayar) dalam batch yang sama, trxIdJual = trxId nota, riwayat 3, ringkasan: JADI NOTA · LUNAS (tunai)', dps.length === 1 && dps[0].data.status === 'dibayar' && dps[0].data.trxIdJual === N.trxId && dps[0].data.riwayatStatus.length === 3 && /pesanan Bu Ani JADI NOTA · LUNAS/.test(N.ringkas) && !/DIBAYAR/.test(N.ringkas), JSON.stringify(dps) + N.ringkas);
terapkanKeCache(N.dokumen); terap(R.patch);
ok('K: sesudah dicatat: pesanan hilang dari daftar aktif, ikatan lepas, notaTerakhir ingat pesanannya', daftarPesanan('').length === 0 && s.pesananId === null && s.notaTerakhir.pesanan.id === String(psId) && s.notaTerakhir.pesanan.statusSebelum === 'diantar');
P = susunPembatalan(s.notaTerakhir, 'uji', W); var dpsB = P.dokumen.filter(function (x) { return x.koleksi === 'pesanan'; });
ok('K: batalkan nota → pesanan kembali DIANTAR, trxIdJual null, riwayat 4', dpsB.length === 1 && dpsB[0].data.status === 'diantar' && dpsB[0].data.trxIdJual === null && dpsB[0].data.riwayatStatus.length === 4, JSON.stringify(dpsB));
terapkanKeCache(P.dokumen); ok('K: pesanan aktif lagi', daftarPesanan('').length === 1 && daftarPesanan('')[0].status === 'diantar');
terap(ikatPesanan(s, psId)); terapkanKeCache(poSusunBatal(ambilPesananDoc(psId), '', '', W, {}).dokumen || []); ok('K: pesanan dibatalkan orang lain saat terikat → nota DITAHAN', /sudah tuntas/.test(alasanTolak(Object.assign({}, s, { keranjang: [{ id: 'x', trx: bangunBaris(chip('kemasan', 'Kembang|5'), 1, s) }], uang: 72000 }))), alasanTolak(s));
ok('K: pesanan batal tidak bisa diikat lagi', /sudah tuntas/.test(ikatPesanan(s, psId).kabar));
terap(lepasPesanan(s)); ok('K: lepas ikatan', s.pesananId === null);

// ================= PUTARAN 4: RETUR menunjuk nota — refund & tukar =================
mulaiNota(); terap({ tukar: null });
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 's5', trxId: 'T5', tanggal: '2026-09-18', jam: '09:30', caraBayar: 'Tunai', namaPelanggan: 'Pak Rudi', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 2, totalKg: 100, hargaTotal: 1380500, pembulatan: 500, hppTotalSaatJual: 1300000 } },
  { koleksi: 'penjualan', data: { id: 's6', trxId: 'T6', tanggal: '2026-09-18', jam: '09:40', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 3, bonusUnit: 1, totalKg: 15, hargaTotal: 144000, hppTotalSaatJual: 198000 } }]);
var dn = daftarNotaRetur(s); function nota(id) { return dn.find(function (x) { return x.id === id; }); }
ok('L: daftar nota = baris karung/kemasan berlaku (s1 s2 s3 s5 s6), literan & yang dibatalkan tidak ikut, terbaru dulu', dn.length === 5 && dn[0].id === 's2' && !nota('s4'), JSON.stringify(dn.map(function (x) { return x.id; })));
ok('L: nota BON bisa diretur (39b no. 37: memotong bon, bertanda bon); nota ber-BONUS ditolak; nota tunai bisa', nota('s2').bisa === true && nota('s2').bon === true && nota('s2').sisa === 50 && nota('s6').bisa === false && /BONUS/.test(nota('s6').sebab) && nota('s5').bisa === true && nota('s5').sisa === 100 && nota('s5').satuan === 'kg', JSON.stringify([nota('s2'), nota('s6'), nota('s5')]));
terap({ rtCari: 'rudi' }); ok('L: cari "rudi" menyempit ke notanya', daftarNotaRetur(s).length === 1 && daftarNotaRetur(s)[0].id === 's5'); terap({ rtCari: '' });
terap({ rtNotaId: 's5', ketik: '41,5' }); var nd = notaDitunjuk(s);
ok('L: nilai dari NOTA: (1.380.500 − pembulatan 500) ÷ 100 kg = 13.800/kg × 41,5 kg = 572.700', nd.d.perSatuan === 13800 && nd.nilai === 572700, JSON.stringify([nd.d.perSatuan, nd.nilai]));
ok('L: tanpa alasan DITOLAK (KR3)', /alasan retur/.test(susunRetur(s, W).tolak || ''), JSON.stringify(susunRetur(s, W)));
terap({ rtAlasan: 'kualitas kurang' }); ok('L: tanpa jawaban layak-dijual-lagi DITOLAK', /BOLEH DIJUAL LAGI/.test(susunRetur(s, W).tolak || ''));
terap({ rtKondisi: 'utuh', ketik: '101' }); ok('L: 101 kg dari nota 100 kg DITOLAK, kalimat menyebut sisa', /melebihi sisa nota/.test(susunRetur(s, W).tolak || '') && /sisa 100 kg/.test(susunRetur(s, W).tolak || ''), susunRetur(s, W).tolak);
var kgSebelum = chip('repack', 'Angsa').sisa;
terap({ ketik: '41,5' }); var RT = susunRetur(s, W); var rd = RT.dokumen && RT.dokumen[0].data;
ok('L: refund layak-jual = SATU dokumen retur (tanpa karantina), bentuk simpanRetur: karung sebagian totalKg 41,5 & jumlahKarung 0,83', RT.dokumen.length === 1 && RT.dokumen[0].koleksi === 'retur' && rd.jenisAsal === 'karung' && rd.merkSumber === 'Angsa' && rd.totalKg === 41.5 && rd.jumlahKarung === 0.83 && rd.beratKarungAcuan === 50, JSON.stringify(RT.dokumen));
ok('L: jejak nota lengkap: notaAsalId/Tanggal/Kunci, hargaPerSatuanNota 13.800, satuanNota kg, jumlahDikembalikan 41,5, nilaiDikembalikan 572.700 → uang kembali dibulatkan ke BAWAH Rp500 (owner 19 Des 2026): nominalRefund 572.500, nominalSistem 572.700, pembulatanRefund 200; kondisi utuh, penyelesaian refund, catatan', rd.notaAsalId === 's5' && rd.notaAsalTanggal === '2026-09-18' && rd.notaAsalKunci === 'T5' && rd.hargaPerSatuanNota === 13800 && rd.satuanNota === 'kg' && rd.jumlahDikembalikan === 41.5 && rd.nilaiDikembalikan === 572700 && rd.nominalRefund === 572500 && rd.nominalSistem === 572700 && rd.pembulatanRefund === 200 && !('alasanTimpaNominal' in rd) && rd.kondisi === 'utuh' && rd.penyelesaian === 'refund' && rd.catatan === 'kualitas kurang' && rd.tanggal === '2026-09-19' && /pembulatan tunai/.test(rd.dasarHargaNota) && !('tukarModel' in rd), JSON.stringify(rd));
var rdL = rd; terapkanKeCache(RT.dokumen); terap(RT.patch);
ok('L: barang layak-jual KEMBALI ke stok: kolam Angsa +41,5 kg; isian retur bersih lagi', chip('repack', 'Angsa').sisa === kgSebelum + 41.5 && s.rtNotaId === null && s.rtAlasan === '', chip('repack', 'Angsa').sisa + ' vs ' + kgSebelum);
ok('L: sisa nota turun jadi 58,5 kg', daftarNotaRetur(s).find(function (x) { return x.id === 's5'; }).sisa === 58.5);
terap({ rtNotaId: 's5', ketik: '60', rtAlasan: 'kelebihan', rtKondisi: 'tidak_utuh' }); ok('L: retur kedua 60 kg > sisa 58,5 DITOLAK dan menyebut yang sudah diretur', /41,5 sudah diretur sebelumnya/.test(susunRetur(s, W).tolak || ''), susunRetur(s, W).tolak);
kgSebelum = chip('repack', 'Angsa').sisa; terap({ ketik: '8,5' }); RT = susunRetur(s, W);
ok('L: rusak/diragukan → retur + dokumen KARANTINA ber-id sama, statusTindakan belum_diputuskan', RT.dokumen.length === 2 && RT.dokumen[1].koleksi === 'karantina' && RT.dokumen[1].data.id === RT.dokumen[0].data.id && RT.dokumen[1].data.statusTindakan === 'belum_diputuskan' && RT.dokumen[1].data.asalRetur === true && RT.dokumen[1].data.totalKg === 8.5 && RT.dokumen[1].data.merkSumber === 'Angsa', JSON.stringify(RT.dokumen[1]));
terapkanKeCache(RT.dokumen); terap(RT.patch);
ok('L: barang karantina TIDAK kembali ke stok jual', chip('repack', 'Angsa').sisa === kgSebelum, chip('repack', 'Angsa').sisa + ' vs ' + kgSebelum);
terap({ rtNotaId: 's1', ketik: '1,5', rtAlasan: 'salah beli', rtKondisi: 'utuh' }); ok('L: kemasan 1,5 unit DITOLAK (unit utuh) dan menunjuk jalan "Sudah dibuka · per kg"', /UNIT utuh/.test(susunRetur(s, W).tolak || '') && /Sudah dibuka/.test(susunRetur(s, W).tolak || ''));
// owner 19 Des 2026: kemasan yang SUDAH DIBUKA (5 kg tinggal 4,5) diretur PER KG — nilai = kg × harga per unit ÷ ukuran, otomatis karantina (walau "Layak" terpilih)
terap({ rtPerKg: true, ketik: '4,5', rtAlasan: 'kemasan rusak', rtKondisi: 'utuh' }); var ndK = notaDitunjuk(s);
ok('L: kemasan dibuka 4,5 kg dari Kembang 5 kg (72.000/unit) = 0,9 unit = 64.800', ndK.perKg === true && ndK.kg === 4.5 && ndK.jml === 0.9 && ndK.nilai === 64800, JSON.stringify([ndK.perKg, ndK.kg, ndK.jml, ndK.nilai]));
RT = susunRetur(s, W); rd = (RT.dokumen || [{ data: {} }])[0].data; var krK = (RT.dokumen || [])[1] || { data: {} };
ok('L: retur kemasan dibuka = retur + KARANTINA (otomatis tidak_utuh); jumlahUnit & jumlahDikembalikan 0,9 unit (sisa nota tetap satu satuan), totalKg & kgDikembalikan 4,5, kemasanDibuka; uang kembali 64.800 → 64.500 (pembulatan 300)', !RT.tolak && RT.dokumen.length === 2 && krK.koleksi === 'karantina' && krK.data.totalKg === 4.5 && rd.kondisi === 'tidak_utuh' && rd.kemasanDibuka === true && rd.kgDikembalikan === 4.5 && rd.jumlahUnit === 0.9 && rd.jumlahDikembalikan === 0.9 && rd.totalKg === 4.5 && rd.nilaiDikembalikan === 64800 && rd.nominalRefund === 64500 && rd.pembulatanRefund === 300 && /4,5 kg dari kemasan 5 kg yang sudah dibuka/.test(RT.patch.kabar) && /dibulatkan ke bawah dari Rp64\.800/.test(RT.patch.kabar), JSON.stringify([RT.tolak, rd, RT.patch && RT.patch.kabar]));
var rdKg = rd; terap({ ketik: '10,5' }); ok('L: kemasan dibuka 10,5 kg > sisa nota 2 unit × 5 kg DITOLAK, kalimat menyebut paling banyak 10 kg', /paling banyak 10 kg/.test(susunRetur(s, W).tolak || ''), susunRetur(s, W).tolak);
ok('L: uang kembali di bawah Rp500 tidak dibulatkan jadi Rp0; 774.200 → 774.000; 500 tetap 500', uangKembaliBulat(300) === 300 && uangKembaliBulat(774200) === 774000 && uangKembaliBulat(500) === 500 && uangKembaliBulat(999) === 500);
terap({ rtPerKg: false, ketik: '1,5', rtAlasan: 'salah beli', rtKondisi: 'utuh' });   // kembali ke keadaan kasus 1,5 unit (kasus timpa di bawah memakainya)
terap({ ketik: '1', rtTimpa: true, rtNominal: '80.000', rtAlasanTimpa: 'sepakat' }); ok('L: menimpa ke ATAS nilai nota (72.000) DITOLAK', /hanya boleh MENURUNKAN/.test(susunRetur(s, W).tolak || ''), susunRetur(s, W).tolak);
terap({ rtNominal: '70.000', rtAlasanTimpa: 'ok' }); ok('L: menimpa tanpa alasan cukup DITOLAK', /Alasan menimpa wajib/.test(susunRetur(s, W).tolak || ''));
terap({ rtAlasanTimpa: 'kantong sobek, disepakati 70 rb' }); RT = susunRetur(s, W); rd = RT.dokumen[0].data;
ok('L: timpa ke bawah: nominalRefund 70.000, nominalSistem 72.000, alasanTimpaNominal tercatat; kemasan {namaProduk, ukuranKemasan, jumlahUnit 1, totalKg 5}', rd.nominalRefund === 70000 && rd.nominalSistem === 72000 && /kantong sobek/.test(rd.alasanTimpaNominal) && rd.jenisAsal === 'kemasan' && rd.jumlahUnit === 1 && rd.totalKg === 5 && rd.ukuranKemasan === 5, JSON.stringify(rd));
// SBW-7 (owner 8 Des 2026): retur kemasan UTUH lewat layar Retur menyimpan modal kembalinya = unit × modal kemasan menurut buku SAMPAI hari retur
var bkR = hitungStokKemasan(W.tanggal)[kunciKemasan(rd.namaProduk, rd.ukuranKemasan)];
ok('SBW-7: retur kemasan utuh menyimpan modal kembali (hppKembali) = 1 unit × modal buku kemasan sampai hari retur', !!bkR && bkR.hppRataRataPerUnit > 0 && rd.hppKembali === Math.round(bkR.hppRataRataPerUnit), JSON.stringify([rd.hppKembali, bkR]));
terap({ rtNotaId: 'tidak-ada' }); ok('L: nota yang hilang DITOLAK', /tidak ditemukan lagi/.test(susunRetur(s, W).tolak || ''));
// 39b no. 37 (owner 2 Okt "37 buka"): nota BON s2 (Deka, 690.000 ÷ 50 kg = 13.800/kg) — returnya memotong bon, bukan uang laci; tukar langsung ditolak
terap(Object.assign(returAwal(), { rtNotaId: 's2', ketik: '10', rtAlasan: 'kualitas kurang', rtKondisi: 'utuh' })); var RB37 = susunRetur(s, W); var rb37 = RB37.dokumen ? RB37.dokumen[0].data : {}, mb37 = RB37.dokumen && RB37.dokumen[1] ? RB37.dokumen[1].data : {};
ok('39b-37: retur nota BON = dokumen retur (nominalRefund 0, potongBon 138.000, penyelesaian potongBon) + mutasi piutang tipe retur 138.000 atas nama Deka, saling menunjuk — SATU kiriman, kabar "tidak ada uang keluar laci"',
  !!RB37.dokumen && RB37.dokumen.length === 2 && RB37.dokumen[0].koleksi === 'retur' && rb37.nominalRefund === 0 && rb37.potongBon === 138000 && rb37.penyelesaian === 'potongBon' && rb37.namaPelanggan === 'Deka' && rb37.notaAsalId === 's2'
  && RB37.dokumen[1].koleksi === 'piutangMutasi' && mb37.tipe === 'retur' && mb37.nominal === 138000 && mb37.namaPelanggan === 'Deka' && String(mb37.returId) === String(rb37.id) && String(rb37.piutangMutasiId) === String(mb37.id)
  && /tidak ada uang keluar laci/.test(RB37.patch.kabar), JSON.stringify(RB37));
terap({ rtPenyelesaian: 'tukar' }); ok('39b-37: nota BON tidak bisa ditukar langsung (catat retur dulu, lalu jual penggantinya)', /tidak bisa ditukar langsung/.test(susunRetur(s, W).tolak || ''), JSON.stringify(susunRetur(s, W)));
terap(returAwal());
// 39b no. 37 tinjauan U37-U1 (+ MM6, jalur "Batalkan nota barusan"): nota / karcis BON yang barangnya sudah kembali lewat retur nota bon TIDAK bisa dibatalkan.
// Dulu pembatalan mencabut bonnya, tapi retur & mutasi piutang tipe retur tetap tinggal: bon jadi minus, terbaca "kelebihan bayar — uang pelanggan dipegang toko".
// ANGKA CONTOH: karcis kasir darurat (tuts bernama) bon 700.000 diretur penuh; nota bon 700.000 diretur 10 kg; pembanding: karcis bon tanpa retur dan karcis TUNAI
// yang diretur uang kembali tetap bisa dibatalkan (penjaga ini hanya untuk retur yang memotong bon).
var U1N = function (id, nama, x) { return { koleksi: 'penjualan', data: Object.assign({ id: id, trxId: 'T' + id, tanggal: '2026-09-19', jam: '08:00', caraBayar: 'Kredit', namaPelanggan: nama, jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 1, totalKg: 50, hargaTotal: 700000, hppTotalSaatJual: 650000 }, x || {}) }; };
var U1 = denganCacheSementara([U1N('u1k', 'Uji Batal', { viaDarurat: true, perangkat: 'd-hp1' }), U1N('u1n', 'Uji Urung'), U1N('u1p', 'Uji Pembanding', { viaDarurat: true, perangkat: 'd-hp1' }), U1N('u1t', '', { caraBayar: 'Tunai', viaDarurat: true, perangkat: 'd-hp1' })], function () {
  var RS = function (id, kg) { return susunRetur(Object.assign(returAwal(), { rtNotaId: id, ketik: kg, rtAlasan: 'kualitas kurang', rtKondisi: 'utuh' }), W); };
  var rk = RS('u1k', '50'), rn = RS('u1n', '10'), rt = RS('u1t', '10');
  return denganCacheSementara((rk.dokumen || []).concat(rn.dokumen || [], rt.dokumen || []), function () {
    var bk = susunBatalKarcis('u1k', 'salah ketik', W), bn = susunPembatalan({ trxId: 'Tu1n', idPenjualan: ['u1n'], piutangId: null, pesanan: null, retur: null }, 'salah', W);
    return { rk: rk.tolak || '', rn: rn.tolak || '', rt: rt.tolak || '', bk: bk, bn: bn, bp: susunBatalKarcis('u1p', 'salah ketik', W), bt: susunBatalKarcis('u1t', 'salah ketik', W), sisaK: (hitungPiutang().find(function (x) { return x.kunci === 'uji batal'; }) || {}).sisa };
  }); });
ok('39b-37 U37-U1: karcis BON yang sudah diretur memotong bon DITOLAK dibatalkan (kalimat menyebut bon & returnya, tidak ada dokumen); "Batalkan nota barusan" sesudah retur 10 kg juga DITOLAK; karcis bon tanpa retur & karcis tunai yang diretur uang kembali tetap bisa dibatalkan',
  !U1.rk && !U1.rn && !U1.rt && U1.sisaK === 0 && /sudah diretur memotong bon Uji Batal \(Rp700\.000\)/.test(U1.bk.tolak || '') && !U1.bk.dokumen && !!U1.bn && /sudah diretur memotong bon Uji Urung \(Rp140\.000\)/.test(U1.bn.tolak || '') && !U1.bn.dokumen
  && !U1.bp.tolak && !!U1.bp.dokumen && U1.bp.dokumen[0].data.dibatalkan === true && !U1.bt.tolak && !!U1.bt.dokumen, JSON.stringify(U1));
// M. TUKAR: retur diikat ke keranjang, lahir BERSAMA penjualan penggantinya
mulaiNota(); terap(Object.assign(returAwal(), { rtNotaId: 's5', ketik: '41,5', rtAlasan: 'salah beli', rtKondisi: 'tidak_utuh', rtPenyelesaian: 'tukar', tukar: null }));
RT = susunRetur(s, W); ok('M: tukar TIDAK menulis dokumen — menghasilkan ikatan {returDraf, kredit 572.700, ringkas}; draf kreditBarangGabung, selisih 0', !RT.dokumen && RT.ikat && RT.ikat.kredit === 572700 && RT.ikat.returDraf.tukarModel === 'kreditBarangGabung' && RT.ikat.returDraf.selisihHargaTukar === 0 && RT.ikat.returDraf.nominalRefund === 572700 && RT.ikat.returDraf.penyelesaian === 'tukar' && /Angsa 41,5 kg/.test(RT.ikat.ringkas), JSON.stringify(RT));
terap({ pesananId: 'x' }); terap(ikatTukar(s, RT.ikat)); terap(RT.patch);
ok('M: ikatan terpasang; ikatan pesanan dilepas (saling meniadakan); retur BELUM tercatat', s.tukar && s.tukar.kredit === 572700 && s.pesananId === null && !cacheAda('retur', RT.ikat.returDraf.id));
ok('M: mengikat tukar kedua ke keranjang yang sama DITOLAK', /MASIH terikat tukar/.test(ikatTukar(s, RT.ikat).kabar || ''));
terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); t = hitungTagihan(s);
ok('M: pengganti 72.000 < retur 572.700 → SAH tunai (owner 19 Des 2026): toko kembalikan 500.700 dibulatkan ke BAWAH 500.500 (pembulatan +200 tetap di laci); PAS = 0 (dulu "diterima −Rp…"); QRIS DITOLAK (pengembalian tunai dari laci)', t.bersih === -500700 && t.bulat === 200 && t.total === -500500 && t.dikembalikanToko === 500500 && alasanTolak(s) === '' && uangPas(s).uang === 0 && /pilih Tunai/.test(alasanTolak(Object.assign({}, s, { cara: 'QRIS' }))), JSON.stringify([t, alasanTolak(s), alasanTolak(Object.assign({}, s, { cara: 'QRIS' }))]));
terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '1' }); terap(masukkan(s)); t = hitungTagihan(s);
ok('M: tagihan = 762.000 − 572.700 = 189.300 → pembulatan atas SELISIH +200 → pembeli bayar 189.500', t.kredit === 572700 && t.bersih === 189300 && t.bulat === 200 && t.total === 189500, JSON.stringify(t));
terap(pilihCara(s, 'Kredit')); ok('M: tukar dicatat BON DITOLAK', /Tukar tidak bisa dicatat BON/.test(alasanTolak(s)), alasanTolak(s)); terap(pilihCara(s, 'Tunai'));
terap(tambahUang(s, 100000)); ok('M: tukar dibayar sebagian DITOLAK (bukan jadi bon)', /tidak bisa dibayar sebagian/.test(alasanTolak(s)), alasanTolak(s));
terap(tambahUang(s, 100000)); ok('M: 200.000 → kembalian 10.500 dari yang DIBAYAR (bukan dari nilai keranjang)', hitungTagihan(s).kembalian === 10500 && alasanTolak(s) === '', alasanTolak(s));
terap(parkir(s)); ok('M: parkir membawa ikatan tukar', s.tukar === null && ((s.antrean[0] || { beku: {} }).beku.tukar || {}).kredit === 572700); terap(pakaiAntrean(s, (s.antrean[0] || {}).id)); ok('M: dibuka lagi → ikatan kembali', s.tukar && s.tukar.kredit === 572700);
ok('M: keranjang terikat tukar tidak bisa diikat pesanan', /terikat TUKAR/.test(ikatPesanan(s, 'apa-saja-yang-ada').kabar || '') || /tuntas/.test(ikatPesanan(s, 'x').kabar || ''));
R = simpanNota(s, W); ok('M: nota tukar sah', !R.tolak, R.tolak); N = R.nota || { dokumen: [], ringkas: '', trxId: null };
pj = N.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).map(function (x) { return x.data; }); var rdT = N.dokumen.filter(function (x) { return x.koleksi === 'retur'; }).map(function (x) { return x.data; }); var kr = N.dokumen.filter(function (x) { return x.koleksi === 'karantina'; }); var r0 = rdT[0] || { hitunganTukarSistem: {} }; var k0 = kr[0] || { data: {} };
ok('M: SATU tulisan: 2 penjualan + 1 retur + 1 karantina (barang rusak)', pj.length === 2 && rdT.length === 1 && kr.length === 1 && k0.data.id === r0.id, JSON.stringify(N.dokumen.map(function (x) { return x.koleksi; })));
ok('M: tiap penjualan pengganti membawa tukarReturId = id retur; dicatat PENUH 72.000 + 690.200 (pembulatan 200 di baris terakhir); kembalian 10.500', pj.every(function (p) { return p.tukarReturId === String(r0.id) && p.caraBayar === 'Tunai' && p.kembalian === 10500 && p.uangDiterima === 200000; }) && pj.length === 2 && pj[0].hargaTotal === 72000 && pj[1].hargaTotal === 690200 && pj[1].pembulatan === 200, JSON.stringify(pj));
ok('M: retur lahir di jam nota, menunjuk trx penggantinya, hitunganTukarSistem {pengganti 762.000, kredit 572.700, bersih 189.300, pembulatan 200, dibayarPembeli 189.500, dikembalikanToko 0}', r0.jam === '10:15' && r0.penjualanPenggantiTrxId === String(N.trxId) && r0.hitunganTukarSistem.pengganti === 762000 && r0.hitunganTukarSistem.kredit === 572700 && r0.hitunganTukarSistem.bersih === 189300 && r0.hitunganTukarSistem.pembulatan === 200 && r0.hitunganTukarSistem.dibayarPembeli === 189500 && r0.hitunganTukarSistem.dikembalikanToko === 0 && r0.hitunganTukarSistem.caraBayar === 'Tunai' && r0.nominalRefund === 572700, JSON.stringify(r0));
ok('M: ringkasan menyebut TUKAR & yang dibayar pembeli', /TUKAR: barang kembali Rp572\.700 · pembeli bayar Rp189\.500/.test(N.ringkas), N.ringkas);
terapkanKeCache(N.dokumen); terap(R.patch || {});
ok('M: sesudah dicatat: ikatan lepas, retur ADA di data, notaTerakhir ingat returnya', s.tukar === null && cacheAda('retur', r0.id) && s.notaTerakhir && s.notaTerakhir.retur && s.notaTerakhir.retur.karantina === true);
P = susunPembatalan(s.notaTerakhir, 'uji', W) || { dokumen: [], hapus: [] };
ok('M: batalkan nota tukar → 2 baris dibatalkan + retur & karantinanya DICABUT (lahir bersama, pergi bersama)', P.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).length === 2 && P.hapus.some(function (x) { return x.koleksi === 'retur' && x.id === r0.id; }) && P.hapus.some(function (x) { return x.koleksi === 'karantina' && x.id === r0.id; }), JSON.stringify(P.hapus));
terapkanKeCache(P.dokumen); terapkanKeCache(P.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));
// draf dibaca ULANG saat mencatat: nota yang sama diretur habis dari perangkat lain sesudah diikat
mulaiNota(); terap(Object.assign(returAwal(), { rtNotaId: 's5', ketik: '50', rtAlasan: 'salah beli', rtKondisi: 'utuh', rtPenyelesaian: 'tukar', tukar: null })); RT = susunRetur(s, W); terap(ikatTukar(s, RT.ikat)); terap(RT.patch);
terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '1' }); terap(masukkan(s)); terap(uangPas(s)); ok('M: tukar 50 kg (sisa nota 50) sah', alasanTolak(s) === '', alasanTolak(s));
terapkanKeCache([{ koleksi: 'retur', data: { id: 'rLain', tanggal: '2026-09-19', jenisAsal: 'karung', merkSumber: 'Angsa', totalKg: 30, notaAsalId: 's5', jumlahDikembalikan: 30, kondisi: 'utuh', penyelesaian: 'refund', nominalRefund: 414000 } }]);
ok('M: perangkat lain meretur 30 kg dari nota yang sama → mencatat tukar 50 kg DITAHAN (sisa tinggal 20)', /melebihi sisa nota/.test(alasanTolak(s)), alasanTolak(s));
terapkanKeCache([{ koleksi: 'retur', hapus: 'rLain' }]); terap(batalTukar(s)); ok('M: batal tukar → ikatan lepas, keranjang tetap, retur tidak pernah tercatat', s.tukar === null && s.keranjang.length === 1);
// owner 19 Des 2026 (cara A): tukar yang penggantinya LEBIH MURAH dicatat SATU nota — retur 10,3 kg × 13.800 = 142.140 ditukar Kembang 5 kg 72.000:
// toko kembalikan 70.140 → dibulatkan ke BAWAH 70.000, pembulatan +140 menempel di baris penjualan (tetap di laci), kas = 72.140 − 142.140 = −70.000
mulaiNota(); terap(Object.assign(returAwal(), { rtNotaId: 's5', ketik: '10,3', rtAlasan: 'salah beli', rtKondisi: 'utuh', rtPenyelesaian: 'tukar', tukar: null })); RT = susunRetur(s, W); terap(ikatTukar(s, RT.ikat)); terap(RT.patch);
ok('M-murah: sesudah IKAT keranjang masih KOSONG → belum ada "toko kembalikan" (pengganti belum dipilih; dulu langsung Rp seluruh nilai retur)', s.keranjang.length === 0 && hitungTagihan(s).dikembalikanToko === 0, JSON.stringify(hitungTagihan(s)));
terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); t = hitungTagihan(s);
ok('M-murah: tagihan 72.000 − 142.140 = −70.140 → toko kembalikan 70.000 (bulat +140), sah', t.kredit === 142140 && t.bersih === -70140 && t.bulat === 140 && t.dikembalikanToko === 70000 && alasanTolak(s) === '', JSON.stringify([t, alasanTolak(s)]));
R = simpanNota(s, W); N = R.nota || { dokumen: [], ringkas: '' }; pj = N.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).map(function (x) { return x.data; }); rdT = N.dokumen.filter(function (x) { return x.koleksi === 'retur'; }).map(function (x) { return x.data; });
var hTm = (rdT[0] || {}).hitunganTukarSistem || {};
ok('M-murah: SATU tulisan 1 penjualan 72.140 (pembulatan 140) + 1 retur 142.140; jejak dibayarPembeli 0 & dikembalikanToko 70.000; kas bersih −70.000; tanpa uang diterima', !R.tolak && pj.length === 1 && rdT.length === 1 && pj[0].hargaTotal === 72140 && pj[0].pembulatan === 140 && !(pj[0].uangDiterima > 0) && rdT[0].nominalRefund === 142140 && hTm.dibayarPembeli === 0 && hTm.dikembalikanToko === 70000 && pj[0].hargaTotal - rdT[0].nominalRefund === -70000, JSON.stringify([R.tolak, pj, rdT]));
ok('M-murah: ringkasan menyebut toko kembalikan, TANPA "kembalian" (tidak ada uang yang diterima)', /TUKAR: barang kembali Rp142\.140 · toko kembalikan Rp70\.000/.test(N.ringkas) && !/kembalian/.test(N.ringkas), N.ringkas);
terapkanKeCache(N.dokumen); var stM = susunStruk(notaDari({ trxId: N.trxId }), null, null);
ok('M-murah: struk nota pengganti mencetak "Tukar: barang kembali −Rp142.140" dan "DIKEMBALIKAN TOKO Rp70.000", bukan "DIBAYAR PEMBELI Rp0"', !!stM && /Tukar: barang kembali/.test(stM.teks) && /DIKEMBALIKAN TOKO/.test(stM.teks) && /70\.000/.test(stM.teks) && !/DIBAYAR PEMBELI/.test(stM.teks), stM && stM.teks);
// owner 19 Des 2026: STRUK BUKTI RETUR (cetak & WA) — menyusun retur yang sudah tersimpan; dibuka ulang dari Riwayat lewat returUntukBaris
var rS5 = returUntukBaris(['s5']); var rUang = rS5.filter(function (r) { return r.nominalRefund === 572500; })[0];
ok('RS: Riwayat nota s5 menawarkan struk retur (uang kembali & karantina; tukar TIDAK — tercetak di struk nota penggantinya), terbaru dulu', rS5.length >= 2 && !!rUang && rS5.every(function (r) { return r.penyelesaian !== 'tukar'; }), JSON.stringify(rS5.map(function (r) { return [r.id, r.penyelesaian, r.nominalRefund]; })));
var nR = notaDari({ returId: rUang ? rUang.id : 'x' }); var stR = susunStruk(nR, null, null);
ok('RS: struk retur uang kembali: BUKTI RETUR, nota asal, 41,5 kg × 13.800 = 572.700, kembali ke stok, alasan, Pembulatan ke bawah −200, UANG KEMBALI 572.500; WA tebal; total 572.500', !!nR && nR.jenisStruk === 'retur' && nR.total === 572500 && !!stR && /BUKTI RETUR/.test(stR.teks) && /Retur No\./.test(stR.teks) && /Nota asal No\./.test(stR.teks) && /41,5 kg × 13\.800/.test(stR.teks) && /572\.700/.test(stR.teks) && /kembali ke stok/.test(stR.teks) && /alasan: kualitas kurang/.test(stR.teks) && /Pembulatan ke bawah Rp500/.test(stR.teks) && /UANG KEMBALI\s+Rp572\.500/.test(stR.teks) && /\*BUKTI RETUR\*/.test(stR.wa) && stR.total === 572500, stR && stR.teks);
ok('RS: struk retur dicatat di strukKeluar sebagai "struk retur" (trxId R + id retur)', /^struk retur · cetak uji$/.test(susunStrukKeluar(nR, 'cetak', W, 'cetak uji').data.ket) && susunStrukKeluar(nR, 'cetak', W, '').data.trxId === 'R' + String(rUang ? rUang.id : ''));
denganCacheSementara(RB37.dokumen || [], function () { var nB = notaDari({ returId: (RB37.dokumen || [{ data: {} }])[0].data.id }); var stB = susunStruk(nB, null, null);
  ok('RS: struk retur nota BON: BON DIPOTONG 138.000, tidak ada uang keluar, sisa bon pembeli per tanggal; tanpa UANG KEMBALI', !!nB && nB.cara === 'Potong bon' && !!stB && /BON DIPOTONG\s+Rp138\.000/.test(stB.teks) && /Tidak ada uang keluar/.test(stB.teks) && /Sisa bon/.test(stB.teks) && !/UANG KEMBALI/.test(stB.teks), stB && stB.teks); });
ok('RS: retur yang tidak ada di data → struk tidak disusun (lembar menyebut tidak ditemukan)', notaDari({ returId: 'tidak-ada' }) === null && susunStruk(null) === null);

// ================= PUTARAN 6: tata letak per ukuran (termurah dulu) & WADAH LITERAN bergunung =================
mulaiNota(); terap(Object.assign(returAwal(), { tukar: null }));
pasok('katalogHargaKemasan', [{ id: 'hm1', merk: 'Kembang', ukuran: 5, hargaPerUnit: 72000 }, { id: 'hm2', merk: 'Angsa', ukuran: 25, hargaPerUnit: 340000 }, { id: 'hm3', merk: 'Melati', ukuran: 5, hargaPerUnit: 65000 }, { id: 'hm4', merk: 'Melati', ukuran: 10, hargaPerUnit: 128000 }]);
pasok('produksiKemasan', cacheMentah('produksi').concat([{ id: 'p2', tanggal: '2026-09-02', namaProduk: 'Melati', ukuranKemasan: 5, jumlahUnit: 20, hppPerUnit: 60000 }, { id: 'p3', tanggal: '2026-09-02', namaProduk: 'Melati', ukuranKemasan: 10, jumlahUnit: 10, hppPerUnit: 118000 }]));
pasok('katalogHargaLiteran', [{ id: 'hl1', merk: 'Angsa', hargaPerLiter: 13500 }, { id: 'hl2', merk: 'IR64 Apex', hargaPerLiter: 12500 }]);
rak = susunRak(s);
ok('N: kemasan = SATU kartu per NAMA (owner 23 Nov 2026), kartu termurah per kg dulu — Melati (10 kg 128.000 = 12.800/kg) sebelum Kembang (72.000/5 kg = 14.400/kg); ukuran di dalam kartu kecil → besar (5 kg lalu 10 kg)', rak.kelompok.kemasan.map(function (g) { return g.judul; }).join() === 'Melati,Kembang' && rak.kelompok.kemasan[0].daftar.map(function (c) { return c.ukuranKg; }).join() === '5,10' && rak.kelompok.kemasan[1].daftar.length === 1 && rak.kelompok.kemasan[1].daftar[0].ukuranKg === 5, JSON.stringify(rak.kelompok.kemasan.map(function (g) { return [g.judul, g.perKg, g.daftar.map(function (c) { return c.ukuranKg + ':' + c.harga; })]; })));
ok('N: karung dikelompokkan "Karung 50 kg" lalu "Karung 25 kg"', rak.kelompok.karung.map(function (g) { return g.judul; }).join() === 'Karung 50 kg,Karung 25 kg', JSON.stringify(rak.kelompok.karung.map(function (g) { return g.judul; })));
ok('N: literan dari termurah: IR64 Apex 12.500 sebelum Angsa 13.500; repack: Angsa 13.800 sebelum Apex 14.600', rak.literan.map(function (c) { return c.nama; }).join() === 'IR64 Apex,Angsa' && rak.repack.map(function (c) { return c.nama; }).join() === 'Angsa,IR64 Apex', JSON.stringify([rak.literan.map(function (c) { return c.nama; }), rak.repack.map(function (c) { return c.nama; })]));
ok('O: Angsa & IR64 Apex = WADAH kotak; belum pernah ditandai isi ulang → isi TIDAK diketahui (layar menolak menggambar isinya, bukan menebak penuh)', chip('literan', 'Angsa').wadah.wadah === true && chip('literan', 'Angsa').wadah.diketahui === false, JSON.stringify(chip('literan', 'Angsa').wadah));
ok('O: merek di luar daftar wadah (mis. Kembang) bukan wadah; menandainya ditolak', tinggiWadah('Kembang', s) === null && /bukan wadah/.test(susunIsiUlangWadah('Kembang', W).tolak || ''));
var IU = susunIsiUlangWadah('Angsa', { tanggal: '2026-09-19', jam: '09:30', idUnik: W.idUnik });
ok('O: SAMAKAN wadah = SATU dokumen wadahLiteran {wadah, tipe isi, isiKg 50 (bawaan: rata), tanggal, jam} — tidak menyentuh penjualan/stok', IU.dokumen.length === 1 && IU.dokumen[0].koleksi === 'wadahLiteran' && IU.dokumen[0].data.wadah === 'Angsa' && IU.dokumen[0].data.tipe === 'isi' && IU.dokumen[0].data.isiKg === 50 && IU.dokumen[0].data.jam === '09:30', JSON.stringify(IU.dokumen));
ok('O: samakan di luar 0..60 kg DITOLAK; 60 kg (menggunung penuh) diterima', /di antara 0 dan 60/.test(susunIsiUlangWadah('Angsa', W, '61').tolak || '') && /di antara/.test(susunIsiUlangWadah('Angsa', W, '-1').tolak || '') && susunIsiUlangWadah('Angsa', W, '60').dokumen[0].data.isiKg === 60);
var kgSblm = chip('repack', 'Angsa').sisa; terapkanKeCache(IU.dokumen);
ok('O (koreksi owner 19 Sep): 50 kg = RATA sejajar bibir kotak — isi dalam 1, gunung 0; muat 10 kg lagi sampai batas menggunung 60; STOK merek tidak berubah', chip('literan', 'Angsa').wadah.sisaKg === 50 && chip('literan', 'Angsa').wadah.gunung === 0 && chip('literan', 'Angsa').wadah.dalam === 1 && chip('literan', 'Angsa').wadah.muatKg === 10 && chip('literan', 'Angsa').wadah.perluIsi === false && chip('repack', 'Angsa').sisa === kgSblm, JSON.stringify(chip('literan', 'Angsa').wadah));
terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '10' }); terap(masukkan(s));
ok('O: 10 L (8,2 kg) MASUK KERANJANG → permukaan langsung turun: sisa 41,8 kg, isi dalam 0,836, tanpa gunung', chip('literan', 'Angsa').wadah.sisaKg === 41.8 && Math.abs(chip('literan', 'Angsa').wadah.dalam - 0.836) < 0.001 && chip('literan', 'Angsa').wadah.gunung === 0, JSON.stringify(chip('literan', 'Angsa').wadah));
terap(parkir(s)); ok('O: struk diparkir tetap dihitung (berasnya sudah keluar dari wadah)', chip('literan', 'Angsa').wadah.sisaKg === 41.8); terap(buangAntrean(s, s.antrean[0].id)); ok('O: struk dibuang → isi kembali 50', chip('literan', 'Angsa').wadah.sisaKg === 50);
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'w1', tanggal: '2026-09-19', jam: '09:45', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 30, totalKg: 24.6, hargaTotal: 405000, hppTotalSaatJual: 330000 } },
  { koleksi: 'penjualan', data: { id: 'w0', tanggal: '2026-09-19', jam: '09:00', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 20, totalKg: 16.4, hargaTotal: 270000, hppTotalSaatJual: 220000 } }]);
var wd = chip('literan', 'Angsa').wadah;
ok('O: hanya literan SESUDAH titik samakan 09:30 yang mengurangi (09:45 → 24,6 kg; yang 09:00 tidak): sisa 25,4 kg → isi dalam 0,508', wd.sisaKg === 25.4 && wd.gunung === 0 && Math.abs(wd.dalam - 0.508) < 0.001 && wd.perluIsi === false, JSON.stringify(wd));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'w2', tanggal: '2026-09-19', jam: '11:00', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 20, totalKg: 16.4, hargaTotal: 270000, hppTotalSaatJual: 220000 } }]);
wd = chip('literan', 'Angsa').wadah; ok('O: tersisa 9 kg (≤ 10) → PERLU ISI ULANG — dan pratinjau takar yang BELUM dicatat tidak mematikan permintaan itu', wd.sisaKg === 9 && wd.perluIsi === true && tinggiWadah('Angsa', s, 9).perluIsi === true && tinggiWadah('Angsa', s, 9).sisaKg === 18, JSON.stringify(wd));

// ---- ISI ULANG TAKAR DEMI TAKAR dari karung terbuka di belakang wadah (praktik toko: owner 13–14 Sep, koreksi 19 Sep) ----
var WT = { tanggal: '2026-09-19', jam: '11:10', idUnik: W.idUnik };
ok('P: belum ada takar / wadah belum pernah disamakan / bukan wadah → DITOLAK dengan alasannya', /Belum ada takar/.test(susunTakarWadah('Angsa', [{ merk: 'Angsa', takar: 0 }], WT, s).tolak || '') && /belum pernah disamakan/.test(susunTakarWadah('IR64 Apex', [{ merk: 'IR64 Apex', takar: 2 }], WT, s).tolak || '') && /bukan wadah/.test(susunTakarWadah('Kembang', [{ merk: 'Kembang', takar: 1 }], WT, s).tolak || ''));
ok('P: karung terbuka di belakang wadah belum pernah ditandai → TIDAK diketahui (tidak ditebak 50 kg)', karungBelakang('Angsa').diketahui === false);
var T1 = susunTakarWadah('Angsa', [{ merk: 'Angsa', takar: 5 }], WT, s);
ok('P: 5 takar × 1,8 kg = 9 kg → SATU dokumen {tipe takar, wadah, takar 5, kgPerTakar 1,8, kg 9, sumber[Angsa 5 takar 9 kg]}; karung belum ditandai → tidak ada karung yang dibuka diam-diam', T1.dokumen.length === 1 && T1.dokumen[0].data.tipe === 'takar' && T1.dokumen[0].data.wadah === 'Angsa' && T1.dokumen[0].data.takar === 5 && T1.dokumen[0].data.kgPerTakar === 1.8 && T1.dokumen[0].data.kg === 9 && T1.dokumen[0].data.sumber.length === 1 && T1.dokumen[0].data.sumber[0].kg === 9 && /belum pernah ditandai/.test(T1.patch.kabar), JSON.stringify(T1.dokumen));
var bukuSblm = chip('repack', 'Angsa').sisa; terapkanKeCache(T1.dokumen); wd = chip('literan', 'Angsa').wadah;
ok('P: sesudah dicatat isi wadah 9 + 9 = 18 kg, tidak lagi minta isi ulang; BUKU stok Angsa TIDAK berubah (literan memotong buku saat terjual — bukan dua kali)', wd.sisaKg === 18 && wd.perluIsi === false && wd.dituangKg === 9 && chip('repack', 'Angsa').sisa === bukuSblm, JSON.stringify(wd));
ok('P: pratinjau takar (belum dicatat) menaikkan GAMBAR saja — keputusan "perlu isi" tetap dari isi nyata', tinggiWadah('Angsa', s, 36).sisaKg === 54 && tinggiWadah('Angsa', s, 36).gunung === 0.4 && tinggiWadah('Angsa', s, 36).sisaNyataKg === 18);
ok('P: isian yang membuat wadah > 60 kg DITOLAK (layar tidak memotong diam-diam): 18 + 24×1,8 = 61,2', /melebihi 60 kg/.test(susunTakarWadah('Angsa', [{ merk: 'Angsa', takar: 24 }], WT, s).tolak || ''), susunTakarWadah('Angsa', [{ merk: 'Angsa', takar: 24 }], WT, s).tolak);
ok('P: "sampai rata" = 17 takar (18 + 30,6 = 48,6 ≤ 50); "sampai menggunung" = 23 takar (18 + 41,4 = 59,4 ≤ 60) — dibulatkan ke BAWAH, tak pernah lewat', takarSampai('Angsa', null, 50, s)[0].takar === 17 && takarSampai('Angsa', null, 60, s)[0].takar === 23, JSON.stringify([takarSampai('Angsa', null, 50, s), takarSampai('Angsa', null, 60, s)]));
// karung di belakang: buka dari tumpukan, takar mengurangi, habis → karung baru otomatis
var tpSblmBuka = tumpukanGudang('Angsa');
var BK = susunBukaKarung('Angsa', { tanggal: '2026-09-19', jam: '11:12', idUnik: W.idUnik }, 'Angsa');
ok('P: buka karung = SATU dokumen {tipe karung, merk, kg 50, wadah = di belakang wadah mana}; kabarnya menyebut tumpukan gudang turun 50 kg', BK.dokumen.length === 1 && BK.dokumen[0].data.tipe === 'karung' && BK.dokumen[0].data.merk === 'Angsa' && BK.dokumen[0].data.kg === 50 && BK.dokumen[0].data.wadah === 'Angsa' && !BK.dokumen[0].data.lepas && Math.abs(BK.gudang.dariKg - BK.gudang.keKg - 50) < 0.011 && /tumpukan gudang/.test(BK.patch.kabar) && /di belakang wadah Angsa/.test(BK.patch.kabar), JSON.stringify(BK.dokumen));
terapkanKeCache(BK.dokumen);
ok('P (owner 21 Sep): begitu karung dibuka, TUMPUKAN GUDANG nama itu turun satu karung (−50 kg, −1 karung) saat itu juga — BUKU mesin lama tidak berubah', (function () { var t = tumpukanGudang('Angsa'); return Math.abs(tpSblmBuka.kg - t.kg - 50) < 0.011 && tpSblmBuka.karung - t.karung === 1 && t.bukuKg === tpSblmBuka.bukuKg && t.diBelakangKg === 50; })(), JSON.stringify([tpSblmBuka, tumpukanGudang('Angsa')]));
ok('P: karung di belakang Angsa 50 kg; takar SEBELUM karung ini dibuka (11:10) tidak ikut mengurangi', karungBelakang('Angsa').diketahui && karungBelakang('Angsa').sisaKg === 50 && karungBelakang('Angsa').bagian === 1, JSON.stringify(karungBelakang('Angsa')));
var T2 = susunTakarWadah('Angsa', [{ merk: 'Angsa', takar: 20 }], { tanggal: '2026-09-19', jam: '11:15', idUnik: W.idUnik }, s); terapkanKeCache(T2.dokumen);
ok('P (inti permintaan owner): 20 takar (36 kg) dicatat → wadah 54 kg MENGGUNUNG (gunung 0,4) dan KARUNG DI BELAKANGNYA turun 50 → 14 kg', chip('literan', 'Angsa').wadah.sisaKg === 54 && chip('literan', 'Angsa').wadah.gunung === 0.4 && chip('literan', 'Angsa').wadah.dalam === 1 && karungBelakang('Angsa').sisaKg === 14 && T2.dokumen.length === 1, JSON.stringify([chip('literan', 'Angsa').wadah, karungBelakang('Angsa')]));
var tp = tumpukanGudang('Angsa');
ok('P: tumpukan gudang (perkiraan) = buku − karung terbuka − isi wadah; ketiganya berjumlah SAMA dengan buku', tp.adaBuku && Math.abs(tp.kg + tp.diBelakangKg + tp.diWadahKg - tp.bukuKg) < 0.011 && tp.diBelakangKg === 14 && tp.diWadahKg === 54 && tp.lengkap === true, JSON.stringify(tp));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'w5', tanggal: '2026-09-19', jam: '11:20', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 50, totalKg: 41, hargaTotal: 675000, hppTotalSaatJual: 550000 } }]);
var T3 = susunTakarWadah('Angsa', [{ merk: 'Angsa', takar: 10 }], { tanggal: '2026-09-19', jam: '11:30', idUnik: W.idUnik }, s);
ok('P (39c, owner 30 Sep): karung di belakang tinggal 14 kg, isian 10 takar = 18 kg → BUKAN membuka karung baru: dituang SEADANYA 14 kg (satu dokumen takar, kg 14, sumber bertanda seadanya + kgMinta 18); kabarnya menyebut SEADANYA & karung bersih 0; owner 7 Okt: karungnya habis → +1 karung bekas di kiriman yang sama (owner 15 Des: ke buku "Karung bekas Angsa 50 kg" — buku baru diberi harga setelan dulu)', T3.dokumen.filter(function (d) { return d.data.lahirKarungBekas; }).length === 1 && T3.dokumen.filter(function (d) { return d.data.lahirKarungBekas; })[0].data.jenis === 'karungbekas_50kg_angsa' && T3.dokumen.filter(function (d) { return d.data.nilaiKarungBekas; }).length === 2 && T3.dokumen.length === 4 && /karung bekas Angsa 50 kg/.test(T3.patch.kabar) && T3.dokumen[0].data.tipe === 'takar' && T3.dokumen[0].data.kg === 14 && T3.dokumen[0].data.sumber[0].seadanya === true && T3.dokumen[0].data.sumber[0].kgMinta === 18 && T3.hitung.sumber[0].bukaKarung === 0 && /SEADANYA/.test(T3.patch.kabar) && /bersih 0/.test(T3.patch.kabar), JSON.stringify([T3.dokumen, T3.patch.kabar]));
terapkanKeCache(T3.dokumen);
ok('P: sesudahnya karung di belakang BERSIH 0 kg (habis, masih karung pertama), wadah 13 + 14 = 27 kg; takar berikutnya barulah minta karung baru (bukaKarung 1, bukan seadanya)', karungBelakang('Angsa').sisaKg === 0 && karungBelakang('Angsa').dibuka === 1 && chip('literan', 'Angsa').wadah.sisaKg === 27 && hitungTakar('Angsa', [{ merk: 'Angsa', takar: 1 }], s).sumber[0].bukaKarung === 1 && !hitungTakar('Angsa', [{ merk: 'Angsa', takar: 1 }], s).sumber[0].seadanya, JSON.stringify([karungBelakang('Angsa'), chip('literan', 'Angsa').wadah]));
// campuran 2 : 1 (dua karung BERBEDA — jawaban owner 14 Sep)
var bk4 = hitungStokKarungPerMerk();
var T4 = susunTakarWadah('Angsa', [{ merk: 'Angsa', takar: 4 }, { merk: 'IR64 Apex', takar: 2 }], { tanggal: '2026-09-19', jam: '11:35', idUnik: W.idUnik }, s);
ok('P: campuran 4 : 2 dengan karung Angsa yang sudah bersih 0 → karung Angsa baru dibuka OTOMATIS (dokumen karung lebih dulu), lalu dokumen takar bersumber DUA nama (Angsa 7,2 kg + IR64 Apex 3,6 kg = 10,8 kg); sumber tercatat per nama', T4.dokumen.length === 2 && T4.dokumen[0].data.tipe === 'karung' && T4.dokumen[0].data.otomatis === true && T4.dokumen[1].data.takar === 6 && T4.dokumen[1].data.kg === 10.8 && T4.dokumen[1].data.sumber.map(function (x) { return x.merk + ':' + x.kg; }).join() === 'Angsa:7.2,IR64 Apex:3.6' && T4.hitung.banding === '4 : 2', JSON.stringify(T4.dokumen));
ok('BUKU ASAL (putaran 27 Bagian 5, owner 27 Sep — menggantikan pindah buku 22 Sep): takar IR64 Apex ke wadah Angsa TIDAK menulis produksiKemasan; dokumen takar bertanda bukuAsal, tanpa produksiId; kabarnya menyebut buku tidak dipindah', (function () { var q = T4.dokumen[1].data; return T4.dokumen.length === 2 && q.tipe === 'takar' && q.bukuAsal === true && q.produksiId === undefined && !T4.dokumen.some(function (d) { return d.koleksi === 'produksiKemasan'; }) && /buku tiap merek TIDAK dipindah/.test(T4.patch.kabar); })(), JSON.stringify(T4.dokumen) + ' | ' + T4.patch.kabar);
terapkanKeCache(T4.dokumen);
ok('BUKU ASAL: sesudah dicatat buku IR64 Apex & Angsa TIDAK berubah (literannya nanti memotong buku asal saat terjual); isi wadah Angsa kini memegang bagian IR64 Apex 3,6 kg; kemasan jadi TIDAK bertambah', (function () { var b = hitungStokKarungPerMerk(); var m = hitungStokKemasan(); var K = wbKomposisi('Angsa'); return Math.abs(bk4['IR64 Apex'].sisaKg - b['IR64 Apex'].sisaKg) < 0.011 && Math.abs(b['Angsa'].sisaKg - bk4['Angsa'].sisaKg) < 0.011 && Math.abs((K.bagian['IR64 Apex'] || 0) - 3.6) < 0.011 && !Object.keys(m).some(function (k) { return /Angsa/.test(k) && m[k].unitDibuat > 0 && String(m[k].ukuranKemasan) === '3.6'; }); })(), JSON.stringify([bk4['IR64 Apex'].sisaKg, hitungStokKarungPerMerk()['IR64 Apex'].sisaKg, bk4['Angsa'].sisaKg, hitungStokKarungPerMerk()['Angsa'].sisaKg, wbKomposisi('Angsa')]));
ok('P: takar campuran mengurangi karung MASING-MASING merek: Angsa (karung ke-2) 50 → 42,8; karung IR64 Apex belum ditandai → tetap tidak diketahui', karungBelakang('Angsa').sisaKg === 42.8 && karungBelakang('Angsa').dibuka === 2 && karungBelakang('IR64 Apex').diketahui === false, JSON.stringify(karungBelakang('Angsa')));
ok('P: "sampai rata" mengikuti perbandingan 2:1 yang sedang dipakai (FPB dari 4:2): isi 37,8 → muat 2 putaran (6 takar = 10,8 kg)', (function () { var r = takarSampai('Angsa', [{ merk: 'Angsa', takar: 4 }, { merk: 'IR64 Apex', takar: 2 }], 50, s); return r[0].takar === 4 && r[1].takar === 2; })(), JSON.stringify([chip('literan', 'Angsa').wadah.sisaKg, takarSampai('Angsa', [{ merk: 'Angsa', takar: 4 }, { merk: 'IR64 Apex', takar: 2 }], 50, s)]));
var SK = susunSamakanKarung('Angsa', '12,5', { tanggal: '2026-09-19', jam: '11:36', idUnik: W.idUnik }); terapkanKeCache(SK.dokumen);
ok('P: samakan karung terbuka 12,5 kg → titik hitung baru (karung & takar sebelumnya tidak dihitung lagi); > 50 kg ditolak', karungBelakang('Angsa').sisaKg === 12.5 && karungBelakang('Angsa').dibuka === 0 && /di antara 0 dan 50/.test(susunSamakanKarung('Angsa', '51', W).tolak || ''), JSON.stringify(karungBelakang('Angsa')));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'w3', tanggal: '2026-09-19', jam: '11:38', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 60, totalKg: 49.2, hargaTotal: 810000, hppTotalSaatJual: 660000 } }]);
wd = chip('literan', 'Angsa').wadah; ok('O: terjual lebih dari isinya (lupa mencatat isi ulang) → sisa 0, selisihnya DILAPORKAN 11,4 kg (39c: isi sebelumnya 37,8 karena karung dihabiskan seadanya, bukan ditambal), tetap perlu isi', wd.sisaKg === 0 && wd.lewat === 11.4 && wd.perluIsi === true, JSON.stringify(wd));
terapkanKeCache(susunIsiUlangWadah('Angsa', { tanggal: '2026-09-19', jam: '11:40', idUnik: W.idUnik }, 60).dokumen);
ok('O: disamakan lagi 11:40 = 60 kg → GUNUNG PENUH (gunung 1), takar & penjualan sebelum titik itu tidak dihitung lagi; wadah lain tidak ikut', chip('literan', 'Angsa').wadah.sisaKg === 60 && chip('literan', 'Angsa').wadah.gunung === 1 && chip('literan', 'Angsa').wadah.dituangKg === 0 && chip('literan', 'IR64 Apex').wadah.diketahui === false, JSON.stringify(chip('literan', 'Angsa').wadah));
terapkanKeCache(susunIsiUlangWadah('IR64 Apex', { tanggal: '2026-09-19', jam: '11:05', idUnik: W.idUnik }, 30).dokumen);
ok('O: wadah IR64 Apex disamakan 30 kg pukul 11:05 → takar-takar Angsa sesudahnya TIDAK menaikkan wadah ini', chip('literan', 'IR64 Apex').wadah.sisaKg === 30 && chip('literan', 'IR64 Apex').wadah.dituangKg === 0, JSON.stringify(chip('literan', 'IR64 Apex').wadah));
ok('O: literan merek lain / karung / kemasan tidak mengurangi wadah Angsa', (function () { terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'w4', tanggal: '2026-09-19', jam: '12:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 1, totalKg: 50, hargaTotal: 690000, hppTotalSaatJual: 650000 } }]); var x = chip('literan', 'Angsa').wadah.sisaKg; terapkanKeCache([{ koleksi: 'penjualan', hapus: 'w4' }]); return x === 60; })());
// susunan posisi & aturan — diatur owner
ok('Q: geser posisi (W1 ↔ W2), ganti beras di satu posisi (yang sudah punya wadah ditolak), lepas — murni, daftar asal tidak berubah', (function () { var d = ['A', 'B', 'C']; return geserWadah(d, 0, 1).join() === 'B,A,C' && geserWadah(d, 0, -1).join() === 'A,B,C' && gantiBerasWadah(d, 1, 'X').join() === 'A,X,C' && gantiBerasWadah(d, 1, 'C').join() === 'A,B,C' && lepasWadah(d, 1).join() === 'A,C' && d.join() === 'A,B,C'; })());
ok('Q: calon beras untuk wadah = yang punya harga literan & belum punya wadah; calon campuran = merek yang menurut buku masih ada, di luar yang sudah dipakai', calonBerasWadah(['Angsa']).join() === 'IR64 Apex' && calonCampur(['Angsa']).indexOf('Angsa') < 0 && calonCampur(['Angsa']).indexOf('IR64 Apex') >= 0, JSON.stringify([calonBerasWadah(['Angsa']), calonCampur(['Angsa'])]));
ok('Q: aturan mustahil DITOLAK — batas menggunung < rata · takar 0 · satu beras dua wadah · campuran menyebut merek dua kali', /menggunung/.test(susunAturWadah({ penuhKg: '50', puncakKg: '40', isiUlangKg: '10', takarKg: '1,8', daftar: ['A'] }, W).tolak || '') && /takar/.test(susunAturWadah({ penuhKg: '50', puncakKg: '60', isiUlangKg: '10', takarKg: '0', daftar: ['A'] }, W).tolak || '') && /dua kali/.test(susunAturWadah({ penuhKg: '50', puncakKg: '60', isiUlangKg: '10', takarKg: '1,8', daftar: ['A', 'A'] }, W).tolak || '') && /dua kali/.test(susunAturWadah({ penuhKg: '50', puncakKg: '60', isiUlangKg: '10', takarKg: '1,8', daftar: ['A'], resep: { A: [{ merk: 'B', takar: 1 }, { merk: 'B', takar: 2 }] } }, W).tolak || ''));
var AT6 = susunAturWadah({ penuhKg: '50', puncakKg: '58', isiUlangKg: '10', takarKg: '2', daftar: ['IR64 Apex', 'Angsa'], resep: { Angsa: [{ merk: 'Angsa', takar: 2 }, { merk: 'IR64 Apex', takar: 1 }], 'IR64 Apex': [{ merk: 'IR64 Apex', takar: 1 }] } }, { tanggal: '2026-09-19', jam: '12:10', idUnik: W.idUnik });
ok('Q: dokumen atur memuat SELURUH aturan {penuhKg, puncakKg 58, isiUlangKg, takarKg 2, daftar BERURUT, resep}; resep "1 takar merek sendiri" tidak disimpan (itu bawaan)', AT6.dokumen[0].data.tipe === 'atur' && AT6.dokumen[0].data.puncakKg === 58 && AT6.dokumen[0].data.takarKg === 2 && AT6.dokumen[0].data.daftar.join() === 'IR64 Apex,Angsa' && Object.keys(AT6.dokumen[0].data.resep).join() === 'Angsa', JSON.stringify(AT6.dokumen));
terapkanKeCache(AT6.dokumen);
ok('Q: aturan owner BERLAKU: batas menggunung 58 (samakan 60 kini ditolak), takar 2 kg, posisi W1 = IR64 Apex, campuran bawaan Angsa 2 : 1', aturWadah().puncakKg === 58 && aturWadah().takarKg === 2 && aturWadah().daftar[0] === 'IR64 Apex' && resepWadah('Angsa').map(function (x) { return x.merk + x.takar; }).join() === 'Angsa2,IR64 Apex1' && resepWadah('IR64 Apex').length === 1 && /di antara 0 dan 58/.test(susunIsiUlangWadah('Angsa', W, '60').tolak || ''), JSON.stringify(aturWadah()));
ok('Q: aturan LAMA tanpa batas menggunung (ditulis sebelum koreksi 19 Sep) → sebanding bawaan: rata 40 → menggunung 48', (function () { terapkanKeCache([{ koleksi: 'wadahLiteran', data: { id: 999999, tanggal: '2026-09-19', jam: '12:20', tipe: 'atur', penuhKg: 40, isiUlangKg: 8, daftar: ['Angsa', 'IR64 Apex'] } }]); var a = aturWadah(); terapkanKeCache([{ koleksi: 'wadahLiteran', hapus: 999999 }]); return a.puncakKg === 48 && a.takarKg === 1.8 && a.penuhKg === 40; })());
terapkanKeCache([{ koleksi: 'wadahLiteran', hapus: AT6.dokumen[0].data.id }]);
ok('Q: dokumen aturan uji dihapus → bawaan kembali (rata 50 · menggunung 60 · takar 1,8 · delapan wadah)', aturWadah().dariOwner === false && aturWadah().puncakKg === 60 && aturWadah().takarKg === 1.8 && aturWadah().daftar.length === 8);

// ---- R. RANTAI STOK BERTINGKAT (owner 21 Sep): karung di belakang wadah BERNAMA, diambil dari karung sumber di gudang ----
function WR(jam) { return { tanggal: '2026-09-19', jam: jam, idUnik: W.idUnik }; }
function menutup(t) { return Math.abs(t.kg + t.diBelakangKg + t.diWadahKg - (t.bukuKg - t.pindahKeluarKg + t.pindahMasukKg)) < 0.011; }
ok('R: karung bahan campuran (lepas) TIDAK mengaku di belakang wadah senama; catatan LAMA tanpa kolom wadah (sebelum 21 Sep) tetap dikenali di belakang wadah senama', (function () {
  terapkanKeCache([{ koleksi: 'wadahLiteran', data: { id: 777001, tanggal: '2026-09-19', jam: '12:30', tipe: 'karung', merk: 'Perahu Layar', kg: 50, lepas: true } }, { koleksi: 'wadahLiteran', data: { id: 777002, tanggal: '2026-09-19', jam: '12:31', tipe: 'karung', merk: 'IR42 Value', kg: 50 } }]);
  var a = karungUntukWadah('Perahu Layar'), b = karungUntukWadah('IR42 Value'); terapkanKeCache([{ koleksi: 'wadahLiteran', hapus: 777001 }, { koleksi: 'wadahLiteran', hapus: 777002 }]);
  return a.dariCatatan === false && a.merk === 'Perahu Layar' && b.dariCatatan === true && b.merk === 'IR42 Value'; })());
ok('R: nama yang tidak ada di buku gudang DITOLAK dibuka (karung di belakang wadah selalu dari karung sumber gudang)', /tidak ada di buku gudang/.test(susunBukaKarung('Beras Khayalan', WR('12:40'), 'Angsa').tolak || ''));
ok('R: calon karung = nama di buku yang tumpukannya masih ada, dengan banyak karungnya', (function () { var c = calonKarung(); return c.length === 2 && c.every(function (t) { return t.kg > 0 && t.karung === Math.floor((t.kg + 0.0001) / 50); }) && c.map(function (t) { return t.merk; }).join() === 'Angsa,IR64 Apex'; })(), JSON.stringify(calonKarung()));
var tX0 = tumpukanGudang('IR64 Apex'), tA0 = tumpukanGudang('Angsa'), pn0 = pindahNama();   // pn0: takar campuran bagian P (2 takar Apex → wadah Angsa = 3,6 kg) sudah pindah nama
var BR = susunBukaKarung('IR64 Apex', WR('13:00'), 'Angsa'); terapkanKeCache(BR.dokumen);
ok('R (inti): karung IR64 Apex dibuka DI BELAKANG WADAH ANGSA → nama karung wadah Angsa = IR64 Apex, campuran bawaannya ikut, dan TUMPUKAN IR64 Apex turun 50 kg; buku Apex & tumpukan Angsa tidak berubah', karungUntukWadah('Angsa').merk === 'IR64 Apex' && karungUntukWadah('Angsa').dariCatatan && wadahUntukKarung('IR64 Apex') === 'Angsa' && resepWadah('Angsa').length === 1 && resepWadah('Angsa')[0].merk === 'IR64 Apex'
  && Math.abs(tX0.kg - tumpukanGudang('IR64 Apex').kg - 50) < 0.011 && tumpukanGudang('IR64 Apex').bukuKg === tX0.bukuKg && tumpukanGudang('Angsa').kg === tA0.kg, JSON.stringify([karungUntukWadah('Angsa'), tumpukanGudang('IR64 Apex')]));
ok('R (temuan tinjau 22 Sep): karung IR64 Apex di belakang ANGSA tidak ikut tergambar/terpotong di wadah IR64 APEX yang belum punya karung — wadah Apex tetap "?" dan takar ke wadah Apex TIDAK menyentuh karung milik Angsa', (function () {
  var kApex = karungBelakang('IR64 Apex', 'IR64 Apex'), kAngsa = karungBelakang('IR64 Apex', 'Angsa');
  var h = hitungTakar('IR64 Apex', [{ merk: 'IR64 Apex', takar: 4 }], s);
  return kApex.diketahui === false && kAngsa.diketahui && kAngsa.sisaKg === 50 && h.sumber[0].dari === 'IR64 Apex' && h.sumber[0].karung.diketahui === false && h.sumber[0].bukaKarung === 0 && lokasiSumber('IR64 Apex', 'Angsa') === 'Angsa'; })(), JSON.stringify([karungBelakang('IR64 Apex', 'IR64 Apex'), hitungTakar('IR64 Apex', [{ merk: 'IR64 Apex', takar: 4 }], s).sumber]));
ok('R: nama yang sama dibuka di DUA tempat → dua kolam terpisah: karung Angsa di belakang wadah Apex 50 kg, kolam Angsa di belakang wadah Angsa tidak berubah; takar Angsa ke wadah Apex mengambil dari karung di belakang Apex', (function () {
  var sblm = karungBelakang('Angsa', 'Angsa').sisaKg; var B = susunBukaKarung('Angsa', WR('13:02'), 'IR64 Apex'); terapkanKeCache(B.dokumen);
  var h = hitungTakar('IR64 Apex', [{ merk: 'Angsa', takar: 2 }], s); var T = susunTakarWadah('IR64 Apex', [{ merk: 'Angsa', takar: 2 }], WR('13:03'), s);
  var ok1 = karungBelakang('Angsa', 'IR64 Apex').sisaKg === 50 && karungBelakang('Angsa', 'Angsa').sisaKg === sblm && h.sumber[0].dari === 'IR64 Apex' && T.dokumen.length === 1 && T.dokumen[0].data.bukuAsal === true && T.dokumen[0].data.sumber[0].dari === 'IR64 Apex';
  terapkanKeCache(T.dokumen);   // dicatat: hanya kolam di belakang wadah Apex yang turun (50 → 46,4); kolam di belakang wadah Angsa tidak
  var ok2 = karungBelakang('Angsa', 'IR64 Apex').sisaKg === 46.4 && karungBelakang('Angsa', 'Angsa').sisaKg === sblm && tinggiWadah('IR64 Apex', s).dituangKg === 3.6;
  terapkanKeCache([{ koleksi: 'wadahLiteran', hapus: B.dokumen[0].data.id }, { koleksi: 'wadahLiteran', hapus: T.dokumen[0].data.id }]); return ok1 && ok2 && karungUntukWadah('IR64 Apex').dariCatatan === false; })(), JSON.stringify([karungBelakang('Angsa', 'IR64 Apex'), karungBelakang('Angsa', 'Angsa')]));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'r1', tanggal: '2026-09-19', jam: '13:05', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 25, totalKg: 20.5, hargaTotal: 337500, hppTotalSaatJual: 270000 } }]);
var tX1 = tumpukanGudang('IR64 Apex'), tA1 = tumpukanGudang('Angsa');
ok('R: literan Angsa TERJUAL 20,5 kg → wadah Angsa & buku Angsa turun sama besar, tumpukan Angsa TIDAK bergeser; jumlahnya menutup', Math.abs(tA0.bukuKg - tA1.bukuKg - 20.5) < 0.011 && Math.abs(tA0.diWadahKg - tA1.diWadahKg - 20.5) < 0.011 && tA1.kg === tA0.kg && menutup(tA1) && menutup(tX1), JSON.stringify([tA0, tA1]));
var bkR = hitungStokKarungPerMerk();
var TR = susunTakarWadah('Angsa', [{ merk: 'IR64 Apex', takar: 5 }], WR('13:10'), s); terapkanKeCache(TR.dokumen);
var tX2 = tumpukanGudang('IR64 Apex'), tA2 = tumpukanGudang('Angsa'), pn = pindahNama();
ok('R (inti, putaran 27): 5 takar (9 kg) dari karung IR64 Apex ke wadah Angsa → karung Apex 50 → 41, wadah Angsa +9; buku TIDAK dipindah (buku Apex & Angsa tetap, tanpa produksi) — 9 kg itu tercatat sebagai BAGIAN IR64 Apex di isi wadah Angsa, jadi tumpukan Apex tidak naik & tumpukan Angsa tidak turun; layar tidak menghitung pindah nama; semuanya menutup', karungBelakang('IR64 Apex').sisaKg === 41 && TR.dokumen.length === 1 && TR.dokumen[0].data.bukuAsal === true && !pn.keluar['IR64 Apex'] && !pn.masuk['Angsa'] && Math.abs(bkR['IR64 Apex'].sisaKg - hitungStokKarungPerMerk()['IR64 Apex'].sisaKg) < 0.011 && Math.abs(hitungStokKarungPerMerk()['Angsa'].sisaKg - bkR['Angsa'].sisaKg) < 0.011 && Math.abs(tX2.diWadahKg - tX1.diWadahKg - 9) < 0.011 && tX2.kg === tX1.kg && tA2.kg === tA1.kg && menutup(tX2) && menutup(tA2) && /karung IR64 Apex 5/.test(TR.patch.kabar), JSON.stringify([tX2, tA2, pn, TR.patch.kabar]));
// catatan takar LAMA (sebelum pindah buku, tanpa produksiId) masih dihitung pindah nama DI LAYAR
terapkanKeCache([{ koleksi: 'wadahLiteran', data: { id: W.idUnik(), tanggal: '2026-09-19', jam: '13:20', tipe: 'takar', wadah: 'Angsa', takar: 7, kgPerTakar: 1.8, kg: 12.6, sumber: [{ merk: 'IR64 Apex', takar: 7, kg: 12.6, dari: 'Angsa' }] } }]);
// wadah Angsa diturunkan dulu lewat penjualan supaya isian berikutnya tidak melewati batas menggunung (catatan lama tadi masuk tanpa penjaga)
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'r1b', tanggal: '2026-09-19', jam: '13:22', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 25, totalKg: 20.5, hargaTotal: 337500, hppTotalSaatJual: 270000 } }]);
tX2 = tumpukanGudang('IR64 Apex'); var pnL = pindahNama();
ok('R: catatan takar LAMA (tanpa produksiId) tetap dihitung pindah nama di layar: keluar Apex 12,6 · masuk Angsa 12,6; menutup', pnL.keluar['IR64 Apex'] === 12.6 && pnL.masuk['Angsa'] === 12.6 && menutup(tX2) && menutup(tumpukanGudang('Angsa')), JSON.stringify([pnL, tX2]));
terapkanKeCache([{ koleksi: 'penyesuaianStok', data: { id: 1790000000000, tanggal: '2026-09-19', jam: '13:30', merk: 'IR64 Apex', kgSistem: tX2.bukuKg, kgFisik: tX2.bukuKg - 12.6, selisihKg: -12.6, alasan: 'Opname' } }]);
ok('R: hitungan gudang (cocokkan) IR64 Apex sesudah itu MENYERAP pindahan 12,6 kg ke buku → pindah-keluar Apex kembali 0 (tidak dipotong dua kali), tumpukan Apex tetap; pindah-masuk Angsa (belum dicocokkan) tetap 12,6', (function () { var p2 = pindahNama(), t = tumpukanGudang('IR64 Apex'); return !p2.keluar['IR64 Apex'] && p2.masuk['Angsa'] === 12.6 && t.kg === tX2.kg && Math.abs(t.bukuKg - (tX2.bukuKg - 12.6)) < 0.011 && menutup(t); })(), JSON.stringify([pindahNama(), tumpukanGudang('IR64 Apex')]));
terapkanKeCache(susunSamakanKarung('IR64 Apex', '2', WR('13:40'), 'Angsa').dokumen);
var tX3 = tumpukanGudang('IR64 Apex'); var TR2 = susunTakarWadah('Angsa', [{ merk: 'IR64 Apex', takar: 3 }], WR('13:45'), s);
ok('R (39c): karung di belakang tinggal 2 kg, isian 3 takar = 5,4 kg → dituang SEADANYA 2 kg (satu dokumen takar bukuAsal, tanpa karung baru, tumpukan tidak disentuh); kabarnya menyebut SEADANYA; owner 7 Okt: karungnya habis → +1 karung bekas (owner 15 Des: buku "Karung bekas IR64 Apex 50 kg")', TR2.dokumen.filter(function (d) { return d.data.lahirKarungBekas; }).length === 1 && TR2.dokumen.filter(function (d) { return d.data.lahirKarungBekas; })[0].data.jenis === 'karungbekas_50kg_ir64_apex' && TR2.dokumen.filter(function (d) { return d.data.lahirKarungBekas; })[0].koleksi === 'stokBahanLiteran' && TR2.dokumen[0].data.tipe === 'takar' && TR2.dokumen[0].data.kg === 2 && TR2.dokumen[0].data.sumber[0].seadanya === true && TR2.dokumen[0].data.bukuAsal === true && TR2.gudang.length === 0 && /SEADANYA/.test(TR2.patch.kabar), JSON.stringify([TR2.dokumen, TR2.patch.kabar]));
terapkanKeCache(TR2.dokumen);
ok('R: sesudahnya karung Apex bersih 0 kg, tumpukan Apex TIDAK berubah; takar Apex berikutnya minta karung baru dari tumpukan; menutup', karungBelakang('IR64 Apex').sisaKg === 0 && Math.abs(tX3.kg - tumpukanGudang('IR64 Apex').kg) < 0.011 && hitungTakar('Angsa', [{ merk: 'IR64 Apex', takar: 3 }], s).sumber[0].bukaKarung === 1 && menutup(tumpukanGudang('IR64 Apex')) && menutup(tumpukanGudang('Angsa')), JSON.stringify([karungBelakang('IR64 Apex'), tX3.kg, tumpukanGudang('IR64 Apex').kg]));
var tA4 = tumpukanGudang('Angsa');
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'r2', tanggal: '2026-09-19', jam: '13:50', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 80, totalKg: 65.6, hargaTotal: 1080000, hppTotalSaatJual: 860000 } }]);
ok('R: LUPA mencatat isi ulang (terjual 65,6 kg, lebih dari isi wadah) → wadah digambar 0 + selisihnya dilaporkan, tapi hitungan tumpukan memakai angka MENTAH: tumpukan Angsa tidak bergeser diam-diam & tetap menutup', (function () { var w = tinggiWadah('Angsa', s), t = tumpukanGudang('Angsa'); return w.sisaKg === 0 && w.lewat > 0 && t.kg === tA4.kg && t.diWadahKg < 0 && menutup(t); })(), JSON.stringify([tinggiWadah('Angsa', s), tumpukanGudang('Angsa')]));
terapkanKeCache([{ koleksi: 'penjualan', hapus: 'r2' }]);
var BR3 = susunBukaKarung('IR64 Apex', WR('14:00'), 'Angsa');
ok('R: menurut buku tumpukan IR64 Apex tidak sampai satu karung → buka karung TETAP dicatat (bukunya yang mungkin salah) tapi kabarnya MEMPERINGATKAN, tidak diam', BR3.dokumen.length === 1 && BR3.patch.kabarAwas === true && /MENURUT BUKU tumpukannya tidak sampai satu karung/.test(BR3.patch.kabar) && BR3.gudang.keKg < 0, JSON.stringify(BR3.patch));
terapkanKeCache(BR3.dokumen);
ok('R: tumpukan yang sudah habis/kurang menurut buku → DISEBUT kurang (minus:true, 0 karung) dan namanya hilang dari calon karung', tumpukanGudang('IR64 Apex').minus === true && tumpukanGudang('IR64 Apex').karung === 0 && calonKarung().map(function (t) { return t.merk; }).join() === 'Angsa' && menutup(tumpukanGudang('IR64 Apex')), JSON.stringify([tumpukanGudang('IR64 Apex'), calonKarung().map(function (t) { return t.merk; })]));
terapkanKeCache([{ koleksi: 'wadahLiteran', hapus: BR3.dokumen[0].data.id }]);
// ---- temuan alur tinjau 22 Sep (dibantah agen, terbukti) — semuanya ditambal
terapkanKeCache(susunIsiUlangWadah('Angsa', WR('14:10'), 30).dokumen); var wdSblm = tinggiWadah('Angsa', s).sisaKg;
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 9000000000000, tanggal: '2026-09-19', jam: '14:10', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 10, totalKg: 8.2, hargaTotal: 135000, hppTotalSaatJual: 110000 } }]);
ok('tinjau: nota literan di MENIT yang sama sesudah samakan (id lebih besar) ikut memotong wadah — pemutus seri id, sama seperti takar', Math.abs(wdSblm - tinggiWadah('Angsa', s).sisaKg - 8.2) < 0.011, JSON.stringify([wdSblm, tinggiWadah('Angsa', s)]));
terapkanKeCache([{ koleksi: 'penjualan', hapus: 9000000000000 }]);
// catatan takar LAMA Apex → Angsa SESUDAH cocokkan 13:30, supaya ada pindahan yang bisa dibuang keliru oleh dokumen rework
terapkanKeCache([{ koleksi: 'wadahLiteran', data: { id: W.idUnik(), tanggal: '2026-09-19', jam: '14:15', tipe: 'takar', wadah: 'Angsa', takar: 2, kgPerTakar: 1.8, kg: 3.6, sumber: [{ merk: 'IR64 Apex', takar: 2, kg: 3.6, dari: 'Angsa' }] } }]);
var pnSblm = pindahNama();
terapkanKeCache([{ koleksi: 'penyesuaianStok', data: { id: 1790000000001, tanggal: '2026-09-19', jam: '14:20', merk: 'IR64 Apex', kgSistem: null, kgFisik: null, selisihKg: 41.5, alasan: 'Rework', dariRework: true } }]);
ok('tinjau: rework dari karantina (penyesuaianStok dariRework, kgFisik null) BUKAN hitungan gudang — pindahan nama sebelumnya tidak dibuang', JSON.stringify(pindahNama()) === JSON.stringify(pnSblm) && pnSblm.keluar['IR64 Apex'] === 3.6 && (pnSblm.masuk['Angsa'] || 0) > 0, JSON.stringify([pnSblm, pindahNama()]));
terapkanKeCache([{ koleksi: 'penyesuaianStok', hapus: 1790000000001 }]);
ok('tinjau: campuran satu baris yang cuma menyalin KARUNG DI BELAKANG wadah tidak disimpan (ikut karung yang sedang terbuka), campuran sungguhan tetap disimpan', (function () { var kn = karungUntukWadah('Angsa').merk; if (kn === 'Angsa') return false;
  var A = susunAturWadah({ penuhKg: '50', puncakKg: '60', isiUlangKg: '10', takarKg: '1,8', daftar: aturWadah().daftar, resep: { Angsa: [{ merk: kn, takar: 1 }] } }, WR('14:30'));
  var B = susunAturWadah({ penuhKg: '50', puncakKg: '60', isiUlangKg: '10', takarKg: '1,8', daftar: aturWadah().daftar, resep: { Angsa: [{ merk: kn, takar: 2 }, { merk: 'Angsa', takar: 1 }] } }, WR('14:31'));
  return !A.tolak && !A.dokumen[0].data.resep.Angsa && !B.tolak && B.dokumen[0].data.resep.Angsa.length === 2; })());
ok('tinjau: "samakan sisa karung" dengan kotak KOSONG / spasi ditolak (bukan 0 kg)', /Ketik dulu/.test(susunSamakanKarung('IR64 Apex', '', WR('14:40'), 'Angsa').tolak || '') && /Ketik dulu/.test(susunSamakanKarung('IR64 Apex', '   ', WR('14:40'), 'Angsa').tolak || '') && !susunSamakanKarung('IR64 Apex', '0', WR('14:40'), 'Angsa').tolak);

// ================= PUTARAN 15: WADAH DIJUAL (keputusan owner 17 Sep) =================
terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
var rw = susunRak(s).wadah;
ok('W: rak wadah = hanya jenis BERHARGA JUAL: 5 kg Kembang · 5 kg Putri Agri · karung bekas campur + per merek yang bersisa (owner 15 Des: Angsa & IR64 Apex lahir dari takar di atas, ikut harga campur) (paper bag 10 L punya stok 100 tapi tanpa harga → tidak tampil)', rw.map(function (c) { return c.kunci; }).join() === '5kg_kembang,5kg_putriagri,karungbekas_50kg_angsa,karungbekas,karungbekas_50kg_ir64_apex', JSON.stringify(rw.map(function (c) { return c.kunci; })));
var cw = chip('wadah', '5kg_kembang');
ok('W: kantong 5 kg Kembang: bebas 90 lembar (100 beli − 10 pakai), harga 2.000, modal 1.125 (rata-rata beli), margin 875 — dari mesin hitungStokBahanKemasan', cw.sisa === 90 && cw.harga === 2000 && cw.modal === 1125 && cw.adaModal === true && !cw.modalAneh && /margin Rp875/.test(cw.teksModal), JSON.stringify(cw));
var cpa = chip('wadah', '5kg_putriagri');
ok('W: kantong Putri Agri hanya opname (tanpa harga beli) → sisa 20, modal BELUM ADA (bukan Rp0), kalimatnya jujur', cpa.sisa === 20 && cpa.modal === null && cpa.adaModal === false && /belum pernah tercatat dibeli/.test(cpa.teksModal), JSON.stringify(cpa));
var ckb = chip('wadah', 'karungbekas');
ok('W: karung bekas = hasil samping: tidak dibatasi buku (tanpaBatas), modal di buku Rp1 → modalAneh & teksnya bilang catatan beli salah satuan', ckb.tanpaBatas === true && ckb.hasilSamping === true && ckb.modal === 1 && ckb.modalAneh === true && /salah satuan/.test(ckb.teksModal) && maksUntuk(ckb) === null, JSON.stringify(ckb));
terap(ketukChip(s, cw)); terap({ ketik: '6' }); terap(masukkan(s));
ok('W: 6 lembar masuk: baris jenis "wadah", jenisWadah, namaProduk "Kantong Kembang 5 kg", jumlahUnit 6, totalKg 0, hargaTotal 12.000, HPP 6.750', s.keranjang.length === 1 && s.keranjang[0].trx.jenis === 'wadah' && s.keranjang[0].trx.jenisWadah === '5kg_kembang' && s.keranjang[0].trx.namaProduk === 'Kantong Kembang 5 kg' && s.keranjang[0].trx.jumlahUnit === 6 && s.keranjang[0].trx.totalKg === 0 && s.keranjang[0].trx.hargaTotal === 12000 && s.keranjang[0].trx.hppTotalSaatJual === 6750, JSON.stringify(s.keranjang[0].trx));
ok('W: rak sesudahnya: kantong 5 kg bebas 84 (90 − 6 di keranjang)', chip('wadah', '5kg_kembang').sisa === 84, chip('wadah', '5kg_kembang').sisa);
terap(ketukChip(s, chip('wadah', '5kg_kembang'))); terap({ ketik: '85' }); p = masukkan(s);
ok('W: 85 lembar lagi ditolak — langit-langit buku kantong 84', p.kabarAwas && /bebas dijual sekarang 84 lembar/.test(p.kabar), p.kabar);
terap({ ketik: '2,5' }); p = masukkan(s); ok('W: lembar pecahan ditolak', /per lembar/.test(p.kabar), p.kabar);
terap({ ketik: '' }); ok('W: tuts koma dimatikan untuk wadah', tekanTuts(s, ',').ketik === undefined);
// contoh owner 17 Sep: 6 L literan + kemasan 5 kg (di kotak pasir: 6 × 13.500 + 2.000)
terap({ pilih: null, lembar: null }); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '6' }); terap(masukkan(s)); terap(ketukChip(s, chip('wadah', '5kg_kembang'))); terap({ ketik: '1' }); terap(masukkan(s));
ok('W: contoh owner — literan 6 L (81.000) + 1 kantong 5 kg (2.000) + 6 kantong tadi (12.000) = subtotal 95.000: wadah menambah omzet', hitungTagihan(s).subtotal === 95000 && s.keranjang.length === 3, JSON.stringify(hitungTagihan(s)));
// nota: dokumen pakai id+1 di koleksi bahannya, mesin membaca stok turun & laba naik
terap({ uang: 0 }); terap(uangPas(s)); var NW = susunNotaDokumen(s, W);
var dokW = NW.dokumen.filter(function (d) { return d.koleksi === 'penjualan' && d.data.jenis === 'wadah'; }); var pakaiW = NW.dokumen.filter(function (d) { return d.koleksi === 'stokBahanKemasan'; });
ok('W: nota → 2 baris wadah + 2 dokumen stokBahanKemasan tipe pakai (id nota + 1, jumlah 6 & 1, hargaTotal 0, catatan menyebut notanya)', dokW.length === 2 && pakaiW.length === 2 && pakaiW.every(function (d, i) { return d.data.tipe === 'pakai' && d.data.jenis === '5kg_kembang' && d.data.id === dokW[i].data.id + 1 && d.data.hargaTotal === 0 && /nota id/.test(d.data.catatan); }) && pakaiW.map(function (d) { return d.data.jumlah; }).join() === '6,1', JSON.stringify(pakaiW));
ok('W: baris wadah di dokumen tidak membawa isian layar (label/satuan/jumlah/hargaSatuan)', dokW.every(function (d) { return d.data.label === undefined && d.data.satuan === undefined && d.data.jumlah === undefined && d.data.hargaSatuan === undefined && d.data.hargaAsliSatuan === 2000; }), JSON.stringify(dokW[0].data));
ok('W: ringkasan nota menyebut 7 lembar wadah dijual', /7 lembar wadah dijual/.test(NW.ringkas), NW.ringkas);
var labaSblm = hitungLabaRentang(function (t) { return t === '2026-09-19'; }); var stokSblm = hitungStokBahanKemasan()['5kg_kembang'].sisaPcs; var kemSblm = JSON.stringify(Object.keys(hitungStokKemasan())); var krgSblm = JSON.stringify(Object.keys(hitungStokKarungPerMerk()));
terapkanKeCache(NW.dokumen);
var labaSdh = hitungLabaRentang(function (t) { return t === '2026-09-19'; });
ok('W: MESIN BEKU membaca: buku kantong 90 → 83; omzet hari itu +95.000 (termasuk 14.000 wadah); HPP wadah 7 × 1.125 = 7.875 ikut; margin naik 14.000 − 7.875 untuk wadahnya', hitungStokBahanKemasan()['5kg_kembang'].sisaPcs === stokSblm - 7 && labaSdh.omzetHitung - labaSblm.omzetHitung === 95000 && labaSdh.hpp - labaSblm.hpp === 7875 + Math.round(chip('literan', 'Angsa').hppPerKg * 4.92) + 395, JSON.stringify([labaSblm, labaSdh]));
ok('W: mesin stok BERAS tidak menyentuh baris wadah — kunci merek/kemasan tidak bertambah', JSON.stringify(Object.keys(hitungStokKemasan())) === kemSblm && JSON.stringify(Object.keys(hitungStokKarungPerMerk())) === krgSblm);
ok('W: sesudah tercatat, chip wadah kembali 83 bebas (keranjang kosong lagi)', (function () { terap({ keranjang: [] }); return chip('wadah', '5kg_kembang').sisa === 83; })(), chip('wadah', '5kg_kembang').sisa);
var PB = susunPembatalan({ trxId: NW.trxId, idPenjualan: NW.idPenjualan, piutangId: null, pesanan: null, retur: null }, 'uji', { kini: '2026-09-19T10:20:00.000Z' });
ok('W: pembatalan mencabut dokumen pakai kantong (2 stokBahanKemasan + 1 stokBahanLiteran kantong literan)', PB.hapus.filter(function (x) { return x.koleksi === 'stokBahanKemasan'; }).length === 2 && PB.hapus.filter(function (x) { return x.koleksi === 'stokBahanLiteran'; }).length === 1, JSON.stringify(PB.hapus));
terapkanKeCache(PB.dokumen); terapkanKeCache(PB.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));
ok('W: sesudah dibatalkan buku kantong pulih ke 90', hitungStokBahanKemasan()['5kg_kembang'].sisaPcs === 90 && chip('wadah', '5kg_kembang').sisa === 90, hitungStokBahanKemasan()['5kg_kembang'].sisaPcs);
// wadah tanpa modal → baris TANPA hppTotalSaatJual → mesin laba: "tanpa HPP", bukan margin 100 %
terap(ketukChip(s, chip('wadah', '5kg_putriagri'))); terap({ ketik: '4' }); terap(masukkan(s)); terap({ uang: 0 }); terap(uangPas(s));
var NP = susunNotaDokumen(s, W); var bP = NP.dokumen.filter(function (d) { return d.koleksi === 'penjualan'; })[0].data;
ok('W: baris wadah tanpa modal: hargaTotal 10.000, TANPA kolom hppTotalSaatJual (bukan 0)', bP.hargaTotal === 10000 && !('hppTotalSaatJual' in bP), JSON.stringify(bP));
var lbA = hitungLabaRentang(function (t) { return t === '2026-09-19'; }); terapkanKeCache(NP.dokumen); var lbB = hitungLabaRentang(function (t) { return t === '2026-09-19'; });
ok('W: mesin laba menaruhnya di TANPA HPP (+1 baris, omzetTanpaHpp +10.000), margin TIDAK bergerak — labanya belum bisa disebut', lbB.jumlahTanpaHpp - lbA.jumlahTanpaHpp === 1 && lbB.omzetTanpaHpp - lbA.omzetTanpaHpp === 10000 && lbB.margin === lbA.margin && lbB.omzetPenuh - lbA.omzetPenuh === 10000, JSON.stringify([lbA, lbB]));
NP.idPenjualan.forEach(function (id) { terapkanKeCache([{ koleksi: 'penjualan', hapus: id }, { koleksi: 'stokBahanKemasan', hapus: id + 1 }]); }); terap({ keranjang: [] });
// karung bekas: tidak dibatasi buku, bukunya tetap dipotong (stokBahanLiteran)
terap(ketukChip(s, chip('wadah', 'karungbekas'))); terap({ ketik: '10' }); terap(masukkan(s));
ok('W: "jual karung bekas gak? mau 10" → 10 × 1.500 = 15.000, HPP 10 × Rp1 (modal buku) — dan modal anehnya dilaporkan di chip', s.keranjang[0].trx.hargaTotal === 15000 && s.keranjang[0].trx.hppTotalSaatJual === 10 && chip('wadah', 'karungbekas').modalAneh, JSON.stringify(s.keranjang[0].trx));
terap({ uang: 0 }); terap(uangPas(s)); var NK = susunNotaDokumen(s, W);
ok('W: dokumen pakainya masuk stokBahanLiteran (koleksi karung bekas), 10 lembar', NK.dokumen.some(function (d) { return d.koleksi === 'stokBahanLiteran' && d.data.tipe === 'pakai' && d.data.jenis === 'karungbekas' && d.data.jumlah === 10; }), JSON.stringify(NK.dokumen.map(function (d) { return d.koleksi; })));
terap({ keranjang: [] });
// parkir memegang lembar wadah; sering mengenal wadah
terap(ketukChip(s, chip('wadah', '5kg_kembang'))); terap({ ketik: '50' }); terap(masukkan(s)); terap(parkir(s));
ok('W: struk parkir memegang 50 lembar → chip bebas 40 & menyebut dipegang struk lain', chip('wadah', '5kg_kembang').sisa === 40 && chip('wadah', '5kg_kembang').dipegang === 50, JSON.stringify(chip('wadah', '5kg_kembang')));
terap(ketukChip(s, chip('wadah', '5kg_kembang'))); terap({ ketik: '41' }); p = masukkan(s); ok('W: 41 ditolak, kalimat menyebut struk lain memegang 50 lembar', /40 lembar/.test(p.kabar) && /memegang 50 lembar/.test(p.kabar), p.kabar);
terap(buangAntrean(s, s.antrean[0].id)); terap({ keranjang: [], pilih: null, lembar: null });
// ---- REPACK + wadah: dijual (baris sendiri) / ditanggung toko (HPP) / upah per nota
terap(ketukChip(s, chip('repack', 'Angsa'))); terap({ ketik: '10', rpWadah: '5kg_kembang', rpLembar: '2', rpDijual: true, rpUpah: '' });
ok('W: saran lembar = kg ÷ muatan dibulatkan KE ATAS: 10 kg / 5 = 2; 11 kg → 3; 25 kg karung bekas → 1; 26 → 2', saranLembar(10, '5kg_kembang') === 2 && saranLembar(11, '5kg_kembang') === 3 && saranLembar(25, 'karungbekas') === 1 && saranLembar(26, 'karungbekas') === 2);
terap(masukkan(s));
ok('W: repack 10 kg DIJUAL wadahnya → DUA baris: repack 10 × 13.800 = 138.000 (tanpa kemasanRepack) + wadah 2 lembar 4.000', s.keranjang.length === 2 && s.keranjang[0].trx.jenis === 'repacking' && s.keranjang[0].trx.hargaTotal === 138000 && !s.keranjang[0].trx.kemasanRepack && s.keranjang[1].trx.jenis === 'wadah' && s.keranjang[1].trx.jumlahUnit === 2 && s.keranjang[1].trx.hargaTotal === 4000 && s.rpWadah === '' && s.rpLembar === '', JSON.stringify(s.keranjang));
terap({ keranjang: [] }); terap(ketukChip(s, chip('repack', 'Angsa'))); terap({ ketik: '10', rpWadah: '5kg_kembang', rpLembar: '2', rpDijual: false, rpUpah: '5.000' });
var hppRepack = Math.round(chip('repack', 'Angsa').hppPerKg * 10); terap(masukkan(s));
ok('W: repack 10 kg DITANGGUNG toko + upah 5.000 → SATU baris: hargaTotal 138.000 + 5.000 = 143.000, upahRepack 5.000, HPP = beras + 2 × 1.125, kemasanRepack tercatat', s.keranjang.length === 1 && s.keranjang[0].trx.hargaTotal === 143000 && s.keranjang[0].trx.upahRepack === 5000 && s.keranjang[0].trx.kemasanRepack === '5kg_kembang' && s.keranjang[0].trx.jumlahKemasanRepackDipakai === 2 && s.keranjang[0].trx.biayaKemasanRepack === 2250 && s.keranjang[0].trx.hppTotalSaatJual === hppRepack + 2250, JSON.stringify(s.keranjang[0].trx));
ok('W: wadah yang ditanggung ikut memegang buku kantong: chip wadah bebas 88', chip('wadah', '5kg_kembang').sisa === 88, chip('wadah', '5kg_kembang').sisa);
var idR = s.keranjang[0].id; terap(ubahJumlahBaris(s, idR, 5));
ok('W: +5 kg membangun ulang baris dengan wadah & upah DIPERTAHANKAN: 15 × 13.800 + 5.000 = 212.000, kemasanRepack tetap 2 lembar', s.keranjang[0].trx.hargaTotal === 212000 && s.keranjang[0].trx.upahRepack === 5000 && s.keranjang[0].trx.jumlahKemasanRepackDipakai === 2, JSON.stringify(s.keranjang[0].trx));
terap({ negoAlasan: 'beras sisa' }); terap(terapkanNego(s, idR, 13000)); ok('W: nego per kg (di bawah modal beras + wadah ditanggung → owner dengan alasan) tetap menyimpan upah: 15 × 13.000 + 5.000 = 200.000', s.keranjang[0].trx.hargaTotal === 200000 && s.keranjang[0].trx.upahRepack === 5000, s.keranjang[0].trx.hargaTotal);
terap({ uang: 0 }); terap(uangPas(s)); var NR = susunNotaDokumen(s, W); var bR = NR.dokumen.filter(function (d) { return d.koleksi === 'penjualan'; })[0].data;
ok('W: dokumen repack membawa kemasanRepack/jumlahKemasanRepackDipakai/biayaKemasanRepack/upahRepack + satu dokumen pakai 2 lembar; ringkasannya menyebut ditanggung toko & upah', bR.kemasanRepack === '5kg_kembang' && bR.jumlahKemasanRepackDipakai === 2 && bR.upahRepack === 5000 && NR.dokumen.some(function (d) { return d.koleksi === 'stokBahanKemasan' && d.data.jumlah === 2 && /ditanggung toko/.test(d.data.catatan); }) && /2 lembar wadah ditanggung toko/.test(NR.ringkas) && /upah repack Rp5\.000/.test(NR.ringkas), NR.ringkas);
terap({ keranjang: [] }); terap(ketukChip(s, chip('repack', 'Angsa'))); terap({ ketik: '10', rpWadah: 'paperbag10l', rpLembar: '1', rpDijual: true, rpUpah: '' }); p = masukkan(s);
ok('W: wadah TANPA harga jual tidak bisa "dijual" — ditolak dengan arahan setel harga / ditanggung toko', p.kabarAwas && /belum punya harga jual/.test(p.kabar) && s.keranjang.length === 0, p.kabar);
terap({ rpDijual: false }); terap(masukkan(s)); ok('W: … tapi boleh DITANGGUNG toko (paper bag 10 L, modal 395 masuk HPP)', s.keranjang.length === 1 && s.keranjang[0].trx.kemasanRepack === 'paperbag10l' && s.keranjang[0].trx.biayaKemasanRepack === 395, JSON.stringify(s.keranjang[0].trx));
terap({ keranjang: [] }); terap(ketukChip(s, chip('repack', 'Angsa'))); terap({ ketik: '10', rpWadah: '5kg_kembang', rpLembar: '95', rpDijual: false, rpUpah: '' }); p = masukkan(s);
ok('W: 95 lembar ditanggung melebihi buku 90 → ditolak ("kantong yang belum ada dibeli dulu")', p.kabarAwas && /buku 90 lembar/.test(p.kabar), p.kabar);
terap({ keranjang: [], pilih: null, lembar: null, rpWadah: '', rpLembar: '', rpDijual: true, rpUpah: '' });
// ---- atur harga jual wadah
var AW = susunAturHargaWadah({ '5kg_kembang': '2000', 'paperbag10l': '50' }, W);
ok('W: harga per lembar Rp50 DITOLAK (lantai Rp100 — salah satuan)', /salah satuan/.test(AW.tolak || ''), JSON.stringify(AW));
AW = susunAturHargaWadah({ '5kg_kembang': '2000', 'paperbag10l': '600', 'karungbekas': '', 'jenisAsing': '1000' }, W);
ok('W: yang berubah saja yang ditulis: paper bag 10 L 600 (baru), karung bekas dicabut (0, hargaSebelum 1.500); 5 kg sama → tidak; jenis asing diabaikan', !AW.tolak && AW.dokumen.length === 2 && AW.dokumen.every(function (d) { return d.koleksi === 'hargaWadah' && d.data.id === d.data.jenis; }) && AW.dokumen.find(function (d) { return d.data.jenis === 'paperbag10l'; }).data.harga === 600 && AW.dokumen.find(function (d) { return d.data.jenis === 'karungbekas'; }).data.harga === 0 && AW.dokumen.find(function (d) { return d.data.jenis === 'karungbekas'; }).data.hargaSebelum === 1500, JSON.stringify(AW.dokumen));
terapkanKeCache(AW.dokumen);
ok('W: rak wadah mengikuti katalog: paper bag 10 L kini tampil, karung bekas hilang', susunRak(s).wadah.map(function (c) { return c.kunci; }).join() === '5kg_kembang,5kg_putriagri,paperbag10l', JSON.stringify(susunRak(s).wadah.map(function (c) { return c.kunci; })));
ok('W: tanpa perubahan → ditolak "tidak ada yang berubah"', /Tidak ada harga yang berubah/.test(susunAturHargaWadah({ '5kg_kembang': '2000' }, W).tolak || ''));
terapkanKeCache([{ koleksi: 'hargaWadah', data: { id: 'karungbekas', jenis: 'karungbekas', harga: 1500 } }, { koleksi: 'hargaWadah', data: { id: 'paperbag10l', jenis: 'paperbag10l', harga: 0 } }]);
ok('W: sering mengenal baris wadah (kunciBaris wadah|jenis) — baris wadah kemarin masuk hitungan', (function () { terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'sw1', tanggal: '2026-09-18', jam: '09:00', caraBayar: 'Tunai', jenis: 'wadah', jenisWadah: '5kg_kembang', namaProduk: 'Kantong Kembang 5 kg', jumlahUnit: 3, totalKg: 0, hargaTotal: 6000, hppTotalSaatJual: 3375 } }]); var r = susunRak(s).sering.some(function (c) { return c.id === 'wadah|5kg_kembang'; }); terapkanKeCache([{ koleksi: 'penjualan', hapus: 'sw1' }]); return r; })());

// ================= PUTARAN 15: STRUK (JS3-A kertas & WA, JS3-C aturan otomatis) =================
var A0 = stAtur();
ok('S: setelan bawaan: kop Toko Beras M.IQBAL, kertas 58, aturan otomatis MATI dua-duanya, kaki "Terima kasih 🙏"', A0.kop.nama === 'Toko Beras M.IQBAL' && A0.kertas === 58 && A0.oto.cetak === 'tidak' && A0.oto.wa === 'tidak' && /Terima kasih/.test(A0.kaki) && A0.sertakan.rincian === true, JSON.stringify(A0));
var n1 = notaDari({ grupNota: 'g1' }); var st1 = susunStruk(n1, A0, null);
ok('S: nota g1 (Bu Suti, 2 karung 5 kg 144.000, tunai) — kop di atas (huruf besar, di tengah), tanggal + jam, nama, baris barang, TOTAL, Bayar: Tunai, kaki di akhir', st1.kertas[0].trim() === 'TOKO BERAS M.IQBAL' && st1.kertas.some(function (t) { return /2026/.test(t) && /08:10/.test(t); }) && st1.kertas.indexOf('Pembeli: Bu Suti') >= 0 && /^Nota No\. \d+$/.test(st1.kertas[2]) && st1.kertas.some(function (t) { return /^Kembang karung 5 kg/.test(t); }) && st1.kertas.some(function (t) { return /^  2 karung × 72\.000\s+Rp144\.000$/.test(t); }) && !/kemasan/.test(st1.teks) && st1.kertas.some(function (t) { return /^TOTAL\s+Rp144\.000$/.test(t); }) && st1.kertas.some(function (t) { return t === 'Bayar: Tunai'; }) && /Terima kasih/.test(st1.kertas[st1.kertas.length - 1]), st1.teks);
ok('S: 58 mm = 30 kolom, angka rata kanan; 80 mm = 42 kolom', st1.kertas.find(function (t) { return /^TOTAL/.test(t); }).length === 30 && susunStruk(n1, A0, { kertas: 80 }).kertas.find(function (t) { return /^TOTAL/.test(t); }).length === 42, JSON.stringify([st1.lebar, susunStruk(n1, A0, { kertas: 80 }).lebar]));
ok('S: wujud WhatsApp = isi yang sama tanpa spasi pengisi, TOTAL & kop ditebalkan *…*', /^\*TOKO BERAS M\.IQBAL\*\n/.test(st1.wa) && /\n\*TOTAL   Rp144\.000\*\n/.test(st1.wa) && !/ {6,}/.test(st1.wa) && /^https:\/\/wa\.me\/\?text=\*TOKO%20BERAS/.test(tautanWa(st1.wa)), st1.wa);
var n2 = notaDari({ id: 's2' }); var st2 = susunStruk(n2, A0, null);
ok('S: nota BON Deka: "BON — belum dibayar", a.n. Deka, sisa bon 890.000 dari mesin piutang (saldo awal + kredit ini)', st2.kertas.some(function (t) { return t === 'BON — belum dibayar'; }) && st2.kertas.some(function (t) { return t === 'a.n. Deka'; }) && st2.sisaBon === 890000 && st2.kertas.some(function (t) { return /^Sisa bon Deka\s+Rp890\.000$/.test(t); }), st2.teks);
ok('S: sisa bon bisa tidak disertakan; kalimat kaki bisa dilepas; tanpa rincian baris barang hilang tapi TOTAL tetap', !susunStruk(n2, A0, { sertakan: { bon: false } }).kertas.some(function (t) { return /^Sisa bon/.test(t); }) && !/Terima kasih/.test(susunStruk(n2, A0, { sertakan: { kaki: false } }).teks) && (function () { var x = susunStruk(n1, A0, { sertakan: { rincian: false } }).kertas; return !x.some(function (t) { return /Kembang/.test(t); }) && x.some(function (t) { return /^TOTAL/.test(t); }); })());
// nota yang disusun sistem baru: potongan + pembulatan + wadah + upah → baris kotor + potongan + pembulatan + upah = TOTAL (menutup)
terap({ keranjang: [], pelanggan: 'Bu Suti', cara: 'Tunai', uang: 0, potongan: 0, tukar: null, pesananId: null });
terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); terap(ketukChip(s, chip('wadah', 'karungbekas'))); terap({ ketik: '3' }); terap(masukkan(s));
terap(ketukChip(s, chip('repack', 'Angsa'))); terap({ ketik: '2', rpUpah: '1000' }); terap(masukkan(s)); terap(setelPotongan(s, 1300)); terap(tambahUang(s, 100000)); terap(tambahUang(s, 5000));
var NS = susunNotaDokumen(s, W); terapkanKeCache(NS.dokumen); var nS = notaDari({ trxId: NS.trxId }); var stS = susunStruk(nS, A0, null);
ok('S: nota baru (kemasan 72.000 + karung bekas 3 × 1.500 + repack 2 kg 27.600 + upah 1.000 − potongan 1.300, dibulatkan tunai) — struk memuat Potongan −1.300, Pembulatan, upah repack, dan TOTAL = jumlah hargaTotal', stS.pot === 1300 && stS.bulat === NS.bulatNota && stS.upah === 1000 && stS.total === NS.totalBayar && stS.kertas.some(function (t) { return /^Potongan\s+−Rp1\.300$/.test(t); }) && stS.kertas.some(function (t) { return /^Pembulatan Rp500\s+\+Rp/.test(t); }) && stS.kertas.some(function (t) { return /^  upah repack\s+Rp1\.000$/.test(t); }) && stS.kertas.some(function (t) { return /^  3 lembar × 1\.500\s+Rp4\.500$/.test(t); }), stS.teks);
ok('S: HITUNGAN MENUTUP: jumlah baris kotor − potongan + pembulatan + upah = TOTAL', nS.baris.reduce(function (a, p) { return a + kotorBaris(p); }, 0) - stS.pot + stS.bulat + stS.upah === stS.total, JSON.stringify([nS.baris.map(kotorBaris), stS.pot, stS.bulat, stS.upah, stS.total]));
ok('S: uang diterima 105.000 & kembalian tertulis', stS.kertas.some(function (t) { return /^Uang diterima\s+Rp105\.000$/.test(t); }) && stS.kertas.some(function (t) { return new RegExp('^Kembali\\s+' + RP(105000 - NS.totalBayar).replace('.', '\\.') + '$').test(t); }), stS.teks);
ok('S: nota tanpa nama ditulis "Tanpa nama"; nota QRIS ditulis Bayar: QRIS tanpa MDR/rekening', (function () { terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'sq1', trxId: 'tq1', tanggal: '2026-09-19', jam: '12:00', caraBayar: 'QRIS', namaPelanggan: '', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: 72000, hppTotalSaatJual: 66000 } }]); var x = susunStruk(notaDari({ trxId: 'tq1' }), A0, null); terapkanKeCache([{ koleksi: 'penjualan', hapus: 'sq1' }]); return x.kertas.indexOf('Pembeli: tanpa nama') >= 0 && x.kertas.some(function (t) { return t === 'Bayar: QRIS'; }) && !/MDR|rekening/i.test(x.teks); })());
// B4 (owner 8 Des 2026): kemasan hasil adukan 50 & 25 kg ditulis "karung" di struk ("Kembang karung 25 kg"). Owner 15 Des 2026 (Catatan sistem): SEMUA ukuran —
// "Kembang karung 5 kg" / "Kembang karung 2,5 kg", jumlahnya "N karung × …", kata "kemasan" tidak ada lagi di kertas struk
ok('B4 + 15 Des struk: kemasan SEMUA ukuran → "Kembang karung 25 kg" / "50 kg" / "5 kg" / "2,5 kg" (ukuran teks "25" juga), jumlah "N karung × …", tanpa kata "kemasan"; karung utuh tetap "… karung 50 kg"', (function () {
  var B = [{ id: 'sk1', ukuranKemasan: 25, jumlahUnit: 2, totalKg: 50, hargaTotal: 600000 }, { id: 'sk2', ukuranKemasan: 50, jumlahUnit: 1, totalKg: 50, hargaTotal: 590000 }, { id: 'sk3', ukuranKemasan: '25', jumlahUnit: 1, totalKg: 25, hargaTotal: 300000 },
    { id: 'sk4', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: 72000 }, { id: 'sk5', ukuranKemasan: 2.5, jumlahUnit: 1, totalKg: 2.5, hargaTotal: 36000 }].map(function (x) { return Object.assign({ trxId: 'tk25', tanggal: '2026-09-19', jam: '12:05', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'kemasan', namaProduk: 'Kembang', hppTotalSaatJual: 0 }, x); });
  terapkanKeCache(B.map(function (x) { return { koleksi: 'penjualan', data: x }; })); var k = susunStruk(notaDari({ trxId: 'tk25' }), A0, null).kertas.map(function (x) { return x.trim(); });
  terapkanKeCache(B.map(function (x) { return { koleksi: 'penjualan', hapus: x.id }; }));
  var n25 = k.filter(function (x) { return x.indexOf('Kembang karung 25 kg') === 0; }).length, n50 = k.filter(function (x) { return x.indexOf('Kembang karung 50 kg') === 0; }).length;
  return n25 === 2 && n50 === 1 && k.some(function (x) { return x.indexOf('Kembang karung 5 kg') === 0; }) && k.some(function (x) { return x.indexOf('Kembang karung 2,5 kg') === 0; }) && !k.some(function (x) { return /^Kembang (25|50|5|2,5) kg/.test(x) || /kemasan/.test(x); })
    && k.some(function (x) { return /^2 karung × 300\.000/.test(x); })
    && namaBaris({ jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50 }) === 'Angsa karung 50 kg' && namaBaris({ jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 10 }) === 'Kembang karung 10 kg';
})());
var PS = susunPembatalan({ trxId: NS.trxId, idPenjualan: NS.idPenjualan, piutangId: null, pesanan: null, retur: null }, 'uji', { kini: '2026-09-19T10:30:00.000Z' }); terapkanKeCache(PS.dokumen);
ok('S: nota yang dibatalkan: struknya berkata "(catatan ini sudah dibatalkan)" dan kepalanya tidak berlaku', (function () { var x = notaDari({ trxId: NS.trxId }); return x.berlaku === false && x.dibatalkan === true && susunStruk(x, A0, null).kertas.some(function (t) { return /sudah dibatalkan/.test(t); }); })());
NS.idPenjualan.forEach(function (id) { terapkanKeCache([{ koleksi: 'penjualan', hapus: id }]); }); PS.hapus.forEach(function (x) { terapkanKeCache([{ koleksi: x.koleksi, hapus: x.id }]); }); terap({ keranjang: [], pelanggan: '', uang: 0, potongan: 0 });
// aturan otomatis (JS3-C)
ok('S: bawaan: tidak ada yang otomatis', putusOto(A0, n1).teks === 'tidak' && putusOto(A0, n2).teks === 'tidak');
var A1 = JSON.parse(JSON.stringify(A0)); A1.oto = { cetak: 'tunai', wa: 'bon' };
ok('S: aturan cetak tunai / WA bon: nota tunai → cetak, nota bon → WA', putusOto(A1, n1).cetak === true && putusOto(A1, n1).wa === false && putusOto(A1, n2).wa === true && putusOto(A1, n2).cetak === false, JSON.stringify([putusOto(A1, n1), putusOto(A1, n2)]));
A1.oto = { cetak: 'semua', wa: 'semua' }; ok('S: semua + semua → cetak + WA', putusOto(A1, n2).teks === 'cetak + WA');
A1.perOrang = { 'deka': 'tidak' }; ok('S: pilihan pelanggan "tidak perlu" mengalahkan aturan (Deka)', putusOto(A1, n2).teks.indexOf('tidak') === 0 && !putusOto(A1, n2).wa && !putusOto(A1, n2).cetak, putusOto(A1, n2).teks);
A1.perOrang = { 'bu suti': 'wa' }; A1.oto = { cetak: 'tunai', wa: 'tidak' }; ok('S: "selalu WA" mengalahkan cetak-tunai untuk Bu Suti', putusOto(A1, n1).wa === true && putusOto(A1, n1).cetak === false);
// setelan tersimpan & dibaca lagi
var AS = susunAturStruk({ kop: { nama: 'Toko Beras Contoh', alamat: 'Jl. Contoh 1', telp: '0812-0000' }, kaki: '', kertas: 80, sertakan: { rincian: true, bon: false, kaki: true, pelayan: false }, oto: { cetak: 'tunai', wa: 'bon' }, perOrang: { 'Bu Suti': 'wa', 'X': 'ikut' } }, W);
ok('S: susunAturStruk → dokumen aturanToko/struk; perOrang dikunci lewat kunciPelanggan, "ikut" tidak disimpan', !AS.tolak && AS.dokumen[0].koleksi === 'aturanToko' && AS.dokumen[0].data.id === 'struk' && AS.dokumen[0].data.perOrang['bu suti'] === 'wa' && !('x' in AS.dokumen[0].data.perOrang) && AS.dokumen[0].data.kertas === 80, JSON.stringify(AS));
terapkanKeCache(AS.dokumen); var A2 = stAtur(); var st3 = susunStruk(n1, A2, null);
ok('S: setelan owner terpakai: kop baru + alamat + telp, 42 kolom, sisa bon mati, kaki kosong → tanpa baris kaki, Dilayani dimatikan', st3.kertas[0].trim() === 'TOKO BERAS CONTOH' && /Jl\. Contoh 1/.test(st3.kertas[1]) && /Telp 0812-0000/.test(st3.kertas[2]) && st3.lebar === 42 && st3.kertas[st3.kertas.length - 1] !== '' && !/Terima kasih/.test(st3.teks) && A2.sertakan.bon === false && A2.oto.cetak === 'tunai', st3.teks);
ok('S: ditolak: nama kop kosong / kertas 70 / pilihan aturan asing', /kosong/.test(susunAturStruk({ kop: { nama: ' ' }, kertas: 58, oto: { cetak: 'tidak', wa: 'tidak' } }, W).tolak) && /58 atau 80/.test(susunAturStruk({ kop: { nama: 'A' }, kertas: 70, oto: { cetak: 'tidak', wa: 'tidak' } }, W).tolak) && /tidak dikenal/.test(susunAturStruk({ kop: { nama: 'A' }, kertas: 58, oto: { cetak: 'kadang', wa: 'tidak' } }, W).tolak));
terapkanKeCache([{ koleksi: 'aturanToko', hapus: 'struk' }]);
var SK = susunStrukKeluar(n1, 'wa', W, 'uji'); terapkanKeCache([SK]);
ok('S: struk keluar dicatat (koleksi strukKeluar: trxId/grupNota, cara, nama, total) dan riwayat hari itu membacanya', SK.koleksi === 'strukKeluar' && SK.data.trxId === 'g1' && SK.data.cara === 'wa' && SK.data.total === 144000 && riwayatStruk('2026-09-19').length === 1 && riwayatStruk('2026-09-19')[0].cara === 'WhatsApp', JSON.stringify(riwayatStruk('2026-09-19')));
ok('S: Dilayani = kolom oleh baris nota bila disertakan', (function () { terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'so1', trxId: 'to1', tanggal: '2026-09-19', jam: '12:30', caraBayar: 'Tunai', namaPelanggan: 'Bu Suti', oleh: 'Ben', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: 72000, hppTotalSaatJual: 66000 } }]); var x = susunStruk(notaDari({ trxId: 'to1' }), A0, null); var y = susunStruk(notaDari({ trxId: 'to1' }), A0, { sertakan: { pelayan: false } }); terapkanKeCache([{ koleksi: 'penjualan', hapus: 'so1' }]); return x.kertas.some(function (t) { return t === 'Dilayani: Ben'; }) && !y.kertas.some(function (t) { return /Dilayani/.test(t); }); })());
ok('S: nota lama sistem lama (tanpa trxId, tanpa grupNota) = satu baris satu nota; kembalian lama (kembalianUangDiterima/kembalianNominal) terbaca', (function () { terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'sl1', tanggal: '2026-09-19', jam: '13:00', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 2, totalKg: 1.64, hargaTotal: 27000, hppTotalSaatJual: 22000, kembalianUangDiterima: 50000, kembalianNominal: 23000 } }]); var n = notaDari({ id: 'sl1' }); var x = susunStruk(n, A0, null); terapkanKeCache([{ koleksi: 'penjualan', hapus: 'sl1' }]); return n.baris.length === 1 && x.kertas.some(function (t) { return /^Uang diterima\s+Rp50\.000$/.test(t); }) && x.kertas.some(function (t) { return /^Kembali\s+Rp23\.000$/.test(t); }) && x.kertas.some(function (t) { return /^  2 L × 13\.500\s+Rp27\.000$/.test(t); }); })());
terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));

// ================= PUTARAN 20: RINCI KARCIS (karcis-logika) · RETUR TANPA NOTA · TUKAR YATIM =================
terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
terapkanKeCache([
  { koleksi: 'penjualan', data: { id: 'k1', tanggal: '2026-09-19', jam: '09:30', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 690000, operator: 'Gama' } },
  { koleksi: 'penjualan', data: { id: 'k2', tanggal: '2026-09-19', jam: '09:45', caraBayar: 'Qris', jenis: 'kasir_darurat_nominal', hargaTotal: 40500 } },
  { koleksi: 'penjualan', data: { id: 'k3', tanggal: '2026-09-18', jam: '16:00', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 200000 } },
  { koleksi: 'penjualan', data: { id: 'r1', tanggal: '2026-09-19', jam: '08:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 0, totalKg: 0, hargaTotal: 690000, hppTotalSaatJual: 0, perluKoreksi: true } }]);
var KCd = daftarKarcis(s.sekarang);
ok('T: antrean karcis: 3 karcis + 1 perlu dirapikan, terbaru dulu (k2, k1, r1, k3), total karcis 930.500; k1 menyebut oleh Gama', KCd.nKarcis === 3 && KCd.nRapikan === 1 && KCd.daftar.map(function (k) { return k.id; }).join() === 'k2,k1,r1,k3' && KCd.total === 930500 && KCd.daftar[1].oleh === 'Gama' && KCd.daftar[2].jenisAsal === 'rapikan', JSON.stringify(KCd));
var TB = tebakanKarcis(690000); ok('T: tebakan 690.000: "Karung 50 kg Angsa × 1" tepat ada', TB.some(function (t) { return t.label === 'Karung 50 kg Angsa × 1' && t.tepat; }), JSON.stringify(TB.map(function (t) { return t.label; })));
TB = tebakanKarcis(40500); ok('T: 40.500 = Angsa 3 L tepat (urutan pertama)', TB[0].label === 'Angsa 3 L' && TB[0].tepat && TB[0].isi[0].jumlah === 3, JSON.stringify(TB));
TB = tebakanKarcis(40800); ok('T: 40.800 = Angsa 3 L · bulat +Rp300 (toleransi < 500), harga PAS 40.800 dibawa; 41.000 (selisih 500) TIDAK ditebak', TB.some(function (t) { return /Angsa 3 L · bulat \+Rp300/.test(t.label) && t.isi[0].hargaPas === 40800 && !t.tepat; }) && !tebakanKarcis(41000).some(function (t) { return /Angsa 3 L/.test(t.label); }), JSON.stringify(TB));
ok('T: tebakan kombinasi: 730.500 = Karung 50 IR64 Apex × 1 (730.000)… tidak; 703.500 = karung Angsa 690.000 + Angsa 1 L 13.500 ADA', tebakanKarcis(703500).some(function (t) { return /Karung 50 Angsa × 1 \+ Angsa 1 L|Angsa 1 L \+ Karung 50 Angsa × 1/.test(t.label) && t.isi.length === 2; }), JSON.stringify(tebakanKarcis(703500).map(function (t) { return t.label; })));
terap(ikatKarcis(s, 'k1', s.sekarang)); ok('T: karcis k1 terikat: cara Tunai, pelanggan kosong, hitung = belum ada barang', s.karcis && s.karcis.id === 'k1' && s.cara === 'Tunai' && hitungKarcis(s).teks === 'belum ada barang', JSON.stringify(s.karcis));
ok('T: mengikat karcis kedua DITOLAK; parkir DITOLAK; catat nota biasa DITOLAK menyebut SIMPAN RINCIAN', /sedang merinci karcis/.test(ikatKarcis(s, 'k2', s.sekarang).kabar) && /merinci karcis/.test(parkir(s).kabar) && /SIMPAN RINCIAN/.test(alasanTolak(s)));
ok('T: keranjang kosong → simpan rincian DITOLAK', /Tambahkan barangnya dulu/.test(susunRinciDokumen(s, W).tolak));
terap(pakaiTebakan(s, tebakanKarcis(690000).find(function (t) { return t.label === 'Karung 50 kg Angsa × 1'; })));
ok('T: tebakan mengisi keranjang: 1 baris karung Angsa 50 kg 690.000 → PAS', s.keranjang.length === 1 && s.keranjang[0].trx.hargaTotal === 690000 && hitungKarcis(s).pas, JSON.stringify(hitungKarcis(s)));
ok('JI-12: kolom layar pakaiGrosir tidak ikut dokumen rincian karcis (satu daftar dengan nota)', !susunRinciDokumen(Object.assign({}, s, { keranjang: s.keranjang.map(function (b) { return Object.assign({}, b, { trx: Object.assign({}, b.trx, { pakaiGrosir: true }) }); }) }), W).dokumen.some(function (d) { return d.koleksi === 'penjualan' && 'pakaiGrosir' in d.data; }));
var RR = susunRinciDokumen(s, W); var brs = RR.dokumen.filter(function (d) { return d.koleksi === 'penjualan' && d.data.asalDarurat; }); var asli = RR.dokumen[RR.dokumen.length - 1].data;
ok('tinjauan no. 9: buka kredit SEKALI tidak menyeberang — SIMPAN RINCIAN, mengikat karcis, dan Pembeli lain dengan keranjang kosong melepasnya',
  RR.patch && RR.patch.kreditDibuka === false && ikatKarcis(Object.assign({}, s, { karcis: null, tukar: null, kreditDibuka: true }), 'k2', s.sekarang).kreditDibuka === false
  && pembeliLain(Object.assign({}, s, { keranjang: [], kreditDibuka: true })).kreditDibuka === false, JSON.stringify([RR.patch && RR.patch.kreditDibuka]));
ok('T: dokumen = simpanRinciTrx: baris karung {tanggal 19 Sep, jam 09:30 DARI KARCIS, caraBayar Tunai, grupNota, asalDarurat, rinciDari k1, koreksiDari k1, alasanKoreksi "Rincian dari kasir darurat #…k1", dirinciPada, operator Gama, hppTotalSaatJual > 0}; asli ditandai dikoreksiOleh = id baris pertama & alasan "Dirinci jadi 1 barang"; tanpa sisa', brs.length === 1 && brs[0].data.tanggal === '2026-09-19' && brs[0].data.jam === '09:30' && brs[0].data.caraBayar === 'Tunai' && brs[0].data.grupNota === RR.rinci.grupNota && brs[0].data.rinciDari === 'k1' && brs[0].data.koreksiDari === 'k1' && /Rincian dari kasir darurat #/.test(brs[0].data.alasanKoreksi) && brs[0].data.dirinciPada && brs[0].data.operator === 'Gama' && brs[0].data.hppTotalSaatJual > 0 && asli.id === 'k1' && asli.dikoreksiOleh === brs[0].data.id && /Dirinci jadi 1 barang/.test(asli.alasanKoreksi) && !/sisa/.test(asli.alasanKoreksi) && brs[0].data.jenis === 'karung', JSON.stringify(RR.dokumen));
var kgSebelumK = hitungStokKarungPerMerk()['Angsa'].sisaKg; terapkanKeCache(RR.dokumen); terap(RR.patch);
ok('T: sesudah simpan: k1 keluar dari antrean (2 karcis), keranjang kosong, notaTerakhir.rinci menunjuk grup, stok buku Angsa turun 50 kg (rak sudah menahannya sejak di keranjang)', daftarKarcis(s.sekarang).nKarcis === 2 && !s.keranjang.length && !s.karcis && s.notaTerakhir.rinci.asliId === 'k1' && Math.abs(hitungStokKarungPerMerk()['Angsa'].sisaKg - (kgSebelumK - 50)) < 0.01, JSON.stringify([kgSebelumK, hitungStokKarungPerMerk()['Angsa'].sisaKg]));
// sisa belum terurai → karcis baru
terap(ikatKarcis(s, 'k3', s.sekarang)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '10' }); terap(masukkan(s));
var HK = hitungKarcis(s); ok('T: k3 200.000 − Angsa 10 L 135.000 = sisa 65.000 belum terurai — boleh disimpan (bukan ditolak)', HK.sisa === 65000 && !HK.lebih && /boleh disimpan/.test(HK.teks), JSON.stringify(HK));
RR = susunRinciDokumen(s, W); var sisaDoc = RR.dokumen.find(function (d) { return d.koleksi === 'penjualan' && d.data.jenis === 'kasir_darurat_nominal' && d.data.asalDarurat; }); asli = RR.dokumen[RR.dokumen.length - 1].data;
ok('T: sisa 65.000 jadi karcis baru {asalDarurat, rinciDari k3, grupNota sama, alasan "Sisa belum diurai"}; kantong literan id+1 ikut; asli menyebut "+ sisa Rp65.000"', !RR.tolak && sisaDoc && sisaDoc.data.hargaTotal === 65000 && sisaDoc.data.rinciDari === 'k3' && sisaDoc.data.grupNota === RR.rinci.grupNota && /Sisa belum diurai/.test(sisaDoc.data.alasanKoreksi) && RR.dokumen.some(function (d) { return d.koleksi === 'stokBahanLiteran' && d.data.tipe === 'pakai'; }) && /sisa Rp65\.000 belum diurai/.test(asli.alasanKoreksi), JSON.stringify(RR.dokumen));
ok('T: jam baris rincian & karcis SISA = jam karcis asli 16:00 (bukan jam merinci ' + W.jam + '); jam merinci ada di dirinciPada', W.jam !== '16:00' && sisaDoc && sisaDoc.data.jam === '16:00' && RR.dokumen.filter(function (d) { return d.koleksi === 'penjualan' && d.data.rinciDari === 'k3'; }).every(function (d) { return d.data.jam === '16:00' && typeof d.data.dirinciPada === 'string' && !isNaN(new Date(d.data.dirinciPada).getTime()); }), JSON.stringify(RR.dokumen.map(function (d) { return d.data.jam; })));
terapkanKeCache(RR.dokumen); terap(RR.patch); KCd = daftarKarcis(s.sekarang);
ok('T: antrean: k2 + sisa k3 (65.000, teks "Sisa karcis") + r1; riwayat rinci hari ini 2 grup utuh', KCd.nKarcis === 2 && KCd.daftar.some(function (k) { return k.nominal === 65000 && /Sisa karcis/.test(k.teks) && k.sisaDari === 'k3'; }) && riwayatRinci('2026-09-19').length === 2 && riwayatRinci('2026-09-19').every(function (r) { return r.utuh; }), JSON.stringify(KCd.daftar));
// kelebihan · potongan · bon tanpa nama
terap(ikatKarcis(s, 'k2', s.sekarang)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '4' }); terap(masukkan(s));
ok('T: barang 54.000 > karcis 40.500 → KELEBIHAN 13.500 DITOLAK menyebut nominal', /KELEBIHAN Rp13\.500 dari nominal Rp40\.500/.test(susunRinciDokumen(s, W).tolak), susunRinciDokumen(s, W).tolak);
terap({ keranjang: [] }); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '3' }); terap(masukkan(s)); terap({ potongan: 500 }); ok('T: potongan nota saat merinci DITOLAK', /Potongan nota tidak dipakai/.test(susunRinciDokumen(s, W).tolak)); terap({ potongan: 0 });
terap(pilihCara(s, 'Kredit')); ok('T: bon tanpa nama DITOLAK', /nama pembeli/.test(susunRinciDokumen(s, W).tolak)); terap(pilihCara(s, 'QRIS'));
// hanya perbaiki cara bayar / nama
terap({ pelanggan: 'Bu Suti' }); var PB = susunPerbaikanKarcis(s, W);
ok('T: perbaikan: pengganti {caraBayar QRIS, namaPelanggan Bu Suti, koreksiDari k2, jenis tetap karcis, TANPA dikoreksiOleh} + asli k2 ditandai; barang keranjang tidak ditulis', !PB.tolak && PB.dokumen.length === 2 && PB.dokumen[0].data.namaPelanggan === 'Bu Suti' && PB.dokumen[0].data.caraBayar === 'QRIS' && PB.dokumen[0].data.koreksiDari === 'k2' && PB.dokumen[0].data.jenis === 'kasir_darurat_nominal' && !('dikoreksiOleh' in PB.dokumen[0].data) && PB.dokumen[1].data.id === 'k2' && PB.dokumen[1].data.dikoreksiOleh === PB.dokumen[0].data.id, JSON.stringify(PB));
terap({ pelanggan: '' }); ok('T: perbaikan tanpa perubahan DITOLAK', /Tidak ada yang berubah/.test(susunPerbaikanKarcis(s, W).tolak));
terapkanKeCache(PB.dokumen); terap(PB.patch); KCd = daftarKarcis(s.sekarang);
ok('T: sesudah perbaikan: tetap 2 karcis, pengganti k2 bernama Bu Suti menggantikan; karcis dilepas dari keranjang, barang keranjang tetap', KCd.nKarcis === 2 && KCd.daftar.some(function (k) { return k.nama === 'Bu Suti' && k.nominal === 40500; }) && !KCd.daftar.some(function (k) { return k.id === 'k2'; }) && !s.karcis && s.keranjang.length === 1, JSON.stringify(KCd.daftar));
terap({ keranjang: [] });
// rapikan (perluKoreksi): uang tetap, harus pas
terap(ikatKarcis(s, 'r1', s.sekarang)); terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '0,5' }); terap(masukkan(s));
ok('T: rapikan bersisa (345.000 dari 690.000) DITOLAK — harus menutup persis', /menutup Rp690\.000 persis/.test(susunRinciDokumen(s, W).tolak), susunRinciDokumen(s, W).tolak);
terap({ keranjang: [] }); terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '1' }); terap(masukkan(s)); RR = susunRinciDokumen(s, W); var br = RR.dokumen[0].data;
ok('T: rapikan PAS: baris karung {jumlahKarung 1, hpp > 0, koreksiDari r1, alasan "Dirapikan dari kasir", TANPA asalDarurat/rinciDari, tanpa perluKoreksi}; asli r1 ditandai "Dirapikan jadi 1 barang"', !RR.tolak && br.jumlahKarung === 1 && br.hppTotalSaatJual > 0 && br.koreksiDari === 'r1' && /Dirapikan dari kasir/.test(br.alasanKoreksi) && !br.asalDarurat && !br.rinciDari && !br.perluKoreksi && RR.dokumen[RR.dokumen.length - 1].data.id === 'r1' && /Dirapikan jadi 1 barang/.test(RR.dokumen[RR.dokumen.length - 1].data.alasanKoreksi), JSON.stringify(RR.dokumen));
terapkanKeCache(RR.dokumen); terap(RR.patch); ok('T: antrean rapikan kosong', daftarKarcis(s.sekarang).nRapikan === 0);
// tarik balik
var RU = susunUrungRinci(RR.rinci, W);
ok('T: tarik balik rapikan: 1 baris dibatalkan (alasan "Rincian diurungkan"), asli r1 pulih TANPA dikoreksiOleh & alasanKoreksi', !RU.tolak && RU.jumlah === 1 && RU.dokumen[0].data.dibatalkan === true && /Rincian diurungkan/.test(RU.dokumen[0].data.alasanKoreksi) && RU.dokumen[1].data.id === 'r1' && !('dikoreksiOleh' in RU.dokumen[1].data) && !('alasanKoreksi' in RU.dokumen[1].data) && RU.dokumen[1].data.perluKoreksi === true, JSON.stringify(RU));
terapkanKeCache(RU.dokumen); ok('T: r1 kembali ke antrean rapikan', daftarKarcis(s.sekarang).nRapikan === 1);
var grupK3 = riwayatRinci('2026-09-19').find(function (r) { return r.asliId === 'k3'; }); var barisK3 = ambilPenjualanSemua().find(function (x) { return x.grupNota === grupK3.grupNota && x.jenis === 'literan'; });
terapkanKeCache([{ koleksi: 'penjualan', data: Object.assign({}, barisK3, { dikoreksiOleh: 'zzz' }) }]);
ok('T: grup yang sebagian sudah dikoreksi TIDAK bisa ditarik balik (menyebut catatannya); riwayat menandai tidak utuh', /sudah dikoreksi\/dirinci lagi/.test(susunUrungRinci({ grupNota: grupK3.grupNota, asliId: 'k3' }, W).tolak) && riwayatRinci('2026-09-19').find(function (r) { return r.asliId === 'k3'; }).utuh === false, susunUrungRinci({ grupNota: grupK3.grupNota, asliId: 'k3' }, W).tolak);
terapkanKeCache([{ koleksi: 'penjualan', data: barisK3 }]);
// ---- JI-6 (sisa bug 4 Des 2026) · harga PAS karcis = bendera baris (hargaPas): bertahan saat baris dibangun ulang (nama pembeli dibetulkan), gugur saat jumlah
// diubah, tidak ikut dokumen. Dulu hargaTotal cuma ditimpa sekali → dibangun ulang jadi 13.667 × 1,5 = 20.501 dan SIMPAN RINCIAN menolak "KELEBIHAN Rp1"
terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'k6', tanggal: '2026-09-19', jam: '11:00', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 20500, namaPelanggan: 'Bu Contoh' } }]);
terap(ikatKarcis(s, 'k6', s.sekarang));
var TB6 = tebakanKarcis(20500).find(function (t) { return t.label === 'Angsa 1,5 L · bulat +Rp250'; });
if (TB6) terap(pakaiTebakan(s, TB6)); var b6 = (s.keranjang[0] || {}).trx || {};
ok('JI-6: tebakan "Angsa 1,5 L · bulat +Rp250" → baris 20.500 PAS (harga satuan 13.667, harga pas dipegang baris)', !!TB6 && s.keranjang.length === 1 && b6.hargaTotal === 20500 && b6.hargaSatuan === 13667 && b6.hargaPas === 20500 && hitungKarcis(s).pas,
  JSON.stringify([!!TB6, b6.hargaTotal, b6.hargaSatuan, b6.hargaPas, s.kabar]));
var G6 = gantiPelanggan(s, 'Bu Contoh Rahayu'); terap(G6); b6 = (s.keranjang[0] || {}).trx || {}; var RR6 = susunRinciDokumen(s, W);
var pj6 = (RR6.dokumen || []).filter(function (d) { return d.koleksi === 'penjualan' && d.data.rinciDari === 'k6' && d.data.jenis === 'literan'; });
ok('JI-6: nama pembeli dibetulkan (baris dibangun ulang) → tetap 20.500 PAS tanpa kabar harga berubah; SIMPAN RINCIAN lolos, dokumen menulis 20.500 tanpa kolom hargaPas',
  b6.hargaTotal === 20500 && hitungKarcis(s).pas && !G6.kabar && !RR6.tolak && pj6.length === 1 && pj6[0].data.hargaTotal === 20500 && !('hargaPas' in pj6[0].data),
  JSON.stringify([b6.hargaTotal, G6.kabar, RR6.tolak, pj6.map(function (d) { return [d.data.hargaTotal, 'hargaPas' in d.data]; })]));
terap(ubahJumlahBaris(s, s.keranjang[0].id, 0.5)); b6 = (s.keranjang[0] || {}).trx || {};
ok('JI-6: jumlah diubah ke 2 L → harga pas gugur: 2 × 13.667 = 27.334 (nego tetap), bendera dibuang', b6.jumlah === 2 && b6.hargaTotal === 27334 && b6.nego === true && !('hargaPas' in b6), JSON.stringify(b6));
terap(lepasKarcis(s)); terap({ keranjang: [] }); terapkanKeCache([{ koleksi: 'penjualan', hapus: 'k6' }]);
// ---- jual-inti-T1 (sisa bug 4 Des 2026) · calon KEMASAN tebakan = chip rak: entri katalog kemasan tanpa buku kemasan (di kotak ini 'Angsa 25' Rp340.000 =
// harga karung utuh) tidak ditebak lagi — dulu "Angsa 25 kg × 1" sebagai kemasan selalu buntu "Angsa|25 tidak ada di rak" dan menggeser tebakan yang benar
var isiT = function (T) { var out = []; T.forEach(function (t) { (t.pilihan || [t]).forEach(function (p) { p.isi.forEach(function (x) { out.push(x); }); }); }); return out; };
var sT1 = function () { return Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }); };
var TB8 = tebakanKarcis(340000); var tk8 = TB8.filter(function (t) { return !t.seharga && t.isi.length === 1 && t.isi[0].jalur === 'karung'; });
var pk8 = tk8.length ? pakaiTebakan(sT1(), tk8[0]) : {};
ok('jual-inti-T1: 340.000 → TIDAK ada tebakan kemasan "Angsa|25" (katalog kemasan tanpa buku kemasan), juga di kombinasi; "Karung 25 kg Angsa × 1" jadi tebakan pertama dan bisa dipakai',
  !isiT(TB8).some(function (x) { return x.jalur === 'kemasan' && x.kunci === 'Angsa|25'; }) && TB8.length >= 1 && TB8[0].label === 'Karung 25 kg Angsa × 1' && tk8.length === 1 && !!pk8.keranjang && pk8.keranjang.length === 1 && !pk8.kabarAwas,
  JSON.stringify([TB8.map(function (t) { return t.label; }), pk8.kabar]));
var TB9 = tebakanKarcis(144000);
ok('jual-inti-T1: kemasan yang punya buku stok & harga tetap ditebak: 144.000 = Kembang 5 kg × 2 (berkunci buku Kembang|5)', TB9.some(function (t) { return t.label === 'Kembang 5 kg × 2' && t.isi[0].kunci === 'Kembang|5' && t.isi[0].jumlah === 2; }),
  JSON.stringify(TB9.map(function (t) { return t.label; })));
var nT1 = 0, buntuT1 = [];
[72000, 144000, 340000, 412000, 680000, 690000, 762000].forEach(function (n) { tebakanKarcis(n).forEach(function (t) { (t.pilihan || [t]).forEach(function (p) { nT1++; var r = pakaiTebakan(sT1(), p);
  if (/tidak ada di rak/.test(r.kabar || '')) buntuT1.push(n + ': ' + p.label + ' → ' + r.kabar); }); }); });
ok('jual-inti-T1: semua tebakan (karung, kemasan, literan, kombinasi) untuk 7 nominal bisa dipakai — tidak ada yang buntu "tidak ada di rak"', nT1 >= 7 && buntuT1.length === 0, JSON.stringify([nT1, buntuT1]));
// ---- RETUR TANPA NOTA (ketik tangan)
mulaiNota(); terap(Object.assign(returAwal(), { lembar: 'returTanpa' }));
var DB = daftarBarangRetur();
ok('T: barang retur tanpa nota: karung per merek & berat (Angsa 50 · Angsa 25 · IR64 Apex 50) dengan terjual & diretur; kemasan Kembang 5 kg', DB.karung.map(function (x) { return x.kunci; }).join() === 'Angsa|50,Angsa|25,IR64 Apex|50' && DB.kemasan.some(function (x) { return x.kunci === 'Kembang|5' && x.terjual >= 3; }) && DB.karung.find(function (x) { return x.kunci === 'Angsa|50'; }).terjual >= 2, JSON.stringify(DB));
ok('T: tanpa barang DITOLAK; tanpa jumlah DITOLAK; karung 0,3 DITOLAK; kemasan 1,5 DITOLAK', /Pilih barang/.test(susunReturTanpaNota(s, W).tolak) && (terap({ rtBarang: 'Angsa|50' }), /berapa karung/.test(susunReturTanpaNota(s, W).tolak)) && (terap({ ketik: '0,3' }), /utuh atau setengah/.test(susunReturTanpaNota(s, W).tolak)) && (terap({ rtJenis: 'kemasan', rtBarang: 'Kembang|5', ketik: '1,5' }), /UNIT utuh/.test(susunReturTanpaNota(s, W).tolak)));
terap({ rtJenis: 'karung', rtBarang: 'Angsa|50', ketik: '1' }); ok('T: tanpa alasan DITOLAK; tanpa kondisi DITOLAK', /alasan retur/.test(susunReturTanpaNota(s, W).tolak) && (terap({ rtAlasan: 'salah beli' }), /BOLEH DIJUAL LAGI/.test(susunReturTanpaNota(s, W).tolak)));
terap({ rtKondisi: 'utuh' }); ok('T: refund tanpa nominal DITOLAK — tanpa nota tidak ada yang menghitungkannya', /Isi nominal uang yang dikembalikan/.test(susunReturTanpaNota(s, W).tolak));
terap({ rtNominal: '650.000' }); var RTN = susunReturTanpaNota(s, W); var rtd = RTN.dokumen && RTN.dokumen[0].data;
ok('T: dokumen retur tanpa nota = cabang lama: {jenisAsal karung, merkSumber Angsa, jumlahKarung 1, beratKarungAcuan 50, totalKg 50, kondisi utuh, penyelesaian refund, catatan, nominalRefund 650.000, tanpaNota true, TANPA notaAsalId}; kabar menyebut uang keluar', !RTN.tolak && rtd.jenisAsal === 'karung' && rtd.merkSumber === 'Angsa' && rtd.jumlahKarung === 1 && rtd.beratKarungAcuan === 50 && rtd.totalKg === 50 && rtd.kondisi === 'utuh' && rtd.penyelesaian === 'refund' && rtd.nominalRefund === 650000 && rtd.tanpaNota === true && !('notaAsalId' in rtd) && RTN.dokumen.length === 1 && /uang keluar Rp650\.000/.test(RTN.patch.kabar), JSON.stringify(RTN));
terap({ ketik: '5' }); RTN = susunReturTanpaNota(s, W); ok('T: 5 karung melebihi yang pernah terjual − diretur → perluYakin (ketukan kedua), menyebut angkanya', RTN.perluYakin && /cuma pernah terjual/.test(RTN.tolak) && /mungkin salah ketik/.test(RTN.tolak), RTN.tolak);
terap({ rtYakin: true }); ok('T: dengan ketukan kedua → tercatat', !susunReturTanpaNota(s, W).tolak);
terap({ ketik: '1', rtYakin: false, rtPenyelesaian: 'tukar', rtNominal: '' }); ok('T: tukar tanpa harga barang yang kembali DITOLAK', /Isi harga yang dulu dibayar pembeli/.test(susunReturTanpaNota(s, W).tolak));
// 3 Jan 2027: tukar tanpa nota DIIKAT ke keranjang seperti tukar bernota — tidak ada dokumen sebelum penggantinya dicatat, arah uang dihitung aplikasi
terap({ rtNominal: '700.000', rtKondisi: 'tidak_utuh' }); RTN = susunReturTanpaNota(s, W); rtd = (RTN.ikat || { returDraf: {} }).returDraf;
ok('T: tukar tanpa nota = IKATAN keranjang, TANPA dokumen: kredit 700.000, draf {tukar, kreditBarangGabung, nominalRefund 700.000, selisihHargaTukar 0, tanpaNota, tanpa notaAsalId}; kabar menyuruh memilih pengganti', !RTN.dokumen && RTN.ikat.kredit === 700000 && rtd.penyelesaian === 'tukar' && rtd.tukarModel === 'kreditBarangGabung' && rtd.nominalRefund === 700000 && rtd.selisihHargaTukar === 0 && rtd.tanpaNota === true && !('notaAsalId' in rtd) && /PENGGANTINYA/.test(RTN.patch.kabar) && RTN.patch.jalur === 'sering', JSON.stringify(RTN));
terap(Object.assign({}, RTN.patch, ikatTukar(s, RTN.ikat))); terap(ketukChip(s, chip('karung', 'IR64 Apex', 50))); terap({ ketik: '1' }); terap(masukkan(s)); var tgT = hitungTagihan(s); terap(uangPas(s));
ok('T: pengganti lebih mahal → aplikasi menghitung pembeli menambah = harga pengganti − 700.000', tgT.subtotal > 700000 && tgT.total >= tgT.subtotal - 700000 && tgT.total < tgT.subtotal - 700000 + 500 && tgT.dikembalikanToko === 0 && alasanTolak(s) === '', JSON.stringify([tgT, alasanTolak(s)]));
var NTt = susunNotaDokumen(s, W); var dTt = NTt.dokumen || []; var rTt = (dTt.find(function (x) { return x.koleksi === 'retur'; }) || { data: {} }).data; var pTt = dTt.filter(function (x) { return x.koleksi === 'penjualan'; });
ok('T: nota + retur + karantina lahir dalam SATU kiriman; penggantinya dijual PENUH & bertaut ke returnya', pTt.length === 1 && pTt[0].data.hargaTotal >= tgT.subtotal - 1 && !pTt[0].data.penggantiRetur && String(pTt[0].data.tukarReturId) === String(rTt.id) && rTt.tanpaNota === true && rTt.hitunganTukarSistem.dibayarPembeli === tgT.total && dTt.some(function (x) { return x.koleksi === 'karantina' && x.data.id === rTt.id; }), JSON.stringify(dTt));
terap({ tukar: Object.assign({}, s.tukar, { kredit: 900000 }) }); tgT = hitungTagihan(s); ok('T: harga barang yang kembali lebih tinggi → toko mengembalikan selisihnya (tanpa tanda minus)', tgT.dikembalikanToko > 0 && tgT.dikembalikanToko % 500 === 0 && tgT.dikembalikanToko <= 900000 - tgT.subtotal, JSON.stringify(tgT));
terap(batalTukar(s)); mulaiNota(); terap(returAwal());
// ---- TUKAR YATIM: catat penggantinya (susulan) & pengganti sudah tercatat
terapkanKeCache([{ koleksi: 'retur', data: { id: 'ry1', tanggal: '2026-09-18', jam: '15:00', jenisAsal: 'karung', merkSumber: 'Angsa', jumlahKarung: 1, beratKarungAcuan: 50, totalKg: 50, kondisi: 'utuh', penyelesaian: 'tukar', nominalRefund: 690000, selisihHargaTukar: 0, tukarModel: 'kreditBarangGabung', notaAsalId: 's2', catatan: 'salah beli',
  hitunganTukarSistem: { pengganti: 730000, kredit: 690000, bersih: 40000, pembulatan: 0, caraBayar: 'Tunai', dibayarPembeli: 40000, dikembalikanToko: 0 } } }]);
var Y = returYatim(); ok('T: 1 tukar yatim ry1: target 730.000, tercatat 0, kurang 730.000, teks "tidak tercatat lagi"', Y.length === 1 && Y[0].id === 'ry1' && Y[0].target === 730000 && Y[0].tercatat === 0 && Y[0].kurang === 730000 && /tidak tercatat lagi/.test(Y[0].teks), JSON.stringify(Y));
mulaiNota(); var IS = ikatSusulan('ry1'); terap(ikatTukar(s, IS.ikat));
ok('T: ikatan susulan: kredit 0, susulanReturId ry1, model gabung; kabar menyebut catat HANYA yang belum Rp730.000 & dibayar Tunai', s.tukar && s.tukar.kredit === 0 && s.tukar.susulanReturId === 'ry1' && s.tukar.model === 'kreditBarangGabung' && /HANYA yang belum: Rp730\.000/.test(IS.kabar) && /dibayar Tunai/.test(IS.kabar), IS.kabar);
terap(ketukChip(s, chip('karung', 'IR64 Apex', 50))); terap({ ketik: '1' }); terap(masukkan(s)); t = hitungTagihan(s);
ok('T: susulan gabung: pembulatan atas selisih yang dulu diterima (730.000 − 690.000 = 40.000 → 0), kredit 0 → total 730.000', t.kredit === 0 && t.bulat === 0 && t.total === 730000, JSON.stringify(t));
ok('KDM-1 susulan yang sah: tombol "nilainya memang berubah" TIDAK tampil', !perluYakinLebih(s)); terap(pilihCara(s, 'Kredit')); ok('T: susulan BON DITOLAK', /Susulan tukar tidak bisa BON/.test(alasanTolak(s)), alasanTolak(s)); terap(pilihCara(s, 'Tunai')); terap(uangPas(s)); ok('T: sah dicatat', alasanTolak(s) === '', alasanTolak(s));
var SN = simpanNota(s, W); var rowsS = SN.dokumen.filter(function (d) { return d.koleksi === 'penjualan'; });
ok('T: nota susulan: tiap baris membawa tukarReturId ry1; TIDAK ada dokumen retur baru; ringkas menyebut SUSULAN; notaTerakhir.retur null', rowsS.length === 1 && rowsS[0].data.tukarReturId === 'ry1' && !SN.dokumen.some(function (d) { return d.koleksi === 'retur'; }) && /SUSULAN tukar/.test(SN.ringkas) && SN.nota.retur === null, JSON.stringify(SN.dokumen));
terapkanKeCache(SN.dokumen); terap(SN.patch); ok('T: sesudah dicatat: ry1 tidak yatim lagi', returYatim().length === 0);
terapkanKeCache([{ koleksi: 'retur', data: { id: 'ry2', tanggal: '2026-09-19', jam: '09:00', jenisAsal: 'karung', merkSumber: 'Angsa', jumlahKarung: 1, beratKarungAcuan: 50, totalKg: 50, kondisi: 'utuh', penyelesaian: 'tukar', nominalRefund: 690000, selisihHargaTukar: 0, tukarModel: 'kreditBarangGabung', notaAsalId: 's2', catatan: 'x', hitunganTukarSistem: { pengganti: 72000, kredit: 690000, bersih: -618000, pembulatan: 0, caraBayar: 'Tunai' } } }]);
mulaiNota(); terap(ikatTukar(s, ikatSusulan('ry2').ikat)); terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '1' }); terap(masukkan(s)); terap(uangPas(s));
ok('T + KDM-1: keranjang 690.000 MELEBIHI yang belum tercatat (72.000) → DITOLAK; tombol "nilainya memang berubah" TAMPIL, diketuk = sah, tombolnya hilang', /MELEBIHI yang belum tercatat/.test(alasanTolak(s)) && perluYakinLebih(s) && (terap(yakinLebihSusulan(s)), alasanTolak(s) === '' && !perluYakinLebih(s)), alasanTolak(s));
ok('T: susulan untuk retur yang tidak yatim DITOLAK', /sudah punya pengganti tercatat/.test(ikatSusulan('ry1').tolak));
terapkanKeCache([{ koleksi: 'retur', data: { id: 'ry3', tanggal: '2026-09-18', jam: '09:00', jenisAsal: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, kondisi: 'utuh', penyelesaian: 'tukar', nominalRefund: 72000, selisihHargaTukar: 0, tukarModel: 'kreditBarang', notaAsalId: 's3', catatan: 'x' } }]);
var CP = calonPengganti('ry3', s.sekarang);
ok('T: calon pengganti ry3 (18 Sep 09:00, model lama): penjualan sejak 18 Sep, bukan pengganti-retur, tidak tertaut retur lain, terdekat jamnya dulu (s5 09:30 sebelum s3 10:00); nota batal s4 tidak ikut', CP.length >= 2 && CP[0].id === 's5' && CP.some(function (c) { return c.id === 's3'; }) && !CP.some(function (c) { return c.id === 's4'; }), JSON.stringify(CP.map(function (c) { return c.id + ' ' + c.tanggal + ' ' + c.jam; })));
ok('T: menandai penjualan yang bukan calon DITOLAK', /tidak ada di daftar calon/.test(susunPenggantiTercatat('ry3', 'tidak-ada', W).tolak));
var PT = susunPenggantiTercatat('ry3', 's3', W); ok('T: pengganti sudah tercatat: dokumen retur ry3 ditulis ulang dengan penggantiDikonfirmasi {penjualanId s3, pada}; penjualan tidak disentuh', !PT.tolak && PT.dokumen.length === 1 && PT.dokumen[0].koleksi === 'retur' && PT.dokumen[0].data.penggantiDikonfirmasi.penjualanId === 's3' && PT.dokumen[0].data.penggantiDikonfirmasi.pada, JSON.stringify(PT));
terapkanKeCache(PT.dokumen); ok('T: sesudah ditandai: ry3 keluar dari daftar yatim (ry2 masih)', returYatim().length === 1 && returYatim()[0].id === 'ry2', JSON.stringify(returYatim()));

// ================= PUTARAN 21 (owner 23 Sep): belanja terakhir orang bernama · ulangi · saran benang (ojek) · takar dari karung yang dipilih di deretan =================
terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00'), pelanggan: 'Bu Suti' }));
var PB = pembelianTerakhir(s, 3);
ok('U: belanja terakhir Bu Suti: nota-nota MILIKNYA saja, terbaru dulu, tiap nota = Σ barisnya, teks barisnya & berapa hari lalu; tanpa nama → kosong', PB.length >= 2 && PB.every(function (x) { return x.baris.every(function (p) { return kunciPelanggan(p.namaPelanggan) === 'bu suti'; }) && x.total === x.baris.reduce(function (a, p) { return a + (p.hargaTotal || 0); }, 0) && x.teks.length > 0 && x.hariLalu >= 0; })
  && (PB[0].tanggal + PB[0].jam) >= (PB[1].tanggal + PB[1].jam) && PB.some(function (x) { return x.grup === 'g3'; }) && pembelianTerakhir(Object.assign({}, s, { pelanggan: '' }), 3).length === 0, JSON.stringify(PB.map(function (x) { return [x.grup, x.tanggal, x.jam, x.total, x.teks]; })));
var nSblm = s.keranjang.length; var UL = ulangiPembelian(s, susunRak(s), 'g3');
ok('U: ulangi nota g3 (Kembang 5 kg × 1): satu baris kemasan masuk keranjang dengan HARGA HARI INI (chip), kabarnya menyebutnya; nota yang tidak ada ditolak', !!UL.keranjang && UL.keranjang.length === nSblm + 1 && UL.keranjang[UL.keranjang.length - 1].trx.jenis === 'kemasan' && UL.keranjang[UL.keranjang.length - 1].trx.jumlahUnit === 1 && UL.keranjang[UL.keranjang.length - 1].trx.hargaSatuan === chip('kemasan', chip('kemasan', 'Kembang|5') ? 'Kembang|5' : susunRak(s).kemasan[0].kunci).harga && /harga hari ini/.test(UL.kabar) && /tidak ketemu/.test(ulangiPembelian(s, susunRak(s), 'g-tidak-ada').kabar), JSON.stringify([UL.kabar, UL.keranjang && UL.keranjang.slice(-1)[0].trx]));
// ---- PUTARAN 25: nota yang DITULIS sistem baru (susunNotaDokumen: trxId di tiap baris, tanpa grupNota) = SATU nota di "Hari ini" & belanja terakhir; dokumennya dibuang lagi sesudahnya
var WU = { tanggal: '2026-09-19', jam: '10:20', idUnik: (function () { var n = 0; return function () { n += 10; return 1758251000000 + n + 0.25; }; })() };
mulaiNota(); terap({ pelanggan: 'Bu Suti' }); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '2' }); terap(masukkan(s)); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s));
var hU0 = hariIni(s); var NU = susunNotaDokumen(s, WU); var pjU = NU.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).map(function (x) { return x.data; });
terapkanKeCache(NU.dokumen); var hU1 = hariIni(s); var PU = pembelianTerakhir(s, 12); var XU = PU.find(function (x) { return x.grup === String(NU.trxId); }) || null;
ok('U (putaran 25): nota sistem baru 2 baris (trxId sama, tanpa grupNota) → "Hari ini" naik 2 baris tapi SATU nota', pjU.length === 2 && pjU.every(function (p) { return p.trxId === NU.trxId && !('grupNota' in p); }) && hU1.baris - hU0.baris === 2 && hU1.nota - hU0.nota === 1, JSON.stringify([hU0.nota, hU1.nota, hU0.baris, hU1.baris]));
var ULU = XU ? ulangiPembelian(Object.assign({}, s, { keranjang: [] }), susunRak(s), XU.grup) : {};
ok('U (putaran 25): belanja terakhir Bu Suti membaca nota itu UTUH (grup = trxId, 2 baris, total = Σ baris, tidak terpecah per baris); ulangi → kedua barisnya masuk keranjang', !!XU && XU.baris.length === 2 && XU.total === pjU[0].hargaTotal + pjU[1].hargaTotal
  && PU.filter(function (x) { return x.baris.some(function (p) { return p.trxId === NU.trxId; }); }).length === 1 && !!ULU.keranjang && ULU.keranjang.length === 2, JSON.stringify([PU.map(function (x) { return [x.grup, x.baris.length, x.total]; }), ULU.kabar]));
// paket QR kedua (owner 26 Nov 2026): "Ulangi belanja ini" dari lembar struk = ulangiBarisNota (nota mana pun, jalan yang sama dengan ulangiPembelian)
var ULN = XU ? ulangiBarisNota(Object.assign({}, s, { keranjang: [] }), susunRak(s), { tanggal: XU.tanggal, baris: XU.baris }) : {};
ok('U (QR kedua): ulangi dari struk = hasil yang SAMA dengan ulangi belanja terakhir (baris, harga hari ini); nota tanpa baris ditolak berkabar', !!ULN.keranjang && JSON.stringify(ULN.keranjang.map(function (b) { return [b.trx.jenis, b.trx.jumlah, b.trx.hargaTotal]; })) === JSON.stringify(ULU.keranjang.map(function (b) { return [b.trx.jenis, b.trx.jumlah, b.trx.hargaTotal]; }))
  && ulangiBarisNota(s, susunRak(s), { tanggal: '2026-09-19', baris: [] }).kabarAwas === true && !ulangiBarisNota(s, susunRak(s), null).keranjang, JSON.stringify(ULN.kabar));
terapkanKeCache(NU.dokumen.map(function (d) { return { koleksi: d.koleksi, hapus: d.data.id }; })); terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00'), pelanggan: 'Bu Suti' }));
pasok('pelangganTitip', [{ id: 'tt1', dari: 'bang ojek contoh', untuk: 'bu suti', apa: 'disuruh belanja', kali: 2, tanggal: '2026-09-18' }]);
var SB = saranBenang('Bang Ojek Contoh');
ok('U: saran benang: nama yang tercatat biasa datang UNTUK orang lain → tawaran mencatat atas nama yang punya urusan (nama dari nota: Bu Suti); yang punya urusan sendiri / nama kosong → tidak ada saran', !!SB && SB.untuk === 'Bu Suti' && SB.kali === 2 && /biasanya datang untuk Bu Suti \(disuruh belanja, 2×\)/.test(SB.teks) && saranBenang('Bu Suti') === null && saranBenang('') === null, JSON.stringify(SB));
pasok('pelangganTitip', []);
var DK = deretanKarung(); var TD = tambahTakarDari([{ merk: 'Angsa', takar: 0 }], 'IR64 Apex', 'Angsa');
ok('U: deretan karung terbuka terbaca (tiap karung: nama, lokasi, letak); tambah takar DARI karung tertentu: baris baru {merk, takar 1, dari}, ketuk lagi → 2; baris kosong senama diisi (bukan baris baru)', DK.every(function (k) { return k.merk && typeof k.lokasi === 'string' && k.letak; }) && TD.length === 2 && TD[1].merk === 'IR64 Apex' && TD[1].dari === 'Angsa' && TD[1].takar === 1 && tambahTakarDari(TD, 'IR64 Apex', 'Angsa')[1].takar === 2 && tambahTakarDari(TD, 'IR64 Apex', 'Angsa').length === 2
  && (function () { var t = tambahTakarDari([{ merk: 'Angsa', takar: 0 }], 'Angsa', 'Angsa'); return t.length === 1 && t[0].takar === 1 && t[0].dari === 'Angsa'; })(), JSON.stringify([DK.length, TD]));
var hOto = hitungTakar('Angsa', [{ merk: 'IR64 Apex', takar: 1 }], s); var hPilih = hitungTakar('Angsa', [{ merk: 'IR64 Apex', takar: 1, dari: '' }], s);
ok('U: takar tanpa "dari" memakai karung otomatis (lokasiSumber); dengan "dari" = karung yang DIPILIH owner (karung lepas ""), walau otomatisnya menunjuk karung lain', hOto.sumber[0].dari === lokasiSumber('IR64 Apex', 'Angsa') && hPilih.sumber[0].dari === '' && hPilih.sumber[0].karung.lokasi === '', JSON.stringify([hOto.sumber[0].dari, hPilih.sumber[0].dari]));

// ---- GANTI ORANG (putaran 23c, owner 24 Sep): keranjang TIDAK terbawa ke akun berikutnya (alur Keluar/masuk diuji di peramban: uji_layar_kunci.py)
terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
var sisaAwal = chip('karung', 'Angsa', 50).sisa;
terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap(tekanTuts(s, '2')); terap(masukkan(s)); terap({ pelanggan: 'Pembeli Contoh' }); terap(parkir(s));
terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap(tekanTuts(s, '1')); terap(masukkan(s));
var BD = barisBelumDisimpan(s), sisaDipegang = chip('karung', 'Angsa', 50).sisa;
ok('23c: baris belum disimpan = keranjang aktif + yang diparkir (1 + 1); kalimat tanyanya persis kalimat owner', BD.aktif === 1 && BD.parkir === 1 && BD.total === 2 && kalimatKeranjangKeluar(2) === 'Keranjang berisi 2 baris belum disimpan — simpan atau kosongkan?', JSON.stringify(BD));
var sPs = Object.assign(keadaanAwal(), { psDp: '50000' }), sRt = Object.assign(keadaanAwal(), { rtNominal: '5000' }), sStr = Object.assign(keadaanAwal(), { aturStruk: { kop: 'x' } });
ok('23d: isian Jual selain keranjang terdeteksi (pesanan yang diketik, retur, setelan struk terbuka); keadaan awal = tanpa isian; sesudah orang berikutnya = tanpa isian', adaIsianLain(sPs) && adaIsianLain(sRt) && adaIsianLain(sStr) && !adaIsianLain(keadaanAwal()) && !adaIsianLain(keadaanOrangBerikutnya(sPs)));
var sLama = s; s = keadaanOrangBerikutnya(Object.assign({}, s, { isiW: 3 }));
ok('23c: orang berikutnya — keranjang, parkir, nama pembeli kosong; kunci di luar keadaanAwal ikut dibuang; "sekarang" tetap; stok yang dipegang keranjang (3 karung) dilepas', s.keranjang.length === 0 && s.antrean.length === 0 && s.pelanggan === '' && s.isiW === undefined && s.sekarang === sLama.sekarang && barisBelumDisimpan(s).total === 0 && sisaDipegang === sisaAwal - 3 && chip('karung', 'Angsa', 50).sisa === sisaAwal, JSON.stringify([sisaAwal, sisaDipegang, chip('karung', 'Angsa', 50).sisa, s.antrean.length]));

terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));

// ================= audit 39b no. 8: STRUK NOTA BAYAR SEBAGIAN =================
// uang kurang saat bayar → semua baris Kredit + satu pelunasan saat beli. Struk dulu berbunyi "BON — belum dibayar" dan uang yang
// diterima tidak tercetak; "Sisa bon" = saldo saat struk disusun tanpa tanggal.
var W8 = { tanggal: '2026-09-19', jam: '11:40', idUnik: W.idUnik };
var saldoDeka0 = (hitungPiutang().find(function (x) { return x.kunci === 'deka'; }) || { sisa: 0 }).sisa;
terap({ keranjang: [], pelanggan: 'Deka', cara: 'Tunai', uang: 0, potongan: 0, tukar: null, pesananId: null });
terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); terap(tambahUang(s, 50000));
var N8 = susunNotaDokumen(s, W8); var pm8 = N8.dokumen.filter(function (d) { return d.koleksi === 'piutangMutasi'; });
terapkanKeCache(N8.dokumen); var n8 = notaDari({ trxId: N8.trxId }); var st8 = susunStruk(n8, A0, { kini: '2026-09-30' });
var ada8 = function (st, re) { return st.kertas.some(function (t) { return re.test(t); }); };
var angka8 = function (st, awal) { var g = st.garis.filter(function (x) { return x.kanan && x.kiri.indexOf(awal) === 0; })[0]; return g ? Number(g.kanan.replace(/[^\d]/g, '')) : null; };
var tutup8 = function (st) { var d = angka8(st, 'Dibayar saat beli'), n = angka8(st, 'Sisa nota ini'), t = angka8(st, 'TOTAL'); return d !== null && n !== null && t !== null && d + n === t; };
ok('S8: uang kurang (50.000 dari 72.000) → nota BON + SATU pelunasan saat beli yang menaut notanya (notaTrxId = trxId)', s.keranjang.length === 1 && N8.bayarSebagian === 50000 && n8 && n8.cara === 'Kredit' && pm8.length === 1 && pm8[0].data.notaTrxId === String(N8.trxId) && pm8[0].data.nominal === 50000, JSON.stringify(pm8));
ok('S8: struk nota bayar sebagian: "BON — sebagian dibayar", "Dibayar saat beli Rp50.000", "Sisa nota ini Rp22.000" — tidak lagi "BON — belum dibayar"', ada8(st8, /^BON — sebagian dibayar$/) && !ada8(st8, /^BON — belum dibayar$/) && ada8(st8, /^Dibayar saat beli\s+Rp50\.000$/) && ada8(st8, /^Sisa nota ini\s+Rp22\.000$/), st8.teks);
ok('S8: HITUNGAN MENUTUP dari yang TERCETAK: Dibayar saat beli + Sisa nota ini = TOTAL; sisa bon = saldo sebelumnya + sisa nota ini, bertanggal saat struk disusun', st8.total === 72000 && tutup8(st8) && angka8(st8, 'Dibayar saat beli') === 50000 && st8.sisaBon === saldoDeka0 + 22000 && ada8(st8, new RegExp('^  per ' + formatTanggal('2026-09-30') + '$')), JSON.stringify([st8.dibayarBeli, st8.sisaNota, st8.total, st8.sisaBon, saldoDeka0]));
ok('S8: wujud WhatsApp memuat baris yang sama', /\nDibayar saat beli   Rp50\.000\n/.test(st8.wa) && /\nSisa nota ini   Rp22\.000\n/.test(st8.wa), st8.wa);
// data LAMA (index.html & /baru/ sebelum 30 Sep): pelunasan tanpa notaTrxId. Di menit yang sama: nota BON murni Deka (2 kemasan) + pelunasan
// saat beli milik Bu Suti yang angkanya kebetulan menutup ke nota Deka — keduanya tidak boleh tertukar.
var W8b = { tanggal: '2026-09-19', jam: '11:45', idUnik: W.idUnik };
terap({ keranjang: [], pelanggan: 'Deka', cara: 'Tunai', uang: 0, potongan: 0, tukar: null, pesananId: null });
terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); terap(tambahUang(s, 30000));
var N8b = susunNotaDokumen(s, W8b); N8b.dokumen.forEach(function (d) { if (d.koleksi === 'piutangMutasi') delete d.data.notaTrxId; });
terap({ keranjang: [], pelanggan: 'Deka', cara: 'Kredit', uang: 0 }); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '2' }); terap(masukkan(s));
var N8c = susunNotaDokumen(s, W8b);
terapkanKeCache(N8b.dokumen.concat(N8c.dokumen, [{ koleksi: 'piutangMutasi', data: { id: 'pm8asing', tipe: 'bayar', namaPelanggan: 'Bu Suti', nominal: 30000, tanggal: '2026-09-19', jam: '11:45', caraBayar: 'Tunai', dicatatDi: 'sistem', catatan: 'Dibayar langsung saat beli — sisa Rp42.000 jadi piutang' } }]));
// tinjauan 30 Sep: umpan untuk tiap syarat pencocokan data lama. Tiap umpan hanya lolos kalau SATU syaratnya dicabut → calon jadi 2 → tidak
// ditebak → pemeriksaan di bawah berbunyi. Angka semuanya menutup ke TOTAL nota N8b (30.000 + sisa 42.000 = 72.000).
var umpan8 = function (id, ubah) { return { koleksi: 'piutangMutasi', data: Object.assign({ id: id, tipe: 'bayar', namaPelanggan: 'Deka', nominal: 30000, tanggal: '2026-09-19', jam: '11:45', caraBayar: 'Tunai', dicatatDi: 'sistem', catatan: 'Dibayar langsung saat beli — sisa Rp42.000 jadi piutang' }, ubah) }; };
terapkanKeCache([umpan8('pm8tgl', { tanggal: '2026-09-18' }), umpan8('pm8jam', { jam: '11:46' }), umpan8('pm8cat', { catatan: 'Bayar bon — sisa Rp42.000' }), umpan8('pm8taut', { notaTrxId: 'nota-lain' })]);
var n8b = notaDari({ trxId: N8b.trxId }), n8c = notaDari({ trxId: N8c.trxId }); var bb8 = bayarSaatBeli(n8b);
var st8b = susunStruk(n8b, A0, { kini: '2026-09-30' }), st8c = susunStruk(n8c, A0, { kini: '2026-09-30' });
ok('S8: pelunasan LAMA tanpa tautan tetap ditemukan (tanggal + jam + nama + catatan + angka yang menutup) di antara 4 umpan beda tanggal / jam / catatan / bertautan → "Dibayar saat beli Rp30.000", "Sisa nota ini Rp42.000", tercetak menutup', bb8 && bb8.lewat === 'catatan' && bb8.nominal === 30000 && bb8.id.length === 1 && String(bb8.id[0]).indexOf('pm8') !== 0 && tutup8(st8b) && ada8(st8b, /^BON — sebagian dibayar$/) && ada8(st8b, /^Dibayar saat beli\s+Rp30\.000$/) && ada8(st8b, /^Sisa nota ini\s+Rp42\.000$/), JSON.stringify(bb8) + ' · ' + st8b.teks);
ok('S8: nota BON murni Deka di menit yang sama tetap "BON — belum dibayar" (pelunasan tidak menutup ke TOTAL-nya; milik Bu Suti tidak ikut)', n8c && n8c.cara === 'Kredit' && n8c.total === 144000 && st8c.dibayarBeli === null && ada8(st8c, /^BON — belum dibayar$/) && !ada8(st8c, /^Dibayar saat beli/), st8c.teks);
ok('S8: nota TUNAI tidak pernah mencari pelunasan (bayarSaatBeli hanya untuk nota bon)', bayarSaatBeli(notaDari({ grupNota: 'g1' })) === null);

// kunci dokumen yang dihasilkan — dibandingkan python dengan kunci yang DITULIS sistem lama (KUNCI_DOK_LAMA; cadangan toko belum punya retur bernota)
var KUNCI = { retur: {}, karantina: {} };
[rd, r0, rdL, rdKg].forEach(function (d) { Object.keys(d || {}).forEach(function (k) { KUNCI.retur[k] = 1; }); });   // + uang kembali dibulatkan & kemasan dibuka (owner 19 Des 2026)
Object.keys(k0.data || {}).forEach(function (k) { KUNCI.karantina[k] = 1; });
// ---- 39b no. 4: kelebihan bayar pelanggan terlihat di Jual (daftar nama, info Kredit) & struk — dulu dijepit 0 ("Sisa bon Rp0")
(function () {
  var piu0 = cacheMentah('piutang').slice(); var sD = hitungPiutang().find(function (x) { return x.kunci === 'deka'; }).sisa;   // sisa Deka SAAT INI (skenario di atas menambah notanya)
  pasok('piutangMutasi', piu0.concat([{ id: 'm94', tanggal: '2026-09-19', jam: '11:00', namaPelanggan: 'Deka', tipe: 'bayar', nominal: sD + 30000, caraBayar: 'Tunai', dicatatDi: 'kasir' }]));
  var dk = daftarPelanggan('dek')[0]; var ik = infoPelanggan('Deka');
  ok('39b-4 Jual: Deka bayar (sisa + 30.000) → daftar nama sisaBon 0, lebih 30.000; info Kredit (mesin beku dijepit 0) diberi lebih 30.000', dk && dk.sisaBon === 0 && dk.lebih === 30000 && ik && ik.sisa === 0 && ik.lebih === 30000, JSON.stringify([dk, ik && ik.lebih]));
  var st4 = susunStruk(notaDari({ id: 's2' }), stAtur(), null);
  ok('39b-4 struk nota BON Deka: baris "Kelebihan bayar Deka … Rp30.000" menggantikan "Sisa bon Deka Rp0"; sisaBon 0, lebihBayar 30.000', st4.kertas.some(function (t) { return /^Kelebihan bayar Deka +Rp30\.000$/.test(t); }) && !st4.kertas.some(function (t) { return /^Sisa bon/.test(t); }) && st4.sisaBon === 0 && st4.lebihBayar === 30000, JSON.stringify(st4.kertas));
  // B5: nota Kredit BARU (12:00) sesudah kelebihan bayar (11:00) → dipadamkan kelebihan itu lebih dulu; nota lama s2 (09:00) tetap "belum dibayar"
  var pj0 = cacheMentah('penjualan').slice(); var s2r = pj0.find(function (x) { return x.id === 's2'; });
  pasok('penjualan', pj0.concat([Object.assign({}, s2r, { id: 's94', grupNota: 'g94', jam: '12:00', totalKg: 1, jumlahKarung: 1, hargaTotal: 20000, hppTotalSaatJual: 15000 })]));
  var st5 = susunStruk(notaDari({ grupNota: 'g94' }), stAtur(), null); var k5 = st5.kertas.map(function (t) { return t.replace(/ +/g, ' '); });
  ok('39b-4 B5 nota Kredit 20.000 sesudah kelebihan bayar 30.000: "BON — dibayar dari kelebihan bayar", "Dari kelebihan bayar Rp20.000", "Sisa nota ini Rp0" (TOTAL menutup), saldo "Kelebihan bayar Deka Rp10.000"', k5.indexOf('BON — dibayar dari kelebihan bayar') >= 0 && /Dari kelebihan bayar\s+Rp20\.000/.test(k5.join('\n')) && k5.indexOf('Sisa nota ini Rp0') >= 0 && k5.indexOf('Kelebihan bayar Deka Rp10.000') >= 0 && st5.lebihBayar === 10000 && st5.sisaNota === 0, JSON.stringify(k5));
  var st6 = susunStruk(notaDari({ id: 's2' }), stAtur(), null);
  ok('39b-4 B5 cetak ulang nota LAMA s2 (ditulis sebelum kelebihan bayar) tetap "BON — belum dibayar" tanpa baris "Dari kelebihan bayar"', st6.kertas.some(function (t) { return t === 'BON — belum dibayar'; }) && !st6.kertas.some(function (t) { return /^Dari (kelebihan|sisa)/.test(t); }), JSON.stringify(st6.kertas));
  pasok('penjualan', pj0); pasok('piutangMutasi', piu0);
  // B1: hapus buku sebesar sisa lalu dibayar sebesar sisa (katalog kasir basi) → bukan uang pembeli: struk "Sisa bon Deka Rp0", bukan "Kelebihan bayar"
  pasok('piutangMutasi', piu0.concat([{ id: 'm95', tanggal: '2026-09-19', jam: '11:00', namaPelanggan: 'Deka', tipe: 'hapusBuku', nominal: sD, alasan: 'uji' }, { id: 'm96', tanggal: '2026-09-19', jam: '11:05', namaPelanggan: 'Deka', tipe: 'bayar', nominal: sD, caraBayar: 'Tunai', dicatatDi: 'kasir' }]));
  var st7 = susunStruk(notaDari({ id: 's2' }), stAtur(), null); var ik7 = infoPelanggan('Deka');
  ok('39b-4 B1 hapus buku terbayar: struk "Sisa bon Deka Rp0" (bukan kelebihan bayar pembeli); info Jual memecahnya: lebihUang 0, lebihHapus = sisa', st7.kertas.some(function (t) { return /^Sisa bon Deka +Rp0$/.test(t); }) && !st7.kertas.some(function (t) { return /^Kelebihan bayar/.test(t); }) && st7.lebihBayar === 0 && ik7.lebihUang === 0 && ik7.lebihHapus === sD, JSON.stringify([st7.kertas.slice(-4), ik7.lebihUang, ik7.lebihHapus]));
  pasok('piutangMutasi', piu0);
  ok('39b-4 tanpa sisa negatif struk Deka tetap "Sisa bon" = sisa mesin (lebihBayar 0)', sD > 0 && susunStruk(notaDari({ id: 's2' }), stAtur(), null).lebihBayar === 0 && susunStruk(notaDari({ id: 's2' }), stAtur(), null).sisaBon === sD, sD);
})();

// ================= owner 11 Okt 2026: NOMINAL KARCIS DIBETULKAN SAAT MERINCI (naik / turun, alasan wajib) =================
(function () {
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
  terapkanKeCache([
    { koleksi: 'penjualan', data: { id: 'kn1', tanggal: '2026-09-16', jam: '15:51', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 130000 } },
    { koleksi: 'penjualan', data: { id: 'kn2', tanggal: '2026-09-16', jam: '16:10', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 67500 } }]);
  var omzet16 = function () { return ambilPenjualan().filter(function (p) { return p.tanggal === '2026-09-16'; }).reduce(function (a, p) { return a + (p.hargaTotal || 0); }, 0); };
  var o0 = omzet16();
  terap(ikatKarcis(s, 'kn1', s.sekarang)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '10' }); terap(masukkan(s));
  var H0 = hitungKarcis(s);
  ok('NK: Angsa 10 L 135.000 > karcis 130.000 → KELEBIHAN 5.000; teksnya menawarkan ubah nominal karcis', H0.lebih && H0.sisa === -5000 && /ubah nominal karcis kalau uang yang masuk memang Rp135\.000/.test(H0.teks), H0.teks);
  ok('NK: simpan TANPA ubah nominal tetap DITOLAK (aturan 9 Agu), kalimatnya menunjuk ubah nominal', /KELEBIHAN Rp5\.000 dari nominal Rp130\.000/.test(susunRinciDokumen(s, W).tolak) && /ubah nominal karcisnya dulu/.test(susunRinciDokumen(s, W).tolak), susunRinciDokumen(s, W).tolak);
  terap(bukaNominalKarcis(s, 135000)); var H1 = hitungKarcis(s);
  ok('NK: pil "ubah nominal jadi Rp135.000" → nominal berlaku 135.000 (asli 130.000, selisih +5.000), PAS', H1.nominal === 135000 && H1.N.asli === 130000 && H1.N.diubah && H1.N.selisih === 5000 && H1.pas, JSON.stringify(H1.N));
  ok('NK: tanpa alasan DITOLAK', /Tulis alasan nominal diubah/.test(susunRinciDokumen(s, W).tolak), susunRinciDokumen(s, W).tolak);
  terap({ karcis: ketikNominalKarcis(s, 'alasan', 'ok') }); ok('NK: alasan < 3 huruf DITOLAK', /Tulis alasan nominal diubah/.test(susunRinciDokumen(s, W).tolak));
  terap({ karcis: ketikNominalKarcis(s, 'nominal', '') }); ok('NK: nominal baru kosong → DITOLAK "belum terbaca"; hitungan memakai nominal asli', /belum terbaca/.test(susunRinciDokumen(s, W).tolak) && hitungKarcis(s).nominal === 130000, susunRinciDokumen(s, W).tolak);
  terap({ karcis: ketikNominalKarcis(s, 'nominal', '135.000') }); terap({ karcis: ketikNominalKarcis(s, 'alasan', 'salah ketik, harusnya 135.000') });
  var RN = susunRinciDokumen(s, W); var brs = (RN.dokumen || []).filter(function (d) { return d.koleksi === 'penjualan' && d.data.rinciDari === 'kn1'; }); var asli = ((RN.dokumen || []).find(function (d) { return d.koleksi === 'penjualan' && d.data.id === 'kn1'; }) || {}).data || {};
  ok('NK: dokumen: 1 baris Angsa 135.000 bertanggal & berjam KARCIS (16 Sep 15:51), alasan menyebut nominal dibetulkan; tanpa karcis sisa', !RN.tolak && brs.length === 1 && brs[0].data.hargaTotal === 135000 && brs[0].data.tanggal === '2026-09-16' && brs[0].data.jam === '15:51' && /nominal dibetulkan Rp130\.000 → Rp135\.000: salah ketik/.test(brs[0].data.alasanKoreksi), JSON.stringify(RN.tolak || brs));
  ok('NK: karcis asli TIDAK dihapus/diubah angkanya: hargaTotal tetap 130.000, dikoreksiOleh, nominalDibetulkan 135.000, alasanNominal, alasanKoreksi menyebutnya', asli.hargaTotal === 130000 && asli.dikoreksiOleh === brs[0].data.id && asli.nominalDibetulkan === 135000 && asli.alasanNominal === 'salah ketik, harusnya 135.000' && /nominal dibetulkan Rp130\.000 → Rp135\.000/.test(asli.alasanKoreksi), JSON.stringify(asli));
  ok('NK: ringkasan menyebut dibetulkan & dampaknya: omzet hari karcis naik 5.000, uang laci naik 5.000 (Tunai)', /Rp130\.000 dibetulkan jadi Rp135\.000/.test(RN.ringkas) && /omzet 16 Sep 2026 naik Rp5\.000/.test(RN.ringkas) && /uang laci hari itu naik Rp5\.000/.test(RN.ringkas), RN.ringkas);
  terapkanKeCache(RN.dokumen); terap(RN.patch);
  ok('NK: sesudah tersimpan: omzet 16 Sep naik tepat 5.000; draf nominal ikut hilang bersama karcis yang dilepas', omzet16() === o0 + 5000 && !s.karcis, JSON.stringify([o0, omzet16()]));
  var RU = susunUrungRinci(RN.rinci, W); var pulih = ((RU.dokumen || []).find(function (d) { return d.data.id === 'kn1'; }) || {}).data || {};
  ok('NK: tarik balik → karcis kn1 pulih ke nominal ASLI tanpa jejak nominalDibetulkan/alasanNominal; kabar menyebut nominal aslinya', !RU.tolak && pulih.hargaTotal === 130000 && !('nominalDibetulkan' in pulih) && !('alasanNominal' in pulih) && !('dikoreksiOleh' in pulih) && /nominal aslinya Rp130\.000/.test(RU.patch.kabar), JSON.stringify([pulih, RU.patch && RU.patch.kabar]));
  terapkanKeCache(RU.dokumen); ok('NK: sesudah tarik balik omzet 16 Sep kembali, kn1 kembali di antrean 130.000', omzet16() === o0 && daftarKarcis(s.sekarang).daftar.some(function (k) { return k.id === 'kn1' && k.nominal === 130000; }), omzet16());
  // hanya perbaiki nominal (barangnya belum diingat)
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') })); terap(ikatKarcis(s, 'kn1', s.sekarang)); terap(bukaNominalKarcis(s, '135000'));
  ok('NK: perbaikan nominal tanpa alasan DITOLAK', /Tulis alasan nominal diubah/.test(susunPerbaikanKarcis(s, W).tolak), susunPerbaikanKarcis(s, W).tolak);
  terap({ karcis: ketikNominalKarcis(s, 'alasan', 'uang di laci lebih 5 rb') });
  var PN = susunPerbaikanKarcis(s, W); var pg = PN.dokumen ? PN.dokumen[0].data : {};
  ok('NK: perbaikan NOMINAL saja (cara & nama sama) diterima: pengganti tetap karcis 135.000 (nominalSebelum 130.000, alasanNominal), asli ditandai; kabar menyebut dampaknya', !PN.tolak && pg.jenis === 'kasir_darurat_nominal' && pg.hargaTotal === 135000 && pg.nominalSebelum === 130000 && pg.alasanNominal === 'uang di laci lebih 5 rb' && PN.dokumen[1].data.dikoreksiOleh === pg.id && PN.dokumen[1].data.hargaTotal === 130000 && /omzet .* naik Rp5\.000/.test(PN.patch.kabar), JSON.stringify(PN.tolak || pg));
  terap(tutupNominalKarcis(s)); ok('NK: "tidak jadi ubah nominal" → kembali 130.000; perbaikan tanpa perubahan apa pun tetap DITOLAK', hitungKarcis(s).nominal === 130000 && !('nominalBaru' in s.karcis) && /Tidak ada yang berubah/.test(susunPerbaikanKarcis(s, W).tolak));
  // turun: 67.500 → 60.000, barang 54.000, sisa 6.000 tetap jadi karcis
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') })); terap(ikatKarcis(s, 'kn2', s.sekarang)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '4' }); terap(masukkan(s));
  terap(bukaNominalKarcis(s)); terap({ karcis: ketikNominalKarcis(s, 'nominal', '60000') }); terap({ karcis: ketikNominalKarcis(s, 'alasan', 'kebanyakan ketik') });
  var RT = susunRinciDokumen(s, W); var sisaT = (RT.dokumen || []).find(function (d) { return d.koleksi === 'penjualan' && d.data.jenis === 'kasir_darurat_nominal' && d.data.rinciDari === 'kn2'; });
  ok('NK: TURUN 67.500 → 60.000 dengan barang 54.000: sisa 6.000 tetap jadi karcis; omzet hari itu turun 7.500 (disebut)', !RT.tolak && sisaT && sisaT.data.hargaTotal === 6000 && /turun Rp7\.500/.test(RT.ringkas), JSON.stringify(RT.tolak || RT.ringkas));
  terapkanKeCache(RT.dokumen); ok('NK: sesudah tersimpan omzet 16 Sep = 130.000 + 60.000', omzet16() === 190000, omzet16());
  // nota yang dirapikan: nominal tidak bisa diubah
  var KR = { karcis: { id: 'x', jenisAsal: 'rapikan', nominal: 50000, nominalBaru: '60000' }, keranjang: [] };
  ok('NK: nota DIRAPIKAN tidak bisa diubah nominalnya (buka ditolak; draf yang terselip diabaikan hitungan)', bukaNominalKarcis(Object.assign({}, KR, { karcis: { id: 'x', jenisAsal: 'rapikan', nominal: 50000 } })).kabarAwas === true && hitungKarcis(KR).nominal === 50000, JSON.stringify(hitungKarcis(KR)));
})();

// ================= owner 17 Nov 2026: RINCI KARCIS — kekurangan bayar jadi BON (belanja 720.000 dibayar 700.000 → sisa jadi bon) =================
(function () {
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
  terapkanKeCache([
    { koleksi: 'penjualan', data: { id: 'kb1', tanggal: '2026-09-16', jam: '15:51', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 130000 } },
    { koleksi: 'penjualan', data: { id: 'kb2', tanggal: '2026-09-16', jam: '16:20', caraBayar: 'QRIS', jenis: 'kasir_darurat_nominal', hargaTotal: 130000 } },
    { koleksi: 'penjualan', data: { id: 'kb3', tanggal: '2026-09-16', jam: '16:40', caraBayar: 'Kredit', namaPelanggan: 'Deka Uji', jenis: 'kasir_darurat_nominal', hargaTotal: 130000 } }]);
  var omzet16 = function () { return ambilPenjualan().filter(function (p) { return p.tanggal === '2026-09-16'; }).reduce(function (a, p) { return a + (p.hargaTotal || 0); }, 0); };
  var bon = function () { var r = hitungPiutang().find(function (x) { return x.kunci === kunciPelanggan('Deka Uji'); }); return r ? r.sisa : 0; };
  // uang yang MASUK pada 16 Sep per cara bayar: penjualan berlaku bukan Kredit + pelunasan bon bertanggal itu
  var masuk16 = function (cara) { return ambilPenjualan().filter(function (p) { return p.tanggal === '2026-09-16' && bakuCaraBayar(p.caraBayar) === cara; }).reduce(function (a, p) { return a + (p.hargaTotal || 0); }, 0)
    + cacheMentah('piutang').filter(function (m) { return m.tanggal === '2026-09-16' && m.tipe === 'bayar' && bakuCaraBayar(m.caraBayar) === cara; }).reduce(function (a, m) { return a + (m.nominal || 0); }, 0); };
  var o0 = omzet16(), b0 = bon(), t0 = masuk16('Tunai'), q0 = masuk16('QRIS');
  terap(ikatKarcis(s, 'kb1', s.sekarang)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '10' }); terap(masukkan(s));
  var H0 = hitungKarcis(s);
  ok('KB: karcis Tunai 130.000, barang 135.000 → bisa jadi bon; belum dipilih tetap KELEBIHAN dan teksnya menawarkan bon', H0.lebih && H0.bisaBon && !H0.bon && /jadikan sisanya bon/.test(H0.teks), H0.teks);
  terap(pilihSisaBon(s, true)); var H1 = hitungKarcis(s);
  ok('KB: sisa jadi bon dipilih → tidak lagi kelebihan, bon 5.000; tanpa nama simpan DITOLAK', !H1.lebih && H1.bon === 5000 && /isi nama pembelinya dulu/.test(susunRinciDokumen(s, W).tolak || ''), JSON.stringify([H1.lebih, H1.bon, susunRinciDokumen(s, W).tolak]));
  terap({ pelanggan: 'Deka Uji' });
  var R = susunRinciDokumen(s, W); var brs = (R.dokumen || []).filter(function (d) { return d.koleksi === 'penjualan' && d.data.rinciDari === 'kb1'; });
  var bay = (R.dokumen || []).filter(function (d) { return d.koleksi === 'piutangMutasi'; }); var asli = ((R.dokumen || []).find(function (d) { return d.koleksi === 'penjualan' && d.data.id === 'kb1'; }) || {}).data || {};
  ok('KB: baris rincian Kredit a.n. Deka Uji 135.000, tanggal & jam karcis; tanpa karcis sisa', !R.tolak && brs.length === 1 && brs[0].data.caraBayar === 'Kredit' && brs[0].data.namaPelanggan === 'Deka Uji' && brs[0].data.hargaTotal === 135000 && brs[0].data.tanggal === '2026-09-16' && brs[0].data.jam === '15:51', JSON.stringify(R.tolak || brs));
  ok('KB: SATU pelunasan saat beli: bayar Tunai 130.000 a.n. Deka Uji, tanggal & jam karcis, notaTrxId = grupNota, catatan "Dibayar langsung saat beli — sisa Rp5.000"', bay.length === 1 && bay[0].data.tipe === 'bayar' && bay[0].data.nominal === 130000 && bay[0].data.caraBayar === 'Tunai' && bay[0].data.namaPelanggan === 'Deka Uji' && bay[0].data.tanggal === '2026-09-16' && bay[0].data.jam === '15:51' && bay[0].data.notaTrxId === String(R.rinci.grupNota) && /^Dibayar langsung saat beli — sisa Rp5\.000/.test(bay[0].data.catatan), JSON.stringify(bay));
  ok('KB: karcis asli ditandai (tidak dihapus, angka tetap 130.000), alasannya menyebut kurang jadi bon; ringkasan menyebut sisa jadi BON', asli.hargaTotal === 130000 && asli.dikoreksiOleh === brs[0].data.id && /kurang Rp5\.000 jadi bon Deka Uji/.test(asli.alasanKoreksi) && /sisa Rp5\.000 jadi BON atas nama Deka Uji/.test(R.ringkas) && R.patch.notaTerakhir.piutangId === bay[0].data.id, JSON.stringify([asli.alasanKoreksi, R.ringkas]));
  terapkanKeCache(R.dokumen); terap(R.patch);
  ok('KB: sesudah tersimpan — omzet 16 Sep naik 5.000, bon Deka Uji naik tepat 5.000, uang Tunai yang masuk 16 Sep TETAP', omzet16() === o0 + 5000 && bon() === b0 + 5000 && masuk16('Tunai') === t0, JSON.stringify([omzet16() - o0, bon() - b0, masuk16('Tunai') - t0]));
  var st = susunStruk(notaDari({ grupNota: R.rinci.grupNota }), stAtur(), null); var kt = st.kertas.map(function (t) { return t.replace(/ +/g, ' '); });
  ok('KB: struk rincian: "BON — sebagian dibayar", dibayar saat beli 130.000, sisa nota ini 5.000', kt.indexOf('BON — sebagian dibayar') >= 0 && st.dibayarBeli === 130000 && st.sisaNota === 5000, JSON.stringify(kt));
  var RU = susunUrungRinci(R.rinci, W);
  ok('KB: tarik balik ikut mencabut pelunasannya (kabar menyebutnya)', !RU.tolak && RU.hapus.some(function (x) { return x.koleksi === 'piutangMutasi' && x.id === bay[0].data.id; }) && /bon sisanya ikut dicabut/.test(RU.patch.kabar), JSON.stringify(RU.tolak || RU.hapus));
  terapkanKeCache(RU.dokumen); RU.hapus.forEach(function (x) { terapkanKeCache([{ koleksi: x.koleksi, hapus: x.id }]); });
  ok('KB: sesudah tarik balik — omzet, bon, dan uang Tunai 16 Sep kembali persis', omzet16() === o0 && bon() === b0 && masuk16('Tunai') === t0, JSON.stringify([omzet16() - o0, bon() - b0, masuk16('Tunai') - t0]));
  // QRIS: pelunasan bercara QRIS, uang QRIS hari itu tetap
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') })); terap(ikatKarcis(s, 'kb2', s.sekarang)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '10' }); terap(masukkan(s));
  terap(pilihSisaBon(s, true)); terap({ pelanggan: 'Deka Uji' }); var RQ = susunRinciDokumen(s, W); var bq = (RQ.dokumen || []).find(function (d) { return d.koleksi === 'piutangMutasi'; });
  ok('KB: karcis QRIS → pelunasan bercara QRIS 130.000', !RQ.tolak && bq && bq.data.caraBayar === 'QRIS' && bq.data.nominal === 130000, JSON.stringify(RQ.tolak || bq));
  terapkanKeCache(RQ.dokumen); ok('KB: sesudah tersimpan uang QRIS 16 Sep TETAP, bon naik 5.000', masuk16('QRIS') === q0 && bon() === b0 + 5000, JSON.stringify([masuk16('QRIS') - q0, bon() - b0]));
  // karcis BON: tidak ada uang yang masuk → tidak ada "sisa jadi bon"; kelebihan tetap ditolak (jalan keluarnya ubah nominal)
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') })); terap(ikatKarcis(s, 'kb3', s.sekarang)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '10' }); terap(masukkan(s));
  terap(pilihSisaBon(s, true)); var HK = hitungKarcis(s);
  ok('KB: karcis Kredit tidak bisa "sisa jadi bon" (tanda terselip diabaikan) — tetap KELEBIHAN, simpan ditolak', !HK.bisaBon && !HK.bon && HK.lebih && /KELEBIHAN/.test(susunRinciDokumen(s, W).tolak || ''), JSON.stringify([HK.bisaBon, HK.bon, HK.lebih]));
  // sisa ke ATAS (barang kurang dari uang) tidak berubah: sisa tetap jadi karcis, tanpa pelunasan
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') })); terap(ikatKarcis(s, 'kb1', s.sekarang)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '4' }); terap(masukkan(s)); terap(pilihSisaBon(s, true));
  var RS = susunRinciDokumen(s, W);
  ok('KB: barang 54.000 < karcis 130.000 → bukan bon: tanpa pelunasan, sisa 76.000 tetap karcis, baris bercara Tunai', !RS.tolak && !(RS.dokumen || []).some(function (d) { return d.koleksi === 'piutangMutasi'; }) && (RS.dokumen || []).some(function (d) { return d.data.jenis === 'kasir_darurat_nominal' && d.data.hargaTotal === 76000; }) && (RS.dokumen || []).filter(function (d) { return d.data.rinciDari === 'kb1' && d.data.jenis === 'literan'; }).every(function (d) { return d.data.caraBayar === 'Tunai'; }), JSON.stringify(RS.tolak || ''));
})();

// ================= owner 17 Nov 2026 (butir 1 & 6): YANG MELAYANI — dilayaniOleh di nota, struk, ubah sesudahnya =================
(function () {
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
  terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '2' }); terap(masukkan(s)); terap(ketukChip(s, chip('literan', 'Angsa'))); terap({ ketik: '3' }); terap(masukkan(s));
  var pj = function (N) { return (N.dokumen || []).filter(function (d) { return d.koleksi === 'penjualan'; }); };
  var N0 = susunNotaDokumen(s, W);
  ok('DL: tanpa pilihan → baris nota TANPA dilayaniOleh (struk tetap memakai yang mencatat)', pj(N0).length >= 2 && pj(N0).every(function (d) { return !('dilayaniOleh' in d.data); }), JSON.stringify(pj(N0).map(function (d) { return d.data.dilayaniOleh; })));
  var N1 = susunNotaDokumen(Object.assign({}, s, { dilayani: '  Karyawan Uji  ' }), W);
  ok('DL: dipilih → SEMUA baris penjualan membawa dilayaniOleh (dirapikan); dokumen lain (kantong) tidak', pj(N1).every(function (d) { return d.data.dilayaniOleh === 'Karyawan Uji'; }) && (N1.dokumen || []).filter(function (d) { return d.koleksi !== 'penjualan'; }).every(function (d) { return !('dilayaniOleh' in d.data); }), JSON.stringify(pj(N1).map(function (d) { return d.data.dilayaniOleh; })));
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'dl1', trxId: 'tdl1', tanggal: '2026-09-19', jam: '10:00', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, hargaTotal: 65000, oleh: 'Owner' } },
    { koleksi: 'penjualan', data: { id: 'dl2', trxId: 'tdl1', tanggal: '2026-09-19', jam: '10:00', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, hargaTotal: 65000, oleh: 'Owner' } },
    { koleksi: 'penjualan', data: { id: 'dl3', trxId: 'tdl3', tanggal: '2026-09-19', jam: '10:05', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 10000, oleh: '(darurat tanpa nama)' } },
    { koleksi: 'penjualan', data: { id: 'dl4', trxId: 'tdl4', tanggal: '2026-08-20', jam: '09:00', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, hargaTotal: 65000, oleh: 'Owner' } }]);
  var teks = function (k) { return susunStruk(notaDari(k), stAtur(), null).kertas.map(function (t) { return t.trim(); }); };
  ok('DL: struk nota tanpa dilayaniOleh = "Dilayani: Owner" (yang mencatat)', teks({ trxId: 'tdl1' }).indexOf('Dilayani: Owner') >= 0, JSON.stringify(teks({ trxId: 'tdl1' })));
  var U = susunUbahDilayani(notaDari({ trxId: 'tdl1' }), 'Karyawan Uji', W);
  ok('DL: ubah sesudahnya → KEDUA baris ditulis ulang dengan dilayaniOleh + dilayaniDiubahPada; oleh (yang mencatat) TIDAK berubah', !U.tolak && U.dokumen.length === 2 && U.dokumen.every(function (d) { return d.koleksi === 'penjualan' && d.data.dilayaniOleh === 'Karyawan Uji' && d.data.dilayaniDiubahPada && d.data.oleh === 'Owner'; }), JSON.stringify(U.tolak || U.dokumen));
  terapkanKeCache(U.dokumen);
  ok('DL: sesudahnya struk "Dilayani Karyawan Uji", tidak lagi "Dilayani Owner"; kabar menyebut catatan pencatat tidak berubah', teks({ trxId: 'tdl1' }).indexOf('Dilayani: Karyawan Uji') >= 0 && teks({ trxId: 'tdl1' }).indexOf('Dilayani: Owner') < 0 && /tidak berubah/.test(U.patch.kabar), JSON.stringify(teks({ trxId: 'tdl1' })));
  ok('DL: memilih nama yang sama lagi DITOLAK (tidak menulis apa-apa)', /Tidak ada yang berubah/.test(susunUbahDilayani(notaDari({ trxId: 'tdl1' }), 'Karyawan Uji', W).tolak || ''));
  var U0 = susunUbahDilayani(notaDari({ trxId: 'tdl1' }), '', W);
  ok('DL: kembali ke yang mencatat → kolom dilayaniOleh DIHAPUS dari baris', !U0.tolak && U0.dokumen.every(function (d) { return !('dilayaniOleh' in d.data); }), JSON.stringify(U0.tolak || U0.dokumen));
  ok('DL: karcis "(darurat tanpa nama)" tanpa baris Dilayani', !teks({ trxId: 'tdl3' }).some(function (t) { return /^Dilayani/.test(t); }), JSON.stringify(teks({ trxId: 'tdl3' })));
  terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'kunciPeriode', sampaiBulan: '2026-08', riwayat: [] } }]);
  ok('DL: nota di bulan TERKUNCI (Agustus) ditolak diubah, kalimatnya menyebut bulan terkunci', /terkunci/i.test(susunUbahDilayani(notaDari({ trxId: 'tdl4' }), 'Karyawan Uji', W).tolak || ''), susunUbahDilayani(notaDari({ trxId: 'tdl4' }), 'Karyawan Uji', W).tolak);
  terapkanKeCache([{ koleksi: 'aturanToko', hapus: 'kunciPeriode' }]);
})();

// ================= owner 17 Nov 2026 (butir 2): BATAL NOTA APA PUN DARI RIWAYAT (owner) =================
(function () {
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
  var jl = function (id, trx, tgl, jam, cara, harga, lain) { return { koleksi: 'penjualan', data: Object.assign({ id: id, trxId: trx, tanggal: tgl, jam: jam, caraBayar: cara, jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: harga, hppTotalSaatJual: Math.round(harga * 0.9) }, lain || {}) }; };
  terapkanKeCache([
    jl(50001, 'tbn1', '2026-09-18', '10:00', 'Tunai', 65000), jl(50003, 'tbn1', '2026-09-18', '10:00', 'Tunai', 27000, { jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 2, totalKg: 1.64, kemasanLiteran: 'paperbag5l', jumlahKemasanLiteranDipakai: 1 }),
    { koleksi: 'stokBahanLiteran', data: { id: 50004, tipe: 'pakai', jenis: 'paperbag5l', jumlah: 1, hargaTotal: 0, tanggal: '2026-09-18' } },
    { koleksi: 'tutupHari', data: { id: '2026-09-18', tanggal: '2026-09-18', jam: '21:00', selisih: -92000, kasSeharusnya: 500000, kasFisikLaci: 408000 } },
    jl(50011, 'tbn2', '2026-09-17', '19:00', 'Tunai', 30000),
    { koleksi: 'tutupHari', data: { id: '2026-09-17', tanggal: '2026-09-17', jam: '22:00', selisih: 0, kasSeharusnya: 400000, riwayat: [{ id: '2026-09-17', tanggal: '2026-09-17', jam: '20:00', selisih: -30000, kasSeharusnya: 430000 }] } },
    jl(50021, 'tbn3', '2026-09-16', '19:30', 'Tunai', 40000),
    { koleksi: 'tutupHari', data: { id: '2026-09-16', tanggal: '2026-09-16', jam: '18:00', selisih: -5000, kasSeharusnya: 300000 } },
    jl(50031, 'tbn4', '2026-09-19', '09:00', 'Kredit', 100000, { namaPelanggan: 'Bonbon Uji' }),
    { koleksi: 'piutangMutasi', data: { id: 50032, tipe: 'bayar', namaPelanggan: 'Bonbon Uji', nominal: 60000, tanggal: '2026-09-19', jam: '09:00', caraBayar: 'Tunai', notaTrxId: 'tbn4', catatan: 'Dibayar langsung saat beli — sisa Rp40.000 jadi piutang' } },
    jl(50041, 'tbn5', '2026-09-15', '09:00', 'Kredit', 50000, { namaPelanggan: 'Lunas Uji' }),
    { koleksi: 'piutangMutasi', data: { id: 50042, tipe: 'bayar', namaPelanggan: 'Lunas Uji', nominal: 50000, tanggal: '2026-09-18', jam: '12:00', caraBayar: 'Tunai' } },
    jl(50051, 'tbn6', '2026-09-15', '11:00', 'Tunai', 65000),
    { koleksi: 'retur', data: { id: 50052, tanggal: '2026-09-16', jam: '10:00', notaAsalId: 50051, nominalRefund: 65000, jenisAsal: 'kemasan' } },
    jl(50061, 'tbn7', '2026-09-19', '09:30', 'QRIS', 65000, { namaPelanggan: 'Pesan Uji' }),
    { koleksi: 'pesanan', data: { id: 'ps9', namaPelanggan: 'Pesan Uji', status: 'dibayar', trxIdJual: 'tbn7', riwayatStatus: [{ status: 'dipesan' }, { status: 'diantar' }, { status: 'dibayar' }] } },
    jl(50071, 'tbn8', '2026-08-20', '09:00', 'Tunai', 65000),
    { koleksi: 'penjualan', data: { id: 50081, tanggal: '2026-09-19', jam: '08:00', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 12000, grupNota: 50081, oleh: '(darurat tanpa nama)', perangkat: 'd-contoh' } }]);
  var P = bnPeriksa({ trxId: 'tbn1' });
  ok('BN: nota Tunai di hari yang SUDAH DITUTUP → jalur nota, akibat menyebut omzet, laci seharusnya, dan selisih malam itu kurang 92.000 → pas', !P.tolak && P.jalur === 'nota' && P.akibat.some(function (t) { return /Omzet 18 Sep 2026 turun Rp92\.000/.test(t); }) && P.akibat.some(function (t) { return /dibetulkan kurang Rp92\.000 → pas/.test(t); }), JSON.stringify(P.tolak || P.akibat));
  ok('BN: alasan WAJIB', /alasannya/.test(bnSusun({ trxId: 'tbn1' }, ' x ', W).tolak || ''));
  var R = bnSusun({ trxId: 'tbn1' }, 'uji coba', W); var pj = (R.dokumen || []).filter(function (d) { return d.koleksi === 'penjualan'; }); var td = ((R.dokumen || []).find(function (d) { return d.koleksi === 'tutupHari'; }) || {}).data || {};
  ok('BN: kedua baris DITANDAI dibatalkan (tidak dihapus), alasan menyebut Riwayat; kantong literan id+1 dicabut', !R.tolak && pj.length === 2 && pj.every(function (d) { return d.data.dibatalkan === true && /Dibatalkan owner dari Riwayat: uji coba/.test(d.data.alasanKoreksi); }) && R.hapus.some(function (x) { return x.koleksi === 'stokBahanLiteran' && x.id === 50004; }) && !R.hapus.some(function (x) { return x.koleksi === 'penjualan'; }), JSON.stringify(R.tolak || R.hapus));
  ok('BN: penutupan 18 Sep dibetulkan: selisih −92.000 → 0, laci seharusnya 500.000 → 408.000, hitungan fisik TETAP, jejak koreksiBatalNota', td.selisih === 0 && td.kasSeharusnya === 408000 && td.kasFisikLaci === 408000 && td.koreksiBatalNota && td.koreksiBatalNota[0].tunai === 92000 && td.koreksiBatalNota[0].trxId === 'tbn1', JSON.stringify(td));
  terapkanKeCache(R.dokumen); R.hapus.forEach(function (x) { terapkanKeCache([{ koleksi: x.koleksi, hapus: x.id }]); });
  ok('BN: sesudahnya nota tidak bisa dibatalkan lagi', /sudah dibatalkan/.test(bnPeriksa({ trxId: 'tbn1' }).tolak || ''));
  // tutup ulang: penutupan PERTAMA sesudah jam nota (di riwayat) yang dibetulkan, bukan yang teratas
  var R2 = bnSusun({ trxId: 'tbn2' }, 'salah catat', W); var t2 = ((R2.dokumen || []).find(function (d) { return d.koleksi === 'tutupHari'; }) || {}).data || {};
  ok('BN: tutup ulang — penutupan jam 20:00 (riwayat) dibetulkan −30.000 → 0; penutupan 22:00 tidak disentuh', !R2.tolak && t2.riwayat && t2.riwayat[0].selisih === 0 && t2.riwayat[0].kasSeharusnya === 400000 && t2.selisih === 0 && t2.kasSeharusnya === 400000, JSON.stringify(R2.tolak || t2));
  // nota dicatat sesudah penutupan terakhir hari itu: penutupan tidak tersentuh
  var P3 = bnPeriksa({ trxId: 'tbn3' }); var R3 = bnSusun({ trxId: 'tbn3' }, 'salah catat', W);
  var t3 = ((R3.dokumen || []).filter(function (d) { return d.koleksi === 'tutupHari'; }).map(function (d) { return d.data; }));
  ok('BN: nota jam 19:30 sesudah tutup 16 Sep 18:00 → tutup 16 Sep TIDAK diubah; yang dibetulkan tutup BERIKUTNYA (17 Sep 20:00, riwayat): −30.000 → +10.000, disebut (paket A)', !R3.tolak && t3.length === 1 && t3[0].id === '2026-09-17'
    && t3[0].riwayat[0].selisih === 10000 && t3[0].riwayat[0].kasSeharusnya === 390000 && t3[0].selisih === 0 && P3.akibat.some(function (t) { return /dicatat sesudah tutup 16 Sep 2026 18:00 — ikut laci seharusnya tutup 17 Sep 2026 20:00/.test(t); }), JSON.stringify(R3.tolak || [t3, P3.akibat]));
  // bayar sebagian: pelunasan saat beli ikut dicabut, bon berkurang 40.000
  var P4 = bnPeriksa({ trxId: 'tbn4' }); var R4 = bnSusun({ trxId: 'tbn4' }, 'salah catat', W);
  ok('BN: nota bon dibayar sebagian → pelunasan saat beli (60.000) ikut dicabut; akibat: bon berkurang 40.000', !R4.tolak && R4.hapus.some(function (x) { return x.koleksi === 'piutangMutasi' && x.id === 50032; }) && P4.akibat.some(function (t) { return /Bon Bonbon Uji berkurang Rp40\.000/.test(t); }), JSON.stringify(R4.tolak || R4.hapus));
  var b4 = function () { var r = hitungPiutang().find(function (x) { return x.kunci === kunciPelanggan('Bonbon Uji'); }); return r ? r.sisa : 0; }; var b40 = b4();
  terapkanKeCache(R4.dokumen); R4.hapus.forEach(function (x) { terapkanKeCache([{ koleksi: x.koleksi, hapus: x.id }]); });
  ok('BN: sesudahnya bon Bonbon Uji turun tepat 40.000 (jadi 0)', b40 === 40000 && b4() === 0, JSON.stringify([b40, b4()]));
  ok('BN: nota bon yang sudah DIBAYAR (sisa bon 0) ditolak — bon akan minus', /sudah ikut dibayar/.test(bnPeriksa({ trxId: 'tbn5' }).tolak || ''), bnPeriksa({ trxId: 'tbn5' }).tolak);
  ok('BN: nota yang barangnya sudah DIRETUR ditolak', /sudah diretur/.test(bnPeriksa({ trxId: 'tbn6' }).tolak || ''), bnPeriksa({ trxId: 'tbn6' }).tolak);
  var R7 = bnSusun({ trxId: 'tbn7' }, 'uji coba', W); var ps7 = ((R7.dokumen || []).find(function (d) { return d.koleksi === 'pesanan'; }) || {}).data || {};
  ok('BN: nota pesanan → pesanan kembali ke "diantar" (status sebelum dibayar); QRIS disebut, tanpa penutupan', !R7.tolak && ps7.status === 'diantar' && !(R7.dokumen || []).some(function (d) { return d.koleksi === 'tutupHari'; }) && /QRIS 19 Sep 2026 turun Rp65\.000/.test(R7.patch.kabar), JSON.stringify(R7.tolak || [ps7, R7.patch && R7.patch.kabar]));
  terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'kunciPeriode', sampaiBulan: '2026-08', riwayat: [] } }]);
  ok('BN: nota bulan TERKUNCI ditolak', /terkunci/i.test(bnPeriksa({ trxId: 'tbn8' }).tolak || ''), bnPeriksa({ trxId: 'tbn8' }).tolak);
  terapkanKeCache([{ koleksi: 'aturanToko', hapus: 'kunciPeriode' }]);
  var P9 = bnPeriksa({ grupNota: 50081 }); var R9 = bnSusun({ grupNota: 50081 }, 'salah ketik', W);
  ok('BN: karcis kasir darurat → jalur karcis (susunBatalKarcis): baris ditandai dibatalkan', !P9.tolak && P9.jalur === 'karcis' && !R9.tolak && R9.jalur === 'karcis' && R9.dokumen[0].data.dibatalkan === true, JSON.stringify(R9.tolak || P9.jalur));
})();

// ================= paket A (JI-1): batal nota — penutupan yang dibetulkan dicari menurut WAKTU SEBENARNYA (wtSusunKoreksi), angka kotak pasir =================
(function () {
  var W = { tanggal: '2026-12-01', jam: '10:00', kini: '2026-12-01T03:00:00.000Z', idUnik: function () { return 'jia' + Math.random(); } };
  var simpanT = ambilTutupHari().slice(); var simpanP = (cacheMentah('pengaturan') || []).slice(); var simpanJ = (cacheMentah('penjualan') || []).slice(); var simpanR = (cacheMentah('retur') || []).slice();
  var jl = function (id, trx, tgl, jam, cara, harga, lain) { return { koleksi: 'penjualan', data: Object.assign({ id: id, trxId: trx, tanggal: tgl, jam: jam, caraBayar: cara, jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: harga, hppTotalSaatJual: Math.round(harga * 0.9) }, lain || {}) }; };
  var td = function (tgl, jam, sel, x) { return Object.assign({ id: tgl, tanggal: tgl, jam: jam, selisih: sel, selisihLaci: sel, kasSeharusnya: 500000, kasFisikLaci: 500000 + sel, sistemBaru: true, aturanSusulan: 2 }, x || {}); };
  var dokT = function (R) { return (R.dokumen || []).filter(function (d) { return d.koleksi === 'tutupHari'; }).map(function (d) { return d.data; }); };
  var dokP = function (R) { return (R.dokumen || []).filter(function (d) { return d.koleksi === 'pengaturan'; }).map(function (d) { return d.data; }); };
  var cari = function (R, id) { return dokT(R).find(function (d) { return d.id === id; }); };
  var ak = function (k) { var P = bnPeriksa(k); return JSON.stringify(P.tolak || P.akibat); };
  terapkanKeCache([jl(70001, 'ja1', '2026-11-28', '21:00', 'Tunai', 100000), jl(70002, 'ja2', '2026-11-28', '20:00', 'Tunai', 40000), jl(70003, 'ja3', '2026-11-28', '22:00', 'Tunai', 60000),
    jl(70004, 'ja4', '2026-11-28', '23:00', 'Tunai', 70000), jl(70006, 'ja6', '2026-11-20', '10:00', 'Tunai', 25000), jl(70008, 'ja8', '2026-08-15', '20:00', 'Tunai', 30000), jl(70009, 'ja9', '2026-11-26', '22:05', 'Tunai', 50000),
    jl(70005, 'ja5', '2026-11-28', '21:00', 'Tunai', 80000, { tukarReturId: 'rt-ja5' }), { koleksi: 'retur', data: { id: 'rt-ja5', tanggal: '2026-11-28', jam: '21:00', notaAsalId: 69999, tukarModel: 'kreditBarangGabung', penjualanPenggantiTrxId: 'ja5', nominalRefund: 0, jenisAsal: 'kemasan' } }]);
  // (a) tutup 28 Nov ditulis 29 Nov 00:30 (lewat tengah malam = menutup 28 Nov) memuat nota 28 Nov 21:00
  pasok('tutupHari', [td('2026-11-28', '00:30', -100000)]); pasok('pengaturan', []);
  var Pa = bnPeriksa({ trxId: 'ja1' }); var Ra = bnSusun({ trxId: 'ja1' }, 'uji coba', W); var ta = cari(Ra, '2026-11-28') || {};
  ok('JI-1 (a) tutup 28 Nov jam 00:30 MEMUAT nota 21:00: selisih & selisihLaci −100.000 → 0, laci seharusnya −100.000, jejak koreksiBatalNota bertanggal tutup; kalimat menyebut dini hari',
    !Ra.tolak && ta.selisih === 0 && ta.selisihLaci === 0 && ta.kasSeharusnya === 400000 && ta.kasFisikLaci === 400000 && ta.koreksiBatalNota && ta.koreksiBatalNota[0].tanggalTutup === '2026-11-28' && ta.koreksiBatalNota[0].jamTutup === '00:30'
    && ta.koreksiBatalNota[0].tunai === 100000 && ta.koreksiBatalNota[0].pada === W.kini && Pa.akibat.some(function (x) { return /jam 00:30 \(29 Nov dini hari\): selisih laci malam itu dibetulkan kurang Rp100\.000 → pas/.test(x); }), JSON.stringify([Ra.tolak, ta, Pa.akibat]));
  // (b) tutup ulang: tutup 21:00 (riwayat) lalu 00:40 (dokumen) — nota 20:00 = riwayat, nota 22:00 = dokumen
  pasok('tutupHari', [td('2026-11-28', '00:40', 30000, { riwayat: [td('2026-11-28', '21:00', -40000, { digantiPada: '2026-11-28T17:40:00.000Z' })] })]);
  var Rb1 = bnSusun({ trxId: 'ja2' }, 'uji coba', W); var tb1 = cari(Rb1, '2026-11-28') || {}; var Rb2 = bnSusun({ trxId: 'ja3' }, 'uji coba', W); var tb2 = cari(Rb2, '2026-11-28') || {};
  ok('JI-1 (b) tutup ulang 21:00 → 00:40: nota 20:00 membetulkan tutup 21:00 (riwayat), nota 22:00 membetulkan tutup 00:40 (dokumen)', !Rb1.tolak && !!tb1.riwayat && tb1.riwayat[0].selisih === 0 && tb1.selisih === 30000
    && !Rb2.tolak && tb2.selisih === 90000 && !!tb2.riwayat && tb2.riwayat[0].selisih === -40000 && tb2.koreksiBatalNota[0].jamTutup === '00:40', JSON.stringify([tb1, tb2]));
  // (c) nota dicatat SESUDAH tutup 28 Nov 22:00 → ikut laci seharusnya tutup 29 Nov 22:00
  pasok('tutupHari', [td('2026-11-28', '22:00', 0), td('2026-11-29', '22:00', -70000)]);
  var Rc = bnSusun({ trxId: 'ja4' }, 'uji coba', W); var tc28 = cari(Rc, '2026-11-28'); var tc29 = cari(Rc, '2026-11-29') || {};
  ok('JI-1 (c) nota 23:00 sesudah tutup 28 Nov 22:00: yang dibetulkan tutup 29 Nov (−70.000 → 0), tutup 28 Nov tidak disentuh; kalimat "dicatat sesudah tutup"', !Rc.tolak && !tc28 && tc29.selisih === 0 && tc29.koreksiBatalNota[0].tanggalTutup === '2026-11-29'
    && /Nota ini dicatat sesudah tutup 28 Nov 2026 22:00 — ikut laci seharusnya tutup 29 Nov 2026 22:00/.test(ak({ trxId: 'ja4' })), JSON.stringify([Rc.tolak, tc29, ak({ trxId: 'ja4' })]));
  // (d) belum ada tutup 29 Nov: tidak ada penutupan yang memuat; patokan kas = tutup 28 Nov 22:00 (nota 23:00 sesudahnya, bukan termuat)
  pasok('tutupHari', [td('2026-11-28', '22:00', 0)]); pasok('pengaturan', [{ id: 'titikKas', tanggal: '2026-11-28', laci: 500000, brankas: 0, rekening: 0, amplop: 0, diubahPada: '2026-11-28T15:00:00.000Z' }]);
  var Rd = bnSusun({ trxId: 'ja4' }, 'uji coba', W);
  ok('JI-1 (d) belum ada tutup sesudahnya: tanpa tutupHari & tanpa patokan di kiriman, kalimat "belum ada tutup hari yang memuat"', !Rd.tolak && !dokT(Rd).length && !dokP(Rd).length && /belum ada tutup hari yang memuat nota ini/.test(ak({ trxId: 'ja4' })), JSON.stringify([Rd.tolak, ak({ trxId: 'ja4' })]));
  pasok('pengaturan', []);
  // (e) nota tukar di hari yang ditutup lewat tengah malam → ditolak
  pasok('tutupHari', [td('2026-11-28', '00:30', -100000)]);
  ok('JI-1 (e) nota tukar di hari yang ditutup jam 00:30 DITOLAK (selisih malam itu tidak bisa dihitung ulang dengan aman)', /Nota tukar di hari yang sudah ditutup/.test(bnPeriksa({ trxId: 'ja5' }).tolak || ''), bnPeriksa({ trxId: 'ja5' }).tolak);
  // (f) hari tanpa tutup (20 & 21 Nov) → tutup pertama sesudahnya (22 Nov)
  pasok('tutupHari', [td('2026-11-19', '22:00', 0), td('2026-11-22', '22:00', -25000)]);
  var Rf = bnSusun({ trxId: 'ja6' }, 'uji coba', W); var tf = cari(Rf, '2026-11-22') || {};
  ok('JI-1 (f) nota 20 Nov (20 & 21 Nov tidak ditutup) → tutup 22 Nov dibetulkan −25.000 → 0; kalimat "Hari 20 Nov tidak ditutup"', !Rf.tolak && tf.selisih === 0 && !cari(Rf, '2026-11-19') && /Hari 20 Nov 2026 tidak ditutup — nota ini ikut laci seharusnya tutup 22 Nov 2026 22:00/.test(ak({ trxId: 'ja6' })), JSON.stringify([tf, ak({ trxId: 'ja6' })]));
  // (h) tutup Agustus sebelum perbaikan tanggalTutupAktif (bertanggal kalender, jam 03:59, tanpa diubahPada) — tidak dibetulkan, termasuk tutup 21 Agu ke atas
  pasok('tutupHari', [{ id: '2026-08-15', tanggal: '2026-08-15', jam: '03:59', selisih: -30000, kasSeharusnya: 500000 }, td('2026-08-22', '21:00', -30000)]);
  var Rh = bnSusun({ trxId: 'ja8' }, 'uji coba', W);
  ok('JI-1 (h) nota 15 Agu: penutupan sistem lama sebelum 21 Agu tidak dibetulkan otomatis — tanpa tutupHari di kiriman (juga bukan 22 Agu), disebut', !Rh.tolak && !dokT(Rh).length && /Penutupan sistem lama sebelum 21 Agu 2026 tidak dibetulkan otomatis/.test(ak({ trxId: 'ja8' })), JSON.stringify([Rh.tolak, dokT(Rh), ak({ trxId: 'ja8' })]));
  // (i) JENDELA TABLET: laci dihitung di tablet 21:00, nota tunai 22:05, tutup 23:00 — nota itu ikut hitungan laci sekarang DAN seharusnya
  var tab = td('2026-11-26', '23:00', -20000, { kasFisikLaci: 550000, kasSeharusnya: 570000, kasAwalBesokLaci: 550000, titik: { laci: 550000, brankas: 0, rekening: 0, amplop: 0 }, dariTablet: { id: 'hl-x', oleh: 'Penjaga', jam: '21:00', hitung: 500000, sesudah: 50000, amankan: 0, tglTulis: '2026-11-26' } });
  pasok('tutupHari', [tab, td('2026-11-27', '22:00', -50000)]);
  var Ri = bnSusun({ trxId: 'ja9' }, 'uji coba', W); var ti26 = cari(Ri, '2026-11-26') || {}; var ti27 = cari(Ri, '2026-11-27') || {};
  ok('JI-1 (i) jendela tablet: selisih 26 Nov TETAP −20.000; laci saat ditutup, seharusnya, laci dibawa ke besok & salinan titik −50.000; tutup BERIKUTNYA (27 Nov) dibetulkan −50.000 → 0', !Ri.tolak && ti26.selisih === -20000 && ti26.kasFisikLaci === 500000
    && ti26.kasSeharusnya === 520000 && ti26.kasAwalBesokLaci === 500000 && ti26.titik.laci === 500000 && ti26.dariTablet.sesudah === 0 && ti26.koreksiBatalNota[0].jendela === true && ti27.selisih === 0 && ti27.kasSeharusnya === 450000
    && /dicatat sesudah laci dihitung di tablet \(21:00\) — selisih malam itu tidak berubah/.test(ak({ trxId: 'ja9' })), JSON.stringify([Ri.tolak, ti26, ti27, ak({ trxId: 'ja9' })]));
  pasok('tutupHari', [tab]); pasok('pengaturan', [{ id: 'titikKas', tanggal: '2026-11-26', laci: 550000, brankas: 0, rekening: 0, amplop: 0, diubahPada: '2026-11-26T16:00:00.000Z' }]);
  var Ri2 = bnSusun({ trxId: 'ja9' }, 'uji coba', W); var tp = dokP(Ri2)[0] || {};
  ok('JI-1 (i) tanpa tutup berikutnya: patokan kas sekarang (tutup 26 Nov 23:00) laci −50.000, membawa jam pasang aslinya', !Ri2.tolak && (cari(Ri2, '2026-11-26') || {}).selisih === -20000 && tp.laci === 500000 && tp.dipasangPada === '2026-11-26T16:00:00.000Z', JSON.stringify([Ri2.tolak, dokT(Ri2), tp]));
  // (j) penanda aturan susulan: catatan berjam sumber "baru" (slip / tagihan / kedatangan) 23:10 sesudah tutup 22:00 yang ditulis SEBELUM paket ini = dimuat tutup itu
  pasok('pengaturan', []);
  var kj = { tanggal: '2026-11-24', jam: '23:10', sumberJam: 'baru', nama: 'catatan ini' };
  pasok('tutupHari', [td('2026-11-24', '22:00', 100000, { aturanSusulan: undefined }), td('2026-11-25', '22:00', 0)]);
  var Kj = wtSusunKoreksi(kj, { laci: 100000 }, { batal: 'x', geser: -100000, arah: 'batal' }, 'koreksiBatal', W.kini);
  pasok('tutupHari', [td('2026-11-24', '22:00', 100000), td('2026-11-25', '22:00', 0)]);
  var Kj2 = wtSusunKoreksi(kj, { laci: 100000 }, { batal: 'x', geser: -100000, arah: 'batal' }, 'koreksiBatal', W.kini);
  ok('JI-1 (j) tutup 24 Nov tanpa aturanSusulan: catatan "baru" 23:10 dimuat tutup itu (100.000 → 0), tutup 25 Nov tidak digeser; dengan aturanSusulan 2 = tutup 25 Nov', Kj.tutup && Kj.tutup.tanggal === '2026-11-24' && Kj.dokumen.length === 1 && Kj.dokumen[0].data.selisih === 0
    && Kj2.tutup && Kj2.tutup.tanggal === '2026-11-25' && Kj2.dokumen[0].data.selisih === -100000, JSON.stringify([Kj.tutup, Kj2.tutup]));
  // (k) bentuk dokumen DATA TOKO 22 Nov (sebelum paket ini: dariTablet TANPA tglTulis, tanpa aturanSusulan): laci dihitung di tablet 23 Nov 02:35, owner tutup 02:38.
  //     Semua catatan 22 Nov sudah ada di hitungan itu — nota 22 Nov 15:00 dibatalkan = selisih 22 Nov dibetulkan, BUKAN jendela tablet (laci dibawa ke besok jadi
  //     minus, tutup 23 Nov dapat lebih palsu). Hari tulis hitungan dibaca dari jamnya (sebelum 12 siang = besoknya); hitungan 23:46 tetap hari itu.
  terapkanKeCache([jl(70010, 'ja10', '2026-11-22', '15:00', 'Tunai', 100000)]); pasok('pengaturan', []);
  var t22k = { id: '2026-11-22', tanggal: '2026-11-22', jam: '02:38', selisih: -100000, selisihLaci: -100000, kasSeharusnya: 1000000, kasFisikLaci: 900000, kasAwalBesokLaci: 900000, sistemBaru: true,
    titik: { laci: 900000, brankas: 0, rekening: 0, amplop: 0 }, dariTablet: { id: 'hl-k', oleh: 'Penjaga', jam: '02:35', hitung: 900000, sesudah: 0, amankan: 0 } };
  pasok('tutupHari', [t22k, { id: '2026-11-23', tanggal: '2026-11-23', jam: '23:00', selisih: 0, selisihLaci: 0, kasSeharusnya: 800000, kasFisikLaci: 800000, sistemBaru: true }]);
  var Rk = bnSusun({ trxId: 'ja10' }, 'uji coba', W); var tk22 = cari(Rk, '2026-11-22') || {}; var akK = ak({ trxId: 'ja10' });
  ok('JI-1 (k) dokumen lama 22 Nov (hitung tablet 02:35 = 23 Nov dini hari, tanpa tglTulis): nota 22 Nov 15:00 membetulkan selisih 22 Nov −100.000 → pas; laci saat ditutup & dibawa ke besok TETAP; tutup 23 Nov tidak disentuh',
    !Rk.tolak && tk22.selisih === 0 && tk22.selisihLaci === 0 && tk22.kasSeharusnya === 900000 && tk22.kasFisikLaci === 900000 && tk22.kasAwalBesokLaci === 900000 && tk22.titik.laci === 900000
    && !cari(Rk, '2026-11-23') && !tk22.koreksiBatalNota[0].jendela && !/dihitung di tablet/.test(akK) && /dibetulkan kurang Rp100\.000 → pas/.test(akK), JSON.stringify([Rk.tolak, tk22, cari(Rk, '2026-11-23'), akK]));
  pasok('tutupHari', [{ id: '2026-11-23', tanggal: '2026-11-23', jam: '00:01', selisih: -1000, selisihLaci: -1000, kasSeharusnya: 1000000, kasFisikLaci: 999000, kasAwalBesokLaci: 999000, sistemBaru: true,
    dariTablet: { id: 'hl-k2', oleh: 'Penjaga', jam: '23:46', hitung: 999000, sesudah: 0, amankan: 0 } }]);
  var Kk = wtSusunKoreksi({ tanggal: '2026-11-23', jam: '23:50', sumberJam: 'lama', nama: 'catatan ini' }, { laci: 50000 }, { batal: 'y', geser: -50000, arah: 'batal' }, 'koreksiBatal', W.kini);
  ok('JI-1 (k) dokumen lama 23 Nov (hitung tablet 23:46 = hari itu, tanpa tglTulis, tutup 00:01): catatan 23:50 tetap jendela tablet — selisih tetap, laci dibawa ke besok +50.000',
    Kk.lewat.length === 1 && !Kk.tutup && Kk.dokumen.length === 1 && Kk.dokumen[0].data.selisih === -1000 && Kk.dokumen[0].data.kasAwalBesokLaci === 1049000, JSON.stringify([Kk.tutup, Kk.lewat, Kk.akibat]));
  pasok('tutupHari', simpanT); pasok('pengaturan', simpanP); pasok('penjualan', simpanJ); pasok('retur', simpanR);
})();

// ================= paket A (JI-2): karcis yang DIRINCI, DIPERBAIKI, atau rinciannya DITARIK BALIK sesudah harinya ditutup — penyusun koreksi bersama, angka kotak pasir =================
(function () {
  var nId = 0; var W = { tanggal: '2026-12-01', jam: '10:00', kini: '2026-12-01T03:00:00.000Z', idUnik: function () { nId += 1; return 7300000 + nId; } };
  var simpanT = ambilTutupHari().slice(); var simpanP = (cacheMentah('pengaturan') || []).slice(); var simpanJ = (cacheMentah('penjualan') || []).slice(); var simpanM = (cacheMentah('piutang') || []).slice(); var simpanL = (cacheMentah('bahanLiteran') || []).slice();
  var kc = function (id, tgl, jam, cara, n, lain) { return { koleksi: 'penjualan', data: Object.assign({ id: id, tanggal: tgl, jam: jam, caraBayar: cara, jenis: 'kasir_darurat_nominal', namaProduk: '(tidak tercatat — kasir darurat)', hargaTotal: n, grupNota: id, oleh: '(darurat tanpa nama)', perangkat: 'd-contoh' }, lain || {}) }; };
  var td = function (tgl, jam, sel, x) { return Object.assign({ id: tgl, tanggal: tgl, jam: jam, selisih: sel, selisihLaci: sel, kasSeharusnya: 1000000, kasFisikLaci: 1000000 + sel, sistemBaru: true, aturanSusulan: 2 }, x || {}); };
  var dokT = function (R) { return (R.dokumen || []).filter(function (d) { return d.koleksi === 'tutupHari'; }).map(function (d) { return d.data; }); };
  var t0 = function (R) { return dokT(R)[0] || {}; };
  var terapR = function (R) { terapkanKeCache((R.dokumen || []).concat((R.hapus || []).map(function (h) { return { koleksi: h.koleksi, hapus: h.id }; }))); };
  var J = JSON.stringify; var TUTUP = function () { pasok('tutupHari', [td('2026-11-26', '05:24', 10000)]); };
  terapkanKeCache([kc(71001, '2026-11-26', '20:00', 'Tunai', 710000), kc(71002, '2026-11-26', '20:30', 'Tunai', 700000), kc(71003, '2026-11-26', '20:40', 'Tunai', 72000)]);
  // tutup 26 Nov jam 05:24 (= 27 Nov dini hari), selisih laci +10.000 (uang yang sungguh masuk karcis 71001 = 720.000, tablet mengetik 710.000)
  TUTUP(); pasok('pengaturan', []);
  var mulai = function (id, nUnit, x) { terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') })); terap(ikatKarcis(s, String(id), s.sekarang));
    if (nUnit) { terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: String(nUnit) }); terap(masukkan(s)); } if (x) terap(x); };
  var nominal = function (v, alasan) { terap(bukaNominalKarcis(s, v)); terap({ karcis: ketikNominalKarcis(s, 'alasan', alasan) }); };
  // (R1) nominal dibetulkan 710.000 → 720.000: laci seharusnya malam itu +10.000 → selisih +10.000 → pas
  mulai(71001, 10); nominal('720000', 'salah ketik di tablet'); var R1 = susunRinciDokumen(s, W); var d1 = t0(R1);
  ok('JI-2 rinci: nominal karcis Tunai 710.000 → 720.000 di hari yang ditutup 05:24 (27 Nov dini hari) → tutupHari ikut kiriman: selisih +10.000 → 0, laci seharusnya +10.000, hitungan fisik tetap, jejak koreksiKarcis {karcisId, jenis rinci, geser −10.000}; kabar menyebutnya',
    !R1.tolak && dokT(R1).length === 1 && d1.selisih === 0 && d1.selisihLaci === 0 && d1.kasSeharusnya === 1010000 && d1.kasFisikLaci === 1010000 && !!d1.koreksiKarcis && d1.koreksiKarcis[0].karcisId === '71001' && d1.koreksiKarcis[0].jenis === 'rinci'
    && d1.koreksiKarcis[0].geser === -10000 && d1.koreksiKarcis[0].tanggalTutup === '2026-11-26' && d1.koreksiKarcis[0].jamTutup === '05:24' && /jam 05:24 \(27 Nov dini hari\): selisih laci malam itu dibetulkan lebih Rp10\.000 → pas/.test(R1.ringkas), J([R1.tolak, d1, R1.ringkas]));
  ok('JI-2 rinci: dokumen koreksi ikut kiriman sebelum butuhGet dihitung (tutupHari paling belakang, sesudah karcis asli)', !R1.tolak && R1.dokumen[R1.dokumen.length - 1].koleksi === 'tutupHari' && R1.dokumen[R1.dokumen.length - 2].data.id === 71001, J((R1.dokumen || []).map(function (d) { return d.koleksi; })));
  // (R2) nominal TURUN 710.000 → 648.000: selisih naik +62.000
  mulai(71001, 9); nominal('648000', 'salah ketik di tablet'); var R2 = susunRinciDokumen(s, W); var d2 = t0(R2);
  ok('JI-2 rinci: nominal turun 710.000 → 648.000 → selisih +10.000 → +72.000, laci seharusnya −62.000', !R2.tolak && d2.selisih === 72000 && d2.kasSeharusnya === 938000 && (d2.koreksiKarcis || [{}])[0].geser === 62000, J([R2.tolak, d2]));
  // (R3) cara Tunai → QRIS tanpa ubah nominal: seluruh 710.000 pindah ke rekening
  mulai(71001, 9, { cara: 'QRIS' }); var R3 = susunRinciDokumen(s, W); var d3 = t0(R3);
  ok('JI-2 rinci: cara Tunai → QRIS tanpa ubah nominal (sisa 62.000 tetap karcis QRIS) → selisih +10.000 → +720.000', !R3.tolak && d3.selisih === 720000 && d3.kasSeharusnya === 290000 && (d3.koreksiKarcis || [{}])[0].geser === 710000, J([R3.tolak, d3]));
  // (R4) sisa jadi bon, nominal tetap: uang yang masuk tetap 700.000 tunai (pelunasan saat beli) → tanpa koreksi
  mulai(71002, 10, { pelanggan: 'Bon Karcis' }); terap(pilihSisaBon(s, true)); var R4 = susunRinciDokumen(s, W);
  ok('JI-2 rinci: barang 720.000, karcis Tunai 700.000, sisa 20.000 jadi bon (nominal tetap) → uang laci sama → TANPA tutupHari', !R4.tolak && !dokT(R4).length && R4.dokumen.some(function (d) { return d.koleksi === 'piutangMutasi' && d.data.nominal === 700000; }), J([R4.tolak, dokT(R4)]));
  // (P1) perbaikan Tunai → Kredit (bernama): uang laci 710.000 hilang dari malam itu
  mulai(71001, 0, { cara: 'Kredit', pelanggan: 'Bon Karcis' }); var P1 = susunPerbaikanKarcis(s, W); var dp = t0(P1);
  ok('JI-2 perbaikan: karcis Tunai 710.000 jadi bon (Kredit, bernama) → selisih +10.000 → +720.000, jejak jenis perbaikan; kabar menyebutnya', !P1.tolak && P1.dokumen.length === 3 && dp.selisih === 720000 && (dp.koreksiKarcis || [{}])[0].jenis === 'perbaikan'
    && /dibetulkan lebih Rp10\.000 → lebih Rp720\.000/.test(P1.patch.kabar), J([P1.tolak, dp, P1.patch && P1.patch.kabar]));
  // (U1) tarik balik rincian bernominal dibetulkan: koreksi balik
  terapR(R1); var U1 = susunUrungRinci(R1.rinci, W); var du = t0(U1);
  ok('JI-2 tarik balik: rincian 720.000 (nominal dibetulkan) ditarik → karcis kembali 710.000 → selisih 0 → +10.000 (koreksi balik), jejak jenis urung; kabar menyebutnya',
    !U1.tolak && dokT(U1).length === 1 && du.selisih === 10000 && du.kasSeharusnya === 1000000 && (du.koreksiKarcis || []).length === 2 && du.koreksiKarcis[1].jenis === 'urung' && du.koreksiKarcis[1].geser === 10000 && /dibetulkan pas → lebih Rp10\.000/.test(U1.patch.kabar), J([U1.tolak, du, U1.patch && U1.patch.kabar]));
  terapR(U1);
  // Riwayat › Batalkan jalur rinci (bnPeriksa + bnSusun): kalimat & dokumen dari penyusun yang SAMA
  TUTUP(); mulai(71001, 10); nominal('720000', 'salah ketik di tablet'); var R1b = susunRinciDokumen(s, W); terapR(R1b);
  var gN = R1b.rinci.grupNota; var Pr = bnPeriksa({ grupNota: gN }); var Br = bnSusun({ grupNota: gN }, 'uji coba', W); var Ur = susunUrungRinci({ grupNota: gN, asliId: 71001 }, W);
  ok('JI-2 Riwayat › Batalkan jalur rinci: lembar konfirmasi menyebut koreksi tutup hari (pas → lebih 10.000); bnSusun = dokumen tutupHari susunUrungRinci', !Pr.tolak && Pr.jalur === 'rinci' && Pr.akibat.some(function (x) { return /selisih laci malam itu dibetulkan pas → lebih Rp10\.000/.test(x); }) && !Br.tolak
    && dokT(Br).length === 1 && J(dokT(Br)) === J(dokT(Ur)), J([Pr.tolak || Pr.akibat, dokT(Br), dokT(Ur)]));
  terapR(Ur);
  // (U2) tarik balik rincian biasa (nilai sama): tanpa tutupHari
  TUTUP(); mulai(71003, 1); var R5 = susunRinciDokumen(s, W); terapR(R5); var U2 = susunUrungRinci(R5.rinci, W);
  ok('JI-2 tarik balik: rincian biasa Tunai 72.000 = barang 72.000 → uang laci sama → TANPA tutupHari (rinci & tarik balik)', !R5.tolak && !dokT(R5).length && !U2.tolak && !dokT(U2).length, J([dokT(R5), dokT(U2)]));
  terapR(U2);
  // (U3) pelunasan saat beli yang dicabut: tempatnya menurut aturan saldo per tempat (kolom dari menang), bukan cara bayar saja
  mulai(71002, 10, { pelanggan: 'Bon Karcis' }); terap(pilihSisaBon(s, true)); var R6 = susunRinciDokumen(s, W); terapR(R6);
  var U3a = susunUrungRinci(R6.rinci, W); var byr = R6.dokumen.find(function (d) { return d.koleksi === 'piutangMutasi'; }).data;
  terapkanKeCache([{ koleksi: 'piutangMutasi', data: Object.assign({}, byr, { dari: 'brankas' }) }]); var U3b = susunUrungRinci(R6.rinci, W); var d3b = t0(U3b);
  ok('JI-2 tarik balik sisa jadi bon: pelunasan Tunai di laci → tanpa koreksi; pelunasan yang sama bertanda dari brankas → laci karcis 700.000 kembali, selisih +10.000 → −690.000', !U3a.tolak && !dokT(U3a).length && !U3b.tolak && d3b.selisih === -690000 && (d3b.koreksiKarcis || [{}])[0].geser === -700000, J([dokT(U3a), d3b]));
  terapkanKeCache([{ koleksi: 'piutangMutasi', data: byr }]); terapR(U3a);
  // (U4) tarik balik BERTAHAP (Agustus, > 18 pemeriksaan kunci): tutupHari ikut kelompok TERAKHIR bersama karcis asli
  var grB = []; var kB = []; for (var q = 0; q < 12; q++) { var rid = 72100 + q * 10; grB.push({ koleksi: 'penjualan', data: { id: rid, tanggal: '2026-08-25', jam: '19:00', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 1, totalKg: 0.82, kemasanLiteran: 'paperbag5l', jumlahKemasanLiteranDipakai: 1, hargaTotal: 15000, hppTotalSaatJual: 11000, grupNota: 'grB', asalDarurat: true, rinciDari: 72001, koreksiDari: 72001, dirinciPada: '2026-09-02T02:00:00.000Z' } });
    kB.push({ koleksi: 'stokBahanLiteran', data: { id: rid + 1, tipe: 'pakai', jenis: 'paperbag5l', jumlah: 1, hargaTotal: 0, tanggal: '2026-08-25' } }); }
  terapkanKeCache(grB.concat(kB, [kc(72001, '2026-08-25', '19:00', 'Tunai', 168000, { dikoreksiOleh: 72100, nominalDibetulkan: 180000, alasanNominal: 'salah ketik' })]));
  pasok('tutupHari', [td('2026-08-25', '21:00', 0)]);
  var U4 = susunUrungRinci({ grupNota: 'grB', asliId: 72001 }, W); var akhir = U4.kelompok ? U4.kelompok[U4.kelompok.length - 1] : null;
  ok('JI-2 tarik balik bertahap (Agustus, 12 baris + 12 kantong): tutupHari hanya di kelompok TERAKHIR bersama karcis asli; selisih 0 → +12.000',
    !U4.tolak && !!akhir && akhir.dokumen.some(function (d) { return d.koleksi === 'tutupHari' && d.data.selisih === 12000; }) && akhir.dokumen.some(function (d) { return d.data.id === 72001; })
    && U4.kelompok.slice(0, -1).every(function (k) { return !k.dokumen.some(function (d) { return d.koleksi === 'tutupHari'; }); }), J([U4.tolak, U4.kelompok && U4.kelompok.map(function (k) { return k.dokumen.map(function (d) { return d.koleksi + ':' + d.data.id; }); })]));
  // Riwayat › Batalkan jalur karcis: lembar konfirmasi menyebut koreksi; bnSusun = dokumen susunBatalKarcis
  TUTUP(); var Pk = bnPeriksa({ grupNota: 71003 }); var Bk = bnSusun({ grupNota: 71003 }, 'salah ketik', W); var Sk = susunBatalKarcis(71003, 'salah ketik', W);
  ok('JI-2 Riwayat › Batalkan jalur karcis: akibat menyebut selisih +10.000 → +82.000; bnSusun = dokumen tutupHari susunBatalKarcis', !Pk.tolak && Pk.jalur === 'karcis' && Pk.akibat.some(function (x) { return /dibetulkan lebih Rp10\.000 → lebih Rp82\.000/.test(x); })
    && !Bk.tolak && dokT(Bk).length === 1 && J(dokT(Bk)) === J(dokT(Sk)) && t0(Sk).selisih === 82000 && t0(Sk).koreksiKarcis[0].jenis === 'batal', J([Pk.tolak || Pk.akibat, dokT(Bk), dokT(Sk)]));
  pasok('tutupHari', simpanT); pasok('pengaturan', simpanP); pasok('penjualan', simpanJ); pasok('piutangMutasi', simpanM); pasok('stokBahanLiteran', simpanL);
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
})();

// ================= owner 24 Nov 2026: GANTI PEMBELI SATU NOTA (ganti-pembeli-logika.js) — "gua ada salah catat" =================
(function () {
  var W = { tanggal: '2026-09-19', jam: '10:00', kini: '2026-09-19T03:00:00.000Z', idUnik: function () { return 'gp' + Math.random(); } };
  var jl = function (id, trx, tgl, jam, cara, n, x) { return { koleksi: 'penjualan', data: Object.assign({ id: id, trxId: trx, tanggal: tgl, jam: jam, caraBayar: cara, jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: n, hppTotalSaatJual: 1 }, x || {}) }; };
  var sisa = function (nm) { var r = hitungPiutang().find(function (x) { return x.kunci === kunciPelanggan(nm); }); return r ? Math.round(r.sisa) : 0; };
  var terapR = function (R) { terapkanKeCache(R.dokumen || []); };
  terapkanKeCache([
    jl(60011, 'tgp1', '2026-09-19', '09:00', 'Tunai', 70000, { namaPelanggan: 'Salah Orang' }),
    jl(60021, 'tgp2', '2026-09-19', '09:10', 'Kredit', 100000, { namaPelanggan: 'Bon Salah' }),
    { koleksi: 'piutangMutasi', data: { id: 60022, tipe: 'bayar', namaPelanggan: 'Bon Salah', nominal: 30000, tanggal: '2026-09-19', jam: '09:10', caraBayar: 'Tunai', notaTrxId: 'tgp2' } },
    jl(60031, 'tgp3', '2026-09-15', '09:00', 'Kredit', 50000, { namaPelanggan: 'Sudah Bayar' }),
    { koleksi: 'piutangMutasi', data: { id: 60032, tipe: 'bayar', namaPelanggan: 'Sudah Bayar', nominal: 50000, tanggal: '2026-09-18', jam: '12:00', caraBayar: 'Tunai' } },
    jl(60041, 'tgp4', '2026-09-15', '11:00', 'Tunai', 65000, { namaPelanggan: 'Retur Orang' }),
    { koleksi: 'retur', data: { id: 60042, tanggal: '2026-09-16', jam: '10:00', notaAsalId: 60041, nominalRefund: 65000, jenisAsal: 'kemasan' } },
    jl(60051, 'tgp5', '2026-08-20', '09:00', 'Tunai', 65000, { namaPelanggan: 'Agustus Orang' })]);
  var P1 = gpPeriksa({ trxId: 'tgp1' }, 'Orang Benar');
  ok('GP: nota tunai → akibat menyebut nama lama & baru, rupiah/stok/uang tidak berubah', !P1.tolak && P1.akibat.some(function (t) { return /atas nama "Orang Benar" — dulu "Salah Orang"/.test(t); }) && P1.akibat.some(function (t) { return /tidak berubah/.test(t); }), JSON.stringify(P1.tolak || P1.akibat));
  ok('GP: alasan WAJIB', /alasannya/.test(gpSusun({ trxId: 'tgp1' }, 'Orang Benar', ' x ', W).tolak || ''));
  var R1 = gpSusun({ trxId: 'tgp1' }, 'Orang Benar', 'salah orang', W); var d1 = R1.dokumen && R1.dokumen[0].data;
  ok('GP: baris ditulis ulang: namaPelanggan baru, namaSebelum lama, jejak alasan; rupiah sama', !R1.tolak && R1.dokumen.length === 1 && d1.namaPelanggan === 'Orang Benar' && d1.namaSebelum === 'Salah Orang' && d1.gantiPembeliAlasan === 'salah orang' && d1.hargaTotal === 70000 && !R1.hapus, JSON.stringify(R1.tolak || d1));
  terapR(R1);
  ok('GP: sesudahnya nama yang persis sama ditolak ("sudah"); beda huruf besar saja boleh (membetulkan ejaan)', /sudah "Orang Benar"/.test(gpPeriksa({ trxId: 'tgp1' }, 'Orang  Benar ').tolak || '') && !gpPeriksa({ trxId: 'tgp1' }, 'orang benar').tolak);
  // nota bon dibayar sebagian saat beli → bon 70.000 pindah, pelunasan saat beli ikut pindah nama
  var a0 = sisa('Bon Salah'), b0 = sisa('Bon Benar');
  var R2 = gpSusun({ trxId: 'tgp2' }, 'Bon Benar', 'salah orang', W);
  ok('GP: nota bon → baris + pelunasan saat beli (60022) ikut pindah nama', !R2.tolak && R2.dokumen.length === 2 && R2.dokumen.some(function (d) { return d.koleksi === 'piutangMutasi' && d.data.id === 60022 && d.data.namaPelanggan === 'Bon Benar' && d.data.namaSebelum === 'Bon Salah'; }), JSON.stringify(R2.tolak || R2.dokumen.map(function (d) { return d.koleksi; })));
  terapR(R2);
  ok('GP: bon pindah tepat 70.000 (Bon Salah 70.000 → 0, Bon Benar 0 → 70.000)', a0 === 70000 && sisa('Bon Salah') === 0 && b0 === 0 && sisa('Bon Benar') === 70000, JSON.stringify([a0, sisa('Bon Salah'), b0, sisa('Bon Benar')]));
  ok('GP: nota bon tanpa nama baru ditolak', /wajib punya nama/.test(gpPeriksa({ trxId: 'tgp2' }, '').tolak || ''));
  ok('GP: bon yang sudah dibayar lewat pelunasan terpisah ditolak (bon lama jadi minus)', /sudah ikut dibayar lewat pelunasan terpisah/.test(gpPeriksa({ trxId: 'tgp3' }, 'Orang Lain').tolak || ''), gpPeriksa({ trxId: 'tgp3' }, 'Orang Lain').tolak);
  ok('GP: nota yang barangnya sudah diretur ditolak', /sudah diretur/.test(gpPeriksa({ trxId: 'tgp4' }, 'Orang Lain').tolak || ''));
  ok('GP: nota tunai boleh jadi TANPA NAMA', !gpPeriksa({ trxId: 'tgp1' }, '').tolak && gpSusun({ trxId: 'tgp1' }, '', 'salah ketik', W).dokumen[0].data.namaPelanggan === '');
  ok('GP: nota pesanan ditolak (tbn7 jadi dari pesanan)', /pesanan/.test(gpPeriksa({ trxId: 'tbn7' }, 'Orang Lain').tolak || ''), gpPeriksa({ trxId: 'tbn7' }, 'Orang Lain').tolak);
  terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'kunciPeriode', sampaiBulan: '2026-08', riwayat: [] } }]);
  ok('GP: nota bulan TERKUNCI ditolak', /dikunci|terkunci/i.test(gpPeriksa({ trxId: 'tgp5' }, 'Orang Lain').tolak || ''), gpPeriksa({ trxId: 'tgp5' }, 'Orang Lain').tolak);
  terapkanKeCache([{ koleksi: 'aturanToko', hapus: 'kunciPeriode' }]);
  ok('GP: nota yang sudah dibatalkan ditolak (tbn1)', /dibatalkan/.test(gpPeriksa({ trxId: 'tbn1' }, 'Orang Lain').tolak || ''));
})();

// ================= owner 17 Nov 2026 (butir 5): BERAT 1 LITER diatur owner dari layar =================
(function () {
  terap(Object.assign(keadaanAwal(), { sekarang: new Date('2026-09-19T10:00:00') }));
  var A0 = aturWadah(); var dasar = { penuhKg: String(A0.penuhKg), puncakKg: String(A0.puncakKg), isiUlangKg: String(A0.isiUlangKg), takarKg: String(A0.takarKg), daftar: A0.daftar, resep: A0.resep };
  ok('KL: tanpa setelan = angka lama: bawaan 0,82, Ketan Putih 0,815', kgPerLiter('Angsa') === 0.82 && kgPerLiter('Ketan Putih') === 0.815 && kgPerLiterBawaan() === 0.82, JSON.stringify([kgPerLiter('Angsa'), kgPerLiter('Ketan Putih')]));
  ok('KL: 1,8 DITOLAK dengan kalimat "satu TAKAR (serok), bukan satu liter"', /satu TAKAR \(serok\), bukan satu liter/.test(susunAturWadah(Object.assign({}, dasar, { kgPerLiter: { bawaan: '1,8', merek: {} } }), W).tolak || ''));
  ok('KL: 0,3 DITOLAK (di luar 0,5–1,2 kg)', /harus 0,5–1,2 kg/.test(susunAturWadah(Object.assign({}, dasar, { kgPerLiter: { bawaan: '', merek: { Angsa: '0,3' } } }), W).tolak || ''));
  ok('KL: ketikan 0,815 terbaca 0,815 (tiga angka di belakang koma, tidak dibulatkan ke 0,82)', kglBaca('0,815', 'x').n === 0.815 && kglBaca('', 'x').kosong === true);
  var R = susunAturWadah(Object.assign({}, dasar, { kgPerLiter: { bawaan: '0,8', merek: { Angsa: '0,85', 'IR64 Apex': '' } } }), W); var d = R.dokumen ? R.dokumen[0].data : {};
  ok('KL: simpan → dokumen atur wadah membawa kgPerLiter { bawaan 0,8, merek { Angsa 0,85 } } (kosong tidak disimpan); kabar menyebutnya', !R.tolak && d.kgPerLiter && d.kgPerLiter.bawaan === 0.8 && d.kgPerLiter.merek.Angsa === 0.85 && !('IR64 Apex' in d.kgPerLiter.merek) && /1 liter 0,8 kg \(Angsa 0,85\)/.test(R.patch.kabar), JSON.stringify(R.tolak || [d.kgPerLiter, R.patch && R.patch.kabar]));
  terapkanKeCache(R.dokumen);
  ok('KL: sesudahnya Angsa 0,85 · merek lain 0,8 · Ketan Putih TETAP 0,815 (angka khusus mesin) · harga tingkat ikut (htKgBarang)', kgPerLiter('Angsa') === 0.85 && kgPerLiter('IR64 Apex') === 0.8 && kgPerLiter('Ketan Putih') === 0.815 && htKgBarang('literan|Angsa') === 0.85 && wbRasio('Angsa') === 0.85, JSON.stringify([kgPerLiter('Angsa'), kgPerLiter('IR64 Apex'), htKgBarang('literan|Angsa')]));
  var c = chip('literan', 'Angsa'); terap(ketukChip(s, c)); terap({ ketik: '10' }); terap(masukkan(s)); var b = s.keranjang[s.keranjang.length - 1];
  ok('KL: jualan SESUDAHNYA memakai berat baru: chip Angsa rasio 0,85, 10 L = 8,5 kg di baris nota', c && c.rasio === 0.85 && b && b.trx && Math.abs(b.trx.totalKg - 8.5) < 0.001, JSON.stringify([c && c.rasio, b && b.trx && b.trx.totalKg]));
  var R2 = susunAturWadah(dasar, W); terapkanKeCache(R2.dokumen);
  ok('KL: simpan aturan wadah TANPA isian berat liter membawa setelan sekarang utuh (tidak hilang diam-diam)', R2.dokumen[0].data.kgPerLiter && R2.dokumen[0].data.kgPerLiter.merek.Angsa === 0.85 && kgPerLiter('Angsa') === 0.85, JSON.stringify(R2.dokumen[0].data.kgPerLiter));
  var R3 = susunAturWadah(Object.assign({}, dasar, { kgPerLiter: { bawaan: '', merek: {} } }), W); terapkanKeCache(R3.dokumen);
  ok('KL: semua dikosongkan → kembali ke angka lama 0,82', kgPerLiter('Angsa') === 0.82 && kgPerLiterBawaan() === 0.82);
})();

// ================= owner 17 Nov 2026 (butir 3): STRUK PROFESIONAL — kepala berlabel, nomor nota, subtotal saat ada potongan, logo bersama =================
(function () {
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'sp1', trxId: '1790999123456', tanggal: '2026-09-19', jam: '14:05', caraBayar: 'Tunai', namaPelanggan: 'Bu Struk', oleh: 'Owner', dilayaniOleh: 'Karyawan Uji', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 2, totalKg: 10, hargaTotal: 140500, potonganTransaksi: 4000, pembulatan: 500, hppTotalSaatJual: 120000 } }]);
  var n = notaDari({ trxId: '1790999123456' }); var st = susunStruk(n, stAtur(), null); var k = st.kertas.map(function (t) { return t.trim(); });
  ok('ST: kepala berurutan — kop · garis · "Nota No. 123456" · hari-tanggal-jam · "Pembeli: Bu Struk" · "Dilayani: Karyawan Uji"', k[0] === 'TOKO BERAS M.IQBAL' && /^-+$/.test(k[1]) && k[2] === 'Nota No. 123456' && /Sabtu, 19 Sep 2026 · 14:05/.test(k[3]) && k[4] === 'Pembeli: Bu Struk' && k[5] === 'Dilayani: Karyawan Uji', JSON.stringify(k.slice(0, 7)));
  ok('ST: ada potongan → "Subtotal" (= total + potongan − pembulatan) tepat sebelum "Potongan"; TOTAL tetap jumlah hargaTotal', k.some(function (t) { return /^Subtotal\s+Rp144\.000$/.test(t); }) && k.indexOf(k.find(function (t) { return /^Subtotal/.test(t); })) + 1 === k.indexOf(k.find(function (t) { return /^Potongan/.test(t); })) && k.some(function (t) { return /^TOTAL\s+Rp140\.500$/.test(t); }), JSON.stringify(k));
  ok('ST: kepala TIDAK berangka kanan (Pusat Dokumen hanya mengambil baris berangka) — Nota No./Pembeli/Dilayani tanpa kanan', st.garis.filter(function (g) { return /^(Nota No\.|Pembeli:|Dilayani:)/.test(g.kiri || ''); }).every(function (g) { return !g.kanan; }), JSON.stringify(st.garis.slice(0, 8)));
  ok('ST: logo toko bawaan disertakan (setelan bersama), bisa dimatikan per struk; stNoNota = 6 angka terakhir', st.logo === true && susunStruk(n, stAtur(), { sertakan: { logo: false } }).logo === false && stNoNota({ trxId: 'T-17909' }) === '17909' && stNoNota({}) === '');
  terapkanKeCache([{ koleksi: 'penjualan', hapus: 'sp1' }]);
})();

// ================= owner 17 Nov 2026 (butir 3): gaya SERTIFIKAT — model gambar dari garis susunStruk (isi sama, cuma dikelompokkan) =================
(function () {
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'sf1', trxId: '1790999654321', tanggal: '2026-09-19', jam: '14:05', caraBayar: 'Tunai', namaPelanggan: 'Bu Sertifikat', oleh: 'Owner', dilayaniOleh: 'Karyawan Uji', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 2, totalKg: 10, hargaTotal: 140500, potonganTransaksi: 4000, pembulatan: 500, hppTotalSaatJual: 120000, uangDiterima: 150000, kembalian: 9500 } },
    { koleksi: 'penjualan', data: { id: 'sf2', trxId: '1790999654321', tanggal: '2026-09-19', jam: '14:05', caraBayar: 'Tunai', namaPelanggan: 'Bu Sertifikat', oleh: 'Owner', dilayaniOleh: 'Karyawan Uji', jenis: 'repacking', merkSumber: 'Angsa', namaProduk: 'Angsa', totalKg: 2.5, hargaTotal: 33333, hppTotalSaatJual: 30000, uangDiterima: 150000, kembalian: 9500 } }]);
  var st = susunStruk(notaDari({ trxId: '1790999654321' }), stAtur(), null); var M = stModelSertifikat(st.garis);
  ok('SF: setiap baris struk (selain garis pemisah) bertanda jenis — tidak ada isi yang hilang dari gambar', st.garis.every(function (g) { return g.garis || !!g.jenis; }), JSON.stringify(st.garis.filter(function (g) { return !g.garis && !g.jenis; })));
  ok('SF: kop "TOKO BERAS M.IQBAL" dipecah → besar "M.IQBAL", kecil "TOKO BERAS"; Nº 654321, tanggal, pembeli, yang melayani', M.kopBesar === 'M.IQBAL' && M.kopKecil === 'TOKO BERAS' && M.no === '654321' && /Sabtu, 19 Sep 2026 · 14:05/.test(M.tanggal) && M.pembeli === 'Bu Sertifikat' && M.pelayan === 'Karyawan Uji', JSON.stringify(M));
  var b0 = M.barang[0], b1 = M.barang[1];
  ok('SF: barang berharga satuan bulat → jumlah pindah ke baris nama, rinciannya tanpa angka; barang tak bulat → angka di baris nama, rincian "2,5 kg"', M.barang.length === 2 && b0.nama === 'Kembang karung 5 kg' && b0.n === 'Rp144.000' && b0.rinci[0].teks === '2 karung × 72.000' && b0.rinci[0].n === '' && b1.n === 'Rp33.333' && b1.rinci[0].teks === '2,5 kg', JSON.stringify(M.barang));
  ok('SF: ringkasan Subtotal · Potongan · Pembulatan; TOTAL = st.total; pembayaran Bayar/Uang diterima/Kembali', M.ringkas.map(function (r) { return r.label; }).join('|') === 'Subtotal|Potongan|Pembulatan Rp500' && M.total === RP(st.total) && M.bayar.map(function (r) { return r.label; }).join('|') === 'Bayar: Tunai|Uang diterima|Kembali', JSON.stringify([M.ringkas, M.total, M.bayar]));
  var angkaGaris = st.garis.filter(function (g) { return !g.garis && g.kanan; }).map(function (g) { return g.kanan; }).sort().join('|');
  var angkaModel = [].concat(M.barang.map(function (b) { return b.n; }), [].concat.apply([], M.barang.map(function (b) { return b.rinci.map(function (r) { return r.n; }); })), M.ringkas.map(function (r) { return r.n; }), [M.total], M.bayar.map(function (r) { return r.n; })).filter(Boolean).sort().join('|');
  ok('SF: SEMUA angka struk teks ada di model gambar, tidak lebih tidak kurang', angkaGaris === angkaModel, angkaGaris + ' vs ' + angkaModel);
  var st2 = susunStruk(notaDari({ trxId: '1790999654321' }), stAtur(), { sertakan: { pelayan: false, kaki: false } }); var M2 = stModelSertifikat(st2.garis);
  ok('SF: pelayan & kaki dimatikan per struk → model tanpa tanda tangan & kaki', M2.pelayan === '' && M2.kaki === '' && M.kaki !== '', JSON.stringify([M2.pelayan, M2.kaki, M.kaki]));
  ok('SF: kop tanpa "TOKO BERAS" tetap utuh sebagai nama besar', stModelSertifikat([{ kiri: 'BERAS JAYA', kanan: '', jenis: 'kop' }]).kopBesar === 'BERAS JAYA' && stModelSertifikat([{ kiri: 'BERAS JAYA', kanan: '', jenis: 'kop' }]).kopKecil === '');
  var mb = stModelSertifikat(susunStruk(notaDari({ id: 's2' }), stAtur(), null).garis);
  ok('SF: nota BON → baris bon ("BON — …", "a.n. …") + sisa bon di pembayaran + tanggal saldo di catatan', mb.bon.length >= 2 && /^BON — /.test(mb.bon[0].teks) && mb.bon[0].tebal && mb.bayar.some(function (r) { return /^Sisa bon|^Kelebihan bayar/.test(r.label); }) && mb.catatan.some(function (c) { return /^per /.test(c.teks); }), JSON.stringify([mb.bon, mb.bayar, mb.catatan]));
  terapkanKeCache([{ koleksi: 'penjualan', hapus: 'sf1' }, { koleksi: 'penjualan', hapus: 'sf2' }]);
  // uji cetak owner 17 Nov di CPad: garis rambut Bodoni hilang → Rp44.000 tercetak seperti "Rp 11.000". Huruf berkontras tinggi wajib digores tepinya.
  ok('SF: huruf berkontras tinggi dipertebal — Bodoni ≥ 2,5 titik (80 mm) & ≥ 2 (58 mm), Cormorant ≥ 1,6, Cinzel ≥ 1; Jost (garis rata) tidak',
    stTebalHuruf('700 24px "Bodoni Moda", Didot, Georgia, serif', 1) >= 2.5 && stTebalHuruf('700 16px "Bodoni Moda", Didot, Georgia, serif', 384 / 576) >= 2 &&
    stTebalHuruf('italic 500 20px "Cormorant Garamond", Georgia, serif', 1) >= 1.6 && stTebalHuruf('italic 500 13px "Cormorant Garamond", Georgia, serif', 384 / 576) >= 1.6 &&
    stTebalHuruf('700 22px Cinzel, "Trajan Pro", Georgia, serif', 1) >= 1 && stTebalHuruf('500 22px Jost, "Helvetica Neue", Arial, sans-serif', 1) === 0,
    JSON.stringify([stTebalHuruf('700 24px "Bodoni Moda"', 1), stTebalHuruf('700 16px "Bodoni Moda"', 384 / 576), stTebalHuruf('italic 500 20px "Cormorant Garamond"', 1), stTebalHuruf('500 22px Jost', 1)]));
})();
// K2 · owner 18 Nov: layar tidak menyebut "DIBAYAR" — JADI NOTA + keadaan uang notanya (bon baru LUNAS sesudah dibayar). DI AKHIR: membayar lunas bon Deka.
ok('K2: label status data dibayar = JADI NOTA', STATUS_PESANAN.dibayar === 'JADI NOTA' && STATUS_PESANAN.diantar === 'DIANTAR');
mulaiNota(); var PS2 = { dokumen: [{ koleksi: 'pesanan', data: { id: W.idUnik(), tanggal: W.tanggal, jam: W.jam, namaPelanggan: 'Deka', isi: '1 Kembang 5', alamat: '', nilaiPerkiraan: 0, status: 'dipesan', trxIdJual: null, riwayatStatus: [{ status: 'dipesan', pada: W.kini }] } }] }; terapkanKeCache(PS2.dokumen); var ps2 = String(PS2.dokumen[0].data.id);
terap(ikatPesanan(s, ps2)); terap(ketukChip(s, chip('kemasan', 'Kembang|5'))); terap({ ketik: '1' }); terap(masukkan(s)); terap(pilihCara(s, 'Kredit')); terap({ pelanggan: 'Deka', kreditDibuka: true });
var R2 = simpanNota(s, W); ok('K2: nota bon untuk pesanan sah', !R2.tolak, R2.tolak);
ok('K2: ringkasan nota bon: "pesanan Deka JADI NOTA · bon — lunas setelah dibayar", tanpa kata DIBAYAR', !R2.tolak && /pesanan Deka JADI NOTA · bon — lunas setelah dibayar/.test(R2.nota.ringkas) && !/DIBAYAR/.test(R2.nota.ringkas), R2.nota && R2.nota.ringkas);
terapkanKeCache(R2.nota.dokumen); terap(R2.patch);
var tot2 = R2.nota.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).reduce(function (a, x) { return a + (x.data.hargaTotal || 0); }, 0);
var U2 = uangNotaPesanan(ambilPesananDoc(ps2), W.tanggal);
ok('K2: pesanan bon → BELUM lunas, sisa = nilai notanya, kata "BON — sisa"', !U2.lunas && U2.sisa === tot2 && /^BON — sisa Rp/.test(U2.kata) && U2.tanggal === W.tanggal, JSON.stringify([U2, tot2]));
var JN = daftarPesananJadiNota('', W.tanggal); var jnD = JN.find(function (o) { return o.id === ps2; }); var jnA = JN.find(function (o) { return o.id === String(psId); });
ok('K2: daftar "sudah jadi nota" memuat pesanan bon Deka (belum lunas); pesanan Bu Ani yang notanya dibatalkan TIDAK (kembali aktif)', !!jnD && !jnD.uang.lunas && !jnA, JSON.stringify(JN.map(function (o) { return [o.nama, o.uang.kata]; })));
var sisaDeka = hitungPiutang().find(function (r) { return r.kunci === 'deka'; }).sisa;
terapkanKeCache([{ koleksi: 'piutangMutasi', data: { id: 'byr-k2', tipe: 'bayar', namaPelanggan: 'Deka', nominal: sisaDeka, tanggal: W.tanggal, jam: '11:00', caraBayar: 'Tunai' } }]);
var U2b = uangNotaPesanan(ambilPesananDoc(ps2), W.tanggal);
ok('K2: sesudah bon Deka dibayar lunas → pesanan LUNAS', U2b.lunas && U2b.kata === 'LUNAS' && U2b.sisa === 0, JSON.stringify(U2b));
ok('K2: pesanan yang belum jadi nota → bukan lunas', !uangNotaPesanan({ status: 'diantar', trxIdJual: null }, W.tanggal).lunas);
// ==================== Tahap 6 (owner 25 Nov 2026): "50 kg hanya tampilan" — nota karung utuh memotong BERAT ASLI, karung kedatangan TERLAMA dulu ====================
// Tangan: buku "Timbang" = kedatangan 3 Sep 2 karung timbang sampel 99 kg (49,5 per karung, faktor 0,99) + kedatangan 4 Sep 3 karung timbang pas 150 kg = 249 kg.
var stokJ6 = function (m) { var x = hitungStokKarungPerMerk()[m]; return x ? Math.round(x.sisaKg * 1000) / 1000 : null; };
mulaiNota();
pasok('katalogHargaKarung', cacheMentah('hargaKarung').concat([{ id: 'hkT6', merk: 'Timbang', hargaPerKg: 15000 }]));
terapkanKeCache([{ koleksi: 'batchMasuk', data: { id: 'bT61', tanggal: '2026-09-03', jam: '08:00', pemasok: 'PEMASOK T', caraBayar: 'utang', biayaBongkar: 0, merkList: [
    { id: '1', merk: 'Timbang', satuan: 'karung', jumlahKarung: 2, beratKarung: 50, totalKg: 99, kgTerima: 99, hargaPerKg: 14000, subtotalHarga: 1400000, sampelKarung: 2, sampelKg: 99 }] } },
  { koleksi: 'batchMasuk', data: { id: 'bT62', tanggal: '2026-09-04', jam: '08:00', pemasok: 'PEMASOK T', caraBayar: 'utang', biayaBongkar: 0, merkList: [
    { id: '1', merk: 'Timbang', satuan: 'karung', jumlahKarung: 3, beratKarung: 50, totalKg: 150, kgTerima: 150, hargaPerKg: 14000, subtotalHarga: 2100000, timbangKg: 150 }] } }]);
var cT = chip('karung', 'Timbang', 50);
ok('Tahap 6 rak: buku Timbang 249 kg = 5 karung "50 kg" (2 × 49,5 + 3 × 50), BUKAN 4,5 (= 249 ÷ 50); harga per karung tetap 15.000 × 50 = Rp750.000', stokJ6('Timbang') === 249 && cT && cT.sisa === 5 && cT.harga === 750000 && cT.ukuran === '50 kg', JSON.stringify(cT && [cT.sisa, cT.harga, stokJ6('Timbang')]));
terap(ketukChip(s, cT)); terap({ ketik: '5' }); var pJ5 = masukkan(s); terap(pJ5);
ok('Tahap 6 langit-langit: 5 karung sekaligus BOLEH (berat asli 2 × 49,5 + 3 × 50 = 249 kg = seluruh buku); 5,5 ditolak', s.keranjang.length === 1 && s.keranjang[0].trx.totalKg === 249 && (mulaiNota(), terap(ketukChip(s, chip('karung', 'Timbang', 50))), terap({ ketik: '5,5' }), /bebas dijual sekarang 5 karung/.test(masukkan(s).kabar || '')), JSON.stringify([pJ5.kabar, s.keranjang.map(function (b) { return b.trx.totalKg; })]));
mulaiNota();
terap(Object.assign(returAwal(), { rtJenis: 'karung', rtBarang: 'Timbang|50', ketik: '1', rtAlasan: 'salah beli', rtKondisi: 'utuh', rtPenyelesaian: 'refund', rtNominal: '700000', rtYakin: true }));
var RTN6 = susunReturTanpaNota(s, W); var rtn6 = RTN6.dokumen ? RTN6.dokumen[0].data : {};
ok('Tahap 6 retur TANPA nota: 1 karung "50 kg" Timbang kembali = berat asli karung yang terakhir keluar dari depan buku (kedatangan 3 Sep, 49,5 kg), bukan 50', !RTN6.tolak && rtn6.totalKg === 49.5 && rtn6.jumlahKarung === 1 && rtn6.beratKarungAcuan === 50, JSON.stringify([RTN6.tolak, rtn6.totalKg]));
mulaiNota(); terap(returAwal());
terap(ketukChip(s, chip('karung', 'Timbang', 50))); terap({ ketik: '1' }); terap(masukkan(s)); terap(ketukChip(s, chip('karung', 'Timbang', 50))); terap({ ketik: '2' }); terap(masukkan(s));
ok('Tahap 6 keranjang: baris 1 = 1 karung 49,5 kg; baris 2 = 2 karung 49,5 + 50 = 99,5 kg (kedatangan terlama dulu, sesudah baris 1); label & harga tetap "50 kg" Rp750.000 per karung; chip tinggal 2',
  s.keranjang.length === 2 && s.keranjang[0].trx.totalKg === 49.5 && s.keranjang[1].trx.totalKg === 99.5 && s.keranjang[0].trx.beratKarungAcuan === 50 && /Timbang 50 kg/.test(s.keranjang[1].trx.label) && s.keranjang[1].trx.hargaTotal === 1500000 && chip('karung', 'Timbang', 50).sisa === 2,
  JSON.stringify(s.keranjang.map(function (b) { return [b.trx.totalKg, b.trx.label, b.trx.hargaTotal]; })));
terap({ uang: 2250000 }); var RJ6 = simpanNota(s, W); var dJ6 = RJ6.nota ? RJ6.nota.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; }).map(function (x) { return x.data; }) : [];
var modalT = 3500000 / 249;
ok('Tahap 6 nota tersimpan (tangan): dua baris karung totalKg 49,5 & 99,5 (berat asli), jumlahKarung 1 & 2, beratKarungAcuan 50; uang 750.000 + 1.500.000; modal (rata-rata 3,5 jt ÷ 249 kg) × kg asli',
  !RJ6.tolak && dJ6.length === 2 && dJ6[0].totalKg === 49.5 && dJ6[1].totalKg === 99.5 && dJ6[0].jumlahKarung === 1 && dJ6[1].jumlahKarung === 2 && dJ6[1].beratKarungAcuan === 50 && dJ6[0].hargaTotal === 750000 && dJ6[1].hargaTotal === 1500000
  && dJ6[0].hppTotalSaatJual === Math.round(modalT * 49.5) && dJ6[1].hppTotalSaatJual === Math.round(modalT * 99.5), JSON.stringify([RJ6.tolak, dJ6.map(function (d) { return [d.totalKg, d.jumlahKarung, d.hargaTotal, d.hppTotalSaatJual]; })]));
if (RJ6.nota) { terapkanKeCache(RJ6.nota.dokumen); terap(RJ6.patch); }
var RN6 = RJ6.nota ? susunRetur(Object.assign(returAwal(), { rtNotaId: dJ6[0].id, ketik: '49,5', rtAlasan: 'kualitas kurang', rtKondisi: 'utuh', rtPenyelesaian: 'refund' }), W) : { tolak: 'tanpa nota' };
var rn6 = RN6.dokumen ? RN6.dokumen.filter(function (x) { return x.koleksi === 'retur'; })[0].data : {};
ok('Tahap 6 retur DENGAN nota: nota 1 karung 49,5 kg dikembalikan 49,5 kg = 1 karung utuh (bukan 0,99), stok kembali 49,5 kg', !RN6.tolak && rn6.totalKg === 49.5 && rn6.jumlahKarung === 1 && rn6.beratKarungAcuan === 50, JSON.stringify([RN6.tolak, rn6.totalKg, rn6.jumlahKarung]));
ok('Tahap 6 sesudah nota (tangan): buku Timbang 249 − 149 = 100 kg = 2 karung kedatangan 4 Sep (50 kg asli); karung berikutnya 50 kg, setengah karung 25 kg', stokJ6('Timbang') === 100 && chip('karung', 'Timbang', 50).sisa === 2 && baKgKarung('Timbang', 50, 1, 0) === 50 && baKgKarung('Timbang', 50, 0.5, 0) === 25, JSON.stringify([stokJ6('Timbang'), chip('karung', 'Timbang', 50).sisa]));
// nota yang menyeberang lapisan dalam SATU baris, dan buku lama tetap byte-sama
terapkanKeCache([{ koleksi: 'batchMasuk', data: { id: 'bT63', tanggal: '2026-09-05', jam: '08:00', pemasok: 'PEMASOK T', caraBayar: 'utang', biayaBongkar: 0, merkList: [
  { id: '1', merk: 'Timbang', satuan: 'karung', jumlahKarung: 4, beratKarung: 50, totalKg: 196, kgTerima: 196, hargaPerKg: 14000, subtotalHarga: 2800000, timbangKg: 196 }] } }]);
// parkir: struk lain memegang 2 karung (100 kg) — baris keranjang baru SEMENTARA dihitung dari karung sesudahnya (kedatangan 5 Sep, 49 kg); saat dicatat, struk parkir
// belum mengambil apa pun dari buku, jadi nota ini memotong karung TERDEPAN (50 kg, kedatangan 4 Sep) dan modalnya ikut kg pasti itu
mulaiNota(); terap({ pelanggan: 'Pembeli Parkir' }); terap(ketukChip(s, chip('karung', 'Timbang', 50))); terap({ ketik: '2' }); terap(masukkan(s)); terap(parkir(s));
terap(ketukChip(s, chip('karung', 'Timbang', 50))); terap({ ketik: '1' }); terap(masukkan(s)); var semJ8 = s.keranjang[0] ? s.keranjang[0].trx.totalKg : null;
terap({ uang: 750000 }); var RJ8 = simpanNota(s, W); var dJ8 = RJ8.nota ? RJ8.nota.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; })[0].data : {};
var modalJ8 = hitungStokKarungPerMerk()['Timbang'].hppTerakhirPerKg;
ok('Tahap 6 parkir (tangan): keranjang sementara 49 kg (sesudah 100 kg yang dipegang struk parkir) → nota tercatat memotong karung TERDEPAN 50 kg; modal = modal per kg × 50',
  semJ8 === 49 && !RJ8.tolak && dJ8.totalKg === 50 && dJ8.hppTotalSaatJual === Math.round(modalJ8 * 50), JSON.stringify([semJ8, RJ8.tolak, dJ8.totalKg, dJ8.hppTotalSaatJual, Math.round(modalJ8 * 50)]));
mulaiNota(); terap(ketukChip(s, chip('karung', 'Timbang', 50))); terap({ ketik: '3' }); terap(masukkan(s));
terap({ uang: 2250000 }); var RJ7 = simpanNota(s, W); var dJ7 = RJ7.nota ? RJ7.nota.dokumen.filter(function (x) { return x.koleksi === 'penjualan'; })[0].data : {};
ok('Tahap 6 satu baris menyeberang kedatangan (tangan): sisa 2 karung 4 Sep (50) + kedatangan 5 Sep 4 karung timbang 196 (49 per karung) → 3 karung = 50 + 50 + 49 = 149 kg; sisa 6 karung sebelum dijual',
  !RJ7.tolak && dJ7.totalKg === 149 && dJ7.jumlahKarung === 3, JSON.stringify([RJ7.tolak, dJ7.totalKg]));
mulaiNota(); terap(ketukChip(s, chip('karung', 'Angsa', 50))); terap({ ketik: '2' }); terap(masukkan(s));
ok('Tahap 6: buku TANPA kedatangan ikut timbang (Angsa) tetap 2 × 50 = 100 kg persis, langit-langit rumus mesin', s.keranjang[0].trx.totalKg === 100 && !baAda('Angsa') && baMaksKarung('Angsa', 50, 0) === null, JSON.stringify(s.keranjang[0].trx.totalKg));
mulaiNota();
print(JSON.stringify({ lulus: lulus, gagal: gagal, kunci: { retur: Object.keys(KUNCI.retur), karantina: Object.keys(KUNCI.karantina) } }));
"""

ASAP = r"""
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
var s = keadaanAwal(); sinkronKeranjang(s); var rak = susunRak(s); var hi = hariIni(s); var d = daftarPelanggan('');
// bentuk dokumen dari data toko: kunci yang dihasilkan wajib sudah dikenal baris penjualan nyata (kecuali 'pembulatan' yang lahir 5 Sep)
var dikenal = {}; (CAD.penjualan || []).forEach(function (p) { Object.keys(p).forEach(function (k) { dikenal[k] = true; }); }); dikenal.pembulatan = true;
// bendera yang ADA di kode live tapi bisa belum pernah terpakai di cadangan: bonusUnit (17633), penggantiRetur & nilaiBarangPengganti (19384)
dikenal.bonusUnit = true; dikenal.penggantiRetur = true; dikenal.nilaiBarangPengganti = true;
// kolom BARU milik sistem baru (putaran 15, tercatat di BACA-DULU): baris wadah & repack berwadah/berupah — sistem lama tidak menulisnya
['jenisWadah', 'kemasanRepack', 'jumlahKemasanRepackDipakai', 'biayaKemasanRepack', 'upahRepack', 'perluCocokkan', 'selisihKg'].forEach(function (k) { dikenal[k] = true; });   // + putaran 31b: jual dulu, tandai untuk dicocokkan
// owner 7 Okt (JS2-C batas nego): kolom jejak nego per baris — siapa sudah lewat atribusi; statusnya, batas & jatah saat itu, alasan di bawah modal, persetujuan owner
['negoStatus', 'negoBatas', 'negoJatah', 'negoAlasan', 'negoSetujuId'].forEach(function (k) { dikenal[k] = true; });
function terap(p) { s = Object.assign({}, s, p); sinkronKeranjang(s); }
var asing = [];
[['karung', rak.karung[0]], ['literan', rak.literan[0]], ['kemasan', rak.kemasan[0]], ['repack', rak.repack[0]]].forEach(function (x) {
  if (!x[1]) return; terap({ keranjang: [] }); terap(ketukChip(s, x[1])); terap({ ketik: x[0] === 'literan' ? '6' : '1' }); terap(masukkan(s)); terap({ uang: 0 }); terap(uangPas(s));
  susunNotaDokumen(s, { tanggal: '2026-09-11', jam: '10:00', idUnik: function () { return Math.random(); } }).dokumen.forEach(function (dk) { if (dk.koleksi !== 'penjualan') return; Object.keys(dk.data).forEach(function (k) { if (!dikenal[k]) asing.push(x[0] + ':' + k); }); });
});
// audit 39b no. 8: tiap pelunasan "Dibayar langsung saat beli" di data toko → struk notanya menyebut uang yang diterima & menutup ke TOTAL
var sb = { bayarBeli: 0, ditemukan: 0, menutup: 0, belumDibayar: 0, lewat: {} };
(CAD.piutangMutasi || []).filter(function (m) { return m.tipe === 'bayar' && String(m.catatan || '').indexOf('Dibayar langsung saat beli') === 0; }).forEach(function (m) {
  sb.bayarBeli++;
  var p = (CAD.penjualan || []).filter(function (x) { return x.caraBayar === 'Kredit' && x.tanggal === m.tanggal && String(x.jam || '') === String(m.jam || '') && kunciPelanggan(x.namaPelanggan) === kunciPelanggan(m.namaPelanggan); })[0];
  if (!p) return;
  var n = notaDari(p.trxId ? { trxId: p.trxId } : p.grupNota ? { grupNota: p.grupNota } : { id: p.id }); var st = susunStruk(n, stAtur(), { kini: '2026-09-30' });
  var bb = bayarSaatBeli(n); if (bb) sb.lewat[bb.lewat] = (sb.lewat[bb.lewat] || 0) + 1;
  if (st.dibayarBeli === m.nominal) sb.ditemukan++;
  var gs = function (awal) { var g = st.garis.filter(function (x) { return x.kanan && x.kiri.indexOf(awal) === 0; })[0]; return g ? Number(g.kanan.replace(/[^\d]/g, '')) : null; };
  if (gs('Dibayar saat beli') !== null && gs('Dibayar saat beli') + gs('Sisa nota ini') === gs('TOTAL')) sb.menutup++;   // dari yang TERCETAK, bukan dari rumus
  if (st.kertas.some(function (t) { return t === 'BON — belum dibayar'; })) sb.belumDibayar++;
});
print(JSON.stringify({ karung: rak.karung.length, kemasan: rak.kemasan.length, literan: rak.literan.length, repack: rak.repack.length, pesanan: daftarPesanan('').length, sering: rak.sering.length, pelanggan: d.length, tanpaHarga: rak.karung.concat(rak.kemasan, rak.literan, rak.repack).filter(function (c) { return !(c.harga > 0); }).length, kunciAsing: asing, sebagian: sb }));
"""


def jalan(js):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    # jam HP toko = WIB: kasus jendela tablet K11 (JI-1 i) menulis jam pasang patokan dalam UTC untuk tutup 23:00 WIB — runner GitHub berjalan di UTC
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    if r.returncode != 0 or not r.stdout.strip().startswith('{'): return None, (r.stderr or r.stdout)[:700]
    return json.loads(r.stdout.strip().split('\n')[-1]), ''


# Kunci dokumen retur & karantina yang juga DITULIS sistem lama — sumber kebenaran bentuk dokumen selama data nyatanya belum ada. Sampai 2 Okt 2026
# dicari langsung di teks fungsi penulisnya di index.html (simpanRetur, simpanKeranjangJual, tkIkatRetur → retur; tulisReturDanKarantina → karantina).
# Sejak sistem lama pensiun (owner 3 Okt) DIBEKUKAN di sini: kunci yang dihasilkan skenario /baru/ pada 3 Okt, masing-masing terbukti ditulis
# index.html di tag sistem-lama-terakhir (commit 48a694d) dengan pola pencarian yang sama. Kunci baru yang SENGAJA ditambah masuk daftar ini dengan alasan.
KUNCI_DOK_LAMA = {
    'retur': ['jenisAsal', 'namaProduk', 'ukuranKemasan', 'jumlahUnit', 'totalKg', 'notaAsalId', 'notaAsalTanggal', 'notaAsalKunci', 'hargaPerSatuanNota',
              'satuanNota', 'jumlahDikembalikan', 'nilaiDikembalikan', 'dasarHargaNota', 'kondisi', 'penyelesaian', 'catatan', 'id', 'tanggal', 'jam',
              'nominalSistem', 'alasanTimpaNominal', 'nominalRefund', 'merkSumber', 'jumlahKarung', 'beratKarungAcuan', 'selisihHargaTukar', 'tukarModel',
              'penjualanPenggantiTrxId', 'hitunganTukarSistem',
              # SENGAJA (SBW-7, owner 8 Des 2026): retur kemasan UTUH menyimpan modal kembalinya (unit × modal buku sampai hari retur) — laba bulan retur
              # tidak bergeser oleh adukan sesudahnya; kolom yang sama sudah ditulis retur karung FIFO sejak 9 Okt (saklar mati di kotak pasir ini)
              'hppKembali',
              # SENGAJA (owner 19 Des 2026): uang kembali dibulatkan ke BAWAH Rp500 (selisihnya tercatat) & kemasan yang sudah dibuka diretur per kg
              'pembulatanRefund', 'kemasanDibuka', 'kgDikembalikan'],
    'karantina': ['id', 'tanggal', 'asalRetur', 'jenisAsal', 'namaProduk', 'ukuranKemasan', 'merkSumber', 'totalKg', 'catatan', 'statusTindakan'],
}


# Struk Sertifikat digambar di kanvas (DOM, tidak jalan di jsc) — diperiksa statis. Uji cetak owner 17 Nov di CPad: huruf yang digambar tanpa goresan
# tepi kehilangan garis rambutnya (Rp44.000 → "Rp 11.000", M logo → "VI"). Semua teks gaya Sertifikat wajib lewat isiHuruf (isi + gores stTebalHuruf).
KANVAS = open(os.path.join(AKAR, 'baru/js/inti/struk-kanvas.js'), encoding='utf-8').read()


def cek_kanvas(src):
    g = []
    a = src.find('function gambarSertifikat('); b = src.find('\n}\n', a)
    badan = src[a:b] if a >= 0 and b > a else ''
    if not badan: return ['statis · struk-kanvas: gambarSertifikat tidak ditemukan']
    if badan.count('c.fillText(') != 1 or 'const isiHuruf = (t, x, yb, tb) => { c.fillText(t, x, yb); if (tb) {' not in badan or 'c.strokeText(t, x, yb)' not in badan:
        g.append('statis · Sertifikat: ada teks yang digambar tanpa goresan tepi (garis rambut hilang di printer: 44.000 terbaca 11.000)')
    if 'const tb = stTebalHuruf(f, k);' not in badan: g.append('statis · Sertifikat: tebal goresan tidak dari stTebalHuruf')
    l0 = src.find('export function gambarLogoToko('); l1 = src.find('\n', l0)
    # owner 26 Nov 2026 ("samakan semua"): logo struk = logo toko logo-toko.js — huruf M sudah BENTUK ISI (garis huruf stensil), bukan huruf font
    # bergaris rambut; yang dulu tercetak "VI" (M Bodoni tanpa goresan tepi) tidak ada lagi. Dijaga: struk tidak kembali menggambar M dari font.
    if l0 < 0 or "return lgGambarKanvas(c, cx, y, h, '#000');" not in src[l0:l1] or 'fillText(' in src[l0:l1]: g.append('statis · logo: struk tidak memakai logo toko (logo-toko.js) / M kembali dari huruf font (tercetak "VI")')
    # cetak CPad 18 Nov: baris rincian "2 L × 20.000" dengan Cormorant miring (angka gaya lama) tercetak "a L × ao.ooo" → wajib Jost tegak
    r0 = badan.find('b.rinci.forEach('); r1 = badan.find('});', r0)
    rinci = badan[r0:r1] if r0 >= 0 and r1 > r0 else ''
    if not rinci or 'F_ITA(' in rinci or 'tulis(t, F_SANS(' not in rinci:
        g.append('statis · Sertifikat: baris rincian jumlah × harga tidak memakai Jost (angka gaya lama: 2 terbaca a, 0 terbaca o di printer)')
    # cetak CPad 18 Nov: label Jost 400 (Tanggal, Pembeli, Bayar, Dilayani oleh) tercetak pudar → tidak boleh ada Jost 400 di struk Sertifikat
    if re.search(r'F_SANS\([^,]*\b400\s*,', badan) or "const F_LABEL = F_CIN(700" not in badan:
        g.append('statis · Sertifikat: ada label Jost 400 / label bukan Cinzel 700 (tercetak pudar di printer panas)')
    return g


def utama(js):
    h, e = jalan(js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + e]
    gagal = h['gagal']
    # owner 17 Nov (butir 5): literan LANGSUNG dari karung (bukan wadah) memakai penentu berat liter yang sama — kotak pasir tidak punya chip langsung, jadi statis
    gagal += cek_kanvas(KANVAS)
    if 'const rasioMerk = (merk) => kgPerLiter(merk);' not in js: gagal.append('statis · Jual: literan langsung tidak memakai kgPerLiter (berat 1 liter setelan owner)')
    # bentuk dokumen retur & karantina: tiap kunci yang ditulis sistem baru harus kunci yang juga ditulis sistem lama (KUNCI_DOK_LAMA)
    for kol, daftar in (h.get('kunci') or {}).items():
        asing = [k for k in daftar if k not in KUNCI_DOK_LAMA.get(kol, [])]
        if asing: gagal.append('kunci dokumen %s yang TIDAK ditulis sistem lama: %s' % (kol, asing))
        if not daftar: gagal.append('kunci dokumen %s kosong — skenario tidak menghasilkannya' % kol)
    return h['lulus'], gagal


if __name__ == '__main__':
    js = bundel_baru.bundel(MODUL)
    if '--kontrol' in sys.argv:
        rusak = {
            # ---- jual-inti-T1 (sisa bug 4 Des 2026): calon kemasan tebakan dari chip rak
            'jual-inti-T1: calon kemasan dari katalog harga mentah (entri tanpa buku kemasan ikut ditebak)': js.replace('  const kemasan = rakBarang().kemasan.filter((c) => c.harga > 0);', '  const kemasan = ambilHargaKemasan().filter((h) => h.hargaPerUnit > 0).map((h) => ({ kunci: kunciKemasan(h.merk, h.ukuran), nama: h.merk, ukuranKg: h.ukuran, harga: h.hargaPerUnit }));'),
            # ---- JI-7 (sisa bug 4 Des 2026): potongan nota hanya ke baris bernilai, Σ persis, tanpa baris minus
            'JI-7: rumus lama (sisa ke baris terakhir apa pun, sisa minus dilewati)': js.replace("  const bagianPot = bagiPotongan(items.map((t) => t.hargaTotal), potDipakai);",
                "  let terpakai = 0; const bagianPot = items.map((t, i) => { const b = i === items.length - 1 ? potDipakai - terpakai : Math.min(t.hargaTotal, Math.round(potDipakai * t.hargaTotal / (subtotal || 1))); terpakai += b; return b; });"),
            'JI-7: pengganti retur Rp0 ikut menerima sisa potongan': js.replace("nilai.forEach((h, i) => { if (h > 0) idx.push(i); });", "nilai.forEach((h, i) => { idx.push(i); });").replace("const isi = Math.min(sisa, nilai[i] - bagian[i]);", "const isi = sisa;"),
            'JI-7: sisa minus tidak diambil kembali dari baris sebelumnya (Σ potongan lebih)': js.replace("else { const ambil = Math.min(-sisa, bagian[i]); bagian[i] -= ambil; sisa += ambil; }", "else break;"),
            'JI-7: kelebihan sisa tidak dialirkan ke baris sebelumnya (baris terakhir minus)': js.replace("const isi = Math.min(sisa, nilai[i] - bagian[i]);", "const isi = sisa;"),
            # ---- JI-6 (sisa bug 4 Des 2026): harga pas karcis = bendera baris
            'JI-6: bendera harga pas tidak dibawa saat baris dibangun ulang (ganti pembeli → lebih Rp1)': js.replace("hargaSatuan: t.hargaSatuan, nego: !!t.nego, hargaPas: t.hargaPas,", "hargaSatuan: t.hargaSatuan, nego: !!t.nego,"),
            'JI-6: harga pas tidak gugur saat jumlah diubah': js.replace("const pakaiPas = pas > 0 && Number(t.jumlah) > 0 && Math.round(pas / t.jumlah) === t.hargaSatuan;", "const pakaiPas = pas > 0;"),
            'JI-6: kolom hargaPas ikut dokumen nota / rincian karcis': js.replace("'_takaran', 'pakaiGrosir', 'hargaPas', 'kantongPilih',", "'_takaran', 'pakaiGrosir', 'kantongPilih',"),
            'JI-6: tebakan tidak memasang harga pas sebagai bendera baris': js.replace("trx: Object.assign({}, b.trx, { hargaPas: pas }) }]);", "trx: b.trx }]);"),
            'B4: struk menulis kemasan tanpa kata karung (cara lama)': js.replace("if (p.jenis === 'kemasan') return nama + (Number(p.ukuranKemasan) > 0 ? ' karung ' +", "if (p.jenis === 'kemasan') return nama + (Number(p.ukuranKemasan) > 0 ? ' ' +"),
            '15 Des: kemasan 5 kg tetap tanpa kata karung (cuma 50/25)': js.replace("if (p.jenis === 'kemasan') return nama + (Number(p.ukuranKemasan) > 0 ? ' karung ' +", "if (p.jenis === 'kemasan') return nama + ([50, 25].indexOf(Number(p.ukuranKemasan)) >= 0 ? ' karung ' +"),
            '15 Des: jumlah kemasan masih ditulis "N kemasan"': js.replace("(p.bonusUnit || 0)), satuan: 'karung' };", "(p.bonusUnit || 0)), satuan: 'kemasan' };"),
            'JI-12: rincian karcis membawa kolom layar pakaiGrosir': js.replace("const kcBersih = (t) => { const d = Object.assign({}, t); KOLOM_LAYAR_BARIS.forEach((k) => { delete d[k]; }); return d; };", "const kcBersih = (t) => { const d = Object.assign({}, t); ['label', 'satuan'].forEach((k) => { delete d[k]; }); return d; };"),
            'KDM-1: tombol "nilainya memang berubah" tidak pernah tampil (susulan macet)': js.replace("/MELEBIHI yang belum tercatat/.test(alasanTolak(s) || '')); }", "false); }"),
            # ---- Tahap 6 (owner 25 Nov 2026): "50 kg hanya tampilan" — berat asli karung per kedatangan
            'Tahap 6: baris karung memotong karung × 50 (bukan berat asli)': js.replace("const kgB = fB > 0 ? (baAda(chip.kunci) ? baKgKarung(chip.kunci, chip.berat, fB, kgDipegangKarung(chip.kunci)) : fB * chip.berat) : 0;", "const kgB = fB * chip.berat;"),   # owner 15 Des: + ½ dari sisa susut
            'Tahap 6: nota memakai kg keranjang sementara (tidak dihitung ulang saat dicatat)': js.replace("if (t.jenis === 'karung' && t.merkSumber && baAda(t.merkSumber)) {", "if (false) {"),
            'Tahap 6: modal nota dari kg sementara (bukan kg pasti)': js.replace("if (!st0 || st0.metode !== 'fifo') t.hppTotalSaatJual = Math.round(((st0 && st0.hppTerakhirPerKg) || 0) * kg);", ""),
            'Tahap 6: sisa karung di rak = rumus mesin (kg ÷ 50)': js.replace("const ba = baMaksKarung(merk, berat, kgDipegangKarung(merk)); const maks = ba !== null ? ba : stokMaks('karung', merk, berat);", "const maks = stokMaksJalur('karung', merk);"),
            'Tahap 6: langit-langit keranjang = rumus mesin (kg ÷ 50)': js.replace("const ba = baMaksKarung(chip.kunci, chip.berat, kgDipegangKarung(chip.kunci)); return ba !== null ? ba : stokMaks('karung', chip.kunci, chip.berat);", "return stokMaksJalur('karung', chip.kunci);"),
            'Tahap 6: retur dengan nota menghitung karung dari label 50 kg': js.replace("const perKarung = Number(t.jumlahKarung) > 0 && Number(t.totalKg) > 0 ? Number(t.totalKg) / Number(t.jumlahKarung) : berat;", "const perKarung = berat;"),
            'Tahap 6: retur tanpa nota = karung × 50': js.replace("totalKg: baKgKembali(B.merk, B.berat, jml) };", "totalKg: jml * B.berat };"),
            'Tahap 6: berat asli tanpa memperhitungkan yang dipegang (baris kedua mengulang karung pertama)': js.replace("function kgDipegangKarung(merk) { return wzDiKeranjangParkir('karung', merk) + jumlahAktifKg(merk); }", "function kgDipegangKarung(merk) { return 0; }"),
            # ---- owner 24 Nov 2026: ganti pembeli satu nota
            'GP: pelunasan saat beli tidak ikut pindah nama (bon terbelah dua orang)': js.replace("  if (P.bb) { const m = (cacheMentah('piutang') || []).find(", "  if (false) { const m = (cacheMentah('piutang') || []).find("),
            'GP: bon lama yang sudah dibayar terpisah tetap dipindah (bon minus)': js.replace("    if (sisa - bon < LEBIH_AMBANG) return { tolak: 'Bon ' + lama + ' tinggal '", "    if (false) return { tolak: 'Bon ' + lama + ' tinggal '"),
            'GP: nota yang sudah diretur boleh diganti': js.replace("if ((ambilRetur() || []).some((r) => ids.indexOf(String(r.notaAsalId)) >= 0)) return { tolak: 'Barang dari nota ini sudah diretur", "if (false) return { tolak: 'Barang dari nota ini sudah diretur"),
            'GP: nota pesanan boleh diganti': js.replace("if ((ambilPesanan() || []).some((ps) => ps && String(ps.trxIdJual || '') === trxId) || rows.some((p) => p.pesananId)) return", "if (false) return"),
            'GP: bulan terkunci boleh diganti': js.replace("const kunciBulan = rows.map((p) => tolakKunci('penjualan', p, 'nota di bulan itu tidak diubah lagi') || tolakBukuDitutup(p, 'notanya tidak diubah lagi')).find(Boolean); if (kunciBulan) return { tolak: kunciBulan };", ""),
            'GP: nota bon boleh tanpa nama': js.replace("  if (nota.cara === 'Kredit' && !baru) return", "  if (false) return"),
            'GP: nama lama tidak disimpan': js.replace("{ namaPelanggan: P.baru, namaSebelum: String(p.namaPelanggan || '') }, jejak)", "{ namaPelanggan: P.baru }, jejak)"),
            'GP: alasan tidak wajib': js.replace("const a = String(alasan || '').trim(); if (a.length < 3) return { tolak: 'Tulis alasannya dulu (mis. salah orang)' };", "const a = String(alasan || '').trim();"),
            'tinjauan no. 9: SIMPAN RINCIAN membawa buka kredit ke nota berikutnya': js.replace("negoId: null, lembar: null, ketik: '', penggantiTanya: null, kreditDibuka: false,", "negoId: null, lembar: null, ketik: '', penggantiTanya: null,"),
            'tinjauan no. 9: Pembeli lain (keranjang kosong) membawa buka kredit': js.replace("{ kabar: 'Keranjang sudah kosong', kreditDibuka: false }", "{ kabar: 'Keranjang sudah kosong' }"),
            'tinjauan no. 9: mengikat karcis membawa buka kredit': js.replace("pesananId: null, lembar: null, kreditDibuka: false,", "pesananId: null, lembar: null,"),
            '39b-19: omzet "Hari ini" Jual tidak mengurangi uang retur': js.replace("const omzet = baris.reduce((a, p) => a + (p.hargaTotal || 0), 0) - retur;", "const omzet = baris.reduce((a, p) => a + (p.hargaTotal || 0), 0);"),
            'no.4: struk mencetak "Sisa bon Rp0" untuk kelebihan bayar': js.replace("lebihBayar = pecahLebih(r).uang > 0.5 ? pecahLebih(r).uang : 0;", "lebihBayar = 0;"),
            'no.4 B1: struk menyebut hapus buku terbayar sebagai kelebihan bayar pembeli': js.replace("lebihBayar = pecahLebih(r).uang > 0.5 ? pecahLebih(r).uang : 0;", "lebihBayar = r && r.sisa < LEBIH_AMBANG ? -r.sisa : 0;"),
            'no.4 B5: nota Kredit yang tertutup kelebihan bayar tetap "belum dibayar"': js.replace("const pakaiLebih = rB && !(Number(nota.uangMuka) > 0) ? stPakaiLebih(rB, nota, bb) : 0;", "const pakaiLebih = 0;"),
            'no.4 B5: pembayaran sesudah nota ikut dianggap sebelum nota': js.replace("    if (String(m.tanggal || '') + ' ' + String(m.jam || '') > t) return a;\n", ""),
            'no.4: daftar nama Jual tanpa kelebihan bayar': js.replace("lebih: pecahLebih(r).lebih, lebihUang: pecahLebih(r).uang, lebihHapus: pecahLebih(r).hapus, umurHari", "lebih: 0, lebihUang: 0, lebihHapus: 0, umurHari"),
            'no.4: info Kredit tanpa kelebihan bayar': js.replace("i.lebih = PL.lebih; i.lebihUang = PL.uang; i.lebihHapus = PL.hapus;", "i.lebih = 0; i.lebihUang = 0; i.lebihHapus = 0;"),
            # ---- PUTARAN 25: nota sistem baru (trxId, tanpa grupNota)
            'perbaikan dicabut: nota trxId dihitung per baris (Hari ini & belanja terakhir)': js.replace("const jlKunciNota = (p) => String(p.grupNota || p.trxId || p.id);", "const jlKunciNota = (p) => String(p.grupNota || p.id);"),
            '"Hari ini" saja menghitung nota lewat grupNota': js.replace("const nota = new Set(baris.map(jlKunciNota)).size;", "const nota = new Set(baris.map((p) => p.grupNota || p.id)).size;"),
            'belanja terakhir saja memecah nota trxId per baris': js.replace("return; const g = jlKunciNota(p);", "return; const g = String(p.grupNota || p.id);"),
            # ---- PUTARAN 23c: ganti orang
            'orang berikutnya mewarisi keranjang yang diparkir': js.replace("const baru = Object.assign(keadaanAwal(), { sekarang: (s && s.sekarang) || null });", "const baru = Object.assign(keadaanAwal(), { sekarang: (s && s.sekarang) || null, antrean: (s && s.antrean) || [] });"),
            'orang berikutnya: stok yang dipegang keranjang lama tidak dilepas': js.replace("  sinkronKeranjang(baru);\n  return baru;", "  return baru;"),
            'isian pesanan Jual tidak terdeteksi': js.replace("'psDraf', 'psBuka', 'psDp', ", "'psDraf', 'psBuka', "),
            'baris belum disimpan lupa keranjang yang diparkir': js.replace("return { aktif, parkir, total: aktif + parkir };", "return { aktif, parkir, total: aktif };"),
            # ---- PUTARAN 21: belanja terakhir · saran benang · takar dari karung yang dipilih
            'belanja terakhir mencampur nota orang lain': js.replace("if (kunciPelanggan(p.namaPelanggan) !== k) return; const g = jlKunciNota(p);", "const g = jlKunciNota(p);"),
            'belanja terakhir diurutkan terlama dulu (yang "terakhir" bukan yang terbaru)': js.replace("return Object.keys(per).map((g) => per[g]).sort((a, b) => (b.tanggal + b.jam).localeCompare(a.tanggal + a.jam)).slice(0, n || 3)", "return Object.keys(per).map((g) => per[g]).sort((a, b) => (a.tanggal + a.jam).localeCompare(b.tanggal + b.jam)).slice(0, n || 3)"),
            'saran benang ditawarkan juga untuk yang punya urusan sendiri': js.replace("if (!namaUntuk || kunciPelanggan(namaUntuk) === k) return null;", "if (!namaUntuk) return null;").replace("const titip = cacheMentah('titip').filter((t) => t.dari === k && t.untuk)", "const titip = cacheMentah('titip').filter((t) => (t.dari === k || t.untuk === k) && t.untuk)"),
            'takar mengabaikan karung yang dipilih owner di deretan': js.replace("const dari = x.dari !== undefined && x.dari !== null ? String(x.dari) : lokasiSumber(x.merk, merk);", "const dari = lokasiSumber(x.merk, merk);"),
            # ---- owner 11 Okt 2026: nominal karcis dibetulkan saat merinci ----
            'nominal: dibetulkan tanpa alasan lolos': js.replace("if (N.diubah && N.alasan.length < 3) return", "if (false) return"),
            'nominal: hitungan rinci tetap memakai nominal asli': js.replace("const sisa = N.nominal - total;", "const sisa = k.nominal - total;"),
            'nominal: karcis asli tanpa jejak nominal yang dibetulkan': js.replace("if (N.diubah) { asli.nominalDibetulkan = N.nominal;", "if (false) { asli.nominalDibetulkan = N.nominal;"),
            'nominal: tarik balik tidak mencabut nominal yang dibetulkan': js.replace("delete pulih.nominalDibetulkan; ", ""),
            'nominal: perbaikan tanpa barang tidak memakai nominal baru': js.replace("if (N.diubah) { pengganti.hargaTotal = N.nominal;", "if (false) { pengganti.hargaTotal = N.nominal;"),
            'nominal: nota yang dirapikan ikut bisa diubah nominalnya': js.replace("const sedang = !!k && k.jenisAsal === 'karcis' && k.nominalBaru", "const sedang = !!k && k.nominalBaru"),
            'nominal: dampak uang tidak disebut di ringkasan': js.replace("+ (N.diubah ? ' · ' + teksDampakNominal(k, cara, nama) : '') + (akibat.length", "+ (akibat.length"),
            # ---- owner 17 Nov 2026 (butir 3): gaya Sertifikat ----
            'sertifikat: baris rincian bertanda tidak dikenali (barang hilang dari gambar)': js.replace("else if (g.jenis === 'rinci') {", "else if (g.jenis === 'rinciX') {"),
            'sertifikat: jumlah barang tetap di rincian (baris nama tanpa angka)': js.replace("if (g.jumlah && !kini.n) {", "if (false) {"),
            'sertifikat: pembayaran tidak ikut ke gambar': js.replace("else if (g.jenis === 'bayar') M.bayar.push(", "else if (g.jenis === 'bayarX') M.bayar.push("),
            'sertifikat: baris BON tanpa tanda jenis': js.replace("'BON — belum dibayar', '', { tebal: true, jenis: 'bon' });", "'BON — belum dibayar', '', { tebal: true });"),
            'sertifikat: Bodoni tidak dipertebal (44.000 tercetak 11.000)': js.replace("if (/Bodoni/.test(f)) return Math.max(2, 2.6 * kk);", "if (/Bodoni/.test(f)) return 0;"),
            'sertifikat: 58 mm Bodoni ikut mengecil di bawah 2 titik': js.replace("if (/Bodoni/.test(f)) return Math.max(2, 2.6 * kk);", "if (/Bodoni/.test(f)) return 2.6 * kk;"),
            'sertifikat: Cormorant tidak dipertebal': js.replace("if (/Cormorant/.test(f)) return Math.max(1.6, 2 * kk);", ""),
            'sertifikat: kop tidak dipecah': js.replace("const m = /^(TOKO BERAS)\\s+(.+)$/i.exec(M.kop.trim());", "const m = null;"),
            # ---- owner 17 Nov 2026 (butir 3): struk profesional ----
            'struk: nomor nota tidak dicetak': js.replace("const no = stNoNota(nota); if (no) baris('Nota No. ' + no, '', { jenis: 'nota', nilai: no });", ""),
            'struk: subtotal tidak muncul sebelum potongan': js.replace("if (pot > 0) { baris('Subtotal', RP(nota.total + pot - bulat - ongkir), { jenis: 'ringkas' }); baris('Potongan', '−' + RP(pot), { jenis: 'ringkas' }); }", "if (pot > 0) baris('Potongan', '−' + RP(pot), { jenis: 'ringkas' });"),
            'struk: logo tidak bisa dimatikan per struk': js.replace("logo: S.logo !== false, sisaBon,", "logo: true, sisaBon,"),
            # ---- owner 17 Nov 2026 (butir 5): berat 1 liter ----
            'kg liter: setelan owner diabaikan (selalu angka mesin)': js.replace("  if (k.merek[m]) return k.merek[m];\n", "\n"),
            'kg liter: 1,8 lolos sebagai berat satu liter': js.replace("if (n >= 1.5) return { tolak:", "if (false) return { tolak:"),
            'kg liter: simpan tanpa isian membuang setelan': js.replace("let kgl = kini.kgPerLiter;", "let kgl = { bawaan: null, merek: {} };"),
            'kg liter: Jual tetap memakai angka mesin': js.replace("const rasioMerk = (merk) => kgPerLiter(merk);", "const rasioMerk = (merk) => RASIO_KONVERSI[merk] || RASIO_DEFAULT;"),
            'kg liter: ketikan dibulatkan dua angka (0,815 jadi 0,82)': js.replace("const n = Math.round(Number(t.replace(',', '.')) * 1000) / 1000;", "const n = Math.round(Number(t.replace(',', '.')) * 100) / 100;"),
            # ---- owner 17 Nov 2026 (butir 2): batal nota dari Riwayat ----
            'batal: penutupan hari itu tidak dibetulkan (laba kena dua kali)': js.replace("K.dokumen.forEach((x) => dokumen.push(x)); }", "}"),
            'batal: selalu penutupan teratas yang dibetulkan (tutup ulang salah malam)': js.replace("    out.pemuat = P; break;", "    if (P.i >= 0) continue; out.pemuat = P; break;"),
            'JI-1: teks jam satu tanggal (pola bnJam) — tutup lewat tengah malam / sesudah tutup / hari tanpa tutup tidak ketemu': js.replace("    if (!(P.tanggal > tgl || P.saat >= wtSaatCatatan(tgl, jam))) { out.sebelum = P; continue; }", "    if (P.tanggal !== tgl || !(P.jam >= jam)) { if (P.tanggal === tgl) out.sebelum = P; continue; }"),
            'JI-1: penutupan diurutkan menurut teks jam (localeCompare), bukan waktu sebenarnya': js.replace("(a.saat < b.saat ? -1 : a.saat > b.saat ? 1 :", "(a.tanggal + a.jam < b.tanggal + b.jam ? -1 : a.tanggal + a.jam > b.tanggal + b.jam ? 1 :"),
            'JI-1: pengecualian penutupan sistem lama sebelum 21 Agu dicabut': js.replace("if (tgl < WT_AWAL) { out.lama = true; return out; }", "").replace("if (!td || !wtIsoSah(td.tanggal) || td.tanggal < WT_AWAL) return;", "if (!td || !wtIsoSah(td.tanggal)) return;"),
            'JI-1: jendela hitungan tablet tidak dikenali (selisih malam itu ikut berubah)': js.replace("      out.lewat.push(P); continue;\n", ""),
            'JI-1 (k): dokumen tutup lama tanpa dariTablet.tglTulis dianggap dihitung di hari tutupnya (hitungan lewat tengah malam jadi jendela tablet)': js.replace("String(dt.tglTulis || wtSaatTutup(P.tanggal, jt).slice(0, 10))", "String(dt.tglTulis || P.tanggal)"),
            'JI-1 (k): dokumen tutup lama tanpa dariTablet.tglTulis tidak pernah jendela tablet': js.replace("String(dt.tglTulis || wtSaatTutup(P.tanggal, jt).slice(0, 10))", "String(dt.tglTulis || '')"),
            'JI-1: penanda aturanSusulan diabaikan': js.replace("const jam = kepala.sumberJam === 'baru' && !(Number(P.td.aturanSusulan) >= 2) ? '' : jamC;", "const jam = jamC;"),
            'batal: selisih dibetulkan ke arah yang salah': js.replace("angka(x, 'selisih', -U.laci); angka(x, 'selisihLaci', -U.laci);", "angka(x, 'selisih', U.laci); angka(x, 'selisihLaci', U.laci);"),
            'batal: pelunasan saat beli tidak ikut dicabut': js.replace("piutangId: bb ? bb.id : null,", "piutangId: null,"),
            'batal: pesanan tetap DIBAYAR': js.replace("pesanan: pesanan ? { id: String(pesanan.id), statusSebelum } : null,", "pesanan: null,"),
            'batal: bon yang sudah dibayar boleh dibatalkan (bon minus)': js.replace("if (sisa - bonBerkurang < LEBIH_AMBANG) return", "if (false) return"),
            'batal: nota yang sudah diretur boleh dibatalkan': js.replace("if (sudahRetur.length) return", "if (false) return"),
            # ---- paket A (JI-2): karcis dirinci / diperbaiki / ditarik balik / dibatalkan sesudah harinya ditutup ----
            'JI-2: rinci tanpa koreksi tutup hari': js.replace("  if (K) K.dokumen.forEach((x) => dokumen.push(x)); const akibat = kcAkibat(K, p);", "  const akibat = kcAkibat(K, p);"),
            'JI-2: perbaikan karcis tanpa koreksi tutup hari': js.replace("[{ koleksi: 'penjualan', data: pengganti }, { koleksi: 'penjualan', data: asli }].concat(K ? K.dokumen : [])", "[{ koleksi: 'penjualan', data: pengganti }, { koleksi: 'penjualan', data: asli }]"),
            'JI-2: tarik balik tanpa koreksi tutup hari': js.replace("const kor = K ? K.dokumen : [];", "const kor = [];"),
            'JI-2: batal karcis tanpa koreksi tutup hari': js.replace("[{ koleksi: 'penjualan', data }].concat(K ? K.dokumen : [])", "[{ koleksi: 'penjualan', data }]"),
            'JI-2: tanda L dibalik (sebelum − sesudah)': js.replace("kcLaci(cara, N.nominal) - kcLaci(p.caraBayar, p.hargaTotal), 'rinci'", "kcLaci(p.caraBayar, p.hargaTotal) - kcLaci(cara, N.nominal), 'rinci'"),
            'JI-2: pelunasan saat beli yang dicabut ditempatkan menurut cara bayar saja': js.replace("return a + (r && tempat(r) === 'laci' ? Math.round(r.masuk) : 0); }, 0);", "return a + (r && r.kantong === 'laci' ? Math.round(r.masuk) : 0); }, 0);"),
            'JI-2: tarik balik bertahap mengirim koreksi tutup hari di kelompok pertama': js.replace(".map((d) => ({ dokumen: [d], hapus: hapus.filter((h) => String(h.id) === String(Number(d.data.id) + 1)) }))\n    .concat([{ dokumen: dokumen.filter((d) => String(d.data.id) === String(rinci.asliId)).concat(kor),", ".map((d, i) => ({ dokumen: i ? [d] : [d].concat(kor), hapus: hapus.filter((h) => String(h.id) === String(Number(d.data.id) + 1)) }))\n    .concat([{ dokumen: dokumen.filter((d) => String(d.data.id) === String(rinci.asliId)),"),
            'JI-2: Riwayat jalur karcis tanpa kalimat koreksi': js.replace("'Omzet ' + tanggalPendek(nota.tanggal) + ' turun ' + RP(nota.total)].concat(KB.akibat) }; }", "'Omzet ' + tanggalPendek(nota.tanggal) + ' turun ' + RP(nota.total)] }; }"),
            'JI-2: Riwayat jalur rinci tanpa kalimat koreksi': js.replace("(bisa dibatalkan juga dari sana)'].concat(KU.akibat) }; }", "(bisa dibatalkan juga dari sana)'] }; }"),
            'batal: bulan terkunci lolos': js.replace("const kunciBulan = rows.map((p) => tolakKunci('penjualan', p, BN_TERKUNCI)).find(Boolean); if (kunciBulan) return { tolak: kunciBulan };", ""),
            'batal: alasan tidak wajib': js.replace("if (a.length < 3) return { tolak: 'Tulis alasannya dulu (mis. salah catat, uji coba)' };", ""),
            'batal: karcis darurat lewat jalur nota biasa': js.replace("if (rows.length === 1 && kcDariDarurat(rows[0])) { const KB", "if (false) { const KB"),
            # ---- owner 17 Nov 2026 (butir 1 & 6): yang melayani ----
            'dilayani: pilihan saat jual tidak ikut ke baris nota': js.replace("    if (dilayani) d.dilayaniOleh = dilayani;\n", "\n"),
            'dilayani: struk tetap mencetak yang mencatat': js.replace("const n = String((nota && (nota.dilayani || nota.oleh)) || '').trim();", "const n = String((nota && nota.oleh) || '').trim();"),
            'dilayani: ubah sesudahnya menimpa yang mencatat (oleh)': js.replace("const d = Object.assign({}, p, { dilayaniDiubahPada: kini }); if (n) d.dilayaniOleh = n;", "const d = Object.assign({}, p, { dilayaniDiubahPada: kini, oleh: n }); if (n) d.dilayaniOleh = n;"),
            'dilayani: bulan terkunci lolos diubah': js.replace("const kunci = nota.baris.map((p) => tolakKunci('penjualan', p, 'nama yang melayani di bulan itu tidak bisa diubah lagi')).find(Boolean); if (kunci) return { tolak: kunci };", ""),
            'dilayani: ubah hanya baris pertama nota': js.replace("const dokumen = nota.baris.map((p) => { const d = Object.assign({}, p, { dilayaniDiubahPada: kini });", "const dokumen = nota.baris.slice(0, 1).map((p) => { const d = Object.assign({}, p, { dilayaniDiubahPada: kini });"),
            # ---- owner 17 Nov 2026: rinci karcis — kekurangan bayar jadi bon ----
            'karcis bon: sisa jadi bon tanpa pelunasan saat beli (uang yang masuk hilang)': js.replace("if (H.bon) { piutangId = w.idUnik(); dokumen.push(", "if (false) { piutangId = w.idUnik(); dokumen.push("),
            'karcis bon: baris tetap bercara karcis, bukan Kredit (bon tidak bertambah, uang masuk dua kali)': js.replace("const caraBaris = H.bon ? 'Kredit' : cara;", "const caraBaris = cara;"),
            'karcis bon: tarik balik tidak mencabut pelunasannya': js.replace("  hapusBayar.forEach((x) => hapus.push(x));\n", "\n"),
            'karcis bon: struk tidak menemukan pelunasan lewat grupNota': js.replace("const tautan = ada(nota.trxId) ? nota.trxId : nota.grupNota;", "const tautan = nota.trxId;"),
            'karcis bon: karcis Kredit ikut bisa jadi bon': js.replace("sisa < 0 && bakuCaraBayar(s.cara) !== 'Kredit' && N.nominal > 0;", "sisa < 0 && N.nominal > 0;"),
            'karcis bon: tanpa nama pembeli lolos': js.replace("if (H.bon && !nama) return", "if (false) return"),
            # ---- PUTARAN 20: rinci karcis · retur tanpa nota · tukar yatim
            'rinci: kelebihan barang atas uang yang masuk lolos': js.replace("const H = hitungKarcis(s); if (H.lebih) return { tolak: 'Jumlah barang '", "const H = hitungKarcis(s); if (false) return { tolak: 'Jumlah barang '"),
            'rinci: baris tanpa tanda asalDarurat/rinciDari (tarik balik & penjaga karcis buta)': js.replace("if (karcis) { d.asalDarurat = true; d.rinciDari = p.id; d.alasanKoreksi = 'Rincian dari kasir darurat ' + kcEkor(p.id) + (teksNominal ? ' (' + teksNominal + ')' : ''); }", "if (false) { d.asalDarurat = true; d.rinciDari = p.id; }"),
            'rinci: baris rincian membawa jam MERINCI, bukan jam karcis (bug 27 Sep)': js.replace("d.id = w.idUnik(); d.tanggal = p.tanggal; d.jam = p.jam || '';", "d.id = w.idUnik(); d.tanggal = p.tanggal; d.jam = w.jam;"),
            'rinci: karcis sisa membawa jam MERINCI, bukan jam karcis': js.replace("const sisaDoc = { id: w.idUnik(), tanggal: p.tanggal, jam: p.jam || '',", "const sisaDoc = { id: w.idUnik(), tanggal: p.tanggal, jam: w.jam,"),
            'rinci: sisa yang belum terurai hilang (uang masuk berkurang)': js.replace("if (karcis && H.sisa > 0) { const sisaDoc =", "if (false) { const sisaDoc ="),
            'rinci: karcis asli tidak ditandai (uang dua kali)': js.replace("  dokumen.push({ koleksi: 'penjualan', data: asli });\n  // paket A (JI-2): uang laci sesudah", "\n  // paket A (JI-2): uang laci sesudah"),
            'rinci: tanggal baris = hari ini, bukan tanggal karcis (omzet pindah hari)': js.replace("d.id = w.idUnik(); d.tanggal = p.tanggal; d.jam = p.jam || ''; d.caraBayar = caraBaris;", "d.id = w.idUnik(); d.tanggal = w.tanggal; d.jam = w.jam; d.caraBayar = caraBaris;"),
            'rapikan boleh bersisa (uang nota bergeser)': js.replace("if (k.jenisAsal === 'rapikan' && H.sisa !== 0) return { tolak:", "if (false) return { tolak:"),
            'tarik balik grup yang sudah tersentuh (uang dobel)': js.replace("if (tersentuh) return { tolak: 'Tidak bisa ditarik balik:", "if (false) return { tolak: 'Tidak bisa ditarik balik:"),
            'retur tanpa nota: melebihi yang pernah terjual lolos tanpa ketukan kedua': js.replace("if (jml > bebas && !s.rtYakin) return { tolak:", "if (false) return { tolak:"),
            'retur tanpa nota: refund tanpa nominal lolos (Rp0 diam-diam)': js.replace("if (!(uang > 0)) return { tolak: 'Isi nominal uang yang dikembalikan", "if (false) return { tolak: 'Isi nominal uang yang dikembalikan"),
            'tukar tanpa nota: harga barang yang kembali kosong lolos (Rp0 diam-diam)': js.replace("if (!(uang > 0)) return { tolak: 'Isi harga yang dulu dibayar", "if (false) return { tolak: 'Isi harga yang dulu dibayar"),
            'tukar tanpa nota langsung ditulis, tidak diikat ke keranjang (laba kotor melonjak, 2 Jan 2027)': js.replace("    return { ikat: { returDraf: draf, kredit: uang, ringkas: ringkas + ' (tanpa nota)' }, patch:", "    return { dokumen: [{ koleksi: 'retur', data: capModalKembali(draf) }], patch:"),
            'susulan menulis retur BARU lagi (barang terkredit dua kali)': js.replace("if (tk && !tk.susulanReturId) {\n    const rd = Object.assign({}, tk.returDraf,", "if (tk) {\n    const rd = Object.assign({}, tk.returDraf,"),
            'susulan boleh BON': js.replace("if (s.cara === 'Kredit') return 'Susulan tukar tidak bisa BON", "if (false) return 'Susulan tukar tidak bisa BON"),
            'keranjang susulan melebihi yang belum tercatat lolos diam-diam': js.replace("if (total > kurang + 499 && !yakinLebih) return 'Keranjang '", "if (false) return 'Keranjang '"),
            '"pengganti sudah tercatat" tidak meninggalkan tanda di retur': js.replace("penggantiDikonfirmasi: { penjualanId: String(penjualanId), pada:", "penggantiDikonfirmasiX: { penjualanId: String(penjualanId), pada:"),
            'QRIS ikut dibulatkan': js.replace("return (c === 'Tunai' || c === 'Kredit') && total > 0 ?", "return total > 0 ?"),
            'bon tidak dibulatkan (aturan lama)': js.replace("return (c === 'Tunai' || c === 'Kredit') && total > 0 ?", "return c === 'Tunai' && total > 0 ?"),
            'struk parkir tidak memegang stok': js.replace("s.antrean.map((a) => ({ beku: { items: barisPegang(a.beku.items), nama: a.beku.pelanggan } }))", "[]"),   # putaran 27: baris ½ karung dipegang sebagai 50 kg, literan wadah per merek asal
            'langit-langit stok diabaikan': js.replace("if (maks !== null && j > maks) {", "if (false) {"),
            'uang kurang dianggap lunas': js.replace("const kurang = s.cara === 'Tunai' && uang > 0 ? Math.max(0, perlu - uang) : 0;", "const kurang = 0;"),
            'sisa bon tanpa nama lolos': js.replace("if (t.sisaJadiBon && !nama) return", "if (false) return"),
            'nego di bawah modal tidak diberi tahu': js.replace("kabarAwas: p.status === 'bawahModal' };", "kabarAwas: false };"),
            'nego di bawah modal tanpa alasan dipakai (owner 7 Okt)': js.replace("if (!alasan) return P('perluAlasan'", "if (false) return P('perluAlasan'"),
            'penjualan batal ikut dihitung di hari ini': js.replace("const baris = ambilPenjualan().filter((p) => p.tanggal === iso);", "const baris = ambilPenjualanSemua().filter((p) => p.tanggal === iso);"),
            'harga kemasan 25 kg diabaikan (per kg menang)': js.replace("const hg = hargaKarungUtuh(hgNama, berat);", "const hg = { perUnit: Math.round((cariHargaKarungPerKg(merk) || 0) * berat) };"),
            'kantong literan tidak masuk HPP': js.replace("hppTotalSaatJual: Math.round((chip.hppPerKg || 0) * totalKg) + biayaK,", "hppTotalSaatJual: Math.round((chip.hppPerKg || 0) * totalKg),").replace("+ (k === 0 ? (t.biayaKemasanLiteran || 0) : 0);", "+ 0;"),   # putaran 27: literan wadah dihitung ulang saat dipecah
            'membuka struk lain MEMBUANG keranjang yang sedang jalan': js.replace("const dasar = s.keranjang.length ? parkir(s) : { antrean: s.antrean };", "const dasar = { antrean: s.antrean };"),
            # ---- putaran 2 ----
            'potongan tidak proporsional (semua ke baris pertama)': js.replace("idx.slice(0, -1).forEach((i) => { const b = Math.min(nilai[i], Math.round(total * nilai[i] / sub)); bagian[i] = b; sisa -= b; });", "idx.slice(0, 1).forEach((i) => { const b = Math.min(nilai[i], total); bagian[i] = b; sisa -= b; });"),   # JI-7: jangkar pindah ke bagiPotongan
            'pembulatan melekat ke baris PERTAMA': js.replace("for (let i = items.length - 1; i >= 0; i--) { if (items[i].hargaTotal > 0) { items[i].pembulatan = bulatNota; items[i].hargaTotal += bulatNota; break; } }", "for (let i = 0; i < items.length; i++) { if (items[i].hargaTotal > 0) { items[i].pembulatan = bulatNota; items[i].hargaTotal += bulatNota; break; } }"),
            'bayar sebagian dicatat Tunai (kekurangan hilang dari buku bon)': js.replace("if (cara !== 'Kredit' && uang > 0 && uang < tagihan) { bayarSebagian = uang; cara = 'Kredit'; }", "if (false) { }"),
            'pelunasan sebagian tidak dicatat': js.replace("if (bayarSebagian > 0) {\n    piutangId = w.idUnik();", "if (false) {\n    piutangId = w.idUnik();"),
            'kantong literan tidak dicatat terpakai': js.replace("if (d.kemasanLiteran && d.jumlahKemasanLiteranDipakai > 0) {\n      dokumen.push", "if (false) {\n      dokumen.push"),
            'KR1 dilewati untuk bon': js.replace("if (s.cara === 'Kredit' && !(s.antar && s.antar.cod)) { const nb = bonKeranjang(s, t); const k = nb > 0 ? alasanKunciKredit(s, nb) : null; if (k) return k; }", ""),
            'stok tidak dicek ulang saat mencatat': js.replace("const stok = periksaStokKeranjang(s); let tembus = [];   // pemeriksaan ulang TIDAK berubah (31b)", "const stok = ''; let tembus = [];"),   # putaran 31b: simpanNota memisahkan alasanTolak & periksaStokKeranjang
            # ---- audit 39b no. 8: struk nota bayar sebagian ----
            'struk bayar sebagian tidak mencari uang yang diterima': js.replace("const bb = bayarSaatBeli(nota);", "const bb = null;"),
            'pelunasan saat beli tanpa tautan nota': js.replace("notaTrxId: String(trxId), ", ""),
            'tautan pelunasan dicocokkan ke nota lain': js.replace("String(m.notaTrxId) === String(tautan)", "true"),
            'pencocokan pelunasan lama mengabaikan nama': js.replace("&& kunciPelanggan(m.namaPelanggan) === k\n", "\n"),
            'pencocokan pelunasan lama tanpa syarat tanggal': js.replace(" && m.tanggal === nota.tanggal && String(m.jam", " && String(m.jam"),
            'pencocokan pelunasan lama tanpa syarat jam': js.replace(" && String(m.jam || '') === String(nota.jam || '') && kunciPelanggan(m.namaPelanggan) === k", " && kunciPelanggan(m.namaPelanggan) === k"),
            'pencocokan pelunasan lama tanpa syarat catatan': js.replace("&& String(m.catatan || '').indexOf(ST_CATATAN_BAYAR_BELI) === 0 && sisaCatatan(m)", "&& sisaCatatan(m)"),
            'pencocokan pelunasan lama ikut memakai pelunasan bertautan': js.replace("const calon = semua.filter((m) => !ada(m.notaTrxId) && ", "const calon = semua.filter((m) => "),
            'pencocokan pelunasan lama tanpa angka yang menutup': js.replace(" && sisaCatatan(m) !== null && totalBeli.some((t) => Math.abs((Number(m.nominal) || 0) + sisaCatatan(m) - t) < 1));", ");"),
            'sisa nota ini = TOTAL (uang yang diterima tidak dikurangkan)': js.replace("sisaNota = sisaDari(nota.total - bb.nominal);", "sisaNota = nota.total;"),
            'saldo bon tanpa tanggal saat struk disusun': js.replace(" baris('  per ' + formatTanggal(sisaBonPer), '', { jenis: 'catatan' });", ""),
            'pembatalan tidak melepas pelunasan sebagian': js.replace("[].concat(notaTerakhir.piutangId || []).forEach((id) => hapus.push({ koleksi: 'piutangMutasi', id }));", ""),
            'isian layar bocor ke dokumen (label/satuan)': js.replace("    KOLOM_LAYAR_BARIS.forEach((k) => { delete d[k]; });", ""),   # putaran 27: + bendera ½ karung
            # ---- owner 18 Nov: pesanan JADI NOTA, lunas dari notanya ----
            'label pesanan kembali DIBAYAR': js.replace("dibayar: 'JADI NOTA', batal: 'BATAL' };", "dibayar: 'DIBAYAR', batal: 'BATAL' };"),
            'pesanan bon dianggap lunas': js.replace("if (baris.every((p) => caraBayarKunci(p) !== 'kredit')) return lunas;", "return lunas;"),
            'ringkasan nota tidak menyebut bon pesanan': js.replace("(bayarSebagian > 0 ? 'sisanya bon' : 'bon') + ' — lunas setelah dibayar'", "'LUNAS'"),
            # ---- putaran 3 ----
            'repacking tidak menimba kolam kg (stok karung tidak turun)': js.replace("(t.jenis === 'karung' || t.jenis === 'literan' || t.jenis === 'repacking')", "(t.jenis === 'karung' || t.jenis === 'literan')"),
            'repacking tanpa langit-langit kg': js.replace("if (chip.jalur === 'repack') return bebasKg(chip.kunci);", "if (chip.jalur === 'repack') return null;"),
            'bonus ikut ditagih (uang = unit + bonus)': js.replace("const nilai = (pakaiPas ? pas : Math.round(t.hargaSatuan * t.jumlah)) + (t.upahRepack || 0);", "const nilai = (pakaiPas ? pas : Math.round(t.hargaSatuan * (t.jumlahUnit || t.jumlah))) + (t.upahRepack || 0);"),
            'bonus tidak memotong stok & HPP': js.replace("const bonus = bonusBulat(e.bonusUnit, 1); const unit = j + bonus;", "const bonus = bonusBulat(e.bonusUnit, 1); const unit = j;"),
            'pemeriksaan stok buta bonus': js.replace("const butuhStok = (t) => (t.jenis === 'kemasan' ? t.jumlah + (t.bonusUnit || 0)", "const butuhStok = (t) => (t.jenis === 'kemasan' ? t.jumlah"),
            'pengganti retur tetap memakan omzet': js.replace("if (penggantiRetur) { t.penggantiRetur = true; t.nilaiBarangPengganti = nilai; t.hargaTotal = 0; }", "if (penggantiRetur) { t.penggantiRetur = true; t.nilaiBarangPengganti = nilai; t.hargaTotal = nilai; }"),
            'penjaga model B dilewati (tukar bernota tidak diperingatkan)': js.replace("if (nyalakan && s.penggantiTanya !== id) {", "if (false) {"),
            'pesanan tidak ditutup saat nota dicatat': js.replace("if (ps && pesananBelumTuntas(ps)) { dokumen.push(pesananGanti(ps, 'dibayar', w, trxId));", "if (false) { dokumen.push(pesananGanti(ps, 'dibayar', w, trxId));"),
            'parkir melepas ikatan pesanan (pindah ke pembeli berikutnya)': js.replace("potongan: s.potongan, pesananId: s.pesananId || null, tukar:", "potongan: s.potongan, pesananId: null, tukar:"),
            'pembatalan nota tidak memulihkan pesanan': js.replace("if (ps && ps.status === 'dibayar' && String(ps.trxIdJual) === String(notaTerakhir.trxId)) dokumen.push", "if (false) dokumen.push"),
            'pesanan bisa langsung DIBAYAR tanpa nota (majukan dua kali)': js.replace("if (ps.status !== 'dipesan') return { tolak:", "if (false) return { tolak:"),
            'nota atas pesanan yang sudah batal tetap lolos': js.replace("if (s.pesananId) { const ps = ambilPesananDoc(s.pesananId); if (!ps || !pesananBelumTuntas(ps)) return", "if (false) { return"),
            # ---- putaran 4: retur & tukar ----
            'nilai retur ikut memuat pembulatan tunai nota': js.replace("const bersih = (p.hargaTotal || 0) - (p.pembulatan || 0);", "const bersih = (p.hargaTotal || 0);"),
            'retur melebihi sisa nota lolos': js.replace("if (!n.perKg && jml > d.sisa) return { tolak: rtKalimatLebih(d, jml) };", ""),
            'retur yang sudah terjadi tidak mengurangi sisa nota': js.replace(".reduce((a, r) => a + (r.jumlahDikembalikan || 0), 0);\n    const sisa", ".reduce((a, r) => a + 0, 0);\n    const sisa"),
            'SBW-7: retur kemasan utuh tidak menyimpan modal kembali': js.replace("return sk ? Object.assign(d, { hppKembali: Math.round((Number(d.jumlahUnit) || 0) * (sk.hppRataRataPerUnit || 0)) }) : d;", "return d;"),
            'SBW-7: retur bernota (refund) ditulis tanpa cap modal kembali': js.replace("  const dokumen = [{ koleksi: 'retur', data: capModalKembali(draf) }];\n", "  const dokumen = [{ koleksi: 'retur', data: draf }];\n", 1),
            '39b-37: nota BON di-refund dari laci (bukan potong bon)': js.replace("  if (r.d.bon) return susunReturBon(s, w, r);\n", ""),
            '39b-37: nota BON kembali ditolak (rtDasarNota apa adanya)': js.replace("if (caraBayarKunci(t) !== 'kredit') return ajDasarRetur(t, rtDasarNotaBonus);", "return ajDasarRetur(t, rtDasarNotaBonus);"),   # paket 8 Des: penjaga bonus karung
            '39b-37: retur nota BON tanpa mutasi piutang (bon tidak turun)': js.replace("const dokumen = [{ koleksi: 'retur', data: capModalKembali(draf) }, { koleksi: 'piutangMutasi', data: mutasi }];", "const dokumen = [{ koleksi: 'retur', data: capModalKembali(draf) }];"),
            '39b-37: tukar nota BON lolos': js.replace("if (s.rtPenyelesaian === 'tukar') return { tolak: 'Nota BON tidak bisa ditukar langsung", "if (false) return { tolak: 'Nota BON tidak bisa ditukar langsung"),
            '39b-37 U37-U1: nota yang sudah diretur memotong bon boleh diurungkan (bon jadi minus)': js.replace("const tolakRb = tolakBatalReturBon(baris.map((p) => p.id)); if (tolakRb) return { tolak: tolakRb };", ""),
            '39b-37 U37-U1: karcis yang sudah diretur memotong bon boleh dibatalkan (bon jadi minus)': js.replace("const tolakRb = tolakBatalReturBon([p.id]); if (tolakRb) return { tolak: tolakRb };", ""),
            '39b-37 U37-U1: penjaga batal juga menahan retur uang kembali (bukan hanya yang memotong bon)': js.replace("const r = ambilRetur().filter((x) => (Number(x.potongBon) || 0) > 0 && k.indexOf(String(x.notaAsalId)) >= 0); if (!r.length) return null;", "const r = ambilRetur().filter((x) => k.indexOf(String(x.notaAsalId)) >= 0); if (!r.length) return null;"),
            'alasan retur tidak wajib': js.replace("if (!catatan) return { tolak: 'Pilih / isi alasan retur dulu", "if (false) return { tolak: 'Pilih / isi alasan retur dulu"),
            'kondisi barang tidak wajib dijawab': js.replace("if (s.rtKondisi !== 'utuh' && s.rtKondisi !== 'tidak_utuh') return", "if (false) return"),
            'barang rusak tidak masuk karantina': js.replace("if (draf.kondisi === 'tidak_utuh') dokumen.push(dokumenKarantina(draf));", ""),
            'menimpa nominal boleh MENAIKKAN': js.replace("if (nominal > nilai) return { tolak:", "if (false) return { tolak:"),
            'kemasan boleh diretur pecahan unit': js.replace("if (d.satuan === 'unit' && !n.perKg && Math.round(jml) !== jml) return", "if (false) return"),
            'tukar menulis retur SEKARANG (tanpa pengganti → kas kurang)': js.replace("if (draf.penyelesaian === 'tukar') {", "if (false) {"),
            'kredit tukar tidak dipotong dari tagihan': js.replace("const kredit = s.tukar ? Math.round(s.tukar.kredit || 0) : 0;", "const kredit = 0;"),
            'pembulatan tukar atas keranjang penuh, bukan selisih': js.replace("const bulatNota = bulatKeranjang(Object.assign({}, s, { cara }), totalSetelahPot - kreditTukar + ongkir);", "const bulatNota = bulatKeranjang(Object.assign({}, s, { cara }), totalSetelahPot + ongkir);"),
            'tukar boleh dicatat BON': js.replace("if (s.cara === 'Kredit') return 'Tukar tidak bisa dicatat BON", "if (false) return 'Tukar tidak bisa dicatat BON"),
            'tukar boleh dibayar sebagian': js.replace("if (t.uang > 0 && t.uang < t.total) return 'Tukar tidak bisa dibayar sebagian", "if (false) return 'Tukar tidak bisa dibayar sebagian"),
            # owner 19 Des 2026: pengganti lebih murah kini SAH (satu nota, toko kembalikan selisihnya) — yang dijaga: hanya TUNAI dari laci, dibulatkan ke bawah
            'tukar lebih murah lewat QRIS lolos': js.replace("if (t.bersih < 0 && bakuCaraBayar(s.cara) !== 'Tunai') return", "if (false) return"),
            'tukar lebih murah dibulatkan ke atas (toko kembalikan lebih)': js.replace("return -bersih - uangKembaliBulat(-bersih);", "return Math.floor(bersih / 500) * 500 - bersih;"),
            'keranjang kosong sesudah ikat tukar sudah menyebut toko kembalikan': js.replace("dikembalikanToko: s.tukar && s.keranjang.length && total < 0 ? -total : 0", "dikembalikanToko: s.tukar && total < 0 ? -total : 0"),
            'ringkasan tukar lebih murah menyebut kembalian tanpa uang diterima': js.replace("else if (uang > 0 && uang > totalBayar - kreditTukar) ket.push('kembalian '", "else if (uang > totalBayar - kreditTukar) ket.push('kembalian '"),
            'PAS tukar lebih murah jadi uang diterima minus': js.replace("return { uang: Math.max(0, hitungTagihan(s).perlu) };", "return { uang: hitungTagihan(s).perlu };"),
            'struk tukar lebih murah tanpa DIKEMBALIKAN TOKO': js.replace("if (Number(hT.dikembalikanToko) > 0) baris('DIKEMBALIKAN TOKO'", "if (false) baris('DIKEMBALIKAN TOKO'"),
            'uang kembali retur tidak dibulatkan': js.replace("nominal = uangKembaliBulat(nilai);", "nominal = nilai;"),
            'kemasan dibuka tidak otomatis karantina': js.replace("const kondisi = n.perKg ? 'tidak_utuh' : s.rtKondisi;", "const kondisi = s.rtKondisi;"),
            'kemasan dibuka dihitung per unit, bukan per kg': js.replace("const jml = perKg ? Math.round(ketik / uk * 10000) / 10000 : ketik;", "const jml = ketik;"),
            'struk retur tanpa UANG KEMBALI': js.replace("baris('UANG KEMBALI', RP(uang)", "baris('UANG', RP(uang)"),
            'Riwayat menawarkan struk retur untuk tukar': js.replace("k.indexOf(String(r.notaAsalId)) >= 0 && r.penyelesaian !== 'tukar')", "k.indexOf(String(r.notaAsalId)) >= 0)"),
            'penjualan pengganti tanpa tukarReturId': js.replace("if (tk) d.tukarReturId = String(tk.susulanReturId || tk.returDraf.id);", ""),
            'retur tukar tidak ikut ditulis bersama notanya': js.replace("    dokumen.push({ koleksi: 'retur', data: capModalKembali(rd) });\n", ""),
            'kembalian tukar dihitung dari nilai keranjang': js.replace("d.kembalian = Math.max(0, uang - (totalBayar - kreditTukar));", "d.kembalian = Math.max(0, uang - totalBayar);"),
            'pembatalan nota tukar meninggalkan returnya': js.replace("if (notaTerakhir.retur) { hapus.push({ koleksi: 'retur', id: notaTerakhir.retur.id });", "if (false) { hapus.push({ koleksi: 'retur', id: notaTerakhir.retur.id });"),
            'parkir melepas ikatan tukar': js.replace("pesananId: s.pesananId || null, tukar: s.tukar || null, pada:", "pesananId: s.pesananId || null, tukar: null, pada:"),
            'draf tukar tidak dibaca ulang saat mencatat': js.replace("const cek = cekDrafTukar(s.tukar.returDraf); if (cek) return cek;", ""),
            # ---- putaran 6: tata letak & wadah ----
            'kartu kemasan tidak diurutkan termurah per kg': js.replace("return g.sort((a, b) => a.perKg - b.perKg || a.judul.localeCompare(b.judul));", "return g.sort((a, b) => b.perKg - a.perKg || a.judul.localeCompare(b.judul));"),
            'kemasan tidak dikelompokkan per nama': js.replace("kelompokkan(daftar || [], (c) => String(c.nama || ''),", "kelompokkan(daftar || [], (c) => 0,"),
            'ukuran di kartu kemasan besar dulu': js.replace("x.daftar.sort((a, b) => (a.ukuranKg || 0) - (b.ukuranKg || 0));", "x.daftar.sort((a, b) => (b.ukuranKg || 0) - (a.ukuranKg || 0));"),
            'wadah yang belum pernah ditandai digambar PENUH (ditebak)': js.replace("if (!tanda && !aktif) return { wadah: true, diketahui: false, penuhKg: WADAH_PENUH, puncakKg: WADAH_PUNCAK, takarKg: atur.takarKg };", "if (!tanda && !aktif) return { wadah: true, diketahui: true, sisaKg: 50, gunung: 1, dalam: 1, perluIsi: false };"),
            'literan SEBELUM tanda isi ulang ikut mengurangi': js.replace("a + (wbDariWadah(p, merk) && wdSesudah(p, tanda) ? (p.totalKg || 0) : 0), 0);", "a + (wbDariWadah(p, merk) ? (p.totalKg || 0) : 0), 0);"),
            'keranjang tidak menurunkan gunung': js.replace("const dipegang = literKeranjang(s && s.keranjang) +", "const dipegang = 0 * literKeranjang(s && s.keranjang) + 0 *"),
            '50 kg masih digambar menggunung (rata tidak sejajar bibir kotak)': js.replace("gunung: WADAH_PUNCAK > WADAH_PENUH ? Math.max(0, Math.min(1, (sisaKg - WADAH_PENUH) / (WADAH_PUNCAK - WADAH_PENUH))) : 0,", "gunung: Math.max(0, Math.min(1, sisaKg / WADAH_PENUH)),"),
            'tidak pernah minta isi ulang': js.replace("perluIsi: nyata <= WADAH_ULANG,", "perluIsi: false,"),
            'pratinjau takar yang belum dicatat mematikan permintaan isi ulang': js.replace("perluIsi: nyata <= WADAH_ULANG,", "perluIsi: sisaKg <= WADAH_ULANG,"),
            'kelebihan jual sesudah tanda disembunyikan': js.replace("lewat: sisaKg < 0 ? wdB2(-sisaKg) : 0,", "lewat: 0,"),
            'tanda isi ulang satu wadah mengisi semua wadah': js.replace("semua.filter((w) => w.wadah === merk && w.tipe === 'isi')", "semua.filter((w) => w.tipe === 'isi')"),
            'karung/kemasan ikut mengurangi wadah': js.replace("return !!p && p.jenis === 'literan' && (p.dariWadah ?", "return !!p && (p.dariWadah ?"),   # putaran 27: aturan "baris literan dari wadah" satu tempat (wbDariWadah)
            # ---- koreksi owner 19 Sep: takar demi takar dari karung di belakang wadah ----
            'takar yang dicatat tidak menaikkan isi wadah': js.replace(": wdB2(isi + dituang - terjual - dipegang);", ": wdB2(isi - terjual - dipegang);"),
            'takar wadah lain ikut menaikkan wadah ini': js.replace("a + (t.tipe === 'takar' && t.wadah === merk && sejak(t) ? (Number(t.kg) || 0) : 0), 0);", "a + (t.tipe === 'takar' && sejak(t) ? (Number(t.kg) || 0) : 0), 0);"),
            'takar SEBELUM titik samakan ikut dihitung': js.replace("a + (t.tipe === 'takar' && t.wadah === merk && sejak(t) ? (Number(t.kg) || 0) : 0), 0);", "a + (t.tipe === 'takar' && t.wadah === merk ? (Number(t.kg) || 0) : 0), 0);"),
            'isian melebihi batas menggunung lolos (dipotong diam-diam)': js.replace("if (h.lewat) return { tolak: 'Isian ini membuat wadah jadi '", "if (false) return { tolak: 'Isian ini membuat wadah jadi '"),
            'takar tidak mengurangi karung di belakang wadah': js.replace("const sisa = wdB2(masuk - diambil); const akhir", "const sisa = wdB2(masuk); const akhir"),
            'takar campuran membebani SEMUA karung (bukan nama masing-masing)': js.replace("b + (x.merk === merk && wdLokasiSumber(x, daftar) === L ? (Number(x.kg) || 0) : 0), 0)", "b + (wdLokasiSumber(x, daftar) === L ? (Number(x.kg) || 0) : 0), 0)"),
            'takar sebelum karung dibuka ikut mengurangi karung itu': js.replace("(t.tipe === 'takar' && wdSesudah(t, mulai) ?", "(t.tipe === 'takar' && true ?"),
            'karung habis tidak diganti (karung di belakang jadi minus diam-diam)': js.replace("const buka = !jenisK && kurang > 0.0001 ? Math.ceil(", "const buka = false ? Math.ceil("),
            'karung yang belum pernah ditandai dibuka diam-diam': js.replace("const kurang = seadanya ? 0 : k.diketahui ? kg - k.sisaKg : (bukuBelakang ? kg : 0);", "const kurang = seadanya ? 0 : kg - (k.sisaKg || 0);"),
            'samakan karung bukan titik hitung baru (karung lama ikut dijumlah)': js.replace("k.tipe === 'karung' && diSini(k) && (!dasar || wdSesudah(k, dasar)));", "k.tipe === 'karung' && diSini(k));"),
            'sampai rata dibulatkan ke ATAS (melewati target)': js.replace("const putaran = Math.max(0, Math.floor((targetKg - w.sisaNyataKg + 0.0001) /", "const putaran = Math.max(0, Math.ceil((targetKg - w.sisaNyataKg + 0.0001) /"),
            'sampai rata merusak perbandingan campuran': js.replace("const pola = dasar.map((x) => ({ merk: x.merk, takar: Math.round(Number(x.takar)) / g }));", "const pola = dasar.map((x) => ({ merk: x.merk, takar: 1 }));"),
            'aturan mustahil diterima (menggunung di bawah rata)': js.replace("if (!(puncak >= penuh)) return { tolak:", "if (false) return { tolak:"),
            'satu beras boleh punya dua wadah': js.replace("if (kembar) return { tolak:", "if (false) return { tolak:"),
            'angka takar dari owner diabaikan (tetap 1,8 kg)': js.replace("const takarKg = a && Number(a.takarKg) > 0 ? Number(a.takarKg) : WADAH_TAKAR_KG;", "const takarKg = WADAH_TAKAR_KG;"),
            'batas menggunung dari owner diabaikan': js.replace("const puncakKg = a && Number(a.puncakKg) >= penuhKg ? Number(a.puncakKg) :", "const puncakKg = false ? 0 :"),
            'urutan posisi wadah dari owner diabaikan': js.replace("const daftar = a && Array.isArray(a.daftar) && a.daftar.length ? a.daftar.map(String) : DAFTAR_WADAH.slice();\n  const resep", "const daftar = DAFTAR_WADAH.slice();\n  const resep"),
            'samakan wadah di atas batas menggunung diterima': js.replace("if (!(kg >= 0) || kg > atur.puncakKg) return { tolak: 'Isi wadah harus", "if (false) return { tolak: 'Isi wadah harus"),
            'tumpukan gudang lupa mengurangi karung terbuka (buka karung tidak menurunkan gudang)': js.replace("const kg = wdB2(namaKg - diBelakang - diWadah); const berat", "const kg = wdB2(namaKg - diWadah); const berat"),
            # ---- owner 21 Sep: rantai stok bertingkat, karung di belakang wadah bernama ----
            'nama karung di belakang wadah diabaikan (selalu nama wadahnya)': js.replace("return { wadah, merk: a ? String(a.merk) : wadah, dariCatatan: !!a, kosong: !a && !!t, terakhirMerk: t ? asal(t.merk) : '',", "return { wadah, merk: wadah, dariCatatan: !!a, kosong: !a && !!t, terakhirMerk: t ? asal(t.merk) : '',"),
            'karung bahan campuran (lepas) mengaku di belakang wadah senama': js.replace("(d.wadah ? String(d.wadah) : d.lepas ? '' : (daftar.indexOf(String(d.merk)) >= 0 ? String(d.merk) : ''))", "(d.wadah ? String(d.wadah) : (daftar.indexOf(String(d.merk)) >= 0 ? String(d.merk) : ''))"),
            'catatan karung lama (tanpa kolom wadah) tidak dikenali lagi': js.replace("(d.wadah ? String(d.wadah) : d.lepas ? '' : (daftar.indexOf(String(d.merk)) >= 0 ? String(d.merk) : ''))", "(d.wadah ? String(d.wadah) : '')"),
            'kolam karung per NAMA saja, bukan per tempat (satu karung dipakai dua wadah — temuan tinjau)': js.replace("const diSini = (k) => k.merk === merk && wdLokasiDoc(k, daftar) === L;", "const diSini = (k) => k.merk === merk;"),
            'takar dari tempat lain ikut memotong kolam ini': js.replace("b + (x.merk === merk && wdLokasiSumber(x, daftar) === L ? (Number(x.kg) || 0) : 0), 0)", "b + (x.merk === merk ? (Number(x.kg) || 0) : 0), 0)"),
            'takar tidak mencatat dari tempat mana karungnya diambil': js.replace("sumber: h.sumber.map((x) => Object.assign({ merk: x.merk, takar: x.takar, kg: x.kg, dari: x.dari }, x.seadanya ? { seadanya: true, kgMinta: x.kgMinta } : {})), bukuAsal: true } });", "sumber: h.sumber.map((x) => Object.assign({ merk: x.merk, takar: x.takar, kg: x.kg }, x.seadanya ? { seadanya: true, kgMinta: x.kgMinta } : {})), bukuAsal: true } });"),
            'nota literan di menit yang sama sesudah samakan tidak dipotong (pemutus seri cuma menit)': js.replace("wbDariWadah(p, merk) && wdSesudah(p, tanda) ?", "wbDariWadah(p, merk) && ((p.tanggal || '') + ' ' + (p.jam || '')) > ((tanda.tanggal || '') + ' ' + (tanda.jam || '')) ?"),
            'rework karantina dianggap hitungan gudang (pindahan nama dibuang, beras dihitung dua kali)': js.replace("if (o.merk && hitunganFisik(o) && (!cocokAkhir[o.merk]", "if (o.merk && (!cocokAkhir[o.merk]"),
            'campuran satu baris yang menyalin karung di belakang wadah ikut disimpan (terpaku ke nama lama)': js.replace("(r[0].merk === m || r[0].merk === bawaan) && r[0].takar === 1", "r[0].merk === m && r[0].takar === 1"),
            'samakan karung dengan kotak kosong menulis 0 kg': js.replace("if (String(isiKg === undefined || isiKg === null ? '' : isiKg).trim() === '') return { tolak:", "if (false) return { tolak:"),
            'tuts koma ditolak untuk karung (setengah karung tidak bisa diketik)': js.replace("(s.pilih && (s.pilih.jalur === 'kemasan' || s.pilih.jalur === 'wadah')))", "(s.pilih && s.pilih.jalur !== 'literan' && s.pilih.jalur !== 'repack'))"),
            # ---- PUTARAN 27 (Bagian 5): takar tidak lagi memindah buku (keputusan owner 27 Sep menggantikan pindah buku 22 Sep) — tiga kontrol pindah buku diganti 1:1
            'takar tanpa tanda bukuAsal (isi kembali dianggap milik nama wadah)': js.replace("x.seadanya ? { seadanya: true, kgMinta: x.kgMinta } : {})), bukuAsal: true } });", "x.seadanya ? { seadanya: true, kgMinta: x.kgMinta } : {})) } });"),
            'komposisi wadah mengabaikan merek asal takar (semua jadi milik nama wadah)': js.replace("tambah(t.bukuAsal ? String(x.merk || '') : String(W), Number(x.kg) || 0)", "tambah(String(W), Number(x.kg) || 0)"),
            'rantai stok melupakan bagian merek di wadah (tumpukan tidak dikurangi isi wadah)': js.replace("const diWadah = wdB2(bagian[merk] || 0);", "const diWadah = wdB2(0);"),
            'takar bukuAsal ikut dihitung pindah nama di layar (dua kali: komposisi + pindah nama)': js.replace("    if (t.bukuAsal) return;   // putaran 27", "    if (false) return;   // putaran 27"),
            'takar senama selalu mengambil dari karung di belakang wadah lain (bukan wadahnya sendiri)': js.replace("if (karungUntukWadah(wadah).merk === merk) return wadah;", "if (false) return wadah;"),
            'buka karung tidak mencatat di belakang wadah mana': js.replace("tipe: 'karung', merk, kg }, kgPilih ? { penuhKg: berat, sebagian: true } : {}, di ? { wadah: di } : { lepas: true }, masuk ?", "tipe: 'karung', merk, kg }, kgPilih ? { penuhKg: berat, sebagian: true } : {}, { lepas: true }, masuk ?"),   # owner 15 Des: kg bebas
            'karung otomatis tidak mencatat di belakang wadah mana': js.replace("kg: berat, otomatis: true }, x.dari ? { wadah: x.dari } : { lepas: true }) });", "kg: berat, otomatis: true }, { lepas: true }) });"),
            'nama yang tidak ada di buku gudang boleh dibuka': js.replace("if (!t.adaBuku) return { tolak: merk + ' tidak ada di buku gudang", "if (false) return { tolak: merk + ' tidak ada di buku gudang"),
            'takar karung nama lain tidak pindah nama (tumpukan karung asal naik lagi saat ditakar)': js.replace("const namaKg = wdB2(buku.sisaKg - keluarKg + masukKg);", "const namaKg = wdB2(buku.sisaKg);"),
            'pindah nama cuma dicatat keluar (wadah tujuan tidak menerima)': js.replace("const namaKg = wdB2(buku.sisaKg - keluarKg + masukKg);", "const namaKg = wdB2(buku.sisaKg - keluarKg);"),
            'pindahan SEBELUM hitungan gudang terakhir ikut dihitung (dipotong dua kali)': js.replace("if (!cocokAkhir[x.merk] || wdSesudah(t, cocokAkhir[x.merk])) keluar", "if (true) keluar"),
            'hitungan tumpukan memakai angka terjepit nol (lupa catat isi ulang menggeser tumpukan diam-diam)': js.replace("const diWadah = wdB2(bagian[merk] || 0);", "const diWadah = wdB2(Math.max(0, bagian[merk] || 0));"),   # putaran 27: bagian di wadah dari komposisi (mentah)
            'campuran bawaan tidak mengikuti karung di belakang wadah': js.replace(": [{ merk: karungUntukWadah(merk).merk, takar: 1 }]; }", ": [{ merk, takar: 1 }]; }"),
            'calon karung memuat nama yang tumpukannya sudah habis': js.replace(".filter((t) => t.adaBuku && t.kg > 0);\n}", ".filter((t) => t.adaBuku);\n}"),
            'dokumen retur membawa kunci yang tidak dikenal sistem lama': js.replace("kondisi, penyelesaian: s.rtPenyelesaian === 'tukar'", "kunciAsingUji: 1, kondisi, penyelesaian: s.rtPenyelesaian === 'tukar'"),
            'dokumen karantina membawa kunci yang tidak dikenal sistem lama': js.replace("statusTindakan: 'belum_diputuskan' } };", "statusTindakan: 'belum_diputuskan', kunciAsingUji: 1 } };"),
            'dua tukar diikat ke satu keranjang': js.replace("if (s.tukar) return { kabar: 'Keranjang ini MASIH terikat tukar: '", "if (false) return { kabar: 'Keranjang ini MASIH terikat tukar: '"),
            # ---- 39b no. 9: buka kredit sekali milik struk ----
            '39b-9: parkir tidak menutup buka kredit (bocor ke pembeli berikutnya)': js.replace("penggantiTanya: null, kreditDibuka: false, antar: null,\n    aktifId: s.idBerikut", "penggantiTanya: null, antar: null,\n    aktifId: s.idBerikut"),
            '39b-9: struk parkir tidak membawa buka kredit': js.replace("toISOString(), kreditDibuka: !!s.kreditDibuka, antar: s.antar || null };", "toISOString(), antar: s.antar || null };"),
            '39b-9: struk dibuka lagi tanpa buka kreditnya': js.replace("kreditDibuka: !!a.beku.kreditDibuka, antar: a.beku.antar || null, aktifId: id,", "antar: a.beku.antar || null, aktifId: id,"),
            # ---- putaran 15: wadah dijual ----
            'wadah tanpa harga jual ikut tampil di rak': js.replace("return daftarJenisWadah().filter((d) => harga[d.jenis] && (!d.lama || stokWadah(d.jenis).sisaBuku > 0) && (!(d.karungBekas && d.jenis !== KB_CAMPUR) || stokWadah(d.jenis).sisaBuku > 0)).map((d) => {", "return daftarJenisWadah().filter((d) => !d.lama).map((d) => { harga[d.jenis] = harga[d.jenis] || { harga: 0 };"),   # owner 15 Des: + karung bekas per merek
            'wadah dijual tidak memotong buku kantong (tanpa dokumen pakai)': js.replace("if (d.jenis === 'wadah' && d.jenisWadah && d.jumlahUnit > 0) {", "if (false) {"),
            'langit-langit buku kantong diabaikan untuk wadah': js.replace("if (chip.jalur === 'wadah') return bebasWadah(chip.kunci, wadahDipegang(chip.kunci));", "if (chip.jalur === 'wadah') return null;"),
            'wadah tanpa modal ditulis HPP 0 (mesin laba menganggapnya margin penuh)': js.replace("if (chip.adaModal) t.hppTotalSaatJual = Math.round(chip.modal * j);", "t.hppTotalSaatJual = chip.adaModal ? Math.round(chip.modal * j) : 0;"),
            'modal kantong dipakai walau buku belinya kosong (Rp0 jadi modal)': js.replace("const ada = (st.totalBeli || 0) > 0 && (st.hppPerPcs || 0) > 0;", "const ada = true;"),
            'wadah ditanggung toko tidak masuk HPP baris repack': js.replace("t.kemasanRepack = e.kemasanRepack; t.jumlahKemasanRepackDipakai = b.lembar; t.biayaKemasanRepack = b.biaya; t.hppTotalSaatJual += b.biaya;", "t.kemasanRepack = e.kemasanRepack; t.jumlahKemasanRepackDipakai = b.lembar; t.biayaKemasanRepack = b.biaya;"),
            'upah repack tidak ikut ditagih': js.replace("const nilai = (pakaiPas ? pas : Math.round(t.hargaSatuan * t.jumlah)) + (t.upahRepack || 0);", "const nilai = (pakaiPas ? pas : Math.round(t.hargaSatuan * t.jumlah));"),
            'wadah & upah hilang saat baris repack dibangun ulang (+1 kg)': js.replace("kemasanRepack: t.kemasanRepack, jumlahKemasanRepack: t.jumlahKemasanRepackDipakai, upahRepack: t.upahRepack, pakaiGrosir: !!t.pakaiGrosir,\n", "pakaiGrosir: !!t.pakaiGrosir,\n"),
            'pembatalan tidak memulihkan buku kantong wadah': js.replace("baris.forEach((p) => { if (p.jenis === 'wadah' && p.jenisWadah) hapus.push({ koleksi: koleksiWadah(p.jenisWadah), id: p.id + 1 });", "baris.forEach((p) => { if (false) hapus.push({ koleksi: koleksiWadah(p.jenisWadah), id: p.id + 1 });"),
            'lantai Rp100/lembar dilewati (Rp50 diterima)': js.replace("if (n > 0 && n < WJ_LANTAI_LEMBAR) { salah.push(d.label + ': ' + RP(n) + ' per lembar'); return; }", ""),
            'saran lembar dibulatkan ke bawah': js.replace("return Math.max(1, Math.ceil(Math.round(k / d.ukuranKg * 1000) / 1000));", "return Math.max(1, Math.floor(Math.round(k / d.ukuranKg * 1000) / 1000));"),
            'struk parkir tidak memegang lembar wadah': js.replace("function wadahDipegangParkir(jenis) { return _antreanKini.reduce(", "function wadahDipegangParkir(jenis) { return [].reduce("),
            # ---- putaran 15: struk ----
            'TOTAL struk bukan jumlah hargaTotal': js.replace("total: pakai.reduce((a, x) => a + (x.hargaTotal || 0), 0),", "total: pakai.reduce((a, x) => a + kotorBaris(x), 0),"),
            'potongan tidak tertulis di struk': js.replace(" baris('Potongan', '−' + RP(pot), { jenis: 'ringkas' }); }", " }"),
            'sisa bon selalu ikut walau dimatikan': js.replace("if (S.bon && nota.nama) { const r = hitungPiutang()", "if (nota.nama) { const r = hitungPiutang()"),
            'kolom 80 mm sama dengan 58 mm': js.replace("const ST_KOLOM = { 58: 30, 80: 42 };", "const ST_KOLOM = { 58: 30, 80: 30 };"),
            'pilihan pelanggan tidak mengalahkan aturan': js.replace("if (p === 'tidak') return { cetak: false, wa: false, teks: 'tidak (pilihan ' + ntTampil(nota.nama) + ')' };", ""),   # B2 (8 Des): kalimat menyebut nama tampil
            'aturan WA bon menyala untuk nota tunai juga': js.replace("const wa = A.oto.wa === 'semua' || (A.oto.wa === 'bon' && nota.cara === 'Kredit');", "const wa = A.oto.wa === 'semua' || A.oto.wa === 'bon';"),
            'kop tidak dari setelan owner': js.replace("baris(A.kop.nama.toUpperCase(), '', { tebal: true, tengah: true, jenis: 'kop' });", "baris('TOKO BERAS M.IQBAL', '', { tebal: true, tengah: true, jenis: 'kop' });"),
            'kembalian tidak tertulis': js.replace("if (nota.uangDiterima > 0) { baris('Uang diterima', RP(nota.uangDiterima + (bonLama ? bonLama.nominal : 0)), { jenis: 'bayar' }); if (nota.kembalian > 0) baris('Kembali', RP(nota.kembalian), { jenis: 'bayar' }); }", ""),   # 16 Des 2026: uang diterima memuat bon lama yang dibayar sekalian
            'nota dibatalkan disusun seolah masih berlaku': js.replace("  else if (!nota.berlaku) baris('(catatan ini sudah ' + (nota.dibatalkan ? 'dibatalkan' : 'dikoreksi') + ')', '', { jenis: 'catatan', tebal: true });", ""),
            'setelan kertas 70 mm diterima': js.replace("const kertas = Number(a.kertas); if (!ST_KOLOM[kertas]) return { tolak: 'Lebar kertas hanya 58 atau 80 mm' };", "const kertas = Number(a.kertas);"),
        }
        kode = 0
        rusak_kanvas = {
            'kanvas: tulisan Sertifikat tanpa goresan tepi': KANVAS.replace('const tb = stTebalHuruf(f, k);', 'const tb = 0;'),
            'kanvas: teks digambar langsung tanpa isiHuruf': KANVAS.replace("c.textAlign = align || 'left'; isiHuruf(t, x, yb, tb); return;", "c.textAlign = align || 'left'; c.fillText(t, x, yb); return;"),
            'kanvas: logo struk kembali huruf M dari font': KANVAS.replace("export function gambarLogoToko(c, cx, y, h) { return lgGambarKanvas(c, cx, y, h, '#000'); }", "export function gambarLogoToko(c, cx, y, h) { c.fillText('M', cx, y + h); return h; }"),
            'kanvas: label bayar kembali Jost 400': KANVAS.replace('F_SANS(b.tebal ? 600 : 500, P(20))', 'F_SANS(b.tebal ? 600 : 400, P(20))'),
            'kanvas: label Tanggal/Pembeli bukan Cinzel': KANVAS.replace('const F_LABEL = F_CIN(700, P(15));', 'const F_LABEL = F_SANS(500, P(15));'),
            'kanvas: baris rincian kembali ke Cormorant miring': KANVAS.replace('tulis(t, F_SANS(500, P(19)), L + P(10), y + P(16));', 'tulis(t, F_ITA(500, P(20)), L + P(10), y + P(16));'),
        }
        for nama, isi in rusak_kanvas.items():
            if isi == KANVAS: print('KONTROL BASI  ' + nama); kode = 3; continue
            g = cek_kanvas(isi)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:110] if g else '-'))
            if not g: kode = 3
        for nama, isi in rusak.items():
            if isi == js: print('KONTROL BASI  ' + nama); kode = 3; continue
            l, g = utama(isi)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:110] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = utama(js)
    print('KOTAK PASIR: %d lulus · %d gagal' % (l, len(g))); [print('   ✗ ' + x) for x in g]
    cad = sorted(glob.glob(os.path.join(AKAR, 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '_arsip-mockup', 'backup-batch-*.json')), key=os.path.basename)   # cadangan toko boleh di akar, _privat/ atau _arsip-mockup/ (semua di-gitignore); yang terbaru menurut tanggal di namanya
    if cad:
        c = json.load(open(cad[-1], encoding='utf-8'))
        h, e = jalan(js + '\nvar CAD = ' + json.dumps(c) + ';\n' + ASAP)
        if h is None: print('ASAP DATA TOKO: JSC JATUH ' + e); g.append('asap')
        else: print('ASAP DATA TOKO (%s): rak karung %d · kemasan %d · literan %d · repack %d · pesanan aktif %d · sering %d · pelanggan %d · chip tanpa harga %d · kunci dokumen asing %s' % (os.path.basename(cad[-1]), h['karung'], h['kemasan'], h['literan'], h['repack'], h['pesanan'], h['sering'], h['pelanggan'], h['tanpaHarga'], h['kunciAsing'] or 'nihil'))
        if h and (h['karung'] == 0 or h['tanpaHarga'] > 0 or h['kunciAsing']): g.append('asap: rak kosong, chip tanpa harga, atau kunci dokumen yang tidak dikenal baris nyata')
        if h:
            sb = h.get('sebagian') or {}
            print('   39b no. 8 — struk nota bayar sebagian: %d pelunasan saat beli di data toko · uang yang diterima tercetak %d · menutup ke TOTAL %d · masih "belum dibayar" %d · lewat %s'
                  % (sb.get('bayarBeli', 0), sb.get('ditemukan', 0), sb.get('menutup', 0), sb.get('belumDibayar', 0), json.dumps(sb.get('lewat', {}), ensure_ascii=False)))
            if not sb.get('bayarBeli') or sb.get('ditemukan') != sb.get('bayarBeli') or sb.get('menutup') != sb.get('bayarBeli') or sb.get('belumDibayar'): g.append('asap 39b no. 8: ' + json.dumps(sb, ensure_ascii=False))
    sys.exit(2 if g else 0)
