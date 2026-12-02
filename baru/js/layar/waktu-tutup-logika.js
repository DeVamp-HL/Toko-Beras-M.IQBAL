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
//  · jam patokan kas DIPASANG — dipasangPada (bila ditulis) atau diubahPada, hanya bila dipasang pada hari tanggalnya sendiri;
//  · jam berapa sebuah baris gerakan kas DICATAT (wtJamGerak) — baris mesin beku banyak yang tanpa jam (bongkar & belanja beras, uang keluar, biaya bulanan &
//    gaji, beli kantong/bahan); jamnya dibaca dari dokumen asalnya, jadi catatan susulan, uang laci sesudah hitungan tablet dan serah laci memakai SATU jawaban.
import { ambilPengeluaranHarian, ambilSemuaBatch, ambilBahanKemasan, ambilBahanLiteran, ambilBiayaBulanan, ambilSlipUpah, ingatPerVersi } from '../data/toko.js';
import { JAM_BATAS_TUTUP, hariIniIso, jamKini } from '../inti/format.js';
import { POS_BIAYA_BULANAN, namaBulanPanjang } from '../mesin/pembantu.js';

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
const WT_TEMPAT = ['laci', 'brankas', 'rekening', 'amplop'];
/**
 * paket A (UK-3): patokan kas (pengaturan/titikKas) yang DIKOREKSI — batal / pulih catatan uang, uang kembali & potongan pemasok: salinan `t` ber-id titikKas
 * yang MEMBAWA jam pasang aslinya, dipasangPada = t.dipasangPada || t.diubahPada, ditulis eksplisit. Tiap tulis mencap ulang diubahPada (akses.js
 * beriAtribusiAkun); tanpa dipasangPada jam pasang ikut bergeser ke jam koreksi dan catatan susulan patokan itu hilang dari laci seharusnya. diubahPada tetap
 * maju 1 milidetik supaya dokumen menang atas salinan perangkat (ambilTitikKas memilih yang terbaru). ubah = { laci, brankas, rekening, amplop } (tambahan).
 * Patokan BARU (tutup hari, Catat isi) tidak lewat sini: jam pasangnya = saat ditulis.
 */
export function wtTitikKoreksi(t, ubah) {
  const T = t || {}; const pasang = wtPasangDari(T); const ms = Date.parse(String(T.diubahPada || ''));
  const baru = Object.assign({}, T, { id: 'titikKas' }, pasang ? { dipasangPada: pasang } : {}, T.diubahPada ? { diubahPada: isFinite(ms) ? new Date(ms + 1).toISOString() : T.diubahPada } : {});
  WT_TEMPAT.forEach((k) => { const n = Number((ubah || {})[k]) || 0; if (n) baru[k] = (Number(T[k]) || 0) + n; });
  return baru;
}

// ---------- jam baris gerakan kas (paket A · UK-4, UK-5, TH-2) ----------
/** Peta sumber jam (diingat per versi cache): per id dokumen asal, per pos tagihan bulanan (bulan|pos & nama bulan|label), per slip upah (tanggal|kunci). */
function wtPetaJam() {
  return ingatPerVersi('wtPetaJam', () => {
    const id = {}; const isi = (x, sumber) => { if (!x || x.id === undefined || x.id === null || x.id === '') return; const k = String(x.id); const j = wtJamSah(x.jam); if (j && !id[k]) id[k] = { jam: j, sumber }; };
    (ambilPengeluaranHarian() || []).forEach((h) => isi(h, 'lama'));
    (ambilSemuaBatch() || []).forEach((b) => isi(b, 'baru')); (ambilBahanKemasan() || []).forEach((b) => isi(b, 'baru')); (ambilBahanLiteran() || []).forEach((b) => isi(b, 'baru'));
    // tagihan bulanan: baris mesin ber-id 0 berlabel "<label pos> — biaya <Bulan Tahun>"; jamBayarPos ditulis sejak 23 Nov 2026 (Uang › Tagihan)
    const posBulan = {}; const posLabel = {};
    (ambilBiayaBulanan() || []).forEach((b) => { const jp = (b && b.jamBayarPos) || {}; Object.keys(jp).forEach((k) => { const j = wtJamSah(jp[k]); if (!j || !b.bulan) return; posBulan[String(b.bulan) + '|' + k] = j;
      const P = POS_BIAYA_BULANAN.find((q) => q.kunci === k); if (P) posLabel[namaBulanPanjang(String(b.bulan) + '-01') + '|' + P.label] = j; }); });
    // gaji: baris mesin berlabel PERSIS "Gaji " + kunci baris (= slip.kunci; kunci pembayaran kedua hari itu berakhiran " · HH:MM", paket B · UP-1)
    const slip = {}; (ambilSlipUpah() || []).forEach((s) => { const j = wtJamSah(s && s.jam); if (j && s.kunci && s.tanggal) slip[String(s.tanggal) + '|' + String(s.kunci)] = j; });
    return { id, posBulan, posLabel, slip };
  });
}
/**
 * Jam DICATAT satu baris gerakan kas → fungsi (r) → { jam: 'HH:MM' | '', sumber: 'lama' | 'baru' | '' }. Urutan: r.jam (penjualan, bon, kasbon, modal, utang,
 * retur) · jam dokumen asal per id (uang keluar = 'lama'; kedatangan, beli kantong & bahan = 'baru') · baris biaya bulanan id 0: tagihan dari jamBayarPos,
 * gaji dari slip upah berkunci sama ('baru') · cap waktu id (Date.now saat ditulis) bila hari setempatnya = tanggal baris ('baru') · '' (tidak diketahui —
 * dianggap SEBELUM, tidak ditebak). Juga menerima kejadian jurnal biaya bulanan { t, id: 'bb|bulan|pos' } (pos 'gaji:' + kunci → slip berkunci itu).
 * 'baru' = sumber yang baru dibaca sejak paket ini; penutupan yang ditulis sebelum paket ini belum memakainya (tutupHari.aturanSusulan, waktu-tutup K11).
 */
export function wtJamGerak() {
  const P = wtPetaJam(); const kosong = { jam: '', sumber: '' };
  return (r) => {
    if (!r) return kosong; const j0 = wtJamSah(r.jam); if (j0) return { jam: j0, sumber: 'lama' };
    const sid = r.id === undefined || r.id === null ? '' : String(r.id);
    const bb = sid.match(/^bb\|(\d{4}-\d\d)\|(.+)$/);
    if (bb) { const j = bb[2].indexOf('gaji:') === 0 ? P.slip[String(r.t) + '|' + bb[2].slice(5)] : P.posBulan[bb[1] + '|' + bb[2]]; return j ? { jam: j, sumber: 'baru' } : kosong; }
    if (r.id && P.id[sid]) return P.id[sid];
    if (!r.id) { const m = String(r.label || '').match(/^(.*?)(?: \(kotor.*)? — biaya (.+)$/);
      if (m) { const j = m[1].indexOf('Gaji ') === 0 ? P.slip[String(r.t) + '|' + m[1].slice(5)] : P.posLabel[m[2] + '|' + m[1]]; if (j) return { jam: j, sumber: 'baru' }; } }
    const n = typeof r.id === 'number' ? r.id : /^\d{12,}(\.\d+)?$/.test(sid) ? Number(sid) : NaN;
    if (n >= 1e12) { const d = new Date(n); if (isFinite(d.getTime()) && hariIniIso(d) === String(r.t)) return { jam: jamKini(d), sumber: 'baru' }; }
    return kosong;
  };
}
/**
 * Tinjauan 39b UU38-1: penentu baris gerakan kas yang DICATAT SESUDAH patokan `t` dipasang — bertanggal hari patokan (t.tanggal), jam catatannya (wtJamGerak)
 * lewat jam patokan dipasang (wtPasangDari, hari yang sama). Hitungan fisik patokan itu belum memuatnya, padahal saldoKantong dan mesin hanya membaca tanggal
 * > patokan; tanpa ini tutup berikutnya menganggapnya lebih/kurang laci. Patokan tanpa jam pasang, atau yang dipasang lewat tengah malam (hari kalender
 * berikutnya), tidak punya catatan susulan. Baris yang jamnya tidak diketahui dianggap sebelum (tidak susulan).
 */
export function wtSesudahTitik(t) {
  const p = wtPasangDari(t); const d = p ? new Date(p) : null;
  if (!d || !isFinite(d.getTime()) || hariIniIso(d) !== t.tanggal) return () => false;
  const jamT = jamKini(d); const jamGerak = wtJamGerak();
  return (r) => { if (!r || r.t !== t.tanggal) return false; const j = jamGerak(r).jam; return /^\d\d:\d\d$/.test(j) && j > jamT; };
}
