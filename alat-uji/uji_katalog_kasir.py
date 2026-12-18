#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_katalog_kasir.py — putaran 25c Bagian A: KATALOG KASIR (ringkasanKasir/aktif) DITERBITKAN /baru/, bentuk tetap (keputusan owner 27 Sep 2026).

PENSIUN SISTEM LAMA (owner 3 Okt 2026): index.html & kasir.html kini halaman pengalih tanpa script; versi terakhirnya di tag git sistem-lama-terakhir
(commit 48a694d). Yang dulu dibaca dari teksnya kini: penyusun isi = susunIsiKatalogKasir di baru/js/mesin/pembantu.js yang TERKUNCI SIDIK
(alat-uji/pembantu.sha256 — dicatat saat byte-sama dengan index.html 48a694d); kunci dokumen terbitkanRingkasanKasir() DIBEKUKAN di KUNCI_LAMA. DIHAPUS
bersama objeknya: penjaga tulis index.html (bagian 7 + kontrolnya), buku kecil bayar bon kasir.html (39b no. 4 / no. 3 / cara persis — jsc, statis &
kontrolnya), dan pemeriksaan waktu server katalog kasir darurat (K2: kunci bersama yang dibaca buku kecil kasir.html — kini tanpa pembaca).

STATIS:
  · penyusun isi di /baru/ (baru/js/mesin/pembantu.js) = susunIsiKatalogKasir() sistem lama: TERKUNCI SIDIK (pembantu.sha256)
  · dokumen: kunci & urutannya = terbitkanRingkasanKasir() sistem lama (KUNCI_LAMA, dibekukan dari tag; dibandingkan di jsc dengan kkDokumen)
  · firebase.js: katalog ditulis APA ADANYA (tanpa atribusi/jejak) di penulis pusat; penerbit otomatis lewat gerbang kkBolehTerbit, hanya kalau isinya
    berbeda; pendengar dokumen katalog hanya untuk owner; terbit tiap data berubah (dengarkan)
  · harga.js: terbit harga menyertakan katalog (kkSertakan) di kiriman yang SAMA
  · kasir darurat (izin owner 27 Sep): ambil katalog saat layar dinyalakan & tiap 5 menit; denyut membawa cap katalog; versi kasir darurat =
    VERSI sw-kasir.js = KK_VERSI_KASIR_TERBARU (/baru/) = kasir-v36 (18 Des, siapa yang jaga + PIN; v35 = temuan perburuan bug kasir darurat; v34 = tanda stok habis di tuts bernama; v33 = hemat baca: nota bercap jam server); lantai kunci bulan (KP_VERSI_KASIR_25B) tidak di atas versi yang disajikan
  · salinan uji peramban (dibangun TANPA peramban, owner 3 Okt, perkuat): script-src = hash halaman + hash skenario, tanpa 'unsafe-inline';
    tiap script sesudah meta ber-hash; penjaga pelanggaran CSP & palsu Firestore SEBELUM meta (uji_antrean_kasir.periksa_salinan)
JSC (KOTAK PASIR — angka & nama contoh; + cadangan toko kalau ada di _privat/, lokal saja):
  · isi /baru/ (kkIsi, dengan saringan arsip & wadah) == penyusun sistem lama untuk data yang sama — kotak pasir & cadangan toko
  · kunci dokumen = urutan sistem lama; pembanding tidak tertipu urutan kunci peta dari Firestore; server belum terbaca = "belum tahu"
  · terbit harga → katalog SESUDAH terbit ikut di daftar dokumen yang sama; cache tidak berubah; isinya = katalog sesudah kiriman ditulis
  · tiap kejadian di peta §2 (barang masuk, adukan, nota, bayar bon, beli kantong, terbit harga) membuat katalog "tertinggal"
  · gerbang terbit: owner · Firestore · online · tanpa koleksi ditolak · semua termuat · semua dari SERVER · katalog server terbaca
  · Beranda: "katalog kasir: diperbarui …", perubahan yang belum sampai, HP kasir versi lama, HP penjaga yang masih memegang katalog lama;
    perangkat kasir.html (pensiun) tidak disebut
PERAMBAN (Chrome headless, SATU peluncuran; kasir-darurat-nominal.html SUNGGUHAN + Firestore REST palsu; CSP salinan = CSP halaman + hash skenario
uji, TANPA 'unsafe-inline' — owner 3 Okt, perkuat; dulu dilonggarkan ke 'unsafe-inline'):
  · tiap pemuatan: tombol KANARI ber-onclick sebaris diblokir & tercatat (CSP berlaku, pendengar hidup), NOL pelanggaran CSP lain
  · katalog berganti di server → TANPA dibuka ulang: harga tuts tetap lama sampai layar dinyalakan (visibilitychange), lalu harga baru; denyut membawa
    cap katalog baru
  · katalog berganti → tanpa ketukan apa pun, diambil sendiri di jadwal berkala (jadwal 5 menit dipercepat di salinan uji)

    python3 alat-uji/uji_katalog_kasir.py            → N lulus · 0 gagal
    python3 alat-uji/uji_katalog_kasir.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, json, glob, shutil, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, beku2, uji_harga_baru  # noqa: E402
from uji_antrean_kasir import CHROME, layani, buka, hasil_dari, teks_stat  # noqa: E402
import uji_antrean_kasir as UA  # noqa: E402  (owner 3 Okt, perkuat: PENJAGA_CSP, csp_salinan & periksa dibaca saat dipakai — kontrol bisa menggantinya)

JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = bundel_baru.MODUL_DATA + ['baru/js/inti/format.js', 'baru/js/layar/arsip-logika.js', 'baru/js/data/katalog-kasir.js', 'baru/js/layar/harga-logika.js', 'baru/js/layar/retur-logika.js', 'baru/js/layar/wadah-jual-logika.js', 'baru/js/layar/struk-logika.js', 'baru/js/layar/nego-logika.js', 'baru/js/layar/jual-logika.js', 'baru/js/layar/wadah-bernama-logika.js', 'baru/js/layar/stok-adukan-logika.js', 'baru/js/layar/setengah-logika.js']
MODUL = MODUL + ['baru/js/layar/kg-liter-logika.js', 'baru/js/layar/berat-asli-logika.js']   # HG-2 (3 Des): harga-logika memakai baKgKarung
if any(m.endswith(('jual-logika.js', 'bon-logika.js')) for m in MODUL):   # B2 (owner 17 Nov 2026): faktur & batas kredit (memakai harga tingkat)
    MODUL = MODUL + [m for m in ('baru/js/layar/harga-tingkat-logika.js', 'baru/js/layar/faktur-logika.js', 'baru/js/layar/antar-logika.js', 'baru/js/layar/pesanan-logika.js') if m not in MODUL]   # owner 17 Nov 2026 (butir 5): penentu berat 1 liter (modul daun)
BERKAS = ['baru/js/mesin/pembantu.js', 'baru/js/data/firebase.js', 'baru/js/layar/harga.js', 'baru/js/layar/ringkasan.js', 'kasir-darurat-nominal.html',
          'sw-kasir.js', 'baru/js/data/kunci-periode.js'] + MODUL
JAM = "var __KINI = new Date('2026-09-19T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"
DARURAT = 'kasir-darurat-nominal.html'


def baca(ganti=None):
    t = {}
    for b in dict.fromkeys(BERKAS):
        t[b] = open(os.path.join(AKAR, b), encoding='utf-8').read()
    for b, pasangan in (ganti or {}).items():
        for lama, baru in pasangan:
            assert lama in t[b], 'kontrol basi: ' + b + ' · ' + lama[:80]
            t[b] = t[b].replace(lama, baru, 1)
    return t


# Kunci & urutan dokumen ringkasanKasir/aktif yang ditulis terbitkanRingkasanKasir() sistem lama (setDoc). Dibekukan 3 Okt 2026 (sistem lama pensiun):
# diekstrak dari `git show sistem-lama-terakhir:index.html` (commit 48a694d) dengan pola lama setDoc(doc(db, 'ringkasanKasir', 'aktif'), { … }).
KUNCI_LAMA = ['id', 'diperbaruiPada', 'kemasan', 'merkKarung', 'bahanLiteran', 'piutang']
VERSI_KASIR = 'kasir-v36'


# ---------- KOTAK PASIR: data uji harga (angka contoh) + bon pelanggan + kantong literan ----------
KOTAK = json.loads(json.dumps(uji_harga_baru.KOTAK))
KOTAK['piutangMutasi'] = [{'id': 601, 'tipe': 'saldoAwal', 'namaPelanggan': 'Pelanggan Contoh', 'nominal': 150000, 'tanggal': '2026-09-01', 'jam': '10:00'}]
KOTAK['stokBahanLiteran'] = [{'id': 701, 'tipe': 'beli', 'jenis': 'paperbag5l', 'jumlah': 100, 'hargaTotal': 30500, 'tanggal': '2026-09-02'}]
KOTAK['perangkatStatus'] = []


def cadangan_toko():
    c = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')), key=os.path.basename)
    return c[-1] if c else None


SKENARIO = r"""
var gagal = [], lulus = 0; var J = JSON.stringify;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 500) : '')); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var W = { tanggal: '2026-09-19', jam: '10:00', kini: '2026-09-19T03:00:00.000Z', idUnik: (function () { var n = 9000; return function () { n += 1; return n; }; })() };
var kanonUrut = function (x) { return kkKanon(x); };
// ---- 1 · isi byte-sama dengan penyusun sistem lama (susunIsiKatalogKasirLama = pembantu.js yang TERKUNCI SIDIK, lihat jalan_jsc)
var I = kkIsi(); var LAMA = susunIsiKatalogKasirLama();
var I0 = I ? JSON.parse(J(I)) : null; if (I0) { delete I0.bayarBonTerhitung; delete I0.bayarBonSejak; }
ok('isi katalog /baru/ = isi susunIsiKatalogKasir() sistem lama untuk data yang sama (JSON persis, urutan ikut) + DUA kunci paling akhir bayarBonTerhitung & bayarBonSejak (cara persis, owner 30 Sep)', !!I && J(I0) === J(LAMA) && J(Object.keys(I).slice(-2)) === J(['bayarBonTerhitung', 'bayarBonSejak']) && Array.isArray(I.bayarBonTerhitung) && I.bayarBonSejak === '', J(I0).slice(0, 300) + ' ≠ ' + J(LAMA).slice(0, 300));
ok('isi memuat keempat bagian sistem lama: kemasan, merkKarung (+ modal & harga), bahanLiteran, piutang (yang masih bersisa)', !!I && I.kemasan.length === 1 && I.kemasan[0].namaProduk === 'Kembang' && I.kemasan[0].hargaPerUnit === 75000
  && I.merkKarung.some(function (m) { return m.merk === 'Angsa' && m.hargaPerKg === 13800 && m.hargaPerLiter === 12500 && m.hargaKarung50 === 700000 && m.hppPerKg > 0; })
  && I.bahanLiteran.paperbag5l.sisaPcs === 100 && I.bahanLiteran.paperbag5l.hargaPerPcs === 305 && I.piutang.length === 1 && I.piutang[0].nama === 'Pelanggan Contoh' && I.piutang[0].sisa === 150000, J(I));
if (CADANGAN) {
  Object.keys(CADANGAN).forEach(function (n) { pasok(n, CADANGAN[n]); });
  var IC = kkIsi(); var LC = susunIsiKatalogKasirLama(); var IM = susunIsiKatalogKasir();
  // 39b (30 Sep): sejak putaran 27 (arsip) & 28 (buku ukuran / stok wadah) katalog HP kasir SENGAJA bukan salinan sistem lama — yang byte-sama adalah penyusunnya
  // SEBELUM saringan; sesudah saringan, tiap beda wajib punya alasan yang sudah dikunci kotak pasir uji_arsip_produk / uji_buku_ukuran / uji_wadah_stok_sendiri
  ok('DATA TOKO (cadangan ' + NAMA_CADANGAN + '): penyusun /baru/ SEBELUM saringan = isi penyusun sistem lama (JSON persis)', !!IM && J(IM) === J(LC) && IM.merkKarung.length > 0,
    IM ? IM.merkKarung.length + ' merek; ' + J(IM).slice(0, 200) + ' ≠ ' + J(LC).slice(0, 200) : 'null');
  var arP = arPeta(); var ukB = petaUkuran(); var ukI = indukTerpisah();
  var namaC = IC.merkKarung.map(function (m) { return m.merk; }); var namaL = LC.merkKarung.map(function (m) { return m.merk; });
  var hilang0 = namaL.filter(function (m) { return namaC.indexOf(m) < 0; }); var tambah = namaC.filter(function (m) { return namaL.indexOf(m) < 0; });
  // cadangan 1 Okt (semua wadah aktif): buku KHUSUS (karung belakang / sisihan / adukan dibuka) & kunci wadah lama bersisa nol juga SENGAJA tidak dijual dari HP kasir
  // (wbSaringKatalogKasir) — bukan nama yang diarsipkan
  var bwK = petaBukuWadah(); var pwK = petaStokWadah(); var skK = hitungStokKarungPerMerk();
  var khusus = function (m) { return (bwK[m] && bwK[m].jenis !== 'wadah') || (pwK[m] && Math.abs(((skK[m] || {}).sisaKg) || 0) < 0.005); };
  var hilangKhusus = hilang0.filter(khusus); var hilang = hilang0.filter(function (m) { return !khusus(m); });
  var wadahAktif = {}; aturWadah().daftar.forEach(function (W) { if (pwK[wbKunci(W)]) wadahAktif[W] = true; });
  var BOLEH_BUKU = ['karung50', 'hargaKarung25', 'hargaPerKg'], BOLEH_INDUK = ['karung25', 'hargaKarung25'];
  var bedaLain = []; IC.merkKarung.forEach(function (x) { var y = LC.merkKarung.filter(function (z) { return z.merk === x.merk; })[0]; if (!y || J(x) === J(y)) return;
    var kol = Object.keys(x).concat(Object.keys(y)).filter(function (k, i, a) { return a.indexOf(k) === i && J(x[k]) !== J(y[k]); });
    // saringan wadah (putaran 28/39, wbSaringKatalogKasir): buku 'Wadah X' dijual per liter dengan harga liter wadahnya (kolom karung & per kg nol);
    // merek bernama wadah AKTIF tidak menjual literan atas namanya sendiri (harga liter 0); induk 25 kg terpisah tidak menawarkan 25 kg lagi
    var boleh = pwK[x.merk] ? ['karung50', 'karung25', 'hargaKarung25', 'hargaKarung50', 'hargaPerKg', 'hargaPerLiter', 'rasio']
      : (ukB[x.merk] ? BOLEH_BUKU : ukI[x.merk] ? BOLEH_INDUK : []).concat(wadahAktif[x.merk] ? ['hargaPerLiter'] : []);
    // KD-4 (penyanggah 3 Des 2026): buku ikut timbang membawa karungAda (banyak karung nominal 50/25) — kolom baru yang sengaja ditambahkan
    boleh = boleh.concat(['karungAda']);
    if (!kol.every(function (k) { return boleh.indexOf(k) >= 0; })) bedaLain.push([x.merk, kol]); });
  ok('DATA TOKO: katalog HP kasir = penyusun sistem lama MINUS nama beras yang diarsipkan (' + hilang.length + ' nama), MINUS buku khusus wadah (' + hilangKhusus.length + ') dan MINUS kolom karung 25 kg yang pindah ke buku ukurannya (' + Object.keys(ukB).length + ' buku); kemasan, bahan literan, piutang sama; tidak ada beda lain',
    hilang.length === Object.keys(arP).filter(function (k) { return k.slice(0, 2) === 'K:'; }).length && hilang.every(function (m) { return arBeras(m, arP); }) && !tambah.length && !bedaLain.length
    && J(IC.kemasan) === J(LC.kemasan) && J(IC.bahanLiteran) === J(LC.bahanLiteran) && J(IC.piutang) === J(LC.piutang), J({ hilang: hilang, tambah: tambah, bedaLain: bedaLain }));
  Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); }); Object.keys(CADANGAN).forEach(function (n) { if (!(n in KOTAK)) pasok(n, []); });
}
// ---- 2 · bentuk dokumen & pembanding
var D = kkDokumen(I, '2026-09-19T03:00:00.000Z');
ok('dokumen: kunci & urutannya = setDoc terbitkanRingkasanKasir() sistem lama (' + KUNCI_LAMA.join(', ') + ') + bayarBonTerhitung & bayarBonSejak paling akhir, id "aktif"', J(Object.keys(D)) === J(KUNCI_LAMA.concat(['bayarBonTerhitung', 'bayarBonSejak'])) && D.id === 'aktif' && D.diperbaruiPada === '2026-09-19T03:00:00.000Z', J(Object.keys(D)));
ok('dokumen katalog = dokumen turunan, ditulis APA ADANYA oleh penulis pusat (kkMentah): hanya ringkasanKasir', kkMentah('ringkasanKasir') && !kkMentah('penjualan') && !kkMentah('pengaturan'));
var acak = function (x) { if (Array.isArray(x)) return x.map(acak); if (x && typeof x === 'object') { var o = {}; Object.keys(x).reverse().forEach(function (k) { o[k] = acak(x[k]); }); return o; } return x; };
kkLupakanServer(); ok('server belum terbaca → tertinggal = null (belum bisa tahu; tidak terbit, Beranda tidak menebak)', kkTertinggal(I) === null);
kkSetelServer(null, true); ok('server terbaca & dokumen belum pernah ada → tertinggal = true', kkTertinggal(I) === true);
kkSetelServer(acak(D), true); ok('server = isi yang sama dengan URUTAN KUNCI LAIN (seperti peta Firestore) → tidak tertinggal (tidak terbit ulang tanpa henti)', kkTertinggal(I) === false, kkKanon(acak(D)).slice(0, 200));
var D2 = JSON.parse(J(D)); D2.merkKarung[0].hargaPerKg += 100; kkSetelServer(D2, true);
ok('satu harga beda → tertinggal = true', kkTertinggal(I) === true);
// ---- 2b · cara persis (owner 30 Sep): id pembayaran bon yang SUDAH dihitung di `piutang` dokumen yang sama
var pmLama = JSON.parse(J(ambilPiutangMutasi()));
pasok('piutangMutasi', pmLama.concat([{ id: 611, tipe: 'bayar', namaPelanggan: 'Pelanggan Contoh', nominal: 20000, tanggal: '2026-09-18', jam: '10:00' },
  { id: 612, tipe: 'bayar', namaPelanggan: 'Pelanggan Contoh', nominal: 10000, tanggal: '2026-08-01', jam: '10:00' }, { id: 613, tipe: 'bayar', namaPelanggan: '  ', nominal: 5000, tanggal: '2026-09-18', jam: '10:00' },
  { id: 614, tipe: 'hapusBuku', namaPelanggan: 'Pelanggan Contoh', nominal: 1000, tanggal: '2026-09-18', jam: '10:00' },
  { id: 1759249200123 + 0.4567, tipe: 'bayar', namaPelanggan: 'Pelanggan Contoh', nominal: 1000, tanggal: '2026-09-19', jam: '10:00' }]));
var BT = kkBayarTerhitung(), Dp = kkDokumen(kkIsi(), W.kini);
ok('cara persis: daftar = id SEMUA pembayaran yang dihitung hitungPiutang (tipe bayar, bernama), TANPA jendela hari (tidak bergantung jam HP / jam penerbit): 1759249200123.4567 (id pecahan idUnik HP), 611, 612 (1 Agu) — bukan 613 (tanpa nama), 614 (hapus buku), 601 (saldo awal); ikut di isi & dokumen', J(BT) === J([String(1759249200123 + 0.4567), '611', '612']) && J(kkIsi().bayarBonTerhitung) === J(BT) && J(Dp.bayarBonTerhitung) === J(BT) && Dp.bayarBonSejak === '', J([BT, Dp.bayarBonTerhitung, Dp.bayarBonSejak]));
var Dj = (function () { var t = Date.now; Date.now = function () { return t() + 400 * 86400000; }; var x = kkDokumen(kkIsi(), W.kini); Date.now = t; return x; })();
ok('cara persis: isi katalog tidak bergantung jam perangkat penerbit (jam dimajukan 400 hari → daftar & tanda awal buku sama; dua perangkat owner tidak saling timpa)', J(Dj.bayarBonTerhitung) === J(Dp.bayarBonTerhitung) && Dj.bayarBonSejak === Dp.bayarBonSejak && kkKanon(Dj) === kkKanon(Dp), J([Dj.bayarBonTerhitung, Dj.bayarBonSejak]));
pasok('piutangMutasi', ambilPiutangMutasi().concat([{ id: 615, tipe: 'saldoAwal', namaPelanggan: 'Pelanggan Contoh', nominal: 5000, tanggal: '2025-11-02', jam: '', tutupBuku: true, tahunDari: 2025 }]));
ok('cara persis: sesudah tutup buku 2025 (saldo pembuka piutang bertanda tutupBuku + tahunDari 2025) → bayarBonSejak "2026-01-01": pembayaran HP bertanggal sebelumnya sudah terserap saldo pembuka', kkBayarSejak() === '2026-01-01' && kkDokumen(kkIsi(), W.kini).bayarBonSejak === '2026-01-01' && kkKanon(kkDokumen(kkIsi(), W.kini)) !== kkKanon(Dp), kkBayarSejak());
pasok('piutangMutasi', ambilPiutangMutasi().filter(function (m) { return m.id !== 615; }));
var Dlama = JSON.parse(J(Dp)); delete Dlama.bayarBonTerhitung; kkSetelServer(Dlama, true);
ok('katalog server dari penerbit lama (tanpa daftar) sementara ada pembayaran terhitung → tertinggal (terbit ulang sekali)', kkTertinggal() === true);
kkSetelServer(Dp, true); var sama = kkTertinggal(); var Dp2 = JSON.parse(J(Dp)); Dp2.bayarBonTerhitung = ['611', '999']; kkSetelServer(Dp2, true);
ok('daftar sama → tidak tertinggal; daftar id beda → tertinggal', sama === false && kkTertinggal() === true);
pasok('piutangMutasi', pmLama); var Dl2 = JSON.parse(J(kkDokumen(kkIsi(), W.kini))); delete Dl2.bayarBonTerhitung; delete Dl2.bayarBonSejak; kkSetelServer(Dl2, true);
ok('tanpa pembayaran terhitung, katalog lama tanpa daftar = sama (tidak terbit ulang tanpa perlu)', kkTertinggal() === false && J(kkIsi().bayarBonTerhitung) === '[]');
// ---- 3 · terbit harga: katalog SESUDAH terbit ikut di kiriman yang sama
kkSetelServer(D, true);
terapkanKeCache(susunUbah('Angsa|S', '14.000', 'jual', W).dokumen);
var T = susunTerbit(W, true);
// audit 39b no. 17: kkSertakan memakai gerbang terbit yang SAMA (firebase.js kkPasangGerbang) — tertutup (tanpa penilai / data belum termuat) → katalog tidak ikut
var tanpaPenilai = kkSertakan(T.dokumen, W.kini).length; kkPasangGerbang(function () { return { boleh: false, sebab: 'data belum termuat semua' }; }); var tertutup = kkSertakan(T.dokumen, W.kini).length;
kkPasangGerbang(function () { return kkBolehTerbit({ owner: true, sumber: 'firestore', koleksiSiap: 20, koleksiTotal: 21, dariCache: 0, ditolak: 0, online: true }); }); var belumSemua = kkSertakan(T.dokumen, W.kini).length;
ok('39b-17 terbit harga saat gerbang katalog TERTUTUP (tanpa penilai · data belum termuat semua 20/21) → katalog kasir TIDAK ikut kiriman (terbit otomatis menyusul)', tanpaPenilai === T.dokumen.length && tertutup === T.dokumen.length && belumSemua === T.dokumen.length, J([tanpaPenilai, tertutup, belumSemua, T.dokumen.length]));
// tinjauan no. 17: kabar kiriman JUJUR — gerbang tertutup → "BELUM ikut … menyusul", bukan "ikut berganti di kiriman yang sama"
kkPasangGerbang(function () { return { boleh: false, sebab: 'tidak tersambung' }; }); var KT17 = kkSertakanKiriman(T, W.kini);
kkPasangGerbang(function () { return { boleh: true, sebab: '' }; }); var KB17 = kkSertakanKiriman(T, W.kini);
ok('39b-17 kabar terbit harga: gerbang tertutup → katalog tidak ikut dan kabar menyebut "BELUM ikut … (tidak tersambung) … menyusul" (kalimat "ikut berganti di kiriman yang sama" dibuang); gerbang terbuka → katalog ikut, kabar apa adanya',
  !KT17.dokumen.some(function (d) { return d.koleksi === 'ringkasanKasir'; }) && /BELUM ikut kiriman ini \(tidak tersambung\)/.test(KT17.patch.kabar) && !/ikut berganti di kiriman yang sama/.test(KT17.patch.kabar)
  && KB17.dokumen.some(function (d) { return d.koleksi === 'ringkasanKasir'; }) && KB17.patch.kabar === T.patch.kabar, J([KT17.patch.kabar, KB17.patch.kabar]));
var sebelum = J(kkIsi()); var DK = kkSertakan(T.dokumen, W.kini); var kk = DK.filter(function (d) { return d.koleksi === 'ringkasanKasir'; });
ok('terbit harga: SATU dokumen ringkasanKasir ditambahkan ke daftar dokumen kiriman yang sama (paling akhir); dokumen terbit lain utuh', !T.tolak && kk.length === 1 && DK[DK.length - 1].koleksi === 'ringkasanKasir' && DK.length === T.dokumen.length + 1 && J(DK.slice(0, -1)) === J(T.dokumen), J(DK.map(function (d) { return d.koleksi; })));
ok('isinya katalog SESUDAH terbit (Angsa per kg 14.000), bukan sebelumnya (13.800)', kk.length && kk[0].data.merkKarung.some(function (m) { return m.merk === 'Angsa' && m.hargaPerKg === 14000; }), kk.length ? J(kk[0].data.merkKarung) : '-');
ok('menyusun katalog "seandainya" tidak mengubah cache (katalog dari cache masih 13.800 sebelum kiriman ditulis)', J(kkIsi()) === sebelum && kkIsi().merkKarung.some(function (m) { return m.merk === 'Angsa' && m.hargaPerKg === 13800; }));
terapkanKeCache(DK.filter(function (d) { return d.koleksi !== 'ringkasanKasir'; })); kkSetelServer(kk[0].data, true);
ok('sesudah kiriman ditulis: katalog dari data = katalog yang ikut dikirim → tidak ada terbit kedua', kkTertinggal() === false);
ok('kiriman yang tidak mengubah katalog → tidak ada dokumen katalog yang ikut', kkSertakan([{ koleksi: 'aturanToko', data: { id: 'hargaLabel', daftar: [] } }], W.kini).length === 1);
// ---- 4 · tiap kejadian di peta §2 membuat katalog tertinggal
var sejak = function () { kkSetelServer(kkDokumen(kkIsi(), W.kini), true); };
var KEJADIAN = [
  ['barang masuk (kedatangan baru)', 'batchMasuk', { id: 'b9', tanggal: '2026-09-19', jam: '08:00', pemasok: 'RODA CONTOH', caraBayar: 'tunai', merkList: [{ id: 'b90', merk: 'Angsa', satuan: 'karung', beratKarung: 50, jumlahKarung: 2, totalKg: 100, hargaPerKg: 13700, subtotalHarga: 1370000 }] }],
  ['adukan (kemasan baru jadi)', 'produksiKemasan', { id: 'p9', tanggal: '2026-09-19', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 10, hppPerUnit: 66000, merkSumber: 'Pandan Wangi', kgDipakai: 50 }],
  ['nota (karung terjual)', 'penjualan', { id: 'n9', tanggal: '2026-09-19', jam: '09:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 662500 }],
  ['bayar bon pelanggan', 'piutangMutasi', { id: 602, tipe: 'bayar', namaPelanggan: 'Pelanggan Contoh', nominal: 50000, tanggal: '2026-09-19', jam: '09:10' }],
  ['beli kantong literan', 'stokBahanLiteran', { id: 702, tipe: 'beli', jenis: 'paperbag5l', jumlah: 50, hargaTotal: 16000, tanggal: '2026-09-19' }],
  ['harga literan diterbitkan', 'katalogHargaLiteran', { id: 'Angsa', merk: 'Angsa', hargaPerLiter: 13000, diubahPada: '2026-09-19T03:00:00.000Z' }]];
KEJADIAN.forEach(function (k) { sejak(); terapkanKeCache([{ koleksi: k[1], data: k[2] }]); ok('kejadian ' + k[0] + ' → katalog kasir tertinggal (akan terbit)', kkTertinggal() === true); });
// ---- 5 · gerbang terbit otomatis
sejak();
var G0 = { owner: true, sumber: 'firestore', koleksiSiap: 30, koleksiTotal: 30, dariCache: 0, ditolak: 0, online: true };
var g = function (ubah) { return kkBolehTerbit(Object.assign({}, G0, ubah || {})); };
ok('gerbang: semua syarat → boleh', g().boleh === true, J(g()));
[['bukan owner', { owner: false }], ['cadangan (bukan Firestore)', { sumber: 'cadangan' }], ['tidak tersambung', { online: false }], ['ada koleksi ditolak server', { ditolak: 1 }],
 ['data belum termuat semua', { koleksiSiap: 29 }], ['sebagian data salinan perangkat', { dariCache: 1 }]].forEach(function (x) { var r = g(x[1]); ok('gerbang: ' + x[0] + ' → TIDAK terbit, sebabnya disebut', r.boleh === false && !!r.sebab, J(r)); });
kkSetelServer(D, false); ok('gerbang: katalog server baru terbaca dari salinan perangkat → TIDAK terbit', g().boleh === false);
kkLupakanServer(); ok('gerbang: katalog server belum terbaca → TIDAK terbit', g().boleh === false);
// ---- 6 · Beranda
var T0 = '2026-09-19T02:00:00.000Z'; kkSetelServer(kkDokumen(kkIsi(), T0), true);
var hp = function (id, apl, v, pada, kat) { var x = { id: id, nama: id, aplikasi: apl, versi: v, pada: pada, antrean: 0, gagal: 0 }; if (kat !== undefined) x.katalog = kat; return x; };
pasok('perangkatStatus', [hp('d-v26', 'darurat', 'kasir-v26', '2026-09-19T02:50:00.000Z', undefined), hp('d-segar', 'darurat', 'kasir-v36', '2026-09-19T02:50:00.000Z', T0),
  hp('d-basi', 'darurat', 'kasir-v36', '2026-09-19T02:50:00.000Z', '2026-09-18T01:00:00.000Z'), hp('d-baru-saja', 'darurat', 'kasir-v36', '2026-09-19T02:03:00.000Z', '2026-09-18T01:00:00.000Z'),
  hp('k-kalk', 'kasir', 'kasir-v30', '2026-09-19T02:50:00.000Z', undefined), hp('d-v27', 'darurat', 'kasir-v27', '2026-09-19T02:50:00.000Z', T0), hp('d-v27-basi', 'darurat', 'kasir-v27', '2026-09-19T02:50:00.000Z', '2026-09-18T01:00:00.000Z'), hp('d-v24', 'darurat', 'kasir-v24', '2026-09-19T02:50:00.000Z', undefined), hp('d-jauh', 'darurat', 'kasir-v26', '2026-09-01T02:50:00.000Z', undefined)]);
var B = kkBeranda(new Date(__KINI)); var tk = B.perhatian.map(function (x) { return x.teks; }).join(' | ');
ok('Beranda: "Katalog kasir: diperbarui <tanggal jam WIB> · sama dengan data sekarang"', /^Katalog kasir: diperbarui .*09\.00 · sama dengan data sekarang$/.test(B.status) || /^Katalog kasir: diperbarui .* · sama dengan data sekarang$/.test(B.status), B.status);
ok('Beranda: HP kasir versi 26 disebut (harga baru baru sampai saat dibuka ulang); HP v24 & yang tidak berdenyut 7 hari TIDAK disebut di sini', /HP d-v26 · kasir darurat: masih kasir-v26 — harga baru baru sampai saat aplikasinya dibuka ulang/.test(tk) && !/d-v24|d-jauh/.test(tk), tk);
ok('Beranda: HP penjaga yang berdenyut > 6 menit sesudah katalog terbit tapi memegang katalog lama → disebut, awas', B.perhatian.some(function (x) { return /HP d-basi · kasir darurat: masih memegang katalog/.test(x.teks) && x.awas; }), tk);
ok('Beranda: HP yang memegang katalog terbaru, yang baru saja berdenyut, dan kasir.html (pensiun 3 Okt; k-kalk masih kasir-v30, tanpa cap katalog) TIDAK disebut', !/d-segar|d-baru-saja|k-kalk/.test(tk), tk);
ok('Beranda 39b no. 4: HP v27 (sudah ambil katalog sendiri, belum versi terbaru) disebut "versi kasir-v36 terpasang saat dibuka ulang" tanpa awas — BUKAN "harga baru baru sampai"', B.perhatian.some(function (x) { return /^HP d-v27 · kasir darurat: masih kasir-v27 — versi kasir-v36 terpasang saat aplikasinya dibuka ulang$/.test(x.teks) && !x.awas; }) && !/d-v27[^|]*harga baru baru sampai/.test(tk), tk);
ok('Beranda 39b no. 4: HP v27 yang memegang katalog lama TETAP disebut memegang katalog lama (awas) — pemeriksaannya tidak berhenti di versi', B.perhatian.some(function (x) { return /HP d-v27-basi · kasir darurat: masih memegang katalog/.test(x.teks) && x.awas; }) && !B.perhatian.some(function (x) { return /HP d-v27 · kasir darurat: masih memegang katalog/.test(x.teks); }), tk);
terapkanKeCache([{ koleksi: 'katalogHargaLiteran', data: { id: 'Angsa', merk: 'Angsa', hargaPerLiter: 13500, diubahPada: '2026-09-19T03:00:00.000Z' } }]);
B = kkBeranda(new Date(__KINI));
ok('Beranda: ada perubahan yang belum sampai → status menyebutnya + satu baris Perlu perhatian', /BELUM sampai/.test(B.status) && B.perhatian.some(function (x) { return /belum sampai ke HP kasir/.test(x.teks); }), J(B));
kkCatatTerbit('', 'permission-denied'); B = kkBeranda(new Date(__KINI));
ok('Beranda: terbit gagal → barisnya awas & menyebut sebabnya', B.awas && B.perhatian.some(function (x) { return /permission-denied/.test(x.teks) && x.awas; }), J(B));
kkLupakanServer(); ok('Beranda: server belum terbaca → "belum terbaca dari server", tidak menebak', kkBeranda(new Date(__KINI)).status === 'Katalog kasir: belum terbaca dari server');
// ---- 7 · (pensiun 3 Okt 2026) penjaga tulis index.html dihapus bersama objeknya
print(J({ lulus: lulus, gagal: gagal }));
"""

def fungsi(teks, nama):
    """Badan fungsi (juga `export async function`) sampai kurung kurawal penutupnya — '' kalau tidak ada."""
    m = re.search(r'(?:^|\n)(?:export\s+)?(?:async\s+)?function\s+' + re.escape(nama) + r'\s*\(', teks)
    return (beku2.potong(teks[m.start():].replace('export ', '', 1), nama) or '') if m else ''


def jalan_jsc(t):
    # penyusun sistem lama = susunIsiKatalogKasir pembantu.js, HANYA kalau masih terkunci sidik (pembantu.sha256 = byte-sama index.html 48a694d).
    # Sidik lepas → pembanding tidak sah (tanpa kunci itu fungsi yang diuji dibandingkan dengan dirinya sendiri).
    pb = t['baru/js/mesin/pembantu.js']; lama = beku2.potong(pb, 'susunIsiKatalogKasir')
    if not lama or not beku2.terkunci('susunIsiKatalogKasir', pb): return 0, ['susunIsiKatalogKasir() pembantu.js tidak ada / sidiknya lepas dari pembantu.sha256 — pembanding sistem lama tidak sah']
    kl = list(KUNCI_LAMA)
    cad = None; nama_cad = ''
    p = cadangan_toko()
    if p:
        d = json.load(open(p, encoding='utf-8')); nama_cad = os.path.basename(p)
        kol = re.findall(r"\{ nama: '(\w+)'", t['baru/js/data/koleksi.js'])
        cad = dict((n, d[n]) for n in kol if isinstance(d.get(n), list))
    js = '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(t[m]) for m in MODUL])
    isi = (JAM + js + '\n' + lama.replace('function susunIsiKatalogKasir(', 'function susunIsiKatalogKasirLama(', 1)
           + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\nvar KUNCI_LAMA = ' + json.dumps(kl) + ';\nvar CADANGAN = ' + json.dumps(cad) + ';\nvar NAMA_CADANGAN = ' + json.dumps(nama_cad)
           + ';\n' + SKENARIO)
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(isi); jalur = f.name
    r = subprocess.run([JSC, jalur], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(jalur)
    baris = (r.stdout or '').strip().split('\n')
    if r.returncode != 0 or not baris[-1].startswith('{'): return 0, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(baris[-1]); return h['lulus'], h['gagal']


# (pensiun 3 Okt 2026) buku kecil pembayaran bon kasir.html (39b no. 4, jsc atas fungsi asli kasir.html) dihapus bersama kasir.html.


def periksa_statis(t):
    out = []; ok = lambda n, c, k='': out.append(('statis · ' + n, bool(c), k))
    # sampai 2 Okt: HURUF DEMI HURUF dengan teks index.html; sejak sistem lama pensiun (3 Okt) pembandingnya kunci sidik pembantu.sha256
    ok('penyusun isi katalog /baru/ (pembantu.js) = susunIsiKatalogKasir() sistem lama: terkunci sidik (pembantu.sha256)', beku2.terkunci('susunIsiKatalogKasir', t['baru/js/mesin/pembantu.js']))
    fb = t['baru/js/data/firebase.js']; tb = fungsi(fb, 'tulisBerkas')
    # rules v23 (owner 26 Nov 2026): ringkasan cek bon (bonPublik) ikut jalur mentah yang sama — dibaca tanpa login, tanpa atribusi
    i_mentah = tb.find("if (kkMentah(x.koleksi) || x.koleksi === 'bonPublik') { b.set(doc(db, x.koleksi, String(x.data.id)), x.data); ditulis.push({ koleksi: x.koleksi, data: x.data }); return; }")
    ok('penulis pusat: dokumen katalog ditulis APA ADANYA sebelum atribusi & baris jejak', i_mentah >= 0 and i_mentah < tb.find('beriAtribusiAkun(x.data'))
    pn = fungsi(fb, 'terbitkanKatalogOtomatis')
    ok('penerbit otomatis: lewat gerbang kkBolehTerbit, hanya kalau isi BERBEDA (kkTertinggal(isi) === true), setDoc bentuk kkDokumen, tanpa jejak',
       'const g = gerbangKatalog();' in pn and 'return kkBolehTerbit(' in fungsi(fb, 'gerbangKatalog') and 'if (!g.boleh) return;' in pn and "kkTertinggal(isi) !== true) return;" in pn and 'setDoc(doc(db, KK_KOLEKSI, KK_ID), kkDokumen(isi, kini))' in pn and 'KOLEKSI_LOG' not in pn, pn[:200])
    ok('39b-17: terbit harga (kkSertakan) memakai gerbang yang SAMA dengan terbit otomatis — firebase.js memasang gerbangKatalog lewat kkPasangGerbang; kkSertakan berhenti bila gerbang tertutup / tanpa penilai',
       'kkPasangGerbang(gerbangKatalog);' in fb and "const g = _kkGerbang ? _kkGerbang() : null; if (!g || !g.boleh) return daftar;" in t['baru/js/data/katalog-kasir.js'] if 'baru/js/data/katalog-kasir.js' in t else False)
    ok('pendengar dokumen katalog hanya dipasang untuk owner; penerbit dijadwalkan tiap data berubah (dengarkan) dan saat sinyal kembali',
       "if (akun.jenis === 'owner') pasangPendengarKatalog();" in fb and 'dengarkan(() => jadwalkanKatalog())' in fb and 'pasangDenyut(); pasangPenerbitKatalog();' in fb)
    ok('pendengar koleksi mencatat mana yang masih salinan perangkat (fromCache) — gerbang terbit membacanya', '_dariCache[k.nama] = !!(snap.metadata && snap.metadata.fromCache);' in fb)
    ok('harga.js: terbit harga menyertakan katalog kasir di kiriman yang SAMA (kkSertakanKiriman → kkSertakan)', re.search(r"hgTerbitkan: async \(\) => \{[^\n]*tulis\(kkSertakanKiriman\(r, waktu\(\)\.kini\)\)", t['baru/js/layar/harga.js']) and 'const dokumen = kkSertakan(r.dokumen, kini);' in t['baru/js/data/katalog-kasir.js'])
    ok('Beranda: baris katalog kasir (kkBeranda → #rkKatalog) & perhatiannya ikut di Perlu perhatian', 'kkBeranda(k)' in t['baru/js/layar/ringkasan.js'] and "$('rkKatalog').textContent = KK ? KK.status : ''" in t['baru/js/layar/ringkasan.js'] and 'KK ? KK.perhatian : []' in t['baru/js/layar/ringkasan.js'])
    d = t[DARURAT]
    ok('kasir darurat: katalog diambil saat layar dinyalakan & tiap 5 menit selagi terlihat (jadwal denyut)',
       "document.addEventListener('visibilitychange', function () { if (!document.hidden) segarkanRingkasanD(); });" in d and "setInterval(function () { if (!document.hidden) segarkanRingkasanD(); }, 300000);" in d)
    ok('kasir darurat: denyut membawa cap katalog yang dipegang; katalog berganti → denyut segera', 'katalog: katalogDipegangD()' in d and 'if (katalogDipegangD() !== tadi) { denyutTerakhirD = 0; kirimDenyutD(); }' in d)
    vs = re.search(r"const VERSI = '([^']+)';", t['sw-kasir.js']); kk = re.search(r"export const KK_VERSI_KASIR_TERBARU = '([^']+)';", t['baru/js/data/katalog-kasir.js'])
    va = [re.search(r"var VERSI_APLIKASI = '([^']+)';", t[b]) for b in (DARURAT,)]
    kp = re.search(r"export const KP_VERSI_KASIR_25B = '([^']+)';", t['baru/js/data/kunci-periode.js'])
    nomor = lambda m: int(re.match(r'kasir-v(\d+)$', m.group(1)).group(1)) if m else -1
    ok('versi: kasir darurat = VERSI sw-kasir.js = KK_VERSI_KASIR_TERBARU (/baru/) = ' + VERSI_KASIR, vs and kk and all(v and v.group(1) == vs.group(1) for v in va) and kk.group(1) == vs.group(1) == VERSI_KASIR, [x.group(1) if x else None for x in [vs, kk] + va])
    ok('versi: lantai kunci bulan (KP_VERSI_KASIR_25B) tidak di atas versi yang disajikan sw-kasir.js', kp and vs and 0 < nomor(kp) <= nomor(vs), kp.group(1) if kp else None)
    out += UA.periksa_salinan(t[DARURAT], lambda: salinan_peramban(t[DARURAT]), SKENARIO_PERAMBAN, UA.PENJAGA_CSP)
    return out


# ---------- PERAMBAN: kasir darurat SUNGGUHAN, katalog berganti di server palsu ----------
KEPALA = r"""<script>
(function () {
  try { delete Navigator.prototype.serviceWorker; } catch (e) {}
  var s = new URLSearchParams(location.search).get('s') || '';
  // jadwal 5 menit (denyut & katalog) DIPERCEPAT hanya di skenario berkala — skenario "layar dinyalakan" memakai jadwal asli
  if (s === 'berkala') { var si = window.setInterval.bind(window); window.setInterval = function (f, ms) { return si(f, ms === 300000 ? 500 : ms); }; }
  var K = window.__kat = { get: 0, denyut: [], dok: null };
  var H = { nyala: [70000, '2026-09-27T01:00:00.000Z'], berkala: [73000, '2026-09-27T03:00:00.000Z'] }[s] || [70000, '2026-09-27T01:00:00.000Z'];
  K.pasang = function (harga, cap) { K.dok = { id: 'aktif', diperbaruiPada: cap, kemasan: [{ kunci: 'Beras Uji|5', namaProduk: 'Beras Uji', ukuran: 5, sisaUnit: 10, hppPerUnit: 60000, hargaPerUnit: harga }], merkKarung: [], bahanLiteran: {}, piutang: [] }; };
  K.pasang(H[0], H[1]);
  localStorage.setItem('kasir_auth_v1', JSON.stringify({ refreshToken: 'r-uji', idToken: 't-uji', kedaluwarsa: Date.now() + 3600000 }));
  if (s === 'nyala') { localStorage.removeItem('kasir_ringkasan_v1'); localStorage.removeItem('kasir_ringkasan_disegarkan'); }
  function fs(v) { if (v === null || v === undefined) return { nullValue: null }; if (typeof v === 'boolean') return { booleanValue: v }; if (typeof v === 'number') return Number.isInteger(v) ? { integerValue: String(v) } : { doubleValue: v };
    if (typeof v === 'string') return { stringValue: v }; if (Array.isArray(v)) return { arrayValue: { values: v.map(fs) } }; var f = {}; for (var k in v) f[k] = fs(v[k]); return { mapValue: { fields: f } }; }
  function nilai(v) { if (!v) return null; if ('stringValue' in v) return v.stringValue; if ('integerValue' in v) return Number(v.integerValue); if ('doubleValue' in v) return v.doubleValue; if ('booleanValue' in v) return v.booleanValue; return null; }
  function jawab(status, isi) { return Promise.resolve(new Response(JSON.stringify(isi || {}), { status: status, headers: { 'Content-Type': 'application/json' } })); }
  var asli = window.fetch.bind(window);
  window.fetch = function (url, opsi) {
    url = String(url); opsi = opsi || {};
    if (url.charAt(0) === '/' || url.indexOf(location.origin) === 0) return asli(url, opsi);
    var m = /\/documents\/([^/?]+)\/([^?]+)/.exec(url); if (!m) return jawab(404, {});
    var metode = String(opsi.method || 'GET').toUpperCase();
    if (metode === 'GET' && m[1] === 'ringkasanKasir' && m[2] === 'aktif') { K.get++; var f = {}; for (var k in K.dok) f[k] = fs(K.dok[k]); return jawab(200, { name: 'x/ringkasanKasir/aktif', fields: f }); }
    if (m[1] === 'perangkatStatus') { var d = {}; try { var ff = JSON.parse(opsi.body).fields || {}; for (var k2 in ff) d[k2] = nilai(ff[k2]); } catch (e) {} K.denyut.push(d); return jawab(200, {}); }
    if (metode === 'GET') return jawab(404, { error: { code: 404, status: 'NOT_FOUND' } });
    return jawab(200, { name: 'dok', fields: {} });
  };
})();
</script>"""

SKENARIO_PERAMBAN = r"""<script>
(async function () {
  var tunggu = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var sampai = async function (f, ms) { var t0 = Date.now(); while (Date.now() - t0 < (ms || 6000)) { try { if (f()) return true; } catch (e) {} await tunggu(40); } return false; };
  var K = window.__kat; var hasil = {}; var s = new URLSearchParams(location.search).get('s') || '';
  var harga = function () { return (window.daftarProdukD || []).map(function (q) { return q.harga; }); };
  try {
    hasil.kanari = window.__csp ? await window.__csp.kanari() : null;   // owner 3 Okt (perkuat): CSP halaman berlaku & pendengar pelanggaran hidup
    if (s === 'nyala') {
      await sampai(function () { return harga()[0] === 70000; }, 10000); hasil.awal = harga(); hasil.getAwal = K.get;
      K.pasang(72000, '2026-09-27T02:00:00.000Z');                      // owner menerbitkan harga baru dari /baru/
      await tunggu(1500); hasil.tanpaPemicu = harga();                  // tanpa layar dinyalakan & sebelum 5 menit: masih harga lama
      document.dispatchEvent(new Event('visibilitychange'));            // layar HP dinyalakan lagi — aplikasi TIDAK dibuka ulang
      await sampai(function () { return harga()[0] === 72000; }, 6000); hasil.sesudahNyala = harga(); hasil.getAkhir = K.get;
      await sampai(function () { return K.denyut.some(function (d) { return d.katalog === '2026-09-27T02:00:00.000Z'; }); }, 4000);
      hasil.denyutKatalog = K.denyut.map(function (d) { return d.katalog === undefined ? '(tanpa field)' : d.katalog; });
      hasil.label = (document.getElementById('versiApp') || {}).textContent || '';
    } else if (s === 'berkala') {
      await sampai(function () { return harga()[0] === 73000; }, 10000); hasil.awal = harga();
      K.pasang(74000, '2026-09-27T04:00:00.000Z');                      // tanpa ketukan & tanpa layar dinyalakan
      await sampai(function () { return harga()[0] === 74000; }, 6000); hasil.sesudahJadwal = harga();
    }
  } catch (e) { hasil.galat = String(e && (e.stack || e.message) || e); }
  await tunggu(100); hasil.cspLain = window.__csp ? window.__csp.lain() : null;
  try { await fetch('/_hasil' + location.search, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(hasil) }); } catch (e) {}
  fetch('/_siap');
  var lanjut = new URLSearchParams(location.search).get('lanjut');
  if (lanjut) location.replace(lanjut);
})();
</script>"""


def salinan_peramban(s):
    """Teks salinan uji peramban — tanpa menulis atau menyalakan apa pun (dipakai periksa_peramban DAN pemeriksaan statis). Kasir darurat ber-CSP
    (kasir-v32): SKENARIO_PERAMBAN yang disuntik sesudah meta ikut DI-HASH ke script-src salinan, hash halaman tetap (dihitung ulang hanya kalau kontrol
    mengubah halaman), TANPA 'unsafe-inline' (owner 3 Okt, perkuat — uji_antrean_kasir.csp_salinan). PENJAGA_CSP & KEPALA disisip SEBELUM meta."""
    assert s.count('<head>') == 1 and s.count('</body>') == 1
    s = UA.csp_salinan(s, SKENARIO_PERAMBAN, UA._asli())
    return s.replace('<head>', '<head>' + UA.PENJAGA_CSP + KEPALA, 1).replace('</body>', SKENARIO_PERAMBAN + "<img src='/_tahan' alt='' style='display:none'></body>", 1)


def periksa_peramban(t):
    out = []; ok = lambda n, c, k='': out.append(('peramban · ' + n, bool(c), k))
    if not CHROME: return [('peramban · Google Chrome tersedia', False, 'tidak ditemukan')]
    s = salinan_peramban(t[DARURAT]); d = tempfile.mkdtemp(prefix='katalog-')
    open(os.path.join(d, DARURAT), 'w', encoding='utf-8').write(s)
    srv, port, keadaan = layani(d); profil = tempfile.mkdtemp(prefix='katalog-profil-')
    try:
        a, b = buka(port, keadaan, profil, '/' + DARURAT + '?s=nyala', lalu='/' + DARURAT + '?s=berkala')
    finally:
        srv.shutdown(); shutil.rmtree(profil, ignore_errors=True); shutil.rmtree(d, ignore_errors=True)
    N, B = hasil_dari(a), hasil_dari(b)
    if not N or N.get('galat'): return [('peramban · skenario layar dinyalakan jalan', False, {'galat': (N or {}).get('galat', 'tidak ada hasil'), 'cspLain': (N or {}).get('cspLain')})]
    UA.periksa_csp(ok, 'layar dinyalakan', N)
    ok('HP penjaga memuat katalog saat dibuka (tuts bernama berharga 70.000)', N['awal'] == [70000], N)
    ok('katalog berganti di server: tanpa pemicu harga tuts TETAP yang lama (bukti pemicunya layar dinyalakan, bukan kebetulan)', N['tanpaPemicu'] == [70000], N)
    ok('layar HP dinyalakan → harga baru 72.000 TANPA membuka ulang aplikasi', N['sesudahNyala'] == [72000] and N['getAkhir'] > N['getAwal'], N)
    ok('denyut HP penjaga membawa cap katalog yang baru dipegangnya', '2026-09-27T02:00:00.000Z' in N['denyutKatalog'], N['denyutKatalog'])
    ok('bilah atas: "versi 18 Des"', N.get('label') == 'versi 18 Des', N.get('label'))
    if not B or B.get('galat'): return out + [('peramban · skenario berkala jalan', False, {'galat': (B or {}).get('galat', 'tidak ada hasil'), 'cspLain': (B or {}).get('cspLain')})]
    UA.periksa_csp(ok, 'berkala', B)
    ok('tanpa ketukan apa pun: katalog baru (74.000) diambil sendiri di jadwal berkala', B['awal'] == [73000] and B['sesudahJadwal'] == [74000], B)
    return out


def jalan_kd4(t):
    """KD-4 (3 Des 2026): tuts bernama kasir darurat — barang yang stoknya habis di buku bertanda "stok habis" & butuh ketukan KEDUA (dulu terjual diam-diam).
    KD-8: bacaan nama penjaga lama (kasir_operator_v1) sudah dibuang, karcis "(darurat tanpa nama)". Fungsi ASLI halaman di jsc, DOM tiruan (tanpa Chrome)."""
    d = t[DARURAT]; out = []
    out.append(('KD-8: kasir darurat tidak lagi membaca nama penjaga dari kasir_operator_v1 (penulisnya pensiun); karcis "(darurat tanpa nama)"',
                'kasir_operator_v1' not in d and "trx.oleh = '(darurat tanpa nama)';" in d, ''))
    src = '\n'.join(fungsi(d, n) for n in ('muatRingkasanD', 'gambarTutsCepat', 'tambahProdukD'))
    m = re.search(r"var habisDiketukD = -?\d+;", d)
    if not m or src.count('function ') < 3: return out + [('KD-4: fungsi tuts bernama tidak ketemu', False, '')]
    kat = {'kemasan': [{'namaProduk': 'Angsa', 'ukuran': 50, 'hargaPerUnit': 760000, 'sisaUnit': 0}, {'namaProduk': 'Angsa', 'ukuran': 25, 'hargaPerUnit': 380000, 'sisaUnit': 3}],
           'merkKarung': [{'merk': 'Angsa', 'karung50': True, 'hargaKarung50': 760000, 'sisaKg': 20},
                          # penyanggah 3 Des: buku ikut timbang — karung terakhir 49,9 kg = 1 karung nominal (dari penerbit), BUKAN habis
                          {'merk': 'Timbang', 'karung50': True, 'hargaKarung50': 700000, 'sisaKg': 49.9, 'karungAda': {'50': 1, '25': 2}}]}
    js = ("var daftarProdukD = []; " + m.group(0) + " var K_RINGKASAN = 'r'; var simpan = { r: " + json.dumps(json.dumps(kat)) + " };"
          " var localStorage = { getItem: function (k) { return simpan[k] || null; } }; var wadah = { className: '', innerHTML: '' }; function $(id) { return wadah; }"
          " function esk(x) { return String(x); } var barisItems = [], nominalDiketik = '', ditolak = 0; function tolakEntri() { ditolak++; } function lupakanYakinD() {} function gambarLcd() {} function gambarBaris() {} function hargaSering() { return []; }\n"
          + src + "\nmuatRingkasanD(); gambarTutsCepat(); var h = daftarProdukD.map(function (q) { return !!q.habis; }); var t0 = wadah.innerHTML;"
          " tambahProdukD(0); var n1 = barisItems.length, d1 = ditolak, t1 = wadah.innerHTML; tambahProdukD(0); var n2 = barisItems.length; tambahProdukD(1); var n3 = barisItems.length;"
          " print(JSON.stringify({ h: h, n1: n1, d1: d1, n2: n2, n3: n3, tanda0: /stok habis/.test(t0), tanya: /ketuk lagi bila barangnya ada/.test(t1), habis1: (t0.match(/stok habis/g) || []).length }));")
    import tempfile, subprocess
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); nama = f.name
    r = subprocess.run([JSC, nama], capture_output=True, text=True, timeout=120); os.unlink(nama)
    try: H = json.loads((r.stdout or '').strip().split('\n')[-1])
    except Exception: return out + [('KD-4: jsc jatuh ' + (r.stderr or r.stdout)[-300:], False, '')]
    out.append(('KD-4: tuts bernama barang habis (kemasan sisa 0, karung 50 kg dengan buku 20 kg) bertanda "stok habis"; buku ikut timbang 49,9 kg = 1 karung nominal TIDAK bertanda; ketukan pertama = tanya (tidak masuk), kedua = masuk; barang berstok langsung masuk',
                H['h'] == [True, False, True, False] and H['tanda0'] and H['habis1'] == 2 and H['n1'] == 0 and H['d1'] == 1 and H['tanya'] and H['n2'] == 1 and H['n3'] == 2, H))
    return out


# ---------- PANGGUNG (8 Des 2026, temuan perburuan bug kasir darurat): SKRIP ASLI halaman dimuat utuh di jsc lewat alat-uji/kasir_emulator.js ----------
# (DOM, localStorage, navigator, pewaktu tiruan — pewaktu tidak dijalankan), lalu fungsi halaman dipanggil seperti ketukan tombol (tekanAngka, simpanNominal, …).
# Server Firestore PALSU di H.fetch: nota (:commit / PATCH penjualan) dijawab menurut PALSU.mode, denyut (perangkatStatus) dicatat isinya. Angka & nama contoh.
EMU = 'alat-uji/kasir_emulator.js'
PANGGUNG = r"""
var CEK = [], J = JSON.stringify;
function ok(nama, syarat, ket) { CEK.push([nama, !!syarat, syarat ? '' : String(ket === undefined ? '' : J(ket)).slice(0, 500)]); }
var PALSU = { mode: 'ok', nota: [], denyut: [] };
function __nilai(v) { if (!v) return null; if ('integerValue' in v) return Number(v.integerValue); if ('doubleValue' in v) return v.doubleValue; if ('stringValue' in v) return v.stringValue; if ('booleanValue' in v) return v.booleanValue; return null; }
function __isi(badan) { var o = {}; try { var f = JSON.parse(badan).fields || {}; for (var k in f) o[k] = __nilai(f[k]); } catch (e) {} return o; }
var H = { tidur: function () { return Promise.resolve(); },
  fetch: function (url, opsi) {
    opsi = opsi || {}; var m = String(opsi.method || 'GET').toUpperCase(); var status = 200, isi = {};
    var nota = url.indexOf(':commit') >= 0 || (m === 'PATCH' && url.indexOf('/documents/penjualan/') >= 0);
    if (url.indexOf('/documents/perangkatStatus/') >= 0) PALSU.denyut.push(__isi(opsi.body));
    else if (nota) {
      status = PALSU.mode === '403' ? 403 : PALSU.mode === '503' ? 503 : 200;
      if (status === 403) isi = { error: { code: 403, status: 'PERMISSION_DENIED', message: 'Missing or insufficient permissions.' } };
      if (status === 200) PALSU.nota.push(url);
    } else if (m === 'GET') status = 404;
    return Promise.resolve({ status: status, ok: status >= 200 && status < 300, json: function () { return Promise.resolve(isi); }, text: function () { return Promise.resolve(J(isi)); } });
  } };
function __tenang() { for (var i = 0; i < 300; i++) drainMicrotasks(); }
function __buka(simpanan, mode) {
  // kiriman halaman sebelumnya yang masih berjalan dituntaskan DULU — kalau tidak, rantainya membaca localStorage halaman baru dan ikut mengirim
  __tenang();
  PALSU.mode = mode || 'ok'; PALSU.nota = []; PALSU.denyut = []; var h = null;
  KASIR_UJI.jalankan(H, SKRIP, Object.assign({ kasir_auth_v1: J({ refreshToken: 'r-contoh', idToken: 't-contoh', kedaluwarsa: 4102444800000 }) }, simpanan || {}))
    .then(function (x) { h = x; }, function (e) { h = { galat: String(e) }; });
  for (var i = 0; i < 300 && !h; i++) drainMicrotasks();
  if (!h || h.galat) throw new Error('halaman tidak termuat: ' + (h ? h.galat : 'tanpa hasil'));
}
function __antre() { return JSON.parse(localStorage.getItem('darurat_antrean_v1') || '[]'); }
function __ketik(s) { String(s).split('').forEach(function (c) { tekanAngka(c); }); }
function __tombol() { return document.getElementById('btnSimpan').textContent; }
function __lcd() { return document.getElementById('lcdAngka').textContent; }
function __kemasan(h) { return { h: h, p: { t: 'kemasan', label: 'Contoh 25kg', namaProduk: 'Contoh', ukuran: 25, hppPerUnit: 1000, harga: h } }; }
function __bagian(nama, f) { try { f(); } catch (e) { ok(nama + ' — skenario jatuh', false, String(e && (e.stack || e.message) || e)); } }

__bagian('KD-1', function () {
  // A · harga dua karung (contoh 1.450.000) lalu jari terus mengetik 145 → ditanya dulu, ketukan kedua baru tercatat
  __buka(); __ketik('1450000145'); simpanNominal(); var a1 = __antre().length, t1 = __tombol();
  simpanNominal(); var a2 = __antre(), t2 = __tombol(); __tenang();
  ok('KD-1: Rp1.450.000.145 — SIMPAN pertama TIDAK mencatat apa pun & tombol bertanya "YAKIN Rp1.450.000.145? KETUK LAGI"; SIMPAN kedua mencatat persis satu karcis & tombol kembali "SIMPAN"',
    a1 === 0 && t1 === 'YAKIN Rp1.450.000.145? KETUK LAGI' && a2.length === 1 && a2[0].data.hargaTotal === 1450000145 && t2 === 'SIMPAN', { a1: a1, t1: t1, a2: a2.length, t2: t2 });
  // B · nota biasa & tepat di batas: sekali ketuk
  __buka(); __ketik('3200000'); simpanNominal(); var b1 = __antre().length; __tenang(); __ketik('5000000'); simpanNominal(); var b2 = __antre();
  ok('KD-1: nota Rp3.200.000 dan nota tepat Rp5.000.000 (batas owner) langsung tercatat sekali ketuk', b1 === 1 && b2.length === 1 && b2[0].data.hargaTotal === 5000000 && __tombol().indexOf('YAKIN') < 0, { b1: b1, b2: b2.length, t: __tombol() });
  __tenang();
  // C · angka diubah sesudah ditanya (walau kembali ke angka yang sama) = ditanya lagi
  __ketik('6000000'); simpanNominal(); var c1 = __antre().length; hapusAngka(); var tc = __tombol(); tekanAngka('0'); simpanNominal(); var c2 = __antre().length, t3 = __tombol();
  simpanNominal(); var c3 = __antre();
  ok('KD-1: sesudah ditanya lalu angka diubah (HAPUS, ketik lagi — angkanya kembali sama) tombol kembali "SIMPAN" dan SIMPAN berikutnya MENANYA lagi; baru ketukan sesudahnya mencatat',
    c1 === 0 && tc === 'SIMPAN' && c2 === 0 && /^YAKIN Rp6\.000\.000\?/.test(t3) && c3.length === 1 && c3[0].data.hargaTotal === 6000000, { c1: c1, tc: tc, c2: c2, t3: t3, c3: c3.length });
  __tenang();
  // D · keranjang tuts bernama di atas batas: pertanyaan TIDAK meninggalkan pembulatan di keranjang (dulu daftar = baris yang sama → harganya ikut naik)
  __buka(); barisItems = [__kemasan(2600100), __kemasan(2600100)]; pilihBayarD('Tunai'); simpanNominal();
  var d1 = __antre().length, td = __tombol(), hd = barisItems.map(function (x) { return x.h; });
  pilihBayarD('Qris'); var tq = __tombol(), lq = __lcd(); simpanNominal(); var d2 = __antre().length; simpanNominal(); var dq = __antre();
  ok('KD-1: keranjang tuts Tunai Rp5.200.200 → ditanya "YAKIN Rp5.200.500" (sudah dibulatkan) dan harga baris di keranjang TETAP 2.600.100; pindah ke QRIS: tombol kembali "SIMPAN", LCD Rp5.200.200 (tanpa sisa pembulatan), ditanya lagi, lalu tercatat persis',
    d1 === 0 && td === 'YAKIN Rp5.200.500? KETUK LAGI' && J(hd) === J([2600100, 2600100]) && tq === 'SIMPAN' && lq === 'Rp5.200.200' && d2 === 0
    && J(dq.map(function (x) { return [x.data.hargaTotal, x.data.caraBayar, x.data.pembulatan || 0]; })) === J([[2600100, 'QRIS', 0], [2600100, 'QRIS', 0]]),
    { d1: d1, td: td, hd: hd, tq: tq, lq: lq, d2: d2, dq: dq.map(function (x) { return [x.data.hargaTotal, x.data.caraBayar, x.data.pembulatan || 0]; }) });
  __tenang(); barisItems = [__kemasan(2600100), __kemasan(2600100)]; pilihBayarD('Tunai'); simpanNominal(); simpanNominal(); var dt = __antre();
  ok('KD-1: keranjang tuts yang sama Tunai, dua ketukan → tercatat 2.600.100 + 2.600.400 (pembulatan Rp300 menempel di baris terakhir, sekali saja)',
    J(dt.map(function (x) { return [x.data.hargaTotal, x.data.pembulatan || 0]; })) === J([[2600100, 0], [2600400, 300]]), dt.map(function (x) { return [x.data.hargaTotal, x.data.pembulatan || 0]; }));
});

// KD-3 · denyut sesudah kiriman antrean: karcis antre sejak sinyal putus, HP dibuka lagi → denyut pembuka (antrean lama) lalu kiriman; denyut sesudah
// kiriman dulu tertahan penahan satu menit. Pewaktu tidak berjalan di panggung: denyut yang tercatat = denyut pembuka + yang dipicu kiriman saja.
function __karcis(no, tgl) { var id = 1765162800000 + no + 0.5; return { koleksi: 'penjualan', docId: String(id), data: { id: id, tanggal: tgl || '2026-12-08', jam: '10:0' + no,
  jenis: 'kasir_darurat_nominal', namaProduk: '(tidak tercatat — kasir darurat)', hargaTotal: 15000 * no, caraBayar: 'Tunai', namaPelanggan: '', grupNota: id, oleh: '(darurat tanpa nama)', perangkat: 'd-contoh-1' } }; }
function __denyut() { return PALSU.denyut.map(function (x) { return [x.antrean, x.gagal]; }); }
function __ditolak() { return JSON.parse(localStorage.getItem('darurat_gagal_v1') || '[]'); }
__bagian('KD-3', function () {
  __buka({ darurat_antrean_v1: J([__karcis(1), __karcis(2)]) });
  ok('KD-3: 2 karcis antre, HP dibuka → denyut pembuka "2 antre", dua nota terkirim, lalu denyut KEDUA langsung melapor "0 antre · 0 ditolak" (dulu tertahan satu menit: owner melihat 2 antre & kunci bulan menolak)',
    PALSU.nota.length === 2 && __antre().length === 0 && J(__denyut()) === J([[2, 0], [0, 0]]), { nota: PALSU.nota.length, antre: __antre().length, denyut: __denyut() });
  __buka({ darurat_antrean_v1: J([__karcis(1, '2026-10-31')]) }, '403');
  ok('KD-3: karcis bulan terkunci ditolak server (403) → denyut sesudahnya langsung "0 antre · 1 ditolak" (dulu "1 antre · 0 ditolak" sampai denyut berikutnya)',
    PALSU.nota.length === 0 && __antre().length === 0 && __ditolak().length === 1 && J(__denyut()) === J([[1, 0], [0, 1]]), { nota: PALSU.nota.length, antre: __antre().length, ditolak: __ditolak().length, denyut: __denyut() });
  __buka({ darurat_antrean_v1: J([__karcis(1)]) }, '503'); var c0 = __denyut();
  kirimAntrean(false); __tenang(); kirimAntrean(false); __tenang(); var c1 = __denyut();
  PALSU.mode = 'ok'; kirimAntrean(false); __tenang(); var c2 = __denyut();
  ok('KD-3: penahan satu menit TETAP untuk angka yang sama — server sibuk (503) tiga kali kirim ulang = satu denyut saja "1 antre"; begitu terkirim, denyut "0 antre" langsung',
    J(c0) === J([[1, 0]]) && J(c1) === J([[1, 0]]) && J(c2) === J([[1, 0], [0, 0]]) && __antre().length === 0, { c0: c0, c1: c1, c2: c2, antre: __antre().length });
});

// KD-7 (dibetulkan 9 Des 2026): pembulatan Rp500 di kasir darurat TETAP Tunai saja — keputusan owner 2 Okt 2026 (docs/audit-39b-temuan.md no. 44
// "Buang aja": Kredit di kasir darurat tidak dibulatkan; Jual /baru/ membulatkan bon, bedanya disengaja). Commit KD-7 19b5e3a sempat ikut membulatkan Kredit
// tanpa keputusan owner yang baru — dicabut. Harga contoh yang tidak bulat.
function __catat(baris, cara, nama) {
  barisItems = baris; pilihBayarD(cara); document.getElementById('namaPembeliD').value = nama || ''; var lcd = __lcd(), daftar = document.getElementById('daftarBaris').innerHTML;
  simpanNominal(); var a = __antre().map(function (x) { return [x.data.hargaTotal, x.data.pembulatan || 0, x.data.caraBayar]; }); __tenang(); localStorage.setItem('darurat_antrean_v1', '[]');
  return { lcd: lcd, label: (/Pembulatan [a-z]+ Rp500/.exec(daftar) || [''])[0], karcis: a };
}
__bagian('KD-7', function () {
  __buka();
  var k = __catat([__kemasan(51750)], 'Kredit', 'Pelanggan Contoh');
  ok('KD-7: bon (Kredit) kemasan dari tuts Rp51.750 TIDAK dibulatkan (keputusan owner 2 Okt, audit 39b no. 44) — LCD Rp51.750, tanpa baris pembulatan, karcis Rp51.750 tanpa jejak pembulatan',
    k.lcd === 'Rp51.750' && k.label === '' && J(k.karcis) === J([[51750, 0, 'Kredit']]), k);
  var q = __catat([__kemasan(51750)], 'Qris');
  ok('KD-7: QRIS tetap persis — Rp51.750 tanpa pembulatan', q.lcd === 'Rp51.750' && q.label === '' && J(q.karcis) === J([[51750, 0, 'QRIS']]), q);
  var t = __catat([__kemasan(51750)], 'Tunai');
  ok('KD-7: Tunai tetap dibulatkan seperti dulu — Rp52.000, baris "Pembulatan tunai Rp500"', t.lcd === 'Rp52.000' && t.label === 'Pembulatan tunai Rp500' && J(t.karcis) === J([[52000, 250, 'Tunai']]), t);
  var c = __catat([__kemasan(51750), { h: 1200, p: null }], 'Tunai');
  ok('KD-7: Tunai bercampur angka ketikan TIDAK dibulatkan (syarat sempit: semua baris dari tuts) — Rp52.950 tetap Rp52.950', c.lcd === 'Rp52.950' && c.label === '' && J(c.karcis) === J([[51750, 0, 'Tunai'], [1200, 0, 'Tunai']]), c);
});
print(J({ cek: CEK }));
"""


def skrip_darurat(html):
    """skrip sebaris kasir darurat (yang memuat kirimAntrean) — sama dengan uji_rules_emulator.skrip_halaman."""
    xs = [s for s in re.findall(r'<script>(.*?)</script>', html, re.S) if 'function kirimAntrean' in s]
    if len(xs) != 1: raise ValueError('skrip kirimAntrean di kasir darurat: %d (harus 1)' % len(xs))
    return xs[0]


def jalan_panggung(t):
    try: skrip = skrip_darurat(t[DARURAT])
    except ValueError as e: return [('panggung kasir darurat: ' + str(e), False, '')]
    js = open(os.path.join(AKAR, EMU), encoding='utf-8').read() + '\nvar SKRIP = ' + json.dumps(skrip) + ';\n' + PANGGUNG
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); nama = f.name
    r = subprocess.run([JSC, nama], capture_output=True, text=True, timeout=120, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(nama)
    try: H = json.loads([x for x in (r.stdout or '').strip().split('\n') if x.startswith('{')][-1])
    except Exception: return [('panggung kasir darurat: jsc jatuh ' + (r.stderr or r.stdout)[-400:], False, '')]
    return [(n, c, k) for n, c, k in H['cek']] or [('panggung kasir darurat: tanpa skenario', False, '')]


def semua(ganti=None, bagian=('statis', 'jsc', 'peramban')):
    """ganti = {berkas: [(lama, baru)]} (kontrol); kunci '@nama' = global uji_antrean_kasir (UA.ganti_alat — mis. csp_salinan, PENJAGA_CSP)."""
    ganti = ganti or {}
    with UA.ganti_alat(dict((k[1:], v) for k, v in ganti.items() if k.startswith('@')), UA):
        return _semua(dict((k, v) for k, v in ganti.items() if not k.startswith('@')), bagian)


def _semua(ganti, bagian):
    t = baca(ganti); out = []
    if 'statis' in bagian: out += periksa_statis(t)
    if 'jsc' in bagian:
        l, g = jalan_jsc(t); out += [('jsc · ' + x, False, '') for x in g] + [('jsc · %d skenario' % l, l > 0 and not g, '')]
        out.append(('__jsc_lulus', True, l))
        out += jalan_kd4(t)
        out += jalan_panggung(t)
    if 'peramban' in bagian: out += periksa_peramban(t)
    return out


KONTROL = [
    ('KD-1: nota besar langsung tercatat (tanpa ketukan kedua)', {DARURAT: [("  if (totalNota > BATAS_YAKIN_D && yakinBesarD !== totalNota) {", "  if (false) {")]}, ('jsc',)),
    ('KD-1: batas dibandingkan ≥ (nota tepat Rp5.000.000 ikut ditanya)', {DARURAT: [("  if (totalNota > BATAS_YAKIN_D && yakinBesarD !== totalNota) {", "  if (totalNota >= BATAS_YAKIN_D && yakinBesarD !== totalNota) {")]}, ('jsc',)),
    ('KD-1: angka diubah sesudah ditanya tidak membatalkan pertanyaan', {DARURAT: [("function tekanAngka(d) {\n  lupakanYakinD();\n", "function tekanAngka(d) {\n"),
                                                                                   ("function hapusAngka() { lupakanYakinD(); ", "function hapusAngka() { ")]}, ('jsc',)),
    ('KD-1: daftar = baris keranjang yang sama (pembulatan menempel di keranjang saat ditanya)', {DARURAT: [("  var daftar = barisItems.map(function (x) { return { h: x.h, p: x.p }; });", "  var daftar = barisItems.slice();")]}, ('jsc',)),
    ('KD-1: ganti cara bayar tidak membatalkan pertanyaan', {DARURAT: [("function pilihBayarD(c) {\n  lupakanYakinD();\n", "function pilihBayarD(c) {\n")]}, ('jsc',)),
    ('KD-3: kiriman selesai tidak memaksa denyut (laporan basi tertahan satu menit)', {DARURAT: [("    if (!laporD || laporD.antrean !== ambilAntrean().length || laporD.gagal !== ambilGagal().length) denyutTerakhirD = 0;\n", "")]}, ('jsc',)),
    ('KD-3: denyut dipaksa tiap kiriman selesai walau angkanya sama (banjir denyut)', {DARURAT: [("    if (!laporD || laporD.antrean !== ambilAntrean().length || laporD.gagal !== ambilGagal().length) denyutTerakhirD = 0;\n", "    denyutTerakhirD = 0;\n")]}, ('jsc',)),
    ('KD-3: angka denyut terakhir tidak diingat', {DARURAT: [("  laporD = { antrean: isi.antrean, gagal: isi.gagal };\n", "")]}, ('jsc',)),
    ('KD-7 betulkan: bon (Kredit) ikut dibulatkan lagi tanpa keputusan owner (isi commit 19b5e3a)', {DARURAT: [("  if (bayarDAktif !== 'Tunai') return 0;", "  if (bayarDAktif !== 'Tunai' && bayarDAktif !== 'Kredit') return 0;")]}, ('jsc',)),
    ('KD-7: QRIS ikut dibulatkan', {DARURAT: [("  if (bayarDAktif !== 'Tunai') return 0;", "  if (false) return 0;")]}, ('jsc',)),
    ('KD-7: Tunai tidak dibulatkan lagi', {DARURAT: [("  if (bayarDAktif !== 'Tunai') return 0;", "  return 0;")]}, ('jsc',)),
    ('KD-7: nota bercampur angka ketikan ikut dibulatkan', {DARURAT: [("  if (!semuaDariTuts(daftar)) return 0;\n", "")]}, ('jsc',)),
    ('KD-4: tuts barang habis langsung masuk sekali ketuk', {DARURAT: [("if (q.habis && habisDiketukD !== i) { habisDiketukD = i; tolakEntri(); gambarTutsCepat(); return; }", "")]}, ('jsc',)),
    ('KD-4 penyanggah: buku ikut timbang dibandingkan kg asli lagi (karung terakhir 49,9 kg = habis)', {DARURAT: [("habis: (m.karungAda && m.karungAda[berat] != null) ? !(m.karungAda[berat] >= 1) : !((Number(m.sisaKg) || 0) >= berat) });", "habis: !((Number(m.sisaKg) || 0) >= berat) });")]}, ('jsc',)),
    ('KD-8: bacaan nama penjaga lama dipasang lagi', {DARURAT: [("trx.oleh = '(darurat tanpa nama)';", "trx.oleh = localStorage.getItem('kasir_operator_v1') || '(darurat tanpa nama)';")]}, ('jsc',)),
    ('penyusun /baru/ beda dari sistem lama (modal kemasan dinolkan; sidik pembantu)', {'baru/js/mesin/pembantu.js': [("hppPerUnit: s.hppRataRataPerUnit || 0, hargaPerUnit: h ? h.hargaPerUnit : 0 };", "hppPerUnit: 0, hargaPerUnit: h ? h.hargaPerUnit : 0 };")]}, ('statis', 'jsc')),
    ('dokumen katalog berurutan lain', {'baru/js/data/katalog-kasir.js': [("return { id: KK_ID, diperbaruiPada: kini, kemasan: isi.kemasan, merkKarung: isi.merkKarung,", "return { diperbaruiPada: kini, id: KK_ID, kemasan: isi.kemasan, merkKarung: isi.merkKarung,")]}, ('jsc',)),
    ('pembanding tertipu urutan kunci Firestore', {'baru/js/data/katalog-kasir.js': [("return JSON.stringify(kkUrut({ kemasan:", "return JSON.stringify(({ kemasan:")]}, ('jsc',)),
    ('katalog "seandainya" dari cache SEBELUM kiriman', {'baru/js/data/katalog-kasir.js': [("const isi = denganCacheSementara(daftar, kkIsi); if (!isi) return daftar;", "const isi = kkIsi(); if (!isi) return daftar;")]}, ('jsc',)),
    ('cache tidak dikembalikan sesudah "seandainya"', {'baru/js/data/toko.js': [("  });\n  try { return fn(); } finally { Object.keys(simpan).forEach((c) => { _cache[c] = simpan[c]; }); naikVersi(null); }", "  });\n  return fn();")]}, ('jsc',)),
    ('39b-17: kabar tetap bilang katalog ikut walau gerbang tertutup', {'baru/js/data/katalog-kasir.js': [("if ((g && g.boleh) || dokumen.some((d) => d.koleksi === KK_KOLEKSI)", "if (true || dokumen.some((d) => d.koleksi === KK_KOLEKSI)")]}, ('jsc',)),
    ('terbit harga tidak menyertakan katalog kasir', {'baru/js/layar/harga.js': [("hgTerbitkan: async () => { const r = HG.susunTerbit(waktu(), st().yakinRugi); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true, yakinRugi: !!r.perluYakin }); if (await tulis(kkSertakanKiriman(r, waktu().kini)))", "hgTerbitkan: async () => { const r = HG.susunTerbit(waktu(), st().yakinRugi); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true, yakinRugi: !!r.perluYakin }); if (await tulis(r))")]}, ('statis',)),
    ('gerbang terbit dari salinan perangkat', {'baru/js/data/katalog-kasir.js': [("if (k.dariCache > 0) return", "if (false) return")]}, ('jsc',)),
    ('gerbang terbit tanpa katalog server terbaca', {'baru/js/data/katalog-kasir.js': [("if (_kkServer.ada === null || !_kkServer.dariServer) return", "if (false) return")]}, ('jsc',)),
    ('katalog ditulis dengan atribusi & jejak', {'baru/js/data/firebase.js': [("    if (kkMentah(x.koleksi) || x.koleksi === 'bonPublik') { b.set(doc(db, x.koleksi, String(x.data.id)), x.data); ditulis.push({ koleksi: x.koleksi, data: x.data }); return; }", "")]}, ('statis',)),
    ('penerbit otomatis terbit walau isinya sama', {'baru/js/data/firebase.js': [("if (!isi || kkTertinggal(isi) !== true) return;", "if (!isi) return;")]}, ('statis',)),
    # (pensiun 3 Okt 2026) kontrol penjaga tulis index.html, buku kecil bayar bon kasir.html, dan K2 (waktu server katalog darurat) dihapus bersama objeknya
    ('Beranda diam soal perubahan yang belum sampai', {'baru/js/data/katalog-kasir.js': [("  if (tg) out.push({ teks: 'Katalog kasir: ada perubahan", "  if (false) out.push({ teks: 'Katalog kasir: ada perubahan")]}, ('jsc',)),
    ('HP penjaga yang masih memegang katalog lama tidak disebut', {'baru/js/data/katalog-kasir.js': [("(!isFinite(pegang) || pegang < terbitMs)", "false")]}, ('jsc',)),
    ('kasir darurat tidak mengambil katalog saat layar dinyalakan', {DARURAT: [("document.addEventListener('visibilitychange', function () { if (!document.hidden) segarkanRingkasanD(); });\n", "")]}, ('statis', 'peramban')),
    ('kasir darurat tidak mengambil katalog berkala', {DARURAT: [("setInterval(function () { if (!document.hidden) segarkanRingkasanD(); }, 300000);\n", "")]}, ('statis', 'peramban')),
    ('denyut tanpa cap katalog', {DARURAT: [("    versi: VERSI_APLIKASI,\n    katalog: katalogDipegangD()", "    versi: VERSI_APLIKASI")]}, ('statis', 'peramban')),
    ('sw-kasir.js naik tanpa /baru/ ikut', {'sw-kasir.js': [("const VERSI = 'kasir-v36';", "const VERSI = 'kasir-v37';")]}, ('statis',)),
    ('Beranda menyebut lagi perangkat kasir.html yang sudah pensiun', {'baru/js/data/katalog-kasir.js': [("    if (kpNamaAplikasiKasir(p) === 'kasir') return;\n", "")]}, ('jsc',)),
    ('dokumen katalog tanpa bagian piutang (bentuk sistem lama berubah)', {'baru/js/data/katalog-kasir.js': [(", piutang: isi.piutang", "")]}, ('jsc',)),
    ('persis: dokumen katalog tanpa daftar id', {'baru/js/data/katalog-kasir.js': [(", bayarBonTerhitung: isi.bayarBonTerhitung || [], bayarBonSejak:", ", bayarBonSejak:")]}, ('jsc',)),
    ('persis: daftar id tidak ikut pembanding katalog (tidak terbit ulang)', {'baru/js/data/katalog-kasir.js': [(", bayarBonTerhitung: d.bayarBonTerhitung || [], bayarBonSejak:", ", bayarBonSejak:")]}, ('jsc',)),
    ('persis: daftar id kembali berjendela jam perangkat', {'baru/js/data/katalog-kasir.js': [("m.tipe === 'bayar' && kunciPelanggan(m.namaPelanggan)).map(", "m.tipe === 'bayar' && kunciPelanggan(m.namaPelanggan) && (m.tanggal || '') >= new Date(Date.now() - 45 * 86400000).toISOString().slice(0, 10)).map(")]}, ('jsc',)),
    ('persis: tanda awal buku tidak ikut dokumen', {'baru/js/data/katalog-kasir.js': [(", bayarBonSejak: isi.bayarBonSejak || '' };", " };")]}, ('jsc',)),
    ('persis: pembayaran tanpa nama ikut daftar (tidak dihitung hitungPiutang)', {'baru/js/data/katalog-kasir.js': [("m.tipe === 'bayar' && kunciPelanggan(m.namaPelanggan)).map(", "m.tipe === 'bayar').map(")]}, ('jsc',)),
    # owner 3 Okt (perkuat): salinan uji kembali dilonggarkan ke 'unsafe-inline' — statis (CSP salinan) & peramban (kanari ikut jalan)
    ("salinan uji kembali melonggarkan script-src ke 'unsafe-inline' (statis)", {'@csp_salinan': UA._salinan_longgar}, ('statis',)),
    ("salinan uji kembali melonggarkan script-src ke 'unsafe-inline' (peramban: kanari ikut jalan)", {'@csp_salinan': UA._salinan_longgar}, ('peramban',)),
    ('HP v27 disebut "harga baru baru sampai" lagi (lantai ambil-sendiri disamakan dengan versi terbaru)', {'baru/js/data/katalog-kasir.js': [("export const KK_VERSI_AMBIL_SENDIRI = 'kasir-v27';", "export const KK_VERSI_AMBIL_SENDIRI = 'kasir-v33';")]}, ('jsc',)),
]

if __name__ == '__main__':
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, ganti, bagian in KONTROL:
            try: h = semua(ganti, bagian)
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' · ' + str(e)[:120]); kode = 3; continue
            g = [x for x in h if not x[1]]
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][0][:120] if g else '-'))
            if not g: kode = 3
        print(teks_stat())
        sys.exit(kode)
    h = semua(); g = [x for x in h if not x[1]]
    jsc_l = next((x[2] for x in h if x[0] == '__jsc_lulus'), 0); tampak = [x for x in h if x[0] != '__jsc_lulus']
    for n, _, k in g: print('   ✗ ' + n + (' → ' + json.dumps(k, ensure_ascii=False)[:400] if k not in ('', None) else ''))
    n_lulus = len([x for x in tampak if x[1]]) - 1 + jsc_l
    print('KATALOG KASIR dari /baru/ (25c)%s: %d lulus · %d gagal' % (' + cadangan ' + os.path.basename(cadangan_toko()) if cadangan_toko() else '', n_lulus, len(g)))
    print(teks_stat())
    sys.exit(1 if g else 0)
