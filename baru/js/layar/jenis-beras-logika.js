// JENIS BERAS (putaran 25c, owner 27 Sep 2026: tampil di Harga + Stok + Jual) — setelan pindah dari sistem lama (simpanJenisBeras / ubahJenisBeras
// index.html). Dokumen SAMA: pengaturan/jenisBeras { id, peta: { <nama beras>: <jenis> }, diubahPada } + atribusi penulis pusat.
// Aturan membaca verbatim dari index.html (pindah_mesin.py): jenisUntukMerk = isi peta kalau ada (termasuk '' = sengaja dikosongkan), selain itu
// tebakan dari namanya (tebakJenisBeras); daftar nama = semuaMerkDikenal (stok karung, kemasan, katalog karung); pilihan = PILIHAN_JENIS_BERAS.
// Salah isi hanya menggeser pengelompokan — tidak ada angka uang, stok, atau harga yang berubah (docs/peta-pindahan-terakhir.md §3).
// Tanpa DOM; nama berawalan jb (bundel uji satu lingkup). Dijaga alat-uji/uji_setelan_jenis_beras.py.
import { jenisUntukMerk, PILIHAN_JENIS_BERAS } from '../mesin/pembantu.js';
import { ambilPetaJenisBeras, petaBukuWadah, petaUkuran, ingatStokKarung, ingatMerkDikenal } from '../data/toko.js';
// 3b (owner 8 Des 2026): nama yang dihapus permanen tidak ikut daftar Jenis beras
import { arPemeriksaHapus } from './arsip-logika.js';

export const JB_BELUM = 'Belum diisi jenisnya';   // sama dengan layar Stok sistem lama
export const jbJenisMerk = (merk) => jenisUntukMerk(merk);
/** Urutan jenis di semua layar: IR64 dulu, yang belum diisi paling belakang, sisanya abjad. */
export const jbUrutJenis = (a, b) => (a === JB_BELUM) - (b === JB_BELUM) || (b === 'IR64') - (a === 'IR64') || a.localeCompare(b);
// B1 (owner 8 Des 2026): tablet ikut mendengar pengaturan/jenisBeras (akses.js DOK_STAF, rules v29). Sebelum aturan server itu terbit pendengarnya DITOLAK
// (firebase.js menamainya 'pengaturan/jenisBeras' di daftar ditolak) dan semua nama jatuh ke JB_BELUM — rak Jual tidak boleh diam-diam berkata owner belum
// mengisi jenisnya. Kabar ini menyebut sebab yang sebenarnya; kosong bila dokumennya terbaca.
export const JB_PENDENGAR = 'pengaturan/jenisBeras';
export const jbKabarTerbaca = (ditolak) => ((ditolak || []).indexOf(JB_PENDENGAR) >= 0
  ? 'Jenis beras belum bisa dibaca perangkat ini: aturan server yang baru belum diterbitkan owner. Sementara rak dikelompokkan dari tebakan nama barangnya — sesudah owner menerbitkannya, tutup lalu buka lagi aplikasinya.'
  : '');
// B1 betulkan: penolakan pendengar jenis beras sudah disebut pita rak Jual di atas (bahasa toko) — pita merah umum & teks kepala Jual tidak lagi mengulangnya
// dengan bahasa mesin ("koleksi ditolak server: pengaturan/jenisBeras"). Penolakan lain tetap tampil apa adanya.
export const jbDitolakLain = (ditolak) => (ditolak || []).filter((n) => n !== JB_PENDENGAR);
export const jbGalatLain = (galat) => (String(galat || '').indexOf(JB_PENDENGAR + ':') === 0 ? '' : String(galat || ''));
export const JB_BATAS = 40;
const jbBersih = (v) => String(v === undefined || v === null ? '' : v).replace(/\s+/g, ' ').trim();

/** Pilihan jenis: tujuh bawaan sistem lama, lalu jenis lain yang pernah diketik owner (masih dipakai di peta). */
export function jbPilihan() {
  const lain = []; const peta = ambilPetaJenisBeras();
  Object.keys(peta).forEach((m) => { const j = jbBersih(peta[m]); if (j && PILIHAN_JENIS_BERAS.indexOf(j) < 0 && lain.indexOf(j) < 0) lain.push(j); });
  return PILIHAN_JENIS_BERAS.slice().concat(lain.sort((a, b) => a.localeCompare(b)));
}
/** Semua nama beras yang dikenal + jenisnya: asal = 'owner' (diisi), 'kosong' (sengaja dikosongkan), 'tebakan' (dari nama), '' (belum ada). */
export function jbDaftar() {
  const peta = ambilPetaJenisBeras(); const bw = petaBukuWadah(); const uk = petaUkuran(); const cekH = arPemeriksaHapus();
  // putaran 28: buku khusus (isi wadah, karung sisihan, kemasan adukan dibuka) & buku per ukuran ikut jenis induknya — tidak diatur sendiri di sini
  // 3b (owner 8 Des 2026): nama yang DIHAPUS PERMANEN dari daftar Arsip tidak ikut daftar (jenisnya tetap tersimpan — laporan lama per jenis sama)
  const baris = ingatMerkDikenal().filter((m) => !bw[m] && !uk[m] && !cekH(m)).map((m) => {
    const ada = Object.prototype.hasOwnProperty.call(peta, m); const jenis = jenisUntukMerk(m);
    return { merk: m, jenis, asal: ada ? (jenis ? 'owner' : 'kosong') : jenis ? 'tebakan' : '' };
  });
  return { baris, terisi: baris.filter((b) => b.jenis).length, total: baris.length };
}
/** Satu nama beras → satu jenis ('' = kosongkan: tidak masuk kelompok mana pun, menimpa tebakan). → { tolak } | { dokumen, patch }. */
export function susunJenisBeras(merk, jenis, w) {
  const m = String(merk || ''); const j = jbBersih(jenis);
  if (!m) return { tolak: 'Nama berasnya kosong' };
  if (ingatMerkDikenal().indexOf(m) < 0) return { tolak: m + ' tidak dikenal di stok maupun katalog — jenisnya diisi sesudah namanya muncul di Barang masuk, Adukan, atau Katalog' };
  if (j.length > JB_BATAS) return { tolak: 'Nama jenis paling panjang ' + JB_BATAS + ' huruf' };
  const peta = ambilPetaJenisBeras();
  if (Object.prototype.hasOwnProperty.call(peta, m) && String(peta[m]) === j) return { tolak: m + ' sudah ' + (j ? 'berjenis ' + j : 'dikosongkan') };
  peta[m] = j;
  return { dokumen: [{ koleksi: 'pengaturan', data: { id: 'jenisBeras', peta, diubahPada: w.kini } }],
    patch: { jbUbah: null, jbKetik: '', kabar: j ? m + ' → ' + j + '. Pengelompokan di Harga, Stok, dan Jual ikut berganti.' : m + ' dikosongkan — tidak masuk kelompok jenis mana pun.', kabarAwas: false } };
}
/** Stok › Gudang: total kg karung per jenis — urutan sistem lama (IR64 dulu, yang belum diisi paling bawah). Nama bersisa 0 tidak ikut. */
export function jbKelompokStok() {
  const stok = ingatStokKarung(); const per = {}; const bukuWadah = petaBukuWadah(); const ukuran = petaUkuran();
  // putaran 28: buku milik wadah ('Wadah <nama>' & 'Karung wadah <nama>') ikut jenis NAMA wadahnya (isinya beras jenis itu)
  Object.keys(stok).filter((m) => stok[m].sisaKg !== 0).forEach((m) => { const j = jenisUntukMerk(bukuWadah[m] ? bukuWadah[m].wadah : ukuran[m] ? ukuran[m].induk : m) || JB_BELUM; (per[j] = per[j] || []).push(m); });
  return Object.keys(per).sort(jbUrutJenis)
    .map((j) => ({ jenis: j, kg: per[j].reduce((x, m) => x + (stok[m].sisaKg || 0), 0), merk: per[j].slice().sort((a, b) => a.localeCompare(b)) }));
}
/** Nama beras sebuah chip Jual: karung/literan/repack = kunci (nama beras); kemasan = namaProduk (kunci "nama|ukuran", seperti index.html). */
export const jbMerkChip = (c) => (c && c.jalur === 'kemasan' ? String(c.kunci || '').split('|')[0] : String((c && (c.indukUkuran || c.kunci)) || ''));   // putaran 28: karung 25 kg ikut jenis induknya
export const jbJenisChip = (c) => jenisUntukMerk(jbMerkChip(c)) || JB_BELUM;
/** Jual: jenis yang ADA di satu jalur rak + banyaknya barang, urutan sama dengan Stok. */
export function jbJenisRak(daftar) {
  const n = {}; (daftar || []).forEach((c) => { const j = jbJenisChip(c); n[j] = (n[j] || 0) + 1; });
  return Object.keys(n).sort(jbUrutJenis).map((j) => ({ jenis: j, n: n[j] }));
}
/** Jual: saring satu jalur rak ke satu jenis ('' = semua). Urutan rak (per ukuran, termurah dulu — desain Jual yang dikunci) TIDAK diubah. */
export function jbSaringRak(daftar, jenis) { return !jenis ? (daftar || []) : (daftar || []).filter((c) => jbJenisChip(c) === jenis); }
