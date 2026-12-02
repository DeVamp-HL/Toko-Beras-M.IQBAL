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
//    gaji, beli kantong/bahan); jamnya dibaca dari dokumen asalnya, jadi catatan susulan, uang laci sesudah hitungan tablet dan serah laci memakai SATU jawaban;
//  · penutupan mana yang MEMUAT sebuah catatan, dan bagaimana selisihnya dibetulkan bila catatan itu dibatalkan / dipulihkan — SATU penyusun (wtSusunKoreksi)
//    untuk batal nota, karcis, dan batal & pulih catatan uang; patokan kas yang dikoreksi membawa jam pasang aslinya (wtTitikKoreksi);
//  · patokan dari SALINAN tutup hari (tutupHari.titik) — jam pasangnya dari tanggal + jam tutup (bukan diubahPada yang dicap ulang tiap tulis), ditambah jejak
//    koreksi patokan yang awet (aturanToko/koreksiPatokan) untuk tempat yang tidak dihitung fisik (wtPatokanDariTutup).
import { ambilPengeluaranHarian, ambilSemuaBatch, ambilBahanKemasan, ambilBahanLiteran, ambilBiayaBulanan, ambilSlipUpah, ingatPerVersi, ambilTutupHari, ambilTitikKas, tolakBukuDitutup, cacheMentah } from '../data/toko.js';
import { JAM_BATAS_TUTUP, hariIniIso, jamKini, RP, tanggalPendek } from '../inti/format.js';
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
const WT_LAIN = ['brankas', 'rekening', 'amplop'];   // tempat yang tidak dihitung fisik di tutup hari (laci = hitungan tiap malam)
const WT_NAMA = { laci: 'Laci', brankas: 'Brankas', rekening: 'Rekening', amplop: 'Amplop laba' };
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
/**
 * Peta sumber jam (diingat per versi cache): per id dokumen asal, per pos tagihan bulanan (bulan|pos & nama bulan|label), per slip upah (tanggal|kunci).
 * K32 (sanggahan): juga nama bulan → bulan (bulanNama, dari label baris mesin "— biaya <Bulan Tahun>") dan slip upah tanggal|kunci → id slip (slipId) — id tetap
 * baris mesin tanpa id dokumen (wtIdGerak).
 */
function wtPetaJam() {
  return ingatPerVersi('wtPetaJam', () => {
    const id = {}; const isi = (x, sumber) => { if (!x || x.id === undefined || x.id === null || x.id === '') return; const k = String(x.id); const j = wtJamSah(x.jam); if (j && !id[k]) id[k] = { jam: j, sumber }; };
    (ambilPengeluaranHarian() || []).forEach((h) => isi(h, 'lama'));
    (ambilSemuaBatch() || []).forEach((b) => isi(b, 'baru')); (ambilBahanKemasan() || []).forEach((b) => isi(b, 'baru')); (ambilBahanLiteran() || []).forEach((b) => isi(b, 'baru'));
    // tagihan bulanan: baris mesin ber-id 0 berlabel "<label pos> — biaya <Bulan Tahun>"; jamBayarPos ditulis sejak 23 Nov 2026 (Uang › Tagihan)
    const posBulan = {}; const posLabel = {}; const bulanNama = {};
    (ambilBiayaBulanan() || []).forEach((b) => { if (b && /^\d{4}-\d\d$/.test(String(b.bulan || ''))) bulanNama[namaBulanPanjang(String(b.bulan) + '-01')] = String(b.bulan);
      const jp = (b && b.jamBayarPos) || {}; Object.keys(jp).forEach((k) => { const j = wtJamSah(jp[k]); if (!j || !b.bulan) return; posBulan[String(b.bulan) + '|' + k] = j;
      const P = POS_BIAYA_BULANAN.find((q) => q.kunci === k); if (P) posLabel[namaBulanPanjang(String(b.bulan) + '-01') + '|' + P.label] = j; }); });
    // gaji: baris mesin berlabel PERSIS "Gaji " + kunci baris (= slip.kunci; kunci pembayaran kedua hari itu berakhiran " · HH:MM", paket B · UP-1)
    const slip = {}; const slipId = {};
    (ambilSlipUpah() || []).forEach((s) => { if (!s || !s.kunci || !s.tanggal) return; const k = String(s.tanggal) + '|' + String(s.kunci); const j = wtJamSah(s.jam); if (j) slip[k] = j;
      if (s.id !== undefined && s.id !== null && s.id !== '' && !slipId[k]) slipId[k] = String(s.id); });
    return { id, posBulan, posLabel, slip, bulanNama, slipId };
  });
}
/** K32 (sanggahan): id tetap pembayaran tagihan bulanan pos `pos` bulan `bulan` — 'bb|<bulan>|<pos>' (bentuk kejadian jurnal yang dikenali wtJamGerak). */
export const wtIdTagihan = (bulan, pos) => 'bb|' + String(bulan || '') + '|' + String(pos || '');
/**
 * K32 (sanggahan, owner 2 Des 2026): id TETAP satu baris gerakan kas → fungsi (r) → id | ''. Baris ber-id dokumen → id itu. Baris mesin biaya bulanan ber-id 0
 * (pembantu daftarGerakanKas, label "<label pos | Gaji kunci> — biaya <Bulan Tahun>"): tagihan → wtIdTagihan (yang juga dikirim Riwayat uang saat tagihannya
 * dibatalkan / dipulihkan), gaji → id slip upah berkunci sama pada tanggal bayarnya (yang dikirim batal / pulih slip), tanpa slip → 'bb|<bulan>|gaji:<kunci>'.
 * Dulu baris ini hanya berlabel: tanda "ini terjadi sebelum dihitung" (tutupHari.dariTablet.dikeluarkan) tidak pernah cocok dengan pembatalannya, sehingga
 * tagihan / gaji yang ditandai lalu dibatalkan sesudah tutup dibaca seperti jendela tablet — laci yang dihitung tercatat berubah dan KURANG palsu pindah ke
 * malam berikutnya. Label yang tidak dikenali → ''.
 */
export function wtIdGerak() {
  const P = wtPetaJam();
  return (r) => {
    if (!r) return ''; if (r.id !== undefined && r.id !== null && r.id !== '' && r.id !== 0) return String(r.id);
    const m = String(r.label || '').match(/^(.*?)(?: \(kotor.*)? — biaya (.+)$/); if (!m) return ''; const bulan = P.bulanNama[m[2]] || '';
    if (m[1].indexOf('Gaji ') === 0) { const k = m[1].slice(5); return P.slipId[String(r.t) + '|' + k] || (bulan ? wtIdTagihan(bulan, 'gaji:' + k) : ''); }
    const pos = POS_BIAYA_BULANAN.find((q) => q.label === m[1]); return bulan && pos ? wtIdTagihan(bulan, pos.kunci) : '';
  };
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
/**
 * paket A (TB-4): SATU penentu "dicatat SESUDAH patokan `t` dipasang" untuk semua sumber uang — baris gerakan kas mesin { t, jam, id, label } (aturan
 * wtSesudahTitik: jam dari dokumen asalnya) dan amplop laba / pindah uang { t, jam, id, jenis: 'amplop' | 'pindah' } yang berjam lewat jam pasang (sisihan 'am-'
 * & amankan 'pd-' tutup patokan itu sendiri sudah termuat). Dipakai catatan susulan (ugSusulan — buku kas harian, tutup hari, Catat isi) dan jurnal (jrSaldo,
 * jrPeriode), jadi saldo uang jurnal = buku kas harian.
 */
export function wtSesudahPatokan(t) {
  const mesin = wtSesudahTitik(t); const jamT = t ? wtJamPasang(t) : '';
  return (r) => {
    if (!r || !t || r.t !== t.tanggal) return false;
    if (r.jenis === 'amplop' || r.jenis === 'pindah') { const j = wtJamSah(r.jam); return !!jamT && !!j && j > jamT && String(r.id) !== 'am-' + t.tanggal && String(r.id) !== 'pd-' + t.tanggal; }
    return mesin(r);
  };
}

// ---------- penutupan yang MEMUAT sebuah catatan & SATU penyusun koreksi selisih tutup hari (paket A · JI-1, UK-1, UK-2) ----------
// Perbaikan tanggalTutupAktif (sistem lama, commit 286012a) terbit 21 Agu 2026: dokumen tutupHari sebelum itu (15–19 Agu, jam 03:59 dst.) bertanggal KALENDER,
// bukan hari dagang yang ditutup — waktu sebenarnya tidak bisa dibaca dari tanggal + jamnya, jadi penutupan itu tidak dibetulkan otomatis.
export const WT_AWAL = '2026-08-21';
const wtPendek = (iso) => tanggalPendek(iso).replace(/ \d{4}$/, '');
const wtDini = (P) => (P.jam && Number(P.jam.slice(0, 2)) < JAM_BATAS_TUTUP ? ' (' + wtPendek(P.saat.slice(0, 10)) + ' dini hari)' : '');
const wtNamaTutup = (P) => tanggalPendek(P.tanggal) + ' ' + (P.jam || '') + wtDini(P);
const wtArah = (n) => (n < 0 ? 'kurang ' + RP(-n) : n > 0 ? 'lebih ' + RP(n) : 'pas');
const wtBesar = (s) => String(s).charAt(0).toUpperCase() + String(s).slice(1);
/**
 * Semua penutupan menurut waktu SEBENARNYA: tiap dokumen tutupHari bertanggal ≥ WT_AWAL + tiap entri riwayat tutup ulangnya, diurutkan menurut wtSaatTutup
 * (bukan teks jam: tutup 28 Nov '00:30' terjadi SESUDAH tutup 28 Nov '21:00'). → [{ td (dokumen), i (indeks riwayat, −1 = dokumennya), dok, tanggal, jam, saat }]
 */
export function wtPenutupan() {
  const out = [];
  (ambilTutupHari() || []).forEach((td) => { if (!td || !wtIsoSah(td.tanggal) || td.tanggal < WT_AWAL) return;
    (Array.isArray(td.riwayat) ? td.riwayat : []).forEach((x, i) => { if (x && typeof x === 'object') out.push({ td, i, dok: x, tanggal: td.tanggal, jam: wtJamSah(x.jam), saat: wtSaatTutup(td.tanggal, x.jam) }); });
    out.push({ td, i: -1, dok: td, tanggal: td.tanggal, jam: wtJamSah(td.jam), saat: wtSaatTutup(td.tanggal, td.jam) }); });
  return out.sort((a, b) => (a.saat < b.saat ? -1 : a.saat > b.saat ? 1 : (a.i < 0 ? 1e9 : a.i) - (b.i < 0 ? 1e9 : b.i)));
}
/** Catatan `kepala` { tanggal, jam, id, label } sudah termuat patokan kas `t` (bawaan: patokan sekarang)? Sebelum tanggal patokan, atau hari patokan tapi
 *  tidak dicatat sesudah patokan dipasang (aturan catatan susulan wtSesudahTitik). */
export function wtDalamPatokan(kepala, t) {
  const T = t === undefined ? ambilTitikKas() : t; if (!T || !T.tanggal) return false; const tgl = String((kepala && kepala.tanggal) || '');
  if (tgl < T.tanggal) return true; if (tgl > T.tanggal) return false;
  return !wtSesudahTitik(T)({ t: tgl, jam: kepala.jam || '', id: kepala.id, label: kepala.label });
}
/**
 * Penutupan yang "laci seharusnya"-nya MEMUAT catatan `kepala` { tanggal, jam, tglTulis?, sumberJam? } — persis rumus laci: seharusnya = patokan + catatan
 * bertanggal (patokan, hari itu] + catatan susulan patokan. → { pemuat, lewat: [penutupan jendela tablet], sebelum (penutupan hari itu yang sudah lewat saat
 * dicatat), lama (tanggal sebelum WT_AWAL) }.
 *  (i)   tanggal catatan < WT_AWAL → tidak ada (penutupan sistem lama tidak dibetulkan otomatis);
 *  (ii)  penutupan PERTAMA (waktu sebenarnya) dengan tanggal tutup > tanggal catatan, ATAU tanggal sama dan wtSaatTutup ≥ wtSaatCatatan;
 *  (iii) penutupan yang ditulis sebelum paket ini (tanpa aturanSusulan ≥ 2) menghitung catatan berjam sumber "baru" (slip, tagihan, kedatangan, cap id) sebagai
 *        SEBELUM tutup (jam dianggap kosong) — begitulah laci seharusnya malam itu dihitung;
 *  (iv)  JENDELA TABLET: penutupan dari hitungan tablet, catatan bertanggal & ditulis di hari hitungan, jamnya sesudah jam hitung — catatan itu ikut hitungan
 *        laci sekarang DAN seharusnya, jadi selisih malam itu tidak memuatnya; penutupan itu dilewati (masuk `lewat`) dan pencarian lanjut ke berikutnya.
 *        Hari hitungan ditulis = dariTablet.tglTulis; dokumen tutup sebelum paket ini tidak menyimpannya, jadi harinya dibaca dari jam hitung dengan aturan
 *        tanggalTutupAktif (hitungan tablet bertanggal hari dagang: jam sebelum 12 siang = ditulis besoknya). Data toko 22 Nov: laci dihitung 23 Nov 02:35 —
 *        semua catatan 22 Nov sudah ada di hitungan itu, jadi selisih 22 Nov yang dibetulkan, bukan laci yang dibawa ke besok.
 *  (v)   K32 (owner 2 Des 2026): catatan di jendela tablet yang ditandai owner "ini terjadi sebelum dihitung" (id / ids-nya ada di dariTablet.dikeluarkan
 *        penutupan itu) TIDAK ditambahkan ke laci sekarang — uangnya sudah ada di hitungan. Jadi penutupan itu yang MEMUATnya (seperti catatan sebelum
 *        hitungan): pemuat = penutupan itu, out.keluar = penutupan itu (kalimat akibat menyebut tandanya). Dicocokkan PER ID: hanya catatan yang id-nya
 *        ditandai; catatan lain di jendela yang sama tetap dilewati. Tagihan & gaji (baris mesin tanpa id dokumen) memakai id tetap wtIdGerak —
 *        Riwayat uang mengirim id yang sama (tagihan: ids [wtIdTagihan], slip: id slip).
 */
export function wtPenutupanMemuat(kepala) {
  const tgl = String((kepala && kepala.tanggal) || ''); const out = { pemuat: null, lewat: [], sebelum: null, lama: false, keluar: null };
  if (!wtIsoSah(tgl)) return out; if (tgl < WT_AWAL) { out.lama = true; return out; }
  const jamC = wtJamSah(kepala.jam); const tulis = String(kepala.tglTulis || tgl); const ids = wtIdKepala(kepala);
  for (const P of wtPenutupan()) {
    if (P.tanggal < tgl) continue;
    const jam = kepala.sumberJam === 'baru' && !(Number(P.td.aturanSusulan) >= 2) ? '' : jamC;
    if (!(P.tanggal > tgl || P.saat >= wtSaatCatatan(tgl, jam))) { out.sebelum = P; continue; }
    const dt = P.dok.dariTablet && typeof P.dok.dariTablet === 'object' ? P.dok.dariTablet : null; const jt = dt ? wtJamSah(dt.jam) : '';
    if (jt && P.tanggal === tgl && tulis === String(dt.tglTulis || wtSaatTutup(P.tanggal, jt).slice(0, 10)) && jam && jam > jt) {
      if (wtDikeluarkan(dt, ids)) { out.pemuat = P; out.keluar = P; break; }
      out.lewat.push(P); continue;
    }
    out.pemuat = P; break;
  }
  return out;
}
/** Id dokumen catatan `kepala` (id + ids) sebagai teks; 0 / kosong dibuang. */
function wtIdKepala(kepala) {
  const K = kepala || {}; return [K.id].concat(Array.isArray(K.ids) ? K.ids : []).filter((x) => x !== undefined && x !== null && x !== '' && x !== 0).map(String);
}
/** K32: salah satu `ids` ditandai owner "ini terjadi sebelum dihitung" di hitungan tablet `dt` (tutupHari.dariTablet.dikeluarkan [{ id, ids, n, jam, jenis }])? */
function wtDikeluarkan(dt, ids) {
  if (!dt || !Array.isArray(dt.dikeluarkan) || !ids.length) return false;
  return dt.dikeluarkan.some((e) => e && typeof e === 'object' && ((Array.isArray(e.ids) && e.ids.some((x) => ids.indexOf(String(x)) >= 0)) || ids.indexOf(String(e.id)) >= 0));
}
/**
 * K31 (owner 2 Des 2026): penutupan lewat tengah malam yang memisahkan UANG HARI BARU — catatan bertanggal sesudah hari yang ditutup yang sudah ada di laci saat
 * dihitung (tutupHari.hariBaru, pilih 'sekarang' | 'tablet', id[] = dokumen yang dikurangkan). Catatan `kepala` (id / ids) termasuk id[] itu → penutupan PERTAMA
 * (waktu sebenarnya) yang mengurangkannya | null. Tanpa id = null. Hanya DIBACA untuk kalimat akibat (wtSusunKoreksi tidak menulis malam itu — keputusan owner).
 */
export function wtHariBaruMemuat(kepala) {
  const K = kepala || {}; const ids = wtIdKepala(K);
  if (!ids.length) return null; const tgl = String(K.tanggal || '');
  const punya = (P) => { const b = P.dok && P.dok.hariBaru; return !!b && typeof b === 'object' && (b.pilih === 'sekarang' || b.pilih === 'tablet') && Array.isArray(b.id) && b.id.some((x) => ids.indexOf(String(x)) >= 0); };
  return wtPenutupan().find((P) => P.tanggal < tgl && punya(P)) || null;
}
/**
 * SATU penyusun koreksi selisih tutup hari — dipakai batal nota (kolom koreksiBatalNota), batal & pulih catatan uang (koreksiBatal) dan, sesudah paket ini,
 * jalur karcis (koreksiKarcis). kepala = catatan yang dikoreksi { tanggal, jam, id?, label?, tglTulis?, sumberJam ('lama' | 'baru'), nama ('nota ini' …) };
 * ubah = perubahan "seharusnya" tiap tempat uang akibat koreksi { laci, brankas, rekening, amplop } (batal uang keluar laci Rp50.000 = laci +50.000; batal nota
 * tunai Rp100.000 = laci −100.000); jejak = bentuk lama kolom jejaknya (ditambah tanggalTutup, jamTutup, pada); kini = cap waktu tulis ('' = mode periksa).
 * → { dokumen, akibat, tutup: { tanggal, jam, geser, selisihLama } | null, titik: { tempat: Δ } | null, lewat: [{ tanggal, jam }], tolak? }
 *  LACI  · penutupan jendela tablet yang dilewati: laci saat ditutup (kasFisikLaci), kasSeharusnya, laci dibawa ke besok (kasAwalBesokLaci, titik.laci salinannya)
 *          dan dariTablet.sesudah digeser +laci, selisih TETAP;
 *        · penutupan yang memuat: selisih & selisihLaci −laci, kasSeharusnya +laci (pada entri riwayat bila pemuatnya tutup sebelum tutup ulang); selisih yang
 *          memang tidak bisa dihitung (null) tidak diubah, disebut;
 *        · tidak ada yang memuat tapi termuat patokan kas sekarang → patokan itu pasti HITUNGAN (patokan dari tutup hari D selalu membuat tutup D jadi
 *          pemuat), jadi patokan laci +laci;
 *        · selain itu belum ada tutup yang memuatnya — tutup berikutnya menghitungnya sendiri.
 *  K31 · UANG HARI BARU (keputusan owner 2 Des 2026): catatan sesudah 00.00 yang uangnya ikut dipisah dari laci malam sebelumnya (tutupHari.hariBaru.id[],
 *          wtHariBaruMemuat) — dibaca seperti jendela tablet: malam itu DILEWATI, selisih, laci & laci dibawanya TETAP (tidak ada dokumen malam itu yang ditulis),
 *          lalu dicari seperti biasa (hari catatan itu: penutupan yang memuatnya digeser, atau tutup berikutnya menghitungnya sendiri). Satu kalimat akibat
 *          menyebutnya (out.hariBaru). Batal lalu catat ulang (uangnya memang ada) = malam itu & besok tetap benar; nota hantu = malam itu tetap kurang,
 *          besok lebih sebesar itu — keduanya pilihan owner.
 *  K32 · DITANDAI "TERJADI SEBELUM DIHITUNG" (keputusan owner 2 Des 2026): catatan di jendela tablet yang ditandai owner (dariTablet.dikeluarkan) tidak
 *          ditambahkan ke laci sekarang malam itu — ia dianggap SUDAH termuat hitungan, jadi bila dibatalkan / dipulihkan selisih malam itu yang digeser
 *          (seperti catatan sebelum hitungan; wtPenutupanMemuat (v)), bukan laci yang dibawa ke besok — hitungan fisik, laci dibawa, dariTablet.sesudah dan
 *          patokan tetap. Kalimat akibat menyebut tandanya (out.ditandai). Tagihan & gaji ikut (id tetap wtIdGerak, sanggahan K32).
 *          AKUR DENGAN K31: tanda K32 hanya ada pada catatan bertanggal HARI YANG DITUTUP (jendela tablet: hitungan ditulis di hari itu), uang hari baru K31
 *          hanya catatan bertanggal SESUDAHNYA — satu catatan tidak bisa berada di kedua daftar penutupan yang sama. Bila satu id ada di hariBaru.id malam D
 *          DAN di dikeluarkan malam D+1 (uangnya ada di laci saat kedua hitungan), keduanya berlaku sendiri-sendiri: malam D tetap (K31, tidak ditulis),
 *          malam D+1 = penutupan yang memuatnya (K32, selisih digeser). Id tetap tagihan & gaji (wtIdGerak) tidak masuk hariBaru.id (K31 tidak berubah):
 *          untuk keduanya hanya aturan K32 yang bisa berlaku.
 *  TEMPAT LAIN (brankas, rekening, amplop: tidak dihitung fisik) → patokan kas sekarang bila catatan termuat patokan itu. Semua patokan dalam SATU dokumen
 *  (wtTitikKoreksi, jam pasang asli terbawa).
 *  Nota / karcis QRIS & transfer TIDAK mengirim rekening ke sini: rekening toko masih satu dengan uang pribadi owner dan isinya disamakan lewat Uang › Catat isi
 *  rekening (cocok mutasi), jadi batal nota QRIS hanya disebut — aturan yang sudah berjalan, dipertahankan.
 *  Tahun yang sudah ditutup buku: dokumen koreksinya ditolak (tolakBukuDitutup).
 */
export function wtSusunKoreksi(kepala, ubah, jejak, kolom, kini) {
  const K = kepala || {}; const U = {}; WT_TEMPAT.forEach((k) => { U[k] = Math.round(Number((ubah || {})[k]) || 0); });
  const tgl = String(K.tanggal || ''); const nama = String(K.nama || 'catatan ini'); const pada = kini || '';
  const out = { dokumen: [], akibat: [], tutup: null, titik: null, lewat: [] }; const kerja = {}; const urutan = [];
  const salin = (P) => { const id = String(P.td.id || P.td.tanggal); if (!kerja[id]) { kerja[id] = Object.assign({}, P.td, Array.isArray(P.td.riwayat) ? { riwayat: P.td.riwayat.slice() } : {}); urutan.push(id); } return kerja[id]; };
  const ubahEntri = (P, f, tambahJejak) => { const d = salin(P); if (P.i < 0) f(d); else { const x = Object.assign({}, d.riwayat[P.i]); f(x); d.riwayat[P.i] = x; }
    d[kolom] = (Array.isArray(d[kolom]) ? d[kolom] : []).concat([Object.assign({}, jejak || {}, { tanggalTutup: P.tanggal, jamTutup: P.jam, pada }, tambahJejak || {})]); };
  const angka = (x, k, n) => { if (typeof x[k] === 'number') x[k] = x[k] + n; };
  const patokan = {};
  // K31 (keputusan owner 2 Des 2026): catatan yang ikut uang hari baru malam sebelumnya — malam itu dilewati (selisih TETAP, tidak ditulis), hari catatan itu
  // dicari seperti biasa di bawah. Hanya kalimatnya; dokumen malam itu tidak disentuh (juga bila bulannya sudah dikunci / tahunnya sudah tutup buku).
  const HB = U.laci ? wtHariBaruMemuat(K) : null;
  if (HB) {
    out.hariBaru = { tanggal: HB.tanggal, jam: HB.jam };
    out.akibat.push('Tutup ' + wtNamaTutup(HB) + ': ' + nama + ' dicatat sesudah 00.00 dan uangnya ikut dipisah sebagai uang hari baru ' + wtPendek(tgl) + ' — selisih laci malam itu tetap ' + (wtSelisihMalam(HB.td) === null ? '(tidak bisa dihitung)' : wtArah(wtSelisihMalam(HB.td))));
  }
  if (U.laci) {
    const M = wtPenutupanMemuat(K);
    if (M.lama) out.akibat.push('Penutupan sistem lama sebelum ' + tanggalPendek(WT_AWAL) + ' tidak dibetulkan otomatis — selisih laci hari itu tetap seperti tercatat');
    else {
      M.lewat.forEach((P) => {
        ubahEntri(P, (x) => { angka(x, 'kasFisikLaci', U.laci); angka(x, 'kasSeharusnya', U.laci); angka(x, 'kasAwalBesokLaci', U.laci);
          if (x.titik && typeof x.titik === 'object') { x.titik = Object.assign({}, x.titik); angka(x.titik, 'laci', U.laci); }
          if (x.dariTablet && typeof x.dariTablet === 'object') { x.dariTablet = Object.assign({}, x.dariTablet); angka(x.dariTablet, 'sesudah', U.laci); } }, { jendela: true, laciGeser: U.laci });
        out.lewat.push({ tanggal: P.tanggal, jam: P.jam });
        out.akibat.push('Tutup ' + wtNamaTutup(P) + ': ' + nama + ' dicatat sesudah laci dihitung di tablet (' + wtJamSah(P.dok.dariTablet.jam) + ') — selisih malam itu tidak berubah; uang laci yang dibawa ke besok dibetulkan ' + (U.laci > 0 ? '+' : '−') + RP(Math.abs(U.laci)));
      });
      const P = M.pemuat;
      if (P) {
        const lama = wtSelisih(P.dok); const baru = lama === null ? null : lama - U.laci;
        const awal = M.lewat.length ? 'Laci yang dibawa itu ikut laci seharusnya tutup ' + wtNamaTutup(P)
          : M.keluar ? 'Tutup ' + wtNamaTutup(P) + ': ' + nama + ' dicatat sesudah laci dihitung di tablet (' + wtJamSah(P.dok.dariTablet.jam) + ') tapi ditandai owner "terjadi sebelum dihitung" — ikut hitungan malam itu'
          : M.sebelum ? wtBesar(nama) + ' dicatat sesudah tutup ' + wtNamaTutup(M.sebelum) + ' — ikut laci seharusnya tutup ' + wtNamaTutup(P)
          : P.tanggal === tgl ? 'Hari ' + tanggalPendek(tgl) + ' sudah ditutup jam ' + P.jam + wtDini(P) : 'Hari ' + tanggalPendek(tgl) + ' tidak ditutup — ' + nama + ' ikut laci seharusnya tutup ' + wtNamaTutup(P);
        out.tutup = { tanggal: P.tanggal, jam: P.jam, geser: -U.laci, selisihLama: lama }; if (M.keluar) out.ditandai = { tanggal: P.tanggal, jam: P.jam };
        if (lama === null) out.akibat.push(awal + ': selisih laci malam itu memang tidak bisa dihitung — tidak diubah');
        else {
          ubahEntri(P, (x) => { angka(x, 'selisih', -U.laci); angka(x, 'selisihLaci', -U.laci); angka(x, 'kasSeharusnya', U.laci); });
          out.akibat.push(awal + ': selisih laci malam itu dibetulkan ' + wtArah(lama) + ' → ' + wtArah(baru) + ' (hitungan fisik tetap)');
        }
      } else if (wtDalamPatokan(K)) patokan.laci = U.laci;
      else out.akibat.push((M.sebelum ? wtBesar(nama) + ' dicatat sesudah tutup ' + wtNamaTutup(M.sebelum) : 'Hari ' + tanggalPendek(tgl) + ' belum ditutup') + ' — belum ada tutup hari yang memuat ' + nama + '; tutup berikutnya menghitungnya sendiri');
    }
  }
  // TEMPAT LAIN (paket A · uang-kas-T1): patokan kas sekarang dibetulkan, KECUALI tempat yang sudah dihitung fisik sesudah catatan ini (Catat isi brankas /
  // rekening: hitungan itu sudah kebenarannya). Jejaknya (aturanToko/koreksiPatokan) membetulkan SALINAN patokan tutup hari yang dipasang sebelum koreksi ini.
  const lain = WT_LAIN.filter((k) => U[k]); let jejakP = null;
  if (lain.length && wtDalamPatokan(K)) {
    const t = ambilTitikKas() || {}; const jamDok = wtJamSah(K.jam) || wtJamGerak()({ t: tgl, jam: '', id: K.id, label: K.label }).jam;
    const dihitung = lain.filter((k) => wtDihitungSesudah(t, k, tgl, jamDok));
    lain.forEach((k) => { if (dihitung.indexOf(k) < 0) patokan[k] = U[k]; });
    dihitung.forEach((k) => out.akibat.push(WT_NAMA[k] + ' sudah dihitung ulang sesudah ' + nama + ' — patokannya tidak diubah'));
    const J = jejak || {}; const ubahJ = {}; lain.forEach((k) => { ubahJ[k] = U[k]; });
    jejakP = { id: String(J.batal || J.karcisId || J.trxId || ''), arah: String(J.arah || ''), tanggalDok: tgl, jamDok, ubah: ubahJ, pada };
  }
  urutan.forEach((id) => out.dokumen.push({ koleksi: 'tutupHari', data: kerja[id] }));
  if (Object.keys(patokan).length) {
    const t = ambilTitikKas(); out.dokumen.push({ koleksi: 'pengaturan', data: wtTitikKoreksi(t, patokan) }); out.titik = patokan;
    out.akibat.push('Patokan kas ' + tanggalPendek(t.tanggal) + ': ' + WT_TEMPAT.filter((k) => patokan[k]).map((k) => WT_NAMA[k] + ' ' + (patokan[k] > 0 ? '+' : '−') + RP(Math.abs(patokan[k]))).join(' · ')
      + ' (' + (patokan.laci ? 'laci patokan ini hitungan, belum ada tutup hari yang memuat ' + nama + (Object.keys(patokan).length > 1 ? '; ' : '') : '') + (Object.keys(patokan).some((k) => k !== 'laci') ? 'tempat yang tidak dihitung fisik' : '') + ')');
  }
  // jejak koreksi patokan: satu dokumen aturanToko (owner saja) — entri baru ditambahkan, entri lama dibawa
  if (jejakP) { out.dokumen.push({ koleksi: 'aturanToko', data: Object.assign({}, wtDokJejak() || {}, { id: WT_JEJAK_ID, daftar: wtJejakPatokan().concat([jejakP]) }) }); out.jejakPatokan = jejakP; }
  for (const x of out.dokumen) { const k = tolakBukuDitutup(x.data, 'tutup hari & patokan kas ' + String(x.data.tanggal || '').slice(0, 4) + ' tidak diubah lagi'); if (k) { out.tolak = k; break; } }
  return out;
}

// ---------- patokan dari SALINAN tutup hari & jejak koreksi patokan (paket A · UK-11, uang-kas-T1) ----------
// Salinan tutupHari.titik = isi tempat uang sesudah tutup malam itu. Dulu pembacanya (buku kas harian, kas akhir bulan, patokan 31 Des) memakai diubahPada
// dokumen sebagai jam pasang — tiap tulis ulang (penjelasan selisih, koreksi batal) mencapnya ulang, jadi catatan susulan malam itu hilang dari buku. Jam pasang
// sebenarnya = tanggal + jam tutup (wtSaatTutup: tutup sebelum jam 12 siang = dini hari berikutnya, tanpa catatan susulan).
// Catatan brankas / rekening / amplop yang dibatalkan / dipulihkan sesudah salinan itu dipasang dulu hanya membetulkan patokan kas SEKARANG; salinan lama tetap
// memuat catatannya (Buku kas harian: brankas "beda +7.200.000" sehari sesudah patokan terkoreksi). Menulis ulang puluhan dokumen tutup hari lama tiap
// pembatalan berisiko (batas pemeriksaan kunci), dan bukuHapus bisa dihapus permanen — jadi jejaknya satu dokumen awet aturanToko/koreksiPatokan
// { daftar: [{ id, arah: batal | pulih, tanggalDok, jamDok, ubah: { brankas | rekening | amplop: Δ }, pada }] } (ditulis wtSusunKoreksi), diterapkan di sini.
export const WT_JEJAK_ID = 'koreksiPatokan';
function wtDokJejak() { return (cacheMentah('aturan') || []).find((x) => x && String(x.id) === WT_JEJAK_ID) || null; }
function wtJejakPatokan() { const d = wtDokJejak(); return d && Array.isArray(d.daftar) ? d.daftar : []; }
/** Cap waktu ISO dari waktu kalender setempat 'YYYY-MM-DD HH:MM' ('' bila tidak sah). */
function wtIsoSetempat(saat) { const m = String(saat || '').match(/^(\d{4}-\d\d-\d\d) (\d\d:\d\d)$/); if (!m) return ''; const d = new Date(m[1] + 'T' + m[2] + ':00'); return isFinite(d.getTime()) ? d.toISOString() : ''; }
/** Tempat `k` patokan `t` sudah dihitung FISIK sesudah catatan (tanggal, jam)? — t.dihitungPada[k] (Catat isi brankas / rekening; laci = tutup hari). Jam kosong = awal hari. */
function wtDihitungSesudah(t, k, tanggal, jam) {
  const h = Date.parse(String(((t && t.dihitungPada) || {})[k] || '')); const c = Date.parse(wtIsoSetempat(String(tanggal || '') + ' ' + (wtJamSah(jam) || '00:00')));
  return isFinite(h) && isFinite(c) && h > c;
}
/**
 * Patokan dari salinan tutupHari.titik dokumen `dok` → { tanggal, jam, laci, brankas, rekening, amplop, dipasangPada, dihitungPada, sumber, koreksi } | null.
 * dipasangPada = waktu sebenarnya penutupan (tanggal + jam), BUKAN diubahPada. Entri jejak koreksi patokan ditambahkan bila (a) catatannya termuat salinan ini
 * (bertanggal sebelumnya, atau hari yang sama dan tidak dicatat sesudah tutup), (b) koreksinya terjadi SESUDAH salinan dipasang (yang sebelumnya sudah ikut
 * hitungan malam itu), dan (c) tempat itu belum dihitung fisik sesudah catatannya. Patokan kas sekarang tidak lewat sini (dikoreksi langsung). Laci tidak
 * pernah: salinan laci = hitungan fisik, pembetulannya di selisih tutup hari.
 */
export function wtPatokanDariTutup(dok) {
  if (!dok || !dok.titik || typeof dok.titik !== 'object' || !wtIsoSah(dok.tanggal)) return null;
  const T = dok.titik; const n = (v) => Number(v) || 0;
  const P = { tanggal: dok.tanggal, jam: wtJamSah(dok.jam), laci: n(T.laci), brankas: n(T.brankas), rekening: n(T.rekening), amplop: n(T.amplop), dipasangPada: wtIsoSetempat(wtSaatTutup(dok.tanggal, dok.jam)),
    dihitungPada: Object.assign({}, T.dihitungPada && typeof T.dihitungPada === 'object' ? T.dihitungPada : {}), sumber: 'hitungan tutup hari ' + tanggalPendek(dok.tanggal), koreksi: null };
  const pasang = Date.parse(P.dipasangPada);
  wtJejakPatokan().forEach((e) => {
    if (!e || !e.ubah || typeof e.ubah !== 'object' || !(Date.parse(String(e.pada || '')) > pasang)) return;
    if (!wtDalamPatokan({ tanggal: String(e.tanggalDok || ''), jam: String(e.jamDok || '') }, P)) return;
    WT_LAIN.forEach((k) => { const d = Math.round(Number(e.ubah[k]) || 0); if (!d || wtDihitungSesudah(P, k, e.tanggalDok, e.jamDok)) return;
      P[k] += d; P.koreksi = Object.assign({}, P.koreksi || {}); P.koreksi[k] = (P.koreksi[k] || 0) + d; });
  });
  return P;
}
