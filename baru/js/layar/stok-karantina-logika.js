// LAYAR STOK — MENCATAT (tanpa DOM): KEPUTUSAN KARANTINA. Dijaga alat-uji/uji_stok_baru.py.
//
// Barang retur yang tidak layak dijual masuk karantina (dokumen `karantina` ber-id sama dengan returnya) dan menunggu SATU keputusan owner
// (putuskanKarantina index.html 22152 + returJadiLayakJual 16066):
//   · ternyata layak jual → returnya dikoreksi kondisi 'utuh' (arti mesin: kembali ke stok jual, modalnya dibatalkan → laba tanggal retur naik) + kartu 'layak_jual';
//     TIDAK ada dokumen stok — hitungStokKarungPerMerk / hitungStokKemasan / hitungLabaRentang membaca retur 'utuh' sendiri
//   · rework → stok: kemasan = dokumen produksiKemasan tanpa bahan (modal per unit = rata-rata produk itu SAAT INI); karung = penyesuaianStok dariRework
//     (nilaiRp 0, seragam dengan rework kemasan — keputusan owner 9 Sep 2026) — barangnya DULU, statusnya belakangan (satu writeBatch)
//   · balik ke pemasok / buang → hanya status berubah. Kerugiannya SUDAH tercatat saat retur dicatat (retur tidak-utuh tidak membalik modal), jadi
//     membuang TIDAK mengubah laba lagi — kalimatnya jujur soal itu (memori: status yang berbohong soal uang).
// Penjaga yang sama dipakai untuk MENAMPILKAN pilihan dan untuk MENULIS (kqPeriksa) supaya keduanya tidak berselisih (memori: dijaga di satu tempat).
// Beda dari sistem lama: koreksi layak jual ditulis lewat writeBatch dari salinan perangkat ini (bukan transaksi yang membaca ulang server) — putuskan dari
// SATU perangkat; penolakan "sudah dikoreksi" tetap berlaku dari salinan itu.
import { hitungStokKarungPerMerk, hitungStokKemasan, hitungStokBahanKemasan } from '../mesin/beku.js';
import { kunciKemasan } from '../mesin/pembantu.js';
import { ambilKarantina, ambilRetur, ambilProduksi, ambilPenyesuaianStok, ambilPenyesuaianKemasan, tolakKunci, ingatStokKarung, ingatStokKemasan } from '../data/toko.js';
import { RP } from '../inti/format.js';
// modal FIFO (owner 9 Okt): karung kembali ke depan antrean = modal karung terlama
import { hppKeluarPerKg } from '../mesin/modal-fifo.js';
import { capModalKembali } from './retur-logika.js';
// owner 19 Des 2026: kemasan yang SUDAH DIBUKA masuk Adukan lewat buku karung yang dipilih — calon tujuannya = calon bahan Adukan (isi kotak wadah bukan bahan)
import { calonBahan, kantongHasilTerakhir, penyesuaianPerbaiki } from './stok-adukan-logika.js';
import { kantongLama } from './wadah-jual-logika.js';

export const TINDAKAN_KARANTINA = [['layak_jual', 'Ternyata layak jual → kembali ke stok'], ['dirework', 'Rework → masuk stok lagi'], ['dikembalikan_pemasok', 'Balik ke pemasok'], ['dibuang', 'Buang']];
export const LABEL_TINDAKAN = { layak_jual: 'ternyata layak jual → stok', dirework: 'rework ke stok', dikembalikan_pemasok: 'balik ke pemasok', dibuang: 'dibuang', belum_diputuskan: 'menunggu' };
const kqUkuran = (u) => String(u === undefined || u === null ? '' : u).replace('.', ',');
const kqNama = (k) => (k.jenisAsal === 'kemasan' ? (k.namaProduk || '') + ' ' + kqUkuran(k.ukuranKemasan) + ' kg' : (k.merkSumber || ''));
const kqKosong = (v) => v === undefined || v === null || String(v).trim() === '';
const kqRetur = (id) => ambilRetur().find((x) => String(x.id) === String(id)) || null;
const kqJejak = (id) => 'retur id ' + id + ')';
const kqSudahRework = (k) => (k.jenisAsal === 'kemasan' ? ambilProduksi().concat(ambilPenyesuaianStok().filter((x) => x.dariRework)) : ambilPenyesuaianStok().filter((x) => x.dariRework)).some((x) => String(x.alasan || x.catatan || '').indexOf(kqJejak(k.id)) >= 0);   // + kemasan dibuka yang masuk Adukan (penyesuaian karung)
/** owner 19 Des 2026: kartu dari kemasan yang SUDAH DIBUKA (retur per kg). */
const kqDibuka = (k) => { const r = k ? kqRetur(k.id) : null; return !!(r && r.kemasanDibuka); };
const kqSesudah = (r) => { const jamR = r.jam || '00:00'; return (x) => (x.tanggal || '') > (r.tanggal || '') || ((x.tanggal || '') === (r.tanggal || '') && (x.jam || '99:99') >= jamR); };
/** Stok & modal barang karantina menurut mesin: karung per kg, kemasan per unit. */
function kqStok(k) {
  const karung = k.jenisAsal !== 'kemasan'; const kunci = karung ? k.merkSumber : kunciKemasan(k.namaProduk, k.ukuranKemasan);
  const st = kunci ? (karung ? ingatStokKarung() : ingatStokKemasan())[kunci] : null; if (!st) return null;
  return { karung, kunci, sisa: karung ? st.sisaKg : st.sisaUnit, hpp: karung ? hppKeluarPerKg(st) : (st.hppRataRataPerUnit || 0), satuan: karung ? 'kg' : 'unit' };
}
/** Jumlah yang kembali dalam satuan mesin: karung = kg, kemasan = unit (dari retur, atau dibulatkan dari kg karantina). */
function kqJumlah(k, r) { if (k.jenisAsal !== 'kemasan') return k.totalKg || 0; if (r && r.jumlahUnit) return r.jumlahUnit; const u = Number(k.ukuranKemasan) || 0; return u > 0 ? Math.round((k.totalKg || 0) / u) : 0; }
/** Satu penjaga untuk pilihan yang tampil DAN yang ditulis: '' = boleh, selain itu alasannya. */
function kqPeriksa(k, tindakan, w) {
  if (!k) return 'Kartu karantina itu sudah tidak ada';
  if ((k.statusTindakan || 'belum_diputuskan') !== 'belum_diputuskan') return 'Kartu ini sudah diputuskan (' + (LABEL_TINDAKAN[k.statusTindakan] || k.statusTindakan) + ')';
  const r = kqRetur(k.id);
  // owner 19 Des 2026: kemasan yang SUDAH DIBUKA (retur per kg) tidak bisa kembali ke stok kemasan — isinya bukan lagi satu unit utuh
  if (r && r.kemasanDibuka && tindakan === 'layak_jual') return 'Kemasan ini sudah DIBUKA (' + String(r.kgDikembalikan || k.totalKg || 0).replace('.', ',') + ' kg) — tidak bisa kembali ke stok kemasan. Pilih "Perbaiki di Adukan", buang, atau balik ke pemasok.';
  if (r && r.kemasanDibuka && tindakan === 'dirework') { if (kqSudahRework(k)) return 'Sudah pernah masuk adukan (penyesuaian buku karungnya ada) — jangan dua kali'; return calonBahan().length ? '' : 'Belum ada buku karung yang bersisa untuk dijadikan tujuan — catat barang masuknya dulu'; }
  if (tindakan === 'layak_jual') {
    if (!k.asalRetur || !r) return 'Kartu ini tidak punya retur asal — tidak ada yang bisa dikoreksi; pilih rework, balik ke pemasok, atau buang';
    if (r.kondisi === 'utuh') return '';   // retur sudah 'utuh' → yang tersisa cuma menutup kartunya
    // putaran 25: retur di bulan terkunci tidak bisa diubah kondisinya → pembaliknya = barang kembali ke stok HARI INI lewat Rework (dokumen hari ini)
    const kunci = tolakKunci('retur', r, 'retur ini tidak bisa diubah jadi "utuh"; pilih "Rework" — barangnya kembali ke stok HARI INI'); if (kunci) return kunci;
    if (kqSudahRework(k)) return 'Retur ini SUDAH pernah di-rework ke stok (dokumen rework-nya ada) — barangnya sudah kembali; koreksi ditolak supaya stok tidak terhitung dua kali';
    if (!kqStok(k)) return 'Stok "' + kqNama(k) + '" tidak dikenal mesin — kalau dikoreksi tidak ada stok yang bertambah';
    if (w && String(r.tanggal || '').slice(0, 4) !== String(w.tanggal || '').slice(0, 4)) return 'Retur ' + r.tanggal + ' ada di tahun lain — arsip & saldo pembukanya dihitung dari kondisi lama; koreksi ditolak';
    return '';
  }
  if (r && r.kondisi === 'utuh') return 'Retur asal barang ini sudah dikoreksi LAYAK JUAL — barangnya sudah kembali ke stok; rework / buang / balik ditolak supaya tidak terhitung dua kali. Tutup kartunya lewat "ternyata layak jual"';
  if (tindakan === 'dirework') {
    if (kqSudahRework(k)) return 'Sudah pernah di-rework (dokumen rework-nya ada) — jangan dua kali';
    if (k.jenisAsal === 'kemasan' && !(Number(k.ukuranKemasan) > 0)) return 'Kemasan ini tidak menyimpan ukurannya — jumlah unitnya tidak bisa dihitung';
    if (k.jenisAsal !== 'kemasan' && !k.merkSumber) return 'Karung ini tidak menyimpan nama asalnya — sistem tidak tahu stok nama mana yang bertambah; catat lewat Barang masuk';
    return '';
  }
  if (tindakan === 'dibuang' || tindakan === 'dikembalikan_pemasok') return '';
  return 'Tindakan tidak dikenal';
}
/** Kalimat akibat tiap tindakan (jujur soal uang) — dipakai layar sebelum menulis. */
function kqAkibat(k, tindakan, o) {
  const RPk = (n) => (o && o.lihatModal === false ? '··' : RP(n));   // paket C (SL-3, 2 Des 2026): tablet tanpa hak harga beli & modal
  const st = kqStok(k); const r = kqRetur(k.id); const jml = kqJumlah(k, r); const nama = kqNama(k);
  if (tindakan === 'layak_jual') { if (r && r.kondisi === 'utuh') return 'Retur ini SUDAH tercatat kembali ke stok — yang ditutup cuma kartunya; stok tidak bertambah lagi.';
    const naik = st ? Math.round(jml * st.hpp) : 0;
    return 'stok ' + nama + ' +' + String(jml).replace('.', ',') + ' ' + (st ? st.satuan : '') + (st ? ' (sekarang ' + String(Math.round(st.sisa * 100) / 100).replace('.', ',') + ' ' + st.satuan + ')' : '') + ' · ' + (naik > 0 ? 'laba & margin tanggal retur naik ±' + RPk(naik) + ' — modal barang ini dibatalkan (taksiran modal rata-rata saat ini)' : 'modal barang ini belum bisa ditaksir (Rp0) — laba belum ikut naik')
      + ' · nilai stok & kekayaan toko naik, kas tidak berubah' + (st && st.karung ? ' · barangnya karung TERBUKA: jual kiloan, bukan sack utuh' : ''); }
  if (tindakan === 'dirework' && kqDibuka(k)) { const u = Number(k.ukuranKemasan) || 0; const n = u > 0 ? Math.max(1, Math.ceil((Number(k.totalKg) || 0) / u - 1e-9)) : 1;
    return 'Adukan langsung terbuka sudah terisi: ' + String(k.totalKg || 0).replace('.', ',') + ' kg ini + tambahan dari karung yang dipilih di atas → ' + kqNama(k) + ' × ' + n + ' utuh lagi. Belum ada yang tercatat sampai SIMPAN ADUKAN; modal per kg karung itu tidak berubah, laba tidak berubah hari ini'; }
  if (tindakan === 'dirework') return k.jenisAsal === 'kemasan' ? 'stok ' + nama + ' +' + jml + ' unit dengan modal per unit = rata-rata produk itu sekarang (' + RPk(Math.round(st ? st.hpp : 0)) + '); laba tidak berubah hari ini' : 'stok ' + nama + ' +' + String(k.totalKg || 0).replace('.', ',') + ' kg tanpa mengubah modal per kg (nilai Rp0, tidak menyentuh laba — seragam dengan rework kemasan)';
  if (tindakan === 'dibuang') return 'Kerugiannya SUDAH tercatat waktu returnya dicatat — barang ini nol di pembukuan sejak itu; membuangnya TIDAK mengubah laba. Yang berubah cuma antrean karantina.';
  return 'Barang TIDAK masuk stok jual; uangnya (kalau pemasok mengganti) dicatat terpisah. Laba tidak berubah — kerugiannya sudah tercatat saat retur.';
}
/** Antrean karantina + pilihan tindakan yang boleh (dengan alasan bila tidak), plus riwayat keputusan terakhir. */
export function daftarKarantina(w, o) {
  const antre = ambilKarantina().filter((k) => (k.statusTindakan || 'belum_diputuskan') === 'belum_diputuskan').map((k) => { const r = kqRetur(k.id); const st = kqStok(k);
    const opname = r ? (k.jenisAsal !== 'kemasan' ? ambilPenyesuaianStok().filter((x) => x.merk === k.merkSumber && !x.dariRework && kqSesudah(r)(x)) : ambilPenyesuaianKemasan().filter((x) => kunciKemasan(x.namaProduk, x.ukuranKemasan) === kunciKemasan(k.namaProduk, k.ukuranKemasan) && kqSesudah(r)(x))) : [];
    return { id: String(k.id), nama: kqNama(k), kg: k.totalKg || 0, jumlah: kqJumlah(k, r), satuan: k.jenisAsal === 'kemasan' ? 'unit' : 'kg', tanggal: k.tanggal || '', catatan: k.catatan || '', jenisAsal: k.jenisAsal || 'karung', asalRetur: !!k.asalRetur, returUtuh: !!(r && r.kondisi === 'utuh'), stokDikenal: !!st,
      opnameSesudah: opname.map((x) => (x.tanggal || '') + (x.jam ? ' ' + x.jam : '')), dibuka: kqDibuka(k), tujuan: kqDibuka(k) ? calonBahan().map((c) => ({ merk: c.merk, sisaKg: c.sisaKg })) : [],
      pilihan: TINDAKAN_KARANTINA.map(([t, label]) => { const sebab = kqPeriksa(k, t, w); return { tindakan: t, label: t === 'dirework' && kqDibuka(k) ? 'Perbaiki di Adukan → jadi kemasan utuh lagi' : label, bisa: !sebab, sebab, akibat: sebab ? '' : kqAkibat(k, t, o) }; }) }; })
    .sort((a, b) => a.tanggal.localeCompare(b.tanggal));
  return { antre, totalKg: antre.reduce((a, x) => a + x.kg, 0), riwayat: riwayatKarantina(8) };
}
export function riwayatKarantina(n) {
  return ambilKarantina().filter((k) => k.statusTindakan && k.statusTindakan !== 'belum_diputuskan').sort((a, b) => String(b.tanggalKeputusan || '').localeCompare(String(a.tanggalKeputusan || '')) || (Number(b.id) || 0) - (Number(a.id) || 0)).slice(0, n || 8)
    .map((k) => ({ id: String(k.id), nama: kqNama(k), kg: k.totalKg || 0, tanggal: k.tanggal || '', tanggalKeputusan: k.tanggalKeputusan || '', tindakan: k.statusTindakan, label: k.statusTindakan === 'dirework' && k.merkTujuan ? 'masuk adukan → ' + k.merkTujuan : LABEL_TINDAKAN[k.statusTindakan] || k.statusTindakan, catatan: k.catatanKeputusan || '' }));   // owner 19 Des 2026: kemasan dibuka
}
/**
 * owner 19 Des 2026 ("buatkan semudah mungkin"): kemasan yang SUDAH DIBUKA diperbaiki di Adukan — draf terisi: bahan = karung pilihan owner sebanyak kemasan utuh
 * (kg kemasan yang dibuka ikut lewat buku karung itu), hasil = kemasan itu lagi (kantong terakhirnya). TIDAK menulis apa pun; dokumennya lahir bersama adukan.
 */
export function drafPerbaikiKarantina(id, tujuan, w) {
  const k = ambilKarantina().find((x) => String(x.id) === String(id)) || null;
  if (!k || !kqDibuka(k)) return { tolak: 'Perbaiki di Adukan hanya untuk kemasan yang sudah dibuka dari karantina' };
  const sebab = kqPeriksa(k, 'dirework', w); if (sebab) return { tolak: sebab };
  const merk = String(tujuan || '').trim(); const C = calonBahan().find((c) => c.merk === merk);
  if (!merk) return { tolak: 'Pilih dulu karung untuk tambahannya — ' + kqNama(k) + ' ' + String(k.totalKg || 0).replace('.', ',') + ' kg dilengkapi dari sana' };
  if (!C) return { tolak: merk + ' tidak ada di buku karung yang bisa jadi bahan Adukan' };
  const u = Number(k.ukuranKemasan) || 0; const kg = Number(k.totalKg) || 0; const n = Math.max(1, Math.ceil(kg / u - 1e-9)); const butuh = Math.round(n * u * 1000) / 1000;
  // kantong hasil = aturan draf belah: gabungan lama yang sudah habis tidak diisikan (layar Adukan tidak menawarkannya)
  const kt = kantongHasilTerakhir(k.namaProduk, u);
  const ktHabis = kt.ada && kantongLama(kt.jenis) && !(((hitungStokBahanKemasan()[kt.jenis] || {}).sisaPcs || 0) > 0);
  const jenis = kt.ada && !ktHabis ? kt.jenis : '';
  const draf = { tanggal: w.tanggal, bahan: [{ merk, kg: String(butuh).replace('.', ',') }], bahanKemasan: [], hasil: [{ nama: k.namaProduk, ukuran: String(u), unit: String(n), kantongJenis: jenis, kantongJumlah: jenis ? String(n) : '' }], upah: '',
    perbaiki: { karantinaId: String(k.id), merk, kg, nama: kqNama(k) } };
  const tambah = Math.round((butuh - kg) * 1000) / 1000;
  return { draf, kabar: 'Perbaiki ' + kqNama(k) + ': ' + String(kg).replace('.', ',') + ' kg (kemasan dibuka) + ' + String(tambah).replace('.', ',') + ' kg dari ' + merk + ' → ' + kqNama(k) + ' × ' + n + (jenis ? ', ' + (kt.label || 'kantong') + ' × ' + n : ', pilih kantongnya') + '. Belum tersimpan — periksa, lalu SIMPAN ADUKAN.' };
}
/** Saat SIMPAN ADUKAN: kartu dibaca ULANG (masih menunggu, belum pernah diperbaiki) → [penyesuaian buku karung, status kartu]. */
export function dokumenPerbaiki(p, tanggal, w) {
  const k = ambilKarantina().find((x) => String(x.id) === String(p && p.karantinaId)) || null;
  if (!k || !kqDibuka(k)) return { tolak: 'Kartu karantina perbaikan ini tidak ada lagi — batal perbaikan' };
  const sebab = kqPeriksa(k, 'dirework', w); if (sebab) return { tolak: sebab };
  if (!calonBahan().some((c) => c.merk === p.merk)) return { tolak: p.merk + ' tidak ada di buku karung yang bisa jadi bahan Adukan' };
  const status = { koleksi: 'karantina', data: Object.assign({}, k, { statusTindakan: 'dirework', tanggalKeputusan: tanggal, merkTujuan: p.merk, catatanKeputusan: 'diperbaiki di Adukan' }) };
  return { dokumen: [{ koleksi: 'penyesuaianStok', data: penyesuaianPerbaiki(Object.assign({}, p, { kg: Number(k.totalKg) || 0 }), w.idUnik(), { tanggal, jam: w.jam }) }, status] };
}
/** Susun dokumen keputusan. alasan wajib untuk layak jual; yakin = tindakan yang sudah dijawab "ya" (buang / balik / layak jual saat ada opname sesudah retur). */
export function susunPutusKarantina(id, tindakan, alasan, w, yakin, tujuan) {
  const k = ambilKarantina().find((x) => String(x.id) === String(id)) || null;
  const sebab = kqPeriksa(k, tindakan, w); if (sebab) return { tolak: sebab };
  const nama = kqNama(k); const status = { koleksi: 'karantina', data: Object.assign({}, k, { statusTindakan: tindakan, tanggalKeputusan: w.tanggal }) };
  if (tindakan === 'layak_jual') {
    const r = kqRetur(k.id);
    if (r.kondisi === 'utuh') { status.data.catatanKeputusan = 'kartu menyusul sesudah koreksi'; return { dokumen: [status], patch: { kabar: 'Kartu ' + nama + ' ditutup "ternyata layak jual" — returnya SUDAH tercatat kembali ke stok, stok tidak bertambah lagi.', kabarAwas: false } }; }
    if (kqKosong(alasan)) return { tolak: 'Koreksi layak jual butuh alasan (wajib) — supaya jejaknya bisa dibaca nanti' };
    const opname = k.jenisAsal !== 'kemasan' ? ambilPenyesuaianStok().filter((x) => x.merk === k.merkSumber && !x.dariRework && kqSesudah(r)(x)) : ambilPenyesuaianKemasan().filter((x) => kunciKemasan(x.namaProduk, x.ukuranKemasan) === kunciKemasan(k.namaProduk, k.ukuranKemasan) && kqSesudah(r)(x));
    if (opname.length && yakin !== 'layak_jual') return { tolak: 'Sesudah retur ini ada COCOKKAN ' + nama + ' (' + opname.map((x) => (x.tanggal || '') + (x.jam ? ' ' + x.jam : '')).join(', ') + '). Kalau hitungan itu MENIMBANG barang retur ini, stok & labanya sudah naik lewat cocokkan — koreksi ini menaikkannya dua kali. Ketuk sekali lagi hanya kalau barang ini disimpan terpisah dan tidak ikut dihitung', perluYakin: 'layak_jual' };
    const dokR = { koleksi: 'retur', data: capModalKembali(Object.assign({}, r, { kondisi: 'utuh', koreksiKondisi: { dari: r.kondisi || null, pada: w.kini, alasan: String(alasan).trim(), oleh: 'Owner' } })) };
    status.data.catatanKeputusan = String(alasan).trim();
    return { dokumen: [dokR, status], patch: { kabar: 'Dikoreksi layak jual: ' + kqAkibat(k, 'layak_jual') + ' (' + String(alasan).trim() + ')', kabarAwas: false } };
  }
  if (tindakan === 'dirework' && kqDibuka(k)) {   // owner 19 Des 2026: kemasan dibuka → kg-nya ke buku karung pilihan owner (bahan Adukan), seragam dengan rework karung
    const merk = String(tujuan || '').trim(); const C = calonBahan().find((c) => c.merk === merk);
    if (!merk) return { tolak: 'Pilih dulu buku karung tujuannya — ' + nama + ' ' + String(k.totalKg || 0).replace('.', ',') + ' kg masuk ke sana sebagai bahan Adukan' };
    if (!C) return { tolak: merk + ' tidak ada di buku karung yang bisa jadi bahan Adukan' };
    const kg = Number(k.totalKg) || 0;
    status.data.merkTujuan = merk; if (!kqKosong(alasan)) status.data.catatanKeputusan = String(alasan).trim();
    return { dokumen: [{ koleksi: 'penyesuaianStok', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, merk, kgSistem: null, kgFisik: null, selisihKg: kg,
      alasan: 'Masuk adukan dari karantina: ' + nama + ' kemasan dibuka (' + kqJejak(k.id), nilaiRp: 0, hppPerKgSaatOpname: 0, dariRework: true, dariKemasanDibuka: true } }, status],
      patch: { kabar: nama + ' ' + String(kg).replace('.', ',') + ' kg masuk buku karung ' + merk + ' — pakai sebagai bahan di Adukan untuk diperbaiki. Kartu karantina ditutup.', kabarAwas: false } };
  }
  if (tindakan === 'dirework') {
    const dokumen = [];
    if (k.jenisAsal === 'kemasan') { const kKem = kunciKemasan(k.namaProduk, k.ukuranKemasan); const hpp = (hitungStokKemasan()[kKem] || {}).hppRataRataPerUnit || 0;
      dokumen.push({ koleksi: 'produksiKemasan', data: { id: w.idUnik(), tanggal: w.tanggal, merkSumber: null, kgDipakai: 0, namaProduk: k.namaProduk, ukuranKemasan: k.ukuranKemasan, jumlahUnit: Math.round((k.totalKg || 0) / Number(k.ukuranKemasan)), biayaKemasan: 0, upahRepacking: 0, hppSumberPerKgDipakai: 0, hppPerUnit: hpp, catatan: 'Hasil rework dari karantina (retur id ' + k.id + ')' } }); }
    else dokumen.push({ koleksi: 'penyesuaianStok', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, merk: k.merkSumber, kgSistem: null, kgFisik: null, selisihKg: k.totalKg || 0, alasan: 'Rework dari karantina (retur id ' + k.id + ')', nilaiRp: 0, hppPerKgSaatOpname: 0, dariRework: true } });
    if (!kqKosong(alasan)) status.data.catatanKeputusan = String(alasan).trim();
    dokumen.push(status);   // barangnya dulu, statusnya belakangan — satu writeBatch, tidak ada yang tertinggal separuh
    return { dokumen, patch: { kabar: 'Rework tercatat: ' + kqAkibat(k, 'dirework') + '. Kartu karantina ditutup.', kabarAwas: false } };
  }
  if (yakin !== tindakan) return { tolak: (tindakan === 'dibuang' ? 'Buang ' + nama + '? ' : 'Balik ' + nama + ' ke pemasok? ') + kqAkibat(k, tindakan) + ' Ketuk sekali lagi', perluYakin: tindakan };
  if (!kqKosong(alasan)) status.data.catatanKeputusan = String(alasan).trim();
  return { dokumen: [status], patch: { kabar: nama + ' ' + (tindakan === 'dibuang' ? 'dibuang' : 'dikembalikan ke pemasok') + ' — antrean karantina berkurang satu; laba & kas tidak berubah (kerugiannya sudah tercatat saat retur).', kabarAwas: false } };
}
