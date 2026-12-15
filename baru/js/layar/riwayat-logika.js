// RIWAYAT PENJUALAN (owner 28 Sep 2026: "buatkan seluruh riwayat penjualan") — Jual › tab Riwayat. Baca saja; dua tindakan per nota yang sudah ada jalurnya:
// buka struk (lembar struk, struk-logika notaDari) dan retur nota ini (jalur Retur, tunjukNota) untuk baris karung/kemasan yang boleh kembali (rtDasarRetur —
// aturan rtDasarNota; audit 39b no. 37: nota BON ikut, returnya memotong bon).
// Satu nota = baris-baris dengan kunci yang SAMA dengan panel "Hari ini" (grupNota → trxId → id). Nota berlaku = baris yang belum dibatalkan / belum digantikan
// rincian (penjualanMasihBerlaku, mesin laba memakai aturan yang sama); total nota = Σ hargaTotal baris berlaku (= panel "Hari ini"). Omzet LAPORAN = total nota − uang
// retur hari itu (hitungLabaRentang.omzetPenuh) — riwayat menyebut keduanya selama tidak ada saringan jenis/cara/cari. Nota batal / dirinci hanya tampil bila diminta.
// Tanpa DOM; nama berawalan rw (bundel uji satu lingkup). Dijaga alat-uji/uji_riwayat_penjualan.py.
import { ambilPenjualanSemua, ambilRetur, ingatPerVersi } from '../data/toko.js';
// LL-12: satu kunci nota (toko.js) — Riwayat, Pindai struk & Nota terbesar
import { kunciNota } from '../data/toko.js';
import { penjualanMasihBerlaku, bakuCaraBayar, uangKembaliRetur } from '../mesin/pembantu.js';
import { rtDasarRetur } from './retur-logika.js';
import { hariIniIso, RP } from '../inti/format.js';
// paket 8 Des: bonus bebas & kantong pilihan disebut dengan kalimat struk yang sama
import { gabungTakaran, stBonus, stKantongTeks } from './struk-logika.js';
// owner 10 Des 2026: karung bekas gratis — kalimat yang sama dengan struk
import { stTeksGratis } from './struk-logika.js';
// B2 (owner 8 Des 2026): Riwayat dicari lewat nama tampil pelanggan juga (nama di baris tetap nama tercatat; digambar lewat ntTampil)
import { ntTampil } from './nama-tampil-logika.js';

export const RW_LANGKAH = 50;   // nota per halaman; "muat lagi" menambah sebanyak ini
export const RW_PERIODE = [['hari', 'Hari ini'], ['7', '7 hari'], ['30', '30 hari'], ['bulan', 'Bulan ini'], ['semua', 'Semua']];
export const RW_JENIS = [['', 'Semua jenis'], ['karung', 'Karung'], ['kemasan', 'Kemasan'], ['literan', 'Literan'], ['repacking', 'Repack'], ['wadah', 'Wadah'], ['karcis', 'Karcis kasir']];
export const RW_CARA = [['', 'Semua cara'], ['Tunai', 'Tunai'], ['QRIS', 'QRIS'], ['Transfer', 'Transfer'], ['Kredit', 'Bon']];
const RW_HARI = ['Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'];
const RW_BLN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
export const RW_KARCIS = 'kasir_darurat_nominal';
export const rwKunci = (p) => kunciNota(p);
const rwUrutId = (a, b) => (Number(a.id) || 0) - (Number(b.id) || 0) || String(a.id).localeCompare(String(b.id));
const rwAngka = (n) => String(Math.round((Number(n) || 0) * 100) / 100).replace('.', ',');
function rwGeser(iso, n) { const d = new Date(iso + 'T00:00:00'); d.setDate(d.getDate() + n); return hariIniIso(d); }
/** "Senin 28 Sep 2026" */
export function rwTanggalPanjang(iso) { const d = new Date(String(iso) + 'T00:00:00'); if (isNaN(d.getTime())) return String(iso || ''); return RW_HARI[d.getDay()] + ' ' + d.getDate() + ' ' + RW_BLN[d.getMonth()] + ' ' + d.getFullYear(); }

/** Teks satu baris tampil (baris internal satu takaran wadah sudah digabung). */
export function rwTeksBaris(p) {
  if (p.jenis === RW_KARCIS) return p.asalDarurat ? 'Karcis kasir — sisa yang belum diurai' : 'Karcis kasir — nominal, belum dirinci';
  // JLC-3: jumlahUnit sudah termasuk bonus — yang ditulis sebelum "+ bonus" = yang dibayar (3 dibayar + 1 bonus = "× 3 + bonus 1", bukan "× 4 + bonus 1")
  if (p.jenis === 'kemasan') return (p.namaProduk || '') + ' ' + rwAngka(p.ukuranKemasan) + ' kg × ' + Math.max(0, (p.jumlahUnit || 0) - (p.bonusUnit || 0)) + (p.bonusUnit ? ' + bonus ' + p.bonusUnit : '');
  // paket 8 Des (owner 5 Des 2026): bonus karung / liter & kantong literan gratis pilihan kasir disebut seperti di struk
  const bn = stBonus(p); const ekor = (bn ? ' · ' + bn.teks : '') + (stKantongTeks(p) ? ' · ' + stKantongTeks(p) : '');
  if (p.jenis === 'karung') return (p.merkSumber || '') + ' karung ' + (p.beratKarungAcuan || 50) + ' kg × ' + rwAngka(p.jumlahKarung) + ekor;
  if (p.jenis === 'literan') return (p.dariWadah || p.merkSumber || '') + ' ' + rwAngka(p.jumlahLiter) + ' L' + ekor;
  if (p.jenis === 'repacking') return 'Repack ' + (p.namaProduk || p.merkSumber || '') + ' ' + rwAngka(p.totalKg) + ' kg';
  // owner 10 Des 2026: karung bekas gratis = "Karung bekas × 3 (gratis)" (kalimat struk)
  if (p.jenis === 'wadah') return stTeksGratis(p) || (p.namaProduk || 'Wadah') + ' × ' + (p.jumlahUnit || 0) + ' lembar';
  return p.namaProduk || p.jenis || 'Penjualan';
}
const rwJenisBaris = (p) => (p.jenis === RW_KARCIS ? 'karcis' : String(p.jenis || ''));

// owner 19 Nov 2026 ("masih lag di Android, terutama waktu buka riwayat") — terukur atas cadangan toko 16 Nov (9.864 baris penjualan, jsc di Mac): riwayat
// disusun ulang ±2,3 detik TIAP gambar (tiap huruf cari, tiap ketuk nota, tiap kabar data). Sebabnya: semua nota sejak awal dikelompokkan lagi, dan untuk tiap
// baris karung/kemasan (1.707) dasar returnya dihitung — hitungan itu (rtDasarRetur → ongkir antar + rtDasarNota mesin) menyaring SELURUH penjualan dua kali.
// Padahal "boleh diretur / alasannya" hanya tampil di nota yang sedang DIBUKA. Kini:
//  · rwDasar: nota dikelompokkan SEKALI per versi data (ingatPerVersi toko.js), TANPA hitungan retur; teks cari disiapkan sekali;
//  · rwNotaLengkap(kunci): dasar retur dihitung hanya untuk nota yang diminta (yang dibuka), diingat per nota per versi data;
//  · rwSusun diingat per (versi data, saringan, banyak tampil, tanggal hari ini) → buka/tutup nota & kabar data yang tidak mengubah isi tidak menghitung apa pun.
// Nota dari rwSusun TIDAK membawa bisaRetur / sebabRetur sama sekali (bukan "false pura-pura") — yang perlu memintanya lewat rwNotaLengkap.
// Hasil ingatan dipakai bersama: pemanggil tidak boleh mengubahnya di tempat. Kesetaraan dengan hitungan lama dijaga alat-uji/uji_riwayat_penjualan.py.
const rwTeksCari = (o) => (o.nama + ' ' + (o.nama ? ntTampil(o.nama) : '') + ' ' + o.baris.map((b) => b.teks).join(' ') + ' ' + o.cara + ' ' + o.kunci.slice(-6) + ' ' + String(o.trxId || o.grupNota || o.id || '').replace(/\D/g, '').slice(-6)).toLowerCase();
function rwDasar() {
  return ingatPerVersi('rwDasar', () => {
    const per = {}; const urut = [];
    ambilPenjualanSemua().forEach((p) => { const k = rwKunci(p); if (!per[k]) { per[k] = []; urut.push(k); } per[k].push(p); });
    const mentah = {}; const peta = {}; const cari = {};
    const daftar = urut.map((k) => {
      const rows = per[k].slice().sort(rwUrutId); const hidup = rows.filter(penjualanMasihBerlaku); const p0 = hidup[0] || rows[0];
      const status = hidup.length === rows.length ? 'berlaku' : hidup.length ? 'sebagian' : rows.some((x) => x.dibatalkan) ? 'batal' : 'dirinci';
      const tampil = gabungTakaran(hidup.length ? hidup : rows);
      mentah[k] = tampil;
      const baris = tampil.map((p) => ({ id: String(p.id), teks: rwTeksBaris(p), n: Math.round(p.hargaTotal || 0), jenis: rwJenisBaris(p), tandai: !!p.perluCocokkan, pengganti: !!p.penggantiRetur }));
      const jenis = {}; tampil.forEach((p) => { jenis[rwJenisBaris(p)] = true; });
      const total = hidup.reduce((a, p) => a + (p.hargaTotal || 0), 0);
      return { kunci: k, trxId: p0.trxId || null, grupNota: p0.grupNota || null, id: String(p0.id), tanggal: String(p0.tanggal || ''), jam: String(p0.jam || ''), nama: String(p0.namaPelanggan || '').trim(),
        cara: bakuCaraBayar(p0.caraBayar), oleh: String(p0.oleh || p0.operator || '').trim(), dilayani: String((rows.find((x) => String(x.dilayaniOleh || '').trim()) || {}).dilayaniOleh || '').trim(), total: Math.round(total), totalAsli: Math.round(rows.reduce((a, p) => a + (p.hargaTotal || 0), 0)),
        kg: Math.round(hidup.reduce((a, p) => a + (Number(p.totalKg) || 0), 0) * 100) / 100, status, baris, jenis, karcis: !!jenis.karcis, tandai: baris.some((b) => b.tandai), nBaris: baris.length };
    }).sort((a, b) => (b.tanggal + ' ' + b.jam).localeCompare(a.tanggal + ' ' + a.jam) || (Number(b.id) || 0) - (Number(a.id) || 0));
    daftar.forEach((o) => { peta[o.kunci] = o; cari[o.kunci] = rwTeksCari(o); });
    return { daftar, mentah, peta, cari };
  });
}
/**
 * Satu nota LENGKAP dengan hitungan retur: baris[] + bisaRetur / sebabRetur per baris, dan bisaRetur nota. Hanya untuk nota yang dibuka (mahal: dasar retur
 * menyaring seluruh penjualan). null bila kuncinya tidak ada di data sekarang.
 */
export function rwNotaLengkap(kunci) {
  const k = String(kunci);
  return ingatPerVersi('rwLengkap|' + k, () => {
    const D = rwDasar(); const o = D.peta[k]; if (!o) return null;
    const status = o.status;
    const baris = D.mentah[k].map((p, i) => { const d = p.jenis === 'karung' || p.jenis === 'kemasan' ? rtDasarRetur(p) : { ok: false };
      const hidupBaris = status !== 'batal' && status !== 'dirinci' && !p.penggantiRetur;
      return Object.assign({}, o.baris[i], { bisaRetur: hidupBaris && !!(d && d.ok),
        sebabRetur: hidupBaris && (p.jenis === 'karung' || p.jenis === 'kemasan') && d && !d.ok ? String(d.sebab || '') : '', id: String(p.id) }); });
    return Object.assign({}, o, { baris, bisaRetur: baris.some((b) => b.bisaRetur) });
  });
}
/** SEMUA nota sejak awal (terbaru dulu), LENGKAP dengan hitungan retur — mahal (alat uji & pemeriksaan); layar memakai rwSusun + rwNotaLengkap. */
export function rwSemuaNota() { return rwDasar().daftar.map((o) => rwNotaLengkap(o.kunci)); }

/** Rentang periode → { dari, sampai } (iso, inklusif); 'semua' → dari ''. */
export function rwRentang(periode, kini) {
  const hari = hariIniIso(kini || new Date());
  if (periode === 'hari') return { dari: hari, sampai: hari };
  if (periode === '7') return { dari: rwGeser(hari, -6), sampai: hari };
  if (periode === '30') return { dari: rwGeser(hari, -29), sampai: hari };
  if (periode === 'bulan') return { dari: hari.slice(0, 8) + '01', sampai: hari };
  return { dari: '', sampai: hari };
}
// owner 17 Nov 2026 (butir 3): "Nota No." di struk (6 angka terakhir kunci nota) ikut bisa dicari
const rwCocokCari = (hay, digit, kata) => kata.every((w) => { const d = w.replace(/[^\d]/g, ''); return hay.indexOf(w) >= 0 || (d.length >= 3 && d === w.replace(/[.,]/g, '') && digit.indexOf(d) >= 0); });

/**
 * Riwayat yang tampil: s = { rwCari, rwPeriode, rwJenis, rwCara, rwBatal, rwN }. Hasil: nota yang cocok (terbaru dulu, dipotong rwN), dikelompokkan per hari
 * (omzet & jumlah nota per hari dihitung dari SEMUA nota yang cocok hari itu, bukan cuma yang tergambar), ringkasan semua yang cocok, dan kalimat saringan.
 * Diingat per versi data + saringan + banyak tampil + tanggal hari ini (rentang periode hanya bergantung pada tanggal, bukan jam).
 */
export function rwSusun(s, kini) {
  const S = s || {};
  const tanda = JSON.stringify([String(S.rwCari || ''), String(S.rwPeriode || ''), String(S.rwJenis || ''), String(S.rwCara || ''), !!S.rwBatal, Number(S.rwN) || 0, hariIniIso(kini || new Date())]);
  return ingatPerVersi('rwSusun|' + tanda, () => rwSusunHitung(S, kini));
}
function rwSusunHitung(S, kini) {
  const periode = RW_PERIODE.some((x) => x[0] === S.rwPeriode) ? S.rwPeriode : 'semua'; const R = rwRentang(periode, kini);
  const kata = String(S.rwCari || '').toLowerCase().split(/\s+/).filter(Boolean); const n = Math.max(RW_LANGKAH, Number(S.rwN) || RW_LANGKAH);
  const D = rwDasar(); const semua = D.daftar;
  const cocok = semua.filter((o) => (!R.dari || o.tanggal >= R.dari) && o.tanggal <= R.sampai && (!S.rwJenis || o.jenis[S.rwJenis]) && (!S.rwCara || o.cara === S.rwCara)
    && (S.rwBatal || o.status === 'berlaku' || o.status === 'sebagian') && (!kata.length || rwCocokCari(D.cari[o.kunci], String(o.total), kata)));
  const hidup = cocok.filter((o) => o.status === 'berlaku' || o.status === 'sebagian');
  const perCara = {}; hidup.forEach((o) => { perCara[o.cara] = (perCara[o.cara] || 0) + o.total; });
  const perHari = {}; cocok.forEach((o) => { const h = perHari[o.tanggal] = perHari[o.tanggal] || { nota: 0, omzet: 0 }; if (o.status === 'berlaku' || o.status === 'sebagian') { h.nota += 1; h.omzet += o.total; } });
  // uang retur per hari (rumus mesin laba: uangKembaliRetur) — hanya bermakna bila yang dijumlah SEMUA nota hari itu (tanpa saringan jenis/cara/cari)
  const bersihBisa = !S.rwJenis && !S.rwCara && !kata.length; const returHari = {}; if (bersihBisa) ambilRetur().forEach((r) => { const t = String(r.tanggal || ''); if ((!R.dari || t >= R.dari) && t <= R.sampai) returHari[t] = (returHari[t] || 0) + uangKembaliRetur(r); });
  const returTotal = Object.keys(returHari).reduce((a, t) => a + returHari[t], 0);
  const tampil = cocok.slice(0, n); const hari = [];
  tampil.forEach((o) => { let g = hari[hari.length - 1]; if (!g || g.tanggal !== o.tanggal) { const rt = bersihBisa ? Math.round(returHari[o.tanggal] || 0) : null; g = { tanggal: o.tanggal, judul: rwTanggalPanjang(o.tanggal), nota: [], nNota: perHari[o.tanggal].nota, omzet: Math.round(perHari[o.tanggal].omzet), retur: rt, bersih: rt === null ? null : Math.round(perHari[o.tanggal].omzet) - rt }; hari.push(g); } g.nota.push(o); });
  const saring = [periode !== 'semua' ? (RW_PERIODE.find((x) => x[0] === periode) || [])[1] : '', S.rwJenis ? (RW_JENIS.find((x) => x[0] === S.rwJenis) || [])[1] : '', S.rwCara ? (RW_CARA.find((x) => x[0] === S.rwCara) || [])[1] : '',
    kata.length ? '"' + String(S.rwCari).trim() + '"' : '', S.rwBatal ? 'termasuk batal / sudah dirinci' : ''].filter(Boolean);
  const awal = semua.length ? semua[semua.length - 1].tanggal : '';
  return { hari, n: cocok.length, nTampil: tampil.length, lebih: cocok.length > tampil.length, omzet: Math.round(hidup.reduce((a, o) => a + o.total, 0)), nBerlaku: hidup.length, perCara, periode, rentang: R,
    retur: bersihBisa ? Math.round(returTotal) : null, bersih: bersihBisa ? Math.round(hidup.reduce((a, o) => a + o.total, 0) - returTotal) : null,
    ringkas: cocok.length + ' nota' + (hidup.length !== cocok.length ? ' (' + hidup.length + ' berlaku)' : '') + ' · total nota ' + RP(Math.round(hidup.reduce((a, o) => a + o.total, 0)))
      + (bersihBisa && returTotal ? ' − retur ' + RP(Math.round(returTotal)) + ' = omzet ' + RP(Math.round(hidup.reduce((a, o) => a + o.total, 0) - returTotal)) : '') + (Object.keys(perCara).length ? ' · ' + RW_CARA.filter((x) => x[0] && perCara[x[0]]).map((x) => x[1] + ' ' + RP(Math.round(perCara[x[0]]))).join(' · ') : ''),
    saringTeks: saring.length ? 'Saringan: ' + saring.join(' · ') : 'Semua nota sejak ' + (awal ? rwTanggalPanjang(awal) : 'awal'), kosong: !cocok.length ? (semua.length ? 'Tidak ada nota yang cocok dengan saringan ini.' : 'Belum ada penjualan tercatat.') : '' };
}

// ==================== NOTA TERBESAR (paket KPI laba, owner 24 Nov 2026, butir 10) ====================
/** N nota TERBESAR rentang dari–sampai (iso, inklusif) — nota yang SAMA dengan Jual › Riwayat (rwDasar: kunci nota, total = Σ baris berlaku, cara bayar baku),
 *  hanya yang berlaku / sebagian. Urut total terbesar, seri: terbaru dulu. Tiap nota membawa tujuan yang membuka nota itu di Riwayat (satu ketukan). Baca saja. */
export function rwTerbesar(dari, sampai, n) {
  const N = Math.max(1, Math.min(50, Number(n) || 10)); const D = rwDasar();
  const cocok = D.daftar.filter((o) => (o.status === 'berlaku' || o.status === 'sebagian') && (!dari || o.tanggal >= dari) && o.tanggal <= sampai);
  const urut = cocok.slice().sort((a, b) => b.total - a.total || (b.tanggal + ' ' + b.jam).localeCompare(a.tanggal + ' ' + a.jam) || (Number(b.id) || 0) - (Number(a.id) || 0));
  const daftar = urut.slice(0, N).map((o) => ({ kunci: o.kunci, tanggal: o.tanggal, jam: o.jam, nama: o.nama, cara: o.cara, caraTeks: o.cara === 'Kredit' ? 'Bon' : o.cara, total: o.total, nBaris: o.nBaris, kg: o.kg, karcis: o.karcis,
    tujuan: { ke: 'jual', jalur: 'riwayat', rwBuka: o.kunci } }));
  return { dari, sampai, n: N, daftar, nNota: cocok.length, totalSemua: Math.round(cocok.reduce((a, o) => a + o.total, 0)), totalTampil: Math.round(daftar.reduce((a, o) => a + o.total, 0)) };
}

// ==================== NOTA PER ORANG (paket Pondasi kedua, owner 24 Nov 2026) ====================
/**
 * Nota dalam [dari, sampai] dikelompokkan menurut orang yang MENCATATNYA (kolom `oleh` nota — nota yang sama dengan Jual › Riwayat): jumlah & rupiah nota yang
 * berlaku, dan jumlah nota yang dibatalkan. Nota tanpa nama pencatat dikumpulkan di '' (disebut "tanpa nama pencatat" di layar). Baca saja.
 */
export function rwPerOrang(dari, sampai) {
  const per = {}; let nBerlaku = 0, nBatal = 0;
  rwDasar().daftar.forEach((o) => {
    if ((dari && o.tanggal < dari) || o.tanggal > sampai || o.status === 'dirinci') return;
    const k = String(o.oleh || ''); const x = per[k] || (per[k] = { nama: k, nota: 0, omzet: 0, batal: 0 });
    if (o.status === 'batal') { x.batal += 1; nBatal += 1; } else { x.nota += 1; x.omzet += o.total; nBerlaku += 1; }
  });
  return { dari, sampai, orang: Object.keys(per).map((k) => per[k]).sort((a, b) => b.nota - a.nota || a.nama.localeCompare(b.nama)), nBerlaku, nBatal };
}

