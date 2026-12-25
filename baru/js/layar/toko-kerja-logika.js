// MEJA UANG & GUDANG BERGAMBAR di tablet (owner 25 Des 2026: "layar bergambar tidak didesain penuh, hanya layar jualan saja") — HITUNGAN murni, tanpa DOM.
// Gambarnya toko-kerja.js. Semua catatan tetap disusun mesin layar lama (wadah, barang masuk, adukan, bon, titipan, retur, tutup hari); di sini cuma
// menyiapkan pilihan yang ditampilkan: karung mana yang bisa diserok, merek yang biasa dibawa pemasok, jadi berapa bungkus, nota hari ini.
import { ambilPenjualan, ambilSemuaBatch, petaBukuWadah } from '../data/toko.js';
import { hariIniIso } from '../inti/format.js';
import { bakuCaraBayar } from '../mesin/pembantu.js';
import { deretanKarung, karungUntukWadah, resepWadah, calonKarung } from './jual-logika.js';
import { ccFondasi, calonPemasok } from './stok-catat-logika.js';
import { calonBahan, calonNamaHasil, kantongUntuk, kantongHasilTerakhir } from './stok-adukan-logika.js';
import { rwKunci, rwTeksBaris, RW_KARCIS } from './riwayat-logika.js';
import { gabungTakaran } from './struk-logika.js';

const b2 = (n) => Math.round((Number(n) || 0) * 100) / 100;
/** Angka kilo untuk layar: "48,5". */
export const tkjKg = (n) => String(Math.round((Number(n) || 0) * 10) / 10).replace('.', ',');
/** Kalimat mesin yang menyuruh "ketuk sekali lagi" (tombol layar lama) → tanpa suruhannya; di sini jawabannya dua tombol. */
export const tkjTanpaKetuk = (t) => String(t || '').replace(/(^|[.,;]|\s—)?\s*ketuk (?:[A-Z]+ )*sekali lagi[^.]*\.?/gi, (m, a) => (a === '.' ? '.' : '')).replace(/\s*—\s*/g, ', ').replace(/ \(stok[^)]*\)/g, '').trim();
/** "Angsa 25 kg karung 25 kg × 1" / "Angsa 25 kg 25 kg × 1 karung" → "Angsa 25 kg × 1": ukuran buku & ukuran karung tidak disebut dua kali. */
export const tkjBarang = (t) => String(t || '').replace(/ karung(?= \d)/, '').replace(/ (\d+) kg \1 kg/, ' $1 kg').replace(/(× [\d.,½]+) karung$/, '$1').replace(/× 0[.,]5$/, '× ½').replace(/× (\d+)[.,]5$/, '× $1½').replace(/ L$/, ' liter');
/** Isi draf yang sayang kalau hilang (ganti orang, barcode ter-scan di tengah kerjaan). */
export const tkjAdaIsi = (k) => !!k && !k.jadi && (['baris', 'bahan', 'hasil'].some((n) => (k[n] || []).length > 0) || Object.keys(k.lembar || {}).some((p) => k.lembar[p] > 0) || Object.keys(k.lb || {}).some((p) => k.lb[p] > 0) || !!k.pas);
const geser = (iso, n) => new Date(Date.parse(iso + 'T00:00:00Z') + n * 86400000).toISOString().slice(0, 10);

/** Halaman daftar bergambar: `muat` petak; lebih dari itu → petak terakhir jadi "lagi". → { isi, lain (banyaknya yang belum tampil) }. */
export function tkjHalaman(daftar, hal, muat) {
  const d = daftar || []; const m = muat || 12; let awal = 0; for (let h = 0; h < (Number(hal) || 0) && d.length - awal > m; h += 1) awal += m - 1;
  const sisa = d.slice(awal); return sisa.length > m ? { isi: sisa.slice(0, m - 1), lain: sisa.length - (m - 1) } : { isi: sisa, lain: 0 };
}

// ---------- ISI WADAH
const kunciK = (merk, dari) => merk + '|' + (dari || '');
/** Karung terbuka yang masih berisi: yang berdiri di belakang wadah ini & campuran bawaannya duluan. → [{ kunci, merk, dari, nama, sisaKg, sendiri }] */
export function tkjKarungTerbuka(W) {
  const resep = {}; resepWadah(W).forEach((x) => { resep[x.merk] = 1; }); const milik = karungUntukWadah(W).merk;
  return deretanKarung().filter((k) => k.diketahui && k.sisaKg > 0.004 && (!k.no || k.dicatat)).map((k) => { const nama = k.merkAsal || k.merk; const sendiri = k.lokasi === W;
    return { kunci: kunciK(k.merk, k.lokasi), merk: k.merk, dari: k.lokasi || '', nama, sisaKg: b2(k.sisaKg), sendiri, dekat: sendiri || (!k.lokasi && !!(resep[k.merk] || resep[nama])) || (sendiri && k.merk === milik) }; })
    .sort((a, b) => (b.sendiri - a.sendiri) || (b.dekat - a.dekat) || b.sisaKg - a.sisaKg);
}
/** Karung gudang untuk wadah W: merek yang karungnya MASIH terbuka & berisi di belakang wadah itu tidak ditawarkan — bukunya satu per merek, jadi serokan "karung baru"
 *  sebenarnya terhitung dari karung lama yang sama (tercatat lebih banyak dari isinya). Dihabiskan dulu, dicatat, baru buka yang baru. */
export const tkjKarungGudangUntuk = (W) => { const buka = {}; tkjKarungTerbuka(W).forEach((x) => { if (x.sendiri) buka[x.nama] = 1; }); return tkjKarungGudang().filter((x) => !buka[x.merk]); };
/** Karung baru yang bisa dibuka dari tumpukan gudang (paling sedikit satu karung utuh di buku). */
export const tkjKarungGudang = () => calonKarung().filter((t) => t.kg + 0.004 >= t.beratKarung).map((t) => ({ kunci: kunciK(t.merk, 'baru'), merk: t.merk, nama: t.merk, berat: t.beratKarung, karung: Math.floor((t.kg + 0.004) / t.beratKarung) }))
  .sort((a, b) => b.karung - a.karung || a.nama.localeCompare(b.nama));
/** Karung ini masih bisa diserok sekali lagi? (yang sudah terbuka: sampai isinya habis; karung baru: sampai satu karung habis) */
export const tkjMasihAda = (sisaKg, takar, takarKg) => takar * takarKg < sisaKg - 0.004;

// ---------- BARANG DATANG
const tanpaUkuran = (m) => String(m || '').replace(/ (25|50) kg$/, '');
/** Merek yang pernah dibawa pemasok ini (terbaru dulu), lalu merek lain yang ada di gudang. Nama buku khusus (isi wadah, karung sisihan) tidak ikut. */
export function tkjMerekPemasok(pemasok) {
  const khusus = petaBukuWadah(); const out = []; const tambah = (m) => { const n = tanpaUkuran(String(m || '').trim()); if (n && !khusus[m] && !khusus[n] && out.indexOf(n) < 0) out.push(n); }; const p = String(pemasok || '').trim().toLowerCase();
  const urut = ambilSemuaBatch().filter((b) => !ccFondasi(b) && String(b.pemasok || '').trim()).sort((a, b) => String(b.tanggal || '').localeCompare(String(a.tanggal || '')));
  const masuk = (b) => (b.merkList || []).forEach((m) => { if (m.bentuk !== 'bal' && Number(m.jumlahKarung) > 0) tambah(m.merk); });
  urut.filter((b) => String(b.pemasok).trim().toLowerCase() === p).forEach(masuk); urut.forEach(masuk); return out;
}
/** Pemasok sungguhan yang terbaru dulu; catatan otomatis pembukaan buku ("LAHIR BUKU", "Pindah …") bukan pemasok. */
export function tkjPemasok() {
  const nyata = {}; ambilSemuaBatch().forEach((b) => { if (!ccFondasi(b) && (b.merkList || []).some((m) => Number(m.jumlahKarung) > 0 && Number(m.totalKg) > 0)) nyata[String(b.pemasok || '').trim()] = 1; });
  return calonPemasok().filter((p) => nyata[p]);
}

// ---------- BONGKAR KARUNG
/** Bahan adukan yang masih cukup berarti dibongkar (≥ 5 kg), sisa terbanyak dulu. */
export const tkjBahan = () => calonBahan().filter((b) => b.sisaKg >= 5);
/** Kunci buku karung → nama yang dibaca orang ("Karung belakang IR64 Elevate · Kembang Mekar" = karung Kembang Mekar yang sudah terbuka). buka = isinya tidak genap satu karung. */
export function tkjNamaBuku(kunci) {
  const b = petaBukuWadah()[kunci]; if (!b) return { nama: String(kunci || ''), buka: false };
  return { nama: b.jenis === 'belakang' && b.merk ? b.merk : b.jenis === 'adukan' ? b.wadah + ', bungkus dibuka' : 'Bongkaran wadah ' + b.wadah, buka: true };
}
export const tkjSebutBuku = (kunci) => { const n = tkjNamaBuku(kunci); return n.nama + (n.buka ? ' (terbuka)' : ''); };
export const tkjNamaHasil = () => calonNamaHasil();
/** Jadi berapa bungkus: pilihan yang muat dari beras yang belum dibungkus; yang paling banyak = semuanya. */
export function tkjJadi(kgSisa, ukuran) {
  const m = Math.floor((Number(kgSisa) || 0) / ukuran + 1e-6); if (m < 1) return []; return [1, 2, 4, 5, 10, m].filter((n, i, a) => n <= m && a.indexOf(n) === i).sort((a, b) => a - b).slice(-4);
}
/** Kantong untuk hasil itu: yang terakhir dipakai toko untuk nama & ukuran yang sama duluan, lalu yang bernama sama, lalu yang sisanya terbanyak. */
export function tkjKantong(nama, ukuran) {
  const akhir = kantongHasilTerakhir(nama, ukuran); const n = String(nama || '').toLowerCase(); const nilai = (k) => (akhir.ada && akhir.jenis === k.jenis ? 4 : 0) + (String(k.label).toLowerCase().indexOf(n) >= 0 ? 2 : 0) + (k.sisaPcs > 0 ? 1 : 0);
  return kantongUntuk(ukuran).map((k) => Object.assign({}, k, { nama: String(k.label).replace(/^[\d,]+ kg — /, ''), biasa: akhir.ada && akhir.jenis === k.jenis })).sort((a, b) => nilai(b) - nilai(a) || b.sisaPcs - a.sisaPcs);
}

// ---------- NOTA
/** Nota yang masih berlaku pada tanggal itu, terbaru dulu. Sengaja hanya menyisir hari itu (tablet), bukan seluruh riwayat. */
export function tkjNotaHari(iso) {
  const per = {}; const urut = []; ambilPenjualan().forEach((p) => { if (String(p.tanggal || '') !== iso) return; const k = rwKunci(p); if (!per[k]) { per[k] = []; urut.push(k); } per[k].push(p); });
  return urut.map((k) => { const rows = per[k]; const p0 = rows[0]; const baris = gabungTakaran(rows).map((p) => ({ id: String(p.id), jenis: p.jenis, teks: p.jenis === RW_KARCIS ? 'Nota dari HP kasir' : tkjBarang(rwTeksBaris(p)), n: Math.round(p.hargaTotal || 0) }));
    return { kunci: k, trxId: p0.trxId || null, grupNota: p0.grupNota || null, id: String(p0.id), tanggal: iso, jam: String(p0.jam || '').slice(0, 5), nama: String(p0.namaPelanggan || '').trim(), cara: bakuCaraBayar(p0.caraBayar), total: rows.reduce((a, p) => a + Math.round(p.hargaTotal || 0), 0), baris }; })
    .sort((a, b) => b.jam.localeCompare(a.jam) || (Number(b.id) || 0) - (Number(a.id) || 0));
}
export const tkjMundur = (kini, n) => geser(hariIniIso(kini), -n);
export const tkjKemarin = (kini) => geser(hariIniIso(kini), -1);

// ---------- UANG LACI
/** Uang laci buat apa: [kunci, tulisan, gambar, jenis titipan, keterangan bawaan, perlu nama?]. Jenis = mesin titipan (titipan-logika TP_JENIS). */
export const TKJ_BUAT = [['bensin', 'Bensin', 'bensin', 'toko', 'Bensin'], ['makan', 'Makan & rokok', 'makan', 'karyawan', 'Makan & rokok', 'orang'], ['plastik', 'Plastik & tali', 'plastikTali', 'toko', 'Plastik & tali'], ['kuli', 'Kuli angkut', 'kuli', 'toko', 'Kuli angkut'],
  ['kasbon', 'Kasbon', 'kasbon', 'kasbon', '', 'orang'], ['bon', 'Bayar pemasok', 'truk', 'bayarBon', '', 'pemasok'], ['lain', 'Lainnya', 'lain', 'toko', '', 'tulis']];
/** Pesan cepat untuk owner: [tulisan, gambar, warna]. */
export const TKJ_KABAR = [['Beras mau habis', 'berasHabis'], ['Struk tidak keluar', 'strukMati'], ['Uang receh habis', 'receh'], ['Ada yang cari owner', 'cari'], ['Barang datang', 'truk'], ['Plastik mau habis', 'plastikTali'], ['Tolong telepon saya', 'telepon']];
/** Alasan barang dibalikin: [alasan mesin retur, tulisan, gambar]. */
export const TKJ_ALASAN = [['salah beli', 'Salah beli', 'salahBeli'], ['kelebihan', 'Kebanyakan', 'kebanyakan'], ['kualitas kurang', 'Berasnya kurang bagus', 'jelek'], ['kemasan rusak', 'Bungkusnya rusak', 'dibuka']];
