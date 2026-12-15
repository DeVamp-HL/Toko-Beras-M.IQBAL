// Pemformat angka & tanggal — satu tempat, dipakai semua layar. Bahasa toko: "Rp", "rb", "jt", "kg", "L".
export const RP = (n) => (n < 0 ? '−' : '') + 'Rp' + Math.round(Math.abs(n || 0)).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
export const ANGKA = (n) => String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
export const KG = (n) => (Math.round((n || 0) * 100) / 100).toString().replace('.', ',') + ' kg';
/** Angka ketikan toko → Number; kosong / rusak = NaN. "13.200" = 13200 (titik ribuan hanya bila polanya persis kelompok tiga digit), "76,6" & "76.6" = 76,6.
 *  SCM-11: satu pembaca untuk Barang masuk, Pembelian, HPP, Adukan & Belanja. Deklarasi fungsi (bukan const) supaya terangkat di bundel uji jsc. */
export function angkaTokoKetik(v) { const t = String(v === undefined || v === null ? '' : v).trim(); if (!t) return NaN;
  const n = Number(t.indexOf(',') >= 0 ? t.replace(/\./g, '').replace(',', '.') : /^-?\d{1,3}(\.\d{3})+$/.test(t) ? t.replace(/\./g, '') : t); return isFinite(n) ? n : NaN; }
/** Geser kunci bulan 'YYYY-MM' sebanyak n bulan (boleh negatif). DB-13: satu rumus untuk 14 modul (dulu tiap modul punya salinan sendiri).
 *  Deklarasi fungsi supaya terangkat di bundel uji jsc. */
export function geserBulan(key, n) { const i = Number(String(key).slice(0, 4)) * 12 + Number(String(key).slice(5, 7)) - 1 + n; return Math.floor(i / 12) + '-' + String(((i % 12) + 12) % 12 + 1).padStart(2, '0'); }
export const DESIMAL = (n) => (Math.round((n || 0) * 100) / 100).toString().replace('.', ',');
/** KELEBIHAN BAYAR PELANGGAN (audit 39b no. 4) — sisa mesin beku hitungPiutang boleh NEGATIF (pembayaran melebihi sisa, mis. HP kasir yang katalognya
 * basi). Dulu semua pembaca menyaring sisa > 0 / menjepit 0: nama bercap "lunas", hilang dari papan/katalog/Perlu perhatian, neraca turun hanya sebesar
 * sisa (kekayaan naik palsu) — penjaga yang diam. Aturannya SATU di sini (berkas ini ikut di semua bundel uji): ambang −0,5 = tekor pemasok (beku.js);
 * kata sama dengan sisi pemasok/owner. "titipan" sudah berarti lain (titipan tablet, urusan titipan) — jangan dipakai. Fungsi murni: pemanggil memberi
 * hasil hitungPiutang(sampai). Mesin & total uang TIDAK diubah. */
export const LEBIH_AMBANG = -0.5;
/** Sisa di bawah nol dipecah DUA bagian yang artinya beda (tinjauan no. 4 · B1): `uang` = pembayaran melebihi SEMUA bon (uang pelanggan sungguhan —
 * kekayaan neraca naik sebesar ini) · `hapus` = sisanya: hapus buku yang ternyata dibayar juga (BUKAN uang pelanggan; hapus bukunya yang perlu dibalik —
 * jangan dikembalikan). d = baris hitungPiutang / semuaBon: total = kredit + saldoAwal, bayar, dihapus, retur, sisa.
 * Audit 39b no. 37: barang yang diretur dari nota bon (retur) mengurangi yang ditagih — pembayaran melebihi bon SESUDAH retur = uang pelanggan juga. */
export function pecahLebih(d) {
  const lebih = d && d.sisa < LEBIH_AMBANG ? -d.sisa : 0; if (!lebih) return { lebih: 0, uang: 0, hapus: 0 };
  const uang = Math.min(lebih, Math.max(0, (Number(d.bayar) || 0) - ((Number(d.total) || 0) - (Number(d.retur) || 0)))); return { lebih, uang, hapus: lebih - uang };
}
/** Kalimat per orang: p = pecahLebih(…) (atau { uang, hapus }). */
export function kalimatLebih(p) {
  const u = p.uang > 0.5 ? 'kelebihan bayar ' + RP(p.uang) + ' — uang pelanggan dipegang toko' : '';
  const x = p.hapus > 0.5 ? RP(p.hapus) + ' dibayar padahal sudah dihapus dari buku — hapus bukunya yang perlu dibalik, bukan uang pelanggan' : '';
  return u && x ? u + '; ' + x : u || x;
}
/** Label pendek (daftar nama, tombol, pilihan dokumen). */
export function ringkasLebih(p) { return [p.uang > 0.5 ? 'kelebihan bayar ' + RP(p.uang) : '', p.hapus > 0.5 ? 'hapus buku terbayar ' + RP(p.hapus) : ''].filter(Boolean).join(' · '); }
export function lebihBayarDari(piutang) {
  const orang = (piutang || []).filter((d) => d && d.sisa < LEBIH_AMBANG).map((d) => Object.assign({ kunci: d.kunci, nama: d.nama }, pecahLebih(d)))
    .sort((a, b) => b.lebih - a.lebih || String(a.nama).localeCompare(String(b.nama)));
  const bagian = (k) => { const o = orang.filter((x) => x[k] > 0.5); return { n: o.length, jumlah: o.reduce((a, x) => a + x[k], 0), nama: o.map((x) => x.nama) }; };
  return { orang, n: orang.length, jumlah: orang.reduce((a, x) => a + x.lebih, 0), uang: bagian('uang'), hapus: bagian('hapus') };
}
/**
 * Paket 8 Des (owner 5 Des 2026, bagian A): BONUS BEBAS 1, 2, 3, … — kemasan (unit), literan (liter), karung (karung ATAU liter). Satu rumus untuk baris keranjang
 * dan baris nota (kolomnya sama), dipakai layar Jual (nego-logika: jatah nego, Buku Nego) dan penjaga kiriman (akses.js bonusDalamJatah). Jumlah FISIK (yang keluar
 * dari stok) = bayar + bonus, dalam satuan baris itu: kemasan jumlahUnit − bonusUnit · literan jumlahLiter − bonusLiter · karung jumlahKarung − bonusKarung; bonus
 * LITER di baris karung (bonusKg, kg dari kolam merek yang sama) dihitung sebagai pecahan karung = bonusKg ÷ kg per karung baris itu, supaya rumus margin × jatah
 * tetap satu. Tinggal di sini (modul daun) karena ikut di tiap bundel uji yang memuat akses.js atau nego-logika. → { bayar, bonus } (bonus 0 = tanpa bonus).
 */
/** Owner 10 Des 2026 ("Batasi ke otomatis"): persetujuan bonus dari owner tidak melihat kantong. Baris berbonus `disetujui` milik akun staf hanya boleh memakai
 *  kantong GRATIS yang biayanya tidak melebihi kantong otomatis (aturan lama atas liternya); lebih mahal = harus muat di jatah orangnya (status `jatah`).
 *  Satu rumus untuk layar Jual (putusan bonus) dan penjaga kiriman (akses.js bonusDalamJatah). biayaKantongOtomatis ditulis bersama kantongDipilih. */
export function kantongLewatOtomatis(d) {
  if (!d || !d.kantongDipilih) return false;
  return Math.round(Number(d.biayaKemasanLiteran) || 0) > Math.round(Number(d.biayaKantongOtomatis) || 0);
}
export function bonusBaris(d) {
  const N = (k) => Number(d && d[k]) || 0;
  if (!d) return { bayar: 0, bonus: 0 };
  if (d.jenis === 'kemasan') return { bayar: N('jumlahUnit') - N('bonusUnit'), bonus: N('bonusUnit') };
  if (d.jenis === 'literan') return { bayar: Math.round((N('jumlahLiter') - N('bonusLiter')) * 1000) / 1000, bonus: N('bonusLiter') };
  if (d.jenis === 'karung') {
    const bk = N('bonusKarung'); const kg = N('bonusKg'); const bayar = N('jumlahKarung') - bk;
    const perKarung = N('jumlahKarung') > 0 ? (N('totalKg') - kg) / N('jumlahKarung') : 0;
    return { bayar, bonus: bk + (kg > 0 && perKarung > 0 ? kg / perKarung : 0) };
  }
  return { bayar: 0, bonus: 0 };
}
/**
 * Owner 10 Des 2026: KARUNG BEKAS GRATIS dari tablet. Pembeli minta karung bekas gratis → baris nota Rp0 bertanda wadahGratis (jenis wadah, karung bekas saja):
 * uang tidak bertambah, buku karung bekas tetap terpotong, modalnya tetap tercatat (biaya toko). Staf dibatasi sekian LEMBAR per hari untuk SELURUH toko
 * (setelan owner aturanToko/peran.karungGratisHarian, bawaan di bawah; 0 = staf tidak boleh memberi gratis); owner tidak dibatasi. Satu rumus untuk layar
 * Jual (tombol "berikan gratis", periksa saat mencatat) dan penjaga kiriman (akses.js) — tinggal di sini (modul daun) supaya ikut di tiap bundel.
 */
export const KARUNG_GRATIS_JENIS = 'karungbekas';
// owner 15 Des 2026: karung bekas dipecah per merek & ukuran ('karungbekas_<uk>kg_<merek>', karung-bekas-logika) — semua buku karung bekas boleh digratiskan
export const jenisKarungBekas = (j) => /^karungbekas(_\d{1,3}kg_[a-z0-9_]{1,40})?$/.test(String(j || ''));
export const KARUNG_GRATIS_BAWAAN = 5;
/** Lembar karung bekas gratis yang SAH di satu baris keranjang / nota: jenis wadah karung bekas, bertanda wadahGratis, uangnya Rp0, lembar bulat > 0. 0 = bukan. */
export function lembarKarungGratis(d) {
  if (!d || d.wadahGratis !== true || d.jenis !== 'wadah' || !jenisKarungBekas(d.jenisWadah) || d.penggantiRetur) return 0;
  const n = Number(d.jumlahUnit); if (!(n > 0) || n % 1 !== 0 || Math.round(Number(d.hargaTotal) || 0) !== 0) return 0;
  return n;
}
/** Baris yang MENGAKU gratis (tanda wadahGratis) tapi bukan karung bekas gratis yang sah — barang lain, uangnya tidak Rp0, lembar pecahan. */
export function gratisTakSah(d) { return !!d && d.wadahGratis !== undefined && d.wadahGratis !== false && !lembarKarungGratis(d); }
/** Batas karung bekas gratis per hari dari dokumen aturanToko/peran (kosong / rusak = bawaan). Bulat ≥ 0. */
export function batasKarungGratis(dokPeran) {
  const v = dokPeran ? dokPeran.karungGratisHarian : undefined; const n = Number(v);
  return v === undefined || v === null || v === '' || !isFinite(n) || n < 0 ? KARUNG_GRATIS_BAWAAN : Math.round(n);
}

export function hariIniIso(d) {
  d = d || new Date();
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
}
/**
 * TANGGAL YANG DITUTUP (audit 39b no. 1 — aturan sistem lama `tanggalTutupAktif`, perbaikan 21 Agu 2026 sesudah 16–20 Agu omzet Rp0 & selisih palsu):
 * toko tutup malam dan ritual tutup sering lewat tengah malam; tutup SEBELUM jam 12 siang = menutup hari KEMARIN. Tidak ada yang menutup hari yang belum
 * selesai, jadi arah salahnya cuma satu. Dipakai tutup hari (K5), cek wadah tutup toko, dan kertas tutup — bukan untuk tanggal dokumen lain.
 */
export const JAM_BATAS_TUTUP = 12;
export function tanggalTutupAktif(d) { const n = d || new Date(); return n.getHours() < JAM_BATAS_TUTUP ? hariIniIso(new Date(n.getTime() - 86400000)) : hariIniIso(n); }
export function jamKini(d) { d = d || new Date(); return String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); }
/** Cap waktu ISO/UTC yang DISIMPAN (dirinciPada, dikoreksiPada, pada, …) → 'HH:MM' JAM DINDING SETEMPAT (WIB di perangkat toko). JANGAN memotong
 *  string ISO (slice(11, 16) / slice(0, 16).replace('T', ' ')) — itu memajang UTC, meleset 7 jam di WIB. Kosong / cacat → ''. */
export function jamSetempat(iso) { if (!iso) return ''; const d = new Date(iso); return isFinite(d.getTime()) ? jamKini(d) : ''; }
/** Cap waktu ISO/UTC → '25 Sep 2026 22:41' setempat (tanggal ikut setempat: 00.00–06.59 WIB bertanggal UTC kemarin). Kosong / cacat → ''. */
export function waktuSetempat(iso) { if (!iso) return ''; const d = new Date(iso); return isFinite(d.getTime()) ? tanggalPendek(hariIniIso(d)) + ' ' + jamKini(d) : ''; }
const BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
export function tanggalPendek(iso) {
  if (!iso) return '';
  const [y, m, d] = String(iso).split('-').map(Number);
  return d + ' ' + (BULAN[m - 1] || '') + (y ? ' ' + y : '');
}
