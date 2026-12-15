// KARUNG BEKAS PER MEREK & UKURAN (owner 15 Des 2026) — tanpa DOM, tanpa Firestore; mesin beku tidak disentuh.
//
// Owner 15 Des (Apple Notes "Catatan sistem" + tangkapan Adukan hasil 50 kg, Kantong cuma "tanpa"): "Harus ada sesuai karung bekas
// setiap ukuran di buku dan nama mereknya." Keputusan owner 15 Des (AskUserQuestion):
//   · buku karung bekas DIPECAH per merek & ukuran: jenis 'karungbekas_<ukuran>kg_<merek>' di stokBahanLiteran (mesin beku hitungStokBahanLiteran menerima
//     jenis apa pun — buku baru lahir begitu catatan pertamanya ada);
//   · buku lama 'karungbekas' (tanpa catatan merek) = "Karung bekas campur", tetap bisa dijual / dipakai;
//   · Jual: kasir memilih merek & ukuran (tiap buku jadi tombol sendiri di rak);
//   · nilai per lembar BEDA untuk 25 kg & 50 kg (dua setelan owner; nilai lama dipakai keduanya sampai diubah) — campur ikut nilai 50 kg;
//   · karung bekas lahir dari karung yang dituang habis (di belakang wadah — wadah-bernama-logika) DAN dari adukan (karung pemasok yang dituang jadi bahan,
//     stok-adukan-logika), atas merek asal & ukuran karungnya; kantong hasil adukan 25 / 50 kg boleh karung bekas berukuran sama.
// Nama merek tampil diambil dari catatan buku itu sendiri (kolom merkKb / merkAsal); tanpa catatan → nama dari kuncinya.
import { hitungStokBahanLiteran } from '../mesin/beku.js';
import { ambilBahanLiteran, cacheMentah, ingatPerVersi } from '../data/toko.js';

export const KB_CAMPUR = 'karungbekas';
export const KB_AWALAN = 'karungbekas_';
export const KB_NILAI_BAWAAN = 1500;   // keputusan owner 15 Sep 2026 (= WB_KB_NILAI_BAWAAN) — angka kebijakan, diubah owner
const KB_RX = /^karungbekas_(\d{1,3})kg_([a-z0-9_]{1,40})$/;

/** Kunci merek untuk jenis buku: huruf kecil, selain huruf/angka jadi '_' (maks 40). */
export function kbKunciMerek(merk) {
  const s = String(merk || '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 40).replace(/_+$/g, '');
  return s || 'tanpa_merek';
}
/** Ukuran buku karung bekas dari berat karung asalnya: bulat kg (25 / 50 / …); kosong = 50. */
export const kbUkuranBaku = (u) => { const n = Math.round(Number(u) || 0); return n > 0 && n < 1000 ? n : 50; };
/** Jenis buku karung bekas untuk karung <merk> <ukuran> kg; tanpa merek = campur. */
export function kbJenis(merk, ukuran) { return String(merk || '').trim() ? KB_AWALAN + kbUkuranBaku(ukuran) + 'kg_' + kbKunciMerek(merk) : KB_CAMPUR; }
/** Jenis ini buku karung bekas (campur atau per merek)? */
export const kbAdalah = (j) => String(j || '') === KB_CAMPUR || KB_RX.test(String(j || ''));
/** Ukuran buku karung bekas (kg); campur / bukan karung bekas = null. */
export function kbUkuran(j) { const m = KB_RX.exec(String(j || '')); return m ? Number(m[1]) : null; }
/** Kelas nilai: ≤ 25 kg = 25, selain itu (juga campur) = 50. */
export const kbKelas = (j) => { const u = kbUkuran(j); return u !== null && u <= 25 ? 25 : 50; };
const kbJudul = (s) => String(s || '').split('_').filter(Boolean).map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');

/** { jenis: nama merek tampil } dari catatan buku karung bekas per merek (merkKb, lalu merkAsal) — diingat per versi data. */
function kbPetaNama() {
  return ingatPerVersi('kbPetaNama', () => { const out = {};
    // hanya nama yang kuncinya SAMA dengan kunci merek buku itu (karung adukan yang kembali ke buku ini membawa nama kolamnya sendiri — bukan nama merek buku)
    ambilBahanLiteran().forEach((d) => { const j = String(d.jenis || ''); const m0 = KB_RX.exec(j); if (!m0 || out[j]) return;
      const m = [d.merkKb, d.merkAsal].map((x) => String(x || '').trim()).find((x) => x && kbKunciMerek(x) === m0[2]); if (m) out[j] = m; });
    return out; });
}
/** Nama merek tampil satu buku karung bekas per merek ('' = campur / bukan). */
export function kbMerek(j) { const m = KB_RX.exec(String(j || '')); if (!m) return ''; return kbPetaNama()[String(j)] || kbJudul(m[2]); }
/** "Karung bekas campur" · "Karung bekas Merek Contoh 50 kg". */
export function kbLabel(j) {
  const s = String(j || ''); if (s === KB_CAMPUR) return 'Karung bekas campur'; const u = kbUkuran(s); if (u === null) return s;
  return 'Karung bekas ' + kbMerek(s) + ' ' + u + ' kg';
}
/** Semua buku karung bekas yang dikenal: campur + tiap buku per merek yang punya catatan. → [{ jenis, merk, ukuran, label, sisa, harga }] urut ukuran, merek. */
export function kbDaftar() {
  return ingatPerVersi('kbDaftar', () => {
    const st = hitungStokBahanLiteran(); const js = Object.keys(st).filter((j) => KB_RX.test(j));
    const out = [{ jenis: KB_CAMPUR, merk: '', ukuran: null, label: kbLabel(KB_CAMPUR), sisa: Math.round(Number((st[KB_CAMPUR] || {}).sisaPcs) || 0), harga: Math.round(Number((st[KB_CAMPUR] || {}).hargaPerPcs) || 0) }];
    js.map((j) => ({ jenis: j, merk: kbMerek(j), ukuran: kbUkuran(j), label: kbLabel(j), sisa: Math.round(Number(st[j].sisaPcs) || 0), harga: Math.round(Number(st[j].hargaPerPcs) || 0) }))
      .sort((a, b) => a.ukuran - b.ukuran || a.merk.localeCompare(b.merk)).forEach((x) => out.push(x));
    return out;
  });
}
/** Setelan nilai per lembar (aturanToko/karungBekas): 50 kg & campur = nilaiLembar, 25 kg = nilaiLembar25 (kosong → nilai 50 kg). */
export function kbSetelan() {
  const a = cacheMentah('aturan').find((d) => String(d.id) === 'karungBekas') || null;
  const n50 = a ? Math.round(Number(a.nilaiLembar)) : NaN; const d50 = isFinite(n50) && n50 > 0; const v50 = d50 ? n50 : KB_NILAI_BAWAAN;
  const n25 = a ? Math.round(Number(a.nilaiLembar25)) : NaN; const d25 = isFinite(n25) && n25 > 0;
  return { 50: v50, 25: d25 ? n25 : v50, diatur50: d50, diatur25: d25, dok: a };
}
/** Nilai setelan untuk satu buku karung bekas (menurut kelas ukurannya). */
export const kbNilaiSetelan = (j) => kbSetelan()[kbKelas(j)];
