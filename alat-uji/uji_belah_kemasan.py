#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_belah_kemasan.py — BELAH KEMASAN hasil adukan (keputusan owner 10 Des 2026). KOTAK PASIR (nama & angka CONTOH), jsc saja, TANPA peramban.
  · kemasan jadi UKURAN APA PUN boleh dibongkar jadi bahan adukan (dulu 50 / 25 kg saja); unit dibongkar bilangan bulat;
  · tombol cepat "Belah dari L kg" untuk kemasan HABIS: ukuran lebih besar bernama SAMA yang bersisa & habis dibagi, yang TERKECIL (10 → 2 × 5, 50 → 2 × 25,
    20 → 4 × 5; 25 tidak membelah 20 / 10) → draf adukan TERISI (1 × L, hasil L/S × S, kantong yang terakhir DIPAKAI produk itu ukuran S — beli jadi & ½ karung
    dilewati —, lembarnya L/S) tanpa tulisan;
  · KANTONG LAMA KEMBALI: dokumen tipe 'kembali' di buku kantong KEMASAN (jumlah = unit dibongkar, hargaTotal = jumlah × modal per lembar sekarang, batchProduksi;
    bungkus paper bag / karung bekas tidak kembali — buku literan tidak dibuka untuk tablet) —
    sisa naik, harga rata-rata tetap; tidak terbaca sebagai uang / beli / biaya / laba; modal hasil = kemasan − kantong kembali + kantong baru + upah, Σ persis;
    hapus adukan mencabutnya (DITAHAN bila kantong yang kembali sudah terpakai lagi — buku kantong tidak boleh jadi minus); kantong gabungan lama dipetakan ke kantong per merek bila namanya cocok tepat satu; ½ karung (Jual) TIDAK mengembalikan kantong
    (karungnya tidak dikosongkan — modal 25 kg utuh, nota ½ dari tablet lolos rules v29 & v30);
  · tablet (Penjaga laci & karyawan): penjaga kiriman akses.js (kembaliSah), batas 100 unit per baris & batas dokumen sekali kirim, dokumen nyata dinilai TEKS
    firestore.rules (v30) lewat penafsir mini (alat-uji/rules_mini.py) — dan atas firestore.rules.v29 kantong kembali DITOLAK (rules v30 wajib terbit);
  · layar ASLI di jsc (Jual & Stok, uji_cache_chip_literan.bundel): tombol di kartu kemasan & lembar barang habis Jual, kartu "Kemasan habis" Stok › Gudang,
    ketukan membuka Stok › Adukan dengan draf yang benar, tidak ada tulisan sebelum SIMPAN; draf adukan lain yang belum disimpan TIDAK ditimpa (ketukan kedua
    "Pakai draf belah" / "Tetap draf ini"); SIMPAN menulis satu kiriman; kiriman TABLET ditolak server → "rules v30 belum terbit" (owner: kalimat penolakan apa adanya);
  · pembaca buku kantong di baru/js terdaftar & diperiksa (statis): pembaca baru wajib ditinjau untuk tipe 'kembali';
  · ASAP data toko (lokal, cadangan di _privat/, dilewati di CI): laba, arus kas & neraca bulan lampau, buku kantong & kemasan, buku adukan BYTE-SAMA sebelum
    (kode di main) vs sesudah — data lama tidak punya kantong kembali; tombol belah atas data toko tersusun & tiap drafnya Σ persis.

    python3 alat-uji/uji_belah_kemasan.py            → N lulus · 0 gagal
    python3 alat-uji/uji_belah_kemasan.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam / basi)
"""
import os, re, sys, json, glob, subprocess
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_cache_chip_literan, uji_wadah_bernama, uji_rak_inkremental, rules_mini  # noqa: E402

AD = 'baru/js/layar/stok-adukan-logika.js'; AK = 'baru/js/data/akses.js'; JS = 'baru/js/layar/jual.js'; SJ = 'baru/js/layar/stok.js'; RULES = 'firestore.rules'
JAM = "var __KINI = new Date('2026-10-07T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"
JAM_RULES = '2026-10-07T03:00:00Z'   # = W.kini skenario (bulan berjalan untuk tglStaf)


def jual_kem(id, nama, uk, n, tgl='2026-09-20'):
    return {'id': id, 'trxId': id, 'tanggal': tgl, 'jam': '11:00', 'caraBayar': 'Tunai', 'jenis': 'kemasan', 'namaProduk': nama, 'ukuranKemasan': uk, 'jumlahUnit': n, 'totalKg': uk * n,
            'hargaTotal': int(uk * n * 13500), 'hppTotalSaatJual': int(uk * n * 12000)}


def prod(id, nama, uk, n, hpp, kantong=None, tgl='2026-09-05', jam='09:00'):
    d = {'id': id, 'tanggal': tgl, 'jam': jam, 'namaProduk': nama, 'ukuranKemasan': uk, 'jumlahUnit': n, 'hppPerUnit': hpp, 'merkSumber': None, 'kgDipakai': 0, 'sumberList': [],
         'biayaKemasan': 0, 'upahRepacking': 0, 'kantongJenis': kantong, 'kantongJumlah': n if kantong else 0, 'hppSumberPerKgDipakai': 0, 'batchProduksi': id, 'barisKe': 1, 'jumlahBaris': 1,
         'jadiKarungUtuh': False, 'merkTujuan': None}
    return d


def pakai(id, jenis, n, tgl='2026-09-05'): return {'id': id, 'tanggal': tgl, 'jenis': jenis, 'tipe': 'pakai', 'jumlah': n, 'hargaTotal': 0, 'catatan': 'Otomatis dari produksi id ' + str(id - 1)}


# KOTAK PASIR — nama & angka CONTOH. Kantong: Kembang 5 kg Rp1.125, 10 kg dua beli (Rp1.800 & Rp1.900 → rata-rata 1.833,33 → 1.833), 20 kg Rp3.000, 25 kg Rp2.500.
# Kemasan: Kembang 5 kg HABIS (10 dibuat berkantong, 10 terjual), 10 kg sisa 3 (berkantong), 20 kg sisa 2 (berkantong), 50 kg sisa 2 (TANPA kantong), 25 kg HABIS,
# 2,5 kg HABIS (ukuran tak lazim); Pandan Contoh 25 kg sisa 3, 20 kg & 10 kg HABIS, 50 kg sisa 1; BMW Contoh / Campur Contoh 5 kg pernah berkantong gabungan lama.
KOTAK = {
    'stokBahanKemasan': [
        {'id': 'k1', 'tanggal': '2026-09-01', 'jenis': '5kg_kembang', 'tipe': 'beli', 'jumlah': 300, 'hargaTotal': 337500},
        {'id': 'k2', 'tanggal': '2026-09-01', 'jenis': '10kg_kembang', 'tipe': 'beli', 'jumlah': 100, 'hargaTotal': 180000},
        {'id': 'k3', 'tanggal': '2026-09-02', 'jenis': '10kg_kembang', 'tipe': 'beli', 'jumlah': 50, 'hargaTotal': 95000},
        {'id': 'k4', 'tanggal': '2026-09-01', 'jenis': '20kg_kembang', 'tipe': 'beli', 'jumlah': 50, 'hargaTotal': 150000},
        {'id': 'k5', 'tanggal': '2026-09-01', 'jenis': '25kg_kembang', 'tipe': 'beli', 'jumlah': 40, 'hargaTotal': 100000},
        {'id': 'k6', 'tanggal': '2026-09-01', 'jenis': '5kg_bmw', 'tipe': 'beli', 'jumlah': 20, 'hargaTotal': 24000},
        pakai(1002, '5kg_kembang', 10), pakai(1004, '10kg_kembang', 3), pakai(1006, '20kg_kembang', 2), pakai(1010, '25kg_kembang', 4),
    ],
    'produksiKemasan': [
        prod(1001, 'Kembang', 5, 10, 61125, '5kg_kembang'), prod(1003, 'Kembang', 10, 3, 122000, '10kg_kembang'), prod(1005, 'Kembang', 20, 2, 243000, '20kg_kembang'),
        prod(1007, 'Kembang', 50, 2, 600000), prod(1009, 'Kembang', 25, 4, 302500, '25kg_kembang'), prod(1011, 'Kembang', 2.5, 4, 30000),
        prod(1013, 'Pandan Contoh', 25, 3, 330000, '25kg_kembang'), prod(1015, 'Pandan Contoh', 20, 2, 264000, '20kg_kembang'), prod(1017, 'Pandan Contoh', 10, 2, 132000, '10kg_kembang'),
        prod(1019, 'Pandan Contoh', 50, 1, 660000),
        prod(1021, 'BMW Contoh', 5, 4, 60000, '5kg_kembangbmw'), prod(1023, 'Campur Contoh', 5, 2, 60000, '5kg_kembangbmw'),
    ],
    'penjualan': [jual_kem('j1', 'Kembang', 5, 10), jual_kem('j2', 'Kembang', 25, 4), jual_kem('j3', 'Kembang', 2.5, 4), jual_kem('j4', 'Pandan Contoh', 20, 2), jual_kem('j5', 'Pandan Contoh', 10, 2),
                  jual_kem('j6', 'BMW Contoh', 5, 4), jual_kem('j7', 'Campur Contoh', 5, 2)],
    'katalogHargaKemasan': [{'id': 'h%d' % i, 'merk': m, 'ukuran': u, 'hargaPerUnit': h} for i, (m, u, h) in enumerate([
        ('Kembang', 5, 72000), ('Kembang', 10, 140000), ('Kembang', 20, 275000), ('Kembang', 25, 340000), ('Kembang', 50, 670000), ('Kembang', 2.5, 37000),
        ('Pandan Contoh', 10, 150000), ('Pandan Contoh', 20, 295000), ('Pandan Contoh', 25, 365000), ('Pandan Contoh', 50, 720000)])],
}

PEMBUKA = uji_rak_inkremental.BANTU + r"""
__dom['jualKarungBerat'] = { value: '50' };
var nId = 9000; var W = { tanggal: '2026-10-07', jam: '10:00', kini: '2026-10-07T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var muatKotak = function () { Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); }); };
muatKotak(); setelSumber('cadangan', 'kotak pasir'); setelKunci(false);
var BEN = keadaanAkun('ben.contoh@tokoberasmiqbal.web.app', 'uid-ben', { uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true });
var KRY = keadaanAkun('kry.contoh@tokoberasmiqbal.web.app', 'uid-kry', { uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true });
var HAK = {}; Object.keys(SERVER_BUKA).forEach(function (t) { HAK[t] = 'sendiri'; });
var kirim = function (akun, dok) { return periksaKiriman(akun, (dok || []).map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; }), [], HAK, new Date(Date.now())); };
var YAKIN = { bahan: true, kemasan: true, kantong: true, kantongKosong: true, susut: true, mundur: true };
var stK = function (k) { return hitungStokKemasan()[k] || {}; }; var stB = function (j) { return hitungStokBahanKemasan()[j] || {}; };
var dokKol = function (r, kol, tipe) { return ((r && r.dokumen) || []).filter(function (d) { return d.koleksi === kol && (!tipe || d.data.tipe === tipe); }).map(function (d) { return d.data; }); };
var sigma = function (h) { return h.sahH.reduce(function (a, x) { return a + x.hppPerUnit * x.unit; }, 0); };
var prod = function (id, nama, uk, n, hpp, kantong) { return { id: id, tanggal: '2026-09-05', jam: '09:00', namaProduk: nama, ukuranKemasan: uk, jumlahUnit: n, hppPerUnit: hpp, merkSumber: null, kgDipakai: 0, sumberList: [],
  biayaKemasan: 0, upahRepacking: 0, kantongJenis: kantong || null, kantongJumlah: kantong ? n : 0, hppSumberPerKgDipakai: 0, batchProduksi: id, barisKe: 1, jumlahBaris: 1, jadiKarungUtuh: false, merkTujuan: null }; };
var kendali = function () { try { return J(kendaliBulan('2026-10', new Date(Date.now()))); } catch (e) { return 'GALAT ' + String(e && e.message || e); } };
"""

LOGIKA = PEMBUKA + r"""
// ================= B · BELAH: pilih ukuran besar =================
var b5 = belahUntuk('Kembang|5');
ok('B1: Kembang 5 kg habis → belah dari 10 kg (terkecil yang habis dibagi 5 & bersisa; 20 & 50 juga bisa), sisa 3, jadi 2 × 5 kg', b5 && b5.kunci === 'Kembang|10' && b5.ukuran === 10 && b5.unit === 2 && b5.sisa === 3 && b5.kecil === 'Kembang|5', J(b5));
ok('B1: judul & keterangan tombol cepat', belahJudul(b5) === 'Belah dari 10 kg' && belahKet(b5) === 'sisa 3 · 1 × 10 kg → 2 × 5 kg', J([belahJudul(b5), belahKet(b5)]));
var b25 = belahUntuk('Kembang|25');
ok('B2: Kembang 25 kg habis → belah dari 50 kg (2 × 25 kg)', b25 && b25.kunci === 'Kembang|50' && b25.unit === 2, J(b25));
ok('B3: ukuran tidak habis dibagi → tidak ada tombol: Pandan Contoh 20 kg (hanya 25 & 50 kg bersisa; 50/20 & 25/20 tidak bulat)', belahUntuk('Pandan Contoh|20') === null, J(belahUntuk('Pandan Contoh|20')));
var bP10 = belahUntuk('Pandan Contoh|10');
ok('B3: Pandan Contoh 10 kg habis → 25 kg DILEWATI (25/10 tidak bulat), belah dari 50 kg (5 × 10 kg)', bP10 && bP10.kunci === 'Pandan Contoh|50' && bP10.unit === 5, J(bP10));
ok('B4: ukuran tak lazim 2,5 kg → belah dari 10 kg (5 kg habis), 4 × 2,5 kg', (belahUntuk('Kembang|2.5') || {}).kunci === 'Kembang|10' && belahUntuk('Kembang|2.5').unit === 4, J(belahUntuk('Kembang|2.5')));
ok('B5: belahPilih — ukuran lebih kecil / sama / sisa < 1 tidak dipilih; pecahan dihitung tepat (7,5 → 2,5 × 3)',
  belahPilih(10, [{ kunci: 'a', ukuran: 5, sisa: 9 }, { kunci: 'b', ukuran: 10, sisa: 9 }, { kunci: 'c', ukuran: 20, sisa: 0.5 }]) === null && belahPilih(2.5, [{ kunci: 'x', ukuran: 7.5, sisa: 1 }]).unit === 3, '');
var KH = kemasanHabisBelah();
ok('B6: Stok › Gudang — daftar kemasan habis yang bisa dibelah = Kembang 2,5 · 5 · 25 kg & Pandan Contoh 10 kg (Pandan 20 kg tanpa tombol; yang bersisa tidak ikut)',
  J(KH.map(function (x) { return x.kunci + '>' + x.belah.kunci; })) === J(['Kembang|2.5>Kembang|10', 'Kembang|5>Kembang|10', 'Kembang|25>Kembang|50', 'Pandan Contoh|10>Pandan Contoh|50']), J(KH));
// keranjang Jual memegang semua Kembang 10 kg → belah memilih 20 kg (sisa buku dikurangi yang dipegang keranjang & struk parkir)
setelKeranjang([{ trx: { jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 10, jumlahUnit: 3 } }], []);
ok('B7: 3 × Kembang 10 kg dipegang keranjang Jual → belah Kembang 5 kg dari 20 kg (4 × 5 kg)', (belahUntuk('Kembang|5') || {}).kunci === 'Kembang|20' && belahUntuk('Kembang|5').unit === 4, J(belahUntuk('Kembang|5')));
setelKeranjang([], []);
pasok('aturanToko', [{ id: 'produkArsip', daftar: [{ kunci: 'M:Kembang|10', tanggal: '2026-10-01' }] }]);
ok('B8: Kembang 10 kg DIARSIPKAN → bukan calon belah; Kembang 5 kg dibelah dari 20 kg', (belahUntuk('Kembang|5') || {}).kunci === 'Kembang|20', J(belahUntuk('Kembang|5')));
pasok('aturanToko', []);

// ================= D · DRAF TERISI (tanpa tulisan) =================
var d10 = drafBelah('Kembang|5', 'Kembang|10', W);
ok('D1: draf belah 10 → 2 × 5: bahan 1 × Kembang 10 kg, hasil Kembang 5 kg × 2, kantong = kantong terakhir Kembang 5 kg (5kg_kembang) × 2, tanggal hari ini, tanpa karung & upah',
  !d10.tolak && J(d10.draf.bahanKemasan) === J([{ kunci: 'Kembang|10', unit: '1' }]) && J(d10.draf.hasil) === J([{ nama: 'Kembang', ukuran: '5', unit: '2', kantongJenis: '5kg_kembang', kantongJumlah: '2' }])
  && d10.draf.tanggal === '2026-10-07' && d10.draf.bahan.length === 0 && d10.draf.upah === '' && /Belum tersimpan/.test(d10.kabar), J(d10));
ok('D1: drafBelah tanpa kunci besar = pilihan buku (belahUntuk)', J(drafBelah('Kembang|5', '', W).draf.bahanKemasan) === J(d10.draf.bahanKemasan));
var d50 = drafBelah('Kembang|25', '', W);
ok('D2: draf belah 50 → 2 × 25: kantong hasil = kantong terakhir Kembang 25 kg (25kg_kembang) × 2', !d50.tolak && J(d50.draf.hasil) === J([{ nama: 'Kembang', ukuran: '25', unit: '2', kantongJenis: '25kg_kembang', kantongJumlah: '2' }]), J(d50));
var dTol = drafBelah('Pandan Contoh|20', '', W); var dTol2 = drafBelah('Kembang|5', 'Pandan Contoh|50', W); var dTol3 = drafBelah('Tidak Ada|5', '', W);
ok('D3: tidak ada yang bisa dibelah / kemasan besar beda nama / kemasan tidak dikenal → ditolak dengan kalimat (tanpa draf)', !!dTol.tolak && !dTol.draf && !!dTol2.tolak && !!dTol3.tolak, J([dTol.tolak, dTol2.tolak, dTol3.tolak]));
var dGanjil = drafBelah('Kembang|2.5', '', W);
ok('D4: ukuran tak lazim 2,5 kg — draf hasil ukuran "2.5", tanpa kantong (catatan terakhirnya tanpa kantong) dan sebabnya disebut; pilihan ukuran layar memuat 2,5 kg',
  dGanjil.draf.hasil[0].ukuran === '2.5' && dGanjil.draf.hasil[0].unit === '4' && dGanjil.draf.hasil[0].kantongJenis === '' && /tanpa kantong/.test(dGanjil.kabar) && ukuranHasilPilihan('2.5').indexOf(2.5) >= 0 && J(ukuranHasilPilihan('5')) === J(UKURAN_HASIL_PILIHAN), J([dGanjil, ukuranHasilPilihan('2.5')]));

// tinjauan 10 Des: kantong HASIL draf belah = catatan produksi terakhir yang BERKANTONG (beli jadi & ½ karung dilewati); kalimatnya sendiri, bukan kalimat kantong kembali
pasok('produksiKemasan', cacheMentah('produksi').concat([Object.assign(prod(1071, 'Kembang', 5, 2, 61000), { tanggal: '2026-09-28', beliJadi: true }), Object.assign(prod(1073, 'Kembang', 25, 2, 300000), { tanggal: '2026-09-28', dariSetengah: true })]));
var d5bj = drafBelah('Kembang|5', 'Kembang|10', W), d25s = drafBelah('Kembang|25', 'Kembang|50', W);
ok('D5: catatan TERAKHIR Kembang 5 kg = beli jadi & Kembang 25 kg = ½ karung (keduanya tanpa kantong toko) → draf belah tetap memakai kantong yang terakhir DIPAKAI toko (5kg_kembang × 2, 25kg_kembang × 2)',
  !d5bj.tolak && !d25s.tolak && d5bj.draf.hasil[0].kantongJenis === '5kg_kembang' && d5bj.draf.hasil[0].kantongJumlah === '2' && d25s.draf.hasil[0].kantongJenis === '25kg_kembang' && d25s.draf.hasil[0].kantongJumlah === '2', J([d5bj, d25s]));
var kt25 = kantongTerakhir('Kembang', 25);
ok('D5: sisi kantong KEMBALI tetap jujur — Kembang 25 kg terakhir dari ½ karung → tidak ada kantong yang kembali, sebabnya "hasil ½ karung"', !kt25.ada && /hasil ½ karung/.test(kt25.sebab || ''), J(kt25));
muatKotak();
pasok('produksiKemasan', cacheMentah('produksi').concat([prod(1075, 'Baru Contoh', 10, 2, 130000), prod(1077, 'Baru Contoh', 5, 1, 65000)]));
var dB = drafBelah('Baru Contoh|5', 'Baru Contoh|10', W);
ok('D6: ukuran kecil yang belum pernah dikantongi → draf tanpa kantong, kalimat "kantong 5 kg untuk Baru Contoh belum pernah tercatat — pilih sendiri" (bukan kalimat kantong kembali)',
  !dB.tolak && dB.draf.hasil[0].kantongJenis === '' && /tanpa kantong \(kantong 5 kg untuk Baru Contoh belum pernah tercatat — pilih sendiri\)/.test(dB.kabar) && !/kantong yang kembali/.test(dB.kabar), J(dB));
muatKotak();

// ================= K · KANTONG LAMA KEMBALI & MODAL =================
var H10 = hitungAdukan(d10.draf);
ok('K1: bongkar 1 × Kembang 10 kg (modal 122.000) → kantong lama 1 × 10kg_kembang kembali senilai modal per lembar SEKARANG 1.833; dikurangkan dari bahan',
  H10.kembali.length === 1 && H10.kembali[0].jenis === '10kg_kembang' && H10.kembali[0].jumlah === 1 && H10.kembali[0].nilai === 1833 && H10.kembali[0].koleksi === 'stokBahanKemasan' && H10.nilaiKembali === 1833 && H10.nilaiBahan === 122000 && H10.nilaiBahanBersih === 120167, J(H10.kembali));
ok('K2: modal hasil = kemasan 122.000 − kantong kembali 1.833 + kantong baru 2 × 1.125 + upah 0 = 122.417; Σ (modal × unit) = total PERSIS; modal bahan per kg = bersih ÷ kg',
  H10.total === 122417 && sigma(H10) === H10.total && H10.sahH[0].hppPerUnit === 61208.5 && Math.abs(H10.hppSumberPerKg - 12016.7) < 1e-9, J([H10.total, sigma(H10), H10.hppSumberPerKg]));
var S10 = susunSimpanAdukan(d10.draf, W, YAKIN); var P10 = dokKol(S10, 'produksiKemasan'); var KB10 = dokKol(S10, 'stokBahanKemasan', 'kembali'); var PK10 = dokKol(S10, 'stokBahanKemasan', 'pakai');
ok('K3: SIMPAN → 1 produksi (2 × Kembang 5 kg, bahan kemasan 1 × 10 kg, hppSumberPerKgDipakai bersih) + 1 pakai 5kg_kembang × 2 + 1 KEMBALI 10kg_kembang × 1 hargaTotal 1.833 menunjuk adukannya; tanpa dokumen lain',
  !S10.tolak && S10.dokumen.length === 3 && P10.length === 1 && P10[0].jumlahUnit === 2 && P10[0].sumberKemasanList.length === 1 && P10[0].sumberKemasanList[0].namaProduk === 'Kembang' && P10[0].sumberKemasanList[0].ukuranKemasan === 10
  && PK10.length === 1 && PK10[0].jumlah === 2 && KB10.length === 1 && KB10[0].jenis === '10kg_kembang' && KB10[0].jumlah === 1 && KB10[0].hargaTotal === 1833 && KB10[0].tanggal === '2026-10-07' && String(KB10[0].batchProduksi) === String(S10.batchId)
  && /kembali dari adukan id/.test(KB10[0].catatan) && KB10[0].id !== PK10[0].id && Math.abs(P10[0].hppSumberPerKgDipakai * 10 - 120167) < 1e-6, J(S10.dokumen));
ok('K3: kabar menyebut "− kantong lama kembali" & "kantong lama kembali ke bukunya: 1 × Kantong Kembang 10 kg"; kas tidak bergerak', /− kantong lama kembali Rp1\.833/.test(S10.patch.kabar) && /kantong lama kembali ke bukunya: 1 × Kantong Kembang 10 kg/.test(S10.patch.kabar) && /Kas tidak bergerak/.test(S10.patch.kabar), S10.patch.kabar);
var b10k0 = stB('10kg_kembang'), b5k0 = stB('5kg_kembang'), kas0 = J(daftarGerakanKas()), arus0 = J(hitungArusKasInti(function () { return true; })), laba0 = J(hitungLabaRentang(function () { return true; }));
var kendali0 = kendali(), riw0 = J(riwayatHarga()), akhir0 = J(hargaAkhirKantong('10kg_kembang')), buku0 = J(bukuBeli(50)), laju0 = J(hitungLajuPakai().pcsBahan), ner0 = hitungNeraca();
// keadaan A = adukan tanpa dokumen kembali · keadaan B = + dokumen kembali — yang berbeda HANYA buku kantong (sisa) & nilai bahan neraca
terapkanKeCache(S10.dokumen.filter(function (d) { return d.data.tipe !== 'kembali'; }));
var kasA = J(daftarGerakanKas()), arusA = J(hitungArusKasInti(function () { return true; })), labaA = J(hitungLabaRentang(function () { return true; })), kendaliA = kendali();
var b10A = stB('10kg_kembang'), nerA = hitungNeraca(), lajuA = J(hitungLajuPakai().pcsBahan);
terapkanKeCache(S10.dokumen.filter(function (d) { return d.data.tipe === 'kembali'; }));
var b10B = stB('10kg_kembang'), nerB = hitungNeraca();
ok('K4: sesudah tersimpan — Kembang 10 kg sisa 3 → 2, Kembang 5 kg 0 → 2, kantong 5kg_kembang −2, kantong 10kg_kembang +1 (147 → 148)',
  stK('Kembang|10').sisaUnit === 2 && stK('Kembang|5').sisaUnit === 2 && stB('5kg_kembang').sisaPcs === b5k0.sisaPcs - 2 && b10A.sisaPcs === b10k0.sisaPcs && b10B.sisaPcs === b10k0.sisaPcs + 1 && b10B.sisaPcs === 148, J([b10k0, b10B, stK('Kembang|5')]));
ok('K5: harga rata-rata kantong 10kg_kembang TETAP 1.833 (rata-rata tak bulat 1.833,33 — kembali seharga rata-rata yang dibulatkan tidak menggesernya)', b10k0.hppPerPcs === 1833 && b10B.hppPerPcs === 1833, J([b10k0, b10B]));
var bedaK6 = []; var cekK6 = function (n, a, b) { if (a !== b) bedaK6.push(n + ': ' + String(a).slice(0, 160) + ' ≠ ' + String(b).slice(0, 160)); };
cekK6('gerakan kas', kasA, J(daftarGerakanKas())); cekK6('arus kas', arusA, J(hitungArusKasInti(function () { return true; }))); cekK6('laba', labaA, J(hitungLabaRentang(function () { return true; })));
cekK6('kendali biaya', kendaliA, kendali()); cekK6('kendali biaya galat', /^GALAT/.test(kendaliA), false); cekK6('riwayat harga', riw0, J(riwayatHarga())); cekK6('harga terakhir', akhir0, J(hargaAkhirKantong('10kg_kembang')));
cekK6('buku beli', buku0, J(bukuBeli(50))); cekK6('laju pakai', lajuA, J(hitungLajuPakai().pcsBahan)); cekK6('laju pakai tanpa adukan', laju0 !== lajuA, true); cekK6('gerakan kas sebelum adukan', kas0, kasA);
ok('K6: kantong kembali TIDAK terbaca sebagai uang keluar / arus kas / laba / biaya (Uang › Kendali biaya: kantong dibeli) / beli kantong (riwayat harga, harga terakhir, buku beli) / pemakaian kantong (laju)', !bedaK6.length, J(bedaK6));
ok('K7: neraca — nilai bahan (kantong) naik persis 1 × 1.833 karena kantongnya ada lagi; kas tidak berubah', nerB.nilaiBahan - nerA.nilaiBahan === 1833 && nerB.kas === nerA.kas, J([nerA.nilaiBahan, nerB.nilaiBahan]));
// rincian & hapus
var R10 = rincianAdukan(S10.batchId);
ok('H1: rincian adukan menyebut kantong lama kembali (1 × Kantong Kembang 10 kg Rp1.833), bahan bersih + kembali = bahan kotor; total tercatat = Σ',
  R10.kembali.length === 1 && R10.kembali[0].jumlah === 1 && R10.kembali[0].nilai === 1833 && R10.biaya.kembali === 1833 && Math.abs(R10.biaya.bahanKotor - 122000) < 1e-6 && Math.abs(R10.biaya.total - 122417) < 1e-6, J(R10));
var HP10 = susunHapusAdukan(S10.batchId, 'salah belah', W);
ok('H2: hapus adukan ikut mencabut dokumen kantong kembali (koleksi & id yang sama), kabarnya menyebutnya', !HP10.tolak && HP10.hapus.some(function (x) { return x.koleksi === 'stokBahanKemasan' && String(x.id) === String(KB10[0].id); }) && /kantong lama yang kembali dicabut lagi/.test(HP10.patch.kabar), J(HP10));
terapkanKeCache(HP10.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));
ok('H3: sesudah dihapus — kantong 10kg_kembang kembali 147 lembar & rata-rata 1.833, Kembang 10 kg sisa 3, Kembang 5 kg habis lagi, tidak ada kantong kembali yatim',
  stB('10kg_kembang').sisaPcs === 147 && stB('10kg_kembang').hppPerPcs === 1833 && stK('Kembang|10').sisaUnit === 3 && stK('Kembang|5').sisaUnit === 0 && kembaliAdukan(S10.batchId).length === 0
  && !ambilBahanKemasan().some(function (d) { return d.tipe === 'kembali'; }), J([stB('10kg_kembang'), stK('Kembang|10')]));
muatKotak();
// hapus adukan DITAHAN bila kantong lama yang kembali sudah terpakai lagi (tinjauan 10 Des: dulu lolos & buku kantong jadi minus diam-diam)
var S10b = susunSimpanAdukan(d10.draf, W, YAKIN); terapkanKeCache(S10b.dokumen); var sisa10 = stB('10kg_kembang').sisaPcs;
terapkanKeCache([{ koleksi: 'stokBahanKemasan', data: { id: 'pk-habis', tipe: 'pakai', jenis: '10kg_kembang', jumlah: sisa10, hargaTotal: 0, tanggal: W.tanggal } }]);
var R10b = rincianAdukan(S10b.batchId); var HP10b = susunHapusAdukan(S10b.batchId, 'salah belah', W);
ok('H4: kantong lama yang kembali SUDAH TERPAKAI LAGI (buku 10kg_kembang 148 → dipakai habis) → hapus adukan DITOLAK dengan kalimat "jadi minus 1 lembar"',
  sisa10 === 148 && !R10b.bisaHapus && /Kantong Kembang 10 kg: 1 dari 1 lembar yang kembali dari adukan ini sudah terpakai lagi \(sisa buku 0\)/.test(R10b.takBisaHapus) && /buku kantongnya jadi minus 1 lembar/.test(R10b.takBisaHapus)
  && /^Hapus ditolak: /.test(HP10b.tolak || '') && R10b.kantongMinus.length === 1 && !HP10b.hapus, J([R10b.takBisaHapus, HP10b]));
terapkanKeCache([{ koleksi: 'stokBahanKemasan', hapus: 'pk-habis' }, { koleksi: 'stokBahanKemasan', data: { id: 'pk-sisa1', tipe: 'pakai', jenis: '10kg_kembang', jumlah: sisa10 - 1, hargaTotal: 0, tanggal: W.tanggal } }]);
ok('H4: masih ada 1 lembar di buku (sisa 1) → hapus boleh (buku jadi 0, tidak minus)', stB('10kg_kembang').sisaPcs === 1 && rincianAdukan(S10b.batchId).bisaHapus && !susunHapusAdukan(S10b.batchId, 'salah belah', W).tolak, rincianAdukan(S10b.batchId).takBisaHapus);
muatKotak();
// kantong yang kembali = kantong yang dipakai adukan itu sendiri: bersihnya 0 → tidak pernah menahan
var dSama = { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Kembang|10', unit: '1' }], hasil: [{ nama: 'Lain Contoh', ukuran: '10', unit: '1', kantongJenis: '10kg_kembang', kantongJumlah: '1' }], upah: '' };
var SS = susunSimpanAdukan(dSama, W, YAKIN); terapkanKeCache(SS.dokumen || []);
terapkanKeCache([{ koleksi: 'stokBahanKemasan', data: { id: 'pk-habis2', tipe: 'pakai', jenis: '10kg_kembang', jumlah: stB('10kg_kembang').sisaPcs, hargaTotal: 0, tanggal: W.tanggal } }]);
ok('H5: kantong yang kembali (1 × 10kg_kembang) = kantong yang dipakai adukan itu sendiri (1 × 10kg_kembang) → bersih 0, hapus tetap boleh walau buku kantong sisa 0',
  !SS.tolak && stB('10kg_kembang').sisaPcs === 0 && rincianAdukan(SS.batchId).bisaHapus, J([SS.tolak, rincianAdukan(SS.batchId) && rincianAdukan(SS.batchId).takBisaHapus]));
muatKotak();
// 50 → 2 × 25 (kemasan besar TANPA kantong)
var H50 = hitungAdukan(d50.draf); var S50 = susunSimpanAdukan(d50.draf, W, YAKIN);
ok('K8: belah 50 → 2 × 25: Kembang 50 kg dibuat tanpa kantong → TIDAK ada kantong kembali, sebabnya disebut; modal = 600.000 + 2 × 2.500 = 605.000 → 302.500/unit, Σ persis',
  H50.kembali.length === 0 && H50.tanpaKembali.length === 1 && /dibuat tanpa kantong/.test(H50.tanpaKembali[0].sebab) && H50.total === 605000 && H50.sahH[0].hppPerUnit === 302500 && sigma(H50) === H50.total
  && !dokKol(S50, 'stokBahanKemasan', 'kembali').length && dokKol(S50, 'stokBahanKemasan', 'pakai')[0].jumlah === 2, J([H50.tanpaKembali, H50.total]));
// 20 → 4 × 5
var d20 = drafBelah('Kembang|5', 'Kembang|20', W); var H20 = hitungAdukan(d20.draf); var S20 = susunSimpanAdukan(d20.draf, W, YAKIN);
ok('K9: belah 20 → 4 × 5: kantong lama 1 × 20kg_kembang kembali (Rp3.000); modal = 243.000 − 3.000 + 4 × 1.125 = 244.500 → 61.125/unit, Σ persis; hasil 4 × 5 kg berkantong 4',
  J(d20.draf.hasil) === J([{ nama: 'Kembang', ukuran: '5', unit: '4', kantongJenis: '5kg_kembang', kantongJumlah: '4' }]) && H20.nilaiKembali === 3000 && H20.total === 244500 && H20.sahH[0].hppPerUnit === 61125 && sigma(H20) === H20.total
  && dokKol(S20, 'stokBahanKemasan', 'kembali')[0].jenis === '20kg_kembang' && dokKol(S20, 'stokBahanKemasan', 'kembali')[0].hargaTotal === 3000, J([H20.total, S20.dokumen]));
// beberapa baris kemasan + karung + upah: Σ persis, satu kembali per baris
var dCampur = { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Kembang|10', unit: '2' }, { kunci: 'Kembang|20', unit: '1' }],
  hasil: [{ nama: 'Kembang', ukuran: '5', unit: '3', kantongJenis: '5kg_kembang', kantongJumlah: '3' }, { nama: 'Kembang', ukuran: '25', unit: '1', kantongJenis: '25kg_kembang', kantongJumlah: '1' }], upah: '7.000' };
var HC = hitungAdukan(dCampur); var SC = susunSimpanAdukan(dCampur, W, YAKIN);
ok('K10: dua baris kemasan dibongkar (2 × 10 kg + 1 × 20 kg) + upah → dua dokumen kembali (2 × 10kg Rp3.666, 1 × 20kg Rp3.000); total = 244.000 + 243.000 − 6.666 + 3 × 1.125 + 2.500 + 7.000; Σ (modal × unit) PERSIS',
  HC.kembali.length === 2 && HC.nilaiKembali === 6666 && HC.total === 244000 + 243000 - 6666 + 3375 + 2500 + 7000 && Math.abs(sigma(HC) - HC.total) < 1e-6 && dokKol(SC, 'stokBahanKemasan', 'kembali').length === 2, J([HC.total, sigma(HC), HC.kembali]));
// tinjauan 10 Des: kemasan bermodal Rp0 (data janggal) — kantongnya TIDAK dihitung kembali (nilai yang dipotong menggeser rata-rata kantong); sebab + tanda awas
pasok('produksiKemasan', cacheMentah('produksi').concat([prod(1031, 'Nol Contoh', 10, 2, 0, '10kg_kembang')]));
var dN = { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Nol Contoh|10', unit: '1' }], hasil: [{ nama: 'Nol Contoh', ukuran: '5', unit: '2', kantongJenis: '', kantongJumlah: '' }], upah: '' };
var HN = hitungAdukan(dN);
ok('K11: kemasan bermodal Rp0 → kantong lamanya TIDAK kembali (modal kemasan lebih kecil dari harga kantongnya — data janggal), sebab disebut bertanda awas; modal hasil 0 (tidak minus); tanpa dokumen kembali',
  HN.kembali.length === 0 && HN.tanpaKembali.length === 1 && /lebih kecil dari harga kantongnya/.test(HN.tanpaKembali[0].sebab) && HN.tanpaKembali[0].awas === true && HN.bahanKemasan[0].kembaliAwas === true && HN.total === 0
  && !dokKol(susunSimpanAdukan(dN, W, YAKIN), 'stokBahanKemasan', 'kembali').length, J(HN.tanpaKembali));
muatKotak();
// tinjauan 10 Des: kantong yang BELUM PERNAH DIBELI (modal per lembar Rp0, buku minus) — kembali Rp0 ikut membagi rata-rata kumulatif → rata-rata turun selamanya
pasok('produksiKemasan', cacheMentah('produksi').concat([prod(1033, 'Lele Contoh', 10, 3, 125000, '10kg_lele')])); pasok('stokBahanKemasan', cacheMentah('bahanKemasan').concat([{ id: 1034, tanggal: '2026-09-05', jenis: '10kg_lele', tipe: 'pakai', jumlah: 3, hargaTotal: 0 }]));
var dL = { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Lele Contoh|10', unit: '1' }], hasil: [{ nama: 'Lele Contoh', ukuran: '5', unit: '2', kantongJenis: '', kantongJumlah: '' }], upah: '' };
var HL = hitungAdukan(dL); var SL = susunSimpanAdukan(dL, W, YAKIN);
ok('K11b: kantong 10kg_lele belum pernah dibeli (modal per lembar Rp0, buku −3) → kantongnya TIDAK kembali, sebab "belum punya modal per lembar" bertanda awas; modal hasil = kemasan utuh 125.000; tanpa dokumen kembali',
  stB('10kg_lele').hppPerPcs === 0 && HL.kembali.length === 0 && /belum punya modal per lembar/.test((HL.tanpaKembali[0] || {}).sebab || '') && HL.tanpaKembali[0].awas === true && HL.total === 125000 && !SL.tolak && !dokKol(SL, 'stokBahanKemasan', 'kembali').length, J([HL.tanpaKembali, SL.tolak]));
terapkanKeCache(SL.dokumen || []); terapkanKeCache([{ koleksi: 'stokBahanKemasan', data: { id: 'kl-beli', tanggal: W.tanggal, jenis: '10kg_lele', tipe: 'beli', jumlah: 100, hargaTotal: 200000 } }]);
ok('K11b: sesudah beli 100 lembar @2.000, rata-rata kantong 10kg_lele = 2.000 PERSIS (dengan kantong kembali Rp0 dulu jadi 1.980)', stB('10kg_lele').hppPerPcs === 2000, J(stB('10kg_lele')));
muatKotak();
// unit bilangan bulat
var dPecah = { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Kembang|10', unit: '1,5' }], hasil: [{ nama: 'Kembang', ukuran: '5', unit: '3', kantongJenis: '', kantongJumlah: '' }], upah: '' };
ok('K12: unit dibongkar pecahan (1,5) ditolak dengan kalimat "bilangan bulat"', /bilangan bulat/.test(susunSimpanAdukan(dPecah, W, YAKIN).tolak || ''), susunSimpanAdukan(dPecah, W, YAKIN).tolak);
ok('K13: semua ukuran boleh dibongkar — calon bongkar memuat 10 & 20 kg (dulu hanya 50 / 25); 5 kg habis tidak ikut', calonKemasanBahan().some(function (c) { return c.kunci === 'Kembang|10'; }) && calonKemasanBahan().some(function (c) { return c.kunci === 'Kembang|20'; }) && !calonKemasanBahan().some(function (c) { return c.kunci === 'Kembang|5'; }), J(calonKemasanBahan().map(function (c) { return c.kunci; })));
// gabungan lama
var gB = kantongTerakhir('BMW Contoh', 5), gC = kantongTerakhir('Campur Contoh', 5), gK = kantongTerakhir('Kembang', 50), gX = kantongTerakhir('Belum Ada', 5);
ok('K14: kantong gabungan lama Kembang/BMW → kantong per merek bila namanya cocok tepat satu (BMW Contoh → 5kg_bmw); tidak cocok → gabungan apa adanya; tanpa kantong / belum pernah dibuat → tidak ada',
  gB.ada && gB.jenis === '5kg_bmw' && gB.asal === '5kg_kembangbmw' && gC.ada && gC.jenis === '5kg_kembangbmw' && !gK.ada && !gX.ada && /belum pernah/.test(gX.sebab), J([gB, gC, gK, gX]));
// produksi terakhir yang menentukan; beli jadi = kantong pemasok
pasok('produksiKemasan', cacheMentah('produksi').concat([Object.assign(prod(1041, 'Kembang', 10, 1, 120000), { tanggal: '2026-09-25', beliJadi: true })]));
ok('K15: catatan TERAKHIR Kembang 10 kg = beli jadi dari pemasok → kantong tidak kembali (bukan buku toko), sebabnya disebut', !kantongTerakhir('Kembang', 10).ada && /dibeli jadi/.test(kantongTerakhir('Kembang', 10).sebab), J(kantongTerakhir('Kembang', 10)));
muatKotak();
// tinjauan 10 Des: bungkus yang bukan kantong kemasan (paper bag / karung bekas — buku literan) tidak kembali; rules v30 tidak membuka buku literan
pasok('produksiKemasan', cacheMentah('produksi').concat([prod(1081, 'Paper Contoh', 10, 2, 120000, 'paperbag10l')]));
var kPB = kantongTerakhir('Paper Contoh', 10);
var HPB = hitungAdukan({ tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Paper Contoh|10', unit: '1' }], hasil: [{ nama: 'Paper Contoh', ukuran: '5', unit: '2', kantongJenis: '', kantongJumlah: '' }], upah: '' });
ok('K17: kemasan yang terakhir dibungkus paper bag (buku literan) → tidak ada kantong yang kembali ("bukan kantong kemasan"), modal kemasan utuh',
  !kPB.ada && /bukan kantong kemasan/.test(kPB.sebab || '') && HPB.kembali.length === 0 && HPB.total === 120000 && HPB.tanpaKembali.length === 1, J([kPB, HPB.tanpaKembali]));
muatKotak();
pasok('produksiKemasan', cacheMentah('produksi').concat([prod(1051, 'Campur Contoh', 10, 1, 120000)]));
var dCL = drafBelah('Campur Contoh|5', '', W);
ok('K16: kantong terakhir hasil = gabungan lama yang SUDAH HABIS (tidak ditawarkan layar) → draf tanpa kantong, sebabnya disebut "gabungan lama sudah habis"', !dCL.tolak && dCL.draf.hasil[0].kantongJenis === '' && /gabungan lama\) sudah habis/.test(dCL.kabar), J(dCL));
// owner 19 Des 2026: perbaiki kemasan dibuka di Adukan memakai aturan kantong hasil yang SAMA dengan draf belah (gabungan lama habis tidak diisikan)
var perbaikiCampur = function () { pasok('retur', [{ id: 'qC', tanggal: '2026-09-18', jam: '14:00', jenisAsal: 'kemasan', namaProduk: 'Campur Contoh', ukuranKemasan: 5, jumlahUnit: 0.9, jumlahDikembalikan: 0.9, totalKg: 4.5, kemasanDibuka: true, kgDikembalikan: 4.5, kondisi: 'tidak_utuh', catatan: 'dibuka' }]);
  pasok('karantina', [{ id: 'qC', tanggal: '2026-09-18', asalRetur: true, jenisAsal: 'kemasan', namaProduk: 'Campur Contoh', ukuranKemasan: 5, totalKg: 4.5, catatan: 'dibuka', statusTindakan: 'belum_diputuskan' }]);
  pasok('batchMasuk', [{ id: 'bC', tanggal: '2026-09-01', pemasok: 'PEMASOK CONTOH', caraBayar: 'utang', biayaBongkar: 0, merkList: [{ merk: 'Karung Contoh', satuan: 'karung', beratKarung: 50, jumlahKarung: 2, totalKg: 100, subtotalHarga: 1300000, hargaPerKg: 13000 }] }]);
  return drafPerbaikiKarantina('qC', 'Karung Contoh', W); };
var dPC = perbaikiCampur();
ok('K16 perbaiki: kemasan dibuka dari karantina, kantong terakhirnya gabungan lama yang SUDAH HABIS → draf Adukan perbaikan tanpa kantong (sama dengan draf belah)', !dPC.tolak && !!dPC.draf && dPC.draf.hasil[0].kantongJenis === '' && dPC.draf.hasil[0].kantongJumlah === '', J(dPC));
pasok('stokBahanKemasan', cacheMentah('bahanKemasan').concat([{ id: 'k9', tanggal: '2026-09-01', jenis: '5kg_kembangbmw', tipe: 'saldoAwal', jumlah: 10, hargaTotal: 11000 }]));
ok('K16: gabungan lama yang masih bersisa → dipakai apa adanya (kantong 5kg_kembangbmw × 2)', drafBelah('Campur Contoh|5', '', W).draf.hasil[0].kantongJenis === '5kg_kembangbmw', J(drafBelah('Campur Contoh|5', '', W)));
var dPC2 = perbaikiCampur();
ok('K16 perbaiki: gabungan lama yang masih bersisa → draf perbaikan memakainya (5kg_kembangbmw × 1)', !dPC2.tolak && !!dPC2.draf && dPC2.draf.hasil[0].kantongJenis === '5kg_kembangbmw' && dPC2.draf.hasil[0].kantongJumlah === '1', J(dPC2));
muatKotak();

// ================= T · TABLET (Penjaga laci & karyawan) =================
var hasilStaf = {};
[['ben', BEN], ['karyawan', KRY]].forEach(function (x) {
  var akun = x[1]; var ds = Object.assign({}, d10.draf, { batasHasil: batasHasilAdukan(akun), batasDok: batasDokumenKirim(akun) }); var r = susunSimpanAdukan(ds, W, YAKIN);
  var kr = r.dokumen ? kirim(akun, r.dokumen) : { tolak: 'adukan ditolak: ' + r.tolak };
  ok('T1 ' + x[0] + ': adukan belah dari tablet tersusun & lolos penjaga kiriman perangkat (akses.js periksaKiriman: kantong kembali sah = kembaliSah)', !r.tolak && !kr.tolak && dokKol(r, 'stokBahanKemasan', 'kembali').length === 1, J([r.tolak, kr]));
  hasilStaf[x[0]] = { uid: akun.uid, email: akun.email, peran: akun.peran, dokumen: (r.dokumen || []).map(function (d) { return { koleksi: d.koleksi, data: beriAtribusiAkun(d.data, akun, { perangkat: 'Tablet contoh', kini: W.kini }, false) }; }) };
});
var kbSah = { koleksi: 'stokBahanKemasan', data: { id: 7001, tipe: 'kembali', jenis: '10kg_kembang', jumlah: 1, hargaTotal: 1833, tanggal: W.tanggal } };
var ubahKB = function (o) { return [{ koleksi: 'stokBahanKemasan', data: Object.assign({}, kbSah.data, o) }]; };
ok('T2: penjaga kiriman menolak kantong kembali tidak sah: jumlah 0 / 101 / pecahan / teks, hargaTotal minus, jenis kosong; tipe beli dari staf tetap ditolak (hak harga beli)',
  /tidak sah/.test(kirim(BEN, ubahKB({ jumlah: 0 })).tolak || '') && /tidak sah/.test(kirim(BEN, ubahKB({ jumlah: 101 })).tolak || '') && /tidak sah/.test(kirim(BEN, ubahKB({ jumlah: 1.5 })).tolak || '')
  && /tidak sah/.test(kirim(BEN, ubahKB({ jumlah: '1' })).tolak || '') && /tidak sah/.test(kirim(BEN, ubahKB({ hargaTotal: -1 })).tolak || '') && /tidak sah/.test(kirim(KRY, ubahKB({ jenis: '' })).tolak || '')
  && !!kirim(BEN, ubahKB({ tipe: 'beli' })).tolak && !/tidak sah/.test(kirim(BEN, ubahKB({ tipe: 'beli' })).tolak) && !kirim(BEN, [kbSah]).tolak, J([kirim(BEN, ubahKB({ tipe: 'beli' })), kirim(BEN, ubahKB({ jumlah: 101 }))]));
// owner 15 Des 2026 (v30-2): buku LITERAN kini menerima 'kembali' berjenis KARUNG BEKAS saja (karungbekas / karungbekas_<uk>kg_<merek>) — kantong kemasan
// di buku literan tetap ditolak (penjaga: "karung bekas kembali tidak sah"), paper bag juga; karung bekas per merek & campur lolos
ok('T2b: kantong KEMASAN kembali staf di buku LITERAN ditolak penjaga kiriman (v30-2 hanya karung bekas di buku literan); paper bag ditolak; karung bekas per merek & campur lolos',
  /karung bekas kembali tidak sah/.test(kirim(BEN, [{ koleksi: 'stokBahanLiteran', data: kbSah.data }]).tolak || '') && !!kirim(KRY, [{ koleksi: 'stokBahanLiteran', data: kbSah.data }]).tolak
  && !!kirim(BEN, [{ koleksi: 'stokBahanLiteran', data: Object.assign({}, kbSah.data, { jenis: 'paperbag5l' }) }]).tolak
  && !kirim(BEN, [{ koleksi: 'stokBahanLiteran', data: Object.assign({}, kbSah.data, { jenis: 'karungbekas_50kg_contoh' }) }]).tolak && !kirim(KRY, [{ koleksi: 'stokBahanLiteran', data: Object.assign({}, kbSah.data, { jenis: 'karungbekas' }) }]).tolak,
  J([kirim(BEN, [{ koleksi: 'stokBahanLiteran', data: kbSah.data }]), kirim(BEN, [{ koleksi: 'stokBahanLiteran', data: Object.assign({}, kbSah.data, { jenis: 'karungbekas_50kg_contoh' }) }])]));
hasilStaf.literan = { uid: BEN.uid, email: BEN.email, peran: BEN.peran, dokumen: [{ koleksi: 'stokBahanLiteran', data: beriAtribusiAkun(Object.assign({}, kbSah.data, { id: 7002 }), BEN, { perangkat: 'Tablet contoh', kini: W.kini }, false) }] };
ok('T2c: jenis kantong kembali wajib berbentuk kantong kemasan <ukuran>kg_<merek> (= pola rules v30): karung bekas / paper bag / teks bebas ditolak penjaga kiriman; semua jenis kantong kemasan yang dikenal (termasuk gabungan lama terpanjang) lolos',
  /tidak sah/.test(kirim(BEN, ubahKB({ jenis: 'karungbekas' })).tolak || '') && /tidak sah/.test(kirim(BEN, ubahKB({ jenis: 'paperbag10l' })).tolak || '') && /tidak sah/.test(kirim(BEN, ubahKB({ jenis: 'Kantong Apa Saja' })).tolak || '')
  && !kirim(BEN, ubahKB({ jenis: '20kg_putriagri_lele_persik' })).tolak && JENIS_BAHAN_KEMASAN.concat(Object.keys(KANTONG_GABUNGAN_LAMA)).every(function (j) { return KEMBALI_JENIS_RX.test(j); }), J(kirim(BEN, ubahKB({ jenis: 'karungbekas' }))));
hasilStaf.jenisBebas = { uid: BEN.uid, email: BEN.email, peran: BEN.peran, dokumen: [{ koleksi: 'stokBahanKemasan', data: beriAtribusiAkun(Object.assign({}, kbSah.data, { id: 7003, jenis: 'karungbekas' }), BEN, { perangkat: 'Tablet contoh', kini: W.kini }, false) }] };
ok('T3: batas penjaga = batas rules (akses.js KEMBALI_MAKS_JUMLAH = stok-adukan-logika KEMBALI_MAKS_STAF = 100, tipe "kembali" sama)', KEMBALI_MAKS_JUMLAH === 100 && KEMBALI_MAKS_STAF === 100 && KEMBALI_TIPE === KEMBALI_TIPE_STAF);
var d101 = { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Kembang|10', unit: '101' }], hasil: [{ nama: 'Kembang', ukuran: '5', unit: '202', kantongJenis: '', kantongJumlah: '' }], upah: '' };
ok('T4: dari tablet, satu baris bongkar 101 unit DITOLAK ("paling banyak 100 unit"); owner (tanpa batas) boleh', /paling banyak 100 unit/.test(susunSimpanAdukan(Object.assign({}, d101, { batasHasil: 8, batasDok: 17 }), W, YAKIN).tolak || '') && !susunSimpanAdukan(d101, W, YAKIN).tolak,
  susunSimpanAdukan(Object.assign({}, d101, { batasHasil: 8, batasDok: 17 }), W, YAKIN).tolak);
var hs8 = []; for (var i = 0; i < 8; i++) hs8.push({ nama: 'Hasil ' + i, ukuran: '5', unit: '1', kantongJenis: '5kg_kembang', kantongJumlah: '1' });
var d17 = { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Kembang|50', unit: '1' }, { kunci: 'Kembang|10', unit: '1' }], hasil: hs8, upah: '' };
var d18 = Object.assign({}, d17, { bahanKemasan: d17.bahanKemasan.concat([{ kunci: 'Kembang|20', unit: '1' }]) });
var r17 = susunSimpanAdukan(Object.assign({}, d17, { batasHasil: 8, batasDok: 17 }), W, YAKIN), r18 = susunSimpanAdukan(Object.assign({}, d18, { batasHasil: 8, batasDok: 17 }), W, YAKIN);
ok('T5: batas sekali kirim menghitung dokumen kantong kembali: 8 hasil berkantong + 1 kembali = 17 dokumen lolos; + 1 kembali lagi = 18 DITOLAK sebelum dikirim (owner tanpa batas)',
  !r17.tolak && r17.dokumen.length === 17 && /18 catatan/.test(r18.tolak || '') && /batas sekali kirim/.test(r18.tolak || '') && !susunSimpanAdukan(d18, W, YAKIN).tolak && !kirim(BEN, r17.dokumen).tolak, J([r17.tolak, r17.dokumen && r17.dokumen.length, r18.tolak]));
// ½ karung dari tablet (tinjauan 10 Des): karung 50 kg yang dulu BERKANTONG dipecah → TANPA kantong kembali (karungnya tidak dikosongkan), modal utuh, jadi
// nota ½ dari tablet tidak butuh rules v30 (dinilai teks rules v29 & v30 di periksa_rules_tablet)
pasok('produksiKemasan', cacheMentah('produksi').concat([prod(1061, 'Rantang Contoh', 50, 2, 702500, '25kg_kembang')]));
var pcS = skPecah({ setengahDari: 'Rantang Contoh|50', namaProduk: 'Rantang Contoh', setengahHargaBaru: 0 }, W);
ok('T6: ½ karung dari karung 50 kg BERKANTONG (tablet): pemecah tanpa kantong kembali, modal 25 kg = ½ × 702.500 = 351.250 utuh; lolos penjaga kiriman Penjaga laci',
  !pcS.tolak && !(pcS.dokumen || []).some(function (d) { return d.data.tipe === 'kembali' || /^stokBahan/.test(d.koleksi); }) && pcS.hppPerUnit === 351250 && !kirim(BEN, pcS.dokumen).tolak, J(pcS));
hasilStaf.setengah = { uid: BEN.uid, email: BEN.email, peran: BEN.peran, dokumen: (pcS.dokumen || []).map(function (d) { return { koleksi: d.koleksi, data: beriAtribusiAkun(d.data, BEN, { perangkat: 'Tablet contoh', kini: W.kini }, false) }; }) };
muatKotak();
print(J({ lulus: lulus, gagal: gagal, staf: hasilStaf }));
"""

LAYAR = PEMBUKA + r"""
var __tulis = []; var __jawab = null;
tulisDokumen = function (dok, hapus) { __tulis.push({ dok: dok || [], hapus: hapus || [] }); return Promise.resolve(__jawab || { ok: true }); };
tulisBertahap = function () { __tulis.push({ bertahap: true }); return Promise.resolve({ ok: true }); };
var kuras = function () { for (var i = 0; i < 20; i++) { if (typeof drainMicrotasks === 'function') drainMicrotasks(); } };
var akunKini = null;
var aS = __akar(); var SL_ = pasangLayarStok(aS, { akun: function () { return akunKini; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, sekarang: function () { return new Date(Date.now()); }, statusRingkas: function () { return ''; },
  versiData: function () { return __versi; }, keranjangJual: function () { return JL.keadaan.baca(); }, bukaHarga: null });
var opsiJ = { akun: function () { return akunKini; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, statusTeks: function () { return ''; }, statusAwas: function () { return false; },
  statusRingkas: function () { return ''; }, versiData: function () { return __versi; }, pemegang: function () { return null; }, bukaStok: function (lembar, tab, isi) { SL_.buka(lembar, tab, isi); } };
var aJ = __akar(); var JL = pasangLayarJual(aJ, opsiJ); JL.keadaan.setel({ jalur: 'kemasan', sekarang: new Date(Date.now()) });
var HJ = function () { return aJ.__html || ''; }; var HS = function () { return aS.__html || ''; };
var potong = function (h, k) { var i = h.indexOf(k); return i < 0 ? '(tidak ada ' + k + ')' : h.slice(i, i + 900); };
// ---- Jual › Kemasan: kartu Kembang — 5 kg & 25 kg & 2,5 kg habis → tombol cepat
ok('LJ1: Jual › Kemasan — kartu Kembang memuat tombol "Belah dari 10 kg" untuk 5 kg habis (data-kecil/besar benar) dan "Belah dari 50 kg" untuk 25 kg habis',
  HJ().indexOf('data-k="belah-Kembang|5" data-aksi="belah" data-kecil="Kembang|5" data-besar="Kembang|10"') >= 0 && HJ().indexOf('data-k="belah-Kembang|25" data-aksi="belah" data-kecil="Kembang|25" data-besar="Kembang|50"') >= 0
  && /5 kg habis · <b>Belah dari 10 kg<\/b> <span class="ket">sisa 3 · 1 × 10 kg → 2 × 5 kg<\/span>/.test(HJ()), potong(HJ(), 'km-belah-'));
ok('LJ2: Pandan Contoh 20 kg habis TANPA tombol belah (25 / 50 kg tidak habis dibagi 20); 10 kg habis → belah dari 50 kg', HJ().indexOf('data-k="belah-Pandan Contoh|20"') < 0 && HJ().indexOf('data-kecil="Pandan Contoh|10" data-besar="Pandan Contoh|50"') >= 0, potong(HJ(), 'Pandan Contoh'));
var rakJ = function () { var s = JL.keadaan.baca(); sinkronKeranjang(s); return susunRak(s); };
var c5 = rakJ().kemasan.filter(function (c) { return c.kunci === 'Kembang|5'; })[0];
JL.keadaan.setel({ lembar: 'jumlah', pilih: c5 });
ok('LJ3: lembar barang habis (Kembang 5 kg) — tombol "Belah dari 10 kg" di samping "Isi — adukan"', HJ().indexOf('data-k="lb-belah" data-aksi="belah" data-kecil="Kembang|5" data-besar="Kembang|10"') >= 0 && HJ().indexOf('Belah dari 10 kg · sisa 3 · 1 × 10 kg → 2 × 5 kg') >= 0 && HJ().indexOf('data-aksi="arIsi"') >= 0, potong(HJ(), 'mau diapakan'));
JL.keadaan.setel({ lembar: null, pilih: null });
// ketuk → Stok › Adukan terisi, tanpa tulisan
aJ.__aksi.belah({ kecil: 'Kembang|5', besar: 'Kembang|10' }); kuras();
var sA = SL_.keadaan.baca();
ok('LJ4: ketuk tombol belah di Jual → Stok › Adukan terbuka dengan draf TERISI (1 × Kembang 10 kg → 2 × Kembang 5 kg, kantong 5kg_kembang × 2, tanggal hari ini) & kabar "Belum tersimpan"',
  sA.lembar === 'adukan' && J(sA.adukan.bahanKemasan) === J([{ kunci: 'Kembang|10', unit: '1' }]) && J(sA.adukan.hasil) === J([{ nama: 'Kembang', ukuran: '5', unit: '2', kantongJenis: '5kg_kembang', kantongJumlah: '2' }]) && sA.adukan.tanggal === W.tanggal && /Belum tersimpan/.test(sA.kabar || ''), J(sA.adukan));
ok('LJ5: TIDAK ada tulisan apa pun sebelum SIMPAN (ketukan Jual & pembukaan Adukan)', __tulis.length === 0, J(__tulis));
SL_.tampilkan(true); SL_.gambar();
ok('LS1: layar Adukan menggambar pita belah, baris kemasan dibongkar dengan kalimat "Kantong lamanya kembali ke buku: 1 × Kantong Kembang 10 kg", ringkasan kantong lama & biaya "− kantong lama kembali"',
  HS().indexOf('data-k="ad-belah"') >= 0 && HS().indexOf('Kantong lamanya kembali ke buku: 1 × Kantong Kembang 10 kg') >= 0 && HS().indexOf('data-k="ad-kembali"') >= 0 && HS().indexOf('+1 × Kantong Kembang 10 kg') >= 0 && HS().indexOf(' − kantong lama kembali ') >= 0, potong(HS(), 'data-k="ad-kembali"'));
ok('LS2: pilihan kemasan dibongkar memuat ukuran apa pun (Kembang 10 · 20 · 50 kg), tombol "+ bongkar kemasan jadi (ukuran apa pun)"', HS().indexOf('data-nilai="Kembang|20"') >= 0 && HS().indexOf('data-nilai="Kembang|50"') >= 0 && HS().indexOf('+ bongkar kemasan jadi (ukuran apa pun)') >= 0, '');
// SIMPAN = satu kiriman berisi kantong kembali
aS.__aksi.aSimpan(); kuras();
var t1 = __tulis[0] || { dok: [] };
ok('LS3: SIMPAN ADUKAN → SATU kiriman: produksi + pakai kantong + kantong KEMBALI 10kg_kembang × 1 (Rp1.833); draf dikosongkan', __tulis.length === 1 && t1.dok.length === 3 && t1.dok.some(function (d) { return d.koleksi === 'stokBahanKemasan' && d.data.tipe === 'kembali' && d.data.jenis === '10kg_kembang' && d.data.hargaTotal === 1833; }) && !SL_.keadaan.baca().adukan.belah, J(__tulis));
// rincian adukan yang tersimpan (tinjauan 10 Des): nilai SELURUH bahan sebelum dikurangi kantong kembali — tidak disebut "kemasan dibongkar" (adukan campuran
// karung + kemasan memuat nilai karung juga)
terapkanKeCache(t1.dok); SL_.keadaan.setel({ bukaA: String(t1.dok[0].data.batchProduksi) }); SL_.gambar();
ok('LS3: rincian adukan tersimpan: "bahan Rp120.167 (Rp122.000 dikurangi kantong lama kembali Rp1.833)" & daftar kantong lama yang kembali; tanpa label "kemasan dibongkar Rp"',
  HS().indexOf('bahan Rp120.167 (Rp122.000 dikurangi kantong lama kembali Rp1.833)') >= 0 && HS().indexOf('kemasan dibongkar Rp') < 0 && HS().indexOf('Kantong lama yang kembali ke bukunya: 1 × Kantong Kembang 10 kg (Rp1.833)') >= 0, potong(HS(), 'data-k="rincian-'));
muatKotak(); SL_.keadaan.setel({ bukaA: null });
// sebelum rules v30 terbit: server menolak kiriman TABLET (akun bukan-owner) yang membawa kantong kembali
SL_.buka('adukan', undefined, { belah: { kecil: 'Kembang|5', besar: 'Kembang|10' } }); __jawab = { gagal: true, pesan: 'tulis ditolak: permission-denied — salinannya ada di Menu › Toko ini › Perangkat & antrean › Antrean kirim (ditolak server)' };
var nT = __tulis.length; akunKini = BEN; aS.__aksi.aSimpan(); kuras();
ok('LS4: kiriman Penjaga laci berisi kantong kembali DITOLAK server (permission-denied) → kabar "rules v30 belum terbit", draf belah TETAP ada', /rules v30 belum terbit/.test(SL_.keadaan.baca().kabar || '') && SL_.keadaan.baca().kabarAwas && !!SL_.keadaan.baca().adukan.belah && __tulis.length === nT + 1, SL_.keadaan.baca().kabar);
akunKini = null; aS.__aksi.aSimpan(); kuras();
ok('LS4b: kiriman OWNER berisi kantong kembali ditolak server → kalimat penolakan APA ADANYA, tanpa "rules v30" (owner boleh menulis kantong kembali sejak v29 — sebabnya lain)',
  !/rules v30/.test(SL_.keadaan.baca().kabar || '') && /DITOLAK: tulis ditolak: permission-denied/.test(SL_.keadaan.baca().kabar || '') && __tulis.length === nT + 2 && __tulis[nT + 1].dok.some(function (d) { return d.data.tipe === 'kembali'; }), SL_.keadaan.baca().kabar);
akunKini = BEN;
var dTanpa = { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Kembang|50', unit: '1' }], hasil: [{ nama: 'Kembang', ukuran: '25', unit: '2', kantongJenis: '', kantongJumlah: '' }], upah: '' };
SL_.keadaan.setel({ adukan: dTanpa, yakinA: {} }); aS.__aksi.aSimpan(); kuras();
ok('LS5: penolakan server kiriman Penjaga laci TANPA kantong kembali tidak menyebut rules v30 (kalimat penolakan apa adanya)', !/rules v30/.test(SL_.keadaan.baca().kabar || '') && /DITOLAK: tulis ditolak/.test(SL_.keadaan.baca().kabar || ''), SL_.keadaan.baca().kabar);
__jawab = null; __tulis = []; akunKini = null;
// ---- Stok › Gudang: kartu Kemasan habis
SL_.keadaan.setel({ lembar: null, tab: 'gudang', adukan: null, kabar: '' }); SL_.gambar();
ok('LG1: Stok › Gudang — kartu "Kemasan habis · bisa dibelah" memuat Kembang 5 kg (tombol Belah dari 10 kg) & Pandan Contoh 10 kg (Belah dari 50 kg), tanpa Pandan Contoh 20 kg',
  HS().indexOf('data-k="kemasan-habis"') >= 0 && HS().indexOf('data-k="kh-belah-Kembang|5" data-aksi="aBelah" data-kecil="Kembang|5" data-besar="Kembang|10">Belah dari 10 kg') >= 0 && HS().indexOf('data-kecil="Pandan Contoh|10" data-besar="Pandan Contoh|50"') >= 0 && HS().indexOf('kh-Pandan Contoh|20') < 0, potong(HS(), 'data-k="kemasan-habis"'));
// tinjauan 10 Des: draf adukan yang belum disimpan TIDAK ditimpa tombol belah — draf belah menunggu ketukan kedua "Pakai draf belah"
var DRAF_LAMA = { tanggal: W.tanggal, bahan: [{ merk: 'Karung Contoh', kg: '10' }], bahanKemasan: [], hasil: [{ nama: 'Lain', ukuran: '5', unit: '2', kantongJenis: '', kantongJumlah: '' }], upah: '' };
localStorage.setItem('miqbal_baru_draf_adukan', J(DRAF_LAMA));
aS.__aksi.aBelah({ kecil: 'Kembang|25', besar: 'Kembang|50' }); kuras(); SL_.gambar(); var sG = SL_.keadaan.baca();
ok('LG2: ketuk "Belah dari 50 kg" di Gudang saat ada draf adukan lain yang BELUM disimpan → Adukan terbuka dengan draf lama UTUH (layar & perangkat), draf belah menunggu, kabar awas "BELUM dipasang", pita "Pakai draf belah"; tanpa tulisan',
  sG.lembar === 'adukan' && J(sG.adukan) === J(DRAF_LAMA) && localStorage.getItem('miqbal_baru_draf_adukan') === J(DRAF_LAMA) && !!sG.belahTunda && J(sG.belahTunda.draf.bahanKemasan) === J([{ kunci: 'Kembang|50', unit: '1' }])
  && /draf belah BELUM dipasang/.test(sG.kabar) && sG.kabarAwas && HS().indexOf('data-k="ad-belah-tunda"') >= 0 && HS().indexOf('data-aksi="aBelahPakai"') >= 0 && HS().indexOf('Draf belah menunggu: 1 × Kembang 50 kg → 2 × Kembang 25 kg') >= 0 && __tulis.length === 0, J([sG.kabar, sG.adukan, potong(HS(), 'ad-belah-tunda')]));
aS.__aksi.aBelahPakai(); kuras(); sG = SL_.keadaan.baca();
ok('LG2: ketuk "Pakai draf belah" → Adukan terisi 1 × Kembang 50 kg → 2 × 25 kg (kantong 25kg_kembang × 2), draf perangkat = draf belah, kabar "Draf adukan sebelumnya dibuang"; tanpa tulisan',
  J(sG.adukan.bahanKemasan) === J([{ kunci: 'Kembang|50', unit: '1' }]) && sG.adukan.hasil[0].kantongJenis === '25kg_kembang' && !sG.belahTunda && JSON.parse(localStorage.getItem('miqbal_baru_draf_adukan')).belah.kecil === 'Kembang|25'
  && /Draf adukan sebelumnya dibuang/.test(sG.kabar) && __tulis.length === 0, J(sG));
aS.__aksi.aBelah({ kecil: 'Kembang|25', besar: 'Kembang|50' }); kuras();
ok('LG2: ketuk tombol belah yang SAMA lagi atas draf belah yang belum diubah → langsung terpasang, tidak bertanya', !SL_.keadaan.baca().belahTunda && !SL_.keadaan.baca().kabarAwas, SL_.keadaan.baca().kabar);
var dUbah = JSON.parse(localStorage.getItem('miqbal_baru_draf_adukan')); dUbah.upah = '3.000'; dUbah.hasil[0].kantongJenis = ''; localStorage.setItem('miqbal_baru_draf_adukan', J(dUbah)); SL_.keadaan.setel({ adukan: dUbah });
aS.__aksi.aBelah({ kecil: 'Kembang|25', besar: 'Kembang|50' }); kuras();
ok('LG2: draf belah yang SUDAH DIUBAH orang (upah, kantong) untuk kemasan yang sama → tidak ditimpa diam-diam: ditanya dulu (dulu hanya belah.kecil yang dibanding)',
  !!SL_.keadaan.baca().belahTunda && SL_.keadaan.baca().adukan.upah === '3.000' && JSON.parse(localStorage.getItem('miqbal_baru_draf_adukan')).upah === '3.000', J(SL_.keadaan.baca().kabar));
aS.__aksi.aBelahBatal(); kuras();
ok('LG2: "Tetap draf ini" → draf belah dibuang, draf yang diubah tetap', !SL_.keadaan.baca().belahTunda && SL_.keadaan.baca().adukan.upah === '3.000' && __tulis.length === 0, J(SL_.keadaan.baca().kabar));
localStorage.removeItem('miqbal_baru_draf_adukan'); aS.__aksi.aBelah({ kecil: 'Kembang|25', besar: 'Kembang|50' }); kuras();
SL_.gambar();
ok('LG3: kemasan 50 kg tanpa kantong → layar menyebut "Kantong lamanya tidak kembali: dibuat tanpa kantong"', HS().indexOf('Kantong lamanya tidak kembali: dibuat tanpa kantong') >= 0, potong(HS(), 'data-k="ak-kantong-0"'));
ok('LG3: kantong tidak kembali karena tidak ada kantongnya (bukan data janggal) → kalimat biasa, TANPA tanda awas', HS().indexOf('<div class="ket " data-k="ak-kantong-0">Kantong lamanya tidak kembali: dibuat tanpa kantong') >= 0, potong(HS(), 'data-k="ak-kantong-0"'));
pasok('produksiKemasan', cacheMentah('produksi').concat([prod(1031, 'Nol Contoh', 10, 2, 0, '10kg_kembang')]));
SL_.keadaan.setel({ adukan: { tanggal: W.tanggal, bahan: [], bahanKemasan: [{ kunci: 'Nol Contoh|10', unit: '1' }], hasil: [{ nama: 'Nol Contoh', ukuran: '5', unit: '2', kantongJenis: '', kantongJumlah: '' }], upah: '' } }); SL_.gambar();
ok('LG4: kemasan bermodal Rp0 → baris kemasan dibongkar & ringkasan kantong lama menyebut "lebih kecil dari harga kantongnya" BERTANDA AWAS (dulu kalimat biasa, kantong kembali Rp0)',
  HS().indexOf('<div class="ket awas-teks" data-k="ak-kantong-0">Kantong lamanya tidak kembali: modal kemasan yang dibongkar (Rp0) lebih kecil dari harga kantongnya') >= 0 && HS().indexOf('<div class="ket awas-teks" data-k="adt-1">') >= 0, potong(HS(), 'data-k="ak-kantong-0"'));
print(J({ lulus: lulus, gagal: gagal }));
"""


def _ganti_bagian(js, p, isi):
    """Bagian modul `p` di bundel diganti teks lain (asap: kode main) — penanda '// ===== jalur =====' bundel_baru."""
    tanda = '\n// ===== ' + p + ' =====\n'
    if js.count(tanda) != 1: raise ValueError('modul %s tidak tepat sekali di bundel' % p)
    i = js.index(tanda); j = js.find('\n// ===== ', i + len(tanda)); j = len(js) if j < 0 else j
    return js[:i] + tanda + bundel_baru.polos(isi) + js[j:]


def _bundel(ganti=None, modul_lama=None):
    """Bundel logika + layar Jual & Stok (uji_cache_chip_literan.bundel) — ganti = [(jalur, lama, baru)] dirusak di TEKS bundel (kontrol; berkas tidak disentuh),
    modul_lama = {jalur: isi} bagian modul diganti (asap: kode main)."""
    js, lay, app = uji_cache_chip_literan.bundel(None)
    for p, isi in (modul_lama or {}).items(): js = _ganti_bagian(js, p, isi)
    for p, a, b in (ganti or []):
        if p in (JS, SJ):
            if lay.count(a) != 1: raise ValueError('KONTROL BASI %s (%d× di bundel layar)' % (a[:70], lay.count(a)))
            lay = lay.replace(a, b, 1)
        else:
            if js.count(a) != 1: raise ValueError('KONTROL BASI %s (%d× di bundel)' % (a[:70], js.count(a)))
            js = js.replace(a, b, 1)
    return js, lay, app


def jalan(ganti=None):
    js, lay, _app = _bundel(ganti)
    lay = lay.replace("var bukanOwner = function () { return false; };", "var bukanOwner = function (a) { return !!a && a.jenis !== 'owner'; };")
    lulus = 0; gagal = []; staf = {}
    for nama, sken, pakai_layar in (('LOGIKA', LOGIKA, False), ('LAYAR', LAYAR, True)):
        h, e = uji_wadah_bernama.jalan(JAM + js + (uji_cache_chip_literan.PROKSI + lay if pakai_layar else '') + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + sken)
        if h is None: gagal.append(nama + ': JSC JATUH ' + str(e)[-900:]); continue
        lulus += h['lulus']; gagal += [nama + ': ' + x for x in h['gagal']]
        if h.get('staf'): staf = h['staf']
    return lulus, gagal, staf


def periksa_rules_tablet(staf, rules_teks, rules_lama):
    """Tiap dokumen adukan belah dari tablet (Ben & karyawan, atribusi penulis pusat) dinilai TEKS rules: v30 → semua create LOLOS; v29 → kantong kembali DITOLAK."""
    lulus = 0; salah = []
    try: R = rules_mini.Rules(rules_teks); R29 = rules_mini.Rules(rules_lama)
    except Exception as e: return 0, ['RULES: penafsir mini gagal membaca rules: ' + str(e)[:200]]
    jam = rules_mini.Ts.dari_iso(JAM_RULES)
    for peran in ('ben', 'karyawan'):
        x = staf.get(peran)
        if not x or not x.get('dokumen'): salah.append('RULES: adukan belah ' + peran + ' tidak terbentuk'); continue
        if not any(d['koleksi'] == 'stokBahanKemasan' and d['data'].get('tipe') == 'kembali' for d in x['dokumen']): salah.append('RULES: adukan ' + peran + ' tanpa kantong kembali'); continue
        # v32: akun.peran di aplikasi = id jabatan (peranKanon); dokumen aksesAkun di server tetap 'ben' sampai owner merapikan (fase 2) — v29/v30 hanya mengenal 'ben'
        db = {'aksesAkun/' + x['uid']: {'uid': x['uid'], 'nama': peran.upper() + ' CONTOH', 'email': x['email'], 'peran': 'ben' if x['peran'] == 'penjagaLaci' else x['peran'], 'aktif': True}}
        for d in x['dokumen']:
            h = R.nilai('create', d['koleksi'], str(d['data'].get('id')), auth={'uid': x['uid'], 'email': x['email']}, data=d['data'], sebelum=db, jam=jam)
            if h.boleh: lulus += 1
            else: salah.append('RULES v30: %s membuat %s (%s) DITOLAK teks rules — adukan belah dari tablet tidak akan sampai%s' % (peran, d['koleksi'], d['data'].get('tipe') or '', (' · ' + h.galat) if h.galat else ''))
            h29 = R29.nilai('create', d['koleksi'], str(d['data'].get('id')), auth={'uid': x['uid'], 'email': x['email']}, data=d['data'], sebelum=db, jam=jam)
            harap = not (d['koleksi'] == 'stokBahanKemasan' and d['data'].get('tipe') == 'kembali')
            if h29.boleh == harap: lulus += 1
            else: salah.append('RULES v29: %s membuat %s (%s) → %s, harap %s (rules v30 wajib terbit untuk kantong kembali; yang lain tidak berubah)' % (peran, d['koleksi'], d['data'].get('tipe') or '', 'LOLOS' if h29.boleh else 'DITOLAK', 'LOLOS' if harap else 'DITOLAK'))
    # tinjauan 10 Des: kantong kembali staf (bentuk sah) di buku LITERAN dan berjenis bukan kantong kemasan (karung bekas) di buku kemasan → DITOLAK teks
    # rules v30 (dan v29) — v30 hanya membuka buku kantong kemasan, jenis <ukuran>kg_<merek>
    for kunci, kal in (('literan', 'kantong kembali staf di buku literan (paper bag / karung bekas)'), ('jenisBebas', 'kantong kembali staf berjenis bukan kantong kemasan')):
        x = staf.get(kunci)
        if not x or not x.get('dokumen'): salah.append('RULES: dokumen uji %s dari tablet tidak terbentuk' % kunci); continue
        db = {'aksesAkun/' + x['uid']: {'uid': x['uid'], 'nama': 'BEN CONTOH', 'email': x['email'], 'peran': 'ben' if x['peran'] == 'penjagaLaci' else x['peran'], 'aktif': True}}   # v32: aksesAkun server tetap ben sampai fase 2
        for d in x['dokumen']:
            for nama_r, Rx in (('v30', R), ('v29', R29)):
                h = Rx.nilai('create', d['koleksi'], str(d['data'].get('id')), auth={'uid': x['uid'], 'email': x['email']}, data=d['data'], sebelum=db, jam=jam)
                if not h.boleh: lulus += 1
                else: salah.append('RULES %s: %s (%s · %s) LOLOS teks rules — wajib DITOLAK' % (nama_r, kal, d['koleksi'], d['data'].get('jenis')))
    # ½ karung dari tablet (tinjauan 10 Des): tanpa kantong kembali → setiap dokumennya LOLOS di v29 DAN v30 (nota ½ tidak menunggu rules v30)
    x = staf.get('setengah')
    if not x or not x.get('dokumen'): salah.append('RULES: pemecah ½ karung dari tablet tidak terbentuk')
    else:
        db = {'aksesAkun/' + x['uid']: {'uid': x['uid'], 'nama': 'BEN CONTOH', 'email': x['email'], 'peran': 'ben' if x['peran'] == 'penjagaLaci' else x['peran'], 'aktif': True}}   # v32: aksesAkun server tetap ben sampai fase 2
        for d in x['dokumen']:
            for nama_r, Rx in (('v30', R), ('v29', R29)):
                h = Rx.nilai('create', d['koleksi'], str(d['data'].get('id')), auth={'uid': x['uid'], 'email': x['email']}, data=d['data'], sebelum=db, jam=jam)
                if h.boleh: lulus += 1
                else: salah.append('RULES %s: pemecah ½ karung dari tablet — %s DITOLAK teks rules (½ karung tidak boleh menunggu rules v30)%s' % (nama_r, d['koleksi'], (' · ' + h.galat) if h.galat else ''))
    return lulus, salah


# ---- pembaca buku kantong di baru/js: tiap berkas yang membaca stokBahanKemasan / stokBahanLiteran SUDAH diperiksa untuk tipe 'kembali' (beli = uang;
# pakai = laju; opname = susut; saldoAwal = pembuka; sisanya = mesin beku hitungStokBahan* → sisa naik, rata-rata tetap). Berkas baru = tinjau dulu, lalu daftarkan.
PEMBACA = {
    'baru/js/mesin/beku.js': "arus kas & beli: tipe 'beli' saja · laju: 'pakai' · hitungStokBahan*: cabang lain = sisa + harga (rata-rata tetap) · neraca: sisa × rata-rata",
    'baru/js/mesin/pembantu.js': "daftarGerakanKas: tipe 'beli' saja",
    'baru/js/data/toko.js': "ambilBahan* (cache) · lajuLintas: 'pakai' saja",
    'baru/js/data/akses.js': "penjaga kiriman staf: 'pakai' & 'kembali' (kembaliSah) saja",
    'baru/js/data/hemat-baca.js': 'daftar koleksi REST kasir (tanpa tipe)', 'baru/js/data/koleksi.js': 'daftar koleksi', 'baru/js/data/kunci-periode.js': 'kolom tanggal kunci periode',
    'baru/js/layar/gudang-logika.js': "opname & sisa buku (mesin)", 'baru/js/layar/jual-logika.js': 'harga kantong literan (mesin), tulis pakai',
    'baru/js/layar/jurnal-logika.js': "jurnal beli kantong: tipe 'beli' saja", 'baru/js/layar/karcis-logika.js': 'tulis / pulihkan pakai',
    'baru/js/layar/kendali-biaya-logika.js': "kantong dibeli per bulan: tipe 'beli' saja", 'baru/js/layar/kunci-periode-logika.js': 'kolom catatan',
    'baru/js/layar/laporan-logika.js': "susut: tipe 'opname' saja", 'baru/js/layar/menu-logika.js': "opname saja", 'baru/js/layar/periksa-sesudah-logika.js': 'nama koleksi',
    'baru/js/layar/riwayat-barang-logika.js': "opname / beli / saldoAwal / karung bekas; 'kembali' milik Adukan (seperti 'pakai')", 'baru/js/layar/sisa-buku-logika.js': 'karung bekas lahir',
    'baru/js/layar/sistem-logika.js': "laju 'pakai' & opname", 'baru/js/layar/stok-adukan-logika.js': "penulis & pencabut 'kembali'", 'baru/js/layar/stok-karantina-logika.js': "owner 19 Des 2026: draf perbaiki kemasan dibuka — sisa kantong gabungan lama (mesin), aturan draf belah; tidak menulis 'kembali'", 'baru/js/layar/stok-catat-logika.js': "opname & sisa buku (mesin)",
    'baru/js/layar/stok-kantong-logika.js': "beli / riwayat harga / buku beli: tipe 'beli' saja; rak: sisa (mesin)", 'baru/js/layar/stok-pantau-logika.js': 'sisa buku (mesin)',
    'baru/js/layar/stok.js': "kabar kiriman berisi 'kembali'", 'baru/js/layar/susut-harga-logika.js': "belanja: tipe 'beli' · susut: opname",
    'baru/js/layar/tutup-buku-logika.js': 'saldo pembuka dari mesin (sisa × rata-rata)', 'baru/js/layar/uang-logika.js': "tempat uang per id (dari) — 'kembali' tanpa uang",
    'baru/js/layar/wadah-bernama-logika.js': 'karung bekas literan; owner 15 Des: kelahiran ke buku per merek & ukuran / buku kantong (opname)',
    'baru/js/layar/karung-bekas-logika.js': "owner 15 Des 2026: nama merek dari catatan buku (merkKb / merkAsal, tipe apa pun) · sisa & harga (mesin) — 'kembali' sisa naik, rata-rata tetap", 'baru/js/layar/wadah-jual-logika.js': 'sisa & modal (mesin)', 'baru/js/layar/waktu-tutup-logika.js': 'jam per id',
}
RX_PEMBACA = re.compile(r"ambilBahanKemasan|ambilBahanLiteran|hitungStokBahanKemasan|hitungStokBahanLiteran|stokBahanKemasan|stokBahanLiteran|KOLEKSI_BAHAN_(?:KEMASAN|LITERAN)")


def periksa_pembaca(daftar=None):
    ada = sorted(os.path.relpath(p, AKAR) for p in glob.glob(os.path.join(AKAR, 'baru', 'js', '**', '*.js'), recursive=True) if RX_PEMBACA.search(open(p, encoding='utf-8').read()))
    ada = daftar if daftar is not None else ada
    baru_ = [p for p in ada if p not in PEMBACA]; hilang = [p for p in PEMBACA if p not in ada]
    out = []
    if baru_: out.append('pembaca buku kantong BARU belum ditinjau untuk tipe kembali: ' + ', '.join(baru_))
    if hilang: out.append('daftar pembaca buku kantong basi (berkas tidak lagi membaca): ' + ', '.join(hilang))
    return out


# ---- ASAP data toko (lokal): kode di main (sebelum) vs cabang ini (sesudah) atas cadangan — laba, arus kas, neraca bulan lampau, buku kantong & kemasan,
# buku adukan byte-sama; tombol belah atas data toko tersusun & tiap drafnya Σ persis (owner). Hanya jumlah yang dicetak (tanpa nama / rupiah toko).
ASAP = r"""
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); }); setelSumber('cadangan', 'cadangan toko'); __dom['jualKarungBerat'] = { value: '50' };
var bulan = ['2026-08', '2026-09', '2026-10', '2026-11']; var akhir = { '2026-08': '2026-08-31', '2026-09': '2026-09-30', '2026-10': '2026-10-31', '2026-11': '2026-11-30' };
var o = { laba: {}, arus: {}, neraca: {} };
bulan.forEach(function (b) { var c = function (t) { return String(t || '').slice(0, 7) === b; }; o.laba[b] = hitungLabaRentang(c); o.arus[b] = hitungArusKasInti(c); o.neraca[b] = hitungNeraca(akhir[b]); });
o.kantong = hitungStokBahanKemasan(); o.literan = hitungStokBahanLiteran(); o.kemasan = hitungStokKemasan();
o.adukan = daftarAdukan(1e9).map(function (a) { var r = rincianAdukan(a.batch); return [a.batch, a.total, a.bahanTeks, a.hasilTeks, r ? [r.biaya.bahan, r.biaya.kantong, r.biaya.upah, r.biaya.total, r.bisaHapus] : null]; });
var keluar = { sidik: JSON.stringify(o) };
if (typeof belahUntuk === 'function') {
  var W = { tanggal: '2026-12-08', jam: '20:00', kini: '2026-12-08T13:00:00.000Z', idUnik: (function () { var n = 9e12; return function () { n += 1; return n; }; })() };
  var KH = kemasanHabisBelah(); var salah = 0, kembali = 0, tanpa = 0;
  KH.forEach(function (x) { var d = drafBelah(x.kunci, x.belah.kunci, W); if (d.tolak) { salah++; return; } var h = hitungAdukan(d.draf); var r = susunSimpanAdukan(d.draf, W, { bahan: true, kemasan: true, kantong: true, kantongKosong: true, susut: true, mundur: true });
    if (r.tolak || Math.abs(h.sahH.reduce(function (a, y) { return a + y.hppPerUnit * y.unit; }, 0) - h.total) > 1e-6 || h.total < 0) salah++; if (h.kembali.length) kembali++; else tanpa++; });
  keluar.belah = { tombol: KH.length, salah: salah, kembali: kembali, tanpa: tanpa, kembaliDiData: 0, yatim: 0 };
  // fitur ini dipakai toko sejak rules v30 (16 Des 2026): kantong kembali di data = wajar, tetapi tiap catatannya wajib menunjuk adukan yang masih ada
  var AD = {}; ambilProduksi().forEach(function (p) { AD[String(p.batchProduksi || p.id)] = 1; });
  ambilBahanKemasan().concat(ambilBahanLiteran()).forEach(function (d) { if (d.tipe !== 'kembali') return; keluar.belah.kembaliDiData++; if (!AD[String(d.batchProduksi)]) keluar.belah.yatim++; });
}
print(JSON.stringify(keluar));
"""


def _git(*a):
    r = subprocess.run(['git'] + list(a), cwd=AKAR, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def asap():
    cad = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')), key=os.path.basename)
    if not cad: print('ASAP DATA TOKO: dilewati (tidak ada cadangan di _privat/ — CI)'); return []
    dasar = (_git('merge-base', 'HEAD', 'main') or '').strip()
    if not dasar: print('ASAP DATA TOKO: dilewati (cabang main tidak ada untuk pembanding)'); return []
    beda = [p for p in (_git('diff', '--name-only', dasar, '--', 'baru/js') or '').split() if p.endswith('.js')]
    c = json.load(open(cad[-1], encoding='utf-8')); cj = json.dumps(dict((k, v) for k, v in c.items() if isinstance(v, list)))
    tgl = os.path.basename(cad[-1]).split('miqbal-')[-1][:10]; jam = "var __KINI = new Date('%sT20:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n" % tgl
    hasil = {}
    for sisi in ('sebelum', 'sesudah'):
        lama = {}
        if sisi == 'sebelum':
            js0, _l, _a = uji_cache_chip_literan.bundel(None)
            for p in beda:
                if ('\n// ===== ' + p + ' =====\n') not in js0: continue   # modul layar (jual.js, stok.js) tidak ikut bundel logika
                isi = _git('show', dasar + ':' + p)
                if isi is None: return ['asap: %s tidak ada di main' % p]
                lama[p] = isi
            if not lama: return ['asap: tidak ada modul logika yang berbeda dari main — pembanding sebelum/sesudah tidak berarti']
        js, _lay, _app = _bundel(None, lama)
        h, e = uji_wadah_bernama.jalan(jam + js + '\nvar CAD = ' + cj + ';\n' + ASAP)
        if h is None: return ['asap %s: JSC JATUH %s' % (sisi, str(e)[-600:])]
        hasil[sisi] = h
    sama = hasil['sebelum']['sidik'] == hasil['sesudah']['sidik']; B = hasil['sesudah'].get('belah') or {}
    print('ASAP DATA TOKO (%s): laba · arus kas · neraca Agu–Nov 2026, buku kantong & kemasan, buku adukan (%s) — sebelum (main) vs sesudah: %s · tombol belah %d (draf Σ persis, %d dengan kantong kembali, %d tanpa; salah %d) · kantong kembali di data %d (tanpa adukannya %d)'
          % (os.path.basename(cad[-1]), 'byte-sama' if sama else 'BEDA', 'byte-sama' if sama else 'BEDA', B.get('tombol', 0), B.get('kembali', 0), B.get('tanpa', 0), B.get('salah', 0), B.get('kembaliDiData', 0), B.get('yatim', 0)))
    out = []
    if not sama: out.append('asap: laba / neraca / buku bulan lampau BERGESER oleh kode belah kemasan')
    if B.get('salah') or B.get('yatim'): out.append('asap: draf belah atas data toko ditolak / Σ tidak persis / kantong kembali tanpa adukannya: ' + json.dumps(B))
    return out


RUSAK = [
    ('ukuran 50 / 25 kg saja (bongkar kemasan lama)', AD, "  return Object.keys(st).filter((k) => (st[k].sisaUnit || 0) > 0)\n", "  return Object.keys(st).filter((k) => (st[k].sisaUnit || 0) > 0 && [50, 25].indexOf(Number(st[k].ukuranKemasan)) >= 0)\n"),
    ('belah: ukuran besar tidak wajib habis dibagi', AD, "return L > S && Math.round(L * 1000) % sm === 0 && (Number(c.sisa) || 0) >= 1;", "return L > S && (Number(c.sisa) || 0) >= 1;"),
    ('belah: memilih ukuran TERBESAR', AD, ".sort((a, b) => Number(a.ukuran) - Number(b.ukuran));\n  if (!ok.length) return null;", ".sort((a, b) => Number(b.ukuran) - Number(a.ukuran));\n  if (!ok.length) return null;"),
    ('belah: sisa yang dipegang keranjang Jual diabaikan', AD, "sisa: (st[k].sisaUnit || 0) - wzDiKeranjangAktif('kemasan', k) - wzDiKeranjangParkir('kemasan', k) }));", "sisa: (st[k].sisaUnit || 0) }));"),
    ('belah: kemasan diarsipkan ikut jadi calon', AD, "st[k].namaProduk === nama && !arsip[arKunciKemasan(nama, st[k].ukuranKemasan)])", "st[k].namaProduk === nama)"),
    ('perbaiki kemasan dibuka: kantong gabungan lama yang sudah habis tetap diisikan', 'baru/js/layar/stok-karantina-logika.js', "const jenis = kt.ada && !ktHabis ? kt.jenis : '';", "const jenis = kt.ada ? kt.jenis : '';"),
    ('draf belah: kantong hasil tidak diisi', AD, "const jenis = kt.ada ? kt.jenis : '';\n  const draf", "const jenis = '';\n  const draf"),
    ('draf belah: kantong gabungan lama yang sudah habis tetap dipilih (layar tidak menawarkannya)', AD, "const lamaHabis = kt.ada && kantongLama(kt.jenis) && ", "const lamaHabis = false && kantongLama(kt.jenis) && "),
    ('draf belah: kantong hasil dari catatan terakhir apa pun (beli jadi / ½ karung → draf tanpa kantong)', AD, "const S = Number(s.ukuranKemasan); const kt = kantongHasilTerakhir(s.namaProduk, S);", "const S = Number(s.ukuranKemasan); const kt = kantongTerakhir(s.namaProduk, S);"),
    ('draf belah: catatan TANPA kantong tidak dilewati di sisi kantong hasil', AD, "p.bukaKemasan || !(Number(p.jumlahUnit) > 0) || !p.kantongJenis || !(Number(p.kantongJumlah) > 0)) return;", "p.bukaKemasan || !(Number(p.jumlahUnit) > 0)) return;"),
    ('kantong kembali: ½ karung tidak disebut', AD, "akhir.dariSetengah ? 'hasil ½ karung (separuh karung 50 kg, tanpa kantong toko)' : ", ""),
    ('draf belah: lembar kantong tidak = L/S', AD, "kantongJumlah: jenis ? String(p.unit) : '' }], upah: '',", "kantongJumlah: jenis ? '1' : '' }], upah: '',"),
    ('kantong kembali tidak ditulis', AD, "  h.kembali.forEach((K) => { let id = w.idUnik();", "  [].forEach((K) => { let id = w.idUnik();"),
    ('kantong kembali tidak dikurangkan dari modal hasil', AD, "const nilaiBahanBersih = nilaiBahan - nilaiKembali;", "const nilaiBahanBersih = nilaiBahan;"),
    ('kantong kembali dinilai modal kemasan, bukan modal kantong (rata-rata bergeser)', AD, "const penuh = unit * M.hpp;", "const penuh = unit * (M.hpp + 1);"),
    ('kantong kembali bertipe beli (terbaca uang keluar)', AD, "dokumen.push({ koleksi: K.koleksi, data: Object.assign({ id, tipe: KEMBALI_TIPE, jenis: K.jenis,", "dokumen.push({ koleksi: K.koleksi, data: Object.assign({ id, tipe: 'beli', jenis: K.jenis,"),   # owner 15 Des: Object.assign (karung bekas)
    ('kantong kembali tanpa batchProduksi (hapus adukan tidak mencabutnya)', AD, "tanggal: draf.tanggal, jam: w.jam, batchProduksi: batchId,\n", "tanggal: draf.tanggal, jam: w.jam,\n"),
    ('hapus adukan tidak mencabut kantong kembali', AD, "hapusKembali.forEach((x) => hapus.push(x));", ""),
    ('½ karung mengembalikan kantong lama (karung tidak dikosongkan)', AD, "const kt = st && !masalah && !draf.kantongTidakKembali ? kantongTerakhir(", "const kt = st && !masalah ? kantongTerakhir("),
    ('hapus adukan tidak ditahan walau kantong yang kembali sudah terpakai lagi (buku kantong minus)', AD, ".filter((x) => x.ubah < 0 && x.sisa + x.ubah < 0)", ".filter((x) => false)"),
    ('penahan hapus tidak menghitung pemakaian kantong adukan itu sendiri', AD, "if (kembali.length) ambilBahanKemasan().concat(ambilBahanLiteran()).forEach((d) => { if (d.tipe === 'pakai'", "if (false) ambilBahanKemasan().concat(ambilBahanLiteran()).forEach((d) => { if (d.tipe === 'pakai'"),
    ('bungkus paper bag / karung bekas / jenis tak dikenal ikut kembali', AD, "if (JENIS_BAHAN_KEMASAN.indexOf(jenis) < 0 && !kantongLama(jenis)) return { ada: false, sebab:", "if (false) return { ada: false, sebab:"),
    ('kantong kembali id bisa sama dengan pemakaian kantong', AD, "while (idPakai[String(id)]) id = w.idUnik();", ""),
    ('kantong gabungan lama tidak dipetakan per merek', AD, "  const jenis = kantongPerMerek(akhir.kantongJenis, nama);\n", "  const jenis = akhir.kantongJenis;\n"),
    ('beli jadi dianggap berkantong toko', AD, "if (!akhir.kantongJenis || !(Number(akhir.kantongJumlah) > 0)) return", "if (akhir.beliJadi ? false : !akhir.kantongJenis || !(Number(akhir.kantongJumlah) > 0)) return"),
    ('unit dibongkar pecahan boleh', AD, ": Math.round(unit) !== unit ? 'unit yang dibongkar bilangan bulat (1, 2, 3, …)'", ": false ? ''"),
    ('kantong kembali ditulis walau modal per lembarnya Rp0 (rata-rata kantong turun selamanya)', AD, "if (!(M.hpp > 0)) kembaliSebab =", "if (false) kembaliSebab ="),
    ('kantong kembali ditulis walau modal kemasan lebih kecil dari harga kantongnya', AD, "else if (penuh > Math.max(0, Math.round(nilai))) kembaliSebab =", "else if (false) kembaliSebab ="),
    ('kantong tak kembali karena data janggal tanpa tanda awas', AD, "if (kt && kt.ada) { const M = adModalKantong(kt.jenis, stokB); const penuh = unit * M.hpp; kembaliAwas = true;", "if (kt && kt.ada) { const M = adModalKantong(kt.jenis, stokB); const penuh = unit * M.hpp;"),
    ('tablet: batas 100 unit per baris dicabut', AD, "if (bukanOwnerAd) { const lewat = h.kembali.find((K) => K.jumlah > KEMBALI_MAKS_STAF);", "if (false) { const lewat = h.kembali.find((K) => K.jumlah > KEMBALI_MAKS_STAF);"),
    ('tablet: batas dokumen sekali kirim tidak menghitung kantong kembali', AD, "if (Number(draf.batasDok) > 0 && dokumen.length > Number(draf.batasDok))", "if (Number(draf.batasDok) > 0 && dokumen.filter((d) => d.data.tipe !== KEMBALI_TIPE).length > Number(draf.batasDok))"),
    ('penjaga kiriman: kantong kembali staf ditolak (tetap pakai saja)', AK, "&& d.tipe === KEMBALI_TIPE_STAF) { if (!kembaliSah(d)) return {", "&& d.tipe === KEMBALI_TIPE_STAF) { if (true) return {"),
    ('penjaga kiriman: kantong kembali staf di buku literan diterima', AK, "if (x.koleksi === 'stokBahanKemasan' && d.tipe === KEMBALI_TIPE_STAF) {", "if ((x.koleksi === 'stokBahanLiteran' || x.koleksi === 'stokBahanKemasan') && d.tipe === KEMBALI_TIPE_STAF) {"),
    ('penjaga kiriman: jenis kantong kembali bebas (karung bekas / teks lolos)', AK, "if (typeof d.jenis !== 'string' || !KEMBALI_JENIS_RX.test(d.jenis)) return false;", "if (typeof d.jenis !== 'string' || !d.jenis.length) return false;"),
    ('penjaga kiriman: jumlah tidak dibatasi', AK, "d.jumlah >= 1 && d.jumlah <= KEMBALI_MAKS_JUMLAH)) return false;", "d.jumlah >= 1)) return false;"),
    ('penjaga kiriman: hargaTotal minus lolos', AK, "return typeof d.hargaTotal === 'number' && isFinite(d.hargaTotal) && d.hargaTotal >= 0;", "return typeof d.hargaTotal === 'number';"),
    ('Jual: tombol belah tidak digambar di kartu kemasan', JS, "const B = g.daftar.map((c) => belahChip(c, g.daftar)).filter(Boolean); if (!B.length) return '';", "const B = []; if (!B.length) return '';"),
    ('Jual: tombol belah di lembar barang habis hilang', JS, "${(() => { const b = belahChip(c, rak.kemasan); if (!b) return '';", "${(() => { const b = null; if (!b) return '';"),
    ('Jual: ketukan belah tidak membawa kemasannya ke Stok', JS, "opsi.bukaStok('adukan', undefined, { belah: { kecil, besar } });", "opsi.bukaStok('adukan', undefined, null);"),
    ('Stok: buka adukan mengabaikan belah', SJ, "if (isi && isi.belah) AKSI.aBelah({ kecil: isi.belah.kecil, besar: isi.belah.besar });", ""),
    ('Stok: belah langsung menyimpan (menulis sebelum SIMPAN)', SJ, "      simpanLokal(KUNCI_DRAF_ADUKAN, r.draf); set(Object.assign(dasar, { adukan: r.draf,", "      tulis(A.susunSimpanAdukan(r.draf, waktu(), {})); simpanLokal(KUNCI_DRAF_ADUKAN, r.draf); set(Object.assign(dasar, { adukan: r.draf,"),
    ('Stok: kartu Kemasan habis hilang', SJ, "const KH = A.kemasanHabisBelah(); if (!KH.length) return '';", "const KH = []; if (!KH.length) return '';"),
    ('Stok: kabar rules v30 hilang', SJ, "(/permission/i.test(x.pesan || '') && r.kabarIzin ? r.kabarIzin : x.pesan)", "x.pesan"),
    ('Stok: kabar rules v30 untuk SEMUA penolakan izin', SJ, "(/permission/i.test(x.pesan || '') && r.kabarIzin ? r.kabarIzin : x.pesan)", "(/permission/i.test(x.pesan || '') ? KABAR_PERMISI_V30 : x.pesan)"),
    ('Stok: kabar rules v30 juga untuk OWNER (tinjauan 10 Des)', SJ, "if (bukanOwner(opsi.akun ? opsi.akun() : null) && (r.dokumen || []).some((x) => /^stokBahan/", "if ((r.dokumen || []).some((x) => /^stokBahan/"),
    ('Stok: draf adukan yang belum disimpan DITIMPA tombol belah (tanpa ketukan kedua)', SJ, "if (lama && A.adukanBerisi(lama) && !A.drafSama(lama, r.draf)) return set(", "if (false) return set("),
    ('Stok: draf belah yang sudah diubah dianggap sama (hanya belah.kecil dibanding)', AD, "return isi(a || {}) === isi(b || {}); }", "return !!(a && b && a.belah && b.belah && a.belah.kecil === b.belah.kecil); }"),
    ('Stok: "Pakai draf belah" tidak memasang draf belah', SJ, "simpanLokal(KUNCI_DRAF_ADUKAN, t.draf); set({ adukan: t.draf, belahTunda: null,", "set({ belahTunda: null,"),
    ('Stok: pita draf belah menunggu tidak digambar', SJ, "${s.belahTunda ? h`<div class=\"pita-info awas\" data-k=\"ad-belah-tunda\">", "${false ? h`<div class=\"pita-info awas\" data-k=\"ad-belah-tunda\">"),
    ('Stok: kantong tak kembali karena data janggal tanpa tanda awas di layar', SJ, "<div class=\"ket ${b.kembaliAwas ? 'awas-teks' : ''}\" data-k=\"ak-kantong-${i}\">", "<div class=\"ket\" data-k=\"ak-kantong-${i}\">"),
    ('Stok: rincian adukan menyebut seluruh bahan sebagai "kemasan dibongkar"', SJ, "' (' + RPb(buka.biaya.bahanKotor) + ' dikurangi ' + A.kataKembali(buka.kembali) + ' '", "' (kemasan dibongkar ' + RPb(buka.biaya.bahanKotor) + ' dikurangi ' + A.kataKembali(buka.kembali) + ' '"),
    ('Stok: baris kemasan dibongkar diam soal kantong lama', SJ, "${b.kembali ? 'Kantong lamanya kembali ke buku: '", "${b.kembali ? 'Kantong: '"),
]
RUSAK_RULES = [
    ('rules v30 dicabut (kembali dari staf ditolak)', "|| (stafKembali(['ben', 'karyawan']) && tglStaf('tanggal'));   // bukan beli\n      allow update: if owner() && tglUbah('tanggal');\n      allow delete: if (owner() && (tglLama('tanggal') || pintuHapus('stokBahanKemasan'", ";   // bukan beli\n      allow update: if owner() && tglUbah('tanggal');\n      allow delete: if (owner() && (tglLama('tanggal') || pintuHapus('stokBahanKemasan'"),
    ('rules v30: stafKembali mewajibkan kolom yang tidak ditulis penyusun', "return stafBuat(peranBoleh) && d.get('tipe', '') == 'kembali' && d.get('jenis', 0) is string && d.jenis.matches('[0-9]{1,3}kg_", "return stafBuat(peranBoleh) && d.get('nomorSeri', '') != '' && d.get('tipe', '') == 'kembali' && d.get('jenis', 0) is string && d.jenis.matches('[0-9]{1,3}kg_"),   # owner 15 Des: stafKembaliKB mirip — jangkar ke pola kemasan
    ('rules v30: karyawan dicabut', "|| (stafKembali(['ben', 'karyawan']) && tglStaf('tanggal'));   // bukan beli\n      allow update: if owner() && tglUbah('tanggal');\n      allow delete: if (owner() && (tglLama('tanggal') || pintuHapus('stokBahanKemasan'", "|| (stafKembali(['ben']) && tglStaf('tanggal'));   // bukan beli\n      allow update: if owner() && tglUbah('tanggal');\n      allow delete: if (owner() && (tglLama('tanggal') || pintuHapus('stokBahanKemasan'"),
]
RUSAK_RULES.append(('rules v30: pola jenis kantong kemasan dicabut (karung bekas lolos di buku kemasan)', "d.jenis.matches('[0-9]{1,3}kg_[a-z0-9_]{1,30}')", "d.jenis.size() > 0"))
# owner 15 Des 2026 (v30-2): buku literan kini membawa stafKembaliKB — kontrolnya menambah stafKembali (kantong KEMASAN) di buku literan
RUSAK_RULES.append(('rules v30: buku literan ikut dibuka untuk kantong KEMASAN staf', "pintuTulis('stokBahanLiteran', id, bulanDok(request.resource.data, 'tanggal'))) || (stafBuatTipe(['ben', 'karyawan'], 'pakai') && tglStaf('tanggal')) || (stafKembaliKB(",
                    "pintuTulis('stokBahanLiteran', id, bulanDok(request.resource.data, 'tanggal'))) || (stafBuatTipe(['ben', 'karyawan'], 'pakai') && tglStaf('tanggal')) || (stafKembali(['ben', 'karyawan']) && tglStaf('tanggal')) || (stafKembaliKB("))
RUSAK_PEMBACA = [('pembaca baru buku kantong tanpa tinjauan', 'tambah'), ('daftar pembaca basi', 'hapus')]


def utama(ganti=None, rules_ganti=None):
    try: l, g, staf = jalan(ganti)
    except ValueError as e: return 0, [str(e)]
    rules = open(os.path.join(AKAR, RULES), encoding='utf-8').read(); v29 = open(os.path.join(AKAR, 'firestore.rules.v29'), encoding='utf-8').read()
    for a, b in (rules_ganti or []):
        if rules.count(a) != 1: return l, g + ['KONTROL BASI rules: ' + a[:60]]
        rules = rules.replace(a, b, 1)
    lr, gr = periksa_rules_tablet(staf, rules, v29); l += lr; g += gr
    gp = periksa_pembaca(); g += gp; l += 0 if gp else 1
    return l, g


if __name__ == '__main__':
    if '--kontrol' in sys.argv:
        kode = 0; asli = dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in (AD, AK, JS, SJ, 'baru/js/layar/stok-karantina-logika.js'))
        for nama, p, a, b in RUSAK:
            if asli[p].count(a) != 1: print('KONTROL BASI  %s (%d× di berkas)' % (nama, asli[p].count(a))); kode = 3; continue
            l, g = utama([(p, a, b)])
            if g and g[0].startswith('KONTROL BASI'): print('KONTROL BASI  ' + nama + ' — ' + g[0]); kode = 3; continue
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:130] if g else '-'))
            if not g: kode = 3
        for nama, a, b in RUSAK_RULES:
            l, g = utama(None, [(a, b)])
            g = [x for x in g if x.startswith('RULES') or x.startswith('KONTROL BASI')]
            if any(x.startswith('KONTROL BASI') for x in g): print('KONTROL BASI  ' + nama); kode = 3; continue
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:130] if g else '-'))
            if not g: kode = 3
        ada = sorted(os.path.relpath(p, AKAR) for p in glob.glob(os.path.join(AKAR, 'baru', 'js', '**', '*.js'), recursive=True) if RX_PEMBACA.search(open(p, encoding='utf-8').read()))
        for nama, cara in RUSAK_PEMBACA:
            d = ada + ['baru/js/layar/pembaca-baru-logika.js'] if cara == 'tambah' else [x for x in ada if x != 'baru/js/layar/jurnal-logika.js']
            g = periksa_pembaca(d)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:130] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = utama()
    g += asap()
    print('BELAH KEMASAN: %d lulus · %d gagal' % (l, len(g))); [print('   ✗ ' + x) for x in g]
    sys.exit(2 if g else 0)
