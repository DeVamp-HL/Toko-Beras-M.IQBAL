// LAYAR UANG — bagian BERSAMA + K1 CATAT UANG KELUAR (dikunci owner 17 Sep 2026: C · Pita Laci) + K4 PINDAH UANG (A · Tiga Tempat Uang).
// Logika tanpa DOM; nama pembantu berawalan ug (bersama) · uk (uang keluar) · pu (pindah uang) karena bundel uji jsc satu lingkup.
//
// SATU KEBENARAN UANG: kasPada() (mesin beku) = seluruh uang toko. Sistem lama tidak punya saldo per tempat uang (laci · brankas · rekening · amplop) —
// ia hanya tahu TOTAL + titik kas per tempat. saldoKantong() di sini MEMBAGI total itu ke tempatnya: berangkat dari titik kas, tiap gerakan kas
// (daftarGerakanKas, mesin beku) diletakkan di tempatnya — dokumen yang menyebut `dari`/`tempat` (kolom baru sistem baru) dipakai, sisanya mengikuti
// aturan lama (QRIS → rekening, selain itu laci) — lalu pindah tempat (amplopLaba, pindahUang) digeser antar tempat. Jumlah keempat tempat SELALU =
// kasPada() (dijaga alat uji). Yang tidak bisa dihitung (titik kas belum ada) DISEBUT, tidak ditebak.
//
// Empat arti uang keluar (K1) ditulis sebelum disimpan: biaya toko (kas −, laba −) · toko berutang ke owner (kas tetap, laba −, utang +) · ambil
// pribadi/prive (kas −, laba tetap) · bukan urusan toko (tidak ditulis). Semua dokumen = bentuk sistem lama (pengeluaranHarian kategori toko/owner/
// tokoDompet) + kolom `dari`. Kasbon owner = kasbonMutasi a.n. "Owner" (mesin kasbon, neraca & tutup buku sudah menghitungnya) bertanda owner: true.
import { hitungKasbon, hitungLabaBersihRentang, bayaranBiayaBulanan } from '../mesin/beku.js';
import { daftarModalOwner, kasbonPotongGaji, kunciPelanggan, POS_BIAYA_BULANAN, namaBulanPanjang } from '../mesin/pembantu.js';
import { ambilTitikKas, ambilAmplopLaba, ambilPindahUang, ambilPengeluaranHarian, ambilKasbonMutasi, ambilModalOwner, ambilUtangOwnerMutasi, ambilUtangPemasokMutasi, ambilBiayaBulanan, ambilPiutangMutasi, ambilBahanKemasan, ambilBahanLiteran, cacheMentah, ambilTutupHari, ingatGerakanKas, ingatKasPada , ingatPerVersi } from '../data/toko.js';
import { RP, hariIniIso, tanggalPendek } from '../inti/format.js';
import { TEMPAT_UANG, aturBon } from './bon-pemasok-logika.js';
// owner 21 Nov 2026: titipan uang keluar & pesan dari tablet — satu pintu memutus (bundel uji jsc: impor bernama, bukan namespace)
import { tpMenunggu, tpSusunPutus } from './titipan-logika.js';
// owner 26 Nov 2026 (modul ERP no. 70): aset tetap & penyusutan — modul daun, dibaca laba bersih (ugLabaBersih)
import { astEfekLaba } from './aset-tetap-logika.js';
// paket A (2 Des 2026): jam pasang patokan & selisih satu malam — modul DAUN waktu-tutup-logika (tidak mengimpor balik; pembungkus di bawah berupa function,
// bukan alias const, supaya urutan evaluasi modul di peramban tidak pernah menyentuh binding yang belum hidup)
import { wtPasangDari, wtJamPasang, wtSelisihMalam, wtSesudahTitik, wtJamGerak, wtSesudahPatokan } from './waktu-tutup-logika.js';

export const NAMA_KASBON_OWNER = 'Owner';
// owner 26 Nov 2026: + Rekening (cocok rekening usaha ke mutasi bank — kas-rekening-logika.js)
export const KELUARGA_UANG = [['keluar', 'Uang keluar'], ['upah', 'Orang & upah'], ['owner', 'Owner & toko'], ['pindah', 'Pindah uang'], ['rekening', 'Rekening'], ['tutup', 'Tutup hari'], ['buku', 'Tutup buku']];
export const ugAngka = (v) => { const t = String(v === undefined || v === null ? '' : v).trim(); if (!t) return 0;
  const n = Number(t.indexOf(',') >= 0 ? t.replace(/\./g, '').replace(',', '.') : /^-?\d{1,3}(\.\d{3})+$/.test(t) ? t.replace(/\./g, '') : t); return isFinite(n) ? n : 0; };
export const ugKosong = (v) => v === undefined || v === null || String(v).trim() === '';
export const ugAturDok = (id) => cacheMentah('aturan').find((d) => String(d.id) === id) || null;
export const ugNamaTempat = (id) => (id === 'amplop' ? 'Amplop laba' : id === 'dompet' ? 'Dompet owner' : (TEMPAT_UANG.find((t) => t[0] === id) || [id, id])[1]);
// owner 17 Nov 2026 (butir 4): amplop laba bisa DIAMBIL & DIPINDAH owner, dan kasbon bisa LEWAT amplop. Semua gerakan amplop tetap dokumen amplopLaba
// (mesin saldoAmplop & blok Amplop Laba laporan menjumlah setor − ambil, jadi tetap benar): 'ambil' membawa `ke` (tempat tujuan), 'setor' membawa `dari`.
// Dokumen lama tanpa kolom itu = laci (aturan lama). Uang keluar & kasbon LEWAT amplop = dua dokumen satu kiriman: amplopLaba ambil (amplop → laci, bertanda
// `untuk` = id catatannya) + catatan aslinya dari laci — gerakan kas mesin hanya mengenal laci/brankas/rekening, laci sendiri tidak berubah.
export const TEMPAT_AMPLOP = 'amplop';
/** Tempat lawan satu dokumen amplopLaba (ambil → ke, setor → dari); yang tidak dikenal = laci. */
export const ugAmplopLawan = (a) => { const t = String((a && (a.tipe === 'ambil' ? a.ke : a.dari)) || 'laci'); return TEMPAT_UANG.some((x) => x[0] === t) ? t : 'laci'; };
/** Bungkus susunan uang keluar / kasbon yang sumbernya amplop: + amplopLaba ambil (amplop → laci) sebesar n, id 'amk-' + id catatannya; urung ikut. */
export function lewatAmplop(r, n, w, untukId, ket) {
  if (!r || r.tolak || !(n > 0)) return r;
  const a = { id: 'amk-' + untukId, tanggal: w.tanggal, jam: w.jam, tipe: 'ambil', nominal: n, ke: 'laci', untuk: String(untukId), catatan: String(ket || 'diambil dari amplop laba').slice(0, 80) };
  return Object.assign({}, r, { dokumen: [{ koleksi: 'amplopLaba', data: a }].concat(r.dokumen || []), urung: (r.urung || []).concat([{ koleksi: 'amplopLaba', id: a.id }]),
    patch: Object.assign({}, r.patch || {}, r.patch && r.patch.kabar ? { kabar: r.patch.kabar.replace(/Laci berkurang|laci berkurang/, 'Amplop laba berkurang') + ' · lewat amplop laba' } : {}) });
}
export const ugHariKe = (iso) => Math.round(new Date(iso + 'T00:00:00Z').getTime() / 86400000);
export const ugTambahHari = (iso, n) => new Date((ugHariKe(iso) + n) * 86400000).toISOString().slice(0, 10);
export const ugAwalBulan = (iso) => String(iso).slice(0, 7) + '-01';
/** "Sekarang" menurut w (waktu layar): tanggal w, tengah hari setempat — bukan jam mesin (di cadangan, hari ini = hari cadangan diunduh). */
export const ugKiniDari = (w) => new Date(String(w.tanggal) + 'T12:00:00');
const ugKasbonOwner = (m) => kunciPelanggan(m.namaPegawai) === kunciPelanggan(NAMA_KASBON_OWNER);

// ---------- SALDO PER TEMPAT UANG ----------
/** Tempat sebuah baris gerakan kas: dokumen yang menyebut tempatnya menang; sisanya aturan lama (masuk QRIS → rekening; lainnya laci). */
function ugPetaKantong() {
  const p = {}; const isi = (id, t) => { if (id !== undefined && id !== null && t && TEMPAT_UANG.some((x) => x[0] === t)) p[String(id)] = t; };
  ambilPengeluaranHarian().forEach((h) => isi(h.id, h.dari)); ambilKasbonMutasi().forEach((m) => isi(m.id, m.dari)); ambilUtangPemasokMutasi().forEach((m) => isi(m.id, m.dari));
  ambilUtangOwnerMutasi().forEach((m) => isi(m.id, m.dari)); ambilModalOwner().forEach((m) => isi(m.id, m.tempat)); ambilPiutangMutasi().forEach((m) => isi(m.id, m.dari));
  ambilBahanKemasan().concat(ambilBahanLiteran()).forEach((b) => isi(b.id, b.dari));
  // biaya bulanan: barisnya ber-id 0 — dikenali lewat tanggal + awal labelnya; dariPos ditulis K1 dengan kunci yang sama dengan mesin (pos.kunci / 'gaji:' + nama)
  const bl = {}; ambilBiayaBulanan().forEach((b) => { const d = b.dariPos || {}; Object.keys(d).forEach((k) => { if (!d[k]) return; const label = k.indexOf('gaji:') === 0 ? 'Gaji ' + k.slice(5) : ((POS_BIAYA_BULANAN.find((x) => x.kunci === k) || {}).label || k); bl[b.bulan + '|' + label] = d[k]; }); });
  return { id: p, bulanan: bl };
}
/** Penentu tempat uang satu baris gerakan kas — aturan yang SAMA dengan saldoKantong (dokumen yang menyebut tempatnya menang). 39b no. 13: dipakai kertas laci tutup hari. */
export function kantongGerakan() { const peta = ugPetaKantong(); return (r) => ugKantongBaris(r, peta); }
/**
 * Tinjauan 39b UU38-1: penentu baris gerakan kas yang DICATAT SESUDAH titik kas dipasang — bertanggal hari titik (titik.tanggal), jam catatannya lewat jam
 * titik dipasang (diubahPada, hari yang sama). Hitungan fisik titik itu belum memuatnya, padahal saldoKantong dan mesin hanya membaca tanggal > titik; tanpa
 * ini tutup berikutnya menganggapnya lebih/kurang laci dan no. 38 menghitungnya lagi di laba. Titik tanpa jam pasang, atau yang dipasang lewat tengah malam
 * (hari kalender berikutnya), tidak punya catatan susulan. paket A (UK-4): baris mesin tanpa jam (bongkar & belanja beras, uang keluar, biaya bulanan & gaji,
 * beli kantong/bahan) jamnya dibaca dari dokumen asalnya — wtJamGerak (waktu-tutup-logika), satu jawaban dengan uang laci sesudah hitungan tablet.
 */
// owner 26 Nov 2026 ("tambal 31 Des"): jam patokan DIPASANG = dipasangPada bila ada, selain itu diubahPada. Aturannya SATU di waktu-tutup-logika (paket A).
export function ugPasangDari(t) { return wtPasangDari(t); }
export function ugSesudahTitik(t) { return wtSesudahTitik(t); }
/** Jam DICATAT satu baris gerakan kas → fungsi (r) → { jam, sumber } (wtJamGerak, waktu-tutup-logika). */
export function ugJamGerak() { return wtJamGerak(); }
/**
 * owner 26 Nov 2026 (paket brankas & catatan susulan): catatan bertanggal hari patokan `t` yang dicatat SESUDAH patokan dipasang, PER TEMPAT — gerakan kas mesin
 * (aturan ugSesudahTitik) + amplop laba + pindah uang yang jamnya lewat jam pasang (sisihan 'am-' & amankan 'pd-' tutup itu sendiri sudah termuat patokan).
 * saldoKantong hanya membaca catatan bertanggal SESUDAH patokan, jadi tanpa ini catatan susulan di brankas / rekening / amplop hilang dari buku tempat itu
 * begitu patokan berikutnya ditulis (laci sudah aman lewat hitungan fisik + rumus laci). Dipakai buku kas harian (khSusulan), tutup hari (titik berikutnya
 * & laci seharusnya), dan Catat isi rekening / brankas. → { laci, brankas, rekening, amplop } (bertanda: masuk +, keluar −).
 */
/** Jam patokan dipasang (HH:MM setempat) bila dipasang pada hari tanggalnya sendiri; selain itu '' (tidak ada catatan susulan). Aturan ugSesudahTitik (waktu-tutup-logika). */
export function ugJamPasang(t) { return wtJamPasang(t); }
// paket A (TB-4): penentu "dicatat sesudah patokan" untuk ketiga sumber = wtSesudahPatokan (waktu-tutup-logika), satu aturan dengan jurnal
export function ugSesudahPatokan(t) { return wtSesudahPatokan(t); }
export function ugSusulan(t) {
  const s = { laci: 0, brankas: 0, rekening: 0, amplop: 0 }; if (!t) return s; const susul = ugSesudahPatokan(t); const tempat = kantongGerakan();
  ingatGerakanKas().forEach((r) => { if (!susul(r)) return; const k = tempat(r); if (s[k] === undefined) return; if (r.masuk > 0) s[k] += r.masuk; if (r.keluar > 0) s[k] -= r.keluar; });
  ambilAmplopLaba().forEach((a) => { if (a.tutupBuku || !susul({ t: a.tanggal, jam: a.jam, id: a.id, jenis: 'amplop' })) return; const n = Number(a.nominal) || 0; const lain = ugAmplopLawan(a); if (a.tipe === 'ambil') { s.amplop -= n; s[lain] += n; } else { s[lain] -= n; s.amplop += n; } });
  ambilPindahUang().forEach((p) => { if (!susul({ t: p.tanggal, jam: p.jam, id: p.id, jenis: 'pindah' })) return; const n = Number(p.nominal) || 0; if (s[p.dari] !== undefined) s[p.dari] -= n; if (s[p.ke] !== undefined) s[p.ke] += n; });
  return s;
}
/**
 * owner 26 Nov 2026 ("Terima + tambal 31 Des"): saldo tiap tempat dari patokan LAMPAU `t` (hitungan tutup hari / titik kas yang dipakai tutup buku 31 Des,
 * kas akhir bulan Laporan) + catatan susulan patokan itu (ugSusulan — aturan yang SAMA dengan tutup hari & Catat isi). Dulu titik 31 Des yang ditulis tutup
 * buku & kas akhir bulan melewatinya. `t` tanpa diubahPada (berita acara / titik lama) = tanpa susulan, persis seperti dulu. → bentuk saldoKantong + susulan.
 */
export function ugSaldoDenganSusulan(sampai, t) {
  // t kosong = titik kas sekarang (bentuk saldoKantong biasa, mesin ikut diisi) + catatan susulannya
  const K = saldoKantong(sampai, t || undefined); const T = t || K.titik; if (!K.ada || !T) return K; const su = ugSusulan(T); const n = (k) => K[k] + su[k];
  return Object.assign({}, K, { laci: n('laci'), brankas: n('brankas'), rekening: n('rekening'), amplop: n('amplop'), total: K.total + su.laci + su.brankas + su.rekening + su.amplop, susulan: su,
    minus: ['laci', 'brankas', 'rekening', 'amplop'].filter((k) => n(k) < -0.5) });
}
/**
 * uang-kas-T2 (perburuan bug 2 Des 2026): ISI TEMPAT UANG SEKARANG — titik kas sekarang + gerakan sesudahnya + catatan susulan titik itu (ugSaldoDenganSusulan,
 * aturan yang SAMA dengan tutup hari & buku kas harian). Dipakai semua pemeriksaan "cukup" (uang keluar, bayar tagihan, pindah, setor, rutin, kasbon/upah,
 * kas owner, bayar bon pemasok, barang masuk dibayar sebagian) dan tampilan isi tiap tempat. Dulu saldoKantong() saja: sesudah Tutup hari mengamankan laci
 * (laci 0), isi laci dari brankas yang dicatat malam itu tidak terhitung → uang keluar dari laci ditolak "Laci cuma Rp0" sampai tutup berikutnya, dan uang
 * keluar sesudah tutup tidak mengurangi. saldoKantong() TIDAK diubah (identitas total = kas mesin; cocok & mesin di sini tetap milik saldoKantong).
 * Pengecualian yang memang memakai saldoKantong: cocok kas mesin buku kas harian (khBukuHari) dan Catat isi tempat (hitungTitikTempat menambah susulan sendiri).
 */
export function ugIsiSekarang() { return ugSaldoDenganSusulan(); }
function ugKantongBaris(r, peta) {
  if (r.id && peta.id[String(r.id)]) return peta.id[String(r.id)];
  if (!r.id) { const m = String(r.label || '').match(/^(.*?)(?: \(kotor.*)? — biaya (.+)$/); if (m) { const bulan = ugBulanDariNama(m[2]); const t = peta.bulanan[bulan + '|' + m[1]]; if (t) return t; } }
  return r.keluar > 0 ? 'laci' : (r.kantong || 'laci');
}
const NAMA_BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'];
function ugBulanDariNama(teks) { const m = String(teks).trim().match(/^(\S+)\s+(\d{4})$/); if (!m) return ''; const i = NAMA_BULAN.indexOf(m[1]); return i < 0 ? '' : m[2] + '-' + String(i + 1).padStart(2, '0'); }
/**
 * Saldo tiap tempat uang sampai `sampai` (bawaan: sekarang). ada=false bila titik kas belum disetel atau tanggalnya mundur dari titik (tidak ditebak).
 * total selalu = kasPada(sampai): tiap gerakan kas diletakkan tepat sekali; pindah tempat (amplop, pindahUang) jumlahnya nol.
 */
export function saldoKantong(sampai, titikPakai) {
  // titikPakai (tutup buku): patokan lain dari titik kas sekarang — mis. hitungan tutup hari 31 Des saat titik kas sudah maju ke Januari. Pembanding mesin (kasPada)
  // selalu memakai titik kas sekarang, jadi dengan titikPakai `mesin`/`cocok` tidak diisi.
  const t = titikPakai || ambilTitikKas(); const kosong = { ada: false, titik: t, laci: null, brankas: null, rekening: null, amplop: null, total: null, mesin: titikPakai ? null : ingatKasPada(sampai || null) };
  if (!t || (sampai && sampai < t.tanggal)) return kosong;
  const s = { laci: Number(t.laci) || 0, brankas: Number(t.brankas) || 0, rekening: Number(t.rekening) || 0, amplop: Number(t.amplop) || 0 };
  const dalam = (x) => x > t.tanggal && (!sampai || x <= sampai); const peta = ugPetaKantong();
  ingatGerakanKas().forEach((r) => { if (!dalam(r.t)) return; const k = ugKantongBaris(r, peta); if (r.masuk > 0) s[k] += r.masuk; if (r.keluar > 0) s[k] -= r.keluar; });
  ambilAmplopLaba().forEach((a) => { if (a.tutupBuku || !dalam(a.tanggal || '')) return; const n = Number(a.nominal) || 0; const lain = ugAmplopLawan(a); if (a.tipe === 'ambil') { s.amplop -= n; s[lain] += n; } else { s[lain] -= n; s.amplop += n; } });
  ambilPindahUang().forEach((p) => { if (!dalam(p.tanggal || '')) return; const n = Number(p.nominal) || 0; if (s[p.dari] !== undefined) s[p.dari] -= n; if (s[p.ke] !== undefined) s[p.ke] += n; });
  const total = s.laci + s.brankas + s.rekening + s.amplop; const mesin = titikPakai ? null : ingatKasPada(sampai || null);
  return { ada: true, titik: t, laci: s.laci, brankas: s.brankas, rekening: s.rekening, amplop: s.amplop, total, mesin, cocok: titikPakai ? null : mesin !== null && Math.abs(total - mesin) < 0.5,
    minus: ['laci', 'brankas', 'rekening', 'amplop'].filter((k) => s[k] < -0.5), teksTitik: 'titik kas ' + tanggalPendek(t.tanggal) };
}
/** Kalimat kalau tempat uang tidak cukup — atau pengakuan bahwa isinya belum bisa dihitung (bukan berarti cukup). */
export function ugCukup(S, tempat, n) {
  if (!S.ada) return { boleh: true, takTerperiksa: true, teks: 'isi ' + ugNamaTempat(tempat).toLowerCase() + ' belum bisa dihitung (titik kas belum disetel) — tidak diperiksa' };
  const isi = S[tempat]; if (isi === undefined || isi === null) return { boleh: true, takTerperiksa: true, teks: '' };
  if (n > isi + 0.5) return { boleh: false, teks: ugNamaTempat(tempat) + ' cuma ' + RP(isi) + ' — tidak cukup untuk ' + RP(n) };
  return { boleh: true, teks: '' };
}

// ---------- laba bersih toko: SATU aturan untuk semua layar (39b no. 38) ----------
// Keputusan owner 30 Sep 2026: selisih laci tutup hari (lebih +, kurang −) = baris "Lebih/kurang kas" di LABA. Mesin beku tidak menghitungnya: laba mesin
// tanpa selisih, sedangkan kas sudah memuatnya (tiap tutup hari memasang titik kas dari hitungan fisik). Jadi laba bersih toko = laba mesin + lebih/kurang kas,
// disusun DI SINI saja; Laba, laba-rugi berkop, neraca (laba berjalan), Biaya, Menu, kunci bulan & tutup hari membacanya dari sini (mesin beku tidak diubah).
// Satu malam = selisih catatan tutup sekarang + selisih tiap tutup sebelumnya di riwayatnya (tutup ulang memasang titik kas lagi, jadi tiap selisih sudah
// masuk kas). Selisih yang tidak bisa dihitung (titik kas belum disetel) = 0: tidak diketahui, bukan lebih/kurang. Kolom = yang dibaca rekap harian.
// paket A (UK-10): selisih satu malam = wtSelisihMalam — aturan yang SAMA dengan alarm selisih laci (lhBaca), buku kas harian dan jurnal.
export function ugLebihKurangKas(dari, sampai) {
  let n = 0, malam = 0;
  ambilTutupHari().forEach((t) => { if (!t || !t.tanggal || t.tanggal < dari || t.tanggal > sampai) return; const s = wtSelisihMalam(t) || 0; if (s) { n += s; malam += 1; } });
  return { n: Math.round(n), malam };
}
/** hitungLabaBersihRentang (mesin beku) + baris lebih/kurang kas: labaMesin = laba tanpa selisih laci, labaBersih = labaMesin + lebihKurangKas. */
// owner 19 Nov 2026 (kartu Kelancaran tablet: Menu & Laporan tersendat tiap ketukan): laba bersih satu rentang dihitung mesin dari SELURUH penjualan, dan
// Menu (tiap huruf cari) serta Laporan (tiap ganti keluarga) memintanya lagi untuk rentang yang sama. Tanpa `bayaran` (bawaan: dari cache) hasilnya hanya
// bergantung pada cache → diingat per versi; hasil DIPAKAI BERSAMA (jangan diubah di tempat). Dengan `bayaran` khusus tetap dihitung langsung.
// Laporan / Kendali biaya / laba per pelanggan mengoper daftar bayaran biaya bulanan BAWAAN (mesin: bayaranBiayaBulanan) — ugBayaran() memberi daftar itu
// sebagai SATU benda per versi, sehingga "bayaran = bawaan" dikenali (benda yang sama) dan ikut ingatan; mesin sendiri memakai bawaan yang sama bila kosong.
export const ugBayaran = () => ingatPerVersi('ugBayaran', () => bayaranBiayaBulanan());
export function ugLabaBersih(dari, sampai, bayaran) {
  const kosong = bayaran === undefined || bayaran === null;
  if (!kosong && bayaran !== ugBayaran()) return ugLabaBersihHitung(dari, sampai, bayaran);
  return ingatPerVersi('ugLabaBersih|' + String(dari) + '|' + String(sampai), () => ugLabaBersihHitung(dari, sampai, kosong ? undefined : bayaran));
}
// Aset tetap (owner 26 Nov 2026, modul ERP no. 70): penyusutan MEMOTONG laba bersih (hari ≥ tanggal mulai, bawaan 1 Des 2026) dan uang keluar yang ditunjuk sebagai
// pembelian aset dikeluarkan dari biaya bulan catatannya (`asetDariBiaya`). Kolomnya hanya ada bila daftar aset tidak kosong — tanpa aset objek ini byte-sama dengan
// sebelumnya. labaBersih = labaMesin + lebihKurangKas − penyusutan + asetDariBiaya (aset-tetap-logika.js astEfekLaba).
function ugLabaBersihHitung(dari, sampai, bayaran) {
  const L = hitungLabaBersihRentang(dari, sampai, bayaran); const K = ugLebihKurangKas(dari, sampai); const AS = astEfekLaba(dari, sampai);
  return Object.assign(L, { labaMesin: L.labaBersih, lebihKurangKas: K.n, nLebihKurang: K.malam, labaBersih: L.labaBersih + K.n },
    AS.ada ? { penyusutan: AS.penyusutan, asetDariBiaya: AS.dariBiaya, nAsetDariBiaya: AS.nDariBiaya, labaBersih: L.labaBersih + K.n - AS.penyusutan + AS.dariBiaya } : {});
}
/** Akibat aset tetap pada laba satu objek laba (ugLabaBersih / potret): + uang keluar dipindah jadi aset − penyusutan (0 bila tidak ada aset). */
export const ugEfekAset = (L) => Math.round((Number(L && L.asetDariBiaya) || 0) - (Number(L && L.penyusutan) || 0));

// ---------- angka owner-toko yang dibaca banyak layar ----------
/** Modal owner yang tertanam = Σ setor − Σ tarik (modalOwner + setoranKas lama lewat daftarModalOwner); pinjaman owner ke toko TIDAK dihitung modal. */
export function modalTertanam(sampai) { return daftarModalOwner().reduce((a, m) => { if (m.pinjaman || (sampai && (m.tanggal || '') > sampai)) return a; const n = Number(m.nominal) || 0; return a + (m.tipe === 'setor' ? n : -n); }, 0); }
/** Kasbon owner (owner berutang ke toko) — dibaca dari mesin kasbon a.n. Owner. */
export function kasbonOwner(sampai) { const k = hitungKasbon(sampai || null).find((x) => x.kunci === kunciPelanggan(NAMA_KASBON_OWNER)); return { sisa: k ? Math.max(0, k.sisa) : 0, ambil: k ? k.ambil : 0, bayar: k ? k.bayar : 0, mutasi: k ? k.mutasi : [] }; }
/** Kasbon owner yang MENGGERAKKAN uang toko dalam rentang (owner 2 Jan 2027, Laporan › Evaluasi): ambil = keluar, kembali = masuk. Yang dijadikan ambil pribadi /
 *  saling lunas ('Potong gaji') tidak memindahkan uang — aturan yang sama dengan arus kas mesin. */
export function kasbonOwnerKas(awal, akhir) {
  let ambil = 0, kembali = 0; ambilKasbonMutasi().forEach((m) => { if (!ugKasbonOwner(m) || !m.tanggal || m.tanggal < awal || m.tanggal > akhir) return; const n = Number(m.nominal) || 0;
    if (m.tipe === 'ambil') ambil += n; else if (m.tipe === 'bayar' && !kasbonPotongGaji(m)) kembali += n; });
  return { ambil, kembali };
}
/** Ambil pribadi dalam rentang = prive dari laci (pengeluaranHarian owner) + kasbon owner yang dijadikan ambil pribadi + tarik modal (penjaga modal sistem lama). */
export function priveRentang(awal, akhir) {
  const dlm = (t) => (t || '') >= awal && (t || '') <= akhir;
  const prive = ambilPengeluaranHarian().filter((h) => h.kategori === 'owner' && dlm(h.tanggal)).reduce((a, h) => a + (Number(h.nominal) || 0), 0);
  const alih = ambilKasbonMutasi().filter((m) => m.tipe === 'bayar' && m.alih === 'prive' && ugKasbonOwner(m) && dlm(m.tanggal)).reduce((a, m) => a + (Number(m.nominal) || 0), 0);
  // siap 2027 (A4): saldo pembuka modal owner tutup buku (bertanggal 31 Des, bertanda tutupBuku) membawa JUMLAH modal yang tertanam — bukan tarikan Desember
  const tarik = daftarModalOwner().filter((m) => m.tipe !== 'setor' && !m.pinjaman && !m.tutupBuku && dlm(m.tanggal)).reduce((a, m) => a + (Number(m.nominal) || 0), 0);
  return { prive, alih, tarik, total: prive + alih + tarik, awal, akhir };
}
/** Ambil pribadi bulan ini (awal bulan sampai iso). */
export function priveBulan(iso) { return priveRentang(ugAwalBulan(iso), iso); }
// ---------- putaran 29: tiga TUJUAN uang keluar (owner 27 Sep 2026) ----------
// `untuk` = kolom baru di pengeluaranHarian: 'toko' (operasional: kantong, listrik, bahan masak untuk makan karyawan, perbaikan) atau 'karyawan'
// (dinikmati karyawan di luar upah: kopi, rokok, makanan jadi dari warung). Keduanya TETAP kategori 'toko'/'tokoDompet' di mata mesin laba —
// yang bertambah hanya pemilahannya. Catatan lama tanpa `untuk` = BELUM DIPILAH (bukan toko, bukan karyawan); di kartu ia dihitung di biaya toko
// (arti yang selama ini ia punya) dan jumlahnya disebut. Pribadi = kategori 'owner' seperti sekarang, tidak diberi `untuk`.
export const TUJUAN_KELUAR = [['toko', 'Untuk toko'], ['karyawan', 'Untuk karyawan'], ['pribadi', 'Untuk pribadi']];
export const ugUntukDok = (h) => (h.kategori === 'owner' ? 'pribadi' : h.untuk === 'karyawan' ? 'karyawan' : h.untuk === 'toko' ? 'toko' : '');
/** 39b no. 24: SATU pengenal potongan QRIS (MDR) untuk semua layar — tanda `mdr` (tutup hari) ATAU keterangan yang diketik tangan menyebut mdr / potongan qris.
 *  Dulu Kendali Biaya mengenali keduanya, laporan laba-rugi berkop & pilah harian cuma tandanya ("potongan QRIS nol" padahal ada). */
export const ugPolos = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
// tinjauan rantai laporan: kalimat biaya admin OTOMATIS (bayar bon / pindah uang) bukan potongan QRIS walau nama pemasok / biayanya berawalan "mdr";
// kata harus utuh ("mdr", bukan "mdrx")
export const adalahMdr = (h) => !!h && (!!h.mdr || (!h.dariBayarBon && !h.dariPindah && !/^biaya admin/i.test(String(h.keterangan || '')) && /(^| )(mdr|potongan qris|potongan mdr)( |$)/.test(ugPolos(h.keterangan))));
const ugBiayaBank = (h) => !!(h.dariBayarBon || h.dariPindah) || /^biaya admin/i.test(String(h.keterangan || ''));
/** Pemilahan biaya toko harian (kategori toko + tokoDompet, = harianToko mesin laba) dalam rentang: untuk toko · untuk karyawan · belum dipilah (tanpa tujuan — catatan lama; 39b no. 25: di layar ditulis "tanpa tujuan", beda dari "jenisnya belum dikenali" Kendali Biaya); di dalam toko: potongan QRIS & biaya bank. */
export function pilahHarian(awal, akhir) {
  const P = { total: 0, n: 0, toko: 0, nToko: 0, karyawan: 0, nKaryawan: 0, belum: 0, nBelum: 0, mdr: 0, nMdr: 0, bank: 0, nBank: 0, awal, akhir };
  ambilPengeluaranHarian().forEach((h) => { if (!(h.kategori === 'toko' || h.kategori === 'tokoDompet') || !h.tanggal || h.tanggal < awal || h.tanggal > akhir) return; const n = Number(h.nominal) || 0; P.total += n; P.n += 1;
    const u = ugUntukDok(h); if (u === 'karyawan') { P.karyawan += n; P.nKaryawan += 1; return; }
    if (u === 'toko') { P.toko += n; P.nToko += 1; } else { P.belum += n; P.nBelum += 1; }
    if (adalahMdr(h)) { P.mdr += n; P.nMdr += 1; } else if (ugBiayaBank(h)) { P.bank += n; P.nBank += 1; } });
  P.tokoSemua = P.toko + P.belum;   // yang dihitung sebagai keperluan toko di kartu = dipilah toko + belum dipilah
  return P;
}

// ==================== KAS KECIL (owner 26 Nov 2026, sensus 1c A37: "batas + tanda nota + foto nota, bisa gua atur sendiri wajib dan tidak wajib") ====================
// Kas kecil = uang keluar UNTUK TOKO / KARYAWAN yang keluar dari LACI (catatan tangan K1 & titipan tablet yang disetujui). Bukan kas kecil: dompet owner
// (tokoDompet), brankas / rekening / amplop, catatan otomatis (potongan QRIS, biaya admin, tutup hari), tagihan bulanan "(bulanan)". Angkanya setelan owner
// (aturanToko/uangKeluar.kasKecil — dokumen yang sama dengan aturan uang keluar, kolom lain DIBAWA). 0 = mati. Lewat batas per catatan / per hari = owner
// wajib menulis alasan (catatan tetap boleh); catatan ≥ notaMin wajib ditandai "ada nota kertas" atau "tanpa nota + alasan"; fotoWajib = nota "ada" baru
// tersimpan bila fotonya ikut (foto = koleksi fotoBon owner, idBon 'uk-' + id catatan; tablet belum bisa mengirim foto → ditandai sampai owner menambah foto).
export const KS_BAWAAN = { batasCatatan: 150000, batasHari: 300000, notaMin: 50000, fotoWajib: false };
export const KS_MAKS = 100000000;
export function aturKasKecil() {
  const a = ugAturDok('uangKeluar'); const k = (a && a.kasKecil && typeof a.kasKecil === 'object') ? a.kasKecil : null;
  const angka = (id) => (k && isFinite(Number(k[id])) && Number(k[id]) >= 0 && Number(k[id]) <= KS_MAKS ? Math.round(Number(k[id])) : KS_BAWAAN[id]);
  return { batasCatatan: angka('batasCatatan'), batasHari: angka('batasHari'), notaMin: angka('notaMin'), fotoWajib: k ? k.fotoWajib === true : KS_BAWAAN.fotoWajib, dariOwner: !!k };
}
// UK-9 (perburuan bug 2 Des 2026): uang keluar LEWAT AMPLOP LABA tersimpan "dari laci" (amplop → laci → keluar), jadi dulu ikut kas kecil: batas harian
// termakan & "nota belum beres", padahal saat dicatat kas kecil tidak diperiksa (amplop bukan kas kecil, A37). Tanda `lewatAmplop` (susunKeluar) — catatan
// lama tanpa tanda dikenali dari pasangan amplopLaba 'amk-' + id-nya (lewatAmplop).
const ksIdAmplop = () => ingatPerVersi('ksIdAmplop', () => { const s = {}; ambilAmplopLaba().forEach((a) => { const id = String((a && a.id) || ''); if (id.indexOf('amk-') === 0) s[id.slice(4)] = true; }); return s; });
/** Catatan pengeluaranHarian ini ikut kas kecil? (untuk toko / karyawan, dari laci — bukan lewat amplop laba —, bukan catatan otomatis / tagihan bulanan) */
export const ksKena = (h) => !!h && h.kategori === 'toko' && String(h.dari || 'laci') === 'laci' && !h.lewatAmplop && !ksIdAmplop()[String(h.id)] && !h.mdr && !h.dariBayarBon && !h.dariPindah && !h.dariTutup && !/\(bulanan\)$/.test(String(h.keterangan || ''));
/** Kas kecil terpakai hari `iso` (Σ catatan yang kena), tanpa catatan ber-id `kecuali`. */
export function ksTerpakai(iso, kecuali) { return ambilPengeluaranHarian().filter((h) => h.tanggal === iso && ksKena(h) && String(h.id) !== String(kecuali === undefined ? '' : kecuali)).reduce((a, h) => a + (Number(h.nominal) || 0), 0); }
/** Pemeriksaan satu uang keluar n rupiah hari iso (terpakai = sebelum catatan ini). → { batasCatatan, batasHari, terpakai, sesudah, sisa, lewatCatatan, lewatHari, perluNota, fotoWajib, teks } */
export function ksPeriksa(n, iso, kecuali) {
  const A = aturKasKecil(); const terpakai = ksTerpakai(iso, kecuali); const sesudah = terpakai + n;
  const lewatCatatan = A.batasCatatan > 0 && n > A.batasCatatan; const lewatHari = A.batasHari > 0 && sesudah > A.batasHari;
  const perluNota = A.notaMin > 0 && n >= A.notaMin;
  const teks = (lewatCatatan ? 'Lewat batas kas kecil per catatan ' + RP(A.batasCatatan) + ' (catatan ini ' + RP(n) + ')' : '') + (lewatCatatan && lewatHari ? ' · ' : '')
    + (lewatHari ? 'kas kecil hari ini jadi ' + RP(sesudah) + ' — lewat batas sehari ' + RP(A.batasHari) : '');
  return { atur: A, batasCatatan: A.batasCatatan, batasHari: A.batasHari, terpakai, sesudah, sisa: A.batasHari > 0 ? A.batasHari - terpakai : null, lewatCatatan, lewatHari, lewat: lewatCatatan || lewatHari, perluNota, fotoWajib: A.fotoWajib, teks };
}
/** Ringkasan kas kecil hari iso (Dasbor & Uang): terpakai, batas, sisa (null = batas harian mati), catatan yang notanya belum beres. */
export function ksHari(iso) {
  const A = aturKasKecil(); const isi = ambilPengeluaranHarian().filter((h) => h.tanggal === iso && ksKena(h));
  const terpakai = isi.reduce((a, h) => a + (Number(h.nominal) || 0), 0); const belum = isi.filter((h) => ksNotaKurang(h, A));
  return { iso, atur: A, terpakai, n: isi.length, batas: A.batasHari, sisa: A.batasHari > 0 ? A.batasHari - terpakai : null, lewat: A.batasHari > 0 && terpakai > A.batasHari, nNotaKurang: belum.length, rpNotaKurang: belum.reduce((a, h) => a + (Number(h.nominal) || 0), 0),
    teks: (A.batasHari > 0 ? 'Kas kecil hari ini ' + RP(terpakai) + ' dari batas ' + RP(A.batasHari) + (terpakai > A.batasHari ? ' — LEWAT ' + RP(terpakai - A.batasHari) : ' · sisa ' + RP(A.batasHari - terpakai)) : 'Kas kecil hari ini ' + RP(terpakai) + ' (batas harian mati)')
      + (belum.length ? ' · ' + belum.length + ' catatan notanya belum beres' : '') };
}
/** Nota satu catatan kas kecil belum beres? (≥ notaMin dan: belum ditandai · "tanpa" tanpa alasan · "ada" tanpa foto padahal foto diwajibkan) */
export function ksNotaKurang(h, A0) {
  const A = A0 || aturKasKecil(); if (!ksKena(h) || !(A.notaMin > 0) || !((Number(h.nominal) || 0) >= A.notaMin)) return '';
  if (h.nota !== 'ada' && h.nota !== 'tanpa') return 'nota belum ditandai';
  if (h.nota === 'tanpa' && !String(h.alasanNota || '').trim()) return 'tanpa nota, alasan belum ditulis';
  if (h.nota === 'ada' && A.fotoWajib && !(Array.isArray(h.fotoNota) && h.fotoNota.length)) return 'foto nota belum ada';
  return '';
}
/** Simpan aturan kas kecil — dokumen aturanToko/uangKeluar yang SAMA, kolom lain dibawa apa adanya. isi = { batasCatatan, batasHari, notaMin, fotoWajib } (teks; kosong = 0 = mati). */
export function susunAturKasKecil(isi, w) {
  const baca = (k, nama) => { const v = isi ? isi[k] : ''; if (ugKosong(v)) return { n: 0 }; const n = ugAngka(v); return n >= 0 && n <= KS_MAKS ? { n: Math.round(n) } : { tolak: nama + ' harus 0–' + RP(KS_MAKS) + ' (0 / kosong = mati)' }; };
  const c = baca('batasCatatan', 'Batas per catatan'), d = baca('batasHari', 'Batas sehari'), m = baca('notaMin', 'Wajib nota mulai'); const t = c.tolak || d.tolak || m.tolak; if (t) return { tolak: t };
  if (c.n > 0 && d.n > 0 && c.n > d.n) return { tolak: 'Batas per catatan (' + RP(c.n) + ') lebih besar dari batas sehari (' + RP(d.n) + ') — salah satu salah ketik?' };
  const kasKecil = { batasCatatan: c.n, batasHari: d.n, notaMin: m.n, fotoWajib: !!(isi && isi.fotoWajib === true) };
  const lama = ugAturDok('uangKeluar') || {}; const data = Object.assign({}, lama, { id: 'uangKeluar', tanggal: w.tanggal, jam: w.jam, kasKecil });
  return { dokumen: [{ koleksi: 'aturanToko', data }], patch: { aturKs: null, kabar: 'Aturan kas kecil disimpan — per catatan ' + (c.n ? RP(c.n) : 'mati') + ' · sehari ' + (d.n ? RP(d.n) : 'mati') + ' · wajib nota mulai ' + (m.n ? RP(m.n) : 'mati') + ' · foto nota ' + (kasKecil.fotoWajib ? 'WAJIB' : 'tidak wajib'), kabarAwas: false } };
}
/** Tandai nota satu catatan yang sudah tersimpan (titipan tablet / catatan lama): nota 'ada' | 'tanpa', alasan, foto baru (id fotoBon yang sudah tertulis). Owner saja (rules: ubah pengeluaranHarian = owner, bulan belum terkunci). */
export function susunTandaNota(id, nota, alasan, fotoId, w) {
  const h = ambilPengeluaranHarian().find((x) => String(x.id) === String(id)); if (!h) return { tolak: 'Catatan uang keluarnya tidak ditemukan' };
  if (nota !== 'ada' && nota !== 'tanpa') return { tolak: 'Pilih: ada nota kertas, atau tanpa nota' };
  const al = String(alasan || '').trim(); if (nota === 'tanpa' && al.length < 3) return { tolak: 'Tanpa nota — tulis alasannya dulu' };
  const foto = (Array.isArray(h.fotoNota) ? h.fotoNota.slice() : []).concat(fotoId !== undefined && fotoId !== null && String(fotoId) !== '' ? [String(fotoId)] : []).filter((x, i, a) => a.indexOf(x) === i);
  const A = aturKasKecil(); if (nota === 'ada' && A.fotoWajib && ksKena(h) && A.notaMin > 0 && (Number(h.nominal) || 0) >= A.notaMin && !foto.length) return { tolak: 'Foto nota diwajibkan (Atur kas kecil) — foto notanya dulu' };
  const data = Object.assign({}, h, { nota, notaDitandai: w.tanggal + ' ' + w.jam }); if (nota === 'tanpa') { data.alasanNota = al.slice(0, 80); } else { delete data.alasanNota; } if (foto.length) data.fotoNota = foto;
  return { dokumen: [{ koleksi: 'pengeluaranHarian', data }], patch: { notaBuka: null, kabar: 'Nota ' + (h.keterangan || 'catatan') + ' ' + RP(Number(h.nominal) || 0) + ' ditandai ' + (nota === 'ada' ? 'ADA' + (foto.length ? ' · ' + foto.length + ' foto' : '') : 'TANPA nota · ' + al), kabarAwas: false } };
}

// ==================== K1 · CATAT UANG KELUAR ====================
export const TAB_KELUAR = [['hari', 'Hari ini'], ['catat', 'Catat'], ['tagihan', 'Tagihan']];
export const ATUR_KELUAR_BAWAAN = { perluToko: [], perluKaryawan: [], perluPribadi: [], bulanan: [], aman: 0, alasan: ['Mendesak keluarga', 'Sudah diperhitungkan', 'Ditutup dari laba bulan depan'] };
// bawaan bila catatan kosong: 'karyawan' = yang dinikmati karyawan di luar upah (owner 27 Sep: kopi, rokok, makan dari warung); bahan mentah untuk memasak = toko
const UK_PERLU_UMUM = { toko: ['Bensin antar', 'Upah bongkar', 'Kebutuhan masak', 'Tali & plastik', 'Lain-lain'], karyawan: ['Kopi', 'Rokok', 'Makan dari warung', 'Lain-lain'], pribadi: ['Belanja dapur', 'Keperluan keluarga', 'Lain-lain'] };
/** Keperluan yang TERUKUR dari catatan: keterangan yang paling sering dipakai (dan nominal biasanya = median), bukan daftar karangan. kategori = toko | karyawan | owner. */
export function perluTerukur(kategori) {
  const cocokK = (h) => (kategori === 'owner' ? h.kategori === 'owner' : (h.kategori === 'toko' || h.kategori === 'tokoDompet') && (kategori === 'karyawan' ? h.untuk === 'karyawan' : h.untuk !== 'karyawan'));
  const k = {}; ambilPengeluaranHarian().forEach((h) => { if (cocokK(h) && h.keterangan) { const nm = String(h.keterangan).trim().replace(/\s*\((bulanan|dari .*)\)$/i, ''); const kk = nm.toLowerCase(); if (!kk || /^potongan qris|^biaya admin/.test(kk)) return; if (!k[kk]) k[kk] = { nama: nm, n: 0, nominal: [] }; k[kk].n += 1; k[kk].nominal.push(Number(h.nominal) || 0); } });
  const urut = Object.keys(k).map((x) => k[x]).sort((a, b) => b.n - a.n).slice(0, 6);
  if (!urut.length) return UK_PERLU_UMUM[kategori === 'toko' ? 'toko' : kategori === 'karyawan' ? 'karyawan' : 'pribadi'].map((nama) => ({ nama, biasa: 0 }));
  return urut.map((x) => { const s = x.nominal.slice().sort((a, b) => a - b); const med = s.length ? s[Math.floor((s.length - 1) / 2)] : 0; return { nama: x.nama, biasa: x.n >= 3 ? Math.round(med / 1000) * 1000 : 0 }; });
}
export function aturKeluar(iso) {
  const a = ugAturDok('uangKeluar') || {}; const daftar = (arr, ganti) => (Array.isArray(arr) && arr.length ? arr.filter((x) => x && String(x.nama || '').trim()).map((x) => ({ nama: String(x.nama).trim(), biasa: Math.max(0, Math.round(Number(x.biasa) || 0)) })) : ganti);
  const amanOwner = isFinite(Number(a.aman)) && Number(a.aman) > 0 ? Math.round(Number(a.aman)) : 0;
  const laba = iso ? ugLabaBersih(ugAwalBulan(iso), iso).labaBersih : 0;
  return { perluToko: daftar(a.perluToko, perluTerukur('toko')), perluKaryawan: daftar(a.perluKaryawan, perluTerukur('karyawan')), perluPribadi: daftar(a.perluPribadi, perluTerukur('owner')), bulanan: daftar(a.bulanan, []), alasan: Array.isArray(a.alasan) && a.alasan.length ? a.alasan.map(String) : ATUR_KELUAR_BAWAAN.alasan,
    aman: amanOwner || Math.max(0, laba), amanDariLaba: !amanOwner, labaBulan: laba, dariOwner: !!ugAturDok('uangKeluar'), terukurToko: !(Array.isArray(a.perluToko) && a.perluToko.length), terukurKaryawan: !(Array.isArray(a.perluKaryawan) && a.perluKaryawan.length), terukurPribadi: !(Array.isArray(a.perluPribadi) && a.perluPribadi.length) };
}
/** Daftar keperluan menurut tujuan (toko · karyawan · pribadi). */
export const perluUntuk = (A, untuk) => (untuk === 'karyawan' ? A.perluKaryawan : untuk === 'pribadi' ? A.perluPribadi : A.perluToko);
export function susunAturKeluar(isi, w) {
  const daftar = (arr, nama) => { const out = []; let salah = ''; (Array.isArray(arr) ? arr : []).forEach((x) => { const nm = String((x && x.nama) || '').trim(); const n = ugAngka(x && x.biasa); if (!nm && !(n > 0)) return; if (!nm) { salah = nama + ': ada baris bernominal ' + RP(n) + ' tanpa nama'; return; } out.push({ nama: nm.slice(0, 40), biasa: Math.max(0, Math.round(n)) }); }); return { out, salah }; };
  const t = daftar(isi.perluToko, 'Keperluan toko'), ky = daftar(isi.perluKaryawan, 'Keperluan karyawan'), p = daftar(isi.perluPribadi, 'Keperluan pribadi'), b = daftar(isi.bulanan, 'Tagihan bulanan');
  const salah = t.salah || ky.salah || p.salah || b.salah; if (salah) return { tolak: salah };
  // satu nama tidak boleh hidup di dua tujuan — tombol rutinnya jadi bermakna ganda
  const kembar = t.out.map((x) => x.nama.toLowerCase()).filter((nm) => ky.out.some((y) => y.nama.toLowerCase() === nm)); if (kembar.length) return { tolak: '"' + kembar[0] + '" ada di keperluan toko DAN karyawan — pilih salah satu tujuannya' };
  const aman = ugKosong(isi.aman) ? 0 : ugAngka(isi.aman); if (aman < 0) return { tolak: 'Batas aman tidak boleh minus' };
  const alasan = (Array.isArray(isi.alasan) ? isi.alasan : []).map((x) => String(x || '').trim()).filter(Boolean).slice(0, 8);
  // owner 26 Nov 2026: aturan kas kecil tinggal di dokumen yang sama — dibawa, tidak ikut terhapus saat aturan uang keluar disimpan
  const ksLama = (ugAturDok('uangKeluar') || {}).kasKecil;
  return { dokumen: [{ koleksi: 'aturanToko', data: Object.assign({ id: 'uangKeluar', tanggal: w.tanggal, jam: w.jam, perluToko: t.out, perluKaryawan: ky.out, perluPribadi: p.out, bulanan: b.out, aman: Math.round(aman), alasan: alasan.length ? alasan : ATUR_KELUAR_BAWAAN.alasan }, ksLama ? { kasKecil: ksLama } : {}) }],
    patch: { aturK: null, kabar: 'Aturan uang keluar disimpan — ' + t.out.length + ' keperluan toko · ' + ky.out.length + ' karyawan · ' + p.out.length + ' pribadi · ' + b.out.length + ' tagihan tambahan · batas aman ' + (aman > 0 ? RP(aman) : 'ikut laba bersih bulan ini sampai hari ini'), kabarAwas: false } };
}
/** Empat arti — satu tempat, dibaca layar dan buktinya. untuk = toko | karyawan | pribadi (karyawan = biaya toko yang dipilah untuk karyawan; laba turun sama besar). */
export function artiKeluar(untuk, dari, n, sbgKasbon) {
  const k = ugNamaTempat(dari); const ky = untuk === 'karyawan';
  if (sbgKasbon) return { sel: 'kasbon', cap: 'kasbon owner', judul: 'Kasbon owner', a: k + ' berkurang ' + RP(n), b: 'laba tidak berubah, ambil pribadi tidak bertambah', c: 'owner berutang ' + RP(n) + ' ke toko — wajib dikembalikan' };
  if ((untuk === 'toko' || ky) && dari !== 'dompet') return { sel: 'beban', cap: ky ? 'untuk karyawan' : 'biaya toko', judul: ky ? 'Untuk karyawan (biaya toko)' : 'Biaya toko', a: k + ' berkurang ' + RP(n), b: 'laba berkurang ' + RP(n), c: ky ? 'dipilah sebagai biaya karyawan di luar upah' : '' };
  if (untuk === 'toko' || ky) return { sel: 'utang', cap: ky ? 'untuk karyawan · berutang' : 'toko berutang', judul: ky ? 'Untuk karyawan — toko berutang ke owner' : 'Toko berutang ke owner', a: 'uang toko tidak berkurang', b: 'laba berkurang ' + RP(n), c: 'toko berutang ' + RP(n) + ' ke owner' + (ky ? ' · dipilah sebagai biaya karyawan' : '') };
  if (dari !== 'dompet') return { sel: 'prive', cap: 'ambil pribadi', judul: 'Ambil pribadi (prive)', a: k + ' berkurang ' + RP(n), b: 'laba TIDAK berubah', c: 'ini uang pribadi owner, bukan biaya toko' };
  return { sel: 'luar', cap: 'bukan urusan toko', judul: 'Tidak masuk catatan toko', a: 'uang toko tidak tersentuh', b: 'laba tidak berubah', c: 'tidak ada yang ditulis' };
}
/** Periksa isian K1: D = { untuk: toko|karyawan|pribadi, dari: laci|brankas|rekening|dompet, perlu, ketik, catatan }. */
export function hitungKeluar(D, kini) {
  const iso = hariIniIso(kini); const A = aturKeluar(iso); const S = ugIsiSekarang(); const n = Math.round(ugAngka(D.ketik)); const A4 = artiKeluar(D.untuk, D.dari, n, false);
  const P = priveBulan(iso); const sisaAman = A.aman - P.total;
  const daftarPerlu = perluUntuk(A, D.untuk); const perlu = daftarPerlu.find((p) => p.nama === D.perlu) || (D.perlu && String(D.perlu).trim() ? { nama: String(D.perlu).trim(), biasa: 0 } : null);
  let tolak = ''; let cukup = { boleh: true, teks: '' };
  if (!(n > 0)) tolak = 'Isi nominalnya dulu'; else if (!perlu) tolak = 'Pilih untuk apa';
  else if (D.dari !== 'dompet') { cukup = ugCukup(S, D.dari, n); if (!cukup.boleh) tolak = cukup.teks; }
  const lewatAman = !tolak && A4.sel === 'prive' && n > Math.max(0, sisaAman);
  // owner 26 Nov 2026 (A37): kas kecil — uang keluar untuk toko / karyawan dari LACI. Lewat batas = alasan wajib; ≥ notaMin = nota wajib ditandai; foto bila diwajibkan.
  const ks = A4.sel === 'beban' && D.dari === 'laci' && n > 0 ? ksPeriksa(n, iso) : null;
  const notaPilih = D.nota === 'ada' || D.nota === 'tanpa' ? D.nota : '';
  if (!tolak && ks) {
    if (ks.lewat && String(D.alasanKas || '').trim().length < 3) tolak = ks.teks + ' — tulis alasannya dulu';
    else if (ks.perluNota && !notaPilih) tolak = 'Catatan ≥ ' + RP(ks.atur.notaMin) + ': pilih "ada nota" atau "tanpa nota"';
    else if (notaPilih === 'tanpa' && String(D.alasanNota || '').trim().length < 3) tolak = 'Tanpa nota — tulis alasannya dulu';
    else if (notaPilih === 'ada' && ks.perluNota && ks.fotoWajib && !D.fotoSiap) tolak = 'Foto notanya dulu (foto nota diwajibkan di Atur kas kecil)';
  }
  return { n, arti: A4, perlu, tolak, lewatAman, sisaAman, aman: A.aman, amanDariLaba: A.amanDariLaba, priveTerpakai: P.total, takTerperiksa: !!cukup.takTerperiksa, catatanCukup: cukup.takTerperiksa ? cukup.teks : '', S, atur: A, ks, notaPilih,
    priveTeks: A.amanDariLaba && A.labaBulan <= 0 ? 'Ambil pribadi bulan ini ' + RP(P.total) + ' — bulan ini belum ada laba bersih (' + RP(A.labaBulan) + '), jadi setiap ambil pribadi berjalan dari modal; batas aman bisa disetel di Atur'
      : sisaAman >= 0 ? 'Ambil pribadi bulan ini ' + RP(P.total) + ' · batas aman ' + RP(A.aman) + (A.amanDariLaba ? ' (= laba bersih bulan ini sampai hari ini)' : '') + ' · sisa ' + RP(sisaAman) : 'Ambil pribadi bulan ini ' + RP(P.total) + ' — sudah LEWAT ' + RP(-sisaAman) + ' dari batas aman ' + RP(A.aman) + (A.amanDariLaba ? ' (= laba bersih bulan ini sampai hari ini)' : ''),
    lewatTeks: lewatAman ? 'Ambil pribadi ' + RP(n) + ' ini membuat bulan ini lewat ' + RP(n - Math.max(0, sisaAman)) + ' dari batas aman ' + RP(A.aman) + '.' : '', kasbonTeks: (function () { const K = artiKeluar(D.untuk, D.dari, n, true); return K.a + ' · ' + K.b + ' · ' + K.c; })() };
}
/** Susun dokumennya. pilihan = { jadiKasbon: true } | { alasan: '…' } | null. */
export function susunKeluar(D, w, pilihan) {
  const H = hitungKeluar(D, ugKiniDari(w)); if (H.tolak) return { tolak: H.tolak };
  const P = pilihan || {}; const ket = H.perlu.nama + (D.catatan && String(D.catatan).trim() ? ' — ' + String(D.catatan).trim().slice(0, 60) : '');
  if (H.lewatAman && !P.jadiKasbon && !P.alasan) return { tolak: H.lewatTeks + ' Catat sebagai kasbon owner, atau pilih alasannya.', perluYakin: 'aman' };
  if (H.arti.sel === 'luar') return { dokumen: [], patch: { kabar: 'Tidak masuk catatan toko — uang pribadi dari dompet sendiri. Tidak ada yang ditulis.', kabarAwas: false, ketik: '', perlu: '' } };
  if (P.jadiKasbon) {
    const lewatK = D.dari === TEMPAT_AMPLOP;
    const data = { id: w.idUnik(), tipe: 'ambil', namaPegawai: NAMA_KASBON_OWNER, owner: true, nominal: H.n, tanggal: w.tanggal, jam: w.jam, catatan: ket, dari: lewatK ? 'laci' : D.dari };
    const rk = { dokumen: [{ koleksi: 'kasbonMutasi', data }], urung: [{ koleksi: 'kasbonMutasi', id: data.id }], patch: { kabar: 'Tercatat · Kasbon owner ' + RP(H.n) + ' dari ' + ugNamaTempat(D.dari) + ' — owner berutang ke toko, ambil pribadi tidak bertambah', kabarAwas: false, ketik: '', perlu: '', paksa: null } };
    return lewatK ? lewatAmplop(rk, H.n, w, data.id, 'Kasbon owner — ' + ket) : rk;
  }
  const lewat = D.dari === TEMPAT_AMPLOP; const dariTulis = lewat ? 'laci' : D.dari;   // owner 17 Nov: amplop → catatan dari laci + amplopLaba ambil (lewatAmplop)
  const kategori = H.arti.sel === 'beban' ? 'toko' : H.arti.sel === 'utang' ? 'tokoDompet' : 'owner';
  // owner 26 Nov 2026: foto nota ditulis DULU (koleksi fotoBon, idBon 'uk-' + id catatan) — id catatannya dipesan layar sebelum foto dikirim (D.idDok)
  const idDok = D.fotoId && D.idDok !== undefined && D.idDok !== null && String(D.idDok) !== '' ? D.idDok : w.idUnik();
  const data = { id: idDok, kategori, tanggal: w.tanggal, keterangan: ket, nominal: H.n, jam: w.jam };
  if (kategori !== 'owner') data.untuk = D.untuk === 'karyawan' ? 'karyawan' : 'toko';   // putaran 29: tujuan dipilah; pribadi tetap bentuk lama
  if (D.dari !== 'dompet') data.dari = dariTulis;
  if (lewat) data.lewatAmplop = true;   // UK-9: uangnya dari amplop laba — bukan kas kecil laci (ksKena)
  if (P.alasan) { data.alasanAman = String(P.alasan).trim().slice(0, 80); }
  if (H.ks) {   // kas kecil (A37): kolom baru hanya pada catatan yang kena
    if (H.ks.lewat) data.alasanKasKecil = String(D.alasanKas || '').trim().slice(0, 80);
    if (H.notaPilih) { data.nota = H.notaPilih; if (H.notaPilih === 'tanpa') data.alasanNota = String(D.alasanNota || '').trim().slice(0, 80); }
    if (H.notaPilih === 'ada' && D.fotoId) data.fotoNota = [String(D.fotoId)];
  }
  const A4 = H.arti;
  const rk = { dokumen: [{ koleksi: 'pengeluaranHarian', data }], urung: [{ koleksi: 'pengeluaranHarian', id: data.id }],
    patch: { kabar: 'Tercatat · ' + A4.judul + ' ' + RP(H.n) + ' — ' + A4.a + ' · ' + A4.b + (A4.c ? ' · ' + A4.c : '') + (H.takTerperiksa ? ' · ' + H.catatanCukup : '')
      + (H.ks ? ' · kas kecil hari ini ' + RP(H.ks.sesudah) + (H.ks.batasHari > 0 ? ' dari ' + RP(H.ks.batasHari) : '') + (H.notaPilih ? ' · nota ' + (H.notaPilih === 'ada' ? 'ada' + (data.fotoNota ? ' + foto' : '') : 'TIDAK ada') : '') : ''), kabarAwas: false, ketik: '', perlu: '', catatan: '', paksa: null } };
  return lewat ? lewatAmplop(rk, H.n, w, data.id, A4.judul + ' — ' + ket) : rk;
}
export function susunUrungKeluar(urung) {
  if (!urung || !urung.length) return { tolak: 'Tidak ada yang bisa dibatalkan' };
  return { hapus: urung.slice(), patch: { kabar: 'Dibatalkan — catatan tadi dicabut, tidak ada yang berubah', kabarAwas: false, urung: null } };
}
/** Titipan dari tablet: uang keluar yang menunggu owner (koleksi persetujuan). Bentuk lama untuk layar Uang + kolom titipan-logika (tpBaris). */
export function titipanKeluar() {
  // owner 26 Nov 2026 (A37): titipan untuk toko / karyawan = kas kecil (keluar dari laci) — lewat batas ditandai merah sebelum owner menyetujui
  return tpMenunggu().filter((b) => !b.pesan).map((b) => Object.assign({}, b, { oleh: b.dari, n: b.nominal, dari: 'laci', teks: b.teks || b.ringkas,
    ks: b.jenis === 'toko' || b.jenis === 'karyawan' ? ksPeriksa(Number(b.nominal) || 0, String(b.tanggal || '')) : null }));
}
/** Putus satu titipan uang keluar — SATU PINTU dengan papan Persetujuan (titipan-logika tpSusunPutus). isi = betulan owner { nominal, teks, jenis, nama }. */
export function susunPutusTitipan(id, setuju, alasan, w, isi) {
  return tpSusunPutus(id, setuju ? 'setuju' : 'tolak', setuju ? (isi || {}) : { alasan }, w);
}
/** Buku hari ini: semua uang keluar (harian toko/owner/tokoDompet + kasbon owner) bertanggal iso, terbaru di atas. */
export function bukuKeluar(iso) {
  const rows = []; const KS = aturKasKecil();
  ambilPengeluaranHarian().forEach((h) => { if (h.tanggal !== iso) return; const sel = h.kategori === 'tokoDompet' ? 'utang' : h.kategori === 'owner' ? 'prive' : 'beban'; const untuk = ugUntukDok(h); const A = artiKeluar(untuk || 'toko', h.kategori === 'tokoDompet' ? 'dompet' : (h.dari || 'laci'), Number(h.nominal) || 0, false);
    rows.push({ id: String(h.id), koleksi: 'pengeluaranHarian', jam: h.jam || '', ket: h.keterangan || '', n: Number(h.nominal) || 0, sel, untuk, cap: untuk || sel === 'prive' ? A.cap : A.cap + ' · tanpa tujuan', dari: h.kategori === 'tokoDompet' ? 'dompet owner' : ugNamaTempat(h.dari || 'laci').toLowerCase() + (h.dari ? '' : ' (dianggap)'), oleh: h.oleh || '', alasan: h.alasanAman || '', otomatis: !!(h.dariBayarBon || h.dariPindah || h.mdr || h.dariTutup),
      // owner 26 Nov 2026 (A37): nota kas kecil — tanda, alasan, foto, dan yang belum beres (bisa ditandai sesudahnya: susunTandaNota)
      ks: ksKena(h), nota: h.nota || '', alasanNota: h.alasanNota || '', alasanKas: h.alasanKasKecil || '', foto: Array.isArray(h.fotoNota) ? h.fotoNota.slice() : [], notaKurang: ksNotaKurang(h, KS) }); });
  ambilKasbonMutasi().forEach((m) => { if (m.tanggal !== iso || m.tipe !== 'ambil' || !ugKasbonOwner(m)) return; rows.push({ id: String(m.id), koleksi: 'kasbonMutasi', jam: m.jam || '', ket: m.catatan || 'Kasbon owner', n: Number(m.nominal) || 0, sel: 'kasbon', untuk: '', cap: 'kasbon owner', dari: ugNamaTempat(m.dari || 'laci').toLowerCase(), oleh: m.oleh || '', alasan: '', otomatis: false }); });
  rows.sort((a, b) => String(b.jam).localeCompare(String(a.jam)) || String(b.id).localeCompare(String(a.id)));
  const j = { beban: 0, utang: 0, prive: 0, kasbon: 0, karyawan: 0 }; rows.forEach((r) => { j[r.sel] += r.n; if (r.untuk === 'karyawan') j.karyawan += r.n; });
  const laci = rows.filter((r) => r.dari.indexOf('laci') === 0).reduce((a, r) => a + r.n, 0);
  return { rows, jumlah: j, n: rows.length, keluarLaci: laci, total: rows.reduce((a, r) => a + r.n, 0) };
}
/** Tagihan bulanan bulan `iso`: empat pos mesin lama (dibagi rata per hari di laba) + tagihan tambahan owner (dicatat sebagai belanja harian hari itu). */
export function tagihanBulan(iso) {
  const bulan = String(iso).slice(0, 7); const A = aturKeluar(); const dok = ambilBiayaBulanan().find((b) => b.bulan === bulan) || null; const out = [];
  const bulanLalu = ambilBiayaBulanan().filter((b) => b.bulan < bulan).sort((a, b) => b.bulan.localeCompare(a.bulan)).slice(0, 3);
  POS_BIAYA_BULANAN.forEach((pos) => { const n = dok ? Number(dok[pos.kunci]) || 0 : 0; const tgl = dok ? ((dok.tanggalBayarPos || {})[pos.kunci] || (dok.tanggalBayarPos ? '' : (dok.tanggalBayar || ''))) : '';
    const lalu = bulanLalu.map((b) => Number(b[pos.kunci]) || 0).filter((x) => x > 0).sort((a, b) => a - b); const biasa = lalu.length ? lalu[Math.floor((lalu.length - 1) / 2)] : 0;
    out.push({ kunci: pos.kunci, nama: pos.label, jenis: 'pos', lunas: n > 0 && !!tgl, n, tanggal: tgl, biasa, tercatatTanpaTanggal: n > 0 && !tgl, dari: dok && dok.dariPos ? dok.dariPos[pos.kunci] || '' : '' }); });
  A.bulanan.forEach((t) => { const h = ambilPengeluaranHarian().find((x) => x.kategori === 'toko' && String(x.tanggal || '').slice(0, 7) === bulan && x.keterangan === t.nama + ' (bulanan)') || null;
    out.push({ kunci: 'tambahan:' + t.nama, nama: t.nama, jenis: 'tambahan', lunas: !!h, n: h ? Number(h.nominal) || 0 : 0, tanggal: h ? h.tanggal : '', biasa: t.biasa, tercatatTanpaTanggal: false, dari: h ? h.dari || '' : '' }); });
  const belum = out.filter((t) => !t.lunas); return { bulan, daftar: out, belum, nBelum: belum.length, perkiraan: belum.reduce((a, t) => a + (t.biasa || 0), 0), namaBulan: namaBulanPanjang(bulan + '-01'), dok };
}
/** Bayar satu tagihan: pos mesin lama → dokumen biayaBulanan bulan itu (digabung, tanggal per pos); tambahan → belanja harian "<nama> (bulanan)". */
export function susunBayarTagihan(kunci, ketik, dari, w) {
  const T = tagihanBulan(w.tanggal); const t = T.daftar.find((x) => x.kunci === kunci); if (!t) return { tolak: 'Tagihan tidak dikenal' };
  if (t.lunas) return { tolak: t.nama + ' sudah dibayar ' + tanggalPendek(t.tanggal) + ' bulan ini' };
  const n = Math.round(ugKosong(ketik) ? t.biasa : ugAngka(ketik)); if (!(n > 0)) return { tolak: 'Ketik jumlahnya — belum ada nominal biasanya untuk ' + t.nama };
  if (!TEMPAT_UANG.some((x) => x[0] === dari)) return { tolak: 'Uangnya dari mana — laci, brankas, atau rekening?' };
  const S = ugIsiSekarang(); const c = ugCukup(S, dari, n); if (!c.boleh) return { tolak: c.teks };
  if (t.jenis === 'tambahan') { const data = { id: w.idUnik(), kategori: 'toko', untuk: 'toko', tanggal: w.tanggal, jam: w.jam, keterangan: t.nama + ' (bulanan)', nominal: n, dari };
    return { dokumen: [{ koleksi: 'pengeluaranHarian', data }], urung: [{ koleksi: 'pengeluaranHarian', id: data.id }], patch: { kabar: t.nama + ' dibayar ' + RP(n) + ' dari ' + ugNamaTempat(dari) + ' — dicatat sebagai belanja harian hari ini (laba hari ini)' + (c.takTerperiksa ? ' · ' + c.teks : ''), kabarAwas: false, bayarT: null } }; }
  const lama = T.dok || { id: T.bulan, bulan: T.bulan }; const data = Object.assign({}, lama, { id: T.bulan, bulan: T.bulan });
  // dokumen lama bertanggal tunggal (tanggalBayar): saat berpindah ke peta per pos, SEMUA pos yang sudah bernilai dibawa tanggalnya — kalau tidak, pos lain mendadak "belum dibayar" dan kas bergeser
  const peta = Object.assign({}, lama.tanggalBayarPos || {}); if (!lama.tanggalBayarPos && lama.tanggalBayar) { POS_BIAYA_BULANAN.forEach((p) => { if (Number(lama[p.kunci]) > 0) peta[p.kunci] = lama.tanggalBayar; }); if (Number(lama.gaji) > 0) peta.gaji = lama.tanggalBayar; }
  peta[t.kunci] = w.tanggal; data.tanggalBayarPos = peta; data[t.kunci] = n; data.dariPos = Object.assign({}, lama.dariPos || {}, { [t.kunci]: dari });
  // owner 23 Nov 2026 (Riwayat & batal tagihan): jam bayar per pos — membatalkannya membetulkan penutupan yang memuatnya (bukan selalu tutup pertama hari itu)
  if (w.jam) data.jamBayarPos = Object.assign({}, lama.jamBayarPos || {}, { [t.kunci]: String(w.jam) });
  ['akses', 'keamanan', 'listrik', 'internet'].forEach((k) => { if (data[k] === undefined) data[k] = 0; }); if (data.gaji === undefined) data.gaji = 0; if (data.gajiHariOrang === undefined) data.gajiHariOrang = 0; if (!Array.isArray(data.rincianGaji)) data.rincianGaji = [];
  return { dokumen: [{ koleksi: 'biayaBulanan', data }], patch: { kabar: t.nama + ' ' + T.namaBulan + ' dibayar ' + RP(n) + ' dari ' + ugNamaTempat(dari) + ' — uang keluar hari ini; di laba dibagi rata per hari sebulan (mesin lama)' + (c.takTerperiksa ? ' · ' + c.teks : ''), kabarAwas: false, bayarT: null } };
}

// ==================== K4 · PINDAH UANG ====================
// owner 26 Nov 2026 (A84, "brankas lewat batas"): SETOR KE BANK — ingatkan bila isi brankas lewat setorBatas; tombol rutin "Setor ke bank" memindah brankas → rekening
// menyisakan setorSisa. Dua angka setelan owner (0 = pengingat mati). Alasannya "Setor ke bank" (pilihan yang sudah ada) — setoran = pindahUang ke rekening.
export const ATUR_PINDAH_BAWAAN = { jaga: 500000, alasan: ['Amankan ke brankas', 'Isi laci untuk kembalian', 'Setor ke bank', 'Tarik tunai dari bank', 'Lain-lain'], setorBatas: 20000000, setorSisa: 10000000 };
export const UG_SETOR_ALASAN = 'Setor ke bank';
export function aturPindah() {
  const a = ugAturDok('pindahUang') || {}; const jaga = isFinite(Number(a.jaga)) && Number(a.jaga) >= 0 ? Math.round(Number(a.jaga)) : ATUR_PINDAH_BAWAAN.jaga;
  const rp = (k) => (isFinite(Number(a[k])) && Number(a[k]) >= 0 && Number(a[k]) <= 10000000000 && a[k] !== null && a[k] !== '' && a[k] !== undefined ? Math.round(Number(a[k])) : ATUR_PINDAH_BAWAAN[k]);
  return { jaga, alasan: Array.isArray(a.alasan) && a.alasan.length ? a.alasan.map(String) : ATUR_PINDAH_BAWAAN.alasan.slice(), admin: aturBon().admin, dariOwner: !!ugAturDok('pindahUang'), setorBatas: rp('setorBatas'), setorSisa: rp('setorSisa') };
}
export function susunAturPindah(isi, w) {
  const A = aturPindah();
  const jaga = ugKosong(isi.jaga) ? A.jaga : ugAngka(isi.jaga); if (!(jaga >= 0) || jaga > 100000000) return { tolak: 'Uang kembalian di laci harus 0–100.000.000' };
  const alasan = (Array.isArray(isi.alasan) ? isi.alasan : []).map((x) => String(x || '').trim()).filter(Boolean).slice(0, 8); if (!alasan.length) return { tolak: 'Pilihan "untuk apa" tidak boleh kosong' };
  // setor ke bank: kosong = angka yang berlaku sekarang; 0 = pengingat mati; sisakan wajib di bawah batas (kalau tidak, setoran tidak pernah membuat brankas di bawah batas)
  const setorBatas = isi.setorBatas === undefined || ugKosong(isi.setorBatas) ? A.setorBatas : ugAngka(isi.setorBatas); const setorSisa = isi.setorSisa === undefined || ugKosong(isi.setorSisa) ? A.setorSisa : ugAngka(isi.setorSisa);
  if (!(setorBatas >= 0) || setorBatas > 10000000000 || !(setorSisa >= 0) || setorSisa > 10000000000) return { tolak: 'Batas & sisa brankas setor ke bank harus 0–10.000.000.000' };
  if (setorBatas > 0 && setorSisa >= setorBatas) return { tolak: 'Sisakan di brankas (' + RP(setorSisa) + ') harus di bawah batas pengingat (' + RP(setorBatas) + ')' };
  const lama = ugAturDok('pindahUang') || {};
  return { dokumen: [{ koleksi: 'aturanToko', data: Object.assign({}, lama, { id: 'pindahUang', tanggal: w.tanggal, jam: w.jam, jaga: Math.round(jaga), alasan, setorBatas: Math.round(setorBatas), setorSisa: Math.round(setorSisa) }) }], patch: { aturP: null, kabar: 'Aturan pindah uang disimpan — uang kembalian di laci ' + RP(jaga) + ' · ' + alasan.length + ' pilihan alasan · setor ke bank ' + (setorBatas > 0 ? 'diingatkan bila brankas lewat ' + RP(setorBatas) + ', sisakan ' + RP(setorSisa) : 'tanpa pengingat') + '. Biaya admin bank diatur di Bon pemasok (satu daftar untuk keduanya).', kabarAwas: false } };
}
/** Setoran ke bank: keadaan brankas terhadap batas owner + setoran terakhir (pindahUang ke rekening dari laci / brankas). */
export function ugSetor() {
  const A = aturPindah(); const S = ugIsiSekarang();
  const akhir = ambilPindahUang().filter((p) => p.ke === 'rekening' && (p.dari === 'brankas' || p.dari === 'laci') && Number(p.nominal) > 0).sort((a, b) => String(b.tanggal + ' ' + (b.jam || '')).localeCompare(String(a.tanggal + ' ' + (a.jam || ''))))[0] || null;
  const dasar = { nyala: A.setorBatas > 0, batas: A.setorBatas, sisakan: A.setorSisa, terakhir: akhir ? { tanggal: akhir.tanggal, n: Number(akhir.nominal) || 0, dari: akhir.dari } : null };
  if (!S.ada) return Object.assign(dasar, { ada: false, lewat: false, n: 0, teks: 'Isi brankas belum bisa dihitung (titik kas belum disetel) — setor ke bank tidak diperiksa' });
  const n = Math.max(0, Math.round(S.brankas - A.setorSisa)); const lewat = dasar.nyala && S.brankas > A.setorBatas;
  return Object.assign(dasar, { ada: true, brankas: S.brankas, lewat, n, teks: (lewat ? 'Brankas ' + RP(S.brankas) + ' — lewat batas ' + RP(A.setorBatas) + ' · setor ' + RP(n) + ' ke rekening, sisakan ' + RP(A.setorSisa) : dasar.nyala ? 'Brankas ' + RP(S.brankas) + ' · diingatkan setor bila lewat ' + RP(A.setorBatas) : 'Brankas ' + RP(S.brankas) + ' · pengingat setor mati')
    + (akhir ? ' · setoran terakhir ' + tanggalPendek(akhir.tanggal) + ' ' + RP(Number(akhir.nominal) || 0) : ' · belum pernah setor tercatat') });
}
/** D = { dari, ke, ketik, alasan, adminI }. */
export function hitungPindah(D) {
  // owner 17 Nov: amplop laba ikut bisa jadi asal / tujuan (dokumen amplopLaba, bukan pindahUang) — tanpa biaya admin (uang amplop tidak lewat bank sendiri)
  const S = ugIsiSekarang(); const A = aturPindah(); const n = Math.round(ugAngka(D.ketik)); const pakaiAdmin = (D.dari === 'rekening' || D.ke === 'rekening') && D.dari !== TEMPAT_AMPLOP && D.ke !== TEMPAT_AMPLOP; const biaya = pakaiAdmin && D.adminI >= 0 ? A.admin[Number(D.adminI)] || null : null; const admin = biaya ? biaya.n : 0;
  let tolak = ''; let cukup = { boleh: true, teks: '' };
  if (!D.dari || !D.ke) tolak = 'Pilih dari mana dan ke mana'; else if (D.dari === D.ke) tolak = 'Dari dan ke tidak boleh sama'; else if (!(n > 0)) tolak = 'Isi nominalnya dulu'; else if (!D.alasan) tolak = 'Pilih untuk apa';
  else { cukup = ugCukup(S, D.dari, n + admin); if (!cukup.boleh) tolak = cukup.teks + (admin ? ' (termasuk biaya admin ' + RP(admin) + ')' : ''); }
  return { n, admin, biaya, pakaiAdmin, tolak, S, atur: A, takTerperiksa: !!cukup.takTerperiksa, catatanCukup: cukup.takTerperiksa ? cukup.teks : '',
    artiA: ugNamaTempat(D.dari) + ' berkurang ' + RP(n + admin) + ' · ' + ugNamaTempat(D.ke) + ' bertambah ' + RP(n),
    artiB: admin ? 'jumlah uang toko berkurang ' + RP(admin) + ' — itu biaya admin bank, masuk biaya toko · laba berkurang ' + RP(admin) : 'jumlah uang toko TIDAK berubah · laba tidak berubah — ini cuma pindah tempat',
    label: tolak || ('PINDAHKAN ' + RP(n) + ' · ' + ugNamaTempat(D.dari) + ' → ' + ugNamaTempat(D.ke)), semua: S.ada && D.dari ? Math.max(0, Math.round((S[D.dari] || 0) - admin)) : 0, sisakan: S.ada && D.dari ? Math.max(0, Math.round((S[D.dari] || 0) - A.jaga - admin)) : 0 };
}
export function susunPindah(D, w) {
  const H = hitungPindah(D); if (H.tolak) return { tolak: H.tolak };
  if (D.dari === TEMPAT_AMPLOP || D.ke === TEMPAT_AMPLOP) {   // owner 17 Nov (butir 4): amplop diambil / diisi owner — satu dokumen amplopLaba
    const ambil = D.dari === TEMPAT_AMPLOP; const a = { id: D.id || ('amp-' + w.idUnik()), tanggal: w.tanggal, jam: w.jam, tipe: ambil ? 'ambil' : 'setor', nominal: H.n, catatan: String(D.alasan).slice(0, 60), dipindahOwner: true };
    if (ambil) a.ke = D.ke; else a.dari = D.dari;
    return { dokumen: [{ koleksi: 'amplopLaba', data: a }], urung: [{ koleksi: 'amplopLaba', id: a.id }], patch: { kabar: RP(H.n) + ' dipindah · ' + ugNamaTempat(D.dari) + ' → ' + ugNamaTempat(D.ke) + ' · jumlah uang toko tetap, laba tidak berubah' + (H.takTerperiksa ? ' · ' + H.catatanCukup : ''), kabarAwas: false, pindah: null } };
  }
  const data = { id: D.id || w.idUnik(), tanggal: w.tanggal, jam: w.jam, dari: D.dari, ke: D.ke, nominal: H.n, alasan: String(D.alasan).slice(0, 60), biayaAdmin: H.admin, adminNama: H.biaya ? H.biaya.nama : '' };
  const dokumen = [{ koleksi: 'pindahUang', data }]; const urung = [{ koleksi: 'pindahUang', id: data.id }];
  if (H.admin > 0) { const adm = { id: w.idUnik(), kategori: 'toko', untuk: 'toko', tanggal: w.tanggal, jam: w.jam, keterangan: 'Biaya admin ' + H.biaya.nama + ' — pindah uang ' + ugNamaTempat(D.dari) + ' → ' + ugNamaTempat(D.ke), nominal: H.admin, dari: D.dari, dariPindah: data.id }; dokumen.push({ koleksi: 'pengeluaranHarian', data: adm }); urung.push({ koleksi: 'pengeluaranHarian', id: adm.id }); }
  return { dokumen, urung, patch: { kabar: RP(H.n) + ' dipindah · ' + ugNamaTempat(D.dari) + ' → ' + ugNamaTempat(D.ke) + (H.admin ? ' · biaya admin ' + RP(H.admin) + ' jadi biaya toko' : ' · jumlah uang toko tetap') + (H.takTerperiksa ? ' · ' + H.catatanCukup : ''), kabarAwas: false, pindah: null } };
}
export function susunUrungPindah(id) {
  const am = ambilAmplopLaba().find((x) => String(x.id) === String(id) && x.dipindahOwner);   // owner 17 Nov: pindah ke/dari amplop
  if (am) return { hapus: [{ koleksi: 'amplopLaba', id: am.id }], patch: { kabar: 'Dibatalkan — ' + RP(Number(am.nominal) || 0) + ' kembali ke ' + (am.tipe === 'ambil' ? 'Amplop laba' : ugNamaTempat(am.dari || 'laci')), kabarAwas: false, urung: null } };
  const p = ambilPindahUang().find((x) => String(x.id) === String(id)); if (!p) return { tolak: 'Catatan pindahnya tidak ditemukan' };
  const hapus = [{ koleksi: 'pindahUang', id: p.id }]; ambilPengeluaranHarian().forEach((h) => { if (String(h.dariPindah || '') === String(p.id)) hapus.push({ koleksi: 'pengeluaranHarian', id: h.id }); });
  return { hapus, patch: { kabar: 'Dibatalkan — ' + RP(Number(p.nominal) || 0) + ' kembali ke ' + ugNamaTempat(p.dari) + (hapus.length > 1 ? ', biaya adminnya ikut dicabut' : ''), kabarAwas: false, urung: null } };
}
/** putaran 29 (Bagian 4): CATAT ISI REKENING menurut m-banking. Tutup hari tidak pernah menghitung rekening (ia hanya memotong MDR), jadi titik kas
 *  rekening bisa 0 = belum pernah diisi — dan transfer ke pemasok akan ditolak "rekening tidak cukup". Ditulis sebagai pengaturan/titikKas (jenis yang
 *  sudah ada) bertanggal KEMARIN: tempat lain = hasil hitung sampai kemarin, tempat yang dicatat = isi yang diketik DIKURANGI gerakan tempat itu hari ini,
 *  supaya gerakan hari ini tetap terhitung. Bila titik sudah bertanggal hari ini (sesudah Tutup hari), titik hari ini ditulis ulang dengan angka yang
 *  diketik. Kas total bergeser sebesar selisihnya; di laporan arus kas ia muncul sebagai titik yang disetel ulang (baris bernama), tidak disembunyikan.
 *  owner 26 Nov 2026 (paket brankas & catatan susulan): hal yang sama untuk BRANKAS ("Catat isi brankas menurut hitungan" — tutup hari tidak pernah
 *  menghitung brankas fisik). Patokan, bukan laba. Tempat lain kini MEMBAWA catatan susulan patokan lama (ugSusulan) — dulu hilang saat titik baru ditulis. */
export const UG_CATAT_ISI = { rekening: { nama: 'rekening', dari: 'menurut m-banking', ketik: 'Ketik isi rekening menurut m-banking' }, brankas: { nama: 'brankas', dari: 'menurut hitungan', ketik: 'Hitung isi brankas lalu ketik jumlahnya' } };
export function hitungTitikTempat(tempat, ketik, w) {
  const C = UG_CATAT_ISI[tempat]; if (!C) return { n: 0, tolak: 'Tempat uang tidak dikenal' };
  const S = saldoKantong(); const n = Math.round(ugAngka(ketik)); const kemarin = ugTambahHari(w.tanggal, -1);
  if (!S.ada) return { n, tolak: 'Titik kas belum disetel — Tutup hari dulu malam ini, sesudahnya isi ' + C.nama + ' bisa dicatat', S, belumPernah: true };
  if (ugKosong(ketik) || n < 0) return { n, tolak: C.ketik, S, belumPernah: !(Number(S.titik[tempat]) > 0) };
  const T = S.titik; const su = ugSusulan(T); let dasar, tanggal, isi;
  if (kemarin >= T.tanggal) { dasar = saldoKantong(kemarin); tanggal = kemarin; isi = n - (S[tempat] - dasar[tempat]); } else { dasar = S; tanggal = T.tanggal; isi = n; }
  const lain = (k) => Math.round(dasar[k] + su[k]);   // tempat lain: hitungan + catatan susulan patokan lama (tidak hilang lagi)
  const titik = { id: 'titikKas', tanggal, laci: lain('laci'), brankas: lain('brankas'), rekening: lain('rekening'), amplop: lain('amplop'), diubahPada: w.kini }; titik[tempat] = Math.round(isi);
  // paket A (uang-kas-T1): tempat ini DIHITUNG FISIK sekarang — koreksi catatan lama (batal / pulih) tidak menggeser patokan & salinan yang dihitung sesudahnya
  titik.dihitungPada = Object.assign({}, T.dihitungPada && typeof T.dihitungPada === 'object' ? T.dihitungPada : {}, { [tempat]: w.kini });
  const hitungan = S[tempat] + su[tempat]; const selisih = n - hitungan; const nSu = ['laci', 'brankas', 'rekening', 'amplop'].filter((k) => k !== tempat && Math.abs(su[k]) >= 0.5);
  const sisa = ['laci', 'brankas', 'rekening', 'amplop'].filter((k) => k !== tempat).map((k) => ugNamaTempat(k).toLowerCase()).join(', ');
  return { n, tolak: '', S, titik, selisih, hitungan, susulan: su, belumPernah: !(Number(T[tempat]) > 0),
    arti: ugNamaTempat(tempat) + ' jadi ' + RP(n) + ' (' + (Math.abs(selisih) < 0.5 ? 'sama dengan hitungan' : (selisih > 0 ? 'naik ' : 'turun ') + RP(Math.abs(selisih)) + ' dari hitungan ' + RP(hitungan)) + ') · ' + sisa + ' tidak berubah' + (nSu.length ? ' (catatan sesudah tutup ' + tanggalPendek(T.tanggal) + ' ikut terbawa)' : '') + ' · laba tidak berubah' };
}
export const hitungTitikRekening = (ketik, w) => hitungTitikTempat('rekening', ketik, w);
export function susunTitikTempat(tempat, ketik, w) {
  const H = hitungTitikTempat(tempat, ketik, w); if (H.tolak) return { tolak: H.tolak };
  return { dokumen: [{ koleksi: 'pengaturan', data: H.titik }], titik: H.titik, patch: tempat === 'brankas' ? { brkIsi: null, kabar: 'Isi brankas dicatat ' + RP(H.n) + ' — ' + H.arti, kabarAwas: false } : { rekIsi: null, kabar: 'Isi rekening dicatat ' + RP(H.n) + ' — ' + H.arti, kabarAwas: false } };
}
export const susunTitikRekening = (ketik, w) => susunTitikTempat('rekening', ketik, w);
export const susunTitikBrankas = (ketik, w) => susunTitikTempat('brankas', ketik, w);
/** Rutin sekali ketuk: angkanya dihitung dari isi tempat uang SAAT INI (bukan angka mati). */
export function rutinPindah() {
  const S = ugIsiSekarang(); const A = aturPindah(); if (!S.ada) return { ada: false, S, jaga: A.jaga, daftar: [] };
  const amankan = Math.max(0, Math.round(S.laci - A.jaga)), isi = Math.max(0, Math.round(A.jaga - S.laci));
  return { ada: true, S, jaga: A.jaga, daftar: [
    { id: 'amankan', t: 'Tutup toko — amankan laci', k: 'laci → brankas · sisakan ' + RP(A.jaga) + ' untuk kembalian besok', n: amankan, bisa: amankan > 0, dari: 'laci', ke: 'brankas', alasan: 'Amankan ke brankas' },
    { id: 'isi', t: 'Buka toko — isi laci', k: 'brankas → laci · sampai laci berisi ' + RP(A.jaga), n: isi, bisa: isi > 0 && isi <= S.brankas, dari: 'brankas', ke: 'laci', alasan: 'Isi laci untuk kembalian' },
    // owner 26 Nov 2026 (A84): setor ke bank — brankas → rekening, sisakan angka owner (biaya admin dipilih di lembar Pindah uang seperti biasa)
    { id: 'setor', t: 'Setor ke bank', k: 'brankas → rekening · sisakan ' + RP(A.setorSisa) + ' di brankas' + (A.setorBatas > 0 && S.brankas > A.setorBatas ? ' · brankas lewat batas ' + RP(A.setorBatas) : ''), n: Math.max(0, Math.round(S.brankas - A.setorSisa)), bisa: S.brankas - A.setorSisa >= 1, dari: 'brankas', ke: 'rekening', alasan: UG_SETOR_ALASAN }] };
}
/** Buku pindah: pindahUang + sisihan amplop tutup hari (amplopLaba), terbaru di atas. */
export function bukuPindah(n) {
  const rows = ambilPindahUang().map((p) => ({ id: String(p.id), t: (p.tanggal || '') + ' ' + (p.jam || ''), tanggal: p.tanggal || '', jam: p.jam || '', judul: ugNamaTempat(p.dari) + ' → ' + ugNamaTempat(p.ke), ket: (p.alasan || '') + (Number(p.biayaAdmin) > 0 ? ' · biaya admin ' + RP(p.biayaAdmin) + (p.adminNama ? ' (' + p.adminNama + ')' : '') : ''), n: Number(p.nominal) || 0, jenis: 'pindah', oleh: p.oleh || '' }))
    .concat(ambilAmplopLaba().filter((a) => !a.tutupBuku && Number(a.nominal) > 0).map((a) => ({ id: String(a.id), t: (a.tanggal || '') + ' ' + (a.jam || ''), tanggal: a.tanggal || '', jam: a.jam || '', judul: a.tipe === 'ambil' ? 'Amplop laba → ' + ugNamaTempat(ugAmplopLawan(a)) : ugNamaTempat(ugAmplopLawan(a)) + ' → Amplop laba', ket: a.catatan || (a.tipe === 'ambil' ? 'diambil dari amplop' : 'disisihkan'), n: Number(a.nominal) || 0, jenis: 'amplop', oleh: a.oleh || '' })));
  rows.sort((a, b) => b.t.localeCompare(a.t) || b.id.localeCompare(a.id)); return rows.slice(0, n || 30);
}
