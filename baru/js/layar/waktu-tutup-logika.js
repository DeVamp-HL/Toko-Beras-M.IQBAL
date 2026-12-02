// WAKTU TUTUP HARI & PATOKAN KAS — pembantu bersama (paket A, perburuan bug 2 Des 2026). Logika tanpa DOM; nama berawalan wt (bundel uji jsc satu lingkup).
//
// MODUL DAUN: impor HANYA ../data/toko.js, ../inti/format.js dan ../mesin/pembantu.js (baca saja) — TIDAK PERNAH ./*-logika.js. uang-logika, laci-logika,
// jurnal-logika, kas-rekening-logika (dan penyusun koreksi berikutnya) mengimpor modul ini; impor balik = impor melingkar, dan di peramban alias `const`
// ke modul yang belum dievaluasi melempar ReferenceError saat modul dimuat (aplikasi gagal terbuka di semua perangkat). Dijaga periksa_impor.py (daftar DAUN).
// Modul ini ikut MODUL_DATA bundel jsc, yang tidak memuat format.js — karena itu TIDAK ADA panggilan fungsi impor di tingkat atas modul.
//
// Satu jawaban untuk pertanyaan yang dulu dijawab beberapa rumus:
//  · kapan sebuah penutupan SEBENARNYA terjadi — tutup sebelum jam 12 siang menutup hari kemarin (aturan tanggalTutupAktif, format.js), jadi tutup 28 Nov
//    '00:30' terjadi 29 Nov 00:30. Waktu sebenarnya dibaca dari tanggal + jam dokumen, BUKAN diubahPada (dicap ulang tiap tulis);
//  · berapa selisih laci SATU MALAM — tutup ulang menambah selisih baru terhadap patokan tutup pertama, jadi selisih malam = selisih dokumen + selisih tiap
//    entri riwayatnya (dibaca laba, alarm selisih laci, buku kas harian & jurnal);
//  · jam patokan kas DIPASANG — dipasangPada (bila ditulis) atau diubahPada, hanya bila dipasang pada hari tanggalnya sendiri.
import { JAM_BATAS_TUTUP, hariIniIso, jamKini } from '../inti/format.js';

const wtIsoSah = (t) => /^\d{4}-\d\d-\d\d$/.test(String(t || ''));
/** Jam 'HH:MM' dari teks jam (detik dibuang); bukan jam = ''. */
const wtJamSah = (j) => { const s = String(j === undefined || j === null ? '' : j).slice(0, 5); return /^\d\d:\d\d$/.test(s) ? s : ''; };
const wtBesok = (iso) => { const d = new Date(String(iso) + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + 1); return d.toISOString().slice(0, 10); };
const wtAngka = (v) => (v === null || v === undefined || v === '' || typeof v === 'boolean' || !isFinite(Number(v)) ? null : Number(v));

/**
 * Waktu kalender SEBENARNYA sebuah penutupan bertanggal `tanggal` jam `jam` → 'YYYY-MM-DD HH:MM'. Jam sebelum JAM_BATAS_TUTUP (12 siang) = dini hari
 * kalender BERIKUTNYA (tutup lewat tengah malam menutup hari kemarin); jam kosong = tanggal itu 23:59.
 */
export function wtSaatTutup(tanggal, jam) {
  const j = wtJamSah(jam); if (!j) return String(tanggal || '') + ' 23:59';
  return (Number(j.slice(0, 2)) < JAM_BATAS_TUTUP && wtIsoSah(tanggal) ? wtBesok(tanggal) : String(tanggal)) + ' ' + j;
}
/** Waktu sebuah catatan (nota, uang keluar, …) bertanggal `tanggal` jam `jam` → 'YYYY-MM-DD HH:MM'; jam kosong = paling awal hari itu ('YYYY-MM-DD '). */
export function wtSaatCatatan(tanggal, jam) { return String(tanggal || '') + ' ' + wtJamSah(jam); }

/** Selisih laci satu catatan tutup (dokumen tutupHari atau satu entri riwayatnya): selisihLaci bila angka, selain itu selisih (dokumen sistem lama), selain itu null. */
export function wtSelisih(x) {
  if (!x || typeof x !== 'object') return null; const a = wtAngka(x.selisihLaci);
  return a !== null ? a : wtAngka(x.selisih);
}
/**
 * Selisih laci SATU MALAM = Σ selisih entri riwayat tutup ulang + selisih dokumen (tutup ulang membandingkan hitungan baru dengan patokan tutup sebelumnya,
 * jadi tiap selisih sudah masuk kas sendiri-sendiri). null bila tidak ada satu pun angka (selisih tidak bisa ditanya — bukan pas).
 */
export function wtSelisihMalam(dok) {
  if (!dok || typeof dok !== 'object') return null; let n = null;
  (Array.isArray(dok.riwayat) ? dok.riwayat : []).concat([dok]).forEach((x) => { const s = wtSelisih(x); if (s !== null) n = (n === null ? 0 : n) + s; });
  return n;
}

// owner 26 Nov 2026 ("tambal 31 Des"): jam patokan DIPASANG. Biasanya = diubahPada; titik yang dikembalikan saat Batalkan tutup buku membawa diubahPada BARU
// (supaya HP lain mengambilnya — ambilTitikKas memilih diubahPada terbaru) dan jam pasang aslinya di dipasangPada, jadi catatan susulannya tidak hilang.
/** Cap waktu patokan kas dipasang: dipasangPada bila ada, selain itu diubahPada ('' bila tidak ada). */
export function wtPasangDari(t) { return String((t && (t.dipasangPada || t.diubahPada)) || ''); }
/** Jam patokan dipasang (HH:MM setempat) bila dipasang pada hari tanggalnya sendiri; selain itu '' (tidak ada catatan susulan). */
export function wtJamPasang(t) {
  const p = wtPasangDari(t); const d = p ? new Date(p) : null;
  return d && isFinite(d.getTime()) && hariIniIso(d) === t.tanggal ? jamKini(d) : '';
}
