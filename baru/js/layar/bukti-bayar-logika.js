// BUKTI BAYAR BON & STRUK SISA BON (owner 16 Des 2026 — "bayar bon yang rapi"). Logika TANPA DOM, nama berawalan bkt. Dijaga alat-uji/uji_bayar_bon.py.
//
// Owner: "riwayat BON, cetak bon, sisa bon saat cicil / lunas di kertas struk (ringkas), rincian lewat tautan". Kertasnya sengaja pendek: siapa, berapa
// dibayar, untuk nota mana, sisa bon sesudahnya, nota yang masih terbuka (paling banyak BKT_NOTA_MAKS baris), siapa yang menerima. Rincian & riwayat
// lengkap ada di halaman cek bon (QR di bawah struk = tautan bonPublik orang itu — bon-publik-logika).
// Angka di sini BUKAN hitungan baru: semuanya dari `bukti` susunBayarBon (bon-logika) — yang menutup ke mesin lewat bnCocok / pnNota.
// Baris tanpa `jenis` → printer memakai gaya polos (struk-kanvas gambarPolos): kop besar, DIBAYAR & SISA BON besar di antara dua garis.
import { RP } from '../inti/format.js';
import { bnHariTgl } from './bon-logika.js';
import { ntTampil } from './nama-tampil-logika.js';

/** Nota terbuka yang ditulis satu per satu di kertas; sisanya dijumlah satu baris ("+ N nota lain"). */
export const BKT_NOTA_MAKS = 6;
const bktJam = (j) => String(j || '').slice(0, 5).replace(':', '.');
const bktTahun = (iso) => String(iso || '').slice(0, 4);
/** 'Rab 16 Des 2026' */
const bktTgl = (iso) => bnHariTgl(iso) + (bktTahun(iso) ? ' ' + bktTahun(iso) : '');

function bktKepala(g, atur, judul) {
  const A = atur || {}; const kop = A.kop || {}; const T = (kiri, tebal) => g.push({ kiri: String(kiri), kanan: '', tebal: !!tebal, tengah: true });
  T(String(kop.nama || 'TOKO BERAS M.IQBAL').trim() || 'TOKO BERAS M.IQBAL', true); if (String(kop.alamat || '').trim()) T(String(kop.alamat).trim()); if (String(kop.telp || '').trim()) T('Telp ' + String(kop.telp).trim());
  g.push({ garis: true }); T(judul, true);
}
function bktNotaSisa(g, sisaNota, th) {
  const N = (sisaNota || []).filter((x) => x && x.sisa > 0); if (!N.length) return;
  g.push({ garis: true }); g.push({ kiri: 'Nota yang belum lunas:', kanan: '', tebal: false, tengah: false });
  N.slice(0, BKT_NOTA_MAKS).forEach((x) => g.push({ kiri: '  ' + bnHariTgl(x.tanggal, th), kanan: RP(x.sisa), tebal: false, tengah: false }));
  if (N.length > BKT_NOTA_MAKS) g.push({ kiri: '  + ' + (N.length - BKT_NOTA_MAKS) + ' nota lain', kanan: RP(N.slice(BKT_NOTA_MAKS).reduce((a, x) => a + x.sisa, 0)), tebal: false, tengah: false });
}
function bktKaki(g, atur, opsi) {
  const A = atur || {}; const O = opsi || {};
  if ((!A.sertakan || A.sertakan.kaki !== false) && String(A.kaki || '').trim()) g.push({ kiri: String(A.kaki).trim(), kanan: '', tebal: false, tengah: true });
  if (O.qr) g.push({ kiri: 'Scan QR di bawah: rincian & riwayat bon', kanan: '', tebal: false, tengah: true });   // baris TERAKHIR — QR dicetak printer tepat di bawahnya
}
/**
 * Baris struk BUKTI BAYAR BON. bukti = susunBayarBon(...).bukti; atur = stAtur() (kop, kaki); opsi = { penerima: nama akun yang mencatat, qr: true bila
 * struk ini diberi QR cek bon }. Catatan susulan menulis DUA tanggal: hari uang diterima dan hari dicatat — supaya kertasnya tidak bohong soal kapan.
 */
export function bktGaris(bukti, atur, opsi) {
  const b = bukti || {}; const O = opsi || {}; const g = []; const th = bktTahun(b.dicatatTanggal || b.tanggal);
  const B = (kiri, kanan, tebal) => g.push({ kiri: String(kiri), kanan: String(kanan || ''), tebal: !!tebal, tengah: false }); const T = (kiri, tebal) => g.push({ kiri: String(kiri), kanan: '', tebal: !!tebal, tengah: true });
  bktKepala(g, atur, 'BUKTI BAYAR BON');
  if (b.susulan) { T('Uang diterima ' + bktTgl(b.tanggal)); T('dicatat ' + bktTgl(b.dicatatTanggal) + (b.dicatatJam ? ' · ' + bktJam(b.dicatatJam) : '')); }
  else T(bktTgl(b.tanggal) + (b.dicatatJam ? ' · ' + bktJam(b.dicatatJam) : ''));
  B('Atas nama', ntTampil(b.nama));
  g.push({ garis: true });
  (b.kena || []).forEach((k) => B('Nota ' + bnHariTgl(k.tanggal, th) + (k.sisaBaru <= 0 ? ' · lunas' : ' · cicil'), RP(k.bayar)));
  B('DIBAYAR ' + String(b.cara || 'Tunai').toUpperCase(), RP(b.nominal), true);
  B('Bon sebelum bayar', RP(b.sisaSebelum));
  if (b.sisaBaru > 0) B('SISA BON', RP(b.sisaBaru), true); else T('LUNAS — tidak ada bon lagi', true);
  bktNotaSisa(g, b.sisaNota, th);
  g.push({ garis: true });
  if (b.dibawaOleh) B('Dibawa oleh', b.dibawaOleh);
  if (O.penerima) B('Diterima oleh', O.penerima);
  bktKaki(g, atur, O);
  return g;
}
/**
 * Baris struk SISA BON (tanpa pembayaran) — "cetak bon": nama, sisa, nota yang masih terbuka. rekap = { nama, sisa, nota: [{ tanggal, sisa }] } (bnRekap);
 * w = { tanggal, jam } saat dicetak.
 */
export function bktGarisSisa(rekap, atur, w, opsi) {
  const r = rekap || {}; const g = []; const th = bktTahun(w && w.tanggal);
  bktKepala(g, atur, 'SISA BON');
  g.push({ kiri: 'per ' + bktTgl(w && w.tanggal) + (w && w.jam ? ' · ' + bktJam(w.jam) : ''), kanan: '', tebal: false, tengah: true });
  g.push({ kiri: 'Atas nama', kanan: ntTampil(r.nama), tebal: false, tengah: false });
  g.push({ garis: true });
  if (r.sisa > 0) g.push({ kiri: 'SISA BON', kanan: RP(r.sisa), tebal: true, tengah: false }); else g.push({ kiri: 'LUNAS — tidak ada bon', kanan: '', tebal: true, tengah: true });
  bktNotaSisa(g, r.nota, th);
  g.push({ garis: true });
  bktKaki(g, atur, opsi);
  return g;
}
/** Baris struk → teks selebar `lebar` huruf (dialog cetak peramban & salin). Garis pemisah = '-' selebar kertas; baris kiri-kanan dirapatkan ke dua tepi. */
export function bktTeks(garis, lebar) {
  const L = Number(lebar) || 32; const out = [];
  // baris yang lebih panjang dari kertas dipatah di SPASI (bukan di tengah kata oleh printer); kata yang lebih panjang dari kertas dipotong
  const patah = (t) => { const b = []; let kini = ''; String(t).split(' ').forEach((k) => { while (k.length > L) { if (kini) { b.push(kini); kini = ''; } b.push(k.slice(0, L)); k = k.slice(L); }
    if (!kini) kini = k; else if ((kini + ' ' + k).length <= L) kini += ' ' + k; else { b.push(kini); kini = k; } }); if (kini || !b.length) b.push(kini); return b; };
  const satu = (t, tengah) => patah(t).forEach((k) => out.push(tengah && k.length < L ? ' '.repeat(Math.floor((L - k.length) / 2)) + k : k));
  (garis || []).forEach((x) => {
    if (!x) return; if (x.garis) { out.push('-'.repeat(L)); return; }
    const kiri = String(x.kiri || ''); const kanan = String(x.kanan || '');
    if (!kanan) { satu(kiri, x.tengah); return; }
    const sela = L - kiri.length - kanan.length;
    if (sela > 0) out.push(kiri + ' '.repeat(sela) + kanan); else { satu(kiri, false); out.push(' '.repeat(Math.max(0, L - kanan.length)) + kanan.slice(0, L)); }
  });
  return out.join('\n');
}
/** Pesan WhatsApp bukti bayar (dikirim ke pelanggan dari tombol di pita bukti): ringkas, dengan tautan cek bon bila ada. */
export function bktPesanWa(bukti, tautan) {
  const b = bukti || {}; const baris = ['*TOKO BERAS M.IQBAL*', 'Bukti bayar bon a.n. ' + ntTampil(b.nama), b.susulan ? 'Uang diterima ' + bktTgl(b.tanggal) + ' (dicatat ' + bktTgl(b.dicatatTanggal) + ')' : bktTgl(b.tanggal), '',
    'Dibayar (' + String(b.cara || 'Tunai') + '): ' + RP(b.nominal), b.sisaBaru > 0 ? 'Sisa bon: ' + RP(b.sisaBaru) : 'LUNAS — tidak ada bon lagi'];
  if (tautan) baris.push('', 'Rincian & riwayat bon:', tautan);
  return baris.join('\n');
}
