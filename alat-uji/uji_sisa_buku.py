#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_sisa_buku.py — butir 3c (owner 8 Des 2026): SISA BUKU karung (kurang dari satu karung) DITARUH di deretan karung terbuka di belakang wadah literan,
atau DITUANG langsung ke wadah literan — buku merek jadi 0, lalu bisa diarsipkan (baru/js/layar/sisa-buku-logika.js).
  · sbkSisa: sisa = buku > 0 dan < berat satu karung, SELURUHNYA di tumpukan gudang, tidak dipegang keranjang / nota parkir, bukan merek literan langsung
    (dijual per liter dari karungnya); selain itu ditolak dengan sebab.
  · sbkPintu / sbkSusun: wadah tujuan wajib aktif; taruh di belakang hanya ke slot KOSONG (dan sisa > 0,5 kg); tuang tidak boleh melewati batas menggunung.
  · Kiriman: [cocokkan?] + lahir buku karung belakang + pindah buku merek → karung belakang + catatan karung (kg = sisa, penuhKg = berat karung)
    ATAU [cocokkan?] + takar (sumber tanpa nama kolam) + pindah buku merek → buku wadah. Modal ikut (FIFO dibaca SESUDAH cocokkan), nilai stok & laba hanya
    bergeser sebesar selisih timbang yang dicatat lewat COCOKKAN yang sudah ada (alasan wajib di atas batas; akun bukan-owner tidak menulis cocokkan).
  · Ikutannya: karung sisa digambar sebagian (penuhKg), karung bekasnya seukuran karung; Riwayat & Papan Kapur menyebut "sisa buku"; arsip bisa sesudahnya.
  · Penjaga ketukan kedua Cocokkan (angka aneh, stok bertambah, baru saja dicocokkan) diteruskan ke layar; sisa yang TERTAHAN (dipegang nota / sebagian di
    karung terbuka) bertanda kurangSatu supaya layar menyebut sebabnya.
  · LAYAR wadah-panel.js DIJALANKAN di jsc (h`` murni string): blok sisa, isi ulang tiga ketukan (sisa = takaran pertama, 1 karung / ½ / kg tetap ada →
    pita TANDAI), tombol mati untuk akun tanpa hak, draf pintu lain tidak terbawa, penangan sb* (pilih → timbang → simpan, ketukan kedua disimpan di draf,
    kabar ditambat, akun bukan-owner diteruskan). PINTU Jual (panel habis: sisaPanelHabis) & PINTU Stok (slot kosong deretan: blokSisaSlot, pitaKabarSisa)
    juga fungsi wadah-panel.js yang dijalankan & dirusak di sini; jual.js & stok.js tinggal KABEL (impor + pemanggilan) — jangkar statis.
  · Pintu slot (cuma bisa taruh) tidak menawarkan sisa ≤ 0,5 kg sebagai chip (taruhnya pasti ditolak) — disebut dengan jalannya; batasnya = batas penyusun.
KOTAK PASIR (ANGKA & NAMA CONTOH), jam dikunci 20 Nov 2026 11:00 WIB.

    python3 alat-uji/uji_sisa_buku.py            → N lulus · 0 gagal
    python3 alat-uji/uji_sisa_buku.py --kontrol  → logika / layar yang dirusak wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_wadah_bernama  # noqa: E402
import uji_riwayat_barang  # noqa: E402

SBK = 'baru/js/layar/sisa-buku-logika.js'
# Lapisan layar panel wadah ikut DIJALANKAN di jsc (bukan cuma dicari teksnya): h`` di inti/dom.js murni string, jadi blokSisaBuku / panelIsiUlang /
# aksiPanelWadah bisa digambar & diketuk di kotak pasir — galat yang cuma muncul di layar (mis. `const tb` tertelan komentar, 8 Des) jatuh di sini.
LAYAR = ['baru/js/inti/dom.js', 'baru/js/layar/gambar.js', 'baru/js/layar/akses-layar.js', 'baru/js/layar/wadah-panel.js']
_M = uji_riwayat_barang.MODUL + [SBK] + LAYAR
MODUL = [m for i, m in enumerate(_M) if m not in _M[:i]]
JAM_TETAP = "var __KINI = new Date('2026-11-20T11:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"
# impor ruang nama (`import * as L / WB / SBK`) dicabut bundel → L.x / WB.x / SBK.x dibaca dari lingkup global bundel (eval tak langsung juga melihat const)
RUANG_NAMA = "var __ns = new Proxy({}, { get: function (t, k) { return (0, eval)(String(k)); } }); var L = __ns, WB = __ns, SBK = __ns;\n"
brs = uji_wadah_bernama.brs


def jual(i, tgl, merk, kg, harga):
    return {'id': i, 'tanggal': tgl, 'jam': '09:00', 'caraBayar': 'Tunai', 'jenis': 'repacking', 'merkSumber': merk, 'namaProduk': merk, 'totalKg': kg, 'hargaTotal': round(kg * harga), 'hppTotalSaatJual': 0}


KOTAK = {
  # saklar modal FIFO menyala sejak 1 Nov (cara toko sekarang)
  'aturanToko': [{'id': 'catatStok', 'modalFifoMulai': '2026-11-01'}],
  # Melati 2 karung beda harga (FIFO), Kenanga 4, Mawar 2, Anggrek 1 karung 25 kg (merek 25 kg saja), Dahlia 1, Teratai 1 karung 50 + 1 karung 5 kg (dua lapisan),
  # Kemuning 1 (ketan contoh: dijual literan LANGSUNG dari karungnya — sisanya bukan sisa yang tertinggal)
  'batchMasuk': [{'id': 'b1', 'tanggal': '2026-11-02', 'jam': '08:00', 'pemasok': 'PEMASOK CONTOH', 'caraBayar': 'tunai', 'biayaBongkar': 0,
                  'merkList': [brs(1, 'Melati', 1, 12000), brs(2, 'Kenanga', 4, 11000), brs(3, 'Mawar', 2, 13000), brs(4, 'Anggrek', 1, 15000, 25), brs(5, 'Dahlia', 1, 12500), brs(6, 'Teratai', 1, 12000), brs(7, 'Kemuning', 1, 16000)]},
                 {'id': 'b2', 'tanggal': '2026-11-05', 'jam': '08:00', 'pemasok': 'PEMASOK CONTOH', 'caraBayar': 'tunai', 'biayaBongkar': 0,
                  'merkList': [brs(1, 'Melati', 1, 12600), brs(2, 'Teratai', 1, 13000, 5)]}],
  # sisa sesudah jual repack: Melati 7,4 · Anggrek 11,2 · Dahlia 21,7 · Teratai 8 (3 kg @12.000 + 5 kg @13.000) · Mawar 50 (satu karung utuh) · Kemuning 12,5
  'penjualan': [jual(5001, '2026-11-10', 'Melati', 92.6, 14000), jual(5002, '2026-11-10', 'Anggrek', 13.8, 17000), jual(5003, '2026-11-10', 'Dahlia', 28.3, 14000),
                jual(5004, '2026-11-10', 'Mawar', 50, 15000), jual(5005, '2026-11-10', 'Teratai', 47, 14000), jual(5006, '2026-11-10', 'Kemuning', 37.5, 19000)],
  # rak karung bekas dinilai Rp1.500/lembar di buku (beli contoh) — karung bekas yang lahir ikut laba
  'stokBahanLiteran': [{'id': 'kb0', 'tipe': 'beli', 'jenis': 'karungbekas', 'jumlah': 10, 'hargaTotal': 15000, 'tanggal': '2026-11-02'}],
  'katalogHargaKarung': [{'id': m, 'merk': m, 'hargaPerKg': 14000} for m in ['Melati', 'Kenanga', 'Mawar', 'Anggrek', 'Dahlia', 'Teratai']],
  # empat wadah: A/B/C diaktifkan di skenario (A isi 30 Kenanga, B kosong, C isi 55 Kenanga), D tetap belum aktif
  'wadahLiteran': [{'id': 100, 'tanggal': '2026-11-01', 'jam': '07:00', 'tipe': 'atur', 'penuhKg': 50, 'puncakKg': 60, 'isiUlangKg': 10, 'takarKg': 1.8, 'sisihKg': 10,
                    'daftar': ['Kelas A', 'Kelas B', 'Kelas C', 'Kelas D'], 'literanLangsung': ['Kemuning']},
                   {'id': 101, 'tanggal': '2026-11-15', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'Kelas A', 'isiKg': 30, 'komposisi': {'Kenanga': 30}},
                   {'id': 102, 'tanggal': '2026-11-15', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'Kelas B', 'isiKg': 0},
                   {'id': 103, 'tanggal': '2026-11-15', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'Kelas C', 'isiKg': 55, 'komposisi': {'Kenanga': 55}},
                   {'id': 104, 'tanggal': '2026-11-15', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'Kelas D', 'isiKg': 0},
                   # Dahlia: 10 kg masih di karung terbuka lama (bahan campuran) → tumpukan 11,7 ≠ buku 21,7 · Anggrek: kolam lepas lama 0 kg (belum ditutup)
                   {'id': 105, 'tanggal': '2026-11-15', 'jam': '08:30', 'tipe': 'karungIsi', 'merk': 'Dahlia', 'isiKg': 10, 'lepas': True},
                   {'id': 106, 'tanggal': '2026-11-15', 'jam': '08:30', 'tipe': 'karungIsi', 'merk': 'Anggrek', 'isiKg': 0, 'lepas': True}],
}

SKENARIO = r"""
var J = JSON.stringify; var B2 = function (n) { return Math.round(n * 100) / 100; };
var gagal = [], lulus = 0;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 900) : '')); }
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
var nId = 9000; var W = { tanggal: '2026-11-20', jam: '10:00', kini: '2026-11-20T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var uS0 = function () { var s = keadaanAwal(); s.sekarang = new Date(Date.now()); return s; };
var uBuku = function (m) { return B2((hitungStokKarungPerMerk()[m] || { sisaKg: 0 }).sisaKg); };
var uNilai = function () { var st = hitungStokKarungPerMerk(); var v = 0; Object.keys(st).forEach(function (m) { v += st[m].sisaKg * st[m].hppTerakhirPerKg; }); return Math.round(v); };
var uLaba = function () { return hitungLabaBersihRentang('2026-11-01', '2026-11-30').labaBersih; };
var uDok = function (R, k) { return (R.dokumen || []).filter(function (d) { return d.koleksi === k; }).map(function (d) { return d.data; }); };
var uKB = function (Wn, M) { return wbKunciKB(Wn, M); };
var uTerap = function (R) { terapkanKeCache((R && R.dokumen) || []); };
var uKapur = function () { return susunKapur(new Date(Date.now())).baris.map(function (x) { return x.isi; }); };
var uRiwayat = function () { return rbDaftar('2026-11-20', ''); };
// satu ketukan = satu kiriman: tiap langkah di menit sendiri, nomor jauh (Riwayat mengelompokkan menit sama & nomor berselisih < 3 detik)
var uJam = function (jam) { W.jam = jam; nId += 100000; };

// ---- 0 · siapkan: aktifkan Kelas A, B, C (D tetap belum aktif), buka satu karung Kenanga di belakang Kelas A
['Kelas A', 'Kelas B', 'Kelas C'].forEach(function (Wn, i) { uJam('08:0' + i); var r = wbSusunAktifkan(Wn, W); if (r.tolak) gagal.push('aktivasi ' + Wn + ': ' + r.tolak); uTerap(r); });
uJam('08:30'); var rBuka = susunBukaKarung('Kenanga', W, 'Kelas A'); if (rBuka.tolak) gagal.push('buka Kenanga: ' + rBuka.tolak); uTerap(rBuka);
ok('keadaan awal: buku Melati 7,4 · Anggrek 11,2 (karung 25 kg) · Dahlia 21,7 · Mawar 50 · Teratai 8 · Kenanga 65 (200 − 30 − 55 di wadah − 50 di belakang Kelas A); A/B/C aktif, D belum; slot Kelas A = karung Kenanga, B & C kosong',
  J(['Melati', 'Anggrek', 'Dahlia', 'Mawar', 'Teratai', 'Kenanga'].map(uBuku)) === J([7.4, 11.2, 21.7, 50, 8, 65]) && beratKarungBuka('Anggrek') === 25 && wbAktif('Kelas A') && wbAktif('Kelas B') && wbAktif('Kelas C') && !wbAktif('Kelas D')
  && karungUntukWadah('Kelas A').dariCatatan && wbMerkAsal(karungUntukWadah('Kelas A').merk) === 'Kenanga' && !karungUntukWadah('Kelas B').dariCatatan && !karungUntukWadah('Kelas C').dariCatatan,
  J([['Melati', 'Anggrek', 'Dahlia', 'Mawar', 'Teratai', 'Kenanga'].map(uBuku), ['Kelas A', 'Kelas B', 'Kelas C', 'Kelas D'].map(function (x) { return [wbAktif(x), karungUntukWadah(x)]; })]));

// ---- 1 · sisa buku: syarat & sebab penolakan
var sMel = sbkSisa('Melati', uS0()), sAng = sbkSisa('Anggrek', uS0());
ok('sbkSisa Melati: ada, buku 7,4, berat karung 50, teks "sisa 7,4 kg"; Anggrek: ada, 11,2, berat karung 25 (merek 25 kg saja)',
  sMel.ada && sMel.bukuKg === 7.4 && sMel.beratKarung === 50 && sMel.teks === 'sisa 7,4 kg' && sAng.ada && sAng.bukuKg === 11.2 && sAng.beratKarung === 25, J([sMel, sAng]));
var sMaw = sbkSisa('Mawar'), sKen = sbkSisa('Kenanga'), sDah = sbkSisa('Dahlia'), sWdh = sbkSisa('Wadah Kelas A'), sNon = sbkSisa('Tidak Ada');
ok('bukan sisa → ditolak dengan sebabnya: Mawar 50 (satu karung utuh), Kenanga 65, Dahlia (10 kg masih di karung terbuka: tumpukan 11,7 ≠ buku 21,7), buku khusus wadah, nama tak dikenal',
  !sMaw.ada && /masih ada karung utuh \(50 kg\)/.test(sMaw.alasan) && !sKen.ada && /karung utuh/.test(sKen.alasan) && !sDah.ada && /tumpukan gudang 11,7 kg/.test(sDah.alasan) && /karung terbuka \/ wadah/.test(sDah.alasan)
  && !sWdh.ada && /buku khusus/.test(sWdh.alasan) && !sNon.ada && /tidak ada di buku gudang/.test(sNon.alasan), J([sMaw, sKen, sDah, sWdh, sNon]));
var sPegang = uS0(); sPegang.keranjang = [{ trx: { jenis: 'repacking', merkSumber: 'Melati', totalKg: 2 } }];
var sParkir = uS0(); sParkir.antrean = [{ beku: { items: [{ trx: { jenis: 'repacking', merkSumber: 'Melati', totalKg: 1.5 } }] } }];
ok('keranjang aktif / nota parkir memegang Melati → bukan sisa (kgDipegangMerk: 2 kg keranjang, 1,5 kg parkir), kalimat menyuruh mencatat / mengeluarkan notanya dulu',
  kgDipegangMerk('Melati', sPegang) === 2 && kgDipegangMerk('Melati', sParkir) === 1.5 && kgDipegangMerk('Melati', uS0()) === 0 && !sbkSisa('Melati', sPegang).ada && /memegang 2 kg Melati/.test(sbkSisa('Melati', sPegang).alasan) && !sbkSisa('Melati', sParkir).ada,
  J([kgDipegangMerk('Melati', sPegang), kgDipegangMerk('Melati', sParkir), sbkSisa('Melati', sPegang)]));
ok('sbkCalon: merek bersisa < 1 karung yang SELURUHNYA di tumpukan, urut nama → Anggrek, Melati, Teratai (Dahlia, Mawar, Kenanga tidak)',
  J(sbkCalon(uS0()).map(function (x) { return x.merk + ' ' + x.bukuKg; })) === J(['Anggrek 11.2', 'Melati 7.4', 'Teratai 8']), J(sbkCalon(uS0())));
var sKem = sbkSisa('Kemuning', uS0());
ok('merek literan LANGSUNG (Kemuning 12,5 kg, dijual per liter dari karungnya) bukan sisa: tidak ditawarkan (sbkCalon), sebabnya disebut (lepas tanda di Harga › Literan kalau mau dipindah)',
  !sKem.ada && sKem.kurangSatu && sKem.bukuKg === 12.5 && /dijual literan LANGSUNG dari karungnya/.test(sKem.alasan) && /Harga › Literan/.test(sKem.alasan) && !sbkCalon(uS0()).some(function (x) { return x.merk === 'Kemuning'; }) && !!tumpukanGudang('Kemuning').kg, J(sKem));
ok('kurangSatu (layar menyebut sebab sisa yang TERTAHAN, tidak diam): Melati & Anggrek ya (bisa dipindah); Dahlia (sebagian di karung terbuka) & Melati yang dipegang keranjang ya tapi tidak bisa; Mawar / Kenanga (karung utuh), buku khusus, nama tak dikenal tidak',
  sMel.kurangSatu && sAng.kurangSatu && sDah.kurangSatu && !sDah.ada && sbkSisa('Melati', sPegang).kurangSatu && !sbkSisa('Melati', sPegang).ada
  && !sMaw.kurangSatu && !sKen.kurangSatu && !sWdh.kurangSatu && !sNon.kurangSatu, J([sMel, sDah, sMaw, sKen, sWdh, sNon].map(function (x) { return [x.merk, x.kurangSatu]; })));

// ---- 2 · pilihan wadah
var P = sbkPintu(7.4, uS0()); var pA = P.find(function (x) { return x.W === 'Kelas A'; }), pB = P.find(function (x) { return x.W === 'Kelas B'; }), pC = P.find(function (x) { return x.W === 'Kelas C'; });
ok('sbkPintu 7,4 kg: hanya wadah AKTIF (A, B, C — D tidak); A: slot berisi karung Kenanga → taruh DITOLAK, tuang boleh (30 + 7,4 ≤ 60); B: slot kosong → taruh & tuang boleh; C: taruh boleh, tuang DITOLAK (55 + 7,4 > 60)',
  J(P.map(function (x) { return x.no + ' ' + x.W; })) === J(['W1 Kelas A', 'W2 Kelas B', 'W3 Kelas C']) && !pA.slotKosong && pA.karungSlot === 'Kenanga' && !pA.bolehTaruh && /masih berdiri karung Kenanga ±50 kg/.test(pA.alasanTaruh) && pA.bolehTuang && pA.isiKg === 30
  && pB.slotKosong && pB.bolehTaruh && pB.bolehTuang && pB.isiKg === 0 && pC.bolehTaruh && !pC.bolehTuang && /jadi ±62,4 kg — melebihi 60 kg yang muat \(masih muat ±5 kg\)/.test(pC.alasanTuang), J(P));
var pKecil = sbkPintu(0.4, uS0()).find(function (x) { return x.W === 'Kelas C'; });
ok('sisa ≤ 0,5 kg tidak ditaruh di deretan (dianggap karung habis) — disuruh tuang langsung', !pKecil.bolehTaruh && /dianggap karung habis di deretan\. Tuang saja/.test(pKecil.alasanTaruh) && pKecil.bolehTuang, J(pKecil));
ok('wadah belum aktif / bukan wadah / slot berisi / cara tak dikenal → sbkSusun DITOLAK tanpa dokumen',
  /belum punya buku sendiri/.test(sbkSusun('Melati', 'Kelas D', 'tuang', '', '', W, uS0()).tolak || '') && /Pilih dulu wadahnya/.test(sbkSusun('Melati', 'Kelas Z', 'tuang', '', '', W, uS0()).tolak || '')
  && /masih berdiri karung Kenanga/.test(sbkSusun('Melati', 'Kelas A', 'belakang', '', '', W, uS0()).tolak || '') && /Pilih dulu: taruh/.test(sbkSusun('Melati', 'Kelas B', 'lain', '', '', W, uS0()).tolak || '')
  && !sbkSusun('Melati', 'Kelas A', 'belakang', '', '', W, uS0()).dokumen);
var y1 = sbkSusun('Melati', 'Kelas B', 'belakang', '30', 'karung ternyata belum terhitung', W, uS0()), y2 = sbkSusun('Melati', 'Kelas B', 'belakang', '30', 'karung ternyata belum terhitung', W, uS0(), { yakin: { aneh: true } }),
  y3 = sbkSusun('Melati', 'Kelas B', 'belakang', '30', 'karung ternyata belum terhitung', W, uS0(), { yakin: { aneh: true, susutPositif: true } });
ok('penjaga ketukan kedua Cocokkan ikut diteruskan (layar menyimpan tandanya): timbang 30 dari buku 7,4 → "angka aneh" (perluYakin aneh) → "stok bertambah tanpa pembelian" (perluYakin susutPositif) → ketukan ketiga tersusun dengan cocokkan +22,6',
  y1.perluYakin === 'aneh' && /Angka aneh di Melati/.test(y1.tolak || '') && !y1.dokumen && y2.perluYakin === 'susutPositif' && /Stok bertambah/.test(y2.tolak || '') && !y2.dokumen
  && !y3.tolak && uDok(y3, 'penyesuaianStok').length === 1 && uDok(y3, 'penyesuaianStok')[0].selisihKg === 22.6 && uDok(y3, 'penyesuaianStok')[0].alasan === 'karung ternyata belum terhitung' && J(uDok(y3, 'produksiKemasan')[0].sumberList) === J([{ merk: 'Melati', kg: 30 }]),
  J([y1.tolak, y1.perluYakin, y2.tolak, y2.perluYakin, y3.tolak, uDok(y3, 'penyesuaianStok')]));

// ---- 2b · LAYAR panel wadah DIJALANKAN (wadah-panel.js): blok sisa di tiga pintu, isi ulang tiga ketukan, penangan ketukan — tanpa menulis apa pun
var uG = function (f) { try { var x = f(); return x && x.__mentah ? x.html : String(x); } catch (e) { return 'GALAT ' + e; } };
var uAda = function (html, t) { return html.indexOf(t) >= 0; }; var uN = function (html, t) { return html.split(t).length - 1; };
var sL = uS0(), SL = sbkSisa('Melati', sL);
var g0 = uG(function () { return blokSisaBuku(SL, sL, { keranjang: sL, akun: null }); });
ok('layar · pintu panel habis Jual (tanpa wadah ditetapkan): judul sisa 7,4 kg (karung 50 kg), tiga tombol wadah AKTIF (W1–W3, Kelas D tidak), tombol simpan belum ada',
  uAda(g0, 'Sisa buku Melati · 7,4 kg — kurang dari satu karung (50 kg)') && uN(g0, 'data-aksi="sbWadah"') === 3 && !uAda(g0, 'Kelas D') && uAda(g0, 'W2 · Kelas B') && uAda(g0, 'slot karung kosong') && uAda(g0, 'karung Kenanga · isi ±30 kg') && !uAda(g0, 'sbSimpan'), g0);
sL.sisaB = { merk: 'Melati', wadah: 'Kelas A', cara: 'belakang', kg: '', alasan: '', yakin: {} };
var g1 = uG(function () { return blokSisaBuku(SL, sL, { keranjang: sL, akun: null }); });
ok('layar · Kelas A dipilih: "taruh di belakang W1" putus (slot berisi Kenanga), "tuang ke wadah W1" boleh; memilih taruh → kalimat tolak, tanpa tombol simpan',
  uAda(g1, 'putus" data-aksi="sbCara" data-merk="Melati" data-w="Kelas A" data-cara="belakang"') && uAda(g1, 'class="kaca-btn  " data-aksi="sbCara" data-merk="Melati" data-w="Kelas A" data-cara="tuang">tuang ke wadah W1<') && uAda(g1, 'data-k="sb-tolak-Melati||"') && uAda(g1, 'masih berdiri karung Kenanga') && !uAda(g1, 'sbSimpan'), g1);
sL.sisaB = { merk: 'Melati', wadah: 'Kelas B', cara: 'belakang', kg: '', alasan: '', yakin: {} };
var g2 = uG(function () { return blokSisaBuku(SL, sL, { keranjang: sL, akun: null }); }), g2s = uG(function () { return blokSisaBuku(SL, sL, { keranjang: sL, akun: { jenis: 'staf', peran: 'karyawan', uid: 'u-contoh' } }); });
ok('layar · Kelas B + taruh: pratinjau (buku 7,4 → 0, lalu bisa diarsipkan), isian timbang, tanpa isian alasan, tombol TARUH SISA 7,4 kg DI BELAKANG Kelas B (owner); akun yang tak boleh isi ulang → tombol MATI berkalimat',
  uAda(g2, '→ jadi karung terbuka Melati ±7,4 kg di belakang wadah Kelas B (W2, slot kosong)') && uAda(g2, 'buku Melati 7,4 kg → 0 kg, lalu bisa diarsipkan') && uAda(g2, 'data-ketik="sbKg"') && !uAda(g2, 'data-ketik="sbAlasan"')
  && uAda(g2, 'data-aksi="sbSimpan" data-merk="Melati" data-w="Kelas B" data-cara="belakang">TARUH SISA 7,4 kg DI BELAKANG Kelas B<') && uAda(g2s, 'data-aksi="tombolMati" data-kal="') && !uAda(g2s, 'data-aksi="sbSimpan"'), [g2, g2s]);
sL.sisaB.kg = '7';
var g3 = uG(function () { return blokSisaBuku(SL, sL, { keranjang: sL, akun: null }); });
ok('layar · ditimbang 7: selisih disebut (−0,4 dicatat sebagai cocokkan), isian alasan muncul, tombol menyebut 7 kg', uAda(g3, 'selisih timbang −0,4 kg dicatat sebagai cocokkan') && uAda(g3, 'data-ketik="sbAlasan"') && uAda(g3, 'TARUH SISA 7 kg DI BELAKANG Kelas B'), g3);
// isi ulang tiga ketukan Kelas B: draf timbang 7 milik pintu "taruh di belakang" TIDAK terbawa ke pintu tuang
sL.isiW = Object.assign(drafIsi('Kelas B'), { buka: true, merkTiga: 'Melati' });
var g4 = uG(function () { return panelIsiUlang('Kelas B', sL, sL, { akun: null }); });
ok('layar · isi ulang tiga ketukan Kelas B: merek gudang Melati ditawarkan "sisa 7,4 kg · kurang dari 1 karung"; memilihnya → takaran PERTAMA (bawaan, menyala) "sisa 7,4 kg · semua" → blok sisa (tombol TUANG SISA 7,4 kg — timbang pintu lain tidak terbawa); 1 karung / ½ / kg TETAP ditawarkan, tanpa tombol ISI ULANG',
  uAda(g4, 'sisa 7,4 kg · kurang dari 1 karung') && uAda(g4, 'class="kaca-btn aktif" data-k="takaran-sisa-Kelas B" data-aksi="wdTakaranTiga" data-wadah="Kelas B" data-t="sisa">sisa 7,4 kg · semua<') && uAda(g4, 'data-k="sisa-tiga-Kelas B"') && uAda(g4, 'TUANG SISA 7,4 kg KE WADAH Kelas B')
  && uAda(g4, 'data-aksi="wdTakaranTiga" data-wadah="Kelas B" data-t="karung">1 karung (50 kg)<') && uAda(g4, 'data-t="setengah">½ karung (25 kg)<') && uAda(g4, 'data-t="kg">kg<') && !uAda(g4, 'data-aksi="wdIsiTiga"') && !uAda(g4, 'GALAT'), g4.slice(0, 4000));
// putaran 39 d tetap untuk merek bersisa: karung baru yang belum dicatat masuk → 1 karung → buku kurang → pita TANDAI UNTUK DICOCOKKAN (bukan cuma "tuang sisa")
sL.isiW.takaranTiga = 'karung';
var g4k = uG(function () { return panelIsiUlang('Kelas B', sL, sL, { akun: null }); });
ok('layar · merek bersisa, takaran 1 karung dipilih: blok sisa tidak tampil, pratinjau buka 1 karung dari tumpukan (7,4 → −42,6, KURANG — nanti ditanya), tombol ISI ULANG; pilihan sisa tetap ada (tidak menyala)',
  !uAda(g4k, 'TUANG SISA') && !uAda(g4k, 'data-k="sisa-tiga-') && uAda(g4k, '1 karung Melati dibuka dari tumpukan gudang (7,4 kg → -42,6 kg, KURANG — nanti ditanya)') && uAda(g4k, 'data-aksi="wdIsiTiga" data-wadah="Kelas B">ISI ULANG · 1 karung Melati — buka 1 karung dari tumpukan?<')
  && uAda(g4k, 'class="kaca-btn " data-k="takaran-sisa-Kelas B"') && uAda(g4k, 'class="kaca-btn aktif" data-aksi="wdTakaranTiga" data-wadah="Kelas B" data-t="karung"') && !uAda(g4k, 'GALAT'), g4k.slice(0, 4000));
var sK = uS0(), tulisK = []; sK.isiW = Object.assign(drafIsi('Kelas B'), { buka: true });
var HK = aksiPanelWadah({ set: function (o) { Object.assign(sK, o); }, st: function () { return sK; }, tulis: function (r) { tulisK.push(r); return Promise.resolve(!r.tolak); },
  keranjang: function () { return sK; }, waktu: function () { return W; }, sesudahCatat: null, bukaStok: null });
HK.wdMerkTiga({ wadah: 'Kelas B', merk: 'Melati' }); var tk0 = sK.isiW.takaranTiga; HK.wdTakaranTiga({ wadah: 'Kelas B', t: 'karung' });
HK.wdIsiTiga({ wadah: 'Kelas B' }, null); drainMicrotasks(); var tandai1 = !!sK.isiW.tandai;
var gT = uG(function () { return panelIsiUlang('Kelas B', sK, sK, { akun: null }); });
HK.wdIsiTiga({ wadah: 'Kelas B', tandai: '1' }, null); drainMicrotasks(); var yb = sK.isiW.yakinBuka, nT0 = tulisK.length;
HK.wdIsiTiga({ wadah: 'Kelas B', tandai: '1' }, null); drainMicrotasks();
ok('layar · penangan: Melati (bersisa) → 1 karung → ISI ULANG = buku kurang → pita "TANDAI UNTUK DICOCOKKAN" → TANDAI (karung baru dibuka? ketukan kedua) → TANDAI = tertulis buka 1 karung + takar 50 kg ditandai',
  tk0 === '' && tandai1 && uAda(gT, 'data-k="pita-tandai-Kelas B"') && uAda(gT, 'TANDAI UNTUK DICOCOKKAN') && /kurang 42,6 kg/.test(gT) && yb === true && nT0 === 0
  && tulisK.length === 1 && !tulisK[0].tolak && tulisK[0].tandai === true && tulisK[0].hitung.dibuka === 1 && tulisK[0].hitung.kg === 50, J([tk0, tandai1, yb, nT0, sK.isiW, tulisK.map(function (r) { return [r.tolak, r.tandai, r.hitung]; })]));
var sK2 = uS0(), tulisK2 = []; sK2.isiW = Object.assign(drafIsi('Kelas B'), { buka: true, merkTiga: 'Melati', takaranTiga: 'sisa' });
var HK2 = aksiPanelWadah({ set: function (o) { Object.assign(sK2, o); }, st: function () { return sK2; }, tulis: function (r) { tulisK2.push(r); return Promise.resolve(!r.tolak); },
  keranjang: function () { return sK2; }, waktu: function () { return W; }, sesudahCatat: null, bukaStok: null });
HK2.wdIsiTiga({ wadah: 'Kelas B' }, null); drainMicrotasks();
ok('layar · penangan ISI ULANG dengan takaran "sisa" di draf tidak menyusun isi ulang apa pun (sisa dituang lewat tombol TUANG SISA)', !tulisK2.length && /TUANG SISA/.test(sK2.kabar || ''), J([tulisK2.length, sK2.kabar]));
var sT = uS0(); sT.keranjang = [{ trx: { jenis: 'repacking', merkSumber: 'Melati', totalKg: 2 } }]; sT.isiW = Object.assign(drafIsi('Kelas B'), { buka: true, merkTiga: 'Melati' });
var g5 = uG(function () { return panelIsiUlang('Kelas B', sT, sT, { akun: null }); });
ok('layar · sisa Melati TERTAHAN (keranjang memegang 2 kg): sebabnya disebut di atas takaran, jalan takaran biasa tetap ada (tanpa pilihan sisa)', uAda(g5, 'data-k="sisa-tertahan-Kelas B"') && uAda(g5, 'memegang 2 kg Melati') && uAda(g5, 'data-aksi="wdTakaranTiga"') && !uAda(g5, 'data-t="sisa"') && !uAda(g5, 'sbSimpan'), g5.slice(0, 3000));
sT.isiW.takaranTiga = 'sisa';
var g5s = uG(function () { return panelIsiUlang('Kelas B', sT, sT, { akun: null }); });
ok('layar · draf takaran "sisa" yang basi (sisanya kini tertahan) = belum memilih: tanpa blok sisa dan tanpa tombol ISI ULANG "kurangi takarannya"', !uAda(g5s, 'sbSimpan') && !uAda(g5s, 'data-aksi="wdIsiTiga"') && !uAda(g5s, 'kurangi takarannya') && !uAda(g5s, 'GALAT'), g5s.slice(0, 3000));
// penangan: pilih wadah → cara → timbang → simpan (tulis tiruan: tidak menulis); ketukan kedua Cocokkan disimpan di draf
var sH = uS0(), tulisan = []; var HP = aksiPanelWadah({ set: function (o) { Object.assign(sH, o); }, st: function () { return sH; }, tulis: function (r) { tulisan.push(r); Object.assign(sH, r.tolak ? { kabar: r.tolak } : Object.assign({}, r.patch, { kabar: r.patch.kabar })); return Promise.resolve(!r.tolak); },
  keranjang: function () { return sH; }, waktu: function () { return W; }, sesudahCatat: null, bukaStok: null });
HP.sbWadah({ merk: 'Melati', w: 'Kelas B' }); HP.sbCara({ merk: 'Melati', w: 'Kelas B', cara: 'tuang' }); HP.sbKg('30', { dataset: { merk: 'Melati', w: 'Kelas B', cara: 'tuang' } }); HP.sbAlasan('karung belum terhitung', { dataset: { merk: 'Melati', w: 'Kelas B', cara: 'tuang' } });
var d1 = J(sH.sisaB); HP.sbSimpan({ merk: 'Melati', w: 'Kelas B', cara: 'tuang' }, null); var y1L = J(sH.sisaB.yakin), k1 = sH.kabarSB === sH.kabar && /Angka aneh/.test(sH.kabar) && sH.kabarW && sH.kabarW.wadah === 'Kelas B';
HP.sbSimpan({ merk: 'Melati', w: 'Kelas B', cara: 'tuang' }, null); var y2L = J(sH.sisaB.yakin);
HP.sbSimpan({ merk: 'Melati', w: 'Kelas B', cara: 'tuang' }, null); drainMicrotasks();
ok('layar · penangan: wadah → cara → timbang 30 → alasan tersimpan di draf; ketukan 1 & 2 ditolak penjaga Cocokkan (aneh, lalu stok bertambah) & tandanya disimpan, kabarnya ditambat (kabarSB + kabarW wadah); ketukan 3 menulis cocokkan + takar + pindah, draf dikosongkan',
  d1 === J({ merk: 'Melati', wadah: 'Kelas B', cara: 'tuang', kg: '30', alasan: 'karung belum terhitung', yakin: {} }) && k1 && y1L === J({ aneh: true }) && y2L === J({ aneh: true, susutPositif: true })
  && tulisan.length === 1 && J(tulisan[0].dokumen.map(function (x) { return x.koleksi; })) === J(['penyesuaianStok', 'wadahLiteran', 'produksiKemasan', 'stokBahanLiteran', 'stokBahanLiteran', 'stokBahanLiteran'])   /* owner 15 Des: + penyetel harga buku "Karung bekas Melati 50 kg" (baru) */ && sH.sisaB === null && sH.kabarSB === sH.kabar && /^Sisa Melati 30 kg dituang ke wadah Kelas B/.test(sH.kabar),
  J([d1, k1, y1L, y2L, tulisan.length, sH.sisaB, sH.kabar]));
var sH2 = uS0(), tulisan2 = []; sH2.batasDok = 40; sH2.sisaB = { merk: 'Melati', wadah: 'Kelas B', cara: 'tuang', kg: '30', alasan: 'contoh', yakin: {} };
var HP2 = aksiPanelWadah({ set: function (o) { Object.assign(sH2, o); }, st: function () { return sH2; }, tulis: function (r) { tulisan2.push(r); return Promise.resolve(!r.tolak); },
  keranjang: function () { return sH2; }, waktu: function () { return W; }, sesudahCatat: null, bukaStok: null });
HP2.sbSimpan({ merk: 'Melati', w: 'Kelas B', cara: 'tuang' }, null); drainMicrotasks();
ok('layar · penangan di perangkat akun bukan-owner (batasDok > 0): timbang beda ditolak "selisih timbang dicatat owner", tidak ada yang dikirim', !tulisan2.length && /selisih timbang dicatat owner/.test(sH2.kabar || '') && sH2.kabarSB === sH2.kabar, J([tulisan2.length, sH2.kabar]));

// ---- 2c · PINTU JUAL (panel habis) & PINTU STOK (slot kosong deretan) — fungsi wadah-panel.js yang digambar jual.js / stok.js, DIJALANKAN di sini
var sJ = uS0(), KM = arKeadaan('K:Melati'), SHm = sisaPanelHabis(KM, sJ, { akun: null }), gJm = uG(function () { return SHm.blok; });
ok('pintu Jual · panel habis Melati (sisa 7,4 kg di tumpukan): kalimat buku menyarankan pindah ke wadah literan, blok sisa tergambar (judul + 3 wadah aktif), tanpa kalimat tertahan',
  SHm.SS && SHm.SS.ada && SHm.saran === ' — pindahkan ke wadah literan (taruh di belakang / tuang), atau cocokkan, sebelum diarsipkan' && uAda(gJm, 'Sisa buku Melati · 7,4 kg — kurang dari satu karung (50 kg)') && uN(gJm, 'data-aksi="sbWadah"') === 3
  && !uAda(gJm, 'sisa-tertahan') && !uAda(gJm, 'GALAT'), [SHm.saran, gJm.slice(0, 2000)]);
var SHd = sisaPanelHabis(arKeadaan('K:Dahlia'), sJ, { akun: null }), gJd = uG(function () { return SHd.blok; });
ok('pintu Jual · panel habis Dahlia (sisa 21,7 kg, sebagian masih di karung terbuka): kalimat buku "cocokkan dulu", sebab yang menahan disebut, tanpa blok sisa',
  SHd.saran === ' — cocokkan dulu sebelum diarsipkan' && uAda(gJd, 'data-k="sisa-tertahan-K:Dahlia">Sisa 21,7 kg ini belum bisa dipindah ke wadah literan: Buku Dahlia 21,7 kg, tapi yang di tumpukan gudang 11,7 kg') && !uAda(gJd, 'sbWadah') && !uAda(gJd, 'GALAT'), [SHd.saran, gJd]);
var SHk = sisaPanelHabis({ kunci: 'M:Contoh|5', jenis: 'kemasan', nama: 'Contoh', nol: false }, sJ, {}), SHw = sisaPanelHabis(arKeadaan('K:Mawar'), sJ, {});
ok('pintu Jual · kemasan & merek bersisa satu karung utuh (Mawar 50): "cocokkan dulu", tanpa blok & tanpa kalimat tertahan', !SHk.SS && SHk.saran === ' — cocokkan dulu sebelum diarsipkan' && uG(function () { return SHk.blok; }).trim() === ''
  && SHw.saran === ' — cocokkan dulu sebelum diarsipkan' && uG(function () { return SHw.blok; }).trim() === '', [uG(function () { return SHk.blok; }), uG(function () { return SHw.blok; })]);
sJ.kabar = 'Sisa Melati 7,4 kg contoh kabar'; sJ.kabarSB = sJ.kabar; sJ.kabarAwas = false; var gJk = uG(function () { return sisaPanelHabis(KM, sJ, {}).blok; });
sJ.kabar = 'kabar lain'; var gJk2 = uG(function () { return sisaPanelHabis(KM, sJ, {}).blok; });
ok('pintu Jual · kabar blok sisa digambar di pita panel habis selama masih berlaku (kabarSB = kabar), hilang begitu kabar berganti',
  uAda(gJk, 'class="pita-info emas" data-k="kabar-sisa-K:Melati">Sisa Melati 7,4 kg contoh kabar<') && !uAda(gJk2, 'kabar-sisa-K:Melati'), [gJk, gJk2]);
var sS = uS0(), gSb = uG(function () { return blokSisaSlot('Kelas B', sS, { keranjang: sS, akun: null }); });
ok('pintu Stok · slot kosong W2 Kelas B: "Atau taruh SISA BUKU di sini" + chip tiap merek bersisa (Anggrek, Melati, Teratai — sbPilih, cara taruh), belum ada blok sebelum dipilih',
  uAda(gSb, 'Atau taruh SISA BUKU di sini') && uN(gSb, 'data-aksi="sbPilih"') === 3 && uAda(gSb, 'data-k="sbc-Melati" data-aksi="sbPilih" data-merk="Melati" data-w="Kelas B" data-cara="belakang"><span>Melati</span><span class="ket">sisa 7,4 kg</span>')
  && !uAda(gSb, 'sbSimpan') && !uAda(gSb, 'GALAT'), gSb);
sS.sisaB = { merk: 'Melati', wadah: 'Kelas B', cara: 'belakang', kg: '', alasan: '', yakin: {} }; var gSp = uG(function () { return blokSisaSlot('Kelas B', sS, { keranjang: sS, akun: null }); });
var gSc = uG(function () { return blokSisaSlot('Kelas C', sS, { keranjang: sS, akun: null }); });
ok('pintu Stok · Melati dipilih di slot Kelas B: chipnya menyala + blok sisa (tanpa pilihan wadah / cara — sudah ditetapkan) dengan tombol TARUH SISA 7,4 kg DI BELAKANG Kelas B; draf itu tidak membuka blok di slot Kelas C',
  uAda(gSp, 'class="kaca-btn merek aktif" data-k="sbc-Melati"') && uAda(gSp, 'TARUH SISA 7,4 kg DI BELAKANG Kelas B') && !uAda(gSp, 'data-aksi="sbWadah"') && !uAda(gSp, 'data-aksi="sbCara"')
  && uAda(gSc, 'data-aksi="sbPilih"') && !uAda(gSc, 'sbSimpan'), [gSp, gSc]);
ok('pintu Stok · slot berisi (Kelas A: karung Kenanga) & wadah belum aktif (Kelas D): tidak menawarkan sisa', uG(function () { return blokSisaSlot('Kelas A', sS, { keranjang: sS }); }).trim() === '' && uG(function () { return blokSisaSlot('Kelas D', sS, { keranjang: sS }); }).trim() === '',
  [uG(function () { return blokSisaSlot('Kelas A', sS, { keranjang: sS }); }), uG(function () { return blokSisaSlot('Kelas D', sS, { keranjang: sS }); })]);
// temuan peninjau 9 Des: sisa ≤ 0,5 kg tidak bisa DITARUH (dianggap karung habis di deretan) → pintu slot (cuma bisa taruh) tidak menawarkannya sebagai chip yang
// pasti ditolak, tapi menyebutnya beserta jalannya (tuang lewat isi ulang). Dicoba sementara: Teratai terjual lagi sampai bukunya 0,3 kg / tepat 0,5 kg (batas).
var jualT = function (kg) { return [{ koleksi: 'penjualan', data: { id: 5099, tanggal: '2026-11-10', jam: '09:30', caraBayar: 'Tunai', jenis: 'repacking', merkSumber: 'Teratai', namaProduk: 'Teratai', totalKg: kg, hargaTotal: Math.round(kg * 14000), hppTotalSaatJual: 0 } }]; };
var uKecil = function (kg) { return denganCacheSementara(jualT(kg), function () { var sx = uS0(); sx.sisaB = { merk: 'Teratai', wadah: 'Kelas B', cara: 'belakang', kg: '', alasan: '', yakin: {} };
  var C = sbkCalonSlot(sx); return { buku: uBuku('Teratai'), taruh: C.taruh.map(function (x) { return x.merk; }), kecil: C.kecil.map(function (x) { return x.merk; }), g: uG(function () { return blokSisaSlot('Kelas B', sx, { keranjang: sx, akun: null }); }),
    calon: sbkCalon(sx).map(function (x) { return x.merk; }), taruhT: sbkSusun('Teratai', 'Kelas B', 'belakang', '', '', W, sx), tuangT: sbkSusun('Teratai', 'Kelas B', 'tuang', '', '', W, sx),
    g4: uG(function () { sx.isiW = Object.assign(drafIsi('Kelas B'), { buka: true, merkTiga: 'Teratai' }); return panelIsiUlang('Kelas B', sx, sx, { akun: null }); }) }; }); };
var K03 = uKecil(7.7), K05 = uKecil(7.5);
ok('pintu Stok · sisa Teratai 0,3 kg (≤ 0,5 kg = karung habis di deretan): TIDAK ditawarkan sebagai chip taruh (taruhnya pasti ditolak) — disebut dengan jalannya (tuang lewat isi ulang); draf taruh Teratai tidak membuka blok; Anggrek & Melati tetap chip',
  K03.buku === 0.3 && J(K03.taruh) === J(['Anggrek', 'Melati']) && J(K03.kecil) === J(['Teratai']) && uN(K03.g, 'data-aksi="sbPilih"') === 2 && !uAda(K03.g, 'data-merk="Teratai"') && !uAda(K03.g, 'sbSimpan')
  && uAda(K03.g, 'data-k="sb-kecil-Kelas B">Sisa buku Teratai 0,3 kg terlalu kecil untuk ditaruh di deretan (0,5 kg ke bawah = karung habis) — tuang langsung ke wadahnya: ketuk "buka wadah ›", pilih mereknya, takaran "sisa · semua".<') && !uAda(K03.g, 'GALAT'),
  J([K03.buku, K03.taruh, K03.kecil, K03.g]));
ok('sisa 0,3 kg tetap bisa DITUANG: calon sisa (sbkCalon), isi ulang tiga ketukan Kelas B menawarkan "sisa 0,3 kg · semua" → TUANG SISA, penyusun tuang tersusun; taruhnya ditolak penyusun dengan kalimat yang sama ("dianggap karung habis")',
  K03.calon.indexOf('Teratai') >= 0 && uAda(K03.g4, 'data-t="sisa">sisa 0,3 kg · semua<') && uAda(K03.g4, 'TUANG SISA 0,3 kg KE WADAH Kelas B') && !K03.tuangT.tolak && /dianggap karung habis di deretan/.test(K03.taruhT.tolak || ''),
  J([K03.calon, K03.tuangT.tolak, K03.taruhT.tolak, K03.g4.slice(0, 3000)]));
ok('batas sama dengan penyusun: tepat 0,5 kg = kecil (bukan chip, disebut), taruhnya juga ditolak penyusun', K05.buku === 0.5 && J(K05.kecil) === J(['Teratai']) && !uAda(K05.g, 'data-merk="Teratai"') && uAda(K05.g, 'Sisa buku Teratai 0,5 kg terlalu kecil')
  && /dianggap karung habis di deretan/.test(K05.taruhT.tolak || ''), J([K05.buku, K05.taruh, K05.kecil, K05.taruhT.tolak]));
var sP = { kabar: 'Sisa Melati dituang contoh', kabarSB: 'Sisa Melati dituang contoh', kabarAwas: true, kabarW: { wadah: 'Kelas B', teks: 'Sisa Melati dituang contoh' } };
ok('pita kabar sisa di deretan Stok tidak menggambar dua kali kabar yang sudah ditambat ke panel isi ulang (kabarW); tanpa tambatan panel tetap digambar (pita awas)',
  uG(function () { return pitaKabarSisa(sP, 'kabar-sisa-deretan', true); }) === '' && uAda(uG(function () { return pitaKabarSisa(sP, 'kabar-sisa-deretan', false); }), 'class="pita-info awas" data-k="kabar-sisa-deretan"')
  && uAda(uG(function () { return pitaKabarSisa(Object.assign({}, sP, { kabarW: null }), 'kabar-sisa-deretan', true); }), 'data-k="kabar-sisa-deretan"'));

// ---- 3 · TARUH sisa Melati di belakang Kelas B (slot kosong)
var v0 = uNilai(), l0 = uLaba(); var nilaiMel = Math.round(hitungStokKarungPerMerk()['Melati'].sisaKg * hitungStokKarungPerMerk()['Melati'].hppTerakhirPerKg);
uJam('10:00'); var R1 = sbkSusun('Melati', 'Kelas B', 'belakang', '', '', W, uS0()); var r1b = uDok(R1, 'batchMasuk'), r1p = uDok(R1, 'produksiKemasan'), r1w = uDok(R1, 'wadahLiteran');
ok('taruh Melati → belakang Kelas B: lahir buku "Karung belakang Kelas B · Melati" (0 kg), pindah buku Melati 7,4 → buku itu (bukaKarung, merkAsal, sisaBuku; modal = sisa lapisan FIFO 7,4 × 12.600), catatan karung kg 7,4 / penuhKg 50 di belakang Kelas B (bukuBelakang, produksiId); tanpa cocokkan',
  !R1.tolak && r1b.length === 1 && r1b[0].lahirBuku && r1b[0].merkList[0].merk === uKB('Kelas B', 'Melati') && r1b[0].merkList[0].karungBelakang === 'Kelas B' && r1b[0].merkList[0].merkAsal === 'Melati'
  && r1p.length === 1 && J(r1p[0].sumberList) === J([{ merk: 'Melati', kg: 7.4 }]) && r1p[0].merkTujuan === uKB('Kelas B', 'Melati') && r1p[0].bukaKarung === 'Kelas B' && r1p[0].merkAsal === 'Melati' && r1p[0].sisaBuku === true && r1p[0].dariTakar === true && Math.round(r1p[0].hppPerUnit) === 93240 && nilaiMel === 93240
  && r1w.length === 1 && r1w[0].tipe === 'karung' && r1w[0].merk === uKB('Kelas B', 'Melati') && r1w[0].merkAsal === 'Melati' && r1w[0].kg === 7.4 && r1w[0].penuhKg === 50 && r1w[0].wadah === 'Kelas B' && r1w[0].bukuBelakang === true && String(r1w[0].produksiId) === String(r1p[0].id) && r1w[0].sisaBuku === true
  && !uDok(R1, 'penyesuaianStok').length && !R1.karungBekas && R1.patch.sisaB === null && J(R1.patch.drPilih) === J({ merk: uKB('Kelas B', 'Melati'), lokasi: 'Kelas B' })
  && /^Sisa Melati 7,4 kg ditaruh di belakang wadah Kelas B \(W2\) — jadi karung terbuka di deretan.*Buku Melati 7,4 kg → 0 kg — modal ikut pindah, laba tidak berubah\. Sekarang Melati bisa diarsipkan\.$/.test(R1.patch.kabar), J(R1));
uTerap(R1);
var slB = slotKarungWadah().find(function (x) { return x.W === 'Kelas B'; }); var kbB = wbKarungBelakang('Kelas B', 'Melati'); var arMel = arKeadaan('K:Melati');
ok('sesudah taruh: buku Melati 0 → arsip boleh (nol, bisaArsip; arSusunArsip menyusun dokumen); slot W2 = karung Melati ±7,4 kg digambar SEBAGIAN (penuhKg 50, bagian 0,15), buku = catatan (7,4), tumpukan Melati 0; nilai stok & laba tetap',
  uBuku('Melati') === 0 && arMel.nol && arMel.bisaArsip && !arSusunArsip('K:Melati', W).tolak && !slB.kosong && slB.merkAsal === 'Melati' && slB.karung.sisaKg === 7.4 && slB.karung.penuhKg === 50 && Math.abs(slB.karung.bagian - 0.148) < 0.001
  && kbB.bukuKg === 7.4 && kbB.kolamKg === 7.4 && kbB.selisihKg === 0 && B2(tumpukanGudang('Melati').kg) === 0 && uNilai() === v0 && uLaba() === l0, J([uBuku('Melati'), arMel, slB, kbB, uNilai(), v0]));
ok('Papan Kapur menyebut "Sisa buku Melati ditaruh di belakang wadah Kelas B"; Riwayat: satu baris (pindah + catatan karung) "Sisa buku Melati 7,4 kg ditaruh di belakang wadah Kelas B", efek Melati −7,4',
  uKapur().some(function (t) { return /^Sisa buku Melati ditaruh di belakang wadah Kelas B — jadi karung terbuka di deretan: Melati 7,4 kg → /.test(t); })
  && uRiwayat().some(function (b) { return b.jenis === 'Sisa buku Melati 7,4 kg ditaruh di belakang wadah Kelas B' && b.anggota === 1 && /Melati −7,4 kg/.test(b.teksEfek) && b.bisa; }), J([uKapur(), uRiwayat().map(function (b) { return [b.jenis, b.anggota, b.teksEfek]; })]));
var KM0 = arKeadaan('K:Melati'), SHm0 = sisaPanelHabis(KM0, uS0(), {});
ok('pintu Jual sesudah taruh: buku Melati 0 → panel habis tanpa blok sisa (kalimat buku tidak ditampilkan jual.js; Arsipkan muncul)', KM0.nol && !SHm0.SS && uG(function () { return SHm0.blok; }).trim() === '', uG(function () { return SHm0.blok; }));
ok('sisa yang sudah dipindah tidak bisa dipindah lagi (buku Melati 0)', /sudah 0/.test(sbkSusun('Melati', 'Kelas C', 'belakang', '', '', W, uS0()).tolak || ''));

// ---- 4 · karung sisa itu dituang lewat isi ulang tiga ketukan → habis = karung bekas seukuran karungnya (50), bukan 7,4
uJam('10:05'); var R2 = wbSusunIsiUlangTiga('Kelas B', 'Melati', { jenis: 'kg', kg: '7,4' }, W, uS0());
var kbLahir = uDok(R2, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; });
ok('isi ulang Kelas B dari karung sisa Melati 7,4 kg (tanpa buka karung baru): karung habis → karung bekas +1 berukuran 50 kg (penuhKg), wadah ±7,4', !R2.tolak && R2.hitung.dibuka === 0 && kbLahir.length === 1 && kbLahir[0].ukuranKg === 50 && kbLahir[0].merkAsal === 'Melati' && R2.hitung.isiBaru === 7.4, J(R2));
uTerap(R2);

// ---- 5 · TUANG sisa Anggrek ke Kelas A — hasil timbang beda (cocokkan), penjaga & kiriman
ok('timbang beda di atas batas (10,8 dari 11,2 = 3,6 % > 3 %) tanpa alasan → DITOLAK perluAlasan; akun bukan-owner → DITOLAK (selisih dicatat owner); 30 kg (> satu karung 25 kg), "abc", 0 → DITOLAK',
  sbkSusun('Anggrek', 'Kelas A', 'tuang', '10,8', '', W, uS0()).perluAlasan === true && /Ditimbang 10,8 kg, buku 11,2 kg — selisih −0,4 kg lebih dari batas selisih owner\. Tulis alasannya/.test(sbkSusun('Anggrek', 'Kelas A', 'tuang', '10,8', '', W, uS0()).tolak)
  && sbkSusun('Anggrek', 'Kelas A', 'tuang', '10,8', 'tumpah', W, uS0(), { staf: true }).perluOwner === true && /lebih dari satu karung Anggrek \(25 kg\)/.test(sbkSusun('Anggrek', 'Kelas A', 'tuang', '30', '', W, uS0()).tolak || '')
  && /bukan angka/.test(sbkSusun('Anggrek', 'Kelas A', 'tuang', 'abc', '', W, uS0()).tolak || '') && /harus lebih dari 0 kg/.test(sbkSusun('Anggrek', 'Kelas A', 'tuang', '0', '', W, uS0()).tolak || ''));
uJam('10:10'); var Rk = sbkSusun('Anggrek', 'Kelas A', 'tuang', '11,15', '', W, uS0()); var rkc = uDok(Rk, 'penyesuaianStok');
ok('selisih kecil (11,15 dari 11,2, di bawah 3 %) boleh tanpa alasan: cocokkan tumpukan Anggrek dari jalur Cocokkan (bagian tumpukan, buku 11,2 → 11,15, selisih −0,05, sisaBuku) beralasan konteksnya; pindah 11,15',
  !Rk.tolak && rkc.length === 1 && rkc[0].merk === 'Anggrek' && rkc[0].bagian === 'tumpukan' && rkc[0].kgSistem === 11.2 && rkc[0].kgFisik === 11.15 && rkc[0].selisihKg === -0.05 && rkc[0].sisaBuku === true && rkc[0].alasan === 'Sisa ditimbang saat dituang ke wadah Kelas A'
  && J(uDok(Rk, 'produksiKemasan')[0].sumberList) === J([{ merk: 'Anggrek', kg: 11.15 }]), J(Rk));
var v1 = uNilai(), l1 = uLaba(), isiA0 = B2(tinggiWadah('Kelas A', null).sisaNyataKg);
var R3 = sbkSusun('Anggrek', 'Kelas A', 'tuang', '10,8', 'tumpah waktu dipindah', W, uS0()); var r3c = uDok(R3, 'penyesuaianStok'), r3w = uDok(R3, 'wadahLiteran'), r3p = uDok(R3, 'produksiKemasan');
var r3k = uDok(R3, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; });   // owner 15 Des: + penyetel harga buku baru (nilaiKarungBekas)
var r3n = uDok(R3, 'stokBahanLiteran').filter(function (d) { return d.nilaiKarungBekas; });
ok('tuang Anggrek ditimbang 10,8 (alasan diisi) → [cocokkan −0,4 (Rp−6.000, alasan pemilik), takar Kelas A 10,8 kg takaran "sisa" bersumber TANPA nama kolam (merkAsal Anggrek), pindah Anggrek 10,8 → Wadah Kelas A (takarId, merkAsal, sisaBuku, modal 10,8 × 15.000), karung bekas +1]; tanpa batch lahir',
  !R3.tolak && R3.dokumen.length === 6 && r3n.length === 2 && r3n.every(function (d) { return d.jenis === 'karungbekas_25kg_anggrek' && d.merkKb === 'Anggrek'; }) && R3.dokumen[0].koleksi === 'penyesuaianStok' && r3c[0].selisihKg === -0.4 && r3c[0].nilaiRp === -6000 && r3c[0].alasan === 'tumpah waktu dipindah' && r3c[0].sisaBuku === true
  && r3w.length === 1 && r3w[0].tipe === 'takar' && r3w[0].wadah === 'Kelas A' && r3w[0].kg === 10.8 && r3w[0].takaran === 'sisa' && J(r3w[0].sumber) === J([{ merk: '', merkAsal: 'Anggrek', takar: 6, kg: 10.8, dari: '' }]) && r3w[0].stokWadah === 'Wadah Kelas A' && r3w[0].sisaBuku === true
  && r3p.length === 1 && J(r3p[0].sumberList) === J([{ merk: 'Anggrek', kg: 10.8 }]) && r3p[0].merkTujuan === 'Wadah Kelas A' && String(r3p[0].takarId) === String(r3w[0].id) && String(r3w[0].produksiId) === String(r3p[0].id) && r3p[0].sisaBuku === true && Math.round(r3p[0].hppPerUnit) === 162000
  && !uDok(R3, 'batchMasuk').length && R3.hitung.isiBaru === B2(isiA0 + 10.8)
  && /^Sisa Anggrek 10,8 kg dituang ke wadah Kelas A \(W1\) → isinya ±30 kg → ±40,8 kg \(buku wadah\)\. Buku Anggrek 11,2 kg → 0 kg \(ditimbang 10,8 kg: selisih −0,4 kg dicatat sebagai cocokkan, laba −Rp6\.000\) — modal ikut pindah · karung Anggrek \(Kelas A\) habis → \+1 karung bekas Anggrek 25 kg \(buku Karung bekas Anggrek 25 kg 0 → 1 lembar, dinilai Rp1\.500\/lembar.*\)\. Sekarang Anggrek bisa diarsipkan\.$/.test(R3.patch.kabar), J(R3));   // owner 15 Des: buku per merek & ukuran
ok('karung sisa yang DITUANG LANGSUNG = karung bekas +1, sama seperti karung sisa yang ditaruh di deretan lalu dituang habis (bagian 4): opname +1 lahirKarungBekas seukuran karungnya (25 kg, bukan 10,8), karungId = catatan takarnya, tanpa kolam, dinilai harga buku Rp1.500',
  R3.karungBekas && R3.karungBekas.lahir === 1 && !R3.karungBekas.titip && r3k.length === 1 && r3k[0].lahirKarungBekas === true && r3k[0].tipe === 'opname' && r3k[0].jenis === 'karungbekas_25kg_anggrek' && r3k[0].jumlah === 1 && r3k[0].ukuranKg === 25
  && String(r3k[0].karungId) === String(r3w[0].id) && String(r3k[0].dariId) === String(r3w[0].id) && r3k[0].kolam === '' && r3k[0].merkAsal === 'Anggrek' && r3k[0].wadah === 'Kelas A' && r3k[0].nilaiRp === 1500
  && r3k[0].catatan === 'Karung sisa Anggrek dituang habis langsung ke wadah Kelas A → jadi Karung bekas Anggrek 25 kg', J([R3.karungBekas, r3k]));   // owner 15 Des: buku per merek & ukuran
var R3s = sbkSusun('Anggrek', 'Kelas A', 'tuang', '', '', W, uS0(), { staf: true }); var r3sw = uDok(R3s, 'wadahLiteran');
var T3s = denganCacheSementara(R3s.dokumen || [], function () { var T = wbKarungBekasTunda(); var S = wbSusunKarungBekasTunda(W); return { T: T, S: S }; });
ok('akun bukan-owner menuang sisa langsung: karung bekasnya DITITIP di catatan takar (tanpa opname), kabar menyebut menunggu owner dan "laba tidak berubah" (memang belum bergeser); owner mencatat titipan itu → "Karung sisa Anggrek dituang habis langsung ke wadah Kelas A … → jadi karung bekas"',
  !R3s.tolak && !uDok(R3s, 'stokBahanLiteran').length && R3s.karungBekas && R3s.karungBekas.titip && J(r3sw[0].karungBekas) === J([{ aksi: 'lahir', karungId: String(r3sw[0].id), merk: '', wadah: 'Kelas A', merkAsal: 'Anggrek', ukuranKg: 25, jenisKb: 'karungbekas_25kg_anggrek', koleksiKb: 'stokBahanLiteran', sisaTuang: true }])
  && /MENUNGGU owner/.test(R3s.patch.kabar) && /modal ikut pindah · karung Anggrek \(Kelas A\) habis → Karung bekas Anggrek 25 kg \+1 MENUNGGU owner mencatatnya ke buku \(Stok › Wadah literan\), laba tidak berubah\. Sekarang Anggrek bisa diarsipkan\.$/.test(R3s.patch.kabar)
  && T3s.T.lahir.length === 1 && T3s.S.dokumen.filter(function (d) { return d.data.lahirKarungBekas; }).length === 1 && /^Karung sisa Anggrek dituang habis langsung ke wadah Kelas A 20 Nov.* → jadi Karung bekas Anggrek 25 kg$/.test(T3s.S.dokumen.filter(function (d) { return d.data.lahirKarungBekas; })[0].data.catatan) && T3s.S.dokumen.filter(function (d) { return d.data.lahirKarungBekas; })[0].data.ukuranKg === 25,
  J([R3s.tolak, R3s.karungBekas, r3sw, R3s.patch && R3s.patch.kabar, T3s]));
var R3t = sbkSusun('Anggrek', 'Kelas A', 'tuang', '', '', W, uS0());
ok('tuang sisa tanpa selisih timbang oleh owner: karung bekasnya bernilai Rp1.500 di buku → kabar TIDAK berbohong "laba tidak berubah"', !R3t.tolak && uDok(R3t, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; }).length === 1 && !/laba tidak berubah/.test(R3t.patch.kabar) && /\+1 karung bekas/.test(R3t.patch.kabar), R3t.patch && R3t.patch.kabar);
uTerap(R3);
var ktA = wbKomposisiTurunan('Kelas A');
ok('sesudah tuang: buku Anggrek 0 (arsip boleh), Wadah Kelas A 40,8 (tinggi = buku), komposisi turunan memuat Anggrek 10,8; kolam lepas lama Anggrek TETAP 0 dan tumpukan Anggrek 0 (tidak ada beras hantu); nilai stok karung turun persis Rp6.000 (selisih cocokkan), laba −Rp6.000 + karung bekas Rp1.500',
  uBuku('Anggrek') === 0 && arKeadaan('K:Anggrek').nol && uBuku('Wadah Kelas A') === 40.8 && B2(tinggiWadah('Kelas A', null).sisaNyataKg) === 40.8 && ktA.daftar.some(function (x) { return x.merk === 'Anggrek' && x.kg === 10.8; })
  && karungBelakang('Anggrek', '').diketahui && karungBelakang('Anggrek', '').sisaMentahKg === 0 && B2(tumpukanGudang('Anggrek').kg) === 0 && uNilai() === v1 - 6000 && uLaba() === l1 - 6000 + 1500,
  J([uBuku('Anggrek'), uBuku('Wadah Kelas A'), ktA, karungBelakang('Anggrek', ''), tumpukanGudang('Anggrek').kg, uNilai(), v1, uLaba(), l1]));
ok('Papan Kapur: "Sisa buku Anggrek dituang langsung ke wadah Kelas A", catatan takar sisa tidak tampil sebagai "diisi ulang … dari karung"; Riwayat: baris tuang (takar + pindah + karung bekas — sebaris seperti isi ulang bagian 4) "Sisa buku Anggrek 10,8 kg dituang langsung ke wadah Kelas A" + baris cocokkan Anggrek −0,4 sendiri',
  uKapur().some(function (t) { return /^Sisa buku Anggrek dituang langsung ke wadah Kelas A: Anggrek 10,8 kg → Wadah Kelas A/.test(t); }) && !uKapur().some(function (t) { return /diisi ulang 6 takar|dari karung  —/.test(t); })
  && uRiwayat().some(function (b) { return b.jenis === 'Sisa buku Anggrek 10,8 kg dituang langsung ke wadah Kelas A' && b.anggota === 4 /* owner 15 Des: + penyetel harga buku baru (2) */ && /karung bekas Anggrek 25 kg \+1 lembar/.test(b.teksEfek) && /Anggrek −10,8 kg/.test(b.teksEfek) && /Wadah Kelas A \+10,8 kg/.test(b.teksEfek); })
  && uRiwayat().some(function (b) { return /^Cocokkan Anggrek \(tumpukan\) · selisih −0,4 kg$/.test(b.jenis); }), J([uKapur(), uRiwayat().map(function (b) { return [b.jenis, b.anggota, b.teksEfek]; })]));
var B3 = rbSusunBatal('wadahLiteran', r3w[0].id, 'contoh salah ketuk', W);
ok('Riwayat › batalkan baris tuang sisa: takar + pindah + karung bekasnya ikut dibatalkan sekali ketuk (akibatnya disebut)', !B3.tolak && ['wadahLiteran|' + r3w[0].id, 'produksiKemasan|' + r3p[0].id, 'stokBahanLiteran|' + (r3k.length ? r3k[0].id : 'tidak-ada')].every(function (k) { return (B3.hapus || []).some(function (x) { return x.koleksi + '|' + x.id === k; }); })
  && /Karung bekas yang lahir \/ dicabut di ketukan itu ikut batal/.test(J(rbPeriksa('wadahLiteran', r3w[0].id).akibat)), J([B3.tolak, B3.hapus]));

// ---- 6 · modal FIFO dibaca SESUDAH cocokkan (Teratai: 3 kg @12.000 + 5 kg @13.000, timbang 7,5)
uJam('10:20'); var v2 = uNilai(); var R4 = sbkSusun('Teratai', 'Kelas C', 'belakang', '7,5', 'timbangan', W, uS0()); var r4c = uDok(R4, 'penyesuaianStok');
ok('Teratai ditimbang 7,5 (buku 8, dua lapisan modal): susut 0,5 dari lapisan terlama, sisa 7,5 pindah dengan modal SESUDAH cocokkan — nilai stok total bergeser persis sebesar nilai cocokkan, buku Teratai 0',
  !R4.tolak && r4c.length === 1 && r4c[0].selisihKg === -0.5 && (uTerap(R4), true) && uBuku('Teratai') === 0 && uNilai() - v2 === Math.round(r4c[0].nilaiRp) && uBuku(uKB('Kelas C', 'Teratai')) === 7.5, J([R4, uNilai(), v2]));
ok('tuang melewati batas menggunung DITOLAK (Kelas C 55 + 7,4)', /melebihi 60 kg yang muat/.test(sbkPintu(7.4, uS0()).find(function (x) { return x.W === 'Kelas C'; }).alasanTuang));

print(J({ lulus: lulus, gagal: gagal }));
"""

# Logika yang dirusak — tiap jangkar tepat SATU kali di bundel; uji di atas wajib berbunyi.
RUSAK = {
    'sisa ≥ 1 karung ikut dipindah': ("if (buku >= berat - 0.004) return Object.assign(out, { alasan: 'Buku ' + merk", "if (false) return Object.assign(out, { alasan: 'Buku ' + merk"),
    'tumpukan ≠ buku (sebagian di karung terbuka) tidak diperiksa': ("if (Math.abs(tump - buku) > 0.004) return Object.assign(out,", "if (false) return Object.assign(out,"),
    'sisa yang dipegang keranjang ikut dipindah': ("if (pegang > 0.004) return Object.assign(out,", "if (false) return Object.assign(out,"),
    'kgDipegangMerk tidak membaca nota parkir': ("return s ? wdB2(dari(s.keranjang) + (s.antrean || []).reduce(", "return s ? wdB2(dari(s.keranjang) + [].reduce("),
    'wadah belum aktif menerima sisa': ("if (!wbAktif(W)) return { tolak: 'Wadah ' + W + ' belum punya buku sendiri — aktifkan dulu di Stok › Wadah literan (daftar aktivasi)' };", ""),
    'slot berisi tetap menerima karung sisa': ("    if (kn.dariCatatan) { const kr = karungBelakang(kn.merk, W);", "    if (false) { const kr = karungBelakang(kn.merk, W);"),
    'sisa ≤ 0,5 kg ditaruh di deretan': ("    if (sbkKecilDitaruh(X)) return { tolak: 'Sisanya cuma '", "    if (false) return { tolak: 'Sisanya cuma '"),
    'batas sisa kecil bergeser (tepat 0,5 kg boleh ditaruh)': ("const sbkKecilDitaruh = (X) => !(X > WB_KB_HABIS_KG);", "const sbkKecilDitaruh = (X) => X < WB_KB_HABIS_KG;"),
    'tuang melewati batas menggunung': ("if (baru > A.puncakKg + 0.0001) return { tolak: 'Kalau dituang ' + sbkKG(X)", "if (false) return { tolak: 'Kalau dituang ' + sbkKG(X)"),
    'timbang lebih dari satu karung diterima': ("if (X > S.beratKarung + 0.004) return { tolak:", "if (false) return { tolak:"),
    'akun bukan-owner menulis cocokkan': ("if (O.staf) return { tolak: 'Hasil timbang '", "if (false) return { tolak: 'Hasil timbang '"),
    'alasan selisih besar tidak diminta': ("if (b && b.perluAlasan) return { tolak:", "if (false) return { tolak:"),
    'selisih timbang tidak dicatat (buku tidak jadi 0)': ("const dokumen = cocok ? [cocok] : []; const berat = S.beratKarung;", "const dokumen = []; const berat = S.beratKarung;"),
    'modal dibaca SEBELUM cocokkan': ("  denganCacheSementara(dokumen.slice(), () => {\n    if (cara === 'belakang') {", "  ((f) => f())(() => {\n    if (cara === 'belakang') {"),
    'tuang bersumber nama merek (kolam karung lama ikut turun)': ("sumber: [{ merk: '', merkAsal: merk, takar, kg: X, dari: '' }]", "sumber: [{ merk: merk, merkAsal: merk, takar, kg: X, dari: '' }]"),
    'karung sisa tanpa penuhKg (digambar penuh)': ("kg: X, penuhKg: berat, wadah: W, bukuBelakang: true", "kg: X, wadah: W, bukuBelakang: true"),
    'gambar karung mengabaikan penuhKg': ("const penuh = kAkhir ? (Number(kAkhir.penuhKg) || Number(kAkhir.kg) || KARUNG_BELAKANG_KG)", "const penuh = kAkhir ? (Number(kAkhir.kg) || KARUNG_BELAKANG_KG)"),
    'tuang langsung tanpa karung bekas (beda dari taruh-lalu-tuang)': ("    if (String(x.merk || '') || !asalS || sudah(id)) return;", "    return;"),
    'karung bekas tuang langsung berukuran sisanya': ("ukuranKg: Number(d.penuhKg) || beratKarungBuka(asalS) || 50, sisaTuang: true", "ukuranKg: Number(x.kg) || 50, sisaTuang: true"),
    'tuang langsung: titipan akun bukan-owner kehilangan tanda sisaTuang': ("x.sisaTuang ? { sisaTuang: true } : {});", "{});"),
    'kabar tuang berbohong "laba tidak berubah" padahal karung bekas ikut laba': ("(cocok || Math.abs(kbRp) >= 0.5 ? '' : ', laba tidak berubah')", "(cocok ? '' : ', laba tidak berubah')"),
    'karung bekas berukuran sisanya': ("ukuranKg: k.tipe === 'karung' ? (Number(k.penuhKg) || Number(k.kg) || berat) : berat", "ukuranKg: k.tipe === 'karung' ? (Number(k.kg) || berat) : berat"),
    'pindah tanpa tanda sisaBuku': ("{ bukaKarung: W, merkAsal: merk, sisaBuku: true, keterangan:", "{ bukaKarung: W, merkAsal: merk, keterangan:"),
    'Riwayat: taruh sisa disebut "Buka karung"': ("case 'buka': return d.sisaBuku ?", "case 'buka': return false ?"),
    'Riwayat: tuang sisa disebut "Isi ulang"': ("case 'takar': { if (d.sisaBuku)", "case 'takar': { if (false)"),
    'Papan Kapur: baris takar sisa tampil sebagai isi ulang dari karung': ("if (w.tipe === 'takar' && w.sisaBuku) return;", ""),
    'Papan Kapur: pindah sisa disebut takar / buka karung biasa': ("(p.sisaBuku ? (p.bukaKarung ?", "(false ? (p.bukaKarung ?"),
    'sisa yang tertahan tidak ditandai kurangSatu (layar diam)': ("  out.kurangSatu = true;\n", "\n"),
    'merek literan langsung ditawarkan sebagai sisa': ("  if (sbkLiteranLangsung()[merk]) return Object.assign(out,", "  if (false) return Object.assign(out,"),
    'tanda ketukan kedua Cocokkan tidak diteruskan ke layar': ("if (c.tolak) return { tolak: c.tolak, perluYakin: c.perluYakin || '' };", "if (c.tolak) return { tolak: c.tolak };"),
    'yakin dari layar tidak dibawa ke Cocokkan': ("const yakin = Object.assign({}, O.yakin || {}, { sebagian: true });", "const yakin = { sebagian: true };"),
    # lapisan layar (wadah-panel.js dijalankan di jsc)
    'layar: const tb tertelan komentar (tombol simpan jatuh)': ("const d = sbDraf(s, M, O); const tb = tombolAkun(O.akun || null, 'isiUlang');", "const d = sbDraf(s, M, O);   // const tb = tombolAkun(O.akun || null, 'isiUlang');"),
    'layar: timbang pintu lain terbawa ke pintu ini': ("const d = (o.wadah && d0.wadah && d0.wadah !== o.wadah) || (o.cara && d0.cara && d0.cara !== o.cara) ? {} : d0;", "const d = d0;"),
    'layar: isi ulang tiga ketukan tidak menawarkan sisa sebagai takaran': ("${SSM && SSM.ada ? h`<div class=\"kaca-btn ${tk === 'sisa' ? 'aktif' : ''}\" data-k=\"takaran-sisa-${merk}\"", "${false ? h`<div class=\"kaca-btn ${tk === 'sisa' ? 'aktif' : ''}\" data-k=\"takaran-sisa-${merk}\""),
    'layar: sisa bukan takaran bawaan merek bersisa': ("const tk = SSM && SSM.ada && !d.takaranTiga ? 'sisa' : d.takaranTiga;", "const tk = d.takaranTiga;"),
    'layar: merek bersisa kehilangan takaran 1 karung / ½ / kg (pintu TANDAI hilang, temuan peninjau 9 Des)': ("${WB.WB_TAKARAN.map(([id, nm]) => h`<div class=\"kaca-btn ${tk === id ? 'aktif' : ''}\"", "${(SSM && SSM.ada ? [] : WB.WB_TAKARAN).map(([id, nm]) => h`<div class=\"kaca-btn ${tk === id ? 'aktif' : ''}\""),
    'layar: takaran sisa ikut menggambar tombol ISI ULANG': ("${M && tk && tk !== 'sisa' ? (tb.boleh ?", "${M && tk ? (tb.boleh ?"),
    'layar: ISI ULANG menyusun isi ulang dari takaran "sisa"': ("if (!d.takaranTiga || d.takaranTiga === 'sisa') return set(", "if (!d.takaranTiga) return set("),
    'layar: blok sisa tergambar juga sesudah takaran lain dipilih': ("const sisaTiga = tk === 'sisa' && !!(SSM && SSM.ada);", "const sisaTiga = !!(SSM && SSM.ada);"),
    'layar: sisa tertahan diam di isi ulang': ("${SSM && SSM.kurangSatu && !SSM.ada ? h`", "${false ? h`"),
    'pintu Jual: blok sisa tidak digambar di panel habis': ("blok: h`${SS && SS.ada ? blokSisaBuku(SS, s, { keranjang: s, akun: O.akun || null }) :", "blok: h`${false ? blokSisaBuku(SS, s, { keranjang: s, akun: O.akun || null }) :"),
    'pintu Jual: sisa yang tertahan diam di panel habis': ("SS && SS.kurangSatu ? h`<div class=\"ket awas-teks\" data-k=\"sisa-tertahan-${K.kunci}\">", "false ? h`<div class=\"ket awas-teks\" data-k=\"sisa-tertahan-${K.kunci}\">"),
    'pintu Jual: kalimat buku tetap "cocokkan dulu" untuk sisa yang bisa dipindah': ("saran: SS && SS.ada ? ' — pindahkan ke wadah literan", "saran: false ? ' — pindahkan ke wadah literan"),
    'pintu Jual: kemasan ikut ditanya sisa buku karung': ("const SS = K && K.jenis === 'beras' && !K.nol ? SBK.sbkSisa(K.nama, s) : null;", "const SS = K && !K.nol ? SBK.sbkSisa(K.nama, s) : null;"),
    'pintu Jual: pita kabar sisa hilang dari panel habis': ("      ${pitaKabarSisa(s, 'kabar-sisa-' + K.kunci, false)}` };", "` };"),
    'pintu Stok: slot berisi tetap menawarkan sisa': ("const C = WB.wbAktif(W) && !L.karungUntukWadah(W).dariCatatan ?", "const C = WB.wbAktif(W) ?"),
    'pintu Stok: wadah belum aktif menawarkan sisa': ("const C = WB.wbAktif(W) && !L.karungUntukWadah(W).dariCatatan ?", "const C = !L.karungUntukWadah(W).dariCatatan ?"),
    'pintu Stok: sisa ≤ 0,5 kg ditawarkan sebagai chip taruh (pasti ditolak)': ("taruh: C.filter((c) => !sbkKecilDitaruh(c.bukuKg))", "taruh: C"),
    'pintu Stok: sisa kecil hilang diam-diam (tidak disebut)': ("${C.kecil.length ? h`<div class=\"ket\" data-k=\"sb-kecil-${W}\">", "${false ? h`<div class=\"ket\" data-k=\"sb-kecil-${W}\">"),
    'pintu Stok: draf sisa wadah lain membuka blok di slot ini': ("s.sisaB.merk === c.merk && s.sisaB.wadah === W) || null;", "s.sisaB.merk === c.merk) || null;"),
    'pintu Stok: chip sisa tanpa cara "taruh" (blok menanyakan cara lagi)': ("data-w=\"${W}\" data-cara=\"belakang\"><span>${c.merk}</span>", "data-w=\"${W}\"><span>${c.merk}</span>"),
    'pintu Stok: kabar sisa digambar dua kali di deretan (pita panel + pita deretan)': (" || (selainPanel && s.kabarW && s.kabarW.teks === s.kabar)) return '';", ") return '';"),
    'layar: penangan simpan tidak meneruskan akun bukan-owner (staf menulis cocokkan)': ("{ staf: Number((keranjang() || {}).batasDok) > 0, yakin: d.yakin }", "{ yakin: d.yakin }"),
    'layar: tombol tuang ke wadah hilang dari blok sisa': ("data-aksi=\"sbCara\" data-merk=\"${M}\" data-w=\"${p.W}\" data-cara=\"tuang\">tuang ke wadah ${p.no}</div>", "data-aksi=\"sbCara\">tuang ke wadah ${p.no}</div>"),
    'layar: kabar blok sisa tidak ditambat': ("set(Object.assign({ kabarSB: k }, cara === 'tuang' && k ? { kabarW: { wadah: w, teks: k } } : {}));", "set({});"),
    'layar: tanda ketukan kedua tidak disimpan di draf': ("set({ sisaB: r.perluYakin ? Object.assign(d, { yakin: Object.assign({}, d.yakin, { [r.perluYakin]: true }) }) : d,", "set({ sisaB: d,"),
}


def rakit():
    js = bundel_baru.bundel(MODUL)
    tanda = '// ===== baru/js/layar/stok-hpp-logika.js ====='   # pola uji wadah: teksMargin stok-hpp diganti nama (satu lingkup)
    if tanda in js:
        i = js.index(tanda); j = js.find('// ===== ', i + len(tanda)); j = len(js) if j < 0 else j
        js = js[:i] + js[i:j].replace('teksMargin', 'teksMarginHpp') + js[j:]
    return js


def jalankan(js):
    h, e = uji_wadah_bernama.jalan(JAM_TETAP + js + '\n' + RUANG_NAMA + 'var KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + e]
    return h['lulus'], h['gagal']


# Layar (tidak dijalankan di jsc): pintu-pintunya wajib ada — panel habis Jual, slot kosong Stok, isi ulang tiga ketukan, modulepreload.
STATIS = [
    # wadah-panel.js DIJALANKAN di jsc (bundel membuang impor) — yang tidak terlihat di sana cuma impornya
    ('wadah-panel.js: mengimpor sisa-buku-logika (bundel jsc membuang impor; di peramban tanpa impor ini blok sisa jatuh ReferenceError)', 'baru/js/layar/wadah-panel.js',
     ["import * as SBK from './sisa-buku-logika.js';"]),
    # KABEL saja: isi pintunya (sisaPanelHabis, blokSisaSlot, pitaKabarSisa) DIJALANKAN di jsc di atas dan dirusak lewat RUSAK; di sini cuma dipastikan jual.js
    # & stok.js mengimpor dan menggambar hasilnya (impor yang hilang juga dijaga periksa_impor.py; jual.js & stok.js dimuat utuh di jsc oleh uji_ketuk_ganda)
    ('jual.js: panel habis memakai pintu sisaPanelHabis (wadah-panel.js) — kalimat buku + blok sisa / sebab tertahan / pita kabar', 'baru/js/layar/jual.js',
     ["import { panelIsiUlang, aksiPanelWadah, drafIsi, sisaPanelHabis } from './wadah-panel.js';", "const SH = sisaPanelHabis(K, s, { akun: opsi.akun ? opsi.akun() : null });",
      "' (buku: sisa ' + K.sisaTeks + SH.saran + ')'", "            ${SH.blok}\n"]),
    # kabar blok sisa sudah punya pita di panel habis — kotak kalimat tolak lembar (kabar-jumlah) tidak menggambarnya dua kali
    ('jual.js: kalimat blok sisa buku tidak digambar dua kali (pita panel habis + kotak tolak lembar)', 'baru/js/layar/jual.js',
     ["!(s.kabarW && s.kabarW.teks === s.kabar) && s.kabarSB !== s.kabar ? s.kabar : ''"]),
    ('stok.js: slot kosong "?" di deretan memakai pintu blokSisaSlot; pita kabar sisa deretan tanpa menggambar dua kali kabar panel wadah', 'baru/js/layar/stok.js',
     ["import { panelIsiUlang, aksiPanelWadah, blokSisaSlot, pitaKabarSisa } from './wadah-panel.js';", "${pitaKabarSisa(s, 'kabar-sisa-deretan', true)}",
      "${x && !x.kosong ? '' : blokSisaSlot(dp.lokasi, s, { keranjang: keranjangJual(), akun: opsi.akun ? opsi.akun() : null })}"]),
    ('index.html: sisa-buku-logika di modulepreload (salinan tablet)', 'baru/index.html', ['<link rel="modulepreload" href="js/layar/sisa-buku-logika.js">']),
]


def periksa_statis(teks):
    g = []; n = 0
    for nama, berkas, wajib in STATIS:
        t = teks[berkas]; kurang = [x for x in wajib if x not in t]
        if kurang: g.append('statis · ' + nama + ' → tidak ada: ' + ' | '.join(kurang))
        else: n += 1
    return n, g


def baca_statis():
    return dict((b, open(os.path.join(AKAR, b), encoding='utf-8').read()) for b in set(x[1] for x in STATIS))


if __name__ == '__main__':
    js = rakit(); teks = baca_statis()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, (a, b) in RUSAK.items():
            if js.count(a) != 1: print('KONTROL BASI  ' + nama + ' (jangkar ' + str(js.count(a)) + '×)'); kode = 3; continue
            _, g = jalankan(js.replace(a, b))
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, wajib in STATIS:
            for x in wajib:
                t = dict(teks); t[berkas] = t[berkas].replace(x, '', 1); _, g = periksa_statis(t)
                if not g: print('DIAM!!   statis ' + nama + ' tanpa ' + x[:60]); kode = 3
        # jangkar KABEL: membuktikan tiap jangkar memang diperiksa (pemeriksanya tidak kosong) — logika pintu dirusak lewat RUSAK di atas, bukan di sini
        print('statis: ' + str(sum(len(x[2]) for x in STATIS)) + ' jangkar kabel (impor & pemanggilan pintu) diperiksa satu per satu; logika pintunya dirusak di RUSAK')
        sys.exit(kode)
    l, g = jalankan(js); n, gs = periksa_statis(teks); l += n; g = g + gs
    print('SISA BUKU KE WADAH (kotak pasir): %d lulus · %d gagal' % (l, len(g)))
    for x in g: print('   ✗ ' + x)
    sys.exit(2 if g else 0)
