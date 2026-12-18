#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_kantong_bonus_bebas.py — paket 8 Des bagian A (keputusan owner 5 Des 2026): KANTONG LITERAN BEBAS & BONUS BEBAS di layar Jual. KOTAK PASIR (angka & nama
CONTOH), jsc saja, TANPA peramban.
  · kantong literan: tanpa memilih = aturan lama PERSIS (mesin beku tentukanKemasanLiteran, paper bag / karung bekas, gratis); kasir BEBAS memilih paper bag 5 / 10 L,
    kantong kemasan dari SEMUA merek yang bukunya berisi, atau karung bekas, lembarnya bebas; GRATIS = biaya toko (masuk HPP baris literan, buku kantong itu
    dipotong — kantong kemasan di stokBahanKemasan, paper bag / karung bekas di stokBahanLiteran) · DIJUAL = baris wadah sendiri (omzet, terikat ke literannya);
    kantong yang dipilih memegang bukunya (rak Wadah, struk parkir), dibatasi buku (gratis: kantong kemasan · dijual: semua kecuali karung bekas);
  · bonus bebas 1, 2, 3, … — kemasan (unit), literan (liter), karung (karung ATAU liter): stok & modal ikut jumlah fisik, uang tidak; kantong otomatis ikut liter
    fisik; langit-langit stok menghitung bonus; bonus staf masuk jatah nego (rumus satu: format.js bonusBaris + akses.js bonusDalamBatas), lewat jatah → minta owner
    dengan banyak & satuannya (persetujuan hanya untuk bonus yang SAMA); penjaga kiriman menghitung ulang per takaran wadah utuh; nota memutus ulang bonus dengan
    modal pasti; Buku Nego, HET, ulangi nota membaca jumlah yang DIBAYAR.

    python3 alat-uji/uji_kantong_bonus_bebas.py            → N lulus · 0 gagal
    python3 alat-uji/uji_kantong_bonus_bebas.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json, copy, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_jual_baru, uji_jual_nego, uji_rak_inkremental, uji_cache_chip_literan, uji_wadah_bernama  # noqa: E402
JSC = uji_jual_nego.JSC
# HET (het-jual-logika) membaca kelas merek & harga katalog — modulnya ikut (sekali, di belakang)
_HET = ['baru/js/layar/het-logika.js', 'baru/js/layar/kelas-merek-logika.js', 'baru/js/layar/harga-logika.js', 'baru/js/layar/varian-logika.js', 'baru/js/layar/stok-hpp-logika.js', 'baru/js/layar/het-jual-logika.js']
MODUL = uji_jual_nego.MODUL + [m for m in _HET if m not in uji_jual_nego.MODUL]
MODUL = bundel_baru.lengkapi(MODUL + [m for m in ['baru/js/layar/riwayat-logika.js'] if m not in MODUL])   # Riwayat (A3) + modul ikutan otomatis (karcis → uang-logika)

# KOTAK A = kotak pasir uji_jual_baru + kantong kemasan Kembang 10 kg (40 lembar dibeli Rp72.000 → Rp1.800/lembar, ANGKA CONTOH) + harga jual Kembang 10 kg
# Rp3.000 & paper bag 10 L Rp1.000 per lembar. Buku lain: Kembang 5 kg 90 lembar (Rp1.125), Putri Agri 5 kg 20 (tanpa harga beli), paper bag 5/10 L 100 lembar,
# karung bekas 1.000 lembar. Literan Angsa Rp13.500/L, karung Angsa 50 kg Rp690.000, kemasan Kembang 5 kg Rp72.000 (modal 66.000, sisa 37).
KOTAK_A = copy.deepcopy(uji_jual_baru.KOTAK)
KOTAK_A['stokBahanKemasan'].append({'id': 'k4', 'tanggal': '2026-09-03', 'jenis': '10kg_kembang', 'tipe': 'beli', 'jumlah': 40, 'hargaTotal': 72000})
KOTAK_A['hargaWadah'] += [{'id': '10kg_kembang', 'jenis': '10kg_kembang', 'harga': 3000, 'tanggal': '2026-09-10'},
                          {'id': 'paperbag10l', 'jenis': 'paperbag10l', 'harga': 1000, 'tanggal': '2026-09-10'}]
# KOTAK W = kotak pasir uji_rak_inkremental: wadah literan IR64 Apex (NG 30 kg + Kumala 20 kg, Rp12.000/L), kantong gabungan lama Kembang/BMW 5 kg 30 lembar
KOTAK_W = uji_rak_inkremental.KOTAK

PEMBUKA = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 600) : '')); }
var J = function (x) { return JSON.stringify(x); };
var OWN = keadaanAkun('owner@tokoberasmiqbal.web.app', 'uid-owner', null);
var BEN = keadaanAkun('ben.contoh@tokoberasmiqbal.web.app', 'uid-ben', { uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true });
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
pasok('aksesAkun', [{ id: 'uid-ben', uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true }]);
setelSumber('cadangan', 'kotak pasir');
var hak = function (akun) { return Object.assign({}, (ssAtur('peran').hak || {})[akun.peran] || {}, { jatahNego: ngJatah(akun) }); };   // = app.js setelSumberHak
var kirim = function (akun, dok) { return periksaKiriman(akun, (dok || []).map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; }), [], hak(akun), new Date(Date.now())); };
var s;
function terap(p) { s = Object.assign({}, s, p || {}); sinkronKeranjang(s); return p; }
function baru(akun) { s = keadaanAwal(); s.sekarang = new Date(Date.now()); if (akun) { s.negoAkun = akun; s.negoHak = 'owner'; s.negoBisaMinta = true; } sinkronKeranjang(s); }
function chip(jalur, kunci, berat) { return susunRak(s)[jalur].filter(function (c) { return c.kunci === kunci && (!berat || c.berat === berat); })[0]; }
function masuk(jalur, kunci, n, berat) { terap(masukkan(Object.assign({}, s, { pilih: chip(jalur, kunci, berat) }), n)); return s.keranjang[s.keranjang.length - 1]; }
function baris(id) { return s.keranjang.filter(function (b) { return b.id === id; })[0]; }
var dokP = function (n) { return ((n && n.dokumen) || []).filter(function (x) { return x.koleksi === 'penjualan'; }).map(function (x) { return x.data; }); };
var dokId = function (n, id) { return ((n && n.dokumen) || []).filter(function (x) { return x.koleksi !== 'penjualan' && x.data && x.data.id === id; })[0]; };   // dokumen kantong (id nota + 1)
"""

SKENARIO_A = PEMBUKA + r"""
var nId = 9000; var W = { tanggal: '2026-10-07', jam: '10:00', kini: '2026-10-07T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
// ================= K · KANTONG LITERAN =================
baru(null);
var bL = masuk('literan', 'Angsa', 7); var tL = bL.trx; var modalL = tL.hppTotalSaatJual - tL.biayaKemasanLiteran;
ok('K1: literan 7 L TANPA memilih = aturan lama persis: 1 paper bag 10 L (Rp395 dari buku) gratis di HPP, tanpa jejak pilihan, uang 7 × 13.500',
  tL.kemasanLiteran === 'paperbag10l' && tL.jumlahKemasanLiteranDipakai === 1 && tL.biayaKemasanLiteran === 395 && !('kantongPilih' in tL) && !('kantongDipilih' in tL) && tL.hargaTotal === 94500, J(tL));
var P = pilihanKantongBaris(s, bL.id); var pj = function (j) { return P.filter(function (x) { return x.jenis === j; })[0]; };
ok('K2: pilihan = paper bag 5 & 10 L + karung bekas (selalu) + kantong kemasan SEMUA merek yang bukunya berisi (Kembang 5 & 10 kg, Putri Agri 5 kg); buku kosong tidak tampil',
  pj('paperbag5l') && pj('paperbag10l') && pj('karungbekas') && pj('5kg_kembang') && pj('10kg_kembang') && pj('5kg_putriagri') && !pj('20kg_kembang') && !pj('10kg_bmw'), J(P.map(function (x) { return x.jenis; })));
ok('K2: tiap pilihan membawa sisa buku (paper bag & karung bekas tidak dibatasi = null), modal per lembar (Putri Agri belum pernah dibeli = null), harga jual katalog (0 = belum disetel)',
  pj('10kg_kembang').sisa === 40 && pj('10kg_kembang').modal === 1800 && pj('5kg_putriagri').modal === null && pj('paperbag10l').sisa === null && pj('karungbekas').sisa === null
  && pj('10kg_kembang').harga === 3000 && pj('paperbag5l').harga === 0 && pj('10kg_kembang').label === 'Kantong Kembang 10 kg', J([pj('10kg_kembang'), pj('paperbag10l'), pj('5kg_putriagri')]));
var rakSebelum = susunRak(s);
var rG = pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 2, dijual: false }); terap(rG); var tG = baris(bL.id).trx;
ok('K3: GRATIS 2 × Kantong Kembang 10 kg → melekat di baris literan (jenis, 2 lembar, biaya 2 × 1.800 masuk HPP), uang TETAP 94.500, tanda kantongDipilih, kabar menyebutnya',
  tG.kemasanLiteran === '10kg_kembang' && tG.jumlahKemasanLiteranDipakai === 2 && tG.biayaKemasanLiteran === 3600 && tG.hppTotalSaatJual === modalL + 3600 && tG.hargaTotal === 94500
  && tG.kantongDipilih === true && J(tG.kantongPilih) === J({ jenis: '10kg_kembang', lembar: 2, dijual: false }) && s.keranjang.length === 1 && /GRATIS/.test(rG.kabar), J(rG));
ok('K4: kantong pilihan MEMEGANG bukunya: chip Wadah Kembang 10 kg tinggal 38 (susun penuh = susun lanjutan); pilihan untuk baris itu sendiri tetap 40',
  chip('wadah', '10kg_kembang').sisa === 38 && susunRakLanjut(s, rakSebelum).wadah.filter(function (c) { return c.kunci === '10kg_kembang'; })[0].sisa === 38
  && pilihanKantongBaris(s, bL.id).filter(function (x) { return x.jenis === '10kg_kembang'; })[0].sisa === 40, J(susunRakLanjut(s, rakSebelum).wadah));
var r5 = pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 41, dijual: false });
ok('K5: 41 lembar padahal buku 40 → DITOLAK, baris tidak berubah', !r5.keranjang && /yang ada di buku 40 lembar, diminta 41/.test(r5.kabar || '') && r5.kabarAwas, J(r5));
var r5b = pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 1.5, dijual: false });
ok('K5: lembar pecahan → ditolak "1, 2, 3, … lembar"', !r5b.keranjang && /1, 2, 3/.test(r5b.kabar || ''), J(r5b));
var n6 = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); var d6 = dokP(n6)[0]; var k6 = dokId(n6, d6.id + 1);
ok('K6: nota: baris literan menulis kantong Kembang 10 kg × 2 + jejak kantongDipilih, tanpa kolom layar; buku yang dipotong = stokBahanKemasan (pakai id+1), bukan stokBahanLiteran',
  d6.kemasanLiteran === '10kg_kembang' && d6.jumlahKemasanLiteranDipakai === 2 && d6.kantongDipilih === true && !('kantongPilih' in d6) && !('kantongUntuk' in d6)
  && k6 && k6.koleksi === 'stokBahanKemasan' && k6.data.tipe === 'pakai' && k6.data.jenis === '10kg_kembang' && k6.data.jumlah === 2 && /dipilih kasir/.test(k6.data.catatan)
  && !n6.dokumen.some(function (x) { return x.koleksi === 'stokBahanLiteran'; }) && /1 barang/.test(n6.ringkas) && /2 kantong pilihan gratis/.test(n6.ringkas), J(n6.dokumen));
terapkanKeCache(n6.dokumen);
ok('K6: sesudah nota tercatat, buku Kantong Kembang 10 kg (mesin beku) = 38 lembar', hitungStokBahanKemasan()['10kg_kembang'].sisaPcs === 38, J(hitungStokBahanKemasan()['10kg_kembang']));
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
baru(null); bL = masuk('literan', 'Angsa', 7);
var nOto = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); var dOto = dokP(nOto)[0]; var kOto = dokId(nOto, dOto.id + 1);
ok('K6: tanpa memilih → dokumen kantong PERSIS lama: stokBahanLiteran paper bag 10 L × 1 "Otomatis dari penjualan literan", tanpa kantongDipilih',
  kOto && kOto.koleksi === 'stokBahanLiteran' && kOto.data.jenis === 'paperbag10l' && kOto.data.jumlah === 1 && /^Otomatis dari penjualan literan id /.test(kOto.data.catatan) && !('kantongDipilih' in dOto), J(nOto.dokumen));
var r7 = pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 1, dijual: true }); terap(r7); var tL7 = baris(bL.id).trx; var bW = s.keranjang[1];
ok('K7: DIJUAL 1 lembar → baris WADAH sendiri tepat di bawah literan (harga katalog 3.000, modal 1.800 di HPP-nya, terikat ke literannya); literan TANPA kantong (biaya 0, HPP = modal beras)',
  s.keranjang.length === 2 && bW.trx.jenis === 'wadah' && bW.trx.jenisWadah === '10kg_kembang' && bW.trx.hargaTotal === 3000 && bW.trx.hppTotalSaatJual === 1800 && bW.trx.kantongUntuk === bL.id
  && !tL7.kemasanLiteran && tL7.biayaKemasanLiteran === 0 && tL7.hppTotalSaatJual === modalL && !tL7.kantongDipilih && tL7.kantongPilih.dijual === true && /DIJUAL/.test(r7.kabar), J(s.keranjang));
var n7 = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); var d7 = dokP(n7);
ok('K7: nota: baris wadah = omzet 3.000 + buku Kembang 10 kg dipotong 1 (pakai id+1, stokBahanKemasan); literan tanpa dokumen kantong; kolom ikatan tidak ditulis',
  d7.length === 2 && d7[1].jenis === 'wadah' && d7[1].hargaTotal === 3000 && dokId(n7, d7[1].id + 1).koleksi === 'stokBahanKemasan' && dokId(n7, d7[1].id + 1).data.jumlah === 1 && !dokId(n7, d7[0].id + 1)
  && !('kantongUntuk' in d7[1]) && !('kantongPilih' in d7[0]) && /1 lembar wadah dijual/.test(n7.ringkas), J(n7.dokumen));
var r8 = pasangKantong(s, bL.id, { jenis: '5kg_kembang', lembar: 1, dijual: false }); terap(r8);
ok('K8: dijual → gratis kantong lain: baris wadah lama DIBUANG, literan membawa Kembang 5 kg gratis (modal 1.125)', s.keranjang.length === 1 && baris(bL.id).trx.kemasanLiteran === '5kg_kembang' && baris(bL.id).trx.biayaKemasanLiteran === 1125, J(s.keranjang));
terap(pasangKantong(s, bL.id, null));
ok('K8: kembali OTOMATIS → paper bag 10 L aturan lama, tanpa jejak pilihan', baris(bL.id).trx.kemasanLiteran === 'paperbag10l' && !('kantongPilih' in baris(bL.id).trx) && !('kantongDipilih' in baris(bL.id).trx), J(baris(bL.id).trx));
terap(pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 1, dijual: true })); var idW = s.keranjang[1].id;
terap(hapusBaris(s, bL.id));
ok('K9: baris literan dihapus → kantong DIJUAL ikatannya ikut terhapus', s.keranjang.length === 0, J(s.keranjang));
bL = masuk('literan', 'Angsa', 7); terap(pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 1, dijual: true })); idW = s.keranjang[1].id;
terap(ubahJumlahBaris(s, idW, 1)); terap(gantiPelanggan(s, 'Pembeli Contoh'));
ok('K9: kantong DIJUAL tetap terikat ke literannya sesudah lembarnya ditambah & pembeli diganti (baris dibangun ulang) — hapus literan tetap membawanya pergi',
  baris(idW).trx.jumlahUnit === 2 && baris(idW).trx.kantongUntuk === bL.id && hapusBaris(s, bL.id).keranjang.length === 0, J(s.keranjang));
baru(null); bL = masuk('literan', 'Angsa', 7); terap(pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 1, dijual: true })); idW = s.keranjang[1].id;
terap(ubahJumlahBaris(s, idW, 2)); var kt9 = teksKantongBaris(baris(bL.id).trx); var r9u = pasangKantong(s, bL.id, baris(bL.id).trx.kantongPilih);
ok('K9: lembar kantong DIJUAL ditambah di baris wadahnya (1 → 3) → tombol kantong literannya menyebut 3 lembar; lembar Kantong dibuka lalu PAKAI lagi tidak mengembalikannya ke 1',
  baris(idW).trx.jumlahUnit === 3 && baris(bL.id).trx.kantongPilih.lembar === 3 && kt9.pil === '✓ kantong dijual · 3 × Kantong Kembang 10 kg' && r9u.keranjang && r9u.keranjang[1].trx.jumlahUnit === 3, J([s.keranjang, kt9]));
terap(ubahJumlahBaris(s, idW, -1));
ok('K9: lembar kantong dijual dikurangi (3 → 2) → pilihan kantong literannya ikut 2', baris(idW).trx.jumlahUnit === 2 && baris(bL.id).trx.kantongPilih.lembar === 2, J(s.keranjang));
terap({ keranjang: [], pelanggan: '' });
bL = masuk('literan', 'Angsa', 7); terap(pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 1, dijual: true })); idW = s.keranjang[1].id;
terap(hapusBaris(s, idW)); terap(ubahJumlahBaris(s, bL.id, 1));
ok('K9: baris kantong dijual dihapus sendiri → literannya jadi TANPA kantong (tidak diam-diam kembali ke kantong gratis), tetap begitu sesudah jumlahnya diubah',
  s.keranjang.length === 1 && !baris(bL.id).trx.kemasanLiteran && baris(bL.id).trx.kantongPilih.jenis === '' && baris(bL.id).trx.jumlah === 8, J(s.keranjang));
terap(pasangKantong(s, bL.id, { jenis: '' })); var n10 = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W);
ok('K10: "tanpa kantong" (pembeli bawa wadah) → tanpa kantong, tanpa dokumen kantong', !baris(bL.id).trx.kemasanLiteran && n10.dokumen.length === 1, J(n10.dokumen));
var r11 = pasangKantong(s, bL.id, { jenis: 'paperbag10l', lembar: 101, dijual: true }); var r11b = pasangKantong(s, bL.id, { jenis: 'paperbag10l', lembar: 101, dijual: false });
ok('K11: paper bag DIJUAL dibatasi bukunya seperti jalur Wadah (101 > 100 ditolak); GRATIS tidak (aturan lama: paper bag tidak pernah dibatasi)',
  !r11.keranjang && /yang ada di buku 100 lembar/.test(r11.kabar || '') && r11b.keranjang && r11b.keranjang[0].trx.jumlahKemasanLiteranDipakai === 101, J([r11, r11b.kabar]));
var pjK = function (id, j) { return pilihanKantongBaris(s, id).filter(function (x) { return x.jenis === j; })[0]; };
ok('K11: lembar Kantong menyebut batas yang SAMA dengan yang ditegakkan: paper bag Dijual "buku 100 lembar" (Gratis tetap "tidak dibatasi buku"); karung bekas tidak dibatasi di dua cara; kantong kemasan sama di dua cara',
  teksSisaKantong(pjK(bL.id, 'paperbag10l'), true) === 'buku 100 lembar' && teksSisaKantong(pjK(bL.id, 'paperbag10l'), false) === 'tidak dibatasi buku' && pjK(bL.id, 'paperbag10l').sisaDijual === 100
  && teksSisaKantong(pjK(bL.id, 'karungbekas'), true) === 'tidak dibatasi buku' && teksSisaKantong(pjK(bL.id, '10kg_kembang'), true) === 'buku 40 lembar' && teksSisaKantong(pjK(bL.id, '10kg_kembang'), false) === 'buku 40 lembar',
  J(pilihanKantongBaris(s, bL.id).map(function (x) { return [x.jenis, x.sisa, x.sisaDijual]; })));
var bL11 = masuk('literan', 'Angsa', 6); terap(pasangKantong(s, bL11.id, { jenis: 'paperbag10l', lembar: 3, dijual: true })); var r11c = pasangKantong(s, bL.id, { jenis: 'paperbag10l', lembar: 98, dijual: true });
ok('K11: paper bag DIJUAL yang dipegang baris lain (3 lembar) ikut mengurangi: lembar Kantong "buku 97 lembar" = batas PAKAI (98 ditolak)',
  s.keranjang.length === 3 && teksSisaKantong(pjK(bL.id, 'paperbag10l'), true) === 'buku 97 lembar' && !r11c.keranjang && /yang ada di buku 97 lembar/.test(r11c.kabar || ''), J([pjK(bL.id, 'paperbag10l'), r11c]));
terap(hapusBaris(s, bL11.id));
var r12 = pasangKantong(s, bL.id, { jenis: 'paperbag5l', lembar: 1, dijual: true });
ok('K12: dijual tanpa harga jual (paper bag 5 L) → ditolak, kalimat menyebut jalan keluarnya', !r12.keranjang && /belum punya harga jual/.test(r12.kabar || '') && /gratis/.test(r12.kabar || ''), J(r12));
terap(pasangKantong(s, bL.id, { jenis: '10kg_kembang', lembar: 2, dijual: false }));
terapkanKeCache([{ koleksi: 'stokBahanKemasan', data: { id: 'kx', tanggal: '2026-10-07', jenis: '10kg_kembang', tipe: 'pakai', jumlah: 39, hargaTotal: 0 } }]);
var t13 = periksaStokKeranjang(s);
ok('K13: buku kantong turun di perangkat lain (tinggal 1) → mencatat DITAHAN: kantong pilihan 2 lembar melebihi buku', /Kantong Kembang 10 kg \(2 lembar\) melebihi buku kantong 1 lembar/.test(t13), t13);
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });

// ================= U · ULANGI NOTA YANG KANTONGNYA DIJUAL (tinjauan: dulu kantong otomatis + kantong lepas = dua kantong terpotong) =================
var bukuNota = function (n) { return n.dokumen.filter(function (x) { return x.koleksi !== 'penjualan'; }).map(function (x) { return x.koleksi + ':' + x.data.jenis + '×' + x.data.jumlah; }); };
baru(null); var bU = masuk('literan', 'Angsa', 7); terap(pasangKantong(s, bU.id, { jenis: '10kg_kembang', lembar: 2, dijual: true }));
var nU1 = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); var dU1 = dokP(nU1);
var rU1 = ulangiBarisNota(keadaanAwal(), susunRak(s), { baris: dU1, tanggal: '2026-10-07' }); var kU = rU1.keranjang || [];
ok('U1: ulangi nota literan 7 L + 2 kantong Kembang 10 kg DIJUAL → pasangan yang sama: literan tanpa kantong (pilihan "dijual 2 lembar") + baris wadah 2 lembar terikat ke literannya',
  kU.length === 2 && kU[0].trx.jenis === 'literan' && !kU[0].trx.kemasanLiteran && kU[0].trx.kantongPilih && kU[0].trx.kantongPilih.dijual === true && kU[0].trx.kantongPilih.lembar === 2
  && kU[1].trx.jenis === 'wadah' && kU[1].trx.jenisWadah === '10kg_kembang' && kU[1].trx.jumlahUnit === 2 && kU[1].trx.kantongUntuk === kU[0].id && !rU1.kabarAwas, J(rU1));
terap({ keranjang: kU, urutBaris: rU1.urutBaris }); var nU2 = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W);
ok('U1: nota ulangan memotong buku kantong PERSIS seperti nota aslinya (Kembang 10 kg × 2 saja, tanpa paper bag otomatis)',
  J(bukuNota(nU1)) === J(['stokBahanKemasan:10kg_kembang×2']) && J(bukuNota(nU2)) === J(bukuNota(nU1)), J([bukuNota(nU1), bukuNota(nU2)]));
terapkanKeCache([{ koleksi: 'hargaWadah', data: { id: '10kg_kembang', jenis: '10kg_kembang', harga: 0, tanggal: '2026-10-07' } }]);
var rU2 = ulangiBarisNota(keadaanAwal(), susunRak(keadaanAwal()), { baris: dU1, tanggal: '2026-10-07' }); var kU2 = rU2.keranjang || [];
ok('U2: kantong dijual tidak bisa diulang (harga jualnya dicabut) → literan diulang TANPA kantong, kantongnya disebut dilewati beserta sebabnya (bukan diam-diam kantong gratis otomatis)',
  kU2.length === 1 && !kU2[0].trx.kemasanLiteran && kU2[0].trx.kantongPilih && kU2[0].trx.kantongPilih.jenis === '' && rU2.kabarAwas && /dilewati: .*belum punya harga jual.*tanpa kantong/.test(rU2.kabar || ''), J(rU2));
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
var rU3 = ulangiBarisNota(keadaanAwal(), susunRak(keadaanAwal()), { baris: [Object.assign({}, dU1[0], { merkSumber: 'Merek Hilang', dariWadah: 'Merek Hilang', namaProduk: 'Merek Hilang' }), dU1[1]], tanggal: '2026-10-07' });
ok('U3: literannya tidak ada di rak → kantong dijualnya ikut dilewati (tidak diulang sendirian), keduanya disebut', !rU3.keranjang && /Merek Hilang 7 L \(tidak ada di rak/.test(rU3.kabar || '') && /kantong untuk literan yang dilewati/.test(rU3.kabar || ''), J(rU3));
baru(null); masuk('literan', 'Angsa', 7); masuk('wadah', '10kg_kembang', 1); var dU4 = dokP(susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W));
var kU4 = (ulangiBarisNota(keadaanAwal(), susunRak(keadaanAwal()), { baris: dU4, tanggal: '2026-10-07' }).keranjang) || [];
ok('U4: literan BERKANTONG otomatis + kantong yang dibeli terpisah → tetap dua barang lepas (literan paper bag 10 L otomatis, kantong tanpa ikatan)',
  kU4.length === 2 && kU4[0].trx.kemasanLiteran === 'paperbag10l' && !('kantongPilih' in kU4[0].trx) && kU4[1].trx.jenis === 'wadah' && !kU4[1].trx.kantongUntuk, J(kU4));

// ================= L · KALIMAT BARIS KERANJANG (A2: tombol & rincian di layar) =================
baru(null); var bL1 = masuk('literan', 'Angsa', 7); var bL2 = masuk('literan', 'Angsa', 3);
var kt = function () { return teksKantongBaris(baris(bL1.id).trx); }; var kAuto = kt();
terap(pasangKantong(s, bL1.id, { jenis: '10kg_kembang', lembar: 2, dijual: false })); var kG = kt();
terap(pasangKantong(s, bL1.id, { jenis: '10kg_kembang', lembar: 1, dijual: true })); var kJ = kt();
terap(pasangKantong(s, bL1.id, { jenis: '' })); var kT = kt();
ok('L1: kalimat kantong baris literan: otomatis · gratis pilihan · dijual (baris wadahnya yang menagih) · tanpa kantong · di bawah 5 L "pilih kantong"; bukan literan = null',
  kAuto.pil === 'kantong otomatis · 1 × Paper bag 10 liter' && !kAuto.pilih && kAuto.ket === ' · 1 × Paper bag 10 liter gratis' && kG.pil === '✓ 2 × Kantong Kembang 10 kg gratis' && kG.pilih
  && kJ.pil === '✓ kantong dijual · 1 × Kantong Kembang 10 kg' && kJ.ket === '' && kT.pil === '✓ tanpa kantong' && teksKantongBaris(baris(bL2.id).trx).pil === 'pilih kantong' && teksKantongBaris({ jenis: 'karung' }) === null, J([kAuto, kG, kJ, kT]));
terap(setelBonus(s, bL1.id, 2, 'L')); var bK1 = masuk('kemasan', 'Kembang|5', 10); terap(setelBonus(s, bK1.id, 3, 'unit')); var bG1 = masuk('karung', 'Angsa', 2, 50); terap(setelBonus(s, bG1.id, 5, 'L'));
ok('L2: kalimat bonus di rincian baris: "+2 L gratis (stok 9 L)", kemasan "+3 kemasan gratis (stok 13 kemasan)", karung "+5 L gratis (stok 2 karung + 4,1 kg)"; tanpa bonus = ""',
  teksBonusBaris(baris(bL1.id).trx) === ' · bonus +2 L gratis (stok 9 L)' && teksBonusBaris(baris(bK1.id).trx) === ' · bonus +3 kemasan gratis (stok 13 kemasan)'
  && teksBonusBaris(baris(bG1.id).trx) === ' · bonus +5 L gratis (stok 2 karung + 4,1 kg)' && teksBonusBaris(baris(bL2.id).trx) === '', J([teksBonusBaris(baris(bL1.id).trx), teksBonusBaris(baris(bK1.id).trx), teksBonusBaris(baris(bG1.id).trx)]));

// ================= B · BONUS BEBAS =================
baru(null);
var bK = masuk('kemasan', 'Kembang|5', 10); terap(setelBonus(s, bK.id, 3, 'unit')); var tK = baris(bK.id).trx;
ok('B1: kemasan bonus BEBAS +3 (dulu cuma +1): stok & modal 13 unit, uang tetap 10 × 72.000, bonus owner', tK.bonusUnit === 3 && tK.jumlahUnit === 13 && tK.totalKg === 65 && tK.hppTotalSaatJual === 13 * 66000 && tK.hargaTotal === 720000 && tK.bonusStatus === 'owner', J(tK));
ok('B1: ketuk cepat "+1 bonus" (toggleBonus) di baris berbonus +3 → bonus dilepas', !('bonusUnit' in toggleBonus(s, bK.id).keranjang[0].trx), J(toggleBonus(s, bK.id)));
var bA = masuk('literan', 'Angsa', 10); var rasio = bA.trx.rasioPakai; var hppL = function (L) { return chip('literan', 'Angsa').hppPerKg * Math.round(L * rasio * 1000) / 1000; };
terap(setelBonus(s, bA.id, 2, 'L')); var tA = baris(bA.id).trx;
ok('B2: literan bonus +2 L: jumlahLiter fisik 12, kg 12 × berat 1 L, uang tetap 10 × 13.500, kantong otomatis dari liter FISIK (12 L → paper bag 10 L)',
  tA.bonusLiter === 2 && tA.jumlahLiter === 12 && tA.totalKg === Math.round(12 * rasio * 1000) / 1000 && tA.hargaTotal === 135000 && tA.jumlah === 10 && tA.kemasanLiteran === 'paperbag10l', J(tA));
terap(setelBonus(s, bA.id, 3, 'L')); tA = baris(bA.id).trx;
ok('B2: +3 L → 13 L fisik → kantong otomatis jadi karung bekas (aturan lama dibaca dari liter fisik)', tA.jumlahLiter === 13 && tA.kemasanLiteran === 'karungbekas' && tA.hargaTotal === 135000, J(tA));
var bG = masuk('karung', 'Angsa', 2, 50); terap(setelBonus(s, bG.id, 1, 'karung')); var tG2 = baris(bG.id).trx;
ok('B3: karung bonus +1 KARUNG: jumlahKarung 3 (fisik), 150 kg keluar, uang 2 × 690.000', tG2.bonusKarung === 1 && tG2.jumlahKarung === 3 && tG2.totalKg === 150 && tG2.hargaTotal === 1380000 && tG2.jumlah === 2, J(tG2));
terap(setelBonus(s, bG.id, 5, 'L')); tG2 = baris(bG.id).trx; var kgB = Math.round(5 * rasio * 1000) / 1000;
ok('B4: karung bonus +5 LITER (kasir pilih liter): 2 karung + 5 L × berat 1 L dari merek yang sama di atas berat karungnya, bonus karung lepas, uang tetap',
  tG2.bonusLiter === 5 && !tG2.bonusKarung && tG2.jumlahKarung === 2 && tG2.bonusKg === kgB && tG2.totalKg === Math.round((100 + kgB) * 1000) / 1000 && tG2.hargaTotal === 1380000, J(tG2));
var v1 = setelBonus(s, bK.id, 1.5, 'unit'), v2 = setelBonus(s, bG.id, 0.3, 'karung'), v3 = setelBonus(s, bA.id, 0.05, 'L'), v4 = setelBonus(s, bA.id, -1, 'L');
ok('B5: banyak bonus yang tidak sah ditolak: kemasan pecahan · karung bukan kelipatan ½ · liter < 0,1 · minus',
  !v1.keranjang && /per unit/.test(v1.kabar) && !v2.keranjang && /setengah/.test(v2.kabar) && !v3.keranjang && /0,1 L/.test(v3.kabar) && !v4.keranjang && /minus/.test(v4.kabar), J([v1, v2, v3, v4]));
terap(setelBonus(s, bA.id, 0, 'L'));
ok('B7: bonus 0 = dilepas: kolom bonus bersih, liter fisik kembali 10', !('bonusLiter' in baris(bA.id).trx) && baris(bA.id).trx.jumlahLiter === 10 && !baris(bA.id).trx.bonusStatus, J(baris(bA.id).trx));
baru(null); var bK6 = masuk('kemasan', 'Kembang|5', 36); var v6 = setelBonus(s, bK6.id, 2, 'unit');
ok('B6: stok kemasan 37, 36 dibayar + bonus 2 → ditolak "Bonus butuh 2 unit lagi"', !v6.keranjang && /Bonus butuh 2 unit lagi/.test(v6.kabar), v6.kabar);
var nApex = chip('karung', 'IR64 Apex', 50).sisa; var bAx = masuk('karung', 'IR64 Apex', nApex, 50); var v6b = setelBonus(s, bAx.id, 5, 'L');
ok('B6: karung Apex habis dibayar (semua sisanya) + bonus 5 L → ditolak, kekurangannya disebut dalam kg', !v6b.keranjang && /Bonus butuh [\d,]+ kg \(5 L\) lagi dari stok/.test(v6b.kabar), v6b.kabar);
baru(null); var bA8 = masuk('literan', 'Angsa', 850); terap(setelBonus(s, bA8.id, 3, 'L')); var u8 = ubahJumlahBaris(s, bA8.id, 1);
ok('B8: literan 850 + 3 L bonus (853 ≤ 853,6) boleh; +1 L dibayar → 854 > 853,6 DITOLAK, kalimat menyebut termasuk bonus', baris(bA8.id).trx.bonusLiter === 3 && !u8.keranjang && /termasuk bonus/.test(u8.kabar), J([baris(bA8.id).trx.jumlahLiter, u8]));
baru(null); bA = masuk('literan', 'Angsa', 10); terap(setelBonus(s, bA.id, 2, 'L')); bG = masuk('karung', 'Angsa', 2, 50); terap(setelBonus(s, bG.id, 1, 'karung'));
var n9 = susunNotaDokumen(Object.assign({}, s, { uang: 2e6 }), W); var d9 = dokP(n9);
ok('B9: nota: literan jumlahLiter 12 + bonusLiter 2, karung jumlahKarung 3 + bonusKarung 1; uang hanya yang dibayar; kabar menyebut bonusnya',
  d9[0].jumlahLiter === 12 && d9[0].bonusLiter === 2 && d9[0].hargaTotal - (d9[0].pembulatan || 0) === 135000 && d9[1].jumlahKarung === 3 && d9[1].bonusKarung === 1 && d9[1].hargaTotal - (d9[1].pembulatan || 0) === 1380000
  && /bonus gratis: Angsa literan \+2 L, Angsa 50 kg \+1 karung/.test(n9.ringkas), J([d9, n9.ringkas]));
ok('B16: HET membaca kg yang DIBAYAR: literan 10 L (bukan 12), karung 2 × 50 kg (bukan 3)', Math.abs(hjNilaiBaris(d9[0]).kg - 10 * rasio) < 0.001 && hjNilaiBaris(d9[1]).kg === 100, J([hjNilaiBaris(d9[0]), hjNilaiBaris(d9[1])]));
var nU = { baris: d9 }; var rU = ulangiBarisNota(keadaanAwal(), susunRak(s), nU);
ok('B10: ulangi nota: yang diulang jumlah yang DIBAYAR (10 L, 2 karung), bonus tidak ikut', rU.keranjang && rU.keranjang[0].trx.jumlah === 10 && !rU.keranjang[0].trx.bonusLiter && rU.keranjang[1].trx.jumlah === 2 && rU.keranjang[1].trx.jumlahKarung === 2, J(rU));
ok('B13: bonusBaris (satu rumus layar & penjaga): kemasan 13−3 · literan 12−2 · karung 3−1 · karung + 5 L = pecahan karung (kg bonus ÷ kg per karung)',
  J(bonusBaris({ jenis: 'kemasan', jumlahUnit: 13, bonusUnit: 3 })) === J({ bayar: 10, bonus: 3 }) && J(bonusBaris({ jenis: 'literan', jumlahLiter: 12, bonusLiter: 2 })) === J({ bayar: 10, bonus: 2 })
  && J(bonusBaris({ jenis: 'karung', jumlahKarung: 3, bonusKarung: 1, totalKg: 150 })) === J({ bayar: 2, bonus: 1 }) && bonusBaris({ jenis: 'karung', jumlahKarung: 2, bonusLiter: 5, bonusKg: 4.1, totalKg: 104.1 }).bayar === 2
  && Math.abs(bonusBaris({ jenis: 'karung', jumlahKarung: 2, bonusLiter: 5, bonusKg: 4.1, totalKg: 104.1 }).bonus - 0.082) < 1e-9, J(bonusBaris({ jenis: 'karung', jumlahKarung: 2, bonusLiter: 5, bonusKg: 4.1, totalKg: 104.1 })));
ok('B18: struk menggabung satu takaran wadah: bonus liter & nilai bonus pecahan per merek ikut dijumlah', J(gabungTakaran([{ takaranId: 't', jumlahLiter: 6, bonusLiter: 1.2, bonusNilai: 14400, hargaTotal: 1 }, { takaranId: 't', jumlahLiter: 6, bonusLiter: 0.8, bonusNilai: 9600, hargaTotal: 1 }]).map(function (p) { return [p.bonusLiter, p.bonusNilai]; })) === J([[2, 24000]]), '');

// ================= S · BONUS STAF (jatah nego) =================
baru(BEN); var bS = masuk('literan', 'Angsa', 20); var rS1 = setelBonus(s, bS.id, 1, 'L'); terap(rS1); var tS = baris(bS.id).trx;
ok('S1: Ben literan 20 L + 1 L bonus → dalam jatah 50 % (nilai bonus = katalog 1 L)', tS.bonusLiter === 1 && tS.bonusStatus === 'jatah' && tS.bonusJatah === 50 && tS.bonusNilai === 13500, J(rS1));
baru(BEN); bS = masuk('literan', 'Angsa', 10); var rS2 = setelBonus(s, bS.id, 2, 'L'); terap(rS2);
ok('S2: Ben literan 10 L + 2 L → lewat jatah → MINTA OWNER: baris TIDAK berubah, bonusMinta membawa banyak & satuan', !rS2.keranjang && s.bonusMinta && s.bonusMinta.n === 2 && s.bonusMinta.satuan === 'L' && !baris(bS.id).trx.bonusLiter && /\+2 L/.test(rS2.kabar), J(rS2));
var rM = susunMintaBonus(s, W); var dM = rM.dokumen && rM.dokumen[0].data;
ok('S3: permintaan = persetujuan nego + bonus 2 bersatuan L, diberikan 2 × 13.500; papan owner menghitung ulang "BONUS +2 L … + 2 L gratis = diberikan Rp27.000"; penjaga kiriman meloloskannya',
  dM && dM.bonus === 2 && dM.bonusSatuan === 'L' && dM.nominal === 27000 && /bonus \+2 L untuk 10 L/.test(dM.teks) && ngPeriksaMinta(dM).nominal === 27000 && /BONUS \+2 L/.test(ngPeriksaMinta(dM).teks) && /\+ 2 L gratis = diberikan Rp27\.000/.test(ngPeriksaMinta(dM).teks) && !kirim(BEN, rM.dokumen).tolak, J([dM, ngPeriksaMinta(dM)]));
var rMl = susunMintaBonus(Object.assign({}, s, { lembar: 'bonus', bonusId: bS.id }), W);
ok('S3: permintaan terkirim dari lembar Bonus → lembarnya ditutup (dari keranjang: lembar tidak disentuh)', rMl.patch && rMl.patch.lembar === null && rMl.patch.bonusId === null && !('lembar' in rM.patch), J([rMl.patch, rM.patch]));
terap(rM.patch); pasok('persetujuan', [Object.assign({}, dM, { status: 'disetujui', diputusPada: W.kini })]);
var rS3 = setelBonus(s, bS.id, 3, 'L');
ok('S4: persetujuan untuk +2 L TIDAK berlaku untuk +3 L (bonus harus sama)', !rS3.keranjang && rS3.bonusMinta && rS3.bonusMinta.n === 3, J(rS3));
terap(setelBonus(s, bS.id, 2, 'L')); tS = baris(bS.id).trx;
ok('S4: +2 L yang disetujui → dipasang: bonusStatus disetujui + bonusSetujuId', tS.bonusLiter === 2 && tS.bonusStatus === 'disetujui' && tS.bonusSetujuId === String(dM.id), J(tS));
var nS = susunNotaDokumen(Object.assign({}, s, { uang: 2e5 }), W);
ok('S5: nota Ben berbonus liter disetujui → penjaga kiriman MELOLOSKAN', !nS.tolak && !kirim(BEN, nS.dokumen).tolak, J(kirim(BEN, nS.dokumen)));
pasok('persetujuan', []);
var notaL = function (ubah) { return [{ koleksi: 'penjualan', data: Object.assign({ id: 1, trxId: 1, tanggal: '2026-10-07', jam: '10:00', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', namaProduk: 'Angsa',
  jumlahLiter: 21, bonusLiter: 1, totalKg: 17.22, hppTotalSaatJual: 21 * 10000, hargaAsliSatuan: 13500, hargaTotal: 20 * 13500, bonusStatus: 'jatah', bonusJatah: 50, bonusNilai: 13500 }, ubah || {}) }]; };
ok('S6: penjaga kiriman: literan 20 + 1 L bertanda jatah 50 dengan angka sah → LOLOS', !kirim(BEN, notaL()).tolak, J(kirim(BEN, notaL())));
ok('S6: literan berbonus TANPA tanda → MINTA OWNER; bonus dinaikkan diam-diam (20 + 4 L, angka dihitung ulang) → MINTA OWNER',
  kirim(BEN, notaL({ bonusStatus: undefined, bonusJatah: undefined })).tolak === KALIMAT_MINTA_OWNER && kirim(BEN, notaL({ jumlahLiter: 24, bonusLiter: 4, hppTotalSaatJual: 24 * 10000 })).tolak === KALIMAT_MINTA_OWNER, '');
var notaK = [{ koleksi: 'penjualan', data: { id: 2, trxId: 2, tanggal: '2026-10-07', jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 10, bonusLiter: 5, bonusKg: 4.1,
  totalKg: 504.1, hppTotalSaatJual: 504.1 * 12000, hargaAsliSatuan: 690000, hargaTotal: 6900000, bonusStatus: 'jatah', bonusJatah: 50, bonusNilai: 56580 } }];
ok('S6: karung + 5 L bertanda jatah: dihitung sebagai pecahan karung (kg bonus ÷ kg per karung) → LOLOS; tanpa tanda → MINTA OWNER',
  !kirim(BEN, notaK).tolak && kirim(BEN, [{ koleksi: 'penjualan', data: Object.assign({}, notaK[0].data, { bonusStatus: undefined }) }]).tolak === KALIMAT_MINTA_OWNER, J(kirim(BEN, notaK)));
var pc = function (id, hpp) { return { koleksi: 'penjualan', data: { id: id, trxId: 9, takaranId: 'T9', tanggal: '2026-10-07', jam: '10:00', caraBayar: 'Tunai', jenis: 'literan', dariWadah: 'Wadah Contoh', merkSumber: 'M' + id,
  jumlahLiter: 6, bonusLiter: 0.5, totalKg: 4.92, hppTotalSaatJual: hpp, hargaAsliSatuan: 12000, hargaTotal: 66000, bonusStatus: 'jatah', bonusJatah: 50, bonusNilai: 6000 } }; };
ok('S7: literan wadah campuran = SATU takaran: pecahan merek bermodal mahal sendirian lewat jatah, tapi takarannya utuh dalam jatah → LOLOS (dulu diputus per pecahan)',
  !kirim(BEN, [pc(31, 50000), pc(32, 66000)]).tolak && kirim(BEN, [pc(32, 66000)]).tolak === KALIMAT_MINTA_OWNER, J(kirim(BEN, [pc(31, 50000), pc(32, 66000)])));
baru(BEN); bS = masuk('karung', 'Angsa', 10, 50); var rS8 = setelBonus(s, bS.id, 5, 'L'); terap(rS8);
var nOk = susunNotaDokumen(Object.assign({}, s, { uang: 8e6 }), W); var kgS8 = baris(bS.id).trx.totalKg;
// modal pasti nota lebih mahal dari keranjang (di toko: karung FIFO yang keluar ternyata lebih baru) — ditiru dengan modal baris yang dinaikkan
var sMahal = Object.assign({}, s, { uang: 8e6, keranjang: s.keranjang.map(function (b) { return { id: b.id, trx: Object.assign({}, b.trx, { hppTotalSaatJual: Math.round(kgS8 * 13700) }) }; }) });
var nMahal = susunNotaDokumen(sMahal, W);
ok('S8: Ben karung 10 + 5 L dalam jatah; nota memutus ULANG bonus dengan modal pasti: modal sama → lolos; modal ternyata lebih tinggi (lewat jatah) → nota DITOLAK dengan sebabnya',
  baris(bS.id).trx.bonusStatus === 'jatah' && !nOk.tolak && /Bonus \+5 L untuk Angsa karung 50 kg lewat jatah saat dicatat/.test(nMahal.tolak || ''), J([rS8.kabar, nOk.tolak, nMahal.tolak]));
baru(BEN); bS = masuk('literan', 'Angsa', 20); terap(setelBonus(s, bS.id, 1, 'L')); var nL9 = susunNotaDokumen(Object.assign({}, s, { uang: 3e5 }), W);
pasok('penjualan', JSON.parse(J(KOTAK.penjualan)).concat(dokP(nOk).concat(dokP(nL9)).map(function (d) { return Object.assign({}, d, { oleh: 'Ben Contoh' }); })));
var bk = ngBuku('2026-10-07'); var bbK = bk.baris.filter(function (x) { return x.jenis === 'bonus' && /50 kg/.test(x.barang); })[0]; var bbL = bk.baris.filter(function (x) { return x.jenis === 'bonus' && /literan/.test(x.barang); })[0];
ok('S9: Buku Nego mendaftar bonus bebas dengan satuannya: Ben · Angsa 50 kg · +5 L · nilai 56.580 (pecahan karung) · jatah; Ben · Angsa literan (satu takaran) · +1 L · nilai 13.500',
  bbK && bbK.oleh === 'Ben Contoh' && bbK.jumlah === 5 && bbK.satuanBonus === 'L' && bbK.nilai === 56580 && bbK.status === 'bonusJatah' && bbL && bbL.jumlah === 1 && bbL.satuanBonus === 'L' && bbL.nilai === 13500
  && bk.baris.filter(function (x) { return x.jenis === 'bonus'; }).length === 2, J(bk.baris));
// ================= T · STRUK & RIWAYAT (A3) =================
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); }); pasok('persetujuan', []);
ok('T0: nama kantong di struk & Riwayat = nama di layar Jual untuk SEMUA jenis kantong (satu bentuk)', daftarJenisWadah().every(function (d) { return stNamaKantong(d.jenis) === d.label; }),
  J(daftarJenisWadah().filter(function (d) { return stNamaKantong(d.jenis) !== d.label; }).map(function (d) { return [d.label, stNamaKantong(d.jenis)]; })));
baru(null);
var bT1 = masuk('literan', 'Angsa', 10); terap(setelBonus(s, bT1.id, 2, 'L')); terap(pasangKantong(s, bT1.id, { jenis: '10kg_kembang', lembar: 1, dijual: false }));
var bT2 = masuk('karung', 'Angsa', 2, 50); terap(setelBonus(s, bT2.id, 1, 'karung'));
var bT3 = masuk('kemasan', 'Kembang|5', 3); terap(setelBonus(s, bT3.id, 2, 'unit'));
var bT4 = masuk('literan', 'Angsa', 6); terap(pasangKantong(s, bT4.id, { jenis: '5kg_kembang', lembar: 2, dijual: true }));
var bT5 = masuk('literan', 'Angsa', 7);
var nT = susunNotaDokumen(Object.assign({}, s, { uang: 3e6 }), W); terapkanKeCache(nT.dokumen);
var stT = susunStruk(notaDari({ trxId: nT.trxId }), stAtur(), { kertas: 80 }).teks;
ok('T1: struk literan berbonus: "10 L × 13.500" (yang DIBAYAR) + "+2 L bonus (gratis)" + "Kantong Kembang 10 kg (gratis)"', /10 L × 13\.500/.test(stT) && /\+2 L bonus \(gratis\)/.test(stT) && /Kantong Kembang 10 kg \(gratis\)/.test(stT), stT);
ok('T2: struk karung "2 karung × 690.000" + "+1 karung bonus (gratis)"; kemasan "3 karung × 72.000" + "+2 karung bonus (gratis)" (owner 15 Des: kata kemasan diganti karung; dulu jumlah fisik tanpa harga satuan)',
  /2 karung × 690\.000/.test(stT) && /\+1 karung bonus \(gratis\)/.test(stT) && /3 karung × 72\.000/.test(stT) && /\+2 karung bonus \(gratis\)/.test(stT) && !/kemasan/.test(stT), stT);
ok('T3: kantong DIJUAL = baris struk sendiri berharga ("Kantong Kembang 5 kg", 2 lembar × 2.000); kantong OTOMATIS (paper bag) tidak ditulis — struk bawaan tidak berubah; tepat 4 baris "(gratis)"',
  /Kantong Kembang 5 kg/.test(stT) && /2 lembar × 2\.000/.test(stT) && !/Paper bag/.test(stT) && (stT.match(/\(gratis\)/g) || []).length === 4, stT);
var gT = gabungTakaran(dokP(nT));
ok('T4: Riwayat menyebut bonus & kantong pilihan: literan "Angsa 12 L · +2 L bonus (gratis) · Kantong Kembang 10 kg (gratis)", karung "… × 3 · +1 karung bonus (gratis)"; literan otomatis tetap',
  rwTeksBaris(gT[0]) === 'Angsa 12 L · +2 L bonus (gratis) · Kantong Kembang 10 kg (gratis)' && rwTeksBaris(gT[1]) === 'Angsa karung 50 kg × 3 · +1 karung bonus (gratis)' && rwTeksBaris(gT[5]) === 'Angsa 7 L', J(gT.map(rwTeksBaris)));
ok('T5: karung + 5 L bonus di struk & Riwayat: "+5 L bonus (gratis)"', stBonus({ jenis: 'karung', jumlahKarung: 2, bonusLiter: 5, bonusKg: 4.1, totalKg: 104.1 }).teks === '+5 L bonus (gratis)' && stBonus({ jenis: 'karung', jumlahKarung: 2, bonusLiter: 5, bonusKg: 4.1, totalKg: 104.1 }).bayar === 2, '');

// ================= R · BATAL NOTA, RINCI / BATAL KARCIS, RETUR (A4) =================
var bukuK = function (j) { return hitungStokBahanKemasan()[j].sisaPcs; }; var bukuL = function (j) { return hitungStokBahanLiteran()[j].sisaPcs; };
var dT = dokP(nT); var k10 = bukuK('10kg_kembang'), k5 = bukuK('5kg_kembang'), pb10 = bukuL('paperbag10l'), kgA = hitungStokKarungPerMerk().Angsa.sisaKg, unK = chip('kemasan', 'Kembang|5').sisa;
var kgNota = dT.reduce(function (a, d) { return a + (d.jenis === 'karung' || d.jenis === 'literan' ? d.totalKg : 0); }, 0);
var RB = susunPembatalan({ trxId: nT.trxId, idPenjualan: nT.idPenjualan, piutangId: nT.piutangId, pesanan: null, retur: null }, 'uji', W);
var hK = RB.hapus.filter(function (x) { return x.koleksi === 'stokBahanKemasan'; }); var hL = RB.hapus.filter(function (x) { return x.koleksi === 'stokBahanLiteran'; });
ok('R1: batal nota: kantong pilihan gratis (Kembang 10 kg) & kantong dijual (Kembang 5 kg) dicabut dari stokBahanKemasan; paper bag otomatis dari stokBahanLiteran (seperti dulu)',
  hK.length === 2 && hL.length === 1 && hK.some(function (x) { return x.id === dT[0].id + 1; }), J(RB.hapus));
terapkanKeCache(RB.dokumen); terapkanKeCache(RB.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));
ok('R1: sesudah dibatalkan buku kantong pulih (Kembang 10 kg +1, 5 kg +2, paper bag 10 L +1) dan stok beras pulih TERMASUK bonus (liter, karung +1, kemasan +2)',
  bukuK('10kg_kembang') === k10 + 1 && bukuK('5kg_kembang') === k5 + 2 && bukuL('paperbag10l') === pb10 + 1 && Math.abs(hitungStokKarungPerMerk().Angsa.sisaKg - (kgA + kgNota)) < 0.01 && chip('kemasan', 'Kembang|5').sisa === unK + 5,
  J([bukuK('10kg_kembang'), k10, bukuK('5kg_kembang'), k5, bukuL('paperbag10l'), pb10, hitungStokKarungPerMerk().Angsa.sisaKg, kgA, kgNota, chip('kemasan', 'Kembang|5').sisa, unK]));
baru(null); var bR2 = masuk('literan', 'Angsa', 8); terap(pasangKantong(s, bR2.id, { jenis: '10kg_kembang', lembar: 1, dijual: false }));
var nR2 = susunNotaDokumen(Object.assign({}, s, { uang: 2e5 }), W); terapkanKeCache(nR2.dokumen); var BN2 = bnSusun({ trxId: nR2.trxId }, 'salah catat', W);
ok('R2: batal nota dari Riwayat (owner) memakai jalur yang sama: kantong pilihan dicabut dari stokBahanKemasan', !BN2.tolak && BN2.hapus.some(function (x) { return x.koleksi === 'stokBahanKemasan' && x.id === dokP(nR2)[0].id + 1; }) && !BN2.hapus.some(function (x) { return x.koleksi === 'stokBahanLiteran'; }), J(BN2));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'kc1', tanggal: '2026-10-07', jam: '09:30', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 135000 } }]);
baru(null); terap(ikatKarcis(s, 'kc1', s.sekarang)); var bR3 = masuk('literan', 'Angsa', 10); terap(pasangKantong(s, bR3.id, { jenis: '10kg_kembang', lembar: 1, dijual: false }));
var RR = susunRinciDokumen(s, W); var dR = (RR.dokumen || []).filter(function (x) { return x.koleksi === 'penjualan' && x.data.jenis === 'literan'; })[0]; dR = dR && dR.data;
var kR = dR && RR.dokumen.filter(function (x) { return x.koleksi !== 'penjualan' && x.data.id === dR.id + 1; })[0];
ok('R3: rinci karcis kasir darurat dengan kantong pilihan gratis → buku Kembang 10 kg dipotong di stokBahanKemasan ("dipilih kasir")', !RR.tolak && kR && kR.koleksi === 'stokBahanKemasan' && /dipilih kasir/.test(kR.data.catatan), J(RR));
if (dR) terapkanKeCache(RR.dokumen); var UR = dR ? susunUrungRinci({ grupNota: dR.grupNota, asliId: 'kc1' }, W) : { tolak: 'tanpa rincian' };
ok('R3: tarik balik rincian → kantong dicabut dari stokBahanKemasan', !UR.tolak && UR.hapus.some(function (x) { return x.koleksi === 'stokBahanKemasan' && x.id === dR.id + 1; }) && !UR.hapus.some(function (x) { return x.koleksi === 'stokBahanLiteran'; }), J(UR));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 7701, tanggal: '2026-10-07', jam: '09:40', caraBayar: 'Tunai', jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 5, totalKg: 4.1, hargaTotal: 67500, viaDarurat: true,
  kemasanLiteran: '10kg_kembang', jumlahKemasanLiteranDipakai: 1, kantongDipilih: true } }]);
var BK = susunBatalKarcis(7701, 'salah ketik', W);
ok('R4: batal karcis kasir darurat yang berkantong kemasan → kantong dicabut dari stokBahanKemasan', !BK.tolak && J(BK.hapus) === J([{ koleksi: 'stokBahanKemasan', id: 7702 }]), J(BK));
var rK = function (u) { return rtDasarRetur(Object.assign({ id: 'r1', trxId: 'tr1', tanggal: '2026-10-07', jam: '09:00', caraBayar: 'Tunai', namaPelanggan: 'Pembeli Contoh', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50,
  jumlahKarung: 3, totalKg: 150, hargaTotal: 1380000 }, u || {})); };
ok('R5: retur nota karung berbonus (+1 karung / +5 L) DITOLAK seperti kemasan berbonus (jalan ketik tangan tetap ada); tanpa bonus tetap bisa',
  !rK({ bonusKarung: 1 }).ok && rK({ bonusKarung: 1 }).cadangan && /BONUS/.test(rK({ bonusKarung: 1 }).sebab) && !rK({ jumlahKarung: 2, bonusLiter: 5, bonusKg: 4.1, totalKg: 104.1 }).ok && rK({}).ok, J([rK({ bonusKarung: 1 }), rK({})]));
ok('R5: nota BON karung berbonus ditolak TANPA jalan ketik tangan', !rK({ bonusKarung: 1, caraBayar: 'Kredit' }).ok && /^Nota BON: Nota ini memuat BONUS/.test(rK({ bonusKarung: 1, caraBayar: 'Kredit' }).sebab) && !rK({ bonusKarung: 1, caraBayar: 'Kredit' }).cadangan, J(rK({ bonusKarung: 1, caraBayar: 'Kredit' })));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'r9', trxId: 'tr9', tanggal: '2026-10-07', jam: '09:00', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 3, bonusKarung: 1, totalKg: 150, hargaTotal: 1380000 } }]);
ok('R5: tukar yang menunjuk nota karung berbonus diperiksa ulang saat dicatat → ditolak (sebab BONUS)', /BONUS/.test(cekDrafTukar({ notaAsalId: 'r9', jumlahDikembalikan: 10 }) || ''), cekDrafTukar({ notaAsalId: 'r9', jumlahDikembalikan: 10 }));
print(J({ lulus: lulus, gagal: gagal }));
"""

SKENARIO_W = PEMBUKA + r"""
var nId = 9500; var W = { tanggal: '2026-09-21', jam: '10:00', kini: '2026-09-21T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
baru(null);
var bW = masuk('literan', 'IR64 Apex', 10);
ok('W0: literan dari WADAH IR64 Apex (NG + Kumala) masuk keranjang', bW && bW.trx.dariWadah === 'IR64 Apex', J(bW));
terap(setelBonus(s, bW.id, 2, 'L')); terap(pasangKantong(s, bW.id, { jenis: '5kg_kembangbmw', lembar: 1, dijual: false }));
var tW = baris(bW.id).trx;
ok('W1: wadah + bonus 2 L + kantong gabungan lama gratis (bukunya masih berisi) → 12 L fisik, uang 10 × 12.000, kantong melekat', tW.jumlahLiter === 12 && tW.bonusLiter === 2 && tW.hargaTotal === 120000 && tW.kemasanLiteran === '5kg_kembangbmw' && tW.kantongDipilih === true, J(tW));
var nW = susunNotaDokumen(Object.assign({}, s, { uang: 2e5 }), W); var dW = dokP(nW);
var jml = function (k) { return Math.round(dW.reduce(function (a, d) { return a + (Number(d[k]) || 0); }, 0) * 1000) / 1000; };
ok('W2: nota wadah campuran dipecah per merek asal: bonus liter dibagi sebanding kg dan Σ persis 2; liter Σ 12; uang Σ 120.000; satu takaran',
  dW.length === 2 && jml('bonusLiter') === 2 && jml('jumlahLiter') === 12 && jml('hargaTotal') - jml('pembulatan') === 120000 && dW[0].takaranId && dW[0].takaranId === dW[1].takaranId && dW.every(function (d) { return d.bonusLiter > 0; }), J(dW));
ok('W3: kantong pilihan hanya di pecahan PERTAMA (kemasanLiteran, kantongDipilih, dokumen pakai stokBahanKemasan sekali)',
  dW[0].kantongDipilih === true && dW[0].kemasanLiteran === '5kg_kembangbmw' && !('kantongDipilih' in dW[1]) && !('kemasanLiteran' in dW[1])
  && nW.dokumen.filter(function (x) { return x.koleksi === 'stokBahanKemasan'; }).length === 1 && dokId(nW, dW[0].id + 1).koleksi === 'stokBahanKemasan', J(nW.dokumen));
// literan LANGSUNG dari karung (Tawon, bukan wadah): rumus modal baris yang lain
baru(null); var bT = masuk('literan', 'Tawon', 5); var tT0 = bT.trx; var modalT = tT0.hppTotalSaatJual - tT0.biayaKemasanLiteran;
terap(pasangKantong(s, bT.id, { jenis: '5kg_kembangbmw', lembar: 2, dijual: false })); var tT = baris(bT.id).trx;
ok('W4: literan LANGSUNG (Tawon) + 2 kantong gabungan lama gratis → biaya 2 × 1.125 masuk HPP, uang tetap', !tT.dariWadah && tT.biayaKemasanLiteran === 2250 && tT.hppTotalSaatJual === modalT + 2250 && tT.hargaTotal === tT0.hargaTotal, J([tT0, tT]));
print(J({ lulus: lulus, gagal: gagal }));
"""

# ---- KB · paket 9 Des 2026 (keputusan owner 9 Des): liter BONUS di baris KARUNG "bisa keduanya" — bawaan TANPA kantong toko (dituang ke wadah / karung pembeli,
# buku kantong utuh, HPP persis seperti sebelumnya); kasir boleh memberinya kantong toko lewat lembar Kantong yang SAMA dengan baris literan: otomatis (aturan lama
# atas liter bonus), atau pilih sendiri (paper bag / kantong kemasan merek apa pun yang bukunya berisi / karung bekas), gratis (biaya → HPP baris karung) atau dijual
# (baris wadah sendiri, omzet; tanpa harga jual → ditolak). Kotak pasir KOTAK_A (angka & nama CONTOH).
SKENARIO_KB = PEMBUKA + r"""
var nId = 9700; var W = { tanggal: '2026-10-07', jam: '10:00', kini: '2026-10-07T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var KRY = keadaanAkun('kry.contoh@tokoberasmiqbal.web.app', 'uid-kry', { uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true });
var AKSES = [{ id: 'uid-ben', uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true }, { id: 'uid-kry', uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true }];
var ulang = function () { Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); }); pasok('aksesAkun', AKSES); pasok('persetujuan', []); };
var KOL_K = ['kemasanLiteran', 'jumlahKemasanLiteranDipakai', 'biayaKemasanLiteran', 'kantongDipilih', 'kantongPilih'];
var tanpaKol = function (t) { return !!t && KOL_K.every(function (k) { return !(k in t); }); };
var buku = function () { var K = hitungStokBahanKemasan(), L = hitungStokBahanLiteran(); return J([K['10kg_kembang'].sisaPcs, K['5kg_kembang'].sisaPcs, L.paperbag5l.sisaPcs, L.paperbag10l.sisaPcs, L.karungbekas.sisaPcs]); };
var bukuNota = function (n) { return ((n && n.dokumen) || []).filter(function (x) { return x.koleksi !== 'penjualan'; }).map(function (x) { return x.koleksi + ':' + x.data.jenis + '×' + x.data.jumlah; }); };
var uangNota = function (n) { var d = dokP(n); return { omzet: d.reduce(function (a, x) { return a + x.hargaTotal; }, 0), hpp: d.reduce(function (a, x) { return a + (x.hppTotalSaatJual || 0); }, 0) }; };
var nota = function (uang) { return susunNotaDokumen(Object.assign({}, s, { uang: uang || 1e7 }), W); };
var karungBonus = function (n, L) { var b = masuk('karung', 'Angsa', n, 50); terap(setelBonus(s, b.id, L, 'L')); return b.id; };
// penjaga baca (tinjauan 9 Des): kolom yang hilang karena kerusakan → asersi ✗ bernama, bukan JSC JATUH yang menghentikan sisa skenario KB
var KT = function (t) { return teksKantongBaris(t) || {}; }; var KP = function (t) { return (t && t.kantongPilih) || {}; };
var ke = function (i) { return s.keranjang[i] || { id: null, trx: {} }; }; var sisaChip = function (j) { return (chip('wadah', j) || {}).sisa; };
ulang();

// ---- KB1 · bawaan: tanpa kantong toko
baru(null); var bK0 = masuk('karung', 'Angsa', 2, 50); var hppTanpaBonus = bK0.trx.hppTotalSaatJual;
var rKB = setelBonus(s, bK0.id, 5, 'L'); terap(rKB); var tKB = baris(bK0.id).trx; var cA = chip('karung', 'Angsa', 50); var stA = hitungStokKarungPerMerk().Angsa;
ok('KB1: karung 2 + 5 L bonus TANPA memilih = tanpa kantong toko: baris tanpa satu pun kolom kantong, HPP = modal kg fisik saja (rumus sebelumnya), tombol kantong "tanpa kantong toko" tidak menyala, kabar menyebutnya',
  tanpaKol(tKB) && tKB.bonusLiter === 5 && stA.metode !== 'fifo' && tKB.hppTotalSaatJual === Math.round(cA.hppPerKg * tKB.totalKg) && KT(tKB).pil === 'kantong bonus · tanpa kantong toko' && KT(tKB).pilih === false
  && /liter bonusnya tanpa kantong toko/.test(rKB.kabar), J([tKB, stA.metode, cA.hppPerKg, rKB.kabar]));
var bk1 = buku(); var n1 = nota();
ok('KB1: nota bawaan: SATU dokumen penjualan (tanpa dokumen kantong), HPP nota = HPP keranjang, tanpa kolom kantong; buku kantong TIDAK berubah sesudah dicatat',
  n1.dokumen.length === 1 && dokP(n1)[0].hppTotalSaatJual === tKB.hppTotalSaatJual && tanpaKol(dokP(n1)[0]) && !/kantong pilihan/.test(n1.ringkas) && (terapkanKeCache(n1.dokumen), buku() === bk1), J([n1.dokumen, bk1, buku()]));
ulang();
ok('KB1: karung TANPA bonus / bonus KARUNG: tidak ada tombol kantong (teksKantongBaris null)', teksKantongBaris(bK0.trx) === null && teksKantongBaris({ jenis: 'karung', jumlahKarung: 3, bonusKarung: 1, totalKg: 150 }) === null, '');

// ---- KB2 · otomatis atas liter bonus: 5 L · 8 L · 15 L · 3 L
baru(null); var idO = karungBonus(2, 5); var t5 = baris(idO).trx;
var rO = pasangKantong(s, idO, KANTONG_OTOMATIS); terap(rO); var tO = baris(idO).trx;
ok('KB2: OTOMATIS 5 L → 1 × Paper bag 5 liter (aturan lama atas liter bonus) GRATIS: biaya 305 masuk HPP, uang tetap, tanda kantongDipilih, tombol "✓ kantong otomatis · …", kabar menyebutnya',
  tO.kemasanLiteran === 'paperbag5l' && tO.jumlahKemasanLiteranDipakai === 1 && tO.biayaKemasanLiteran === 305 && tO.hppTotalSaatJual === t5.hppTotalSaatJual + 305 && tO.hargaTotal === t5.hargaTotal
  && tO.kantongDipilih === true && KP(tO).otomatis === true && KT(tO).pil === '✓ kantong otomatis · 1 × Paper bag 5 liter gratis' && KT(tO).pilih === true
  && /bonus 5 L — kantong otomatis 1 lembar Paper bag 5 liter GRATIS/.test(rO.kabar), J([tO, rO.kabar]));
var iLR = masuk('literan', 'Angsa', 7).id; terap(setelBonus(s, iLR, 1, 'L')); var tLR = baris(iLR).trx; terap(hapusBaris(s, iLR));
ok('KB2: rincian baris karung menyebut bonusnya DULU, baru kantong bonusnya (" · bonus +5 L gratis (stok …) · kantong bonus 1 × Paper bag 5 liter gratis"); literan tetap kantong lalu bonus (cabang dasar)',
  teksBonusKantongBaris(tO) === ' · bonus +5 L gratis (stok 2 karung + 4,1 kg) · kantong bonus 1 × Paper bag 5 liter gratis' && teksBonusKantongBaris(tLR) === ' · 1 × Paper bag 10 liter gratis · bonus +1 L gratis (stok 8 L)'
  && teksBonusKantongBaris(t5) === ' · bonus +5 L gratis (stok 2 karung + 4,1 kg)', J([teksBonusKantongBaris(tO), teksBonusKantongBaris(tLR), teksBonusKantongBaris(t5)]));
var rO8 = setelBonus(s, idO, 8, 'L'); terap(rO8); var tO8 = baris(idO).trx;
ok('KB2: liter bonus diubah 8 L → otomatis IKUT: 1 × Paper bag 10 liter (395); kabar menyebut kantong barunya tanpa peringatan "tidak muat" (otomatis memang ikut); lembar Bonus: "ikut liter bonusnya"',
  tO8.kemasanLiteran === 'paperbag10l' && tO8.jumlahKemasanLiteranDipakai === 1 && tO8.biayaKemasanLiteran === 395 && KP(tO8).otomatis === true && / · kantong otomatis · 1 × Paper bag 10 liter gratis$/.test(rO8.kabar || '') && !/tidak muat/.test(rO8.kabar || '')
  && teksKantongLembarBonus(tO8) === 'Kantong bonus sekarang: kantong otomatis · 1 × Paper bag 10 liter gratis — ikut liter bonusnya (aturan biasa).', J([tO8, rO8.kabar, teksKantongLembarBonus(tO8)]));
var n2 = nota(); var d2 = dokP(n2)[0]; var k2 = dokId(n2, d2.id + 1);
ok('KB2: nota 8 L otomatis: baris karung membawa kantong (paper bag 10 L × 1, kantongDipilih, tanpa kolom layar), buku paper bag 10 L dipotong 1 lembar (stokBahanLiteran pakai id+1, "karung untuk bonus liter")',
  d2.kemasanLiteran === 'paperbag10l' && d2.jumlahKemasanLiteranDipakai === 1 && d2.kantongDipilih === true && !('kantongPilih' in d2) && k2 && k2.koleksi === 'stokBahanLiteran' && k2.data.tipe === 'pakai'
  && k2.data.jenis === 'paperbag10l' && k2.data.jumlah === 1 && /dipilih kasir \(gratis\) di penjualan karung untuk bonus liter/.test(k2.data.catatan) && /1 kantong pilihan gratis/.test(n2.ringkas), J(n2.dokumen));
terap(setelBonus(s, idO, 15, 'L')); var tO15 = baris(idO).trx;
ok('KB2: 15 L → otomatis karung bekas × 1 (aturan lama 13 L ke atas)', tO15.kemasanLiteran === 'karungbekas' && tO15.jumlahKemasanLiteranDipakai === 1 && KP(tO15).otomatis === true, J(tO15));
terap(setelBonus(s, idO, 3, 'L')); var tO3 = baris(idO).trx;
ok('KB2: 3 L → otomatis di bawah 5 L = tanpa kantong (aturan lama), pilihan otomatis tetap tercatat, tanpa dokumen kantong',
  !tO3.kemasanLiteran && !tO3.kantongDipilih && KP(tO3).otomatis === true && KT(tO3).pil === '✓ kantong otomatis · di bawah 5 L tanpa kantong' && nota().dokumen.length === 1, J(tO3));

// ---- KB3 · pilih sendiri: kantong kemasan merek lain, dibatasi bukunya
baru(null); var idP = karungBonus(2, 5); var PK = pilihanKantongBaris(s, idP); var pk = function (j) { return PK.filter(function (x) { return x.jenis === j; })[0]; };
ok('KB3: pilihan kantong liter bonus = pilihan lembar Kantong literan: paper bag 5 & 10 L, karung bekas, kantong kemasan SEMUA merek yang bukunya berisi', pk('paperbag5l') && pk('paperbag10l') && pk('karungbekas') && pk('10kg_kembang') && pk('5kg_kembang') && pk('5kg_putriagri') && !pk('20kg_kembang'), J(PK.map(function (x) { return x.jenis; })));
var hppP = baris(idP).trx.hppTotalSaatJual; var rP = pasangKantong(s, idP, { jenis: '10kg_kembang', lembar: 2, dijual: false }); terap(rP); var tP = baris(idP).trx;
ok('KB3: kantong kemasan merek LAIN (Kembang 10 kg × 2) GRATIS untuk bonus Angsa: biaya 2 × 1.800 di HPP baris karung, uang tetap, memegang bukunya (chip Wadah 38), tombol "✓ 2 × Kantong Kembang 10 kg gratis"',
  tP.kemasanLiteran === '10kg_kembang' && tP.jumlahKemasanLiteranDipakai === 2 && tP.biayaKemasanLiteran === 3600 && tP.hppTotalSaatJual === hppP + 3600 && tP.kantongDipilih === true && J(tP.kantongPilih) === J({ jenis: '10kg_kembang', lembar: 2, dijual: false })
  && sisaChip('10kg_kembang') === 38 && KT(tP).pil === '✓ 2 × Kantong Kembang 10 kg gratis' && KT(tP).ket === ' · kantong bonus 2 × Kantong Kembang 10 kg gratis' && /bonus 5 L — 2 lembar Kantong Kembang 10 kg GRATIS/.test(rP.kabar), J([tP, rP.kabar]));
var rP41 = pasangKantong(s, idP, { jenis: '10kg_kembang', lembar: 41, dijual: false });
ok('KB3: 41 lembar padahal buku 40 → DITOLAK, baris tidak berubah', !rP41.keranjang && /yang ada di buku 40 lembar, diminta 41/.test(rP41.kabar || ''), J(rP41));
var n3 = nota(); var d3 = dokP(n3)[0]; var k3 = dokId(n3, d3.id + 1);
ok('KB3: nota: buku Kantong Kembang 10 kg dipotong di stokBahanKemasan (pakai id+1, 2 lembar), bukan stokBahanLiteran', k3 && k3.koleksi === 'stokBahanKemasan' && k3.data.jenis === '10kg_kembang' && k3.data.jumlah === 2 && J(bukuNota(n3)) === J(['stokBahanKemasan:10kg_kembang×2']), J(n3.dokumen));
terapkanKeCache([{ koleksi: 'stokBahanKemasan', data: { id: 'kx9', tanggal: '2026-10-07', jenis: '10kg_kembang', tipe: 'pakai', jumlah: 39, hargaTotal: 0 } }]);
ok('KB3: buku turun di perangkat lain (tinggal 1) → mencatat DITAHAN: kantong bonus 2 lembar melebihi buku', /Kantong Kembang 10 kg \(2 lembar\) melebihi buku kantong 1 lembar/.test(periksaStokKeranjang(s)), periksaStokKeranjang(s));
ulang();

// ---- KB4 · gratis vs dijual: omzet, HPP, laba
baru(null); var idG = karungBonus(2, 5); var N0 = uangNota(nota());
terap(pasangKantong(s, idG, { jenis: '10kg_kembang', lembar: 1, dijual: false })); var Ng = uangNota(nota());
ok('KB4: GRATIS 1 × Kembang 10 kg: omzet TETAP, HPP +1.800 (biaya toko), laba −1.800', Ng.omzet === N0.omzet && Ng.hpp === N0.hpp + 1800, J([N0, Ng]));
var rJ = pasangKantong(s, idG, { jenis: '10kg_kembang', lembar: 1, dijual: true }); terap(rJ); var bJ = ke(1); var nJ = nota(); var Nj = uangNota(nJ); var dJ = dokP(nJ);
ok('KB4: DIJUAL 1 × Kembang 10 kg: baris WADAH sendiri tepat di bawah karung (harga katalog 3.000, modal 1.800, terikat, bertanda kantong bonus liter), karung kembali tanpa kantong; tombol "✓ kantong dijual · 1 × …", rincian "kantong untuk bonus liter di atasnya"',
  s.keranjang.length === 2 && bJ.trx.jenis === 'wadah' && bJ.trx.jenisWadah === '10kg_kembang' && bJ.trx.hargaTotal === 3000 && bJ.trx.hppTotalSaatJual === 1800 && bJ.trx.kantongUntuk === idG && bJ.trx.kantongBonusLiter === true
  && !baris(idG).trx.kemasanLiteran && KP(baris(idG).trx).dijual === true && KT(baris(idG).trx).pil === '✓ kantong dijual · 1 × Kantong Kembang 10 kg'
  && teksKantongUntuk(s.keranjang, bJ.trx) === ' · kantong untuk bonus liter di atasnya' && /bonus 5 L — 1 lembar Kantong Kembang 10 kg DIJUAL Rp3\.000/.test(rJ.kabar), J([s.keranjang, rJ.kabar]));
ok('KB4: DIJUAL di nota: omzet +3.000, HPP +1.800, laba +1.200; baris wadah menulis tanda kantongBonusLiter (bukan kolom layar ikatan), buku Kembang 10 kg dipotong lewat baris wadah',
  Nj.omzet === N0.omzet + 3000 && Nj.hpp === N0.hpp + 1800 && dJ.length === 2 && dJ[1].kantongBonusLiter === true && !('kantongUntuk' in dJ[1]) && !('kantongPilih' in dJ[0]) && tanpaKol(dJ[0])
  && J(bukuNota(nJ)) === J(['stokBahanKemasan:10kg_kembang×1']) && (dokId(nJ, dJ[1].id + 1) || {}).koleksi === 'stokBahanKemasan', J([N0, Nj, nJ.dokumen]));
if (bJ.id) terap(ubahJumlahBaris(s, bJ.id, 1));
ok('KB4: lembar kantong dijual ditambah (1 → 2) di baris wadahnya → tanda kantong bonus liter & ikatannya tetap (baris wadah dibangun ulang), tombol karung "2 × …"',
  ke(1).trx.jumlahUnit === 2 && ke(1).trx.kantongBonusLiter === true && ke(1).trx.kantongUntuk === idG && KP(baris(idG).trx).lembar === 2, J(s.keranjang));
// ---- KB5 · dijual tanpa harga jual
var r5 = pasangKantong(s, idG, { jenis: 'paperbag5l', lembar: 1, dijual: true });
ok('KB5: kantong DIJUAL tanpa harga jual (paper bag 5 L) → ditolak, kalimat menyarankan gratis; keranjang tidak berubah', !r5.keranjang && /belum punya harga jual/.test(r5.kabar || '') && /gratis/.test(r5.kabar || '') && s.keranjang.length === 2, J(r5));

// ---- KB6 · bonus liter dilepas / jadi bonus karung → kantong ikut lepas
var r6 = setelBonus(s, idG, 1, 'karung'); terap(r6);
ok('KB6: bonus LITER diganti bonus KARUNG → pilihan kantong lepas, baris kantong DIJUAL yang terikat DIBUANG, tombol kantong hilang, kabar menyebutnya',
  s.keranjang.length === 1 && baris(idG).trx.bonusKarung === 1 && tanpaKol(baris(idG).trx) && teksKantongBaris(baris(idG).trx) === null && /kantong bonusnya ikut dilepas \(baris kantong dijualnya dibuang\)/.test(r6.kabar), J([s.keranjang, r6.kabar]));
terap(setelBonus(s, idG, 5, 'L'));
ok('KB6: bonus liter dipasang lagi → kembali ke bawaan (tanpa kantong toko), bukan pilihan lama', tanpaKol(baris(idG).trx), J(baris(idG).trx));
terap(pasangKantong(s, idG, { jenis: '10kg_kembang', lembar: 2, dijual: false })); terap(setelBonus(s, idG, 8, 'L'));
ok('KB6: liter bonus 5 → 8 L: kantong yang DIPILIH sendiri tetap (2 × Kembang 10 kg), tidak diganti otomatis', baris(idG).trx.kemasanLiteran === '10kg_kembang' && baris(idG).trx.jumlahKemasanLiteranDipakai === 2, J(baris(idG).trx));
var r6b = setelBonus(s, idG, 0, 'L'); terap(r6b);
ok('KB6: bonus dilepas → kantong gratis ikut lepas, HPP kembali modal karung yang dibayar saja', tanpaKol(baris(idG).trx) && baris(idG).trx.hppTotalSaatJual === hppTanpaBonus && /ikut dilepas/.test(r6b.kabar), J([baris(idG).trx, hppTanpaBonus, r6b.kabar]));
var r6c = pasangKantong(s, idG, { jenis: '10kg_kembang', lembar: 1, dijual: false });
ok('KB6: karung tanpa bonus liter → pasang kantong ditolak dengan sebabnya', !r6c.keranjang && /pasang bonus liternya dulu/.test(r6c.kabar || ''), J(r6c));
terap(setelBonus(s, idG, 5, 'L')); terap(pasangKantong(s, idG, { jenis: '10kg_kembang', lembar: 1, dijual: true })); var idW6 = ke(1).id;
if (idW6) terap(hapusBaris(s, idW6));
ok('KB6: baris kantong dijual dihapus sendiri → karung kembali tanpa kantong toko (tidak menyala, tanpa dokumen kantong)', idW6 && s.keranjang.length === 1 && KT(baris(idG).trx).pil === 'kantong bonus · tanpa kantong toko' && (nota().dokumen || []).length === 1, J(s.keranjang));
terap(pasangKantong(s, idG, { jenis: '10kg_kembang', lembar: 1, dijual: true })); terap(hapusBaris(s, idG));
ok('KB6: baris karung dihapus → kantong dijual ikatannya ikut terhapus', s.keranjang.length === 0, J(s.keranjang));
var idT6 = karungBonus(2, 5); terap(pasangKantong(s, idT6, KANTONG_OTOMATIS)); terap(pasangKantong(s, idT6, { jenis: '' }));
ok('KB6: "Tanpa kantong toko" = kembali ke bawaan (tanpa pilihan yang menyala, tanpa kolom kantong)', tanpaKol(baris(idT6).trx), J(baris(idT6).trx));
// tinjauan 9 Des: kantong PILIHAN SENDIRI sengaja tidak ikut liter bonus yang diubah (sama dengan literan) — kasir diingatkan karena bisa tidak muat lagi;
// lembar Bonus menyebut kantong yang sedang dipakai (dulu selalu "bawaannya tanpa kantong toko")
ok('KB6: lembar Bonus baris tanpa kantong toko → keterangan bawaan', /^Liter bonus bawaannya tanpa kantong toko/.test(teksKantongLembarBonus(baris(idT6).trx)), teksKantongLembarBonus(baris(idT6).trx));
var idPB = karungBonus(1, 5); terap(pasangKantong(s, idPB, { jenis: 'paperbag5l', lembar: 1, dijual: false })); var rPB = setelBonus(s, idPB, 12, 'L'); terap(rPB);
ok('KB6: 1 × paper bag 5 L dipilih untuk +5 L, bonus diubah +12 L → kantongnya TETAP (pilihan sendiri), kabar mengingatkan "kantong bonus tetap 1 × Paper bag 5 liter gratis (pilihan sendiri, tidak ikut liter bonusnya) — ketuk tombol kantong bila tidak muat"; lembar Bonus menyebut kantong yang dipakai',
  baris(idPB).trx.bonusLiter === 12 && baris(idPB).trx.kemasanLiteran === 'paperbag5l' && baris(idPB).trx.jumlahKemasanLiteranDipakai === 1
  && / · kantong bonus tetap 1 × Paper bag 5 liter gratis \(pilihan sendiri, tidak ikut liter bonusnya\) — ketuk tombol kantong bila tidak muat$/.test(rPB.kabar || '')
  && teksKantongLembarBonus(baris(idPB).trx) === 'Kantong bonus sekarang: 1 × Paper bag 5 liter gratis — pilihan sendiri, TIDAK ikut berubah bila liter bonusnya diubah. Ketuk tombol kantong di baris bila tidak muat.', J([rPB.kabar, teksKantongLembarBonus(baris(idPB).trx)]));
var rPB2 = setelBonus(s, idPB, 12, 'L');
ok('KB6: liter bonusnya sama (+12 L lagi) → tanpa peringatan, kantongnya disebut seperti biasa', !/tidak muat/.test(rPB2.kabar || '') && / · 1 × Paper bag 5 liter gratis$/.test(rPB2.kabar || ''), rPB2.kabar);
var idDJ = karungBonus(1, 5); terap(pasangKantong(s, idDJ, { jenis: '10kg_kembang', lembar: 1, dijual: true })); var rDJ = setelBonus(s, idDJ, 8, 'L'); terap(rDJ);
ok('KB6: kantong DIJUAL untuk +5 L, bonus diubah +8 L → baris kantong dijualnya tetap terikat, kabar mengingatkan "kantong bonus tetap 1 × Kantong Kembang 10 kg dijual (pilihan sendiri, …)"',
  s.keranjang.some(function (x) { return x.trx.kantongUntuk === idDJ; }) && / · kantong bonus tetap 1 × Kantong Kembang 10 kg dijual \(pilihan sendiri, tidak ikut liter bonusnya\) — ketuk tombol kantong bila tidak muat$/.test(rDJ.kabar || ''), rDJ.kabar);

// ---- KB7 · batal nota (90 detik & Riwayat) memulihkan buku kantong
ulang(); baru(null);
var i71 = karungBonus(2, 5); terap(pasangKantong(s, i71, { jenis: '10kg_kembang', lembar: 2, dijual: false }));
var i72 = karungBonus(1, 8); terap(pasangKantong(s, i72, KANTONG_OTOMATIS));
var i73 = karungBonus(1, 5); terap(pasangKantong(s, i73, { jenis: '5kg_kembang', lembar: 1, dijual: true }));
var bk7 = buku(); var kgA7 = hitungStokKarungPerMerk().Angsa.sisaKg; var n7 = nota(); var kg7 = dokP(n7).reduce(function (a, d) { return a + (d.jenis === 'karung' ? d.totalKg : 0); }, 0); terapkanKeCache(n7.dokumen);
ok('KB7: nota tercatat: buku Kembang 10 kg −2, Kembang 5 kg −1 (dijual), paper bag 10 L −1 (otomatis)', buku() === J(JSON.parse(bk7).map(function (v, i) { return v - [2, 1, 0, 1, 0][i]; })), J([bk7, buku()]));
var RB7 = susunPembatalan({ trxId: n7.trxId, idPenjualan: n7.idPenjualan, piutangId: n7.piutangId, pesanan: null, retur: null }, 'uji', W);
ok('KB7: batal nota barusan: dokumen kantong ketiga baris dicabut dari bukunya sendiri (2 × stokBahanKemasan, 1 × stokBahanLiteran)',
  RB7.hapus.filter(function (x) { return x.koleksi === 'stokBahanKemasan'; }).length === 2 && RB7.hapus.filter(function (x) { return x.koleksi === 'stokBahanLiteran'; }).length === 1 && RB7.hapus.some(function (x) { return x.id === dokP(n7)[0].id + 1 && x.koleksi === 'stokBahanKemasan'; }), J(RB7.hapus));
terapkanKeCache(RB7.dokumen); terapkanKeCache(RB7.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));
ok('KB7: sesudah dibatalkan buku kantong PULIH persis, stok Angsa pulih termasuk liter bonusnya', buku() === bk7 && Math.abs(hitungStokKarungPerMerk().Angsa.sisaKg - kgA7) < 0.01 && kg7 > 0, J([buku(), bk7, hitungStokKarungPerMerk().Angsa.sisaKg, kgA7]));
baru(null); var i74 = karungBonus(1, 5); terap(pasangKantong(s, i74, { jenis: '10kg_kembang', lembar: 1, dijual: false })); var n74 = nota(); terapkanKeCache(n74.dokumen);
var BN7 = bnSusun({ trxId: n74.trxId }, 'salah catat', W);
ok('KB7: batal dari Riwayat (owner) memakai jalur yang sama: kantong liter bonus dicabut dari stokBahanKemasan', !BN7.tolak && BN7.hapus.some(function (x) { return x.koleksi === 'stokBahanKemasan' && x.id === dokP(n74)[0].id + 1; }), J(BN7));
ulang();

// ---- KB8 · ulangi nota
baru(null); var i81 = karungBonus(2, 5); terap(pasangKantong(s, i81, { jenis: '10kg_kembang', lembar: 2, dijual: false }));
var i82 = karungBonus(1, 5); terap(pasangKantong(s, i82, { jenis: '10kg_kembang', lembar: 1, dijual: true }));
var d8 = dokP(nota()); var r8 = ulangiBarisNota(keadaanAwal(), susunRak(s), { baris: d8, tanggal: '2026-10-07' }); var k8 = r8.keranjang || [];
ok('KB8: ulangi nota: karung diulang sejumlah yang DIBAYAR (2 & 1) tanpa bonus & tanpa kantong; kantong DIJUAL untuk bonus liter TIDAK diulang (bonusnya tidak diulang) dan disebut dilewati',
  k8.length === 2 && k8.every(function (b) { return b.trx.jenis === 'karung' && !b.trx.bonusLiter && tanpaKol(b.trx); }) && k8[0].trx.jumlah === 2 && k8[1].trx.jumlah === 1
  && /dilewati: Kantong Kembang 10 kg × 1 lembar \(kantong untuk bonus liter — bonusnya tidak diulang\)/.test(r8.kabar || ''), J(r8));
ok('KB8: nota ulangan tidak memotong buku kantong apa pun', J(bukuNota(susunNotaDokumen(Object.assign({}, keadaanAwal(), { keranjang: k8, uang: 1e7 }), W))) === '[]', '');
var r8b = ulangiBarisNota(keadaanAwal(), susunRak(s), { baris: [Object.assign({}, d8[0], { merkSumber: 'Merek Hilang' })].concat(d8.slice(1)), tanggal: '2026-10-07' });
ok('KB8: karung yang tidak ada di rak dilewati; kantong bonus dijualnya tetap dilewati (tidak diulang sendirian)', r8b.keranjang && r8b.keranjang.length === 1 && /Merek Hilang/.test(r8b.kabar) && /kantong untuk bonus liter/.test(r8b.kabar), J(r8b));

// ---- KB9 · keranjang yang dipulihkan sesudah halaman dimuat ulang
baru(null); var i91 = karungBonus(2, 5); terap(pasangKantong(s, i91, KANTONG_OTOMATIS));
var i92 = karungBonus(1, 5); terap(pasangKantong(s, i92, { jenis: '10kg_kembang', lembar: 1, dijual: true }));
var i93 = karungBonus(1, 8); terap(pasangKantong(s, i93, { jenis: '5kg_kembang', lembar: 2, dijual: false }));
var inti = function (n) { return dokP(n).map(function (d) { return [d.jenis, d.jumlahKarung || d.jumlahUnit, d.bonusLiter || 0, d.kemasanLiteran || '', d.jumlahKemasanLiteranDipakai || 0, d.hppTotalSaatJual, d.hargaTotal, !!d.kantongBonusLiter]; }).concat([bukuNota(n)]); };
var nAsli9 = nota(); var v9 = susunSimpanKeranjang(s, 'uid-x', '2026-10-07', { tab: 't1' }); var s9 = keadaanAwal(); s9.sekarang = s.sekarang;
var p9 = pulihSimpanKeranjang(JSON.parse(J(v9)), 'uid-x', '2026-10-07', s9, 't1'); s = Object.assign(s9, p9); sinkronKeranjang(s); var pp9 = periksaPulih(s);
ok('KB9: keranjang dipulihkan sesudah muat ulang: periksa ulang tidak menahan (harga sama), pilihan kantong utuh (otomatis, dijual terikat, gratis)',
  pp9 && !pp9.tolak && pp9.keranjang.length === 4 && KP(pp9.keranjang[0].trx).otomatis === true && pp9.keranjang[2].trx.kantongUntuk === pp9.keranjang[1].id && pp9.keranjang[2].trx.kantongBonusLiter === true
  && pp9.keranjang[3].trx.kemasanLiteran === '5kg_kembang', J(pp9));
ok('KB9: nota dari keranjang pulihan = nota aslinya (baris, kantong, HPP, buku yang dipotong)', !!pp9 && J(inti(susunNotaDokumen(Object.assign({}, s, { keranjang: (pp9 || {}).keranjang || [], uang: 1e7 }), W))) === J(inti(nAsli9)), J([inti(nAsli9)]));

// ---- KB10 · struk parkir memegang buku kantongnya
baru(null); var iA = karungBonus(1, 5); terap(pasangKantong(s, iA, { jenis: '10kg_kembang', lembar: 3, dijual: false })); terap(parkir(s));
var iB = karungBonus(1, 5); var pB = pilihanKantongBaris(s, iB).filter(function (x) { return x.jenis === '10kg_kembang'; })[0];
ok('KB10: struk PARKIR dengan kantong bonus Kembang 10 kg × 3 memegang bukunya: chip Wadah 37, pilihan kantong baris lain 37, 38 lembar ditolak',
  s.antrean.length === 1 && sisaChip('10kg_kembang') === 37 && (pB || {}).sisa === 37 && !pasangKantong(s, iB, { jenis: '10kg_kembang', lembar: 38, dijual: false }).keranjang, J([chip('wadah', '10kg_kembang'), pB]));

// ---- KB11 · bonus staf: kantong gratis = biaya (modal baris), diputus ulang dengan jatah nego
ulang(); baru(BEN); var iS = masuk('karung', 'Angsa', 4, 50).id; var rS = setelBonus(s, iS, 5, 'L'); terap(rS); var tS = baris(iS).trx;
var NS = ngBonusAngka(tS); var sisaJatah = NS.margin * 0.5 - NS.diberi;
ok('KB11: Ben karung 4 + 5 L bonus tanpa kantong → dalam jatah', tS.bonusStatus === 'jatah' && sisaJatah > 400, J([tS, NS, sisaJatah]));
var rSO = pasangKantong(s, iS, KANTONG_OTOMATIS); terap(rSO); var tSO = baris(iS).trx;
ok('KB11: + kantong otomatis paper bag 5 L GRATIS (305 masuk modal) → bonus diputus ulang dengan modal itu, tetap dalam jatah; nota Ben lolos penjaga kiriman (pakai paper bag ikut)',
  tSO.bonusStatus === 'jatah' && tSO.hppTotalSaatJual === tS.hppTotalSaatJual + 305 && !nota().tolak && !kirim(BEN, nota().dokumen).tolak && bukuNota(nota()).length === 1, J([tSO, kirim(BEN, nota().dokumen)]));
var nLewat = Math.ceil((2 * sisaJatah + 2) / 1800);
// tinjauan 9 Des: yang ditolak cuma KANTONGNYA — kalimatnya utuh tentang kantong itu (bonus tetap, jalan keluar dijual / tanpa kantong), bukan kalimat negoUlang
// "tidak berlaku lagi … minta owner … lepas bonusnya dulu" yang disambung saran (minta owner tidak ada jalannya dari lembar Kantong, bonusnya juga tidak salah)
var kalLewat = function (awal, n, label, biaya, bonus, brg, tanpa) { return awal + ' ' + n + ' × ' + label + ' (biaya toko ' + RP(biaya) + ') membuat bonus ' + bonus + ' ' + brg + ' lewat jatah — kantongnya tidak dipasang, bonusnya tetap. Berikan kantongnya dijual, atau ' + tanpa + '.'; };
var bukanKalLama = function (k) { return !!k && !/lepas bonusnya dulu|minta owner|tidak berlaku lagi/.test(k); };
var rSL = pasangKantong(s, iS, { jenis: '10kg_kembang', lembar: nLewat, dijual: false });
ok('KB11: kantong GRATIS yang biayanya membuat bonus lewat jatah (' + nLewat + ' × Kembang 10 kg) → DITOLAK; kalimat utuh tentang kantongnya: biayanya, bonus tetap, berikan dijual atau tanpa kantong toko — tanpa "minta owner" / "lepas bonusnya dulu"; baris tidak berubah',
  nLewat <= 40 && !rSL.keranjang && rSL.kabar === kalLewat('Kantong gratis', nLewat, 'Kantong Kembang 10 kg', nLewat * 1800, '+5 L', 'Angsa 50 kg', 'tanpa kantong toko') && bukanKalLama(rSL.kabar)
  && rSL.kabarAwas === true && baris(iS).trx.kemasanLiteran === 'paperbag5l' && baris(iS).trx.bonusStatus === 'jatah', J([nLewat, rSL]));
var rSJ = pasangKantong(s, iS, { jenis: '10kg_kembang', lembar: nLewat, dijual: true }); terap(rSJ);
ok('KB11: kantong yang sama DIJUAL → boleh (modal baris karung tidak naik, bonus tetap dalam jatah), nota Ben lolos penjaga kiriman',
  !!rSJ.keranjang && baris(iS).trx.bonusStatus === 'jatah' && !nota().tolak && !kirim(BEN, nota().dokumen).tolak, J([rSJ.kabar, kirim(BEN, nota().dokumen)]));
terap(pasangKantong(s, iS, null)); var dS = dokP(nota())[0];
var palsu = [{ koleksi: 'penjualan', data: Object.assign({}, dS, { hppTotalSaatJual: dS.hppTotalSaatJual + nLewat * 1800, kemasanLiteran: '10kg_kembang', jumlahKemasanLiteranDipakai: nLewat, biayaKemasanLiteran: nLewat * 1800, kantongDipilih: true }) }];
ok('KB11: penjaga kiriman membaca kantong gratis sebagai biaya: nota yang menulis kantong sebesar itu dengan tanda "jatah" → MINTA OWNER', dS.bonusStatus === 'jatah' && !kirim(BEN, [{ koleksi: 'penjualan', data: dS }]).tolak && kirim(BEN, palsu).tolak === KALIMAT_MINTA_OWNER, J(kirim(BEN, palsu)));
// "Otomatis (aturan biasa)" juga kantong GRATIS: biayanya ikut diputus dengan jatah (tinjauan 9 Des — dulu hanya kantong pilihan sendiri yang dijaga uji).
// Ben karung 5 + 7,2 L: bonus masih dalam jatah tanpa kantong, sisa jatahnya lebih kecil dari paper bag 10 L (395, aturan lama untuk 7,2 L) — angka contoh kotak pasir.
baru(BEN); var iSO = masuk('karung', 'Angsa', 5, 50).id; terap(setelBonus(s, iSO, 7.2, 'L')); var tSO0 = baris(iSO).trx; var NSO = ngBonusAngka(tSO0); var sisaSO = NSO.margin * 0.5 - NSO.diberi;
var rSOL = pasangKantong(s, iSO, KANTONG_OTOMATIS);
ok('KB11: OTOMATIS (paper bag 10 L 395 untuk 7,2 L) membuat bonus Ben lewat jatah (sisa ' + Math.round(sisaSO) + ') → DITOLAK seperti kantong pilihan gratis, jalan keluarnya disebut; baris tetap tanpa kantong toko',
  tSO0.bonusStatus === 'jatah' && sisaSO >= 0 && sisaSO < 395 && !rSOL.keranjang && rSOL.kabar === kalLewat('Kantong otomatis', 1, 'Paper bag 10 liter', 395, '+7,2 L', 'Angsa 50 kg', 'tanpa kantong toko') && bukanKalLama(rSOL.kabar)
  && tanpaKol(baris(iSO).trx) && baris(iSO).trx.bonusLiter === 7.2, J([tSO0.bonusStatus, sisaSO, rSOL]));
// literan (cabang dasar, pasangKantong yang sama): Ben 10 L + 1 L bonus dengan kantong otomatis paper bag 10 L → kantong kemasan gratis yang membuatnya lewat jatah
baru(BEN); var iLJ = masuk('literan', 'Angsa', 10).id; terap(setelBonus(s, iLJ, 1, 'L')); var tLJ = baris(iLJ).trx; var NLJ = ngBonusAngka(tLJ);
var nLJ = Math.ceil((2 * (NLJ.margin * 0.5 - NLJ.diberi) + 2 + (tLJ.biayaKemasanLiteran || 0)) / 1800); var rLJ = pasangKantong(s, iLJ, { jenis: '10kg_kembang', lembar: nLJ, dijual: false });
ok('KB11: literan ikut: kantong gratis yang membuat bonus Ben lewat jatah → kalimat yang sama ("… atau tanpa kantong."), baris literan tetap dengan kantong otomatis & bonusnya',
  tLJ.bonusStatus === 'jatah' && tLJ.kemasanLiteran === 'paperbag10l' && nLJ <= 40 && !rLJ.keranjang && rLJ.kabar === kalLewat('Kantong gratis', nLJ, 'Kantong Kembang 10 kg', nLJ * 1800, '+1 L', 'Angsa literan', 'tanpa kantong') && bukanKalLama(rLJ.kabar)
  && baris(iLJ).trx.kemasanLiteran === 'paperbag10l' && baris(iLJ).trx.bonusStatus === 'jatah', J([tLJ, nLJ, rLJ]));
// bonusnya SENDIRI tidak sah lagi (jatah Ben di setelan jadi 0 %) → yang salah bonusnya, bukan kantongnya: kalimat lama tetap, tidak menyebut "bonusnya tetap"
var sAsli11 = s; s = Object.assign({}, s, { negoAtur: Object.assign({}, ngAtur(), { jatahAkun: { 'uid-ben': 0 } }) }); var rLF = pasangKantong(s, iLJ, { jenis: '10kg_kembang', lembar: 1, dijual: false }); s = sAsli11;
ok('KB11: bonusnya sendiri tidak sah lagi (jatah 0 %) → kalimat lama ("tidak berlaku lagi … lepas bonusnya dulu"), bukan "kantongnya tidak dipasang, bonusnya tetap"',
  !rLF.keranjang && /tidak berlaku lagi sesudah diubah/.test(rLF.kabar || '') && /lepas bonusnya dulu/.test(rLF.kabar || '') && !/bonusnya tetap/.test(rLF.kabar || ''), J(rLF));

// ---- KB12 · batas dokumen & baris sekali kirim akun staf
baru(BEN); var iD = masuk('karung', 'Angsa', 4, 50).id; terap(setelBonus(s, iD, 5, 'L'));
var r12 = pasangKantong(Object.assign({}, s, { batasDok: 1 }), iD, KANTONG_OTOMATIS);
ok('KB12: penjaga dokumen sekali kirim menghitung kantong bonus karung: 1 penjualan + 1 kantong = 2 catatan > batas 1 → ditolak dengan kalimatnya', !r12.keranjang && /^Nota ini jadi 2 catatan sekali kirim/.test(r12.kabar || ''), J(r12));
for (var q12 = 0; q12 < 6; q12++) masuk('kemasan', 'Kembang|5', 1);
var s12 = Object.assign({}, s, { batasBaris: 7, batasDok: 17 }); var r12b = pasangKantong(s12, iD, { jenis: '10kg_kembang', lembar: 1, dijual: true }); var r12c = pasangKantong(s12, iD, { jenis: '10kg_kembang', lembar: 1, dijual: false });
ok('KB12: Ben 7 baris: kantong bonus DIJUAL = baris ke-8 → ditolak penjaga baris; GRATIS (tidak menambah baris, 7 + 1 catatan) tetap boleh', s.keranjang.length === 7 && !r12b.keranjang && /paling banyak 7 baris/.test(r12b.kabar || '') && !!r12c.keranjang, J([r12b.kabar, r12c.kabar]));

// ---- KB13 · hak tablet staf: pakai kantong (stokBahanKemasan / stokBahanLiteran) dari nota karyawan
ulang(); baru(KRY); var iY = masuk('karung', 'Angsa', 4, 50).id; var rY = setelBonus(s, iY, 5, 'L');
if (rY.bonusMinta) { terap(rY); var mY = susunMintaBonus(s, W); pasok('persetujuan', [Object.assign({}, mY.dokumen[0].data, { status: 'disetujui', diputusPada: W.kini })]); rY = setelBonus(s, iY, 5, 'L'); }
terap(rY); var stY = baris(iY).trx.bonusStatus; var rY13 = pasangKantong(s, iY, { jenis: '10kg_kembang', lembar: 1, dijual: false });
ok('KB13: karyawan, bonus +5 L DISETUJUI owner, kantong kemasan gratis pilihan sendiri lebih mahal dari kantong otomatis → DITOLAK (owner 10 Des: "Batasi ke otomatis"), bonusnya tetap',
  stY === 'disetujui' && !rY13.keranjang && /lebih mahal dari kantong otomatis/.test(rY13.kabar || '') && /disetujui owner hanya dengan kantong otomatis/.test(rY13.kabar || '') && /bonusnya tetap/.test(rY13.kabar || '') && baris(iY).trx.bonusStatus === 'disetujui', J([stY, rY13.kabar]));
var rY13o = pasangKantong(s, iY, KANTONG_OTOMATIS); terap(rY13o);
ok('KB13: bonus disetujui + kantong OTOMATIS → boleh (patokan biayaKantongOtomatis = biaya kantongnya)', !!rY13o.keranjang && baris(iY).trx.bonusStatus === 'disetujui' && baris(iY).trx.kantongDipilih && baris(iY).trx.biayaKantongOtomatis === baris(iY).trx.biayaKemasanLiteran, J(baris(iY).trx));
var iYL = masuk('literan', 'Angsa', 7).id; terap(pasangKantong(s, iYL, { jenis: '10kg_kembang', lembar: 1, dijual: false })); var nY = nota();
ok('KB13: karyawan: liter bonus disetujui + kantong otomatis, literan TANPA bonus + kantong kemasan gratis → nota (penjualan + pakai stokBahanKemasan & stokBahanLiteran) lolos penjaga kiriman',
  baris(iYL).trx.kemasanLiteran === '10kg_kembang' && !nY.tolak && !kirim(KRY, nY.dokumen).tolak && nY.dokumen.some(function (x) { return x.koleksi === 'stokBahanKemasan'; }) && nY.dokumen.some(function (x) { return x.koleksi === 'stokBahanLiteran'; }), J([baris(iYL).trx, nY.tolak, kirim(KRY, nY.dokumen)]));
// KB13b · penjaga kiriman: baris berbonus disetujui yang kantong gratisnya lebih mahal dari kantong otomatis (keranjang dilewati / nota dirakit tangan) → nego, staf DITOLAK
var dY = nY.dokumen.filter(function (x) { return x.koleksi === 'penjualan' && x.data.jenis === 'karung'; })[0];
var dYm = JSON.parse(J(nY.dokumen)); dYm.forEach(function (x) { if (dY && x.koleksi === 'penjualan' && x.data.id === dY.data.id) { x.data.kemasanLiteran = '10kg_kembang'; x.data.biayaKemasanLiteran = 1800; x.data.biayaKantongOtomatis = 300; } });
var dYs = JSON.parse(J(dYm)); dYs.forEach(function (x) { if (dY && x.koleksi === 'penjualan' && x.data.id === dY.data.id) x.data.biayaKantongOtomatis = 1800; });
ok('KB13b: penjaga kiriman: bonus disetujui + kantong gratis lebih mahal dari otomatis → karyawan DITOLAK; biaya sama dengan otomatis → lolos (bonusDalamJatah ⇄ kantongLewatOtomatis)',
  !!dY && dY.data.bonusStatus === 'disetujui' && !!kirim(KRY, dYm).tolak && !kirim(KRY, dYs).tolak, J([kirim(KRY, dYm), kirim(KRY, dYs)]));
var rY13d = pasangKantong(s, iY, { jenis: '10kg_kembang', lembar: 1, dijual: true });
ok('KB13: bonus disetujui + kantong DIJUAL → boleh (pembeli membayar kantongnya)', !!rY13d.keranjang, J(rY13d.kabar));
baru(null); var iO = karungBonus(1, 30); var rO = pasangKantong(s, iO, { jenis: '10kg_kembang', lembar: 4, dijual: false });
ok('KB13: owner tidak dibatasi: kantong gratis pilihan sendiri berapa pun tetap dipasang', !!rO.keranjang && !/kantong otomatis/.test(rO.kabar || ''), J(rO.kabar));
// KB13c · literan: aturan yang sama (patokan = kantong aturan lama atas liter fisiknya)
ulang(); baru(KRY); var iLB = masuk('literan', 'Angsa', 5).id; var rLB = setelBonus(s, iLB, 2, 'L');
if (rLB.bonusMinta) { terap(rLB); var mLB = susunMintaBonus(s, W); pasok('persetujuan', [Object.assign({}, mLB.dokumen[0].data, { status: 'disetujui', diputusPada: W.kini })]); rLB = setelBonus(s, iLB, 2, 'L'); }
terap(rLB); var stLB = baris(iLB).trx.bonusStatus;
var rLBk = pasangKantong(s, iLB, { jenis: '10kg_kembang', lembar: 1, dijual: false }); var rLBp = pasangKantong(s, iLB, { jenis: 'paperbag10l', lembar: 1, dijual: false });
ok('KB13c: literan karyawan 5 + 2 L bonus DISETUJUI: kantong kemasan gratis (lebih mahal) DITOLAK "… atau tanpa kantong."; paper bag 10 L pilihan sendiri = kantong otomatisnya → boleh',
  stLB === 'disetujui' && !rLBk.keranjang && /disetujui owner hanya dengan kantong otomatis/.test(rLBk.kabar || '') && /tanpa kantong\.$/.test(rLBk.kabar || '') && !!rLBp.keranjang, J([stLB, rLBk.kabar, rLBp.kabar]));

// ---- KB14 · struk & Riwayat: kalimat yang sama dengan kantong literan
ulang(); baru(null);
var iT1 = karungBonus(2, 5); terap(pasangKantong(s, iT1, KANTONG_OTOMATIS));
var iT2 = karungBonus(1, 8); terap(pasangKantong(s, iT2, { jenis: '10kg_kembang', lembar: 2, dijual: false }));
var iT3 = karungBonus(1, 5);
var iT4 = karungBonus(1, 5); terap(pasangKantong(s, iT4, { jenis: 'paperbag10l', lembar: 1, dijual: true }));
var nT14 = nota(); terapkanKeCache(nT14.dokumen); var st14 = susunStruk(notaDari({ trxId: nT14.trxId }), stAtur(), { kertas: 80 }).teks;
var urut = function (a, b) { var i = st14.indexOf(a); return i >= 0 && st14.indexOf(b, i) > i; };
ok('KB14: struk: "+5 L bonus (gratis)" lalu "Paper bag 5 liter (gratis)"; "+8 L bonus (gratis)" lalu "Kantong Kembang 10 kg × 2 (gratis)"; karung tanpa kantong toko cuma bonusnya; kantong dijual = baris struk sendiri "Paper bag 10 liter" 1 lembar × 1.000; 6 baris "(gratis)"',
  urut('+5 L bonus (gratis)', 'Paper bag 5 liter (gratis)') && urut('+8 L bonus (gratis)', 'Kantong Kembang 10 kg × 2 (gratis)') && /Paper bag 10 liter/.test(st14) && /1 lembar × 1\.000/.test(st14) && (st14.match(/\(gratis\)/g) || []).length === 6, st14);
var g14 = gabungTakaran(dokP(nT14));
ok('KB14: Riwayat: "Angsa karung 50 kg × 2 · +5 L bonus (gratis) · Paper bag 5 liter (gratis)", kantong pilihan "… · Kantong Kembang 10 kg × 2 (gratis)", tanpa kantong toko cuma bonusnya',
  rwTeksBaris(g14[0]) === 'Angsa karung 50 kg × 2 · +5 L bonus (gratis) · Paper bag 5 liter (gratis)' && rwTeksBaris(g14[1]) === 'Angsa karung 50 kg × 1 · +8 L bonus (gratis) · Kantong Kembang 10 kg × 2 (gratis)'
  && rwTeksBaris(g14[2]) === 'Angsa karung 50 kg × 1 · +5 L bonus (gratis)', J(g14.map(rwTeksBaris)));

// ---- KB15 · rinci karcis, tarik balik rincian, batal karcis, retur
ulang(); terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'kc9', tanggal: '2026-10-07', jam: '09:30', caraBayar: 'Tunai', jenis: 'kasir_darurat_nominal', hargaTotal: 1400000 } }]);
baru(null); terap(ikatKarcis(s, 'kc9', s.sekarang)); var iR = karungBonus(2, 5); terap(pasangKantong(s, iR, { jenis: '10kg_kembang', lembar: 1, dijual: false }));
var RR = susunRinciDokumen(s, W); var dR = (RR.dokumen || []).filter(function (x) { return x.koleksi === 'penjualan' && x.data.jenis === 'karung'; })[0]; dR = dR && dR.data;
var kR = dR && RR.dokumen.filter(function (x) { return x.koleksi !== 'penjualan' && x.data.id === dR.id + 1; })[0];
ok('KB15: rinci karcis kasir darurat: kantong liter bonus karung dipotong di stokBahanKemasan ("karung untuk bonus liter")', !RR.tolak && kR && kR.koleksi === 'stokBahanKemasan' && /karung untuk bonus liter/.test(kR.data.catatan), J(RR));
if (dR) terapkanKeCache(RR.dokumen); var UR = dR ? susunUrungRinci({ grupNota: dR.grupNota, asliId: 'kc9' }, W) : { tolak: 'tanpa rincian' };
ok('KB15: tarik balik rincian → kantong liter bonus karung dicabut dari stokBahanKemasan', !UR.tolak && UR.hapus.some(function (x) { return x.koleksi === 'stokBahanKemasan' && x.id === dR.id + 1; }), J(UR));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 7801, tanggal: '2026-10-07', jam: '09:40', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 1, bonusLiter: 5, bonusKg: 4.1, totalKg: 54.1,
  hargaTotal: 690000, viaDarurat: true, kemasanLiteran: 'paperbag5l', jumlahKemasanLiteranDipakai: 1, kantongDipilih: true } }]);
var BK15 = susunBatalKarcis(7801, 'salah ketik', W);
ok('KB15: batal karcis kasir darurat karung + kantong liter bonus → kantongnya dicabut (paper bag di stokBahanLiteran)', !BK15.tolak && J(BK15.hapus) === J([{ koleksi: 'stokBahanLiteran', id: 7802 }]), J(BK15));
var rt15 = rtDasarRetur({ id: 'r15', trxId: 'tr15', tanggal: '2026-10-07', jam: '09:00', caraBayar: 'Tunai', namaPelanggan: 'Pembeli Contoh', jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 2, bonusLiter: 5, bonusKg: 4.1, totalKg: 104.1,
  hargaTotal: 1380000, kemasanLiteran: '10kg_kembang', jumlahKemasanLiteranDipakai: 1, kantongDipilih: true });
ok('KB15: retur nota karung berbonus liter + kantong toko → ditolak seperti karung berbonus di cabang dasar (jalan ketik tangan tetap ada)', !rt15.ok && rt15.cadangan && /BONUS/.test(rt15.sebab), J(rt15));

// ---- KB16 · lembar Kantong dibuka: isi awalnya (literan sama dengan cabang dasar; karung = saran aturan lama atas liter bonus)
ulang(); baru(null); var iL = masuk('literan', 'Angsa', 7).id; var iK = karungBonus(2, 5);
var A1 = awalLembarKantong(baris(iL).trx), A2 = awalLembarKantong(baris(iK).trx);
terap(pasangKantong(s, iL, { jenis: '10kg_kembang', lembar: 2, dijual: false })); terap(pasangKantong(s, iK, { jenis: '5kg_kembang', lembar: 1, dijual: true }));
var A3 = awalLembarKantong(baris(iL).trx), A4 = awalLembarKantong(baris(iK).trx);
terap(pasangKantong(s, iK, KANTONG_OTOMATIS)); terap(setelBonus(s, iK, 8, 'L')); var A5 = awalLembarKantong(baris(iK).trx);
terap(pasangKantong(s, iL, { jenis: '' })); var A6 = awalLembarKantong(baris(iL).trx);
ok('KB16: lembar Kantong dibuka: literan otomatis → paper bag 10 L × 1; karung bawaan → SARAN aturan lama atas liter bonus (paper bag 5 L × 1, Gratis); pilihan yang dipakai terpilih (2 × Kembang 10 kg gratis · Kembang 5 kg dijual); otomatis 8 L → paper bag 10 L; literan tanpa kantong → kosong; bukan baris berkantong → null',
  J(A1) === J({ ktJenis: 'paperbag10l', ktLembar: 1, ktDijual: false }) && J(A2) === J({ ktJenis: 'paperbag5l', ktLembar: 1, ktDijual: false }) && J(A3) === J({ ktJenis: '10kg_kembang', ktLembar: 2, ktDijual: false })
  && J(A4) === J({ ktJenis: '5kg_kembang', ktLembar: 1, ktDijual: true }) && J(A5) === J({ ktJenis: 'paperbag10l', ktLembar: 1, ktDijual: false }) && J(A6) === J({ ktJenis: '', ktLembar: 1, ktDijual: false }) && awalLembarKantong({ jenis: 'karung', jumlahKarung: 2 }) === null,
  J([A1, A2, A3, A4, A5, A6]));

// ---- KB17 · ganti pembeli / periksa ulang keranjang pulihan melepas bonus lewat jatah → kantong dijualnya ikut dibuang
ulang(); pasok('aturanToko', (cacheMentah('aturanToko') || []).concat([{ id: 'hargaTingkat', tingkat: [{ id: 'warung', nama: 'Warung', potKg: 300 }], orang: { 'pembeli contoh': 'warung' } }]));
baru(BEN); var iG = masuk('karung', 'Angsa', 4, 50).id; terap(setelBonus(s, iG, 5, 'L')); terap(pasangKantong(s, iG, { jenis: '10kg_kembang', lembar: 1, dijual: true }));
var g17 = gantiPelanggan(s, 'Pembeli Contoh');
ok('KB17: ganti pembeli ke harga tingkat (−300/kg): bonus Ben lewat jatah → bonus dilepas, kantong DIJUAL-nya ikut dibuang & disebut (tidak tertinggal sebagai kantong lepas)',
  baris(iG).trx.bonusStatus === 'jatah' && g17.keranjang && g17.keranjang.length === 1 && !g17.keranjang[0].trx.bonusLiter && /\(kantong untuk bonus yang dilepas\) dibuang/.test(g17.kabar || ''), J([g17.kabar, (g17.keranjang || []).length]));
var v17 = susunSimpanKeranjang(s, 'uid-ben', '2026-10-07', { tab: 't1' }); var s17 = keadaanAwal(); s17.sekarang = s.sekarang; s17.negoAkun = BEN; s17.negoHak = 'owner'; s17.negoBisaMinta = true;
s = Object.assign(s17, pulihSimpanKeranjang(JSON.parse(J(v17)), 'uid-ben', '2026-10-07', s17, 't1'), { pelanggan: 'Pembeli Contoh' }); sinkronKeranjang(s); var pp17 = periksaPulih(s);
ok('KB17: keranjang pulihan diperiksa ulang dengan harga pembeli sekarang: bonus lewat jatah dilepas, kantong dijualnya ikut dibuang → nota DITAHAN dengan sebabnya (keranjang diperbarui)',
  pp17 && /\(kantong untuk bonus yang dilepas\) dibuang/.test(pp17.tolak || '') && pp17.perbarui && pp17.perbarui.keranjang.length === 1, J(pp17));

// ---- KB18 · berat asli karung (kedatangan ikut timbang, modal rata-rata): modal pasti nota tetap membawa kantong gratis liter bonusnya
ulang(); pasok('katalogHargaKarung', cacheMentah('hargaKarung').concat([{ id: 'hkT9', merk: 'Timbang', hargaPerKg: 15000 }]));
terapkanKeCache([{ koleksi: 'batchMasuk', data: { id: 'bT91', tanggal: '2026-09-03', jam: '08:00', pemasok: 'PEMASOK CONTOH', caraBayar: 'utang', biayaBongkar: 0, merkList: [
    { id: '1', merk: 'Timbang', satuan: 'karung', jumlahKarung: 2, beratKarung: 50, totalKg: 99, kgTerima: 99, hargaPerKg: 14000, subtotalHarga: 1400000, sampelKarung: 2, sampelKg: 99 }] } },
  { koleksi: 'batchMasuk', data: { id: 'bT92', tanggal: '2026-09-04', jam: '08:00', pemasok: 'PEMASOK CONTOH', caraBayar: 'utang', biayaBongkar: 0, merkList: [
    { id: '1', merk: 'Timbang', satuan: 'karung', jumlahKarung: 3, beratKarung: 50, totalKg: 150, kgTerima: 150, hargaPerKg: 14000, subtotalHarga: 2100000, timbangKg: 150 }] } }]);
baru(null); masuk('karung', 'Timbang', 2, 50); terap(parkir(s));
var iBA = masuk('karung', 'Timbang', 1, 50).id; terap(setelBonus(s, iBA, 5, 'L')); terap(pasangKantong(s, iBA, KANTONG_OTOMATIS)); var tBA = baris(iBA).trx;
var dBA = dokP(nota())[0]; var mBA = hitungStokKarungPerMerk().Timbang;
ok('KB18: karung berat asli: keranjang sementara 50 kg (sesudah struk parkir), nota memotong karung terdepan 49,5 kg + bonus — modal pasti = modal per kg × kg pasti + kantong gratis 305 (tidak hilang)',
  baAda('Timbang') && mBA.metode !== 'fifo' && Math.abs(tBA.totalKg - tBA.bonusKg - 50) < 0.001 && Math.abs(dBA.totalKg - dBA.bonusKg - 49.5) < 0.001 && dBA.biayaKemasanLiteran === 305
  && dBA.hppTotalSaatJual === Math.round(mBA.hppTerakhirPerKg * dBA.totalKg) + 305, J([tBA, dBA, mBA.hppTerakhirPerKg, mBA.metode]));
print(J({ lulus: lulus, gagal: gagal }));
"""

# ---- LAYAR: jual.js asli di jsc (tiruan peramban, pola uji_jual_nego) — tombol kantong & bonus di baris keranjang, lembar Kantong & lembar Bonus
LAYAR = uji_rak_inkremental.BANTU + r"""
var OWN = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'uid-owner' }; var BEN = { jenis: 'aktif', peran: 'ben', nama: 'Ben Contoh', uid: 'uid-ben' }; var akunKini = OWN;
var opsiJ = { akun: function () { return akunKini; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, statusTeks: function () { return ''; }, statusAwas: function () { return false; },
  statusRingkas: function () { return ''; }, versiData: function () { return __versi; }, pemegang: function () { return null; }, bukaStok: null };
var aJ = __akar(); var JL = pasangLayarJual(aJ, opsiJ); JL.keadaan.setel({ jalur: 'literan', sekarang: new Date(Date.now()) });
var sJ = function () { return JL.keadaan.baca(); }; var H = function () { return aJ.__html || ''; };
var rk = function () { var s = sJ(); sinkronKeranjang(s); return susunRak(s); };
var taruh = function (jalur, kunci, n, berat) { var c = rk()[jalur].filter(function (x) { return x.kunci === kunci && (!berat || x.berat === berat); })[0]; var m = masukkan(Object.assign({}, sJ(), { pilih: c }), n); JL.keadaan.setel({ keranjang: m.keranjang, urutBaris: m.urutBaris }); return sJ().keranjang[sJ().keranjang.length - 1].id; };
var rakDisusun = function (f) { __hitung = {}; f(); return (__hitung.susunRakLanjut || 0) + (__hitung.susunRak || 0); };
var potong = function (k) { var i = H().indexOf(k); return i < 0 ? '(tidak ada ' + k + ')' : H().slice(i, i + 1600); };
// ---- kantong literan (Tawon dijual literan LANGSUNG)
var id = taruh('literan', 'Tawon', 5);
ok('layar: baris literan punya tombol kantong ("kantong otomatis · 1 × Paper bag 5 liter") & tombol "+ bonus"', H().indexOf('data-aksi="bukaKantong" data-id="' + id + '"') >= 0 && H().indexOf('kantong otomatis · 1 × Paper bag 5 liter') >= 0
  && H().indexOf('data-aksi="bukaBonus" data-id="' + id + '"') >= 0 && H().indexOf('1 × Paper bag 5 liter gratis') >= 0, potong('data-k="baris-' + id));
aJ.__aksi.bukaKantong({ id: id });
ok('layar: lembar Kantong: paper bag 5 & 10 L, karung bekas, kantong kemasan yang bukunya berisi (Kembang/BMW 5 kg gabungan lama · buku 30); pilihan bawaan = kantong sekarang; Otomatis & Tanpa kantong',
  sJ().lembar === 'kantong' && sJ().kantongId === id && sJ().ktJenis === 'paperbag5l' && H().indexOf('data-k="lembar-kantong"') >= 0 && H().indexOf('data-k="kt-paperbag10l"') >= 0 && H().indexOf('data-k="kt-karungbekas"') >= 0
  && H().indexOf('data-k="kt-5kg_kembangbmw"') >= 0 && H().indexOf('buku 30 lembar') >= 0 && H().indexOf('data-aksi="ktOtomatis"') >= 0 && H().indexOf('data-aksi="ktTanpa"') >= 0, potong('lembar-kantong'));
aJ.__aksi.ktPilih({ jenis: '5kg_kembangbmw' }); aJ.__aksi.ktLembar({ d: 1 });
var tombolKt = function (j) { var i = H().indexOf('data-k="kt-' + j + '"'); return i < 0 ? '(tidak ada kt-' + j + ')' : H().slice(i, H().indexOf('</div>', i)); };
ok('layar: Kembang/BMW 5 kg · 2 lembar · Gratis → kalimat biaya toko "Rp1.125 × 2 = Rp2.250"', sJ().ktLembar === 2 && /Rp1\.125 × 2 = Rp2\.250 jadi biaya toko/.test(H()), potong('kt-ket'));
ok('layar: Gratis → paper bag di lembar Kantong "tidak dibatasi buku" (aturan lama: kantong gratis paper bag tidak dibatasi)', tombolKt('paperbag10l').indexOf('tidak dibatasi buku') >= 0, tombolKt('paperbag10l'));
var nRak = rakDisusun(function () { aJ.__aksi.ktPakai(); });
ok('layar: PAKAI → lembar tertutup, kantong melekat, baris menyebut "2 × Kantong Kembang/BMW 5 kg (gabungan lama) gratis", tombol kantong menyala; rak disusun ulang (buku kantong dipegang)',
  sJ().lembar === null && sJ().keranjang[0].trx.kantongDipilih === true && H().indexOf('2 × Kantong Kembang/BMW 5 kg (gabungan lama) gratis') >= 0 && /class="pil nyala" data-aksi="bukaKantong"/.test(H()) && nRak > 0, J([sJ().kabar, nRak]));
aJ.__aksi.bukaKantong({ id: id });
ok('layar: membuka lagi → pilihan & lembar yang sedang dipakai terpilih', sJ().ktJenis === '5kg_kembangbmw' && sJ().ktLembar === 2 && sJ().ktDijual === false, J([sJ().ktJenis, sJ().ktLembar]));
aJ.__aksi.ktDijual({ v: '1' }); aJ.__aksi.ktLembar({ d: -1 });
ok('layar: Dijual → kalimat harga jual "Rp2.000 × 1 lembar = Rp2.000"', /Rp2\.000 × 1 lembar = Rp2\.000/.test(H()), potong('kt-ket'));
ok('layar: Dijual → paper bag di lembar Kantong menyebut sisa bukunya ("buku N lembar", batas yang ditegakkan PAKAI), karung bekas tetap tidak dibatasi',
  /buku \d+ lembar/.test(tombolKt('paperbag10l')) && tombolKt('karungbekas').indexOf('tidak dibatasi buku') >= 0, J([tombolKt('paperbag10l'), tombolKt('karungbekas')]));
aJ.__aksi.ktPakai();
ok('layar: dijual → baris wadah sendiri di keranjang ("kantong untuk literan di atasnya"), tombol kantong "✓ kantong dijual · 1 × …"', sJ().keranjang.length === 2 && sJ().keranjang[1].trx.jenis === 'wadah' && H().indexOf('kantong untuk literan di atasnya') >= 0 && H().indexOf('✓ kantong dijual · 1 × Kantong Kembang/BMW 5 kg') >= 0, J(sJ().keranjang.map(function (b) { return b.trx.jenis; })));
aJ.__aksi.bukaKantong({ id: id });
ok('layar: membuka lagi kantong yang DIJUAL → pilihan, lembar & "dijual" terpilih (baris literannya sendiri tanpa kantong)', sJ().ktJenis === '5kg_kembangbmw' && sJ().ktLembar === 1 && sJ().ktDijual === true, J([sJ().ktJenis, sJ().ktLembar, sJ().ktDijual]));
JL.keadaan.setel({ lembar: null }); aJ.__aksi.tambahBaris({ id: sJ().keranjang[1].id, langkah: 1 });
ok('layar: + di baris kantong dijual (1 → 2 lembar) → tombol kantong literannya "✓ kantong dijual · 2 × …"', sJ().keranjang[1].trx.jumlahUnit === 2 && H().indexOf('✓ kantong dijual · 2 × Kantong Kembang/BMW 5 kg') >= 0, J([sJ().kabar, sJ().keranjang.map(function (b) { return b.trx.jumlahUnit; })]));
aJ.__aksi.bukaKantong({ id: id });
ok('layar: membuka lagi sesudah lembarnya ditambah → lembar Kantong terisi 2 (bukan 1 yang lama)', sJ().ktLembar === 2 && sJ().ktDijual === true, J([sJ().ktLembar, sJ().ktDijual]));
aJ.__aksi.ktTanpa();
ok('layar: Tanpa kantong → baris wadah dibuang, tombol "✓ tanpa kantong"', sJ().keranjang.length === 1 && H().indexOf('✓ tanpa kantong') >= 0 && !sJ().keranjang[0].trx.kemasanLiteran, J(sJ().kabar));
aJ.__aksi.bukaKantong({ id: id }); aJ.__aksi.ktOtomatis();
ok('layar: Otomatis → kembali "kantong otomatis · 1 × Paper bag 5 liter"', H().indexOf('kantong otomatis · 1 × Paper bag 5 liter') >= 0 && !('kantongPilih' in sJ().keranjang[0].trx), J(sJ().keranjang[0].trx));
// ---- bonus literan
aJ.__aksi.bukaBonus({ id: id });
ok('layar: lembar Bonus literan: tombol cepat +1/+2/+3/+5 L, tuts PASANG BONUS, tanpa pilihan satuan (literan = liter)', sJ().lembar === 'bonus' && sJ().bnSatuan === 'L' && H().indexOf('data-k="lembar-bonus"') >= 0 && H().indexOf('data-aksi="bnPreset" data-n="2">+2 L') >= 0 && H().indexOf('PASANG BONUS') >= 0 && H().indexOf('data-k="bn-satuan"') < 0, potong('lembar-bonus'));
nRak = rakDisusun(function () { aJ.__aksi.bnPreset({ n: 2 }); });
ok('layar: +2 L → bonus terpasang, lembar tertutup, baris menyebut "bonus +2 L gratis (stok 7 L)", tombol "✓ bonus +2 L"; rak disusun ulang (stok ikut bonus)', sJ().lembar === null && sJ().keranjang[0].trx.bonusLiter === 2 && H().indexOf('bonus +2 L gratis (stok 7 L)') >= 0 && H().indexOf('✓ bonus +2 L') >= 0 && nRak > 0, J([sJ().kabar, nRak]));
ok('layar: rincian literan tetap kantong lalu bonus (cabang dasar): "· 1 × Paper bag 10 liter gratis · bonus +2 L gratis (stok 7 L)"', H().indexOf(' · 1 × Paper bag 10 liter gratis · bonus +2 L gratis (stok 7 L)') >= 0, potong('data-k="baris-' + id));
aJ.__aksi.bukaBonus({ id: id });
ok('layar: membuka lagi → angka bonus sekarang terisi & tombol lepas', sJ().ketik === '2' && H().indexOf('data-aksi="bnLepas"') >= 0);
aJ.__aksi.bnLepas();
ok('layar: lepas → tanpa bonus, tombol kembali "+ bonus"', !sJ().keranjang[0].trx.bonusLiter && H().indexOf('>+ bonus<') >= 0, J(sJ().kabar));
// ---- bonus karung: kasir memilih karung atau liter
JL.keadaan.setel({ keranjang: [], lembar: null }); var idK = taruh('karung', 'NG', 2, 50);
aJ.__aksi.bukaBonus({ id: idK });
ok('layar: lembar Bonus karung: pilihan "Bonus karung" / "Bonus liter", tombol cepat karung (+0,5 … +3 karung)', H().indexOf('data-k="bn-satuan"') >= 0 && H().indexOf('Bonus liter') >= 0 && H().indexOf('data-n="0.5">+0,5 karung') >= 0, potong('lembar-bonus'));
aJ.__aksi.bnSatuan({ v: 'L' }); aJ.__aksi.tuts({ t: '3' }); aJ.__aksi.bnPasang();
ok('layar: Bonus liter + ketik 3 + PASANG → karung 2 + 3 L bonus', sJ().keranjang[0].trx.bonusLiter === 3 && !sJ().keranjang[0].trx.bonusKarung && sJ().lembar === null && H().indexOf('✓ bonus +3 L') >= 0, J([sJ().kabar, sJ().keranjang[0].trx]));
// ---- kemasan: ketuk cepat +1 tetap, banyak lain lewat lembar
JL.keadaan.setel({ keranjang: [], lembar: null }); var idM = taruh('kemasan', 'Kembang|5', 1);
ok('layar: kemasan: ketuk cepat "+1 bonus" tetap ada + "bonus lain…"', H().indexOf('data-aksi="bonus" data-id="' + idM + '"') >= 0 && H().indexOf('bonus lain…') >= 0, potong('data-k="baris-' + idM));
aJ.__aksi.bukaBonus({ id: idM }); aJ.__aksi.bnPreset({ n: 3 });
ok('layar: kemasan +3 lewat lembar → "✓ bonus +3", ketuk cepat +1 disembunyikan (tidak menimpa +3 diam-diam)', sJ().keranjang[0].trx.bonusUnit === 3 && H().indexOf('✓ bonus +3') >= 0 && H().indexOf('data-aksi="bonus" data-id="' + idM + '"') < 0 && H().indexOf('bonus +3 kemasan gratis (stok 4 kemasan)') >= 0, J(sJ().kabar));
// ---- Ben: bonus lewat jatah → kartu minta owner di lembar Bonus
akunKini = BEN; JL.keadaan.setel({ keranjang: [], lembar: null, bonusMinta: null }); var idB = taruh('kemasan', 'Kembang|5', 1);
aJ.__aksi.bukaBonus({ id: idB }); aJ.__aksi.bnPreset({ n: 2 });
ok('layar Ben: bonus +2 lewat jatah → baris TIDAK berubah, kartu "minta owner" di lembar Bonus (parkir / minta owner), pita keranjang menyebut "Bonus +2"',
  !sJ().keranjang[0].trx.bonusUnit && sJ().bonusMinta && sJ().bonusMinta.n === 2 && H().indexOf('data-k="bn-minta"') >= 0 && H().indexOf('PARKIR STRUK') >= 0 && H().indexOf('Bonus +2: ') >= 0, J([sJ().kabar, sJ().bonusMinta]));
akunKini = OWN;
// ---- paket 9 Des (owner 9 Des 2026): liter bonus baris KARUNG — tombol kantong (bawaan tanpa kantong toko), lembar Kantong yang sama, adegan serok saat diberi kantong toko
JL.keadaan.setel({ keranjang: [], lembar: null, bonusMinta: null }); __adegan = []; var idKB = taruh('karung', 'Angsa', 2, 50);
ok('layar karung: tanpa bonus → TIDAK ada tombol kantong', H().indexOf('data-k="kantong-' + idKB + '"') < 0 && H().indexOf('data-k="baris-' + idKB + '"') >= 0, potong('data-k="baris-' + idKB));
aJ.__aksi.bukaBonus({ id: idKB }); aJ.__aksi.bnSatuan({ v: 'L' });
ok('layar karung: lembar Bonus "Bonus liter" → keterangan: liter bonus bawaannya tanpa kantong toko, kantong toko lewat tombol kantong di baris', H().indexOf('data-k="bn-kantong"') >= 0 && /bawaannya tanpa kantong toko/.test(H()), potong('lembar-bonus'));
aJ.__aksi.bnPreset({ n: 5 });
ok('layar karung: +5 L → tombol "kantong bonus · tanpa kantong toko" (tidak menyala), tanpa adegan', H().indexOf('data-k="kantong-' + idKB + '"') >= 0 && H().indexOf('>kantong bonus · tanpa kantong toko<') >= 0 && !/class="pil nyala" data-aksi="bukaKantong"/.test(H()) && __adegan.length === 0, potong('data-k="baris-' + idKB));
aJ.__aksi.bukaKantong({ id: idKB });
ok('layar karung: lembar Kantong yang SAMA: "Kantong bonus Angsa 50 kg", "+5 L bonus · sekarang: …", saran Paper bag 5 liter × 1 terpilih (Gratis), tombol "Tanpa kantong toko", keterangan bawaan, kantong kemasan berstok',
  sJ().lembar === 'kantong' && sJ().kantongId === idKB && sJ().ktJenis === 'paperbag5l' && sJ().ktLembar === 1 && !sJ().ktDijual && H().indexOf('Kantong bonus Angsa 50 kg') >= 0 && H().indexOf('+5 L bonus · sekarang: kantong bonus · tanpa kantong toko') >= 0
  && H().indexOf('>Tanpa kantong toko<') >= 0 && /Bawaannya TANPA kantong toko/.test(H()) && H().indexOf('data-k="kt-5kg_kembangbmw"') >= 0, potong('lembar-kantong'));
aJ.__aksi.ktOtomatis();
var rinciKB = potong('data-k="baris-' + idKB);
ok('layar karung: Otomatis → "✓ kantong otomatis · 1 × Paper bag 5 liter gratis" menyala, rincian "bonus +5 L gratis … · kantong bonus …" (bonus dulu, baru kantongnya), lembar tertutup, ADEGAN serok dari karung ke paper bag',
  sJ().lembar === null && H().indexOf('✓ kantong otomatis · 1 × Paper bag 5 liter gratis') >= 0 && /class="pil nyala" data-aksi="bukaKantong"/.test(H()) && rinciKB.indexOf(' · bonus +5 L gratis') >= 0
  && rinciKB.indexOf(' · bonus +5 L gratis') < rinciKB.indexOf(' · kantong bonus 1 × Paper bag 5 liter gratis')
  && __adegan.length === 1 && __adegan[0].dariKarung === true && __adegan[0].kemasanLiteran === 'paperbag5l' && __adegan[0].jumlahTeks === '+5 L bonus', J([sJ().kabar, __adegan]));
aJ.__aksi.bukaBonus({ id: idKB });
ok('layar karung: lembar Bonus sesudah kantong otomatis → keterangan menyebut kantong bonus yang dipakai ("Kantong bonus sekarang: kantong otomatis · 1 × Paper bag 5 liter gratis — ikut liter bonusnya"), bukan bawaannya',
  sJ().lembar === 'bonus' && sJ().bnSatuan === 'L' && potong('data-k="bn-kantong"').indexOf('Kantong bonus sekarang: kantong otomatis · 1 × Paper bag 5 liter gratis — ikut liter bonusnya') >= 0 && !/bawaannya tanpa kantong toko/.test(potong('data-k="bn-kantong"').slice(0, 300)), potong('data-k="bn-kantong"'));
JL.keadaan.setel({ lembar: null });
aJ.__aksi.bukaKantong({ id: idKB }); aJ.__aksi.ktPilih({ jenis: '5kg_kembangbmw' }); aJ.__aksi.ktDijual({ v: '1' }); aJ.__aksi.ktPakai();
ok('layar karung: Kembang/BMW 5 kg DIJUAL → baris wadah sendiri "kantong untuk bonus liter di atasnya", tombol "✓ kantong dijual · 1 × …", adegan kedua (kantong yang dijual)',
  sJ().keranjang.length === 2 && H().indexOf('kantong untuk bonus liter di atasnya') >= 0 && H().indexOf('✓ kantong dijual · 1 × Kantong Kembang/BMW 5 kg') >= 0 && __adegan.length === 2 && __adegan[1].kemasanLiteran === '5kg_kembangbmw', J([sJ().kabar, sJ().keranjang.length]));
aJ.__aksi.bukaKantong({ id: idKB });
ok('layar karung: membuka lagi → kantong dijual terpilih (jenis, lembar, Dijual)', sJ().ktJenis === '5kg_kembangbmw' && sJ().ktLembar === 1 && sJ().ktDijual === true, J([sJ().ktJenis, sJ().ktLembar, sJ().ktDijual]));
aJ.__aksi.ktTanpa();
ok('layar karung: "Tanpa kantong toko" → baris wadah dibuang, kembali "kantong bonus · tanpa kantong toko", tanpa adegan baru', sJ().keranjang.length === 1 && H().indexOf('>kantong bonus · tanpa kantong toko<') >= 0 && __adegan.length === 2, J(sJ().kabar));
aJ.__aksi.bukaBonus({ id: idKB }); aJ.__aksi.bnSatuan({ v: 'karung' }); aJ.__aksi.bnPreset({ n: 1 });
ok('layar karung: bonus diganti +1 karung → tombol kantong hilang', sJ().keranjang[0].trx.bonusKarung === 1 && H().indexOf('data-k="kantong-' + idKB + '"') < 0, potong('data-k="baris-' + idKB));
var idLT = taruh('literan', 'Tawon', 5); aJ.__aksi.bukaKantong({ id: idLT }); aJ.__aksi.ktPilih({ jenis: 'paperbag10l' }); aJ.__aksi.ktPakai(); aJ.__aksi.bukaKantong({ id: idLT }); aJ.__aksi.ktOtomatis();
ok('layar: kantong baris LITERAN dipilih / otomatis → tanpa adegan tambahan (seperti cabang dasar; adegan kantong hanya untuk liter bonus karung)', sJ().keranjang[1].trx.jenis === 'literan' && __adegan.length === 2, J(__adegan));
print(J({ lulus: lulus, gagal: gagal }));
"""

JAM_A = "var __KINI = new Date('2026-10-07T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"


def _jalan_satu(teks, kotak, skenario, jam):
    js = bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(jam + js + '\nvar KOTAK = ' + json.dumps(kotak) + ';\n' + skenario); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return 0, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(out); return h['lulus'], h['gagal']


def jalan(teks):
    l1, g1 = _jalan_satu(teks, KOTAK_A, SKENARIO_A, JAM_A)
    l2, g2 = _jalan_satu(teks, KOTAK_W, SKENARIO_W, uji_rak_inkremental.JAM_TETAP)
    l3, g3 = _jalan_satu(teks, KOTAK_A, SKENARIO_KB, JAM_A)   # paket 9 Des: kantong liter bonus baris karung
    l4, g4, _nota = _nota_staf(teks)   # tinjauan 9 Des: nota Ben & karyawan berkantong + penjaga perangkat (dokumennya dinilai rules di jalan_hak_tablet)
    return l1 + l2 + l3 + l4, g1 + ['WADAH: ' + x for x in g2] + ['KARUNG: ' + x for x in g3] + g4


# ---- BERANDA (A3b): Beranda (ringkasan-logika, LL-11) menulis baris nota dengan rwTeksBaris Jual › Riwayat — kalimat bonus & kantong datang dari struk-logika.
# Bundel uji Beranda tidak menyebut struk-logika; bundel_baru.lengkapi menambahkannya bersama Riwayat (ST_PEMAKAI) — tanpa itu Beranda jatuh "Can't find
# variable: stBonus" (di peramban modul ES mengimpornya sendiri).
MODUL_BERANDA = bundel_baru.MODUL_DATA + ['baru/js/inti/format.js', 'baru/js/layar/ringkasan-logika.js']   # = alat-uji/uji_ringkasan_baru.py MODUL
BERANDA = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 600) : '')); }
var J = function (x) { return JSON.stringify(x); };
var t = [{ jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 12, bonusLiter: 2, kantongDipilih: true, kemasanLiteran: '10kg_kembang', jumlahKemasanLiteranDipakai: 1 },
  { jenis: 'karung', merkSumber: 'Angsa', beratKarungAcuan: 50, jumlahKarung: 3, bonusKarung: 1, totalKg: 150 },
  { jenis: 'literan', merkSumber: 'Angsa', jumlahLiter: 7, kemasanLiteran: 'paperbag10l', jumlahKemasanLiteranDipakai: 1 }].map(rwTeksBaris);
ok('BERANDA: bundel Beranda (Riwayat ikut otomatis, struk-logika ikut bersamanya) menulis nota berbonus & berkantong dengan kalimat struk: "Angsa 12 L · +2 L bonus (gratis) · Kantong Kembang 10 kg (gratis)", karung "… × 3 · +1 karung bonus (gratis)", kantong otomatis tidak disebut',
  t[0] === 'Angsa 12 L · +2 L bonus (gratis) · Kantong Kembang 10 kg (gratis)' && t[1] === 'Angsa karung 50 kg × 3 · +1 karung bonus (gratis)' && t[2] === 'Angsa 7 L', J(t));
print(J({ lulus: lulus, gagal: gagal }));
"""


def jalan_beranda():
    if any(x.endswith('struk-logika.js') for x in MODUL_BERANDA): return 0, ['BERANDA: daftar modul Beranda kini menyebut struk-logika sendiri — skenario ini tidak lagi menguji ikut-otomatisnya']
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(bundel_baru.bundel(MODUL_BERANDA) + '\n' + BERANDA); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return 0, ['BERANDA: JSC JATUH ' + (r.stderr or r.stdout)[-600:]]
    h = json.loads(out); return h['lulus'], h['gagal']


# kontrol bundel (bukan teks modul): struk-logika tidak ikut bersama Riwayat → Beranda wajib jatuh / gagal
RUSAK_BUNDEL = [
    ('kalimat bonus struk tidak ikut bersama Riwayat (bundel Beranda tanpa struk-logika)', ()),
]


REKAM_ADEGAN = "var adeganSerok = function () { return ''; };"   # tiruan adegan.js di bundel layar → perekam (paket 9 Des: adegan serok kantong liter bonus)


def jalan_layar(ganti_layar=None):
    js, lay, _app = uji_cache_chip_literan.bundel(ganti_layar)
    lay = lay.replace("var bukanOwner = function () { return false; };", "var bukanOwner = function (a) { return !!a && a.jenis !== 'owner'; };")
    if lay.count(REKAM_ADEGAN) != 1: return 0, ['LAYAR: tiruan adeganSerok tidak ditemukan sekali di bundel layar (' + str(lay.count(REKAM_ADEGAN)) + '×)']
    lay = 'var __adegan = [];\n' + lay.replace(REKAM_ADEGAN, "var adeganSerok = function (o) { __adegan.push(o); return 0; };")
    h, e = uji_wadah_bernama.jalan(uji_rak_inkremental.JAM_TETAP + js + uji_cache_chip_literan.PROKSI + lay + '\nvar KOTAK = ' + json.dumps(uji_rak_inkremental.KOTAK) + ';\n' + LAYAR)
    if h is None: return 0, ['LAYAR: JSC JATUH ' + e]
    return h['lulus'], ['LAYAR: ' + x for x in h['gagal']]


def muat():
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in MODUL)


# ---- paket 9 Des: hak tablet staf (rules TIDAK diubah di paket ini). Kantong toko untuk liter bonus karung memotong bukunya lewat dokumen 'pakai' di
# stokBahanKemasan (kantong kemasan) atau stokBahanLiteran (paper bag / karung bekas) — nota ben & karyawan hanya sampai bila rules SEKARANG menerimanya.
# Tinjauan 9 Des: dulu dijaga dengan mencocokkan TEKS rules ("stafBuatTipe(['ben', 'karyawan'], 'pakai')") — isi stafBuat / stafBuatTipe / tglStaf yang
# berubah (mis. mewajibkan kolom yang tidak ditulis dokumen kantong) lolos. Sekarang: nota SUNGGUHAN dari jual-logika (jsc, kotak pasir) untuk Ben & karyawan —
# tiap cara kantong liter bonus (kemasan gratis, otomatis paper bag, kemasan dijual, paper bag dijual) — diberi atribusi seperti penulis pusat (akses.js
# beriAtribusiAkun) lalu TIAP dokumennya dinilai TEKS firestore.rules lewat penafsir mini (alat-uji/rules_mini.py, yang juga dipakai periksa_rules.py):
# create di koleksinya, atas nama akun itu (aksesAkun peran ben / karyawan, aktif), jam = hari nota. Penjaga perangkat akses.js dijaga skenario jsc yang sama
# (periksaKiriman atas nota itu) — kontrolnya ikut RUSAK (jsc), bukan pencocok teks.
RULES = 'firestore.rules'
SKENARIO_HAK = PEMBUKA + r"""
var nId = 9800; var W = { tanggal: '2026-10-07', jam: '10:00', kini: '2026-10-07T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var KRY = keadaanAkun('kry.contoh@tokoberasmiqbal.web.app', 'uid-kry', { uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true });
var AKSES = [{ id: 'uid-ben', uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true }, { id: 'uid-kry', uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true }];
var CARA = [{ jenis: '10kg_kembang', lembar: 1, dijual: false }, KANTONG_OTOMATIS, { jenis: '10kg_kembang', lembar: 1, dijual: true }, { jenis: 'paperbag10l', lembar: 1, dijual: true }];
var hasil = {};
[['ben', BEN], ['karyawan', KRY]].forEach(function (x) {
  var akun = x[1]; Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); }); pasok('aksesAkun', AKSES); pasok('persetujuan', []); baru(akun); var setuju = [];
  CARA.forEach(function (k) {
    var i = masuk('karung', 'Angsa', 2, 50).id; var r = setelBonus(s, i, 5, 'L');
    // bonus lewat jatah akun ini → persetujuan owner disimulasikan (seperti KB13), lalu bonus yang sama dipasang lagi
    if (r.bonusMinta) { terap(r); var m = susunMintaBonus(s, W); setuju.push(Object.assign({}, m.dokumen[0].data, { status: 'disetujui', diputusPada: W.kini })); pasok('persetujuan', setuju.slice()); r = setelBonus(s, i, 5, 'L'); }
    terap(r); var st0 = (baris(i) || { trx: {} }).trx.bonusStatus; var rk = pasangKantong(s, i, k);
    if (st0 === 'disetujui' && k && k.jenis && !k.dijual) {   // owner 10 Des: bonus disetujui → kantong gratis pilihan sendiri hanya seharga kantong otomatis
      ok('HAK ' + x[0] + ': karung 2 + 5 L bonus disetujui owner, kantong gratis ' + J(k) + ' lebih mahal dari otomatis → DITOLAK, bonusnya tetap', !rk.keranjang && /disetujui owner hanya dengan kantong otomatis/.test(rk.kabar || ''), J(rk.kabar));
      return;
    }
    terap(rk);
    ok('HAK ' + x[0] + ': karung 2 + 5 L bonus (dalam jatah / disetujui owner), kantong ' + J(k) + ' terpasang', !!rk.keranjang && ['jatah', 'disetujui'].indexOf((baris(i) || { trx: {} }).trx.bonusStatus) >= 0, J([rk.kabar, (baris(i) || { trx: {} }).trx.bonusStatus]));
  });
  var iL = masuk('literan', 'Angsa', 7).id; var rL = pasangKantong(s, iL, { jenis: '10kg_kembang', lembar: 1, dijual: false }); terap(rL);
  ok('HAK ' + x[0] + ': literan tanpa bonus + kantong kemasan gratis terpasang (pakai stokBahanKemasan dari tablet staf)', !!rL.keranjang && baris(iL).trx.kemasanLiteran === '10kg_kembang', J(rL.kabar));
  var n = susunNotaDokumen(Object.assign({}, s, { uang: 1e8 }), W); var kr = n.dokumen ? kirim(akun, n.dokumen) : { tolak: 'nota ditolak: ' + n.tolak };
  ok('HAK ' + x[0] + ': nota (penjualan + pakai kantong di stokBahanKemasan & stokBahanLiteran) lolos penjaga perangkat (akses.js periksaKiriman)', !n.tolak && !kr.tolak, J([n.tolak, kr]));
  hasil[x[0]] = { uid: akun.uid, email: akun.email, peran: akun.peran, dokumen: (n.dokumen || []).map(function (d) { return { koleksi: d.koleksi, data: beriAtribusiAkun(d.data, akun, { perangkat: 'Tablet contoh', kini: W.kini }, false) }; }) };
});
print(J({ lulus: lulus, gagal: gagal, hasil: hasil }));
"""
JAM_HAK = '2026-10-07T03:00:00Z'   # = W.kini skenario: bulan nota = bulan berjalan (tglStaf)


def _nota_staf(teks):
    """→ (lulus, gagal, {peran: {uid, email, peran, dokumen}}) — nota Ben & karyawan berkantong liter bonus dari jual-logika (jsc)."""
    js = bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(JAM_A + js + '\nvar KOTAK = ' + json.dumps(KOTAK_A) + ';\n' + SKENARIO_HAK); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return 0, ['HAK: JSC JATUH: ' + (r.stderr or r.stdout)[-900:]], {}
    h = json.loads(out); return h['lulus'], ['HAK: ' + x for x in h['gagal']], h.get('hasil') or {}


def periksa_hak_tablet(rules_teks, nota):
    """Tiap dokumen nota staf dinilai TEKS rules (rules_mini). → (lulus, gagal)."""
    import rules_mini
    try: R = rules_mini.Rules(rules_teks)
    except Exception as e: return 0, ['RULES: penafsir mini gagal membaca firestore.rules: ' + str(e)[:200]]
    jam = rules_mini.Ts.dari_iso(JAM_HAK); lulus = 0; salah = []
    for peran in ('ben', 'karyawan'):
        x = nota.get(peran)
        if not x or not x.get('dokumen'): salah.append('RULES: nota ' + peran + ' tidak terbentuk — tidak ada yang bisa dinilai'); continue
        kol = set(d['koleksi'] for d in x['dokumen'])
        if not {'penjualan', 'stokBahanKemasan', 'stokBahanLiteran'} <= kol: salah.append('RULES: nota ' + peran + ' tidak memuat ketiga koleksi (penjualan, stokBahanKemasan, stokBahanLiteran): ' + str(sorted(kol))); continue
        db = {'aksesAkun/' + x['uid']: {'uid': x['uid'], 'nama': peran.upper() + ' CONTOH', 'email': x['email'], 'peran': x['peran'], 'aktif': True}}
        for d in x['dokumen']:
            h = R.nilai('create', d['koleksi'], str(d['data'].get('id')), auth={'uid': x['uid'], 'email': x['email']}, data=d['data'], sebelum=db, jam=jam)
            if h.boleh: lulus += 1
            else: salah.append('RULES: ' + peran + ' membuat ' + d['koleksi'] + ' (' + ' '.join(str(v) for v in (d['data'].get('tipe'), d['data'].get('jenis')) if v) + ') DITOLAK teks rules sekarang — kantong liter bonus dari tablet staf tidak akan sampai' + (' · ' + h.galat if h.galat else ''))
    return lulus, salah


_NOTA_STAF = {}


def jalan_hak_tablet(ganti=None):
    """Nota staf dibentuk sekali (kode JS tidak diubah kontrol rules), lalu dinilai rules yang mungkin dirusak kontrol."""
    if 'nota' not in _NOTA_STAF: _NOTA_STAF['nota'] = _nota_staf(muat())
    nota = _NOTA_STAF['nota'][2]   # asersi jsc-nya sudah dihitung jalan()
    rules = open(os.path.join(AKAR, RULES), encoding='utf-8').read()
    for a, b in (ganti or []):
        assert rules.count(a) >= 1, 'kontrol basi: ' + a[:60]; rules = rules.replace(a, b, 1)
    return periksa_hak_tablet(rules, nota)


RUSAK_HAK = [
    ('rules: karyawan tidak boleh memakai kantong kemasan', [("pintuTulis('stokBahanKemasan', id, bulanDok(request.resource.data, 'tanggal'))) || (stafBuatTipe(['ben', 'karyawan'], 'pakai')", "pintuTulis('stokBahanKemasan', id, bulanDok(request.resource.data, 'tanggal'))) || (stafBuatTipe(['ben'], 'pakai')")]),
    ('rules: staf tidak boleh memakai paper bag / karung bekas', [("pintuTulis('stokBahanLiteran', id, bulanDok(request.resource.data, 'tanggal'))) || (stafBuatTipe(['ben', 'karyawan'], 'pakai')", "pintuTulis('stokBahanLiteran', id, bulanDok(request.resource.data, 'tanggal'))) || (false")]),
    # tinjauan 9 Des: isi fungsi pembantu yang berubah — dulu lolos pencocok teks
    ('rules: stafBuatTipe mewajibkan kolom yang tidak ditulis dokumen kantong', [("function stafBuatTipe(peranBoleh, tipe) { return stafBuat(peranBoleh) && request.resource.data.tipe == tipe; }", "function stafBuatTipe(peranBoleh, tipe) { return stafBuat(peranBoleh) && request.resource.data.tipe == tipe && request.resource.data.get('nomorSeri', '') != ''; }")]),
    ('rules: aktifDengan diperketat (karyawan tidak lagi dianggap aktif)', [("function aktifDengan(a, peranBoleh) { return a.aktif == true && peranTermasuk(a.peran, peranBoleh); }", "function aktifDengan(a, peranBoleh) { return a.aktif == true && peranTermasuk(a.peran, peranBoleh) && a.peran != 'karyawan'; }")]),
    ('rules: tglStaf menolak bulan berjalan', [("function tglStaf(f) { return bebas(bulanDok(request.resource.data, f)); }", "function tglStaf(f) { return bebas(bulanDok(request.resource.data, f)) && false; }")]),
]


JL = 'baru/js/layar/jual-logika.js'; NG = 'baru/js/layar/nego-logika.js'; AK = 'baru/js/data/akses.js'; FM = 'baru/js/inti/format.js'; WJ = 'baru/js/layar/wadah-jual-logika.js'
SL = 'baru/js/layar/struk-logika.js'; HJ = 'baru/js/layar/het-jual-logika.js'; KC = 'baru/js/layar/karcis-logika.js'; RT = 'baru/js/layar/retur-logika.js'
RUSAK = [
    # ---- owner 10 Des 2026 ("Batasi ke otomatis"): bonus disetujui owner → kantong gratis staf maksimal seharga kantong otomatis
    ('bonus disetujui: kantong gratis lebih mahal dari otomatis tidak ditolak (layar)', JL, "if (p.status === 'disetujui' && kantongLewatOtomatis(t)) {", "if (false) {"),
    ('penjaga kiriman: bonus disetujui tidak memeriksa kantongnya', AK, "return !!d.bonusSetujuId && !kantongLewatOtomatis(d);", "return !!d.bonusSetujuId;"),
    ('patokan kantong otomatis tidak ditulis (karung)', JL, "t.biayaKantongOtomatis = kantongBaris(KANTONG_OTOMATIS, bL, true).biaya; }", "}"),
    ('patokan kantong otomatis tidak ditulis (literan)', JL, "t.kantongDipilih = true; t.biayaKantongOtomatis = kantongBaris(null, fisik).biaya; }", "t.kantongDipilih = true; }"),
    ('kantong seharga otomatis dianggap lebih mahal', FM, "return Math.round(Number(d.biayaKemasanLiteran) || 0) > Math.round(Number(d.biayaKantongOtomatis) || 0);", "return Math.round(Number(d.biayaKemasanLiteran) || 0) >= Math.round(Number(d.biayaKantongOtomatis) || 0);"),
    ('kalimat tolak kantong mahal hilang (kalimat bonus umum dipakai)', JL, "    if (nu.kantongMahal) return { kabar:", "    if (false) return { kabar:"),
    # ---- kantong literan
    ('kantong pilihan kasir diabaikan (selalu aturan lama)', JL, "const K = kantongBaris(e.kantong, fisik);", "const K = kantongBaris(null, fisik);"),
    ('kantong gratis tidak masuk HPP (literan langsung)', JL, "hppTotalSaatJual: modalBarisKarung(chip, totalKg, sudahKg) + biayaK, kemasanLiteran: jenisK,", "hppTotalSaatJual: modalBarisKarung(chip, totalKg, sudahKg), kemasanLiteran: jenisK,"),
    ('kantong gratis tidak masuk HPP (literan wadah)', JL, "a + hppKeluar(stok[x.merk], x.kg, sudahPer(x.merk)), 0)) + biayaK; }", "a + hppKeluar(stok[x.merk], x.kg, sudahPer(x.merk)), 0)); }"),   # SBW-3: modal literan wadah FIFO per isi ulang
    ('kantong kemasan dipotong dari buku literan', JL, "dokumen.push({ koleksi: koleksiKantongLiteran(d.kemasanLiteran), data:", "dokumen.push({ koleksi: 'stokBahanLiteran', data:"),
    ('pilihan kantong cuma paper bag & karung bekas', WJ, "filter((d) => (d.koleksi === 'stokBahanLiteran' && !(kbAdalah(d.jenis) && d.jenis !== KB_CAMPUR)) || stokWadah(d.jenis).sisaBuku > 0)", "filter((d) => d.koleksi === 'stokBahanLiteran')"),   # owner 15 Des: + karung bekas per merek bersisa
    ('pilihan kantong ikut menampilkan buku kosong', WJ, "filter((d) => (d.koleksi === 'stokBahanLiteran' && !(kbAdalah(d.jenis) && d.jenis !== KB_CAMPUR)) || stokWadah(d.jenis).sisaBuku > 0)", "filter((d) => true)"),
    ('lembar Kantong: sisa buku paper bag DIJUAL tidak dihitung', WJ, "sisaDijual: bebasWadah(d.jenis, dp),", "sisaDijual: null,"),
    ('lembar Kantong: keterangan sisa buku mengabaikan cara Dijual', WJ, "const n = d ? (dijual ? d.sisaDijual : d.sisa) : null;", "const n = d ? d.sisa : null;"),
    ('kantong kemasan gratis tidak dibatasi buku', JL, "if (kantongDibatasi(jenis) || pilih.dijual) {", "if (pilih.dijual) {"),
    ('kantong dijual tidak dibatasi buku (paper bag)', JL, "if (kantongDibatasi(jenis) || pilih.dijual) {", "if (kantongDibatasi(jenis)) {"),
    ('kantong pilihan tidak memegang buku (rak Wadah, parkir)', JL, "\n  + (b.trx.kantongDipilih && b.trx.kemasanLiteran === jenis ? (b.trx.jumlahKemasanLiteranDipakai || 0) : 0);", ";"),
    ('rak lanjutan buta kantong pilihan', JL, "if (t.jenis === 'wadah' || t.kemasanRepack || t.kantongDipilih) lembar", "if (t.jenis === 'wadah' || t.kemasanRepack) lembar"),
    ('kantong dijual tidak jadi baris nota', JL, " if (barisJual) keranjang.push({ id: 'b' + (++urut), trx: barisJual }); });", " });"),
    ('kantong dijual lama tertinggal saat ganti pilihan', JL, "const lain = Object.assign({}, s, { keranjang: s.keranjang.filter((x) => x.trx.kantongUntuk !== id) });", "const lain = s;"),
    ('hapus literan meninggalkan kantong dijual', JL, "const keranjang = s.keranjang.filter((x) => x.id !== id && x.trx.kantongUntuk !== id)", "const keranjang = s.keranjang.filter((x) => x.id !== id)"),
    ('hapus kantong dijual → literan diam-diam kembali ke kantong gratis', JL, "(induk && x.id === induk && x.trx.kantongPilih ? { id: x.id, trx: Object.assign({}, x.trx, { kantongPilih: { jenis: '', lembar: 0, dijual: false } }) } : x)", "x"),
    ('kolom layar kantong bocor ke nota', JL, "'hargaPas', 'kantongPilih', 'kantongUntuk'];", "'hargaPas'];"),   # JI-6: hargaPas di depan kolom kantong
    ('kantong pilihan tidak dicek ulang saat mencatat', JL, "if (b.trx.kantongDipilih && kantongDibatasi(b.trx.kemasanLiteran)) {", "if (false) {"),
    ('kantong pilihan hilang saat baris dibangun ulang', JL, "bonusLiter: t.bonusLiter || 0, bonusKarung: t.bonusKarung || 0, kantong: t.kantongPilih, kantongUntuk", "bonusLiter: t.bonusLiter || 0, bonusKarung: t.bonusKarung || 0, kantongUntuk"),
    ('ikatan kantong dijual hilang saat baris dibangun ulang (benderaBaris)', JL, "kantong: t.kantongPilih, kantongUntuk: t.kantongUntuk, sisaSetengahKg:", "kantong: t.kantongPilih, sisaSetengahKg:"),   # owner 15 Des: + sisaSetengahKg
    ('ikatan kantong dijual hilang saat baris dibangun ulang (bangunBaris)', JL, "    if (e.kantongUntuk) t.kantongUntuk = e.kantongUntuk;\n", ""),
    ('lembar kantong dijual diubah di baris wadahnya, pilihan literannya basi', JL, "induk && x.id === induk ? kantongDijualLembar(x, baru.jumlahUnit) : x)), kabar: '' };", "x)), kabar: '' };"),
    ('kantong di semua pecahan wadah (dipotong dua kali)', JL, "delete r.jumlahKemasanLiteranDipakai; delete r.kantongDipilih; delete r.biayaKantongOtomatis; }", "}"),
    # ---- ulangi nota yang kantongnya dijual (tinjauan ulangi-nota-kantong-dijual-dobel)
    ('ulangi nota: kantong dijual jadi kantong otomatis + kantong lepas (dua kantong)', JL, "const q = kantongDijualNota(p, semua[i + 1]);", "const q = null;"),
    ('ulangi nota: kantong dijual diulang lagi sebagai barang lepas', JL, " if (q) ikutLiteran[i + 1] = true;", ""),
    ('ulangi nota: kantong dijual yang gagal diulang diam-diam jadi kantong gratis otomatis', JL, "const t = pasangKantong(sn, idL, { jenis: '' }); if (t.keranjang) sn = Object.assign(sn, { keranjang: t.keranjang, urutBaris: t.urutBaris });", ""),
    ('ulangi nota: kantong literan yang dilewati tidak disebut', JL, "lewat.push(ringkasBaris(q) + ' (kantong untuk literan yang dilewati)')", "0"),
    ('ulangi nota: literan berkantong otomatis ikut dipasangkan dengan kantong lepas', JL, "p.jenis !== 'literan' || p.kemasanLiteran || !q", "p.jenis !== 'literan' || !q"),
    # ---- kalimat baris keranjang & lembar Bonus (A2)
    ('kalimat kantong dijual menyebut kantong gratis', JL, "if (P && P.dijual) return { pilih: true, pil: '✓ kantong dijual · '", "if (false) return { pilih: true, pil: '✓ kantong dijual · '"),
    ('kalimat bonus tanpa jumlah fisik', JL, "' gratis (stok ' + fisik + ')';", "' gratis';"),
    ('lembar Bonus tetap terbuka sesudah minta owner', JL, ", s.lembar === 'bonus' ? { lembar: null, bonusId: null } : {}) };", ") };"),
    # ---- bonus bebas
    ('bonus kemasan cuma +1', JL, "const bonus = bonusBulat(e.bonusUnit, 1); const unit = j + bonus;", "const bonus = e.bonusUnit ? 1 : 0; const unit = j + bonus;"),
    ('bonus liter tidak memotong stok & modal', JL, "const bL = bonusBulat(e.bonusLiter, 0.1); const fisik = bL > 0 ? Math.round((j + bL) * 1000) / 1000 : j;", "const bL = bonusBulat(e.bonusLiter, 0.1); const fisik = j;"),
    ('bonus karung tidak memotong stok', JL, "const fisik = j + bK;", "const fisik = j;"),
    ('bonus liter di karung tidak menambah kg', JL, "const totalKg = bKg > 0 ? Math.round((kgK + bKg) * 1000) / 1000 : kgK;", "const totalKg = kgK;"),
    ('kantong otomatis dari liter dibayar (bukan fisik)', JL, "const K = kantongBaris(e.kantong, fisik);", "const K = kantongBaris(e.kantong, j);"),
    ('langit-langit stok buta bonus liter', JL, "  : t.jenis === 'literan' ? Math.round((t.jumlah + (Number(t.bonusLiter) || 0)) * 1000) / 1000\n", "  : t.jenis === 'literan' ? t.jumlah\n"),
    ('bonus liter di karung tanpa satuan liter (cuma karung)', JL, "t.jenis === 'karung' ? ['karung', 'L'] : null; }", "t.jenis === 'karung' ? ['karung'] : null; }"),
    ('bonus bebas hilang saat baris dibangun ulang', JL, "bonusLiter: t.bonusLiter || 0, bonusKarung: t.bonusKarung || 0, kantong: t.kantongPilih,", "kantong: t.kantongPilih,"),
    ('ulangi nota mengulang bonus liter', JL, "Math.round(((p.jumlahLiter || 0) - (p.bonusLiter || 0)) * 1000) / 1000", "(p.jumlahLiter || 0)"),
    ('rumus bonus: liter bonus ikut dihitung dibayar', FM, "bayar: Math.round((N('jumlahLiter') - N('bonusLiter')) * 1000) / 1000, bonus: N('bonusLiter')", "bayar: N('jumlahLiter'), bonus: N('bonusLiter')"),
    ('rumus bonus: bonus liter di karung diabaikan', FM, "return { bayar, bonus: bk + (kg > 0 && perKarung > 0 ? kg / perKarung : 0) };", "return { bayar, bonus: bk };"),
    ('penjaga kiriman memutus bonus per pecahan takaran', AK, "gabungTakaranKirim(jual.map((x) => x.data || {})).forEach(", "jual.map((x) => x.data || {}).forEach("),
    ('nota tidak memutus ulang bonus jatah dengan modal pasti', JL, "if (jualJatah.length) gabungTakaran(jualJatah).forEach(", "if (false) gabungTakaran(jualJatah).forEach("),
    ('permintaan bonus tanpa satuan', NG, "bonus: B.n, bonusSatuan: B.satuan, status: 'menunggu',", "bonus: B.n, status: 'menunggu',"),
    ('persetujuan bonus berlaku untuk banyak lain', NG, "\n    && Number(m.bonus) === B.n && String(m.bonusSatuan || 'unit') === B.satuan);", ");"),
    ('papan owner menghitung bonus liter sebagai +1', NG, "const bon = !!(m && m.bonus); const nB = bon ? (Number(m.bonus) > 0 ? Number(m.bonus) : 1) : 0;", "const bon = !!(m && m.bonus); const nB = bon ? 1 : 0;"),
    ('Buku Nego tanpa satuan bonus', NG, "satuanBonus: B.satuan === 'unit' ? '' : B.satuan, totalSelisih: -nilai", "totalSelisih: -nilai"),
    ('pecahan wadah tidak membagi bonus liter', JL, "if (Number(t.bonusLiter) > 0) { r.bonusLiter = akhir ?", "if (false) { r.bonusLiter = akhir ?"),
    ('struk tidak menggabung bonus liter satu takaran', SL, "'nilaiBarangPengganti', 'bonusLiter', 'bonusNilai'].forEach(", "'nilaiBarangPengganti'].forEach("),
    ('HET: bonus liter ikut dibayar', HJ, "if (p.jenis === 'literan') return Math.max(0, Math.round(((hjAngka(p.jumlahLiter) || 0) - (hjAngka(p.bonusLiter) || 0)) * 1000) / 1000);", "if (p.jenis === 'literan') return hjAngka(p.jumlahLiter) || 0;"),
    # ---- struk & Riwayat (A3)
    ('struk menulis jumlah fisik (bonus ikut × harga)', SL, "const j = jF && bonus && p.jenis !== 'kemasan' ? { nilai: bonus.bayar, satuan: jF.satuan } : jF;", "const j = jF;"),   # kemasan: jumlahBaris (JLC-3)
    ('struk tanpa baris bonus', SL, "if (bonus) baris('  ' + bonus.teks, '', { jenis: 'rinci' });", "if (false) baris('  ' + bonus.teks, '', { jenis: 'rinci' });"),
    ('struk tanpa kantong pilihan', SL, "const kt = stKantongTeks(p); if (kt)", "const kt = ''; if (kt)"),
    ('struk ikut menulis kantong otomatis (struk bawaan berubah)', SL, "if (!p || (p.jenis !== 'literan' && p.jenis !== 'karung') || !p.kantongDipilih || !p.kemasanLiteran) return '';", "if (!p || (p.jenis !== 'literan' && p.jenis !== 'karung') || !p.kemasanLiteran) return '';"),
    ('nama kantong struk beda dari layar (gabungan lama)', SL, " + (/\\(gabungan lama\\)$/.test(String(lb)) ? ' (gabungan lama)' : '');", ";"),
    ('bonus karung disebut liter', SL, "(p.jenis === 'karung' && Number(p.bonusKarung) > 0) ? ' karung' : ' L';", "false ? ' karung' : ' L';"),
    ('15 Des: bonus kemasan tanpa kata karung lagi', SL, "const sat = p.jenis === 'kemasan' || (p.jenis", "const sat = p.jenis === 'kemasan' ? '' : (p.jenis"),
    ('Riwayat tanpa bonus & kantong', 'baru/js/layar/riwayat-logika.js', "const ekor = (bn ? ' · ' + bn.teks : '') + (stKantongTeks(p) ? ' · ' + stKantongTeks(p) : '');", "const ekor = '';"),
    # ---- batal, karcis, retur (A4)
    ('batal nota mencabut kantong pilihan dari buku literan', JL, "const hapus = baris.filter(barisBerkantong).map((p) => ({ koleksi: koleksiKantongLiteran(p.kemasanLiteran), id: p.id + 1 }));", "const hapus = baris.filter(barisBerkantong).map((p) => ({ koleksi: 'stokBahanLiteran', id: p.id + 1 }));"),
    ('rinci karcis memotong kantong kemasan dari buku literan', KC, "dokumen.push({ koleksi: koleksiKantongLiteran(d.kemasanLiteran), data: { id: d.id + 1, tipe: 'pakai', jenis: d.kemasanLiteran,", "dokumen.push({ koleksi: 'stokBahanLiteran', data: { id: d.id + 1, tipe: 'pakai', jenis: d.kemasanLiteran,"),
    ('tarik balik rincian mencabut kantong dari buku literan', KC, "if (barisBerkantong(g)) hapus.push({ koleksi: koleksiKantongLiteran(g.kemasanLiteran), id: g.id + 1 });", "if (barisBerkantong(g)) hapus.push({ koleksi: 'stokBahanLiteran', id: g.id + 1 });"),
    ('batal karcis mencabut kantong dari buku literan', KC, "[{ koleksi: koleksiKantongLiteran(p.kemasanLiteran), id: p.id + 1 }] : [];", "[{ koleksi: 'stokBahanLiteran', id: p.id + 1 }] : [];"),
    ('retur karung berbonus dihitung per kg fisik', RT, "if (t && t.jenis === 'karung' && (Number(t.bonusKarung) > 0 || Number(t.bonusLiter) > 0 || Number(t.bonusKg) > 0)) {", "if (false) {"),
    ('retur nota tunai melewati penjaga bonus karung', RT, "if (caraBayarKunci(t) !== 'kredit') return ajDasarRetur(t, rtDasarNotaBonus);", "if (caraBayarKunci(t) !== 'kredit') return ajDasarRetur(t, rtDasarNota);"),
    ('retur nota bon melewati penjaga bonus karung', RT, "const d = ajDasarRetur(Object.assign({}, t, { caraBayar: 'Tunai' }), rtDasarNotaBonus);", "const d = ajDasarRetur(Object.assign({}, t, { caraBayar: 'Tunai' }), rtDasarNota);"),
    ('tukar tidak memeriksa ulang bonus karung', RT, "  const d = ajDasarRetur(t, rtDasarNotaBonus);\n  if (!d.ok) return d.sebab;", "  const d = ajDasarRetur(t, rtDasarNota);\n  if (!d.ok) return d.sebab;"),
    # ---- paket 9 Des (owner 9 Des 2026): kantong liter BONUS baris karung
    ('karung: liter bonus bawaannya berkantong otomatis (bukan tanpa kantong toko)', JL, "  if (bawaanTanpa && !k) return { jenis: null, n: 0, biaya: 0, pilih: null };\n", ""),
    ('karung: "tanpa kantong" jadi pilihan yang tersimpan (bukan bawaan)', JL, "  if (bawaanTanpa && k && !k.otomatis && !(jenisWadah(k.jenis) && Number(k.lembar) > 0)) k = null;", ""),
    ('karung: pilihan kantong liter bonus diabaikan', JL, "const KB = bL > 0 ? kantongBaris(e.kantong, bL, true) : null;", "const KB = null;"),
    ('karung: kantong otomatis dihitung dari kg bonus (bukan liter)', JL, "const KB = bL > 0 ? kantongBaris(e.kantong, bL, true) : null;", "const KB = bL > 0 ? kantongBaris(e.kantong, bKg, true) : null;"),
    ('karung: kantong otomatis membeku (tidak ikut liter bonus yang berubah)', JL, "pilih: k && bawaanTanpa ? KANTONG_OTOMATIS : null }; }", "pilih: k && bawaanTanpa ? { jenis: jenisK || '', lembar: nK, dijual: false } : null }; }"),
    ('karung: kantong gratis tidak masuk HPP', JL, "kantongDipilih: true }); t.hppTotalSaatJual += KB.biaya;", "kantongDipilih: true });"),
    ('karung: kantong gratis tanpa tanda dipilih (struk diam, buku tidak dipegang)', JL, "jumlahKemasanLiteranDipakai: KB.n, kantongDipilih: true });", "jumlahKemasanLiteranDipakai: KB.n });"),
    ('penjaga perangkat: karyawan tidak boleh menulis buku kantong kemasan', AK, "stokBahanKemasan: ['penjagaLaci', 'karyawan'],", "stokBahanKemasan: ['penjagaLaci'],"),
    ('penjaga perangkat: ben tidak boleh menulis buku paper bag / karung bekas', AK, "stokBahanLiteran: ['penjagaLaci', 'karyawan'],", "stokBahanLiteran: ['karyawan'],"),
    ('karung berbonus liter tanpa tombol kantong', JL, "const bonusKarung = !!t && t.jenis === 'karung' && Number(t.bonusLiter) > 0;", "const bonusKarung = false;"),
    ('karung tanpa bonus liter tetap diberi kantong', JL, "if (!teksKantongBaris(b.trx)) return karung ?", "if (false) return karung ?"),
    ('karung: kantong dijual tanpa tanda bonus liter', JL, "if (karung) barisJual.kantongBonusLiter = true;", "if (false) barisJual.kantongBonusLiter = true;"),
    ('tanda kantong bonus liter hilang saat baris wadah dibangun ulang (bangunBaris)', JL, "    if (e.kantongBonusLiter) t.kantongBonusLiter = true;\n", ""),
    ('tanda kantong bonus liter hilang saat baris wadah dibangun ulang (benderaBaris)', JL, "kantongBonusLiter: t.kantongBonusLiter, ", ""),
    ('karung: kantong untuk bonus liter disebut "literan"', JL, "(ib && ib.trx.jenis === 'karung' ? 'bonus liter' : 'literan')", "'literan'"),
    ('bonus liter dilepas meninggalkan kantong dijualnya', JL, "const keranjang = buangKantongYatim(s.keranjang.map((x) => (x.id === id ? { id, trx: baru } : x)));", "const keranjang = s.keranjang.map((x) => (x.id === id ? { id, trx: baru } : x));"),
    ('ganti pembeli meninggalkan kantong yatim', JL, "const keranjang = buangKantongYatim(keranjang0); keranjang0.filter((x) => keranjang.indexOf(x) < 0).forEach((x) => ubah.push(x.trx.label + ' (kantong untuk bonus yang dilepas) dibuang'));\n  if (!ubah.length) return Object.assign(patch, { keranjang });", "const keranjang = keranjang0;\n  if (!ubah.length) return Object.assign(patch, { keranjang });"),
    ('keranjang pulihan meninggalkan kantong yatim', JL, "const keranjang = buangKantongYatim(keranjang0); keranjang0.filter((x) => keranjang.indexOf(x) < 0).forEach((x) => ubah.push(x.trx.label + ' (kantong untuk bonus yang dilepas) dibuang'));\n  if (hilang.length) return", "const keranjang = keranjang0;\n  if (hilang.length) return"),
    ('ulangi nota mengulang kantong untuk bonus liter', JL, "if (p.jenis === 'wadah' && p.kantongBonusLiter) {", "if (false) {"),
    ('nota karung: kantong tertulis "literan"', JL, "(d.jenis === 'karung' ? 'karung untuk bonus liter' : 'literan')", "'literan'"),
    ('karung berat asli: kantong gratis hilang dari modal pasti nota', JL, "if ((!st0 || st0.metode !== 'fifo') && Number(t.biayaKemasanLiteran) > 0) t.hppTotalSaatJual += Number(t.biayaKemasanLiteran);", ""),
    ('lembar Kantong karung dibuka tanpa saran aturan lama', JL, "const L = Number(t.bonusLiter) || 0; const jenis = t.kemasanLiteran || tentukanKemasanLiteran(L) || '';", "const L = Number(t.bonusLiter) || 0; const jenis = t.kemasanLiteran || '';"),
    ('lembar Kantong lupa pilihan yang dipakai (literan & karung)', JL, "return { ktJenis: P ? P.jenis : (t.kemasanLiteran || ''),", "return { ktJenis: t.kemasanLiteran || '',"),
    ('rincian karung: kantong bonus disebut sebelum bonusnya', JL, "return t && t.jenis === 'karung' ? bn + kt : kt + bn;", "return kt + bn;"),
    ('rincian literan: bonus disebut sebelum kantong (cabang dasar berubah)', JL, "return t && t.jenis === 'karung' ? bn + kt : kt + bn;", "return bn + kt;"),
    ('liter bonus diubah: kantong pilihan sendiri tetap tanpa diingatkan', JL, "const tetapSendiri = !!KK && KK.pilih &&", "const tetapSendiri = false && !!KK && KK.pilih &&"),
    ('liter bonus diubah: kantong OTOMATIS ikut diingatkan "tidak muat"', JL, "!!(P2 && P2.jenis && !P2.otomatis);", "!!P2;"),
    ('liter bonus sama: tetap diingatkan "tidak muat"', JL, " && Number(b.trx.bonusLiter) !== nn &&", " &&"),
    ('lembar Bonus: keterangan kantong selalu bawaannya', JL, "  if (!K || !K.pilih) return 'Liter bonus bawaannya", "  if (true) return 'Liter bonus bawaannya"),
    ('lembar Bonus: kantong otomatis disebut pilihan sendiri', JL, "return P && P.otomatis ? kini + ' — ikut liter bonusnya", "return false ? kini + ' — ikut liter bonusnya"),
    ('kantong gratis lewat jatah: kalimat lama "lepas bonusnya dulu" (tanpa kalimat kantong)', JL, "    if (!karenaKantong) return { kabar: nu.tolak, kabarAwas: true };\n", "    return { kabar: nu.tolak, kabarAwas: true };\n"),
    ('kantong OTOMATIS lewat jatah tanpa kalimat kantong (cuma pilihan sendiri yang disebut)', JL, "const karenaKantong = nu.bonusTolak && t1 && t1.kemasanLiteran &&", "const karenaKantong = nu.bonusTolak && t1 && !!(t1.kantongPilih && t1.kantongPilih.jenis) && t1.kemasanLiteran &&"),
    ('kalimat kantong lewat jatah walau bonusnya sendiri sudah tidak sah ("bonusnya tetap" bohong)', JL, " && !negoUlang(lain, bangunUlang(b, chip, b.trx.jumlah, lain), id).tolak;", ";"),
    ('batal nota / karcis: kantong liter bonus karung tidak dicabut', WJ, "(p.jenis === 'literan' || p.jenis === 'karung') && !!p.kemasanLiteran", "p.jenis === 'literan' && !!p.kemasanLiteran"),
    ('rinci karcis: kantong karung tertulis tanpa asalnya', KC, "(d.jenis === 'karung' ? 'karung untuk bonus liter ' : '')", "''"),
    ('struk & Riwayat tanpa kantong liter bonus karung', SL, "if (!p || (p.jenis !== 'literan' && p.jenis !== 'karung') || !p.kantongDipilih", "if (!p || p.jenis !== 'literan' || !p.kantongDipilih"),
    ('HET: bonus karung ikut dibayar', HJ, "if (p.jenis === 'karung') return Math.max(0, (hjAngka(p.jumlahKarung) || 0) - (hjAngka(p.bonusKarung) || 0));", "if (p.jenis === 'karung') return hjAngka(p.jumlahKarung) || 0;"),
]

RUSAK_LAYAR = [
    ('tombol kantong hilang dari baris literan', "const K = L.teksKantongBaris(b.trx); return K ? h`", "const K = L.teksKantongBaris(b.trx); return false ? h`"),
    ('lembar Kantong tidak tergambar', "if (s.lembar === 'kantong') return gambarLembarKantong(", "if (false) return gambarLembarKantong("),
    ('PAKAI kantong mengabaikan pilihan dijual', "{ jenis: s.ktJenis, lembar: s.ktLembar, dijual: s.ktDijual }", "{ jenis: s.ktJenis, lembar: s.ktLembar, dijual: false }"),
    ('membuka lembar Kantong tanpa isi awal (pilihan yang dipakai lupa)', "set(Object.assign({ lembar: 'kantong', kantongId: id, kabar: '' }, A)); },", "set({ lembar: 'kantong', kantongId: id, kabar: '' }); },"),
    # ---- paket 9 Des: liter bonus baris karung
    ('lembar Kantong menolak baris karung', "if (!b || !L.teksKantongBaris(b.trx)) return '';\n    const kr", "if (!b || b.trx.jenis !== 'literan') return '';\n    const kr"),
    ('lembar Kantong karung berjudul seperti literan', "(kr ? 'Kantong bonus ' : 'Kantong ') + b.trx.label", "'Kantong ' + b.trx.label"),
    ('Otomatis di karung lewat jalan literan (jadi tanpa kantong)', "L.pasangKantong(SBN(), id, L.KANTONG_OTOMATIS)", "L.pasangKantong(SBN(), id, null)"),
    ('kantong toko liter bonus tanpa adegan (PAKAI)', "set(r); gerakKantongBonus(r, s.kantongId); },", "set(r); },"),
    ('kantong toko liter bonus tanpa adegan (Otomatis)', "set(r); gerakKantongBonus(r, id); },", "set(r); },"),
    ('adegan juga untuk baris yang bukan karung berkantong', "    if (!jenis) return;\n", ""),
    ('keterangan kantong liter bonus di lembar Bonus hilang', "${b.trx.jenis === 'karung' && sat === 'L' ? h`<div class=\"ket\" data-k=\"bn-kantong\"", "${false ? h`<div class=\"ket\" data-k=\"bn-kantong\""),
    ('baris kantong dijual karung disebut milik literan', "${L.teksKantongUntuk(s.keranjang, b.trx)}", "${b.trx.kantongUntuk ? ' · kantong untuk literan di atasnya' : ''}"),
    ('lembar Kantong menyebut sisa buku cara Gratis walau Dijual dipilih', "${WJ.teksSisaKantong(d, s.ktDijual)}", "${WJ.teksSisaKantong(d, false)}"),
    ('lembar Bonus: keterangan kantong kalimat tetap (tidak menyebut kantong yang dipakai)', "${L.teksKantongLembarBonus(b.trx)}", "Liter bonus bawaannya tanpa kantong toko (dituang ke wadah / karung pembeli). Perlu kantong toko? Sesudah dipasang, ketuk tombol kantong di baris karungnya — gratis atau dijual, sama dengan literan."),
    ('lembar Bonus tidak tergambar', "if (s.lembar === 'bonus') return gambarLembarBonus(", "if (false) return gambarLembarBonus("),
    ('bonus lembar diputus tanpa akun yang masuk (staf bebas jatah)', "bnPreset: ({ n }) => set(L.setelBonus(SBN(),", "bnPreset: ({ n }) => set(L.setelBonus(SB(),"),
    ('bonus karung tanpa pilihan liter', '${boleh.length > 1 ? h`<div class="tombol-baris" data-k="bn-satuan">', '${false ? h`<div class="tombol-baris" data-k="bn-satuan">'),
    ('rincian baris tanpa bonus bebas', "${L.teksBonusKantongBaris(b.trx)}", "${(L.teksKantongBaris(b.trx) || {}).ket || ''}"),
    ('rincian baris karung: kantong bonus sebelum bonusnya (urutan lama)', "${L.teksBonusKantongBaris(b.trx)}", "${(L.teksKantongBaris(b.trx) || {}).ket || ''}${L.teksBonusBaris(b.trx)}"),
    ('ketuk cepat +1 menimpa bonus banyak', "!b.trx.setengahDari && !(b.trx.bonusUnit > 1) ? h`", "!b.trx.setengahDari ? h`"),
    ('kartu minta owner tidak ada di lembar Bonus', '${m ? h`<div class="kartu" data-k="bn-minta"', '${false ? h`<div class="kartu" data-k="bn-minta"'),
    ('rak tidak disusun ulang saat bonus liter berubah', " + (b.trx.bonusLiter || b.trx.bonusKarung ? ':b' + (b.trx.bonusLiter || 0) + '/' + (b.trx.bonusKarung || 0) : '')", ""),
    ('rak tidak disusun ulang saat kantong dipilih', " + (b.trx.kantongDipilih ? ':k' + b.trx.kemasanLiteran + (b.trx.jumlahKemasanLiteranDipakai || 0) : '')", ""),
]

if __name__ == '__main__':
    teks = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b)
            l, g = jalan(T)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, a, b in RUSAK_LAYAR:
            try: l, g = jalan_layar([(a, b)])
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' — ' + str(e)); kode = 3; continue
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, ganti in RUSAK_HAK:
            try: l, g = jalan_hak_tablet(ganti)
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' — ' + str(e)); kode = 3; continue
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, pemakai in RUSAK_BUNDEL:
            asli = bundel_baru.ST_PEMAKAI; bundel_baru.ST_PEMAKAI = pemakai
            try: l, g = jalan_beranda()
            finally: bundel_baru.ST_PEMAKAI = asli
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = jalan(teks); l2, g2 = jalan_layar(); l3, g3 = jalan_beranda(); l4, g4 = jalan_hak_tablet(); g = g + g2 + g3 + g4
    print('KANTONG & BONUS BEBAS (paket 8 Des A + kantong liter bonus karung 9 Des, kotak pasir): %d lulus · %d gagal (logika %d · layar asli %d · Beranda %d · hak tablet %d)' % (l + l2 + l3 + l4, len(g), l, l2, l3, l4))
    for x in g: print('   ✗ ' + x[:700])
    sys.exit(2 if g else 0)
