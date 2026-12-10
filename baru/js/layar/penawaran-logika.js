// PENAWARAN HARGA (quotation) — B16, keputusan owner 4 Des 2026 ("Bikin yang sederhana"). Logika TANPA DOM, nama berawalan pw (bundel uji jsc satu lingkup).
// Dijaga alat-uji/uji_penawaran.py (jsc + statis + kontrol).
//
// Keputusan owner 4 Des 2026:
//  1. Penawaran per pelanggan (usaha) dari KATALOG + HARGA pembeli itu (eceran / tingkat / khusus) — menumpang form Pesanan (B4): tombol kedua
//     "Simpan sebagai penawaran". Harga DIBEKUKAN di dokumen saat dibuat (perubahan katalog / tingkat sesudahnya tidak mengubah penawaran).
//  2. Kirim WA (wa.me; nomor dari kartu pelanggan kalau ada) / cetak berlogo (garis tanda terima seperti slip titipan). Kirim / cetak pertama = TERKIRIM.
//  3. Status: dibuat → terkirim → diterima | ditolak | batal; JADI PESANAN hanya lewat form pesanan (dokumen pesanan + ubah penawaran SATU kiriman).
//  4. Masa berlaku = setelan owner (Pelanggan › Atur, dokumen aturanToko/pelanggan, bawaan 7 hari, 1–60). Lewat masa berlaku dihitung saat dibaca.
//  5. OWNER SAJA (rules v29: koleksi penawaran read, write: if owner()) — tablet tidak mendengarkan & tidak melihat tombolnya.
// Nomor: Q + 2 angka tahun + kode perangkat (fkKodePerangkat, sama dengan faktur) + urut 4 angka per perangkat per tahun — Q26-K7Q-0001: dua perangkat
// tidak bentrok tanpa internet. BUKAN uang & BUKAN stok: penawaran tidak pernah menyentuh mesin uang / stok; pesanan & notanya tetap jalur B4 seperti biasa.
import { ambilPenawaran, ambilPelangganCatatan } from '../data/toko.js';
import { kunciPelanggan } from '../mesin/pembantu.js';
import { RP, tanggalPendek } from '../inti/format.js';
import { poBarisSah, poDrafBaru, poHariKe, poIso, poTanggalSah, poBerlakuPenawaran, PO_CATATAN_MAKS, PO_MAKS_BARIS, PO_NO_MAKS, PO_KOLEKSI_RUTIN } from './pesanan-logika.js';
import { fkKodePerangkat } from './faktur-logika.js';
import { htTingkatOrang } from './harga-tingkat-logika.js';
import { tkWaNomor } from './tanda-kenal-logika.js';
// B2 (owner 8 Des 2026) × B16: penawaran ikut GANTI NAMA PELANGGAN — nama baru yang diketik di form pesanan dicatat atas nama TERCATAT (ntSimpan, sama dengan
// poSusunPesanan: tingkat harga, kartu WA, dan rekap per pelanggan tetap orang yang sama); teks WA, cetak, kartu, dan rekap menyebut nama TAMPIL (ntTampil).
import { ntSimpan, ntTampil } from './nama-tampil-logika.js';

export const PW_KOLEKSI = 'penawaran';
export const PW_CATATAN_MAKS = 120;
export const PW_ALASAN_MAKS = 120;
export const PW_STATUS = { dibuat: 'DIBUAT', terkirim: 'TERKIRIM', diterima: 'DITERIMA', ditolak: 'DITOLAK', batal: 'BATAL', jadiPesanan: 'JADI PESANAN' };
export const PW_AKTIF = ['dibuat', 'terkirim', 'diterima'];
// transisi sah lewat pwSusunStatus (jadiPesanan hanya lewat pwSimpanPesanan — bersama dokumen pesanannya)
export const PW_LANJUT = { dibuat: ['terkirim', 'diterima', 'ditolak', 'batal'], terkirim: ['diterima', 'ditolak', 'batal'], diterima: ['batal'], ditolak: [], batal: [], jadiPesanan: [] };
// yang boleh dijadikan pesanan
export const PW_BISA_PESANAN = ['dibuat', 'terkirim', 'diterima'];
export const PW_REKAP_HARI = 30;
// tinjauan B16: pendengar penawaran DITOLAK server (rules v29 belum terbit — atau terbit sesudah aplikasi dibuka; pendengar yang ditolak tidak hidup lagi
// sampai dimuat ulang). Daftar yang kosong itu BUKAN "belum ada penawaran", dan nomor baru tidak bisa dipastikan (nomor lama tidak terbaca → Q..-0001 lagi,
// kembar) — jadi menyimpan penawaran DITAHAN di perangkat sampai daftar terbaca.
export const PW_KABAR_TAK_TERBACA = 'Daftar penawaran belum terbaca dari server — rules v29 belum terbit, atau sudah terbit tapi aplikasi belum dimuat ulang. '
  + 'Selama itu penawaran tidak bisa disimpan (nomornya bisa kembar). Terbitkan rules v29 di Firebase Console, lalu muat ulang aplikasi.';

const pwKosong = (v) => v === undefined || v === null || String(v).trim() === '';
const pwTeks = (v, n) => (pwKosong(v) ? '' : String(v).trim().slice(0, n || 200));
const pwBulat = (n) => Math.round(Number(n) || 0);
const pwJumlahTeks = (n) => String(Math.round((Number(n) || 0) * 100) / 100).replace('.', ',');
const pwWaktu = (p) => String((p && p.tanggal) || '') + ' ' + String((p && p.jam) || '');
// tinjauan B16: rencana kirim & No. PO yang ikut penawaran (dokumen rusak → kosong) — dipakai kartu, teks WA, garis & teks cetak
const pwRencana = (p) => ({ tk: poTanggalSah(p && p.tanggalKirim) ? String(p.tanggalKirim) : '', po: pwTeks(p && p.noPO, PO_NO_MAKS) });

// ---------- setelan & nomor ----------
/** Masa berlaku penawaran (hari) — setelan owner di Pelanggan › Atur (pesanan-logika poBerlakuPenawaran: aturanToko/pelanggan.berlakuPenawaranHari). */
export function pwHariBerlaku() { return poBerlakuPenawaran(); }
export function pwAwalan(tanggal, kode) { return 'Q' + String(tanggal || '').slice(2, 4) + '-' + (kode || fkKodePerangkat()) + '-'; }
/** Nomor berikutnya untuk perangkat ini di tahun tanggal itu: urut terbesar yang sudah tertulis (termasuk yang batal) + 1 — nomor tidak pernah dipakai ulang. */
export function pwNomorBaru(tanggal, kode) {
  const aw = pwAwalan(tanggal, kode); let maks = 0;
  (ambilPenawaran() || []).forEach((p) => { const n = String((p && p.nomor) || ''); if (n.indexOf(aw) === 0) { const u = Number(n.slice(aw.length)); if (Number.isInteger(u) && u > maks) maks = u; } });
  return aw + ('0000' + (maks + 1)).slice(-Math.max(4, String(maks + 1).length));
}
export function pwAmbil(id) { return (ambilPenawaran() || []).find((p) => p && String(p.id) === String(id)) || null; }

// ---------- baris ----------
/** Nama baris untuk dibaca orang: "Angsa 50 kg" / "Kembang 5 kg" / "Angsa (literan)". */
export const pwNamaBaris = (b) => (b.jalur === 'literan' ? String(b.nama || '').replace(/ literan$/, '') + ' (literan)' : String(b.nama || ''));
/** "2 karung" / "10 kemasan" / "5 L". */
export const pwJumlahBaris = (b) => pwJumlahTeks(b.jumlah) + ' ' + (b.jalur === 'literan' ? 'L' : b.satuan);
/** Baris tersimpan dibaca (dokumen rusak dibuang): baris pesanan sah + harga yang dibekukan. */
export function pwBarisSah(daftar) {
  const asli = Array.isArray(daftar) ? daftar : []; const sah = poBarisSah(asli);
  return sah.map((b) => { const x = asli.find((y) => y && String(y.kunci) === b.kunci && y.jalur === b.jalur && (b.jalur !== 'karung' || Number(y.berat) === b.berat)) || {};
    return Object.assign(b, { hargaSatuan: pwBulat(x.hargaSatuan), subtotal: pwBulat(x.subtotal), hargaEceranSatuan: pwBulat(x.hargaEceranSatuan) }); });
}

// ---------- susun penawaran dari form pesanan ----------
/**
 * Penawaran baru dari draf form pesanan (poDrafBaru + baris katalog). hargaBaris(b) → rupiah SATU baris untuk pembeli itu (harga yang sama dengan perkiraan
 * pesanan: eceran / tingkat / khusus — jual-logika bangunBaris). opsi.eceran(b) → rupiah satu baris harga eceran (pembanding; tidak wajib).
 * opsi.terbaca === false = pendengar penawaran ditolak server → ditolak dengan PW_KABAR_TAK_TERBACA (nomor tidak bisa dipastikan).
 * w = { tanggal, jam, kini, idUnik, kodePerangkat? }. → { dokumen, penawaran, patch } atau { tolak }.
 */
export function pwSusun(draf, hargaBaris, w, opsi) {
  const o = opsi || {}; const d = draf || {};
  if (o.terbaca === false) return { tolak: PW_KABAR_TAK_TERBACA };
  if (d.id) return { tolak: 'Penawaran dibuat dari form pesanan BARU — pesanan yang sudah ada tidak dijadikan penawaran' };
  if (d.dariPenawaran) return { tolak: 'Form ini sedang menjadikan penawaran sebagai pesanan — simpan sebagai pesanan, atau buka form baru' };
  const nama = ntSimpan(pwTeks(d.nama, 40)); if (!nama) return { tolak: 'Isi nama pelanggannya' };   // B2: nama tampil yang diketik → nama tercatat orang itu
  const baris0 = poBarisSah(d.baris); if (!baris0.length) return { tolak: 'Pilih barangnya dari katalog (minimal satu)' };
  // tinjauan B16: isian form pesanan yang dulu HILANG diam-diam — jadwal rutin ditolak dengan alasannya; tanggal kirim & No. PO ikut penawaran (diperiksa
  // seperti poSusunPesanan) dan kembali ke form saat penawaran dijadikan pesanan (pwDrafPesanan)
  if (d.jadwal && d.jadwal.nyala) return { tolak: 'Penawaran tidak membawa jadwal order rutin — matikan centang "ulangi sebagai order rutin" dulu; jadwalnya dipasang waktu penawaran dijadikan pesanan' };
  const noPO = pwTeks(d.noPO, PO_NO_MAKS + 1); if (noPO.length > PO_NO_MAKS) return { tolak: 'Nomor PO paling panjang ' + PO_NO_MAKS + ' huruf' };
  const tk = pwKosong(d.tanggalKirim) ? '' : String(d.tanggalKirim).trim(); if (tk && !poTanggalSah(tk)) return { tolak: 'Tanggal kirim tidak terbaca' };
  if (tk && poHariKe(w.tanggal) !== null && poHariKe(tk) < poHariKe(w.tanggal)) return { tolak: 'Tanggal kirim sudah lewat — kosongkan atau pilih hari ini / sesudahnya' };
  if (typeof hargaBaris !== 'function') return { tolak: 'Harga barang tidak terbaca' };
  const baris = [];
  for (const b of baris0) {
    const sub = pwBulat(hargaBaris(b)); if (!(sub > 0)) return { tolak: 'Harga ' + pwNamaBaris(b) + ' tidak terbaca — isi harganya di katalog dulu, atau buang barang itu dari penawaran' };
    const ec = typeof o.eceran === 'function' ? pwBulat(o.eceran(b)) : 0;
    baris.push(Object.assign({}, b, { hargaSatuan: pwBulat(sub / b.jumlah), subtotal: sub, hargaEceranSatuan: ec > 0 ? pwBulat(ec / b.jumlah) : pwBulat(sub / b.jumlah) }));
  }
  const total = baris.reduce((a, b) => a + b.subtotal, 0);
  const hari = pwHariBerlaku(); const mulai = poHariKe(w.tanggal); if (mulai === null) return { tolak: 'Tanggal hari ini tidak terbaca' };
  const T = htTingkatOrang(nama);
  const data = { id: w.idUnik(), nomor: pwNomorBaru(w.tanggal, w.kodePerangkat), tanggal: w.tanggal, jam: w.jam, namaPelanggan: nama, tingkat: T ? { id: String(T.id), nama: String(T.nama) } : null,
    alamat: pwTeks(d.alamat, 120), catatan: pwTeks(d.catatan, PW_CATATAN_MAKS), tanggalKirim: tk, noPO, baris, total, berlakuHari: hari, berlakuSampai: poIso(mulai + hari), status: 'dibuat',
    riwayatStatus: [{ status: 'dibuat', tanggal: w.tanggal, jam: w.jam }] };
  const kata = 'Penawaran No. ' + data.nomor + ' untuk ' + ntTampil(nama) + ' dicatat — ' + baris.length + ' barang · total ' + RP(total) + (T ? ' (harga ' + T.nama + ')' : '')
    + ' · berlaku sampai ' + tanggalPendek(data.berlakuSampai) + (tk ? ' · rencana kirim ' + tanggalPendek(tk) : '') + (noPO ? ' · PO ' + noPO : '')
    + '. Kirim lewat WA atau cetak di bagian Penawaran. Belum pesanan, belum uang, belum stok.';
  return { dokumen: [{ koleksi: PW_KOLEKSI, data }], penawaran: data, patch: { kabar: kata, kabarAwas: false } };
}

// ---------- keadaan & daftar ----------
/** Keadaan saat dibaca: { kode (status / 'lewat'), label, lewat, sisaHari }. Lewat masa berlaku = status dibuat / terkirim dan hari > berlakuSampai (tidak ditulis). */
export function pwKeadaan(p, hariIso) {
  const st = PW_STATUS[p && p.status] ? p.status : 'dibuat'; const h = poHariKe(hariIso); const s = poTanggalSah(p && p.berlakuSampai) ? poHariKe(p.berlakuSampai) : null;
  const sisaHari = h === null || s === null ? null : s - h;
  const lewat = (st === 'dibuat' || st === 'terkirim') && sisaHari !== null && sisaHari < 0;
  return { kode: lewat ? 'lewat' : st, label: lewat ? 'LEWAT MASA BERLAKU' : PW_STATUS[st], lewat, sisaHari };
}
/** Bentuk kartu layar. */
function pwKartu(p, hariIso) {
  const K = pwKeadaan(p, hariIso); const baris = pwBarisSah(p.baris);
  return { id: String(p.id), nomor: String(p.nomor || ''), nama: ntTampil(String(p.namaPelanggan || '')), tanggal: String(p.tanggal || ''), jam: String(p.jam || ''), total: pwBulat(p.total), baris,
    isi: baris.map((b) => pwJumlahBaris(b) + ' ' + pwNamaBaris(b)).join(' · '), tingkat: p.tingkat && p.tingkat.nama ? String(p.tingkat.nama) : '', berlakuSampai: String(p.berlakuSampai || ''),
    status: String(p.status || 'dibuat'), keadaan: K, alamat: String(p.alamat || ''), catatan: String(p.catatan || ''), alasan: String(p.alasan || ''), pesananId: p.pesananId ? String(p.pesananId) : '',
    tanggalKirim: pwRencana(p).tk, noPO: pwRencana(p).po };
}
const pwUrutBaru = (a, b) => pwWaktu(b).localeCompare(pwWaktu(a)) || String(b.id).localeCompare(String(a.id));
/** Penawaran aktif (dibuat / terkirim / diterima), terbaru dulu. */
export function pwAktif(hariIso) { return (ambilPenawaran() || []).filter((p) => p && PW_AKTIF.indexOf(p.status || 'dibuat') >= 0).slice().sort(pwUrutBaru).map((p) => pwKartu(p, hariIso)); }
/** Penawaran lalu (jadi pesanan / ditolak / batal), terbaru dulu; n = paling banyak (bawaan 20). */
export function pwLalu(hariIso, n) { return (ambilPenawaran() || []).filter((p) => p && PW_AKTIF.indexOf(p.status || 'dibuat') < 0).slice().sort(pwUrutBaru).slice(0, n || 20).map((p) => pwKartu(p, hariIso)); }

// ---------- status ----------
/**
 * Ubah status (transisi PW_LANJUT saja): terkirim, diterima, ditolak, batal. alasan (ditolak / batal) ≤ 120 huruf. → { dokumen, patch } atau { tolak }.
 * JADI PESANAN tidak lewat sini — hanya pwSimpanPesanan, bersama dokumen pesanannya.
 */
export function pwSusunStatus(p, status, w, alasan) {
  if (!p) return { tolak: 'Penawaran tidak ditemukan' };
  if (status === 'jadiPesanan') return { tolak: 'Penawaran jadi pesanan lewat tombol "jadikan pesanan" — pesanannya dicatat di form pesanan' };
  if (!PW_STATUS[status] || status === 'dibuat') return { tolak: 'Status penawaran tidak dikenal' };
  const kini = PW_STATUS[p.status] ? p.status : 'dibuat';
  if ((PW_LANJUT[kini] || []).indexOf(status) < 0) return { tolak: 'Penawaran ' + (p.nomor || '') + ' sudah ' + PW_STATUS[kini] + ' — tidak bisa ditandai ' + PW_STATUS[status] };
  const al = pwTeks(alasan, PW_ALASAN_MAKS);
  const data = Object.assign({}, p, { status, riwayatStatus: (Array.isArray(p.riwayatStatus) ? p.riwayatStatus : []).concat([{ status, tanggal: w.tanggal, jam: w.jam }]) });
  if ((status === 'ditolak' || status === 'batal') && al) data.alasan = al;
  const K = pwKeadaan(p, w.tanggal);
  const kata = 'Penawaran No. ' + p.nomor + ' (' + ntTampil(p.namaPelanggan) + ') ditandai ' + PW_STATUS[status]
    + (status === 'diterima' ? (K.lewat ? ' — masa berlakunya sudah lewat sejak ' + tanggalPendek(p.berlakuSampai) + '; periksa harganya sebelum dijadikan pesanan' : '') + '. Jadikan pesanan dari kartunya.' : '')
    + ((status === 'ditolak' || status === 'batal') && al ? ' (' + al + ')' : '') + (status === 'batal' || status === 'ditolak' ? '. Jejaknya tetap tersimpan.' : '');
  return { dokumen: [{ koleksi: PW_KOLEKSI, data }], patch: { kabar: kata, kabarAwas: false } };
}
/**
 * Sesudah Kirim WA / Cetak: status DIBUAT jadi TERKIRIM (riwayat mencatat caranya). Sudah terkirim / diterima = tidak ada yang ditulis.
 * WA untuk penawaran yang sudah ditolak / batal / jadi pesanan ditolak (cetak arsip tetap boleh). cara = 'wa' | 'cetak'.
 */
export function pwSusunKirim(p, cara, w) {
  if (!p) return { tolak: 'Penawaran tidak ditemukan' };
  const c = cara === 'cetak' ? 'cetak' : 'wa'; const kini = PW_STATUS[p.status] ? p.status : 'dibuat';
  if (c === 'wa' && PW_AKTIF.indexOf(kini) < 0) return { tolak: 'Penawaran ' + (p.nomor || '') + ' sudah ' + PW_STATUS[kini] + ' — tidak dikirim lagi' };
  if (kini !== 'dibuat') return { dokumen: [], patch: { kabar: '', kabarAwas: false } };
  const data = Object.assign({}, p, { status: 'terkirim', riwayatStatus: (Array.isArray(p.riwayatStatus) ? p.riwayatStatus : []).concat([{ status: 'terkirim', tanggal: w.tanggal, jam: w.jam, cara: c }]) });
  return { dokumen: [{ koleksi: PW_KOLEKSI, data }], patch: { kabar: 'Penawaran No. ' + p.nomor + ' ditandai TERKIRIM (' + (c === 'wa' ? 'WhatsApp' : 'dicetak') + ')', kabarAwas: false } };
}

// ---------- kirim WA & cetak ----------
/** Nomor WhatsApp dari kartu pelanggan (pelangganCatatan.kontak), atau '' (wa.me menanyakan tujuannya). */
export function pwKontak(nama) {
  const k = kunciPelanggan(ntSimpan(nama)); if (!k) return { kontak: '', nomor: '' };   // B2: nama tampil → kartu orang itu (kartu tetap ber-id nama tercatat)
  const c = (ambilPelangganCatatan() || []).find((x) => x && kunciPelanggan(x.nama || x.id) === k);
  const kontak = c ? String(c.kontak || '').trim() : ''; return { kontak, nomor: tkWaNomor(kontak.replace(/\D/g, '')) };
}
/** Teks WhatsApp penawaran. kop = setelan struk { nama, alamat, telp }. → { teks, nomor, url, tujuan }. */
export function pwTeksWa(p, kop) {
  const K = kop || {}; const g = []; const baris = pwBarisSah(p.baris);
  if (K.nama) g.push('*' + String(K.nama).toUpperCase() + '*');
  const kopBawah = [K.alamat || '', K.telp ? 'Telp ' + K.telp : ''].filter(Boolean).join(' · '); if (kopBawah) g.push(kopBawah);
  if (g.length) g.push('');
  const R = pwRencana(p);
  g.push('*PENAWARAN HARGA*'); g.push('No. ' + p.nomor); g.push('Untuk: ' + ntTampil(p.namaPelanggan)); if (R.po) g.push('No. PO: ' + R.po); g.push('Tanggal: ' + tanggalPendek(p.tanggal)); g.push('');
  baris.forEach((b, i) => g.push((i + 1) + '. ' + pwJumlahBaris(b) + ' ' + pwNamaBaris(b) + ' × ' + RP(b.hargaSatuan) + ' = ' + RP(b.subtotal)));
  g.push(''); g.push('*TOTAL: ' + RP(p.total) + '*'); g.push('Berlaku sampai ' + tanggalPendek(p.berlakuSampai));
  if (R.tk) g.push('Rencana kirim: ' + tanggalPendek(R.tk));
  if (p.catatan) g.push('Catatan: ' + p.catatan);
  g.push(''); g.push('Harga di atas berlaku sampai tanggal tersebut. Balas pesan ini untuk memesan. Terima kasih.');
  const teks = g.join('\n'); const Kt = pwKontak(p.namaPelanggan);
  return { teks, nomor: Kt.nomor, url: 'https://wa.me/' + Kt.nomor + '?text=' + encodeURIComponent(teks),
    tujuan: Kt.nomor ? 'Dikirim ke ' + Kt.kontak + ' (dari kartu pelanggan).' : Kt.kontak ? 'Nomor di kartu pelanggan (' + Kt.kontak + ') bukan nomor WhatsApp yang sah — WhatsApp akan menanyakan tujuannya.' : 'Nomornya belum ada di kartu pelanggan — WhatsApp akan menanyakan tujuannya.' };
}
/**
 * Garis cetak berbentuk tanda terima (jenis tt* — struk-model stModelTandaTerima): printer gaya gambar & dialog cetak menggambarnya berlogo (seperti slip titipan,
 * titipan-panel cetak); printer gaya teks mencetak baris-barisnya. kop = setelan struk; dicetak = { tanggal, jam, oleh }.
 */
export function pwGarisCetak(p, kop, dicetak) {
  const K = kop || {}; const C = dicetak || {}; const g = []; const brs = (kiri, kanan, o) => g.push(Object.assign({ kiri: String(kiri || ''), kanan: String(kanan || '') }, o || {}));
  if (K.nama) brs(String(K.nama).toUpperCase(), '', { tebal: true, tengah: true, jenis: 'ttKop' }); if (K.alamat) brs(K.alamat, '', { tengah: true, jenis: 'ttAlamat' });
  if (K.telp) brs('Telp ' + K.telp, '', { tengah: true, jenis: 'ttTelp', nilai: String(K.telp) });
  g.push({ garis: true }); brs('PENAWARAN HARGA', '', { tebal: true, tengah: true, jenis: 'ttJudul' }); brs('No. ' + p.nomor, '', { tengah: true, jenis: 'ttNo', nilai: String(p.nomor) });
  g.push({ garis: true });
  brs('Tanggal: ' + tanggalPendek(p.tanggal), '', { jenis: 'ttDatang', nilai: tanggalPendek(p.tanggal), label: 'Tanggal' });
  brs('Untuk: ' + ntTampil(p.namaPelanggan), '', { tebal: true, jenis: 'ttDari', nilai: ntTampil(String(p.namaPelanggan || '')), label: 'Untuk' });
  const R = pwRencana(p);
  g.push({ garis: true });
  pwBarisSah(p.baris).forEach((b) => { const nama = pwNamaBaris(b); const rinci = pwJumlahBaris(b) + ' × ' + RP(b.hargaSatuan);
    brs(nama, rinci + ' = ' + RP(b.subtotal), { jenis: 'ttBarang', nilai: { nama, rinci, kg: RP(b.subtotal) } }); });
  g.push({ garis: true });
  brs('TOTAL', RP(p.total), { tebal: true, jenis: 'ttNilai', label: 'Total' });
  brs('Berlaku sampai', tanggalPendek(p.berlakuSampai), { tebal: true, jenis: 'ttBayar' });
  if (R.tk) brs('Rencana kirim', tanggalPendek(R.tk), { jenis: 'ttBayar' });
  if (R.po) brs('No. PO', R.po, { jenis: 'ttBayar' });
  if (p.tingkat && p.tingkat.nama) brs('Harga', String(p.tingkat.nama), { jenis: 'ttBayar' });
  if (p.catatan) brs('Catatan: ' + p.catatan, '', { jenis: 'ttBayarKet' });
  brs('Harga berlaku sampai tanggal di atas. Hubungi kami untuk memesan.', '', { jenis: 'ttBayarKet' });
  if (C.tanggal) brs('Dicetak ' + tanggalPendek(C.tanggal) + (C.jam ? ' ' + C.jam : '') + (C.oleh ? ', ' + C.oleh : ''), '', { jenis: 'ttKeadaan' });
  g.push({ garis: true });
  brs('Hormat kami,', 'Pelanggan,', { jenis: 'ttTtd' }); brs('', '', { jenis: 'ttRuang' }); brs('', '', { jenis: 'ttRuang' }); brs('(............)', '(............)', { jenis: 'ttRuang' });
  g.push({ garis: true }); brs('Terima kasih.', '', { tengah: true, jenis: 'ttKaki' });
  return g;
}
/** Teks polos untuk printer gaya teks / Bluetooth (baris "label  nilai" = dua spasi pemisah, seperti slip titipan). */
export function pwTeksCetak(p, kop, dicetak) {
  const K = kop || {}; const C = dicetak || {}; const g = [];
  g.push('PENAWARAN HARGA'); if (K.nama) g.push(String(K.nama).toUpperCase()); g.push('');
  const R = pwRencana(p);
  g.push('No.  ' + p.nomor); g.push('Tanggal  ' + tanggalPendek(p.tanggal)); g.push('Untuk  ' + ntTampil(p.namaPelanggan)); if (R.po) g.push('No. PO  ' + R.po); g.push('');
  pwBarisSah(p.baris).forEach((b) => { g.push(pwNamaBaris(b)); g.push('  ' + pwJumlahBaris(b) + ' x ' + RP(b.hargaSatuan) + '  ' + RP(b.subtotal)); });
  g.push(''); g.push('TOTAL  ' + RP(p.total)); g.push('Berlaku sampai  ' + tanggalPendek(p.berlakuSampai)); if (R.tk) g.push('Rencana kirim  ' + tanggalPendek(R.tk));
  if (p.catatan) g.push('Catatan: ' + p.catatan);
  if (C.tanggal) g.push('Dicetak ' + tanggalPendek(C.tanggal) + (C.jam ? ' ' + C.jam : '') + (C.oleh ? ', ' + C.oleh : ''));
  return g.join('\n');
}

// ---------- jadi pesanan ----------
/** Awalan catatan pesanan dari penawaran: "Harga sesuai penawaran No. … (total …)" (pwDrafPesanan; dibuang dari catatan jadwal rutin — pwCatatanJadwal). */
const pwAwalanCatatan = (p) => 'Harga sesuai penawaran No. ' + p.nomor + ' (total ' + RP(p.total) + ')';
/** Draf form pesanan dari satu penawaran → { draf } atau { tolak }. Harga penawaran ditulis di catatan pesanan (nota tetap memakai harga saat dicatat). */
export function pwDrafPesanan(p) {
  if (!p) return { tolak: 'Penawaran tidak ditemukan' };
  const st = PW_STATUS[p.status] ? p.status : 'dibuat';
  if (PW_BISA_PESANAN.indexOf(st) < 0) return { tolak: 'Penawaran ' + (p.nomor || '') + ' sudah ' + PW_STATUS[st] + ' — tidak bisa dijadikan pesanan lagi' };
  const d = poDrafBaru(ntTampil(p.namaPelanggan), p.alamat);   // B2: form menyebut nama tampil; poSusunPesanan menulisnya atas nama tercatat (ntSimpan)
  const catatan = (pwAwalanCatatan(p) + (p.catatan ? ' · ' + p.catatan : '')).slice(0, PO_CATATAN_MAKS);
  const R = pwRencana(p);
  return { draf: Object.assign(d, { baris: poBarisSah(p.baris).slice(0, PO_MAKS_BARIS), catatan, dariPenawaran: String(p.id), tanggalKirim: R.tk, noPO: R.po }) };
}
/**
 * tinjauan B16: catatan penawaran yang BELUM ada utuh di catatan form pesanan (catatan pesanan paling panjang PO_CATATAN_MAKS dan awalan "Harga sesuai
 * penawaran No. … (total …)" ikut memakan tempat — catatan penawaran yang panjang terpotong), atau '' (sudah utuh / bukan dari penawaran). Layar menyebutnya
 * supaya tidak terpotong diam-diam.
 */
export function pwCatatanTakMuat(d) {
  const p = d && d.dariPenawaran ? pwAmbil(d.dariPenawaran) : null; const c = p ? pwTeks(p.catatan, PW_CATATAN_MAKS) : '';
  return c && String(d.catatan || '').indexOf(c) < 0 ? c : '';
}
/**
 * B16-4 (betulkan): catatan jadwal rutin yang dipasang dari form pesanan-dari-penawaran, TANPA awalan "Harga sesuai penawaran No. … (total …)" — awalan
 * itu hanya untuk pesanan pertama. Jadwal berulang lama sesudah masa berlaku penawaran lewat, dan nota tiap kiriman memakai harga saat dicatat.
 * Sisa catatan (catatan penawaran, ketikan owner) tetap; catatan yang tidak memuat awalan itu dikembalikan apa adanya.
 */
export function pwCatatanJadwal(catatan, p) {
  const c = String(catatan || ''); const aw = p ? pwAwalanCatatan(p) : ''; const i = aw ? c.indexOf(aw) : -1; if (i < 0) return c;
  return (c.slice(0, i) + ' · ' + c.slice(i + aw.length)).split(' · ').map((x) => x.trim()).filter(Boolean).join(' · ');
}
/**
 * Pesanan dari penawaran: r = hasil poSusunPesanan(draf, …) (draf dari pwDrafPesanan, boleh diubah dulu). Penawarannya ditandai JADI PESANAN (+ pesananId)
 * di KIRIMAN YANG SAMA. Draf tanpa dariPenawaran → r apa adanya. opsi.owner = akun yang masuk owner (penawaran owner saja). → r baru atau { tolak }.
 */
export function pwSimpanPesanan(r, draf, w, opsi) {
  const d = draf || {}; if (!r || r.tolak || !d.dariPenawaran) return r;
  if (!(opsi && opsi.owner)) return { tolak: 'Penawaran hanya diurus owner — pesanan ini tidak bisa diikat ke penawarannya dari akun ini' };
  if (d.id) return { tolak: 'Penawaran hanya dijadikan pesanan BARU' };
  const p = pwAmbil(d.dariPenawaran); if (!p) return { tolak: 'Penawarannya tidak ditemukan — tutup form lalu buka lagi dari kartu penawaran' };
  const st = PW_STATUS[p.status] ? p.status : 'dibuat';
  if (PW_BISA_PESANAN.indexOf(st) < 0) return { tolak: 'Penawaran ' + p.nomor + ' sudah ' + PW_STATUS[st] + ' — tidak bisa dijadikan pesanan lagi' };
  const ps = r.pesanan || ((r.dokumen || []).find((x) => x.koleksi === 'pesanan') || {}).data; if (!ps || !ps.id) return { tolak: 'Pesanan tidak tersusun' };
  const data = Object.assign({}, p, { status: 'jadiPesanan', pesananId: String(ps.id),
    riwayatStatus: (Array.isArray(p.riwayatStatus) ? p.riwayatStatus : []).concat([{ status: 'jadiPesanan', tanggal: w.tanggal, jam: w.jam, pesananId: String(ps.id) }]) });
  // B16-4 (betulkan): jadwal rutin dari form yang sama tidak membawa catatan harga penawaran (dulu ikut ke SETIAP pesanan dari jadwal itu)
  let jadwal = r.jadwal || null; let dokumen = r.dokumen || []; let kataJadwal = '';
  if (jadwal && pwCatatanJadwal(jadwal.catatan, p) !== String(jadwal.catatan || '')) {
    const jb = Object.assign({}, jadwal, { catatan: pwCatatanJadwal(jadwal.catatan, p) });
    dokumen = dokumen.map((x) => (x.koleksi === PO_KOLEKSI_RUTIN && x.data && String(x.data.id) === String(jadwal.id) ? Object.assign({}, x, { data: jb }) : x)); jadwal = jb;
    kataJadwal = ' Jadwal rutinnya tidak membawa catatan harga penawaran — pesanan berikutnya memakai harga saat dicatat.';
  }
  const kata = String((r.patch && r.patch.kabar) || '') + ' Penawaran No. ' + p.nomor + ' ditandai JADI PESANAN.' + kataJadwal;
  return Object.assign({}, r, { dokumen: dokumen.concat([{ koleksi: PW_KOLEKSI, data }]), jadwal, penawaran: data, patch: Object.assign({}, r.patch || {}, { kabar: kata }) });
}

// ---------- rekap ----------
/**
 * Rekap penawaran bertanggal [dari, sampai] (iso, inklusif): jumlah per status (+ lewat masa berlaku, dihitung pada `sampai`), nilai, rasio jadi pesanan
 * (jadi pesanan ÷ semua kecuali batal), dan penawaran TERATAS per pelanggan (jumlah penawaran, lalu nilai yang jadi pesanan).
 */
export function pwRekap(dari, sampai) {
  const semua = (ambilPenawaran() || []).filter((p) => p && String(p.tanggal || '') >= String(dari) && String(p.tanggal || '') <= String(sampai));
  const per = {}; Object.keys(PW_STATUS).forEach((s) => { per[s] = 0; });
  let nilai = 0, nilaiJadi = 0, lewat = 0; const orang = {};
  semua.forEach((p) => {
    const st = PW_STATUS[p.status] ? p.status : 'dibuat'; per[st] += 1; const t = pwBulat(p.total); nilai += t; if (st === 'jadiPesanan') nilaiJadi += t;
    if (pwKeadaan(p, sampai).lewat) lewat += 1;
    const tc = ntSimpan(p.namaPelanggan); const k = kunciPelanggan(tc); if (!k) return;   // B2: satu orang = satu baris rekap, disebut nama tampilnya
    const o = orang[k] || (orang[k] = { kunci: k, nama: ntTampil(tc), n: 0, nilai: 0, nJadi: 0, nilaiJadi: 0 });
    o.n += 1; o.nilai += t; if (st === 'jadiPesanan') { o.nJadi += 1; o.nilaiJadi += t; }
  });
  const dasar = semua.length - per.batal;
  const teratas = Object.keys(orang).map((k) => orang[k]).sort((a, b) => b.n - a.n || b.nilaiJadi - a.nilaiJadi || a.nama.localeCompare(b.nama, 'id'));
  return { dari: String(dari), sampai: String(sampai), n: semua.length, per, lewat, nilai, nilaiJadi, rasio: dasar > 0 ? per.jadiPesanan / dasar : null, teratas };
}
/** Satu baris rekap untuk layar (kosong = tidak ada penawaran di rentang itu). */
export function pwKataRekap(R, hari) {
  if (!R || !R.n) return '';
  const tr = R.teratas.slice(0, 3).map((o) => o.nama + ' ' + o.n + (o.nJadi ? ' (' + o.nJadi + ' jadi pesanan ' + RP(o.nilaiJadi) + ')' : ''));
  return (hari || PW_REKAP_HARI) + ' hari: ' + R.n + ' penawaran ' + RP(R.nilai) + ' · ' + R.per.jadiPesanan + ' jadi pesanan' + (R.rasio !== null ? ' (' + Math.round(R.rasio * 100) + ' %)' : '')
    + (R.per.ditolak ? ' · ' + R.per.ditolak + ' ditolak' : '') + (R.lewat ? ' · ' + R.lewat + ' lewat masa berlaku' : '') + (tr.length ? ' · teratas: ' + tr.join(', ') : '');
}
