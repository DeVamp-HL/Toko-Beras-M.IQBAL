#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_titipan.py — titipan uang keluar & pesan dari tablet, notifikasi dalam aplikasi, dan notifikasi HP owner (owner 21 Nov 2026), dijalankan ASLI di jsc
dengan data tiruan, ditambah pemeriksaan pemasangannya.

Kenapa ada: titipan menyentuh uang toko (laci, laba, kasbon) lewat tangan orang lain. Satu cacat lama sudah ketemu saat paket ini dibangun: papan
Persetujuan menandai titipan "disetujui" TANPA menulis uangnya, dan "setujui sekaligus" hanya mengirim dokumen pertama tiap putusan.

Yang dipegang:
  · tablet menulis HANYA persetujuan "menunggu" berbentuk rules v13 (jenis sah, nominal bulat > 0, atas nama sendiri, tanpa kolom keputusan / betulan)
  · menyetujui = satu kiriman: persetujuan disetujui + uangnya (belanja toko / untuk karyawan → pengeluaranHarian kategori toko; kasbon → kasbonMutasi
    ambil) bertanggal & berjam TITIPANNYA, dari laci, menunjuk titipannya (dariPersetujuan); betulan owner menimpa tetapi angka asli tetap tercatat
  · penjaga: putus dua kali, uang dobel, bulan terkunci, tolak tanpa alasan, jenis / nominal tidak sah; titipan lama tanpa kolom jenis = belanja toko
  · pesan: dibaca + balasan; tidak pernah ikut "setujui sekaligus"; papan Persetujuan & Uang memutus lewat pintu yang SAMA
  · notifikasi dalam aplikasi: owner diberi kabar permintaan BARU (bukan saat aplikasi dibuka); tablet diberi kabar putusan permintaannya sendiri
  · isi push server (functions/pesan.js): hanya permintaan menunggu, teks pendek, data semua teks; token mati dikenali; lokasi fungsi = lokasi database
  · service worker notifikasi membaca pesan DATA FCM & selalu menampilkan notifikasi; dukungan perangkat (iPhone hanya dari Layar Utama)
  · pemasangan: rules v13 notifOwner owner saja, CSP, firebase.json, kartu tablet & owner, tutup hari, setujui sekaligus mengirim SEMUA dokumen

    python3 alat-uji/uji_titipan.py            → 0 = lulus, 1 = gagal
    python3 alat-uji/uji_titipan.py --kontrol  → tiap kerusakan WAJIB ketahuan; 0 = semua tertangkap, 3 = ada yang lolos
"""
import os, re, sys, json, subprocess, tempfile

AKAR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundel_baru  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
FMT = 'baru/js/inti/format.js'; TPL = 'baru/js/layar/titipan-logika.js'; KBL = 'baru/js/layar/kabar-baru-logika.js'
PSN = 'functions/pesan.js'; SWN = 'baru/notif/sw-notif.js'; NHP = 'baru/js/data/notif-hp.js'
SL = 'baru/js/layar/sistem-logika.js'; UG = 'baru/js/layar/uang-logika.js'; UJ = 'baru/js/layar/uang.js'; MN = 'baru/js/layar/menu.js'; TPP = 'baru/js/layar/titipan-panel.js'
AK = 'baru/js/data/akses.js'; TH = 'baru/js/layar/tutup-hari-logika.js'; APP = 'baru/js/app.js'; IDX = 'baru/index.html'; RULES = 'firestore.rules'
FJ = 'firebase.json'; FIX = 'functions/index.js'; PAS = 'functions/pasang.sh'; FB = 'baru/js/data/firebase.js'; KER = 'baru/css/kerangka.css'; TKO = 'baru/js/data/toko.js'
BERKAS = [FMT, TPL, KBL, PSN, SWN, NHP, SL, UG, UJ, MN, TPP, AK, TH, APP, IDX, RULES, FJ, FIX, PAS, FB, KER, TKO]

# data/toko.js tiruan: koleksi di __DB, bulan terkunci di __KUNCI
TIRUAN = r"""
var __DB = { persetujuan: [], harian: [], kasbon: [] }; var __KUNCI = '';
function cacheMentah(n) { return __DB[n === 'persetujuan' ? 'persetujuan' : n] || []; }
function ambilPengeluaranHarian() { return __DB.harian; } function ambilKasbonMutasi() { return __DB.kasbon; }
function tolakKunciTanggal(t) { return __KUNCI && String(t || '').slice(0, 7) <= __KUNCI ? 'bulan ' + String(t).slice(0, 7) + ' sudah dikunci' : ''; }
// v15 (barang masuk tablet): kedatangan, pembayaran bon pemasok, kunci kedatangan, kunci nama, buku bon tiruan (hitungBayar asli diuji di uji_masuk_tablet.py)
function ambilSemuaBatch() { return __DB.batchMasuk || []; } function ambilUtangPemasokMutasi() { return __DB.utangPemasokMutasi || []; }
function tolakKunci() { return ''; } function kunciPelanggan(n) { return String(n || '').trim().toLowerCase(); }
// paket C (SCM-1): pasangan beli-jadi kemasan jadi (uji perilakunya di uji_masuk_tablet.py & uji_owner_tablet.py); kunciKemasan = bentuk pembantu.js;
// hitungHppMerkDalamBatch = rumus mesin (porsi bongkar menurut kg)
function ambilProduksi() { return __DB.produksiKemasan || []; }
function kunciKemasan(nama, ukuran) { const u = Number(ukuran); return String(nama || '') + '|' + (isFinite(u) ? u : String(ukuran || '')); }
function hitungHppMerkDalamBatch(daftarMerk, biayaBongkar) { const t = daftarMerk.reduce((a, m) => a + m.totalKg, 0);
  return daftarMerk.map((m) => { const alokasiBongkar = t > 0 ? (m.totalKg / t) * biayaBongkar : 0; return Object.assign({}, m, { alokasiBongkar, hppPerKg: m.totalKg > 0 ? (m.subtotalHarga + alokasiBongkar) / m.totalKg : 0 }); }); }
function hitungBayar(d) { const bon = (__DB.bon || []).find((b) => String(b.id) === String(d.bonId)) || null; const n = Number(d.ketik) || 0;
  return { B: { bon: __DB.bon || [] }, bon, n, lunas: !!bon && n === bon.sisa, tolak: !bon ? 'Pilih bon yang dibayar' : n > bon.sisa ? 'Melebihi sisa bon ini' : '' }; }
"""

PEMERIKSA = r"""
const hasil = []; const cek = (nama, ok, ket) => hasil.push({ nama, ok: !!ok, ket: ket === undefined ? '' : (typeof ket === 'string' ? ket : JSON.stringify(ket)) });
let _id = 0; const W = { tanggal: '2026-11-22', jam: '09:15', kini: '2026-11-22T02:15:00.000Z', idUnik: () => 'id' + (++_id) };
const BEN = { jenis: 'aktif', peran: 'ben', nama: 'Penjaga A', uid: 'uid-tablet' }; const LAIN = { jenis: 'aktif', peran: 'karyawan', nama: 'Orang B', uid: 'uid-lain' };
const OWNER = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'uid-owner' };
const tulis = (r) => { (r.dokumen || []).forEach((x) => { const k = x.koleksi === 'pengeluaranHarian' ? 'harian' : x.koleksi === 'kasbonMutasi' ? 'kasbon' : x.koleksi; const a = __DB[k] = __DB[k] || []; const i = a.findIndex((d) => String(d.id) === String(x.data.id)); if (i >= 0) a[i] = x.data; else a.push(x.data); }); return r; };
const KUNCI_PUTUS = ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'koreksiOwner', 'balasan'];

// ---------- tablet menulis titipan ----------
cek('nominal: 50000, 50.000, Rp 50.000 → 50000; pecahan / huruf → NaN', tpAngka('50000') === 50000 && tpAngka('50.000') === 50000 && tpAngka('Rp 50.000') === 50000 && isNaN(tpAngka('50,5')) && isNaN(tpAngka('lima')) && isNaN(tpAngka('')));
let r = tpSusunMinta({ jenis: 'toko', nominal: '25.000', teks: 'Kantong 5 kg' }, BEN, W); const t1 = r.dokumen && r.dokumen[0].data;
cek('titipan belanja toko: satu dokumen persetujuan, tanpa dokumen uang', r.dokumen && r.dokumen.length === 1 && r.dokumen[0].koleksi === 'persetujuan', r);
cek('bentuk rules v13: uangKeluar, menunggu, jenis toko, nominal bulat 25000, mintaUid = penulis, dari laci', t1 && t1.tindakan === 'uangKeluar' && t1.status === 'menunggu' && t1.jenis === 'toko' && t1.nominal === 25000 && Number.isInteger(t1.nominal) && t1.mintaUid === 'uid-tablet' && t1.dariTempat === 'laci', t1);
cek('titipan tanpa kolom keputusan / betulan', t1 && !KUNCI_PUTUS.some((k) => k in t1), t1);
cek('belanja toko tidak membawa nama pegawai', t1 && !('namaPegawai' in t1), t1);
cek('kabar tablet: laci di buku belum berkurang', /belum berkurang/.test(r.patch.kabar), r.patch.kabar);
tulis(r);
cek('titipan yang sama tidak dikirim dua kali selagi menunggu', /tidak dikirim dua kali/.test(tpSusunMinta({ jenis: 'toko', nominal: '25000', teks: 'Kantong 5 kg' }, BEN, W).tolak || ''));
cek('jenis tidak sah ditolak', /Pilih jenisnya/.test(tpSusunMinta({ jenis: 'pribadi', nominal: '1000', teks: 'x' }, BEN, W).tolak || ''));
cek('nominal kosong / nol / pecahan ditolak', /Isi nominalnya/.test(tpSusunMinta({ jenis: 'toko', nominal: '', teks: 'x' }, BEN, W).tolak || '') && !!tpSusunMinta({ jenis: 'toko', nominal: '0', teks: 'x' }, BEN, W).tolak && /rupiah bulat/.test(tpSusunMinta({ jenis: 'toko', nominal: '10,5', teks: 'x' }, BEN, W).tolak || ''));
cek('kasbon tanpa nama ditolak; belanja tanpa keterangan ditolak', /untuk siapa/.test(tpSusunMinta({ jenis: 'kasbon', nominal: '100000' }, BEN, W).tolak || '') && /untuk apa/.test(tpSusunMinta({ jenis: 'toko', nominal: '1000', teks: '  ' }, BEN, W).tolak || ''));
cek('tanpa akun ditolak', !!tpSusunMinta({ jenis: 'toko', nominal: '1000', teks: 'x' }, null, W).tolak);
r = tulis(tpSusunMinta({ jenis: 'kasbon', nominal: '100000', teks: '', nama: 'Orang B' }, BEN, W)); const t2 = r.dokumen[0].data;
cek('kasbon: jenis kasbon, namaPegawai, keterangan boleh kosong', t2.jenis === 'kasbon' && t2.namaPegawai === 'Orang B' && t2.teks === '', t2);
r = tulis(tpSusunMinta({ jenis: 'karyawan', nominal: '15000', teks: 'Makan siang', nama: 'Orang B' }, BEN, W)); const t3 = r.dokumen[0].data;
r = tulis(tpSusunPesan('Kantong 5 kg tinggal 20 lembar', BEN, W)); const p1 = r.dokumen[0].data;
cek('pesan: tindakan pesan, menunggu, mintaUid penulis, tanpa balasan', p1.tindakan === 'pesan' && p1.status === 'menunggu' && p1.mintaUid === 'uid-tablet' && !('balasan' in p1), p1);
cek('pesan kosong / 501 huruf ditolak; 500 huruf boleh', !!tpSusunPesan('   ', BEN, W).tolak && /500 huruf/.test(tpSusunPesan('x'.repeat(501), BEN, W).tolak || '') && !tpSusunPesan('x'.repeat(500), BEN, W).tolak);
const saya = tpMilikSaya(BEN, '2026-11-22', 7);
cek('daftar tablet: empat milik akun ini, terbaru di atas, status menunggu owner', saya.length === 4 && saya.every((b) => b.status === 'menunggu' && b.namaStatus === 'menunggu owner'), saya.map((b) => b.ringkas));
cek('daftar tablet tidak memuat milik akun lain', tpMilikSaya(LAIN, '2026-11-22', 7).length === 0);
cek('kalimat titipan: jenis · nama · keterangan · rupiah', tpTeks(t2) === 'Kasbon karyawan · Orang B · Rp100.000' && tpTeks(t3) === 'Untuk karyawan · Makan siang · untuk Orang B · Rp15.000' && tpTeks(t1) === 'Belanja toko · Kantong 5 kg · Rp25.000', [tpTeks(t1), tpTeks(t2), tpTeks(t3)]);
cek('tutup hari: 3 titipan menunggu Rp140.000 sampai hari ini; sebelum hari itu nol', tpMenungguSampai('2026-11-22').n === 3 && tpMenungguSampai('2026-11-22').rp === 140000 && tpMenungguSampai('2026-11-21').n === 0 && /sudah keluar dari laci/.test(tpMenungguSampai('2026-11-22').kalimat), tpMenungguSampai('2026-11-22'));

// ---------- notifikasi dalam aplikasi (sidik sebelum putusan) ----------
const sidikOwner0 = kbSidik(OWNER); const sidikTablet0 = kbSidik(BEN); const sidikLain0 = kbSidik(LAIN);
cek('owner: 4 menunggu; tablet: 4 milik sendiri', sidikOwner0.n === 4 && Object.keys(sidikTablet0.milik).length === 4, [sidikOwner0.n, Object.keys(sidikTablet0.milik)]);
cek('pembanding pertama tidak berbunyi (aplikasi baru dibuka)', kbBanding(null, sidikOwner0).length === 0 && kbBanding(null, sidikTablet0).length === 0);

// ---------- owner memutus ----------
const W2 = { tanggal: '2026-11-23', jam: '07:30', kini: '2026-11-23T00:30:00.000Z', idUnik: () => 'id' + (++_id) };
r = tpSusunPutus(t1.id, 'setuju', {}, W2);
cek('setujui belanja toko: persetujuan disetujui + pengeluaranHarian dalam SATU kiriman', r.dokumen && r.dokumen.length === 2 && r.dokumen[0].koleksi === 'persetujuan' && r.dokumen[0].data.status === 'disetujui' && r.dokumen[1].koleksi === 'pengeluaranHarian', r);
const u1 = r.dokumen && r.dokumen[1].data;
cek('uangnya: kategori toko, untuk toko, Rp25.000, dari laci, menunjuk titipan', u1 && u1.kategori === 'toko' && u1.untuk === 'toko' && u1.nominal === 25000 && u1.dari === 'laci' && u1.dariPersetujuan === t1.id && u1.keterangan === 'Kantong 5 kg', u1);
cek('uangnya bertanggal & berjam TITIPAN (22 Nov 09:15), bukan hari disetujui (23 Nov)', u1 && u1.tanggal === '2026-11-22' && u1.jam === '09:15', u1);
cek('putusan mencatat kapan diputus', r.dokumen[0].data.diputusTanggal === '2026-11-23' && r.dokumen[0].data.diputusJam === '07:30');
tulis(r);
cek('tidak bisa diputus dua kali', /Sudah diputus/.test(tpSusunPutus(t1.id, 'setuju', {}, W2).tolak || ''));
r = tpSusunPutus(t2.id, 'setuju', { nominal: '80.000' }, W2);
const u2 = r.dokumen && r.dokumen[1].data; const p2 = r.dokumen && r.dokumen[0].data;
cek('kasbon disetujui dengan betulan: kasbonMutasi ambil Rp80.000 atas nama Orang B, dari laci', u2 && r.dokumen[1].koleksi === 'kasbonMutasi' && u2.tipe === 'ambil' && u2.namaPegawai === 'Orang B' && u2.nominal === 80000 && u2.dari === 'laci' && u2.dariPersetujuan === t2.id, u2);
cek('betulan owner tercatat: nominal baru 80.000, asli 100.000, koreksiOwner', p2 && p2.koreksiOwner === true && p2.nominal === 80000 && p2.nominalAsli === 100000 && p2.jenisAsli === 'kasbon', p2);
cek('kabar betulan menyebut tanggal titipan', /dengan betulan/.test(r.patch.kabar) && /22 Nov 2026 09:15/.test(r.patch.kabar), r.patch.kabar);
tulis(r);
cek('menolak tanpa alasan ditolak', /butuh alasan/.test(tpSusunPutus(t3.id, 'tolak', { alasan: ' ' }, W2).tolak || ''));
r = tpSusunPutus(t3.id, 'setuju', { jenis: 'toko', teks: 'Bensin motor', nominal: '20000', nama: '' }, W2);
cek('betulan jenis: untuk karyawan → belanja toko, tanpa nama di keterangan', r.dokumen && r.dokumen[1].data.untuk === 'toko' && r.dokumen[1].data.keterangan === 'Bensin motor' && r.dokumen[0].data.jenisAsli === 'karyawan', r.dokumen && r.dokumen.map((x) => x.data));
cek('betulan nominal pecahan ditolak', /rupiah bulat/.test(tpSusunPutus(t3.id, 'setuju', { nominal: '20.000,5' }, W2).tolak || ''));
r = tpSusunPutus(t3.id, 'setuju', {}, W2);
cek('untuk karyawan: kategori toko, untuk karyawan, nama ikut keterangan', r.dokumen && r.dokumen[1].data.untuk === 'karyawan' && r.dokumen[1].data.kategori === 'toko' && r.dokumen[1].data.keterangan === 'Makan siang · Orang B', r.dokumen && r.dokumen[1].data);
// penjaga dobel: uang untuk titipan ini sudah ada (mis. dua perangkat owner memutus bersamaan)
__DB.harian.push({ id: 'dobel', dariPersetujuan: t3.id, nominal: 15000 });
cek('uang untuk titipan yang sama tidak ditulis dua kali', /tidak ditulis dua kali/.test(tpSusunPutus(t3.id, 'setuju', {}, W2).tolak || ''));
__DB.harian = __DB.harian.filter((h) => h.id !== 'dobel');
__KUNCI = '2026-11';
cek('bulan titipan sudah dikunci → ditolak dengan kalimat kuncinya', /dikunci/.test(tpSusunPutus(t3.id, 'setuju', {}, W2).tolak || ''));
__KUNCI = '';
r = tpSusunPutus(t3.id, 'tolak', { alasan: 'Sudah dibayar owner' }, W2);
cek('tolak: hanya persetujuan, tanpa uang; alasan tercatat', r.dokumen.length === 1 && r.dokumen[0].data.status === 'ditolak' && r.dokumen[0].data.alasanTolak === 'Sudah dibayar owner', r);
tulis(r);
cek('pesan tidak bisa "disetujui"', /dibaca/.test(tpSusunPutus(p1.id, 'setuju', {}, W2).tolak || ''));
r = tulis(tpSusunPutus(p1.id, 'dibaca', { balasan: 'Oke, besok dibelikan' }, W2));
cek('pesan dibaca + balasan', r.dokumen.length === 1 && r.dokumen[0].data.status === 'dibaca' && r.dokumen[0].data.balasan === 'Oke, besok dibelikan', r);
cek('titipan lama tanpa kolom jenis = belanja toko', tpJenis({ tindakan: 'uangKeluar' }) === 'toko');
__DB.persetujuan.push({ id: 'lama1', tindakan: 'uangKeluar', status: 'menunggu', teks: 'Tali rafia', nominal: 15000, tanggal: '2026-09-19', jam: '10:42', dari: 'Penjaga A' });
r = tpSusunPutus('lama1', 'setuju', {}, W2);
cek('titipan lama tanpa jenis disetujui sebagai belanja toko', r.dokumen && r.dokumen[1].data.untuk === 'toko' && r.dokumen[1].data.nominal === 15000, r);
__DB.persetujuan = __DB.persetujuan.filter((m) => m.id !== 'lama1');
cek('sesudah diputus: tidak ada yang menunggu', tpMenunggu().length === 0 && tpMenungguSampai('2026-11-30').n === 0, tpMenunggu());

// ---------- notifikasi: putusan → tablet; permintaan baru → owner ----------
const ev = kbBanding(sidikTablet0, kbSidik(BEN));
cek('tablet diberi kabar 4 putusan (3 titipan, 1 pesan)', ev.length === 4 && ev.every((e) => e.jenis === 'putus'), ev.map((e) => e.judul));
const tolakEv = ev.find((e) => e.status === 'ditolak');
cek('kabar penolakan menyebut alasannya', tolakEv && /Sudah dibayar owner/.test(tolakEv.isi) && /DITOLAK/.test(tolakEv.judul), tolakEv);
cek('kabar pesan dibaca menyebut balasannya', ev.some((e) => e.status === 'dibaca' && /besok dibelikan/.test(e.isi)));
cek('ringkasan beberapa kabar: satu pita, merah bila ada yang ditolak', kbRingkas(ev).judul === '4 kabar baru' && kbRingkas(ev).awas === true, kbRingkas(ev));
cek('akun lain tidak diberi kabar putusan permintaan orang lain', kbBanding(sidikLain0, kbSidik(LAIN)).length === 0, kbBanding(sidikLain0, kbSidik(LAIN)));
const sidikOwner1 = kbSidik(OWNER); tulis(tpSusunPesan('Timbangan rusak', BEN, W2));
const evO = kbBanding(sidikOwner1, kbSidik(OWNER));
cek('owner diberi kabar permintaan BARU saja; ketuk → Uang', evO.length === 1 && evO[0].judul === 'Pesan dari tablet' && /Timbangan rusak/.test(evO[0].isi) && evO[0].layar === 'uang', evO);
cek('owner: kabar tidak berulang tanpa permintaan baru', kbBanding(kbSidik(OWNER), kbSidik(OWNER)).length === 0);
cek('beda akun = belum ada pembanding (tidak berbunyi)', kbBanding(kbSidik(BEN), kbSidik(OWNER)).length === 0);

// ---------- cetak ----------
const bCetak = tpMilikSaya(BEN, '2026-11-23', 7).find((b) => b.jenis === 'kasbon');
const slip = tpTeksCetak(bCetak, { nama: 'Toko Uji' }, { tanggal: '2026-11-23', jam: '08:00', oleh: 'Penjaga A' });
cek('slip titipan: judul, NOMINAL, angka diketik asli bila dibetulkan, status, paraf', /^TITIPAN UANG KELUAR/.test(slip) && /NOMINAL  Rp80\.000/.test(slip) && /Diketik  Rp100\.000/.test(slip) && /Status  disetujui/.test(slip) && /Paraf yang jaga/.test(slip), slip);
const rekap = tpTeksRekap(tpMilikSaya(BEN, '2026-11-23', 7), '2026-11-22', { nama: 'Toko Uji' }, {});
cek('rekap hari: disetujui Rp105.000 (25.000 + 80.000), ditolak Rp15.000, pesan 1', /Disetujui  Rp105\.000/.test(rekap) && /Ditolak  Rp15\.000/.test(rekap) && /Pesan: 1/.test(rekap), rekap);

// ---------- isi push server (functions/pesan.js) ----------
const P = __modul.exports;
const n1 = P.pesanNotif({ tindakan: 'uangKeluar', status: 'menunggu', jenis: 'kasbon', namaPegawai: 'Orang B', nominal: 100000, dari: 'Penjaga A' }, 'x1');
cek('push titipan: judul & isi pendek, layar uang, tag per permintaan', n1 && n1.judul === 'Titipan uang keluar · Penjaga A' && n1.isi === 'Kasbon karyawan · Orang B · Rp100.000' && n1.layar === 'uang' && n1.tag === 'persetujuan-x1', n1);
cek('push: semua kolom data berupa teks (syarat pesan data FCM)', n1 && Object.keys(n1).every((k) => typeof n1[k] === 'string'));
cek('push tidak dikirim untuk permintaan yang sudah diputus', P.pesanNotif({ tindakan: 'pesan', status: 'dibaca', teks: 'x' }, 'x') === null && P.pesanNotif(null, 'x') === null);
const n2 = P.pesanNotif({ tindakan: 'pesan', teks: 'y'.repeat(400), dari: 'A' }, 'x2');
cek('push pesan panjang dipotong ' + P.BATAS_ISI + ' huruf', n2.isi.length === P.BATAS_ISI && /…$/.test(n2.isi), n2.isi.length);
cek('push nego → layar menu, rupiah ikut', P.pesanNotif({ tindakan: 'nego', teks: 'Beras A 5 kg', nominal: 70000, dari: 'B' }, 'x3').layar === 'menu' && /Rp70\.000/.test(P.pesanNotif({ tindakan: 'nego', teks: 'Beras A 5 kg', nominal: 70000, dari: 'B' }, 'x3').isi));
cek('token mati dikenali; galat lain tidak', P.tokenMati('messaging/registration-token-not-registered') && !P.tokenMati('messaging/internal-error'));
cek('lokasi fungsi: nam5 → us-central1, eur3 → europe-west1, asia-southeast2 tetap', P.lokasiFungsi('nam5') === 'us-central1' && P.lokasiFungsi('eur3') === 'europe-west1' && P.lokasiFungsi('asia-southeast2') === 'asia-southeast2' && P.lokasiFungsi('') === '');

// ---------- service worker notifikasi ----------
const m1 = __sw.bacaPesan(JSON.stringify({ data: { judul: 'J', isi: 'I', tag: 'T', layar: 'uang' }, from: '1', fcmMessageId: 'f' }));
cek('SW membaca pesan DATA FCM', m1.judul === 'J' && m1.isi === 'I' && m1.tag === 'T' && m1.layar === 'uang', m1);
const m2 = __sw.bacaPesan(JSON.stringify({ notification: { title: 'A', body: 'B' } })); const m3 = __sw.bacaPesan('bukan json');
cek('SW: pesan notifikasi biasa & teks polos tetap tampil berjudul', m2.judul === 'A' && m2.isi === 'B' && m3.judul === 'Toko Beras M.IQBAL' && m3.isi === 'bukan json', [m2, m3]);
let tampil = 0; __sw.daftar.push.forEach((f) => f({ data: { text: () => '{"data":{"judul":"x"}}' }, waitUntil: (p) => { tampil += 1; } }));
cek('SW: tiap push menampilkan notifikasi (Safari mencabut izin situs yang diam)', tampil === 1 && __sw.tampil.length === 1 && __sw.tampil[0][0] === 'x', __sw.tampil);

// ---------- v15 (owner 22 Nov 2026, barang masuk tablet): upah bongkar, bayar bon pemasok lewat supir, kabar barang masuk ----------
__DB.batchMasuk = [{ id: 'bm1', tanggal: '2026-11-22', pemasok: 'Pemasok A', caraBayar: 'utang', biayaBongkar: 0, merkList: [], dariTablet: true }];
__DB.bon = [{ id: 'bm1', pemasok: 'Pemasok A', tanggal: '2026-11-22', sisa: 1200000, nilai: 1200000 }, { id: 'bl0', pemasok: 'Pemasok A', tanggal: '2026-11-01', sisa: 300000, nilai: 300000 }];
cek('v15: upah bongkar tidak bisa dipilih dari kartu (tanpa kedatangan)', /Barang masuk/.test(tpSusunMinta({ jenis: 'bongkar', nominal: '50000', teks: 'kuli' }, BEN, W).tolak || ''));
cek('v15: bayar bon tanpa pemasok ditolak', /pemasoknya/.test(tpSusunMinta({ jenis: 'bayarBon', nominal: '50000' }, BEN, W).tolak || ''));
const rbg = tulis(tpSusunMinta({ jenis: 'bongkar', nominal: '60000', teks: 'Upah bongkar · Pemasok A', pemasok: 'Pemasok A', batchId: 'bm1' }, BEN, W)); const tbg = rbg.dokumen[0].data;
cek('v15: titipan upah bongkar = jenis bongkar + batchId + pemasok', tbg.jenis === 'bongkar' && tbg.batchId === 'bm1' && tbg.pemasok === 'Pemasok A', tbg);
const rsp = tulis(tpSusunMinta({ jenis: 'bayarBon', nominal: '500.000', pemasok: 'Pemasok A', batchId: 'bm1' }, BEN, W)); const tsp = rsp.dokumen[0].data;
cek('v15: titipan bayar bon = keterangan bawaan "Bayar lewat supir", pemasok, batchId', tsp.jenis === 'bayarBon' && tsp.teks === 'Bayar lewat supir' && tsp.pemasok === 'Pemasok A' && tsp.batchId === 'bm1', tsp);
cek('v15: pilihan bon = bon pemasok itu yang bersisa, tertua dulu; bawaan = bon kedatangan titipan', (function () { const P = tpBonPilihan(tsp.id); return P.bawaan === 'bm1' && P.bon.length === 2 && P.bon[0].id === 'bl0'; })(), tpBonPilihan(tsp.id));
const pbg = tpSusunPutus(tbg.id, 'setuju', {}, W);
cek('v15: setujui upah bongkar = kedatangannya diubah (biayaBongkar 60.000, bongkarTitipan berisi titipan, riwayat), tanpa dokumen uang lain', pbg.dokumen && pbg.dokumen.length === 2 && pbg.dokumen[1].koleksi === 'batchMasuk' && pbg.dokumen[1].data.biayaBongkar === 60000 && pbg.dokumen[1].data.bongkarTitipan[0] === tbg.id && /upah bongkar/.test(JSON.stringify(pbg.dokumen[1].data.riwayat)), pbg);
tulis(pbg);
cek('v15: upah bongkar yang sudah ditulis tidak ditulis dua kali', (function () { const m = __DB.persetujuan.find((x) => x.id === tbg.id); m.status = 'menunggu'; const x = tpSusunPutus(tbg.id, 'setuju', {}, W); m.status = 'disetujui'; return /dua kali/.test(x.tolak || ''); })());
cek('v15: upah bongkar yang kedatangannya sudah dihapus → ditolak, disuruh betulkan jenis', (function () { const x = tpSusunMinta({ jenis: 'bongkar', nominal: '1000', teks: 'u', pemasok: 'Pemasok A', batchId: 'hilang' }, BEN, W); tulis(x); return /sudah tidak ada/.test(tpSusunPutus(x.dokumen[0].data.id, 'setuju', {}, W).tolak || ''); })());
const psp = tpSusunPutus(tsp.id, 'setuju', {}, W);
cek('v15: setujui bayar supir apa adanya = bayar bon kedatangan itu, dari laci, bertanggal titipan, menunjuk titipan; titipan mencatat bonnya', psp.dokumen && psp.dokumen[1].koleksi === 'utangPemasokMutasi' && psp.dokumen[1].data.bonId === 'bm1' && psp.dokumen[1].data.dari === 'laci' && psp.dokumen[1].data.tipe === 'bayar' && psp.dokumen[1].data.nominal === 500000 && psp.dokumen[1].data.tanggal === tsp.tanggal && psp.dokumen[1].data.dariPersetujuan === tsp.id && psp.dokumen[0].data.bonId === 'bm1', psp);
cek('v15: owner memilih bon lama tapi melebihi sisanya → ditolak (satu pembayaran satu bon)', /Melebihi/.test(tpSusunPutus(tsp.id, 'setuju', { bonId: 'bl0' }, W).tolak || ''));
const psp3 = tpSusunPutus(tsp.id, 'setuju', { bonId: 'bl0', nominal: '300000' }, W);
cek('v15: owner memilih bon lama + betulkan nominal = bayar bon lama, tercatat betulan owner (angka asli tersimpan)', psp3.dokumen && psp3.dokumen[1].data.bonId === 'bl0' && psp3.dokumen[1].data.nominal === 300000 && psp3.dokumen[0].data.koreksiOwner === true && psp3.dokumen[0].data.nominalAsli === 500000, psp3);
cek('v15: bon pemasok lain tidak bisa dipilih', /bukan bon/.test(tpSusunPutus(tsp.id, 'setuju', { bonId: 'zz' }, W).tolak || ''));
const kbm = tpDokKabarMasuk({ batchId: 'bm1', pemasok: 'Pemasok A', teks: 'Pemasok A · 2 karung', nominal: 1200000, hargaBeda: [{ merk: 'Angsa', harga: 12500, lalu: 12000 }] }, BEN, W).data; tulis({ dokumen: [{ koleksi: 'persetujuan', data: kbm }] });
cek('v15: kabar barang masuk = bentuk rules v15 (barangMasuk, menunggu, batchId, atas nama penulis, tanpa keputusan)', kbm.tindakan === 'barangMasuk' && kbm.status === 'menunggu' && kbm.batchId === 'bm1' && kbm.mintaUid === BEN.uid && !KUNCI_PUTUS.some((k) => k in kbm), kbm);
cek('v15: kabar tampil di daftar owner seperti pesan (bukan uang) dan tidak ikut titipan laci', tpMenunggu().some((b) => b.id === kbm.id && b.pesan && b.kabar) && tpMenungguSampai('2026-11-22').n === tpMenunggu().filter((b) => !b.pesan).length);
cek('v15: kabar hanya ditandai diperiksa; setuju ditolak', /diperiksa/.test(tpSusunPutus(kbm.id, 'setuju', {}, W).tolak || '') && tpSusunPutus(kbm.id, 'dibaca', {}, W).dokumen[0].data.status === 'dibaca');
const nb = P.pesanNotif({ tindakan: 'uangKeluar', status: 'menunggu', jenis: 'bongkar', teks: 'Upah bongkar · Pemasok A', nominal: 60000, dari: 'Penjaga A' }, 'x9'); const nk = P.pesanNotif(kbm, 'x10');
cek('v15: push upah bongkar berjudul jenisnya (bukan "Belanja toko"); kabar barang masuk → layar uang', /Upah bongkar/.test(nb.isi) && !/Belanja toko/.test(nb.isi) && /Barang masuk/.test(nk.judul) && nk.layar === 'uang', [nb, nk]);

// ---------- dukungan perangkat (notif-hp.js) ----------
const W0 = (o) => Object.assign({ isSecureContext: true, PushManager: function () {}, Notification: function () {}, matchMedia: () => ({ matches: false }) }, o || {});
const iphone = { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)', serviceWorker: {}, standalone: false };
cek('iPhone di tab Safari: belum bisa, disuruh Tambah ke Layar Utama', !nhDukung({ nav: iphone, win: W0() }).ok && /Layar Utama/.test(nhDukung({ nav: iphone, win: W0() }).sebab));
cek('iPhone dari Layar Utama: bisa', nhDukung({ nav: Object.assign({}, iphone, { standalone: true }), win: W0() }).ok);
cek('Mac Chrome: bisa; tanpa PushManager: tidak', nhDukung({ nav: { userAgent: 'Mozilla/5.0 (Macintosh)', serviceWorker: {} }, win: W0() }).ok && !nhDukung({ nav: { userAgent: 'Mac', serviceWorker: {} }, win: (() => { const w = W0(); delete w.PushManager; return w; })() }).ok);
cek('bukan https: tidak', !nhDukung({ nav: { userAgent: 'Mac', serviceWorker: {} }, win: W0({ isSecureContext: false }) }).ok);
cek('kunci VAPID: base64url diawali B ±87 huruf sah; teks lain tidak', nhVapidSah('B' + 'a'.repeat(86)) && !nhVapidSah('kunci-rahasia') && !nhVapidSah('B' + 'a'.repeat(20)) && !nhVapidSah('Aaaa' + 'a'.repeat(84)));

// ---------- ARS-4 (perburuan bug 4 Des 2026): token push HP / Mac owner disegarkan diam-diam saat aplikasi dibuka (nhSegarkan) ----------
// Peramban tiruan: localStorage, izin notifikasi, service worker, SDK Firebase Messaging (disuntik lewat nhPasang). Token & id perangkat CONTOH.
(function () {
  const VAP = 'B' + 'a'.repeat(86); const GUDANG = {};
  const rek = { simpan: [], minta: 0, getToken: 0, daftar: [], token: 'token-contoh-0000-AAAA1111BBBB2222', gagalSimpan: false, urutan: [], tahanKah: {}, tahan: {} };
  // ARS-4 susulan: rek.tahanKah[nama] = n → n panggilan berikutnya DITAHAN sampai uji melepasnya (lepas(nama), urut datang); rek.urutan = urutan panggilan
  const tahanAtau = (nama, isi) => { rek.urutan.push(nama); if (!(rek.tahanKah[nama] > 0)) return Promise.resolve(isi());
    rek.tahanKah[nama] -= 1; return new Promise((r) => { (rek.tahan[nama] = rek.tahan[nama] || []).push(() => r(isi())); }); };
  globalThis.localStorage = { getItem: (k) => (k in GUDANG ? GUDANG[k] : null), setItem: (k, v) => { GUDANG[k] = String(v); }, removeItem: (k) => { delete GUDANG[k]; } };
  globalThis.Notification = { permission: 'granted', requestPermission: () => { rek.minta += 1; return Promise.resolve('granted'); } };
  const REG = { active: {} }; let regAda = true;
  globalThis.navigator = { userAgent: 'Mozilla/5.0 (Macintosh)', serviceWorker: {
    getRegistration: (sc) => Promise.resolve(regAda && sc === NH_SCOPE ? REG : undefined),
    register: (sw, o) => { rek.daftar.push([sw, o && o.scope]); regAda = true; return Promise.resolve(REG); } } };
  const WIN = { isSecureContext: true, PushManager: function () {}, Notification: function () {}, matchMedia: () => ({ matches: false }) }; globalThis.window = WIN;
  nhPasang({ app: () => ({ contoh: true }),
    simpan: (t) => { rek.simpan.push(t); return tahanAtau('simpan', () => (rek.gagalSimpan ? { gagal: true, pesan: 'server belum menjawab' } : { ok: true, id: 'perangkat-contoh' })); },
    hapus: () => tahanAtau('hapus', () => ({ ok: true })),
    sdk: () => Promise.resolve({ isSupported: () => Promise.resolve(true), getMessaging: (a) => ({ a }),
      getToken: (m, o) => { rek.getToken += 1; rek.opsi = o; return tahanAtau('getToken', () => rek.token); }, deleteToken: () => tahanAtau('deleteToken', () => true) }) });
  const jalan = (f) => { let h = null; f().then((r) => { h = r; }, (e) => { h = { galat: String(e) }; }); drainMicrotasks(); return h; };
  const segarkan = (v) => jalan(() => nhSegarkan(v === undefined ? VAP : v));
  const setel = (o) => { if (o) GUDANG[NH_KUNCI] = JSON.stringify(o); else delete GUDANG[NH_KUNCI]; };
  const keadaan = () => JSON.parse(GUDANG[NH_KUNCI] || 'null');
  const lalu = (ms) => new Date(Date.now() - ms).toISOString();
  const nol = () => { rek.simpan = []; rek.getToken = 0; rek.daftar = []; };
  const UJUNG = rek.token.slice(-16); const JAM = 3600000; const PADA = '2026-11-21T02:00:00.000Z';

  setel(null); nol(); const a = segarkan();
  cek('ARS-4: belum pernah menyala di perangkat ini → lewat (tanpa token, tanpa tulisan)', a && a.lewat === true && rek.getToken === 0 && rek.simpan.length === 0 && keadaan() === null, a);
  setel({ id: 'perangkat-contoh', pada: PADA }); nol(); const b = segarkan(); const kb = keadaan();
  cek('ARS-4: izin masih ada + pernah menyala (keadaan lama tanpa jejak token) → token diminta DIAM-DIAM (vapid + service worker notifikasi) dan notifOwner ditulis ulang SEKALI; "menyala sejak" tetap, jejak token & jam segar dicatat',
    b && b.ok && b.ditulis && rek.simpan.length === 1 && rek.simpan[0] === rek.token && rek.opsi.vapidKey === VAP && rek.opsi.serviceWorkerRegistration === REG
    && kb.pada === PADA && kb.ujung === UJUNG && Math.abs(Date.parse(kb.segar) - Date.now()) < 60000 && kb.id === 'perangkat-contoh', [b, kb]);
  nol(); const c = segarkan();
  cek('ARS-4: dibuka lagi, token sama & tulisan terakhir < 24 jam → TIDAK menulis (bukan satu tulisan tiap buka)', c && c.ok && c.sama && rek.simpan.length === 0 && rek.getToken === 1, c);
  setel({ id: 'perangkat-contoh', pada: PADA, ujung: UJUNG, segar: lalu(25 * JAM) }); nol(); const d = segarkan();
  cek('ARS-4: token sama tapi tulisan terakhir ≥ 24 jam → ditulis ulang (dokumen yang dibuang server pulih paling lambat sehari)', d && d.ditulis && rek.simpan.length === 1 && keadaan().pada === PADA, d);
  setel({ id: 'perangkat-contoh', pada: PADA, ujung: 'token-lama-ujung', segar: lalu(JAM) }); nol(); const e = segarkan();
  cek('ARS-4: token BERGANTI (langganan push diperbarui peramban) → langsung ditulis walau baru sejam', e && e.ditulis && rek.simpan.length === 1 && keadaan().ujung === UJUNG, e);
  setel({ id: 'perangkat-contoh', pada: PADA, ujung: UJUNG, segar: lalu(30 * JAM) }); nol(); rek.gagalSimpan = true; const f = segarkan(); rek.gagalSimpan = false;
  cek('ARS-4: tulisan gagal → jam segar TIDAK maju (dicoba lagi saat dibuka berikutnya)', f && f.gagal && rek.simpan.length === 1 && Date.now() - Date.parse(keadaan().segar) > 29 * JAM, [f, keadaan()]);
  ['denied', 'default'].forEach((iz) => {
    setel({ id: 'perangkat-contoh', pada: PADA, ujung: UJUNG, segar: lalu(30 * JAM) }); nol(); Notification.permission = iz; const g = segarkan(); Notification.permission = 'granted';
    cek('ARS-4: izin notifikasi ' + iz + ' (dicabut di setelan) → keadaan di perangkat DIHAPUS, kartu tidak bilang MENYALA lagi; tanpa token & tanpa tulisan', g && g.dicabut && keadaan() === null && rek.getToken === 0 && rek.simpan.length === 0, g);
  });
  setel({ id: 'perangkat-contoh', pada: PADA, ujung: UJUNG, segar: lalu(30 * JAM) }); nol(); regAda = false; const h = segarkan();
  cek('ARS-4: service worker notifikasi belum terdaftar → didaftarkan (sw-notif.js, lingkup notif/) lalu token disegarkan', h && h.ditulis && rek.daftar.length === 1 && rek.daftar[0][0] === NH_SW && rek.daftar[0][1] === NH_SCOPE, [h, rek.daftar]);
  setel({ id: 'perangkat-contoh', pada: PADA, ujung: UJUNG, segar: lalu(30 * JAM) }); nol(); const i = segarkan('');
  delete WIN.PushManager; const j = segarkan(); WIN.PushManager = function () {};
  cek('ARS-4: kunci VAPID belum ada / perangkat tidak mendukung push → lewat tanpa token & tanpa tulisan; keadaan tetap', i && i.lewat && j && j.lewat && rek.getToken === 0 && rek.simpan.length === 0 && keadaan() && keadaan().pada === PADA, [i, j]);
  setel(null); nol(); const n = jalan(() => nhNyalakan(VAP)); const kn = keadaan(); const mintaNyala = rek.minta; nol(); const n2 = segarkan();
  cek('ARS-4: Nyalakan mencatat jejak token & jam segar → buka berikutnya tidak menulis ulang', n && n.ok && kn && kn.ujung === UJUNG && !!kn.segar && kn.pada === kn.segar && n2 && n2.sama && rek.simpan.length === 0 && mintaNyala === 1, [n, kn, n2]);
  cek('ARS-4: penyegaran TIDAK PERNAH meminta izin (hanya ketukan Nyalakan yang boleh)', rek.minta === 1, rek.minta);

  // ARS-4 susulan (tinjauan 9 Des 2026): owner mengetuk Matikan / Nyalakan di TENGAH penyegaran diam-diam (detik-detik pertama sesudah aplikasi dibuka).
  // Ketukan owner menang: penyegaran tidak menulis notifOwner maupun keadaan di perangkat sesudahnya — kartu tidak kembali MENYALA, push tidak jalan lagi.
  const mulai = (f) => { const o = { h: null }; f().then((r) => { o.h = r; }, (e) => { o.h = { galat: String(e) }; }); drainMicrotasks(); return o; };
  const lepas = (nama) => { const f = (rek.tahan[nama] || []).shift(); if (f) f(); drainMicrotasks(); };
  const NYALA = () => ({ id: 'perangkat-contoh', pada: PADA, ujung: 'token-lama-ujung', segar: lalu(JAM) });   // token berganti → penyegaran AKAN menulis
  const awal = () => { setel(NYALA()); nol(); rek.urutan = []; rek.tahanKah = {}; rek.tahan = {}; };
  awal(); rek.tahanKah.getToken = 1; const s1 = mulai(() => nhSegarkan(VAP)); const m1 = jalan(() => nhMatikan()); lepas('getToken');
  cek('ARS-4 susulan: token sedang diminta, owner mengetuk Matikan sampai selesai (token, dokumen & keadaan dihapus), lalu token datang → penyegaran TIDAK menulis ulang notifOwner & keadaan tetap kosong (kartu "belum menyala" jujur)',
    m1 && m1.ok && s1.h && s1.h.didahului && !s1.h.ditulis && rek.simpan.length === 0 && keadaan() === null && JSON.stringify(rek.urutan) === '["getToken","deleteToken","hapus"]', [m1, s1.h, rek.urutan, keadaan()]);
  awal(); rek.tahanKah.getToken = 1; rek.tahanKah.hapus = 1; const s2 = mulai(() => nhSegarkan(VAP)); const m2 = mulai(() => nhMatikan()); lepas('getToken');
  const tengah2 = { s: s2.h, simpan: rek.simpan.length, adaKeadaan: !!keadaan() }; lepas('hapus');
  cek('ARS-4 susulan: Matikan MASIH berjalan (hapus dokumen belum dijawab, keadaan di perangkat belum dihapus) saat token datang → penyegaran tetap tidak menulis notifOwner (hapusnya tidak didahului tulisan baru)',
    tengah2.adaKeadaan && tengah2.s && tengah2.s.didahului && tengah2.simpan === 0 && m2.h && m2.h.ok && keadaan() === null && rek.simpan.length === 0, [tengah2, m2.h, rek.urutan]);
  awal(); rek.tahanKah.simpan = 1; const s3 = mulai(() => nhSegarkan(VAP)); const m3 = jalan(() => nhMatikan()); lepas('simpan');
  cek('ARS-4 susulan: tulisan notifOwner SUDAH terkirim saat owner mengetuk Matikan → hapusnya menyusul sesudahnya (kata akhir server: dihapus) dan keadaan di perangkat TIDAK dipulihkan sesudah Matikan',
    m3 && m3.ok && s3.h && s3.h.didahului && keadaan() === null && JSON.stringify(rek.urutan) === '["getToken","simpan","deleteToken","hapus"]', [m3, s3.h, rek.urutan, keadaan()]);
  awal(); rek.tahanKah.hapus = 1; const m4 = mulai(() => nhMatikan()); const s4 = jalan(() => nhSegarkan(VAP)); const g4 = rek.getToken; lepas('hapus');
  cek('ARS-4 susulan: Matikan sedang berjalan saat penyegaran mulai → penyegaran lewat (tanpa token, tanpa tulisan)', s4 && s4.lewat && g4 === 0 && rek.simpan.length === 0 && m4.h && m4.h.ok && keadaan() === null, [s4, g4, m4.h]);
  awal(); rek.tahanKah.getToken = 1; const s5 = mulai(() => nhSegarkan(VAP)); setel(null); lepas('getToken');
  cek('ARS-4 susulan: dimatikan dari tab lain (keadaan di perangkat sudah kosong) sebelum token datang → penyegaran tidak menulis', s5.h && s5.h.didahului && rek.simpan.length === 0 && keadaan() === null, [s5.h, keadaan()]);
  awal(); const minta0 = rek.minta; rek.tahanKah.getToken = 2; const s6 = mulai(() => nhSegarkan(VAP)); const n6 = mulai(() => nhNyalakan(VAP)); lepas('getToken'); const tengah6 = { s: s6.h, simpan: rek.simpan.length }; lepas('getToken'); const k6 = keadaan();
  cek('ARS-4 susulan: owner mengetuk Nyalakan selagi penyegaran menunggu token → penyegaran tidak ikut menulis; satu tulisan dari Nyalakan, "menyala sejak" dari ketukan itu',
    tengah6.s && tengah6.s.didahului && tengah6.simpan === 0 && n6.h && n6.h.ok && rek.simpan.length === 1 && k6 && k6.pada !== PADA && k6.pada === k6.segar && rek.minta === minta0 + 1, [tengah6, n6.h, k6]);
  awal(); const s7 = jalan(() => nhSegarkan(VAP));
  cek('ARS-4 susulan: sesudah Matikan / Nyalakan selesai, penyegaran berikutnya berjalan biasa lagi (token berganti → ditulis)', s7 && s7.ditulis && rek.simpan.length === 1 && keadaan().pada === PADA, s7);
})();

print(JSON.stringify(hasil));
"""


def baca_semua():
    return {b: open(os.path.join(AKAR, b), encoding='utf-8').read() for b in BERKAS}


def rakit(t):
    js = bundel_baru.PRELUDE + TIRUAN
    js += bundel_baru.polos(t[FMT]) + '\n' + bundel_baru.polos(t[TPL]) + '\n' + bundel_baru.polos(t[KBL]) + '\n'
    # notif-hp.js: utuh — SDK Firebase Messaging dimuat lewat _alat.sdk() yang disuntik uji (nhPasang); bawaan import(NH_SDK) tidak dipanggil di jsc
    js += bundel_baru.polos(t[NHP]) + '\n'
    # functions/pesan.js (CommonJS) dalam lingkupnya sendiri
    js += 'var __modul = { exports: {} }; (function (module) {\n' + t[PSN] + '\n})(__modul);\n'
    # service worker dalam lingkupnya sendiri dengan self tiruan
    js += ("var __sw = { daftar: { install: [], activate: [], push: [], notificationclick: [] }, tampil: [] };\n(function () {\n"
           "var self = { addEventListener: function (n, f) { (__sw.daftar[n] = __sw.daftar[n] || []).push(f); }, skipWaiting: function () {}, clients: { claim: function () {} },\n"
           "  registration: { scope: 'https://contoh/baru/notif/', showNotification: function (j, o) { __sw.tampil.push([j, o]); return 1; } } };\n"
           + t[SWN] + "\n__sw.bacaPesan = bacaPesan;\n})();\n")
    return js


def jalankan(t):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(rakit(t) + '\n' + PEMERIKSA); p = f.name
    try:
        r = subprocess.run([JSC, p], capture_output=True, text=True)
    finally:
        os.unlink(p)
    if r.returncode != 0 or not r.stdout.strip():
        return None, (r.stderr or r.stdout).strip()
    return json.loads(r.stdout.strip().splitlines()[-1]), ''


def periksa_statis(t):
    h = []
    def ok(nama, benar, ket=''): h.append({'nama': 'statis: ' + nama, 'ok': bool(benar), 'ket': ket})
    # paket C (SCM-1, 2 Des 2026): + ambilProduksi & kunciKemasan (pasangan beli-jadi) dan dari mesin beku HANYA hitungHppMerkDalamBatch (rumus porsi bongkar) — tetap tanpa penulis
    ok('titipan-logika hanya membaca data (impor data/toko + kunci nama & kemasan + format + hitungan bayar bon + porsi bongkar mesin), tanpa penulis', re.findall(r"^import\s[^;]*;", t[TPL], flags=re.M) == [
        "import { cacheMentah, ambilPengeluaranHarian, ambilKasbonMutasi, ambilSemuaBatch, ambilUtangPemasokMutasi, ambilProduksi, tolakKunci, tolakKunciTanggal } from '../data/toko.js';",
        "import { kunciPelanggan, kunciKemasan } from '../mesin/pembantu.js';", "import { RP, tanggalPendek } from '../inti/format.js';", "import { hitungBayar } from './bon-pemasok-logika.js';",
        "import { hitungHppMerkDalamBatch } from '../mesin/beku.js';"] and not re.search(r'tulisDokumen|firebase', t[TPL]))
    ok('panel tablet tidak menulis dokumen uang sendiri (hanya lewat tpSusunMinta / tpSusunPesan, atau tpSusunLangsung dalam batas owner — uji_batas_penjaga.py)', not re.search(r"koleksi: '(pengeluaranHarian|kasbonMutasi)'", t[TPP]) and 'const L = TP.tpSusunLangsung(d, ak(), w, ssBatasStaf());' in t[TPP] and 'L.lewat ? TP.tpSusunMinta(d, ak(), w) : L' in t[TPP] and 'TP.tpSusunPesan(d.pesan, ak(), waktu())' in t[TPP])
    ok('kisi uangKeluar "tidak boleh" → tombol mati di tablet', "const hak = hakAkun(a, 'uangKeluar');" in t[TPP] and "hak === 'tidak'" in t[TPP])
    ok('Uang memutus lewat titipan-logika (satu pintu)', "return tpSusunPutus(id, setuju ? 'setuju' : 'tolak', setuju ? (isi || {}) : { alasan }, w);" in t[UG])
    ok('papan Persetujuan memutus titipan & pesan lewat pintu yang SAMA', "if (m.tindakan === TP_TINDAKAN) return tpSusunPutus(id, setuju ? 'setuju' : 'tolak', setuju ? {} : { alasan }, w);" in t[SL] and "if (m.tindakan === TP_PESAN || m.tindakan === TP_KABAR) return tpSusunPutus(id, 'dibaca', { balasan: alasan }, w);" in t[SL])
    # paket C (SL-1, 2 Des 2026): putusan disusun berurutan (susunBerantai: tiap langkah melihat langkah sebelumnya, SEMUA dokumen tiap langkah ikut) dan dokumen
    # ber-id sama digabung ke versi terakhir (satukanDokumen) — perilakunya diuji di uji_masuk_tablet.py (bongkar + ongkos kirim, bayar bon ganda)
    ok('setujui sekaligus mengirim SEMUA dokumen tiap putusan, berurutan (susunBerantai) dan tanpa dokumen kembar (satukanDokumen)', "const B = susunBerantai(urut, (m) => susunPutusPersetujuan(m.id, true, '', w));" in t[SL] and 'const dokumen = B.dokumen;' in t[SL]
       and 'dokumen.push(r.dokumen[0])' not in t[SL] and 'const r = denganCacheSementara(sejauh, () => fn(x)); hasil.push(r); if (r && Array.isArray(r.dokumen)) r.dokumen.forEach((d) => sejauh.push(d));' in t[TKO]
       and 'return { dokumen: satukanDokumen(sejauh), hasil };' in t[TKO] and 'if (k in ke) out[ke[k]] = d; else { ke[k] = out.length; out.push(d); }' in t[TKO])
    ok('pesan & kabar barang masuk tidak ikut setujui sekaligus', "if (m.tindakan === TP_PESAN || m.tindakan === TP_KABAR) Object.assign(b, { n: 0, sekaligus: false });" in t[SL])
    ok('penjaga kiriman akses.js: bentuk titipan & pesan = rules v13 + v15 (jenis = JENIS_TITIPAN, bongkar wajib batchId, bayarBon wajib pemasok)', "JENIS_TITIPAN.indexOf(d.jenis) < 0" in t[AK] and 'd.teks.length > 500' in t[AK]
       and "(d.jenis === 'bongkar' && !(typeof d.batchId === 'string' && d.batchId.length > 0))" in t[AK] and "export const JENIS_TITIPAN = ['toko', 'karyawan', 'kasbon', 'bongkar', 'bayarBon'];" in t[AK])
    ok('tutup hari menyebut titipan menunggu (rekap & layar)', 'kalimatCod: ajKalimatCod(ajCodBelumSetor(iso)), titipan: tpMenungguSampai(iso),' in t[TH] and "'Titipan uang keluar tablet BELUM diputus · '" in t[TH] and t[UJ].count('data-k="k5-titipan"') == 3)
    ok('kartu tablet paling atas di Menu akun tablet', "${kartuTitipan(s, { akun: akunM, orang, kiniIso: hariIniIso(kini()) })}\n      ${hlTampil(akunM) ? kartuTutupTablet(s, { akun: akunM, kini: kini() }) : ''}\n      <div class=\"kartu\" data-k=\"staf-akun\"" in t[MN])   # owner 22 Nov 2026 (paket ④): kartu Tutup hari tepat di bawahnya
    ok('Uang owner: Setujui / Betulkan / Tolak + pesan dibaca', all(x in t[UJ] for x in ('data-aksi="ukTtBetul"', 'data-aksi="ukTtSetujuBetul"', 'data-aksi="ukPesanBaca"', '${gambarTitipan(s, TT)}')))
    ok('notifikasi dalam aplikasi dipasang di app.js (pembanding, pita, lampu)', 'const baru = kbSidik(a); const ev = kbBanding(_kb, baru); _kb = baru;' in t[APP] and "if (asliAda()) lampuKejadian('owner');" in t[APP] and 'id="kabarBaru"' in t[IDX])
    ok('pita notifikasi benar-benar hilang saat hidden (display flex tidak mengalahkan [hidden])', '.kabar-baru[hidden] { display: none; }' in t[KER])
    ok('pembanding pertama hanya sesudah data lengkap', "if (!a || !a.uid || !dataLengkap()) { _kb = null; return; }" in t[APP])
    # push
    m = re.search(r'\n    match /notifOwner/\{id\} \{\n(.*?)\n    \}', t[RULES], re.S)
    ok('rules: token notifikasi owner saja', bool(m) and re.sub(r'\s+', ' ', m.group(1)).strip() == 'allow read, write: if owner();', m.group(1) if m else '')
    ok('token ditulis owner saja (firebase.js) di notifOwner/{id perangkat}', "export const KOLEKSI_NOTIF = 'notifOwner';" in t[FB] and "const ownerSaja = () => (!status.akun || status.akun.jenis !== 'owner'" in t[FB])
    ny = t[NHP][t[NHP].find('export async function nhNyalakan'):t[NHP].find('export async function nhMatikan')]
    a1 = ny.find('await Notification.requestPermission()')
    ok('izin notifikasi diminta LANGSUNG dari ketukan (await pertama)', a1 >= 0 and a1 == ny.find('await'), ny[:200])
    ok('ARS-4: app.js menyegarkan token push HP / Mac owner sekali per sesi (akun asli owner, bukan aplikasi tablet) dengan kunci VAPID toko; galat ditelan',
       "import { nhPasang, nhSegarkan } from './data/notif-hp.js';" in t[APP]
       and "  const ao = akunAsli(); const uidO = ao && ao.jenis === 'owner' ? String(ao.uid || '') : '';" in t[APP]
       and "  if (!asliAda() && uidO && _nhSegar !== uidO) { _nhSegar = uidO; nhSegarkan(vapidNotif()).catch(() => {}); }" in t[APP]
       and "const vapidNotif = () => { const d = cacheMentah('aturan').find((x) => String(x.id) === 'notif'); return d && d.vapid ? String(d.vapid) : ''; };" in t[APP]
       and t[APP].find('function periksaKabarBaru() {') < t[APP].find('nhSegarkan(vapidNotif())') < t[APP].find('const baru = kbSidik(a); const ev = kbBanding(_kb, baru);'))
    sg = t[NHP][t[NHP].find('export async function nhSegarkan'):]
    ok('ARS-4: nhSegarkan tidak pernah meminta izin', 'requestPermission' not in sg and 'nhIzin()' in sg, sg[:200])
    ok('menu: nhNyalakan dipanggil sebelum menyetel keadaan (masih di dalam ketukan)', 'nhNyala: async () => { if (st().nhSibuk) return; const p = nhNyalakan(vapidToko()); set(' in t[MN])
    cs = re.search(r"connect-src ([^;]*);", t[IDX]).group(1).split()
    ok('CSP /baru/: host pendaftaran token FCM dibuka', 'https://fcmregistrations.googleapis.com' in cs and 'https://firebaseinstallations.googleapis.com' in cs)
    fj = json.loads(t[FJ]); fn = fj.get('functions')
    ok('firebase.json: fungsi dari functions/, rules tetap firestore.rules', fj.get('firestore', {}).get('rules') == 'firestore.rules' and isinstance(fn, list) and fn and fn[0].get('source') == 'functions')
    ok('fungsi server: pemicu persetujuan baru, region dari LOKASI, pesan DATA, token mati dibuang', "onDocumentCreated('persetujuan/{id}'" in t[FIX] and "region: process.env.LOKASI || 'asia-southeast2'" in t[FIX] and 'data: { judul: p.judul, isi: p.isi, tag: p.tag, layar: p.layar },' in t[FIX] and 'mati.map((ref) => ref.delete())' in t[FIX])
    # paket Banding pemasok (owner 26 Nov 2026): SATU-SATUNYA tulisan yang boleh = hasil tarik harga acuan ke aturanToko/acuanTarik (usulan, bukan uang / stok)
    # owner 16 Des 2026: tarik gagal tidak menimpa hasil ok — tetap SATU dokumen (aturanToko/acuanTarik), dua cara tulis (ganti penuh / gabung serverGagal)
    TARIK = "if (P.gabung) await ref.set(P.gabung, { merge: true }); else await ref.set(P.ganti);"
    assert "const ref = getFirestore().collection('aturanToko').doc('acuanTarik');" in t[FIX], 'tarik acuan tidak lagi menulis aturanToko/acuanTarik saja'
    STATUS = "await db.collection('notifStatus').doc(W.iso).set("   # owner 28 Nov 2026 (rules v27): periksaToko mencatat kabar yang sudah dikirim hari itu
    ok('fungsi server tidak menulis data toko (hanya membuang token mati — kabarOwner, kabarTablet & kabarDariOwner, owner 23 Nov 2026; + satu dokumen hasil tarik harga acuan, owner 26 Nov 2026; + status kabar harian notifStatus, owner 28 Nov 2026)',
       t[FIX].count(TARIK) == 1 and t[FIX].count(STATUS) == 1 and not re.search(r"\.(set|update|add)\(", t[FIX].replace(TARIK, '').replace(STATUS, '')) and t[FIX].count('.delete()') == 5 and t[FIX].count('ref.delete()') == 5)   # + kabarPatuh (owner 26 Nov 2026: push pagi kalender kepatuhan) — juga hanya membuang token mati
    ok('skrip pasang: lokasi dari database Firestore → .env, deploy fungsi saja', 'gcloud firestore databases describe' in t[PAS] and "printf 'LOKASI=%s\\n'" in t[PAS] and 'deploy --only functions' in t[PAS])
    ok('service worker notifikasi tidak menyimpan salinan halaman & tidak membaca data toko', not re.search(r"caches\.|fetch\(|firestore", t[SWN]))
    return h


def periksa(t, diam=False):
    h, galat = jalankan(t)
    if h is None:
        if not diam: print('GAGAL: jsc tidak jalan —', galat[:800])
        return False
    h = h + periksa_statis(t)
    gagal = [x for x in h if not x['ok']]
    if not diam:
        for x in h: print(('  ok  ' if x['ok'] else 'GAGAL ') + x['nama'] + ('' if x['ok'] or not x['ket'] else ' · ' + str(x['ket'])[:700]))
        print(('LULUS ' if not gagal else 'GAGAL ') + str(len(h) - len(gagal)) + '/' + str(len(h)))
    return not gagal


MUTASI = [
    ('uang ditanggali hari disetujui', TPL, "const tgl = m.tungguIzin === true ? w.tanggal : String(m.tanggal || w.tanggal);", "const tgl = String(w.tanggal);"),
    ('kasbon ditulis sebagai biaya toko', TPL, "  if (x.jenis === 'kasbon') return { koleksi: 'kasbonMutasi',", "  if (false) return { koleksi: 'kasbonMutasi',"),   # v15: cabang kasbon sesudah bongkar & bayarBon
    ('menyetujui tanpa menulis uangnya', TPL, "  return { dokumen: [{ koleksi: 'persetujuan', data: baru }, uang].concat(tambahan),", "  return { dokumen: [{ koleksi: 'persetujuan', data: baru }].concat(tambahan),"),
    ('penjaga dobel dicabut', TPL, "  if (sudahDitulis(m.id)) return", "  if (false) return"),
    ('bulan terkunci tidak diperiksa', TPL, "const kunci = tolakKunciTanggal(tgl, ''); if (kunci)", "const kunci = ''; if (kunci)"),
    ('betulan owner tidak mencatat angka asli', TPL, "  if (ubah) Object.assign(baru, { koreksiOwner: true, nominalAsli:", "  if (ubah) Object.assign(baru, { koreksiOwnerX: true, nominalAsliX:"),
    ('tolak tanpa alasan diterima', TPL, "const alasan = tpPotong(o.alasan, TP_BATAS.alasan); if (!alasan) return", "const alasan = tpPotong(o.alasan, TP_BATAS.alasan) || '-'; if (!alasan) return"),
    ('titipan dikirim dua kali', TPL, "  if (ada) return { tolak: 'Titipan yang sama", "  if (false) return { tolak: 'Titipan yang sama"),
    ('nominal pecahan diterima', TPL, "  if (!/^\\d+$/.test(t)) return NaN;", "  if (!/^[\\d,]+$/.test(t)) return NaN; return Number(t.replace(',', '.'));"),
    ('titipan lama tanpa jenis ditolak', TPL, "export const tpJenis = (m) => (m && m.jenis ? String(m.jenis) : 'toko');", "export const tpJenis = (m) => (m && m.jenis ? String(m.jenis) : '');"),
    ('pesan bisa disetujui seperti uang', TPL, "    if (keputusan !== 'dibaca') return { tolak: kabar ?", "    if (false) return { tolak: kabar ?"),   # v15: pesan & kabar barang masuk satu cabang
    ('pesan tanpa batas panjang', TPL, "  if (t.length > TP_BATAS.pesan) return", "  if (false) return"),
    ('daftar tablet memuat milik akun lain', TPL, "const milik = (m, akun) => !!akun && String(m.mintaUid || '') === String(akun.uid || '');", "const milik = (m, akun) => !!akun;"),
    ('tutup hari menghitung titipan yang sudah diputus', TPL, "  const x = cacheMentah('persetujuan').filter((m) => m.tindakan === TP_TINDAKAN && (m.status || 'menunggu') === 'menunggu' && (!iso", "  const x = cacheMentah('persetujuan').filter((m) => m.tindakan === TP_TINDAKAN && (!iso"),
    ('notifikasi berbunyi saat aplikasi baru dibuka', KBL, "  if (!lama || !baru || lama.owner !== baru.owner || lama.uid !== baru.uid) return [];", "  if (!baru) return []; lama = lama || { owner: baru.owner, uid: baru.uid, menunggu: {}, milik: {} };"),
    ('tablet diberi kabar milik akun lain', KBL, "    if (uid && uidPeminta(m) === uid) out.milik[id]", "    if (uid) out.milik[id]"),
    ('owner diberi kabar permintaan lama berulang', KBL, "filter((id) => !lama.menunggu[id])", "filter((id) => true)"),
    ('push untuk permintaan yang sudah diputus', PSN, "  if ((d.status || 'menunggu') !== 'menunggu') return null;", ""),
    ('push isi tanpa batas', PSN, "const pendek = (s) => (s.length > BATAS_ISI ? s.slice(0, BATAS_ISI - 1) + '…' : s);", "const pendek = (s) => s;"),
    ('lokasi multi-region tidak dipetakan', PSN, "  if (l === 'nam5' || l === 'us') return 'us-central1';", ""),
    ('SW diam saat push (tanpa notifikasi)', SWN, "  e.waitUntil(self.registration.showNotification(m.judul,", "  e.waitUntil(String(m.judul,"),
    ('SW tidak membaca pesan data FCM', SWN, "p.data && typeof p.data === 'object') ? p.data :", "false) ? p.data :"),
    ('iPhone di tab Safari dianggap bisa', NHP, "  if (ios && !mandiri) return", "  if (false) return"),
    ('izin diminta sesudah menunggu hal lain', NHP, "  let izin; try { izin = await Notification.requestPermission(); }", "  await Promise.resolve(); let izin; try { izin = await Notification.requestPermission(); }"),
    ('ARS-4: nhSegarkan tidak berbuat apa-apa', NHP, "  const lama = nhTersimpan(); if (!lama || _nhMati) return { lewat: true };\n  const ketuk0", "  return { lewat: true }; const lama = nhTersimpan(); if (!lama || _nhMati) return { lewat: true };\n  const ketuk0"),
    ('ARS-4: app.js tidak menyegarkan token owner (cara lama)', APP, "  if (!asliAda() && uidO && _nhSegar !== uidO) { _nhSegar = uidO; nhSegarkan(vapidNotif()).catch(() => {}); }\n", ''),
    ('ARS-4: app.js menyegarkan juga di aplikasi tablet', APP, "  if (!asliAda() && uidO && _nhSegar !== uidO) {", "  if (uidO && _nhSegar !== uidO) {"),
    ('ARS-4: app.js menyegarkan untuk akun bukan-owner juga', APP, "const uidO = ao && ao.jenis === 'owner' ? String(ao.uid || '') : '';", "const uidO = ao ? String(ao.uid || '') : '';"),
    ('ARS-4: izin dicabut tapi keadaan di perangkat tetap (kartu bohong MENYALA)', NHP, "{ try { localStorage.removeItem(NH_KUNCI); } catch (e) { /* keadaan lokal saja */ } return { dicabut: true }; }", "{ return { dicabut: true }; }"),
    ('ARS-4: penyegaran meminta izin', NHP, "  if (nhIzin() !== 'granted') {", "  if ((await Notification.requestPermission()) !== 'granted') {"),
    ('ARS-4: ditulis ulang tiap buka (tanpa jeda 24 jam)', NHP, "    if (lama.ujung === ujung && isFinite(segar) && segar <= kini && kini - segar < NH_SEGAR_MS) return { ok: true, sama: true };\n", ''),
    ('ARS-4: token sama tidak pernah ditulis ulang (dokumen yang dibuang server tidak pulih)', NHP, "kini - segar < NH_SEGAR_MS", "true"),
    ('ARS-4: "menyala sejak" ditimpa jam penyegaran', NHP, "Object.assign({}, lama, { id: r.id || lama.id, ujung, segar: new Date().toISOString() })", "Object.assign({}, lama, { id: r.id || lama.id, ujung, segar: new Date().toISOString(), pada: new Date().toISOString() })"),
    ('ARS-4: jam segar maju walau tulisan gagal', NHP, "    const r = await _alat.simpan(token); if (!r || r.gagal) return r || { gagal: true, pesan: 'Token tidak tersimpan' };\n    if (!masihSah()) return { lewat: true, didahului: true };\n    try { localStorage.setItem(NH_KUNCI, JSON.stringify(Object.assign({}, lama,", "    const r = await _alat.simpan(token);\n    if (!masihSah()) return { lewat: true, didahului: true };\n    try { localStorage.setItem(NH_KUNCI, JSON.stringify(Object.assign({}, lama,"),
    ('ARS-4 susulan: notifOwner ditulis ulang walau Matikan diketuk di tengah penyegaran', NHP, "    if (!masihSah()) return { lewat: true, didahului: true };\n    const r = await _alat.simpan(token);", "    const r = await _alat.simpan(token);"),
    ('ARS-4 susulan: keadaan di perangkat dipulihkan sesudah Matikan (kartu kembali MENYALA)', NHP, "    if (!masihSah()) return { lewat: true, didahului: true };\n    try { localStorage.setItem(NH_KUNCI,", "    try { localStorage.setItem(NH_KUNCI,"),
    ('ARS-4 susulan: ketukan Matikan tidak dihitung', NHP, "  _nhKetuk += 1; _nhMati += 1;", "  _nhMati += 1;"),
    ('ARS-4 susulan: ketukan Nyalakan tidak dihitung', NHP, "  _nhKetuk += 1;\n  const d = nhDukung();", "  const d = nhDukung();"),
    ('ARS-4 susulan: penyegaran jalan walau Matikan sedang berjalan', NHP, "if (!lama || _nhMati) return { lewat: true };", "if (!lama) return { lewat: true };"),
    ('ARS-4 susulan: Matikan tak pernah dihitung selesai (penyegaran berikutnya tidak pernah jalan)', NHP, " finally { _nhMati -= 1; }", ""),
    ('ARS-4 susulan: keadaan di perangkat tidak dibaca ulang (dimatikan dari tab lain)', NHP, "const k = nhTersimpan(); return _nhKetuk === ketuk0 && !!k && k.id === lama.id && k.pada === lama.pada;", "return _nhKetuk === ketuk0;"),
    ('ARS-4: Nyalakan tanpa jejak token (buka berikutnya menulis ulang)', NHP, "JSON.stringify({ id: r.id, pada: kini, segar: kini, ujung: nhUjung(token) })", "JSON.stringify({ id: r.id, pada: kini })"),
    ('setujui sekaligus kembali hanya dokumen pertama tiap putusan', TKO, 'if (r && Array.isArray(r.dokumen)) r.dokumen.forEach((d) => sejauh.push(d));', 'if (r && Array.isArray(r.dokumen)) sejauh.push(r.dokumen[0]);'),
    ('setujui sekaligus dengan dokumen kembar (satukanDokumen identitas)', TKO, 'if (k in ke) out[ke[k]] = d; else { ke[k] = out.length; out.push(d); }', 'out.push(d);'),
    ('papan Persetujuan menandai titipan tanpa menulis uang', SL, "  if (m.tindakan === TP_TINDAKAN) return tpSusunPutus(id, setuju ? 'setuju' : 'tolak', setuju ? {} : { alasan }, w);\n", ''),
    ('tutup hari diam soal titipan', TH, "kalimatCod: ajKalimatCod(ajCodBelumSetor(iso)), titipan: tpMenungguSampai(iso),", "kalimatCod: ajKalimatCod(ajCodBelumSetor(iso)),"),
    ('rules: token notifikasi terbaca staf', RULES, "    match /notifOwner/{id} {\n      allow read, write: if owner();", "    match /notifOwner/{id} {\n      allow read, write: if owner() || staf(['ben', 'karyawan']);"),
    ('CSP kehilangan pendaftaran token', IDX, " https://fcmregistrations.googleapis.com https://api.open-meteo.com", " https://api.open-meteo.com"),   # sesudahnya: cuaca langit gerbang (26 Nov)
    ('fungsi server di region tetap (tidak ikut lokasi database)', FIX, "region: process.env.LOKASI || 'asia-southeast2'", "region: 'us-central1'"),
    ('fungsi server tidak membuang token mati', FIX, "  await Promise.all(mati.map((ref) => ref.delete()));\n", ''),
    ('pembanding notifikasi sebelum data lengkap', APP, "if (!a || !a.uid || !dataLengkap()) { _kb = null; return; }", "if (!a || !a.uid) { _kb = null; return; }"),
    ('pita notifikasi tidak pernah hilang', KER, '.kabar-baru[hidden] { display: none; }', ''),
    ('kartu tablet tidak dipasang di Menu', MN, "      ${kartuTitipan(s, { akun: akunM, orang, kiniIso: hariIniIso(kini()) })}\n", ''),
]


def main():
    asli = baca_semua()
    if '--kontrol' in sys.argv:
        lolos = []
        for nama, berkas, lama, baru in MUTASI:
            if lama not in asli[berkas]: print('KONTROL BASI: pola tidak ditemukan —', nama); lolos.append(nama); continue
            t = dict(asli); t[berkas] = asli[berkas].replace(lama, baru, 1)
            if periksa(t, diam=True): lolos.append(nama); print('LOLOS (seharusnya gagal):', nama)
            else: print('  tertangkap:', nama)
        if not periksa(asli, diam=True): print('GAGAL: salinan utuh tidak lulus'); return 3
        print('KONTROL ' + ('LULUS' if not lolos else 'GAGAL') + ' ' + str(len(MUTASI) - len(lolos)) + '/' + str(len(MUTASI)))
        return 0 if not lolos else 3
    return 0 if periksa(asli) else 1


if __name__ == '__main__':
    sys.exit(main())
