// B2 (owner 8 Des 2026): GANTI NAMA PELANGGAN = nama TAMPIL saja. Logika tanpa DOM, nama berawalan nt (bundel uji satu lingkup).
// Dijaga alat-uji/uji_ganti_nama_pelanggan.py.
//
// Orang = kunci nama di catatan (kunciPelanggan). Mengganti nama TIDAK menulis ulang nota, bon, pesanan, atau kartu lama: kuncinya tetap, semua catatan lama
// DIBACA atas nama baru. Nama tampil disimpan di kartu orang itu — pelangganCatatan { id = kunci lama, nama = nama yang tercatat, namaTampil } — dokumen yang
// sudah dibaca semua perangkat (tablet ikut) dan diubah owner saja (rules: update pelangganCatatan = owner; tidak ada rules baru).
//  · ntTampil(nama)  → nama yang DITAMPILKAN untuk nama tercatat (layar, struk, buku bon, halaman cek bon, laporan).
//  · ntSimpan(nama)  → nama yang DITULIS ke catatan baru untuk nama yang diketik / dipilih: nama tampil → nama tercatatnya, supaya orangnya tidak terbelah
//                      (bon baru masuk ke buku bon yang sama).
// Nama tampil tidak boleh sama dengan nama orang lain (pelanggan-logika susunGantiNama menolak dan menyarankan SATUKAN).
import { kunciPelanggan } from '../mesin/pembantu.js';
import { ambilPelangganCatatan, ingatPerVersi } from '../data/toko.js';

export const NT_BATAS = 40;
export const ntBersih = (v) => String(v === undefined || v === null ? '' : v).replace(/\s+/g, ' ').trim();
/** { tampil: kunci tercatat → nama tampil, simpan: kunci nama tampil → nama tercatat } dari kartu yang punya namaTampil. */
export function ntPeta() {
  return ingatPerVersi('ntPeta', () => {
    const tampil = {}; const simpan = {};
    (ambilPelangganCatatan() || []).forEach((c) => { const t = ntBersih(c && c.namaTampil); if (!t) return; const tercatat = ntBersih(c.nama || c.id); const k = kunciPelanggan(tercatat); if (!k) return;
      tampil[k] = t; simpan[kunciPelanggan(t)] = tercatat; });
    return { tampil, simpan };
  });
}
/** Nama yang ditampilkan untuk nama tercatat. Tanpa nama tampil = nama itu sendiri (apa adanya). */
export function ntTampil(nama) { const t = ntPeta().tampil[kunciPelanggan(nama)]; return t || (nama === undefined || nama === null ? '' : String(nama)); }
/** Nama yang ditulis ke catatan baru untuk nama yang diketik / dipilih. Nama tampil → nama tercatatnya; nama lain apa adanya (dirapikan spasinya). */
export function ntSimpan(nama) { const n = ntBersih(nama); const s = n ? ntPeta().simpan[kunciPelanggan(n)] : ''; return s || n; }
/** Apakah nama tercatat ini punya nama tampil (sudah diganti)? */
export const ntDiganti = (nama) => !!ntPeta().tampil[kunciPelanggan(nama)];
/** Cocok untuk pencarian: teks dicari di nama tampil MAUPUN nama tercatat. */
export function ntCocok(nama, cari) { const c = kunciPelanggan(cari); if (!c) return true; return kunciPelanggan(nama).indexOf(c) >= 0 || kunciPelanggan(ntTampil(nama)).indexOf(c) >= 0; }
