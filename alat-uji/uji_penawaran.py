#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_penawaran.py — B16 PENAWARAN HARGA (keputusan owner 4 Des 2026: "Bikin yang sederhana"). KOTAK PASIR (nama & angka CONTOH), jsc saja, TANPA peramban.
  · susun dari form pesanan: nama & barang wajib, barang tanpa harga ditolak dengan namanya, harga pembeli itu (tingkat / eceran) DIBEKUKAN di dokumen
    (setelan harga berubah sesudahnya tidak mengubah penawaran), nomor Q<yy>-<kode perangkat>-<n> tanpa bentrok antarperangkat;
  · masa berlaku = setelan owner (Pelanggan › Atur, bawaan 7 hari, 1–60) — lewat masa berlaku dihitung saat dibaca (hari terakhir masih berlaku);
  · status sah saja: dibuat → terkirim → diterima | ditolak | batal; kirim pertama = TERKIRIM, kirim ulang tidak menulis; jadi pesanan hanya lewat pesanan;
  · teks WA (nomor dari kartu pelanggan) & garis cetak berbentuk tanda terima (logo — gaya slip titipan);
  · draf pesanan dari penawaran + dokumen JADI PESANAN di kiriman yang sama, sekali saja, owner saja;
  · rekap: jumlah per status, rasio jadi pesanan (batal tidak dihitung), penawaran teratas per pelanggan;
  · akses: penawaran OWNER SAJA — tablet tidak mendengarkan & kirimannya ditolak penjaga.
  · tinjauan gabungan 8 Des: pelanggan yang namanya DIGANTI (B2) diketik dengan nama barunya → penawaran tercatat atas nama tercatat (tingkat, kartu WA, rekap),
    WA / cetak / kartu menyebut nama tampil; SATUKAN memindah penawaran nama lama; HAPUS NAMA ditahan penawaran yang masih berjalan.
  · LAYAR (Jual › lembar Pesanan, layar ASLI lewat modul_es + delegasi asli — harness uji_ketuk_ganda, tanpa peramban): owner melihat bagian Penawaran &
    tombol "simpan sebagai penawaran"; ketuk ganda = satu penawaran; kirim WA membuka wa.me & menandai terkirim sekali; diterima → form terisi; CATAT PESANAN
    = SATU kiriman pesanan + penawaran JADI PESANAN; ditolak dua ketukan beralasan; server menolak → kabar "rules v29 belum terbit"; tablet tanpa tombol &
    bagian, penangannya menolak sebelum menyusun.

    python3 alat-uji/uji_penawaran.py            → N lulus · 0 gagal
    python3 alat-uji/uji_penawaran.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_pesanan, uji_jual_baru, modul_es, uji_ketuk_ganda  # noqa: E402
import uji_layar_mulus as ULM  # noqa: E402
JSC = uji_pesanan.JSC
PW = 'baru/js/layar/penawaran-logika.js'; PO = uji_pesanan.PO; PL = uji_pesanan.PL; AK = uji_pesanan.AK
MODUL = list(dict.fromkeys([m for m in uji_pesanan.MODUL if m != PW] + [PW]))
SUMBER = {'koleksi': 'baru/js/data/koleksi.js', 'toko': 'baru/js/data/toko.js', 'akses': AK, 'pw': PW, 'pelangganL': PL, 'rules': 'firestore.rules', 'dok29': 'docs/uji-rules-v29.md',
          'panel': 'baru/js/layar/pesanan-panel.js', 'pelanggan': 'baru/js/layar/pelanggan.js', 'index': 'baru/index.html', 'pages': '.github/workflows/pages.yml',
          'app': 'baru/js/app.js', 'jual': 'baru/js/layar/jual.js'}
PANEL = 'baru/js/layar/pesanan-panel.js'

SKENARIO = r"""
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 500) : '')); }
var J = function (x) { return JSON.stringify(x); };
var nId = 9000; var W = { tanggal: '2026-11-18', jam: '10:00', kini: '2026-11-18T03:00:00.000Z', kodePerangkat: 'TES', idUnik: function () { nId += 1; return nId; } };
var KINI = new Date('2026-11-18T10:00:00+07:00');
var OWN = keadaanAkun('owner@tokoberasmiqbal.web.app', 'uid-owner', null);
var BEN = keadaanAkun('ben.contoh@tokoberasmiqbal.web.app', 'uid-ben', { uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true });
var KRY = keadaanAkun('kry.contoh@tokoberasmiqbal.web.app', 'uid-kry', { uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true });
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
pasok('aksesAkun', [{ id: 'uid-ben', uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true }, { id: 'uid-kry', uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true }]);
setelSumber('cadangan', 'kotak pasir');
var hak = function (akun) { return Object.assign({}, (ssAtur('peran').hak || {})[akun.peran] || {}, { jatahNego: ngJatah(akun) }); };
var kirim = function (akun, dok) { return periksaKiriman(akun, (dok || []).map(function (x) { return { koleksi: x.koleksi, data: beriAtribusiAkun(x.data, akun, { perangkat: 'p-uji', kini: W.kini }, false), ada: false, lama: null }; }), [], hak(akun), KINI); };
var s = keadaanAwal(); s.sekarang = KINI;
function rak() { return susunRak(s); }
function chip(jalur, kunci, berat) { return rak()[jalur].find(function (c) { return c.kunci === kunci && (!berat || c.berat === berat); }); }
var harga = function (nama) { return function (b) { var c = poChipCocok(rak(), b); var t = c ? bangunBaris(c, b.jumlah, Object.assign({}, s, { pelanggan: nama, keranjang: [] })) : null; return t ? t.hargaTotal : 0; }; };
var dok = function (N, kol) { return N.dokumen.filter(function (x) { return x.koleksi === kol; }).map(function (x) { return x.data; }); };
var SET = { id: 'hargaTingkat', tingkat: [{ id: 'warung', nama: 'Warung', potKg: 200 }], barang: {}, orang: { 'warung contoh': 'warung' }, khusus: [] };
pasok('aturanToko', [JSON.parse(J(SET))]);
pasok('pelangganCatatan', [{ id: 'warung contoh', nama: 'Warung Contoh', catatan: 'warung depan pasar', kontak: '0812-3456-7890', alamat: 'Jl. Contoh 1' }, { id: 'pembeli contoh', nama: 'Pembeli Contoh', catatan: '' }]);
pasok('penawaran', []); pasok('pesanan', []);
var KOP = { nama: 'Toko Contoh', alamat: 'Jl. Contoh 9', telp: '0811000000' };
var bAngsa = poBarisDariChip(chip('karung', 'Angsa', 50), '2').baris; var bKembang = function (n) { return poBarisDariChip(chip('kemasan', 'Kembang|5'), String(n)).baris; };
var draf = function (nama, baris, lain) { return Object.assign(poDrafBaru(nama, 'Jl. Contoh 1'), { baris: baris }, lain || {}); };
var susun = function (nama, baris, lain, w) { return pwSusun(draf(nama, baris, lain), harga(nama), w || W, { eceran: harga('') }); };

// ---- A · susun dari form pesanan, harga dibekukan, nomor
var R1 = susun('Warung Contoh', [bAngsa, bKembang(3)], { catatan: 'kirim pagi' }); var P1 = R1.dokumen ? R1.dokumen[0].data : {};
ok('A: penawaran = satu dokumen koleksi penawaran, status DIBUAT, riwayat 1, nomor Q26-TES-0001', R1.dokumen && R1.dokumen.length === 1 && R1.dokumen[0].koleksi === 'penawaran' && P1.status === 'dibuat'
  && P1.riwayatStatus.length === 1 && P1.riwayatStatus[0].status === 'dibuat' && P1.nomor === 'Q26-TES-0001', J(R1));
ok('A: harga Warung dibekukan per baris: Angsa 680.000/karung (eceran 690.000), Kembang 71.000 (eceran 72.000), total 1.573.000', P1.baris && P1.baris[0].hargaSatuan === 680000 && P1.baris[0].subtotal === 1360000
  && P1.baris[0].hargaEceranSatuan === 690000 && P1.baris[1].hargaSatuan === 71000 && P1.baris[1].subtotal === 213000 && P1.baris[1].hargaEceranSatuan === 72000 && P1.total === 1573000, J(P1.baris));
ok('A: tingkat pembeli tercatat { warung, Warung }, alamat & catatan ikut', J(P1.tingkat) === '{"id":"warung","nama":"Warung"}' && P1.alamat === 'Jl. Contoh 1' && P1.catatan === 'kirim pagi' && P1.namaPelanggan === 'Warung Contoh', J(P1));
ok('A: tanpa nama / tanpa barang ditolak', !!susun('', [bAngsa]).tolak && !!susun('Warung Contoh', []).tolak);
var RT = pwSusun(draf('Warung Contoh', [bAngsa, bKembang(1)]), function (b) { return b.jalur === 'kemasan' ? 0 : 690000; }, W, {});
ok('A: barang tanpa harga ditolak DENGAN nama barangnya', !!RT.tolak && /Kembang 5 kg/.test(RT.tolak), J(RT));
ok('A: pesanan yang sudah ada / form jadi-pesanan tidak disimpan sebagai penawaran', !!susun('Warung Contoh', [bAngsa], { id: '77' }).tolak && !!susun('Warung Contoh', [bAngsa], { dariPenawaran: '1' }).tolak);
// tinjauan B16: pendengar penawaran ditolak server (rules v29 belum terbit / belum dimuat ulang) → nomor tidak bisa dipastikan → simpan ditahan
var RTB = pwSusun(draf('Warung Contoh', [bAngsa]), harga('Warung Contoh'), W, { eceran: harga(''), terbaca: false });
ok('A: daftar penawaran TIDAK terbaca (pendengar ditolak server) → simpan ditolak, kabar menyebut rules v29, nomor bisa kembar & muat ulang; terbaca true = jalan', !!RTB.tolak
  && RTB.tolak === PW_KABAR_TAK_TERBACA && /rules v29 belum terbit/.test(RTB.tolak) && /nomornya bisa kembar/.test(RTB.tolak) && /muat ulang/.test(RTB.tolak)
  && !!pwSusun(draf('Warung Contoh', [bAngsa]), harga('Warung Contoh'), W, { terbaca: true }).dokumen, J(RTB));
// tinjauan B16: isian form pesanan tidak hilang diam-diam — jadwal rutin ditolak beralasan; tanggal kirim & No. PO ikut (diperiksa seperti pesanan)
var RJ = susun('Warung Contoh', [bAngsa], { jadwal: { nyala: true, ulang: 'mingguan', hari: 1, tanggalBulan: '' } });
ok('A: centang "ulangi sebagai order rutin" → penawaran DITOLAK dengan alasannya (dulu jadwalnya hilang diam-diam); jadwal mati = jalan', !!RJ.tolak && /order rutin/.test(RJ.tolak)
  && !!susun('Warung Contoh', [bAngsa], { jadwal: { nyala: false } }).dokumen, J(RJ));
var RK0 = susun('Warung Contoh', [bAngsa], { tanggalKirim: '2026-11-20', noPO: 'PO-CONTOH-7' }); var PK0 = RK0.dokumen ? RK0.dokumen[0].data : {};
ok('A: tanggal kirim & No. PO IKUT penawaran (dulu hilang) dan disebut di kabarnya', PK0.tanggalKirim === '2026-11-20' && PK0.noPO === 'PO-CONTOH-7' && /rencana kirim 20 Nov 2026/.test(RK0.patch.kabar)
  && /PO PO-CONTOH-7/.test(RK0.patch.kabar) && susun('Warung Contoh', [bAngsa]).dokumen[0].data.tanggalKirim === '' && susun('Warung Contoh', [bAngsa]).dokumen[0].data.noPO === '', J(RK0));
ok('A: tanggal kirim lewat / rusak dan No. PO kepanjangan ditolak seperti pesanan', /sudah lewat/.test(susun('Warung Contoh', [bAngsa], { tanggalKirim: '2026-11-17' }).tolak || '')
  && /tidak terbaca/.test(susun('Warung Contoh', [bAngsa], { tanggalKirim: '2026-13-40' }).tolak || '') && /paling panjang/.test(susun('Warung Contoh', [bAngsa], { noPO: new Array(40).join('X') }).tolak || '')
  && !!susun('Warung Contoh', [bAngsa], { tanggalKirim: '2026-11-18' }).dokumen);
var WR = pwTeksWa(PK0, KOP).teks, GR = stModelTandaTerima(pwGarisCetak(PK0, KOP, {})), TR = pwTeksCetak(PK0, KOP, {}), WP1 = pwTeksWa(P1, KOP).teks + pwTeksCetak(P1, KOP, {});
ok('A: rencana kirim & No. PO ikut teks WA, gambar cetak & teks cetak; penawaran tanpa keduanya tidak menyebutnya', /\nNo\. PO: PO-CONTOH-7\n/.test(WR) && /\nRencana kirim: 20 Nov 2026\n/.test(WR)
  && GR.bayar.some(function (b) { return b.label === 'Rencana kirim' && b.n === '20 Nov 2026'; }) && GR.bayar.some(function (b) { return b.label === 'No. PO' && b.n === 'PO-CONTOH-7'; })
  && /\nNo\. PO  PO-CONTOH-7\n/.test(TR) && /\nRencana kirim  20 Nov 2026/.test(TR) && !/Rencana kirim|No\. PO/.test(WP1) && !stModelTandaTerima(pwGarisCetak(P1, KOP, {})).bayar.some(function (b) { return /Rencana|PO/.test(b.label); }), WR + '\n---\n' + TR + '\n---\n' + J(GR.bayar));
var DK0 = pwDrafPesanan(PK0).draf || {};
ok('A: penawaran dijadikan pesanan → tanggal kirim & No. PO kembali ke form pesanan', DK0.tanggalKirim === '2026-11-20' && DK0.noPO === 'PO-CONTOH-7' && DK0.dariPenawaran === String(PK0.id), J(DK0));
var RE = susun('Pembeli Contoh', [bAngsa]);
ok('A: pembeli eceran: tingkat null, harga eceran 690.000', RE.dokumen && RE.dokumen[0].data.tingkat === null && RE.dokumen[0].data.baris[0].hargaSatuan === 690000, J(RE.dokumen && RE.dokumen[0].data));
terapkanKeCache(R1.dokumen);
ok('A: nomor berikutnya Q26-TES-0002; perangkat lain Q26-ABC-0001; tahun lain Q27-TES-0001', susun('Warung Contoh', [bAngsa]).dokumen[0].data.nomor === 'Q26-TES-0002'
  && susun('Warung Contoh', [bAngsa], {}, Object.assign({}, W, { kodePerangkat: 'ABC' })).dokumen[0].data.nomor === 'Q26-ABC-0001'
  && susun('Warung Contoh', [bAngsa], {}, Object.assign({}, W, { tanggal: '2027-01-02' })).dokumen[0].data.nomor === 'Q27-TES-0001');
pasok('aturanToko', [Object.assign(JSON.parse(J(SET)), { tingkat: [{ id: 'warung', nama: 'Warung', potKg: 500 }] })]);
ok('A: setelan tingkat berubah (potongan 500/kg) → penawaran lama TETAP 680.000 (dibekukan); penawaran baru 665.000', pwAmbil(P1.id).baris[0].hargaSatuan === 680000 && pwAmbil(P1.id).total === 1573000
  && /× Rp680\.000/.test(pwTeksWa(pwAmbil(P1.id), KOP).teks) && susun('Warung Contoh', [bAngsa]).dokumen[0].data.baris[0].hargaSatuan === 665000, J(susun('Warung Contoh', [bAngsa]).dokumen[0].data.baris));
pasok('aturanToko', [JSON.parse(J(SET))]);

// ---- B · masa berlaku: setelan owner, lewat dihitung saat dibaca
ok('B: bawaan 7 hari → berlaku sampai 25 Nov (dibuat 18 Nov)', pwHariBerlaku() === 7 && P1.berlakuHari === 7 && P1.berlakuSampai === '2026-11-25');
var K0 = pwKeadaan(P1, '2026-11-25'), K1 = pwKeadaan(P1, '2026-11-26');
ok('B: hari terakhir masih berlaku; sehari sesudahnya LEWAT MASA BERLAKU (tidak ditulis ke dokumen)', !K0.lewat && K0.sisaHari === 0 && K0.kode === 'dibuat' && K1.lewat && K1.kode === 'lewat' && K1.label === 'LEWAT MASA BERLAKU' && pwAmbil(P1.id).status === 'dibuat', J([K0, K1]));
ok('B: penawaran DITERIMA / DITOLAK tidak disebut lewat', !pwKeadaan(Object.assign({}, P1, { status: 'diterima' }), '2026-12-30').lewat && !pwKeadaan(Object.assign({}, P1, { status: 'ditolak' }), '2026-12-30').lewat);
var SA = susunAturPelanggan(Object.assign({}, aturPelanggan(), { kosongKali: '30', berlakuPenawaranHari: '14' }), W);
ok('B: Pelanggan › Atur menyimpan berlakuPenawaranHari 14 (dokumen aturanToko/pelanggan) & kabarnya menyebut', SA.dokumen && SA.dokumen[0].data.id === 'pelanggan' && SA.dokumen[0].data.berlakuPenawaranHari === 14
  && /penawaran berlaku 14 hari/.test(SA.patch.kabar) && aturPelanggan().berlakuPenawaranHari === 7, J(SA.patch || SA));
ok('B: masa berlaku 0 / 61 / bukan angka ditolak; kosong = tetap', ['0', '61', 'x', '2,5'].every(function (v) { return !!susunAturPelanggan(Object.assign({}, aturPelanggan(), { kosongKali: '30', berlakuPenawaranHari: v }), W).tolak; })
  && susunAturPelanggan(Object.assign({}, aturPelanggan(), { kosongKali: '30', berlakuPenawaranHari: '' }), W).dokumen[0].data.berlakuPenawaranHari === 7);
pasok('aturanToko', [JSON.parse(J(SET)), { id: 'pelanggan', berlakuPenawaranHari: 14, hariIngatRutin: 3 }]);
ok('B: setelan dibaca: 14 hari → penawaran baru berlaku sampai 2 Des; pengingat order rutin tetap 3', pwHariBerlaku() === 14 && susun('Warung Contoh', [bAngsa]).dokumen[0].data.berlakuSampai === '2026-12-02' && poHariIngat() === 3);
pasok('aturanToko', [JSON.parse(J(SET)), { id: 'pelanggan', berlakuPenawaranHari: 99 }]);
ok('B: setelan rusak (99) → bawaan 7', pwHariBerlaku() === 7 && poBacaAtur('', '').berlakuPenawaranHari === 7 && poBacaAtur(undefined, '30').berlakuPenawaranHari === 30 && !!poBacaAtur('', '0').tolak);
pasok('aturanToko', [JSON.parse(J(SET))]);

// ---- C · status sah saja
var C1 = pwSusunKirim(pwAmbil(P1.id), 'wa', W); var P1k = C1.dokumen && C1.dokumen[0] ? C1.dokumen[0].data : {};
ok('C: kirim WA pertama → TERKIRIM, riwayat mencatat cara wa', P1k.status === 'terkirim' && P1k.riwayatStatus.length === 2 && P1k.riwayatStatus[1].cara === 'wa' && P1k.riwayatStatus[1].tanggal === W.tanggal, J(C1));
terapkanKeCache(C1.dokumen);
ok('C: kirim / cetak lagi tidak menulis apa pun', pwSusunKirim(pwAmbil(P1.id), 'wa', W).dokumen.length === 0 && pwSusunKirim(pwAmbil(P1.id), 'cetak', W).dokumen.length === 0);
ok('C: TERKIRIM tidak bisa kembali DIBUAT; JADI PESANAN tidak lewat ubah status (harus lewat form pesanan)', !!pwSusunStatus(pwAmbil(P1.id), 'dibuat', W).tolak
  && /form pesanan/.test(pwSusunStatus(pwAmbil(P1.id), 'jadiPesanan', W).tolak || ''), J(pwSusunStatus(pwAmbil(P1.id), 'jadiPesanan', W)));
var C3 = pwSusunStatus(pwAmbil(P1.id), 'diterima', W);
ok('C: TERKIRIM → DITERIMA (riwayat 3), kabar menyuruh jadikan pesanan', C3.dokumen && C3.dokumen[0].data.status === 'diterima' && C3.dokumen[0].data.riwayatStatus.length === 3 && /Jadikan pesanan/.test(C3.patch.kabar), J(C3));
var P1d = C3.dokumen[0].data;
ok('C: DITERIMA tidak bisa jadi DITOLAK; boleh BATAL beralasan', !!pwSusunStatus(P1d, 'ditolak', W).tolak && pwSusunStatus(P1d, 'batal', W, 'salah ketik').dokumen[0].data.alasan === 'salah ketik');
var R2 = susun('Pembeli Contoh', [bKembang(2)]); terapkanKeCache(R2.dokumen); var P2 = R2.dokumen[0].data;
var C4 = pwSusunStatus(P2, 'ditolak', W, 'harga toko lain lebih murah'); var P2t = C4.dokumen[0].data;
ok('C: DIBUAT → DITOLAK beralasan; DITOLAK tidak bisa DITERIMA / BATAL / dikirim WA; cetak arsip tetap boleh (tanpa tulisan)', P2t.status === 'ditolak' && P2t.alasan === 'harga toko lain lebih murah'
  && !!pwSusunStatus(P2t, 'diterima', W).tolak && !!pwSusunStatus(P2t, 'batal', W).tolak && !!pwSusunKirim(P2t, 'wa', W).tolak && !pwSusunKirim(P2t, 'cetak', W).tolak && pwSusunKirim(P2t, 'cetak', W).dokumen.length === 0, J(C4));
var lewatP = Object.assign({}, P1k, { status: 'terkirim' });
ok('C: diterima sesudah lewat masa berlaku boleh, kabarnya mengingatkan harga', /sudah lewat sejak 25 Nov 2026/.test(pwSusunStatus(lewatP, 'diterima', Object.assign({}, W, { tanggal: '2026-11-30' })).patch.kabar));

// ---- D · teks WA & garis cetak berlogo
var WA = pwTeksWa(pwAmbil(P1.id), KOP);
ok('D: teks WA: kop, PENAWARAN HARGA, nomor, untuk, tiap baris "jumlah satuan barang × harga = subtotal", TOTAL, berlaku sampai, catatan', /^\*TOKO CONTOH\*\n/.test(WA.teks) && /\*PENAWARAN HARGA\*/.test(WA.teks)
  && /\nNo\. Q26-TES-0001\n/.test(WA.teks) && /\nUntuk: Warung Contoh\n/.test(WA.teks) && /\n1\. 2 karung Angsa 50 kg × Rp680\.000 = Rp1\.360\.000\n/.test(WA.teks) && /\n2\. 3 kemasan Kembang 5 kg × Rp71\.000 = Rp213\.000\n/.test(WA.teks)
  && /\n\*TOTAL: Rp1\.573\.000\*\n/.test(WA.teks) && /\nBerlaku sampai 25 Nov 2026\n/.test(WA.teks) && /\nCatatan: kirim pagi\n/.test(WA.teks), WA.teks);
ok('D: nomor WA dari kartu pelanggan (0812… → 62812…)', WA.nomor === '6281234567890' && WA.url.indexOf('https://wa.me/6281234567890?text=') === 0 && /kartu pelanggan/.test(WA.tujuan), J([WA.nomor, WA.url.slice(0, 50)]));
var WA2 = pwTeksWa(P2, KOP);
ok('D: tanpa nomor di kartu → wa.me tanpa nomor (WhatsApp menanyakan tujuannya)', WA2.nomor === '' && WA2.url.indexOf('https://wa.me/?text=') === 0 && /belum ada/.test(WA2.tujuan), J(WA2.tujuan));
var G = pwGarisCetak(pwAmbil(P1.id), KOP, { tanggal: W.tanggal, jam: W.jam, oleh: 'Owner' }); var M = stModelTandaTerima(G);
ok('D: garis cetak berbentuk tanda terima (semua baris isi bertanda tt*) → digambar berlogo', stAdaTandaTerima(G) && G.every(function (g) { return g.garis || /^tt[A-Z]/.test(g.jenis || ''); }), J(G.filter(function (g) { return !g.garis && !/^tt/.test(g.jenis || ''); })));
ok('D: model gambar: judul PENAWARAN HARGA, nomor, untuk, 2 barang (subtotal di kolom kanan), TOTAL, berlaku sampai, tanda tangan', M.judul === 'PENAWARAN HARGA' && M.no === 'Q26-TES-0001' && M.dari === 'Warung Contoh' && M.label.dari === 'Untuk'
  && M.barang.length === 2 && M.barang[0].kg === 'Rp1.360.000' && /2 karung × Rp680\.000/.test(M.barang[0].rinci) && M.nilai === 'Rp1.573.000' && M.label.nilai === 'Total'
  && M.bayar.some(function (b) { return b.label === 'Berlaku sampai' && b.n === '25 Nov 2026'; }) && !!M.ttd && M.kopBesar === 'TOKO CONTOH', J(M));
var TC = pwTeksCetak(pwAmbil(P1.id), KOP, { tanggal: W.tanggal, jam: W.jam, oleh: 'Owner' });
ok('D: teks cetak polos (printer gaya teks) memuat nomor, baris, TOTAL, berlaku sampai', /No\.  Q26-TES-0001/.test(TC) && /2 karung x Rp680\.000  Rp1\.360\.000/.test(TC) && /TOTAL  Rp1\.573\.000/.test(TC) && /Berlaku sampai  25 Nov 2026/.test(TC), TC);

// ---- E · jadi pesanan: draf terisi, satu kiriman, sekali saja, owner saja
var DP = pwDrafPesanan(pwAmbil(P1.id)); var Df = DP.draf || {};
ok('E: draf pesanan dari penawaran: nama, alamat, barang, catatan "Harga sesuai penawaran No… (total …)", ikatan dariPenawaran', Df.id === '' && Df.nama === 'Warung Contoh' && Df.alamat === 'Jl. Contoh 1' && Df.baris.length === 2
  && Df.catatan.indexOf('Harga sesuai penawaran No. Q26-TES-0001 (total Rp1.573.000) · kirim pagi') === 0 && Df.dariPenawaran === String(P1.id) && !Df.baris[0].hargaSatuan, J(DP));
var RP0 = poSusunPesanan(Df, W, { harga: harga('Warung Contoh') }); var RS = pwSimpanPesanan(RP0, Df, W, { owner: true });
var PSd = RS.dokumen ? dok(RS, 'pesanan')[0] : null; var PWd = RS.dokumen ? dok(RS, 'penawaran')[0] : null;
ok('E: SATU kiriman = pesanan (dipesan) + penawaran JADI PESANAN (pesananId = id pesanan)', RS.dokumen && RS.dokumen.length === 2 && PSd.status === 'dipesan' && PWd.status === 'jadiPesanan' && PWd.pesananId === String(PSd.id)
  && PWd.riwayatStatus.slice(-1)[0].status === 'jadiPesanan' && /JADI PESANAN/.test(RS.patch.kabar), J(RS));
ok('E: akun bukan owner tidak bisa mengikat pesanan ke penawaran', !!pwSimpanPesanan(RP0, Df, W, { owner: false }).tolak && !!pwSimpanPesanan(RP0, Df, W, {}).tolak);
ok('E: form pesanan biasa (tanpa penawaran) lewat apa adanya; pesanan yang ditolak tetap ditolak', pwSimpanPesanan(RP0, poDrafBaru('X'), W, { owner: false }) === RP0
  && !!pwSimpanPesanan(poSusunPesanan(Object.assign({}, Df, { nama: '' }), W, {}), Object.assign({}, Df, { nama: '' }), W, { owner: true }).tolak);
terapkanKeCache(RS.dokumen);
ok('E: sesudah tersimpan: penawaran JADI PESANAN, pesanannya ada (catatan menyebut nomor), tidak bisa dijadikan pesanan lagi', pwAmbil(P1.id).status === 'jadiPesanan' && /Q26-TES-0001/.test(poAmbil(PSd.id).catatan)
  && !!pwDrafPesanan(pwAmbil(P1.id)).tolak && !!pwSimpanPesanan(poSusunPesanan(Df, W, { harga: harga('Warung Contoh') }), Df, W, { owner: true }).tolak);
ok('E: penawaran DITOLAK / BATAL tidak bisa dijadikan pesanan', !!pwDrafPesanan(P2t).tolak && !!pwDrafPesanan(Object.assign({}, P2, { status: 'batal' })).tolak && !pwDrafPesanan(P2).tolak);
ok('E: penjaga kiriman: penawaran OWNER SAJA — Penjaga laci & karyawan ditolak, owner boleh', !!kirim(BEN, R2.dokumen).tolak && !!kirim(KRY, R2.dokumen).tolak && !kirim(OWN, R2.dokumen).tolak, J([kirim(BEN, R2.dokumen), kirim(KRY, R2.dokumen)]));
ok('E: pendengar: owner mendengar penawaran, tablet (Penjaga laci & karyawan) tidak', pendengarPeran(OWN).some(function (p) { return p.nama === 'penawaran'; })
  && !pendengarPeran(BEN).some(function (p) { return p.nama === 'penawaran'; }) && !pendengarPeran(KRY).some(function (p) { return p.nama === 'penawaran'; }));

// ---- F · daftar aktif / lalu & rekap
pasok('penawaran', []);
var buat = function (nama, tgl, jam, status) { var w = Object.assign({}, W, { tanggal: tgl, jam: jam }); var r = susun(nama, [bKembang(1)], {}, w); var d = r.dokumen[0].data; if (status) d = Object.assign({}, d, { status: status }); terapkanKeCache([{ koleksi: 'penawaran', data: d }]); return d; };
var F1 = buat('Warung Contoh', '2026-11-10', '09:00', 'jadiPesanan'), F2 = buat('Warung Contoh', '2026-11-17', '08:00', 'terkirim'), F3 = buat('Pembeli Contoh', '2026-11-01', '10:00', ''), F4 = buat('Pembeli Contoh', '2026-11-12', '11:00', 'ditolak');
var F5 = buat('Agen Contoh', '2026-11-15', '12:00', 'batal'), F6 = buat('Warung Contoh', '2026-09-01', '12:00', 'jadiPesanan');
var AK1 = pwAktif('2026-11-18'), LL = pwLalu('2026-11-18');
ok('F: aktif = dibuat / terkirim / diterima, terbaru dulu (17 Nov, lalu 1 Nov yang lewat masa berlaku)', J(AK1.map(function (x) { return x.nomor; })) === J([F2.nomor, F3.nomor]) && AK1[1].keadaan.lewat && !AK1[0].keadaan.lewat, J(AK1.map(function (x) { return [x.nomor, x.tanggal, x.keadaan]; })));
ok('F: lalu = jadi pesanan / ditolak / batal, terbaru dulu', J(LL.map(function (x) { return x.nomor; })) === J([F5.nomor, F4.nomor, F1.nomor, F6.nomor]), J(LL.map(function (x) { return [x.nomor, x.tanggal]; })));
var RK = pwRekap('2026-10-20', '2026-11-18');
ok('F: rekap 30 hari: 5 penawaran (September tidak ikut), 1 jadi · 1 terkirim · 1 dibuat · 1 ditolak · 1 batal, 1 lewat masa berlaku', RK.n === 5 && RK.per.jadiPesanan === 1 && RK.per.terkirim === 1 && RK.per.dibuat === 1 && RK.per.ditolak === 1 && RK.per.batal === 1 && RK.lewat === 1, J(RK));
ok('F: rasio jadi pesanan = 1 dari 4 (yang batal tidak dihitung); nilai jadi pesanan = total penawaran itu', RK.rasio === 0.25 && RK.nilaiJadi === F1.total && RK.nilai === F1.total + F2.total + F3.total + F4.total + F5.total && F3.total === 72000, J([RK.rasio, RK.nilaiJadi, RK.nilai]));
ok('F: teratas: Warung Contoh (2, 1 jadi), Pembeli Contoh (2, 0 jadi), Agen Contoh (1)', J(RK.teratas.map(function (o) { return [o.nama, o.n, o.nJadi]; })) === J([['Warung Contoh', 2, 1], ['Pembeli Contoh', 2, 0], ['Agen Contoh', 1, 0]]), J(RK.teratas));
var KR = pwKataRekap(RK, 30);
ok('F: kalimat rekap menyebut jumlah, jadi pesanan & persen, teratas', /^30 hari: 5 penawaran /.test(KR) && /1 jadi pesanan \(25 %\)/.test(KR) && /teratas: Warung Contoh 2 \(1 jadi pesanan Rp/.test(KR) && pwKataRekap(pwRekap('2025-01-01', '2025-01-31')) === '', KR);
// ---- G · tinjauan B16: catatan penawaran panjang + awalan "Harga sesuai penawaran No. …" melebihi catatan pesanan → terpotong; layar menyebutnya (bukan diam)
var CTP = 'antar lewat gang belakang pasar, hubungi penjaga gudang dulu, minta tanda terima rangkap dua ya';
var RCT = susun('Agen Catatan', [bAngsa], { catatan: CTP }); terapkanKeCache(RCT.dokumen); var DCT = pwDrafPesanan(RCT.dokumen[0].data).draf || {};
var RPD = susun('Agen Pendek', [bAngsa], { catatan: 'kirim pagi' }); terapkanKeCache(RPD.dokumen); var DPD = pwDrafPesanan(RPD.dokumen[0].data).draf || {};
ok('G: catatan penawaran yang tidak muat utuh di catatan pesanan disebut utuh (pwCatatanTakMuat); sudah utuh / catatan pendek / bukan dari penawaran = kosong', CTP.length <= 120
  && DCT.catatan.length <= PO_CATATAN_MAKS && DCT.catatan.indexOf(CTP) < 0 && pwCatatanTakMuat(DCT) === CTP && pwCatatanTakMuat(Object.assign({}, DCT, { catatan: CTP })) === ''
  && DPD.catatan.indexOf('kirim pagi') > 0 && pwCatatanTakMuat(DPD) === '' && pwCatatanTakMuat(poDrafBaru('Agen Catatan')) === '' && pwCatatanTakMuat(Object.assign({}, DCT, { dariPenawaran: '' })) === '', J([DCT, DPD]));
// ---- H · B16-4 (betulkan): jadwal rutin yang dipasang waktu penawaran dijadikan pesanan TIDAK membawa "Harga sesuai penawaran No. … (total …)" — hanya
// pesanan pertama. Dulu catatan itu ikut ke SETIAP pesanan dari jadwal (poDrafDariJadwal), lama sesudah masa berlaku penawaran lewat.
var MGG = { nyala: true, ulang: 'mingguan', hari: 1, tanggalBulan: '' }; var NPD = RPD.dokumen[0].data.nomor;
var DJW = Object.assign({}, DPD, { jadwal: MGG }); var RJW = pwSimpanPesanan(poSusunPesanan(DJW, W, { harga: harga('Agen Pendek') }), DJW, W, { owner: true });
var JWd = RJW.dokumen ? dok(RJW, 'orderRutin')[0] || {} : {}, PSj = RJW.dokumen ? dok(RJW, 'pesanan')[0] || {} : {};
ok('H: penawaran jadi pesanan + jadwal rutin → SATU kiriman pesanan, orderRutin, penawaran; catatan PESANAN pertama tetap menyebut harga penawaran; catatan JADWAL tanpa awalan itu (catatan penawaran "kirim pagi" tetap ikut); kabar menyebutnya',
  RJW.dokumen && J(RJW.dokumen.map(function (x) { return x.koleksi; })) === '["pesanan","orderRutin","penawaran"]' && String(PSj.catatan).indexOf('Harga sesuai penawaran No. ' + NPD + ' (total ') === 0
  && JWd.catatan === 'kirim pagi' && RJW.jadwal && RJW.jadwal.catatan === 'kirim pagi' && /Jadwal rutinnya tidak membawa catatan harga penawaran/.test(RJW.patch.kabar),
  J([RJW.dokumen && RJW.dokumen.map(function (x) { return x.koleksi; }), PSj.catatan, JWd.catatan, RJW.jadwal && RJW.jadwal.catatan, RJW.patch && RJW.patch.kabar]));
var DJ1 = poDrafDariJadwal(JWd, '2027-01-04');
ok('H: pesanan berikut dari jadwal itu (4 Jan 2027, penawaran sudah lewat) tidak menyebut harga penawaran', DJ1.catatan === 'kirim pagi' && !/penawaran/.test(DJ1.catatan), J(DJ1));
var RTC = susun('Agen Polos', [bAngsa]); terapkanKeCache(RTC.dokumen); var DTC = Object.assign({}, pwDrafPesanan(RTC.dokumen[0].data).draf, { jadwal: MGG });
var RJ2 = pwSimpanPesanan(poSusunPesanan(DTC, W, { harga: harga('Agen Polos') }), DTC, W, { owner: true }); var JW2 = RJ2.dokumen ? dok(RJ2, 'orderRutin')[0] || {} : {};
var DTU = Object.assign({}, DTC, { catatan: 'lewat belakang · ' + DTC.catatan + ' · telepon dulu' }); var RJ3 = pwSimpanPesanan(poSusunPesanan(DTU, W, { harga: harga('Agen Polos') }), DTU, W, { owner: true });
var DTE = Object.assign({}, DTC, { catatan: 'harga ikut nota' }); var RJ4 = pwSimpanPesanan(poSusunPesanan(DTE, W, { harga: harga('Agen Polos') }), DTE, W, { owner: true });
var RJ5 = pwSimpanPesanan(poSusunPesanan(Object.assign({}, DTC, { jadwal: null }), W, { harga: harga('Agen Polos') }), Object.assign({}, DTC, { jadwal: null }), W, { owner: true });
ok('H: penawaran tanpa catatan → catatan jadwal kosong; awalan di tengah catatan yang diketik owner dibuang rapi; catatan yang diganti owner tetap; tanpa jadwal = tanpa kalimat jadwal',
  JW2.catatan === '' && dok(RJ2, 'pesanan')[0].catatan === DTC.catatan && dok(RJ3, 'orderRutin')[0].catatan === 'lewat belakang · telepon dulu' && dok(RJ4, 'orderRutin')[0].catatan === 'harga ikut nota'
  && !/Jadwal rutinnya/.test(RJ4.patch.kabar) && !/Jadwal rutinnya/.test(RJ5.patch.kabar) && !dok(RJ5, 'orderRutin').length, J([JW2, RJ3.dokumen, RJ4.dokumen]));
// ---- I · B2 × B16 (betulkan, tinjauan gabungan 8 Des): pelanggan yang namanya DIGANTI owner (nama tampil) diketik dengan nama BARUNYA di form pesanan. Dulu
// pesanannya tercatat atas nama tercatat (poSusunPesanan memakai ntSimpan) tetapi penawarannya atas nama ketikan: tanpa tingkat, harga eceran, rekap per
// pelanggan terbelah, nomor WA kartu tidak ketemu; teks WA / cetak / kartu menyebut nama tercatat lama.
pasok('penawaran', []); var PC0 = JSON.parse(J(ambilPelangganCatatan()));
var GN = susunGantiNama(KINI, 'warung contoh', 'Toko Contoh Baru', W); terapkanKeCache(GN.dokumen || []);
var hargaForm = function (nama) { return harga(ntSimpan(nama)); };   // = pesanan-panel hargaDraf: nama yang diketik → nama tercatat (layar diuji di bagian LAYAR)
var RN = pwSusun(draf('Toko Contoh Baru', [bAngsa]), hargaForm('Toko Contoh Baru'), W, { eceran: harga('') }); var PN = RN.dokumen ? RN.dokumen[0].data : {};
ok('I: nama TAMPIL diketik → penawaran dicatat atas nama TERCATAT, tingkat Warung, harga Warung 680.000 (bukan eceran 690.000); kabar menyebut nama tampil', !GN.tolak
  && ntTampil('Warung Contoh') === 'Toko Contoh Baru' && PN.namaPelanggan === 'Warung Contoh' && J(PN.tingkat) === '{"id":"warung","nama":"Warung"}' && PN.baris && PN.baris[0].hargaSatuan === 680000
  && PN.baris[0].hargaEceranSatuan === 690000 && /untuk Toko Contoh Baru dicatat/.test(RN.patch.kabar) && /\(harga Warung\)/.test(RN.patch.kabar), J([GN.tolak, PN, RN.patch]));
var PSN0 = poSusunPesanan(draf('Toko Contoh Baru', [bAngsa]), W, { harga: hargaForm('Toko Contoh Baru') }); var psn0 = PSN0.dokumen ? dok(PSN0, 'pesanan')[0] : {};
ok('I: penawaran & pesanan dari form yang sama = orang yang sama (nama tercatat), perkiraan pesanan = harga Warung', psn0.namaPelanggan === PN.namaPelanggan && psn0.nilaiPerkiraan === PN.total, J([psn0, PN.total]));
terapkanKeCache(RN.dokumen);
var WN = pwTeksWa(PN, KOP), MN = stModelTandaTerima(pwGarisCetak(PN, KOP, {})), TN = pwTeksCetak(PN, KOP, {});
ok('I: teks WA, gambar cetak & teks cetak menyebut nama TAMPIL; nomor WA dari kartu orang itu', /\nUntuk: Toko Contoh Baru\n/.test(WN.teks) && WN.nomor === '6281234567890' && MN.dari === 'Toko Contoh Baru'
  && /\nUntuk  Toko Contoh Baru\n/.test(TN) && !/Warung Contoh/.test(WN.teks + TN) && pwKontak('Toko Contoh Baru').nomor === '6281234567890', WN.teks + '\n---\n' + TN + '\n---\n' + J(MN.dari));
var KN = pwAktif(W.tanggal), KS = pwSusunStatus(pwAmbil(PN.id), 'terkirim', W);
ok('I: kartu penawaran & kabar ubah status menyebut nama TAMPIL', KN.length === 1 && KN[0].nama === 'Toko Contoh Baru' && /\(Toko Contoh Baru\) ditandai TERKIRIM/.test(KS.patch.kabar), J([KN, KS.patch]));
terapkanKeCache([{ koleksi: 'penawaran', data: Object.assign({}, PN, { id: 'pw-terlanjur-tampil', nomor: 'Q26-TES-0099', namaPelanggan: 'Toko Contoh Baru' }) }]);
var RKN = pwRekap('2026-11-01', '2026-11-30');
ok('I: rekap: penawaran atas nama tercatat & yang terlanjur bernama tampil = SATU orang bernama tampil', RKN.teratas.length === 1 && RKN.teratas[0].nama === 'Toko Contoh Baru' && RKN.teratas[0].n === 2, J(RKN.teratas));
var DN = pwDrafPesanan(pwAmbil(PN.id)).draf || {}; var PSN = poSusunPesanan(DN, W, { harga: hargaForm(DN.nama) }); var psn = PSN.dokumen ? dok(PSN, 'pesanan')[0] : {};
ok('I: jadikan pesanan: form menyebut nama TAMPIL, pesanannya tercatat atas nama tercatat (orang yang sama)', DN.nama === 'Toko Contoh Baru' && psn.namaPelanggan === 'Warung Contoh', J([DN.nama, psn]));
pasok('pelangganCatatan', PC0);
// ---- J · B16 × PBP-2 SATUKAN / HAPUS NAMA (betulkan, tinjauan gabungan 8 Des): dulu SATUKAN tidak mengenal koleksi penawaran — penawaran nama lama tetap atas
// nama lama padahal kalimatnya "semua … pindah", dan penawaran itu bila dijadikan pesanan menghidupkan lagi orang yang sudah dilebur (kartunya sudah dihapus,
// bonnya ditolak kasir karena belum dikenali). HAPUS NAMA memeriksa pesanan tetapi tidak penawaran.
pasok('penawaran', []); var PC1 = JSON.parse(J(ambilPelangganCatatan()));
var orangAda = function (k) { return semuaOrang(KINI).some(function (o) { return o.kunci === k; }); };
var RJa = susun('Pembeli Contoh', [bAngsa]); terapkanKeCache(RJa.dokumen); var pjA = RJa.dokumen[0].data;
var pjB = Object.assign({}, susun('Pembeli Contoh', [bKembang(1)]).dokumen[0].data, { status: 'batal' }); terapkanKeCache([{ koleksi: 'penawaran', data: pjB }]);
var RGb = rincianGabung(KINI, 'warung contoh', 'pembeli contoh');
ok('J: rincian SATUKAN menghitung 2 penawaran nama lama (aktif & batal) dan menyebutnya', !RGb.tolak && RGb.penawaran && RGb.penawaran.length === 2 && /2 penawaran harga ikut atas nama "Warung Contoh"/.test(RGb.arti || ''), J(RGb.tolak || RGb.arti));
var GG = susunGabung(KINI, 'warung contoh', 'pembeli contoh', W); var gPw = (GG.dokumen || []).filter(function (x) { return x.koleksi === 'penawaran'; }).map(function (x) { return x.data; });
ok('J: SATUKAN menulis ulang kedua penawaran atas nama yang dipakai — status, nomor & harga beku tetap', !GG.tolak && gPw.length === 2 && gPw.every(function (q) { return q.namaPelanggan === 'Warung Contoh'; })
  && J(gPw.map(function (q) { return [q.id, q.status, q.nomor, q.total]; }).sort()) === J([[pjA.id, pjA.status, pjA.nomor, pjA.total], [pjB.id, pjB.status, pjB.nomor, pjB.total]].sort()), J(GG.tolak || gPw));
terapkanKeCache(GG.dokumen || []); terapkanKeCache((GG.hapus || []).map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));
var DJb = pwDrafPesanan(pwAmbil(pjA.id)).draf || {}; var PSJ = poSusunPesanan(DJb, W, {}); var psj = PSJ.dokumen ? dok(PSJ, 'pesanan')[0] : {};
ok('J: sesudah SATUKAN penawaran lama dijadikan pesanan → pesanan atas nama yang dipakai; nama yang dilebur tidak hidup lagi', pwAmbil(pjA.id).namaPelanggan === 'Warung Contoh' && DJb.nama === 'Warung Contoh'
  && psj.namaPelanggan === 'Warung Contoh' && !orangAda('pembeli contoh') && orangAda('warung contoh'), J([pwAmbil(pjA.id).namaPelanggan, DJb.nama, psj.namaPelanggan, orangAda('pembeli contoh')]));
pasok('penawaran', []); pasok('pelangganCatatan', PC1.concat([{ id: 'salah ketik contoh', nama: 'Salah Ketik Contoh', catatan: '' }]));
var RH0 = rincianHapusNama(KINI, 'salah ketik contoh');
var RHp = susun('Salah Ketik Contoh', [bAngsa]); terapkanKeCache(RHp.dokumen); var pjH = RHp.dokumen[0].data; var RH1 = rincianHapusNama(KINI, 'salah ketik contoh');
ok('J: HAPUS NAMA DITOLAK selama penawarannya masih berjalan (bisa dijadikan pesanan → nama hidup lagi) dan menyebut jalan keluarnya; tanpa penawaran boleh', !RH0.tolak
  && /1 penawaran harga yang masih berjalan/.test(RH1.tolak || '') && /tandai ditolak \/ batal dulu/.test(RH1.tolak || ''), J([RH0.tolak, RH1.tolak]));
terapkanKeCache(pwSusunStatus(pwAmbil(pjH.id), 'batal', W, 'salah ketik').dokumen);
var RH2 = rincianHapusNama(KINI, 'salah ketik contoh'); var SH2 = susunHapusNama(KINI, 'salah ketik contoh', W, true);
ok('J: penawaran sudah BATAL → HAPUS NAMA boleh (bukan jalan buntu); kalimatnya menyebut penawaran lalu tetap jadi jejak; penawaran tidak ditulis', !RH2.tolak && !SH2.tolak
  && /1 penawaran lalu tetap menyebut nama ini/.test(RH2.arti || '') && !(SH2.dokumen || []).some(function (x) { return x.koleksi === 'penawaran'; }), J([RH2.tolak, RH2.arti, SH2.tolak]));
pasok('pelangganCatatan', PC1); pasok('penawaran', []);
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""

SIAP_LAYAR = uji_ketuk_ganda.SKENARIO.split('// ================= STOK (owner) =================')[0]
SKENARIO_LAYAR = r"""
// ================= JUAL › lembar Pesanan › Penawaran (B16, owner saja) =================
var PWL = __E['baru/js/layar/penawaran-logika.js'], JL = __E['baru/js/layar/jual-logika.js'];
D.pasok('penawaran', []); D.pasok('pesanan', []);
var JX = pasangLayar('jual', 'pasangLayarJual'); var A = JX.a.__aksi;
var html = function () { return String(JX.a.__html || ''); };
// isi satu kartu penawaran (sampai kartu berikutnya) — supaya kabar di pita atas tidak ikut terbaca sebagai isi kartu
var kartuPw = function (id) { var t = html(); var i = t.indexOf('data-k="pw-' + id + '"'); if (i < 0) return ''; var j = t.indexOf('class="ps-kartu', i); return t.slice(i, j < 0 ? t.length : j); };
var WA = [], WA_TAHAN = false; window.open = function (u) { WA.push(String(u)); return WA_TAHAN ? null : {}; };   // null = jendela ditahan peramban
var drafBaru = function (nama) { A.psBaru(); A.psKetik(nama, { dataset: { kolom: 'nama' } }); var c = JL.susunRak(JX.s()).karung.filter(function (x) { return x.kunci === 'Kumala'; })[0];
  A.psPilihChip({ jalur: 'karung', kunci: c.kunci, berat: String(c.berat) }); A.psJumlah('2'); A.psTambah(); __tuntas(); };
var P = null;
(function () {
  AKUN = OWNER; JX.setel({ lembar: 'pesanan' });
  ok('owner: lembar Pesanan menggambar bagian Penawaran (masih kosong)', /data-k="pw-label"/.test(html()) && /Belum ada penawaran aktif/.test(html()), html().slice(0, 200));
  baru(); drafBaru('Pembeli Contoh');
  ok('owner: form pesanan baru punya tombol "simpan sebagai penawaran" & keterangan masa berlaku', /data-aksi="pwSimpan"/.test(html()) && /berlaku 7 hari/.test(html()), JX.s().kabar);
  var t0 = ditahan(JX.a); klik(JX.a, 'pwSimpan'); klik(JX.a, 'pwSimpan'); var n1 = kiriman('penawaran'), t1 = ditahan(JX.a) - t0; maju(1500);
  P = D.cacheMentah('penawaran')[0] || {};
  ok('owner: SIMPAN SEBAGAI PENAWARAN diketuk dua kali → SATU penawaran DIBUAT berharga beku, form tertutup, kartunya tampil', n1 === 1 && t1 === 1 && P.status === 'dibuat' && P.baris && P.baris[0].hargaSatuan > 0
    && P.total === P.baris[0].subtotal && JX.s().psDraf === null && html().indexOf('data-k="pw-' + P.id + '"') >= 0 && /Penawaran No\. /.test(JX.s().kabar), [n1, t1, P, JX.s().kabar]);
  // tinjauan B16: peramban menahan jendela WhatsApp (window.open → null) → TIDAK ditandai terkirim, kabar jujur
  baru(); WA_TAHAN = true; klik(JX.a, 'pwKirimWa', { id: String(P.id) }); maju(1500); WA_TAHAN = false;
  ok('owner: WhatsApp DITAHAN peramban → penawaran TETAP dibuat (tidak ditandai terkirim), tanpa tulisan, kabar menyebut ditahan', WA.length === 1 && TULISAN.length === 0
    && PWL.pwAmbil(P.id).status === 'dibuat' && /ditahan peramban/.test(JX.s().kabar) && /BELUM ditandai terkirim/.test(JX.s().kabar) && JX.s().kabarAwas === true, [WA.length, TULISAN.length, PWL.pwAmbil(P.id).status, JX.s().kabar]);
  WA = [];
  baru(); klik(JX.a, 'pwKirimWa', { id: String(P.id) }); maju(1500);
  ok('owner: kirim WA membuka wa.me berisi PENAWARAN HARGA (tanpa nomor: kartu belum punya) & menandai TERKIRIM sekali', WA.length === 1 && WA[0].indexOf('https://wa.me/?text=') === 0
    && decodeURIComponent(WA[0]).indexOf('*PENAWARAN HARGA*') >= 0 && kiriman('penawaran') === 1 && PWL.pwAmbil(P.id).status === 'terkirim', [WA, kiriman('penawaran'), JX.s().kabar]);
  baru(); klik(JX.a, 'pwKirimWa', { id: String(P.id) }); maju(1500);
  ok('owner: kirim WA lagi → WhatsApp dibuka lagi, TIDAK ada tulisan', WA.length === 2 && TULISAN.length === 0, [WA.length, TULISAN.length]);
  // B16-1 (betulkan): WhatsApp ditahan untuk penawaran yang SUDAH terkirim — tidak ada yang akan ditandai, jadi kabar tidak boleh berkata "BELUM ditandai terkirim"
  baru(); WA_TAHAN = true; klik(JX.a, 'pwKirimWa', { id: String(P.id) }); maju(1500); WA_TAHAN = false;
  ok('owner: WhatsApp DITAHAN untuk penawaran yang SUDAH terkirim → kabar menyebut ditahan & izinkan jendela, TIDAK "BELUM ditandai terkirim"; status tetap terkirim, tanpa tulisan', WA.length === 3
    && TULISAN.length === 0 && PWL.pwAmbil(P.id).status === 'terkirim' && /^WhatsApp ditahan peramban — izinkan jendela baru/.test(JX.s().kabar) && !/BELUM ditandai terkirim/.test(JX.s().kabar)
    && JX.s().kabarAwas === true, [WA.length, TULISAN.length, PWL.pwAmbil(P.id).status, JX.s().kabar]);
  baru(); klik(JX.a, 'pwTerima', { id: String(P.id) }); maju(1500); var Df = JX.s().psDraf || {};
  ok('owner: "diterima → jadikan pesanan" menandai DITERIMA & membuka form pesanan terisi (tanpa tombol penawaran)', PWL.pwAmbil(P.id).status === 'diterima' && Df.dariPenawaran === String(P.id)
    && /Harga sesuai penawaran No\. /.test(Df.catatan) && /Pesanan dari penawaran No\. /.test(html()) && !/data-aksi="pwSimpan"/.test(html()), [PWL.pwAmbil(P.id).status, Df]);
  baru(); var t2 = ditahan(JX.a); klik(JX.a, 'psSimpan'); klik(JX.a, 'psSimpan'); var n2 = TULISAN.length, t3 = ditahan(JX.a) - t2; maju(1500);
  var isi = TULISAN[0] ? TULISAN[0].dok.map(function (d) { return d.koleksi; }) : [];
  ok('owner: CATAT PESANAN dari penawaran diketuk dua kali → SATU kiriman berisi pesanan + penawaran JADI PESANAN', n2 === 1 && t3 === 1 && J(isi) === '["pesanan","penawaran"]'
    && PWL.pwAmbil(P.id).status === 'jadiPesanan' && JX.s().psDraf === null, [n2, t3, isi, JX.s().kabar]);
})();
(function () {   // ditolak: dua ketukan (buka alasan, lalu TANDAI DITOLAK), alasan ikut
  AKUN = OWNER; baru(); drafBaru('Pembeli Kedua'); klik(JX.a, 'pwSimpan'); maju(1500);
  var Q = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Pembeli Kedua'; })[0] || {};
  baru(); klik(JX.a, 'pwTolakBuka', { id: String(Q.id) }); __tuntas(); var buka = /data-k="pw-form-tolak"/.test(html()), n0 = TULISAN.length;
  A.psAlasan('harga toko lain lebih murah'); __tuntas(); klik(JX.a, 'pwStatusSimpan'); maju(1500);
  ok('owner: ditolak = dua ketukan (form alasan, lalu TANDAI DITOLAK) → DITOLAK beralasan, pindah ke penawaran lalu', buka && n0 === 0 && PWL.pwAmbil(Q.id).status === 'ditolak'
    && PWL.pwAmbil(Q.id).alasan === 'harga toko lain lebih murah' && html().indexOf('data-k="pw-' + Q.id + '"') < 0, [buka, n0, PWL.pwAmbil(Q.id)]);
  klik(JX.a, 'pwLaluDaftar'); __tuntas();
  ok('owner: "penawaran lalu" menampilkan yang ditolak & jadi pesanan, dan baris rekap 30 hari', html().indexOf('data-k="pw-' + Q.id + '"') >= 0 && html().indexOf('data-k="pw-' + P.id + '"') >= 0
    && /data-k="pw-rekap"/.test(html()) && /2 penawaran/.test(html()), html().slice(html().indexOf('pw-rekap'), html().indexOf('pw-rekap') + 300));
})();
(function () {   // tinjauan B16: cetak — TERKIRIM hanya sesudah cetakan jalan; ketuk ganda selama mencetak = satu cetakan, satu tulisan
  AKUN = OWNER; var PGK = __E['baru/js/inti/perangkat.js'], PRN = __E['baru/js/inti/printer.js'];
  var asal = { asliAda: PGK.asliAda, jalurCetak: PRN.jalurCetak, susunCetak: PRN.susunCetak, kirimCetak: PRN.kirimCetak }, CETAK = [], GAGAL = '';
  PGK.asliAda = function () { return true; }; PRN.jalurCetak = function () { return Promise.resolve('aplikasi'); };
  PRN.susunCetak = function () { return Promise.resolve({ byte: [1, 2, 3], gaya: 'teks', kertas: 80 }); };
  PRN.kirimCetak = function (byte, j) { CETAK.push(j); var g = GAGAL; return new Promise(function (ok, tolak) { setTimeout(function () { if (g) tolak(new Error(g)); else ok({ jalur: j, byte: 3, perangkat: 'printer contoh', peringatan: '', cadanganDari: '' }); }, 800); }); };
  __sambungSemua();
  baru(); drafBaru('Pembeli Cetak'); klik(JX.a, 'pwSimpan'); maju(1500);
  var Q = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Pembeli Cetak'; })[0] || {};
  baru(); GAGAL = 'kertas habis'; klik(JX.a, 'pwCetak', { id: String(Q.id) }); maju(3000); GAGAL = '';
  ok('owner: cetak di printer GAGAL (kertas habis) → penawaran TETAP dibuat (tidak ditandai terkirim), tanpa tulisan, kabar menyebut gagal & belum terkirim', CETAK.length === 1
    && TULISAN.length === 0 && PWL.pwAmbil(Q.id).status === 'dibuat' && /TIDAK tercetak: kertas habis/.test(JX.s().kabar) && /BELUM ditandai terkirim/.test(JX.s().kabar), [CETAK, TULISAN.length, PWL.pwAmbil(Q.id).status, JX.s().kabar]);
  CETAK = []; baru(); var t0 = ditahan(JX.a); klik(JX.a, 'pwCetak', { id: String(Q.id) }); klik(JX.a, 'pwCetak', { id: String(Q.id) }); var tc = ditahan(JX.a) - t0; maju(3500);
  ok('owner: cetak berhasil diketuk dua kali → SATU cetakan, SATU tulisan TERKIRIM (cara cetak) sesudah tercetak, ketukan kedua ditahan, kabar menyebut tercetak', CETAK.length === 1
    && tc === 1 && kiriman('penawaran') === 1 && PWL.pwAmbil(Q.id).status === 'terkirim' && (PWL.pwAmbil(Q.id).riwayatStatus || []).slice(-1)[0].cara === 'cetak'
    && /tercetak lewat aplikasi tablet/.test(JX.s().kabar) && /TERKIRIM/.test(JX.s().kabar), [CETAK, tc, kiriman('penawaran'), PWL.pwAmbil(Q.id).status, JX.s().kabar]);
  CETAK = []; baru(); klik(JX.a, 'pwCetak', { id: String(Q.id) }); maju(1500);
  ok('owner: cetak ulang penawaran yang sudah terkirim → tercetak, tanpa tulisan', CETAK.length === 1 && TULISAN.length === 0 && /tercetak lewat/.test(JX.s().kabar), [CETAK, TULISAN.length, JX.s().kabar]);
  // B16-2 (betulkan): selama printer jalan, tombol lain di kartu yang sama tetap bisa diketuk (penahan ketukan berkunci pwCetak|id) — TERKIRIM yang disusun
  // saat ketukan cetak dulu ditulis sesudah printer selesai dan MENIMPA status baru itu (ditolak / diterima mundur ke terkirim, riwayat & alasan hilang)
  var rw = function (q) { return J(((PWL.pwAmbil(q.id) || {}).riwayatStatus || []).map(function (x) { return x.status; })); };
  baru(); drafBaru('Pembeli Balapan'); klik(JX.a, 'pwSimpan'); maju(1500);
  var QB = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Pembeli Balapan'; })[0] || {};
  CETAK = []; baru(); klik(JX.a, 'pwCetak', { id: String(QB.id) }); maju(100);
  klik(JX.a, 'pwTolakBuka', { id: String(QB.id) }); __tuntas(); A.psAlasan('harga toko lain lebih murah'); __tuntas(); klik(JX.a, 'pwStatusSimpan'); maju(200);
  var stB = PWL.pwAmbil(QB.id).status; maju(3000); var QBa = PWL.pwAmbil(QB.id) || {};
  ok('owner: cetak lalu DITOLAK sebelum printer selesai → status TETAP ditolak (tidak mundur ke terkirim), alasan & riwayat utuh, hanya tulisan ditolak, kabar tanpa TERKIRIM; cetakannya tetap jalan', CETAK.length === 1
    && stB === 'ditolak' && QBa.status === 'ditolak' && QBa.alasan === 'harga toko lain lebih murah' && rw(QB) === '["dibuat","ditolak"]' && kiriman('penawaran') === 1
    && !/TERKIRIM/.test(JX.s().kabar), [CETAK, stB, QBa.status, QBa.alasan, rw(QB), kiriman('penawaran'), JX.s().kabar]);
  baru(); drafBaru('Pembeli Terima'); klik(JX.a, 'pwSimpan'); maju(1500);
  var QT = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Pembeli Terima'; })[0] || {};
  CETAK = []; baru(); klik(JX.a, 'pwCetak', { id: String(QT.id) }); maju(100); klik(JX.a, 'pwTerima', { id: String(QT.id) }); maju(200);
  var stT = PWL.pwAmbil(QT.id).status; maju(3000); var DfT = JX.s().psDraf || {};
  ok('owner: cetak lalu "diterima → jadikan pesanan" sebelum printer selesai → status TETAP diterima, riwayat utuh, form pesanan tetap terbuka, hanya tulisan diterima', CETAK.length === 1
    && stT === 'diterima' && PWL.pwAmbil(QT.id).status === 'diterima' && rw(QT) === '["dibuat","diterima"]' && DfT.dariPenawaran === String(QT.id) && kiriman('penawaran') === 1 && !/TERKIRIM/.test(JX.s().kabar),
    [CETAK, stT, PWL.pwAmbil(QT.id).status, rw(QT), DfT.dariPenawaran, kiriman('penawaran'), JX.s().kabar]);
  JX.setel({ psDraf: null, kabar: '' });
  PGK.asliAda = asal.asliAda; PRN.jalurCetak = asal.jalurCetak; PRN.susunCetak = asal.susunCetak; PRN.kirimCetak = asal.kirimCetak; __sambungSemua();
  // peramban (HP / Mac owner): dialog cetak yang terbuka = tercetak; halaman tanpa tempat cetak = tidak tercetak, belum terkirim
  baru(); drafBaru('Pembeli Dialog'); klik(JX.a, 'pwSimpan'); maju(1500);
  var Q2 = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Pembeli Dialog'; })[0] || {};
  var cariAsal = document.getElementById, cetakAsal = window.print, PRE = new __El('pre'), DIALOG = 0; window.print = function () { DIALOG += 1; };
  baru(); klik(JX.a, 'pwCetak', { id: String(Q2.id) }); maju(1500);
  ok('owner (peramban): halaman tanpa tempat cetak → TIDAK tercetak, penawaran tetap dibuat, tanpa tulisan', DIALOG === 0 && TULISAN.length === 0 && PWL.pwAmbil(Q2.id).status === 'dibuat'
    && /TIDAK tercetak/.test(JX.s().kabar), [DIALOG, TULISAN.length, JX.s().kabar]);
  document.getElementById = function (id) { return id === 'cetakStruk' ? PRE : null; };
  baru(); klik(JX.a, 'pwCetak', { id: String(Q2.id) }); maju(1500);
  ok('owner (peramban): dialog cetak terbuka → penawaran ditandai TERKIRIM sekali', DIALOG === 1 && kiriman('penawaran') === 1 && PWL.pwAmbil(Q2.id).status === 'terkirim', [DIALOG, kiriman('penawaran'), PWL.pwAmbil(Q2.id).status, JX.s().kabar]);
  document.getElementById = cariAsal; window.print = cetakAsal;
})();
(function () {   // tinjauan B16: tanggal kirim & No. PO dari form ikut penawaran dan kembali ke form pesanan; jadwal rutin ditolak beralasan
  AKUN = OWNER; baru(); drafBaru('Pembeli Rencana'); A.psKetik('2026-09-25', { dataset: { kolom: 'tanggalKirim' } }); A.psKetik('PO-CONTOH-9', { dataset: { kolom: 'noPO' } }); A.psRutin(); __tuntas();
  klik(JX.a, 'pwSimpan'); maju(1500); var jRutin = JX.s().kabar, nRutin = TULISAN.length;
  A.psRutin(); __tuntas(); klik(JX.a, 'pwSimpan'); maju(1500);
  var R = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Pembeli Rencana'; })[0] || {};
  ok('owner: form dengan "ulangi sebagai order rutin" → simpan sebagai penawaran DITOLAK beralasan (tanpa kiriman); jadwal dimatikan → tersimpan', nRutin === 0 && /order rutin/.test(jRutin)
    && R.status === 'dibuat' && R.tanggalKirim === '2026-09-25' && R.noPO === 'PO-CONTOH-9', [nRutin, jRutin, R]);
  JX.setel({ kabar: '' }); var kR = kartuPw(R.id);   // kabar simpan juga menyebut keduanya — yang diperiksa isi KARTU-nya saja
  ok('owner: kartu penawaran menyebut rencana kirim & PO', kR.indexOf('rencana kirim 25 Sep 2026') >= 0 && kR.indexOf('PO PO-CONTOH-9') >= 0 && kartuPw(P.id).indexOf('rencana kirim') < 0, kR);
  baru(); klik(JX.a, 'pwTerima', { id: String(R.id) }); maju(1500); var Df = JX.s().psDraf || {};
  ok('owner: diterima → form pesanan terisi tanggal kirim & PO dari penawaran', Df.tanggalKirim === '2026-09-25' && Df.noPO === 'PO-CONTOH-9' && Df.dariPenawaran === String(R.id), Df);
  JX.setel({ psDraf: null, kabar: '' });
})();
(function () {   // tinjauan B16: catatan penawaran panjang yang tidak muat di catatan pesanan disebut di form (tidak terpotong diam-diam)
  AKUN = OWNER; var CT = 'antar lewat gang belakang pasar, hubungi penjaga gudang dulu, minta tanda terima rangkap dua ya';
  baru(); drafBaru('Pembeli Catatan'); A.psKetik(CT, { dataset: { kolom: 'catatan' } }); __tuntas(); klik(JX.a, 'pwSimpan'); maju(1500);
  var Q = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Pembeli Catatan'; })[0] || {};
  baru(); klik(JX.a, 'pwTerima', { id: String(Q.id) }); maju(1500); var Df = JX.s().psDraf || {}; var t = html(), i = t.indexOf('data-k="ps-f-catatan-pw"');
  ok('owner: form pesanan dari penawaran bercatatan panjang → catatan pesanan terpotong DAN form menyebut catatan penawaran utuh', Q.catatan === CT && !!Df.catatan
    && Df.catatan.indexOf(CT) < 0 && i >= 0 && t.slice(i, i + 400).indexOf(CT) >= 0, [Q.catatan, Df.catatan, i]);
  A.psKetik(CT, { dataset: { kolom: 'catatan' } }); __tuntas();
  ok('owner: catatan pesanan memuat catatan penawaran utuh → peringatannya hilang', !/data-k="ps-f-catatan-pw"/.test(html()), (JX.s().psDraf || {}).catatan);
  JX.setel({ psDraf: null, kabar: '' });
})();
(function () {   // B16-4 (betulkan): jadwal rutin dari form pesanan-dari-penawaran tidak membawa catatan harga penawaran; form menyebutnya sebelum disimpan
  AKUN = OWNER; baru(); drafBaru('Pembeli Rutin'); A.psKetik('kirim pagi', { dataset: { kolom: 'catatan' } }); __tuntas(); klik(JX.a, 'pwSimpan'); maju(1500);
  var Q = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Pembeli Rutin'; })[0] || {};
  klik(JX.a, 'pwJadikan', { id: String(Q.id) }); __tuntas(); A.psRutin(); __tuntas(); var ada = /data-k="ps-f-rutin-penawaran"/.test(html());
  baru(); klik(JX.a, 'psSimpan'); maju(1500);
  var dk = TULISAN[0] ? TULISAN[0].dok : []; var kol = function (k) { return ((dk.filter(function (d) { return d.koleksi === k; })[0] || {}).data) || {}; };
  ok('owner: penawaran dijadikan pesanan + "ulangi sebagai order rutin" → form menyebut jadwal tanpa catatan harga penawaran; SATU kiriman pesanan + jadwal + penawaran; catatan jadwal "kirim pagi" saja, pesanan tetap menyebut harga penawaran',
    ada && TULISAN.length === 1 && J(dk.map(function (d) { return d.koleksi; })) === '["pesanan","orderRutin","penawaran"]' && kol('orderRutin').catatan === 'kirim pagi'
    && /^Harga sesuai penawaran No\. /.test(kol('pesanan').catatan || '') && /Jadwal rutinnya tidak membawa catatan harga penawaran/.test(JX.s().kabar),
    [ada, TULISAN.length, dk.map(function (d) { return d.koleksi; }), kol('orderRutin').catatan, kol('pesanan').catatan, JX.s().kabar]);
  baru(); drafBaru('Pembeli Biasa'); A.psRutin(); __tuntas();
  ok('owner: form pesanan biasa dengan order rutin TIDAK memasang kalimat penawaran', /data-k="ps-f-ulang"/.test(html()) && !/data-k="ps-f-rutin-penawaran"/.test(html()), html().slice(0, 200));
  JX.setel({ psDraf: null, kabar: '' });
})();
(function () {   // tinjauan B16: pendengar penawaran DITOLAK server → bagian Penawaran jujur (bukan "belum ada"), simpan ditahan sebelum menulis
  AKUN = OWNER; opsi.koleksiDitolak = function (n) { return n === 'penawaran'; }; JX.setel({ lembar: 'pesanan', psDraf: null, kabar: '' });
  var hl = html();
  ok('owner: pendengar penawaran ditolak → bagian Penawaran memasang pita "belum terbaca" (rules v29), TANPA "Belum ada penawaran aktif" / kartu / rekap', /data-k="pw-tak-terbaca"/.test(hl)
    && hl.indexOf(PWL.PW_KABAR_TAK_TERBACA) >= 0 && !/Belum ada penawaran aktif/.test(hl) && !/data-k="pw-aktif"/.test(hl) && !/data-k="pw-rekap"/.test(hl) && !/data-k="pw-lalu-daftar"/.test(hl), hl.slice(hl.indexOf('pw-label'), hl.indexOf('pw-label') + 400));
  baru(); drafBaru('Pembeli Tertahan');
  ok('owner: pendengar penawaran ditolak → form pesanan menyebut penawaran belum bisa disimpan', /data-k="ps-f-penawaran-tak-terbaca"/.test(html()) && !/data-k="ps-f-penawaran-ket"/.test(html()), JX.s().kabar);
  klik(JX.a, 'pwSimpan'); maju(1500);
  ok('owner: pendengar penawaran ditolak → simpan sebagai penawaran DITAHAN sebelum menulis (nomor bisa kembar), form tetap', TULISAN.length === 0 && JX.s().kabar === PWL.PW_KABAR_TAK_TERBACA
    && JX.s().kabarAwas === true && !!JX.s().psDraf, [TULISAN.length, JX.s().kabar]);
  opsi.koleksiDitolak = undefined; JX.setel({ psDraf: null, kabar: '' });
  ok('owner: pendengar penawaran terbaca lagi → bagian Penawaran biasa kembali', !/data-k="pw-tak-terbaca"/.test(html()) && /data-k="pw-aktif"/.test(html()));
})();
(function () {   // B2 × B16 (betulkan): pelanggan yang namanya DIGANTI diketik dengan nama BARUNYA — perkiraan pesanan & penawaran = harga tingkat orang itu (hargaDraf → ntSimpan)
  AKUN = OWNER; var atAsal = D.cacheMentah('aturanToko'), pcAsal = D.cacheMentah('pelangganCatatan');
  D.pasok('aturanToko', atAsal.filter(function (x) { return x.id !== 'hargaTingkat'; }).concat([{ id: 'hargaTingkat', tingkat: [{ id: 'warung', nama: 'Warung', potKg: 200 }], barang: {},
    orang: { 'warung tingkat contoh': 'warung' }, khusus: [] }]));
  D.pasok('pelangganCatatan', pcAsal.concat([{ id: 'warung tingkat contoh', nama: 'Warung Tingkat Contoh', namaTampil: 'Toko Tingkat Baru', catatan: '' }]));
  var perkiraan = function (nama) { JX.setel({ psDraf: null, kabar: '' }); drafBaru(nama); var m = /data-k="ps-f-total">perkiraan Rp([\d.]+)/.exec(html()); return m ? Number(m[1].replace(/\./g, '')) : null; };
  var tC = perkiraan('Warung Tingkat Contoh'), tT = perkiraan('Toko Tingkat Baru'), tE = perkiraan('Pembeli Eceran Contoh');
  ok('owner: form pesanan bernama TAMPIL → perkiraan = harga tingkat orang itu (sama dengan nama tercatatnya, di bawah eceran)', tC > 0 && tT === tC && tE > tC, [tC, tT, tE]);
  JX.setel({ psDraf: null, kabar: '' }); baru(); drafBaru('Toko Tingkat Baru'); klik(JX.a, 'pwSimpan'); maju(1500);
  var Q = D.cacheMentah('penawaran').filter(function (x) { return x.namaPelanggan === 'Warung Tingkat Contoh'; })[0] || {};
  ok('owner: simpan sebagai penawaran bernama TAMPIL → tercatat atas nama tercatat, tingkat Warung, total = perkiraan harga Warung; kartunya menyebut nama tampil',
    kiriman('penawaran') === 1 && Q.tingkat && Q.tingkat.id === 'warung' && Q.total === tC && kartuPw(Q.id).indexOf('Toko Tingkat Baru') >= 0 && kartuPw(Q.id).indexOf('Warung Tingkat Contoh') < 0,
    [kiriman('penawaran'), Q, kartuPw(Q.id).slice(0, 300)]);
  D.pasok('aturanToko', atAsal); D.pasok('pelangganCatatan', pcAsal); JX.setel({ psDraf: null, kabar: '' });
})();
(function () {   // server menolak (rules v29 belum terbit) → kabar jujur
  AKUN = OWNER; var asal = PENULIS.tulis; PENULIS.tulis = function () { TULISAN.push({ dok: [], hapus: [] }); return Promise.resolve({ gagal: true, pesan: 'FirebaseError: Missing or insufficient permissions (permission-denied)' }); };
  baru(); drafBaru('Pembeli Ketiga'); klik(JX.a, 'pwSimpan'); maju(1500); PENULIS.tulis = asal;
  ok('owner: simpan penawaran DITOLAK server (rules v29 belum terbit) → kabar menyebut "rules v29 belum terbit", formnya tetap', /^DITOLAK: .*rules v29 belum terbit/.test(JX.s().kabar) && !!JX.s().psDraf, JX.s().kabar);
  JX.setel({ psDraf: null, kabar: '' });
})();
(function () {   // tablet (Penjaga laci): tanpa tombol & bagian; penangan menolak sebelum menyusun
  AKUN = TABLET; JX.setel({ lembar: 'pesanan', psDraf: null, kabar: '' }); baru(); drafBaru('Pembeli Tablet');
  ok('tablet: form pesanan TANPA tombol penawaran; lembar TANPA bagian Penawaran', !/data-aksi="pwSimpan"/.test(html()) && !/data-k="pw-label"/.test(html()) && !!JX.s().psDraf, html().slice(0, 200));
  A.pwSimpan(); A.pwKirimWa({ id: String(P.id) }); A.pwTerima({ id: String(P.id) }); __tuntas(); maju(1500);
  ok('tablet: penangan penawaran menolak sebelum menyusun — tidak ada kiriman, kabar "owner saja"', TULISAN.length === 0 && /owner saja/.test(JX.s().kabar), [TULISAN.length, JX.s().kabar]);
  AKUN = OWNER; JX.setel({ psDraf: null, kabar: '' });
})();
print('@@HASIL@@' + J(H));
"""


def jalan_layar(ganti=None):
    js, peta, urut = modul_es.bundel(['baru/js/layar/jual.js'], ULM.LINGKUNGAN, ganti)
    kode = js + '\nvar CAD = ' + json.dumps(ULM.kotak()) + ';\nvar JAM = ' + json.dumps(ULM.JAM) + ';\nvar TITIK = ' + json.dumps(ULM.TITIK_KOTAK) + ';\n' + SIAP_LAYAR + SKENARIO_LAYAR
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(kode); p = f.name
    try: r = subprocess.run([ULM.JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=600)
    finally: os.unlink(p)
    out = r.stdout or ''; i = out.find('@@HASIL@@')
    if i < 0: return 0, ['LAYAR JSC JATUH (%s): %s' % (r.returncode, (r.stderr or out)[-900:])]
    H = json.loads(out[i + 9:].strip().split('\n')[0]); c = H.get('cek', [])
    return sum(1 for x in c if x['ok']), ['LAYAR ' + x['nama'] + ((' → ' + x['ket']) if x['ket'] else '') for x in c if not x['ok']]


# kerusakan pada layar (pesanan-panel.js) — wajib berbunyi di skenario layar
RUSAK_LAYAR = [
    ('tombol penawaran tampil untuk tablet', PANEL, "${owner() && !d.id && !d.dariJadwal && !d.dariPenawaran ? h`<div class=\"kaca-btn ${d.baris.length && d.nama ? '' : 'redup'}\" data-aksi=\"pwSimpan\"",
     "${!d.id && !d.dariJadwal && !d.dariPenawaran ? h`<div class=\"kaca-btn ${d.baris.length && d.nama ? '' : 'redup'}\" data-aksi=\"pwSimpan\""),
    ('bagian Penawaran tampil untuk tablet', PANEL, "${owner() ? gambarPenawaran(s, Hr) : ''}", "${gambarPenawaran(s, Hr)}"),
    ('penangan penawaran tidak menahan tablet', PANEL, "const tahanOwner = () => { if (owner()) return false;", "const tahanOwner = () => { if (true) return false;"),
    ("'return' di pwSimpan dicabut (ketuk ganda = dua penawaran)", PANEL, "if (!d || tahanOwner()) return; return tulis(PW.pwSusun(", "if (!d || tahanOwner()) return; tulis(PW.pwSusun("),
    ('pesanan dari penawaran tidak menandai penawarannya (dua kiriman / tidak sama sekali)', PANEL, "return tulis(PW.pwSimpanPesanan(PO.poSusunPesanan(d, w, { harga: hargaDraf(d) }), d, w, { owner: owner() }),",
     "return tulis(PO.poSusunPesanan(d, w, { harga: hargaDraf(d) }),"),
    ('kirim WA tidak menandai terkirim', PANEL, "if (!r.dokumen.length) return set({ kabar: 'Penawaran No. '", "if (true) return set({ kabar: 'Penawaran No. '"),
    ('WhatsApp ditahan peramban tetap ditandai terkirim (status bohong)', PANEL, "if (!jendela) return set({ kabar: 'WhatsApp ditahan peramban", "if (false) return set({ kabar: 'WhatsApp ditahan peramban"),
    ('kirim WA kembali ke window.open polos (null diabaikan)', PANEL, "const jendela = bukaWa(W.url);", "const jendela = (window.open(W.url, '_blank'), true);"),
    # B16-1 (betulkan): "BELUM ditandai terkirim" hanya bila memang ada yang akan ditandai
    ('WhatsApp ditahan: penawaran yang SUDAH terkirim tetap disebut "BELUM ditandai terkirim" (kabar bohong)', PANEL,
     "(r.dokumen.length ? 'penawaran No. ' + p.nomor + ' BELUM ditandai terkirim. Izinkan' : 'izinkan')", "('penawaran No. ' + p.nomor + ' BELUM ditandai terkirim. Izinkan')"),
    ('WhatsApp ditahan: penawaran yang masih DIBUAT tidak lagi disebut belum ditandai terkirim', PANEL,
     "(r.dokumen.length ? 'penawaran No. ' + p.nomor + ' BELUM ditandai terkirim. Izinkan' : 'izinkan')", "'izinkan'"),
    ('cetak gagal tetap menandai terkirim (status bohong)', PANEL, "if (!hs.ok) return set({ kabar: hs.kabar", "if (false) return set({ kabar: hs.kabar"),
    # B16-2 (betulkan): TERKIRIM disusun ulang dari cache sesudah printer selesai — kontrol mengembalikan susunan basi saat ketukan
    ('cetak menulis susunan basi saat ketukan (ditolak / diterima selama mencetak ditimpa jadi TERKIRIM)', PANEL,
     "const r2 = PW.pwSusunKirim(PW.pwAmbil(id), 'cetak', ctx.waktu());", "const r2 = r;"),
    ('penangan cetak tidak mengembalikan janjinya (ketuk ganda = dua cetakan)', PANEL, "return cetak(PW.pwTeksCetak(p, K, C), 'Penawaran'", "cetak(PW.pwTeksCetak(p, K, C), 'Penawaran'"),
    ('peramban tanpa tempat cetak dianggap tercetak', PANEL, "if (!pre) return Promise.resolve({ ok: false,", "if (!pre) return Promise.resolve({ ok: true,"),
    ('form pesanan dari penawaran diam soal catatan yang terpotong', PANEL, '${PW.pwCatatanTakMuat(d) ? h`<div class="ket awas-teks" data-k="ps-f-catatan-pw">', '${false ? h`<div class="ket awas-teks" data-k="ps-f-catatan-pw">'),
    ('kartu penawaran tidak menyebut rencana kirim & PO', PANEL, "${o.tanggalKirim ? ' · rencana kirim ' + tanggalPendek(o.tanggalKirim) : ''}${o.noPO ? ' · PO ' + o.noPO : ''}", ""),
    ('pendengar ditolak: simpan penawaran tidak ditahan (nomor kembar)', PANEL, "{ eceran: hargaEceran, terbaca: pwTerbaca() }", "{ eceran: hargaEceran }"),
    ('pendengar ditolak: bagian Penawaran tetap berkata "belum ada penawaran"', PANEL, "if (!pwTerbaca()) return h`<div class=\"label\"", "if (false) return h`<div class=\"label\""),
    # B16-4 (betulkan): form pesanan-dari-penawaran dengan order rutin menyebut bahwa jadwal tidak membawa catatan harga penawaran
    ('form diam bahwa jadwal tidak membawa catatan harga penawaran', PANEL, '${d.dariPenawaran ? h`<div class="ket" data-k="ps-f-rutin-penawaran">', '${false ? h`<div class="ket" data-k="ps-f-rutin-penawaran">'),
    # B2 × B16 (betulkan): harga form pesanan & penawaran = harga orang TERCATAT (nama tampil yang diketik → ntSimpan)
    ('harga form pesanan / penawaran memakai nama ketikan apa adanya (nama tampil = eceran)', PANEL, "ctx.hargaBaris(c, b.jumlah, ntSimpan(d.nama))", "ctx.hargaBaris(c, b.jumlah, d.nama)"),
    ('pendengar ditolak tidak dibaca dari ctx', PANEL, "const pwTerbaca = () => !(ctx.ditolak && ctx.ditolak(PW.PW_KOLEKSI));", "const pwTerbaca = () => true;"),
    ('printer gagal dianggap tercetak', PANEL, "return { ok: false, kabar: nama + ' TIDAK tercetak: ' + (e && e.message ? e.message : e), awas: true };",
     "return { ok: true, kabar: nama + ' TIDAK tercetak: ' + (e && e.message ? e.message : e), awas: true };"),
    ('diterima tidak membuka form pesanan', PANEL, "return tulis(PW.pwSusunStatus(p, 'diterima', ctx.waktu()), Object.assign({ psDraf: D.draf, psBuka: null }, formKosong)); },",
     "return tulis(PW.pwSusunStatus(p, 'diterima', ctx.waktu()), { psBuka: null }); },"),
    ('kabar tolak server tidak menyebut rules v29', PANEL, "(pw ? KABAR_PERMISI_PW : KABAR_PERMISI)", "KABAR_PERMISI"),
    ('ditolak langsung tanpa form alasan (satu ketukan)', PANEL, "pwTolakBuka: ({ id }) => { if (tahanOwner()) return; set({ psBuka: { id: String(id), mode: 'pwTolak' }, psAlasan: '', psDraf: null }); },",
     "pwTolakBuka: ({ id }) => { if (tahanOwner()) return; return tulis(PW.pwSusunStatus(PW.pwAmbil(id), 'ditolak', ctx.waktu(), '')); },"),
]

STATIS = [
    ('koleksi penawaran terdaftar, kelas tetap (owner saja, tanpa cap jam server)', 'koleksi', ["{ nama: 'penawaran',           urut: 'id',    cache: 'penawaran', kelas: 'tetap' }"]),
    ('cache penawaran di lapisan data', 'toko', ['export function ambilPenawaran() { return _cache.penawaran || []; }']),
    ('akses.js: penawaran owner saja (cermin rules v29), kalimat tolak menyebut owner', 'akses', ["export const KOLEKSI_OWNER_SAJA = ['penawaran'];", "penawaran: 'membuat & mengubah penawaran harga (owner saja)'"]),
    ('rules v29: satu blok penawaran, owner saja (baca & tulis); berkas uji server ada', 'rules', ['    match /penawaran/{id} {\n      allow read, write: if owner();\n    }', 'ATURAN FIRESTORE v29 FINAL']),
    ('docs/uji-rules-v29.md: wajib owner ★PW1 & ★PW2, staf ditolak', 'dok29', ['| 1 | ★PW1 | owner@ | create `penawaran/pw-uji-1`', '| 2 | ★PW2 | owner@ | get `penawaran/pw-uji-1`', '| ★PW6 | Penjaga laci | get `penawaran/pw-uji-1`']),
    ('layar: panel Pesanan memasang tombol & bagian penawaran owner saja + kabar rules v29', 'panel', ['data-aksi="pwSimpan"', 'data-aksi="pwKirimWa"', 'data-aksi="pwCetak"', 'data-aksi="pwTerima"',
     'data-aksi="pwTolakBuka"', 'data-aksi="pwBatalBuka"', 'data-aksi="pwJadikan"', "${owner() ? gambarPenawaran(s, Hr) : ''}", 'rules v29 belum terbit', 'PW.pwGarisCetak(p, K, C)']),
    ('layar: Pelanggan › Atur punya kotak masa berlaku penawaran', 'pelanggan', ['data-kolom="berlakuPenawaranHari"', 'berlakuPenawaranHari: String(a.berlakuPenawaranHari)']),
    ('modul baru di-modulepreload', 'index', ['<link rel="modulepreload" href="js/layar/penawaran-logika.js">']),
    ('CI menjalankan uji ini', 'pages', ['python3 alat-uji/uji_penawaran.py && python3 alat-uji/uji_penawaran.py --kontrol']),
    ('Pelanggan › Atur menyimpan masa berlaku penawaran', 'pelangganL', ['poBacaAtur(isi.hariIngatRutin, isi.berlakuPenawaranHari)', 'berlakuPenawaranHari: pi.berlakuPenawaranHari, hariIngatRutin: pi.hariIngatRutin },']),
    # tinjauan B16: pendengar yang ditolak server sampai ke panel Pesanan (app.js statusFb.ditolak → jual.js ctx.ditolak → pwTerbaca)
    ('app.js menyerahkan pendengar yang ditolak server ke Jual', 'app', ['koleksiDitolak: (nama) => (statusFb.ditolak || []).indexOf(String(nama)) >= 0,']),
    ('jual.js meneruskan pendengar yang ditolak ke panel Pesanan', 'jual', ['ditolak: (nama) => !!(opsi.koleksiDitolak && opsi.koleksiDitolak(nama)) });']),
]


def akses_bersih(src):
    """penawaran TIDAK di daftar staf mana pun (BACA_STAF, BUAT_STAF, UBAH_STAF, BACA_BEN*, BACA_RUTIN, DOK_*)."""
    import re
    t = src['akses']; kena = []
    for nama in ('BACA_STAF', 'BACA_BEN', 'BACA_BEN_JANJI', 'BACA_BEN_PENGINGAT', 'BACA_RUTIN', 'BACA_UANG'):
        m = re.search(r'export const ' + nama + r' = \[(.*?)\];', t, re.S)
        if m and "'penawaran'" in m.group(1): kena.append(nama)
    for nama in ('BUAT_STAF', 'UBAH_STAF'):
        m = re.search(r'export const ' + nama + r' = \{(.*?)\n?\};', t, re.S)
        if m and re.search(r'\bpenawaran\s*:', m.group(1)): kena.append(nama)
    return kena


RUSAK = [
    ('harga tidak dibekukan per baris', PW, "hargaSatuan: pwBulat(sub / b.jumlah), subtotal: sub,", "subtotal: sub,"),
    ('barang tanpa harga lolos', PW, "if (!(sub > 0)) return { tolak:", "if (false) return { tolak:"),
    ('tingkat pembeli tidak dicatat', PW, "tingkat: T ? { id: String(T.id), nama: String(T.nama) } : null,", "tingkat: null,"),
    ('nomor berulang (nomor lama tidak dibaca)', PW, "if (n.indexOf(aw) === 0) { const u = Number(n.slice(aw.length)); if (Number.isInteger(u) && u > maks) maks = u; }", ""),
    ('nomor tanpa kode perangkat (dua perangkat bentrok)', PW, "'-' + (kode || fkKodePerangkat()) + '-'", "'-'"),
    ('masa berlaku bukan setelan owner', PW, "const hari = pwHariBerlaku();", "const hari = 7;"),
    ('lewat masa berlaku tidak dihitung', PW, "sisaHari !== null && sisaHari < 0;", "false;"),
    ('hari terakhir sudah disebut lewat', PW, "sisaHari !== null && sisaHari < 0;", "sisaHari !== null && sisaHari <= 0;"),
    ('penawaran diterima tetap disebut lewat', PW, "const lewat = (st === 'dibuat' || st === 'terkirim') && sisaHari", "const lewat = sisaHari"),
    ('status mundur (ditolak → diterima)', PW, "ditolak: [], batal: [],", "ditolak: ['diterima', 'batal'], batal: [],"),
    ('jadi pesanan lewat ubah status biasa', PW, "if (status === 'jadiPesanan') return { tolak:", "if (false) return { tolak:"),
    ('kirim ulang menulis lagi', PW, "if (kini !== 'dibuat') return { dokumen: [], patch:", "if (false) return { dokumen: [], patch:"),
    ('WA untuk penawaran yang sudah ditolak', PW, "if (c === 'wa' && PW_AKTIF.indexOf(kini) < 0) return", "if (false) return"),
    ('WA tanpa nomor kartu pelanggan', PW, "return { kontak, nomor: tkWaNomor(kontak.replace(/\\D/g, '')) };", "return { kontak, nomor: '' };"),
    ('teks WA tanpa total', PW, "g.push(''); g.push('*TOTAL: ' + RP(p.total) + '*');", "g.push('');"),
    ('cetak tanpa bentuk tanda terima (logo hilang)', PW, "{ jenis: 'ttBarang', nilai: { nama, rinci, kg: RP(b.subtotal) } }", "{ jenis: 'barang' }"),
    ('jadi pesanan tidak sekiriman', PW, "dokumen: dokumen.concat([{ koleksi: PW_KOLEKSI, data }]),", "dokumen,"),
    ('penawaran jadi pesanan dua kali', PW, "if (PW_BISA_PESANAN.indexOf(st) < 0) return { tolak: 'Penawaran ' + p.nomor", "if (false) return { tolak: 'Penawaran ' + p.nomor"),
    ('tablet mengikat pesanan ke penawaran', PW, "if (!(opsi && opsi.owner)) return { tolak:", "if (false) return { tolak:"),
    ('draf pesanan dari penawaran yang ditolak', PW, "if (PW_BISA_PESANAN.indexOf(st) < 0) return { tolak: 'Penawaran ' + (p.nomor || '')", "if (false) return { tolak: 'Penawaran ' + (p.nomor || '')"),
    ('rasio jadi pesanan ikut menghitung yang batal', PW, "const dasar = semua.length - per.batal;", "const dasar = semua.length;"),
    ('teratas tidak diurut jumlah penawaran', PW, "sort((a, b) => b.n - a.n || b.nilaiJadi - a.nilaiJadi || a.nama.localeCompare(b.nama, 'id'))", "sort((a, b) => a.nama.localeCompare(b.nama, 'id'))"),
    ('aktif tidak diurut terbaru', PW, "export function pwAktif(hariIso) { return (ambilPenawaran() || []).filter((p) => p && PW_AKTIF.indexOf(p.status || 'dibuat') >= 0).slice().sort(pwUrutBaru)",
     "export function pwAktif(hariIso) { return (ambilPenawaran() || []).filter((p) => p && PW_AKTIF.indexOf(p.status || 'dibuat') >= 0).slice()"),
    ('Atur tidak menyimpan masa berlaku penawaran', PL, "berlakuPenawaranHari: pi.berlakuPenawaranHari, hariIngatRutin", "hariIngatRutin"),
    ('daftar tak terbaca tetap disimpan (nomor kembar)', PW, "if (o.terbaca === false) return { tolak: PW_KABAR_TAK_TERBACA };", ""),
    ('jadwal rutin hilang diam-diam dari penawaran', PW, "if (d.jadwal && d.jadwal.nyala) return { tolak:", "if (false) return { tolak:"),
    ('tanggal kirim & PO tidak ikut penawaran', PW, "catatan: pwTeks(d.catatan, PW_CATATAN_MAKS), tanggalKirim: tk, noPO, baris,", "catatan: pwTeks(d.catatan, PW_CATATAN_MAKS), baris,"),
    ('tanggal kirim lewat diterima penawaran', PW, "if (tk && poHariKe(w.tanggal) !== null && poHariKe(tk) < poHariKe(w.tanggal)) return", "if (false) return"),
    ('tanggal kirim & PO tidak kembali ke form pesanan', PW, "dariPenawaran: String(p.id), tanggalKirim: R.tk, noPO: R.po }) };", "dariPenawaran: String(p.id) }) };"),
    ('teks WA tanpa rencana kirim', PW, "if (R.tk) g.push('Rencana kirim: ' + tanggalPendek(R.tk));", ""),
    ('teks WA tanpa No. PO', PW, "if (R.po) g.push('No. PO: ' + R.po);", ""),
    ('gambar cetak tanpa rencana kirim', PW, "if (R.tk) brs('Rencana kirim', tanggalPendek(R.tk), { jenis: 'ttBayar' });", ""),
    ('teks cetak tanpa No. PO', PW, "if (R.po) g.push('No. PO  ' + R.po);", ""),
    ('catatan penawaran yang terpotong tidak disebut', PW, "return c && String(d.catatan || '').indexOf(c) < 0 ? c : '';", "return '';"),
    ('catatan penawaran disebut walau sudah utuh', PW, "return c && String(d.catatan || '').indexOf(c) < 0 ? c : '';", "return c;"),
    # B16-4 (betulkan): jadwal rutin dari penawaran tanpa awalan "Harga sesuai penawaran No. … (total …)"
    ('jadwal rutin dari penawaran mewarisi catatan harga penawaran', PW, "if (jadwal && pwCatatanJadwal(jadwal.catatan, p) !== String(jadwal.catatan || '')) {", "if (false) {"),
    ('catatan jadwal tidak dirapikan (pemisah · tertinggal)', PW, ".split(' · ').map((x) => x.trim()).filter(Boolean).join(' · ');", ";"),
    ('jadwal yang dirapikan menimpa dokumen lain di kiriman (pesanan pertama kehilangan catatan harganya)', PW,
     "x.koleksi === PO_KOLEKSI_RUTIN && x.data && String(x.data.id) === String(jadwal.id) ? Object.assign({}, x, { data: jb }) : x", "x.data ? Object.assign({}, x, { data: jb }) : x"),
    ('jadwal yang dikembalikan (r.jadwal) tetap membawa catatan lama', PW, "? Object.assign({}, x, { data: jb }) : x)); jadwal = jb;", "? Object.assign({}, x, { data: jb }) : x));"),
    ('kabar diam soal jadwal tanpa catatan harga penawaran', PW, "' Penawaran No. ' + p.nomor + ' ditandai JADI PESANAN.' + kataJadwal;", "' Penawaran No. ' + p.nomor + ' ditandai JADI PESANAN.';"),
    # B2 × B16 (betulkan): nama tampil → nama tercatat saat disimpan; nama tampil di semua yang dibaca orang
    ('penawaran dicatat atas nama ketikan (nama tampil: tanpa tingkat, orang terbelah)', PW, "const nama = ntSimpan(pwTeks(d.nama, 40));", "const nama = pwTeks(d.nama, 40);"),
    ('kabar simpan penawaran menyebut nama tercatat lama', PW, "' untuk ' + ntTampil(nama) + ' dicatat — '", "' untuk ' + nama + ' dicatat — '"),
    ('teks WA menyebut nama tercatat lama', PW, "g.push('Untuk: ' + ntTampil(p.namaPelanggan));", "g.push('Untuk: ' + p.namaPelanggan);"),
    ('gambar cetak menyebut nama tercatat lama', PW, "nilai: ntTampil(String(p.namaPelanggan || '')), label: 'Untuk' }", "nilai: String(p.namaPelanggan || ''), label: 'Untuk' }"),
    ('teks cetak menyebut nama tercatat lama', PW, "g.push('Untuk  ' + ntTampil(p.namaPelanggan));", "g.push('Untuk  ' + p.namaPelanggan);"),
    ('nomor WA kartu tidak ketemu untuk nama tampil', PW, "const k = kunciPelanggan(ntSimpan(nama)); if (!k) return { kontak: '', nomor: '' };", "const k = kunciPelanggan(nama); if (!k) return { kontak: '', nomor: '' };"),
    ('kartu penawaran menyebut nama tercatat lama', PW, "nama: ntTampil(String(p.namaPelanggan || '')), tanggal:", "nama: String(p.namaPelanggan || ''), tanggal:"),
    ('kabar ubah status menyebut nama tercatat lama', PW, "' (' + ntTampil(p.namaPelanggan) + ') ditandai '", "' (' + p.namaPelanggan + ') ditandai '"),
    ('rekap memecah satu orang (nama tampil & tercatat dua baris)', PW, "const tc = ntSimpan(p.namaPelanggan);", "const tc = String(p.namaPelanggan || '');"),
    ('rekap menyebut nama tercatat lama', PW, "nama: ntTampil(tc), n: 0,", "nama: tc, n: 0,"),
    ('draf pesanan dari penawaran menyebut nama tercatat lama', PW, "poDrafBaru(ntTampil(p.namaPelanggan), p.alamat)", "poDrafBaru(p.namaPelanggan, p.alamat)"),
    # B16 × PBP-2 / HAPUS NAMA (betulkan): SATUKAN memindah penawaran, HAPUS NAMA ditahan penawaran yang masih berjalan
    ('SATUKAN tidak menghitung penawaran nama lama', PL, "const penawaran = (ambilPenawaran() || []).filter((p) => p && milikL(p.namaPelanggan));", "const penawaran = [];"),
    ('SATUKAN tidak menulis ulang penawaran', PL, "r.penawaran.forEach((p) => dokumen.push({ koleksi: 'penawaran',", "[].forEach((p) => dokumen.push({ koleksi: 'penawaran',"),
    ('SATUKAN menulis penawaran tanpa mengganti namanya', PL, "data: Object.assign({}, p, { namaPelanggan: P.namaSimpan }) }));   // B16", "data: Object.assign({}, p) }));   // B16"),
    ('kalimat SATUKAN diam soal penawaran', PL, "(penawaran.length ? ' ' + penawaran.length + ' penawaran harga ikut atas nama \"' + P.nama + '\".' : '')", "''"),
    ('HAPUS NAMA tidak ditahan penawaran yang masih berjalan', PL, "    : pwJalan.length ? '\"' + O.nama", "    : false ? '\"' + O.nama"),
    ('HAPUS NAMA ditahan juga oleh penawaran yang sudah selesai (jalan buntu)', PL, "const pwJalan = pwSemua.filter((p) => ['dibuat', 'terkirim', 'diterima'].indexOf(p.status || 'dibuat') >= 0);", "const pwJalan = pwSemua;"),
    ('kalimat HAPUS NAMA diam soal penawaran lalu', PL, "(pwSemua.length ? ', ' + pwSemua.length + ' penawaran lalu tetap menyebut nama ini (jejak)' : '')", "''"),
    ('masa berlaku 0 / 61 diterima', PO, "n >= PO_BERLAKU_PENAWARAN_MIN && n <= PO_BERLAKU_PENAWARAN_MAKS ? n : null;", "n >= 0 ? n : null;"),
    ('tablet boleh menulis penawaran', AK, "jagaLog: ['penjagaLaci', 'karyawan'], fotoBukti: ['penjagaLaci', 'karyawan'] };", "jagaLog: ['penjagaLaci', 'karyawan'], fotoBukti: ['penjagaLaci', 'karyawan'], penawaran: ['penjagaLaci', 'karyawan'] };"),
    ('tablet mendengar penawaran', AK, "'suratJalan', 'orderRutin', 'cekGudang', 'ambilBarang', 'bonPublik'];", "'suratJalan', 'orderRutin', 'cekGudang', 'ambilBarang', 'bonPublik', 'penawaran'];"),
]
RUSAK_STATIS = [
    ('panel tanpa tombol simpan sebagai penawaran', 'panel', 'data-aksi="pwSimpan"', 'data-aksi="pwX"'),
    ('Atur tanpa kotak masa berlaku', 'pelanggan', 'data-kolom="berlakuPenawaranHari"', 'data-kolom="berlakuX"'),
    ('rules membuka penawaran untuk Penjaga laci', 'rules', "    match /penawaran/{id} {\n      allow read, write: if owner();", "    match /penawaran/{id} {\n      allow read, write: if owner() || staf(['ben']);"),
    ('koleksi penawaran hilang dari koleksi.js', 'koleksi', "{ nama: 'penawaran',", "{ nama: 'penawaranX',"),
    ('akses.js tidak lagi mencatat penawaran owner saja', 'akses', "export const KOLEKSI_OWNER_SAJA = ['penawaran'];", "export const KOLEKSI_OWNER_SAJA = [];"),
    ('akses.js memasang pendengar penawaran untuk Penjaga laci', 'akses', "export const BACA_BEN = ['kepatuhanCek'];", "export const BACA_BEN = ['kepatuhanCek', 'penawaran'];"),
    ('app.js tidak menyerahkan pendengar yang ditolak ke Jual', 'app', "koleksiDitolak: (nama) => (statusFb.ditolak || []).indexOf(String(nama)) >= 0,", ""),
    ('jual.js tidak meneruskan pendengar yang ditolak ke panel', 'jual', "ditolak: (nama) => !!(opsi.koleksiDitolak && opsi.koleksiDitolak(nama)) });", "ditolak: () => false });"),
]


def jalan(teks):
    js = bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)
    jam = "var __KINI = new Date('2026-11-18T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(jam + js + '\nvar KOTAK = ' + json.dumps(uji_jual_baru.KOTAK) + ';\n' + SKENARIO); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return 0, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(out); return h['lulus'], h['gagal']


def statis(src):
    g = []
    for nama, berkas, daftar in STATIS:
        kurang = [x for x in daftar if x not in src[berkas]]
        if kurang: g.append(nama + ' → tidak ketemu: ' + kurang[0][:120])
    kena = akses_bersih(src)
    if kena: g.append('akses.js memasukkan penawaran ke daftar staf (rules v29: owner saja): ' + ', '.join(kena))
    return len(STATIS) + 1 - len(g), g


def muat():
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in MODUL), dict((k, open(os.path.join(AKAR, v), encoding='utf-8').read()) for k, v in SUMBER.items())


if __name__ == '__main__':
    teks, src = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b)
            l, g = jalan(T)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_LAYAR:
            if src['panel'].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(src['panel'].count(a)) + '×)'); kode = 3; continue
            l, g = jalan_layar({berkas: [(a, b)]})
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_STATIS:
            if src[berkas].count(a) < 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            S = dict(src); S[berkas] = S[berkas].replace(a, b); l, g = statis(S)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = jalan(teks); ls, gs = statis(src); ll, gl = jalan_layar()
    print('KOTAK PASIR: %d lulus · %d gagal' % (l, len(g)))
    for x in g: print('   ✗ ' + x)
    print('LAYAR (Jual › Pesanan, modul ES + delegasi asli): %d lulus · %d gagal' % (ll, len(gl)))
    for x in gl: print('   ✗ ' + x)
    print('STATIS: %d lulus · %d gagal' % (ls, len(gs)))
    for x in gs: print('   ✗ ' + x)
    sys.exit(1 if g or gs or gl else 0)
