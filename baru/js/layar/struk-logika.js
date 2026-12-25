// STRUK (JS3-A + JS3-C, dikunci owner 18 Sep 2026) — logika tanpa DOM. Struk hanya MENYUSUN nota yang sudah tersimpan: tidak ada
// angka baru. Satu penyusun untuk kertas 58/80 mm dan WhatsApp (dua wujud, satu isi). Kop, kalimat kaki, lebar kertas, yang
// disertakan, dan aturan otomatis (cetak / WA sesudah nota tersimpan, per cara bayar & per pelanggan) = setelan owner di
// aturanToko/struk. Kirim WA = wa.me TANPA nomor (WhatsApp yang bertanya ke siapa) — nomor pembeli tidak disimpan, sama dengan
// sistem lama (kirimStrukTrx). Tiap struk yang keluar dicatat di koleksi baru `strukKeluar`.
// Yang dicetak = teks yang sama lewat dialog cetak perangkat (printer struk tertanam baru ada di tablet karyawan, belum dibangun).
import { ambilPenjualanSemua, ambilRetur, ambilStrukKeluar, ambilPiutangMutasi, cacheMentah, tolakKunci } from '../data/toko.js';
import { hitungPiutang } from '../mesin/beku.js';
// paket 8 Des (owner 5 Des 2026): + label buku kantong & bonusBaris — bonus bebas & kantong literan pilihan kasir di struk & Riwayat
import { kunciPelanggan, bakuCaraBayar, formatTanggal, isoKeTanggal, penjualanMasihBerlaku, LABEL_BAHAN_KEMASAN, LABEL_BAHAN_LITERAN } from '../mesin/pembantu.js';
import { kbLabel } from './karung-bekas-logika.js';
import { RP, DESIMAL, hariIniIso, LEBIH_AMBANG, pecahLebih, bonusBaris } from '../inti/format.js';
// B2 (owner 17 Nov 2026): alamat pembeli di faktur dibaca dari kartu pelanggan
import { fkKartu } from './faktur-logika.js';
// B3 (owner 18 Nov 2026): ongkir antar = baris struk sendiri (kolom ongkirAntar menempel di satu baris nota), surat jalan & bayar di tempat
import { ajOngkirNota, ajPelunasan, ajUntukNota, ajGarisCetak } from './antar-logika.js';
// owner 26 Nov 2026 (QR satu pintu): nomor WhatsApp toko di setelan struk dibakukan sekali di sini, dipakai QR struk & surat jalan
import { tkWaNomor } from './tanda-kenal-logika.js';
// owner 26 Nov 2026: cap langganan di struk
import { capHitung, capTeks } from './cap-logika.js';
// owner 26 Nov 2026: karcis ambil nanti — barang titipan nota ini di struknya
import { abBarisStruk } from './ambil-logika.js';
// B2 (owner 8 Des 2026): struk menyebut nama TAMPIL pembeli (kunci tetap nama tercatat)
import { ntTampil } from './nama-tampil-logika.js';

export const ST_HARI = ['Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'];
export const ST_KOLOM = { 58: 30, 80: 42 };
export const ST_OTO_CETAK = [['tidak', 'tidak'], ['tunai', 'tunai saja'], ['semua', 'semua nota']];
export const ST_OTO_WA = [['tidak', 'tidak'], ['bon', 'bon saja'], ['semua', 'semua nota']];
export const ST_OTO_BUKTI = [['ya', 'cetak sendiri'], ['tidak', 'tidak']];   // owner 25 Des 2026: bukti bayar BON sesudah pembayaran dicatat (bawaan 'ya' = seperti sebelum ada setelannya)
export const ST_PILIHAN_ORANG = [['ikut', 'ikut aturan'], ['wa', 'selalu WA'], ['cetak', 'selalu cetak'], ['tidak', 'tidak perlu']];
export const ST_SERTAKAN = [['logo', 'logo toko'], ['rincian', 'rincian barang'], ['bon', 'sisa bon'], ['kaki', 'kalimat kaki'], ['pelayan', 'siapa yang melayani']];   // owner 17 Nov (butir 3): + logo
// bawaan: aturan otomatis MATI dua-duanya (printer tertanam belum ada; WA yang dibuka sendiri sering ditahan peramban HP)
// kop.wa (owner 26 Nov 2026, QR satu pintu): nomor WhatsApp toko untuk QR struk — kosong = QR berisi kunci nota saja (seperti dulu); tidak dicetak sebagai tulisan
export const ST_ATUR_BAWAAN = { kop: { nama: 'Toko Beras M.IQBAL', alamat: '', telp: '', wa: '' }, kaki: 'Terima kasih 🙏', kertas: 58,
  sertakan: { logo: true, rincian: true, bon: true, kaki: true, pelayan: true }, oto: { cetak: 'tidak', wa: 'tidak', bukti: 'ya' }, perOrang: {} };

const salin = (o) => JSON.parse(JSON.stringify(o));
/** Setelan struk: bawaan ditimpa yang tersimpan (aturanToko/struk). */
export function stAtur() {
  const B = salin(ST_ATUR_BAWAAN); const d = cacheMentah('aturan').find((x) => String(x.id) === 'struk'); if (!d) return B;
  if (d.kop) Object.keys(B.kop).forEach((k) => { if (d.kop[k] !== undefined && d.kop[k] !== null) B.kop[k] = String(d.kop[k]); });
  if (d.kaki !== undefined && d.kaki !== null) B.kaki = String(d.kaki);
  if (ST_KOLOM[d.kertas]) B.kertas = Number(d.kertas);
  if (d.sertakan) Object.keys(B.sertakan).forEach((k) => { if (typeof d.sertakan[k] === 'boolean') B.sertakan[k] = d.sertakan[k]; });
  if (d.oto) { if (ST_OTO_CETAK.some((x) => x[0] === d.oto.cetak)) B.oto.cetak = d.oto.cetak; if (ST_OTO_WA.some((x) => x[0] === d.oto.wa)) B.oto.wa = d.oto.wa; if (ST_OTO_BUKTI.some((x) => x[0] === d.oto.bukti)) B.oto.bukti = d.oto.bukti; }
  if (d.perOrang) Object.keys(d.perOrang).forEach((k) => { if (ST_PILIHAN_ORANG.some((x) => x[0] === d.perOrang[k]) && d.perOrang[k] !== 'ikut') B.perOrang[k] = d.perOrang[k]; });
  return B;
}
/** Simpan setelan struk (isi = bentuk stAtur). Ditolak: nama kop kosong, kertas bukan 58/80, pilihan aturan yang tidak dikenal. */
export function susunAturStruk(isi, w) {
  const a = isi || {}; const kop = a.kop || {};
  const nama = String(kop.nama || '').trim(); if (!nama) return { tolak: 'Nama toko di kop tidak boleh kosong' };
  const kertas = Number(a.kertas); if (!ST_KOLOM[kertas]) return { tolak: 'Lebar kertas hanya 58 atau 80 mm' };
  const oto = a.oto || {};
  if (!ST_OTO_CETAK.some((x) => x[0] === oto.cetak)) return { tolak: 'Pilihan cetak otomatis tidak dikenal' };
  if (!ST_OTO_WA.some((x) => x[0] === oto.wa)) return { tolak: 'Pilihan WhatsApp otomatis tidak dikenal' };
  const bukti = oto.bukti === undefined ? stAtur().oto.bukti : oto.bukti;   // pemanggil yang tidak menyebutnya tidak mengubah pilihan owner
  if (!ST_OTO_BUKTI.some((x) => x[0] === bukti)) return { tolak: 'Pilihan bukti bayar bon otomatis tidak dikenal' };
  const perOrang = {}; Object.keys(a.perOrang || {}).forEach((k) => { const v = a.perOrang[k]; if (ST_PILIHAN_ORANG.some((x) => x[0] === v) && v !== 'ikut' && kunciPelanggan(k)) perOrang[kunciPelanggan(k)] = v; });
  const sertakan = {}; Object.keys(ST_ATUR_BAWAAN.sertakan).forEach((k) => { sertakan[k] = a.sertakan && typeof a.sertakan[k] === 'boolean' ? a.sertakan[k] : ST_ATUR_BAWAAN.sertakan[k]; });
  // nomor WA toko disimpan dalam bentuk wa.me (62…) supaya QR, tablet, dan layar membaca angka yang sama; salah ketik ditolak, bukan disimpan diam-diam
  const waKetik = String(kop.wa || '').trim(); const wa = waKetik ? tkWaNomor(waKetik) : '';
  if (waKetik && !wa) return { tolak: 'Nomor WhatsApp toko "' + waKetik.slice(0, 20) + '" tidak dikenali — tulis seperti 0858… atau 62858…, atau kosongkan' };
  const data = { id: 'struk', tanggal: w.tanggal, jam: w.jam, kop: { nama: nama.slice(0, 40), alamat: String(kop.alamat || '').trim().slice(0, 80), telp: String(kop.telp || '').trim().slice(0, 30), wa },
    kaki: String(a.kaki || '').trim().slice(0, 80), kertas, sertakan, oto: { cetak: oto.cetak, wa: oto.wa, bukti }, perOrang };
  return { dokumen: [{ koleksi: 'aturanToko', data }], patch: { lembar: 'struk', aturStruk: null, kabar: 'Setelan struk tersimpan — kop, kertas ' + kertas + ' mm, cetak otomatis: ' + oto.cetak + ', WhatsApp otomatis: ' + oto.wa + ', bukti bayar bon otomatis: ' + bukti, kabarAwas: false } };
}

// ---------- nota ----------
/** Jumlah & satuan satu baris (jumlahTrx sistem lama + jenis baru: wadah = lembar). null = tidak berjumlah.
 *  JLC-3: kemasan = yang DIBAYAR. jumlahUnit sudah termasuk unit bonus (stok & modal ikut bonus, uang tidak), jadi bonus dikurangkan di sini —
 *  kalau tidak, struk tercetak "4 kemasan × 54.000" untuk 3 dibayar @72.000 + 1 bonus (angka contoh), padahal bonusnya sudah punya baris sendiri. */
export function jumlahBaris(p) {
  // owner 15 Des 2026 (Catatan sistem): kata "kemasan" dihapus dari struk — beras berkemasan dihitung per KARUNG di semua ukuran
  if (p.jenis === 'kemasan') return { nilai: Math.max(0, (p.jumlahUnit || 0) - (p.bonusUnit || 0)), satuan: 'karung' };
  if (p.jenis === 'karung') return { nilai: p.jumlahKarung || 0, satuan: 'karung' };
  if (p.jenis === 'literan') return { nilai: p.jumlahLiter || 0, satuan: 'L' };
  if (p.jenis === 'repacking') return { nilai: p.totalKg || 0, satuan: 'kg' };
  if (p.jenis === 'wadah') return { nilai: p.jumlahUnit || 0, satuan: 'lembar' };
  return null;
}
/** putaran 27: baris internal satu takaran wadah (takaranId sama) digabung jadi satu baris tampil — liter, kg, dan rupiah dijumlah. */
export function gabungTakaran(baris) {
  const out = []; const peta = {};
  (baris || []).forEach((p) => { if (!p.takaranId) { out.push(p); return; } const k = String(p.takaranId); const g = peta[k];
    if (!g) { peta[k] = Object.assign({}, p); out.push(peta[k]); return; }
    // paket 8 Des: bonus liter & nilai bonusnya dibagi per merek asal juga (pecahItemsWadah) — ikut dijumlah
    ['jumlahLiter', 'totalKg', 'hargaTotal', 'hppTotalSaatJual', 'potonganTransaksi', 'pembulatan', 'nilaiBarangPengganti', 'bonusLiter', 'bonusNilai'].forEach((f) => { if (p[f] !== undefined || g[f] !== undefined) g[f] = Math.round(((g[f] || 0) + (p[f] || 0)) * 1000) / 1000; });
    // 39b no. 14 tinjauan T3: tanda "jual dulu, tandai" kini hanya di pecahan merek yang kurang — yang digabung ikut membawanya (dulu cuma atribut baris pertama)
    if (p.perluCocokkan) { g.perluCocokkan = true; g.selisihKg = Math.round(((Number(g.selisihKg) || 0) + (Number(p.selisihKg) || 0)) * 100) / 100; } });
  return out;
}
// B4 (owner 8 Des 2026): kemasan hasil adukan 50 & 25 kg ditulis "karung" di struk — "Kembang karung 25 kg". Owner 15 Des 2026 (Catatan sistem: "Setiap ukuran
// di kertas struk hapus catatan kemasan … sesuaikan bahasanya karena ini jualan beras"): SEMUA ukuran — "Lele Special karung 10 kg · 2 karung × 72.000"
// (karung beras memang dibuat 5 / 10 / 20 / 25 / 50 kg; "bal" bukan satuan beras yang baku). Jumlahnya "karung" juga (jumlahBaris), bonusnya "+1 karung bonus".
/** B4 betulkan: teks CARI satu baris = nama struk + bentuk lama kemasan ("Kembang 25 kg") — ketikan cara lama ("kembang 25") tetap menemukan notanya. */
export function namaBarisCari(p) {
  const n = namaBaris(p);
  return p.jenis === 'kemasan' && Number(p.ukuranKemasan) > 0 ? n + ' ' + (p.namaProduk || p.merkSumber || 'Penjualan') + ' ' + String(p.ukuranKemasan).replace('.', ',') + ' kg' : n;
}
/** paket 8 Des: nama kantong dari label buku mesin beku — bentuk SAMA dengan layar Jual (wadah-jual-logika daftarJenisWadah, dijaga uji_kantong_bonus_bebas.py)
 *  tanpa mengimpor modul wadah: "Kantong Kembang 10 kg", "Paper bag 5 liter", "Karung bekas". */
export function stNamaKantong(jenis) {
  // owner 15 Des 2026: karung bekas campur & per merek & ukuran — nama yang sama dengan rak Jual (karung-bekas-logika kbLabel)
  const j = String(jenis || ''); if (/^karungbekas(_|$)/.test(j)) return kbLabel(j); if (LABEL_BAHAN_LITERAN[j]) return LABEL_BAHAN_LITERAN[j];
  const m = /^(\d+)kg_/.exec(j); const lb = LABEL_BAHAN_KEMASAN[j]; if (!m || !lb) return j || 'kantong';
  const merk = String(lb).replace(/^\d+\s*kg\s*—\s*/, '').replace(/\s*\(gabungan lama\)$/, '');
  return 'Kantong ' + merk + ' ' + Number(m[1]) + ' kg' + (/\(gabungan lama\)$/.test(String(lb)) ? ' (gabungan lama)' : '');
}
/** paket 8 Des: bonus satu baris nota → null | { bayar (jumlah yang dibayar), teks "+2 L bonus (gratis)" } — kemasan "+1 bonus (gratis)" seperti dulu, karung "+1 karung …". */
export function stBonus(p) {
  if (!p || ['kemasan', 'literan', 'karung'].indexOf(p.jenis) < 0) return null; const B = bonusBaris(p); if (!(B.bonus > 0)) return null;
  const n = p.jenis === 'kemasan' ? Number(p.bonusUnit) : p.jenis === 'literan' ? Number(p.bonusLiter) : Number(p.bonusKarung) > 0 ? Number(p.bonusKarung) : Number(p.bonusLiter);
  const sat = p.jenis === 'kemasan' || (p.jenis === 'karung' && Number(p.bonusKarung) > 0) ? ' karung' : ' L';   // owner 15 Des: kemasan juga "+1 karung bonus"
  return { bayar: B.bayar, teks: '+' + String(Math.round(n * 1000) / 1000).replace('.', ',') + sat + ' bonus (gratis)' };
}
/** paket 8 Des: kantong literan GRATIS yang DIPILIH kasir → "Kantong Kembang 10 kg (gratis)" / "… × 2 (gratis)"; '' bila kantong otomatis (aturan lama, struk tidak berubah).
 *  Paket 9 Des (owner 9 Des 2026): kalimat yang sama untuk kantong toko liter BONUS baris karung (selalu dipilih kasir — bawaan karung tanpa kantong). */
export function stKantongTeks(p) {
  if (!p || (p.jenis !== 'literan' && p.jenis !== 'karung') || !p.kantongDipilih || !p.kemasanLiteran) return '';
  const n = Number(p.jumlahKemasanLiteranDipakai) || 1; return stNamaKantong(p.kemasanLiteran) + (n > 1 ? ' × ' + n : '') + ' (gratis)';
}
/** Owner 10 Des 2026: karung bekas GRATIS (baris Rp0 bertanda wadahGratis) → "Karung bekas × 3 (gratis)" — satu kalimat untuk struk & Riwayat; '' = bukan. */
export function stTeksGratis(p) { return p && p.wadahGratis ? namaBaris(p) + ' × ' + (Number(p.jumlahUnit) || 0) + ' (gratis)' : ''; }
/** Nama baris untuk struk (namaSingkatTrx sistem lama, dengan jenis baru). */
export function namaBaris(p) {
  const nama = p.namaProduk || p.merkSumber || 'Penjualan';
  if (p.jenis === 'kemasan') return nama + (Number(p.ukuranKemasan) > 0 ? ' karung ' + String(p.ukuranKemasan).replace('.', ',') + ' kg' : '');   // owner 15 Des: semua ukuran
  if (p.jenis === 'karung') return nama.replace(/ \(karung utuh\)$/, '') + ' karung ' + (p.beratKarungAcuan || 50) + ' kg';
  if (p.jenis === 'literan') return nama + ' literan';
  if (p.jenis === 'repacking') return 'Repack ' + nama;
  return nama;
}
/**
 * Susun nota dari baris-barisnya (satu nota = trxId yang sama; nota lama = grupNota; sebelum itu satu baris = satu nota).
 * JLC-1: nota SEBAGIAN (sebagian barisnya dibatalkan / dikoreksi, sisanya masih berlaku) — total, ongkir & rincian struk dari baris yang masih berlaku
 * (barisHidup; sama dengan Riwayat rwDasar), totalAsli = jumlah semua baris, nMati = banyak baris yang tidak dihitung. baris (semua baris) dan berlaku
 * (= SEMUA baris masih berlaku) tidak berubah artinya — batal nota & ganti pembeli tetap menolak nota sebagian. Kunci nota (trxId / grupNota / id) tetap dari
 * baris pertama supaya nomor nota & QR struk tidak bergeser. Nota yang seluruhnya mati: barisHidup = semua baris (struk lama "(catatan ini sudah …)").
 * totalSaatBeli = jumlah baris yang LAHIR bersama nota (tanpa koreksiDari) — total yang dibayar di meja; pengganti koreksi yang ditulis kemudian di nota
 * yang sama tidak ikut (totalAsli menjumlah baris lama + penggantinya dua-duanya).
 */
export function notaDariBaris(baris) {
  const rows = (baris || []).slice().sort((a, b) => (a.id > b.id ? 1 : a.id < b.id ? -1 : 0)); if (!rows.length) return null;
  const p = rows[0]; const berlaku = rows.filter(penjualanMasihBerlaku);
  const sebagian = berlaku.length > 0 && berlaku.length < rows.length; const pakai = sebagian ? berlaku : rows;
  const uang = rows.find((x) => (x.uangDiterima || x.kembalianUangDiterima) > 0) || null;
  return { baris: rows, barisHidup: pakai, trxId: p.trxId || null, grupNota: p.grupNota || null, id: p.id, tanggal: p.tanggal || '', jam: p.jam || '', nama: String(p.namaPelanggan || '').trim(),
    cara: bakuCaraBayar(p.caraBayar), oleh: p.oleh || '', dilayani: String((rows.find((x) => String(x.dilayaniOleh || '').trim()) || {}).dilayaniOleh || '').trim(), total: pakai.reduce((a, x) => a + (x.hargaTotal || 0), 0),
    totalAsli: rows.reduce((a, x) => a + (x.hargaTotal || 0), 0), berlaku: berlaku.length === rows.length, sebagian, nMati: sebagian ? rows.length - berlaku.length : 0,
    totalSaatBeli: rows.filter((x) => x.koreksiDari === undefined || x.koreksiDari === null).reduce((a, x) => a + (x.hargaTotal || 0), 0),
    dibatalkan: rows.some((x) => x.dibatalkan), dikoreksi: rows.some((x) => x.dikoreksiOleh && !x.dibatalkan),
    uangDiterima: uang ? (uang.uangDiterima || uang.kembalianUangDiterima || 0) : 0, kembalian: uang ? (uang.kembalian || uang.kembalianNominal || 0) : 0,
    tukarReturId: rows.map((x) => x.tukarReturId).filter(Boolean)[0] || null, kreditDibukaOwner: rows.some((x) => x.kreditDibukaOwner),
    // B2 (owner 17 Nov 2026): faktur — nomor, jatuh tempo, tempo (kolom yang sama di semua baris nota)
    noFaktur: String((rows.find((x) => x.noFaktur) || {}).noFaktur || ''), jatuhTempo: String((rows.find((x) => x.jatuhTempo) || {}).jatuhTempo || ''), tempoHari: Number((rows.find((x) => x.noFaktur) || {}).tempoHari) || 0,
    // B3: nota yang diantar — nomor surat jalan, bayar di tempat, ongkir (jumlah kolom ongkirAntar)
    noSJ: String((rows.find((x) => x.noSJ) || {}).noSJ || ''), bayarDiTempat: rows.some((x) => x.bayarDiTempat), ongkir: ajOngkirNota(pakai),
    // B4 (owner 18 Nov 2026): nota pesanan — uang muka yang dipotong (baris pertama) & nomor PO pelanggan
    uangMuka: Math.round(Number((rows.find((x) => Number(x.uangMukaPesanan) > 0) || {}).uangMukaPesanan) || 0), noPO: String((rows.find((x) => x.noPO) || {}).noPO || '') };
}
/** Nomor nota pendek di struk (owner 17 Nov): 6 angka terakhir kunci notanya (trxId → grupNota → id) — cukup untuk mencari di Riwayat (cari "…"). */
export function stNoNota(nota) { return String((nota && (nota.trxId || nota.grupNota || nota.id)) || '').replace(/\D/g, '').slice(-6); }
/** Nama yang melayani nota: dilayaniOleh (dipilih owner) → oleh (yang mencatat). '' bila oleh berbentuk "(darurat tanpa nama)" — bukan nama orang. */
export function stPelayan(nota) { const n = String((nota && (nota.dilayani || nota.oleh)) || '').trim(); return /^\(/.test(n) ? '' : n; }
// ---------- yang melayani (owner 17 Nov 2026, butir 1 & 6) ----------
// Mode owner: nota yang dicatat owner sering DILAYANI karyawan (owner mencatat, karyawan menimbang & menyerahkan). Struk dulu selalu menulis
// "Dilayani <yang mencatat>". Kini tiap baris nota boleh membawa dilayaniOleh (nama orang) — dipilih saat jual atau diubah sesudahnya dari lembar Struk.
// oleh / diubahOleh (jejak siapa yang MENCATAT) tidak pernah diubah. Daftar nama datang dari pemanggil (karyawan aktif + orang di tablet) — tanpa nama di kode.
/** Ubah yang melayani satu nota: semua barisnya ditulis ulang dengan dilayaniOleh. nama '' = kembali ke yang mencatat. Bulan terkunci ditolak. */
export function susunUbahDilayani(nota, nama, w) {
  if (!nota || !nota.baris || !nota.baris.length) return { tolak: 'Nota ini tidak ditemukan di data perangkat ini' };
  const n = String(nama || '').trim().slice(0, 40); const lama = String(nota.dilayani || '').trim();
  if (n === lama) return { tolak: 'Tidak ada yang berubah — ' + (n ? n : 'yang mencatat') + ' memang yang tertulis melayani' };
  const kunci = nota.baris.map((p) => tolakKunci('penjualan', p, 'nama yang melayani di bulan itu tidak bisa diubah lagi')).find(Boolean); if (kunci) return { tolak: kunci };
  const kini = (w && w.kini) || new Date().toISOString();
  const dokumen = nota.baris.map((p) => { const d = Object.assign({}, p, { dilayaniDiubahPada: kini }); if (n) d.dilayaniOleh = n; else delete d.dilayaniOleh; return { koleksi: 'penjualan', data: d }; });
  const jadi = n || String(nota.oleh || '').trim() || 'yang mencatat';
  return { dokumen, patch: { kabar: 'Struk ' + (nota.nama ? ntTampil(nota.nama) : 'tanpa nama') + ' ' + RP(nota.total) + ' kini "Dilayani ' + jadi + '"' + (lama ? ' (tadinya ' + lama + ')' : '') + ' — catatan siapa yang mencatat tidak berubah', kabarAwas: false } };
}
/** Cari nota: kunci = { trxId } | { grupNota } | { id } — atau { returId } = struk BUKTI RETUR (owner 19 Des 2026). */
export function notaDari(kunci) {
  if (kunci && kunci.returId) return returDari(kunci.returId);
  const semua = ambilPenjualanSemua(); let rows = [];
  if (kunci && kunci.trxId) rows = semua.filter((x) => String(x.trxId) === String(kunci.trxId));
  if (!rows.length && kunci && kunci.grupNota) rows = semua.filter((x) => String(x.grupNota) === String(kunci.grupNota));
  if (!rows.length && kunci && kunci.id !== undefined && kunci.id !== null) { const p = semua.find((x) => String(x.id) === String(kunci.id)); if (p) rows = p.trxId ? semua.filter((x) => String(x.trxId) === String(p.trxId)) : p.grupNota ? semua.filter((x) => String(x.grupNota) === String(p.grupNota)) : [p]; }
  return notaDariBaris(rows);
}

// ---------- uang yang diterima di meja untuk nota bon (audit 39b no. 8) ----------
// Uang kurang saat bayar → SEMUA baris nota jadi Kredit (uangDiterima tidak ditulis) + SATU pelunasan piutang sebesar uang yang diterima
// (jual-logika susunNotaDokumen; index.html menulis bentuk yang sama). Tanpa ini struk berbunyi "BON — belum dibayar" padahal sebagian
// sudah dibayar. Sejak 30 Sep pelunasan membawa notaTrxId; yang lebih lama dicocokkan dari tanggal + jam + nama + catatan
// "Dibayar langsung saat beli — sisa RpX jadi piutang" DAN angka yang menutup (dibayar + sisa di catatan = TOTAL nota) — nota bon lain
// orang yang sama di menit yang sama tidak ikut. Calon ≠ 1 → tidak ditebak (struk tetap "belum dibayar").
export const ST_CATATAN_BAYAR_BELI = 'Dibayar langsung saat beli';
/** no. 4 B5: bagian nota Kredit ini yang dipadamkan sisa bon DI BAWAH NOL sebelum nota ditulis (mutasi mesin r: jual/saldoAwal/bayar/hapusBuku
 *  bertanggal+jam ≤ nota, tanpa baris nota ini sendiri & tanpa pembayaran saat belinya). */
export function stPakaiLebih(r, nota, bb) {
  const idNota = new Set((nota.baris || []).map((x) => String(x.id))); const idBeli = new Set([].concat(bb && bb.id !== undefined && bb.id !== null ? bb.id : []).map(String));
  const t = String(nota.tanggal || '') + ' ' + String(nota.jam || '');
  const sebelum = (r.mutasi || []).reduce((a, m) => {
    if (m.jenis === 'jual' && idNota.has(String(m.idTrx))) return a; if (m.jenis === 'bayar' && idBeli.has(String(m.idMutasi))) return a;
    if (String(m.tanggal || '') + ' ' + String(m.jam || '') > t) return a;
    return a + (m.jenis === 'jual' || m.jenis === 'saldoAwal' ? 1 : -1) * (Number(m.nominal) || 0);
  }, 0);
  return sebelum < LEBIH_AMBANG ? Math.min(-sebelum, Math.max(0, (nota.total || 0) - ((bb && bb.nominal) || 0))) : 0;
}
/** Bon LAMA yang dibayar sekalian dengan nota ini (layar Jual, owner 16 Des 2026): catatan bayar bon ber-bersamaNota = trxId nota. null = tidak ada. */
export function stBonLama(nota) {
  if (!nota || nota.trxId === undefined || nota.trxId === null || String(nota.trxId) === '') return null;
  const t = (ambilPiutangMutasi() || []).filter((m) => m && m.tipe === 'bayar' && m.bersamaNota !== undefined && m.bersamaNota !== null && String(m.bersamaNota) === String(nota.trxId));
  const n = t.reduce((a, m) => a + (Number(m.nominal) || 0), 0); return n > 0 ? { nominal: n, cara: bakuCaraBayar(t[0].caraBayar), id: t.map((m) => m.id) } : null;
}
export function bayarSaatBeli(nota) {
  if (!nota || nota.cara !== 'Kredit') return null;
  const semua = (ambilPiutangMutasi() || []).filter((m) => m && m.tipe === 'bayar');
  const ada = (v) => v !== undefined && v !== null && String(v) !== '';
  const tautan = ada(nota.trxId) ? nota.trxId : nota.grupNota;   // owner 17 Nov: rinci karcis yang sisanya jadi bon menautkan pelunasannya ke grupNota (baris rincian tak ber-trxId)
  if (ada(tautan)) {
    const t = semua.filter((m) => ada(m.notaTrxId) && String(m.notaTrxId) === String(tautan));
    if (t.length) return { nominal: t.reduce((a, m) => a + (Number(m.nominal) || 0), 0), cara: bakuCaraBayar(t[0].caraBayar), lewat: 'tautan', id: t.map((m) => m.id),
      uangDiterima: Number(t[0].uangDiterima) || 0, kembalian: Number(t[0].kembalian) || 0 };   // B4: nota pesanan ber-DP menyimpan uang diterima & kembalian di pelunasannya
  }
  const k = kunciPelanggan(nota.nama); if (!k) return null;
  const sisaCatatan = (m) => { const x = /sisa\s*Rp\s*([\d.]+)/.exec(String(m.catatan || '')); return x ? Number(x[1].replace(/\./g, '')) : null; };
  // JLC-1: catatan ditulis saat beli atas total PENUH nota — nota yang sebagian barisnya kemudian dibatalkan dicocokkan juga dengan totalAsli
  const totalBeli = [nota.total].concat(nota.sebagian && nota.totalAsli !== undefined ? [nota.totalAsli] : []);
  const calon = semua.filter((m) => !ada(m.notaTrxId) && m.tanggal === nota.tanggal && String(m.jam || '') === String(nota.jam || '') && kunciPelanggan(m.namaPelanggan) === k
    && String(m.catatan || '').indexOf(ST_CATATAN_BAYAR_BELI) === 0 && sisaCatatan(m) !== null && totalBeli.some((t) => Math.abs((Number(m.nominal) || 0) + sisaCatatan(m) - t) < 1));
  if (calon.length !== 1) return null;
  return { nominal: Number(calon[0].nominal) || 0, cara: bakuCaraBayar(calon[0].caraBayar), lewat: 'catatan', id: [calon[0].id] };
}

// ---------- penyusun ----------
/** Nilai KOTOR satu baris (sebelum potongan nota, tanpa pembulatan & upah yang melekat) — supaya baris + potongan + pembulatan menutup ke TOTAL. */
export const kotorBaris = (p) => (p.hargaTotal || 0) + (p.potonganTransaksi || 0) - (p.pembulatan || 0) - (p.upahRepack || 0) - (Math.round(Number(p.ongkirAntar) || 0));   // B3: ongkir = baris sendiri
/**
 * Susun struk. atur = stAtur(); pilih = { kertas, sertakan } menimpa setelan untuk struk ini saja; pilih.kini = tanggal struk disusun (ISO,
 *   bawaan hari ini) — tercetak di bawah "Sisa bon" karena saldo itu dihitung saat struk disusun, bukan saat nota ditulis.
 * Hasil: { garis: [{kiri, kanan, tebal, tengah}], kertas: baris teks selebar kolom, teks, wa, total, lebar }.
 */
export function susunStruk(nota, atur, pilih) {
  if (!nota) return null;
  if (nota.jenisStruk === 'retur') return susunStrukRetur(nota, atur, pilih);   // owner 19 Des 2026: struk bukti retur — pipa cetak & WA yang sama
  const A = atur || stAtur(); const kertas = pilih && ST_KOLOM[pilih.kertas] ? Number(pilih.kertas) : A.kertas;
  const S = Object.assign({}, A.sertakan, (pilih && pilih.sertakan) || {});
  const lebar = ST_KOLOM[kertas]; const g = [];
  const baris = (kiri, kanan, o) => g.push(Object.assign({ kiri: String(kiri || ''), kanan: kanan === undefined || kanan === null ? '' : String(kanan) }, o || {}));
  const garis = () => g.push({ garis: true });
  // owner 17 Nov 2026 (butir 3, struk profesional): kepala = kop · nomor nota · hari-tanggal-jam · Pembeli · Dilayani — label tertulis, semuanya baris TANPA
  // angka kanan (Pusat Dokumen hanya mengambil baris berangka dari struk ini, jadi kepala tidak ikut ke sana). Logo digambar printer/pratinjau (S.logo).
  baris(A.kop.nama.toUpperCase(), '', { tebal: true, tengah: true, jenis: 'kop' });
  if (A.kop.alamat) baris(A.kop.alamat, '', { tengah: true, jenis: 'alamat' });
  if (A.kop.telp) baris('Telp ' + A.kop.telp, '', { tengah: true, jenis: 'telp', nilai: A.kop.telp });
  garis();
  const no = stNoNota(nota); if (no) baris('Nota No. ' + no, '', { jenis: 'nota', nilai: no });
  if (nota.noFaktur) baris('Faktur No. ' + nota.noFaktur, '', { jenis: 'faktur', nilai: nota.noFaktur });   // B2 (owner 17 Nov 2026)
  const d = nota.tanggal ? isoKeTanggal(nota.tanggal) : null;
  const tglTeks = (d ? ST_HARI[d.getDay()] + ', ' : '') + formatTanggal(nota.tanggal) + (nota.jam ? ' · ' + nota.jam : '');
  baris(tglTeks, '', { jenis: 'tanggal', nilai: tglTeks });
  const namaT = nota.nama ? ntTampil(nota.nama) : '';
  baris('Pembeli: ' + (namaT || 'tanpa nama'), '', { jenis: 'pembeli', nilai: namaT || 'tanpa nama' });
  // B2: faktur menyebut alamat pembeli (kartu pelanggan) & jatuh temponya (nota bon)
  const alamatP = nota.noFaktur && nota.nama ? String((fkKartu(nota.nama) || {}).alamat || '').trim() : ''; if (alamatP) baris('Alamat: ' + alamatP, '', { jenis: 'alamatPembeli', nilai: alamatP });
  if (nota.noFaktur && nota.cara === 'Kredit' && nota.jatuhTempo) { const jtTeks = formatTanggal(nota.jatuhTempo) + ' (' + (nota.tempoHari === 0 ? 'hari itu' : nota.tempoHari + ' hari') + ')'; baris('Jatuh tempo: ' + jtTeks, '', { jenis: 'jatuhTempo', nilai: jtTeks }); }
  const pelayan = stPelayan(nota);   // owner 17 Nov: yang melayani (dilayaniOleh) menang atas yang mencatat (oleh)
  if (S.pelayan && pelayan) baris('Dilayani: ' + pelayan, '', { jenis: 'pelayan', nilai: pelayan });
  garis();
  let pot = 0, bulat = 0, upah = 0;
  const hidup = nota.barisHidup || nota.baris;   // JLC-1: nota sebagian — rincian, potongan, pembulatan & upah dari baris yang masih berlaku (menutup ke TOTAL)
  hidup.forEach((p) => { pot += p.potonganTransaksi || 0; bulat += p.pembulatan || 0; upah += p.upahRepack || 0; });
  if (S.rincian) {
    gabungTakaran(hidup).forEach((p) => {   // putaran 27: satu takaran wadah (baris internal per merek asal) = satu baris struk
      // paket 8 Des: baris berbonus — "N × harga" menyebut yang DIBAYAR (dulu jumlah fisik → harga satuan tidak bulat, struk cuma menulis jumlahnya).
      // Kemasan: jumlahBaris sudah menulis yang dibayar (JLC-3) — satu sumber per jenis, literan & karung lewat stBonus.
      const jF = jumlahBaris(p); const bonus = stBonus(p); const j = jF && bonus && p.jenis !== 'kemasan' ? { nilai: bonus.bayar, satuan: jF.satuan } : jF; const kotor = kotorBaris(p);
      if (p.penggantiRetur) { baris(namaBaris(p), '', { jenis: 'barang' }); baris('  ' + (j ? String(j.nilai).replace('.', ',') + ' ' + j.satuan + ' · ' : '') + 'pengganti retur', RP(0), { jenis: 'rinci' }); return; }
      // owner 10 Des 2026: karung bekas GRATIS — satu baris Rp0, harga katalognya tidak dicetak (pembeli tidak membayarnya)
      if (stTeksGratis(p)) { baris(stTeksGratis(p), RP(0), { jenis: 'barang' }); return; }
      const satuan = j && j.nilai > 0 ? kotor / j.nilai : null; const bulatSatuan = satuan !== null && Math.abs(satuan - Math.round(satuan)) < 0.001;
      baris(namaBaris(p), j && bulatSatuan ? '' : RP(kotor), { jenis: 'barang' });
      if (j && bulatSatuan) baris('  ' + String(j.nilai).replace('.', ',') + ' ' + j.satuan + ' × ' + RP(Math.round(satuan)).replace(/^Rp/, ''), RP(kotor), { jenis: 'rinci', jumlah: true });
      else if (j) baris('  ' + String(j.nilai).replace('.', ',') + ' ' + j.satuan, '', { jenis: 'rinci' });
      // owner 5 Des 2026: harga yang DINAIKKAN tidak disebut di struk (pembeli cukup melihat harganya); yang DITURUNKAN tetap tertulis sebagai potongan.
      // Jejak nego (negoSelisih) tetap tersimpan di nota untuk Laporan & buku nego.
      if (p.negoSelisih < 0) baris('  potongan ' + RP(Math.abs(p.negoSelisih)) + '/' + (j ? j.satuan : 'satuan'), '', { jenis: 'rinci' });
      if (p.upahRepack) baris('  upah repack', RP(p.upahRepack), { jenis: 'rinci' });
      if (bonus) baris('  ' + bonus.teks, '', { jenis: 'rinci' });
      const kt = stKantongTeks(p); if (kt) baris('  ' + kt, '', { jenis: 'rinci' });
    });
    const ongkir = Math.round(Number(nota.ongkir) || 0);
    if (pot > 0) { baris('Subtotal', RP(nota.total + pot - bulat - ongkir), { jenis: 'ringkas' }); baris('Potongan', '−' + RP(pot), { jenis: 'ringkas' }); }   // owner 17 Nov: subtotal sebelum potongan (barang + upah)
    if (ongkir > 0) baris('Ongkir antar', '+' + RP(ongkir), { jenis: 'ringkas' });   // B3: bukan jualan beras — baris sendiri
    if (bulat > 0) baris('Pembulatan Rp500', '+' + RP(bulat), { jenis: 'ringkas' });
    garis();
  }
  baris('TOTAL', RP(nota.total), { tebal: true, jenis: 'total' });
  // TUKAR: tanpa baris ini struk menyatakan pembeli membayar harga penuh (susunStrukTrx sistem lama)
  const rT = nota.tukarReturId ? ambilRetur().find((x) => String(x.id) === String(nota.tukarReturId)) : null;
  if (rT && rT.tukarModel === 'kreditBarangGabung') { const hT = rT.hitunganTukarSistem || {}; baris('Tukar: barang kembali', '−' + RP(rT.nominalRefund || 0), { jenis: 'bayar' }); if (Number(hT.dikembalikanToko) > 0) baris('DIKEMBALIKAN TOKO', RP(hT.dikembalikanToko), { tebal: true, jenis: 'bayar' }); else if (hT.dibayarPembeli !== undefined && hT.dibayarPembeli !== null) baris('DIBAYAR PEMBELI', RP(hT.dibayarPembeli), { tebal: true, jenis: 'bayar' }); }   // owner 19 Des 2026: pengganti lebih murah
  else if (rT) baris('Susulan pengganti tukar ' + formatTanggal(rT.tanggal) + ' ' + (rT.jam || ''), '', { jenis: 'catatan' });
  let sisaBon = null, sisaBonPer = null, dibayarBeli = null, sisaNota = null, lebihBayar = 0;
  // JLC-1: nota sebagian yang dibayar saat beli atas total penuhnya — sisa nota ini tidak tercetak minus (kelebihannya ada di "Sisa bon")
  const sisaDari = (x) => (nota.sebagian ? Math.max(0, x) : x);
  const bonLama = stBonLama(nota);   // owner 16 Des 2026: bon lama yang dibayar sekalian dengan nota ini
  if (nota.cara === 'Kredit') {
    // audit 39b no. 8: uang yang diterima di meja ikut tercetak; TOTAL = dibayar saat beli + sisa nota ini (menutup)
    const bb = bayarSaatBeli(nota); if (bb && bb.nominal > 0) { dibayarBeli = bb.nominal; sisaNota = sisaDari(nota.total - bb.nominal); }
    // B3: bayar di tempat — uang yang dibawa pulang pengantar (pelunasan ber-untukSJ) tercetak sendiri; TOTAL tetap menutup
    const dibayarTempat = nota.noSJ ? ajPelunasan(nota.noSJ).reduce((a, m) => a + (Number(m.nominal) || 0), 0) : 0;
    // no. 4 B5: nota Kredit yang lahir saat sisa bon orang ini DI BAWAH NOL dipadamkan mesin (FIFO) lebih dulu dari sisa itu — kepala & baris
    // menyebutnya supaya TOTAL menutup (dibayar saat beli + dipakai dari kelebihan + sisa nota ini). Nota yang lahir SEBELUM kelebihan itu tetap "belum dibayar".
    const rB = nota.nama ? hitungPiutang().find((x) => x.kunci === kunciPelanggan(nota.nama)) : null; const pakaiLebih = rB && !(Number(nota.uangMuka) > 0) ? stPakaiLebih(rB, nota, bb) : 0;   // B4: uang muka pesanan disebut sendiri, bukan kelebihan bayar
    const asalLebih = rB && pecahLebih(rB).hapus > 0.5 ? 'sisa di bawah nol' : 'kelebihan bayar';   // pendek: 58 mm = 30 kolom
    if (pakaiLebih) sisaNota = sisaDari(nota.total - (dibayarBeli || 0) - pakaiLebih);
    // B4 (owner 18 Nov 2026): nota pesanan ber-uang muka — DP tercetak sendiri (bukan "kelebihan bayar"); TOTAL = uang muka + dibayar sekarang + sisa nota ini
    const muka = Math.round(Number(nota.uangMuka) || 0);
    if (muka > 0) { sisaNota = sisaDari(nota.total - (dibayarBeli || 0) - muka);
      baris(sisaNota <= 0.5 ? 'LUNAS — uang muka + bayar sekarang' : 'BON — sebagian dibayar', '', { tebal: true, jenis: 'bon' }); if (nota.nama) baris('a.n. ' + ntTampil(nota.nama), '', { jenis: 'bon' });
      baris('Uang muka pesanan', RP(muka), { jenis: 'bayar' });
      if (dibayarBeli) baris('Dibayar sekarang' + (bb.cara && bb.cara !== 'Tunai' ? ' · ' + bb.cara : ''), RP(dibayarBeli), { jenis: 'bayar' });
      if (bb && bb.uangDiterima > 0) { baris('Uang diterima', RP(bb.uangDiterima), { jenis: 'bayar' }); if (bb.kembalian > 0) baris('Kembali', RP(bb.kembalian), { jenis: 'bayar' }); }
      if (dibayarTempat) baris('Dibayar di tempat', RP(dibayarTempat), { jenis: 'bayar' });
      baris('Sisa nota ini', RP(Math.max(0, sisaNota - dibayarTempat)), { jenis: 'bayar' });
    } else {
    baris(pakaiLebih && sisaNota <= 0.5 ? 'BON — dibayar dari ' + asalLebih : dibayarBeli || pakaiLebih ? 'BON — sebagian dibayar' : nota.bayarDiTempat ? (dibayarTempat >= nota.total - 0.5 ? 'BAYAR DI TEMPAT — lunas' : dibayarTempat ? 'BAYAR DI TEMPAT — sebagian' : 'BAYAR DI TEMPAT — belum dibayar') : 'BON — belum dibayar', '', { tebal: true, jenis: 'bon' }); if (nota.nama) baris('a.n. ' + ntTampil(nota.nama), '', { jenis: 'bon' });
    if (dibayarBeli) baris('Dibayar saat beli' + (bb.cara && bb.cara !== 'Tunai' ? ' · ' + bb.cara : ''), RP(dibayarBeli), { jenis: 'bayar' });
    if (dibayarTempat) { baris('Dibayar di tempat', RP(dibayarTempat), { jenis: 'bayar' }); if (!dibayarBeli && !pakaiLebih) baris('Sisa nota ini', RP(Math.max(0, nota.total - dibayarTempat)), { jenis: 'bayar' }); }
    if (pakaiLebih) baris('Dari ' + asalLebih, RP(pakaiLebih), { jenis: 'bayar' });
    if (dibayarBeli || pakaiLebih) baris('Sisa nota ini', RP(sisaNota), { jenis: 'bayar' });
    }
    // "Sisa bon" = saldo SEMUA bon orang ini saat struk DISUSUN (bukan saat nota ditulis) — tanggalnya ikut tercetak supaya struk yang dicetak
    // ulang kemudian tidak berbunyi "belum dibayar" + "Sisa bon Rp0" tanpa keterangan
    // sisaBonPer menempel di baris angkanya: Pusat Dokumen (laporan-logika dokumenKecil 'nota') hanya memakai baris yang berangka, jadi tanggal
    // saldo ikut ke label barisnya di sana (tinjauan 30 Sep: tanpa ini cetak ulang lewat Dokumen kehilangan tanggalnya)
    if (bonLama) baris('Bayar bon lama' + (bonLama.cara !== 'Tunai' ? ' · ' + bonLama.cara : ''), RP(bonLama.nominal), { jenis: 'bayar' });   // owner 16 Des 2026: dibayar sekalian nota ini
    if (S.bon && nota.nama) { const r = hitungPiutang().find((x) => x.kunci === kunciPelanggan(nota.nama)); sisaBon = r ? Math.max(0, r.sisa) : 0; sisaBonPer = (pilih && pilih.kini) || hariIniIso();
      // no. 4: saldo NEGATIF (pembayaran melebihi bon) dulu tercetak "Sisa bon Rp0" — kini disebut kelebihan bayar; sisaBon tetap 0 (tidak ada bon).
      // B1: yang dicetak untuk pembeli hanya bagian UANG (bayar melebihi semua bon); hapus buku yang ternyata dibayar bukan uangnya → "Sisa bon Rp0".
      lebihBayar = pecahLebih(r).uang > 0.5 ? pecahLebih(r).uang : 0; baris((lebihBayar ? 'Kelebihan bayar ' : 'Sisa bon ') + ntTampil(nota.nama), RP(lebihBayar || sisaBon), { sisaBonPer, jenis: 'bayar' }); baris('  per ' + formatTanggal(sisaBonPer), '', { jenis: 'catatan' }); }
  } else {
    baris('Bayar: ' + nota.cara, '', { jenis: 'bayar' });
    // JLC-1 betulkan: uang diterima & kembalian nota sebagian dihitung atas total SAAT BELI, bukan TOTAL baris yang masih berlaku. Bila uang diterima − kembali
    // tidak sama dengan TOTAL, total saat beli tercetak di atasnya supaya struk tetap menutup (tanpa ini terbaca seolah toko masih berutang kembalian).
    const dibayarMeja = nota.uangDiterima - (nota.kembalian || 0);
    if (nota.sebagian && nota.uangDiterima > 0 && Math.abs(dibayarMeja - nota.total) >= 1 && nota.totalSaatBeli > 0 && Math.abs(nota.totalSaatBeli - nota.total) >= 1) baris('Total saat beli', RP(nota.totalSaatBeli), { jenis: 'bayar' });
    // owner 16 Des 2026 (bon lama dibayar sekalian): belanja + bon lama = TERIMA; uang yang diterima di meja mencakup keduanya (nota hanya menyimpan bagian
    // belanjanya, kembaliannya sama); sisa bon orang itu saat struk disusun ikut tercetak
    if (bonLama) { baris('Bayar bon lama' + (bonLama.cara !== nota.cara ? ' · ' + bonLama.cara : ''), RP(bonLama.nominal), { jenis: 'bayar' }); if (!nota.sebagian && nota.berlaku) baris('TERIMA', RP(nota.total + bonLama.nominal), { tebal: true, jenis: 'bayar' }); }
    if (nota.uangDiterima > 0) { baris('Uang diterima', RP(nota.uangDiterima + (bonLama ? bonLama.nominal : 0)), { jenis: 'bayar' }); if (nota.kembalian > 0) baris('Kembali', RP(nota.kembalian), { jenis: 'bayar' }); }
    if (bonLama && S.bon && nota.nama) { const r = hitungPiutang().find((x) => x.kunci === kunciPelanggan(nota.nama)); sisaBon = r ? Math.max(0, r.sisa) : 0; sisaBonPer = (pilih && pilih.kini) || hariIniIso();
      baris('Sisa bon ' + ntTampil(nota.nama), RP(sisaBon), { sisaBonPer, jenis: 'bayar' }); baris('  per ' + formatTanggal(sisaBonPer), '', { jenis: 'catatan' }); }
  }
  // owner 26 Nov 2026 (cap langganan, cap-logika.js): cap pembeli bernama SAAT struk disusun (seperti sisa bon) — hanya bila owner sudah memulai cap
  if (nota.nama && (nota.berlaku || nota.sebagian)) { const C = capHitung(nota.nama); if (C) baris(capTeks(C), '', { jenis: 'catatan' }); }
  // owner 26 Nov 2026 (karcis ambil nanti): barang yang masih dititip SAAT struk disusun — struk ini = karcis ambilnya
  if ((nota.berlaku || nota.sebagian) && nota.trxId) abBarisStruk(nota.trxId).forEach((t, i) => baris(t, '', { jenis: 'bon', tebal: i === 0 }));   // karcis: tebal di bawah TOTAL, bukan catatan miring
  // B3: nota yang diantar — nomor surat jalan & alamat antarnya (baris catatan, tanpa angka)
  if (nota.noSJ) { const sjN = ajUntukNota(nota.trxId)[0]; baris('Diantar · surat jalan ' + nota.noSJ + (sjN && sjN.alamat ? ' · ' + sjN.alamat : ''), '', { jenis: 'catatan' }); }
  // B4: nomor PO dari pelanggan (instansi / catering) — baris catatan supaya semua gaya struk (teks & Sertifikat) menampilkannya
  if (nota.noPO) baris('No. PO pelanggan: ' + nota.noPO, '', { jenis: 'catatan' });
  // JLC-1: nota sebagian = tetap berlaku untuk baris yang hidup; yang mati disebut tidak dihitung (dulu "(catatan ini sudah dikoreksi)" + TOTAL semua baris)
  if (nota.sebagian) baris('(' + nota.nMati + ' baris sudah ' + (nota.dibatalkan && nota.dikoreksi ? 'dibatalkan/dikoreksi' : nota.dibatalkan ? 'dibatalkan' : 'dikoreksi') + ' — tidak dihitung)', '', { jenis: 'catatan', tebal: true });
  else if (!nota.berlaku) baris('(catatan ini sudah ' + (nota.dibatalkan ? 'dibatalkan' : 'dikoreksi') + ')', '', { jenis: 'catatan', tebal: true });
  if (S.kaki && A.kaki) { baris('', '', { jenis: 'jeda' }); baris(A.kaki, '', { tengah: true, jenis: 'kaki' }); }
  // dua wujud satu isi. Kertas: angka rata kanan; yang tidak muat DIBUNGKUS ke baris berikutnya — tidak pernah dipotong (angka tidak boleh terpenggal).
  const kanan = (t) => ' '.repeat(Math.max(0, lebar - t.length)) + t;
  const kertasBaris = [];
  g.forEach((x) => {
    if (x.garis) { kertasBaris.push('-'.repeat(lebar)); return; }
    if (!x.kanan) { if (!x.tengah || x.kiri.length >= lebar) { kertasBaris.push(x.kiri); return; } kertasBaris.push(' '.repeat(Math.floor((lebar - x.kiri.length) / 2)) + x.kiri); return; }
    const sisa = lebar - x.kiri.length - x.kanan.length;
    if (sisa > 0) kertasBaris.push(x.kiri + ' '.repeat(sisa) + x.kanan); else { kertasBaris.push(x.kiri); kertasBaris.push(kanan(x.kanan)); }
  });
  const waBaris = g.map((x) => (x.garis ? '------------------------------' : x.kanan ? (x.tebal ? '*' + x.kiri + '   ' + x.kanan + '*' : x.kiri + '   ' + x.kanan) : x.tebal && x.kiri ? '*' + x.kiri + '*' : x.kiri));
  return { garis: g, kertas: kertasBaris, teks: kertasBaris.join('\n'), wa: waBaris.join('\n'), total: nota.total, lebar, kertasMm: kertas, logo: S.logo !== false, sisaBon, sisaBonPer, lebihBayar, dibayarBeli, sisaNota, pot, bulat, upah };
}
// ---------- STRUK BUKTI RETUR (owner 19 Des 2026: "cetak & WA") ----------
// Sama dengan struk nota: hanya MENYUSUN dokumen retur yang sudah tersimpan (uang kembali / potong bon / tukar), tidak ada angka baru. Satu bentuk garis untuk
// kertas 58/80 mm dan WhatsApp; dicatat di strukKeluar seperti struk nota (trxId 'R' + id retur).
/** Retur yang ditunjuk sebagai "nota" untuk lembar struk; null bila tidak ada di data perangkat ini. */
export function returDari(id) {
  const r = ambilRetur().find((x) => String(x.id) === String(id)); if (!r) return null;
  const asal = r.notaAsalId != null ? ambilPenjualanSemua().find((x) => String(x.id) === String(r.notaAsalId)) || null : null;
  const uang = Math.round(Number(r.nominalRefund) || 0); const bon = Math.round(Number(r.potongBon) || 0);
  return { jenisStruk: 'retur', retur: r, asal, id: String(r.id), trxId: 'R' + String(r.id), nama: String(r.namaPelanggan || (asal && asal.namaPelanggan) || '').trim(),
    tanggal: r.tanggal || '', jam: r.jam || '', total: bon > 0 ? bon : uang, cara: bon > 0 ? 'Potong bon' : r.penyelesaian === 'tukar' ? 'Tukar' : 'Uang kembali',
    berlaku: true, oleh: r.oleh || '', dilayani: r.dilayani || '' };
}
/** Retur yang menunjuk baris-baris satu nota (bukan tukar — tukar tercetak di struk nota penggantinya), terbaru dulu: untuk cetak ulang dari Riwayat. */
export function returUntukBaris(ids) {
  const k = (ids || []).map(String);
  return ambilRetur().filter((r) => r.notaAsalId != null && k.indexOf(String(r.notaAsalId)) >= 0 && r.penyelesaian !== 'tukar')
    .sort((a, b) => String((b.tanggal || '') + (b.jam || '')).localeCompare(String((a.tanggal || '') + (a.jam || ''))));
}
export function susunStrukRetur(n, atur, pilih) {
  const r = n.retur || {}; const A = atur || stAtur(); const kertas = pilih && ST_KOLOM[pilih.kertas] ? Number(pilih.kertas) : A.kertas;
  const S = Object.assign({}, A.sertakan, (pilih && pilih.sertakan) || {}); const lebar = ST_KOLOM[kertas]; const g = [];
  const baris = (kiri, kanan, o) => g.push(Object.assign({ kiri: String(kiri || ''), kanan: kanan === undefined || kanan === null ? '' : String(kanan) }, o || {}));
  const garis = () => g.push({ garis: true });
  baris(A.kop.nama.toUpperCase(), '', { tebal: true, tengah: true, jenis: 'kop' });
  if (A.kop.alamat) baris(A.kop.alamat, '', { tengah: true, jenis: 'alamat' });
  if (A.kop.telp) baris('Telp ' + A.kop.telp, '', { tengah: true, jenis: 'telp', nilai: A.kop.telp });
  garis();
  baris('BUKTI RETUR', '', { tebal: true, tengah: true, jenis: 'judul' });
  const no = stNoNota(n); if (no) baris('Retur No. ' + no, '', { jenis: 'nota', nilai: no });
  const d = n.tanggal ? isoKeTanggal(n.tanggal) : null; const tglTeks = (d ? ST_HARI[d.getDay()] + ', ' : '') + formatTanggal(n.tanggal) + (n.jam ? ' · ' + n.jam : '');
  baris(tglTeks, '', { jenis: 'tanggal', nilai: tglTeks });
  const namaT = n.nama ? ntTampil(n.nama) : ''; baris('Pembeli: ' + (namaT || 'tanpa nama'), '', { jenis: 'pembeli', nilai: namaT || 'tanpa nama' });
  const pelayan = stPelayan(n); if (S.pelayan && pelayan) baris('Dilayani: ' + pelayan, '', { jenis: 'pelayan', nilai: pelayan });
  if (n.asal) baris('Nota asal No. ' + stNoNota(n.asal) + ' · ' + formatTanggal(n.asal.tanggal), '', { jenis: 'catatan' });
  else if (r.notaAsalTanggal) baris('Nota asal ' + formatTanggal(r.notaAsalTanggal), '', { jenis: 'catatan' });
  garis();
  const nilai = Math.round(Number(r.nilaiDikembalikan) || 0); const uk = Number(r.ukuranKemasan) || 0;
  baris(r.jenisAsal === 'kemasan' ? (r.namaProduk || 'Kemasan') + ' ' + DESIMAL(uk) + ' kg' : (r.merkSumber || 'Karung') + ' ' + (r.beratKarungAcuan || 50) + ' kg', '', { jenis: 'barang' });
  const jml = r.kemasanDibuka ? Number(r.kgDikembalikan) || 0 : Number(r.jumlahDikembalikan) || 0; const sat = r.kemasanDibuka ? 'kg' : r.satuanNota || (r.jenisAsal === 'kemasan' ? 'unit' : 'kg');
  const harga = r.kemasanDibuka && uk > 0 ? (Number(r.hargaPerSatuanNota) || 0) / uk : Number(r.hargaPerSatuanNota) || 0; const hargaBulat = harga > 0 && Math.abs(harga - Math.round(harga)) < 0.001;
  baris('  ' + DESIMAL(jml) + ' ' + sat + (hargaBulat ? ' × ' + RP(Math.round(harga)).replace(/^Rp/, '') : ''), RP(nilai), { jenis: 'rinci', jumlah: true });
  if (r.kemasanDibuka) baris('  kemasan sudah dibuka', '', { jenis: 'rinci' });
  baris('  ' + (r.kondisi === 'utuh' ? 'kembali ke stok' : 'masuk karantina'), '', { jenis: 'rinci' });
  if (r.catatan) baris('  alasan: ' + r.catatan, '', { jenis: 'rinci' });
  garis();
  const uang = Math.round(Number(r.nominalRefund) || 0); const bon = Math.round(Number(r.potongBon) || 0);
  if (bon > 0) {
    baris('BON DIPOTONG', RP(bon), { tebal: true, jenis: 'total' });
    baris('Tidak ada uang keluar', '', { jenis: 'catatan' });
    if (S.bon && n.nama) { const P = hitungPiutang().find((x) => x.kunci === kunciPelanggan(n.nama)); const per = (pilih && pilih.kini) || hariIniIso();
      baris('Sisa bon ' + ntTampil(n.nama), RP(P ? Math.max(0, P.sisa) : 0), { sisaBonPer: per, jenis: 'bayar' }); baris('  per ' + formatTanggal(per), '', { jenis: 'catatan' }); }
  } else if (r.penyelesaian === 'tukar') {
    baris('NILAI BARANG KEMBALI', RP(uang), { tebal: true, jenis: 'total' });
    baris('Ditukar barang — lihat struk nota penggantinya', '', { jenis: 'catatan' });
  } else {
    if (r.pembulatanRefund > 0) { baris('Nilai barang', RP(nilai), { jenis: 'ringkas' }); baris('Pembulatan ke bawah Rp500', '−' + RP(r.pembulatanRefund), { jenis: 'ringkas' }); }
    else if (r.alasanTimpaNominal && nilai > uang) { baris('Nilai barang', RP(nilai), { jenis: 'ringkas' }); baris('Disepakati lebih kecil', '−' + RP(nilai - uang), { jenis: 'ringkas' }); baris('  ' + r.alasanTimpaNominal, '', { jenis: 'catatan' }); }
    baris('UANG KEMBALI', RP(uang), { tebal: true, jenis: 'total' });
  }
  if (S.kaki && A.kaki) { baris('', '', { jenis: 'jeda' }); baris(A.kaki, '', { tengah: true, jenis: 'kaki' }); }
  const kanan = (t) => ' '.repeat(Math.max(0, lebar - t.length)) + t; const kertasBaris = [];
  g.forEach((x) => {
    if (x.garis) { kertasBaris.push('-'.repeat(lebar)); return; }
    if (!x.kanan) { if (!x.tengah || x.kiri.length >= lebar) { kertasBaris.push(x.kiri); return; } kertasBaris.push(' '.repeat(Math.floor((lebar - x.kiri.length) / 2)) + x.kiri); return; }
    const sisa = lebar - x.kiri.length - x.kanan.length;
    if (sisa > 0) kertasBaris.push(x.kiri + ' '.repeat(sisa) + x.kanan); else { kertasBaris.push(x.kiri); kertasBaris.push(kanan(x.kanan)); }
  });
  const waBaris = g.map((x) => (x.garis ? '------------------------------' : x.kanan ? (x.tebal ? '*' + x.kiri + '   ' + x.kanan + '*' : x.kiri + '   ' + x.kanan) : x.tebal && x.kiri ? '*' + x.kiri + '*' : x.kiri));
  return { garis: g, kertas: kertasBaris, teks: kertasBaris.join('\n'), wa: waBaris.join('\n'), total: n.total, lebar, kertasMm: kertas, logo: S.logo !== false, sisaBon: null, sisaBonPer: null, lebihBayar: 0, dibayarBeli: null, sisaNota: null, pot: 0, bulat: 0, upah: 0 };
}
/**
 * Kertas cetak surat jalan (owner 4 Des 2026: "Lembar pembeli diganti nota berlogo, jadi totalnya tetap 2 kertas tapi yang ditinggal di pembeli kelihatan
 * lebih resmi"): [NOTA notanya — struk berlogo yang sama dengan Jual, ditinggal di pembeli · LEMBAR TOKO — ditandatangani penerima & dibawa pulang].
 * Nota tidak terbaca / sudah tidak berlaku (batal, dikoreksi, belum termuat) → LEMBAR PEMBELI teks lama tetap dipakai, supaya pembeli tetap memegang bukti.
 * → [{ jenis: 'nota' | 'pembeli' | 'toko', garis, st?, nota?, logo? }].
 */
export function stLembarSuratJalan(sj, atur) {
  const A = atur || stAtur(); const toko = { jenis: 'toko', garis: ajGarisCetak(sj, A.kop, 'toko') };
  const nota = sj && sj.trxIdJual ? notaDari({ trxId: sj.trxIdJual }) : null;
  const st = nota && nota.berlaku && !nota.dibatalkan ? susunStruk(nota, A, null) : null;
  if (!st) return [{ jenis: 'pembeli', garis: ajGarisCetak(sj, A.kop, 'pembeli') }, toko];
  return [{ jenis: 'nota', garis: st.garis, st, nota, logo: st.logo }, toko];
}
// gaya struk SERTIFIKAT (owner 17 Nov 2026, butir 3): model gambarnya di inti/struk-model.js (stModelSertifikat) — murni, tanpa data toko
export const tautanWa = (teks) => 'https://wa.me/?text=' + encodeURIComponent(String(teks || ''));

// ---------- aturan otomatis (JS3-C) ----------
/** Apa yang dilakukan sendiri sesudah nota tersimpan: pilihan pelanggan mengalahkan aturan per cara bayar. */
export function putusOto(atur, nota) {
  const A = atur || stAtur(); if (!nota) return { cetak: false, wa: false, teks: 'tidak' };
  const k = kunciPelanggan(nota.nama); const p = k ? A.perOrang[k] : null;
  if (p === 'wa') return { cetak: false, wa: true, teks: 'WA (pilihan ' + ntTampil(nota.nama) + ')' };
  if (p === 'cetak') return { cetak: true, wa: false, teks: 'cetak (pilihan ' + ntTampil(nota.nama) + ')' };
  if (p === 'tidak') return { cetak: false, wa: false, teks: 'tidak (pilihan ' + ntTampil(nota.nama) + ')' };
  const cetak = A.oto.cetak === 'semua' || (A.oto.cetak === 'tunai' && nota.cara === 'Tunai');
  const wa = A.oto.wa === 'semua' || (A.oto.wa === 'bon' && nota.cara === 'Kredit');
  return { cetak, wa, teks: cetak && wa ? 'cetak + WA' : cetak ? 'cetak' : wa ? 'WA' : 'tidak' };
}
/** Bukti bayar BON dicetak sendiri sesudah pembayaran dicatat? Setelan toko (owner 25 Des 2026); tombol "Cetak bukti" di pita tetap ada apa pun pilihannya. */
export const buktiOto = () => stAtur().oto.bukti !== 'tidak';
/** Ubah SATU setelan itu dari lembar bayar bon — setelan struk lain ikut apa adanya. */
export function susunBuktiOto(v, w) {
  const a = stAtur(); a.oto.bukti = v; const r = susunAturStruk(a, w); if (r.tolak) return r;
  return { dokumen: r.dokumen, patch: { kabar: v === 'tidak' ? 'Bukti bayar bon TIDAK dicetak sendiri lagi — ketuk "Cetak bukti" kalau pelanggan minta' : 'Bukti bayar bon dicetak sendiri sesudah pembayaran dicatat', kabarAwas: false } };
}
/** Catatan satu struk yang keluar (koleksi baru strukKeluar). cara = 'wa' | 'cetak'. */
export function susunStrukKeluar(nota, cara, w, ket) {
  return { koleksi: 'strukKeluar', data: { id: w.idUnik(), trxId: nota.trxId || nota.grupNota || nota.id, tanggal: w.tanggal, jam: w.jam, cara, nama: nota.nama || '', total: nota.total,
    ket: nota.jenisStruk === 'retur' ? 'struk retur' + (ket ? ' · ' + ket : '') : ket || '' } };
}
export function riwayatStruk(iso) {
  return ambilStrukKeluar().filter((x) => x.tanggal === iso).sort((a, b) => (b.id > a.id ? 1 : b.id < a.id ? -1 : 0))
    .map((x) => ({ id: x.id, jam: x.jam || '', cara: x.cara === 'wa' ? 'WhatsApp' : 'Cetak', nama: x.nama ? ntTampil(x.nama) : 'tanpa nama', total: x.total || 0, ket: x.ket || '' }));
}
