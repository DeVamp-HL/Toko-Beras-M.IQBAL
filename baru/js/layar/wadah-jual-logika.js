// WADAH DIJUAL — logika (tanpa DOM). Keputusan owner 17 Sep 2026: di layar Jual, kantong kemasan & karung bekas adalah BARANG
// DAGANGAN — tiap lembar jadi baris nota dengan harga jualnya sendiri dan menambah omzet; di Produksi ia tetap BIAYA (HPP).
// Sistem lama mencatat wadah HANYA sebagai biaya (biayaKemasanLiteran → hppTotalSaatJual), nol yang pernah ditagih.
//
// Yang dipegang di sini:
//  - jenis wadah = kunci koleksi bahan sistem lama (stokBahanKemasan: '5kg_kembangbmw' …; stokBahanLiteran: paperbag5l/10l, karungbekas),
//    supaya stok & modalnya dibaca mesin beku yang sama (hitungStokBahanKemasan / hitungStokBahanLiteran) dan penjualannya
//    mengurangi buku kantong lewat dokumen `pakai` — pola yang sama dengan kantong literan (id nota + 1);
//  - HARGA JUAL per lembar = katalog BARU `hargaWadah` (id = jenis) yang diatur owner; yang belum punya harga TIDAK tampil di rak
//    (bukan tampil Rp0); lantai Rp100/lembar karena pernah Rp1.000/1.000 lembar tercatat jadi Rp1 per lembar;
//  - modal per lembar dibaca dari buku: kantong = rata-rata beli; paper bag/karung bekas = harga efektif yang sama dengan biaya
//    literan (hargaBahanLiteranEfektif). Wadah yang belum pernah dibeli TIDAK punya modal Rp0 — ia tidak punya modal, jadi baris
//    notanya ditulis TANPA hppTotalSaatJual dan mesin laba menaruhnya di "tanpa HPP" (bukan margin 100 %);
//  - karung bekas = HASIL SAMPING (tidak pernah dibeli, lahir dari literan & adukan): tidak dibatasi buku, bukunya tetap dipotong.
import { hitungStokBahanKemasan, hitungStokBahanLiteran } from '../mesin/beku.js';
import { LABEL_BAHAN_KEMASAN, LABEL_BAHAN_LITERAN, JENIS_BAHAN_KEMASAN, HARGA_AWAL_BAHAN_LITERAN, hargaBahanLiteranEfektif } from '../mesin/pembantu.js';
import { ambilHargaWadah } from '../data/toko.js';
import { RP } from '../inti/format.js';
// owner 10 Des 2026: karung bekas GRATIS dari tablet — hitungan lembar yang sudah tercatat hari itu (satu rumus format.js lembarKarungGratis)
import { ambilPenjualan, ingatPerVersi } from '../data/toko.js';
import { lembarKarungGratis } from '../inti/format.js';
// owner 15 Des 2026: karung bekas per merek & ukuran — tiap buku jadi tombol sendiri di rak (kasir pilih merek & ukuran)
import { KB_CAMPUR, kbAdalah, kbDaftar, kbLabel, kbMerek, kbUkuran } from './karung-bekas-logika.js';

export const WJ_LANTAI_LEMBAR = 100;                 // harga per LEMBAR di bawah ini hampir pasti salah satuan (kejadian Rp1/lembar)
export const WJ_HASIL_SAMPING = ['karungbekas'];     // tidak pernah dibeli — tidak dibatasi buku
const MUAT_LITERAN = { paperbag5l: 4, paperbag10l: 8, karungbekas: 25 };   // kg beras yang muat, untuk saran lembar repack (25 kg karung bekas = aturan owner 15 Sep)

// owner 11 Okt 2026: buku kantong kemasan PER MEREK (JENIS_BAHAN_KEMASAN, mesin dibekukan ulang). Lima jenis gabungan lama (satu tumpukan untuk dua–tiga
// merek) pensiun: tidak dibeli lagi, tetap dikenal untuk catatan lamanya, dan sisanya dipecah lewat hitung fisik per merek (stok-kantong-logika daftarPecahKantong).
// Selama sisanya belum dipecah, tumpukan gabungan masih boleh dipakai adukan / repack / dijual — toko tidak berhenti menunggu hitungan.
export const KANTONG_GABUNGAN_LAMA = {
  '5kg_kembangbmw': ['5kg_kembang', '5kg_bmw'], '10kg_kembangbmw': ['10kg_kembang', '10kg_bmw'], '10kg_putriagri_lele': ['10kg_putriagri', '10kg_lele'],
  '20kg_kembangbmw': ['20kg_kembang', '20kg_bmw'], '20kg_putriagri_lele_persik': ['20kg_putriagri', '20kg_lele', '20kg_persik']
};
export const kantongLama = (jenis) => Object.prototype.hasOwnProperty.call(KANTONG_GABUNGAN_LAMA, jenis);
/** Semua jenis wadah yang dikenal buku, berurutan menurut muatannya. lama = kantong gabungan yang sudah pensiun (lihat KANTONG_GABUNGAN_LAMA). */
export function daftarJenisWadah() {
  const out = [];
  JENIS_BAHAN_KEMASAN.concat(Object.keys(KANTONG_GABUNGAN_LAMA)).forEach((j) => {
    const m = /^(\d+)kg_/.exec(j); const uk = m ? Number(m[1]) : 0; const lama = kantongLama(j);
    const merk = String(LABEL_BAHAN_KEMASAN[j] || j).replace(/^\d+\s*kg\s*—\s*/, '').replace(/\s*\(gabungan lama\)$/, '');
    out.push({ jenis: j, koleksi: 'stokBahanKemasan', ukuranKg: uk, nama: 'Kantong ' + merk, ukuran: uk + ' kg', label: 'Kantong ' + merk + ' ' + uk + ' kg' + (lama ? ' (gabungan lama)' : ''), hasilSamping: false, lama });
  });
  Object.keys(HARGA_AWAL_BAHAN_LITERAN).forEach((j) => {
    // owner 15 Des 2026: buku lama 'karungbekas' = "Karung bekas campur" (tanpa catatan merek)
    const nama = j === KB_CAMPUR ? kbLabel(j) : LABEL_BAHAN_LITERAN[j] || j; const uk = MUAT_LITERAN[j] || 0;
    out.push({ jenis: j, koleksi: 'stokBahanLiteran', ukuranKg: uk, nama, ukuran: j === 'karungbekas' ? '25–50 kg' : '±' + uk + ' kg', label: nama, hasilSamping: WJ_HASIL_SAMPING.indexOf(j) >= 0, lama: false, karungBekas: j === KB_CAMPUR });
  });
  // owner 15 Des 2026: buku karung bekas per merek & ukuran (lahir dari karung yang dituang habis / adukan) — dibatasi bukunya (bukan hasil samping tak terbatas)
  kbDaftar().filter((x) => x.jenis !== KB_CAMPUR).forEach((x) => out.push({ jenis: x.jenis, koleksi: 'stokBahanLiteran', ukuranKg: MUAT_LITERAN.karungbekas, nama: 'Karung bekas ' + kbMerek(x.jenis),
    ukuran: kbUkuran(x.jenis) + ' kg', label: kbLabel(x.jenis), hasilSamping: false, lama: false, karungBekas: true }));
  return out.sort((a, b) => a.ukuranKg - b.ukuranKg || a.nama.localeCompare(b.nama));
}
export function jenisWadah(jenis) { return daftarJenisWadah().find((d) => d.jenis === jenis) || null; }
export function koleksiWadah(jenis) { const d = jenisWadah(jenis); return d ? d.koleksi : 'stokBahanKemasan'; }

/** Harga jual per lembar dari katalog hargaWadah (id = jenis); harga 0 / tidak ada = tidak dijual. Owner 15 Des 2026: buku karung bekas per merek & ukuran yang
 *  belum punya harga sendiri ikut harga karung bekas campur (ikutCampur) — owner boleh menyetelnya sendiri per merek di Atur harga wadah. */
export function hargaJualWadah() {
  const peta = {};
  ambilHargaWadah().forEach((d) => { const h = Math.round(Number(d.harga) || 0); if (d.jenis && h > 0) peta[d.jenis] = { harga: h, tanggal: d.tanggal || '', jam: d.jam || '' }; });
  if (peta[KB_CAMPUR]) kbDaftar().forEach((x) => { if (x.jenis !== KB_CAMPUR && !peta[x.jenis]) peta[x.jenis] = Object.assign({}, peta[KB_CAMPUR], { ikutCampur: true }); });
  return peta;
}

/** Stok & modal satu jenis dari buku (mesin beku). modal null = belum ada harga beli. */
export function stokWadah(jenis) {
  const d = jenisWadah(jenis); if (!d) return null;
  if (d.koleksi === 'stokBahanKemasan') {
    const st = hitungStokBahanKemasan()[jenis] || {};
    const ada = (st.totalBeli || 0) > 0 && (st.hppPerPcs || 0) > 0;
    return { jenis, sisaBuku: st.sisaPcs || 0, modal: ada ? st.hppPerPcs : null, adaModal: ada, modalAneh: ada && st.hppPerPcs < WJ_LANTAI_LEMBAR, nBeli: st.totalBeli || 0 };
  }
  const semua = hitungStokBahanLiteran(); const st = semua[jenis] || {};
  const modal = hargaBahanLiteranEfektif(jenis, semua);   // sama dengan biaya kantong literan di nota literan
  const dariBuku = (st.hargaPerPcs || 0) > 0;
  return { jenis, sisaBuku: st.sisaPcs || 0, modal: modal > 0 ? modal : null, adaModal: modal > 0, modalAneh: dariBuku && st.hargaPerPcs < WJ_LANTAI_LEMBAR, dariBawaan: !dariBuku, nBeli: st.totalBeli || 0 };
}
/** Kalimat jujur soal modal untuk layar. */
export function teksModalWadah(st, harga) {
  if (!st || !st.adaModal) return 'modal belum ada — wadah ini belum pernah tercatat dibeli; labanya belum bisa disebut (baris nota ditulis tanpa HPP)';
  const dasar = 'modal ' + RP(st.modal) + '/lembar' + (st.dariBawaan ? ' (angka bawaan, belum pernah dibeli)' : '');
  const margin = harga ? ' · margin ' + (harga - st.modal === 0 ? 'Rp0 (dijual seharga modalnya)' : RP(harga - st.modal) + '/lembar') : '';
  const aneh = st.modalAneh ? ' — modal di buku di bawah Rp100/lembar: catatan belinya hampir pasti salah satuan (mis. Rp1.000 untuk 1.000 lembar); laba wadah ini akan tergambar terlalu besar sampai catatan belinya dibetulkan' : '';
  return dasar + margin + aneh;
}

/** Rak jalur Wadah: hanya jenis yang punya harga jual. dipegang(jenis) = lembar di keranjang aktif + struk parkir (dari jual-logika). */
export function susunRakWadah(dipegang, dipegangParkir) {
  const harga = hargaJualWadah();
  return daftarJenisWadah().filter((d) => harga[d.jenis] && (!d.lama || stokWadah(d.jenis).sisaBuku > 0) && (!(d.karungBekas && d.jenis !== KB_CAMPUR) || stokWadah(d.jenis).sisaBuku > 0)).map((d) => {   // gabungan lama: selama sisanya belum dipecah · owner 15 Des: karung bekas per merek hanya yang bersisa
    const st = stokWadah(d.jenis); const dp = dipegang ? dipegang(d.jenis) : 0; const parkir = dipegangParkir ? dipegangParkir(d.jenis) : 0;
    const sisa = Math.max(0, st.sisaBuku - dp);
    return { jalur: 'wadah', kunci: d.jenis, nama: d.nama, ukuran: d.ukuran, ukuranKg: d.ukuranKg, label: d.label, harga: harga[d.jenis].harga, satuan: 'lembar',
      koleksi: d.koleksi, hasilSamping: d.hasilSamping, tanpaBatas: d.hasilSamping, sisaBuku: st.sisaBuku, sisa: d.hasilSamping ? Math.max(sisa, 0) : sisa,
      sisaTeks: d.hasilSamping ? 'buku ' + String(st.sisaBuku - dp).replace('.', ',') + ' lembar · hasil samping, tidak dibatasi buku' : sisa + ' lembar',
      modal: st.modal, adaModal: st.adaModal, modalAneh: st.modalAneh, teksModal: teksModalWadah(st, harga[d.jenis].harga), dipegang: parkir };
  }).sort((a, b) => a.ukuranKg - b.ukuranKg || a.harga - b.harga || a.nama.localeCompare(b.nama));
}
/** Lembar yang bebas dijual sekarang untuk jenis ini (null = tidak dibatasi: hasil samping). */
export function bebasWadah(jenis, dipegang) {
  const d = jenisWadah(jenis); if (!d) return 0;
  if (d.hasilSamping) return null;
  const st = stokWadah(jenis); return Math.max(0, st.sisaBuku - (dipegang || 0));
}

/**
 * Baris nota untuk wadah yang DIJUAL: jenis 'wadah' (baru — mesin stok beras tidak menyentuhnya, mesin laba membacanya seperti baris lain:
 * omzet = hargaTotal, HPP = hppTotalSaatJual). Tanpa modal → tanpa hppTotalSaatJual (mesin laba: "tanpa HPP", bukan margin penuh).
 */
export function bangunBarisWadah(chip, j) {
  const t = { jenis: 'wadah', jenisWadah: chip.kunci, namaProduk: chip.label, jumlahUnit: j, totalKg: 0, label: chip.label, satuan: 'lembar' };
  if (chip.adaModal) t.hppTotalSaatJual = Math.round(chip.modal * j);
  return t;
}
/**
 * Owner 10 Des 2026: lembar karung bekas GRATIS di nota yang SUDAH TERCATAT bertanggal `tanggal` — seluruh toko (semua tablet, staf & owner), nota yang masih
 * berlaku (batal nota memulihkan jatahnya). Dibaca layar Jual (sisa jatah staf) dan penjaga kiriman (app.js setelSumberHak). Diingat per versi data.
 */
export function lembarGratisTercatat(tanggal) {
  const tg = String(tanggal || '');
  return ingatPerVersi('karungGratisTercatat|' + tg, () => ambilPenjualan().reduce((a, p) => a + (p.tanggal === tg ? lembarKarungGratis(p) : 0), 0));
}
/** Wadah yang DITANGGUNG toko pada repack: biayanya masuk HPP baris repack (seperti biayaKemasanLiteran), tidak ditagih. */
export function biayaWadahRepack(jenis, lembar) {
  const st = stokWadah(jenis); const n = Math.max(0, Math.round(Number(lembar) || 0));
  if (!st || !n) return { biaya: 0, ada: false, lembar: 0 };
  return { biaya: st.adaModal ? Math.round(st.modal * n) : 0, ada: !!st.adaModal, lembar: n };
}
/** Saran lembar untuk repack: kg dibagi muatan wadah, dibulatkan KE ATAS (25 kg hasil memotong wajib satu karung bekas — owner 15 Sep). */
export function saranLembar(kg, jenis) {
  const d = jenisWadah(jenis); const k = Number(kg) || 0;
  if (!d || !d.ukuranKg || k <= 0) return k > 0 ? 1 : 0;
  return Math.max(1, Math.ceil(Math.round(k / d.ukuranKg * 1000) / 1000));
}

// ---- KANTONG LITERAN PILIHAN KASIR (owner 5 Des 2026, paket 8 Des bagian A) ----
// Dulu kantong literan dipilih OTOMATIS (mesin beku tentukanKemasanLiteran: 5 L paper bag 5 L, ≤ 12 L paper bag 10 L, ≥ 13 L karung bekas) dan selalu biaya toko.
// Kini kasir BEBAS memilih: paper bag 5 / 10 L, kantong kemasan 5/10/20/25 kg dari SEMUA merek yang ada stoknya (buku kantong per merek), atau karung bekas;
// jumlahnya bisa diubah; tiap kantong GRATIS (biaya toko: masuk HPP baris literan, seperti dulu) atau DIJUAL (baris nota wadah sendiri, omzet). Dua-duanya
// memotong buku kantong yang dipilih. Tanpa memilih apa pun = aturan lama persis (mesin beku tidak disentuh).
/** Koleksi buku tempat kantong literan `jenis` dipotong: kantong kemasan → stokBahanKemasan; paper bag / karung bekas / yang tidak dikenal → stokBahanLiteran
 *  (catatan lama hanya pernah memakai paper bag & karung bekas, jadi yang tidak dikenal tetap ke tempat lamanya). */
export function koleksiKantongLiteran(jenis) { const d = jenisWadah(jenis); return d && d.koleksi === 'stokBahanKemasan' ? 'stokBahanKemasan' : 'stokBahanLiteran'; }
/** Paket 9 Des (owner 9 Des 2026): baris nota yang membawa kantong literan MELEKAT (gratis, dokumen pakai id+1 di koleksiKantongLiteran) — literan, dan KARUNG yang
 *  liter bonusnya diberi kantong toko. Batal nota, tarik balik rincian & batal karcis mencabut dokumen kantongnya lewat pemeriksa yang sama ini. */
export const barisBerkantong = (p) => !!p && (p.jenis === 'literan' || p.jenis === 'karung') && !!p.kemasanLiteran;
/** Kantong yang DIBATASI buku saat dipilih: kantong kemasan saja (paper bag tidak pernah dibatasi aturan lama; karung bekas hasil samping). */
export const kantongDibatasi = (jenis) => (koleksiKantongLiteran(jenis) === 'stokBahanKemasan' || (kbAdalah(jenis) && jenis !== KB_CAMPUR)) && !!jenisWadah(jenis);   // owner 15 Des: karung bekas per merek dibatasi bukunya
/**
 * Pilihan kantong untuk satu baris literan. dipegang(jenis) = lembar yang sudah dipegang keranjang & struk parkir (di luar baris ini).
 * Paper bag 5 / 10 L & karung bekas selalu ada; kantong kemasan hanya yang bukunya masih berisi (gabungan lama selama sisanya belum dipecah).
 * Tiap pilihan: sisa (null = tidak dibatasi) bila GRATIS, sisaDijual bila DIJUAL (barang dagangan → dibatasi buku seperti jalur Wadah, paper bag ikut; karung
 * bekas hasil samping tidak = null; sama dengan batas pasangKantong), modal per lembar (null = belum pernah dibeli), harga jual (0 = belum disetel → tidak bisa dijual).
 */
export function pilihanKantongLiteran(dipegang) {
  const harga = hargaJualWadah();
  return daftarJenisWadah().filter((d) => (d.koleksi === 'stokBahanLiteran' && !(kbAdalah(d.jenis) && d.jenis !== KB_CAMPUR)) || stokWadah(d.jenis).sisaBuku > 0).map((d) => {   // owner 15 Des: karung bekas per merek hanya yang bersisa
    const st = stokWadah(d.jenis); const dp = dipegang ? dipegang(d.jenis) || 0 : 0; const batas = kantongDibatasi(d.jenis);
    return { jenis: d.jenis, nama: d.nama, ukuran: d.ukuran, ukuranKg: d.ukuranKg, label: d.label, koleksi: d.koleksi, lama: d.lama, sisaBuku: st.sisaBuku,
      sisa: batas ? Math.max(0, st.sisaBuku - dp) : null, sisaDijual: bebasWadah(d.jenis, dp), modal: st.modal, adaModal: st.adaModal, harga: harga[d.jenis] ? harga[d.jenis].harga : 0 };
  });
}
/** Keterangan sisa buku satu pilihan kantong di lembar Kantong — menurut cara yang sedang dipilih (Gratis: sisa · Dijual ke pembeli: sisaDijual). */
export function teksSisaKantong(d, dijual) {
  const n = d ? (dijual ? d.sisaDijual : d.sisa) : null;
  return n === null || n === undefined ? 'tidak dibatasi buku' : 'buku ' + n + ' lembar';
}
/** Biaya kantong GRATIS (biaya toko) untuk baris literan: modal per lembar × lembar; tanpa modal = Rp0 (dan disebut "modal belum ada"). */
export function biayaKantongLiteran(jenis, lembar) { return biayaWadahRepack(jenis, lembar); }

/** Daftar untuk lembar Atur harga jual wadah & pilihan wadah repack: semua jenis (gabungan lama hanya selama sisanya ada), dengan stok, modal, harga jual sekarang. */
export function daftarAturWadah() {
  const harga = hargaJualWadah();
  return daftarJenisWadah().filter((d) => !d.lama || stokWadah(d.jenis).sisaBuku > 0).map((d) => { const st = stokWadah(d.jenis); return Object.assign({}, d, { sisaBuku: st.sisaBuku, modal: st.modal, adaModal: st.adaModal, modalAneh: st.modalAneh, harga: harga[d.jenis] ? harga[d.jenis].harga : 0, sejak: harga[d.jenis] ? harga[d.jenis].tanggal : '', teksModal: teksModalWadah(st, harga[d.jenis] ? harga[d.jenis].harga : 0) }); });
}
/**
 * Simpan harga jual wadah: isi = { jenis: teks rupiah }. Kosong / 0 = tidak dijual (dokumen harga 0, jejaknya tetap).
 * Ditolak: angka 1–99 (lantai Rp100/lembar — salah satuan), jenis yang tidak dikenal buku. Hanya yang berubah yang ditulis.
 */
export function susunAturHargaWadah(isi, w) {
  const harga = hargaJualWadah(); const dokumen = []; const salah = [];
  Object.keys(isi || {}).forEach((jenis) => {
    const d = jenisWadah(jenis); if (!d) return;
    const teks = String(isi[jenis] === undefined || isi[jenis] === null ? '' : isi[jenis]).trim();
    const n = Math.round(Number(teks.replace(/[^\d]/g, '')) || 0);
    if (n > 0 && n < WJ_LANTAI_LEMBAR) { salah.push(d.label + ': ' + RP(n) + ' per lembar'); return; }
    const lama = harga[jenis] ? harga[jenis].harga : 0;
    if (n === lama) return;
    dokumen.push({ koleksi: 'hargaWadah', data: { id: jenis, jenis, harga: n, hargaSebelum: lama, tanggal: w.tanggal, jam: w.jam } });
  });
  if (salah.length) return { tolak: 'Harga per LEMBAR di bawah ' + RP(WJ_LANTAI_LEMBAR) + ' hampir pasti salah satuan — ' + salah.join('; ') + '. Ketik harga SATU lembar.' };
  if (!dokumen.length) return { tolak: 'Tidak ada harga yang berubah' };
  const dijual = dokumen.filter((x) => x.data.harga > 0).length; const dicabut = dokumen.length - dijual;
  return { dokumen, patch: { lembar: null, aturWadah: null, kabar: 'Harga jual wadah tersimpan — ' + (dijual ? dijual + ' wadah bisa dijual dari rak' : '') + (dijual && dicabut ? ', ' : '') + (dicabut ? dicabut + ' dicabut dari rak' : '') + '. Hanya yang berharga yang tampil di jalur Wadah.', kabarAwas: false } };
}
