// TARIK HARGA ACUAN BERAS (paket Banding pemasok, owner 26 Nov 2026: "Ketik manual + coba tarik otomatis"). Murni: tanpa Firebase, tanpa jaringan — diuji di
// jsc oleh alat-uji/uji_banding_pemasok.py. Dipakai functions/index.js (tarikAcuan, terjadwal tiap Jumat pagi WIB).
//
// Alamat & parameter dibaca dari kode halaman publik Panel Harga Bapanas (panelharga.badanpangan.go.id, berkas main.js: apiURL +
// "/front/harga-pangan-informasi", GET tanpa login). BENTUK JAWABAN TERLIHAT 26 Nov 2026 (percobaan pertama sempat tidak dijawab 25 detik, percobaan kedua 2 detik):
//   { status: 'success', message, data: [{ id, name: 'Beras Premium', satuan: 'Rp./Kg', today: 16070, yesterday: 16199, yesterday_date: '25-11-2026', gap, … }], request_data }
//   level_harga_id 1 = 'Beras Medium/Premium Penggilingan' (PRODUSEN, terbukti dari namanya) · 3 = 'Beras Premium/Medium' + 'Beras SPHP' + 'Beras Medium Non SPHP'
//   (KONSUMEN / eceran — besarnya sama dengan harga eceran yang dikutip berita) · 2 = 'Beras Premium/Medium' bernilai 0 hari itu (diduga pedagang besar: TEBAKAN).
// `today` = harga HARI INI (belum final — tidak dipakai, lihat di bawah); `yesterday` + `yesterday_date` = hari kemarin. Nilai 0 = belum ada data hari itu.
// Owner 16 Des 2026 (selidik harga acuan selalu gagal): harga beras `today` masih 0 sampai pagi (±00.30 WIB), lalu jam 05.06 WIB `today` baru sebagian pasar —
// SEMUA jenis eceran ±8 % di bawah kemarin (premium 14.900 vs 16.269). Keputusan owner 16 Des "selalu kemarin": bentuk Panel Harga (today/yesterday) SELALU
// memakai `yesterday` (hari penuh yang sudah final) DENGAN TANGGAL `yesterday_date`; `today` diabaikan. Tanpa yesterday_date terbaca / kemarin 0 = dilewati
// (tanggal tidak ditebak, bukan Rp0).
// SALINAN PERSIS di baru/js/layar/acuan-bapanas-logika.js (tombol "Tarik sekarang" dari perangkat owner — server Google tidak tersambung ke Bapanas);
// alat-uji/uji_banding_pemasok.py membandingkan keduanya atas contoh yang sama.
// Pembacanya tetap menyisir seluruh JSON (bentuk bisa berubah): objek bernama "beras premium" / "beras medium" (bukan SPHP / Bulog) + angka harga 1.000–100.000.
// Hasil yang tidak dikenali = status 'gagal' + potongan jawaban (data publik) supaya bisa dibetulkan, BUKAN angka karangan.
'use strict';

const ACUAN_SUMBER = 'Panel Harga Bapanas';
const ACUAN_ALAMAT = 'https://api-panelhargav2.badanpangan.go.id/api/front/harga-pangan-informasi';
const ACUAN_LEVEL = [{ id: 3, tingkat: 'eceran', tebak: false }, { id: 1, tingkat: 'produsen', tebak: false }, { id: 2, tingkat: 'grosir', tebak: true }];   // 1 & 3 terbukti 26 Nov 2026; 2 = tebakan
const ACUAN_MAKS = 12;
const HARGA_MIN = 1000, HARGA_MAKS = 100000;

const bersih = (v) => String(v === undefined || v === null ? '' : v).replace(/\s+/g, ' ').trim();
const KUNCI_NAMA = /^(nama|name|komoditas|commodity|nama_komoditas|komoditas_nama|label|title)$/i;
const KUNCI_HARGA = /(harga|price|rata|today|geomean|nilai|value)/i;
const KUNCI_KEMARIN = /(yesterday|kemarin|lalu|prev|before|gap)/i;   // angka & tanggal KEMARIN / selisih — bukan harga hari ini
const KUNCI_TANGGAL = /(tanggal|date|periode|period)/i;
const KUNCI_WILAYAH = /(provinsi|province|wilayah|region|kota|city)/i;
/** '2026-11-27', '27/11/2026', '27-11-2026' → '2026-11-27'; selain itu ''. */
function isoDari(v) {
  const t = bersih(v); let m = /^(\d{4})-(\d{2})-(\d{2})/.exec(t); if (m) return m[1] + '-' + m[2] + '-' + m[3];
  m = /^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$/.exec(t); if (m) return m[3] + '-' + String(m[2]).padStart(2, '0') + '-' + String(m[1]).padStart(2, '0');
  return '';
}
/** Angka harga dari nilai mentah: 13100 / "13100" / "13.100" / "Rp 13.100" / 13100.45 → rupiah bulat; di luar 1.000–100.000 → null. */
function angkaHarga(v) {
  if (typeof v === 'number') { const n = Math.round(v); return n >= HARGA_MIN && n <= HARGA_MAKS ? n : null; }
  const t = bersih(v).replace(/rp/i, '').replace(/\s/g, ''); if (!t) return null;
  const n = /^\d{1,3}(\.\d{3})+(,\d+)?$/.test(t) ? Number(t.replace(/\./g, '').replace(',', '.')) : /^\d+([.,]\d+)?$/.test(t) ? Number(t.replace(',', '.')) : NaN;
  const b = Math.round(n); return isFinite(n) && b >= HARGA_MIN && b <= HARGA_MAKS ? b : null;
}
/**
 * Sisir satu jawaban JSON → [{ nama, mutu, tingkat, tebakTingkat, hargaPerKg, tanggal, wilayah }] (paling banyak ACUAN_MAKS, satu per mutu × wilayah).
 * tingkat = tingkat yang diminta (tebakan); tanggalCadangan = tanggal tarik (WIB) bila jawaban tidak menyebut tanggal.
 */
function sisirHarga(json, tingkat, tanggalCadangan, tebak) {
  const out = []; const ada = {}; let langkah = 0;
  const jalan = (o, wilayahInduk) => {
    if (langkah++ > 20000 || out.length >= ACUAN_MAKS || o === null || typeof o !== 'object') return;
    if (Array.isArray(o)) { o.forEach((x) => jalan(x, wilayahInduk)); return; }
    const kunci = Object.keys(o); let nama = '', harga = null, tanggal = '', wilayah = wilayahInduk;
    kunci.forEach((k) => { const v = o[k];
      if (!nama && KUNCI_NAMA.test(k) && typeof v === 'string') nama = bersih(v);
      if (!tanggal && KUNCI_TANGGAL.test(k) && !KUNCI_KEMARIN.test(k) && (typeof v === 'string')) tanggal = isoDari(v);
      if (KUNCI_WILAYAH.test(k) && typeof v === 'string' && bersih(v)) wilayah = bersih(v).slice(0, 60); });
    const m = /beras\s+(premium|medium)/i.exec(nama);
    const panel = 'today' in o || 'yesterday' in o;   // bentuk Panel Harga (terbukti 26 Nov 2026)
    if (m && !/sphp|bulog/i.test(nama)) { if (panel && isoDari(o.yesterday_date)) { harga = angkaHarga(o.yesterday); if (harga !== null) tanggal = isoDari(o.yesterday_date); }   // owner 16 Des: selalu kemarin
      kunci.forEach((k) => { if (harga === null && !panel && KUNCI_HARGA.test(k) && !KUNCI_TANGGAL.test(k) && !KUNCI_KEMARIN.test(k)) harga = angkaHarga(o[k]); });
      const mutu = m[1].toLowerCase(); const w = wilayah || 'nasional'; const id = mutu + '|' + w.toLowerCase();
      if (harga !== null && !ada[id]) { ada[id] = true; out.push({ nama: nama.slice(0, 60), mutu, tingkat, tebakTingkat: tebak !== false, hargaPerKg: harga, tanggal: tanggal || tanggalCadangan, wilayah: w }); } }
    kunci.forEach((k) => { const v = o[k]; if (v && typeof v === 'object') jalan(v, wilayah); });
  };
  jalan(json, '');
  return out;
}
/** Dokumen aturanToko/acuanTarik dari hasil tiap permintaan [{ tingkat, json | galat }]. */
function dokTarik(hasil, kini) {
  const pada = (kini || new Date()).toISOString(); const tanggal = new Date((kini || new Date()).getTime() + 7 * 3600000).toISOString().slice(0, 10);   // tanggal WIB
  const harga = []; const pesan = []; let contoh = '';
  (hasil || []).forEach((h) => { if (h.galat) { pesan.push(h.tingkat + ': ' + bersih(h.galat).slice(0, 120)); return; }
    const x = sisirHarga(h.json, h.tingkat, tanggal, h.tebak); if (!x.length) { pesan.push(h.tingkat + ': jawaban tidak memuat harga beras premium / medium yang dikenali'); if (!contoh) contoh = bersih(JSON.stringify(h.json)).slice(0, 400); }
    x.forEach((y) => { if (harga.length < ACUAN_MAKS) harga.push(y); }); });
  return { id: 'acuanTarik', pada, tanggal, sumber: ACUAN_SUMBER, alamat: ACUAN_ALAMAT, status: harga.length ? 'ok' : 'gagal', pesan: pesan.join(' · ').slice(0, 300), harga, contoh };
}
/**
 * Owner 16 Des 2026: tarik SERVER (Jumat 06.00) yang GAGAL tidak menimpa hasil OK yang sudah ada — mis. hasil tombol "Tarik sekarang" dari perangkat owner, karena
 * server Google tidak tersambung ke Bapanas. Gagalnya cukup dicatat di kolom serverGagal (layar menyebutnya). → { ganti: dokumen penuh } | { gabung: kolom }.
 */
function putusTulisTarik(d, lama) {
  if (d && d.status !== 'ok' && lama && lama.status === 'ok' && Array.isArray(lama.harga) && lama.harga.length)
    return { gabung: { serverGagal: { pada: String(d.pada || ''), tanggal: String(d.tanggal || ''), pesan: bersih(d.pesan).slice(0, 300) } } };
  return { ganti: d };
}
module.exports = { ACUAN_SUMBER, ACUAN_ALAMAT, ACUAN_LEVEL, ACUAN_MAKS, sisirHarga, dokTarik, angkaHarga, isoDari, putusTulisTarik };
