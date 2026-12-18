// LAYAR UANG — K5 TUTUP HARI (dikunci owner 18 Sep 2026: C · Lembar Tutup — rekapnya ADALAH formulirnya). Logika tanpa DOM; pembantu berawalan td.
// Enam langkah: hitung uang di laci (SATU-SATUNYA yang wajib) · cek uang QRIS · sisihkan laba · timbang cepat · amankan laci · rekap & tutup.
// Yang dilewati DIAKUI di rekap; selisih di luar "yang dimaafkan" wajib beralasan; sesudah ditutup, perubahan hanya lewat tutup ulang (koreksi, jejaknya ke riwayat).
// "Setoran ke owner" sistem lama TIDAK dibawa (20 dokumennya nol) — diganti langkah Amankan laci (laci → brankas, pindah tempat).
//
// Semua langkah DITULIS SEKALIGUS saat "Tutup hari" (satu writeBatch), bentuk sistem lama + kolom sistem baru:
//  - tutupHari {id = tanggal, omzet, jumlahTransaksi, kasSeharusnya, kasFisikLaci/Rekening/Amplop/Brankas, selisih, alasanSelisih, setoranOwner 0, kasAwalBesokLaci,
//    menggantung, diubahPada, riwayat[]} persis simpanTutupHari + {sistemBaru, langkah, mdr, sisihJadi, amankanJadi, timbang, dihitung}. Tempat yang tidak dihitung diisi
//    angka CATATAN (dianggap sesuai) dan itu ditulis di `dihitung`, jadi selisih dokumen = selisih laci.
//  - amplopLaba {id 'am-'+tanggal, setor} = sisihan (nol pun ditulis, seperti sistem lama — tutup ulang menimpa, bukan menumpuk).
//  - pengeluaranHarian {id 'mdr-'+tanggal, kategori toko, dari rekening, mdr true} = potongan QRIS (MDR): perkiraan (tarif Atur harga) atau SEBENARNYA (qris − yang masuk).
//    Uang QRIS yang masuk rekening sudah dipotong penyedia; sistem lama mencatat QRIS penuh dan nol MDR — di sini potongannya jadi biaya toko hari itu.
//  - penyesuaianStok (dariTutup = tanggal) untuk timbang cepat yang beda; pindahUang {id 'pd-'+tanggal} laci → brankas untuk amankan laci.
//  - setoranKas 'st-' & modalOwner 'mo-st-' bernominal 0 (kompatibilitas: tutup ulang dari sistem lama menimpa id yang sama).
//  - pengaturan/titikKas = isi tempat uang SESUDAH tutup (laci akhir, rekening, amplop + sisihan, brankas + amankan) — patokan kas maju, inti ritualnya.
// TUTUP HARI DARI TABLET (owner 22 Nov 2026, paket ④): Penjaga laci MENGHITUNG laci (buta — tanpa angka seharusnya), menimbang cepat, mengecek wadah dan
// memindah uang lebih ke brankas di tablet, lalu mengirim HITUNGAN LACI (persetujuan tindakan 'hitungLaci', rules v16). Owner "Pakai hitungan ini" di lembar
// (tutup-tablet-logika hlTerapkan) → draf membawa dariHitung + jam hitung + amankanTetap. Laci SEKARANG = hitungan + uang laci yang tercatat SESUDAH jam
// hitung (tdSesudahHitung), kecuali yang ditandai owner "ini terjadi sebelum dihitung" (K32, tdSesudahDipakai) — selisih dibanding seharusnya sekarang; yang
// sudah dipindah ke brankas = angka tablet (uangnya sudah pindah). Saat Tutup,
// hitungan yang dipakai jadi 'disetujui' dan hitungan lain hari itu yang masih menunggu ditandai 'dibaca' (tidak dipakai) di kiriman yang sama.
// owner 24 Nov 2026: grosir vs ecer per jenis barang
import { geRingkas, geBaris } from './grosir-ecer-logika.js';
import { thDorongRiwayat } from '../mesin/beku.js';
import { caraBayarKunci } from '../mesin/pembantu.js';
import { cacheMentah, ambilPenjualan, ambilPenjualanSemua, ambilPiutangMutasi, ambilKasbonMutasi, ambilPengeluaranHarian, ambilTutupHari, ambilPenyesuaianStok, ambilAmplopLaba, ambilPindahUang, ambilTitikKas, petaBukuWadah, kunciNota, returUangPerHari, ingatStokKarung, ingatGerakanKas } from '../data/toko.js';
import { RP, KG, hariIniIso, jamKini, tanggalPendek, tanggalTutupAktif } from '../inti/format.js';
// B3 (owner 18 Nov 2026): bayar di tempat hari ini yang uangnya belum disetor = peringatan MERAH di tutup hari, atas nama pengantarnya
import { ajCodBelumSetor, ajKalimatCod } from './antar-logika.js';
// owner 21 Nov 2026: titipan uang keluar dari tablet yang masih menunggu = uangnya sudah keluar dari laci, buku belum — disebut supaya selisih terbaca sebabnya
import { tpMenungguSampai } from './titipan-logika.js';
import { nilaiSelisihKg } from '../mesin/modal-fifo.js';
// modal FIFO (owner 9 Okt, tinjauan): rupiah selisih timbang cepat merek karung FIFO = irisan karung terlama (sama dengan Cocokkan); saklar mati = beda × modal
const tdRpSelisih = (merk, beda, hpp, iso) => { const st = ingatStokKarung(iso)[merk]; return st && st.metode === 'fifo' ? Math.round(nilaiSelisihKg(st, beda)) : Math.round(beda * hpp); };
import { aturHarga, hgPct } from './harga-logika.js';
import { ugAngka, ugKosong, ugAturDok, ugTambahHari, saldoKantong, ugNamaTempat, kantongGerakan, ugLabaBersih, ugSesudahTitik, ugAmplopLawan, ugSusulan, ugJamPasang, ugJamGerak } from './uang-logika.js';
// paket A (TH-5): waktu sebenarnya tutup sebelumnya vs hitungan tablet (modul daun)
import { wtSaatTutup, wtSaatCatatan, wtSelisih, wtIdGerak } from './waktu-tutup-logika.js';

export const HL_TINDAKAN = 'hitungLaci';   // rules v16 stafHitungLaci — hitungan laci dari tablet
export const ATUR_TUTUP_BAWAAN = { persenSisih: 10, kembalian: 500000, maafSelisih: 2000, alasan: ['Salah kasih kembalian', 'Ada pengeluaran belum dicatat', 'Ada penjualan belum dicatat', 'Belum tahu — dicari besok'], pecahan: [100000, 50000, 20000, 10000, 5000, 2000, 1000] };
export const LANGKAH_TUTUP = [['laci', 'Uang di laci'], ['rekening', 'Uang QRIS'], ['sisih', 'Sisihkan laba'], ['timbang', 'Timbang cepat'], ['amankan', 'Amankan laci'], ['rekap', 'Rekap & tutup']];
const tdB1 = (x) => Math.round(x * 10) / 10;
export function aturTutup() {
  const a = ugAturDok('tutupHari') || {}; const angka = (k, min, maks) => (isFinite(Number(a[k])) && Number(a[k]) >= min && Number(a[k]) <= maks ? Math.round(Number(a[k])) : ATUR_TUTUP_BAWAAN[k]); const H = aturHarga();
  return { persenSisih: angka('persenSisih', 0, 100), kembalian: angka('kembalian', 0, 100000000), maafSelisih: angka('maafSelisih', 0, 10000000), alasan: Array.isArray(a.alasan) && a.alasan.length ? a.alasan.map(String) : ATUR_TUTUP_BAWAAN.alasan.slice(), pecahan: ATUR_TUTUP_BAWAAN.pecahan.slice(),
    mdrPersen: H.mdrPersen, mdrBatas: H.mdrBatas, mdrTeks: 'Potongan ' + hgPct(H.mdrPersen) + ' untuk pembayaran di atas ' + RP(H.mdrBatas) + ' (Atur harga) — perkiraan, cocokkan dengan aplikasi QRIS', dariOwner: !!ugAturDok('tutupHari') };
}
export function susunAturTutup(isi, w) {
  const A = aturTutup(); const baca = (k, min, maks, teks) => { if (ugKosong(isi[k])) return A[k]; const n = ugAngka(isi[k]); if (n < min || n > maks) throw new Error(teks); return Math.round(n); };
  try { const persenSisih = baca('persenSisih', 0, 100, 'Persen laba disisihkan harus 0–100'); const kembalian = baca('kembalian', 0, 100000000, 'Uang kembalian harus 0–100.000.000'); const maafSelisih = baca('maafSelisih', 0, 10000000, 'Selisih yang dimaafkan harus 0–10.000.000');
    const alasan = (Array.isArray(isi.alasan) ? isi.alasan : A.alasan).map((x) => String(x || '').trim()).filter(Boolean).slice(0, 8); if (!alasan.length) return { tolak: 'Pilihan alasan selisih tidak boleh kosong' };
    return { dokumen: [{ koleksi: 'aturanToko', data: { id: 'tutupHari', tanggal: w.tanggal, jam: w.jam, persenSisih, kembalian, maafSelisih, alasan } }], patch: { aturT: null, kabar: 'Aturan tutup hari disimpan — sisihkan ' + persenSisih + ' % laba · kembalian ' + RP(kembalian) + ' · selisih dimaafkan sampai ' + RP(maafSelisih) + ' · potongan QRIS diatur di Atur harga', kabarAwas: false } };
  } catch (e) { return { tolak: e.message }; }
}
export const mdrSatu = (n, A) => (n > A.mdrBatas ? Math.round(n * A.mdrPersen / 10000) : 0);
/** Ringkasan hari `iso`: omzet per cara bayar, nota QRIS + potongannya, bon dibayar, laba, yang menggantung, penutupan yang sudah ada. */
export function ringkasHari(iso) {
  const A = aturTutup(); const jual = ambilPenjualan().filter((p) => p.tanggal === iso);
  /* audit 39b no. 3: "QRIS" = SEMUA uang yang masuk lewat QRIS hari ini — sumbernya sama dengan gerakan rekening mesin (pembantu daftarGerakanKas kantongBayar):
     penjualan (dikelompokkan PER TRANSAKSI — satu pindai QRIS satu potongan; dulu per baris barang), pembayaran bon, kasbon kembali. Dulu bayar bon QRIS
     dibuang → rekening naik penuh tapi tidak ada di rekap, angka bank jujur ditolak, MDR-nya tidak pernah jadi biaya. Omzet tetap penjualan saja (qrisJual).
     Beda yang diketahui: baris penjualan MINUS (potongan harga HP kasir) ikut dijumlah di sini (= uang yang dipindai), mesin membuangnya dari kas
     (rekening mesin = harga kotor) — tinjauan no. 3 T4, dilaporkan terpisah. Baris hasil rapikan/rincian ikut transaksi nota ASALNYA (rantai koreksiDari). */
  let petaP = null; const kunciTrx = (p) => { let x = p;
    for (let i = 0; x && x.koreksiDari != null && i < 50; i++) { if (!petaP) { petaP = {}; ambilPenjualanSemua().forEach((z) => { petaP[String(z.id)] = z; }); } const y = petaP[String(x.koreksiDari)]; if (!y || y === x) break; x = y; }
    return String(x.trxId || x.grupNota || x.id); };
  const grupQ = {}; jual.filter((p) => caraBayarKunci(p) === 'qris').forEach((p) => { const k = kunciTrx(p); if (!grupQ[k]) grupQ[k] = { id: k, jam: p.jam || '', n: 0, jenis: 'jual', ket: '' }; grupQ[k].n += Number(p.hargaTotal) || 0; });
  const masukQris = (xs) => (xs || []).filter((m) => m && m.tipe === 'bayar' && m.tanggal === iso && Number(m.nominal) > 0 && caraBayarKunci(m) === 'qris');
  const qrisNota = Object.keys(grupQ).map((k) => grupQ[k])
    .concat(masukQris(ambilPiutangMutasi()).map((m) => ({ id: String(m.id), jam: m.jam || '', n: Number(m.nominal) || 0, jenis: 'bon', ket: 'bayar bon ' + String(m.namaPelanggan || '').trim() })))
    .concat(masukQris(ambilKasbonMutasi()).map((m) => ({ id: String(m.id), jam: m.jam || '', n: Number(m.nominal) || 0, jenis: 'kasbon', ket: 'kasbon kembali ' + String(m.namaPegawai || '').trim() })))
    .map((q) => Object.assign(q, { mdr: mdrSatu(q.n, A) })).sort((a, b) => String(a.jam).localeCompare(String(b.jam)));
  const jmlQ = (j) => qrisNota.filter((q) => q.jenis === j).reduce((a, q) => a + q.n, 0); const qrisJual = jmlQ('jual'), qrisBon = jmlQ('bon'), qrisKasbon = jmlQ('kasbon');
  // owner 24 Nov 2026: TRANSFER masuk rekening (bukan laci, tanpa MDR) — dipisah dari tunai; disebut untuk dicocokkan dengan mutasi rekening usaha
  const transferJual = jual.filter((p) => caraBayarKunci(p) === 'transfer').reduce((a, p) => a + (Number(p.hargaTotal) || 0), 0);
  const transferBon = ambilPiutangMutasi().filter((m) => m.tipe === 'bayar' && m.tanggal === iso && caraBayarKunci(m) === 'transfer').reduce((a, m) => a + (Number(m.nominal) || 0), 0);
  const tunai = jual.filter((p) => caraBayarKunci(p) !== 'qris' && caraBayarKunci(p) !== 'kredit' && caraBayarKunci(p) !== 'transfer').reduce((a, p) => a + (Number(p.hargaTotal) || 0), 0); const qris = qrisJual + qrisBon + qrisKasbon; const kredit = jual.filter((p) => caraBayarKunci(p) === 'kredit').reduce((a, p) => a + (Number(p.hargaTotal) || 0), 0);
  const bonDibayar = ambilPiutangMutasi().filter((m) => m.tipe === 'bayar' && m.tanggal === iso && caraBayarKunci(m) !== 'qris' && caraBayarKunci(m) !== 'transfer').reduce((a, m) => a + (Number(m.nominal) || 0), 0);
  const mdrDok = ambilPengeluaranHarian().find((h) => String(h.id) === 'mdr-' + iso) || null; const mdrTercatat = mdrDok ? Number(mdrDok.nominal) || 0 : 0;
  // 39b no. 38: laba hari ini (R.laba) = laba bersih toko, termasuk lebih/kurang kas yang sudah tercatat; lembar tutup memakai laba SEBELUM selisih laci
  // (selisih malam ini punya barisnya sendiri di rekap, dasar sisihan tidak berubah)
  const L = ugLabaBersih(iso, iso); const labaSebelumMdr = L.labaMesin + mdrTercatat;
  const semua = ambilPenjualan(); const rapikan = semua.filter((p) => p.perluKoreksi).length; const darurat = semua.filter((p) => p.jenis === 'kasir_darurat_nominal').length;
  // no. 19: omzet di layar = penjualan − uang retur (satu arti dengan Laporan & Jual); R.omzet tetap PENJUALAN (dokumen tutupHari.omzet dibaca sistem lama)
  const retur = Math.round(((returUangPerHari()[iso] || {}).uang) || 0);
  return { iso, nota: new Set(jual.map(kunciNota)).size, baris: jual.length, retur, tunai, qris, qrisJual, qrisBon, qrisKasbon, qrisNota, kredit, transferJual, transferBon, omzet: tunai + qrisJual + transferJual + kredit, bonDibayar, mdrKira: qrisNota.reduce((a, q) => a + q.mdr, 0), mdrTercatat, labaSebelumMdr, laba: L, rapikan, darurat, sudah: ambilTutupHari().find((t) => t.tanggal === iso) || null, atur: A };
}
/** Tiga merek yang paling banyak keluar hari ini (kg) untuk ditimbang cepat, dengan angka catatan (kg di buku).
 *  Putaran 39 (owner 29 Sep e): buku KHUSUS (petaBukuWadah — 'Wadah X', 'Karung belakang …', 'Karung wadah …', 'Adukan …') tidak ditawarkan di sini:
 *  kotak wadah dicek lewat kartu 'Cek wadah' (sesuai · lupa isi ulang · dikosongkan), karung di belakang wadah disamakan lewat Stok › Wadah literan.
 *  Literan dari wadah aktif memang tercatat merkSumber = kunci bukunya, jadi tanpa saringan ini ia ikut masuk tiga terbanyak. */
export function barangTimbang(iso) {
  const bw = petaBukuWadah(); const kg = {}; ambilPenjualan().forEach((p) => { if (p.tanggal !== iso || !p.merkSumber || bw[String(p.merkSumber)]) return; kg[p.merkSumber] = (kg[p.merkSumber] || 0) + (Number(p.totalKg) || 0); });
  const stok = ingatStokKarung(iso); return Object.keys(kg).sort((a, b) => kg[b] - kg[a]).slice(0, 3).map((m) => ({ merk: m, keluar: tdB1(kg[m]), sistem: tdB1((stok[m] || {}).sisaKg || 0), hpp: (stok[m] || {}).hppTerakhirPerKg || 0 }));
}
const TD_KELOMPOK = [[/^Pelunasan piutang/, 'Bon dibayar tunai', 1], [/^Kasbon kembali/, 'Kasbon dikembalikan', 1], [/^Modal owner disetor|^Pinjaman/, 'Uang owner masuk', 1], [/nambah\)/, 'Tukar — pelanggan menambah', 1],
  [/^Harian — /, 'Uang keluar toko', -1], [/^Prive owner/, 'Ambil pribadi', -1], [/^Gaji /, 'Upah', -1], [/^Bayar bon /, 'Bayar bon pemasok', -1], [/^Kasbon — /, 'Kasbon karyawan/owner', -1], [/^Belanja beras|^Bongkar/, 'Belanja beras & bongkar', -1], [/^Setoran ke owner|^Modal owner ditarik/, 'Tarik modal / setoran', -1], [/^Bayar utang ke owner/, 'Bayar utang ke owner', -1], [/^Refund|^Selisih tukar|^Tukar/, 'Retur & tukar', -1], [/^Beli /, 'Beli kantong & bahan', -1], [/ — biaya /, 'Biaya bulanan', -1]];
/** Nama kelompok satu baris gerakan kas (label mesin) — satu kamus dengan rumus laci; dipakai juga Ringkas hari ini di tablet (owner 21 Nov 2026). */
export function tdNamaGerak(label, arah) { const k = TD_KELOMPOK.find((x) => x[0].test(String(label || ''))); return k ? k[1] : arah > 0 ? 'Jual tunai' : 'Keluar lain'; }
/** Rumus "seharusnya ada di laci": laci semalam + yang masuk laci hari ini − yang keluar laci hari ini (dari gerakan kas mesin, tempat menurut saldoKantong) + pindah tempat hari ini. */
export function rumusLaci(iso) {
  const S1 = saldoKantong(iso); const t = ambilTitikKas(); if (!S1.ada) return { ada: false, seharusnya: null, baris: [], teks: 'titik kas belum disetel — laci yang seharusnya tidak bisa dihitung' };
  const kemarin = ugTambahHari(iso, -1); const S0 = t.tanggal < iso ? saldoKantong(kemarin) : null;
  const grup = {}; const dorong = (nama, arah, n) => { if (!(n > 0)) return; const k = nama; if (!grup[k]) grup[k] = { nama, arah, n: 0 }; grup[k].n += n; };
  // gerakan laci hari ini = selisih saldoKantong(iso) − saldoKantong(kemarin) dijelaskan per kelompok (kelompoknya dari label mesin)
  // 39b no. 13: tempat tiap baris = aturan saldoKantong (uang keluar dari brankas / rekening bukan keluar laci) — Σ baris kertas = seharusnya
  const tempatnya = kantongGerakan();
  ingatGerakanKas().forEach((r) => { if (r.t !== iso || !(r.t > t.tanggal)) return; const k = TD_KELOMPOK.find((x) => x[0].test(r.label)); const kantong = tempatnya(r);
    if (r.masuk > 0 && kantong === 'laci') dorong(k ? k[1] : 'Jual tunai', 1, r.masuk); if (r.keluar > 0 && kantong === 'laci') dorong(k ? k[1] : 'Keluar lain', -1, r.keluar); });
  // tinjauan 39b UU38-1: catatan bertanggal hari titik kas yang dicatat SESUDAH titik dipasang (mis. nota 21.30 sesudah tutup 21.00) belum ada di hitungan
  // fisik malam itu — masuk "seharusnya" laci tutup berikutnya (atau tutup ulang), bukan jadi lebih/kurang kas yang dihitung lagi di laba (no. 38)
  const susul = ugSesudahTitik(t); const kataSusul = ' · dicatat sesudah tutup ' + tanggalPendek(t.tanggal); let nSusul = 0;
  ingatGerakanKas().forEach((r) => { if (!susul(r) || tempatnya(r) !== 'laci') return; const k = TD_KELOMPOK.find((x) => x[0].test(r.label));
    if (r.masuk > 0) { dorong((k ? k[1] : 'Jual tunai') + kataSusul, 1, r.masuk); nSusul += r.masuk; } if (r.keluar > 0) { dorong((k ? k[1] : 'Keluar lain') + kataSusul, -1, r.keluar); nSusul -= r.keluar; } });
  // owner 26 Nov 2026 (paket brankas & catatan susulan): amplop laba & pindah uang yang menyentuh laci dan dicatat sesudah tutup (hari patokan) ikut juga —
  // aturan & angka SATU dengan ugSusulan (laci seharusnya = saldoKantong + susulan laci); tanpa ini pindah laci → brankas sesudah tutup jadi "kurang kas" besok
  const jamT = ugJamPasang(t); const lewatT = (x) => !!jamT && x.tanggal === t.tanggal && /^\d\d:\d\d/.test(String(x.jam || '')) && String(x.jam).slice(0, 5) > jamT;
  ambilAmplopLaba().forEach((a) => { if (a.tutupBuku || String(a.id) === 'am-' + t.tanggal || !lewatT(a) || ugAmplopLawan(a) !== 'laci') return; dorong((a.tipe === 'ambil' ? 'Diambil dari amplop laba' : 'Disisihkan ke amplop laba') + kataSusul, a.tipe === 'ambil' ? 1 : -1, Number(a.nominal) || 0); });
  ambilPindahUang().forEach((p) => { if (String(p.id) === 'pd-' + t.tanggal || !lewatT(p)) return; if (p.dari === 'laci') dorong('Dipindah ke ' + ugNamaTempat(p.ke).toLowerCase() + kataSusul, -1, Number(p.nominal) || 0); if (p.ke === 'laci') dorong('Diisi dari ' + ugNamaTempat(p.dari).toLowerCase() + kataSusul, 1, Number(p.nominal) || 0); });
  const su = ugSusulan(t); const suTotal = su.laci + su.brankas + su.rekening + su.amplop;
  ambilAmplopLaba().forEach((a) => { if (a.tutupBuku || a.tanggal !== iso || !(iso > t.tanggal) || ugAmplopLawan(a) !== 'laci') return; dorong(a.tipe === 'ambil' ? 'Diambil dari amplop laba' : 'Disisihkan ke amplop laba', a.tipe === 'ambil' ? 1 : -1, Number(a.nominal) || 0); });
  ambilPindahUang().forEach((p) => { if (p.tanggal !== iso || !(iso > t.tanggal)) return; if (p.dari === 'laci') dorong('Dipindah ke ' + ugNamaTempat(p.ke).toLowerCase(), -1, Number(p.nominal) || 0); if (p.ke === 'laci') dorong('Diisi dari ' + ugNamaTempat(p.dari).toLowerCase(), 1, Number(p.nominal) || 0); });
  const baris = [{ nama: S0 ? 'Laci semalam (' + tanggalPendek(kemarin) + ')' : 'Patokan kas hari ini (' + tanggalPendek(t.tanggal) + ')', arah: 0, n: S0 ? S0.laci : Number(t.laci) || 0 }].concat(Object.keys(grup).map((k) => grup[k]).sort((a, b) => b.arah - a.arah || b.n - a.n));
  // dokumen yang tempatnya disebut bukan laci (mis. bayar bon dari rekening) tidak muncul di sini — persis: hanya yang menyentuh laci
  return { ada: true, seharusnya: S1.laci + su.laci, baris, teks: 'seharusnya ' + RP(S1.laci + su.laci), kasTotal: S1.total + suTotal, S1, susulan: su, nSusulGerak: nSusul, awal: baris[0].n, masuk: baris.filter((b) => b.arah === 1).reduce((a, b) => a + b.n, 0), keluar: baris.filter((b) => b.arah === -1).reduce((a, b) => a + b.n, 0) };
}
/**
 * Uang laci yang tercatat SESUDAH hitungan tablet: hari `iso`, ditulis di hari yang sama (tglTulis = iso — hitungan lewat tengah malam = semua catatan iso
 * sudah sebelumnya), jam > jam hitung. Gerakan kas mesin (tempat laci) + amplop laba & pindah uang yang menyentuh laci (bukan sisihan/amankan tutup itu sendiri).
 * paket A (UK-5, TH-2): jam baris mesin = ugJamGerak (dokumen asal: uang keluar & prive, tagihan, gaji dari slip, kedatangan, kantong ber-cap id) — aturan yang
 * SAMA dengan catatan susulan; dulu baris mesin tanpa jam selalu dianggap sebelum dihitung, sehingga uang yang keluar laci sesudah hitungan tidak mengurangi
 * laci sekarang dan selisih LEBIH palsu ikut disimpan. Baris laci hari itu yang jamnya tetap tidak diketahui dianggap sebelum, jumlahnya = nTakBerjam.
 * → { masuk, keluar, net, n, nTakBerjam, daftar }. Laci SEKARANG = hitungan + net.
 * K32 (owner 2 Des 2026): daftar = satu baris per CATATAN (satu nota banyak baris = satu baris; retur refund + tambah = satu baris bersih) →
 * [{ id (kunci baris: kunci nota / id dokumen / id tetap baris mesin), ids: [id dokumen], jenis, jam, rp (bertanda: masuk +, keluar −), baris (jumlah
 * baris yang dihitung n) }], urut jam. Dibaca lembar owner "ini terjadi sebelum dihitung" (tdSesudahDipakai). Angka masuk / keluar / net / n tidak berubah.
 * Sanggahan K32: baris mesin tanpa id dokumen (tagihan bulanan, gaji) memakai id TETAP wtIdGerak (tagihan 'bb|bulan|pos', gaji = id slip upah) sebagai kunci
 * baris DAN ids — sama dengan id yang dikirim Riwayat uang saat tagihan / slip itu dibatalkan atau dipulihkan, jadi tandanya dikenali penyusun koreksi.
 */
export function tdSesudahHitung(iso, tglTulis, jam) {
  const out = { masuk: 0, keluar: 0, n: 0, net: 0, nTakBerjam: 0, daftar: [] }; const J = String(jam || ''); if (!/^\d\d:\d\d$/.test(J) || String(tglTulis || '') !== String(iso)) return out;
  const tempatnya = kantongGerakan(); const jamGerak = ugJamGerak(); const idGerak = wtIdGerak(); const lewat = (t, j) => t === iso && String(j || '') > J;
  const nota = {}; ambilPenjualan().forEach((p) => { if (p.tanggal === iso) nota[String(p.id)] = kunciNota(p); });
  const grup = {}; const urut = [];
  const catat = (kunci, j, jenis, rp, id) => { const k = String(kunci); if (!grup[k]) { grup[k] = { id: k, ids: [], jenis, jam: String(j || '').slice(0, 5), rp: 0, baris: 0 }; urut.push(k); }
    const g = grup[k]; g.rp += rp; g.baris++; if (id !== undefined && id !== null && id !== '' && id !== 0 && g.ids.indexOf(String(id)) < 0) g.ids.push(String(id)); };
  ingatGerakanKas().forEach((r) => { if (r.t !== iso || tempatnya(r) !== 'laci') return; const j = jamGerak(r).jam; if (!j) { out.nTakBerjam++; return; }
    if (!lewat(r.t, j)) return; out.masuk += r.masuk || 0; out.keluar += r.keluar || 0; out.n++;
    const sid = idGerak(r); const arah = (r.masuk || 0) > 0 ? 1 : -1;
    catat(nota[sid] || sid || r.label, j, tdNamaGerak(r.label, arah), (r.masuk || 0) - (r.keluar || 0), sid); });
  ambilAmplopLaba().forEach((a) => { if (a.tutupBuku || String(a.id) === 'am-' + iso || !lewat(a.tanggal, a.jam) || ugAmplopLawan(a) !== 'laci') return; const n = Number(a.nominal) || 0; if (a.tipe === 'ambil') out.masuk += n; else out.keluar += n; out.n++;
    catat(a.id, a.jam, a.tipe === 'ambil' ? 'Diambil dari amplop laba' : 'Disisihkan ke amplop laba', a.tipe === 'ambil' ? n : -n, a.id); });
  ambilPindahUang().forEach((p) => { if (String(p.id) === 'pd-' + iso || !lewat(p.tanggal, p.jam)) return; const n = Number(p.nominal) || 0;
    if (p.dari === 'laci') { out.keluar += n; out.n++; catat(p.id, p.jam, 'Dipindah ke ' + ugNamaTempat(p.ke).toLowerCase(), -n, p.id); }
    if (p.ke === 'laci') { out.masuk += n; out.n++; catat(p.id, p.jam, 'Diisi dari ' + ugNamaTempat(p.dari).toLowerCase(), n, p.id); } });
  out.net = out.masuk - out.keluar;
  out.daftar = urut.map((k) => grup[k]).filter((x) => x.rp !== 0).sort((a, b) => a.jam.localeCompare(b.jam)); out.daftar.forEach((x) => x.ids.sort()); return out;
}
/**
 * K32 (owner 2 Des 2026, butir TH-3): uang laci sesudah hitungan tablet yang DIPAKAI lembar owner. Catatan yang diketik SESUDAH jam hitung padahal kejadiannya
 * SEBELUM dihitung (uangnya sudah di laci saat dihitung) dulu ditambahkan lagi ke "laci sekarang" → LEBIH palsu sebesar itu. Owner menandainya "ini terjadi
 * sebelum dihitung" (D.sesudahKeluar = id baris tdSesudahHitung, aksi tdSesudahKeluar — owner saja) → catatan itu keluar dari hitungan malam itu: net & n
 * dikurangi. Id yang tidak ada lagi di daftar (catatan dibatalkan, hitungan lain dipakai) diabaikan. Jejak di tutupHari.dariTablet.dikeluarkan (susunTutup).
 * Tagihan bulanan & gaji (baris mesin tanpa id dokumen) membawa id tetap (wtIdGerak) — bila dibatalkan / dipulihkan sesudah tutup, tandanya dikenali seperti
 * catatan lain: selisih malam itu yang digeser (sanggahan K32; dulu BATAS: dibaca seperti jendela tablet, KURANG palsu pindah ke malam berikutnya).
 * → tdSesudahHitung + { daftar (+ keluar: bool), dikeluarkan: [baris], rpKeluar, netTercatat, nTercatat }; net & n = SESUDAH dikurangi.
 */
export function tdSesudahDipakai(iso, D) {
  const S = tdSesudahHitung(iso, D && D.hitungTgl, D && D.hitungJam); const pilih = (D && Array.isArray(D.sesudahKeluar) ? D.sesudahKeluar : []).map(String);
  const daftar = S.daftar.map((x) => Object.assign({}, x, { keluar: pilih.indexOf(x.id) >= 0 })); const dikeluarkan = daftar.filter((x) => x.keluar);
  const rpKeluar = dikeluarkan.reduce((a, x) => a + x.rp, 0);
  return Object.assign({}, S, { daftar, dikeluarkan, rpKeluar, netTercatat: S.net, nTercatat: S.n, net: S.net - rpKeluar, n: S.n - dikeluarkan.reduce((a, x) => a + x.baris, 0) });
}
/** K32: ketukan "ini terjadi sebelum dihitung" pada baris `id` → patch draf (ketuk lagi = dibatalkan). Hanya mengubah draf; tidak menulis apa pun. */
export function tdTandaiSebelum(D, id) {
  const a = (D && Array.isArray(D.sesudahKeluar) ? D.sesudahKeluar : []).map(String); const k = String(id === undefined || id === null ? '' : id); if (!k) return {};
  const i = a.indexOf(k); if (i >= 0) a.splice(i, 1); else a.push(k); return { sesudahKeluar: a };
}
/**
 * K33 (owner 2 Des 2026, butir TH-7): isian "tinggal di laci malam ini" di langkah Amankan laci (lembar owner, D.tinggal). Kosong = setelan kembalian
 * (aturanToko/tutupHari.kembalian). Rupiah bulat — titik ribuan, "Rp", ",-" / ",00" di ujung boleh. Minus atau bukan angka DITOLAK berkalimat (tidak dijepit
 * diam-diam ke 0 seperti ugAngka). → { n: rupiah | null (kosong / ditolak), tolak: '' | kalimat }
 */
export function tdTinggalBaca(v) {
  if (v === undefined || v === null || String(v).trim() === '') return { n: null, tolak: '' };
  const t = String(v).replace(/rp/gi, '').replace(/\s/g, '');
  if (/^[-−]/.test(t)) return { n: null, tolak: 'Tinggal di laci tidak boleh minus — isi 0 bila laci dikosongkan' };
  const m = /^(\d+|\d{1,3}(?:\.\d{3})+)(?:,-|,0+)?$/.exec(t);
  if (!m) return { n: null, tolak: 'Tinggal di laci hanya angka rupiah bulat (mis. 190000 atau 190.000)' };
  return { n: Number(m[1].replace(/\./g, '')), tolak: '' };
}
// ---------- K31 (owner 2 Des 2026, "TANYA TIAP KALI"): tutup LEWAT TENGAH MALAM — uang & beras HARI BARU dipisah ----------
// Kejadian toko: tutup 24 Nov dilakukan 25 Nov ±04.29; laci yang dihitung sudah memuat catatan 25 Nov 03.35–04.17 (jual, bayar bon, kasbon) → malam 24 Nov
// LEBIH, malam 25 Nov KURANG sebesar itu (uangnya dihitung di laci 24 Nov DAN ikut "seharusnya" 25 Nov). Timbang pagi sesudah ada jualan hari baru = penyesuaian
// stok palsu. Owner memilih tiap kali (lembar Tutup hari): laci DIHITUNG SEKARANG (uang hari baru dikurangkan dari laci hari yang ditutup) atau SEBELUM 00.00.
const TD_SAAT = /^\d{4}-\d\d-\d\d \d\d:\d\d$/;
/** Waktu setempat 'YYYY-MM-DD HH:MM' dari Date — jam laci dihitung / beras ditimbang di lembar owner (batas uang & beras hari baru). */
export function tdSaat(d) { const k = d || new Date(); return hariIniIso(k) + ' ' + jamKini(k); }
/**
 * Uang laci HARI BARU yang sudah ada di laci saat dihitung: catatan bertanggal hari kalender SESUDAH `iso` (hari yang ditutup) sampai saat hitung
 * (tglHitung + jamHitung) — cermin tdSesudahHitung: gerakan kas mesin tempat laci (jam dari dokumen asalnya, ugJamGerak) + amplop laba & pindah uang yang
 * menyentuh laci. Baris laci yang jamnya tidak diketahui TIDAK ikut (tidak ditebak) — jumlahnya nTakBerjam. Satu nota (banyak baris) = satu catatan.
 * → { masuk, keluar, net, n (catatan), nTakBerjam, daftar: [{ tanggal, jam, nama, n (bertanda), id: [] }], id: [id dokumen], tanggal, jam }
 */
export function tdHariBaru(iso, tglHitung, jamHitung) {
  const T = String(tglHitung || ''); const J = String(jamHitung || '').slice(0, 5);
  const out = { masuk: 0, keluar: 0, net: 0, n: 0, nTakBerjam: 0, daftar: [], id: [], tanggal: T, jam: J };
  if (!/^\d{4}-\d\d-\d\d$/.test(T) || !/^\d\d:\d\d$/.test(J) || !(T > String(iso))) return out;
  const batas = T + ' ' + J; const hari = (t) => String(t || '') > String(iso) && String(t || '') <= T;
  const sampai = (t, j) => /^\d\d:\d\d$/.test(String(j || '').slice(0, 5)) && wtSaatCatatan(t, j) <= batas;
  const nota = {}; ambilPenjualan().forEach((p) => { if (hari(p.tanggal)) nota[String(p.id)] = kunciNota(p); });
  const grup = {}; const urut = [];
  const dorong = (t, j, kunci, nama, n, id) => { if (!(Math.abs(n) > 0)) return; const k = t + ' ' + j + '|' + kunci;
    if (!grup[k]) { grup[k] = { tanggal: t, jam: j, nama, n: 0, id: [] }; urut.push(k); } grup[k].n += n;
    if (id !== undefined && id !== null && id !== '' && id !== 0 && grup[k].id.indexOf(String(id)) < 0) grup[k].id.push(String(id)); if (n > 0) out.masuk += n; else out.keluar -= n; };
  const tempatnya = kantongGerakan(); const jamGerak = ugJamGerak(); const idGerak = wtIdGerak();
  // tinjauan K31–K34 (temuan 3): kunci baris = id TETAP (wtIdGerak, sama dengan tdSesudahHitung K32) — tagihan bulanan & gaji adalah baris mesin ber-id 0;
  // dulu dua tagihan / dua upah pada menit yang sama tergabung jadi satu catatan (n kurang, daftar owner salah). Label hanya bila id tetap tidak dikenali.
  // hariBaru.id tetap hanya id dokumen (r.id) — keputusan K31 tidak berubah.
  ingatGerakanKas().forEach((r) => { if (!hari(r.t) || tempatnya(r) !== 'laci') return; const j = jamGerak(r).jam; if (!j) { out.nTakBerjam++; return; } if (!sampai(r.t, j)) return;
    const sid = idGerak(r); const kunci = nota[sid] ? 'nota|' + nota[sid] : 'g|' + (sid || r.label);
    if (r.masuk > 0) dorong(r.t, j, kunci + '|+', tdNamaGerak(r.label, 1), r.masuk, r.id); if (r.keluar > 0) dorong(r.t, j, kunci + '|-', tdNamaGerak(r.label, -1), -r.keluar, r.id); });
  ambilAmplopLaba().forEach((a) => { if (a.tutupBuku || String(a.id) === 'am-' + a.tanggal || !hari(a.tanggal) || !sampai(a.tanggal, a.jam) || ugAmplopLawan(a) !== 'laci') return; const n = Number(a.nominal) || 0;
    dorong(a.tanggal, String(a.jam).slice(0, 5), 'a|' + a.id, a.tipe === 'ambil' ? 'Diambil dari amplop laba' : 'Disisihkan ke amplop laba', a.tipe === 'ambil' ? n : -n, a.id); });
  ambilPindahUang().forEach((p) => { if (String(p.id) === 'pd-' + p.tanggal || !hari(p.tanggal) || !sampai(p.tanggal, p.jam)) return; const n = Number(p.nominal) || 0; const j = String(p.jam).slice(0, 5);
    if (p.dari === 'laci') dorong(p.tanggal, j, 'p|' + p.id + '|-', 'Dipindah ke ' + ugNamaTempat(p.ke).toLowerCase(), -n, p.id); if (p.ke === 'laci') dorong(p.tanggal, j, 'p|' + p.id + '|+', 'Diisi dari ' + ugNamaTempat(p.dari).toLowerCase(), n, p.id); });
  out.daftar = urut.map((k) => grup[k]).sort((a, b) => (a.tanggal + ' ' + a.jam).localeCompare(b.tanggal + ' ' + b.jam));
  out.daftar.forEach((x) => x.id.forEach((i) => { if (out.id.indexOf(i) < 0) out.id.push(i); }));
  out.n = out.daftar.length; out.net = out.masuk - out.keluar; return out;
}
/** Beras (merek karung yang ditimbang cepat — buku khusus wadah tidak) yang TERJUAL bertanggal sesudah `iso` sampai `saat` ('YYYY-MM-DD HH:MM') → { merk: kg }. */
export function tdKgHariBaru(iso, saat) {
  const S = String(saat || ''); const out = {}; if (!TD_SAAT.test(S) || !(S.slice(0, 10) > String(iso))) return out;
  const bw = petaBukuWadah();
  ambilPenjualan().forEach((p) => { const t = String(p.tanggal || ''); if (!(t > String(iso)) || t > S.slice(0, 10) || !p.merkSumber || bw[String(p.merkSumber)]) return;
    const j = String(p.jam || '').slice(0, 5); if (!/^\d\d:\d\d$/.test(j) || wtSaatCatatan(t, j) > S) return; out[p.merkSumber] = (out[p.merkSumber] || 0) + (Number(p.totalKg) || 0); });
  Object.keys(out).forEach((m) => { out[m] = tdB1(out[m]); }); return out;
}
/**
 * Hitung seluruh lembar dari draf D = { lembar: {pecahan: lembar}, receh, alasan, rekPilih (sudah|belum|beda|''), rekNyata, sisih (null = saran), tinggal (null = setelan kembalian, atau isian tutup sebelumnya malam itu bila tutup ulang — K33), timbang: {merk: kg},
 * status: {laci|rekening|sisih|timbang|amankan: belum|beres|lewat} }. Satu tempat — dibaca kertas, rekap, dan penulis dokumennya.
 */
/** Jam sungguhan dari objek waktu tulis (w.kini = saat menulis) — bukan tengah hari tanggalnya: tanggal tutup bergantung pada JAM (tanggalTutupAktif). */
export function tdKiniDari(w) { return new Date(String(w.tanggal) + 'T' + (/^\d\d:\d\d$/.test(String(w.jam || '')) ? w.jam : '12:00') + ':00'); }   // tanggal + jam tulis (w.kini = jam perangkat, bukan jam cadangan)
export function hitungTutup(D, kini) {
  // paket A (TH-4): uang yang SUDAH dipindah ke brankas di tablet (amankanTetap) adalah fakta, bukan pilihan langkah — langkah amankan selalu beres selama hitungan
  // tablet dipakai (dulu status yang terbalik ke "belum" membuat pindahUang tidak ditulis: titik laci kelebihan, brankas kekurangan). Keluar = Lepas hitungan tablet.
  const amankanKunci = !!D.dariHitung && Number.isInteger(D.amankanTetap) && D.amankanTetap > 0;
  const iso = tanggalTutupAktif(kini); const lewatMalam = iso !== hariIniIso(kini || new Date()); const A = aturTutup(); const R = ringkasHari(iso); const RL = rumusLaci(iso); const st = amankanKunci ? Object.assign({}, D.status || {}, { amankan: 'beres' }) : (D.status || {}); const beres = (k) => st[k] === 'beres'; const lewat = (k) => st[k] === 'lewat';
  const lembar = D.lembar || {}; const hitung = A.pecahan.reduce((a, p) => a + p * (Number(lembar[p]) || 0), 0) + (Number(D.receh) || 0);
  // owner 22 Nov 2026: hitungan dari tablet — laci SEKARANG = hitungan + uang laci yang tercatat sesudah jam hitung; yang sudah dipindah ke brankas = angka tablet
  // K32 (owner 2 Des 2026): catatan yang ditandai owner "ini terjadi sebelum dihitung" (D.sesudahKeluar) TIDAK ditambahkan — uangnya sudah ada di hitungan
  const tablet = D.dariHitung ? { id: String(D.dariHitung), oleh: String(D.hitungOleh || ''), jam: String(D.hitungJam || ''), sesudah: tdSesudahDipakai(iso, D) } : null;
  const hitungKini = hitung + (tablet ? tablet.sesudah.net : 0); const amankanTetap = amankanKunci ? D.amankanTetap : null;
  // K31 (owner 2 Des 2026, "TANYA TIAP KALI"): tutup lewat 00.00 — uang laci bertanggal hari kalender SESUDAH hari yang ditutup yang tercatat sampai laci dihitung
  // (owner: jam pecahan terakhir diketik D.laciSaat, selain itu saat ini; tablet: hari & jam hitungan) sudah ada di laci yang dihitung. Dipilih "SEKARANG"
  // (tablet: otomatis) → laci hari yang ditutup (laciBuku) = laci yang dihitung − uang hari baru; selisih & laci dibawa ke besok memakai laciBuku, jadi catatan itu
  // TIDAK dobel di laci seharusnya hari berikutnya. "SEBELUM 00.00" = seperti dulu. Saran amankan & batas sisihan tetap dari uang FISIK (hitungKini).
  // Tutup sebelum tengah malam / hitungan tablet sebelum 00.00: UANG tidak ditanya maupun dikurangkan (perilaku lama). Beras yang ditimbang owner sendiri di
  // atas hitungan tablet mengikuti jam timbangnya (kgHB di bawah — tinjauan K31–K34).
  const saatTutup = tdSaat(kini || new Date());
  const hbTablet = !!tablet && /^\d{4}-\d\d-\d\d$/.test(String(D.hitungTgl || '')) && String(D.hitungTgl) > iso; const hbBoleh = hbTablet || (!tablet && lewatMalam);
  // sanggahan K31: TUTUP ULANG sesudah tutup yang terjadi lewat 00.00 — patokannya (titik tutup itu) dipasang sesudah 00.00, jadi hitungan laci sekarang pasti sesudah
  // 00.00 dan hanya SEKARANG yang benar (SEBELUM = malam itu LEBIH, besok KURANG; juga membatalkan pemisahan tutup pertama). Otomatis seperti tablet, tanpa bertanya.
  const hbUlang = hbBoleh && !hbTablet && !!R.sudah && wtSaatTutup(R.sudah.tanggal, R.sudah.jam).slice(0, 10) > iso;
  const saatHitung = !hbBoleh ? '' : hbTablet ? String(D.hitungTgl) + ' ' + String(D.hitungJam || '').slice(0, 5) : TD_SAAT.test(String(D.laciSaat || '')) && String(D.laciSaat) <= saatTutup ? String(D.laciSaat) : saatTutup;
  const HB = hbBoleh ? tdHariBaru(iso, saatHitung.split(' ')[0], saatHitung.split(' ')[1]) : null;   // saatHitung = waktu SETEMPAT 'YYYY-MM-DD HH:MM' (bukan ISO)
  const pilihHB = hbTablet ? 'tablet' : hbUlang ? 'sekarang' : D.hariBaru === 'sekarang' || D.hariBaru === 'sebelum' ? D.hariBaru : ''; const terapHB = !!HB && (pilihHB === 'sekarang' || pilihHB === 'tablet');
  const laciBuku = hitungKini - (terapHB ? HB.net : 0);
  const seharusnya = RL.seharusnya; const selisih = seharusnya === null ? null : laciBuku - seharusnya; const dimaafkan = selisih !== null && Math.abs(selisih) <= A.maafSelisih;
  // T2 (tutup ULANG): potongan QRIS yang SUDAH dicatat tutup sebelumnya malam ini (pengeluaranHarian mdr-) DIBAWA bila langkah Uang QRIS tidak dipilih lagi —
  // draf tutup ulang mulai kosong, dan dulu potongan itu dihapus diam-diam (laba naik, rekening bertambah seolah potongannya kembali). Pola yang sama dengan
  // timbang yang dibawa (TH-5). Angkanya = yang TERCATAT, tidak dihitung ulang; QRIS yang berubah sejak tutup itu DISEBUT (qrisBerubah), tidak diganti diam-diam.
  // Pilihan yang DIKETUK (belum / beda / sudah masuk) tetap mengganti potongan lama (K5 "MDR diganti").
  const mdrSudah = R.sudah && R.sudah.mdr && typeof R.sudah.mdr === 'object' ? R.sudah.mdr : null; const mdrAngka = (v) => (typeof v === 'number' && isFinite(v) ? v : null);
  const mdrDibawa = !!R.sudah && !D.rekPilih && R.mdrTercatat > 0;
  const mdrKiraTadi = !mdrSudah ? null : mdrSudah.dibawa ? mdrAngka(mdrSudah.kiraTadi) : mdrAngka(mdrSudah.kira);
  const mdrBawa = mdrDibawa ? { jam: String((mdrSudah && mdrSudah.dibawa) || R.sudah.jam || ''), jadi: R.mdrTercatat, kiraTadi: mdrKiraTadi, kiraKini: R.mdrKira, qrisBerubah: mdrKiraTadi !== null && mdrKiraTadi !== R.mdrKira } : null;
  const rekNyata = mdrDibawa ? (mdrSudah ? mdrAngka(mdrSudah.nyata) : null) : D.rekPilih === 'beda' && D.rekNyata !== null && D.rekNyata !== undefined && D.rekNyata !== '' ? Math.round(ugAngka(D.rekNyata)) : null;
  const mdrJadi = mdrDibawa ? R.mdrTercatat : D.rekPilih === 'beda' && rekNyata !== null ? Math.max(0, R.qris - rekNyata) : D.rekPilih === 'sudah' ? R.mdrKira : 0;   // 'belum' & kosong: tidak dicatat (dicek besok) — kosong di tutup ulang: potongan tadi dibawa (T2)
  const labaHari = R.labaSebelumMdr - (mdrDibawa ? R.mdrTercatat : D.rekPilih === 'belum' || !D.rekPilih ? R.mdrKira : mdrJadi);
  const saranSisih = Math.max(0, Math.round(labaHari * A.persenSisih / 100 / 1000) * 1000); const sisihN = D.sisih === null || D.sisih === undefined || D.sisih === '' ? saranSisih : Math.max(0, Math.round(ugAngka(D.sisih)));
  // TUTUP ULANG (koreksi): sisihan & amankan malam ini yang SUDAH ditulis tetap ada (uangnya sudah pindah); yang dikerjakan lagi sekarang MENAMBAH, laci akhir = hitungan sekarang − yang pindah sesudah hitungan ini.
  const sisihLama = R.sudah ? Number((ambilAmplopLaba().find((a) => String(a.id) === 'am-' + iso) || {}).nominal) || 0 : 0; const amankanLama = R.sudah ? Number((ambilPindahUang().find((p) => String(p.id) === 'pd-' + iso) || {}).nominal) || 0 : 0; const mdrLama = R.mdrTercatat;
  // K33 (owner 2 Des 2026, butir TH-7): isian "tinggal di laci malam ini" (D.tinggal) — kosong = setelan kembalian A.kembalian. Hanya draf malam ini: setelan
  // aturanToko/tutupHari TIDAK disentuh (tablet tetap memakai setelan). Tidak berlaku bila uangnya sudah dipindah di tablet (amankanTetap, K16/K25). Dihitung dari
  // uang FISIK (hitungKini, sama dengan saran amankan K31): yang ditinggal = isi laci sebenarnya sesudah tutup; buku laci (laciAkhir) = itu − uang hari baru.
  // Sanggahan K33: TUTUP ULANG (koreksi) di malam yang sama masih "malam itu". Isian tutup sebelumnya (R.sudah.tinggalDiminta) jadi BAWAAN bila isian kosong.
  // Dulu draf baru (kosong) kembali ke setelan, sehingga lembar menyarankan memindah lagi selisih isian − setelan ke brankas dan keputusan malam itu terbalik.
  // Bawaan ini tidak berlaku untuk hitungan tablet (amankanTetap). Isian yang diketik tetap menang.
  const tinggalTadi = R.sudah && typeof R.sudah.tinggalDiminta === 'number' && isFinite(R.sudah.tinggalDiminta) ? R.sudah.tinggalDiminta : null;
  const TB = amankanTetap !== null ? { n: null, tolak: '' } : tdTinggalBaca(D.tinggal); const tinggalDiminta = TB.n;
  const tinggalBawaan = amankanTetap === null && tinggalDiminta === null ? tinggalTadi : null; const tinggalIsian = tinggalDiminta !== null ? tinggalDiminta : tinggalBawaan;
  const tinggal = tinggalIsian !== null ? tinggalIsian : A.kembalian;
  const sisihBaru = beres('sisih') ? sisihN : 0; const amankanN = amankanTetap !== null ? amankanTetap : Math.max(0, hitungKini - sisihBaru - tinggal); const amankanBaru = beres('amankan') ? amankanN : 0; const laciAkhir = laciBuku - sisihBaru - amankanBaru;
  const tolakTinggal = TB.tolak || (tinggalDiminta !== null && hitung > 0 && tinggalDiminta > hitungKini - sisihBaru ? 'Tinggal di laci ' + RP(tinggalDiminta) + ' lebih dari uang yang ada di laci (' + RP(hitungKini - sisihBaru) + (sisihBaru ? ' sesudah disisihkan ' + RP(sisihBaru) : '') + ')' : '');
  // K33: jejak di dokumen hanya bila isian benar-benar dipakai memindah uang malam ini. Sanggahan K33: tutup ulang TANPA pemindahan baru membawa isian tutup
  // sebelumnya selama uang malam ini sudah diamankan (amankanLama > 0): brankas masih memuat uang yang dipindah karena isian itu. Hitungan tablet yang memindah
  // uang memakai setelan, jadi tidak membawa jejak.
  const tinggalDipakai = amankanBaru > 0 ? (amankanTetap === null ? tinggalIsian : null) : amankanLama > 0 ? tinggalTadi : null;
  const sisihJadi = sisihLama + sisihBaru, amankanJadi = amankanLama + amankanBaru;
  // paket A (TH-5, TH-6): "sistem" pembanding timbang. TH-6: hitungan tablet membawa sistem SAAT DITIMBANG (D.timbangSistem) — jualan sesudah ditimbang tidak
  // jadi "lebih" palsu; buku sesudah = buku sekarang + beda. TH-5 (tutup ULANG): buku sekarang sudah memuat penyesuaian timbang tutup sebelumnya (dariTutup), jadi
  // sistem dasar = buku − Σ penyesuaian lama merek itu (penyesuaian baru MENGGANTIKAN yang lama persis); sistem tablet dikurangi hanya bila hitungannya dikirim
  // SESUDAH tutup sebelumnya (baru saat itu buku tablet sudah memuatnya). Catatan: sistem tablet dari cache tablet — jualan perangkat lain yang belum sampai ke
  // tablet saat menimbang bisa membuat "kurang" palsu.
  const pyLama = {}; if (R.sudah) ambilPenyesuaianStok().forEach((x) => { if (x && x.dariTutup === iso && x.merk) pyLama[x.merk] = tdB1((pyLama[x.merk] || 0) + (Number(x.selisihKg) || 0)); });
  const tabletSesudahTutup = !!(D.dariHitung && R.sudah && wtSaatCatatan(D.hitungTgl || iso, D.hitungJam) > wtSaatTutup(R.sudah.tanggal, R.sudah.jam));
  // K31: beras hari baru — buku hari yang ditutup tidak memuat jualan sesudah 00.00, karungnya sudah berkurang. Pilihan "SEKARANG" / tablet: kg yang terjual sesudah
  // 00.00 sampai jam timbang (owner: jam kg diketik D.timbangSaat[merk], selain itu saat ini; tablet: jam hitungan) dikurangkan dari pembanding (bukan dari buku).
  // Tinjauan K31–K34 (temuan 1): jam timbang mengikuti SIAPA yang menimbang, bukan jenis hitungan lacinya. Angka yang diketik / di-Cocok-kan owner di draf ini
  // (D.timbangSaat — "Pakai hitungan ini" & "Lepas" mengosongkannya) memakai jamnya sendiri; jam hitungan tablet hanya untuk angka timbang KIRIMAN tablet.
  // Dulu: hitungan tablet sebelum 00.00 → tidak ada yang dikurangkan; sesudah 00.00 → jam hitungan tablet. Owner yang menimbang sendiri 04.20 sesudah jual
  // 03.35 mendapat penyesuaian stok palsu sebesar jual itu (karung terpotong dua kali). Beras yang ditimbang owner di atas hitungan tablet DITANYA
  // (keputusan owner 2 Des 2026 "tanya tiap kali" — sama dengan lembar owner): ditimbang SEKARANG atau SEBELUM 00.00 (D.hariBaru; uang laci tetap dari tablet).
  const tdJamTimbang = (merk) => { const t = (D.timbangSaat || {})[merk]; return TD_SAAT.test(String(t || '')) && String(t) <= saatTutup ? String(t) : ''; };
  const kgKiriman = (merk) => !!tablet && !tdJamTimbang(merk) && !ugKosong((D.timbang || {})[merk]);
  const kgOwnerTablet = !!tablet && lewatMalam;
  // tutup ULANG sesudah tutup yang terjadi lewat 00.00: timbang sekarang pasti sesudah 00.00 — otomatis SEKARANG (alasan yang sama dengan hbUlang)
  const kgUlang = kgOwnerTablet && !!R.sudah && wtSaatTutup(R.sudah.tanggal, R.sudah.jam).slice(0, 10) > iso;
  const pilihKg = !kgOwnerTablet ? '' : kgUlang ? 'sekarang' : D.hariBaru === 'sekarang' || D.hariBaru === 'sebelum' ? D.hariBaru : '';
  const kgPeta = {}; const kgHB = (merk) => { const kir = kgKiriman(merk); if (kir ? !hbTablet : !lewatMalam) return 0;
    const s = kir ? saatHitung : tdJamTimbang(merk) || saatTutup; if (!kgPeta[s]) kgPeta[s] = tdKgHariBaru(iso, s); return kgPeta[s][merk] || 0; };
  const timbang = barangTimbang(iso).map((m) => { const x = (D.timbang || {})[m.merk]; const nyata = x === undefined || x === null || x === '' ? null : tdB1(ugAngka(x));
    const ts = D.dariHitung && D.timbangSistem && typeof D.timbangSistem[m.merk] === 'number' && isFinite(D.timbangSistem[m.merk]) ? D.timbangSistem[m.merk] : null;
    const kgAda = kgHB(m.merk); const kgPakai = kgOwnerTablet && !kgKiriman(m.merk) ? (pilihKg === 'sekarang' ? kgAda : 0) : terapHB ? kgAda : 0;
    const sistem = ts !== null ? tdB1(ts - (tabletSesudahTutup ? (pyLama[m.merk] || 0) : 0) - kgPakai) : tdB1(m.sistem - (pyLama[m.merk] || 0) - kgPakai);
    const beda = nyata === null ? 0 : tdB1(nyata - sistem); return Object.assign({}, m, { sistem, sistemBuku: m.sistem, kgHariBaru: kgPakai, kgHariBaruAda: kgAda, nyata, beda, rp: tdRpSelisih(m.merk, beda, m.hpp, iso), teks: nyata === null ? 'belum' : beda === 0 ? 'cocok' : (beda > 0 ? 'lebih ' : 'kurang ') + KG(Math.abs(beda)) }); });
  // K31: yang DITANYA (owner, tidak lewat tablet) — ada uang laci hari baru, atau beras hari baru pada merek yang sudah ditimbang. Tablet: uang & timbang kiriman
  // tablet otomatis, tanpa bertanya (beras yang ditimbang owner sendiri di lembar tablet: kgOwner di bawah).
  const kgDitimbang = timbang.filter((m) => m.nyata !== null && m.kgHariBaruAda > 0);
  const tanyaHB = hbBoleh && !hbTablet && !hbUlang && (HB.n > 0 || kgDitimbang.length > 0);
  // tinjauan K31–K34 (temuan 1): beras yang ditimbang OWNER di atas hitungan tablet dan sudah ada jualannya sesudah 00.00 sebelum ditimbang (hanya lembar tablet)
  const kgOwner = kgOwnerTablet ? timbang.filter((m) => m.nyata !== null && m.kgHariBaruAda > 0 && !kgKiriman(m.merk)) : []; const tanyaKg = kgOwner.length > 0 && !kgUlang;
  const hariBaru = (hbBoleh && (tanyaHB || ((hbTablet || hbUlang) && (HB.n > 0 || timbang.some((m) => m.kgHariBaru > 0))))) || kgOwner.length ? Object.assign({}, HB || tdHariBaru(iso, '', ''), { pilih: hbBoleh ? pilihHB : '', terapkan: terapHB, tanya: tanyaHB, tablet: hbTablet, ulang: hbUlang ? String(R.sudah.jam || '') : '', saatHitung,
    kg: timbang.filter((m) => m.nyata !== null && m.kgHariBaruAda > 0).map((m) => ({ merk: m.merk, kg: m.kgHariBaruAda, dipakai: m.kgHariBaru > 0 })) },
    kgOwner.length ? { kgTanya: tanyaKg, kgPilih: pilihKg, kgUlang, kgOwner: kgOwner.map((m) => ({ merk: m.merk, kg: m.kgHariBaruAda, saat: tdJamTimbang(m.merk) || saatTutup })) } : {}) : null;
  // sanggahan K31: uang hari baru MINUS (lebih banyak keluar dari laci) disebut "sudah keluar dari laci", bukan "−Rp… sudah di laci"
  const uangHB = hariBaru && HB && HB.n ? RP(Math.abs(HB.net)) + ' (' + HB.n + ' catatan sesudah 00.00) sudah ' + (HB.net < 0 ? 'keluar dari laci' : 'di laci') : '';
  const tolakUangHB = hariBaru && hariBaru.tanya && !pilihHB ? 'Tutup lewat tengah malam: ' + [uangHB ? 'uang hari baru ' + uangHB : '', kgDitimbang.length ? 'beras terjual sesudah 00.00 sebelum ditimbang' : ''].filter(Boolean).join(' dan ') + ' — pilih dulu: dihitung SEKARANG atau SEBELUM 00.00' : '';
  // tinjauan K31–K34 (temuan 1): pertanyaan beras di lembar tablet — hanya menahan Tutup, bukan langkah laci (laci dari hitungan tablet)
  const tolakKgHB = hariBaru && hariBaru.kgTanya && !pilihKg ? 'Tutup lewat tengah malam: beras terjual sesudah 00.00 sebelum ditimbang (' + kgOwner.map((m) => m.merk + ' ' + KG(m.kgHariBaruAda)).join(', ') + ') — pilih dulu: ditimbang SEKARANG atau SEBELUM 00.00' : '';
  const tolakHariBaru = tolakUangHB || tolakKgHB;
  const tolakHBLaci = tolakUangHB && HB.n > 0 ? tolakUangHB : '';
  // TH-5: timbang tutup sebelumnya untuk merek yang TIDAK ditimbang ulang sekarang tetap berlaku (penyesuaiannya tidak dihapus) — dibawa ke dokumen & rekap
  const ulangKini = beres('timbang') ? timbang.filter((m) => m.nyata !== null).map((m) => m.merk) : [];
  const timbangDibawa = R.sudah ? (Array.isArray(R.sudah.timbang) ? R.sudah.timbang : []).filter((x) => x && x.merk && ulangKini.indexOf(String(x.merk)) < 0)
    .map((x) => ({ merk: String(x.merk), sistem: Number(x.sistem) || 0, fisik: Number(x.fisik) || 0, dibawa: String(x.dibawa || R.sudah.jam || '') })) : [];
  const belumTimbang = timbang.filter((m) => m.nyata === null).length; const bedaTimbang = tdB1(timbang.reduce((a, m) => a + m.beda, 0));
  const tolakLaci = !(hitung > 0) ? 'Hitung dulu uangnya' : tolakHBLaci ? tolakHBLaci : amankanTetap !== null && hitungKini < amankanTetap ? 'Hitungan laci (' + RP(hitungKini) + ') lebih kecil dari yang sudah dipindah ke brankas (' + RP(amankanTetap) + ')' : seharusnya === null ? '' : (!dimaafkan && !D.alasan ? 'Selisihnya di luar yang dimaafkan — pilih alasannya' : '');
  const tolakRek = D.rekPilih === 'beda' ? (!(rekNyata > 0) ? 'Ketik jumlah yang benar-benar masuk' : rekNyata > R.qris ? (R.qrisBon || R.qrisKasbon ? 'Lebih besar dari uang QRIS hari ini (' + RP(R.qris) + ' = penjualan ' + RP(R.qrisJual) + (R.qrisBon ? ' + bayar bon ' + RP(R.qrisBon) : '') + (R.qrisKasbon ? ' + kasbon kembali ' + RP(R.qrisKasbon) : '') + ')' : 'Lebih besar dari penjualan QRIS hari ini (' + RP(R.qris) + ')') + ' — uang lain yang ikut masuk dicatat di Pindah uang atau Owner & toko' : '') : '';
  const sisaLaci = hitungKini - (beres('amankan') && amankanTetap !== null ? amankanTetap : 0);
  const tolakSisih = !beres('laci') ? 'Hitung laci dulu' : sisihN > sisaLaci ? 'Laci cuma ' + RP(sisaLaci) + (sisaLaci < hitungKini ? ' sesudah dipindah ke brankas' : '') : !(sisihN > 0) ? 'Nominalnya nol — lewati saja' : '';
  const tolakAman = !beres('laci') ? 'Hitung laci dulu' : amankanTetap !== null ? '' : tolakTinggal ? tolakTinggal : !(amankanN > 0) ? (tinggalIsian !== null ? 'Isi laci tidak lebih dari yang ditinggal malam ini ' + RP(tinggalIsian) + (tinggalDiminta === null ? ' (isian tutup jam ' + String(R.sudah.jam || '') + ')' : '') : 'Isi laci tidak lebih dari uang kembalian ' + RP(A.kembalian)) : '';
  // K33: isian tinggal yang salah (bukan angka / minus / lebih dari uang di laci) menahan Tutup selama langkah Amankan beres — jumlah yang dipindah bergantung padanya
  const tolakTinggalTutup = beres('amankan') && amankanTetap === null && tolakTinggal ? tolakTinggal : '';
  const dilewati = LANGKAH_TUTUP.filter((l) => l[0] !== 'rekap' && !beres(l[0]) && !(l[0] === 'timbang' && timbangDibawa.length) && !(l[0] === 'rekening' && mdrDibawa)).map((l) => l[1]);
  const tolakTutup = !beres('laci') ? 'Hitung uang di laci dulu — cuma itu yang tidak boleh dilewati' : tolakHariBaru;
  const S = RL.S1 || saldoKantong(iso);
  return { iso, A, R, RL, S, hitung, hitungKini, laciBuku, hariBaru, tolakHariBaru, tablet, amankanTetap, seharusnya, selisih, dimaafkan, perluAlasan: hitung > 0 && selisih !== null && !dimaafkan && !tolakHBLaci, tolakLaci, rekNyata, mdrJadi, mdrLama, mdrDicatat: mdrDibawa || D.rekPilih === 'sudah' || (D.rekPilih === 'beda' && rekNyata !== null), mdrDibawa: mdrBawa, labaHari, saranSisih, sisihN, sisihLama, sisihBaru, sisihJadi, amankanN, amankanLama, amankanBaru, amankanJadi, laciAkhir, timbang, timbangDibawa, belumTimbang, bedaTimbang, tolakRek, tolakSisih, tolakAman, dilewati, tolakTutup: tolakTutup || tolakTinggalTutup, koreksi: !!R.sudah,
    tinggal, tinggalDiminta, tinggalTadi, tinggalBawaan, tinggalDipakai, tolakTinggal,
    selisihTeks: !(hitung > 0) ? 'belum dihitung' : tolakHBLaci ? 'Lewat tengah malam: pilih dulu kapan laci dihitung — selisihnya bergantung pada pilihan itu' : seharusnya === null ? 'seharusnya tidak bisa dihitung (titik kas belum disetel) — selisih TIDAK BISA DITANYA, bukan berarti cocok' : selisih === 0 ? 'PAS — tidak ada selisih' : (selisih > 0 ? 'LEBIH ' : 'KURANG ') + RP(Math.abs(selisih)) + (dimaafkan ? ' · masih dimaafkan (sampai ' + RP(A.maafSelisih) + ')' : ''),
    rekCatatan: mdrBawa ? 'Potongan QRIS ' + RP(mdrBawa.jadi) + ' dari tutup jam ' + mdrBawa.jam + ' tetap tercatat' + (mdrBawa.qrisBerubah ? ' — QRIS berubah sejak itu (perkiraan sekarang ' + RP(R.mdrKira) + '): pilih lagi bila potongannya ikut berubah' : ' — pilih lagi hanya bila mau menggantinya')
      : D.rekPilih === 'sudah' ? 'sudah masuk ' + RP(R.qris - R.mdrKira) + ' (potongan perkiraan ' + RP(R.mdrKira) + ')' : D.rekPilih === 'belum' ? 'BELUM masuk semua — dicek lagi besok, potongan belum dicatat' : D.rekPilih === 'beda' && rekNyata !== null ? 'masuk ' + RP(rekNyata) + ' · potongan sebenarnya ' + RP(R.qris - rekNyata) : 'QRIS ' + RP(R.qris) + ' · potongan kira-kira ' + RP(R.mdrKira),
    cod: ajCodBelumSetor(iso), kalimatCod: ajKalimatCod(ajCodBelumSetor(iso)), titipan: tpMenungguSampai(iso),
    lewatMalam, kalimatTanggal: lewatMalam ? 'Lewat tengah malam: yang ditutup hari ' + tanggalPendek(iso) + ' (hari dagang kemarin). Tutup sebelum jam ' + '12 siang = menutup hari kemarin.' : '',
    status: LANGKAH_TUTUP.map((l) => ({ id: l[0], judul: l[1], st: l[0] === 'rekap' ? (R.sudah ? 'beres' : 'belum') : beres(l[0]) ? 'beres' : lewat(l[0]) ? 'dilewati' : l[0] === 'laci' ? 'wajib' : 'belum' })) };
}
/**
 * K31 (sanggahan): pilihan SEKARANG / SEBELUM 00.00 diketuk → patch draf. Timbang yang diisi tombol "Cocok" (D.timbangCocok[merk]) berarti "sama dengan
 * catatan", bukan angka beku: bila catatan pembandingnya bergeser karena pilihan ini (beras terjual sesudah 00.00 dikurangkan / tidak), angkanya ikut catatan
 * yang baru — dulu Cocok yang diketuk sebelum memilih jadi penyesuaian stok palsu (lebih / kurang sebesar kg hari baru). Angka yang DIKETIK tetap (timbangan).
 */
export function tdPilihHariBaru(D, p, kini) {
  const patch = { hariBaru: p === 'sekarang' || p === 'sebelum' ? p : '' }; const C = (D && D.timbangCocok) || {};
  if (!Object.keys(C).some((m) => C[m])) return patch;
  const t = Object.assign({}, D.timbang || {}); let ubah = false;
  // tinjauan K31–K34 (temuan 2): hanya merek yang MASIH berisi angka timbang di draf. Tanda Cocok tanpa angka (sisa draf sebelum "Pakai hitungan" / "Lepas")
  // dulu mengisi lagi timbang yang sudah dikosongkan — tercatat "semua cocok" padahal langkah Timbang dilewati.
  hitungTutup(Object.assign({}, D, patch), kini).timbang.forEach((m) => { if (!C[m.merk] || !(m.kgHariBaruAda > 0) || ugKosong(t[m.merk])) return; const x = String(m.sistem).replace('.', ','); if (t[m.merk] !== x) { t[m.merk] = x; ubah = true; } });
  if (ubah) patch.timbang = t; return patch;
}
/** K31: uang hari baru dipisah dari laci hari yang ditutup (pilihan "SEKARANG" / hitungan tablet sesudah 00.00) dan ada catatannya. */
export const tdHbDipisah = (H) => !!(H && H.hariBaru && H.hariBaru.terapkan && H.hariBaru.n > 0);
/** K32: ada catatan sesudah hitungan tablet yang ditandai owner "terjadi sebelum dihitung" (tidak ditambahkan ke laci sekarang). */
export const tdAdaDikeluarkan = (H) => !!(H && H.tablet && H.tablet.sesudah && Array.isArray(H.tablet.sesudah.dikeluarkan) && H.tablet.sesudah.dikeluarkan.length > 0);
/** Baris rekap (dibaca kertas, teks WA, dan dokumen). */
export function rekapTutup(H) {
  const R = H.R; const rows = [[(R.retur ? 'Penjualan · ' : 'Omzet · ') + R.nota + ' nota', RP(R.omzet), ''], ['  tunai', RP(R.tunai), ''], ['  QRIS', RP(R.qrisJual), '']].concat(R.transferJual ? [['  transfer', RP(R.transferJual), '']] : []).concat([['  bon baru', RP(R.kredit), '']]).concat(R.retur ? [['Retur & refund', '−' + RP(R.retur), ''], ['Omzet (sudah dikurangi retur)', RP(R.omzet - R.retur), '']] : [], [['Bon dibayar tunai', RP(R.bonDibayar), '']]).concat(R.qrisBon > 0 ? [['Bon dibayar QRIS', RP(R.qrisBon), '']] : [], R.qrisKasbon > 0 ? [['Kasbon kembali QRIS', RP(R.qrisKasbon), '']] : [], [
    ['Potongan QRIS (MDR) · ' + (H.mdrDibawa ? 'dari tutup jam ' + H.mdrDibawa.jam : H.mdrDicatat ? (H.rekNyata !== null ? 'sebenarnya' : 'perkiraan') : 'perkiraan, belum dicatat'), '−' + RP(H.mdrDicatat ? H.mdrJadi : R.mdrKira), ''],
    // T2: potongan dibawa dari tutup sebelumnya padahal QRIS sudah berubah sejak itu — disebut, angkanya tidak diganti diam-diam
    ...(H.mdrDibawa && H.mdrDibawa.qrisBerubah ? [['  QRIS berubah sejak tutup ' + H.mdrDibawa.jam, 'perkiraan sekarang −' + RP(H.mdrDibawa.kiraKini) + ' · ulangi langkah Uang QRIS bila potongannya ikut berubah', 'awas']] : []),
    ['Laba hari ini · sudah dipotong MDR', RP(H.labaHari), ''],
    [H.tablet ? 'Laci dihitung ' + (H.tablet.oleh || 'tablet') + ' ' + H.tablet.jam : 'Laci dihitung', H.hitung > 0 ? RP(H.hitung) : 'belum', H.hitung > 0 ? '' : 'awas'],
    // owner 22 Nov 2026: uang laci yang tercatat sesudah hitungan tablet (laci sekarang = hitungan + ini)
    ...(H.tablet && H.tablet.sesudah.n ? [['  tercatat sesudah dihitung', (H.tablet.sesudah.net < 0 ? '−' : '+') + RP(Math.abs(H.tablet.sesudah.net)), '']] : []),
    // K32: catatan sesudah hitungan yang ditandai owner "terjadi sebelum dihitung" — sudah ada di hitungan, tidak ditambahkan. Label ≤ 29 huruf: angkanya sebaris di teksRekap.
    ...(tdAdaDikeluarkan(H) ? [['  ditandai sebelum dihitung', (H.tablet.sesudah.rpKeluar < 0 ? '−' : '+') + RP(Math.abs(H.tablet.sesudah.rpKeluar)) + ' tidak ditambah (' + H.tablet.sesudah.dikeluarkan.length + ' catatan)', '']] : []),
    // K31: uang hari baru (sesudah 00.00) yang sudah di laci saat dihitung — dipisah dari laci hari yang ditutup. Label ≤ 29 huruf: angkanya sebaris di teksRekap.
    ...(tdHbDipisah(H) ? [[H.hariBaru.net < 0 ? '  uang hari baru keluar laci' : '  uang hari baru di laci', (H.hariBaru.net < 0 ? '+' : '−') + RP(Math.abs(H.hariBaru.net)) + ' (00.00–' + H.hariBaru.jam + ', ' + H.hariBaru.n + ' catatan)', '']] : []), ['Selisih laci', H.hitung > 0 ? (H.selisih === null ? 'tidak bisa dihitung' : H.selisih === 0 ? 'pas' : RP(H.selisih) + (H.perluAlasan && H.alasanJadi ? ' · ' + H.alasanJadi : '')) : '—', H.hitung > 0 && H.selisih !== 0 ? 'awas' : ''],
    ['Disisihkan ke amplop laba', H.sisihJadi > 0 ? RP(H.sisihJadi) : (H.status.find((s) => s.id === 'sisih').st === 'dilewati' ? 'dilewati' : 'belum'), ''], ['Diamankan ke brankas', H.amankanJadi > 0 ? RP(H.amankanJadi) : (H.status.find((s) => s.id === 'amankan').st === 'dilewati' ? 'dilewati' : 'belum'), ''],
    // K33: isian "tinggal di laci malam ini" yang dipakai memindah uang (bukan setelan kembalian) — disebut supaya brankas yang beda dari biasanya terbaca sebabnya
    ...(H.tinggalDipakai !== null && H.tinggalDipakai !== undefined ? [['  tinggal di laci malam ini', RP(H.tinggalDipakai) + ' (isian owner, bukan setelan kembalian)', '']] : []),
    ['Timbang cepat', tdTeksTimbang(H), ''],
    ['Tinggal di laci', H.hitung > 0 ? RP(H.laciAkhir) + (tdHbDipisah(H) ? ' (tanpa uang hari baru)' : '') : '—', 'jumlah'],
    ...(tdHbDipisah(H) && H.hitung > 0 ? [['  di laci sebenarnya', RP(H.laciAkhir + H.hariBaru.net), '']] : [])],
    // B3: bayar di tempat hari ini yang uangnya belum pulang — bukan uang laci; disebut supaya tidak dianggap selisih / hilang
    H.cod && H.cod.length ? [['Bayar di tempat BELUM disetor · ' + H.cod.map((x) => x.pengantar || 'pengantar').filter((p, i, a) => a.indexOf(p) === i).join(', '), RP(H.cod.reduce((a, x) => a + x.sisa, 0)), 'awas']] : [],
    // owner 21 Nov 2026: titipan uang keluar dari tablet yang belum diputus — laci fisik sudah berkurang, buku belum
    H.titipan && H.titipan.n ? [['Titipan uang keluar tablet BELUM diputus · ' + H.titipan.n, RP(H.titipan.rp), 'awas']] : [],
    // owner 24 Nov 2026: transfer masuk rekening hari ini — dicocokkan dengan mutasi rekening usaha (bukan uang laci, tanpa MDR)
    R.transferJual || R.transferBon ? [['Transfer masuk rekening · cocokkan dengan mutasi rekening usaha', RP(R.transferJual + R.transferBon), '']] : []);
  return rows.map((r) => ({ a: r[0], b: r[1], kelas: r[2] }));
}
/**
 * paket A (UK-12): bentuk H (seperti hitungTutup) dari DOKUMEN tutupHari tersimpan — dibaca rekapTutup / teksRekap untuk Kirim WA & Cetak rekap sesudah aplikasi
 * dibuka ulang (draf malam itu sudah dibuang). Dulu layar menyusun draf tiruan (lembar { 1: kasFisikLaci }, hanya laci beres): rekapnya menulis QRIS, sisih,
 * timbang & amankan "belum" / "Tidak dikerjakan" dan selisih dihitung ulang dari keadaan SEKARANG. Angka malam itu dibaca dari dokumen (laci dihitung &
 * dari tablet, selisih, alasan, potongan QRIS, laba, sisihan, amankan, laci dibawa ke besok, timbang termasuk yang dibawa dari tutup sebelumnya, langkah &
 * yang dilewati); omzet, per jenis, bayar di tempat & titipan tetap dari catatan hari itu (sama dengan hitungTutup).
 */
export function tdHitungDariDok(dok) {
  if (!dok || !dok.tanggal) return null;
  const iso = String(dok.tanggal); const R = ringkasHari(iso); const n = (v) => Number(v) || 0;
  const dt = dok.dariTablet && typeof dok.dariTablet === 'object' ? dok.dariTablet : null;
  // K32: catatan yang ditandai owner "terjadi sebelum dihitung" (dariTablet.dikeluarkan [{ id, ids, n (rupiah bertanda), jam, jenis }]) — disebut di rekap
  const kel = dt && Array.isArray(dt.dikeluarkan) ? dt.dikeluarkan.filter((x) => x && typeof x === 'object').map((x) => ({ id: String(x.id || ''), ids: Array.isArray(x.ids) ? x.ids.map(String) : [], jenis: String(x.jenis || ''), jam: String(x.jam || ''), rp: n(x.n), keluar: true })) : [];
  const tablet = dt ? { id: String(dt.id || ''), oleh: String(dt.oleh || ''), jam: String(dt.jam || ''), sesudah: { net: n(dt.sesudah), n: n(dt.sesudah) ? 1 : 0, dikeluarkan: kel, rpKeluar: kel.reduce((a, x) => a + x.rp, 0) } } : null;
  // K31: kasFisikLaci = laci hari yang ditutup (uang hari baru yang dipisah sudah dikurangkan); laci saat dihitung = itu + uang hari baru
  const hb = dok.hariBaru && typeof dok.hariBaru === 'object' ? dok.hariBaru : null; const hbPisah = !!hb && (hb.pilih === 'sekarang' || hb.pilih === 'tablet');
  const hariBaru = hb ? { pilih: String(hb.pilih || ''), terapkan: hbPisah, tanya: false, tablet: hb.pilih === 'tablet', net: hbPisah ? n(hb.net) : 0, n: hbPisah ? n(hb.n) : 0, tanggal: String(hb.tanggal || ''), jam: String(hb.jam || ''), id: Array.isArray(hb.id) ? hb.id.slice() : [] } : null;
  const laciBuku = n(dok.kasFisikLaci); const hitungKini = laciBuku + (hariBaru ? hariBaru.net : 0); const hitung = dt && typeof dt.hitung === 'number' ? dt.hitung : hitungKini;
  const langkah = {}; String(dok.langkah || '').split(' ').forEach((x) => { const i = x.indexOf(':'); if (i > 0) langkah[x.slice(0, i)] = x.slice(i + 1); });
  const status = LANGKAH_TUTUP.map((l) => ({ id: l[0], judul: l[1], st: l[0] === 'rekap' ? 'beres' : langkah[l[0]] || (l[0] === 'laci' ? 'beres' : 'belum') }));
  const baris = Array.isArray(dok.timbang) ? dok.timbang.filter((x) => x && x.merk) : [];
  const timbang = baris.filter((x) => !x.dibawa).map((x) => { const sistem = n(x.sistem), nyata = n(x.fisik); const beda = tdB1(nyata - sistem); return { merk: String(x.merk), sistem, nyata, beda, kgHariBaru: n(x.hariBaru), teks: beda === 0 ? 'cocok' : (beda > 0 ? 'lebih ' : 'kurang ') + KG(Math.abs(beda)) }; });
  const timbangDibawa = baris.filter((x) => x.dibawa).map((x) => ({ merk: String(x.merk), sistem: n(x.sistem), fisik: n(x.fisik), dibawa: String(x.dibawa) }));
  // tinjauan K17: dokumen hanya menyimpan barang yang SUDAH ditimbang. Langkah timbang yang tidak beres (belum / dilewati): barang terlaris hari itu yang tidak
  // ditimbang dihitung ulang dari jualan hari itu (sama dengan hitungTutup) — dulu selalu 0, rekapnya "tidak ada beras karung/literan keluar" padahal ada
  // yang tidak ditimbang. Langkah beres = semua sudah ditimbang (tombol CATAT HASIL TIMBANG menolak bila masih ada yang belum).
  const sudahDitimbang = timbang.map((m) => m.merk);
  const belumTimbang = (status.find((s) => s.id === 'timbang') || {}).st === 'beres' ? 0 : barangTimbang(iso).filter((m) => sudahDitimbang.indexOf(String(m.merk)) < 0).length;
  const mdr = dok.mdr && typeof dok.mdr === 'object' ? dok.mdr : {}; const rekNyata = mdr.nyata === null || mdr.nyata === undefined || mdr.nyata === '' ? null : n(mdr.nyata);
  return { iso, R, dariDok: true, hitung, hitungKini, laciBuku, hariBaru, tablet, amankanTetap: dt && n(dt.amankan) > 0 ? n(dt.amankan) : null, selisih: wtSelisih(dok), perluAlasan: !!dok.alasanSelisih, alasanJadi: String(dok.alasanSelisih || ''),
    mdrJadi: n(mdr.jadi), mdrDicatat: !!mdr.dibawa || mdr.pilih === 'sudah' || (mdr.pilih === 'beda' && rekNyata !== null), rekNyata,
    // T2: potongan QRIS yang dibawa dari tutup sebelumnya (mdr.dibawa = jam tutup asal, kiraTadi = perkiraan saat itu, kira = perkiraan saat tutup ini)
    mdrDibawa: mdr.dibawa ? { jam: String(mdr.dibawa), jadi: n(mdr.jadi), kiraTadi: typeof mdr.kiraTadi === 'number' ? mdr.kiraTadi : null, kiraKini: n(mdr.kira), qrisBerubah: typeof mdr.kiraTadi === 'number' && mdr.kiraTadi !== n(mdr.kira) } : null, labaHari: n(dok.labaHari), sisihJadi: n(dok.sisihJadi), amankanJadi: n(dok.amankanJadi),
    laciAkhir: n(dok.kasAwalBesokLaci), timbang, timbangDibawa, belumTimbang, bedaTimbang: tdB1(timbang.reduce((a, m) => a + m.beda, 0)), status, dilewati: Array.isArray(dok.dilewati) ? dok.dilewati.slice() : [],
    cod: ajCodBelumSetor(iso), titipan: tpMenungguSampai(iso), tinggalDipakai: typeof dok.tinggalDiminta === 'number' && isFinite(dok.tinggalDiminta) ? dok.tinggalDiminta : null };
}
/** Baris rekap "Timbang cepat" — paket A (TH-5): timbang tutup sebelumnya yang dibawa (tidak ditimbang ulang) disebut "dari tutup jam X", bukan dilewati / belum.
 *  "belum" juga dibaca dari belumTimbang: rekap dari dokumen hanya memuat barang yang sudah ditimbang (tinjauan K17). */
function tdTeksTimbang(H) {
  const D = H.timbangDibawa || []; const bawa = D.length ? 'dari tutup jam ' + D.map((x) => x.dibawa).filter((j, i, a) => j && a.indexOf(j) === i).join(' & ') + ': ' + D.map((x) => x.merk + ' ' + (tdB1(x.fisik - x.sistem) === 0 ? 'cocok' : (x.fisik < x.sistem ? 'kurang ' : 'lebih ') + KG(Math.abs(tdB1(x.fisik - x.sistem))))).join(', ') : '';
  // K31: kg terjual sesudah 00.00 yang dikurangkan dari pembanding timbang disebut (bukan susut)
  const hbKg = H.timbang.filter((m) => m.nyata !== null && m.kgHariBaru > 0); const kataHb = hbKg.length ? ' · terjual sesudah 00.00 sebelum ditimbang: ' + hbKg.map((m) => m.merk + ' ' + KG(m.kgHariBaru)).join(', ') : '';
  const kini = H.belumTimbang === 0 && H.timbang.length && H.status.find((s) => s.id === 'timbang').st === 'beres' ? (H.bedaTimbang === 0 ? 'semua cocok' : (H.bedaTimbang < 0 ? 'kurang ' : 'lebih ') + KG(Math.abs(H.bedaTimbang)) + ' (masuk susut)') + kataHb : '';
  if (kini || bawa) return [kini, bawa].filter(Boolean).join(' · ');
  return H.belumTimbang === 0 && H.timbang.length ? (H.bedaTimbang === 0 ? 'semua cocok' : (H.bedaTimbang < 0 ? 'kurang ' : 'lebih ') + KG(Math.abs(H.bedaTimbang)) + ' (masuk susut)') : (H.status.find((s) => s.id === 'timbang').st === 'dilewati' ? 'dilewati' : H.timbang.length || H.belumTimbang ? 'belum' : 'tidak ada beras karung/literan keluar');
}
export function teksRekap(H, iso, jam) {
  const L = ['TOKO BERAS M.IQBAL', 'REKAP TUTUP HARI · ' + tanggalPendek(iso) + (jam ? ' ' + jam : ''), ''];
  // TH-8: label ≤ 29 huruf → angkanya di kolom 30 pada baris yang sama. Label lebih panjang ditulis UTUH di barisnya sendiri, angkanya di baris berikut
  // (kolom 30). Tidak ada yang dipotong: dulu nama pengantar, jumlah titipan, "belum dicatat" potongan QRIS, dan jam hitungan tablet hilang.
  const KOLOM = '                              ';
  rekapTutup(H).forEach((r) => { if (r.a.length <= 29) L.push((r.a + KOLOM).slice(0, 30) + r.b); else L.push(r.a, KOLOM + r.b); });
  const G = geBaris(geRingkas((t) => t === iso), RP); if (G.length) { L.push('', 'Penjualan per jenis:'); G.forEach((x) => L.push('  ' + x[0] + ': ' + x[1])); }
  if (H.dilewati.length) L.push('', 'Tidak dikerjakan: ' + H.dilewati.join(' · '));
  return L.join('\n');
}
/** Kolom mdr dokumen tutupHari. T2: potongan yang DIBAWA dari tutup sebelumnya menyimpan pilihan lama, jam tutup asal (dibawa) & perkiraan saat itu (kiraTadi). */
function tdMdrDok(H, D) {
  const B = H.mdrDibawa; const lama = H.R.sudah && H.R.sudah.mdr && typeof H.R.sudah.mdr === 'object' ? H.R.sudah.mdr : {};
  if (B) return { kira: H.R.mdrKira, jadi: B.jadi, nyata: H.rekNyata, pilih: String(lama.pilih || '') || 'sudah', dibawa: B.jam, kiraTadi: B.kiraTadi };
  return { kira: H.R.mdrKira, jadi: H.mdrDicatat ? H.mdrJadi : 0, nyata: H.rekNyata, pilih: D.rekPilih || '' };
}
/** Susun SEMUA dokumen malam ini sekaligus. D seperti hitungTutup + alasan; yakinUlang wajib bila hari ini sudah pernah ditutup. */
export function susunTutup(D, w, yakinUlang) {
  const H = hitungTutup(D, tdKiniDari(w)); if (H.tolakTutup) return { tolak: H.tolakTutup }; if (H.tolakLaci) return { tolak: H.tolakLaci };
  if (D.rekPilih === 'beda' && H.tolakRek) return { tolak: H.tolakRek };
  // owner 22 Nov 2026: hitungan tablet yang dipakai wajib masih menunggu (owner lain / perangkat lain bisa sudah memutusnya)
  const hlPakai = H.tablet ? cacheMentah('persetujuan').find((m) => String(m.id) === H.tablet.id && m.tindakan === HL_TINDAKAN) : null;
  if (H.tablet && (!hlPakai || (hlPakai.status || 'menunggu') !== 'menunggu')) return { tolak: 'Hitungan laci dari tablet yang dipakai sudah tidak menunggu (' + (hlPakai ? hlPakai.status : 'tidak ditemukan') + ') — lepas hitungannya, lalu hitung atau pakai hitungan lain' };
  if (H.R.sudah && !yakinUlang) return { tolak: 'Hari ini sudah pernah ditutup jam ' + (H.R.sudah.jam || '') + '. Menutup lagi menulis catatan baru; yang lama turun ke riwayat bertanggal, tidak hilang. Ketuk sekali lagi', perluYakin: 'ulang' };
  // kasFisik* = isi SAAT DIHITUNG (sebelum sisihan/amankan malam ini), supaya Σ fisik − seharusnya = selisih laci persis seperti dokumen lama; isi SESUDAH tutup ada di titik kas
  const iso = H.iso; const S = H.S; const mdrBaru = H.mdrDicatat ? H.mdrJadi : 0;
  // owner 26 Nov 2026 (paket brankas & catatan susulan): uang brankas / rekening / amplop yang dicatat sesudah tutup terakhir (bertanggal hari itu) ikut isi malam ini —
  // dulu saldoKantong melewatinya dan titik baru menghapusnya dari buku tempat itu selamanya (contoh: bayar utang ke owner dari brankas sesudah tutup)
  const su = (H.RL && H.RL.susulan) || { rekening: 0, amplop: 0, brankas: 0 }; const rekening = S.ada ? S.rekening + su.rekening : 0; const amplop = S.ada ? S.amplop + su.amplop : 0; const brankas = S.ada ? S.brankas + su.brankas : 0;
  const alasan = H.perluAlasan ? String(D.alasan || '').trim() : (H.selisih === null ? String(D.alasan || 'patokan kas belum bisa dihitung').trim() : '');
  const dokTutup = { id: iso, tanggal: iso, jam: w.jam, omzet: H.R.omzet, jumlahTransaksi: H.R.baris, jumlahNota: H.R.nota, kasSeharusnya: H.RL.kasTotal === undefined ? null : H.RL.kasTotal, kasFisikLaci: H.laciBuku, kasFisikRekening: rekening, kasFisikAmplop: amplop, kasFisikBrankas: brankas,
    selisih: H.selisih, alasanSelisih: alasan, setoranOwner: 0, kasAwalBesokLaci: H.laciAkhir, menggantung: { rapikanKasir: H.R.rapikan, daruratBelumRinci: H.R.darurat }, diubahPada: w.kini,
    sistemBaru: true, aturanSusulan: 2, dihitung: { laci: true, rekening: !!D.rekPilih || !!H.mdrDibawa, amplop: false, brankas: false }, langkah: H.status.map((s) => s.id + ':' + s.st).join(' '), mdr: tdMdrDok(H, D), sisihJadi: H.sisihJadi, amankanJadi: H.amankanJadi, timbang: H.timbang.filter((m) => m.nyata !== null).map((m) => Object.assign({ merk: m.merk, sistem: m.sistem, fisik: m.nyata }, m.kgHariBaru > 0 ? { hariBaru: m.kgHariBaru } : {})), selisihLaci: H.selisih, labaHari: H.labaHari, dilewati: H.dilewati };
  // K31: jejak uang hari baru — pilihan owner (sekarang | sebelum) atau hitungan tablet; net & id[] = catatan sesudah 00.00 yang DIKURANGKAN dari laci hari ini
  // (waktu-tutup-logika wtSusunKoreksi: catatan itu bila dibatalkan / dipulihkan membetulkan malam INI, bukan hari berikutnya). Pilihan "sebelum": tidak ada yang
  // dikurangkan, yang tercatat dibawa di `diabaikan`.
  if (H.hariBaru) { const B = H.hariBaru; dokTutup.hariBaru = Object.assign({ pilih: B.pilih, net: B.terapkan ? B.net : 0, n: B.terapkan ? B.n : 0, tanggal: B.tanggal, jam: B.jam, id: B.terapkan ? B.id.slice() : [] },
    B.ulang ? { otomatis: 'ulang' } : {}, !B.terapkan && B.n ? { diabaikan: { net: B.net, n: B.n } } : {}, B.kg.length ? { kg: B.kg.map((x) => ({ merk: x.merk, kg: x.kg, dipakai: x.dipakai })) } : {},
    // tinjauan K31–K34 (temuan 1): beras yang ditimbang owner di atas hitungan tablet — pilihan owner (atau otomatis tutup ulang) & jam timbangnya
    B.kgOwner ? { kgPilih: B.kgPilih, kgOwner: B.kgOwner.map((x) => ({ merk: x.merk, kg: x.kg, saat: x.saat })) } : {}, B.kgOwner && B.kgUlang ? { kgOtomatis: 'ulang' } : {}); }
  // owner 18 Des 2026 (pisahkan kasir per orang): siapa yang menghitung laci di perangkat owner (hitungan tablet sudah membawa namanya di dariTablet.oleh)
  const penghitung = String(D.dihitungOleh || '').replace(/\s+/g, ' ').trim().slice(0, 40); if (penghitung && !H.tablet) dokTutup.dihitungOleh = penghitung;
  // paket A (TH-5): baris timbang tutup sebelumnya yang dibawa (merek yang tidak ditimbang ulang — penyesuaiannya tetap berlaku), bertanda jam tutup asalnya
  H.timbangDibawa.forEach((x) => dokTutup.timbang.push({ merk: x.merk, sistem: x.sistem, fisik: x.fisik, dibawa: x.dibawa }));
  // owner 22 Nov 2026: laci dihitung di tablet — siapa, jam, hitungan asli, uang laci sesudahnya, yang sudah dipindah ke brankas (kasFisikLaci = laci saat ditutup)
  // paket A: aturanSusulan 2 = sejak paket ini jam baris mesin dibaca dari dokumen asalnya (ugJamGerak) — penyusun koreksi (waktu-tutup-logika) membedakan
  // penutupan yang dihitung dengan aturan lama (catatan berjam "baru" dulu dianggap sebelum tutup)
  // paket A: tglTulis = hari hitungan DITULIS — penyusun koreksi (waktu-tutup-logika) mengenali catatan yang ikut "laci sekarang" (jendela hitungan tablet)
  if (H.tablet) dokTutup.dariTablet = { id: H.tablet.id, oleh: H.tablet.oleh, jam: H.tablet.jam, hitung: H.hitung, sesudah: H.tablet.sesudah.net, amankan: H.amankanTetap || 0, tglTulis: String(D.hitungTgl || iso) };
  // K32 (owner 2 Des 2026): jejak catatan sesudah hitungan yang ditandai owner "terjadi sebelum dihitung" — sesudah = net TANPA catatan itu. Dibaca penyusun
  // koreksi (waktu-tutup-logika wtPenutupanMemuat): catatan ini dianggap SUDAH termuat hitungan, jadi bila dibatalkan / dipulihkan selisih malam ini yang digeser
  // (seperti catatan sebelum hitungan), bukan laci yang dibawa ke besok. Kolom ini hanya ditulis bila ada yang ditandai.
  if (H.tablet && tdAdaDikeluarkan(H)) dokTutup.dariTablet.dikeluarkan = H.tablet.sesudah.dikeluarkan.map((x) => ({ id: x.id, ids: x.ids.slice(), n: x.rp, jam: x.jam, jenis: x.jenis }));
  // paket P6 (owner 27 Nov 2026, A82): catatan bebas Penjaga laci yang ikut hitungannya — tersimpan di malam itu (dibaca kartu Selisih laci, laci-logika)
  if (H.tablet && D.hitungCatatan) dokTutup.dariTablet.catatan = String(D.hitungCatatan).slice(0, 160);
  // K33 (owner 2 Des 2026, butir TH-7): jejak isian "tinggal di laci malam ini" — hanya bila dipakai memindah uang (bukan dari tablet). Setelan kembalian
  // (aturanToko/tutupHari) TIDAK ditulis: isian berlaku malam ini saja. Kosong = kolom ini tidak ada (dokumen sama dengan sebelum K33). Sanggahan K33: tutup
  // ulang tanpa pemindahan baru membawa jejak tutup sebelumnya (hitungTutup tinggalDipakai) — brankas masih memuat uang yang dipindah karena isian itu.
  if (H.tinggalDipakai !== null) dokTutup.tinggalDiminta = H.tinggalDipakai;
  thDorongRiwayat(dokTutup, H.R.sudah);
  const dokumen = [{ koleksi: 'tutupHari', data: dokTutup }, { koleksi: 'amplopLaba', data: { id: 'am-' + iso, tanggal: iso, jam: w.jam, tipe: 'setor', nominal: H.sisihJadi, catatan: 'Sisihan tutup hari' } },
    { koleksi: 'setoranKas', data: { id: 'st-' + iso, tanggal: iso, jam: w.jam, nominal: 0, catatan: 'Tutup hari' } }, { koleksi: 'modalOwner', data: { id: 'mo-st-' + iso, tanggal: iso, jam: w.jam, tipe: 'tarik', nominal: 0, catatan: 'Setoran tutup hari', dariSetoran: 'st-' + iso } }];
  const hapus = [];
  if (H.mdrDicatat && H.mdrJadi > 0 && !H.mdrDibawa) dokumen.push({ koleksi: 'pengeluaranHarian', data: { id: 'mdr-' + iso, kategori: 'toko', untuk: 'toko', tanggal: iso, jam: w.jam, keterangan: 'Potongan QRIS (MDR) · ' + H.R.qrisNota.filter((q) => q.jenis === 'jual').length + ' nota' + (H.R.qrisBon ? ' + ' + H.R.qrisNota.filter((q) => q.jenis === 'bon').length + ' bayar bon' : '') + (H.R.qrisKasbon ? ' + ' + H.R.qrisNota.filter((q) => q.jenis === 'kasbon').length + ' kasbon kembali' : '') + (H.rekNyata !== null ? ' · sebenarnya' : ' · perkiraan'), nominal: H.mdrJadi, dari: 'rekening', mdr: true } });
  else if (!H.mdrDibawa && ambilPengeluaranHarian().some((h) => String(h.id) === 'mdr-' + iso)) hapus.push({ koleksi: 'pengeluaranHarian', id: 'mdr-' + iso });
  if (H.amankanJadi > 0) dokumen.push({ koleksi: 'pindahUang', data: { id: 'pd-' + iso, tanggal: iso, jam: w.jam, dari: 'laci', ke: 'brankas', nominal: H.amankanJadi, alasan: 'Amankan laci (tutup hari)', biayaAdmin: 0, adminNama: '' } });
  // paket A (TH-5): penyesuaian timbang tutup sebelumnya dihapus HANYA untuk merek yang ditimbang ulang sekarang (dulu semua, tanpa syarat — tutup ulang tanpa
  // timbang mengembalikan buku ke angka sebelum ditimbang). Jejak koreksi riwayat barang (koreksiBatal) penyesuaian yang diganti dibawa ke penggantinya.
  const ditimbangUlang = {}; if (D.status && D.status.timbang === 'beres') H.timbang.forEach((m) => { if (m.nyata !== null) ditimbangUlang[m.merk] = true; });
  const jejakLama = {}; ambilPenyesuaianStok().forEach((x) => { if (x.dariTutup !== iso || !ditimbangUlang[x.merk]) return; hapus.push({ koleksi: 'penyesuaianStok', id: x.id });
    if (Array.isArray(x.koreksiBatal) && x.koreksiBatal.length) jejakLama[x.merk] = (jejakLama[x.merk] || []).concat(x.koreksiBatal); });
  if (D.status && D.status.timbang === 'beres') H.timbang.forEach((m) => { if (m.nyata === null || m.beda === 0) return; dokumen.push({ koleksi: 'penyesuaianStok', data: Object.assign({ id: w.idUnik(), tanggal: iso, jam: w.jam, merk: m.merk, kgSistem: m.sistem, kgFisik: m.nyata, selisihKg: m.beda, alasan: 'Timbang cepat tutup hari', nilaiRp: m.rp, hppPerKgSaatOpname: Math.round(m.hpp), dariTutup: iso }, jejakLama[m.merk] ? { koreksiBatal: jejakLama[m.merk] } : {}) }); });
  // titik = isi SESUDAH tutup: S sudah memuat sisihan/amankan/MDR yang ditulis malam ini sebelumnya (bila tutup ulang); yang baru ditambahkan, MDR diganti
  // paket A (uang-kas-T1): dihitungPada = kapan tiap tempat terakhir DIHITUNG FISIK (laci = malam ini; brankas / rekening = Catat isi, dibawa dari patokan sekarang)
  const tLama = ambilTitikKas(); const dihitungPada = Object.assign({}, tLama && tLama.dihitungPada && typeof tLama.dihitungPada === 'object' ? tLama.dihitungPada : {}, { laci: w.kini });
  const titik = { id: 'titikKas', tanggal: iso, laci: H.laciAkhir, rekening: rekening + H.mdrLama - mdrBaru, amplop: amplop + H.sisihBaru, brankas: brankas + H.amankanBaru, diubahPada: w.kini, dihitungPada };
  dokumen.push({ koleksi: 'pengaturan', data: titik });
  // owner 22 Nov 2026: hitungan laci dari tablet hari ini yang masih menunggu — yang dipakai = disetujui, sisanya = dibaca (tidak dipakai); kabarnya terbaca di tablet
  const putus = { diputusTanggal: w.tanggal, diputusJam: w.jam, diputusPada: w.kini };
  cacheMentah('persetujuan').filter((m) => m.tindakan === HL_TINDAKAN && (m.status || 'menunggu') === 'menunggu' && String(m.tanggal || '') === iso).forEach((m) => {
    const dipakai = H.tablet && String(m.id) === H.tablet.id;
    dokumen.push({ koleksi: 'persetujuan', data: Object.assign({}, m, dipakai ? { status: 'disetujui', tutupJam: w.jam } : { status: 'dibaca', balasan: H.tablet ? 'Tidak dipakai — hari ditutup dengan hitungan ' + (H.tablet.oleh || 'tablet') + ' jam ' + H.tablet.jam : 'Tidak dipakai — owner menghitung laci sendiri' }, putus) }); });
  // tutup buku bertahap (d): salinan titik malam ini ikut di dokumen tutupHari-nya — hitungan tutup hari 31 Des tetap bisa jadi patokan kas tahun walau titik kas sudah maju
  dokTutup.titik = { laci: titik.laci, rekening: titik.rekening, amplop: titik.amplop, brankas: titik.brankas, dihitungPada };
  return { dokumen, hapus, titik, H, teks: teksRekap(H, iso, w.jam), patch: { kabar: 'Hari ' + tanggalPendek(iso) + ' ditutup. Laci ' + RP(H.hitung) + (H.selisih === null ? ' (selisih tidak bisa ditanya)' : H.selisih === 0 ? ' pas' : ' selisih ' + RP(H.selisih)) + (H.sisihJadi ? ' · amplop +' + RP(H.sisihJadi) : '') + (H.amankanJadi ? ' · brankas +' + RP(H.amankanJadi) : '') + (H.tinggalDipakai !== null ? ' · laci ditinggal ' + RP(H.tinggalDipakai) + ' (malam ini saja)' : '') + (H.mdrDibawa ? ' · potongan QRIS ' + RP(H.mdrJadi) + ' dari tutup jam ' + H.mdrDibawa.jam + ' tetap' + (H.mdrDibawa.qrisBerubah ? ' (QRIS berubah sejak itu — ulangi langkah Uang QRIS bila potongannya ikut berubah)' : '') : H.mdrDicatat && H.mdrJadi ? ' · potongan QRIS ' + RP(H.mdrJadi) + ' jadi biaya' : '') + (H.dilewati.length ? ' · tidak dikerjakan: ' + H.dilewati.join(', ') : '') + (tdHbDipisah(H) ? ' · uang hari baru ' + (H.hariBaru.net < 0 ? '−' : '') + RP(Math.abs(H.hariBaru.net)) + ' (' + H.hariBaru.n + ' catatan sesudah 00.00) dipisah ke ' + tanggalPendek(H.hariBaru.tanggal) : '') + '. Patokan kas maju ke malam ini.' + (H.tablet ? ' Hitungan laci dari tablet (' + (H.tablet.oleh || 'tablet') + ' ' + H.tablet.jam + ') ditandai disetujui.' : '') + (tdAdaDikeluarkan(H) ? ' ' + H.tablet.sesudah.dikeluarkan.length + ' catatan sesudah hitungan ditandai terjadi sebelum dihitung — tidak ditambahkan ke laci.' : ''), kabarAwas: false, tertutup: true, koreksi: false } };
}
/** Penutupan yang sudah ada untuk digambar sesudah tertutup (dari dokumen, bukan draf). */
export function bacaTutup(dok) {
  if (!dok) return null; const fisik = (Number(dok.kasFisikLaci) || 0) + (Number(dok.kasFisikRekening) || 0) + (Number(dok.kasFisikAmplop) || 0) + (Number(dok.kasFisikBrankas) || 0);
  return { jam: dok.jam || '', laci: Number(dok.kasFisikLaci) || 0, selisih: dok.selisihLaci !== undefined ? dok.selisihLaci : dok.selisih, alasan: dok.alasanSelisih || '', sisih: Number(dok.sisihJadi) || 0, amankan: Number(dok.amankanJadi) || 0, mdr: dok.mdr ? Number(dok.mdr.jadi) || 0 : 0, laba: dok.labaHari, dilewati: dok.dilewati || [], sistemBaru: !!dok.sistemBaru, fisik, seharusnya: dok.kasSeharusnya, nKoreksi: (dok.riwayat || []).length, oleh: dok.oleh || '', laciAkhir: Number(dok.kasAwalBesokLaci) || 0, tablet: dok.dariTablet || null, hariBaru: dok.hariBaru && typeof dok.hariBaru === 'object' ? dok.hariBaru : null,
    tinggalDiminta: typeof dok.tinggalDiminta === 'number' && isFinite(dok.tinggalDiminta) ? dok.tinggalDiminta : null };
}
/** Malam-malam terakhir (riwayat tutup hari). */
export function riwayatTutup(n) { return ambilTutupHari().slice().sort((a, b) => String(b.tanggal).localeCompare(String(a.tanggal))).slice(0, n || 7).map((d) => Object.assign({ tanggal: d.tanggal }, bacaTutup(d))); }
