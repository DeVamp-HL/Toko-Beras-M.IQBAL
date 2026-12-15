#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_karung_bekas_merek.py — KARUNG BEKAS PER MEREK & UKURAN (owner 15 Des 2026). KOTAK PASIR (nama & angka CONTOH), jsc saja, TANPA peramban.

Keputusan owner 15 Des (Apple Notes "Catatan sistem" + tangkapan Adukan hasil 50 kg, Kantong cuma "tanpa"):
  · buku karung bekas dipecah per merek & ukuran ('karungbekas_<uk>kg_<merek>'); buku lama 'karungbekas' = "Karung bekas campur";
  · ADUKAN melahirkan karung bekas atas merek asal karung pemasok yang dituang (satu lembar per karung UTUH, kg ÷ berat dibulatkan ke bawah) — dicatat 'kembali'
    di buku karung bekasnya (nilainya dikurangkan dari bahan, sama dengan kantong lama kembali); hapus adukan mencabutnya;
  · hasil adukan 25 / 50 kg boleh dikantongi karung bekas ukuran SAMA (+ campur), nilainya masuk biaya adukan, 'pakai' di buku literan; kemasan berkantong karung
    bekas yang dibongkar adukan → karung bekasnya kembali ke bukunya;
  · kemasan adukan yang DIBUKA di belakang wadah: begitu habis, karungnya kembali ke buku KANTONG yang dulu membungkusnya (kantong kemasan → stokBahanKemasan
    bertanda bukuKantong · karung bekas → buku karung bekasnya), bukan karung bekas campur; akun bukan-owner menitip, owner mencatat;
  · Jual: tiap buku per merek yang bersisa = tombol sendiri (dibatasi bukunya, harga ikut campur bila belum disetel), boleh digratiskan; pilihan kantong literan;
  · nilai per lembar beda 25 kg & 50 kg (setelan 25 kg sendiri; kosong = ikut nilai 50 kg);
  · tablet (rules v30-2): dokumen 'kembali' karung bekas dari adukan staf LOLOS teks rules v30 dan DITOLAK v29 (penafsir mini), akses.js kembaliSahKB.

    python3 alat-uji/uji_karung_bekas_merek.py            → N lulus · 0 gagal
    python3 alat-uji/uji_karung_bekas_merek.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam / basi)
"""
import os, sys, json, copy
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import uji_wadah_bernama, uji_wadah_satu_buku, uji_wadah_stok_sendiri, rules_mini  # noqa: E402
import uji_karung_bekas_lahir as KL  # noqa: E402

JAM_TETAP = KL.JAM_TETAP
JAM_RULES = '2026-09-21T03:00:00Z'


def prod(id, nama, uk, n, hpp, kantong=None, tgl='2026-09-05'):
    return {'id': id, 'tanggal': tgl, 'jam': '09:00', 'namaProduk': nama, 'ukuranKemasan': uk, 'jumlahUnit': n, 'hppPerUnit': hpp, 'merkSumber': None, 'kgDipakai': 0, 'sumberList': [],
            'biayaKemasan': 0, 'upahRepacking': 0, 'kantongJenis': kantong, 'kantongJumlah': n if kantong else 0, 'hppSumberPerKgDipakai': 0, 'batchProduksi': id, 'barisKe': 1,
            'jumlahBaris': 1, 'jadiKarungUtuh': False, 'merkTujuan': None}


# KOTAK = kotak uji_karung_bekas_lahir (karung Angsa 50 kg & teman-teman, karung bekas campur 100 lembar Rp150.000 → Rp1.500/lembar) + CONTOH:
#   kantong Kembang 25 kg 40 lembar Rp100.000 (Rp2.500/lembar, 4 sudah dipakai); kemasan "Kembang Contoh 25 kg" 4 unit berkantong Kembang 25 kg; "Pandan Contoh 50 kg"
#   2 unit berkantong karung bekas campur (2 lembar campur sudah dipakai).
KOTAK = copy.deepcopy(KL.KOTAK)
KOTAK['stokBahanKemasan'] = [{'id': 'kk1', 'tipe': 'beli', 'jenis': '25kg_kembang', 'jumlah': 40, 'hargaTotal': 100000, 'tanggal': '2026-09-02'},
                             {'id': 1002, 'tipe': 'pakai', 'jenis': '25kg_kembang', 'jumlah': 4, 'hargaTotal': 0, 'tanggal': '2026-09-05', 'catatan': 'Otomatis dari produksi id 1001'}]
KOTAK['stokBahanLiteran'] = KOTAK['stokBahanLiteran'] + [{'id': 1004, 'tipe': 'pakai', 'jenis': 'karungbekas', 'jumlah': 2, 'hargaTotal': 0, 'tanggal': '2026-09-05', 'catatan': 'Otomatis dari produksi id 1003'}]
KOTAK['produksiKemasan'] = [prod(1001, 'Kembang Contoh', 25, 4, 330000, '25kg_kembang'), prod(1003, 'Pandan Contoh', 50, 2, 690000, 'karungbekas')]
KOTAK['hargaWadah'] = [{'id': 'karungbekas', 'jenis': 'karungbekas', 'harga': 1800, 'tanggal': '2026-09-10'}]

SKENARIO = uji_wadah_satu_buku.BANTU + r"""
var gagal = [], lulus = 0;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
var nId = 9000; var W = { tanggal: '2026-09-21', jam: '10:00', kini: '2026-09-21T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var terap = function (R) { if (R.hapus) terapkanKeCache(R.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); terapkanKeCache(R.dokumen || []); return R; };
var L = function (j) { return hitungStokBahanLiteran()[j] || {}; }; var K = function (j) { return hitungStokBahanKemasan()[j] || {}; };
var bahanNilai = function () { return hitungNeraca().nilaiBahan; }; var laba = function () { return hitungLabaBersihRentang('2026-09-01', '2026-09-30').labaBersih; };
var STAF = { ben: null, kry: null };
var U = function (Wn, M, t) { return wbSusunIsiUlangTiga(Wn, M, t, W, s0(), {}); };

// ================= N · NAMA BUKU =================
ok('N1: kunci & nama: kbJenis("Merek · Contoh", 50) = karungbekas_50kg_merek_contoh; tanpa merek = campur; kbAdalah / kbUkuran / kbKelas; label campur & per merek',
  kbJenis('Merek · Contoh', 50) === 'karungbekas_50kg_merek_contoh' && kbJenis('', 50) === 'karungbekas' && kbJenis('Angsa', 25) === 'karungbekas_25kg_angsa'
  && kbAdalah('karungbekas') && kbAdalah('karungbekas_50kg_angsa') && !kbAdalah('paperbag5l') && !kbAdalah('25kg_kembang') && kbUkuran('karungbekas_25kg_angsa') === 25 && kbUkuran('karungbekas') === null
  && kbKelas('karungbekas_25kg_angsa') === 25 && kbKelas('karungbekas_50kg_angsa') === 50 && kbKelas('karungbekas') === 50 && kbLabel('karungbekas') === 'Karung bekas campur' && kbKunciMerek('É x  y!') === 'e_x_y' && kbKunciMerek('') === 'tanpa_merek',
  J([kbJenis('Merek · Contoh', 50), kbLabel('karungbekas'), kbKunciMerek('É x  y!')]));
ok('N2: jenis karung bekas = pola rules v30-2 & akses.js (KEMBALI_KB_RX) & format.js (jenisKarungBekas); kunci merek dipotong 40 huruf', KEMBALI_KB_RX.test(kbJenis('Merek Yang Sangat Panjang Sekali Dan Masih Panjang Lagi Ya', 50)) && jenisKarungBekas(kbJenis('Angsa', 50)) && jenisKarungBekas('karungbekas') && !jenisKarungBekas('paperbag5l')
  && kbKunciMerek('Merek Yang Sangat Panjang Sekali Dan Masih Panjang Lagi Ya').length <= 40, kbJenis('Merek Yang Sangat Panjang Sekali Dan Masih Panjang Lagi Ya', 50));

// ================= A · ADUKAN: karung pemasok dituang → karung bekas =================
var dA = drafAdukanKosong(W); dA.bahan = [{ merk: 'Angsa', kg: '120' }]; dA.hasil = [{ nama: 'Hasil Contoh', ukuran: '5', unit: '24', kantongJenis: '', kantongJumlah: '' }];
var hA = hitungAdukan(dA); var kA = hA.kembali.filter(function (x) { return x.karungBekas; });
ok('A1: 120 kg Angsa (karung 50 kg) dituang → 2 karung bekas "Karung bekas Angsa 50 kg" (karung ke-3 belum kosong), dinilai setelan Rp1.500 (buku baru) → bahan dikurangi Rp3.000',
  kA.length === 1 && kA[0].jenis === 'karungbekas_50kg_angsa' && kA[0].jumlah === 2 && kA[0].hppPerPcs === 1500 && kA[0].nilai === 3000 && hA.nilaiKembali === 3000 && kA[0].koleksi === 'stokBahanLiteran' && kA[0].label === 'Karung bekas Angsa 50 kg',
  J([hA.kembali, hA.nilaiKembali]));
var dA30 = drafAdukanKosong(W); dA30.bahan = [{ merk: 'Angsa', kg: '30' }]; dA30.hasil = [{ nama: 'Hasil Contoh', ukuran: '5', unit: '6', kantongJenis: '', kantongJumlah: '' }];
ok('A2: 30 kg dari karung 50 kg = 0 karung bekas (karungnya belum kosong); karung 25 kg: 100 kg = 4 lembar "Karung bekas Beo 25 kg"', !hitungAdukan(dA30).kembali.length && karungBekasDariBahan('Angsa', 49.9) === null && karungBekasDariBahan('Angsa', 50).n === 1
  && karungBekasDariBahan('Beo', 100).n === 4 && karungBekasDariBahan('Beo', 100).jenis === 'karungbekas_25kg_beo', J(hitungAdukan(dA30).kembali));   // Beo = karung 25 kg di kotak pasir
var SA = susunSimpanAdukan(dA, W, { bahan: true, susut: true, mundur: true }); var kbA = dok(SA, 'stokBahanLiteran').filter(function (d) { return d.tipe === 'kembali'; });
ok('A3: SIMPAN → satu dokumen kembali di stokBahanLiteran: jenis Angsa 50 kg, jumlah 2, hargaTotal 3.000, merkKb Angsa, ukuranKg 50, batchProduksi = adukannya; kabar "karung bekas lahir"',
  !SA.tolak && kbA.length === 1 && kbA[0].jenis === 'karungbekas_50kg_angsa' && kbA[0].jumlah === 2 && kbA[0].hargaTotal === 3000 && kbA[0].merkKb === 'Angsa' && kbA[0].ukuranKg === 50 && String(kbA[0].batchProduksi) === String(SA.batchId)
  && /karung bekas lahir dari karung yang dituang: 2 × Karung bekas Angsa 50 kg/.test(SA.patch.kabar) && /Kas tidak bergerak\./.test(SA.patch.kabar), J([SA.tolak, kbA, SA.patch && SA.patch.kabar]));
var N0 = bahanNilai(); terap(SA);
ok('A4: sesudah disimpan: buku "Karung bekas Angsa 50 kg" 2 lembar @Rp1.500 (mesin beku); kbDaftar memuatnya dengan nama merek dari catatan', Math.round(L('karungbekas_50kg_angsa').sisaPcs) === 2 && L('karungbekas_50kg_angsa').hargaPerPcs === 1500
  && kbDaftar().some(function (x) { return x.jenis === 'karungbekas_50kg_angsa' && x.label === 'Karung bekas Angsa 50 kg' && x.sisa === 2; }), J(kbDaftar()));
var RA = rincianAdukan(SA.batchId); var HA = susunHapusAdukan(SA.batchId, 'salah catat', W);
ok('A5: rincian: kembali bertanda karungBekas, "dikurangi karung bekas lahir"; hapus adukan mencabut dokumen kembali karung bekasnya', RA && RA.kembali.length === 1 && RA.kembali[0].karungBekas === true && kataKembali(RA.kembali) === 'karung bekas lahir'
  && !HA.tolak && (HA.hapus || []).some(function (x) { return x.koleksi === 'stokBahanLiteran' && String(x.id) === String(kbA[0].id); }), J([RA && RA.kembali, HA.tolak, HA.hapus]));

// ================= B · KANTONG HASIL = KARUNG BEKAS =================
var o50 = kantongUntuk(50).filter(function (k) { return k.karungBekas; }).map(function (k) { return k.jenis; }); var o25 = kantongUntuk(25).filter(function (k) { return k.karungBekas; }).map(function (k) { return k.jenis; });
ok('B1: kantong hasil 50 kg = karung bekas Angsa 50 kg (bersisa) + campur; 25 kg = campur saja (belum ada buku 25 kg); 5 kg tanpa karung bekas', J(o50) === J(['karungbekas_50kg_angsa', 'karungbekas']) && J(o25) === J(['karungbekas'])
  && !kantongUntuk(5).some(function (k) { return k.karungBekas; }), J([o50, o25]));
var dB = drafAdukanKosong(W); dB.bahan = [{ merk: 'Beo', kg: '50' }]; dB.hasil = [{ nama: 'Perahu Contoh', ukuran: '50', unit: '1', kantongJenis: 'karungbekas_50kg_angsa', kantongJumlah: '1' }];
var hB = hitungAdukan(dB);
ok('B2: hasil 50 kg berkantong "Karung bekas Angsa 50 kg": biaya kantong Rp1.500 masuk biaya adukan, sisa kantong dari buku literan (2), tanpa masalah', hB.sahH.length === 1 && hB.sahH[0].biayaKantong === 1500 && hB.sahH[0].kantongSisa === 2 && hB.biayaKantong === 1500
  && hB.sahH[0].kantongLabel === 'Karung bekas Angsa 50 kg', J(hB.hasil));
var dBs = drafAdukanKosong(W); dBs.bahan = [{ merk: 'Beo', kg: '25' }]; dBs.hasil = [{ nama: 'Perahu Contoh', ukuran: '25', unit: '1', kantongJenis: 'karungbekas_50kg_angsa', kantongJumlah: '1' }];
ok('B3: karung bekas 50 kg untuk hasil 25 kg DITOLAK ("harus seukuran hasilnya")', /harus seukuran hasilnya/.test((hitungAdukan(dBs).bermasalah[0] || {}).masalah || ''), J(hitungAdukan(dBs).bermasalah));
var SB = susunSimpanAdukan(dB, W, { bahan: true, susut: true, kantong: true, mundur: true }); var pB = (SB.dokumen || []).filter(function (d) { return d.data && d.data.tipe === 'pakai'; });
ok('B4: SIMPAN → pemakaian kantong karung bekas ditulis di stokBahanLiteran (id produksi + 1), bukan buku kemasan', !SB.tolak && pB.length === 1 && pB[0].koleksi === 'stokBahanLiteran' && pB[0].data.jenis === 'karungbekas_50kg_angsa' && pB[0].data.jumlah === 1, J([SB.tolak, pB]));
terap(SB);
ok('B5: kantongTerakhir "Perahu Contoh 50 kg" = karung bekas Angsa 50 kg (buku literan); "Pandan Contoh 50 kg" = campur; "Kembang Contoh 25 kg" = kantong kemasan', (function () {
  var a = kantongTerakhir('Perahu Contoh', 50), b = kantongTerakhir('Pandan Contoh', 50), c = kantongTerakhir('Kembang Contoh', 25);
  return a.ada && a.jenis === 'karungbekas_50kg_angsa' && a.koleksi === 'stokBahanLiteran' && b.ada && b.jenis === 'karungbekas' && b.koleksi === 'stokBahanLiteran' && c.ada && c.jenis === '25kg_kembang' && c.koleksi === 'stokBahanKemasan'; })(),
  J([kantongTerakhir('Perahu Contoh', 50), kantongTerakhir('Pandan Contoh', 50), kantongTerakhir('Kembang Contoh', 25)]));
var dC = drafAdukanKosong(W); dC.bahan = []; dC.bahanKemasan = [{ kunci: 'Pandan Contoh|50', unit: '1' }]; dC.hasil = [{ nama: 'Pandan Contoh', ukuran: '25', unit: '2', kantongJenis: '', kantongJumlah: '' }];
var hC = hitungAdukan(dC);
ok('B6: bongkar 1 × Pandan Contoh 50 kg (berkantong karung bekas campur) → karung bekas campur KEMBALI ke bukunya (koleksi literan, Rp1.500)', hC.kembali.length === 1 && hC.kembali[0].jenis === 'karungbekas' && hC.kembali[0].koleksi === 'stokBahanLiteran' && hC.kembali[0].jumlah === 1 && hC.kembali[0].nilai === 1500 && !hC.kembali[0].karungBekas,
  J(hC.kembali));

// ================= C · KEMASAN ADUKAN DIBUKA DI BELAKANG WADAH → HABIS → BALIK KE BUKU KANTONGNYA =================
var BK1 = susunBukaKarung('Kembang Contoh', W, 'Angsa', { jenis: 'adukan', namaProduk: 'Kembang Contoh', ukuran: 25 }, {}); var kr1 = dok(BK1, 'wadahLiteran').filter(function (d) { return d.tipe === 'karung'; });
ok('C1: buka 1 Kembang Contoh 25 kg di belakang wadah Angsa: catatan karungnya membawa kantongKembali 25kg_kembang (stokBahanKemasan)', !BK1.tolak && kr1.length === 1 && kr1[0].kantongKembali === '25kg_kembang' && kr1[0].kantongKoleksi === 'stokBahanKemasan' && kr1[0].asal === 'adukan', J([BK1.tolak, kr1]));
terap(BK1); var B_ADK = kr1[0].merk;
var Kk0 = Math.round(K('25kg_kembang').sisaPcs), N1 = bahanNilai(), L1 = laba(); var S1 = susunSamakanKarung(B_ADK, '0', W, 'Angsa'); var bk1 = dok(S1, 'stokBahanKemasan').filter(function (d) { return d.lahirKarungBekas; });
ok('C2: karung adukan itu habis (samakan 0) → +1 "Kantong Kembang 25 kg" kembali ke buku kantong (stokBahanKemasan, opname +1, bukuKantong, nilaiRp = modal kantong Rp2.500); TIDAK jadi karung bekas',
  !S1.tolak && bk1.length === 1 && bk1[0].jenis === '25kg_kembang' && bk1[0].bukuKantong === true && bk1[0].jumlah === 1 && bk1[0].nilaiRp === 2500 && !dok(S1, 'stokBahanLiteran').some(function (d) { return d.lahirKarungBekas; })
  && /Kantong Kembang 25 kg \+1 kembali ke buku kantong/.test(S1.patch.kabar), J([S1.tolak, dok(S1, 'stokBahanKemasan'), dok(S1, 'stokBahanLiteran'), S1.patch && S1.patch.kabar]));
terap(S1);
ok('C3: sesudahnya buku kantong Kembang 25 kg +1, neraca bahan +Rp2.500 = laba +Rp2.500 (dua sisi)', Math.round(K('25kg_kembang').sisaPcs) === Kk0 + 1 && bahanNilai() - N1 === 2500 && laba() - L1 === 2500, J([Kk0, K('25kg_kembang').sisaPcs, bahanNilai() - N1, laba() - L1]));
var S1b = susunSamakanKarung(B_ADK, '10', W, 'Angsa');
ok('C4: ternyata belum habis (samakan 10) → kembalinya dicabut di buku KANTONG (hapus dokumen hari ini, koleksi stokBahanKemasan)', !S1b.tolak && (S1b.hapus || []).some(function (x) { return x.koleksi === 'stokBahanKemasan' && String(x.id) === String(bk1[0].id); }), J([S1b.tolak, S1b.hapus]));
terap(S1b);
var TS = susunSamakanKarung(B_ADK, '0', W, 'Angsa', { staf: true }); var tnd = (dok(TS, 'wadahLiteran')[0] || {}).karungBekas || [];
ok('C5: akun bukan-owner menghabiskan karung itu → DITITIP (tanpa dokumen buku), tanda membawa jenisKb 25kg_kembang & koleksiKb stokBahanKemasan', !TS.tolak && !dok(TS, 'stokBahanKemasan').length && !dok(TS, 'stokBahanLiteran').length && tnd.length === 1 && tnd[0].jenisKb === '25kg_kembang' && tnd[0].koleksiKb === 'stokBahanKemasan',
  J([TS.tolak, tnd]));
terap(TS); var OT = wbSusunKarungBekasTunda(W); var oT = dok(OT, 'stokBahanKemasan');
ok('C6: owner mencatat titipannya → dokumen kelahiran di stokBahanKemasan (bukuKantong, dariTitipan), kabar menyebut "Kantong Kembang 25 kg"', !OT.tolak && oT.length === 1 && oT[0].bukuKantong === true && oT[0].dariTitipan === true && oT[0].jenis === '25kg_kembang' && /Kantong Kembang 25 kg/.test(OT.patch.kabar), J([OT.tolak, OT.dokumen, OT.patch && OT.patch.kabar]));
terap(OT);
var BK2 = susunBukaKarung('Perahu Contoh', W, 'Angsa', { jenis: 'adukan', namaProduk: 'Perahu Contoh', ukuran: 50 }, {}); var kr2 = dok(BK2, 'wadahLiteran').filter(function (d) { return d.tipe === 'karung'; });
ok('C6b: buka Perahu Contoh 50 kg berhasil', !BK2.tolak && kr2.length === 1, J([BK2.tolak, (BK2.dokumen || []).map(function (d) { return d.koleksi; }), hitungStokKemasan()['Perahu Contoh|50']]));
if (!kr2.length) { print(J({ lulus: lulus, gagal: gagal, staf: STAF })); throw new Error('berhenti: BK2'); }
terap(BK2); var S2 = susunSamakanKarung(kr2[0].merk, '0', W, 'Angsa'); var l2 = dok(S2, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; });
ok('C7: kemasan berkantong karung bekas (Perahu Contoh 50 kg) dibuka lalu habis → kembali ke buku "Karung bekas Angsa 50 kg" (stokBahanLiteran, bukan campur)', kr2[0].kantongKembali === 'karungbekas_50kg_angsa' && kr2[0].kantongKoleksi === 'stokBahanLiteran'
  && l2.length === 1 && l2[0].jenis === 'karungbekas_50kg_angsa' && l2[0].nilaiRp === 1500 && !('merkKb' in l2[0]) && kbLabel('karungbekas_50kg_angsa') === 'Karung bekas Angsa 50 kg', J([kr2, l2, kbLabel('karungbekas_50kg_angsa')]));
terap(S2);
var BK3 = susunBukaKarung('Kumala', W, 'Angsa', null, {}); terap(BK3); var R3 = susunSamakanKarung('Kumala', '0', W, 'Angsa'); var l3 = dok(R3, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; });
ok('C8: karung PEMASOK Kumala dituang habis di belakang wadah → "Karung bekas Kumala 50 kg" (buku baru diberi harga setelan dulu)', l3.length === 1 && l3[0].jenis === 'karungbekas_50kg_kumala' && l3[0].merkKb === 'Kumala'
  && dok(R3, 'stokBahanLiteran').filter(function (d) { return d.nilaiKarungBekas && d.jenis === 'karungbekas_50kg_kumala'; }).length === 2, J(dok(R3, 'stokBahanLiteran')));
terap(R3);

// ================= J · JUAL =================
var rakW = susunRakWadah(function () { return 0; }, function () { return 0; }); var kun = rakW.map(function (c) { return c.kunci; });
ok('J1: rak Wadah: campur + tiap buku per merek yang BERSISA jadi tombol sendiri (Angsa 50 kg, Kumala 50 kg, Beo 25 kg), harga ikut campur Rp1.800; per merek dibatasi bukunya, campur tidak', kun.indexOf('karungbekas') >= 0 && kun.indexOf('karungbekas_50kg_angsa') >= 0 && kun.indexOf('karungbekas_50kg_kumala') >= 0 && kun.indexOf('karungbekas_25kg_beo') >= 0
  && rakW.filter(function (c) { return /^karungbekas_/.test(c.kunci); }).every(function (c) { return c.harga === 1800 && !c.tanpaBatas && /^Karung bekas /.test(c.nama); }) && rakW.filter(function (c) { return c.kunci === 'karungbekas'; })[0].tanpaBatas === true
  && rakW.filter(function (c) { return c.kunci === 'karungbekas'; })[0].nama === 'Karung bekas campur', J(rakW.map(function (c) { return [c.kunci, c.nama, c.harga, c.sisa, c.tanpaBatas]; })));
ok('J2: bebasWadah per merek = sisa bukunya; campur tidak dibatasi (null)', bebasWadah('karungbekas_50kg_kumala', 0) === Math.round(L('karungbekas_50kg_kumala').sisaPcs) && bebasWadah('karungbekas', 0) === null, J([bebasWadah('karungbekas_50kg_kumala', 0), L('karungbekas_50kg_kumala').sisaPcs]));
var pk = pilihanKantongLiteran(function () { return 0; }).map(function (x) { return x.jenis; });
ok('J3: pilihan kantong literan memuat karung bekas per merek yang bersisa (dibatasi bukunya) + campur', pk.indexOf('karungbekas') >= 0 && pk.indexOf('karungbekas_50kg_angsa') >= 0 && kantongDibatasi('karungbekas_50kg_angsa') && !kantongDibatasi('karungbekas'), J(pk));
ok('J4: karung bekas per merek boleh digratiskan (bisaKarungGratis & lembarKarungGratis)', bisaKarungGratis({ jenis: 'wadah', jenisWadah: 'karungbekas_50kg_angsa' }) && lembarKarungGratis({ wadahGratis: true, jenis: 'wadah', jenisWadah: 'karungbekas_50kg_angsa', jumlahUnit: 2, hargaTotal: 0 }) === 2
  && !bisaKarungGratis({ jenis: 'wadah', jenisWadah: 'paperbag5l' }));
ok('J5: nama kantong di struk: stNamaKantong per merek & campur = nama rak', stNamaKantong('karungbekas_50kg_angsa') === 'Karung bekas Angsa 50 kg' && stNamaKantong('karungbekas') === 'Karung bekas campur', J([stNamaKantong('karungbekas_50kg_angsa'), stNamaKantong('karungbekas')]));

// ================= V · NILAI 25 KG =================
var dA25 = drafAdukanKosong(W); dA25.bahan = [{ merk: 'Tawon', kg: '25' }]; dA25.hasil = [{ nama: 'Hasil Contoh', ukuran: '5', unit: '5', kantongJenis: '', kantongJumlah: '' }];
var kb25 = karungBekasDariBahan('Tawon 25 kg', 25);
ok('V0: setelan bawaan: 25 kg ikut 50 kg (Rp1.500, belum diatur)', kbSetelan()[25] === 1500 && kbSetelan()[50] === 1500 && !kbSetelan().diatur25, J(kbSetelan()));
terap({ dokumen: [{ koleksi: 'stokBahanLiteran', data: { id: 'kb25', tipe: 'kembali', jenis: 'karungbekas_25kg_tawon', jumlah: 4, hargaTotal: 6000, tanggal: '2026-09-21', merkKb: 'Tawon', ukuranKg: 25 } }] });
var V1 = wbSusunNilaiKarungBekas('1.000', W, false, 25); var V2 = wbSusunNilaiKarungBekas('1.000', W, true, 25);
ok('V1: nilai 25 kg Rp1.000: ketukan pertama minta yakin; ketukan kedua menulis nilaiLembar25 (nilaiLembar 50 kg TIDAK disentuh) + penyetel buku 25 kg saja; kabar "karung bekas 25 kg"',
  V1.perluYakin === true && /karung bekas 25 kg/.test(V1.tolak) && !V2.tolak && V2.dokumen[0].data.nilaiLembar25 === 1000 && !('nilaiLembar' in V2.dokumen[0].data)
  && V2.dokumen.filter(function (x) { return x.koleksi === 'stokBahanLiteran'; }).every(function (x) { return /^karungbekas_25kg_/.test(x.data.jenis); }) && /2 buku karung bekas 25 kg/.test(V1.tolak), J([V1.tolak, V2]));
terap(V2);
ok('V2: sesudahnya buku 25 kg Rp1.000, buku 50 kg tetap Rp1.500; setelan 25 = 1.000 (diatur), 50 = 1.500', L('karungbekas_25kg_tawon').hargaPerPcs === 1000 && L('karungbekas_50kg_angsa').hargaPerPcs === 1500 && kbSetelan()[25] === 1000 && kbSetelan().diatur25 && kbSetelan()[50] === 1500,
  J([L('karungbekas_25kg_tawon'), kbSetelan()]));
ok('V3: wbKbBukuKelas: 25 kg memuat buku 25 kg saja (Beo, Tawon); 50 kg memuat campur + per merek 50 kg', J(wbKbBukuKelas(25).map(function (b) { return b.jenis; })) === J(['karungbekas_25kg_beo', 'karungbekas_25kg_tawon'])
  && wbKbBukuKelas(50)[0].jenis === 'karungbekas' && wbKbBukuKelas(50).some(function (b) { return b.jenis === 'karungbekas_50kg_angsa'; }), J([wbKbBukuKelas(25), wbKbBukuKelas(50)]));

// ================= T · TABLET (dokumen untuk rules) =================
var dT = drafAdukanKosong(W); dT.bahan = [{ merk: 'Beo', kg: '100' }]; dT.hasil = [{ nama: 'Hasil Contoh', ukuran: '5', unit: '20', kantongJenis: '', kantongJumlah: '' }]; dT.batasHasil = 5; dT.batasDok = 17;
var ST = susunSimpanAdukan(dT, W, { bahan: true, susut: true, mundur: true }); STAF.ben = (ST.dokumen || []).map(function (d) { return { koleksi: d.koleksi, data: d.data }; });
ok('T1: adukan dari tablet (akun bukan-owner) dengan 100 kg Beo (karung 25 kg) dituang → dokumen kembali "Karung bekas Beo 25 kg" × 4 di stokBahanLiteran; kembaliSahKB menerimanya', !ST.tolak && STAF.ben.some(function (d) { return d.koleksi === 'stokBahanLiteran' && d.data.tipe === 'kembali' && d.data.jenis === 'karungbekas_25kg_beo' && d.data.jumlah === 4 && kembaliSahKB(d.data); }),
  J([ST.tolak, STAF.ben]));
print(J({ lulus: lulus, gagal: gagal, staf: STAF }));
"""


def jalan(js):
    h, e = uji_wadah_bernama.jalan(JAM_TETAP + js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + str(e)[-900:]], {}
    return h['lulus'], h['gagal'], h.get('staf') or {}


def periksa_rules(staf, rules_teks=None, rules_lama=None):
    """Dokumen adukan dari tablet (Penjaga laci contoh, atribusi seperti penulis pusat) dinilai TEKS rules: v30 → semua create LOLOS; v29 → karung bekas kembali DITOLAK."""
    rt = rules_teks if rules_teks is not None else open(os.path.join(AKAR, 'firestore.rules'), encoding='utf-8').read()
    rl = rules_lama if rules_lama is not None else open(os.path.join(AKAR, 'firestore.rules.v29'), encoding='utf-8').read()
    try: R = rules_mini.Rules(rt); R29 = rules_mini.Rules(rl)
    except Exception as e: return 0, ['RULES: penafsir mini gagal membaca rules: ' + str(e)[:200]]
    jam = rules_mini.Ts.dari_iso(JAM_RULES); uid = 'uid-ben-contoh'; email = 'ben.contoh@contoh.invalid'
    db = {'aksesAkun/' + uid: {'uid': uid, 'nama': 'BEN CONTOH', 'email': email, 'peran': 'ben', 'aktif': True}}
    dok = staf.get('ben') or []; lulus = 0; salah = []
    if not any(d['koleksi'] == 'stokBahanLiteran' and d['data'].get('tipe') == 'kembali' for d in dok): return 0, ['RULES: adukan tablet tanpa karung bekas kembali']
    for d in dok:
        data = dict(d['data'], oleh='BEN CONTOH', olehUid=uid, perangkat='Tablet contoh')
        h = R.nilai('create', d['koleksi'], str(data.get('id')), auth={'uid': uid, 'email': email}, data=data, sebelum=db, jam=jam)
        if h.boleh: lulus += 1
        else: salah.append('RULES v30: %s (%s) DITOLAK teks rules%s' % (d['koleksi'], data.get('tipe') or '', (' · ' + h.galat) if h.galat else ''))
        h29 = R29.nilai('create', d['koleksi'], str(data.get('id')), auth={'uid': uid, 'email': email}, data=data, sebelum=db, jam=jam)
        harap = not (d['koleksi'] == 'stokBahanLiteran' and data.get('tipe') == 'kembali')
        if h29.boleh == harap: lulus += 1
        else: salah.append('RULES v29: %s (%s) → %s, harap %s' % (d['koleksi'], data.get('tipe') or '', 'LOLOS' if h29.boleh else 'DITOLAK', 'LOLOS' if harap else 'DITOLAK'))
    return lulus, salah


WBN = 'baru/js/layar/wadah-bernama-logika.js'; AD = 'baru/js/layar/stok-adukan-logika.js'; WJ = 'baru/js/layar/wadah-jual-logika.js'; KBL = 'baru/js/layar/karung-bekas-logika.js'; JL = 'baru/js/layar/jual-logika.js'
RUSAK = [
    ('bahan adukan tidak melahirkan karung bekas', "  sahB.forEach((b) => { const K = karungBekasDariBahan(b.merk, b.kg); if (!K) return;", "  sahB.forEach((b) => { const K = null; if (!K) return;"),
    ('karung bekas dari bahan dibulatkan ke atas', "const n = Math.floor(Number(kg) / berat + 1e-9);", "const n = Math.ceil(Number(kg) / berat - 1e-9);"),
    ('nilai karung bekas dari bahan tidak dikurangkan (dihitung dua kali)', "kembali.push({ ke: b.ke, merkBahan: b.merk, karungBekas: true,", "[].push({ ke: b.ke, merkBahan: b.merk, karungBekas: true,"),
    ('kantong hasil tanpa pilihan karung bekas', "    .concat(kantongKarungBekasUntuk(ukuran));", "    .concat([]);"),
    ('karung bekas beda ukuran diterima', "const adKBCocok = (j, ukuran) => kbAdalah(j) && Number(ukuran) >= 25 && (j === KB_CAMPUR || kbUkuran(j) === Number(ukuran));", "const adKBCocok = (j, ukuran) => kbAdalah(j);"),
    ('pemakaian kantong karung bekas ditulis di buku kemasan', "dokumen.push({ koleksi: kbAdalah(x.kantongJenis) ? 'stokBahanLiteran' : 'stokBahanKemasan', data: { id: id + 1, tipe: 'pakai',", "dokumen.push({ koleksi: 'stokBahanKemasan', data: { id: id + 1, tipe: 'pakai',"),
    ('kantong karung bekas tidak kembali saat dibongkar', "  if (kbAdalah(jenis)) return { ada: true, jenis, asal: akhir.kantongJenis, label: adNamaKantong(jenis), tanggal: akhir.tanggal || '', koleksi: 'stokBahanLiteran' };", ""),
    ('karung adukan tidak mencatat kantongnya', "    kt && kt.ada ? { kantongKembali: kt.jenis, kantongKoleksi: kt.koleksi || 'stokBahanKemasan' } : {}) });", "    {}) });"),
    ('karung adukan habis jadi karung bekas campur (bukan buku kantongnya)', "  if (kd && kd.kantongKembali) return {", "  if (false) return {"),
    ('karung pemasok habis ke buku campur', "  return { koleksi: 'stokBahanLiteran', jenis: kbJenis(x.merkAsal || x.merk, x.ukuranKg) };\n}", "  return { koleksi: 'stokBahanLiteran', jenis: KB_CAMPUR };\n}"),
    ('titipan tanpa buku tujuan', "jenisKb: t.jenis, koleksiKb: t.koleksi }, x.sisaTuang", "}, x.sisaTuang"),
    ('buku per merek baru tanpa harga (kelahiran Rp0)', "    if (t.koleksi === 'stokBahanLiteran' && !(b.harga > 0)) {", "    if (false) {"),
    ('rak tanpa buku per merek', "  kbDaftar().filter((x) => x.jenis !== KB_CAMPUR).forEach((x) => out.push(", "  [].forEach((x) => out.push("),
    ('buku per merek tidak dibatasi', "ukuran: kbUkuran(x.jenis) + ' kg', label: kbLabel(x.jenis), hasilSamping: false,", "ukuran: kbUkuran(x.jenis) + ' kg', label: kbLabel(x.jenis), hasilSamping: true,"),
    ('per merek tanpa harga sendiri tidak ikut harga campur', "  if (peta[KB_CAMPUR]) kbDaftar().forEach(", "  if (false) kbDaftar().forEach("),
    ('nama campur tetap "Karung bekas"', "  const s = String(j || ''); if (s === KB_CAMPUR) return 'Karung bekas campur';", "  const s = String(j || ''); if (s === KB_CAMPUR) return 'Karung bekas';"),
    ('nilai 25 kg menimpa nilai 50 kg', "  if (K === 25) data.nilaiLembar25 = v; else if (S.diatur25) data.nilaiLembar25 = S[25];", "  data.nilaiLembar = v;"),
    ('kelas nilai salah (25 kg ikut kelas 50)', "const kbKelas = (j) => { const u = kbUkuran(j); return u !== null && u <= 25 ? 25 : 50; };", "const kbKelas = (j) => 50;"),
    ('kunci merek tanpa batas 40', ".slice(0, 40).replace(/_+$/g, '');", ".replace(/_+$/g, '');"),
    ('nama buku diambil dari catatan apa pun (nama kolam adukan bocor)', "const m = [d.merkKb, d.merkAsal].map((x) => String(x || '').trim()).find((x) => x && kbKunciMerek(x) === m0[2]);", "const m = [d.merkKb, d.merkAsal].map((x) => String(x || '').trim()).find((x) => x);"),
]


def bundel(ganti=None):
    js = uji_wadah_stok_sendiri.bundel()
    for a, b in (ganti or []):
        if js.count(a) != 1: raise AssertionError('KONTROL BASI — ' + a[:90] + ' (' + str(js.count(a)) + '×)')
        js = js.replace(a, b, 1)
    return js


if __name__ == '__main__':
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, a, b in RUSAK:
            try: js = bundel([(a, b)])
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' — ' + str(e)); kode = 3; continue
            l, g, st = jalan(js)
            if not g and st: l2, g = periksa_rules(st)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        # rules: sambungan v30-2 dicabut → dokumen tablet ditolak
        rt = open(os.path.join(AKAR, 'firestore.rules'), encoding='utf-8').read()
        a = " || (stafKembaliKB(['ben', 'karyawan']) && tglStaf('tanggal'));   // bukan beli"
        if rt.count(a) != 1: print('KONTROL BASI  rules v30-2 tanpa sambungan'); kode = 3
        else:
            l, g, st = jalan(bundel()); l2, g2 = periksa_rules(st, rt.replace(a, ';   // bukan beli'))
            print(('BERBUNYI ' if g2 else 'DIAM!!   ') + 'rules v30-2 tanpa sambungan stafKembaliKB → ' + (g2[0][:150] if g2 else '-'))
            if not g2: kode = 3
        sys.exit(kode)
    l, g, st = jalan(bundel()); l2, g2 = periksa_rules(st); g = g + g2
    print('KARUNG BEKAS PER MEREK & UKURAN (owner 15 Des 2026, kotak pasir): %d lulus · %d gagal (logika %d · rules tablet %d)' % (l + l2, len(g), l, l2))
    for x in g: print('   ✗ ' + x[:700])
    sys.exit(2 if g else 0)
