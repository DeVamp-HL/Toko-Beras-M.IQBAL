// EVALUASI USAHA (owner 2 Jan 2027, dari catatan owner "Pelaku Usaha Harus Paham Ini" — video MALAKA / Ferry Irwandi): duduk tiap akhir kuartal & akhir tahun,
// lihat tiga angka (hasil atas modal, margin usaha, uang bebas), produknya dibeli lagi atau tidak, timnya, rencana B, lalu PUTUSKAN. Khusus akun owner.
// Logika TANPA DOM, nama berawalan ev (bundel uji jsc satu lingkup). Dijaga alat-uji/uji_evaluasi.py (kotak pasir + asap data toko + --kontrol).
//
// ATURAN (sama dengan pondasi-logika & rapor-bulan-logika): TIDAK ADA RUMUS UANG TANDINGAN — tiap angka memanggil fungsi sumber yang sudah dipakai layar lain:
//   omzet, laba kotor, laba usaha, laba bersih per bulan → klMarginBulan (Laporan › Laba › Margin & mark-up)
//   harta, utang, modal bersih akhir periode            → kwKekayaan (Laporan › Kuartal) = neraca + hitungan tutup hari akhir bulan
//   ambil pribadi                                       → priveRentang · kasbon owner yang menggerakkan uang → kasbonOwnerKas
//   uang masuk & keluar                                 → lpArusRentang (arus kas mesin)
//   stok, piutang, utang pemasok di dua tanggal         → neracaPada
//   per merek                                           → merekRentang (untung/kg) + lpPembeliMerek · per orang → pdOrangRentang
// UANG BEBAS (free cash flow) = kas bersih toko TANPA gerakan owner. Setor modal & pinjaman owner bukan hasil usaha (dikeluarkan); ambil pribadi, tarik modal,
// bayar utang ke owner & kasbon owner sudah terlanjur keluar dari uang bebas (ditambahkan kembali). Angkanya SELALU ditemani asalnya: uang yang muncul karena stok
// menipis atau bon pemasok menumpuk bukan uang yang dihasilkan — itu sebabnya `asal` dihitung, dan yang tidak bisa dijelaskan DISEBUT (bukan disembunyikan).
// HASIL ATAS MODAL (ROE) hanya punya arti kalau modal bersih (harta − utang) di atas nol. Nol / minus = "belum bisa" + berapa kurangnya, tidak pernah persen palsu.
// Tulisan: dua dokumen aturanToko milik owner — `evaluasi` (daftar evaluasi + angka yang DIBEKUKAN saat pertama disimpan) & `evaluasiRencana` (tujuan & batas
// berhenti). Dua dokumen supaya menyimpan yang satu tidak pernah menimpa yang lain. Staf tidak bisa membacanya (rules: daftar baca staf per id).
import { lpArusRentang, lpBulanDitutup, lpLabaRentang, lpNamaBulan, lpBulanPendek, lpPembeliMerek, lpPertama, lpStatusKg, lpTargetKg, merekRentang, neracaPada } from './laporan-logika.js';
import { klMarginBulan, klPctTeks } from './kpi-laba-logika.js';
import { kwBulan, kwGeser, kwKekayaan, kwKey, kwNama, kwRentang } from './kuartal-logika.js';
import { pdOrangRentang } from './pondasi-logika.js';
import { kasbonOwner, kasbonOwnerKas, priveRentang, ugAturDok, ugBayaran, ugTambahHari } from './uang-logika.js';
import { astDariBiaya } from './aset-tetap-logika.js';
import { ambilPenjualan, ambilTitikKas, ingatPerVersi } from '../data/toko.js';
import { RP, geserBulan, hariIniIso, tanggalPendek } from '../inti/format.js';

export const EV_ID = 'evaluasi';
export const EV_RENCANA_ID = 'evaluasiRencana';
/** Penjaga ukuran dokumen & salah ketik — bukan kebijakan. */
export const EV_MAKS = { n: 24, teks: 800, orang: 300, merek: 12, nOrang: 12 };
/** Evaluasi yang belum ditulis ditagih 14 hari pertama sesudah periodenya berakhir (pola tinjauan bulanan — bukan pengingat abadi). */
export const EV_SUSUL = 14;
/** Periode yang baru berjalan kurang dari sebulan: angkanya tampil, tetapi disebut belum bisa dibaca (satu kali bayar bon sudah membalik semuanya). */
export const EV_DINI = 28;
export const EV_TUJUAN = [['keluarga', 'Dipegang keluarga turun-temurun'], ['besar', 'Dibesarkan, buka cabang'], ['jual', 'Dijual kalau syaratnya pas'], ['lain', 'Lain']].map((x) => ({ id: x[0], nama: x[1] }));
/** Tiga batas berhenti — bawaan MATI (0), angkanya milik owner. maks = penjaga salah ketik. */
export const EV_BATAS = [
  { id: 'rugiBulan', nama: 'Laba usaha minus berturut-turut', satuan: 'bulan', maks: 24, ket: 'hanya bulan yang sudah selesai' },
  { id: 'merekBulan', nama: 'Merek di bawah target untung per kg berturut-turut', satuan: 'bulan', maks: 24, ket: 'targetnya = target untung per kg di Harga › Atur' },
  { id: 'turunKuartal', nama: 'Modal bersih toko turun berturut-turut', satuan: 'kuartal', maks: 12, ket: 'harta − utang di akhir kuartal' }];
export const EV_KOLOM_ORANG = [['bagus', 'Yang bagus'], ['latih', 'Yang perlu dilatih'], ['janji', 'Janji owner ke dia']].map((x) => ({ id: x[0], nama: x[1] }));

const evBil = (n) => typeof n === 'number' && isFinite(n);
const evBulat = (n) => (evBil(n) ? Math.round(n) : null);
const evSatu = (n) => (evBil(n) ? Math.round(n * 10) / 10 : null);
const evSeratus = (n) => (evBil(n) ? Math.round(n * 100) / 100 : null);
const evRapi = (t) => String(t === undefined || t === null ? '' : t).replace(/\r\n/g, '\n').trim();
const evHari = (a, b) => Math.round((Date.parse(b + 'T00:00:00Z') - Date.parse(a + 'T00:00:00Z')) / 86400000) + 1;
const evIngat = (nama, kini, f) => ingatPerVersi(nama + '|' + hariIniIso(kini) + '|' + JSON.stringify(ambilTitikKas()), f);

// ==================== PERIODE: 'YYYY' (tahun) atau 'YYYY-K1'…'YYYY-K4' ====================
export const evSah = (key) => /^\d{4}(-K[1-4])?$/.test(String(key || ''));
export const evTahunKah = (key) => /^\d{4}$/.test(String(key));
export const evNama = (key) => (evTahunKah(key) ? 'Tahun ' + key : kwNama(key));
/** Satu periode: rentang mentah, rentang yang PUNYA catatan (dari = catatan pertama bila periodenya mulai sebelum itu), bulan-bulannya, sudah selesai atau belum. */
export function evPeriode(key, kini) {
  const iso = hariIniIso(kini); const th = evTahunKah(key); const r = th ? { awal: key + '-01-01', akhir: key + '-12-31' } : kwRentang(key); const p = lpPertama();
  const bulan = (th ? ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12'].map((m) => key + '-' + m) : kwBulan(key)).filter((k) => k <= iso.slice(0, 7) && (!p || k >= p.slice(0, 7)));
  const dari = p && p > r.awal ? p : r.awal; const depan = r.awal > iso; const berjalan = !depan && r.akhir >= iso; const sampai = berjalan ? iso : r.akhir; const ada = !!p && !depan && dari <= sampai;
  return { key, nama: evNama(key), jenis: th ? 'tahun' : 'kuartal', awal: r.awal, akhir: r.akhir, dari, sampai, bulan, depan, berjalan, selesai: ada && !berjalan, ada, tengah: ada && dari > r.awal, nHari: ada ? evHari(dari, sampai) : 0, arsip: ada && lpBulanDitutup(dari, sampai).length > 0 };
}
/** Periode yang bisa dibuka, terbaru dulu: tiap tahun diikuti kuartal-kuartalnya (sejak catatan pertama). */
export function evDaftar(kini) {
  const iso = hariIniIso(kini); const p = lpPertama(); if (!p) return []; const out = []; const awal = Number(p.slice(0, 4)); let th = Number(iso.slice(0, 4));
  for (let n = 0; th >= awal && n < 12; th--, n++) [String(th), th + '-K4', th + '-K3', th + '-K2', th + '-K1'].forEach((k) => { const P = evPeriode(k, kini); if (P.ada) out.push(P); });
  return out;
}
/** Periode yang dibuka pertama kali: yang baru saja SELESAI dan belum dievaluasi — awal tahun = tahun lalu, selain itu kuartal lalu; kalau tidak ada, kuartal berjalan. */
export function evBawaan(kini) {
  const iso = hariIniIso(kini); const kw = kwKey(iso); const lalu = kwGeser(kw, -1); const calon = (iso.slice(5, 7) <= '03' ? [String(Number(iso.slice(0, 4)) - 1)] : []).concat([lalu]).filter((k) => evPeriode(k, kini).ada);
  return calon.find((k) => !evSimpanan(k)) || calon[0] || kw;
}

// ==================== TIGA ANGKA ====================
/** Uang bebas satu rentang: kas bersih mesin − uang dari owner + uang ke owner. Belanja modal = pembelian aset tetap dengan uang toko (sudah ada di uang keluar). */
export function evUangBebas(dari, sampai) {
  const a = lpArusRentang(dari, sampai, ugBayaran()); const p = a.pos || {}; const K = kasbonOwnerKas(dari, sampai); const n = (k) => Number(p[k]) || 0;
  const masukOwner = [['Modal & pinjaman dari owner', n('modalSetor')], ['Kasbon owner dikembalikan', K.kembali]]; const keOwner = [['Ambil pribadi dari laci', n('prive')], ['Tarik modal / setor ke owner', n('modalTarik')], ['Kasbon owner', K.ambil], ['Bayar utang toko ke owner', n('bayarUtangOwner')]];
  const jml = (d) => d.reduce((x, r) => x + r[1], 0); const aset = astDariBiaya().filter((x) => x.ada && !x.diarsip && x.kategori === 'toko' && x.tanggal >= dari && x.tanggal <= sampai).reduce((x, r) => x + r.n, 0);
  const bebas = a.bersih - jml(masukOwner) + jml(keOwner);
  return { kasBersih: a.bersih, dariOwner: jml(masukOwner), keOwner: jml(keOwner), rinci: masukOwner.concat(keOwner).filter((r) => r[1]).map((r) => ({ nama: r[0], n: r[1] })), biayaBayar: n('biayaBulanan') + n('harian'), bebas, belanjaModal: aset, operasi: bebas + aset };
}
/** Posisi yang menjelaskan uang bebas pada AKHIR hari `iso` (null = sekarang): nilai stok, piutang, kasbon pegawai (tanpa owner), piutang & utang pemasok. */
function evPosisi(iso, kini) {
  const N = neracaPada(iso, kini).N || {}; const kb = Number(N.kasbon) || 0;
  return { stok: Number(N.stok) || 0, piutang: Number(N.piutang) || 0, kasbon: kb - (kasbonOwner(iso).sisa || 0), piutangPemasok: Number(N.piutangPemasok) > 0 ? N.piutangPemasok : 0, utangPemasok: Number(N.utangPemasok) || 0 };
}
/**
 * Dari mana uang bebas itu datang: laba bersih + penyusutan (bukan uang keluar) − belanja aset + stok turun + bon pemasok naik − piutang naik − kasbon pegawai naik.
 * Dua penyesuai lagi yang ada di laba tapi tidak di arus kas: biaya yang dicatat & dibayar di waktu berbeda (jatah harian vs hari bayar, biaya dari dompet owner) dan
 * lebih/kurang laci. Sisanya = 'lain' — DISEBUT, jadi barisnya selalu menutup sampai rupiah. Posisi awal = malam sebelum `dari`; rentang yang mulai sebelum / tepat di catatan pertama tidak punya posisi awal → dimulai tanggal 1
 * bulan berikutnya (dan itu disebut).
 */
export function evAsal(P, kini) {
  const p = lpPertama(); const geser = p && P.dari <= p; const dari = geser ? geserBulan(p.slice(0, 7), 1) + '-01' : P.dari;
  if (dari > P.sampai) return { ada: false, kenapa: 'posisi toko sebelum ' + tanggalPendek(p) + ' tidak tercatat' };
  const U = evUangBebas(dari, P.sampai); const a = evPosisi(ugTambahHari(dari, -1), kini), b = evPosisi(P.berjalan ? null : P.sampai, kini); const L = lpLabaRentang(dari, P.sampai, ugBayaran()); const nol = (x) => (Math.round(x) === 0 ? 0 : Math.round(x));
  const baris = [['laba', 'Laba bersih', L.labaBersih], ['susut', 'Penyusutan aset (bukan uang keluar)', Number(L.penyusutan) || 0], ['aset', 'Beli aset tetap', -(Number(L.asetDariBiaya) || 0)], ['stok', b.stok <= a.stok ? 'Stok menipis' : 'Stok bertambah', a.stok - b.stok],
    ['bon', b.utangPemasok >= a.utangPemasok ? 'Bon pemasok bertambah' : 'Bon pemasok dilunasi', (b.utangPemasok - a.utangPemasok) - (b.piutangPemasok - a.piutangPemasok)], ['piutang', b.piutang <= a.piutang ? 'Piutang pelanggan tertagih' : 'Piutang pelanggan bertambah', a.piutang - b.piutang],
    ['kasbon', b.kasbon <= a.kasbon ? 'Kasbon pegawai kembali' : 'Kasbon pegawai bertambah', a.kasbon - b.kasbon],
    ['waktu', 'Biaya dicatat & dibayar di waktu berbeda', (Number(L.jatahBulanan) || 0) + (Number(L.harianToko) || 0) - U.biayaBayar], ['laci', 'Lebih / kurang laci (ada di laba, tidak di arus kas)', -(Number(L.lebihKurangKas) || 0)]].map((r) => ({ id: r[0], nama: r[1], n: nol(r[2]) }));
  const bebas = Math.round(U.bebas); const lain = bebas - baris.reduce((x, r) => x + r.n, 0);
  return { ada: true, dari, sampai: P.sampai, digeser: !!geser, bebas, baris: baris.filter((r) => r.n).concat([{ id: 'lain', nama: 'Belum terjelaskan', n: lain }]), lain };
}
/** Semua angka satu periode, siap digambar DAN siap dibekukan (hanya angka, teks pendek & daftar pendek). Bagian yang tidak bisa dihitung = { ada: false, kenapa }. */
export function evAngka(key, kini) { return evIngat('evAngka|' + key, kini, () => evAngkaHitung(key, kini)); }
function evAngkaHitung(key, kini) {
  const P = evPeriode(key, kini); const out = { key, nama: P.nama, dari: P.dari, sampai: P.sampai, berjalan: P.berjalan, tengah: P.tengah, arsip: P.arsip, dini: P.ada && P.nHari < EV_DINI, nHari: P.nHari, tanggal: hariIniIso(kini) };
  if (!P.ada) return Object.assign(out, { ada: false, kenapa: P.depan ? P.nama + ' belum mulai' : 'belum ada catatan' });
  const aman = (f) => { try { return f(); } catch (e) { console.error('evaluasi ' + key, e); return { ada: false, galat: true, kenapa: 'gagal dihitung: ' + String((e && e.message) || e) }; } };
  out.ada = true; out.margin = aman(() => evMargin(P, kini)); out.modal = aman(() => evModal(P, out.margin, kini)); out.uang = aman(() => evUang(P, kini)); out.produk = aman(() => evProduk(P)); out.tim = aman(() => evTim(P)); return out;
}
function evMargin(P, kini) {
  const B = P.bulan.map((k) => { const M = klMarginBulan(k, kini); return { key: k, pendek: lpBulanPendek(k), ada: !M.tanpaCatatan, omzet: Math.round(M.omzet || 0), kotor: Math.round(M.labaKotor || 0), usaha: Math.round(M.labaUsaha || 0), bersih: Math.round(M.labaBersih || 0), pct: evSeratus(M.omzet > 0 ? M.labaUsaha / M.omzet * 100 : null) }; });
  const jml = (k) => B.reduce((a, b) => a + (b.ada ? b[k] : 0), 0); const omzet = jml('omzet'), kotor = jml('kotor'), usaha = jml('usaha');
  if (!(omzet > 0)) return { ada: false, kenapa: 'belum ada omzet yang modalnya tercatat', bulan: B, bersih: jml('bersih') };
  // bantal: biaya dianggap tetap, laba kotor turun sebanding omzet → omzet boleh turun (laba usaha ÷ laba kotor) sebelum laba usaha nol
  return { ada: true, omzet, kotor, usaha, bersih: jml('bersih'), pct: evSeratus(usaha / omzet * 100), bantal: usaha > 0 && kotor > 0 ? evSatu(Math.min(100, usaha / kotor * 100)) : null, kurangOmzet: usaha < 0 && kotor > 0 ? Math.round(-usaha / (kotor / omzet)) : null, bulan: B };
}
/** Modal bersih di akhir periode & hasil atas modal. Awal periode dipakai untuk rata-rata hanya bila modal di kedua ujung bisa dihitung. */
function evModal(P, M, kini) {
  const laba = M && evBil(M.bersih) ? M.bersih : null; const prive = P.arsip ? null : Math.round(priveRentang(P.dari, P.sampai).total); const tinggal = evBil(laba) && evBil(prive) ? laba - prive : null; const kasbon = P.arsip ? null : Math.round(kasbonOwner(P.berjalan ? null : P.sampai).sisa || 0);
  const kwAkhir = P.jenis === 'tahun' ? (P.berjalan ? kwKey(P.sampai) : P.key + '-K4') : P.key; const A = kwKekayaan(kwAkhir, kini); const dasar = { laba, prive, tinggal, kasbon };
  if (!A.ada) return Object.assign({ ada: false, kenapa: A.kenapa }, dasar);
  const kwAwal = kwGeser(P.jenis === 'tahun' ? P.key + '-K1' : P.key, -1); const pertama = lpPertama(); const L = P.tengah || !pertama || kwRentang(kwAwal).akhir < pertama ? null : kwKekayaan(kwAwal, kini);
  const akhir = Math.round(A.bersih), awal = L && L.ada ? Math.round(L.bersih) : null; const pembagi = awal === null ? akhir : (awal + akhir) / 2; const bisa = akhir > 0 && pembagi > 0 && evBil(laba);
  const roe = bisa ? laba / pembagi * 100 : null; const harta = A.aset > 0 && evBil(laba) ? laba / A.aset * 100 : null; const setahun = (x) => (x === null ? null : evSatu(x * 365 / P.nHari));
  const perBulan = evBil(tinggal) ? tinggal / P.nHari * 30 : null; const kurang = akhir <= 0 ? -akhir : 0;
  return Object.assign({ ada: true, aset: Math.round(A.aset), kewajiban: Math.round(A.kewajiban), awal, akhir, utangPct: A.aset > 0 ? evSatu(A.kewajiban / A.aset * 100) : null, roe: evSatu(roe), roeTahun: setahun(roe), hasilHarta: evSatu(harta), hasilHartaTahun: setahun(harta),
    kurang, bulanPlus: kurang > 0 && perBulan > 0 ? Math.ceil(kurang / perBulan) : null, perBulan: evBulat(perBulan) }, dasar);
}
function evUang(P, kini) {
  if (P.arsip) return { ada: false, kenapa: 'catatan kasbon & ambil pribadi tahun ini sudah diarsip tutup buku, jadi gerakan owner tidak bisa dipisahkan lagi' };
  const U = evUangBebas(P.dari, P.sampai); let asal; try { asal = evAsal(P, kini); } catch (e) { console.error('evaluasi asal uang', e); asal = { ada: false, kenapa: 'gagal dihitung: ' + String((e && e.message) || e) }; }
  return { ada: true, kasBersih: Math.round(U.kasBersih), dariOwner: Math.round(U.dariOwner), keOwner: Math.round(U.keOwner), rinci: U.rinci.map((r) => ({ nama: r.nama, n: Math.round(r.n) })), bebas: Math.round(U.bebas), belanjaModal: Math.round(U.belanjaModal), asal };
}
function evProduk(P) {
  if (P.arsip) return { ada: false, kenapa: 'nota tahun ini sudah diarsip tutup buku' };
  const B = lpPembeliMerek(P.dari, P.sampai); if (!B.merek.length) return { ada: false, kenapa: 'belum ada jualan beras bermerek' }; const R = merekRentang(P.dari, P.sampai).merek; const T = lpTargetKg();
  const semua = B.merek.map((m) => { const g = R[m.merek] || null; return { merek: m.merek, omzet: Math.round(m.omzet), nBaris: m.nBaris, pembeli: m.pembeli, ulang: m.ulang, ulangPct: m.pembeli > 0 ? evSatu(m.ulang / m.pembeli * 100) : null, tanpaPotonganPct: m.nDaftar > 0 ? evSatu(m.tanpaPotongan / m.nDaftar * 100) : null, untungKg: g ? evBulat(g.marginKg) : null, status: g ? lpStatusKg(g, T) : null }; });
  return { ada: true, n: semua.length, cakupan: evSatu(B.cakupan), targetKg: T.rp > 0 ? Math.round(T.rp) : null, merek: semua.slice(0, EV_MAKS.merek), sisa: Math.max(0, semua.length - EV_MAKS.merek) };
}
function evTim(P) {
  if (P.arsip) return { ada: false, kenapa: 'nota & tutup hari tahun ini sudah diarsip tutup buku' };
  const R = pdOrangRentang(P.dari, P.sampai); if (!R.daftar.length) return { ada: false, kenapa: 'belum ada catatan' };
  return { ada: true, tanpaNama: R.tanpaNama, orang: R.daftar.filter((o) => o.nama).slice(0, EV_MAKS.nOrang).map((o) => ({ nama: o.nama, nota: o.nota, omzet: Math.round(o.omzet), batal: o.batal, nego: o.nego, potongan: Math.round(o.potongan), tutup: o.tutup, nSelisih: o.nSelisih, selisih: Math.round(o.selisih), kalimat: String(o.kalimat).slice(0, 240) })) };
}

// ==================== KALIMAT (dari angkanya saja — sama untuk angka hidup & angka beku) ====================
const evPct = (n) => klPctTeks(n);
const evLama = (n) => (n >= 24 ? '±' + evSatu(n / 12).toString().replace('.', ',') + ' tahun' : n + ' bulan');
export function evKalimatModal(M) {
  if (!M || !M.ada) return 'Hasil atas modal belum bisa dihitung' + (M && M.kenapa ? ' — ' + M.kenapa : '') + '.';
  const utang = 'Dari tiap Rp1.000 harta, ' + RP(Math.round(M.kewajiban / M.aset * 1000)) + ' dibiayai utang.';
  if (M.akhir <= 0) return 'Belum bisa dihitung: utang toko ' + (M.kurang > 0 ? 'lebih besar ' + RP(M.kurang) + ' dari' : 'persis sebesar') + ' hartanya, jadi belum ada modal bersih untuk dibagi. '
    + (M.tinggal === null ? '' : M.tinggal > 0 ? 'Yang tinggal di toko sesudah ambil pribadi ±' + RP(M.perBulan) + ' sebulan' + (M.bulanPlus === null ? '.' : ' — dengan laju itu modal bersih jadi plus kira-kira ' + evLama(M.bulanPlus) + ' lagi.')
      : 'Yang diambil untuk pribadi ' + RP(M.prive) + ', labanya ' + RP(M.laba) + ' — selama yang diambil tidak lebih kecil dari laba, modal bersih tidak akan jadi plus.');
  return (M.roe === null ? 'Labanya belum bisa dihitung. ' : 'Tiap Rp1.000 modal sendiri menghasilkan ' + RP(Math.round(M.roe * 10)) + ' laba bersih di periode ini (setara ' + evPct(M.roeTahun) + ' setahun). ') + utang + (M.utangPct > 50 && M.roe !== null ? ' Lebih dari separuh harta dari utang membuat persennya terlihat tinggi — baca bersama hasil atas harta.' : '');
}
export function evKalimatMargin(M) {
  if (!M || !M.ada) return 'Margin usaha belum bisa dihitung' + (M && M.kenapa ? ' — ' + M.kenapa : '') + '.';
  if (M.usaha < 0) return 'Dari tiap Rp1.000 omzet toko kehilangan ' + RP(Math.round(-M.usaha / M.omzet * 1000)) + ' sesudah semua biaya jalan dibayar.' + (M.kurangOmzet === null ? ' Laba kotornya nol atau minus — bahasannya harga jual, bukan omzet.' : ' Untuk impas dengan margin yang sama butuh tambahan omzet ' + RP(M.kurangOmzet) + '.');
  return 'Dari tiap Rp1.000 omzet tersisa ' + RP(Math.round(M.usaha / M.omzet * 1000)) + ' sesudah semua biaya jalan dibayar.' + (M.bantal === null ? '' : ' Omzet boleh turun ' + evPct(M.bantal) + ' sebelum toko rugi (kalau biaya dan margin kotornya tetap).');
}
/** Penjelas asal uang bebas: diperingatkan bila stok yang menipis + bon yang menumpuk LEBIH BESAR dari labanya dan menutup separuh uang bebas atau lebih — uang itu akan
 *  diminta kembali. Asal yang mulainya digeser (awal sistem) bicara tentang rentangnya sendiri, tidak dicampur dengan angka periode penuh. */
export function evKalimatUang(U) {
  if (!U || !U.ada) return 'Uang bebas belum bisa dihitung' + (U && U.kenapa ? ' — ' + U.kenapa : '') + '.'; const A = U.asal;
  const inti = U.bebas >= 0 ? 'Usahanya menyisakan uang ' + RP(U.bebas) + ' sebelum ada yang mengalir dari atau ke owner.' : 'Usahanya kekurangan uang ' + RP(-U.bebas) + ' — ditutup dari uang owner atau sisa uang sebelumnya.';
  if (!A || !A.ada) return inti + ' Asalnya belum bisa dirinci' + (A && A.kenapa ? ' — ' + A.kenapa : '') + '.';
  const n = (id) => { const b = A.baris.find((x) => x.id === id); return b ? b.n : 0; }; const pinjam = [['stok yang menipis', n('stok')], ['bon pemasok yang bertambah', n('bon')]].filter((x) => x[1] > 0); const jml = pinjam.reduce((a, x) => a + x[1], 0);
  return inti + (A.digeser ? ' Sejak ' + tanggalPendek(A.dari) + ' saja: ' + RP(A.bebas) + '.' : '') + (A.bebas > 0 && jml >= A.bebas / 2 && jml > Math.max(0, n('laba')) ? ' Awas: sumber terbesarnya ' + pinjam.map((x) => x[0] + ' (' + RP(x[1]) + ')').join(' dan ') + ', sedangkan labanya ' + (n('laba') > 0 ? 'cuma ' + RP(n('laba')) : n('laba') < 0 ? 'minus ' + RP(-n('laba')) : 'nol') + '. Uang itu akan dipakai lagi saat belanja stok' + (n('bon') > 0 ? ' dan bayar bon' : '') + '.' : '');
}

// ==================== SIMPANAN ====================
const evTeksAman = (t, n) => evRapi(t).slice(0, n);
const evSalin = (x) => { try { return JSON.parse(JSON.stringify(x)); } catch (e) { return null; } };   // buang undefined / NaN (Firestore menolaknya)
/** Evaluasi tersimpan, periode terbaru dulu: [{ key, tanggal, jam, orang: { nama: { bagus, latih, janji } }, jalan, macet, putusan, angka }]. */
export function evSemua() {
  const d = ugAturDok(EV_ID) || {}; const akhir = (k) => (evTahunKah(k) ? k + '-Z' : k);
  return (Array.isArray(d.daftar) ? d.daftar : []).filter((x) => x && evSah(x.key) && evRapi(x.putusan)).map((x) => { const orang = {}; Object.keys(x.orang && typeof x.orang === 'object' ? x.orang : {}).forEach((n) => { const o = x.orang[n] || {}; const r = {}; EV_KOLOM_ORANG.forEach((k) => { r[k.id] = evRapi(o[k.id]); }); if (EV_KOLOM_ORANG.some((k) => r[k.id])) orang[n] = r; });
    return { key: String(x.key), nama: evNama(x.key), tanggal: String(x.tanggal || ''), jam: String(x.jam || ''), orang, jalan: evRapi(x.jalan), macet: evRapi(x.macet), putusan: evRapi(x.putusan), angka: x.angka && typeof x.angka === 'object' ? x.angka : null }; }).sort((a, b) => akhir(b.key).localeCompare(akhir(a.key)));
}
export const evSimpanan = (key) => evSemua().find((x) => x.key === String(key)) || null;
/** Evaluasi tersimpan yang periodenya berakhir SEBELUM periode ini — janji & putusannya ditagih lagi. Kuartal terakhir suatu tahun berakhir bersamaan dengan tahunnya: bukan "sebelum". */
export function evSebelum(key, kini) { const P = evPeriode(key, kini); return evSemua().map((x) => ({ x, akhir: evPeriode(x.key, kini).akhir })).filter((r) => r.akhir < P.awal || (r.akhir < P.akhir && r.x.key !== String(key))).sort((a, b) => b.akhir.localeCompare(a.akhir)).map((r) => r.x)[0] || null; }
export function evDraf(key, kini) {
  const S = evSimpanan(key); const A = evAngka(key, kini); const nama = {}; (A.tim && A.tim.ada ? A.tim.orang : []).forEach((o) => { nama[o.nama] = 1; }); if (S) Object.keys(S.orang).forEach((n) => { nama[n] = 1; });
  const orang = {}; Object.keys(nama).filter((n) => !evOwner(n)).forEach((n) => { orang[n] = Object.assign({ bagus: '', latih: '', janji: '' }, S ? S.orang[n] : null); });
  return { key: String(key), jalan: S ? S.jalan : '', macet: S ? S.macet : '', putusan: S ? S.putusan : '', orang, ada: !!S };
}
/** Owner tidak mengevaluasi dirinya sebagai pegawai. */
export const evOwner = (nama) => evRapi(nama).toLowerCase() === 'owner';
/** Simpan satu evaluasi. Putusan WAJIB; periode harus SUDAH selesai. Angka dibekukan saat pertama disimpan — mengubah tulisan tidak mengganti angkanya. */
export function susunEvaluasi(d, w, kini) {
  const key = String((d && d.key) || ''); if (!evSah(key)) return { tolak: 'Periode evaluasi tidak dikenal' }; const P = evPeriode(key, kini); if (!P.ada) return { tolak: P.nama + ' belum punya catatan' };
  if (!P.selesai) return { tolak: P.nama + ' masih berjalan — evaluasinya disimpan sesudah ' + tanggalPendek(P.akhir) };
  const jalan = evRapi(d.jalan), macet = evRapi(d.macet), putusan = evRapi(d.putusan); if (putusan.length < 3) return { tolak: 'Tulis putusannya — apa yang dikerjakan di periode berikutnya' };
  if ([jalan, macet, putusan].some((t) => t.length > EV_MAKS.teks)) return { tolak: 'Tiap bagian paling panjang ' + EV_MAKS.teks + ' huruf' };
  const orang = {}; const sumber = d.orang && typeof d.orang === 'object' ? d.orang : {}; for (const n of Object.keys(sumber).slice(0, EV_MAKS.nOrang)) { const o = {}; EV_KOLOM_ORANG.forEach((k) => { o[k.id] = evRapi(sumber[n] && sumber[n][k.id]); }); if (EV_KOLOM_ORANG.some((k) => o[k.id].length > EV_MAKS.orang)) return { tolak: 'Catatan ' + n + ' paling panjang ' + EV_MAKS.orang + ' huruf per bagian' }; if (EV_KOLOM_ORANG.some((k) => o[k.id])) orang[n] = o; }
  const lama = evSimpanan(key); if (lama && lama.jalan === jalan && lama.macet === macet && lama.putusan === putusan && JSON.stringify(lama.orang) === JSON.stringify(orang)) return { tolak: 'Tidak ada yang diubah' };
  const angka = lama && lama.angka ? lama.angka : evSalin(evAngka(key, kini)); const x = { key, tanggal: lama ? lama.tanggal : w.tanggal, jam: lama ? lama.jam : w.jam, orang, jalan, macet, putusan, angka };
  const daftar = [x].concat(evSemua().filter((y) => y.key !== key)); if (daftar.length > EV_MAKS.n) return { tolak: 'Sudah ada ' + EV_MAKS.n + ' evaluasi tersimpan — hapus yang paling lama dulu' };
  return evTulis(daftar, w, 'Evaluasi ' + P.nama + (lama ? ' diubah (angkanya tetap yang dibekukan ' + tanggalPendek(lama.tanggal) + ')' : ' tersimpan, angkanya dibekukan hari ini'));
}
function evTulis(daftar, w, kabar) {
  return { dokumen: [{ koleksi: 'aturanToko', data: { id: EV_ID, tanggal: w.tanggal, jam: w.jam, daftar: daftar.map((x) => ({ key: x.key, tanggal: x.tanggal, jam: x.jam, orang: x.orang, jalan: x.jalan, macet: x.macet, putusan: x.putusan, angka: x.angka || null })) } }], patch: { evDraf: null, yakinEv: null, kabar, kabarAwas: false } };
}
export function susunHapusEvaluasi(key, w, yakin) {
  const S = evSimpanan(key); if (!S) return { tolak: 'Evaluasi itu sudah tidak ada' }; if (!yakin) return { perluYakin: true, tolak: 'Hapus evaluasi ' + S.nama + '? Angka yang dibekukan ikut hilang. Ketuk sekali lagi.' };
  return evTulis(evSemua().filter((x) => x.key !== S.key), w, 'Evaluasi ' + S.nama + ' dihapus');
}

// ==================== RENCANA B ====================
export function evRencana() {
  const d = ugAturDok(EV_RENCANA_ID) || {}; const b = d.batas && typeof d.batas === 'object' ? d.batas : {}; const batas = {}; EV_BATAS.forEach((x) => { const n = Number(b[x.id]); batas[x.id] = Number.isInteger(n) && n >= 1 && n <= x.maks ? n : 0; });
  const tujuan = EV_TUJUAN.some((t) => t.id === d.tujuan) ? d.tujuan : ''; const teks = evRapi(d.teks), syarat = evRapi(d.syarat);
  return { tujuan, tujuanNama: tujuan ? EV_TUJUAN.find((t) => t.id === tujuan).nama : '', teks, syarat, batas, nyala: EV_BATAS.some((x) => batas[x.id] > 0), ada: !!(tujuan || teks || syarat || EV_BATAS.some((x) => batas[x.id] > 0)), tanggal: String(d.tanggal || '') };
}
export function evDrafRencana() { const R = evRencana(); const d = { tujuan: R.tujuan, teks: R.teks, syarat: R.syarat }; EV_BATAS.forEach((x) => { d[x.id] = R.batas[x.id] ? String(R.batas[x.id]) : ''; }); return d; }
export function susunRencana(d, w) {
  const batas = {}; for (const x of EV_BATAS) { const t = evRapi(d && d[x.id]); if (!t) { batas[x.id] = 0; continue; } if (!/^\d+$/.test(t) || Number(t) > x.maks) return { tolak: x.nama + ': tulis angka bulat 1–' + x.maks + ', atau kosongkan untuk mematikan' }; batas[x.id] = Number(t); }
  const tujuan = EV_TUJUAN.some((t) => t.id === (d && d.tujuan)) ? d.tujuan : ''; const teks = evRapi(d && d.teks), syarat = evRapi(d && d.syarat);
  if (tujuan === 'lain' && !teks) return { tolak: 'Tujuan "Lain" perlu ditulis apa' }; if (teks.length > EV_MAKS.teks || syarat.length > EV_MAKS.teks) return { tolak: 'Tiap bagian paling panjang ' + EV_MAKS.teks + ' huruf' };
  return { dokumen: [{ koleksi: 'aturanToko', data: { id: EV_RENCANA_ID, tanggal: w.tanggal, jam: w.jam, tujuan, teks, syarat, batas } }], patch: { evRencanaDraf: null, kabar: 'Rencana B tersimpan' + (EV_BATAS.some((x) => batas[x.id]) ? '' : ' — semua batas masih mati'), kabarAwas: false } };
}
/** Batas yang KENA sekarang, dari bulan / kuartal yang SUDAH SELESAI. Batas 0 = tidak diperiksa. Bulan yang belum bisa dihitung memutus hitungan (tidak dianggap rugi). */
export function evKena(kini) { const B = evRencana().batas; return evIngat('evKena|' + JSON.stringify(B), kini, () => evKenaHitung(B, kini)); }
function evKenaHitung(B, kini) {
  const iso = hariIniIso(kini); const bulanLalu = geserBulan(iso.slice(0, 7), -1); const p = lpPertama(); const out = []; if (!p) return out; const utuh = (k) => k + '-01' >= p || k === p.slice(0, 7); const nBulan = (n) => { const d = []; for (let i = 0; i < n; i++) d.push(geserBulan(bulanLalu, -i)); return d; };
  if (B.rugiBulan) { const D = nBulan(B.rugiBulan); const M = D.every(utuh) ? D.map((k) => klMarginBulan(k, kini)) : []; if (M.length && M.every((m) => !m.tanpaCatatan && m.labaUsaha < 0)) out.push({ id: 'rugiBulan', kunci: bulanLalu, teks: 'Laba usaha minus ' + B.rugiBulan + ' bulan berturut-turut', ket: M.slice().reverse().map((m, i) => lpBulanPendek(D[D.length - 1 - i]) + ' ' + RP(Math.round(m.labaUsaha))).join(' · '), n: Math.round(-M.reduce((a, m) => a + m.labaUsaha, 0)) }); }
  if (B.merekBulan) { const T = lpTargetKg(); const D = nBulan(B.merekBulan);
    if (T.rp > 0 && D.every(utuh) && !lpBulanDitutup(D[D.length - 1] + '-01', bulanLalu + '-28').length) { const R = D.map((k) => merekRentang(k + '-01', ugTambahHari(geserBulan(k, 1) + '-01', -1)).merek);
      Object.keys(R[0]).filter((m) => R.every((r) => r[m] && lpStatusKg(r[m], T) === 'bawah')).sort().forEach((m) => out.push({ id: 'merekBulan', kunci: bulanLalu + '|' + m, merek: m, teks: m + ' di bawah target untung ' + B.merekBulan + ' bulan berturut-turut', ket: 'target ' + RP(T.rp) + '/kg · ' + D.map((k, i) => lpBulanPendek(k) + ' ' + RP(Math.round(R[i][m].marginKg))).reverse().join(' · '), n: 0 })); } }
  if (B.turunKuartal) { const q0 = kwGeser(kwKey(iso), -1); const Q = []; for (let i = 0; i <= B.turunKuartal; i++) Q.push(kwGeser(q0, -i)); const K = Q.every((q) => kwRentang(q).akhir >= p) ? Q.map((q) => kwKekayaan(q, kini)) : [];
    if (K.length && K.every((k) => k.ada) && K.slice(0, -1).every((k, i) => k.bersih < K[i + 1].bersih)) out.push({ id: 'turunKuartal', kunci: q0, teks: 'Modal bersih toko turun ' + B.turunKuartal + ' kuartal berturut-turut', ket: K.map((k, i) => kwNama(Q[i]) + ' ' + RP(Math.round(k.bersih))).reverse().join(' · '), n: Math.round(K[K.length - 1].bersih - K[0].bersih) }); }
  return out;
}

// ==================== PENGINGAT (owner saja; diteruskan app.js lewat lokal.peringatan) ====================
/** Evaluasi yang belum ditulis (14 hari pertama sesudah periodenya berakhir; Januari = tahun lalu, bukan dua tagihan) + batas rencana B yang kena (14 hari pertama bulan). */
export function evSumberPengingat(kini) {
  const iso = hariIniIso(kini); const out = []; const adaJual = (P) => ambilPenjualan().some((p) => p.tanggal >= P.awal && p.tanggal <= P.akhir); const lalu = kwGeser(kwKey(iso), -1); const key = /-K4$/.test(lalu) ? lalu.slice(0, 4) : lalu; const P = evPeriode(key, kini); const jatuh = ugTambahHari(P.akhir, 1);
  if (P.selesai && evHari(jatuh, iso) <= EV_SUSUL && !evSimpanan(key) && adaJual(P)) out.push({ id: 'evaluasi|' + key, jenis: 'evaluasi', kunci: key, teks: 'Tulis evaluasi ' + P.nama, siapa: 'evaluasi', jatuh, n: 0, ket: 'tiga angka, produk, tim, putusan — Laporan › Evaluasi' + (P.jenis === 'tahun' ? ' · tulis SEBELUM tutup buku ' + key : '') });
  if (Number(iso.slice(8, 10)) <= EV_SUSUL) evKena(kini).forEach((k) => out.push({ id: 'evaluasi|batas|' + k.id + '|' + k.kunci, jenis: 'evaluasi', kunci: k.id, teks: 'Batas rencana B kena: ' + k.teks, siapa: 'evaluasi', jatuh: iso.slice(0, 7) + '-01', n: 0, ket: k.ket + ' — Laporan › Evaluasi › Rencana B' }));
  return out;
}
