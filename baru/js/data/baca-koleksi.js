// PEMBACA KABAR KOLEKSI (mulus Android paket 4, kartu Kelancaran CPad 25 Des 2026: 995 "macet" sehari, skrip 96%).
// Penyebab terukur: pendengar Firestore memakai includeMetadataChanges, jadi SATU catatan = 2–3 kabar (ditulis di perangkat, diakui server, salinan perangkat →
// jawaban server). Tiap kabar dulu membaca ulang SELURUH koleksi (penjualan 14.200 baris) dan membuang semua ingatan hitungan — walau isinya sama persis.
// Di sini: hanya dokumen yang disebut berubah yang dibaca, dan pemanggil diberi tahu apakah ISI koleksinya benar-benar berubah. Kabar yang cuma mengubah tanda
// (menunggu server / masih salinan perangkat, atau cap jam server) = berubah: false → memori & layar tidak dihitung ulang.
// Tanpa DOM & tanpa impor Firebase: snapshot datang dari pemanggil (firebase.js), diuji dengan snapshot tiruan (alat-uji/uji_mulus_android_4.py).
import { hbKupas, hbSidik } from './hemat-baca.js';

const urutId = (a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
/**
 * Pembaca untuk SATU pendengar (pendengar baru = pembaca baru). tandaTunda(id, isi) = baris antrean untuk dokumen yang belum diakui server.
 * baca(snap) → { berubah, daftar (isi semua dokumen, urutan snapshot; null bila tidak berubah), cap ({ id: jam server ms }), tunda ([baris antrean], urut id) }.
 * Kabar pertama selalu berubah: true (koleksi yang kosong pun perlu dikabarkan siap). Dokumen yang isinya tidak berubah TETAP objek yang sama.
 */
export function pembacaKoleksi(tandaTunda) {
  let isi = null; const cap = {}; const tunda = new Map();
  const catat = (d) => {   // baca satu dokumen → isi bersih (tanpa cap jam server) + tandanya
    const id = d.id; const x = d.data(); cap[id] = hbKupas(x);
    if (d.metadata && d.metadata.hasPendingWrites) tunda.set(id, tandaTunda(id, x)); else tunda.delete(id);
    return x;
  };
  const penuh = (snap) => { isi = new Map(); Object.keys(cap).forEach((k) => { delete cap[k]; }); tunda.clear(); snap.forEach((d) => { isi.set(d.id, catat(d)); }); };
  return function baca(snap) {
    let berubah = false;
    if (!isi) { penuh(snap); berubah = true; }
    else {
      snap.docChanges({ includeMetadataChanges: true }).forEach((c) => {
        const id = c.doc.id;
        if (c.type === 'removed') { if (isi.delete(id)) berubah = true; delete cap[id]; tunda.delete(id); return; }
        const x = catat(c.doc); const lama = isi.get(id);
        if (lama !== undefined && hbSidik(lama) === hbSidik(x)) return;   // cuma tanda / cap jam server yang berubah
        isi.set(id, x); berubah = true;
      });
      // penjaga: catatan perubahan tidak cocok dengan isi snapshot → baca ulang seluruhnya (lebih lambat, tidak pernah salah)
      if (isi.size !== snap.size) { penuh(snap); berubah = true; }
    }
    let daftar = null;
    if (berubah) { daftar = []; let bolong = false; snap.forEach((d) => { if (!isi.has(d.id)) bolong = true; daftar.push(isi.get(d.id)); });
      if (bolong) { penuh(snap); daftar = Array.from(isi.values()); } }
    return { berubah, daftar, cap, tunda: Array.from(tunda.values()).sort(urutId) };
  };
}
