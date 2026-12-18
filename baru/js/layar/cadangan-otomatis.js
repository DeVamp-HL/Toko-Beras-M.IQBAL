// PENJALAN CADANGAN OTOMATIS (owner 18 Des 2026). Aplikasi owner di Chrome Mac menulis berkas cadangan SENDIRI ke folder yang dipilih owner sekali
// (File System Access API: showDirectoryPicker mode readwrite; handle disimpan di IndexedDB perangkat ini; izin "Izinkan setiap kunjungan", Chrome 122+).
// Keputusan rancangan (owner 18 Des 2026): BUKAN fungsi server ke Google Drive (akun layanan tanpa kuota My Drive; OAuth = kunci rahasia) dan BUKAN fungsi server
// yang menyusun berkas sendiri (bentuknya bisa melenceng). Isi berkas = jalur YANG SAMA dengan tombol Unduh (arsip-audit-panel aaIsiCadangan).
// Pemakai: tugas terjadwal "Laporan Senin" membaca _privat/backup-batch-miqbal-*.json terbaru lalu audit.py — awalan nama tetap (sistem-logika ssNamaCadanganOtomatis).
// Aturan (semuanya di sistem-logika, di sini hanya menjalankan): kapan perlu (ssPerluCadanganOtomatis: tiap hari jam setelan, tab yang tertutup menyusul saat
// dibuka), nama berkas, pembersihan HANYA berkas -otomatis (ssBuangOtomatis), catatan cadanganCatatan jenis 'otomatis' (susunCatatCadangan) — gagal pun dicatat.
// Tidak menulis apa pun bila: bukan owner, peramban tanpa showDirectoryPicker (Safari, iPhone, tablet), sedang membaca berkas cadangan, data belum lengkap,
// saklar MATI, folder belum dipilih di perangkat ini. Izin folder hilang = catatan ok:false + pengingat lonceng owner; requestPermission HANYA dari ketukan owner.
import { ssAtur, ssPerluCadanganOtomatis, ssBuangOtomatis, susunCatatCadangan } from './sistem-logika.js';
import { aaIsiCadangan } from './arsip-audit-panel.js';
import { cacheMentah, sumberData } from '../data/toko.js';

export const CO_TIAP_MS = 15 * 60 * 1000;   // periksa tiap ±15 menit (+ saat tab kembali terlihat)
export const CO_MULAI_DETIK = [30, 120, 300];   // sesudah aplikasi dibuka: data toko butuh waktu lengkap — dicoba beberapa kali dulu
/** Peramban ini bisa menulis ke folder? (Chrome/Edge desktop; Safari & iOS tidak punya showDirectoryPicker) */
export const coAdaApi = (w) => !!w && typeof w.showDirectoryPicker === 'function';
/** Ukuran UTF-8 teks (byte) — sama dengan Blob.size tombol Unduh, tanpa butuh Blob. */
export const coBytes = (teks) => unescape(encodeURIComponent(String(teks))).length;
/** Sebab TIDAK menulis, kalimat untuk layar; '' = boleh lanjut ke pemeriksaan jadwal. */
export function coHalang(x) {
  if (!x.akun || x.akun.jenis !== 'owner') return 'Hanya akun owner yang menulis cadangan otomatis';
  if (!x.api) return 'Peramban ini tidak bisa menulis ke folder (perlu Chrome di Mac — Safari, iPhone & tablet tidak bisa). Pakai tombol Unduh di bawah.';
  if (x.sumber !== 'firestore') return 'Sedang membaca berkas cadangan, bukan data toko — cadangan otomatis tidak berjalan';
  if (!x.atur || x.atur.otomatis !== true) return 'Saklar cadangan otomatis MATI';
  if (!x.folder) return 'Folder cadangan belum dipilih di perangkat ini';
  if (!x.lengkap) return 'Menunggu data toko selesai dimuat';
  return '';
}

// ---- simpanan handle folder di IndexedDB (handle tidak bisa disimpan di localStorage) ----
const CO_DB = 'miqbal-cadangan-otomatis', CO_TOKO = 'folder', CO_KUNCI = 'folder';
function coIdb(mode, f) {
  return new Promise((res, rej) => { let r; try { r = indexedDB.open(CO_DB, 1); } catch (e) { rej(e); return; }
    r.onupgradeneeded = () => { r.result.createObjectStore(CO_TOKO); }; r.onerror = () => rej(r.error);
    r.onsuccess = () => { const db = r.result; let q; try { const tx = db.transaction(CO_TOKO, mode); q = f(tx.objectStore(CO_TOKO));
      tx.oncomplete = () => { db.close(); res(q ? q.result : undefined); }; tx.onerror = () => { db.close(); rej(tx.error); }; } catch (e) { db.close(); rej(e); } }; });
}
export const coFolderIdb = { ambil: () => coIdb('readonly', (s) => s.get(CO_KUNCI)).then((x) => x || null), simpan: (h) => coIdb('readwrite', (s) => s.put(h, CO_KUNCI)), lupakan: () => coIdb('readwrite', (s) => s.delete(CO_KUNCI)) };

/** Pasang penjalan. o = { akun(), lengkap(), kini(), waktu(), perangkat(), opsi (bacaLog, hemat — untuk aaIsiCadangan), tulis(kiriman) → Promise,
 *  segarkan() (gambar ulang layar), w (window; bawaan globalThis), folder (bawaan coFolderIdb), jam (bawaan setInterval/setTimeout; false = tanpa jadwal — uji) }.
 *  → { periksa(sebab, paksa), keadaan(), pilihFolder(), mintaIzin(), lupakan() } */
export function pasangCadanganOtomatis(o) {
  const w = o.w || (typeof window !== 'undefined' ? window : globalThis); const F = o.folder || coFolderIdb; const api = coAdaApi(w);
  const K = { api, folder: null, folderNama: '', izin: '', jalan: false, halang: '', pesan: '', pesanAwas: false, dimuat: false };
  // layar digambar ulang hanya bila keadaan yang tampil BERUBAH (pemeriksaan 15 menit yang tidak mengubah apa pun tidak menggambar ulang Menu)
  let _terakhir = ''; const segar = () => { const k = JSON.stringify([K.folderNama, !!K.folder, K.izin, K.jalan, K.halang, K.pesan, K.pesanAwas]); if (k === _terakhir) return; _terakhir = k;
    try { if (o.segarkan) o.segarkan(); } catch (e) { /* layar belum siap */ } };
  const salah = (e) => String((e && (e.message || e.name)) || e);
  async function muatFolder() { if (K.dimuat || !api) return; K.dimuat = true;
    try { const h = await F.ambil(); K.folder = h || null; K.folderNama = h ? String(h.name || '') : ''; } catch (e) { K.folder = null; K.pesan = 'Folder yang tersimpan tidak terbaca: ' + salah(e); K.pesanAwas = true; } }
  async function bacaIzin() { if (!K.folder) { K.izin = ''; return K.izin; } try { K.izin = await K.folder.queryPermission({ mode: 'readwrite' }); } catch (e) { K.izin = 'galat'; } return K.izin; }
  const catat = (b, bytes, gagal) => o.tulis(susunCatatCadangan(b, bytes, o.waktu(), o.perangkat(), 'otomatis', gagal));
  async function tulisBerkas(akun, atur, P) {
    K.pesan = 'Menyiapkan cadangan otomatis (log 30 hari dibaca dari server)…'; K.pesanAwas = false; segar();
    const { b, teks } = await aaIsiCadangan(o.kini(), o.opsi || {}, akun, 'otomatis');
    try { const fh = await K.folder.getFileHandle(b.nama, { create: true }); const t = await fh.createWritable(); await t.write(teks); await t.close(); }
    catch (e) { const alasan = 'Menulis berkas ke folder ditolak peramban (' + salah(e) + ')'; K.pesan = alasan; K.pesanAwas = true; if (!P.sudahGagal) await catat(b, 0, alasan); return; }
    const bytes = coBytes(teks); let catatanBuang = '';
    try { const nama = []; for await (const [n, x] of K.folder.entries()) { if (x && x.kind === 'file') nama.push(n); }
      const buang = ssBuangOtomatis(nama, atur.simpanOtomatis); let nOk = 0; for (const n of buang) { try { await K.folder.removeEntry(n); nOk += 1; } catch (e) { /* disebut di bawah */ } }
      if (nOk) catatanBuang = ' · ' + nOk + ' berkas otomatis lama dihapus (disimpan ' + atur.simpanOtomatis + ' terakhir)'; if (nOk < buang.length) catatanBuang += ' · ' + (buang.length - nOk) + ' berkas lama gagal dihapus'; }
    catch (e) { catatanBuang = ' · pembersihan berkas lama gagal (' + salah(e) + ')'; }
    const x = await catat(b, bytes); K.pesan = 'Tertulis ' + b.nama + catatanBuang + (x && x.gagal ? ' — TAPI catatannya ditolak server: ' + x.pesan : ''); K.pesanAwas = !!(x && x.gagal) || /gagal/.test(catatanBuang);
  }
  /** Satu pemeriksaan. paksa = ketukan owner "tulis sekarang" (jadwal diabaikan; gerbang lain tetap). */
  async function periksa(sebab, paksa) {
    if (K.jalan) return; K.jalan = true;
    try {
      await muatFolder(); const akun = o.akun ? o.akun() : null; const atur = ssAtur('cadangan');
      K.halang = coHalang({ akun, api, sumber: sumberData().jenis, atur: paksa ? Object.assign({}, atur, { otomatis: true }) : atur, folder: K.folder, lengkap: o.lengkap ? o.lengkap() : true });
      if (K.halang) return;
      const P = ssPerluCadanganOtomatis(o.kini(), cacheMentah('cadangan'), Object.assign({}, atur, { otomatis: true }), o.perangkat());
      if (!P.perlu && !paksa) { K.pesan = P.alasan; K.pesanAwas = false; await bacaIzin(); return; }
      if (await bacaIzin() !== 'granted') {
        const alasan = 'Izin folder cadangan hilang (' + (K.izin || 'tidak terbaca') + ') — ketuk "Perbarui izin" di Cadangan & simpanan';
        K.pesan = alasan; K.pesanAwas = true; if (!P.sudahGagal) await catat({ nama: '', isi: {} }, 0, alasan); return; }
      await tulisBerkas(akun, atur, P);
    } catch (e) { K.pesan = 'Cadangan otomatis galat: ' + salah(e); K.pesanAwas = true; console.error('cadangan otomatis', sebab, e); }
    finally { K.jalan = false; segar(); }
  }
  /** Ketukan owner: pilih folder (mis. _privat/). Izin baca-tulis diminta di ketukan yang sama. */
  async function pilihFolder() {
    if (!api) return { tolak: 'Peramban ini tidak bisa memilih folder — buka /baru/ di Chrome di Mac' };
    let h; try { h = await w.showDirectoryPicker({ id: 'cadangan-miqbal', mode: 'readwrite' }); } catch (e) { return e && e.name === 'AbortError' ? { batal: true } : { tolak: 'Folder tidak bisa dipilih: ' + salah(e) }; }
    try { await F.simpan(h); } catch (e) { return { tolak: 'Folder terpilih, tetapi tidak bisa diingat di perangkat ini (' + salah(e) + ') — coba lagi' }; }
    K.folder = h; K.folderNama = String(h.name || ''); K.dimuat = true;
    if (await bacaIzin() !== 'granted') { try { K.izin = await h.requestPermission({ mode: 'readwrite' }); } catch (e) { K.izin = 'galat'; } }
    segar(); periksa('folder dipilih'); return { ok: true, nama: K.folderNama, izin: K.izin };
  }
  /** Ketukan owner: minta ulang izin folder yang sudah dipilih (Chrome menawarkan "Izinkan setiap kunjungan"). */
  async function mintaIzin() {
    await muatFolder(); if (!K.folder) return { tolak: 'Pilih folder dulu' };
    try { K.izin = await K.folder.requestPermission({ mode: 'readwrite' }); } catch (e) { K.izin = 'galat'; return { tolak: 'Izin tidak bisa diminta: ' + salah(e) }; }
    segar(); if (K.izin === 'granted') periksa('izin diperbarui'); return { ok: K.izin === 'granted', izin: K.izin };
  }
  async function lupakan() { try { await F.lupakan(); } catch (e) { /* tetap dilupakan di memori */ } K.folder = null; K.folderNama = ''; K.izin = ''; segar(); return { ok: true }; }
  if (o.jam !== false && api) {
    const jam = o.jam || { setInterval: (f, ms) => setInterval(f, ms), setTimeout: (f, ms) => setTimeout(f, ms) };
    CO_MULAI_DETIK.forEach((d) => jam.setTimeout(() => periksa('aplikasi dibuka'), d * 1000)); jam.setInterval(() => periksa('jadwal 15 menit'), CO_TIAP_MS);
    try { document.addEventListener('visibilitychange', () => { if (!document.hidden) periksa('tab terlihat lagi'); }); } catch (e) { /* tanpa dokumen (uji) */ }
  }
  return { periksa, pilihFolder, mintaIzin, lupakan, keadaan: () => Object.assign({}, K) };
}
