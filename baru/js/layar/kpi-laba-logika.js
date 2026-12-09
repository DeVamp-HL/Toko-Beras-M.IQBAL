// PAKET KPI LABA (owner 24 Nov 2026 — paket brief terakhir sebelum sistem dibekukan 15 Des). Logika TANPA DOM, nama berawalan kl (bundel uji jsc satu lingkup).
// Dijaga alat-uji/uji_kpi_laba.py (jsc kotak pasir + statis + --kontrol).
//
// ATURAN: tiap angka di sini MEMANGGIL fungsi sumber yang sudah dipakai layar lain (satu angka satu sumber) dan menyebut sumbernya; mesin uang (baru/js/mesin/*,
// laba bersih, arus kas) TIDAK disentuh. Yang dihitung di sini hanya PERBANDINGAN (persen, hari, saran) dari angka sumber itu:
//   1 margin laba kotor %   = laba kotor ÷ omzet ber-HPP                  — keManaLabaKotor / jenisBulan (Laporan › Laba)
//   2 margin laba usaha %   = laba kotor − biaya toko − biaya karyawan − potongan QRIS − susut & selisih stok, ÷ omzet ber-HPP
//                             identitas yang DIJAGA: laba usaha − hapus buku piutang + lebih/kurang kas = laba bersih mesin (keManaLabaKotor)
//   3 margin laba bersih %  = laba bersih mesin ÷ omzet ber-HPP, + baris "sesudah perkiraan PPh final" (pjPerkiraanBulan; uang keluar bertulis pajak/PPh di bulan
//                             itu sudah ada di biaya toko → hanya SISANYA yang dikurangkan, tidak terpotong dua kali)
//      Ketiganya memakai penyebut yang SAMA (omzet ber-HPP = omzet yang modalnya tercatat, = penyebut rasio titik impas) supaya tangganya bisa dibandingkan.
//   4 saran harga & mark-up = modal ÷ (1 − target margin) · mark-up = margin ÷ (1 − margin) — target per jenis milik owner (aturanToko/kpiLaba.targetMargin),
//                             BAWAAN = margin terwujud 3 bulan terakhir per jenis dari mesin (lpJenisRentang), bukan angka karangan. Hanya saran.
//   5 pembanding BPS 2016  = konteks, bukan target; sumbernya disebut.
//   6 GMROI per merek       = laba kotor merek (merekBulan) ÷ rata-rata nilai stok merek bulan itu (umNilaiRata = buku Umur & putaran)
//   7 siklus uang (hari)    = hari stok (umRingkas: periode ÷ perputaran) + rata-rata hari bon tertagih (tertagihBon) − rata-rata hari bayar pemasok (bpHariBayar)
//   8 omzet hari ini vs target harian (aturanToko/kpiLaba.targetHarian; bawaan = omzet impas per hari, titikImpas)
//   9 ambang kas minimum    = ugIsiSekarang (layar Uang) — keempat tempat (laci + brankas + rekening + amplop; owner 24 Nov: "Semua empat tempat")
//  11 bon dalam kg beras    = rupiah bon ÷ modal per kg stok karung (nilai neraca: sisa × modal per kg buku)
//  12 HPP maksimal per kg   = stok-catat-logika ckHppLewat (setelan di aturanToko/catatStok, dibaca tablet)
// Butir 10 (nota terbesar) = riwayat-logika rwTerbesar · 13 = bon-pemasok-logika bpHariBayar · 14 = sistem-logika (pengingat cek gudang) · 15 = pesanan-logika poLamaPenuhi.
import { keManaLabaKotor, jenisBulan, lpJenisRentang, merekBulan, lpMerekBuku, lpNamaBulan, rekapHari, LP_JENIS } from './laporan-logika.js';
import { kendaliBulan, titikImpas } from './kendali-biaya-logika.js';
import { pjPerkiraanBulan, PJ_LABEL, pjTahun } from './pajak-logika.js';
import { ugAturDok, ugAngka, ugKosong, ugIsiSekarang, ugNamaTempat } from './uang-logika.js';
import { umRingkas, umNilaiRata, umAtur, umBarang } from './stok-logika.js';
// P1 (owner 27 Nov 2026): per kg & per merek per rentang (merekRentang — pengumpul Per merek), target untung per kg (setelan Harga), minggu Senin–Minggu
import { merekRentang, lpTargetKg, lpStatusKg, lpSenin, lpBulanPendek } from './laporan-logika.js';
import { tertagihBon } from './bon-logika.js';
import { bpHariBayar } from './bon-pemasok-logika.js';
import { poLamaPenuhi } from './pesanan-logika.js';
import { rwTerbesar } from './riwayat-logika.js';
import { ckHppLewat } from './stok-catat-logika.js';
import { aturHarga } from './harga-logika.js';
import { JAM_BUKA, JAM_TUTUP } from './ringkasan-logika.js';
import { ambilPengeluaranHarian, ingatStokKarung, ingatStokKemasan, ingatPerVersi, catatanPertama } from '../data/toko.js';
import { RP, ANGKA, hariIniIso, tanggalPendek, geserBulan } from '../inti/format.js';
import { akhirBulanIso } from '../mesin/pembantu.js';

// ---------- pembanding BPS (butir 5): konteks, BUKAN target ----------
export const KL_BPS = { grosir: 9.84, eceran: 11.35, tahun: 2016,
  sumber: 'BPS, Distribusi Perdagangan Komoditas Beras Indonesia 2016, hlm. 17 — rata-rata rasio margin perdagangan & pengangkutan (MPP) beras: pedagang besar 9,84 %, pedagang eceran 11,35 % (termasuk ongkos angkut). MPP = nilai penjualan − nilai pembelian (hlm. 6); publikasi tidak menyebut pembaginya (harga beli atau harga jual), jadi bandingkan dengan margin DAN mark-up toko',
  pendek: 'BPS 2016 (termasuk angkut)' };
export const KL_ID = 'kpiLaba';
export const KL_JENIS = LP_JENIS;   // karung · kemasan · literan · repack — satu daftar dengan Laporan › Laba › Per jenis
export const KL_TARGET_MAKS = 90;   // target margin % (lebih dari 0 sampai 90) — penjaga salah ketik, bukan kebijakan
export const KL_RP_MAKS = 10000000000;   // penjaga salah ketik rupiah (Rp10 miliar)
const klPct = (a, b) => (b > 0 && a !== null && a !== undefined && isFinite(a) ? a / b * 100 : null);
/** Persen untuk layar: '—' = belum bisa dihitung (bukan 0). Satu angka di belakang koma; di bawah 1 % dua angka. */
export const klPctTeks = (p) => (p === null || p === undefined || !isFinite(p) ? '—' : (p < 0 ? '−' : '') + String(Math.abs(p) < 1 ? Math.round(Math.abs(p) * 100) / 100 : Math.round(Math.abs(p) * 10) / 10).replace('.', ',') + ' %');
/** Mark-up dari margin (keduanya persen): m ÷ (100 − m) × 100. margin ≥ 100 % → null. */
export const klMarkup = (m) => (m === null || m === undefined || !isFinite(m) || m >= 100 ? null : m / (100 - m) * 100);
/** Harga saran dari modal satuan & target margin %: modal ÷ (1 − m); dibulatkan KE ATAS ke kelipatan `bulat` (aturan bulat katalog). null bila tak bisa. */
export function klHargaSaran(modal, targetPct, bulat) {
  if (!(modal > 0) || targetPct === null || targetPct === undefined || !(targetPct >= 0) || targetPct >= 100) return null;
  const x = modal / (1 - targetPct / 100); const k = Number(bulat) || 0; return k > 0 ? Math.ceil(x / k - 1e-9) * k : Math.round(x);
}

// ---------- setelan owner: aturanToko/kpiLaba ----------
/** { targetHarian (Rp, 0 = bawaan omzet impas), kasMinimum (Rp, 0 = mati), targetMargin { jenis: % } (tidak ada = bawaan 3 bulan),
 *    bungaModal (% per tahun, A121 — tidak ada = bawaan KL_BUNGA_BAWAAN, 0 = mati), bungaDariOwner, dariOwner }. */
export function klAtur() {
  const a = ugAturDok(KL_ID) || {}; const rp = (v) => { const n = Number(v); return isFinite(n) && n > 0 && n <= KL_RP_MAKS ? Math.round(n) : 0; };
  const tm = {}; KL_JENIS.forEach((j) => { const n = Number(a.targetMargin && a.targetMargin[j.id]); if (isFinite(n) && n > 0 && n <= KL_TARGET_MAKS) tm[j.id] = Math.round(n * 100) / 100; });
  const bm = a.bungaModalPersen; const bn = Number(bm); const bOwn = bm !== undefined && bm !== null && bm !== '' && isFinite(bn) && bn >= 0 && bn <= KL_BUNGA_MAKS;
  return { targetHarian: rp(a.targetHarian), kasMinimum: rp(a.kasMinimum), targetMargin: tm, bungaModal: bOwn ? Math.round(bn * 100) / 100 : KL_BUNGA_BAWAAN, bungaDariOwner: bOwn, dariOwner: !!ugAturDok(KL_ID), tanggal: a.tanggal || '' };
}
/** A121 (owner 27 Nov 2026): bunga / biaya modal per tahun untuk "biaya modal yang tertahan di stok" — BAWAAN 6 % (angka contoh brief riset owner butir A121,
 *  dipilih owner 27 Nov 2026) sampai owner mengetik angkanya sendiri di Menu › Toko ini › Target & ambang; 0 = mati. Maks = penjaga salah ketik, bukan kebijakan. */
export const KL_BUNGA_BAWAAN = 6;
export const KL_BUNGA_MAKS = 50;
/**
 * Simpan setelan. isi boleh berisi sebagian: { targetHarian, kasMinimum, targetMargin: { jenis: ketikan } } — kolom yang TIDAK dikirim tetap seperti tersimpan
 * (Menu menyimpan target & kas, Harga menyimpan target margin, tidak saling menimpa). Kosong = bawaan / mati. Ketikan rusak DITOLAK dengan kalimat (tidak dibulatkan diam-diam).
 */
export function susunAturKpi(isi, w) {
  const lama = ugAturDok(KL_ID) || {}; const data = Object.assign({}, lama, { id: KL_ID, tanggal: w.tanggal, jam: w.jam }); const ubah = [];
  const rupiah = (k, nama) => { if (!isi || !(k in isi)) return ''; const v = isi[k]; if (ugKosong(v)) { data[k] = 0; ubah.push(nama + ' kosong'); return ''; } const n = ugAngka(v);
    if (!(n >= 0) || n > KL_RP_MAKS || Math.round(n) !== n) return nama + ' ditulis dalam rupiah bulat, 0 sampai ' + RP(KL_RP_MAKS); data[k] = n; ubah.push(nama + ' ' + (n ? RP(n) : 'kosong')); return ''; };
  let tolak = rupiah('targetHarian', 'Target omzet harian') || rupiah('kasMinimum', 'Ambang kas minimum');
  // A121: bunga modal % per tahun — kosong = kembali ke bawaan (kolom dihapus), 0 = mati, koma boleh (6,5 = 6,5 %)
  if (!tolak && isi && 'bungaModal' in isi) { const v = isi.bungaModal;
    if (ugKosong(v)) { delete data.bungaModalPersen; ubah.push('bunga modal bawaan ' + klPctTeks(KL_BUNGA_BAWAAN) + ' per tahun'); }
    else { const t = String(v).trim(); const n = /^\d{1,3}([.,]\d{1,2})?$/.test(t) ? Number(t.replace(',', '.')) : NaN;
      if (!(n >= 0) || n > KL_BUNGA_MAKS) tolak = 'Bunga modal ditulis dalam persen per tahun, 0 sampai ' + KL_BUNGA_MAKS + ' (6 = 6 % setahun, 0 = mati) — kosong = bawaan ' + KL_BUNGA_BAWAAN + ' %';
      else { data.bungaModalPersen = Math.round(n * 100) / 100; ubah.push(n ? 'bunga modal ' + klPctTeks(data.bungaModalPersen) + ' per tahun' : 'bunga modal mati'); } } }
  if (!tolak && isi && isi.targetMargin) { const tm = Object.assign({}, lama.targetMargin || {});
    KL_JENIS.forEach((j) => { if (tolak || !(j.id in isi.targetMargin)) return; const v = isi.targetMargin[j.id]; if (ugKosong(v)) { delete tm[j.id]; ubah.push('target ' + j.nama.toLowerCase() + ' bawaan'); return; }
      const n = ugAngka(v); if (!(n > 0) || n > KL_TARGET_MAKS) { tolak = 'Target margin ' + j.nama.toLowerCase() + ' ditulis dalam persen: lebih dari 0 sampai ' + KL_TARGET_MAKS + ' (2,5 = 2,5 %) — kosong = bawaan 3 bulan'; return; }
      tm[j.id] = Math.round(n * 100) / 100; ubah.push('target ' + j.nama.toLowerCase() + ' ' + klPctTeks(tm[j.id])); });
    data.targetMargin = tm; }
  if (tolak) return { tolak };
  if (!ubah.length) return { tolak: 'Tidak ada yang diubah' };
  return { dokumen: [{ koleksi: 'aturanToko', data }], patch: { aturKpi: null, kabar: 'Setelan tersimpan — ' + ubah.join(' · '), kabarAwas: false } };
}

// ---------- 1 · 2 · 3 · 5 : tiga margin satu bulan ----------
const KL_KATA_PAJAK = /(^|[^a-z])(pph|pajak)([^a-z]|$)/i;
const KL_KATA_PPH = /(^|[^a-z])pph([^a-z]|$)/i;
// T3 (perburuan bug 2 Des 2026): pajak yang jelas BUKAN PPh final (PBB / pajak rumah & tanah, kendaraan, reklame, restoran & hotel) tidak mengurangi PPh —
// dulu "Bayar pajak rumah" ikut dianggap PPh yang sudah dibayar. Yang bertulis "PPh" selalu dihitung; "setor pajak Oktober" tetap dihitung.
const KL_BUKAN_PPH = /(^|[^a-z])(pbb|bumi|bangunan|rumah|tanah|kendaraan|motor|mobil|stnk|bpkb|reklame|restoran|hotel)([^a-z]|$)/i;
/**
 * Uang keluar toko bulan itu yang keterangannya menyebut pajak / PPh — SUDAH ada di biaya toko (mesin), jadi tidak dipotong lagi di baris "sesudah PPh".
 * Tebakan kata tidak disembunyikan: daftar = yang dianggap PPh, bukan = bertulis pajak tetapi pajak lain (tidak dihitung); sebut* = kalimat pendeknya.
 */
export function klPajakDiBiaya(key) {
  const awal = key + '-01', akhir = akhirBulanIso(key); let rp = 0, n = 0; const daftar = [], bukan = [];
  ambilPengeluaranHarian().forEach((h) => { const ket = String(h.keterangan || '');
    if (!(h.kategori === 'toko' || h.kategori === 'tokoDompet') || !h.tanggal || h.tanggal < awal || h.tanggal > akhir || !KL_KATA_PAJAK.test(ket)) return;
    const c = { tanggal: h.tanggal, ket: ket.slice(0, 60), n: Number(h.nominal) || 0 };
    if (!KL_KATA_PPH.test(ket) && KL_BUKAN_PPH.test(ket)) { bukan.push(c); return; }
    daftar.push(c); rp += c.n; n += 1; });
  const sebut = (L) => L.slice(0, 4).map((c) => c.ket + ' ' + tanggalPendek(c.tanggal) + ' ' + RP(c.n)).join('; ') + (L.length > 4 ? '; +' + (L.length - 4) + ' catatan lagi' : '');
  return { rp, n, daftar, bukan, sebutDaftar: sebut(daftar), sebutBukan: sebut(bukan) };
}
/**
 * Tiga margin satu bulan + per jenis + pembanding BPS. Semua rupiah dari keManaLabaKotor (kartu "Laba kotor → ke mana", mesin laba Laporan) dan jenisBulan
 * (Per jenis). menutup = identitas laba usaha → laba bersih benar sampai rupiah DAN per jenis menutup ke laba kotor (bila rinciannya ada).
 */
export function klMarginBulan(key, kini) {
  const K = keManaLabaKotor(key, kini); const L = K.L || {}; const omzet = Number(L.omzetHitung) || 0;
  const mdr = K.pilah && isFinite(Number(K.pilah.mdr)) ? Number(K.pilah.mdr) : 0; const lk = Number(L.lebihKurangKas) || 0;
  // aset tetap (owner 26 Nov 2026): penyusutan = biaya usaha; uang keluar yang dipindah jadi aset bukan biaya lagi (asetEA = 0 tanpa aset)
  const asetPen = Number(L.penyusutan) || 0, asetDari = Number(L.asetDariBiaya) || 0;
  const labaKotor = K.labaKotor; const labaUsaha = K.labaKotor - K.biayaToko - K.biayaKaryawan + K.susut - asetPen + asetDari; const labaBersih = K.labaBersih;
  const identitas = { usaha: labaUsaha, hapus: K.hapusBuku, lebihKurang: lk, bersih: labaBersih, beda: labaUsaha - K.hapusBuku + lk - labaBersih };
  const tutupUsaha = Math.abs(identitas.beda) < 0.5;
  // PPh final: perkiraan modul pajak (owner saja); yang sudah dibayar dari laci & dicatat sebagai uang keluar toko sudah memotong laba bersih
  let P = { pph: null, lengkap: false }; try { P = pjPerkiraanBulan(key, kini); } catch (e) { P = { pph: null, lengkap: false, galat: String((e && e.message) || e) }; }
  const D = klPajakDiBiaya(key); const pph = P.pph === null || P.pph === undefined ? null : Math.round(P.pph); const potong = pph === null ? null : Math.max(0, pph - D.rp);
  const sesudahPph = pph === null ? null : labaBersih - potong;
  const J = jenisBulan(key, kini); const jenis = J.diarsip ? [] : J.jenis.map((g) => ({ id: g.id, nama: g.nama, omzet: g.omzet, margin: g.margin, pct: g.pct, markup: klMarkup(g.pct), keadaan: g.keadaan, kg: g.kg, nBaris: g.nBaris }));
  const ecer = J.diarsip ? null : J.jenis.filter((g) => g.id !== 'karung').reduce((a, g) => ({ omzet: a.omzet + g.omzet, margin: a.margin + (g.margin || 0), ada: a.ada || g.margin !== null }), { omzet: 0, margin: 0, ada: false });
  const grosir = J.diarsip ? null : J.jenis.find((g) => g.id === 'karung');
  const pctGrosir = grosir && grosir.margin !== null ? klPct(grosir.margin, grosir.omzet) : null; const pctEcer = ecer && ecer.ada ? klPct(ecer.margin, ecer.omzet) : null;
  const tangga = [
    { id: 'kotor', nama: 'Margin laba kotor', rp: labaKotor, pct: klPct(labaKotor, omzet), ket: 'laba kotor ÷ omzet ber-HPP' },
    { id: 'usaha', nama: 'Margin laba usaha', rp: labaUsaha, pct: klPct(labaUsaha, omzet), ket: 'laba kotor − biaya toko − biaya karyawan − potongan QRIS − susut & selisih stok' + (asetPen || asetDari ? ' − penyusutan aset tetap' + (asetDari ? ' + uang keluar yang jadi aset' : '') : '') },
    { id: 'bersih', nama: 'Margin laba bersih', rp: labaBersih, pct: klPct(labaBersih, omzet), ket: 'laba bersih mesin (Laporan › Laba)' },
  ].concat(pph === null ? [] : [{ id: 'pph', nama: 'Sesudah perkiraan PPh final', rp: sesudahPph, pct: klPct(sesudahPph, omzet), ket: PJ_LABEL + ' · PPh ' + RP(pph) + (D.rp ? ' − sudah dicatat di uang keluar ' + RP(D.rp) + ' = dipotong ' + RP(potong) + ' (dianggap PPh: ' + D.sebutDaftar + ')' : '')
    + (D.bukan.length ? ' · tidak dihitung sebagai PPh (pajak lain): ' + D.sebutBukan : '') + (P.lengkap ? '' : ' · omzet tahun ini belum lengkap') }]);
  tangga.forEach((t) => { t.markup = klMarkup(t.pct); });
  const rincianUsaha = [['Laba kotor', labaKotor], ['Biaya toko (tanpa potongan QRIS)', -(K.biayaToko - mdr)], ['Biaya karyawan', -K.biayaKaryawan]].concat(mdr ? [['Potongan QRIS', -mdr]] : []).concat([['Susut & selisih stok', K.susut]]).concat(asetDari ? [['Uang keluar dipindah jadi aset tetap', asetDari]] : []).concat(asetPen ? [['Penyusutan aset tetap', -asetPen]] : []).concat([['Laba usaha', labaUsaha]])
    .concat(K.hapusBuku ? [['Hapus buku piutang', -K.hapusBuku]] : []).concat(lk ? [['Lebih/kurang kas', lk]] : []).concat([['Laba bersih', labaBersih]]).map((r) => ({ nama: r[0], n: r[1] }));
  return { key, nama: K.nama || lpNamaBulan(key), berjalan: K.berjalan, final: K.final, diarsip: !!K.diarsip, tanpaCatatan: !!K.tanpaCatatan, omzet, omzetTanpaHpp: Number(L.omzetTanpaHpp) || 0,
    labaKotor, labaUsaha, labaBersih, mdr, pph, pajakDiBiaya: D, potongPph: potong, sesudahPph, tangga, rincianUsaha, identitas, tutupUsaha,
    jenis, jenisMenutup: J.diarsip ? null : J.menutup, jenisKalimat: J.kalimat, jenisArsip: !!J.diarsip,
    bps: { grosir: KL_BPS.grosir, eceran: KL_BPS.eceran, tokoGrosir: pctGrosir, tokoEcer: pctEcer, markupGrosir: klMarkup(pctGrosir), markupEcer: klMarkup(pctEcer), sumber: KL_BPS.sumber, pendek: KL_BPS.pendek },
    menutup: tutupUsaha && (J.diarsip || J.menutup === true), sumber: 'Laporan › Laba (laba kotor → ke mana · per jenis)' };
}

// ---------- 4 · target margin per jenis & saran harga di katalog ----------
const klGeserBulan = geserBulan;   // DB-13: satu rumus (inti/format.js)
/** Target margin per jenis: owner (aturanToko/kpiLaba) atau BAWAAN = margin terwujud 3 bulan terakhir (awal bulan ke-2 sebelum ini → hari ini) dari mesin. */
export function klTargetMargin(kini) { const iso = hariIniIso(kini); return ingatPerVersi('klTargetMargin|' + iso, () => klTargetMarginHitung(iso)); }
function klTargetMarginHitung(iso) {
   const dari = klGeserBulan(iso.slice(0, 7), -2) + '-01'; const A = klAtur(); const R = lpJenisRentang(dari, iso);
  const out = {}; KL_JENIS.forEach((j) => { const g = R.jenis.find((x) => x.id === j.id); const bawaan = g && g.margin !== null && g.omzet > 0 ? g.margin / g.omzet * 100 : null;
    const own = A.targetMargin[j.id]; out[j.id] = { id: j.id, nama: j.nama, pct: own !== undefined ? own : bawaan, dariOwner: own !== undefined, bawaan, bawaanTeks: bawaan === null ? 'belum ada jualan ber-modal 3 bulan ini' : 'margin terwujud ' + klPctTeks(bawaan) + ' (' + tanggalPendek(dari) + ' – ' + tanggalPendek(iso) + ')' }; });
  return { dari, sampai: iso, jenis: out, menutup: R.menutup };
}
/** Jenis yang digerakkan satu baris katalog: literan · kemasan (< 25 kg) · karung (karung utuh ≥ 25 kg) · per kg = repack (+ karung utuh bila merek itu tanpa harga karung utuh sendiri). */
export function klJenisKatalog(b, adaKarungUtuh) {
  const id = String(b && b.st ? b.st.id : ''); if (id === 'L') return ['literan']; if (id === 'S') return adaKarungUtuh ? ['repack'] : ['repack', 'karung'];
  const u = Number(id.slice(1)); return u >= 25 ? ['karung'] : ['kemasan'];
}
/**
 * Saran per baris katalog Harga (hgSemua): margin & mark-up harga sekarang (dari modal satuan yang SAMA dengan katalog) + harga saran tiap jenis yang digerakkannya.
 * T = klTargetMargin(kini). Tanpa modal / tanpa target = tanpa saran (disebut). Harga TIDAK berubah — ini cuma saran.
 */
export function klSaranBaris(b, T, S) {
  const atur = (S && S.atur) || aturHarga(); const ku = S && S.baris ? S.baris.some((x) => x.merk === b.merk && x.st.id !== 'S' && x.st.id !== 'L' && Number(x.st.id.slice(1)) >= 25 && x.n > 0) : false;
  const pctKini = b.modalUnit > 0 && b.n > 0 ? (b.n - b.modalUnit) / b.n * 100 : null;
  const saran = klJenisKatalog(b, ku).map((jid) => { const t = T.jenis[jid]; const h = t && t.pct !== null ? klHargaSaran(b.modalUnit, t.pct, atur[b.st.bulat]) : null;
    const satu = b.st.id === 'S' && jid === 'karung' ? 50 : 1;   // harga karung utuh dari harga per kg × 50 kg (hargaKarungUtuh mesin)
    return { jenis: jid, nama: t ? t.nama : jid, target: t ? t.pct : null, dariOwner: !!(t && t.dariOwner), markup: klMarkup(t ? t.pct : null), harga: h, beda: h !== null && b.n > 0 ? h - b.n : null, karungUtuh: satu === 50 ? (h !== null ? h * 50 : null) : null }; });
  return { k: b.k, modal: b.modalUnit, harga: b.n, pctKini, markupKini: klMarkup(pctKini), saran, tanpaModal: !(b.modalUnit > 0) };
}

// ---------- 6 · GMROI per merek ----------
/** Laba kotor merek bulan itu (merekBulan) ÷ rata-rata nilai stok merek di bulan itu (umNilaiRata — buku per tanggal, sampai hari ini untuk bulan berjalan). */
export function klGmroi(key, kini) { const iso = hariIniIso(kini); return ingatPerVersi('klGmroi|' + key + '|' + iso, () => klGmroiHitung(key, kini)); }
function klGmroiHitung(key, kini) {
  const M = merekBulan(key, kini); const iso = hariIniIso(kini); const awal = key + '-01'; const akhir = akhirBulanIso(key); const sampai = akhir < iso ? akhir : iso;
  if (M.diarsip) return { key, nama: M.nama, diarsip: true, daftar: [], kalimat: M.kalimat };
  if (sampai < awal) return { key, nama: M.nama, daftar: [], kalimat: 'Bulan ini belum mulai' };
  const S = umNilaiRata(awal, sampai); const nilai = {}; Object.keys(S.buku).forEach((k) => { const m = lpMerekBuku(k); if (!m) return; const o = nilai[m] || (nilai[m] = { rp: 0, kg: 0 }); o.rp += S.buku[k].rp; o.kg += S.buku[k].kg; });
  let lk = 0, ln = 0; const daftar = M.merek.map((g) => { const v = nilai[g.merek] || { rp: 0, kg: 0 }; const gm = g.margin !== null && v.rp > 0.5 ? g.margin / v.rp : null; if (gm !== null) { lk += g.margin; ln += v.rp; }
    return { merek: g.merek, laba: g.margin, nilaiRata: v.rp, kgRata: v.kg, gmroi: gm, keadaan: g.margin === null ? 'tanpaLaba' : v.rp > 0.5 ? 'ada' : 'tanpaStok' }; })
    .sort((a, b) => (b.gmroi === null ? -1e9 : b.gmroi) - (a.gmroi === null ? -1e9 : a.gmroi) || a.merek.localeCompare(b.merek));
  const total = ln > 0 ? lk / ln : null;
  return { key, nama: M.nama, berjalan: M.berjalan, dari: awal, sampai, nHari: S.n, daftar, total, labaDihitung: lk, nilaiDihitung: ln,
    kalimat: total === null ? 'GMROI belum bisa dihitung — belum ada merek yang punya laba kotor dan stok bulan ini' : 'Tiap Rp1.000 modal yang rata-rata tertanam di stok menghasilkan ' + RP(Math.round(total * 1000)) + ' laba kotor dalam ' + S.n + ' hari (' + tanggalPendek(awal) + ' – ' + tanggalPendek(sampai) + ')' };
}
/** GMROI untuk layar: "0,42×" (laba kotor per Rp1 stok sebulan). */
export const klGmroiTeks = (g) => (g === null || g === undefined || !isFinite(g) ? '—' : String(Math.round(g * 100) / 100).replace('.', ',') + '×');

// ---------- 7 · siklus uang ----------
/** Hari stok + hari bon pelanggan tertagih − hari bayar pemasok. Bagian yang belum bisa dihitung DISEBUT (keadaan 'belum'), tidak dianggap 0. */
export function klSiklusUang(kini) {
  const U = umRingkas(kini); const T = tertagihBon(kini); const B = bpHariBayar(kini, T.hari);
  const hariStok = U.putaranMerek > 0 && U.periode && U.periode.n > 0 ? U.periode.n / U.putaranMerek : null;
  const bagian = [{ id: 'stok', nama: 'Hari stok', hari: hariStok, tanda: 1, ket: hariStok === null ? 'perputaran belum bisa dihitung' : 'periode ' + U.periode.n + ' hari ÷ perputaran ' + String(Math.round(U.putaranMerek * 10) / 10).replace('.', ',') + '×', sumber: 'Stok › Umur & putaran', tujuan: { ke: 'stok', tab: 'umur' } },
    { id: 'tagih', nama: 'Hari bon pelanggan tertagih', hari: T.rataHari, tanda: 1, ket: T.rataHari === null ? 'belum ada bon yang lunas ditagih' : T.tertagih.n + ' bon lunas, ' + T.hari + ' hari terakhir (penjualan tunai tidak ikut)', sumber: 'Pelanggan › Bon', tujuan: { ke: 'pelanggan', keluarga: 'bon' } },
    { id: 'bayar', nama: 'Hari bayar pemasok', hari: B.rataHari, tanda: -1, ket: B.rataHari === null ? 'belum ada pembayaran bon pemasok yang menunjuk bonnya' : B.total.n + ' pembayaran, ' + B.hari + ' hari terakhir', sumber: 'Harga & Pemasok › Bon pemasok', tujuan: { ke: 'harga', keluarga: 'bon' } }];
  const kurang = bagian.filter((x) => x.hari === null); const hari = kurang.length ? null : bagian.reduce((a, x) => a + x.tanda * x.hari, 0);
  return { hari, bagian, keadaan: kurang.length ? 'belum' : 'ada', kurang: kurang.map((x) => x.nama),
    kalimat: hari === null ? 'Siklus uang belum bisa dihitung — ' + kurang.map((x) => x.nama.toLowerCase() + ': ' + x.ket).join(' · ')
      : 'Uang toko berputar ' + klSiklusTeks(hari) + ': beras ' + klHari(hariStok) + ' di rak + bon ' + klHari(T.rataHari) + ' baru tertagih − pemasok dibayar ' + klHari(B.rataHari) + ' sesudah datang' + (hari < 0 ? ' — pemasok membiayai stok ±' + klHari(-hari) : '') };
}
/** LH-11: siklus uang bisa negatif (pemasok dibayar lebih lama dari beras + bon berputar) — tulis "−4,9 hari", bukan "±-4,9 hari". */
export const klSiklusTeks = (hari) => (hari < 0 ? '−' : '±') + String(Math.round(Math.abs(hari) * 10) / 10).replace('.', ',') + ' hari';
const klHari = (h) => (h === null || !isFinite(h) ? '—' : String(Math.round(h * 10) / 10).replace('.', ',') + ' hari');

// ---------- P1 · KPI per kg, stok dalam RUPIAH & deret bulanan (owner 27 Nov 2026, sensus ulang 27 Nov: A112 · A113 · A114 · A115 · A130) ----------
// Tidak ada rumus uang baru: margin % = klMarginBulan apa adanya (Laporan › Laba), per kg = merekRentang (Per merek, ÷ kg nota bermodal = aturan Laporan › Biaya),
// nilai stok = klModalTertahan (rata-rata nilai modal stok beras karung + kemasan, angka yang SAMA dengan "modal tertahan di stok"), HPP = modal barang terjual
// (merekRentang semua.hpp: modal tersimpan di nota − modal retur utuh). Yang dihitung di sini hanya PERBANDINGANNYA: perputaran = HPP ÷ nilai stok rata-rata,
// disetahunkan × 365 ÷ hari; hari stok = nilai stok rata-rata ÷ HPP per hari; target hari stok = setelan owner aturanToko/stokUmur (bawaan 7–14 hari).
const klGeserMinggu = (senin, n) => klGeserHari(senin, 7 * n);
/** STOK DALAM RUPIAH untuk [dari, sampai] (A114 · A115). Belum bisa dihitung (tanpa modal terjual / tanpa stok / tahun sudah ditutup buku) = null + kalimat, bukan 0. */
export function klStokRp(kini, dari, sampai) {
  const MT = klModalTertahan(kini, dari, sampai); const A = umAtur(); const T = { min: A.targetHariMin, maks: A.targetHariMaks, dariOwner: A.dariOwner, teks: A.targetHariMin + '–' + A.targetHariMaks + ' hari' + (A.dariOwner ? '' : ' (bawaan)') };
  const dasar = { dari: MT.dari, sampai: MT.sampai, nHari: MT.nHari, target: T, tujuanAtur: { ke: 'stok', tab: 'umur' } };
  if (!MT.nHari) return Object.assign(dasar, { rata: null, hpp: null, hari: null, putaran: null, putaranTahun: null, status: null, kalimat: MT.kalimat });
  const R = merekRentang(MT.dari, MT.sampai); if (R.arsip) return Object.assign(dasar, { diarsip: true, rata: null, hpp: null, hari: null, putaran: null, putaranTahun: null, status: null, kalimat: 'Rentang ini menyentuh tahun yang sudah ditutup buku — nota & stok per harinya ikut arsip.' });
  const hpp = R.semua.hpp; const rata = MT.rata; const n = MT.nHari; const hppHari = hpp > 0 ? hpp / n : null;
  const hari = hppHari !== null && rata > 0.5 ? rata / hppHari : null; const putaran = hpp > 0 && rata > 0.5 ? hpp / rata : null; const tahun = putaran !== null ? putaran * 365 / n : null;
  const status = hari === null ? null : hari < T.min ? 'tipis' : hari > T.maks ? 'diam' : 'pas';
  const rentang = tanggalPendek(MT.dari) + (MT.dari !== MT.sampai ? ' – ' + tanggalPendek(MT.sampai) : '');
  return Object.assign(dasar, { rata, kini: MT.kini, hpp, hppHari, hari, putaran, putaranTahun: tahun, status, sampel: MT.sampel, nTitik: MT.nTitik,
    rumus: 'Hari stok = rata-rata nilai modal stok ' + RP(Math.round(rata)) + ' ÷ modal barang terjual per hari ' + (hppHari === null ? '—' : RP(Math.round(hppHari))) + ' · perputaran = modal terjual ÷ nilai stok rata-rata, disetahunkan × 365 ÷ ' + n + ' hari' + (MT.sampel ? ' · nilai stok dari ' + MT.nTitik + ' titik hari' : ''),
    kalimat: hari === null ? (hpp > 0 ? 'Belum ada stok bernilai di ' + rentang + ' — hari stok belum bisa dihitung.' : 'Belum ada barang bermodal yang terjual di ' + rentang + ' — hari stok belum bisa dihitung.')
      : 'Stok ' + rentang + ' rata-rata cukup untuk ' + klHari(hari) + ' jualan (target ' + T.teks + ')' + (status === 'tipis' ? ' — STOK TIPIS' : status === 'diam' ? ' — modal kebanyakan diam di gudang' : ' — pas') + '; berputar ' + String(Math.round(tahun * 10) / 10).replace('.', ',') + '× setahun.' });
}
/** Deret per minggu Senin–Minggu (A115 tren mingguan): klStokRp tiap minggu, n minggu terakhir (minggu ini sampai hari ini). */
export function klStokRpMinggu(kini, n) {
  const iso = hariIniIso(kini); const p = catatanPertama() || iso; const senin = lpSenin(iso); const out = [];
  for (let i = (n || 8) - 1; i >= 0; i--) { const a = klGeserMinggu(senin, -i); const b = klGeserHari(a, 6);
    out.push(b < p ? { awal: a, label: tanggalPendek(a).replace(/ \d{4}$/, ''), sebelum: true } : Object.assign({ awal: a, label: tanggalPendek(a).replace(/ \d{4}$/, ''), berjalan: i === 0 }, klStokRp(kini, a, b))); }
  return out;
}
/** Per kg satu BULAN (A112 · A3; Dasbor "Margin & target"): untung · HPP · harga jual per kg se-toko (merekRentang semua = Laporan › Biaya untuk bulan penuh), bulan
 *  lalu, merek yang untung per kg-nya di bawah target (setelan Harga). Tanpa kg bermodal = null, bukan Rp0. */
export function klKgBulan(key, kini) {
  const iso = hariIniIso(kini); const awal = key + '-01'; const akhir = akhirBulanIso(key); const sampai = akhir < iso ? akhir : iso; const T = lpTargetKg(); const nama = lpNamaBulan(key);
  const kL = klGeserBulan(key, -1); const dasar = { key, nama, target: T, tujuan: { ke: 'laporan', keluarga: 'laba', bulan: key }, tujuanAtur: { ke: 'harga', keluarga: 'katalog' } };
  if (sampai < awal) return Object.assign(dasar, { marginKg: null, hppKg: null, jualKg: null, bawah: [], nBawah: 0, kalimat: nama + ' belum mulai' });
  const R = merekRentang(awal, sampai); if (R.arsip) return Object.assign(dasar, { diarsip: true, marginKg: null, hppKg: null, jualKg: null, bawah: [], nBawah: 0, kalimat: 'Rincian ' + nama + ' ikut arsip tutup buku.' });
  const RL = merekRentang(kL + '-01', akhirBulanIso(kL)); const S = R.semua; const SL = RL.arsip ? null : RL.semua;
  const beras = Object.keys(R.merek).map((m) => R.merek[m]); const bawah = beras.filter((g) => lpStatusKg(g, T) === 'bawah').sort((a, b) => b.kgHitung - a.kgHitung || a.merek.localeCompare(b.merek));
  return Object.assign(dasar, { berjalan: key === iso.slice(0, 7), sampai, marginKg: S.marginKg, hppKg: S.hppKg, jualKg: S.jualKg, kgHitung: S.kgHitung, kg: S.kg,
    lalu: SL ? { key: kL, nama: lpNamaBulan(kL), pendek: lpBulanPendek(kL), marginKg: SL.marginKg, hppKg: SL.hppKg, jualKg: SL.jualKg } : null, beda: SL && S.marginKg !== null && SL.marginKg !== null ? S.marginKg - SL.marginKg : null,
    bawah: bawah.map((g) => ({ merek: g.merek, marginKg: g.marginKg, kg: g.kgHitung })), nBawah: bawah.length, nCapai: beras.filter((g) => lpStatusKg(g, T) === 'capai').length,
    kalimat: S.marginKg === null ? 'Belum ada nota bermodal ' + nama + ' — untung per kg belum bisa dihitung.' : 'Untung ' + RP(Math.round(S.marginKg)) + '/kg (HPP ' + RP(Math.round(S.hppKg)) + '/kg, jual ' + RP(Math.round(S.jualKg)) + '/kg)' + (T.rp > 0 ? ' · ' + bawah.length + ' merek di bawah target ' + RP(T.rp) + '/kg' : '') });
}
/**
 * DERET BULANAN berdampingan (A113 margin % · A112/A130 per kg · A114 perputaran rupiah): n bulan terakhir (bawaan 6) — margin kotor / usaha / bersih % (klMarginBulan),
 * grosir & ecer % (pembanding BPS kartu Margin), untung · HPP · jual per kg se-toko, perputaran setahun & hari stok (klStokRp), + untung & HPP per kg PER MEREK per bulan
 * untuk `nMerek` merek dengan kg terbanyak di deret itu. Bulan sebelum catatan pertama = sebelum; bulan yang ditutup buku = diarsip (disebut).
 */
export function klDeretBulan(kini, n, nMerek) {
  const iso = hariIniIso(kini); const p = catatanPertama() || iso; const N = n || 6; const T = lpTargetKg(); const kg = {}; const per = {};
  const bulan = []; for (let i = N - 1; i >= 0; i--) { const key = klGeserBulan(iso.slice(0, 7), -i); const akhir = akhirBulanIso(key); const sampai = akhir < iso ? akhir : iso;
    if (akhir < p) { bulan.push({ key, pendek: lpBulanPendek(key), nama: lpNamaBulan(key), sebelum: true }); continue; }
    let M = null; try { M = klMarginBulan(key, kini); } catch (e) { M = { galat: String((e && e.message) || e) }; }
    const R = merekRentang(key + '-01', sampai); const tg = (id) => (M && !M.galat ? (M.tangga.find((x) => x.id === id) || {}).pct : null);
    if (!R.arsip) Object.keys(R.merek).forEach((m) => { const g = R.merek[m]; kg[m] = (kg[m] || 0) + (g.kgHitung || 0); (per[m] = per[m] || {})[key] = { marginKg: g.marginKg, hppKg: g.hppKg, kg: g.kgHitung }; });
    const S = klStokRp(kini, key + '-01', akhir);
    bulan.push({ key, pendek: lpBulanPendek(key), nama: lpNamaBulan(key), berjalan: key === iso.slice(0, 7), final: M && !M.galat ? !!M.final : false, diarsip: !!R.arsip || !!(M && M.diarsip), galat: M && M.galat ? M.galat : '',
      kotor: tg('kotor'), usaha: tg('usaha'), bersih: tg('bersih'), grosir: M && !M.galat ? M.bps.tokoGrosir : null, ecer: M && !M.galat ? M.bps.tokoEcer : null, omzet: M && !M.galat ? M.omzet : null,
      marginKg: R.arsip ? null : R.semua.marginKg, hppKg: R.arsip ? null : R.semua.hppKg, jualKg: R.arsip ? null : R.semua.jualKg, putaranTahun: S.putaranTahun, hariStok: S.hari, statusStok: S.status, nilaiStok: S.rata }); }
  const merek = Object.keys(kg).filter((m) => kg[m] > 0).sort((a, b) => kg[b] - kg[a] || a.localeCompare(b)).slice(0, nMerek || 8)
    .map((m) => ({ merek: m, kg: kg[m], bulan: bulan.map((b) => { const x = per[m] && per[m][b.key]; return x ? { key: b.key, marginKg: x.marginKg, hppKg: x.hppKg, kg: x.kg, status: lpStatusKg(x, T) } : { key: b.key, marginKg: null, hppKg: null, kg: 0, status: null }; }) }));
  const A = umAtur();
  return { bulan, merek, target: T, targetStok: { min: A.targetHariMin, maks: A.targetHariMaks, dariOwner: A.dariOwner }, sumber: 'Laporan › Laba (margin %) · Per merek (per kg) · modal tertahan di stok (nilai stok)',
    rumus: 'Margin % = ÷ omzet bermodal (kartu Margin & mark-up) · per kg = ÷ kg nota bermodal (Laporan › Biaya) · perputaran = modal terjual ÷ rata-rata nilai modal stok, disetahunkan · hari stok = nilai stok ÷ modal terjual per hari' };
}

// ---------- 8 · omzet hari ini vs target harian ----------
/** Bagian hari toko yang sudah lewat (jam cincin Ringkasan JAM_BUKA–JAM_TUTUP, WIB perangkat): 0 sebelum buka, 1 sesudah tutup. */
export function klBagianHari(kini) { const d = new Date(kini || Date.now()); const j = d.getHours() + d.getMinutes() / 60; return Math.max(0, Math.min(1, (j - JAM_BUKA) / (JAM_TUTUP - JAM_BUKA))); }
/**
 * Omzet hari ini (rekapHari — Laporan › Harian) dibanding target harian owner, atau BAWAAN omzet impas per hari (titikImpas — Laporan › Biaya).
 * Lampu: HIJAU = target tercapai · KUNING = belum tercapai tapi sesuai laju jam (omzet ≥ target × bagian hari yang lewat) · MERAH = di bawah laju.
 * Laju jam supaya pagi hari tidak selalu merah (alarm yang selalu menyala akan diabaikan).
 */
export function klTargetHari(kini) {
  const iso = hariIniIso(kini); const R = rekapHari(iso); const A = klAtur(); let bawaan = null, bawaanTeks = '';
  try { const K = kendaliBulan(iso.slice(0, 7), kini); const T = titikImpas(K, kini); bawaan = T.omzetImpasHari; bawaanTeks = bawaan === null ? 'omzet impas belum bisa dihitung (' + T.teks + ')' : 'omzet impas per hari ' + RP(bawaan) + ' (Laporan › Biaya)'; } catch (e) { bawaanTeks = 'omzet impas galat: ' + String((e && e.message) || e); }
  const target = A.targetHarian > 0 ? A.targetHarian : bawaan; const omzet = R.omzet || 0; const bagian = klBagianHari(kini);
  if (!(target > 0)) return { iso, omzet, target: null, dariOwner: false, lampu: 'tanpa', bawaan, bawaanTeks, teks: 'Target harian belum ada — ' + bawaanTeks + '. Atur di Menu › Toko ini › Target & ambang.', sumber: 'Laporan › Harian', tujuan: { ke: 'laporan', keluarga: 'harian', hari: iso } };
  const laju = Math.round(target * bagian); const lampu = omzet >= target ? 'hijau' : omzet >= laju ? 'kuning' : 'merah';
  return { iso, omzet, target, dariOwner: A.targetHarian > 0, bawaan, bawaanTeks, bagian, laju, persen: klPct(omzet, target), kurang: Math.max(0, target - omzet), lampu, sumber: 'Laporan › Harian', tujuan: { ke: 'laporan', keluarga: 'harian', hari: iso },
    teks: lampu === 'hijau' ? 'Target ' + RP(target) + ' tercapai — omzet ' + RP(omzet) + ' (' + klPctTeks(klPct(omzet, target)) + ')' : lampu === 'kuning' ? 'Sesuai laju jam: ' + RP(omzet) + ' dari ' + RP(target) + ' — kurang ' + RP(target - omzet) + ' sampai tutup'
      : 'Di bawah laju jam: ' + RP(omzet) + ', seharusnya sudah ±' + RP(laju) + ' dari target ' + RP(target) + ' — kurang ' + RP(target - omzet),
    targetTeks: A.targetHarian > 0 ? 'target owner' : 'bawaan: ' + bawaanTeks };
}

// ---------- 9 · ambang kas minimum ----------
/** Kas = isi tempat uang sekarang layar Uang (ugIsiSekarang: titik kas + gerakan + catatan sesudah tutup), keempat tempat (laci + brankas + rekening + amplop). Ambang 0 = mati. Titik kas belum disetel = belum bisa dibandingkan (disebut). */
export function klKasMinimum() {
  const A = klAtur(); const S = ugIsiSekarang(); const tempat = ['laci', 'brankas', 'rekening', 'amplop'].map((id) => ({ id, nama: ugNamaTempat(id), n: S.ada ? S[id] : null }));
  if (!(A.kasMinimum > 0)) return { nyala: false, batas: 0, kas: S.ada ? S.total : null, tempat, teks: 'Ambang kas minimum mati — atur di Menu › Toko ini › Target & ambang', sumber: 'Uang › Pindah uang' };
  if (!S.ada) return { nyala: true, batas: A.kasMinimum, kas: null, tempat, bawah: null, teks: 'Kas belum bisa dibandingkan — titik kas belum disetel (Uang › Tutup hari)', sumber: 'Uang › Pindah uang' };
  const bawah = S.total < A.kasMinimum;
  return { nyala: true, batas: A.kasMinimum, kas: S.total, tempat, bawah, kurang: bawah ? A.kasMinimum - S.total : 0, titik: S.teksTitik, sumber: 'Uang › Pindah uang', tujuan: { ke: 'uang', keluarga: 'pindah' },
    teks: bawah ? 'Kas ' + RP(S.total) + ' DI BAWAH ambang ' + RP(A.kasMinimum) + ' — kurang ' + RP(A.kasMinimum - S.total) + ' (laci + brankas + rekening + amplop)' : 'Kas ' + RP(S.total) + ' di atas ambang ' + RP(A.kasMinimum) };
}

// ---------- 11 · bon dalam kg beras ----------
/** Modal per kg stok karung sekarang = Σ (sisa × modal per kg buku) ÷ Σ sisa — nilai yang sama dengan neraca (hppTerakhirPerKg). null bila tak ada stok. */
export function klModalPerKg() {
  const B = ingatStokKarung(); let kg = 0, rp = 0; Object.keys(B).forEach((k) => { const x = B[k]; const s = Number(x.sisaKg) || 0; if (!(s > 0)) return; kg += s; rp += s * (Number(x.hppTerakhirPerKg) || 0); });
  return { kg, rp, perKg: kg > 0 && rp > 0 ? rp / kg : null };
}
/** "bon Rp X ≈ Y kg beras pada modal Rp Z/kg". */
export function klBonKg(rp, M) {
  const m = M || klModalPerKg(); const n = Number(rp) || 0; if (!(m.perKg > 0)) return { rp: n, kg: null, perKg: null, teks: '' };
  const kg = n / m.perKg; return { rp: n, kg, perKg: m.perKg, teks: 'bon ' + RP(n) + ' ≈ ' + ANGKA(Math.round(kg)) + ' kg beras pada modal ' + RP(Math.round(m.perKg)) + '/kg' };
}

// ---------- 12 · kedatangan lewat batas HPP ----------
/** Kedatangan bulan itu yang HPP per kg-nya lebih dari batas owner (ckHppLewat, Barang masuk). */
export function klHppLewatBulan(key) { const L = ckHppLewat(key + '-01', akhirBulanIso(key)); return Object.assign({ key, nama: lpNamaBulan(key) }, L); }

// ---------- 10 · nota terbesar hari / minggu / bulan ----------
export const KL_RENTANG_NOTA = [['hari', 'Hari ini'], ['minggu', '7 hari'], ['bulan', 'Bulan ini']];
/** 10 nota terbesar (rwTerbesar — nota yang sama dengan Jual › Riwayat). rentang: hari | minggu (7 hari s.d. hari ini) | bulan (sejak tanggal 1). */
export function klNotaTerbesar(rentang, kini, n) {
  const iso = hariIniIso(kini); const geser = (d, k) => new Date(Date.UTC(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10) + k)).toISOString().slice(0, 10);
  const dari = rentang === 'minggu' ? geser(iso, -6) : rentang === 'bulan' ? iso.slice(0, 8) + '01' : iso;
  return Object.assign({ rentang: KL_RENTANG_NOTA.some((x) => x[0] === rentang) ? rentang : 'hari' }, rwTerbesar(dari, iso, n || 10));
}

// ---------- 15 · lama pemenuhan pesanan (ringkas untuk Dasbor) ----------
export const klLamaPesanan = (kini) => poLamaPenuhi(kini, 90);

// ---------- A121 · modal tertahan di stok dalam rupiah (owner 27 Nov 2026, paket sisa sensus) ----------
const KL_TITIK_MAKS = 62;   // rentang panjang (mis. Tahun ini) dirata-rata dari paling banyak 62 hari berjarak sama — disebut di kalimat, bukan diam-diam
const klGeserHari = (iso, n) => new Date(Date.UTC(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10) + n)).toISOString().slice(0, 10);
const klSelisihHari = (a, b) => Math.round((Date.UTC(+b.slice(0, 4), +b.slice(5, 7) - 1, +b.slice(8, 10)) - Date.UTC(+a.slice(0, 4), +a.slice(5, 7) - 1, +a.slice(8, 10))) / 86400000);
/** Nilai stok satu hari (modal yang tertanam): beras karung = sisa × modal per kg buku (cara nilai neraca & Umur & putaran), kemasan = sisa unit × modal rata-rata
 *  per unit (neraca). Buku minus dihitung 0 (tidak ada uang yang tertahan di barang yang tidak ada) — sama dengan umNilaiRata. → { rp, buku: { nama: rp } } */
function klNilaiStokHari(t) {
  const buku = {}; const kunci = {}; let rp = 0; const B = ingatStokKarung(t); Object.keys(B).forEach((k) => { const x = B[k]; const kg = Math.max(0, Number(x.sisaKg) || 0); if (!(kg > 0)) return; const v = kg * (Number(x.hppTerakhirPerKg) || 0); rp += v; const m = lpMerekBuku(k) || k; buku[m] = (buku[m] || 0) + v; kunci[k] = { rp: v, kg }; });
  const karungRp = rp;   // paket P3 (B48): nilai per BUKU karung (kunci) ikut dikembalikan — rumus yang sama, dipakai klModalDiam
  const K = ingatStokKemasan(t); Object.keys(K).forEach((k) => { const x = K[k]; const u = Math.max(0, Number(x.sisaUnit) || 0); if (!(u > 0)) return; const v = u * (Number(x.hppRataRataPerUnit) || 0); rp += v; const m = String(x.namaProduk || k) + ' ' + x.ukuranKemasan + ' kg'; buku[m] = (buku[m] || 0) + v; });
  return { rp, buku, kunci, karungRp };
}
/**
 * MODAL TERTAHAN DI STOK (A121): rata-rata nilai stok (beras karung + kemasan, nilai modal) per hari di [dari, sampai] × bunga modal % per tahun (setelan owner,
 * bawaan 6 %) × hari ÷ 365 = biaya modal periode itu — uang yang "diam" di gudang kalau dihitung seperti pinjaman / tabungan. BUKAN biaya di laba bersih (tidak
 * keluar dari laci) — angka bantu, disebut begitu. Sampai paling jauh hari ini; sebelum catatan pertama tidak dihitung. Rentang > 62 hari dirata-rata dari 62 titik
 * hari berjarak sama (disebut). Siklus uang (hari) ikut disebut supaya rupiahnya terbaca bersama lamanya uang berputar.
 */
export function klModalTertahan(kini, dari, sampai) {
  const iso = hariIniIso(kini); const p = catatanPertama() || iso; let a = String(dari || iso.slice(0, 8) + '01'); let b = String(sampai || iso); if (b > iso) b = iso; if (a < p) a = p;
  return ingatPerVersi('klModalTertahan|' + a + '|' + b, () => klModalTertahanHitung(a, b, iso));
}
function klModalTertahanHitung(a, b, iso) {
  const A = klAtur(); const bunga = A.bungaModal; const nHari = a <= b ? klSelisihHari(a, b) + 1 : 0;
  if (!nHari) return { dari: a, sampai: b, nHari: 0, bunga, dariOwner: A.bungaDariOwner, rata: null, kini: null, biaya: null, sebulan: null, buku: [], kalimat: 'Belum ada hari yang bisa dihitung di rentang ini.' };
  const langkah = Math.max(1, Math.ceil(nHari / KL_TITIK_MAKS)); const titik = []; for (let i = 0; i < nHari; i += langkah) titik.push(klGeserHari(a, i)); if (titik[titik.length - 1] !== b) titik.push(b);
  let jum = 0; const per = {}; titik.forEach((t) => { const X = klNilaiStokHari(t); jum += X.rp; Object.keys(X.buku).forEach((m) => { per[m] = (per[m] || 0) + X.buku[m]; }); });
  const rata = jum / titik.length; const akhir = klNilaiStokHari(b).rp; const biaya = bunga > 0 ? rata * bunga / 100 * nHari / 365 : 0; const sebulan = bunga > 0 ? rata * bunga / 100 / 12 : 0;
  const buku = Object.keys(per).map((m) => ({ nama: m, rata: per[m] / titik.length, biaya: bunga > 0 ? per[m] / titik.length * bunga / 100 * nHari / 365 : 0 })).filter((x) => x.rata > 0.5).sort((x, y) => y.rata - x.rata || x.nama.localeCompare(y.nama));
  const bTeks = klPctTeks(bunga) + ' per tahun' + (A.bungaDariOwner ? '' : ' (bawaan)');
  return { dari: a, sampai: b, nHari, nTitik: titik.length, sampel: langkah > 1, bunga, dariOwner: A.bungaDariOwner, rata, kini: akhir, biaya, sebulan, buku, sampaiHariIni: b === iso,
    rumus: 'Biaya modal = rata-rata nilai stok (beras karung + kemasan, nilai modal) × bunga ' + bTeks + ' × ' + nHari + ' hari ÷ 365' + (langkah > 1 ? ' · rata-rata dari ' + titik.length + ' titik hari berjarak ' + langkah + ' hari' : ''),
    kalimat: !(bunga > 0) ? 'Rata-rata ' + RP(Math.round(rata)) + ' modal tertahan di stok (' + tanggalPendek(a) + ' – ' + tanggalPendek(b) + '); bunga modal mati — atur di Menu › Toko ini › Target & ambang.'
      : 'Rata-rata ' + RP(Math.round(rata)) + ' modal tertahan di stok (' + tanggalPendek(a) + ' – ' + tanggalPendek(b) + ') — dengan bunga ' + bTeks + ' setara biaya ' + RP(Math.round(biaya)) + ' dalam ' + nHari + ' hari (±' + RP(Math.round(sebulan)) + ' sebulan). Bukan uang keluar; tidak memotong laba bersih.' };
}

// ---------- P3 · B48 modal diam & umur stok dalam rupiah (owner 27 Nov 2026, sensus ulang) ----------
/**
 * MODAL DIAM di barang LAMBAT LAKU + UMUR STOK DALAM RUPIAH per lapisan. Satu rumus nilai dengan A121 (klNilaiStokHari: sisa × modal per kg buku hari ini, kemasan × modal
 * rata-rata per unit) — tidak ada rumus nilai kedua. Lambat laku = umBarang (Stok › Umur & putaran: umur > ambang, hari stok > ambang, atau tak ada gerak keluar).
 * Lapisan umur = lapisan FIFO kedatangan yang masih tersisa (wadah campuran: umur rata-rata) dikelompokkan: ≤ ambang umur · sampai batas stok lama (setelan owner
 * aturanToko/stokUmur.umurTuaHari, bawaan 60) · lebih tua · tanpa tanggal masuk; kg × modal per kg BUKUNYA. Kemasan jadi = baris sendiri (umurnya tidak dilacak).
 * PENJAGA: Σ lapisan = nilai stok hari ini = modal tertahan A121 pada hari ini (`menutup`). Baca saja.
 */
export function klModalDiam(kini) { const iso = hariIniIso(kini); return ingatPerVersi('klModalDiam|' + iso, () => klModalDiamHitung(kini, iso)); }
function klModalDiamHitung(kini, iso) {
  const A = umAtur(); const muda = A.ambangUmurHari; const tua = Math.max(A.umurTuaHari, muda + 1); const N = klNilaiStokHari(iso); const R = umBarang(kini);
  const nilai = (k) => N.kunci[k] || { rp: 0, kg: 0 }; const perKg = (k) => { const x = nilai(k); return x.kg > 0 ? x.rp / x.kg : 0; };
  const L = [['muda', '≤ ' + muda + ' hari'], ['tengah', (muda + 1) + '–' + tua + ' hari'], ['tua', '> ' + tua + ' hari'], ['tanpa', 'tanpa tanggal masuk']].map((x) => ({ id: x[0], nama: x[1], kg: 0, rp: 0, buku: {} }));
  const ke = (id, nama, kg, rp) => { const b = L.find((x) => x.id === id); b.kg += kg; b.rp += rp; b.buku[nama] = (b.buku[nama] || 0) + rp; };
  const kelas = (umur) => (umur === null || umur === undefined ? 'tanpa' : umur <= muda ? 'muda' : umur <= tua ? 'tengah' : 'tua');
  let karung = 0;
  R.forEach((r) => { if (!r.ada || !r.umur) return; const v = perKg(r.kunci); const U = r.umur;
    if (U.cara === 'fifo') U.lapisan.forEach((x) => { ke(kelas(x.umur), r.nama, x.kg, x.kg * v); karung += x.kg * v; });
    else if (U.bertanggalKg > 0) { ke(kelas(U.umurRata), r.nama, U.bertanggalKg, U.bertanggalKg * v); karung += U.bertanggalKg * v; }
    if (U.tanpaTanggalKg > 0) { ke('tanpa', r.nama, U.tanpaTanggalKg, U.tanpaTanggalKg * v); karung += U.tanpaTanggalKg * v; } });
  // buku karung bernilai yang tidak punya baris umur — disebut sebagai "lain", tidak dibuang diam-diam
  const lain = N.karungRp - karung;   // nilai buku karung yang tidak terbagi ke lapisan (buku tanpa baris umur / sisa beda) — biasanya 0
  const lapisan = L.map((b) => ({ id: b.id, nama: b.nama, kg: b.kg, rp: b.rp, buku: Object.keys(b.buku).map((nm) => ({ nama: nm, rp: b.buku[nm] })).filter((x) => x.rp > 0.5).sort((x, y) => y.rp - x.rp || x.nama.localeCompare(y.nama)).slice(0, 5) }))
    .concat([{ id: 'kemasan', nama: 'kemasan jadi (umur tidak dilacak)', kg: null, rp: N.rp - N.karungRp, buku: [] }]).concat(Math.abs(lain) > 0.5 ? [{ id: 'lain', nama: 'buku lain tanpa baris umur', kg: null, rp: lain, buku: [] }] : []);
  // LH-10: penjaga sungguhan — nilai buku karung yang TIDAK terbagi ke lapisan umur (lapisan 'lain') = tanda pembagian umur salah. Dulu Σ lapisan vs
  // nilai stok, yang selalu sama karena lapisan 'lain' sendiri menutup selisihnya.
  const menutup = Math.abs(lain) < 1;
  const lambat = R.filter((r) => r.lambat && r.ada).map((r) => ({ kunci: r.kunci, nama: r.nama, kg: r.sisa, rp: nilai(r.kunci).rp, alasan: r.alasan.slice(), umur: r.umurAcuan, hariStok: r.hariStok })).sort((x, y) => y.rp - x.rp || x.nama.localeCompare(y.nama));
  const rp = lambat.reduce((a, x) => a + x.rp, 0); const tuaRp = lapisan.filter((b) => b.id === 'tua').reduce((a, b) => a + b.rp, 0);
  return { iso, n: lambat.length, rp, daftar: lambat, lapisan, total: N.rp, menutup, atur: { muda, tua, dariOwner: A.dariOwner }, tuaRp, tujuan: { ke: 'stok', tab: 'umur' },
    rumus: 'nilai = sisa × modal per kg buku hari ini (kemasan × modal rata-rata per unit) — sama dengan modal tertahan di stok; umur = lapisan kedatangan yang masih tersisa (FIFO), wadah campuran = umur rata-rata',
    kalimat: (lambat.length ? lambat.length + ' lambat laku · ' + RP(Math.round(rp)) + ' modal diam' : 'Tidak ada barang lambat laku') + ' · stok > ' + tua + ' hari ' + RP(Math.round(tuaRp)) + (menutup ? '' : ' · lapisan TIDAK MENUTUP ke nilai stok — laporkan') };
}

// ---------- A47 · PPh final sebagai pos anggaran (owner 27 Nov 2026, paket sisa sensus) ----------
/**
 * PPh FINAL (PERKIRAAN) sebagai POS ANGGARAN di Laporan › Biaya. Keputusan owner 27 Nov 2026: POS SENDIRI — laba bersih & titik impas TETAP angka mesin (pajak
 * belum dibayar bukan uang keluar; yang sudah dibayar dari laci & dicatat di uang keluar sudah memotong laba). K = kendaliBulan(key). Perkiraan = pajak-logika
 * pjTahun (omzet kumulatif tahun itu di atas batas bebas × tarif; bulan berjalan = sampai hari ini). Anggaran = aturanToko/kendaliBiaya.anggaran.pph (owner;
 * 0 = belum diatur). Bulan berjalan: pajak ikut omzet → dibanding jatah sampai hari ke-N + perkiraan sebulan, lampu dengan ambang kendali biaya yang sama.
 * Sisihkan = perkiraan − sudah disetor (pajakSetoran masa itu). Semua angka PERKIRAAN (PJ_LABEL).
 */
export function klPph(K, kini) {
  const key = K.key; let B = null, hitung = false, galat = '', badan = false;
  try { const T = pjTahun(Number(key.slice(0, 4)), kini); hitung = !!T.hitung; badan = !!(T.P && T.P.jenisWp === 'badan'); B = T.daftar.find((x) => x.key === key) || null; } catch (e) { galat = String((e && e.message) || e); }
  const n = B && hitung && B.pph !== null && B.pph !== undefined ? Math.round(B.pph) : null; const ang = K.A && K.A.anggaran ? Math.round(Number(K.A.anggaran.pph) || 0) : 0; const ambang = K.A ? K.A.ambang : 10;
  const setor = B ? Number(B.jumlahSetor) || 0 : 0; const D = klPajakDiBiaya(key);
  const proyeksi = n !== null && K.berjalan && K.hariJalan > 0 ? Math.round(n / K.hariJalan * K.nHari) : null;
  let lampu = 'tanpa', dasar = null, selisih = null, lampuTeks = 'anggaran belum diatur';
  if (ang > 0 && n !== null) { dasar = K.berjalan ? Math.round(ang * K.hariJalan / K.nHari) : ang; selisih = n - dasar; const pct = dasar > 0 ? selisih / dasar * 100 : null;
    lampu = selisih <= 0 ? 'hijau' : pct !== null && pct <= ambang ? 'amber' : 'merah';
    lampuTeks = (K.berjalan ? 'jatah sampai hari ke-' + K.hariJalan + ' ' + RP(dasar) : 'anggaran ' + RP(ang)) + ' · ' + (selisih <= 0 ? 'sisa ' + RP(-selisih) : 'LEWAT ' + RP(selisih)); }
  else if (ang > 0) lampuTeks = 'anggaran ' + RP(ang) + ' · perkiraan belum bisa dihitung';
  const keadaan = galat ? 'galat' : n === null ? 'tanpa' : 'ada';
  return { id: 'pph', nama: 'PPh final (perkiraan)', key, n, keadaan, galat, lengkap: !!(B && B.lengkapSejauhIni), anggaran: ang, dasar, selisih, lampu, lampuTeks, proyeksi, setor, sisihkan: n === null ? null : Math.max(0, n - setor),
    diBiaya: D.rp, nDiBiaya: D.n, diBiayaSebut: D.sebutDaftar, bukanPph: D.bukan.length ? D.sebutBukan : '', label: PJ_LABEL, tujuan: { ke: 'laporan', keluarga: 'pajak' }, berjalan: !!K.berjalan,
    ket: 'pos sisihan — di luar laba bersih & titik impas (keputusan owner 27 Nov 2026); setoran yang dibayar dari laci & dicatat di uang keluar sudah ikut biaya toko',
    teks: keadaan === 'galat' ? 'PPh final gagal dihitung: ' + galat : keadaan === 'tanpa' ? (badan ? 'PPh final tidak diperkirakan — bentuk usaha di profil pajak = badan (hitungan ini untuk orang pribadi)' : !hitung ? 'PPh final belum bisa diperkirakan — tarif pajak belum diatur: tekan "Pakai aturan" di Laporan › Pajak' : 'PPh final ' + lpNamaBulan(key) + ' belum bisa diperkirakan')
      : 'Sisihkan ' + RP(Math.max(0, n - setor)) + ' untuk PPh final ' + lpNamaBulan(key) + (n === 0 ? ' (omzet setahun belum melewati batas bebas)' : '') + (setor ? ' · sudah disetor ' + RP(setor) : '') + (proyeksi !== null ? ' · perkiraan sebulan ' + RP(proyeksi) : '') + (B && !B.lengkapSejauhIni ? ' · omzet tahun ini belum lengkap' : '') };
}
