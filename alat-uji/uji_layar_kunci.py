#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_layar_kunci.py — putaran 23c: TIRAI & GANTI ORANG, di PERAMBAN SUNGGUHAN (Chrome headless, profil baru tiap kali) atas SALINAN baru/ yang dilayani lokal.

BAGIAN 1 · TIRAI (Firebase sungguhan dari CDN): selama belum masuk, layar di belakang formulir Masuk KOSONG — satu angka rupiah pun tidak boleh ada di DOM,
  tidak ada kartu. Penyimpanan lokal peramban diisi dulu dengan angka CONTOH (titik kas, layar terakhir = Beranda) — persis jalan bocor yang pernah ada.
BAGIAN 2 · GANTI ORANG (Firebase PALSU lokal — impor gstatic di salinan firebase.js diarahkan ke /_palsu/, jadi firebase.js, akses.js & app.js yang asli
  yang bekerja; masuk-keluar digerakkan skrip uji tanpa sandi apa pun):
  owner mengisi keranjang (1 baris + 1 diparkir, nama pembeli contoh) → Keluar → ditanya "Keranjang berisi 2 baris belum disimpan — simpan atau kosongkan?"
  → Simpan dulu = tetap masuk, keranjang utuh → Keluar → Kosongkan → akun LAIN masuk → keranjang kosong, nama pembeli tidak terlihat.
  Juga: keluar dari tab lain (tanpa tombol) → keranjang dilupakan; akun yang sedang bekerja TANPA INTERNET lalu dinonaktifkan owner → tirai menutup:
  0 angka rupiah, <main> kosong, nama akun & status jaringan tidak terlihat.
BAGIAN 3 · JARINGAN: Firebase (CDN) gagal dimuat → dicoba ulang SATU kali → keluaran berkata GAGAL JARINGAN (bukan bukti tirai rusak), beda dari GAGAL UJI.

    python3 alat-uji/uji_layar_kunci.py            → LULUS / GAGAL UJI (keluar 2) / GAGAL JARINGAN (keluar 4)
    python3 alat-uji/uji_layar_kunci.py --kontrol  → kontrol wajib berbunyi (keluar 3 kalau ada yang diam)
"""
import os, re, sys, json, time, shutil, signal, socket, socketserver, subprocess, tempfile, threading, http.server, functools, urllib.request

SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import coba_ulang   # noqa: E402  (tiap percobaan ulang menulis baris DICOBA ULANG — keputusan owner 26 Sep)
DISENGAJA = None   # diisi kontrol yang SENGAJA membuat halaman gagal dimuat (kontrol 9) — barisnya tetap ditulis, ditandai DISENGAJA
CHROME = next((p for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium'] if os.path.exists(p)), None)
SDK = 'https://www.gstatic.com/firebasejs/10.13.0/'
# ANGKA CONTOH (bukan angka toko)
TITIK_KAS = {'tanggal': '2026-09-15', 'laci': 2000000, 'brankas': 10000000, 'rekening': 3000000, 'amplop': 1000000}
CADANGAN = {'versi': 5, 'diunduhPada': '2026-09-19T03:00:00.000Z',
            'penjualan': [{'id': 'c1', 'tanggal': '2026-09-19', 'jam': '09:00', 'caraBayar': 'Tunai', 'jenis': 'karung', 'merkSumber': 'Angsa', 'totalKg': 50, 'hargaTotal': 690000, 'hppTotalSaatJual': 650000, 'trxId': 't1'}]}
RP = re.compile(r'Rp\s?\d')
JARINGAN, TIDAK_JALAN = 'jaringan', 'tidak-jalan'

# ---------- Firebase PALSU (bagian 2): permukaan SDK yang dipakai firebase.js, tanpa jaringan ----------
PALSU = {
    'firebase-app.js': "export function initializeApp(c) { return { options: c }; }\n",
    'firebase-auth.js': r"""
let dengar = null, pengguna = null;
export const browserLocalPersistence = {};
export function getAuth() { return { palsu: true }; }
export function setPersistence() { return Promise.resolve(); }
export function onAuthStateChanged(a, f) { dengar = f; setTimeout(() => f(pengguna), 0); return () => { dengar = null; }; }
export function signInWithEmailAndPassword() { return Promise.reject({ code: 'auth/uji-palsu' }); }
export function signOut() { pengguna = null; if (dengar) dengar(null); return Promise.resolve(); }
export function connectAuthEmulator() {}   // server tiruan (gladi): tidak dipakai di sini, tapi firebase.js mengimpornya
window.__ujiAuth = { masuk(email, uid) { pengguna = { email, uid }; if (dengar) dengar(pengguna); }, keluarDariTabLain() { pengguna = null; if (dengar) dengar(null); } };
""",
    'firebase-firestore.js': r"""
const akses = {}, pendengarAkses = {}; const DATA = () => window.__ujiData || {}; window.__ujiTulis = window.__ujiTulis || [];
const catatTulis = (jenis, ref) => { window.__ujiTulis.push([jenis, ref.nama, ref.id]); };
window.__ujiAkses = { setel(uid, data) { akses[uid] = data; (pendengarAkses[uid] || []).forEach((f) => f()); } };
const snapDok = (id, d) => ({ id, exists: () => !!d, data: () => d, metadata: { hasPendingWrites: false, fromCache: false } });
export function initializeFirestore() { return { palsu: true }; }
export const persistentLocalCache = () => ({}), persistentMultipleTabManager = () => ({});
export const collection = (db, nama) => ({ nama }), doc = (db, nama, id) => ({ nama, id: String(id) });
export const query = (c) => c, orderBy = () => ({}), limit = () => ({}), where = () => ({});
export function onSnapshot(ref, a, b, c) {
  const ok = typeof a === 'function' ? a : b; let hidup = true;
  const kirim = () => {
    if (!hidup) return;
    if (ref.id !== undefined) ok(snapDok(ref.id, ref.nama === 'aksesAkun' ? (akses[ref.id] || null) : ((DATA()[ref.nama] || []).find((x) => String(x.id) === ref.id) || null)));
    else { const docs = (DATA()[ref.nama] || []).map((x) => snapDok(String(x.id), x)); ok({ docs, size: docs.length, empty: !docs.length, forEach: (f) => docs.forEach(f), metadata: { fromCache: false, hasPendingWrites: false } }); }
  };
  if (ref.nama === 'aksesAkun') (pendengarAkses[ref.id] = pendengarAkses[ref.id] || []).push(kirim);
  setTimeout(kirim, 0);
  return () => { hidup = false; };
}
export function writeBatch() { return { set(r) { catatTulis('set', r); }, update(r) { catatTulis('ubah', r); }, delete(r) { catatTulis('hapus', r); }, commit: () => Promise.resolve() }; }
export const setDoc = (r) => { catatTulis('set', r); return Promise.resolve(); }, waitForPendingWrites = () => Promise.resolve();
export const getDocs = () => Promise.resolve({ docs: [], size: 0, empty: true, forEach() {} });
export function connectFirestoreEmulator() {}   // server tiruan (gladi): tidak dipakai di sini, tapi firebase.js mengimpornya
// hemat baca (owner 7 Okt 2026): permukaan SDK yang diimpor firebase.js sejak cap jam server, batu nisan, hitungan server, kunci tab. Tanpa ini impor modul
// gagal dan seluruh aplikasi mati di uji ini. Saklar hemat baca MATI di uji ini (bawaan) — pendengar simpanan / delta tidak dipasang.
export const getDocsFromServer = () => Promise.resolve({ docs: [], size: 0, empty: true, forEach() {}, metadata: { fromCache: false } });
// ARS-3: firebase.js membaca ulang kiriman staf yang ditolak langsung dari server — tanpa ekspor ini impor modul gagal
export const getDocFromServer = (ref) => Promise.resolve(snapDok(ref.id, ref.nama === 'aksesAkun' ? (akses[ref.id] || null) : ((DATA()[ref.nama] || []).find((x) => String(x.id) === ref.id) || null)));
export const getCountFromServer = (q) => Promise.resolve({ data: () => ({ count: (DATA()[q.nama] || []).length }) });
export const serverTimestamp = () => ({ __capServerPalsu: true }), CACHE_SIZE_UNLIMITED = -1, terminate = () => Promise.resolve();
export const Timestamp = { fromMillis: (ms) => ({ toMillis: () => ms }) };
export const documentId = () => '__name__';   // 3 Jan 2027: nota arsip dibaca sepotong lewat rentang id dokumen (Jual › Retur sesudah tutup buku)
""",
}

# Skenario ganti orang — berjalan di halaman, hasilnya ditulis ke <pre id="__hasil"> lalu /_siap. ANGKA & NAMA CONTOH.
SKENARIO_GANTI = r"""<script>
(async function () {
  const tunggu = (ms) => new Promise((r) => setTimeout(r, ms));
  const sampai = async (f, ms) => { const t0 = Date.now(); while (Date.now() - t0 < (ms || 8000)) { try { if (f()) return true; } catch (e) { /* belum */ } await tunggu(40); } return false; };
  const B = document.body, $ = (id) => document.getElementById(id), hasil = { langkah: [] };
  const baris = (id, label, harga) => ({ id, trx: { jenis: 'karung', label, merkSumber: 'Contoh', jumlah: 1, satuan: 'karung', hargaSatuan: harga, hargaTotal: harga, totalKg: 50 } });
  const isiKeranjang = (nama) => window.__ujiJual.keadaan.setel({ keranjang: [baris(1, 'Beras Contoh 50 kg', 690000)], pelanggan: nama, aktifId: 1, idBerikut: 8,
    antrean: [{ id: 7, beku: { items: [baris(2, 'Beras Contoh Lain 25 kg', 345000)], pelanggan: nama + ' (parkir)', cara: 'Tunai', uang: 0, potongan: 0 } }] });
  const potret = () => { const c = B.cloneNode(true); c.querySelectorAll('script,#__hasil').forEach((e) => e.remove());
    const J = window.__ujiJual; const s = J.keadaan.baca();
    return { terkunci: B.classList.contains('terkunci'), baris: J.belumDisimpan().total, lembar: s.lembar || null, rpDom: (c.innerHTML.match(/Rp\s?\d/g) || []).length,
      mainKosong: [...document.querySelectorAll('main')].every((m) => !m.innerHTML.trim()), terlihat: B.innerText,
      tanya: $('modalKeranjang').classList.contains('tampil') ? $('judulKeranjang').textContent : '', masuk: !$('formMasuk').hidden && $('modalMasuk').classList.contains('tampil'),
      pilTerlihat: [...document.querySelectorAll('[data-pil-akun]')].some((e) => e.offsetParent !== null),
      lembarTerlihat: (() => { const l = $('lembarAkun'); if (!l) return false; const cs = getComputedStyle(l); return l.classList.contains('buka') && cs.display !== 'none' && cs.visibility !== 'hidden'; })() };
  };
  // pil akun di kepala layar yang tampil → lembar akun (Masuk sebagai + Keluar)
  const bukaPil = async () => { const p = [...document.querySelectorAll('[data-pil-akun]')].find((e) => e.offsetParent !== null); if (p) p.click(); await tunggu(120); };
  const keluarLewatPil = async () => { await bukaPil(); $('tombolKeluar').click(); };
  const catat = async (nama) => { await tunggu(250); hasil.langkah.push(Object.assign({ nama }, potret())); };
  const keJual = async () => { const n = document.querySelector('[data-tujuan="jual"]'); if (n) n.click(); await tunggu(150); };
  try {
    const akses = await import('./js/data/akses.js');
    await sampai(() => window.__ujiJual && window.__ujiAuth && window.__ujiAkses);
    window.__ujiAkses.setel('uid-b', { aktif: true, peran: 'karyawan', nama: 'Akun Uji B' });
    // 1 · owner masuk, keranjang diisi
    window.__ujiAuth.masuk(akses.EMAIL_OWNER, 'uid-owner'); await sampai(() => !B.classList.contains('terkunci')); await keJual();
    isiKeranjang('Pembeli Contoh A'); await catat('owner mengisi keranjang');
    // 2 · Keluar → ditanya → Simpan dulu
    await keluarLewatPil(); await sampai(() => $('modalKeranjang').classList.contains('tampil')); await catat('Keluar ditekan');
    $('keranjangSimpan').click(); await catat('Simpan dulu');
    // 3 · Keluar → Kosongkan
    await keluarLewatPil(); await sampai(() => $('modalKeranjang').classList.contains('tampil'));
    $('keranjangKosongkan').click(); await sampai(() => B.classList.contains('terkunci')); await catat('Kosongkan lalu keluar');
    // 4 · akun LAIN masuk
    window.__ujiAuth.masuk('b@uji.contoh', 'uid-b'); await sampai(() => !B.classList.contains('terkunci')); await keJual(); await catat('akun lain masuk');
    // 5 · akun B mengisi keranjang, keluar dari TAB LAIN (tanpa tombol) → owner masuk
    isiKeranjang('Pembeli Contoh B'); await tunggu(150);
    window.__ujiAuth.keluarDariTabLain(); await sampai(() => B.classList.contains('terkunci'));
    window.__ujiAuth.masuk(akses.EMAIL_OWNER, 'uid-owner'); await sampai(() => !B.classList.contains('terkunci')); await keJual(); await catat('keluar dari tab lain, owner masuk');
    // 6 · akun B bekerja TANPA INTERNET, lalu dinonaktifkan owner saat masih di layar
    window.__ujiAuth.keluarDariTabLain(); await sampai(() => B.classList.contains('terkunci'));
    window.__ujiAuth.masuk('b@uji.contoh', 'uid-b'); await sampai(() => !B.classList.contains('terkunci')); await keJual();
    isiKeranjang('Pembeli Contoh C'); window.dispatchEvent(new Event('offline')); await tunggu(150); await bukaPil(); await catat('akun B tanpa internet');   // lembar akun TERBUKA saat dinonaktifkan
    window.__ujiAkses.setel('uid-b', { aktif: false, peran: 'karyawan', nama: 'Akun Uji B' }); await sampai(() => B.classList.contains('terkunci')); await catat('akun B dinonaktifkan');
    // 7 · akun nonaktif keluar dari panel akun → owner masuk
    $('tombolKeluarAkun').click(); await sampai(() => !$('formMasuk').hidden);
    window.__ujiAuth.masuk(akses.EMAIL_OWNER, 'uid-owner'); await sampai(() => !B.classList.contains('terkunci')); await keJual(); await catat('nonaktif keluar, owner masuk');
  } catch (e) { hasil.galat = String(e && (e.stack || e.message) || e); }
  const pre = document.createElement('pre'); pre.id = '__hasil'; pre.hidden = true; pre.textContent = JSON.stringify(hasil); B.appendChild(pre);
  fetch('/_siap');
})();
</script>"""

# Skenario ISIAN (putaran 23d) — owner mengisi isian di tujuh layar (Beranda tidak punya isian), lalu empat jalan keluar. ANGKA & NAMA CONTOH.
DATA_SERVER = {'aturanToko': [{'id': 'hargaDraf', 'tanggal': '2026-09-20', 'jam': '10:00', 'draf': {'Beras Contoh|50': 700000, 'Beras Contoh|25': 355000}}]}
LAYAR7 = ['jual', 'stok', 'pelanggan', 'harga', 'uang', 'laporan', 'menu']
DRAF_LOKAL = ['miqbal_baru_draf_masuk', 'miqbal_baru_draf_belanja', 'miqbal_baru_draf_tutup']
KALIMAT_ISIAN = 'Ada isian belum disimpan di: Jual (keranjang 2 baris), Stok, Pelanggan, Harga, Uang, Laporan, Menu — kembali untuk menyimpan, atau kosongkan semua?'
SKENARIO_ISIAN = r"""<script>
(async function () {
  const tunggu = (ms) => new Promise((r) => setTimeout(r, ms));
  const sampai = async (f, ms) => { const t0 = Date.now(); while (Date.now() - t0 < (ms || 8000)) { try { if (f()) return true; } catch (e) { /* belum */ } await tunggu(40); } return false; };
  const B = document.body, $ = (id) => document.getElementById(id), hasil = { langkah: [] }; const LX = () => window.__ujiLayar;
  const DRAF_LOKAL = ['miqbal_baru_draf_masuk', 'miqbal_baru_draf_belanja', 'miqbal_baru_draf_tutup'];
  const baris = (id, label, harga) => ({ id, trx: { jenis: 'karung', label, merkSumber: 'Contoh', jumlah: 1, satuan: 'karung', hargaSatuan: harga, hargaTotal: harga, totalKg: 50 } });
  let HARI = '';
  const isi = () => { const J = LX();
    J.jual.keadaan.setel({ keranjang: [baris(1, 'Beras Contoh 50 kg', 690000)], pelanggan: 'Pembeli Contoh', aktifId: 1, idBerikut: 8, psJumlah: '3',
      antrean: [{ id: 7, beku: { items: [baris(2, 'Beras Contoh 25 kg', 345000)], pelanggan: 'Parkir Contoh', cara: 'Tunai', uang: 0, potongan: 0 } }] });
    localStorage.setItem('miqbal_baru_draf_masuk', JSON.stringify({ contoh: true, pemasok: 'PEMASOK CONTOH' })); J.stok.keadaan.setel({ kt: { jenis: '', jumlah: '5', harga: '', toko: '' } });
    J.pelanggan.keadaan.setel({ bayar: { nominal: '10000', cara: 'Tunai', catatan: 'contoh', pengantar: '' } });
    localStorage.setItem('miqbal_baru_draf_belanja', JSON.stringify({ 'Beras Contoh': 3 })); J.harga.keadaan.setel({ pesan: { 'Beras Contoh': 3 }, ketik: '12500' });
    J.uang.keadaan.setel({ catat: { untuk: 'toko', dari: 'laci', perlu: '', ketik: '25000', catatan: 'contoh' } }); localStorage.setItem('miqbal_baru_draf_tutup', JSON.stringify({ iso: HARI, laci: '100000' }));
    J.laporan.keadaan.setel({ drafSetor: { masaPajak: '2026-08', tanggalSetor: '', jumlah: '1000', ntpn: '', atasNama: '', catatan: '' } });
    J.menu.keadaan.setel({ catatanG: 'catatan contoh' }); };
  const H = await import('./js/layar/harga-logika.js');
  const potret = async () => { await tunggu(250); const J = LX(); const b = {}; ['stok', 'pelanggan', 'harga', 'uang', 'laporan', 'menu'].forEach((k) => { b[k] = J[k].belumDisimpan(); }); b.jual = J.jual.belumDisimpan().total > 0 || J.jual.adaIsianLain();
    const sj = J.jual.keadaan.baca();
    return { terkunci: B.classList.contains('terkunci'), belum: b, lokal: DRAF_LOKAL.filter((k) => localStorage.getItem(k) !== null),
      nilai: { jualBaris: J.jual.belumDisimpan().total, psJumlah: sj.psJumlah, stokKt: J.stok.keadaan.baca().kt.jumlah, pelBayar: J.pelanggan.keadaan.baca().bayar.nominal, hargaKetik: J.harga.keadaan.baca().ketik,
        hargaPesan: Object.keys(J.harga.keadaan.baca().pesan || {}).length, uangKetik: J.uang.keadaan.baca().catat.ketik, lapSetor: J.laporan.keadaan.baca().drafSetor, menuCat: J.menu.keadaan.baca().catatanG },
      server: JSON.stringify(((window.__ujiData.aturanToko || []).find((d) => d.id === 'hargaDraf') || {}).draf || null), cache: JSON.stringify(H.drafHarga()), sentuhServer: (window.__ujiTulis || []).filter((t) => t[1] === 'aturanToko' && t[2] === 'hargaDraf').length,
      tanya: $('modalKeranjang').classList.contains('tampil') ? $('judulKeranjang').textContent : '', tombol: [$('keranjangSimpan').textContent, $('keranjangKosongkan').textContent] }; };
  const catat = async (nama) => { hasil.langkah.push(Object.assign({ nama }, await potret())); };
  const bukaPil = async () => { const p = [...document.querySelectorAll('[data-pil-akun]')].find((e) => e.offsetParent !== null); if (p) p.click(); await tunggu(120); };
  const keluarLewatPil = async () => { await bukaPil(); $('tombolKeluar').click(); };
  const masuk = async (email, uid) => { window.__ujiAuth.masuk(email, uid); await sampai(() => !B.classList.contains('terkunci')); await tunggu(150); };
  try {
    const akses = await import('./js/data/akses.js'); HARI = (await import('./js/inti/format.js')).hariIniIso(new Date());
    await sampai(() => window.__ujiLayar && window.__ujiAuth && window.__ujiAkses);
    window.__ujiAkses.setel('uid-b', { aktif: true, peran: 'karyawan', nama: 'Akun Uji B' });
    await masuk(akses.EMAIL_OWNER, 'uid-owner'); hasil.serverAwal = JSON.stringify(((window.__ujiData.aturanToko || []).find((d) => d.id === 'hargaDraf') || {}).draf || null); hasil.cacheAwal = JSON.stringify(H.drafHarga());
    isi(); await catat('owner mengisi tujuh layar');
    await keluarLewatPil(); await sampai(() => $('modalKeranjang').classList.contains('tampil')); await catat('Keluar ditekan');
    $('keranjangSimpan').click(); await catat('Kembali untuk menyimpan');
    await keluarLewatPil(); await sampai(() => $('modalKeranjang').classList.contains('tampil'));
    $('keranjangKosongkan').click(); await sampai(() => B.classList.contains('terkunci')); await catat('Kosongkan semua lalu keluar');
    await masuk('b@uji.contoh', 'uid-b'); await catat('akun lain masuk');
    isi(); window.__ujiAuth.keluarDariTabLain(); await sampai(() => B.classList.contains('terkunci')); await catat('keluar dari tab lain');
    await masuk(akses.EMAIL_OWNER, 'uid-owner'); await catat('owner masuk sesudah tab lain');
    window.__ujiAuth.keluarDariTabLain(); await sampai(() => B.classList.contains('terkunci')); await masuk('b@uji.contoh', 'uid-b');
    isi(); window.__ujiAkses.setel('uid-b', { aktif: false, peran: 'karyawan', nama: 'Akun Uji B' }); await sampai(() => B.classList.contains('terkunci')); await catat('akun B dinonaktifkan');
    $('tombolKeluarAkun').click(); await sampai(() => !$('formMasuk').hidden); await masuk(akses.EMAIL_OWNER, 'uid-owner'); await catat('owner masuk lagi');
  } catch (e) { hasil.galat = String(e && (e.stack || e.message) || e); }
  const pre = document.createElement('pre'); pre.id = '__hasil'; pre.hidden = true; pre.textContent = JSON.stringify(hasil); B.appendChild(pre);
  fetch('/_siap');
})();
</script>"""

POTONG_KALIMAT = 'Keranjang berisi 2 baris belum disimpan — simpan atau kosongkan?'
# teks yang tidak boleh TERLIHAT (innerText, huruf kecil) selama tirai menutup: nama akun, status jaringan & antrean, pil kepala
TERLARANG_TERKUNCI = ['akun uji b', 'tanpa internet', 'menunggu server', 'belum terkirim', 'memuat…']
TERLARANG_TERKUNCI_PERSIS = ['DATA TOKO', 'OWNER']   # pil kepala (huruf besar); panel akun nonaktif memuat "data toko"/"owner" huruf kecil — itu bukan pil


def siapkan(rusak=None, skenario='tirai'):
    """Salinan baru/ + berkas cadangan contoh. skenario 'tirai' = penyimpanan lokal diisi angka contoh; 'ganti' = Firebase palsu + skenario ganti orang.
    rusak = [(berkas, lama, baru)] — kontrol; 'lama' wajib ada (kontrol basi = gagal keras)."""
    d = tempfile.mkdtemp(prefix='kunci-'); shutil.copytree(os.path.join(AKAR, 'baru'), os.path.join(d, 'baru'))
    idx = os.path.join(d, 'baru', 'index.html'); t = open(idx, encoding='utf-8').read()
    isi = "<script>try{localStorage.setItem('miqbal_titik_kas_v1'," + json.dumps(json.dumps(TITIK_KAS)) + ");localStorage.setItem('miqbal_baru_tab','ringkasan');}catch(e){}</script>"
    # app.js gagal dimuat (mis. Firebase dari CDN tidak terjangkau) → elemen skrip modul menerima 'error' → server diberi tahu /_gagalmuat
    tag = '<script type="module" src="js/app.js"></script>'; assert tag in t, 'tag app.js berubah — perbarui uji'
    # CSP (keamanan, 1 Okt 2026): salinan uji menyuntik script sebaris & onerror= → script-src SALINAN diberi 'unsafe-inline' (hash dibuang, kalau tidak
    # 'unsafe-inline' diabaikan peramban). Direktif lain (koneksi, objek, dasar) tetap berlaku — uji ini sekaligus bukti aplikasi jalan di bawah CSP.
    csp = re.search(r'(<meta http-equiv="Content-Security-Policy" content="[^"]*?)script-src [^;]*;', t); assert csp, 'meta CSP berubah — perbarui uji'
    t = t.replace(csp.group(0), csp.group(1) + "script-src 'self' https://www.gstatic.com 'unsafe-inline';", 1)
    t = t.replace(tag, '<script type="module" src="js/app.js" onerror="fetch(\'/_gagalmuat?sdk=\'+encodeURIComponent(performance.getEntriesByType(\'resource\').map(function(e){return e.name;}).filter(function(n){return n.indexOf(\'firebasejs\')>=0;}).join(\' \')))"></script>', 1)
    if skenario == 'tirai':
        # penahan waktu: event load menunggu gambar /_tahan, yang baru dijawab server sesudah halaman mengabarkan /_siap (tirai tertutup ATAU ada isi di <main>) + jeda
        ekor = ("<img src='/_tahan' alt='' style='display:none'><script>var __t=setInterval(function(){if(document.body.classList.contains('terkunci')||document.querySelector('main *'))"
                "{clearInterval(__t);fetch('/_siap');}},150);</script>")
    else:
        ekor = "<img src='/_tahan' alt='' style='display:none'>" + (SKENARIO_GANTI if skenario == 'ganti' else SKENARIO_ISIAN)
        if skenario == 'isian': isi += '<script>window.__ujiData = ' + json.dumps(DATA_SERVER) + ';</script>'   # draf SERVER milik toko (aturanToko/hargaDraf)
        for nama, sumber in PALSU.items():
            os.makedirs(os.path.join(d, '_palsu'), exist_ok=True); open(os.path.join(d, '_palsu', nama), 'w', encoding='utf-8').write(sumber)
        fbp = os.path.join(d, 'baru', 'js', 'data', 'firebase.js'); s = open(fbp, encoding='utf-8').read()
        for nama in PALSU: assert SDK + nama in s, 'impor ' + nama + ' berubah — perbarui uji'; s = s.replace(SDK + nama, '/_palsu/' + nama)
        open(fbp, 'w', encoding='utf-8').write(s)
        # putaran 33: index.html memuat SDK Firebase lebih awal lewat <link rel="modulepreload"> ke gstatic. Tanpa ini skenario PALSU tetap mengunduh SDK
        # sungguhan dan event load menunggunya — CDN yang lambat di runner = DOM tidak keluar dalam 90 dtk (3 DICOBA ULANG di run #396, semuanya skenario palsu)
        for nama in PALSU: t = t.replace(SDK + nama, '/_palsu/' + nama)
        ap = os.path.join(d, 'baru', 'js', 'app.js'); open(ap, 'a', encoding='utf-8').write('\nwindow.__ujiJual = layar;   // uji_layar_kunci: pegangan layar (salinan uji saja)\n'
            'window.__ujiLayar = { jual: layar, stok, pelanggan, harga, uang, laporan, menu, ringkasan };\n')
    assert '<head>' in t and '</body>' in t; open(idx, 'w', encoding='utf-8').write(t.replace('<head>', '<head>' + isi, 1).replace('</body>', ekor + '</body>', 1))
    json.dump(CADANGAN, open(os.path.join(d, 'cadangan-contoh.json'), 'w'))
    for berkas, lama, baru in (rusak or []):
        p = os.path.join(d, 'baru', berkas); s = open(p, encoding='utf-8').read(); assert lama in s, 'kontrol basi: ' + berkas + ' · ' + lama[:60]; open(p, 'w', encoding='utf-8').write(s.replace(lama, baru))
    return d


GIF = b'GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;'


class Diam(http.server.SimpleHTTPRequestHandler):
    siap = None; gagal = None; diminta = None; sdk = None; waktu = None; t0 = 0   # per server: Event, Event, [jalur], [modul Firebase], {peristiwa: dtk}
    def log_message(self, *a): pass
    def do_GET(self):
        self.diminta.append(self.path.split('?')[0])
        if self.path.startswith('/_siap'):
            self.waktu.setdefault('siap', round(time.time() - self.t0, 1)); self.siap.set(); self.send_response(204); self.end_headers(); return
        if self.path.startswith('/_gagalmuat'):
            from urllib.parse import urlparse, parse_qs
            self.sdk.extend((parse_qs(urlparse(self.path).query).get('sdk') or [''])[0].split())
            self.gagal.set(); self.siap.set(); self.send_response(204); self.end_headers(); return
        if self.path.startswith('/_tahan'):
            self.waktu.setdefault('penahan_diminta', round(time.time() - self.t0, 1))
            self.siap.wait(40); time.sleep(2.5)   # aplikasi sudah jalan → beri waktu jawaban Firebase / cadangan tergambar
            self.send_response(200); self.send_header('Content-Type', 'image/gif'); self.end_headers(); self.wfile.write(GIF)
            self.waktu.setdefault('penahan_dijawab', round(time.time() - self.t0, 1)); return
        return super().do_GET()
    def end_headers(self):
        if self.path.endswith('.js'): self.send_header('Cache-Control', 'no-store')
        super().end_headers()
    def guess_type(self, path):
        return 'text/javascript' if str(path).endswith('.js') else super().guess_type(path)


def _ikat_tanpa_dns(self):
    """Pengganti HTTPServer.server_bind: bawaannya menanyakan nama host 127.0.0.1 ke DNS (socket.getfqdn) tiap server dinyalakan, dan di
    runner macOS pertanyaan itu menggantung ±35 dtk (PR #42: tiap kasus uji_coba_ulang 35,7 dtk di CI, 0,7 dtk di Mac pengembang)."""
    socketserver.TCPServer.server_bind(self)
    self.server_name, self.server_port = self.server_address[:2]


def layani(d):
    t0 = time.time()
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    kelas = type('DiamRun', (Diam,), {'siap': threading.Event(), 'gagal': threading.Event(), 'diminta': [], 'sdk': [], 'waktu': {}, 't0': time.time()})
    # antrean sambungan LEBAR: bawaan socketserver cuma 5, Chrome membuka lebih banyak sekaligus → sambungan ditolak → modul lokal gagal dimuat secara acak
    # (dulu tampak sebagai "Chrome mencetak DOM sebelum app.js jalan")
    Srv = type('SrvUji', (http.server.ThreadingHTTPServer,), {'request_queue_size': 128, 'daemon_threads': True, 'server_bind': _ikat_tanpa_dns})
    srv = Srv(('127.0.0.1', port), functools.partial(kelas, directory=d)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    if os.environ.get('CI'): print('  [peramban] server uji menyala %.1f dtk' % (time.time() - t0), file=sys.stderr, flush=True)
    return srv, port


def cdn_terjangkau():
    try:
        with urllib.request.urlopen(SDK + 'firebase-app.js', timeout=10) as r: return r.status == 200
    except Exception:
        return False


SDK_MODUL = ['firebase-app.js', 'firebase-firestore.js', 'firebase-auth.js']


def dom(d, jalur, coba=3, butuh_cdn=True):
    """→ (DOM yang SAH, None) atau ('', JARINGAN | TIDAK_JALAN). Sah = dicetak sesudah halaman mengabarkan /_siap.
    Aplikasi gagal dimuat (elemen skrip menerima 'error'): firebase.js sudah diminta tapi modul Firebase dari CDN tidak lengkap → JARINGAN, dicoba ulang SATU kali;
    modul LOKAL yang gagal (firebase.js belum sempat diminta / SDK lengkap) = GAGAL UJI, bukan jaringan.
    Tiap percobaan ulang menulis baris DICOBA ULANG (coba_ulang.py) — dulu pengulangan di sini diam."""
    gagal_jaringan = 0; sebab = ''; log = []
    for ke in range(1, coba + 1):
        if ke > 1: coba_ulang.catat(jalur, sebab, ke, coba, disengaja=DISENGAJA, log=log)
        h, siap, info = dom_sekali(d, jalur)
        log = info.get('log', [])
        if info['gagal']:
            sdk_lengkap = all(any(x.endswith(m) for x in info['sdk']) for m in SDK_MODUL)
            if butuh_cdn and info['firebase_diminta'] and not sdk_lengkap:
                gagal_jaringan += 1
                if gagal_jaringan >= 2: return '', JARINGAN
                sebab = 'Firebase dari CDN tidak termuat lengkap'
            else:
                sebab = 'aplikasi gagal dimuat (modul lokal)'
            continue
        if butuh_cdn and not siap and not cdn_terjangkau():
            gagal_jaringan += 1
            if gagal_jaringan >= 2: return '', JARINGAN
            sebab = 'CDN Firebase tidak terjangkau'
            continue
        if siap and '</html>' in h: return h, None
        sebab = 'selesai tapi DOM tidak keluar' if siap else 'tidak mengabarkan selesai'
        # catatan waktu ikut dicetak di bawah baris DICOBA ULANG (teks sebab tetap persis — dijaga uji_coba_ulang): kapan halaman melapor selesai, kapan gambar
        # penahan diminta & dijawab, permintaan terakhir → kejadian "DOM tidak keluar" berikutnya di runner menjelaskan dirinya sendiri. Byte keluaran: tepat
        # 65536 = keluaran terpotong di kapasitas pipa (penyebab 29 Sep — mestinya tidak mungkin lagi sejak keluaran ke berkas)
        log = list(log) + ['[uji] waktu %s · permintaan terakhir %s · keluaran Chrome %s byte' % (info.get('waktu'), info.get('akhir'), info.get('byte'))]
    return '', TIDAK_JALAN


def dom_sekali(d, jalur, tunggu=90):
    """DOM sesudah halaman dimuat. Chrome di macOS tidak keluar sendiri sesudah mencetak DOM → dibaca sampai </html>, lalu dimatikan.
    Keluaran Chrome ditulis ke BERKAS biasa, bukan pipa (diagnosis 29 Sep 2026 di runner, docs/catatan-uji-peramban.md): DOM skenario ganti/isian sejak
    putaran 33 ±65–69 KB, sedikit di atas kapasitas pipa macOS (64 KiB). Lewat pipa, Chrome di runner ±1 dari 10 pemuatan menulis TEPAT 65.536 byte lalu
    berhenti — </html> tidak pernah datang ("selesai tapi DOM tidak keluar", 27 dari 269 pemuatan). Lewat berkas: 0 dari 169."""
    srv, port = layani(d); profil = tempfile.mkdtemp(prefix='kunci-profil-'); K = srv.RequestHandlerClass.func
    fd, log_chrome = tempfile.mkstemp(prefix='kunci-log-', suffix='.txt'); log = os.fdopen(fd, 'wb')   # dibaca hanya kalau halaman dicoba ulang
    fd, keluaran = tempfile.mkstemp(prefix='kunci-dom-', suffix='.html'); out = os.fdopen(fd, 'wb')
    p = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--disable-component-update', '--disable-background-networking',
                          '--user-data-dir=' + profil, '--dump-dom', '--enable-logging=stderr', 'http://127.0.0.1:%d%s' % (port, jalur)], stdout=out, stderr=log,
                         start_new_session=True)   # grup proses sendiri: dimatikan sekaligus
    log.close(); out.close()
    isi = b''; batas = time.time() + tunggu
    try:
        while time.time() < batas:   # berkas tidak punya "akhir" selama Chrome hidup → dibaca berkala sampai </html> atau Chrome keluar
            keluar = p.poll() is not None
            with open(keluaran, 'rb') as f: isi = f.read()
            if b'</html>' in isi or keluar: break
            time.sleep(0.1)
        return isi.decode('utf-8', 'replace'), K.siap.is_set() and not K.gagal.is_set(), {'gagal': K.gagal.is_set(), 'sdk': list(K.sdk), 'firebase_diminta': '/baru/js/data/firebase.js' in K.diminta,
                                                                                         'log': coba_ulang.ekor_berkas(log_chrome), 'waktu': dict(K.waktu), 'akhir': list(K.diminta[-4:]), 'byte': len(isi)}
    finally:
        try: os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError): p.kill()
        p.wait(); srv.shutdown(); shutil.rmtree(profil, ignore_errors=True)
        for berkas in (log_chrome, keluaran):
            try: os.unlink(berkas)
            except OSError: pass


def body_kelas(h):
    m = re.search(r'<body[^>]*class="([^"]*)"', h); return m.group(1).split() if m else []


def isi_main(h):
    return ''.join(re.findall(r'<main\b[^>]*>(.*?)</main>', h, re.S))


def periksa_terkunci(h):
    """→ daftar cacat untuk halaman yang BELUM masuk (bagian 1)."""
    c = []
    if 'terkunci' not in body_kelas(h): c.append('body.terkunci tidak ada — aplikasi tidak jalan atau tirai tidak menutup (uji tidak sah)')
    if 'id="formMasuk"' not in h: c.append('formulir Masuk tidak ada')
    rp = RP.findall(h)
    if rp: c.append('%d angka rupiah di DOM sebelum masuk (mis. %s)' % (len(rp), ', '.join(sorted(set(re.findall(r'Rp\s?[\d.]+', h)))[:4])))
    m = isi_main(h)
    if re.search(r'class="[^"]*\bkartu\b', m): c.append('ada kartu di <main> sebelum masuk')
    if m.strip(): c.append('<main> tidak kosong (%d karakter)' % len(m.strip()))
    if 'data-pil-akun' in h: c.append('pil akun ada di DOM sebelum masuk')
    if re.search(r'class="lembar-akun[^"]*\bbuka\b', h): c.append('lembar akun terbuka sebelum masuk')
    return c


def periksa_ganti(h):
    """→ daftar cacat skenario ganti orang (bagian 2), dari <pre id="__hasil">. Tiap langkah punya KONTROL POSITIF di langkah sebelumnya (angka/nama terlihat)."""
    m = re.search(r'<pre id="__hasil"[^>]*>(.*?)</pre>', h, re.S)
    if not m: return ['skenario tidak menulis hasil — uji tidak sah']
    import html as H
    r = json.loads(H.unescape(m.group(1)))
    if r.get('galat'): return ['skenario berhenti: ' + r['galat'][:300]]
    L = {x['nama']: x for x in r['langkah']}; c = []
    def harus(langkah, syarat, kalimat):
        x = L.get(langkah)
        if x is None: c.append(langkah + ': langkah tidak tercapai'); return
        if not syarat(x): c.append(langkah + ': ' + kalimat)
    lihat = lambda x: x['terlihat'].lower()
    terlarang = lambda x: [t for t in TERLARANG_TERKUNCI if t in lihat(x)] + [t for t in TERLARANG_TERKUNCI_PERSIS if t in x['terlihat']]
    harus('owner mengisi keranjang', lambda x: x['baris'] == 2 and 'Pembeli Contoh A' in x['terlihat'] and x['rpDom'] > 0 and x['pilTerlihat'] and 'OWNER' in x['terlihat'], 'kontrol positif gagal — keranjang contoh / nama pembeli / angka rupiah / pil OWNER tidak terlihat (uji tidak bisa melihat)')
    harus('Keluar ditekan', lambda x: x['tanya'] == POTONG_KALIMAT, 'tidak ditanya "%s" (tampil: %r)' % (POTONG_KALIMAT, L.get('Keluar ditekan', {}).get('tanya')))
    harus('Simpan dulu', lambda x: not x['terkunci'] and x['baris'] == 2 and x['lembar'] == 'keranjang', 'Simpan dulu tidak membatalkan keluar / keranjang tidak utuh / keranjang tidak dibuka')
    harus('Kosongkan lalu keluar', lambda x: x['terkunci'] and x['baris'] == 0 and x['rpDom'] == 0 and x['mainKosong'] and not x['pilTerlihat'] and not x['lembarTerlihat'] and not terlarang(x), 'sesudah keluar: keranjang tidak kosong / ada angka rupiah / <main> tidak kosong / pil atau lembar akun masih terlihat %s' % terlarang(L.get('Kosongkan lalu keluar', {'terlihat': ''})))
    harus('akun lain masuk', lambda x: not x['terkunci'] and x['baris'] == 0 and 'pembeli contoh' not in lihat(x) and 'keranjang kosong' in lihat(x), 'akun berikutnya mewarisi keranjang / nama pembeli akun sebelumnya')
    harus('keluar dari tab lain, owner masuk', lambda x: not x['terkunci'] and x['baris'] == 0 and 'pembeli contoh b' not in lihat(x), 'keluar tanpa tombol (tab lain) — keranjang terbawa ke akun berikutnya')
    harus('akun B tanpa internet', lambda x: not x['terkunci'] and 'tanpa internet' in lihat(x) and 'akun uji b' in lihat(x) and x['rpDom'] > 0 and x['pilTerlihat'] and x['lembarTerlihat'], 'kontrol positif gagal — status jaringan / nama akun / angka / pil / lembar akun tidak terlihat saat bekerja (uji tidak bisa melihat)')
    harus('akun B dinonaktifkan', lambda x: x['terkunci'] and x['baris'] == 0 and x['rpDom'] == 0 and x['mainKosong'] and not terlarang(x) and not x['pilTerlihat'] and not x['lembarTerlihat'],
          'tirai menutup tapi masih terlihat: %s' % terlarang(L.get('akun B dinonaktifkan', {'terlihat': ''})) + ' · rp %s · main kosong %s · pil %s · lembar %s' % tuple(L.get('akun B dinonaktifkan', {}).get(k) for k in ('rpDom', 'mainKosong', 'pilTerlihat', 'lembarTerlihat')))
    harus('nonaktif keluar, owner masuk', lambda x: not x['terkunci'] and x['baris'] == 0 and 'pembeli contoh c' not in lihat(x), 'akun nonaktif keluar — keranjangnya terbawa ke owner')
    return c


def periksa_isian(h):
    """→ daftar cacat skenario ISIAN (putaran 23d). Kontrol positif di langkah pertama: ketujuh layar MELAPORKAN isian & draf lokal ada."""
    m = re.search(r'<pre id="__hasil"[^>]*>(.*?)</pre>', h, re.S)
    if not m: return ['skenario isian tidak menulis hasil — uji tidak sah']
    import html as H
    r = json.loads(H.unescape(m.group(1)))
    if r.get('galat'): return ['skenario isian berhenti: ' + r['galat'][:300]]
    L = {x['nama']: x for x in r['langkah']}; c = []; awal = r.get('serverAwal')
    def harus(langkah, syarat, kalimat):
        x = L.get(langkah)
        if x is None: c.append(langkah + ': langkah tidak tercapai'); return
        if not syarat(x): c.append(langkah + ': ' + kalimat(x))
    masih = lambda x: [k for k in LAYAR7 if x['belum'].get(k)]
    kosong_nilai = lambda x: x['nilai']['jualBaris'] == 0 and x['nilai']['psJumlah'] == '' and x['nilai']['stokKt'] == '' and x['nilai']['pelBayar'] == '' and x['nilai']['hargaKetik'] == '' \
        and x['nilai']['hargaPesan'] == 0 and x['nilai']['uangKetik'] == '' and x['nilai']['lapSetor'] is None and x['nilai']['menuCat'] == ''
    server_utuh = lambda x: x['server'] == awal and awal not in (None, 'null') and x['sentuhServer'] == 0
    owner_lihat = lambda x: x['cache'] == r.get('cacheAwal') and r.get('cacheAwal') not in (None, '{}')   # draf katalog tampil lagi untuk owner (dibaca ulang dari server)
    harus('owner mengisi tujuh layar', lambda x: masih(x) == LAYAR7 and sorted(x['lokal']) == sorted(DRAF_LOKAL) and server_utuh(x) and owner_lihat(x),
          lambda x: 'kontrol positif gagal — layar yang melapor isian: %s · draf lokal: %s · server: %s' % (masih(x), x['lokal'], x['server']))
    harus('Keluar ditekan', lambda x: x['tanya'] == KALIMAT_ISIAN and x['tombol'] == ['Kembali untuk menyimpan', 'Kosongkan semua lalu keluar'], lambda x: 'pertanyaan %r · tombol %r' % (x['tanya'], x['tombol']))
    harus('Kembali untuk menyimpan', lambda x: not x['terkunci'] and masih(x) == LAYAR7 and len(x['lokal']) == 3, lambda x: 'kembali ≠ utuh: %s · lokal %s' % (masih(x), x['lokal']))
    for nama in ['Kosongkan semua lalu keluar', 'akun lain masuk', 'keluar dari tab lain', 'owner masuk sesudah tab lain', 'akun B dinonaktifkan', 'owner masuk lagi']:
        harus(nama, lambda x: not masih(x) and not x['lokal'] and kosong_nilai(x) and server_utuh(x),
              lambda x: 'masih ada isian di %s · draf lokal %s · nilai %s · draf server %s (sentuh %s)' % (masih(x), x['lokal'], {k: v for k, v in x['nilai'].items() if v not in ('', 0, None)}, 'UTUH' if x['server'] == awal else 'BERUBAH', x['sentuhServer']))
    harus('akun B dinonaktifkan', lambda x: x['terkunci'], lambda x: 'tirai tidak menutup')
    for nama in ['owner masuk sesudah tab lain', 'owner masuk lagi']:
        harus(nama, owner_lihat, lambda x: 'draf katalog harga tidak tampil lagi untuk owner: %s' % x['cache'])
    return c


def jalankan(skenario, rusak=None, jalur='/baru/index.html'):
    """→ (cacat[], sebab) ; sebab = None | JARINGAN | TIDAK_JALAN."""
    d = siapkan(rusak, skenario)
    try:
        h, sebab = dom(d, jalur, butuh_cdn=(skenario == 'tirai'))
        if sebab: return [], sebab
        return {'tirai': periksa_terkunci, 'ganti': periksa_ganti, 'isian': periksa_isian}[skenario](h), None
    finally: shutil.rmtree(d, ignore_errors=True)


KALIMAT_SEBAB = {JARINGAN: 'GAGAL JARINGAN: Firebase dari CDN (gstatic) tidak termuat, sudah dicoba ulang satu kali — ini BUKAN bukti tirai rusak; jalankan ulang saat jaringan normal',
                 TIDAK_JALAN: 'GAGAL UJI: aplikasi tidak jalan di peramban uji (3 kali) dan bukan karena Firebase dari CDN — uji tidak sah, bukan lulus'}

# kontrol: [(nama, skenario, rusak)]
KONTROL = [
    # putaran 33: tirai kini DUA lapis — tiap layar memeriksa terkunci(), DAN saat mengunci semua layar (Jual juga) disembunyikan sehingga tidak menggambar.
    # Merusak terkunci() saja tidak lagi membocorkan apa pun (Jual dulu menggambar walau tersembunyi) → kontrol ini merusak KEDUA lapis.
    ('kontrol 2 · tirai dirusak (terkunci() selalu false, layar tidak disembunyikan saat mengunci)', 'tirai',
     [('js/inti/kunci.js', 'export const terkunci = () => _kunci;', 'export const terkunci = () => false;'),
      ('js/app.js', "SEMUA_LAYAR().forEach((l) => l.tampilkan(false)); layar.tampilkan(false);", "")]),
    ('kontrol 3 · beranda tanpa penjaga tirai', 'tirai', [('js/layar/ringkasan.js', "if (!tampil || terkunci()) return;\n    if (!$('rkHero')) bangun();", "if (!tampil) return;\n    if (!$('rkHero')) bangun();"),
                                                          ('js/app.js', "if (kunci) { Object.keys(LAYAR_ADA).forEach((k) => { LAYAR_ADA[k].innerHTML = ''; }); SEMUA_LAYAR().forEach((l) => l.tampilkan(false)); layar.tampilkan(false);", "if (kunci) {")]),
    ('kontrol 4 · keranjang tidak pernah dilupakan', 'ganti', [('js/layar/jual.js', 'lupakanOrang: () => { lupakanSimpanan(); K.setel((s) => L.keadaanOrangBerikutnya(s)); }', 'lupakanOrang: () => {}')]),
    ('kontrol 5 · keluar dari tab lain / nonaktif tidak dijaga', 'ganti', [('js/app.js', "if (!akun || akun.jenis === 'keluar' || !bisaBekerja(akun)) { lupakanSemua(); uidKeranjang = ''; return; }", "if (!akun || akun.jenis === 'keluar' || !bisaBekerja(akun)) { uidKeranjang = ''; return; }")]),
    ('kontrol 6 · Keluar tanpa bertanya', 'ganti', [('js/app.js', "(await tanyaIsian(daftar, B, hanyaKeranjang)) !== 'kosongkan'", "false")]),
    ('kontrol 7 · pengosong lupa keranjang yang diparkir', 'ganti', [('js/layar/jual-logika.js', "const baru = Object.assign(keadaanAwal(), { sekarang: (s && s.sekarang) || null });", "const baru = Object.assign(keadaanAwal(), { sekarang: (s && s.sekarang) || null, antrean: (s && s.antrean) || [] });")]),
    # lembar akun (nama + status jaringan, di luar <main>) disembunyikan DUA penjaga (app.js menutupnya + aturan tirai di CSS) — kontrol merusak keduanya
    ('kontrol 8 · lembar akun tetap terbuka saat tirai menutup', 'ganti', [('js/app.js', "document.getElementById('lembarAkun').classList.remove('buka'); return; }", "return; }"),
                                                                        ('css/kerangka.css', 'body.terkunci main, body.terkunci .nav, body.terkunci .side, body.terkunci .lembar-akun { display: none !important; }', 'body.terkunci main, body.terkunci .nav, body.terkunci .side { display: none !important; }')]),
]
# putaran 23d — SATU layar yang tidak dikosongkan wajib membuat uji isian gagal (satu kontrol per layar), deteksi yang buta satu layar, draf lokal yang tertinggal,
# dan pengosong yang ikut menghapus draf SERVER
KONTROL += [('kontrol 10 · Jual tidak dikosongkan (isian)', 'isian', [('js/layar/jual.js', 'lupakanOrang: () => { lupakanSimpanan(); K.setel((s) => L.keadaanOrangBerikutnya(s)); }', 'lupakanOrang: () => {}')])]
KONTROL += [('kontrol 1%d · %s tidak dikosongkan' % (i + 1, n.capitalize()), 'isian', [('js/layar/%s.js' % n, 'lupakanOrang: ISIAN.lupakan', 'lupakanOrang: () => {}')]) for i, n in enumerate(['stok', 'pelanggan', 'harga', 'uang', 'laporan', 'menu'])]
KONTROL += [('kontrol 17 · deteksi buta layar Uang', 'isian', [('js/layar/uang.js', 'belumDisimpan: ISIAN.belum', 'belumDisimpan: () => false')]),
            ('kontrol 18 · draf lokal tidak dihapus', 'isian', [('js/inti/isian.js', 'drafLokal.forEach(([k]) => hapusLokal(k));', '')]),
            ('kontrol 19 · pengosong ikut menghapus draf server (hargaDraf)', 'isian', [('js/app.js', "function lupakanSemua() { LAYAR_ISIAN().forEach(([, , l]) => l.lupakanOrang()); }", "function lupakanSemua() { LAYAR_ISIAN().forEach(([, , l]) => l.lupakanOrang()); fb.tulisBerkas([], [{ koleksi: 'aturanToko', id: 'hargaDraf' }]).catch(() => {}); }")])]


if __name__ == '__main__':
    if not CHROME:
        print('Chrome tidak ditemukan — uji peramban DILEWATI' + (' (CI: GAGAL)' if os.environ.get('CI') else ''))
        sys.exit(2 if os.environ.get('CI') else 0)
    if '--kontrol' in sys.argv:
        kode = 0
        d = siapkan()
        try:
            h, sebab = dom(d, '/baru/index.html?cadangan=/cadangan-contoh.json'); n = len(RP.findall(h))
            if sebab: print(KALIMAT_SEBAB[sebab]); sys.exit(4 if sebab == JARINGAN else 2)
            ok = n > 0 and 'terkunci' not in body_kelas(h)
            print(('BERBUNYI ' if ok else 'DIAM!!   ') + 'kontrol 1 · mode cadangan (terbuka): pembaca DOM melihat %d angka rupiah' % n); kode = kode if ok else 3
        finally: shutil.rmtree(d, ignore_errors=True)
        for nama, skenario, rusak in KONTROL:
            c, sebab = jalankan(skenario, rusak)
            if sebab: print(KALIMAT_SEBAB[sebab] + ' (' + nama + ')'); sys.exit(4 if sebab == JARINGAN else 2)
            print(('BERBUNYI ' if c else 'DIAM!!   ') + nama + ' → ' + (c[0][:150] if c else '-'))
            if not c: kode = 3
        # kontrol 9 · jaringan: Firebase tidak termuat → keluaran WAJIB berkata GAGAL JARINGAN, bukan lulus & bukan gagal uji
        DISENGAJA = 'kontrol 9 memutus Firebase supaya keluarannya wajib berkata GAGAL JARINGAN'
        # putaran 33: index.html juga memuat SDK lebih awal (modulepreload). Memutus firebase-app.js di firebase.js saja membuat SDK tetap "lengkap"
        # menurut halaman (tergantung urutan unduhan) → TIDAK_JALAN, bukan GAGAL JARINGAN. Kini CDN mati sungguhan: ketiga modul, di firebase.js DAN preload.
        c, sebab = jalankan('tirai', [('js/data/firebase.js', SDK + m, 'http://127.0.0.1:9/' + m) for m in SDK_MODUL] +
                                     [('index.html', '<link rel="modulepreload" href="' + SDK + m + '">', '<link rel="modulepreload" href="http://127.0.0.1:9/' + m + '">') for m in SDK_MODUL])
        DISENGAJA = None
        ok = sebab == JARINGAN
        print(('BERBUNYI ' if ok else 'DIAM!!   ') + 'kontrol 9 · Firebase tidak termuat → ' + (KALIMAT_SEBAB.get(sebab, 'sebab: ' + str(sebab) + ' · cacat: ' + str(c[:1])))[:110]); kode = kode if ok else 3
        sys.exit(kode)
    kode = 0
    for skenario, judul in [('tirai', 'TIRAI'), ('ganti', 'GANTI ORANG'), ('isian', 'ISIAN LOKAL')]:
        c, sebab = jalankan(skenario)
        if sebab: print(judul + ' · ' + KALIMAT_SEBAB[sebab]); kode = max(kode, 4 if sebab == JARINGAN else 2); continue
        if c: print(judul + ' GAGAL UJI:'); [print('   ✗ ' + x) for x in c]; kode = max(kode, 2); continue
        print({'tirai': 'TIRAI LULUS: sebelum masuk — formulir Masuk tampil, 0 angka rupiah, 0 kartu, semua <main> kosong (penyimpanan lokal berisi titik kas contoh)',
               'ganti': 'GANTI ORANG LULUS: Keluar (lewat pil) dengan keranjang berisi → ditanya; Simpan dulu = tetap masuk; Kosongkan → akun lain mulai dari keranjang kosong; '
                        'keluar dari tab lain & akun nonaktif juga melupakan keranjang; dinonaktifkan saat tanpa internet dengan lembar akun terbuka → 0 rupiah, pil OWNER/nama, lembar akun & status jaringan tidak terlihat',
               'isian': 'ISIAN LOKAL LULUS: isian di tujuh layar (Beranda tanpa isian) → Keluar = SATU pertanyaan menyebut layarnya; Kembali = utuh; Kosongkan / akun lain / tab lain / nonaktif → '
                        'semua isian & draf lokal kosong; draf katalog harga di SERVER utuh, tidak disentuh'}[skenario])
    sys.exit(kode)
