// RETUR — LOGIKA (tanpa DOM). Putaran 4 (19 Sep 2026): retur yang MENUNJUK NOTA, refund atau tukar.
//
// Aturan yang dipegang (semua sudah live di index.html; di sini diikuti, bukan diciptakan ulang):
//  - nilai retur dihitung dari NOTA-nya lewat rtDasarNota() yang DIPINDAH VERBATIM (pembantu.js): hargaTotal − pembulatan,
//    potongan nota diprorata, dibagi banyaknya; sisa yang boleh kembali = nota − yang sudah diretur di seluruh rantai koreksi;
//  - hanya karung & kemasan; nota ber-bonus, nota perlu-koreksi DITOLAK di sini (nilainya tidak ditebak) — jalannya "Tidak ada notanya? Retur ketik
//    tangan" di /baru/ (putaran 20, susunReturTanpaNota; tinjauan MM7 2 Okt: dulu kalimatnya menunjuk layar Retur sistem lama yang sudah pensiun);
//  - nota BON (audit 39b no. 37, keputusan owner 2 Okt 2026 "37 buka"): barang yang kembali MEMOTONG BON pembelinya — dokumen retur
//    (nominalRefund 0 + potongBon) dan mutasi piutang tipe 'retur' lahir dalam SATU kiriman; tidak ada uang keluar laci, tidak bisa tukar,
//    tidak boleh melebihi sisa bon orang itu (aturan yang sama dengan bayar & hapus buku; kelebihan bayar hanya untuk uang pelanggan sungguhan);
//  - alasan WAJIB (KR3), kondisi WAJIB: layak dijual lagi → kembali ke stok; rusak/diragukan → Gudang Karantina
//    (dokumen karantina ber-id sama, bentuk tulisReturDanKarantina 16864);
//  - refund: uang keluar sebesar hitungan; boleh DITIMPA hanya ke BAWAH dengan alasan (nominalSistem + alasanTimpaNominal);
//  - tukar: TIDAK ditulis di sini — disusun lengkap lalu DIIKAT ke keranjang Jual (tukarModel 'kreditBarangGabung');
//    retur + penjualan penggantinya lahir dalam SATU tulisan saat nota dicatat (jual-logika.js susunNotaDokumen).
import { rtDasarNota, rtKalimatLebih, rtKunciNota, kunciPelanggan, kunciKemasan, bakuCaraBayar, formatTanggal, merkPunyaKarungBerat, namaSingkatTrx, tkApakahYatim, tkSetTertaut, tkTargetPengganti, tkPenjualanHidup, caraBayarKunci } from '../mesin/pembantu.js';
import { hitungPiutang } from '../mesin/beku.js';
import { ambilPenjualan, ambilRetur, tolakKunci, stokMerekSaja, petaUkuran, indukTerpisah, ingatStokKarung, ingatStokKemasan , ingatPerVersi, tahunDiarsip, eraBerAcara, bacaArsipPotong, denganCacheGanti } from '../data/toko.js';
import { hariIniIso, RP, DESIMAL, LEBIH_AMBANG } from '../inti/format.js';
import { nilaiSelisihKg } from '../mesin/modal-fifo.js';
// B3 (owner 18 Nov 2026): ongkir antar menempel di satu baris nota — nilai retur dihitung tanpa ongkir (antar-logika ajDasarRetur membungkus rtDasarNota beku)
import { ajDasarRetur } from './antar-logika.js';
// Tahap 6 (owner 25 Nov 2026): retur tanpa nota = berat asli karung yang terakhir keluar
import { baKgKembali } from './berat-asli-logika.js';
import { arSaringBukuKarung, arSaringBukuKemasan } from './arsip-logika.js';

/**
 * Modal FIFO (tinjauan 9 Okt): karung UTUH yang diretur kembali ke DEPAN antrean — rupiah yang dibatalkan dari modal laba = irisan itu SAAT retur
 * dicatat, disimpan di dokumen (`hppKembali`) supaya laba bulan retur tidak bergeser setiap ada penjualan sesudahnya (mesin pembantu hppTaksiranRetur
 * membacanya). Hanya merek karung yang sedang FIFO; saklar mati / tidak utuh = dokumen tidak berubah (rumus lama).
 * SBW-7 (owner 8 Des 2026): KEMASAN utuh juga menyimpan modal kembalinya = unit × modal rata-rata kemasan itu menurut buku SAMPAI hari retur (angka
 * yang sama dengan yang dipakai laba bila kolomnya tidak ada) — adukan sesudahnya tidak menggeser laba bulan retur.
 */
export function capModalKembali(d) {
  if (d && d.jenisAsal === 'kemasan' && d.kondisi === 'utuh') {
    const sk = ingatStokKemasan(d.tanggal || '')[kunciKemasan(d.namaProduk, d.ukuranKemasan)];
    return sk ? Object.assign(d, { hppKembali: Math.round((Number(d.jumlahUnit) || 0) * (sk.hppRataRataPerUnit || 0)) }) : d;
  }
  if (!d || d.jenisAsal !== 'karung' || d.kondisi !== 'utuh' || !d.merkSumber) return d;
  const st = ingatStokKarung()[d.merkSumber];
  if (!st || st.metode !== 'fifo') return d;
  return Object.assign(d, { hppKembali: Math.round(nilaiSelisihKg(st, Number(d.totalKg) || 0)) });
}

export const ALASAN_RETUR = ['salah beli', 'kualitas kurang', 'kelebihan', 'kemasan rusak'];
export const returAwal = () => ({ rtCari: '', rtNotaId: null, rtKondisi: null, rtPenyelesaian: 'refund', rtAlasan: '', rtTimpa: false, rtNominal: '', rtAlasanTimpa: '',
  rtPerKg: false,   // owner 19 Des 2026: kemasan yang SUDAH DIBUKA diretur per kg (otomatis karantina)
  // PUTARAN 20: retur TANPA nota (ketik tangan) & tukar yatim
  rtJenis: 'karung', rtBarang: '', rtBerat: 50, rtYakin: false, rtPengganti: null });

const angka = (teks) => parseFloat(String(teks || '').replace(',', '.')) || 0;
const rupiah = (teks) => Math.round(Number(String(teks || '').replace(/[^\d]/g, '')) || 0);
function geser(iso, n) { const d = new Date(iso + 'T00:00:00'); d.setDate(d.getDate() + n); return hariIniIso(d); }
function teksBarang(t) {
  return t.jenis === 'kemasan' ? (t.namaProduk || '') + ' ' + (t.ukuranKemasan || '') + ' kg × ' + (t.jumlahUnit || 0)
    : (t.merkSumber || '') + ' ' + (t.beratKarungAcuan || 50) + ' kg × ' + (t.jumlahKarung || 0) + ' karung';
}

/**
 * paket 8 Des (owner 5 Des 2026): nota KARUNG berbonus (karung atau liter gratis) ditolak seperti kemasan berbonus di rtDasarNota beku — harga per kg nota
 * (uang ÷ kg fisik, bonus ikut) tidak bisa diturunkan tanpa tahu bagian mana yang kembali. `cadangan`: jalan retur ketik tangan tetap terbuka (nota tunai).
 */
export function rtDasarNotaBonus(t) {
  if (t && t.jenis === 'karung' && (Number(t.bonusKarung) > 0 || Number(t.bonusLiter) > 0 || Number(t.bonusKg) > 0)) {
    return { ok: false, cadangan: true, sebab: 'Nota ini memuat BONUS (gratis), jadi harga per kg tidak bisa diturunkan tanpa tahu bagian mana yang kembali.' };
  }
  return rtDasarNota(t);
}
/**
 * Dasar retur satu baris nota. Audit 39b no. 37: rtDasarNota (verbatim sistem lama) menolak nota KREDIT karena sistem lama tidak punya jalan potong bon;
 * sistem baru punya, jadi nota bon dihitung dengan aturan yang SAMA (harga per satuan dari nota, potongan nota diprorata, sisa yang boleh kembali di seluruh
 * rantai koreksi) — rtDasarNota dipanggil atas salinan barisnya bercara bayar tunai. Hasilnya bertanda `bon` + nama pembeli. Nota bon yang nilainya tidak
 * bisa dihitung (bonus, perlu koreksi) TIDAK diberi jalan ketik tangan (`cadangan`): jalan itu mengeluarkan uang laci padahal bonnya belum tentu dibayar.
 */
export function rtDasarRetur(t) {
  if (caraBayarKunci(t) !== 'kredit') return ajDasarRetur(t, rtDasarNotaBonus);   // B3: ongkir antar yang menempel di nota tidak ikut dikembalikan · paket 8 Des: karung berbonus ditolak
  const nama = String(t.namaPelanggan || '').trim();
  if (!kunciPelanggan(nama)) return { ok: false, sebab: 'Nota BON tanpa nama pembeli — tidak ada bon yang bisa dipotong retur. Betulkan nama notanya dulu.' };
  const d = ajDasarRetur(Object.assign({}, t, { caraBayar: 'Tunai' }), rtDasarNotaBonus);
  if (!d.ok) return { ok: false, sebab: 'Nota BON: ' + d.sebab + (d.cadangan ? ' Retur ketik tangan tidak bisa dipakai untuk nota bon — jalan itu mengeluarkan uang laci, padahal bonnya belum tentu dibayar.' : '') };
  return Object.assign(d, { bon: true, nama });
}
/** Nilai retur: jumlah × harga per satuan nota. Nota BON: pembulatan Rp500 ikut ditagih di bon, jadi retur yang menghabiskan sisa baris itu ikut memotongnya
 *  (nota bon yang kembali semua = bonnya nol persis); nota tunai tetap tanpa pembulatan (aturan lama). */
function nilaiRetur(t, d, jml) {
  return Math.round(jml * d.perSatuan) + (d.bon && Math.abs(jml - d.sisa) < 0.0005 ? Math.max(0, Math.round(Number(t.pembulatan) || 0)) : 0);
}
/**
 * Owner 19 Des 2026 (Claude memilih atas permintaan owner): uang yang TOKO kembalikan tunai dibulatkan ke BAWAH ke Rp500 — rumus pembayaran tunai
 * ceil(bersih ÷ 500) × 500 pada jumlah bertanda: yang dibayar pembeli naik, yang dikembalikan toko turun. Tidak pernah melebihi nilai barang menurut nota
 * (penjaga "menimpa hanya boleh MENURUNKAN"); selisihnya (≤ Rp499) tercatat di retur. Nilai di bawah Rp500 tidak dibulatkan (tidak jadi Rp0).
 */
export const uangKembaliBulat = (nilai) => { const n = Math.round(Number(nilai) || 0); return n >= 500 ? Math.floor(n / 500) * 500 : n; };
/** Sisa bon pembeli nota bon menurut mesin beku hitungPiutang (+ ejaan nama yang dipakai buku bon). */
function bonPembeli(d, piutang) { const P = (piutang || hitungPiutang()).find((x) => x.kunci === kunciPelanggan(d.nama)); return { sisa: P ? P.sisa : 0, nama: P ? P.nama : d.nama, bayar: P ? P.bayar || 0 : 0, dihapus: P ? P.dihapus || 0 : 0 }; }
/** Audit 39b no. 37 tinjauan U37-U2: yang menutup bon pembeli — pembayaran (uang sungguhan) atau HAPUS BUKU (bukan uang). Bon yang ditutup hapus buku tidak
 *  boleh disebut "sudah dibayar", dan owner tidak boleh disuruh mengembalikan uang laci untuk barang yang tidak pernah dibayar. null = hanya pembayaran. */
function tutupHapus(B, lunas) {
  if (!(B.dihapus > 0.5)) return null;
  const campur = B.bayar > 0.5;
  return { kata: campur ? 'sudah tertutup (dibayar ' + RP(B.bayar) + ', DIHAPUS BUKU ' + RP(B.dihapus) + ')' : 'sudah DIHAPUS BUKU (' + RP(B.dihapus) + '), bukan dibayar',
    uang: campur ? 'bagian yang dihapus buku tidak pernah dibayar, jadi tidak ada uang yang dikembalikan untuknya; uang kembali dari laci (lewat "Tidak ada notanya? Retur ketik tangan") paling banyak sebesar yang memang dibayar.'
      : lunas ? 'barangnya tidak pernah dibayar, jadi tidak ada uang yang dikembalikan.' : 'bagian yang dihapus buku tidak pernah dibayar, jadi tidak ada uang yang dikembalikan untuknya.' };
}

/** Tinjauan MM3: nota BON milik pembeli yang bonnya sudah tertutup (lunas / dihapus buku) tidak sah ditunjuk — daftar menandainya tak-bisa dan lembar tidak dibuka
 *  dengan janji "sisa bon Rp0, sesudah retur −Rp…" (dulu baru ditolak susunReturBon sesudah kg, alasan, kondisi diisi). piutang = hitungPiutang() sekali per daftar. */
function bonMasihAda(d, piutang) {
  if (!d.ok || !d.bon) return d;
  const B = bonPembeli(d, piutang); return B.sisa > 0.5 ? d : { ok: false, sebab: kalimatBonHabis(B) };
}
/** Nota yang bisa ditunjuk: baris karung/kemasan yang masih berlaku, 60 hari terakhir, terbaru dulu. */
// owner 19 Nov 2026 (kartu Kelancaran tablet: Jual › Retur tersendat): dasar retur tiap nota menyisir seluruh penjualan, dan daftar ini disusun ulang TIAP
// gambar selama tab Retur terbuka (tiap ketukan, tiap kabar data). Isinya hanya cache + tanggal + teks cari → diingat per versi; hasil DIPAKAI BERSAMA.
export function daftarNotaRetur(s) {
  const hari = hariIniIso(s.sekarang); const c = String(s.rtCari || '').trim().toLowerCase();
  return ingatPerVersi('rtDaftarNota|' + hari + '|' + c, () => daftarNotaReturHitung(hari, c));
}
function daftarNotaReturHitung(hari, c) {
  const batas = geser(hari, -60); const piutang = hitungPiutang();
  return urutSaring(ambilPenjualan(), batas, c).slice(0, 40).map((t) => barisDaftar(t, rtDasarRetur(t), piutang));
}
function urutSaring(nota, batas, c) {
  return nota.filter((t) => (t.jenis === 'karung' || t.jenis === 'kemasan') && (t.tanggal || '') >= batas && !t.penggantiRetur)
    .filter((t) => !c || (String(t.namaPelanggan || '') + ' ' + teksBarang(t)).toLowerCase().indexOf(c) >= 0)
    .sort((a, b) => ((b.tanggal || '') + (b.jam || '')).localeCompare((a.tanggal || '') + (a.jam || '')));
}
function barisDaftar(t, dasar, piutang) {
  const d = bonMasihAda(dasar, piutang); return { id: String(t.id), tanggal: t.tanggal || '', jam: t.jam || '', nama: t.namaPelanggan || '', teks: teksBarang(t),
    hargaTotal: t.hargaTotal || 0, cara: bakuCaraBayar(t.caraBayar), bisa: !!d.ok, sebab: d.ok ? '' : d.sebab, cadangan: !d.ok && !!d.cadangan, sisa: d.ok ? d.sisa : 0, satuan: d.ok ? d.satuan : '', bon: !!(d.ok && d.bon) };
}


// ==================== NOTA SEBELUM TUTUP BUKU (3 Jan 2027) ====================
// Tutup buku memindah semua nota tahun itu ke arsip, jadi sejak 1 Januari daftar Retur kehilangan nota Desember — pembeli yang mengembalikan belanjaan akhir
// tahun terpaksa dicatat lewat "ketik tangan", tanpa nota yang menghitung harganya. Di sini owner membuka arsip itu SEMINGGU demi seminggu (batas 60 hari tetap):
// ±1 bacaan server per baris nota, sekali selama aplikasi terbuka. Isinya disimpan DI SINI, bukan di cache data toko — stok, laba, kas & daftar lain tidak
// melihatnya; yang lahir hanya dokumen retur bertanggal hari ini yang menunjuk nota itu. Dasar harganya = rtDasarRetur yang sama, dihitung di atas arsip (potongan
// nota, ongkir & retur yang dicatat sebelum tutup buku ikut terbaca). Arsip hanya boleh dibaca owner (rules).
const RT_ARSIP_HARI = 7;
const arsipKosong = () => ({ tahun: 0, dari: '', jual: new Map(), retur: null, baris: new Map() });
let _rtArsip = arsipKosong();
/** Bagian arsip yang masih dalam batas 60 hari: null = tidak ada (tahun itu belum ditutup / sudah lewat); berikut = seminggu yang akan dibuka, null = semua sudah. */
export function arsipRetur(sekarang) {
  const hari = hariIniIso(sekarang); const batas = geser(hari, -60); const tahun = Number(batas.slice(0, 4));
  if (!(tahun < Number(hari.slice(0, 4))) || !tahunDiarsip(tahun)) return null;
  const dimuat = _rtArsip.tahun === tahun ? _rtArsip.dari : '';
  const sampai = dimuat ? geser(dimuat, -1) : tahun + '-12-31';
  const mulai = geser(sampai, 1 - RT_ARSIP_HARI);
  return { tahun, dimuat, berikut: sampai < batas ? null : { dari: mulai < batas ? batas : mulai, sampai } };
}
/** Buka seminggu arsip berikutnya. Nota bertanggal T paling cepat DICATAT hari T, jadi potongan pertama dibaca sampai ujung (catatan susulan ikut). */
export async function muatArsipRetur(sekarang) {
  const A = arsipRetur(sekarang); if (!A || !A.berikut) return 0;
  const jam = (iso) => new Date(iso + 'T00:00:00').getTime(); const dok = (x) => Object.assign({}, x.dok, { id: x.idAsli });
  const lama = _rtArsip.tahun === A.tahun ? _rtArsip : arsipKosong();
  const [jual, retur] = await Promise.all([bacaArsipPotong(A.tahun, 'penjualan', jam(A.berikut.dari), A.dimuat ? jam(A.dimuat) : null),
    lama.retur || bacaArsipPotong(A.tahun, 'retur', jam(geser(hariIniIso(sekarang), -60)), null).then((d) => d.map(dok))]);
  const baru = jual.map(dok); const semua = new Map(lama.jual); baru.forEach((t) => semua.set(String(t.id), t));
  const baris = new Map(lama.baris);
  denganCacheGanti({ penjualan: [...semua.values()], retur }, () => { const ada = new Set(baru.map((t) => String(t.id)));
    ambilPenjualan().forEach((t) => { if (ada.has(String(t.id)) && (t.jenis === 'karung' || t.jenis === 'kemasan') && !t.penggantiRetur) baris.set(String(t.id), { t, d: rtDasarRetur(t) }); }); });
  _rtArsip = { tahun: A.tahun, dari: A.berikut.dari, jual: semua, retur, baris };
  return baru.length;
}
/** Dasar retur nota arsip SEKARANG: dasar dari arsip, dikurangi retur yang dicatat sesudah tutup buku. */
function dasarArsip(x) {
  if (!x.d.ok) return x.d;
  const kembali = ambilRetur().filter((r) => r.notaAsalId != null && String(r.notaAsalId) === String(x.t.id)).reduce((a, r) => a + (r.jumlahDikembalikan || 0), 0);
  if (!(kembali > 0)) return x.d;
  const sudahDiretur = x.d.sudahDiretur + kembali; const sisa = Math.round((x.d.banyakNota - sudahDiretur) * 1000) / 1000;
  return sisa > 0 ? Object.assign({}, x.d, { sudahDiretur, sisa }) : { ok: false, sebab: 'Nota ini sudah diretur seluruhnya: ' + DESIMAL(sudahDiretur) + ' dari ' + DESIMAL(x.d.banyakNota) + ' ' + x.d.satuan + '.' };
}
/** Nota menurut id: catatan hidup dulu, lalu arsip yang sudah dibuka. → { t, d } (d = rtDasarRetur) atau null. */
function notaRetur(id) {
  const t = ambilPenjualan().find((x) => String(x.id) === String(id)); if (t) return { t, d: rtDasarRetur(t) };
  const a = tahunDiarsip(_rtArsip.tahun) ? _rtArsip.baris.get(String(id)) : null; return a ? { t: a.t, d: dasarArsip(a), arsip: true } : null;
}
/** Nota arsip yang sudah dibuka & cocok dengan kotak cari, terbaru dulu: { isi, lain } — lain = yang tidak tergambar (ketik nama / barang). */
export function daftarNotaArsip(s) {
  if (!arsipRetur(s.sekarang)) return { isi: [], lain: 0 };
  const c = String(s.rtCari || '').trim().toLowerCase(); const batas = geser(hariIniIso(s.sekarang), -60); const piutang = hitungPiutang();
  const D = urutSaring([..._rtArsip.baris.values()].map((x) => x.t), batas, c);
  return { isi: D.slice(0, 40).map((t) => barisDaftar(t, dasarArsip(_rtArsip.baris.get(String(t.id))), piutang)), lain: Math.max(0, D.length - 40) };
}

/** Nota yang sedang ditunjuk + dasar hitungnya, dibaca ULANG tiap kali (nota bisa dibatalkan/dikoreksi/diretur dari perangkat lain). */
export function notaDitunjuk(s) {
  if (!s.rtNotaId) return null;
  const N = notaRetur(s.rtNotaId);
  if (!N) return { hilang: true };
  const t = N.t; const d = bonMasihAda(N.d);
  // owner 19 Des 2026: kemasan yang SUDAH DIBUKA (5 kg tinggal 4,5) diretur per kg — yang diketik kg, yang dihitung tetap UNIT (pecahan) supaya sisa nota
  // (mesin beku rtDasarNota menjumlah jumlahDikembalikan dalam satuan nota) dan nilainya (kg × harga per unit ÷ ukuran) satu rumus dengan unit utuh
  const uk = t.jenis === 'kemasan' ? parseFloat(t.ukuranKemasan) || 0 : 0; const perKg = !!(s.rtPerKg && uk > 0 && d.ok && d.satuan === 'unit');
  const ketik = angka(s.ketik); const jml = perKg ? Math.round(ketik / uk * 10000) / 10000 : ketik;
  const bon = d.ok && d.bon ? bonPembeli(d) : null;
  const nilai = d.ok && jml > 0 ? (bon ? potongBulat(t, d, jml, nilaiRetur(t, d, jml), bon.sisa) : nilaiRetur(t, d, jml)) : 0;
  return { t, d, jml, nilai, teks: teksBarang(t), bon, perKg, kg: perKg ? ketik : null, uk, arsip: !!N.arsip };
}

/** Susun draf retur dari isian; {tolak} atau {draf, nilai, d, t}. Bentuk = simpanRetur() index.html cabang _rtNota (15856). */
function susunDraf(s, w) {
  const n = notaDitunjuk(s);
  if (!n) return { tolak: 'Tunjuk dulu notanya' };
  if (n.hilang) return { tolak: 'Nota yang ditunjuk tidak ditemukan lagi — dibatalkan, dikoreksi, atau dihapus. Tunjuk nota yang berlaku.' };
  const { t, d, jml } = n;
  if (!d.ok) return { tolak: d.sebab };
  const catatan = String(s.rtAlasan || '').trim();
  if (!catatan) return { tolak: 'Pilih / isi alasan retur dulu (salah beli, kualitas, kelebihan, dll)' };
  const kondisi = n.perKg ? 'tidak_utuh' : s.rtKondisi;   // kemasan yang sudah dibuka tidak dijual lagi sebagai kemasan → Karantina, tanpa pilihan
  if (kondisi !== 'utuh' && kondisi !== 'tidak_utuh') return { tolak: 'Jawab dulu: barang yang kembali BOLEH DIJUAL LAGI? Layak → kembali ke stok; rusak/diragukan → Karantina' };
  if (!(jml > 0)) return { tolak: 'Isi berapa ' + (n.perKg ? 'kg' : d.satuan) + ' yang dikembalikan' };
  if (d.satuan === 'unit' && !n.perKg && Math.round(jml) !== jml) return { tolak: 'Retur kemasan dihitung per UNIT utuh — kemasannya sudah dibuka? Ketuk "Sudah dibuka · per kg"' };
  if (n.perKg && jml > d.sisa + 0.00005) return { tolak: 'Yang dikembalikan ' + DESIMAL(n.kg) + ' kg melebihi sisa nota: paling banyak ' + DESIMAL(Math.round(d.sisa * n.uk * 1000) / 1000) + ' kg (' + DESIMAL(d.sisa) + ' unit × ' + DESIMAL(n.uk) + ' kg)' };
  if (!n.perKg && jml > d.sisa) return { tolak: rtKalimatLebih(d, jml) };
  const nilai = nilaiRetur(t, d, jml);
  let draf;
  if (t.jenis === 'kemasan') {
    const uk = parseFloat(t.ukuranKemasan);
    draf = { jenisAsal: 'kemasan', namaProduk: t.namaProduk, ukuranKemasan: uk, jumlahUnit: jml, totalKg: n.perKg ? n.kg : uk * jml };
    if (n.perKg) Object.assign(draf, { kemasanDibuka: true, kgDikembalikan: n.kg });
  } else {
    // karung sebagian (41,5 kg dari sack 50): totalKg = kg sungguhan, jumlahKarung = pecahannya — mesin stok membaca totalKg
    // Tahap 6: nota yang memotong berat ASLI karung (49,8 kg per "50 kg") — pecahan karung dihitung dari berat asli nota itu, bukan dari label
    const berat = t.beratKarungAcuan || 50; const perKarung = Number(t.jumlahKarung) > 0 && Number(t.totalKg) > 0 ? Number(t.totalKg) / Number(t.jumlahKarung) : berat;
    draf = { jenisAsal: 'karung', merkSumber: t.merkSumber, jumlahKarung: Math.round(jml / perKarung * 1000) / 1000, beratKarungAcuan: berat, totalKg: jml };
  }
  Object.assign(draf, { notaAsalId: String(t.id), notaAsalTanggal: t.tanggal || '', notaAsalKunci: rtKunciNota(t), hargaPerSatuanNota: d.perSatuan,
    satuanNota: d.satuan, jumlahDikembalikan: jml, nilaiDikembalikan: nilai, dasarHargaNota: d.dasar,
    kondisi, penyelesaian: s.rtPenyelesaian === 'tukar' ? 'tukar' : 'refund', catatan, id: w.idUnik(), tanggal: w.tanggal, jam: w.jam });
  if (n.arsip && t.namaPelanggan) draf.namaPelanggan = t.namaPelanggan;   // notanya tidak ada di data perangkat — nama pembelinya dibawa (struk bukti retur, laba per pelanggan)
  return { draf, nilai, d, t };
}
const ringkasDraf = (draf) => (draf.merkSumber || draf.namaProduk || 'barang') + ' ' + (draf.kemasanDibuka ? DESIMAL(draf.kgDikembalikan) + ' kg dari kemasan ' + DESIMAL(draf.ukuranKemasan) + ' kg yang sudah dibuka'
  : String(draf.jumlahDikembalikan).replace('.', ',') + ' ' + (draf.satuanNota || '')) + ' (nota ' + formatTanggal(draf.notaAsalTanggal || '') + ')';

/** Dokumen karantina untuk retur yang tidak layak dijual lagi — bentuk tulisReturDanKarantina() 16866. */
export function dokumenKarantina(doc) {
  return { koleksi: 'karantina', data: { id: doc.id, tanggal: doc.tanggal, asalRetur: true, jenisAsal: doc.jenisAsal, namaProduk: doc.namaProduk || null,
    ukuranKemasan: doc.ukuranKemasan || null, merkSumber: doc.merkSumber || null, totalKg: doc.totalKg, catatan: doc.catatan, statusTindakan: 'belum_diputuskan' } };
}

/**
 * Audit 39b no. 37: retur nota BON = dokumen retur (nominalRefund 0 + potongBon) + mutasi piutang tipe 'retur' dalam SATU kiriman — owner saja (rules v6:
 * retur create owner; piutangMutasi bukan-owner hanya 'bayar'; penulis pusat menolak lebih dulu). Tidak boleh melebihi sisa bon pembeli, sama dengan bayar &
 * hapus buku (bon-logika): sisa di bawah nol hanya untuk uang pelanggan sungguhan (no. 4, LEBIH_AMBANG) — barang yang sudah dibayar dikembalikan sebagai
 * uang (retur ketik tangan), bukan dijadikan kelebihan bayar tanpa uang. Tukar tidak bisa: catat retur ini, lalu jual penggantinya biasa.
 */
/** Tinjauan U37-U3: pembulatan bon (ikut dipotong saat sisa baris nota kembali semua) yang sebagian sudah tertutup pembayaran — bon dipotong sebesar sisanya saja,
 *  supaya bon bisa nol (dulu ditolak dengan saran "paling banyak 50,02 kg" untuk nota 50 kg, lalu sisa Rp440 tertinggal). Lembar Retur & susunReturBon satu aturan. */
function potongBulat(t, d, jml, nilai, sisaBon) {
  const bulat = Math.abs(jml - d.sisa) < 0.0005 ? Math.max(0, Math.round(Number(t.pembulatan) || 0)) : 0;
  return nilai - sisaBon > 0.5 && sisaBon > 0.5 && nilai - sisaBon <= bulat ? sisaBon : nilai;
}
/** Tinjauan U37-U3: bagian nota bon yang SUDAH DIBAYAR (x kg / unit di atas batas potong bon) hanya bisa jadi uang kembali lewat retur ketik tangan — yang menerima
 *  karung utuh atau setengah saja (kemasan per unit), dan TIDAK terikat ke nota ini (nota tetap menawarkan barangnya). Kalimat menyebut batas itu apa adanya:
 *  kg yang bukan kelipatan setengah karung tidak dijanjikan jalan, dan jalan yang ada diberi peringatan supaya barang yang sama tidak diretur dua kali. */
function uangKembaliKetik(t, d, x) {
  const awas = ' — catatan itu TIDAK mengurangi nota ini, jadi sesudahnya jangan retur nota ini lagi untuk barang yang sama.';
  if (d.satuan === 'unit') return 'bagian yang sudah dibayar (' + DESIMAL(x) + ' unit) dikembalikan sebagai uang lewat "Tidak ada notanya? Retur ketik tangan"' + awas;
  const berat = Number(t.beratKarungAcuan) || 50; const setengah = berat / 2;
  if (Math.abs(x / setengah - Math.round(x / setengah)) < 0.001) return 'bagian yang sudah dibayar (' + DESIMAL(x) + ' kg = ' + DESIMAL(x / berat) + ' karung) dikembalikan sebagai uang lewat "Tidak ada notanya? Retur ketik tangan"' + awas;
  return 'bagian yang sudah dibayar (' + DESIMAL(x) + ' kg) tidak bisa dicatat sebagai uang kembali di layar ini: retur ketik tangan hanya menerima karung utuh atau setengah (' + DESIMAL(setengah) + ' kg).';
}
/** Bon pembeli sudah tertutup (sisa ≤ Rp0,5): retur nota bon tidak bisa memotong apa pun. Satu kalimat untuk daftar, lembar & kiriman (tinjauan MM3);
 *  nilai boleh kosong (daftar & lembar belum tahu berapa yang kembali). */
function kalimatBonHabis(B, nilai) {
  const H = tutupHapus(B, true);
  return 'Bon ' + B.nama + ' ' + (H ? H.kata : 'sudah lunas') + (B.sisa < LEBIH_AMBANG ? ' (malah ada kelebihan bayar ' + RP(-B.sisa) + ')' : '') + ' — tidak ada bon yang bisa dipotong retur ' + (nilai ? RP(nilai) + ' ini' : 'nota ini') + '. ' + (H ? H.uang.charAt(0).toUpperCase() + H.uang.slice(1) : 'Barangnya sudah dibayar: kalau uangnya dikembalikan dari laci, catat lewat "Tidak ada notanya? Retur ketik tangan" (uang kembali).') + ' Retur tidak disimpan.';
}
function susunReturBon(s, w, r) {
  const { draf, d, t } = r; let nilai = r.nilai;
  if (s.rtPenyelesaian === 'tukar') return { tolak: 'Nota BON tidak bisa ditukar langsung: catat retur ini dulu (memotong bon ' + d.nama + '), lalu jual penggantinya seperti biasa (boleh bon).' };
  const B = bonPembeli(d);
  nilai = potongBulat(t, d, draf.jumlahDikembalikan, nilai, B.sisa);
  if (nilai - B.sisa > 0.5) {
    const H = tutupHapus(B, !(B.sisa > 0.5));
    if (!(B.sisa > 0.5)) return { tolak: kalimatBonHabis(B, nilai) };
    // batas yang disebut dibulatkan ke BAWAH dua desimal (= yang tergambar), supaya angka yang disarankan tidak melewati sisa bon
    const maks = d.satuan === 'unit' ? Math.floor(B.sisa / d.perSatuan) : Math.floor(B.sisa / d.perSatuan * 100) / 100;
    // tinjauan MM4: sisa bon lebih kecil dari satu satuan nota (1 unit / 0,01 kg) — jangan sarankan "paling banyak 0" (mengetik 0 ditolak), sebut apa adanya
    const satu = d.satuan === 'unit' ? 1 : 0.01;
    if (maks < satu) return { tolak: 'Retur ' + RP(nilai) + ' melebihi sisa bon ' + B.nama + ' (' + RP(B.sisa) + ') — sebagian bonnya ' + (H ? H.kata : 'sudah dibayar') + '. Sisa bon itu lebih kecil dari harga ' + DESIMAL(satu) + ' ' + d.satuan + ' nota ini (' + RP(Math.round(satu * d.perSatuan)) + '), jadi retur nota ini tidak bisa memotong bon; ' + (H ? H.uang : uangKembaliKetik(t, d, draf.jumlahDikembalikan)) + ' Retur tidak disimpan.' };
    return { tolak: 'Retur ' + RP(nilai) + ' melebihi sisa bon ' + B.nama + ' (' + RP(B.sisa) + ') — sebagian bonnya ' + (H ? H.kata : 'sudah dibayar') + '. Potong bon paling banyak sebesar sisanya: kurangi yang dikembalikan (paling banyak ' + DESIMAL(maks) + ' ' + d.satuan + '); ' + (H ? H.uang : uangKembaliKetik(t, d, draf.jumlahDikembalikan - maks)) + ' Retur tidak disimpan.' };
  }
  const idMutasi = w.idUnik();
  Object.assign(draf, { penyelesaian: 'potongBon', nominalRefund: 0, potongBon: nilai, namaPelanggan: B.nama, piutangMutasiId: idMutasi });
  const mutasi = { id: idMutasi, tipe: 'retur', namaPelanggan: B.nama, nominal: nilai, tanggal: w.tanggal, jam: w.jam, returId: draf.id, notaAsalId: draf.notaAsalId, catatan: ringkasDraf(draf), dicatatDi: 'sistem' };
  const dokumen = [{ koleksi: 'retur', data: capModalKembali(draf) }, { koleksi: 'piutangMutasi', data: mutasi }];
  if (draf.kondisi === 'tidak_utuh') dokumen.push(dokumenKarantina(draf));
  return { dokumen, patch: Object.assign(returAwal(), { lembar: null, ketik: '',
    kabar: 'Retur nota BON dicatat — ' + ringkasDraf(draf) + ' · bon ' + B.nama + ' dipotong ' + RP(nilai) + ' (sisa ' + RP(B.sisa - nilai) + ') · tidak ada uang keluar laci' + (draf.kondisi === 'utuh' ? ' · barang kembali ke stok jual' : ' · barang masuk Gudang Karantina'), kabarAwas: false }) };
}

/**
 * Audit 39b no. 37 tinjauan U37-U1: nota / karcis yang barangnya sudah kembali lewat retur nota BON (dokumen retur ber-potongBon yang menunjuk salah satu
 * barisnya) TIDAK boleh dibatalkan. Pembatalan mencabut bonnya, tetapi dokumen retur & mutasi piutang tipe 'retur' tetap tinggal — bon pembeli jadi minus dan
 * terbaca "kelebihan bayar, uang pelanggan dipegang toko" padahal tidak ada uang, lalu bon berikutnya orang itu terpotong diam-diam. Dipakai Jual
 * (susunPembatalan) dan Karcis kasir (susunBatalKarcis). Kalimat tolak, atau null bila tidak ada retur seperti itu.
 */
export function tolakBatalReturBon(ids) {
  const k = (ids || []).map(String); const r = ambilRetur().filter((x) => (Number(x.potongBon) || 0) > 0 && k.indexOf(String(x.notaAsalId)) >= 0); if (!r.length) return null;
  const nama = String(r[0].namaPelanggan || '').trim(); const n = r.reduce((a, x) => a + (Number(x.potongBon) || 0), 0);
  return 'Nota ini sudah diretur memotong bon' + (nama ? ' ' + nama : '') + ' (' + RP(n) + ') — tidak bisa dibatalkan lagi: returnya tetap tercatat, jadi bon' + (nama ? ' ' + nama : '') + ' akan minus seolah toko memegang uangnya, padahal tidak ada uang. Nota tidak dibatalkan.';
}

/**
 * Catat retur. REFUND → {dokumen, patch}; TUKAR → {ikat, patch} (tidak ada dokumen: lahir bersama nota penggantinya); nota BON → susunReturBon.
 */
export function susunRetur(s, w) {
  const r = susunDraf(s, w); if (r.tolak) return r;
  if (r.d.bon) return susunReturBon(s, w, r);
  const { draf, nilai } = r;
  if (draf.penyelesaian === 'tukar') {
    draf.nominalRefund = nilai; draf.selisihHargaTukar = 0; draf.tukarModel = 'kreditBarangGabung';
    const ringkas = ringkasDraf(draf);
    return { ikat: { returDraf: draf, kredit: nilai, ringkas }, patch: Object.assign(returAwal(), { lembar: null, ketik: '', jalur: 'sering',
      kabar: 'Retur ' + ringkas + ' senilai ' + RP(nilai) + ' diikat ke keranjang — sekarang pilih barang PENGGANTINYA seperti menjual biasa. Retur + penjualan pengganti tercatat BERSAMA saat nota dicatat.', kabarAwas: false }) };
  }
  let nominal = nilai;
  if (s.rtTimpa) {
    nominal = rupiah(s.rtNominal);
    if (!(nominal > 0)) return { tolak: 'Isi nominal uang yang dikembalikan' };
    if (nominal > nilai) return { tolak: 'Nominal ' + RP(nominal) + ' melebihi nilai barang menurut nota (' + RP(nilai) + ') — menimpa hanya boleh MENURUNKAN' };
    const alasanTimpa = String(s.rtAlasanTimpa || '').trim();
    if (alasanTimpa.length < 4) return { tolak: 'Alasan menimpa wajib diisi — hitungan sistem ' + RP(nilai) + ' sedang ditimpa, jejaknya permanen' };
    if (nominal !== nilai) { draf.nominalSistem = nilai; draf.alasanTimpaNominal = alasanTimpa; }
  } else {
    nominal = uangKembaliBulat(nilai);
    if (nominal !== nilai) { draf.nominalSistem = nilai; draf.pembulatanRefund = nilai - nominal; }
  }
  draf.nominalRefund = nominal;
  const dokumen = [{ koleksi: 'retur', data: capModalKembali(draf) }];
  if (draf.kondisi === 'tidak_utuh') dokumen.push(dokumenKarantina(draf));
  return { dokumen, patch: Object.assign(returAwal(), { lembar: null, ketik: '',
    kabar: 'Retur dicatat — ' + ringkasDraf(draf) + ' · uang keluar ' + RP(nominal) + (draf.pembulatanRefund ? ' (dibulatkan ke bawah dari ' + RP(nilai) + ')' : '') + (draf.kondisi === 'utuh' ? ' · barang kembali ke stok jual' : ' · barang masuk Gudang Karantina'), kabarAwas: false }) };
}

/** Saat nota tukar dicatat: draf dibaca ULANG terhadap notanya (tkCekDraf 16891). null = masih sah. */
export function cekDrafTukar(draf) {
  if (draf.tanpaNota) return null;   // ketik tangan: tidak ada nota yang bisa berubah
  const N = notaRetur(draf.notaAsalId);
  if (!N) return 'Nota yang ditunjuk tukar ini tidak ditemukan lagi (dibatalkan/dikoreksi/dihapus). Batal tukar, lalu ulangi dari Retur.';
  const d = N.d;
  if (!d.ok) return d.sebab;
  if (d.bon) return 'Nota itu sekarang BON — tidak bisa ditukar langsung. Batal tukar, catat returnya dulu (memotong bon), lalu jual penggantinya.';
  if ((draf.jumlahDikembalikan || 0) > d.sisa) return rtKalimatLebih(d, draf.jumlahDikembalikan);
  return null;
}

// ==================== PUTARAN 20 · RETUR TANPA NOTA (ketik tangan) ====================
// Cabang simpanRetur() index.html TANPA _rtNota (15905–15943): barang dipilih (karung merek+berat / kemasan), jumlah diketik, nominal uang kembali DIKETIK (tidak ada nota
// untuk menghitungnya). TUKAR (3 Jan 2027): yang diketik = harga yang DULU DIBAYAR pembeli, lalu DIIKAT ke keranjang seperti tukar bernota (kreditBarangGabung):
// penggantinya dijual biasa, aplikasi yang menghitung siapa menambah uang, retur + penjualan penggantinya lahir dalam SATU kiriman. Dulu (model A) returnya langsung
// tersimpan dengan selisih bertanda (minus = pembeli menambah) dan penggantinya ditandai sendiri dengan pil "pengganti retur" — pil terlupa = modal karung yang
// kembali masuk margin tanpa modal penggantinya, laba kotor hari itu melonjak. Dokumen model A yang sudah ada tetap dibaca mesin seperti semula.
// Penjaga sistem lama: retur melebihi yang pernah terjual − sudah diretur → confirm; di sini = ketukan kedua (rtYakin). Dokumen = bentuk lama + kolom `tanpaNota: true`.
/** Barang yang bisa diretur tanpa nota: karung per merek & berat (yang pernah ada di buku), kemasan per produk; berikut yang pernah terjual & sudah diretur. */
export function daftarBarangRetur() {
  const jual = ambilPenjualan(); const retur = ambilRetur(); const karung = []; const kemasan = [];
  // putaran 28: buku per ukuran — 'Merek 25 kg' cuma karung 25 kg; induknya yang sudah dipisah tidak lagi menerima retur ukuran itu (masuk ke buku ukurannya)
  const uk = petaUkuran(); const tp = indukTerpisah();
  // 3b: nama yang dihapus permanen & bukunya nol tidak ditawarkan (retur tanpa nota atas nama itu: pulihkan dulu di Menu › Riwayat & batal › Nama dihapus)
  Object.keys(arSaringBukuKarung(stokMerekSaja(ingatStokKarung()))).sort().forEach((merk) => { [50, 25].forEach((b) => { if (uk[merk] ? b !== uk[merk].berat : !!(tp[merk] && tp[merk][b])) return; if (!merkPunyaKarungBerat(merk, b)) return;
    const terjual = jual.filter((p) => p.jenis === 'karung' && p.merkSumber === merk && (p.beratKarungAcuan || 50) === b).reduce((a, p) => a + (p.jumlahKarung || 0), 0);
    const diretur = retur.filter((r) => r.jenisAsal === 'karung' && r.merkSumber === merk && (r.beratKarungAcuan || 50) === b).reduce((a, r) => a + (r.jumlahKarung || 0), 0);
    karung.push({ kunci: merk + '|' + b, merk, berat: b, nama: merk + ' ' + b + ' kg', terjual, diretur, satuan: 'karung' }); }); });
  const sk = arSaringBukuKemasan(ingatStokKemasan()); Object.keys(sk).sort().forEach((k) => { const x = sk[k]; const uk = parseFloat(x.ukuranKemasan);
    const terjual = jual.filter((p) => p.jenis === 'kemasan' && p.namaProduk === x.namaProduk && parseFloat(p.ukuranKemasan) === uk).reduce((a, p) => a + (p.jumlahUnit || 0), 0);
    const diretur = retur.filter((r) => r.jenisAsal === 'kemasan' && r.namaProduk === x.namaProduk && parseFloat(r.ukuranKemasan) === uk).reduce((a, r) => a + (r.jumlahUnit || 0), 0);
    kemasan.push({ kunci: k, namaProduk: x.namaProduk, ukuran: uk, nama: x.namaProduk + ' ' + uk + ' kg', terjual, diretur, satuan: 'unit' }); });
  return { karung, kemasan };
}
export function barangReturDipilih(s) { const D = daftarBarangRetur(); return s.rtJenis === 'kemasan' ? D.kemasan.find((x) => x.kunci === s.rtBarang) || null : D.karung.find((x) => x.kunci === s.rtBarang) || null; }
/** Catat retur tanpa nota: {tolak[, perluYakin]}, {dokumen, patch} (uang kembali), atau {ikat, patch} (tukar — lahir bersama nota penggantinya). */
export function susunReturTanpaNota(s, w) {
  const B = barangReturDipilih(s); if (!B) return { tolak: 'Pilih barang yang dikembalikan dulu' };
  const jml = angka(s.ketik); if (!(jml > 0)) return { tolak: 'Isi berapa ' + B.satuan + ' yang dikembalikan' };
  if (s.rtJenis === 'kemasan' && Math.round(jml) !== jml) return { tolak: 'Retur kemasan dihitung per UNIT utuh' };
  if (s.rtJenis !== 'kemasan' && (jml * 2) % 1 !== 0) return { tolak: 'Retur karung tanpa nota dihitung per karung utuh atau setengah' };
  const catatan = String(s.rtAlasan || '').trim(); if (!catatan) return { tolak: 'Pilih / isi alasan retur dulu (salah beli, kualitas, kelebihan, dll)' };
  if (s.rtKondisi !== 'utuh' && s.rtKondisi !== 'tidak_utuh') return { tolak: 'Jawab dulu: barang yang kembali BOLEH DIJUAL LAGI? Layak → kembali ke stok; rusak/diragukan → Karantina' };
  const bebas = B.terjual - B.diretur;
  if (jml > bebas && !s.rtYakin) return { tolak: B.nama + ' cuma pernah terjual ' + String(B.terjual).replace('.', ',') + ' ' + B.satuan + (eraBerAcara() ? ' sejak tutup buku ' + eraBerAcara() : '') + ' (sudah diretur ' + String(B.diretur).replace('.', ',') + ') — retur ' + String(jml).replace('.', ',') + ' melebihi itu, mungkin salah ketik. Ketuk sekali lagi kalau memang benar.', perluYakin: true };
  const draf = s.rtJenis === 'kemasan' ? { jenisAsal: 'kemasan', namaProduk: B.namaProduk, ukuranKemasan: B.ukuran, jumlahUnit: jml, totalKg: B.ukuran * jml } : { jenisAsal: 'karung', merkSumber: B.merk, jumlahKarung: jml, beratKarungAcuan: B.berat, totalKg: baKgKembali(B.merk, B.berat, jml) };   // Tahap 6: berat asli karung yang terakhir keluar
  Object.assign(draf, { kondisi: s.rtKondisi, penyelesaian: s.rtPenyelesaian === 'tukar' ? 'tukar' : 'refund', catatan, id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tanpaNota: true });
  const ringkas = B.nama + ' × ' + String(jml).replace('.', ',') + ' ' + B.satuan; const uang = rupiah(s.rtNominal);
  if (draf.penyelesaian === 'tukar') {
    if (!(uang > 0)) return { tolak: 'Isi harga yang dulu dibayar pembeli untuk barang ini — selisihnya dengan barang pengganti dihitung aplikasi' };
    Object.assign(draf, { nominalRefund: uang, selisihHargaTukar: 0, tukarModel: 'kreditBarangGabung' });
    return { ikat: { returDraf: draf, kredit: uang, ringkas: ringkas + ' (tanpa nota)' }, patch: Object.assign(returAwal(), { lembar: null, ketik: '', jalur: 'sering',
      kabar: 'Retur ' + ringkas + ' senilai ' + RP(uang) + ' diikat ke keranjang — sekarang pilih barang PENGGANTINYA seperti menjual biasa. Retur + penjualan pengganti tercatat BERSAMA saat nota dicatat.', kabarAwas: false }) };
  }
  if (!(uang > 0)) return { tolak: 'Isi nominal uang yang dikembalikan — tanpa nota tidak ada yang bisa menghitungnya untukmu' };
  draf.nominalRefund = uang;
  const dokumen = [{ koleksi: 'retur', data: capModalKembali(draf) }]; if (draf.kondisi === 'tidak_utuh') dokumen.push(dokumenKarantina(draf));
  return { dokumen, patch: Object.assign(returAwal(), { lembar: null, ketik: '', kabar: 'Retur TANPA NOTA dicatat — ' + ringkas + ' · uang keluar ' + RP(uang) + (draf.kondisi === 'utuh' ? ' · barang kembali ke stok jual' : ' · barang masuk Gudang Karantina'), kabarAwas: false }) };
}

// ==================== PUTARAN 20 · TUKAR YATIM (penggantinya belum tercatat) ====================
// tkReturYatim / tkSusul / tkSudahDijual index.html 17064–17135: retur tukar yang penjualan penggantinya tidak (atau belum cukup) tercatat.
// "catat penggantinya" = keranjang diikat sebagai SUSULAN: baris nota membawa tukarReturId, TIDAK ada retur baru; "pengganti sudah tercatat" = tanda penggantiDikonfirmasi di dokumen retur.
export function returYatim() {
  const T = tkSetTertaut();
  return ambilRetur().filter((r) => tkApakahYatim(r, T)).map((r) => { const target = tkTargetPengganti(r); const a = T.get(String(r.id)); const rp = a ? a.rp : 0;
    return { id: String(r.id), tanggal: r.tanggal || '', jam: r.jam || '', barang: r.merkSumber || r.namaProduk || '', nominal: r.nominalRefund || 0, model: r.tukarModel, target, tercatat: rp, kurang: target === null ? null : Math.max(0, target - rp),
      teks: target === null ? 'tukar lama (nilai pengganti tidak tercatat)' : rp > 0 ? 'pengganti tercatat ' + RP(rp) + ' dari ' + RP(target) + ' — kurang ' + RP(target - rp) : 'pengganti ' + RP(target) + ' tidak tercatat lagi' }; })
    .sort((a, b) => (b.tanggal + b.jam).localeCompare(a.tanggal + a.jam));
}
/** Ikat keranjang sebagai SUSULAN pengganti tukar yatim (tkSusul 17078). Hasil = ikatan untuk ikatTukar(): kredit 0 (uangnya sudah diterima saat tukar). */
export function ikatSusulan(id) {
  const y = returYatim().find((r) => r.id === String(id)); if (!y) return { tolak: 'Retur itu tidak ada lagi di daftar yatim — sudah punya pengganti tercatat' };
  const r = ambilRetur().find((x) => String(x.id) === String(id)); const hT = (r && r.hitunganTukarSistem) || {};
  return { ikat: { susulanReturId: y.id, kredit: 0, ringkas: 'SUSULAN tukar ' + formatTanggal(y.tanggal) + ' ' + y.jam + ' · ' + y.barang, model: y.model, kurang: y.kurang, nilaiRetur: y.nominal, caraTukar: hT.caraBayar || '' },
    kabar: 'Keranjang ini jadi PENGGANTI tukar ' + formatTanggal(y.tanggal) + ' ' + y.jam + (y.kurang !== null ? ' — catat HANYA yang belum: ' + RP(y.kurang) : '') + (hT.caraBayar ? ' · waktu tukar dibayar ' + hT.caraBayar + ', pilih cara bayar yang sama' : '') + '. Dicatat PENUH, uang tukarnya sudah diterima saat tukar; retur TIDAK ditulis lagi.' };
}
/** Dibaca ULANG saat nota dicatat (tkCekSusulan 17036). null = sah. */
export function cekSusulan(id, total, yakinLebih) {
  const r = ambilRetur().find((x) => String(x.id) === String(id)); if (!r) return 'Retur yang disusul keranjang ini tidak ditemukan lagi. Batal tukar dulu.';
  if (!tkApakahYatim(r, tkSetTertaut())) return 'Retur ' + formatTanggal(r.tanggal) + ' ' + (r.jam || '') + ' SUDAH punya pengganti tercatat — keranjang ini akan mencatatnya DUA KALI. Batal tukar; kalau barangnya untuk pembeli lain, jual biasa.';
  const target = tkTargetPengganti(r); if (target !== null) { const a = tkSetTertaut().get(String(r.id)); const kurang = Math.max(0, target - (a ? a.rp : 0)); if (total > kurang + 499 && !yakinLebih) return 'Keranjang ' + RP(total) + ' MELEBIHI yang belum tercatat untuk tukar ini (' + RP(kurang) + ') — barang yang sudah tercatat jangan dicatat lagi. Ketuk "nilainya memang berubah" kalau benar.'; }
  return null;
}
/** Calon penjualan yang bisa dianggap pengganti tukar yatim (tkSudahDijual 17093): sejak tanggal retur, bukan pengganti-retur, belum dipakai retur lain, terdekat jamnya dulu. */
export function calonPengganti(id, kini) {
  const r = ambilRetur().find((x) => String(x.id) === String(id)); if (!r) return [];
  const menit = (j) => { const m = /^(\d{1,2}):(\d{2})/.exec(j || ''); return m ? (+m[1]) * 60 + (+m[2]) : 0; };
  const dipakai = new Set(ambilRetur().map((x) => x.penggantiDikonfirmasi && tkPenjualanHidup(x.penggantiDikonfirmasi.penjualanId)).filter(Boolean).map((pj) => String(pj.id)));
  const iso = hariIniIso(kini);
  return ambilPenjualan().filter((pj) => pj.tanggal >= r.tanggal && pj.tanggal <= iso && (pj.hargaTotal || 0) > 0 && !pj.penggantiRetur && (!pj.tukarReturId || String(pj.tukarReturId) === String(r.id)) && !dipakai.has(String(pj.id)))
    .sort((a, b) => (a.tanggal === b.tanggal ? 0 : (a.tanggal < b.tanggal ? -1 : 1)) || Math.abs(menit(a.jam) - menit(r.jam)) - Math.abs(menit(b.jam) - menit(r.jam))).slice(0, 12)
    .map((pj) => ({ id: String(pj.id), tanggal: pj.tanggal, jam: pj.jam || '', teks: namaSingkatTrx(pj), nama: pj.namaPelanggan || '', hargaTotal: pj.hargaTotal || 0, sudahTertaut: String(pj.tukarReturId) === String(r.id) }));
}
/** Tandai penjualan sebagai pengganti tukar yatim: dokumen retur ditulis ulang dengan penggantiDikonfirmasi {penjualanId, pada}; penjualannya TIDAK diubah. */
export function susunPenggantiTercatat(id, penjualanId, w) {
  const r = ambilRetur().find((x) => String(x.id) === String(id)); if (!r) return { tolak: 'Retur itu tidak ditemukan lagi' };
  if (!tkApakahYatim(r, tkSetTertaut())) return { tolak: 'Retur itu sudah punya pengganti tercatat' };
  const kunci = tolakKunci('retur', r, 'tanda pengganti tidak bisa ditulis ke retur ini lagi; barang penggantinya sudah tercatat sebagai penjualan dan uangnya tidak berubah'); if (kunci) return { tolak: kunci };   // putaran 25
  const c = calonPengganti(id, new Date(String(w.tanggal) + 'T12:00:00')).find((x) => x.id === String(penjualanId)); if (!c) return { tolak: 'Penjualan itu tidak ada di daftar calon pengganti' };
  return { dokumen: [{ koleksi: 'retur', data: Object.assign({}, r, { penggantiDikonfirmasi: { penjualanId: String(penjualanId), pada: w.kini || new Date().toISOString() } }) }],
    patch: { rtPengganti: null, lembar: null, kabar: 'Penjualan ' + c.jam + ' · ' + c.teks + ' · ' + RP(c.hargaTotal) + ' ditandai sebagai pengganti tukar ' + formatTanggal(r.tanggal) + ' — penjualannya tidak diubah, tandanya di dokumen retur', kabarAwas: false } };
}
