// ARSIP PRODUK (putaran 27 Bagian 3, owner 27 Sep: merek yang habis dan tidak akan datang lagi perlu bisa disingkirkan dari layar).
// Penanda arsip = SATU dokumen setelan aturanToko/produkArsip { daftar: [{ kunci, jenis, nama, ukuran?, tanggal, jam }] } (keputusan owner 27 Sep).
// Kunci = skema peta tempat simpan sistem lama: 'K:<nama>' = nama karung/beras, 'M:<nama>|<ukuran>' = kemasan jadi.
//  · Hanya barang bersisa NOL yang bisa diarsipkan (stok bukan nol → sisanya disebut, arahnya cocokkan).
//  · Arsip MENYEMBUNYIKAN dari Jual (termasuk baris saring jenis), katalog harga, label, dan katalog HP kasir. Riwayat, laporan, dan buku stok TIDAK berubah
//    (tidak ada catatan bertanggal yang ditulis/dihapus). Layar "Produk arsip" di Harga & Pemasok memulihkan.
//  · Nama arsip yang datang lagi lewat barang masuk → layar bertanya dulu: pulihkan (sama barangnya) atau buat varian; adukan dengan hasil kemasan arsip
//    memulihkannya sendiri (disebut di kabar).
//  · HAPUS hanya untuk nama yang TIDAK PERNAH punya transaksi apa pun (mis. varian yang dibuat dari Harga tapi barangnya tidak jadi datang): yang dihapus
//    cuma setelan (katalog harga nama itu, jenis beras, draf/label/sengaja, arsip). Pernah bertransaksi → tidak ada tombol hapus, yang ada Arsipkan.
//  · Katalog HP kasir: nama arsip disaring dari HASIL susunIsiKatalogKasir (fungsi salinan tidak diubah) — lihat data/katalog-kasir.js.
//  · 3b (owner 8 Des 2026): nama yang SUDAH diarsipkan bisa DIHAPUS PERMANEN dari daftar Arsip — entrinya tetap di dokumen yang sama, bertanda hapus
//    (bagian paling bawah berkas ini). Dijaga alat-uji/uji_arsip_hapus.py.
// Tanpa DOM; nama berawalan ar (bundel uji satu lingkup). Dijaga alat-uji/uji_arsip_produk.py.
import { hitungStokKemasan } from '../mesin/beku.js';
import { kunciKemasan, pesananBelumTuntas } from '../mesin/pembantu.js';
import { ambilSemuaBatch, ambilPenjualanSemua, ambilPenjualan, ambilProduksi, ambilProduksiBerlaku, ambilPenyesuaianStok, ambilPenyesuaianKemasan, ambilRetur, ambilKarantina, ambilWadahLiteran,
  ambilHargaKarung, ambilHargaKemasan, ambilHargaLiteran, ambilPetaJenisBeras, cacheMentah, ingatStokKarung, ingatStokKemasan, petaBukuWadah, petaUkuran,
  ambilPesanan, ambilOrderRutin, ambilPesananPemasok, wzDiKeranjangAktif, wzDiKeranjangParkir, kunciBukuAdukan } from '../data/toko.js';
import { RP } from '../inti/format.js';
import { ntTampil } from './nama-tampil-logika.js';

export const AR_ID = 'produkArsip';
const arKG = (n) => String(Math.round(n * 100) / 100).replace('.', ',') + ' kg';
export const arKunciBeras = (nama) => 'K:' + String(nama || '');
export const arKunciKemasan = (nama, ukuran) => 'M:' + kunciKemasan(nama, ukuran);
const arDok = () => cacheMentah('aturan').find((d) => String(d.id) === AR_ID) || null;
/** Daftar nama yang diarsipkan (terbaru di belakang). */
export function arDaftar() { const d = arDok(); return Array.isArray(d && d.daftar) ? d.daftar.filter((x) => x && x.kunci) : []; }
/** Peta kunci → true, untuk saringan cepat. */
export function arPeta() { const o = {}; arDaftar().forEach((x) => { o[String(x.kunci)] = true; }); return o; }
export const arBeras = (nama, peta) => !!(peta || arPeta())[arKunciBeras(nama)];
export const arKemasan = (nama, ukuran, peta) => !!(peta || arPeta())[arKunciKemasan(nama, ukuran)];
/** Pecah kunci arsip → { jenis, nama, ukuran }. */
export function arUrai(kunci) {
  const k = String(kunci || ''); if (k.indexOf('K:') === 0) return { jenis: 'beras', nama: k.slice(2), ukuran: null };
  if (k.indexOf('M:') === 0) { const isi = k.slice(2); const i = isi.lastIndexOf('|'); return { jenis: 'kemasan', nama: isi.slice(0, i), ukuran: Number(isi.slice(i + 1)) }; }
  return { jenis: '', nama: k, ukuran: null };
}

/** Pernah punya TRANSAKSI apa pun (catatan bertanggal yang menyebut nama itu)? Setelan (katalog, jenis, tempat) bukan transaksi. */
export function arPernahTransaksi(kunci) {
  const u = arUrai(kunci); const n = u.nama;
  if (u.jenis === 'beras') {
    const diBatch = ambilSemuaBatch().some((b) => (b.merkList || []).some((m) => m.merk === n));
    const diJual = ambilPenjualanSemua().some((p) => p.merkSumber === n);
    const diProduksi = ambilProduksi().some((p) => p.merkSumber === n || p.merkTujuan === n || (p.sumberList || []).some((s) => s.merk === n));
    const diCocok = ambilPenyesuaianStok().some((o) => o.merk === n);
    const diRetur = ambilRetur().some((r) => r.merkSumber === n) || ambilKarantina().some((r) => r.merkSumber === n);
    const diWadah = ambilWadahLiteran().some((w) => w.merk === n || (w.sumber || []).some((x) => x.merk === n));
    return diBatch || diJual || diProduksi || diCocok || diRetur || diWadah;
  }
  if (u.jenis === 'kemasan') {
    const k = kunciKemasan(n, u.ukuran); const sama = (nama, ukuran) => kunciKemasan(nama, ukuran) === k;
    return ambilProduksi().some((p) => sama(p.namaProduk, p.ukuranKemasan) || (p.sumberKemasanList || []).some((s) => sama(s.namaProduk, s.ukuranKemasan)))
      || ambilPenjualanSemua().some((p) => p.jenis === 'kemasan' && sama(p.namaProduk, p.ukuranKemasan)) || ambilPenyesuaianKemasan().some((o) => sama(o.namaProduk, o.ukuranKemasan))
      || ambilRetur().some((r) => r.jenisAsal === 'kemasan' && sama(r.namaProduk, r.ukuranKemasan)) || ambilKarantina().some((r) => sama(r.namaProduk, r.ukuranKemasan));
  }
  return true;
}
/** Keadaan satu barang untuk tiga pilihan (Isi · Arsipkan · Hapus): sisa, nol, pernah transaksi, sudah arsip. */
export function arKeadaan(kunci) {
  const u = arUrai(kunci); let sisa = 0; let satuan = 'kg';
  if (u.jenis === 'beras') { const s = ingatStokKarung()[u.nama]; sisa = s ? Math.round((s.sisaKg || 0) * 100) / 100 : 0; }
  else if (u.jenis === 'kemasan') { const s = ingatStokKemasan()[kunciKemasan(u.nama, u.ukuran)]; sisa = s ? s.sisaUnit || 0 : 0; satuan = 'unit'; }
  const nol = Math.abs(sisa) < 0.005; const pernah = arPernahTransaksi(kunci); const arsip = !!arPeta()[String(kunci)]; const dihapus = !!arPetaHapus()[String(kunci)];   // 3b: arsip = ada di daftar (termasuk yang dihapus permanen)
  return { kunci: String(kunci), jenis: u.jenis, nama: u.nama, ukuran: u.ukuran, judul: u.jenis === 'kemasan' ? u.nama + ' ' + String(u.ukuran).replace('.', ',') + ' kg' : u.nama, sisa, satuan, nol, pernah, arsip, dihapus,
    bisaArsip: nol && !arsip, bisaHapus: !pernah, sisaTeks: satuan === 'kg' ? arKG(sisa) : sisa + ' unit' };
}
const arTulisDaftar = (daftar, w) => ({ koleksi: 'aturanToko', data: { id: AR_ID, tanggal: w.tanggal, jam: w.jam, daftar } });

/** ARSIPKAN: hanya kalau sisanya nol. Tidak ada catatan bertanggal yang ditulis — buku stok, riwayat, laporan tetap. */
export function arSusunArsip(kunci, w) {
  const K = arKeadaan(kunci); if (!K.jenis) return { tolak: 'Barangnya tidak dikenal' };
  if (K.arsip) return { tolak: K.judul + ' sudah diarsipkan' };
  if (!K.nol) return { tolak: K.judul + ' masih bersisa ' + K.sisaTeks + ' menurut buku — tidak bisa diarsipkan. Kalau di toko memang sudah habis, cocokkan dulu (Stok › Cocokkan), baru arsipkan.', cocok: K.jenis === 'beras' ? 'tumpukan|' + K.nama : 'kemasan|' + kunciKemasan(K.nama, K.ukuran) };
  const daftar = arDaftar().concat([Object.assign({ kunci: K.kunci, jenis: K.jenis, nama: K.nama, tanggal: w.tanggal, jam: w.jam }, K.ukuran !== null ? { ukuran: K.ukuran } : {})]);
  return { dokumen: [arTulisDaftar(daftar, w)], patch: { kabar: K.judul + ' diarsipkan — hilang dari Jual, katalog harga, label, dan katalog HP kasir. Riwayat, laporan, dan buku stok tetap. Pulihkan dari Harga & Pemasok › Produk arsip.', kabarAwas: false } };
}
/** PULIHKAN dari arsip (layar Produk arsip, atau barang masuk / adukan atas nama itu). */
export function arSusunPulih(kunci, w) {
  const ada = arDaftar().some((x) => String(x.kunci) === String(kunci)); if (!ada) return { tolak: 'Barang itu tidak ada di arsip' };
  const u = arUrai(kunci);
  return { dokumen: [arTulisDaftar(arDaftar().filter((x) => String(x.kunci) !== String(kunci)), w)], patch: { kabar: (u.jenis === 'kemasan' ? u.nama + ' ' + u.ukuran + ' kg' : u.nama) + ' dipulihkan dari arsip — tampil lagi di Jual, katalog harga, dan katalog HP kasir.', kabarAwas: false } };
}
/** Dokumen arsip SESUDAH beberapa kunci dipulihkan (dipakai barang masuk & adukan di kiriman yang sama). null = tidak ada yang berubah. */
export function arDokPulihBanyak(kunci, w) {
  const set = {}; (kunci || []).forEach((k) => { set[String(k)] = true; }); const lama = arDaftar(); const baru = lama.filter((x) => !set[String(x.kunci)]);
  return baru.length === lama.length ? null : arTulisDaftar(baru, w);
}
/**
 * HAPUS nama yang tidak pernah bertransaksi: dokumen katalog harga nama itu (per kg, per liter, kemasan/karung utuh ukuran itu — kecuali yang masih dipakai
 * barang lain senama), kunci jenis beras, draf/label/"sengaja" nama itu, dan arsipnya. Dua ketukan. Pernah bertransaksi → DITOLAK (arsipkan saja).
 */
export function arSusunHapus(kunci, w, yakin) {
  const K = arKeadaan(kunci); if (!K.jenis) return { tolak: 'Barangnya tidak dikenal' };
  if (K.pernah) return { tolak: K.judul + ' pernah punya transaksi — tidak bisa dihapus supaya riwayat & laporannya tetap utuh. Arsipkan saja kalau sudah tidak dijual.' };
  const hapus = arHapusKatalog([K]);
  if (!yakin) return { tolak: 'Ketuk sekali lagi untuk MENGHAPUS ' + K.judul + ' — belum pernah ada transaksinya; yang dibuang cuma ' + (hapus.length ? hapus.length + ' harga di katalog' : 'namanya') + ' dan setelannya.', perluYakin: true };
  const dokumen = arDokSetelanHapus([K], w);
  return { dokumen, hapus, patch: { kabar: K.judul + ' dihapus (' + (hapus.length ? hapus.length + ' harga katalog' : 'tanpa harga katalog') + ' + setelannya) — tidak pernah ada transaksinya, jadi riwayat & laporan tidak berubah.', kabarAwas: false } };
}
// Satu dokumen katalog kemasan (merek n, ukuran u) punya DUA pemilik: kemasan jadi senama ukuran itu, dan karung utuh 50/25 kg beras senama (chip karung
// rak Jual lewat hargaKarungUtuh — juga buku per ukuran 'n 25 kg' yang harganya dari induk n). Masih ada pemilik yang HIDUP sesudah KK dihapus?
//  · kemasan: bukunya ada, belum dihapus permanen, tidak ikut KK;
//  · beras: punya buku karung / buku per ukuran / harga per kg, belum dihapus permanen, tidak ikut KK (yang diarsipkan masih pemilik — bisa dipulihkan).
// Dipakai katalog & draf/label/"sengaja" K<u>: hapus kemasan 50 kg tidak membuang harga karung 50 kg beras senama yang masih dijual (temuan 3b), dan hapus
// beras sesudah kemasan senamanya dihapus permanen tidak meninggalkan dokumen yatim.
function arPemilikKemasanHidup(n, u, KK, kem) {
  const ph = arPetaHapus(); const kk = kunciKemasan(n, u);
  if (kem[kk] && !ph['M:' + kk] && !KK.some((K) => K.jenis === 'kemasan' && kunciKemasan(K.nama, K.ukuran) === kk)) return true;
  if (ph[arKunciBeras(n)] || KK.some((K) => K.jenis === 'beras' && K.nama === n)) return false;
  const st = ingatStokKarung(); const uk = petaUkuran();
  return !!st[n] || Object.keys(uk).some((m) => uk[m].induk === n && !!st[m]) || ambilHargaKarung().some((x) => x.merk === n);
}
// Bahan HAPUS untuk satu atau banyak nama (B3 owner 8 Des 2026: hapus sekaligus memakai jalan yang sama dengan hapus satu nama).
// Katalog harga: per kg & per liter nama beras, kemasan/karung utuh ukuran itu — kecuali yang masih punya pemilik hidup (arPemilikKemasanHidup).
function arHapusKatalog(KK) {
  const hapus = []; const kem = hitungStokKemasan(); const sudah = {};
  const tambah = (koleksi, id) => { const k = koleksi + '/' + id; if (sudah[k]) return; sudah[k] = true; hapus.push({ koleksi, id }); };
  KK.forEach((K) => { const n = K.nama;
    if (K.jenis === 'beras') {
      ambilHargaKarung().filter((x) => x.merk === n).forEach((x) => tambah('katalogHargaKarung', x.id));
      ambilHargaLiteran().filter((x) => x.merk === n).forEach((x) => tambah('katalogHargaLiteran', x.id));
      // harga karung utuh 50/25 tinggal di katalog kemasan yang sama — dibuang hanya kalau kemasan jadi senama ukuran itu tidak hidup lagi
      ambilHargaKemasan().filter((x) => x.merk === n && !arPemilikKemasanHidup(n, x.ukuran, KK, kem)).forEach((x) => tambah('katalogHargaKemasan', x.id));
    } else ambilHargaKemasan().filter((x) => x.merk === n && Number(x.ukuran) === Number(K.ukuran) && !arPemilikKemasanHidup(n, K.ukuran, KK, kem)).forEach((x) => tambah('katalogHargaKemasan', x.id)); });
  return hapus;
}
// Setelan yang menyebut nama-nama itu: draf/label/"sengaja" harga, jenis beras (selama tidak ada kemasan senama), dan arsipnya — satu dokumen per setelan.
function arDokSetelanHapus(KK, w) {
  const dokumen = arDokSetelanHarga(KK, w); const kem = hitungStokKemasan();
  const peta = ambilPetaJenisBeras(); let jbBerubah = false;
  KK.forEach((K) => { const n = K.nama; if (K.jenis !== 'beras') return; const masihKemasan = Object.keys(kem).some((k) => kem[k].namaProduk === n);
    if (Object.prototype.hasOwnProperty.call(peta, n) && !masihKemasan) { delete peta[n]; jbBerubah = true; } });
  if (jbBerubah) dokumen.push({ koleksi: 'pengaturan', data: { id: 'jenisBeras', peta, diubahPada: w.kini } });
  const da = arDokPulihBanyak(KK.map((K) => K.kunci), w); if (da) dokumen.push(da);
  return dokumen;
}
// Setelan HARGA yang menyebut nama-nama itu (draf, label rak, "sengaja dibiarkan") — dipakai Hapus nama tanpa transaksi DAN Hapus permanen (3b). Jenis beras
// & kelas mutu bukan setelan harga: hapus permanen tidak membuangnya (laporan lama per jenis / kelas tetap sama).
function arDokSetelanHarga(KK, w) {
  const dokumen = []; const kem = hitungStokKemasan();
  const kenaSatu = (K, k) => { const n = K.nama; const awal = K.jenis === 'beras' ? n + '|' : n + '|K' + K.ukuran;   // K<u> milik dua pemilik — arPemilikKemasanHidup
    return K.jenis === 'beras' ? String(k).indexOf(awal) === 0 && (/\|(S|L)$/.test(k) || !arPemilikKemasanHidup(n, Number(String(k).slice(awal.length + 1)), KK, kem))
      : String(k) === awal && !arPemilikKemasanHidup(n, K.ukuran, KK, kem); };
  const kenaKunci = (k) => KK.some((K) => kenaSatu(K, k));
  const atur = (id) => cacheMentah('aturan').find((d) => String(d.id) === id) || null;
  const dd = atur('hargaDraf'); if (dd && dd.draf && Object.keys(dd.draf).some(kenaKunci)) { const d = Object.assign({}, dd.draf); Object.keys(d).forEach((k) => { if (kenaKunci(k)) delete d[k]; }); dokumen.push({ koleksi: 'aturanToko', data: { id: 'hargaDraf', tanggal: w.tanggal, jam: w.jam, draf: d } }); }
  const dl = atur('hargaLabel'); if (dl && Array.isArray(dl.daftar) && dl.daftar.some((x) => kenaKunci(x.k))) dokumen.push({ koleksi: 'aturanToko', data: { id: 'hargaLabel', tanggal: w.tanggal, jam: w.jam, daftar: dl.daftar.filter((x) => !kenaKunci(x.k)) } });
  const ds = atur('hargaSengaja'); if (ds && ds.peta && Object.keys(ds.peta).some(kenaKunci)) { const p = Object.assign({}, ds.peta); Object.keys(p).forEach((k) => { if (kenaKunci(k)) delete p[k]; }); dokumen.push({ koleksi: 'aturanToko', data: { id: 'hargaSengaja', tanggal: w.tanggal, jam: w.jam, peta: p } }); }
  return dokumen;
}

// ====================== B3 (owner 8 Des 2026): ARSIP SEKALIGUS ======================
// Satu daftar SEMUA merek, varian, dan kemasan jadi yang belum diarsipkan — ditandai habis (stok 0) / tidak laku N hari / belum pernah dipakai —
// centang banyak → ARSIPKAN sekaligus (penanda yang sama: aturanToko/produkArsip, satu tulisan). Nama yang BELUM PERNAH dipakai nota, kedatangan, adukan,
// cocokkan, retur, atau wadah boleh DIHAPUS beneran sekaligus (jalan yang sama dengan Hapus satu nama). Nama bersejarah tidak pernah bisa dihapus.
export const AR_LAKU_PILIHAN = [30, 60, 90];
export const AR_LAKU_BAWAAN = 30;
export const arLakuHari = (n) => (AR_LAKU_PILIHAN.indexOf(Number(n)) >= 0 ? Number(n) : AR_LAKU_BAWAAN);
const arHariKe = (iso) => Math.round(Date.UTC(+String(iso).slice(0, 4), +String(iso).slice(5, 7) - 1, +String(iso).slice(8, 10)) / 86400000);
const arIsoLokal = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
/** Tanggal terakhir barang itu KELUAR per kunci arsip — dijual (nota yang masih berlaku), diaduk (adukan yang masih berlaku: bahan karung / kemasan yang
 *  dibongkar), atau dituang / dibuka di belakang wadah literan. Beras yang cuma mengalir lewat wadah atau adukan tidak disebut "tidak laku". */
export function arKeluarTerakhir() {
  const o = {}; const catat = (k, t) => { if (t && (!o[k] || t > o[k])) o[k] = t; };
  ambilPenjualan().forEach((p) => { const t = String(p.tanggal || '');
    if (p.jenis === 'kemasan') { if (p.namaProduk) catat(arKunciKemasan(p.namaProduk, p.ukuranKemasan), t); } else if (p.merkSumber) catat(arKunciBeras(p.merkSumber), t); });
  ambilProduksiBerlaku().forEach((p) => { const t = String(p.tanggal || '');
    [p.merkSumber].concat((p.sumberList || []).map((s) => s && s.merk)).forEach((m) => { if (m) catat(arKunciBeras(m), t); });
    (p.sumberKemasanList || []).forEach((s) => { if (s && s.namaProduk) catat(arKunciKemasan(s.namaProduk, s.ukuranKemasan), t); }); });
  ambilWadahLiteran().forEach((w) => { if (w.tipe === 'atur' || w.tipe === 'cek') return; const t = String(w.tanggal || '');
    [w.merk].concat((w.sumber || []).map((s) => s && s.merk)).forEach((m) => { if (m) catat(arKunciBeras(m), t); }); });
  return o;
}
/** Semua nama yang belum diarsipkan: beras (buku karung, katalog per kg / per liter) dan kemasan jadi (buku kemasan, atau cuma di katalog kemasan
 *  dengan nama yang bukan nama beras). Tiap baris: keadaan arsip (sisa, nol, pernah) + hari sejak terakhir laku + induk (nama sebelum " · ").
 *  Buku KHUSUS (isi wadah, karung sisihan, karung belakang wadah, kemasan adukan dibuka — petaBukuWadah) dan buku per UKURAN ('Merek 25 kg' — petaUkuran)
 *  bukan nama barang: tidak ikut, sama dengan Jenis beras, Barang masuk, saran varian, dan rak Jual. Arsip merek induknya tetap lewat nama induk. */
export function arSemua(kini, hari) {
  const N = arLakuHari(hari); const peta = arPeta(); const kunci = {}; const hariIni = arHariKe(arIsoLokal(kini || new Date()));
  const bw = petaBukuWadah(); const uk = petaUkuran();
  const beras = {}; Object.keys(ingatStokKarung()).concat(ambilHargaKarung().map((x) => x.merk), ambilHargaLiteran().map((x) => x.merk)).forEach((m) => { if (m && String(m).trim()) { beras[m] = true; if (!bw[m] && !uk[m]) kunci[arKunciBeras(m)] = true; } });
  Object.keys(ingatStokKemasan()).forEach((k) => { kunci['M:' + k] = true; });
  ambilHargaKemasan().forEach((x) => { if (x.merk && !beras[x.merk] && isFinite(Number(x.ukuran)) && Number(x.ukuran) > 0) kunci[arKunciKemasan(x.merk, x.ukuran)] = true; });
  const laku = arKeluarTerakhir();
  return Object.keys(kunci).filter((k) => !peta[k]).map((k) => { const K = arKeadaan(k); const t = laku[k] || ''; const sejak = t ? hariIni - arHariKe(t) : null;
    const induk = K.jenis === 'beras' ? String(K.nama).split(' · ')[0] : K.nama;
    return Object.assign({}, K, { induk, lakuTerakhir: t, sejakLaku: sejak, tidakLaku: sejak === null || sejak >= N, belumDipakai: !K.pernah,
      tanda: [K.nol ? 'habis' : 'sisa ' + K.sisaTeks, sejak === null ? 'belum pernah laku / terpakai' : sejak >= N ? 'tidak laku ' + sejak + ' hari' : 'terakhir laku / terpakai ' + (sejak === 0 ? 'hari ini' : sejak + ' hari lalu'), K.pernah ? '' : 'belum pernah dipakai'].filter(Boolean).join(' · ') }); })
    .filter((x) => x.jenis).sort((a, b) => (a.jenis === b.jenis ? 0 : a.jenis === 'beras' ? -1 : 1) || a.induk.localeCompare(b.induk) || a.judul.localeCompare(b.judul));
}
/** Saringan layar: semua · habis (stok 0) · tidak laku N hari · belum pernah dipakai. */
export const AR_SARING = [['semua', 'Semua'], ['habis', 'Habis'], ['laku', 'Tidak laku'], ['belum', 'Belum pernah dipakai']];
export function arSaring(daftar, saring) {
  const s = String(saring || 'semua');
  return (daftar || []).filter((x) => (s === 'habis' ? x.nol : s === 'laku' ? x.tidakLaku : s === 'belum' ? x.belumDipakai : true));
}
const arUnik = (daftar) => (daftar || []).map(String).filter((k, i, a) => k && a.indexOf(k) === i);
/** ARSIPKAN SEKALIGUS: nama-nama yang dicentang & bersisa nol masuk penanda arsip dalam SATU tulisan. Yang tidak bisa (masih bersisa / sudah arsip /
 *  tidak dikenal) tidak ikut dan disebut di kabar. Tidak ada catatan bertanggal yang ditulis — buku stok, riwayat, laporan tetap. */
export function arSusunArsipBanyak(daftarKunci, w) {
  const KK = arUnik(daftarKunci).map(arKeadaan); if (!KK.length) return { tolak: 'Centang dulu nama yang mau diarsipkan' };
  const bisa = KK.filter((K) => K.jenis && !K.arsip && K.nol); const lewat = KK.filter((K) => bisa.indexOf(K) < 0);
  const sebab = (K) => (!K.jenis ? K.kunci + ' (tidak dikenal)' : K.arsip ? K.judul + ' (sudah diarsipkan)' : K.judul + ' (masih bersisa ' + K.sisaTeks + ' — cocokkan dulu)');
  if (!bisa.length) return { tolak: 'Tidak ada yang bisa diarsipkan: ' + lewat.map(sebab).join(', ') + '. Arsip hanya untuk barang yang sudah habis menurut buku.' };
  const daftar = arDaftar().concat(bisa.map((K) => Object.assign({ kunci: K.kunci, jenis: K.jenis, nama: K.nama, tanggal: w.tanggal, jam: w.jam }, K.ukuran !== null ? { ukuran: K.ukuran } : {})));
  return { dokumen: [arTulisDaftar(daftar, w)], diarsip: bisa.map((K) => K.kunci), dilewati: lewat.map((K) => K.kunci),
    patch: { kabar: bisa.length + ' nama diarsipkan sekaligus (' + bisa.map((K) => K.judul).join(', ') + ') — hilang dari Jual, katalog harga, label, dan katalog HP kasir. Riwayat, laporan, dan buku stok tetap.'
      + (lewat.length ? ' Tidak ikut: ' + lewat.map(sebab).join(', ') + '.' : ''), kabarAwas: lewat.length > 0 } };
}
/** HAPUS SEKALIGUS: hanya nama yang BELUM PERNAH punya transaksi. Satu saja yang pernah bertransaksi → seluruhnya ditolak (hapus tidak bisa dibalik,
 *  jadi tidak ada yang dihapus diam-diam setengah). Dua ketukan. */
export function arSusunHapusBanyak(daftarKunci, w, yakin) {
  const KK = arUnik(daftarKunci).map(arKeadaan); if (!KK.length) return { tolak: 'Centang dulu nama yang mau dihapus' };
  const asing = KK.filter((K) => !K.jenis); if (asing.length) return { tolak: 'Barangnya tidak dikenal: ' + asing.map((K) => K.kunci).join(', ') };
  const pernah = KK.filter((K) => K.pernah);
  if (pernah.length) return { tolak: pernah.map((K) => K.judul).join(', ') + ' pernah punya transaksi — tidak bisa dihapus supaya riwayat & laporannya tetap utuh. Lepas centangnya, atau arsipkan saja.' };
  const hapus = arHapusKatalog(KK);
  if (!yakin) return { tolak: 'Ketuk sekali lagi untuk menghapus SEKALIGUS ' + KK.length + ' nama ('+ KK.map((K) => K.judul).join(', ') + ') — belum pernah ada transaksinya; yang dibuang cuma ' + (hapus.length ? hapus.length + ' harga di katalog' : 'namanya') + ' dan setelannya.', perluYakin: true };
  return { dokumen: arDokSetelanHapus(KK, w), hapus, patch: { kabar: KK.length + ' nama dihapus (' + (hapus.length ? hapus.length + ' harga katalog' : 'tanpa harga katalog') + ' + setelannya) — tidak pernah ada transaksinya, jadi riwayat & laporan tidak berubah.', kabarAwas: false } };
}

/**
 * SARINGAN katalog HP kasir: buang baris nama arsip dari HASIL susunIsiKatalogKasir (fungsi salinan index.html tidak diubah). Nama arsip selalu bersisa nol,
 * jadi hasilnya = katalog seandainya nama itu tidak pernah ada. Menyaring DATA sebelum penyusun tidak aman: satu produksiKemasan membawa beberapa nama
 * (sumberList), membuang dokumennya ikut mengubah stok nama lain (docs/peta-stok-merek.md §9).
 */
export function arSaringKatalogKasir(isi, peta) {
  if (!isi) return isi; const p = peta || arPeta(); if (!Object.keys(p).length) return isi;
  return Object.assign({}, isi, { kemasan: (isi.kemasan || []).filter((k) => !p['M:' + k.kunci]), merkKarung: (isi.merkKarung || []).filter((m) => !p[arKunciBeras(m.merk)]) });
}
/** Apakah baris katalog harga (merek + satuan) disembunyikan arsip? Karung utuh (K50/K25) & kemasan berbagi dokumen katalog kemasan yang sama → baris K<u>
 *  disembunyikan hanya kalau SEMUA pemakainya diarsipkan/tidak ada (kemasan senama ukuran itu, dan karung nama itu). */
export function arSembunyiHarga(merk, sid, peta) {
  const p = peta || arPeta(); const berasArsip = !!p[arKunciBeras(merk)];
  if (sid === 'S' || sid === 'L') return berasArsip;
  const u = Number(String(sid).slice(1)); const kem = ingatStokKemasan()[kunciKemasan(merk, u)]; const kemAktif = !!kem && !p[arKunciKemasan(merk, u)];
  const karungAktif = !!ingatStokKarung()[merk] && !berasArsip;
  return !kemAktif && !karungAktif && (berasArsip || !!p[arKunciKemasan(merk, u)]);
}
/** Ringkasan untuk layar Produk arsip — nama yang sudah DIHAPUS PERMANEN (3b) tidak ikut (daftarnya di Menu › Toko ini › Riwayat & batal › Nama dihapus). */
export function arRingkas() { return arDaftar().filter((x) => !arEntriDihapus(x)).map((x) => Object.assign({}, arKeadaan(x.kunci), { sejak: x.tanggal || '' })); }
export const arTeksSisa = (K) => (K.nol ? 'habis' : 'sisa ' + K.sisaTeks) + (K.pernah ? '' : ' · belum pernah bertransaksi') + (K.arsip ? ' · diarsipkan' : '');

// ====================== 3b (owner 8 Des 2026): HAPUS PERMANEN dari daftar Arsip ======================
// Owner memilih "Hapus dari daftar Arsip" (Katalog harga masih kepenuhan): nama yang SUDAH diarsipkan bisa dihapus permanen — owner saja (aturanToko &
// katalog harga = tulisan owner sejak rules v8; tidak ada rules baru). Tandanya tinggal di dokumen YANG SAMA (aturanToko/produkArsip): entri arsipnya
// diberi hapus: true + hapusTanggal · hapusJam · hapusOleh, jadi:
//  · tidak tampil lagi di Produk arsip (arRingkas), dan karena entrinya tetap di daftar, SEMUA saringan arsip ikut menyembunyikannya — rak Jual (juga tablet:
//    rules v8 sudah mengizinkan Penjaga laci & karyawan membaca produkArsip), katalog harga, label, katalog HP kasir, Barang masuk, Belanja, Arsip sekaligus;
//  · saringan TAMBAHAN khusus nama yang dihapus (layar yang dulu tidak membaca arsip sama sekali): Laporan › Harga beli, daftar Stok (daftarBarang → Gudang,
//    Dasbor, stok minimum, cek stok pesanan), Stok › HPP, Beranda stok minimum, Kelas mutu, Jenis beras, Cari di Menu, pemetaan HET yang tidak dipakai;
//  · nama itu tidak muncul lagi dari data lama (kedatangan & nota lama tetap menyebutnya — catatannya tidak disentuh).
// Yang dibuang: harga katalognya (arHapusKatalog — jalan yang sama dengan Hapus nama tanpa transaksi) + draf/label/"sengaja" harga nama itu. Jenis beras &
// kelas mutu TIDAK dibuang. Nota, kedatangan, adukan, retur, jurnal tidak ditulis — laba, neraca, HPP byte-sama (asap data toko uji_arsip_hapus.py).
// DITOLAK seluruhnya (tidak ada yang terhapus setengah) bila satu saja nama yang dicentang: belum diarsipkan, bukunya belum nol (termasuk buku per ukuran,
// karung di belakang wadah, kemasan adukan yang dibuka), masih di keranjang / nota parkir perangkat ini, ada di pesanan pelanggan yang belum selesai, ada
// di order rutin yang jalan, ada di pesanan ke pemasok yang menunggu datang, atau wadahnya masih aktif — kalimatnya menyebut sebab & jalan keluarnya.
// Dua ketukan ("YAKIN hapus N nama? KETUK LAGI"). Daftar yang dihapus + Pulihkan (kembali ke Produk arsip): Menu › Toko ini › Riwayat & batal › Nama dihapus.
export const AR_HAPUS_MAKS_DOK = 120;   // harga katalog yang dibuang sekali kirim (satu kiriman ≤ 490 tulisan: hapus + jejak + batu nisan per dokumen)
const arEntriDihapus = (x) => !!(x && x.hapus);
/** Nama yang DIHAPUS PERMANEN dari daftar Arsip (urutan simpan). */
export function arDaftarDihapus() { return arDaftar().filter(arEntriDihapus); }
/** Peta kunci arsip → true untuk nama yang dihapus permanen. */
export function arPetaHapus() { const o = {}; arDaftarDihapus().forEach((x) => { o[String(x.kunci)] = true; }); return o; }
export const arDihapusBeras = (nama, peta) => !!(peta || arPetaHapus())[arKunciBeras(nama)];
export const arDihapusKemasan = (nama, ukuran, peta) => !!(peta || arPetaHapus())[arKunciKemasan(nama, ukuran)];
// Buku karung milik nama beras yang dihapus permanen: namanya sendiri, buku per UKURAN ('X 25 kg'), atau karung di BELAKANG wadah ('Karung belakang W · X').
function arBukuDihapusDengan(m, p, uk, bw) {
  if (p[arKunciBeras(m)]) return true; const u = uk[m]; if (u && u.induk && p[arKunciBeras(u.induk)]) return true;
  const b = bw[m]; return !!(b && b.jenis === 'belakang' && b.merk && p[arKunciBeras(b.merk)]);
}
/** Pemeriksa sekali-susun untuk daftar panjang (Laporan, Kelas mutu, Jenis beras, Stok): nama buku karung → milik nama yang dihapus permanen? */
export function arPemeriksaHapus() {
  const p = arPetaHapus(); if (!Object.keys(p).length) return () => false; const uk = petaUkuran(), bw = petaBukuWadah();
  return (m) => arBukuDihapusDengan(String(m), p, uk, bw);
}
/** Buku karung { merek: buku } TANPA nama yang dihapus permanen yang bukunya nol. Bukunya berisi lagi (mis. retur nota lama) → tetap tampil, supaya stok
 *  tidak pernah bersembunyi dari daftar Stok. Tanpa nama dihapus = objek yang sama (byte-sama dengan sebelum 3b). */
export function arSaringBukuKarung(stok) {
  const cek = arPemeriksaHapus(); const S = stok || {}; const o = {}; let buang = false;
  Object.keys(S).forEach((m) => { if (cek(m) && Math.abs(Number(S[m] && S[m].sisaKg) || 0) < 0.005) { buang = true; return; } o[m] = S[m]; });
  return buang ? o : S;
}
/** Buku kemasan { 'nama|ukuran': buku } TANPA kemasan yang dihapus permanen yang sisanya nol (aturan yang sama dengan arSaringBukuKarung). */
export function arSaringBukuKemasan(stok) {
  const p = arPetaHapus(); const S = stok || {}; if (!Object.keys(p).length) return S; const o = {}; let buang = false;
  Object.keys(S).forEach((k) => { if (p['M:' + k] && Math.abs(Number(S[k] && S[k].sisaUnit) || 0) < 0.0005) { buang = true; return; } o[k] = S[k]; });
  return buang ? o : S;
}
/** Nama-nama BUKU karung milik satu nama beras: namanya sendiri, buku per UKURAN ('X 25 kg', induk X), dan karung di BELAKANG wadah ('Karung belakang W · X'). */
function arBukuMilik(n) {
  const uk = petaUkuran(); const bw = petaBukuWadah();
  return [n].concat(Object.keys(uk).filter((m) => m !== n && uk[m].induk === n), Object.keys(bw).filter((m) => m !== n && bw[m].jenis === 'belakang' && bw[m].merk === n));
}
// Buku yang belum nol milik satu nama: beras = namanya + buku per ukuran + karung di belakang wadah; kemasan = bukunya + kemasan adukan yang dibuka.
function arBukuBelumNol(K) {
  const out = []; const st = ingatStokKarung();
  if (K.jenis === 'beras') {
    const uk = petaUkuran(); const bw = petaBukuWadah();
    Object.keys(st).forEach((m) => { const s = Number(st[m] && st[m].sisaKg) || 0; if (Math.abs(s) < 0.005) return;
      if (m === K.nama) out.push(arKG(s)); else if ((uk[m] && uk[m].induk === K.nama) || (bw[m] && bw[m].jenis === 'belakang' && bw[m].merk === K.nama)) out.push(m + ' ' + arKG(s)); });
  } else if (K.jenis === 'kemasan') {
    const sm = ingatStokKemasan()[kunciKemasan(K.nama, K.ukuran)]; const u = sm ? Number(sm.sisaUnit) || 0 : 0; if (Math.abs(u) >= 0.0005) out.push(u + ' unit');
    const ad = kunciBukuAdukan(K.nama, K.ukuran); const sa = st[ad] ? Number(st[ad].sisaKg) || 0 : 0; if (Math.abs(sa) >= 0.005) out.push(ad + ' ' + arKG(sa));
  }
  return out;
}
const arDaftarNama = (a) => { const u = a.filter((x, i) => x && a.indexOf(x) === i); return u.slice(0, 3).join(', ') + (u.length > 3 ? ' dan ' + (u.length - 3) + ' lagi' : ''); };
/**
 * Sebab-sebab satu nama BELUM bisa dihapus permanen — [] = boleh. Tiap sebab menyebut jalan keluarnya. konteks (dari layar — modul ini tidak membaca modul
 * Jual, karena jual-logika membaca modul ini): { wadah() → [nama wadah], wadahBerisi(merek) → [wadah yang isinya memuat merek itu], literanLangsung() → [merek] }.
 */
export function arPenghalangHapus(kunci, konteks) { return arPenghalangDari(arKeadaan(kunci), konteks); }
function arPenghalangDari(K, konteks) {
  const X = konteks || {}; const out = [];
  if (!K.jenis) return ['barangnya tidak dikenal'];
  if (K.dihapus) return ['sudah dihapus permanen'];
  if (!K.arsip) out.push('belum diarsipkan — arsipkan dulu (Katalog harga › Arsip sekaligus), baru bisa dihapus permanen');
  const buku = arBukuBelumNol(K); if (buku.length) out.push('bukunya belum nol (' + buku.join(', ') + ') — cocokkan dulu di Stok › Cocokkan sampai habis');
  const jalur = K.jenis === 'kemasan' ? 'kemasan' : 'karung'; const kk = K.jenis === 'kemasan' ? kunciKemasan(K.nama, K.ukuran) : K.nama;
  // beras: SEMUA buku milik nama itu (arBukuMilik — juga buku per ukuran 'X 25 kg' yang chip raknya berkunci nama buku itu sendiri dan harganya dari katalog X)
  const milik = K.jenis === 'kemasan' ? [kk] : arBukuMilik(K.nama);
  if (milik.some((m) => wzDiKeranjangAktif(jalur, m) > 0)) out.push('masih ada di keranjang Jual — selesaikan notanya atau buang barisnya dulu');
  if (milik.some((m) => wzDiKeranjangParkir(jalur, m) > 0)) out.push('masih ada di nota yang diparkir di Jual — catat atau buang nota parkirnya dulu');
  const cocokBaris = (b) => !!b && (K.jenis === 'kemasan' ? b.jalur === 'kemasan' && String(b.kunci) === kk : (b.jalur === 'karung' || b.jalur === 'literan') && !b.wadah && milik.indexOf(String(b.kunci)) >= 0);
  const ps = (ambilPesanan() || []).filter((p) => p && pesananBelumTuntas(p) && (p.baris || []).some(cocokBaris));
  if (ps.length) out.push('masih ada di pesanan ' + arDaftarNama(ps.map((p) => ntTampil(p.namaPelanggan))) + ' yang belum selesai — selesaikan atau ubah pesanannya dulu (Jual › Pesanan)');
  const rt = (ambilOrderRutin() || []).filter((j) => j && j.aktif !== false && (j.baris || []).some(cocokBaris));
  if (rt.length) out.push('masih ada di order rutin ' + arDaftarNama(rt.map((j) => ntTampil(j.namaPelanggan))) + ' — ubah barisnya atau hentikan jadwalnya dulu (Jual › Pesanan)');
  if (K.jenis === 'beras') {
    // pesanan ke pemasok yang belum dibatalkan / ditandai datang, dan belum ada kedatangan nama itu dari pemasok itu sejak tanggal pesanannya
    const pp = (ambilPesananPemasok() || []).filter((p) => p && p.status !== 'batal' && p.status !== 'datang' && (p.baris || []).some((b) => b && b.merk === K.nama)
      && !ambilSemuaBatch().some((b) => b.pemasok === p.pemasok && String(b.tanggal || '') >= String(p.tanggal || '') && (b.merkList || []).some((m) => m && m.merk === K.nama)));
    if (pp.length) out.push('masih ada di pesanan ke ' + arDaftarNama(pp.map((p) => p.pemasok)) + ' yang menunggu datang — batalkan atau tandai datang dulu (Harga & Pemasok › Belanja)');
    const W = typeof X.wadah === 'function' ? X.wadah() || [] : []; if (W.indexOf(K.nama) >= 0) out.push('ini juga nama wadah literan yang masih dipakai, dan harga liter wadahnya tersimpan atas nama ini (ikut terbuang kalau dihapus) — ganti dulu nama wadahnya di Stok › Wadah literan › rincian wadah ' + K.nama + ' › ganti nama wadah, atau biarkan nama ini di arsip');
    const isi = typeof X.wadahBerisi === 'function' ? milik.reduce((a, m) => a.concat((X.wadahBerisi(m) || []).filter((W) => a.indexOf(W) < 0)), []) : [];
    if (isi.length) out.push('isi wadah ' + isi.join(', ') + ' masih memuat beras ini — cocokkan atau kosongkan wadahnya dulu (Stok › Wadah literan)');
    const ll = typeof X.literanLangsung === 'function' ? X.literanLangsung() || [] : []; if (ll.indexOf(K.nama) >= 0) out.push('masih ditandai dijual literan langsung dari karungnya — lepas dulu (Katalog harga › Literan)');
  }
  return out;
}
/**
 * HAPUS PERMANEN nama-nama arsip yang dicentang: SATU kiriman = dokumen arsip (entri bertanda hapus) + setelan harga yang menyebutnya + harga katalognya dibuang.
 * oleh = nama akun owner (jejak). Satu saja yang terhalang → seluruhnya ditolak dengan sebabnya. Ketukan pertama (yakin=false) → perluYakin.
 */
export function arSusunHapusPermanen(daftarKunci, w, yakin, konteks, oleh) {
  const kunci = arUnik(daftarKunci); if (!kunci.length) return { tolak: 'Centang dulu nama arsip yang mau dihapus permanen' };
  const KK = kunci.map(arKeadaan);
  const halang = KK.map((K) => ({ K, sebab: arPenghalangDari(K, konteks) })).filter((x) => x.sebab.length);
  if (halang.length) return { tolak: 'Belum bisa dihapus permanen — ' + halang.map((x) => (x.K.jenis ? x.K.judul : x.K.kunci) + ': ' + x.sebab.join('; ')).join(' · ') + '. Tidak ada yang dihapus; lepas centangnya atau bereskan dulu.', terhalang: halang.map((x) => x.K.kunci) };
  const hapus = arHapusKatalog(KK); const judul = KK.map((K) => K.judul).join(', ');
  if (hapus.length > AR_HAPUS_MAKS_DOK) return { tolak: 'Terlalu banyak sekali hapus: ' + hapus.length + ' harga katalog (paling banyak ' + AR_HAPUS_MAKS_DOK + '). Kurangi centangnya — sisanya di ketukan berikutnya.' };
  if (!yakin) return { tolak: 'Ketuk sekali lagi untuk MENGHAPUS PERMANEN ' + KK.length + ' nama (' + judul + ') — hilang dari semua daftar & pilihan, ' + (hapus.length ? hapus.length + ' harga katalognya dibuang' : 'tanpa harga katalog') + '. Nota, kedatangan & laporan lama tetap.', perluYakin: true };
  const pilih = {}; kunci.forEach((k) => { pilih[k] = true; }); const siapa = String(oleh || '').replace(/\s+/g, ' ').trim().slice(0, 40);
  const daftar = arDaftar().map((x) => (pilih[String(x.kunci)] ? Object.assign({}, x, { hapus: true, hapusTanggal: w.tanggal, hapusJam: w.jam, hapusOleh: siapa }) : x));
  return { dokumen: arDokSetelanHarga(KK, w).concat([arTulisDaftar(daftar, w)]), hapus, jejakHapus: ('hapus permanen nama arsip: ' + judul).slice(0, 200), dihapus: kunci,
    patch: { kabar: KK.length + ' nama dihapus permanen (' + judul + ') — hilang dari Jual, katalog, Stok, Laporan › Harga beli, Barang masuk, Belanja, dan tablet' + (hapus.length ? '; ' + hapus.length + ' harga katalognya dibuang' : '') + '. Nota, kedatangan, dan laporan lama tetap. Daftarnya: Menu › Toko ini › Riwayat & batal › Nama dihapus.', kabarAwas: false } };
}
/** PULIHKAN nama yang dihapus permanen → kembali ke Produk arsip (masih diarsipkan; harga katalognya tidak ikut kembali). */
export function arSusunPulihHapus(kunci, w) {
  const k = String(kunci || ''); if (!arDaftar().some((x) => String(x.kunci) === k && arEntriDihapus(x))) return { tolak: 'Nama itu tidak ada di daftar yang dihapus' };
  const daftar = arDaftar().map((x) => { if (String(x.kunci) !== k) return x; const y = Object.assign({}, x); delete y.hapus; delete y.hapusTanggal; delete y.hapusJam; delete y.hapusOleh; return y; });
  const u = arUrai(k); const judul = u.jenis === 'kemasan' ? u.nama + ' ' + String(u.ukuran).replace('.', ',') + ' kg' : u.nama;
  return { dokumen: [arTulisDaftar(daftar, w)], patch: { kabar: judul + ' kembali ke Produk arsip — masih diarsipkan (belum tampil di Jual). Harga katalognya tidak ikut kembali: isi lagi di Katalog harga kalau mau dijual.', kabarAwas: false } };
}
/** Daftar Menu › Toko ini › Riwayat & batal › Nama dihapus (yang terakhir dihapus di atas). */
export function arRingkasDihapus() {
  return arDaftarDihapus().map((x) => { const u = arUrai(x.kunci); return { kunci: String(x.kunci), jenis: u.jenis, judul: u.jenis === 'kemasan' ? u.nama + ' ' + String(u.ukuran).replace('.', ',') + ' kg' : u.nama,
    diarsip: x.tanggal || '', dihapus: x.hapusTanggal || '', jam: x.hapusJam || '', oleh: x.hapusOleh || '' }; })
    .sort((a, b) => String(b.dihapus + ' ' + b.jam).localeCompare(String(a.dihapus + ' ' + a.jam)) || a.judul.localeCompare(b.judul));
}
/**
 * Centang hapus permanen yang MASIH SAH menurut daftar Produk arsip D (arRingkasHapus: ada di daftar & bisa dihapus permanen). Layar menghitung N di tombol
 * dan tombol mengirim dari hasil yang SAMA ini. Centang basi (nama dipulihkan di perangkat lain, bukunya berisi lagi, wadahnya berubah …) dilepas; kalau owner
 * sudah di ketukan YAKIN — atau tidak ada yang tersisa — berhenti dulu dengan kabar, supaya yang dihapus tidak berbeda dari yang ia setujui.
 */
export function arPilihHapusSah(mentah, D, yakin) {
  const bisa = {}; (D || []).forEach((x) => { if (x && x.bisaHapusPermanen) bisa[String(x.kunci)] = true; });
  const semua = arUnik(mentah); const pilih = semua.filter((k) => bisa[k]); const lepas = semua.length - pilih.length;
  const berhenti = lepas > 0 && (!!yakin || !pilih.length);
  return { pilih, lepas, berhenti, kabar: berhenti ? lepas + ' centang dilepas — namanya sudah tidak ada di Produk arsip atau belum bisa dihapus permanen (daftarnya berubah sejak dicentang). '
    + (pilih.length ? 'Periksa lagi, lalu ketuk Hapus permanen ' + pilih.length + '.' : 'Tidak ada yang dihapus.') : '' };
}
/** Produk arsip + keadaan hapus permanen tiap baris (centang & tombol "Hapus permanen N" di Katalog harga). */
export function arRingkasHapus(konteks) { return arRingkas().map((x) => { const sebab = arPenghalangDari(x, konteks); return Object.assign({}, x, { bisaHapusPermanen: !sebab.length, sebabHapus: sebab }); }); }
/** Banyaknya nama di Produk arsip (tanpa yang dihapus permanen) — pintu "Produk arsip · N" tanpa menghitung keadaan tiap nama. */
export const arJumlahArsip = () => arDaftar().filter((x) => !arEntriDihapus(x)).length;
