// LAYAR RINGKASAN — LOGIKA (tanpa DOM). R2 "Cincin Bersarang" (dikunci owner 13 Sep 2026) di atas DATA TOKO.
//
// Aturan yang dipegang (permintaan owner 13 Sep: "pergerakan setiap detik, menit, jam, hari, minggu, bulan, tahun"):
//  - tujuh skala; tiap skala memajang tiga lapis cincin (luar · induk · kakek) dan satu angka besar;
//  - angka uang & margin dibaca dari MESIN yang sama dengan sistem lama (hitungLabaRentang, hitungPiutang, kasPada, …);
//    margin = MARGIN KOTOR (keputusan K1, 16 Sep) dan layar menyebut kalau ada baris tanpa modal yang tidak ikut dihitung;
//  - pembanding selalu "sampai titik yang sama" (kemarin jam segini, minggu lalu sampai hari & jam yang sama, bulan lalu sampai
//    tanggal yang sama) — dan layar MENOLAK membandingkan kalau jendela pembandingnya mendahului catatan pertama toko;
//  - periode berjalan digambar bertepi putus (kelas 'berjalan'), yang belum terjadi tipis ('rel'), yang sebelum ada catatan 'absen';
//  - BACA SAJA: layar ini tidak menulis apa pun.
import { hitungLabaRentang, hitungPiutang, hitungUtangPemasok, hitungLajuPakai, kasPada } from '../mesin/beku.js';
import { bakuCaraBayar, pesananBelumTuntas, namaBulanPanjang, AMBANG_HARI_KRITIS } from '../mesin/pembantu.js';
import { ambilPenjualan, ambilPesanan, ambilTitikKas, stokMerekSaja, kunciNota, returUangPerHari, lajuLintas, potretTahun, potretHari, tahunDiarsip, awalPotret, ingatStokKarung, ingatStokKemasan, ingatGerakanKas, ingatKasPada } from '../data/toko.js';
import { hariIniIso, RP, lebihBayarDari } from '../inti/format.js';
// owner 26 Nov 2026 (B127): stok minimum per barang — satu penghitung dengan Dasbor
import { smBawahDari } from './stok-minimum-logika.js';
import { petaGulir, gulirBon, bpHariKe } from './bon-pemasok-logika.js';
import { ingatPerVersi } from '../data/toko.js';

export const SKALA = [['langsung', 'Langsung'], ['menit', 'Menit'], ['jam', 'Jam'], ['hari', 'Hari'], ['minggu', 'Minggu'], ['bulan', 'Bulan'], ['tahun', 'Tahun']];
const LAPISAN = { langsung: ['m15', 'menit', 'jam'], menit: ['menit', 'jam', 'hari'], jam: ['jam', 'hari', 'bulan'], hari: ['hari', 'minggu', 'bulan'], minggu: ['minggu', 'bulan', 'tahun'], bulan: ['bulan', 'tahun', null], tahun: ['tahun', null, null] };
const SEMUA_LAPIS = ['m15', 'menit', 'jam', 'hari', 'minggu', 'bulan', 'tahun'];
const RK_NAMA_HARI = ['Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'];
export const JAM_BUKA = 5, JAM_TUTUP = 21;   // rentang cincin jam; nota di luar rentang tetap masuk angka, hanya tidak punya sel

const rkP2 = (n) => String(n).padStart(2, '0');
const rkIso = (d) => hariIniIso(d);
const rkGeser = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
const rkAwalMinggu = (d) => { const x = new Date(d); x.setHours(0, 0, 0, 0); x.setDate(x.getDate() - ((x.getDay() + 6) % 7)); return x; };   // Senin
const rkPersen = (a, b) => (b > 0 ? (a >= b ? '+' : '−') + String(Math.abs(Math.round((a / b - 1) * 1000) / 10)).replace('.', ',') + '%' : '');
const rkKunciNota = kunciNota;   // 39b no. 19/20: satu kunci nota di semua layar (dulu trxId didahulukan → nota bergrup terhitung dua)
function rkTeksBaris(p) {
  if (p.jenis === 'kemasan') return (p.namaProduk || '') + ' ' + (p.ukuranKemasan || '') + ' kg × ' + (p.jumlahUnit || '');
  if (p.jenis === 'karung') return (p.merkSumber || '') + ' ' + (p.beratKarungAcuan || 50) + ' kg × ' + (p.jumlahKarung || '');
  if (p.jenis === 'literan') return (p.merkSumber || '') + ' ' + String(p.jumlahLiter || 0).replace('.', ',') + ' L';
  if (p.jenis === 'repacking') return 'Repack ' + (p.namaProduk || '') + ' ' + String(p.totalKg || 0).replace('.', ',') + ' kg';
  return p.namaProduk || p.jenis || '';
}

/** Indeks penjualan berlaku: per hari, dan baris hari ini & kemarin dengan menit-ke-berapa. Dibangun sekali per perubahan data.
 *  39b no. 19: omzet = penjualan − uang retur hari itu (sama dengan Laporan & Pajak); retur disimpan terpisah supaya hari tanpa penjualan tidak jadi hari buka. */
export function bangunIndeks() {
  const perHari = {}; let mulai = ''; const retur = returUangPerHari();
  ambilPenjualan().forEach((p) => {
    const t = p.tanggal || ''; if (!t) return;
    if (tahunDiarsip(t)) return;   // Paket B: tahun yang sudah ditutup buku dibaca dari potretnya (di bawah), sisa catatan hidupnya tidak dijumlah dua kali
    if (!mulai || t < mulai) mulai = t;
    const h = perHari[t] || (perHari[t] = { omzet: 0, nota: new Set(), baris: [] });
    h.omzet += p.hargaTotal || 0; h.nota.add(rkKunciNota(p)); h.baris.push(p);
  });
  // Paket B (sanggahan): hari di tahun yang sudah DITUTUP BUKU (catatannya diarsip) dari POTRET hari — omzet, uang retur, jumlah nota; fungsi sumber yang sama
  // dengan omzet hari ini (hitungLabaRentang omzetPenuh = penjualan − uang retur). Pembanding hari/minggu/bulan/tahun lalu sesudah ritual = sebelum ritual.
  // Rincian per nota & per jam ikut arsip: hari itu ditandai `arsip`, pembanding "jam segini" yang jatuh di sana DISEBUT, tidak digambar Rp0.
  Object.keys(retur).forEach((t) => { if (tahunDiarsip(t)) delete retur[t]; });
  const arsip = {}; const awal = awalPotret('awalSistem'); const thKini = Number(hariIniIso(new Date(Date.now())).slice(0, 4));
  for (let y = awal ? Number(awal.slice(0, 4)) : thKini; y < thKini; y++) { const P = tahunDiarsip(y + '-01-01') ? potretTahun(y) : null; if (!P || !P.hari) continue;
    Object.keys(P.hari).forEach((t) => { const x = P.hari[t] || []; const omzet = Number(x[0]) || 0, uangRetur = Number(x[3]) || 0, nota = Number(x[4]) || 0; arsip[t] = true;
      if (nota > 0) { perHari[t] = { omzet: omzet + uangRetur, nota: new Set(), baris: [], notaArsip: nota }; if (!mulai || t < mulai) mulai = t; }
      if (uangRetur) retur[t] = { uang: uangRetur, baris: [] }; }); }
  return { perHari, mulai, retur, arsip };
}
/** Hari di tahun yang ditutup buku TANPA potret: angkanya hanya di berkas arsip — sel absen, pembanding menolak. */
const rkTanpaPotret = (t) => tahunDiarsip(t) && !potretTahun(t);
/** Kenapa pembanding "jam segini" pada hari `t` tidak bisa dihitung ('' = bisa): rincian per jam ikut arsip tutup buku. */
const rkKetJam = (ix, t) => (rkTanpaPotret(t) ? 'sudah tutup buku tanpa potret' : ix.arsip && ix.arsip[t] ? 'sudah tutup buku — rincian per jam ikut arsip' : '');
const rkReturHari = (ix, t, sampaiMenit) => { const r = (ix.retur || {})[t]; if (!r) return 0; if (sampaiMenit == null) return r.uang;
  return r.baris.reduce((a, x) => { const m = rkMenitKe(x); return a + (m === null || m <= sampaiMenit ? x.uang : 0); }, 0); };
const rkOmzetHari = (ix, t) => ((ix.perHari[t] || {}).omzet || 0) - rkReturHari(ix, t);
// uang retur hari itu per menit-ke (jam dokumen retur) — dipakai jendela 15/60 menit & per jam supaya bagian-bagian menutup ke angka besar (no. 19)
const rkReturMenit = (ix, t) => (((ix.retur || {})[t] || {}).baris || []).map((x) => ({ m: rkMenitKe(x), uang: x.uang }));
const rkMenitKe = (p) => { const m = /^(\d{1,2})[:.](\d{2})/.exec(p.jam || ''); return m ? Number(m[1]) * 60 + Number(m[2]) : null; };
function rkJumlahRentang(ix, dariIso, sampaiIso, sampaiMenitHariAkhir) {
  let omzet = 0; const nota = new Set(); let hariBuka = 0; let retur = 0; let notaArsip = 0;   // notaArsip: hari dari potret tutup buku (jumlah, bukan kunci nota)
  Object.keys(ix.retur || {}).forEach((t) => { if (t >= dariIso && t <= sampaiIso) retur += rkReturHari(ix, t, t === sampaiIso ? sampaiMenitHariAkhir : null); });
  Object.keys(ix.perHari).forEach((t) => {
    if (t < dariIso || t > sampaiIso) return;
    const h = ix.perHari[t];
    if (t === sampaiIso && sampaiMenitHariAkhir != null) {
      let ada = false;
      h.baris.forEach((p) => { const m = rkMenitKe(p); if (m === null || m <= sampaiMenitHariAkhir) { omzet += p.hargaTotal || 0; nota.add(rkKunciNota(p)); ada = true; } });
      if (ada) hariBuka += 1;
    } else { omzet += h.omzet; h.nota.forEach((k) => nota.add(k)); notaArsip += h.notaArsip || 0; hariBuka += 1; }
  });
  return { omzet: omzet - retur, penjualan: omzet, retur, nota: nota.size + notaArsip, hariBuka };
}

/** owner 26 Nov 2026 (Dasbor sensus B1/B113): indeks cincin diingat per versi data & tahun jam sekarang — Dasbor memakai pembanding "jam segini" yang SAMA dengan
 *  Cincin (satu sumber: rkJumlahRentang), tanpa membangun indeks sendiri. */
export function rkIndeks() { return ingatPerVersi('rkIndeks|' + hariIniIso(new Date(Date.now())).slice(0, 4), () => bangunIndeks()); }
/** Omzet & nota satu hari sampai menit tertentu (null = sehari penuh) — rumus Cincin "kemarin jam segini". ket ≠ '' = tidak bisa dibandingkan (sebabnya). */
export function rkJamSegini(ix, iso, menit) {
  const ket = !ix.mulai || ix.mulai > iso ? 'belum ada catatan' : rkKetJam(ix, iso);
  if (ket && !(menit == null && ix.arsip && ix.arsip[iso])) return { iso, ket, omzet: null, nota: null };
  const R = rkJumlahRentang(ix, iso, iso, menit == null ? undefined : menit); return { iso, ket: '', omzet: R.omzet, nota: R.nota, retur: R.retur };
}

/** Sel-sel satu lapis cincin: {sel:[{v, kelas}], jalan, vmax}. v null = sebelum ada catatan, 'rel' = belum terjadi. */
function rkDataLapis(nama, ix, kini) {
  const hari = rkIso(kini); const menitKini = kini.getHours() * 60 + kini.getMinutes();
  const barisHari = (ix.perHari[hari] || { baris: [] }).baris;
  const sel = []; let jalan = 0;
  if (nama === 'm15' || nama === 'menit') {
    const n = nama === 'm15' ? 15 : 60; const isi = new Array(n).fill(0); const adaNota = new Array(n).fill(false);
    barisHari.forEach((p) => { const m = rkMenitKe(p); if (m === null) return; const lalu = menitKini - m; if (lalu >= 0 && lalu < n) { isi[n - 1 - lalu] += p.hargaTotal || 0; adaNota[n - 1 - lalu] = true; } });
    rkReturMenit(ix, hari).forEach((x) => { if (x.m === null) return; const lalu = menitKini - x.m; if (lalu >= 0 && lalu < n) isi[n - 1 - lalu] -= x.uang; });
    // titik 15 menit = menit yang punya nota (walau returnya lebih besar); sel 60 menit menyimpan nilai bersihnya, minus pun, supaya Σ sel = angka 60 menit
    isi.forEach((v, i) => sel.push(i === n - 1 ? { v: v, kelas: 'berjalan' } : nama === 'm15' ? (adaNota[i] ? { v: 1, kelas: 'titik' } : { v: 'rel', kelas: 'rel' }) : adaNota[i] || v !== 0 ? { v: v, kelas: 'emas' } : { v: 'rel', kelas: 'rel' }));
    jalan = n - 1;
  } else if (nama === 'jam') {
    const isi = {}; barisHari.forEach((p) => { const m = rkMenitKe(p); if (m === null) return; const j = Math.floor(m / 60); isi[j] = (isi[j] || 0) + (p.hargaTotal || 0); });
    rkReturMenit(ix, hari).forEach((x) => { if (x.m === null) return; const j = Math.floor(x.m / 60); isi[j] = (isi[j] || 0) - x.uang; });
    const jamKini = Math.min(JAM_TUTUP, Math.max(JAM_BUKA, kini.getHours()));
    for (let j = JAM_BUKA; j <= JAM_TUTUP; j++) sel.push(j === jamKini ? { v: isi[j] || 0, kelas: 'berjalan' } : j > jamKini ? { v: 'rel', kelas: 'rel' } : { v: isi[j] || 0, kelas: 'emas' });
    jalan = jamKini - JAM_BUKA;
  } else if (nama === 'hari') {
    for (let i = 29; i >= 0; i--) { const t = rkIso(rkGeser(kini, -i)); sel.push(t < ix.mulai || !ix.mulai || rkTanpaPotret(t) ? { v: null, kelas: 'absen' } : i === 0 ? { v: rkOmzetHari(ix, t), kelas: 'berjalan' } : { v: rkOmzetHari(ix, t), kelas: 'emas' }); }
    jalan = 29;
  } else if (nama === 'minggu') {
    const awal = rkAwalMinggu(kini);
    for (let i = 11; i >= 0; i--) { const a = rkGeser(awal, -7 * i), z = rkGeser(a, 6); const v = rkJumlahRentang(ix, rkIso(a), rkIso(z)).omzet;
      sel.push(!ix.mulai || rkIso(z) < ix.mulai || rkTanpaPotret(rkIso(a)) || rkTanpaPotret(rkIso(z)) ? { v: null, kelas: 'absen' } : i === 0 ? { v, kelas: 'berjalan' } : { v, kelas: 'emas' }); }
    jalan = 11;
  } else if (nama === 'bulan') {
    const th = kini.getFullYear(), blnKini = kini.getMonth();
    for (let b = 0; b < 12; b++) { const a = th + '-' + rkP2(b + 1) + '-01', z = th + '-' + rkP2(b + 1) + '-31'; const v = rkJumlahRentang(ix, a, z).omzet;
      sel.push(b > blnKini ? { v: 'rel', kelas: 'rel' } : (!ix.mulai || z < ix.mulai) ? { v: null, kelas: 'absen' } : b === blnKini ? { v, kelas: 'berjalan' } : { v, kelas: 'emas' }); }
    jalan = blnKini;
  } else if (nama === 'tahun') {
    const thMulai = ix.mulai ? Number(ix.mulai.slice(0, 4)) : kini.getFullYear();
    for (let t = thMulai; t <= kini.getFullYear(); t++) sel.push(rkTanpaPotret(t + '-12-31') ? { v: null, kelas: 'absen' } : { v: rkJumlahRentang(ix, t + '-01-01', t + '-12-31').omzet, kelas: t === kini.getFullYear() ? 'berjalan' : 'emas' });
    jalan = sel.length - 1;
  }
  const vmax = Math.max(1, ...sel.map((c) => (typeof c.v === 'number' ? c.v : 0)));
  return { sel, jalan, vmax };
}

/**
 * Geometri cincin — rumus papan R2 (sektorVals). KETUJUH lapis selalu ada: tiga yang berperan (luar · induk · kakek) di jari-jari
 * 86 · 66 · 49, sisanya menunggu di luar (108) atau di dalam (22) dengan opasitas 0. Karena tiap sel punya identitas tetap
 * (lapis + urutan), mengganti skala = cincin BERGESER masuk/keluar (transisi r), bukan digambar ulang.
 * Tiap sel membawa label & nilainya supaya bisa diketuk.
 */
const RK_LABEL_BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
function rkLabelSel(nama, i, n, kini, ix) {
  if (nama === 'm15' || nama === 'menit') { const d = new Date(kini.getTime() - (n - 1 - i) * 60000); return rkP2(d.getHours()) + '.' + rkP2(d.getMinutes()); }
  if (nama === 'jam') return 'Jam ' + rkP2(JAM_BUKA + i) + '.00–' + rkP2(JAM_BUKA + i) + '.59';
  if (nama === 'hari') { const d = rkGeser(kini, -(n - 1 - i)); return RK_NAMA_HARI[d.getDay()] + ', ' + d.getDate() + ' ' + RK_LABEL_BULAN[d.getMonth()]; }
  if (nama === 'minggu') { const a = rkGeser(rkAwalMinggu(kini), -7 * (n - 1 - i)), z = rkGeser(a, 6); return 'Minggu ' + a.getDate() + ' ' + RK_LABEL_BULAN[a.getMonth()] + '–' + z.getDate() + ' ' + RK_LABEL_BULAN[z.getMonth()]; }
  if (nama === 'bulan') return namaBulanPanjang(kini.getFullYear() + '-' + rkP2(i + 1));
  if (nama === 'tahun') return String((ix.mulai ? Number(ix.mulai.slice(0, 4)) : kini.getFullYear()) + i);
  return '';
}
export function susunSektor(skala, ix, kini) {
  const peran = LAPISAN[skala]; const R = [86, 66, 49], WMAX = [13, 11, 9]; const out = [];
  const urutAktif = SEMUA_LAPIS.indexOf(peran[0]);
  SEMUA_LAPIS.forEach((nama, urut) => {
    const idx = peran.indexOf(nama);
    const d = rkDataLapis(nama, ix, kini); const r = idx >= 0 ? R[idx] : (urut < urutAktif ? 108 : 22), wmax = idx >= 0 ? WMAX[idx] : 6, op = idx >= 0 ? 1 : 0;
    const n = d.sel.length, C = 2 * Math.PI * r, span = C / n, gap = Math.min(2.2, span * 0.18), geser = (d.jalan + 0.5) * span;
    d.sel.forEach((c, i) => {
      let w = wmax, kelas = c.kelas, len = span - gap;
      if (c.v === null) { w = 1; kelas = 'absen'; len = span * 0.5; }
      else if (c.v === 'rel') { w = 1; kelas = 'rel'; }
      else if (c.kelas === 'titik') { w = 5; len = 2; }
      // no. 19: hari/jam yang minus (retur > penjualan) digambar tipis, bukan NaN
      else { const v = typeof c.v === 'number' ? Math.max(0, c.v) : 0; w = Math.max(1.5, wmax * Math.sqrt(Math.min(1, v / d.vmax))); if (v === 0 && c.kelas !== 'berjalan') { w = 1; kelas = 'rel'; } }
      let start = i * span - geser; while (start < 0) start += C;
      out.push({ id: nama + ':' + i, lapis: nama, i, n, jalan: d.jalan, r, w: Math.round(w * 100) / 100, da: len.toFixed(2) + ' ' + (C - len).toFixed(2), do: (-start).toFixed(2), op, kelas,
        label: rkLabelSel(nama, i, n, kini, ix), nilai: c.v === null ? null : c.v === 'rel' ? (c.kelas === 'rel' && nama !== 'm15' && nama !== 'menit' ? 'rel' : 0) : (nama === 'm15' ? null : c.v), keadaan: c.v === null ? 'absen' : c.v === 'rel' ? 'rel' : c.kelas });
    });
  });
  return out;
}
/** Ketukan di cincin → sel mana: jarak dari pusat memilih lapis yang sedang berperan, sudut (searah jarum jam dari jam 12) memilih selnya. */
export function selDariKetukan(sektor, jarak, sudutDerajat) {
  const tampak = sektor.filter((s) => s.op === 1); if (!tampak.length) return null;
  const jari = Array.from(new Set(tampak.map((s) => s.r))); let rPilih = null, beda = 1e9;
  jari.forEach((r) => { const b = Math.abs(r - jarak); if (b < beda) { beda = b; rPilih = r; } });
  if (beda > 14) return null;
  const sel = tampak.filter((s) => s.r === rPilih); const n = sel[0].n, jalan = sel[0].jalan;
  const langkah = 360 / n; let i = Math.round(((sudutDerajat % 360) + 360) % 360 / langkah) + jalan; i = ((i % n) + n) % n;
  return sel.find((s) => s.i === i) || null;
}
export const SKALA_DARI_LAPIS = { m15: 'langsung', menit: 'menit', jam: 'jam', hari: 'hari', minggu: 'minggu', bulan: 'bulan', tahun: 'tahun' };

function rkMarginTeks(cocok, ix) {
  // Paket B: minggu yang menyeberang ke tahun yang sudah ditutup buku (1–3 Jan) — margin & baris tanpa modal hari-hari itu dari potret hari; persennya tidak
  // dihitung (penyebutnya, omzet ber-modal, tidak dipotret per hari) dan itu disebut
  const arsip = ix && ix.arsip ? Object.keys(ix.arsip).filter(cocok) : [];
  if (arsip.length) { const l = hitungLabaRentang((t) => cocok(t) && !tahunDiarsip(t)); let m = l.margin, tt = l.jumlahTanpaHpp; arsip.forEach((t) => { const P = potretHari(t); if (P) { m += P.margin; tt += P.tanpaHpp; } });
    return { teks: 'margin kotor ' + RP(m) + ' (' + arsip.length + ' hari dari potret tutup buku — persen tidak dihitung)' + (tt ? ' (' + tt + ' baris tanpa modal tidak ikut)' : ''), l }; }
  const l = hitungLabaRentang(cocok);
  if (!(l.omzetHitung > 0)) return { teks: '', l };
  const pct = String(Math.round(l.margin / l.omzetHitung * 1000) / 10).replace('.', ',');
  return { teks: 'margin kotor ' + RP(l.margin) + ' · ' + pct + '%' + (l.jumlahTanpaHpp ? ' (' + l.jumlahTanpaHpp + ' baris tanpa modal tidak ikut)' : ''), l };
}

/** Semua yang digambar layar Ringkasan untuk satu skala pada satu saat. */
export function susunRingkasan(skala, ix, kini) {
  const hari = rkIso(kini); const menitKini = kini.getHours() * 60 + kini.getMinutes();
  const kemarin = rkIso(rkGeser(kini, -1));
  const H = rkJumlahRentang(ix, hari, hari);
  const barisHari = (ix.perHari[hari] || { baris: [] }).baris;
  const M60 = (() => { let o = 0; const n = new Set(); barisHari.forEach((p) => { const m = rkMenitKe(p); if (m !== null && menitKini - m >= 0 && menitKini - m < 60) { o += p.hargaTotal || 0; n.add(rkKunciNota(p)); } }); rkReturMenit(ix, hari).forEach((x) => { if (x.m !== null && menitKini - x.m >= 0 && menitKini - x.m < 60) o -= x.uang; }); return { omzet: o, nota: n.size }; })();
  const M15 = (() => { let o = 0; const n = new Set(); barisHari.forEach((p) => { const m = rkMenitKe(p); if (m !== null && menitKini - m >= 0 && menitKini - m < 15) { o += p.hargaTotal || 0; n.add(rkKunciNota(p)); } }); rkReturMenit(ix, hari).forEach((x) => { if (x.m !== null && menitKini - x.m >= 0 && menitKini - x.m < 15) o -= x.uang; }); return { omzet: o, nota: n.size }; })();
  const aMg = rkAwalMinggu(kini); const MG = rkJumlahRentang(ix, rkIso(aMg), hari);
  const aBl = hari.slice(0, 8) + '01'; const BL = rkJumlahRentang(ix, aBl, hari);
  const aTh = hari.slice(0, 4) + '-01-01'; const TH = rkJumlahRentang(ix, aTh, hari);
  const adaSejak = (t) => !!ix.mulai && ix.mulai <= t;

  // pembanding "sampai titik yang sama"
  // Paket B: pembanding "jam segini" yang jatuh di hari tutup buku (rincian per jam ikut arsip) disebut, tidak dihitung Rp0; seluruh-hari/bulan/tahun dari potret
  const ketKmr = rkKetJam(ix, kemarin); const kmrSegini = adaSejak(kemarin) && !ketKmr ? rkJumlahRentang(ix, kemarin, kemarin, menitKini) : null;
  const aMgLalu = rkGeser(aMg, -7); const ketMg = rkKetJam(ix, rkIso(rkGeser(kini, -7))) || (rkTanpaPotret(rkIso(aMgLalu)) ? 'sudah tutup buku tanpa potret' : '');
  const mgLalu = adaSejak(rkIso(aMgLalu)) && !ketMg ? rkJumlahRentang(ix, rkIso(aMgLalu), rkIso(rkGeser(kini, -7)), menitKini) : null;
  const blLaluAwal = (() => { const d = new Date(kini.getFullYear(), kini.getMonth() - 1, 1); return d; })();
  const blLaluAkhir = (() => { const akhir = new Date(kini.getFullYear(), kini.getMonth(), 0).getDate(); return new Date(kini.getFullYear(), kini.getMonth() - 1, Math.min(kini.getDate(), akhir)); })();
  const ketBl = rkTanpaPotret(rkIso(blLaluAwal)) ? 'sudah tutup buku tanpa potret' : ''; const blLalu = adaSejak(rkIso(blLaluAwal)) && !ketBl ? rkJumlahRentang(ix, rkIso(blLaluAwal), rkIso(blLaluAkhir)) : null;
  const namaBlLalu = namaBulanPanjang(rkIso(blLaluAwal).slice(0, 7));

  const jamIsi = {}; barisHari.forEach((p) => { const m = rkMenitKe(p); if (m === null) return; const j = Math.floor(m / 60); const o = jamIsi[j] || (jamIsi[j] = { omzet: 0, nota: new Set() }); o.omzet += p.hargaTotal || 0; o.nota.add(rkKunciNota(p)); }); rkReturMenit(ix, hari).forEach((x) => { if (x.m === null) return; const j = Math.floor(x.m / 60); const o = jamIsi[j] || (jamIsi[j] = { omzet: 0, nota: new Set() }); o.omzet -= x.uang; });
  const jamKini = kini.getHours(); const jamSibuk = Object.keys(jamIsi).sort((a, b) => jamIsi[b].omzet - jamIsi[a].omzet)[0];
  const mgHari = rkMarginTeks((t) => t === hari);

  const kepala = {
    langsung: { angka: H.omzet, judul: 'Omzet hari ini · hidup', sub: [mgHari.teks, H.nota + ' nota', H.retur ? 'sudah dikurangi retur ' + RP(H.retur) : ''].filter(Boolean).join(' · '),
      banding: 'Nota ke-' + H.nota + ' hari ini' + (kmrSegini ? ' · kemarin jam segini nota ke-' + kmrSegini.nota : ketKmr ? ' · kemarin ' + ketKmr + ', belum bisa dibandingkan jam segini' : ' · kemarin belum ada catatan') },
    menit: { angka: M60.omzet, judul: '60 menit terakhir · ' + rkP2(kini.getHours()) + '.' + rkP2(kini.getMinutes()), sub: M60.nota ? RP(Math.round(M60.omzet / M60.nota)) + '/nota · ' + M60.nota + ' nota' : 'belum ada nota dalam 60 menit ini',
      banding: (() => { if (ketKmr) return 'kemarin ' + ketKmr + ' · belum bisa dibandingkan jam segini'; if (!adaSejak(kemarin)) return 'kemarin belum ada catatan · belum bisa dibandingkan'; let o = 0; const n = new Set(); (ix.perHari[kemarin] || { baris: [] }).baris.forEach((p) => { const m = rkMenitKe(p); if (m !== null && menitKini - m >= 0 && menitKini - m < 60) { o += p.hargaTotal || 0; n.add(rkKunciNota(p)); } }); rkReturMenit(ix, kemarin).forEach((x) => { if (x.m !== null && menitKini - x.m >= 0 && menitKini - x.m < 60) o -= x.uang; }); return 'kemarin jendela ini ' + n.size + ' nota · ' + RP(o) + (o > 0 ? ' (' + rkPersen(M60.omzet, o) + ')' : ''); })() },
    jam: { angka: H.omzet, judul: 'Hari ini · per jam', sub: [mgHari.teks, H.nota + ' nota', H.nota ? RP(Math.round(H.omzet / H.nota)) + '/nota' : ''].filter(Boolean).join(' · '),
      banding: 'Jam ' + rkP2(jamKini) + ' berjalan ' + RP((jamIsi[jamKini] || { omzet: 0 }).omzet) + ' · ' + ((jamIsi[jamKini] || { nota: new Set() }).nota.size) + ' nota' + (jamSibuk != null ? ' · tersibuk ' + rkP2(jamSibuk) + ' · ' + RP(jamIsi[jamSibuk].omzet) : '') },
    hari: { angka: MG.omzet, judul: 'Minggu ini · per hari · berjalan', sub: [rkMarginTeks((t) => t >= rkIso(aMg) && t <= hari, ix).teks, MG.nota + ' nota', MG.nota ? RP(Math.round(MG.omzet / MG.nota)) + '/nota' : ''].filter(Boolean).join(' · '),
      banding: mgLalu ? 'minggu lalu sampai ' + RK_NAMA_HARI[kini.getDay()] + ' jam segini: ' + RP(mgLalu.omzet) + (mgLalu.omzet > 0 ? ' (' + rkPersen(MG.omzet, mgLalu.omzet) + ')' : '') : ketMg ? 'minggu lalu ' + ketMg + ' · belum bisa dibandingkan sampai jam segini' : 'minggu lalu belum lengkap tercatat · belum bisa dibandingkan' },
    bulan: { angka: BL.omzet, judul: namaBulanPanjang(hari.slice(0, 7)) + ' · berjalan', sub: [rkMarginTeks((t) => t >= aBl && t <= hari).teks, BL.hariBuka + ' hari buka · ' + BL.nota + ' nota'].filter(Boolean).join(' · '),
      banding: blLalu ? namaBlLalu + ' sampai tanggal ' + blLaluAkhir.getDate() + ': ' + RP(blLalu.omzet) + (blLalu.omzet > 0 ? ' (' + rkPersen(BL.omzet, blLalu.omzet) + ')' : '') : ketBl ? namaBlLalu + ' ' + ketBl + ' · belum bisa dibandingkan' : (ix.mulai && ix.mulai.slice(0, 7) === rkIso(blLaluAwal).slice(0, 7) ? namaBlLalu + ' hanya sejak tanggal ' + Number(ix.mulai.slice(8, 10)) + ' · belum bisa dibandingkan' : 'bulan lalu belum ada catatan · belum bisa dibandingkan') },
    tahun: { angka: TH.omzet, judul: hari.slice(0, 4) + (ix.mulai && ix.mulai > aTh ? ' · sejak ' + Number(ix.mulai.slice(8, 10)) + ' ' + namaBulanPanjang(ix.mulai.slice(0, 7)).split(' ')[0] : ''), sub: TH.hariBuka + ' hari buka · ' + TH.nota + ' nota' + (TH.hariBuka ? ' · rata-rata ' + RP(Math.round(TH.omzet / TH.hariBuka)) + '/hari buka' : ''),
      banding: rkTanpaPotret((Number(hari.slice(0, 4)) - 1) + '-12-31') ? 'tahun lalu sudah tutup buku tanpa potret · belum bisa dibandingkan' : ix.mulai && ix.mulai < aTh ? 'tahun lalu sampai tanggal yang sama: ' + RP(rkJumlahRentang(ix, (Number(hari.slice(0, 4)) - 1) + '-01-01', (Number(hari.slice(0, 4)) - 1) + hari.slice(4)).omzet) : 'Pembanding tahun lalu belum ada — catatan toko baru mulai ' + (ix.mulai ? Number(ix.mulai.slice(8, 10)) + ' ' + namaBulanPanjang(ix.mulai.slice(0, 7)) : 'hari ini') },
  };
  kepala.minggu = Object.assign({}, kepala.hari, { judul: 'Minggu ini · berjalan' });

  const nilaiLapis = {
    m15: ['15 menit terakhir', RP(M15.omzet), M15.nota + ' nota'],
    menit: ['60 menit terakhir', RP(M60.omzet), M60.nota + ' nota'],
    jam: ['Jam ' + rkP2(jamKini) + ' · berjalan', RP((jamIsi[jamKini] || { omzet: 0 }).omzet), ((jamIsi[jamKini] || { nota: new Set() }).nota.size) + ' nota' + (jamSibuk != null ? ' · tersibuk ' + rkP2(jamSibuk) : '')],
    hari: ['Hari ini', RP(H.omzet), H.nota + ' nota' + (kmrSegini ? ' · kemarin jam segini ' + RP(kmrSegini.omzet) : '')],
    minggu: ['Minggu ini', RP(MG.omzet), MG.nota + ' nota' + (mgLalu ? ' · minggu lalu ' + RP(mgLalu.omzet) : '')],
    bulan: [namaBulanPanjang(hari.slice(0, 7)).split(' ')[0], RP(BL.omzet), BL.nota + ' nota' + (blLalu ? ' · ' + namaBlLalu.split(' ')[0] + ' ' + RP(blLalu.omzet) : '')],
    tahun: [hari.slice(0, 4), RP(TH.omzet), TH.hariBuka + ' hari buka · ' + TH.nota + ' nota'],
  };
  const lapisan = LAPISAN[skala].filter(Boolean).map((p, i) => ({ lapis: p, nama: ['Luar', 'Induk', 'Kakek'][i] + ' · ' + nilaiLapis[p][0], nilai: nilaiLapis[p][1], ket: nilaiLapis[p][2] }));

  // umpan: nota hari ini, terbaru dulu
  const petaNota = {}; barisHari.forEach((p) => { const k = rkKunciNota(p); const o = petaNota[k] || (petaNota[k] = { k, jam: p.jam || '', rp: 0, isi: [], cara: bakuCaraBayar(p.caraBayar), nama: p.namaPelanggan || '' }); o.rp += p.hargaTotal || 0; o.isi.push(rkTeksBaris(p)); if ((p.jam || '') > o.jam) o.jam = p.jam; });
  const umpan = Object.values(petaNota).sort((a, b) => (b.jam || '').localeCompare(a.jam || '')).slice(0, 8)
    .map((o) => ({ k: o.k, jam: o.jam, isi: o.isi[0] + (o.isi.length > 1 ? ' +' + (o.isi.length - 1) : '') + (o.nama ? ' · ' + o.nama : '') + (o.cara !== 'Tunai' ? ' · ' + (o.cara === 'Kredit' ? 'BON' : o.cara) : ''), rp: o.rp }));
  const notaTerakhirMenit = barisHari.reduce((a, p) => { const m = rkMenitKe(p); return m !== null && m <= menitKini && m > a ? m : a; }, -1);   // nota berjam SESUDAH sekarang (jam perangkat lain maju) tidak dihitung

  return Object.assign({ skala, hari, jamKini, lapisan, umpan, notaHariIni: H.nota, sejakNotaMenit: notaTerakhirMenit >= 0 ? menitKini - notaTerakhirMenit : null,
    sektor: susunSektor(skala, ix, kini) }, kepala[skala]);
}

/** Kas: total semua kantong dari mesin kasPada(); null = titik kas belum disetel di perangkat ini (layar menolak menebak). */
export function susunKas(kini) {
  const hari = rkIso(kini); const titik = ambilTitikKas(); const total = ingatKasPada();
  let masukLaci = 0, masukRek = 0, keluar = 0;
  ingatGerakanKas().forEach((r) => { if (r.t !== hari) return; if (r.masuk > 0) { if (r.kantong === 'rekening') masukRek += r.masuk; else masukLaci += r.masuk; } keluar += r.keluar || 0; });
  return { adaTitik: !!titik && total !== null, total, titikTanggal: titik ? titik.tanggal : '', masukLaci, masukRek, keluar };
}

/** Perlu perhatian: bon, utang pemasok, stok menipis (aturan laju live: hari tersisa ≤ AMBANG_HARI_KRITIS), pesanan aktif. */
export function susunPerhatian() {
  const out = [];
  const semuaPiutang = hitungPiutang(); const piutang = semuaPiutang.filter((x) => (x.sisa || 0) > 0);
  if (piutang.length) { const tertua = Math.max(...piutang.map((x) => x.umurHari || 0)); out.push({ teks: 'Bon belum lunas · ' + piutang.length + ' nama' + (tertua ? ' · tertua ' + tertua + ' hari' : ''), nilai: RP(piutang.reduce((a, x) => a + x.sisa, 0)), awas: tertua >= 30 }); }
  // no. 4: sisa negatif dulu disaring diam-diam — kini berbunyi (satu aturan: lebihBayarDari di format.js). Angka bon di atas tidak berubah.
  // B1: bagian UANG (bayar melebihi semua bon) dan bagian HAPUS BUKU yang ternyata dibayar disebut terpisah — artinya beda (lihat pecahLebih).
  const lebih = lebihBayarDari(semuaPiutang);
  if (lebih.uang.n) out.push({ teks: 'Kelebihan bayar pelanggan · ' + lebih.uang.n + ' nama (' + lebih.uang.nama.join(', ') + ') — uang pelanggan dipegang toko', nilai: RP(lebih.uang.jumlah), awas: true });
  if (lebih.hapus.n) out.push({ teks: 'Hapus buku yang ternyata dibayar · ' + lebih.hapus.n + ' nama (' + lebih.hapus.nama.join(', ') + ') — hapus bukunya perlu dibalik, bukan uang pelanggan', nilai: RP(lebih.hapus.jumlah), awas: true });
  const up = hitungUtangPemasok(); const totalUp = up.reduce((a, x) => a + (x.totalUtang || 0), 0);
  // Paket F1 + LL-9: bon lama BERGULIR (kartu "bon lama ikut kedatangan terakhir") berumur sejak kedatangan terakhir pemasoknya — SATU aturan dengan Bon pemasok,
  // Menu & Pengingat (petaGulir/gulirBon). Dulu bonnya dibuang dari "bon tertua", jadi Beranda & Bon pemasok menyebut umur berbeda.
  const G = petaGulir(); const hariIni = bpHariKe(hariIniIso(new Date()));
  const umurBon = (px, b) => { const g = gulirBon(G, px.pemasok, b); return g ? Math.max(0, hariIni - bpHariKe(g)) : (b.umurHari || 0); };
  const bonTertua = Math.max(0, ...up.map((x) => Math.max(0, ...(x.bon || []).map((b) => umurBon(x, b)))));
  if (totalUp > 0) out.push({ teks: 'Utang ke pemasok · ' + up.filter((x) => x.totalUtang > 0).length + ' pemasok' + (bonTertua ? ' · bon tertua ' + bonTertua + ' hari' : ''), nilai: RP(totalUp), awas: false });
  // owner 26 Nov 2026 (sensus B127, "Hari + kg per barang"): menipis = di bawah STOK MINIMUM per barang (stok-minimum-logika smBawahDari — penghitung yang SAMA
  // dengan Dasbor). Bawaan = angka hari Belanja (dulu konstanta ≤ AMBANG_HARI_KRITIS 4 hari); buku minus & minimum jumlah ikut.
  const laju = lajuLintas(hitungLajuPakai()); const stokK = stokMerekSaja(ingatStokKarung()); const stokM = ingatStokKemasan();
  const baris = Object.keys(stokK).map((m) => ({ jenis: 'karung', kunci: m, nama: m, sisa: stokK[m].sisaKg || 0, laju: (laju.kgMerk || {})[m] || 0 }))
    .concat(Object.keys(stokM).map((k) => ({ jenis: 'kemasan', kunci: k, nama: stokM[k].namaProduk + ' ' + stokM[k].ukuranKemasan + ' kg', sisa: stokM[k].sisaUnit || 0, laju: (laju.unitKemasan || {})[k] || 0 })));
  const SM = smBawahDari(baris);
  if (SM.n) out.push({ teks: 'Di bawah stok minimum: ' + SM.daftar.slice(0, 3).map((x) => x.nama).join(', ') + (SM.n > 3 ? ' …' : ''), nilai: SM.n + ' barang', awas: true });
  const ps = ambilPesanan().filter(pesananBelumTuntas);
  if (ps.length) out.push({ teks: 'Pesanan belum dibayar · ' + ps.filter((p) => p.status === 'diantar').length + ' sudah diantar', nilai: ps.length + ' pesanan', awas: false });
  return out;
}

export function salam(kini) { const j = kini.getHours(); return j < 11 ? 'Selamat pagi' : j < 15 ? 'Selamat siang' : j < 19 ? 'Selamat sore' : 'Selamat malam'; }
export function tanggalPanjang(kini) { return RK_NAMA_HARI[kini.getDay()] + ', ' + kini.getDate() + ' ' + namaBulanPanjang(rkIso(kini).slice(0, 7)); }
export const kelompokAngka = (n) => { const g = RP(Math.abs(n || 0)).replace(/^Rp\s?/, 'Rp ').split(/[ .]/).map((t, i) => (i >= 2 ? '.' + t : t)); if (n < 0) g[0] = '−' + g[0]; return g; };   // no. 19: omzet bersih bisa minus
