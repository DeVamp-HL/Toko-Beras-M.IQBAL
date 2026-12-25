// LAYAR PELANGGAN — GAMBAR & KETUKAN. Tiga keluarga (dikunci owner 18 Sep): KENALI (Sketsa · Tampah · Belanja · Jam · Minggu · Benang · Hafalan),
// BON (Buku · Papan · Umur, lembar orang: tagih / bayar / hapus buku), THR (Daftar · Meja · Amplop). Logika & angka di pelanggan-logika.js dan bon-logika.js.
// Layar dimorf (elemen hidup terus): polaroid muncul bergiliran, butir tampah bergeser, jarum jam berputar, batang bon tumbuh.
import { nanti, segera } from '../inti/jadwal.js';   // owner 29 Sep: bunyi data/status digabung sekali per bingkai (lag & freeze)
import { h, mentah, pasang, delegasi } from '../inti/dom.js';
import { terkunci } from '../inti/kunci.js';
import { buatKeadaan } from '../inti/keadaan.js';
import { pasangIsian } from '../inti/isian.js';
import { RP, tanggalPendek, hariIniIso, jamKini, kalimatLebih, ringkasLebih } from '../inti/format.js';
import * as P from './pelanggan-logika.js';
import * as B from './bon-logika.js';
import { gulirkan, sekali } from '../inti/gerak.js';
import { KABAR_MENYIMPAN, sumberData, dengarkan, tulisDokumen, tulisBertahap, perbaruiKolom, kabarKiriman, kunciLuarCache } from '../data/toko.js';
import { bukanOwner, bolehBukaLayar, hakAkun, bolehMintaOwner } from './akses-layar.js';
// B1 (owner 16 Nov 2026): harga pelanggan usaha — keluarga Usaha & bagian harga di kartu
import * as HT from './harga-tingkat-logika.js';
import { rakBarang } from './jual-logika.js';
import { hetAtur, hetUnit, hetNilai } from './het-logika.js';
import { klBonKg, klModalPerKg } from './kpi-laba-logika.js';   // paket KPI laba (owner 24 Nov 2026, butir 11): bon dalam kg beras (owner saja — memuat modal per kg)
// owner 26 Nov 2026: cap langganan (setelan di Atur, hitungan di kartu)
import * as CG from './cap-logika.js';
// owner 26 Nov 2026 (rules v23): cek bon dari HP pelanggan — tautan rahasia per pelanggan
import * as BP from './bon-publik-logika.js';
import * as FK from './faktur-logika.js';   // B2 (owner 17 Nov 2026): faktur bertempo, batas kredit, rekap faktur
// paket P7 (owner 27 Nov 2026, A108 · B18): usul batas bon bulanan (owner) + halaman per pelanggan (staf tanpa laba)
import { UL_NAMA, ulAtur, ulDaftar, ulSusunAtur, ulSusunBuka, ulSusunPakai } from './usul-bon-logika.js';
import { hnHalaman, hnRingkas } from './halaman-pelanggan-logika.js';
import { tkWaNomor } from './tanda-kenal-logika.js';
// B2 (owner 8 Des 2026): nama pelanggan yang sudah diganti tampil dengan nama barunya (catatan lama tetap atas nama tercatat)
import { ntTampil } from './nama-tampil-logika.js';
// owner 16 Des 2026 (bayar bon yang rapi): bukti bayar bon & struk sisa bon — dicetak lewat printer perangkat ini (pola antar-panel / Jual)
import * as BKT from './bukti-bayar-logika.js';
import * as ST from './struk-logika.js';
import * as PR from '../inti/printer.js';
import { gambarStruk, siapkanHuruf } from '../inti/struk-kanvas.js';   // owner 17 Des 2026: bukti bayar bon di dialog cetak = gambar berlogo + QR
import { hasilTakDiketahui, masihMencetak, printerSibuk, KALIMAT_MASIH_MENCETAK, asliAda } from '../inti/perangkat.js';

const IKON = {
  gelap: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>',
  terang: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/></svg>',
};
const IKON_L = { motor: '<circle cx="6" cy="16" r="3.5"/><circle cx="18" cy="16" r="3.5"/><path d="M6 16l4-6h5l3 6M10 10l-1-3H7"/>', kaki: '<circle cx="12" cy="5" r="2"/><path d="M12 7v7M12 14l-3 6M12 14l3 6M8 11l4-2 4 2"/>', bak: '<path d="M2 8h11v8H2zM13 11h5l3 3v2h-8z"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
  becak: '<circle cx="5" cy="17" r="3"/><circle cx="12" cy="17" r="3"/><circle cx="20" cy="17" r="2.5"/><path d="M3 12h10V7H6z"/>', gerobak: '<path d="M3 8h14l-2 8H5zM17 8l4-3"/><circle cx="10" cy="19" r="2.5"/>', karung: '<path d="M7 6q-2-3 1-4q2 2 4 2t4-2q3 1 1 4q3 8 1 14H6q-2-6 1-14z"/>', kemasan: '<path d="M6 8h12l1 13H5zM9 8V6a3 3 0 0 1 6 0v2"/>', liter: '<path d="M6 6h11v13a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2zM17 9h2a2 2 0 0 1 0 5h-2"/>' };
/** Potret dari cip (Sketsa dari Ciri): tanpa foto pun tiap orang punya gambarnya; ubah cirinya, gambarnya ikut. */
function svgSketsa(sk, kelas) {
  const lencana = (x, ikon) => '<g transform="translate(' + x + ' 48)"><circle class="lencana" r="8"/><g class="lencana-ikon" transform="translate(-6 -6) scale(0.5)">' + IKON_L[ikon] + '</g></g>';
  // perawakan: bahu lebih lebar (gemuk) / sempit (kurus); kepala lebih tinggi (tinggi) / rendah (pendek) — owner 23 Sep: serinci mungkin
  const rx = sk.gemuk ? 29 : sk.kurus ? 19 : 24; const dy = sk.tinggi ? -4 : sk.pendek ? 4 : 0; const cy = 34 + dy;
  const kepala = (sk.kerudung ? '<path class="kerudung" d="M14 58 Q12 18 32 14 Q52 18 50 58 Z"/><ellipse class="kepala" cx="32" cy="' + cy + '" rx="10" ry="12"/>' : '<ellipse class="kepala" cx="32" cy="' + cy + '" rx="12" ry="14"/>'
      + (sk.rambut && !sk.uban ? (sk.keriting ? '<path class="rambut" d="M18 ' + (cy - 4) + ' q-2 -8 4 -10 q1 -7 8 -6 q3 -6 9 -2 q6 -3 8 4 q6 1 4 8 q3 5 -2 6 Q40 ' + (cy - 12) + ' 30 ' + (cy - 11) + ' Q22 ' + (cy - 10) + ' 18 ' + (cy - 4) + ' Z"/>' : sk.muda ? '<path class="rambut" d="M19 ' + (cy - 4) + ' Q20 ' + (cy - 20) + ' 34 ' + (cy - 19) + ' Q47 ' + (cy - 18) + ' 45 ' + (cy - 4) + ' Q40 ' + (cy - 12) + ' 30 ' + (cy - 11) + ' Q22 ' + (cy - 10) + ' 19 ' + (cy - 4) + ' Z"/>' : '<path class="rambut" d="M19 ' + (cy - 4) + ' Q20 ' + (cy - 18) + ' 32 ' + (cy - 18) + ' Q44 ' + (cy - 18) + ' 45 ' + (cy - 4) + ' Q38 ' + (cy - 10) + ' 26 ' + (cy - 10) + ' Q21 ' + (cy - 9) + ' 19 ' + (cy - 4) + ' Z"/>') : '')
      + (sk.rambut && sk.panjang ? '<path class="rambut ' + (sk.uban ? 'uban' : '') + '" d="M19 ' + (cy - 4) + ' Q16 ' + (cy + 14) + ' 18 ' + (cy + 24) + ' L23 ' + (cy + 24) + ' Q21 ' + (cy + 8) + ' 22 ' + (cy - 2) + ' Z M45 ' + (cy - 4) + ' Q48 ' + (cy + 14) + ' 46 ' + (cy + 24) + ' L41 ' + (cy + 24) + ' Q43 ' + (cy + 8) + ' 42 ' + (cy - 2) + ' Z"/>' : '')
      + (sk.rambut && sk.uban ? '<path class="uban" d="M19 ' + (cy - 4) + ' Q20 ' + (cy - 18) + ' 32 ' + (cy - 18) + ' Q44 ' + (cy - 18) + ' 45 ' + (cy - 4) + ' Q38 ' + (cy - 10) + ' 26 ' + (cy - 10) + ' Q21 ' + (cy - 9) + ' 19 ' + (cy - 4) + ' Z"/>' : '')
      + (sk.peci ? '<path class="peci" d="M19 ' + (cy - 10) + ' L20 ' + (cy - 19) + ' Q32 ' + (cy - 23) + ' 44 ' + (cy - 19) + ' L45 ' + (cy - 10) + ' Z"/>' : '') + (sk.topi ? '<path class="peci topi" d="M20 ' + (cy - 10) + ' Q32 ' + (cy - 24) + ' 44 ' + (cy - 10) + ' Z M14 ' + (cy - 9) + ' h36 v3 h-36 z"/>' : ''))
    + (sk.cadar ? '<path class="kerudung cadar" d="M21 ' + (cy + 1) + ' h22 v9 q-11 6 -22 0 z"/>' : '')
    + (sk.kumis ? '<path class="kumis" d="M25 ' + (cy + 6) + ' q7 -3 14 0 q-7 3 -14 0 z"/>' : '') + (sk.janggut ? '<path class="kumis janggut" d="M22 ' + (cy + 6) + ' q10 16 20 0 q-2 12 -10 13 q-8 -1 -10 -13 z"/>' : '')
    + (sk.tahiLalat ? '<circle class="tahi-lalat" cx="38" cy="' + (cy + 8) + '" r="1.3"/>' : '') + (sk.kacamata ? '<g class="kacamata"><circle cx="26" cy="' + (cy + 1) + '" r="4.5"/><circle cx="38" cy="' + (cy + 1) + '" r="4.5"/><path d="M30.5 ' + (cy + 1) + 'h3"/></g>' : '');
  const isi = sk.kosong ? '<rect class="tepi-putus" x="3" y="3" width="58" height="58" rx="3"/><text class="tanya" x="32" y="42" text-anchor="middle">?</text>'
    : '<ellipse class="bahu" cx="32" cy="66" rx="' + rx + '" ry="18"/>' + kepala + (sk.naik ? lencana(12, sk.naik) : '') + (sk.beli ? lencana(52, sk.beli) : '');
  return '<svg class="sk w' + (sk.warna || 0) + ' ' + (kelas || '') + '" viewBox="0 0 64 64" aria-hidden="true"><rect class="latar" width="64" height="64" rx="4"/>' + isi + '</svg>';
}
const KUNCI_TAB = 'miqbal_baru_pelanggan_tab'; const KUNCI_HAFAL = 'miqbal_baru_hafal';
const bacaLokal = (k) => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : null; } catch (e) { return null; } }; const simpanLokal = (k, v) => { try { if (v) localStorage.setItem(k, JSON.stringify(v)); else localStorage.removeItem(k); } catch (e) { /* abaikan */ } };
const KELUARGA = [['kenali', 'Kenali'], ['bon', 'Bon'], ['usaha', 'Usaha'], ['thr', 'THR']];   // B1: Usaha = harga pelanggan usaha (tingkat · harga barang · harga khusus)
const TAB_U = [['tingkat', 'Tingkat'], ['barang', 'Harga barang'], ['khusus', 'Harga khusus'], ['grosir', 'Harga grosir'], ['faktur', 'Faktur']];   // B2 (owner 17 Nov 2026): + Faktur
const TAB_K = [['wajah', 'Wajah'], ['tampah', 'Tampah'], ['belanja', 'Belanja'], ['jam', 'Jam'], ['minggu', 'Minggu'], ['benang', 'Benang'], ['hafal', 'Hafalan']];
// owner 26 Nov 2026: + Jatuh tempo (piutang per nota) di keluarga Bon
const TAB_B = [['buku', 'Buku bon'], ['papan', 'Papan tagih'], ['tempo', 'Jatuh tempo'], ['umur', 'Garis umur'], ['usul', 'Usul batas']]; const TAB_T = [['daftar', 'Daftar setia'], ['meja', 'Meja bingkisan'], ['amplop', 'Amplop']];
// owner 16 Des 2026: isian lembar bayar bon — nota = kunci nota yang ditunjuk; diterima = '' (hari ini) atau 'YYYY-MM-DD' (uang diterima sebelumnya)
const bayarKosong = () => ({ nominal: '', cara: 'Tunai', catatan: '', pengantar: '', nota: [], faktur: [], diterima: '', tglLain: false, yakinKembar: false });
const kuisKosong = (hanya, putaran) => ({ putaran: putaran || 1, no: 0, jawab: null, benar: 0, salah: [], hanya: hanya || null });

export function pasangLayarPelanggan(akar, opsi) {
  const tabAwal = bacaLokal(KUNCI_TAB) || {};
  // putaran 23d: keadaan awal sebagai FUNGSI — dipanggil ulang saat ganti orang (inti/isian.js)
  const awal = () => ({ keluarga: KELUARGA.some((k) => k[0] === tabAwal.keluarga) ? tabAwal.keluarga : 'kenali', tabK: TAB_K.some((t) => t[0] === tabAwal.tabK) ? tabAwal.tabK : 'wajah', tabB: 'buku', pnPilih: 'lewat', tabT: 'daftar', kabar: '', kabarAwas: false,
    cari: '', tampi: [], notaKunci: null, keranjang: [], benangSiapa: null, titip: null, titipCari: '', kuis: kuisKosong(), hafal: bacaLokal(KUNCI_HAFAL) || null,
    kartu: null, yakinHapusNama: false, gantiNama: null, gantiYakin: null, baru: null, gabung: null, bukuKunci: null, ember: '', orangBon: null, lembarBon: null, bayar: bayarKosong(), bukti: null, terimaBon: null, hapusIsi: { nominal: '', alasan: '' }, yakinHapus: false, pulih: { nominal: '', cara: 'Tunai', catatan: '' }, yakinPulih: false, janji: 7,
    tahun: (opsi.sekarang() || new Date()).getFullYear(), thrOrang: null, beri: { bentuk: '', lain: '', nilai: '' }, usulBentuk: null, atur: null, bersih: null,
    tabU: 'tingkat', uEdit: null, uT: null, uCariB: '', uBarang: null, uPasang: null, uCariO: '', uKhusus: null, uCariK: '', uCariKB: '' });
  const K = buatKeadaan(awal());
  const ISIAN = pasangIsian(K, awal, ['kartu', 'gantiNama', 'baru', 'gabung', 'atur', 'bayar', 'hapusIsi', 'pulih', 'beri', 'titip', 'uEdit', 'uBarang', 'uKhusus', 'uGrosir', 'capIsi', 'ulAtur'], []);
  const set = (p) => K.setel(p); const st = () => K.baca(); let tampil = false; let _kotor = true;   /* owner 29 Sep (lag): permintaan gambar saat tersembunyi cukup MENANDAI; saat dibuka digambar hanya kalau kotor */
  const kini = () => opsi.sekarang() || new Date();
  // sanggahan layar mulus 7 Okt: dibuka lagi tanpa data baru tetap digambar ulang bila hari, hari tutup aktif, titik kas perangkat (kunciLuarCache) atau JAM
  // berubah sejak gambar terakhir — Kenali membaca jam sekarang (pagi / siang / sore, jam kedatangan); semuanya tidak menaikkan versi data
  let _kunciLuar = ''; const kunciLuar = () => { const d = kini(); return kunciLuarCache(d) + '|' + d.getHours(); };
  const waktu = () => { const d = kini(); return { tanggal: hariIniIso(d), jam: jamKini(d), kini: new Date().toISOString(), idUnik: () => Date.now() + Math.random() }; };
  const ingatTab = () => simpanLokal(KUNCI_TAB, { keluarga: st().keluarga, tabK: st().tabK });
  // putaran 25: hapus + dokumen dalam SATU kiriman yang hasilnya diperiksa; SATUKAN / hapus nama yang menyebar ke bulan-bulan lalu (r.kelompok) dikirim BERTAHAP
  async function tulis(r) {
    if (!r || r.tolak) { set({ kabar: (r && r.tolak) || 'Tidak ada yang ditulis', kabarAwas: true }); return false; }
    if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
    try {
      const ada = (r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length); let x = null, tahap = 0;
      if (ada) { x = r.kelompok ? await tulisBertahap(r.judulBertahap || 'Pelanggan bertahap', r.kelompok) : await tulisDokumen(r.dokumen || [], r.hapus, { jejakHapus: r.jejakHapus });
        if (x && x.gagal) { set({ kabar: 'DITOLAK: ' + x.pesan, kabarAwas: true }); return false; } tahap = (x && x.potongan) || 0; }
      set(Object.assign({}, r.patch || {}, { kabar: kabarKiriman(x, (r.patch && r.patch.kabar) || 'Tersimpan') + (tahap > 1 ? ' (dikirim ' + tahap + ' tahap)' : '') })); return true; }
    catch (e) { set({ kabar: 'GAGAL menyimpan: ' + (e && e.message ? e.message : e), kabarAwas: true }); return false; }
  }

  const akunKini = () => (opsi.akun ? opsi.akun() : null);
  // ---------- owner 16 Des 2026 (bayar bon yang rapi): bukti bayar bon ber-QR ----------
  const isoMundur = (iso, n) => new Date((P.hariKe(iso) - n) * 86400000).toISOString().slice(0, 10);
  const dasarTautan = () => { try { return new URL('.', location.href).href; } catch (e) { return ''; } };
  const namaPenerima = () => { const a = akunKini(); return !a ? '' : a.jenis === 'owner' ? 'Owner' : String(a.nama || '').trim(); };
  // Perangkat ini boleh menulis halaman cek bon? owner selalu; karyawan sesudah aturan server v31 terbit (app.js membaca pendengar yang ditolak server)
  const bolehCekBon = () => (opsi.cekBonBoleh ? !!opsi.cekBonBoleh() : !bukanOwner(akunKini()));
  /** Halaman cek bon orang itu disegarkan (atau dibuat) dari perangkat INI → kodenya. '' = perangkat ini tidak boleh / belum ada & gagal dibuat. Ditulis
   *  SESUDAH pembayarannya tersimpan dan terpisah darinya: gagal di sini tidak menyentuh uang — penyelaras app.js mengulangnya. */
  async function siapkanCekBon(nama) {
    if (!bolehCekBon()) return '';
    let r; try { r = BP.bpSusunSegar(nama, kini(), waktu()); } catch (e) { console.error('cek bon', e); return ''; }
    if (!r.kode || !r.dokumen.length) return r.kode || '';
    try { const x = await tulisDokumen(r.dokumen); if (x && x.gagal) return r.baru ? '' : r.kode; } catch (e) { console.error('cek bon', e); return r.baru ? '' : r.kode; }
    return r.kode;
  }
  const qrCekBon = (kode) => (kode && PR.prAtur().qr ? BP.bpQr(kode, dasarTautan(), opsi.proyekId ? opsi.proyekId() : '') : '');
  /** Logo toko ikut bila setelan struk menyertakannya — aturan yang sama dengan nota Jual (st.logo) dan slip uang (titipan-panel pakaiLogo). */
  const pakaiLogo = () => { const A = ST.stAtur(); return !(A.sertakan && A.sertakan.logo === false); };
  /** Satu kertas lewat printer perangkat ini; tanpa printer → dialog cetak peramban (di aplikasi tablet dialog hanya berkelebat: dikatakan terus terang). */
  async function cetakKertas(garis, qr, apa) {
    const atur = ST.stAtur(); const kertas = Number(atur.kertas) === 58 ? 58 : 80;
    const buka = () => { try { window.print(); } catch (e) { set({ kabar: 'Dialog cetak tidak bisa dibuka: ' + (e && e.message ? e.message : e), kabarAwas: true }); } };
    // dialog cetak: gambar yang sama dengan printer (logo + QR di dalam gambar); printer bergaya teks / gambar gagal → teks + tautannya
    const dialog = () => { if (asliAda()) return set({ kabar: apa + ' TIDAK tercetak: di tablet ini hanya keluar lewat printer tablet — periksa di Jual › Struk › "Printer tablet ini", lalu cetak lagi', kabarAwas: true });
      const el = document.getElementById('cetakStruk'); if (!el) return set({ kabar: 'Dialog cetak tidak tersedia di layar ini', kabarAwas: true });
      const polos = () => { el.textContent = BKT.bktTeks(garis, kertas === 58 ? 32 : 48) + (qr ? '\n\n' + qr : ''); el.className = 'cetak-struk k' + kertas; buka(); };
      if (PR.prAtur().gaya === 'teks') return polos();
      return siapkanHuruf().then(() => { const im = document.createElement('img'); im.alt = apa; im.src = gambarStruk(garis, { kertas, logoToko: pakaiLogo(), qr: qr || '' }).kanvas.toDataURL('image/png');
        el.textContent = ''; el.appendChild(im); el.className = 'cetak-struk gambar k' + kertas; buka(); }).catch(() => polos()); };
    if (printerSibuk()) return set({ kabar: KALIMAT_MASIH_MENCETAK, kabarAwas: true });
    let j = 'dialog'; try { j = await PR.jalurCetak(); } catch (e) { j = 'dialog'; }
    if (j === 'dialog') return dialog();
    try { const r = await PR.cetakGaris(garis, { qr: qr || '', logoToko: pakaiLogo() });
      set({ kabar: apa + ' dicetak' + (r.peringatan ? ' — ' + r.peringatan : '') + (qr ? '' : PR.prAtur().qr ? ' · tanpa QR: halaman cek bonnya belum bisa dibuat dari perangkat ini' : ' · tanpa QR: saklar QR printer perangkat ini mati'), kabarAwas: !!r.peringatan }); }
    catch (e) {
      if (masihMencetak(e)) return set({ kabar: KALIMAT_MASIH_MENCETAK, kabarAwas: true });
      if (hasilTakDiketahui(e)) return set({ kabar: 'Printer tidak mengabari hasil cetak — lihat kertasnya dulu; kalau tidak keluar, ketuk "Cetak bukti" lagi', kabarAwas: true });
      const gagal = PR.sebutPrinter(j) + ' gagal (' + (e && e.message ? e.message : e) + ') — ';
      if (asliAda()) return set({ kabar: gagal + apa + ' TIDAK tercetak. Bereskan printernya, lalu cetak lagi', kabarAwas: true });
      set({ kabar: gagal + 'dialog cetak dibuka sebagai gantinya', kabarAwas: true }); dialog(); }
  }
  async function cetakBukti(k) {
    const kode = await siapkanCekBon(k.nama); const qr = qrCekBon(kode);
    await cetakKertas(BKT.bktGaris(k, ST.stAtur(), { penerima: k.penerima || namaPenerima(), qr: !!qr }), qr, 'Bukti bayar bon ' + ntTampil(k.nama));
  }
  /** Sesudah pembayaran tersimpan: halaman cek bon disegarkan; bukti dicetak SENDIRI hanya bila perangkat ini punya printer struk yang menyala dan uangnya
   *  diterima hari ini dan setelan owner menyalakannya (ST.buktiOto, 25 Des 2026) (catatan susulan dari rumah tidak perlu kertas — tombol "Cetak bukti" tetap ada di pita). */
  const keAtas = () => { try { if (typeof window !== 'undefined' && window.scrollTo) window.scrollTo(0, 0); } catch (e) { /* tanpa jendela (uji) */ } };
  async function sesudahBayar(k, kabar) {
    let j = 'dialog'; try { j = await PR.jalurCetak(); } catch (e) { j = 'dialog'; }
    if (j === 'dialog' || k.susulan || !ST.buktiOto()) { await siapkanCekBon(k.nama); return; }
    await cetakBukti(Object.assign({}, k, { penerima: namaPenerima() }));
    if (kabar && !st().kabarAwas) set({ kabar: kabar + ' ' + st().kabar });
  }
  // B1: harga pelanggan usaha — siapa yang masuk, kisinya, dan penyusun ubahan (owner langsung · Ben usul)
  const hakHT = () => hakAkun(akunKini(), HT.HT_TINDAKAN);
  const susunHT = (ubah) => HT.htSusun(akunKini(), ubah, waktu(), { hak: hakHT(), bisaMinta: !bukanOwner(akunKini()) || !!(bolehMintaOwner(akunKini()) || {}).boleh });
  const tingkatPilih = () => { const A = HT.htAtur(); return A.tingkat.some((x) => x.id === st().uT) ? st().uT : ((A.tingkat[0] || {}).id || ''); };
  const hetUntukOwner = () => { if (bukanOwner(akunKini())) return null; const A = hetAtur(); return (merk, perKg) => { const N = hetNilai(perKg, A.peta[hetUnit(merk).unit] || '', A); return N.status === 'atas' ? N.teks : ''; }; };
  const ubahKartu = (f) => { const d = JSON.parse(JSON.stringify(st().kartu)); if (!d) return; f(d); set({ kartu: d }); };
  const bukaKartu = (kunci) => { const o = P.kartuOrang(kini(), kunci); if (!o) return set({ kabar: 'Orangnya tidak ditemukan', kabarAwas: true }); set({ gantiNama: null, kartu: { kunci, nama: o.namaSimpan, cip: o.cip.slice(), catatan: o.catatan, arah: o.arah, asli: o.asli, kontak: o.kontak, biasa: o.biasa, alamat: o.alamat || '', npwp: o.npwp || '', tempoHari: o.tempoHari || '', batasKredit: o.batasKredit || '' }, baru: null, gabung: null, kabar: '' }); };
  const AKSI = {
    keluarga: ({ ke }) => { const k = ke; set({ keluarga: k, kabar: '', kartu: null, baru: null, gabung: null, orangBon: null, lembarBon: null, thrOrang: null, atur: null, uEdit: null, uBarang: null, uPasang: null, uKhusus: null }); ingatTab(); },
    tabK: ({ t }) => { set({ tabK: t, kabar: '' }); ingatTab(); }, tabB: ({ t }) => set({ tabB: t, kabar: '' }), tabT: ({ t }) => set({ tabT: t, kabar: '' }),
    mode: () => opsi.gantiMode(), tutupKabar: () => set({ kabar: '' }),
    cari: (v) => set({ cari: String(v).slice(0, 30) }),
    // ---- kartu orang
    bukaKartu: ({ kunci }) => bukaKartu(kunci),
    kKetik: (v, el) => ubahKartu((d) => { d[el.dataset.kolom] = String(v).slice(0, el.dataset.kolom === 'catatan' || el.dataset.kolom === 'alamat' ? 160 : 40); }),
    kCip: ({ nama }) => ubahKartu((d) => { d.cip = d.cip.indexOf(nama) >= 0 ? d.cip.filter((x) => x !== nama) : d.cip.concat([nama]); }),
    kArah: ({ nama }) => ubahKartu((d) => { d.arah = d.arah === nama ? '' : nama; }),
    kSimpan: async () => { const d = st().kartu; if (!d) return; if (await tulis(P.susunSimpanKartu(kini(), d.kunci, d, waktu()))) set({ kartu: null }); },
    // putaran 22 (owner 23 Sep): nama salah ketik ("b", angka) dihapus — notanya jadi tanpa nama, ketukan kedua wajib
    kHapusNama: async () => { const d = st().kartu; if (!d) return; const r = P.susunHapusNama(kini(), d.kunci, waktu(), st().yakinHapusNama); if (r.perluYakin) return set({ yakinHapusNama: true, kabar: r.tolak, kabarAwas: true }); if (await tulis(r)) set({ yakinHapusNama: false, kartu: null }); },
    kTutup: () => set({ kartu: null, baru: null, kabar: '', gantiNama: null }),
    // B2 (owner 8 Des 2026): GANTI NAMA = nama tampil saja (owner) — nota & bon lama tidak ditulis ulang
    kGantiBuka: () => { const d = st().kartu; const o = d ? P.kartuOrang(kini(), d.kunci) : null; if (o) set({ gantiNama: o.nama, kabar: '' }); },
    kGantiKetik: (v) => set({ gantiNama: String(v || '').slice(0, 40) }),
    kGantiBatal: () => set({ gantiNama: null, gantiYakin: null }),
    kGantiSimpan: async () => { const d = st().kartu; if (!d) return; if (bukanOwner(akunKini())) return set({ kabar: 'Nama pelanggan diganti owner', kabarAwas: true });
      // nama baru yang sudah dipakai pemesan (pesanan / order rutin): ketukan kedua pada nama yang SAMA = owner menyatakan orangnya sama
      const nb = st().gantiNama; const r = P.susunGantiNama(kini(), d.kunci, nb, waktu(), !!st().gantiYakin && st().gantiYakin === nb);
      if (r.perluYakin) return set({ gantiYakin: nb, kabar: r.tolak, kabarAwas: true });
      if (await tulis(r)) set({ gantiNama: null, gantiYakin: null }); },
    kGantiKembali: async () => { const d = st().kartu; const o = d ? P.kartuOrang(kini(), d.kunci) : null; if (!o) return; if (bukanOwner(akunKini())) return set({ kabar: 'Nama pelanggan diganti owner', kabarAwas: true });
      if (await tulis(P.susunGantiNama(kini(), d.kunci, o.namaSimpan, waktu()))) set({ gantiNama: null }); },
    keBon: ({ kunci }) => { set({ keluarga: 'bon', orangBon: kunci, lembarBon: null, kartu: null, kabar: '' }); ingatTab(); },
    // ---- paket P7 (owner 27 Nov 2026, A108): usul batas bon bulanan — owner yang memakai; tidak ada yang berubah sendiri
    ulPakai: async ({ kunci }) => { if (bukanOwner(akunKini())) return set({ kabar: 'Usul batas bon dipakai owner', kabarAwas: true }); await tulis(ulSusunPakai(kini(), kunci, waktu())); },
    ulBuka: async ({ kunci }) => { if (bukanOwner(akunKini())) return set({ kabar: 'Membuka bon yang dihentikan = owner', kabarAwas: true }); await tulis(ulSusunBuka(kunci, waktu())); },
    ulAturBuka: () => { if (st().ulAtur) return set({ ulAtur: null }); const A = ulAtur(); set({ ulAtur: { bulan: String(A.bulan), naikPersen: String(A.naikPersen), ambangPakaiPersen: String(A.ambangPakaiPersen), turunPersen: String(A.turunPersen), langkah: String(A.langkah) }, kabar: '' }); },
    ulAturKetik: (v, el) => { const a = Object.assign({}, st().ulAtur || {}); a[el.dataset.kolom] = String(v).slice(0, 12); set({ ulAtur: a }); },
    ulAturSimpan: async () => { if (bukanOwner(akunKini())) return; if (await tulis(ulSusunAtur(st().ulAtur, waktu()))) set({ ulAtur: null }); },
    keUsul: () => { set({ keluarga: 'bon', tabB: 'usul', kartu: null, orangBon: null, lembarBon: null, kabar: '' }); ingatTab(); },
    ulSemua: () => set({ ulSemua: !st().ulSemua }),
    // ---- orang baru
    bukaBaru: () => set({ baru: { nama: '' }, kartu: null, gabung: null, kabar: '' }), baruKetik: (v) => set({ baru: { nama: String(v).slice(0, 40) } }),
    baruSimpan: async () => { const r = P.susunOrangBaru(kini(), (st().baru || {}).nama, waktu()); if (await tulis(r)) { set({ baru: null }); bukaKartu(r.kunci); } },
    // ---- nama kembar
    bukaGabung: ({ pasangan, a }) => set({ gabung: { k: pasangan, pakai: a }, kartu: null, baru: null, kabar: '' }), gabungPakai: ({ kunci }) => set({ gabung: Object.assign({}, st().gabung, { pakai: kunci }) }),
    gabungkan: async () => { const g = st().gabung; if (!g) return; const [a, b] = g.k.split('+'); const lain = g.pakai === a ? b : a; if (await tulis(Object.assign({ judulBertahap: 'SATUKAN nama' }, P.susunGabung(kini(), g.pakai, lain, waktu())))) set({ gabung: null }); },
    bukanKembar: async () => { const g = st().gabung; if (!g) return; if (await tulis(P.susunBukanKembar(g.k, waktu()))) set({ gabung: null }); },
    gabungTutup: () => set({ gabung: null, kabar: '' }),
    // ---- tampah
    tampiJawab: ({ j }) => { const t = P.susunTampah(kini(), st().tampi); if (t.tanya) set({ tampi: st().tampi.concat([{ c: t.tanya.c, j }]) }); }, tampiMundur: () => set({ tampi: st().tampi.slice(0, -1) }), tampiUlang: () => set({ tampi: [] }),
    // ---- belanja
    notaPilih: ({ kunci }) => set({ notaKunci: st().notaKunci === kunci ? null : kunci, keranjang: [], kabar: '' }), barangPilih: ({ kunci }) => set({ notaKunci: null, keranjang: st().keranjang.indexOf(kunci) >= 0 ? st().keranjang.filter((k) => k !== kunci) : st().keranjang.concat([kunci]) }),
    iniDia: async ({ nota, kunci }) => { if (await tulis(P.susunIniDia(kini(), nota, kunci))) set({ notaKunci: null }); },
    // ---- benang
    benangSiapa: ({ kunci }) => set({ benangSiapa: st().benangSiapa === kunci ? null : kunci }),
    titipBuka: () => set({ titip: { dari: st().benangSiapa, untuk: null, apa: null }, titipCari: '', kabar: '' }), titipTutup: () => set({ titip: null, titipCari: '' }), titipCari: (v) => set({ titipCari: String(v || '').slice(0, 40) }),
    titipPilih: ({ kolom, kunci }) => { const t = Object.assign({}, st().titip || {}); t[kolom] = t[kolom] === kunci ? null : kunci; set({ titip: t }); },
    titipSimpan: async () => { const t = st().titip; if (!t) return; if (await tulis(P.susunTitip(t.dari, t.untuk, t.apa, waktu()))) set({ titip: null, benangSiapa: t.dari }); },
    titipLagi: async ({ id }) => { await tulis(P.susunTitipLagi(id, waktu())); }, titipBuang: async ({ id }) => { await tulis(P.susunBuangTitip(id)); },
    // ---- hafalan
    kuisPilih: ({ kunci }) => { const q = st().kuis; if (q.jawab) return; const hf = P.susunHafalan(kini(), q); if (!hf.kartu) return; const betul = kunci === hf.kartu.kunci; set({ kuis: Object.assign({}, q, { jawab: kunci, benar: q.benar + (betul ? 1 : 0), salah: betul ? q.salah : q.salah.concat([hf.kartu.kunci]) }) }); },
    kuisLanjut: () => { const q = st().kuis; if (!q.jawab) return set({ kabar: 'Tebak dulu namanya', kabarAwas: true }); const hf = P.susunHafalan(kini(), q); const habis = q.no + 1 >= hf.dek; let hafal = st().hafal; if (habis && !q.hanya) { hafal = { benar: q.benar, dari: q.benar + q.salah.length, tanggal: waktu().tanggal }; simpanLokal(KUNCI_HAFAL, hafal); } set({ kuis: Object.assign({}, q, { no: q.no + 1, jawab: null }), hafal, kabar: '' }); },
    kuisUlangSalah: () => { const q = st().kuis; const salah = q.salah.filter((x, i, a) => a.indexOf(x) === i); if (salah.length) set({ kuis: kuisKosong(salah, q.putaran + 1) }); }, kuisMulai: () => set({ kuis: kuisKosong(null, st().kuis.putaran + 1) }),
    // ---- bon
    bukaBuku: ({ kunci }) => set({ bukuKunci: kunci, tabB: 'buku' }), emberPilih: ({ id }) => set({ ember: st().ember === id ? '' : id }),
    pnPilih: ({ id }) => set({ pnPilih: id }),   // owner 26 Nov 2026: kelompok jatuh tempo per nota
    bukaOrangBon: ({ kunci }) => set({ orangBon: st().orangBon === kunci ? null : kunci, lembarBon: null, terimaBon: null, yakinHapus: false, kabar: '' }), bonTutup: () => set({ orangBon: null, lembarBon: null, yakinHapus: false }),
    lembarBon: ({ l }) => { const o = st().orangBon; const b = o ? B.lembarBon(kini(), o) : null; set({ lembarBon: st().lembarBon === l ? null : l, yakinHapus: false, yakinPulih: false, janji: 7, bayar: bayarKosong(), hapusIsi: { nominal: b ? String(b.sisa) : '', alasan: '' },
      pulih: { nominal: b && b.dihapus > 0 ? String(Math.round(b.status === 'lebih' ? Math.min(b.lebihHapus, b.dihapus) : b.dihapus)) : '', cara: 'Tunai', catatan: '' }, kabar: '' }); },
    janjiPilih: ({ hari }) => set({ janji: Number(hari) }),
    // owner 7 Okt: pelanggan minta daftar utangnya → Kartu piutang berkop & bernomor (Laporan › Dokumen › Dokumen kecil) dengan nama ini sudah terpilih.
    // Tombolnya hanya untuk akun yang boleh membuka Laporan (tinjauan: staf tanpa Laporan dulu hanya mendapat kabar "tidak termasuk hak").
    kartuPiutang: ({ kunci }) => { if (!bolehBukaLayar(opsi.akun ? opsi.akun() : null, 'laporan')) return set({ kabar: 'Kartu piutang berkop dibuat di Laporan — layar itu tidak termasuk hak akun ini', kabarAwas: true });
      if (opsi.keTujuan) opsi.keTujuan({ ke: 'laporan', keluarga: 'dokumen', jenis: 'piutang', pilih: kunci }); },
    kirimTagih: async () => { const o = st().orangBon; const p = B.pesanTagih(kini(), o); if (!p) return set({ kabar: 'Tidak ada yang perlu ditagih', kabarAwas: true }); try { window.open(p.url, '_blank'); } catch (e) { /* abaikan */ } if (await tulis(B.susunTagih(kini(), o, st().janji, waktu()))) set({ lembarBon: null }); },
    bayarKetik: (v, el) => { const b = Object.assign({}, st().bayar); b[el.dataset.kolom] = String(v).slice(0, el.dataset.kolom === 'nominal' ? 14 : 60); if (el.dataset.kolom === 'nominal' || el.dataset.kolom === 'diterima') b.yakinKembar = false; set({ bayar: b }); }, bayarCara: ({ cara }) => set({ bayar: Object.assign({}, st().bayar, { cara }) }),
    // owner 16 Des 2026 (bayar menunjuk nota): ketuk nota → jumlahnya terisi sebesar sisa nota-nota pilihan (boleh diketik lebih kecil = cicilan nota itu)
    bayarNota: ({ nota }) => { const b = Object.assign({}, st().bayar); const N = B.bnNotaOrang(kini(), st().orangBon); const p = (Array.isArray(b.nota) ? b.nota : []).filter((k) => N.some((x) => x.kunci === k)); const i = p.indexOf(nota);
      if (i >= 0) p.splice(i, 1); else if (N.some((x) => x.kunci === nota)) p.push(nota);
      b.nota = p; b.faktur = []; b.yakinKembar = false; b.nominal = p.length ? String(N.filter((x) => p.indexOf(x.kunci) >= 0).reduce((a, x) => a + x.sisa, 0)) : ''; set({ bayar: b, kabar: '' }); },
    // owner 16 Des 2026 (uang diterima kemarin): tanggal = hari UANG DITERIMA; karyawan sejauh setelan owner (Atur), owner selama bulannya belum dikunci
    bayarTerima: ({ t }) => { const b = Object.assign({}, st().bayar, { yakinKembar: false }); const hari = waktu().tanggal;
      if (t === 'kemarin') { b.diterima = isoMundur(hari, 1); b.tglLain = false; } else if (t === 'lain') { b.tglLain = true; if (!b.diterima) b.diterima = isoMundur(hari, 1); } else { b.diterima = ''; b.tglLain = false; } set({ bayar: b, kabar: '' }); },
    bayarSemua: () => { const b = B.lembarBon(kini(), st().orangBon); if (b) set({ bayar: Object.assign({}, st().bayar, { nominal: String(b.sisa), nota: [], faktur: [], yakinKembar: false }) }); },
    // B2 (owner 17 Nov 2026): pilih faktur yang dibayar — kosong = tertua dulu (sama dengan buku bon)
    // Pembayaran dicatat → bukti bayar (pita di atas buku bon: cetak lagi / WhatsApp). Tujuan nota: yang diketuk kasir; tanpa ketukan, jumlah yang PAS
    // dengan tepat satu nota menunjuk nota itu sendiri (bnCocok 'satu'); selain itu tertua dulu seperti buku bon. Penjaga kembar = dua ketukan.
    bayarSimpan: async () => { const b = st().bayar; const o = st().orangBon; const fk = Array.isArray(b.faktur) ? b.faktur : []; const C = B.bnCocok(kini(), o, b.nominal, fk.length ? [] : b.nota, { diterima: b.diterima || '' });
      const r = B.susunBayarBon(kini(), o, b.nominal, b.cara, b.catatan, b.pengantar, waktu(), fk, { untukNota: fk.length ? [] : C.tuju, diterima: b.diterima || '', staf: bukanOwner(akunKini()), yakinKembar: !!b.yakinKembar });
      if (r.perluYakin) return set({ bayar: Object.assign({}, b, { yakinKembar: true }), kabar: r.tolak, kabarAwas: true });
      if (!(await tulis(r))) return; const kabar = st().kabar;
      set({ lembarBon: null, bayar: bayarKosong(), bukti: Object.assign({}, r.bukti, { penerima: namaPenerima() }) });
      keAtas();   // kabar "tercatat" + tombol Cetak bukti ada di ATAS layar; lembar bayar ada di bawah — tanpa ini kasir tidak melihatnya
      await sesudahBayar(r.bukti, kabar); },
    buktiCetak: async () => { const k = st().bukti; if (k) await cetakBukti(k); },
    buktiWa: async () => { const k = st().bukti; if (!k) return; const kode = await siapkanCekBon(k.nama); const O = B.lembarBon(kini(), k.kunci); const nomor = tkWaNomor(String((O && O.kontak) || '').replace(/\D/g, ''));
      const teks = BKT.bktPesanWa(k, kode ? BP.bpTautan(kode, dasarTautan(), opsi.proyekId ? opsi.proyekId() : '') : '');
      try { window.open('https://wa.me/' + (nomor || '') + '?text=' + encodeURIComponent(teks), '_blank'); } catch (e) { set({ kabar: 'WhatsApp tidak bisa dibuka: ' + (e && e.message ? e.message : e), kabarAwas: true }); } },
    buktiTutup: () => set({ bukti: null }),
    // owner 25 Des 2026: bukti bayar bon keluar sendiri / tidak — setelan toko (aturanToko/struk), hanya owner; sama dengan Jual › Struk › Atur struk
    buktiOto: ({ v }) => { if (bukanOwner(akunKini()) || (v !== 'tidak') === ST.buktiOto()) return; return tulis(ST.susunBuktiOto(v, waktu())); },
    // owner 16 Des 2026: "Terima bayar bon" — satu pintu dari Jual (tablet di meja) & dari Buku bon: cari nama → lembar bayarnya terbuka
    terimaBuka: () => set({ terimaBon: st().terimaBon ? null : { cari: '' }, orangBon: null, lembarBon: null, kabar: '' }),
    terimaKetik: (v) => set({ terimaBon: { cari: String(v).slice(0, 40) } }),
    terimaPilih: ({ kunci }) => { set({ terimaBon: null, orangBon: kunci, lembarBon: null, yakinHapus: false, kabar: '' }); AKSI.lembarBon({ l: 'bayar' }); },
    // "cetak bon": struk sisa bon satu orang (tanpa pembayaran) — nota yang masih terbuka + QR rincian
    cetakSisaBon: async ({ kunci }) => { const R = B.bnRekap(kini(), kunci); if (!R) return; const kode = await siapkanCekBon(R.nama); const qr = qrCekBon(kode);
      await cetakKertas(BKT.bktGarisSisa(R, ST.stAtur(), waktu(), { qr: !!qr }), qr, 'Struk sisa bon ' + ntTampil(R.nama)); },
    hapusKetik: (v, el) => { const x = Object.assign({}, st().hapusIsi); x[el.dataset.kolom] = String(v).slice(0, el.dataset.kolom === 'nominal' ? 14 : 80); set({ hapusIsi: x, yakinHapus: false }); }, hapusAlasan: ({ nama }) => set({ hapusIsi: Object.assign({}, st().hapusIsi, { alasan: nama }), yakinHapus: false }),
    hapusSimpan: async () => { const x = st().hapusIsi; const r = B.susunHapusBon(kini(), st().orangBon, x.nominal, x.alasan, waktu(), st().yakinHapus); if (r.perluYakin) return set({ yakinHapus: true, kabar: r.tolak, kabarAwas: true }); if (await tulis(r)) set({ lembarBon: null, yakinHapus: false, hapusIsi: { nominal: '', alasan: '' } }); },
    // Paket F2 (owner 8 Okt 2026): bon yang sudah dihapus dari buku ternyata dibayar — hapus bukunya dibalik (B.susunBayarSesudahHapus), catatan lama tetap ada
    pulihKetik: (v, el) => { const x = Object.assign({}, st().pulih); x[el.dataset.kolom] = String(v).slice(0, el.dataset.kolom === 'nominal' ? 14 : 60); set({ pulih: x, yakinPulih: false }); },
    pulihCara: ({ cara }) => set({ pulih: Object.assign({}, st().pulih, { cara }), yakinPulih: false }),
    pulihSimpan: async () => { const x = st().pulih; const r = B.susunBayarSesudahHapus(kini(), st().orangBon, x.nominal, x.cara, x.catatan, waktu(), st().yakinPulih); if (r.perluYakin) return set({ yakinPulih: true, kabar: r.tolak, kabarAwas: true }); if (await tulis(r)) set({ lembarBon: null, yakinPulih: false, pulih: { nominal: '', cara: 'Tunai', catatan: '' } }); },
    // ---- THR
    tahunGeser: ({ arah }) => set({ tahun: Math.min(2100, Math.max(2020, st().tahun + Number(arah))), thrOrang: null }),
    thrBuka: ({ kunci }) => set({ thrOrang: st().thrOrang === kunci ? null : kunci, beri: { bentuk: '', lain: '', nilai: '' }, kabar: '' }), thrTutup: () => set({ thrOrang: null }),
    beriBentuk: ({ nama, n }) => set({ beri: { bentuk: nama, lain: '', nilai: String(n || '') } }), beriKetik: (v, el) => { const b = Object.assign({}, st().beri); b[el.dataset.kolom] = String(v).slice(0, 40); if (el.dataset.kolom === 'lain') b.bentuk = ''; set({ beri: b }); },
    beriSimpan: async () => { const b = st().beri; if (await tulis(P.susunBeriThr(kini(), st().thrOrang, st().tahun, b.bentuk || b.lain, b.nilai, waktu()))) set({ thrOrang: null }); },
    thrSerah: async ({ id }) => { if (await tulis(P.susunSerahThr(id, waktu()))) set({ thrOrang: null }); }, thrHapus: async ({ id }) => { if (await tulis(P.susunHapusThr(id))) set({ thrOrang: null }); },
    usulBentuk: ({ nama }) => set({ usulBentuk: nama }), usulPakai: async () => { await tulis(P.susunUsulThr(kini(), st().tahun, st().usulBentuk, waktu())); },
    // ---- USAHA (B1, owner 16 Nov 2026): owner menulis setelan langsung; Ben mengirim USUL ke owner (papan Persetujuan); karyawan melihat saja
    tabU: ({ t }) => set({ tabU: t, kabar: '', uBarang: null, uPasang: null }),
    // B2 (owner 17 Nov 2026): daftar faktur (saring) + rekap faktur pajak bulan ini (owner) — unduh CSV untuk Coretax / konsultan
    uFSaring: ({ t }) => set({ uFSaring: t }),
    uFBulan: ({ arah }) => { const b = String(st().uFBulan || hariIniIso(kini()).slice(0, 7)); const d = new Date(Date.UTC(+b.slice(0, 4), +b.slice(5, 7) - 1 + (Number(arah) || 0), 1)); set({ uFBulan: d.toISOString().slice(0, 7) }); },
    uFUnduh: () => { const R = FK.fkRekapBulan(String(st().uFBulan || hariIniIso(kini()).slice(0, 7)), kini()); if (!R.baris.length) return set({ kabar: 'Bulan ' + R.bulan + ' belum punya faktur', kabarAwas: true });
      try { const blob = new Blob(['\ufeff' + R.csv], { type: 'text/csv;charset=utf-8' }); const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = 'rekap-faktur-' + R.bulan + '.csv'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 4000);
        set({ kabar: 'Rekap faktur ' + R.bulan + ' diunduh — ' + R.baris.length + ' faktur, nilai ' + RP(R.jumlah) + (R.tanpaNpwp ? ' · ' + R.tanpaNpwp + ' tanpa NPWP pembeli' : ''), kabarAwas: false }); }
      catch (e) { set({ kabar: 'Gagal mengunduh: ' + (e && e.message ? e.message : e), kabarAwas: true }); } },
    uUbahTingkat: () => set({ uEdit: HT.htAtur().tingkat.map((x) => ({ id: x.id, nama: x.nama, potKg: String(x.potKg) })), uPasang: null, kabar: '' }),
    uKetikT: (v, el) => { const e = JSON.parse(JSON.stringify(st().uEdit || [])); const i = Number(el.dataset.i); if (!e[i]) return; e[i][el.dataset.kolom] = String(v).slice(0, el.dataset.kolom === 'nama' ? 24 : 9); set({ uEdit: e }); },
    uTambahT: () => set({ uEdit: (st().uEdit || []).concat([{ id: '', nama: '', potKg: '0' }]) }),
    uLepasT: ({ i }) => set({ uEdit: (st().uEdit || []).filter((x, k) => k !== Number(i)) }),
    uBatalT: () => set({ uEdit: null, kabar: '' }),
    uSimpanT: async () => { if (await tulis(susunHT({ jenis: 'tingkat', tingkat: st().uEdit || [] }))) set({ uEdit: null }); },
    uPasangBuka: ({ t }) => set({ uPasang: st().uPasang === t ? null : t, uCariO: '', kabar: '' }),
    uCariO: (v) => set({ uCariO: String(v || '').slice(0, 30) }),
    uPasangOrang: async ({ kunci, nama }) => { await tulis(susunHT({ jenis: 'orang', orang: kunci, nama, tingkatId: st().uPasang })); },
    kTingkat: async ({ t }) => { const d = st().kartu; if (d) await tulis(susunHT({ jenis: 'orang', orang: d.kunci, nama: d.nama, tingkatId: t || '' })); },
    uPilihT: ({ t }) => set({ uT: t, uBarang: null, kabar: '' }),
    uCariB: (v) => set({ uCariB: String(v || '').slice(0, 30) }),
    uBukaBarang: ({ barang }) => { const b = st().uBarang; if (b && b.barang === barang) return set({ uBarang: null }); const n = (HT.htAtur().barang[tingkatPilih()] || {})[barang]; set({ uBarang: { barang, harga: n ? String(n) : '' }, kabar: '' }); },
    uKetikB: (v) => set({ uBarang: Object.assign({}, st().uBarang || {}, { harga: String(v || '').slice(0, 14) }) }),
    uSimpanB: async () => { const b = st().uBarang; if (b && await tulis(susunHT({ jenis: 'barang', tingkatId: tingkatPilih(), barang: b.barang, harga: b.harga }))) set({ uBarang: null }); },
    // owner 24 Nov 2026: saran harga grosir per jumlah karung — jenjang per karung, owner saja
    uBukaGrosir: ({ barang }) => { const g = st().uGrosir; if (g && g.barang === barang) return set({ uGrosir: null }); const J = (HT.htAtur().grosir || {})[barang] || [];
      set({ uGrosir: { barang, jenjang: [0, 1, 2, 3, 4].map((i) => (J[i] ? { min: String(J[i].min), harga: String(J[i].harga) } : { min: '', harga: '' })) }, kabar: '' }); },
    uKetikG: (v, el) => { const g = JSON.parse(JSON.stringify(st().uGrosir || { jenjang: [] })); const i = Number(el.dataset.i); if (!g.jenjang[i]) return; g.jenjang[i][el.dataset.kolom === 'harga' ? 'harga' : 'min'] = String(v || '').slice(0, 14); set({ uGrosir: g }); },
    uSimpanG: async () => { const g = st().uGrosir; if (g && await tulis(susunHT({ jenis: 'grosir', barang: g.barang, jenjang: g.jenjang }))) set({ uGrosir: null }); },
    uHapusG: async () => { const g = st().uGrosir; if (g && await tulis(susunHT({ jenis: 'grosir', barang: g.barang, jenjang: [] }))) set({ uGrosir: null }); },
    uHapusB: async () => { const b = st().uBarang; if (b && await tulis(susunHT({ jenis: 'barang', tingkatId: tingkatPilih(), barang: b.barang, harga: '' }))) set({ uBarang: null }); },
    uKhususBaru: ({ kunci, nama }) => { set({ keluarga: 'usaha', tabU: 'khusus', kartu: null, uKhusus: { id: '', orang: kunci || '', nama: nama || '', barang: '', harga: '', mulai: waktu().tanggal, sampai: '', catatan: '' }, uCariK: '', uCariKB: '', kabar: '' }); ingatTab(); },
    uKhususBuka: ({ id }) => { const x = HT.htAtur().khusus.find((y) => y.id === id); if (x) set({ keluarga: 'usaha', tabU: 'khusus', kartu: null, uKhusus: { id: x.id, orang: x.orang, nama: x.nama, barang: x.barang, harga: String(x.harga), mulai: x.mulai, sampai: x.sampai, catatan: x.catatan }, kabar: '' }); },
    uKetikK: (v, el) => { const k = el.dataset.kolom; const x = Object.assign({}, st().uKhusus || {}); x[k] = String(v || '').slice(0, k === 'catatan' ? 80 : k === 'harga' ? 14 : 10); set({ uKhusus: x }); },
    uCariK: (v) => set({ uCariK: String(v || '').slice(0, 30) }), uCariKB: (v) => set({ uCariKB: String(v || '').slice(0, 30) }),
    uPilihKOrang: ({ kunci, nama }) => set({ uKhusus: Object.assign({}, st().uKhusus || {}, { orang: kunci || '', nama: nama || '' }), uCariK: '' }),
    uPilihKBarang: ({ barang }) => set({ uKhusus: Object.assign({}, st().uKhusus || {}, { barang: barang || '' }), uCariKB: '' }),
    uSimpanK: async () => { const x = st().uKhusus; if (x && await tulis(susunHT(Object.assign({ jenis: 'khusus' }, x)))) set({ uKhusus: null }); },
    uHapusK: async () => { const x = st().uKhusus; if (x && x.id && await tulis(susunHT({ jenis: 'hapusKhusus', id: x.id }))) set({ uKhusus: null }); },
    uTutupK: () => set({ uKhusus: null, kabar: '' }),
    // ---- atur (angka & daftar kebijakan owner)
    // owner 26 Nov 2026 (cap langganan): isian cap & simpan sendiri — mulai = hari disimpan pertama kali; hentikan = cap berhenti bertambah (nota lama tetap)
    // owner 26 Nov 2026 (cek bon dari HP, rules v23)
    cekBonBuat: async ({ kunci }) => { if (bukanOwner(opsi.akun ? opsi.akun() : null)) return set({ kabar: 'Tautan cek bon dibuat owner', kabarAwas: true }); const O = B.lembarBon(kini(), kunci); if (O) await tulis(BP.bpSusunBuat(O.nama, kini(), waktu())); },
    cekBonCabutTanya: ({ kunci }) => set({ cekBonCabut: kunci }),
    cekBonCabut: async ({ kunci }) => { const O = B.lembarBon(kini(), kunci); if (O && await tulis(BP.bpSusunCabut(O.nama))) set({ cekBonCabut: null }); },
    cekBonWa: ({ kunci }) => { const O = B.lembarBon(kini(), kunci); const D = O ? BP.bpUntuk(O.nama) : null; if (!D) return;
      const url = BP.bpTautan(D.id, dasarTautan(), opsi.proyekId ? opsi.proyekId() : ''); const nomor = tkWaNomor(String(O.kontak || '').replace(/\D/g, ''));   // PBP-11
      try { window.open('https://wa.me/' + nomor + '?text=' + encodeURIComponent(BP.bpPesanWa(ntTampil(O.nama), url)), '_blank'); } catch (e) { set({ kabar: 'WhatsApp tidak bisa dibuka — salin tautannya', kabarAwas: true }); } },
    capKetik: (v, el) => { const A = CG.capAtur(); const c = Object.assign({ minRp: String(A.minRp), penuh: String(A.penuh), hadiah: A.hadiah }, st().capIsi || {}); c[el.dataset.kolom] = String(v || '').slice(0, el.dataset.kolom === 'hadiah' ? 80 : 12); set({ capIsi: c }); },
    capSimpan: async () => { const A = CG.capAtur(); const w = waktu(); if (await tulis(CG.susunAturCap(Object.assign({}, st().capIsi || {}, { mulai: A.mulai || w.tanggal }), w))) set({ capIsi: null }); },
    capHenti: async () => { if (await tulis(CG.susunAturCap({ mulai: '' }, waktu()))) set({ capIsi: null }); },
    bukaAtur: () => { if (st().atur) return set({ atur: null }); const a = P.aturPelanggan(); set({ atur: { hariIngatRutin: String(a.hariIngatRutin), berlakuPenawaranHari: String(a.berlakuPenawaranHari), tarifOngkir: String(a.tarifOngkir), pengantarAntar: a.pengantarAntar.slice(), kendaraanAntar: a.kendaraanAntar.slice(), tempoBawaan: String(a.tempoBawaan), stopBonHari: String(a.stopBonHari), hariTagih: String(a.hariTagih), syaratBulan: String(a.syaratBulan), syaratNota: String(a.syaratNota), syaratHari: String(a.syaratHari), batasOrangBaru: String(a.batasOrangBaru), kosongKali: String(a.kosongKali / 10).replace('.', ','), notaBesar: String(a.notaBesar), tagihHari: String(a.tagihHari), macetHari: String(a.macetHari), anggaranThr: String(a.anggaranThr), umurBatas: a.umurBatas.map(String), tertagihHari: String(a.tertagihHari), bonMundurStaf: String(a.bonMundurStaf), bonRecehBatas: String(a.bonRecehBatas), salamTagih: a.salamTagih, ciriDaftar: a.ciriDaftar.map((c) => Object.assign({}, c)), arahDaftar: a.arahDaftar.slice(), titipDaftar: a.titipDaftar.slice(), alasanHapus: a.alasanHapus.slice(), bentukThr: a.bentukThr.map((b) => Object.assign({}, b)) }, bersih: null, kabar: '' }); },
    aturKetik: (v, el) => { const a = JSON.parse(JSON.stringify(st().atur)); const k = el.dataset.kolom; const i = el.dataset.i; const sub = el.dataset.sub; if (i === undefined) a[k] = String(v).slice(0, k === 'salamTagih' ? 200 : 14); else if (sub) a[k][Number(i)][sub] = String(v).slice(0, 40); else a[k][Number(i)] = String(v).slice(0, 40); set({ atur: a }); },
    aturMundur: ({ n }) => { const a = JSON.parse(JSON.stringify(st().atur)); a.bonMundurStaf = String(n); set({ atur: a }); },   // owner 16 Des 2026 (bayar bon yang rapi)
    aturHariTagih: ({ h: hr }) => { const a = JSON.parse(JSON.stringify(st().atur)); a.hariTagih = String(hr); set({ atur: a }); },   // owner 26 Nov 2026 (A105)
    aturGrup: ({ i, grup }) => { const a = JSON.parse(JSON.stringify(st().atur)); a.ciriDaftar[Number(i)].grup = grup; set({ atur: a }); },
    aturTambah: ({ daftar: k }) => { const a = JSON.parse(JSON.stringify(st().atur)); a[k].push(k === 'ciriDaftar' ? { nama: '', grup: 'lain' } : k === 'bentukThr' ? { nama: '', n: 0 } : ''); set({ atur: a }); },
    aturLepas: ({ daftar: k, i }) => { const a = JSON.parse(JSON.stringify(st().atur)); a[k].splice(Number(i), 1); set({ atur: a }); },
    // putaran 23b: Bersihkan ciri yang dicabut — pratinjau dulu (tanpa menulis), cadangan hari ini, dua ketukan; hasil per batch lalu lembarnya hilang di kunjungan berikut
    bsBersihkan: async () => { const b = st().bersih || {}; if (b.menulis) return; const r = P.susunBersihkanCiri(kini(), !!b.yakin);
      if (r.perluYakin) return set({ bersih: { yakin: true }, kabar: r.tolak, kabarAwas: true }); if (r.tolak) return set({ bersih: null, kabar: r.tolak, kabarAwas: true });
      set({ bersih: { menulis: true } });
      try { const x = await perbaruiKolom(r.ubahKolom, r.ringkas); const KATA = { ok: 'tersimpan', antre: 'masuk antrean (terkirim begitu tersambung)', gagal: 'DITOLAK', simulasi: 'SIMULASI' };
        const baris = (x.potongan || []).map((p, i) => 'Batch ' + (i + 1) + ' dari ' + r.ubahKolom.length + ': ' + p.n + ' dokumen — ' + (KATA[p.keadaan] || p.keadaan) + (p.pesan ? ' (' + p.pesan + ')' : ''));
        set({ bersih: { hasil: { baris, kartu: r.rincian.kartu.length, cip: r.rincian.cip, atur: r.rincian.atur, gagal: !!x.gagal } }, kabar: (x.simulasi ? 'SIMULASI — ' : '') + (x.gagal ? 'Pembersihan berhenti — ' + (x.pesan || 'ada batch yang ditolak') : 'Bersih: ' + r.rincian.kartu.length + ' kartu, ' + r.rincian.cip + ' cip dibuang' + (r.rincian.atur ? ', setelan cip ikut' : '') + '. Unduh cadangan baru sekarang.'), kabarAwas: !!x.gagal }); }
      catch (e) { set({ bersih: null, kabar: 'GAGAL membersihkan: ' + (e && e.message ? e.message : e), kabarAwas: true }); } },
    bsBukaKartu: ({ kunci }) => { set({ atur: null, bersih: null }); bukaKartu(kunci); },
    simpanAtur: async () => { const a = st().atur; if (!a) return; const isi = Object.assign({}, a, { kosongKali: String(Math.round((Number(String(a.kosongKali).replace(',', '.')) || 0) * 10)) }); if (await tulis(P.susunAturPelanggan(isi, waktu()))) set({ atur: null }); },
  };
  delegasi(akar, AKSI);

  function gambar() {
    if (!tampil || terkunci()) { _kotor = true; return; } _kotor = false; _kunciLuar = kunciLuar();
    const s = st(); const sumber = sumberData(); const d = kini();
    pasang(akar, h`
      <div class="latar-bola"><div class="bola emas"></div><div class="bola platina"></div><div class="bola sampanye"></div></div>
      <header class="kepala-jual">
        <div><div class="serif" style="font-size: 26px;">Pelanggan</div><div class="ket">${tanggalPendek(hariIniIso(d))} · ${sumber.jenis === 'firestore' ? opsi.statusRingkas() : sumber.jenis === 'cadangan' ? 'membaca cadangan' : 'belum tersambung'}</div></div>
        <div style="display: flex; gap: 8px; align-items: center;">${opsi.lonceng ? mentah(opsi.lonceng()) : ''}<div class="pil pil-akun ${sumber.jenis === 'firestore' ? '' : 'kedip'}" data-pil-akun title="Akun yang masuk · ketuk untuk Keluar">${sumber.jenis === 'firestore' ? opsi.statusRingkas() : sumber.jenis === 'cadangan' ? 'CADANGAN' : 'belum ada data'}</div>
          <div class="tombol-mode" data-aksi="mode">${mentah(IKON[opsi.mode() === 'gelap' ? 'terang' : 'gelap'])}</div></div>
      </header>
      ${s.kabar ? h`<div class="pita-info ${s.kabarAwas ? 'awas' : 'emas'}" data-k="kabar" data-aksi="tutupKabar" style="cursor: pointer;">${s.kabar}</div>` : ''}
      <div class="jalur" data-k="keluarga">${KELUARGA.filter(([id]) => id !== 'thr' || !bukanOwner(opsi.akun ? opsi.akun() : null)).map(([id, nm]) => h`<div class="seg ${s.keluarga === id ? 'aktif' : ''}" data-aksi="keluarga" data-ke="${id}">${nm}</div>`)}</div>
      ${s.atur ? gambarAtur(s) : s.kartu ? gambarKartu(s) : s.baru ? gambarBaru(s) : s.gabung ? gambarGabung(s) : s.keluarga === 'bon' ? gambarBon(s, d) : s.keluarga === 'usaha' ? gambarUsaha(s, d) : s.keluarga === 'thr' && !bukanOwner(opsi.akun ? opsi.akun() : null) ? gambarThr(s, d) : gambarKenali(s, d)}
    `);
    gulirkan(akar, RP);
  }
  const sk = (o, kelas) => mentah(svgSketsa(o.sk || P.sketsa(o), kelas));
  const barisOrang = (o, ekstra) => h`<div class="jawab" data-k="o-${o.kunci}" data-aksi="bukaKartu" data-kunci="${o.kunci}"><span class="kiri">${sk(o)}<div><span class="nm">${o.nama}</span><span class="w">${o.sub || P.julukan(o)}</span>${o.datang ? h`<span class="w">${o.datang}</span>` : ''}</div></span><span class="kanan" style="text-align: right;">${ekstra || ''}${o.utang > 0 ? h`<span class="w awas-teks">bon ${RP(o.utang)}</span>` : ''}</span></div>`;

  // ---------- KENALI ----------
  function gambarKenali(s, d) {
    const W = P.susunWajah(d, s.cari);
    return h`<section class="pl-kenali" data-k="kenali">
      <div class="jalur kisi" data-k="tabK">${TAB_K.map(([id, nm]) => h`<div class="seg ${s.tabK === id ? 'aktif' : ''}" data-aksi="tabK" data-t="${id}">${nm}</div>`)}</div>
      ${s.tabK === 'wajah' ? gambarWajah(s, W) : s.tabK === 'tampah' ? gambarTampah(s, d) : s.tabK === 'belanja' ? gambarBelanja(s, d) : s.tabK === 'jam' ? gambarJam(d) : s.tabK === 'minggu' ? gambarMinggu(d) : s.tabK === 'benang' ? gambarBenang(s, d) : gambarHafal(s, d)}
      ${W.kembar.length ? h`<div class="kartu" data-k="kembar" style="gap: 6px;"><div class="label">Mungkin orang yang sama — ketuk untuk memeriksa (tidak pernah digabung sendiri)</div>${W.kembar.map((p) => h`<div class="jawab" data-k="kb-${p.k}" data-aksi="bukaGabung" data-pasangan="${p.k}" data-a="${p.a}"><span class="kiri"><div><span class="nm">${p.teks}</span></div></span><span class="ket">periksa ›</span></div>`)}</div>` : ''}
      ${W.belumJadi.length ? h`<div class="pita-info" data-k="belum-jadi" style="cursor: pointer;" data-aksi="bukaKartu" data-kunci="${W.belumJadi[0].kunci}">${W.belumJadi.length} nama belum jadi (mis. "${W.belumJadi[0].nama}") — ketuk untuk membetulkan</div>` : ''}
      <div class="tombol-baris"><div class="kaca-btn putus" data-aksi="bukaBaru">＋ Orang baru</div>${bukanOwner(opsi.akun ? opsi.akun() : null) ? '' : h`<div class="kaca-btn" data-aksi="bukaAtur">Atur: cip ciri, arah, bangku kosong, tagihan, THR</div>`}</div>
    </section>`;
  }
  function gambarWajah(s, W) {
    return h`<div data-k="wajah" style="display: flex; flex-direction: column; gap: 10px;">
      <input class="ketik-nama" id="plCari" type="text" placeholder="Cari nama… atau lihat wajahnya di bawah" value="${s.cari}" data-ketik="cari">
      <div class="ket">${W.kiniTeks}. Gambar disusun dari ciri di kartu: perawakan, kumis/janggut, kerudung/peci/topi, kacamata, uban/botak/rambut panjang; kiri bawah = datang naik apa, kanan bawah = biasa beli apa.</div>
      ${W.daftar.length ? h`<div class="sk-dinding" data-k="dinding">${W.daftar.map((o, i) => h`<div class="polaroid" data-k="pf-${o.kunci}" data-aksi="bukaKartu" data-kunci="${o.kunci}" style="--urut: ${Math.min(i, 24)};">${o.titik ? h`<span class="titik ${o.titik === 'tadi' ? '' : 'awas'}">${o.titik}</span>` : ''}${sk(o)}<div class="cp">${o.nama}</div><div class="sb">${o.sub}</div></div>`)}</div>` : h`<div class="menolak">Tidak ada nama yang cocok.</div>`}
      <div class="ket" data-k="kaki-kenali">${W.kakiTeks}</div>
    </div>`;
  }
  function gambarTampah(s, d) {
    const T = P.susunTampah(d, s.tampi);
    return h`<div data-k="tampah" style="display: flex; flex-direction: column; gap: 10px;">
      <div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px;"><span class="ket">${T.info}</span>${T.riwayat.length ? h`<span style="display: flex; gap: 12px;"><span class="ket tautan" data-aksi="tampiMundur">mundur satu</span><span class="ket tautan" data-aksi="tampiUlang">ulangi</span></span>` : ''}</div>
      ${T.tanya ? h`<div class="kartu" data-k="tanya" style="gap: 8px;"><div class="label">${T.label}</div><div class="tp-tanya">${T.tanya.c}?</div><div class="ket">${T.kalau}</div>
        <div class="tp-jawab"><div class="kaca-btn aktif emas" data-aksi="tampiJawab" data-j="ya">YA</div><div class="kaca-btn" data-aksi="tampiJawab" data-j="bukan">BUKAN</div></div><div class="kaca-btn putus" data-aksi="tampiJawab" data-j="entah">tidak kelihatan — tanya yang lain</div></div>` : ''}
      ${T.ketemu ? h`<div class="kartu" data-k="ketemu" style="display: grid; grid-template-columns: 76px minmax(0, 1fr); gap: 12px; align-items: center; cursor: pointer;" data-aksi="bukaKartu" data-kunci="${T.ketemu.kunci}">${sk(T.ketemu, 'besar')}<div><div class="ket">tinggal satu —</div><div class="tp-tanya" style="font-size: 23px;">${T.ketemu.nama}</div><div class="ket">${T.ketemu.datang}</div><div class="ket tautan">buka kartunya ›</div></div></div>` : ''}
      ${T.sama ? h`<div class="pita-info">${T.sisa.length} orang ini tidak bisa dibedakan lagi dari cirinya — cirinya sama, atau pembedanya tadi dijawab "tidak kelihatan". Yang jamnya cocok dengan sekarang di atas.</div><div class="kartu" style="gap: 0;">${T.sisa.map((o) => h`<div class="jawab" data-k="ts-${o.kunci}" data-aksi="bukaKartu" data-kunci="${o.kunci}"><span class="kiri"><div><span class="nm">${o.nama}</span><span class="w">${o.sub}</span></div></span><span class="w">${o.jamTeks}</span></div>`)}</div>` : ''}
      ${T.buntu ? h`<div class="pita-info awas">Tidak ada yang tersisa — mungkin orang baru, atau cirinya belum pernah diisi. Mundur satu atau ulangi.</div>` : ''}
      <div class="tp" data-k="tp">${T.orang.map((o) => h`<div class="tp-butir f${o.warna} ${o.sekarang ? 'kini' : ''} ${T.orang.length === 1 ? 'satu' : ''}" data-k="tb-${o.kunci}" style="left: ${o.kiri}%; top: ${o.atas}%;" data-aksi="bukaKartu" data-kunci="${o.kunci}">${P.inisial(o.nama)}</div>`)}</div>
      ${T.lebih ? h`<div class="ket">Tampah cuma memuat 25 orang; ${T.lebih} lagi belum tergambar — jawab satu pertanyaan lagi.</div>` : ''}
      ${T.riwayat.length ? h`<div class="jalur bungkus" data-k="riwayat-tampi">${T.riwayat.map((r) => h`<div class="seg aktif" style="cursor: default;">${r}</div>`)}</div>` : ''}
      ${T.lempar.length ? h`<div class="kartu" data-k="lempar" style="gap: 5px;"><div class="label">Terlempar dari tampah — masih bisa diketuk</div><div class="jalur bungkus">${T.lempar.map((x) => h`<div class="seg" data-aksi="bukaKartu" data-kunci="${x.kunci}">${x.nama} · ${x.sebab}</div>`)}</div></div>` : ''}
      <div class="ket">Layar memilih pertanyaan yang membelah sisa orang paling rata, jadi dua–empat jawaban biasanya cukup. Bertepi putih = jam biasanya datang cocok dengan sekarang. ${T.tanpaCiri} orang belum punya ciri — tidak bisa ditampi.</div>
    </div>`;
  }
  function gambarBelanja(s, d) {
    const L = P.susunBelanja(d, s.notaKunci, s.keranjang);
    return h`<div data-k="belanja" style="display: flex; flex-direction: column; gap: 10px;">
      ${L.nota.length ? h`<div class="kartu" data-k="nota-tanpa" style="gap: 5px;"><div class="label">${L.nota.length} nota besar hari ini belum bernama (≥ ${RP(L.notaBesar)})</div>
        ${L.nota.map((n) => h`<div class="jawab ${L.dipilih === n.kunci ? 'dipilih' : ''}" data-k="nt-${n.kunci}" data-aksi="notaPilih" data-kunci="${n.kunci}"><span class="kiri"><div><span class="nm">${n.jam} · ${n.teks}</span><span class="w">${n.baris} baris</span></div></span><span class="n">${RP(n.n)}</span></div>`)}
        ${L.kecil ? h`<div class="ket">${L.kecil} nota di bawah ${RP(L.notaBesar)} tidak ditagih namanya — menuliskannya cuma memperlambat antrean.</div>` : ''}</div>` : h`<div class="pita-info">Semua nota besar hari ini sudah bernama.${L.kecil ? ' ' + L.kecil + ' nota kecil dibiarkan tanpa nama.' : ''}</div>`}
      <div class="kartu" data-k="barang" style="gap: 6px;"><div class="label">Atau ketuk yang sedang dibelinya</div><div class="jalur bungkus">${L.barang.map((b) => h`<div class="seg ${b.aktif ? 'aktif' : ''}" data-aksi="barangPilih" data-kunci="${b.kunci}">${b.nama}</div>`)}</div></div>
      <div class="ket">${!L.adaIsi ? 'Pilih nota tanpa nama di atas — atau ketuk barang yang sedang dibelinya.' : L.tebak.length + ' orang biasa membeli ini' + (L.dipilih ? ' · nota ' + L.nota.find((n) => n.kunci === L.dipilih).jam : ' · jam sekarang (' + L.waktu + ')')}</div>
      ${L.adaIsi && !L.tebak.length ? h`<div class="pita-info">Belum ada yang biasa membeli ini. Mungkin orang baru.</div>` : ''}
      ${L.tebak.length ? h`<div class="kartu" data-k="tebak" style="gap: 0;">${L.tebak.map((o) => h`<div class="jawab" data-k="tb-${o.kunci}"><span class="kiri" data-aksi="bukaKartu" data-kunci="${o.kunci}">${sk(o)}<div><span class="nm">${o.nama} <span class="pil" style="font-size: 9px;">${o.yakin}</span></span><span class="w">${o.alasan}</span><span class="w">${P.julukan(o)}</span></div></span>
        ${L.dipilih ? h`<div class="kaca-btn aktif kecil" data-aksi="iniDia" data-nota="${L.dipilih}" data-kunci="${o.kunci}">ini dia</div>` : h`<span class="ket tautan" data-aksi="bukaKartu" data-kunci="${o.kunci}">kartu ›</span>`}</div>`)}</div>` : ''}
    </div>`;
  }
  function gambarJam(d) {
    const J = P.susunJam(d);
    return h`<div data-k="jam" style="display: flex; flex-direction: column; gap: 10px;">
      <div class="jd" data-k="jd">${J.angka.map((a) => h`<span class="jd-angka ${a.kini ? 'kini' : ''}" style="left: ${a.kiri}%; top: ${a.atas}%;">${a.t}</span>`)}<div class="jd-jarum" style="transform: rotate(${J.sudut}deg);"></div><div class="jd-pusat"></div>
        ${J.orang.map((o) => h`<div class="jd-orang f${o.warna} ${o.dekat ? 'dekat' : ''} ${o.diharap ? 'harap' : ''}" data-k="jo-${o.kunci}" style="left: ${o.kiri}%; top: ${o.atas}%;" data-aksi="bukaKartu" data-kunci="${o.kunci}">${P.inisial(o.nama)}</div>`)}</div>
      <div class="ket">Tiap orang duduk di jam biasanya ia datang (06–17). Jarum merah = sekarang. Bertepi emas = jamnya dekat dan belum datang hari ini; berpendar = memang sudah waktunya menurut selangnya.</div>
      <div class="kartu" data-k="sekitar" style="gap: 0;"><div class="label">${J.sekitarTeks}</div>${J.sekitar.length ? J.sekitar.map((o) => barisOrang(o, h`<span class="w">${o.jamTeks}</span>`)) : h`<div class="menolak" style="padding: 6px 0;">tidak ada</div>`}</div>
      <div class="ket">${J.tanpaJam} orang tidak duduk di jam ini: belum dikenali atau belum pernah tercatat jamnya.</div>
    </div>`;
  }
  function gambarMinggu(d) {
    const M = P.susunMinggu(d);
    return h`<div data-k="minggu" style="display: flex; flex-direction: column; gap: 10px;">
      <div class="pita-info">Hari ini ${M.hariNama}. Yang separuh lebih kedatangannya jatuh di hari ini: ${M.kuat.join(', ') || 'tidak ada'}.</div>
      <div class="kartu" data-k="km" style="gap: 0;"><div class="km"><span></span>${P.NAMA_HARI.map((n, i) => h`<span class="km-hd ${i === M.hariKe ? 'kini' : ''}">${n}</span>`)}</div>
        ${M.daftar.map((o) => h`<div class="km km-baris" data-k="kmb-${o.kunci}" data-aksi="bukaKartu" data-kunci="${o.kunci}"><div><div class="nm">${o.nama}</div><div class="ket" style="font-size: 9.5px;">${o.kali}</div></div>${o.sel.map((c) => h`<span class="km-sel ${c.kelas} ${c.kini ? 'kini' : ''}">${c.n || ''}</span>`)}</div>`)}</div>
      <div class="ket">Bulatan penuh = separuh lebih kedatangannya jatuh di hari itu. Angkanya = berapa kali. ${M.kurang} orang belum tiga kali datang — belum dibaca harinya.</div>
    </div>`;
  }
  function gambarBenang(s, d) {
    const N = P.susunBenang(d, s.benangSiapa); const t = s.titip; const nm = (k) => { const o = N.semua.find((x) => x.kunci === k); return o ? o.nama : k; };
    return h`<div data-k="benang" style="display: flex; flex-direction: column; gap: 10px;">
      <div class="bm" data-k="bm"><span class="bm-sisi" style="left: 8px;">yang datang</span><span class="bm-sisi" style="right: 8px;">yang punya urusan</span>
        ${N.tali.map((x, i) => h`<div class="bm-tali ${x.redup ? 'redup' : ''}" data-k="tl-${i}" style="left: ${x.kiri}%; top: ${x.atas}%; width: ${x.panjang}%; transform: rotate(${x.sudut}deg);"></div>`)}${N.tali.map((x, i) => h`<span class="bm-kali" data-k="tk-${i}" style="left: ${x.tkiri}%; top: ${x.tatas}%;">${x.kali}</span>`)}
        ${N.pin.map((o) => h`<div class="bm-pin ${o.aktif ? 'aktif' : ''}" data-k="bp-${o.kunci}" style="left: ${o.kiri}%; top: ${o.atas}%;" data-aksi="benangSiapa" data-kunci="${o.kunci}"><div class="ft f${o.warna}">${P.inisial(o.nama)}</div><div class="nm">${o.pendek}</div></div>`)}</div>
      ${!N.pin.length ? h`<div class="pita-info">Papannya masih kosong — belum ada catatan orang yang datang untuk orang lain.</div>` : ''}${N.sembunyi ? h`<div class="ket">Papan memuat 5 orang per sisi (yang paling sering didahulukan). ${N.sembunyi} benang lain tetap ada di daftar bawah.</div>` : ''}
      ${t ? h`<div class="kartu" data-k="titip-form" style="gap: 8px;"><div class="kepala-lembar"><div class="label">Yang datang bukan orangnya</div><div class="kaca-btn" data-aksi="titipTutup">tutup</div></div>
        ${(() => { const q = P.plPolos(s.titipCari) || String(s.titipCari || '').trim().toLowerCase(); const saring = (daftar) => { const cocok = q ? daftar.filter((o) => P.plPolos(o.nama).indexOf(q) >= 0 || o.nama.toLowerCase().indexOf(q) >= 0) : daftar; return { tampil: cocok.slice(0, 60), sisa: Math.max(0, cocok.length - 60), n: cocok.length }; };
          const D1 = saring(N.semua.filter((o) => o.kunci !== t.untuk && (!t.dari || o.kunci === t.dari))); const D2 = t.dari ? saring(N.semua.filter((o) => o.kunci !== t.dari && (!t.untuk || o.kunci === t.untuk))) : null;
          return h`<input class="ketik-nama" id="plTitipCari" type="text" placeholder="cari nama… (${N.semua.length} orang di buku)" value="${s.titipCari}" data-ketik="titipCari">
        <div class="ket">Siapa yang datang${t.dari ? ': ' + nm(t.dari) + ' (ketuk lagi untuk mengganti)' : ' · ' + D1.n + ' nama'}</div><div class="jalur bungkus">${D1.tampil.map((o) => h`<div class="seg ${t.dari === o.kunci ? 'aktif' : ''}" data-aksi="titipPilih" data-kolom="dari" data-kunci="${o.kunci}">${o.nama}</div>`)}${D1.sisa ? h`<div class="ket">+${D1.sisa} lagi — ketik namanya di kotak cari</div>` : ''}</div>
        ${D2 ? h`<div class="ket">Ia datang untuk siapa${t.untuk ? ': ' + nm(t.untuk) + ' (ketuk lagi untuk mengganti)' : ' · ' + D2.n + ' nama'}</div><div class="jalur bungkus">${D2.tampil.map((o) => h`<div class="seg ${t.untuk === o.kunci ? 'aktif' : ''}" data-aksi="titipPilih" data-kolom="untuk" data-kunci="${o.kunci}">${o.nama}</div>`)}${D2.sisa ? h`<div class="ket">+${D2.sisa} lagi — ketik namanya di kotak cari</div>` : ''}</div>` : ''}`; })()}
        ${t.untuk ? h`<div class="ket">Urusannya apa</div><div class="jalur bungkus">${N.jenis.map((j) => h`<div class="seg ${t.apa === j ? 'aktif' : ''}" data-aksi="titipPilih" data-kolom="apa" data-kunci="${j}">${j}</div>`)}</div>` : ''}
        <div class="ket">${t.dari && t.untuk ? nm(t.dari) + ' yang datang, tapi urusannya milik ' + nm(t.untuk) + '. Nota, bon, dan pembayarannya tetap dicatat atas nama ' + nm(t.untuk) + '.' : 'Ini BUKAN menyatukan nama: dua-duanya tetap orang yang berbeda. Yang dicatat cuma siapa biasa datang untuk siapa.'}</div>
        <div class="kaca-btn aktif emas" data-aksi="titipSimpan">CATAT</div></div>` : h`<div class="kaca-btn putus" data-aksi="titipBuka">＋ Yang datang bukan orangnya</div>`}
      <div class="kartu" data-k="benang-daftar" style="gap: 0;"><div class="label">${N.judul}</div>${N.baris.length ? N.baris.map((b) => h`<div class="jawab" data-k="bb-${b.id}" style="cursor: default;"><span class="kiri"><div><span class="nm">${b.teks}</span><span class="w">${b.ket}</span></div></span><span style="display: flex; gap: 6px; align-items: center;"><div class="kaca-btn aktif kecil" data-aksi="titipLagi" data-id="${b.id}">datang lagi</div><span class="ket tautan" data-aksi="titipBuang" data-id="${b.id}">buang</span></span></div>`) : h`<div class="menolak" style="padding: 6px 0;">tidak ada</div>`}</div>
      <div class="ket">Benang ditarik dari yang DATANG ke yang PUNYA urusan (ujung panah). Angkanya = sudah berapa kali. Ini bukan menyatukan nama: nota, bon, dan pembayaran tetap atas nama yang punya urusan.</div>
    </div>`;
  }
  function gambarHafal(s, d) {
    const H = P.susunHafalan(d, s.kuis); const q = s.kuis;
    return h`<div data-k="hafal" style="display: flex; flex-direction: column; gap: 10px;">
      ${H.kosong ? h`<div class="pita-info">Belum ada yang bisa dijadikan kartu hafalan — belum ada orang yang punya ciri.</div>` : ''}
      ${H.kartu ? h`<div class="ket">Kartu ${q.no + 1} dari ${H.dek}${q.hanya ? ' · mengulang yang salah' : ''} · betul ${q.benar}</div>
        <div class="kh-kartu" data-k="kh-${H.kartu.kunci}"><div class="atas">Kartu hafalan · siapa dia?</div><div class="kh-isi">${sk(H.kartu, 'besar')}<div><div class="tl">${H.kartu.tulisan}</div><div class="br">${H.kartu.ciriTeks}</div><div class="br">${H.kartu.jamBiasa}</div><div class="br">${H.kartu.beliBiasa}</div></div></div></div>
        ${H.pilihan.map((p) => h`<div class="kh-pilih ${H.sudah ? (p.benar ? 'benar' : p.dipilih ? 'salah' : 'redup') : ''}" data-k="kp-${p.kunci}" data-aksi="kuisPilih" data-kunci="${p.kunci}">${p.nama}</div>`)}
        ${H.sudah ? h`<div class="pita-info ${/^Bukan/.test(H.hasil) ? 'awas' : 'emas'}">${H.hasil}</div>` : ''}
        <div class="kaca-btn ${H.sudah ? 'aktif emas' : 'mati'}" data-aksi="kuisLanjut">${q.no + 1 >= H.dek ? 'LIHAT HASILNYA' : 'KARTU BERIKUTNYA'}</div>` : ''}
      ${H.selesai ? h`<div class="kartu" data-k="skor" style="gap: 8px;"><div class="kh-skor">Hafal ${q.benar} dari ${q.benar + q.salah.length}${q.hanya ? ' (putaran ulang — nilai yang disimpan tetap dari putaran penuh)' : ''}</div>
        ${H.salah.length ? h`<div class="label">Yang masih tertukar — ketuk untuk melihat kartunya</div>${H.salah.map((o) => barisOrang(o))}<div class="kaca-btn aktif" data-aksi="kuisUlangSalah">Ulangi ${H.salah.length} yang salah</div>` : ''}
        <div class="kaca-btn" data-aksi="kuisMulai">Mulai lagi dari awal</div></div>` : ''}
      <div class="ket">Nilai terakhir di HP ini: ${s.hafal ? s.hafal.benar + '/' + s.hafal.dari + ' (' + tanggalPendek(s.hafal.tanggal) + ')' : 'belum ada'}. Pengecohnya sengaja diambil dari orang yang cirinya paling mirip. Latihan ini tidak mengubah kartu siapa pun. ${H.tanpaCiri} orang belum punya ciri — belum bisa dijadikan kartu hafalan.</div>
    </div>`;
  }
  // ---------- KARTU / BARU / GABUNG ----------
  function gambarKartu(s) {
    const d = s.kartu; const o = P.kartuOrang(kini(), d.kunci); if (!o) return h`<div class="menolak">Orangnya tidak ditemukan.</div>`; const pratinjau = P.sketsa(Object.assign({}, o, { cip: d.cip })); const dikenali = !!(d.cip.length || String(d.catatan).trim() || String(d.arah).trim());
    const terdaftar = dikenali || P.plBatasDraf(d.batasKredit) !== null;   // PBP-8: batas bon owner meloloskan gerbang kasir walau tanpa ciri
    return h`<section class="pl-kartu" data-k="kartu-${d.kunci}">
      <div class="kepala-lembar"><div style="display: grid; grid-template-columns: 76px minmax(0, 1fr); gap: 12px; align-items: center;">${mentah(svgSketsa(pratinjau, 'besar'))}<div><div class="serif" style="font-size: 20px;">${o.nama}</div><div class="ket">${o.ringkas}</div><div class="ket">${o.datang}</div>${o.polaTeks ? h`<div class="ket">biasa beli: ${o.polaTeks}</div>` : ''}</div></div><div class="kaca-btn" data-aksi="kTutup">tutup</div></div>
      ${gambarHalaman(d.kunci, o.namaSimpan)}
      <div class="kartu" style="gap: 8px;">${o.kartu && o.kartu.namaTampil ? h`<div class="ket" data-k="kartu-nama-tercatat">Nota & bon lama tercatat atas nama "${o.namaSimpan}" — tampil sebagai "${o.nama}"${o.kartu.dok.namaTampilSejak ? ' sejak ' + tanggalPendek(o.kartu.dok.namaTampilSejak) : ''}.</div>` : h`<input class="ketik-nama" id="kNama" type="text" placeholder="Nama panggilan" value="${d.nama}" data-ketik="kKetik" data-kolom="nama">`}
        ${gambarGantiNama(s, o)}
        ${P.TANYA_CIRI.concat([['lain', 'Ciri lain']]).map(([g, judul]) => { const cip = o.ciriDaftar.filter((c) => (g === 'lain' ? !P.TANYA_CIRI.some((t) => t[0] === c.grup) : c.grup === g)); return cip.length ? h`<div class="ket" style="font-size: 10px; letter-spacing: 0.08em; text-transform: uppercase;">${judul}</div><div class="jalur bungkus">${cip.map((c) => h`<div class="seg ${d.cip.indexOf(c.nama) >= 0 ? 'aktif' : ''}" data-aksi="kCip" data-nama="${c.nama}">${c.nama}</div>`)}</div>` : ''; })}
        ${o.arahDaftar.length ? h`<div class="ket" style="font-size: 10px; letter-spacing: 0.08em; text-transform: uppercase;">Datang dari arah</div><div class="jalur bungkus">${o.arahDaftar.map((a) => h`<div class="seg ${d.arah === a ? 'aktif' : ''}" data-aksi="kArah" data-nama="${a}">${a}</div>`)}</div>` : ''}
        <input class="ketik-nama" id="kBiasa" type="text" placeholder="Yang biasa dibeli, mis. Angsa 50 kg tiap sore" value="${d.biasa}" data-ketik="kKetik" data-kolom="biasa">
        ${o.benang && o.benang.ada ? h`<div class="pita-info" data-k="kartu-benang"><b>Benang:</b> ${o.benang.untuk.map((x) => x.teks).concat(o.benang.dari.map((x) => x.teks)).join(' · ')} — nota & bon tetap atas nama yang punya urusan.</div>` : ''}
        <input class="ketik-nama" id="kCatatan" type="text" placeholder="Catatan bebas, mis. ojek, suka nitip uang" value="${d.catatan}" data-ketik="kKetik" data-kolom="catatan">
        <div class="ket catatan-larang" data-k="catatan-larang">Jangan tulis suku, agama, warna kulit, atau kesehatan.</div>
        <div class="ps-form dua"><input class="ketik-nama" id="kAsli" type="text" placeholder="Nama asli" value="${d.asli}" data-ketik="kKetik" data-kolom="asli"><input class="ketik-nama" id="kKontak" type="text" inputmode="tel" placeholder="Nomor WhatsApp" value="${d.kontak}" data-ketik="kKetik" data-kolom="kontak"></div>
        <div class="ps-form dua"><input class="ketik-nama" id="kAlamat" type="text" placeholder="Alamat antar (pelanggan usaha)" value="${d.alamat || ''}" data-ketik="kKetik" data-kolom="alamat"><input class="ketik-nama" id="kNpwp" type="text" inputmode="numeric" placeholder="NPWP (boleh kosong)" value="${d.npwp || ''}" data-ketik="kKetik" data-kolom="npwp"></div>
        ${gambarHargaKartu(d)}
        ${(() => { const C = CG.capHitung(o.namaSimpan || d.nama); return C ? h`<div class="ket" data-k="kartu-cap">${CG.capTeks(C)}${C.dapat ? ' · total cap ' + C.n + ', hadiah diraih ' + C.dapat + ', diberikan ' + C.ditukar : ''}</div>` : ''; })()}
        <div class="pita-info ${terdaftar ? '' : 'awas'}" data-k="kartu-gerbang-bon">${P.plBonTeks(dikenali, terdaftar)}</div>
        <div class="tombol-baris"><div class="kaca-btn" data-aksi="keBon" data-kunci="${d.kunci}">${o.utang > 0 ? 'buku bonnya · ' + RP(o.utang) : o.lebih > 0 ? 'buku bonnya · ' + ringkasLebih({ uang: o.lebihUang, hapus: o.lebihHapus }) : 'buku bon'}</div><div class="kaca-btn aktif emas" data-aksi="kSimpan">SIMPAN KARTU</div></div>
        ${(() => { const RH = P.rincianHapusNama(kini(), d.kunci); return h`<div class="ket tautan ${s.yakinHapusNama ? 'awas-teks' : ''}" data-aksi="kHapusNama" data-k="hapus-nama" style="align-self: flex-start;">${s.yakinHapusNama ? 'YAKIN — hapus nama "' + o.nama + '" (' + RH.arti + ')' : RH.tolak ? 'nama ini tidak bisa dihapus: ' + RH.tolak : 'nama salah ketik? hapus nama ini (' + o.nota + ' nota jadi tanpa nama, rupiah tetap)'}</div>`; })()}</div>
    </section>`;
  }
  // B2 (owner 8 Des 2026): GANTI NAMA (owner) — nama tampil saja; nota, bon, pesanan lama tetap atas nama tercatat dan dibaca atas nama baru
  function gambarGantiNama(s, o) {
    if (bukanOwner(akunKini())) return '';
    const diganti = !!(o.kartu && o.kartu.namaTampil);
    if (s.gantiNama === null || s.gantiNama === undefined) return h`<div class="tombol-baris rapat" data-k="ganti-nama-pintu"><div class="kaca-btn" data-aksi="kGantiBuka">Ganti nama</div>${diganti ? h`<div class="kaca-btn putus" data-aksi="kGantiKembali">kembalikan nama "${o.namaSimpan}"</div>` : ''}</div>`;
    return h`<div class="pita-info" data-k="ganti-nama" style="display: flex; flex-direction: column; gap: 6px;"><div class="label">Ganti nama ${o.nama}</div>
      <input class="ketik-nama" id="kGantiNama" type="text" placeholder="Nama baru" value="${s.gantiNama}" data-ketik="kGantiKetik">
      <div class="tombol-baris rapat"><div class="kaca-btn aktif emas" data-aksi="kGantiSimpan">SIMPAN NAMA BARU</div><div class="kaca-btn" data-aksi="kGantiBatal">batal</div></div>
      <div class="ket">Nota, bon, dan pesanan lama TIDAK ditulis ulang — tetap tercatat atas nama "${o.namaSimpan}", dibaca atas nama baru di semua layar, struk baru, buku bon, halaman cek bon, dan laporan. Nama yang sudah dipakai pelanggan lain ditolak — kalau orangnya sama, SATUKAN.</div></div>`;
  }
  // ---------- paket P7 (owner 27 Nov 2026, B18): HALAMAN PELANGGAN — nota terakhir · belanja per bulan & tahun · pesanan terbuka · bon · laba (owner saja:
  // hnHalaman tidak menghitung laba untuk akun staf). Angka dari mesin yang sama dengan Laporan › Laba › Per pelanggan & buku bon.
  const HN_BLN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
  function gambarHalaman(kunci, nama) {
    const owner = !bukanOwner(akunKini());
    const H = (() => { try { return hnHalaman(kini(), kunci, nama, { laba: owner }); } catch (e) { return null; } })();
    if (!H) return h`<div class="kartu" data-k="halaman-${kunci}"><div class="ket awas-teks">Halaman pelanggan belum bisa disusun.</div></div>`;
    const B = H.bon; const maks = Math.max(1, ...H.bulan.map((x) => (x.omzet > 0 ? x.omzet : 0)));
    const U = owner ? (() => { try { return ulDaftar(kini()).daftar.find((x) => x.kunci === kunci) || null; } catch (e) { return null; } })() : null;
    const laba = (L) => (L.labaKotor === null ? (L.nTanpaHpp ? 'belum bisa dihitung (nota tanpa modal)' : '—') : RP(Math.round(L.labaKotor)) + (L.omzet > 0 ? ' · ' + String(Math.round(L.labaKotor / L.omzet * 1000) / 10).replace('.', ',') + ' %' : ''));
    const notaBaris = (n) => h`<div class="hn-nota" data-k="hn-nota-${n.kunci}"><div><div class="nm">${tanggalPendek(n.tanggal)} ${n.jam}${n.faktur ? ' · ' + n.faktur : ''}</div><div class="ket">${n.isi.slice(0, 3).join(' · ')}${n.isi.length > 3 ? ' · +' + (n.isi.length - 3) : ''}</div></div><div class="n ${n.cara === 'bon' ? 'awas-teks' : ''}">${RP(Math.round(n.total))}<small>${n.cara}</small></div></div>`;
    return h`<div class="kartu hn-halaman" data-k="halaman-${kunci}" style="gap: 8px;">
      <div class="label">Halaman pelanggan</div><div class="ket" data-k="hn-ringkas">${hnRingkas(H)}</div>
      ${B.henti ? h`<div class="pita-info awas" data-k="hn-henti">${FK.fkHentiBonTeks(ntTampil(H.nama), B.henti)}${owner ? h` <span class="tautan" data-aksi="ulBuka" data-kunci="${kunci}" style="cursor: pointer; text-decoration: underline;">buka lagi</span>` : ''}</div>` : B.stop ? h`<div class="pita-info awas" data-k="hn-stop">${FK.fkStopBonTeks(ntTampil(H.nama), B.stop)} — bon baru ditahan sampai dibayar</div>` : ''}
      <div class="hn-angka" data-k="hn-angka"><div><span class="ket">belanja 12 bulan</span><b ${mentah('data-gulir="' + Math.round(H.belanja12.omzet) + '"')}>${RP(Math.round(H.belanja12.omzet))}</b><span class="ket">${H.belanja12.nNota} nota · ${String(Math.round(H.belanja12.kg)).replace(/\B(?=(\d{3})+(?!\d))/g, '.')} kg</span></div>
        <div><span class="ket">sisa bon</span><b class="${B.sisa > 0 ? 'awas-teks' : ''}" ${mentah('data-gulir="' + Math.round(B.sisa) + '"')}>${RP(Math.round(B.sisa))}</b><span class="ket">${B.nNota ? B.nNota + ' nota terbuka' + (B.nLewat ? ' · ' + B.nLewat + ' lewat jatuh tempo' : '') : B.ket}</span></div>
        ${owner && H.laba ? h`<div data-k="hn-laba3"><span class="ket">laba kotor 3 bulan</span><b>${H.laba.bulan3.labaKotor === null ? '—' : RP(Math.round(H.laba.bulan3.labaKotor))}</b><span class="ket">dari belanja ${RP(Math.round(H.laba.bulan3.omzet))}</span></div>` : ''}</div>
      <div class="hn-bulan" data-k="hn-bulan">${H.bulan.map((x) => h`<div class="${x.berjalan ? 'aktif' : ''} ${x.diarsip ? 'arsip' : ''}" title="${x.nama}: ${x.diarsip ? 'tutup buku' : RP(Math.round(x.omzet)) + ' · ' + x.nNota + ' nota'}"><i style="height: ${x.omzet > 0 ? Math.max(4, Math.round(x.omzet / maks * 56)) : 2}px;"></i><span>${HN_BLN[Number(x.key.slice(5, 7)) - 1]}</span></div>`)}</div>
      <div class="ket" data-k="hn-tahun">Per tahun: ${H.tahun.map((y) => y.tahun + ' ' + (y.sumber === 'kosong' || (!y.omzet && !y.nNota) ? '—' : RP(Math.round(y.omzet)) + (y.sumber === 'arsip' ? ' (ringkasan tutup buku, tanpa potongan retur)' : y.sumber === 'sebagian' ? ' (sebagian bulan)' : ''))).join(' · ')}</div>
      ${owner && H.laba ? h`<div class="ket" data-k="hn-laba">Laba kotor dari orang ini: bulan ini ${laba(H.laba.bulan1)} · 3 bulan ${laba(H.laba.bulan3)} · 12 bulan ${laba(H.laba.bulan12)}. Laba kotor = belanjanya − modal di nota (biaya toko tidak dibagi ke pelanggan).</div>` : ''}
      <div class="label" style="margin-top: 4px;">Nota terakhir</div>
      ${H.nota.nota.length ? H.nota.nota.map(notaBaris) : h`<div class="ket">Belum ada nota atas nama ini.</div>`}
      <div class="label" style="margin-top: 4px;">Pesanan terbuka</div>
      ${H.pesanan.length ? H.pesanan.map((p) => h`<div class="hn-nota" data-k="hn-ps-${p.id}"><div><div class="nm">${p.kirim ? 'kirim ' + tanggalPendek(p.kirim) : 'dipesan ' + tanggalPendek(p.tanggal)} · ${p.status === 'diantar' ? 'sedang diantar' : 'belum jadi nota'}${p.noPO ? ' · PO ' + p.noPO : ''}</div><div class="ket">${p.isi || 'isi belum dirinci'}${p.dp ? ' · uang muka ' + RP(p.dp) : ''}</div></div><div class="n">${p.nilai ? '±' + RP(p.nilai) : ''}</div></div>`) : h`<div class="ket" data-k="hn-ps-kosong">Tidak ada pesanan yang belum jadi nota.</div>`}
      ${H.rutin.length ? h`<div class="ket" data-k="hn-rutin">Order rutin: ${H.rutin.map((r) => r.kata + (r.isi ? ' — ' + r.isi : '')).join(' · ')}</div>` : ''}
      <div class="label" style="margin-top: 4px;">Bon</div>
      <div class="ket" data-k="hn-bon">${B.batas ? 'Batas bon ' + RP(B.batas) + ' (' + B.sumberBatas + ')' : 'Batas bon belum terbentuk'}${B.jatuhTerdekat ? ' · jatuh tempo terdekat ' + tanggalPendek(B.jatuhTerdekat) : ''}${B.kebiasaan ? ' · ' + B.kebiasaan.nTelat + ' dari ' + B.kebiasaan.n + ' bon terakhir lunas lewat jatuh tempo' : ' · belum ada bon yang lunas'}${B.faktur.length ? ' · ' + B.faktur.length + ' faktur terbuka' : ''}${B.terdaftar ? '' : P.plTandaBonBaru()}</div>
      ${U && U.usul !== 'tetap' && U.usul !== 'dihentikan' ? h`<div class="pita-info ${U.usul === 'naik' ? 'emas' : 'awas'}" data-k="hn-usul" data-aksi="keUsul" style="cursor: pointer;">Usul batas bulan ini: ${UL_NAMA[U.usul]}${U.usul === 'henti' ? '' : ' ' + RP(U.batas) + ' → ' + RP(U.ke)}${U.sudah ? ' (sudah dipakai)' : ''} — ${U.alasan} ›</div>` : ''}
      <div class="ket tautan" data-aksi="keBon" data-kunci="${kunci}" data-k="hn-ke-bon" style="align-self: flex-start; cursor: pointer; text-decoration: underline;">buka buku bonnya ›</div>
    </div>`;
  }
  // ---------- paket P7 (owner 27 Nov 2026, A108): USUL BATAS BON BULANAN (owner saja) — naik / turun / henti / tetap + alasannya; "Pakai usul" = kartu berubah
  const UL_BLN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'];
  function gambarUsul(s, d) {
    const D = (() => { try { return ulDaftar(d); } catch (e) { return null; } })(); if (!D) return h`<div class="menolak">Usul batas belum bisa disusun.</div>`;
    const A = D.atur; const a = s.ulAtur; const ubah = D.daftar.filter((o) => o.usul !== 'tetap'); const tetap = D.daftar.filter((o) => o.usul === 'tetap');
    const isian = (k, nm, ket) => h`<div><div class="ket">${nm}</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a[k]}" data-ketik="ulAturKetik" data-kolom="${k}" placeholder="${ket}"></div>`;
    const baris = (o) => h`<div class="ul-baris ${o.usul}" data-k="ul-${o.kunci}"><div><div class="nm" data-aksi="bukaKartu" data-kunci="${o.kunci}" style="cursor: pointer;">${ntTampil(o.nama)} <span class="ul-cip ${o.usul}">${UL_NAMA[o.usul]}</span></div>
        <div class="ket">${o.usul === 'naik' || o.usul === 'turun' ? 'batas ' + RP(o.batas) + ' → ' + RP(o.ke) + ' · ' : o.batas ? 'batas ' + RP(o.batas) + ' (' + o.sumberTeks + ') · ' : ''}sisa bon ${RP(Math.round(o.sisa))}${o.pakai !== null ? ' · pemakaian tertinggi ' + Math.round(o.pakai) + ' %' : ''}</div>
        <div class="ket">${o.alasan}${o.catatan.length ? ' · ' + o.catatan.join(' · ') : ''}</div></div>
      <div>${o.usul === 'dihentikan' ? h`<div class="kaca-btn" data-aksi="ulBuka" data-kunci="${o.kunci}">Buka lagi</div>` : o.usul === 'tetap' ? '' : o.sudah ? h`<span class="ket">sudah dipakai</span>` : h`<div class="kaca-btn ${o.usul === 'naik' ? 'aktif emas' : 'awas'}" data-aksi="ulPakai" data-kunci="${o.kunci}">Pakai usul</div>`}</div></div>`;
    return h`<div data-k="usul" style="display: flex; flex-direction: column; gap: 10px;">
      <div class="kartu" data-k="ul-kepala" style="gap: 6px;"><div class="label">Usul batas bon · ${UL_BLN[Number(D.bulan.slice(5, 7)) - 1]} ${D.bulan.slice(0, 4)}</div><div data-k="ul-kalimat">${D.kalimat}</div>
        <div class="ket" data-k="ul-aturan">Aturan ${A.dariOwner ? 'owner' : 'bawaan'}: lihat ${A.bulan} bulan terakhir · NAIK ${A.naikPersen} % bila 3 bon terakhir lunas tepat waktu dan sisa bon pernah ≥ ${A.ambangPakaiPersen} % batas · TURUN ${A.turunPersen} % bila 2 dari 3 bon terakhir telat · HENTI bila bon tertua lewat batas stop bon (${FK.fkStopBonHari() ? FK.fkStopBonHari() + ' hari' : 'mati'}) atau macet (${P.aturPelanggan().macetHari} hari) · dibulatkan ${RP(A.langkah)}. Henti = bon baru ditahan sampai dibuka lagi.</div>
        <div class="tombol-baris"><div class="kaca-btn ${a ? 'aktif' : ''}" data-aksi="ulAturBuka">${a ? 'tutup atur' : 'Atur angka usul'}</div></div>
        ${a ? h`<div class="ps-form dua" data-k="ul-atur">${isian('bulan', 'Periode (bulan)', '3')}${isian('naikPersen', 'Naik (%)', '25')}${isian('ambangPakaiPersen', 'Naik bila pemakaian ≥ (%)', '80')}${isian('turunPersen', 'Turun (%)', '25')}${isian('langkah', 'Dibulatkan ke (Rp)', '10000')}</div><div class="kaca-btn aktif emas" data-aksi="ulAturSimpan">SIMPAN ATURAN</div>` : ''}</div>
      ${ubah.length ? ubah.map(baris) : ''}
      ${tetap.length ? h`<div class="kartu" data-k="ul-tetap" style="gap: 6px;"><div class="label">Tetap · ${tetap.length} orang</div>${(s.ulSemua ? tetap : tetap.slice(0, 5)).map(baris)}${tetap.length > 5 ? h`<div class="kaca-btn kecil" data-aksi="ulSemua" style="align-self: flex-start;">${s.ulSemua ? 'ringkas' : 'lihat semua ' + tetap.length}</div>` : ''}</div>` : ''}
    </div>`;
  }
  function gambarBaru(s) {
    const nb = s.baru.nama; const mirip = P.orangMirip(kini(), nb);
    return h`<section data-k="baru"><div class="kepala-lembar"><div class="serif" style="font-size: 20px;">Orang baru</div><div class="kaca-btn" data-aksi="kTutup">tutup</div></div>
      <div class="kartu" style="gap: 8px;"><input class="ketik-nama" id="baruNama" type="text" placeholder="Nama panggilannya" value="${nb}" data-ketik="baruKetik">
        ${mirip.length ? h`<div class="pita-info">Sudah ada yang mirip — mungkin orangnya ini:</div>${mirip.map((o) => h`<div class="jawab" data-k="mr-${o.kunci}" data-aksi="bukaKartu" data-kunci="${o.kunci}"><span class="kiri"><div><span class="nm">${o.nama}</span><span class="w">${o.sub}</span></div></span><span class="ket">buka ›</span></div>`)}` : ''}
        <div class="kaca-btn ${String(nb).trim().length >= 2 ? 'aktif emas' : 'mati'}" data-aksi="baruSimpan">${mirip.length ? 'TETAP TAMBAH "' + nb + '" — orangnya lain' : 'TAMBAH' + (String(nb).trim() ? ' "' + nb + '"' : '')}</div></div>
    </section>`;
  }
  function gambarGabung(s) {
    const g = s.gabung; const [a, b] = g.k.split('+'); const lain = g.pakai === a ? b : a; const r = P.rincianGabung(kini(), g.pakai, lain); if (r.tolak && !(r.pakai && r.lain)) return h`<div class="pita-info awas" data-aksi="gabungTutup">${r.tolak}</div>`;
    const pil = (o) => h`<div class="jawab ${g.pakai === o.kunci ? 'dipilih' : ''}" data-k="gp-${o.kunci}" data-aksi="gabungPakai" data-kunci="${o.kunci}"><span class="kiri">${sk(o)}<div><span class="nm">${o.nama}</span><span class="w">${o.kunjungan} kali datang · belanja ${RP(o.total)}${o.utang > 0 ? ' · bon ' + RP(o.utang) : ''}${o.dikenali ? ' · ada cirinya' : ' · tanpa ciri'}</span></div></span><span class="ket">${g.pakai === o.kunci ? 'dipakai' : ''}</span></div>`;
    // PBP-2 (tinjauan 9 Des): SATUKAN yang ditolak (halangan atas nama lama, ringkasan tutup buku, bon bulan terkunci) hanya mengganti tombol SATUKAN dengan
    // alasannya — pilihan nama yang dipakai & "Bukan — dua orang berbeda" tetap ada, jadi pasangan yang memang dua orang tetap bisa disingkirkan dari Kenali
    return h`<section data-k="gabung"><div class="kepala-lembar"><div><div class="serif" style="font-size: 20px;">Orang yang sama?</div><div class="ket">Pilih nama yang dipakai seterusnya.</div></div><div class="kaca-btn" data-aksi="gabungTutup">tutup</div></div>
      <div class="kartu" style="gap: 6px;">${pil(r.pakai)}${pil(r.lain)}${r.tolak ? h`<div class="pita-info awas" data-k="gabung-tolak">${r.tolak}</div>` : h`<div class="ket">${r.arti}</div>
        <div class="kaca-btn ${r.bisa ? 'aktif emas' : 'mati'}" data-aksi="gabungkan">SATUKAN</div>`}<div class="kaca-btn putus" data-aksi="bukanKembar">Bukan — mereka dua orang yang berbeda</div></div>
    </section>`;
  }
  // ---------- BON ----------
  function gambarBon(s, d) {
    const Bn = B.susunBon(d, s.bukuKunci, s.ember); const O = s.orangBon ? B.lembarBon(d, s.orangBon) : null;
    const kartuBon = (b) => h`<div class="bp-kartu ${b.status === 'janjiLewat' ? 'lewat' : b.status === 'macet' ? 'macet' : ''}" data-k="bk-${b.kunci}" data-aksi="bukaOrangBon" data-kunci="${b.kunci}"><div><div class="nm" style="font-weight: 600;">${ntTampil(b.nama)}</div><div class="ket ${b.status === 'janjiLewat' ? 'awas-teks' : ''}">${b.ket}</div><div class="ket">${b.nBon} · ${b.cap}</div></div><div class="n" ${mentah('data-gulir="' + Math.round(b.sisa) + '"')}>${RP(b.sisa)}</div><div class="batang"><i class="${b.status === 'macet' ? 'tua' : ''}" style="width: ${b.lebar}%;"></i></div></div>`;
    return h`<section class="pl-bon" data-k="bon">
      <div class="hero" data-k="hero"><div><div class="ket">Bon pelanggan · sisa semuanya</div><div class="besar" ${mentah('data-gulir="' + Math.round(Bn.total) + '"')}>${RP(Bn.total)}</div></div><div class="ket" style="text-align: right;">${Bn.berutang} orang masih punya bon<br>tagih sesudah ${Bn.atur.tagihHari} hari · macet sesudah ${Bn.atur.macetHari} hari</div></div>
      ${gambarBukti(s)}
      ${Bn.berutang ? h`<div class="tombol-baris" data-k="terima-tombol"><div class="kaca-btn ${s.terimaBon ? 'aktif emas' : 'aktif'}" data-aksi="terimaBuka">Terima bayar bon · cari nama</div></div>` : ''}
      ${s.terimaBon ? gambarTerima(s, d) : ''}
      ${(() => { if (bukanOwner(akunKini())) return ''; const X = klBonKg(Bn.total, klModalPerKg()); return X.teks ? h`<div class="ket" data-k="bon-kg">${X.teks} — stok karung yang tertahan di bon (modal rata-rata stok sekarang, nilai neraca)</div>` : ''; })()}
      ${Bn.lebih.length ? h`<div class="pita-info awas" data-k="lebih-bayar">Sisa bon di bawah nol dari ${Bn.lebih.length} nama: ${kalimatLebih({ uang: Bn.jumlahLebihUang, hapus: Bn.jumlahLebihHapus })}. Tidak ikut "sisa semuanya" di atas — ketuk namanya untuk melihat bukunya.</div>
        <div class="tombol-baris" data-k="lebih-nama">${Bn.lebih.map((o) => h`<div class="kaca-btn" data-k="lb-${o.kunci}" data-aksi="bukaOrangBon" data-kunci="${o.kunci}">${ntTampil(o.nama)} · ${RP(o.lebih)}</div>`)}</div>` : ''}
      ${Bn.dihapus.length && !bukanOwner(opsi.akun ? opsi.akun() : null) ? h`<div class="ket" data-k="dihapus-ket">Dihapus dari buku · ${Bn.dihapus.length} nama · ${RP(Bn.jumlahDihapus)} — catatannya tetap ada. Ketuk namanya kalau ada yang datang membayar.</div>
        <div class="tombol-baris" data-k="dihapus-nama">${Bn.dihapus.map((o) => h`<div class="kaca-btn" data-k="dh-${o.kunci}" data-aksi="bukaOrangBon" data-kunci="${o.kunci}">${ntTampil(o.nama)} · ${RP(o.dihapus)}</div>`)}</div>` : ''}
      <div class="jalur" data-k="tabB">${TAB_B.filter(([id]) => id !== 'usul' || !bukanOwner(akunKini())).map(([id, nm]) => h`<div class="seg ${s.tabB === id ? 'aktif' : ''}" data-aksi="tabB" data-t="${id}">${nm}</div>`)}</div>
      ${O ? gambarLembarBon(s, d, O) : ''}
      ${s.tabB === 'buku' ? h`<div data-k="buku" style="display: flex; flex-direction: column; gap: 10px;">${Bn.namaBuku.length ? h`<div class="jalur bungkus">${Bn.namaBuku.map((n) => h`<div class="seg ${n.aktif ? 'aktif' : ''}" data-aksi="bukaBuku" data-kunci="${n.kunci}">${ntTampil(n.nama)}</div>`)}</div>` : ''}
        ${Bn.buku ? h`<div class="bp-buku" data-k="bb-${Bn.buku.kunci}"><div style="display: flex; justify-content: space-between; align-items: baseline;"><span class="judul">${ntTampil(Bn.buku.nama)}</span><span class="sisa">${RP(Bn.buku.sisa)}</span></div><div class="ket" style="color: #6b6555; line-height: 26px;">${Bn.buku.ket}</div>
          ${Bn.buku.halaman.map((r, i) => h`<div class="bar ${r.jenis}" data-k="hb-${i}"><span>${r.tgl}</span><span style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${r.teks}</span><span>${r.n < 0 ? '−' : ''}${RP(Math.abs(r.n)).replace('Rp', '')}</span></div>`)}
          <div class="tombol-baris" style="margin-top: 8px;"><div class="kaca-btn aktif" data-aksi="bukaOrangBon" data-kunci="${Bn.buku.kunci}">tagih · bayar · hapus</div></div></div>` : h`<div class="menolak">Tidak ada bon yang terbuka.</div>`}</div>` : ''}
      ${s.tabB === 'papan' ? h`<div data-k="papan" style="display: flex; flex-direction: column; gap: 8px;">${kartuHariTagih(d)}${Bn.papan.map((p, i) => (p.lajur ? h`<div class="bp-lajur ${p.awas ? 'awas' : ''}" data-k="lj-${i}"><span class="judul">${p.judul} · ${p.n}</span><span class="n">${RP(p.jumlah)}</span></div>` : kartuBon(p)))}</div>` : ''}
      ${s.tabB === 'tempo' ? gambarTempo(d, s) : ''}
      ${s.tabB === 'usul' && !bukanOwner(akunKini()) ? gambarUsul(s, d) : ''}
      ${s.tabB === 'umur' ? h`<div data-k="umur" style="display: flex; flex-direction: column; gap: 10px;"><div class="ember" data-k="ember">${Bn.ember.map((e) => h`<div class="${e.aktif ? 'aktif' : ''} ${e.tua ? 'tua' : ''}" data-aksi="emberPilih" data-id="${e.id}"><b>${RP(e.jumlah).replace('Rp', '')}</b><span>${e.label} · ${e.n}</span></div>`)}</div>${gambarTertagih(Bn.tertagih)}<div class="ket">${Bn.umurTeks}</div>${Bn.perUmur.map(kartuBon)}</div>` : ''}
      ${bukanOwner(opsi.akun ? opsi.akun() : null) ? '' : h`<div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAtur">Atur: waktunya ditagih, macet, kelompok umur, periode tertagih, alasan hapus, salam tagihan</div></div>`}
    </section>`;
  }
  // ---- owner 26 Nov 2026 (A105 · B29 · B30 · B31): hari tagih tetap & piutang PER NOTA (jatuh tempo tiap nota; Σ menutup ke total bon mesin)
  function kartuHariTagih(d) {
    const T = B.pnHariTagih(d); if (!T.nyala) return h`<div class="ket" data-k="hari-tagih">${T.teks}</div>`;
    return h`<div class="kartu ${T.hariIni && T.daftar.length ? 'awas' : ''}" data-k="hari-tagih" style="gap: 6px;"><div class="label">${T.hariIni ? 'Tagih hari ini · ' + T.nama : 'Hari tagih berikutnya · ' + T.nama + ' ' + tanggalPendek(T.berikut)}</div><div class="ket">${T.teks}</div>
      ${T.daftar.slice(0, T.hariIni ? 40 : 8).map((o) => h`<div class="ug-baris dua" data-k="ht-${o.kunci}" data-aksi="bukaOrangBon" data-kunci="${o.kunci}" style="cursor: pointer;"><div><div style="font-weight: 600;">${ntTampil(o.nama)}</div><div class="ket">${o.nNota ? o.nNota + ' nota jatuh tempo' + (o.tertua ? ' · tertua ' + tanggalPendek(o.tertua) : '') : ''}${o.janji ? (o.nNota ? ' · ' : '') + 'janji ' + tanggalPendek(o.janji) : ''} · sisa bon ${RP(o.sisa)}</div></div><div class="n">${RP(o.rp)}</div></div>`)}
      ${!T.hariIni && T.daftar.length > 8 ? h`<div class="ket">+${T.daftar.length - 8} orang lagi</div>` : ''}</div>`;
  }
  function gambarTempo(d, s) {
    const R = B.pnRingkas(d); const pilih = s.pnPilih || 'lewat'; const K = R.kelompok.find((k) => k.id === pilih) || R.kelompok[0];
    return h`<div data-k="tempo" style="display: flex; flex-direction: column; gap: 10px;">
      <div class="ember" data-k="pn-kelompok">${R.kelompok.filter((k) => k.id !== 'tanpa' || k.n).map((k) => h`<div class="${k.id === K.id ? 'aktif' : ''} ${k.id === 'lewat' ? 'tua' : ''}" data-aksi="pnPilih" data-id="${k.id}" data-k="pnk-${k.id}"><b>${RP(k.rp).replace('Rp', '')}</b><span>${k.label} · ${k.n} nota</span></div>`)}</div>
      ${R.menutup ? h`<div class="ket" data-k="pn-menutup">Dihitung per nota: sisa tiap orang dibagi ke nota-notanya yang masih terbuka (bayar & hapus buku menutup bon tertua dulu, retur nota asalnya). Jumlah semua kelompok = sisa bon semuanya ${RP(R.total)}.</div>`
        : h`<div class="pita-info awas" data-k="pn-tidak-menutup">Per nota TIDAK menutup ke sisa bon: selisih ${RP(R.selisih)}${R.tidakMenutup.length ? ' · ' + R.tidakMenutup.map((x) => ntTampil(x.nama)).join(', ') : ''} — laporkan.</div>`}
      ${pilih === 'lewat' && R.lewat > 0 ? h`<div class="ket" data-k="pn-umur-lewat">${R.umurLewat.filter((u) => u.n).map((u) => u.label + ' ' + RP(u.rp) + ' (' + u.n + ')').join(' · ')}</div>` : ''}
      ${gambarTelat(d)}
      <div class="ket">Jatuh tempo = tanggal nota + tempo kartu pelanggan, kosong = "waktunya ditagih" (${P.aturPelanggan().tagihHari} hari); faktur memakai jatuh tempo fakturnya. Bon tahun lalu sesudah tutup buku terbaca satu nota bertanggal bon tertuanya.</div>
      ${K.isi.slice(0, 60).map((x) => h`<div class="bp-kartu ${x.status === 'lewat' ? 'macet' : ''}" data-k="pn-${x.kunci}" data-aksi="bukaOrangBon" data-kunci="${x.orang}"><div><div class="nm" style="font-weight: 600;">${ntTampil(x.nama)}</div><div class="ket">${x.saldoAwal ? 'saldo awal' : 'nota'} ${tanggalPendek(x.tanggal)}${x.faktur ? ' · faktur ' + x.faktur : ''} · ${x.status === 'lewat' ? 'lewat ' + x.hariLewat + ' hari (jatuh tempo ' + tanggalPendek(x.jatuhTempo) + ')' : x.status === 'hariIni' ? 'jatuh tempo HARI INI' : x.status === 'tanpa' ? 'tanpa tanggal' : 'jatuh tempo ' + tanggalPendek(x.jatuhTempo) + ' (' + x.hariLagi + ' hari lagi)'}</div><div class="ket">tempo ${x.tempo} hari · ${x.sumberTempo === 'faktur' ? 'faktur' : x.sumberTempo === 'kartu' ? 'dari kartu' : 'waktunya ditagih'}</div></div><div class="n">${RP(x.sisa)}</div></div>`)}
      ${K.isi.length > 60 ? h`<div class="ket">+${K.isi.length - 60} nota lagi</div>` : ''}${K.isi.length ? '' : h`<div class="menolak">Tidak ada nota di kelompok ini.</div>`}</div>`;
  }
  /** B35 (owner 27 Nov 2026): bon BELUM jatuh tempo milik pelanggan yang biasanya telat (2 dari 3 bon terakhirnya lunas lewat jatuh tempo) — B.pnPerkiraanTelat.
   *  Perkiraan untuk menagih lebih awal, bukan vonis; ketuk orangnya = buku bonnya. */
  function gambarTelat(d) {
    let T; try { T = B.pnPerkiraanTelat(d); } catch (e) { return h`<div class="pita-info awas" data-k="pn-telat">Perkiraan telat gagal dihitung: ${String((e && e.message) || e)}</div>`; }
    return h`<div class="kartu" data-k="pn-telat" style="gap: 6px;"><div class="label">Diperkirakan telat bayar · ${T.n ? T.n + ' orang · ' + RP(T.rp) : 'tidak ada'}</div>
      ${T.daftar.slice(0, 8).map((o) => h`<div class="bp-kartu" data-k="pnt-${o.kunci}" data-aksi="bukaOrangBon" data-kunci="${o.kunci}"><div><div class="nm" style="font-weight: 600;">${ntTampil(o.nama)}</div><div class="ket">${o.kalimat}</div><div class="ket">${o.nNota} nota belum jatuh tempo · ${o.hariLagi <= 0 ? 'jatuh tempo HARI INI' : o.hariLagi + ' hari lagi'} · tempo ${o.tempo} hari</div></div><div class="n">${RP(o.rp)}</div></div>`)}
      ${T.daftar.length > 8 ? h`<div class="ket">+${T.daftar.length - 8} orang lagi</div>` : ''}
      <div class="ket" data-k="pn-telat-ket">${T.kalimat}${T.nLewatBiasa ? ' · ' + T.nLewatBiasa + ' nota mereka (' + RP(T.rpLewatBiasa) + ') sudah lewat jatuh tempo — ada di kelompok Lewat jatuh tempo' : ''}. ${T.rumus}. Perkiraan, bukan vonis — dipakai untuk menagih lebih awal.</div></div>`;
  }
  /** Paket brief 9 Okt (butir 1): rata-rata hari bon tertagih (B.tertagihBon). Tiga keadaan digambar beda: kosong "—" · belum bisa dihitung · angka (boleh 0).
   *  Batang = komposisi rupiah bon yang lunas di periode (dibayar · saldo awal · bawaan tutup buku · hapus buku · retur · lain) — bagian-bagiannya menjumlah ke totalnya.
   *  Tinjauan no. 10: label periode = Tg.periodeTeks (menyebut bila periode terpotong tutup buku). */
  function gambarTertagih(Tg) {
    const bagian = [['tertagih', 'Dibayar — dihitung', Tg.tertagih], ['saatBeli', 'Dibayar di meja saat beli — bukan bon yang ditagih', Tg.saatBeli], ['saldoAwal', 'Saldo awal — belum bisa dihitung (tanggalnya perkiraan)', Tg.saldoAwal], ['pembuka', 'Bawaan tutup buku — belum bisa dihitung (tanggal bon mudanya tidak dibawa)', Tg.pembuka], ['hapusBuku', 'Ditutup hapus buku — bukan tertagih', Tg.hapusBuku],
      ['retur', 'Ditutup retur barang — bukan tertagih', Tg.retur], ['tanpaTanggal', 'Dibayar, bon tanpa tanggal — belum bisa dihitung', Tg.tanpaTanggal], ['lain', 'Ditutup catatan lain', Tg.lain]].filter((x) => x[2].n > 0);
    const rp = (n) => h`<span class="n" ${mentah('data-gulir="' + Math.round(n) + '"')}>${RP(n)}</span>`;
    return h`<div class="kartu tg-kartu ${Tg.keadaan}" data-k="tertagih" style="gap: 6px;"><div class="label">Rata-rata hari bon tertagih · ${Tg.periodeTeks}</div>
      <div class="tg-angka"><span class="besar">${Tg.rataTeks}</span><span class="ket">${Tg.keadaan === 'ada' ? 'dari bon lahir sampai dibayar lunas, ditimbang rupiah' : Tg.keadaan === 'belum' ? 'tidak ada rupiah dibayar yang tanggalnya pasti' : 'belum ada yang bisa diukur'}</span></div>
      ${Tg.lunas.rp > 0 ? h`<div class="tg-rel" data-k="tg-rel">${bagian.map(([k]) => h`<i class="tg-warna ${k}" data-k="tg-rel-${k}" style="width: ${Math.round(Tg[k].rp / Tg.lunas.rp * 1000) / 10}%;"></i>`)}</div>` : ''}
      <div class="ket">${Tg.teks}</div>
      ${Tg.lunas.n ? h`<div class="tg-rinci" data-k="tg-rinci">${bagian.map(([k, judul, x]) => h`<span data-k="tg-${k}"><i class="tg-titik tg-warna ${k}"></i>${judul} · ${x.n} bon</span>${rp(x.rp)}`)}<span class="jumlah">Semua bon yang lunas · ${Tg.lunas.n} bon</span><span class="jumlah">${rp(Tg.lunas.rp)}</span></div>` : ''}
      <div class="ket">Periode ${Tg.hari} hari & batas kelompok umur bisa diubah di Atur.</div></div>`;
  }
  // owner 26 Nov 2026 (cek bon dari HP, rules v23): tautan rahasia per pelanggan — buat, kirim lewat WhatsApp, cabut. OWNER saja (bonPublik ditulis & didaftar owner).
  const jamPerbarui = (iso) => { const d = new Date(iso || ''); return isNaN(d) ? '—' : tanggalPendek(hariIniIso(d)) + ' ' + jamKini(d); };
  function gambarCekBon(s, O) {
    const D = BP.bpUntuk(O.nama); const url = D ? BP.bpTautan(D.id, dasarTautan(), opsi.proyekId ? opsi.proyekId() : '') : '';
    return h`<div class="kartu" data-k="cek-bon-${O.kunci}" style="gap: 6px;"><div class="label">Cek bon dari HP pelanggan</div>
      ${D ? h`<div class="ket">Tautan rahasia — siapa pun yang memegangnya bisa melihat sisa bon ${ntTampil(O.nama)}. Diperbarui ${jamPerbarui(D.diperbarui)} (ditulis ulang sendiri dari HP/Mac owner tiap bonnya berubah).</div>
        <div class="wa-pesan" data-k="cek-bon-tautan" style="word-break: break-all;">${url}</div>
        <div class="tombol-baris"><div class="kaca-btn aktif" data-aksi="cekBonWa" data-kunci="${O.kunci}">Kirim lewat WhatsApp</div>${s.cekBonCabut === O.kunci ? h`<div class="kaca-btn putus" data-aksi="cekBonCabut" data-kunci="${O.kunci}">YA, CABUT — tautan lama mati</div>` : h`<div class="kaca-btn" data-aksi="cekBonCabutTanya" data-kunci="${O.kunci}">Cabut tautan</div>`}</div>`
      : h`<div class="ket">Pelanggan bisa membuka sisa bonnya sendiri lewat tautan rahasia, tanpa login. Isinya cuma nama panggilan, sisa bon, dan nota yang belum lunas. Tautan bisa dicabut kapan saja.</div><div class="kaca-btn" data-aksi="cekBonBuat" data-kunci="${O.kunci}" data-k="cek-bon-buat">Buat tautan cek bon</div>`}</div>`;
  }
  // owner 16 Des 2026 (bayar bon yang rapi): pita bukti sesudah pembayaran dicatat — cetak (lagi), kirim WhatsApp, tutup
  function gambarBukti(s) {
    const k = s.bukti; if (!k) return '';
    return h`<div class="pita-info emas" data-k="bukti-bayar" style="display: flex; flex-direction: column; gap: 8px;"><div>Bukti bayar bon ${ntTampil(k.nama)} · dibayar ${RP(k.nominal)} (${k.cara}) · ${k.sisaBaru > 0 ? 'sisa bon ' + RP(k.sisaBaru) : 'LUNAS'}${k.susulan ? ' · uang diterima ' + B.bnHariTgl(k.tanggal, k.dicatatTanggal.slice(0, 4)) + ', dicatat ' + B.bnHariTgl(k.dicatatTanggal) : ''}</div>
      <div class="tombol-baris"><div class="kaca-btn aktif" data-aksi="buktiCetak">Cetak bukti</div><div class="kaca-btn" data-aksi="buktiWa">Kirim WhatsApp</div><div class="kaca-btn putus" data-aksi="buktiTutup">tutup</div></div></div>`;
  }
  // "Terima bayar bon": daftar orang yang punya bon (nama · berapa nota · tertua berapa hari · sisa), disaring ketikan; ketuk → lembar bayar orang itu
  function gambarTerima(s, d) {
    const semua = B.semuaBon(d); const per = {}; B.pnNota(d, semua).nota.forEach((x) => { const o = per[x.orang] || (per[x.orang] = { n: 0, tertua: '' }); o.n += 1; if (x.tanggal && (!o.tertua || x.tanggal < o.tertua)) o.tertua = x.tanggal; });
    const cari = String((s.terimaBon && s.terimaBon.cari) || '').trim().toLowerCase(); const hari = P.hariKe(hariIniIso(d));
    const D = semua.filter((b) => b.sisa > 0 && (!cari || String(ntTampil(b.nama)).toLowerCase().indexOf(cari) >= 0 || String(b.nama).toLowerCase().indexOf(cari) >= 0)).sort((a, b) => String(ntTampil(a.nama)).localeCompare(String(ntTampil(b.nama))));
    return h`<div class="kartu" data-k="terima-bon" style="gap: 8px;"><div class="kepala-lembar"><div><div class="serif" style="font-size: 20px;">Terima bayar bon</div><div class="ket">cari namanya, atau scan struk bonnya dari layar Jual</div></div><div class="kaca-btn" data-aksi="terimaBuka">tutup</div></div>
      <input class="ketik-nama" id="tbCari" type="text" placeholder="ketik nama" value="${s.terimaBon.cari}" data-ketik="terimaKetik">
      ${D.length ? D.slice(0, 40).map((b) => { const o = per[b.kunci] || { n: 0, tertua: '' }; const umur = o.tertua ? Math.max(0, hari - P.hariKe(o.tertua)) : null;
        return h`<div class="jawab" data-aksi="terimaPilih" data-kunci="${b.kunci}" data-k="tb-${b.kunci}"><span class="kiri"><div><span class="nm">${ntTampil(b.nama)}</span><span class="w">${o.n} nota${umur === null ? '' : ' · tertua ' + (umur === 0 ? 'hari ini' : umur + ' hari')}</span></div></span><span class="n">${RP(b.sisa)}</span></div>`; }) : h`<div class="menolak">Tidak ada nama ber-bon yang cocok dengan "${s.terimaBon.cari}".</div>`}
      ${D.length > 40 ? h`<div class="ket">+ ${D.length - 40} nama lain — ketik namanya untuk menyaring.</div>` : ''}</div>`;
  }
  // Lembar bayar bon: ketuk NOTA yang dibayar (jumlah terisi) atau ketik jumlahnya (pita menyebut cocok dengan apa) · uang diterima kapan · cara · akibat
  function gambarBayar(s, d, O) {
    const by = s.bayar; const staf = bukanOwner(akunKini()); const hari = waktu().tanggal; const th = hari.slice(0, 4); const fk = Array.isArray(by.faktur) ? by.faktur : []; const pil = fk.length ? [] : (Array.isArray(by.nota) ? by.nota : []);
    const C = B.bnCocok(d, O.kunci, by.nominal, pil, { diterima: by.diterima || '' }); const N = C.nota; const n = C.n; const mundur = P.aturPelanggan().bonMundurStaf;
    const kemarin = isoMundur(hari, 1); const susulan = !!by.diterima && by.diterima !== hari; const tutup = B.kalimatBayarTutup(by.cara, by.diterima || hari, susulan ? B.bnHariTgl(by.diterima, th) : '');
    const kenaDari = (k) => C.kena.find((x) => x.kunci === k);
    return h`<div data-k="bayar" style="display: flex; flex-direction: column; gap: 8px;">
        ${N.length ? h`<div class="ket" data-k="by-nota-ket">Ketuk nota yang dibayar (boleh lebih dari satu) — jumlahnya terisi sendiri. Atau langsung ketik jumlah uangnya.</div>
        <div data-k="by-nota">${N.map((x) => { const kn = kenaDari(x.kunci); return h`<div class="jawab ${pil.indexOf(x.kunci) >= 0 ? 'dipilih' : ''}" data-aksi="bayarNota" data-nota="${x.kunci}"><span class="kiri"><div><span class="nm">${B.bnHariTgl(x.tanggal, th)}${x.faktur ? ' · faktur ' + x.faktur : ''}${x.saldoAwal ? ' · saldo awal' : ''}</span><span class="w">${x.umur === null ? 'tanpa tanggal' : x.umur === 0 ? 'hari ini' : x.umur + ' hari'}${x.status === 'lewat' ? ' · lewat tempo ' + x.hariLewat + ' hari' : ''}${kn ? ' · dibayar ' + RP(kn.bayar) + (kn.sisaBaru > 0 ? ', sisa ' + RP(kn.sisaBaru) : ' → LUNAS') : ''}</span></div></span><span class="n">${RP(x.sisa)}</span></div>`; })}</div>` : ''}
        ${fk.length ? h`<div class="ket" data-k="by-faktur-ket">Untuk faktur ${fk.join(', ')} (dari struk yang di-scan)</div>` : ''}
        <div class="ps-form dua"><div><div class="ket">Jumlah dibayar (Rp)</div><input class="ketik-nama" id="byNominal" type="text" inputmode="numeric" placeholder="0" value="${by.nominal}" data-ketik="bayarKetik" data-kolom="nominal"></div><div><div class="ket">&nbsp;</div><div class="kaca-btn" data-aksi="bayarSemua">semua · ${RP(O.sisa)}</div></div></div>
        ${!fk.length && C.teks ? h`<div class="pita-info ${C.tolak ? 'awas' : C.jenis === 'satu' || C.jenis === 'semua' || (C.jenis === 'pilih' && C.pas) ? 'emas' : ''}" data-k="by-cocok">${C.teks}</div>` : ''}
        <div class="jalur"><div class="seg ${by.cara !== 'QRIS' && by.cara !== 'Transfer' ? 'aktif' : ''}" data-aksi="bayarCara" data-cara="Tunai">Tunai → laci</div><div class="seg ${by.cara === 'QRIS' ? 'aktif' : ''}" data-aksi="bayarCara" data-cara="QRIS">QRIS → rekening</div><div class="seg ${by.cara === 'Transfer' ? 'aktif' : ''}" data-aksi="bayarCara" data-cara="Transfer" data-k="by-transfer">Transfer → rekening</div></div>
        ${!staf || mundur > 0 ? h`<div class="ket" data-k="by-terima-ket">Uang diterima kapan?${staf ? ' (karyawan: paling lama ' + mundur + ' hari ke belakang)' : ''}</div>
        <div class="jalur bungkus" data-k="by-terima"><div class="seg ${!by.diterima && !by.tglLain ? 'aktif' : ''}" data-aksi="bayarTerima" data-t="ini">Hari ini</div><div class="seg ${by.diterima === kemarin && !by.tglLain ? 'aktif' : ''}" data-aksi="bayarTerima" data-t="kemarin">Kemarin · ${B.bnHariTgl(kemarin, th)}</div>${!staf || mundur > 1 ? h`<div class="seg ${by.tglLain ? 'aktif' : ''}" data-aksi="bayarTerima" data-t="lain">Tanggal lain</div>` : ''}</div>
        ${by.tglLain ? h`<input class="ketik-nama" id="byDiterima" type="date" value="${by.diterima}" max="${hari}" min="${staf ? isoMundur(hari, mundur) : ''}" data-ketik="bayarKetik" data-kolom="diterima">` : ''}` : ''}
        ${susulan ? h`<div class="pita-info awas" data-k="by-susulan">Catatan SUSULAN: uang ini masuk kas ${B.bnHariTgl(by.diterima, th)}, bukan hari ini. Di bukti bayar tertulis dua tanggal — kapan uang diterima dan kapan dicatat.</div>` : ''}
        <div class="ps-form dua"><input class="ketik-nama" id="byCatatan" type="text" placeholder="catatan (boleh kosong)" value="${by.catatan}" data-ketik="bayarKetik" data-kolom="catatan"><input class="ketik-nama" id="byPengantar" type="text" placeholder="dibawa siapa? (kalau bukan dia)" value="${by.pengantar}" data-ketik="bayarKetik" data-kolom="pengantar"></div>
        <div class="ket">${n >= O.sisa && O.sisa > 0 ? ntTampil(O.nama) + ' akan LUNAS' : 'Sisa bon sesudahnya ' + RP(Math.max(0, O.sisa - n)) + ' — belum lunas'} · ${by.cara === 'QRIS' || by.cara === 'Transfer' ? 'rekening' : 'laci'} bertambah, laba TIDAK berubah (sudah dihitung waktu berasnya dijual)${tutup ? ' — ' + tutup.replace('dicatat saat', 'dicatat sebagai biaya toko saat') : ''}.</div>
        ${!staf ? h`<div class="ket" data-k="by-bukti-ket">Bukti bayar dari printer sesudah dicatat (berlaku di semua perangkat)</div>
        <div class="jalur bungkus" data-k="by-bukti">${ST.ST_OTO_BUKTI.map(([v, nm]) => h`<div class="seg ${(v !== 'tidak') === ST.buktiOto() ? 'aktif' : ''}" data-aksi="buktiOto" data-v="${v}">${nm}</div>`)}</div>` : ''}
        ${s.kabar && s.kabarAwas ? h`<div class="pita-info awas" data-k="by-kabar">${s.kabar}</div>` : ''}
        <div class="kaca-btn aktif emas" data-aksi="bayarSimpan">${by.yakinKembar ? 'YA, INI PEMBAYARAN LAIN — CATAT' : 'CATAT PEMBAYARAN'}</div></div>`;
  }
  function gambarLembarBon(s, d, O) {
    const p = s.lembarBon === 'tagih' ? B.pesanTagih(d, O.kunci) : null; const by = s.bayar; const hp = s.hapusIsi;
    return h`<div class="kartu rincian-wadah" data-k="lembar-bon-${O.kunci}" style="gap: 8px;"><div class="kepala-lembar"><div><div class="serif" style="font-size: 20px;">${ntTampil(O.nama)}</div><div class="ket">${O.sisa > 0 ? RP(O.sisa) + ' · ' + O.ket : O.status === 'lebih' ? h`<span class="awas-teks">${O.ket}</span>` : 'tidak ada bon yang terbuka'}${O.terdaftar ? '' : P.plTandaBonBaru()}</div></div><div class="kaca-btn" data-aksi="bonTutup">tutup</div></div>
      <div class="ket tautan" data-aksi="bukaKartu" data-kunci="${O.kunci}" data-k="ke-halaman" style="align-self: flex-start; cursor: pointer; text-decoration: underline;">halaman pelanggan ${ntTampil(O.nama)} ›</div>
      ${O.status === 'lebih' ? h`<div class="pita-info awas" data-k="lebih-lembar">${O.lebihUang > 0.5 ? 'Uang yang masuk ' + RP(O.lebihUang) + ' lebih banyak dari semua bonnya. ' : ''}${O.lebihHapus > 0.5 ? RP(O.lebihHapus) + ' dibayar padahal sudah dihapus dari buku — hapus bukunya yang perlu dibalik (bukan uang pelanggan, jangan dikembalikan) — ketuk "Balik hapus buku" di bawah. ' : ''}Bukunya tidak bisa dibayar atau dihapus lagi; nota Kredit berikutnya atas nama ini memakai sisa di bawah nol ini lebih dulu.${O.lebihUang > 0.5 ? ' Uang yang dikembalikan tunai belum punya catatan di sistem baru.' : ''}</div>` : ''}
      ${O.rinci.map((r, i) => h`<div class="jawab" data-k="rb-${i}" style="cursor: default;"><span class="kiri"><div><span class="nm">${r.teks}</span><span class="w">${r.tgl}</span></div></span><span class="n">${RP(r.n)}</span></div>`)}
      <div class="ket tg-orang ${O.tertagih.keadaan}" data-k="tertagih-orang">Rata-rata hari bayar (${O.tertagih.periodeTeks}): <b>${O.tertagih.rataTeks}</b> · ${O.tertagih.teks}</div>
      ${!bukanOwner(opsi.akun ? opsi.akun() : null) && (O.sisa > 0 || BP.bpUntuk(O.nama)) ? gambarCekBon(s, O) : ''}
      ${opsi.keTujuan && bolehBukaLayar(opsi.akun ? opsi.akun() : null, 'laporan') ? h`<div class="tombol-baris" data-k="kartu-piutang"><div class="kaca-btn" data-aksi="kartuPiutang" data-kunci="${O.kunci}">Kartu piutang berkop · cetak / PDF / WA</div></div>` : ''}
      ${O.sisa > 0 ? h`<div class="tombol-baris"><div class="kaca-btn ${s.lembarBon === 'tagih' ? 'aktif' : ''}" data-aksi="lembarBon" data-l="tagih">Tagih lewat WhatsApp</div><div class="kaca-btn ${s.lembarBon === 'bayar' ? 'aktif emas' : 'aktif'}" data-aksi="lembarBon" data-l="bayar">Catat pembayaran</div><div class="kaca-btn ${s.lembarBon === 'hapus' ? 'awas' : 'putus'}" data-aksi="lembarBon" data-l="hapus">Hapus dari buku</div></div>
        <div class="tombol-baris" data-k="cetak-sisa-bon"><div class="kaca-btn" data-aksi="cetakSisaBon" data-kunci="${O.kunci}">Cetak sisa bon · struk ringkas${bolehCekBon() ? ' ber-QR' : ''}</div></div>` : ''}
      ${O.dihapus > 0.5 && !bukanOwner(opsi.akun ? opsi.akun() : null) && (O.status !== 'lebih' || O.lebihHapus > 0.5) ? h`<div class="tombol-baris" data-k="pulih-tombol"><div class="kaca-btn ${s.lembarBon === 'pulih' ? 'aktif emas' : ''}" data-aksi="lembarBon" data-l="pulih">${O.status === 'lebih' ? 'Balik hapus buku · ' + RP(Math.min(O.lebihHapus, O.dihapus)) : 'Dibayar sesudah dihapus buku · pernah dihapus ' + RP(O.dihapus)}</div></div>` : ''}
      ${p ? h`<div data-k="tagih" style="display: flex; flex-direction: column; gap: 8px;"><div class="wa-pesan">${p.teks}</div><div class="ket">${p.tujuan} Janji bayar dicatat supaya besok layar tahu janji siapa yang lewat.</div>
        <div class="jalur bungkus">${p.janjiPilihan.map((j) => h`<div class="seg ${s.janji === j.hari ? 'aktif' : ''}" data-aksi="janjiPilih" data-hari="${j.hari}">${j.nama}</div>`)}</div><div class="kaca-btn aktif emas" data-aksi="kirimTagih">BUKA WHATSAPP & CATAT TAGIHAN</div></div>` : ''}
      ${s.lembarBon === 'bayar' ? gambarBayar(s, d, O) : ''}
      ${s.lembarBon === 'hapus' ? h`<div data-k="hapus" style="display: flex; flex-direction: column; gap: 8px;"><div class="ps-form dua"><div><div class="ket">Jumlah dihapus (Rp)</div><input class="ketik-nama" id="hpNominal" type="text" inputmode="numeric" value="${hp.nominal}" data-ketik="hapusKetik" data-kolom="nominal"></div><div><div class="ket">Alasan (wajib)</div><input class="ketik-nama" id="hpAlasan" type="text" placeholder="mis. pindah rumah" value="${hp.alasan}" data-ketik="hapusKetik" data-kolom="alasan"></div></div>
        <div class="jalur bungkus">${O.alasanPilihan.map((a) => h`<div class="seg ${hp.alasan === a ? 'aktif' : ''}" data-aksi="hapusAlasan" data-nama="${a}">${a}</div>`)}</div>
        <div class="ket awas-teks">BUKAN uang masuk — uang toko tidak berubah. Dicatat sebagai KERUGIAN bulan ini: laba berkurang segitu. Tidak bisa dibatalkan.</div>
        <div class="kaca-btn ${s.yakinHapus ? 'awas' : 'putus'}" data-aksi="hapusSimpan">${s.yakinHapus ? 'KETUK SEKALI LAGI · hapus dari buku' : 'HAPUS DARI BUKU'}</div></div>` : ''}
      ${s.lembarBon === 'pulih' && O.dihapus > 0.5 ? h`<div data-k="pulih" style="display: flex; flex-direction: column; gap: 8px;"><div class="ps-form dua"><div><div class="ket">${O.status === 'lebih' ? 'Hapus buku yang dibalik (Rp)' : 'Jumlah yang dibayar (Rp)'}</div><input class="ketik-nama" id="plNominal" type="text" inputmode="numeric" value="${s.pulih.nominal}" data-ketik="pulihKetik" data-kolom="nominal"></div><div><div class="ket">Catatan (boleh kosong)</div><input class="ketik-nama" id="plCatatan" type="text" placeholder="mis. datang sendiri ke toko" value="${s.pulih.catatan}" data-ketik="pulihKetik" data-kolom="catatan"></div></div>
        ${O.status === 'lebih' ? '' : h`<div class="jalur"><div class="seg ${s.pulih.cara !== 'QRIS' ? 'aktif' : ''}" data-aksi="pulihCara" data-cara="Tunai">Tunai → laci</div><div class="seg ${s.pulih.cara === 'QRIS' ? 'aktif' : ''}" data-aksi="pulihCara" data-cara="QRIS">QRIS → rekening</div></div>`}
        <div class="ket">${O.status === 'lebih' ? 'Uangnya sudah tercatat sebagai pembayaran; yang dicatat sekarang cuma pembalikan hapus bukunya.' : (s.pulih.cara === 'QRIS' ? 'Rekening' : 'Laci') + ' bertambah.'} Hapus buku lama TETAP ada di riwayat — dibalik dengan catatan baru, jadi laba bulan ini NAIK sebesar itu (piutang yang dulu dianggap hilang ternyata kembali).</div>
        <div class="kaca-btn ${s.yakinPulih ? 'aktif emas' : 'aktif'}" data-aksi="pulihSimpan">${s.yakinPulih ? 'KETUK SEKALI LAGI · catat' : O.status === 'lebih' ? 'BALIK HAPUS BUKU' : 'CATAT PEMBAYARAN'}</div></div>` : ''}
      ${O.riwayat.length ? h`<div class="label">Riwayat</div>${O.riwayat.slice(0, 8).map((r, i) => h`<div class="ket" data-k="rw-${i}">${r.tgl} · ${r.teks}${r.n !== null ? ' · ' + RP(r.n) : ''}</div>`)}` : ''}
    </div>`;
  }
  // ---------- THR ----------
  function gambarThr(s, d) {
    const T = P.susunThr(d, s.tahun); const U = P.usulThr(d, s.tahun, s.usulBentuk); const O = s.thrOrang ? T.daftar.find((x) => x.kunci === s.thrOrang) : null; const b = s.beri;
    const baris = (x) => h`<div class="jawab ${s.thrOrang === x.kunci ? 'dipilih' : ''}" data-k="th-${x.kunci}" data-aksi="thrBuka" data-kunci="${x.kunci}"><span class="kiri"><span class="n" style="color: var(--redup); font-size: 15px; min-width: 22px; text-align: center;">${x.no}</span><div><span class="nm">${x.nama}</span><span class="w">${x.belanjaTeks}</span><span class="w">${x.laluTeks}</span></div></span><span style="text-align: right;">${x.ada ? h`<span class="nm" style="font-size: 12px;">${x.status}</span><span class="w">${x.nilai ? '±' + RP(x.nilai) : ''}</span>` : h`<span class="kaca-btn kecil">beri</span>`}</span></div>`;
    const meter = h`<div class="kartu" data-k="meter" style="gap: 4px;"><div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px;"><span class="serif" style="font-size: 20px;" ${mentah('data-gulir="' + Math.round(T.terpakai) + '"')}>${RP(T.terpakai)}</span><span class="ket">dari anggaran ${RP(T.anggaran)}</span></div><div class="th-meter ${T.sisa < 0 ? 'lebih' : ''}"><i style="width: ${T.meterIsi}%;"></i><u style="width: ${T.meterRencana}%;"></u></div><div style="display: flex; justify-content: space-between; gap: 8px;"><span class="ket">emas = sudah diserahkan · pudar = rencana</span><span class="ket ${T.sisa < 0 ? 'awas-teks' : ''}">${T.sisa >= 0 ? 'sisa ' + RP(T.sisa) : 'LEWAT anggaran ' + RP(-T.sisa)}</span></div></div>`;
    return h`<section class="pl-thr" data-k="thr">
      <div style="display: flex; justify-content: space-between; align-items: center; gap: 8px;"><span class="ket">${T.ringkas}</span><span class="step"><div class="kaca-btn" data-aksi="tahunGeser" data-arah="-1">−</div><span class="serif" style="min-width: 88px; text-align: center;">THR ${T.tahun}</span><div class="kaca-btn" data-aksi="tahunGeser" data-arah="1">+</div></span></div>
      <div class="jalur" data-k="tabT">${TAB_T.map(([id, nm]) => h`<div class="seg ${s.tabT === id ? 'aktif' : ''}" data-aksi="tabT" data-t="${id}">${nm}</div>`)}</div>
      ${O ? h`<div class="kartu rincian-wadah" data-k="beri-${O.kunci}" style="gap: 8px;"><div class="kepala-lembar"><div><div class="serif" style="font-size: 20px;">${O.nama}</div><div class="ket">${O.belanjaTeks} · ${O.laluTeks}</div></div><div class="kaca-btn" data-aksi="thrTutup">tutup</div></div>
        ${O.ada ? h`<div class="ket">THR ${T.tahun}: ${O.bentuk}${O.nilai ? ' · ±' + RP(O.nilai) : ''} · ${O.serah ? 'SUDAH diserahkan' : 'baru direncanakan'}</div><div class="tombol-baris"><div class="kaca-btn ${O.serah ? 'putus' : 'aktif emas'}" data-aksi="thrSerah" data-id="${O.id}">${O.serah ? 'Batalkan centang "sudah diserahkan"' : 'SUDAH DISERAHKAN'}</div><div class="kaca-btn awas" data-aksi="thrHapus" data-id="${O.id}">Hapus catatan ini (salah catat)</div></div>`
          : h`<div class="jalur bungkus">${T.bentuk.map((x) => h`<div class="seg ${b.bentuk === x.nama ? 'aktif' : ''}" data-aksi="beriBentuk" data-nama="${x.nama}" data-n="${x.n}">${x.nama} ${RP(x.n).replace('Rp', '')}</div>`)}</div>
            <div class="ps-form dua"><input class="ketik-nama" id="beriLain" type="text" placeholder="…atau ketik bentuk lain, mis. handuk" value="${b.lain}" data-ketik="beriKetik" data-kolom="lain"><input class="ketik-nama" id="beriNilai" type="text" inputmode="numeric" placeholder="perkiraan nilai (boleh kosong)" value="${b.nilai}" data-ketik="beriKetik" data-kolom="nilai"></div>
            <div class="kaca-btn ${(b.bentuk || String(b.lain).trim()) ? 'aktif emas' : 'mati'}" data-aksi="beriSimpan">RENCANAKAN ${(b.bentuk || b.lain || '').toUpperCase()} UNTUK ${O.nama.toUpperCase()}</div>`}</div>` : ''}
      ${s.tabT === 'daftar' ? h`<div data-k="daftar" style="display: flex; flex-direction: column; gap: 10px;">${meter}<div class="kartu" style="gap: 0;">${T.daftar.slice(0, 40).map(baris)}</div><div class="ket">Urutannya menurut belanja di tahun itu. "Tahun lalu" ditulis supaya tidak ada yang dapat sarung dua tahun berturut-turut tanpa lu sadari.</div></div>` : ''}
      ${s.tabT === 'meja' ? h`<div data-k="meja" style="display: flex; flex-direction: column; gap: 10px;">${meter}<div class="th-meja">${T.dapat.map((x) => h`<div class="th-kado ${x.serah ? '' : 'rencana'}" data-k="kado-${x.kunci}" data-aksi="thrBuka" data-kunci="${x.kunci}">${x.serah ? h`<span class="th-cap">diserahkan</span>` : ''}<span class="nm">${x.nama}</span><span class="bt">${x.bentuk}</span></div>`)}<div class="th-kado kosong" data-aksi="tabT" data-t="daftar">＋ bingkisan</div></div><div class="ket">Kotak bergaris putus = baru direncanakan · kotak berpita = sudah dibungkus dan diserahkan. Ketuk kotaknya untuk mencentang atau menghapus.</div></div>` : ''}
      ${s.tabT === 'amplop' ? h`<div data-k="amplop" style="display: flex; flex-direction: column; gap: 10px;"><div class="th-amplop"><div class="ket" style="font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.08em; color: #6b6555;">Amplop THR ${T.tahun}</div><div class="besar">${RP(T.terpakai)}</div><div class="k2" style="font-size: 12px;">dari anggaran ${RP(T.anggaran)} · <span class="${T.sisa < 0 ? 'awas-teks' : ''}">${T.sisa >= 0 ? 'sisa ' + RP(T.sisa) : 'LEWAT ' + RP(-T.sisa)}</span></div><div class="th-meter ${T.sisa < 0 ? 'lebih' : ''}" style="margin-top: 6px;"><i style="width: ${T.meterIsi}%;"></i><u style="width: ${T.meterRencana}%;"></u></div></div>
        <div class="kartu" style="gap: 6px;"><div class="label">Usulkan dari sisa amplop</div><div class="jalur bungkus">${T.bentuk.map((x) => h`<div class="seg ${(U.bentuk && U.bentuk.nama === x.nama) ? 'aktif' : ''}" data-aksi="usulBentuk" data-nama="${x.nama}">${x.nama} ${RP(x.n).replace('Rp', '')}</div>`)}</div><div class="ket">${U.teks}</div><div class="kaca-btn ${U.calon.length ? 'aktif emas' : 'mati'}" data-aksi="usulPakai">${U.calon.length ? 'RENCANAKAN ' + U.calon.length + ' ORANG · ' + RP(U.calon.length * (U.bentuk ? U.bentuk.n : 0)) : 'Tidak ada yang diusulkan'}</div></div>
        ${T.dapat.length ? h`<div class="kartu" style="gap: 0;">${T.dapat.map(baris)}</div>` : ''}</div>` : ''}
      <div class="pita-info" style="border-style: dashed;">Ini catatan SIAPA DAPAT APA — bukan catatan uang. Uang belanja bingkisannya dicatat di Catat Uang Keluar waktu barangnya dibeli.</div>
      <div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAtur">Atur: bentuk THR & anggaran setahun</div></div>
    </section>`;
  }
  // ---------- ATUR ----------
  /** Putaran 23b: lembar "Bersihkan ciri yang dicabut" — tampil hanya selama masih ada yang perlu dibersihkan (atau hasilnya baru saja keluar).
   *  Teks bebas yang memuat kata terlarang cuma DIDAFTAR (owner memutuskan per kartu); jejak log cuma dihitung. */
  // ---------- USAHA (B1, owner 16 Nov 2026): harga pelanggan usaha ----------
  // Tingkat (potongan Rp/kg dari eceran + siapa di tingkat itu) · Harga barang (harga tiap barang di satu tingkat, boleh harga sendiri) · Harga khusus
  // (per pelanggan per barang, bertanggal). Owner: tersimpan langsung. Ben: jadi usul ke owner. Karyawan: melihat saja. Modal & untung hanya untuk owner.
  function gambarUsaha(s, d) {
    const A = HT.htAtur(); const owner = !bukanOwner(akunKini()); const hak = owner ? 'sendiri' : hakHT(); const bisa = owner || hak !== 'tidak';
    const semua = P.semuaOrang(d); const peta = {}; semua.forEach((o) => { peta[o.kunci] = o; }); const nama = (k) => (peta[k] ? peta[k].nama : k);
    const usul = owner ? [] : HT.htUsulSaya(akunKini());
    const ket = owner ? 'Ubahan di sini langsung dipakai semua kasir begitu tersimpan.' : bisa ? 'Ubahan di sini jadi USUL ke owner — harga di kasir baru berubah sesudah owner menyetujui.' : 'Hanya bisa dilihat — peran ini tidak boleh mengatur harga pelanggan usaha.';
    const STATUS = { menunggu: 'menunggu owner', disetujui: 'disetujui & dipasang', ditolak: 'ditolak' };
    return h`<section data-k="usaha">
      <div class="jalur kisi" data-k="tabU">${TAB_U.map(([id, nm]) => h`<div class="seg ${s.tabU === id ? 'aktif' : ''}" data-aksi="tabU" data-t="${id}">${nm}</div>`)}</div>
      ${s.tabU === 'faktur' ? '' : h`<div class="ket" data-k="u-ket">${ket}</div>`}
      ${usul.length ? h`<div class="kartu ht-usul" data-k="u-usul" style="gap: 4px;"><div class="label">Usul kamu</div>${usul.map((u) => h`<div class="ket ${u.status === 'ditolak' ? 'awas-teks' : ''}" data-k="uu-${u.id}">${u.teks} · <b>${STATUS[u.status] || u.status}</b>${u.alasanTolak ? ' (' + u.alasanTolak + ')' : ''}</div>`)}</div>` : ''}
      ${s.tabU === 'faktur' ? gambarUFaktur(s, owner) : s.tabU === 'barang' ? gambarUBarang(s, A, owner, bisa) : s.tabU === 'khusus' ? gambarUKhusus(s, A, d, semua, nama, bisa, owner) : s.tabU === 'grosir' ? gambarUGrosir(s, A, owner) : gambarUTingkat(s, A, semua, nama, bisa, owner)}
    </section>`;
  }
  // B2 (owner 17 Nov 2026): FAKTUR — nota bon pelanggan usaha bernomor & bertempo. Terbuka / lewat jatuh tempo / semua; ketuk = kartu orangnya.
  // Owner: rekap faktur pajak per bulan (disiapkan walau toko belum PKP) — unduh CSV.
  function gambarUFaktur(s, owner) {
    const L = FK.fkSemua(kini()); const sar = s.uFSaring || 'buka'; const P = FK.fkPengingat(kini());
    const pilih = sar === 'lewat' ? L.filter((f) => f.status === 'lewat') : sar === 'buka' ? L.filter((f) => f.sisa > 0.5) : L;
    const terbuka = L.filter((f) => f.sisa > 0.5).reduce((a, f) => a + f.sisa, 0);
    const kosong = !L.length ? 'Belum ada faktur. Nota BON pelanggan usaha (yang punya tingkat harga) otomatis jadi faktur; nota lain bisa dijadikan faktur dari lembar Struk.'
      : sar === 'lewat' ? 'Tidak ada faktur yang lewat jatuh tempo.' : sar === 'buka' ? 'Semua faktur sudah lunas.' : '';
    const bulan = String(s.uFBulan || hariIniIso(kini()).slice(0, 7)); const R = owner ? FK.fkRekapBulan(bulan, kini()) : null;
    return h`<div class="kartu" data-k="u-faktur" style="gap: 6px;">
        <div class="ht-atas"><span class="serif" style="font-size: 18px;">Faktur</span><span class="ket">${L.length} faktur · terbuka ${RP(terbuka)}${P.lewat > 0.5 ? ' · lewat jatuh tempo ' + RP(P.lewat) : ''}</span></div>
        <div class="jalur" data-k="uf-saring">${[['buka', 'terbuka'], ['lewat', 'lewat jatuh tempo'], ['semua', 'semua']].map(([id, nm]) => h`<div class="seg ${sar === id ? 'aktif' : ''}" data-aksi="uFSaring" data-t="${id}">${nm}</div>`)}</div>
        ${pilih.length ? pilih.slice(0, 60).map((f) => h`<div class="bs-baris tautan" data-k="uf-${f.no}" data-aksi="bukaKartu" data-kunci="${f.kunci}"><span><b>${f.no}</b> · ${ntTampil(f.nama)} · ${tanggalPendek(f.tanggal)}</span><span class="ket ${f.status === 'lewat' ? 'awas-teks' : ''}">${RP(f.total)}${f.sisa > 0.5 && f.sisa < f.total - 0.5 ? ' · sisa ' + RP(f.sisa) : ''} · ${FK.fkTeksTempo(f)}</span></div>`) : h`<div class="ket" data-k="uf-kosong">${kosong}</div>`}
        ${pilih.length > 60 ? h`<div class="ket">+${pilih.length - 60} faktur lain (yang lebih lama)</div>` : ''}
      </div>
      ${R ? h`<div class="kartu" data-k="uf-pajak" style="gap: 6px;">
        <div class="ht-atas"><span class="label">Rekap faktur pajak</span><span class="jalur"><span class="seg" data-aksi="uFBulan" data-arah="-1">‹</span><span class="seg aktif">${bulan}</span><span class="seg" data-aksi="uFBulan" data-arah="1">›</span></span></div>
        <div class="ket">${R.kalimat}</div>
        <div class="ket">${R.baris.length ? R.baris.length + ' faktur · nilai ' + RP(R.jumlah) + (R.tanpaNpwp ? ' · ' + R.tanpaNpwp + ' tanpa NPWP pembeli (isi di kartunya)' : ' · semua ber-NPWP') : 'Bulan ini belum ada faktur.'}</div>
        ${R.baris.length ? h`<div class="kaca-btn" data-aksi="uFUnduh">Unduh rekap (CSV)</div>` : ''}
      </div>` : ''}`;
  }
  function gambarUTingkat(s, A, semua, nama, bisa, owner) {
    if (s.uEdit) return h`<div class="kartu ht-ubah" data-k="u-edit" style="gap: 8px;">
      <div class="label">Tingkat harga · potongan Rp per kg dari harga eceran</div>
      ${s.uEdit.map((x, i) => h`<div class="ps-form dua" data-k="ue-${i}"><input class="ketik-nama" type="text" placeholder="Nama tingkat, mis. Warung" value="${x.nama}" data-ketik="uKetikT" data-i="${i}" data-kolom="nama">
        <div style="display: flex; gap: 6px; align-items: center;"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="Potongan Rp/kg" value="${x.potKg}" data-ketik="uKetikT" data-i="${i}" data-kolom="potKg"><div class="kaca-btn kecil" data-aksi="uLepasT" data-i="${i}">lepas</div></div></div>`)}
      <div class="ket">Potongan berlaku ke semua barang dan ikut berubah kalau harga eceran diubah. Contoh Rp300/kg: karung 50 kg −Rp15.000 · kemasan 5 kg −Rp1.500 · literan −Rp250/L (dibulatkan ke Rp50). Potongan 0 = sama dengan eceran.</div>
      <div class="tombol-baris"><div class="kaca-btn" data-aksi="uTambahT">+ tingkat</div><div class="kaca-btn" data-aksi="uBatalT">batal</div><div class="kaca-btn aktif emas" data-aksi="uSimpanT">${owner ? 'SIMPAN' : 'KIRIM USUL'}</div></div>
    </div>`;
    const T = HT.htPapanTingkat(A, nama);
    return h`${T.map((x) => h`<div class="kartu ht-tingkat" data-k="ut-${x.id}" style="gap: 6px;">
        <div class="ht-atas"><span class="serif" style="font-size: 18px;">${x.nama}</span><span class="ht-pot">${x.potKg > 0 ? '−' + RP(x.potKg) + '/kg' : 'sama dengan eceran'}</span></div>
        <div class="ket">${x.contoh}${x.nSendiri ? ' · ' + x.nSendiri + ' barang berharga sendiri' : ''}</div>
        <div class="jalur bungkus">${x.orang.map((o) => h`<div class="seg" data-k="uto-${x.id}-${o.kunci}" data-aksi="bukaKartu" data-kunci="${o.kunci}">${o.nama}</div>`)}${bisa ? h`<div class="seg ${s.uPasang === x.id ? 'aktif' : ''}" data-aksi="uPasangBuka" data-t="${x.id}">+ pelanggan</div>` : ''}${!x.nOrang && !bisa ? h`<span class="ket">belum ada pelanggan</span>` : ''}</div>
        ${s.uPasang === x.id ? gambarPasangOrang(s, A, semua, x) : ''}
      </div>`)}
      ${bisa ? h`<div class="tombol-baris"><div class="kaca-btn" data-aksi="uUbahTingkat">Ubah tingkat & potongan</div></div>` : ''}
      <div class="ket">Pelanggan tanpa tingkat membayar harga eceran. Ketuk nama untuk membuka kartunya (tingkat bisa diganti di sana).</div>`;
  }
  function gambarPasangOrang(s, A, semua, x) {
    const c = s.uCariO.trim().toLowerCase(); const calon = semua.filter((o) => A.orang[o.kunci] !== x.id && (!c || o.nama.toLowerCase().indexOf(c) >= 0)).slice(0, 12);
    return h`<div class="ht-pilih" data-k="up-${x.id}">
      <input class="ketik-nama" id="uCariO" type="text" placeholder="Cari nama pelanggan" value="${s.uCariO}" data-ketik="uCariO">
      ${calon.map((o) => { const lama = A.orang[o.kunci] ? HT.htTingkat(A, A.orang[o.kunci]) : null; return h`<div class="jawab" data-k="upo-${o.kunci}" data-aksi="uPasangOrang" data-kunci="${o.kunci}" data-nama="${o.namaSimpan}"><span class="kiri"><div><span class="nm">${o.nama}</span><span class="w">${lama ? 'sekarang ' + lama.nama : 'sekarang eceran'} · ${o.kunjungan} kali datang</span></div></span><span class="kanan"><span class="pil">pasang ke ${x.nama}</span></span></div>`; })}
      ${calon.length ? '' : h`<div class="ket">Nama itu belum ada. Pelanggan baru didaftarkan dulu di Kenali (atau tercatat sendiri begitu pertama belanja).</div>`}
    </div>`;
  }
  function gambarUBarang(s, A, owner, bisa) {
    const tid = tingkatPilih(); const T = HT.htTingkat(A, tid); if (!T) return h`<div class="menolak">Belum ada tingkat harga.</div>`;
    const c = s.uCariB.trim().toLowerCase(); const semuaB = HT.htPapanBarang(tid, rakBarang(), { owner, het: hetUntukOwner(), atur: A });
    const rows = semuaB.filter((x) => !c || x.nama.toLowerCase().indexOf(c) >= 0);
    const hit = {}; semuaB.forEach((x) => { if (x.tanda) hit[x.tanda] = (hit[x.tanda] || 0) + 1; }); const nHet = semuaB.filter((x) => x.het).length;
    const peringatan = Object.keys(hit).filter((k) => k !== 'tanpaModal').map((k) => hit[k] + ' ' + HT.HT_TANDA[k]).concat(nHet ? [nHet + ' di atas HET'] : []).concat(hit.tanpaModal ? [hit.tanpaModal + ' ' + HT.HT_TANDA.tanpaModal] : []);
    return h`<div class="jalur bungkus" data-k="ub-tingkat">${A.tingkat.map((x) => h`<div class="seg ${x.id === tid ? 'aktif' : ''}" data-aksi="uPilihT" data-t="${x.id}">${x.nama}</div>`)}</div>
      <div class="pita-info ${peringatan.length && (hit.rugi || hit.habis || nHet) ? 'awas' : 'emas'}" data-k="ub-ringkas">${T.nama}: ${T.potKg > 0 ? 'eceran −' + RP(T.potKg) + '/kg' : 'potongan 0 (sama dengan eceran)'} · ${semuaB.length} barang${semuaB.filter((x) => x.sendiri).length ? ', ' + semuaB.filter((x) => x.sendiri).length + ' berharga sendiri' : ''}${peringatan.length ? ' · ' + peringatan.join(' · ') : ''}</div>
      <input class="ketik-nama" id="uCariB" type="text" placeholder="Cari barang" value="${s.uCariB}" data-ketik="uCariB">
      <div class="kartu" data-k="ub-daftar" style="gap: 0;">${rows.map((x) => h`<div class="jawab ht-barang ${x.sendiri ? 'sendiri' : ''} ${s.uBarang && s.uBarang.barang === x.barang ? 'dipilih' : ''}" data-k="ub-${x.barang}" data-aksi="${bisa ? 'uBukaBarang' : ''}" data-barang="${x.barang}">
          <span class="kiri"><div><span class="nm">${x.nama}</span><span class="w">eceran ${RP(x.eceran)}/${x.satuan} · ${x.sendiri ? 'harga sendiri' : x.pot ? 'potongan ' + RP(x.pot) : 'tanpa potongan'}${owner && x.modal !== null ? ' · modal ' + RP(x.modal) + (x.untung !== null ? ' · untung ' + RP(x.untung) : '') : ''}</span>${x.tanda && (owner || x.tanda === 'naik' || x.tanda === 'habis') ? h`<span class="w ${x.tanda === 'tanpaModal' || x.tanda === 'nol' ? '' : 'awas-teks'}">${HT.HT_TANDA[x.tanda]}</span>` : ''}${x.het ? h`<span class="w awas-teks">${x.het}</span>` : ''}</div></span>
          <span class="kanan"><span class="n">${x.harga > 0 ? RP(x.harga) : '—'}</span></span></div>
        ${s.uBarang && s.uBarang.barang === x.barang ? h`<div class="ht-ubah" data-k="ube-${x.barang}" style="display: flex; flex-direction: column; gap: 6px; padding: 8px 0;">
          <input class="ketik-nama" id="uHargaB" type="text" inputmode="numeric" placeholder="${'Harga ' + T.nama + ' per ' + x.satuan + ' (kosong = ikut potongan)'}" value="${s.uBarang.harga}" data-ketik="uKetikB">
          <div class="tombol-baris">${x.sendiri ? h`<div class="kaca-btn" data-aksi="uHapusB">ikut potongan lagi</div>` : ''}<div class="kaca-btn" data-aksi="uBukaBarang" data-barang="${x.barang}">tutup</div><div class="kaca-btn aktif emas" data-aksi="uSimpanB">${owner ? 'SIMPAN' : 'KIRIM USUL'}</div></div>
        </div>` : ''}`)}${rows.length ? '' : h`<div class="ket">${semuaB.length ? 'Tidak ada barang dengan nama itu.' : 'Katalog belum punya barang berharga.'}</div>`}</div>`;
  }
  // owner 24 Nov 2026: SARAN HARGA GROSIR per jumlah karung — jenjang per karung (merek + berat), diisi owner; di Jual muncul tombol "pakai harga grosir"
  function gambarUGrosir(s, A, owner) {
    const c = s.uCariB.trim().toLowerCase(); const rows = (rakBarang().karung || []).filter((x) => x.harga > 0).map((x) => { const barang = HT.htKunciChip(x); return { barang, nama: HT.htNamaBarang(barang), eceran: x.harga, J: (A.grosir || {})[barang] || [] }; })
      .filter((x) => !c || x.nama.toLowerCase().indexOf(c) >= 0).sort((a, b) => (b.J.length ? 1 : 0) - (a.J.length ? 1 : 0) || a.nama.localeCompare(b.nama));
    const g = s.uGrosir;
    return h`<div class="pita-info emas" data-k="ug-ket">Harga grosir per JUMLAH karung: begitu satu baris karung di Jual mencapai jenjangnya, muncul tombol "pakai harga grosir". Dipakai hanya kalau lebih murah dari harga pembeli itu (tingkat / khusus) — tidak ditumpuk; nego tetap bisa di atasnya.${owner ? '' : ' Diatur owner.'}</div>
      <input class="ketik-nama" id="uCariG" type="text" placeholder="Cari karung" value="${s.uCariB}" data-ketik="uCariB">
      <div class="kartu" data-k="ug-daftar" style="gap: 0;">${rows.map((x) => h`<div class="jawab ht-barang ${x.J.length ? 'sendiri' : ''} ${g && g.barang === x.barang ? 'dipilih' : ''}" data-k="ug-${x.barang}" data-aksi="${owner ? 'uBukaGrosir' : ''}" data-barang="${x.barang}">
          <span class="kiri"><div><span class="nm">${x.nama}</span><span class="w">eceran ${RP(x.eceran)}/karung · ${x.J.length ? x.J.map((y) => '≥ ' + y.min + ' karung ' + RP(y.harga)).join(' · ') : 'belum ada harga grosir'}</span></div></span></div>
        ${g && g.barang === x.barang ? h`<div class="ht-ubah" data-k="uge-${x.barang}" style="display: flex; flex-direction: column; gap: 6px; padding: 8px 0;">
          ${g.jenjang.map((y, i) => h`<div class="ps-form dua" data-k="ugj-${i}"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="mulai berapa karung (mis. 5)" value="${y.min}" data-ketik="uKetikG" data-i="${i}" data-kolom="min"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="harga per karung" value="${y.harga}" data-ketik="uKetikG" data-i="${i}" data-kolom="harga"></div>`)}
          <div class="ket">Kosongkan baris yang tidak dipakai. Jenjang lebih banyak tidak boleh lebih mahal.</div>
          <div class="tombol-baris">${x.J.length ? h`<div class="kaca-btn" data-aksi="uHapusG">hapus harga grosir</div>` : ''}<div class="kaca-btn" data-aksi="uBukaGrosir" data-barang="${x.barang}">tutup</div><div class="kaca-btn aktif emas" data-aksi="uSimpanG">SIMPAN</div></div>
        </div>` : ''}`)}${rows.length ? '' : h`<div class="ket">Katalog belum punya karung berharga.</div>`}</div>`;
  }
  function daftarBarangKhusus() {
    const rak = rakBarang(); const out = [];
    ['karung', 'kemasan', 'literan', 'repack'].forEach((jl) => (rak[jl] || []).forEach((c) => { const barang = HT.htKunciChip(c); if (barang && c.harga > 0) out.push({ barang, nama: HT.htNamaBarang(barang), eceran: c.harga, satuan: c.satuan === 'L' ? 'L' : c.satuan }); }));
    return out;
  }
  function gambarUKhusus(s, A, d, semua, nama, bisa, owner) {
    const x = s.uKhusus; const iso = hariIniIso(d);
    if (x) {
      const cO = s.uCariK.trim().toLowerCase(); const cB = s.uCariKB.trim().toLowerCase(); const B = daftarBarangKhusus(); const b = B.find((y) => y.barang === x.barang) || null;
      const T = x.orang ? HT.htTingkatOrang(x.orang, A) : null;
      return h`<div class="kartu ht-ubah" data-k="uk-${x.id || 'baru'}" style="gap: 8px;">
        <div class="kepala-lembar"><div class="serif" style="font-size: 18px;">${x.id ? 'Harga khusus' : 'Harga khusus baru'}</div><div class="kaca-btn" data-aksi="uTutupK">tutup</div></div>
        ${x.orang ? h`<div class="jawab" data-k="uk-orang"><span class="kiri"><div><span class="nm">${x.nama ? ntTampil(x.nama) : nama(x.orang)}</span><span class="w">${T ? 'tingkat ' + T.nama : 'tanpa tingkat (eceran)'}</span></div></span><span class="kanan">${x.id ? '' : h`<span class="pil" data-aksi="uPilihKOrang" data-kunci="" data-nama="">ganti</span>`}</span></div>`
          : h`<input class="ketik-nama" id="uCariK" type="text" placeholder="Pelanggan siapa? Cari namanya" value="${s.uCariK}" data-ketik="uCariK">
            ${semua.filter((o) => !cO || o.nama.toLowerCase().indexOf(cO) >= 0).slice(0, 8).map((o) => h`<div class="jawab" data-k="ukp-${o.kunci}" data-aksi="uPilihKOrang" data-kunci="${o.kunci}" data-nama="${o.namaSimpan}"><span class="kiri"><div><span class="nm">${o.nama}</span><span class="w">${o.kunjungan} kali datang</span></div></span></div>`)}`}
        ${x.barang ? h`<div class="jawab" data-k="uk-barang"><span class="kiri"><div><span class="nm">${HT.htNamaBarang(x.barang)}</span><span class="w">${b ? 'eceran ' + RP(b.eceran) + '/' + b.satuan : 'barang ini tidak ada lagi di rak'}</span></div></span><span class="kanan">${x.id ? '' : h`<span class="pil" data-aksi="uPilihKBarang" data-barang="">ganti</span>`}</span></div>`
          : h`<input class="ketik-nama" id="uCariKB" type="text" placeholder="Barang apa? Cari namanya" value="${s.uCariKB}" data-ketik="uCariKB">
            ${B.filter((y) => !cB || y.nama.toLowerCase().indexOf(cB) >= 0).slice(0, 10).map((y) => h`<div class="jawab" data-k="ukb-${y.barang}" data-aksi="uPilihKBarang" data-barang="${y.barang}"><span class="kiri"><div><span class="nm">${y.nama}</span><span class="w">eceran ${RP(y.eceran)}/${y.satuan}</span></div></span></div>`)}`}
        <input class="ketik-nama" id="uHargaK" type="text" inputmode="numeric" placeholder="${'Harga khusus' + (b ? ' per ' + b.satuan : '')}" value="${x.harga}" data-ketik="uKetikK" data-kolom="harga">
        <div class="ps-form dua"><label class="ket">Mulai<input class="ketik-nama" type="date" value="${x.mulai}" data-ketik="uKetikK" data-kolom="mulai"></label><label class="ket">Sampai (boleh kosong)<input class="ketik-nama" type="date" value="${x.sampai}" data-ketik="uKetikK" data-kolom="sampai"></label></div>
        <input class="ketik-nama" id="uCatatanK" type="text" placeholder="Catatan, mis. kontrak catering Desember" value="${x.catatan}" data-ketik="uKetikK" data-kolom="catatan">
        ${bisa ? h`<div class="tombol-baris">${x.id ? h`<div class="kaca-btn" data-aksi="uHapusK">${owner ? 'hapus' : 'usul hapus'}</div>` : ''}<div class="kaca-btn aktif emas" data-aksi="uSimpanK">${owner ? 'SIMPAN' : 'KIRIM USUL'}</div></div>` : ''}
      </div>`;
    }
    const L = HT.htPapanKhusus('', iso, A); const KATA = { berlaku: 'berlaku', belum: 'belum mulai', lewat: 'sudah lewat' };
    return h`${bisa ? h`<div class="tombol-baris"><div class="kaca-btn aktif" data-aksi="uKhususBaru" data-kunci="" data-nama="">+ harga khusus</div></div>` : ''}
      <div class="kartu" data-k="uk-daftar" style="gap: 0;">${L.map((y) => h`<div class="jawab ${y.keadaan === 'lewat' ? 'redup' : ''}" data-k="ukd-${y.id}" data-aksi="uKhususBuka" data-id="${y.id}"><span class="kiri"><div><span class="nm">${ntTampil(y.nama)} · ${y.namaBarang}</span><span class="w">${y.masa} · ${KATA[y.keadaan]}${y.catatan ? ' · ' + y.catatan : ''}</span></div></span><span class="kanan"><span class="n">${RP(y.harga)}</span></span></div>`)}
      ${L.length ? '' : h`<div class="ket">Belum ada harga khusus. Harga khusus mengalahkan harga tingkat untuk pelanggan & barang itu selama tanggalnya berlaku.</div>`}</div>`;
  }
  /** Bagian harga di kartu pelanggan: tingkat (ketuk = pasang / usul) + harga khususnya. */
  function gambarHargaKartu(d) {
    const A = HT.htAtur(); const owner = !bukanOwner(akunKini()); const bisa = owner || hakHT() !== 'tidak'; const kini0 = A.orang[d.kunci] || ''; const K = HT.htPapanKhusus(d.kunci, hariIniIso(kini()), A);
    return h`<div class="kartu ht-kartu" data-k="kartu-harga-${d.kunci}" style="gap: 6px;">
      <div class="label">Harga pelanggan ${bisa && !owner ? '· ketuk = usul ke owner' : ''}</div>
      <div class="jalur bungkus">${[{ id: '', nama: 'Eceran' }].concat(A.tingkat).map((x) => h`<div class="seg ${kini0 === x.id ? 'aktif' : ''}" data-aksi="${bisa && kini0 !== x.id ? 'kTingkat' : ''}" data-t="${x.id}">${x.nama}${x.potKg > 0 ? ' −' + RP(x.potKg) + '/kg' : ''}</div>`)}</div>
      ${K.map((y) => h`<div class="ket tautan" data-k="kk-${y.id}" data-aksi="uKhususBuka" data-id="${y.id}">harga khusus ${y.namaBarang} ${RP(y.harga)} · ${y.masa}${y.keadaan === 'berlaku' ? '' : ' (' + (y.keadaan === 'belum' ? 'belum mulai' : 'sudah lewat') + ')'}</div>`)}
      ${bisa ? h`<div class="ket tautan" data-aksi="uKhususBaru" data-kunci="${d.kunci}" data-nama="${d.nama}">+ harga khusus untuk ${ntTampil(d.nama)}</div>` : ''}
      ${gambarFakturKartu(d, owner)}
    </div>`;
  }
  // B2 (owner 17 Nov 2026): tempo faktur & batas kredit orang ini — owner mengisi (kosong = tempo bawaan toko / rumus 2× belanja bulanan); staf melihat saja
  function gambarFakturKartu(d, owner) {
    const T = FK.fkTempo(d.nama); const I = FK.fkInfoKredit(d.nama) || {}; const buka = FK.fkTerbukaOrang(kini(), d.kunci);
    const ringkas = 'tempo ' + FK.fkTempoTeks(T) + ' · batas bon ' + (I.batas > 0 ? RP(I.batas) : 'belum terbentuk') + ' (' + FK.fkSumberBatas(I) + ')' + (buka.length ? ' · ' + buka.length + ' faktur terbuka ' + RP(buka.reduce((a, f) => a + f.sisa, 0)) : '');
    return h`<div class="label" style="margin-top: 4px;">Faktur & bon</div>
      ${owner ? h`<div class="ps-form dua" data-k="kartu-faktur"><input class="ketik-nama" id="kTempo" type="text" inputmode="numeric" placeholder="Tempo faktur (hari) — kosong = ${FK.fkTempoBawaan()} hari" value="${d.tempoHari || ''}" data-ketik="kKetik" data-kolom="tempoHari"><input class="ketik-nama" id="kBatas" type="text" inputmode="numeric" placeholder="Batas bon (Rp) — kosong = 2× belanja bulanan" value="${d.batasKredit || ''}" data-ketik="kKetik" data-kolom="batasKredit"></div>` : ''}
      <div class="ket" data-k="kartu-faktur-ket">${ringkas}${FK.fkUsaha(d.nama) ? ' · nota bon orang ini otomatis jadi FAKTUR' : ' · pasang tingkat harga supaya nota bonnya jadi faktur'}</div>`;
  }
  function gambarBersihkan(s) {
    const b = s.bersih || {}; const R = P.rincianBersihkanCiri(kini()); const daftarNama = (xs) => xs.map((k) => k.nama).join(', ');
    const bebas = R.bebas.length ? h`<div class="bs-bebas" data-k="bs-bebas"><div class="ket">Teks bebas yang memuat kata terlarang — TIDAK diubah otomatis (kata "kulit" bisa berarti lain). Ketuk nama untuk membuka kartunya, putuskan sendiri:</div>
      ${R.bebas.map((x) => h`<div class="bs-baris tautan" data-aksi="bsBukaKartu" data-kunci="${x.kunci}" data-k="bs-bebas-${x.kunci}"><span>${ntTampil(x.nama)}</span><span class="ket">${x.kolom.join(', ')}</span></div>`)}</div>` : '';
    const log = R.logKena ? h`<div class="ket" data-k="bs-log">Jejak aktivitas yang menyebut ciri itu: ${R.logKena} dari ${R.logDimuat} jejak terakhir yang dimuat. Jejak tidak diubah.</div>` : '';
    if (b.hasil) return h`<div class="kartu bs-lembar" data-k="bersihkan" style="gap: 6px;"><div class="label">Bersihkan ciri yang dicabut · selesai</div>
      <div class="pita-info ${b.hasil.gagal ? 'awas' : ''}">${b.hasil.kartu} kartu · ${b.hasil.cip} cip dibuang${b.hasil.atur ? ' · setelan cip ikut dibersihkan' : ''}. Langkah berikutnya: unduh cadangan BARU, lalu hapus berkas cadangan lama yang masih memuat ciri itu.</div>
      ${b.hasil.baris.map((t, i) => h`<div class="ket" data-k="bs-hasil-${i}">${t}</div>`)}${bebas}${log}</div>`;
    if (!R.ada) return R.bebas.length || R.logKena ? h`<div class="kartu bs-lembar tenang" data-k="bersihkan" style="gap: 6px;"><div class="label">Ciri yang dicabut · periksa sendiri</div><div class="ket">Kartu & setelan sudah bersih dari cip warna kulit dan suku/logat.</div>${bebas}${log}</div>` : '';
    const tombol = !R.cadangan ? h`<div class="kaca-btn mati" data-k="bs-tombol">Unduh cadangan dulu dari Menu › Toko ini › Cadangan & simpanan.</div>`
      : h`<div class="kaca-btn ${b.yakin ? 'awas' : 'aktif emas'}" data-aksi="bsBersihkan" data-k="bs-tombol">${b.menulis ? 'membersihkan…' : b.yakin ? 'KETUK SEKALI LAGI — BERSIHKAN (tidak bisa diurungkan)' : 'BERSIHKAN'}</div>`;
    return h`<div class="kartu bs-lembar" data-k="bersihkan" style="gap: 6px;"><div class="label">Bersihkan ciri yang dicabut</div>
      <div class="ket">Toko tidak lagi mencatat suku, ras, atau warna kulit pelanggan. Cip itu masih tersimpan di kartu lama — di bawah ini pratinjaunya; belum ada yang ditulis.</div>
      <div class="bs-angka"><div><div class="ket">Kartu yang memuat cip itu</div><div class="besar">${R.kartu.length}</div></div><div><div class="ket">Cip yang dibuang</div><div class="besar">${R.cip}</div></div><div><div class="ket">Sesudahnya tanpa cip sama sekali</div><div class="besar">${R.tanpaCip.length}</div></div></div>
      ${R.tanpaCip.length ? h`<div class="ket" data-k="bs-tanpa-cip">Tanpa cip sesudahnya: ${daftarNama(R.tanpaCip)}.${R.belumTeks}</div>` : ''}
      <div class="ket">Setelan cip owner: ${R.atur ? 'ikut dibersihkan (' + R.aturBuang + ' cip)' : 'tidak berubah'}. ${R.batch > 1 ? 'Ditulis dalam ' + R.batch + ' batch.' : ''} Kolom lain di kartu tidak disentuh.</div>
      <div class="tombol-baris">${tombol}</div>${bebas}${log}</div>`;
  }
  /** Paket brief 9 Okt (butir 1): batas kelompok umur bon (bawaan 7 · 30 · 90 = garis umur yang dikunci) + periode rata-rata hari tertagih (bawaan 90). */
  function gambarAturUmur(a) {
    // tinjauan no. 12 (9 Okt): pratinjau membaca batas dengan pengurai yang SAMA dengan SIMPAN ("1.095" = 1095, "30,0" = 30) — dulu Number() menolak yang diterima
    const ub = P.bacaUmurBatas(a.umurBatas); const sah = P.umurBatasSah(ub);
    return h`<div class="kartu" data-k="atur-umur" style="gap: 6px;"><div class="label">Bon · kelompok umur & hari tertagih</div>
      <div class="ket">Garis umur membagi sisa bon menurut umur bon tertua yang belum tertutup. Tiga batas hari, harus naik — bawaan 7 · 30 · 90.</div>
      <div class="ps-form tiga">${[0, 1, 2].map((i) => h`<div><div class="ket">Batas ${i + 1} (hari)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.umurBatas[i]}" data-ketik="aturKetik" data-kolom="umurBatas" data-i="${i}"></div>`)}</div>
      <div class="ket ${sah ? '' : 'awas-teks'}" data-k="atur-umur-label">${sah ? 'Kelompoknya: ' + B.kelompokUmur(ub).map((e) => e.label).join(' · ') : 'Batasnya harus bilangan bulat 1–3650 yang naik, mis. 7 · 30 · 90'}</div>
      <div><div class="ket">Rata-rata hari bon tertagih dihitung dari bon yang lunas dalam … hari terakhir (bawaan 90)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.tertagihHari}" data-ketik="aturKetik" data-kolom="tertagihHari"></div></div>`;
  }
  // owner 26 Nov 2026 (cap langganan, cap-logika.js): setelan sendiri & simpan sendiri — dokumen setelan pelanggan yang sama; SIMPAN ATURAN tidak menghapusnya
  function gambarAturCap(s) {
    const A = CG.capAtur(); const c = s.capIsi || { minRp: String(A.minRp), penuh: String(A.penuh), hadiah: A.hadiah };
    return h`<div class="kartu" data-k="atur-cap" style="gap: 8px;"><div class="label">Cap langganan · ${A.mulai ? 'berjalan sejak ' + tanggalPendek(A.mulai) : 'belum dimulai'}</div>
      <div class="ket">Tiap nota atas nama pelanggan (nama dipilih / kartu NFC ditempel) = 1 cap; tiap cap penuh = 1 hadiah. Hadiahnya diberikan lewat Potongan / bonus seperti biasa, lalu di Jual › Bayar nota itu ditandai "hadiah cap diberikan". Cap dihitung dari nota buku berjalan — sesudah tutup buku mulai dari nol.</div>
      <div class="ps-form dua">
        <div><div class="ket">Belanja minimal satu nota supaya dapat cap (Rp) — 0 = semua nota</div><input class="ketik-nama" type="text" inputmode="numeric" value="${c.minRp}" data-ketik="capKetik" data-kolom="minRp" data-k="atur-cap-min"></div>
        <div><div class="ket">Cap penuh (cap per hadiah)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${c.penuh}" data-ketik="capKetik" data-kolom="penuh" data-k="atur-cap-penuh"></div>
        <div><div class="ket">Hadiahnya (keterangan, mis. potongan Rp5.000) — boleh kosong dulu</div><input class="ketik-nama" type="text" value="${c.hadiah}" data-ketik="capKetik" data-kolom="hadiah" data-k="atur-cap-hadiah"></div></div>
      <div class="tombol-baris">${A.mulai ? h`<div class="kaca-btn" data-aksi="capHenti">Hentikan cap</div>` : ''}<div class="kaca-btn aktif" data-aksi="capSimpan">${A.mulai ? 'Simpan cap' : 'Mulai cap hari ini'}</div></div></div>`;
  }
  function gambarAtur(s) {
    const a = s.atur; const daftar = (k, judul, ket, tambah) => h`<div class="kartu" data-k="atur-${k}" style="gap: 6px;"><div class="label">${judul}</div><div class="ket">${ket}</div>
      ${a[k].map((x, i) => h`<div style="display: grid; grid-template-columns: minmax(0, 1fr) ${k === 'ciriDaftar' || k === 'bentukThr' ? 'auto' : ''} auto; gap: 6px; align-items: center;" data-k="${k}-${i}">
        <input class="ketik-nama" type="text" value="${typeof x === 'string' ? x : x.nama}" data-ketik="aturKetik" data-kolom="${k}" data-i="${i}" ${typeof x === 'string' ? '' : mentah('data-sub="nama"')}>
        ${k === 'ciriDaftar' ? h`<div class="jalur rapat">${P.TANYA_CIRI.concat([['lain', 'lain']]).map(([g, nm]) => h`<div class="seg ${x.grup === g ? 'aktif' : ''}" style="font-size: 10px; min-height: 30px; padding: 0 6px;" data-aksi="aturGrup" data-i="${i}" data-grup="${g}">${g === 'lain' ? 'lain' : nm.split(' ').slice(-1)[0]}</div>`)}</div>` : k === 'bentukThr' ? h`<input class="ketik-nama" type="text" inputmode="numeric" style="width: 96px;" value="${x.n}" data-ketik="aturKetik" data-kolom="${k}" data-i="${i}" data-sub="n">` : ''}
        <span class="ket tautan" data-aksi="aturLepas" data-daftar="${k}" data-i="${i}">lepas</span></div>`)}
      <div class="kaca-btn putus" data-aksi="aturTambah" data-daftar="${k}">${tambah}</div></div>`;
    return h`<section data-k="atur"><div class="kepala-lembar"><div><div class="serif" style="font-size: 20px;">Atur pelanggan · angka & daftar milik owner</div><div class="ket">Semua yang di sini boleh lu ubah sendiri; layar membacanya saat itu juga.</div></div><div class="kaca-btn" data-aksi="bukaAtur">batal</div></div>
      ${gambarBersihkan(s)}
      <div class="kartu" style="gap: 8px;"><div class="ps-form dua">
        <div><div class="ket">Bangku kosong sesudah (× selangnya sendiri)</div><input class="ketik-nama" type="text" inputmode="decimal" value="${a.kosongKali}" data-ketik="aturKetik" data-kolom="kosongKali"></div>
        <div><div class="ket">Nota sebesar ini ke atas perlu nama (Rp)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.notaBesar}" data-ketik="aturKetik" data-kolom="notaBesar"></div>
        <div><div class="ket">Waktunya ditagih sesudah (hari) — juga tempo nota bon yang bukan faktur, kalau kartu pelanggannya tidak punya tempo sendiri</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.tagihHari}" data-ketik="aturKetik" data-kolom="tagihHari"></div>
        <div><div class="ket">Tempo faktur bawaan (hari) — kartu pelanggan boleh punya tempo sendiri</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.tempoBawaan}" data-ketik="aturKetik" data-kolom="tempoBawaan" data-k="atur-tempo"></div>
        <div><div class="ket">Stop bon: bon baru ditahan kalau bon tertua belum lunas lewat (hari) — 0 = tidak dipakai; karyawan minta persetujuan owner</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.stopBonHari}" data-ketik="aturKetik" data-kolom="stopBonHari" data-k="atur-stop-bon"></div>
        <div data-k="atur-bon-receh"><div class="ket">Kurang bayar receh: bon lama sekecil ini ke bawah langsung masuk "bayar sekalian" di nota berikutnya orang itu (Rp) — 0 = tidak dipakai</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.bonRecehBatas}" data-ketik="aturKetik" data-kolom="bonRecehBatas"></div>
        <div data-k="atur-bon-mundur"><div class="ket">Karyawan boleh mencatat uang bon yang diterima paling lama — owner sendiri bebas selama bulannya belum dikunci</div><div class="jalur bungkus">${B.BN_MUNDUR_PILIHAN.map((m) => h`<div class="seg ${String(a.bonMundurStaf) === String(m[0]) ? 'aktif' : ''}" data-aksi="aturMundur" data-n="${m[0]}">${m[1]}</div>`)}</div></div>
        <div><div class="ket">Disebut macet sesudah (hari, tanpa pembayaran)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.macetHari}" data-ketik="aturKetik" data-kolom="macetHari"></div>
        <div><div class="ket">Anggaran THR setahun (Rp)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.anggaranThr}" data-ketik="aturKetik" data-kolom="anggaranThr"></div>
        <div><div class="ket">Salam penutup tagihan WhatsApp</div><input class="ketik-nama" type="text" value="${a.salamTagih}" data-ketik="aturKetik" data-kolom="salamTagih"></div>
        <div><div class="ket">Ongkir antar bawaan (Rp) — 0 = gratis; tiap nota antar boleh diubah</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.tarifOngkir}" data-ketik="aturKetik" data-kolom="tarifOngkir" data-k="atur-ongkir"></div>
        <div><div class="ket">Pengingat order rutin (hari sebelum tanggal kirim) — 0 = di hari kirimnya</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.hariIngatRutin}" data-ketik="aturKetik" data-kolom="hariIngatRutin" data-k="atur-ingat-rutin"></div>
        <div><div class="ket">Penawaran harga berlaku (hari) — 1–60; lewat dari itu kartunya ditandai "lewat masa berlaku" (Jual › Pesanan)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.berlakuPenawaranHari}" data-ketik="aturKetik" data-kolom="berlakuPenawaranHari" data-k="atur-berlaku-penawaran"></div></div></div>
      <div class="kartu" data-k="atur-tagih" style="gap: 8px;"><div class="label">Hari tagih tetap · tiap minggu</div><div class="jalur rapat bungkus">${P.HARI_PANJANG.map((nm, i) => h`<div class="seg ${String(a.hariTagih) === String(i) ? 'aktif' : ''}" data-aksi="aturHariTagih" data-h="${i}">${nm}</div>`)}<div class="seg ${String(a.hariTagih) === '-1' ? 'aktif' : ''}" data-aksi="aturHariTagih" data-h="-1">mati</div></div>
        <div class="ket">Pada hari itu Papan tagih membuka "Tagih hari ini": orang yang punya nota jatuh tempo sampai hari itu, atau janji bayarnya lewat. Pengingat ikut menyala di Lonceng.</div></div>
      <div class="kartu" data-k="atur-syarat" style="gap: 8px;"><div class="label">Syarat bon baru · 0 = syarat itu tidak dipakai</div><div class="ps-form dua">
        <div><div class="ket">Sudah langganan minimal (bulan, sejak belanja pertama)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.syaratBulan}" data-ketik="aturKetik" data-kolom="syaratBulan" data-k="atur-syarat-bulan"></div>
        <div><div class="ket">Minimal nota belanja</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.syaratNota}" data-ketik="aturKetik" data-kolom="syaratNota" data-k="atur-syarat-nota"></div>
        <div><div class="ket">…dalam berapa hari terakhir</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.syaratHari}" data-ketik="aturKetik" data-kolom="syaratHari" data-k="atur-syarat-hari"></div></div>
        <div class="ket">Tidak lolos = bon baru ditahan lewat pintu yang sama dengan batas kredit: karyawan minta izin, lu buka dua ketukan. Orang yang batas kreditnya lu isi di kartu dianggap lolos.</div></div>
      <div class="kartu" data-k="atur-orang-baru" style="gap: 8px;"><div class="label">Batas bon orang baru</div>
        <input class="ketik-nama" type="text" inputmode="numeric" aria-label="Batas bon orang baru (rupiah)" value="${a.batasOrangBaru}" data-ketik="aturKetik" data-kolom="batasOrangBaru" data-k="atur-batas-baru">
        <div class="ket">${P.plArtiBatasBaru(a.batasOrangBaru)}</div></div>
      ${gambarAturCap(s)}
      ${gambarAturUmur(a)}
      ${daftar('pengantarAntar', 'Yang bisa mengantar', 'Pilihan "yang mengantar" di Jual › Bayar › Antar. Minimal satu nama. (Hanya yang bisa berkendara.) Kurir lepas tidak perlu didaftar — ketik namanya di Bayar › Antar › + orang lain.', '+ pengantar')}
      ${daftar('kendaraanAntar', 'Kendaraan antar', 'Boleh kosong. Tercetak di surat jalan.', '+ kendaraan')}
      ${daftar('ciriDaftar', 'Cip ciri yang bisa diketuk', 'Di kartu dan di tebakan. Yang masih dipakai kartu orang tidak bisa dihapus atau diganti namanya.', '+ ciri')}
      ${daftar('arahDaftar', 'Arah datangnya', 'Pakai sebutan yang memang dipakai di toko, mis. gang masjid.', '+ arah')}
      ${daftar('titipDaftar', 'Urusan titipan', 'Pilihan "untuk apa" waktu yang datang bukan orangnya.', '+ urusan')}
      ${daftar('alasanHapus', 'Alasan hapus bon', 'Pilihan cepat di lembar hapus bon. Alasan tetap bisa diketik sendiri.', '+ alasan')}
      ${daftar('bentukThr', 'Bentuk THR & perkiraan harganya', 'Dipakai di lembar beri THR dan di usulan amplop.', '+ bentuk')}
      <div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAtur">batal</div><div class="kaca-btn aktif emas" data-aksi="simpanAtur">SIMPAN ATURAN</div></div>
    </section>`;
  }

  K.dengar(gambar);
  dengarkan(() => nanti(gambar));
  // dipanggil layar Menu: buka keluarga (kenali | bon | thr), dan kalau ada, kartu / bon satu orang — lewat penangan yang sama dengan ketukan
  // B2: tab Usaha (mis. 'faktur' dari kartu Dasbor)
  // isi.bayar (owner 26 Nov 2026, QR satu pintu — struk bon / faktur di-scan di Jual): lembar bayar orang itu langsung terbuka, faktur nota itu terpilih,
  // nominal & catatan terisi bila jelas. Pencatatannya tetap tombol bayar di lembar ini (susunBayarBon) — tidak ada yang ditulis saat dibuka.
  const buka = (keluarga, orang, tab, isi) => { AKSI.keluarga({ ke: keluarga || 'kenali' }); if (tab && keluarga === 'usaha') AKSI.tabU({ t: tab }); if (orang && keluarga === 'bon') { if (st().orangBon !== orang) AKSI.bukaOrangBon({ kunci: orang }); } else if (orang) AKSI.bukaKartu({ kunci: orang });   // orang yang sama sudah terbuka → jangan tertutup lagi (bukaOrangBon = sakelar)
    if (isi && isi.terima && keluarga === 'bon' && !orang) { set({ terimaBon: { cari: '' }, orangBon: null, lembarBon: null, tabB: 'buku' }); return; }   // owner 16 Des 2026: tombol "Terima bayar bon" di Jual
    const by = isi && isi.bayar; if (!by || keluarga !== 'bon' || !orang || st().orangBon !== orang) return;
    if (st().lembarBon !== 'bayar') AKSI.lembarBon({ l: 'bayar' });   // lembarBon = sakelar: yang sudah terbuka jangan tertutup
    // owner 16 Des 2026 (bayar menunjuk nota): faktur / nota dari struk yang di-scan → NOTA-nya terpilih di lembar bayar; faktur yang notanya tidak ketemu
    // di daftar tetap dibawa sebagai untukFaktur (jalan lama)
    const N = B.bnNotaOrang(kini(), orang); const fk = Array.isArray(by.faktur) ? by.faktur.map(String) : [];
    const nt = (Array.isArray(by.nota) ? by.nota.map(String) : []).concat(N.filter((x) => x.faktur && fk.indexOf(x.faktur) >= 0).map((x) => x.kunci)).filter((k, i, a) => a.indexOf(k) === i && N.some((x) => x.kunci === k));
    set({ bayar: Object.assign({}, st().bayar, { nominal: String(by.nominal || '').replace(/\D/g, '').slice(0, 14), catatan: String(by.catatan || '').slice(0, 60), nota: nt, faktur: nt.length ? [] : fk }) }); };
  // owner 25 Des 2026: Meja uang tablet menerima bayar utang → bukti & halaman cek bon lewat jalan yang sama (cetak = diminta lagi dengan tombolnya). → kabar printer
  const buktiDariToko = async (k, cetakLagi) => { set({ kabar: '', kabarAwas: false }); if (cetakLagi) await cetakBukti(k); else await sesudahBayar(k, ''); return { kabar: st().kabar, awas: !!st().kabarAwas }; };
  return { keadaan: K, belumDisimpan: ISIAN.belum, lupakanOrang: ISIAN.lupakan, gambar, buka, buktiDariToko, tampilkan: (ya) => { const tadi = tampil; tampil = !!ya; if (tampil && !tadi) { akar.classList.remove('masuk'); void akar.offsetWidth; akar.classList.add('masuk'); setTimeout(() => akar.classList.remove('masuk'), 1200); } if (tampil && (_kotor || !akar.firstElementChild || _kunciLuar !== kunciLuar())) segera(gambar); } };
}
