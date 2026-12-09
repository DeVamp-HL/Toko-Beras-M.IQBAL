#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_kabar_antre.py — audit 39b no. 28: kabar sesudah kiriman TIDAK berkata "Tercatat" selama server belum mengaku. Statis + jsc, tanpa peramban.
KOTAK PASIR (angka & nama CONTOH, bukan data toko), jam dikunci Kamis 24 Sep 2026 10:00 WIB.
  · toko.js: kabarKiriman(x, kabar) = SATU kalimat untuk semua layar — server mengaku → kabar apa adanya; antre → "Tersimpan di perangkat, menunggu server"
    (kata Tercatat/Tersimpan di depan kabar dibuang); simulasi cadangan → "SIMULASI — ".
  · toko.js: kiriman bertahap membawa tanda antre (dulu potongan yang masih antre dihitung "selesai" tanpa tanda).
  · penolong tulis ENAM layar (Stok, Uang, Harga, Pelanggan, Menu, Laporan) + panel isi ulang wadah di Jual (tulisWadah) + Menu "lanjutkan bertahap":
    fungsinya diambil dari sumber dan dijalankan di jsc atas toko.js yang sungguhan, penulis Firestore diganti tiruan (antre / ok / ditolak).
  · app.js: pil kepala (statusRingkas) menyebut kiriman yang DITOLAK server; layar Pelanggan ikut digambar ulang saat keadaan sambungan berubah.
  · paket B (2 Des 2026) · ketukan ganda (dom.js delegasi ASLI di jsc: akar & elemen tiruan, jam & setTimeout tiruan): selama janji penangan sebuah kunci
    ketukan (nama aksi + data-*, tanpa data-aksi/enter/ketik) belum selesai, ketukan/Enter berkunci sama ditahan dan hanya mengirim 'aksi-ditahan';
    penahan lepas pada hasil apa pun / ditolak / katup 60 detik bertanda; ketikan & penangan sinkron tidak pernah ditahan; app.js memberi kabar sebentar.
  · KD-5 (8 Des 2026) · gambar ulang kotak isian (dom.js morfAnak/morfSimpul ASLI, simpul tiruan berbendera "sudah diubah" seperti peramban): kotak
    panjang (TEXTAREA) yang tidak sedang diketik tetap berisi teks keadaan sesudah gambar ulang; yang sedang diketik tidak disentuh; INPUT tetap
    mengikuti atribut value.

    python3 alat-uji/uji_kabar_antre.py            → N lulus · 0 gagal
    python3 alat-uji/uji_kabar_antre.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = bundel_baru.MODUL_DATA + ['baru/js/inti/format.js', 'baru/js/layar/arsip-logika.js', 'baru/js/layar/harga-logika.js', 'baru/js/layar/bon-pemasok-logika.js',
                                  'baru/js/layar/uang-logika.js']
LAYAR = ['stok', 'uang', 'harga', 'pelanggan', 'menu', 'laporan', 'jual']
DOM = 'baru/js/inti/dom.js'
PANEL = ['baru/js/layar/pesanan-panel.js', 'baru/js/layar/antar-panel.js']   # paket B (2 Des 2026): dibaca statis saja
BERKAS = MODUL + ['baru/js/app.js', DOM] + ['baru/js/layar/%s.js' % n for n in LAYAR] + PANEL
JAM = "var __KINI = new Date('2026-09-24T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"


def baca(ganti=None):
    t = {b: open(os.path.join(AKAR, b), encoding='utf-8').read() for b in BERKAS}
    for b, pasangan in (ganti or {}).items():
        for lama, baru in pasangan:
            assert t[b].count(lama) == 1, 'kontrol basi: ' + b + ' · ' + lama[:80] + ' (' + str(t[b].count(lama)) + '×)'
            t[b] = t[b].replace(lama, baru, 1)
    return t


def potong(teks, pola):
    m = re.search(pola, teks, re.S)
    return m.group(1) if m else ''


def penolong(t):
    """Sumber penolong tulis tiap layar (fungsi bersarang di pasangLayar…, indentasi dua spasi) → {nama: teks}."""
    P = {}
    for n in ['stok', 'uang', 'harga', 'pelanggan', 'menu', 'laporan']:
        P[n] = potong(t['baru/js/layar/%s.js' % n], r'\n(  async function tulis\(r(?:, tanpaKabar)?\) \{\n.*?\n  \}\n)')
    P['wadah'] = potong(t['baru/js/layar/jual.js'], r'\n(  async function tulisWadah\(r\) \{\n.*?\n  \}\n)')
    # saudara di Jual dengan cacat sebentuk (ikut ditambal di cabang no. 28): tulisUmum, tulisSetelan, tulisPesanan, kirimUrung
    for n, f in (('jualUmum', 'tulisUmum\\(r\\)'), ('jualSetelan', 'tulisSetelan\\(r\\)'), ('jualPesanan', 'tulisPesanan\\(r\\)'), ('jualUrung', 'kirimUrung\\(r, tambah\\)')):
        P[n] = potong(t['baru/js/layar/jual.js'], r'\n(  async function ' + f + r' \{\n.*?\n  \}\n)')
    return P


SKENARIO = r"""
var CEK = [], J = JSON.stringify;
function ok(nama, syarat, ket) { CEK.push([nama, !!syarat, syarat ? '' : String(ket || '')]); }
var ANTRE = 'Tersimpan di perangkat, menunggu server';
var PENULIS = { antre: { tulis: function () { return Promise.resolve({ antre: true }); } }, ok: { tulis: function () { return Promise.resolve({ ok: true }); } },
  tolak: { tulis: function () { return Promise.resolve({ gagal: true, pesan: 'tulis ditolak: permission-denied' }); } } };
var DOK = function (id) { return [{ koleksi: 'pengeluaranHarian', data: { id: id, kategori: 'toko', tanggal: '2026-09-24', jam: '10:00', keterangan: 'Contoh', nominal: 1000 } }]; };
var R_CONTOH = function () { return { dokumen: DOK('c-' + Math.random()), patch: { kabar: 'Tercatat · contoh 1.000' } }; };
// bentuk susunan bertahap yang sungguhan (pelanggan-logika SATUKAN / hapus nama, stok koreksi adukan): dokumen + hapus + kelompok
var R_KELOMPOK = function () { var a = DOK('k1-' + Math.random()), b = DOK('k2-' + Math.random()); return { dokumen: a.concat(b), hapus: [], kelompok: [{ dokumen: a, hapus: [] }, { dokumen: b, hapus: [] }], judulBertahap: 'Contoh bertahap', patch: { kabar: 'Tercatat · contoh bertahap' } }; };

// ---- 1 · kalimat bersama (toko.js)
var adaKK = typeof kabarKiriman === 'function';
ok('toko.js: kabarKiriman ada (satu kalimat kiriman untuk semua layar)', adaKK);
if (adaKK) {
  ok('kabarKiriman: server mengaku → kabar apa adanya; antre → "' + ANTRE + ' — …" dan kata Tercatat di depan dibuang; simulasi → "SIMULASI — "; kabar "Tersimpan" saja → kalimat antre saja',
    kabarKiriman({ ok: true }, 'Tercatat · Kasbon 1') === 'Tercatat · Kasbon 1' && kabarKiriman({ antre: true }, 'Tercatat · Kasbon 1') === ANTRE + ' — Kasbon 1'
    && kabarKiriman({ simulasi: true }, 'Tercatat · Kasbon 1') === 'SIMULASI — Tercatat · Kasbon 1' && kabarKiriman({ antre: true }, 'Tersimpan') === ANTRE
    && kabarKiriman(null, 'Rework tercatat: 2 kg') === 'Rework tercatat: 2 kg' && kabarKiriman({ antre: 2 }, 'Rework tercatat: 2 kg') === ANTRE + ' — Rework tercatat: 2 kg',
    J([kabarKiriman({ antre: true }, 'Tercatat · Kasbon 1'), kabarKiriman({ antre: true }, 'Tersimpan')]));
}

// ---- 2 · kiriman bertahap membawa tanda antre
var BT = {};
setelPenulis(PENULIS.antre); tulisBertahap('uji antre', R_KELOMPOK().kelompok).then(function (r) { BT.antre = r; });
drainMicrotasks(); setelPenulis(PENULIS.ok); tulisBertahap('uji ok', R_KELOMPOK().kelompok).then(function (r) { BT.ok = r; }); drainMicrotasks(); setelPenulis(null);
setelPenulis(null); tulisBertahap('uji simulasi', R_KELOMPOK().kelompok).then(function (r) { BT.sim = r; }); drainMicrotasks();
ok('bertahap di mode cadangan (tanpa penulis Firestore): hasil membawa simulasi → kabar "SIMULASI — …" sama dengan kiriman tunggal (dulu jalur bertahap berbunyi seperti kejadian sungguhan)',
  !!BT.sim && BT.sim.ok === true && BT.sim.simulasi === true && kabarKiriman(BT.sim, 'Tercatat · contoh bertahap') === 'SIMULASI — Tercatat · contoh bertahap', J(BT.sim));
ok('bertahap: potongan yang masih antre → hasil membawa antre (dulu "ok" polos = layar berkata selesai); server mengaku → tanpa antre',
  !!BT.antre && BT.antre.ok === true && BT.antre.antre > 0 && !!BT.ok && BT.ok.ok === true && !BT.ok.antre, J(BT));

// ---- 3 · penolong tulis tiap layar (sumber asli, toko.js asli, penulis tiruan)
var HASIL = {};
function coba(nama, buat, keadaan, r) {
  var kabar = {}; var set = function (p) { Object.assign(kabar, p); };
  var f = buat(set); setelPenulis(PENULIS[keadaan]);
  var jadi; f(r).then(function (x) { jadi = x; }); drainMicrotasks(); setelPenulis(null);
  HASIL[nama + '|' + keadaan] = { kabar: String(kabar.kabar || ''), awas: !!kabar.kabarAwas, jadi: jadi };
  return HASIL[nama + '|' + keadaan];
}
PENOLONG.forEach(function (p) {
  if (!p.buat) { ok('penolong tulis ' + p.nama + ' terbaca dari sumber', false); return; }
  var A = coba(p.nama, p.buat, 'antre', R_CONTOH()), O = coba(p.nama, p.buat, 'ok', R_CONTOH()), T = coba(p.nama, p.buat, 'tolak', R_CONTOH());
  ok(p.nama + ': kiriman antre → kabar "' + ANTRE + '", tanpa "Tercatat"; server mengaku → kabar susunan apa adanya; ditolak → DITOLAK (awas)',
    A.kabar.indexOf(ANTRE) === 0 && A.kabar.indexOf('Tercatat') < 0 && /contoh 1\.000/.test(A.kabar) && O.kabar === 'Tercatat · contoh 1.000' && /^DITOLAK/.test(T.kabar) && T.awas, J([A.kabar, O.kabar, T.kabar]));
  if (p.bertahap) { var B = coba(p.nama + '-bertahap', p.buat, 'antre', R_KELOMPOK()); var BO = coba(p.nama + '-bertahap', p.buat, 'ok', R_KELOMPOK());
    ok(p.nama + ': jalur BERTAHAP (r.kelompok) yang masih antre → kabar antre; yang sampai → kabar apa adanya', B.kabar.indexOf(ANTRE) === 0 && B.kabar.indexOf('Tercatat') < 0 && BO.kabar.indexOf('Tercatat · contoh bertahap') === 0, J([B.kabar, BO.kabar])); }
});
var U = susunKeluar({ untuk: 'toko', dari: 'dompet', perlu: 'Bensin antar', ketik: '30.000' }, { tanggal: '2026-09-24', jam: '10:00', kini: '2026-09-24T03:00:00.000Z', idUnik: function () { return 'u-' + Math.random(); } });
var pUang = PENOLONG.filter(function (p) { return p.nama === 'uang'; })[0];
if (pUang && pUang.buat) { var UA = coba('uang-susunKeluar', pUang.buat, 'antre', U), UO = coba('uang-susunKeluar', pUang.buat, 'ok', U);
  ok('Uang › uang keluar (susunKeluar asli): kabar susunan "Tercatat · …"; selama antre layar berkata menunggu server', /^Tercatat · /.test(U.patch.kabar) && UA.kabar.indexOf(ANTRE + ' — ') === 0 && UA.kabar.indexOf('Tercatat') < 0 && UO.kabar === U.patch.kabar, J([U.patch.kabar, UA.kabar])); }

// ---- 3b · paket B (2 Des 2026): "Sedang menyimpan…" SEJAK ketukan pertama — kabar SAAT penulis Firestore dipanggil
var MENYIMPAN = typeof KABAR_MENYIMPAN === 'string' ? KABAR_MENYIMPAN : null;
ok('toko.js: KABAR_MENYIMPAN = "Sedang menyimpan…"', MENYIMPAN === 'Sedang menyimpan…', MENYIMPAN);
function saat(buat, r, tanpaKabar, awal) { var kabar = Object.assign({}, awal || {}); var pernah = false; var set = function (p) { if (p && p.kabar === MENYIMPAN) pernah = true; Object.assign(kabar, p); }; var dicatat = null;
  setelPenulis({ tulis: function () { if (!dicatat) dicatat = { kabar: kabar.kabar, awas: kabar.kabarAwas, kp: kabar.kpPembalik }; return Promise.resolve({ ok: true }); } });
  var f = buat(set); try { f(r, tanpaKabar).then(function () {}, function () {}); } catch (e) { /* susunan rusak */ } drainMicrotasks(); setelPenulis(null); return { dicatat: dicatat, akhir: kabar, pernah: pernah }; }
PENOLONG.forEach(function (p) { if (!p.buat) return;
  var X = saat(p.buat, R_CONTOH(), undefined, { kabar: 'kabar lama', kabarAwas: true, kpPembalik: 'cocok' });
  ok(p.nama + ': SAAT penulis dipanggil kabar = "Sedang menyimpan…" (bukan merah)' + (p.nama === 'stok' ? ', tombol pembalik basi ikut hilang' : ''),
    !!X.dicatat && X.dicatat.kabar === MENYIMPAN && !X.dicatat.awas && (p.nama !== 'stok' || X.dicatat.kp === null), J(X.dicatat));
  if (p.nama !== 'jualUrung') { var T = saat(p.buat, { tolak: 'Contoh ditolak' });
    ok(p.nama + ': susunan DITOLAK → tidak pernah "Sedang menyimpan…"', T.akhir.kabar === 'Contoh ditolak' && T.dicatat === null && !T.pernah, J(T)); }
  if (p.bertahap) { var B = saat(p.buat, R_KELOMPOK());
    ok(p.nama + ': jalur BERTAHAP juga berkata "Sedang menyimpan…" sejak awal', !!B.dicatat && B.dicatat.kabar === MENYIMPAN, J(B.dicatat)); }
});
var pH = PENOLONG.filter(function (p) { return p.nama === 'harga'; })[0];
if (pH && pH.buat) { var K0 = saat(pH.buat, { dokumen: [], patch: { kabar: 'Tidak ada yang berubah' } });
  ok('Harga: kiriman kosong → tidak memasang "Sedang menyimpan…"', K0.dicatat === null && !K0.pernah, J(K0)); }
['uang', 'laporan'].forEach(function (n) { var p = PENOLONG.filter(function (q) { return q.nama === n; })[0]; if (!p || !p.buat) return;
  var Q = saat(p.buat, R_CONTOH(), true, { kabar: 'kabar lama' });
  ok(n + ': tulis(r, tanpaKabar) → kabar layar tidak disentuh (juga tidak "Sedang menyimpan…")', !!Q.dicatat && Q.dicatat.kabar === 'kabar lama' && Q.akhir.kabar === 'kabar lama', J(Q)); });

// ---- 4 · Menu › lanjutkan kiriman bertahap
if (LANJUT) {
  var lanjut = function (keadaan) { var kabar = {}; var set = function (p) { Object.assign(kabar, p); };
    simpanBertahapUji({ id: 'bt-uji', judul: 'Contoh bertahap', pada: '2026-09-24T03:00:00.000Z', potongan: [{ dokumen: DOK('l1-' + keadaan), hapus: [] }, { dokumen: DOK('l2-' + keadaan), hapus: [] }], sudah: 0 });
    var f = LANJUT(set); setelPenulis(PENULIS[keadaan]); f(); drainMicrotasks(); setelPenulis(null); return String(kabar.kabar || ''); };
  var LA = lanjut('antre'), LO = lanjut('ok');
  ok('Menu › lanjutkan bertahap: potongan antre → kabar menunggu server, bukan "selesai" polos; sampai → "Kiriman bertahap selesai"', LA.indexOf(ANTRE) === 0 && /^Kiriman bertahap selesai/.test(LO), J([LA, LO]));
} else ok('Menu: penangan lanjutBertahap terbaca dari sumber', false);

// ---- 5 · pil kepala (app.js statusRingkas)
var PIL = {};
if (typeof statusRingkas === 'function') {
  var pil = function (nama, fb) { statusFb = fb; PIL[nama] = statusRingkas(); };
  var dasar = { masuk: true, koleksiSiap: 56, koleksiTotal: 56, menunggu: 0, offline: false, galat: '', ditolak: [], lokal: { belum: 0, ditolak: 0 } };
  pil('normal', dasar); pil('menunggu', Object.assign({}, dasar, { menunggu: 1, lokal: { belum: 1, ditolak: 0 } })); pil('memuat', Object.assign({}, dasar, { koleksiSiap: 10 }));
  pil('ditolak', Object.assign({}, dasar, { galat: 'tulis ditolak: permission-denied', lokal: { belum: 0, ditolak: 2 } })); pil('ditolakOffline', Object.assign({}, dasar, { offline: true, lokal: { belum: 3, ditolak: 1 } }));
  ok('pil: kiriman DITOLAK server tampil di pil tiap layar ("2 DITOLAK server"), juga tanpa internet; normal / menunggu / memuat tidak berubah',
    PIL.normal === 'OWNER' && PIL.menunggu === 'OWNER · menunggu server' && PIL.memuat === 'OWNER · memuat…' && PIL.ditolak === 'OWNER · 2 DITOLAK server' && PIL.ditolakOffline === 'OWNER · 1 DITOLAK server · tanpa internet', J(PIL));
} else ok('app.js: statusRingkas terbaca', false);
print(J({ cek: CEK, contoh: HASIL['uang-susunKeluar|antre'] || null }));
"""


# ---- paket B (2 Des 2026) · ketukan ganda: dom.js delegasi ASLI (dibundel tanpa impor), akar/elemen/jam tiruan ----
KETUK = r"""
var CEK = [], J = JSON.stringify;
function ok(nama, syarat, ket) { CEK.push([nama, !!syarat, syarat ? '' : String(ket || '')]); }
var console = { log: function () {}, error: function () {}, warn: function () {} };
// jam & penunda tiruan: setTimeout hanya mencatat; majukan(ms) menjalankan yang jatuh tempo lalu menghabiskan microtask
var __T = 0, __PENUNDA = [];
var setTimeout = function (f, ms) { __PENUNDA.push({ t: __T + (ms || 0), f: f }); return __PENUNDA.length; };
var clearTimeout = function () {};
function majukan(ms) { __T += ms; var siap = __PENUNDA.filter(function (x) { return x.t <= __T; }); __PENUNDA = __PENUNDA.filter(function (x) { return x.t > __T; });
  siap.sort(function (a, b) { return a.t - b.t; }).forEach(function (x) { x.f(); }); drainMicrotasks(); }
var CustomEvent = function (jenis, o) { this.type = jenis; this.detail = (o || {}).detail; this.bubbles = !!(o || {}).bubbles; };
function buatAkar(peta) {
  var akar = { dengar: {}, kejadian: [] };
  akar.addEventListener = function (j, f) { (akar.dengar[j] = akar.dengar[j] || []).push(f); };
  akar.contains = function () { return true; };
  akar.dispatchEvent = function (e) { akar.kejadian.push(e); return true; };
  akar.kirim = function (j, ev) { (akar.dengar[j] || []).forEach(function (f) { f(ev); }); };
  akar.ditahan = function () { return akar.kejadian.filter(function (e) { return e.type === 'aksi-ditahan'; }).length; };
  akar.galat = function () { return akar.kejadian.filter(function (e) { return e.type === 'galat-aksi'; }).length; };
  delegasi(akar, peta); return akar;
}
function elemen(dataset, nilai) { var el = { dataset: dataset, value: nilai || '' };
  el.closest = function (sel) { var m = /^\[data-(\w+)\]$/.exec(sel); return m && Object.prototype.hasOwnProperty.call(el.dataset, m[1]) ? el : null; }; return el; }
function klik(akar, el) { akar.kirim('click', { target: el, preventDefault: function () {} }); drainMicrotasks(); }
function enter(akar, el) { akar.kirim('keydown', { key: 'Enter', target: el, preventDefault: function () {} }); drainMicrotasks(); }
function ketik(akar, el) { akar.kirim('input', { target: el }); drainMicrotasks(); }
function janji() { var d = {}; d.p = new Promise(function (a, b) { d.terima = a; d.tolak = b; }); return d; }
// penangan async yang menggantung sampai janjinya diselesaikan dari uji: n = berapa kali penangan JALAN, d = janji terakhir
function gantung() { var g = { n: 0, d: null, arg: [] }; g.f = function (a) { g.n += 1; g.arg.push(a); g.d = janji(); return g.d.p; }; return g; }

// U1 · klik ×2 pada aksi async yang menggantung → penangan 1×, 'aksi-ditahan' 1× (membawa nama aksinya)
var A1 = gantung(), R1 = buatAkar({ simpan: A1.f }), T1 = elemen({ aksi: 'simpan' });
klik(R1, T1); klik(R1, T1);
ok('ketukan ganda U1: tombol simpan async diketuk dua kali selama kirimannya belum selesai → penangan jalan SEKALI, ketukan kedua hanya mengirim "aksi-ditahan"',
  A1.n === 1 && R1.ditahan() === 1 && R1.kejadian[0].detail.aksi === 'simpan' && R1.kejadian[0].bubbles, J({ n: A1.n, ditahan: R1.ditahan() }));
// U2 · sesudah janji berhasil → klik lagi jalan
A1.d.terima({ antre: true }); drainMicrotasks(); klik(R1, T1);
ok('ketukan ganda U2: sesudah kirimannya selesai (antre) tombol yang sama jalan lagi', A1.n === 2 && R1.ditahan() === 1, J({ n: A1.n }));
A1.d.terima({ ok: true }); drainMicrotasks();
// U3 · janji ditolak → penahan lepas, 'galat-aksi' terkirim, klik lagi jalan
var A3 = gantung(), R3 = buatAkar({ simpan: A3.f }), T3 = elemen({ aksi: 'simpan' });
klik(R3, T3); A3.d.tolak(new Error('uji ditolak')); drainMicrotasks(); var g3 = R3.galat(); klik(R3, T3);
ok('ketukan ganda U3: janji penangan DITOLAK → pita galat tetap dikirim ("galat-aksi") dan penahan lepas, ketukan berikutnya jalan',
  g3 === 1 && A3.n === 2 && R3.ditahan() === 0, J({ galat: g3, n: A3.n, ditahan: R3.ditahan() }));
// U4 · janji berhasil membawa {gagal} atau false → tetap lepas
var A4 = gantung(), R4 = buatAkar({ simpan: A4.f }), T4 = elemen({ aksi: 'simpan' });
klik(R4, T4); A4.d.terima({ gagal: true, pesan: 'ditolak server' }); drainMicrotasks(); klik(R4, T4); var n4a = A4.n;
A4.d.terima(false); drainMicrotasks(); klik(R4, T4);
ok('ketukan ganda U4: kiriman yang selesai dengan hasil {gagal} atau false juga melepas penahan (tombol bisa dicoba lagi)', n4a === 2 && A4.n === 3 && R4.ditahan() === 0, J({ n4a: n4a, n: A4.n }));
// U5 · Enter di kotak isian data-enter=X lalu klik tombol data-aksi=X → satu kunci, penangan 1×
var A5 = gantung(), R5 = buatAkar({ psDpSimpan: A5.f, psDpKetik: function () {} });
var I5 = elemen({ ketik: 'psDpKetik', enter: 'psDpSimpan' }, '500.000'), B5 = elemen({ aksi: 'psDpSimpan' });
enter(R5, I5); klik(R5, B5);
ok('ketukan ganda U5: Enter di kotak uang muka lalu ketuk tombol SIMPAN-nya (kunci sama, atribut penunjuk jalan dibuang) → penangan jalan SEKALI',
  A5.n === 1 && R5.ditahan() === 1, J({ n: A5.n, ditahan: R5.ditahan() }));
// U6 · dua aksi berbeda bersamaan → dua-duanya jalan
var A6a = gantung(), A6b = gantung(), R6 = buatAkar({ mSimpan: A6a.f, aSimpan: A6b.f });
klik(R6, elemen({ aksi: 'mSimpan' })); klik(R6, elemen({ aksi: 'aSimpan' }));
ok('ketukan ganda U6: tombol lain (aksi berbeda) tidak ikut ditahan', A6a.n === 1 && A6b.n === 1 && R6.ditahan() === 0, J([A6a.n, A6b.n]));
// U7 · aksi sama, data-merk A lalu B → dua-duanya jalan; A lalu A → sekali
var A7 = gantung(), R7 = buatAkar({ bukaKarung: A7.f });
klik(R7, elemen({ aksi: 'bukaKarung', merk: 'Angsa' })); klik(R7, elemen({ aksi: 'bukaKarung', merk: 'IR64' })); var n7a = A7.n;
klik(R7, elemen({ aksi: 'bukaKarung', merk: 'Angsa' }));
ok('ketukan ganda U7: Buka karung Angsa lalu IR64 → dua-duanya jalan (data-* ikut kunci); Angsa lagi selama yang pertama menunggu → ditahan',
  n7a === 2 && A7.n === 2 && R7.ditahan() === 1 && A7.arg[0].merk === 'Angsa' && A7.arg[1].merk === 'IR64', J({ n7a: n7a, n: A7.n, ditahan: R7.ditahan() }));
// U8 · penangan sinkron ×2 → 2×
var n8 = 0, R8 = buatAkar({ geser: function () { n8 += 1; } }), T8 = elemen({ aksi: 'geser' });
klik(R8, T8); klik(R8, T8);
ok('ketukan ganda U8: penangan SINKRON (tanpa janji) diketuk dua kali → jalan dua kali, tidak pernah ditahan', n8 === 2 && R8.ditahan() === 0, J({ n: n8 }));
// U9 · galat sinkron → tidak memasang penahan
var n9 = 0, R9 = buatAkar({ jatuh: function () { n9 += 1; throw new Error('uji sinkron'); } }), T9 = elemen({ aksi: 'jatuh' });
klik(R9, T9); klik(R9, T9);
ok('ketukan ganda U9: penangan yang jatuh SINKRON → galat dikabarkan tiap kali, tidak memasang penahan', n9 === 2 && R9.galat() === 2 && R9.ditahan() === 0, J({ n: n9, galat: R9.galat() }));
// U10 · data-ketik async → tidak pernah ditahan
var A10 = gantung(), R10 = buatAkar({ cari: A10.f }), I10 = elemen({ ketik: 'cari' }, 'ang');
ketik(R10, I10); ketik(R10, I10); ketik(R10, I10);
ok('ketukan ganda U10: ketikan (data-ketik) dengan penangan async tidak pernah ditahan', A10.n === 3 && R10.ditahan() === 0, J({ n: A10.n }));
// U11 · janji tak pernah selesai → katup 60.000 ms; janji lama yang selesai belakangan TIDAK melepas penahan baru
var A11 = gantung(), R11 = buatAkar({ simpan: A11.f }), T11 = elemen({ aksi: 'simpan' });
klik(R11, T11); var d11a = A11.d; majukan(BATAS_TAHAN_MS - 1); klik(R11, T11); var n11a = A11.n;
majukan(1); klik(R11, T11); var n11b = A11.n; var d11b = A11.d;
d11a.terima({ ok: true }); drainMicrotasks(); klik(R11, T11); var n11c = A11.n;
d11b.terima({ ok: true }); drainMicrotasks(); klik(R11, T11);
ok('ketukan ganda U11: janji yang tak pernah selesai menahan tombol paling lama BATAS_TAHAN_MS (60 detik), sesudahnya ketukan jalan lagi',
  BATAS_TAHAN_MS === 60000 && n11a === 1 && n11b === 2, J({ n11a: n11a, n11b: n11b }));
ok('ketukan ganda U11: janji LAMA yang selesai belakangan tidak melepas penahan ketukan yang baru (tanda per penahanan)', n11c === 2 && A11.n === 3, J({ n11c: n11c, n: A11.n }));
// U12 · kunciKetukan hanya membuang aksi/enter/ketik; urutan data-* tidak menentukan
var K12 = kunciKetukan('bukaKarung', { aksi: 'bukaKarung', enter: 'x', ketik: 'y', merk: 'Angsa', b: '2' });
ok('ketukan ganda U12: kunciKetukan = nama + data-* terurut, hanya data-aksi/enter/ketik yang dibuang',
  K12 === 'bukaKarung|' + J({ b: '2', merk: 'Angsa' }) && kunciKetukan('x', { merk: 'A', b: '2' }) === kunciKetukan('x', { b: '2', merk: 'A' })
  && kunciKetukan('x', { aksi: 'x' }) === kunciKetukan('x', { ketik: 'k', enter: 'x' }) && kunciKetukan('x', { merk: 'A' }) !== kunciKetukan('x', { merk: 'B' }), K12);
print(J({ cek: CEK }));
"""


# ---- KD-5 (8 Des 2026) · gambar ulang kotak isian: dom.js morfAnak/morfSimpul ASLI atas simpul tiruan yang meniru peramban — kotak isian punya
# bendera "sudah diubah" (dirty): selama belum, .value = teks anak (TEXTAREA) / atribut value (INPUT); begitu .value disetel, teks anak / atribut tidak
# lagi mengubahnya. Teks contoh, bukan data toko.
MORF = r"""
var CEK = [], J = JSON.stringify;
function ok(nama, syarat, ket) { CEK.push([nama, !!syarat, syarat ? '' : String(ket || '')]); }
function __saudara(n) { Object.defineProperty(n, 'nextSibling', { get: function () { var p = n.parentNode; return p ? (p.childNodes[p.childNodes.indexOf(n) + 1] || null) : null; } }); return n; }
function Teks(s) { return __saudara({ nodeType: 3, nodeName: '#text', nodeValue: s, parentNode: null }); }
function El(nama, atr, anak) {
  var e = __saudara({ nodeType: 1, nodeName: nama, _atr: [], childNodes: [], parentNode: null });
  Object.keys(atr || {}).forEach(function (k) { e._atr.push({ name: k, value: String(atr[k]) }); });
  Object.defineProperty(e, 'attributes', { get: function () { return e._atr.slice(); } });
  Object.defineProperty(e, 'firstChild', { get: function () { return e.childNodes[0] || null; } });
  Object.defineProperty(e, 'textContent', { get: function () { return e.childNodes.map(function (c) { return c.nodeType === 3 ? c.nodeValue : c.textContent; }).join(''); } });
  e.getAttribute = function (k) { var a = e._atr.filter(function (x) { return x.name === k; })[0]; return a ? a.value : null; };
  e.hasAttribute = function (k) { return e._atr.some(function (x) { return x.name === k; }); };
  e.setAttribute = function (k, v) { var a = e._atr.filter(function (x) { return x.name === k; })[0]; if (a) a.value = String(v); else e._atr.push({ name: k, value: String(v) }); };
  e.removeAttribute = function (k) { e._atr = e._atr.filter(function (x) { return x.name !== k; }); };
  e.insertBefore = function (n, ref) { if (n.parentNode) n.parentNode.removeChild(n); var i = ref ? e.childNodes.indexOf(ref) : e.childNodes.length; e.childNodes.splice(i, 0, n); n.parentNode = e; return n; };
  e.removeChild = function (n) { var i = e.childNodes.indexOf(n); if (i >= 0) e.childNodes.splice(i, 1); n.parentNode = null; return n; };
  if (nama === 'TEXTAREA' || nama === 'INPUT') {
    var kotor = false, isi = '';
    Object.defineProperty(e, 'value', { get: function () { return kotor ? isi : (nama === 'TEXTAREA' ? e.textContent : (e.getAttribute('value') || '')); }, set: function (v) { kotor = true; isi = String(v); } });
  }
  (anak || []).forEach(function (c) { e.insertBefore(c, null); });
  return e;
}
function __klon(n) { return n.nodeType === 3 ? Teks(n.nodeValue) : El(n.nodeName, n._atr.reduce(function (o, a) { o[a.name] = a.value; return o; }, {}), n.childNodes.map(__klon)); }
document.importNode = function (n) { return __klon(n); };
document.activeElement = null;
// layar tinjauan bulanan (contoh): dua kotak panjang + satu kotak angka; keadaan layar membawa isinya (anak pohon baru dimorf ke anak akar)
function layar(jalan, macet, angka) {
  return El('DIV', {}, [El('TEXTAREA', { 'data-ketik': 'tjKetik', 'data-kolom': 'jalan' }, [Teks(jalan)]), El('TEXTAREA', { 'data-ketik': 'tjKetik', 'data-kolom': 'macet' }, [Teks(macet)]),
    El('INPUT', angka === null ? { 'data-ketik': 'x' } : { 'data-ketik': 'x', value: angka })]);
}
var A = El('DIV', {}, []); morfAnak(A, layar('', '', '10'));
var T1 = A.childNodes[0], T2 = A.childNodes[1], I1 = A.childNodes[2];
// M1 · owner mengetik di kotak pertama (keadaan ikut), lalu pindah & mengetik di kotak kedua → gambar ulang selagi kotak pertama tidak difokus
document.activeElement = T1; T1.value = 'Listrik naik karena freezer baru'; morfAnak(A, layar('Listrik naik karena freezer baru', '', '10'));
document.activeElement = T2; T2.value = 'Pemasok contoh telat'; morfAnak(A, layar('Listrik naik karena freezer baru', 'Pemasok contoh telat', '10'));
ok('KD-5 M1: isi kotak panjang yang TIDAK sedang diketik tetap tampak sesudah gambar ulang (dulu kosong begitu pindah ke kotak lain)',
  T1.value === 'Listrik naik karena freezer baru' && T2.value === 'Pemasok contoh telat', J([T1.value, T2.value]));
// M2 · catatan lama dibuka (kotak baru, belum pernah diketik) lalu layar digambar ulang karena hal lain
var B = El('DIV', {}, []); document.activeElement = null; morfAnak(B, layar('Langkah lama: buka laci jam tujuh', '', '10'));
var U1 = B.childNodes[0]; morfAnak(B, layar('Langkah lama: buka laci jam tujuh', '', '12'));
ok('KD-5 M2: catatan lama yang baru dibuka tetap berisi sesudah gambar ulang — owner menambah kalimat DI BELAKANG isi lama, bukan di kotak yang tampak kosong',
  U1.value === 'Langkah lama: buka laci jam tujuh', J(U1.value));
// M3 · keadaan mengganti isi (mis. catatan lain dipilih) → kotak yang tidak difokus ikut berganti, termasuk yang sudah pernah diketik
morfAnak(A, layar('Catatan bulan lain', '', '10'));
ok('KD-5 M3: isi kotak panjang mengikuti keadaan yang berganti (kotak yang sudah pernah diketik pun)', T1.value === 'Catatan bulan lain' && T2.value === '', J([T1.value, T2.value]));
// M4 · kotak yang SEDANG diketik tidak disentuh
document.activeElement = T2; T2.value = 'sedang diketik'; morfAnak(A, layar('Catatan bulan lain', 'isi lama keadaan', '10'));
ok('KD-5 M4: kotak panjang yang sedang diketik tidak ditimpa (isi & kursornya milik pemakai)', T2.value === 'sedang diketik', J(T2.value));
// M5 · INPUT tetap mengikuti atribut value
document.activeElement = null; morfAnak(A, layar('Catatan bulan lain', 'isi lama keadaan', '25')); var i5a = I1.value; morfAnak(A, layar('Catatan bulan lain', 'isi lama keadaan', null));
ok('KD-5 M5: kotak isian satu baris (INPUT) tetap mengikuti atribut value — 25, lalu kosong saat atributnya hilang', i5a === '25' && I1.value === '' && T2.value === 'isi lama keadaan', J([i5a, I1.value, T2.value]));
print(J({ cek: CEK }));
"""


def periksa_morf(t):
    out, err = jsc(bundel_baru.PRELUDE + '\n' + bundel_baru.polos(t[DOM]) + '\n' + MORF)
    try: H = json.loads(out.split('\n')[-1])
    except Exception: return [('jsc jalan (gambar ulang kotak isian)', False, (err or out)[:600])]
    return [(n, ok, k) for n, ok, k in H['cek']]


def periksa_ketuk(t):
    js = bundel_baru.PRELUDE + '\n' + bundel_baru.polos(t[DOM]) + '\n' + KETUK
    out, err = jsc(js)
    try: H = json.loads(out.split('\n')[-1])
    except Exception: return [('jsc jalan (ketukan ganda)', False, (err or out)[:600])]
    c = [(n, ok, k) for n, ok, k in H['cek']] + periksa_morf(t)
    c.append(("app.js: ketukan yang ditahan diberi kabar sebentar (pendengar 'aksi-ditahan' → kabarSebentar), tidak diam",
              re.search(r"document\.addEventListener\('aksi-ditahan',\s*\(\)\s*=>\s*kabarSebentar\('", t['baru/js/app.js']) is not None, ''))
    return c


def susun(t):
    js = _bundel(t)
    P = penolong(t); bagian = []
    for n in ['stok', 'uang', 'harga', 'pelanggan', 'menu', 'laporan', 'wadah', 'jualUmum', 'jualSetelan', 'jualPesanan', 'jualUrung']:
        nama_f = {'wadah': 'tulisWadah', 'jualUmum': 'tulisUmum', 'jualSetelan': 'tulisSetelan', 'jualPesanan': 'tulisPesanan', 'jualUrung': 'kirimUrung'}.get(n, 'tulis')
        buat = ('function (set) {\n' + P[n] + '\n  return ' + nama_f + ';\n}') if P[n] else 'null'
        bagian.append('{ nama: %s, bertahap: %s, buat: %s }' % (json.dumps(n), 'true' if n in ('stok', 'pelanggan') else 'false', buat))
    lanjut = potong(t['baru/js/layar/menu.js'], r'\n    lanjutBertahap: (async \(\) => \{.*?\}),\n')
    app = t['baru/js/app.js']
    label = potong(app, r'\n(const labelAkun = \(\) => \{.*?\};\n)'); ringkas = potong(app, r'\n(function statusRingkas\(\) \{\n.*?\n\}\n)')
    stub = ("var statusFb = {}; function akunKini() { return { jenis: 'owner', nama: 'Owner' }; } function bisaBekerja() { return true; }\n"
            "function simpanBertahapUji(r) { localStorage.setItem(KUNCI_BERTAHAP, JSON.stringify(r)); }\n")
    return (JAM + js + '\n' + stub + label + ringkas + '\nvar PENOLONG = [' + ',\n'.join(bagian) + '];\n'
            + 'var LANJUT = ' + (('function (set) { return ' + lanjut + '; }') if lanjut else 'null') + ';\n' + SKENARIO)


def _bundel(t):
    return '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(t[m]) for m in MODUL])


def jsc(kode):
    fd, p = tempfile.mkstemp(suffix='.js'); os.write(fd, kode.encode('utf-8')); os.close(fd)
    try:
        r = subprocess.run([JSC, p], capture_output=True, text=True, timeout=60, env=dict(os.environ, TZ='Asia/Jakarta'))
        return r.stdout.strip(), r.stderr.strip()
    finally: os.unlink(p)


def periksa(t):
    c = []
    out, err = jsc(susun(t))
    try: H = json.loads(out.split('\n')[-1])
    except Exception: return [('jsc jalan', False, (err or out)[:600])], None
    c += [(n, ok, k) for n, ok, k in H['cek']]
    jl = t['baru/js/layar/jual.js']
    c.append(('Jual › batalkan nota & retur tanpa nota: kabar lewat kabarKiriman (antre = menunggu server), tidak ada lagi "SIMULASI —" buatan sendiri untuk kiriman',
              "kabar: kabarKiriman(h, 'Nota dibatalkan — '" in jl and "(h && h.simulasi ? 'SIMULASI — ' : '') + r.patch.kabar" not in jl, ''))
    app = t['baru/js/app.js']
    # JLC-8: simpan setelan label (Jual › Label & kartu › Atur label) lewat penolong tulisUmum (kabarKiriman) — dulu set(r.patch) polos: tanpa sinyal tetap "disimpan"
    lb = potong(jl, r'\n(    aksi\.lbAturSimpan = .*?\n)')
    c.append(('Jual › Atur label: simpan setelan label lewat tulisUmum (kabarKiriman → tanpa sinyal "menunggu server"), bukan set(r.patch) polos',
              'return tulisUmum(LB.susunAturLabel(a, tkWaktu()));' in lb and 'set(r.patch)' not in lb and 'await tulisDokumen' not in lb, lb[:200]))
    c.append(('app.js: layar Pelanggan ikut digambar ulang saat keadaan sambungan berubah (pilnya ikut berganti)', re.search(r'const GAMBAR_STATUS = \[[^\]]*\bpelanggan\.gambar\b', app) is not None, ''))
    # paket B (2 Des 2026): handler Jual yang menulis langsung — kabar menyimpan dipasang SEBELUM await tulisDokumen
    for nama, pola in (('catatReturTanpa', r'\n    catatReturTanpa: async \(\) => \{\n(.*?)\n    \},\n'), ('catatRetur', r'\n    catatRetur: async \(\) => \{\n(.*?)\n    \},\n'),
                       ('batalkanNota', r'\n    batalkanNota: async \(\) => \{\n(.*?)\n    \},\n')):
        b = potong(jl, pola); i = b.find('set({ kabar: KABAR_MENYIMPAN'); j = b.find('await tulisDokumen')
        c.append(('Jual › ' + nama + ': "Sedang menyimpan…" dipasang SEBELUM await tulisDokumen', bool(b) and 0 <= i < j, 'menyimpan@%d await@%d' % (i, j)))
    c.append(('Jual: pita di dalam lembar (pitaTolak) juga menggambar "Sedang menyimpan…" (tanpa merah); lembar retur & retur tanpa nota memakainya',
              "s.kabar && (s.kabarAwas || s.kabar === KABAR_MENYIMPAN) ? h`<div class=\"pita-info ${s.kabarAwas ? 'awas' : ''}\" data-k=\"kabar-${k}\">" in jl and jl.count("${pitaTolak(s, 'retur')}") == 2, ''))
    for pn in PANEL:
        tp = t[pn]; tl = potong(tp, r'\n(  async function tulis\(r, sesudah\) \{\n.*?\n  \}\n)'); i = tl.find('set({ kabar: KABAR_MENYIMPAN'); j = tl.find('await tulisDokumen')
        gl = potong(tp, r'\n(  function gambarLembar\(s, muncul, kepala, L1\) \{\n.*?\n  \}\n)')
        c.append((pn.split('/')[-1] + ': tulis memasang "Sedang menyimpan…" sebelum await; lembar menggambar pita kabar (menyimpan + DITOLAK) di dalam lembar',
                  0 <= i < j and "(s.kabar && (s.kabarAwas || s.kabar === KABAR_MENYIMPAN)" in tp and gl.count('${pitaKabar(s)}') == (2 if 'antar' in pn else 1), 'menyimpan@%d await@%d pita %d' % (i, j, gl.count('${pitaKabar(s)}'))))
    c += periksa_ketuk(t)
    return c, H.get('contoh')


KONTROL = [
    ('bertahap membuang tanda antre', {'baru/js/data/toko.js': [("if (h && h.antre) antre += 1;", '')]}),
    ('kalimat bersama memperlakukan antre = sampai', {'baru/js/data/toko.js': [("if (!(x && x.antre)) return k;", 'return k;')]}),
    ('kalimat bersama tidak membuang "Tercatat"', {'baru/js/data/toko.js': [("const sisa = k.replace(/^(Tercatat|Tersimpan)(\\s*[·—:.]\\s*|$)/, '');", 'const sisa = k;')]}),
    ('Stok kembali ke kabar lama', {'baru/js/layar/stok.js': [("kabar: kabarKiriman(x, r.patch.kabar) + (x && x.potongan > 1", "kabar: (x && x.simulasi ? 'SIMULASI — ' : '') + r.patch.kabar + (x && x.potongan > 1")]}),
    ('Uang kembali ke kabar lama', {'baru/js/layar/uang.js': [("kabar: kabarKiriman(x, (r.patch || {}).kabar || ''), kabarAwas", "kabar: (x && x.simulasi ? 'SIMULASI — ' : '') + ((r.patch || {}).kabar || ''), kabarAwas")]}),
    ('Harga kembali ke kabar lama', {'baru/js/layar/harga.js': [("kabar: kabarKiriman(x, (r.patch || {}).kabar || ''), kabarAwas", "kabar: (x && x.simulasi ? 'SIMULASI — ' : '') + ((r.patch || {}).kabar || ''), kabarAwas")]}),
    ('Pelanggan kembali ke kabar lama', {'baru/js/layar/pelanggan.js': [("kabar: kabarKiriman(x, (r.patch && r.patch.kabar) || 'Tersimpan') + (tahap > 1", "kabar: (x && x.simulasi ? 'SIMULASI — ' : '') + ((r.patch && r.patch.kabar) || 'Tersimpan') + (tahap > 1")]}),
    ('Menu kembali ke kabar lama', {'baru/js/layar/menu.js': [("kabar: kabarKiriman(x, (r.patch && r.patch.kabar) || 'Tersimpan') })); return true; }", "kabar: (x && x.simulasi ? 'SIMULASI — ' : '') + ((r.patch && r.patch.kabar) || 'Tersimpan') })); return true; }")]}),
    ('Laporan kembali ke kabar lama', {'baru/js/layar/laporan.js': [("kabar: kabarKiriman(x, (r.patch || {}).kabar || ''), kabarAwas", "kabar: (x && x.simulasi ? 'SIMULASI — ' : '') + ((r.patch || {}).kabar || ''), kabarAwas")]}),
    ('panel isi ulang wadah (Jual) kembali ke kabar lama', {'baru/js/layar/jual.js': [("set(Object.assign({}, r.patch, { kabar: kabarKiriman(x, r.patch.kabar) })); return true; }", "set(Object.assign({}, r.patch, { kabar: (x && x.simulasi ? 'SIMULASI — ' : '') + r.patch.kabar })); return true; }")]}),
    ('Menu lanjutkan bertahap berkata selesai polos', {'baru/js/layar/menu.js': [("kabarKiriman(r, 'Kiriman bertahap selesai (' + (r.total || 0) + ' tahap)')", "'Kiriman bertahap selesai (' + (r.total || 0) + ' tahap)'")]}),
    ('Jual tulisUmum kembali ke kabar lama', {'baru/js/layar/jual.js': [("      if (h && h.gagal) return set({ kabar: 'DITOLAK: ' + h.pesan, kabarAwas: true });\n      set(Object.assign({}, r.patch, { kabar: kabarKiriman(h, r.patch.kabar) }));\n    } catch (e) { set({ kabar: 'GAGAL menulis: '", "      if (h && h.gagal) return set({ kabar: 'DITOLAK: ' + h.pesan, kabarAwas: true });\n      set(Object.assign({}, r.patch, { kabar: (h && h.simulasi ? 'SIMULASI — ' : '') + r.patch.kabar }));\n    } catch (e) { set({ kabar: 'GAGAL menulis: '")]}),
    ('JLC-8: Atur label kembali set(r.patch) polos sesudah tulisDokumen', {'baru/js/layar/jual.js': [("    aksi.lbAturSimpan = () => { const a = S().lbAtur; if (!a) return; return tulisUmum(LB.susunAturLabel(a, tkWaktu())); };", "    aksi.lbAturSimpan = async () => { const a = S().lbAtur; if (!a) return; const r = LB.susunAturLabel(a, tkWaktu()); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true }); const hsl = await tulisDokumen(r.dokumen); if (hsl && hsl.gagal) return set({ kabar: 'DITOLAK: ' + hsl.pesan, kabarAwas: true }); set(r.patch); };")]}),
    ('Jual tarik balik rincian kembali ke kabar lama', {'baru/js/layar/jual.js': [("{ kabar: kabarKiriman(h, r.patch.kabar + (h && h.potongan > 1 ? ' (dikirim ' + h.potongan + ' tahap)' : '')) }", "{ kabar: r.patch.kabar }")]}),
    ('Jual batalkan nota kembali ke kabar lama', {'baru/js/layar/jual.js': [("kabar: kabarKiriman(h, 'Nota dibatalkan — '", "kabar: ('Nota dibatalkan — '")]}),
    ('bertahap di mode cadangan kehilangan tanda simulasi', {'baru/js/data/toko.js': [("    if (h && h.simulasi) simulasi = true;\n", '')]}),
    ('pil tidak menyebut yang ditolak', {'baru/js/app.js': [("(tolak ? ' · ' + tolak + ' DITOLAK server' : '') + kirim", 'kirim')]}),
    ('pil: ditolak menelan "tanpa internet"', {'baru/js/app.js': [("(tolak ? ' · ' + tolak + ' DITOLAK server' : '') + kirim", "(tolak ? ' · ' + tolak + ' DITOLAK server' : kirim)")]}),
    ('Pelanggan tidak digambar ulang saat status berubah', {'baru/js/app.js': [('stok.gambar, pelanggan.gambar, menu.gambar', 'stok.gambar, menu.gambar')]}),
    # paket B (2 Des 2026) · ketukan ganda
    ('(a) penahan tidak memeriksa kunci yang masih berjalan', {DOM: [('if (kunci !== null && jalan.has(kunci)) {', 'if (false) {')]}),
    ('(b) penahan hanya lepas saat janji berhasil', {DOM: [('r.then(lepas, (e) => { lepas(); lapor(e); });', 'r.then(lepas, lapor);')]}),
    ('(c) kunci = nama aksi saja', {DOM: [("return String(nama) + '|' + JSON.stringify(isi);", 'return String(nama);')]}),
    ('(d) atribut penunjuk jalan ikut kunci', {DOM: [("const RUTE_KETUKAN = ['aksi', 'enter', 'ketik'];", 'const RUTE_KETUKAN = [];')]}),
    ('(e) ketikan ikut ditahan', {DOM: [('if (f) jalankan(el.dataset.ketik, f, [el.value, el, ev], null);', 'if (f) jalankan(el.dataset.ketik, f, [el.value, el, ev], kunciKetukan(el.dataset.ketik, el.dataset));')]}),
    ('(f) tanpa katup 60 detik', {DOM: [('        setTimeout(lepas, BATAS_TAHAN_MS);\n', '')]}),
    ('(g) katup tanpa tanda (janji lama melepas penahan baru)', {DOM: [('const lepas = () => { if (jalan.get(kunci) === tanda) jalan.delete(kunci); };', 'const lepas = () => { jalan.delete(kunci); };')]}),
    ('(h) penahan hanya lepas bila hasilnya benar', {DOM: [('r.then(lepas, (e) => { lepas(); lapor(e); });', 'r.then((v) => { if (v) lepas(); }, (e) => { lepas(); lapor(e); });')]}),
    ('(i) Enter memakai kunci kosong (tidak pernah ditahan)', {DOM: [('jalankan(el.dataset.enter, f, [el.value, el, ev], kunciKetukan(el.dataset.enter, el.dataset));', 'jalankan(el.dataset.enter, f, [el.value, el, ev], null);')]}),
    # paket B (2 Des 2026) · "Sedang menyimpan…"
    ('Stok tanpa kabar menyimpan', {'baru/js/layar/stok.js': [("set({ kabar: KABAR_MENYIMPAN, kabarAwas: false, kpPembalik: null });", "void 0;")]}),
    ('Stok kabar menyimpan tanpa membuang tombol pembalik', {'baru/js/layar/stok.js': [("set({ kabar: KABAR_MENYIMPAN, kabarAwas: false, kpPembalik: null });", "set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });")]}),
    ('Uang tanpa kabar menyimpan', {'baru/js/layar/uang.js': [("if (!tanpaKabar && ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length))) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "")]}),
    ('Uang memasang kabar menyimpan juga untuk tanpaKabar', {'baru/js/layar/uang.js': [("if (!tanpaKabar && ((r.dokumen", "if (((r.dokumen")]}),
    ('Harga tanpa kabar menyimpan', {'baru/js/layar/harga.js': [("    if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "")]}),
    ('Harga memasang kabar menyimpan untuk kiriman kosong', {'baru/js/layar/harga.js': [("    if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "    set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });")]}),
    ('Pelanggan tanpa kabar menyimpan', {'baru/js/layar/pelanggan.js': [("    if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "")]}),
    ('Menu tanpa kabar menyimpan', {'baru/js/layar/menu.js': [("    if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "")]}),
    ('Laporan tanpa kabar menyimpan', {'baru/js/layar/laporan.js': [("if (!tanpaKabar && ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length))) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "")]}),
    ('Jual tulisPesanan tanpa kabar menyimpan', {'baru/js/layar/jual.js': [("    if (r.dokumen && r.dokumen.length) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "")]}),
    ('Jual kirimUrung tanpa kabar menyimpan', {'baru/js/layar/jual.js': [("  async function kirimUrung(r, tambah) {\n    set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "  async function kirimUrung(r, tambah) {\n    void 0;")]}),
    ('Jual catatRetur: kabar menyimpan sesudah await (terlambat)', {'baru/js/layar/jual.js': [("      if (r.ikat) { const p = L.ikatTukar(S(), r.ikat); if (p.kabar) return set(p); return set(Object.assign({}, r.patch, p)); }\n      set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });", "      if (r.ikat) { const p = L.ikatTukar(S(), r.ikat); if (p.kabar) return set(p); return set(Object.assign({}, r.patch, p)); }\n      void 0;")]}),
    ('Jual pita lembar kembali hanya untuk DITOLAK', {'baru/js/layar/jual.js': [("(s.kabar && (s.kabarAwas || s.kabar === KABAR_MENYIMPAN) ? h`<div class=\"pita-info ${s.kabarAwas ? 'awas' : ''}\" data-k=\"kabar-${k}\">", "(s.kabar && s.kabarAwas ? h`<div class=\"pita-info ${s.kabarAwas ? 'awas' : ''}\" data-k=\"kabar-${k}\">")]}),
    ('panel Antar tanpa pita kabar di lembar', {'baru/js/layar/antar-panel.js': [("' · surat jalan lahir bersama notanya (Bayar › Antar)')}\n        ${pitaKabar(s)}\n", "' · surat jalan lahir bersama notanya (Bayar › Antar)')}\n")]}),
    # KD-5 (8 Des 2026) · gambar ulang kotak isian
    ('KD-5: TEXTAREA kembali membaca atribut value (kotak panjang dikosongkan)', {DOM: [("    const v = lama.nodeName === 'TEXTAREA' ? baru.textContent : (baru.getAttribute('value') || '');", "    const v = baru.getAttribute('value') || '';")]}),
    ('KD-5: INPUT ikut membaca teks anak (atribut value diabaikan)', {DOM: [("    const v = lama.nodeName === 'TEXTAREA' ? baru.textContent : (baru.getAttribute('value') || '');", "    const v = baru.textContent;")]}),
    ('KD-5: kotak yang sedang diketik ikut ditimpa', {DOM: [("  if ((lama.nodeName === 'INPUT' || lama.nodeName === 'TEXTAREA') && !fokus) {", "  if (lama.nodeName === 'INPUT' || lama.nodeName === 'TEXTAREA') {")]}),
    ('(j) app.js tidak mendengar aksi-ditahan', {'baru/js/app.js': [("document.addEventListener('aksi-ditahan', () => kabarSebentar(", "document.addEventListener('aksi-ditahan-x', () => kabarSebentar(")]}),
]


def main():
    if not os.path.exists(JSC): print('jsc tidak ada — uji dilewati' + (' (CI: GAGAL)' if os.environ.get('CI') else '')); return 2 if os.environ.get('CI') else 0
    if '--kontrol' in sys.argv:
        diam = []; dasar = {n for n, ok, k in periksa(baca())[0] if ok}
        for nama, g in KONTROL:
            gagal = [n for n, ok, k in periksa(baca(g))[0] if not ok and (n in dasar or n == 'jsc jalan')]
            print(('BERBUNYI ' if gagal else 'DIAM     ') + nama + ('  → ' + gagal[0][:110] if gagal else ''))
            if not gagal: diam.append(nama)
        print('kontrol: %d/%d berbunyi' % (len(KONTROL) - len(diam), len(KONTROL))); return 3 if diam else 0
    hasil, contoh = periksa(baca())
    for n, ok, k in hasil:
        if not ok: print('GAGAL:', n, '→', str(k)[:400])
    if contoh: print('contoh Uang (antre):', contoh['kabar'])
    lulus = sum(1 for _, ok, _ in hasil if ok); print('%d lulus · %d gagal' % (lulus, len(hasil) - lulus))
    return 0 if lulus == len(hasil) else 1


if __name__ == '__main__':
    sys.exit(main())
