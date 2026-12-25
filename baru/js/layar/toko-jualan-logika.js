// LAYAR JUALAN TABLET (owner 23–24 Des 2026: "layar = toko") — HITUNGAN murni, tanpa DOM. Gambarnya toko-jualan.js, mesin nota tetap jual-logika.js.
// Yang dihitung di sini: barang apa berdiri di mana (dari STOK yang hidup, yang paling laku 14 hari di depan), menebak beras dari harga yang diketik,
// lembaran uang, pilihan "minta murah" (batas nego orang yang jaga, tidak pernah lewat), dan ejaan nama pembeli baru.
import { ambilPenjualan, petaBukuWadah, petaUkuran } from '../data/toko.js';
import { hariIniIso } from '../inti/format.js';
import { ngKunciBarang, ngAtur, ngJatah, ngModalSatuan, ngBatas } from './nego-logika.js';
import { gabungTakaran } from './struk-logika.js';
import { JB_BELUM, jbJenisChip, jbJenisMerk, jbUrutJenis } from './jenis-beras-logika.js';
import { kunciPelanggan } from '../mesin/pembantu.js';

export const TJ_DEPAN = 11;        // halaman pertama Karung / Bungkusan: 11 barang + kotak "lain" = 12 petak
export const TJ_KOTAK = 8;         // kotak kayu di depan = wadah literan toko (Stok › Atur wadah)
export const TJ_KARUNG_BUKA = 3;   // karung terbuka di belakang = literan tanpa wadah yang paling laku
export const TJ_SARING = 5;        // daftar sependek ini ke bawah tidak perlu disaring per jenis beras
export const TJ_HARI_LAKU = 14;    // urutan "paling laku" = 14 hari terakhir
export const TJ_HARI_TEBAK = 60;   // tebakan dari harga melihat 60 hari (jumlah yang biasa dibeli orang)
/** Lembaran rupiah: [nominal, warna uangnya]. 500 = koin. */
export const TJ_LEMBAR = [[100000, '#c8323a'], [50000, '#1f5fa8'], [20000, '#2d8246'], [10000, '#6b4596'], [5000, '#8f5a2b'], [2000, '#66707a'], [1000, '#7d7a14'], [500, '#4b5560']];
export const TJ_JUMLAH = { liter: [1, 2, 3, 4, 5, 10, 0.5, 1.5], karung: [1, 2, 3, 4, 5, 10, 0.5, 1.5], bungkus: [1, 2, 3, 4, 5, 6, 8, 10] };
const TEBAK_LITER = [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20]; const TEBAK_UTUH = [1, 2, 3, 4, 5]; const TEBAK_KARUNG = [0.5, 1, 1.5, 2, 3, 4, 5];   // ½ karung = 1 dari 5 penjualan karung (20 Nov–23 Des 2026)
const POTONGAN = [500, 1000, 2000, 3000, 5000, 10000, 20000];

export const tjBulat = (n) => Math.ceil(Math.round((Number(n) || 0) * 100) / 100 / 500 - 1e-9) * 500;   // tunai naik ke Rp500 (aturan toko)
/** ½, 1½, 2½ ditulis seperti orang menyebutnya. */
export const tjTeksJumlah = (n) => { const x = Number(n) || 0; const u = Math.floor(x); return x - u === 0.5 ? (u ? u + '½' : '½') : String(Math.round(x * 100) / 100).replace('.', ','); };
/** Kunci barang sama dengan kunci Sering & nego: karung|merek|berat, kemasan|kunci, literan|wadah atau merek. */
export const tjId = (c) => c.jalur + '|' + c.kunci + (c.jalur === 'karung' ? '|' + c.berat : '');
export const tjJenis = (c) => (c.jalur === 'literan' ? 'liter' : c.jalur === 'karung' ? 'karung' : 'bungkus');
const geserHari = (iso, n) => new Date(Date.parse(iso + 'T00:00:00Z') + n * 86400000).toISOString().slice(0, 10);

/** Seberapa laku tiap barang: { id: { baru: kali dalam 14 hari, semua: kali dalam 60 hari, q: { jumlah: kali } } }. Satu takaran wadah dihitung sekali. */
export function tjLaku(sekarang) {
  const hari = hariIniIso(sekarang); const b14 = geserHari(hari, -TJ_HARI_LAKU); const b60 = geserHari(hari, -TJ_HARI_TEBAK); const o = {};
  // satu takaran dari wadah campuran = beberapa baris (satu per merek asal) → digabung dulu supaya 5 liter tetap 5 liter, bukan 3 + 2
  gabungTakaran(ambilPenjualan().filter((p) => String(p.tanggal || '') >= b60)).forEach((p) => {
    const id = ngKunciBarang(p); if (!id) return;
    const x = o[id] || (o[id] = { baru: 0, semua: 0, q: {} }); x.semua += 1; if (String(p.tanggal) >= b14) x.baru += 1;
    const j = p.jenis === 'literan' ? Number(p.jumlahLiter) || 0 : p.jenis === 'karung' ? Number(p.jumlahKarung) || 0 : Number(p.jumlahUnit) || 0;
    if (j > 0) x.q[j] = (x.q[j] || 0) + 1;
  });
  return o;
}
/** Satu barang di layar toko, dari chip rak yang hidup. `habis` = tidak ada yang bisa dijual sekarang. */
export function tjBarang(c, laku) {
  const L = (laku && laku[tjId(c)]) || { baru: 0, semua: 0, q: {} }; const sisa = Number(c.sisa) || 0; const kg = c.jalur === 'karung' ? Number(c.berat) : c.jalur === 'kemasan' ? Number(c.ukuranKg) : 0;
  return { id: tjId(c), chip: c, jenis: tjJenis(c), nama: String(c.nama || c.kunci), harga: Number(c.harga) || 0, kg, sisa, habis: c.jalur === 'literan' ? sisa < 0.5 : c.jalur === 'karung' ? sisa < 0.5 : sisa < 1,
    isi: c.wadah && c.wadah.wadah ? (c.wadah.diketahui ? c.wadah.bagian : 0.6) : null, perluIsi: !!(c.wadah && c.wadah.diketahui && c.wadah.perluIsi), laku: L };
}
const urutLaku = (a, b) => b.laku.baru - a.laku.baru || b.laku.semua - a.laku.semua || a.harga - b.harga || a.nama.localeCompare(b.nama);
/**
 * Isi toko dari rak yang hidup. rak = susunRak; daftarWadah = aturWadah().daftar (urutan kotak di toko tidak berpindah-pindah).
 * kotak  = wadah literan berharga (tetap tampil walau habis: kotaknya memang ada di toko)
 * buka   = 3 karung terbuka: literan tanpa kotak yang paling laku; liter = sisanya ("Beras lain")
 * karung, bungkus = yang ADA stoknya, paling laku duluan.
 */
export function tjSusun(rak, daftarWadah, laku) {
  const semua = (rak.literan || []).filter((c) => c.harga > 0).map((c) => tjBarang(c, laku)); const urutan = (daftarWadah || []).map(String);
  const kotak = semua.filter((x) => x.chip.wadahLiteran && urutan.indexOf(x.chip.kunci) >= 0).sort((a, b) => urutan.indexOf(a.chip.kunci) - urutan.indexOf(b.chip.kunci)).slice(0, TJ_KOTAK);
  const adaDiKotak = {}; kotak.forEach((x) => { adaDiKotak[x.id] = 1; });
  const lain = semua.filter((x) => !adaDiKotak[x.id] && !x.habis).sort(urutLaku);
  const utuh = (daftar) => (daftar || []).filter((c) => c.harga > 0 && !c.setengahDari).map((c) => tjBarang(c, laku)).filter((x) => !x.habis).sort(urutLaku);
  const bungkusHabis = (rak.kemasan || []).filter((c) => c.harga > 0 && !c.setengahDari).map((c) => tjBarang(c, laku)).filter((x) => x.habis);
  return { kotak, buka: lain.slice(0, TJ_KARUNG_BUKA), liter: lain.slice(TJ_KARUNG_BUKA), karung: utuh(rak.karung), bungkus: utuh(rak.kemasan), bungkusHabis, perluIsi: kotak.filter((x) => x.perluIsi || x.habis).length };
}
/** Halaman daftar: 11 + "lain", halaman berikutnya sisanya. Muat 12 → semua tampil, tanpa "lain". */
export function tjHalaman(daftar, hal) {
  const d = daftar || []; let awal = 0;
  for (let h = 0; h < (Number(hal) || 0) && d.length - awal > TJ_DEPAN + 1; h += 1) awal += TJ_DEPAN;
  const sisa = d.slice(awal); return sisa.length > TJ_DEPAN + 1 ? { isi: sisa.slice(0, TJ_DEPAN), lain: sisa.length - TJ_DEPAN } : { isi: sisa, lain: 0 };
}
/**
 * Owner 25 Des 2026 ("susunan kurang rapi"): barang di SATU halaman berjajar ukuran kecil → besar, lalu murah → mahal, supaya harganya naik urut dan gampang
 * dicari. Yang paling laku tetap menentukan barang mana yang masuk halaman pertama (tjSusun + tjHalaman), bukan lagi urutan jajarannya.
 */
export const tjJajar = (daftar) => (daftar || []).slice().sort((a, b) => a.kg - b.kg || a.harga - b.harga || a.nama.localeCompare(b.nama));
/**
 * Owner 25 Des 2026: Bungkusan = SATU petak per merek (seperti Jual › Kemasan), ketuk → pilih 5 / 10 / 20 kg. Hanya merek yang masih ada stoknya; ukurannya yang
 * habis ikut di `isi` supaya bisa dijawab "yang 25 habis". Urutan = termurah per kilo dulu, sama dengan layar Jual lama. → [{ nama, ada, isi }]
 */
export function tjMerek(T) {
  const g = {}; T.bungkus.forEach((x) => { (g[x.nama] = g[x.nama] || { nama: x.nama, ada: [], isi: [] }).ada.push(x); });
  T.bungkusHabis.forEach((x) => { if (g[x.nama]) g[x.nama].isi.push(x); });
  return Object.keys(g).map((n) => { const m = g[n]; m.ada = tjJajar(m.ada); m.isi = tjJajar(m.ada.concat(m.isi)); m.perKg = Math.min(...m.isi.map((x) => x.harga / (x.kg || 1))); return m; })
    .sort((a, b) => a.perKg - b.perKg || a.nama.localeCompare(b.nama));
}
export const tjJenisBarang = (x) => jbJenisChip(x.chip);
/** Jenis dari nama beras saja (Gudang). "Angsa 25 kg" ikut jenis Angsa; buku karung terbuka di belakang wadah ikut merek karungnya, bongkaran wadah ikut wadahnya. */
export function tjJenisNama(kunci) { const b = petaBukuWadah()[kunci]; const nama = b ? b.merk || b.wadah : kunci; const u = petaUkuran()[nama]; return jbJenisMerk(u ? u.induk : nama) || JB_BELUM; }
export const tjTeksJenis = (j) => (!j ? 'Semua jenis' : j === JB_BELUM ? 'Lain-lain' : j);
/** Saringan jenis beras (owner 25 Des 2026: "samakan dengan sistem yang tidak bergambar"). `pil` kosong = daftarnya pendek atau jenisnya cuma satu. */
export function tjSaring(daftar, jenisDari, pilih) {
  const n = {}; daftar.forEach((x) => { const j = jenisDari(x); n[j] = (n[j] || 0) + 1; }); const ada = Object.keys(n).sort(jbUrutJenis);
  if (ada.length < 2 || daftar.length < TJ_SARING) return { pil: [], aktif: '', daftar };
  const aktif = n[pilih] ? pilih : ''; return { pil: [['', daftar.length]].concat(ada.map((j) => [j, n[j]])), aktif, daftar: aktif ? daftar.filter((x) => jenisDari(x) === aktif) : daftar };
}
/** Banyak petak → susunan kisi (kelas tj-nN). */
export const tjKisi = (n) => (n > 9 ? 12 : n > 6 ? (n > 8 ? 9 : 8) : n > 4 ? 6 : n === 4 ? 4 : n === 3 ? 3 : n || 1);
/** Barang dengan kunci itu di toko sekarang (sesudah stok berubah kunci yang sama dicari lagi; null = sudah tidak ada). */
export function tjCari(T, id) { return [].concat(T.kotak, T.buka, T.liter, T.karung, T.bungkus, T.bungkusHabis).find((x) => x.id === id) || null; }

/** Rp → lembaran [[nominal, warna, banyaknya], …], pecahan besar dulu. Sisa di bawah Rp500 tidak ada uangnya. */
export function tjPecah(n) { let x = Math.max(0, Math.round(Number(n) || 0)); const h = []; TJ_LEMBAR.forEach(([u, w]) => { const k = Math.floor(x / u); if (k) { h.push([u, w, k]); x -= k * u; } }); return h; }
export const tjJumlahLembar = (o) => TJ_LEMBAR.reduce((a, [u]) => a + u * (Number(o && o[u]) || 0), 0);

/** Harga yang diketik → barang + jumlah yang harganya PERSIS segitu (sesudah naik Rp500), paling sering laku duluan, paling banyak 4. */
export function tjTebak(T, harga) {
  const h = Math.round(Number(harga) || 0); if (!(h > 0)) return []; const out = [];
  const coba = (x, daftar) => daftar.forEach((q) => { if (tjBulat(x.harga * q) !== h || x.habis || q > x.sisa + 1e-9) return; out.push({ x, q, bobot: (x.laku.q[q] || 0) + 0.15 * x.laku.semua }); });
  [].concat(T.kotak, T.buka, T.liter).forEach((x) => coba(x, TEBAK_LITER)); T.karung.forEach((x) => coba(x, TEBAK_KARUNG)); T.bungkus.forEach((x) => coba(x, TEBAK_UTUH));
  return out.sort((a, b) => b.bobot - a.bobot || a.q - b.q || a.x.nama.localeCompare(b.x.nama)).slice(0, 4);
}

// ---------- MINTA MURAH: potongan dibagi ke baris sebagai NEGO DALAM JATAH orang yang jaga (nego-logika) — tidak ada jalan ke bawah batas dari layar ini
/** Berapa rupiah satu baris boleh turun: (harga katalog − batas jatahnya) × jumlah. Barang tanpa modal, berbonus, atau gratis = 0. */
export function tjRuangBaris(t, jatah, langkah) {
  if (!t || t.wadahGratis || t.penggantiRetur || t.bonusUnit || t.bonusLiter || t.bonusKarung || t.jenis === 'wadah' || t.jenis === 'repacking') return 0;
  const batas = ngBatas(Number(t.hargaAsli) || 0, ngModalSatuan(t), jatah, langkah); const j = Number(t.jumlah) || 0; if (batas === null || !(j > 0)) return 0;
  return Math.max(0, Math.floor((Number(t.hargaAsli) || 0) * j - batas * j + 1e-6));
}
/** Potongan sebesar `turun` rupiah dibagi: baris yang ruangnya paling besar duluan. → [{ id, pas (harga baris jadi), satuan }] atau null (tidak muat). */
function bagi(keranjang, turun, jatah, langkah) {
  let sisa = turun; const out = []; let bulat = true;
  keranjang.map((b) => ({ b, r: tjRuangBaris(b.trx, jatah, langkah) })).filter((x) => x.r > 0).sort((x, y) => y.r - x.r).forEach(({ b, r }) => { if (sisa <= 0) return;
    const j = Number(b.trx.jumlah); const potong = Math.min(r, sisa); const pas = Math.round(b.trx.hargaAsli * j) - potong; const satuan = Math.round(pas / j);
    if (satuan >= b.trx.hargaAsli) bulat = false;   // terlalu kecil untuk ditulis sebagai harga nego → potongan ini tidak ditawarkan
    sisa -= potong; out.push({ id: b.id, pas, satuan }); });
  return sisa > 0 || !bulat ? null : out;
}
/** keranjang (harga katalog) + akun → { asli, subtotal, ruang, pilihan: [potongan …] paling banyak 4, terendah }. asli = harga yang sudah naik Rp500. */
export function tjMurah(keranjang, akun, A) {
  const a = A || ngAtur(); const jatah = ngJatah(akun, a); const d = keranjang || []; const sub = d.reduce((n, b) => n + Math.round((Number(b.trx.hargaAsli) || 0) * (Number(b.trx.jumlah) || 0)) + (b.trx.upahRepack || 0), 0);
  const asli = tjBulat(sub); const ruang = d.reduce((n, b) => n + tjRuangBaris(b.trx, jatah, a.langkah), 0);
  const pilihan = POTONGAN.filter((n) => asli - n > 0 && bagi(d, sub - (asli - n), jatah, a.langkah)).slice(-4);
  return { asli, subtotal: sub, ruang, pilihan, terendah: pilihan.length ? asli - pilihan[pilihan.length - 1] : asli };
}
/** Harga tiap baris sesudah dikurangi n (hanya n yang memang ditawarkan). */
export function tjBagiPotongan(keranjang, n, akun, A) {
  const a = A || ngAtur(); const M = tjMurah(keranjang, akun, a); if (M.pilihan.indexOf(Number(n)) < 0) return null;
  return bagi(keranjang, M.subtotal - (M.asli - Number(n)), ngJatah(akun, a), a.langkah);
}

// ---------- NAMA PEMBELI
const SAPAAN = ['bu', 'ibu', 'pak', 'bapak', 'mas', 'mbak', 'bang', 'warung', 'toko', 'rm'];
export const TJ_SAPAAN = ['Bu', 'Pak', 'Mas', 'Mbak', 'Warung'];
export const tjInti = (n) => String(n || '').toLowerCase().split(/\s+/).filter((k) => k && SAPAAN.indexOf(k) < 0).join(' ');
/** Dua huruf di wajah orangnya (sapaan dilewati kalau ada nama lain). */
export function tjInisial(nama) { const k = String(nama || '').trim().split(/\s+/).filter(Boolean); const b = k.filter((x) => SAPAAN.indexOf(x.toLowerCase()) < 0); return ((b.length ? b : k).map((x) => x[0]).join('') || '?').slice(0, 2).toUpperCase(); }
/** Orang lama yang namanya mirip dengan yang sedang diketik (paling banyak 2) — supaya utang tidak pecah ke dua nama. */
export function tjMirip(ketik, daftar) {
  const c = tjInti(ketik); if (c.length < 2) return [];
  return (daftar || []).filter((o) => { const n = tjInti(o.tampil || o.nama); return n.split(' ').some((k) => k.indexOf(c) === 0) || n.indexOf(c) >= 0; }).slice(0, 2);
}
export const tjPersis = (ketik, daftar) => { const k = kunciPelanggan(ketik); return k ? (daftar || []).find((o) => o.kunci === k || kunciPelanggan(o.tampil) === k) || null : null; };
/** Satu ketukan papan huruf: huruf pertama tiap kata besar; sapaan mengganti sapaan yang sudah ada. */
export function tjHuruf(nama, v) {
  let n = String(nama || ''); if (v === 'Hapus') return n.slice(0, -1); if (v === ' ') return (n && n.slice(-1) !== ' ' ? n + ' ' : n).slice(0, 24);
  if (TJ_SAPAAN.indexOf(v) >= 0) { const k = n.split(' '); if (TJ_SAPAAN.indexOf(k[0]) >= 0) k.shift(); return (v + ' ' + k.join(' ')).slice(0, 24); }
  return (n + (!n || n.slice(-1) === ' ' ? String(v).toUpperCase() : String(v).toLowerCase())).slice(0, 24);
}
/** Papan angka. `koma` = boleh setengah (jumlah), tanpa koma = rupiah. */
export function tjAngka(ketik, v, koma) {
  let k = String(ketik || ''); if (v === 'Hapus') return k.slice(0, -1);
  if (v === ',') return koma && k && k.indexOf(',') < 0 ? k + ',' : k;
  k = (k + v).replace(/^0+(?=\d)/, '').slice(0, koma ? 5 : 8); return !koma && /^0+$/.test(k) ? '' : k;
}
export const tjNilai = (ketik) => Number(String(ketik || '').replace(',', '.')) || 0;
