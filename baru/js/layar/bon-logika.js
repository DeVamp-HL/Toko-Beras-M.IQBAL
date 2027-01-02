// LAYAR PELANGGAN — BON PELANGGAN (PL2, dikunci owner 18 Sep = Buku Bon · Papan Tagih · Garis Umur; tanpa DOM). Dijaga alat-uji/uji_pelanggan_baru.py.
//
// Angka bon dibaca dari MESIN BEKU `hitungPiutang` (sisa, umur FIFO — sama dengan sistem lama); rincian yang belum lunas mengikuti rincianBelumLunas index.html
// 29599 (pembayaran & hapus buku memadamkan bon TERTUA dulu; bon pertama yang tak habis disebut sisanya). Kosakata dikunci: "pembayaran" (bukan pelunasan) —
// LUNAS hanya kalau sisanya benar-benar nol. Dokumen PERSIS sistem lama: pembayaran = piutangMutasi {tipe 'bayar', namaPelanggan, nominal, tanggal, jam,
// caraBayar Tunai|QRIS, catatan, dicatatDi 'sistem'} (simpanBayarPiutang 29667; kolom tambahan: dibawaOleh = pengantar, memori tangan-yang-membayar);
// hapus buku = {tipe 'hapusBuku', namaPelanggan, nominal, alasan, tanggal, jam, dicatatDi} (simpanHapusBuku 29645) — BUKAN uang masuk, kerugian bulan itu,
// permanen → alasan wajib + dua ketukan. Tagihan WhatsApp = kalimat kirimTagihanPiutang 29612 (salamnya setelan owner) + janji bayar DICATAT di koleksi baru
// `tagihPelanggan` supaya besok layar tahu janji siapa yang lewat. Macet = bon tertua lebih tua dari N hari DAN tidak ada pembayaran selama itu (usul saja).
import { hitungPiutang } from '../mesin/beku.js';
import { kunciPelanggan, formatTanggal } from '../mesin/pembantu.js';
import { cacheMentah, ambilTutupHari, ambilPiutangMutasi, eraBuku, ambilPenjualan, kunciNota, tolakKunciTanggal } from '../data/toko.js';
import { RP, hariIniIso, LEBIH_AMBANG, kalimatLebih, pecahLebih } from '../inti/format.js';
import { aturPelanggan, kartuTersimpan, hariKe, hariMingguKe, HARI_PANJANG, NAMA_HARI } from './pelanggan-logika.js';
// B2 (owner 17 Nov 2026): pembayaran boleh menunjuk faktur tertentu — pembagian sisa ke baris bon dipusatkan di faktur-logika (fkAlokasi)
import { fkRincian, fkAlokasi, fkAdaAlamat, fkTerbukaOrang, fkKartu, fkHariSah, fkSemua, fkPetaTerdaftar, fkPeta, fkTujuanBayar, fkDituju } from './faktur-logika.js';
// P1 (owner 27 Nov 2026, A116): lama piutang (DSO) — penjualan bon dihitung sejak catatan pertama toko
import { catatanPertama } from '../data/toko.js';
import { tkWaNomor } from './tanda-kenal-logika.js';
// B2 (owner 8 Des 2026): kalimat menyebut nama tampil pelanggan
import { ntTampil } from './nama-tampil-logika.js';

const bnAngka = (v) => { const t = String(v === undefined || v === null ? '' : v).trim(); if (!t) return 0;
  const n = Number(t.indexOf(',') >= 0 ? t.replace(/\./g, '').replace(',', '.') : /^-?\d{1,3}(\.\d{3})+$/.test(t) ? t.replace(/\./g, '') : t); return isFinite(n) ? n : 0; };
const bnKosong = (v) => v === undefined || v === null || String(v).trim() === '';
/** Umur dalam kata — persis umurKeKata index.html 29121 (dipakai di pesan WhatsApp). */
export function umurKata(hari) { if (hari === null || hari === undefined) return 'baru'; if (hari <= 0) return 'hari ini'; if (hari < 60) return hari + ' hari'; if (hari < 365) return Math.round(hari / 30) + ' bulan'; const th = Math.floor(hari / 365), bln = Math.round((hari % 365) / 30); return th + ' tahun' + (bln > 0 ? ' ' + bln + ' bln' : ''); }
/** Rincian bon yang BELUM tertutup (FIFO) — rincianBelumLunas index.html 29599; audit 39b no. 37 (tinjauan MM1): barang yang diretur dari nota bon memadamkan
 *  NOTA ASALNYA dulu (mesin hitungPiutang mencatatnya di utang itu: `diretur`), sisanya ikut bon tertua bersama pembayaran & hapus buku — sama dengan mesin. */
const bnDiretur = (utang) => utang.reduce((a, u) => a + (u.diretur || 0), 0);
//  B2 (owner 17 Nov 2026): pembayaran yang MENUNJUK faktur (untukFaktur, atau bayar saat beli sebuah faktur) menutup faktur itu dulu — fkRincian. Tanpa
//  pembayaran beralamat hasilnya persis loop lama (alat-uji/uji_faktur.py membandingkannya dengan salinan loop lama di bnRincianLama).
export function rincianBelumLunas(d) { return fkRincian(d); }
export function bnRincianLama(d) {
  const utang = d.mutasi.filter((m) => m.jenis === 'jual' || m.jenis === 'saldoAwal').slice().sort((x, y) => String(x.tanggal || '').localeCompare(String(y.tanggal || '')));
  let tertutup = d.bayar + d.dihapus + (d.retur || 0) - bnDiretur(utang); const hasil = [];
  for (const u of utang) { const nom = u.nominal - (u.diretur || 0); if (tertutup >= nom) { tertutup -= nom; continue; } hasil.push({ tanggal: u.tanggal, ket: u.ket, nominal: u.nominal, sisa: nom - tertutup, idTrx: u.idTrx || null, idMutasi: u.idMutasi || null }); tertutup = 0; }
  return hasil;
}
export const KATA_STATUS = { macet: 'macet — usul hapus', janjiLewat: 'janjinya lewat', menunggu: 'menunggu janji', perluTagih: 'waktunya ditagih', baru: 'masih baru', lunas: 'lunas', lebih: 'kelebihan bayar' };
export const JANJI_PILIHAN = [[0, 'tanpa janji'], [3, '3 hari lagi'], [7, 'seminggu lagi'], [14, 'dua minggu lagi']];
const capLebih = (p) => (p.uang > 0.5 && p.hapus > 0.5 ? 'kelebihan bayar & hapus buku terbayar' : p.uang > 0.5 ? KATA_STATUS.lebih : 'hapus buku terbayar');
const tambahHari = (iso, n) => new Date((hariKe(iso) + n) * 86400000).toISOString().slice(0, 10);
/** pelanggan-bon-pemasok-T1 (sisa bug 4 Des): jam 'H:MM' / 'HH.MM.SS' (catatan lama) → 'HH:MM:SS', dua angka per bagian; '' = tidak terbaca. */
const bnJamBaku = (j) => { const m = /^(\d{1,2})[:.](\d{1,2})(?:[:.](\d{1,2}))?/.exec(String(j || '').trim()); return m ? [m[1], m[2], m[3] || '0'].map((x) => x.padStart(2, '0')).join(':') : ''; };
const bnStempel = (x) => String(x.tanggal || '') + ' ' + bnJamBaku(x.jam);
/** PBP-8 (tinjauan 9 Des): yang TERBARU menurut tanggal + jam baku (T1) — stempel dihitung SEKALI per butir; dulu di tiap perbandingan urut (regex jam 2× per
 *  perbandingan, semuaBon ±2× lebih lambat). Hasil = urut menurun lalu ambil yang pertama: stempel sama → yang lebih dulu di daftar (urut stabil). Kosong = null.
 *  `stempel` bisa diganti alat uji (ongkos: dihitung tepat sekali per butir). */
const bnTerbaru = (xs, stempel = bnStempel) => { let hasil = null, cap = ''; xs.forEach((x) => { const s = stempel(x); if (hasil === null || s.localeCompare(cap) > 0) { hasil = x; cap = s; } }); return hasil; };
/** Pembayaran `x` terjadi SEBELUM tagihan `t`? Tanggal + jam bila keduanya berjam — bayar pagi lalu ditagih sore di hari yang sama = sebelum (dulu tanggal saja:
 *  cicilan pagi dianggap menepati janji yang baru dicatat sore). Salah satu tanpa jam = tanggal saja seperti dulu (catatan lama tidak berganti status diam-diam). */
const bnSebelum = (x, t) => (bnJamBaku(x.jam) && bnJamBaku(t.jam) ? bnStempel(x) < bnStempel(t) : String(x.tanggal || '') < String(t.tanggal || ''));
/** Paket F2: catatan hapus buku BERNILAI MINUS = hapus buku yang dibalik (dibayar sesudah dihapus) — susunBayarSesudahHapus. */
const bnBalik = (m) => m.jenis === 'hapusBuku' && (Number(m.nominal) || 0) < 0;
/** Semua orang di buku bon (mesin beku) + status menurut aturan owner + tagihan terakhir. */
export function semuaBon(kini) {
  const iso = hariIniIso(kini); const atur = aturPelanggan(); const tagihSemua = cacheMentah('tagih');
  let beli = null; const saatBeli = () => beli || (beli = bnSaatBeli());   // dihitung sekali, hanya bila ada yang punya janji
  // PBP-8 (tinjauan 9 Des): gerbang kasir dibaca SEKALI untuk semua orang — dulu fkTerdaftar per orang memindai semua kartu dua kali
  const terdaftar = fkPetaTerdaftar();
  return hitungPiutang().map((d, no) => { const buka = rincianBelumLunas(d); const sisa = d.sisa || 0;
    // B2: ada pembayaran yang menunjuk faktur → umur dari bon TERBUKA tertua menurut rincian (mesin menghitung umur dengan urutan tertua-dulu murni)
    const umur = sisa > 0 ? (buka.length && fkAdaAlamat(d) ? Math.max(0, hariKe(iso) - hariKe(buka[0].tanggal)) : d.umurHari) : null;
    const bayarAkhir = bnTerbaru(d.mutasi.filter((m) => m.jenis === 'bayar'));   // T1: jam dibakukan dulu ('8.05' bukan sesudah '16:00')
    const tagih = bnTerbaru(tagihSemua.filter((t) => t.kunci === d.kunci));
    // PBP-9 (sisa bug 4 Des): janji bayar ditepati oleh pembayaran BON — uang yang dibayar di meja saat belanja baru (bnSaatBeli) bukan pembayaran bon yang
    // dijanjikan (bonnya justru naik). Dulu cicilan nota baru di meja menghapus cap "janjinya lewat" & orangnya hilang dari daftar janji Hari tagih.
    const bayarJanji = tagih && tagih.janji ? bnTerbaru(d.mutasi.filter((m) => m.jenis === 'bayar' && !saatBeli().has(String(m.idMutasi)))) : null;
    // T1 (sisa bug 4 Des): "sudah membayar sesudah ditagih" dibandingkan tanggal + jam (bnSebelum), bukan tanggal saja
    const janjiLewat = !!tagih && !!tagih.janji && tagih.janji < iso && (!bayarJanji || bnSebelum(bayarJanji, tagih)); const menunggu = !!tagih && !!tagih.janji && tagih.janji >= iso && (!bayarJanji || bnSebelum(bayarJanji, tagih));
    const diamSejak = bayarAkhir ? hariKe(iso) - hariKe(bayarAkhir.tanggal) : umur; const macet = sisa > 0 && umur !== null && umur > atur.macetHari && (diamSejak === null || diamSejak > atur.macetHari);
    const status = sisa < LEBIH_AMBANG ? 'lebih' : sisa <= 0 ? 'lunas' : macet ? 'macet' : janjiLewat ? 'janjiLewat' : menunggu ? 'menunggu' : umur !== null && umur >= atur.tagihHari ? 'perluTagih' : 'baru'; const kartu = kartuTersimpan(d.kunci);
    const ket = status === 'janjiLewat' ? 'janji bayar ' + formatTanggal(tagih.janji) + ' — lewat ' + (hariKe(iso) - hariKe(tagih.janji)) + ' hari' : status === 'menunggu' ? 'janji bayar ' + formatTanggal(tagih.janji) : status === 'macet' ? 'bon tertua ' + umurKata(umur) + ', tidak ada pembayaran selama itu'
      : status === 'perluTagih' ? 'bon tertua ' + umurKata(umur) + (tagih ? ' · terakhir ditagih ' + formatTanggal(tagih.tanggal) : ' · belum pernah ditagih') : status === 'lebih' ? kalimatLebih(pecahLebih(d)) : status === 'lunas' ? 'tidak ada bon yang terbuka' :'bon tertua ' + umurKata(umur);
    return { kunci: d.kunci, nama: d.nama, no, sisa, umur, buka, bayar: d.bayar, dihapus: d.dihapus, retur: d.retur || 0, total: d.total, mutasi: d.mutasi, bayarAkhir, tagih, diamSejak, status, ket, cap: status === 'lebih' ? capLebih(pecahLebih(d)) : KATA_STATUS[status], lebihUang: pecahLebih(d).uang, lebihHapus: pecahLebih(d).hapus, kontak: kartu ? kartu.kontak : '', dikenali: !!(kartu && kartu.dikenali),
      // PBP-8 (sisa bug 4 Des): yang dibaca gerbang kasir (ciri / catatan / arah ATAU batas bon owner) — kalimat "kasir menolak bon baru" memakai ini, bukan `dikenali`
      terdaftar: !!terdaftar[d.kunci], tanggalJanggal: !!d.tanggalJanggal }; });
}
// ==================== PAKET BRIEF 9 OKT (butir 1): KELOMPOK UMUR DIATUR OWNER + RATA-RATA HARI BON TERTAGIH ====================
/** Kata untuk satu batas hari: kelipatan 365 = tahun, kelipatan 30 = bulan, selain itu hari. */
const kataHariBon = (n) => (n % 365 === 0 ? n / 365 + ' tahun' : n % 30 === 0 ? n / 30 + ' bulan' : n + ' hari');
/** Rentang (lo, hi] dalam kata — "8–30 hari", "1–3 bulan" (dua ujungnya kelipatan 30), "1–2 tahun". */
const rentangHariBon = (lo, hi) => (lo % 365 === 0 && hi % 365 === 0 ? lo / 365 + '–' + hi / 365 + ' tahun' : lo % 30 === 0 && hi % 30 === 0 ? lo / 30 + '–' + hi / 30 + ' bulan' : lo + 1 === hi ? hi + ' hari' : (lo + 1) + '–' + hi + ' hari');
/** Empat kelompok umur dari tiga batas hari (setelan owner aturPelanggan().umurBatas). Bawaan [7, 30, 90] = PERSIS label garis umur yang dikunci owner 18 Sep:
 *  ≤ 7 hari · 8–30 hari · 1–3 bulan · > 3 bulan. Label ikut angka setelan. */
export function kelompokUmur(batas) {
  const [a, b, c] = batas;
  return [{ id: 'e1', label: '≤ ' + kataHariBon(a), dari: 0, sampai: a }, { id: 'e2', label: rentangHariBon(a, b), dari: a + 1, sampai: b },
    { id: 'e3', label: rentangHariBon(b, c), dari: b + 1, sampai: c }, { id: 'e4', label: '> ' + kataHariBon(c), dari: c + 1, sampai: Infinity }];
}
/** Sebaran sisa bon per kelompok umur (umur = bon tertua yang belum tertutup, mesin beku). Bon yang umurnya tidak bisa dihitung (bon tanpa tanggal) jadi
 *  kelompok sendiri "tanpa tanggal" — tidak dibuang diam-diam; Σ jumlah semua kelompok = sisa semuanya. Fungsi sumber tab Garis umur (dan dasbor kelak). */
export function sebaranUmurBon(kini, semua) {
  const berutang = (semua || semuaBon(kini)).filter((b) => b.sisa > 0);
  const kel = kelompokUmur(aturPelanggan().umurBatas).map((e) => Object.assign(e, { cocok: (b) => b.umur !== null && b.umur >= e.dari && b.umur <= e.sampai }));
  if (berutang.some((b) => b.umur === null)) kel.push({ id: 'e0', label: 'tanpa tanggal', dari: null, sampai: null, cocok: (b) => b.umur === null });
  return kel.map((e) => { const isi = berutang.filter(e.cocok); return { id: e.id, label: e.label, dari: e.dari, sampai: e.sampai, n: isi.length, jumlah: isi.reduce((x, b) => x + b.sisa, 0), isi, tua: e.id === 'e4' }; });
}
const tglSahBon = (t) => /^\d{4}-\d{2}-\d{2}$/.test(String(t || ''));
/** Uang yang dibayar DI MEJA saat beli (uang kurang: semua baris nota jadi Kredit + satu pembayaran sebesar uang yang diterima — jual-logika susunNotaDokumen,
 *  index.html sama). Dikenali seperti struk-logika bayarSaatBeli: notaTrxId (sejak 30 Sep) atau catatan ST_CATATAN_BAYAR_BELI (teks yang SAMA, dijaga uji). */
const BN_BAYAR_SAAT_BELI = 'Dibayar langsung saat beli';
export const bnSaatBeli = () => new Set(ambilPiutangMutasi().filter((m) => m && m.tipe === 'bayar' && ((m.notaTrxId !== undefined && m.notaTrxId !== null && String(m.notaTrxId) !== '')
  || String(m.catatan || '').indexOf(BN_BAYAR_SAAT_BELI) === 0)).map((m) => String(m.id)));
/**
 * JALAN TUTUP satu buku bon (baris hitungPiutang): bon mana ditutup catatan apa, dan kapan. Bagian yang tertutup per bon = PERSIS rincianBelumLunas
 * (fkAlokasi: retur memadamkan NOTA ASALNYA dulu; pembayaran yang MENUNJUK nota / faktur menutup yang ditunjuknya; sisanya, hapus buku & sisa retur
 * memadamkan bon TERTUA dulu). Lalu tiap rupiah penutup dipasangkan
 * ke rupiah bon menurut waktu (dua antrean FIFO: rupiah pembayaran paling awal menutup rupiah bon paling tua; retur nota bon ke nota asalnya selama nota itu
 * masih terbuka saat retur, kalau tidak ke bon terbuka tertua — tinjauan no. 9). Hapus buku bernilai minus (Paket F2, dibalik)
 * menetralkan hapus buku SEBELUMNYA, yang terbaru dulu (sama dengan Laporan lpJalanBon). Uang yang datang sebelum bonnya lahir (kelebihan menunggu bon
 * berikutnya) menutup bon itu pada hari bon lahir — 0 hari, tidak pernah minus. `beli` (pilihan) = Set id pembayaran saat beli → potongannya bertanda `beli`.
 * → [{ jenis, tanggal, ket, nominal, saldoAwal, idTrx, idMutasi, sisa, lunas, lunasTanggal, potong: [{ jenis: bayar|hapusBuku|retur|lain, n, tanggal, hari, beli }] }] urut bon mesin
 */
export function jalanTutupBon(d, beli) {
  const utang = d.mutasi.filter((m) => m.jenis === 'jual' || m.jenis === 'saldoAwal').slice().sort((x, y) => String(x.tanggal || '').localeCompare(String(y.tanggal || '')));
  const bon = utang.map((u) => ({ u, retur: 0, potong: [] })); const ev = []; let urut = 0;
  const potong = (b, jenis, n, t, diMeja) => { const tb = String(b.u.tanggal || ''); const tg = !tglSahBon(t) ? '' : t > tb ? t : tb;
    b.potong.push({ jenis, n, tanggal: tg, hari: tglSahBon(tb) && tg ? hariKe(tg) - hariKe(tb) : null, beli: !!diMeja }); };
  d.mutasi.forEach((m) => {
    const n = Number(m.nominal) || 0; const t = String(m.tanggal || ''); const j = String(m.jam || '');
    if (m.jenis === 'bayar' || m.jenis === 'hapusBuku') ev.push({ jenis: m.jenis, n, tanggal: t, jam: j, urut: urut++, id: m.idMutasi, beli: !!(beli && m.jenis === 'bayar' && beli.has(String(m.idMutasi))) });
    else if (m.jenis === 'retur') {
      // retur nota bon: nota asalnya dulu (beku.js hitungPiutang, audit 39b no. 37 MM1) — bagian itu memotong nilai nota sejak lahir (bagian tertutup per bon
      // = mesin); sisanya ikut antrean. Tinjauan no. 9 (9 Okt): bagian nota asal juga ikut antrean WAKTU (`asal`) — lihat pasangan di bawah
      const b = m.notaAsalId == null ? null : bon.find((x) => x.u.jenis === 'jual' && String(x.u.idTrx) === String(m.notaAsalId));
      const x = b ? Math.max(0, Math.min(n, b.u.nominal - b.retur)) : 0;
      if (b && x > 0) { b.retur += x; ev.push({ jenis: 'retur', n: x, tanggal: t, jam: j, urut: urut++, asal: b }); }
      if (n - x !== 0) ev.push({ jenis: 'retur', n: n - x, tanggal: t, jam: j, urut: urut++ });
    }
  });
  // bagian tertutup per bon = rincianBelumLunas (fkAlokasi, urutan bon sama). 2 Jan 2027: dulu loop tertua-dulu sendiri — sejak pembayaran boleh menunjuk nota
  // (owner 16 Des 2026) bon yang disebut lunas di sini berbeda dari yang masih terbuka di buku bon; rata-rata hari tertagih & perkiraan telat ikut meleset
  const alok = fkAlokasi(d); bon.forEach((b, i) => { b.sisa = alok[i].sisa; b.tutup = b.u.nominal - b.retur - b.sisa; });
  ev.sort((a, b) => a.tanggal.localeCompare(b.tanggal) || a.jam.localeCompare(b.jam) || a.urut - b.urut);
  // hapus buku dibalik (minus) menetralkan hapus buku sebelumnya (terbaru dulu); kalau tidak ada, catatan penutup sebelumnya lalu sesudahnya — jumlah antrean = pool mesin
  // (bagian retur nota asal tidak ikut dinetralkan: rupiahnya milik nota itu, bukan pool)
  ev.forEach((e, i) => {
    if (e.n >= 0) return; let r = -e.n; e.n = 0; const kurangi = (k) => { const x = Math.min(r, ev[k].n); ev[k].n -= x; r -= x; };
    for (let k = i - 1; k >= 0 && r > 0; k--) if (ev[k].jenis === 'hapusBuku' && ev[k].n > 0) kurangi(k);
    for (let k = i - 1; k >= 0 && r > 0; k--) if (ev[k].n > 0 && !ev[k].asal) kurangi(k);
    for (let k = i + 1; k < ev.length && r > 0; k++) if (ev[k].n > 0 && !ev[k].asal) kurangi(k);
  });
  // pasangkan MENURUT WAKTU: tiap catatan penutup (urut waktu) menutup rupiah bon tertua yang bagian tertutupnya (mesin: tutup + retur nota asal) belum habis —
  // dua antrean FIFO; rupiah tertutup tanpa pasangan (bon bernilai minus di data) = 'lain'. Tinjauan no. 9 (9 Okt): retur nota bon menutup NOTA ASALNYA kalau
  // nota itu masih terbuka saat retur; kalau sudah ditutup pembayaran sebelumnya, returnya menutup bon terbuka tertua PADA TANGGAL RETUR (sama dengan Laporan
  // lpJalanBon). Dulu bagian nota asal dipotong lebih dulu, jadi pembayaran lama "pindah" mundur ke bon lain: bon 10 Agu tercatat dibayar 10 Agu (0 hari),
  // padahal terbuka sampai retur 15 Sep.
  bon.forEach((b) => { b.perlu = Math.max(0, b.tutup) + b.retur; });
  const isi = (b, e, x) => { potong(b, e.jenis, x, e.tanggal, e.beli); e.n -= x; b.perlu -= x; };
  // pembayaran yang menunjuk nota MEMESAN rupiah nota itu dulu (di luar bagian retur nota asal), supaya pembayaran tertua-dulu tidak memakainya; potongannya tetap
  // dicatat menurut waktu di putaran bawah
  ev.forEach((e) => {
    if (e.jenis !== 'bayar' || !(e.n > 1e-6)) return; const P = fkPeta(); const tuju = fkTujuanBayar(P.bayar[String(e.id)], P); if (!tuju.length) return;
    e.pesan = []; bon.forEach((b) => { const x = fkDituju(b.u, tuju, P) ? Math.min(e.n, b.perlu - b.retur) : 0; if (x > 1e-6) { e.pesan.push([b, x]); e.n -= x; b.perlu -= x; } });
  });
  let k = 0;
  ev.forEach((e) => {
    (e.pesan || []).forEach(([b, x]) => potong(b, e.jenis, x, e.tanggal, e.beli));
    if (e.asal && e.asal.perlu > 1e-6 && e.n > 1e-6) isi(e.asal, e, Math.min(e.n, e.asal.perlu));
    while (e.n > 1e-6 && k < bon.length) { const b = bon[k]; if (!(b.perlu > 1e-6)) { k += 1; continue; } isi(b, e, Math.min(e.n, b.perlu)); }
  });
  bon.forEach((b) => { if (b.perlu > 1e-6) potong(b, 'lain', b.perlu, String(b.u.tanggal || '')); });
  return bon.map((b) => {
    const lunas = b.sisa <= 1e-6; const tgl = b.potong.map((p) => p.tanggal);
    const lunasTanggal = !lunas ? null : !b.potong.length ? (tglSahBon(b.u.tanggal) ? String(b.u.tanggal) : null) : tgl.some((t) => !t) ? null : tgl.sort().pop();
    return { jenis: b.u.jenis, tanggal: b.u.tanggal || '', ket: b.u.ket, nominal: b.u.nominal, saldoAwal: b.u.jenis === 'saldoAwal', idTrx: b.u.idTrx || null, idMutasi: b.u.idMutasi || null, sisa: b.sisa, lunas, lunasTanggal, potong: b.potong };
  });
}
/** Tinjauan no. 10 (9 Okt): saldo pembuka tutup buku dikenali dari dokumen mentahnya (tutupBuku · marginBon — sama dengan Laporan lpPecahSaldoAwal). Tanggalnya
 *  = tanggal bon tertua yang dibawanya (tutup-buku-logika pembukaBuku), jadi rupiah bon TERTUA itu (marginBon[0]: bon nota sungguhan, sisa saat dibuka) bertanggal
 *  pasti dan ikut rata-rata (FIFO: rupiah itulah yang dibayar duluan); tanggal bon-bon yang lebih muda tidak ikut dibawa ('pembuka', belum bisa dihitung).
 *  marginBon tidak ada / tidak cocok dengan nominalnya = seluruhnya 'pembuka'. → { id dokumen: rupiah bertanggal pasti } */
const bnPembuka = () => { const o = {}; ambilPiutangMutasi().forEach((m) => { if (!m || m.tipe !== 'saldoAwal' || !m.tutupBuku) return; const mb = Array.isArray(m.marginBon) ? m.marginBon : [];
  const t = mb.length && Math.abs(mb.reduce((a, b) => a + (Number(b && b.sisa) || 0), 0) - (Number(m.nominal) || 0)) < 1 ? mb[0] : null;
  o[String(m.id)] = t && t.nota !== undefined && t.nota !== null && String(t.nota) !== '' ? Math.max(0, Number(t.sisa) || 0) : 0; }); return o; };
const satuKoma = (x) => String(Math.round(x * 10) / 10).replace('.', ',');
/**
 * RATA-RATA HARI BON TERTAGIH (versi toko dari DSO) — fungsi sumber; dasbor cukup memanggil. Bon yang LUNAS dalam periode (bawaan 90 hari terakhir, setelan
 * owner aturPelanggan().tertagihHari, hari ini ikut dihitung), ditimbang rupiah: tiap rupiah yang DIBAYAR membawa hari dari bon lahir sampai pembayaran yang
 * menutupnya (jalanTutupBon). Rupiah yang ditutup HAPUS BUKU atau RETUR bukan tertagih — jumlahnya terpisah. Bon dari saldoAwal (catatan pra-sistem, tanggalnya
 * perkiraan) dikeluarkan dari rata-rata: "belum bisa dihitung: N bon saldo awal". Uang yang dibayar DI MEJA saat beli (uang kurang) yang menutup bon hari itu juga
 * bukan bon yang ditagih ("sisa RpX jadi piutang" — yang jadi bon cuma sisanya): dipajang terpisah (saatBeli); kalau FIFO memakainya untuk bon LAMA, itu tertagih
 * biasa. Σ rupiah semua kelompok = Σ nilai bon yang lunas dalam periode (lunas.rp).
 * Tiga keadaan: 'kosong' (tidak ada bon yang lunas di periode) · 'belum' (ada yang lunas, tapi tidak ada rupiah tertagih yang bisa dihitung) · 'ada' (rataHari,
 * boleh 0 = dibayar di hari bon lahir). `kunci` = satu pelanggan saja (rata-rata hari bayar orang itu).
 * Tinjauan no. 10 (9 Okt): saldo pembuka TUTUP BUKU bukan saldo awal catatan lama — kelompoknya sendiri ('pembuka', lihat bnPembuka), dan periode yang
 * menyeberang tanggal tutup buku disebut terpotong (`terpotong`, `periodeTeks`). Tinjauan no. 11: bon bernilai Rp0 / minus tidak dihitung "lunas".
 */
export function tertagihBon(kini, kunci) {
  const N = aturPelanggan().tertagihHari; const akhir = hariIniIso(kini); const awal = tambahHari(akhir, -(N - 1));
  const kosong = () => ({ n: 0, rp: 0 }); const T = { tertagih: { n: 0, rp: 0, rh: 0 }, saatBeli: kosong(), saldoAwal: kosong(), pembuka: kosong(), hapusBuku: kosong(), retur: kosong(), lain: kosong(), tanpaTanggal: kosong(), lunas: kosong() };
  const beli = bnSaatBeli(); const pembuka = bnPembuka();
  // tinjauan no. 10: sesudah tutup buku, catatan s.d. 31 Des tahun itu diarsip — bon yang lunas sebelum tanggal itu tidak ada lagi; periode yang menyeberanginya
  // TERPOTONG (disebut di kartu & lembar orang, bukan diam-diam)
  const era = eraBuku(); const potongBuku = era !== null && era + '-12-31' >= awal ? era : null; const mulai = potongBuku !== null ? (potongBuku + 1) + '-01-01' : awal;
  hitungPiutang().filter((d) => !kunci || d.kunci === kunci).forEach((d) => jalanTutupBon(d, beli).forEach((b) => {
    // tinjauan no. 11: bon bernilai Rp0 / minus tidak punya rupiah untuk ditagih — bukan "bon yang lunas" (dulu: "Belum bisa dihitung: ." tanpa sebab)
    if (!b.lunas || !(b.nominal > 1e-6) || !b.lunasTanggal || b.lunasTanggal < awal || b.lunasTanggal > akhir) return; const kena = {};
    const sa = b.saldoAwal && pembuka[String(b.idMutasi)] !== undefined ? 'pembuka' : 'saldoAwal'; let pasti = sa === 'pembuka' ? pembuka[String(b.idMutasi)] : 0;
    b.potong.forEach((p) => {
      // pembuka tutup buku: rupiah bon tertua yang dibawanya (bertanggal pasti) dihitung seperti bon biasa, sisanya kelompok 'pembuka'
      const tepat = Math.max(0, Math.min(p.n, pasti)); pasti -= p.n;
      [[tepat, false], [p.n - tepat, b.saldoAwal]].forEach(([n, bsa]) => { if (!(n > 1e-6)) return;
        const k = p.jenis !== 'bayar' ? p.jenis : bsa ? sa : p.hari === null ? 'tanpaTanggal' : p.beli && p.hari === 0 ? 'saatBeli' : 'tertagih';
        T[k].rp += n; if (k === 'tertagih') T.tertagih.rh += n * p.hari; kena[k] = true; T.lunas.rp += n; });
    });
    Object.keys(kena).forEach((k) => { T[k].n += 1; }); T.lunas.n += 1;
  }));
  const rataHari = T.tertagih.rp > 1e-6 ? T.tertagih.rh / T.tertagih.rp : null; const keadaan = T.lunas.n === 0 ? 'kosong' : rataHari === null ? 'belum' : 'ada';
  const sebab = [T.saldoAwal.n ? T.saldoAwal.n + ' bon saldo awal (tanggal lahirnya perkiraan)' : '', T.pembuka.n ? T.pembuka.n + ' saldo bawaan tutup buku (tanggal bon-bon mudanya tidak ikut dibawa)' : '',
    T.saatBeli.n ? RP(T.saatBeli.rp) + ' dibayar di meja saat beli (' + T.saatBeli.n + ' bon, bukan bon yang ditagih)' : '', T.hapusBuku.n ? T.hapusBuku.n + ' bon ditutup hapus buku ' + RP(T.hapusBuku.rp) : '',
    T.retur.n ? T.retur.n + ' bon ditutup retur ' + RP(T.retur.rp) : '', T.tanpaTanggal.n ? T.tanpaTanggal.n + ' bon tanpa tanggal' : '', T.lain.n ? T.lain.n + ' bon ditutup catatan lain ' + RP(T.lain.rp) : ''].filter(Boolean);
  const periodeKata = potongBuku !== null ? 'sejak ' + formatTanggal(mulai) + ' (tutup buku ' + potongBuku + ' memotong periode ' + N + ' hari — bon yang lunas sebelumnya ikut diarsip)' : 'dalam ' + N + ' hari terakhir';
  return Object.assign(T, { hari: N, awal, akhir, rataHari, keadaan, sebab, terpotong: potongBuku !== null ? { tahun: potongBuku, mulai } : null,
    periodeTeks: N + ' hari terakhir' + (potongBuku !== null ? ' · terpotong tutup buku ' + potongBuku + ', sejak ' + formatTanggal(mulai) : ''),
    rataTeks: keadaan === 'ada' ? satuKoma(rataHari) + ' hari' : keadaan === 'belum' ? 'belum bisa dihitung' : '—',
    teks: keadaan === 'kosong' ? 'Tidak ada bon yang lunas ' + periodeKata + '.' : keadaan === 'belum' ? 'Belum bisa dihitung: ' + sebab.join(' · ') + '.'
      : 'Dari ' + T.tertagih.n + ' bon (' + RP(T.tertagih.rp) + ' dibayar) yang lunas ' + periodeKata + (rataHari < 0.05 ? ' — dibayar di hari bon lahir' : '') + (sebab.length ? '. Tidak ikut dihitung: ' + sebab.join(' · ') : '') + '.' });
}
/** Susun ketiga tab: buku (satu orang satu halaman), papan (tiga lajur menurut yang harus dilakukan), umur (ember). */
export function susunBon(kini, bukuKunci, ember) {
  const semua = semuaBon(kini); const berutang = semua.filter((b) => b.sisa > 0); const total = berutang.reduce((a, b) => a + b.sisa, 0);
  const lebih = semua.filter((b) => b.status === 'lebih').sort((a, b) => a.sisa - b.sisa).map((b) => ({ kunci: b.kunci, nama: b.nama, lebih: -b.sisa, uang: b.lebihUang, hapus: b.lebihHapus })); const maks = Math.max(1, ...berutang.map((b) => b.sisa)); // no. 4: total bon TIDAK dikurangi — kelebihan bayar dipajang terpisah
  const gambar = (b) => Object.assign({}, b, { nBon: b.buka.length + ' bon' + (b.bayar > 0 ? ' · sudah membayar ' + RP(b.bayar) : ''), lebar: Math.max(3, Math.round(b.sisa / maks * 100)) });
  const Pa = berutang.find((b) => b.kunci === bukuKunci) || berutang.slice().sort((a, b) => b.sisa - a.sisa)[0] || null;
  const halaman = []; if (Pa) {
    // PBP-1 (sisa bug 4 Des): bon dicoret / tidak = pembagian yang SAMA dengan rincian & lembar bon (fkAlokasi: pembayaran yang menunjuk faktur menutup faktur itu
    // dulu, sisanya tertua dulu). Dulu loop tertua-dulu sendiri: bon lama dicoret padahal uangnya untuk faktur baru. Tanpa pembayaran beralamat = loop lama.
    fkAlokasi(Pa).forEach((x) => { const u = x.u; halaman.push({ t: u.tanggal || '', u: 0, tgl: formatTanggal(u.tanggal), teks: u.ket || 'Belanja', n: u.nominal, jenis: x.buka ? 'bon' : 'coret' }); });
    Pa.mutasi.filter((m) => m.jenis === 'bayar' || m.jenis === 'hapusBuku' || m.jenis === 'retur').forEach((m) => halaman.push({ t: m.tanggal || '', u: 1, tgl: formatTanggal(m.tanggal), teks: m.jenis === 'bayar' ? m.ket.replace(/^Bayar/, 'bayar') : m.jenis === 'retur' ? m.ket.replace(/^Retur barang/, 'barang kembali (retur)') : bnBalik(m) ? m.ket.replace(/^Hapus buku · /, '').replace(/^Hapus buku/, 'hapus buku dibalik') : m.ket.replace(/^Hapus buku/, 'DIHAPUS'), n: -m.nominal, jenis: m.jenis })); halaman.sort((a, b) => a.t.localeCompare(b.t) || a.u - b.u); }
  const papan = []; const lajur = (judul, awas, d) => { papan.push({ lajur: true, judul, awas, jumlah: d.reduce((a, b) => a + b.sisa, 0), n: d.length }); d.slice().sort((a, b) => b.sisa - a.sisa).forEach((b) => papan.push(gambar(b))); };
  lajur('Tagih hari ini', true, berutang.filter((b) => b.status === 'janjiLewat' || b.status === 'perluTagih')); lajur('Tunggu dulu', false, berutang.filter((b) => b.status === 'menunggu' || b.status === 'baru')); lajur('Macet — usul hapus bon', false, berutang.filter((b) => b.status === 'macet'));
  // paket brief 9 Okt: batas kelompok umur = setelan owner (bawaan 7 / 30 / 90 hari = garis umur yang dikunci); bon tanpa tanggal = kelompok sendiri
  const SU = sebaranUmurBon(kini, semua); const eP = SU.find((e) => e.id === ember) || null;
  // Paket F2 (owner 8 Okt 2026: "catatannya jangan dihapus — sewaktu-waktu ada yang mau bayar"): nama yang bonnya habis karena dihapus dari buku tidak ada di
  // daftar berutang — di sini jejaknya, dan pintu ke lembarnya (Dibayar sesudah dihapus buku). Nama yang masih punya sisa ada di daftar biasa.
  const dihapus = semua.filter((b) => b.dihapus > 0.5 && b.sisa <= 0 && b.status !== 'lebih').map((b) => ({ kunci: b.kunci, nama: b.nama, dihapus: Math.round(b.dihapus),
    tanggal: b.mutasi.filter((m) => m.jenis === 'hapusBuku' && !bnBalik(m)).map((m) => String(m.tanggal || '')).sort().pop() || '' })).sort((a, b) => b.dihapus - a.dihapus || a.nama.localeCompare(b.nama));
  return { total, berutang: berutang.length, dihapus, jumlahDihapus: dihapus.reduce((a, x) => a + x.dihapus, 0), lebih, jumlahLebih: lebih.reduce((a, x) => a + x.lebih, 0), jumlahLebihUang: lebih.reduce((a, x) => a + x.uang, 0), jumlahLebihHapus: lebih.reduce((a, x) => a + x.hapus, 0), buku: Pa ? { kunci: Pa.kunci, nama: Pa.nama, sisa: Pa.sisa, ket: Pa.ket, status: Pa.status, halaman } : null, namaBuku: berutang.slice().sort((a, b) => b.sisa - a.sisa).map((b) => ({ kunci: b.kunci, nama: b.nama, aktif: !!Pa && Pa.kunci === b.kunci })), papan,
    ember: SU.map((e) => ({ id: e.id, label: e.label, n: e.n, jumlah: e.jumlah, aktif: !!eP && eP.id === e.id, tua: e.tua })), perUmur: (eP ? eP.isi.slice() : berutang.slice()).sort((a, b) => (b.umur || 0) - (a.umur || 0)).map(gambar), umurTeks: eP ? (eP.id === 'e0' ? 'Hanya bon tanpa tanggal (umurnya tidak bisa dihitung)' : 'Hanya bon yang tertuanya ' + eP.label) + ' — ketuk lagi kotaknya untuk melihat semua' : 'Yang paling lama tidur ada di atas', atur: aturPelanggan(), tertagih: tertagihBon(kini) };
}
/** Lembar satu orang: rincian bon terbuka + riwayat (pembayaran, hapus buku, tagihan). */
export function lembarBon(kini, kunci) {
  const b = semuaBon(kini).find((x) => x.kunci === kunci); if (!b) return null;
  const riwayat = b.mutasi.filter((m) => m.jenis === 'bayar' || m.jenis === 'hapusBuku' || m.jenis === 'retur').map((m) => ({ t: (m.tanggal || '') + ' ' + (m.jam || ''), tgl: formatTanggal(m.tanggal), teks: m.jenis === 'bayar' ? m.ket.replace(/^Bayar/, 'membayar') : m.jenis === 'retur' ? m.ket.replace(/^Retur barang/, 'barang kembali (retur), bon dipotong') : bnBalik(m) ? m.ket.replace(/^Hapus buku · /, '').replace(/^Hapus buku/, 'hapus buku dibalik') : m.ket.replace(/^Hapus buku/, 'DIHAPUS dari buku'), n: -m.nominal }))
    .concat(cacheMentah('tagih').filter((t) => t.kunci === kunci).map((t) => ({ t: (t.tanggal || '') + ' ' + (t.jam || ''), tgl: formatTanggal(t.tanggal), teks: 'ditagih' + (t.janji ? ' · janji ' + formatTanggal(t.janji) : ' · tanpa janji'), n: null }))).sort((a, b) => b.t.localeCompare(a.t));
  return Object.assign({}, b, { rinci: b.buka.map((r) => ({ tgl: formatTanggal(r.tanggal), teks: (r.ket || 'Belanja') + (r.sisa < r.nominal ? ' (dari ' + RP(r.nominal) + ')' : ''), n: r.sisa })), riwayat, alasanPilihan: aturPelanggan().alasanHapus, tertagih: tertagihBon(kini, kunci) });
}
/** Pesan tagihan WhatsApp — kalimat kirimTagihanPiutang index.html (salam = setelan owner); nomor dari kartu kalau ada. */
export function pesanTagih(kini, kunci) {
  const b = semuaBon(kini).find((x) => x.kunci === kunci); if (!b || b.sisa <= 0) return null;
  const baris = ['*TOKO BERAS M.IQBAL*', 'Catatan belanja a.n. ' + ntTampil(b.nama), '', 'Belum lunas:'];
  b.buka.forEach((r) => baris.push('- ' + formatTanggal(r.tanggal) + ' · ' + (r.ket || 'Belanja') + ' — ' + RP(r.nominal) + (r.sisa < r.nominal ? ' (sisa ' + RP(r.sisa) + ')' : '')));
  baris.push(''); baris.push('*Total sisa: ' + RP(b.sisa) + '*'); if (b.umur !== null && b.umur > 0) baris.push('(tertunggak ' + umurKata(b.umur) + ')'); baris.push(''); baris.push(aturPelanggan().salamTagih);
  const nomor = tkWaNomor(String(b.kontak || '').replace(/\D/g, ''));   // PBP-11: satu penormal nomor WA
  return { baris, teks: baris.join('\n'), nomor, url: 'https://wa.me/' + nomor + '?text=' + encodeURIComponent(baris.join('\n')), tujuan: nomor ? 'Dikirim ke ' + b.kontak + ' (dari kartu pelanggan).' : b.kontak && String(b.kontak).replace(/\D/g, '') ? 'Nomor di kartu pelanggan (' + b.kontak + ') bukan nomor WhatsApp yang sah' : 'Nomornya belum ada di kartu pelanggan — WhatsApp akan menanyakan tujuannya.', janjiPilihan: JANJI_PILIHAN.map((j) => ({ hari: j[0], nama: j[1] + (j[0] ? ' (' + formatTanggal(tambahHari(hariIniIso(kini), j[0])) + ')' : '') })) };
}
export function susunTagih(kini, kunci, janjiHari, w) {
  const b = semuaBon(kini).find((x) => x.kunci === kunci); if (!b || b.sisa <= 0) return { tolak: 'Tidak ada yang perlu ditagih' }; const janji = Number(janjiHari) > 0 ? tambahHari(w.tanggal, Number(janjiHari)) : null;
  return { dokumen: [{ koleksi: 'tagihPelanggan', data: { id: w.idUnik(), kunci, nama: b.nama, tanggal: w.tanggal, jam: w.jam, janji, sisa: b.sisa, lewat: 'whatsapp' } }], patch: { kabar: 'Tagihan ' + ntTampil(b.nama) + ' ' + RP(b.sisa) + ' dicatat' + (janji ? ' · janji bayar ' + formatTanggal(janji) : ' · tanpa janji') + '. WhatsApp dibuka — pesannya masih bisa diubah sebelum dikirim.', kabarAwas: false } };
}
/** Pembayaran bon — dokumen persis simpanBayarPiutang; tidak boleh melebihi sisa; LUNAS hanya bila nol. */
/** audit 39b no. 3 (tinjauan T6): kalimat pembayaran bon yang jujur soal tutup hari. Titik kas tutup hari bertanggal hari itu, dan tempat uang hanya
 *  menghitung gerakan SESUDAH tanggal titik (uang-logika saldoKantong) — pembayaran yang dicatat sesudah hari itu ditutup baru ikut kas (dan potongan
 *  QRIS-nya baru dicatat) kalau tutup hari diulang. '' = tidak ada yang perlu dikatakan (tunai, hari belum ditutup). */
export function kalimatBayarTutup(cara, tanggal, kataHari) {
  const t = (ambilTutupHari() || []).find((x) => x && x.tanggal === tanggal);
  if (t) return (kataHari || 'hari ini') + ' SUDAH ditutup' + (t.jam ? ' jam ' + t.jam : '') + ' — uang ini' + (cara === 'QRIS' ? ' dan potongan QRIS (MDR)-nya' : '') + ' baru ikut hitungan kas kalau tutup hari diulang';
  return cara === 'QRIS' ? 'potongan QRIS (MDR)-nya, kalau ada, dicatat saat tutup hari' : '';
}
// ---------- owner 16 Des 2026: BAYAR MENUNJUK NOTA · UANG DITERIMA KEMARIN · PENJAGA PEMBAYARAN KEMBAR ----------
// Cadangan toko 16 Des: 140 dari 188 pembayaran bon terjadi di hari orangnya belanja lagi, 37 kali jumlahnya pas dengan nota yang BUKAN tertua, dan 34 kali
// dicatat malam harinya dari rumah. Jadi: (1) pembayaran boleh MENUNJUK nota (piutangMutasi.untukNota = kunci nota pnNota: 'n:<kunci nota>' / 'sa:<id saldo
// awal>') — pembagiannya di faktur-logika fkAlokasi, mesin beku tidak disentuh, jumlah sisa tetap = sisa mesin; (2) tanggal = hari UANG DITERIMA (boleh mundur;
// karyawan sejauh setelan owner aturanToko/pelanggan.bonMundurStaf, owner selama bulannya belum dikunci) dan catatan susulan menyimpan kapan ia dicatat
// (dicatatTanggal, dicatatJam; jam uang diterima tidak diketahui → jam kosong); (3) orang, tanggal & jumlah yang sama sudah tercatat → ditanya dulu.
// Pembayaran LAMA tidak diubah (keputusan owner 16 Des: "Yasudah biarkan").
export const BN_MUNDUR_PILIHAN = [[0, 'Hari ini saja'], [1, 'Kemarin'], [3, '3 hari'], [7, '7 hari']];
const BN_BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
const bnIsoSah = (t) => /^\d{4}-\d\d-\d\d$/.test(String(t || ''));
/** 'Min 13 Des' (tahun disebut bila bukan tahun `tahunKini`) — tanggal nota di lembar bayar, struk bukti bayar, dan halaman cek bon. */
export function bnHariTgl(iso, tahunKini) {
  if (!bnIsoSah(iso)) return 'tanpa tanggal'; const t = String(iso);
  return NAMA_HARI[hariMingguKe(t)] + ' ' + Number(t.slice(8, 10)) + ' ' + BN_BULAN[Number(t.slice(5, 7)) - 1] + (tahunKini && String(tahunKini) !== t.slice(0, 4) ? ' ' + t.slice(0, 4) : '');
}
/** Nota bon satu orang yang masih terbuka, TERTUA dulu — pilihan di lembar bayar (pnNota yang sama dengan papan jatuh tempo & halaman cek bon). */
export function bnNotaOrang(kini, kunci, semua) {
  const iso = hariIniIso(kini);
  return pnNota(kini, semua).nota.filter((x) => x.orang === kunci && x.sisa > 0.5)
    .map((x) => Object.assign({}, x, { sisa: Math.round(x.sisa), umur: bnIsoSah(x.tanggal) ? Math.max(0, hariKe(iso) - hariKe(x.tanggal)) : null }))
    .sort((a, c) => String(a.tanggal || '').localeCompare(String(c.tanggal || '')) || String(a.kunci).localeCompare(String(c.kunci)));
}
/** Bahan struk SISA BON ("cetak bon"): nama, sisa, nota yang masih terbuka tertua dulu. null = nama tidak ada di buku bon. */
export function bnRekap(kini, kunci) { const B = semuaBon(kini); const b = B.find((x) => x.kunci === kunci); return b ? { kunci, nama: b.nama, sisa: Math.max(0, Math.round(b.sisa)), nota: b.sisa > 0 ? bnNotaOrang(kini, kunci, B).map((x) => ({ kunci: x.kunci, tanggal: x.tanggal, sisa: x.sisa })) : [] } : null; }
/** Bagi uang `n` ke nota: yang ditunjuk (tuju, tertua dulu di antaranya) atau — tanpa tujuan — semua nota tertua dulu. Sama dengan fkAlokasi untuk satu pembayaran baru. */
const bnBagi = (N, tuju, n) => { let s = n; const kena = []; (tuju.length ? N.filter((x) => tuju.indexOf(x.kunci) >= 0) : N).forEach((x) => { if (s <= 0) return; const a = Math.min(x.sisa, s); s -= a;
  kena.push({ kunci: x.kunci, tanggal: x.tanggal, ket: x.ket, faktur: x.faktur || '', bayar: a, sisaBaru: x.sisa - a }); }); return kena; };
const bnSebutNota = (xs, th) => xs.map((x) => bnHariTgl(x.tanggal, th)).join(', ');
/**
 * Jumlah yang diketik cocok dengan apa (lembar bayar & Jual "bon lama"). Pilihan kasir (`pilih` = kunci nota) menang; tanpa pilihan, jumlah yang PAS dengan
 * TEPAT SATU nota menunjuk nota itu sendiri (opsi.tanpaOto = kasir mematikannya); pas dengan semua bon = lunas; selain itu tertua dulu seperti buku bon.
 * opsi.diterima = tanggal uang diterima bila BUKAN hari ini: uang hanya bisa menutup nota yang sudah lahir pada tanggal itu.
 * → { n, jenis: kosong|semua|pilih|satu|tertua, tuju: [kunci nota yang ditulis ke untukNota], kena: [{ kunci, tanggal, bayar, sisaBaru }], sisaNota: nota yang
 *   masih terbuka SESUDAHNYA, sisaBaru, total, nota (semua nota terbuka), sisaPilih, pas, tolak (true = tidak boleh disimpan), teks }
 */
export function bnCocok(kini, kunci, nominal, pilih, opsi) {
  const O = opsi || {}; const B = semuaBon(kini); const b = B.find((x) => x.kunci === kunci) || null; const N = b && b.sisa > 0 ? bnNotaOrang(kini, kunci, B) : [];
  const n = Math.round(bnAngka(nominal)); const total = b ? Math.max(0, Math.round(b.sisa)) : 0; const th = hariIniIso(kini).slice(0, 4);
  const pil = (Array.isArray(pilih) ? pilih : []).map(String).filter((k, i, a) => a.indexOf(k) === i && N.some((x) => x.kunci === k));
  const sisaPilih = N.filter((x) => pil.indexOf(x.kunci) >= 0).reduce((a, x) => a + x.sisa, 0);
  const terima = bnIsoSah(O.diterima) && O.diterima < hariIniIso(kini) ? String(O.diterima) : ''; const lahir = (x) => !terima || !bnIsoSah(x.tanggal) || x.tanggal <= terima;
  const hasil = (jenis, tuju, teks, tolak) => { const kena = tolak || !(n > 0) ? [] : bnBagi(N, tuju, n);
    const sisaNota = N.map((x) => { const k = kena.find((y) => y.kunci === x.kunci); return Object.assign({}, x, { sisa: k ? k.sisaBaru : x.sisa }); }).filter((x) => x.sisa > 0);
    return { n, jenis, tuju, kena, sisaNota, sisaBaru: tolak ? total : Math.max(0, total - n), total, nota: N, sisaPilih, pas: !tolak && kena.length > 0 && kena.every((k) => k.sisaBaru <= 0), tolak: !!tolak, teks }; };
  if (!b || !N.length) return hasil('kosong', [], b && b.sisa > 0 ? '' : 'Tidak ada bon yang terbuka.', false);
  if (pil.length) {
    const muda = N.filter((x) => pil.indexOf(x.kunci) >= 0 && !lahir(x));
    if (muda.length) return hasil('pilih', pil, 'Nota ' + bnSebutNota(muda, th) + ' lahir sesudah ' + bnHariTgl(terima, th) + ' — uang yang diterima hari itu tidak bisa untuk nota itu. Ganti notanya atau tanggal uang diterima.', true);
    if (!(n > 0)) return hasil('pilih', pil, 'Ketik jumlah uangnya — nota yang dipilih ' + RP(sisaPilih) + '.', false);
    if (n > sisaPilih) return hasil('pilih', pil, 'Lebih ' + RP(n - sisaPilih) + ' dari nota yang dipilih (' + RP(sisaPilih) + '). Ketuk nota berikutnya, atau kosongkan pilihan supaya menutup yang tertua dulu.', true);
    const dipilih = N.filter((x) => pil.indexOf(x.kunci) >= 0);
    return hasil('pilih', pil, n === sisaPilih ? 'Pas dengan nota ' + bnSebutNota(dipilih, th) + '.' : 'Cicilan untuk nota ' + bnSebutNota(dipilih, th) + ': belum menutup ' + (dipilih.length > 1 ? 'semuanya' : 'nota itu') + '.', false);
  }
  if (!(n > 0)) return hasil('kosong', [], 'Ketuk nota yang dibayar, atau ketik jumlah uangnya.', false);
  if (n > total) return hasil('tertua', [], 'Jumlah ' + RP(n) + ' melebihi semua bonnya (' + RP(total) + ').', true);
  const boleh = N.filter(lahir); const sisaBoleh = boleh.reduce((a, x) => a + x.sisa, 0);
  if (terima && n > sisaBoleh) return hasil('tertua', [], 'Sampai ' + bnHariTgl(terima, th) + ' bonnya baru ' + RP(sisaBoleh) + ' — nota sesudah tanggal itu belum ada waktu uangnya diterima.', true);
  if (n === total && boleh.length === N.length) return hasil('semua', [], 'Pas dengan semua bonnya.', false);
  const pas = boleh.filter((x) => x.sisa === n);
  if (pas.length === 1 && !O.tanpaOto) return hasil('satu', [pas[0].kunci], 'Pas dengan nota ' + bnHariTgl(pas[0].tanggal, th) + '.', false);
  const H = hasil('tertua', [], '', false);
  H.teks = (pas.length > 1 ? 'Pas dengan ' + pas.length + ' nota (' + bnSebutNota(pas, th) + ') — ketuk yang dimaksud. Kalau tidak diketuk, uang' : pas.length === 1 ? 'Uang' : 'Tidak pas dengan satu nota. Uang')
    + ' menutup nota tertua dulu: ' + H.kena.map((k) => bnHariTgl(k.tanggal, th) + ' ' + RP(k.bayar)).join(', ') + '.' + (pas.length ? '' : ' Ketuk nota kalau maksudnya nota lain.');
  return H;
}
/** Pembayaran yang SAMA sudah tercatat: orang, tanggal uang diterima, dan jumlah yang sama (penjaga kembar — 4 pasang di cadangan toko 16 Des). */
export function bnKembar(kunci, tanggal, n) {
  // hanya pembayaran BON yang berdiri sendiri (layar Bon / bon lama sekalian nota). Uang yang terikat ke nota / pesanan / surat jalannya sendiri (dibayar saat
  // beli, uang muka pesanan, bayar di tempat & setoran pengantar) bukan kembaran — angkanya wajar sama dengan nota yang kemudian dibayar di layar Bon
  const terikat = (m) => [m.notaTrxId, m.untukPesanan, m.untukSJ].some((v) => v !== undefined && v !== null && String(v) !== '');
  return ambilPiutangMutasi().filter((m) => m && m.tipe === 'bayar' && !terikat(m) && kunciPelanggan(m.namaPelanggan) === kunci && String(m.tanggal || '') === String(tanggal) && Math.round(Number(m.nominal) || 0) === n);
}
/**
 * BON LAMA DIBAYAR SEKALIAN DENGAN NOTA (layar Jual, owner 16 Des 2026). Pembeli bernama yang masih punya bon terbuka: kasir mencentang nota lama yang ikut
 * dibayar; uangnya dijumlah dengan belanja jadi satu angka TERIMA dan satu struk. Mesin nota TIDAK disentuh — pembayaran bon lama adalah catatan bayar bon
 * biasa (menunjuk nota, susunBayarBon) yang ikut SATU kiriman dengan notanya.
 *   isi     = { untuk: kunci pembeli, nota: [kunci nota pilihan], nominal: ketikan (kosong = persis nota pilihan), sentuh: true sesudah kasir mengubah pilihan }
 *   tagihan = { cara, perlu (yang dibayar sekarang untuk belanja), uang (uang diterima, Tunai) }
 * Nota yang sisanya ≤ batas "kurang bayar receh" (setelan owner, 0 = mati) TERPILIH SENDIRI selama kasir belum mengubah pilihan.
 * Nota baru BON: belanjanya tidak dibayar sekarang — TERIMA = bon lama saja, tunai. Uang diterima kurang dari belanja + bon lama DITOLAK (kasir mengurangi
 * bon lama yang dibayar) — tidak diam-diam menjadikan belanjanya bon baru.
 */
export function bnSekalian(kini, nama, isi, tagihan) {
  const kunci = kunciPelanggan(nama); const T = tagihan || {}; const I = isi && isi.untuk === kunci ? isi : {};
  const C0 = kunci ? bnCocok(kini, kunci, '', [], {}) : null; const N = C0 ? C0.nota : [];
  const kosong = { ada: false, kunci, nota: [], pilih: [], sisaPilih: 0, bayar: 0, caraBon: 'Tunai', belanja: 0, terima: 0, uang: 0, uangNota: 0, kembalian: 0, total: 0, sisaBaru: 0, batas: 0, otomatis: false, tolak: '' };
  if (!N.length) return kosong;
  const batas = Math.max(0, Math.round(Number(aturPelanggan().bonRecehBatas) || 0)); const receh = batas > 0 ? N.filter((x) => x.sisa <= batas).map((x) => x.kunci) : [];
  const pilih = I.sentuh ? (Array.isArray(I.nota) ? I.nota : []).map(String).filter((k, i, a) => a.indexOf(k) === i && N.some((x) => x.kunci === k)) : receh;
  const sisaPilih = N.filter((x) => pilih.indexOf(x.kunci) >= 0).reduce((a, x) => a + x.sisa, 0);
  const ketik = bnKosong(I.nominal) ? null : Math.round(bnAngka(I.nominal)); const bayar = !pilih.length ? 0 : ketik === null ? sisaPilih : Math.max(0, ketik);
  const cara = T.cara; const caraBon = cara === 'QRIS' || cara === 'Transfer' ? cara : 'Tunai';
  const belanja = cara === 'Kredit' ? 0 : Math.max(0, Math.round(Number(T.perlu) || 0)); const terima = belanja + bayar; const uang = cara === 'Tunai' ? Math.max(0, Math.round(Number(T.uang) || 0)) : 0;
  let tolak = '';
  if (pilih.length && !(bayar > 0)) tolak = 'Ketik jumlah bon lama yang dibayar, atau lepas centang notanya';
  else if (bayar > sisaPilih) tolak = 'Bon lama yang dibayar ' + RP(bayar) + ' lebih dari nota yang dicentang (' + RP(sisaPilih) + ') — centang nota berikutnya atau kurangi jumlahnya';
  else if (bayar > 0 && uang > 0 && uang < terima) tolak = 'Uang diterima ' + RP(uang) + ' kurang ' + RP(terima - uang) + ' dari belanja + bon lama (' + RP(terima) + ') — kurangi bon lama yang dibayar, atau betulkan uang yang diterima';
  return { ada: true, kunci, nota: N.map((x) => Object.assign({}, x, { pilih: pilih.indexOf(x.kunci) >= 0, receh: receh.indexOf(x.kunci) >= 0 })), pilih, sisaPilih, bayar, caraBon, belanja, terima, uang,
    uangNota: bayar > 0 && uang > 0 ? Math.max(0, uang - bayar) : uang, kembalian: uang > 0 ? Math.max(0, uang - terima) : 0, total: C0.total, sisaBaru: Math.max(0, C0.total - bayar), batas, otomatis: !I.sentuh && receh.length > 0, tolak };
}
/** Dokumen pembayaran bon lama yang ikut kiriman nota trxId. {dokumen: []} bila tidak ada yang dibayar · {tolak} · {dokumen, bukti, bayar, sisaBaru, ringkas}.
 *  Penjaga kembar tidak dipakai di sini: pembayaran ini menunjuk nota, dan nota yang sudah dibayar tidak lagi terbuka untuk dicentang. */
export function susunBayarSekalian(kini, nama, isi, tagihan, w, trxId) {
  const S = bnSekalian(kini, nama, isi, tagihan); if (!S.ada || !(S.bayar > 0)) return S.ada && S.tolak ? { tolak: S.tolak } : { dokumen: [], bayar: 0 };
  if (S.tolak) return { tolak: S.tolak };
  const r = susunBayarBon(kini, S.kunci, S.bayar, S.caraBon, 'Dibayar sekalian nota', '', w, [], { untukNota: S.pilih, yakinKembar: true }); if (r.tolak) return { tolak: r.tolak };
  r.dokumen[0].data.bersamaNota = String(trxId);
  return { dokumen: r.dokumen, bukti: r.bukti, bayar: S.bayar, terima: S.terima, sisaBaru: r.bukti.sisaBaru, ringkas: 'bon lama dibayar ' + RP(S.bayar) + (r.bukti.sisaBaru > 0 ? ' (sisa bon lama ' + RP(r.bukti.sisaBaru) + ')' : ' (bon lama LUNAS)') };
}
/** untukFaktur (B2, owner 17 Nov): nomor-nomor faktur yang DIPILIH dibayar — kosong = tertua dulu. Hanya faktur orang ini yang masih terbuka; nominal ≤ sisa
 *  faktur pilihan (kelebihannya tidak diam-diam pindah ke faktur lain: owner/kasir memilih ulang atau mengosongkan pilihan).
 *  opsi (owner 16 Des 2026): { untukNota: [kunci nota pilihan], diterima: 'YYYY-MM-DD' (hari uang diterima; kosong = hari ini), staf: true bila bukan owner
 *  (batas mundur setelan owner berlaku), yakinKembar: true sesudah kasir menjawab "ya, ini pembayaran kedua" }. → + bukti (bahan struk bukti bayar). */
export function susunBayarBon(kini, kunci, nominal, cara, catatan, pengantar, w, untukFaktur, opsi) {
  const O = opsi || {};
  const b = semuaBon(kini).find((x) => x.kunci === kunci); if (!b) return { tolak: 'Nama itu tidak ada di buku bon' };
  if (b.status === 'lebih') return { tolak: ntTampil(b.nama) + ': ' + kalimatLebih(pecahLebih(b)) + '. Tidak ada bon untuk dibayar.' }; const n = Math.round(bnAngka(nominal));
  if (!(n > 0)) return { tolak: 'Ketik jumlah yang dibayar' }; if (n > b.sisa) return { tolak: 'Pembayaran ' + RP(n) + ' melebihi sisa bonnya (' + RP(b.sisa) + ') — kalau memang lebih, catat sisanya sebagai penjualan biasa, bukan pembayaran bon' };
  // tanggal uang diterima: hari ini, atau mundur (catatan susulan)
  const terima = bnKosong(O.diterima) ? w.tanggal : String(O.diterima).trim(); const susulan = terima !== w.tanggal;
  if (susulan) {
    if (!bnIsoSah(terima) || !isFinite(hariKe(terima))) return { tolak: 'Tanggal uang diterima tidak terbaca — pilih ulang' };
    if (terima > w.tanggal) return { tolak: 'Tanggal uang diterima tidak boleh sesudah hari ini' };
    const mundur = hariKe(w.tanggal) - hariKe(terima); const maks = aturPelanggan().bonMundurStaf;
    if (O.staf && mundur > maks) return { tolak: (maks > 0 ? 'Karyawan mencatat uang yang diterima paling lama ' + maks + ' hari ke belakang' : 'Karyawan hanya mencatat uang yang diterima hari ini') + ' (aturan owner) — yang lebih lama dicatat owner' };
    const kc = tolakKunciTanggal(terima); if (kc) return { tolak: kc };
  }
  // owner 24 Nov 2026: Transfer = masuk rekening tanpa MDR (kantongBayar mesin)
  const c = cara === 'QRIS' || cara === 'Transfer' ? cara : 'Tunai'; const data = { id: w.idUnik(), tipe: 'bayar', namaPelanggan: b.nama, nominal: n, tanggal: terima, jam: susulan ? '' : w.jam, caraBayar: c, catatan: String(catatan || '').trim(), dicatatDi: 'sistem' };
  if (susulan) { data.susulan = true; data.dicatatTanggal = w.tanggal; data.dicatatJam = w.jam; }
  if (!bnKosong(pengantar) && kunciPelanggan(pengantar) !== kunci) data.dibawaOleh = String(pengantar).trim();
  const pilih = (Array.isArray(untukFaktur) ? untukFaktur : []).map(String).filter((x, i, a) => x && a.indexOf(x) === i);
  const pilN = (Array.isArray(O.untukNota) ? O.untukNota : []).map(String).filter((x, i, a) => x && a.indexOf(x) === i);
  if (pilih.length && pilN.length) return { tolak: 'Pilih faktur ATAU nota yang dibayar, jangan keduanya' };
  if (pilih.length) {
    const buka = fkTerbukaOrang(kini, kunci); const asing = pilih.filter((no) => !buka.some((f) => f.no === no)); if (asing.length) return { tolak: 'Faktur ' + asing.join(', ') + ' bukan faktur terbuka ' + ntTampil(b.nama) + ' — pilih ulang' };
    const sisaPilih = buka.filter((f) => pilih.indexOf(f.no) >= 0).reduce((a, f) => a + f.sisa, 0);
    if (n > sisaPilih) return { tolak: 'Pembayaran ' + RP(n) + ' melebihi sisa faktur yang dipilih (' + RP(sisaPilih) + ') — tambah faktur yang dipilih, atau kosongkan pilihan supaya menutup yang tertua dulu' };
    data.untukFaktur = pilih;
  }
  // bayar menunjuk nota: hanya nota orang ini yang masih terbuka; lebih dari sisa nota pilihan DITOLAK (uang tidak pindah diam-diam ke nota lain)
  const C = bnCocok(kini, kunci, n, pilN, { diterima: susulan ? terima : '', tanpaOto: true });
  if (pilN.length) { const asing = pilN.filter((k) => !C.nota.some((x) => x.kunci === k)); if (asing.length) return { tolak: 'Nota yang dipilih sudah tidak terbuka di buku bon ' + ntTampil(b.nama) + ' — pilih ulang' }; }
  if (!pilih.length && C.tolak) return { tolak: C.teks };
  if (pilN.length) data.untukNota = pilN;
  // penjaga kembar: orang, tanggal, dan jumlah yang sama sudah tercatat → tanya dulu (dua ketukan)
  const K = bnKembar(kunci, terima, n);
  if (K.length && !O.yakinKembar) { const j = bnJamBaku(K[K.length - 1].jam).slice(0, 5);
    return { tolak: 'Pembayaran ' + RP(n) + ' a.n. ' + ntTampil(b.nama) + ' untuk ' + (susulan ? formatTanggal(terima) : 'hari ini') + ' SUDAH tercatat' + (j ? ' jam ' + j.replace(':', '.') : '') + (K.length > 1 ? ' (' + K.length + ' kali)' : '') + '. Kalau ini memang pembayaran lain, ketuk sekali lagi', perluYakin: true, kembar: true }; }
  const sisaBaru = b.sisa - n; const tutup = kalimatBayarTutup(c, terima, susulan ? formatTanggal(terima) : '');
  const bukti = { idMutasi: data.id, kunci, nama: b.nama, nominal: n, cara: c, tanggal: terima, susulan, dicatatTanggal: w.tanggal, dicatatJam: w.jam, sisaSebelum: Math.round(b.sisa), sisaBaru: Math.max(0, Math.round(sisaBaru)),
    kena: pilih.length ? [] : C.kena, sisaNota: pilih.length ? [] : C.sisaNota.map((x) => ({ kunci: x.kunci, tanggal: x.tanggal, sisa: x.sisa })), dibawaOleh: data.dibawaOleh || '' };
  return { dokumen: [{ koleksi: 'piutangMutasi', data }], sisaBaru, bukti, patch: { kabar: (sisaBaru <= 0 ? ntTampil(b.nama) + ' LUNAS. Pembayaran ' + RP(n) + ' dicatat' : 'Pembayaran ' + RP(n) + ' dicatat — sisa bon ' + ntTampil(b.nama) + ' sekarang ' + RP(sisaBaru) + ', belum lunas')
    + (susulan ? ' · catatan SUSULAN: uang masuk kas ' + formatTanggal(terima) + ', bukan hari ini' : '') + ' · ' + (c === 'Tunai' ? 'laci' : 'rekening') + ' bertambah, laba tidak berubah (sudah dihitung waktu berasnya dijual)' + (tutup ? '; ' + tutup : '') + (data.dibawaOleh ? ' · dibawa ' + data.dibawaOleh : '') + '.', kabarAwas: false } };
}
/**
 * Paket F2 (owner 8 Okt 2026): piutang yang sudah DIHAPUS dari buku ternyata dibayar. Hapus buku lama tidak disentuh (jejaknya permanen) — dibalik dengan catatan
 * hapus buku BERNILAI MINUS (mesin menjumlah nominal apa adanya: beku.js hitungPiutang `dihapus` & hitungLabaBersihRentang `hapusBuku`; Laporan lpJalanBon membuka
 * lagi bon yang ditutupnya) + pembayaran biasa, SATU kiriman: sisa bon tetap, kas bertambah, laba bulan ini naik sebesar itu (pemulihan piutang). Kalau
 * pembayarannya SUDAH tercatat (status 'lebih' — "dibayar padahal sudah dihapus", mis. dari HP kasir) cukup hapus bukunya yang dibalik, tanpa pembayaran kedua.
 */
export function susunBayarSesudahHapus(kini, kunci, nominal, cara, catatan, w, yakin) {
  const b = semuaBon(kini).find((x) => x.kunci === kunci); if (!b) return { tolak: 'Nama itu tidak ada di buku bon' };
  const dihapus = Math.round(b.dihapus || 0); if (!(dihapus > 0)) return { tolak: 'Belum ada bon ' + ntTampil(b.nama) + ' yang dihapus dari buku — catat pembayarannya seperti biasa' };
  const sudah = b.status === 'lebih' ? Math.round(b.lebihHapus || 0) : 0;
  if (b.status === 'lebih' && !(sudah > 0)) return { tolak: ntTampil(b.nama) + ': ' + kalimatLebih(pecahLebih(b)) + '. Tidak ada hapus buku yang terbayar.' };
  const n = Math.round(bnAngka(nominal)); if (!(n > 0)) return { tolak: sudah > 0 ? 'Ketik jumlah hapus buku yang dibalik' : 'Ketik jumlah yang dibayar' };
  const maks = sudah > 0 ? Math.min(sudah, dihapus) : dihapus;
  if (n > maks) return { tolak: sudah > 0 ? 'Yang dibayar padahal sudah dihapus ' + RP(maks) + ' — paling banyak sebesar itu' : 'Yang pernah dihapus dari buku a.n. ' + ntTampil(b.nama) + ' ' + RP(maks) + ' — paling banyak sebesar itu' + (b.sisa > 0 ? '; sisanya catat sebagai pembayaran bon biasa' : '') };
  const c = cara === 'QRIS' || cara === 'Transfer' ? cara : 'Tunai'; const ket = String(catatan || '').trim().slice(0, 60);
  if (!yakin) return { tolak: (sudah > 0 ? 'Balik hapus buku ' + RP(n) + ' a.n. ' + ntTampil(b.nama) + ' (uangnya sudah tercatat)?' : RP(n) + ' dari bon ' + ntTampil(b.nama) + ' yang dulu dihapus dibayar ' + (c === 'QRIS' ? 'lewat QRIS' : c === 'Transfer' ? 'lewat transfer' : 'tunai') + '?')
    + ' Hapus buku lama TETAP ada; dibalik dengan catatan baru — laba bulan ini naik ' + RP(n) + '. Ketuk sekali lagi', perluYakin: true };
  const dokumen = [{ koleksi: 'piutangMutasi', data: { id: w.idUnik(), tipe: 'hapusBuku', namaPelanggan: b.nama, nominal: -n, alasan: 'hapus buku dibalik — dibayar sesudah dihapus' + (ket ? ' · ' + ket : ''), balikHapus: true, tanggal: w.tanggal, jam: w.jam, dicatatDi: 'sistem' } }];
  if (!(sudah > 0)) dokumen.push({ koleksi: 'piutangMutasi', data: { id: w.idUnik(), tipe: 'bayar', namaPelanggan: b.nama, nominal: n, tanggal: w.tanggal, jam: w.jam, caraBayar: c, catatan: 'dibayar sesudah dihapus buku' + (ket ? ' · ' + ket : ''), dicatatDi: 'sistem' } });
  const tutup = sudah > 0 ? '' : kalimatBayarTutup(c, w.tanggal);
  return { dokumen, patch: { kabar: (sudah > 0 ? 'Hapus buku ' + RP(n) + ' a.n. ' + ntTampil(b.nama) + ' dibalik — uangnya sudah tercatat sebelumnya. ' : RP(n) + ' dari bon ' + ntTampil(b.nama) + ' yang dulu dihapus diterima · ' + (c === 'Tunai' ? 'laci' : 'rekening') + ' bertambah. ')
    + 'Laba bulan ini naik ' + RP(n) + ' (hapus buku dibalik); catatan hapus buku lama tetap ada' + (tutup ? '; ' + tutup : '') + '.', kabarAwas: false } };
}
/** Hapus buku — bukan uang masuk, kerugian bulan ini, permanen: alasan wajib + dua ketukan. */
export function susunHapusBon(kini, kunci, nominal, alasan, w, yakin) {
  const b = semuaBon(kini).find((x) => x.kunci === kunci); if (!b) return { tolak: 'Nama itu tidak ada di buku bon' };
  if (b.status === 'lebih') return { tolak: ntTampil(b.nama) + ': ' + kalimatLebih(pecahLebih(b)) + '. Tidak ada bon untuk dihapus dari buku.' }; const n = Math.round(bnAngka(nominal));
  if (!(n > 0)) return { tolak: 'Ketik jumlah yang dihapus dari buku' }; if (n > b.sisa) return { tolak: 'Hapus buku ' + RP(n) + ' melebihi sisa bonnya (' + RP(b.sisa) + ') — maksimal sebesar sisanya' }; if (bnKosong(alasan)) return { tolak: 'Alasannya wajib — jejak ini permanen dan dibaca lagi bertahun-tahun ke depan' };
  if (!yakin) return { tolak: 'Hapus ' + RP(n) + ' dari buku a.n. ' + ntTampil(b.nama) + '? BUKAN uang masuk — kas tidak berubah; dicatat sebagai KERUGIAN bulan ini dan tidak bisa dibatalkan. Ketuk sekali lagi', perluYakin: true };
  const data = { id: w.idUnik(), tipe: 'hapusBuku', namaPelanggan: b.nama, nominal: n, alasan: String(alasan).trim(), tanggal: w.tanggal, jam: w.jam, dicatatDi: 'sistem' };
  return { dokumen: [{ koleksi: 'piutangMutasi', data }], patch: { kabar: 'Dihapus dari buku ' + RP(n) + ' a.n. ' + ntTampil(b.nama) + ' (' + data.alasan + '). Kas tidak berubah; kerugiannya masuk laporan bulan ini.' + (b.sisa - n <= 0 ? ' Bonnya kini nol.' : ' Sisa bon ' + RP(b.sisa - n) + '.'), kabarAwas: false } };
}

// ==================== PIUTANG PER NOTA, JATUH TEMPO & HARI TAGIH (owner 26 Nov 2026, sensus 1c A105 · B29 · B30 · B31 — "paket saran") ====================
// Mesin beku (hitungPiutang) menghitung umur PER ORANG dari bon tertua dan TIDAK diubah. Di sini sisa tiap orang dibagi ke NOTA-nya yang masih terbuka — pembagian
// yang SAMA dengan buku bon (rincianBelumLunas: retur memadamkan nota asalnya, pembayaran & hapus buku bon tertua dulu, pembayaran beralamat faktur dulu) — lalu
// tiap nota diberi jatuh tempo: faktur = jatuh tempo fakturnya; nota bon lain = tanggal nota + tempo di kartu pelanggan, kosong = "waktunya ditagih" (Pelanggan ›
// Atur, bawaan 14 hari — angka yang sama dengan status "waktunya ditagih", jadi papan tagih & jatuh tempo per nota tidak saling membantah). Saldo awal = satu
// "nota" bertanggal saldo awalnya (saldo pembuka tutup buku bertanggal bon tertua orang itu: bon tahun lalu terbaca SATU nota — tanggal bon mudanya tidak dibawa).
// Σ sisa nota tiap orang WAJIB = sisa mesin orang itu; kalau tidak, orangnya disebut (tidakMenutup) dan totalnya tetap total mesin.
export const PN_KELOMPOK = [['lewat', 'Lewat jatuh tempo'], ['hariIni', 'Jatuh tempo hari ini'], ['minggu', 'Jatuh tempo 7 hari ke depan'], ['nanti', 'Belum jatuh tempo'], ['tanpa', 'Tanpa tanggal']];
const pnIsoSah = (t) => /^\d{4}-\d\d-\d\d$/.test(String(t || ''));
/** Tempo nota bon (bukan faktur) seorang pelanggan: tempo di kartunya → "waktunya ditagih". */
export function pnTempo(nama) { const c = fkKartu(nama); const n = c ? fkHariSah(c.tempoHari) : null; return n === null ? { hari: aturPelanggan().tagihHari, sumber: 'tagih' } : { hari: n, sumber: 'kartu' }; }
/** Status satu jatuh tempo terhadap iso: lewat · hariIni · minggu (besok … +6 hari) · nanti · tanpa. */
export const pnStatus = (jt, iso) => (!pnIsoSah(jt) ? 'tanpa' : jt < iso ? 'lewat' : jt === iso ? 'hariIni' : hariKe(jt) - hariKe(iso) <= 6 ? 'minggu' : 'nanti');
/** Semua nota bon yang masih terbuka (sisa > 0), dengan jatuh tempo & statusnya. semua = semuaBon(kini) bila sudah dihitung. */
export function pnNota(kini, semua) {
  const iso = hariIniIso(kini); const B = semua || semuaBon(kini); const baris = {}; ambilPenjualan().forEach((p) => { baris[String(p.id)] = p; });
  const fk = {}; fkSemua(kini).forEach((f) => { if (f.kredit && f.berlaku) (f.baris || []).forEach((p) => { fk[String(p.id)] = f; }); });
  const nota = []; const tidakMenutup = [];
  B.filter((b) => b.sisa > 0).forEach((b) => { const per = {}; const T = pnTempo(b.nama); let jml = 0;
    b.buka.forEach((r) => { const p = r.idTrx !== null && r.idTrx !== undefined ? baris[String(r.idTrx)] : null; const f = p ? fk[String(p.id)] || null : null; const k = p ? 'n:' + kunciNota(p) : 'sa:' + String(r.idMutasi || r.tanggal || '');
      const x = per[k] || (per[k] = { kunci: k, orang: b.kunci, nama: b.nama, tanggal: String(r.tanggal || ''), sisa: 0, nominal: 0, ket: r.ket || (p ? 'Belanja' : 'Saldo awal'), saldoAwal: !p, faktur: f ? f.no : '', jatuhTempo: '', tempo: f ? f.tempoHari : T.hari, sumberTempo: f ? 'faktur' : T.sumber });
      x.sisa += Number(r.sisa) || 0; x.nominal += Number(r.nominal) || 0; jml += Number(r.sisa) || 0;
      if (f) x.jatuhTempo = String(f.jatuhTempo || ''); else if (pnIsoSah(x.tanggal)) x.jatuhTempo = new Date((hariKe(x.tanggal) + T.hari) * 86400000).toISOString().slice(0, 10); });
    if (Math.abs(jml - b.sisa) >= 0.5) tidakMenutup.push({ kunci: b.kunci, nama: b.nama, sisa: b.sisa, nota: jml, selisih: b.sisa - jml });
    Object.keys(per).forEach((k) => { const x = per[k]; x.sisa = Math.round(x.sisa * 100) / 100; x.status = pnStatus(x.jatuhTempo, iso); x.hariLewat = x.status === 'lewat' ? hariKe(iso) - hariKe(x.jatuhTempo) : 0;
      x.hariLagi = x.status === 'minggu' || x.status === 'nanti' ? hariKe(x.jatuhTempo) - hariKe(iso) : 0; nota.push(x); }); });
  nota.sort((a, b) => String(a.jatuhTempo || '9999').localeCompare(String(b.jatuhTempo || '9999')) || b.sisa - a.sisa);
  return { iso, nota, tidakMenutup, total: B.filter((b) => b.sisa > 0).reduce((a, b) => a + b.sisa, 0) };
}
/**
 * Piutang dipecah PER NOTA: lewat · hari ini · 7 hari ke depan · belum jatuh tempo · tanpa tanggal (+ lewat dibagi umur keterlambatan memakai batas kelompok umur
 * owner). Σ kelompok = total mesin bila semua orang menutup; kalau tidak, `menutup` = false dan selisihnya disebut.
 */
export function pnRingkas(kini, semua) {
  const N = pnNota(kini, semua); const kel = PN_KELOMPOK.map(([id, label]) => { const isi = N.nota.filter((x) => x.status === id); return { id, label, n: isi.length, orang: isi.map((x) => x.orang).filter((o, i, a) => a.indexOf(o) === i).length, rp: isi.reduce((a, x) => a + x.sisa, 0), isi }; });
  const jumlah = kel.reduce((a, k) => a + k.rp, 0); const umur = kelompokUmur(aturPelanggan().umurBatas).map((e) => { const isi = N.nota.filter((x) => x.status === 'lewat' && x.hariLewat >= Math.max(1, e.dari) && x.hariLewat <= e.sampai); return { id: e.id, label: 'lewat ' + e.label, n: isi.length, rp: isi.reduce((a, x) => a + x.sisa, 0) }; });
  const g = (id) => kel.find((k) => k.id === id);
  return { iso: N.iso, nota: N.nota, kelompok: kel, umurLewat: umur, total: N.total, jumlah, menutup: !N.tidakMenutup.length && Math.abs(jumlah - N.total) < 0.5, tidakMenutup: N.tidakMenutup, selisih: Math.round((N.total - jumlah) * 100) / 100,
    lewat: g('lewat').rp, hariIni: g('hariIni').rp, minggu: g('minggu').rp, nanti: g('nanti').rp, tanpa: g('tanpa').rp, jatuhSampaiMinggu: g('lewat').rp + g('hariIni').rp + g('minggu').rp };
}
// ---------- HARI TAGIH TETAP (A105) ----------
// Owner memilih SATU hari tagih per minggu (Pelanggan › Atur, bawaan Sabtu; -1 = mati). Pada hari itu Papan tagih membuka "Tagih hari ini": orang yang punya
// nota jatuh tempo SAMPAI hari itu, atau janji bayarnya lewat / jatuh hari itu. Hari lain: hari tagih berikutnya + siapa yang akan ditagih saat itu.
// Satu sumber angka: aturPelanggan().hariTagih (bawaan Sabtu = 5 di ATUR_PELANGGAN_BAWAAN; Senin = 0, sama dengan hariMingguKe).
export function pnHariTagih(kini, semua) {
  const iso = hariIniIso(kini); const A = aturPelanggan(); const h = Number(A.hariTagih);
  if (!(h >= 0 && h <= 6)) return { nyala: false, iso, teks: 'Hari tagih tetap mati (Pelanggan › Atur)', daftar: [], rp: 0 };
  const geser = (h - hariMingguKe(iso) + 7) % 7; const berikut = new Date((hariKe(iso) + geser) * 86400000).toISOString().slice(0, 10);
  const B = semua || semuaBon(kini); const N = pnNota(kini, B); const per = {};
  N.nota.forEach((x) => { if (!pnIsoSah(x.jatuhTempo) || x.jatuhTempo > berikut) return; const o = per[x.orang] || (per[x.orang] = { kunci: x.orang, nama: x.nama, rp: 0, nNota: 0, tertua: x.jatuhTempo, janji: '' }); o.rp += x.sisa; o.nNota += 1; if (x.jatuhTempo < o.tertua) o.tertua = x.jatuhTempo; });
  B.forEach((b) => { if (!(b.sisa > 0) || !b.tagih || !b.tagih.janji || (b.status !== 'janjiLewat' && b.status !== 'menunggu') || b.tagih.janji > berikut) return; const o = per[b.kunci] || (per[b.kunci] = { kunci: b.kunci, nama: b.nama, rp: 0, nNota: 0, tertua: '', janji: '' }); o.janji = b.tagih.janji; });
  const sisaOrang = {}; B.forEach((b) => { sisaOrang[b.kunci] = b; });
  const daftar = Object.keys(per).map((k) => Object.assign(per[k], { sisa: sisaOrang[k] ? sisaOrang[k].sisa : per[k].rp, kontak: sisaOrang[k] ? sisaOrang[k].kontak : '', status: sisaOrang[k] ? sisaOrang[k].status : '' }))
    .sort((a, b) => String(a.tertua || a.janji).localeCompare(String(b.tertua || b.janji)) || b.rp - a.rp);
  const rp = daftar.reduce((a, o) => a + o.rp, 0); const nama = HARI_PANJANG[h];
  return { nyala: true, iso, hari: h, nama, hariIni: geser === 0, berikut, lagi: geser, daftar, rp,
    teks: geser === 0 ? 'Hari ini hari tagih (' + nama + ') · ' + (daftar.length ? daftar.length + ' orang · ' + RP(rp) + ' jatuh tempo sampai hari ini' : 'tidak ada bon yang jatuh tempo') : 'Hari tagih berikutnya ' + nama + ' ' + formatTanggal(berikut) + ' (' + geser + ' hari lagi) · ' + (daftar.length ? daftar.length + ' orang · ' + RP(rp) + ' jatuh tempo sampai hari itu' : 'belum ada bon yang jatuh tempo sampai hari itu') };
}

// ==================== B35 · PERKIRAAN PELANGGAN YANG BAKAL TELAT BAYAR (owner 27 Nov 2026, paket sisa sensus) ====================
// Keputusan owner (AskUserQuestion 27 Nov 2026): dicap "biasanya telat" kalau PALING SEDIKIT 2 DARI 3 BON TERAKHIRNYA yang lunas dibayar SESUDAH jatuh tempo —
// pola yang sama dengan "kebiasaan bayar" pemasok (3 kedatangan terakhir); satu kali telat belum cukup. Jatuh tempo bon lama = aturan yang SAMA dengan piutang
// per nota (pnNota): faktur = jatuh tempo fakturnya; bon lain = tanggal nota + tempo di kartu pelanggan, kosong = "waktunya ditagih" (pnTempo). Bon yang lunas
// dihitung lewat jalanTutupBon (urutan potong buku bon); yang ditutup hapus buku / retur / catatan lain, saldo awal (tanggal perkiraan), dan bon yang dibayar
// di meja saat beli (bukan bon yang ditagih) tidak ikut. Hasilnya PERKIRAAN, bukan vonis: dipakai menagih lebih awal.
export const PN_TELAT_TIGA = 3, PN_TELAT_MIN = 2;
export const PN_RUMUS_TELAT = 'Diperkirakan telat = paling sedikit 2 dari 3 bon terakhirnya yang lunas dibayar sesudah jatuh tempo (tanggal nota + tempo kartu pelanggan, kosong = "waktunya ditagih"; faktur = jatuh tempo fakturnya)';
/** Riwayat bayar tiap pelanggan: bon yang lunas lewat PEMBAYARAN, terbaru dulu → { kunci: { kunci, nama, bon: [{ tanggal, jatuhTempo, lunas, telat, telatHari }], tiga, nTelat, biasaTelat, rataTelat } }. */
export function pnKebiasaanBayar(kini) {
  const beli = bnSaatBeli(); const fk = {}; fkSemua(kini).forEach((f) => { if (f.kredit && f.berlaku) (f.baris || []).forEach((p) => { fk[String(p.id)] = f; }); });
  const out = {};
  hitungPiutang().forEach((d) => { const T = pnTempo(d.nama); const bon = [];
    jalanTutupBon(d, beli).forEach((b) => {
      if (!b.lunas || b.saldoAwal || !(b.nominal > 1e-6) || !b.lunasTanggal || !tglSahBon(b.tanggal) || !b.potong.length) return;
      if (b.potong.some((p) => p.jenis !== 'bayar') || b.potong.every((p) => p.beli)) return;   // ditutup hapus buku / retur / lain, atau lunas di meja saat beli
      const f = b.idTrx !== null && b.idTrx !== undefined ? fk[String(b.idTrx)] : null;
      const jt = f && pnIsoSah(f.jatuhTempo) ? String(f.jatuhTempo) : new Date((hariKe(b.tanggal) + T.hari) * 86400000).toISOString().slice(0, 10);
      const telatHari = hariKe(b.lunasTanggal) - hariKe(jt); bon.push({ tanggal: b.tanggal, jatuhTempo: jt, lunas: b.lunasTanggal, nominal: b.nominal, telat: telatHari > 0, telatHari: Math.max(0, telatHari) }); });
    bon.sort((a, b) => b.lunas.localeCompare(a.lunas) || b.tanggal.localeCompare(a.tanggal));
    const tiga = bon.slice(0, PN_TELAT_TIGA); const nTelat = tiga.filter((x) => x.telat).length; const telat = tiga.filter((x) => x.telat);
    out[d.kunci] = { kunci: d.kunci, nama: d.nama, bon, tiga, n: tiga.length, nTelat, biasaTelat: nTelat >= PN_TELAT_MIN, tempo: T.hari, sumberTempo: T.sumber,
      rataTelat: telat.length ? telat.reduce((a, x) => a + x.telatHari, 0) / telat.length : null }; });
  return out;
}
/**
 * Bon terbuka yang BELUM jatuh tempo milik pelanggan yang biasanya telat → "diperkirakan telat" (bisa ditagih lebih awal). Yang sudah lewat jatuh tempo tetap di
 * kelompok "Lewat jatuh tempo" (pnRingkas) — disebut jumlahnya di sini, tidak dihitung dua kali. Pelanggan berbon tanpa satu pun bon lunas lewat pembayaran = belum
 * bisa diperkirakan (disebut). semua = semuaBon(kini) bila sudah dihitung.
 */
export function pnPerkiraanTelat(kini, semua) {
  const iso = hariIniIso(kini); const N = pnNota(kini, semua); const K = pnKebiasaanBayar(kini); const per = {}; const tanpa = {}; let nLewatBiasa = 0, rpLewatBiasa = 0;
  N.nota.forEach((x) => { const k = K[x.orang]; if (!k || !k.n) { tanpa[x.orang] = (tanpa[x.orang] || 0) + x.sisa; return; } if (!k.biasaTelat) return;
    if (x.status === 'lewat') { nLewatBiasa += 1; rpLewatBiasa += x.sisa; return; } if (x.status === 'tanpa') return;
    const o = per[x.orang] || (per[x.orang] = { kunci: x.orang, nama: x.nama, rp: 0, nNota: 0, jatuhTerdekat: x.jatuhTempo, nTelat: k.nTelat, n: k.n, rataTelat: k.rataTelat, tempo: k.tempo, tiga: k.tiga, tujuan: { ke: 'pelanggan', keluarga: 'bon', orang: x.orang } });
    o.rp += x.sisa; o.nNota += 1; if (x.jatuhTempo < o.jatuhTerdekat) o.jatuhTerdekat = x.jatuhTempo; });
  const daftar = Object.keys(per).map((k) => per[k]).map((o) => Object.assign(o, { rp: Math.round(o.rp * 100) / 100, hariLagi: hariKe(o.jatuhTerdekat) - hariKe(iso),
    kalimat: o.nTelat + ' dari ' + o.n + ' bon terakhir lunas lewat jatuh tempo' + (o.rataTelat !== null ? ' (rata-rata telat ' + satuKoma(o.rataTelat) + ' hari)' : '') + ' · jatuh tempo terdekat ' + formatTanggal(o.jatuhTerdekat) }))
    .sort((a, b) => a.jatuhTerdekat.localeCompare(b.jatuhTerdekat) || b.rp - a.rp);
  const rp = daftar.reduce((a, o) => a + o.rp, 0); const nTanpa = Object.keys(tanpa).length;
  return { iso, daftar, n: daftar.length, rp, nLewatBiasa, rpLewatBiasa, nTanpaRiwayat: nTanpa, rpTanpaRiwayat: Object.keys(tanpa).reduce((a, k) => a + tanpa[k], 0), rumus: PN_RUMUS_TELAT,
    kalimat: (daftar.length ? daftar.length + ' orang · ' + RP(rp) + ' belum jatuh tempo tapi diperkirakan telat — tagih lebih awal' : 'Tidak ada bon belum jatuh tempo milik pelanggan yang biasanya telat')
      + (nTanpa ? ' · ' + nTanpa + ' pelanggan berbon belum bisa diperkirakan (belum pernah melunasi bon)' : '') };
}

// ==================== P1 · LAMA PIUTANG (DSO) dalam hari penjualan bon (owner 27 Nov 2026, sensus ulang 27 Nov A116) ====================
// Beda dengan tertagihBon (rata-rata hari bon yang SUDAH lunas): DSO memasukkan bon yang BELUM lunas. Piutang berjalan = Σ sisa bon > 0 buku bon mesin (hitungPiutang
// per tanggal — angka yang sama dengan Neraca); penjualan bon = baris nota Kredit di buku bon yang sama (jenis 'jual') DIKURANGI uang yang dibayar di meja saat beli (PBP-5), 30 hari sampai tanggal itu (dipendekkan bila
// catatan toko / tahun buku baru mulai sesudahnya — disebut). Saldo awal & saldo pembuka bukan penjualan bon. Tanpa penjualan bon = belum bisa dihitung, bukan 0.
export const PN_DSO_HARI = 30;
export const PN_RUMUS_DSO = 'Lama piutang (DSO) = piutang berjalan (semua bon yang belum lunas, buku bon) ÷ rata-rata penjualan bon per hari (tanpa uang yang dibayar di meja saat beli), ' + PN_DSO_HARI + ' hari terakhir';
/** DSO pada satu tanggal (akhir hari itu). */
export function pnDsoPada(t) {
  const P = hitungPiutang(t); let piutang = 0, nOrang = 0, jual = 0, nJual = 0, meja = 0, nMeja = 0; const beli = bnSaatBeli();
  let mulai = tambahHari(t, -(PN_DSO_HARI - 1)); let sebab = ''; const p = catatanPertama(); const era = eraBuku();
  if (p && p > mulai) { mulai = p; sebab = 'catatan toko mulai ' + formatTanggal(p); }
  if (era !== null && (era + 1) + '-01-01' > mulai) { mulai = (era + 1) + '-01-01'; sebab = 'tahun ' + era + ' sudah tutup buku'; }
  P.forEach((d) => { if (d.sisa > 0) { piutang += d.sisa; nOrang += 1; } d.mutasi.forEach((m) => { if (m.jenis === 'jual' && String(m.tanggal || '') >= mulai && String(m.tanggal || '') <= t) { jual += Number(m.nominal) || 0; nJual += 1; } else if (m.jenis === 'bayar' && beli.has(String(m.idMutasi)) && String(m.tanggal || '') >= mulai && String(m.tanggal || '') <= t) { meja += Number(m.nominal) || 0; nMeja += 1; } }); });
  jual = Math.max(0, jual - meja);   // PBP-5: uang yang dibayar di meja saat beli bukan penjualan bon (sama dengan tertagihBon & usul batas bon)
  const hari = mulai <= t ? hariKe(t) - hariKe(mulai) + 1 : 0; const perHari = hari > 0 ? jual / hari : 0;
  return { t, piutang, nOrang, jual, nJual, meja, nMeja, mulai, hari, perHari, dso: perHari > 0 ? piutang / perHari : null, pendek: hari < PN_DSO_HARI ? sebab : '' };
}
/** DSO hari ini + tren per minggu: akhir tiap minggu toko (Minggu) n − 1 minggu terakhir, lalu hari ini. Bersama rata-rata hari bon tertagih (bon yang sudah lunas). */
export function pnDso(kini, n) {
  const iso = hariIniIso(kini); const N = Math.max(2, Math.min(12, n || 8)); const dow = (new Date(iso + 'T00:00:00Z').getUTCDay() + 6) % 7; const mingguLalu = tambahHari(iso, -dow - 1);
  const titik = []; for (let i = N - 2; i >= 0; i--) titik.push(tambahHari(mingguLalu, -7 * i)); titik.push(iso); const p = catatanPertama();
  const deret = titik.map((t) => Object.assign(p && t < p ? { t, sebelum: true, dso: null, piutang: null } : pnDsoPada(t), { label: t === iso ? 'hari ini' : formatTanggal(t).replace(/ \d{4}$/, ''), hariIni: t === iso }));
  const D = deret[deret.length - 1]; const L = deret.length > 1 ? deret[deret.length - 2] : null; const T = tertagihBon(kini);
  const beda = L && L.dso !== null && D.dso !== null ? D.dso - L.dso : null;
  return { iso, kini: D, lalu: L, deret, beda, rumus: PN_RUMUS_DSO, tertagih: { keadaan: T.keadaan, rataHari: T.rataHari, rataTeks: T.rataTeks, hari: T.hari }, tujuan: { ke: 'pelanggan', keluarga: 'bon' },
    kalimat: D.dso === null ? (D.piutang > 0 ? 'Lama piutang belum bisa dihitung — tidak ada penjualan bon ' + PN_DSO_HARI + ' hari terakhir (piutang ' + RP(D.piutang) + ').' : 'Tidak ada piutang berjalan & penjualan bon ' + PN_DSO_HARI + ' hari terakhir.')
      : 'Piutang berjalan ' + RP(Math.round(D.piutang)) + ' (' + D.nOrang + ' orang) = ' + satuKoma(D.dso) + ' hari penjualan bon (rata-rata ' + RP(Math.round(D.perHari)) + '/hari, ' + D.hari + ' hari terakhir' + (D.pendek ? ' — ' + D.pendek : '') + ')'
        + (beda !== null ? ' · ' + (Math.abs(beda) < 0.05 ? 'sama dengan' : beda > 0 ? 'naik ' + satuKoma(beda) + ' hari dari' : 'turun ' + satuKoma(-beda) + ' hari dari') + ' akhir minggu lalu' : '') + '.' };
}
