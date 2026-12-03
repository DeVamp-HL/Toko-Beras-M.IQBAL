// UMUR STOK — LAPISAN BERTANGGAL tiap buku karung (awalan `ul`, tanpa DOM). Dipakai Stok › Umur & putaran (stok-logika.js) DAN tutup buku
// (tutup-buku-logika.js pembukaBuku). Dipisah dari stok-logika supaya saldo pembuka bisa membawa tanggal masuk asal tanpa memuat seluruh layar Stok;
// ikut otomatis di bundel uji lewat bundel_baru.UMR_MODUL.
//
// Paket E (SBW-2, 3 Des 2026): ritual tutup buku memindah semua catatan ≤ 31 Des ke arsip dan melahirkan sisanya lagi sebagai saldo pembuka bertanggal
// 1 Jan (batch tutupBuku = "fondasi"). Dulu lapisan umur membuang fondasi → SEMUA beras yang menyeberang tahun jadi "tanpa tanggal masuk", umurnya null,
// dan beras paling tua hilang dari "lewat batas simpan" (kartu menulis "tidak ada"). Sekarang tiap baris pertama saldo pembuka per buku membawa
// `tanggalAsal` = lapisan FIFO yang tersisa pada 31 Des (tanggal & kg kedatangan / pembukaan aslinya), dan lapisan sesudah ritual = catatan sesudah
// 31 Des + tanggalAsal itu. Hasilnya sama dengan tanpa ritual (selama sisa tidak naik melebihi sisa 31 Des tanpa catatan masuk).
import { hitungHppMerkDalamBatch } from '../mesin/beku.js';
import { ambilSemuaBatch, ambilProduksiBerlaku, petaBukuWadah } from '../data/toko.js';

const ulSen = (n) => Math.round((Number(n) || 0) * 100);   // kg → seperseratus kg (bilangan bulat: bagian-bagian menutup persis)
const ulSelisihHari = (dariIso, keIso) => Math.round((new Date(keIso + 'T00:00:00') - new Date(dariIso + 'T00:00:00')) / 86400000);

/** Pindah buku MASUK ke satu buku khusus (produksi berlaku jadiKarungUtuh → merkTujuan; kg = ukuran × unit, rumus mesin). Pindahan awal / ganti nama = isinya
 *  sudah ada sebelum buku ini → tanpa tanggal. */
export function ulPindahMasuk(kunci) {
  return ambilProduksiBerlaku().filter((p) => p.jadiKarungUtuh && p.merkTujuan === kunci).map((p) => ({ tanggal: p.tanggal || '', jam: p.jam || '', id: p.id, kg: (Number(p.ukuranKemasan) || 0) * (Number(p.jumlahUnit) || 0),
    asal: p.bukaKarung || p.bukaKemasan ? 'dibuka' : p.sisihWadah || p.bongkarWadah ? 'disisihkan' : p.kembaliTumpukan !== undefined && p.kembaliTumpukan !== null ? 'dikembalikan' : 'dituang',
    tanpaTanggal: !p.tanggal || !!p.pindahAwalWadah || !!p.gantiNamaWadah })).filter((x) => ulSen(x.kg) > 0);
}
/** Kedatangan sungguhan satu merek (bukan stok awal / saldo pembuka) — bagian kedatangan riwayatModal Stok › HPP dengan saringan & rumus kg yang sama
 *  (hitungHppMerkDalamBatch, baris bal dilewati). */
function ulKedatangan(kunci) {
  const out = [];
  ambilSemuaBatch().forEach((k) => { if (!k || k.stokAwal || k.tutupBuku) return;
    hitungHppMerkDalamBatch(k.merkList || [], Number(k.biayaBongkar) || 0).forEach((m) => { if (m.bentuk === 'bal' || m.merk !== kunci || !(m.totalKg > 0)) return;
      out.push({ tanggal: k.tanggal || '', jam: k.jam || '', id: k.id, kg: m.totalKg, asal: 'kedatangan', pemasok: k.pemasok || '—' }); }); });
  return out;
}
/** Saldo pembuka TERAKHIR yang membawa tanggalAsal buku ini ({ tahun, asal, id }) atau null. Hanya saldo pembuka yang terlihat (ambilSemuaBatch =
 *  pembukaBerlaku: ritual yang masih berjalan / dibatalkan tidak dihitung). */
function ulSaldoAsal(kunci) {
  let tb = null;
  ambilSemuaBatch().forEach((b) => { if (!b || !b.tutupBuku) return; const t = Number(b.tahunDari); if (!(t > 0)) return;
    (b.merkList || []).forEach((r) => { if (r && r.merk === kunci && Array.isArray(r.tanggalAsal) && (!tb || t > tb.tahun)) tb = { tahun: t, asal: r.tanggalAsal, id: String(b.id) }; }); });
  return tb;
}
/**
 * Lapisan FIFO satu buku: merek = kedatangan sungguhan; karung belakang / adukan dibuka = tiap karung yang masuk (pindah buku bertanggal).
 * Sesudah tutup buku: catatan ≤ 31 Des tahun saldo pembuka terakhir DIGANTI tanggalAsal saldo pembuka itu (sebelum arsip dipindah pun tidak dihitung dua kali).
 */
export function ulLapisan(kunci, jenis) {
  const L = !jenis ? ulKedatangan(kunci) : ulPindahMasuk(kunci).filter((x) => !x.tanpaTanggal);
  const tb = ulSaldoAsal(kunci); if (!tb) return L;
  const c = tb.tahun + '-12-31';
  return L.filter((x) => String(x.tanggal) > c).concat(tb.asal.filter((a) => a && a.tanggal && ulSen(a.kg) > 0)
    .map((a, i) => Object.assign({ tanggal: String(a.tanggal), jam: String(a.jam || ''), id: tb.id + '-' + i, kg: Number(a.kg), asal: String(a.asal || 'kedatangan'), pemasok: String(a.pemasok || ''), dariSaldo: tb.tahun },
      Number(a.kgMasuk) > 0 ? { kgMasuk: Number(a.kgMasuk) } : {})));
}

/**
 * FIFO murni: sisaKg diisikan ke lapisan dari yang TERBARU mundur (tanggal, jam, id). Hasil MENUTUP persis (seperseratus kg):
 * Σ kg lapisan tersisa + tanpaTanggalKg = sisaKg. umurTertua = umur lapisan tertua yang masih tersisa; umurRata = rata-rata ditimbang kg bagian bertanggal.
 */
export function umFifo(lapisan, sisaKg, hari) {
  const urut = (lapisan || []).filter((x) => x && x.tanggal && ulSen(x.kg) > 0).slice()
    .sort((a, b) => String(b.tanggal).localeCompare(String(a.tanggal)) || String(b.jam || '').localeCompare(String(a.jam || '')) || String(b.id).localeCompare(String(a.id), undefined, { numeric: true }));
  const total = ulSen(sisaKg); let sisa = total; const tersisa = [];
  // kgMasuk lapisan dari saldo pembuka = berat masuk ASLI kedatangan / karungnya (penyanggah SBW-2: dulu sisa 31 Des dibaca sebagai berat masuk → "utuh")
  urut.forEach((x) => { if (sisa <= 0) return; const m = ulSen(x.kg); const mm = Number(x.kgMasuk) > 0 ? Math.max(ulSen(x.kgMasuk), m) : m; const ambil = sisa < m ? sisa : m; sisa -= ambil;
    tersisa.push(Object.assign({}, x, { kgMasuk: mm / 100, kg: ambil / 100, utuh: ambil === mm, umur: ulSelisihHari(x.tanggal, hari) })); });
  const bertanggal = tersisa.reduce((a, x) => a + ulSen(x.kg), 0); const tua = tersisa.length ? tersisa[tersisa.length - 1] : null;
  return { cara: 'fifo', lapisan: tersisa, bertanggalKg: bertanggal / 100, tanpaTanggalKg: total > 0 ? (total - bertanggal) / 100 : 0, umurTertua: tua ? tua.umur : null, tanggalTertua: tua ? tua.tanggal : '',
    umurRata: bertanggal > 0 ? tersisa.reduce((a, x) => a + ulSen(x.kg) * x.umur, 0) / bertanggal : null };
}

/**
 * Untuk saldo pembuka (pembukaBuku): lapisan bertanggal yang TERSISA pada `c` (31 Des) dari sisa buku `sisaKg` — [{ tanggal, jam, kg, asal, pemasok }],
 * terbaru dulu. Wadah campuran (umur rata-rata, bukan lapisan) / sisa ≤ 0 → null (baris tidak membawa tanggalAsal). Bagian sisa yang tidak bertanggal
 * tetap tanpa tanggal sesudah ritual (tidak ditebak).
 */
export function ulAsalPada(kunci, c, sisaKg) {
  if (!(ulSen(sisaKg) > 0)) return null;
  const bw = petaBukuWadah(); const jb = bw[kunci] ? bw[kunci].jenis : '';
  if (jb === 'wadah' || jb === 'karung') return null;
  return umFifo(ulLapisan(kunci, jb).filter((x) => String(x.tanggal) <= c), sisaKg, c).lapisan
    .map((x) => ({ tanggal: x.tanggal, jam: x.jam || '', kg: x.kg, kgMasuk: x.kgMasuk, asal: x.asal || 'kedatangan', pemasok: x.pemasok || '' }));
}
