#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_karung_bekas_gratis.py — KARUNG BEKAS GRATIS DARI TABLET (keputusan owner 10 Des 2026). KOTAK PASIR (angka & nama CONTOH), jsc saja, TANPA peramban.

Pembeli minta karung bekas gratis: nego tidak bisa sampai Rp0 (lantai nego mesin beku) dan Potongan nota = nego (staf ditolak). Yang dibangun:
  · baris KARUNG BEKAS dari tab Wadah di keranjang Jual punya tombol "berikan gratis" (dan kembali "jual biasa") — hanya karung bekas, owner & semua staf;
  · gratis = baris nota Rp0 bertanda wadahGratis (harga katalog tetap tercatat di hargaAsliSatuan): uang tidak bertambah, buku karung bekas tetap terpotong
    (dokumen pakai id+1 yang sama dengan dijual), modal/HPP tetap tercatat = biaya toko (laba turun sebesar modalnya); struk & Riwayat "Karung bekas × N
    (gratis)"; batal nota memulihkan buku & jatahnya; ulangi nota menyebutnya "tidak diulang"; struk parkir, keranjang pulih & ganti pembeli membawa tandanya;
  · BATAS HARIAN setelan owner (aturanToko/peran.karungGratisHarian, Menu › Toko ini › Peran & persetujuan › Atur; bawaan 5, 0 = staf tidak boleh), satu jatah SELURUH toko per hari:
    nota tercatat hari ini + nota yang sedang dicatat + keranjang & struk parkir perangkat ini; owner tidak dibatasi; lewat batas → kalimat menyebut sisa
    jatah & jalan keluarnya;
  · penjaga kiriman akses.js: karung bekas gratis staf dalam batas hari itu BUKAN nego; lewat batas / gratis untuk barang lain / tanda tanpa bentuknya /
    Rp0 tanpa tanda = nego (ditolak seperti nego lain);
  · rules v29 TIDAK diubah: nota staf berisi baris Rp0 bertanda dinilai TEKS firestore.rules lewat penafsir mini (alat-uji/rules_mini.py).
  · tinjauan 10 Des 2026: setelSumberHak app.js DIJALANKAN (nama yang dipakainya wajib diimpor), layar Menu ASLI › Peran & persetujuan › Atur DIJALANKAN
    (baris angka, ketikan, SIMPAN ATURAN, ringkasan), pil jatah lewat / habis / ditutup owner, jalur "jual biasa" staf saat jatah lewat.

    python3 alat-uji/uji_karung_bekas_gratis.py            → N lulus · 0 gagal
    python3 alat-uji/uji_karung_bekas_gratis.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam / basi)
"""
import os, sys, json, copy, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_jual_baru, uji_jual_nego, uji_rak_inkremental, uji_cache_chip_literan, uji_wadah_bernama  # noqa: E402
import uji_kantong_bonus_bebas as KB  # noqa: E402
JSC = uji_jual_nego.JSC
MODUL = KB.MODUL   # jual-logika, nego-logika, sistem-logika, akses.js, format.js, wadah-jual-logika, struk-logika (lewat Riwayat), riwayat-logika, …
for _m in ('baru/js/inti/format.js', 'baru/js/data/akses.js', 'baru/js/layar/jual-logika.js', 'baru/js/layar/nego-logika.js', 'baru/js/layar/sistem-logika.js',
           'baru/js/layar/wadah-jual-logika.js', 'baru/js/layar/struk-logika.js', 'baru/js/layar/riwayat-logika.js'):
    assert _m in MODUL, 'modul uji kurang: ' + _m

# KOTAK G = kotak pasir uji_jual_baru, karung bekas 1.000 lembar senilai Rp1.200.000 (modal Rp1.200/lembar) dengan harga jual karung bekas Rp1.800 — ANGKA CONTOH,
# sengaja bukan angka setelan toko (repo publik; tinjauan 10 Des 2026),
# kemasan Kembang 5 kg Rp72.000, kantong Kembang 5 kg dijual Rp2.000, literan Angsa Rp13.500/L.
KOTAK_G = copy.deepcopy(uji_jual_baru.KOTAK)
for _x in KOTAK_G['stokBahanLiteran']:
    if _x['jenis'] == 'karungbekas': _x['hargaTotal'] = 1200000
for _x in KOTAK_G['hargaWadah']:
    if _x['jenis'] == 'karungbekas': _x['harga'] = 1800
# KOTAK L = kotak pasir layar (uji_rak_inkremental): modal karung bekas Rp1.000/lembar, harga jual karung bekas Rp1.800 (angka contoh yang sama dengan KOTAK G)
KOTAK_L = copy.deepcopy(uji_rak_inkremental.KOTAK)
for _x in KOTAK_L['hargaWadah']:
    if _x['jenis'] == 'karungbekas': _x['harga'] = 1800
JAM_G = "var __KINI = new Date('2026-10-07T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"

PEMBUKA = KB.PEMBUKA + r"""
var nId = 9000; var W = { tanggal: '2026-10-07', jam: '10:00', kini: '2026-10-07T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var KRY = keadaanAkun('kry.contoh@tokoberasmiqbal.web.app', 'uid-kry', { uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true });
var AKSES = [{ id: 'uid-ben', uid: 'uid-ben', nama: 'Penjaga Contoh', peran: 'ben', aktif: true }, { id: 'uid-kry', uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true }];
// = app.js setelSumberHak: kisi peran + jatah nego + karung bekas gratis (batas setelan owner, lembar yang sudah tercatat per tanggal)
var hakG = function (akun) { return Object.assign(hak(akun), { karungGratis: { batas: ngAtur().karungGratis, sudah: lembarGratisTercatat } }); };
var kirimG = function (akun, dok, hk) { return periksaKiriman(akun, (dok || []).map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; }), [], hk || hakG(akun), new Date(Date.now())); };
var tindak = function (akun, dok, kg) { return tindakanKiriman((dok || []).map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false }; }), ngJatah(akun), kg); };
var ulangKotak = function (atur) { Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); }); pasok('aksesAkun', AKSES); pasok('persetujuan', []); pasok('aturanToko', atur || []); };
var hariIni = function (t) { return t === '2026-10-07'; };
var gratisDok = function (n) { return dokP(n).filter(function (d) { return d.wadahGratis; })[0]; };
var kb = function (jumlah) { return masuk('wadah', 'karungbekas', jumlah); };
ulangKotak();
"""

SKENARIO = PEMBUKA + r"""
var MODAL = stokWadah('karungbekas').modal;
ok('kotak pasir: karung bekas modal Rp1.200/lembar dari buku, harga jual Rp1.800, buku 1.000 lembar', MODAL === 1200 && susunRak(keadaanAwal()).wadah.some(function (c) { return c.kunci === 'karungbekas' && c.harga === 1800; })
  && hitungStokBahanLiteran().karungbekas.sisaPcs === 1000, J([MODAL, hitungStokBahanLiteran().karungbekas]));

// ================= S · SETELAN OWNER (Menu › Toko ini › Peran & persetujuan › Atur) =================
ok('S1: bawaan 5 lembar per hari — format KARUNG_GRATIS_BAWAAN = nego NG_BAWAAN.karungGratis = ngAtur() = setelan sistem bawaan = ssAtur(peran) = ssPeran()',
  KARUNG_GRATIS_BAWAAN === 5 && NG_BAWAAN.karungGratis === 5 && ngAtur().karungGratis === 5 && SS_ATUR_BAWAAN.peran.karungGratisHarian === 5 && ssAtur('peran').karungGratisHarian === 5 && ssPeran().karungGratisHarian === 5,
  J([KARUNG_GRATIS_BAWAAN, NG_BAWAAN.karungGratis, ngAtur().karungGratis, SS_ATUR_BAWAAN.peran.karungGratisHarian]));
var nilai = function (v) { pasok('aturanToko', [{ id: 'peran', karungGratisHarian: v }]); return ngAtur().karungGratis; };
ok('S2: setelan owner terbaca (2 · 0 · 12), kosong / minus / bukan angka = bawaan 5', nilai(2) === 2 && nilai(0) === 0 && nilai(12) === 12 && nilai('') === 5 && nilai(-1) === 5 && nilai('x') === 5 && nilai(null) === 5, J([nilai(2), nilai(0), nilai(''), nilai(-1)]));
ok('S2b: setelan pecahan (dokumen ditulis di luar SIMPAN ATURAN) dibulatkan ke lembar: 2,6 → 3 · 2,4 → 2', nilai(2.6) === 3 && nilai(2.4) === 2, J([nilai(2.6), nilai(2.4)]));
pasok('aturanToko', [{ id: 'peran', karungGratisHarian: 2 }]);
var a8 = susunAturSistem('peran', { karungGratisHarian: '8' }, W); var aSama = susunAturSistem('peran', { jatahBen: '40' }, W); var aMin = susunAturSistem('peran', { karungGratisHarian: '-1' }, W);
var aPutar = susunPutarHak('ben', 'nego', W);
ok('S3: SIMPAN ATURAN menulis karungGratisHarian (8); menyimpan setelan lain / memutar hak membawa angka lama (2); minus ditolak dengan kalimat toko',
  !a8.tolak && a8.dokumen[0].data.karungGratisHarian === 8 && !aSama.tolak && aSama.dokumen[0].data.karungGratisHarian === 2 && !aPutar.tolak && aPutar.dokumen[0].data.karungGratisHarian === 2
  && aMin.tolak === 'Karung bekas gratis per hari harus 0–100.000 lembar (0 = staf tidak boleh memberi gratis)', J([a8.tolak, aMin.tolak, aSama.dokumen && aSama.dokumen[0].data.karungGratisHarian]));
ulangKotak();

// ================= G · OWNER: berikan gratis, nota, buku, laba, struk, Riwayat, batal =================
baru(null);
var bK = masuk('kemasan', 'Kembang|5', 1); var b1 = kb(3);
ok('G1: karung bekas dari tab Wadah = baris wadah Rp5.400 (3 × 1.800), boleh diberikan gratis; kemasan tidak', b1.trx.jenis === 'wadah' && b1.trx.jenisWadah === 'karungbekas' && b1.trx.hargaTotal === 5400 && bisaKarungGratis(b1.trx) && !bisaKarungGratis(bK.trx), J(b1.trx));
var rG = toggleWadahGratis(s, b1.id); terap(rG); var tG = baris(b1.id).trx;
ok('G2: berikan gratis → baris Rp0 bertanda wadahGratis, harga katalog tetap di hargaAsli (1.800), modal 3 × 1.200 tetap di HPP, tanpa nego; owner tanpa kalimat jatah',
  tG.wadahGratis === true && tG.hargaTotal === 0 && tG.hargaSatuan === 0 && tG.hargaAsli === 1800 && tG.hppTotalSaatJual === 3600 && !tG.nego && tG.jumlahUnit === 3 && hitungTagihan(s).subtotal === 72000
  && rG.kabar === 'Karung bekas × 3 diberikan GRATIS — uang Rp0, buku karung bekas tetap berkurang 3 lembar, modal Rp3.600 jadi biaya toko', J([tG, rG.kabar]));
ok('G2: rincian baris keranjang menyebut gratis & biaya toko', teksGratisBaris(tG) === '3 lembar · GRATIS untuk pembeli — buku karung bekas berkurang 3, modal Rp3.600 jadi biaya toko', teksGratisBaris(tG));
var sPot = Object.assign({}, s, { potongan: 1000, uang: 1e6 }); var nPot = susunNotaDokumen(sPot, W); var gPot = gratisDok(nPot);
ok('G3: potongan nota tidak jatuh ke baris gratis (Rp0), pembulatan juga tidak', gPot && gPot.hargaTotal === 0 && !('potonganTransaksi' in gPot) && !('pembulatan' in gPot), J(dokP(nPot)));
var lab0 = hitungLabaRentang(hariIni); var sisa0 = hitungStokBahanLiteran().karungbekas.sisaPcs;
var n1 = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); var g1 = gratisDok(n1); var kD = dokP(n1).filter(function (d) { return d.jenis === 'kemasan'; })[0];
var p1 = n1.dokumen.filter(function (x) { return x.koleksi === 'stokBahanLiteran'; });
ok('G4: nota: baris karung bekas Rp0 bertanda (hargaAsliSatuan 1.800, tanpa negoSelisih, HPP 3.600, 3 lembar) + dokumen pakai id+1 di buku karung bekas (3 lembar) — sama dengan dijual, catatannya gratis',
  g1 && g1.wadahGratis === true && g1.hargaTotal === 0 && g1.hargaAsliSatuan === 1800 && !('negoSelisih' in g1) && g1.hppTotalSaatJual === 3600 && g1.jumlahUnit === 3 && !('hargaSatuan' in g1)
  && p1.length === 1 && p1[0].data.id === g1.id + 1 && p1[0].data.tipe === 'pakai' && p1[0].data.jenis === 'karungbekas' && p1[0].data.jumlah === 3 && p1[0].data.hargaTotal === 0
  && p1[0].data.catatan === 'Karung bekas gratis untuk pembeli di nota id ' + g1.id, J(n1.dokumen));
ok('G4: kabar nota menyebut "3 lembar karung bekas gratis", bukan "wadah dijual"', /3 lembar karung bekas gratis/.test(n1.ringkas) && !/wadah dijual/.test(n1.ringkas) && n1.totalBayar === 72000, n1.ringkas);
terapkanKeCache(n1.dokumen); var lab1 = hitungLabaRentang(hariIni);
ok('G5: sesudah tercatat: buku karung bekas turun 3, jatah hari ini terpakai 3 (lembarGratisTercatat), omzet hanya naik kemasan, laba turun sebesar modal karung bekas (biaya toko)',
  hitungStokBahanLiteran().karungbekas.sisaPcs === sisa0 - 3 && lembarGratisTercatat('2026-10-07') === 3 && lembarGratisTercatat('2026-10-06') === 0
  && lab1.omzetHitung - lab0.omzetHitung === 72000 && lab1.hpp - lab0.hpp === kD.hppTotalSaatJual + 3600 && lab1.margin - lab0.margin === 72000 - kD.hppTotalSaatJual - 3600,
  J([lab0, lab1, kD.hppTotalSaatJual]));
var N1 = notaDari({ trxId: n1.trxId }); var st1 = susunStruk(N1, stAtur(), {}); var garisG = st1.garis.filter(function (g) { return /Karung bekas/.test(g.kiri || ''); });
ok('G6: struk: satu baris "Karung bekas campur × 3 (gratis)" Rp0 (owner 15 Des: buku lama = campur), harga katalognya tidak dicetak, TOTAL tetap 72.000',
  garisG.length === 1 && garisG[0].kiri === 'Karung bekas campur × 3 (gratis)' && garisG[0].kanan === 'Rp0' && garisG[0].jenis === 'barang' && !/1\.800/.test(st1.teks) && st1.total === 72000, J(st1.garis));
ok('G7: Riwayat menulis baris yang sama: "Karung bekas campur × 3 (gratis)"; baris karung bekas dijual tetap "… × 3 lembar"',
  rwTeksBaris(g1) === 'Karung bekas campur × 3 (gratis)' && rwTeksBaris(Object.assign({}, g1, { wadahGratis: undefined, hargaTotal: 5400 })) === 'Karung bekas campur × 3 lembar', rwTeksBaris(g1));
var bt = susunPembatalan({ trxId: n1.trxId, idPenjualan: n1.idPenjualan, piutangId: null, pesanan: null, retur: null }, 'salah ketik', W);
ok('G8: batal nota: baris gratis ditandai dibatalkan & dokumen pakai karung bekasnya dicabut', bt && bt.dokumen.some(function (x) { return x.data.id === g1.id && x.data.dibatalkan; })
  && bt.hapus.some(function (x) { return x.koleksi === 'stokBahanLiteran' && String(x.id) === String(g1.id + 1); }), J(bt && bt.hapus));
terapkanKeCache(bt.dokumen.concat(bt.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })));
ok('G8: sesudah batal: buku karung bekas pulih, jatah gratis hari ini kembali 0, laba kembali', hitungStokBahanLiteran().karungbekas.sisaPcs === sisa0 && lembarGratisTercatat('2026-10-07') === 0
  && hitungLabaRentang(hariIni).margin === lab0.margin, J([hitungStokBahanLiteran().karungbekas.sisaPcs, lembarGratisTercatat('2026-10-07')]));
var rB = toggleWadahGratis(s, b1.id); terap(rB);
ok('G9: "jual biasa" → baris kembali Rp5.400 tanpa tanda gratis', !baris(b1.id).trx.wadahGratis && baris(b1.id).trx.hargaTotal === 5400 && rB.kabar === 'Karung bekas × 3 dijual biasa lagi — Rp5.400', J([baris(b1.id).trx, rB.kabar]));
terap(toggleWadahGratis(s, b1.id));
ok('G10: nego baris gratis ditolak (lembar nego tidak dibuka, harga tetap Rp0)', /tidak ditawar/.test(tolakNegoBaris(s, b1.id)) && tolakNegoBaris(s, bK.id) === ''
  && /tidak ditawar/.test(terapkanNego(s, b1.id, 1000).kabar || '') && !terapkanNego(s, b1.id, 1000).keranjang && baris(b1.id).trx.hargaTotal === 0, J(terapkanNego(s, b1.id, 1000)));
terap(ubahJumlahBaris(s, b1.id, 2));
ok('G11: lembar baris gratis ditambah (owner, tanpa batas) → 5 lembar, tetap Rp0, modal ikut 5 × 1.200', baris(b1.id).trx.jumlahUnit === 5 && baris(b1.id).trx.wadahGratis && baris(b1.id).trx.hargaTotal === 0 && baris(b1.id).trx.hppTotalSaatJual === 6000, J(baris(b1.id).trx));
terap(gantiPelanggan(s, 'Pembeli Contoh'));
ok('G12: ganti pembeli (baris dibangun ulang) membawa tanda gratis', baris(b1.id).trx.wadahGratis === true && baris(b1.id).trx.hargaTotal === 0, J(baris(b1.id).trx));
var pp = periksaPulih(Object.assign({}, s, { pulihPeriksa: [b1.id, bK.id] }));
ok('G13: keranjang pulih (dibangun ulang dari katalog sekarang) membawa tanda gratis tanpa "harga berubah"', pp && !pp.tolak && pp.keranjang.filter(function (b) { return b.id === b1.id; })[0].trx.wadahGratis === true, J(pp));
terap(parkir(s)); var bkParkir = s.antrean[0].beku.items.filter(function (b) { return b.trx.jenis === 'wadah'; })[0];
terap(pakaiAntrean(s, s.antrean[0].id));
ok('G14: struk parkir membawa tandanya & keranjang yang diambil lagi tetap gratis', bkParkir && bkParkir.trx.wadahGratis === true && s.keranjang.some(function (b) { return b.trx.wadahGratis === true && b.trx.hargaTotal === 0; }), J(s.keranjang));
// hanya karung bekas dari tab Wadah
baru(null); var bKt = masuk('wadah', '5kg_kembang', 1); var rKt = toggleWadahGratis(s, bKt.id);
var bL = masuk('literan', 'Angsa', 7); var rL = toggleWadahGratis(s, bL.id);
terap(pasangKantong(s, bL.id, { jenis: 'karungbekas', lembar: 1, dijual: true })); var bKD = s.keranjang.filter(function (b) { return b.trx.kantongUntuk === bL.id; })[0]; var rKD = toggleWadahGratis(s, bKD.id);
ok('G15: kantong kemasan dari tab Wadah & baris literan tidak bisa diberikan gratis (kalimat menyebut hanya karung bekas); karung bekas yang DIJUAL sebagai kantong literan diarahkan ke tombol kantong',
  !rKt.keranjang && /hanya karung bekas dari tab Wadah/.test(rKt.kabar) && !rL.keranjang && !bisaKarungGratis(bKD.trx) && !rKD.keranjang && /tombol kantong/.test(rKD.kabar)
  && !baris(bKt.id).trx.wadahGratis && baris(bKt.id).trx.hargaTotal === 2000, J([rKt.kabar, rKD.kabar]));
var cKt = susunRak(s).wadah.filter(function (c) { return c.kunci === '5kg_kembang'; })[0]; var tPaksa = bangunBaris(cKt, 1, s, { wadahGratis: true });
ok('G15: tanda gratis yang dipaksakan ke kantong kemasan tidak dipasang bangunBaris (tetap Rp2.000)', !tPaksa.wadahGratis && tPaksa.hargaTotal === 2000, J(tPaksa));
var cKB = susunRak(s).wadah.filter(function (c) { return c.kunci === 'karungbekas'; })[0];
var tNego = bangunBaris(cKB, 2, s, { wadahGratis: true, nego: true, hargaSatuan: 1000, negoStatus: 'jatah', negoSelisih: -500, hargaPas: 2000 });
ok('G15: bangunBaris karung bekas gratis tidak membawa nego / harga pas lama (Rp0, tanpa kolom nego)', tNego.wadahGratis === true && tNego.hargaTotal === 0 && !tNego.nego && !('negoStatus' in tNego) && !('hargaPas' in tNego), J(tNego));
var bPR = kb(2); terap(toggleWadahGratis(s, bPR.id)); terap(togglePenggantiRetur(s, bPR.id)); var tPR = baris(bPR.id).trx;
ok('G16: owner menandai baris gratis sebagai pengganti retur → tanda gratis lepas (satu tanda Rp0 per baris)', tPR.penggantiRetur === true && !tPR.wadahGratis && !bisaKarungGratis(tPR), J(tPR));
// ulangi nota: gratis tidak diulang & disebut; literan tanpa kantong yang diikuti karung bekas gratis bukan pasangan "kantong dijual"
baru(null); var bU = masuk('literan', 'Angsa', 7); terap(pasangKantong(s, bU.id, { jenis: '' })); var bU2 = kb(2); terap(toggleWadahGratis(s, bU2.id));
var nU = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); baru(null);
var rU = ulangiBarisNota(s, susunRak(s), { tanggal: '2026-10-07', baris: dokP(nU) });
ok('G17: ulangi nota: literan diulang (tanpa kantong dijual), karung bekas gratis TIDAK diulang dan disebut dengan jalan keluarnya',
  rU.keranjang && rU.keranjang.length === 1 && rU.keranjang[0].trx.jenis === 'literan' && /Karung bekas campur × 2 lembar \(gratis\) — tidak diulang, ketuk "berikan gratis" lagi bila pembeli minta/.test(rU.kabar), J([rU.kabar, rU.keranjang]));

// ================= B · STAF: batas harian seluruh toko =================
ulangKotak(); baru(BEN);
var a4 = kb(4); var rA = toggleWadahGratis(s, a4.id); terap(rA);
ok('B1: Penjaga laci memberi 4 lembar gratis (bawaan 5) → dipasang, kabar menyebut sisa jatah', baris(a4.id).trx.wadahGratis === true && /jatah gratis hari ini sisa 1 dari 5 lembar$/.test(rA.kabar), rA.kabar);
var c2 = kb(2); var rC = toggleWadahGratis(s, c2.id);
ok('B2: 2 lembar lagi → DITOLAK, baris tetap dijual; kalimat menyebut sisa jatah, hitungannya, dan jalan keluarnya',
  !rC.keranjang && rC.kabarAwas && rC.kabar === 'Jatah karung bekas gratis hari ini tinggal 1 lembar (seluruh toko 5 lembar sehari; 4 di keranjang ini), diminta 2 — kurangi jadi 1 lembar, jual biasa (Rp1.800/lembar), minta owner menambah jatahnya di Menu › Toko ini › Peran & persetujuan › Atur, atau owner yang mencatat nota ini'
  && !baris(c2.id).trx.wadahGratis && baris(c2.id).trx.hargaTotal === 3600, J([rC.kabar, baris(c2.id).trx]));
terap(ubahJumlahBaris(s, c2.id, -1)); var rC1 = toggleWadahGratis(s, c2.id); terap(rC1);
ok('B3: dikurangi jadi 1 lembar → boleh (jatah habis tepat 5)', baris(c2.id).trx.wadahGratis === true && /sisa 0 dari 5 lembar$/.test(rC1.kabar), rC1.kabar);
var rTambah = ubahJumlahBaris(s, a4.id, 1); var rKurang = ubahJumlahBaris(s, a4.id, -1);
ok('B4: + di baris gratis lewat jatah → ditolak (baris tetap 4); − selalu boleh', !rTambah.keranjang && /^Jatah karung bekas gratis hari ini tinggal 4 lembar .* diminta 5 — kurangi jadi 4 lembar/.test(rTambah.kabar || '')
  && rKurang.keranjang && rKurang.keranjang.filter(function (b) { return b.id === a4.id; })[0].trx.jumlahUnit === 3 && baris(a4.id).trx.jumlahUnit === 4, J([rTambah.kabar, rKurang.kabar]));
var nB = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); var kB = kirimG(BEN, nB.dokumen);
ok('B5: nota Penjaga laci (5 lembar gratis, jatah pas) lolos penjaga kiriman — karung bekas gratis dalam batas BUKAN nego', !nB.tolak && !kB.tolak && J(tindak(BEN, nB.dokumen, hakG(BEN).karungGratis)) === '["jualTunai"]', J([nB.tolak, kB, tindak(BEN, nB.dokumen, hakG(BEN).karungGratis)]));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'lain-1', trxId: 'lain-1', tanggal: '2026-10-07', jam: '09:00', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'wadah', jenisWadah: 'karungbekas',
  namaProduk: 'Karung bekas', jumlahUnit: 3, totalKg: 0, hargaTotal: 0, hppTotalSaatJual: 3600, hargaAsliSatuan: 1800, wadahGratis: true, oleh: 'Tablet lain' } }]);
var sN = simpanNota(Object.assign(SBN0(), { uang: 1e6 }), W); var kB2 = kirimG(BEN, nB.dokumen);
ok('B6: perangkat lain mencatat 3 lembar gratis hari ini → nota ini (5 lembar) DITAHAN saat mencatat, kalimat menyebut yang sudah tercatat; penjaga kiriman juga menolaknya (nego)',
  sN.tolak === 'Karung bekas gratis di nota ini: Jatah karung bekas gratis hari ini tinggal 2 lembar (seluruh toko 5 lembar sehari; 3 sudah tercatat di nota hari ini), diminta 5 — kurangi jadi 2 lembar, jual biasa (Rp1.800/lembar), minta owner menambah jatahnya di Menu › Toko ini › Peran & persetujuan › Atur, atau owner yang mencatat nota ini'
  && !!kB2.tolak && tindak(BEN, nB.dokumen, hakG(BEN).karungGratis).indexOf('nego') >= 0, J([sN.tolak, kB2]));
ok('B7: karyawan berbagi jatah yang SAMA (seluruh toko): sisa 2 → gratis 3 lembar ditolak, 2 lembar boleh', (function () { baru(KRY); var x = kb(3); var r = toggleWadahGratis(s, x.id); terap(ubahJumlahBaris(s, x.id, -1)); var r2 = toggleWadahGratis(s, x.id); return !r.keranjang && /tinggal 2 lembar/.test(r.kabar) && !!r2.keranjang; })(), '');
ulangKotak(); baru(BEN); var p5 = kb(5); terap(toggleWadahGratis(s, p5.id)); terap(parkir(s)); var q1 = kb(1); var rQ = toggleWadahGratis(s, q1.id);
ok('B8: struk parkir perangkat ini ikut dihitung: 5 lembar gratis diparkir → 1 lembar lagi ditolak, kalimat menyebut struk parkir', !rQ.keranjang && /tinggal 0 lembar \(seluruh toko 5 lembar sehari; 5 di struk parkir\), diminta 1 — jual biasa/.test(rQ.kabar), rQ.kabar);
ulangKotak([{ id: 'peran', karungGratisHarian: 0 }]); baru(BEN); var z1 = kb(1); var rZ = toggleWadahGratis(s, z1.id);
ok('B9: setelan owner 0 → staf tidak boleh memberi gratis, kalimatnya menyebut jalan keluar', !rZ.keranjang && rZ.kabar === 'Karung bekas gratis dari tablet ditutup owner (jatah 0 lembar per hari) — jual biasa (Rp1.800/lembar), minta owner menambah jatahnya di Menu › Toko ini › Peran & persetujuan › Atur, atau owner yang mencatat nota ini', rZ.kabar);
var J0 = { batas: 0, tercatat: 0, keranjang: 0, parkir: 0, dipakai: 0, sisa: 0, owner: false };
ok('B9b: setelan owner 0 → pil staf "gratis ditutup owner" (awas), bukan "sisa 0 dari 0"; baris yang masih gratis (mis. struk parkir lama) "✓ gratis · ditutup owner — ketuk = jual biasa"',
  J(pilGratis(J0, false)) === J({ teks: 'gratis ditutup owner', kelas: 'ng-awas' }) && J(pilGratis(Object.assign({}, J0, { keranjang: 1, dipakai: 1 }), true)) === J({ teks: '✓ gratis · ditutup owner — ketuk = jual biasa', kelas: 'awas nyala' }),
  J([pilGratis(J0, false), pilGratis(Object.assign({}, J0, { keranjang: 1, dipakai: 1 }), true)]));
baru(null); var o10 = kb(10); var rO = toggleWadahGratis(s, o10.id); terap(rO); var nO = simpanNota(Object.assign({}, s, { uang: 1e6 }), W);
ok('B10: OWNER tidak dibatasi (setelan 0): 10 lembar gratis dipasang & tercatat, tanpa kalimat jatah', !!rO.keranjang && !/jatah/.test(rO.kabar) && !nO.tolak && gratisDok(nO.nota) && gratisDok(nO.nota).jumlahUnit === 10, J([rO.kabar, nO.tolak]));
ulangKotak([{ id: 'peran', karungGratisHarian: 6 }]); terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'own-1', trxId: 'own-1', tanggal: '2026-10-07', jam: '08:00', caraBayar: 'Tunai', jenis: 'wadah', jenisWadah: 'karungbekas',
  namaProduk: 'Karung bekas', jumlahUnit: 4, totalKg: 0, hargaTotal: 0, hppTotalSaatJual: 4800, wadahGratis: true, oleh: 'Owner' } }]);
baru(BEN); var w3 = kb(3); var rW = toggleWadahGratis(s, w3.id);
ok('B11: setelan owner 6 lembar; gratis yang sudah tercatat hari ini (termasuk catatan owner) ikut terhitung seluruh toko → sisa 2', !rW.keranjang && /tinggal 2 lembar \(seluruh toko 6 lembar sehari; 4 sudah tercatat di nota hari ini\), diminta 3/.test(rW.kabar), rW.kabar);
// ---- tinjauan 10 Des 2026: jalur "jual biasa" staf, nego yang terbuka, kabar harga tawar
ulangKotak(); baru(BEN); var j2 = kb(2); terap(toggleWadahGratis(s, j2.id));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'lain-5', trxId: 'lain-5', tanggal: '2026-10-07', jam: '09:30', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'wadah', jenisWadah: 'karungbekas',
  namaProduk: 'Karung bekas', jumlahUnit: 5, totalKg: 0, hargaTotal: 0, hppTotalSaatJual: 6000, hargaAsliSatuan: 1800, wadahGratis: true, oleh: 'Tablet lain' } }]);
var J12 = jatahKarungGratis(s, null); var t12 = simpanNota(Object.assign(SBN0(), { uang: 1e6 }), W);
ok('B12: Penjaga laci memegang 2 lembar gratis, lalu tablet lain mencatat 5 lembar gratis hari ini → jatah lewat 2 (7 dari 5); BAYAR ditahan dengan kalimat jatah',
  J12.dipakai === 7 && J12.batas === 5 && J12.sisa === 0 && J12.keranjang === 2 && J12.tercatat === 5
  && t12.tolak === 'Karung bekas gratis di nota ini: Jatah karung bekas gratis hari ini tinggal 0 lembar (seluruh toko 5 lembar sehari; 5 sudah tercatat di nota hari ini), diminta 2 — jual biasa (Rp1.800/lembar), minta owner menambah jatahnya di Menu › Toko ini › Peran & persetujuan › Atur, atau owner yang mencatat nota ini',
  J([J12, t12.tolak]));
var P12g = pilGratis(J12, true), P12b = pilGratis(J12, false);
var Jpas = { batas: 5, tercatat: 3, keranjang: 2, parkir: 0, dipakai: 5, sisa: 0, owner: false }, Jsisa = { batas: 5, tercatat: 1, keranjang: 2, parkir: 0, dipakai: 3, sisa: 2, owner: false };
ok('B12: pil baris gratis saat jatah LEWAT menyebut kelebihannya (awas), bukan "sisa 0"; baris yang belum gratis: "jatah hari ini habis" (awas); pas / sisa / owner tetap',
  P12g.teks === '✓ gratis · lewat jatah 2 lembar — ketuk = jual biasa, atau kurangi' && P12g.kelas === 'awas nyala' && P12b.teks === 'berikan gratis · jatah hari ini habis (5 lembar)' && P12b.kelas === 'ng-awas'
  && pilGratis(Jpas, true).teks === '✓ gratis · ketuk = jual biasa · jatah hari ini sisa 0 dari 5' && pilGratis(Jpas, true).kelas === 'nyala' && pilGratis(Jpas, false).kelas === 'ng-awas'
  && pilGratis(Jsisa, false).teks === 'berikan gratis · jatah hari ini sisa 2 dari 5' && pilGratis(Jsisa, false).kelas === 'emas'
  && J(pilGratis({ owner: true, batas: 5, dipakai: 9, sisa: 0 }, true)) === J({ teks: '✓ gratis · ketuk = jual biasa', kelas: 'nyala' }) && J(pilGratis(null, false)) === J({ teks: 'berikan gratis', kelas: 'emas' }),
  J([P12g, P12b, pilGratis(Jpas, true), pilGratis(Jsisa, false)]));
var r12 = toggleWadahGratis(s, j2.id); terap(r12); var t12b = simpanNota(Object.assign(SBN0(), { uang: 1e6 }), W);
ok('B12: jatah lewat pun "jual biasa" SELALU boleh untuk staf (melepas gratis tidak diperiksa jatah) → baris Rp3.600, kabar biasa; nota lalu tercatat',
  !!r12.keranjang && !r12.kabarAwas && !baris(j2.id).trx.wadahGratis && baris(j2.id).trx.hargaTotal === 3600 && r12.kabar === 'Karung bekas × 2 dijual biasa lagi — Rp3.600' && !t12b.tolak && !!t12b.dokumen,
  J([r12.kabar, t12b.tolak]));
ulangKotak(); baru(null); var bn = kb(3); var rN0 = terapkanNego(s, bn.id, 1600); terap(rN0);
var rN = toggleWadahGratis(s, bn.id); terap(rN);
ok('B13: baris karung bekas yang sudah DITAWAR (Rp1.600/lembar) lalu diberikan gratis → harga tawarnya dilepas dan kabarnya menyebut itu; baris tanpa tanda nego',
  baris(bn.id).trx.wadahGratis === true && !baris(bn.id).trx.nego && baris(bn.id).trx.hargaTotal === 0
  && rN.kabar === 'Karung bekas × 3 diberikan GRATIS — uang Rp0, buku karung bekas tetap berkurang 3 lembar, modal Rp3.600 jadi biaya toko (harga tawarnya dilepas)', J([rN0.kabar, rN.kabar]));
baru(BEN); var bo = kb(1); var bl = kb(1);
var rO1 = toggleWadahGratis(Object.assign({}, s, { negoId: bo.id, negoMinta: { id: bo.id, harga: 1000 } }), bo.id);
var rO2 = toggleWadahGratis(Object.assign({}, s, { negoId: bl.id, negoMinta: { id: bl.id, harga: 1000 } }), bo.id);
ok('B14: memberi gratis menutup lembar nego & permintaan nego yang terbuka untuk BARIS ITU; nego baris lain tetap terbuka',
  rO1.negoId === null && rO1.negoMinta === null && rO2.negoId === bl.id && rO2.negoMinta && rO2.negoMinta.id === bl.id, J([rO1.negoId, rO1.negoMinta, rO2.negoId]));
ulangKotak();

// ================= K · PENJAGA KIRIMAN (akses.js) =================
baru(BEN); var k2 = kb(2); terap(toggleWadahGratis(s, k2.id)); masuk('kemasan', 'Kembang|5', 1);
var nK = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); var D = nK.dokumen; var DG = gratisDok(nK);
var ubahG = function (f) { return D.map(function (x) { return x.koleksi === 'penjualan' && x.data.id === DG.id ? { koleksi: x.koleksi, data: f(Object.assign({}, x.data)) } : x; }); };
var kgTetap = function (b, n) { return { batas: b, sudah: function () { return n; } }; };
ok('K1: nota Penjaga laci (2 gratis + kemasan) lolos; tindakannya cuma jual tunai', !kirimG(BEN, D).tolak && J(tindak(BEN, D, kgTetap(5, 0))) === '["jualTunai"]', J(kirimG(BEN, D)));
ok('K2: tepat di batas (3 tercatat + 2 = 5) lolos; lewat (4 + 2) = nego → ditolak "minta owner"', !kirimG(BEN, D, Object.assign(hak(BEN), { karungGratis: kgTetap(5, 3) })).tolak
  && kirimG(BEN, D, Object.assign(hak(BEN), { karungGratis: kgTetap(5, 4) })).tolak === KALIMAT_MINTA_OWNER && tindak(BEN, D, kgTetap(5, 4)).indexOf('nego') >= 0, '');
ok('K3: penjaga tanpa setelan karung gratis (batas tidak diketahui) → nego', kirimG(BEN, D, hak(BEN)).tolak === KALIMAT_MINTA_OWNER && tindak(BEN, D, undefined).indexOf('nego') >= 0, J(kirimG(BEN, D, hak(BEN))));
var DKt = ubahG(function (d) { d.jenisWadah = '5kg_kembang'; d.namaProduk = 'Kantong Kembang 5 kg'; return d; });
var DTanpa = ubahG(function (d) { delete d.wadahGratis; return d; });
var DBayar = ubahG(function (d) { d.hargaTotal = 3600; return d; });
var DPecah = ubahG(function (d) { d.jumlahUnit = 1.5; return d; });
var DLiteranNol = D.map(function (x) { return x.koleksi === 'penjualan' && x.data.jenis === 'kemasan' ? { koleksi: x.koleksi, data: Object.assign({}, x.data, { hargaTotal: 0 }) } : x; });
ok('K4: tanda gratis di kantong kemasan → nego', tindak(BEN, DKt, kgTetap(5, 0)).indexOf('nego') >= 0 && !!kirimG(BEN, DKt).tolak, '');
ok('K5: karung bekas Rp0 TANPA tanda → nego', tindak(BEN, DTanpa, kgTetap(5, 0)).indexOf('nego') >= 0 && !!kirimG(BEN, DTanpa).tolak, '');
ok('K6: tanda gratis tapi uangnya tidak Rp0 → nego', tindak(BEN, DBayar, kgTetap(5, 0)).indexOf('nego') >= 0, '');
ok('K7: tanda gratis lembar pecahan → nego', tindak(BEN, DPecah, kgTetap(5, 0)).indexOf('nego') >= 0, '');
ok('K8: barang lain (kemasan) Rp0 tanpa tanda → nego', tindak(BEN, DLiteranNol, kgTetap(5, 0)).indexOf('nego') >= 0 && !!kirimG(BEN, DLiteranNol).tolak, '');
var D06 = D.map(function (x) { return { koleksi: x.koleksi, data: Object.assign({}, x.data, { tanggal: '2026-10-06' }) }; });
ok('K9: hitungan per TANGGAL nota: jatah 7 Okt habis tidak menahan nota bertanggal 6 Okt', J(tindak(BEN, D06, { batas: 5, sudah: function (tg) { return tg === '2026-10-07' ? 5 : 0; } })) === '["jualTunai"]', '');
ok('K10: OWNER tidak dijaga (nota yang sama, batas habis)', kirimG(OWN, D).accessCall === 0, '');
ok('K11: nota biasa tanpa Rp0 tidak terganggu', (function () { baru(BEN); masuk('kemasan', 'Kembang|5', 1); kb(2); var n = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); return !kirimG(BEN, n.dokumen).tolak && J(tindak(BEN, n.dokumen, undefined)) === '["jualTunai"]'; })(), '');
ok('K12: satu rumus: karungGratisDalamBatas sama dengan hitungan layar (lembarKarungGratis) — 2 lembar sah, kantong / Rp0 tanpa tanda bukan',
  lembarKarungGratis(DG) === 2 && lembarKarungGratis(DKt.filter(function (x) { return x.data.id === DG.id; })[0].data) === 0 && gratisTakSah(DKt.filter(function (x) { return x.data.id === DG.id; })[0].data)
  && karungGratisDalamBatas([DG], kgTetap(2, 0)) && !karungGratisDalamBatas([DG], kgTetap(1, 0)), '');
var DPR = { id: 'pr1', tanggal: '2026-10-07', jenis: 'kemasan', namaProduk: 'Kembang', hargaTotal: 0, penggantiRetur: true, nilaiBarangPengganti: 72000 };
ok('K13: baris PENGGANTI RETUR (Rp0 tanpa tanda gratis) dilewati hitungan karung gratis — bukan nego di sini; periksaKiriman tetap menolaknya lebih dulu (owner saja)',
  karungGratisDalamBatas([DPR], kgTetap(5, 0)) && karungGratisDalamBatas([DPR, DG], kgTetap(2, 0)) && tindak(BEN, [{ koleksi: 'penjualan', data: DPR }], kgTetap(5, 0)).indexOf('nego') < 0
  && kirimG(BEN, [{ koleksi: 'penjualan', data: DPR }]).tolak === KALIMAT_MINTA_OWNER, J(tindak(BEN, [{ koleksi: 'penjualan', data: DPR }], kgTetap(5, 0))));
var DJual = Object.assign({}, DG, { wadahGratis: false, hargaTotal: 3600 });
ok('K14: tanda wadahGratis false (dijual biasa) bukan pengakuan gratis — bukan nego, walau jatahnya 0', !gratisTakSah(DJual) && lembarKarungGratis(DJual) === 0 && karungGratisDalamBatas([DJual], kgTetap(0, 0)), J(DJual));
print(J({ lulus: lulus, gagal: gagal }));
"""

# SBN0: keadaan + akun yang masuk (= jual.js SBN) untuk simpanNota di skenario B6
SKENARIO = SKENARIO.replace("var MODAL = stokWadah", "function SBN0() { return Object.assign({}, s); }\nvar MODAL = stokWadah", 1)


# ---- hak tablet: nota staf berisi karung bekas gratis dinilai TEKS firestore.rules (rules v29 TIDAK diubah; pola SKENARIO_HAK uji_kantong_bonus_bebas)
RULES = 'firestore.rules'
JAM_HAK = '2026-10-07T03:00:00Z'
SKENARIO_HAK = PEMBUKA + r"""
var hasil = {};
[['ben', BEN], ['karyawan', KRY]].forEach(function (x) {
  var akun = x[1]; ulangKotak(); baru(akun);
  var g = kb(3); var r = toggleWadahGratis(s, g.id); terap(r); masuk('kemasan', 'Kembang|5', 1);
  ok('HAK ' + x[0] + ': karung bekas 3 lembar diberikan gratis (dalam jatah 5)', !!r.keranjang && baris(g.id).trx.wadahGratis === true, J(r.kabar));
  var n = susunNotaDokumen(Object.assign({}, s, { uang: 1e8 }), W); var kr = kirimG(akun, n.dokumen);
  ok('HAK ' + x[0] + ': nota (penjualan Rp0 bertanda + kemasan + pakai karung bekas) lolos penjaga perangkat', !n.tolak && !kr.tolak, J([n.tolak, kr]));
  hasil[x[0]] = { uid: akun.uid, email: akun.email, peran: akun.peran, dokumen: (n.dokumen || []).map(function (d) { return { koleksi: d.koleksi, data: beriAtribusiAkun(d.data, akun, { perangkat: 'Tablet contoh', kini: W.kini }, false) }; }) };
});
print(J({ lulus: lulus, gagal: gagal, hasil: hasil }));
"""


def _bundel(teks):
    return bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)


def _jalan_js(teks, skenario):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(JAM_G + _bundel(teks) + '\nvar KOTAK = ' + json.dumps(KOTAK_G) + ';\n' + skenario); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return None, 'JSC JATUH: ' + (r.stderr or r.stdout)[-900:]
    return json.loads(out), ''


def jalan(teks):
    h, e = _jalan_js(teks, SKENARIO)
    if h is None: return 0, [e]
    return h['lulus'], h['gagal']


def _nota_staf(teks):
    h, e = _jalan_js(teks, SKENARIO_HAK)
    if h is None: return 0, ['HAK: ' + e], {}
    return h['lulus'], ['HAK: ' + x for x in h['gagal']], h.get('hasil') or {}


def periksa_hak_tablet(rules_teks, nota):
    """Tiap dokumen nota staf (Penjaga laci & karyawan) dinilai TEKS rules (rules_mini). → (lulus, gagal)."""
    import rules_mini
    try: R = rules_mini.Rules(rules_teks)
    except Exception as e: return 0, ['RULES: penafsir mini gagal membaca firestore.rules: ' + str(e)[:200]]
    jam = rules_mini.Ts.dari_iso(JAM_HAK); lulus = 0; salah = []
    for peran in ('ben', 'karyawan'):
        x = nota.get(peran)
        if not x or not x.get('dokumen'): salah.append('RULES: nota ' + peran + ' tidak terbentuk — tidak ada yang bisa dinilai'); continue
        gratis = [d for d in x['dokumen'] if d['koleksi'] == 'penjualan' and d['data'].get('wadahGratis') is True and d['data'].get('hargaTotal') == 0]
        pakai = [d for d in x['dokumen'] if d['koleksi'] == 'stokBahanLiteran' and d['data'].get('tipe') == 'pakai' and d['data'].get('jenis') == 'karungbekas']
        if len(gratis) != 1 or len(pakai) != 1: salah.append('RULES: nota ' + peran + ' tidak memuat baris karung bekas gratis (Rp0 bertanda) + pakai karung bekas'); continue
        db = {'aksesAkun/' + x['uid']: {'uid': x['uid'], 'nama': peran.upper() + ' CONTOH', 'email': x['email'], 'peran': x['peran'], 'aktif': True}}
        for d in x['dokumen']:
            h = R.nilai('create', d['koleksi'], str(d['data'].get('id')), auth={'uid': x['uid'], 'email': x['email']}, data=d['data'], sebelum=db, jam=jam)
            if h.boleh: lulus += 1
            else: salah.append('RULES: ' + peran + ' membuat ' + d['koleksi'] + (' (karung bekas gratis Rp0)' if d['data'].get('wadahGratis') else '') + ' DITOLAK teks rules sekarang — nota tablet tidak akan sampai' + (' · ' + h.galat if h.galat else ''))
    return lulus, salah


_NOTA = {}


def jalan_hak_tablet(ganti=None):
    """Nota staf dibentuk sekali (kode JS tidak diubah kontrol rules), lalu dinilai rules yang mungkin dirusak kontrol."""
    if 'nota' not in _NOTA: _NOTA['nota'] = _nota_staf(muat())
    l0, g0, nota = _NOTA['nota']
    rules = open(os.path.join(AKAR, RULES), encoding='utf-8').read()
    for a, b in (ganti or []):
        assert rules.count(a) >= 1, 'kontrol basi: ' + a[:60]; rules = rules.replace(a, b, 1)
    l, g = periksa_hak_tablet(rules, nota)
    return (l + l0, g0 + g) if not ganti else (l, g)


RUSAK_HAK = [
    ('rules: staf hanya boleh nota bernilai (hargaTotal > 0)', [("&& (string(d.get('caraBayar', '')).lower() != 'kredit' || peranTermasuk(a.peran, peranKredit));\n    }", "&& (string(d.get('caraBayar', '')).lower() != 'kredit' || a.peran in peranKredit) && d.get('hargaTotal', 0) > 0;\n    }")]),
    ('rules: kolom wadahGratis dilarang di nota staf', [("&& !d.keys().hasAny(['dibatalkan', 'dikoreksiOleh', 'dikoreksiPada', 'dibatalkanPada', 'namaDihapus'])", "&& !d.keys().hasAny(['dibatalkan', 'dikoreksiOleh', 'dikoreksiPada', 'dibatalkanPada', 'namaDihapus', 'wadahGratis'])")]),
    ('rules: staf tidak boleh memakai karung bekas (stokBahanLiteran pakai)', [("pintuTulis('stokBahanLiteran', id, bulanDok(request.resource.data, 'tanggal'))) || (stafBuatTipe(['ben', 'karyawan'], 'pakai')", "pintuTulis('stokBahanLiteran', id, bulanDok(request.resource.data, 'tanggal'))) || (false")]),
    ('rules: karyawan tidak boleh mencatat nota', [("(stafBuatJual(['ben', 'karyawan'], ['ben']) && tglStaf('tanggal'))", "(stafBuatJual(['ben'], ['ben']) && tglStaf('tanggal'))")]),
]


# ---- LAYAR: jual.js asli di jsc (tiruan peramban, pola uji_kantong_bonus_bebas) — tombol "berikan gratis" / "jual biasa", rincian baris, nego ditolak, jatah staf
LAYAR = uji_rak_inkremental.BANTU + r"""
var OWN = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'uid-owner' }; var BEN = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga Contoh', uid: 'uid-ben' }; var akunKini = OWN;
var opsiJ = { akun: function () { return akunKini; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, statusTeks: function () { return ''; }, statusAwas: function () { return false; },
  statusRingkas: function () { return ''; }, versiData: function () { return __versi; }, pemegang: function () { return null; }, bukaStok: null };
var aJ = __akar(); var JL = pasangLayarJual(aJ, opsiJ); JL.keadaan.setel({ jalur: 'wadah', sekarang: new Date(Date.now()) });
var sJ = function () { return JL.keadaan.baca(); }; var H = function () { return aJ.__html || ''; };
var rk = function () { var s = sJ(); sinkronKeranjang(s); return susunRak(s); };
var taruh = function (jalur, kunci, n) { var c = rk()[jalur].filter(function (x) { return x.kunci === kunci; })[0]; var m = masukkan(Object.assign({}, sJ(), { pilih: c }), n); JL.keadaan.setel({ keranjang: m.keranjang, urutBaris: m.urutBaris }); return sJ().keranjang[sJ().keranjang.length - 1].id; };
var baris = function (id) { var i = H().indexOf('data-k="baris-' + id + '"'); if (i < 0) return '(tidak ada baris ' + id + ')'; var j = H().indexOf('data-k="baris-', i + 10); return H().slice(i, j < 0 ? i + 3000 : j); };
var id = taruh('wadah', 'karungbekas', 2);
ok('layar owner: baris karung bekas punya tombol "berikan gratis" (tanpa kalimat jatah — owner tidak dibatasi)', baris(id).indexOf('data-aksi="wadahGratis" data-id="' + id + '"') >= 0 && baris(id).indexOf('>berikan gratis</span>') >= 0, baris(id));
aJ.__aksi.wadahGratis({ id: id });
ok('layar owner: ketuk → baris Rp0, tombol "✓ gratis · ketuk = jual biasa" menyala, rincian "GRATIS untuk pembeli … modal … jadi biaya toko", kabar tampil',
  sJ().keranjang[0].trx.wadahGratis === true && /class="pil nyala" data-aksi="wadahGratis"/.test(baris(id)) && baris(id).indexOf('✓ gratis · ketuk = jual biasa') >= 0
  && baris(id).indexOf('2 lembar · GRATIS untuk pembeli — buku karung bekas berkurang 2, modal Rp2.000 jadi biaya toko') >= 0 && baris(id).indexOf('data-aksi="nego" data-id="' + id + '" title="ketuk untuk nego">Rp0<') >= 0
  && /diberikan GRATIS/.test(sJ().kabar), baris(id));
aJ.__aksi.nego({ id: id });
ok('layar: ketuk harga baris gratis → lembar nego TIDAK dibuka, kabar "tidak ditawar"', sJ().lembar !== 'nego' && /tidak ditawar/.test(sJ().kabar) && sJ().kabarAwas, J([sJ().lembar, sJ().kabar]));
aJ.__aksi.wadahGratis({ id: id });
ok('layar: ketuk lagi → jual biasa (Rp3.600), tombol kembali "berikan gratis"', !sJ().keranjang[0].trx.wadahGratis && sJ().keranjang[0].trx.hargaTotal === 3600 && baris(id).indexOf('>berikan gratis</span>') >= 0, baris(id));
var idK = taruh('wadah', '5kg_kembangbmw', 1);
ok('layar: baris kantong kemasan dari tab Wadah TIDAK punya tombol gratis', baris(idK).indexOf('data-aksi="wadahGratis"') < 0 && baris(idK).indexOf('data-k="baris-' + idK + '"') >= 0, baris(idK));
akunKini = BEN; JL.keadaan.setel({ keranjang: [], lembar: null }); var idB = taruh('wadah', 'karungbekas', 6);
ok('layar Penjaga laci: tombol menyebut sisa jatah hari ini ("berikan gratis · jatah hari ini sisa 5 dari 5")', baris(idB).indexOf('berikan gratis · jatah hari ini sisa 5 dari 5') >= 0, baris(idB));
aJ.__aksi.wadahGratis({ id: idB });
ok('layar Penjaga laci: 6 lembar lewat jatah → baris tetap dijual, kabar merah menyebut sisa jatah & jalan keluar', !sJ().keranjang[0].trx.wadahGratis && sJ().kabarAwas && /^Jatah karung bekas gratis hari ini tinggal 5 lembar/.test(sJ().kabar) && H().indexOf('tinggal 5 lembar') >= 0, J(sJ().kabar));
aJ.__aksi.kurangBaris({ id: idB, langkah: 1 }); aJ.__aksi.wadahGratis({ id: idB });
ok('layar Penjaga laci: dikurangi jadi 5 → gratis, tombol "✓ gratis · ketuk = jual biasa · jatah hari ini sisa 0 dari 5"', sJ().keranjang[0].trx.wadahGratis === true && baris(idB).indexOf('✓ gratis · ketuk = jual biasa · jatah hari ini sisa 0 dari 5') >= 0, baris(idB));
aJ.__aksi.tambahBaris({ id: idB, langkah: 1 });
ok('layar Penjaga laci: + di baris gratis lewat jatah → ditolak, tetap 5 lembar', sJ().keranjang[0].trx.jumlahUnit === 5 && /tinggal 0 lembar|tinggal 5 lembar/.test(sJ().kabar) && sJ().kabarAwas, J([sJ().kabar, sJ().keranjang[0].trx.jumlahUnit]));
// tinjauan 10 Des 2026: tablet lain mencatat 2 lembar gratis sesudah baris ini (5 lembar) digratiskan → jatah lewat 2; pil menyebut kelebihannya, "jual biasa" tetap boleh
var pilB = function (id) { var h = H(); var i = h.indexOf('data-aksi="wadahGratis" data-id="' + id + '"'); if (i < 0) return '(tanpa tombol)'; var a = h.lastIndexOf('<span', i); var b = h.indexOf('</span>', i); return h.slice(a, b + 7); };
var hariL = hariIniIso(new Date(Date.now()));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'lain-L1', trxId: 'lain-L1', tanggal: hariL, jam: '09:00', caraBayar: 'Tunai', jenis: 'wadah', jenisWadah: 'karungbekas', namaProduk: 'Karung bekas', jumlahUnit: 2, totalKg: 0, hargaTotal: 0, hppTotalSaatJual: 2000, wadahGratis: true } }]);
JL.keadaan.setel({ kabar: '' });
ok('layar Penjaga laci: jatah LEWAT (2 tercatat tablet lain + 5 di keranjang, jatah 5) → pil baris gratis berwarna awas dan menyebut kelebihannya, bukan "sisa 0 dari 5"',
  pilB(idB).indexOf('class="pil awas nyala"') >= 0 && pilB(idB).indexOf('>✓ gratis · lewat jatah 2 lembar — ketuk = jual biasa, atau kurangi</span>') >= 0 && pilB(idB).indexOf('sisa 0 dari 5') < 0, pilB(idB));
aJ.__aksi.wadahGratis({ id: idB });
ok('layar Penjaga laci: jatah lewat pun ketuk "jual biasa" boleh → baris dijual (5 × Rp1.800), pil kembali "berikan gratis · jatah hari ini sisa 3 dari 5"',
  !sJ().keranjang[0].trx.wadahGratis && sJ().keranjang[0].trx.hargaTotal === 9000 && !sJ().kabarAwas && pilB(idB).indexOf('class="pil emas"') >= 0 && pilB(idB).indexOf('>berikan gratis · jatah hari ini sisa 3 dari 5</span>') >= 0, J([sJ().kabar, pilB(idB)]));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'lain-L2', trxId: 'lain-L2', tanggal: hariL, jam: '09:10', caraBayar: 'Tunai', jenis: 'wadah', jenisWadah: 'karungbekas', namaProduk: 'Karung bekas', jumlahUnit: 3, totalKg: 0, hargaTotal: 0, hppTotalSaatJual: 3000, wadahGratis: true } }]);
JL.keadaan.setel({ kabar: '' });
ok('layar Penjaga laci: jatah seluruh toko habis (5 tercatat) → pil baris dijual "berikan gratis · jatah hari ini habis (5 lembar)" berwarna awas', pilB(idB).indexOf('class="pil ng-awas"') >= 0 && pilB(idB).indexOf('>berikan gratis · jatah hari ini habis (5 lembar)</span>') >= 0, pilB(idB));
pasok('aturanToko', [{ id: 'peran', karungGratisHarian: 0 }]); JL.keadaan.setel({ keranjang: [], lembar: null, kabar: '' }); var id0 = taruh('wadah', 'karungbekas', 1);
ok('layar Penjaga laci, setelan owner 0: pil "gratis ditutup owner" berwarna awas — bukan "berikan gratis · jatah hari ini sisa 0 dari 0"',
  pilB(id0).indexOf('class="pil ng-awas"') >= 0 && pilB(id0).indexOf('>gratis ditutup owner</span>') >= 0 && H().indexOf('sisa 0 dari 0') < 0, pilB(id0));
aJ.__aksi.wadahGratis({ id: id0 });
ok('layar Penjaga laci, setelan owner 0: ketuk pil → baris tetap dijual, kabar merah menyebut jalan keluarnya', !sJ().keranjang[0].trx.wadahGratis && sJ().kabarAwas
  && sJ().kabar === 'Karung bekas gratis dari tablet ditutup owner (jatah 0 lembar per hari) — jual biasa (Rp1.800/lembar), minta owner menambah jatahnya di Menu › Toko ini › Peran & persetujuan › Atur, atau owner yang mencatat nota ini', J(sJ().kabar));
print(J({ lulus: lulus, gagal: gagal }));
"""


def jalan_layar(ganti=None):
    js, lay, _app = uji_cache_chip_literan.bundel(ganti)
    lay = lay.replace("var bukanOwner = function () { return false; };", "var bukanOwner = function (a) { return !!a && a.jenis !== 'owner'; };")
    h, e = uji_wadah_bernama.jalan(uji_rak_inkremental.JAM_TETAP + js + uji_cache_chip_literan.PROKSI + lay + '\nvar KOTAK = ' + json.dumps(KOTAK_L) + ';\n' + LAYAR)
    if h is None: return 0, ['LAYAR: JSC JATUH ' + e]
    return h['lulus'], ['LAYAR: ' + x for x in h['gagal']]


# ---- teks yang dirangkai berkas tanpa harness jsc: Menu › Toko ini › Peran & persetujuan › Atur (Atur) & penjaga kiriman di app.js. Kontrolnya merusak teks yang SAMA (bukan diam).
MN = 'baru/js/layar/menu.js'; APP = 'baru/js/app.js'
TEKS = [
    ('menu.js: Atur Peran & hak memuat angka "Karung bekas gratis per hari" (lembar, 0 = staf tidak boleh)', MN,
     ["angka('karungGratisHarian', 'Karung bekas gratis per hari, seluruh toko (staf; owner tidak dibatasi · 0 = staf tidak boleh memberi gratis)', 'lembar')",
      "karungGratisHarian: String(a.karungGratisHarian)", "karung bekas gratis ' + (P.karungGratisHarian > 0 ? P.karungGratisHarian + ' lembar/hari' : 'staf tidak boleh')"]),
    ('app.js: penjaga kiriman menerima batas & hitungan karung bekas gratis (setelan yang sama dengan layar)', APP,
     ["{ karungGratis: { batas: ngAtur().karungGratis, sudah: lembarGratisTercatat } }", "import { lembarGratisTercatat } from './layar/wadah-jual-logika.js';"]),
]


def periksa_teks(ganti=None):
    lulus = 0; gagal = []
    for nama, berkas, butir in TEKS:
        t = open(os.path.join(AKAR, berkas), encoding='utf-8').read()
        for g in (ganti or []):
            if g[0] == berkas: t = t.replace(g[1], g[2])
        hilang = [b for b in butir if t.count(b) < 1]
        if hilang: gagal.append('TEKS: ' + nama + ' — hilang: ' + hilang[0][:90])
        else: lulus += 1
    return lulus, gagal


# ---- app.js setelSumberHak DIJALANKAN (tinjauan 10 Des 2026). Fungsi yang diteruskan ke fb.setelSumberHak dipotong dari app.js lalu dijalankan di bundel uji
# (akun Penjaga laci, karyawan, owner contoh); hasilnya dipakai penjaga kiriman untuk nota karung bekas gratis. Tiap nama yang dipakai fungsi itu wajib diimpor /
# dideklarasikan app.js: impor yang hilang membuat fungsinya melempar ReferenceError, jatuh ke catch, mengembalikan {} — SEMUA kiriman staf ditolak.
import re  # noqa: E402
NAMA_SUMBER_HAK = ['akunKini', 'ssAtur', 'ngJatah', 'ngAtur', 'lembarGratisTercatat']   # paling sedikit nama ini dipakai (pemeriksa tidak lulus kosong)
BUKAN_NAMA = set('const let var return try catch if else function new typeof null undefined true false this Object Math Number String JSON Array Date'.split())


def sumber_hak_app(t):
    """Teks fungsi yang diteruskan app.js ke fb.setelSumberHak(…) (pencocok kurung). None = tidak ketemu."""
    i = t.find('fb.setelSumberHak(')
    if i < 0: return None
    j = k = i + len('fb.setelSumberHak('); d = 1
    while k < len(t) and d:
        d += 1 if t[k] == '(' else -1 if t[k] == ')' else 0; k += 1
    return t[j:k - 1] if not d else None


def nama_bebas(f):
    """Nama yang dipakai fungsi f tapi tidak dideklarasikan di dalamnya (string, kunci objek & akses properti dibuang)."""
    g = re.sub(r"'(?:[^'\\]|\\.)*'", "''", f)
    lokal = set(re.findall(r'\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)', g)) | set(re.findall(r'\bcatch\s*\(\s*([A-Za-z_$][\w$]*)', g))
    m = re.match(r'\s*\(([^)]*)\)\s*=>', g)
    if m: lokal |= set(x.strip() for x in m.group(1).split(',') if x.strip())
    g = re.sub(r'([{,]\s*)[A-Za-z_$][\w$]*\s*:', r'\1', g)   # kunci objek { kunci: nilai } bukan nama yang dipakai
    pakai = re.findall(r'(?<![\w$.])([A-Za-z_$][\w$]*)(?![\w$])', g)
    return sorted(set(pakai) - lokal - BUKAN_NAMA)


def nama_app(t):
    """Nama yang diimpor (import { … } / import * as x / import x) atau dideklarasikan di tingkat atas app.js."""
    n = set()
    for isi in re.findall(r'^import\s*\{([^}]*)\}\s*from', t, re.M):
        for x in isi.split(','):
            x = x.strip()
            if x: n.add(x.split(' as ')[-1].strip())
    n |= set(re.findall(r'^import\s+\*\s+as\s+([\w$]+)', t, re.M)) | set(re.findall(r'^import\s+([\w$]+)\s+from', t, re.M))
    n |= set(re.findall(r'^(?:export\s+)?(?:async\s+)?function\s+([\w$]+)', t, re.M)) | set(re.findall(r'^(?:export\s+)?(?:const|let|var)\s+([\w$]+)', t, re.M))
    return n


SKENARIO_APP = PEMBUKA + r"""
var jalanHak = function (akun) { var akunKini = function () { return akun; }; return (__FUNGSI__)(); };
ulangKotak(); baru(BEN); var gb = kb(2); terap(toggleWadahGratis(s, gb.id)); masuk('kemasan', 'Kembang|5', 1); var nA = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W);
var hB = jalanHak(BEN), hK = jalanHak(KRY), hO = jalanHak(OWN);
ok('APP: setelSumberHak (app.js, dijalankan) untuk Penjaga laci & karyawan memuat kisi peran, jatah nego, dan karungGratis { batas angka setelan owner (bawaan 5), sudah = hitungan lembar tercatat per tanggal }; owner = {}',
  hB.jualTunai === 'sendiri' && typeof hB.jatahNego === 'number' && hB.karungGratis && hB.karungGratis.batas === 5 && typeof hB.karungGratis.sudah === 'function' && hB.karungGratis.sudah('2026-10-07') === 0
  && hK.jualTunai === 'sendiri' && hK.karungGratis && hK.karungGratis.batas === 5 && J(hO) === '{}', J([hB, hK, hO]));
ok('APP: hak dari setelSumberHak dipakai penjaga kiriman — nota Penjaga laci (2 lembar gratis + kemasan) LOLOS; karyawan juga', !periksaKiriman(BEN, nA.dokumen.map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; }), [], hB, new Date(Date.now())).tolak
  && !periksaKiriman(KRY, nA.dokumen.map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; }), [], hK, new Date(Date.now())).tolak, J(periksaKiriman(BEN, nA.dokumen.map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; }), [], hB, new Date(Date.now()))));
pasok('aturanToko', [{ id: 'peran', karungGratisHarian: 1 }]); var h1 = jalanHak(BEN);
ok('APP: setelan owner 1 lembar terbaca setelSumberHak → nota 2 lembar gratis DITOLAK penjaga (nego)', h1.karungGratis && h1.karungGratis.batas === 1
  && !!periksaKiriman(BEN, nA.dokumen.map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; }), [], h1, new Date(Date.now())).tolak, J(h1));
print(J({ lulus: lulus, gagal: gagal }));
"""


def jalan_app(ganti=None):
    """setelSumberHak app.js: (1) nama yang dipakai diimpor / dideklarasikan, (2) dijalankan di jsc & dipakai penjaga kiriman. ganti = [(a, b)] atas app.js (kontrol)."""
    t = open(os.path.join(AKAR, APP), encoding='utf-8').read()
    for a, b in (ganti or []):
        assert t.count(a) == 1, 'kontrol basi: ' + a[:60]; t = t.replace(a, b)
    f = sumber_hak_app(t)
    if not f: return 0, ['APP: fb.setelSumberHak(…) tidak ketemu di app.js']
    gagal = []; ada = nama_app(t); pakai = nama_bebas(f)
    kurang = [x for x in NAMA_SUMBER_HAK if x not in pakai]
    if kurang: gagal.append('APP: setelSumberHak tidak lagi memakai ' + ', '.join(kurang) + ' — pemeriksa nama perlu dibaca ulang')
    tanpa = [x for x in pakai if x not in ada]
    if tanpa: gagal.append('APP: setelSumberHak memakai nama yang tidak diimpor / dideklarasikan app.js: ' + ', '.join(tanpa) + ' (ReferenceError → hak {} → semua kiriman staf ditolak)')
    h, e = _jalan_js(muat(), SKENARIO_APP.replace('__FUNGSI__', f))
    if h is None: return 1 if not gagal else 0, gagal + ['APP: ' + e]
    return h['lulus'] + (0 if gagal else 1), gagal + h['gagal']   # nama cek jsc sudah berawalan "APP:"


# ---- LAYAR Menu ASLI (tinjauan 10 Des 2026): Menu › Toko ini › Peran & persetujuan › Atur DIJALANKAN di jsc (pemuat modul ES + lingkungan uji_layar_mulus,
# pola uji_menu_baru K34, tanpa peramban) — baris angka "Karung bekas gratis per hari" tergambar dengan setelan sekarang, diketik lewat aturKetik, SIMPAN ATURAN
# menulis aturanToko/peran.karungGratisHarian, lalu ngAtur() (dibaca layar Jual & penjaga kiriman) memakai angka baru; ringkasan pintu Atur ikut.
TAMPIL_MENU = r"""
__KINI = new __DateAsli('2026-10-07T03:00:00.000Z').getTime();
var sessionStorage = localStorage;
var DOMM = __E['baru/js/inti/dom.js'], GR = __E['baru/js/inti/gerak.js'], D = __E['baru/js/data/toko.js'], NGL = __E['baru/js/layar/nego-logika.js'];
DOMM.pasang = function (akar, isi) { var s = isi && isi.__mentah ? isi.html : String(isi || ''); akar.__html = s; akar.__ids = {}; akar.firstElementChild = s ? {} : null; };
var DELEGASI_ASLI = DOMM.delegasi; DOMM.delegasi = function (akar, p) { akar.__aksi = p; DELEGASI_ASLI(akar, p); };
GR.gulirkan = function () {}; GR.sekali = function () {}; GR.terbangkan = function () {};
__sambungSemua();
__E['baru/js/inti/kunci.js'].setelKunci(false);
Object.keys(KOTAK).forEach(function (n) { D.pasok(n, KOTAK[n]); });
D.setelSumber('firestore', '');
var TULIS = []; D.setelPenulis({ tulis: function (daftar, hapus) { TULIS.push((daftar || []).map(function (x) { return { koleksi: x.koleksi, data: x.data }; })); D.terapkanKeCache((daftar || []).concat((hapus || []).map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }))); return Promise.resolve({ ok: true }); },
  hapus: function () { return Promise.resolve({ ok: true }); } });
var J = JSON.stringify, H = { cek: [] };
function ok(nama, syarat, ket) { H.cek.push({ nama: nama, ok: !!syarat, ket: syarat ? '' : String(ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket))).slice(0, 900) }); }
var OWNER = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'u-owner', email: 'owner@contoh.invalid' };
var LOK = function () { return { antre: [], idPerangkat: 'p-hp', namaPerangkat: 'HP', pemegang: null, lokasi: null, koleksiSiap: 56, koleksiTotal: 56, offline: false, pajak: [], uang: [], peringatan: [], patuh: [], gudang: [] }; };
var opsi = { akun: function () { return OWNER; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, sekarang: function () { return null; }, statusRingkas: function () { return 'OWNER'; },
  pindah: function () {}, lokal: LOK, antreLokal: function () { return { belum: [], ditolak: [] }; }, statusUang: function () { return null; } };
function __tuntas() { __kurasMikro(); __bingkai(); __kurasMikro(); }
function __sisa() { for (var i = 0; i < 200 && (__raf.length || __timer.length); i++) { if (__raf.length) __bingkai(); else { __jam += 100; __jalanTimer(__jam); } } }
function aksi(nama, ds) { var r = A.__aksi[nama](ds || {}); __kurasMikro(); __tuntas(); __sisa(); var hasil = null; Promise.resolve(r).then(function () { hasil = 'ok'; }, function (e) { hasil = 'galat ' + e; }); __kurasMikro(); __tuntas(); __sisa(); __kurasMikro(); return hasil; }
function ketik(kolom, v) { A.__aksi.aturKetik(v, { dataset: { kolom: kolom } }); __tuntas(); __sisa(); }
var baris = function (h, k) { var i = h.indexOf('data-k="' + k + '"'); return i < 0 ? '' : h.slice(i, h.indexOf('</div>', h.indexOf('</div>', i) + 6) + 6); };
var pintu = function (h) { var i = h.indexOf('data-k="pintu-atur"'); return i < 0 ? '' : h.slice(i, h.indexOf('ubah ›', i)); };
try {
  var A = new __El('main'); var L = __E['baru/js/layar/menu.js'].pasangLayarMenu(A, opsi); L.tampilkan(true); __tuntas(); __sisa(); L.buka('peran'); __tuntas(); __sisa();
  var h0 = A.__html || '';
  ok('MENU: Peran & persetujuan — ringkasan pintu Atur menyebut "karung bekas gratis 5 lembar/hari" (bawaan)', pintu(h0).indexOf('karung bekas gratis 5 lembar/hari') >= 0, pintu(h0).slice(0, 600));
  aksi('bukaAtur'); var h1 = A.__html || ''; var b1 = baris(h1, 'at-karungGratisHarian');
  ok('MENU: Atur Peran — baris angka "Karung bekas gratis per hari, seluruh toko (staf; owner tidak dibatasi · 0 = staf tidak boleh memberi gratis)" tergambar, isinya setelan sekarang (5), diketik lewat aturKetik kolom karungGratisHarian',
    b1.indexOf('Karung bekas gratis per hari, seluruh toko (staf; owner tidak dibatasi · 0 = staf tidak boleh memberi gratis)') >= 0 && b1.indexOf('value="5"') >= 0
    && b1.indexOf('data-ketik="aturKetik" data-kolom="karungGratisHarian"') >= 0 && b1.indexOf('lembar') >= 0, b1 || h1.slice(0, 900));
  ketik('karungGratisHarian', '3'); var st = aksi('simpanAtur');
  var dok = [].concat.apply([], TULIS).filter(function (x) { return x.koleksi === 'aturanToko' && String(x.data.id) === 'peran'; })[0];
  ok('MENU: ketik 3 → SIMPAN ATURAN menulis aturanToko/peran.karungGratisHarian = 3 (setelan lain ikut utuh), lalu ngAtur().karungGratis = 3 — angka yang dibaca layar Jual & penjaga kiriman',
    st === 'ok' && !!dok && dok.data.karungGratisHarian === 3 && dok.data.jatahPenjagaLaci !== undefined && NGL.ngAtur().karungGratis === 3, J([st, dok && dok.data.karungGratisHarian, NGL.ngAtur().karungGratis, TULIS.length]));
  var h2 = A.__html || '';
  ok('MENU: sesudah simpan, ringkasan pintu Atur menyebut "karung bekas gratis 3 lembar/hari"', pintu(h2).indexOf('karung bekas gratis 3 lembar/hari') >= 0, pintu(h2).slice(0, 600));
  aksi('bukaAtur'); ketik('karungGratisHarian', '0'); aksi('simpanAtur'); var h3 = A.__html || '';
  ok('MENU: setelan 0 → tersimpan 0, ringkasan "karung bekas gratis staf tidak boleh"', NGL.ngAtur().karungGratis === 0 && pintu(h3).indexOf('karung bekas gratis staf tidak boleh') >= 0, J([NGL.ngAtur().karungGratis, pintu(h3).slice(0, 400)]));
  aksi('bukaAtur'); ketik('karungGratisHarian', '-2'); var nTulis = TULIS.length; aksi('simpanAtur'); var h4 = A.__html || '';
  ok('MENU: angka minus → SIMPAN ATURAN menolak dengan kalimat toko, tidak ada yang ditulis, setelan tetap 0', TULIS.length === nTulis && NGL.ngAtur().karungGratis === 0
    && h4.indexOf('Karung bekas gratis per hari harus 0–100.000 lembar (0 = staf tidak boleh memberi gratis)') >= 0, J([TULIS.length - nTulis, NGL.ngAtur().karungGratis]));
} catch (e) { ok('MENU: GALAT ' + String((e && e.message) || e), false, String((e && e.stack) || e)); }
print('@@HASIL@@' + J(H));
"""


def jalan_menu(ganti=None):
    """Layar Menu ASLI › Peran & persetujuan › Atur di jsc. ganti = {berkas: [(a, b)]} (kontrol). → (lulus, gagal)."""
    import modul_es  # noqa: E402
    import uji_layar_mulus as ULM  # noqa: E402  (lingkungan DOM longgar saja — tidak menyalakan peramban)
    js, _, _ = modul_es.bundel([MN], ULM.LINGKUNGAN, ganti or None)   # kontrol basi = AssertionError
    kode = js + '\nvar KOTAK = ' + json.dumps(KOTAK_G) + ';\n' + TAMPIL_MENU
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(kode); p = f.name
    try: r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=600)
    finally: os.unlink(p)
    out = r.stdout or ''; i = out.find('@@HASIL@@')
    if i < 0: return 0, ['MENU: JSC JATUH ' + (r.stderr or out)[-900:]]
    cek = json.loads(out[i + 9:].strip().split('\n')[0])['cek']
    return sum(1 for c in cek if c['ok']), [c['nama'] + (' → ' + c['ket'] if c['ket'] else '') for c in cek if not c['ok']]


def muat():
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in MODUL)


FM = 'baru/js/inti/format.js'; AK = 'baru/js/data/akses.js'; JL = 'baru/js/layar/jual-logika.js'; NG = 'baru/js/layar/nego-logika.js'; SS = 'baru/js/layar/sistem-logika.js'
WJ = 'baru/js/layar/wadah-jual-logika.js'; SL = 'baru/js/layar/struk-logika.js'; RW = 'baru/js/layar/riwayat-logika.js'
RUSAK = [
    # ---- rumus satu (format.js)
    ('gratis sah walau uangnya tidak Rp0', FM, "if (!(n > 0) || n % 1 !== 0 || Math.round(Number(d.hargaTotal) || 0) !== 0) return 0;", "if (!(n > 0) || n % 1 !== 0) return 0;"),
    ('gratis sah untuk wadah apa saja', FM, "d.jenis !== 'wadah' || !jenisKarungBekas(d.jenisWadah) ||", "d.jenis !== 'wadah' ||"),   # owner 15 Des: karung bekas per merek & ukuran
    ('setelan owner diabaikan (selalu bawaan)', FM, "!isFinite(n) || n < 0 ? KARUNG_GRATIS_BAWAAN : Math.round(n);", "!isFinite(n) || n < 0 ? KARUNG_GRATIS_BAWAAN : KARUNG_GRATIS_BAWAAN;"),
    ('setelan pecahan tidak dibulatkan', FM, "n < 0 ? KARUNG_GRATIS_BAWAAN : Math.round(n);", "n < 0 ? KARUNG_GRATIS_BAWAAN : n;"),
    ('tanda wadahGratis false dianggap mengaku gratis', FM, "d.wadahGratis !== undefined && d.wadahGratis !== false &&", "d.wadahGratis !== undefined &&"),
    ('bawaan bukan 5', FM, "export const KARUNG_GRATIS_BAWAAN = 5;", "export const KARUNG_GRATIS_BAWAAN = 10;"),
    # ---- penjaga kiriman
    ('penjaga: lewat batas tidak dihitung', AK, "return hari.every((tg) => { const sudah = typeof K.sudah === 'function' ? Number(K.sudah(tg)) || 0 : Number(K.sudah) || 0; return sudah + per[tg] <= batas; });", "return true;"),
    ('penjaga: pengganti retur ikut dihitung (Rp0 tanpa tanda = nego)', AK, "    if (!d || d.penggantiRetur) continue;\n", "    if (!d) continue;\n"),
    ('penjaga: Rp0 tanpa tanda lolos', AK, "    if (!(Math.round(Number(d.hargaTotal) || 0) > 0)) return false;   // Rp0 tanpa tanda gratis\n", ""),
    ('penjaga: tanda gratis di barang lain lolos', AK, "    if (gratisTakSah(d)) return false;\n", ""),
    ('penjaga: batas tidak diketahui dianggap boleh', AK, "if (!(isFinite(batas) && batas >= 0)) return false;", "if (!(isFinite(batas) && batas >= 0)) return true;"),
    ('penjaga: hitungan tercatat diabaikan', AK, "const sudah = typeof K.sudah === 'function' ? Number(K.sudah(tg)) || 0 : Number(K.sudah) || 0;", "const sudah = 0;"),
    ('penjaga: karung gratis tidak diperiksa sama sekali', AK, "  if (jual.length && !karungGratisDalamBatas(jual.map((x) => x.data || {}), karungGratis)) t.nego = 1;\n", ""),
    ('penjaga: periksaKiriman tidak meneruskan setelan karung gratis', AK, "tindakanKiriman(D, hak.jatahNego, hak.karungGratis)", "tindakanKiriman(D, hak.jatahNego)"),
    # ---- layar Jual (logika)
    ('baris gratis tetap ditagih', JL, "if (t.wadahGratis) { t.hargaSatuan = 0; delete t.nego;", "if (t.wadahGratis) { delete t.nego;"),
    ('tanda gratis dipasang di wadah apa saja', JL, "if (e.wadahGratis && bisaKarungGratis(t) && !e.penggantiRetur) t.wadahGratis = true;", "if (e.wadahGratis) t.wadahGratis = true;"),
    ('tombol gratis untuk semua wadah', JL, "return !!t && t.jenis === 'wadah' && jenisKarungBekas(t.jenisWadah) && !t.kantongUntuk", "return !!t && t.jenis === 'wadah' && !t.kantongUntuk"),
    ('tombol gratis untuk kantong literan dijual', JL, "&& !t.kantongUntuk && !t.kantongBonusLiter && !t.penggantiRetur; }", "&& !t.kantongBonusLiter && !t.penggantiRetur; }"),
    ('tanda gratis hilang saat baris dibangun ulang', JL, "wadahGratis: !!t.wadahGratis, kantongBonusLiter: t.kantongBonusLiter,", "kantongBonusLiter: t.kantongBonusLiter,"),
    ('staf tidak dibatasi', JL, "if (J.owner || J.dipakai + n <= J.batas) return '';", "return '';"),
    ('jatah: struk parkir tidak dihitung', JL, "const dipakai = tercatat + keranjang + parkir; const akun = s.negoAkun || null;", "const dipakai = tercatat + keranjang; const akun = s.negoAkun || null;"),
    ('jatah: nota tercatat tidak dihitung', JL, "const dipakai = tercatat + keranjang + parkir; const akun = s.negoAkun || null;", "const dipakai = keranjang + parkir; const akun = s.negoAkun || null;"),
    ('jatah: owner ikut dibatasi', JL, "owner: !akun || akun.jenis === 'owner' };", "owner: false };"),
    ('mencatat tidak memeriksa jatah lagi', JL, "  const tolakGratis = tolakGratisNota(s); if (tolakGratis) return { tolak: tolakGratis };", ""),
    ('+ di baris gratis tidak memeriksa jatah', JL, "  if (baru.wadahGratis && selisih > 0) {", "  if (false) {"),
    ('nego baris gratis diterima', JL, "  if (b.trx.wadahGratis) return { negoId: null, lembar: null, kabar: tolakNegoBaris(s, id), kabarAwas: true };   // owner 10 Des 2026\n", ""),
    ('nego baris gratis tidak disebut di layar', JL, "return b && b.trx.wadahGratis ? 'Karung bekas gratis tidak ditawar", "return false ? 'Karung bekas gratis tidak ditawar"),
    ('nego lama ikut ke baris gratis', JL, " delete t.nego; delete t.hargaPas; NG_KOLOM.forEach((k) => { delete t[k]; }); }", " }"),
    ('ulangi nota mengulang karung bekas gratis', JL, "    if (p.wadahGratis) { lewat.push(", "    if (false) { lewat.push("),
    ('ulangi nota menganggap karung bekas gratis kantong dijual literan', JL, " || q.penggantiRetur || q.wadahGratis) return null;", " || q.penggantiRetur) return null;"),
    ('dokumen pakai karung bekas gratis bercatatan "dijual"', JL, "(d.wadahGratis ? 'Karung bekas gratis untuk pembeli di nota id ' : 'Dijual sebagai barang di nota id ')", "'Dijual sebagai barang di nota id '"),
    ('kabar nota menyebut gratis sebagai wadah dijual', JL, "(t.jenis === 'wadah' && !t.wadahGratis ? (t.jumlahUnit || 0) : 0)", "(t.jenis === 'wadah' ? (t.jumlahUnit || 0) : 0)"),
    ('jual biasa ikut diperiksa jatah (staf terkunci di gratis saat jatah lewat)', JL, "if (nyalakan) { const tolak = tolakKarungGratis(", "if (true) { const tolak = tolakKarungGratis("),
    ('kabar gratis tidak menyebut harga tawar dilepas', JL, "+ (b.trx.nego ? ' (harga tawarnya dilepas)' : '')", ""),
    ('memberi gratis tidak menutup lembar nego baris itu', JL, "negoId: s.negoId === id ? null : s.negoId,", "negoId: s.negoId,"),
    ('memberi gratis tidak menutup permintaan nego baris itu', JL, "negoMinta: s.negoMinta && s.negoMinta.id === id ? null : s.negoMinta,", "negoMinta: s.negoMinta,"),
    ('memberi gratis menutup lembar nego baris LAIN', JL, "negoId: s.negoId === id ? null : s.negoId,", "negoId: null,"),
    ('pil jatah lewat menyebut "sisa 0" (status bohong)', JL, "  if (gratis) return lewat > 0 ? { teks: '✓ gratis · lewat jatah ' + lewat + ' lembar — ketuk = jual biasa, atau kurangi', kelas: 'awas nyala' }\n    : ", "  if (gratis) return "),
    ('pil setelan 0 tampak hidup ("sisa 0 dari 0")', JL, "  if (!(J.batas > 0)) return gratis ? { teks: '✓ gratis · ditutup owner — ketuk = jual biasa', kelas: 'awas nyala' } : { teks: 'gratis ditutup owner', kelas: 'ng-awas' };\n", ""),
    ('pil jatah habis tampak hidup', JL, ": { teks: 'berikan gratis · jatah hari ini habis (' + J.batas + ' lembar)', kelas: 'ng-awas' };", ": { teks: 'berikan gratis · jatah hari ini sisa ' + J.sisa + ' dari ' + J.batas, kelas: 'emas' };"),
    ('kalimat tolak tanpa sisa jatah', JL, "return 'Jatah karung bekas gratis hari ini tinggal ' + J.sisa + ' lembar", "return 'Karung bekas gratis lewat jatah hari ini — ' + ' lembar"),
    # ---- setelan
    ('ngAtur tidak membaca setelan owner', NG, "    karungGratis: batasKarungGratis(d),", "    karungGratis: 5,"),
    ('setelan tidak disimpan (dibuang saat SIMPAN ATURAN)', SS, "if (!tolak && angka('karungGratisHarian', 0, 100000, 'lembar'))", "if (false)"),
    ('ssPeran tanpa setelan karung gratis', SS, "langkahNego: A.langkahNego, karungGratisHarian: A.karungGratisHarian, sisaSetengahKg: A.sisaSetengahKg, jejak:", "langkahNego: A.langkahNego, sisaSetengahKg: A.sisaSetengahKg, jejak:"),   # owner 15 Des: + sisaSetengahKg
    # ---- hitungan tercatat
    ('hitungan tercatat ikut nota yang dibatalkan', WJ, "ingatPerVersi('karungGratisTercatat|' + tg, () => ambilPenjualan().reduce(", "ingatPerVersi('karungGratisTercatat|' + tg, () => ambilPenjualanSemua().reduce("),
    ('hitungan tercatat semua tanggal', WJ, "a + (p.tanggal === tg ? lembarKarungGratis(p) : 0)", "a + lembarKarungGratis(p)"),
    # ---- struk & Riwayat
    ('struk mencetak gratis seperti dijual', SL, "      if (stTeksGratis(p)) { baris(stTeksGratis(p), RP(0), { jenis: 'barang' }); return; }\n", ""),
    ('Riwayat tanpa kata gratis', RW, "return stTeksGratis(p) || (p.namaProduk || 'Wadah')", "return (p.namaProduk || 'Wadah')"),
]
# ambilPenjualanSemua dipakai kontrol di atas — wadah-jual-logika tidak mengimpornya; bundel uji memuat toko.js utuh, jadi namanya ada
RUSAK_LAYAR = [
    ('tombol "berikan gratis" hilang', "${b.trx.wadahGratis || L.bisaKarungGratis(b.trx) ? (() => {", "${false ? (() => {"),
    ('aksi berikan gratis tanpa akun yang masuk (staf bebas jatah)', "wadahGratis: ({ id }) => set(L.toggleWadahGratis(SBN(), id)),", "wadahGratis: ({ id }) => set(L.toggleWadahGratis(S(), id)),"),
    ('lembar nego terbuka untuk baris gratis', "const tg = L.tolakNegoBaris(S(), id); if (tg) return set({ kabar: tg, kabarAwas: true });", "const tg = '';"),
    ('rincian baris gratis seperti dijual', "${b.trx.wadahGratis ? L.teksGratisBaris(b.trx) : DESIMAL(b.trx.jumlah)", "${false ? L.teksGratisBaris(b.trx) : DESIMAL(b.trx.jumlah)"),
    ('tombol tanpa sisa jatah staf (pil seperti owner)', "const PG = L.pilGratis(JG, !!b.trx.wadahGratis);", "const PG = L.pilGratis(null, !!b.trx.wadahGratis);"),
    ('kelas pil diabaikan (selalu emas)', 'return h`<span class="pil ${PG.kelas}" data-aksi="wadahGratis"', 'return h`<span class="pil emas" data-aksi="wadahGratis"'),
]
# Menu › Toko ini › Peran & persetujuan › Atur DIJALANKAN (tinjauan 10 Des 2026): baris angka, ketikan, SIMPAN ATURAN & ringkasan pintu Atur
RUSAK_MENU = [
    ('Menu: baris angka karung gratis tidak tergambar di Atur Peran', {MN: [("angka('karungGratisHarian', 'Karung bekas gratis per hari, seluruh toko (staf; owner tidak dibatasi · 0 = staf tidak boleh memberi gratis)', 'lembar'), ", "")]}),
    ('Menu: draf Atur tidak membawa setelan sekarang', {MN: [("karungGratisHarian: String(a.karungGratisHarian), ", "")]}),
    ('Menu: SIMPAN ATURAN membuang karungGratisHarian', {'baru/js/layar/sistem-logika.js': [("if (!tolak && angka('karungGratisHarian', 0, 100000, 'lembar'))", "if (false)")]}),
    ('Menu: ringkasan pintu Atur tanpa angka karung gratis (ssPeran)', {'baru/js/layar/sistem-logika.js': [("langkahNego: A.langkahNego, karungGratisHarian: A.karungGratisHarian, sisaSetengahKg: A.sisaSetengahKg, jejak:", "langkahNego: A.langkahNego, sisaSetengahKg: A.sisaSetengahKg, jejak:")]}),
    ('Menu: ngAtur tidak membaca setelan yang baru disimpan', {'baru/js/layar/nego-logika.js': [("    karungGratis: batasKarungGratis(d),", "    karungGratis: 5,")]}),
]
RUSAK_TEKS = [
    ('Menu › Toko ini › Peran & persetujuan › Atur tanpa angka karung gratis', MN, "angka('karungGratisHarian', 'Karung bekas gratis per hari, seluruh toko (staf; owner tidak dibatasi · 0 = staf tidak boleh memberi gratis)', 'lembar'), ", ""),
    ('Menu: draf Atur tidak membawa angka karung gratis', MN, "karungGratisHarian: String(a.karungGratisHarian), ", ""),
    ('app.js: penjaga kiriman tanpa setelan karung gratis', APP, ", { karungGratis: { batas: ngAtur().karungGratis, sudah: lembarGratisTercatat } }", ""),
]
# setelSumberHak app.js DIJALANKAN (tinjauan 10 Des 2026): impor yang hilang / bentuk hak yang salah wajib ketahuan
RUSAK_APP = [
    ('app.js: ngAtur hilang dari impor (setelSumberHak melempar → hak {} → semua kiriman staf ditolak)', [("import { ngJatah, ngAtur } from './layar/nego-logika.js';", "import { ngJatah } from './layar/nego-logika.js';")]),
    ('app.js: lembarGratisTercatat hilang dari impor', [("import { lembarGratisTercatat } from './layar/wadah-jual-logika.js';", "")]),
    ('app.js: setelSumberHak tanpa karungGratis', [(", { karungGratis: { batas: ngAtur().karungGratis, sudah: lembarGratisTercatat } }", "")]),
    ('app.js: batas karung gratis dibaca dari kolom yang salah', [("batas: ngAtur().karungGratis, sudah", "batas: ngAtur().karungGratisHarian, sudah")]),
    ('app.js: hitungan tercatat bukan fungsi per tanggal', [("sudah: lembarGratisTercatat }", "sudah: 0 }")]),
    ('app.js: kisi peran tidak ikut (hak cuma jatah)', [("Object.assign({}, (ssAtur('peran').hak || {})[peranKanon(a.peran)] || {}, { jatahNego: ngJatah(a) }", "Object.assign({}, { jatahNego: ngJatah(a) }")]),
]

if __name__ == '__main__':
    teks = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b)
            l, g = jalan(T)
            if not g: l2, g = _nota_staf(T)[:2]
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
        for nama, ganti in RUSAK_MENU:
            try: l, g = jalan_menu(ganti)
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' — ' + str(e)); kode = 3; continue
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, ganti in RUSAK_APP:
            try: l, g = jalan_app(ganti)
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' — ' + str(e)); kode = 3; continue
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_TEKS:
            t = open(os.path.join(AKAR, berkas), encoding='utf-8').read()
            if t.count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(t.count(a)) + '×)'); kode = 3; continue
            l, g = periksa_teks([(berkas, a, b)])
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = jalan(teks); l2, g2 = jalan_layar(); l3, g3 = jalan_hak_tablet(); l4, g4 = periksa_teks(); l5, g5 = jalan_app(); l6, g6 = jalan_menu(); g = g + g2 + g3 + g4 + g5 + g6
    print('KARUNG BEKAS GRATIS (owner 10 Des 2026, kotak pasir): %d lulus · %d gagal (logika %d · layar asli %d · hak tablet %d · teks %d · app.js %d · Menu asli %d)' % (l + l2 + l3 + l4 + l5 + l6, len(g), l, l2, l3, l4, l5, l6))
    for x in g: print('   ✗ ' + x[:700])
    sys.exit(2 if g else 0)
