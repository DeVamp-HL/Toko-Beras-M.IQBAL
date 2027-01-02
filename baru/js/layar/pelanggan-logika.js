// LAYAR PELANGGAN — LOGIKA (tanpa DOM): PL1 KENALI PELANGGAN (dikunci owner 18 Sep = gabungan Sketsa · Tampah · Belanja · Jam · Minggu · Benang · Hafalan)
// + PL3 THR PELANGGAN SETIA (Daftar Setia · Meja Bingkisan · Amplop). Dijaga alat-uji/uji_pelanggan_baru.py. Bon (PL2) di bon-logika.js.
//
// Orang = NAMA yang diketik di nota (kunciPelanggan, sama dengan sistem berjalan: nama = kunci, ejaan terbaru menang). Owner & karyawan tidak hafal nama
// (memori orang-dan-peran-toko) → dikenali lewat yang TERLIHAT: cip ciri di kartu, jam biasa datang, hari langganan, yang biasa dibelinya.
// Kartu pelanggan = dokumen `pelangganCatatan` {id = kunci, nama, catatan, ciri, rute} PERSIS simpanCatatanPelanggan index.html 25126 — `ciri` ditulis sebagai
// gabungan cip supaya gerbang KR1 sistem lama (catatanPelangganBerisi: catatan | ciri | rute) membaca orang yang sama sebagai "dikenali"; kolom tambahan
// sistem baru: cip[], asli, kontak, biasa, arah (= rute). Selang = median hari antar-kedatangan, baru dihitung bila ≥ 3 hari kedatangan (memori
// bangku-yang-kosong); "bangku kosong" = sudah ≥ N× selangnya sendiri tidak datang (N setelan owner). Nama kembar TIDAK pernah digabung sendiri — cuma
// ditawarkan (memori nama-pelanggan-teks-bebas); SATUKAN = owner memutuskan, semua dokumen bernama itu ditulis ulang atas satu nama (rupiah tidak berubah).
// Benang (yang datang bukan orangnya) = koleksi baru `pelangganTitip`; angka & daftar kebijakan owner = `aturanToko/pelanggan`.
import { hitungPiutang } from '../mesin/beku.js';
import { kunciPelanggan, catatanPelangganBerisi, pesananBelumTuntas } from '../mesin/pembantu.js';
import { ambilPenjualanSemua, ambilPenjualan, ambilPiutangMutasi, ambilPelangganCatatan, ambilThrPelanggan, ambilPesanan, ambilOrderRutin, cacheMentah, tolakKunci, butuhGet, ringkasArsip, ambilTandaKenal, ambilPenawaran } from '../data/toko.js';
import { KP_BATAS_GET } from '../data/kunci-periode.js';
import { RP, hariIniIso, LEBIH_AMBANG, pecahLebih, ringkasLebih } from '../inti/format.js';
// B2 (owner 17 Nov 2026): tempo faktur bawaan (Atur) & tempo / batas kredit per pelanggan (kartu) — penentu & penjaganya di faktur-logika
import { fkHariSah, fkRupiahSah, fkTempoBawaan, fkStopBonHari, fkSyaratAtur, FK_SYARAT_BATAS, fkTerdaftar, fkPetaTerdaftar, fkBatasBaru, FK_BARU_MAKS } from './faktur-logika.js';
// B3 (owner 18 Nov 2026): tarif ongkir bawaan, yang bisa mengantar, kendaraan — diatur owner di Pelanggan › Atur (dokumen yang juga dibaca tablet Ben)
import { ajAtur, ajBacaAtur } from './antar-logika.js';
// B4 (owner 18 Nov 2026): berapa hari sebelum tanggal kirim pengingat order rutin muncul — diatur owner di Pelanggan › Atur (dokumen yang dibaca tablet)
import { poHariIngat, poBacaAtur, poJadwalSemua, poBerlakuPenawaran } from './pesanan-logika.js';
// PBP-2 (sisa bug 4 Des): SATUKAN memeriksa tingkat harga & harga khusus nama lama (B1) sebelum menulis
import { htAtur } from './harga-tingkat-logika.js';
// B2 (owner 8 Des 2026): ganti nama pelanggan = nama TAMPIL saja (kartu.namaTampil); catatan lama tidak ditulis ulang
import { ntTampil, ntBersih, NT_BATAS } from './nama-tampil-logika.js';

export const TANYA_CIRI = [['siapa', 'Siapa dia'], ['umur', 'Kira-kira umur'], ['badan', 'Perawakan'], ['wajah', 'Wajah & rambut'], ['tampak', 'Yang dipakai'], ['naik', 'Datang naik apa'], ['beli', 'Belinya apa']];   // owner 23 Sep malam: warna kulit & suku/logat DICABUT (putaran 23b)
// ---- PUTARAN 23b (keputusan owner 23 Sep 2026 malam, menggantikan "serinci mungkin" putaran 21): toko TIDAK mencatat suku, ras, atau warna kulit pelanggan.
// Toko disiapkan jadi usaha bercabang; catatan semacam itu tidak berguna untuk usaha dan bisa jadi masalah hukum & nama baik. Pelanggan tetap dikenali lewat
// umur, perawakan, wajah & rambut, yang dipakai, naik apa, beli apa. Dua kelompok lama & 13 cip bawaannya tetap DIKENALI di sini — supaya pintu Atur & kartu
// tertutup, layar tidak pernah menampilkan/menanyakannya, dan data lama bisa dibersihkan (lembar "Bersihkan ciri yang dicabut").
export const GRUP_DICABUT = ['kulit', 'asal'];
export const CIP_DICABUT = ['kulit putih', 'kuning langsat', 'sawo matang', 'kulit gelap', 'Sunda', 'Jawa', 'Betawi', 'Batak', 'Madura', 'Minang / Padang', 'Tionghoa', 'Arab', 'logat daerah lain'];
export const KATA_DICABUT = /\b(kulit|suku|logat|ras|etnis|etnik)(nya)?\b/i;   // per KATA (bukan potongan): "beras" tidak kena "ras"
const KATA_BEBAS_DICABUT = /\b(kulit|suku|logat|ras|etnis|etnik|langsat|sawo matang|sunda|jawa|betawi|batak|madura|minang|padang|tionghoa|arab)(nya)?\b/i;   // teks bebas: CUMA dilaporkan
export const TOLAK_CIRI_DICABUT = 'Toko tidak mencatat suku, ras, atau warna kulit pelanggan.';
const plAturMentah = () => cacheMentah('aturan').find((d) => String(d.id) === 'pelanggan') || null;
/** Cip yang dicabut: 13 cip bawaan kelompok lama, label yang memuat kata terlarang, atau cip owner yang dulu ditaruh di kelompok lama (dibaca dari setelan mentah). */
export function cipTerlarang(nama) {
  const t = String(nama || '').trim(); if (!t) return false; const k = t.toLowerCase();
  if (KATA_DICABUT.test(t) || CIP_DICABUT.some((c) => c.toLowerCase() === k)) return true;
  const a = plAturMentah(); return !!(a && Array.isArray(a.ciriDaftar) && a.ciriDaftar.some((c) => c && GRUP_DICABUT.indexOf(String(c.grup)) >= 0 && String(c.nama || '').trim().toLowerCase() === k));
}
const ciriDicabut = (nama, grup) => GRUP_DICABUT.indexOf(String(grup || '')) >= 0 || cipTerlarang(nama);
export const ATUR_PELANGGAN_BAWAAN = {
  kosongKali: 20, notaBesar: 500000, tagihHari: 14, macetHari: 180, anggaranThr: 500000,
  // owner 26 Nov 2026 (A105): hari tagih tetap per minggu — Senin = 0 … Minggu = 6, -1 = mati; bawaan Sabtu
  hariTagih: 5,
  // paket brief 9 Okt (butir 1): batas kelompok umur bon (hari; bawaan = garis umur yang dikunci owner 18 Sep: ≤ 7 hari · 8–30 hari · 1–3 bulan · > 3 bulan)
  // dan periode "rata-rata hari bon tertagih" (bon yang lunas dalam N hari terakhir) — keduanya bisa diubah owner di Atur
  umurBatas: [7, 30, 90], tertagihHari: 90,
  // owner 16 Des 2026 (bayar bon yang rapi — "sediakan aja tempatnya biar gua yang atur tanpa ngoding"): karyawan boleh mencatat uang bon yang diterima
  // paling lama N hari ke belakang (0 = hari ini saja; pilihan 0 · 1 · 3 · 7) · kurang bayar sekecil ini ke bawah langsung masuk "bon lama, bayar sekalian"
  // di nota berikutnya orang itu (Rp; 0 = mati). Bawaan = usul yang disetujui owner 16 Des: kemarin & Rp20.000.
  bonMundurStaf: 1, bonRecehBatas: 20000,
  ciriDaftar: [['ibu-ibu', 'siapa'], ['bapak-bapak', 'siapa'], ['anak muda', 'siapa'], ['nenek / kakek', 'siapa'], ['anak-anak', 'siapa'],
    ['20-an', 'umur'], ['30-an', 'umur'], ['40-an', 'umur'], ['50-an', 'umur'], ['60 ke atas', 'umur'],
    ['tinggi', 'badan'], ['pendek', 'badan'], ['kurus', 'badan'], ['gemuk', 'badan'], ['tegap / kekar', 'badan'], ['bungkuk', 'badan'],
    ['kumis', 'wajah'], ['janggut', 'wajah'], ['brewok', 'wajah'], ['botak', 'wajah'], ['uban', 'wajah'], ['rambut panjang', 'wajah'], ['rambut keriting', 'wajah'], ['tahi lalat', 'wajah'], ['bekas luka', 'wajah'], ['gigi ompong / emas', 'wajah'],
    ['kerudung', 'tampak'], ['cadar', 'tampak'], ['peci', 'tampak'], ['topi', 'tampak'], ['kacamata', 'tampak'], ['sarung', 'tampak'], ['seragam kerja', 'tampak'], ['tato', 'tampak'],
    ['naik motor', 'naik'], ['jalan kaki', 'naik'], ['mobil bak', 'naik'], ['becak', 'naik'], ['bawa gerobak', 'naik'], ['ojek / kurir', 'naik'], ['sepeda', 'naik'], ['karung', 'beli'], ['kemasan', 'beli'], ['literan', 'beli'], ['warung / usaha', 'beli']].map((x) => ({ nama: x[0], grup: x[1] })),
  arahDaftar: [], titipDaftar: ['membayarkan bon', 'mengambilkan belanjaan', 'disuruh belanja', 'ojek / kurir langganan'],
  alasanHapus: ['pindah, tidak bisa dihubungi', 'sudah meninggal', 'disepakati tidak ditagih', 'nominal kecil, tidak sepadan ditagih'],
  salamTagih: 'Mohon dicek. Pembayaran bisa tunai di toko atau QRIS. Terima kasih 🙏',
  bentukThr: [{ nama: 'Sarung', n: 75000 }, { nama: 'Mukena', n: 90000 }, { nama: 'Sirup + biskuit', n: 60000 }, { nama: 'Beras 5 kg', n: 80000 }],
};
const plAngka = (v) => { const t = String(v === undefined || v === null ? '' : v).trim(); if (!t) return 0;
  const n = Number(t.indexOf(',') >= 0 ? t.replace(/\./g, '').replace(',', '.') : /^-?\d{1,3}(\.\d{3})+$/.test(t) ? t.replace(/\./g, '') : t); return isFinite(n) ? n : 0; };
const plKosong = (v) => v === undefined || v === null || String(v).trim() === '';
/** PBP-8 (sisa bug 4 Des): batas bon yang DIKETIK di kartu (draf layar) dibaca dengan pengurai yang SAMA dengan simpan kartu — "2.000.000" = 2 jt; null = kosong / tidak sah. */
export const plBatasDraf = (teks) => fkRupiahSah(plAngka(teks));
/** PBP-8: kalimat gerbang bon di kartu — sama dengan gerbang kasir (fkTerdaftar): dikenali = kartu berisi ciri / catatan / arah; terdaftar = dikenali ATAU batas bon
 *  diisi owner (kasir tetap boleh mencatat bon). Pratinjau kartu (pelanggan.js) & kartuOrang memakai kalimat yang sama. */
export const plBonTeks = (dikenali, terdaftar) => (dikenali ? 'Dikenali → kasir BOLEH mencatat bon baru atas namanya.'
  : terdaftar ? 'Batas bon diisi owner → kasir BOLEH mencatat bon (isi ciri supaya dikenali di tebakan).' : fkBatasBaru() > 0 ? 'Orang baru → kasir boleh mencatat bon sampai ' + RP(fkBatasBaru()) + '; lewat itu minta izin owner.' : 'Belum dikenali → kasir MENOLAK bon baru (aturan KR1). Isi salah satu: ciri, catatan, atau arah datangnya.');
/** Tanda di lembar bon & halaman pelanggan untuk yang belum terdaftar: batas orang baru menyala → angkanya, mati → kalimat lama. */
export const plTandaBonBaru = () => (fkBatasBaru() > 0 ? ' · orang baru (bon sampai ' + RP(fkBatasBaru()) + ')' : ' · belum dikenali (kasir menolak bon baru)');
/** Rupiah bulat yang diketik: "100000" · "100.000" · "Rp 100.000". Lainnya = NaN (plAngka membacanya 0, dan 0 di sini berarti MATI — jangan sampai salah ketik mematikan batas). */
const plRupiahBulat = (v) => { const t = String(v).replace(/rp\.?/i, '').replace(/\s/g, ''); return /^\d+$/.test(t) || /^\d{1,3}(\.\d{3})+$/.test(t) ? Number(t.replace(/\./g, '')) : NaN; };
/** Owner 23 Des 2026: arti angka "batas bon orang baru" yang sedang diketik di Atur — pengurai sama dengan simpan (plRupiahBulat). Kosong = angka yang tersimpan. */
export function plArtiBatasBaru(teks) {
  const n = plKosong(teks) ? fkBatasBaru() : plRupiahBulat(teks);
  if (!(n >= 0 && n <= FK_BARU_MAKS)) return 'Isi rupiah tanpa pecahan, paling besar ' + RP(FK_BARU_MAKS) + '.';
  return n === 0 ? '0 = tidak dipakai: orang baru tidak bisa bon sebelum lu izinkan.'
    : 'Orang baru boleh bon sampai ' + RP(n) + ' (bon lama + nota baru), namanya wajib diisi. Lewat dari itu kasir minta izin, kabarnya masuk ke HP lu. Orang yang batasnya lu isi di kartu ikut angka di kartunya.';
}
/** Batas kelompok umur bon yang sah: tiga bilangan bulat 1–3650 hari yang NAIK (batas 1 < batas 2 < batas 3). */
export const umurBatasSah = (x) => Array.isArray(x) && x.length === 3 && x.every((n) => Number.isInteger(n) && n >= 1 && n <= 3650) && x[0] < x[1] && x[1] < x[2];
/** Tinjauan no. 12 (9 Okt): baca tiga batas umur dari ketikan — SATU pengurai untuk pratinjau Atur (pelanggan.js) dan SIMPAN (susunAturPelanggan): titik ribuan,
 *  koma desimal ("1.095" = 1095, "30,0" = 30). Dulu pratinjau memakai Number() dan menolak isian yang justru diterima saat simpan. */
export const bacaUmurBatas = (isi) => isi.map(plAngka);
export const plPolos = (t) => String(t || '').toLowerCase().replace(/\b(bu|ibu|pak|bapak|mas|mbak|bang|uda|koh|teh|nek|haji|h)\b/g, ' ').replace(/[^a-z0-9]+/g, ' ').trim();
export const hariKe = (iso) => Math.round(Date.UTC(+String(iso).slice(0, 4), +String(iso).slice(5, 7) - 1, +String(iso).slice(8, 10)) / 86400000);
export const hariMingguKe = (iso) => (new Date(String(iso) + 'T00:00:00Z').getUTCDay() + 6) % 7;   // Senin = 0
export const NAMA_HARI = ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min'];
export const HARI_PANJANG = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu'];
export const waktuKata = (j) => (j < 11 ? 'pagi' : j < 15 ? 'siang' : 'sore');
const plJam = (t) => { const m = /^(\d{1,2})[:.]/.exec(String(t || '')); return m ? Math.min(23, Number(m[1])) : null; };
const plMedian = (a) => { if (!a.length) return null; const b = a.slice().sort((x, y) => x - y); const t = Math.floor(b.length / 2); return b.length % 2 ? b[t] : (b[t - 1] + b[t]) / 2; };
export const inisial = (n) => { const k = String(n || '').trim().split(/\s+/).filter((x) => !/^(bu|ibu|pak|bapak|mas|mbak|bang|uda|koh|teh|nek|h)$/i.test(x)); const p = (k.length ? k : [String(n || '')]).slice(0, 2).map((x) => x[0] || '').join('').toUpperCase(); return p || '?'; };
export const acak = (t) => { let h = 7; for (let i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) % 9973; return h; };   // urutan "acak" yang sama tiap kali — pembeda ditaruh DI DEPAN (memori PL1 V4)

// owner 16 Des 2026: pilihan batas mundur karyawan (hari) & batas atas kurang bayar receh (Rp, penjaga salah ketik)
export const PL_MUNDUR_SAH = [0, 1, 3, 7];
export const PL_RECEH_MAKS = 1000000;
/** Angka & daftar kebijakan owner (aturanToko/pelanggan); belum diatur → bawaan. Cip yang dicabut (23b) tidak pernah keluar dari sini walau masih tersimpan. */
export function aturPelanggan() {
  const a = plAturMentah(); const B = ATUR_PELANGGAN_BAWAAN;
  const angka = (k, syarat) => (a && isFinite(Number(a[k])) && syarat(Number(a[k])) ? Number(a[k]) : B[k]);
  const daftar = (k, bersih) => (a && Array.isArray(a[k]) ? a[k].map(bersih).filter(Boolean) : B[k].slice());
  const AJ = ajAtur(); const SY = fkSyaratAtur();
  return { hariIngatRutin: poHariIngat(), berlakuPenawaranHari: poBerlakuPenawaran(), tarifOngkir: AJ.tarif, pengantarAntar: AJ.pengantar, kendaraanAntar: AJ.kendaraan, tempoBawaan: fkTempoBawaan(), stopBonHari: fkStopBonHari(), hariTagih: angka('hariTagih', (n) => Number.isInteger(n) && n >= -1 && n <= 6), syaratBulan: SY.syaratBulan, syaratNota: SY.syaratNota, syaratHari: SY.syaratHari, batasOrangBaru: fkBatasBaru(), kosongKali: angka('kosongKali', (n) => n >= 10 && n <= 100), notaBesar: angka('notaBesar', (n) => n >= 0), tagihHari: angka('tagihHari', (n) => n >= 0 && n <= 365), macetHari: angka('macetHari', (n) => n >= 0 && n <= 3650), anggaranThr: angka('anggaranThr', (n) => n >= 0),
    umurBatas: a && umurBatasSah(Array.isArray(a.umurBatas) ? a.umurBatas.map(Number) : null) ? a.umurBatas.map(Number) : B.umurBatas.slice(), tertagihHari: angka('tertagihHari', (n) => Number.isInteger(n) && n >= 1 && n <= 3650), bonMundurStaf: angka('bonMundurStaf', (n) => PL_MUNDUR_SAH.indexOf(n) >= 0), bonRecehBatas: angka('bonRecehBatas', (n) => Number.isInteger(n) && n >= 0 && n <= PL_RECEH_MAKS),
    ciriDaftar: daftar('ciriDaftar', (x) => (x && x.nama && !ciriDicabut(x.nama, x.grup) ? { nama: String(x.nama).trim(), grup: String(x.grup || 'lain') } : null)), arahDaftar: daftar('arahDaftar', (x) => (plKosong(x) ? null : String(x).trim())), titipDaftar: daftar('titipDaftar', (x) => (plKosong(x) ? null : String(x).trim())),
    alasanHapus: daftar('alasanHapus', (x) => (plKosong(x) ? null : String(x).trim())), salamTagih: a && !plKosong(a.salamTagih) ? String(a.salamTagih) : B.salamTagih, bentukThr: daftar('bentukThr', (x) => (x && x.nama ? { nama: String(x.nama).trim(), n: Math.max(0, Number(x.n) || 0) } : null)), dariOwner: !!a };
}
/** Simpan aturan: isi = {kosongKali, notaBesar, tagihHari, macetHari, anggaranThr, tertagihHari (teks), umurBatas [3 teks], ciriDaftar[{nama,grup}], arahDaftar[], titipDaftar[], alasanHapus[], salamTagih, bentukThr[{nama,n}]}. Baris yang masih dipakai tidak boleh hilang. */
export function susunAturPelanggan(isi, w) {
  const kini = aturPelanggan(); const baca = (k, syarat, teks) => { if (plKosong(isi[k])) return { nilai: kini[k] }; const n = plAngka(isi[k]); return syarat(n) ? { nilai: n } : { tolak: teks }; };
  const kk = baca('kosongKali', (n) => n >= 10 && n <= 100, 'Bangku kosong minimal 10 (= 1,0× selangnya), maksimal 100'); if (kk.tolak) return { tolak: kk.tolak };
  const nb = baca('notaBesar', (n) => n >= 0, 'Batas nota yang perlu nama tidak boleh minus'); if (nb.tolak) return { tolak: nb.tolak };
  const th = baca('tagihHari', (n) => n >= 0 && n <= 365, 'Waktunya ditagih: 0–365 hari'); if (th.tolak) return { tolak: th.tolak };
  const mh = baca('macetHari', (n) => n >= 0 && n <= 3650, 'Disebut macet: 0–3650 hari'); if (mh.tolak) return { tolak: mh.tolak };
  const ag = baca('anggaranThr', (n) => n >= 0, 'Anggaran THR tidak boleh minus'); if (ag.tolak) return { tolak: ag.tolak };
  // paket brief 9 Okt (butir 1): kelompok umur bon & periode tertagih
  const tg = baca('tertagihHari', (n) => Number.isInteger(n) && n >= 1 && n <= 3650, 'Rata-rata hari bon tertagih: periode 1–3650 hari (bilangan bulat)'); if (tg.tolak) return { tolak: tg.tolak };
  // owner 16 Des 2026 (bayar bon yang rapi): batas mundur karyawan & batas kurang bayar receh
  const bm = baca('bonMundurStaf', (n) => PL_MUNDUR_SAH.indexOf(n) >= 0, 'Karyawan mencatat mundur: pilih hari ini saja, kemarin, 3 hari, atau 7 hari'); if (bm.tolak) return { tolak: bm.tolak };
  const br = baca('bonRecehBatas', (n) => Number.isInteger(n) && n >= 0 && n <= PL_RECEH_MAKS, 'Batas kurang bayar receh: Rp0 (mati) sampai ' + RP(PL_RECEH_MAKS) + ', tanpa pecahan'); if (br.tolak) return { tolak: br.tolak };
  // B2 (owner 17 Nov 2026): tempo faktur bawaan — diatur owner sendiri; tempo di kartu pelanggan menang atas angka ini
  const tb = !plKosong(isi.tempoBawaan) && fkHariSah(isi.tempoBawaan) === null ? { tolak: 'Tempo faktur bawaan: 0–365 hari (bilangan bulat)' } : baca('tempoBawaan', (n) => fkHariSah(n) !== null, 'Tempo faktur bawaan: 0–365 hari (bilangan bulat)'); if (tb.tolak) return { tolak: tb.tolak };
  // stop bon (owner 24 Nov 2026): bon tertua lewat N hari → bon baru ditahan; 0 = mati
  const sb = !plKosong(isi.stopBonHari) && fkHariSah(isi.stopBonHari) === null ? { tolak: 'Stop bon: 0–365 hari (bilangan bulat; 0 = tidak dipakai)' } : baca('stopBonHari', (n) => fkHariSah(n) !== null, 'Stop bon: 0–365 hari (bilangan bulat; 0 = tidak dipakai)'); if (sb.tolak) return { tolak: sb.tolak };
  // owner 26 Nov 2026 (A101 · A105): hari tagih tetap (-1 = mati, Senin = 0 … Minggu = 6) & syarat bon baru (0 = syarat itu mati)
  const ht = baca('hariTagih', (n) => Number.isInteger(n) && n >= -1 && n <= 6, 'Hari tagih: pilih satu hari, atau matikan'); if (ht.tolak) return { tolak: ht.tolak };
  const sy = {}; for (const [k, nama, satuan] of [['syaratBulan', 'Syarat langganan', 'bulan'], ['syaratNota', 'Syarat jumlah nota', 'nota'], ['syaratHari', 'Jendela hitung nota', 'hari']]) {
    const [lo, hi] = FK_SYARAT_BATAS[k]; const r = baca(k, (n) => Number.isInteger(n) && n >= lo && n <= hi, nama + ': ' + lo + '–' + hi + ' ' + satuan + ' (bilangan bulat' + (lo === 0 ? '; 0 = tidak dipakai' : '') + ')'); if (r.tolak) return { tolak: r.tolak }; sy[k] = r.nilai; }
  // owner 23 Des 2026: batas bon orang baru — 0 = mati (orang baru ditolak sampai ada izin owner)
  const bo = { nilai: plKosong(isi.batasOrangBaru) ? kini.batasOrangBaru : plRupiahBulat(isi.batasOrangBaru) };
  if (!(bo.nilai >= 0 && bo.nilai <= FK_BARU_MAKS)) return { tolak: 'Batas bon orang baru: Rp0 (tidak dipakai) sampai ' + RP(FK_BARU_MAKS) + ', tanpa pecahan' };
  // B3: antar — tarif ongkir bawaan, yang bisa mengantar (minimal satu), kendaraan
  const ab = ajBacaAtur({ tarifOngkir: isi.tarifOngkir, pengantarAntar: isi.pengantarAntar, kendaraanAntar: isi.kendaraanAntar }); if (ab.tolak) return { tolak: ab.tolak };
  // B4: pengingat order rutin (hari sebelum tanggal kirim) · B16 (owner 4 Des 2026): masa berlaku penawaran harga (hari)
  const pi = poBacaAtur(isi.hariIngatRutin, isi.berlakuPenawaranHari); if (pi.tolak) return { tolak: pi.tolak };
  let umur = kini.umurBatas;
  if (Array.isArray(isi.umurBatas)) { if (isi.umurBatas.length !== 3 || isi.umurBatas.some(plKosong)) return { tolak: 'Kelompok umur bon butuh tiga batas hari, mis. 7 · 30 · 90' };
    umur = bacaUmurBatas(isi.umurBatas); if (!umurBatasSah(umur)) return { tolak: 'Batas kelompok umur bon harus bilangan bulat 1–3650 hari yang naik (batas 1 < batas 2 < batas 3), mis. 7 · 30 · 90' }; }
  const rapi = (d, ambil) => (Array.isArray(d) ? d.map(ambil).filter(Boolean) : null);
  // putaran 23b: pintu Atur tertutup untuk kelompok & cip yang dicabut
  if (Array.isArray(isi.ciriDaftar) && isi.ciriDaftar.some((x) => x && !plKosong(x.nama) && ciriDicabut(x.nama, x.grup))) return { tolak: TOLAK_CIRI_DICABUT };
  const ciri = rapi(isi.ciriDaftar, (x) => (x && !plKosong(x.nama) ? { nama: String(x.nama).trim(), grup: String(x.grup || 'lain') } : null)) || kini.ciriDaftar;
  // cip owner yang dulu ditaruh di kelompok lama & masih menempel di kartu DIBAWA apa adanya (tidak tampil di mana pun) sampai lembar Bersihkan —
  // tanpa ini simpan Atur biasa menghapus satu-satunya bukti bahwa cip itu terlarang, dan cipnya kembali tampil di kartu
  const am = plAturMentah(); const bawa = (am && Array.isArray(am.ciriDaftar) ? am.ciriDaftar : []).filter((c) => c && !plKosong(c.nama) && GRUP_DICABUT.indexOf(String(c.grup)) >= 0 && ambilPelangganCatatan().some((k) => plCipMentah(k).some((x) => x.toLowerCase() === String(c.nama).trim().toLowerCase())));
  const arah = rapi(isi.arahDaftar, (x) => (plKosong(x) ? null : String(x).trim())) || kini.arahDaftar; const titip = rapi(isi.titipDaftar, (x) => (plKosong(x) ? null : String(x).trim())) || kini.titipDaftar;
  const alasan = rapi(isi.alasanHapus, (x) => (plKosong(x) ? null : String(x).trim())) || kini.alasanHapus; const bentuk = rapi(isi.bentukThr, (x) => (x && !plKosong(x.nama) ? { nama: String(x.nama).trim(), n: Math.max(0, plAngka(x.n)) } : null)) || kini.bentukThr;
  // baris yang masih dipakai kartu orang tidak boleh hilang / berganti nama — cirinya jadi yatim
  const orang = semuaOrang(new Date()); const hilangCiri = kini.ciriDaftar.filter((c) => !ciri.some((x) => x.nama === c.nama)).filter((c) => orang.some((o) => o.cip.indexOf(c.nama) >= 0));
  if (hilangCiri.length) return { tolak: 'Ciri "' + hilangCiri[0].nama + '" masih dipakai ' + orang.filter((o) => o.cip.indexOf(hilangCiri[0].nama) >= 0).length + ' orang — lepas dulu dari kartu mereka' };
  const hilangArah = kini.arahDaftar.filter((a) => arah.indexOf(a) < 0).filter((a) => orang.some((o) => o.arah === a)); if (hilangArah.length) return { tolak: 'Arah "' + hilangArah[0] + '" masih dipakai kartu orang — lepas dulu' };
  const hilangTitip = kini.titipDaftar.filter((a) => titip.indexOf(a) < 0).filter((a) => cacheMentah('titip').some((t) => t.apa === a)); if (hilangTitip.length) return { tolak: 'Urusan "' + hilangTitip[0] + '" masih dipakai benang — buang dulu benangnya' };
  const salam = plKosong(isi.salamTagih) ? kini.salamTagih : String(isi.salamTagih).trim().slice(0, 200);
  return { dokumen: [{ koleksi: 'aturanToko', data: Object.assign({ id: 'pelanggan', tanggal: w.tanggal, jam: w.jam, tempoBawaan: tb.nilai, stopBonHari: sb.nilai, hariTagih: ht.nilai, syaratBulan: sy.syaratBulan, syaratNota: sy.syaratNota, syaratHari: sy.syaratHari, batasOrangBaru: bo.nilai, kosongKali: kk.nilai, notaBesar: nb.nilai, tagihHari: th.nilai, macetHari: mh.nilai, anggaranThr: ag.nilai, umurBatas: umur, tertagihHari: tg.nilai, bonMundurStaf: bm.nilai, bonRecehBatas: br.nilai, ciriDaftar: ciri.concat(bawa), arahDaftar: arah, titipDaftar: titip, alasanHapus: alasan, salamTagih: salam, bentukThr: bentuk,
      tarifOngkir: ab.tarifOngkir, pengantarAntar: ab.pengantarAntar, kendaraanAntar: ab.kendaraanAntar, berlakuPenawaranHari: pi.berlakuPenawaranHari, hariIngatRutin: pi.hariIngatRutin },
      // owner 26 Nov 2026 (cap langganan): setelan cap ditulis lewat susunAturCap — simpan Atur yang lain tidak boleh menghapusnya
      am && am.cap && typeof am.cap === 'object' ? { cap: am.cap } : {},
      // owner 16 Des 2026 (PBP-10): alias nama lintas tutup buku (ditulis SATUKAN) — simpan Atur tidak boleh menghapusnya
      am && am.aliasArsip && typeof am.aliasArsip === 'object' ? { aliasArsip: am.aliasArsip } : {}) }],
    patch: { kabar: 'Aturan pelanggan disimpan — tempo faktur ' + tb.nilai + ' hari · stop bon ' + (sb.nilai > 0 ? sb.nilai + ' hari' : 'mati') + ' · hari tagih ' + (ht.nilai >= 0 ? HARI_PANJANG[ht.nilai] : 'mati') + ' · syarat bon ' + (sy.syaratBulan || sy.syaratNota ? (sy.syaratBulan ? '≥ ' + sy.syaratBulan + ' bulan langganan' : '') + (sy.syaratBulan && sy.syaratNota ? ' & ' : '') + (sy.syaratNota ? '≥ ' + sy.syaratNota + ' nota/' + sy.syaratHari + ' hari' : '') : 'mati') + ' · bon orang baru ' + (bo.nilai > 0 ? 'boleh s.d. ' + RP(bo.nilai) : 'selalu minta izin owner') + ' · ongkir bawaan ' + RP(ab.tarifOngkir) + ' · pengantar ' + ab.pengantarAntar.join(', ') + ' · pengingat order rutin ' + pi.hariIngatRutin + ' hari' + ' · penawaran berlaku ' + pi.berlakuPenawaranHari + ' hari' + ' · ' + ciri.length + ' cip ciri · bangku kosong ' + (kk.nilai / 10).toFixed(1).replace('.', ',') + '× selang · nota ≥ ' + RP(nb.nilai) + ' perlu nama · tagih sesudah ' + th.nilai + ' hari · macet sesudah ' + mh.nilai + ' hari · anggaran THR ' + RP(ag.nilai) + ' · umur bon dibagi di ' + umur.join(' / ') + ' hari · tertagih dihitung dari ' + tg.nilai + ' hari terakhir' + ' · karyawan mencatat uang bon mundur ' + (bm.nilai > 0 ? 'paling lama ' + bm.nilai + ' hari' : 'tidak boleh (hari ini saja)') + ' · kurang bayar receh ' + (br.nilai > 0 ? 's.d. ' + RP(br.nilai) + ' ditagih di nota berikutnya' : 'mati'), kabarAwas: false } };
}
const plBukanKembar = () => { const d = cacheMentah('aturan').find((x) => String(x.id) === 'pelangganKembar'); return d && Array.isArray(d.bukan) ? d.bukan.map(String) : []; };

// ====================== SATU TEMPAT MEMBACA TIAP ORANG ======================
const plBarangKunci = (p) => (p.jenis === 'kemasan' ? 'kemasan|' + (p.namaProduk || '') + '|' + (p.ukuranKemasan || '') : p.jenis === 'karung' ? 'karung|' + (p.merkSumber || '') : p.jenis === 'literan' ? 'literan|' + (p.merkSumber || '') : p.jenis === 'repacking' ? 'repack|' + (p.namaProduk || p.merkSumber || '') : '');
// Kunci SATU nota: grupNota (kasir tablet, kasir darurat, rincian karcis) → trxId (keranjang index.html & sistem baru menulis trxId di tiap baris, TANPA grupNota) → baris tunggal.
const plKunciNota = (p) => String(p.grupNota || p.trxId || p.id);
export const plBarangNama = (k) => { const b = String(k).split('|'); return b[0] === 'kemasan' ? b[1] + ' ' + String(b[2]).replace('.', ',') + ' kg' : b[0] === 'karung' ? b[1] + ' karung' : b[0] === 'literan' ? b[1] + ' literan' : b[0] === 'repack' ? 'repack ' + b[1] : k; };
/** Kartu tersimpan (pelangganCatatan) dibaca ke bentuk baru: cip[] (atau pecahan `ciri` lama), arah (= rute), asli, kontak, biasa. */
export function kartuTersimpan(kunci) {
  const c = ambilPelangganCatatan().find((x) => kunciPelanggan(x.nama || x.id) === kunci) || null; if (!c) return null;
  const cip = Array.isArray(c.cip) ? c.cip.map(String) : String(c.ciri || '').split(/\s*[·,;]\s*/).map((x) => x.trim()).filter(Boolean);
  return { dok: c, nama: String(c.nama || c.id), cip: cip.filter((x) => !cipTerlarang(x)), catatan: String(c.catatan || ''), arah: String(c.arah || c.rute || ''), asli: String(c.asli || ''), kontak: String(c.kontak || ''), biasa: String(c.biasa || ''),
    alamat: String(c.alamat || ''), npwp: String(c.npwp || ''), dikenali: catatanPelangganBerisi(c), namaTampil: ntBersih(c.namaTampil),
    // B2 (owner 17 Nov 2026): tempo faktur & batas kredit orang ini — kosong = tempo bawaan toko / rumus 2× belanja bulanan
    tempoHari: c.tempoHari === undefined || c.tempoHari === null ? '' : String(c.tempoHari), batasKredit: c.batasKredit === undefined || c.batasKredit === null ? '' : String(c.batasKredit) };   // B1 (owner 16 Nov 2026): alamat antar & NPWP pelanggan usaha
}
/**
 * Semua orang yang pernah tercatat (nota bernama, buku bon, kartu): kunjungan (hari datang), jam biasa, selang, hari langganan, belanja per tahun,
 * barang yang biasa dibeli, bon, kartu. `kini` = Date "sekarang" (mode cadangan: saat unduh).
 */
export function semuaOrang(kini) {
  const iso = hariIniIso(kini); const jamKini = kini.getHours(); const atur = aturPelanggan(); const peta = {};
  const slot = (nama, urut) => { const k = kunciPelanggan(nama); if (!k) return null; if (!peta[k]) peta[k] = { kunci: k, nama: String(nama).trim(), urutNama: 0, hari: {}, jamList: [], total: 0, tahun: {}, barang: {}, nota: 0, notaAkhir: null };
    if ((urut || 0) >= peta[k].urutNama) { peta[k].nama = String(nama).trim(); peta[k].urutNama = urut || 0; } return peta[k]; };
  ambilPenjualan().forEach((p) => { if (!p.namaPelanggan) return; const o = slot(p.namaPelanggan, Number(p.id) || 0); if (!o) return; const t = p.tanggal || ''; if (t) o.hari[t] = (o.hari[t] || 0) + 1; const j = plJam(p.jam); if (j !== null) o.jamList.push(j);
    o.total += p.hargaTotal || 0; const th = t.slice(0, 4); if (th) o.tahun[th] = (o.tahun[th] || 0) + (p.hargaTotal || 0); const bk = plBarangKunci(p); if (bk) o.barang[bk] = (o.barang[bk] || 0) + 1; o.nota += 1; if (!o.notaAkhir || (t + (p.jam || '')) > (o.notaAkhir.tanggal + (o.notaAkhir.jam || ''))) o.notaAkhir = p; });
  ambilPiutangMutasi().forEach((m) => { if (!m.namaPelanggan) return; const o = slot(m.namaPelanggan, Number(m.id) || 0); if (o && m.tipe === 'bayar' && m.tanggal) o.hari[m.tanggal] = (o.hari[m.tanggal] || 0) + 1; });   // nama di buku bon ikut jadi orang; pembayar bon juga DATANG (hitungPelanggan index.html) — saldo awal & hapus buku bukan kunjungan
  // siap 2027 (owner 7 Okt, A7): orang yang catatan tahun lalunya sudah DIARSIP tutup buku dibaca dari ringkasan tahun itu (toko.js ringkasArsip) — dulu daftar
  // pelanggan menyusut di awal Januari. Hanya orang yang tidak punya catatan hidup ≤ 31 Des lagi (selama arsip berjalan, catatan hidup yang dipakai).
  const RA = ringkasArsip();
  if (RA && RA.pelanggan) {
    const hidupLama = {}; ambilPenjualan().forEach((p) => { if (p.namaPelanggan && (p.tanggal || '') <= RA.cutoff) hidupLama[kunciPelanggan(p.namaPelanggan)] = true; });
    ambilPiutangMutasi().forEach((m) => { if (m.namaPelanggan && m.tipe === 'bayar' && (m.tanggal || '') <= RA.cutoff) hidupLama[kunciPelanggan(m.namaPelanggan)] = true; });
    Object.keys(RA.pelanggan).forEach((k) => { if (hidupLama[k]) return; const r = RA.pelanggan[k] || {}; const o = slot(r.nama, Number(r.urut) || 0); if (!o) return;
      Object.keys(r.hari || {}).forEach((t) => { o.hari[t] = (o.hari[t] || 0) + (Number(r.hari[t]) || 0); }); Object.keys(r.jam || {}).forEach((j) => { for (let i = 0; i < (Number(r.jam[j]) || 0); i++) o.jamList.push(Number(j)); });
      o.total += Number(r.total) || 0; Object.keys(r.tahun || {}).forEach((th) => { o.tahun[th] = (o.tahun[th] || 0) + (Number(r.tahun[th]) || 0); });
      Object.keys(r.barang || {}).forEach((b) => { o.barang[b] = (o.barang[b] || 0) + (Number(r.barang[b]) || 0); }); o.nota += Number(r.nota) || 0; });
  }
  ambilPelangganCatatan().forEach((c) => slot(c.nama || c.id, 0));
  const piutang = {}; hitungPiutang().forEach((r) => { piutang[r.kunci] = r; });
  const bukan = plBukanKembar();
  const daftar = Object.keys(peta).map((k) => { const o = peta[k]; const tgl = Object.keys(o.hari).sort(); const kunjungan = tgl.length; const terakhir = tgl.length ? tgl[tgl.length - 1] : '';
    const selang = kunjungan >= 3 ? Math.round(plMedian(tgl.slice(1).map((t, i) => hariKe(t) - hariKe(tgl[i]))) * 10) / 10 : null; const jamMed = plMedian(o.jamList); const jam = jamMed === null ? null : Math.round(jamMed);
    const hari = [0, 0, 0, 0, 0, 0, 0]; tgl.forEach((t) => { hari[hariMingguKe(t)] += 1; }); const kartu = kartuTersimpan(k); const r = piutang[k] || null; const utang = r ? Math.max(0, r.sisa || 0) : 0; const PL = pecahLebih(r); const lebih = PL.lebih;
    const sejak = terakhir ? hariKe(iso) - hariKe(terakhir) : null; const adaSelang = selang !== null && selang > 0; const hariIni = sejak === 0; const jatuh = adaSelang ? Math.round((selang - sejak) * 10) / 10 : null;
    const kosong = adaSelang && sejak * 10 >= selang * atur.kosongKali; const belumJadi = plPolos(o.nama).length < 2 && o.nama.trim().length < 3;
    const pola = Object.keys(o.barang).sort((a, b) => o.barang[b] - o.barang[a]).slice(0, 4);
    return { kunci: k, nama: ntTampil(o.nama), namaSimpan: o.nama, kunjungan, pertama: tgl.length ? tgl[0] : '', terakhir, selang, jam, hari, total: o.total, tahun: o.tahun, nota: o.nota, pola, utang, lebih, lebihUang: PL.uang, lebihHapus: PL.hapus, umurBon: r ? r.umurHari : null, kartu, cip: kartu ? kartu.cip : [], catatan: kartu ? kartu.catatan : '', arah: kartu ? kartu.arah : '', asli: kartu ? kartu.asli : '', kontak: kartu ? kartu.kontak : '', biasa: kartu ? kartu.biasa : '', alamat: kartu ? kartu.alamat : '', npwp: kartu ? kartu.npwp : '', tempoHari: kartu ? kartu.tempoHari : '', batasKredit: kartu ? kartu.batasKredit : '',
      dikenali: !!(kartu && kartu.dikenali), sejak, adaSelang, hariIni, jatuh, kosong, belumJadi, waktu: jam === null ? '' : waktuKata(jam), diharap: adaSelang && !kosong && jatuh !== null && jatuh <= 0 && !hariIni, sekarang: jam !== null && waktuKata(jam) === waktuKata(jamKini) }; });
  daftar.sort((a, b) => b.kunjungan - a.kunjungan || a.nama.localeCompare(b.nama)); daftar.forEach((o, i) => { o.no = i; o.warna = i % 6; });
  daftar.__bukan = bukan; return daftar;
}
/**
 * Siap 2027 (A7): RINGKASAN per pelanggan dari catatan ≤ `cutoff` (31 Des tahun yang akan diarsip) — bahan semuaOrang yang sama persis (kunjungan per hari, jam
 * datang sebagai sebaran per jam, belanja total & per tahun, barang, jumlah baris nota, ejaan nama terbaru). Disimpan tutup buku di batch penanda.
 */
export function ringkasPelangganTahun(cutoff) {
  const peta = {}; const slot = (nama, urut) => { const k = kunciPelanggan(nama); if (!k) return null; if (!peta[k]) peta[k] = { nama: String(nama).trim(), urut: 0, hari: {}, jam: {}, total: 0, tahun: {}, barang: {}, nota: 0 };
    if ((urut || 0) >= peta[k].urut) { peta[k].nama = String(nama).trim(); peta[k].urut = urut || 0; } return peta[k]; };
  ambilPenjualan().forEach((p) => { const t = p.tanggal || ''; if (!p.namaPelanggan || t > cutoff) return; const o = slot(p.namaPelanggan, Number(p.id) || 0); if (!o) return; if (t) o.hari[t] = (o.hari[t] || 0) + 1;
    const j = plJam(p.jam); if (j !== null) o.jam[j] = (o.jam[j] || 0) + 1; o.total += p.hargaTotal || 0; const th = t.slice(0, 4); if (th) o.tahun[th] = (o.tahun[th] || 0) + (p.hargaTotal || 0);
    const bk = plBarangKunci(p); if (bk) o.barang[bk] = (o.barang[bk] || 0) + 1; o.nota += 1; });
  ambilPiutangMutasi().forEach((m) => { const t = m.tanggal || ''; if (!m.namaPelanggan || t > cutoff) return; const o = slot(m.namaPelanggan, Number(m.id) || 0); if (o && m.tipe === 'bayar' && t) o.hari[t] = (o.hari[t] || 0) + 1; });
  return peta;
}
const plTgl = (iso) => { const B = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']; return iso ? parseInt(iso.slice(8, 10), 10) + ' ' + B[parseInt(iso.slice(5, 7), 10) - 1] : ''; };
export function datangTeks(b) {
  return b.hariIni ? 'sudah datang hari ini' : b.sejak === null ? 'belum pernah tercatat datang' : b.kosong ? 'biasanya tiap ' + String(b.selang).replace('.', ',') + ' hari — sudah ' + b.sejak + ' hari tidak datang' : !b.adaSelang ? 'terakhir ' + plTgl(b.terakhir) + ' · baru ' + b.kunjungan + ' kali, belum terbaca polanya'
    : b.jatuh <= 0 ? 'biasanya tiap ' + String(b.selang).replace('.', ',') + ' hari — waktunya datang' + (b.jatuh < 0 ? ' (telat ' + String(-b.jatuh).replace('.', ',') + ' hari)' : ' hari ini') : 'biasanya tiap ' + String(b.selang).replace('.', ',') + ' hari · kira-kira ' + String(b.jatuh).replace('.', ',') + ' hari lagi';
}
export const julukan = (b) => b.cip.slice(0, 3).join(' · ') || (b.belumJadi ? 'namanya belum jadi' : 'belum ada cirinya');
export const jamTeks = (b) => (b.jam === null ? '' : 'biasanya ' + b.waktu + ' (±' + String(b.jam).padStart(2, '0') + '.00)');
const nilaiKini = (b) => (b.sekarang ? 4 : 0) + (b.diharap ? 3 : 0) + (b.jatuh !== null && b.jatuh > 0 && b.jatuh <= 1 ? 1 : 0) + (b.hariIni ? -5 : 0) + (b.kosong ? -1 : 0) + Math.min(2, b.kunjungan / 10);
const punya = (b, c) => b.cip.indexOf(c) >= 0;
const NAIK = [['naik motor', 'motor'], ['ojek / kurir', 'motor'], ['jalan kaki', 'kaki'], ['mobil bak', 'bak'], ['becak', 'becak'], ['bawa gerobak', 'gerobak'], ['sepeda', 'becak']]; const BELI = [['karung', 'karung'], ['kemasan', 'kemasan'], ['literan', 'liter']];
/** Bahan gambar sketsa dari cip (Sketsa dari Ciri): kerudung/peci/topi/kacamata/uban/botak/rambut panjang/keriting, kumis/janggut/brewok/tahi lalat,
 *  perawakan (gemuk/kurus/tinggi/pendek); lencana kiri = naik apa, kanan = beli apa. Wajah SATU nada netral untuk semua orang (putaran 23b: warna kulit dicabut). */
export function sketsa(b) {
  const naik = NAIK.find((x) => punya(b, x[0])); const beli = BELI.find((x) => punya(b, x[0]));
  const tutupKepala = punya(b, 'kerudung') || punya(b, 'peci') || punya(b, 'topi');
  return { kosong: !b.cip.length, kerudung: punya(b, 'kerudung'), cadar: punya(b, 'cadar'), peci: punya(b, 'peci'), topi: punya(b, 'topi'), kacamata: punya(b, 'kacamata'), uban: punya(b, 'uban') || punya(b, 'nenek / kakek'), muda: punya(b, 'anak muda') || punya(b, 'anak-anak'),
    botak: punya(b, 'botak'), panjang: punya(b, 'rambut panjang'), keriting: punya(b, 'rambut keriting'), rambut: !tutupKepala && !punya(b, 'botak'), kumis: punya(b, 'kumis') || punya(b, 'brewok'), janggut: punya(b, 'janggut') || punya(b, 'brewok'), tahiLalat: punya(b, 'tahi lalat'),
    gemuk: punya(b, 'gemuk'), kurus: punya(b, 'kurus'), tinggi: punya(b, 'tinggi'), pendek: punya(b, 'pendek'), naik: naik ? naik[1] : '', beli: beli ? beli[1] : '', warna: b.warna || 0 };
}
const cari = (semua, teks) => { const c = plPolos(teks) || String(teks || '').trim().toLowerCase(); return !c ? semua : semua.filter((b) => plPolos(b.nama).indexOf(c) >= 0 || b.nama.toLowerCase().indexOf(c) >= 0 || plPolos(b.namaSimpan).indexOf(c) >= 0 || plPolos(b.asli).indexOf(c) >= 0); };
/** Nama kembar (sesudah sapaan dibuang, satu memuat yang lain) yang belum dinyatakan "bukan" — ditawarkan, tidak digabung sendiri. */
export function pasanganKembar(semua) {
  const out = []; const bukan = semua.__bukan || plBukanKembar();
  semua.forEach((a, i) => semua.forEach((b, j) => { if (j <= i) return; const pa = plPolos(a.nama), pb = plPolos(b.nama); if (pa.length < 3 || pb.length < 3) return;
    if (pa === pb || (' ' + pa + ' ').indexOf(' ' + pb + ' ') >= 0 || (' ' + pb + ' ').indexOf(' ' + pa + ' ') >= 0) { const k = [a.kunci, b.kunci].sort().join('+'); if (bukan.indexOf(k) < 0) out.push({ k, a, b }); } }));
  return out;
}
/** PBP-8 (tinjauan 9 Des): kalimat kaki tab Kenali — "belum punya ciri" (tebakan) dipisah dari "kasir menolak bon baru" (gerbang kasir: ciri / catatan / arah ATAU
 *  batas bon owner, fkPetaTerdaftar). `ditolak` = yang tanpa ciri DAN tidak terdaftar; semua ditolak = kalimat lama apa adanya. */
const plKakiKenali = (tanpaCiri, semua, ditolak) => tanpaCiri + ' dari ' + semua + ' orang belum punya ciri — di tebakan mereka cuma bisa cocok lewat jam datangnya'
  + (ditolak > 0 && fkBatasBaru() > 0 ? '; bon mereka dibatasi ' + RP(fkBatasBaru()) + ' (batas orang baru).' : ditolak >= tanpaCiri ? ', dan kasir menolak bon barunya.' : ditolak === 0 ? '; batas bon mereka diisi owner, jadi kasir tetap boleh mencatat bon.'
    : '. Kasir menolak bon baru ' + ditolak + ' orang di antaranya; ' + (tanpaCiri - ditolak) + ' lainnya tetap boleh berbon karena batas bonnya diisi owner.');
/** Tab WAJAH (Sketsa dari Ciri): yang paling mungkin berdiri di depan meja sekarang di atas. */
export function susunWajah(kini, teksCari) {
  const semua = semuaOrang(kini); const jam = kini.getHours(); const tanpaCiri = semua.filter((b) => !b.dikenali); const terdaftar = fkPetaTerdaftar();
  const daftar = cari(semua, teksCari).slice().sort((a, b) => nilaiKini(b) - nilaiKini(a) || b.kunjungan - a.kunjungan).map((b) => Object.assign({}, b, { sk: sketsa(b), sub: julukan(b), datang: datangTeks(b), titik: b.utang > 0 ? 'bon' : b.kosong ? 'lama tak datang' : b.hariIni ? 'tadi' : '' }));
  return { daftar, kiniTeks: 'Jam ' + String(jam).padStart(2, '0') + '.' + String(kini.getMinutes()).padStart(2, '0') + ' — yang biasa datang ' + waktuKata(jam) + ' dan sudah waktunya ada di atas', tanpaCiri: tanpaCiri.length, semua: semua.length,
    kakiTeks: plKakiKenali(tanpaCiri.length, semua.length, tanpaCiri.filter((b) => !terdaftar[b.kunci]).length),
    kembar: pasanganKembar(semua).map((p) => ({ k: p.k, teks: p.a.nama + ' ↔ ' + p.b.nama, a: p.a.kunci, b: p.b.kunci })), belumJadi: semua.filter((b) => b.belumJadi).map((b) => ({ kunci: b.kunci, nama: b.nama })) };
}
/** Tab TAMPAH: layar bertanya satu per satu (ciri yang membelah sisa paling rata); jawaban = [{c, j: ya|bukan|entah}]. */
export function susunTampah(kini, jawaban) {
  const semua = semuaOrang(kini); const atur = aturPelanggan(); const bisa = semua.filter((b) => b.cip.length > 0); let sisa = bisa.slice(); const lempar = []; const sah = (jawaban || []).filter((q) => atur.ciriDaftar.some((c) => c.nama === q.c));
  sah.forEach((q) => { if (q.j === 'entah') return; const tetap = sisa.filter((b) => punya(b, q.c) === (q.j === 'ya')); sisa.forEach((b) => { if (tetap.indexOf(b) < 0) lempar.push({ kunci: b.kunci, nama: b.nama, sebab: (q.j === 'ya' ? 'bukan ' : '') + q.c }); }); sisa = tetap; });
  const sudah = sah.map((q) => q.c); let tanya = null;
  if (sisa.length > 1) atur.ciriDaftar.forEach((c) => { if (!c.nama || sudah.indexOf(c.nama) >= 0) return; const n = sisa.filter((b) => punya(b, c.nama)).length; if (n === 0 || n === sisa.length) return; const timpang = Math.abs(2 * n - sisa.length); if (!tanya || timpang < tanya.timpang) tanya = { c: c.nama, grup: c.grup, n, timpang }; });
  const urut = sisa.slice().sort((a, b) => (b.sekarang ? 1 : 0) - (a.sekarang ? 1 : 0) || b.kunjungan - a.kunjungan); const MAKS = 25; const nT = Math.min(MAKS, urut.length);
  const kutub = (sudut, r) => { const a = (sudut * Math.PI) / 180; return { kiri: Math.round((50 + r * Math.cos(a)) * 10) / 10, atas: Math.round((50 + r * Math.sin(a)) * 10) / 10 }; };
  const letak = (i) => (nT === 1 ? { kiri: 50, atas: 50 } : nT <= 9 ? kutub(-90 + (i * 360) / nT, 25) : i < 9 ? kutub(-90 + i * 40, 18) : kutub(-90 + ((i - 9) * 360) / (nT - 9), 37));
  return { tanya, label: tanya ? (TANYA_CIRI.find((t) => t[0] === tanya.grup) || [0, 'Ciri lain'])[1] : '', kalau: tanya ? 'kalau ya tersisa ' + tanya.n + ' · kalau bukan tersisa ' + (sisa.length - tanya.n) : '',
    orang: urut.slice(0, MAKS).map((b, i) => Object.assign({}, b, letak(i), { sk: sketsa(b) })), lebih: Math.max(0, urut.length - MAKS), ketemu: sisa.length === 1 ? Object.assign({}, sisa[0], { sk: sketsa(sisa[0]), datang: datangTeks(sisa[0]) }) : null, buntu: sisa.length === 0, sama: sisa.length > 1 && !tanya,
    sisa: urut.map((b) => ({ kunci: b.kunci, nama: b.nama, sub: julukan(b), jamTeks: jamTeks(b) })), info: (tanya ? 'Tanya ke-' + (sah.length + 1) + ' · ' : sah.length + ' tanya · ') + 'tersisa ' + sisa.length + ' dari ' + bisa.length, riwayat: sah.map((q) => q.c + ': ' + (q.j === 'ya' ? 'ya' : q.j === 'bukan' ? 'bukan' : 'tidak kelihatan')), lempar, tanpaCiri: semua.length - bisa.length };
}
/** Tab BELANJA: nota besar hari ini yang belum bernama (satu nota = satu plKunciNota: grupNota / trxId / baris tunggal) + tebakan dari barangnya & jamnya. */
export function susunBelanja(kini, notaKunci, keranjang) {
  const semua = semuaOrang(kini); const atur = aturPelanggan(); const iso = hariIniIso(kini);
  const grup = {}; ambilPenjualan().forEach((p) => { if (p.tanggal !== iso || String(p.namaPelanggan || '').trim()) return; const g = plKunciNota(p); if (!grup[g]) grup[g] = { kunci: g, jam: p.jam || '', barang: [], n: 0, baris: [] }; grup[g].n += p.hargaTotal || 0; grup[g].baris.push(p); const bk = plBarangKunci(p); if (bk && grup[g].barang.indexOf(bk) < 0) grup[g].barang.push(bk); });
  const semuaNota = Object.values(grup).sort((a, b) => a.jam.localeCompare(b.jam)); const besar = semuaNota.filter((g) => g.n >= atur.notaBesar); const kecil = semuaNota.length - besar.length;
  const N = besar.find((g) => g.kunci === notaKunci) || null; const isi = N ? N.barang : (keranjang || []); const waktuD = N ? waktuKata(plJam(N.jam) === null ? kini.getHours() : plJam(N.jam)) : waktuKata(kini.getHours());
  const semuaBarang = {}; semua.forEach((b) => b.pola.forEach((k) => { semuaBarang[k] = (semuaBarang[k] || 0) + 1; })); const barang = Object.keys(semuaBarang).sort((a, b) => semuaBarang[b] - semuaBarang[a]).slice(0, 10).map((k) => ({ kunci: k, nama: plBarangNama(k), aktif: isi.indexOf(k) >= 0 }));
  const tebak = semua.map((b) => { const kena = isi.filter((k) => b.pola.indexOf(k) >= 0); return { b, kena, nilai: kena.length * 2 + (kena.length && b.waktu === waktuD ? 1 : 0) }; }).filter((x) => x.kena.length > 0).sort((x, y) => y.nilai - x.nilai || y.b.kunjungan - x.b.kunjungan)
    .map((x) => Object.assign({}, x.b, { sk: sketsa(x.b), alasan: 'biasa beli ' + x.kena.map(plBarangNama).join(' + ') + (x.b.waktu === waktuD ? ' · jamnya cocok (' + waktuD + ')' : x.b.waktu ? ' · biasanya ' + x.b.waktu : ''), yakin: x.kena.length === isi.length && x.b.waktu === waktuD ? 'cocok semua' : x.kena.length + '/' + isi.length + ' barang' }));
  return { nota: besar.map((g) => ({ kunci: g.kunci, jam: g.jam, teks: g.barang.map(plBarangNama).join(' + ') || (g.baris[0] && g.baris[0].namaProduk) || 'nota', n: g.n, baris: g.baris.length })), kecil, notaBesar: atur.notaBesar, dipilih: N ? N.kunci : null, isi, barang, tebak, waktu: waktuD, adaIsi: isi.length > 0 };
}
/** "Ini dia": nota tanpa nama ditempelkan ke orangnya — semua baris nota itu ditulis ulang dengan namaPelanggan (rupiahnya tidak berubah). */
export function susunIniDia(kini, notaKunci, kunciOrang) {
  const iso = hariIniIso(kini); const baris = ambilPenjualan().filter((p) => p.tanggal === iso && plKunciNota(p) === String(notaKunci)); if (!baris.length) return { tolak: 'Nota itu sudah tidak ada' };
  if (baris.some((p) => String(p.namaPelanggan || '').trim())) return { tolak: 'Nota itu sudah bernama' };
  const o = semuaOrang(kini).find((b) => b.kunci === kunciOrang); if (!o) return { tolak: 'Orangnya tidak ditemukan' };
  return { dokumen: baris.map((p) => ({ koleksi: 'penjualan', data: Object.assign({}, p, { namaPelanggan: o.namaSimpan }) })), patch: { kabar: 'Nota ' + (baris[0].jam || '') + ' ' + RP(baris.reduce((a, p) => a + (p.hargaTotal || 0), 0)) + ' ditempelkan ke ' + o.nama + ' — kedatangannya ikut tercatat, uangnya tidak berubah.', kabarAwas: false } };
}
/** Tab JAM DINDING: tiap orang duduk di jam biasanya ia datang (06–17). */
export function susunJam(kini) {
  const semua = semuaOrang(kini); const J = kini.getHours(); const titik = (jam, r) => { const a = ((jam % 12) / 12) * 2 * Math.PI - Math.PI / 2; return { kiri: Math.round((50 + r * Math.cos(a)) * 10) / 10, atas: Math.round((50 + r * Math.sin(a)) * 10) / 10 }; };
  const perJam = {}; const orang = semua.filter((b) => b.jam !== null && b.dikenali).sort((a, b) => b.kunjungan - a.kunjungan).map((b) => { const ke = perJam[b.jam] = (perJam[b.jam] || 0) + 1; const t = titik(b.jam, 36.5 - (ke - 1) * 13); return Object.assign({}, b, t, { lapis: ke, dekat: Math.abs(b.jam - J) <= 1 && !b.hariIni }); });
  const angka = [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17].map((j) => Object.assign({ t: j, kini: j === J }, titik(j, 47.5)));
  const sekitar = semua.filter((b) => b.jam !== null && Math.abs(b.jam - J) <= 1).sort((a, b) => (b.diharap ? 1 : 0) - (a.diharap ? 1 : 0) || b.kunjungan - a.kunjungan).map((b) => Object.assign({}, b, { sub: julukan(b), datang: datangTeks(b), jamTeks: jamTeks(b) }));
  return { orang, angka, sudut: Math.round((((J % 12) + kini.getMinutes() / 60) / 12) * 3600) / 10, sekitar, sekitarTeks: 'Biasa datang sekitar jam ' + (J - 1) + '–' + (J + 1), tanpaJam: semua.filter((b) => b.jam === null || !b.dikenali).length };
}
/** Tab MINGGU: hari langganan (orang warung belanja di hari yang sama tiap minggu). */
export function susunMinggu(kini) {
  const semua = semuaOrang(kini); const H = hariMingguKe(hariIniIso(kini)); const bagian = (b, i) => (b.kunjungan > 0 ? b.hari[i] / b.kunjungan : 0);
  const daftar = semua.filter((b) => b.kunjungan >= 3).sort((a, b) => bagian(b, H) - bagian(a, H) || b.kunjungan - a.kunjungan).map((b) => Object.assign({}, b, { kali: b.hari[H] + ' dari ' + b.kunjungan + ' kali datangnya hari ' + HARI_PANJANG[H], kuat: bagian(b, H) >= 0.5, sel: b.hari.map((h, i) => ({ n: h, kelas: h === 0 ? 'nol' : bagian(b, i) >= 0.5 ? 'besar' : bagian(b, i) >= 0.25 ? 'sedang' : 'kecil', kini: i === H })) }));
  return { hariKe: H, hariNama: HARI_PANJANG[H], daftar, kuat: daftar.filter((d) => d.kuat).map((d) => d.nama), kurang: semua.filter((b) => b.kunjungan < 3).length };
}
// ====================== BENANG: yang datang bukan orangnya (pelangganTitip) ======================
/** Nama untuk paku benang: utuh bila pendek; kalau panjang, dua kata pertama yang BERHURUF ("Al - Yamin" → "Al-Yamin", bukan "Al -"; owner 23 Sep: "namanya gak lengkap"). */
export function plNamaPendek(nama) { const n = String(nama || '').replace(/\s*-\s*/g, '-').trim(); if (n.length <= 16) return n; const kata = n.split(/\s+/).filter((k) => /[a-z0-9]/i.test(k)); return kata.slice(0, 2).join(' '); }
/** Benang milik satu orang (untuk kartu): ia biasa datang untuk siapa, dan siapa yang biasa datang untuknya. */
export function benangOrang(kini, kunci) {
  const semua = semuaOrang(kini); const nm = (k) => { const o = semua.find((b) => b.kunci === k); return o ? o.nama : k; };
  const titip = cacheMentah('titip'); const untuk = titip.filter((t) => t.dari === kunci).map((t) => ({ id: t.id, kunci: t.untuk, nama: nm(t.untuk), apa: t.apa || '', kali: t.kali || 1, teks: 'datang untuk ' + nm(t.untuk) + (t.apa ? ' · ' + t.apa : '') + ' · ' + (t.kali || 1) + '×' }));
  const dari = titip.filter((t) => t.untuk === kunci).map((t) => ({ id: t.id, kunci: t.dari, nama: nm(t.dari), apa: t.apa || '', kali: t.kali || 1, teks: nm(t.dari) + ' yang datang' + (t.apa ? ' · ' + t.apa : '') + ' · ' + (t.kali || 1) + '×' }));
  return { untuk, dari, ada: untuk.length + dari.length > 0 };
}
export function susunBenang(kini, siapa) {
  const semua = semuaOrang(kini); const orang = (k) => semua.find((b) => b.kunci === k) || null; const titip = cacheMentah('titip').filter((t) => orang(t.dari) && orang(t.untuk));
  const SISI = 5; const jadiUntuk = {}; titip.forEach((t) => { jadiUntuk[t.untuk] = true; }); const kiri = [], kanan = [];
  titip.slice().sort((a, b) => (b.kali || 0) - (a.kali || 0)).forEach((t) => { const d = jadiUntuk[t.dari] ? kanan : kiri; if (d.indexOf(t.dari) < 0) d.push(t.dari); if (kanan.indexOf(t.untuk) < 0) kanan.push(t.untuk); });
  const kutub = (sudut, r) => { const a = (sudut * Math.PI) / 180; return { kiri: Math.round((50 + r * Math.cos(a)) * 10) / 10, atas: Math.round((50 + r * Math.sin(a)) * 10) / 10 }; }; const pos = {};
  const taruh = (d, kn) => d.forEach((id, i) => { const langkah = Math.min(40, 160 / d.length); const geser = (i - (d.length - 1) / 2) * langkah; pos[id] = kutub(kn ? geser : 180 - geser, 34); }); taruh(kiri.slice(0, SISI), false); taruh(kanan.slice(0, SISI), true);
  const tampil = titip.filter((t) => pos[t.dari] && pos[t.untuk]); const terlibat = kiri.slice(0, SISI).concat(kanan.slice(0, SISI)).filter((id) => tampil.some((t) => t.dari === id || t.untuk === id)); const S = terlibat.indexOf(siapa) >= 0 ? siapa : null;
  const nm = (k) => (orang(k) ? orang(k).nama : k);
  return { pin: terlibat.map((id) => Object.assign({}, orang(id), pos[id], { pendek: plNamaPendek(nm(id)), aktif: S === id })),
    tali: tampil.map((t) => { const a = pos[t.dari], b = pos[t.untuk]; const dx = b.kiri - a.kiri, dy = b.atas - a.atas; return { kiri: a.kiri, atas: a.atas, panjang: Math.round(Math.sqrt(dx * dx + dy * dy) * 10) / 10, sudut: Math.round((Math.atan2(dy, dx) * 180) / Math.PI * 10) / 10, tkiri: Math.round((a.kiri + dx * 0.4) * 10) / 10, tatas: Math.round((a.atas + dy * 0.4) * 10) / 10, kali: (t.kali || 1) + '×', redup: !!S && t.dari !== S && t.untuk !== S }; }),
    baris: titip.filter((t) => !S || t.dari === S || t.untuk === S).map((t) => ({ id: t.id, teks: nm(t.dari) + ' datang untuk ' + nm(t.untuk), ket: (t.apa || '') + ' · sudah ' + (t.kali || 1) + ' kali' + (orang(t.untuk).utang > 0 ? ' · bon ' + nm(t.untuk) + ' ' + RP(orang(t.untuk).utang) : ''), dari: t.dari, untuk: t.untuk })),
    sembunyi: titip.length - tampil.length, siapa: S, judul: S ? 'Benang milik ' + nm(S) : 'Semua benang · ' + titip.length, semua: semua.map((b) => ({ kunci: b.kunci, nama: b.nama })), jenis: aturPelanggan().titipDaftar };
}
export function susunTitip(dari, untuk, apa, w) {
  if (!dari) return { tolak: 'Pilih siapa yang datang' }; if (!untuk) return { tolak: 'Pilih ia datang untuk siapa' }; if (dari === untuk) return { tolak: 'Orang yang sama — itu bukan titipan' };
  if (!apa || aturPelanggan().titipDaftar.indexOf(apa) < 0) return { tolak: 'Pilih urusannya apa' };
  const ada = cacheMentah('titip').find((t) => t.dari === dari && t.untuk === untuk && t.apa === apa) || null; const semua = semuaOrang(new Date()); const nm = (k) => { const o = semua.find((b) => b.kunci === k); return o ? o.nama : k; };
  const data = ada ? Object.assign({}, ada, { kali: (ada.kali || 1) + 1, tanggal: w.tanggal, jam: w.jam }) : { id: w.idUnik(), dari, untuk, apa, kali: 1, tanggal: w.tanggal, jam: w.jam };
  return { dokumen: [{ koleksi: 'pelangganTitip', data }], patch: { kabar: (ada ? 'Dicatat lagi: ' : 'Benang baru: ') + nm(dari) + ' datang untuk ' + nm(untuk) + ' (' + apa + ', ' + data.kali + ' kali). Nota, bon, dan pembayarannya TETAP atas nama ' + nm(untuk) + '.', kabarAwas: false } };
}
export function susunTitipLagi(id, w) { const t = cacheMentah('titip').find((x) => String(x.id) === String(id)); if (!t) return { tolak: 'Benang itu sudah tidak ada' }; return susunTitip(t.dari, t.untuk, t.apa, w); }
export function susunBuangTitip(id) { const t = cacheMentah('titip').find((x) => String(x.id) === String(id)); if (!t) return { tolak: 'Benang itu sudah tidak ada' }; return { hapus: [{ koleksi: 'pelangganTitip', id: t.id }], patch: { kabar: 'Benang dibuang', kabarAwas: false } }; }
// ====================== HAFALAN: karyawan belajar mengenali ======================
/** kuis = {putaran, no, jawab, benar, salah[], hanya|null}; pengecoh = yang cirinya paling mirip. */
export function susunHafalan(kini, kuis) {
  const semua = semuaOrang(kini); const bisa = semua.filter((b) => b.cip.length > 0); const urutId = (a, b) => (a.kunci < b.kunci ? -1 : 1); const q = kuis || { putaran: 1, no: 0, jawab: null, benar: 0, salah: [], hanya: null };
  const dek = bisa.filter((b) => !q.hanya || q.hanya.indexOf(b.kunci) >= 0).sort((a, b) => acak(q.putaran + ':' + a.kunci) - acak(q.putaran + ':' + b.kunci) || urutId(a, b));
  const K = q.no < dek.length ? dek[q.no] : null; const sama = (a, b) => a.cip.filter((c) => b.cip.indexOf(c) >= 0).length;
  const pengecoh = K ? bisa.filter((b) => b.kunci !== K.kunci).sort((a, b) => sama(b, K) - sama(a, K) || acak(q.no + ':' + a.kunci) - acak(q.no + ':' + b.kunci) || urutId(a, b)).slice(0, 2) : [];
  const pilihan = K ? pengecoh.concat([K]).sort((a, b) => acak(q.putaran + 'p' + q.no + ':' + a.kunci) - acak(q.putaran + 'p' + q.no + ':' + b.kunci) || urutId(a, b)) : []; const sudah = q.jawab !== null && q.jawab !== undefined;
  return { kartu: K ? Object.assign({}, K, { sk: sketsa(K), tulisan: sudah ? K.nama : 'siapa ini?', ciriTeks: K.cip.join(' · '), jamBiasa: K.jam === null ? 'jam datangnya belum tercatat' : 'biasanya datang ' + K.waktu + ' (±' + String(K.jam).padStart(2, '0') + '.00)', beliBiasa: K.biasa ? 'biasa beli: ' + K.biasa : K.pola.length ? 'biasa beli: ' + K.pola.slice(0, 2).map(plBarangNama).join(', ') : 'belum terbaca apa yang biasa dibelinya' }) : null,
    pilihan: pilihan.map((b) => ({ kunci: b.kunci, nama: b.nama, benar: !!K && b.kunci === K.kunci, dipilih: q.jawab === b.kunci })), sudah, dek: dek.length, kosong: dek.length === 0, selesai: !K && dek.length > 0, no: q.no, benar: q.benar, salah: q.salah.filter((id, i, a) => a.indexOf(id) === i).map((id) => semua.find((b) => b.kunci === id)).filter(Boolean),
    hasil: !sudah || !K ? '' : q.jawab === K.kunci ? 'Betul — ' + K.nama + '.' : 'Bukan. Ini ' + K.nama + ' — ' + K.cip.slice(0, 3).join(', ') + '.', tanpaCiri: semua.length - bisa.length };
}
// ====================== KARTU, ORANG BARU, GABUNG ======================
export function kartuOrang(kini, kunci) {
  const semua = semuaOrang(kini); const b = semua.find((x) => x.kunci === kunci); if (!b) return null; const terdaftar = fkTerdaftar(b.namaSimpan);   // nama TERCATAT — b.nama = nama tampil (B2), kartunya tidak ketemu
  return Object.assign({}, b, { sk: sketsa(b), ringkas: b.kunjungan + ' kali datang · belanja ' + RP(b.total) + (b.utang > 0 ? ' · bon ' + RP(b.utang) : b.lebih > 0 ? ' · ' + ringkasLebih({ uang: b.lebihUang, hapus: b.lebihHapus }) : ''), datang: datangTeks(b) + (b.jam !== null ? ' · ' + b.waktu : ''), polaTeks: b.pola.slice(0, 3).map(plBarangNama).join(', '),
    terdaftar, bonTeks: plBonTeks(b.dikenali, terdaftar), ciriDaftar: aturPelanggan().ciriDaftar, arahDaftar: aturPelanggan().arahDaftar, benang: benangOrang(kini, kunci) });
}
/** Simpan kartu: isi = {nama, cip[], catatan, arah, asli, kontak, biasa, alamat, npwp}. Dokumen persis simpanCatatanPelanggan (+ kolom baru); ejaan nama boleh dirapikan selama kuncinya sama. */
export function susunSimpanKartu(kini, kunci, isi, w) {
  const nama = String(isi.nama || '').trim(); if (nama.length < 2) return { tolak: 'Namanya terlalu pendek — minimal dua huruf' };
  const lama = kartuTersimpan(kunci);
  // B2 (owner 8 Des 2026): nama yang sudah diganti → isian nama = nama TAMPIL (ejaannya boleh dirapikan); nama tercatat & kunci tetap
  const tampilLama = lama ? lama.namaTampil : ''; const ejaanTampil = !!tampilLama && kunciPelanggan(nama) === kunciPelanggan(tampilLama);
  if (kunciPelanggan(nama) !== kunci && !ejaanTampil) return { tolak: 'Nama di kartu tidak bisa diubah ke nama lain dari sini — pakai "Ganti nama" (nota & bon lama tetap, dibaca atas nama baru), atau SATUKAN kalau orangnya sama dengan nama lain' };
  const cip = (Array.isArray(isi.cip) ? isi.cip : []).map((x) => String(x).trim()).filter((x, i, a) => x && a.indexOf(x) === i).filter((x) => !cipTerlarang(x)); const kontak = String(isi.kontak || '').trim();
  if (kontak && kontak.replace(/\D/g, '').length < 9) return { tolak: 'Nomor WhatsApp-nya kurang panjang' };
  // B1 (owner 16 Nov 2026): alamat antar & NPWP (opsional) — NPWP 15 atau 16 angka (NIK berlaku sebagai NPWP); titik & strip boleh diketik
  const npwp = String(isi.npwp || '').trim(); const npwpAngka = npwp.replace(/\D/g, ''); if (npwp && [15, 16].indexOf(npwpAngka.length) < 0) return { tolak: 'NPWP harus 15 atau 16 angka' };
  // B2 (owner 17 Nov 2026): tempo faktur (hari) & batas kredit (Rp) — kosong = bawaan toko / rumus lama. Hanya disentuh kalau isian membawanya.
  const adaTempo = Object.prototype.hasOwnProperty.call(isi, 'tempoHari'); const adaBatas = Object.prototype.hasOwnProperty.call(isi, 'batasKredit');
  const tempoTeks = adaTempo ? String(isi.tempoHari === null || isi.tempoHari === undefined ? '' : isi.tempoHari).trim() : ''; const tempo = tempoTeks ? fkHariSah(tempoTeks) : null;   // teks apa adanya: "abc" bukan 0 hari
  if (tempoTeks && tempo === null) return { tolak: 'Tempo faktur harus 0–365 hari (kosongkan = tempo bawaan toko)' };
  const batasTeks = adaBatas ? String(isi.batasKredit === null || isi.batasKredit === undefined ? '' : isi.batasKredit).trim() : ''; const batas = batasTeks ? fkRupiahSah(plAngka(batasTeks)) : null;
  if (batasTeks && batas === null) return { tolak: 'Batas kredit harus rupiah lebih dari nol (kosongkan = 2× rata belanja bulanan)' };
  const data = Object.assign({}, lama ? lama.dok : {}, { id: kunci, nama: ejaanTampil ? lama.dok.nama || nama : nama, catatan: String(isi.catatan || '').trim(), ciri: cip.join(' · '), rute: String(isi.arah || '').trim(), cip, arah: String(isi.arah || '').trim(), asli: String(isi.asli || '').trim(), kontak, biasa: String(isi.biasa || '').trim(),
    alamat: String(isi.alamat || '').trim().slice(0, 160), npwp, diubahPada: w.kini });
  if (adaTempo) { if (tempo === null) delete data.tempoHari; else data.tempoHari = tempo; }
  if (adaBatas) { if (batas === null) delete data.batasKredit; else data.batasKredit = batas; }
  if (ejaanTampil && kunciPelanggan(nama) !== kunci) data.namaTampil = nama;
  // PBP-8 (sisa bug 4 Des): batas bon owner di kartu meloloskan gerbang kasir walau tanpa ciri (fkInfoKredit) — kabarnya tidak lagi bilang "kasir menolak"
  const dikenali = catatanPelangganBerisi(data); const terdaftar = dikenali || fkRupiahSah(data.batasKredit) !== null;
  return { dokumen: [{ koleksi: 'pelangganCatatan', data }], dikenali, terdaftar, patch: { kabar: 'Kartu ' + nama + ' tersimpan' + (dikenali ? ' — dikenali, kasir boleh mencatat bon atas namanya.'
    : terdaftar ? ' — belum ada ciri, catatan, maupun arah, tapi batas bon diisi owner: kasir BOLEH mencatat bon atas namanya (isi ciri supaya dikenali di tebakan).' : fkBatasBaru() > 0 ? ' TANPA ciri, catatan, maupun arah — selama kosong, bon ' + nama + ' dibatasi ' + RP(fkBatasBaru()) + ' (batas orang baru).' : ' TANPA ciri, catatan, maupun arah — selama kosong, kasir menolak bon baru untuk ' + nama + '.'), kabarAwas: !terdaftar } };
}
/**
 * B2 (owner 8 Des 2026): GANTI NAMA = nama TAMPIL saja. Kartu orang itu (id = kunci lama) menyimpan namaTampil; nota, bon, pesanan, dan catatan lama TIDAK
 * ditulis ulang — semua layar, struk baru, buku bon, halaman cek bon, dan laporan membacanya atas nama baru. Nama baru tidak boleh sama dengan pelanggan lain
 * (nama tercatat maupun nama tampilnya) — kalau orangnya memang sama, SATUKAN. Nama baru = nama tercatat lagi (ejaan boleh beda) → nama tampil dilepas.
 * Nama yang baru ada di PESANAN yang belum selesai / ORDER RUTIN (pemesan tanpa nota, jadi belum jadi orang di semuaOrang) juga dijaga: pesanan itu kelak
 * dicatat atas nama orang yang diganti namanya (ntSimpan) — owner wajib menyatakan orangnya SAMA (yakin = ketukan kedua), kalau beda orang pakai nama lain.
 */
export function susunGantiNama(kini, kunci, namaBaru, w, yakin) {
  const semua = semuaOrang(kini); const O = semua.find((b) => b.kunci === kunci); if (!O) return { tolak: 'Orangnya sudah tidak ada' };
  const nb = ntBersih(namaBaru); if (nb.length < 2) return { tolak: 'Ketik nama barunya (minimal dua huruf)' };
  if (nb.length > NT_BATAS) return { tolak: 'Nama barunya terlalu panjang — paling banyak ' + NT_BATAS + ' huruf' };
  const kb = kunciPelanggan(nb); const kembali = kb === kunci;
  const lain = semua.find((b) => b.kunci !== kunci && (b.kunci === kb || kunciPelanggan(b.nama) === kb));
  if (lain) return { tolak: '"' + nb + '" sudah dipakai pelanggan lain (' + lain.nama + ') — kalau orangnya sama, SATUKAN lewat daftar nama kembar; kalau beda orang, pakai nama lain', bentrok: lain.kunci };
  const pemesan = kembali ? null : plPemesanBernama(kb);
  if (pemesan && !yakin) return { tolak: '"' + nb + '" sudah dipakai sebagai nama pemesan di ' + pemesan + ' — sesudah diganti, pesanan itu ikut dicatat atas nama ' + O.nama + '. Kalau orangnya SAMA, ketuk SIMPAN sekali lagi; kalau beda orang, pakai nama lain.', perluYakin: true };
  if (nb === O.nama && (kembali ? !O.kartu || !O.kartu.namaTampil : true)) return { tolak: 'Itu sudah namanya sekarang' };
  const lama = kartuTersimpan(kunci);
  const data = Object.assign({}, lama ? lama.dok : { id: kunci, nama: O.namaSimpan, catatan: '', ciri: '', rute: '', cip: [], arah: '', asli: '', kontak: '', biasa: '' }, { id: kunci, diubahPada: w.kini });
  if (kembali) { data.nama = nb; delete data.namaTampil; delete data.namaTampilSejak; } else { data.namaTampil = nb; data.namaTampilSejak = w.tanggal; }
  const tercatat = kembali ? nb : data.nama;
  return { dokumen: [{ koleksi: 'pelangganCatatan', data }], patch: { kabar: kembali ? '"' + O.nama + '" kembali bernama "' + nb + '" (nama yang tercatat di nota & bon).'
    : '"' + O.nama + '" sekarang tampil sebagai "' + nb + '" di semua layar, struk baru, buku bon, halaman cek bon, dan laporan. Nota & bon lama TIDAK ditulis ulang — tetap tercatat atas nama "' + tercatat + '", dibaca atas nama baru.', kabarAwas: false } };
}
/** Pesanan belum selesai / order rutin yang pemesannya berkunci `k` → teks penyebut ('2 pesanan yang belum selesai', 'order rutin'), '' kalau tidak ada. */
function plPemesanBernama(k) {
  const nP = (ambilPesanan() || []).filter((p) => p && pesananBelumTuntas(p) && kunciPelanggan(p.namaPelanggan || p.nama) === k).length;
  const nJ = (ambilOrderRutin() || []).filter((j) => j && kunciPelanggan(j.namaPelanggan) === k).length;
  return [nP ? (nP > 1 ? nP + ' pesanan' : 'pesanan') + ' yang belum selesai' : '', nJ ? 'order rutin' : ''].filter(Boolean).join(' dan ');
}
export function orangMirip(kini, nama) { const nb = String(nama || '').trim(); if (nb.length < 3) return []; const c = plPolos(nb); return semuaOrang(kini).filter((b) => { const a = plPolos(b.nama); return a && c && (a === c || (' ' + a + ' ').indexOf(' ' + c + ' ') >= 0 || (' ' + c + ' ').indexOf(' ' + a + ' ') >= 0); }).map((b) => ({ kunci: b.kunci, nama: b.nama, sub: julukan(b) })); }
export function susunOrangBaru(kini, nama, w) {
  const nb = String(nama || '').trim(); if (nb.length < 2) return { tolak: 'Ketik namanya (minimal dua huruf)' }; const k = kunciPelanggan(nb);
  if (semuaOrang(kini).some((b) => b.kunci === k || kunciPelanggan(b.nama) === k)) return { tolak: 'Nama itu sudah ada — buka kartunya' };
  return { dokumen: [{ koleksi: 'pelangganCatatan', data: { id: k, nama: nb, catatan: '', ciri: '', rute: '', cip: [], arah: '', asli: '', kontak: '', biasa: '', diubahPada: w.kini } }], kunci: k, patch: { kabar: 'Ditambahkan: ' + nb + '. Isi cirinya supaya bisa dikenali lagi.', kabarAwas: false } };
}
export const BATAS_DOKUMEN_GABUNG = 180;   // satu writeBatch Firestore = 500 tulisan, tiap dokumen + baris log = 2 → aman di bawah 200
/**
 * PBP-2 (sisa bug 4 Des): kartu hasil SATUKAN. Semua kolom kartu nama lama IKUT bila kartu yang dipakai tidak punya — dulu kartu lama dihapus beserta bon yang
 * dihentikan owner, batas bon, tempo faktur, alamat & NPWP-nya (bon yang dihentikan terbuka lagi diam-diam). Bila keduanya punya, yang lebih KETAT menang: bon
 * dihentikan dari kartu mana pun, batas bon & tempo faktur yang lebih kecil; alamat & NPWP kartu yang dipakai dulu. → { kartu (tanpa diubahPada), ikut [kata] }
 */
function plKartuGabung(P, L, kP, kL) {
  const dP = kP ? kP.dok : {}, dL = Object.assign({}, kL ? kL.dok : {}); const gab = (a, b) => (a || b || ''); const ikut = [];
  // B2 (owner 8 Des 2026): kartu ditulis atas nama TERCATAT (namaSimpan); nama tampil hanya milik kartu yang dipakai — nama tampil nama lama tidak ikut
  delete dL.namaTampil; delete dL.namaTampilSejak;
  const kartu = Object.assign({}, dL, dP, { id: P.kunci, nama: P.namaSimpan || P.nama, cip: (kP ? kP.cip : []).concat((kL ? kL.cip : []).filter((c) => !(kP && kP.cip.indexOf(c) >= 0))), catatan: [kP ? kP.catatan : '', kL ? kL.catatan : '', 'dulu juga tercatat sebagai "' + L.nama + '"'].filter(Boolean).join(' · '), arah: gab(kP && kP.arah, kL && kL.arah), asli: gab(kP && kP.asli, kL && kL.asli), kontak: gab(kP && kP.kontak, kL && kL.kontak), biasa: gab(kP && kP.biasa, kL && kL.biasa) });
  kartu.ciri = kartu.cip.join(' · '); kartu.rute = kartu.arah;
  const henti = (d) => !!(d.bonDihentikan && typeof d.bonDihentikan === 'object' && d.bonDihentikan.tanggal);
  if (henti(dL) && !henti(dP)) { kartu.bonDihentikan = dL.bonDihentikan; ikut.push('bon dihentikan'); }
  [['batasKredit', fkRupiahSah, (n) => 'batas bon ' + RP(n)], ['tempoHari', fkHariSah, (n) => 'tempo faktur ' + n + ' hari']].forEach(([k, sah, kata]) => {
    const a = sah(dP[k]), b = sah(dL[k]); if (b === null) return; if (a === null || b < a) { kartu[k] = b; ikut.push(kata(b)); } else kartu[k] = a; });
  [['alamat', 'alamat'], ['npwp', 'NPWP']].forEach(([k, kata]) => { const a = String((kP && kP[k]) || '').trim(), b = String((kL && kL[k]) || '').trim(); if (a) kartu[k] = a; else if (b) { kartu[k] = b; ikut.push(kata); } });
  return { kartu, ikut };
}
/**
 * PBP-2: yang masih atas nama L DI LUAR dokumen yang ditulis SATUKAN — tingkat harga / harga khusus yang tidak sama dengan P, kartu NFC yang pasangan terbarunya
 * menunjuk L, jadwal order rutin atas nama L. Dokumen-dokumen itu (aturanToko/hargaTingkat dipakai bersama; tandaKenal tambah-saja) tidak ditulis dari sini:
 * SATUKAN ditolak dengan kalimatnya supaya owner memindahkannya dulu dari layarnya. → [kalimat]
 */
function plHalanganGabung(P, L, iso) {
  const out = []; const A = htAtur(); const nmT = (id) => (id ? (A.tingkat.find((t) => t.id === id) || { nama: id }).nama : 'eceran');
  const tL = A.orang[L.kunci] || '', tP = A.orang[P.kunci] || '';
  if (tL && tL !== tP) out.push('tingkat harga ' + nmT(tL) + ' (di kartu "' + P.nama + '": ' + nmT(tP) + ') — samakan di bagian Harga pelanggan kartu "' + P.nama + '"');
  const samaK = (x, y) => x.barang === y.barang && x.harga === y.harga && x.mulai === y.mulai && x.sampai === y.sampai;
  const kh = A.khusus.filter((x) => x.orang === L.kunci && (!x.sampai || x.sampai >= iso) && !A.khusus.some((y) => y.orang === P.kunci && samaK(x, y)));
  if (kh.length) out.push(kh.length + ' harga khusus yang masih berlaku — buat lagi untuk "' + P.nama + '" di kartunya');
  // kartu NFC: pasangan TERBARU tiap nomor seri yang berlaku (id terbesar menang, sama dengan tkCari tanda-kenal-logika)
  const nfc = {}; (ambilTandaKenal() || []).forEach((x) => { if (x && x.jenis === 'nfc' && (!nfc[x.kode] || Number(x.id) > Number(nfc[x.kode].id))) nfc[x.kode] = x; });
  const n = Object.keys(nfc).filter((k) => { const s = nfc[k].sasaran; return !!s && typeof s === 'object' && kunciPelanggan(s.nama) === L.kunci; }).length;
  if (n) out.push(n + ' kartu NFC — tempel kartunya lagi dan pasangkan ke "' + P.nama + '"');
  const rutin = poJadwalSemua().filter((j) => j.aktif && kunciPelanggan(j.nama) === L.kunci).length;
  if (rutin) out.push(rutin + ' jadwal order rutin — ganti namanya di Pesanan');
  return out;
}
/** Rincian sebelum SATUKAN: berapa dokumen yang akan ditulis ulang atas nama yang dipakai. */
export function rincianGabung(kini, kunciPakai, kunciLain) {
  const semua = semuaOrang(kini); const P = semua.find((b) => b.kunci === kunciPakai), L = semua.find((b) => b.kunci === kunciLain); if (!P || !L) return { tolak: 'Salah satu nama sudah tidak ada' }; if (P.kunci === L.kunci) return { tolak: 'Itu nama yang sama' };
  const milikL = (nm) => kunciPelanggan(nm) === L.kunci; const semuaJual = ambilPenjualanSemua().filter((p) => milikL(p.namaPelanggan)); const piutang = ambilPiutangMutasi().filter((m) => milikL(m.namaPelanggan));
  // putaran 25 (K3): nota bulan terkunci TIDAK ditulis ulang (tetap bernama lama). Bon yang lahir di bulan terkunci tidak bisa pindah nama → SATUKAN ditolak.
  const bonKunci = semuaJual.filter((p) => p.caraBayar === 'Kredit').map((p) => tolakKunci('penjualan', p, '')).concat(piutang.map((m) => tolakKunci('piutangMutasi', m, ''))).find(Boolean);
  // PBP-2 (tinjauan 9 Des): penolakan yang dua namanya masih ada MEMBAWA kedua nama (pakai, lain) — panel "Orang yang sama?" tetap menggambar pilihan nama yang
  // dipakai & tombol "Bukan — dua orang berbeda"; hanya SATUKAN yang diganti alasannya (dulu seluruh panel jadi satu pita tanpa jalan keluar)
  if (bonKunci) return { tolak: bonKunci.split(' — ')[0] + ' — "' + L.nama + '" punya bon yang lahir di bulan itu; bon tidak bisa pindah nama lagi, jadi kedua nama dibiarkan terpisah (ide berikutnya: alias nama di lapisan data)', pakai: P, lain: L };
  const halangan = plHalanganGabung(P, L, hariIniIso(kini));
  if (halangan.length) return { tolak: 'Belum bisa disatukan — masih atas nama "' + L.nama + '": ' + halangan.join(' · ') + '. Sesudah itu SATUKAN lagi.', pakai: P, lain: L };
  const penjualan = semuaJual.filter((p) => !tolakKunci('penjualan', p, '')); const tetap = semuaJual.length - penjualan.length; const pesanan = ambilPesanan().filter((p) => milikL(p.namaPelanggan || p.nama));
  const thr = ambilThrPelanggan().filter((t) => t.kunci === L.kunci || milikL(t.nama)); const titip = cacheMentah('titip').filter((t) => t.dari === L.kunci || t.untuk === L.kunci); const tagih = cacheMentah('tagih').filter((t) => t.kunci === L.kunci); const kartuL = kartuTersimpan(L.kunci);
  // B16 × PBP-2 (tinjauan gabungan 8 Des): penawaran harga atas nama lama ikut pindah (semua status, seperti pesanan) — dulu tertinggal, dan penawaran yang
  // dijadikan pesanan menghidupkan lagi nama yang sudah disatukan. Penawaran = owner saja (rules v29); SATUKAN memang aksi owner.
  const penawaran = (ambilPenawaran() || []).filter((p) => p && milikL(p.namaPelanggan));
  // PBP-2: tautan cek bon yang dulu dikirim ke nama lama ikut menunjuk nama yang dipakai (dulu ditulis ulang "sisa Rp0" karena namanya hilang dari buku bon)
  const bonPublik = (cacheMentah('bonPublik') || []).filter((d) => d && d.id && d.kunci === L.kunci);
  // PBP-10 (sisa bug 4 Des) → owner 16 Des 2026 "Bikin alias": sesudah tutup buku, catatan tahun lalu nama lama sudah DIARSIP — ringkasannya tidak ditulis ulang
  // (angka tahun lalu tetap). SATUKAN menulis ALIAS (aturanToko/pelanggan.aliasArsip: kunci lama → nama yang dipakai); ringkasArsip membacanya, jadi nama lama tidak
  // muncul lagi di daftar dan belanja tahun lalunya ikut batas bon & syarat langganan nama yang dipakai. Nama yang HANYA hidup di ringkasan boleh disatukan (alias saja).
  const RA = ringkasArsip(); const arsip = RA && ((RA.pelanggan && RA.pelanggan[L.kunci]) || (RA.kredit && RA.kredit.hari && RA.kredit.hari[L.kunci])) ? String(RA.tahun || String(RA.cutoff || '').slice(0, 4)) : '';
  const kataArsip = arsip ? 'Ringkasan tutup buku ' + arsip + ' "' + L.nama + '" dibaca sebagai "' + P.nama + '" (alias nama) — nama lama tidak muncul lagi di daftar; belanja tahun ' + arsip + '-nya ikut batas bon & syarat langganan "' + P.nama + '". Angka tahun ' + arsip + ' tidak berubah.' : '';
  const ikut = plKartuGabung(P, L, kartuTersimpan(P.kunci), kartuL).ikut;
  const n = penjualan.length + piutang.length + pesanan.length + penawaran.length + thr.length + titip.length + tagih.length + bonPublik.length + (kartuL ? 1 : 0) + 1;
  return { pakai: P, lain: L, penjualan, piutang, pesanan, penawaran, thr, titip, tagih, bonPublik, kartuL, ikut, n: n + (arsip ? 1 : 0), arsip, kataArsip, bisa: n + (arsip ? 1 : 0) <= BATAS_DOKUMEN_GABUNG, arti: (arsip ? 'Nota, bon, dan catatan "' + L.nama + '" yang belum diarsip' : 'Semua nota, bon, dan catatan "' + L.nama + '"') + ' pindah ke "' + P.nama + '": jadi ' + (P.kunjungan + L.kunjungan) + ' kali datang, belanja ' + RP(P.total + L.total) + (P.utang - P.lebih + L.utang - L.lebih > 0 ? ', bon ' + RP(P.utang - P.lebih + L.utang - L.lebih) : P.utang - P.lebih + L.utang - L.lebih < LEBIH_AMBANG ? ', sisa bon di bawah nol ' + RP(-(P.utang - P.lebih + L.utang - L.lebih)) : '') + '. ' + n + ' dokumen ditulis ulang namanya; tidak ada rupiah yang berubah.' + (tetap ? ' ' + tetap + ' nota di bulan terkunci TETAP bernama "' + L.nama + '".' : '')
    + (ikut.length ? ' Dari kartu "' + L.nama + '" ikut: ' + ikut.join(', ') + ' (bila keduanya punya, yang lebih ketat dipakai).' : '') + (bonPublik.length ? ' Tautan cek bon "' + L.nama + '" ikut menunjuk "' + P.nama + '".' : '') + (penawaran.length ? ' ' + penawaran.length + ' penawaran harga ikut atas nama "' + P.nama + '".' : '') + (kataArsip ? ' ' + kataArsip : '') + (n + (arsip ? 1 : 0) > BATAS_DOKUMEN_GABUNG ? ' TERLALU BANYAK untuk satu kali tulis (batas ' + BATAS_DOKUMEN_GABUNG + ') — biarkan terpisah.' : '') };
}
export function susunGabung(kini, kunciPakai, kunciLain, w) {
  const r = rincianGabung(kini, kunciPakai, kunciLain); if (r.tolak) return { tolak: r.tolak }; if (!r.bisa) return { tolak: r.n + ' dokumen atas nama "' + r.lain.nama + '" — terlalu banyak untuk disatukan sekali tulis (batas ' + BATAS_DOKUMEN_GABUNG + '). Biarkan terpisah.' };
  const P = r.pakai, L = r.lain; const dokumen = []; const hapus = [];
  r.penjualan.forEach((p) => dokumen.push({ koleksi: 'penjualan', data: Object.assign({}, p, { namaPelanggan: P.namaSimpan }) })); r.piutang.forEach((m) => dokumen.push({ koleksi: 'piutangMutasi', data: Object.assign({}, m, { namaPelanggan: P.namaSimpan }, m.tutupBuku ? { namaAsli: m.namaAsli || m.namaPelanggan } : {}) }));   // paket E (TB-3): saldo pembuka bon membawa nama saat tutup buku
  r.pesanan.forEach((p) => dokumen.push({ koleksi: 'pesanan', data: Object.assign({}, p, { namaPelanggan: P.namaSimpan }) }));
  r.penawaran.forEach((p) => dokumen.push({ koleksi: 'penawaran', data: Object.assign({}, p, { namaPelanggan: P.namaSimpan }) }));   // B16: harga beku & status tidak berubah
  r.thr.forEach((t) => dokumen.push({ koleksi: 'thrPelanggan', data: Object.assign({}, t, { kunci: P.kunci, nama: P.namaSimpan }) }));
  r.tagih.forEach((t) => dokumen.push({ koleksi: 'tagihPelanggan', data: Object.assign({}, t, { kunci: P.kunci, nama: P.namaSimpan }) }));
  r.titip.forEach((t) => { const d = t.dari === L.kunci ? P.kunci : t.dari, u = t.untuk === L.kunci ? P.kunci : t.untuk; if (d === u) hapus.push({ koleksi: 'pelangganTitip', id: t.id }); else dokumen.push({ koleksi: 'pelangganTitip', data: Object.assign({}, t, { dari: d, untuk: u }) }); });
  r.bonPublik.forEach((d) => dokumen.push({ koleksi: 'bonPublik', data: Object.assign({}, d, { kunci: P.kunci, nama: P.nama }) }));   // PBP-2: isinya disegarkan bpPerluTulis (nama = nama TAMPIL, seperti bpRingkas)
  const kL = r.kartuL; const kartu = Object.assign(plKartuGabung(P, L, kartuTersimpan(P.kunci), kL).kartu, { diubahPada: w.kini });
  dokumen.push({ koleksi: 'pelangganCatatan', data: kartu }); if (kL) hapus.push({ koleksi: 'pelangganCatatan', id: kL.dok.id });
  // owner 16 Des 2026 (PBP-10): alias nama lintas tutup buku — dokumen aturanToko/pelanggan apa adanya + aliasArsip[kunci lama] = nama yang dipakai
  if (r.arsip) { const ap = cacheMentah('aturan').find((d) => d && String(d.id) === 'pelanggan') || { id: 'pelanggan' }; const lamaA = ap.aliasArsip && typeof ap.aliasArsip === 'object' ? ap.aliasArsip : {};
    dokumen.push({ koleksi: 'aturanToko', data: Object.assign({}, ap, { id: 'pelanggan', aliasArsip: Object.assign({}, lamaA, { [L.kunci]: { ke: P.kunci, nama: P.namaSimpan, dari: L.nama, pada: w.tanggal } }) }) }); }
  // putaran 25: nama yang catatannya menyebar ke bulan-bulan lalu → dikirim BERTAHAP (tiap catatan kelompoknya sendiri; ≤ 18 pemeriksaan kunci per kiriman)
  const kelompok = butuhGet(dokumen, hapus) > KP_BATAS_GET ? dokumen.map((d) => ({ dokumen: [d], hapus: [] })).concat(hapus.map((x) => ({ dokumen: [], hapus: [x] }))) : null;
  return { dokumen, hapus, kelompok, patch: { kabar: '"' + L.nama + '" disatukan ke "' + P.nama + '" — ' + dokumen.length + ' dokumen ditulis ulang namanya, rupiah tidak berubah.' + (r.penjualan.length < ambilPenjualanSemua().filter((p) => kunciPelanggan(p.namaPelanggan) === L.kunci).length ? ' Nota di bulan terkunci tetap bernama lama.' : '')
    + (r.arsip ? ' ' + r.kataArsip : ''), kabarAwas: false } };
}
/** Rincian sebelum HAPUS NAMA (owner 23 Sep: nama salah ketik seperti "b" / angka): nota-notanya jadi TANPA NAMA (rupiah tidak berubah), kartu & benangnya dibuang. Nama yang punya buku bon / pesanan / THR / tagihan TIDAK dihapus — satukan ke nama yang benar. */
export function rincianHapusNama(kini, kunci) {
  const semua = semuaOrang(kini); const O = semua.find((b) => b.kunci === kunci); if (!O) return { tolak: 'Nama itu sudah tidak ada' };
  const milik = (nm) => kunciPelanggan(nm) === kunci; const semuaJual = ambilPenjualanSemua().filter((p) => milik(p.namaPelanggan));
  const penjualan = semuaJual.filter((p) => !tolakKunci('penjualan', p, '')); const tetap = semuaJual.length - penjualan.length;   // putaran 25 (K3): nota bulan terkunci tetap bernama lama
  const piutang = ambilPiutangMutasi().filter((m) => milik(m.namaPelanggan)); const pesanan = ambilPesanan().filter((p) => milik(p.namaPelanggan || p.nama));
  const thr = ambilThrPelanggan().filter((t) => t.kunci === kunci || milik(t.nama)); const tagih = cacheMentah('tagih').filter((t) => t.kunci === kunci); const titip = cacheMentah('titip').filter((t) => t.dari === kunci || t.untuk === kunci); const kartu = kartuTersimpan(kunci);
  // B16 × HAPUS NAMA (tinjauan gabungan 8 Des): penawaran yang masih berjalan (dibuat / terkirim / diterima = penawaran-logika PW_AKTIF) bisa dijadikan pesanan
  // dan menghidupkan lagi nama yang dihapus → ditolak sampai ditandai ditolak / batal. Penawaran yang sudah selesai tetap menyebut nama itu sebagai jejak.
  const pwSemua = (ambilPenawaran() || []).filter((p) => p && milik(p.namaPelanggan)); const pwJalan = pwSemua.filter((p) => ['dibuat', 'terkirim', 'diterima'].indexOf(p.status || 'dibuat') >= 0);
  const n = penjualan.length + titip.length + (kartu ? 1 : 0);
  const tolak = piutang.length || O.utang > 0 ? '"' + O.nama + '" punya buku bon (' + piutang.length + ' catatan' + (O.utang > 0 ? ', sisa ' + RP(O.utang) : '') + ') — nama berbon tidak dihapus; SATUKAN ke nama yang benar lewat daftar nama kembar'
    : pesanan.length ? '"' + O.nama + '" punya ' + pesanan.length + ' pesanan — selesaikan / batalkan pesanannya dulu'
    : pwJalan.length ? '"' + O.nama + '" punya ' + pwJalan.length + ' penawaran harga yang masih berjalan — tandai ditolak / batal dulu di Jual › Pesanan › Penawaran' : thr.length || tagih.length ? '"' + O.nama + '" punya catatan THR / tagihan — satukan ke nama yang benar, jangan dihapus' : n > BATAS_DOKUMEN_GABUNG ? n + ' dokumen — terlalu banyak untuk sekali tulis (batas ' + BATAS_DOKUMEN_GABUNG + ')' : '';
  const tolak2 = tolak || (tetap && !penjualan.length && !titip.length && !kartu ? 'Semua ' + tetap + ' nota "' + O.nama + '" ada di bulan terkunci — namanya tidak bisa dihapus lagi' : '');
  return { orang: O, penjualan, titip, kartu, n, tetap, tolak: tolak2, arti: penjualan.length + ' nota jadi TANPA NAMA (rupiahnya tetap, jejak nama lamanya disimpan di nota)' + (titip.length ? ', ' + titip.length + ' benang dibuang' : '') + (kartu ? ', kartunya dibuang' : '') + (pwSemua.length ? ', ' + pwSemua.length + ' penawaran lalu tetap menyebut nama ini (jejak)' : '') + (tetap ? '. ' + tetap + ' nota di bulan terkunci TETAP bernama "' + O.nama + '" — namanya masih muncul dari nota-nota itu.' : '. Nama "' + O.nama + '" hilang dari daftar pelanggan.') };
}
export function susunHapusNama(kini, kunci, w, yakin) {
  const r = rincianHapusNama(kini, kunci); if (r.tolak) return { tolak: r.tolak };
  if (!yakin) return { tolak: 'Ketuk sekali lagi untuk menghapus nama "' + r.orang.nama + '": ' + r.arti, perluYakin: true };
  const dokumen = r.penjualan.map((p) => ({ koleksi: 'penjualan', data: Object.assign({}, p, { namaPelanggan: '', namaDihapus: r.orang.namaSimpan, namaDihapusPada: w.kini }) }));
  const hapus = r.titip.map((t) => ({ koleksi: 'pelangganTitip', id: t.id })).concat(r.kartu ? [{ koleksi: 'pelangganCatatan', id: r.kartu.dok.id }] : []);
  const kelompok = butuhGet(dokumen, hapus) > KP_BATAS_GET ? dokumen.map((d) => ({ dokumen: [d], hapus: [] })).concat(hapus.map((x) => ({ dokumen: [], hapus: [x] }))) : null;   // putaran 25: bertahap
  return { dokumen, hapus, kelompok, patch: { kartu: null, yakinHapusNama: false, kabar: 'Nama "' + r.orang.nama + '" dihapus — ' + r.penjualan.length + ' nota jadi tanpa nama' + (hapus.length ? ', ' + hapus.length + ' catatan dibuang' : '') + (r.tetap ? '; ' + r.tetap + ' nota di bulan terkunci tetap bernama lama' : '') + '. Rupiah tidak berubah.', kabarAwas: false } };
}
export function susunBukanKembar(k, w) { const bukan = plBukanKembar(); if (bukan.indexOf(k) >= 0) return { tolak: 'Sudah dicatat' }; return { dokumen: [{ koleksi: 'aturanToko', data: { id: 'pelangganKembar', tanggal: w.tanggal, jam: w.jam, bukan: bukan.concat([k]) } }], patch: { kabar: 'Dicatat: dua orang yang berbeda — tidak ditawarkan lagi', kabarAwas: false } }; }

// ====================== PUTARAN 23b · BERSIHKAN CIRI YANG DICABUT (satu-satunya langkah yang tidak bisa diurungkan) ======================
// Kartu lama menyimpan cip DUA kali: `cip` (larik) dan `ciri` (gabungan ' · ', dibaca KR1 sistem lama). Keduanya dibersihkan; kolom lain TIDAK disentuh
// (penulisnya memakai update kolom, bukan tulis ulang dokumen — atribusi pun tetap). Teks bebas & jejak log cuma DILAPORKAN: "kulit" bisa berarti lain.
export const BATAS_BERSIHKAN = 200;   // dokumen per writeBatch = potongan arsip tutup buku (200 tulisan + 1 baris log < batas 500)
const plPecahCiri = (t) => String(t || '').split(/\s*[·,;]\s*/).map((x) => x.trim()).filter(Boolean);
const plCipMentah = (c) => (Array.isArray(c.cip) ? c.cip.map(String) : []).concat(plPecahCiri(c.ciri));
/** Cadangan berkas sudah diunduh HARI INI (cadanganCatatan yang berhasil)? Syarat tombol Bersihkan. */
export function cadanganHariIni(kini) { const iso = hariIniIso(kini); return cacheMentah('cadangan').some((c) => c && c.tanggal === iso && c.ok !== false); }
/** Pratinjau — TIDAK menulis apa pun. kartu[] = yang memuat cip dicabut (di `cip` maupun `ciri`) + kolom barunya; tanpaCip = sesudahnya tidak punya cip sama sekali;
 *  belumDikenal = di antaranya yang juga tanpa catatan & arah (di Jual jadi "belum dikenali"); ditolakBon = di antaranya yang SESUDAH dibersihkan juga ditolak
 *  gerbang kasir (tanpa batas bon owner — fkPetaTerdaftar atas kartu sesudahnya); belumTeks = kalimat pratinjaunya; atur = setelan cip owner ikut berubah? */
export function rincianBersihkanCiri(kini) {
  const kartu = []; let cip = 0; const semuaKartu = ambilPelangganCatatan(); const sesudah = semuaKartu.slice();
  semuaKartu.forEach((c, i) => {
    const punyaCip = Array.isArray(c.cip); const dariCip = punyaCip ? c.cip.map(String) : []; const dariCiri = plPecahCiri(c.ciri);
    const buang = dariCip.concat(dariCiri).filter(cipTerlarang).map((x) => x.trim().toLowerCase()).filter((x, i, a) => a.indexOf(x) === i); if (!buang.length) return;
    const sisa = (punyaCip ? dariCip : dariCiri).filter((x) => !cipTerlarang(x));
    const kolom = punyaCip ? { cip: sisa, ciri: sisa.join(' · ') } : { ciri: sisa.join(' · ') };   // kartu gaya lama (tanpa larik cip): cuma `ciri`
    const nama = String(c.nama || c.id); cip += buang.length; sesudah[i] = Object.assign({}, c, kolom);
    kartu.push({ id: String(c.id), kunci: kunciPelanggan(nama), nama, buang: buang.length, kolom, tanpaCip: sisa.length === 0, belumDikenal: !catatanPelangganBerisi(Object.assign({}, c, kolom)) });
  });
  // PBP-8 (tinjauan 9 Des): "bon barunya ditolak" hanya bila gerbang kasir menolak SESUDAH dibersihkan — batas bon owner tetap meloloskan walau tanpa ciri
  const T = fkPetaTerdaftar(sesudah); kartu.forEach((k) => { k.ditolakBon = k.belumDikenal && !T[k.kunci] && !(fkBatasBaru() > 0); });
  const nmB = (xs) => xs.map((k) => k.nama).join(', '); const belum = kartu.filter((k) => k.belumDikenal), tolakB = belum.filter((k) => k.ditolakBon), bolehB = belum.filter((k) => !k.ditolakBon);
  const belumTeks = !belum.length ? ' Semuanya masih punya catatan atau arah, jadi tetap dikenali di Jual.'
    : ' Yang juga tanpa catatan & arah — di Jual jadi "belum dikenali"' + (bolehB.length ? '' : ' (bon barunya ditolak)') + ' sampai kartunya diisi lagi: ' + nmB(belum) + '.'
      + (!bolehB.length ? '' : (tolakB.length ? ' Bon baru ' + nmB(tolakB) + ' ditolak kasir; ' : ' ') + nmB(bolehB) + ' tetap boleh berbon ' + (fkBatasBaru() > 0 ? 'sampai batas yang owner setel.' : 'karena batas bonnya diisi owner.'));
  const a = plAturMentah(); const daftarA = a && Array.isArray(a.ciriDaftar) ? a.ciriDaftar : [];
  const aturBaru = daftarA.filter((x) => !(x && ciriDicabut(x.nama, x.grup))); const aturBuang = daftarA.length - aturBaru.length;
  const bebas = []; ambilPelangganCatatan().forEach((c) => { const kolom = ['catatan', 'biasa', 'arah'].concat(c.rute && c.rute !== c.arah ? ['rute'] : []).filter((k) => KATA_BEBAS_DICABUT.test(String(c[k] || '')));
    if (kolom.length) bebas.push({ kunci: kunciPelanggan(c.nama || c.id), nama: String(c.nama || c.id), kolom }); });
  const log = cacheMentah('log'); const logKena = log.filter((l) => l && (KATA_BEBAS_DICABUT.test(String(l.ringkas || '')) || plPecahCiri(l.ringkas).some(cipTerlarang))).length;
  const dokumen = kartu.length + (aturBuang ? 1 : 0);
  return { kartu, cip, tanpaCip: kartu.filter((k) => k.tanpaCip), belumDikenal: belum, ditolakBon: tolakB, belumTeks, atur: aturBuang > 0, aturBuang, aturBaru, ada: dokumen > 0,
    dokumen, batch: Math.ceil(dokumen / BATAS_BERSIHKAN), bebas, logKena, logDimuat: log.length, cadangan: cadanganHariIni(kini) };
}
/** Bersihkan = dua ketukan & cadangan hari ini. Hasil: ubahKolom = potongan [[{ koleksi, id, kolom }]] (setelan owner di potongan TERAKHIR: kalau terputus, sisanya
 *  masih dikenali terlarang dan bisa diulang); ringkas = satu baris log berisi JUMLAH saja, tanpa isi cip yang dibuang. */
export function susunBersihkanCiri(kini, yakin) {
  const r = rincianBersihkanCiri(kini);
  if (!r.ada) return { tolak: 'Tidak ada lagi ciri yang dicabut di kartu maupun setelan — tidak ada yang perlu dibersihkan' };
  if (!r.cadangan) return { tolak: 'Unduh cadangan dulu dari Menu › Toko ini › Cadangan & simpanan.' };
  if (!yakin) return { tolak: 'Ketuk sekali lagi untuk membersihkan ' + r.kartu.length + ' kartu (' + r.cip + ' cip dibuang' + (r.atur ? ', setelan cip ikut dibersihkan' : '') + '). Tidak bisa diurungkan — cadangan hari ini yang jadi pegangan.', perluYakin: true };
  const ubah = r.kartu.map((k) => ({ koleksi: 'pelangganCatatan', id: k.id, kolom: k.kolom })); if (r.atur) ubah.push({ koleksi: 'aturanToko', id: 'pelanggan', kolom: { ciriDaftar: r.aturBaru } });
  const ubahKolom = []; for (let i = 0; i < ubah.length; i += BATAS_BERSIHKAN) ubahKolom.push(ubah.slice(i, i + BATAS_BERSIHKAN));
  return { ubahKolom, ringkas: 'bersihkan ciri yang dicabut: ' + r.kartu.length + ' kartu · ' + r.cip + ' cip dibuang' + (r.atur ? ' · setelan cip ikut (' + r.aturBuang + ')' : ''), rincian: r };
}

// ====================== PL3 · THR PELANGGAN SETIA ======================
export function susunThr(kini, tahun) {
  const semua = semuaOrang(kini); const atur = aturPelanggan(); const Th = Number(tahun) || kini.getFullYear(); const thr = ambilThrPelanggan();
  const ini = (k) => thr.find((t) => t.kunci === k && Number(t.tahun) === Th) || null; const lalu = (k) => thr.find((t) => t.kunci === k && Number(t.tahun) === Th - 1) || null;
  const daftar = semua.map((o) => ({ o, belanja: o.tahun[String(Th)] || 0, ini: ini(o.kunci), lalu: lalu(o.kunci) })).sort((a, b) => b.belanja - a.belanja || b.o.kunjungan - a.o.kunjungan); daftar.forEach((b, i) => { b.no = i + 1; });
  const dapat = daftar.filter((b) => b.ini); const terpakai = dapat.reduce((a, b) => a + (Number(b.ini.nilai) || 0), 0); const diserahkan = dapat.filter((b) => b.ini.serah); const sisa = atur.anggaranThr - terpakai;
  const gambar = (b) => ({ kunci: b.o.kunci, no: b.no, nama: b.o.nama, belanja: b.belanja, belanjaTeks: b.belanja ? 'belanja ' + Th + ' ' + RP(b.belanja) + ' · ' + b.o.kunjungan + ' kali datang' : 'belum belanja di ' + Th, laluTeks: b.lalu ? 'tahun lalu: ' + b.lalu.bentuk : 'tahun lalu belum dapat', ada: !!b.ini, id: b.ini ? b.ini.id : null, bentuk: b.ini ? b.ini.bentuk : '', nilai: b.ini ? Number(b.ini.nilai) || 0 : 0, serah: !!(b.ini && b.ini.serah), status: !b.ini ? '' : b.ini.serah ? '✓ ' + b.ini.bentuk : 'rencana: ' + b.ini.bentuk });
  return { tahun: Th, daftar: daftar.map(gambar), dapat: dapat.map(gambar), belumDapat: daftar.filter((b) => !b.ini).map(gambar), terpakai, anggaran: atur.anggaranThr, sisa, diserahkan: diserahkan.length, meterIsi: Math.min(100, Math.round(diserahkan.reduce((a, b) => a + (Number(b.ini.nilai) || 0), 0) / Math.max(1, atur.anggaranThr) * 100)),
    meterRencana: Math.max(0, Math.min(100, Math.round(dapat.filter((b) => !b.ini.serah).reduce((a, b) => a + (Number(b.ini.nilai) || 0), 0) / Math.max(1, atur.anggaranThr) * 100))), bentuk: atur.bentukThr, ringkas: dapat.length + ' orang · ' + diserahkan.length + ' sudah diserahkan' };
}
export function usulThr(kini, tahun, bentukNama) { const t = susunThr(kini, tahun); const B = t.bentuk.find((x) => x.nama === bentukNama) || t.bentuk[0] || null; const muat = B && B.n > 0 ? Math.max(0, Math.floor(t.sisa / B.n)) : 0; const calon = t.belumDapat.filter((b) => b.belanja > 0).slice(0, muat);
  return { bentuk: B, muat, calon, teks: !B ? 'Belum ada bentuk THR — tambah di Atur.' : t.sisa <= 0 ? 'Amplopnya sudah habis.' : !calon.length ? 'Tidak ada lagi yang bisa diusulkan — sisanya tidak cukup untuk satu ' + B.nama + ', atau semua sudah kebagian.' : 'Sisa ' + RP(t.sisa) + ' cukup untuk ' + muat + ' ' + B.nama + ' → ' + calon.length + ' orang teratas yang belum kebagian: ' + calon.map((b) => b.nama).join(', ') + '.' }; }
const thDok = (o, Th, bentuk, nilai, w) => ({ id: w.idUnik(), tahun: Th, kunci: o.kunci, nama: o.namaSimpan || o.nama, bentuk, nilai, tanggal: w.tanggal, jam: w.jam, serah: false });
export function susunBeriThr(kini, kunci, tahun, bentuk, nilai, w) {
  const Th = Number(tahun); if (!(Th >= 2020 && Th <= 2100)) return { tolak: 'Tahunnya tidak wajar' }; const o = semuaOrang(kini).find((b) => b.kunci === kunci); if (!o) return { tolak: 'Orangnya tidak ditemukan' };
  if (ambilThrPelanggan().some((t) => t.kunci === kunci && Number(t.tahun) === Th)) return { tolak: 'THR ' + Th + ' untuk ' + o.nama + ' sudah tercatat — hapus dulu kalau salah' }; const bt = String(bentuk || '').trim(); if (!bt) return { tolak: 'Bentuknya wajib — supaya tahun depan terbaca siapa dapat apa' };
  const n = Math.max(0, plAngka(nilai)); const t = susunThr(kini, Th); return { dokumen: [{ koleksi: 'thrPelanggan', data: thDok(o, Th, bt, n, w) }], lewat: n > t.sisa ? n - t.sisa : 0, patch: { kabar: o.nama + ' direncanakan dapat ' + bt + (n ? ' (±' + RP(n) + ')' : '') + ' untuk THR ' + Th + (n > t.sisa ? ' — amplop ' + Th + ' lewat ' + RP(n - t.sisa) : '') + '. Ini catatan siapa dapat apa, bukan catatan uang.', kabarAwas: false } };
}
export function susunUsulThr(kini, tahun, bentukNama, w) { const u = usulThr(kini, tahun, bentukNama); if (!u.calon.length) return { tolak: u.teks }; const semua = semuaOrang(kini);
  return { dokumen: u.calon.map((c) => ({ koleksi: 'thrPelanggan', data: thDok(semua.find((b) => b.kunci === c.kunci), Number(tahun), u.bentuk.nama, u.bentuk.n, w) })), patch: { kabar: u.calon.length + ' orang direncanakan dapat ' + u.bentuk.nama + '. Centang satu-satu waktu bingkisannya diserahkan.', kabarAwas: false } }; }
export function susunSerahThr(id, w) { const t = ambilThrPelanggan().find((x) => String(x.id) === String(id)); if (!t) return { tolak: 'Catatan THR itu sudah tidak ada' }; const serah = !t.serah;
  return { dokumen: [{ koleksi: 'thrPelanggan', data: Object.assign({}, t, { serah, serahTanggal: serah ? w.tanggal : null }) }], patch: { kabar: serah ? t.bentuk + ' untuk ' + t.nama + ' dicatat sudah diserahkan' : 'Centang ' + t.nama + ' dibatalkan', kabarAwas: false } }; }
export function susunHapusThr(id) { const t = ambilThrPelanggan().find((x) => String(x.id) === String(id)); if (!t) return { tolak: 'Catatan THR itu sudah tidak ada' }; return { hapus: [{ koleksi: 'thrPelanggan', id: t.id }], patch: { kabar: 'Catatan THR ' + t.tahun + ' ' + t.nama + ' dihapus', kabarAwas: false } }; }
