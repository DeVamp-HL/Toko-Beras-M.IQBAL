// LAYAR STOK — MENCATAT (tanpa DOM): BARANG MASUK (ST1 Kedatangan) dan COCOKKAN (ST3 Opname). Dijaga alat-uji/uji_stok_baru.py.
//
// Bentuk dokumen PERSIS sistem berjalan supaya kedua sistem membaca angka yang sama (mesin beku tidak disentuh):
//   · batchMasuk  {id, tanggal, pemasok, biayaBongkar, caraBayar tunai|utang, merkList[{id, merk, satuan 'karung', jumlahKarung, beratKarung, totalKg,
//                  hargaPerKg, subtotalHarga}]} — simpanKedatangan index.html 12294; upah bongkar dialokasikan ke HPP per kg menurut kg (hitungHppMerkDalamBatch);
//                  'utang' = bon pemasok (hitungUtangPemasok), 'tunai' = keluar laci hari ini; batch fondasi (stokAwal / tutupBuku) tidak diubah/dihapus.
//   · penyesuaianStok     {id, tanggal, jam, merk, kgSistem, kgFisik, selisihKg, alasan, nilaiRp, hppPerKgSaatOpname}         — simpanPenyesuaianStok 29919
//                         putaran 27 (cocokkan DIPISAH, owner 27 Sep: "masing-masing stok punya aturannya sendiri"): + bagian 'tumpukan'|'wadah', wadah,
//                         bagianSistemKg, bagianFisikKg — yang dihitung cuma SATU bagian rantai stok; kgSistem/kgFisik tetap angka buku sebelum/sesudah.
//                         Tumpukan gudang = karung utuh (50 / 25) per nama; wadah literan = isi kotak (takar/liter → kg) + karung terbuka di belakangnya,
//                         selisih wadah dibagi ke MEREK ASAL menurut komposisi tercatat (wadah-bernama-logika.js); susut di bawah batas owner = wajar.
//   · penyesuaianKemasan  {id, tanggal, jam, namaProduk, ukuranKemasan, unitSistem, unitFisik, selisihUnit, alasan, nilaiRp, hppPerUnitSaatOpname}
//   · stokBahanKemasan / stokBahanLiteran {id, tipe 'opname', jenis, jumlah (= selisih), hargaTotal 0, tanggal, pcsSistem, pcsFisik, catatan, nilaiRp, hargaPerPcsSaatOpname}
// Nilai rupiah DIKUNCI saat menulis (selisih × modal saat itu) — sejak 1 Sep 2026 selisih KURANG memotong laba lewat baris "Susut & selisih stok",
// selisih LEBIH menaikkan stok tanpa mengubah modal (memori opname-tanpa-rupiah, susut-laba).
// Koleksi BARU milik sistem baru: aturanToko (angka kebijakan owner, id tetap) dan bukuHapus (jejak kedatangan yang dihapus, beralasan).
import { hitungStokKarungPerMerk, hitungStokBahanKemasan, hitungStokBahanLiteran, hitungHppMerkDalamBatch, hitungUtangPemasok, hitungLajuPakai } from '../mesin/beku.js';
import { LABEL_BAHAN_KEMASAN, LABEL_BAHAN_LITERAN, MULAI_SUSUT_LABA, kunciKemasan, merkPunyaKarungBerat, batchDiutang, kunciPelanggan } from '../mesin/pembantu.js';
import { dokDiCache, potonganMenunggu, potonganTerpakai, ambilSemuaBatch, ambilUtangPemasokMutasi, ambilHargaKarung, ambilProduksi, ambilPenyesuaianStok, ambilPenyesuaianKemasan, ambilBahanKemasan, ambilBahanLiteran, ambilWadahLiteran, cacheMentah, tolakKunci, tolakKunciTanggal, stokMerekSaja, petaBukuWadah, ambilProduksiBerlaku, kunciUkuran, petaUkuran, indukTerpisah, ukuranDigabung, namaSistemPemasok, ingatStokKarung, ingatStokKemasan, ambilTitikKas } from '../data/toko.js';
import { RP, hariIniIso, tanggalPendek, angkaTokoKetik } from '../inti/format.js';
import { lajuLintas } from '../data/toko.js';
import { hppKeluarPerKg, nilaiSelisihKg } from '../mesin/modal-fifo.js';
// paket A (UK-3): patokan kas yang dikoreksi membawa jam pasang aslinya (modul daun waktu-tutup-logika)
import { wtTitikKoreksi } from './waktu-tutup-logika.js';
// paket C (SCM-1): modal per kemasan beli-jadi satu rumus dengan persetujuan titipan upah bongkar / ongkos kirim; SCM-2: titipan upah bongkar / ongkir yang masih menunggu
import { tpModalPerKemasan, tpBongkarMenunggu } from './titipan-logika.js';
// Tahap 6 (owner 25 Nov 2026): berat asli karung per kedatangan (Cocokkan tumpukan)
import { baAda, baKgTumpukan } from './berat-asli-logika.js';
import { hitunganFisik, tumpukanGudang, aturWadah, pindahNama, semuaKarungTerbuka, karungUntukWadah, karungBelakang, beratKarungBuka, ckCocokTerakhir, ckKalimatMundur, kolamDitutup } from './jual-logika.js';
import { wbKomposisi, wbBagianMerk, wbKomposisiBaru, wbKomposisiTurunanKg, wbModalPerKg, wbRasio, wbNamaKelas, wbDokLahir, wbDokPindah, wbLiteranLangsung, wbKarungTertinggal, wbSertakanKarungBekas } from './wadah-bernama-logika.js';
import { vrPerluTanya, vrNama, vrDokJenis, vrAda, vrGerakBuku, VR_BATAS_BAWAAN } from './varian-logika.js';
import { arBeras, arKunciBeras, arDokPulihBanyak, arPeta, arDihapusBeras, arSaringBukuKarung, arSaringBukuKemasan } from './arsip-logika.js';
// putaran 30: kelas mutu merek (harga lalu per kelas, merek baru → kelas, kelas tanpa wadah)
// paket P5 (owner 27 Nov 2026, A43): daftar hama per tumpukan — satu sumber dengan Stok › Umur & putaran
import { UM_HAMA, umLabelHama } from './stok-logika.js';
import { kmKelasMerk, kmKelasSendiri, kmCalonKelas, kmHargaLaluKelas, kmHargaLaluMerk, kmArah, kmKalimatKelas, kmDokKelas, kmBandingVarian, kmRiwayatVarian } from './kelas-merek-logika.js';
// owner 15 Des 2026: karung bekas per merek & ukuran (nama buku di Cocokkan)
import { kbLabel } from './karung-bekas-logika.js';

// paket brief 9 Okt (butir 7): ambang mutu saat terima — kadar air maks 14 % & butir patah maks 25 % = angka bawaan (perkiraan), owner mengubahnya di Atur Barang masuk
export const ATUR_CATAT_BAWAAN = { minKarung: 60, tempoHari: 21, batasSelisih: 3, ambangSusutPositif: 250000, jendelaGandaMenit: 10, batasVarian: VR_BATAS_BAWAAN, kadarAirMaks: 14, patahMaks: 25 };
// angka ketikan toko: "13.200" = tiga belas ribu dua ratus (titik ribuan), "76,6" = koma desimal; "76.6" (papan tombol HP) = desimal juga — titik dianggap
// ribuan hanya bila polanya persis kelompok tiga digit
// tinjauan no. 13 (9 Okt): aturan baca dipisah (ckUbah) supaya isian timbang & mutu bisa MENOLAK ketikan rusak ("15,,5", "14..5") — ckAngka tetap 0 untuk NaN
const ckUbah = angkaTokoKetik;   // SCM-11 (semua pemanggil menolak isian kosong lebih dulu)
const ckAngka = (v) => { const t = String(v === undefined || v === null ? '' : v).trim(); if (!t) return 0;
  const n = ckUbah(t); return isFinite(n) ? n : 0; };
const ckB2 = (n) => Math.round(n * 100) / 100;
const ckKG = (n) => String(Math.round(n * 10) / 10).replace('.', ',') + ' kg';
const ckKosong = (v) => v === undefined || v === null || String(v).trim() === '';
// modal FIFO (owner 9 Okt 2026): rupiah selisih tumpukan merek karung = irisan karung terlama (mesin/modal-fifo.js); saklar mati = selisih × modal (rumus lama)
const ckRpKarung = (merk, selisih, modal) => { const st = ingatStokKarung()[merk]; return st && st.metode === 'fifo' ? Math.round(nilaiSelisihKg(st, selisih)) : Math.round(selisih * modal); };
const ckMenit = (jam) => { const m = /^(\d{1,2})[:.](\d{2})/.exec(String(jam || '')); return m ? Number(m[1]) * 60 + Number(m[2]) : null; };

// paket brief 9 Okt (butir 7): syarat ambang mutu — kadar air maks lebih dari 0 sampai 100 %, butir patah maks 0–100 %
const TM_SYARAT = { kadarAirMaks: (n) => n > 0 && n <= 100, patahMaks: (n) => n >= 0 && n <= 100 };
/** Angka kebijakan owner untuk pencatatan stok (aturanToko/catatStok); belum diatur → bawaan sistem berjalan (60 karung, 21 hari, 3 %, Rp250.000). */
export function aturCatat() {
  const a = cacheMentah('aturan').find((d) => String(d.id) === 'catatStok') || null;
  const ambil = (k, syarat) => (a && isFinite(Number(a[k])) && syarat(Number(a[k])) ? Number(a[k]) : ATUR_CATAT_BAWAAN[k]);
  // paket brief 9 Okt (butir 7): ambang mutu dibaca per kolom; mutuBawaan = kolom yang belum pernah disimpan owner (layar menyebutnya "angka bawaan, perkiraan")
  const milik = (k, syarat) => !!a && a[k] !== undefined && a[k] !== null && String(a[k]).trim() !== '' && isFinite(Number(a[k])) && syarat(Number(a[k]));
  const airMilik = milik('kadarAirMaks', TM_SYARAT.kadarAirMaks); const patahMilik = milik('patahMaks', TM_SYARAT.patahMaks);
  return { minKarung: ambil('minKarung', (n) => n >= 0), tempoHari: ambil('tempoHari', (n) => n >= 0), batasSelisih: ambil('batasSelisih', (n) => n >= 0 && n <= 100),
    ambangSusutPositif: ambil('ambangSusutPositif', (n) => n >= 0), jendelaGandaMenit: ATUR_CATAT_BAWAAN.jendelaGandaMenit, batasVarian: ambil('batasVarian', (n) => n >= 0 && n <= 100), dariOwner: !!a, sejak: a ? (a.tanggal || '') : '',
    kadarAirMaks: airMilik ? Number(a.kadarAirMaks) : ATUR_CATAT_BAWAAN.kadarAirMaks, patahMaks: patahMilik ? Number(a.patahMaks) : ATUR_CATAT_BAWAAN.patahMaks, mutuBawaan: { kadarAirMaks: !airMilik, patahMaks: !patahMilik },
    hppMaks: ckPetaHppMaks(a), mutuKelas: ckMutuKelas(a) };
}
// ---------- HPP MAKSIMAL PER KG PER MEREK (paket KPI laba, owner 24 Nov 2026, butir 12) ----------
// Setelan owner di aturanToko/catatStok.hppMaksPerKg { merek: Rp/kg } — dokumen yang SUDAH dibaca tablet (rules v7+, DOK_STAF), jadi Barang masuk di tablet ikut menandai.
// HPP per kg kedatangan = rumus mesin hitungHppMerkDalamBatch (harga beli + bongkar dibagi menurut kg). Lewat batas = TEGAS `>` (sama persis dengan batas bukan "lewat").
// Hanya TANDA — kedatangan tetap boleh dicatat; tidak ada uang, stok, atau bon yang berubah. Kosong / 0 = tanpa batas untuk merek itu.
/** Ambang mutu per kelas dari dokumen setelan; kolom yang belum pernah disimpan owner = bawaan (TM_KELAS_BAWAAN). 0 = tidak dinilai. */
function ckMutuKelas(a) { const o = {}; const m = a && a.mutuKelas && typeof a.mutuKelas === 'object' ? a.mutuKelas : {};
  TM_KELAS.forEach(([k]) => { o[k] = {}; TM_RINCI.forEach(([id, , , maks]) => { const n = m[k] ? Number(m[k][id]) : NaN; o[k][id] = isFinite(n) && n >= 0 && n <= maks ? n : TM_KELAS_BAWAAN[k][id]; }); });
  return o; }
/** Simpan ambang mutu per kelas (isi = { premium: { butirPatah: '15', … }, medium: { … } }; kosong = 0 = tidak dinilai). Kolom setelan lain ikut disalin. */
export function susunAturMutuKelas(isi, w) {
  const lama = cacheMentah('aturan').find((d) => String(d.id) === 'catatStok') || { id: 'catatStok' }; const kini = aturCatat().mutuKelas; const baru = {}; let tolak = ''; const ubah = [];
  TM_KELAS.forEach(([k, nmK]) => { baru[k] = {}; TM_RINCI.forEach(([id, nm, sat, maks]) => { if (tolak) return; const v = isi && isi[k] ? isi[k][id] : undefined;
    if (v === undefined) { baru[k][id] = kini[k][id]; return; } if (ckKosong(v)) { baru[k][id] = 0; if (kini[k][id]) ubah.push(nmK + ' ' + nm + ' mati'); return; }
    const n = tmAngka(v); if (n === null || !(n >= 0 && n <= maks)) { tolak = nmK + ' · ' + nm + ' harus angka 0–' + maks + ' ' + sat + ' — kosong = tidak dinilai'; return; }
    baru[k][id] = ckB2(n); if (baru[k][id] !== kini[k][id]) ubah.push(nmK + ' ' + nm + ' ≤ ' + tmD(baru[k][id]) + ' ' + sat); }); });
  if (tolak) return { tolak }; if (!ubah.length) return { tolak: 'Tidak ada yang diubah' };
  return { dokumen: [{ koleksi: 'aturanToko', data: Object.assign({}, lama, { id: 'catatStok', mutuKelas: baru, tanggal: w.tanggal, jam: w.jam }) }], patch: { aturMutu: null, kabar: 'Ambang mutu per kelas disimpan — ' + ubah.join(' · '), kabarAwas: false } };
}
export function ckDrafMutuKelas() { const M = aturCatat().mutuKelas; const d = {}; TM_KELAS.forEach(([k]) => { d[k] = {}; TM_RINCI.forEach(([id]) => { d[k][id] = M[k][id] ? String(M[k][id]).replace('.', ',') : ''; }); }); return d; }
export const CK_HPP_MAKS_MAKS = 100000;   // penjaga salah ketik (Rp/kg), bukan kebijakan
function ckPetaHppMaks(a) { const o = {}; const p = a && a.hppMaksPerKg && typeof a.hppMaksPerKg === 'object' ? a.hppMaksPerKg : {}; Object.keys(p).forEach((m) => { const n = Number(p[m]); const k = String(m || '').trim(); if (k && isFinite(n) && n > 0 && n <= CK_HPP_MAKS_MAKS) o[k] = Math.round(n); }); return o; }
/** Batas HPP satu nama buku: buku per ukuran ('Merek 25 kg') & varian memakai batas merek induknya bila nama itu sendiri tidak diatur. 0 = tanpa batas. */
export function ckBatasHpp(nama, peta) { const P = peta || aturCatat().hppMaks; const k = String(nama || '').trim(); if (P[k]) return P[k]; const u = petaUkuran()[k]; if (u && P[u.induk]) return P[u.induk]; const v = k.split(' \u00b7 ')[0]; return P[v] || 0; }
/** Simpan batas (isi = { merek: ketikan }; kosong / 0 = hapus batas merek itu). Dokumen catatStok DISALIN utuh, hanya hppMaksPerKg yang ditimpa. */
export function susunAturHppMaks(isi, w) {
  const peta = {}; let tolak = '';
  Object.keys(isi || {}).forEach((m) => { if (tolak) return; const k = String(m || '').trim(); const v = isi[m]; if (!k || ckKosong(v)) return; const n = ckAngka(v);
    if (!(n >= 0) || n > CK_HPP_MAKS_MAKS || Math.round(n) !== n) { tolak = 'Batas HPP ' + k + ' harus Rp0–' + RP(CK_HPP_MAKS_MAKS).replace('Rp', '') + ' per kg, bilangan bulat (0 / kosong = tanpa batas)'; return; } if (n > 0) peta[k] = n; });
  if (tolak) return { tolak };
  const lama = cacheMentah('aturan').find((d) => String(d.id) === 'catatStok') || {};
  const data = Object.assign({}, lama, { id: 'catatStok', tanggal: w.tanggal, jam: w.jam, hppMaksPerKg: peta }); const n = Object.keys(peta).length;
  return { dokumen: [{ koleksi: 'aturanToko', data }], patch: { kabar: n ? 'Batas HPP per kg tersimpan untuk ' + n + ' merek — kedatangan yang lewat (lebih dari batas) ditandai di Barang masuk, Laporan per merek & Dasbor' : 'Semua batas HPP dihapus — tidak ada kedatangan yang ditandai', kabarAwas: false } };
}
/** Daftar merek untuk lembar Atur batas HPP: buku karung merek (bukan buku per ukuran / buku khusus wadah) + nama yang sudah berbatas; modal sekarang = modal keluar
 *  berikutnya (sama dengan katalog Harga), harga beli terakhir dari buku mesin. */
export function ckDaftarHppMaks() {
  const P = aturCatat().hppMaks; const stokK = ingatStokKarung(); const u = petaUkuran(); const w = petaBukuWadah(); const nama = {};
  Object.keys(stokMerekSaja(stokK)).forEach((m) => { if (!u[m] && !w[m]) nama[m] = 1; }); Object.keys(P).forEach((m) => { nama[m] = 1; });
  return Object.keys(nama).sort((a, b) => a.localeCompare(b)).map((m) => ({ merek: m, batas: P[m] || 0, modal: stokK[m] ? hppKeluarPerKg(stokK[m]) : 0, beli: stokK[m] ? stokK[m].hargaTerakhirPerKg || 0 : 0 }));
}
/** Kedatangan dari–sampai (iso, inklusif) yang HPP per kg-nya LEBIH dari batas merek: [{ batchId, tanggal, pemasok, merk, merek, hppPerKg, batas, lebihPerKg, kg }].
 *  Batch fondasi (stok awal / tutup buku) & baris bal (beli jadi) tidak dinilai. Baca saja. */
export function ckHppLewat(dari, sampai) {
  const P = aturCatat().hppMaks; if (!Object.keys(P).length) return { ada: false, daftar: [], nMerek: 0 };
  const out = []; ambilSemuaBatch().forEach((b) => { const t = String(b.tanggal || ''); if (b.stokAwal || b.tutupBuku || !t || t < dari || t > sampai) return;
    hitungHppMerkDalamBatch(b.merkList || [], Number(b.biayaBongkar) || 0).forEach((m) => { if (m.bentuk === 'bal' || !(m.totalKg > 0)) return; const bt = ckBatasHpp(m.merk, P);
      if (bt > 0 && m.hppPerKg > bt) { const u = petaUkuran()[m.merk]; out.push({ batchId: String(b.id), tanggal: t, pemasok: String(b.pemasok || ''), merk: m.merk, merek: u ? u.induk : String(m.merk).split(' \u00b7 ')[0], hppPerKg: m.hppPerKg, batas: bt, lebihPerKg: m.hppPerKg - bt, kg: m.totalKg }); } }); });
  out.sort((a, b) => b.tanggal.localeCompare(a.tanggal) || b.lebihPerKg - a.lebihPerKg);
  return { ada: true, daftar: out, nMerek: Object.keys(P).length };
}
export function susunAturCatat(isi, w) {
  const kini = aturCatat(); const baca = (k, syarat, teks) => { if (ckKosong(isi[k])) return { nilai: kini[k] }; const n = ckAngka(isi[k]); return syarat(n) ? { nilai: n } : { tolak: teks }; };
  const m = baca('minKarung', (n) => n >= 0 && n <= 1000, 'Minimal karung per mobil harus 0–1000'); if (m.tolak) return { tolak: m.tolak };
  const t = baca('tempoHari', (n) => n >= 0 && n <= 365, 'Tempo bon pemasok harus 0–365 hari'); if (t.tolak) return { tolak: t.tolak };
  const b = baca('batasSelisih', (n) => n >= 0 && n <= 100, 'Batas selisih wajar harus 0–100 %'); if (b.tolak) return { tolak: b.tolak };
  const s = baca('ambangSusutPositif', (n) => n >= 0, 'Ambang stok bertambah tanpa pembelian harus 0 atau lebih'); if (s.tolak) return { tolak: s.tolak };
  const v = baca('batasVarian', (n) => n >= 0 && n <= 100, 'Batas beda harga beli (varian) harus 0–100 %'); if (v.tolak) return { tolak: v.tolak };
  // paket brief 9 Okt (butir 7): ambang mutu saat terima — ketikan bukan angka ditolak (bukan dianggap 0)
  // tinjauan no. 22 (9 Okt): `tetap` = kolom masih angka bawaan dan tidak diubah (kosong, atau sama dengan bawaan yang diisikan lembar Atur) → TIDAK ditulis, supaya
  // menyimpan Atur untuk angka lain (tempo, batas selisih — juga dari Cocokkan) tidak diam-diam menjadikan perkiraan "setelan owner"
  const bacaMutu = (k, teks) => { if (ckKosong(isi[k])) return { nilai: kini[k], tetap: true }; const n = tmAngka(isi[k]); return n !== null && TM_SYARAT[k](n) ? { nilai: ckB2(n), tetap: kini.mutuBawaan[k] && ckB2(n) === kini[k] } : { tolak: teks }; };
  const ka = bacaMutu('kadarAirMaks', 'Kadar air maksimal saat terima harus lebih dari 0 sampai 100 %'); if (ka.tolak) return { tolak: ka.tolak };
  const bp = bacaMutu('patahMaks', 'Butir patah maksimal saat terima harus 0–100 %'); if (bp.tolak) return { tolak: bp.tolak };
  // dokumen catatStok juga memegang saklar modal FIFO (modalFifoMulai + riwayatModalFifo, Stok › HPP): kolom lain DISALIN utuh, yang diatur di sini ditimpa
  const lama = cacheMentah('aturan').find((d) => String(d.id) === 'catatStok') || {};
  const data = Object.assign({}, lama, { id: 'catatStok', tanggal: w.tanggal, jam: w.jam, minKarung: m.nilai, tempoHari: t.nilai, batasSelisih: b.nilai, ambangSusutPositif: s.nilai, batasVarian: v.nilai });
  // ambang mutu: ditulis hanya kalau owner mengubahnya atau kolomnya sudah milik owner; selain itu dokumen lama disalin apa adanya (tetap "angka bawaan (perkiraan)")
  if (!ka.tetap) data.kadarAirMaks = ka.nilai;
  if (!bp.tetap) data.patahMaks = bp.nilai;
  return { dokumen: [{ koleksi: 'aturanToko', data }],
    patch: { kabar: 'Aturan pencatatan disimpan — satu mobil minimal ' + m.nilai + ' karung · tempo bon ' + t.nilai + ' hari · selisih wajar ' + b.nilai + ' % · stok bertambah > ' + RP(s.nilai) + ' ditanya · harga beli beda > ' + v.nilai + ' % ditanya "sama barangnya / beda mutu"'
      + ' · mutu saat terima: kadar air > ' + tmD(ka.nilai) + ' % atau butir patah > ' + tmD(bp.nilai) + ' % ditandai AWAS', kabarAwas: false } };
}

// ====================== BARANG MASUK (ST1) ======================
export const BERAT_KARUNG_PILIHAN = [50, 25];
// Tahap 3 (owner 26 Nov 2026): ISI KARUNG tidak lagi cuma 50 / 25 kg — "sesuka gua termasuk setengah kg, 2,5 kg dan seterusnya". Daftarnya milik owner
// (aturanToko/catatStok.ukuranKarung, dokumen yang sudah dibaca tablet), diatur dari lembar Barang masuk tanpa ngoding. Belum pernah diatur = 50 & 25.
// Karung berukuran lain masuk BUKU BERAS PER KG merek itu (kg = jumlah × isi karung); buku sendiri 'Merek 25 kg' tetap hanya untuk karung 25 kg merek dua ukuran.
export const UK_BATAS = { min: 0.25, maks: 100, banyak: 12 };
const ukD = (n) => String(ckB2(n)).replace('.', ',');
const ukSah = (n) => isFinite(n) && n >= UK_BATAS.min && n <= UK_BATAS.maks && Math.abs(Math.round(n * 100) - n * 100) < 1e-6;
/** Pilihan isi karung di lembar Barang masuk (kg, besar dulu): setelan owner, atau 50 & 25 bila belum pernah diatur. */
export function ukuranKarungPilihan() {
  const a = cacheMentah('aturan').find((d) => String(d.id) === 'catatStok') || null; const L = a && Array.isArray(a.ukuranKarung) ? a.ukuranKarung.map((x) => ckB2(Number(x))).filter(ukSah) : [];
  const unik = L.filter((n, i) => L.indexOf(n) === i).sort((x, y) => y - x).slice(0, UK_BATAS.banyak);
  return unik.length ? unik : BERAT_KARUNG_PILIHAN.slice();
}
export const ukuranMilikOwner = () => { const a = cacheMentah('aturan').find((d) => String(d.id) === 'catatStok') || null; return !!(a && Array.isArray(a.ukuranKarung) && a.ukuranKarung.length); };
const ukData = (daftar, w) => { const lama = cacheMentah('aturan').find((d) => String(d.id) === 'catatStok') || { id: 'catatStok' };
  return Object.assign({}, lama, { id: 'catatStok', ukuranKarung: daftar.slice().sort((x, y) => y - x), tanggal: w.tanggal, jam: w.jam }); };
/** Tambah satu isi karung ke daftar owner (ketik = "10", "2,5", "0,5"). Kolom setelan lain ikut disalin. */
export function susunTambahUkuran(ketik, w) {
  const n = tmAngka(ketik); if (n === null) return { tolak: 'Tulis isi karungnya dalam kg (mis. 10, 5, 2,5 atau 0,5)' };
  if (!ukSah(ckB2(n)) || ckB2(n) !== n) return { tolak: 'Isi karung harus ' + ukD(UK_BATAS.min) + '–' + UK_BATAS.maks + ' kg, paling banyak dua angka di belakang koma' };
  const kini = ukuranKarungPilihan(); if (kini.indexOf(n) >= 0) return { tolak: ukD(n) + ' kg sudah ada di daftar' };
  if (kini.length >= UK_BATAS.banyak) return { tolak: 'Daftar isi karung paling banyak ' + UK_BATAS.banyak + ' ukuran — lepas dulu yang tidak dipakai' };
  return { dokumen: [{ koleksi: 'aturanToko', data: ukData(kini.concat([n]), w) }], patch: { ukKetik: '', kabar: 'Isi karung ' + ukD(n) + ' kg ditambahkan — bisa dipilih di Barang masuk (HP, Mac, dan tablet). Stoknya masuk buku beras per kg merek itu.', kabarAwas: false } };
}
/** Lepas satu isi karung dari daftar. Kedatangan lama berukuran itu tidak berubah; minimal satu ukuran tersisa. */
export function susunHapusUkuran(nilai, w) {
  const n = ckB2(Number(nilai)); const kini = ukuranKarungPilihan(); if (kini.indexOf(n) < 0) return { tolak: 'Ukuran itu tidak ada di daftar' };
  if (kini.length <= 1) return { tolak: 'Sisakan minimal satu isi karung' };
  return { dokumen: [{ koleksi: 'aturanToko', data: ukData(kini.filter((x) => x !== n), w) }], patch: { ukKetik: '', kabar: 'Isi karung ' + ukD(n) + ' kg dilepas dari pilihan — kedatangan lama yang memakai ukuran itu tidak berubah.', kabarAwas: false } };
}
const ukBawaan = () => { const L = ukuranKarungPilihan(); return L.indexOf(50) >= 0 ? 50 : L[0]; };
// paket brief 9 Okt: + isian timbang & mutu (opsional, kosong = belum ditimbang / tidak dicek)
export function barisMasukKosong() { return { masuk: '', merk: '', jumlahKarung: '', beratKarung: ukBawaan(), hargaPerKg: '', kgPotong: '', timbangKg: '', kadarAir: '', kutu: '', bau: '', butirPatah: '', sampelKarung: '', sampelKg: '', kelasMutu: '', menir: '', kuning: '', butirLain: '', gabah: '' }; }
export function drafMasukKosong(w) { return { id: null, tanggal: w.tanggal, pemasok: '', caraBayar: 'tunai', bayarSebagian: '', bayarDari: 'laci', bongkar: '', ongkir: '', catatanBebas: '', alasanPotong: '', baris: [barisMasukKosong()], alasan: '' }; }
export const ccFondasi = (b) => !!(b && (b.stokAwal || b.tutupBuku));
/** Nama pemasok yang pernah dipakai, yang terbaru dulu (stok awal / tutup buku tidak ikut). */
export function calonPemasok() {
  const urut = ambilSemuaBatch().slice().sort((a, b) => String(b.tanggal || '').localeCompare(String(a.tanggal || ''))); const out = [];
  urut.forEach((b) => { const p = String(b.pemasok || '').trim(); if (p && !ccFondasi(b) && out.indexOf(p) < 0) out.push(p); });
  return out;
}
/** Nama beras yang pernah masuk gudang (sering dulu), untuk pilihan baris — nama baru tetap boleh diketik. */
export function calonMerkMasuk() {
  const hitung = {}; const akhir = {};
  ambilSemuaBatch().forEach((b) => (b.merkList || []).forEach((m) => { if (!m.merk || m.bentuk === 'bal') return; hitung[m.merk] = (hitung[m.merk] || 0) + 1; if (!akhir[m.merk] || String(b.tanggal || '') > akhir[m.merk]) akhir[m.merk] = String(b.tanggal || ''); }));
  // putaran 27: varian yang dibuat dari Harga & Pemasok sebelum barangnya datang (katalog per kg tanpa kedatangan) ikut ditawarkan
  ambilHargaKarung().forEach((h) => { if (h.merk && hitung[h.merk] === undefined && String(h.merk).indexOf('\u00b7') >= 0) { hitung[h.merk] = 0; akhir[h.merk] = ''; } });
  const arsip = arPeta();   // putaran 27: nama yang diarsipkan tidak ditawarkan (tetap boleh diketik — layar lalu bertanya pulihkan / varian)
  const kelas = wbNamaKelas();   // putaran 27 (Bagian 5): nama wadah / kelas mutu tidak ditawarkan — barang masuk dibukukan per merek karung
  const wadahStok = petaBukuWadah(); const ukuran = petaUkuran();   // putaran 28: buku khusus & buku per ukuran ('Merek 25 kg' dipilih otomatis) bukan nama barang masuk
  return Object.keys(hitung).filter((m) => !arsip[arKunciBeras(m)] && !kelas[m] && !wadahStok[m] && !ukuran[m]).sort((a, b) => akhir[b].localeCompare(akhir[a]) || hitung[b] - hitung[a] || a.localeCompare(b));
}
/**
 * PETUNJUK SATU KETUKAN (audit 39b no. 43, keputusan owner 30 Sep): nama yang diketik tanpa " · " padahal barang itu sudah dicatat sebagai VARIAN
 * ("TH" diketik, bukunya "TH · House") → daftar varian itu (yang bukunya paling berisi dulu), supaya Barang masuk bertanya "pakai itu?" — satu ketukan
 * mengganti baris ke nama varian, jadi stok tidak terbelah ke buku baru. Bukan penolakan: kalau memang barang lain, baris tetap jadi nama baru.
 * Huruf besar/kecil & spasi ganda tidak dibedakan; nama arsip, buku khusus wadah, dan buku per ukuran tidak ditawarkan.
 * Tinjauan 30 Sep: nama yang SAMA kecuali huruf/spasi ("kumala" padahal bukunya "Kumala", "th · house" padahal "TH · House") juga ditawarkan
 * dan SELALU paling depan — tanpa itu pita hanya menawarkan varian dan satu ketukan memasukkan karung biasa ke buku varian.
 */
export function ckSaranVarian(merkKetik) {
  const t = String(merkKetik || '').trim(); if (!t) return []; const berVarian = t.indexOf('\u00b7') >= 0;
  const kunci = (x) => String(x).trim().replace(/\s+/g, ' ').toLowerCase(); const k = kunci(t);
  const st = ingatStokKarung(); const nama = {}; Object.keys(st).forEach((m) => { nama[m] = true; }); ambilHargaKarung().forEach((h) => { if (h && h.merk) nama[String(h.merk)] = true; });
  const arsip = arPeta(); const bw = petaBukuWadah(); const uk = petaUkuran();
  const sama = (m) => m !== t && kunci(m) === k;                                                     // nama yang sama, beda huruf/spasi
  const variannya = (m) => !berVarian && m.indexOf(' \u00b7 ') > 0 && kunci(m.split(' \u00b7 ')[0]) === k;   // varian berinduk nama itu
  return Object.keys(nama).filter((m) => (sama(m) || variannya(m)) && !arsip[arKunciBeras(m)] && !bw[m] && !uk[m])
    .map((m) => ({ nama: m, bukuKg: ckB2(((st[m] || {}).sisaKg) || 0), s: sama(m) ? 1 : 0 })).sort((a, b) => b.s - a.s || b.bukuKg - a.bukuKg || a.nama.localeCompare(b.nama))
    // penyanggah 3 Des: buku yang namanya SAMA dengan ketikan tidak pernah dilipat ke "varian lama" — ia tetap tombol pertama (tinjauan 30 Sep)
    .map((x) => Object.assign(ckIsiSaran(x.nama, x.bukuKg), x.s ? { lama: false, sama: true } : {}));
}
// paket varian (owner 3 Des 2026, patokan belanja = HARGA): tiap pilihan membawa kelas, harga beli TERAKHIR (tanggal & pemasok) dan tanda "lama"
// (buku 0 kg & tidak laku — laju pakai 14 hari = 0, sama dengan Dasbor › Stok per merek) — supaya owner memilih varian dari harganya tanpa menyalin nama. Tanda saja; tidak ada angka uang baru.
function ckIsiSaran(nama, bukuKg) {
  const L = kmHargaLaluMerk(nama); const kelas = kmKelasMerk(nama).kelas || '';
  const i = nama.lastIndexOf(' \u00b7 '); const mutu = i > 0 ? nama.slice(i + 3) : nama;
  const lama = !(bukuKg > 0.004) && !(((lajuLintas(hitungLajuPakai()) || {}).kgMerk || {})[nama] > 0);
  // varian yang LAHIR dari buku lain (pindah buku, tanpa kedatangan sendiri): pembandingnya modal per kg bukunya, ditandai modal — bukan harga beli
  const modal = !L ? Math.round(((ingatStokKarung()[nama] || {}).hppTerakhirPerKg) || 0) : 0;
  return { nama, bukuKg, mutu, kelas, harga: L ? L.harga : 0, modal, tanggalTeks: L ? L.tanggalTeks : '', pemasok: L && !L.fondasi ? L.pemasok || '' : '', lama };
}

/**
 * paket varian (owner 3 Des 2026): MEREK BARU berkelas → mutu (varian) yang sudah dipakai di kelas itu + harga beli terakhirnya (kmRiwayatVarian, pemasok mana pun),
 * termurah dulu. Owner memilih satu → nama baris jadi "<merek> · <mutu>", jadi di Laporan › Harga beli ia masuk kelompok kelas + mutu yang sama (sinkron).
 */
export function ckMutuDiKelas(kelas) {
  const k = String(kelas || '').trim(); if (!k) return []; const R = kmRiwayatVarian(); const out = [];
  Object.keys(R).forEach((x) => { const g = R[x]; if (g.kelas !== k || !g.varian || !g.garis.length) return; const l = g.garis[g.garis.length - 1];
    out.push({ mutu: g.varian, harga: l.harga, tanggalTeks: l.tanggalTeks, merk: l.merk, pemasok: l.pemasok || '' }); });
  return out.sort((a, b) => a.harga - b.harga || a.mutu.localeCompare(b.mutu));
}
/** Harga beli per kg terakhir nama itu (dari buku) — pembanding saat mengetik harga. */
export function hargaSebelumnya(merk) { const s = ingatStokKarung()[merk]; return s ? (s.hargaTerakhirPerKg || 0) : 0; }
/** Tempat uang pembayaran saat datang (sama dengan Bon pemasok › Bayar). */
export const CK_BAYAR_DARI = [['laci', 'Laci'], ['brankas', 'Brankas'], ['rekening', 'Transfer (rekening)']];
/** Nilai bon kedatangan baru (Σ subtotal baris yang tertulis) — dipakai pita "sebagian dibayar" & penjaga simpan. */
export const ckNilaiBon = (merkList) => Math.round((merkList || []).reduce((a, m) => a + (Number(m && m.subtotalHarga) || 0), 0));
/** Pembayaran SEBAGIAN saat barang datang: dokumen bayar bon (utangPemasokMutasi) bertunjuk ke kedatangan baru ini. Tolak = sebabnya. */
// Pengaman isi tempat uang (usul penyanggah 3 Des, owner 4 Des "kerjakan"): S = ugIsiSekarang() yang DISERAHKAN layar (modul ini tidak mengimpor uang-logika —
// uang-logika → titipan-logika → modul ini). Penjaganya sama dengan Bon pemasok › Bayar: isi tempat itu tidak cukup → ditolak; rekening yang belum pernah dicatat disebut.
// Dari laci: upah bongkar & ongkos kirim kedatangan ini juga keluar dari laci saat itu, jadi ikut dihitung. Tanpa S (pemanggil lama / uji) tidak dijaga.
export function ckBayarSaatDatang(draf, data, w, adaPotongan, S) {
  const nilai = ckNilaiBon(data.merkList); const n = Math.round(angkaTokoKetik(String(draf.bayarSebagian || '').replace(/^\s*rp\s*/i, ''))); const dari = String(draf.bayarDari || 'laci');
  if (adaPotongan) return { tolak: 'Kedatangan ini memakai potongan pemasok — pilih Bon pemasok, lalu bayar sisanya di Bon pemasok' };
  if (!(n > 0)) return { tolak: 'Ketik jumlah yang dibayar sekarang (sisanya jadi bon)' };
  if (n >= nilai) return { tolak: 'Yang dibayar sekarang ' + RP(n) + ' tidak kurang dari nilai nota ' + RP(nilai) + ' — pilih Tunai' };
  if (!CK_BAYAR_DARI.some((x) => x[0] === dari)) return { tolak: 'Uangnya dari mana — laci, brankas, atau transfer?' };
  const tempat = CK_BAYAR_DARI.find((x) => x[0] === dari)[1].toLowerCase();
  const kantong = S && S.ada && S[dari] !== undefined && S[dari] !== null ? S[dari] : null; const ikutLaci = dari === 'laci' ? Math.round(Number(data.biayaBongkar) || 0) : 0;
  const rekKosong = dari === 'rekening' && !!(S && S.ada && !(Number((S.titik || {}).rekening) > 0));
  if (kantong !== null && n + ikutLaci > kantong + 0.5) return { tolak: (dari === 'laci' ? 'Laci' : dari === 'brankas' ? 'Brankas' : 'Rekening') + ' cuma ' + RP(kantong) + ' — tidak cukup untuk ' + RP(n + ikutLaci)
    + (ikutLaci ? ' (' + RP(n) + ' dibayar sekarang + ' + RP(ikutLaci) + ' bongkar & ongkos kirim)' : '') + (rekKosong ? '. Isi rekening di aplikasi belum pernah dicatat — catat isi rekening dulu di Uang › Pindah uang' : '') + '. Pilih tempat lain atau kurangi yang dibayar sekarang' };
  return { dokumen: { koleksi: 'utangPemasokMutasi', data: { id: w.idUnik(), tanggal: data.tanggal, jam: data.jam || w.jam, tipe: 'bayar', pemasok: data.pemasok, nominal: n,
    catatan: 'Dibayar saat barang datang', bonId: data.id, bonTanggal: data.tanggal, dari, saatDatang: true } },
    n, sisa: nilai - n, kabar: 'dibayar sekarang ' + RP(n) + ' dari ' + tempat + ', sisa bon ' + RP(nilai - n) };
}
// ---------- TIMBANG & MUTU SAAT TERIMA (paket brief 9 Okt, butir 6 & 7 — keputusan owner: isian OPSIONAL, catatan tetap bisa disimpan) ----------
// Per baris merek kedatangan: berat timbang = hasil timbang SELURUH baris itu; kg nota = jumlahKarung × beratKarung (totalKg); selisih = timbang − nota.
// Cek mutu: kadar air (%), kutu (ada/tidak), bau (normal/apek/lain), butir patah (%). Kosong = "belum ditimbang" / "tidak dicek" — BUKAN selisih 0 / mutu baik.
// CATATAN PEMERIKSAAN SAJA: totalKg, stok, modal, HPP, dan bon tetap menurut nota (mesin beku tidak membaca kolom ini). Ditulis ke baris merkList HANYA bila
// diisi (kedatangan tanpa isian = bentuk lama persis): timbangKg, kadarAir, kutu, bau, butirPatah. Tanda AWAS dihitung saat dibaca dari ambang owner
// (aturanToko/catatStok kadarAirMaks · patahMaks) — ambang diubah → tanda kedatangan lama ikut berubah.
export const TM_KUTU = [['tidak', 'tidak ada'], ['ada', 'ada kutu']];
export const TM_BAU = [['normal', 'normal'], ['apek', 'apek'], ['lain', 'bau lain']];
export const TM_KOLOM = ['timbangKg', 'kadarAir', 'kutu', 'bau', 'butirPatah', 'sampelKarung', 'sampelKg', 'kelasMutu', 'menir', 'kuning', 'butirLain', 'gabah'];
// Paket Barang masuk & mutu, Tahap 1 (owner 26 Nov 2026):
//  · TIMBANG SAMPEL — owner menimbang beberapa karung saja: sampelKarung (jumlah karung ditimbang) + sampelKg (berat semuanya) → rata-rata per karung, dan
//    PERKIRAAN berat seluruh baris = rata-rata × jumlah karung. Dipakai hanya bila "berat timbang seluruh baris" kosong; selalu ditandai perkiraan.
//  · MUTU RINCI — menir, butir kuning / rusak, butir lain (benda lain) dalam %, gabah dalam butir per 100 g; ambang PER KELAS (premium / medium) diatur owner
//    (aturanToko/catatStok.mutuKelas). Baris tanpa kelas mutu: angkanya dicatat, tidak dinilai (bukan dianggap baik).
export const TM_KELAS = [['premium', 'Premium'], ['medium', 'Medium']];
export const TM_RINCI = [['butirPatah', 'butir patah', '%', 100], ['menir', 'menir', '%', 100], ['kuning', 'butir kuning / rusak', '%', 100], ['butirLain', 'butir lain / benda lain', '%', 100], ['gabah', 'gabah', 'butir per 100 g', 1000]];
// bawaan: HANYA yang disebut riset owner (Perbadan 2/2023 — premium patah ≤ 15 %, menir ≤ 0,5 %; medium patah ≤ 25 %, menir ≤ 2 %); yang lain 0 = belum diatur
export const TM_KELAS_BAWAAN = { premium: { butirPatah: 15, menir: 0.5, kuning: 0, butirLain: 0, gabah: 0 }, medium: { butirPatah: 25, menir: 2, kuning: 0, butirLain: 0, gabah: 0 } };
// angka isian: kosong → null; angka tersimpan apa adanya; ketikan pakai aturan ckAngka (titik ribuan, koma desimal); selain angka → NaN (ditolak, bukan dianggap 0).
// Tinjauan no. 13 (9 Okt): pemisah ganda / di ujung ("15,,5", "14..5", "14,5,", "1.4.5") lolos saringan huruf tetapi tidak terbaca → NaN (DITOLAK), bukan 0 %
// (dulu lewat ckAngka jadi 0: kadar air 15,5 % tersimpan 0 %, tanda AWAS hilang; ambang patah "2..5" tersimpan 0 %)
const tmAngka = (v) => { if (typeof v === 'number') return isFinite(v) ? v : NaN; if (ckKosong(v)) return null; const t = String(v).trim(); if (!/^[\d.,]*\d[\d.,]*$/.test(t)) return NaN;
  const n = ckUbah(t); return isFinite(n) ? n : NaN; };
const tmD = (n) => String(Math.round(n * 10) / 10).replace('.', ',');
// jumlah / berat karung baris: draf = teks ketikan, tersimpan = angka; yang tidak terbaca = 0 (hanya untuk perkiraan sampel)
const ckUbahAman = (v) => { if (typeof v === 'number') return isFinite(v) ? v : 0; const n = tmAngka(v); return n === null || !isFinite(n) ? 0 : n; };
const tmTeks = (v) => (typeof v === 'number' && isFinite(v) ? String(v).replace('.', ',') : ckKosong(v) ? '' : String(v));
/**
 * Baca isian timbang & mutu satu baris — draf (teks ketikan) atau baris merkList tersimpan (angka). kgNota = totalKg baris, harga = harga beli per kg baris.
 * → { ada, masalah, timbangKg|null, kgNota, selisihKg|null, selisihPersen|null, kgKurang, kgLebih, nilaiKurang, timbangTeks,
 *     kadarAir|null, kutu, bau, butirPatah|null, dicek, mutuTeks, awas[], kolom{} (yang ditulis ke baris merkList: hanya yang diisi) }
 */
export function tmBaris(isi, kgNota, harga, atur) {
  const A = atur || aturCatat(); const x = isi || {};
  const tb = tmAngka(x.timbangKg), air = tmAngka(x.kadarAir), pt = tmAngka(x.butirPatah); const kutu = String(x.kutu || '').trim(), bau = String(x.bau || '').trim();
  const sn = tmAngka(x.sampelKarung), sk = tmAngka(x.sampelKg); const kelasMutu = String(x.kelasMutu || '').trim(); const rinci = {}; TM_RINCI.slice(1).forEach(([id]) => { rinci[id] = tmAngka(x[id]); });
  const adaRinci = TM_RINCI.slice(1).some(([id]) => rinci[id] !== null);
  const ada = tb !== null || air !== null || pt !== null || !!kutu || !!bau || sn !== null || sk !== null || adaRinci || !!kelasMutu;
  const masalah = tb !== null && !(tb > 0) ? 'berat timbang harus angka lebih dari 0 kg — kosongkan kalau belum ditimbang'
    : air !== null && !(air >= 0 && air <= 100) ? 'kadar air harus angka 0–100 % — kosongkan kalau tidak dicek'
      : pt !== null && !(pt >= 0 && pt <= 100) ? 'butir patah harus angka 0–100 % — kosongkan kalau tidak dicek'
        : kutu && !TM_KUTU.some((k) => k[0] === kutu) ? 'pilihan kutu "' + kutu + '" tidak dikenal' : bau && !TM_BAU.some((k) => k[0] === bau) ? 'pilihan bau "' + bau + '" tidak dikenal'
          : (sn !== null) !== (sk !== null) ? 'timbang sampel butuh DUA angka: jumlah karung yang ditimbang dan berat semuanya — atau kosongkan keduanya'
            : sn !== null && !(sn >= 1 && Math.round(sn) === sn) ? 'jumlah karung sampel harus bilangan bulat, minimal 1'
              : sk !== null && !(sk > 0) ? 'berat sampel harus angka lebih dari 0 kg'
                : kelasMutu && !TM_KELAS.some((k) => k[0] === kelasMutu) ? 'kelas mutu "' + kelasMutu + '" tidak dikenal'
                  : (TM_RINCI.slice(1).map(([id, nm, sat, maks]) => (rinci[id] !== null && !(rinci[id] >= 0 && rinci[id] <= maks) ? nm + ' harus angka 0–' + maks + ' ' + sat + ' — kosongkan kalau tidak dicek' : '')).filter(Boolean)[0] || '');
  const nota = ckB2(Number(kgNota) || 0); const hasil = { ada, masalah, kgNota: nota, timbangKg: null, selisihKg: null, selisihPersen: null, kgKurang: 0, kgLebih: 0, nilaiKurang: 0,
    kadarAir: null, kutu: '', bau: '', butirPatah: null, dicek: false, awas: [], tanda: [], kolom: {}, sampel: null, perkiraan: false, kelasMutu: '', rinci: {} };
  if (masalah) return Object.assign(hasil, { timbangTeks: masalah, mutuTeks: masalah });
  // timbang sampel: rata-rata per karung × jumlah karung baris = PERKIRAAN berat seluruh baris (hanya dipakai bila seluruh baris tidak ditimbang)
  const jmlKarung = Number(ckUbahAman(x.jumlahKarung)) || 0, label = Number(ckUbahAman(x.beratKarung)) || 0;
  if (sn !== null && sk !== null) { const rata = sk / sn; hasil.sampel = { karung: sn, kg: ckB2(sk), rata: Math.round(rata * 1000) / 1000, label, kurangPerKarung: label > 0 ? Math.round((label - rata) * 1000) / 1000 : null,
    perkiraanKg: jmlKarung > 0 ? ckB2(rata * jmlKarung) : null, lebihDariBaris: jmlKarung > 0 && sn > jmlKarung }; }
  const pakaiSampel = tb === null && hasil.sampel && hasil.sampel.perkiraanKg !== null; hasil.perkiraan = !!pakaiSampel;
  const timbang = tb !== null ? ckB2(tb) : pakaiSampel ? hasil.sampel.perkiraanKg : null;
  if (timbang !== null) hasil.timbangKg = timbang;
  if (timbang !== null && nota > 0) { const s = ckB2(timbang - nota); hasil.selisihKg = s; hasil.selisihPersen = Math.round(s / nota * 1000) / 10;
    hasil.kgKurang = s < 0 ? -s : 0; hasil.kgLebih = s > 0 ? s : 0; hasil.nilaiKurang = Math.round(hasil.kgKurang * (Number(harga) || 0)); }
  hasil.timbangTeks = timbang === null ? (hasil.sampel ? 'sampel ' + hasil.sampel.karung + ' karung rata-rata ' + tmD(hasil.sampel.rata) + ' kg — jumlah karung barisnya belum ada' : 'belum ditimbang') : hasil.selisihKg === null ? 'timbang ' + tmD(timbang) + ' kg — kg notanya belum ada'
    : (hasil.perkiraan ? 'PERKIRAAN dari sampel ' + hasil.sampel.karung + ' karung (rata-rata ' + tmD(hasil.sampel.rata) + ' kg per karung): ' : 'timbang ') + tmD(timbang) + ' kg · nota ' + tmD(nota) + ' kg → ' + (hasil.selisihKg === 0 ? 'pas' : (hasil.selisihKg < 0 ? 'KURANG ' : 'lebih ') + tmD(Math.abs(hasil.selisihKg)) + ' kg (' + (hasil.selisihKg > 0 ? '+' : '−') + tmD(Math.abs(hasil.selisihPersen)) + ' %)');
  hasil.kadarAir = air !== null ? ckB2(air) : null; hasil.butirPatah = pt !== null ? ckB2(pt) : null; hasil.kutu = kutu; hasil.bau = bau;
  hasil.dicek = hasil.kadarAir !== null || hasil.butirPatah !== null || !!kutu || !!bau;
  // banding pemasok (owner 26 Nov 2026): `tanda` = id tiap tanda AWAS (kadarAir · kutu · bau · butirPatah · menir · kuning · butirLain · gabah) — SATU penilai
  // ambang; potongan mutu Rp/kg di banding-pemasok-logika membaca id ini, bukan menyalin ambangnya
  const tanda = (id) => { if (hasil.tanda.indexOf(id) < 0) hasil.tanda.push(id); };
  if (hasil.kadarAir !== null && hasil.kadarAir > A.kadarAirMaks) { hasil.awas.push('kadar air ' + tmD(hasil.kadarAir) + ' % > maks ' + tmD(A.kadarAirMaks) + ' %'); tanda('kadarAir'); }
  if (kutu === 'ada') { hasil.awas.push('ada kutu'); tanda('kutu'); }
  if (bau === 'apek') { hasil.awas.push('bau apek'); tanda('bau'); }
  if (bau === 'lain') { hasil.awas.push('bau tidak normal'); tanda('bau'); }
  if (hasil.butirPatah !== null && hasil.butirPatah > A.patahMaks) { hasil.awas.push('butir patah ' + tmD(hasil.butirPatah) + ' % > maks ' + tmD(A.patahMaks) + ' %'); tanda('butirPatah'); }
  const nm = (daftar, id) => (daftar.find((k) => k[0] === id) || ['', id])[1];
  hasil.mutuTeks = !hasil.dicek ? 'tidak dicek' : [hasil.kadarAir !== null ? 'kadar air ' + tmD(hasil.kadarAir) + ' %' : 'kadar air tidak dicek', kutu ? 'kutu ' + nm(TM_KUTU, kutu) : 'kutu tidak dicek',
    bau ? 'bau ' + nm(TM_BAU, bau) : 'bau tidak dicek', hasil.butirPatah !== null ? 'butir patah ' + tmD(hasil.butirPatah) + ' %' : 'butir patah tidak dicek'].join(' · ');
  // mutu rinci: dinilai terhadap ambang KELAS baris itu (0 = ambang belum diatur → tidak dinilai); tanpa kelas → dicatat saja
  hasil.kelasMutu = kelasMutu; TM_RINCI.slice(1).forEach(([id]) => { hasil.rinci[id] = rinci[id] !== null ? ckB2(rinci[id]) : null; }); if (adaRinci) hasil.dicek = true;
  if (kelasMutu) { const K = (A.mutuKelas || TM_KELAS_BAWAAN)[kelasMutu] || {}; const nmK = TM_KELAS.find((k) => k[0] === kelasMutu)[1].toLowerCase();
    TM_RINCI.forEach(([id, nmR, sat]) => { const v = id === 'butirPatah' ? hasil.butirPatah : hasil.rinci[id]; const maks = Number(K[id]) || 0; if (v === null || v === undefined || !(maks > 0) || !(v > maks)) return;
      const teks = nmR + ' ' + tmD(v) + ' ' + sat + ' > maks ' + nmK + ' ' + tmD(maks); if (id === 'butirPatah') hasil.awas = hasil.awas.filter((t) => t.indexOf('butir patah') !== 0); hasil.awas.push(teks); tanda(id); }); }
  if (adaRinci || kelasMutu) hasil.mutuTeks = (hasil.mutuTeks === 'tidak dicek' ? '' : hasil.mutuTeks + ' · ') + (kelasMutu ? 'kelas ' + kelasMutu : 'kelas mutu belum dipilih — rincian tidak dinilai') + TM_RINCI.slice(1).filter(([id]) => hasil.rinci[id] !== null).map(([id, nmR, sat]) => ' · ' + nmR + ' ' + tmD(hasil.rinci[id]) + (sat === '%' ? ' %' : ' butir')).join('');
  if (tb !== null) hasil.kolom.timbangKg = timbang;
  if (hasil.sampel) { hasil.kolom.sampelKarung = hasil.sampel.karung; hasil.kolom.sampelKg = hasil.sampel.kg; }
  if (kelasMutu) hasil.kolom.kelasMutu = kelasMutu;
  TM_RINCI.slice(1).forEach(([id]) => { if (hasil.rinci[id] !== null) hasil.kolom[id] = hasil.rinci[id]; });
  if (hasil.kadarAir !== null) hasil.kolom.kadarAir = hasil.kadarAir;
  if (kutu) hasil.kolom.kutu = kutu;
  if (bau) hasil.kolom.bau = bau;
  if (hasil.butirPatah !== null) hasil.kolom.butirPatah = hasil.butirPatah;
  return hasil;
}
/** Isian draf (teks) dari baris merkList tersimpan — koreksi kedatangan membawa & bisa mengubah isian timbang & mutu; baris lama tanpa isian = kosong. */
export function tmDraf(m) { const o = {}; TM_KOLOM.forEach((k) => { o[k] = tmTeks(m ? m[k] : ''); }); return o; }
/** Ringkasan satu kedatangan tersimpan: baris karung (bal tidak ikut), berapa yang ditimbang / dicek, selisih, dan tanda awas mutu per baris. */
export function tmKedatangan(b, atur) {
  const A = atur || aturCatat(); const rows = ((b && b.merkList) || []).filter((m) => m && m.bentuk !== 'bal' && m.merk && (Number(m.totalKg) || 0) > 0);
  // Tahap 6: baris ikut timbang (kgTerima) kg bukunya = timbang, jadi kg NOTA = jumlah × isi karung; baris lama = kg buku + kg dipotong (rumus Tahap 2)
  const notaKg = (m) => (Number(m.kgTerima) > 0 ? ckB2((Number(m.jumlahKarung) || 0) * (Number(m.beratKarung) || 0)) : ckB2((Number(m.totalKg) || 0) + (Number(m.kgPotong) > 0 ? Number(m.kgPotong) : 0)));
  const baris = rows.map((m) => Object.assign({ merk: String(m.merk), merkPemasok: m.merkPemasok ? String(m.merkPemasok) : '', hargaPerKg: Number(m.hargaPerKg) || 0, kgPotong: Number(m.kgPotong) > 0 ? ckB2(Number(m.kgPotong)) : 0,
    kgBuku: ckB2(Number(m.totalKg) || 0), ikutTimbang: Number(m.kgTerima) > 0 }, tmBaris(m, notaKg(m), Number(m.hargaPerKg) || 0, A)));
  const t = baris.filter((x) => x.timbangKg !== null); const c = baris.filter((x) => x.dicek);
  const selisihKg = ckB2(t.reduce((a, x) => a + (x.selisihKg || 0), 0));
  return { baris, nBaris: baris.length, ditimbang: t.length, dicek: c.length, kgNota: ckB2(t.reduce((a, x) => a + x.kgNota, 0)), kgTimbang: ckB2(t.reduce((a, x) => a + x.timbangKg, 0)), selisihKg,
    kgKurang: ckB2(t.reduce((a, x) => a + x.kgKurang, 0)), kgLebih: ckB2(t.reduce((a, x) => a + x.kgLebih, 0)), nilaiKurang: t.reduce((a, x) => a + x.nilaiKurang, 0),
    awas: baris.filter((x) => x.awas.length).map((x) => ({ merk: x.merk, alasan: x.awas.slice() })),
    teks: (t.length ? 'ditimbang' + (t.length < baris.length ? ' ' + t.length + '/' + baris.length + ' baris' : '') + ' ' + (selisihKg === 0 ? 'pas' : (selisihKg > 0 ? '+' : '−') + tmD(Math.abs(selisihKg)) + ' kg') : '')
      + (c.length ? (t.length ? ' · ' : '') + (baris.some((x) => x.awas.length) ? 'mutu AWAS' : 'mutu dicek') : '') };
}
/**
 * REKAP TIMBANG & MUTU PER PEMASOK (paket brief 9 Okt) — dipasang di Stok › Barang masuk, kelak juga di kartu pemasok Harga & Pemasok.
 * opsi: { pemasok (nama persis, satu pemasok saja), dari, sampai (YYYY-MM-DD) }. Kedatangan = batchMasuk ber-baris karung (stok awal / saldo pembuka / lahir
 * buku bukan kedatangan; kedatangan yang isinya baris bal saja dihitung di `lewatBal`); tanpa nama pemasok = kelompok "(tanpa nama pemasok)".
 * Per pemasok: kedatangan = ditimbang (semua baris) + sebagian + belumTimbang; selisihKg = kgLebih − kgKurang (hanya baris yang ditimbang);
 * persenRata = selisihKg / kgNota baris yang ditimbang × 100 (tertimbang kg; null bila belum ada yang ditimbang); nilaiKurang = Σ kg kurang × harga beli
 * per kg barisnya — PERKIRAAN NILAI, TIDAK DIBUKUKAN; awas = baris yang melewati ambang owner / ada kutu / bau tidak normal. total = Σ semua pemasok.
 */
export function rekapTimbangMutu(opsi) {
  const o = opsi || {}; const A = aturCatat(); const per = {}; let lewatBal = 0;
  const pilih = o.pemasok !== undefined && o.pemasok !== null ? String(o.pemasok).trim() : null;
  ambilSemuaBatch().forEach((b) => {
    if (!b || ccFondasi(b) || b.lahirBuku) return; const pem = String(b.pemasok || '').trim() || '(tanpa nama pemasok)'; const tgl = String(b.tanggal || '');
    if (pilih !== null && pem !== pilih) return; if (o.dari && tgl < o.dari) return; if (o.sampai && tgl > o.sampai) return;
    const K = tmKedatangan(b, A); if (!K.nBaris) { if ((b.merkList || []).some((m) => m && m.bentuk === 'bal')) lewatBal += 1; return; }
    const p = per[pem] || (per[pem] = { pemasok: pem, kedatangan: 0, ditimbang: 0, sebagian: 0, belumTimbang: 0, barisSemua: 0, barisTimbang: 0, kgNota: 0, kgTimbang: 0, selisihKg: 0, kgKurang: 0, kgLebih: 0,
      nilaiKurang: 0, dicek: 0, barisDicek: 0, kedatanganAwas: 0, awas: [], terakhir: '' });
    p.kedatangan += 1; if (K.ditimbang === K.nBaris) p.ditimbang += 1; else if (K.ditimbang > 0) p.sebagian += 1; else p.belumTimbang += 1;
    p.barisSemua += K.nBaris; p.barisTimbang += K.ditimbang; p.kgNota = ckB2(p.kgNota + K.kgNota); p.kgTimbang = ckB2(p.kgTimbang + K.kgTimbang); p.selisihKg = ckB2(p.selisihKg + K.selisihKg);
    p.kgKurang = ckB2(p.kgKurang + K.kgKurang); p.kgLebih = ckB2(p.kgLebih + K.kgLebih); p.nilaiKurang += K.nilaiKurang; if (K.dicek) p.dicek += 1; p.barisDicek += K.dicek;
    if (K.awas.length) { p.kedatanganAwas += 1; K.awas.forEach((x) => p.awas.push({ batchId: b.id, tanggal: tgl, merk: x.merk, alasan: x.alasan })); }
    if (tgl > p.terakhir) p.terakhir = tgl; });
  const daftar = Object.keys(per).map((k) => per[k]);
  daftar.forEach((p) => { p.persenRata = p.kgNota > 0 ? Math.round(p.selisihKg / p.kgNota * 1000) / 10 : null; p.awas.sort((x, y) => y.tanggal.localeCompare(x.tanggal) || x.merk.localeCompare(y.merk)); });
  // urutan: yang punya AWAS dulu, lalu kedatangan terbanyak; kelompok "(tanpa nama pemasok)" selalu paling bawah
  const tanpaNama = (p) => (p.pemasok === '(tanpa nama pemasok)' ? 1 : 0);
  daftar.sort((x, y) => tanpaNama(x) - tanpaNama(y) || y.kedatanganAwas - x.kedatanganAwas || y.kedatangan - x.kedatangan || x.pemasok.localeCompare(y.pemasok));
  const total = { kedatangan: 0, ditimbang: 0, sebagian: 0, belumTimbang: 0, barisSemua: 0, barisTimbang: 0, kgNota: 0, kgTimbang: 0, selisihKg: 0, kgKurang: 0, kgLebih: 0, nilaiKurang: 0, dicek: 0, barisDicek: 0, kedatanganAwas: 0 };
  daftar.forEach((p) => Object.keys(total).forEach((k) => { total[k] = ['kgNota', 'kgTimbang', 'selisihKg', 'kgKurang', 'kgLebih'].indexOf(k) >= 0 ? ckB2(total[k] + p[k]) : total[k] + p[k]; }));
  total.persenRata = total.kgNota > 0 ? Math.round(total.selisihKg / total.kgNota * 1000) / 10 : null;
  return { pemasok: daftar, total, lewatBal, atur: { kadarAirMaks: A.kadarAirMaks, patahMaks: A.patahMaks, mutuBawaan: A.mutuBawaan } };
}
// audit 39b no. 30: baris BAL (beli jadi, sistem lama) kedatangan yang dikoreksi TIDAK diubah dari sini — ikut tertulis APA ADANYA (hanya nomor barisnya).
// Nilainya bagian bon / belanja kedatangan itu, dan bongkar tetap dibagi ke SEMUA baris termasuk bal (porsinya sudah di modal per bag pasangan beli-jadi) — sama dengan mesin.
const ckBarisBal = (batch) => ((batch && batch.merkList) || []).filter((m) => m && m.bentuk === 'bal');
// ---------- KEMASAN JADI DARI PEMASOK (owner 26 Nov 2026: karung kecil — 5 kg, 10 kg, 2,5 kg, … — boleh masuk buku KEMASAN dan dijual per kemasan) ----------
// Bentuk dokumennya = baris BAL sistem lama, yang sudah dikenal mesin beku: baris kedatangan ber-`bentuk: 'bal'` (nilainya tetap bagian bon / belanja tunai,
// dilewati buku beras per kg) + SATU dokumen produksi beli-jadi pasangannya (`beliJadi`, `dariBatch`) yang melahirkan unit di buku Kemasan TANPA memakai
// beras karung maupun kantong. Modal per kemasan = (nilai baris + porsi bongkar & ongkos kirim menurut kg) ÷ jumlah kemasan — rumus hitungHppMerkDalamBatch.
// Hanya kedatangan BARU di lembar owner; koreksi kedatangan membawa baris itu apa adanya (penjaga baris bal yang sudah ada).
export const KJ_MAKS_UNIT = 100000;
function ckBarisKemasan(b, i, aturMutu) {
  const jumlah = ckAngka(b.jumlahKarung); const berat = ckAngka(b.beratKarung) || 0; const harga = ckAngka(b.hargaPerKg); const nama = String(b.merk || '').trim();
  const terisi = !!nama || jumlah > 0 || harga > 0;
  const masalah = !terisi ? '' : !nama ? 'nama kemasannya belum diisi' : nama.indexOf('|') >= 0 ? 'nama kemasan tidak boleh memakai garis tegak' : !(jumlah > 0) ? 'jumlah kemasannya belum diisi'
    : Math.round(jumlah) !== jumlah ? 'jumlah kemasan harus bilangan bulat (kemasan dihitung per buah)' : jumlah > KJ_MAKS_UNIT ? 'jumlah kemasannya terlalu besar — periksa ketikannya' : !(harga > 0) ? 'harga beli per kg belum diisi'
      : !(berat >= UK_BATAS.min && berat <= UK_BATAS.maks) ? 'isi kemasannya ' + ukD(berat) + ' kg — harus ' + ukD(UK_BATAS.min) + '–' + UK_BATAS.maks + ' kg' : '';
  const totalKg = ckB2(jumlah * berat);
  return { ke: i + 1, kemasan: true, merk: nama, merkSimpan: nama, merkKetik: nama, indukUkuran: '', merkAsal: '', varian: '', namaMutu: '', vr: { perlu: false }, jumlahKarung: jumlah, beratKarung: berat, hargaPerKg: harga, totalKg, kgNota: totalKg, kgPotong: 0,
    subtotalHarga: Math.round(totalKg * harga), terisi, masalah, ditolak: false, alasanTolak: '', sah: false, kemasanSah: terisi && !masalah, hargaLalu: 0, baru: false, saranVarian: [], varianInduk: [], kelas: '', kelasAsal: '', kelasPilih: false,
    keSendiri: false, merkPemasok: '', lalu: null, laluKelas: null, arah: null, kelasTanya: '', calonKelas: [], cek: tmBaris({}, 0, 0, aturMutu) };
}
/** Nama + ukuran kemasan jadi yang sudah ada di buku Kemasan (calon ketikan baris kemasan jadi), terbanyak stoknya dulu. */
export function kjCalonNama() { const st = ingatStokKemasan(); const hit = {}; Object.keys(st).forEach((k) => { const x = st[k]; if (x && x.namaProduk) hit[x.namaProduk] = (hit[x.namaProduk] || 0) + Math.max(0, Number(x.sisaUnit) || 0); });
  return Object.keys(hit).sort((a, b) => hit[b] - hit[a] || a.localeCompare(b)); }
/** Hitung draf: tiap baris kg, subtotal, alokasi bongkar & HPP per kg (rumus hitungHppMerkDalamBatch sistem berjalan) + masalah per baris. */
export function hitungMasuk(draf) {
  // putaran 27 (Bagian 5, owner 27 Sep): nama WADAH / kelas mutu (IR64 Apex dkk.) tidak pernah lagi dibukukan lewat barang masuk — kecuali nama wadah yang
  // sekaligus merek karung pemasok (Aturan wadah). Koreksi kedatangan lama boleh tetap memakai nama yang sudah tertulis di kedatangan itu.
  const kelas = wbNamaKelas(); const wadahStok = petaBukuWadah(); const lamaB = draf.id ? ambilSemuaBatch().find((x) => String(x.id) === String(draf.id)) : null;
  const namaLama = {}; ((lamaB && lamaB.merkList) || []).forEach((m) => { if (m.merk) namaLama[m.merk] = true; });
  // putaran 28 (owner 28 Sep): karung 25 kg merek yang datang DUA ukuran dibukukan ke buku sendiri 'Merek 25 kg' (buku merek = karung 50 kg)
  const ukuran = petaUkuran(); const terpisah = indukTerpisah();
  const ada50 = {}; (draf.baris || []).forEach((b) => { if ((ckAngka(b.beratKarung) || 50) === 50) ada50[String(b.merk || '').trim()] = true; });
  // audit 39b no. 35 (owner 30 Sep): merek yang dijual per liter langsung / kelas sendiri TIDAK punya buku per ukuran — karung 25 kg-nya masuk buku induk seperti dulu
  const tanpaUkuran = ckTanpaBukuUkuran();
  const duaUkuran = (m) => !!m && !ukuran[m] && !namaLama[m] && !tanpaUkuran[m] && (!!(terpisah[m] && terpisah[m][25]) || merkPunyaKarungBerat(m, 50) || !!ada50[m]);
  // putaran 30 (owner 28 Sep): merek BARU (belum punya buku / katalog) → kelas mutu. Kelas BERWADAH: buku tetap atas nama merek + peta merek → kelas (lapisan baca).
  // Kelas TANPA WADAH (kelasSendiri): baris dibukukan ATAS NAMA KELAS, merek pemasok jadi keterangan `merkPemasok`. Koreksi kedatangan lama: kelas tidak ditanya.
  const sendiri = kmKelasSendiri(); const calonKelas = kmCalonKelas(); const bolehKelas = {}; calonKelas.forEach((c) => { bolehKelas[c.nama] = true; });
  const pemasokDraf = String(draf.pemasok || '').trim();
  const aturMutu = aturCatat();   // paket brief 9 Okt: ambang mutu owner, sekali per hitungan
  // Tahap 1 (owner 26 Nov 2026): ONGKOS KIRIM supir pemasok — masuk modal beras bersama upah bongkar (dibagi per kg, rumus mesin yang sama), tunai dari laci
  const bongkar = ckAngka(draf.bongkar); const ongkir = ckAngka(draf.ongkir); const baris = (draf.baris || []).map((b, i) => {
    if (b.masuk === 'kemasan' && !draf.id) return ckBarisKemasan(b, i, aturMutu);
    const jumlah = ckAngka(b.jumlahKarung); const berat = ckAngka(b.beratKarung) || 50; const harga = ckAngka(b.hargaPerKg); const merkKetik = String(b.merk || '').trim();
    // paket brief 9 Okt (butir 6 & 7): isian timbang & mutu baris ini — catatan pemeriksaan, tidak mengubah kg / modal / bon
    const cek = tmBaris(b, jumlah * berat, harga, aturMutu);
    // Tahap 2 (owner 26 Nov 2026): kg yang DIPOTONG dari baris ini — klaim kurang timbang yang disetujui pemasok ("kg ikut yang datang") atau beras yang
    // dikembalikan ke pemasok. Kg buku & nilai bon baris = (jumlah × isi karung − kg dipotong) × harga; harga per kg TIDAK berubah.
    const potong = Math.max(0, ckB2(ckUbahAman(b.kgPotong)));
    // Tahap 6 (owner 25 Nov 2026, "stok ikut timbang"): kedatangan BARU (dan koreksi kedatangan yang sudah ikut timbang) membukukan kg HASIL TIMBANG
    // (seluruh baris, atau perkiraan timbang sampel) — kurang maupun lebih dari nota. Uang ke pemasok tetap dari nota: nilai baris = (jumlah × isi karung −
    // kg dipotong klaim / retur) × harga, jadi modal per kg naik / turun sedikit. Retur sesudah masuk stok = kgRetur (stok & bon turun); klaim belakangan
    // hanya menurunkan bon (stoknya sudah dari timbang). Baris lama (kedatangan sebelum Tahap 6) tetap rumus lama: kg buku = jumlah × isi − kg dipotong.
    const ikut = !draf.id || !!draf.ikutTimbang; const kgNota = ckB2(jumlah * berat); const kgTagih = ckB2(kgNota - potong);
    const kgRetur = ikut ? Math.max(0, ckB2(ckUbahAman(b.kgRetur))) : 0; const kgTerima = ikut && cek.timbangKg !== null && !cek.masalah ? cek.timbangKg : null;
    const belumTimbang = ikut && kgTerima === null; const rasioTimbang = kgTerima !== null && kgNota > 0 ? kgTerima / kgNota : null;
    const kgBuku = !ikut ? kgTagih : kgTerima !== null ? ckB2(kgTerima - kgRetur) : ckB2(kgTagih - kgRetur);
    // baris DITOLAK saat datang: tidak masuk stok & tidak masuk bon — hanya dicatat (nama, jumlah, alasan) sebagai bahan surat untuk pemasok
    const ditolak = !!b.ditolak; const alasanTolak = String(b.alasanTolak || '').trim();
    const baru = !draf.id && !!merkKetik && !vrAda(merkKetik) && !kelas[merkKetik.split(' \u00b7 ')[0]] && !wadahStok[merkKetik] && !ukuran[merkKetik] && !sendiri[merkKetik];
    // owner 22 Nov 2026: draf TABLET (tanpaTebakKelas) tidak memakai tebakan kelas — merek baru dibukukan atas nama yang diketik, kelasnya diatur owner
    const tebak = baru && !draf.tanpaTebakKelas ? kmKelasMerk(merkKetik) : { kelas: '', asal: '' };
    const saranVarian = baru ? ckSaranVarian(merkKetik) : [];   // audit 39b no. 43: "TH" padahal bukunya "TH · House" → layar bertanya "pakai itu?"
    const kelasPilih = !!b.kelasPilih; const kelasKetik = String(b.kelas || '').trim();
    const kelasBaris = !baru ? '' : kelasPilih ? (bolehKelas[kelasKetik] ? kelasKetik : '') : (tebak.asal === 'tebakan' && bolehKelas[tebak.kelas] ? tebak.kelas : '');
    const kelasAsal = !baru || !kelasBaris ? (baru && kelasPilih ? 'owner' : '') : kelasPilih ? 'owner' : 'tebakan';
    const keSendiri = !!(kelasBaris && sendiri[kelasBaris]);
    // perbaikan 28 Sep: KOREKSI kedatangan yang mengganti nama baris ke kelas tanpa wadah (mis. CM → Ketan Putih) membawa nama asli baris sebagai merkPemasok
    // (draf koreksi mengingat merkAsal tiap baris; merkPemasok yang sudah ada tidak ditimpa)
    const asalKoreksi = draf.id ? String(b.merkAsal || '').trim() : ''; const lamaPemasok = draf.id ? String(b.merkPemasok || '').trim() : '';
    const bawaAsal = !!asalKoreksi && !!merkKetik && merkKetik !== asalKoreksi && !!sendiri[merkKetik] && !sendiri[asalKoreksi] && !lamaPemasok;
    const merk = keSendiri ? kelasBaris : merkKetik; const merkPemasok = keSendiri ? merkKetik : bawaAsal ? asalKoreksi : lamaPemasok;
    // paket brief 9 Okt: baris yang cuma berisi timbang / cek mutu tetap dianggap terisi (ditanya namanya, tidak dibuang diam-diam)
    const terisi = !!merk || jumlah > 0 || harga > 0 || cek.ada; const masalah = !terisi ? '' : !merk ? 'nama berasnya belum dipilih' : ukuran[merk] && !namaLama[merk] ? merk + ' itu buku karung ' + ukuran[merk].berat + ' kg ' + ukuran[merk].induk + ' — tulis "' + ukuran[merk].induk + '" dengan ukuran ' + ukuran[merk].berat + ' kg, bukunya dipilih otomatis' : wadahStok[merk] ? merk + ' itu buku KHUSUS (isi wadah / karung sisihan wadah / kemasan adukan yang dibuka), bukan merek pemasok — tulis merek yang tertera di karungnya' : kelas[merk.split(' \u00b7 ')[0]] && !namaLama[merk] ? merk + ' itu nama WADAH / kelas mutu, bukan merek karung — tulis merek yang tertera di karungnya'
      : !(jumlah > 0) ? 'jumlah karungnya belum diisi' : !(harga > 0) ? 'harga beli per kg belum diisi'
        : !(berat >= UK_BATAS.min && berat <= UK_BATAS.maks) ? 'isi karungnya ' + ukD(berat) + ' kg — harus ' + ukD(UK_BATAS.min) + '–' + UK_BATAS.maks + ' kg'
        : ditolak && alasanTolak.length < 3 ? 'baris ini ditolak — tulis alasannya' : ditolak && potong > 0 ? 'baris yang ditolak tidak bisa sekaligus dipotong' : potong > 0 && !(kgTagih > 0.004) ? 'kg yang dipotong (' + tmD(potong) + ' kg) menghabiskan seluruh baris — hapus barisnya atau kurangi potongannya'
          : cek.masalah ? cek.masalah
            // Tahap 6: hasil timbang jadi angka BUKU — ketikan yang jelas salah (berat satu karung diketik sebagai berat seluruh sampel, angka kelebihan nol) ditolak
            : !ditolak && rasioTimbang !== null && (rasioTimbang < CS_BATAS.bawah || rasioTimbang > CS_BATAS.atas) ? 'hasil timbang ' + tmD(kgTerima) + ' kg = ' + tmD(rasioTimbang * 100) + ' % dari nota ' + tmD(kgNota) + ' kg — di luar ' + Math.round(CS_BATAS.bawah * 100) + '–' + Math.round(CS_BATAS.atas * 100) + ' %, periksa ketikannya (berat SELURUH baris / SELURUH sampel, bukan per karung)'
              : !ditolak && kgRetur > 0 && kgTerima !== null && !(kgBuku > 0.004) ? 'kg yang dikembalikan (' + tmD(kgRetur) + ' kg) menghabiskan seluruh baris' : '';
    // putaran 27 (Bagian 2): nama yang sudah punya buku & harga beli beda > batas dari modal berjalan → "sama barangnya / beda mutu?" (koreksi tidak ditanya)
    const vr = !draf.id && terisi && !masalah ? vrPerluTanya(merk, harga) : { perlu: false };
    // putaran 27 (Bagian 3): nama yang DIARSIPKAN datang lagi → wajib dijawab: pulihkan (sama barangnya) atau jadi varian
    const diArsip = !draf.id && terisi && !masalah && arBeras(merk); if (diArsip) vr.arsip = true;
    if (diArsip && arDihapusBeras(merk)) vr.dihapus = true;   // 3b (owner 8 Des 2026): nama yang DIHAPUS PERMANEN datang lagi — kalimatnya menyebut hapus, jalannya sama
    const pilih = b.varian === 'sama' || b.varian === 'beda' ? b.varian : ''; const merkVarian = pilih === 'beda' ? vrNama(merk, b.namaMutu, draf.tanggal) : merk;
    // SCM-9: "beda mutu" tanpa nama = "<induk> · <hari> <bulan>" TANPA tahun. Nama bertanggal yang SUDAH dikenal (buku / katalog / arsip) tetapi tidak
    // lahir dari kedatangan hidup bertanggal sama (tahun lalu, sesudah tutup buku) = barang lain → modalnya akan dirata-rata dengan barang lama. Ditolak
    // dengan kalimat; kedatangan lain di hari yang sama (dua truk sehari) tetap boleh bergabung ke varian hari itu.
    const masalahVr = !draf.id && !masalah && !ditolak && pilih === 'beda' && !String(b.namaMutu || '').trim() && (vrAda(merkVarian) || arBeras(merkVarian)) && !ckVarianHariIni(merkVarian, draf.tanggal, draf.id)
      ? 'nama "' + merkVarian + '" sudah dipakai barang lain (bukan kedatangan hari ini) — tulis nama mutunya; kalau memang barang yang sama, tulis "' + merkVarian + '" di kotak nama beras' : '';
    const keUkuran = berat === 25 && duaUkuran(merkVarian); const merkSimpan = keUkuran ? kunciUkuran(merkVarian, 25) : merkVarian;
    const indukUkuran = keUkuran ? merkVarian : ukuran[merkSimpan] ? ukuran[merkSimpan].induk : '';
    // harga lalu: merek dikenal = mesin (+ tanggal & pemasok dari riwayat); merek baru berkelas = kedatangan terakhir KELAS itu (pemasok yang dipilih diutamakan)
    const lalu = merk && !masalah ? kmHargaLaluMerk(merk, draf.id) : null; const laluKelas = baru && kelasBaris && !keSendiri ? kmHargaLaluKelas(kelasBaris, pemasokDraf, null) : null;
    const arah = kmArah(harga, lalu ? lalu.harga : laluKelas ? laluKelas.harga : 0); const kelasTanya = baru && !keSendiri && laluKelas ? kmKalimatKelas(harga, laluKelas) : '';
    // owner 28 Nov 2026: harga beli dibanding kedatangan terakhir KELAS + VARIAN yang sama (mis. IR64 Apex · Royal, pemasok / merek pemasok mana pun) — cuma tanda
    const arahVarian = merk && !masalah ? kmBandingVarian(merkVarian, harga, draf.id, kelasBaris) : null;
    // owner 7 Okt (FJN berbuku + FJN · Imperial di katalog): nama yang SUDAH berbuku tapi punya varian → pita "yang datang ini yang mana?" — bukan penolakan,
    // supaya karung yang dimaksud varian tidak masuk buku induk diam-diam. Koreksi kedatangan, baris yang sudah dijawab sama/beda mutu: tidak ditawari.
    const varianInduk = !draf.id && !baru && !!merk && !pilih && merk.indexOf('·') < 0 && !wadahStok[merk] && !ukuran[merk] && !kelas[merk] && !sendiri[merk] ? ckSaranVarian(merk).filter((v) => v.nama.indexOf(' · ') > 0) : [];
    // masalahVr ikut "masalah" (simpan ditolak, baris ditandai) tetapi tidak menutup pertanyaan varian (sah) — owner masih bisa menulis nama mutunya di sana
    return { ke: i + 1, merk, merkSimpan, indukUkuran, merkAsal: asalKoreksi, varian: pilih, namaMutu: String(b.namaMutu || ''), vr, jumlahKarung: jumlah, beratKarung: berat, hargaPerKg: harga, totalKg: kgBuku, kgNota, kgPotong: potong, kgTagih, subtotalHarga: Math.round(kgTagih * harga), terisi, masalah: masalah || masalahVr, ditolak, alasanTolak, sah: terisi && !masalah && !ditolak,
      ikutTimbang: ikut, kgTerima, kgRetur, belumTimbang,
      hargaLalu: merk ? hargaSebelumnya(merk) : 0,
      merkKetik, baru, saranVarian, varianInduk, kelas: kelasBaris, kelasAsal, kelasPilih, keSendiri, merkPemasok, lalu, laluKelas, arah, arahVarian, kelasTanya, calonKelas: baru ? calonKelas : [], mutuKelas: baru && kelasBaris && !keSendiri ? ckMutuDiKelas(kelasBaris) : [], cek }; });
  const sah = baris.filter((b) => b.sah); const tolakDatang = baris.filter((b) => b.terisi && !b.masalah && b.ditolak);
  const bal = ckBarisBal(lamaB); const nilaiBal = bal.reduce((a, m) => a + (Number(m.subtotalHarga) || 0), 0);
  const kms = baris.filter((b) => b.kemasanSah); const nilaiKemasan = kms.reduce((a, b) => a + b.subtotalHarga, 0);
  const hpp = hitungHppMerkDalamBatch(sah.map((b) => ({ merk: b.merkSimpan, totalKg: b.totalKg, subtotalHarga: b.subtotalHarga })).concat(kms.map((b) => ({ merk: b.merk, totalKg: b.totalKg, subtotalHarga: b.subtotalHarga }))).concat(bal.map((m) => ({ merk: m.merk, totalKg: Number(m.totalKg) || 0, subtotalHarga: Number(m.subtotalHarga) || 0 }))), bongkar + ongkir);
  sah.forEach((b, i) => { b.alokasiBongkar = Math.round(hpp[i].alokasiBongkar); b.hppPerKg = hpp[i].hppPerKg; });
  // paket C (SCM-1): modal per kemasan = rumus yang SAMA dengan persetujuan titipan upah bongkar / ongkos kirim (tpModalPerKemasan, titipan-logika)
  kms.forEach((b, j) => { const x = hpp[sah.length + j]; b.alokasiBongkar = Math.round(x.alokasiBongkar); b.hppPerKg = x.hppPerKg; b.hppPerUnit = tpModalPerKemasan(b.subtotalHarga, x.alokasiBongkar, b.jumlahKarung); });
  // potongan pemasok ini yang MENUNGGU pembelian berikutnya (lihat bagian "dipotong di pembelian berikutnya" di bawah) — ditawarkan di kedatangan baru
  const tunggu = !draf.id && pemasokDraf ? ptMenunggu(pemasokDraf) : []; const potongTunggu = tunggu.reduce((a, x) => a + x.rp, 0); const pakaiPotong = !!draf.pakaiPotong && potongTunggu > 0;
  // paket KPI laba (butir 12): HPP per kg baris ini dibanding batas owner — TANDA saja (tegas `>`), kedatangan tetap boleh dicatat
  sah.forEach((b) => { const bt = ckBatasHpp(b.indukUkuran || b.merk, aturMutu.hppMaks); b.hppMaks = bt; b.lewatHppMaks = bt > 0 && b.hppPerKg > bt; });
  const karung = sah.reduce((a, b) => a + b.jumlahKarung, 0); const kg = ckB2(sah.reduce((a, b) => a + b.totalKg, 0)); const nilaiBeras = sah.reduce((a, b) => a + b.subtotalHarga, 0);
  // paket brief 9 Okt: ringkasan timbang & mutu draf (baris sah saja) — pembanding, bukan angka buku
  const tb = sah.filter((b) => b.cek.timbangKg !== null);
  // pembanding timbang = kg NOTA (jumlah × isi karung) — baris ikut timbang (Tahap 6) kg bukunya sudah = timbang, jadi tidak bisa dipakai sebagai nota
  const timbang = { baris: sah.length, ditimbang: tb.length, kgNota: ckB2(tb.reduce((a, b) => a + (b.ikutTimbang ? b.kgNota : b.totalKg), 0)), selisihKg: ckB2(tb.reduce((a, b) => a + (b.cek.selisihKg || 0), 0)),
    nilaiKurang: tb.reduce((a, b) => a + b.cek.nilaiKurang, 0), dicek: sah.filter((b) => b.cek.dicek).length, awas: sah.filter((b) => b.cek.awas.length).length };
  timbang.persen = timbang.kgNota > 0 ? Math.round(timbang.selisihKg / timbang.kgNota * 1000) / 10 : null;
  // klaim LANGSUNG saat datang (owner 26 Nov 2026): kg yang dipotong di lembar ini — nilai & kg baris sudah dari kg yang benar-benar datang
  const potongKg = ckB2(sah.reduce((a, b) => a + b.kgPotong, 0)); const potongRp = sah.reduce((a, b) => a + (b.kgPotong > 0 ? Math.round(b.kgNota * b.hargaPerKg) - b.subtotalHarga : 0), 0);
  // Tahap 6: ringkasan "nota X kg → dibukukan Y kg, uang tetap" (baris karung sah); belum ditimbang = baris yang menahan simpan kedatangan ikut timbang
  const ikutS = sah.filter((b) => b.ikutTimbang); const kgNotaIkut = ckB2(ikutS.reduce((a, b) => a + b.kgNota, 0)); const kgBukuIkut = ckB2(ikutS.reduce((a, b) => a + b.totalKg, 0));
  const ikutTimbang = { ikut: !draf.id || !!draf.ikutTimbang, baris: ikutS.length, belum: sah.filter((b) => b.belumTimbang), kgNota: kgNotaIkut, kgBuku: kgBukuIkut, selisihKg: ckB2(kgBukuIkut - kgNotaIkut) };
  return { baris, sah, kemasan: kms, nilaiKemasan, unitKemasan: kms.reduce((a, b) => a + b.jumlahKarung, 0), kgKemasan: ckB2(kms.reduce((a, b) => a + b.totalKg, 0)), tunggu, potongTunggu, pakaiPotong, ikutTimbang,
    ditolak: tolakDatang, potongKg, potongRp, bongkar, ongkir, karung, kg, nilaiBeras, nilaiBal, total: nilaiBeras + nilaiKemasan + nilaiBal + bongkar + ongkir, bermasalah: baris.filter((b) => b.terisi && b.masalah), tanyaVarian: sah.filter((b) => (b.vr.perlu || b.vr.arsip) && !b.varian), timbang,
    lewatHppMaks: sah.filter((b) => b.lewatHppMaks) };
}
/** Susun dokumen kedatangan (baru, atau koreksi bila draf.id menunjuk batch yang ada). yakin = sudah ditanya soal karung sedikit / tanggal mundur. */
// ---------- BON KEDATANGAN YANG SUDAH DIBAYAR (audit 39b no. 2) ----------
// Pembayaran bon pemasok menempel ke bonnya lewat bonId (= id kedatangan) + nama pemasok PERSIS. Mesin utang pemasok (beku, tidak diubah)
// mengalirkan pembayaran yang bonnya hilang / berganti ke bon TERTUA pemasok itu, dan per tanggal membuangnya — jadi koreksi cara bayar, nama
// pemasok, tanggal sesudah bayar, nilai di bawah yang dibayar, atau hapus kedatangan membuat bon LAIN tampak lunas tanpa uang dan kas keluar
// terhitung dua kali. Dijaga di SATU pintu: susunSimpanMasuk (juga dipakai koreksi HPP) & susunHapusKedatangan.
/**
 * Uang yang DITUJUKAN ke bon kedatangan ini: pembayaran yang menunjuknya (bonId = id kedatangan, nama pemasok persis sama), tanggal tertua dulu.
 * dibayar = Σ nominalnya, paling banyak nilai bon (Σ subtotalHarga) — kelebihannya sudah mengalir ke bon lain dan bukan milik bon ini. Uang yang
 * mengalir TANPA tujuan (pembayaran lama tanpa bonId, kelebihan bayar yang terserap) tidak mengunci: aturan mesin (FIFO) memang memindahkannya,
 * dan kedatangan salah catat yang menyerap kelebihan bayar tetap bisa dihapus (tinjauan 30 Sep). dibayarMesin = nilai − sisa di hitungUtangPemasok
 * (pembanding). Kedatangan tunai / stok awal / tanpa pemasok → 0.
 * SCM-3: tiap entri `bayar` membawa dariPotongan (true = potongan klaim / retur lalu yang dibukukan sebagai "bayar bon", BUKAN uang) supaya tanda
 * terima barang masuk tidak mencetaknya dua kali (sebagai Potongan DAN sebagai Bayar). dibayar & dibayarMesin tidak berubah.
 */
export function ckBayarBon(batch) {
  const kosong = { dibayar: 0, dibayarMesin: 0, nilai: 0, bayar: [], bayarPertama: '' };
  const pem = String((batch && batch.pemasok) || '').trim();
  if (!batch || batch.stokAwal || !batchDiutang(batch) || !pem) return kosong;
  const id = String(batch.id); const nilai = (batch.merkList || []).reduce((a, m) => a + (Number(m.subtotalHarga) || 0), 0);
  const bayar = ambilUtangPemasokMutasi().filter((m) => m && m.tipe === 'bayar' && String(m.bonId || '') === id && String(m.pemasok || '').trim() === pem)
    .map((m) => ({ id: m.id, tanggal: String(m.tanggal || ''), nominal: Number(m.nominal) || 0, dariPotongan: m.dariPotongan === true })).sort((x, y) => x.tanggal.localeCompare(y.tanggal));
  const tunjuk = bayar.reduce((a, x) => a + x.nominal, 0); const dibayar = Math.round(Math.min(nilai, tunjuk));   // batas atas = nilai bon (bukan penjepit diam: kelebihannya bukan milik bon ini)
  const px = hitungUtangPemasok().find((p) => p.pemasok === pem); const bon = px ? px.bon.find((x) => String(x.id) === id) : null;
  return { dibayar: dibayar > 0.5 ? dibayar : 0, dibayarMesin: Math.round(nilai - (bon ? bon.sisa : 0)), nilai, bayar, bayarPertama: bayar.length ? bayar[0].tanggal : '' };
}
export const ckBayarBonId = (id) => ckBayarBon(ambilSemuaBatch().find((b) => String(b.id) === String(id)) || null);
/** Satu kedatangan tersimpan menurut id (null = tidak ada) — bahan tanda terima barang masuk (terima-barang-panel.js). */
export const batchKedatangan = (id) => ambilSemuaBatch().find((b) => String(b.id) === String(id)) || null;
const ckKalimatBayar = (bb) => 'Bon kedatangan ini sudah dibayar ' + RP(bb.dibayar) + (bb.bayar.length ? ' (' + bb.bayar.map((x) => x.tanggal ? tanggalPendek(x.tanggal) : 'tanpa tanggal').join(', ') + ')' : '');
const CK_BETUL_BAYAR = ' Pembetulan pembayaran bon belum ada di sistem baru.';
const CK_PINDAH = 'Pembayaran yang ditujukan ke bon ini akan pindah ke bon lain pemasok ini yang masih terbuka (atau jadi kelebihan bayar, atau hilang dari buku bon kalau pemasok ini tidak punya bon lain sama sekali)';
/**
 * Ejaan pemasok: mesin utang mengelompokkan per nama PERSIS, layar per huruf kecil — "roda mas" yang diketik jadi pemasok terpisah di mesin.
 * Nama yang sama kecuali huruf/spasi → ejaan yang sudah dipakai (kedatangan terbaru dulu, lalu pembayaran/bon lama). Nama persis yang sudah
 * dipakai, atau pemasok baru, apa adanya. kecualiId = kedatangan yang sedang dikoreksi (ejaan lamanya sendiri tidak memaksa).
 */
export function ckEjaanPemasok(nama, kecualiId) {
  const t = String(nama || '').trim(); const k = kunciPelanggan(t); if (!k) return t;
  const calon = [];
  ambilSemuaBatch().forEach((b) => { if (!b || b.stokAwal || b.lahirBuku || (kecualiId !== undefined && kecualiId !== null && String(b.id) === String(kecualiId))) return;
    const e = String(b.pemasok || '').trim(); if (e && kunciPelanggan(e) === k) calon.push([e, Number(b.id) || 0]); });
  ambilUtangPemasokMutasi().forEach((m) => { const e = String((m && m.pemasok) || '').trim(); if (e && kunciPelanggan(e) === k) calon.push([e, -1]); });
  if (!calon.length || calon.some((c) => c[0] === t)) return t;
  calon.sort((a, b) => b[1] - a[1]); return calon[0][0];
}
export function susunSimpanMasuk(draf, w, yakin, S) {
  const atur = aturCatat(); const h = hitungMasuk(draf); const pemasokKetik = String(draf.pemasok || '').trim();
  const lama = draf.id ? ambilSemuaBatch().find((b) => String(b.id) === String(draf.id)) : null;
  const pemasok = ckEjaanPemasok(pemasokKetik, lama ? lama.id : null);   // audit 39b no. 2: satu ejaan per pemasok (mesin utang memisah per ejaan)
  if (draf.id && !lama) return { tolak: 'Kedatangan yang dikoreksi sudah tidak ada' };
  if (ccFondasi(lama)) return { tolak: 'Batch fondasi (stok awal / saldo pembuka) menopang seluruh stok & modal — tidak diubah dari sini' };
  if (!pemasok) return { tolak: 'Nama pemasoknya belum diisi' };
  // tinjauan rantai laporan (no. 11): nama sistem (stok awal / tutup buku / lahir buku) bukan pemasok — bonnya akan menggantung tanpa kartu pemasok
  if (namaSistemPemasok(pemasok)) return { tolak: '"' + pemasok + '" nama yang dipakai sistem, bukan pemasok — ketik nama pemasok yang mengirim barangnya' };
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(draf.tanggal || ''))) return { tolak: 'Tanggal datangnya belum benar' };
  if (h.bermasalah.length) return { tolak: 'Baris ' + h.bermasalah.map((b) => b.ke + (b.merk ? ' (' + b.merk + ')' : '')).join(', ') + ': ' + h.bermasalah[0].masalah + ' — lengkapi atau kosongkan barisnya' };
  if (!h.sah.length && !h.kemasan.length && !(lama && ckBarisBal(lama).length)) return { tolak: 'Isi minimal satu baris: nama beras, jumlah karung, dan harga per kg' };
  // Tahap 6 (owner 25 Nov 2026) DIUBAH owner 3 Des 2026 ("kasian supir pemasok nunggu terlalu lama … klaim bisa belakangan"): timbang TIDAK wajib lagi.
  // Baris yang belum ditimbang disimpan dengan kg nota; timbang & klaim diisi belakangan lewat Koreksi kedatangan → "Betulkan jadi kg timbang" (hitungBetulTimbang).
  if (h.bongkar < 0) return { tolak: 'Upah bongkar tidak boleh minus' };
  if (h.ongkir < 0) return { tolak: 'Ongkos kirim tidak boleh minus' };
  if (h.tanyaVarian.length && h.tanyaVarian[0].vr.arsip) { const x = h.tanyaVarian[0]; return { tolak: 'Baris ' + x.ke + ': ' + x.merk + (x.vr.dihapus ? ' sudah DIHAPUS PERMANEN dari daftar Arsip' : ' sudah DIARSIPKAN') + ' — pilih dulu: PULIHKAN ' + x.merk + ' (sama barangnya, namanya tampil lagi) atau BEDA MUTU (jadi varian sendiri)', perluVarian: x.ke }; }
  if (h.tanyaVarian.length) { const x = h.tanyaVarian[0]; return { tolak: 'Baris ' + x.ke + ' (' + x.merk + '): harga beli ' + RP(x.hargaPerKg) + '/kg beda ' + String(x.vr.beda).replace('.', ',') + ' % dari modal ' + x.merk + ' ' + RP(Math.round(x.vr.modal)) + '/kg (batas ' + x.vr.batas + ' %) — pilih dulu: SAMA barangnya (gabung, modal dirata-rata) atau BEDA MUTU (jadi varian sendiri)', perluVarian: x.ke }; }
  const beda = h.sah.filter((b) => b.varian === 'beda');
  const salahMutu = beda.find((b) => String(b.namaMutu || '').indexOf('\u00b7') >= 0); if (salahMutu) return { tolak: 'Baris ' + salahMutu.ke + ': nama mutu tidak boleh memakai titik tengah' };
  const kembar = h.sah.find((b, i) => h.sah.findIndex((x) => x.merkSimpan === b.merkSimpan && x.beratKarung === b.beratKarung && x.merkPemasok === b.merkPemasok) !== i);   // putaran 30: dua merek pemasok satu kelas tanpa wadah = dua baris sah
  if (kembar) return { tolak: kembar.merkSimpan + (kembar.merkPemasok ? ' (' + kembar.merkPemasok + ')' : '') + ' ' + kembar.beratKarung + ' kg tertulis dua kali — gabungkan jadi satu baris' };
  const kembarK = h.kemasan.find((b, i) => h.kemasan.findIndex((x) => kunciKemasan(x.merk, x.beratKarung) === kunciKemasan(b.merk, b.beratKarung)) !== i);
  if (kembarK) return { tolak: 'Kemasan ' + kembarK.merk + ' ' + ukD(kembarK.beratKarung) + ' kg tertulis dua kali — gabungkan jadi satu baris' };
  const kelasSalah = h.sah.find((b) => b.baru && b.kelasPilih && String(draf.baris[b.ke - 1].kelas || '').trim() && !b.kelas);
  if (kelasSalah) return { tolak: 'Baris ' + kelasSalah.ke + ' (' + kelasSalah.merkKetik + '): kelas "' + String(draf.baris[kelasSalah.ke - 1].kelas).trim() + '" tidak dikenal — pilih dari pil kelas, atau "tanpa kelas"' };
  if (h.sah.length && h.karung < atur.minKarung && !yakin) return { tolak: 'Cuma ' + h.karung + ' karung — biasanya satu mobil minimal ' + atur.minKarung + ' karung. Ketuk sekali lagi kalau memang benar', perluYakin: true };
  // putaran 31.3: kedatangan BARU bertanggal sebelum cocokkan terakhir nama itu → dua ketukan (koreksi kedatangan lama tidak ditanya: tanggalnya sudah ada)
  const mundur = lama ? '' : ckKalimatMundur(draf.tanggal, h.sah.map((b) => ({ nama: b.merkSimpan, cocok: ckCocokTerakhir(b.merkSimpan) })), 'datang');
  if (mundur && !yakin) return { tolak: mundur, perluYakin: true };
  if (lama && ckKosong(draf.alasan)) return { tolak: 'Koreksi kedatangan butuh alasan (mis. salah ketik harga)' };
  // paket C (SCM-2, 2 Des 2026): upah bongkar / ongkos kirim kedatangan ini masih TITIPAN tablet yang menunggu → koreksi yang MENGUBAH bongkar / ongkir ditolak
  // (diketik di sini + titipannya disetujui = terhitung dua kali). Koreksi lain (harga, nama, timbang, potong, koreksi HPP) membawa bongkar apa adanya → lolos.
  if (lama) { const T = tpBongkarMenunggu(lama.id); const kini = Math.round(Number(lama.biayaBongkar) || 0);
    if (T.n > 0 && (Math.round(h.bongkar + h.ongkir) !== kini || Math.round(h.ongkir) !== ckOngkir(lama))) return { tolak: T.kalimat };
    // PENJAGA DRAF BASI: biaya bongkar kedatangan berubah sejak lembar koreksi dibuka (titipan tablet disetujui di perangkat ini atau perangkat lain) — draf
    // lama akan menimpa upah bongkar yang sudah keluar dari laci (titipannya tidak bisa disetujui ulang). Draf lama tanpa biayaBongkarAwal (sebelum 2 Des
    // 2026): ditolak bila kedatangan sudah bertitipan dan angkanya beda. Pemanggil lain membuat draf tepat sebelum menyimpan, jadi selalu lolos.
    const awal = draf.biayaBongkarAwal;
    const basi = awal !== undefined && awal !== null ? Math.round(Number(awal) || 0) !== kini : Array.isArray(lama.bongkarTitipan) && lama.bongkarTitipan.length > 0 && Math.round(h.bongkar + h.ongkir) !== kini;
    if (basi) return { tolak: 'Upah bongkar / ongkos kirim kedatangan ini berubah sejak lembar koreksi dibuka (titipan tablet disetujui) — tutup lembar koreksi lalu buka lagi' }; }
  // putaran 25: kedatangan bulan terkunci tidak bisa dikoreksi (K2); kedatangan baru tidak boleh bertanggal bulan terkunci
  const kunci = (lama && tolakKunci('batchMasuk', lama, 'kedatangan ini tidak bisa dikoreksi. Jumlah kg yang salah: Stok › Cocokkan HARI INI. harga modal kedatangan bulan terkunci tidak bisa dikoreksi; selisihnya terbawa ke HPP penjualan sisa stoknya (keputusan owner K2)')) || tolakKunciTanggal(draf.tanggal, 'kedatangan tidak bisa dicatat di bulan itu; catat dengan tanggal hari ini dan sebut tanggal aslinya di alasan');
  if (kunci) return { tolak: kunci, pembalik: lama ? 'cocok' : '' };
  // tinjauan 30 Sep (e): kedatangan berbaris BAL (beli jadi, sistem lama) — modal per bag pasangan beli-jadinya (dariBatch) memuat porsi bongkar menurut
  // kg seluruh kedatangan & tanggalnya; koreksi tanggal / bongkar / kg karung TIDAK ikut membetulkan pasangan itu → ditolak (harga, pemasok, cara bayar tetap
  // bisa). Data toko 23 Nov: 0 kedatangan ber-bal, dan /baru/ tidak bisa membuat baris bal — penjaga untuk catatan lama yang masih mungkin tersisa.
  const balLama = lama ? ckBarisBal(lama) : [];
  if (balLama.length) {
    const kgLama = ckB2((lama.merkList || []).filter((m) => m && m.bentuk !== 'bal').reduce((a, m) => a + (Number(m.totalKg) || 0), 0));
    const ubah = [String(draf.tanggal) !== String(lama.tanggal || '') ? 'tanggal' : '', Math.round(h.bongkar + h.ongkir) !== Math.round(Number(lama.biayaBongkar) || 0) ? (Math.round(h.ongkir) !== ckOngkir(lama) && Math.round(h.bongkar) === Math.round(Number(lama.biayaBongkar) || 0) - ckOngkir(lama) ? 'ongkos kirim' : 'bongkar') : '', Math.abs(h.kg - kgLama) > 0.004 ? 'kg karung' : ''].filter(Boolean);
    if (ubah.length) return { tolak: 'Kedatangan ini memuat ' + balLama.length + ' baris kemasan jadi (beli jadi) — ' + ubah.join(', ') + ' tidak bisa dikoreksi dari sini, karena modal per kemasan pasangan beli-jadinya ikut dihitung dari tanggal, bongkar & kg kedatangan ini dan tidak ikut dibetulkan. Harga karung, pemasok, dan cara bayar tetap bisa dikoreksi.' };
  }
  // tinjauan E1 (no. 3): koreksi yang memindah kg antar nama di buku yang sudah bergerak → ditolak + jalan lain (pindah buku / Cocokkan); tidak boleh stok hantu
  const geser = lama ? ckGeserKoreksi(lama, ckBarisGeser(h)) : null;
  if (geser && geser.tolak) return { tolak: geser.tolak, pembalik: geser.pindah.length ? 'pindahNama' : 'cocok', pindahTeks: geser.pindahTeks };
  // owner 3 Des 2026 (kejadian 30 Nov): SEBAGIAN DIBAYAR saat barang datang — kedatangan dicatat BON, pembayarannya ditulis di kiriman yang sama (bayar bon
  // bertunjuk ke kedatangan ini, dari laci / brankas / rekening). Hanya kedatangan baru; sisanya tetap bon di buku Bon pemasok.
  const sebagian = !lama && draf.caraBayar === 'sebagian';
  const cara = draf.caraBayar === 'utang' || sebagian ? 'utang' : 'tunai';
  const bb = lama ? ckBayarBon(lama) : null;   // audit 39b no. 2: bon yang sudah dibayar (pembayaran bertunjuk) — cara bayar, pemasok, tanggal & nilai minimal dikunci
  if (bb && bb.dibayar <= 0 && bb.dibayarMesin > 0 && String(draf.tanggal) !== String(lama.tanggal || '')) return { tolak: 'Bon kedatangan ini sudah terbayar ' + RP(bb.dibayarMesin) + ' menurut buku bon (aliran pembayaran pemasok ini) — tanggal datangnya (' + tanggalPendek(lama.tanggal) + ') tidak bisa diubah: urutan bon tertua & neraca per tanggal ikut bergeser.' + CK_BETUL_BAYAR };
  if (bb && bb.dibayar > 0) {
    if (cara !== 'utang') return { tolak: ckKalimatBayar(bb) + ' — tidak bisa diubah jadi tunai. ' + CK_PINDAH + ', dan kas keluarnya terhitung dua kali (belanja tunai + bayar bon).' + CK_BETUL_BAYAR };
    if (pemasok !== String(lama.pemasok || '').trim()) return { tolak: ckKalimatBayar(bb) + ' atas nama ' + String(lama.pemasok || '').trim() + ' — nama pemasoknya tidak bisa diganti. Pembayarannya tetap atas nama ' + String(lama.pemasok || '').trim() + ' dan akan pindah ke bon ' + String(lama.pemasok || '').trim() + ' lain yang masih terbuka (atau jadi kelebihan bayar, atau hilang dari buku bon kalau tidak ada bon lain sama sekali).' + CK_BETUL_BAYAR };
    if (String(draf.tanggal) !== String(lama.tanggal || '')) return { tolak: ckKalimatBayar(bb) + ' — tanggal datangnya (' + tanggalPendek(lama.tanggal) + ') tidak bisa diubah: pembayarannya menunjuk bon bertanggal itu (buku bon & neraca per tanggal ikut bergeser).' + CK_BETUL_BAYAR };
    // nilai bon yang TERTULIS = baris karung draf + baris bal lama yang ikut tertulis apa adanya (audit 39b no. 30)
    if (h.nilaiBeras + h.nilaiBal + 0.5 < bb.dibayar) return { tolak: ckKalimatBayar(bb) + ' — nilai bon sesudah koreksi ' + RP(h.nilaiBeras + h.nilaiBal) + ' lebih kecil; kelebihan ' + RP(bb.dibayar - h.nilaiBeras - h.nilaiBal) + ' akan pindah ke bon lain yang masih terbuka (atau jadi kelebihan bayar) tanpa uang baru. Periksa harga & jumlahnya (nilai bon boleh naik, tidak boleh di bawah yang sudah dibayar).' };
  }
  // kedatangan yang MEMAKAI potongan pemasok (dibayar lebih sedikit dari nilainya): cara bayar, pemasok, tanggal dikunci; nilainya tidak boleh di bawah potongan itu
  const pk = lama && lama.potonganPakai && Number(lama.potonganPakai.rp) > 0 ? Math.round(Number(lama.potonganPakai.rp)) : 0;
  if (pk) { const kal = 'Kedatangan ini dibayar dengan potongan pemasok ' + RP(pk) + ' (klaim / retur sebelumnya)';
    if (cara !== (lama.caraBayar === 'utang' ? 'utang' : 'tunai')) return { tolak: kal + ' — cara bayarnya tidak bisa diganti' };
    if (pemasok !== String(lama.pemasok || '').trim()) return { tolak: kal + ' — nama pemasoknya tidak bisa diganti' };
    if (String(draf.tanggal) !== String(lama.tanggal || '')) return { tolak: kal + ' — tanggal datangnya tidak bisa diubah' };
    if (h.nilaiBeras + h.nilaiBal < pk) return { tolak: kal + ' — nilai barangnya sesudah koreksi ' + RP(h.nilaiBeras + h.nilaiBal) + ' lebih kecil dari potongan itu' }; }
  // biayaBongkar = yang DIBACA MESIN (modal per kg & uang keluar laci hari itu) = upah bongkar + ongkos kirim; ongkosKirim menyimpan bagian ongkirnya saja
  const data = { id: lama ? lama.id : w.idUnik(), tanggal: draf.tanggal, pemasok, biayaBongkar: h.bongkar + h.ongkir, caraBayar: cara,
    merkList: h.sah.map((b, i) => Object.assign({ id: String(i + 1), merk: b.merkSimpan, satuan: 'karung', jumlahKarung: b.jumlahKarung, beratKarung: b.beratKarung, totalKg: b.totalKg, hargaPerKg: b.hargaPerKg, subtotalHarga: b.subtotalHarga },
      b.indukUkuran ? { indukUkuran: b.indukUkuran } : {}, b.merkPemasok ? { merkPemasok: b.merkPemasok } : {}, b.kgPotong > 0 ? { kgPotong: b.kgPotong } : {},
      // Tahap 6: kgTerima = kg hasil timbang yang dibukukan (tanda baris "stok ikut timbang"; dibaca berat-asli-logika untuk berat karung per kedatangan)
      b.ikutTimbang && b.kgTerima !== null ? { kgTerima: b.kgTerima } : {}, b.ikutTimbang && b.kgRetur > 0 ? { kgRetur: b.kgRetur } : {}))
      // paket brief 9 Okt: kolom timbang & mutu hanya yang diisi (kosong = tidak ditulis → kedatangan tanpa isian berbentuk lama persis)
      .map((r, i) => Object.assign(r, h.sah[i].cek.kolom))
      .concat(h.kemasan.map((b, j) => ({ id: String(h.sah.length + j + 1), merk: b.merk, satuan: 'bal', bentuk: 'bal', kemasanJadi: true, ukuranBag: b.beratKarung, jumlahBal: b.jumlahKarung, isiPerBal: 1, jumlahPcs: b.jumlahKarung, totalKg: b.totalKg,
        hargaPerBal: Math.round(b.beratKarung * b.hargaPerKg), hargaPerKg: b.hargaPerKg, subtotalHarga: b.subtotalHarga })))
      .concat(ckBarisBal(lama).map((m, j) => Object.assign({}, m, { id: String(h.sah.length + h.kemasan.length + j + 1) }))) };   // putaran 30: merkPemasok = keterangan merek pemasok pada kelas tanpa wadah; audit 39b no. 30: baris bal di belakang, apa adanya
  if (h.ongkir > 0) data.ongkosKirim = h.ongkir;
  // penyanggah 3 Des: kedatangan yang disimpan IKUT TIMBANG (semua kedatangan baru) bertanda — yang belum ditimbang sama sekali pun nanti dibukukan
  // dari hasil timbang lewat Koreksi kedatangan, bukan jatuh ke bentuk lama (timbang = catatan saja, perlu "betulkan jadi kg timbang")
  if (h.ikutTimbang.ikut && h.sah.length) data.ikutTimbang = true;
  // Tahap 2: baris yang ditolak saat datang (tidak di merkList → tidak masuk stok / bon); catatan bebas owner untuk pemasok
  if (h.ditolak.length) data.ditolak = h.ditolak.map((b) => ({ merk: b.merkKetik || b.merk, jumlahKarung: b.jumlahKarung, beratKarung: b.beratKarung, kg: b.kgNota, hargaPerKg: b.hargaPerKg, nilai: Math.round(b.kgNota * b.hargaPerKg), alasan: b.alasanTolak.slice(0, 160) }));
  const bebas = String(draf.catatanBebas || '').replace(/\r\n/g, '\n').trim().slice(0, CP_MAKS.bebas); if (bebas) data.catatanBebas = bebas;
  // klaim LANGSUNG saat datang (tunai maupun bon): jejaknya di kolom `potongan` — sama bentuk dengan potong bon belakangan, bertanda saatDatang. Koreksi
  // kedatangan tidak menulis jejak baru (potongan lama terbawa; memotong belakangan lewat lembar Catatan untuk pemasok).
  if (!lama && h.potongKg > 0) { const pl = h.sah.filter((b) => b.kgPotong > 0);
    data.potongan = [{ jenis: 'klaim', saatDatang: true, tanggal: w.tanggal, jam: w.jam, kg: h.potongKg, rp: h.potongRp, alasan: String(draf.alasanPotong || '').trim().slice(0, 160) || 'kurang timbang saat datang',
      baris: pl.map((b) => ({ merk: b.merkPemasok || b.merkKetik || b.merk, kg: b.kgPotong, rp: Math.round(b.kgNota * b.hargaPerKg) - b.subtotalHarga })) }]; }
  // owner 7 Okt: nomor bon pemasok (noBon, pembetulan bon) ikut terbawa saat kedatangan dikoreksi
  if (lama) { data.jam = lama.jam || w.jam; data.alasanKoreksi = String(draf.alasan).trim(); data.riwayat = (Array.isArray(lama.riwayat) ? lama.riwayat : []).concat([{ teks: 'dikoreksi: ' + String(draf.alasan).trim(), tanggal: w.tanggal, jam: w.jam }]); Object.keys(lama).forEach((k) => { if (data[k] === undefined && ['oleh', 'perangkat', 'catatan', 'noBon', 'dariTablet', 'hargaBeda', 'hargaJauh', 'merekBaru', 'bongkarTitipan', 'catatanPemasok', 'klaim', 'potongan', 'ditolak', 'potonganPakai', 'usulPakaiPotong'].indexOf(k) >= 0) data[k] = lama[k]; }); }   // owner 22 Nov 2026: tanda kedatangan tablet & upah bongkar titipan yang sudah ditulis ikut terbawa saat dikoreksi
  else data.jam = w.jam;
  const tempo = cara === 'utang' && atur.tempoHari > 0 ? ' · jatuh tempo ' + atur.tempoHari + ' hari' : '';
  // varian: jenis beras ikut induknya (satu kunci baru di peta yang sama); harga jualnya ditawarkan layar sesudah tersimpan
  const dokumen = [{ koleksi: 'batchMasuk', data }];
  // kemasan jadi: satu dokumen beli-jadi per baris (pasangan baris bal di atas) — unitnya lahir di buku Kemasan, modal per kemasan sudah memuat porsi bongkar & ongkir
  h.kemasan.forEach((b) => dokumen.push({ koleksi: 'produksiKemasan', data: { id: w.idUnik(), tanggal: draf.tanggal, jam: w.jam, namaProduk: b.merk, ukuranKemasan: b.beratKarung, jumlahUnit: b.jumlahKarung, hppPerUnit: b.hppPerUnit, modalPerUnit: b.hppPerUnit,
    merkSumber: 'BELI JADI', kgDipakai: 0, hppSumberPerKgDipakai: 0, kantongJenis: null, kantongJumlah: 0, biayaKemasan: 0, upahRepacking: 0, beliJadi: true, dariBatch: data.id } }));
  const sp = lama ? null : ptSusunPakai(h, data, draf, cara, pemasok, w); if (sp && sp.tolak) return { tolak: sp.tolak }; if (sp) sp.dokumen.forEach((x) => dokumen.push(x));
  const BS = sebagian ? ckBayarSaatDatang(draf, data, w, !!sp, S) : null; if (BS && BS.tolak) return { tolak: BS.tolak }; if (BS) dokumen.push(BS.dokumen);
  const dj = vrDokJenis(beda.map((b) => ({ varian: b.merkSimpan, induk: b.merk })), w); if (dj) dokumen.push(dj);
  // nama arsip yang dijawab "sama barangnya" dipulihkan di kiriman yang sama (juga varian yang pernah diarsipkan lalu datang lagi)
  const arsip = arPeta(); const pulih = h.sah.filter((b) => arsip[arKunciBeras(b.merkSimpan)]).map((b) => arKunciBeras(b.merkSimpan)); const dp = arDokPulihBanyak(pulih, w); if (dp) dokumen.push(dp);
  const varianBaru = beda.filter((b, i) => beda.findIndex((x) => x.merkSimpan === b.merkSimpan) === i).map((b) => ({ merk: b.merkSimpan, induk: b.merk, hargaBeli: b.hargaPerKg, modalKg: b.hppPerKg, baru: !vrAda(b.merkSimpan) }));
  // putaran 30: kelas merek baru (berwadah / merek-kelas) ditulis DALAM kiriman yang sama — tebakan yang dibiarkan ditulis sebagai tebakan, pilihan owner sebagai owner
  const kelasBaru = h.sah.filter((b) => b.baru && !b.keSendiri && (b.kelas || b.kelasPilih)).map((b) => ({ merk: b.merkKetik, kelas: b.kelas, asal: b.kelasAsal }));
  const dk = kmDokKelas(kelasBaru, w); if (dk) dokumen.push(dk);
  const ketKelas = h.sah.filter((b) => b.baru && (b.kelas || b.keSendiri)).map((b) => b.keSendiri ? b.merkKetik + ' dibukukan sebagai ' + b.merk + ' (merek pemasok dicatat)' : b.merkKetik + ' → kelas ' + b.kelas + (b.kelasAsal === 'tebakan' ? ' (tebakan)' : ''));
  return { dokumen, hitung: h, varianBaru,
    patch: { varianTawar: varianBaru.length ? varianBaru : null, kabar: (lama ? 'Koreksi tersimpan: ' : 'Barang masuk tersimpan: ') + pemasok + (pemasok !== pemasokKetik ? ' (ditulis dengan ejaan yang sudah dipakai, bukan "' + pemasokKetik + '")' : '') + ' · ' + h.karung + ' karung · ' + (h.ikutTimbang.baris ? 'nota ' + ckKG(h.ikutTimbang.kgNota) + ' → dibukukan ' + ckKG(h.kg) + ' (hasil timbang' + (h.ikutTimbang.selisihKg ? ', ' + (h.ikutTimbang.selisihKg < 0 ? 'kurang ' : 'lebih ') + ckKG(Math.abs(h.ikutTimbang.selisihKg)) : ', pas') + '; uang tetap sesuai nota)' : ckKG(h.kg)) + ' · beras ' + RP(h.nilaiBeras) + (h.kemasan.length ? ' + kemasan jadi ' + h.kemasan.map((b) => b.jumlahKarung + ' × ' + b.merk + ' ' + ukD(b.beratKarung) + ' kg').join(', ') + ' ' + RP(h.nilaiKemasan) + ' (masuk buku Kemasan, dijual per kemasan)' : '') + (h.nilaiBal ? ' + baris bal ' + RP(h.nilaiBal) + ' (tidak diubah)' : '') + (h.bongkar ? ' + bongkar ' + RP(h.bongkar) : '') + (h.ongkir ? ' + ongkos kirim ' + RP(h.ongkir) : '')
      + (!lama && h.potongKg > 0 ? ' · sudah dipotong ' + ukD(h.potongKg) + ' kg (' + RP(h.potongRp) + ') karena kurang — yang dibukukan kg yang benar-benar datang' : '')
      + (sp ? ' · ' + sp.kabar : '') + (BS ? ' · ' + BS.kabar : '')
      + (cara === 'utang' ? ' — jadi bon pemasok' + tempo : ' — tunai, keluar dari laci hari ini') + (h.bongkar || h.ongkir ? '; bongkar & ongkos kirim selalu tunai dari laci' : '') + '. Stok & modal tiap nama ikut berubah.'
      + (varianBaru.length ? ' Varian: ' + varianBaru.map((x) => x.merk + (x.baru ? ' (nama baru, jenis beras ikut ' + x.induk + ')' : ' (gabung ke varian yang sudah ada)')).join(', ') + ' — kolam lama tidak disentuh.' : '')
      + (dp ? ' Dipulihkan dari arsip: ' + pulih.map((k) => k.slice(2)).join(', ') + '.' : '') + (ketKelas.length ? ' Kelas: ' + ketKelas.join('; ') + '.' : ''), kabarAwas: false } };
}
// ---------- KOREKSI YANG MEMINDAH KG ANTAR NAMA (tinjauan E1 no. 3) ----------
// Tahap 6: baris ikut timbang dibandingkan pada kg TAGIHAN (nota − dipotong) — kg bukunya ikut hasil timbang, dan membetulkan timbang bukan memindah kg antar nama
const ckKgGeser = (m) => (Number(m.kgTerima) > 0 ? ckB2((Number(m.jumlahKarung) || 0) * (Number(m.beratKarung) || 0) - (Number(m.kgPotong) > 0 ? Number(m.kgPotong) : 0)) : (Number(m.totalKg) || 0));
const ckKgPerNama = (rows) => { const o = {}; (rows || []).forEach((m) => { if (!m || m.bentuk === 'bal' || !m.merk) return; o[m.merk] = ckB2((o[m.merk] || 0) + ckKgGeser(m)); }); return o; };
/** Baris karung draf koreksi untuk ckGeserKoreksi: nama buku sesudah koreksi, kg, dan nama yang tertulis sebelumnya (merkAsal draf). */
const ckBarisGeser = (h) => h.sah.map((b) => ({ merk: b.merkSimpan, totalKg: b.ikutTimbang ? b.kgTagih : b.totalKg, merkAsal: b.merkAsal || '' }));
/**
 * Koreksi / hapus kedatangan yang MENGGESER kg antar NAMA buku. lama = kedatangan tersimpan; baruRows = baris karung sesudahnya ([] = dihapus).
 *  · (a) kg pindah nama (ganti nama baris, atau satu nama turun sementara nama lain naik) padahal buku nama lama SUDAH BERGERAK sejak tanggal kedatangan itu
 *    (terjual / diaduk / dipindah / diretur / dicocokkan — vrGerakBuku): karungnya mungkin sudah keluar atas nama lama, buku nama baru akan berisi karung yang
 *    sudah tidak ada dan nama lama minus. Jalan lain: kedatangan dibiarkan, SISA buku nama lama pindah buku ke nama baru (pindah, modal ikut) — ckSusunPindahKoreksi.
 *  · (b) nama lama HILANG dari semua kedatangan padahal bukunya pernah bergerak: mesin beku melewatkan catatan atas nama tanpa baris batch → catatan itu lepas
 *    dari buku dan stoknya muncul lagi (stok HANTU; contoh kotak pasir: total 1.250 → 1.300 kg). Jalan lain: Cocokkan, atau pindah buku bila namanya yang salah.
 * Nama yang bukunya belum bergerak (atau hanya bergerak SEBELUM kedatangan ini dan masih punya kedatangan lain) boleh diganti seperti biasa.
 * → { tolak: '' | kalimat, pindah: [{ dari, ke, kg }], pindahTeks }
 */
export function ckGeserKoreksi(lama, baruRows) {
  const hasil = { tolak: '', pindah: [], pindahTeks: '' }; if (!lama) return hasil;
  const kL = ckKgPerNama(lama.merkList), kB = ckKgPerNama(baruRows);
  const turun = Object.keys(kL).filter((m) => (kB[m] || 0) < kL[m] - 0.004); const naik = Object.keys(kB).filter((m) => kB[m] > (kL[m] || 0) + 0.004);
  if (!turun.length) return hasil;
  const sejak = String(lama.tanggal || ''); const tgl = tanggalPendek(sejak) || 'tanpa tanggal';
  const lainAda = (m) => ambilSemuaBatch().some((b) => String(b.id) !== String(lama.id) && (b.merkList || []).some((x) => x && x.merk === m && x.bentuk !== 'bal'));
  const masalah = [];
  turun.forEach((m) => { const hilang = !((kB[m] || 0) > 0.004) && !lainAda(m); const gS = naik.length ? vrGerakBuku(m, sejak) : []; const gA = hilang ? vrGerakBuku(m, '') : [];
    if (gS.length || gA.length) masalah.push({ m, hilang, gerak: gS.length ? gS : gA, sejak: gS.length > 0 }); });
  if (!masalah.length) return hasil;
  // pasangan nama lama → nama baru: baris yang diganti namanya (merkAsal draf); tanpa itu, geseran satu-satu dari selisih kg
  const pasang = []; const tambah = (dari, ke, kg) => { if (!(kg > 0.004) || dari === ke) return; const ada = pasang.find((x) => x.dari === dari && x.ke === ke); if (ada) ada.kg = ckB2(ada.kg + kg); else pasang.push({ dari, ke, kg: ckB2(kg) }); };
  (baruRows || []).forEach((r) => { if (r && r.merkAsal && r.merkAsal !== r.merk && turun.indexOf(r.merkAsal) >= 0 && naik.indexOf(r.merk) >= 0) tambah(r.merkAsal, r.merk, Math.min(Number(r.totalKg) || 0, kB[r.merk] - (kL[r.merk] || 0))); });
  const gantiNama = pasang.length > 0;   // ada baris yang benar-benar diganti namanya (bukan jumlah satu nama turun + baris lain bertambah)
  if (!pasang.length && turun.length === 1 && naik.length === 1) tambah(turun[0], naik[0], Math.min(kL[turun[0]] - (kB[turun[0]] || 0), kB[naik[0]] - (kL[naik[0]] || 0)));
  // yang bisa dipindah buku = sisa buku nama lama yang SEKARANG ada (bagian yang sudah keluar tidak ikut), paling banyak kg yang digeser
  const stok = hitungStokKarungPerMerk(); const sisa = {};
  masalah.filter((x) => x.sejak).forEach((x) => { sisa[x.m] = Math.max(0, ckB2((stok[x.m] || {}).sisaKg || 0)); });
  pasang.forEach((p) => { if (sisa[p.dari] === undefined) return; const kg = ckB2(Math.min(p.kg, sisa[p.dari])); sisa[p.dari] = ckB2(sisa[p.dari] - kg); if (kg > 0.004) hasil.pindah.push({ dari: p.dari, ke: p.ke, kg }); });
  hasil.pindahTeks = hasil.pindah.map((x) => 'Pindah buku ' + ckKG(x.kg) + ' ' + x.dari + ' → ' + x.ke).join(' · ');
  hasil.tolak = masalah.map((x) => x.sejak
    ? x.m + ' di kedatangan ' + tgl + ' tidak bisa dipindah ke nama lain lewat koreksi: buku ' + x.m + ' sudah ' + x.gerak.join(' / ') + ' sejak kedatangan itu — karungnya mungkin sudah keluar atas nama ' + x.m + ', jadi nama baru akan berisi karung yang sudah tidak ada.'
      + (hasil.pindah.some((y) => y.dari === x.m) ? ' Jalan lain: nama di kedatangan ini dibiarkan, SISA buku ' + x.m + ' sekarang dipindah buku ke nama barunya (modal ikut, nilai stok & laba tetap) — tombol di bawah.' : ' Sisa buku ' + x.m + ' sekarang ' + ckKG(Math.max(0, (stok[x.m] || {}).sisaKg || 0)) + ' — tidak ada yang bisa dipindah buku; kalau karungnya masih ada di gudang, hitung lewat Stok › Cocokkan.')
    : x.m + ' hanya tertulis di kedatangan ' + tgl + ' dan bukunya sudah ' + x.gerak.join(' / ') + ': tanpa baris ini catatan itu lepas dari buku dan stoknya muncul lagi (stok hantu). Barang yang tidak pernah ada: Stok › Cocokkan HARI INI (kg turun); nama yang salah: ganti nama barisnya saja (jangan dihapus) supaya sisa bukunya bisa dipindah buku.').join(' ')
    + (!gantiNama && masalah.some((x) => x.sejak) ? ' Kalau maksudnya hanya membetulkan jumlah ' + masalah.filter((x) => x.sejak).map((x) => x.m).join(', ') + ' dan menambah baris lain, simpan sebagai dua koreksi terpisah.' : '');
  return hasil;
}
/**
 * JALAN LAIN koreksi nama yang ditolak (tinjauan E1 no. 3): kedatangan TIDAK diubah; sisa buku nama lama sekarang pindah buku ke nama baru — buku nama baru
 * lahir bila perlu (batch 0 kg) + produksiKemasan jadi-karung-utuh (modal rata-rata nama lama ikut; nilai stok & laba tetap). Dua ketukan.
 */
export function ckSusunPindahKoreksi(draf, w, yakin) {
  const lama = draf && draf.id ? ambilSemuaBatch().find((b) => String(b.id) === String(draf.id)) : null; if (!lama) return { tolak: 'Kedatangan yang dikoreksi sudah tidak ada' };
  const G = ckGeserKoreksi(lama, ckBarisGeser(hitungMasuk(draf))); if (!G.pindah.length) return { tolak: 'Tidak ada sisa buku yang bisa dipindah untuk koreksi ini' };
  const alasan = String(draf.alasan || '').trim(); const tgl = tanggalPendek(lama.tanggal);
  if (!yakin) return { tolak: G.pindahTeks + ' — modal ikut, nilai stok & laba tetap; kedatangan ' + tgl + ' tidak diubah. Ketuk sekali lagi', perluYakin: true };
  const dokumen = []; const lahir = wbDokLahir(G.pindah.map((x) => ({ merk: x.ke })), w); if (lahir) dokumen.push(lahir);
  const ambilG = {};
  G.pindah.forEach((x) => dokumen.push(wbDokPindah([{ merk: x.dari, kg: x.kg }], x.ke, w, { pindahNama: { dari: x.dari, ke: x.ke, kedatangan: String(lama.id) },
    keterangan: 'Pindah buku ' + ckKG(x.kg) + ' ' + x.dari + ' → ' + x.ke + ' (nama di kedatangan ' + tgl + ' salah' + (alasan ? ': ' + alasan : '') + ')' }, ambilG)));
  return { dokumen, patch: { kabar: G.pindahTeks + ' — tersimpan. Kedatangan ' + tgl + ' tetap atas nama lamanya; modal ikut, nilai stok & laba tidak berubah.', kabarAwas: false } };
}
// ---------- BUKU PER UKURAN (owner 28 Sep: karung 50 kg & 25 kg merek yang sama = buku masing-masing) ----------
/** Merek yang TIDAK memakai buku per ukuran (audit 39b no. 35, owner 30 Sep): dijual per liter langsung dari karungnya, atau kelas mutu tanpa wadah (kelas sendiri). */
export function ckTanpaBukuUkuran() { const out = {}; wbLiteranLangsung().daftar.forEach((m) => { out[m] = true; }); Object.keys(kmKelasSendiri()).forEach((m) => { out[m] = true; }); return out; }
/**
 * Buku per ukuran milik merek yang kini TIDAK memakai buku per ukuran (ckTanpaBukuUkuran) dan masih berisi → tawarkan GABUNG BALIK ke buku induk
 * (satu pindah buku, modal ikut, laba & neraca tidak berubah — bukan cocokkan). Sesudahnya induk kembali satu buku untuk semua ukuran.
 */
export function ckCalonGabungUkuran() {
  const st = ingatStokKarung(); const u = petaUkuran(); const g = ukuranDigabung(); const tanpa = ckTanpaBukuUkuran();
  return Object.keys(u).filter((k) => tanpa[u[k].induk] && !g[k] && st[k] && (st[k].sisaKg || 0) > 0.004).sort()
    .map((k) => ({ kunci: k, induk: u[k].induk, berat: u[k].berat, kg: ckB2(st[k].sisaKg || 0), indukKg: ckB2((st[u[k].induk] || {}).sisaKg || 0) }));
}
/** GABUNG BALIK satu buku per ukuran ke induknya (dua ketukan): seluruh isinya pindah buku → induk, modal ikut; bertanda gabungUkuran supaya induk tidak lagi terpisah. */
export function ckSusunGabungUkuran(kunci, w, yakin) {
  const K = String(kunci || ''); const c = ckCalonGabungUkuran().find((x) => x.kunci === K);
  if (!c) return { tolak: K + ' tidak perlu digabung (bukan buku per ukuran merek per liter / kelas sendiri, sudah digabung, atau kosong)' };
  if (!yakin) return { tolak: 'Gabungkan buku: ' + ckKG(c.kg) + ' di buku ' + K + ' pindah ke buku ' + c.induk + ' (' + ckKG(c.indukKg) + ' → ' + ckKG(ckB2(c.indukKg + c.kg)) + '), modal ikut, laba tidak berubah. Sesudah ini karung ' + c.berat + ' kg ' + c.induk + ' dibukukan & dijual dari buku ' + c.induk + ' lagi. Ketuk sekali lagi', perluYakin: 'gabung' };
  return { dokumen: [wbDokPindah([{ merk: K, kg: c.kg }], c.induk, w, { gabungUkuran: { dari: K, induk: c.induk, berat: c.berat }, keterangan: 'Gabung balik buku per ukuran: ' + ckKG(c.kg) + ' ' + K + ' → ' + c.induk + ' (merek per liter / kelas sendiri tidak memakai buku per ukuran)' })],
    patch: { kabar: 'Buku ' + K + ' digabung balik: ' + ckKG(c.kg) + ' sekarang di buku ' + c.induk + ' (' + ckKG(ckB2(c.indukKg + c.kg)) + '). Modal ikut, laba tidak berubah.', kabarAwas: false } };
}
/** Merek yang datang DUA ukuran (karung 50 & 25 kg tercatat atas namanya) dan stok lamanya belum dipisah. Merek per liter / kelas sendiri tidak ditawarkan (39b no. 35). */
export function ckCalonPisahUkuran() {
  const st = ingatStokKarung(); const u = petaUkuran(); const bw = petaBukuWadah(); const sudah = {}; const tanpa = ckTanpaBukuUkuran();
  ambilProduksiBerlaku().forEach((p) => { if (p.pisahUkuran && p.pisahUkuran.induk) sudah[p.pisahUkuran.induk] = true; });
  return Object.keys(st).filter((m) => !u[m] && !bw[m] && !sudah[m] && !tanpa[m] && merkPunyaKarungBerat(m, 50) && merkPunyaKarungBerat(m, 25)).sort()
    .map((m) => ({ merk: m, bukuKg: ckB2(st[m].sisaKg || 0), baru: kunciUkuran(m, 25) }));
}
/**
 * PISAHKAN stok lama (keputusan owner: "hitung karung 25 kg"): n karung 25 kg utuh yang dihitung di gudang pindah dari buku merek ke buku 'Merek 25 kg'
 * (modal rata-rata buku lama ikut — laba & neraca tetap); sisanya tetap di buku merek (karung 50 kg + yang sudah dibuka). Dua ketukan. Sesudahnya karung
 * 25 kg merek itu dijual, diretur, dan dicatat masuk dari bukunya sendiri.
 */
export function ckSusunPisahUkuran(merk, nKetik, w, yakin) {
  const M = String(merk || ''); const c = ckCalonPisahUkuran().find((x) => x.merk === M);
  if (!c) return { tolak: M + ' tidak perlu dipisah (bukan merek dua ukuran, atau sudah dipisah)' };
  const t = String(nKetik === undefined || nKetik === null ? '' : nKetik).trim();
  if (t === '') return { tolak: 'Hitung dulu karung 25 kg ' + M + ' yang masih utuh di gudang, lalu tulis jumlahnya (0 kalau tidak ada)' };
  const n = Number(t.replace(',', '.')); if (!(n >= 0) || Math.round(n) !== n) return { tolak: 'Jumlah karung harus bilangan bulat 0 atau lebih' };
  const kg = n * 25; const B = kunciUkuran(M, 25);
  if (kg > c.bukuKg + 0.004) return { tolak: n + ' karung 25 kg = ' + kg + ' kg, lebih dari buku ' + M + ' (' + ckKG(c.bukuKg) + ') — cocokkan tumpukan ' + M + ' dulu' };
  if (!yakin) return { tolak: 'Pisahkan buku: ' + n + ' karung 25 kg (' + kg + ' kg) pindah dari buku ' + M + ' ke buku ' + B + ', modal rata-rata ikut. Sesudah ini karung 25 kg ' + M + ' punya bukunya sendiri. Ketuk sekali lagi', perluYakin: 'pisah' };
  const dokumen = []; const lahir = wbDokLahir([{ merk: B, indukUkuran: M, berat: 25 }], w); if (lahir) dokumen.push(lahir);
  dokumen.push(wbDokPindah([{ merk: M, kg }], B, w, { pisahUkuran: { induk: M, berat: 25, karung: n }, keterangan: 'Pisahkan buku per ukuran: ' + n + ' karung 25 kg ' + M + ' → ' + B }));
  return { dokumen, patch: { kabar: 'Buku ' + M + ' dipisah: ' + n + ' karung 25 kg (' + kg + ' kg) sekarang di buku ' + B + ' — buku ' + M + ' = karung 50 kg & yang sudah dibuka. Modal ikut, laba tidak berubah.', kabarAwas: false } };
}
/** Buku kedatangan: terbaru dulu. */
export function daftarKedatangan(n) {
  const A = aturCatat(); const semua = ambilSemuaBatch().filter((b) => !b.lahirBuku).sort((a, b) => String(b.tanggal || '').localeCompare(String(a.tanggal || '')) || (Number(b.id) || 0) - (Number(a.id) || 0));
  return semua.slice(0, n || 30).map((b) => { const baris = (b.merkList || []); const karung = baris.reduce((a, m) => a + (m.satuan === 'karung' ? (Number(m.jumlahKarung) || 0) : 0), 0); const kg = ckB2(baris.reduce((a, m) => a + (Number(m.totalKg) || 0), 0));
    const nilai = baris.reduce((a, m) => a + (Number(m.subtotalHarga) || 0), 0) + (Number(b.biayaBongkar) || 0);
    return { id: b.id, tanggal: b.tanggal || '', jam: b.jam || '', pemasok: b.pemasok || (b.stokAwal ? 'stok awal' : b.tutupBuku ? 'saldo pembuka' : '—'), karung, kg, nilai, cara: b.caraBayar === 'utang' ? 'utang' : 'tunai', fondasi: ccFondasi(b), adaBal: baris.some((m) => m.bentuk === 'bal'),
      ringkas: baris.map((m) => m.merk + (m.merkPemasok ? ' (' + m.merkPemasok + ')' : '') + ' ' + (m.bentuk === 'bal' ? (m.kemasanJadi ? (m.jumlahBal || 0) + ' kemasan ' + ukD(Number(m.ukuranBag) || 0) + ' kg' : (m.jumlahBal || 0) + ' bal') : (m.jumlahKarung || 0) + '×' + (m.beratKarung || '?'))).join(' · '), dikoreksi: !!b.alasanKoreksi, riwayat: Array.isArray(b.riwayat) ? b.riwayat : [],
      cek: tmKedatangan(b, A) }; });   // paket brief 9 Okt: ringkasan timbang & mutu kedatangan itu (cek.teks kosong = belum ditimbang & tidak dicek)
}
/** Bagian ONGKOS KIRIM dari biayaBongkar kedatangan itu (0 bila tidak dicatat; tidak pernah lebih besar dari biayaBongkar — sisanya upah bongkar). */
export const ckOngkir = (b) => Math.max(0, Math.min(Math.round(Number(b && b.ongkosKirim) || 0), Math.round(Number(b && b.biayaBongkar) || 0)));
/** Draf koreksi dari batch tersimpan (hanya baris karung; baris bal tidak diubah dari sini). */
export function drafDariKedatangan(id) {
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)); if (!b) return null;
  return { id: b.id, tanggal: b.tanggal || '', pemasok: b.pemasok || '', caraBayar: b.caraBayar === 'utang' ? 'utang' : 'tunai', bongkar: String((Number(b.biayaBongkar) || 0) - ckOngkir(b)), ongkir: ckOngkir(b) ? String(ckOngkir(b)) : '',
    baris: (b.merkList || []).filter((m) => m.bentuk !== 'bal').map((m) => Object.assign({ merk: m.merk || '', merkAsal: m.merk || '', jumlahKarung: String(m.jumlahKarung || ''), beratKarung: Number(m.beratKarung) || 50, hargaPerKg: String(m.hargaPerKg || '') }, m.merkPemasok ? { merkPemasok: String(m.merkPemasok) } : {}, Number(m.kgPotong) > 0 ? { kgPotong: String(m.kgPotong).replace('.', ',') } : {}, Number(m.kgRetur) > 0 ? { kgRetur: String(m.kgRetur).replace('.', ',') } : {}, tmDraf(m))), catatanBebas: String(b.catatanBebas || ''), alasan: '', fondasi: ccFondasi(b), adaBal: (b.merkList || []).some((m) => m.bentuk === 'bal'),
    ikutTimbang: kedatanganIkutTimbang(b), biayaBongkarAwal: Math.round(Number(b.biayaBongkar) || 0) };   // paket C (SCM-2): biayaBongkarAwal = penjaga draf basi (hanya di draf); merkAsal: hanya di draf, tidak ditulis; paket brief 9 Okt: isian timbang & mutu ikut (tmDraf); Tahap 6: kedatangan ikut timbang tetap ikut timbang saat dikoreksi
}
/** SCM-9: ada kedatangan HIDUP lain (bukan stok awal / saldo pembuka / buku baru) bertanggal SAMA yang memuat nama varian ini (atau buku 25 kg-nya)? */
export function ckVarianHariIni(nama, tanggal, kecualiId) {
  const k25 = kunciUkuran(nama, 25);
  return ambilSemuaBatch().some((x) => !!x && String(x.id) !== String(kecualiId === undefined || kecualiId === null ? '' : kecualiId) && !x.stokAwal && !x.tutupBuku && !x.lahirBuku && String(x.tanggal || '') === String(tanggal || '')
    && (x.merkList || []).some((m) => m && (m.merk === nama || m.merk === k25)));
}
/** Tahap 6: kedatangan ini membukukan stok dari hasil timbang (ada baris ber-kgTerima)? */
export function kedatanganIkutTimbang(b) { return !!b && (b.ikutTimbang === true || (b.merkList || []).some((m) => m && m.bentuk !== 'bal' && Number(m.kgTerima) > 0)); }
// ---------- Tahap 6: PEMBETULAN kedatangan yang tersimpan SEBELUM stok ikut timbang (keputusan owner 25 Nov 2026, butir 5) ----------
// Kedatangan lama yang sudah ditimbang (seluruh baris / sampel) tapi bukunya masih ikut nota → owner mengetuk sendiri "betulkan jadi kg timbang" sesudah
// melihat pratinjau angkanya. Jalan bukunya = koreksi kedatangan (susunSimpanMasuk, semua penjaga ikut) dengan draf ikut timbang: kg buku tiap baris =
// hasil timbang, nilai baris (uang ke pemasok / belanja tunai) TETAP. Nota jual yang sudah tercatat tidak disentuh (kg-nya tetap seperti dicatat).
// Ditolak: kedatangan yang sudah ikut timbang, yang punya retur ke pemasok (kg retur lama tidak terpisah dari klaim), baris tanpa hasil timbang.
/** Pratinjau pembetulan: { tolak } atau { id, tanggal, pemasok, baris: [{ merk, kgNota, kgLama, kgBaru, selisih, perkiraan, modalLama, modalBaru, buku, bukuSesudah }], kgLama, kgBaru, selisih, nilai, minus } */
export function hitungBetulTimbang(id) {
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)) || null; if (!b) return { tolak: 'Kedatangan itu sudah tidak ada' };
  if (ccFondasi(b) || b.lahirBuku) return { tolak: 'Stok awal / saldo pembuka bukan kedatangan dari pemasok' };
  if (kedatanganIkutTimbang(b)) return { tolak: 'Kedatangan ini sudah dibukukan dari hasil timbang' };
  if ((Array.isArray(b.potongan) ? b.potongan : []).some((x) => x && x.jenis === 'retur')) return { tolak: 'Kedatangan ini punya beras yang dikembalikan ke pemasok — kg returnya tercampur dengan klaim di catatan lama, jadi tidak dibetulkan otomatis. Betulkan lewat Stok › Cocokkan.' };
  const kunci = tolakKunci('batchMasuk', b, 'kedatangan ini tidak bisa dibetulkan; selisih timbangnya dibukukan lewat Stok › Cocokkan HARI INI'); if (kunci) return { tolak: kunci };
  const rows = (b.merkList || []).filter((m) => m && m.bentuk !== 'bal'); if (!rows.length) return { tolak: 'Kedatangan ini tidak punya baris karung' };
  const draf = drafDariKedatangan(id); draf.ikutTimbang = true; const h = hitungMasuk(draf);
  if (h.bermasalah.length) { const x = h.bermasalah[0]; return { tolak: 'Baris ' + x.ke + ' (' + x.merk + '): ' + x.masalah + ' — betulkan isian timbangnya lewat Koreksi kedatangan dulu' }; }
  if (h.ikutTimbang.belum.length) return { tolak: 'Baris ' + h.ikutTimbang.belum.map((x) => x.ke + ' (' + x.merk + ')').join(', ') + ' belum punya hasil timbang / timbang sampel — isi lewat Koreksi kedatangan dulu (tanpa itu kg timbangnya tidak diketahui)' };
  if (h.sah.length !== rows.length) return { tolak: 'Ada baris kedatangan yang tidak terbaca — betulkan lewat Koreksi kedatangan' };
  const stok = ingatStokKarung(); const lamaHpp = hitungHppMerkDalamBatch(b.merkList || [], Number(b.biayaBongkar) || 0); const buku = {};
  const baris = h.sah.map((x, k) => { const m = rows[k]; const kgLama = ckB2(Number(m.totalKg) || 0); const j = (b.merkList || []).indexOf(m);
    return { merk: x.merkSimpan, kgNota: x.kgNota, kgLama, kgBaru: x.totalKg, selisih: ckB2(x.totalKg - kgLama), perkiraan: !!x.cek.perkiraan, nilaiLama: Math.round(Number(m.subtotalHarga) || 0), nilaiBaru: x.subtotalHarga,
      modalLama: j >= 0 && lamaHpp[j] ? lamaHpp[j].hppPerKg : 0, modalBaru: x.hppPerKg }; });
  baris.forEach((x) => { if (!buku[x.merk]) buku[x.merk] = { buku: ckB2(((stok[x.merk] || {}).sisaKg) || 0), selisih: 0 }; buku[x.merk].selisih = ckB2(buku[x.merk].selisih + x.selisih); });
  baris.forEach((x) => { x.buku = buku[x.merk].buku; x.bukuSesudah = ckB2(buku[x.merk].buku + buku[x.merk].selisih); });
  const nilaiLama = baris.reduce((a, x) => a + x.nilaiLama, 0); const nilaiBaru = baris.reduce((a, x) => a + x.nilaiBaru, 0);
  if (nilaiLama !== nilaiBaru) return { tolak: 'Nilai kedatangan ini berubah kalau dibetulkan (' + RP(nilaiLama) + ' → ' + RP(nilaiBaru) + ') — uang ke pemasok tidak boleh berubah; betulkan lewat Koreksi kedatangan' };
  const kgLama = ckB2(baris.reduce((a, x) => a + x.kgLama, 0)); const kgBaru = ckB2(baris.reduce((a, x) => a + x.kgBaru, 0));
  if (!baris.some((x) => Math.abs(x.selisih) > 0.004)) return { tolak: 'Hasil timbang kedatangan ini sama dengan bukunya — tidak ada yang perlu dibetulkan' };
  return { id: b.id, tanggal: String(b.tanggal || ''), pemasok: String(b.pemasok || ''), cara: b.caraBayar === 'utang' ? 'utang' : 'tunai', baris, kgLama, kgBaru, selisih: ckB2(kgBaru - kgLama), nilai: nilaiLama,
    minus: Object.keys(buku).filter((m) => buku[m].buku + buku[m].selisih < -0.004).map((m) => ({ merk: m, kg: ckB2(buku[m].buku + buku[m].selisih) })) };
}
/** Kedatangan lama yang bisa dibetulkan jadi kg timbang (pratinjau tanpa tolak), terbaru dulu — kartu di lembar Barang masuk owner. */
export function calonBetulTimbang(n) {
  return ambilSemuaBatch().filter((b) => b && !ccFondasi(b) && !b.lahirBuku && !kedatanganIkutTimbang(b) && (b.merkList || []).some((m) => m && m.bentuk !== 'bal' && (Number(m.timbangKg) > 0 || Number(m.sampelKg) > 0)))
    .sort((a, b) => String(b.tanggal || '').localeCompare(String(a.tanggal || '')) || (Number(b.id) || 0) - (Number(a.id) || 0))
    .map((b) => hitungBetulTimbang(b.id)).filter((x) => !x.tolak).slice(0, n || 5);
}
/** Bukukan pembetulan (dua ketukan; owner saja — dipanggil dari lembar owner). alasan = keterangan owner (boleh kosong). */
export function susunBetulTimbang(id, alasan, w, yakin) {
  const H = hitungBetulTimbang(id); if (H.tolak) return { tolak: H.tolak };
  const teks = H.baris.filter((x) => Math.abs(x.selisih) > 0.004).map((x) => x.merk + ' ' + tmD(x.kgLama) + ' → ' + tmD(x.kgBaru) + ' kg').join(' · ');
  if (!yakin) return { tolak: 'Betulkan kedatangan ' + H.pemasok + ' ' + tanggalPendek(H.tanggal) + ' jadi kg timbang: ' + teks + ' (buku ' + (H.selisih < 0 ? 'turun ' : 'naik ') + tmD(Math.abs(H.selisih)) + ' kg). Uang ' + RP(H.nilai) + ' tetap; nota jual yang sudah tercatat tidak diubah. Ketuk sekali lagi', perluYakin: 'betulTimbang' };
  const draf = drafDariKedatangan(id); draf.ikutTimbang = true; const ket = String(alasan || '').trim().slice(0, 160);
  draf.alasan = 'stok ikut hasil timbang (keputusan owner 25 Nov 2026) — ' + tmD(H.kgLama) + ' → ' + tmD(H.kgBaru) + ' kg, uang tetap' + (ket ? ': ' + ket : '');
  const R = susunSimpanMasuk(draf, w, true); if (R.tolak) return { tolak: R.tolak };
  const data = R.dokumen[0].data; const nilai = (data.merkList || []).reduce((a, m) => a + (Number(m.subtotalHarga) || 0), 0);
  const lama = ambilSemuaBatch().find((x) => String(x.id) === String(id)); const nilaiLama = (lama.merkList || []).reduce((a, m) => a + (Number(m.subtotalHarga) || 0), 0);
  if (nilai !== nilaiLama || data.caraBayar !== (lama.caraBayar === 'utang' ? 'utang' : 'tunai') || Math.round(Number(data.biayaBongkar) || 0) !== Math.round(Number(lama.biayaBongkar) || 0)) return { tolak: 'Pembetulan ini mengubah uang kedatangan — dibatalkan (uang ke pemasok wajib tetap)' };
  data.betulTimbang = { tanggal: w.tanggal, jam: w.jam, kgLama: H.kgLama, kgBaru: H.kgBaru };
  return { dokumen: R.dokumen, hitung: H, patch: { btYakin: null, kabar: 'Kedatangan ' + H.pemasok + ' ' + tanggalPendek(H.tanggal) + ' dibetulkan jadi kg timbang: ' + teks + '. Buku ' + (H.selisih < 0 ? 'turun ' : 'naik ') + tmD(Math.abs(H.selisih)) + ' kg; uang ' + RP(H.nilai) + ' tetap, jadi modal per kg ' + (H.selisih < 0 ? 'naik' : 'turun') + ' sedikit. Nota jual yang sudah tercatat tidak diubah.'
    + (H.minus.length ? ' AWAS buku jadi minus: ' + H.minus.map((x) => x.merk + ' ' + tmD(x.kg) + ' kg').join(', ') + ' — cocokkan.' : ''), kabarAwas: H.minus.length > 0 } };
}
/** Hapus kedatangan: batch + pasangan produksi beli-jadi (dariBatch) dicabut bersama (hapusBatch index.html), jejaknya ke bukuHapus. */
export function susunHapusKedatangan(id, alasan, w) {
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)); if (!b) return { tolak: 'Kedatangan itu sudah tidak ada' };
  if (ccFondasi(b)) return { tolak: 'Batch fondasi (' + (b.tutupBuku ? 'saldo pembuka tutup buku' : 'stok awal') + ') menopang seluruh stok & modal — tidak bisa dihapus dari sini' };
  const kunci = tolakKunci('batchMasuk', b, 'kedatangan ini tidak bisa dihapus. Barang yang tidak pernah ada: Stok › Cocokkan HARI INI (kg turun). Utang/uang yang terlanjur tercatat tidak punya pembetul (K2)'); if (kunci) return { tolak: kunci, pembalik: 'cocok' };   // putaran 25
  const bb = ckBayarBon(b); if (bb.dibayar > 0) return { tolak: ckKalimatBayar(bb) + ' — kedatangan ini tidak bisa dihapus: uangnya sudah keluar untuk bon ini. ' + CK_PINDAH + '.' + CK_BETUL_BAYAR };   // audit 39b no. 2
  // paket C (stok-catat-masuk-T1, owner 2 Des 2026 "campuran"): upah bongkar / ongkos kirim dari titipan tablet yang SUDAH disetujui = uang yang sudah keluar
  // dari laci (mesin membacanya dari biayaBongkar kedatangan). Menghapus kedatangan membuang uang keluar itu dari buku → laci buku naik tanpa uangnya.
  // Kedatangan BIASA: ditolak (koreksi isinya; dobel yang uangnya tidak pernah keluar → nolkan upah & ongkos kirim dulu dengan alasan, baru hapus).
  // Kedatangan BERKEMASAN JADI (bongkarnya tidak bisa dikoreksi — penjaga 30 Sep (e)): boleh dihapus; uangnya ditulis di kiriman yang SAMA sebagai uang
  // keluar 'hk-<id kedatangan>' bertanggal datang dari laci (biaya toko), jadi laci tetap benar. Sudah ada (tulisan ulang) → tidak ditulis dua kali.
  const ckBongkarTitip = Array.isArray(b.bongkarTitipan) && b.bongkarTitipan.length > 0 && Math.round(Number(b.biayaBongkar) || 0) > 0;
  const ckBerkemasan = ckBarisBal(b).length > 0; const ckRpBongkar = Math.round(Number(b.biayaBongkar) || 0);
  // Tinjauan K29 (temuan 4): bagian TITIPAN = Σ nominal persetujuan berstatus disetujui yang id-nya di bongkarTitipan (paling banyak biayaBongkar). Owner bisa
  // menambah bongkar lewat koreksi sesudah titipan disetujui — dulu seluruh biayaBongkar disebut "dari titipan tablet". Persetujuannya tidak terbaca → seluruhnya.
  const ckIdTitip = ckBongkarTitip ? b.bongkarTitipan.map(String) : [];
  const ckRpTitip0 = cacheMentah('persetujuan').filter((m) => m && ckIdTitip.indexOf(String(m.id)) >= 0 && m.status === 'disetujui').reduce((a, m) => a + Math.round(Number(m.nominal) || 0), 0);
  const ckRpTitip = ckRpTitip0 > 0 ? Math.min(ckRpTitip0, ckRpBongkar) : ckRpBongkar;
  const ckRincian = RP(ckRpTitip) + ' dari titipan tablet yang sudah disetujui' + (ckRpTitip < ckRpBongkar ? ' (+ ' + RP(ckRpBongkar - ckRpTitip) + ' diketik di kedatangan ini, bukan titipan)' : '');
  if (ckBongkarTitip && !ckBerkemasan) return { tolak: 'Kedatangan ini memuat upah bongkar / ongkos kirim ' + ckRincian + ' — uangnya sudah keluar dari laci; menghapus kedatangan membuat uang itu hilang dari buku. Koreksi isinya saja. Kalau kedatangan ini memang dobel dan uang bongkarnya tidak pernah keluar, koreksi upah bongkar & ongkos kirim jadi 0 (dengan alasan) dulu, baru hapus' };
  // tinjauan E1 (no. 3): nama yang HANYA ada di kedatangan ini dan bukunya sudah bergerak → menghapusnya membuat catatan itu lepas dari buku (stok hantu)
  const lepas = ckGeserKoreksi(b, []); if (lepas.tolak) return { tolak: lepas.tolak, pembalik: 'cocok' };
  if (ckKosong(alasan)) return { tolak: 'Hapus kedatangan butuh alasan — supaya jejaknya bisa dibaca nanti' };
  const pasangan = ambilProduksi().filter((p) => String(p.dariBatch || '') === String(id));
  // kemasan jadi kedatangan ini yang sudah terjual / terpakai: menghapusnya membuat buku Kemasan minus
  const stK = pasangan.length ? ingatStokKemasan() : {}; const kurangK = pasangan.filter((p) => { const x = stK[kunciKemasan(p.namaProduk, p.ukuranKemasan)]; return (Number(p.jumlahUnit) || 0) > (x ? Number(x.sisaUnit) || 0 : 0) + 0.0001; });
  if (kurangK.length) return { tolak: 'Kemasan jadi dari kedatangan ini sudah keluar (terjual / dipakai): ' + kurangK.map((p) => p.namaProduk + ' ' + ukD(Number(p.ukuranKemasan) || 0) + ' kg').join(', ') + ' — menghapusnya membuat buku Kemasan minus. Yang salah hitung: Stok › Cocokkan › Kemasan jadi', pembalik: 'cocok' };
  if (b.potonganPakai && Number(b.potonganPakai.rp) > 0) return { tolak: 'Kedatangan ini dibayar dengan potongan pemasok ' + RP(Math.round(Number(b.potonganPakai.rp))) + ' — tidak bisa dihapus (potongannya sudah terpakai di sini). Koreksi saja isinya' };
  if ((Array.isArray(b.potongan) ? b.potongan : []).some((x) => x && x.tempat === 'berikut')) return { tolak: 'Kedatangan ini punya potongan yang dipindah ke pembelian berikutnya — tidak bisa dihapus, supaya potongannya tidak hilang dari buku' };
  const k = daftarKedatangan(1e9).find((x) => String(x.id) === String(id));
  const hkId = 'hk-' + String(b.id); const uangHk = ckBongkarTitip && ckBerkemasan && !dokDiCache('pengeluaranHarian', hkId)
    ? [{ koleksi: 'pengeluaranHarian', data: { id: hkId, kategori: 'toko', untuk: 'toko', dari: 'laci', tanggal: b.tanggal || w.tanggal, jam: b.jam || '', nominal: ckRpBongkar, keterangan: 'Upah bongkar / ongkos kirim kedatangan yang dihapus — ' + (b.pemasok || '') + ' ' + tanggalPendek(b.tanggal || '') } }] : [];
  const menunggu = tpBongkarMenunggu(b.id);
  const ckKataHk = 'Upah bongkar / ongkos kirim ' + RP(ckRpBongkar) + (ckRpTitip < ckRpBongkar ? ' (' + RP(ckRpTitip) + ' titipan tablet + ' + RP(ckRpBongkar - ckRpTitip) + ' diketik di kedatangan ini)' : '') + ' yang sudah keluar dari laci';
  const ckKataTunggu = menunggu.n + ' titipan upah bongkar / ongkos kirim yang menunggu menunjuk kedatangan ini';
  return { hapus: [{ koleksi: 'batchMasuk', id: b.id }].concat(pasangan.map((p) => ({ koleksi: 'produksiKemasan', id: p.id }))),
    dokumen: [{ koleksi: 'bukuHapus', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, koleksi: 'batchMasuk', idDok: String(b.id), tanggalDok: b.tanggal || '', pemasok: b.pemasok || '', ringkas: k ? k.ringkas + ' · ' + RP(k.nilai) : '', alasan: String(alasan).trim(), pasangan: pasangan.length } }].concat(uangHk),
    // Tinjauan K29 (temuan 6): kalimat ketukan PERTAMA (lembar Stok mHapus) memuat akibat yang sama dengan kabar sesudah tersimpan — uang keluar hk- (biaya toko,
    // laba hari itu turun) & titipan yang masih menunggu. Dulu ketukan pertama selalu berkalimat tetap; owner baru tahu sesudah kiriman tertulis.
    yakin: 'Ketuk sekali lagi untuk menghapus kedatangan ini — stok & modal dihitung ulang tanpa kedatangan ini'
      + (uangHk.length ? '. ' + ckKataHk + ' akan dicatat jadi uang keluar ' + tanggalPendek(b.tanggal || '') + ' (biaya toko — laba hari itu turun ' + RP(ckRpBongkar) + ')' : '')
      + (menunggu.n ? '. AWAS: ' + ckKataTunggu + ' (' + RP(menunggu.rp) + ') — saat memutusnya: betulkan jadi Belanja toko, atau tolak' : ''),
    patch: { kabar: 'Kedatangan ' + (b.pemasok || '') + ' ' + (b.tanggal || '') + ' dihapus (' + String(alasan).trim() + ')' + (pasangan.length ? ' bersama ' + pasangan.length + ' catatan beli-jadi pasangannya' : '') + ' — stok & modal dihitung ulang tanpa kedatangan ini; jejaknya tetap di buku hapus'
      + (uangHk.length ? '. ' + ckKataHk + ' dicatat jadi uang keluar ' + tanggalPendek(b.tanggal || '') + ' (biaya toko)' : '')
      + (menunggu.n ? '. ' + ckKataTunggu + ' — saat memutusnya: betulkan jadi Belanja toko, atau tolak' : ''), kabarAwas: !!menunggu.n } };
}
export function bukuHapus(n) { return cacheMentah('bukuHapus').slice().sort((a, b) => (Number(b.id) || 0) - (Number(a.id) || 0)).slice(0, n || 10); }

// ====================== COCOKKAN / HITUNG GUDANG (ST3) ======================
export const TAB_COCOK = [['tumpukan', 'Tumpukan gudang'], ['wadah', 'Wadah literan'], ['kemasan', 'Kemasan jadi'], ['kantong', 'Kantong']];
/** Draf hitungan lama (tab 'beras', satu angka per nama untuk tumpukan + karung terbuka + wadah sekaligus) dibuka di tab tumpukan; angka lamanya tidak dipakai. */
export const tabCocokSah = (tab) => (TAB_COCOK.some((x) => x[0] === tab) ? tab : 'tumpukan');
const ccLabelBahan = (j) => (/^karungbekas_/.test(String(j || '')) ? kbLabel(j) : LABEL_BAHAN_KEMASAN[j] || LABEL_BAHAN_LITERAN[j] || j);   // owner 15 Des: karung bekas per merek & ukuran
/** Tanggal+jam hitungan fisik terakhir per kunci (rework karantina bukan hitungan). */
function cocokAkhirPeta() {
  const peta = {}; const catat = (k, d) => { const cap = (d.tanggal || '') + ' ' + (d.jam || ''); if (!peta[k] || cap > peta[k].cap) peta[k] = { cap, tanggal: d.tanggal || '', jam: d.jam || '' }; };
  // putaran 27: hitungan tumpukan (dan hitungan lama satu angka per nama) per nama; hitungan wadah = titik samakan wadah itu (dokumen 'isi')
  ambilPenyesuaianStok().forEach((d) => { if (hitunganFisik(d) && d.merk && d.bagian !== 'wadah') catat('tumpukan|' + d.merk, d); });
  // putaran 28: titik pindahan awal stok wadah BUKAN hitungan (isinya angka tercatat, bukan kotak yang dihitung) — tidak menyetel "terakhir dicocokkan"
  ambilWadahLiteran().forEach((d) => { if (d.tipe === 'isi' && d.wadah && !d.pindahAwal) catat('wadah|' + d.wadah, d);
    if (d.tipe === 'karungIsi' && d.dariCocok && d.merk) catat('karungKhusus|' + d.merk + '|#|' + (d.wadah || ''), d); });   // audit 39b no. 5: karung berbuku sendiri
  ambilPenyesuaianKemasan().forEach((d) => { if (d.namaProduk) catat('kemasan|' + kunciKemasan(d.namaProduk, d.ukuranKemasan), d); });
  // owner 7 Okt: karung bekas yang LAHIR dari karung habis (opname ±1 bertanda lahirKarungBekas) & penyetel nilainya (nilaiKarungBekas) bukan hitungan fisik — tidak menyetel "terakhir dicocokkan"
  ambilBahanKemasan().concat(ambilBahanLiteran()).forEach((d) => { if (d.tipe === 'opname' && d.jenis && !d.lahirKarungBekas && !d.nilaiKarungBekas) catat('kantong|' + d.jenis, d); });
  return peta;
}
/**
 * Buku KHUSUS karung (karung belakang / karung sisihan / kemasan adukan — petaBukuWadah, selain buku wadah) di SATU tempat = buku − catatan kolam kunci yang
 * sama di tempat lain (satu buku adukan bisa terbuka di dua tempat). Bukan buku khusus / bukunya belum lahir → null (pakai catatan kolam seperti dulu).
 */
function ckBukuKarungDi(kunci, lokasi, bw, stok, kolam, bagianW) {
  const b = bw[kunci]; const st = stok[kunci]; if (!b || b.jenis === 'wadah' || !st) return null;
  const lain = kolam.reduce((a, k) => a + (k.merk === kunci && k.lokasi !== lokasi ? (k.sisaMentahKg || 0) : 0), 0);
  return ckB2((st.sisaKg || 0) - lain - ((bagianW || {})[kunci] || 0));   // tinjauan G5: bagian buku adukan yang sudah dituang ke wadah BELUM aktif bukan isi karungnya
}
/** Baris cocokkan untuk karung berbuku sendiri di luar slot wadah (tempatnya = catatan kolamnya; belum pernah dicatat → tempat asal bukunya). */
function ckKarungKhusus(atur, bw, stok, kolam, slot, bagianW) {
  const out = []; const letak = {}; const tertinggal = {}; wbKarungTertinggal().tertutup.forEach((x) => { tertinggal[x.kunci] = 1; });
  kolam.forEach((k) => { const b = bw[k.merk]; if (!b || b.jenis === 'wadah') return; (letak[k.merk] = letak[k.merk] || {})[k.lokasi] = k; });
  Object.keys(bw).sort().forEach((kunci) => { const b = bw[kunci]; if (b.jenis === 'wadah' || !stok[kunci]) return;
    // tinjauan H3: tempat yang kolamnya sudah DITUTUP (dikembalikan / dihapus habis) bukan tempat karung itu lagi — tidak dapat baris (menyimpannya menghidupkan
    // lagi karung itu di slot). Sisa bukunya (bila ada) dihitung di baris LEPAS; tanpa tempat hidup sama sekali → baris lepas juga.
    const L = letak[kunci] || {}; const tempat = Object.keys(L).filter((lok) => !kolamDitutup(kunci, lok)).sort();
    // tinjauan K2: buku karung yang sudah dikembalikan tapi masih memuat sisa pengembalian lama — beresnya lewat "Pindah balik" (Stok › Wadah literan), bukan
    // dihitung 0 di sini (itu membukukan berasnya yang ada di tumpukan sebagai susut)
    if (!tempat.length && tertinggal[kunci]) return;
    if (!tempat.length) tempat.push(b.jenis === 'belakang' && !Object.keys(L).length ? b.wadah : '');
    tempat.forEach((lok) => { if (slot[kunci + '|#|' + lok]) return; const kr = L[lok] || null; const sistem = ckBukuKarungDi(kunci, lok, bw, stok, kolam, bagianW);
      const karungCatatan = kr ? ckB2(kr.sisaMentahKg) : null; if (Math.abs(sistem) <= 0.004 && !(karungCatatan > 0.004)) return;
      const nama = b.jenis === 'belakang' ? 'karung ' + b.merk + ' di belakang ' + b.wadah : b.jenis === 'karung' ? 'karung sisihan wadah ' + b.wadah : kunci + (lok ? ' di belakang ' + lok : ' (lepas)');
      const k = 'karungKhusus|' + kunci + '|#|' + lok;
      out.push({ kunci: k, kunciKarung: k, tab: 'wadah', jenis: 'karung', nama, no: '', satuan: 'kg', isiSistem: null, karungNama: kunci, lokasi: lok, karungDicatat: !!kr, karungSistem: sistem, karungBuku: true, karungCatatan,
        karungPenuh: Math.max(beratKarungBuka(b.merk || kunci), sistem), komposisi: [], sejak: kr ? kr.sejakTanggal || '' : '', stokSendiri: false, kunciStok: '', sistem, modal: hppKeluarPerKg(stok[kunci]) || 0,
        takarKg: atur.takarKg, rasio: 0, puncakKg: atur.puncakKg, susutWajarKg: atur.susutWajarKg }); }); });
  return out;
}
/** Semua barang yang bisa dicocokkan, per tab: {kunci, nama, satuan, sistem, modal, …}. */
export function barangCocok(tab) {
  const out = [];
  if (tab === 'tumpukan') { const st = ingatStokKarung(); const siap = { stok: st, pindah: pindahNama(), kolam: semuaKarungTerbuka(), bagian: wbBagianMerk() };
    // TUMPUKAN GUDANG: yang dihitung cuma karung utuh (50 / 25 kg) per nama. Tercatat = buku − karung terbuka − bagian nama ini di wadah (rantai stok).
    // 3b: nama yang dihapus permanen & bukunya nol tidak ikut (arSaringBukuKarung — buku yang berisi lagi tetap bisa dicocokkan)
    Object.keys(arSaringBukuKarung(stokMerekSaja(st))).sort().forEach((m) => { const t = tumpukanGudang(m, siap);   // putaran 28: buku stok wadah bukan tumpukan gudang
      const rincian = 'buku ' + ckKG(st[m].sisaKg || 0) + (Math.abs(t.diBelakangKg) > 0.004 ? ' − karung terbuka ' + ckKG(t.diBelakangKg) : '') + (Math.abs(t.diWadahKg) > 0.004 ? ' − di wadah ' + ckKG(t.diWadahKg) : '')
        + (t.pindahKeluarKg ? ' − pindah nama ' + ckKG(t.pindahKeluarKg) : '') + (t.pindahMasukKg ? ' + pindah nama ' + ckKG(t.pindahMasukKg) : '') + ' = tumpukan ' + ckKG(t.kg) + ' (±' + t.karung + ' karung ' + t.beratKarung + ' kg)'
        + (t.lengkap ? '' : ' · perkiraan: ada wadah / karung terbuka yang belum ditandai');
      out.push({ kunci: 'tumpukan|' + m, tab, nama: m, satuan: 'kg', sistem: ckB2(t.kg), buku: ckB2(st[m].sisaKg || 0), modal: hppKeluarPerKg(st[m]), rincian, lengkap: t.lengkap,
        beratKarung: t.beratKarung, karungSistem: t.karung }); }); }
  else if (tab === 'wadah') { const atur = aturWadah(); const bw = petaBukuWadah(); const stok = ingatStokKarung(); const kolam = semuaKarungTerbuka(); const bagianW = wbBagianMerk(); const slot = {};
    // WADAH LITERAN: per petak W1–W8 — isi kotak + karung terbuka di belakangnya. Tercatat isi = Σ komposisi (merek asal); belum pernah disamakan = null (tidak ditebak).
    // audit 39b no. 5 (G1): karung yang punya BUKU SENDIRI (karung belakang, kemasan adukan) — tercatat = BUKUNYA di tempat itu, bukan catatan kolam
    // (dulu dibanding catatan: buku yang sudah selisih tetap selisih sesudah dicocokkan). Catatannya tetap disebut bila berbeda.
    atur.daftar.forEach((W, i) => { const K = wbKomposisi(W); const kn = karungUntukWadah(W); const kb = karungBelakang(kn.merk, W);
      const bkr = kn.dariCatatan ? ckBukuKarungDi(kn.merk, W, bw, stok, kolam, bagianW) : null; if (kn.dariCatatan) slot[kn.merk + '|#|' + W] = 1;
      const isiSistem = K.diketahui ? ckB2(K.totalKg) : null; const karungCatatan = kb.diketahui ? ckB2(kb.sisaMentahKg) : null; const karungSistem = bkr !== null ? bkr : karungCatatan;
      out.push({ kunci: 'wadah|' + W, kunciKarung: 'wadahKarung|' + W, tab, nama: W, no: 'W' + (i + 1), satuan: 'kg', isiSistem, karungNama: kn.merk, karungDicatat: kn.dariCatatan, karungSistem, karungBuku: bkr !== null, karungCatatan,
        karungLabel: bw[kn.merk] && bw[kn.merk].jenis === 'belakang' && bw[kn.merk].merk ? bw[kn.merk].merk : kn.merk,
        karungPenuh: Math.max(kb.penuhKg || beratKarungBuka(kn.merk), bkr || 0), komposisi: K.positif, sejak: K.sejak, stokSendiri: !!K.stokSendiri, kunciStok: K.kunci || '', sistem: ckB2((isiSistem || 0) + (karungSistem || 0)), modal: wbModalPerKg(W),
        takarKg: atur.takarKg, rasio: wbRasio(W), puncakKg: atur.puncakKg, susutWajarKg: atur.susutWajarKg }); });
    // audit 39b no. 5 (G3 G4): karung berbuku sendiri yang BUKAN karung slot wadah — karung belakang kedua dst., karung sisihan wadah, kemasan adukan lepas
    ckKarungKhusus(atur, bw, stok, kolam, slot, bagianW).forEach((x) => out.push(x)); }
  // 3b: kemasan yang dihapus permanen & bersisa nol tidak ikut (arSaringBukuKemasan)
  else if (tab === 'kemasan') { const st = arSaringBukuKemasan(ingatStokKemasan()); Object.keys(st).sort().forEach((k) => { const s = st[k]; out.push({ kunci: 'kemasan|' + k, tab, nama: s.namaProduk + ' ' + String(s.ukuranKemasan).replace('.', ',') + ' kg', satuan: 'unit', sistem: s.sisaUnit || 0, modal: s.hppRataRataPerUnit || 0, namaProduk: s.namaProduk, ukuranKemasan: s.ukuranKemasan }); }); }
  else { const k = hitungStokBahanKemasan(); const l = hitungStokBahanLiteran();
    Object.keys(k).sort().forEach((j) => out.push({ kunci: 'kantong|' + j, tab, nama: ccLabelBahan(j), satuan: 'lembar', sistem: k[j].sisaPcs || 0, modal: k[j].hppPerPcs || 0, jenis: j, koleksi: 'stokBahanKemasan' }));
    Object.keys(l).sort().forEach((j) => out.push({ kunci: 'kantong|' + j, tab, nama: ccLabelBahan(j), satuan: 'lembar', sistem: l[j].sisaPcs || 0, modal: l[j].hargaPerPcs || l[j].hppPerPcs || 0, jenis: j, koleksi: 'stokBahanLiteran' })); }
  return out.filter((b) => Math.abs(b.sistem) > 0.004 || b.tab !== 'kantong');
}
/**
 * Susun tab cocokkan: tiap baris dengan hitungan yang sudah dimasukkan (hitung[kunci] = angka) — selisih kg/unit DAN rupiah; tanda besar (> batas % dari sistem,
 * wajib alasan), aneh (lebih dari dua kali tercatat + 10), hitungan fisik terakhir; ringkasan susut/lebih; alasan penolakan simpan.
 */
export function susunCocok(tab, hitung, alasan, yakin) {
  if (tab === 'wadah') return ccSusunWadah(hitung, alasan, yakin);
  const atur = aturCatat(); const peta = cocokAkhirPeta(); const H = hitung || {}; const A = alasan || {}; const Y = yakin || {};
  const baris = barangCocok(tab).map((b) => { const ada = H[b.kunci] !== undefined && H[b.kunci] !== null && H[b.kunci] !== ''; const dihitung = ada ? ckB2(ckAngka(H[b.kunci])) : null;
    const selisih = ada ? ckB2(dihitung - b.sistem) : 0; const rp = ada ? (b.tab === 'tumpukan' ? ckRpKarung(b.nama, selisih, b.modal) : Math.round(selisih * b.modal)) : 0; const akhir = peta[b.kunci] || null;
    const besar = ada && selisih !== 0 && (b.sistem > 0 ? Math.abs(selisih) / b.sistem * 100 > atur.batasSelisih : Math.abs(selisih) > 0);
    const aneh = ada && dihitung > Math.max(0, b.sistem) * 2 + 10;
    return Object.assign({}, b, { ada, dihitung, selisih, rp, besar, aneh, alasan: String(A[b.kunci] || ''), perluAlasan: besar && !String(A[b.kunci] || '').trim(), cocokAkhir: akhir ? akhir.tanggal + (akhir.jam ? ' ' + akhir.jam : '') : '' }); });
  const dihit = baris.filter((b) => b.ada); const belum = baris.filter((b) => !b.ada); const susutRp = dihit.reduce((a, b) => a + (b.rp < 0 ? b.rp : 0), 0); const lebihRp = dihit.reduce((a, b) => a + (b.rp > 0 ? b.rp : 0), 0);
  const kurangAlasan = dihit.filter((b) => b.perluAlasan); const anehDaftar = dihit.filter((b) => b.aneh); const berubah = dihit.filter((b) => b.selisih !== 0);
  const p = ccPenjaga(atur, dihit, kurangAlasan, anehDaftar, lebihRp, belum, Y, kurangAlasan.map((b) => b.nama).join(', ') + ': selisihnya lebih dari ' + atur.batasSelisih + ' % — isi alasannya dulu', '(lebih dari dua kali tercatat)');
  return { tab, baris, dihitung: dihit.length, semua: baris.length, belum: belum.length, berubah: berubah.length, susutRp, lebihRp, totalRp: susutRp + lebihRp, tolak: p.tolak, perluYakin: p.perluYakin, batasSelisih: atur.batasSelisih };
}
/** Urutan penjaga simpan cocokkan (sama untuk semua tab): kosong → alasan → angka aneh → stok bertambah > ambang → sebagian. */
function ccPenjaga(atur, dihit, kurangAlasan, anehDaftar, lebihRp, belum, Y, teksAlasan, teksAneh) {
  let tolak = ''; let perluYakin = '';
  if (!dihit.length) tolak = 'Belum ada yang dihitung — ketuk barangnya lalu isi hasil hitungannya';
  else if (kurangAlasan.length) tolak = teksAlasan;
  else if (anehDaftar.length && !Y.aneh) { tolak = 'Angka aneh di ' + anehDaftar.map((b) => b.nama).join(', ') + ' ' + teksAneh + ' — ketuk sekali lagi kalau memang benar'; perluYakin = 'aneh'; }
  else if (lebihRp > atur.ambangSusutPositif && !Y.susutPositif) { tolak = 'Stok bertambah ' + RP(lebihRp) + ' tanpa pembelian — beras tidak tumbuh sendiri; biasanya timbangan atau catatan masuk yang perlu diperiksa. Ketuk sekali lagi kalau memang benar'; perluYakin = 'susutPositif'; }
  else if (belum.length && !Y.sebagian) { tolak = belum.length + ' barang belum dihitung — simpan yang sudah saja? Ketuk sekali lagi'; perluYakin = 'sebagian'; }
  return { tolak, perluYakin };
}
const ccAda = (v) => v !== undefined && v !== null && String(v).trim() !== '';
const ccHariAntara = (dari, ke) => (dari && ke ? Math.round((new Date(ke + 'T00:00:00') - new Date(dari + 'T00:00:00')) / 86400000) : 0);
/**
 * TAB WADAH: tiap petak = isi kotak (kg; layar mengubah takar/liter ke kg) + karung terbuka di belakangnya (kg sisa). Selisih isi dibagi ke merek asal
 * menurut komposisi tercatat (wbKomposisiBaru), selisih karung = merek karung itu. SUSUT WAJAR = batas owner (Aturan wadah) × hari sejak wadah ini
 * terakhir disamakan (paling sedikit 1 hari): selisih kurang di dalamnya tidak minta alasan; di atasnya (kurang ATAU lebih) wajib alasan.
 * Isi ulang yang lupa dicatat (wadah lebih + karung kurang, atau wadah tercatat minus) DITAWARKAN dicatat sebagai takar dulu.
 * Yang belum pernah ditandai (tercatat null) = hitungan pertama: tanpa selisih, cuma jadi titik awal.
 */
function ccSusunWadah(hitung, alasan, yakin) {
  const atur = aturCatat(); const peta = cocokAkhirPeta(); const H = hitung || {}; const A = alasan || {}; const Y = yakin || {}; const stok = ingatStokKarung(); const hari = hariIniIso(new Date(Date.now()));
  const modal = (m) => (stok[m] || {}).hppTerakhirPerKg || 0;
  // modal FIFO (owner 9 Okt): selisih tiap buku berlapis — merek karung, dan buku 'Wadah …' sejak SBW-3 (owner 8 Des 2026) — = irisan isi terlama
  // (mesin/modal-fifo.js nilaiSelisihKg); saklar mati = kg × modal rata-rata (rumus lama)
  const nilaiAlokasi = (m, kg) => { const st = stok[m]; return st && st.metode === 'fifo' ? nilaiSelisihKg(st, kg) : kg * modal(m); };
  // tinjauan H2: satu buku karung yang terbuka di beberapa tempat — tercatat tiap tempat = catatannya + selisih buku−catatan (e). Bila dua tempat dihitung
  // dalam satu simpan, e dipotong SEKALI (tempat pertama); tempat berikutnya dibanding catatannya sendiri.
  const kenaE = {};
  const baris = barangCocok('wadah').map((b) => {
    const adaIsi = b.jenis !== 'karung' && ccAda(H[b.kunci]); const adaKr = ccAda(H[b.kunciKarung]); const ada = adaIsi || adaKr;
    const isiH = adaIsi ? ckB2(ckAngka(H[b.kunci])) : null; const krH = adaKr ? ckB2(ckAngka(H[b.kunciKarung])) : null;
    const alokasi = {}; const tambah = (m, kg) => { if (!m || !kg) return; alokasi[m] = ckB2((alokasi[m] || 0) + kg); };
    let komposisiBaru = null;
    if (adaIsi) { const kb = wbKomposisiBaru(b.nama, isiH); komposisiBaru = kb.komposisi; if (b.isiSistem !== null) Object.keys(kb.alokasi).forEach((m) => tambah(m, kb.alokasi[m])); }
    const keduaE = adaKr && b.karungBuku && b.karungCatatan !== null && kenaE[b.karungNama]; if (adaKr && b.karungBuku) kenaE[b.karungNama] = true;
    const dIsi = adaIsi && b.isiSistem !== null ? ckB2(isiH - b.isiSistem) : 0; const dKr = adaKr && b.karungSistem !== null ? ckB2(krH - (keduaE ? b.karungCatatan : b.karungSistem)) : 0;
    if (dKr) tambah(b.karungNama, dKr);
    Object.keys(alokasi).forEach((m) => { if (Math.abs(alokasi[m]) < 0.005) delete alokasi[m]; });
    const selisih = ckB2(Object.keys(alokasi).reduce((a, m) => a + alokasi[m], 0)); const rp = Math.round(Object.keys(alokasi).reduce((a, m) => a + nilaiAlokasi(m, alokasi[m]), 0));
    // tinjauan H5: jatah susut wajar per hari milik WADAH (tumpah waktu menakar), tidak diberikan lagi ke tiap karung kedua / sisihan — baris karung memakai
    // batas selisih % owner (sama dengan tumpukan)
    const lamaHari = Math.max(1, ccHariAntara(b.sejak, hari)); const wajarKg = b.jenis === 'karung' ? ckB2(Math.abs(b.karungSistem || 0) * atur.batasSelisih / 100) : ckB2(b.susutWajarKg * lamaHari);
    const besar = ada && Math.abs(selisih) > wajarKg + 0.0001; const wajar = ada && selisih < 0 && !besar;
    const aneh = ada && ((isiH !== null && isiH > b.puncakKg + 5) || (krH !== null && krH > b.karungPenuh + 1));
    let lupaKg = 0;
    if (b.isiSistem !== null && b.karungSistem !== null && adaIsi && adaKr && dIsi > b.takarKg / 2 && dKr < -b.takarKg / 2) lupaKg = Math.min(dIsi, -dKr);
    else if (b.isiSistem !== null && b.isiSistem < -0.0001) lupaKg = -b.isiSistem;
    const lupaTakar = lupaKg > 0 ? Math.max(1, Math.round(lupaKg / b.takarKg)) : 0;
    const pertama = (adaIsi && b.isiSistem === null) || (adaKr && b.karungSistem === null);
    const akhir = peta[b.kunci] || null;
    return Object.assign({}, b, { ada, isiH, krH, dihitung: ckB2((isiH !== null ? isiH : (b.isiSistem || 0)) + (krH !== null ? krH : (b.karungSistem || 0))), dIsi, dKr, alokasi, komposisiBaru, selisih, rp,
      besar, wajar, wajarKg, lamaHari, aneh, lupaKg: ckB2(lupaKg), lupaTakar, pertama, alasan: String(A[b.kunci] || ''), perluAlasan: besar && !String(A[b.kunci] || '').trim(), cocokAkhir: akhir ? akhir.tanggal + (akhir.jam ? ' ' + akhir.jam : '') : '' }); });
  const dihit = baris.filter((b) => b.ada); const belum = baris.filter((b) => !b.ada); const susutRp = dihit.reduce((a, b) => a + (b.rp < 0 ? b.rp : 0), 0); const lebihRp = dihit.reduce((a, b) => a + (b.rp > 0 ? b.rp : 0), 0);
  const kurangAlasan = dihit.filter((b) => b.perluAlasan); const anehDaftar = dihit.filter((b) => b.aneh);
  // 39b no. 5 tinjauan S7: isi kotak / sisa karung yang ditimbang tidak mungkin minus (mis. "cocok persis" atas buku minus)
  const minusH = dihit.filter((b) => (b.isiH !== null && b.isiH < 0) || (b.krH !== null && b.krH < 0));
  // tinjauan L1: karung yang bukunya masih memuat sisa pengembalian lama — di sini sisa itu akan jadi susut; pindah balik lewat kartu "Buku karung yang tertinggal" dulu
  const TT = {}; wbKarungTertinggal().berdiri.forEach((x) => { TT[x.kunci] = x; }); const lamaH = dihit.filter((b) => b.krH !== null && TT[b.karungNama]);
  const p = minusH.length ? { tolak: minusH.map((b) => b.nama).join(', ') + ': hitungan tidak boleh minus — timbangan paling kecil 0 kg', perluYakin: '' }
    : lamaH.length ? { tolak: lamaH.map((b) => 'karung ' + TT[b.karungNama].merk + ' bukunya masih memuat sisa pengembalian lama ' + ckKG(TT[b.karungNama].lamaKg)).join('; ') + ' — pindah balik dulu (Stok › Wadah literan › Buku karung yang tertinggal), baru timbang di sini; kalau tidak, sisa itu jadi susut padahal berasnya di tumpukan', perluYakin: '' } : ccPenjaga(atur, dihit, kurangAlasan, anehDaftar, lebihRp, belum, Y, kurangAlasan.map((b) => 'wadah ' + b.nama + ' selisih ' + ckKG(b.selisih) + ', di atas susut wajar ' + ckKG(b.wajarKg)).join('; ') + ' — isi alasannya dulu', '(melebihi isi kotak / isi karung)');
  return { tab: 'wadah', baris, dihitung: dihit.length, semua: baris.length, belum: belum.length, berubah: dihit.length, susutRp, lebihRp, totalRp: susutRp + lebihRp,
    tolak: p.tolak, perluYakin: p.perluYakin, batasSelisih: atur.batasSelisih };
}
/** Hitungan fisik dua kali dalam jendela menit yang sama untuk barang yang sama (kejadian Perahu Layar 26 Agu: dua opname bertumpuk). */
function gandaBaruSaja(kunci, w, jendela) {
  const peta = cocokAkhirPeta(); const a = peta[kunci]; if (!a || a.tanggal !== w.tanggal) return false;
  const m1 = ckMenit(a.jam); const m2 = ckMenit(w.jam); return m1 !== null && m2 !== null && Math.abs(m2 - m1) <= jendela;
}
/** Susun dokumen cocokkan untuk semua baris yang dihitung dan selisihnya bukan nol. yakin = {aneh, susutPositif, sebagian, ganda}. */
// paket P5 (owner 27 Nov 2026, A70 · A43): siapa yang MENGHITUNG & siapa yang MENDAMPINGI (boleh kosong — keputusan owner: isian, bukan wajib) ikut tiap
// dokumen beras & kemasan hitungan itu (kolom dihitungOleh / didampingi, hanya bila diisi) + HAMA per tumpukan (kolom hama: UM_HAMA, hanya bila dipilih).
// Kolom-kolom ini tidak dibaca mesin (stok, laba, kas tidak berubah) — dibaca Laporan › Mingguan (hitung karung) & Stok › Umur (hama).
export const CC_ORANG_MAKS = 40;
const ccNamaOrang = (v) => String(v === undefined || v === null ? '' : v).replace(/\s+/g, ' ').trim();
/** Bentuk bersih isian catat → { dihitungOleh, didampingi, hama: { kunci: id } } atau { tolak }. */
export function ccBacaCatat(catat) {
  const K = catat || {}; const oleh = ccNamaOrang(K.dihitungOleh), damping = ccNamaOrang(K.didampingi);
  if (oleh.length > CC_ORANG_MAKS || damping.length > CC_ORANG_MAKS) return { tolak: 'Nama yang menghitung / mendampingi paling panjang ' + CC_ORANG_MAKS + ' huruf' };
  if (oleh && damping && oleh.toLowerCase() === damping.toLowerCase()) return { tolak: 'Yang mendampingi harus orang lain dari yang menghitung (' + oleh + ') — kosongkan kalau tidak didampingi' };
  const hama = {}; let tolak = ''; Object.keys(K.hama || {}).forEach((k) => { const v = String(K.hama[k] || ''); if (!v) return; if (!umLabelHama(v)) tolak = 'Pilihan hama "' + v + '" tidak dikenal'; else hama[k] = v; });
  return tolak ? { tolak } : { dihitungOleh: oleh, didampingi: damping, hama };
}
/** Nama yang pernah menghitung / mendampingi (hitungan sebelumnya, terbaru dulu) — calon pilihan cepat di layar; nama baru tetap boleh diketik. */
export function ccCalonOrang() {
  const urut = ambilPenyesuaianStok().concat(ambilPenyesuaianKemasan()).slice().sort((a, b) => String((b.tanggal || '') + (b.jam || '')).localeCompare(String((a.tanggal || '') + (a.jam || ''))));
  const out = []; urut.forEach((d) => [d.dihitungOleh, d.didampingi].forEach((n) => { const x = ccNamaOrang(n); if (x && out.indexOf(x) < 0 && out.length < 8) out.push(x); }));
  return out;
}
const ccKolomOrang = (K) => Object.assign({}, K.dihitungOleh ? { dihitungOleh: K.dihitungOleh } : {}, K.didampingi ? { didampingi: K.didampingi } : {});
export function susunSimpanCocok(tab, hitung, alasan, w, yakin, sampel, catat) {
  const atur = aturCatat(); const c = susunCocok(tab, hitung, alasan, yakin);
  if (c.tolak) return { tolak: c.tolak, perluYakin: c.perluYakin };
  const K = ccBacaCatat(catat); if (K.tolak) return { tolak: K.tolak };
  // wadah: hitungan yang cocok persis tetap jadi titik samakan. paket Susut (owner 26 Nov 2026, A135 opname penuh): tumpukan & kemasan yang cocok persis juga
  // DICATAT (selisih 0, nilaiRp 0, cocokPersis) — jejak "sudah dihitung" untuk opname bulanan; mesin laba & stok tidak bergerak (barisSusutStok melewati Rp0).
  // Kantong & bahan yang cocok persis tetap tidak ditulis (bukan beras).
  const berubah = c.baris.filter((b) => b.ada && (b.selisih !== 0 || tab === 'wadah' || tab === 'tumpukan' || tab === 'kemasan'));
  const nPersis = berubah.filter((b) => b.selisih === 0).length;
  const ganda = berubah.filter((b) => gandaBaruSaja(b.kunci, w, atur.jendelaGandaMenit));
  if (ganda.length && !(yakin || {}).ganda) return { tolak: ganda.map((b) => b.nama).join(', ') + ' baru saja dicocokkan kurang dari ' + atur.jendelaGandaMenit + ' menit lalu — angka sistemnya sudah termasuk hitungan itu. Ketuk sekali lagi kalau ini memang hitungan baru', perluYakin: 'ganda' };
  if (tab === 'wadah') return ccSimpanWadah(c, berubah, w, K);
  const dokumen = berubah.map((b) => { const al = String(b.alasan || '').trim() || 'Cocokkan stok';
    // putaran 27: yang dihitung cuma TUMPUKAN — kgSistem/kgFisik = buku sebelum/sesudah (mesin membaca selisihKg), bagian*Kg = tumpukan tercatat/dihitung
    if (b.tab === 'tumpukan') return { koleksi: 'penyesuaianStok', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, merk: b.nama, kgSistem: b.buku, kgFisik: ckB2(b.buku + b.selisih), selisihKg: b.selisih, alasan: al, nilaiRp: b.rp, hppPerKgSaatOpname: Math.round(b.modal),
      bagian: 'tumpukan', bagianSistemKg: b.sistem, bagianFisikKg: b.dihitung }, ((x) => (x && x.karung > 0 && x.kgSampel > 0 ? { sampel: Object.assign({ karung: Number(x.karung), kg: Number(x.kgSampel), isiKarung: Number(x.isiKarung) || 0, rata: Number(x.rata) || 0 },
        // A71: bagian ALAMI dari selisih ini (sampel karung tertutup), bertanda, TIDAK dijepit — sisanya (selisih − alami) = operasional, boleh beda tanda
        isFinite(Number(x.alamiKg)) && x.alamiKg !== null && x.alamiKg !== undefined && x.alamiKg !== '' ? { alamiKg: ckB2(Number(x.alamiKg)) } : {}) } : {}))((sampel || {})[b.kunci]), b.selisih === 0 ? { cocokPersis: true } : {}, ccKolomOrang(K), K.hama[b.kunci] ? { hama: K.hama[b.kunci] } : {}) };
    if (b.tab === 'kemasan') return { koleksi: 'penyesuaianKemasan', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, namaProduk: b.namaProduk, ukuranKemasan: isFinite(Number(b.ukuranKemasan)) ? Number(b.ukuranKemasan) : b.ukuranKemasan, unitSistem: b.sistem, unitFisik: b.dihitung, selisihUnit: b.selisih, alasan: al, nilaiRp: b.rp, hppPerUnitSaatOpname: Math.round(b.modal) }, b.selisih === 0 ? { cocokPersis: true } : {}, ccKolomOrang(K)) };
    return { koleksi: b.koleksi, data: { id: w.idUnik(), tipe: 'opname', jenis: b.jenis, jumlah: b.selisih, hargaTotal: 0, tanggal: w.tanggal, jam: w.jam, pcsSistem: b.sistem, pcsFisik: b.dihitung, catatan: al, nilaiRp: b.rp, hargaPerPcsSaatOpname: Math.round(b.modal) } }; });
  const dampak = w.tanggal < MULAI_SUSUT_LABA ? 'Kas, laba, dan omzet tidak berubah.' : (c.susutRp ? 'Laba bulan ini turun ' + RP(-c.susutRp) + ' lewat baris "Susut & selisih stok". ' : '') + (c.lebihRp ? 'Stok naik ' + RP(c.lebihRp) + ' tanpa mengubah modal per kg. ' : '') + 'Kas dan omzet tidak bergerak.';
  const nUbah = berubah.length - nPersis; const nHama = Object.keys(K.hama).filter((k) => berubah.some((b) => b.kunci === k && b.tab === 'tumpukan')).length;
  return { dokumen, hitung: c, patch: { kabar: 'Cocokkan tersimpan: ' + c.dihitung + ' barang dihitung' + (K.dihitungOleh ? ' oleh ' + K.dihitungOleh : '') + (K.didampingi ? ', didampingi ' + K.didampingi : (tab === 'tumpukan' || tab === 'kemasan') && dokumen.length ? ', tanpa pendamping' : '') + (nHama ? ', hama dicatat di ' + nHama + ' tumpukan' : '') + ', ' + nUbah + ' berubah' + (nPersis ? ', ' + nPersis + ' cocok persis (dicatat sebagai sudah dihitung)' : '') + (c.belum ? ', ' + c.belum + ' belum dihitung' : '') + (!dokumen.length ? ' — semuanya cocok persis, tidak ada yang ditulis.' : nUbah ? ' — ' + dampak + ' Stok tercatat kini = hasil hitungan.' : ' — stok, laba, kas tidak bergerak.'), kabarAwas: false } };
}
/** Simpan cocokkan wadah: penyesuaianStok per merek asal (bagian 'wadah') + titik samakan isi (komposisi baru) & karung terbuka, satu kiriman. */
function ccSimpanWadah(c, berubah, w, K) {
  const stok = hitungStokKarungPerMerk(); const jalan = {}; const dokumen = []; let nMerk = 0;
  berubah.forEach((b) => { const al = String(b.alasan || '').trim() || (b.wajar ? (b.jenis === 'karung' ? 'Selisih timbang karung (dalam batas)' : 'Susut takar wajar') : 'Cocokkan wadah');
    Object.keys(b.alokasi).sort().forEach((m) => { const sel = b.alokasi[m]; const st = stok[m]; if (!st || Math.abs(sel) < 0.005) return;
      const kgS = jalan[m] !== undefined ? jalan[m] : ckB2(st.sisaKg || 0); jalan[m] = ckB2(kgS + sel); nMerk += 1;
      // modal FIFO (owner 9 Okt): merek karung = irisan karung terlama, berurutan dalam kiriman ini (keluar sebelumnya menggeser depan antrean)
      const fifo = st.metode === 'fifo'; const keluarDulu = ckB2((st.sisaKg || 0) - kgS); const rpSel = fifo ? Math.round(nilaiSelisihKg(st, sel, keluarDulu)) : Math.round(sel * (st.hppTerakhirPerKg || 0));
      dokumen.push({ koleksi: 'penyesuaianStok', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, merk: m, kgSistem: kgS, kgFisik: jalan[m], selisihKg: sel, alasan: al, nilaiRp: rpSel,
        hppPerKgSaatOpname: fifo ? Math.round(Math.abs(rpSel / sel)) : Math.round(st.hppTerakhirPerKg || 0), bagian: 'wadah', wadah: b.jenis === 'karung' ? b.lokasi : b.nama, bagianSistemKg: b.sistem, bagianFisikKg: b.dihitung }, K ? ccKolomOrang(K) : {}) }); });
    // putaran 28: wadah berstok sendiri — titik samakan tanpa komposisi (isinya = buku wadah itu, selisihnya sudah jadi penyesuaian di atas)
    if (b.isiH !== null) dokumen.push({ koleksi: 'wadahLiteran', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, wadah: b.nama, tipe: 'isi', isiKg: b.isiH }, b.stokSendiri ? Object.assign({ stokWadah: b.kunciStok }, ((k) => (Object.keys(k).length ? { komposisi: k } : {}))(wbKomposisiTurunanKg(b.nama, b.isiH))) : { komposisi: b.komposisiBaru || {} }, { dariCocok: true }) });   // 39b no. 16: komposisi turunan dibawa
    const di = b.jenis === 'karung' ? (b.lokasi ? { wadah: b.lokasi, diamSlot: true } : { lepas: true }) : { wadah: b.nama };   // karung kedua dst. tidak memindah karung terdepan
    if (b.krH !== null && b.karungNama) dokumen.push({ koleksi: 'wadahLiteran', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karungIsi', merk: b.karungNama, isiKg: b.krH }, di, { dariCocok: true }) }); });
  const nW = berubah.filter((b) => b.jenis !== 'karung').length; const nK = berubah.length - nW;
  const dampak = w.tanggal < MULAI_SUSUT_LABA ? 'Kas, laba, dan omzet tidak berubah.' : (c.susutRp ? 'Laba bulan ini turun ' + RP(-c.susutRp) + ' lewat baris "Susut & selisih stok". ' : '') + (c.lebihRp ? 'Stok naik ' + RP(c.lebihRp) + ' tanpa mengubah modal per kg. ' : '') + 'Kas dan omzet tidak bergerak.';
  // owner 7 Okt: karung di belakang wadah yang ditimbang habis = karung bekas +1; karung bekas yang ternyata masih berisi → kelahirannya dicabut (Cocokkan = owner)
  return wbSertakanKarungBekas({ dokumen, hitung: c, patch: { kabar: 'Cocokkan wadah tersimpan: ' + (nW ? nW + ' wadah' : '') + (nK ? (nW ? ' + ' : '') + nK + ' karung' : '') + ' dihitung' + (c.belum ? ', ' + c.belum + ' belum' : '') + ' — ' + (nMerk ? nMerk + ' buku disesuaikan. ' + dampak : 'tidak ada buku yang berubah (cocok, susut nol, atau hitungan pertama).') + ' Isi wadah & karung terbuka kini = hitungan.', kabarAwas: false } }, w);
}
/** Hitungan fisik sebelumnya (semua jenis), dikelompokkan per tanggal+jam, terbaru dulu. */
export function riwayatCocok(n) {
  const semua = [];
  ambilPenyesuaianStok().forEach((d) => { if (hitunganFisik(d)) semua.push({ tanggal: d.tanggal || '', jam: d.jam || '', nama: d.merk + (d.bagian === 'wadah' ? (d.wadah ? ' (wadah ' + d.wadah + ')' : ' (karung lepas)') : d.bagian === 'tumpukan' ? ' (tumpukan' + (d.sampel && d.sampel.karung ? ' · sampel ' + d.sampel.karung + ' karung rata-rata ' + ukD(Number(d.sampel.rata) || 0) + ' kg' : '') + ')' : ''), teks: (d.selisihKg > 0 ? '+' : '') + String(Math.round((d.selisihKg || 0) * 100) / 100).replace('.', ',') + ' kg', rp: d.nilaiRp || 0, alasan: d.alasan || '', oleh: d.dihitungOleh || '', damping: d.didampingi || '', hama: d.hama && d.hama !== 'tidak' ? umLabelHama(d.hama) : '' }); });
  ambilPenyesuaianKemasan().forEach((d) => semua.push({ tanggal: d.tanggal || '', jam: d.jam || '', nama: d.namaProduk + ' ' + String(d.ukuranKemasan).replace('.', ',') + ' kg', teks: (d.selisihUnit > 0 ? '+' : '') + (d.selisihUnit || 0) + ' unit', rp: d.nilaiRp || 0, alasan: d.alasan || '', oleh: d.dihitungOleh || '', damping: d.didampingi || '' }));
  ambilBahanKemasan().concat(ambilBahanLiteran()).forEach((d) => { if (d.tipe === 'opname' && !d.lahirKarungBekas && !d.nilaiKarungBekas) semua.push({ tanggal: d.tanggal || '', jam: d.jam || '', nama: ccLabelBahan(d.jenis), teks: (d.jumlah > 0 ? '+' : '') + (d.jumlah || 0) + ' lembar', rp: d.nilaiRp || 0, alasan: d.catatan || '' }); });
  const kel = {}; semua.forEach((x) => { const k = x.tanggal + ' ' + x.jam; if (!kel[k]) kel[k] = { kunci: k, tanggal: x.tanggal, jam: x.jam, baris: [], rp: 0 }; kel[k].baris.push(x); kel[k].rp += x.rp;
    // paket P5 (A70): siapa menghitung / mendampingi kelompok hitungan ini (kolom yang sama di tiap dokumen satu kiriman)
    if (x.oleh && !kel[k].oleh) kel[k].oleh = x.oleh; if (x.damping && !kel[k].damping) kel[k].damping = x.damping; });
  return Object.keys(kel).sort().reverse().slice(0, n || 8).map((k) => kel[k]);
}

// ==================== CATATAN UNTUK PEMASOK & KLAIM (paket Barang masuk & mutu, Tahap 1 — owner 26 Nov 2026) ====================
// Owner: "ada baris/kolom catatan untuk supplier/pemasok jika sewaktu-waktu ada yang kurang, lebih, atau tertinggal yang siap dicetak untuk dikirim ke
// pemasok. Tujuannya untuk negosiasi/diskusi mengenai kesepakatan untuk klaim." Dicatat PADA kedatangannya (kolom catatanPemasok & klaim di batchMasuk).
// TAHAP 1 = CATATAN SAJA: kg buku, stok, modal, HPP, dan bon TIDAK berubah oleh catatan / klaim ini (pemotongan bon & retur dibukukan di tahap berikutnya —
// sampai itu ada, bon yang disepakati dipotong dibetulkan lewat Koreksi kedatangan). Surat siap cetak = Laporan › Dokumen › Dokumen kecil › Catatan untuk pemasok.
export const CP_JENIS = [['kurang', 'Kurang'], ['lebih', 'Lebih'], ['tertinggal', 'Tertinggal'], ['mutu', 'Mutu tidak sesuai']];
export const CP_SATUAN = [['kg', 'kg'], ['karung', 'karung']];
export const KLAIM_CARA = [['potong', 'Minta dipotong / uang kembali'], ['ganti', 'Minta diganti barang'], ['catat', 'Cukup dicatat']];
export const KLAIM_STATUS = [['diminta', 'Sudah disampaikan'], ['disetujui', 'Disetujui pemasok'], ['ditolak', 'Ditolak pemasok'], ['selesai', 'Selesai']];
export const CP_MAKS = { baris: 12, ket: 160, nilai: 1000000000, bebas: 600 };
const cpNama = (daftar, id) => (daftar.find((x) => x[0] === id) || ['', ''])[1];
/** Catatan & klaim yang tersimpan pada satu kedatangan (bentuk rapi; yang rusak dibuang). */
export function cpBaca(b) {
  const catatan = (b && Array.isArray(b.catatanPemasok) ? b.catatanPemasok : []).filter((c) => c && CP_JENIS.some((j) => j[0] === c.jenis)).map((c) => ({ jenis: c.jenis, jenisNama: cpNama(CP_JENIS, c.jenis), merk: String(c.merk || ''),
    jumlah: Number(c.jumlah) > 0 ? ckB2(Number(c.jumlah)) : 0, satuan: CP_SATUAN.some((x) => x[0] === c.satuan) ? c.satuan : 'kg', ket: String(c.ket || '') }));
  const k = b && b.klaim && typeof b.klaim === 'object' ? b.klaim : null;
  const klaim = k && KLAIM_CARA.some((x) => x[0] === k.cara) ? { cara: k.cara, caraNama: cpNama(KLAIM_CARA, k.cara), status: KLAIM_STATUS.some((x) => x[0] === k.status) ? k.status : 'diminta', nilai: Number(k.nilai) > 0 ? Math.round(Number(k.nilai)) : 0, catatan: String(k.catatan || ''), tanggal: String(k.tanggal || '') } : null;
  if (klaim) klaim.statusNama = cpNama(KLAIM_STATUS, klaim.status);
  const bebas = String((b && b.catatanBebas) || ''); const ditolak = (b && Array.isArray(b.ditolak) ? b.ditolak : []).filter((x) => x && x.merk).map((x) => ({ merk: String(x.merk), jumlahKarung: Number(x.jumlahKarung) || 0, beratKarung: Number(x.beratKarung) || 0, kg: Number(x.kg) || 0, nilai: Number(x.nilai) || 0, alasan: String(x.alasan || '') }));
  const potongan = (b && Array.isArray(b.potongan) ? b.potongan : []).filter((x) => x && PT_JENIS[x.jenis]).map((x, i) => ({ i, jenis: x.jenis, saatDatang: !!x.saatDatang, uangKembali: Math.round(Number(x.uangKembali) || 0), tempat: ptTempat(x.tempat), tunggu: x.tempat === 'berikut' ? Math.round(Number(x.tunggu) || 0) : 0,
    dipakai: x.dipakai && typeof x.dipakai === 'object' ? { tanggal: String(x.dipakai.tanggal || ''), cara: String(x.dipakai.cara || '') } : null,
    jenisNama: x.tempat === 'berikut' ? (x.jenis === 'retur' ? 'dikembalikan ke pemasok, dipotong di pembelian berikutnya' : 'klaim kurang timbang, dipotong di pembelian berikutnya') : x.saatDatang ? 'dipotong saat datang (kurang timbang)' : Number(x.uangKembali) > 0 ? (x.jenis === 'retur' ? 'dikembalikan ke pemasok, uangnya kembali' : 'uang kembali dari pemasok (klaim kurang timbang)') : PT_JENIS[x.jenis], tanggal: String(x.tanggal || ''), kg: Number(x.kg) || 0, rp: Number(x.rp) || 0, alasan: String(x.alasan || ''), baris: Array.isArray(x.baris) ? x.baris : [] }));
  if (klaim && k.dibukukan && typeof k.dibukukan === 'object') klaim.dibukukan = { kg: Number(k.dibukukan.kg) || 0, rp: Number(k.dibukukan.rp) || 0, tanggal: String(k.dibukukan.tanggal || '') };
  // potongan 'berikut' yang sudah dipakai kedatangan lain (tercatat di kedatangan pemakainya) ikut ditandai
  if (b && potongan.some((x) => x.tunggu > 0 && !x.dipakai)) { const pk = ptTerpakai(); potongan.forEach((x) => { const u = pk[String(b.id) + '|' + x.i]; if (x.tunggu > 0 && !x.dipakai && u) x.dipakai = { tanggal: u.tanggal, cara: 'beli' }; }); }
  return { catatan, klaim, bebas, ditolak, potongan, ada: catatan.length > 0 || !!klaim || !!bebas.trim() || ditolak.length > 0 || potongan.length > 0 };
}
/**
 * Semua yang perlu dilihat untuk berunding soal SATU kedatangan: baris nota, hasil timbang / sampel, mutu AWAS, catatan & klaim tersimpan, dan USUL catatan
 * yang dibaca dari timbang (baris yang kurang / lebih) — usul belum tersimpan sampai owner menyimpannya. nilaiKurang = perkiraan (kg kurang × harga beli).
 */
export function cpKedatangan(id, atur) {
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)) || null; if (!b || ccFondasi(b) || b.lahirBuku) return null;
  const K = tmKedatangan(b, atur || aturCatat()); const S = cpBaca(b);
  const usul = K.baris.filter((x) => x.selisihKg !== null && Math.abs(x.selisihKg) > 0.004).map((x) => ({ jenis: x.selisihKg < 0 ? 'kurang' : 'lebih', merk: x.merkPemasok || x.merk, jumlah: Math.abs(x.selisihKg), satuan: 'kg', ket: x.perkiraan ? 'perkiraan dari timbang sampel' : 'hasil timbang' }))
    .concat(K.awas.map((a) => ({ jenis: 'mutu', merk: a.merk, jumlah: 0, satuan: 'kg', ket: a.alasan.join('; ').slice(0, CP_MAKS.ket) })));
  return { id: b.id, tanggal: String(b.tanggal || ''), pemasok: String(b.pemasok || ''), noBon: String(b.noBon || ''), cara: b.caraBayar === 'utang' ? 'utang' : 'tunai', nilaiBon: (b.merkList || []).reduce((a, m) => a + (Number(m.subtotalHarga) || 0), 0),
    timbang: K, catatan: S.catatan, klaim: S.klaim, bebas: S.bebas, ditolak: S.ditolak, potongan: S.potongan, ada: S.ada, usul, nilaiKurang: K.nilaiKurang, kunci: tolakKunci('batchMasuk', b, 'catatan untuk pemasok kedatangan ini tidak bisa diubah') || '' };
}
/** Draf lembar catatan: yang tersimpan; kalau belum ada, diisi USUL dari timbang & mutu (owner tinggal memeriksa lalu menyimpan). */
export function cpDraf(id) {
  const C = cpKedatangan(id); if (!C) return null; const dasar = C.catatan.length ? C.catatan : C.usul;
  return { id: C.id, baris: dasar.map((c) => ({ jenis: c.jenis, merk: c.merk, jumlah: c.jumlah ? String(c.jumlah).replace('.', ',') : '', satuan: c.satuan, ket: c.ket })), cara: C.klaim ? C.klaim.cara : '', status: C.klaim ? C.klaim.status : 'diminta',
    nilai: C.klaim && C.klaim.nilai ? String(C.klaim.nilai) : '', catatan: C.klaim ? C.klaim.catatan : '', bebas: C.bebas, dariUsul: !C.catatan.length && C.usul.length > 0 };
}
export const cpBarisKosong = () => ({ jenis: 'kurang', merk: '', jumlah: '', satuan: 'kg', ket: '' });
/** Baris catatan yang benar-benar diisi (baris kosong dibuang). */
export const cpBarisTerisi = (baris) => (Array.isArray(baris) ? baris : []).filter((r) => r && (String(r.merk || '').trim() || !ckKosong(r.jumlah) || String(r.ket || '').trim()));
/**
 * Periksa baris catatan untuk pemasok (satu aturan untuk lembar owner, lembar tablet & usul dari tablet): jenis sah; kurang / lebih / tertinggal WAJIB berjumlah
 * > 0; mutu boleh tanpa jumlah tapi wajib keterangan. → { tolak } atau { catatan: [{ jenis, merk, jumlah, satuan, ket }] } (bentuk yang disimpan).
 */
export function cpPeriksaBaris(rows) {
  if ((rows || []).length > CP_MAKS.baris) return { tolak: 'Paling banyak ' + CP_MAKS.baris + ' baris catatan per kedatangan' };
  const catatan = []; for (let i = 0; i < rows.length; i++) { const r = rows[i]; const jenis = String(r.jenis || ''); const ket = String(r.ket || '').trim(); const merk = String(r.merk || '').trim(); const n = tmAngka(r.jumlah);
    if (!CP_JENIS.some((j) => j[0] === jenis)) return { tolak: 'Baris ' + (i + 1) + ': pilih jenisnya (kurang, lebih, tertinggal, atau mutu)' };
    if (!merk) return { tolak: 'Baris ' + (i + 1) + ': tulis barangnya' };
    if (n !== null && !(n > 0)) return { tolak: 'Baris ' + (i + 1) + ': jumlah harus angka lebih dari 0' };
    if (jenis !== 'mutu' && n === null) return { tolak: 'Baris ' + (i + 1) + ' (' + cpNama(CP_JENIS, jenis).toLowerCase() + '): jumlahnya belum diisi' };
    if (jenis === 'mutu' && !ket) return { tolak: 'Baris ' + (i + 1) + ': tulis apa yang tidak sesuai mutunya' };
    if (ket.length > CP_MAKS.ket) return { tolak: 'Baris ' + (i + 1) + ': keterangan paling panjang ' + CP_MAKS.ket + ' huruf' };
    catatan.push({ jenis, merk: merk.slice(0, 60), jumlah: n === null ? 0 : ckB2(n), satuan: CP_SATUAN.some((x) => x[0] === r.satuan) ? r.satuan : 'kg', ket }); }
  return { catatan };
}
/**
 * Simpan catatan untuk pemasok + klaim pada kedatangan itu. Baris: jenis sah; kurang / lebih / tertinggal WAJIB berjumlah > 0; mutu boleh tanpa jumlah tapi wajib
 * keterangan. Klaim: cara kosong = belum diklaim; nilai rupiah bulat ≥ 0 (kosong + ada timbang kurang → perkiraan dari timbang). Dokumen kedatangan disalin UTUH
 * — hanya kolom catatanPemasok & klaim yang berubah; kg, harga, bongkar, bon tidak disentuh. Kedatangan di bulan terkunci ditolak (dokumennya tidak bisa diubah).
 */
export function susunCatatanPemasok(id, isi, w) {
  const lama = ambilSemuaBatch().find((x) => String(x.id) === String(id)) || null; if (!lama) return { tolak: 'Kedatangan itu sudah tidak ada' };
  if (ccFondasi(lama) || lama.lahirBuku) return { tolak: 'Catatan stok awal / saldo pembuka bukan kedatangan dari pemasok' };
  const kunci = tolakKunci('batchMasuk', lama, 'catatan untuk pemasok kedatangan ini tidak bisa diubah'); if (kunci) return { tolak: kunci };
  const rows = cpBarisTerisi(isi && isi.baris);
  const PB = cpPeriksaBaris(rows); if (PB.tolak) return { tolak: PB.tolak }; const catatan = PB.catatan;
  const cara = String((isi && isi.cara) || ''); let klaim = null; const lamaK0 = cpBaca(lama).klaim;
  if (!cara && lamaK0 && lamaK0.dibukukan) return { tolak: 'Klaim ini sudah dibukukan (bon sudah dipotong) — tidak bisa dihapus dari catatan' };
  if (cara) {
    if (!KLAIM_CARA.some((x) => x[0] === cara)) return { tolak: 'Cara klaim tidak dikenal' };
    if (!catatan.length) return { tolak: 'Klaim butuh minimal satu baris catatan (apa yang kurang, lebih, tertinggal, atau tidak sesuai)' };
    const status = KLAIM_STATUS.some((x) => x[0] === (isi && isi.status)) ? isi.status : 'diminta'; const nv = ckKosong(isi.nilai) ? null : ckUbah(String(isi.nilai).trim());
    if (nv !== null && (!isFinite(nv) || nv < 0 || Math.round(nv) !== nv || nv > CP_MAKS.nilai)) return { tolak: 'Nilai klaim ditulis dalam rupiah bulat, tidak minus' };
    const T = tmKedatangan(lama, aturCatat()); const lamaK = cpBaca(lama).klaim;
    if (lamaK0 && lamaK0.dibukukan && (cara !== lamaK0.cara)) return { tolak: 'Klaim ini sudah dibukukan (bon sudah dipotong ' + RP(lamaK0.dibukukan.rp) + ') — caranya tidak bisa diganti' };
    klaim = { cara, status, nilai: nv === null ? (cara === 'catat' ? 0 : T.nilaiKurang) : nv, nilaiDari: nv === null ? 'timbang' : 'owner', catatan: String(isi.catatan || '').trim().slice(0, CP_MAKS.ket), tanggal: lamaK && lamaK.tanggal ? lamaK.tanggal : w.tanggal, diubah: w.tanggal };
    if (lamaK && lamaK.dibukukan) { klaim.dibukukan = lamaK.dibukukan; klaim.status = 'selesai'; }
  }
  const S0 = cpBaca(lama); const sama = JSON.stringify(S0.catatan.map((c) => [c.jenis, c.merk, c.jumlah, c.satuan, c.ket])) === JSON.stringify(catatan.map((c) => [c.jenis, c.merk, c.jumlah, c.satuan, c.ket]))
    && JSON.stringify(S0.klaim ? [S0.klaim.cara, S0.klaim.status, S0.klaim.nilai, S0.klaim.catatan] : null) === JSON.stringify(klaim ? [klaim.cara, klaim.status, klaim.nilai, klaim.catatan] : null);
  const bebasBaru = isi && isi.bebas !== undefined ? String(isi.bebas || '').replace(/\r\n/g, '\n').trim() : S0.bebas.trim();
  if (bebasBaru.length > CP_MAKS.bebas) return { tolak: 'Catatan bebas paling panjang ' + CP_MAKS.bebas + ' huruf' };
  if (sama && bebasBaru === S0.bebas.trim()) return { tolak: 'Tidak ada yang diubah' };
  const data = Object.assign({}, lama); if (bebasBaru) data.catatanBebas = bebasBaru; else delete data.catatanBebas; if (catatan.length) data.catatanPemasok = catatan; else delete data.catatanPemasok; if (klaim) data.klaim = klaim; else delete data.klaim;
  return { dokumen: [{ koleksi: 'batchMasuk', data }],
    patch: { cpDraf: null, kabar: 'Catatan untuk ' + (lama.pemasok || 'pemasok') + ' tersimpan — ' + (catatan.length ? catatan.length + ' baris' : bebasBaru ? 'catatan bebas' : 'dikosongkan') + (catatan.length && bebasBaru ? ' + catatan bebas' : '') + (klaim ? ' · ' + cpNama(KLAIM_CARA, klaim.cara).toLowerCase() + (klaim.nilai ? ' ' + RP(klaim.nilai) : '') + ' · ' + cpNama(KLAIM_STATUS, klaim.status).toLowerCase() : '')
      + '. Stok, modal, dan bon TIDAK berubah oleh catatan ini.', kabarAwas: false } };
}
/** Kedatangan yang punya bahan untuk dirundingkan (catatan / klaim tersimpan, atau timbang kurang / mutu AWAS yang belum dicatat), terbaru dulu. */
export function cpDaftar(n) {
  const A = aturCatat(); const out = [];
  ambilSemuaBatch().filter((b) => b && !ccFondasi(b) && !b.lahirBuku).sort((a, b) => String(b.tanggal || '').localeCompare(String(a.tanggal || '')) || (Number(b.id) || 0) - (Number(a.id) || 0)).forEach((b) => {
    if (out.length >= (n || 40)) return; const C = cpKedatangan(b.id, A); if (!C || (!C.ada && !C.usul.length)) return;
    out.push({ id: C.id, tanggal: C.tanggal, pemasok: C.pemasok, nCatatan: C.catatan.length + (C.bebas.trim() ? 1 : 0) + C.ditolak.length + C.potongan.length, nUsul: C.ada ? 0 : C.usul.length, klaim: C.klaim, nilaiKurang: C.nilaiKurang,
      terbuka: !!C.klaim && (C.klaim.status === 'diminta' || C.klaim.status === 'disetujui') && C.klaim.cara !== 'catat' }); });
  return out;
}

// ---------- SURAT "CATATAN UNTUK PEMASOK": SATU PENYUSUN (Tahap 5, owner 26 Nov 2026: "catatan bisa juga dicetak lewat tanda terima, tidak hanya melewati dokumen") ----------
// Isi surat satu kedatangan — baris nota, hasil timbang / sampel, mutu, catatan toko, yang ditolak, yang sudah dibukukan, catatan bebas, permintaan toko — disusun
// DI SINI dan dipakai dua kertas: Laporan › Dokumen › Dokumen kecil (berkop, A4 / PDF) dan struk di kartu tanda terima (terima-barang-logika tbmGarisCatatan).
// Tidak ada angka yang dihitung selain yang sudah ada di catatannya. baris = [{ nama, n ('' = tanpa angka), kelas '' | 'kel' (judul kelompok) | 'jumlah' }].
// bisaCetak = ada catatan / klaim / catatan bebas / baris ditolak / potongan tersimpan, ATAU ada usul dari timbang & mutu (kurang, lebih, mutu AWAS).
export function cpIsiSurat(id, atur) {
  const C = cpKedatangan(id, atur); if (!C) return null; const dKg = (n) => String(Math.round(n * 100) / 100).replace('.', ',') + ' kg';
  const baris = []; const brs = (nama, n, saldo, kelas) => ({ nama, n: n === undefined ? '' : n, kelas: kelas || '' });
  const sub = (C.pemasok || 'tanpa nama pemasok') + ' · barang datang ' + tanggalPendek(C.tanggal) + (C.noBon ? ' · bon No. ' + C.noBon : '') + (C.cara === 'utang' ? ' · bon' : ' · tunai');
    baris.push(brs('Yang tertulis di nota', '', undefined, 'kel'));
    C.timbang.baris.forEach((x) => { baris.push(brs((x.merkPemasok || x.merk) + ' · ' + dKg(x.kgNota) + ' @ ' + RP(x.hargaPerKg) + '/kg', Math.round(x.kgNota * x.hargaPerKg)));
      if (x.timbangKg !== null) baris.push(brs('   ' + (x.perkiraan ? 'timbang sampel ' + x.sampel.karung + ' karung, rata-rata ' + String(x.sampel.rata).replace('.', ',') + ' kg per karung → perkiraan ' : 'ditimbang ') + dKg(x.timbangKg) + (x.selisihKg === null || x.selisihKg === 0 ? ' (pas)' : x.selisihKg < 0 ? ' — KURANG ' + dKg(-x.selisihKg) : ' — lebih ' + dKg(x.selisihKg)), ''));
      if (x.awas.length) baris.push(brs('   mutu: ' + x.awas.join('; '), '')); });
    if (C.catatan.length) { baris.push(brs('Catatan toko', '', undefined, 'kel')); C.catatan.forEach((c) => baris.push(brs(c.jenisNama + ' · ' + c.merk + (c.jumlah ? ' · ' + String(c.jumlah).replace('.', ',') + ' ' + c.satuan : '') + (c.ket ? ' — ' + c.ket : ''), ''))); }
    if (C.ditolak.length) { baris.push(brs('Ditolak saat datang (tidak diterima, tidak masuk tagihan)', '', undefined, 'kel')); C.ditolak.forEach((x) => baris.push(brs(x.merk + ' · ' + x.jumlahKarung + ' karung × ' + String(x.beratKarung).replace('.', ',') + ' kg' + (x.alasan ? ' — ' + x.alasan : ''), ''))); }
    if (C.potongan.length) { baris.push(brs('Sudah dibukukan toko', '', undefined, 'kel')); C.potongan.forEach((x) => baris.push(brs(tanggalPendek(x.tanggal) + ' · ' + x.jenisNama + ' · ' + dKg(x.kg) + (x.alasan ? ' — ' + x.alasan : ''), -x.rp))); }
    if (C.bebas.trim()) { baris.push(brs('Catatan', '', undefined, 'kel')); C.bebas.split('\n').filter((t) => t.trim()).forEach((t) => baris.push(brs(t.trim(), ''))); }
    if (C.klaim) { baris.push(brs('Permintaan toko', '', undefined, 'kel')); baris.push(brs(C.klaim.caraNama + (C.klaim.catatan ? ' — ' + C.klaim.catatan : ''), C.klaim.cara === 'catat' || !C.klaim.nilai ? '' : C.klaim.nilai, undefined, C.klaim.cara === 'catat' ? '' : 'jumlah')); }
  const identitas = 'Dibuat dari catatan Barang masuk toko' + (C.timbang.ditimbang ? ' (' + C.timbang.ditimbang + ' dari ' + C.timbang.nBaris + ' baris ditimbang' + (C.timbang.baris.some((x) => x.perkiraan) ? '; yang bertanda "perkiraan" dihitung dari timbang sampel' : '') + ')' : '') + '. Nilai kurang timbang = kg kurang × harga beli per kg. Mohon dikonfirmasi.';
  return { C, id: C.id, judul: 'Catatan untuk Pemasok', sub, baris, identitas, ada: C.ada, bisaCetak: C.ada || C.usul.length > 0 };
}

// ==================== TAHAP 2 (owner 26 Nov 2026): POTONG BON YANG MEMBUKUKAN & RETUR KE PEMASOK ====================
// Keputusan owner: bon dipotong karena kurang timbang = "kg ikut yang datang" — stok & bon dihitung dari kg yang benar-benar datang, harga per kg tetap.
// Bon pemasok = Σ subtotalHarga baris kedatangan (mesin beku hitungUtangPemasok), jadi memotong bon = mengurangi kg baris kedatangannya (kolom kgPotong):
// kg buku = jumlah × isi karung − kgPotong, nilai = kg buku × harga. Dikerjakan LEWAT susunSimpanMasuk (jalur koreksi kedatangan) supaya SEMUA penjaganya
// ikut: bulan terkunci, bon yang sudah dibayar (nilai tidak boleh di bawah yang dibayar), baris bal, pindah nama. RETUR sesudah masuk stok memakai jalan yang
// sama (kg baris turun → stok & bon turun) — dibukukan pada kedatangan ASALNYA, bukan sebagai gerak stok bertanggal hari ini (mesin tidak punya gerak itu).
// Kedatangan TUNAI (owner 26 Nov 2026: "buatkan jalur masuk tersendiri untuk pembelian tunai lalu klaim"): uangnya sudah keluar dari laci hari itu, jadi yang
// dipotong / dikembalikan = UANG KEMBALI dari pemasok, masuk LACI. Nilai belanja tunai kedatangan itu turun (kg × harga). Bila kedatangannya belum termuat
// patokan kas (hari itu belum ditutup), laci di buku naik sendiri (belanja hari itu mengecil). Bila SUDAH termuat patokan kas (bertanggal ≤ tanggal patokan —
// baris belanja mesin tidak berjam), patokan laci dinaikkan sebesar uang kembali dalam kiriman yang sama: tanpa itu uang yang benar-benar masuk laci terbaca
// "lebih kas" malam ini dan menambah laba, padahal ia cuma pengganti stok yang tidak jadi diterima. Mesin uang beku tidak diubah. Catat SAAT uangnya diterima.
// Owner 26 Nov 2026: "Eh bisa juga selain laci, yaitu rekening." → tempat uang kembali = laci | rekening (PT_TEMPAT). Belanja tunai di mesin selalu keluar dari
// LACI, jadi uang kembali ke REKENING ditulis lewat patokan kas: kedatangan sudah termuat patokan → patokan rekening + uang kembali; belum termuat → laci di buku
// naik sendiri (belanja mengecil) lalu dipindah ke rekening di patokan (laci − uang kembali, rekening + uang kembali; jumlah patokan tetap).
// Owner 26 Nov 2026 ("lanjut sisa yang belum dibangun"): pilihan ketiga = DIPOTONG DI PEMBELIAN BERIKUTNYA — uangnya tidak kembali sekarang; pemasok memotongnya
// dari belanja berikutnya. Saat dibukukan: kg & nilai kedatangan lama turun (stok benar hari itu juga), laci di buku TIDAK boleh naik (uangnya belum kembali):
// kedatangan yang belum termuat patokan kas → patokan laci − potongan (menghapus kenaikan yang dibuat mesin); sudah termuat → patokan tidak disentuh.
// Potongannya MENUNGGU (ptMenunggu) sampai dipakai di kedatangan baru pemasok itu (ptSusunPakai: patokan laci + potongan; kedatangan bon = ditambah satu
// "bayar bon" sebesar potongan dari laci, sehingga laci tetap dan bonnya tinggal selisihnya) atau uangnya ternyata diterima (susunTerimaPotongan).
export const PT_TEMPAT = [['laci', 'Laci'], ['rekening', 'Rekening'], ['berikut', 'Dipotong di pembelian berikutnya']];
const ptTempat = (t) => (t === 'rekening' ? 'rekening' : t === 'berikut' ? 'berikut' : 'laci');
/** Perubahan patokan kas untuk uang kembali rp ke tempat itu: { laci: Δ, rekening: Δ } (kosong = patokan tidak disentuh). */
const ptUbahPatokan = (tempat, dalamTitik, rp) => (tempat === 'berikut' ? (dalamTitik ? {} : { laci: -rp }) : tempat === 'rekening' ? (dalamTitik ? { rekening: rp } : { laci: -rp, rekening: rp }) : (dalamTitik ? { laci: rp } : {}));
export const PT_JENIS = { klaim: 'bon dipotong (klaim kurang timbang)', retur: 'dikembalikan ke pemasok' };
// Tahap 6: kalimat stok sesudah pemotongan — baris lama (dan retur) stoknya turun; klaim pada baris ikut timbang hanya menurunkan uang
const ptStokTeks = (H) => (H.stokKg === undefined || Math.abs(H.stokKg - H.kg) < 0.005 ? 'Stok ikut turun ' + tmD(H.kg) + ' kg' : H.stokKg > 0.004 ? 'Stok turun ' + tmD(H.stokKg) + ' kg (yang lain klaim pada baris yang stoknya sudah dari hasil timbang)'
  : 'Stok tidak berubah — kedatangan ini dibukukan dari hasil timbang, kurangnya memang tidak pernah masuk buku');
const ptSama = (a, b) => String(a || '').trim().toLowerCase() === String(b || '').trim().toLowerCase();
/**
 * Hitung satu pemotongan. daftar = [{ merk, kg }] (merk = nama buku atau merek pemasok baris itu). jenis = 'klaim' | 'retur'.
 * → { tolak, id, pemasok, baris: [{ i, merk, kgNota, kgSudah, kgPotong, kgBaru, harga, rp }], kg, rp, bonLama, bonBaru, dibayar }.
 */
export function hitungPotong(id, daftar, jenis, tempat) {
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)) || null; const out = { tolak: '', id, pemasok: b ? String(b.pemasok || '') : '', baris: [], kg: 0, rp: 0, bonLama: 0, bonBaru: 0, dibayar: 0 };
  if (!b) return Object.assign(out, { tolak: 'Kedatangan itu sudah tidak ada' });
  if (!PT_JENIS[jenis]) return Object.assign(out, { tolak: 'Jenis pemotongan tidak dikenal' });
  if (ccFondasi(b) || b.lahirBuku) return Object.assign(out, { tolak: 'Stok awal / saldo pembuka bukan kedatangan dari pemasok' });
  out.tunai = b.caraBayar !== 'utang';
  const rows = (b.merkList || []).filter((m) => m && m.bentuk !== 'bal'); const D = (daftar || []).filter((x) => x && (String(x.merk || '').trim() || Number(x.kg) > 0));
  if (!D.length) return Object.assign(out, { tolak: 'Belum ada kg yang dipotong' });
  const stok = jenis === 'retur' ? ingatStokKarung() : null; const per = {};
  for (let n = 0; n < D.length; n++) { const x = D[n]; const kg = ckB2(Number(x.kg) || 0); const i = rows.findIndex((m) => ptSama(m.merk, x.merk) || ptSama(m.merkPemasok, x.merk) || ptSama(m.indukUkuran, x.merk));
    if (i < 0) return Object.assign(out, { tolak: '"' + String(x.merk || '') + '" tidak ada di baris kedatangan ini — tulis namanya persis seperti di kedatangannya (' + rows.map((m) => m.merkPemasok || m.merk).join(', ') + ')' });
    if (!(kg > 0)) return Object.assign(out, { tolak: String(x.merk) + ': kg yang dipotong harus lebih dari 0' });
    per[i] = ckB2((per[i] || 0) + kg); }
  const idx = Object.keys(per).map(Number).sort((a, c) => a - c);
  for (let n = 0; n < idx.length; n++) { const i = idx[n]; const m = rows[i]; const harga = Number(m.hargaPerKg) || 0; const kgSudah = Number(m.kgPotong) > 0 ? ckB2(Number(m.kgPotong)) : 0; const kgLama = ckB2(Number(m.totalKg) || 0);
    // Tahap 6: baris ikut timbang — kg TAGIHAN (nota − dipotong) dan kg BUKU (timbang − retur) berbeda. Klaim = tagihan saja (stok sudah dari timbang); retur = keduanya.
    const ikut = Number(m.kgTerima) > 0; const kgNota = ikut ? ckB2((Number(m.jumlahKarung) || 0) * (Number(m.beratKarung) || 0)) : ckB2(kgLama + kgSudah);
    const tagihLama = ikut ? ckB2(kgNota - kgSudah) : kgLama; const tagihBaru = ckB2(tagihLama - per[i]); const stokTurun = !ikut || jenis === 'retur' ? per[i] : 0; const kgBaru = ckB2(kgLama - stokTurun);
    if (!(tagihBaru > 0.004) || !(kgBaru > 0.004)) return Object.assign(out, { tolak: (m.merkPemasok || m.merk) + ': ' + tmD(per[i]) + ' kg menghabiskan seluruh baris (' + tmD(ikut ? Math.min(tagihLama, kgLama) : kgLama) + ' kg) — kalau seluruhnya dikembalikan, hapus barisnya lewat Koreksi kedatangan' });
    if (jenis === 'retur') { const sisa = Math.max(0, ckB2(((stok[m.merk] || {}).sisaKg) || 0)); if (per[i] > sisa + 0.004) return Object.assign(out, { tolak: m.merk + ': yang dikembalikan ' + tmD(per[i]) + ' kg, padahal sisa di buku tinggal ' + tmD(sisa) + ' kg — beras yang sudah terjual tidak bisa dikembalikan' }); }
    out.baris.push({ i, merk: m.merkPemasok || m.merk, buku: m.merk, kgNota, kgSudah, kgPotong: per[i], kgBaru, harga, rp: Math.round(tagihLama * harga) - Math.round(tagihBaru * harga), ikut, stokTurun, kgReturLama: ikut ? ckB2(Number(m.kgRetur) || 0) : 0 }); }
  out.kg = ckB2(out.baris.reduce((a, x) => a + x.kgPotong, 0)); out.rp = out.baris.reduce((a, x) => a + x.rp, 0); out.stokKg = ckB2(out.baris.reduce((a, x) => a + x.stokTurun, 0));
  out.bonLama = (b.merkList || []).reduce((a, m) => a + (Number(m.subtotalHarga) || 0), 0); out.bonBaru = out.bonLama - out.rp; out.dibayar = ckBayarBon(b).dibayar;
  if (out.tunai) { const t = ambilTitikKas(); out.tempat = ptTempat(tempat); out.uangKembali = out.tempat === 'berikut' ? 0 : out.rp; out.tunggu = out.tempat === 'berikut' ? out.rp : 0; out.titik = t && t.tanggal ? String(t.tanggal) : ''; out.dalamTitik = !!out.titik && String(b.tanggal || '') <= out.titik;
    out.ubahPatokan = ptUbahPatokan(out.tempat, out.dalamTitik, out.rp); const perlu = Object.keys(out.ubahPatokan).length > 0 || out.tempat === 'berikut';
    if (out.tempat === 'berikut' && !out.titik) return Object.assign(out, { tolak: 'Patokan kas toko belum disetel (belum pernah tutup hari) — potongan untuk pembelian berikutnya belum bisa dicatat; pilih Laci, atau tutup hari sekali dulu' });
    if (perlu && !out.titik) return Object.assign(out, { tolak: 'Patokan kas toko belum disetel (belum pernah tutup hari) — uang kembali ke rekening belum bisa dicatat; pilih Laci, atau tutup hari sekali dulu' });
    if (perlu && !t.diubahPada) return Object.assign(out, { tolak: 'Patokan kas toko masih bentuk lama (tanpa jam pasang) — tutup hari sekali dulu, baru uang kembali dari pemasok bisa dicatat' }); }
  return out;
}
// patokan kas dibaca dari dokumen HANYA bila diubahPada-nya lebih baru dari salinan perangkat (toko.js ambilTitikKas) — naik 1 milidetik: dokumen menang di
// semua perangkat. Jam patokan DIPASANG tidak boleh ikut bergeser (tiap tulis mencap ulang diubahPada): keempat penulis di bawah memakai wtTitikKoreksi, yang
// menulis dipasangPada aslinya (paket A · UK-3) — aturan yang sama dengan pembatalan catatan uang.
/** Bukukan pemotongan: kedatangan dikoreksi (kg baris turun) lewat susunSimpanMasuk + jejak di kolom `potongan`. Semua penolakan jalur koreksi berlaku. */
export function susunPotong(id, daftar, jenis, alasan, w, tempat) {
  const H = hitungPotong(id, daftar, jenis, tempat); if (H.tolak) return { tolak: H.tolak };
  const ket = String(alasan || '').trim(); if (jenis === 'retur' && ket.length < 5) return { tolak: 'Tulis alasan beras itu dikembalikan (paling sedikit 5 huruf)' };
  const draf = drafDariKedatangan(id); H.baris.forEach((x) => { draf.baris[x.i].kgPotong = String(ckB2(x.kgSudah + x.kgPotong)).replace('.', ',');
    if (x.ikut && x.stokTurun > 0) draf.baris[x.i].kgRetur = String(ckB2(x.kgReturLama + x.stokTurun)).replace('.', ','); });   // Tahap 6: retur baris ikut timbang = kg buku turun juga
  draf.alasan = PT_JENIS[jenis] + (ket ? ': ' + ket : '') + ' — ' + tmD(H.kg) + ' kg';
  const R = susunSimpanMasuk(draf, w, true); if (R.tolak) return { tolak: R.tolak };
  const data = R.dokumen[0].data; const lama = ambilSemuaBatch().find((x) => String(x.id) === String(id));
  data.potongan = (Array.isArray(lama.potongan) ? lama.potongan : []).concat([Object.assign({ jenis, tanggal: w.tanggal, jam: w.jam, kg: H.kg, rp: H.rp, alasan: ket.slice(0, 160), baris: H.baris.map((x) => ({ merk: x.merk, kg: x.kgPotong, rp: x.rp })) },
    H.tunai ? (H.tempat === 'berikut' ? { tempat: 'berikut', tunggu: H.rp, kePatokan: Object.keys(H.ubahPatokan).length > 0 } : { uangKembali: H.rp, tempat: H.tempat, kePatokan: Object.keys(H.ubahPatokan).length > 0 }) : {})]);
  if (H.tunai) {
    const dokumen = R.dokumen.slice();
    const ubah = H.ubahPatokan; const nmT = H.tempat === 'rekening' ? 'REKENING' : 'LACI';
    if (Object.keys(ubah).length) dokumen.push({ koleksi: 'pengaturan', data: wtTitikKoreksi(ambilTitikKas(), ubah) });
    if (jenis === 'klaim' && data.klaim) data.klaim = Object.assign({}, data.klaim, { status: 'selesai', dibukukan: { kg: H.kg, rp: H.rp, tanggal: w.tanggal } });
    if (H.tempat === 'berikut') return { dokumen, hitung: H, patch: { cpDraf: null, ptYakin: null, rtDraf: null, kabar: (jenis === 'klaim' ? 'Klaim kurang timbang dibukukan: ' : 'Dikembalikan ke pemasok: ') + H.pemasok + ' · ' + tmD(H.kg) + ' kg · ' + RP(H.rp)
      + ' DIPOTONG DI PEMBELIAN BERIKUTNYA — belanja tunai kedatangan itu ' + RP(H.bonLama) + ' → ' + RP(H.bonBaru) + '; uangnya belum kembali, jadi laci di buku tidak berubah'
      + (H.dalamTitik ? '' : ' (patokan laci ' + tanggalPendek(H.titik) + ' diturunkan ' + RP(H.rp) + ' supaya laci di buku tidak naik)') + '. ' + ptStokTeks(H) + '. Potongannya ditawarkan saat barang ' + H.pemasok + ' berikutnya dicatat.', kabarAwas: false } };
    return { dokumen, hitung: H, patch: { cpDraf: null, ptYakin: null, rtDraf: null, kabar: (jenis === 'klaim' ? 'Uang kembali dari pemasok (klaim kurang timbang): ' : 'Dikembalikan ke pemasok, uangnya kembali: ') + H.pemasok + ' · ' + tmD(H.kg) + ' kg · ' + RP(H.rp)
      + ' masuk ' + nmT + ' — belanja tunai kedatangan itu ' + RP(H.bonLama) + ' → ' + RP(H.bonBaru)
      + (H.tempat === 'rekening' ? (H.dalamTitik ? '; hari itu sudah ditutup, jadi patokan rekening ' + tanggalPendek(H.titik) + ' dinaikkan ' + RP(H.rp) : '; hari itu belum ditutup: laci di buku naik sendiri lalu dipindah ke rekening di patokan kas ' + tanggalPendek(H.titik) + ' (laci tidak berubah, rekening naik ' + RP(H.rp) + ')')
        : H.dalamTitik ? '; hari itu sudah ditutup, jadi patokan laci ' + tanggalPendek(H.titik) + ' dinaikkan ' + RP(H.rp) + ' (hitungan laci malam ini tidak terbaca lebih)' : '; hari itu belum ditutup, laci di buku naik sendiri')
      + '. ' + ptStokTeks(H) + '; harga per kg tidak berubah.', kabarAwas: false } };
  }
  if (jenis === 'klaim' && data.klaim) data.klaim = Object.assign({}, data.klaim, { status: 'selesai', dibukukan: { kg: H.kg, rp: H.rp, tanggal: w.tanggal } });
  return { dokumen: R.dokumen, hitung: H, patch: { cpDraf: null, ptYakin: null, rtDraf: null, kabar: (jenis === 'klaim' ? 'Bon dipotong: ' : 'Dikembalikan ke pemasok: ') + H.pemasok + ' · ' + tmD(H.kg) + ' kg · bon turun ' + RP(H.rp) + ' (' + RP(H.bonLama) + ' → ' + RP(H.bonBaru) + '). ' + ptStokTeks(H) + '; harga per kg tidak berubah.', kabarAwas: false } };
}
/** Daftar kg yang dipotong untuk klaim kedatangan itu: baris catatan berjenis "kurang" (kg apa adanya; karung × isi karung baris itu). */
export function ptDaftarKlaim(id) {
  const C = cpKedatangan(id); if (!C) return []; const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)); const rows = (b.merkList || []).filter((m) => m && m.bentuk !== 'bal');
  return C.catatan.filter((c) => c.jenis === 'kurang' && c.jumlah > 0).map((c) => { const m = rows.find((r) => ptSama(r.merk, c.merk) || ptSama(r.merkPemasok, c.merk) || ptSama(r.indukUkuran, c.merk)); return { merk: c.merk, kg: c.satuan === 'karung' ? ckB2(c.jumlah * (m ? Number(m.beratKarung) || 0 : 0)) : c.jumlah }; });
}
/** Boleh / tidaknya klaim kedatangan ini dibukukan + hitungannya (untuk pratinjau di layar sebelum owner mengetuk). */
export function hitungPotongKlaim(id, tempat) {
  const C = cpKedatangan(id); if (!C) return { tolak: 'Kedatangan itu sudah tidak ada' };
  if (!C.klaim || C.klaim.cara !== 'potong') return { tolak: 'Klaim kedatangan ini bukan "minta bon dipotong"' };
  if (C.klaim.dibukukan) return { tolak: 'Klaim ini sudah dibukukan ' + (C.klaim.dibukukan.tanggal ? tanggalPendek(C.klaim.dibukukan.tanggal) : '') + ' (bon dipotong ' + RP(C.klaim.dibukukan.rp) + ')' };
  if (C.klaim.status !== 'disetujui') return { tolak: 'Baru dibukukan sesudah pemasok SETUJU — ubah status klaimnya jadi "Disetujui pemasok" dulu' };
  return hitungPotong(id, ptDaftarKlaim(id), 'klaim', tempat);
}
export function susunPotongKlaim(id, w, tempat) { const H = hitungPotongKlaim(id, tempat); if (H.tolak) return { tolak: H.tolak }; return susunPotong(id, ptDaftarKlaim(id), 'klaim', 'disetujui pemasok', w, tempat); }
/** Retur sesudah masuk stok: isi = { merk, kg, alasan }. */
export function susunReturPemasok(id, isi, w) { const n = tmAngka(isi && isi.kg); if (n === null || !(n > 0)) return { tolak: 'Berapa kg yang dikembalikan? Tulis angkanya' };
  return susunPotong(id, [{ merk: isi.merk, kg: n }], 'retur', isi.alasan, w, isi.tempat); }
export const hitungReturPemasok = (id, isi) => { const n = tmAngka(isi && isi.kg); return n === null || !(n > 0) ? { tolak: 'Berapa kg yang dikembalikan? Tulis angkanya' } : hitungPotong(id, [{ merk: isi.merk, kg: n }], 'retur', isi.tempat); };

// ---------- potongan pemasok yang MENUNGGU pembelian berikutnya ----------
// potonganTerpakai / potonganMenunggu tinggal di data/toko.js (dibaca juga oleh daftar periksa tutup buku)
export const ptMenunggu = (pemasok) => potonganMenunggu(pemasok);
const ptTerpakai = () => potonganTerpakai();
const ptTitikSiap = () => { const t = ambilTitikKas(); return t && t.tanggal && t.diubahPada ? t : null; };
/**
 * Kedatangan BARU yang memakai potongan menunggu pemasok itu (draf.pakaiPotong): yang dibayar = nilai barang − potongan. Mesin tetap mencatat nilai penuh
 * (stok & modal benar), jadi selisihnya dikembalikan lewat patokan laci (+ potongan). Kedatangan BON: ditambah satu "bayar bon" sebesar potongan dari laci
 * (laci − potongan, patokan + potongan → laci tetap; bon tinggal nilai − potongan). Jejaknya di kolom potonganPakai kedatangan baru. → null bila tidak dipakai.
 */
function ptSusunPakai(h, data, draf, cara, pemasok, w) {
  if (!h.pakaiPotong) return null; const P = h.potongTunggu; const nilai = h.nilaiBeras + h.nilaiKemasan; const t = ptTitikSiap();
  if (P > nilai) return { tolak: 'Potongan ' + pemasok + ' yang menunggu ' + RP(P) + ' lebih besar dari nilai barang kedatangan ini ' + RP(nilai) + ' — lepas centang "pakai potongan", atau catat uangnya diterima lewat kartu catatan kedatangan lamanya' };
  if (!t) return { tolak: 'Patokan kas toko belum siap (belum pernah tutup hari) — potongan belum bisa dipakai; lepas centangnya dulu' };
  if (String(draf.tanggal) <= String(t.tanggal)) return { tolak: 'Kedatangan ini bertanggal ' + tanggalPendek(draf.tanggal) + ', hari yang sudah ditutup (patokan kas ' + tanggalPendek(t.tanggal) + ') — potongan hanya bisa dipakai di kedatangan bertanggal sesudahnya; lepas centangnya, atau betulkan tanggalnya' };
  data.potonganPakai = { rp: P, dari: h.tunggu.map((x) => ({ id: String(x.id), i: x.i, rp: x.rp, tanggal: x.tanggalDatang })) };
  const dokumen = [{ koleksi: 'pengaturan', data: wtTitikKoreksi(t, { laci: P }) }];
  if (cara === 'utang') dokumen.push({ koleksi: 'utangPemasokMutasi', data: { id: w.idUnik(), tanggal: draf.tanggal, jam: w.jam, tipe: 'bayar', pemasok, nominal: P, catatan: 'Dipotong dari klaim / retur sebelumnya — bukan uang baru', bonId: String(data.id), bonTanggal: draf.tanggal, dari: 'laci', dariPotongan: true } });
  return { dokumen, kabar: 'memakai potongan ' + pemasok + ' ' + RP(P) + ' dari klaim / retur sebelumnya: ' + (cara === 'utang' ? 'bonnya tinggal ' + RP(nilai - P) : 'yang dibayar dari laci untuk barangnya ' + RP(nilai - P)) };
}
// ---------- Tahap 5 (owner 26 Nov 2026: "adakan juga di tablet"): PAKAI POTONGAN yang DIUSULKAN dari tablet ----------
// Akun tablet (Penjaga laci) tidak menulis patokan kas maupun bayar bon. Di lembar tablet "potong di kedatangan ini" hanya menulis kolom `usulPakaiPotong`
// { rp, dari: [{ id, i, rp, tanggal }] } pada kedatangannya (bon tetap PENUH, potongannya tetap menunggu) dan owner dikabari. OWNER yang memutuskan di sini:
// setuju = jalan buku yang sama dengan ptSusunPakai untuk kedatangan BON: satu "bayar bon" sebesar potongan dari laci yang menunjuk bon itu, bertanggal HARI
// DISETUJUI (bukan tanggal datang — hari yang sudah ditutup tidak diberi uang keluar susulan) + patokan laci + potongan → laci di buku tetap. Kalau hari ini pun
// sudah ditutup (tanggal ≤ patokan kas), bayar bon itu tidak lagi dihitung kas, jadi patokan tidak disentuh.
/** Hitung usul pakai potongan kedatangan itu terhadap keadaan SEKARANG. → { ada, tolak, rp, dari, nilai, dibayar, sisaBon, dalamTitik, pemasok } */
export function ptUsulPakai(id, hariIni) {
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)) || null; const u = b && b.usulPakaiPotong && typeof b.usulPakaiPotong === 'object' ? b.usulPakaiPotong : null;
  const out = { ada: !!u, tolak: '', rp: 0, dari: [], nilai: 0, dibayar: 0, sisaBon: 0, dalamTitik: false, pemasok: b ? String(b.pemasok || '') : '', usulRp: u ? Math.round(Number(u.rp) || 0) : 0 };
  if (!u) return Object.assign(out, { tolak: 'Kedatangan ini tidak punya usul pakai potongan' });
  if (b.potonganPakai && Number(b.potonganPakai.rp) > 0) return Object.assign(out, { tolak: 'Kedatangan ini sudah dibayar dengan potongan pemasok' });
  if (b.caraBayar !== 'utang') return Object.assign(out, { tolak: 'Usul pakai potongan hanya untuk kedatangan bon (kedatangan dari tablet selalu bon)' });
  // yang dipakai = potongan pemasok itu yang MASIH menunggu sekarang dan memang disebut di usulnya (yang sudah terpakai di tempat lain tidak ikut)
  const minta = {}; (Array.isArray(u.dari) ? u.dari : []).forEach((x) => { if (x) minta[String(x.id) + '|' + Number(x.i)] = true; });
  out.dari = ptMenunggu(out.pemasok).filter((x) => minta[String(x.id) + '|' + x.i]); out.rp = out.dari.reduce((a, x) => a + x.rp, 0);
  out.nilai = (b.merkList || []).reduce((a, m) => a + (Number(m.subtotalHarga) || 0), 0); out.dibayar = ckBayarBon(b).dibayar; out.sisaBon = out.nilai - out.dibayar;
  const t = ptTitikSiap(); out.titik = t ? String(t.tanggal) : ''; out.tanggalBayar = String(hariIni || hariIniIso()); out.dalamTitik = !!t && out.tanggalBayar <= String(t.tanggal);
  if (!(out.rp > 0)) return Object.assign(out, { tolak: 'Potongan yang diusulkan sudah tidak menunggu (sudah dipakai di kedatangan lain, atau uangnya sudah dicatat diterima)' });
  if (out.rp > out.sisaBon) return Object.assign(out, { tolak: 'Potongan ' + RP(out.rp) + ' lebih besar dari sisa bon kedatangan ini ' + RP(out.sisaBon) + (out.dibayar ? ' (sudah dibayar ' + RP(out.dibayar) + ')' : '') + ' — catat uangnya diterima lewat kartu catatan kedatangan lamanya, atau pakai di kedatangan lain' });
  if (!t) return Object.assign(out, { tolak: 'Patokan kas toko belum siap (belum pernah tutup hari) — tutup hari sekali dulu, baru potongan bisa dipakai' });
  const kunci = tolakKunci('batchMasuk', b, 'kedatangan ini tidak bisa diubah; pakai potongannya di kedatangan lain'); if (kunci) return Object.assign(out, { tolak: kunci });
  return out;
}
/** OWNER menyetujui usul pakai potongan dari tablet: kedatangan + potonganPakai, satu bayar bon sebesar potongan, patokan laci (bila harinya belum ditutup). */
export function susunSetujuPakaiPotong(id, w) {
  const H = ptUsulPakai(id, w.tanggal); if (H.tolak) return { tolak: H.tolak };
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)); const t = ptTitikSiap();
  const data = Object.assign({}, b, { potonganPakai: { rp: H.rp, dari: H.dari.map((x) => ({ id: String(x.id), i: x.i, rp: x.rp, tanggal: x.tanggalDatang })), disetujui: { tanggal: w.tanggal, jam: w.jam } } }); delete data.usulPakaiPotong;
  const dokumen = [{ koleksi: 'batchMasuk', data }, { koleksi: 'utangPemasokMutasi', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'bayar', pemasok: String(b.pemasok || '').trim(), nominal: H.rp, catatan: 'Dipotong dari klaim / retur sebelumnya — bukan uang baru', bonId: String(b.id), bonTanggal: String(b.tanggal), dari: 'laci', dariPotongan: true } }];
  if (!H.dalamTitik) dokumen.push({ koleksi: 'pengaturan', data: wtTitikKoreksi(t, { laci: H.rp }) });
  return { dokumen, hitung: H, patch: { kabar: 'Potongan ' + H.pemasok + ' ' + RP(H.rp) + ' dipakai di kedatangan ' + tanggalPendek(b.tanggal) + ' (usul dari tablet disetujui): bonnya tinggal ' + RP(H.sisaBon - H.rp) + '; tidak ada uang yang bergerak, laci di buku tetap'
    + (H.dalamTitik ? ' (hari ini sudah ditutup — patokan kas tidak disentuh)' : ' (patokan laci ' + tanggalPendek(H.titik) + ' + ' + RP(H.rp) + ' mengimbangi bayar bon dari laci)') + '. Potongannya tidak lagi menunggu.', kabarAwas: false } };
}
/** OWNER tidak memakai usul itu: kolom usulnya dilepas, bon tetap penuh, potongannya tetap menunggu pembelian berikutnya. */
export function susunLepasUsulPakai(id, w) {
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)) || null; if (!b || !b.usulPakaiPotong) return { tolak: 'Kedatangan ini tidak punya usul pakai potongan' };
  const kunci = tolakKunci('batchMasuk', b, 'kedatangan ini tidak bisa diubah'); if (kunci) return { tolak: kunci };
  const data = Object.assign({}, b); delete data.usulPakaiPotong;
  return { dokumen: [{ koleksi: 'batchMasuk', data }], patch: { kabar: 'Usul pakai potongan di kedatangan ' + (b.pemasok || '') + ' ' + tanggalPendek(b.tanggal) + ' tidak dipakai — bonnya tetap penuh, potongannya tetap menunggu pembelian berikutnya.', kabarAwas: false } };
}
/** Potongan yang menunggu ternyata DIBAYAR pemasok dengan uang (bukan dipotong di belanja berikutnya): uangnya masuk laci / rekening lewat patokan kas. */
export function susunTerimaPotongan(id, i, tempat, w) {
  const b = ambilSemuaBatch().find((x) => String(x.id) === String(id)) || null; const x = ptMenunggu().find((p) => String(p.id) === String(id) && p.i === Number(i)) || null;
  if (!b || !x) return { tolak: 'Potongan itu sudah tidak menunggu (sudah dipakai, atau uangnya sudah dicatat diterima)' };
  const tp = tempat === 'rekening' ? 'rekening' : 'laci'; const t = ptTitikSiap(); if (!t) return { tolak: 'Patokan kas toko belum siap (belum pernah tutup hari) — tutup hari sekali dulu' };
  const kunci = tolakKunci('batchMasuk', b, 'catatan potongan kedatangan ini tidak bisa diubah; pakai potongannya di pembelian berikutnya'); if (kunci) return { tolak: kunci };
  const data = Object.assign({}, b, { potongan: b.potongan.map((p, n) => (n === x.i ? Object.assign({}, p, { dipakai: { tanggal: w.tanggal, jam: w.jam, cara: tp } }) : p)) });
  const titik = wtTitikKoreksi(t, { [tp]: x.rp });
  return { dokumen: [{ koleksi: 'batchMasuk', data }, { koleksi: 'pengaturan', data: titik }], hitung: x,
    patch: { ptTerima: null, kabar: 'Uang potongan ' + x.pemasok + ' ' + RP(x.rp) + ' diterima di ' + (tp === 'rekening' ? 'REKENING' : 'LACI') + ' — patokan ' + tp + ' ' + tanggalPendek(t.tanggal) + ' dinaikkan ' + RP(x.rp) + '; potongannya tidak lagi menunggu pembelian berikutnya.', kabarAwas: false } };
}

// ---------- TIMBANG SAMPEL SAAT OPNAME (owner 26 Nov 2026) ----------
// Cocokkan › Tumpukan gudang: karung utuh dihitung per buah, tapi isinya bisa susut. Beberapa karung ditimbang → rata-rata per karung → dikalikan seluruh karung
// yang dihitung. Hasilnya PERKIRAAN yang dipakai sebagai hitungan (owner mengetuk "PAKAI"); selisihnya dibukukan seperti hitungan biasa. isi = ketikan panel.
export const CS_BATAS = { bawah: 0.8, atas: 1.05 };
// Tahap 6 (owner 25 Nov 2026): tanpa sampel, karung utuh yang dihitung = karung yang paling akhir datang, dinilai BERAT ASLINYA (hasil timbang kedatangan,
// berat-asli-logika) bila buku nama itu ikut timbang — "50 kg hanya tampilan". merk kosong / buku lama = karung × isi persis seperti dulu.
export function ccSampel(isi, merk) {
  const I = isi || {}; const k50 = ckAngka(I.karung); const k25 = ckAngka(I.karung25); const lepas = ckAngka(I.kg); const kosongS = ckKosong(I.sampelKarung) && ckKosong(I.sampelKg);
  const kgKarung = k50 * 50 + k25 * 25; const asli = !!merk && baAda(merk); const kgAsli = asli ? baKgTumpukan(merk, kgKarung) : kgKarung;
  const tanpa = Object.assign({ ada: false, masalah: '', kg: ckB2(kgAsli + lepas), kgNota: ckB2(kgKarung + lepas), selisihKg: 0, rasio: 1 }, asli ? { asli: true, kgKarungAsli: kgAsli } : {});
  if (kosongS) return tanpa;
  const n = tmAngka(I.sampelKarung); const kgS = tmAngka(I.sampelKg); const isiK = k50 > 0 ? 50 : 25; const nK = k50 > 0 ? k50 : k25;
  const salah = (m) => Object.assign({}, tanpa, { ada: true, masalah: m });
  if (n === null || kgS === null) return salah('timbang sampel: isi dua-duanya — berapa karung ditimbang dan berat seluruhnya');
  if (!isFinite(n) || !isFinite(kgS) || !(n > 0) || !(kgS > 0) || Math.round(n) !== n) return salah('timbang sampel: jumlah karung bilangan bulat, beratnya angka lebih dari 0');
  if (!(nK > 0)) return salah('timbang sampel: isi dulu jumlah karung utuh yang dihitung');
  if (n > nK) return salah('timbang sampel: ' + n + ' karung ditimbang, padahal karung ' + isiK + ' kg yang dihitung cuma ' + nK);
  const rata = kgS / n; const rasio = rata / isiK;
  if (rasio < CS_BATAS.bawah || rasio > CS_BATAS.atas) return salah('timbang sampel: rata-rata ' + ukD(rata) + ' kg per karung ' + isiK + ' kg tidak masuk akal — periksa ketikannya (berat SELURUH sampel, bukan per karung)');
  const kg = ckB2(kgKarung * rasio + lepas);
  // paket Susut (owner 26 Nov 2026, A71): SUSUT ALAMI = karung tertutup yang dihitung menurut sampel − menurut buku (berat asli kedatangan, atau isi label bila buku
  // tidak ikut timbang). Bagian selisih lainnya (jumlah karung, kg lepas) = operasional. Minus = karungnya menyusut.
  return { ada: true, masalah: '', karung: n, kgSampel: ckB2(kgS), isiKarung: isiK, rata: ckB2(rata), rasio, persen: Math.round((rasio - 1) * 1000) / 10, kgNota: ckB2(kgKarung + lepas), kg, selisihKg: ckB2(kg - kgKarung - lepas),
    kgKarung: ckB2(kgKarung), kgKarungBuku: ckB2(kgAsli), alamiKg: ckB2(kgKarung * rasio - kgAsli) };
}
