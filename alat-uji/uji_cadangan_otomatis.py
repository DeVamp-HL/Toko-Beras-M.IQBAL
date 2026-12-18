#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_cadangan_otomatis.py — Cadangan otomatis (owner 18 Des 2026). KOTAK PASIR (nama & angka CONTOH), jsc saja, TANPA peramban; folder & izin peramban DIPALSUKAN.
  Aplikasi owner di Chrome Mac menulis berkas cadangan sendiri ke folder pilihan owner (File System Access API). Isi berkas = jalur tombol Unduh (aaIsiCadangan).
  1. isi berkas otomatis == isi berkas manual dari data yang sama (teks persis; beda hanya nama berkas)
  2. audit.py atas berkas otomatis & manual dari data yang sama → keluaran sama
  3. saklar MATI / folder belum dipilih / bukan owner / peramban tanpa API / membaca cadangan / data belum lengkap → tidak menulis apa pun; sebabnya disebut
  4. izin hilang → catatan ok:false + pengingat lonceng owner (sekali per jadwal, tidak berulang tiap 15 menit); berhasil lagi = pengingat hilang
  5. pembersihan hanya menghapus -otomatis.json yang lebih tua dari N terakhir; berkas manual & berkas lain di folder tidak tersentuh
  6. pengingat cadangan (SS5) & kalender 14 hari ikut menghitung cadangan otomatis
  + jadwal: tiap hari jam setelan, tab yang tertutup menyusul saat dibuka (patokan = jadwal terakhir yang lewat), perangkat lain tidak dihitung
  + statis: menu Unduh lewat aaIsiCadangan, app.js memasang penjalan, requestPermission hanya dari ketukan, pages.yml, BACA-DULU, prosedur pulih

    python3 alat-uji/uji_cadangan_otomatis.py            → N lulus · 0 gagal (+ asap cadangan toko bila ada: manual == otomatis, audit.py sama; angka TIDAK dicetak)
    python3 alat-uji/uji_cadangan_otomatis.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_dasbor_sensus, uji_kunci_periode, uji_menu_baru, uji_arsip_audit_p8  # noqa: E402
SL = 'baru/js/layar/sistem-logika.js'; CO = 'baru/js/layar/cadangan-otomatis.js'; AAP = 'baru/js/layar/arsip-audit-panel.js'
MODUL = bundel_baru.lengkapi(list(dict.fromkeys(uji_menu_baru.MODUL + uji_arsip_audit_p8.MODUL + [SL, CO])))
SUMBER = {'pages': '.github/workflows/pages.yml', 'baca': 'baru/BACA-DULU.md', 'pulih': 'docs/prosedur-pulih-darurat.md', 'menu': 'baru/js/layar/menu.js', 'app': 'baru/js/app.js',
          'co': CO, 'aap': AAP, 'sl': SL, 'index': 'baru/index.html'}
AUDIT = os.path.join(AKAR, 'alat-audit', 'audit.py')

KOTAK = dict(uji_arsip_audit_p8.KOTAK)
KOTAK['aturanToko'] = []
KOTAK['cadanganCatatan'] = [{'id': '700.5', 'tanggal': '2026-12-01', 'jam': '09:00', 'perangkat': 'Mac mini', 'nama': 'backup-batch-miqbal-2026-12-01.json', 'ukuranKb': 900, 'dokumen': 30, 'koleksi': 40, 'jenis': 'manual', 'ok': True, 'versi': 5}]

SKENARIO = r"""
(function () {
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 600) : '')); }
var J = function (x) { return JSON.stringify(x); };
function tunggu(p) { var r = { selesai: false }; Promise.resolve(p).then(function (v) { r.selesai = true; r.nilai = v; }, function (e) { r.selesai = true; r.galat = e; }); for (var i = 0; i < 400 && !r.selesai; i++) drainMicrotasks(); return r; }
var aman = function (nama, f) { try { return f(); } catch (e) { gagal.push(nama + ' JATUH: ' + (e && e.message) + ' ' + String(e && e.stack).slice(0, 300)); return null; } };
__dom['jualKarungBerat'] = { value: '50' };
// bundel tanpa impor: arsip-audit-panel memakai namespace JC.* — dipetakan ke fungsi bundel yang sama
globalThis.JC = { jcRentangCadangan: jcRentangCadangan, jcSertakanLog: jcSertakanLog, JC_HARI_CADANGAN: JC_HARI_CADANGAN, JC_MAKS_CADANGAN: JC_MAKS_CADANGAN };
var K0 = JSON.parse(J(KOTAK)); Object.keys(K0).forEach(function (n) { pasok(n, K0[n]); }); setelSumber('firestore', 'kotak pasir');
var KINI = new Date('2026-12-02T23:05:00+07:00'); var nId = 900000;
var W = function (d) { d = d || KINI; return { tanggal: hariIniIso(d), jam: jamKini(d), kini: d.toISOString(), idUnik: function () { nId += 1; return nId + 0.5; } }; };
var AO = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'uid-owner' }, AB = { jenis: 'aktif', peran: 'ben', nama: 'Tablet', uid: 'uid-b' };
var LOG = [{ id: 'l1', pada: '2026-12-01T03:00:00.000Z', oleh: 'Owner', koleksi: 'penjualan', idDok: '1' }];
var OPSI = { bacaLog: function () { return Promise.resolve(LOG.slice()); }, hemat: function () { return { nyala: false }; } };
var aturan = function (o) { pasok('aturanToko', [Object.assign({ id: 'cadangan', simpanHari: 30, ambangKuota: 80, cadanganTiap: 7 }, o)]); };
var catatan = function (daftar) { pasok('cadanganCatatan', KOTAK.cadanganCatatan.concat(daftar || [])); };

// ---------- folder & peramban palsu ----------
function folderPalsu(izin, awal) {
  var F = { name: '_privat', izin: izin || 'granted', berkas: {}, minta: 0, tulisGagal: false, hapusGagal: {} };
  (awal || []).forEach(function (n) { F.berkas[n] = 'lama'; });
  F.queryPermission = function () { return Promise.resolve(F.izin); };
  F.requestPermission = function () { F.minta += 1; F.izin = 'granted'; return Promise.resolve(F.izin); };
  F.getFileHandle = function (n) { if (F.tulisGagal) return Promise.reject(new Error('NotAllowedError')); return Promise.resolve({ createWritable: function () { var buf = ''; return Promise.resolve({ write: function (t) { buf += t; return Promise.resolve(); }, close: function () { F.berkas[n] = buf; return Promise.resolve(); } }); } }); };
  F.entries = async function* () { var k = Object.keys(F.berkas); for (var i = 0; i < k.length; i++) yield [k[i], { kind: 'file' }]; yield ['subfolder', { kind: 'directory' }]; };
  F.removeEntry = function (n) { if (F.hapusGagal[n]) return Promise.reject(new Error('terkunci')); delete F.berkas[n]; return Promise.resolve(); };
  return F;
}
function penjalan(F, o) {
  o = o || {}; var tulisan = []; var kini = o.kini || KINI;
  var R = pasangCadanganOtomatis({ akun: function () { return o.akun === undefined ? AO : o.akun; }, lengkap: function () { return o.lengkap !== false; }, kini: function () { return kini; }, waktu: function () { return W(kini); },
    perangkat: function () { return o.perangkat || 'Mac mini'; }, opsi: OPSI, jam: false, w: o.tanpaApi ? {} : { showDirectoryPicker: function () { return Promise.resolve(F); } },
    folder: { ambil: function () { return Promise.resolve(F); }, simpan: function () { return Promise.resolve(); }, lupakan: function () { return Promise.resolve(); } },
    tulis: function (r) { tulisan.push(r); return tulisDokumen(r.dokumen || []); } });
  return { R: R, tulisan: tulisan, periksa: function (paksa) { var x = tunggu(R.periksa('uji', paksa)); if (x.galat) gagal.push('periksa JATUH: ' + x.galat); return R.keadaan(); } };
}
var catOto = function () { return cacheMentah('cadangan').filter(function (c) { return c.jenis === 'otomatis'; }); };
var namaOto = function (F) { return Object.keys(F.berkas).filter(function (n) { return SS_POLA_OTOMATIS.test(n); }); };

// ==================== logika murni ====================
ok('setelan bawaan: otomatis MATI, jam 23:00, simpan 14', (function () { pasok('aturanToko', []); var A = ssAtur('cadangan'); return A.otomatis === false && A.jamOtomatis === '23:00' && A.simpanOtomatis === 14 && A.cadanganTiap === 7; })());
var SA = susunAturSistem('cadangan', { otomatis: true, jamOtomatis: '22:00', simpanOtomatis: 7 }, W());
ok('susunAturSistem cadangan membawa saklar, jam & simpan; angka lama tetap', SA.dokumen && SA.dokumen[0].data.otomatis === true && SA.dokumen[0].data.jamOtomatis === '22:00' && SA.dokumen[0].data.simpanOtomatis === 7 && SA.dokumen[0].data.cadanganTiap === 7, J(SA));
ok('susunAturSistem cadangan menolak jam cacat & simpan di luar 1–60', !!susunAturSistem('cadangan', { jamOtomatis: '25:00' }, W()).tolak && !!susunAturSistem('cadangan', { simpanOtomatis: 0 }, W()).tolak && !!susunAturSistem('cadangan', { simpanOtomatis: 61 }, W()).tolak);
aturan({ otomatis: true, simpanOtomatis: 30 }); var SB = susunAturSistem('cadangan', { cadanganTiap: 5 }, W());
ok('Atur cadangan lama (tanpa kolom otomatis) TIDAK mematikan saklar (dokumen ditimpa utuh)', SB.dokumen && SB.dokumen[0].data.otomatis === true && SB.dokumen[0].data.simpanOtomatis === 30 && SB.dokumen[0].data.cadanganTiap === 5, J(SB));
var NM = ssNamaCadanganOtomatis(new Date('2026-12-02T23:05:00+07:00'), []), NMb = ssNamaCadanganOtomatis(new Date('2026-12-02T09:07:00+07:00'), ['penjualan']);
ok('nama berkas: awalan backup-batch-miqbal- (Laporan Senin & audit.py), tanggal-jam WIB, -otomatis; hemat baca belum lengkap → -BELUM-TERPERIKSA', NM === 'backup-batch-miqbal-2026-12-02-2305-otomatis.json' && NMb === 'backup-batch-miqbal-2026-12-02-0907-otomatis-BELUM-TERPERIKSA.json' && SS_POLA_OTOMATIS.test(NM) && SS_POLA_OTOMATIS.test(NMb), NM + ' ' + NMb);
var A23 = { otomatis: true, jamOtomatis: '23:00' };
var P1 = ssPerluCadanganOtomatis(new Date('2026-12-02T23:05:00+07:00'), [], A23, 'Mac mini');
var P2 = ssPerluCadanganOtomatis(new Date('2026-12-03T08:00:00+07:00'), [{ jenis: 'otomatis', tanggal: '2026-12-01', jam: '23:01', ok: true, perangkat: 'Mac mini' }], A23, 'Mac mini');
var P3 = ssPerluCadanganOtomatis(new Date('2026-12-03T08:00:00+07:00'), [{ jenis: 'otomatis', tanggal: '2026-12-02', jam: '23:10', ok: true, perangkat: 'Mac mini' }], A23, 'Mac mini');
var P4 = ssPerluCadanganOtomatis(new Date('2026-12-03T22:59:00+07:00'), [{ jenis: 'otomatis', tanggal: '2026-12-03', jam: '07:00', ok: true, perangkat: 'Mac mini' }], A23, 'Mac mini');
var P5 = ssPerluCadanganOtomatis(new Date('2026-12-03T08:00:00+07:00'), [{ jenis: 'otomatis', tanggal: '2026-12-02', jam: '23:10', ok: true, perangkat: 'Mac lain' }, { jenis: 'manual', tanggal: '2026-12-03', jam: '07:00', ok: true, perangkat: 'Mac mini' }], A23, 'Mac mini');
var P6 = ssPerluCadanganOtomatis(new Date('2026-12-03T08:00:00+07:00'), [{ jenis: 'otomatis', tanggal: '2026-12-02', jam: '23:10', ok: false, perangkat: 'Mac mini' }], A23, 'Mac mini');
ok('jadwal: sudah lewat jam hari ini & belum ada → perlu; patokan = hari ini 23:00', P1.perlu && P1.patokan === '2026-12-02 23:00', J(P1));
ok('jadwal: tab tertutup saat 23:00 → pagi berikutnya MENYUSUL (patokan kemarin 23:00)', P2.perlu && P2.patokan === '2026-12-02 23:00' && P2.terakhirOk && P2.terakhirOk.tanggal === '2026-12-01', J(P2));
ok('jadwal: sudah dicadangkan sesudah patokan → tidak perlu; sebelum jam hari ini, cadangan pagi ini menutup jadwal kemarin', !P3.perlu && !P4.perlu && P4.patokan === '2026-12-02 23:00', J([P3, P4]));
ok('jadwal: cadangan otomatis perangkat LAIN & cadangan manual tidak menutup jadwal perangkat ini (foldernya beda)', P5.perlu, J(P5));
ok('jadwal: yang gagal sesudah patokan tidak menutup jadwal, tapi ditandai sudahGagal (tidak dicatat ulang)', P6.perlu && P6.sudahGagal === true && !P2.sudahGagal, J(P6));
ok('jadwal: saklar MATI → tidak perlu, sebab disebut', !ssPerluCadanganOtomatis(KINI, [], { otomatis: false, jamOtomatis: '23:00' }).perlu && /MATI/.test(ssPerluCadanganOtomatis(KINI, [], { otomatis: false }).alasan));
var DAFTAR = ['backup-batch-miqbal-2026-11-01.json', 'backup-batch-miqbal-2026-11-30-SEBELUM-tutup-buku.json', 'catatan.txt', 'backup-batch-miqbal-2026-12-01-BELUM-TERPERIKSA.json', 'simpanan-sistem-lama-2026-10-07.json', 'audit-otomatis.json'];
for (var i = 1; i <= 5; i++) DAFTAR.push('backup-batch-miqbal-2026-11-0' + i + '-2300-otomatis.json');
DAFTAR.push('backup-batch-miqbal-2026-11-06-2300-otomatis-BELUM-TERPERIKSA.json', 'salinan backup-batch-miqbal-2026-10-01-2300-otomatis.json', 'backup-batch-miqbal-2026-10-01-2300-otomatis.json.bak');
var BU = ssBuangOtomatis(DAFTAR, 3);
ok('pembersihan: hanya pola -otomatis, urut tanggal-jam, sisakan N terbaru (BELUM-TERPERIKSA ikut dihitung)', J(BU.slice().sort()) === J(['backup-batch-miqbal-2026-11-01-2300-otomatis.json', 'backup-batch-miqbal-2026-11-02-2300-otomatis.json', 'backup-batch-miqbal-2026-11-03-2300-otomatis.json']), J(BU));
ok('pembersihan: berkas manual, tutup buku, BELUM-TERPERIKSA manual, salinan, .bak & berkas lain TIDAK PERNAH masuk daftar hapus', BU.every(function (n) { return /^backup-batch-miqbal-\d{4}-\d{2}-\d{2}-\d{4}-otomatis(-BELUM-TERPERIKSA)?\.json$/.test(n); })
  && ssBuangOtomatis(DAFTAR, 0).length === 0 && ssBuangOtomatis(DAFTAR, 'x').length === 0 && ssBuangOtomatis(DAFTAR, 99).length === 0, J(BU));
var CG = susunCatatCadangan({ nama: '', isi: {} }, 0, W(), 'Mac mini', 'otomatis', 'Izin folder cadangan hilang (prompt)');
ok('catatan gagal: jenis otomatis, ok:false, alasan, tanpa kolom undefined (Firestore menolak undefined)', CG.dokumen[0].data.ok === false && CG.dokumen[0].data.jenis === 'otomatis' && /Izin/.test(CG.dokumen[0].data.alasan)
  && Object.keys(CG.dokumen[0].data).every(function (k) { return CG.dokumen[0].data[k] !== undefined; }) && CG.patch.kabarAwas === true, J(CG));
ok('catatan manual tetap seperti dulu (jenis manual, kalimat "diunduh … simpan juga di tempat lain")', (function () { var b = ssBerkasCadangan(KINI); var c = susunCatatCadangan(b, 2048, W(), 'HP'); return c.dokumen[0].data.jenis === 'manual' && c.dokumen[0].data.ok === true && /diunduh/.test(c.patch.kabar) && /simpan juga di tempat lain/.test(c.patch.kabar); })());

// ==================== 1 · isi otomatis == isi manual ====================
aturan({ otomatis: true, jamOtomatis: '23:00', simpanOtomatis: 14 }); catatan([]);
var MAN = tunggu(aaIsiCadangan(KINI, OPSI, AO)); var F1 = folderPalsu('granted', ['backup-batch-miqbal-2026-12-01.json', 'catatan.txt']);
var J1 = penjalan(F1); var K1 = J1.periksa(); var n1 = namaOto(F1);
ok('penjalan menulis SATU berkas otomatis bernama ssNamaCadanganOtomatis', n1.length === 1 && n1[0] === 'backup-batch-miqbal-2026-12-02-2305-otomatis.json' && !K1.halang, J([n1, K1]));
ok('1: isi berkas otomatis == isi berkas manual (teks persis — log 30 hari ikut, JSON berindentasi sama)', MAN.nilai && n1.length === 1 && F1.berkas[n1[0]] === MAN.nilai.teks && /"logAktivitas"/.test(MAN.nilai.teks) && MAN.nilai.b.nama === 'backup-batch-miqbal-2026-12-02.json',
  MAN.galat || (n1[0] ? F1.berkas[n1[0]].length + ' vs ' + MAN.nilai.teks.length : 'tidak ada berkas'));
var C1 = catOto();
ok('catatan cadanganCatatan jenis otomatis, ok, perangkat, nama & ukuran berkas', C1.length === 1 && C1[0].ok === true && C1[0].perangkat === 'Mac mini' && C1[0].nama === n1[0] && C1[0].ukuranKb === Math.round(coBytes(MAN.nilai.teks) / 1024), J(C1));
var K1b = J1.periksa(); ok('periksa kedua di jadwal yang sama → tidak menulis lagi', namaOto(F1).length === 1 && catOto().length === 1 && /Sudah ada/.test(K1b.pesan), K1b.pesan);
ok('berkas manual & berkas lain di folder tetap', F1.berkas['backup-batch-miqbal-2026-12-01.json'] === 'lama' && F1.berkas['catatan.txt'] === 'lama');
BERKAS.manual = MAN.nilai ? MAN.nilai.teks : ''; BERKAS.oto = n1.length ? F1.berkas[n1[0]] : '';

// ==================== 3 · tidak menulis apa pun + sebabnya disebut ====================
var halang = function (nama, o, F, pola, aturO) { catatan([]); aturan(Object.assign({ otomatis: true }, aturO || {})); F = F === undefined ? folderPalsu('granted') : F; var nTulis = cacheMentah('cadangan').length;
  var X = penjalan(F || folderPalsu('granted'), o); if (F === null) X = penjalanTanpaFolder(o); var K = X.periksa();
  ok('3: ' + nama + ' → tidak menulis apa pun, sebab disebut', (!F || namaOto(F).length === 0) && cacheMentah('cadangan').length === nTulis && X.tulisan.length === 0 && pola.test(K.halang || ''), J(K)); };
function penjalanTanpaFolder(o) { var tulisan = []; var R = pasangCadanganOtomatis({ akun: function () { return AO; }, lengkap: function () { return true; }, kini: function () { return KINI; }, waktu: function () { return W(); }, perangkat: function () { return 'Mac mini'; },
  opsi: OPSI, jam: false, w: { showDirectoryPicker: function () { return Promise.reject(new Error('x')); } }, folder: { ambil: function () { return Promise.resolve(null); }, simpan: function () { return Promise.resolve(); }, lupakan: function () { return Promise.resolve(); } },
  tulis: function (r) { tulisan.push(r); return tulisDokumen(r.dokumen || []); } }); return { tulisan: tulisan, periksa: function () { tunggu(R.periksa('uji')); return R.keadaan(); } }; }
halang('saklar MATI', {}, undefined, /MATI/, { otomatis: false });
halang('folder belum dipilih', {}, null, /belum dipilih/);
halang('bukan owner (akun tablet)', { akun: AB }, undefined, /owner/);
halang('tanpa akun', { akun: null }, undefined, /owner/);
halang('peramban tanpa showDirectoryPicker (Safari / iPhone)', { tanpaApi: true }, undefined, /Chrome/);
halang('data toko belum lengkap', { lengkap: false }, undefined, /Menunggu data/);
setelSumber('cadangan', 'berkas'); halang('sedang membaca berkas cadangan', {}, undefined, /membaca berkas cadangan/); setelSumber('firestore', 'kotak pasir');
ok('3: tanpa API → keadaan menyebut api:false (layar menulis "pakai tombol Unduh")', penjalan(folderPalsu('granted'), { tanpaApi: true }).R.keadaan().api === false && coAdaApi({ showDirectoryPicker: function () {} }) && !coAdaApi({}) && !coAdaApi(null));

// ==================== 4 · izin hilang ====================
catatan([]); aturan({ otomatis: true }); var F4 = folderPalsu('prompt'); var J4 = penjalan(F4); var K4 = J4.periksa(); var C4 = catOto();
ok('4: izin hilang → TIDAK menulis berkas, catatan ok:false beralasan izin, keadaan menyebutnya, requestPermission TIDAK dipanggil (hanya dari ketukan)', namaOto(F4).length === 0 && C4.length === 1 && C4[0].ok === false && /Izin folder/.test(C4[0].alasan) && K4.izin === 'prompt' && K4.pesanAwas && F4.minta === 0, J([C4, K4]));
J4.periksa(); J4.periksa();
ok('4: pemeriksaan 15 menit berikutnya tidak menumpuk catatan gagal (sekali per jadwal)', catOto().length === 1, J(catOto()));
var PG = ssPengingat(KINI, {}); var pg = PG.aktif.filter(function (p) { return String(p.id).indexOf('cadOto|') === 0; });
ok('4: pengingat lonceng owner "Izin folder cadangan perlu diperbarui — ketuk", jatuh hari itu, jenis cadangan', pg.length === 1 && /Izin folder cadangan perlu diperbarui/.test(pg[0].teks) && pg[0].jatuh === '2026-12-02' && pg[0].sisa <= 0 && pg[0].jenis === 'cadangan', J(pg));
var X4 = tunggu(J4.R.mintaIzin());
ok('4: ketukan "Perbarui izin" → requestPermission → menulis; pengingat hilang sendiri', X4.nilai && X4.nilai.ok && F4.minta === 1 && namaOto(F4).length === 1 && catOto().some(function (c) { return c.ok !== false; })
  && !ssPengingat(KINI, {}).aktif.some(function (p) { return String(p.id).indexOf('cadOto|') === 0; }), J([X4.nilai, namaOto(F4)]));
catatan([]); var F4b = folderPalsu('granted'); F4b.tulisGagal = true; var K4b = penjalan(F4b).periksa(); var C4b = catOto();
ok('4: tulis ditolak peramban → catatan ok:false + pengingat "Cadangan otomatis gagal"', C4b.length === 1 && C4b[0].ok === false && /ditolak peramban/.test(C4b[0].alasan) && K4b.pesanAwas
  && ssPengingat(KINI, {}).aktif.some(function (p) { return String(p.id).indexOf('cadOto|') === 0 && /gagal/.test(p.teks); }), J(C4b));
aturan({ otomatis: false }); ok('4: saklar dimatikan → pengingat gagal tidak berbunyi lagi', !ssPengingat(KINI, {}).aktif.some(function (p) { return String(p.id).indexOf('cadOto|') === 0; }));

// ==================== 5 · pembersihan di folder ====================
catatan([]); aturan({ otomatis: true, simpanOtomatis: 3 });
var LAIN = ['backup-batch-miqbal-2026-11-01.json', 'backup-batch-miqbal-2026-11-30-SESUDAH-tutup-buku.json', 'catatan.txt', 'audit-otomatis.json', 'backup-batch-miqbal-2026-11-20-BELUM-TERPERIKSA.json'];
var OTO = []; for (var d5 = 25; d5 <= 30; d5++) OTO.push('backup-batch-miqbal-2026-11-' + d5 + '-2300-otomatis.json');
var F5 = folderPalsu('granted', LAIN.concat(OTO)); var K5 = penjalan(F5).periksa(); var sisa5 = namaOto(F5).sort();
ok('5: folder sisa 3 berkas otomatis terbaru (yang baru ikut dihitung), yang lebih tua dihapus', J(sisa5) === J(['backup-batch-miqbal-2026-11-29-2300-otomatis.json', 'backup-batch-miqbal-2026-11-30-2300-otomatis.json', 'backup-batch-miqbal-2026-12-02-2305-otomatis.json']) && /4 berkas otomatis lama dihapus/.test(K5.pesan), J([sisa5, K5.pesan]));
ok('5: berkas manual, tutup buku, BELUM-TERPERIKSA manual & berkas lain di folder TIDAK tersentuh', LAIN.every(function (n) { return F5.berkas[n] === 'lama'; }), J(Object.keys(F5.berkas)));
catatan([]); var F5b = folderPalsu('granted', OTO); F5b.hapusGagal[OTO[0]] = true; var K5b = penjalan(F5b).periksa();
ok('5: berkas lama yang gagal dihapus DISEBUT, cadangan tetap tercatat berhasil', /1 berkas lama gagal dihapus/.test(K5b.pesan) && K5b.pesanAwas && catOto().some(function (c) { return c.ok !== false; }), K5b.pesan);

// ==================== 6 · SS5 & kalender ====================
catatan([{ id: '801.5', tanggal: '2026-12-02', jam: '23:05', perangkat: 'Mac mini', nama: 'backup-batch-miqbal-2026-12-02-2305-otomatis.json', ukuranKb: 900, dokumen: 30, koleksi: 40, jenis: 'otomatis', ok: true, versi: 5 }]);
aturan({ otomatis: true });
var CD = ssCadangan(KINI, {}); var kHari = CD.kalender.filter(function (k) { return k.iso === '2026-12-02'; })[0];
ok('6: kalender 14 hari menandai hari cadangan otomatis (ok) & terakhir = otomatis hari ini', kHari && kHari.keadaan === 'ok' && kHari.n === 1 && CD.terakhir && CD.terakhir.jenis === 'otomatis' && CD.umurHari === 0 && !CD.telat, J([kHari, CD.terakhir]));
var SP = ssSumberPengingat(KINI, {}).filter(function (p) { return p.jenis === 'cadangan'; });
ok('6: pengingat cadangan (SS5) dihitung dari cadangan otomatis terakhir (jatuh = 2 Des + 7 hari)', SP.length === 1 && SP[0].jatuh === '2026-12-09' && /terakhir 2 Des/.test(SP[0].teks), J(SP));
catatan([{ id: '802.5', tanggal: '2026-12-02', jam: '23:05', perangkat: 'Mac mini', nama: '', ukuranKb: 0, dokumen: 0, koleksi: 0, jenis: 'otomatis', ok: false, alasan: 'Izin folder cadangan hilang (prompt)', versi: 5 }]);
var CDg = ssCadangan(KINI, {}); var kG = CDg.kalender.filter(function (k) { return k.iso === '2026-12-02'; })[0];
ok('6: otomatis GAGAL → kalender "gagal" (bukan ok), alasan terbawa ke daftar hari, tidak menutup pengingat SS5', kG.keadaan === 'gagal' && CDg.hariDaftar.some(function (c) { return c.alasan && /Izin/.test(c.alasan); })
  && ssSumberPengingat(KINI, {}).filter(function (p) { return p.jenis === 'cadangan' && String(p.id).indexOf('cadangan|') === 0; })[0].jatuh === '2026-12-08', J([kG, CDg.hariDaftar]));

print(JSON.stringify({ lulus: lulus, gagal: gagal }));
})();
"""

# Asap data toko: berkas manual & otomatis dari cadangan toko yang sama → teks sama (angka TIDAK dicetak)
ASAP = r"""
(function () {
function tunggu(p) { var r = { selesai: false }; Promise.resolve(p).then(function (v) { r.selesai = true; r.nilai = v; }, function (e) { r.selesai = true; r.galat = e; }); for (var i = 0; i < 400 && !r.selesai; i++) drainMicrotasks(); return r; }
__dom['jualKarungBerat'] = { value: '50' };
globalThis.JC = { jcRentangCadangan: jcRentangCadangan, jcSertakanLog: jcSertakanLog, JC_HARI_CADANGAN: JC_HARI_CADANGAN, JC_MAKS_CADANGAN: JC_MAKS_CADANGAN };
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); }); setelSumber('firestore', 'asap');
var kini = new Date(__KINI); var AO = { jenis: 'owner', peran: 'owner', nama: 'Owner' }; var OPSI = { bacaLog: function () { return Promise.resolve((CAD.logAktivitas || []).slice()); }, hemat: function () { return { nyala: false }; } };
var M = tunggu(aaIsiCadangan(kini, OPSI, AO)), O = tunggu(aaIsiCadangan(kini, OPSI, AO, 'otomatis'));
print(JSON.stringify({ galat: String(M.galat || O.galat || ''), sama: !!(M.nilai && O.nilai && M.nilai.teks === O.nilai.teks), namaOto: O.nilai ? O.nilai.b.nama.replace(/\d/g, '9') : '', MAN: M.nilai ? M.nilai.teks : '', OTO: O.nilai ? O.nilai.teks : '' }));
})();
"""

RUSAK = [
    ('saklar bawaan menyala', SL, "otomatis: false, jamOtomatis: '23:00', simpanOtomatis: 14 },", "otomatis: true, jamOtomatis: '23:00', simpanOtomatis: 14 },"),
    ('pola pembersihan melebar ke semua berkas cadangan', SL, "-(\\d{4})-otomatis(?:-BELUM-TERPERIKSA)?\\.json$/;", "-?(\\d{0,4}).*\\.json$/;"),
    ('pembersihan tanpa urut tanggal (menghapus yang terbaru)', SL, ".sort((a, b) => b.kunci.localeCompare(a.kunci) || b.nama.localeCompare(a.nama));", ".sort((a, b) => a.kunci.localeCompare(b.kunci) || a.nama.localeCompare(b.nama));"),
    ('tab tertutup tidak menyusul (patokan selalu hari ini)', SL, "const patokan = (sekarang >= jam ? iso : ssTambahHari(iso, -1)) + ' ' + jam;", "const patokan = iso + ' ' + jam;"),
    ('cadangan perangkat lain menutup jadwal', SL, "&& (!perangkat || String(c.perangkat || '') === String(perangkat)))", ")"),
    ('nama berkas tanpa awalan Laporan Senin', SL, "export const SS_AWALAN_CADANGAN = 'backup-batch-miqbal-';", "export const SS_AWALAN_CADANGAN = 'cadangan-miqbal-';"),
    ('catatan selalu jenis manual', SL, "const J = jenis === 'otomatis' ? 'otomatis' : 'manual';", "const J = 'manual';"),
    ('kegagalan dicatat ulang tiap 15 menit', SL, "sudahGagal: sejak.some((c) => c.ok === false), terakhirOk", "sudahGagal: false, terakhirOk"),
    ('Atur cadangan lama mematikan saklar', SL, "o.otomatis = (isi.otomatis !== undefined ? isi.otomatis : A.otomatis) === true;", "o.otomatis = isi.otomatis === true;"),
    ('pengingat gagal tidak berbunyi', SL, "if (C.otomatis === true && coGagal) out.push(", "if (false) out.push("),
    ('isi berkas otomatis beda bentuk', AAP, "return { b, teks: JSON.stringify(b.isi, null, 2) };", "return { b, teks: JSON.stringify(b.isi, null, jenis === 'otomatis' ? 0 : 2) };"),
    ('bukan owner ikut menulis', CO, "if (!x.akun || x.akun.jenis !== 'owner') return", "if (!x.akun) return"),
    ('peramban tanpa API dianggap bisa', CO, "if (!x.api) return 'Peramban ini", "if (false) return 'Peramban ini"),
    ('data belum lengkap tetap ditulis', CO, "if (!x.lengkap) return", "if (false) return"),
    ('membaca berkas cadangan tetap menulis', CO, "if (x.sumber !== 'firestore') return", "if (false) return"),
    ('izin hilang DIAM (tanpa catatan)', CO, "if (!P.sudahGagal) await catat({ nama: '', isi: {} }, 0, alasan); return; }", "return; }"),
    ('izin diminta tanpa ketukan', CO, "      if (await bacaIzin() !== 'granted') {\n        const alasan", "      if (await bacaIzin() !== 'granted') { try { K.izin = await K.folder.requestPermission({ mode: 'readwrite' }); } catch (e) { /* - */ } }\n      if (K.izin !== 'granted') {\n        const alasan"),
    ('tulis ditolak DIAM', CO, "if (!P.sudahGagal) await catat(b, 0, alasan); return; }", "return; }"),
    ('pembersihan memakai simpan bawaan, bukan setelan', CO, "ssBuangOtomatis(nama, atur.simpanOtomatis)", "ssBuangOtomatis(nama, 6)"),
    ('gagal hapus berkas lama tidak disebut', CO, "if (nOk < buang.length) catatanBuang += ' · ' + (buang.length - nOk) + ' berkas lama gagal dihapus';", ""),
]
STATIS = [
    ('pages.yml menjalankan uji ini', 'pages', ['python3 alat-uji/uji_cadangan_otomatis.py && python3 alat-uji/uji_cadangan_otomatis.py --kontrol']),
    ('BACA-DULU menyebut cadangan otomatis', 'baca', ['Cadangan otomatis', 'cadangan-otomatis.js', 'uji_cadangan_otomatis.py', 'Izinkan setiap kunjungan', '-otomatis.json']),
    ('prosedur pulih menyebut berkas otomatis', 'pulih', ['-otomatis.json']),
    ('menu: tombol Unduh lewat aaIsiCadangan (jalur yang sama dengan otomatis), kartu cadangan otomatis tergambar', 'menu',
     ["const { b, teks } = await aaIsiCadangan(kini(), opsi, opsi.akun ? opsi.akun() : null); let bytes = teks.length;", "${kartuCadOto(s, d)}", 'data-k="co-halang">${K.halang}', 'data-aksi="coPilih"', 'data-aksi="coIzin"', "seg('coSaklar', '1', 'nyala', A.otomatis)"]),
    ('app.js memasang penjalan dengan bacaLog & hemat yang sama dengan Menu, lonceng ke Cadangan', 'app',
     ["_cadOto = pasangCadanganOtomatis({", "opsi: { bacaLog: (saring, batas) => fb.bacaLog(saring, batas), hemat: () => fb.hematKeadaan() }", "cadOto: () => _cadOto });", "String(p.id).indexOf('cadOto|') === 0"]),
    ('index.html memuat modul penjalan lebih dulu', 'index', ['<link rel="modulepreload" href="js/layar/cadangan-otomatis.js">']),
]
RUSAK_STATIS = [
    ('menu: tombol Unduh menyusun isi sendiri', 'menu', "const { b, teks } = await aaIsiCadangan(kini(), opsi, opsi.akun ? opsi.akun() : null);", "const b = await aaSertakanLog(S.ssBerkasCadangan(kini(), null), kini(), opsi, null); const teks = JSON.stringify(b.isi);"),
    ('pages.yml tanpa uji ini', 'pages', 'python3 alat-uji/uji_cadangan_otomatis.py', 'true'),
    ('app.js tanpa penjalan', 'app', "_cadOto = pasangCadanganOtomatis({", "_cadOtoX = ({"),
    ('requestPermission di luar ketukan', 'co', "  async function bacaIzin() {", "  async function bacaIzin() { if (K.folder) await K.folder.requestPermission({ mode: 'readwrite' });"),
]


def bundel_js(teks):
    js = bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)
    js = uji_kunci_periode.satu_lingkup(js)
    if js.count(uji_dasbor_sensus.BON_PEMASOK_LAMA) == 1: js = js.replace(uji_dasbor_sensus.BON_PEMASOK_LAMA, uji_dasbor_sensus.BON_PEMASOK_LAMA.replace('susunBon(', 'bpSusunBon('))
    return js


def audit_keluaran(teks, nama):
    """audit.py atas satu berkas → keluaran (nama jalur dinormalkan) + kode keluar."""
    d = tempfile.mkdtemp(); p = os.path.join(d, nama)
    with open(p, 'w', encoding='utf-8') as f: f.write(teks)
    r = subprocess.run([sys.executable, '-I', AUDIT, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'))
    os.unlink(p); os.rmdir(d)
    return r.returncode, (r.stdout + r.stderr).replace(p, 'BERKAS').replace(nama, 'BERKAS')


def jalan(teks, audit=False):
    jam = "var __KINI = new Date('2026-12-02T23:05:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"
    r, out = uji_dasbor_sensus.jsc(jam + bundel_js(teks) + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\nvar BERKAS = {};\n' + SKENARIO.replace("print(JSON.stringify({ lulus: lulus, gagal: gagal }));", "print(JSON.stringify({ lulus: lulus, gagal: gagal, man: BERKAS.manual, oto: BERKAS.oto }));"))
    if r.returncode != 0 or not out.startswith('{'): return 0, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(out); l, g = h['lulus'], list(h['gagal'])
    if audit:
        if not h.get('man') or not h.get('oto'): g.append('2: berkas manual / otomatis tidak terbentuk')
        else:
            km, am = audit_keluaran(h['man'], 'backup-batch-miqbal-2026-12-02.json'); ko, ao = audit_keluaran(h['oto'], 'backup-batch-miqbal-2026-12-02-2305-otomatis.json')
            if km != 0 or ko != 0: g.append('2: audit.py gagal jalan (keluar %d / %d): %s' % (km, ko, (am or ao)[-300:]))
            elif am != ao: g.append('2: audit.py atas berkas otomatis BEDA dengan berkas manual')
            else: l += 1
    return l, g


def statis(src):
    g = []
    for nama, berkas, daftar in STATIS:
        kurang = [x for x in daftar if x not in src[berkas]]
        if kurang: g.append(nama + ' → tidak ketemu: ' + kurang[0][:140])
    # requestPermission HANYA di pilihFolder & mintaIzin (ketukan owner); penjalan tanpa tulis langsung ke Firestore & tanpa mesin
    n = src['co'].count('requestPermission(')
    if n != 2: g.append('cadangan-otomatis.js: requestPermission dipanggil %d× (harus 2: pilihFolder & mintaIzin)' % n)
    for terlarang in ('../mesin/', 'firebase.js', 'tulisDokumen'):
        if terlarang in src['co']: g.append('cadangan-otomatis.js menyentuh ' + terlarang)
    if 'document.' in re.sub(r"try \{ document\.addEventListener\('visibilitychange'.*", '', src['co']): g.append('cadangan-otomatis.js: DOM di luar pendengar visibilitychange')
    return len(STATIS) + 2 - len(g), g


def muat():
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in MODUL), dict((k, open(os.path.join(AKAR, v), encoding='utf-8').read() if os.path.exists(os.path.join(AKAR, v)) else '') for k, v in SUMBER.items())


if __name__ == '__main__':
    teks, src = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b); l, g = jalan(T, audit=(nama == 'isi berkas otomatis beda bentuk'))
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_STATIS:
            if src[berkas].count(a) < 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            S = dict(src); S[berkas] = S[berkas].replace(a, b, 1); l, g = statis(S)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        print('KONTROL %s: %d kerusakan' % ('LULUS' if kode == 0 else 'GAGAL', len(RUSAK) + len(RUSAK_STATIS)))
        sys.exit(kode)
    l, g = jalan(teks, audit=True); ls, gs = statis(src)
    print('KOTAK PASIR: %d lulus · %d gagal' % (l, len(g)))
    for x in g: print('   ✗ ' + x)
    print('STATIS: %d lulus · %d gagal' % (ls, len(gs)))
    for x in gs: print('   ✗ ' + x)
    cad = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')), key=os.path.basename)
    if cad and '--tanpa-asap' not in sys.argv:
        tgl = os.path.basename(cad[-1]).split('miqbal-')[-1][:10]
        r, out = uji_dasbor_sensus.jsc("var __KINI = new Date('%sT23:05:00+07:00').getTime(); Date.now = function () { return __KINI; };\n" % tgl + bundel_js(teks) + '\nvar CAD = ' + open(cad[-1], encoding='utf-8').read() + ';\n' + ASAP)
        if r.returncode != 0 or not out.startswith('{'): print('ASAP DATA TOKO: JSC JATUH ' + (r.stderr or r.stdout)[-600:]); g.append('asap')
        else:
            h = json.loads(out); km, am = audit_keluaran(h['MAN'], 'backup-batch-miqbal-%s.json' % tgl); ko, ao = audit_keluaran(h['OTO'], 'backup-batch-miqbal-%s-2305-otomatis.json' % tgl)
            beres = not h['galat'] and h['sama'] and km == ko and am == ao and re.match(r'^backup-batch-miqbal-9999-99-99-9999-otomatis(-BELUM-TERPERIKSA)?\.json$', h['namaOto'] or '')
            # angka RUPIAH toko TIDAK dicetak (repo publik) — hanya sama / beda
            print('ASAP DATA TOKO (%s): %s — isi %s · audit.py %s (keluar %d/%d)%s' % (os.path.basename(cad[-1]), 'SAMA' if beres else 'GAGAL', 'sama' if h['sama'] else 'BEDA', 'sama' if am == ao else 'BEDA', km, ko, (' · ' + h['galat']) if h['galat'] else ''))
            if not beres: g.append('asap data toko: berkas otomatis beda dengan manual')
    sys.exit(1 if g or gs else 0)
