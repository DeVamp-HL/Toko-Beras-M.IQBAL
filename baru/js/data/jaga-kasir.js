// SIAPA YANG JAGA DI HP KASIR DARURAT (owner 18 Des 2026, "pisahkan kasir per orang" — pilihan "PIN per orang yang sudah ada" + "nama di nota + hitung
// saat tutup"). Sebelumnya karcis HP kasir darurat ditulis "(darurat tanpa nama)" (KD-8) dan nota yang dirinci di Mac tercatat "Owner" → selisih laci
// tidak bisa dilacak per orang. Daftar orang + PIN-nya SUDAH ada untuk tablet (aturanToko/peran.operator, tablet-logika.js); HP kasir (akun kasir@)
// tidak boleh membaca aturanToko, jadi perangkat owner MENERBITKAN salinan ringkasnya ke dokumen turunan ringkasanKasir/jaga (rules: owner tulis,
// kasir@ baca — blok ringkasanKasir/{id} yang sudah ada, TANPA ubahan rules). HP kasir memeriksa PIN di perangkat (PBKDF2 yang sama dengan tablet),
// lalu menulis nama orangnya di kolom `oleh` & `operator` karcis (keduanya sudah diizinkan kasirBuatJual rules v29). Rincian karcis di Mac membawa
// `operator` ke nota rinciannya (karcis-logika.js), jadi penjual tetap terbaca walau yang merinci owner.
// PIN = siapa yang mencatat, BUKAN pengaman data (sama dengan tablet): sandi akun kasir@ yang menjaga data. Garam & turunan PBKDF2 ikut terkirim ke
// akun kasir@ — sama terbukanya dengan akun tablet yang sudah membaca aturanToko/peran.
// Logika TANPA DOM & tanpa Firebase — dijaga alat-uji/uji_jaga_kasir.py. Modul DAUN (hanya toko.js): firebase.js memakainya, jadi tidak boleh menarik
// rantai layar (tablet-logika → sistem-logika). Bacaan daftar orang = tbDaftar (tablet-logika.js): nama dirapikan, aktif kecuali false, iterasi bawaan 100000.
import { cacheMentah } from './toko.js';

const jkTeks = (v) => String(v === undefined || v === null ? '' : v).trim();
/** Peta orang dari aturanToko/peran.operator (cache), atau peta yang diberikan. */
function jkPeta(peta) {
  if (peta !== undefined) return peta || {};
  const d = cacheMentah('aturan').find((x) => String(x.id) === 'peran'); return (d && d.operator) || {};
}

export const JK_KOLEKSI = 'ringkasanKasir';
export const JK_ID = 'jaga';

/** Isi dokumen jaga dari peta orang (aturanToko/peran.operator; undefined = dari cache). Hanya orang AKTIF yang PIN-nya sudah diatur; urut nama. Tanpa jam perangkat (isi murni
 *  dari data — dua perangkat owner menyusun isi yang sama, tidak saling timpa). */
export function jkIsi(peta) {
  const P = jkPeta(peta);
  return { orang: Object.keys(P).map((id) => { const o = P[id] || {}; return { id, nama: jkTeks(o.nama), aktif: o.aktif !== false, garam: jkTeks(o.garam), acak: jkTeks(o.acak), iterasi: Number(o.iterasi) || 100000 }; })
    .filter((o) => o.nama).sort((a, b) => a.nama.localeCompare(b.nama, 'id'))
    .filter((o) => o.aktif && o.garam && /^[0-9a-f]{64}$/.test(o.acak))
    .map((o) => ({ id: String(o.id), nama: o.nama, garam: o.garam, acak: o.acak, iterasi: o.iterasi })) };
}
/** Dokumen yang ditulis: kunci & urutan tetap. */
export function jkDokumen(isi, kini) { return { id: JK_ID, diperbaruiPada: String(kini || ''), orang: (isi && isi.orang) || [] }; }
/** Bentuk baku pembanding isi (bukan umur). */
export function jkKanon(x) {
  const o = ((x && x.orang) || []).map((p) => ({ id: String((p && p.id) || ''), nama: String((p && p.nama) || ''), garam: String((p && p.garam) || ''), acak: String((p && p.acak) || ''), iterasi: Number(p && p.iterasi) || 0 }));
  return JSON.stringify(o);
}
/** true = isi sekarang belum sampai ke server · false = sama · null = belum bisa tahu. serverAda: null = dokumen server belum terbaca. */
export function jkTertinggal(isi, serverAda, serverDok) {
  if (!isi || serverAda === null || serverAda === undefined) return null;
  if (!serverAda) return isi.orang.length > 0;   // belum pernah terbit & tidak ada orang = tidak perlu menulis dokumen kosong
  return jkKanon(isi) !== jkKanon(serverDok);
}
// Nama penjaga sebuah nota dibaca laci-logika.js lhPenjaga (selisih laci per penjaga).
