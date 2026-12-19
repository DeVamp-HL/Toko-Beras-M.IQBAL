// LAYAR STOK — MENCATAT (tanpa DOM): ADUKAN (ST2 "Timbangan Adukan", dikunci owner 19 Sep). Dijaga alat-uji/uji_stok_baru.py.
//
// Satu adukan = SATU KESATUAN BIAYA (sistem berjalan, 23 Agu 2026): biaya = nilai bahan (kg × modal rata-rata nama itu, atau unit × modal kemasan jadi
// yang dibongkar) + kantong (lembar × modal per lembar) + upah kemas, dibagi ke tiap baris hasil MENURUT KG; sisa pembulatan jatuh ke baris terakhir supaya
// Σ (modal per unit × unit) = biaya PERSIS (mesin beku `bagiBiayaAdukan`). Susut terserap sendiri: kg jadi < kg masuk → modal per kg hasil naik.
// Bentuk dokumen PERSIS `simpanProduksi` index.html 20583 (koleksi produksiKemasan; sumberList/kgDipakai/sumberKemasanList/kgKemasanDipakai/upahRepacking
// HANYA di dokumen pertama seadukan — hitungStokKarungPerMerk & hitungStokKemasan memotong dari tiap dokumen yang membawanya), pasangan pemakaian kantong
// `stokBahanKemasan` {id = id produksi + 1, tipe 'pakai'} (hapusProduksi mencabut id + 1). Kolom tambahan sistem baru: `jam`.
// Koreksi = mengubah TOTAL biaya adukan lalu dibagi ulang ke semua barisnya (simpanKoreksiHpp 20976): dokumen pengganti ber-koreksiDari, dokumen lama
// ditandai dikoreksiOleh (tetap terbaca di riwayat, tidak lagi dihitung mesin). Hapus = SELURUH adukan dicabut bersama (hapusProduksi 20866) — DITOLAK bila
// hasilnya sudah terjual/terpakai sehingga stok kemasan jadi minus; jejaknya ke bukuHapus. Adukan "menunggu owner" dari tablet menyusul bersama layar tablet.
//
// BELAH KEMASAN (keputusan owner 10 Des 2026): kemasan jadi UKURAN APA PUN boleh dibongkar jadi bahan (dulu hanya 50 / 25 kg). Kantong yang membungkus
// kemasan yang dibongkar KEMBALI ke buku kantongnya: satu dokumen {tipe 'kembali', jenis, jumlah = unit dibongkar, hargaTotal = jumlah × modal per lembar
// jenis itu SEKARANG, batchProduksi} di buku kantong kemasan (stokBahanKemasan; bungkus lain — paper bag, karung bekas — tidak kembali). Mesin beku membacanya di
// cabang "selain pakai / opname / saldoAwal" → sisa naik, harga rata-rata tetap (dibulatkan sama). Bukan beli: pembaca uang / belanja / biaya hanya
// membaca tipe 'beli'. Jenis kantong asal = kantong di catatan produksi TERAKHIR kemasan itu (nama + ukuran); tanpa kantong / tidak diketahui → tidak ada
// yang kembali (disebut di layar). Modal hasil = nilai kemasan dibongkar − nilai kantong kembali + kantong baru + upah (kantong tidak dihitung dua kali).
// Tombol cepat "Belah dari L kg" (Jual & Stok, kemasan HABIS): draf adukan terisi 1 × L kg → L/S × S kg nama sama — tidak menulis apa pun sebelum SIMPAN.
// Staf (tablet) menulis 'kembali' = rules v30 (stafKembali); sebelum v30 terbit kiriman itu ditolak server seluruhnya (layar menyebut sebabnya).
import { hitungStokKarungPerMerk, hitungStokKemasan, hitungStokBahanKemasan, hitungStokBahanLiteran, bagiBiayaAdukan } from '../mesin/beku.js';
import { LABEL_BAHAN_KEMASAN, JENIS_BAHAN_KEMASAN, kunciKemasan, labelBahan } from '../mesin/pembantu.js';
import { ambilProduksi, ambilHargaKemasan, ambilBahanKemasan, ambilBahanLiteran, petaBukuWadah, petaUkuran, tolakKunci, tolakKunciTanggal, butuhGet, petaStokWadah, ingatStokKarung, ingatStokKemasan, wzDiKeranjangAktif, wzDiKeranjangParkir, denganCacheSementara } from '../data/toko.js';
import { KP_BATAS_GET } from '../data/kunci-periode.js';
import { RP, waktuSetempat, angkaTokoKetik } from '../inti/format.js';
import { hppKeluar, hppKeluarPerKg } from '../mesin/modal-fifo.js';
import { arPeta, arKunciKemasan, arDokPulihBanyak } from './arsip-logika.js';
import { ckCocokTerakhir, ckCocokTerakhirKemasan, ckKalimatMundur, beratKarungBuka } from './jual-logika.js';
// owner 15 Des 2026: karung bekas per merek & ukuran — kantong hasil 25 / 50 kg, karung pemasok yang dituang lahir jadi karung bekas
import { KB_CAMPUR, kbAdalah, kbUkuran, kbLabel, kbJenis, kbNilaiSetelan } from './karung-bekas-logika.js';
import { KANTONG_GABUNGAN_LAMA, kantongLama, jenisWadah } from './wadah-jual-logika.js';
// paket P5 (owner 27 Nov 2026, A50): kelas bahan vs label hasil (oplos DITAHAN) — modul daun kelas-het-logika (satu sumber dengan Harga › HET & Atur label)
import { khCekAdukan } from './kelas-het-logika.js';

export const UKURAN_HASIL_PILIHAN = [5, 10, 20, 25, 50];
// belah kemasan (owner 10 Des 2026): satu dokumen kantong kembali dari tablet paling banyak 100 lembar (rules v30 stafKembali: jumlah bilangan bulat 1..100)
export const KEMBALI_MAKS_STAF = 100;
export const KEMBALI_TIPE = 'kembali';
export const BATAS_SUSUT_ADUKAN = 0.15;                 // selisih kg masuk vs jadi > 15 % ditanya (simpanProduksi)
// paket P5 (A50): timbang SAMPEL isi kemasan ("5 kg = 5 kg") per baris hasil — kurang isi bila rata-rata per kantong < ukuran − 0,005 kg (pembulatan timbangan 10 g).
// Sampel di luar 50–150 % ukurannya = salah ketik (ditolak dengan kalimat). OPLOS_ALASAN_MIN = alasan owner saat menyimpan adukan oplos.
export const SAMPEL_ISI_TOLERANSI_KG = 0.005;
export const SAMPEL_ISI_RASIO = [0.5, 1.5];
export const OPLOS_ALASAN_MIN = 5;
const adAngka = (v) => { const n = angkaTokoKetik(v); return isFinite(n) ? n : 0; };   // SCM-11: kosong / rusak = 0
const adB3 = (n) => Math.round(n * 1000) / 1000;      // tiga desimal di satu pintu masuk (bacaSumberProduksi) — penjumlahan pecahan tidak berekor
const adKG = (n) => String(Math.round(n * 10) / 10).replace('.', ',') + ' kg';
const adKosong = (v) => v === undefined || v === null || String(v).trim() === '';
const adLabelKantong = (j) => (kbAdalah(j) ? kbLabel(j) : LABEL_BAHAN_KEMASAN[j] || j);
const adUkuranTeks = (u) => String(u).replace('.', ',');

export function barisBahanKosong() { return { merk: '', kg: '' }; }
export function barisBahanKemasanKosong() { return { kunci: '', unit: '' }; }
export function barisHasilKosong() { return { nama: '', ukuran: '', unit: '', kantongJenis: '', kantongJumlah: '' }; }
export function drafAdukanKosong(w) { return { tanggal: w.tanggal, bahan: [barisBahanKosong()], bahanKemasan: [], hasil: [barisHasilKosong()], upah: '' }; }

/** Nama karung yang bersisa di gudang (buku), sisa terbanyak dulu — bahan adukan. */
export function calonBahan() {
  // putaran 28: isi KOTAK wadah bukan bahan adukan; karung sisihan / bongkaran wadah boleh (owner 28 Sep: isi wadah yang dikosongkan jadi karung terpisah)
  const pw = petaStokWadah(); const semua = ingatStokKarung(); const st = {}; Object.keys(semua).forEach((m) => { if (!pw[m]) st[m] = semua[m]; });
  return Object.keys(st).filter((m) => (st[m].sisaKg || 0) > 0).sort((a, b) => st[b].sisaKg - st[a].sisaKg).map((m) => ({ merk: m, sisaKg: Math.round(st[m].sisaKg * 100) / 100, hpp: hppKeluarPerKg(st[m]) }));
}
/** Kemasan jadi yang bersisa (UKURAN APA PUN — owner 10 Des 2026; dulu hanya 50 / 25 kg) — boleh dibongkar jadi bahan. */
export function calonKemasanBahan() {
  const st = ingatStokKemasan();
  return Object.keys(st).filter((k) => (st[k].sisaUnit || 0) > 0)
    .map((k) => ({ kunci: k, namaProduk: st[k].namaProduk, ukuranKemasan: Number(st[k].ukuranKemasan), sisaUnit: st[k].sisaUnit, hpp: st[k].hppRataRataPerUnit || 0 }))
    .sort((a, b) => a.namaProduk.localeCompare(b.namaProduk) || b.ukuranKemasan - a.ukuranKemasan);
}
/** Pilihan ukuran hasil di layar: 5 · 10 · 20 · 25 · 50 kg + ukuran draf yang lain (mis. dari tombol belah) supaya pilihannya tetap terlihat. */
export function ukuranHasilPilihan(ukuranDraf) {
  const u = adB3(adAngka(ukuranDraf)); return u > 0 && UKURAN_HASIL_PILIHAN.indexOf(u) < 0 ? UKURAN_HASIL_PILIHAN.concat([u]).sort((a, b) => a - b) : UKURAN_HASIL_PILIHAN;
}

// ====================== KANTONG LAMA KEMBALI (belah kemasan, owner 10 Des 2026) ======================
const adNorm = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
const adMerkKantong = (j) => String(LABEL_BAHAN_KEMASAN[j] || '').replace(/^\d+(?:[.,]\d+)?\s*kg\s*—\s*/, '').replace(/\s*\(gabungan lama\)$/, '');
const adNamaKantong = (j) => (kbAdalah(j) ? kbLabel(j) : (jenisWadah(j) || {}).label || labelBahan(j));   // "Kantong Kembang 5 kg" — nama di rak Stok › Kantong
const adUrutProduksi = (a, b) => String(a.tanggal || '').localeCompare(String(b.tanggal || '')) || String(a.jam || '').localeCompare(String(b.jam || '')) || (Number(a.id) || 0) - (Number(b.id) || 0);
/** Kantong gabungan lama (pensiun owner 11 Okt: buku kantong per merek) → kantong per merek yang namanya ada di nama produk — hanya bila tepat satu yang
 *  cocok; selain itu jenisnya apa adanya (jujur: gabungan lama bersisa lagi, tampil di Stok › Kantong untuk dipecah). */
export function kantongPerMerek(jenis, nama) {
  if (!kantongLama(jenis)) return jenis;
  const n = adNorm(nama); const cocok = (KANTONG_GABUNGAN_LAMA[jenis] || []).filter((m) => { const k = adNorm(adMerkKantong(m)); return !!k && n.indexOf(k) >= 0; });
  return cocok.length === 1 ? cocok[0] : jenis;
}
/** Kantong yang TERAKHIR membungkus <nama> <ukuran> kg menurut catatan produksi (adukan / beli jadi / ½ karung; yang dikoreksi, gabung karung, pindah buku &
 *  rework karantina tidak dihitung) — sisi KEMBALI. → { ada, jenis, asal, label, tanggal } atau { ada: false, sebab }. Beli jadi = kantong pemasok, bukan buku
 *  toko → tanpa kantong; ½ karung (dariSetengah) = separuh karung 50 kg tanpa kantong toko → tanpa kantong (sengaja tidak dilewati: kantong palsu tidak lahir). */
export function kantongTerakhir(nama, ukuran) {
  const k = kunciKemasan(nama, ukuran); let akhir = null;
  ambilProduksi().forEach((p) => { if (p.dikoreksiOleh || p.jadiKarungUtuh || p.dariTakar || p.bukaKemasan || !(Number(p.jumlahUnit) > 0) || kunciKemasan(p.namaProduk, p.ukuranKemasan) !== k) return;
    if (adJenisProduksi(p) === 'rework') return; if (!akhir || adUrutProduksi(p, akhir) > 0) akhir = p; });
  if (!akhir) return { ada: false, sebab: 'kantongnya tidak diketahui (belum pernah tercatat dibuat)' };
  if (!akhir.kantongJenis || !(Number(akhir.kantongJumlah) > 0)) return { ada: false, sebab: (akhir.beliJadi || akhir.stokAwal || akhir.dariBatch ? 'dibeli jadi dari pemasok' : akhir.dariSetengah ? 'hasil ½ karung (separuh karung 50 kg, tanpa kantong toko)' : 'dibuat tanpa kantong') + ' (catatan ' + (akhir.tanggal || '—') + ') — tidak ada kantong yang kembali' };
  const jenis = kantongPerMerek(akhir.kantongJenis, nama);
  // tinjauan 10 Des: hanya kantong KEMASAN yang dikenal (JENIS_BAHAN_KEMASAN + gabungan lama) yang bisa kembali — rules v30 hanya membuka buku stokBahanKemasan
  // untuk tablet dan hanya jenis berbentuk <ukuran>kg_<merek> (paper bag, karung bekas, jenis tak dikenal: tidak kembali)
  // owner 15 Des 2026: kantong KARUNG BEKAS (hasil 25 / 50 kg) juga kembali — ke buku karung bekasnya (stokBahanLiteran; rules v30 membuka 'kembali' jenis karung bekas)
  if (kbAdalah(jenis)) return { ada: true, jenis, asal: akhir.kantongJenis, label: adNamaKantong(jenis), tanggal: akhir.tanggal || '', koleksi: 'stokBahanLiteran' };
  if (JENIS_BAHAN_KEMASAN.indexOf(jenis) < 0 && !kantongLama(jenis)) return { ada: false, sebab: 'bungkusnya (' + adNamaKantong(jenis) + ') bukan kantong kemasan — tidak dihitung kembali' };
  return { ada: true, jenis, asal: akhir.kantongJenis, label: adNamaKantong(jenis), tanggal: akhir.tanggal || '', koleksi: 'stokBahanKemasan' };
}
/** Kantong yang terakhir DIPAKAI toko untuk <nama> <ukuran> kg — sisi HASIL draf belah (tinjauan 10 Des): catatan produksi terakhir yang BERKANTONG; beli jadi,
 *  ½ karung (selalu tanpa kantong), pindah buku, gabung karung & yang tanpa kantong dilewati (dulu catatan terakhir apa pun → draf tanpa kantong walau toko
 *  pernah mengantonginya).
 *  → { ada, jenis, label } atau { ada: false, sebab }. */
export function kantongHasilTerakhir(nama, ukuran) {
  const k = kunciKemasan(nama, ukuran); let akhir = null;
  ambilProduksi().forEach((p) => { if (p.dikoreksiOleh || p.jadiKarungUtuh || p.dariTakar || p.bukaKemasan || !(Number(p.jumlahUnit) > 0) || !p.kantongJenis || !(Number(p.kantongJumlah) > 0)) return;
    if (kunciKemasan(p.namaProduk, p.ukuranKemasan) !== k || adJenisProduksi(p) === 'beliJadi') return; if (!akhir || adUrutProduksi(p, akhir) > 0) akhir = p; });
  if (!akhir) return { ada: false, sebab: 'kantong ' + adUkuranTeks(ukuran) + ' kg untuk ' + nama + ' belum pernah tercatat — pilih sendiri' };
  const jenis = kantongPerMerek(akhir.kantongJenis, nama); return { ada: true, jenis, label: adNamaKantong(jenis) };
}
/** Modal per lembar kantong kemasan itu SEKARANG (buku stokBahanKemasan, mesin beku). */
function adModalKantong(jenis, bukuKemasan) {
  if (kbAdalah(jenis)) return { koleksi: 'stokBahanLiteran', hpp: adHargaKB(jenis) };   // owner 15 Des 2026: karung bekas — harga bukunya, belum berharga = setelan owner ukurannya
  return { koleksi: 'stokBahanKemasan', hpp: ((bukuKemasan || hitungStokBahanKemasan())[jenis] || {}).hppPerPcs || 0 };
}
/** Owner 15 Des 2026: harga satu lembar karung bekas di bukunya (mesin beku); buku yang belum berharga = setelan owner untuk ukurannya (25 / 50 kg). */
function adHargaKB(jenis, L) { const h = Math.round(Number(((L || hitungStokBahanLiteran())[jenis] || {}).hargaPerPcs) || 0); return h > 0 ? h : kbNilaiSetelan(jenis); }
/** Kata nilai yang dikurangkan dari bahan: "kantong lama kembali" · "karung bekas lahir" · "kantong lama & karung bekas kembali" (owner 15 Des 2026). */
export function kataKembali(daftar) { const kb = (daftar || []).some((x) => x.karungBekas); const kt = (daftar || []).some((x) => !x.karungBekas); return kb && kt ? 'kantong lama & karung bekas kembali' : kb ? 'karung bekas lahir' : 'kantong lama kembali'; }
/** Owner 15 Des 2026: karung pemasok yang DITUANG jadi bahan adukan → karung bekas atas merek asal & ukurannya, satu lembar per karung UTUH (kg ÷ berat karung,
 *  dibulatkan ke bawah — 30 kg dari karung 50 kg = 0, karungnya belum kosong). Buku khusus (karung belakang / sisihan / wadah) tidak melahirkan. → null | { jenis, merk, berat, n } */
export function karungBekasDariBahan(merk, kg) {
  const m = String(merk || '').trim(); if (!m || !(Number(kg) > 0) || petaBukuWadah()[m]) return null;
  const u = petaUkuran()[m]; const nama = u ? u.induk : m; const berat = Number(beratKarungBuka(m)) || 50; const n = Math.floor(Number(kg) / berat + 1e-9);
  return n >= 1 ? { jenis: kbJenis(nama, berat), merk: nama, berat, n } : null;
}
/** Dokumen kantong 'kembali' milik satu adukan (batchProduksi) — dicabut bersama adukannya. Hanya buku kantong kemasan (tinjauan 10 Des). */
export function kembaliAdukan(batch) {
  const b = String(batch); return ambilBahanKemasan().filter((d) => d.tipe === KEMBALI_TIPE && String(d.batchProduksi) === b).map((d) => Object.assign({ koleksi: 'stokBahanKemasan' }, d))
    .concat(ambilBahanLiteran().filter((d) => d.tipe === KEMBALI_TIPE && String(d.batchProduksi) === b).map((d) => Object.assign({ koleksi: 'stokBahanLiteran' }, d)));   // owner 15 Des: karung bekas
}

// ====================== BELAH KEMASAN: tombol cepat "Belah dari L kg" (owner 10 Des 2026) ======================
const adNamaDariKunci = (k) => { const s = String(k || ''); const i = s.lastIndexOf('|'); return i < 0 ? s : s.slice(0, i); };
/** Ukuran besar yang bisa dibelah jadi ukuran kecil S: ukuran L > S, L habis dibagi S, sisa ≥ 1 — yang TERKECIL. calon = [{ kunci, ukuran, sisa }] bernama sama. */
export function belahPilih(ukuranKecil, calon) {
  const S = Number(ukuranKecil); if (!(S > 0)) return null; const sm = Math.round(S * 1000);
  const ok = (calon || []).filter((c) => { const L = Number(c.ukuran); return L > S && Math.round(L * 1000) % sm === 0 && (Number(c.sisa) || 0) >= 1; }).sort((a, b) => Number(a.ukuran) - Number(b.ukuran));
  if (!ok.length) return null; const L = Number(ok[0].ukuran);
  return { kunci: ok[0].kunci, ukuran: L, sisa: Math.floor(Number(ok[0].sisa) || 0), unit: Math.round(L * 1000) / sm };
}
/** Belah untuk kemasan kecil `kunciKecil` menurut BUKU stok (Stok): ukuran lain bernama sama yang tidak diarsipkan, sisa = buku − yang dipegang keranjang &
 *  struk parkir Jual. → { kecil, nama, ukuranKecil, kunci (besar), ukuran (besar), sisa, unit } atau null. Layar Jual memakai belahPilih atas chip raknya. */
export function belahUntuk(kunciKecil) {
  const st = ingatStokKemasan(); const s = st[kunciKecil]; if (!s) return null; const nama = s.namaProduk; const arsip = arPeta();
  const calon = Object.keys(st).filter((k) => k !== kunciKecil && st[k].namaProduk === nama && !arsip[arKunciKemasan(nama, st[k].ukuranKemasan)])
    .map((k) => ({ kunci: k, ukuran: Number(st[k].ukuranKemasan), sisa: (st[k].sisaUnit || 0) - wzDiKeranjangAktif('kemasan', k) - wzDiKeranjangParkir('kemasan', k) }));
  const p = belahPilih(s.ukuranKemasan, calon); return p ? Object.assign({ kecil: kunciKecil, nama, ukuranKecil: Number(s.ukuranKemasan) }, p) : null;
}
/** Stok › Gudang: kemasan HABIS (sisa buku ≤ 0, tidak diarsipkan / dihapus dari daftar) yang bisa dibelah dari ukuran lebih besar bernama sama → tombol cepatnya. */
export function kemasanHabisBelah() {
  const st = ingatStokKemasan(); const arsip = arPeta();
  return Object.keys(st).filter((k) => (st[k].sisaUnit || 0) <= 0 && !arsip[arKunciKemasan(st[k].namaProduk, st[k].ukuranKemasan)])
    .map((k) => ({ kunci: k, nama: st[k].namaProduk, ukuran: Number(st[k].ukuranKemasan), sisa: st[k].sisaUnit || 0, belah: belahUntuk(k) })).filter((x) => x.belah)
    .sort((a, b) => a.nama.localeCompare(b.nama) || a.ukuran - b.ukuran);
}
/** Draf adukan berisi sesuatu (bahan, kemasan dibongkar, hasil, upah) — draf kosong boleh diganti tanpa disebut. */
export function adukanBerisi(d) {
  return !!d && ((d.bahan || []).some((b) => b && (b.merk || b.kg)) || (d.bahanKemasan || []).length > 0 || (d.hasil || []).some((x) => x && (x.nama || x.unit)) || !!d.upah);
}
/** Dua draf adukan berisi SAMA (tanggal, bahan, kemasan dibongkar, hasil, upah, alasan oplos; penanda belah diabaikan) — tinjauan 10 Des: tombol belah
 *  membandingkan ISI draf yang belum disimpan, bukan hanya belah.kecil (draf belah yang sudah diubah orang tidak ditimpa diam-diam). */
export function drafSama(a, b) { const isi = (d) => JSON.stringify([d.tanggal || '', d.bahan || [], d.bahanKemasan || [], d.hasil || [], String(d.upah || ''), String(d.alasanOplos || '')]); return isi(a || {}) === isi(b || {}); }
/** Ringkas isi draf adukan untuk kalimat layar: "10 kg Karung → 2 × Kembang 5 kg" (baris yang belum lengkap tidak disebut). */
export function teksDraf(d) { const h = hitungAdukan(d || {}); return (h.teksBahan || 'bahan belum lengkap') + ' → ' + (h.teksHasil || 'hasil belum lengkap'); }
/** Kalimat tombol cepat: judul "Belah dari 10 kg" + keterangan "sisa 3 · 1 × 10 kg → 2 × 5 kg". */
export const belahJudul = (b) => 'Belah dari ' + adUkuranTeks(b.ukuran) + ' kg';
export const belahKet = (b) => 'sisa ' + b.sisa + ' · 1 × ' + adUkuranTeks(b.ukuran) + ' kg → ' + b.unit + ' × ' + adUkuranTeks(b.ukuranKecil) + ' kg';
/** Draf adukan TERISI untuk belah — tidak menulis apa pun. bahan = 1 × kemasan besar · hasil = nama sama ukuran kecil × L/S · kantong = yang terakhir dipakai
 *  produk itu ukuran kecil (kantongHasilTerakhir: catatan produksi berkantong), lembarnya L/S · tanggal hari ini. kunciBesar kosong = dipilih menurut buku. */
export function drafBelah(kunciKecil, kunciBesar, w) {
  const st = ingatStokKemasan(); const s = st[kunciKecil];
  if (!s) return { tolak: 'Kemasan ' + adNamaDariKunci(kunciKecil) + ' tidak ada di buku stok — tidak ada yang bisa dibelah' };
  const p = kunciBesar ? (st[kunciBesar] && st[kunciBesar].namaProduk === s.namaProduk ? belahPilih(s.ukuranKemasan, [{ kunci: kunciBesar, ukuran: Number(st[kunciBesar].ukuranKemasan), sisa: st[kunciBesar].sisaUnit || 0 }]) : null) : belahUntuk(kunciKecil);
  if (!p) return { tolak: s.namaProduk + ' ' + adUkuranTeks(s.ukuranKemasan) + ' kg: tidak ada kemasan lebih besar bernama sama yang masih bersisa dan habis dibagi ' + adUkuranTeks(s.ukuranKemasan) + ' kg' };
  const S = Number(s.ukuranKemasan); const kt = kantongHasilTerakhir(s.namaProduk, S);
  // kantong gabungan lama yang sisanya sudah habis tidak ditawarkan layar (kantongUntuk) — draf tanpa kantong, sebabnya disebut (dipilih sendiri)
  const lamaHabis = kt.ada && kantongLama(kt.jenis) && !(((hitungStokBahanKemasan()[kt.jenis] || {}).sisaPcs || 0) > 0);
  if (lamaHabis) { kt.ada = false; kt.sebab = kt.label + ' (gabungan lama) sudah habis — pilih kantongnya sendiri'; }
  const jenis = kt.ada ? kt.jenis : '';
  const draf = { tanggal: w.tanggal, bahan: [], bahanKemasan: [{ kunci: p.kunci, unit: '1' }], hasil: [{ nama: s.namaProduk, ukuran: String(S), unit: String(p.unit), kantongJenis: jenis, kantongJumlah: jenis ? String(p.unit) : '' }], upah: '',
    belah: { kecil: kunciKecil, besar: p.kunci } };
  return { draf, kabar: 'Belah ' + s.namaProduk + ': 1 × ' + adUkuranTeks(p.ukuran) + ' kg → ' + p.unit + ' × ' + adUkuranTeks(S) + ' kg' + (jenis ? ', ' + adNamaKantong(jenis) + ' × ' + p.unit : ', tanpa kantong (' + kt.sebab + ')') + '. Belum tersimpan — periksa, lalu SIMPAN ADUKAN.' };
}
/** Nama hasil yang pernah diaduk (sering dulu) + nama di katalog harga kemasan; nama baru tetap boleh diketik. */
export function calonNamaHasil() {
  const hitung = {}; ambilProduksi().forEach((p) => { if (p.namaProduk && !p.beliJadi && !p.dariTakar && !p.jadiKarungUtuh) hitung[p.namaProduk] = (hitung[p.namaProduk] || 0) + 1; });
  ambilHargaKemasan().forEach((k) => { if (k.merk && hitung[k.merk] === undefined) hitung[k.merk] = 0; });
  return Object.keys(hitung).sort((a, b) => hitung[b] - hitung[a] || a.localeCompare(b));
}
/** Jenis kantong untuk ukuran hasil itu (5/10/20/25 kg) + sisa & modal per lembar; 50 kg = tanpa kantong.
 *  owner 11 Okt: per merek; gabungan lama ikut ditawarkan hanya selama sisanya belum dipecah (wadah-jual-logika KANTONG_GABUNGAN_LAMA). */
export function kantongUntuk(ukuran) {
  const st = hitungStokBahanKemasan(); const awalan = String(Number(ukuran)) + 'kg_';
  return JENIS_BAHAN_KEMASAN.concat(Object.keys(KANTONG_GABUNGAN_LAMA).filter((j) => ((st[j] || {}).sisaPcs || 0) > 0)).filter((j) => j.indexOf(awalan) === 0)
    .map((j) => ({ jenis: j, label: adLabelKantong(j), sisaPcs: (st[j] || {}).sisaPcs || 0, hppPerPcs: (st[j] || {}).hppPerPcs || 0, lama: kantongLama(j) }))
    .concat(kantongKarungBekasUntuk(ukuran));
}
/**
 * Owner 15 Des 2026 (tangkapan Adukan hasil Perahu Layar 50 kg, Kantong cuma "tanpa"): "Harus ada sesuai karung bekas setiap ukuran di buku dan nama mereknya."
 * Hasil berukuran karung (≥ 25 kg) boleh dikantongi KARUNG BEKAS: buku per merek yang ukurannya SAMA dan bersisa, lalu campur (bersisa). Nilainya masuk biaya
 * adukan (harga buku; belum berharga = setelan owner ukurannya), buku karung bekasnya dipotong ('pakai' di stokBahanLiteran).
 */
export function kantongKarungBekasUntuk(ukuran) {
  const u = Number(ukuran); if (!(u >= 25)) return []; const L = hitungStokBahanLiteran(); const sisa = (j) => Math.round(Number((L[j] || {}).sisaPcs) || 0);
  return Object.keys(L).filter((j) => kbAdalah(j) && j !== KB_CAMPUR && kbUkuran(j) === u && sisa(j) > 0).sort((a, b) => adLabelKantong(a).localeCompare(adLabelKantong(b))).concat(sisa(KB_CAMPUR) > 0 ? [KB_CAMPUR] : [])
    .map((j) => ({ jenis: j, label: adLabelKantong(j), sisaPcs: sisa(j), hppPerPcs: adHargaKB(j, L), lama: false, karungBekas: true }));
}
/** Owner 15 Des 2026: kantong karung bekas sah untuk hasil berukuran `ukuran` (buku per merek ukuran sama, atau campur untuk ≥ 25 kg). */
const adKBCocok = (j, ukuran) => kbAdalah(j) && Number(ukuran) >= 25 && (j === KB_CAMPUR || kbUkuran(j) === Number(ukuran));
export const jenisProduksi = (p) => adJenisProduksi(p);   // paket P5: dipakai Stok › Produksi (stok-pantau-logika)
const adJenisProduksi = (p) => (p.beliJadi || p.stokAwal || p.dariBatch ? 'beliJadi' : p.dariTakar || p.bukaKemasan ? 'pindahBuku' : p.jadiKarungUtuh ? 'gabungKarung' : /rework dari karantina/i.test(String(p.catatan || '')) ? 'rework' : 'adukan');

/** Hitung draf: tiap baris + masalahnya, kg masuk/jadi, nilai bahan, kantong, upah, total, modal per unit tiap hasil (rumus sistem berjalan), susut. */
// ---------- owner 19 Des 2026: PERBAIKI kemasan yang sudah dibuka (karantina) di Adukan — "semudah mungkin" ----------
// Kartu karantina menyusun draf ini (stok-karantina-logika drafPerbaikiKarantina): bahan = karung pilihan owner sebanyak kemasan utuh, hasil = kemasan itu lagi.
// Kg kemasan yang dibuka ikut LEWAT buku karung tujuan: penyesuaian +kg (dariRework, seragam dengan rework karung) yang tertulis BERSAMA adukannya & status kartu
// karantina saat SIMPAN ADUKAN — sebelum itu tidak ada yang tercatat (buku karung tidak pernah lebih besar dari isi karungnya). Hitungan & simpan dilihat seolah
// penyesuaian itu sudah ada (denganCacheSementara), supaya modal FIFO & cukup-tidaknya bahan = keadaan sesudah tertulis.
/** Dokumen penyesuaian buku karung untuk perbaikan (jejak "retur id X)" = penanda sudah-di-rework kartu karantina). */
export function penyesuaianPerbaiki(p, id, w) {
  return { id, tanggal: w.tanggal, jam: w.jam || '', merk: p.merk, kgSistem: null, kgFisik: null, selisihKg: Number(p.kg) || 0,
    alasan: 'Perbaikan di Adukan dari karantina: ' + (p.nama || '') + ' kemasan dibuka (retur id ' + p.karantinaId + ')', nilaiRp: 0, hppPerKgSaatOpname: 0, dariRework: true, dariKemasanDibuka: true };
}
const denganPerbaiki = (draf, fn) => (draf && draf.perbaiki && draf.perbaiki.merk
  ? denganCacheSementara([{ koleksi: 'penyesuaianStok', data: penyesuaianPerbaiki(draf.perbaiki, 'perbaiki-' + draf.perbaiki.karantinaId, { tanggal: draf.tanggal || '', jam: '' }) }], fn) : fn());
export function hitungAdukan(draf) { return denganPerbaiki(draf, () => hitungAdukanInti(draf)); }
function hitungAdukanInti(draf) {
  const stokK = ingatStokKarung(); const stokM = ingatStokKemasan(); const stokB = hitungStokBahanKemasan(); const stokL = hitungStokBahanLiteran();
  // owner 15 Des 2026: buku kantong satu jenis — karung bekas di stokBahanLiteran (harga buku; belum berharga = setelan owner), selain itu buku kantong kemasan
  const bukuK = (j) => (kbAdalah(j) ? { sisaPcs: Math.round(Number((stokL[j] || {}).sisaPcs) || 0), hppPerPcs: adHargaKB(j, stokL) } : (stokB[j] || {}));
  // modal FIFO (owner 9 Okt 2026): bahan = karung TERLAMA yang masih ada (mesin/modal-fifo.js); dua baris merek sama mengambil berurutan. Saklar mati = rata-rata.
  const diambil = {};
  const bahan = (draf.bahan || []).map((b, i) => { const merk = String(b.merk || '').trim(); const kg = adB3(adAngka(b.kg)); const terisi = !!merk || kg > 0; const st = stokK[merk];
    const masalah = !terisi ? '' : !merk ? 'nama karungnya belum dipilih' : !(kg > 0) ? 'berapa kg yang dipakai belum diisi' : !st ? merk + ' tidak ada di buku gudang' : '';
    const sudah = diambil[merk] || 0; if (st && kg > 0) diambil[merk] = sudah + kg;
    return { ke: i + 1, merk, kg, terisi, masalah, sah: terisi && !masalah, sisaKg: st ? Math.round((st.sisaKg || 0) * 100) / 100 : null, hpp: st ? hppKeluarPerKg(st, kg, sudah) : 0, nilai: st ? hppKeluar(st, kg, sudah) : 0 }; });
  // owner 10 Des 2026: ukuran apa pun boleh dibongkar (dulu hanya 50 / 25 kg); unit dibongkar bilangan bulat — kantong lamanya kembali PER UNIT
  const bahanKemasan = (draf.bahanKemasan || []).map((b, i) => { const kunci = String(b.kunci || ''); const unit = adAngka(b.unit); const terisi = !!kunci || unit > 0; const st = stokM[kunci];
    const masalah = !terisi ? '' : !kunci ? 'kemasan yang dibongkar belum dipilih' : !(unit > 0) ? 'berapa unit yang dibongkar belum diisi' : Math.round(unit) !== unit ? 'unit yang dibongkar bilangan bulat (1, 2, 3, …)' : !st ? 'kemasan itu tidak dikenal' : '';
    const nilai = st ? (st.hppRataRataPerUnit || 0) * unit : 0;
    // kantong yang membungkus kemasan ini kembali ke bukunya (jumlah = unit, nilai = jumlah × modal per lembar SEKARANG — rata-rata tidak bergeser).
    // ½ karung (setengah-logika skPecah, tinjauan 10 Des): karungnya tidak dikosongkan → draf.kantongTidakKembali, tidak ada kantong yang kembali (modal utuh)
    const kt = st && !masalah && !draf.kantongTidakKembali ? kantongTerakhir(st.namaProduk, st.ukuranKemasan) : null; let kembali = null; let kembaliSebab = kt && !kt.ada ? kt.sebab : ''; let kembaliAwas = false;
    // tinjauan 10 Des: TIDAK ditulis bila modal per lembar kantongnya belum ada (Rp0 ikut membagi rata-rata kumulatif mesin beku → rata-rata turun selamanya)
    // atau modal kemasan yang dibongkar lebih kecil dari harga kantongnya (nilai terpotong = rata-rata bergeser; data janggal) — sebabnya disebut layar, bertanda awas
    if (kt && kt.ada) { const M = adModalKantong(kt.jenis, stokB); const penuh = unit * M.hpp; kembaliAwas = true;
      if (!(M.hpp > 0)) kembaliSebab = kt.label + ' belum punya modal per lembar (belum pernah dibeli / tanpa saldo awal) — kantongnya tidak dihitung kembali supaya harga rata-ratanya tidak turun; catat belinya dulu kalau mau dihitung';
      else if (penuh > Math.max(0, Math.round(nilai))) kembaliSebab = 'modal kemasan yang dibongkar (' + RP(Math.round(nilai)) + ') lebih kecil dari harga kantongnya (' + RP(penuh) + ') — data janggal, kantongnya tidak dihitung kembali; cek modal ' + st.namaProduk + ' ' + adUkuranTeks(st.ukuranKemasan) + ' kg di Stok › HPP';
      else { kembaliAwas = false; kembali = { jenis: kt.jenis, asal: kt.asal, koleksi: M.koleksi, label: kt.label, jumlah: unit, hppPerPcs: M.hpp, nilai: penuh }; } }
    return { ke: i + 1, kunci, unit, terisi, masalah, sah: terisi && !masalah, namaProduk: st ? st.namaProduk : '', ukuranKemasan: st ? Number(st.ukuranKemasan) : 0, sisaUnit: st ? (st.sisaUnit || 0) : null, hpp: st ? (st.hppRataRataPerUnit || 0) : 0,
      kg: st ? adB3(Number(st.ukuranKemasan) * unit) : 0, nilai, kembali, kembaliSebab, kembaliAwas }; });
  const hasil = (draf.hasil || []).map((h, i) => { const nama = String(h.nama || '').trim(); const ukuran = adB3(adAngka(h.ukuran)); const unit = adAngka(h.unit); const kantongJenis = String(h.kantongJenis || ''); const kantongJumlah = adAngka(h.kantongJumlah);
    const terisi = !!nama || ukuran > 0 || unit > 0; const masalah = !terisi ? '' : !nama ? 'nama hasilnya belum diisi' : !(ukuran > 0) ? 'ukurannya belum dipilih' : !(unit > 0) ? 'jumlah unitnya belum diisi' : kantongJenis && kbAdalah(kantongJenis) && !adKBCocok(kantongJenis, ukuran) ? 'karung bekasnya harus seukuran hasilnya (' + adUkuranTeks(kbUkuran(kantongJenis) || '25–50') + ' kg ≠ ' + adUkuranTeks(ukuran) + ' kg)'
      : kantongJenis && !kbAdalah(kantongJenis) && !JENIS_BAHAN_KEMASAN.some((j) => j === kantongJenis) && !kantongLama(kantongJenis) ? 'jenis kantongnya tidak dikenal' : '';
    const pakaiKantong = !!kantongJenis && kantongJumlah > 0; const biayaKantong = pakaiKantong ? Math.round((bukuK(kantongJenis).hppPerPcs || 0) * kantongJumlah) : 0;
    return { ke: i + 1, nama, ukuran, unit, kantongJenis, kantongJumlah, terisi, masalah, sah: terisi && !masalah, kg: adB3(ukuran * unit), biayaKantong, kantongTanpaCacah: !!kantongJenis && !(kantongJumlah > 0),
      kantongLabel: kantongJenis ? adLabelKantong(kantongJenis) : 'tanpa kantong', kantongSisa: kantongJenis ? (bukuK(kantongJenis).sisaPcs || 0) : null, kunci: kunciKemasan(nama, ukuran) }; });
  // paket P5 (A50): timbang sampel isi per baris hasil (boleh kosong). Diisi sebagian / tidak masuk akal = sampelSalah (ditolak saat simpan, angka lain tetap jalan).
  hasil.forEach((h, i) => { const r = (draf.hasil || [])[i] || {}; const kosongU = adKosong(r.sampelUnit), kosongK = adKosong(r.sampelKg); if (kosongU && kosongK) { h.sampel = null; return; }
    const u = adAngka(r.sampelUnit), kg = adB3(adAngka(r.sampelKg)); const S = { unit: u, kg, masalah: '' };
    if (kosongU || kosongK) S.masalah = 'timbang sampel: isi dua-duanya — berapa kantong ditimbang dan berat seluruhnya';
    else if (!(u > 0) || Math.round(u) !== u || !(kg > 0)) S.masalah = 'timbang sampel: jumlah kantong bilangan bulat, beratnya lebih dari 0';
    else if (h.unit > 0 && u > h.unit) S.masalah = 'timbang sampel: ' + u + ' kantong ditimbang, padahal hasilnya cuma ' + h.unit + ' kantong';
    else if (h.ukuran > 0 && (kg / u < h.ukuran * SAMPEL_ISI_RASIO[0] || kg / u > h.ukuran * SAMPEL_ISI_RASIO[1])) S.masalah = 'timbang sampel: rata-rata ' + adKG(kg / u) + ' per kantong ' + adUkuranTeks(h.ukuran) + ' kg tidak masuk akal — tulis berat SELURUH sampel';
    if (!S.masalah && h.ukuran > 0) { S.rata = kg / u; S.selisihKg = S.rata - h.ukuran; S.persen = Math.round(S.selisihKg / h.ukuran * 1000) / 10; S.kurang = S.rata < h.ukuran - SAMPEL_ISI_TOLERANSI_KG; }
    h.sampel = S; });
  const sahB = bahan.filter((b) => b.sah); const sahBK = bahanKemasan.filter((b) => b.sah); const sahH = hasil.filter((h) => h.sah);
  const kgDipakai = adB3(sahB.reduce((a, b) => a + b.kg, 0)); const kgKemasanDipakai = adB3(sahBK.reduce((a, b) => a + b.kg, 0)); const kgMasuk = adB3(kgDipakai + kgKemasanDipakai); const kgJadi = adB3(sahH.reduce((a, h) => a + h.kg, 0));
  const nilaiKarung = sahB.reduce((a, b) => a + b.nilai, 0); const nilaiKemasanBahan = sahBK.reduce((a, b) => a + b.nilai, 0); const nilaiBahan = nilaiKarung + nilaiKemasanBahan;
  // belah kemasan (owner 10 Des 2026): kantong lama yang kembali ke bukunya DIKURANGKAN dari nilai bahan — modal hasil tidak menghitung kantong dua kali
  const kembali = sahBK.filter((b) => b.kembali).map((b) => Object.assign({ ke: b.ke, namaProduk: b.namaProduk, ukuranKemasan: b.ukuranKemasan }, b.kembali));
  // owner 15 Des 2026: karung pemasok yang dituang jadi bahan → karung bekas atas merek asal & ukurannya (satu lembar per karung utuh), dicatat 'kembali' di buku
  // karung bekasnya (harga buku; belum berharga = setelan owner) dan nilainya dikurangkan dari bahan — sama dengan kantong lama yang kembali
  sahB.forEach((b) => { const K = karungBekasDariBahan(b.merk, b.kg); if (!K) return; const hpp = adHargaKB(K.jenis, stokL);
    b.karungBekas = { jenis: K.jenis, n: K.n, label: kbLabel(K.jenis) };
    kembali.push({ ke: b.ke, merkBahan: b.merk, karungBekas: true, merkKb: K.merk, ukuranKg: K.berat, jenis: K.jenis, asal: K.jenis, koleksi: 'stokBahanLiteran', label: kbLabel(K.jenis), jumlah: K.n, hppPerPcs: hpp, nilai: K.n * hpp }); });
  const nilaiKembali = kembali.reduce((a, x) => a + x.nilai, 0); const nilaiBahanBersih = nilaiBahan - nilaiKembali;
  const hppSumberPerKg = kgMasuk > 0 ? nilaiBahanBersih / kgMasuk : 0; const biayaKantong = sahH.reduce((a, h) => a + h.biayaKantong, 0); const upah = adAngka(draf.upah); const total = nilaiBahanBersih + upah + biayaKantong;
  const bagi = bagiBiayaAdukan(sahH.map((h) => ({ ukuranKemasan: h.ukuran, jumlahUnit: h.unit })), total) || [];
  sahH.forEach((h, i) => { h.hppPerUnit = bagi[i]; h.bagian = (bagi[i] || 0) * h.unit; h.hppPerKg = h.ukuran > 0 ? (bagi[i] || 0) / h.ukuran : 0; });
  const butuhKantong = {}; sahH.forEach((h) => { if (h.kantongJenis && h.kantongJumlah > 0) butuhKantong[h.kantongJenis] = (butuhKantong[h.kantongJenis] || 0) + h.kantongJumlah; });
  const kurangKantong = Object.keys(butuhKantong).filter((j) => (bukuK(j).sisaPcs || 0) < butuhKantong[j]).map((j) => ({ jenis: j, label: adLabelKantong(j), butuh: butuhKantong[j], sisa: bukuK(j).sisaPcs || 0 }));
  const butuhBahan = {}; sahB.forEach((b) => { butuhBahan[b.merk] = adB3((butuhBahan[b.merk] || 0) + b.kg); }); const kurangBahan = Object.keys(butuhBahan).filter((m) => (stokK[m].sisaKg || 0) < butuhBahan[m]).map((m) => ({ merk: m, butuh: butuhBahan[m], sisa: Math.round((stokK[m].sisaKg || 0) * 100) / 100 }));
  const butuhKemasan = {}; sahBK.forEach((b) => { butuhKemasan[b.kunci] = (butuhKemasan[b.kunci] || 0) + b.unit; }); const kurangKemasan = Object.keys(butuhKemasan).filter((k) => ((stokM[k] || {}).sisaUnit || 0) < butuhKemasan[k]).map((k) => ({ kunci: k, nama: stokM[k].namaProduk + ' ' + adUkuranTeks(stokM[k].ukuranKemasan) + ' kg', butuh: butuhKemasan[k], sisa: stokM[k].sisaUnit || 0 }));
  const lingkaran = sahBK.map((sk) => sahH.find((h) => h.kunci === kunciKemasan(sk.namaProduk, sk.ukuranKemasan))).filter(Boolean);
  const merkSumber = sahB.length === 0 ? (sahBK.length ? 'DARI KEMASAN JADI: ' + sahBK.map((k) => k.namaProduk + ' ' + k.ukuranKemasan + 'kg').join(' + ') : null) : (sahB.length === 1 ? sahB[0].merk : 'CAMPURAN: ' + sahB.map((s) => s.merk).join(' + '));
  const susutKg = adB3(kgMasuk - kgJadi); const susutPersen = kgMasuk > 0 ? susutKg / kgMasuk * 100 : 0;
  // paket P5 (A50): hasil LEBIH BERAT dari bahannya (berapa pun, juga di bawah 15 %) = tanda; kelas bahan vs label hasil (oplos)
  const lebihBerat = kgMasuk > 0 && kgJadi > kgMasuk + 0.0005;
  const kelas = khCekAdukan(sahB.map((b) => ({ nama: b.merk })).concat(sahBK.map((k) => ({ nama: k.namaProduk, ukuran: k.ukuranKemasan }))), sahH.map((x) => ({ nama: x.nama, ukuran: x.ukuran })));
  const sampelSalah = sahH.filter((x) => x.sampel && x.sampel.masalah); const sampelKurang = sahH.filter((x) => x.sampel && x.sampel.kurang);
  return { lebihBerat, kelas, sampelSalah, sampelKurang, bahan, bahanKemasan, hasil, sahB, sahBK, sahH, kgDipakai, kgKemasanDipakai, kgMasuk, kgJadi, nilaiKarung, nilaiKemasanBahan, nilaiBahan, hppSumberPerKg, biayaKantong, upah, total, susutKg, susutPersen, merkSumber,
    kembali, nilaiKembali, nilaiBahanBersih, tanpaKembali: sahBK.filter((b) => !b.kembali).map((b) => ({ ke: b.ke, namaProduk: b.namaProduk, ukuranKemasan: b.ukuranKemasan, sebab: b.kembaliSebab, awas: b.kembaliAwas })),
    bermasalah: bahan.concat(bahanKemasan, hasil).filter((x) => x.terisi && x.masalah), kurangBahan, kurangKemasan, kurangKantong, kantongTanpaCacah: sahH.filter((h) => h.kantongTanpaCacah), lingkaran,
    teksBahan: sahB.map((b) => adKG(b.kg) + ' ' + b.merk).concat(sahBK.map((k) => k.unit + ' × ' + k.namaProduk + ' ' + adUkuranTeks(k.ukuranKemasan) + ' kg')).join(' + '),
    teksHasil: sahH.map((h) => h.unit + ' × ' + h.nama + ' ' + adUkuranTeks(h.ukuran) + ' kg').join(' + ') };
}
/** Susun dokumen adukan. yakin = {bahan, kemasan, kantongKosong, kantong, susut} — pertanyaan yang sudah dijawab "ya" (dua ketukan), urutan sama dengan simpanProduksi. */
export function susunSimpanAdukan(draf, w, yakin) {
  if (draf && draf.perbaiki) {   // perbaikan: karung tujuan WAJIB dipakai minimal sebanyak kg kemasan yang dibuka (kalau tidak, buku karungnya bertambah tanpa dipakai)
    const P = draf.perbaiki; const pakai = (draf.bahan || []).filter((b) => String(b.merk || '').trim() === P.merk).reduce((a, b) => a + adAngka(b.kg), 0);
    if (pakai + 1e-9 < (Number(P.kg) || 0)) return { tolak: 'Perbaikan ' + (P.nama || '') + ': bahan harus memakai ' + P.merk + ' paling sedikit ' + String(P.kg).replace('.', ',') + ' kg (kemasan yang dibuka ikut di sana) — kembalikan barisnya, atau batal perbaikan' };
  }
  return denganPerbaiki(draf, () => susunSimpanAdukanInti(draf, w, yakin));
}
function susunSimpanAdukanInti(draf, w, yakin) {
  const Y = yakin || {}; const h = hitungAdukan(draf);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(draf.tanggal || ''))) return { tolak: 'Tanggal adukannya belum benar' };
  const kunciTgl = tolakKunciTanggal(draf.tanggal, 'adukan tidak bisa dicatat di bulan itu; catat bertanggal hari ini'); if (kunciTgl) return { tolak: kunciTgl };   // putaran 25
  if (h.bermasalah.length) { const x = h.bermasalah[0]; return { tolak: 'Baris ' + x.ke + (x.merk || x.nama || x.namaProduk ? ' (' + (x.merk || x.nama || x.namaProduk) + ')' : '') + ': ' + x.masalah + ' — lengkapi atau kosongkan barisnya' }; }
  if (!h.sahB.length && !h.sahBK.length) return { tolak: 'Isi minimal satu bahan — karung dari gudang (nama + kg) atau kemasan jadi yang dibongkar' };
  if (!h.sahH.length) return { tolak: 'Isi minimal satu baris hasil: nama, ukuran, dan jumlah unit' };
  // putaran 23c: akun bukan-owner — batas sekali kirim ke server (draf.batasHasil dari akses.js; 0 = owner). alat-uji/peta_akses.py --kiriman
  if (Number(draf.batasHasil) > 0 && h.sahH.length > Number(draf.batasHasil)) return { tolak: 'Satu adukan paling banyak ' + draf.batasHasil + ' baris hasil untuk akun bukan-owner — batas sekali kirim ke server. Simpan ' + draf.batasHasil + ' baris dulu, sisanya jadi adukan kedua.' };
  if (h.lingkaran.length) { const x = h.lingkaran[0]; return { tolak: 'Ditolak: ' + x.nama + ' ' + adUkuranTeks(x.ukuran) + ' kg dipakai sebagai BAHAN sekaligus jadi HASIL — itu memutar stok tanpa arti. Ukuran yang berbeda boleh' }; }
  if (h.upah < 0) return { tolak: 'Upah kemas tidak boleh minus' };
  if (h.sampelSalah.length) { const x = h.sampelSalah[0]; return { tolak: 'Baris ' + x.ke + ' (' + x.nama + ' ' + adUkuranTeks(x.ukuran) + ' kg): ' + x.sampel.masalah + ' — lengkapi atau kosongkan sampelnya' }; }
  // paket P5 (owner 27 Nov 2026, A50): OPLOS DITAHAN — akun staf (batasHasil > 0 = bukan owner, akses.js) tidak bisa menyimpan; owner dua ketukan + alasan
  const bukanOwnerAd = Number(draf.batasHasil) > 0; const alasanOplos = String(draf.alasanOplos || '').replace(/\s+/g, ' ').trim().slice(0, 160);
  if (h.kelas.status === 'oplos') {
    if (bukanOwnerAd) return { tolak: 'DITAHAN — ' + h.kelas.teks + '. Bahan berkelas lebih rendah dari label hasilnya tidak boleh dikemas begitu (keputusan owner). Ganti bahannya / labelnya, atau minta owner yang menyimpan.', ditahan: true };
    if (!Y.oplos) return { tolak: h.kelas.teks + '. Bahan berkelas lebih rendah dari label = oplos. Tulis alasannya di kotak oplos, lalu ketuk sekali lagi kalau tetap disimpan (adukan ini ditandai merah di laporan).', perluYakin: 'oplos' };
    if (alasanOplos.length < OPLOS_ALASAN_MIN) return { tolak: 'Tulis alasan menyimpan adukan oplos ini (minimal ' + OPLOS_ALASAN_MIN + ' huruf) di kotak oplos', perluYakin: 'oplos' };
  }
  if (!(h.kgJadi > 0)) return { tolak: 'Total kg hasil nol — biayanya tidak bisa dibagi per baris' };
  if (h.kurangBahan.length && !Y.bahan) { const x = h.kurangBahan[0]; return { tolak: 'Stok ' + x.merk + ' menurut buku cuma ' + adKG(x.sisa) + ', adukan ini pakai ' + adKG(x.butuh) + ' — ketuk sekali lagi kalau tetap disimpan (stok bisa jadi minus)', perluYakin: 'bahan' }; }
  if (h.kurangKemasan.length && !Y.kemasan) { const x = h.kurangKemasan[0]; return { tolak: 'Stok ' + x.nama + ' cuma sisa ' + x.sisa + ' unit, adukan ini membongkar ' + x.butuh + ' unit — ketuk sekali lagi kalau tetap disimpan (stok bisa jadi minus)', perluYakin: 'kemasan' }; }
  if (h.kantongTanpaCacah.length && !Y.kantongKosong) { const x = h.kantongTanpaCacah[0]; return { tolak: 'Baris ' + x.ke + ' (' + x.nama + ' ' + adUkuranTeks(x.ukuran) + ' kg) memilih kantong ' + x.kantongLabel + ' tapi jumlah lembarnya kosong — kalau disimpan begini kantongnya terhitung GRATIS: biayanya tidak masuk modal, stoknya tidak turun, dan margin adukan ini terbaca lebih baik dari kenyataan. Isi lembarnya, pilih "tanpa kantong", atau ketuk sekali lagi', perluYakin: 'kantongKosong' }; }
  if (h.kurangKantong.length && !Y.kantong) { const x = h.kurangKantong[0]; return { tolak: 'Stok kantong ' + x.label + ' cuma sisa ' + x.sisa + ' lembar, adukan ini butuh ' + x.butuh + ' — ketuk sekali lagi kalau tetap disimpan (stok kantong bisa minus, catat belanja kantongnya nanti)', perluYakin: 'kantong' }; }
  // putaran 31.3: adukan bertanggal sebelum cocokkan terakhir bahan karungnya / kemasan yang dibongkar / kemasan hasilnya → dua ketukan (buku terpotong dua kali)
  const mundur = ckKalimatMundur(draf.tanggal, h.sahB.map((b) => ({ nama: b.merk, cocok: ckCocokTerakhir(b.merk) })).concat(h.sahBK.map((b) => ({ nama: b.namaProduk + ' ' + b.ukuranKemasan + ' kg', cocok: ckCocokTerakhirKemasan(b.namaProduk, b.ukuranKemasan) }))).concat(h.sahH.map((x) => ({ nama: x.nama + ' ' + x.ukuran + ' kg', cocok: ckCocokTerakhirKemasan(x.nama, x.ukuran) }))), 'adukan');
  if (mundur && !Y.mundur) return { tolak: mundur, perluYakin: 'mundur' };
  if (h.kgMasuk > 0 && Math.abs(h.kgJadi - h.kgMasuk) > h.kgMasuk * BATAS_SUSUT_ADUKAN && !Y.susut) return { tolak: 'Bahan ' + adKG(h.kgMasuk) + ' tapi hasil ' + adKG(h.kgJadi) + ' (selisih lebih dari ' + Math.round(BATAS_SUSUT_ADUKAN * 100) + ' % — susut besar atau salah ketik). Ketuk sekali lagi kalau memang begitu', perluYakin: 'susut' };
  const batchId = w.idUnik(); const dokumen = [];
  h.sahH.forEach((x, i) => {
    const id = i === 0 ? batchId : w.idUnik();
    dokumen.push({ koleksi: 'produksiKemasan', data: Object.assign({ id, tanggal: draf.tanggal, jam: w.jam, merkSumber: h.merkSumber, namaProduk: x.nama, ukuranKemasan: x.ukuran, jumlahUnit: x.unit,
      biayaKemasan: x.biayaKantong, upahRepacking: i === 0 ? h.upah : 0, kantongJenis: x.kantongJenis || null, kantongJumlah: x.kantongJumlah || 0, hppSumberPerKgDipakai: h.hppSumberPerKg, hppPerUnit: x.hppPerUnit,
      sumberList: i === 0 ? h.sahB.map((b) => ({ merk: b.merk, kg: b.kg })) : [], kgDipakai: i === 0 ? h.kgDipakai : 0,
      sumberKemasanList: i === 0 ? h.sahBK.map((k) => ({ namaProduk: k.namaProduk, ukuranKemasan: k.ukuranKemasan, unit: k.unit, hppPerUnitSaatDipakai: Math.round(k.hpp) })) : [], kgKemasanDipakai: i === 0 ? h.kgKemasanDipakai : 0,
      batchProduksi: batchId, barisKe: i + 1, jumlahBaris: h.sahH.length, jadiKarungUtuh: false, merkTujuan: null },
      // paket P5 (A50): kolom tambahan HANYA bila ada — sampel isi baris ini; oplos yang disimpan owner (dokumen pertama). Mesin tidak membacanya.
      x.sampel && !x.sampel.masalah ? { sampelIsi: { unit: x.sampel.unit, kg: x.sampel.kg } } : {},
      i === 0 && h.kelas.status === 'oplos' ? { oplos: { teks: h.kelas.teks.slice(0, 300), alasan: alasanOplos } } : {}) });
    if (x.kantongJenis && x.kantongJumlah > 0) dokumen.push({ koleksi: kbAdalah(x.kantongJenis) ? 'stokBahanLiteran' : 'stokBahanKemasan', data: { id: id + 1, tipe: 'pakai', jenis: x.kantongJenis, jumlah: x.kantongJumlah, hargaTotal: 0, tanggal: draf.tanggal, catatan: 'Otomatis dari produksi id ' + id } });   // owner 15 Des: karung bekas di stokBahanLiteran
  });
  // belah kemasan (owner 10 Des 2026): kantong lama kemasan yang dibongkar KEMBALI ke bukunya — satu dokumen per baris kemasan dibongkar (tipe 'kembali',
  // jumlah = unit, hargaTotal = jumlah × modal per lembar sekarang), menunjuk adukannya (batchProduksi) supaya hapus adukan ikut mencabutnya. Id tidak boleh
  // bertabrakan dengan pemakaian kantong (id produksi + 1) di kiriman yang sama.
  const idPakai = {}; dokumen.forEach((d) => { if (d.koleksi !== 'produksiKemasan') idPakai[String(d.data.id)] = 1; });
  h.kembali.forEach((K) => { let id = w.idUnik(); while (idPakai[String(id)]) id = w.idUnik(); idPakai[String(id)] = 1;
    dokumen.push({ koleksi: K.koleksi, data: Object.assign({ id, tipe: KEMBALI_TIPE, jenis: K.jenis, jumlah: K.jumlah, hargaTotal: K.nilai, tanggal: draf.tanggal, jam: w.jam, batchProduksi: batchId,
      catatan: K.karungBekas ? 'Karung bekas lahir dari adukan id ' + batchId + ': ' + K.jumlah + ' × karung ' + K.merkKb + ' ' + adUkuranTeks(K.ukuranKg) + ' kg dituang jadi bahan'
        : 'Kantong lama kembali dari adukan id ' + batchId + ': ' + K.jumlah + ' × ' + K.namaProduk + ' ' + adUkuranTeks(K.ukuranKemasan) + ' kg dibongkar' },
      K.karungBekas ? { merkKb: K.merkKb, ukuranKg: K.ukuranKg } : {}) }); });   // owner 15 Des: karung bekas per merek & ukuran
  // putaran 27 (Bagian 3): hasil kemasan yang DIARSIPKAN dipulihkan di kiriman yang sama (disebut di kabar) — barangnya ada lagi
  const arsipAd = arPeta(); const pulihAd = h.sahH.map((x) => arKunciKemasan(x.nama, x.ukuran)).filter((k, i, a) => arsipAd[k] && a.indexOf(k) === i); const dpAd = arDokPulihBanyak(pulihAd, w); if (dpAd) dokumen.push(dpAd);
  // belah kemasan: akun bukan-owner (tablet) — kantong kembali paling banyak KEMBALI_MAKS_STAF lembar per baris (rules v30) dan seluruh kiriman muat
  // batas sekali kirim (draf.batasDok dari akses.js batasDokumenKirim; dokumen kantong kembali ikut dihitung)
  if (bukanOwnerAd) { const lewat = h.kembali.find((K) => K.jumlah > KEMBALI_MAKS_STAF); if (lewat) return { tolak: 'Dari tablet, satu baris bongkar paling banyak ' + KEMBALI_MAKS_STAF + ' unit (' + lewat.namaProduk + ' ' + adUkuranTeks(lewat.ukuranKemasan) + ' kg: ' + lewat.jumlah + ' unit) — pecah jadi dua baris / dua adukan' }; }
  if (Number(draf.batasDok) > 0 && dokumen.length > Number(draf.batasDok)) return { tolak: 'Adukan ini ' + dokumen.length + ' catatan (hasil, kantong dipakai, kantong lama kembali), batas sekali kirim akun bukan-owner ' + draf.batasDok + ' — kurangi baris hasil / kemasan yang dibongkar, sisanya jadi adukan kedua' };
  // putaran 25: adukan bertanggal bulan lalu (di luar masa tenggang) — tiap catatan diperiksa kunci di server; satu adukan tidak boleh butuh lebih dari 18 pemeriksaan
  const g = butuhGet(dokumen); if (g > KP_BATAS_GET) return { tolak: 'Adukan bertanggal bulan lalu menyentuh ' + g + ' catatan (batas ' + KP_BATAS_GET + ' sekali kirim) — pecah jadi dua adukan, atau catat bertanggal hari ini' };
  const modalTeks = h.sahH.map((x) => x.nama + ' ' + adUkuranTeks(x.ukuran) + ' kg ' + RP(Math.round(x.hppPerUnit)) + '/unit').join(' · ');
  return { dokumen, hitung: h, batchId, patch: { kabar: 'Adukan tersimpan: ' + h.teksBahan + ' → ' + h.teksHasil + ' · biaya ' + RP(Math.round(h.total)) + ' (bahan ' + RP(Math.round(h.nilaiBahan)) + (h.nilaiKembali ? ' − ' + kataKembali(h.kembali) + ' ' + RP(h.nilaiKembali) : '') + (h.biayaKantong ? ' + kantong ' + RP(h.biayaKantong) : '') + (h.upah ? ' + upah ' + RP(h.upah) : '') + ') → modal ' + modalTeks
    + (h.susutKg > 0 ? ' · susut ' + adKG(h.susutKg) + ' terserap ke modal hasil' : '') + (h.lebihBerat ? ' · HASIL LEBIH BERAT ' + adKG(h.kgJadi - h.kgMasuk) + ' dari bahannya (ditandai)' : '')
    + (h.sampelKurang.length ? ' · KURANG ISI menurut sampel: ' + h.sampelKurang.map((x) => x.nama + ' ' + adUkuranTeks(x.ukuran) + ' kg rata-rata ' + adKG(x.sampel.rata)).join(', ') : '') + (h.kelas.status === 'oplos' ? ' · OPLOS (disimpan owner: ' + alasanOplos + ')' : '') + '. Stok karung/kemasan asal turun, stok kemasan jadi naik' + (h.biayaKantong ? ', stok kantong turun' : '') + (h.kembali.some((K) => !K.karungBekas) ? ', kantong lama kembali ke bukunya: ' + h.kembali.filter((K) => !K.karungBekas).map((K) => K.jumlah + ' × ' + K.label).join(', ') : '')
    + (h.kembali.some((K) => K.karungBekas) ? ', karung bekas lahir dari karung yang dituang: ' + h.kembali.filter((K) => K.karungBekas).map((K) => K.jumlah + ' × ' + K.label).join(', ') : '') + '. Kas tidak bergerak.'
    + (dpAd ? ' Dipulihkan dari arsip: ' + pulihAd.map((k) => k.slice(2).replace('|', ' ') + ' kg').join(', ') + '.' : ''), kabarAwas: h.kelas.status === 'oplos' || h.sampelKurang.length > 0 || h.lebihBerat } };
}

// ====================== BUKU ADUKAN: rincian, koreksi, hapus ======================
const adKelompok = () => { const kel = {}; ambilProduksi().forEach((p) => { const k = String(p.batchProduksi || p.id); if (!kel[k]) kel[k] = []; kel[k].push(p); }); return kel; };
/** putaran 25: '' atau kalimat "Bulan X terkunci — …" bila salah satu baris adukan jatuh di bulan terkunci. */
const adBertahap = (r) => { if (r.kelompok) r.kelompok[r.kelompok.length - 1].dokumen = r.dokumen; return r; };
const adKunci = (batch, pembalik) => (adKelompok()[String(batch)] || []).map((p) => tolakKunci('produksiKemasan', p, pembalik)).find(Boolean) || '';
const adBerlaku = (semua) => semua.filter((p) => !p.dikoreksiOleh).sort((a, b) => (a.barisKe || 0) - (b.barisKe || 0) || (Number(a.id) || 0) - (Number(b.id) || 0));
const adPertama = (baris) => baris.find((p) => (Array.isArray(p.sumberList) && p.sumberList.length) || (Array.isArray(p.sumberKemasanList) && p.sumberKemasanList.length) || p.kgDipakai > 0) || baris[0];
const adTeksBahan = (p) => { if (!p) return ''; const a = (Array.isArray(p.sumberList) && p.sumberList.length ? p.sumberList.map((s) => adKG(s.kg || 0) + ' ' + s.merk) : (p.merkSumber && !/^(CAMPURAN|DARI KEMASAN JADI)/.test(p.merkSumber) && p.kgDipakai > 0 ? [adKG(p.kgDipakai) + ' ' + p.merkSumber] : []))
  .concat((p.sumberKemasanList || []).map((k) => (k.unit || 0) + ' × ' + k.namaProduk + ' ' + adUkuranTeks(k.ukuranKemasan) + ' kg')); return a.join(' + ') || (p.merkSumber || '—'); };
const adTeksHasil = (baris) => baris.map((x) => (x.jumlahUnit || 0) + ' × ' + (x.namaProduk || '') + ' ' + adUkuranTeks(x.ukuranKemasan) + ' kg').join(' + ');
const adTotal = (baris) => baris.reduce((a, x) => a + (x.hppPerUnit || 0) * (x.jumlahUnit || 0), 0);
/** Buku adukan: satu kartu per adukan (baris seadukan digabung), terbaru dulu. Beli jadi dari kedatangan & pindah buku takar tidak ikut (milik layar lain). */
export function daftarAdukan(n) {
  const kel = adKelompok();
  const out = Object.keys(kel).map((k) => { const baris = adBerlaku(kel[k]); if (!baris.length) return null; const p1 = adPertama(baris); const jenis = adJenisProduksi(p1); if (jenis === 'beliJadi' || jenis === 'pindahBuku') return null;
    return { batch: k, tanggal: p1.tanggal || '', jam: p1.jam || '', jenis, bahanTeks: jenis === 'rework' ? 'dari karantina' : adTeksBahan(p1), hasilTeks: adTeksHasil(baris), total: Math.round(adTotal(baris)), baris: baris.length, dikoreksi: baris.some((x) => x.koreksiDari), kgMasuk: adB3((p1.kgDipakai || 0) + (p1.kgKemasanDipakai || 0)), kgJadi: adB3(baris.reduce((a, x) => a + (x.ukuranKemasan || 0) * (x.jumlahUnit || 0), 0)) }; }).filter(Boolean);
  return out.sort((a, b) => b.tanggal.localeCompare(a.tanggal) || b.jam.localeCompare(a.jam) || (Number(b.batch) || 0) - (Number(a.batch) || 0)).slice(0, n || 20);
}
/** Rincian satu adukan: biaya (bahan / kantong / upah / total tercatat), pembagian per hasil, timbangan kg, bisa dihapus atau tidak, riwayat koreksi. */
export function rincianAdukan(batch) {
  const semua = adKelompok()[String(batch)] || []; const baris = adBerlaku(semua); if (!baris.length) return null;
  const p1 = adPertama(baris); const jenis = adJenisProduksi(p1); const stokM = ingatStokKemasan();
  const kgMasuk = adB3((p1.kgDipakai || 0) + (p1.kgKemasanDipakai || 0)); const kgJadi = adB3(baris.reduce((a, x) => a + (x.ukuranKemasan || 0) * (x.jumlahUnit || 0), 0));
  const bahanRp = (p1.hppSumberPerKgDipakai || 0) * kgMasuk; const kantongRp = baris.reduce((a, x) => a + (x.biayaKemasan || 0), 0); const upahRp = baris.reduce((a, x) => a + (x.upahRepacking || 0), 0); const total = adTotal(baris);
  // belah kemasan (owner 10 Des 2026): kantong lama yang kembali ke bukunya karena adukan ini — nilainya sudah DIKURANGKAN dari bahan (hppSumberPerKgDipakai).
  // bahanKotor = SELURUH bahan (karung gudang + kemasan dibongkar) sebelum dikurangi kantong kembali — bukan nilai kemasan dibongkar saja (adukan campuran).
  const kembali = kembaliAdukan(batch).map((d) => ({ id: d.id, koleksi: d.koleksi, jenis: d.jenis, label: adNamaKantong(d.jenis), karungBekas: !!d.merkKb, jumlah: Number(d.jumlah) || 0, nilai: Number(d.hargaTotal) || 0 }));
  const kembaliRp = kembali.reduce((a, x) => a + x.nilai, 0);
  // SCM-4: hapus mencabut SEMUA baris seadukan sekaligus — baris hasil berkunci sama (nama + ukuran sama, kantong beda; sah) dijumlah per kunci dulu
  // sebelum dibandingkan dengan sisa buku kemasan. Dulu tiap baris (10) dibanding sisa (15) → lolos, padahal yang dicabut 20.
  const perKunci = {}; baris.forEach((x) => { const k = kunciKemasan(x.namaProduk, x.ukuranKemasan); if (!perKunci[k]) perKunci[k] = { nama: x.namaProduk || '', ukuran: x.ukuranKemasan, unit: 0 }; perKunci[k].unit += x.jumlahUnit || 0; });
  Object.keys(perKunci).forEach((k) => { const P = perKunci[k]; P.sisa = (stokM[k] || {}).sisaUnit || 0; P.kurang = Math.max(0, P.unit - P.sisa); });
  const hasil = baris.map((x) => { const P = perKunci[kunciKemasan(x.namaProduk, x.ukuranKemasan)];
    return { id: x.id, nama: x.namaProduk || '', ukuran: x.ukuranKemasan, unit: x.jumlahUnit || 0, hppPerUnit: x.hppPerUnit || 0, bagian: (x.hppPerUnit || 0) * (x.jumlahUnit || 0), kantong: x.kantongJenis ? adLabelKantong(x.kantongJenis) + (x.kantongJumlah ? ' × ' + x.kantongJumlah : '') : 'tanpa kantong', sisaKini: P.sisa, kurangBilaDihapus: P.kurang }; });
  const tersangkut = Object.keys(perKunci).map((k) => perKunci[k]).filter((P) => P.kurang > 0);
  // tinjauan belah kemasan (10 Des 2026): kantong lama yang kembali karena adukan ini sudah TERPAKAI LAGI → hapus membuat buku kantongnya minus. Ditolak, sama
  // dengan hapus beli kantong (stok-kantong-logika susunHapusBeli) & SCM-4 di atas. Bersih per jenis: − kantong kembali + pemakaian kantong adukan ini (id + 1).
  // owner 15 Des 2026: karung bekas (kantong hasil & yang lahir dari bahan) di buku literan — sisa & pemakaiannya dibaca dari stokBahanLiteran
  const stokB = hitungStokBahanKemasan(); const stokL = hitungStokBahanLiteran(); const sisaK = (j) => (kbAdalah(j) ? Math.round(Number((stokL[j] || {}).sisaPcs) || 0) : (stokB[j] || {}).sisaPcs || 0); const bersihK = {}; const kembaliK = {};
  kembali.forEach((x) => { bersihK[x.jenis] = (bersihK[x.jenis] || 0) - x.jumlah; kembaliK[x.jenis] = (kembaliK[x.jenis] || 0) + x.jumlah; });
  const idPakaiAd = {}; semua.forEach((p) => { idPakaiAd[String(p.id + 1)] = 1; });
  if (kembali.length) ambilBahanKemasan().concat(ambilBahanLiteran()).forEach((d) => { if (d.tipe === 'pakai' && idPakaiAd[String(d.id)] && bersihK[d.jenis] !== undefined) bersihK[d.jenis] += Number(d.jumlah) || 0; });
  const kantongMinus = Object.keys(bersihK).map((j) => ({ jenis: j, label: adNamaKantong(j), kembali: kembaliK[j], sisa: sisaK(j), ubah: bersihK[j] }))
    .filter((x) => x.ubah < 0 && x.sisa + x.ubah < 0).map((x) => Object.assign(x, { minus: -(x.sisa + x.ubah), terpakai: Math.min(x.kembali, -(x.sisa + x.ubah)) }));
  const takBisa = jenis === 'rework' ? 'hasil rework dari karantina — keputusannya ada di tab Karantina, bukan di sini' : jenis === 'gabungKarung' ? 'catatan lama gabung-karung (Agu 2026) sengaja dibiarkan' : jenis !== 'adukan' ? 'bukan adukan' : '';
  const takBisaHapus = takBisa || [tersangkut.length ? tersangkut.map((P) => P.nama + ' ' + adUkuranTeks(P.ukuran) + ' kg: ' + P.kurang + ' dari ' + P.unit + ' unit sudah terjual/terpakai').join('; ') + ' — kalau dihapus stok kemasan jadi minus; koreksi biayanya saja' : '',
    kantongMinus.length ? kantongMinus.map((x) => x.label + ': ' + x.terpakai + ' dari ' + x.kembali + ' lembar yang kembali dari adukan ini sudah terpakai lagi (sisa buku ' + x.sisa + ')').join('; ') + ' — kalau dihapus, buku kantongnya jadi minus ' + kantongMinus.map((x) => x.minus + ' lembar').join(' / ') + '; koreksi biayanya saja, atau catat beli / cocokkan kantongnya dulu' : ''].filter(Boolean).join('; ');
  const riwayat = semua.filter((x) => x.koreksiDari || x.dikoreksiOleh).sort((a, b) => String(a.dikoreksiPada || '').localeCompare(String(b.dikoreksiPada || ''))).filter((x) => x.koreksiDari)
    .map((x) => ({ pada: waktuSetempat(x.dikoreksiPada), alasan: x.alasanKoreksi || '', hppPerUnit: x.hppPerUnit || 0, nama: (x.namaProduk || '') + ' ' + adUkuranTeks(x.ukuranKemasan) + ' kg' }));
  return { batch: String(batch), tanggal: p1.tanggal || '', jam: p1.jam || '', jenis, bahanTeks: jenis === 'rework' ? 'dari karantina (' + (p1.catatan || '') + ')' : adTeksBahan(p1), hasilTeks: adTeksHasil(baris), jumlahBaris: p1.jumlahBaris || baris.length, barisBerlaku: baris.length,
    biaya: { bahan: bahanRp, kantong: kantongRp, upah: upahRp, total, terhitung: bahanRp + kantongRp + upahRp, kembali: kembaliRp, bahanKotor: bahanRp + kembaliRp }, kembali, kantongMinus, hasil, kgMasuk, kgJadi, susutKg: adB3(kgMasuk - kgJadi), bisaKoreksi: !takBisa, bisaHapus: !takBisaHapus, takBisaHapus, takBisaKoreksi: takBisa, riwayat, dikoreksi: baris.some((x) => x.koreksiDari) };
}
/** Koreksi SATU KESATUAN: total biaya yang benar → dibagi ulang ke semua baris (simpanKoreksiHpp cabang adukan); alasan wajib. */
export function susunKoreksiAdukan(batch, totalBaru, alasan, w) {
  const r = rincianAdukan(batch); if (!r) return { tolak: 'Adukan itu sudah tidak ada' };
  const kunci = adKunci(batch, 'biaya adukan ini tidak bisa dikoreksi; modal per unitnya tetap seperti tercatat (keputusan owner K2)'); if (kunci) return { tolak: kunci };   // putaran 25
  if (!r.bisaKoreksi) return { tolak: 'Koreksi ditolak: ' + r.takBisaKoreksi };
  const baris = adBerlaku(adKelompok()[String(batch)] || []);
  if (baris.length !== r.jumlahBaris) return { tolak: 'Koreksi ditolak: adukan ini seharusnya punya ' + r.jumlahBaris + ' baris hasil, yang masih berlaku cuma ' + baris.length + ' — sebagian sudah dikoreksi/dihapus sendiri-sendiri di sistem lama, biayanya tidak bisa dibagi ulang dengan benar. Hapus seluruh adukan lalu catat ulang' };
  if (adKosong(totalBaru)) return { tolak: 'Ketik total biaya adukan yang benar' };
  const total = adAngka(totalBaru); if (!(total >= 0)) return { tolak: 'Total biaya adukan tidak boleh minus' };
  if (adKosong(alasan)) return { tolak: 'Koreksi butuh alasan (mis. lupa upah kemas) — supaya jejaknya bisa dibaca nanti' };
  const bagi = bagiBiayaAdukan(baris, total); if (!bagi) return { tolak: 'Total kg hasil adukan ini nol — biayanya tidak bisa dibagi per baris' };
  const totalLama = Math.round(r.biaya.total); if (Math.round(total) === totalLama) return { tolak: 'Total biayanya sama dengan yang tercatat (' + RP(totalLama) + ') — tidak ada yang perlu dikoreksi' };
  const dokumen = [];
  baris.forEach((x, i) => { const idBaru = w.idUnik(); const pengganti = Object.assign({}, x, { id: idBaru, hppPerUnit: bagi[i], koreksiDari: x.id, alasanKoreksi: String(alasan).trim(), dikoreksiPada: w.kini }); delete pengganti.dikoreksiOleh;
    dokumen.push({ koleksi: 'produksiKemasan', data: pengganti }); dokumen.push({ koleksi: 'produksiKemasan', data: Object.assign({}, x, { dikoreksiOleh: idBaru, alasanKoreksi: String(alasan).trim() }) }); });
  const pratinjau = baris.map((x, i) => ({ nama: (x.namaProduk || '') + ' ' + adUkuranTeks(x.ukuranKemasan) + ' kg × ' + (x.jumlahUnit || 0), lama: x.hppPerUnit || 0, baru: bagi[i] }));
  // putaran 25: adukan besar bulan lalu (> 18 pemeriksaan kunci) dikirim BERTAHAP — satu kelompok per hasil (pengganti + asal yang ditandai, tak pernah terbelah)
  const kelompok = butuhGet(dokumen) > KP_BATAS_GET ? baris.map((x, i) => ({ dokumen: dokumen.slice(i * 2, i * 2 + 2), hapus: [] })) : null;
  return { dokumen, kelompok, pratinjau, patch: { kabar: 'Adukan dikoreksi satu kesatuan: total biaya ' + RP(totalLama) + ' → ' + RP(Math.round(total)) + ' (' + String(alasan).trim() + '); modal per unit dibagi ulang: ' + pratinjau.map((p) => p.nama + ' ' + RP(Math.round(p.baru))).join(' · ') + '. Nilai stok kemasan & margin penjualan berikutnya ikut berubah; kas tidak.', kabarAwas: false } };
}
/** Pratinjau pembagian ulang untuk total yang sedang diketik (tanpa menulis). */
export function pratinjauKoreksiAdukan(batch, totalBaru) {
  const baris = adBerlaku(adKelompok()[String(batch)] || []); if (!baris.length || adKosong(totalBaru)) return [];
  const bagi = bagiBiayaAdukan(baris, adAngka(totalBaru)); if (!bagi) return [];
  return baris.map((x, i) => ({ nama: (x.namaProduk || '') + ' ' + adUkuranTeks(x.ukuranKemasan) + ' kg × ' + (x.jumlahUnit || 0), lama: x.hppPerUnit || 0, baru: bagi[i] }));
}
/** Hapus SELURUH adukan (semua dokumen seadukan + pasangan kantong id + 1), jejak ke bukuHapus; ditolak bila hasilnya sudah terjual/terpakai. */
export function susunHapusAdukan(batch, alasan, w) {
  const r = rincianAdukan(batch); if (!r) return { tolak: 'Adukan itu sudah tidak ada' };
  const kunci = adKunci(batch, 'adukan ini tidak bisa dihapus. Hasil yang tidak pernah jadi: Stok › Cocokkan HARI INI (kemasan turun, beras bahan naik)'); if (kunci) return { tolak: kunci, pembalik: 'cocok' };   // putaran 25
  if (!r.bisaHapus) return { tolak: 'Hapus ditolak: ' + r.takBisaHapus };
  if (adKosong(alasan)) return { tolak: 'Hapus adukan butuh alasan — supaya jejaknya bisa dibaca nanti' };
  const semua = adKelompok()[String(batch)] || [];
  const hapus = []; semua.forEach((p) => { hapus.push({ koleksi: 'produksiKemasan', id: p.id }); hapus.push({ koleksi: 'stokBahanKemasan', id: p.id + 1 }); });
  // belah kemasan (owner 10 Des 2026): kantong lama yang kembali karena adukan ini ikut dicabut — kemasan yang dibongkar utuh lagi bersama kantongnya
  const hapusKembali = r.kembali.map((x) => ({ koleksi: x.koleksi, id: x.id })); hapusKembali.forEach((x) => hapus.push(x));
  const kelompok = butuhGet([], hapus) > KP_BATAS_GET ? (hapusKembali.length ? [{ dokumen: [], hapus: hapusKembali }] : []).concat(semua.map((p) => ({ dokumen: [], hapus: [{ koleksi: 'produksiKemasan', id: p.id }, { koleksi: 'stokBahanKemasan', id: p.id + 1 }] }))) : null;   // putaran 25: bertahap per hasil; jejak buku hapus ikut kiriman terakhir
  return adBertahap({ hapus, kelompok, dokumen: [{ koleksi: 'bukuHapus', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, koleksi: 'produksiKemasan', idDok: String(batch), tanggalDok: r.tanggal, pemasok: '', ringkas: 'adukan ' + r.bahanTeks + ' → ' + r.hasilTeks + ' · ' + RP(Math.round(r.biaya.total)), alasan: String(alasan).trim(), pasangan: semua.length } }],
    patch: { kabar: 'Adukan ' + r.tanggal + ' dihapus (' + String(alasan).trim() + '): ' + r.bahanTeks + ' kembali ke stok asal, ' + r.hasilTeks + ' dicabut dari stok kemasan' + (r.biaya.kantong ? ', kantongnya kembali' : '') + (r.kembali.length ? ', kantong lama yang kembali dicabut lagi (' + r.kembali.map((x) => x.jumlah + ' × ' + x.label).join(', ') + ')' : '') + ' — jejaknya tetap di buku hapus', kabarAwas: false } });
}
