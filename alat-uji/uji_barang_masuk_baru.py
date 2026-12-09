#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_barang_masuk_baru.py — paket brief 9 Okt (butir 6 & 7): TIMBANG & MUTU SAAT TERIMA di lembar Stok › Barang masuk.
  · Keputusan owner: isian baru OPSIONAL — boleh kosong, catatan kedatangan tetap bisa disimpan.
  · Butir 6 SELISIH TIMBANG: per baris merek "berat timbang (kg)" seluruh baris; selisih = timbang − kg nota (jumlahKarung × beratKarung = totalKg), kg & %.
    Kosong = "belum ditimbang" (BUKAN selisih 0). totalKg, stok, modal, HPP, dan bon TIDAK berubah karena timbang — catatan pemeriksaan saja.
  · Butir 7 CEK MUTU: kadar air (%), kutu (ada/tidak), bau (normal/apek/lain), butir patah (%). Ambang di Atur Barang masuk (aturanToko/catatStok):
    kadar air maks 14 %, butir patah maks 25 % = angka bawaan (perkiraan). Lewat ambang / ada kutu / bau tidak normal → AWAS; ambang diubah → tanda ikut.
  · Rekap per pemasok (rekapTimbangMutu): ditimbang dari berapa kedatangan, selisih kg, rata-rata % (tertimbang kg), nilai kg kurang — baris yang ikut timbang:
    dibayar tanpa barangnya (stok & modal dari hasil timbang, uang menurut nota); baris lain: perkiraan, tidak dibukukan (SL-6).
  · Koreksi kedatangan membawa & bisa mengubah isian; kedatangan lama tanpa isian tetap berbentuk lama; koreksi HPP tidak menghapus isian.
KOTAK PASIR (ANGKA CONTOH), jam dikunci 20 Sep 2026 10:00 WIB. Cadangan toko di _privat/ (asap): rekap menutup, isian baru tidak menggeser stok/utang/laba,
kolom baris kedatangan yang ditulis = kolom yang dikenal cadangan + lima kolom baru.

    python3 alat-uji/uji_barang_masuk_baru.py            → N lulus · 0 gagal
    python3 alat-uji/uji_barang_masuk_baru.py --kontrol  → logika / layar yang dirusak wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import uji_wadah_bernama  # noqa: E402
import uji_wadah_stok_sendiri as UW  # noqa: E402

brs = uji_wadah_bernama.brs
KOTAK = {
  # b1 = kedatangan LAMA tanpa isian timbang/mutu (PEMASOK A); b2 = PEMASOK B; b3 = kedatangan lama TANPA nama pemasok (kelompok sendiri, bukan dibuang)
  'batchMasuk': [{'id': 'b1', 'tanggal': '2026-09-10', 'jam': '08:00', 'pemasok': 'PEMASOK A', 'caraBayar': 'utang', 'biayaBongkar': 0, 'merkList': [brs(1, 'Angsa', 4, 13000), brs(2, 'Perahu', 2, 14000)]},
                 {'id': 'b2', 'tanggal': '2026-09-12', 'jam': '08:00', 'pemasok': 'PEMASOK B', 'caraBayar': 'tunai', 'biayaBongkar': 0, 'merkList': [brs(1, 'Merpati', 2, 15000)]},
                 {'id': 'b3', 'tanggal': '2026-09-13', 'jam': '08:00', 'pemasok': '', 'caraBayar': 'tunai', 'biayaBongkar': 0, 'merkList': [brs(1, 'Merpati', 1, 15000)]}],
}

SKENARIO = r"""
var gagal = [], lulus = 0; var J = JSON.stringify;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
var nId = 9000; var W = { tanggal: '2026-09-20', jam: '10:00', kini: '2026-09-20T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
// Tahap 6 (owner 25 Nov 2026): kedatangan BARU wajib ditimbang dan stoknya dibukukan dari hasil timbang. Skenario Tahap 1–5 di bawah ditulis sebelum aturan
// itu: draf barunya ditimbang "PAS" (timbang seluruh baris = kg nota) lewat pas(), jadi angka buku = nota seperti dulu. Baris yang sudah berisi timbang /
// sampel, kemasan jadi, dan baris ditolak tidak disentuh. Baris berpotongan langsung (klaim saat datang) ditimbang nota − potong (potongnya = selisih timbang). Skenario Tahap 6 memakai _ssm (jalur asli, draf apa adanya).
var tmKosong = function (v) { return v === undefined || v === null || String(v).trim() === ''; };
function pas(d) { var x = JSON.parse(J(d)); if (x.id) return x; (x.baris || []).forEach(function (b) { if (b.masuk === 'kemasan' || b.ditolak) return;
  if (tmKosong(b.timbangKg) && tmKosong(b.sampelKarung) && tmKosong(b.sampelKg)) { var j = Number(String(b.jumlahKarung === undefined ? '' : b.jumlahKarung).replace(/\./g, '').replace(',', '.')) || 0; var be = Number(String(b.beratKarung === undefined || b.beratKarung === '' ? 50 : b.beratKarung).replace(',', '.')) || 50;
    var pot = Number(String(b.kgPotong === undefined ? '' : b.kgPotong).replace(',', '.')) || 0;   // klaim langsung (Tahap 3) = selisih timbang baris itu
    if (j > 0) b.timbangKg = String(Math.round((j * be - pot) * 100) / 100).replace('.', ','); } }); return x; }
var _ssm = susunSimpanMasuk; susunSimpanMasuk = function (d, w, y) { return _ssm(pas(d), w, y); };
var DASAR = 'beratKarung,hargaPerKg,id,jumlahKarung,merk,satuan,subtotalHarga,totalKg';
var kunci = function (r) { return Object.keys(r).sort().join(); };
var tanpaTM = function (rows) { return rows.map(function (r) { var o = {}; Object.keys(r).forEach(function (k) { if (TM_KOLOM.indexOf(k) < 0) o[k] = r[k]; }); return o; }); };
var uang = function () { var st = hitungStokKarungPerMerk(); var o = {}; Object.keys(st).sort().forEach(function (m) { o[m] = [Math.round(st[m].sisaKg * 1000) / 1000, Math.round(st[m].hppTerakhirPerKg * 1000) / 1000]; });
  return J({ stok: o, utang: hitungUtangPemasok().map(function (p) { return [p.pemasok, Math.round(p.totalUtang)]; }), laba: hitungLabaBersihRentang('2026-09-01', '2026-09-30').labaBersih }); };

// ---- ambang bawaan
var A0 = aturCatat();
ok('ambang mutu bawaan: kadar air maks 14 %, butir patah maks 25 % — keduanya ditandai angka bawaan (belum disimpan owner)', A0.kadarAirMaks === 14 && A0.patahMaks === 25 && A0.mutuBawaan.kadarAirMaks === true && A0.mutuBawaan.patahMaks === true, J(A0));

// ---- draf: Angsa ditimbang KURANG + kadar air 15 (> 14); Perahu ditimbang LEBIH + kutu ada + bau apek + patah 20 (< 25); Merpati KOSONG
var draf = function (isi) { return { id: null, tanggal: '2026-09-20', pemasok: 'PEMASOK A', caraBayar: 'utang', bongkar: '60.000', alasan: '', baris: [
  Object.assign({ merk: 'Angsa', jumlahKarung: '40', beratKarung: 50, hargaPerKg: '13.200' }, isi[0] || {}), Object.assign({ merk: 'Perahu', jumlahKarung: '10', beratKarung: 50, hargaPerKg: '14.000' }, isi[1] || {}),
  Object.assign({ merk: 'Merpati', jumlahKarung: '10', beratKarung: 50, hargaPerKg: '15.000' }, isi[2] || {})] }; };
var ISI = [{ timbangKg: '1.987,5', kadarAir: '15', kutu: 'tidak', bau: 'normal' }, { timbangKg: '505', kutu: 'ada', bau: 'apek', butirPatah: '20' }, {}];
var dT = draf(ISI), d0 = draf([{}, {}, {}]); var hT = hitungMasuk(dT), h0 = hitungMasuk(d0);
var cA = hT.sah[0].cek, cP = hT.sah[1].cek, cM = hT.sah[2].cek;
ok('timbang KURANG: Angsa nota 40 × 50 = 2.000 kg, timbang "1.987,5" → selisih −12,5 kg (−0,6 %), kurang ≈ 12,5 × 13.200 = Rp165.000 (perkiraan)',
  hT.sah[0].kgNota === 2000 && hT.sah[0].totalKg === 1987.5 && cA.timbangKg === 1987.5 && cA.selisihKg === -12.5 && cA.selisihPersen === -0.6 && cA.kgKurang === 12.5 && cA.kgLebih === 0 && cA.nilaiKurang === 165000 && /KURANG 12,5 kg \(−0,6 %\)/.test(cA.timbangTeks), J(cA));
ok('timbang LEBIH: Perahu nota 500 kg, timbang 505 → selisih +5 kg (+1 %), tidak ada nilai kurang', cP.timbangKg === 505 && cP.selisihKg === 5 && cP.selisihPersen === 1 && cP.kgLebih === 5 && cP.nilaiKurang === 0 && /lebih 5 kg \(\+1 %\)/.test(cP.timbangTeks), J(cP));
ok('KOSONG = belum ditimbang & tidak dicek — BUKAN selisih 0 (selisih null, persen null), tidak ada kolom yang akan ditulis', cM.ada === false && cM.timbangKg === null && cM.selisihKg === null && cM.selisihPersen === null && cM.timbangTeks === 'belum ditimbang' && cM.dicek === false && cM.mutuTeks === 'tidak dicek' && J(cM.kolom) === '{}', J(cM));
ok('mutu: Angsa kadar air 15 % > maks 14 % → AWAS; Perahu ada kutu + bau apek → AWAS (butir patah 20 % ≤ 25 % bukan awas); Merpati tidak dicek → tanpa tanda',
  J(cA.awas) === J(['kadar air 15 % > maks 14 %']) && J(cP.awas) === J(['ada kutu', 'bau apek']) && cM.awas.length === 0 && /butir patah tidak dicek/.test(cA.mutuTeks) && /butir patah 20 %/.test(cP.mutuTeks), J([cA.awas, cP.awas, cA.mutuTeks, cP.mutuTeks]));
ok('ringkasan draf: 2 dari 3 baris ditimbang, selisih −7,5 kg dari 2.500 kg nota (−0,3 %), kurang ≈ Rp165.000, mutu dicek 2 baris, 2 baris AWAS',
  J(hT.timbang) === J({ baris: 3, ditimbang: 2, kgNota: 2500, selisihKg: -7.5, nilaiKurang: 165000, dicek: 2, awas: 2, persen: -0.3 }), J(hT.timbang));
// Tahap 6 (owner 25 Nov 2026): kedatangan BARU = kg buku HASIL TIMBANG, uang tetap dari nota (tangan: Angsa 1.987,5 · Perahu 505 · Merpati belum ditimbang
// = sementara nota 500 dan ditahan simpannya). Nilai beras 2.000×13.200 + 500×14.000 + 500×15.000 = Rp40.900.000 sama dengan tanpa timbang.
ok('Tahap 6 — TIMBANG JADI ANGKA BUKU: Angsa 1.987,5 kg & Perahu 505 kg dibukukan dari timbang (Merpati belum = nota 500, ditandai belum); nilai beras Rp40.900.000 & total sama persis dengan draf tanpa timbang; modal per kg Angsa naik, Perahu turun',
  hT.kg === 2992.5 && h0.kg === 3000 && hT.nilaiBeras === h0.nilaiBeras && hT.nilaiBeras === 40900000 && hT.total === h0.total && hT.sah[0].totalKg === 1987.5 && hT.sah[0].kgTerima === 1987.5 && hT.sah[0].subtotalHarga === 26400000
  && hT.sah[1].totalKg === 505 && hT.sah[1].subtotalHarga === 7000000 && hT.sah[2].totalKg === 500 && hT.sah[2].belumTimbang === true && hT.sah[0].hppPerKg > h0.sah[0].hppPerKg && hT.sah[1].hppPerKg < h0.sah[1].hppPerKg
  && J(hT.ikutTimbang.belum.map(function (b) { return b.ke; })) === J([3]) && hT.ikutTimbang.kgNota === 3000 && hT.ikutTimbang.kgBuku === 2992.5 && hT.ikutTimbang.selisihKg === -7.5,
  J([hT.kg, h0.kg, hT.sah.map(function (b) { return [b.totalKg, b.subtotalHarga, b.hppPerKg, b.belumTimbang]; }), h0.sah.map(function (b) { return [b.totalKg, b.hppPerKg]; }), hT.ikutTimbang]));
// owner 3 Des 2026: timbang TIDAK wajib lagi ("kasian supir pemasok nunggu") — baris belum ditimbang disimpan dengan kg nota, timbang & klaim belakangan
var rT = _ssm(dT, W, true), r0 = _ssm(d0, W, true); var mlT = rT.dokumen ? rT.dokumen[0].data.merkList : [], ml0 = r0.dokumen ? r0.dokumen[0].data.merkList : [];
var mMer = mlT.find(function (m) { return m.merk === 'Merpati'; }) || {};
// owner 3 Des 2026 (kejadian 30 Nov): SEBAGIAN DIBAYAR saat datang — kedatangan BON + bayar bon bertunjuk ke kedatangan itu, satu kiriman
var nilaiT = ckNilaiBon(mlT); var dS = function (o) { return Object.assign(JSON.parse(J(dT)), { caraBayar: 'sebagian', bayarDari: 'laci' }, o || {}); };
var rS = _ssm(dS({ bayarSebagian: '1.000.000' }), W, true); var bS = rS.dokumen ? rS.dokumen[0].data : {}; var pS = rS.dokumen ? rS.dokumen.filter(function (x) { return x.koleksi === 'utangPemasokMutasi'; }) : [];
ok('sebagian dibayar: kedatangan dicatat BON + satu bayar bon Rp1.000.000 dari laci bertunjuk ke kedatangan itu (tanggal sama, saatDatang); sisa = nota − 1.000.000',
  !rS.tolak && bS.caraBayar === 'utang' && pS.length === 1 && pS[0].data.tipe === 'bayar' && pS[0].data.nominal === 1000000 && pS[0].data.bonId === bS.id && pS[0].data.bonTanggal === bS.tanggal && pS[0].data.tanggal === bS.tanggal
  && pS[0].data.dari === 'laci' && pS[0].data.saatDatang === true && pS[0].data.pemasok === bS.pemasok && /sisa bon Rp/.test(rS.patch.kabar) && nilaiT > 1000000, J([rS.tolak, pS, nilaiT]));
var bonS = denganCacheSementara(rS.dokumen, function () { var px = hitungUtangPemasok().find(function (p) { return p.pemasok === bS.pemasok; }) || { bon: [] }; return px.bon.find(function (b) { return String(b.id) === String(bS.id); }) || null; });
ok('sebagian dibayar: buku Bon pemasok membaca kedatangan itu SUDAH DIBAYAR Rp1.000.000, sisa = nota − 1.000.000 (mesin utang yang sama dengan Bon pemasok)',
  !!bonS && Math.round(bonS.dibayar) === 1000000 && Math.round(bonS.sisa) === nilaiT - 1000000, J(bonS));
// owner 4 Des 2026 (usul penyanggah): isi tempat uang dijaga seperti Bon pemasok › Bayar — S diserahkan layar (saldoKantong); dari laci, bongkar 60.000 ikut keluar
var Sk = function (o) { return Object.assign({ ada: true, laci: 5000000, brankas: 5000000, rekening: 5000000, titik: { rekening: 1 } }, o || {}); };
var bsL = _ssm(pas(dS({ bayarSebagian: '1.000.000' })), W, true, Sk({ laci: 1000000 })), bsL2 = _ssm(pas(dS({ bayarSebagian: '1.000.000' })), W, true, Sk({ laci: 1060000 }));
var bsR = _ssm(pas(dS({ bayarSebagian: '1.000.000', bayarDari: 'rekening' })), W, true, Sk({ rekening: 200000, titik: { rekening: 0 } })), bsB = _ssm(pas(dS({ bayarSebagian: '1.000.000', bayarDari: 'brankas' })), W, true, Sk({ laci: 0 }));
ok('sebagian dibayar: isi tempat uang dijaga — laci Rp1.000.000 tidak cukup untuk 1.000.000 + bongkar 60.000 (ditolak, kalimat menyebut bongkar); laci Rp1.060.000 pas = boleh; rekening yang belum pernah dicatat disebut; dari brankas tidak terganggu laci kosong; tanpa saldo (pemanggil lama) tidak dijaga',
  /Laci cuma Rp1\.000\.000 — tidak cukup untuk Rp1\.060\.000 \(Rp1\.000\.000 dibayar sekarang \+ Rp60\.000 bongkar/.test(bsL.tolak || '') && !bsL2.tolak && /Rekening cuma Rp200\.000.*catat isi rekening dulu/.test(bsR.tolak || '') && !bsB.tolak && !rS.tolak,
  J([bsL.tolak, bsL2.tolak, bsR.tolak, bsB.tolak]));
ok('sebagian dibayar: kosong / tidak kurang dari nota / tempat tidak dikenal DITOLAK dengan kalimatnya; koreksi kedatangan tidak bisa memilih sebagian (jadi Tunai/Bon biasa)',
  /Ketik jumlah yang dibayar sekarang/.test(_ssm(dS({ bayarSebagian: '' }), W, true).tolak || '') && /pilih Tunai/.test(_ssm(dS({ bayarSebagian: String(nilaiT) }), W, true).tolak || '')
  && /dari mana/.test(_ssm(dS({ bayarSebagian: '1000', bayarDari: 'dompet' }), W, true).tolak || ''), '');
ok('timbang tidak wajib (owner 3 Des): kedatangan dengan baris belum ditimbang TIDAK ditolak — Merpati dibukukan kg nota 500 tanpa kgTerima; semua baris kosong juga bisa disimpan (semua kg nota)',
  !rT.tolak && mMer.totalKg === 500 && !(Number(mMer.kgTerima) > 0) && !r0.tolak && ml0.length === 3 && ml0.every(function (m) { return !(Number(m.kgTerima) > 0) && m.totalKg === m.jumlahKarung * m.beratKarung; }),
  J([rT.tolak, mMer, r0.tolak, ml0.map(function (m) { return [m.merk, m.totalKg, m.kgTerima]; })]));

// penyanggah 3 Des: kedatangan baru yang BELUM DITIMBANG SAMA SEKALI tetap bertanda ikut timbang — timbang belakangan lewat Koreksi langsung dibukukan
// (satu baris pun boleh; baris lain tetap kg nota), uang tetap. Dulu jatuh ke bentuk lama: timbang jadi catatan saja dan "betulkan" menolak selama ada baris belum ditimbang.
var B0 = r0.dokumen ? r0.dokumen[0].data : {}; var KB0 = denganCacheSementara(r0.dokumen || [], function () {
  var dk0 = drafDariKedatangan(B0.id); var ikut0 = dk0.ikutTimbang; dk0.baris[0].timbangKg = '1.985'; dk0.alasan = 'timbang belakangan';
  var R = susunSimpanMasuk(dk0, { tanggal: '2026-09-20', jam: '11:00', idUnik: W.idUnik }, true); return { ikut0: ikut0, R: R, bt: hitungBetulTimbang(B0.id) }; });
var mB0 = KB0.R.dokumen ? KB0.R.dokumen[0].data.merkList : [];
ok('timbang belakangan (penyanggah 3 Des): kedatangan baru tanpa satu pun timbang bertanda ikutTimbang; Koreksi yang mengisi timbang Angsa 1.985 langsung membukukan 1.985 kg (Perahu & Merpati tetap kg nota), nilai nota tetap; tidak perlu "betulkan"',
  B0.ikutTimbang === true && KB0.ikut0 === true && !KB0.R.tolak && mB0[0].totalKg === 1985 && mB0[0].kgTerima === 1985 && mB0[1].totalKg === 500 && mB0[2].totalKg === 500 && J(mB0.map(function (m) { return m.subtotalHarga; })) === J(ml0.map(function (m) { return m.subtotalHarga; }))
  && KB0.R.dokumen[0].data.ikutTimbang === true && /sudah dibukukan dari hasil timbang/.test(KB0.bt.tolak || ''), J([B0.ikutTimbang, KB0.ikut0, KB0.R.tolak, mB0.map(function (m) { return [m.merk, m.totalKg, m.kgTerima]; }), KB0.bt]));

// ---- dokumen: kolom baru hanya yang diisi; baris kosong = bentuk lama persis
var ST = susunSimpanMasuk(dT, W, true), S0 = susunSimpanMasuk(d0, W, true); var mT = ST.dokumen ? ST.dokumen[0].data.merkList : [], m0 = S0.dokumen ? S0.dokumen[0].data.merkList : [];
ok('simpan SAH (Merpati ditimbang pas 500 oleh skenario): baris Angsa = kolom lama + timbangKg 1987,5 · kgTerima 1987,5 · kadarAir 15 · kutu tidak · bau normal; Perahu + timbangKg 505 · kgTerima · kutu ada · bau apek · butirPatah 20; Merpati = kolom lama + timbangKg & kgTerima 500',
  !ST.tolak && !S0.tolak && kunci(mT[0]) === 'bau,beratKarung,hargaPerKg,id,jumlahKarung,kadarAir,kgTerima,kutu,merk,satuan,subtotalHarga,timbangKg,totalKg' && mT[0].timbangKg === 1987.5 && mT[0].kgTerima === 1987.5 && mT[0].totalKg === 1987.5 && mT[0].kadarAir === 15 && mT[0].kutu === 'tidak' && mT[0].bau === 'normal'
  && kunci(mT[1]) === 'bau,beratKarung,butirPatah,hargaPerKg,id,jumlahKarung,kgTerima,kutu,merk,satuan,subtotalHarga,timbangKg,totalKg' && mT[1].butirPatah === 20 && mT[1].kutu === 'ada' && mT[1].bau === 'apek' && mT[1].kgTerima === 505 && kunci(mT[2]) === 'beratKarung,hargaPerKg,id,jumlahKarung,kgTerima,merk,satuan,subtotalHarga,timbangKg,totalKg'
  && m0.every(function (r) { return kunci(r) === 'beratKarung,hargaPerKg,id,jumlahKarung,kgTerima,merk,satuan,subtotalHarga,timbangKg,totalKg' && r.kgTerima === r.totalKg && r.totalKg === r.jumlahKarung * r.beratKarung; }), J([ST.tolak, mT, m0]));
ok('Tahap 6: uang kedatangan TIDAK ikut timbang — subtotal tiap baris (26,4 jt · 7 jt · 7,5 jt), bongkar & cara bayar sama dengan draf timbang pas; yang beda hanya kg buku (1.987,5 / 505 / 500)',
  J(mT.map(function (r) { return r.subtotalHarga; })) === J(m0.map(function (r) { return r.subtotalHarga; })) && J(mT.map(function (r) { return r.totalKg; })) === J([1987.5, 505, 500]) && ST.dokumen[0].data.biayaBongkar === S0.dokumen[0].data.biayaBongkar && ST.dokumen[0].data.caraBayar === 'utang', J([mT, m0]));
var uT = denganCacheSementara(ST.dokumen, uang), u0 = denganCacheSementara(S0.dokumen, uang);
var stokDari = function (u, m) { return JSON.parse(u).stok[m][0]; };
ok('Tahap 6: bon pemasok & laba SAMA dengan / tanpa selisih timbang; stok Angsa −12,5 kg & Perahu +5 kg dibanding timbang pas (hitung tangan)',
  JSON.stringify(JSON.parse(uT).utang) === JSON.stringify(JSON.parse(u0).utang) && JSON.parse(uT).laba === JSON.parse(u0).laba && Math.abs(stokDari(uT, 'Angsa') - stokDari(u0, 'Angsa') + 12.5) < 0.001 && Math.abs(stokDari(uT, 'Perahu') - stokDari(u0, 'Perahu') - 5) < 0.001 && uT !== uang(), J([uT, u0]));

// ---- isian yang salah ditolak dengan kalimat; baris yang cuma berisi cek tidak dibuang diam-diam
var tolak = function (i, isi) { var x = [{}, {}, {}]; x[i] = isi; return susunSimpanMasuk(draf(x), W, true).tolak || ''; };
ok('ditolak: kadar air 150 / "abc", butir patah −3, berat timbang 0 / "abc", pilihan kutu & bau asing — kalimat menyebut barisnya',
  /Baris 1 \(Angsa\): kadar air harus angka 0–100 %/.test(tolak(0, { kadarAir: '150' })) && /kadar air harus angka/.test(tolak(0, { kadarAir: 'abc' })) && /butir patah harus angka/.test(tolak(1, { butirPatah: '-3' }))
  && /Baris 3 \(Merpati\): berat timbang harus angka lebih dari 0/.test(tolak(2, { timbangKg: '0' })) && /berat timbang harus/.test(tolak(2, { timbangKg: 'abc' })) && /kutu "mungkin" tidak dikenal/.test(tolak(0, { kutu: 'mungkin' })) && /bau "wangi" tidak dikenal/.test(tolak(0, { bau: 'wangi' })),
  J([tolak(0, { kadarAir: '150' }), tolak(0, { kadarAir: 'abc' }), tolak(1, { butirPatah: '-3' }), tolak(2, { timbangKg: '0' })]));
// tinjauan no. 13 (9 Okt): pemisah ganda / di ujung (salah ketuk koma/titik di HP) DITOLAK — dulu tersimpan 0 % (kadar air 15,5 % jadi 0 %, AWAS hilang)
var RUSAK13 = ['15,,5', '14..5', '14,5,', '1.4.5']; var A13 = { kadarAirMaks: 14, patahMaks: 25 };
var tb13 = RUSAK13.map(function (x) { var c = tmBaris({ kadarAir: x, butirPatah: x }, 1000, 13000, A13); return [x, c.masalah, c.kadarAir, J(c.kolom)]; });
ok('tinjauan no. 13: kadar air / butir patah "15,,5" · "14..5" · "14,5," · "1.4.5" DITOLAK dengan kalimat (bukan tersimpan 0 %); berat timbang "1000..5" ditolak; ambang Atur "2..5" / "14..5" ditolak; "15,5" tetap 15,5 % → AWAS',
  RUSAK13.every(function (x) { return /kadar air harus angka/.test(tolak(0, { kadarAir: x })) && /butir patah harus angka/.test(tolak(1, { butirPatah: x })) && !!susunAturCatat({ patahMaks: x }, W).tolak && !!susunAturCatat({ kadarAirMaks: x }, W).tolak; })
  && tb13.every(function (r) { return !!r[1] && r[3] !== J({ kadarAir: 0, butirPatah: 0 }); }) && /berat timbang harus angka/.test(tolak(2, { timbangKg: '1000..5' })) && /Butir patah maksimal/.test(susunAturCatat({ patahMaks: '2..5' }, W).tolak || '')
  && tmBaris({ kadarAir: '15,5' }, 1000, 13000, A13).kadarAir === 15.5 && J(tmBaris({ kadarAir: '15,5' }, 1000, 13000, A13).awas) === J(['kadar air 15,5 % > maks 14 %']), J(tb13));
var dCek = draf([{}, {}, {}]); dCek.baris.push({ merk: '', jumlahKarung: '', beratKarung: 50, hargaPerKg: '', timbangKg: '480' });
var hCek = hitungMasuk(dCek);
ok('baris yang cuma berisi berat timbang (nama kosong) = terisi & ditanya namanya — simpan ditolak, bukan dibuang diam-diam', hCek.baris[3].terisi === true && /nama berasnya belum dipilih/.test(hCek.baris[3].masalah) && /Baris 4/.test(susunSimpanMasuk(dCek, W, true).tolak || ''), J([hCek.baris[3].terisi, hCek.baris[3].masalah]));
var hLama = hitungMasuk({ id: null, tanggal: '2026-09-20', pemasok: 'PEMASOK A', caraBayar: 'tunai', bongkar: '', baris: [{ merk: 'Angsa', jumlahKarung: '60', beratKarung: 50, hargaPerKg: '13.000' }] });
ok('draf lama di perangkat (tanpa kolom isian) tetap dihitung: belum ditimbang, tidak dicek, tanpa masalah', !hLama.bermasalah.length && hLama.sah[0].cek.ada === false && hLama.timbang.ditimbang === 0, J(hLama.sah[0].cek));

// ---- simpan → rekap per pemasok
terapkanKeCache(ST.dokumen); var idT = ST.dokumen[0].data.id;
var R = rekapTimbangMutu(); var pA = R.pemasok.find(function (p) { return p.pemasok === 'PEMASOK A'; }) || {}; var pB = R.pemasok.find(function (p) { return p.pemasok === 'PEMASOK B'; }) || {}; var pX = R.pemasok.find(function (p) { return p.pemasok === '(tanpa nama pemasok)'; }) || {};
ok('rekap PEMASOK A (Tahap 6: kedatangan baru ditimbang semua barisnya — Merpati pas 500): 2 kedatangan = 1 ditimbang penuh + 0 sebagian + 1 belum; 5 baris, 3 ditimbang; selisih −7,5 kg = lebih 5 − kurang 12,5 dari 3.000 kg nota (−0,25 % → −0,2 % tertimbang kg); kurang ≈ Rp165.000; mutu dicek 1 kedatangan, 1 kedatangan AWAS (2 baris)',
  pA.kedatangan === 2 && pA.ditimbang === 1 && pA.sebagian === 0 && pA.belumTimbang === 1 && pA.barisSemua === 5 && pA.barisTimbang === 3 && pA.kgNota === 3000 && pA.kgTimbang === 2992.5 && pA.selisihKg === -7.5 && pA.kgKurang === 12.5 && pA.kgLebih === 5
  && pA.persenRata === -0.2 && pA.nilaiKurang === 165000 && pA.dicek === 1 && pA.barisDicek === 2 && pA.kedatanganAwas === 1 && pA.awas.length === 2 && pA.awas[0].merk === 'Angsa' && /kadar air 15 %/.test(pA.awas[0].alasan[0]) && pA.terakhir === '2026-09-20', J(pA));
ok('rekap PEMASOK B: 1 kedatangan belum ditimbang — rata-rata % TIDAK 0 tapi null (belum bisa dihitung), nilai kurang 0, mutu dicek 0', pB.kedatangan === 1 && pB.belumTimbang === 1 && pB.barisTimbang === 0 && pB.persenRata === null && pB.nilaiKurang === 0 && pB.dicek === 0 && pB.awas.length === 0, J(pB));
ok('kedatangan tanpa nama pemasok = kelompok sendiri "(tanpa nama pemasok)" (tidak dibuang, paling bawah); PEMASOK A (ada AWAS) paling atas', pX.kedatangan === 1 && R.pemasok[0].pemasok === 'PEMASOK A' && R.pemasok.length === 3 && R.pemasok[2].pemasok === '(tanpa nama pemasok)', J(R.pemasok.map(function (p) { return p.pemasok; })));
ok('rekap MENUTUP: tiap pemasok ditimbang + sebagian + belum = kedatangan, lebih − kurang = selisih; total = Σ semua pemasok (4 kedatangan, selisih −7,5 kg, −0,3 %)',
  R.pemasok.every(function (p) { return p.ditimbang + p.sebagian + p.belumTimbang === p.kedatangan && Math.round((p.kgLebih - p.kgKurang) * 100) / 100 === p.selisihKg; })
  && ['kedatangan', 'ditimbang', 'sebagian', 'belumTimbang', 'barisSemua', 'barisTimbang', 'nilaiKurang', 'dicek', 'kedatanganAwas'].every(function (k) { return R.total[k] === R.pemasok.reduce(function (a, p) { return a + p[k]; }, 0); })
  && R.total.kedatangan === 4 && R.total.selisihKg === -7.5 && R.total.persenRata === -0.2 && R.lewatBal === 0, J(R.total));
// kedatangan LAMA (sebelum Tahap 6) yang ditimbang sebagian barisnya tetap terbaca "sebagian" — dokumen tangan, bukan lewat simpan (simpan baru wajib timbang semua)
var LAMA_S = [{ koleksi: 'batchMasuk', data: { id: 'bS', tanggal: '2026-09-11', jam: '08:00', pemasok: 'PEMASOK E', caraBayar: 'utang', biayaBongkar: 0, merkList: [
  { id: '1', merk: 'Angsa', satuan: 'karung', jumlahKarung: 2, beratKarung: 50, totalKg: 100, hargaPerKg: 13000, subtotalHarga: 1300000, timbangKg: 99.5 },
  { id: '2', merk: 'Perahu', satuan: 'karung', jumlahKarung: 1, beratKarung: 50, totalKg: 50, hargaPerKg: 14000, subtotalHarga: 700000 }] } }];
var RS = denganCacheSementara(LAMA_S, function () { return { r: rekapTimbangMutu({ pemasok: 'PEMASOK E' }).pemasok[0], k: daftarKedatangan(1e9).find(function (k) { return k.id === 'bS'; }) }; });
ok('rekap: kedatangan LAMA ditimbang 1 dari 2 baris = SEBAGIAN (tangan: nota 100 kg, timbang 99,5 → −0,5 kg = −0,5 %, kurang ≈ Rp6.500); buku kedatangan "ditimbang 1/2 baris −0,5 kg"',
  RS.r && RS.r.sebagian === 1 && RS.r.ditimbang === 0 && RS.r.barisTimbang === 1 && RS.r.kgNota === 100 && RS.r.selisihKg === -0.5 && RS.r.persenRata === -0.5 && RS.r.nilaiKurang === 6500 && RS.k && RS.k.cek.teks === 'ditimbang 1/2 baris −0,5 kg', J(RS));
ok('rekap satu pemasok (kelak kartu pemasok Harga & Pemasok): opsi.pemasok → hanya pemasok itu; opsi tanggal menyaring', J(rekapTimbangMutu({ pemasok: 'PEMASOK B' }).pemasok.map(function (p) { return p.pemasok; })) === J(['PEMASOK B'])
  && rekapTimbangMutu({ pemasok: 'PEMASOK A', dari: '2026-09-15' }).pemasok[0].kedatangan === 1 && rekapTimbangMutu({ pemasok: 'PEMASOK A', sampai: '2026-09-15' }).pemasok[0].sebagian === 0);
var DK = daftarKedatangan(10); var kT = DK.find(function (k) { return String(k.id) === String(idT); }), k1 = DK.find(function (k) { return k.id === 'b1'; });
ok('buku kedatangan: kedatangan baru bertanda "ditimbang −7,5 kg · mutu AWAS" (semua baris ditimbang); kedatangan lama tanpa isian tanpa tanda (teks kosong)', kT && kT.cek.teks === 'ditimbang −7,5 kg · mutu AWAS' && k1 && k1.cek.teks === '' && k1.cek.ditimbang === 0, J([kT && kT.cek.teks, k1 && k1.cek]));

// ---- ambang diubah owner → tanda ikut (kedatangan yang SUDAH tersimpan juga)
ok('atur: kadar air maks 0 / 101 / "abc" dan butir patah −1 / "abc" DITOLAK dengan kalimat', !!susunAturCatat({ kadarAirMaks: '0' }, W).tolak && !!susunAturCatat({ kadarAirMaks: '101' }, W).tolak && !!susunAturCatat({ kadarAirMaks: 'abc' }, W).tolak && !!susunAturCatat({ patahMaks: '-1' }, W).tolak && /Butir patah maksimal/.test(susunAturCatat({ patahMaks: 'abc' }, W).tolak || ''));
// tinjauan no. 22 (9 Okt): dokumen catatStok toko (cadangan 9 Okt: TANPA kolom mutu) — owner membuka Atur (draf diisi angka bawaan 14 / 25, bentuk bukaAturC)
// hanya untuk mengubah tempo 31 → 30 hari lalu SIMPAN → ambang mutu TIDAK ditulis, tetap "angka bawaan (perkiraan)"; kolom mutu dikosongkan pun tidak ditulis;
// yang benar-benar diubah (patah 20) ditulis sendiri.
pasok('aturanToko', [{ id: 'catatStok', batasSelisih: 3, minKarung: 60, tempoHari: 31, ambangSusutPositif: 250000 }]);
var A22 = aturCatat(); var t22 = function (n) { return String(n).replace('.', ','); };
var draf22 = { minKarung: t22(A22.minKarung), tempoHari: '30', batasSelisih: t22(A22.batasSelisih), ambangSusutPositif: t22(A22.ambangSusutPositif), batasVarian: t22(A22.batasVarian), kadarAirMaks: t22(A22.kadarAirMaks), patahMaks: t22(A22.patahMaks) };
var S22 = susunAturCatat(draf22, W); var d22 = S22.dokumen ? S22.dokumen[0].data : {}; var B22 = S22.dokumen ? denganCacheSementara(S22.dokumen, function () { return aturCatat(); }) : null;
var K22 = susunAturCatat({ tempoHari: '30', kadarAirMaks: '', patahMaks: '' }, W); var k22 = K22.dokumen ? K22.dokumen[0].data : {};
var P22 = susunAturCatat(Object.assign({}, draf22, { patahMaks: '20' }), W); var p22 = P22.dokumen ? P22.dokumen[0].data : {}; var Q22 = P22.dokumen ? denganCacheSementara(P22.dokumen, function () { return aturCatat(); }) : null;
ok('tinjauan no. 22: simpan Atur (tempo 31 → 30) dari draf berisi angka bawaan TIDAK menulis kadarAirMaks/patahMaks → tetap "angka bawaan (perkiraan)" (14 / 25); kolom mutu kosong juga tidak ditulis; patah diubah ke 20 → hanya patahMaks yang jadi setelan owner',
  !S22.tolak && d22.tempoHari === 30 && d22.minKarung === 60 && !('kadarAirMaks' in d22) && !('patahMaks' in d22) && !!B22 && B22.tempoHari === 30 && B22.kadarAirMaks === 14 && B22.patahMaks === 25 && B22.mutuBawaan.kadarAirMaks === true && B22.mutuBawaan.patahMaks === true
  && !K22.tolak && !('kadarAirMaks' in k22) && !('patahMaks' in k22) && !P22.tolak && p22.patahMaks === 20 && !('kadarAirMaks' in p22) && !!Q22 && Q22.mutuBawaan.patahMaks === false && Q22.mutuBawaan.kadarAirMaks === true && Q22.patahMaks === 20,
  J([d22, B22 && B22.mutuBawaan, k22, p22]));
pasok('aturanToko', []);
var AC = susunAturCatat({ kadarAirMaks: '16', patahMaks: '15' }, W);
ok('atur: dokumen catatStok membawa kadarAirMaks 16 & patahMaks 15 (kolom lama tetap: minimal 60 karung, tempo 21 hari); kabar menyebut ambang mutu', !AC.tolak && AC.dokumen[0].data.id === 'catatStok' && AC.dokumen[0].data.kadarAirMaks === 16 && AC.dokumen[0].data.patahMaks === 15 && AC.dokumen[0].data.minKarung === 60 && AC.dokumen[0].data.tempoHari === 21 && /kadar air > 16 % atau butir patah > 15 %/.test(AC.patch.kabar), J(AC));
terapkanKeCache(AC.dokumen); var R2 = rekapTimbangMutu(); var pA2 = R2.pemasok.find(function (p) { return p.pemasok === 'PEMASOK A'; }); var hT2 = hitungMasuk(dT);
ok('ambang diubah → tanda IKUT: Angsa kadar air 15 % kini di bawah maks 16 % (tidak AWAS); Perahu butir patah 20 % kini > maks 15 % (AWAS bertambah) — di draf DAN di rekap kedatangan tersimpan; bukan bawaan lagi',
  aturCatat().kadarAirMaks === 16 && aturCatat().patahMaks === 15 && aturCatat().mutuBawaan.kadarAirMaks === false && aturCatat().mutuBawaan.patahMaks === false && hT2.sah[0].cek.awas.length === 0
  && J(hT2.sah[1].cek.awas) === J(['ada kutu', 'bau apek', 'butir patah 20 % > maks 15 %']) && pA2.awas.length === 1 && pA2.awas[0].merk === 'Perahu' && pA2.awas[0].alasan.length === 3 && pA2.kedatanganAwas === 1 && R2.atur.kadarAirMaks === 16,
  J([hT2.sah.map(function (b) { return b.cek.awas; }), pA2.awas]));
var AC2 = susunAturCatat({ tempoHari: '30' }, W);
ok('menyimpan Atur tanpa menyentuh ambang mutu tidak mengembalikannya ke bawaan (16 % / 15 % tetap tertulis)', !AC2.tolak && AC2.dokumen[0].data.kadarAirMaks === 16 && AC2.dokumen[0].data.patahMaks === 15, J(AC2.dokumen && AC2.dokumen[0].data));

// ---- KOREKSI kedatangan membawa & bisa mengubah isian
var dk = drafDariKedatangan(idT);
ok('koreksi: draf membawa isian tersimpan sebagai teks (Angsa "1987,5" · 15 · tidak · normal; Perahu 505 · ada · apek · 20); Merpati timbang pas "500" (skenario); draf koreksi tetap IKUT TIMBANG', dk.baris[0].timbangKg === '1987,5' && dk.baris[0].kadarAir === '15' && dk.baris[0].kutu === 'tidak' && dk.baris[0].bau === 'normal' && dk.baris[0].butirPatah === ''
  && dk.baris[1].timbangKg === '505' && dk.baris[1].kutu === 'ada' && dk.baris[1].butirPatah === '20' && dk.baris[2].timbangKg === '500' && TM_KOLOM.every(function (k) { return k === 'timbangKg' || dk.baris[2][k] === ''; }) && dk.ikutTimbang === true, J(dk.baris));
var uSebelum = uang(); dk.baris[0].kadarAir = '13'; dk.baris[2].timbangKg = '498'; dk.alasan = 'timbang ulang';
var rKos = _ssm(Object.assign(JSON.parse(J(dk)), { baris: dk.baris.map(function (b, i) { return i === 1 ? Object.assign({}, b, { timbangKg: '' }) : b; }) }), W, true); var mKos = rKos.dokumen ? rKos.dokumen[0].data.merkList[1] : {};
ok('timbang tidak wajib (owner 3 Des): koreksi yang mengosongkan timbang Perahu TIDAK ditolak — baris itu kembali ke kg nota (tanpa kgTerima)', !rKos.tolak && mKos.merk === 'Perahu' && !(Number(mKos.kgTerima) > 0) && mKos.totalKg === mKos.jumlahKarung * mKos.beratKarung, J([rKos.tolak, mKos]));
dk.baris[1].timbangKg = '502';
var KR = susunSimpanMasuk(dk, { tanggal: '2026-09-20', jam: '11:00', idUnik: W.idUnik }, true); var mK = KR.dokumen ? KR.dokumen[0].data.merkList : [];
ok('koreksi mengubah isian: Angsa timbang tetap 1987,5 & kadar air jadi 13; Perahu timbang ulang 505 → 502 (kgTerima & kg buku ikut) tapi kutu/bau/patah tetap; Merpati 500 → 498; id sama, alasan tercatat',
  !KR.tolak && KR.dokumen[0].data.id === idT && mK[0].timbangKg === 1987.5 && mK[0].kadarAir === 13 && mK[1].timbangKg === 502 && mK[1].kgTerima === 502 && mK[1].totalKg === 502 && mK[1].kutu === 'ada' && mK[1].butirPatah === 20 && mK[2].timbangKg === 498 && mK[2].totalKg === 498 && KR.dokumen[0].data.alasanKoreksi === 'timbang ulang', J([KR.tolak, mK]));
var uK = denganCacheSementara(KR.dokumen, uang);
ok('Tahap 6: koreksi timbang tidak mengubah UANG (subtotal tiap baris & bon sama) — stok Perahu −3 kg, Merpati −2 kg (hitung tangan)', J(mK.map(function (r) { return r.subtotalHarga; })) === J(mT.map(function (r) { return r.subtotalHarga; }))
  && JSON.stringify(JSON.parse(uK).utang) === JSON.stringify(JSON.parse(uSebelum).utang) && Math.abs(stokDari(uK, 'Perahu') - stokDari(uSebelum, 'Perahu') + 3) < 0.001 && Math.abs(stokDari(uK, 'Merpati') - stokDari(uSebelum, 'Merpati') + 2) < 0.001, J([uK, uSebelum]));
terapkanKeCache(KR.dokumen);
var dL = drafDariKedatangan('b1'); var hL = hitungMasuk(dL); dL.alasan = 'cek koreksi lama'; var KL = susunSimpanMasuk(dL, W, true);
ok('kedatangan LAMA tanpa isian tetap tampil benar: draf koreksi berisian kosong, belum ditimbang / tidak dicek; disimpan ulang tetap berbentuk lama persis (tanpa kolom baru)',
  TM_KOLOM.every(function (k) { return dL.baris[0][k] === ''; }) && hL.sah.every(function (b) { return b.cek.timbangKg === null && !b.cek.dicek && b.cek.timbangTeks === 'belum ditimbang'; }) && !KL.tolak && KL.dokumen[0].data.merkList.every(function (r) { return kunci(r) === DASAR; }), J([KL.tolak, KL.dokumen && KL.dokumen[0].data.merkList]));
var KH = susunKoreksiHpp('Merpati', '15100', 'bongkar belum masuk', W, true); var bH = KH.dokumen ? KH.dokumen.find(function (d) { return d.koleksi === 'batchMasuk'; }) : null;
ok('koreksi HPP (Stok › HPP) lewat jalur koreksi kedatangan TIDAK menghapus isian: Merpati harga 15.100 + timbang 498 tetap; Angsa kadar air 13 tetap', !KH.tolak && !!bH && String(bH.data.id) === String(idT) && bH.data.merkList[2].hargaPerKg === 15100 && bH.data.merkList[2].timbangKg === 498 && bH.data.merkList[0].kadarAir === 13 && bH.data.merkList[1].kutu === 'ada', J([KH.tolak, bH && bH.data.merkList]));
// ==================== Paket Barang masuk & mutu, Tahap 1 (owner 26 Nov 2026) ====================
pasok('aturanToko', []);
// ---- timbang SAMPEL (tangan): 5 karung ditimbang 247,5 kg → rata-rata 49,5 kg per karung (label 50 → kurang 0,5); baris 40 karung → perkiraan 1.980 kg,
//      nota 2.000 → KURANG 20 kg × Rp13.000 = Rp260.000
var s1 = tmBaris({ sampelKarung: '5', sampelKg: '247,5', jumlahKarung: '40', beratKarung: 50 }, 2000, 13000);
ok('timbang sampel (tangan): 5 karung 247,5 kg → rata-rata 49,5; perkiraan seluruh baris 1.980 kg; kurang 20 kg ≈ Rp260.000; DITANDAI perkiraan; kolom yang ditulis = sampel saja (bukan timbangKg)',
  s1.sampel.rata === 49.5 && s1.sampel.kurangPerKarung === 0.5 && s1.sampel.perkiraanKg === 1980 && s1.timbangKg === 1980 && s1.selisihKg === -20 && s1.nilaiKurang === 260000 && s1.perkiraan === true && /PERKIRAAN dari sampel 5 karung/.test(s1.timbangTeks) && s1.kolom.sampelKarung === 5 && s1.kolom.sampelKg === 247.5 && s1.kolom.timbangKg === undefined, J(s1));
var s2 = tmBaris({ sampelKarung: '5', sampelKg: '247,5', timbangKg: '1.990', jumlahKarung: '40', beratKarung: 50 }, 2000, 13000);
ok('timbang sampel: kalau seluruh baris JUGA ditimbang, yang dipakai timbang seluruh baris (1.990 → kurang 10 kg), bukan perkiraan', s2.timbangKg === 1990 && s2.selisihKg === -10 && s2.perkiraan === false && s2.kolom.timbangKg === 1990 && s2.kolom.sampelKarung === 5, J(s2));
ok('timbang sampel: satu angka saja DITOLAK dengan kalimat; karung sampel pecahan / nol ditolak; sampel lebih banyak dari karung baris DITANDAI', /DUA angka/.test(tmBaris({ sampelKarung: '5', jumlahKarung: '40', beratKarung: 50 }, 2000, 13000).masalah) && /DUA angka/.test(tmBaris({ sampelKg: '247', jumlahKarung: '40', beratKarung: 50 }, 2000, 13000).masalah) && !!tmBaris({ sampelKarung: '2,5', sampelKg: '100', jumlahKarung: '40', beratKarung: 50 }, 2000, 13000).masalah && !!tmBaris({ sampelKarung: '0', sampelKg: '100', jumlahKarung: '40', beratKarung: 50 }, 2000, 13000).masalah && tmBaris({ sampelKarung: '50', sampelKg: '2.475', jumlahKarung: '40', beratKarung: 50 }, 2000, 13000).sampel.lebihDariBaris === true);
// ---- mutu rinci per kelas (bawaan: premium patah ≤ 15, menir ≤ 0,5 · medium patah ≤ 25, menir ≤ 2 · lainnya 0 = belum diatur)
var m1 = tmBaris({ kelasMutu: 'premium', butirPatah: '18', menir: '0,8', kuning: '3' }, 2000, 13000);
ok('mutu rinci (tangan): kelas PREMIUM, patah 18 % > 15 & menir 0,8 % > 0,5 → dua AWAS berkelas premium; kuning 3 % tanpa ambang (0) TIDAK dinilai; patah 18 < 25 umum tidak menggandakan AWAS', m1.awas.length === 2 && /butir patah 18 % > maks premium 15/.test(m1.awas.join('|')) && /menir 0,8 % > maks premium 0,5/.test(m1.awas.join('|')) && m1.rinci.kuning === 3 && m1.kolom.kelasMutu === 'premium' && m1.kolom.menir === 0.8 && m1.kolom.kuning === 3 && m1.dicek === true, J(m1));
var m2 = tmBaris({ kelasMutu: 'medium', butirPatah: '18', menir: '0,8' }, 2000, 13000); var m3 = tmBaris({ butirPatah: '18', menir: '5' }, 2000, 13000);
ok('mutu rinci: angka yang sama di kelas MEDIUM tidak AWAS; TANPA kelas → menir 5 % dicatat tapi tidak dinilai (disebut "kelas mutu belum dipilih"), bukan dianggap baik', m2.awas.length === 0 && m3.awas.length === 0 && m3.rinci.menir === 5 && /kelas mutu belum dipilih/.test(m3.mutuTeks) && m3.kolom.kelasMutu === undefined, J([m2.awas, m3.mutuTeks]));
ok('mutu rinci: ketikan rusak / di luar batas DITOLAK (menir 120 %, gabah huruf, kelas ngawur) — tidak dianggap 0', !!tmBaris({ menir: '120' }, 2000, 13000).masalah && !!tmBaris({ gabah: 'banyak' }, 2000, 13000).masalah && !!tmBaris({ kelasMutu: 'super' }, 2000, 13000).masalah);
var AM = susunAturMutuKelas({ premium: { kuning: '2', butirPatah: '15', menir: '0,5', butirLain: '', gabah: '' }, medium: { butirPatah: '25', menir: '2', kuning: '', butirLain: '', gabah: '' } }, W);
ok('ambang per kelas: owner mengisi kuning premium 2 % → tersimpan di aturanToko/catatStok.mutuKelas, ambang lain tetap; ketikan rusak ditolak; tanpa perubahan ditolak', !AM.tolak && AM.dokumen[0].koleksi === 'aturanToko' && AM.dokumen[0].data.id === 'catatStok' && AM.dokumen[0].data.mutuKelas.premium.kuning === 2 && AM.dokumen[0].data.mutuKelas.premium.butirPatah === 15 && AM.dokumen[0].data.mutuKelas.medium.menir === 2 && !!susunAturMutuKelas({ premium: { kuning: 'abc' } }, W).tolak && susunAturMutuKelas({ premium: { butirPatah: '15' } }, W).tolak === 'Tidak ada yang diubah', J(AM));
terapkanKeCache(AM.dokumen);
ok('ambang per kelas: sesudah disimpan, kuning 3 % di kelas premium jadi AWAS; setelan lain di dokumen yang sama tidak hilang', tmBaris({ kelasMutu: 'premium', kuning: '3' }, 2000, 13000).awas.length === 1 && aturCatat().mutuKelas.premium.kuning === 2 && aturCatat().kadarAirMaks === 14, J(aturCatat().mutuKelas));
// ---- ONGKOS KIRIM (tangan): Angsa 40 × 50 kg @ 13.000 = 26 jt; bongkar 60 rb + ongkir 140 rb = 200 rb ÷ 2.000 kg = Rp100/kg → modal 13.100/kg
var dO = function (ongkir) { var d = drafMasukKosong(W); d.pemasok = 'PEMASOK C'; d.caraBayar = 'utang'; d.bongkar = '60.000'; d.ongkir = ongkir; d.baris = [Object.assign(barisMasukKosong(), { merk: 'Angsa', jumlahKarung: '40', beratKarung: 50, hargaPerKg: '13.000', varian: 'sama', sampelKarung: '5', sampelKg: '247,5' })]; return d; };
var hO0 = hitungMasuk(dO('')), hO = hitungMasuk(dO('140.000'));
ok('ongkos kirim (tangan, Tahap 6 kg buku = perkiraan sampel 49,5 × 40 = 1.980 kg): masuk modal bersama bongkar — tanpa ongkir modal 26.060.000 ÷ 1.980 kg; dengan ongkir 140 rb 26.200.000 ÷ 1.980 kg; total = beras 26 jt + 200 rb; nilai beras (bon) tetap dari nota 2.000 kg', Math.abs(hO0.sah[0].hppPerKg - 26060000 / 1980) < 1e-6 && Math.abs(hO.sah[0].hppPerKg - 26200000 / 1980) < 1e-6 && hO.sah[0].totalKg === 1980 && hO.ongkir === 140000 && hO.bongkar === 60000 && hO.total === 26200000 && hO.nilaiBeras === 26000000 && hO0.total === 26060000, J([hO0.sah[0].hppPerKg, hO.sah[0].hppPerKg, hO.total]));
var utangSemua = function () { return hitungUtangPemasok().reduce(function (a, p) { return a + p.totalUtang; }, 0); }; var u0 = utangSemua();
var SO = susunSimpanMasuk(dO('140.000'), W, true); var bO = SO.dokumen ? SO.dokumen[0].data : {};
ok('ongkos kirim: tersimpan — biayaBongkar (yang dibaca mesin) = 200 rb, ongkosKirim = 140 rb; kabar menyebut keduanya tunai dari laci', !SO.tolak && bO.biayaBongkar === 200000 && bO.ongkosKirim === 140000 && /ongkos kirim Rp140\.000/.test(SO.patch.kabar) && /selalu tunai dari laci/.test(SO.patch.kabar), J([SO.tolak, bO.biayaBongkar, bO.ongkosKirim]));
terapkanKeCache(SO.dokumen); var idO = bO.id;
ok('ongkos kirim (tangan): bon pemasok naik TEPAT nilai beras 26 jt (bongkar & ongkir tidak masuk bon); tanpa ongkir kolomnya tidak ditulis & biayaBongkar = bongkar saja', utangSemua() - u0 === 26000000 && susunSimpanMasuk(dO(''), W, true).dokumen[0].data.ongkosKirim === undefined && susunSimpanMasuk(dO(''), W, true).dokumen[0].data.biayaBongkar === 60000, String(utangSemua() - u0));
var dK = drafDariKedatangan(idO);
ok('ongkos kirim: draf koreksi memisahkan lagi bongkar 60 rb & ongkir 140 rb; isian sampel ikut terbawa; koreksi tanpa ubah angka menulis biayaBongkar 200 rb yang sama', dK.bongkar === '60000' && dK.ongkir === '140000' && dK.baris[0].sampelKarung === '5' && dK.baris[0].sampelKg === '247,5' && ckOngkir(bO) === 140000 && (function () { dK.alasan = 'cek'; var X = susunSimpanMasuk(dK, W, true); return !X.tolak && X.dokumen[0].data.biayaBongkar === 200000 && X.dokumen[0].data.ongkosKirim === 140000; })(), J(dK));
// ---- CATATAN UNTUK PEMASOK & KLAIM: usul dari timbang sampel (kurang 20 kg), disimpan, TIDAK mengubah stok / bon / laba
var CP0 = cpKedatangan(idO); var DR = cpDraf(idO); var S50 = cpIsiSurat(idO);
ok('catatan pemasok: USUL dibaca dari timbang — Angsa KURANG 20 kg (perkiraan dari timbang sampel), nilai kurang Rp260.000; draf diisi usul itu & ditandai dariUsul; belum ada yang tersimpan', CP0.usul.length === 1 && CP0.usul[0].jenis === 'kurang' && CP0.usul[0].merk === 'Angsa' && CP0.usul[0].jumlah === 20 && /perkiraan/.test(CP0.usul[0].ket) && CP0.nilaiKurang === 260000 && CP0.ada === false && DR.dariUsul === true && DR.baris[0].jumlah === '20' && CP0.nilaiBon === 26000000, J([CP0.usul, DR]));
var sebelum = uang(); var mlSebelum = J(bO.merkList);
var isiCP = { baris: [{ jenis: 'kurang', merk: 'Angsa', jumlah: '20', satuan: 'kg', ket: 'timbang sampel 5 karung' }, { jenis: 'tertinggal', merk: 'Perahu', jumlah: '2', satuan: 'karung', ket: '' }], cara: 'potong', status: 'diminta', nilai: '', catatan: '' };
var SC = susunCatatanPemasok(idO, isiCP, W); var bC = SC.dokumen ? SC.dokumen[0].data : {};
ok('catatan pemasok: tersimpan PADA kedatangannya — 2 baris + klaim "minta bon dipotong" Rp260.000 (nilai dari timbang, karena dikosongkan); baris nota, bongkar, ongkir, cara bayar TIDAK berubah', !SC.tolak && SC.dokumen.length === 1 && SC.dokumen[0].koleksi === 'batchMasuk' && String(bC.id) === String(idO) && bC.catatanPemasok.length === 2 && bC.catatanPemasok[1].satuan === 'karung' && bC.klaim.cara === 'potong' && bC.klaim.nilai === 260000 && bC.klaim.nilaiDari === 'timbang' && bC.klaim.status === 'diminta' && J(bC.merkList) === mlSebelum && bC.biayaBongkar === 200000 && bC.ongkosKirim === 140000 && bC.caraBayar === 'utang' && /TIDAK berubah/.test(SC.patch.kabar), J([SC.tolak, bC.klaim]));
terapkanKeCache(SC.dokumen);
ok('catatan pemasok: stok, modal, bon pemasok & laba SAMA PERSIS sebelum dan sesudah catatan + klaim disimpan (Tahap 1 = catatan saja)', uang() === sebelum, J([sebelum.slice(0, 200), uang().slice(0, 200)]));
ok('catatan pemasok: ditolak dengan kalimat — kurang tanpa jumlah, mutu tanpa keterangan, jenis ngawur, klaim tanpa baris, nilai pecahan, tanpa perubahan', /jumlahnya belum diisi/.test(susunCatatanPemasok(idO, { baris: [{ jenis: 'kurang', merk: 'Angsa', jumlah: '' }] }, W).tolak) && /tidak sesuai mutunya/.test(susunCatatanPemasok(idO, { baris: [{ jenis: 'mutu', merk: 'Angsa', jumlah: '', ket: '' }] }, W).tolak) && !!susunCatatanPemasok(idO, { baris: [{ jenis: 'hilang', merk: 'Angsa', jumlah: '1' }] }, W).tolak && /minimal satu baris/.test(susunCatatanPemasok(idO, { baris: [], cara: 'potong' }, W).tolak) && /rupiah bulat/.test(susunCatatanPemasok(idO, Object.assign({}, isiCP, { nilai: '12,5' }), W).tolak) && susunCatatanPemasok(idO, isiCP, W).tolak === 'Tidak ada yang diubah' && !!susunCatatanPemasok('tidak-ada', isiCP, W).tolak);
var SC2 = susunCatatanPemasok(idO, Object.assign({}, isiCP, { cara: 'ganti', status: 'disetujui', nilai: '250.000', catatan: 'diganti kiriman berikut' }), W);
ok('klaim: tiga cara (potong · ganti · catat) & status bisa diubah; nilai yang diketik owner dipakai (250 rb, nilaiDari owner); tanggal klaim pertama dipertahankan; "cukup dicatat" tanpa nilai', !SC2.tolak && SC2.dokumen[0].data.klaim.cara === 'ganti' && SC2.dokumen[0].data.klaim.status === 'disetujui' && SC2.dokumen[0].data.klaim.nilai === 250000 && SC2.dokumen[0].data.klaim.nilaiDari === 'owner' && SC2.dokumen[0].data.klaim.tanggal === W.tanggal && KLAIM_CARA.length === 3 && susunCatatanPemasok(idO, Object.assign({}, isiCP, { cara: 'catat' }), W).dokumen[0].data.klaim.nilai === 0, J(SC2.dokumen && SC2.dokumen[0].data.klaim));
var dK2 = drafDariKedatangan(idO); dK2.alasan = 'salah ketik harga'; dK2.baris[0].hargaPerKg = '13.100'; var SK2 = susunSimpanMasuk(dK2, W, true);
ok('koreksi kedatangan TIDAK menghapus catatan pemasok & klaim yang sudah tersimpan', !SK2.tolak && SK2.dokumen[0].data.catatanPemasok.length === 2 && SK2.dokumen[0].data.klaim.cara === 'potong' && SK2.dokumen[0].data.merkList[0].hargaPerKg === 13100, J([SK2.tolak, SK2.dokumen && SK2.dokumen[0].data.klaim]));
var DF = cpDaftar(40);
ok('daftar bahan berunding: kedatangan bercatatan + klaim terbuka ikut (terbuka, 2 catatan); kedatangan tanpa catatan & tanpa selisih tidak ikut; kosongkan catatan = kolomnya dihapus dari dokumen', DF.some(function (x) { return String(x.id) === String(idO) && x.terbuka === true && x.nCatatan === 2; }) && !DF.some(function (x) { return x.id === 'b2'; }) && (function () { var X = susunCatatanPemasok(idO, { baris: [], cara: '' }, W); return !X.tolak && X.dokumen[0].data.catatanPemasok === undefined && X.dokumen[0].data.klaim === undefined; })(), J(DF));
// ---- SURAT untuk pemasok (Laporan › Dokumen kecil): isi = catatan Barang masuk apa adanya
var DKP = dokumenKecil('pemasok', String(idO), '', new Date('2026-09-20T10:00:00+07:00')); var brsP = DKP.baris.map(function (b) { return b.nama; }).join(' | ');
var S5 = cpIsiSurat(idO);
ok('Tahap 5: struk di kartu tanda terima & surat berkop dari SATU penyusun — baris cpIsiSurat = baris Dokumen kecil (nama, angka, kelompok), sub & kalimat asalnya sama; kedatangan tanpa catatan & tanpa usul TIDAK bisa dicetak (b1); yang baru punya usul dari timbang (catatan belum disimpan) BISA', J(S5.baris.map(function (b) { return [b.nama, b.n === '' ? null : b.n, b.kelas]; })) === J(DKP.baris.map(function (b) { return [b.nama, b.n, b.kelas]; })) && S5.baris.length > 3 && S5.sub === DKP.sub && S5.identitas === DKP.identitas && S5.judul === DKP.judul
  && cpIsiSurat('b1').bisaCetak === false && cpIsiSurat('b1').ada === false && cpIsiSurat('tidak-ada') === null && S50.bisaCetak === true && S50.ada === false && S50.C.usul.length === 1, J([S5.baris.slice(0, 3), DKP.baris.slice(0, 3), cpIsiSurat('b1').bisaCetak, S50.bisaCetak, S50.ada]));
ok('surat pemasok (tangan): judul & pemasok; baris nota Angsa 2.000 kg @ Rp13.000 = 26 jt; timbang sampel 5 karung rata-rata 49,5 → perkiraan 1.980 kg, KURANG 20 kg; catatan kurang & tertinggal; permintaan "minta bon dipotong" Rp260.000', DKP.judul === 'Catatan untuk Pemasok' && /PEMASOK C/.test(DKP.sub) && /bon/.test(DKP.sub) && DKP.baris.some(function (b) { return /Angsa · 2000 kg @ Rp13\.000\/kg/.test(b.nama) && b.n === 26000000; }) && /timbang sampel 5 karung, rata-rata 49,5 kg per karung → perkiraan 1980 kg — KURANG 20 kg/.test(brsP) && /Kurang · Angsa · 20 kg — timbang sampel 5 karung/.test(brsP) && /Tertinggal · Perahu · 2 karung/.test(brsP) && DKP.baris[DKP.baris.length - 1].n === 260000 && /Minta dipotong \/ uang kembali/.test(DKP.baris[DKP.baris.length - 1].nama) && /perkiraan/.test(DKP.identitas) && DKP.pilihan.some(function (x) { return x.id === String(idO); }), J([DKP.sub, brsP, DKP.identitas]));
ok('surat pemasok: kedatangan TANPA catatan tidak dicetak (ditolak dengan kalimat & jalan menulisnya); jenis "Catatan untuk pemasok" terdaftar di dokumen kecil', /belum punya catatan untuk pemasok/.test(dokumenKecil('pemasok', 'b1', '', new Date('2026-09-20T10:00:00+07:00')).tolak) && JENIS_KECIL.some(function (j) { return j.id === 'pemasok' && j.nama === 'Catatan untuk pemasok'; }));
// ==================== Paket Barang masuk & mutu, Tahap 2 (owner 26 Nov 2026): potong bon membukukan · retur · tolak saat datang · catatan bebas ====================
// keadaan: kedatangan idO (PEMASOK C, BON) Angsa 40 × 50 kg @ 13.000 = 26 jt; catatan "kurang Angsa 20 kg" + klaim minta bon dipotong (status: disampaikan)
var stokAngsa = function () { return Math.round(hitungStokKarungPerMerk().Angsa.sisaKg * 100) / 100; };
ok('potong bon: klaim yang BELUM disetujui pemasok tidak bisa dibukukan (ditolak dengan kalimat); kedatangan lain tanpa klaim potong juga', /SETUJU/.test(hitungPotongKlaim(idO).tolak) && !!susunPotongKlaim(idO, W).tolak && /bukan "minta bon dipotong"/.test(hitungPotongKlaim('b1').tolak));
var SCs = susunCatatanPemasok(idO, Object.assign({}, isiCP, { status: 'disetujui' }), W); terapkanKeCache(SCs.dokumen);
var HP = hitungPotongKlaim(idO);
ok('potong bon (tangan): hanya baris "kurang" yang dipotong (tertinggal tidak) — Angsa 2.000 → 1.980 kg; nilai turun 20 × 13.000 = Rp260.000; bon 26.000.000 → 25.740.000', !HP.tolak && HP.baris.length === 1 && HP.baris[0].kgPotong === 20 && HP.baris[0].kgNota === 2000 && HP.baris[0].kgBaru === 1980 && HP.rp === 260000 && HP.kg === 20 && HP.bonLama === 26000000 && HP.bonBaru === 25740000, J(HP));
var u1 = utangSemua(), st1 = stokAngsa(), laba1 = hitungLabaBersihRentang('2026-09-01', '2026-09-30').labaBersih;
var SP = susunPotongKlaim(idO, W); var bP = SP.dokumen ? SP.dokumen[0].data : {};
ok('potong bon: kedatangan dikoreksi — kg buku 1.980, kgPotong 20, nilai 25.740.000, HARGA per kg tetap 13.000, jumlah karung tetap 40, bongkar & ongkir tetap; klaim jadi SELESAI + dibukukan; jejak potongan tercatat; catatan tidak hilang', !SP.tolak && SP.dokumen[0].koleksi === 'batchMasuk' && bP.merkList[0].totalKg === 1980 && bP.merkList[0].kgPotong === 20 && bP.merkList[0].subtotalHarga === 25740000 && bP.merkList[0].hargaPerKg === 13000 && bP.merkList[0].jumlahKarung === 40 && bP.biayaBongkar === 200000 && bP.ongkosKirim === 140000 && bP.klaim.status === 'selesai' && bP.klaim.dibukukan.kg === 20 && bP.klaim.dibukukan.rp === 260000 && bP.potongan.length === 1 && bP.potongan[0].jenis === 'klaim' && bP.catatanPemasok.length === 2 && /bon turun Rp260\.000/.test(SP.patch.kabar), J([SP.tolak, bP.merkList, bP.klaim]));
terapkanKeCache(SP.dokumen);
ok('potong bon (tangan, Tahap 6): bon pemasok turun TEPAT Rp260.000; stok Angsa TIDAK turun (kg bukunya sudah 1.980 dari timbang sampel — kurangnya memang tidak pernah masuk buku); laba September tidak berubah', u1 - utangSemua() === 260000 && Math.round((st1 - stokAngsa()) * 100) / 100 === 0 && /Stok tidak berubah/.test(SP.patch.kabar) && hitungLabaBersihRentang('2026-09-01', '2026-09-30').labaBersih === laba1, J([u1 - utangSemua(), st1 - stokAngsa()]));
ok('potong bon: tidak bisa dibukukan DUA kali; cara klaim yang sudah dibukukan tidak bisa diganti / dihapus; timbang tetap dibanding nota ASLI 2.000 kg (bukan 1.980)', /sudah dibukukan/.test(hitungPotongKlaim(idO).tolak) && !!susunPotongKlaim(idO, W).tolak && /sudah dibukukan/.test(susunCatatanPemasok(idO, Object.assign({}, isiCP, { cara: 'ganti' }), W).tolak) && /sudah dibukukan/.test(susunCatatanPemasok(idO, { baris: [], cara: '' }, W).tolak) && cpKedatangan(idO).timbang.baris[0].kgNota === 2000 && cpKedatangan(idO).timbang.baris[0].selisihKg === -20 && cpKedatangan(idO).potongan.length === 1);
var dK3 = drafDariKedatangan(idO);
ok('potong bon: draf koreksi membawa kg yang sudah dipotong (20) — koreksi lain sesudahnya tidak mengembalikan kg; hitung ulang tetap 1.980 kg', dK3.baris[0].kgPotong === '20' && hitungMasuk(dK3).sah[0].totalKg === 1980 && hitungMasuk(dK3).sah[0].kgNota === 2000 && hitungMasuk(dK3).nilaiBeras === 25740000, J(dK3.baris[0]));
// ---- RETUR sesudah masuk stok (tangan): Angsa dikembalikan 100 kg → kg buku 1.880; nilai turun 100 × 13.000 = Rp1.300.000; bon 25.740.000 → 24.440.000
var HR = hitungReturPemasok(idO, { merk: 'Angsa', kg: '100', alasan: 'berkutu' }); var u2 = utangSemua(), st2 = stokAngsa();
var SR = susunReturPemasok(idO, { merk: 'Angsa', kg: '100', alasan: 'berkutu' }, W); var bR = SR.dokumen ? SR.dokumen[0].data : {};
ok('retur (tangan): Angsa 1.980 → 1.880 kg; bon 25.740.000 → 24.440.000 (turun Rp1.300.000); kgPotong jadi 120 (klaim 20 + retur 100); jejak potongan kedua berjenis retur + alasan', !HR.tolak && HR.rp === 1300000 && HR.bonBaru === 24440000 && HR.baris[0].kgSudah === 20 && !SR.tolak && bR.merkList[0].totalKg === 1880 && bR.merkList[0].kgPotong === 120 && bR.merkList[0].subtotalHarga === 24440000 && bR.potongan.length === 2 && bR.potongan[1].jenis === 'retur' && bR.potongan[1].alasan === 'berkutu' && bR.klaim.status === 'selesai', J([HR, SR.tolak]));
terapkanKeCache(SR.dokumen);
ok('retur (tangan): bon turun TEPAT Rp1.300.000 dan stok Angsa turun TEPAT 100 kg', u2 - utangSemua() === 1300000 && Math.round((st2 - stokAngsa()) * 100) / 100 === 100, J([u2 - utangSemua(), st2 - stokAngsa()]));
ok('retur: ditolak dengan kalimat — tanpa alasan, kg kosong / nol, nama yang tidak ada di kedatangan, lebih dari sisa buku, menghabiskan baris; kedatangan TUNAI dikenali (jalur uang kembali, diuji di Tahap 3)', /alasan/.test(susunReturPemasok(idO, { merk: 'Angsa', kg: '10', alasan: '' }, W).tolak) && !!susunReturPemasok(idO, { merk: 'Angsa', kg: '', alasan: 'berkutu' }, W).tolak && !!susunReturPemasok(idO, { merk: 'Angsa', kg: '0', alasan: 'berkutu' }, W).tolak && /tidak ada di baris kedatangan/.test(susunReturPemasok(idO, { merk: 'Merpati', kg: '10', alasan: 'berkutu' }, W).tolak) && /menghabiskan seluruh baris|sisa di buku/.test(susunReturPemasok(idO, { merk: 'Angsa', kg: '999999', alasan: 'berkutu' }, W).tolak) && hitungPotong('b2', [{ merk: 'Merpati', kg: 10 }], 'klaim').tunai === true && hitungPotong(idO, [{ merk: 'Angsa', kg: 1 }], 'klaim').tunai === false);
// bon yang SUDAH DIBAYAR: nilai sesudah potong tidak boleh di bawah yang dibayar (penjaga jalur koreksi kedatangan ikut berlaku)
terapkanKeCache([{ koleksi: 'utangPemasokMutasi', data: { id: 'byO', tanggal: '2026-09-20', jam: '11:00', tipe: 'bayar', pemasok: 'PEMASOK C', nominal: 24400000, bonId: String(idO), bonTanggal: '2026-09-20', dari: 'laci' } }]);
var SRb = susunReturPemasok(idO, { merk: 'Angsa', kg: '10', alasan: 'apek sekali' }, W);
ok('retur pada bon yang sudah dibayar Rp24.400.000: mengembalikan 10 kg membuat nilai bon 24.310.000 < yang dibayar → DITOLAK (tanpa dokumen), kalimatnya menyebut sudah dibayar', !!SRb.tolak && !SRb.dokumen && /dibayar/.test(SRb.tolak), J(SRb.tolak));
// ---- TOLAK SAAT DATANG (tangan): Angsa 10 karung diterima (500 kg, 6,5 jt); Perahu 5 karung DITOLAK (250 kg, 3,5 jt) — tidak masuk stok & bon
var dT = drafMasukKosong(W); dT.pemasok = 'PEMASOK C'; dT.caraBayar = 'utang'; dT.catatanBebas = '  Tolong kirim pengganti Perahu minggu depan.  ';
dT.baris = [Object.assign(barisMasukKosong(), { merk: 'Angsa', jumlahKarung: '10', beratKarung: 50, hargaPerKg: '13.000', varian: 'sama' }), Object.assign(barisMasukKosong(), { merk: 'Perahu', jumlahKarung: '5', beratKarung: 50, hargaPerKg: '14.000', varian: 'sama', ditolak: '1', alasanTolak: 'berkutu' })];
var hT = hitungMasuk(dT); var u3 = utangSemua(); var ST = susunSimpanMasuk(dT, W, true); var bT = ST.dokumen ? ST.dokumen[0].data : {};
ok('tolak saat datang (tangan): yang dihitung hanya Angsa — 10 karung, 500 kg, Rp6.500.000; Perahu 5 karung tercatat ditolak (250 kg, Rp3.500.000, alasan) dan TIDAK ada di baris kedatangan', hT.sah.length === 1 && hT.ditolak.length === 1 && hT.kg === 500 && hT.karung === 10 && hT.nilaiBeras === 6500000 && !ST.tolak && bT.merkList.length === 1 && bT.merkList[0].merk === 'Angsa' && bT.ditolak.length === 1 && bT.ditolak[0].merk === 'Perahu' && bT.ditolak[0].jumlahKarung === 5 && bT.ditolak[0].kg === 250 && bT.ditolak[0].nilai === 3500000 && bT.ditolak[0].alasan === 'berkutu', J([ST.tolak, bT.merkList, bT.ditolak]));
var stP0 = (hitungStokKarungPerMerk().Perahu || { sisaKg: 0 }).sisaKg; terapkanKeCache(ST.dokumen); var idT2 = bT.id;
ok('tolak saat datang (tangan): bon naik TEPAT Rp6.500.000 (yang ditolak tidak ditagih); stok Perahu tidak bertambah; catatan bebas tersimpan rapi', utangSemua() - u3 === 6500000 && (hitungStokKarungPerMerk().Perahu || { sisaKg: 0 }).sisaKg === stP0 && bT.catatanBebas === 'Tolong kirim pengganti Perahu minggu depan.', J([utangSemua() - u3, bT.catatanBebas]));
ok('tolak saat datang: tanpa alasan DITOLAK simpan; semua baris ditolak → tidak ada kedatangan yang dicatat (ditolak dengan kalimat)', (function () { var d = JSON.parse(J(dT)); d.baris[1].alasanTolak = ''; var X = susunSimpanMasuk(d, W, true); return /tulis alasannya/.test(X.tolak || '') && !X.dokumen; })() && (function () { var d = JSON.parse(J(dT)); d.baris[0].ditolak = '1'; d.baris[0].alasanTolak = 'apek'; var X = susunSimpanMasuk(d, W, true); return /minimal satu baris/.test(X.tolak || '') && !X.dokumen; })());
var CT = cpKedatangan(idT2); var DKT = dokumenKecil('pemasok', String(idT2), '', new Date('2026-09-20T10:00:00+07:00')); var brsT = DKT.baris.map(function (b) { return b.nama; }).join(' | ');
ok('surat pemasok: kedatangan yang hanya punya baris ditolak + catatan bebas TETAP bisa dicetak; memuat "Ditolak saat datang · Perahu · 5 karung × 50 kg — berkutu" dan catatan bebasnya', CT.ada === true && CT.ditolak.length === 1 && CT.bebas === 'Tolong kirim pengganti Perahu minggu depan.' && /Perahu · 5 karung × 50 kg — berkutu/.test(brsT) && /Tolong kirim pengganti Perahu minggu depan\./.test(brsT) && !/belum punya catatan/.test(DKT.tolak || ''), J([brsT, DKT.tolak]));
var DKO = dokumenKecil('pemasok', String(idO), '', new Date('2026-09-20T10:00:00+07:00'));
ok('surat pemasok: potongan yang sudah dibukukan ikut tercetak — klaim 20 kg (−Rp260.000) & retur 100 kg (−Rp1.300.000)', DKO.baris.some(function (b) { return /bon dipotong \(klaim kurang timbang\) · 20 kg/.test(b.nama) && b.n === -260000; }) && DKO.baris.some(function (b) { return /dikembalikan ke pemasok · 100 kg — berkutu/.test(b.nama) && b.n === -1300000; }), J(DKO.baris.map(function (b) { return [b.nama, b.n]; })));
// ---- CATATAN BEBAS lewat lembar catatan: disimpan tanpa baris & tanpa klaim, uang tidak berubah; koreksi kedatangan membawanya; dikosongkan = dihapus
var uB = uang(); var SB = susunCatatanPemasok(idT2, { baris: [], cara: '', bebas: 'Perahu jangan dikirim lagi sebelum dicek.' }, W);
ok('catatan bebas: bisa disimpan sendirian (tanpa baris, tanpa klaim); kolom lain kedatangan tidak berubah; lebih dari 600 huruf ditolak', !SB.tolak && SB.dokumen[0].data.catatanBebas === 'Perahu jangan dikirim lagi sebelum dicek.' && J(SB.dokumen[0].data.merkList) === J(bT.merkList) && SB.dokumen[0].data.ditolak.length === 1 && /paling panjang/.test(susunCatatanPemasok(idT2, { baris: [], cara: '', bebas: new Array(700).join('x') }, W).tolak), J(SB.tolak));
terapkanKeCache(SB.dokumen);
ok('catatan bebas: stok, bon & laba sama persis sebelum/sesudah; draf koreksi membawanya; mengosongkannya menghapus kolomnya', uang() === uB && drafDariKedatangan(idT2).catatanBebas === 'Perahu jangan dikirim lagi sebelum dicek.' && (function () { var X = susunCatatanPemasok(idT2, { baris: [], cara: '', bebas: '' }, W); return !X.tolak && X.dokumen[0].data.catatanBebas === undefined && X.dokumen[0].data.ditolak.length === 1; })());
// ==================== TAHAP 3 (owner 26 Nov 2026) — hitung tangan ====================
// ---- KLAIM LANGSUNG SAAT DATANG, TUNAI: Merpati 10 × 50 kg @ Rp15.000 = nota 500 kg / Rp7.500.000; kurang 12,5 kg → dibukukan 487,5 kg / Rp7.312.500 (turun Rp187.500)
var gerak = function (id) { return daftarGerakanKas().filter(function (r) { return String(r.id) === String(id); }).reduce(function (a, r) { return a + r.keluar - r.masuk; }, 0); };
var stokKg = function (m) { return Math.round(((hitungStokKarungPerMerk()[m] || { sisaKg: 0 }).sisaKg) * 1000) / 1000; };
var dL = drafMasukKosong(W); dL.pemasok = 'PEMASOK B'; dL.caraBayar = 'tunai'; dL.alasanPotong = '  karung bocor  ';
dL.baris = [Object.assign(barisMasukKosong(), { merk: 'Merpati', jumlahKarung: '10', beratKarung: 50, hargaPerKg: '15.000', varian: 'sama', kgPotong: '12,5' })];
var hL = hitungMasuk(dL); var sM0 = stokKg('Merpati'); var SL = susunSimpanMasuk(dL, W, true); var bL = SL.dokumen ? SL.dokumen[0].data : {};
ok('klaim langsung (tunai, tangan): nota 500 kg − 12,5 = 487,5 kg dibukukan; nilai 487,5 × 15.000 = Rp7.312.500; dipotong Rp187.500; harga per kg tetap', hL.kg === 487.5 && hL.nilaiBeras === 7312500 && hL.potongKg === 12.5 && hL.potongRp === 187500 && hL.sah[0].kgNota === 500 && hL.sah[0].hargaPerKg === 15000 && !SL.tolak && bL.merkList[0].totalKg === 487.5 && bL.merkList[0].kgPotong === 12.5 && bL.merkList[0].subtotalHarga === 7312500 && bL.merkList[0].hargaPerKg === 15000 && bL.caraBayar === 'tunai', J([SL.tolak, hL.kg, hL.nilaiBeras, hL.potongRp, bL.merkList]));
ok('klaim langsung: jejaknya di kedatangan — satu potongan bertanda saatDatang, 12,5 kg, Rp187.500, alasan dirapikan; kabar menyebutnya', bL.potongan && bL.potongan.length === 1 && bL.potongan[0].jenis === 'klaim' && bL.potongan[0].saatDatang === true && bL.potongan[0].kg === 12.5 && bL.potongan[0].rp === 187500 && bL.potongan[0].alasan === 'karung bocor' && bL.potongan[0].baris[0].merk === 'Merpati' && bL.potongan[0].baris[0].kg === 12.5 && /sudah dipotong 12,5 kg \(Rp187\.500\)/.test(SL.patch.kabar), J([bL.potongan, SL.patch && SL.patch.kabar]));
terapkanKeCache(SL.dokumen); var idL = bL.id;
ok('klaim langsung (tunai): stok Merpati bertambah TEPAT 487,5 kg; uang keluar laci hari itu TEPAT Rp7.312.500 (bukan nilai nota 7,5 jt)', Math.abs(stokKg('Merpati') - sM0 - 487.5) < 0.001 && gerak(idL) === 7312500, J([stokKg('Merpati') - sM0, gerak(idL)]));
var CL = cpKedatangan(idL); var DKL = dokumenKecil('pemasok', String(idL), '', new Date('2026-09-20T10:00:00+07:00'));
ok('klaim langsung: tampil di kartu catatan & surat pemasok sebagai "dipotong saat datang" 12,5 kg (−Rp187.500)', CL.potongan.length === 1 && CL.potongan[0].saatDatang === true && /dipotong saat datang/.test(CL.potongan[0].jenisNama) && DKL.baris.some(function (b) { return /dipotong saat datang \(kurang timbang\) · 12,5 kg — karung bocor/.test(b.nama) && b.n === -187500; }), J([CL.potongan, DKL.tolak, DKL.baris && DKL.baris.map(function (b) { return b.nama; })]));
// koreksi kedatangan itu (harga salah ketik 15.000 → 15.100) membawa potongannya, tidak menulis jejak kedua: 487,5 × 15.100 = Rp7.361.250
var dLK = drafDariKedatangan(idL); dLK.alasan = 'salah ketik harga'; dLK.baris[0].hargaPerKg = '15100'; dLK.baris[0].varian = 'sama'; var SLK = susunSimpanMasuk(dLK, W, true);
ok('klaim langsung: koreksi kedatangan membawa kg potongnya (487,5 kg × 15.100 = Rp7.361.250) dan TIDAK menambah / mengganti jejak potongan (tetap Rp187.500, alasan aslinya)', !SLK.tolak && SLK.dokumen[0].data.merkList[0].totalKg === 487.5 && SLK.dokumen[0].data.merkList[0].kgPotong === 12.5 && SLK.dokumen[0].data.merkList[0].subtotalHarga === 7361250 && SLK.dokumen[0].data.potongan.length === 1 && SLK.dokumen[0].data.potongan[0].rp === 187500 && SLK.dokumen[0].data.potongan[0].alasan === 'karung bocor', J([SLK.tolak, SLK.dokumen && SLK.dokumen[0].data.merkList, SLK.dokumen && SLK.dokumen[0].data.potongan]));
// ---- KLAIM LANGSUNG, BON: Angsa 20 × 50 kg @ Rp13.000 = nota 1.000 kg / Rp13.000.000; kurang 20 kg → 980 kg / Rp12.740.000 jadi bon
var dLB = drafMasukKosong(W); dLB.pemasok = 'PEMASOK C'; dLB.caraBayar = 'utang'; dLB.baris = [Object.assign(barisMasukKosong(), { merk: 'Angsa', jumlahKarung: '20', beratKarung: 50, hargaPerKg: '13000', varian: 'sama', kgPotong: '20' })];
var uL0 = utangSemua(); var SLB = susunSimpanMasuk(dLB, W, true); if (SLB.dokumen) terapkanKeCache(SLB.dokumen);
ok('klaim langsung (bon, tangan): bon naik TEPAT Rp12.740.000 (980 kg × 13.000), bukan nilai nota 13 jt; jejak potong 20 kg / Rp260.000 dengan alasan bawaan', !SLB.tolak && utangSemua() - uL0 === 12740000 && SLB.dokumen[0].data.potongan[0].kg === 20 && SLB.dokumen[0].data.potongan[0].rp === 260000 && SLB.dokumen[0].data.potongan[0].alasan === 'kurang timbang saat datang' && gerak(SLB.dokumen[0].data.id) === 0, J([SLB.tolak, utangSemua() - uL0]));
ok('klaim langsung: potongan yang menghabiskan baris DITOLAK; baris ditolak tidak bisa sekaligus dipotong; tanpa potongan = tanpa kolom potongan', (function () { var d = JSON.parse(J(dLB)); d.baris[0].kgPotong = '1000'; var X = susunSimpanMasuk(d, W, true); return /menghabiskan seluruh baris/.test(X.tolak || '') && !X.dokumen; })() && (function () { var d = JSON.parse(J(dLB)); d.baris[0].ditolak = '1'; d.baris[0].alasanTolak = 'apek'; d.baris.push(Object.assign(barisMasukKosong(), { merk: 'Perahu', jumlahKarung: '10', beratKarung: 50, hargaPerKg: '14000', varian: 'sama' })); var X = susunSimpanMasuk(d, W, true); return /tidak bisa sekaligus dipotong/.test(X.tolak || ''); })() && (function () { var d = JSON.parse(J(dLB)); d.baris[0].kgPotong = ''; var X = susunSimpanMasuk(d, W, true); return !X.tolak && X.dokumen[0].data.potongan === undefined && X.dokumen[0].data.merkList[0].kgPotong === undefined && X.dokumen[0].data.merkList[0].totalKg === 1000; })());

// ---- ISI KARUNG BEBAS: bawaan 50 & 25; owner menambah 10 · 2,5 · 0,5; setelan lain di dokumen yang sama tidak hilang
terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'catatStok', tempoHari: 21 } }]);
ok('isi karung: belum diatur = 50 & 25 (bawaan, bukan milik owner); baris baru berisi 50', J(ukuranKarungPilihan()) === '[50,25]' && ukuranMilikOwner() === false && barisMasukKosong().beratKarung === 50);
var SU1 = susunTambahUkuran('2,5', W);
ok('isi karung: tambah 2,5 kg → daftar 50 · 25 · 2,5 (besar dulu) di aturanToko/catatStok; tempo bon 21 hari ikut tersalin', !SU1.tolak && SU1.dokumen.length === 1 && SU1.dokumen[0].koleksi === 'aturanToko' && SU1.dokumen[0].data.id === 'catatStok' && J(SU1.dokumen[0].data.ukuranKarung) === '[50,25,2.5]' && SU1.dokumen[0].data.tempoHari === 21, J(SU1));
terapkanKeCache(SU1.dokumen); terapkanKeCache(susunTambahUkuran('0,5', W).dokumen); terapkanKeCache(susunTambahUkuran('10', W).dokumen);
ok('isi karung: 0,5 kg dan 10 kg ikut; urutan 50 · 25 · 10 · 2,5 · 0,5; kini milik owner; tempo bon tetap 21', J(ukuranKarungPilihan()) === '[50,25,10,2.5,0.5]' && ukuranMilikOwner() === true && aturCatat().tempoHari === 21, J(ukuranKarungPilihan()));
ok('isi karung: DITOLAK dengan kalimat — bukan angka, kosong, di bawah 0,25 kg, di atas 100 kg, tiga angka di belakang koma, sudah ada', !!susunTambahUkuran('abc', W).tolak && !!susunTambahUkuran('', W).tolak && /0,25–100/.test(susunTambahUkuran('0,1', W).tolak) && /0,25–100/.test(susunTambahUkuran('150', W).tolak) && /dua angka/.test(susunTambahUkuran('2,555', W).tolak) && /sudah ada/.test(susunTambahUkuran('2,5', W).tolak) && !susunTambahUkuran('abc', W).dokumen);
// Merpati 40 karung × 2,5 kg @ Rp15.000 = 100 kg / Rp1.500.000 → buku beras per kg Merpati (bukan buku ukuran sendiri)
var dU = drafMasukKosong(W); dU.pemasok = 'PEMASOK B'; dU.caraBayar = 'tunai'; dU.baris = [Object.assign(barisMasukKosong(), { merk: 'Merpati', jumlahKarung: '40', beratKarung: 2.5, hargaPerKg: '15000', varian: 'sama' })];
var sM1 = stokKg('Merpati'); var SUm = susunSimpanMasuk(dU, W, true); var bU = SUm.dokumen ? SUm.dokumen[0].data : {};
ok('isi karung 2,5 kg (tangan): 40 karung × 2,5 = 100 kg, Rp1.500.000; masuk buku Merpati sendiri (tanpa buku ukuran), isi karung tersimpan 2,5', !SUm.tolak && bU.merkList.length === 1 && bU.merkList[0].merk === 'Merpati' && bU.merkList[0].indukUkuran === undefined && bU.merkList[0].beratKarung === 2.5 && bU.merkList[0].jumlahKarung === 40 && bU.merkList[0].totalKg === 100 && bU.merkList[0].subtotalHarga === 1500000, J([SUm.tolak, bU.merkList]));
terapkanKeCache(SUm.dokumen);
ok('isi karung 2,5 kg: stok Merpati bertambah TEPAT 100 kg; Merpati yang punya karung 50 kg tetap dibuka per 50 kg', Math.abs(stokKg('Merpati') - sM1 - 100) < 0.001 && beratKarungBuka('Merpati') === 50, J([stokKg('Merpati') - sM1, beratKarungBuka('Merpati')]));
// merek yang HANYA datang karung 10 kg: Mentik 30 × 10 kg @ Rp16.000 = 300 kg / Rp4.800.000 → isi karung yang dibuka = 10 kg
var dU2 = drafMasukKosong(W); dU2.pemasok = 'PEMASOK B'; dU2.caraBayar = 'tunai'; dU2.baris = [Object.assign(barisMasukKosong(), { merk: 'Mentik', jumlahKarung: '30', beratKarung: 10, hargaPerKg: '16000', kelasPilih: true, kelas: '' })];
var SU2 = susunSimpanMasuk(dU2, W, true); if (SU2.dokumen) terapkanKeCache(SU2.dokumen);
ok('isi karung 10 kg (tangan): Mentik 30 × 10 = 300 kg, Rp4.800.000; merek yang tidak pernah datang 50 / 25 kg → karung yang dibuka 10 kg (bukan 50)', !SU2.tolak && SU2.dokumen[0].data.merkList[0].totalKg === 300 && SU2.dokumen[0].data.merkList[0].subtotalHarga === 4800000 && stokKg('Mentik') === 300 && beratKarungBuka('Mentik') === 10 && beratKarungBuka('Angsa') === 50, J([SU2.tolak, stokKg('Mentik'), beratKarungBuka('Mentik'), beratKarungBuka('Angsa')]));
ok('isi karung: ukuran tak wajar di baris (150 kg) DITOLAK dengan kalimat; melepas ukuran tidak mengubah kedatangan lama; satu ukuran terakhir tidak bisa dilepas', (function () { var d = JSON.parse(J(dU)); d.baris[0].beratKarung = 150; return /isi karungnya 150 kg/.test(susunSimpanMasuk(d, W, true).tolak || ''); })() && (function () { var X = susunHapusUkuran(2.5, W); if (X.tolak) return false; return J(X.dokumen[0].data.ukuranKarung) === '[50,25,10,0.5]' && X.dokumen[0].data.tempoHari === 21; })() && /tidak ada di daftar/.test(susunHapusUkuran(7, W).tolak) && (function () { terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'catatStok', tempoHari: 21, ukuranKarung: [10] } }]); var t = susunHapusUkuran(10, W).tolak; var b = barisMasukKosong().beratKarung; terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'catatStok', tempoHari: 21, ukuranKarung: [50, 25, 10, 2.5, 0.5] } }]); return /minimal satu/.test(t) && b === 10; })());

var PBk = pembukaBuku(2026, W); var PBm = []; (Array.isArray(PBk) ? PBk : (PBk.dokumen || [])).forEach(function (x) { if (x.koleksi === 'batchMasuk') (x.data.merkList || []).forEach(function (m) { PBm.push(m); }); });
ok('tutup buku: merek yang hanya datang karung 10 kg dibuka dengan isi karung 10 kg (Mentik 300 kg = 30 karung), bukan 50; Angsa & Merpati tetap 50', PBm.some(function (m) { return m.merk === 'Mentik' && m.beratKarung === 10 && m.jumlahKarung === 30 && m.totalKg === 300; }) && PBm.some(function (m) { return m.merk === 'Angsa' && m.beratKarung === 50; }) && PBm.some(function (m) { return m.merk === 'Merpati' && m.beratKarung === 50; }) && !PBm.some(function (m) { return m.merk === 'Mentik' && m.beratKarung === 50; }), J(PBm.filter(function (m) { return m.merk === 'Mentik' || m.merk === 'Merpati'; })));

// ---- UANG KEMBALI DARI PEMASOK (kedatangan TUNAI, klaim / retur BELAKANGAN)
// b2 = PEMASOK B, tunai 12 Sep, Merpati 2 × 50 kg @ 15.000 = 100 kg / Rp1.500.000.
// (a) patokan kas 11 Sep (kedatangan 12 Sep BELUM termuat): retur 10 kg = Rp150.000 → kedatangan jadi 90 kg / Rp1.350.000; TANPA dokumen patokan; kas buku naik 150.000 lewat belanja hari itu
terapkanKeCache([{ koleksi: 'pengaturan', data: { id: 'titikKas', tanggal: '2026-09-11', laci: 1000000, brankas: 0, rekening: 0, amplop: 0, diubahPada: '2026-09-11T14:00:00.000Z' } }]);
var k0 = kasPada(); var sM2 = stokKg('Merpati'); var HR = hitungReturPemasok('b2', { merk: 'Merpati', kg: '10', alasan: 'berkutu' }); var SR2 = susunReturPemasok('b2', { merk: 'Merpati', kg: '10', alasan: 'berkutu' }, W);
ok('uang kembali (tangan, hari belum ditutup): retur 10 kg kedatangan tunai → Rp150.000; belanja 1.500.000 → 1.350.000; HANYA kedatangannya yang ditulis (patokan kas tidak disentuh)', HR.tunai === true && HR.dalamTitik === false && HR.rp === 150000 && HR.uangKembali === 150000 && HR.bonLama === 1500000 && HR.bonBaru === 1350000 && !SR2.tolak && SR2.dokumen.length === 1 && SR2.dokumen[0].koleksi === 'batchMasuk' && SR2.dokumen[0].data.merkList[0].totalKg === 90 && SR2.dokumen[0].data.merkList[0].subtotalHarga === 1350000 && SR2.dokumen[0].data.potongan[0].uangKembali === 150000 && SR2.dokumen[0].data.potongan[0].kePatokan === false && /masuk LACI/.test(SR2.patch.kabar) && /belum ditutup/.test(SR2.patch.kabar), J([HR, SR2.tolak, SR2.dokumen && SR2.dokumen.length]));
terapkanKeCache(SR2.dokumen);
ok('uang kembali (hari belum ditutup): kas di buku naik TEPAT Rp150.000 dan stok Merpati turun TEPAT 10 kg', kasPada() - k0 === 150000 && Math.abs(sM2 - stokKg('Merpati') - 10) < 0.001, J([kasPada() - k0, sM2 - stokKg('Merpati')]));
// (b) patokan kas maju ke 15 Sep (kedatangan 12 Sep SUDAH termuat): klaim kurang 4 kg disetujui = Rp60.000 → kedatangan 86 kg / Rp1.290.000 + patokan laci 1.000.000 → 1.060.000
terapkanKeCache([{ koleksi: 'pengaturan', data: { id: 'titikKas', tanggal: '2026-09-15', laci: 1000000, brankas: 200000, rekening: 300000, amplop: 0, diubahPada: '2026-09-15T14:00:00.000Z' } }]);
terapkanKeCache(susunCatatanPemasok('b2', { baris: [{ jenis: 'kurang', merk: 'Merpati', jumlah: '4', satuan: 'kg', ket: 'ditimbang ulang' }], cara: 'potong', status: 'disetujui', nilai: '', catatan: '' }, W).dokumen);
var k1 = kasPada(); var sM3 = stokKg('Merpati'); var HK = hitungPotongKlaim('b2'); var SK2 = susunPotongKlaim('b2', W);
var dokT = SK2.dokumen ? SK2.dokumen.filter(function (x) { return x.koleksi === 'pengaturan'; }) : []; var dokB = SK2.dokumen ? SK2.dokumen.filter(function (x) { return x.koleksi === 'batchMasuk'; }) : [];
ok('uang kembali (tangan, hari SUDAH ditutup): klaim 4 kg → Rp60.000; kedatangan 90 → 86 kg, Rp1.290.000; patokan laci 1.000.000 → 1.060.000 dalam kiriman yang sama, brankas & rekening & tanggal patokan tidak berubah, jam pasang maju 1 milidetik', !HK.tolak && HK.tunai === true && HK.dalamTitik === true && HK.rp === 60000 && !SK2.tolak && SK2.dokumen.length === 2 && dokB.length === 1 && dokT.length === 1 && dokB[0].data.merkList[0].totalKg === 86 && dokB[0].data.merkList[0].subtotalHarga === 1290000 && dokT[0].data.id === 'titikKas' && dokT[0].data.laci === 1060000 && dokT[0].data.brankas === 200000 && dokT[0].data.rekening === 300000 && dokT[0].data.tanggal === '2026-09-15' && dokT[0].data.diubahPada === '2026-09-15T14:00:00.001Z' && dokB[0].data.potongan[1].uangKembali === 60000 && dokB[0].data.potongan[1].kePatokan === true && dokB[0].data.klaim.status === 'selesai' && dokB[0].data.klaim.dibukukan.rp === 60000 && /patokan laci/.test(SK2.patch.kabar), J([HK.tolak, SK2.tolak, SK2.dokumen]));
ok('paket A (UK-3): patokan yang dinaikkan uang kembali MEMBAWA jam pasang aslinya (dipasangPada 21:00 WIB 15 Sep) — cap ulang diubahPada saat ditulis tidak menggesernya', dokT.length === 1 && dokT[0].data.dipasangPada === '2026-09-15T14:00:00.000Z'
  && ugJamPasang(Object.assign({}, dokT[0].data, { diubahPada: '2026-09-19T03:00:00.000Z' })) === '21:00', J(dokT[0] && dokT[0].data));
terapkanKeCache(SK2.dokumen);
ok('uang kembali (hari sudah ditutup): kas di buku naik TEPAT Rp60.000 (lewat patokan laci), stok Merpati turun TEPAT 4 kg; klaim yang sudah dibukukan tidak bisa dibukukan lagi', kasPada() - k1 === 60000 && Math.abs(sM3 - stokKg('Merpati') - 4) < 0.001 && /sudah dibukukan/.test(susunPotongKlaim('b2', W).tolak || ''), J([kasPada() - k1, sM3 - stokKg('Merpati'), susunPotongKlaim('b2', W).tolak]));
ok('uang kembali: kedatangan BON tidak pernah menyentuh patokan kas; patokan bentuk lama (tanpa jam pasang) DITOLAK dengan kalimat, tanpa dokumen', (function () { var X = susunReturPemasok(idL === undefined ? 'x' : SLB.dokumen[0].data.id, { merk: 'Angsa', kg: '10', alasan: 'apek sekali' }, W); return !X.tolak && X.dokumen.every(function (d) { return d.koleksi !== 'pengaturan'; }) && X.hitung.tunai === false; })() && (function () { terapkanKeCache([{ koleksi: 'pengaturan', data: { id: 'titikKas', tanggal: '2026-09-15', laci: 1060000, brankas: 200000, rekening: 300000, amplop: 0 } }]); var X = susunReturPemasok('b2', { merk: 'Merpati', kg: '5', alasan: 'berkutu' }, W); terapkanKeCache([{ koleksi: 'pengaturan', data: { id: 'titikKas', tanggal: '2026-09-15', laci: 1060000, brankas: 200000, rekening: 300000, amplop: 0, diubahPada: '2026-09-15T14:00:00.001Z' } }]); return /bentuk lama/.test(X.tolak || '') && !X.dokumen; })());
// ---- UANG KEMBALI KE REKENING (owner 26 Nov 2026: "bisa juga selain laci, yaitu rekening")
// keadaan: b2 tinggal 86 kg / Rp1.290.000; patokan kas 15 Sep = laci 1.060.000 · brankas 200.000 · rekening 300.000
// (c) hari SUDAH ditutup, ke rekening: retur 6 kg = Rp90.000 → kedatangan 80 kg / Rp1.200.000; patokan REKENING 300.000 → 390.000, laci tetap 1.060.000
var k2 = kasPada(); var L2 = saldoKantong().laci; var Rk2 = saldoKantong().rekening; var SRr = susunReturPemasok('b2', { merk: 'Merpati', kg: '6', alasan: 'berkutu', tempat: 'rekening' }, W); var tR = SRr.dokumen ? SRr.dokumen.filter(function (x) { return x.koleksi === 'pengaturan'; }) : []; var bR = SRr.dokumen ? SRr.dokumen.filter(function (x) { return x.koleksi === 'batchMasuk'; }) : [];
ok('uang kembali ke REKENING (tangan, hari sudah ditutup): retur 6 kg → Rp90.000; kedatangan 80 kg / Rp1.200.000; patokan rekening 300.000 → 390.000, laci TETAP 1.060.000, brankas tetap; jejak bertempat rekening', !SRr.tolak && SRr.hitung.tempat === 'rekening' && SRr.hitung.dalamTitik === true && bR.length === 1 && tR.length === 1 && bR[0].data.merkList[0].totalKg === 80 && bR[0].data.merkList[0].subtotalHarga === 1200000 && tR[0].data.rekening === 390000 && tR[0].data.laci === 1060000 && tR[0].data.brankas === 200000 && tR[0].data.diubahPada === '2026-09-15T14:00:00.002Z' && bR[0].data.potongan[bR[0].data.potongan.length - 1].tempat === 'rekening' && bR[0].data.potongan[bR[0].data.potongan.length - 1].uangKembali === 90000 && /masuk REKENING/.test(SRr.patch.kabar), J([SRr.tolak, SRr.dokumen]));
terapkanKeCache(SRr.dokumen);
ok('uang kembali ke rekening (hari sudah ditutup): kas di buku naik TEPAT Rp90.000 — seluruhnya di rekening (+90.000), laci di buku tidak berubah', kasPada() - k2 === 90000 && saldoKantong().rekening - Rk2 === 90000 && saldoKantong().laci === L2, J([kasPada() - k2, saldoKantong().rekening - Rk2, saldoKantong().laci - L2]));
// (d) hari BELUM ditutup (patokan 11 Sep: laci 1.000.000 · rekening 300.000; belanja 12 Sep Rp1.200.000 + lainnya ikut dihitung sesudah patokan), ke rekening:
//     retur 5 kg = Rp75.000 → kedatangan 75 kg / Rp1.125.000; laci di buku naik sendiri 75.000 lalu dipindah: patokan laci 1.000.000 → 925.000, rekening 300.000 → 375.000
terapkanKeCache([{ koleksi: 'pengaturan', data: { id: 'titikKas', tanggal: '2026-09-11', laci: 1000000, brankas: 0, rekening: 300000, amplop: 0, diubahPada: '2026-09-11T14:00:00.000Z' } }]);
var k3 = kasPada(); var L3 = saldoKantong().laci; var Rk3 = saldoKantong().rekening; var SRd = susunReturPemasok('b2', { merk: 'Merpati', kg: '5', alasan: 'berkutu', tempat: 'rekening' }, W); var tD = SRd.dokumen ? SRd.dokumen.filter(function (x) { return x.koleksi === 'pengaturan'; }) : [];
ok('uang kembali ke REKENING (tangan, hari belum ditutup): retur 5 kg → Rp75.000; patokan laci 1.000.000 → 925.000 dan rekening 300.000 → 375.000 (jumlah patokan tetap 1.300.000)', !SRd.tolak && SRd.hitung.dalamTitik === false && SRd.dokumen.length === 2 && tD.length === 1 && tD[0].data.laci === 925000 && tD[0].data.rekening === 375000 && tD[0].data.laci + tD[0].data.rekening === 1300000 && tD[0].data.tanggal === '2026-09-11' && /dipindah ke rekening/.test(SRd.patch.kabar), J([SRd.tolak, tD]));
terapkanKeCache(SRd.dokumen);
ok('uang kembali ke rekening (hari belum ditutup): kas di buku naik TEPAT Rp75.000 — SELURUHNYA di rekening (+75.000), laci di buku tidak berubah', kasPada() - k3 === 75000 && saldoKantong().rekening - Rk3 === 75000 && saldoKantong().laci === L3, J([kasPada() - k3, saldoKantong().rekening - Rk3, saldoKantong().laci - L3]));
ok('uang kembali: ke LACI saat hari belum ditutup tetap tanpa dokumen patokan; tempat yang tidak dikenal dianggap laci', (function () { var X = susunReturPemasok('b2', { merk: 'Merpati', kg: '1', alasan: 'berkutu', tempat: 'laci' }, W); var Y = hitungReturPemasok('b2', { merk: 'Merpati', kg: '1', alasan: 'berkutu', tempat: 'dompet' }); return !X.tolak && X.dokumen.length === 1 && X.dokumen[0].data.potongan[X.dokumen[0].data.potongan.length - 1].tempat === 'laci' && Y.tempat === 'laci'; })());
ok('uang kembali ke rekening TANPA patokan kas sama sekali: DITOLAK dengan kalimat (tanpa dokumen); ke laci tetap bisa', (function () { var simpan = cacheMentah('pengaturan').slice(); pasok('pengaturan', simpan.filter(function (d) { return String(d.id) !== 'titikKas'; })); var adaT = !!ambilTitikKas(); var X = susunReturPemasok('b2', { merk: 'Merpati', kg: '1', alasan: 'berkutu', tempat: 'rekening' }, W); var Y = susunReturPemasok('b2', { merk: 'Merpati', kg: '1', alasan: 'berkutu' }, W); pasok('pengaturan', simpan); return !adaT && /belum disetel/.test(X.tolak || '') && !X.dokumen && !Y.tolak && Y.dokumen.length === 1; })());

// ==================== TAHAP 4 (owner 26 Nov 2026: "lanjut sisa yang belum dibangun") ====================
var T4 = function (laci, rek, tgl) { terapkanKeCache([{ koleksi: 'pengaturan', data: { id: 'titikKas', tanggal: tgl || '2026-09-18', laci: laci, brankas: 0, rekening: rek || 0, amplop: 0, diubahPada: '2026-09-18T14:00:00.000Z' } }]); };
var titikDok = function (R) { return (R.dokumen || []).filter(function (x) { return x.koleksi === 'pengaturan'; }); };
var brsB = function (o) { return Object.assign(barisMasukKosong(), { varian: 'sama' }, o); };
var kmSisa = function (n, u) { var x = hitungStokKemasan()[kunciKemasan(n, u)]; return x ? x.sisaUnit : null; };
T4(5000000, 0);
// ---- (A) KEMASAN JADI: PEMASOK C tunai 20 Sep, bongkar Rp30.000 — Angsa 10 × 50 kg @ 13.000 = 500 kg / Rp6.500.000 + "Angsa Mini" 20 kemasan × 5 kg @ 14.000 = 100 kg / Rp1.400.000
//      bongkar dibagi per kg (600 kg → Rp50/kg): Angsa Rp25.000, kemasan Rp5.000 → modal per kemasan (1.400.000 + 5.000) ÷ 20 = Rp70.250; total keluar laci Rp7.930.000
var dK = drafMasukKosong(W); dK.pemasok = 'PEMASOK C'; dK.caraBayar = 'tunai'; dK.bongkar = '30000';
dK.baris = [brsB({ merk: 'Angsa', jumlahKarung: '10', beratKarung: 50, hargaPerKg: '13000' }), brsB({ masuk: 'kemasan', merk: 'Angsa Mini', jumlahKarung: '20', beratKarung: 5, hargaPerKg: '14000' })];
var hK = hitungMasuk(dK); var kasK = kasPada(); var sAK = stokKg('Angsa'); var SK = susunSimpanMasuk(dK, W, true); var bK = SK.dokumen ? SK.dokumen[0].data : { merkList: [] }; var pK = SK.dokumen ? SK.dokumen.filter(function (x) { return x.koleksi === 'produksiKemasan'; }) : [];
ok('kemasan jadi (tangan): 20 × 5 kg @ 14.000 = 100 kg / Rp1.400.000; bongkar 30.000 dibagi per kg → kemasan Rp5.000, modal per kemasan Rp70.250; total Rp7.930.000; karung dihitung 10 (kemasan bukan karung)', hK.sah.length === 1 && hK.kemasan.length === 1 && hK.kemasan[0].totalKg === 100 && hK.kemasan[0].subtotalHarga === 1400000 && hK.kemasan[0].alokasiBongkar === 5000 && hK.kemasan[0].hppPerUnit === 70250 && hK.sah[0].alokasiBongkar === 25000 && hK.nilaiKemasan === 1400000 && hK.unitKemasan === 20 && hK.total === 7930000 && hK.karung === 10 && hK.kg === 500, J([hK.kemasan, hK.total, hK.karung, hK.kg]));
ok('kemasan jadi: dokumen = baris kedatangan berbentuk bal (nilainya tetap di belanja) + SATU dokumen beli-jadi pasangannya (20 unit, modal 70.250, tanpa beras karung & kantong)', !SK.tolak && bK.merkList.length === 2 && bK.merkList[0].merk === 'Angsa' && bK.merkList[0].bentuk === undefined && bK.merkList[1].bentuk === 'bal' && bK.merkList[1].kemasanJadi === true && bK.merkList[1].merk === 'Angsa Mini' && bK.merkList[1].ukuranBag === 5 && bK.merkList[1].jumlahBal === 20 && bK.merkList[1].jumlahPcs === 20 && bK.merkList[1].totalKg === 100 && bK.merkList[1].subtotalHarga === 1400000 && bK.merkList[1].id === '2'
  && pK.length === 1 && pK[0].data.namaProduk === 'Angsa Mini' && pK[0].data.ukuranKemasan === 5 && pK[0].data.jumlahUnit === 20 && pK[0].data.hppPerUnit === 70250 && pK[0].data.beliJadi === true && String(pK[0].data.dariBatch) === String(bK.id) && pK[0].data.kgDipakai === 0 && pK[0].data.kantongJumlah === 0 && pK[0].data.tanggal === '2026-09-20' && /masuk buku Kemasan/.test(SK.patch.kabar), J([SK.tolak, bK.merkList, pK]));
terapkanKeCache(SK.dokumen);
ok('kemasan jadi: buku Kemasan "Angsa Mini 5 kg" = 20 unit bermodal Rp70.250; buku beras Angsa naik TEPAT 500 kg (bukan 600) dan tidak ada buku beras "Angsa Mini"; laci keluar TEPAT Rp7.930.000', kmSisa('Angsa Mini', 5) === 20 && Math.round(hitungStokKemasan()[kunciKemasan('Angsa Mini', 5)].hppRataRataPerUnit) === 70250 && Math.abs(stokKg('Angsa') - sAK - 500) < 0.001 && hitungStokKarungPerMerk()['Angsa Mini'] === undefined && kasPada() - kasK === -7930000, J([kmSisa('Angsa Mini', 5), hitungStokKemasan()[kunciKemasan('Angsa Mini', 5)], stokKg('Angsa') - sAK, kasPada() - kasK]));
ok('kemasan jadi: DITOLAK dengan kalimat — jumlah pecahan, nama kosong, dua baris kemasan yang sama; kedatangan hanya kemasan (tanpa karung) tetap bisa', (function () { var d = JSON.parse(J(dK)); d.baris[1].jumlahKarung = '2,5'; return /bilangan bulat/.test(susunSimpanMasuk(d, W, true).tolak || ''); })() && (function () { var d = JSON.parse(J(dK)); d.baris[1].merk = ''; return /nama kemasannya belum diisi/.test(susunSimpanMasuk(d, W, true).tolak || ''); })()
  && (function () { var d = JSON.parse(J(dK)); d.baris.push(JSON.parse(J(d.baris[1]))); return /tertulis dua kali/.test(susunSimpanMasuk(d, W, true).tolak || ''); })() && (function () { var d = JSON.parse(J(dK)); d.baris = [d.baris[1]]; var X = susunSimpanMasuk(d, W, false); return !X.tolak && X.dokumen[0].data.merkList.length === 1 && X.dokumen[0].data.merkList[0].bentuk === 'bal' && X.hitung.kemasan[0].hppPerUnit === 71500; })());
ok('kemasan jadi: buku kedatangan menyebut "20 kemasan 5 kg"; koreksi harga karungnya membawa baris kemasan APA ADANYA; koreksi bongkar DITOLAK (modal per kemasan ikut dihitung dari situ)', /Angsa Mini 20 kemasan 5 kg/.test(daftarKedatangan(1e9).find(function (x) { return String(x.id) === String(bK.id); }).ringkas) && (function () { var d = drafDariKedatangan(bK.id); d.baris[0].hargaPerKg = '13100'; d.alasan = 'salah ketik harga'; var X = susunSimpanMasuk(d, W, true); if (X.tolak) return false; var m = X.dokumen[0].data.merkList; return m.length === 2 && m[0].subtotalHarga === 6550000 && m[1].bentuk === 'bal' && m[1].subtotalHarga === 1400000 && m[1].jumlahBal === 20 && X.dokumen.length === 1; })()
  && (function () { var d = drafDariKedatangan(bK.id); d.bongkar = '90000'; d.alasan = 'salah bongkar'; return /kemasan jadi \(beli jadi\)/.test(susunSimpanMasuk(d, W, true).tolak || ''); })(), J(daftarKedatangan(1e9).find(function (x) { return String(x.id) === String(bK.id); })));
ok('kemasan jadi: hapus kedatangan mencabut pasangan beli-jadinya; sesudah 5 kemasan keluar (buku tinggal 15) hapus DITOLAK — buku Kemasan tidak boleh minus', (function () { var X = susunHapusKedatangan(bK.id, 'salah catat', W); return !X.tolak && X.hapus.length === 2 && X.hapus.some(function (h) { return h.koleksi === 'produksiKemasan' && String(h.id) === String(pK[0].data.id); }); })()
  && (function () { terapkanKeCache([{ koleksi: 'penyesuaianKemasan', data: { id: 'pkT4', tanggal: '2026-09-20', jam: '10:05', namaProduk: 'Angsa Mini', ukuranKemasan: 5, unitSistem: 20, unitFisik: 15, selisihUnit: -5, alasan: 'uji', nilaiRp: -351250 } }]); var X = susunHapusKedatangan(bK.id, 'salah catat', W); return kmSisa('Angsa Mini', 5) === 15 && /buku Kemasan minus/.test(X.tolak || '') && !X.hapus; })());

// ---- (C) DIPOTONG DI PEMBELIAN BERIKUTNYA. Patokan kas 18 Sep: laci Rp5.000.000.
// X1 = PEMASOK C tunai 19 Sep (belum termuat patokan): Perahu 4 × 50 @ 14.000 = 200 kg / Rp2.800.000. Retur 10 kg = Rp140.000, dipotong nanti:
//      kedatangan 190 kg / Rp2.660.000; uangnya BELUM kembali → kas di buku tidak boleh berubah: belanja mengecil 140.000, patokan laci 5.000.000 → 4.860.000
T4(5000000, 0);
var dX1 = drafMasukKosong(W); dX1.tanggal = '2026-09-19'; dX1.pemasok = 'PEMASOK C'; dX1.caraBayar = 'tunai'; dX1.baris = [brsB({ merk: 'Perahu', jumlahKarung: '4', beratKarung: 50, hargaPerKg: '14000' })];
var SX1 = susunSimpanMasuk(dX1, W, true); terapkanKeCache(SX1.dokumen); var idX1 = SX1.dokumen[0].data.id;
var KINI5 = new Date(__KINI); var NR0 = ingatNeraca(); var NP0 = neracaPada(null, KINI5);
var kC0 = kasPada(); var sP0 = stokKg('Perahu'); var HB = hitungReturPemasok(idX1, { merk: 'Perahu', kg: '10', alasan: 'berkutu', tempat: 'berikut' }); var SB = susunReturPemasok(idX1, { merk: 'Perahu', kg: '10', alasan: 'berkutu', tempat: 'berikut' }, W); var tB = titikDok(SB);
ok('dipotong nanti (tangan, hari belum ditutup): retur 10 kg = Rp140.000 menunggu; kedatangan 190 kg / Rp2.660.000; patokan laci 5.000.000 → 4.860.000 (jam pasang maju 1 milidetik); bukan uang kembali', !HB.tolak && HB.tempat === 'berikut' && HB.tunggu === 140000 && HB.uangKembali === 0 && HB.dalamTitik === false && !SB.tolak && SB.dokumen[0].data.merkList[0].totalKg === 190 && SB.dokumen[0].data.merkList[0].subtotalHarga === 2660000
  && tB.length === 1 && tB[0].data.laci === 4860000 && tB[0].data.tanggal === '2026-09-18' && tB[0].data.diubahPada === '2026-09-18T14:00:00.001Z' && (function () { var p = SB.dokumen[0].data.potongan; p = p[p.length - 1]; return p.tempat === 'berikut' && p.tunggu === 140000 && p.uangKembali === undefined && p.kePatokan === true && p.jenis === 'retur'; })() && /DIPOTONG DI PEMBELIAN BERIKUTNYA/.test(SB.patch.kabar), J([HB, SB.tolak, tB]));
terapkanKeCache(SB.dokumen);
ok('dipotong nanti: kas di buku TIDAK berubah (uangnya belum kembali), stok Perahu turun TEPAT 10 kg, dan potongannya terdaftar menunggu atas nama pemasok itu (huruf besar-kecil tidak dibedakan)', kasPada() - kC0 === 0 && Math.abs(sP0 - stokKg('Perahu') - 10) < 0.001 && ptMenunggu('pemasok c').length === 1 && ptMenunggu('pemasok c')[0].rp === 140000 && ptMenunggu('PEMASOK A').length === 0, J([kasPada() - kC0, sP0 - stokKg('Perahu'), ptMenunggu()]));
// X0 = PEMASOK C tunai 17 Sep (SUDAH termuat patokan 18 Sep): Perahu 2 × 50 @ 14.000 = Rp1.400.000. Retur 5 kg = Rp70.000 dipotong nanti → patokan TIDAK disentuh, kas tetap
var dX0 = JSON.parse(J(dX1)); dX0.tanggal = '2026-09-17'; dX0.baris[0].jumlahKarung = '2'; var SX0 = susunSimpanMasuk(dX0, W, true); terapkanKeCache(SX0.dokumen); var idX0 = SX0.dokumen[0].data.id;
var kC1 = kasPada(); var SB0 = susunReturPemasok(idX0, { merk: 'Perahu', kg: '5', alasan: 'berkutu', tempat: 'berikut' }, W);
ok('dipotong nanti (tangan, hari SUDAH ditutup): retur 5 kg = Rp70.000 menunggu; HANYA kedatangannya yang ditulis (patokan kas tidak disentuh)', !SB0.tolak && SB0.dokumen.length === 1 && SB0.hitung.dalamTitik === true && SB0.hitung.tunggu === 70000 && SB0.dokumen[0].data.potongan[0].kePatokan === false, J([SB0.tolak, SB0.dokumen && SB0.dokumen.length]));
terapkanKeCache(SB0.dokumen);
ok('dipotong nanti (hari sudah ditutup): kas di buku tidak berubah; yang menunggu atas PEMASOK C kini Rp210.000 (140.000 + 70.000), tertua dulu', kasPada() - kC1 === 0 && J(ptMenunggu('PEMASOK C').map(function (x) { return x.rp; }).sort()) === '[140000,70000]' && ptMenunggu('PEMASOK C').reduce(function (a, x) { return a + x.rp; }, 0) === 210000, J(ptMenunggu('PEMASOK C')));
// ---- TAHAP 5 (owner 26 Nov 2026: "buatkan pos piutang ke pemasok di neraca"). Yang menunggu sekarang: X1 (19 Sep) Rp140.000 + X0 (17 Sep) Rp70.000 = Rp210.000.
// Hitung tangan: retur 10 kg + 5 kg Perahu @ 14.000 → stok turun 210.000, uang belum kembali (kas tetap) → tanpa pos ini kekayaan turun 210.000; dengan pos ini TETAP.
var NR1 = ingatNeraca(); var NM1 = hitungNeraca(); var NP1 = neracaPada(null, KINI5); var brP = NP1.harta.filter(function (x) { return /^Piutang ke pemasok/.test(x.nama); });
ok('Tahap 5 (tangan): pos "Piutang ke pemasok" Rp210.000 (2 potongan) — kekayaan = mesin + 210.000, dan TIDAK turun karena retur: sebelum retur X + stok kedatangan 17 Sep Rp1.400.000 (bertanggal sebelum patokan kas — kas tidak ikut) − stok retur 210.000 + piutang 210.000 = X + 1.400.000', NR0.piutangPemasok === undefined && NR1.piutangPemasok === 210000 && NR1.nPiutangPemasok === 2 && NR1.total === NM1.total + 210000 && NR1.total === NR0.total + 1400000 && NM1.total === NR0.total + 1400000 - 210000, J([NR0.total, NM1.total, NR1.total, NR1.piutangPemasok]));
ok('Tahap 5: Laporan › Neraca — satu baris harta Rp210.000; harta = kas + stok + piutang + kasbon + 210.000; neraca seimbang; harta = sebelum retur + Rp1.400.000 (stok kedatangan 17 Sep), tidak berkurang 210.000', brP.length === 1 && brP[0].n === 210000 && /2 potongan menunggu/.test(brP[0].nama) && NP1.aset === NM1.kas + NM1.stok + NM1.piutang + NM1.kasbon + 210000 && NP1.seimbang === true && NP1.total === NR1.total && NP1.aset === NP0.aset + 1400000 && NP0.harta.length === NP1.harta.length - 1, J([NP0.aset, NP1.aset, brP]));
ok('Tahap 5 (per tanggal, tangan): 16 Sep belum ada = Rp0 · 17 Sep = Rp70.000 (kedatangan 17 Sep) · 18 Sep = Rp70.000 · 19 Sep = Rp210.000; neraca 17 Sep membawa Rp70.000', piutangPemasokPada('2026-09-16').rp === 0 && piutangPemasokPada('2026-09-17').rp === 70000 && piutangPemasokPada('2026-09-18').rp === 70000 && piutangPemasokPada('2026-09-19').rp === 210000 && piutangPemasokPada().n === 2 && ingatNeraca('2026-09-17').piutangPemasok === 70000 && ingatNeraca('2026-09-16').piutangPemasok === undefined, J([piutangPemasokPada('2026-09-16'), piutangPemasokPada('2026-09-17'), piutangPemasokPada('2026-09-19')]));
ok('Tahap 5: kas akhir bulan dari hitungan tutup hari (kas Rp1.000.000) — kekayaan = 1.000.000 + stok + piutang + kasbon + 210.000 − utang; baris tutup buku & potret kunci bulan memuat pos yang sama; Menu menyebutnya', (function () { var X = neracaPada(null, KINI5, { kas: 1000000, kenapa: '', sumber: 'uji', tolak: '' }); return X.total === Math.round(1000000 + NM1.stok + NM1.piutang + NM1.kasbon + 210000 - NM1.utangOwner - NM1.utangPemasok) && X.aset === 1000000 + NM1.stok + NM1.piutang + NM1.kasbon + 210000; })()
  && (function () { var B = barisBuku('2026-09-20', '2026-09-20'); var r = B.harta.filter(function (x) { return x.id === 'piutangP'; }); return r.length === 1 && r[0].n === 210000; })() && kpPotret('2026-09').piutangPemasok === 210000 && kpPotret('2026-09').kekayaan === Math.round(ingatNeraca('2026-09-30').total), J([barisBuku('2026-09-20', '2026-09-20').harta.map(function (x) { return [x.id, x.n]; }), kpPotret('2026-09')]));
ok('tutup buku: potongan yang masih menunggu DISEBUT di daftar periksa (kedatangannya akan diarsipkan)', minusBuku('2026-12-31').daftar.filter(function (x) { return x.jenis === 'pemasok' && /masih menunggu pembelian berikutnya/.test(x.teks); }).length === 2, J(minusBuku('2026-12-31').daftar));
// N1 = kedatangan BARU PEMASOK C tunai 20 Sep: Perahu 10 × 50 @ 14.000 = Rp7.000.000, memakai potongan 210.000 → yang dibayar Rp6.790.000
var dN1 = drafMasukKosong(W); dN1.pemasok = 'PEMASOK C'; dN1.caraBayar = 'tunai'; dN1.pakaiPotong = '1'; dN1.baris = [brsB({ merk: 'Perahu', jumlahKarung: '10', beratKarung: 50, hargaPerKg: '14000' })];
// patokan bentuk tutup hari (tanpa dipasangPada) — supaya terlihat bahwa jam pasangnya DITULIS oleh penulis pakai potongan, bukan terbawa dari koreksi sebelumnya
(function () { var x = JSON.parse(J(ambilTitikKas())); x.diubahPada = wtPasangDari(x); delete x.dipasangPada; terapkanKeCache([{ koleksi: 'pengaturan', data: x }]); })();
var hN1 = hitungMasuk(dN1); var kC2 = kasPada(); var L2b = ambilTitikKas().laci; var tP1 = ambilTitikKas(); var SN1 = susunSimpanMasuk(dN1, W, true); var tN = titikDok(SN1);
ok('paket A (UK-3): pakai potongan — patokan laci yang dinaikkan MEMBAWA jam pasang patokan sebelumnya (dipasangPada), diubahPada tetap maju', tN.length === 1 && !tP1.dipasangPada && tN[0].data.dipasangPada === tP1.diubahPada && tN[0].data.diubahPada > String(tP1.diubahPada), J([tP1, tN[0] && tN[0].data]));
ok('pakai potongan (tangan, tunai): ditawarkan Rp210.000; kedatangan tetap Rp7.000.000 (stok & modal penuh) berjejak potonganPakai 210.000 dari dua kedatangan; patokan laci + 210.000; tanpa dokumen bayar bon', hN1.potongTunggu === 210000 && hN1.pakaiPotong === true && hN1.tunggu.length === 2 && !SN1.tolak && SN1.dokumen[0].data.merkList[0].subtotalHarga === 7000000 && SN1.dokumen[0].data.potonganPakai.rp === 210000 && SN1.dokumen[0].data.potonganPakai.dari.length === 2
  && tN.length === 1 && tN[0].data.laci === L2b + 210000 && !SN1.dokumen.some(function (x) { return x.koleksi === 'utangPemasokMutasi'; }) && /yang dibayar dari laci untuk barangnya Rp\s?6\.790\.000/.test(SN1.patch.kabar), J([hN1.tunggu, SN1.tolak, tN, SN1.patch && SN1.patch.kabar]));
ok('pakai potongan: tanpa centang = dibayar penuh, tidak ada jejak & patokan tidak disentuh; potongan > nilai barang DITOLAK; kedatangan bertanggal hari yang sudah ditutup DITOLAK', (function () { var d = JSON.parse(J(dN1)); d.pakaiPotong = ''; var X = susunSimpanMasuk(d, W, true); return !X.tolak && X.dokumen.length === 1 && X.dokumen[0].data.potonganPakai === undefined && X.hitung.potongTunggu === 210000 && X.hitung.pakaiPotong === false; })()
  && (function () { var d = JSON.parse(J(dN1)); d.baris[0].jumlahKarung = '1'; d.baris[0].beratKarung = 10; var X = susunSimpanMasuk(d, W, true); return /lebih besar dari nilai barang/.test(X.tolak || '') && !X.dokumen; })() && (function () { var d = JSON.parse(J(dN1)); d.tanggal = '2026-09-18'; var X = susunSimpanMasuk(d, W, true); return /sudah ditutup/.test(X.tolak || '') && !X.dokumen; })());
terapkanKeCache(SN1.dokumen); var idN1 = SN1.dokumen[0].data.id;
ok('pakai potongan: laci di buku keluar TEPAT Rp6.790.000 (7.000.000 − 210.000); tidak ada lagi yang menunggu; catatan kedatangan lamanya menyebut sudah dipotong; daftar periksa tutup buku bersih', kasPada() - kC2 === -6790000 && ptMenunggu('PEMASOK C').length === 0 && (function () { var p = cpKedatangan(idX1).potongan; p = p[p.length - 1]; return p.tunggu === 140000 && p.dipakai && p.dipakai.cara === 'beli' && p.dipakai.tanggal === '2026-09-20'; })() && minusBuku('2026-12-31').daftar.filter(function (x) { return /masih menunggu/.test(x.teks); }).length === 0 && hitungMasuk(dN1).potongTunggu === 0, J([kasPada() - kC2, ptMenunggu(), cpKedatangan(idX1).potongan]));
ok('pakai potongan: kedatangan pemakainya tidak bisa dihapus / diganti cara bayarnya, koreksi harga tetap membawa jejaknya; kedatangan yang potongannya dipindah ke pembelian berikutnya tidak bisa dihapus', /dibayar dengan potongan pemasok/.test(susunHapusKedatangan(idN1, 'salah catat', W).tolak || '') && (function () { var d = drafDariKedatangan(idN1); d.caraBayar = 'utang'; d.alasan = 'ganti cara'; return /cara bayarnya tidak bisa diganti/.test(susunSimpanMasuk(d, W, true).tolak || ''); })()
  && (function () { var d = drafDariKedatangan(idN1); d.baris[0].hargaPerKg = '14100'; d.alasan = 'salah ketik'; var X = susunSimpanMasuk(d, W, true); return !X.tolak && X.dokumen.length === 1 && X.dokumen[0].data.potonganPakai.rp === 210000; })() && /pembelian berikutnya/.test(susunHapusKedatangan(idX1, 'salah catat', W).tolak || ''));
// BON: PEMASOK D — X2 tunai 19 Sep Perahu 2 × 50 @ 14.000; retur 4 kg = Rp56.000 dipotong nanti. N2 = BON 20 Sep Perahu 6 × 50 @ 14.000 = Rp4.200.000 memakai potongan → bon tinggal Rp4.144.000, laci tetap
var dX2 = JSON.parse(J(dX1)); dX2.pemasok = 'PEMASOK D'; dX2.baris[0].jumlahKarung = '2'; var SX2 = susunSimpanMasuk(dX2, W, true); terapkanKeCache(SX2.dokumen); terapkanKeCache(susunReturPemasok(SX2.dokumen[0].data.id, { merk: 'Perahu', kg: '4', alasan: 'berkutu', tempat: 'berikut' }, W).dokumen);
var dN2 = drafMasukKosong(W); dN2.pemasok = 'PEMASOK D'; dN2.caraBayar = 'utang'; dN2.pakaiPotong = '1'; dN2.baris = [brsB({ merk: 'Perahu', jumlahKarung: '6', beratKarung: 50, hargaPerKg: '14000' })];
var kC3 = kasPada(); var SN2 = susunSimpanMasuk(dN2, W, true); var byN2 = SN2.dokumen ? SN2.dokumen.filter(function (x) { return x.koleksi === 'utangPemasokMutasi'; }) : [];
ok('pakai potongan (tangan, BON): bon Rp4.200.000 + satu "bayar bon" Rp56.000 dari laci yang menunjuk bon itu + patokan laci + 56.000', !SN2.tolak && SN2.dokumen[0].data.caraBayar === 'utang' && SN2.dokumen[0].data.potonganPakai.rp === 56000 && byN2.length === 1 && byN2[0].data.tipe === 'bayar' && byN2[0].data.nominal === 56000 && String(byN2[0].data.bonId) === String(SN2.dokumen[0].data.id) && byN2[0].data.pemasok === 'PEMASOK D' && byN2[0].data.dari === 'laci' && byN2[0].data.tanggal === '2026-09-20' && titikDok(SN2).length === 1 && /bonnya tinggal Rp\s?4\.144\.000/.test(SN2.patch.kabar), J([SN2.tolak, byN2, SN2.patch && SN2.patch.kabar]));
terapkanKeCache(SN2.dokumen);
ok('pakai potongan (BON): bon PEMASOK D di buku TEPAT Rp4.144.000 (4.200.000 − 56.000) dan kas di buku tidak berubah (tidak ada uang yang bergerak)', (function () { var px = hitungUtangPemasok().find(function (p) { return p.pemasok === 'PEMASOK D'; }); return px && Math.round(px.totalUtang) === 4144000; })() && kasPada() - kC3 === 0 && ptMenunggu('PEMASOK D').length === 0, J([hitungUtangPemasok().filter(function (p) { return p.pemasok === 'PEMASOK D'; }), kasPada() - kC3]));
// uangnya ternyata DITERIMA: X1 retur lagi 2 kg = Rp28.000 dipotong nanti, lalu pemasok membayarnya ke rekening → kas buku + 28.000, seluruhnya di rekening
var kC4 = kasPada(); var Rk4 = saldoKantong().rekening; var SB2 = susunReturPemasok(idX1, { merk: 'Perahu', kg: '2', alasan: 'berkutu', tempat: 'berikut' }, W); terapkanKeCache(SB2.dokumen); var mt = ptMenunggu('PEMASOK C'); var ST = mt.length ? susunTerimaPotongan(mt[0].id, mt[0].i, 'rekening', W) : { tolak: 'tidak ada yang menunggu' };
ok('uang potongan ternyata diterima (tangan): Rp28.000 yang menunggu → patokan rekening + 28.000; jejak "diterima di rekening" pada potongannya', kasPada() - kC4 === 0 && mt.length === 1 && mt[0].rp === 28000 && !ST.tolak && ST.dokumen.length === 2 && titikDok(ST)[0].data.rekening === (ambilTitikKas().rekening || 0) + 28000 && titikDok(ST)[0].data.laci === ambilTitikKas().laci && ST.dokumen[0].data.potongan[mt[0].i].dipakai.cara === 'rekening', J([kasPada() - kC4, mt, ST.tolak]));
if (ST.dokumen) terapkanKeCache(ST.dokumen);
ok('uang potongan diterima: kas di buku naik TEPAT Rp28.000, seluruhnya di rekening; tidak menunggu lagi dan tidak bisa dicatat dua kali', kasPada() - kC4 === 28000 && saldoKantong().rekening - Rk4 === 28000 && ptMenunggu('PEMASOK C').length === 0 && /sudah tidak menunggu/.test(susunTerimaPotongan(mt[0].id, mt[0].i, 'laci', W).tolak || ''), J([kasPada() - kC4, saldoKantong().rekening - Rk4, ptMenunggu()]));
ok('dipotong nanti TANPA patokan kas: DITOLAK dengan kalimat (tanpa dokumen); klaim ber-tempat "berikut" dikenali; tempat tak dikenal tetap dianggap laci', (function () { var simpan = cacheMentah('pengaturan').slice(); pasok('pengaturan', simpan.filter(function (d) { return String(d.id) !== 'titikKas'; })); try { localStorage.removeItem('miqbal_titik_kas_v1'); } catch (e) {} var X = susunReturPemasok(idX1, { merk: 'Perahu', kg: '1', alasan: 'berkutu', tempat: 'berikut' }, W); pasok('pengaturan', simpan); return /belum disetel/.test(X.tolak || '') && !X.dokumen; })()
  && hitungPotong(idX1, [{ merk: 'Perahu', kg: 1 }], 'klaim', 'berikut').tempat === 'berikut' && hitungPotong(idX1, [{ merk: 'Perahu', kg: 1 }], 'klaim', 'entah').tempat === 'laci' && PT_TEMPAT.length === 3);

ok('Tahap 5 (akhir skenario C): tidak ada lagi yang menunggu → pos hilang, objek neraca = objek mesin persis (tanpa kolom baru), baris tutup buku tanpa pos; neraca tanggal LAMPAU tetap membawanya — 19 Sep = 140.000 + 70.000 + 56.000 + 28.000 (lahir pada tanggal kedatangannya), 20 Sep sesudah semuanya dipakai / diterima = Rp0', ptMenunggu().length === 0 && J(ingatNeraca()) === J(hitungNeraca()) && barisBuku('2026-09-20', '2026-09-20').harta.every(function (x) { return x.id !== 'piutangP'; }) && neracaPada(null, KINI5).harta.every(function (x) { return !/^Piutang ke pemasok/.test(x.nama); }) && piutangPemasokPada('2026-09-20').rp === 0 && piutangPemasokPada().rp === 0, J([ptMenunggu(), piutangPemasokPada('2026-09-19'), piutangPemasokPada('2026-09-20')]));
ok('Tahap 5 (tangan, tanggal lampau): per 19 Sep yang belum dipakai / diterima = 140.000 + 70.000 + 56.000 + 28.000 = Rp294.000 (4 potongan); per 18 Sep hanya Rp70.000', piutangPemasokPada('2026-09-19').rp === 294000 && piutangPemasokPada('2026-09-19').n === 4 && piutangPemasokPada('2026-09-18').rp === 70000 && ingatNeraca('2026-09-19').piutangPemasok === 294000, J(piutangPemasokPada('2026-09-19')));
// ---- (B) TIMBANG SAMPEL SAAT OPNAME (Cocokkan › Tumpukan gudang)
var CS1 = ccSampel({ karung: '40', karung25: '', kg: '', sampelKarung: '5', sampelKg: '247,5' }); var CS2 = ccSampel({ karung: '40', karung25: '4', kg: '12,5', sampelKarung: '5', sampelKg: '247,5' }); var CS3 = ccSampel({ karung: '', karung25: '10', kg: '', sampelKarung: '2', sampelKg: '49' }); var CS0 = ccSampel({ karung: '40', karung25: '2', kg: '7,5', sampelKarung: '', sampelKg: '' });
ok('sampel opname (tangan): 40 karung 50 kg, sampel 5 karung = 247,5 kg → rata-rata 49,5 kg (−1 %) → 40 × 49,5 = 1.980 kg (tanpa sampel 2.000, beda −20 kg)', CS1.ada && !CS1.masalah && CS1.rata === 49.5 && CS1.persen === -1 && CS1.kg === 1980 && CS1.kgNota === 2000 && CS1.selisihKg === -20 && CS1.isiKarung === 50 && CS1.karung === 5 && CS1.kgSampel === 247.5, J(CS1));
ok('sampel opname (tangan): karung 25 kg ikut dikalikan rata-rata (40 × 50 + 4 × 25 = 2.100 × 0,99 = 2.079) tapi kg lepas TIDAK (12,5 tetap) → 2.091,5 kg; hanya karung 25 kg: 10 karung, sampel 2 = 49 kg → 245 kg', CS2.kg === 2091.5 && CS2.kgNota === 2112.5 && CS3.isiKarung === 25 && CS3.rata === 24.5 && CS3.kg === 245, J([CS2, CS3]));
ok('sampel opname: kosong = karung dianggap penuh (40 × 50 + 2 × 25 + 7,5 = 2.057,5 kg, bukan sampel); DITOLAK dengan kalimat — hanya satu isian, sampel lebih banyak dari karung yang dihitung, rata-rata tak masuk akal, karung pecahan, belum ada karung', CS0.ada === false && CS0.kg === 2057.5 && /dua-duanya/.test(ccSampel({ karung: '40', sampelKarung: '5', sampelKg: '' }).masalah) && /cuma 3/.test(ccSampel({ karung: '3', sampelKarung: '5', sampelKg: '247,5' }).masalah) && /tidak masuk akal/.test(ccSampel({ karung: '40', sampelKarung: '5', sampelKg: '49,5' }).masalah)
  && /bilangan bulat/.test(ccSampel({ karung: '40', sampelKarung: '2,5', sampelKg: '120' }).masalah) && /isi dulu jumlah karung/.test(ccSampel({ karung: '', karung25: '', sampelKarung: '2', sampelKg: '99' }).masalah) && ccSampel({ karung: '3', sampelKarung: '5', sampelKg: '247,5' }).kg === 150, J([CS0, ccSampel({ karung: '40', sampelKarung: '5', sampelKg: '49,5' })]));
var bA = barangCocok('tumpukan').find(function (b) { return b.nama === 'Angsa'; }); var kA = 'tumpukan|Angsa'; var Hs = {}; Hs[kA] = String(Math.round((bA.sistem - 20) * 100) / 100); var As = {}; As[kA] = 'timbang sampel'; var Ss = {}; Ss[kA] = { karung: CS1.karung, kgSampel: CS1.kgSampel, isiKarung: CS1.isiKarung, rata: CS1.rata };
var YA = { sebagian: true, ganda: true, aneh: true, susutPositif: true }; var SCs = susunSimpanCocok('tumpukan', Hs, As, W, YA, Ss); var SC0 = susunSimpanCocok('tumpukan', Hs, As, W, YA);
ok('sampel opname: hitungan yang dipakai dibukukan seperti biasa (selisih −20 kg) dan dokumennya membawa jejak sampel (5 karung, 247,5 kg, rata-rata 49,5); tanpa sampel = dokumen berbentuk lama (tanpa kolom sampel)', !SCs.tolak && SCs.dokumen.length === 1 && SCs.dokumen[0].koleksi === 'penyesuaianStok' && SCs.dokumen[0].data.selisihKg === -20 && J(SCs.dokumen[0].data.sampel) === J({ karung: 5, kg: 247.5, isiKarung: 50, rata: 49.5 }) && !SC0.tolak && SC0.dokumen[0].data.sampel === undefined && SC0.dokumen[0].data.selisihKg === -20 && SC0.dokumen[0].data.nilaiRp === SCs.dokumen[0].data.nilaiRp, J([SCs.tolak, SCs.dokumen, bA.sistem]));
terapkanKeCache(SCs.dokumen);
ok('sampel opname: riwayat hitungan menyebut sampelnya', riwayatCocok(3).some(function (g) { return g.baris.some(function (x) { return /Angsa \(tumpukan · sampel 5 karung rata-rata 49,5 kg\)/.test(x.nama); }); }), J(riwayatCocok(2)));
// ==================== Tahap 6 (owner 25 Nov 2026): STOK IKUT TIMBANG ====================
// Keputusan owner: kg buku tiap baris = hasil timbang (seluruh baris / perkiraan sampel), kurang maupun LEBIH dari nota; uang ke pemasok tetap sesuai nota;
// wajib timbang di tiap baris karung; "50 kg hanya tampilan" — karung dijual memotong berat asli, kedatangan TERLAMA dulu; kedatangan lama dibetulkan owner.
// buku LAMA tanpa kedatangan ikut timbang (pembanding byte-sama): satu kedatangan lama 6 karung "Lawas"
var LAWAS = [{ koleksi: 'batchMasuk', data: { id: 'bLw', tanggal: '2026-09-01', jam: '08:00', pemasok: 'PEMASOK T', caraBayar: 'utang', biayaBongkar: 0, merkList: [{ id: '1', merk: 'Lawas', satuan: 'karung', jumlahKarung: 6, beratKarung: 50, totalKg: 300, hargaPerKg: 9000, subtotalHarga: 2700000, timbangKg: 296 }] } }];
var sk6 = function (m) { var x = hitungStokKarungPerMerk()[m]; return x ? Math.round(x.sisaKg * 1000) / 1000 : 0; };
var d6 = drafMasukKosong(W); d6.pemasok = 'PEMASOK T'; d6.caraBayar = 'utang'; d6.baris = [
  Object.assign(barisMasukKosong(), { merk: 'Ikan', jumlahKarung: '20', beratKarung: 50, hargaPerKg: '10.000', varian: 'sama', sampelKarung: '2', sampelKg: '99' }),
  Object.assign(barisMasukKosong(), { merk: 'Rajawali', jumlahKarung: '10', beratKarung: 25, hargaPerKg: '12.000', varian: 'sama', timbangKg: '251' })];
var h6 = hitungMasuk(d6); var u6 = utangSemua();
ok('Tahap 6 (tangan): Ikan 20 × 50 kg, sampel 2 karung 99 kg → rata-rata 49,5 → dibukukan 990 kg, nilai TETAP 1.000 × 10.000 = Rp10.000.000; Rajawali 10 × 25 kg ditimbang LEBIH 251 kg → dibukukan 251 kg, nilai 250 × 12.000 = Rp3.000.000; modal Ikan 10 jt ÷ 990 kg',
  h6.sah[0].totalKg === 990 && h6.sah[0].kgNota === 1000 && h6.sah[0].subtotalHarga === 10000000 && h6.sah[0].kgTerima === 990 && Math.abs(h6.sah[0].hppPerKg - 10000000 / 990) < 1e-6 && h6.sah[1].totalKg === 251 && h6.sah[1].subtotalHarga === 3000000 && Math.abs(h6.sah[1].hppPerKg - 3000000 / 251) < 1e-6
  && h6.nilaiBeras === 13000000 && h6.ikutTimbang.kgNota === 1250 && h6.ikutTimbang.kgBuku === 1241 && h6.ikutTimbang.selisihKg === -9, J([h6.sah.map(function (b) { return [b.totalKg, b.subtotalHarga, b.hppPerKg]; }), h6.ikutTimbang]));
var tolak6 = function (ubah) { var d = JSON.parse(J(d6)); ubah(d); return _ssm(d, W, true).tolak || ''; };
ok('Tahap 6: timbang di luar 80–105 % nota DITOLAK dengan kalimat (salah ketik: "2.510" untuk 251; berat satu karung diketik sebagai berat seluruh sampel); di dalam batas boleh (Rajawali +0,4 %)',
  /di luar 80–105 %/.test(tolak6(function (d) { d.baris[1].timbangKg = '2.510'; })) && /di luar 80–105 %/.test(tolak6(function (d) { d.baris[0].sampelKg = '49,5'; })) && /BUKAN per karung|bukan per karung/.test(tolak6(function (d) { d.baris[0].sampelKg = '49,5'; })) && !tolak6(function () {}), tolak6(function (d) { d.baris[0].sampelKg = '49,5'; }));
var S6 = _ssm(d6, W, true); var r6 = S6.dokumen ? S6.dokumen[0].data.merkList : [];
ok('Tahap 6: dokumen baris = kgTerima (kg hasil timbang) + totalKg = kgTerima; subtotal dari nota; kabar "nota 1.250 kg → dibukukan 1.241 kg (hasil timbang, kurang 9 kg; uang tetap sesuai nota)"',
  !S6.tolak && r6[0].kgTerima === 990 && r6[0].totalKg === 990 && r6[0].subtotalHarga === 10000000 && r6[1].kgTerima === 251 && r6[1].totalKg === 251 && !('kgRetur' in r6[0]) && /nota 1250 kg → dibukukan 1241 kg \(hasil timbang, kurang 9 kg; uang tetap sesuai nota\)/.test(S6.patch.kabar), J([S6.tolak, r6, S6.patch && S6.patch.kabar]));
terapkanKeCache(S6.dokumen); var id6 = S6.dokumen[0].data.id;
ok('Tahap 6 (tangan): bon pemasok naik TEPAT Rp13.000.000 (nota), stok Ikan 990 kg & Rajawali 251 kg (timbang)', utangSemua() - u6 === 13000000 && sk6('Ikan') === 990 && sk6('Rajawali') === 251, J([utangSemua() - u6, sk6('Ikan'), sk6('Rajawali')]));
// berat asli & urutan karung (berat-asli-logika): satu kedatangan sampel 49,5 → karung "50 kg" = 49,5 kg; kedatangan kedua timbang pas (4 karung) di BELAKANGNYA
ok('Tahap 6 berat asli (tangan): 1 karung Ikan "50 kg" = 49,5 kg; 2½ karung = 123,75 kg; sisa 20 karung (bukan 19,5 = 990 ÷ 50); sesudah 49,5 kg dipegang sisa 19 karung',
  baAda('Ikan') && baKgKarung('Ikan', 50, 1, 0) === 49.5 && baKgKarung('Ikan', 50, 2.5, 0) === 123.75 && baMaksKarung('Ikan', 50, 0) === 20 && baMaksKarung('Ikan', 50, 49.5) === 19 && baKarungTumpukan('Ikan', 990, 50) === 20, J([baKgKarung('Ikan', 50, 1, 0), baMaksKarung('Ikan', 50, 0)]));
var d6b = drafMasukKosong(W); d6b.tanggal = '2026-09-21'; d6b.pemasok = 'PEMASOK T'; d6b.caraBayar = 'utang'; d6b.baris = [Object.assign(barisMasukKosong(), { merk: 'Ikan', jumlahKarung: '4', beratKarung: 50, hargaPerKg: '10.000', varian: 'sama', timbangKg: '200' })];
terapkanKeCache(_ssm(d6b, W, true).dokumen);
ok('Tahap 6 KARUNG TERLAMA DULU (tangan): buku Ikan 990 + 200 = 1.190 kg; 21 karung berikutnya = 20 × 49,5 + 1 × 50 = 1.040 kg; sisa 24 karung; tumpukan 4 karung terbaru = 200 kg, 5 karung terbaru = 200 + 49,5 = 249,5 kg; buku LAMA tanpa kedatangan ikut timbang (Lawas, walau timbangKg 296 tercatat) = karung × 50 persis, juga di Cocokkan',
  sk6('Ikan') === 1190 && baKgKarung('Ikan', 50, 21, 0) === 1040 && baMaksKarung('Ikan', 50, 0) === 24 && baKgTumpukan('Ikan', 200) === 200 && baKgTumpukan('Ikan', 250) === 249.5 && baKarungTumpukan('Ikan', 1190, 50) === 24
  && denganCacheSementara(LAWAS, function () { return !baAda('Lawas') && baKgKarung('Lawas', 50, 3, 0) === 150 && baMaksKarung('Lawas', 50, 0) === null && baKarungTumpukan('Lawas', 149.9, 50) === 2 && ccSampel({ karung: '5' }, 'Lawas').kg === 250 && !ccSampel({ karung: '5' }, 'Lawas').asli; }), J([sk6('Ikan'), baKgKarung('Ikan', 50, 21, 0), baMaksKarung('Ikan', 50, 0), baKgTumpukan('Ikan', 250)]));
var CS6 = ccSampel({ karung: '5', karung25: '', kg: '', sampelKarung: '', sampelKg: '' }, 'Ikan');
ok('Tahap 6 Cocokkan tumpukan: 5 karung "50 kg" Ikan dihitung = berat asli 249,5 kg (karung terbaru), bukan 250; sampel tetap mengalahkan', CS6.kg === 249.5 && CS6.kgNota === 250 && CS6.asli === true && ccSampel({ karung: '5', sampelKarung: '1', sampelKg: '49' }, 'Ikan').kg === 245, J(CS6));
// klaim belakangan & retur pada baris ikut timbang
var HP6 = hitungPotong(id6, [{ merk: 'Rajawali', kg: 5 }], 'klaim'); var HR6 = hitungPotong(id6, [{ merk: 'Rajawali', kg: 25 }], 'retur');
ok('Tahap 6 klaim / retur (tangan): klaim 5 kg Rajawali = bon −5 × 12.000 = Rp60.000, stok TIDAK turun; retur 25 kg = bon −Rp300.000 DAN stok −25 kg (251 → 226)', HP6.rp === 60000 && HP6.stokKg === 0 && HP6.baris[0].kgBaru === 251 && HR6.rp === 300000 && HR6.stokKg === 25 && HR6.baris[0].kgBaru === 226, J([HP6, HR6]));
var u6r = utangSemua(); var SR6 = susunReturPemasok(id6, { merk: 'Rajawali', kg: '25', alasan: 'karung basah' }, W); var rr6 = SR6.dokumen ? SR6.dokumen[0].data.merkList[1] : {};
ok('Tahap 6 retur tersimpan: Rajawali kgRetur 25, kgPotong 25, kgTerima tetap 251, kg buku 226, nilai 225 × 12.000 = Rp2.700.000', !SR6.tolak && rr6.kgRetur === 25 && rr6.kgPotong === 25 && rr6.kgTerima === 251 && rr6.totalKg === 226 && rr6.subtotalHarga === 2700000 && /Stok ikut turun 25 kg/.test(SR6.patch.kabar), J([SR6.tolak, rr6]));
terapkanKeCache(SR6.dokumen);
ok('Tahap 6 retur (tangan): bon turun TEPAT Rp300.000, stok Rajawali 251 → 226; draf koreksi membawa kgRetur & tetap ikut timbang (hitung ulang 226 kg)', u6r - utangSemua() === 300000 && sk6('Rajawali') === 226 && drafDariKedatangan(id6).baris[1].kgRetur === '25' && hitungMasuk(drafDariKedatangan(id6)).sah[1].totalKg === 226, J([u6r - utangSemua(), sk6('Rajawali')]));
var SK6 = susunPotong(id6, [{ merk: 'Ikan', kg: 10 }], 'klaim', 'disetujui', W); var rk6 = SK6.dokumen ? SK6.dokumen[0].data.merkList[0] : {};
ok('Tahap 6 klaim tersimpan: Ikan kgPotong 10, kg buku TETAP 990, nilai 990 × 10.000 = Rp9.900.000; kabar "Stok tidak berubah"', !SK6.tolak && rk6.kgPotong === 10 && rk6.totalKg === 990 && rk6.kgTerima === 990 && rk6.subtotalHarga === 9900000 && /Stok tidak berubah/.test(SK6.patch.kabar), J([SK6.tolak, rk6]));
// kedatangan LAMA (sebelum Tahap 6): klaim belakangan tetap rumus Tahap 2 — kg buku & bon turun bersama; nota pembanding tetap 300 kg
var LW = denganCacheSementara(LAWAS, function () { var H = hitungPotong('bLw', [{ merk: 'Lawas', kg: 10 }], 'klaim'); var S = susunPotong('bLw', [{ merk: 'Lawas', kg: 10 }], 'klaim', 'disetujui', W); var st0 = sk6('Lawas');
  var st1 = denganCacheSementara(S.dokumen, function () { return [sk6('Lawas'), tmKedatangan(ambilSemuaBatch().find(function (b) { return b.id === 'bLw'; })).baris[0].kgNota]; }); return { H: H, st0: st0, st1: st1, m: S.dokumen ? S.dokumen[0].data.merkList[0] : null }; });
ok('Tahap 6 — kedatangan LAMA tetap rumus lama: klaim 10 kg Lawas = kg buku 300 → 290 DAN bon −Rp90.000; stok turun 10; pembanding nota tetap 300 kg; tanpa kgTerima', LW.H.stokKg === 10 && LW.H.baris[0].kgBaru === 290 && LW.H.rp === 90000 && LW.m && LW.m.totalKg === 290 && !('kgTerima' in LW.m) && LW.st1[0] === LW.st0 - 10 && LW.st1[1] === 300, J(LW));
// PEMBETULAN kedatangan lama (tersimpan sebelum Tahap 6, bukunya ikut nota) — dokumen tangan
var LAMA6 = { id: 'bL6', tanggal: '2026-09-18', jam: '08:00', pemasok: 'PEMASOK T', caraBayar: 'tunai', biayaBongkar: 50000, merkList: [
  { id: '1', merk: 'Bango', satuan: 'karung', jumlahKarung: 10, beratKarung: 50, totalKg: 500, hargaPerKg: 11000, subtotalHarga: 5500000, sampelKarung: 2, sampelKg: 99.2 },
  { id: '2', merk: 'Bango', satuan: 'karung', jumlahKarung: 4, beratKarung: 25, totalKg: 100, hargaPerKg: 11000, subtotalHarga: 1100000, timbangKg: 100 }] };
terapkanKeCache([{ koleksi: 'batchMasuk', data: LAMA6 }]); var kas6 = kasPada(); var bg0 = sk6('Bango');
var HB6 = hitungBetulTimbang('bL6');
ok('Tahap 6 pembetulan — pratinjau (tangan): Bango 10 × 50 sampel rata-rata 49,6 → 500 → 496 kg; baris 25 kg timbang pas 100 → 100; buku −4 kg, uang Rp6.600.000 tetap; masuk daftar calon owner',
  !HB6.tolak && HB6.kgLama === 600 && HB6.kgBaru === 596 && HB6.selisih === -4 && HB6.nilai === 6600000 && HB6.baris[0].kgBaru === 496 && HB6.baris[1].selisih === 0 && HB6.baris[0].bukuSesudah === Math.round((bg0 - 4) * 100) / 100 && calonBetulTimbang(9).some(function (x) { return x.id === 'bL6'; }), J(HB6));
var SB6a = susunBetulTimbang('bL6', '', W, false), SB6 = susunBetulTimbang('bL6', 'cek kotak pasir', W, true); var db6 = SB6.dokumen ? SB6.dokumen[0].data : { merkList: [] };
ok('Tahap 6 pembetulan: DUA ketukan; tersimpan lewat koreksi kedatangan — kgTerima 496 / 100, nilai baris & bongkar & cara bayar tetap, alasan & jejak betulTimbang tercatat', !!SB6a.perluYakin && !SB6a.dokumen && !SB6.tolak && SB6.dokumen.length === 1 && db6.merkList[0].kgTerima === 496 && db6.merkList[0].totalKg === 496 && db6.merkList[1].kgTerima === 100
  && db6.merkList[0].subtotalHarga === 5500000 && db6.merkList[1].subtotalHarga === 1100000 && db6.biayaBongkar === 50000 && db6.caraBayar === 'tunai' && /stok ikut hasil timbang/.test(db6.alasanKoreksi) && db6.betulTimbang.kgBaru === 596, J([SB6a.tolak, SB6.tolak, db6]));
terapkanKeCache(SB6.dokumen);
ok('Tahap 6 pembetulan (tangan): stok Bango TEPAT −4 kg, kas (belanja tunai) tidak berubah; tidak bisa dibetulkan dua kali; tidak lagi di daftar calon', Math.abs(sk6('Bango') - bg0 + 4) < 0.001 && kasPada() === kas6 && /sudah dibukukan dari hasil timbang/.test(hitungBetulTimbang('bL6').tolak || '') && !calonBetulTimbang(9).some(function (x) { return x.id === 'bL6'; }), J([sk6('Bango'), bg0, kasPada(), kas6]));
var LAMA6r = JSON.parse(J(LAMA6)); LAMA6r.id = 'bL6r'; LAMA6r.potongan = [{ jenis: 'retur', tanggal: '2026-09-19', kg: 10, rp: 110000, alasan: 'basah', baris: [{ merk: 'Bango', kg: 10, rp: 110000 }] }];
var LAMA6t = JSON.parse(J(LAMA6)); LAMA6t.id = 'bL6t'; LAMA6t.merkList.forEach(function (m) { delete m.sampelKarung; delete m.sampelKg; delete m.timbangKg; });
ok('Tahap 6 pembetulan DITOLAK: kedatangan lama ber-retur ke pemasok (kg retur lama tercampur klaim); kedatangan lama tanpa timbang tidak jadi calon (tetap sah, berat asli = nota)', denganCacheSementara([{ koleksi: 'batchMasuk', data: LAMA6r }, { koleksi: 'batchMasuk', data: LAMA6t }], function () {
  return /dikembalikan ke pemasok/.test(hitungBetulTimbang('bL6r').tolak || '') && !calonBetulTimbang(20).some(function (x) { return x.id === 'bL6t'; }) && /belum punya hasil timbang/.test(hitungBetulTimbang('bL6t').tolak || '') && baFaktorBaris(LAMA6t.merkList[0]) === 1; }), '');
print(J({ lulus: lulus, gagal: gagal }));
"""

ASAP = r"""
var J = JSON.stringify; __dom['jualKarungBerat'] = { value: '50' };
Object.keys(CADANGAN).forEach(function (n) { pasok(n, CADANGAN[n]); });
var nId = 900000; var W = { tanggal: TGL_CAD, jam: '23:50', kini: TGL_CAD + 'T16:50:00.000Z', idUnik: function () { nId += 1; return nId; } };
var bulan = TGL_CAD.slice(0, 7); var akhir = bulan + '-' + String(new Date(Number(bulan.slice(0, 4)), Number(bulan.slice(5, 7)), 0).getDate()).padStart(2, '0');
var uang = function () { var st = hitungStokKarungPerMerk(); var o = {}; Object.keys(st).sort().forEach(function (m) { o[m] = [Math.round(st[m].sisaKg * 1000) / 1000, Math.round(st[m].hppTerakhirPerKg * 1000) / 1000]; });
  return J({ stok: o, utang: hitungUtangPemasok().map(function (p) { return [p.pemasok, Math.round(p.totalUtang)]; }), laba: hitungLabaBersihRentang(bulan + '-01', akhir).labaBersih }); };
var cacat = [];
var R = rekapTimbangMutu();
R.pemasok.forEach(function (p) { if (p.ditimbang + p.sebagian + p.belumTimbang !== p.kedatangan) cacat.push('tidak menutup: ' + p.pemasok); if ((p.persenRata === null) !== (p.barisTimbang === 0)) cacat.push('persen vs ditimbang: ' + p.pemasok); });
if (R.total.kedatangan !== R.pemasok.reduce(function (a, p) { return a + p.kedatangan; }, 0)) cacat.push('total ≠ Σ pemasok');
// hitungan sendiri: kedatangan nyata = batch bukan stok awal / saldo pembuka / lahir buku yang punya baris karung ber-kg
var sendiri = 0, bal = 0; (CADANGAN.batchMasuk || []).forEach(function (b) { if (b.stokAwal || b.tutupBuku || b.lahirBuku) return; var k = (b.merkList || []).filter(function (m) { return m && m.bentuk !== 'bal' && m.merk && (Number(m.totalKg) || 0) > 0; });
  if (k.length) sendiri += 1; else if ((b.merkList || []).some(function (m) { return m && m.bentuk === 'bal'; })) bal += 1; });
if (sendiri !== R.total.kedatangan || bal !== R.lewatBal) cacat.push('jumlah kedatangan rekap ' + R.total.kedatangan + ' ≠ hitungan sendiri ' + sendiri);
var masalahLama = 0; ambilSemuaBatch().forEach(function (b) { tmKedatangan(b).baris.forEach(function (x) { if (x.masalah) masalahLama += 1; }); });
if (masalahLama) cacat.push(masalahLama + ' baris kedatangan tersimpan dibaca bermasalah');
// kolom yang dikenal cadangan + lima kolom baru
var kenal = {}; (CADANGAN.batchMasuk || []).forEach(function (b) { (b.merkList || []).forEach(function (m) { Object.keys(m).forEach(function (k) { kenal[k] = 1; }); }); }); TM_KOLOM.forEach(function (k) { kenal[k] = 1; }); kenal.kgTerima = 1; kenal.kgRetur = 1;   // Tahap 6: kg hasil timbang yang dibukukan
var ISI = { timbangKg: '3.488', kadarAir: '14,5', kutu: 'tidak', bau: 'normal', butirPatah: '22' };
// (1) koreksi kedatangan nyata terbaru yang bisa dikoreksi: isi timbang & mutu baris pertama — angka uang tidak bergeser
var calon = daftarKedatangan(1e9).filter(function (k) { return !k.fondasi; }); var koreksi = { dicoba: 0, ok: '', tolak: [] };
for (var i = 0; i < calon.length && !koreksi.ok; i++) { var d = drafDariKedatangan(calon[i].id); if (!d || !d.baris.length) continue; koreksi.dicoba += 1;
  var d0 = JSON.parse(J(d)); d0.alasan = 'asap'; var d1 = JSON.parse(J(d0)); Object.keys(ISI).forEach(function (k) { d1.baris[0][k] = ISI[k]; });
  var K0 = susunSimpanMasuk(d0, W, true), K1 = susunSimpanMasuk(d1, W, true);
  if (K0.tolak || K1.tolak) { koreksi.tolak.push(calon[i].tanggal + ': ' + String(K0.tolak || K1.tolak).slice(0, 80)); continue; }
  var sama = denganCacheSementara(K0.dokumen, uang) === denganCacheSementara(K1.dokumen, uang) && denganCacheSementara(K1.dokumen, uang) === uang();
  var asing = Object.keys(K1.dokumen[0].data.merkList[0]).filter(function (k) { return !kenal[k]; });
  koreksi.ok = calon[i].pemasok + ' ' + calon[i].tanggal; if (!sama) cacat.push('koreksi berisian menggeser stok/utang/laba'); if (asing.length) cacat.push('kolom asing: ' + asing.join(','));
  if (J(K1.dokumen[0].data.merkList[0].timbangKg) !== '3488') cacat.push('timbang koreksi tidak tertulis'); }
// (2) kedatangan BARU berisian di data toko
var dB = drafMasukKosong(W); dB.pemasok = calonPemasok()[0] || 'X'; dB.baris = [Object.assign({ merk: calonMerkMasuk()[0], jumlahKarung: '70', beratKarung: 50, hargaPerKg: '13.000', varian: 'sama' }, ISI)];
// Tahap 6: kedatangan baru WAJIB ditimbang — tanpa isian ditolak; pembanding = timbang PAS (3.500 kg). Timbang 3.488 → stok −12 kg, uang sama.
var dB0 = JSON.parse(J(dB)); TM_KOLOM.forEach(function (k) { dB0.baris[0][k] = ''; }); var dBp = JSON.parse(J(dB0)); dBp.baris[0].timbangKg = '3500';
var BX = susunSimpanMasuk(dB0, W, true); if (/belum ditimbang/.test(BX.tolak || '')) cacat.push('kedatangan baru TANPA timbang ditolak (owner 3 Des: timbang tidak wajib)');
var B1 = susunSimpanMasuk(dB, W, true), B0 = susunSimpanMasuk(dBp, W, true); var baru = { tolak: B1.tolak || B0.tolak || '' };
if (!baru.tolak) { var u1 = JSON.parse(denganCacheSementara(B1.dokumen, uang)), u0b = JSON.parse(denganCacheSementara(B0.dokumen, uang)); var mB = dB.baris[0].merk;
  if (J(u1.utang) !== J(u0b.utang) || u1.laba !== u0b.laba) cacat.push('kedatangan baru: selisih timbang menggeser UANG (bon / laba)');
  if (Math.abs(u1.stok[mB][0] - u0b.stok[mB][0] + 12) > 0.001) cacat.push('kedatangan baru: stok ' + mB + ' tidak turun 12 kg (' + (u1.stok[mB][0] - u0b.stok[mB][0]) + ')');
  var asingB = Object.keys(B1.dokumen[0].data.merkList[0]).filter(function (k) { return !kenal[k]; }); if (asingB.length) cacat.push('kolom asing kedatangan baru: ' + asingB.join(','));
  if (B1.dokumen[0].data.merkList[0].kgTerima !== 3488 || B1.dokumen[0].data.merkList[0].totalKg !== 3488 || B1.dokumen[0].data.merkList[0].subtotalHarga !== 45500000) cacat.push('kedatangan baru: kg buku / nilai salah ' + J(B1.dokumen[0].data.merkList[0]));
  var sel = tmBaris(B1.dokumen[0].data.merkList[0], 3500, 13000); if (sel.selisihKg !== -12) cacat.push('selisih kedatangan baru ' + sel.selisihKg); } else cacat.push('kedatangan baru ditolak: ' + baru.tolak);
// (3) Tahap 6 butir 5: kedatangan 25 Nov (tunai, 7 baris, timbang sampel) dibetulkan jadi kg timbang — pratinjau & dokumen; uang tetap, nota jual tidak disentuh
var betul = { ada: false };
var b25 = ambilSemuaBatch().filter(function (b) { return b.tanggal === '2026-11-25' && (b.merkList || []).some(function (m) { return Number(m.sampelKg) > 0; }); })[0];
if (!b25 && TGL_CAD >= '2026-11-25') cacat.push('kedatangan 25 Nov bersampel tidak ditemukan di cadangan');
if (b25) { var HB = hitungBetulTimbang(b25.id); betul = { ada: true, tolak: HB.tolak || '', kgLama: HB.kgLama, kgBaru: HB.kgBaru, selisih: HB.selisih, nilai: HB.nilai, n: HB.baris ? HB.baris.length : 0 };
  if (!HB.tolak) { var SB1 = susunBetulTimbang(b25.id, '', W, false); var SB = susunBetulTimbang(b25.id, '', W, true);
    if (!SB1.perluYakin) cacat.push('pembetulan 25 Nov tanpa ketukan kedua');
    if (SB.tolak) cacat.push('pembetulan 25 Nov ditolak: ' + SB.tolak); else {
      var jualSebelum = J(ambilPenjualan().map(function (p) { return [p.id, p.totalKg]; }));
      var uB = JSON.parse(denganCacheSementara(SB.dokumen, uang)), uA = JSON.parse(uang());
      if (J(uB.utang) !== J(uA.utang) || uB.laba !== uA.laba) cacat.push('pembetulan 25 Nov menggeser uang (bon / laba)');
      var tangan = { 'Perahu Layar': -3, 'Perahu Layar 25 kg': -3.2, 'Angsa': -3.6, 'Angsa 25 kg': -3.6, 'AJ · Royal': -0.8, 'DR · Signature': -1, 'Ketan Hitam PK': -0.2 };
      Object.keys(tangan).forEach(function (m) { var d = Math.round((uB.stok[m][0] - uA.stok[m][0]) * 1000) / 1000; if (Math.abs(d - tangan[m]) > 0.001) cacat.push('pembetulan 25 Nov: stok ' + m + ' bergeser ' + d + ' (tangan ' + tangan[m] + ')'); });
      var dok = SB.dokumen[0].data; var nl = dok.merkList.reduce(function (a, m) { return a + m.subtotalHarga; }, 0), nl0 = b25.merkList.reduce(function (a, m) { return a + m.subtotalHarga; }, 0);
      if (nl !== nl0 || dok.biayaBongkar !== b25.biayaBongkar || dok.caraBayar !== b25.caraBayar || dok.ongkosKirim !== b25.ongkosKirim) cacat.push('pembetulan 25 Nov: uang kedatangan berubah');
      if (!dok.merkList.every(function (m) { return m.kgTerima === m.totalKg; }) || J(dok.catatanPemasok) !== J(b25.catatanPemasok) || J(dok.klaim) !== J(b25.klaim) || dok.catatanBebas !== b25.catatanBebas) cacat.push('pembetulan 25 Nov: kolom kedatangan hilang / kgTerima salah');
      if (denganCacheSementara(SB.dokumen, function () { return J(ambilPenjualan().map(function (p) { return [p.id, p.totalKg]; })); }) !== jualSebelum) cacat.push('pembetulan 25 Nov mengubah nota jual');
      var lagi = denganCacheSementara(SB.dokumen, function () { return hitungBetulTimbang(b25.id).tolak || ''; }); if (!/sudah dibukukan dari hasil timbang/.test(lagi)) cacat.push('pembetulan 25 Nov bisa diulang');
      betul.kabar = SB.patch.kabar.slice(0, 200); } }
  // cadangan sesudah owner MENJALANKAN pembetulan ini di toko: kedatangan 25 Nov sudah berbentuk "sesudah dibetulkan" (ditolak diulang) — yang diperiksa kini
  // bentuk tersimpannya: 7 baris, kg buku = kg terima, Σ 2.984,6 kg, tanda betulTimbang 3.000 → 2.984,6 (angka tangan yang sama dengan pratinjau di bawah)
  var sudahBetul = !!HB.tolak && /sudah dibukukan dari hasil timbang/.test(HB.tolak);
  if (sudahBetul) { var kgS = Math.round(b25.merkList.reduce(function (a, m) { return a + (Number(m.totalKg) || 0); }, 0) * 1000) / 1000, BT = b25.betulTimbang || {};
    betul.sudah = true; betul.kgLama = BT.kgLama; betul.kgBaru = kgS; betul.selisih = Math.round((kgS - (Number(BT.kgLama) || 0)) * 1000) / 1000; betul.n = b25.merkList.length;
    if (kgS !== 2984.6 || b25.merkList.length !== 7 || !b25.merkList.every(function (m) { return m.kgTerima === m.totalKg; }) || BT.kgLama !== 3000 || BT.kgBaru !== 2984.6)
      cacat.push('pembetulan 25 Nov sudah dijalankan tetapi bentuk tersimpannya salah: ' + J([kgS, b25.merkList.length, BT.kgLama, BT.kgBaru]) + ' (tangan 2.984,6, 7 baris, kg buku = kg terima, 3.000 → 2.984,6)'); }
  else if (HB.tolak) cacat.push('pembetulan 25 Nov: ' + HB.tolak); else if (HB.kgLama !== 3000 || HB.kgBaru !== 2984.6 || HB.selisih !== -15.4 || HB.baris.length !== 7) cacat.push('pembetulan 25 Nov: angka pratinjau ' + J([HB.kgLama, HB.kgBaru, HB.selisih, HB.baris.length]) + ' (tangan 3.000 → 2.984,6, −15,4, 7 baris)'); }
print(J({ betul: betul, pemasok: R.pemasok.map(function (p) { return { p: p.pemasok, k: p.kedatangan, t: p.ditimbang, s: p.sebagian, b: p.belumTimbang, dicek: p.dicek, awas: p.kedatanganAwas }; }), total: R.total, lewatBal: R.lewatBal,
  atur: R.atur, koreksi: koreksi, cacat: cacat }));
"""


def jalan_asap(js):
    p = uji_wadah_bernama.cadangan_toko()
    if not p: return None, None
    cad, tgl = uji_wadah_bernama.cad_js(p)
    a, e = uji_wadah_bernama.jalan(UW.JAM_TETAP.replace('2026-09-20T10:00:00', tgl + 'T23:00:00') + js + '\nvar CADANGAN = ' + cad + ';\nvar TGL_CAD = ' + json.dumps(tgl) + ';\n' + ASAP)
    return (a if a is not None else {'jatuh': e[-500:]}), p


def utama(js):
    h, e = uji_wadah_bernama.jalan(UW.JAM_TETAP + js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + e]
    return h['lulus'], h['gagal']


# ---- pemeriksaan statis stok.js (layar DOM tidak ikut kotak pasir): lembar Barang masuk memuat isian, kalimat "catatan pemeriksaan saja", rekap & Atur
POT = [('Tahap 6: isian timbang baris ikut timbang selalu terbuka (tidak bisa dilipat)', "if (!c.ada && !isi.cekBuka && !b.ikutTimbang) return"),
       ('timbang tidak wajib (owner 3 Des): isian timbang berlabel "boleh belakangan"', "${b.ikutTimbang ? ' · boleh belakangan (atau sampel di bawah)' : ''}"),
       ('Tahap 6: baris menyebut kg yang dibukukan & uang tetap', 'dibukukan ${tmD(b.totalKg)} kg</b> (nota ${tmD(b.kgNota)} kg · uang tetap ${RP(b.subtotalHarga)})'),
       ('Tahap 6: kartu Jumlah owner menyebut nota → dibukukan', 'data-k="masuk-ikut">Stok ikut timbang: nota <b>${KG(T.kgNota)}</b> → dibukukan <b>${KG(T.kgBuku)}</b>'),
       ('Tahap 6: kartu pembetulan kedatangan lama di lembar owner', '${gambarBetulTimbang(s, koreksi ? d.id : null)}'),
       ('Tahap 6: pembetulan dua ketukan lewat C.susunBetulTimbang', "btTimbang: async ({ id }) => { if (st().btYakin !== String(id)) return set({ btYakin: String(id), kabar: '' }); if (await tulis(C.susunBetulTimbang(id, '', waktu(), true)))"),
       ('Tahap 6: kartu pembetulan memakai pratinjau logika (C.hitungBetulTimbang / calonBetulTimbang)', "const daftar = idKoreksi ? [C.hitungBetulTimbang(idKoreksi)].filter((x) => !x.tolak) : C.calonBetulTimbang(3);"),
       ('Tahap 6: Cocokkan tumpukan menyebut berat asli', 'berat asli <b>${KG(S0.kg)} kg</b>'),
       ('baris: isian berat timbang', 'data-kolom="timbangKg" data-i="${i}"'),
       ('baris: isian kadar air', 'data-kolom="kadarAir" data-i="${i}"'),
       ('baris: isian butir patah', 'data-kolom="butirPatah" data-i="${i}"'),
       ('baris: pil kutu & bau (dengan "tidak dicek")', "<div><div class=\"ket\">Kutu</div>${pil('kutu', C.TM_KUTU)}</div>"),
       ('baris: pil bau', "<div><div class=\"ket\">Bau</div>${pil('bau', C.TM_BAU)}</div>"),
       ('baris: isian timbang & mutu dipasang di tiap baris', "${b.kemasan ? '' : gambarCekMasuk(b, d.baris[i], i, a)}"),
       ('lembar menulis bahwa timbang = catatan pemeriksaan saja', 'Catatan pemeriksaan saja — kg di buku, stok, modal, HPP, dan bon tetap menurut nota.'),
       ('kartu Jumlah: timbang tidak mengubah kg/stok/modal/bon', 'catatan pemeriksaan saja: ${KG(hm.kg)} di atas, stok, modal, HPP &amp; bon tetap menurut nota.'),
       ('rekap per pemasok dipasang di lembar', '${gambarRekapTimbang()}'),
       ('rekap memakai fungsi logika (satu sumber)', 'const R = C.rekapTimbangMutu();'),
       ('SL-6 rekap: baris ikut timbang = stok & modal dari hasil timbang, nilai kurang dibayar tanpa barangnya; baris lain = perkiraan, tidak dibukukan',
        'Baris yang ikut timbang (berat terima dicatat): stok &amp; modal dibukukan dari hasil timbang, uang ke pemasok tetap menurut nota — nilai itu dibayar tanpa barangnya (modal per kg naik). Baris lain: perkiraan nilai, tidak dibukukan'),
       ('rekap: belum ditimbang digambar "—", bukan 0', "<span class=\"n\">${p.barisTimbang ? (p.kgKurang ? '−' + KG(p.kgKurang) : 'tidak kurang') : '—'}</span>"),
       ('Atur: isian ambang kadar air', 'data-ketik="cKetikAtur" data-kolom="kadarAirMaks"'),
       ('Atur: isian ambang butir patah', 'data-ketik="cKetikAtur" data-kolom="patahMaks"'),
       ('Atur: draf membawa ambang mutu', 'kadarAirMaks: t(a.kadarAirMaks), patahMaks: t(a.patahMaks)'),
       ('Atur: angka bawaan disebut perkiraan', '= angka bawaan (perkiraan) — bisa diubah di sini.'),
       ('sebagian dibayar (penyanggah 3 Des): kartu Jumlah menyebut bon + dibayar sekarang, bukan tunai penuh', "d.caraBayar === 'sebagian' ? 'jadi bon pemasok, sebagian dibayar sekarang (lihat di atas)' : 'tunai dari laci'"),
       ('sebagian dibayar: potong langsung menyebut bon pemasok, bukan laci keluar', "${d.caraBayar === 'utang' || d.caraBayar === 'sebagian' ? 'bon pemasok dicatat ' + RP(hm.nilaiBeras)"),
       ('sebagian dibayar: pakai potongan menyebut tidak bisa', "d.caraBayar === 'sebagian' ? '— tidak bisa dengan Sebagian dibayar, pilih Bon pemasok'"),
       ('sebagian dibayar: layar menyerahkan isi tempat uang SEKARANG (ugIsiSekarang, uang-kas-T2) ke simpan', "C.susunSimpanMasuk(d, waktu(), st().yakinM, ugIsiSekarang())"),
       ('sebagian dibayar: sisa bon menyebut jatuh tempo', "${(d.caraBayar === 'utang' || d.caraBayar === 'sebagian') && a.tempoHari ?"),
       ('Tahap 1: isian ongkos kirim di kepala lembar', 'data-ketik="mKetik" data-kolom="ongkir"'),
       ('Tahap 1: isian timbang sampel (jumlah karung)', 'data-kolom="sampelKarung" data-i="${i}"'),
       ('Tahap 1: isian berat sampel', 'data-kolom="sampelKg" data-i="${i}"'),
       ('Tahap 1: pil kelas mutu & isian rinci per baris', 'data-k="mc-rinci-${i}"'),
       ('Tahap 1: kartu catatan untuk pemasok tampil saat kedatangan dibuka', "${koreksi ? gambarCatatanPemasok(s, d.id) : ''}"),
       ('Tahap 1: simpan catatan lewat satu pintu logika', 'await tulis(denganUsulSelesai(C.susunCatatanPemasok(d.id, d, waktu()), d.usulId,'),
       ('Tahap 2: menyimpan klaim DISEBUT belum mengubah bon, stok, atau uang', 'Menyimpan klaim ini BELUM mengubah bon, stok, atau uang.'),
       ('Tahap 2: tombol BUKUKAN potong bon dua ketukan + pratinjau', "data-aksi=\"ptKlaim\" data-id=\"${id}\" data-k=\"pt-bukukan\""),
       ('Tahap 2: bukukan lewat satu pintu logika', 'await tulis(C.susunPotongKlaim(id, waktu(), st().ptTempat))'),
       ('Tahap 2: retur ke pemasok lewat satu pintu logika + pratinjau dulu', 'await tulis(denganUsulSelesai(C.susunReturPemasok(d.id, d, waktu()), d.usulId,'),
       ('Tahap 2: tombol tolak per baris + alasan', 'data-kolom="alasanTolak" data-i="${i}"'),
       ('Tahap 2: catatan bebas di lembar barang masuk', 'data-ketik="mKetik" data-kolom="catatanBebas"'),
       ('Tahap 2: catatan bebas di lembar catatan pemasok', 'data-ketik="cpKetik" data-kolom="bebas"'),
       ('Tahap 2: layar menyebut APA yang mengubah stok & bon', 'Catatan dan klaim tidak mengubah stok, modal, bon, atau uang — yang mengubah hanya "BUKUKAN" dan "kembalikan ke pemasok" di atas.'),
       ('Tahap 3: isian kg dipotong langsung per baris (owner & tablet)', 'data-ketik="mKetik" data-kolom="kgPotong" data-i="${i}"'),
       ('Tahap 3: selisih timbang bisa dipakai sebagai potongan', 'data-aksi="mPotongTimbang" data-i="${i}" data-kg="${sel}"'),
       ('Tahap 3: pilihan isi karung dari daftar owner', 'const L = C.ukuranKarungPilihan(); const kini = Number(r.beratKarung);'),
       ('Tahap 3: tambah isi karung lewat satu pintu logika', 'await tulis(C.susunTambahUkuran(st().ukKetik, waktu()))'),
       ('Tahap 3: lepas isi karung lewat satu pintu logika', 'await tulis(C.susunHapusUkuran(n, waktu()))'),
       ('Tahap 3: lembar owner memasang Atur isi karung', '${gambarAturUkuran(s)}'),
       ('Tahap 3: kedatangan tunai — layar menyebut uang kembali masuk laci / rekening & patokan', "'Uang kembali ' + RP(H.rp) + ' masuk ' + (H.tempat === 'rekening' ? 'REKENING' : 'LACI') + ' — ketuk SESUDAH uangnya diterima. '"),
       ('Tahap 3: pilihan laci / rekening saat membukukan klaim tunai', "${H.tunai ? pilTempat('ptTempat', H.tempat) : ''}"),
       ('Tahap 3: pilihan laci / rekening saat retur kedatangan tunai', "${tunai ? pilTempat('rtTempat', C.PT_TEMPAT.some((x) => x[0] === d.tempat) ? d.tempat : 'laci') : ''}"),
       ('Tahap 4: baris bisa dijadikan kemasan jadi', 'data-aksi="mPilih" data-kolom="masuk" data-i="${i}"'),
       ('Tahap 4: baris kemasan menyebut modal per kemasan & buku Kemasan tujuannya', "b.kemasanSah ? 'modal ' + RP(Math.round(b.hppPerUnit)) + ' per kemasan ('"),
       ('Tahap 4: potongan yang menunggu ditawarkan di lembar Barang masuk', 'data-aksi="mPilih" data-kolom="pakaiPotong"'),
       ('Tahap 4: mengetik pemasok lain melepas centang pakai potongan', "if (k === 'pemasok') d.pakaiPotong = '';"),
       ('Tahap 4: memilih pemasok lain melepas centang pakai potongan', "if (kolom === 'pemasok') d.pakaiPotong = '';"),
       ('Tahap 4: lembar menyebut yang dibayar sesudah potongan', "${RP(hm.nilaiBeras + hm.nilaiKemasan - hm.potongTunggu)}"),
       ('Tahap 4: kalimat "uangnya TIDAK kembali sekarang" saat memilih dipotong nanti', "H.tempat === 'berikut' ? 'Uangnya TIDAK kembali sekarang: '"),
       ('Tahap 4: potongan menunggu bisa dicatat diterima uangnya', 'data-aksi="ptTerima" data-id="${id}" data-i="${x.i}"'),
       ('Tahap 4: isian timbang sampel di Cocokkan tumpukan', 'data-ketik="cKetik" data-kolom="sampelKarung"'),
       ('Tahap 4: berat sampel di Cocokkan tumpukan', 'data-ketik="cKetik" data-kolom="sampelKg"'),
       ('Tahap 4: hitungan tumpukan memakai rata-rata sampel', "if (tab === 'tumpukan') { const S = C.ccSampel(c, kunci.slice('tumpukan|'.length)); c.hitung[kunci] = String(S.kg);"),
       ('Tahap 4: jejak sampel ikut ke simpan cocokkan', "C.susunSimpanCocok(c.tab, c.hitung, c.alasan, waktu(), st().yakinC, c.sampel, "),   # P5 (27 Nov 2026): + argumen ketujuh dihitung oleh / didampingi / hama
       ('Tahap 3: retur terbuka untuk kedatangan tunai', "${!K.kunci ? gambarRetur(s, id, K) : ''}"),
       ('Tahap 3: tablet punya isian ongkos kirim (titipan)', 'data-k="mt-ongkir"'),
       ('Tahap 3: tablet punya catatan bebas untuk pemasok', 'data-k="mt-bebas"'),
       ('Tahap 3: tablet bisa menolak baris', "${b.kemasan ? '' : pilTolak(d.baris[i], i)}"),
       ('Tahap 1: tombol surat siap cetak membuka dokumen kecil pemasok', "jenis: 'pemasok', pilih: String(id)"),
       ('Tahap 1: ambang mutu per kelas bisa diatur owner', 'await tulis(C.susunAturMutuKelas(a, waktu()))'),
       ('buku kedatangan menandai timbang & mutu', "${k.cek && k.cek.teks ? ' · ' + k.cek.teks : ''}")]


# SL-6: kalimat lama rekap ("tidak dibukukan" untuk SEMUA baris, padahal baris yang ikut timbang dibukukan dari hasil timbang) tidak boleh kembali
POT_TIDAK = [('SL-6 rekap: kalimat lama menyamaratakan semua baris "tidak dibukukan"', 'barisnya — perkiraan nilai, tidak dibukukan: stok, modal, HPP, dan bon tetap menurut nota.')]


def statis(teks):
    return [n for n, pot in POT if pot not in teks] + [n for n, pot in POT_TIDAK if pot in teks]


RUSAK = {
    'Tahap 5: catatan dari tanda terima — usul dari timbang tidak cukup untuk mencetak': ("bisaCetak: C.ada || C.usul.length > 0 };", "bisaCetak: C.ada };"),
    'Tahap 5: catatan dari tanda terima — kedatangan tanpa catatan & tanpa usul bisa dicetak': ("bisaCetak: C.ada || C.usul.length > 0 };", "bisaCetak: true };"),
    'Tahap 5: surat berkop tidak memakai penyusun bersama (baris kosong)': ("S.baris.forEach((x) => baris.push(brs(x.nama, x.n, undefined, x.kelas))); identitas = S.identitas;", "identitas = S.identitas;"),
    'Tahap 5: pos piutang ke pemasok tidak masuk kekayaan': ("total: N.total === null ? null : N.total + P.rp }) : N; });", "total: N.total }) : N; });"),
    'Tahap 5: harta neraca tanpa piutang ke pemasok': ("N.kasbon + PP + AT.asetTetap : null;", "N.kasbon + AT.asetTetap : null;"),
    'Tahap 5: baris harta piutang ke pemasok hilang': (".concat(PP ? [['Piutang ke pemasok ('", ".concat(false ? [['Piutang ke pemasok ('"),
    'Tahap 5: kas akhir bulan — kekayaan tanpa piutang ke pemasok': ("N0.kasbon + PP - N0.utangOwner", "N0.kasbon - N0.utangOwner"),
    'Tahap 5: potongan yang sudah dipakai / diterima tetap dihitung piutang': ("      if (selesai !== null && (!s || selesai <= s)) return;\n", "\n"),
    'Tahap 5: neraca tanggal lampau membuang potongan yang baru dipakai SESUDAH tanggal itu': ("if (selesai !== null && (!s || selesai <= s)) return;", "if (selesai !== null) return;"),
    'Tahap 5: neraca tanggal lampau memuat potongan kedatangan sesudah tanggal itu': ("const tgl = String(b.tanggal || ''); if (s && tgl > s) return;", "const tgl = String(b.tanggal || '');"),
    'Tahap 5: uang yang dicatat diterima tidak menghapus piutang': ("const selesai = x.dipakai ? String((x.dipakai && x.dipakai.tanggal) || '') : u ?", "const selesai = u ?"),
    'Tahap 5: baris tutup buku tanpa piutang ke pemasok': ("...(ppBuku.rp > 0 ? [{ id: 'piutangP',", "...(false ? [{ id: 'piutangP',"),
    'Tahap 5: potret kunci bulan tanpa piutang ke pemasok': ("}, N.piutangPemasok > 0 ? { piutangPemasok: r(N.piutangPemasok) } : {});", "}, {});"),
    'Tahap 5: potret kunci bulan membaca mesin langsung (kekayaan tanpa pos)': ("const N = ingatNeraca(kpAkhirBulan(bulan));", "const N = hitungNeraca(kpAkhirBulan(bulan));"),
    'Tahap 4: kemasan jadi ikut masuk buku beras per kg (barang dobel)': ("satuan: 'bal', bentuk: 'bal', kemasanJadi: true,", "satuan: 'bal', kemasanJadi: true,"),
    'Tahap 4: kemasan jadi tanpa dokumen beli-jadi (tidak lahir di buku Kemasan)': ("  h.kemasan.forEach((b) => dokumen.push({ koleksi: 'produksiKemasan',", "  [].forEach((b) => dokumen.push({ koleksi: 'produksiKemasan',"),
    'Tahap 4: modal per kemasan tanpa porsi bongkar': ("b.hppPerUnit = tpModalPerKemasan(b.subtotalHarga, x.alokasiBongkar, b.jumlahKarung);", "b.hppPerUnit = tpModalPerKemasan(b.subtotalHarga, 0, b.jumlahKarung);"),
    'Tahap 4: nilai kemasan jadi tidak masuk total kedatangan': ("total: nilaiBeras + nilaiKemasan + nilaiBal + bongkar + ongkir,", "total: nilaiBeras + nilaiBal + bongkar + ongkir,"),
    'Tahap 4: bongkar tidak dibagi ke baris kemasan (modal karung kemahalan)': (".concat(kms.map((b) => ({ merk: b.merk, totalKg: b.totalKg, subtotalHarga: b.subtotalHarga })))", ".concat(kms.map((b) => ({ merk: b.merk, totalKg: 0, subtotalHarga: b.subtotalHarga })))"),
    'Tahap 4: jumlah kemasan pecahan diterima': ("Math.round(jumlah) !== jumlah ? 'jumlah kemasan harus bilangan bulat", "false ? 'jumlah kemasan harus bilangan bulat"),
    'Tahap 4: dua baris kemasan yang sama diterima': ("if (kembarK) return { tolak: 'Kemasan '", "if (false) return { tolak: 'Kemasan '"),
    'Tahap 4: kedatangan berisi kemasan yang sudah keluar boleh dihapus': ("if (kurangK.length) return { tolak: 'Kemasan jadi dari kedatangan ini sudah keluar", "if (false) return { tolak: 'Kemasan jadi dari kedatangan ini sudah keluar"),
    'Tahap 4: dipotong nanti — patokan laci tidak diturunkan (laci buku naik padahal uang belum kembali)': ("(tempat === 'berikut' ? (dalamTitik ? {} : { laci: -rp })", "(tempat === 'berikut' ? ({})"),
    'Tahap 4: dipotong nanti — patokan diturunkan padahal hari sudah ditutup': ("(tempat === 'berikut' ? (dalamTitik ? {} : { laci: -rp })", "(tempat === 'berikut' ? ({ laci: -rp })"),
    'Tahap 4: dipotong nanti dicatat sebagai uang kembali': ("out.uangKembali = out.tempat === 'berikut' ? 0 : out.rp; out.tunggu = out.tempat === 'berikut' ? out.rp : 0;", "out.uangKembali = out.rp; out.tunggu = 0;"),
    'Tahap 4: pakai potongan — patokan laci tidak dinaikkan (laci buku keluar penuh)': ("data: wtTitikKoreksi(t, { laci: P }) }];", "data: wtTitikKoreksi(t, { laci: 0 }) }];"),
    'Tahap 4: pakai potongan di bon tanpa bayar bon (bon tetap penuh)': ("if (cara === 'utang') dokumen.push({ koleksi: 'utangPemasokMutasi', data: { id: w.idUnik(), tanggal: draf.tanggal,", "if (false) dokumen.push({ koleksi: 'utangPemasokMutasi', data: { id: w.idUnik(), tanggal: draf.tanggal,"),
    'Tahap 4: potongan yang sudah dipakai ditawarkan lagi': ("!(Number(x.tunggu) > 0) || pk[String(b.id) + '|' + i]) return;", "!(Number(x.tunggu) > 0)) return;"),
    'Tahap 4: potongan dipakai tanpa centang': ("const pakaiPotong = !!draf.pakaiPotong && potongTunggu > 0;", "const pakaiPotong = potongTunggu > 0;"),
    'Tahap 4: potongan lebih besar dari nilai barang diterima': ("  if (P > nilai) return { tolak: 'Potongan '", "  if (false) return { tolak: 'Potongan '"),
    'Tahap 4: potongan dipakai di hari yang sudah ditutup': ("  if (String(draf.tanggal) <= String(t.tanggal)) return { tolak: 'Kedatangan ini bertanggal '", "  if (false) return { tolak: 'Kedatangan ini bertanggal '"),
    'Tahap 4: kedatangan pemakai potongan boleh dihapus': ("  if (b.potonganPakai && Number(b.potonganPakai.rp) > 0) return { tolak:", "  if (false) return { tolak:"),
    'Tahap 4: kedatangan pemakai potongan boleh ganti cara bayar': ("    if (cara !== (lama.caraBayar === 'utang' ? 'utang' : 'tunai')) return { tolak: kal +", "    if (false) return { tolak: kal +"),
    'Tahap 4: kedatangan berpotongan menunggu boleh dihapus': (".some((x) => x && x.tempat === 'berikut')) return { tolak: 'Kedatangan ini punya potongan", ".some((x) => false)) return { tolak: 'Kedatangan ini punya potongan"),
    'Tahap 4: uang potongan diterima tanpa menaikkan patokan': ("const titik = wtTitikKoreksi(t, { [tp]: x.rp });", "const titik = wtTitikKoreksi(t, {});"),
    'Tahap 4: uang potongan diterima masuk laci padahal rekening': ("const tp = tempat === 'rekening' ? 'rekening' : 'laci'; const t = ptTitikSiap();", "const tp = 'laci'; const t = ptTitikSiap();"),
    'Tahap 4: uang potongan bisa dicatat diterima dua kali': ("if (!x || x.tempat !== 'berikut' || x.dipakai ||", "if (!x || x.tempat !== 'berikut' ||"),
    'Tahap 4: tutup buku tidak memeriksa potongan yang menunggu': ("  potonganMenunggu().forEach((x) => { if (String(x.tanggalDatang || '') <= String(sampai)) tambah('pemasok', 'Potongan '", "  [].forEach((x) => { if (String(x.tanggalDatang || '') <= String(sampai)) tambah('pemasok', 'Potongan '"),
    'Tahap 4: sampel opname — rata-rata tidak dipakai': ("  const kg = ckB2(kgKarung * rasio + lepas);", "  const kg = ckB2(kgKarung + lepas);"),
    'Tahap 4: sampel opname — kg lepas ikut dikalikan': ("  const kg = ckB2(kgKarung * rasio + lepas);", "  const kg = ckB2((kgKarung + lepas) * rasio);"),
    'Tahap 4: sampel opname — rata-rata tak masuk akal diterima': ("  if (rasio < CS_BATAS.bawah || rasio > CS_BATAS.atas) return salah(", "  if (false) return salah("),
    'Tahap 4: sampel opname — sampel lebih banyak dari karung diterima': ("  if (n > nK) return salah(", "  if (false) return salah("),
    'Tahap 4: sampel opname — karung 25 kg dibagi isi 50 kg': ("const isiK = k50 > 0 ? 50 : 25; const nK", "const isiK = 50; const nK"),
    'Tahap 4: sampel opname — jejak tidak ditulis': ("((x) => (x && x.karung > 0 && x.kgSampel > 0 ? { sampel:", "((x) => (false ? { sampel:"),
    'Tahap 3: klaim langsung tanpa jejak potongan': ("if (!lama && h.potongKg > 0) { const pl = h.sah.filter((b) => b.kgPotong > 0);", "if (false) { const pl = h.sah.filter((b) => b.kgPotong > 0);"),
    'Tahap 3: koreksi kedatangan menulis jejak potongan kedua': ("if (!lama && h.potongKg > 0) { const pl", "if (h.potongKg > 0) { const pl"),
    'Tahap 3: isi karung pecahan ditolak': ("const ukSah = (n) => isFinite(n) && n >= UK_BATAS.min &&", "const ukSah = (n) => isFinite(n) && n >= 1 &&"),
    'Tahap 3: isi karung tak wajar lolos': ("        : !(berat >= UK_BATAS.min && berat <= UK_BATAS.maks) ? 'isi karungnya '", "        : false ? 'isi karungnya '"),
    'Tahap 3: menambah ukuran membuang setelan lain': ("return Object.assign({}, lama, { id: 'catatStok', ukuranKarung: daftar.slice()", "return Object.assign({}, { id: 'catatStok', ukuranKarung: daftar.slice()"),
    'Tahap 3: merek karung 10 kg tetap dibuka 50 kg': ("return ukuranLainTerakhir()[asal] || KARUNG_BELAKANG_KG; }", "return KARUNG_BELAKANG_KG; }"),
    'Tahap 3: tutup buku membuka merek karung 10 kg sebagai karung 50 kg': ("!merkPunyaKarungBerat(x.merk, 50) && ukLain(x.merk)) || 50;", "false) || 50;"),
    'Tahap 3: uang kembali — patokan laci tidak dinaikkan (hari sudah ditutup)': ("if (Object.keys(ubah).length) dokumen.push({ koleksi: 'pengaturan', data: wtTitikKoreksi(", "if (false) dokumen.push({ koleksi: 'pengaturan', data: wtTitikKoreksi("),
    'Tahap 3: uang kembali — patokan dinaikkan padahal hari belum ditutup': ("out.dalamTitik = !!out.titik && String(b.tanggal || '') <= out.titik;", "out.dalamTitik = !!out.titik;"),
    'Tahap 3: uang kembali — patokan naik tanpa memajukan jam pasang (salinan perangkat menang)': ("wtTitikKoreksi(ambilTitikKas(), ubah)", "Object.assign({}, ambilTitikKas(), { id: 'titikKas' }, Object.fromEntries(Object.keys(ubah).map((k) => [k, (Number(ambilTitikKas()[k]) || 0) + ubah[k]])))"),
    'paket A (UK-3): pola ptMajuSedikit kembali di penulis uang kembali (jam pasang tidak terbawa, cap ulang menggesernya)': ("wtTitikKoreksi(ambilTitikKas(), ubah)", "((t) => { const b = Object.assign({}, t, { id: 'titikKas', diubahPada: new Date(Date.parse(t.diubahPada) + 1).toISOString() }); Object.keys(ubah).forEach((k) => { b[k] = (Number(t[k]) || 0) + ubah[k]; }); return b; })(ambilTitikKas())"),
    'paket A (UK-3): pola ptMajuSedikit kembali di penulis pakai potongan': ("data: wtTitikKoreksi(t, { laci: P }) }];", "data: Object.assign({}, t, { id: 'titikKas', diubahPada: new Date(Date.parse(t.diubahPada) + 1).toISOString(), laci: (Number(t.laci) || 0) + P }) }];"),
    'Tahap 3: uang kembali ke rekening ditulis ke laci': ("const ptTempat = (t) => (t === 'rekening' ? 'rekening' : t === 'berikut' ? 'berikut' : 'laci');", "const ptTempat = (t) => (t === 'berikut' ? 'berikut' : 'laci');"),
    'Tahap 3: rekening, hari belum ditutup — laci tidak dikurangi (uang terhitung dua kali)': ("(dalamTitik ? { rekening: rp } : { laci: -rp, rekening: rp })", "(dalamTitik ? { rekening: rp } : { rekening: rp })"),
    'Tahap 3: rekening, hari sudah ditutup — laci ikut dikurangi': ("(dalamTitik ? { rekening: rp } : { laci: -rp, rekening: rp })", "(dalamTitik ? { laci: -rp, rekening: rp } : { laci: -rp, rekening: rp })"),
    'Tahap 3: rekening tanpa patokan kas lolos diam-diam': ("if (perlu && !out.titik) return Object.assign(out, { tolak: 'Patokan kas toko belum disetel", "if (false) return Object.assign(out, { tolak: 'Patokan kas toko belum disetel"),
    'Tahap 3: kedatangan tunai ditolak lagi': ("  out.tunai = b.caraBayar !== 'utang';", "  out.tunai = b.caraBayar !== 'utang'; if (out.tunai) return Object.assign(out, { tolak: 'TUNAI' });"),
    'kosong dianggap timbang 0 (selisih = −nota)': ("const timbang = tb !== null ? ckB2(tb) : pakaiSampel ? hasil.sampel.perkiraanKg : null;", "const timbang = tb !== null ? ckB2(tb) : pakaiSampel ? hasil.sampel.perkiraanKg : 0;"),
    'sampel: perkiraan memakai berat label, bukan rata-rata sampel': ("perkiraanKg: jmlKarung > 0 ? ckB2(rata * jmlKarung) : null,", "perkiraanKg: jmlKarung > 0 ? ckB2(label * jmlKarung) : null,"),
    'sampel: perkiraan ditulis sebagai timbang seluruh baris': ("if (tb !== null) hasil.kolom.timbangKg = timbang;", "if (timbang !== null) hasil.kolom.timbangKg = timbang;"),
    'sampel: perkiraan tidak ditandai perkiraan': ("hasil.perkiraan = !!pakaiSampel;", "hasil.perkiraan = false;"),
    'sampel: mengalahkan timbang seluruh baris': ("const timbang = tb !== null ? ckB2(tb) : pakaiSampel ? hasil.sampel.perkiraanKg : null;", "const timbang = hasil.sampel && hasil.sampel.perkiraanKg !== null ? hasil.sampel.perkiraanKg : tb !== null ? ckB2(tb) : null;"),
    'mutu rinci: ambang kelas diabaikan': ("if (v === null || v === undefined || !(maks > 0) || !(v > maks)) return;", "return;"),
    'mutu rinci: tanpa ambang (0) dianggap lewat': ("if (v === null || v === undefined || !(maks > 0) || !(v > maks)) return;", "if (v === null || v === undefined || !(v > maks)) return;"),
    'mutu rinci: ambang owner per kelas diabaikan': ("o[k][id] = isFinite(n) && n >= 0 && n <= maks ? n : TM_KELAS_BAWAAN[k][id];", "o[k][id] = TM_KELAS_BAWAAN[k][id];"),
    'ongkos kirim tidak masuk modal': ("subtotalHarga: Number(m.subtotalHarga) || 0 }))), bongkar + ongkir);", "subtotalHarga: Number(m.subtotalHarga) || 0 }))), bongkar);"),
    'ongkos kirim tidak ditulis ke yang dibaca mesin': ("pemasok, biayaBongkar: h.bongkar + h.ongkir, caraBayar: cara,", "pemasok, biayaBongkar: h.bongkar, caraBayar: cara,"),
    'ongkos kirim: draf koreksi menggandakan (bongkar masih memuat ongkir)': ("bongkar: String((Number(b.biayaBongkar) || 0) - ckOngkir(b)), ongkir:", "bongkar: String(Number(b.biayaBongkar) || 0), ongkir:"),
    'catatan pemasok mengubah baris nota (uang ikut berubah)': ("const data = Object.assign({}, lama); if (bebasBaru) data.catatanBebas = bebasBaru;", "const data = Object.assign({}, lama, { merkList: (lama.merkList || []).map((m) => Object.assign({}, m, { subtotalHarga: (m.subtotalHarga || 0) - 1000 })) }); if (bebasBaru) data.catatanBebas = bebasBaru;"),
    'catatan pemasok: kurang tanpa jumlah diterima': ("if (jenis !== 'mutu' && n === null) return", "if (false) return"),
    'klaim: nilai kosong tidak diisi dari timbang': ("nilai: nv === null ? (cara === 'catat' ? 0 : T.nilaiKurang) : nv,", "nilai: nv === null ? 0 : nv,"),
    'koreksi kedatangan menghapus catatan pemasok': ("'merekBaru', 'bongkarTitipan', 'catatanPemasok', 'klaim', 'potongan', 'ditolak', 'potonganPakai', 'usulPakaiPotong'].indexOf(k) >= 0)", "'merekBaru', 'bongkarTitipan', 'potonganPakai'].indexOf(k) >= 0)"),
    'surat pemasok: nilai klaim tidak dicetak': ("C.klaim.cara === 'catat' || !C.klaim.nilai ? '' : C.klaim.nilai,", "'',"),
    'surat pemasok: kedatangan tanpa catatan tetap dicetak': ("if (!C.ada) tolak = 'Kedatangan ini belum punya catatan untuk pemasok", "if (false) tolak = 'Kedatangan ini belum punya catatan untuk pemasok"),
    'surat pemasok: hasil timbang tidak dicetak': ("if (x.timbangKg !== null) baris.push(brs('   ' + (x.perkiraan ?", "if (false) baris.push(brs('   ' + (x.perkiraan ?"),
    'potong bon: nilai baris tidak ikut turun (bon tetap)': ("kgPotong: potong, kgTagih, subtotalHarga: Math.round(kgTagih * harga), terisi,", "kgPotong: potong, kgTagih, subtotalHarga: Math.round(kgNota * harga), terisi,"),
    'potong bon: kg buku baris LAMA tidak ikut turun (stok tetap)': ("const kgBuku = !ikut ? kgTagih :", "const kgBuku = !ikut ? kgNota :"),
    'potong bon: kolom kgPotong tidak ditulis (koreksi berikutnya mengembalikan kg)': ("b.kgPotong > 0 ? { kgPotong: b.kgPotong } : {},\n", "{},\n"),
    'potong bon: klaim belum disetujui boleh dibukukan': ("if (C.klaim.status !== 'disetujui') return { tolak: 'Baru dibukukan sesudah pemasok SETUJU", "if (false) return { tolak: 'Baru dibukukan sesudah pemasok SETUJU"),
    'potong bon: bisa dibukukan dua kali': ("if (C.klaim.dibukukan) return { tolak: 'Klaim ini sudah dibukukan '", "if (false) return { tolak: 'Klaim ini sudah dibukukan '"),
    'potong bon: baris "tertinggal" ikut dipotong': ("return C.catatan.filter((c) => c.jenis === 'kurang' && c.jumlah > 0)", "return C.catatan.filter((c) => c.jumlah > 0)"),
    'potong bon: timbang baris LAMA dibanding kg sesudah potong (nota asli hilang)': (": ckB2((Number(m.totalKg) || 0) + (Number(m.kgPotong) > 0 ? Number(m.kgPotong) : 0)));", ": ckB2(Number(m.totalKg) || 0));"),
    'Tahap 6: timbang baris ikut timbang dibanding kg buku (nota hilang)': ("(Number(m.kgTerima) > 0 ? ckB2((Number(m.jumlahKarung) || 0) * (Number(m.beratKarung) || 0)) : ckB2((Number(m.totalKg)", "(Number(m.kgTerima) > 0 ? ckB2(Number(m.totalKg) || 0) : ckB2((Number(m.totalKg)"),
    'retur: tanpa alasan diterima': ("if (jenis === 'retur' && ket.length < 5) return", "if (false) return"),
    'retur: potongan kedua menimpa yang pertama (kgPotong tidak dijumlah)': ("draf.baris[x.i].kgPotong = String(ckB2(x.kgSudah + x.kgPotong)).replace('.', ',');", "draf.baris[x.i].kgPotong = String(ckB2(x.kgPotong)).replace('.', ',');"),
    'retur: jejak potongan tidak dicatat': ("data.potongan = (Array.isArray(lama.potongan) ? lama.potongan : []).concat([Object.assign({ jenis,", "data.potonganX = (Array.isArray(lama.potongan) ? lama.potongan : []).concat([Object.assign({ jenis,"),
    'tolak saat datang: baris ditolak tetap masuk stok & bon': ("ditolak, alasanTolak, sah: terisi && !masalah && !ditolak,", "ditolak, alasanTolak, sah: terisi && !masalah,"),
    'tolak saat datang: tanpa alasan diterima': ("ditolak && alasanTolak.length < 3 ? 'baris ini ditolak — tulis alasannya' :", "false ? 'baris ini ditolak — tulis alasannya' :"),
    'tolak saat datang: baris yang ditolak tidak dicatat': ("if (h.ditolak.length) data.ditolak = h.ditolak.map(", "if (false) data.ditolak = h.ditolak.map("),
    'catatan bebas tidak disimpan dari lembar barang masuk': ("if (bebas) data.catatanBebas = bebas;", ""),
    'catatan bebas tidak tercetak di surat': ("if (C.bebas.trim()) { baris.push(brs('Catatan', '', undefined, 'kel'));", "if (false) { baris.push(brs('Catatan', '', undefined, 'kel'));"),
    'usul catatan tidak dibaca dari timbang': ("const usul = K.baris.filter((x) => x.selisihKg !== null && Math.abs(x.selisihKg) > 0.004)", "const usul = K.baris.filter((x) => false)"),
    'Tahap 6: kg buku ikut nota lagi (hasil timbang tidak dibukukan)': ("const kgBuku = !ikut ? kgTagih : kgTerima !== null ? ckB2(kgTerima - kgRetur) : ckB2(kgTagih - kgRetur);", "const kgBuku = kgTagih;"),
    'Tahap 6: kedatangan LAMA dipaksa ikut timbang saat dikoreksi': ("const ikut = !draf.id || !!draf.ikutTimbang;", "const ikut = true;"),
    'timbang belakangan: kedatangan baru tanpa timbang tidak bertanda ikut timbang': ("  if (h.ikutTimbang.ikut && h.sah.length) data.ikutTimbang = true;", ""),
    'timbang belakangan: tanda ikut timbang tidak dibaca': ("return !!b && (b.ikutTimbang === true || (b.merkList", "return !!b && (false || (b.merkList"),
    'sebagian dibayar: isi tempat uang tidak dijaga': ("  if (kantong !== null && n + ikutLaci > kantong + 0.5) return", "  if (false) return"),
    'sebagian dibayar: bongkar dari laci tidak ikut dihitung': ("const ikutLaci = dari === 'laci' ? Math.round(Number(data.biayaBongkar) || 0) : 0;", "const ikutLaci = 0;"),
    'sebagian dibayar: saldo dari layar tidak diteruskan': ("ckBayarSaatDatang(draf, data, w, !!sp, S)", "ckBayarSaatDatang(draf, data, w, !!sp)"),
    'sebagian dibayar: pembayaran tidak ditulis': ("if (BS) dokumen.push(BS.dokumen);", ""),
    'sebagian dibayar: bayar tidak bertunjuk ke kedatangan': ("bonId: data.id, bonTanggal: data.tanggal, dari, saatDatang: true", "bonId: '', bonTanggal: data.tanggal, dari, saatDatang: true"),
    'sebagian dibayar: boleh sama dengan nota': ("  if (n >= nilai) return { tolak:", "  if (n > nilai) return { tolak:"),
    'timbang tidak wajib: baris belum ditimbang ditolak lagi': ("  // Baris yang belum ditimbang disimpan dengan kg nota;", "  if (h.ikutTimbang.belum.length) return { tolak: 'Baris belum ditimbang' }; //"),
    'Tahap 6: uang baris ikut kg timbang (bukan nota)': ("subtotalHarga: Math.round(kgTagih * harga)", "subtotalHarga: Math.round(kgBuku * harga)"),
    'Tahap 6: kgTerima tidak ditulis': ("b.ikutTimbang && b.kgTerima !== null ? { kgTerima: b.kgTerima } : {}", "{}"),
    'Tahap 6: batas wajar timbang 80–105 % dimatikan': ("(rasioTimbang < CS_BATAS.bawah || rasioTimbang > CS_BATAS.atas)", "false"),
    'Tahap 6: retur baris ikut timbang tidak menurunkan stok': ("const stokTurun = !ikut || jenis === 'retur' ? per[i] : 0;", "const stokTurun = !ikut ? per[i] : 0;"),
    'Tahap 6: klaim baris ikut timbang menurunkan stok lagi': ("const stokTurun = !ikut || jenis === 'retur' ? per[i] : 0;", "const stokTurun = per[i];"),
    'Tahap 6: kgRetur tidak dibawa ke draf retur': ("if (x.ikut && x.stokTurun > 0) draf.baris[x.i].kgRetur", "if (false) draf.baris[x.i].kgRetur"),
    'Tahap 6: draf koreksi tidak membawa kgRetur': ("Number(m.kgRetur) > 0 ? { kgRetur: String(m.kgRetur).replace('.', ',') } : {}, tmDraf(m)))", "tmDraf(m)))"),
    'Tahap 6: draf koreksi kedatangan ikut timbang jadi rumus lama': ("    ikutTimbang: kedatanganIkutTimbang(b), biayaBongkarAwal:", "    ikutTimbang: false, biayaBongkarAwal:"),
    'Tahap 6 berat asli: faktor kedatangan diabaikan (semua 50 kg)': ("return isFinite(kt) && kt > 0 && nota > 0 ? kt / nota : 1;", "return 1;"),
    'Tahap 6 berat asli: karung TERBARU dulu (bukan terlama)': ("seg.unshift({ kg: k, faktor: L[i].faktor, i, penuh: k >= L[i].kg - BA_EPS });", "seg.push({ kg: k, faktor: L[i].faktor, i, penuh: k >= L[i].kg - BA_EPS });"),
    'Tahap 6 berat asli: sisa karung dari rumus mesin (kg ÷ 50)': ("return Math.max(0, Math.floor(nominal / berat * 2 + 1e-6) / 2);", "return Math.max(0, Math.floor(A.sisaKg / berat * 2) / 2);"),
    'Tahap 6 Cocokkan: karung dihitung nominal walau buku ikut timbang': ("const kgAsli = asli ? baKgTumpukan(merk, kgKarung) : kgKarung;", "const kgAsli = kgKarung;"),
    'Tahap 6 pembetulan: tanpa ketukan kedua': ("if (!yakin) return { tolak: 'Betulkan kedatangan '", "if (false) return { tolak: 'Betulkan kedatangan '"),
    'Tahap 6 pembetulan: kedatangan ber-retur ikut dibetulkan': ("some((x) => x && x.jenis === 'retur')) return { tolak: 'Kedatangan ini punya beras", "some((x) => false)) return { tolak: 'Kedatangan ini punya beras"),
    'Tahap 6 pembetulan: bisa diulang': ("if (kedatanganIkutTimbang(b)) return { tolak: 'Kedatangan ini sudah dibukukan dari hasil timbang' };", ""),
    'Tahap 6 pembetulan: draf tidak ikut timbang (kg tetap nota)': ("const draf = drafDariKedatangan(id); draf.ikutTimbang = true; const ket", "const draf = drafDariKedatangan(id); draf.ikutTimbang = false; const ket"),
    'kolom timbang & mutu tidak ditulis': (".map((r, i) => Object.assign(r, h.sah[i].cek.kolom))", ".map((r) => r)"),
    'kolom kosong ikut ditulis (bentuk lama berubah)': ("if (tb !== null) hasil.kolom.timbangKg = timbang;", "hasil.kolom.timbangKg = timbang;"),
    'koreksi tidak membawa isian': ("{ kgRetur: String(m.kgRetur).replace('.', ',') } : {}, tmDraf(m)))", "{ kgRetur: String(m.kgRetur).replace('.', ',') } : {}))"),
    'ambang kadar air owner diabaikan': ("kadarAirMaks: airMilik ? Number(a.kadarAirMaks) : ATUR_CATAT_BAWAAN.kadarAirMaks", "kadarAirMaks: ATUR_CATAT_BAWAAN.kadarAirMaks"),
    'ambang butir patah owner diabaikan': ("patahMaks: patahMilik ? Number(a.patahMaks) : ATUR_CATAT_BAWAAN.patahMaks", "patahMaks: ATUR_CATAT_BAWAAN.patahMaks"),
    'kadar air di atas ambang tidak ditandai': ("if (hasil.kadarAir !== null && hasil.kadarAir > A.kadarAirMaks) { hasil.awas.push(", "if (false) { hasil.awas.push("),   # banding pemasok: + tanda terstruktur di blok yang sama
    'kutu ada tidak ditandai': ("if (kutu === 'ada') { hasil.awas.push('ada kutu'); tanda('kutu'); }", ""),
    'bau apek tidak ditandai': ("if (bau === 'apek') { hasil.awas.push('bau apek'); tanda('bau'); }", ""),
    'butir patah di atas ambang tidak ditandai': ("if (hasil.butirPatah !== null && hasil.butirPatah > A.patahMaks) { hasil.awas.push(", "if (false) { hasil.awas.push("),
    'kadar air mustahil diterima': (": air !== null && !(air >= 0 && air <= 100) ?", ": false ?"),
    'ketikan bukan angka dianggap 0': (r"if (!/^[\d.,]*\d[\d.,]*$/.test(t)) return NaN;", "return ckAngka(t);"),   # jangkar disesuaikan tinjauan no. 13
    'tinjauan no. 13: pemisah ganda / di ujung ("15,,5") dianggap 0 %': ("const n = ckUbah(t); return isFinite(n) ? n : NaN; };", "const n = ckUbah(t); return isFinite(n) ? n : 0; };"),
    'tinjauan no. 22: simpan Atur menulis ambang bawaan jadi "setelan owner"': ("tetap: kini.mutuBawaan[k] && ckB2(n) === kini[k] }", "tetap: false }"),
    'tinjauan no. 22: kolom mutu kosong ditulis angka sekarang': ("if (ckKosong(isi[k])) return { nilai: kini[k], tetap: true };", "if (ckKosong(isi[k])) return { nilai: kini[k], tetap: false };"),
    'masalah isian tidak menghalangi simpan': ("          : cek.masalah ? cek.masalah\n", "          : false ? cek.masalah\n"),
    'baris cek tanpa nama dibuang diam-diam': ("const terisi = !!merk || jumlah > 0 || harga > 0 || cek.ada;", "const terisi = !!merk || jumlah > 0 || harga > 0;"),
    'rekap: kedatangan sebagian dihitung ditimbang': ("if (K.ditimbang === K.nBaris) p.ditimbang += 1; else if (K.ditimbang > 0) p.sebagian += 1;", "if (K.ditimbang > 0) p.ditimbang += 1; else if (false) p.sebagian += 1;"),
    'rekap: nilai kurang tanpa harga baris': ("hasil.nilaiKurang = Math.round(hasil.kgKurang * (Number(harga) || 0));", "hasil.nilaiKurang = Math.round(hasil.kgKurang);"),
    'rekap: belum ditimbang digambar 0 %': ("p.persenRata = p.kgNota > 0 ? Math.round(p.selisihKg / p.kgNota * 1000) / 10 : null;", "p.persenRata = p.kgNota > 0 ? Math.round(p.selisihKg / p.kgNota * 1000) / 10 : 0;"),
    'rekap: kedatangan tanpa nama pemasok dibuang': ("const pem = String(b.pemasok || '').trim() || '(tanpa nama pemasok)';", "const pem = String(b.pemasok || '').trim(); if (!pem) return;"),
    'rekap: kelompok tanpa nama pemasok tidak di bawah': ("tanpaNama(x) - tanpaNama(y) || ", ""),
    'atur: ambang mutu tidak disimpan': ("if (!ka.tetap) data.kadarAirMaks = ka.nilai;", ""),   # jangkar disesuaikan tinjauan no. 22 (penulisan kolom mutu kini bersyarat)
}

if __name__ == '__main__':
    js = UW.bundel(); sk = open(os.path.join(AKAR, 'baru/js/layar/stok.js'), encoding='utf-8').read()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, (a, b) in RUSAK.items():
            if js.count(a) != 1: print('KONTROL BASI  ' + nama + ' (jangkar ' + str(js.count(a)) + '×)'); kode = 3; continue
            l, g = utama(js.replace(a, b))
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        for nama, pot in POT:
            if sk.count(pot) < 1: print('KONTROL BASI  statis ' + nama); kode = 3; continue
            g = statis(sk.replace(pot, ''))
            print(('BERBUNYI ' if g else 'DIAM!!   ') + 'statis: ' + nama)
            if not g: kode = 3
        # SL-6: kalimat lama rekap dikembalikan → statis berbunyi
        baru6 = 'barisnya. Baris yang ikut timbang (berat terima dicatat): stok &amp; modal dibukukan dari hasil timbang, uang ke pemasok tetap menurut nota — nilai itu dibayar tanpa barangnya (modal per kg naik). Baris lain: perkiraan nilai, tidak dibukukan (stok, modal, HPP, bon tetap menurut nota).'
        if sk.count(baru6) != 1: print('KONTROL BASI  SL-6 kalimat rekap'); kode = 3
        else:
            g = statis(sk.replace(baru6, POT_TIDAK[0][1]))
            print(('BERBUNYI ' if g else 'DIAM!!   ') + 'statis: SL-6 kalimat lama rekap dikembalikan')
            if not g: kode = 3
        sys.exit(kode)
    l, g = utama(js)
    gs = statis(sk); g = g + ['statis stok.js: ' + x for x in gs]
    print('BARANG MASUK — TIMBANG & MUTU (kotak pasir + statis): %d lulus · %d gagal' % (l + len(POT) - len(gs), len(g)))
    for x in g: print('   ✗ ' + x)
    asap, p = jalan_asap(js)
    if asap:
        if 'jatuh' in asap: g.append('asap data toko JATUH: ' + asap['jatuh']); print('   ✗ ' + g[-1])
        else:
            t = asap['total']
            print('ASAP DATA TOKO (%s): %s · total %d kedatangan, ditimbang %d, sebagian %d, belum %d, mutu dicek %d · koreksi berisian dicoba di %s · ambang kadar air %s %% / butir patah %s %%%s'
                  % (os.path.basename(p), '; '.join('%s %d kedatangan (ditimbang %d, sebagian %d, belum %d, mutu dicek %d, AWAS %d)' % (x['p'], x['k'], x['t'], x['s'], x['b'], x['dicek'], x['awas']) for x in asap['pemasok']) or '-',
                     t['kedatangan'], t['ditimbang'], t['sebagian'], t['belumTimbang'], t['dicek'], asap['koreksi']['ok'] or 'TIDAK ADA (' + '; '.join(asap['koreksi']['tolak'][:3]) + ')',
                     asap['atur']['kadarAirMaks'], asap['atur']['patahMaks'], ' (angka bawaan)' if asap['atur']['mutuBawaan']['kadarAirMaks'] else ''))
            b = asap.get('betul') or {}
            print('ASAP TAHAP 6 — pembetulan kedatangan 25 Nov: ' + ('%s baris · buku %s → %s kg (%s) · uang Rp%s tetap · %s' % (b.get('n'), b.get('kgLama'), b.get('kgBaru'), b.get('selisih'), '{:,}'.format(b.get('nilai') or 0).replace(',', '.'), ('SUDAH DIJALANKAN owner di toko (bentuk tersimpan diperiksa) — ' if b.get('sudah') else '') + b.get('kabar', b.get('tolak', ''))) if b.get('ada') else 'tidak ada di cadangan ini'))
            if asap['cacat']: g.append('asap data toko: ' + '; '.join(asap['cacat'])[:600]); print('   ✗ ' + g[-1])
            if not asap['koreksi']['ok']: g.append('asap: tidak ada kedatangan toko yang bisa dikoreksi untuk uji isian'); print('   ✗ ' + g[-1])
    sys.exit(2 if g else 0)
