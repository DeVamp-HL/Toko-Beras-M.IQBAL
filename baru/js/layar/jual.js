// LAYAR JUAL — GAMBAR & KETUKAN. Satu markup untuk tiga lebar; lebar diatur css/kerangka.css.
// Logika (rak, tagihan, antrean, bayar) ada di jual-logika.js dan diuji tanpa peramban.
import { nanti, segera } from '../inti/jadwal.js';   // owner 29 Sep: bunyi data/status digabung sekali per bingkai (lag & freeze)
import { h, mentah, esc, pasang, delegasi } from '../inti/dom.js';
import { terkunci } from '../inti/kunci.js';
import { buatKeadaan } from '../inti/keadaan.js';
import { RP, DESIMAL, tanggalPendek, kalimatLebih, ringkasLebih } from '../inti/format.js';
import * as L from './jual-logika.js';
import * as RT from './retur-logika.js';
import * as WJ from './wadah-jual-logika.js';
import * as ST from './struk-logika.js';
import * as PK from '../inti/perangkat.js';   // paket S1 (19 Nov 2026): lampu CPad — hijau nota tersimpan, merah kedip cetak gagal; tanpa lampu = diam
import * as PR from '../inti/printer.js';   // T1 (16 Nov 2026): printer USB tablet kasir — aplikasi CPad / WebUSB; tanpa printer = dialog cetak
import * as TK from './tanda-kenal-logika.js';
import * as SP from './pindai-logika.js';
import * as BO from './bon-logika.js';   // owner 16 Des 2026: bon lama dibayar sekalian dengan nota (bnSekalian)
import * as BP from './bon-publik-logika.js';   // owner 16 Des 2026 (bayar bon yang rapi): QR struk bon = halaman cek bon pelanggannya
import * as CP from './cap-logika.js';
import * as AB from './ambil-logika.js';   // owner 26 Nov 2026: karcis ambil nanti (rules v23)   // owner 26 Nov 2026: cap langganan   // owner 26 Nov 2026 (QR satu pintu): keadaan nota menurut data saat struknya di-scan
// owner 26 Nov 2026 (label & kedaluwarsa): label kemasan LENGKAP (kelas mutu, berat bersih, nama & alamat toko, tanggal kemas, baik dipakai sebelum) + label tanggal masuk
// tumpukan karung dicetak ulang dari sini; Atur label (owner): umur simpan, tanda dekat, kelas mutu per kemasan (aturanToko/catatStok.label — dibaca tablet)
import * as LB from './label-logika.js';
import { lbpCetak } from './label-panel.js';
import { hetAtur } from './het-logika.js';   // paket S2a (19 Nov 2026): QR nomor nota di struk; scan struk → notanya terbuka
// paket P7 (owner 27 Nov 2026, A15): harga per kg baris beras vs HET — CUMA DITANDAI di Bayar & lembar nego (owner; staf tidak membaca setelan HET)
import { hjKeranjang, hjSatuHarga } from './het-jual-logika.js';
// owner 17 Nov (butir 3): pratinjau struk gambar + logo toko bersama
import { gambarStruk as gambarStrukKanvas, siapkanHuruf } from '../inti/struk-kanvas.js';
import * as KC from './karcis-logika.js';   // PUTARAN 20: rinci karcis kasir darurat lewat keranjang
import { kunciPelanggan } from '../mesin/pembantu.js';
import { hariIniIso, tanggalTutupAktif } from '../inti/format.js';
import { KABAR_MENYIMPAN, sumberData, dengarkan, tulisDokumen, tulisBertahap, tolakKunciTanggal, kabarKiriman, ambilTandaKenal, versiIsi, eraBerAcara } from '../data/toko.js';
import { tombolAkun, tombolLuarKisi, batasBarisNota, batasDokumenKirim, bukanOwner, hakAkun, bolehMintaOwner } from './akses-layar.js';
// owner 7 Okt (JS2-C): batas nego per orang + Buku Nego; keputusan owner atas permintaan nego = penyusun papan persetujuan yang sama (Menu › Sistem › Peran)
import * as NG from './nego-logika.js';
import * as FK from './faktur-logika.js';   // B2 (owner 17 Nov 2026): faktur bertempo, batas kredit, minta persetujuan bon
import { susunPutusPersetujuan, ssBatasStaf } from './sistem-logika.js';
import { peranKanon } from '../data/akses.js';
import { gulirkan, terbangkan, tengah, sekali } from '../inti/gerak.js';
import { adeganSerok, adeganKemasanMasuk, adeganSerahTerima, adeganTerimaUang, adeganIsiUlang, adeganPanggul, adeganMuat, adeganTuangJahit, sejajarkanLagi } from './adegan.js';

import { gambarChipBarang } from './gambar.js';
import { panelIsiUlang, aksiPanelWadah, drafIsi, sisaPanelHabis } from './wadah-panel.js';   // sisaPanelHabis: owner 8 Des 2026 (3c), sisa buku karung → wadah literan
import * as WB from './wadah-bernama-logika.js';   // putaran 39: komposisi turunan & selisih di chip wadah, cek wadah tutup toko, buku wadah aktif
import { jbJenisRak, jbSaringRak, jbKabarTerbaca } from './jenis-beras-logika.js';
import * as AR from './arsip-logika.js';
import * as SK from './setengah-logika.js';
import * as AD from './stok-adukan-logika.js';   // belah kemasan (owner 10 Des 2026): tombol cepat "Belah dari L kg" di kemasan habis → Stok › Adukan terisi
import { aturUpah } from './upah-logika.js';   // owner 17 Nov: daftar karyawan aktif untuk pilihan "Dilayani"
import { tbDaftar } from './tablet-logika.js';
// owner 24 Nov 2026: ganti pembeli satu nota yang salah orang (Riwayat, owner)
import * as GP from './ganti-pembeli-logika.js';
import * as BN from './batal-nota-logika.js';   // owner 17 Nov (butir 2): batal nota apa pun dari Riwayat (owner)
import { buatPanelAntar } from './antar-panel.js';   // B3 (owner 18 Nov 2026): surat jalan & antar — Bayar › Antar, daftar Antar, tanda terima
import * as AJ from './antar-logika.js';   // owner 26 Nov 2026 (QR satu pintu): scan lembar toko surat jalan
// B4 (owner 18 Nov 2026): lembar Pesanan — pesanan dari katalog, PO, uang muka, batal, jadwal rutin & pengingatnya, cek stok
import { buatPanelPesanan } from './pesanan-panel.js';
import * as RW from './riwayat-logika.js';   // riwayat penjualan (owner 28 Sep): Jual › tab Riwayat   // 25c: saring rak per jenis beras (owner 27 Sep)
// B2 (owner 8 Des 2026): nama pembeli digambar dengan nama TAMPIL-nya; nilai yang dikirim ke logika tetap nama tercatat
import { ntTampil } from './nama-tampil-logika.js';
import { buatTokoJualan } from './toko-jualan.js';   // owner 23–24 Des 2026: layar Jualan tablet "layar = toko" — pembungkus bergambar di atas mesin nota yang sama

const IKON = {
  gelap: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>',
  terang: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/></svg>',
  hapus: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 6l12 12M18 6 6 18"/></svg>',
};
const TUTS = ['1', '2', '3', '⌫', '4', '5', '6', ',', '7', '8', '9', '0'];
/** Nama pengisi di baris chip (ruangnya sempit): kata pertama, paling panjang 12 huruf. */
const olehSingkat = (o) => { const t = String(o || '').trim().split(/\s+/)[0] || ''; return t.length > 12 ? t.slice(0, 11) + '…' : t; };
// belah kemasan (owner 10 Des 2026): chip kemasan HABIS → ukuran lebih besar bernama SAMA yang masih bersisa (sisa chip = sesudah keranjang & struk parkir) dan
// habis dibagi ukuran ini, yang terkecil (stok-adukan-logika belahPilih — satu rumus dengan Stok). null = tidak ada tombol belah.
const namaDariKunci = (k) => { const s = String(k || ''); const i = s.lastIndexOf('|'); return i < 0 ? s : s.slice(0, i); };
const belahChip = (c, rakKemasan) => {
  if (!c || c.jalur !== 'kemasan' || c.tanpaBatas || c.setengahDari || !((Number(c.sisa) || 0) <= 0)) return null;
  const nama = namaDariKunci(c.kunci);
  const calon = (rakKemasan || []).filter((x) => x && x.jalur === 'kemasan' && x.kunci !== c.kunci && !x.setengahDari && namaDariKunci(x.kunci) === nama).map((x) => ({ kunci: x.kunci, ukuran: Number(x.ukuranKg), sisa: x.tanpaBatas ? 0 : x.sisa }));
  const b = AD.belahPilih(c.ukuranKg, calon); return b ? Object.assign({ kecil: c.kunci, ukuranKecil: Number(c.ukuranKg) }, b) : null;
};

export function pasangLayarJual(akar, opsi) {
  const K = buatKeadaan(L.keadaanAwal());
  const set = (patch) => K.setel(L.lepasTembusBasi(K.baca(), patch));   // 39b no. 27: keranjang berubah → pita "JUAL DULU, TANDAI" ikut dibuang
  const S = () => K.baca();
  // putaran 23c: akun bukan-owner — batas baris per nota (batas sekali kirim ke server) ikut ke logika setiap kali keranjang bertambah / nota dicatat
  const SB = () => Object.assign({}, K.baca(), { batasBaris: batasBarisNota(opsi.akun ? opsi.akun() : null), batasDok: batasDokumenKirim(opsi.akun ? opsi.akun() : null), tembusBoleh: !bukanOwner(opsi.akun ? opsi.akun() : null) });   // putaran 31b: hanya owner boleh jual dulu tandai dicocokkan
  // owner 7 Okt (JS2-C): batas nego per orang — akun yang masuk & kisi nego-nya ikut ke logika nego (tawar, bangun ulang baris bernego, minta owner)
  // tinjauan 7 Okt: + bisa-tidaknya MINTA OWNER dari perangkat ini (server) — kalimat nego menyebut jalan keluar yang sungguh ada
  // owner 16 Des 2026 (bayar bon yang rapi): BON LAMA DIBAYAR SEKALIAN — hanya pembeli bernama yang masih punya bon terbuka, akun yang boleh terima bon,
  // bukan nota tukar (uangnya bisa keluar) dan bukan rinci karcis (notanya bertanggal lampau). null = kotaknya tidak ada.
  const bonLamaKini = (s, t) => { if (!s.pelanggan || s.tukar || s.karcis || !s.keranjang.length || !tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon').boleh) return null;
    const B = BO.bnSekalian(s.sekarang || new Date(), s.pelanggan, s.bonLama, { cara: s.cara, perlu: t.perlu, uang: t.uang }); return B.ada ? B : null; };
  const SBN = () => { const a = opsi.akun ? opsi.akun() : null; return Object.assign(SB(), { negoAkun: a, negoHak: hakAkun(a, 'nego'), negoBisaMinta: !!(bolehMintaOwner(a) || {}).boleh }); };

  // 25c (owner 27 Sep): jenis beras juga di Jual — BARIS SARING di atas rak, bukan tata letak baru: urutan rak per ukuran, termurah dulu (desain
  // Jual yang dikunci) tetap. Pilihan saring = tampilan saja (bukan isian, bukan data), ikut ke jalur lain selama jenisnya ada di sana.
  let jenisRak = '';
  // owner 17 Nov 2026 (butir 1 & 6): yang MELAYANI pembeli. Mode owner: pilihan di lembar Bayar (pilihan terakhir diingat per perangkat) dan ubah sesudahnya
  // dari lembar Struk. Daftar = karyawan aktif (Uang › Orang & upah) + orang di tablet — nama datang dari data toko, tidak tertulis di kode.
  // Akun bukan-owner (tablet) tidak pernah menulis kolom ini: orang yang jaga tablet memang yang melayani.
  const KUNCI_DILAYANI = 'miqbal_baru_dilayani_v1';
  let _rtArsipSibuk = false;
  const akunOwner = () => !bukanOwner(opsi.akun ? opsi.akun() : null);
  const namaOwner = () => String(((opsi.akun ? opsi.akun() : null) || {}).nama || '').trim() || 'Owner';
  const daftarPelayan = () => {
    const peta = {}; const isi = (n) => { const t = String(n || '').trim(); const k = kunciPelanggan(t); if (t && k && k !== kunciPelanggan(namaOwner()) && !peta[k]) peta[k] = t; };
    try { aturUpah().aktif.forEach((o) => isi(o.nama)); } catch (e) { /* data upah belum termuat */ }
    try { tbDaftar().filter((o) => o.aktif).forEach((o) => isi(o.nama)); } catch (e) { /* daftar orang tablet belum termuat */ }
    return Object.keys(peta).map((k) => peta[k]).sort((a, b) => a.localeCompare(b, 'id'));
  };
  // owner 23 Des 2026 (rules v34): Penjaga laci yang kisi koreksinya bukan "tidak boleh" bisa membuka lembar batal nota
  const bnBolehStaf = () => { const a = opsi.akun ? opsi.akun() : null; return !!a && bukanOwner(a) && peranKanon(a.peran) === 'penjagaLaci' && hakAkun(a, 'koreksi') !== 'tidak' && !!(bolehMintaOwner(a) || {}).boleh; };
  const dilayaniSah = () => { const d = String(S().dilayani || '').trim(); return akunOwner() && d && daftarPelayan().indexOf(d) >= 0 ? d : ''; };
  try { const v = localStorage.getItem(KUNCI_DILAYANI); if (v) set({ dilayani: String(v).slice(0, 40) }); } catch (e) { /* penyimpanan perangkat tertutup — pilihan tidak diingat */ }
  const aksi = {
    pilihDilayani: ({ n }) => { const v = String(n || '').slice(0, 40); try { if (v) localStorage.setItem(KUNCI_DILAYANI, v); else localStorage.removeItem(KUNCI_DILAYANI); } catch (e) { /* tidak diingat */ } set({ dilayani: v }); },
    // B2 (owner 17 Nov 2026): owner menjadikan nota tersimpan sebagai faktur (pembeli minta faktur / instansi) — nomor perangkat ini + jatuh tempo pelanggan
    jadikanFaktur: () => { if (!akunOwner()) return; const x = notaStruk(); if (!x) return; return tulisUmum(FK.fkSusunJadikan(x.nota, L.waktuSekarang(S().sekarang || undefined))); },
    ubahDilayani: ({ n }) => { if (!akunOwner()) return; const x = notaStruk(); if (!x) return; return tulisUmum(ST.susunUbahDilayani(x.nota, n, L.waktuSekarang(S().sekarang || undefined))); },
    jalur: ({ jalur }) => set({ jalur, lembar: null, pilih: null }),
    jenisRak: ({ j }) => { jenisRak = jenisRak === j ? '' : (j || ''); gambar(); },
    mode: () => opsi.gantiMode(),
    // putaran 27 (Bagian 3): barang HABIS — Isi (barang masuk / adukan) · Arsipkan · Hapus (hanya yang tidak pernah bertransaksi)
    arIsi: ({ kunci }) => { const u = AR.arUrai(kunci); set({ lembar: null, arYakin: '' }); if (opsi.bukaStok) opsi.bukaStok(u.jenis === 'kemasan' ? 'adukan' : 'masuk', undefined, u.jenis === 'kemasan' ? null : { merk: u.nama }); },
    // belah kemasan (owner 10 Des 2026): Stok › Adukan dengan draf TERISI (1 × kemasan besar → kemasan kecil) — belum menulis apa pun sampai SIMPAN di sana
    belah: ({ kecil, besar }) => { set({ lembar: null, arYakin: '' }); if (opsi.bukaStok) opsi.bukaStok('adukan', undefined, { belah: { kecil, besar } }); else set({ kabar: 'Buka Stok › Adukan untuk membelah kemasan', kabarAwas: false }); },
    arArsip: async ({ kunci }) => { const r = AR.arSusunArsip(kunci, L.waktuSekarang(S().sekarang || undefined)); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true }); if (await tulisSetelan(r)) set({ lembar: null, pilih: null, arYakin: '' }); },
    arHapus: async ({ kunci }) => { const y = S().arYakin === kunci; const r = AR.arSusunHapus(kunci, L.waktuSekarang(S().sekarang || undefined), y); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true, arYakin: r.perluYakin ? kunci : '' }); if (await tulisSetelan(r)) set({ lembar: null, pilih: null, arYakin: '' }); },
    chip: ({ jalur, kunci, berat }) => { const rak = rakKini(); const c = (rak[jalur] || []).find((x) => x.kunci === kunci && (!berat || String(x.berat) === berat)); if (c) set(Object.assign({ isiW: null }, L.ketukChip(S(), c))); },
    sering: ({ id }) => { const c = rakKini().sering.find((x) => x.id === id); if (c) set(L.ketukChip(S(), c)); },
    ulangiTerakhir: ({ g }) => { const r = L.ulangiPembelian(SB(), rakKini(), g); set(r); if (r.keranjang) setTimeout(() => sekali(akar.querySelector('.jual-keranjang'), 'pegas', 520), 60); },
    // owner 26 Nov 2026 (karcis ambil nanti, rules v23): saklar di Bayar, daftar titipan, serahkan barang (catatan 'ambil' tambah-saja; stok & uang tidak disentuh)
    ambilNantiSaklar: () => { const s = S(); if (s.antar) return set({ kabar: 'Nota ini diantar — pilih salah satu: diantar atau diambil nanti', kabarAwas: true }); set({ ambilNanti: !s.ambilNanti, kabar: '' }); },
    bukaTitipan: () => set({ lembar: 'titipan', kabar: '' }),
    // owner 16 Des 2026: pembeli di keranjang punya bon → satu ketukan ke lembar bayar bon orang itu (keranjangnya tetap tersimpan di Jual)
    bayarBonPembeli: () => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });
      const k = S().pelanggan ? kunciPelanggan(S().pelanggan) : ''; if (!k || !opsi.bukaBayarBon) return set({ kabar: 'Bayar bon dicatat di layar Pelanggan › Bon', kabarAwas: true }); opsi.bukaBayarBon(k, {}); },
    // owner 16 Des 2026 (bayar bon yang rapi): tablet di meja = pos terima bon — satu ketukan ke Pelanggan › Bon › "Terima bayar bon" (cari nama → lembar bayar)
    terimaBayarBon: () => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });
      if (!opsi.bukaBayarBon) return set({ kabar: 'Bayar bon dicatat di layar Pelanggan › Bon', kabarAwas: true }); opsi.bukaBayarBon(null, null); },
    ambilBuka: ({ trx }) => { const K = AB.abKeadaan(trx); if (!K || K.batal) return set({ kabar: 'Nota ini tidak punya barang titipan', kabarAwas: true }); if (K.habis) return set({ kabar: 'Barang titipan ' + (K.nama || 'nota ini') + ' ' + AB.abKataHabis(K), kabarAwas: true });
      set({ lembar: 'ambil', abTrx: String(trx), abIsi: null, abCatatan: null, kabar: '' }); },   // abIsi = HANYA yang diketik (isian dijaga); kosong = ambil semua sisanya
    ambilKetik: (v, el) => { const o = Object.assign({}, S().abIsi || {}); o[el.dataset.id] = String(v || '').replace(/[^\d,.]/g, '').slice(0, 6); set({ abIsi: o }); },
    ambilCatatan: (v) => set({ abCatatan: String(v || '').slice(0, 160) }),
    ambilSimpan: () => { const s = S(); const K = AB.abKeadaan(s.abTrx); const isi = {}; ((K && K.isi) || []).forEach((x) => { if (x.sisa > 0) isi[x.idBaris] = abNilaiKetik(s, x); });
      const r = AB.abSusunAmbil(s.abTrx, isi, tkWaktu(), s.abCatatan || ''); if (r.patch) Object.assign(r.patch, { lembar: r.habis ? 'titipan' : 'ambil', abIsi: null, abCatatan: null }); return tulisUmum(r); },
    // owner 26 Nov 2026 (cap langganan): tandai nota ini membawa hadiah cap — hanya bila pembelinya punya hadiah yang belum diberikan (batal = ketuk lagi)
    capTandai: () => { const s = S(); const C = s.pelanggan ? CP.capHitung(s.pelanggan) : null;
      if (!s.capTukar && !(C && C.tersedia > 0)) return set({ kabar: 'Belum ada hadiah cap untuk ' + (s.pelanggan ? ntTampil(s.pelanggan) : 'pembeli tanpa nama'), kabarAwas: true });
      set({ capTukar: !s.capTukar, kabar: s.capTukar ? '' : 'Nota ini ditandai: hadiah cap diberikan' + (C && C.hadiah ? ' (' + C.hadiah + ')' : '') + ' — berikan hadiahnya lewat Potongan / bonus seperti biasa', kabarAwas: false }); },
    // paket QR kedua (owner 26 Nov 2026): "Ulangi belanja ini" dari lembar struk (struk di-scan / dibuka dari Riwayat) — barang & jumlah nota itu masuk keranjang
    // dengan HARGA HARI INI lewat jalan ulangiPembelian (ulangiBarisNota). Pembeli nota itu dipasang dulu (harga tingkat ikut); keranjang berisi belanja
    // ORANG LAIN tidak dicampur.
    ulangiStruk: () => { const n = notaStruk(); if (!n) return; const s0 = S();
      if (!n.nota.berlaku) return set({ kabar: 'Nota ini sudah ' + (n.nota.dibatalkan ? 'dibatalkan' : 'dikoreksi') + ' — tidak bisa diulang', kabarAwas: true });
      const nm = String(n.nota.nama || '').trim(); const sama = kunciPelanggan(s0.pelanggan) === kunciPelanggan(nm);
      if (nm && !sama && s0.keranjang.length) return set({ kabar: 'Keranjang masih berisi belanja ' + (s0.pelanggan || 'tanpa nama') + ' — selesaikan atau parkir dulu, lalu ulangi', kabarAwas: true });
      if (nm && !sama) set(L.gantiPelanggan(SBN(), nm));
      const r = L.ulangiBarisNota(SB(), rakKini(), { tanggal: n.nota.tanggal, baris: n.nota.baris }); set(r);
      if (r.keranjang) setTimeout(() => sekali(akar.querySelector('.jual-keranjang'), 'pegas', 520), 60); },
    pakaiBenang: ({ nama }) => { const g = L.gantiPelanggan(SBN(), nama); set(Object.assign(g, { kabar: 'Nama diganti ke yang punya urusan: ' + nama + ' — nota, bon, dan pembayarannya atas nama itu' + (g.kabar ? '. ' + g.kabar : ''), kabarAwas: false })); },   // B1: harga ikut pembeli
    tuts: ({ t }) => set(L.tekanTuts(S(), t)),
    preset: ({ n }, el) => masukDenganGerak(L.masukkan(SB(), Number(n)), el),
    // putaran 27 (Bagian 4): jual ½ (25 kg) dari kemasan 50 kg — dipecah saat nota dicatat
    setengah: (arg, el) => { const s = SB(); const c = SK.skChip(s.pilih, s.setengahHarga); if (!c) return; masukDenganGerak(L.masukkan(Object.assign({}, s, { pilih: c }), 1), el); set({ setengahHarga: '' }); },
    setengahKetik: (v) => set({ setengahHarga: String(v).replace(/[^\d.]/g, '').slice(0, 9) }),
    masukkan: (arg, el) => masukDenganGerak(L.masukkan(SB()), el),
    tutup: () => set({ lembar: null, pilih: null, negoId: null, ketik: '', isiW: null, cwYakin: null, bonusId: null, kantongId: null }),
    // tombolMati (tombol peran mati dengan kalimat sebabnya) datang dari aksiPanelWadah (wadah-panel.js) — dulu ditulis dua kali, yang panel menang diam-diam
    // ---- putaran 39 (owner e): CEK WADAH tutup toko — sesuai · lupa isi ulang · dikosongkan, per wadah aktif; jam & siapa dari atribusi pusat
    bukaCekWadah: () => set({ lembar: 'cekWadah', cwYakin: null, kabar: '' }),
    cwCatat: async ({ wadah, hasil }) => {
      const s = S();
      // "dikosongkan" = seluruh isi disisihkan ke karung wadah tanpa timbang → dua ketukan, kalimatnya menyebut kg yang disisihkan
      if (hasil === 'kosong' && s.cwYakin !== wadah) { const K = WB.wbKomposisi(wadah); return set({ cwYakin: wadah, kabar: 'Dikosongkan = seluruh isi wadah ' + wadah + ' (buku ±' + DESIMAL(Math.max(0, K.totalKg)) + ' kg) disisihkan ke karung wadahnya tanpa ditimbang, kotak jadi 0 — ketuk "YAKIN" untuk mencatat', kabarAwas: false }); }
      const r = WB.wbSusunCek(wadah, hasil, L.waktuSekarang(s.sekarang || undefined));
      const jadi = await tulisWadah(r); if (!jadi || hasil !== 'lupa') return set({ cwYakin: null });
      // lupa isi ulang → langsung ke chip wadah itu (lembar jumlah, panel isi ulang terbuka) supaya isi ulangnya dicatat sekarang
      const c = (rakKini().literan || []).find((x) => x.kunci === wadah && x.wadah);
      if (!c) return set({ cwYakin: null, kabar: S().kabar + ' — wadah ' + wadah + ' tidak ada di rak literan (belum punya harga liter); catat isi ulangnya di Stok › Wadah literan', kabarAwas: true });
      set(Object.assign(L.ketukChip(S(), c), { kabar: S().kabar, kabarAwas: S().kabarAwas, cwYakin: null, isiW: Object.assign(drafIsi(wadah), { buka: true }) }));
    },
    bukaKeranjang: () => set({ lembar: S().lembar === 'keranjang' ? null : 'keranjang' }),
    hapusBaris: ({ id }) => set(L.hapusBaris(S(), id)),
    // owner 7 Okt: baris bernego yang dibangun ulang diputus lagi atas nama akun yang masuk (SBN)
    kurangBaris: ({ id, langkah }) => set(L.ubahJumlahBaris(SBN(), id, -Number(langkah || 1))),
    tambahBaris: ({ id, langkah }) => set(L.ubahJumlahBaris(SBN(), id, Number(langkah || 1))),
    // audit 39b no. 22: potongan nota = tindakan SS2 'nego' (kisi × server) — tombol mati berkata sebabnya, seperti jual bon.
    // owner 7 Okt (JS2-C): NEGO harga per baris terbuka bagi yang punya jatah (% margin, setelan owner per orang) — lebih dalam dari jatah minta owner
    nego: ({ id }) => { const a = opsi.akun ? opsi.akun() : null; const tb = NG.ngBolehNego(a, hakAkun(a, 'nego'), undefined, !!(bolehMintaOwner(a) || {}).boleh); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });
      const tg = L.tolakNegoBaris(S(), id); if (tg) return set({ kabar: tg, kabarAwas: true });   // owner 10 Des 2026: karung bekas gratis tidak ditawar
      set({ negoId: id, lembar: 'nego', ketik: '', negoAlasan: '', negoMinta: null }); },
    terapkanNego: () => set(L.terapkanNego(SBN(), S().negoId, L.angkaKetik(S().ketik))),
    // owner 5 Des 2026: satu ketukan = harga katalog + Rp n per karung (setelan Menu › Peran & hak)
    negoNaikCepat: ({ harga }) => set(L.terapkanNego(SBN(), S().negoId, Number(harga))),
    negoAlasan: (v) => set({ negoAlasan: String(v || '').slice(0, 80) }),
    pakaiBatasNego: () => { const m = S().negoMinta; if (m && m.batas) set(L.terapkanNego(SBN(), m.id, m.batas)); },
    mintaOwnerNego: () => { const a = opsi.akun ? opsi.akun() : null; const mb = bolehMintaOwner(a) || {}; if (!mb.boleh) return set({ kabar: mb.kalimat || 'Minta owner belum bisa dari perangkat ini', kabarAwas: true }); return tulisUmum(L.susunMintaNego(SBN(), L.waktuSekarang(S().sekarang || undefined))); },
    pakaiSetuju: ({ id, harga }) => set(L.terapkanNego(SBN(), id, Number(harga))),
    // owner 23 Nov 2026: bonus +1 staf di luar jatah → permintaan ke owner (papan persetujuan & Buku Nego yang sama); sesudah disetujui, ketuk bonus lagi
    mintaOwnerBonus: () => { const a = opsi.akun ? opsi.akun() : null; const mb = bolehMintaOwner(a) || {}; if (!mb.boleh) { set({ kabar: mb.kalimat || 'Minta owner belum bisa dari perangkat ini', kabarAwas: true }); return; } return tulisUmum(L.susunMintaBonus(SBN(), L.waktuSekarang(S().sekarang || undefined))); },
    lepasBonusMinta: () => set({ bonusMinta: null, kabar: '' }),
    // Buku Nego (JS2-C): owner melihat tiap nego hari ini & memutus permintaan nego — keputusan = susunPutusPersetujuan (papan persetujuan yang sama)
    bukaBukuNego: () => { const tb = tombolLuarKisi(opsi.akun ? opsi.akun() : null); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); set({ lembar: 'bukuNego', ngAlasanTolak: '', kabar: '' }); },
    ngAlasanTolak: (v) => set({ ngAlasanTolak: String(v || '').slice(0, 80) }),
    ngSetujui: ({ id }) => tulisUmum(susunPutusPersetujuan(id, true, '', L.waktuSekarang(S().sekarang || undefined))),
    ngTolak: async ({ id }) => { await tulisUmum(susunPutusPersetujuan(id, false, S().ngAlasanTolak, L.waktuSekarang(S().sekarang || undefined))); if (!S().kabarAwas) set({ ngAlasanTolak: '' }); },
    bukaPotongan: () => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'nego'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); set({ lembar: 'potongan', ketik: '' }); },
    terapkanPotongan: () => set(L.setelPotongan(S(), L.angkaKetik(S().ketik))),
    hapusPotongan: () => set(L.setelPotongan(S(), 0)),
    parkir: () => set(L.parkir(S())),
    pembeliLain: () => set(L.pembeliLain(S())),
    antrean: ({ id }) => set(L.pakaiAntrean(S(), Number(id))),
    buangAntrean: ({ id }) => set(L.buangAntrean(S(), Number(id))),
    bukaBayar: () => set({ lembar: 'bayar', ketik: '', kabar: '' }),
    // putaran 23: jual dengan bon hanya bila kisi SS2 & server membuka untuk peran ini (karyawan: minta owner) — tombol mati berkata sebabnya
    cara: ({ cara }) => { const tb = cara === 'Kredit' ? tombolAkun(opsi.akun ? opsi.akun() : null, 'jualBon') : { boleh: true }; if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); set(L.pilihCara(S(), cara)); },
    pecahan: ({ n }) => set(L.tambahUang(S(), Number(n))),
    uangPas: () => { const s = S(); const B = bonLamaKini(s, L.hitungTagihan(s)); set(B && B.bayar > 0 && !B.tolak ? { uang: B.terima } : L.uangPas(s)); },   // owner 16 Des 2026: PAS = belanja + bon lama
    uangKetik: () => set(L.uangKetik(S())),
    hapusUang: () => set({ uang: 0 }),
    // ---- bon lama dibayar sekalian (owner 16 Des 2026) ----
    bonLamaNota: ({ kunci }) => { const s = S(); const B = bonLamaKini(s, L.hitungTagihan(s)); if (!B) return; const p = B.pilih.slice(); const i = p.indexOf(String(kunci)); if (i >= 0) p.splice(i, 1); else p.push(String(kunci));
      set({ bonLama: { untuk: B.kunci, nota: p, nominal: '', sentuh: true }, uang: 0, kabar: '' }); },   // pilihan berubah → uang diterima diketuk ulang (angka TERIMA berubah)
    bonLamaKetik: (v) => { const s = S(); const B = bonLamaKini(s, L.hitungTagihan(s)); if (!B) return; set({ bonLama: { untuk: B.kunci, nota: B.pilih, nominal: String(v || '').replace(/\D/g, '').slice(0, 12), sentuh: true }, uang: 0 }); },
    simpan: async () => aksi.catatNota(false),
    simpanTembus: async () => aksi.catatNota(true),   // putaran 31b: ketukan kedua owner — jual dulu, tandai untuk dicocokkan
    // owner 3 Okt (freeze saat catat nota): "Mencatat…" digambar DULU (satu bingkai), baru nota disusun (±0,2 detik di Mac); ketukan ganda selama
    // nota masih dicatat (menunggu server ≤1,5 detik) diabaikan — dulu bisa mencatat nota yang sama dua kali
    catatNota: async (tembusYakin) => {
      if (S().karcis) return aksi.simpanRinci();
      if (_mencatat) return;
      _mencatat = true;
      try { set({ kabar: 'Mencatat…', kabarAwas: false }); await sebingkai(); await aksi.catatNotaInti(tembusYakin); } finally { _mencatat = false; }
    },
    catatNotaInti: async (tembusYakin) => {
      // tinjauan 7 Okt: SBN — baris yang dipulihkan sesudah muat ulang diputus ulang (nego) dengan akun yang masuk; harga berubah → keranjang diperbarui, nota ditahan
      // owner 16 Des 2026 (bon lama dibayar sekalian): dihitung dari keadaan yang SAMA dengan notanya; uang yang diteruskan ke mesin nota = uang diterima
      // dikurangi bon lama (nota menyimpan uang & kembalian BELANJA-nya; kembaliannya sama). Ditolak di sini = belum ada yang ditulis.
      const s0 = SBN(); const T0 = L.hitungTagihan(s0); const BL = bonLamaKini(s0, T0);
      if (BL && BL.tolak) return set({ kabar: BL.tolak, kabarAwas: true });
      // catatan bayar bon lama = SATU dokumen lagi di kiriman yang sama → batas dokumen nota akun bukan-owner dikurangi satu (0 = owner, tanpa batas)
      const r = L.simpanNota(Object.assign({}, s0, BL && BL.bayar > 0 ? { uang: BL.uangNota, batasDok: s0.batasDok > 0 ? Math.max(1, s0.batasDok - 1) : s0.batasDok } : {}, { tembusYakin: tembusYakin === true, dilayani: dilayaniSah() }));   // owner 17 Nov: hanya mode owner, hanya nama yang masih aktif
      if (r.tolak) return set(Object.assign({}, r.perbarui || {}, { kabar: r.tolak, kabarAwas: true, tembusTanya: r.perluTembus || null }));
      if (BL && BL.bayar > 0) { const sb = BO.susunBayarSekalian(s0.sekarang || new Date(), s0.pelanggan, s0.bonLama, { cara: s0.cara, perlu: T0.perlu, uang: T0.uang }, L.waktuSekarang(s0.sekarang || undefined), r.nota.trxId);
        if (sb.tolak) return set({ kabar: sb.tolak, kabarAwas: true });
        r.dokumen = r.dokumen.concat(sb.dokumen); r.ringkas += ' · ' + sb.ringkas; r.patch = Object.assign({}, r.patch, { bonLama: null, notaTerakhir: Object.assign({}, r.patch.notaTerakhir, { ringkas: r.ringkas, bonLama: { nominal: sb.bayar, id: sb.dokumen[0].data.id } }) }); }
      const keranjangTadi = S().keranjang.slice(); const uangTadi = S().cara === 'Tunai' ? S().uang : 0;
      // penutup omzet (owner 29 Sep): angka Hari ini SEBELUM nota ini ditahan selama adegan berjalan. Dipasang SEBELUM menulis (tinjauan 29 Sep):
      // Firestore memancarkan snapshot lokal sebelum server mengaku → dulu angka sempat naik, turun lagi, lalu naik saat koin mendarat.
      // Nota kedua saat tahanan masih jalan: patokan TERLAMA dipertahankan, hanya token terakhir yang melepas & merayakan jumlah gabungannya.
      const hariTadi = _tahanHari && Date.now() < _tahanHari.sampai ? _tahanHari.hari : L.hariIni(S());
      const token = ++_tokenPenutup; _tahanHari = { hari: hariTadi, sampai: Date.now() + 5000, token };
      const lepasBila = () => { if (_tahanHari && _tahanHari.token === token) _tahanHari = null; };
      tahanRak(2500);   // menunggu server ≤1,5 detik + mulai adegan: rak lama dipakai, dilepas di bawah
      set({ kabar: 'Mencatat…', kabarAwas: false });
      // tinjauan 7 Okt (NOTA GANDA): dokumen nota masuk antrean perangkat SEKETIKA, server ditunggu ≤1,5 detik. Selama itu simpanan keranjang = "sedang mencatat
      // <trxId>" TANPA keranjang ini — halaman dimuat ulang di jendela itu tidak memulihkan keranjang yang notanya sudah dikirim. Selesai (tercatat / ditolak / gagal)
      // → simpanan biasa dari keadaan sesudahnya (ditolak: keranjang masih ada, ikut tersimpan lagi).
      tahanSimpanan({ trxId: r.nota.trxId, ringkas: r.ringkas });
      try {
        const h = await tulisDokumen(r.dokumen);
        if (h && h.gagal) { lepasBila(); lepasRak(0); return set({ kabar: 'DITOLAK, nota tidak tersimpan: ' + h.pesan, kabarAwas: true }); }
        if (!(h && h.simulasi)) lampu('lampuBerhasil');
        const lamaAdegan = adeganNota(r.nota, keranjangTadi, uangTadi);
        tahanRak(4500); lepasRak(lamaAdegan ? Math.min(4000, lamaAdegan + 120) : 0);   // rak disusun ulang sesudah adegan selesai, bukan saat adegan mulai   // hanya sesudah nota SUNGGUH tercatat — adegan tidak boleh merayakan nota yang ditolak
        const tambahOmzet = r.dokumen.filter((d) => d.koleksi === 'penjualan').reduce((a, d) => a + (Number(d.data.hargaTotal) || 0), 0);
        // PENUTUP (owner 29 Sep: "animasi setelah transaksi, omzet bertambah"): omzet TIDAK langsung naik — ditahan sampai barang selesai
        // diserahkan, lalu koin emas terbang dari panggung ke angka omzet dan angkanya bergulir naik. Tanpa adegan (kurangi gerakan) → seperti dulu.
        if (lamaAdegan && tambahOmzet > 0 && !document.hidden && _tahanHari && _tahanHari.token === token) { _tahanHari.sampai = Date.now() + lamaAdegan + 2600; setTimeout(() => penutupOmzet(token), Math.max(0, lamaAdegan - 320)); }
        // tanpa adegan: rayakan KENAIKAN SUNGGUHAN angka Hari ini (39b no. 19: nota tukar membawa retur, omzet cuma naik sebesar selisihnya) — sesudah layar digambar ulang
        else { lepasBila(); if (!TJ.aktif()) setTimeout(() => rayakanOmzet(L.hariIni(S()).omzet - hariTadi.omzet), 80); }
        set(Object.assign({}, r.patch, { kabar: (h && h.simulasi ? 'SIMULASI (cadangan, tidak ke Firestore) — ' + r.ringkas : kabarKiriman(h, 'Tersimpan — ' + r.ringkas)) + (r.tembus && r.tembus.some((t) => t.selisihKg > 0.004) ? ' · TEMBUS STOK, tandai dicocokkan: ' + r.tembus.filter((t) => t.selisihKg > 0.004).map((t) => t.nama + ' ' + String(Math.round(t.selisihKg * 10) / 10).replace('.', ',') + ' kg').join(', ') : '') + strukOtomatis(r) }));   // 39b no. 14 tinjauan T5
      } catch (e) { lepasBila(); lepasRak(0); set({ kabar: 'GAGAL mencatat: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
      finally { lepasSimpanan(); }
    },
    // 39b no. 9: hanya owner yang membuka KR1 (tanda kreditDibukaOwner); kiriman bukan-owner bertanda itu juga ditolak periksaKiriman
    // B2 (owner 17 Nov 2026): bon lewat batas → MINTA PERSETUJUAN OWNER (Ben, yang boleh bon). Owner memakai "buka kredit sekali" di bawah.
    mintaKredit: () => { const a = opsi.akun ? opsi.akun() : null; const s = S(); const t = L.hitungTagihan(s); const mb = bolehMintaOwner(a) || {}; const tb = tombolAkun(a, 'jualBon');
      if (!mb.boleh || !tb.boleh) return set({ kabar: (!tb.boleh ? tb.kalimat : mb.kalimat) || 'Minta owner belum bisa dari perangkat ini', kabarAwas: true });
      return tulisUmum(FK.fkSusunMinta(a, s.pelanggan, L.bonKeranjang(s, t), L.waktuSekarang(s.sekarang || undefined), { sisaJadiBon: s.cara !== 'Kredit' && t.sisaJadiBon })); },
    bukaKredit: () => { const tb = tombolLuarKisi(opsi.akun ? opsi.akun() : null); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); set({ kreditDibuka: true, kabar: 'Kredit dibuka sekali untuk nota ini — keputusan owner, tercatat di nota', kabarAwas: false }); },
    // ---- PUTARAN 20: rinci karcis kasir darurat (karcis-logika.js) ----
    bukaKarcis: () => set({ lembar: 'karcis', kabar: '' }),
    karcisPilih: ({ id }) => set(KC.ikatKarcis(S(), id, S().sekarang || new Date())),
    karcisTebak: ({ i, j }) => { const s = SBN(); if (!s.karcis) return; let T = KC.tebakanKarcis(KC.nominalKarcis(s.karcis).nominal)[Number(i)]; if (!T) return; if (j !== undefined && T.seharga) T = T.pilihan[Number(j)]; if (!T) return; set(KC.pakaiTebakan(s, T)); },   // putaran 31.1: j = nama yang dipilih dari tebakan seharga
    karcisLepas: () => set(KC.lepasKarcis(S())),
    // putaran 25: pembalik untuk karcis / rincian bulan terkunci — stok dibetulkan lewat Stok › Cocokkan hari ini; barang kembali = retur hari ini
    kpKeCocok: () => { if (opsi.bukaStok) opsi.bukaStok('cocok'); else set({ kabar: 'Buka Stok › Cocokkan untuk membetulkan stok hari ini', kabarAwas: false }); },
    karcisPerbaiki: () => tulisUmum(KC.susunPerbaikanKarcis(S(), L.waktuSekarang(S().sekarang || undefined))),
    // owner 11 Okt: nominal karcis dibetulkan saat merinci (naik / turun, alasan wajib) — drafnya menempel di karcis yang diikat
    kcNominalBuka: ({ n }) => set(KC.bukaNominalKarcis(S(), n)),
    kcNominal: (v) => set({ karcis: KC.ketikNominalKarcis(S(), 'nominal', v) }),
    kcNominalAlasan: (v) => set({ karcis: KC.ketikNominalKarcis(S(), 'alasan', v) }),
    kcNominalTutup: () => set(KC.tutupNominalKarcis(S())),
    kcSisaBon: ({ v }) => { if (v === '1') { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'jualBon'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); } set(KC.pilihSisaBon(S(), v === '1')); },   // owner 17 Nov: kekurangan bayar karcis jadi bon atas nama pembeli
    // putaran 25b: BATALKAN karcis kasir darurat yang salah ketik (padanan mulaiBatalkanTrx sistem lama) — dari daftar karcis, alasan wajib
    kcBatalBuka: ({ id }) => set({ kcBatal: { id: String(id), alasan: '' }, kabar: '' }),
    // owner 17 Nov 2026 (butir 2): batalkan nota apa pun dari Riwayat — owner saja, alasan wajib, ketukan kedua (batal-nota-logika.js)
    // owner 23 Des 2026 (batas penjaga, rules v34): penjaga juga — nota sederhana yang baru dibuat dibatalkan sendiri, selebihnya minta owner
    bnBuka: ({ k, trx, grup, id }) => { if (!akunOwner() && !bnBolehStaf()) return; set({ bnBuka: { k: String(k || ''), trxId: trx || null, grupNota: grup || null, id: id || null, alasan: '', yakin: false }, kabar: '' }); },
    bnTutup: () => set({ bnBuka: null }),
    // owner 24 Nov 2026 ("gua ada salah catat"): ganti pembeli satu nota — owner saja, alasan wajib, ketukan kedua (ganti-pembeli-logika.js)
    gpBuka: ({ k, trx, grup, id }) => { if (!akunOwner()) return; set({ gpBuka: { k: String(k || ''), trxId: trx || null, grupNota: grup || null, id: id || null, nama: '', alasan: '', yakin: false }, bnBuka: null, kabar: '' }); },
    gpTutup: () => set({ gpBuka: null }),
    gpNama: (v) => set({ gpBuka: Object.assign({}, S().gpBuka || {}, { nama: String(v || '').slice(0, 60), yakin: false }) }),
    gpNamaPil: ({ nama }) => set({ gpBuka: Object.assign({}, S().gpBuka || {}, { nama: String(nama || ''), yakin: false }) }),
    gpAlasan: (v) => set({ gpBuka: Object.assign({}, S().gpBuka || {}, { alasan: String(v || '').slice(0, 120), yakin: false }) }),
    gpAlasanPil: ({ v }) => set({ gpBuka: Object.assign({}, S().gpBuka || {}, { alasan: String(v || ''), yakin: false }) }),
    gpYa: async () => {
      const b = S().gpBuka; if (!b || !akunOwner()) return;
      const P = GP.gpPeriksa(b, b.nama); if (P.tolak) return set({ kabar: P.tolak, kabarAwas: true });
      if (String(b.alasan || '').trim().length < 3) return set({ kabar: 'Tulis alasannya dulu (mis. salah orang)', kabarAwas: true });
      if (!b.yakin) return set({ gpBuka: Object.assign({}, b, { yakin: true }) });
      const r = GP.gpSusun(b, b.nama, b.alasan, L.waktuSekarang(S().sekarang || undefined)); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true });
      await tulisUmum(Object.assign({}, r, { patch: Object.assign({}, r.patch || {}, { gpBuka: null }) }));
    },
    bnAlasan: (v) => set({ bnBuka: Object.assign({}, S().bnBuka || {}, { alasan: String(v || '').slice(0, 120), yakin: false }) }),
    bnAlasanPil: ({ v }) => set({ bnBuka: Object.assign({}, S().bnBuka || {}, { alasan: String(v || ''), yakin: false }) }),
    bnYa: async () => {
      const b = S().bnBuka; if (!b) return;
      if (!akunOwner()) { if (!bnBolehStaf()) return; const ak = opsi.akun(); const w = L.waktuSekarang(S().sekarang || undefined); const B = BN.bnStaf(b, ak, ssBatasStaf().batalMenit, new Date(w.kini)); if (B.tolak) return set({ kabar: B.tolak, kabarAwas: true });
        if (String(b.alasan || '').trim().length < 3) return set({ kabar: 'Pilih dulu kenapa dibatalkan', kabarAwas: true });
        const sendiri = B.sendiri && !b.paksaTanya;   // paksaTanya: penyusun sudah bilang nota ini harus ditanyakan (mis. barangnya terlalu banyak)
        if (sendiri && !b.yakin) return set({ bnBuka: Object.assign({}, b, { yakin: true }), kabar: '' });
        const r = sendiri ? BN.bnStafSusun(b, b.alasan, ak, ssBatasStaf().batalMenit, w) : BN.bnSusunMinta(b, b.alasan, ak, w);
        if (r.tanya) return set({ kabar: r.tanya + ' Tanya owner dulu.', kabarAwas: true, bnBuka: Object.assign({}, b, { yakin: false, paksaTanya: r.tanya }) });
        return tulisUmum(r); }
      const P = BN.bnPeriksa(b); if (P.tolak) return set({ kabar: P.tolak, kabarAwas: true });
      if (String(b.alasan || '').trim().length < 3) return set({ kabar: 'Tulis alasannya dulu (mis. salah catat, uji coba)', kabarAwas: true });
      if (!b.yakin) return set({ bnBuka: Object.assign({}, b, { yakin: true }) });
      if (P.jalur === 'rinci') { set({ bnBuka: null }); return aksi.urungRinci({ g: P.rinci.grupNota, asli: P.rinci.asliId }); }
      const r = BN.bnSusun(b, b.alasan, L.waktuSekarang(S().sekarang || undefined)); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true });
      await tulisUmum(Object.assign({}, r, { patch: Object.assign({}, r.patch || {}, { bnBuka: null }) }));
    },
    kcBatalTutup: () => set({ kcBatal: null }),
    kcBatalAlasan: (v) => set({ kcBatal: Object.assign({}, S().kcBatal || {}, { alasan: String(v || '').slice(0, 120) }) }),
    kcBatalSimpan: () => { const b = S().kcBatal; if (!b) return; return tulisUmum(KC.susunBatalKarcis(b.id, b.alasan, L.waktuSekarang(S().sekarang || undefined))); },
    urungRinci: async ({ g, asli }) => { const r = KC.susunUrungRinci({ grupNota: g, asliId: asli }, L.waktuSekarang(S().sekarang || undefined)); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true }); await kirimUrung(r, { lembar: 'karcis' }); },
    simpanRinci: async () => {
      const r = KC.susunRinciDokumen(S(), L.waktuSekarang(S().sekarang || undefined));
      if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true });
      set({ kabar: 'Menyimpan rincian…', kabarAwas: false });
      try { const h = await tulisDokumen(r.dokumen); if (h && h.gagal) return set({ kabar: 'DITOLAK, rincian tidak tersimpan: ' + h.pesan, kabarAwas: true });
        set(Object.assign({}, r.patch, { kabar: (h && h.simulasi ? 'SIMULASI (cadangan, tidak ke Firestore) — ' + r.ringkas : kabarKiriman(h, 'Tersimpan — ' + r.ringkas)) }));
      } catch (e) { set({ kabar: 'GAGAL menyimpan rincian: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
    },
    // ---- PUTARAN 20: retur TANPA nota & tukar yatim (retur-logika.js) ----
    // rules v33 (owner 19 Des 2026): retur TANPA NOTA (nominal diketik tangan) tetap owner — Penjaga laci mengabari owner
    rtTanpaBuka: () => { if (!tombolLuarKisi(opsi.akun ? opsi.akun() : null).boleh) return set({ kabar: 'Retur tanpa nota dicatat owner — kirim pesan ke owner: nama pembeli, barang apa, berapa, alasannya', kabarAwas: true });
      set(Object.assign(RT.returAwal(), { rtCari: S().rtCari, lembar: 'returTanpa', ketik: '' })); },
    rtJenis: ({ v }) => set({ rtJenis: v, rtBarang: '', rtYakin: false, ketik: '' }),
    rtBarang: ({ k }) => set({ rtBarang: k, rtYakin: false }),
    catatReturTanpa: async () => {
      const r = RT.susunReturTanpaNota(S(), L.waktuSekarang(S().sekarang || undefined));
      if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true, rtYakin: !!r.perluYakin });
      if (r.ikat) { const p = L.ikatTukar(S(), r.ikat); return set(p.kabar ? p : Object.assign({}, r.patch, p)); }   // 3 Jan 2027: tukar tanpa nota lahir bersama nota penggantinya
      set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
      try { const h = await tulisDokumen(r.dokumen); if (h && h.gagal) return set({ kabar: 'DITOLAK, retur tidak tersimpan: ' + h.pesan, kabarAwas: true });
        set(Object.assign({}, r.patch, { kabar: kabarKiriman(h, r.patch.kabar) })); } catch (e) { set({ kabar: 'GAGAL mencatat retur: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
    },
    tkSusul: ({ id }) => { const r = RT.ikatSusulan(id); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true }); const p = L.ikatTukar(S(), r.ikat); if (p.kabar) return set(p); set(Object.assign({}, p, { jalur: 'sering', lembar: null, kabar: r.kabar, kabarAwas: false })); },
    tkYakinLebih: () => set(L.yakinLebihSusulan(S())),
    tkSudahBuka: ({ id }) => set({ rtPengganti: id, lembar: 'pengganti', kabar: '' }),
    tkSudahPilih: ({ id }) => tulisUmum(RT.susunPenggantiTercatat(S().rtPengganti, id, L.waktuSekarang(S().sekarang || undefined))),
    batalkanNota: async () => {
      const nt = S().notaTerakhir;
      // owner 23 Des 2026: penjaga → lembar batal nota di Riwayat (alasan, boleh sendiri / tanya owner); jalur 90 detik di bawah = owner
      if (nt && !nt.rinci && !akunOwner() && bnBolehStaf()) { const n0 = ST.notaDari({ trxId: nt.trxId }); if (n0 && n0.baris.length) { const k = RW.rwKunci(n0.baris[0]);
        set({ jalur: 'riwayat', lembar: null, rwCari: '', rwPeriode: 'semua', rwJenis: '', rwCara: '', rwBuka: k, bnBuka: { k, trxId: nt.trxId || null, grupNota: null, id: String(n0.id), alasan: '', yakin: false }, kabar: '' });
        // lembarnya ada di baris Riwayat (di bawah saringan): dibawa ke tengah layar supaya pertanyaannya langsung kelihatan
        setTimeout(() => { const el = document.querySelector('.layar-jual [data-k="bn-form"]') || document.querySelector('[data-k="bn-form"]'); if (el && el.scrollIntoView) el.scrollIntoView({ block: 'center' }); }, 60); return; } }
      if (nt && nt.rinci) { const r = KC.susunUrungRinci(nt.rinci, L.waktuSekarang(S().sekarang || undefined)); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true }); await kirimUrung(r); return; }
      const p = L.susunPembatalan(S().notaTerakhir, 'Diurungkan dari sistem baru');
      if (!p) return set({ notaTerakhir: null, kabar: 'Tidak ada nota yang bisa dibatalkan', kabarAwas: true });
      if (p.tolak) return set({ kabar: p.tolak, kabarAwas: true });
      set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
      try {
        // putaran 25: tandai-batal + cabut kantong/pelunasan/retur dalam SATU kiriman yang hasilnya diperiksa (dulu dua kiriman, hasil tidak diperiksa:
        // kalau yang pertama ditolak server, yang kedua tetap jalan dan layar tetap bilang "dibatalkan")
        const h = await tulisDokumen(p.dokumen, p.hapus, { jejakHapus: 'dicabut bersama nota yang dibatalkan' });
        if (h && h.gagal) return set({ kabar: 'DITOLAK, nota TIDAK dibatalkan: ' + h.pesan, kabarAwas: true });
        set({ notaTerakhir: null, kabar: kabarKiriman(h, 'Nota dibatalkan — ' + p.jumlah + ' baris ditandai dibatalkan (tidak dihapus)' + (p.hapus.some((x) => x.koleksi === 'retur') ? '; retur tukarnya ikut dicabut (lahir bersama, pergi bersama)' : '')
          + (nt && nt.bonLama ? ' · pembayaran BON LAMA ' + RP(nt.bonLama.nominal) + ' yang dicatat bersama nota ini TETAP berlaku — kalau uangnya ikut dikembalikan, hapus di Pelanggan › Bon' : '')), kabarAwas: !!(nt && nt.bonLama) });
      } catch (e) { set({ kabar: 'GAGAL membatalkan: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
    },
    bukaPelanggan: () => set({ lembar: 'pelanggan', cariPelanggan: '' }),
    pilihPelanggan: ({ nama }) => set(Object.assign({ lembar: null, cariPelanggan: '', kabar: '' }, L.gantiPelanggan(SBN(), nama))),   // B1: harga ikut tingkat pembeli
    lepasPelanggan: () => set(Object.assign({ kabar: '' }, L.gantiPelanggan(SBN(), ''))),
    cariPelanggan: (v) => set({ cariPelanggan: String(v || '').slice(0, 40) },),
    enterPelanggan: (v) => { const n = String(v || '').trim(); if (n) set(Object.assign({ lembar: null, cariPelanggan: '' }, L.gantiPelanggan(SBN(), n))); },
    tutupKabar: () => set({ kabar: '' }),
    // ---- putaran 3 ----
    namaRepack: (v) => set({ namaRepack: String(v || '').slice(0, 60) }),
    bonus: ({ id }) => set(L.toggleBonus(SBN(), id)),
    // paket 8 Des (owner 5 Des 2026): lembar BONUS — banyak bebas (1, 2, 3, …), satuan kemasan unit · literan L · karung karung atau L (kasir pilih); bonus staf
    // tetap lewat jatah nego (setelBonus memutusnya atas nama akun yang masuk — SBN)
    bukaBonus: ({ id }) => { const b = S().keranjang.find((x) => x.id === id); const sat = b ? L.satuanBonusBaris(b.trx) : null; if (!sat) return set({ kabar: 'Bonus hanya untuk kemasan, literan, dan karung', kabarAwas: true });
      const B = NG.ngBonusBentuk(b.trx); set({ lembar: 'bonus', bonusId: id, bnSatuan: B ? B.satuan : sat[0], ketik: B ? String(B.n).replace('.', ',') : '', kabar: '' }); },
    bnSatuan: ({ v }) => set({ bnSatuan: v, ketik: '' }),
    bnPreset: ({ n }) => set(L.setelBonus(SBN(), S().bonusId, Number(n), S().bnSatuan)),
    bnPasang: () => set(L.setelBonus(SBN(), S().bonusId, L.angkaKetik(S().ketik), S().bnSatuan)),
    bnLepas: () => set(L.setelBonus(SBN(), S().bonusId, 0, S().bnSatuan)),
    // paket 8 Des (owner 5 Des 2026): lembar KANTONG baris literan — paper bag / kantong kemasan semua merek berstok / karung bekas, lembar bebas, gratis atau dijual
    // paket 9 Des (owner 9 Des 2026): lembar yang SAMA untuk liter BONUS baris karung (bawaan tanpa kantong toko); isi awalnya dari logika (awalLembarKantong)
    bukaKantong: ({ id }) => { const b = S().keranjang.find((x) => x.id === id); const A = b ? L.awalLembarKantong(b.trx) : null; if (!A) return;
      set(Object.assign({ lembar: 'kantong', kantongId: id, kabar: '' }, A)); },
    ktPilih: ({ jenis }) => set({ ktJenis: String(jenis || '') }),
    ktLembar: ({ d }) => set({ ktLembar: Math.max(1, Math.round(Number(S().ktLembar) || 1) + Number(d)) }),
    ktDijual: ({ v }) => set({ ktDijual: v === '1' }),
    ktPakai: () => { const s = S(); if (!s.ktJenis) return set({ kabar: 'Pilih kantongnya dulu', kabarAwas: true }); const r = L.pasangKantong(SBN(), s.kantongId, { jenis: s.ktJenis, lembar: s.ktLembar, dijual: s.ktDijual }); set(r); gerakKantongBonus(r, s.kantongId); },
    ktTanpa: () => set(L.pasangKantong(SBN(), S().kantongId, { jenis: '' })),
    ktOtomatis: () => { const id = S().kantongId; const r = L.pasangKantong(SBN(), id, L.KANTONG_OTOMATIS); set(r); gerakKantongBonus(r, id); },
    // owner 24 Nov 2026: saran harga grosir per jumlah karung
    grosir: ({ id }) => set(L.toggleGrosir(SBN(), id)),
    // tinjauan no. 22: pengganti retur (nota Rp0) = retur & tukar → owner saja; bukan-owner: tombol menyebut sebabnya (penjaga kiriman juga menolak)
    penggantiRetur: ({ id }) => { const tb = tombolLuarKisi(opsi.akun ? opsi.akun() : null); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true }); set(L.togglePenggantiRetur(SBN(), id)); },
    // owner 10 Des 2026: karung bekas GRATIS (owner & semua staf; staf dibatasi jatah lembar per hari seluruh toko — setelan owner Menu › Toko ini › Peran & persetujuan › Atur)
    wadahGratis: ({ id }) => set(L.toggleWadahGratis(SBN(), id)),
    bukaPesanan: ({ saring }) => set({ lembar: 'pesanan', psSaring: saring || '' }),
    psSaring: (v) => set({ psSaring: String(v || '').slice(0, 40) }),
    antarPesanan: ({ id }) => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'pesanan'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });   // B4: owner + Ben
      return tulisPesanan(L.susunPesananAntar(id, L.waktuSekarang(S().sekarang || undefined))); },
    ikatPesanan: ({ id }) => set(L.ikatPesanan(SBN(), id)),   // B1: nego dihitung ulang dengan akun yang masuk
    lepasPesanan: () => set(L.lepasPesanan(S())),
    // ---- putaran 4: retur menunjuk nota ----
    rtCari: (v) => set({ rtCari: String(v || '').slice(0, 40) }),
    // ---- RIWAYAT PENJUALAN (owner 28 Sep): baca saja; struk & retur lewat jalur yang sudah ada (bukaStruk, tunjukNota)
    rwCari: (v) => set({ rwCari: String(v || '').slice(0, 40), rwN: RW.RW_LANGKAH, rwBuka: null }),
    rwPeriode: ({ p }) => set({ rwPeriode: p, rwN: RW.RW_LANGKAH, rwBuka: null }),
    rwJenis: ({ j }) => set({ rwJenis: j || '', rwN: RW.RW_LANGKAH, rwBuka: null }),
    rwCara: ({ c }) => set({ rwCara: c || '', rwN: RW.RW_LANGKAH, rwBuka: null }),
    rwBatal: () => set({ rwBatal: !S().rwBatal, rwN: RW.RW_LANGKAH, rwBuka: null }),
    rwLagi: () => set({ rwN: (S().rwN || RW.RW_LANGKAH) + RW.RW_LANGKAH }),
    rwBuka: ({ k }) => set({ rwBuka: S().rwBuka === k ? null : k }),
    rwBersih: () => set({ rwCari: '', rwPeriode: 'semua', rwJenis: '', rwCara: '', rwBatal: false, rwN: RW.RW_LANGKAH, rwBuka: null }),
    // rules v33: retur yang menunjuk nota — kisi SS2 'retur' (Penjaga laci boleh sendiri bawaannya; owner bisa memutarnya di Peran & persetujuan)
    tunjukNota: ({ id }) => { const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'retur'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });
      set(Object.assign(RT.returAwal(), { rtCari: S().rtCari, rtNotaId: id, lembar: 'retur', ketik: '' })); },
    // 3 Jan 2027: nota sebelum tutup buku dibuka seminggu demi seminggu dari arsip (owner saja — rules)
    rtArsipBuka: async () => { const A = RT.arsipRetur(S().sekarang); if (_rtArsipSibuk || !A || !A.berikut || !akunOwner()) return; _rtArsipSibuk = true;
      set({ kabar: 'Membuka nota ' + A.tahun + ' dari arsip…', kabarAwas: false });
      try { await RT.muatArsipRetur(S().sekarang); _rtArsipSibuk = false; set({ kabar: '' }); }
      catch (e) { _rtArsipSibuk = false; set({ kabar: 'Arsip nota ' + A.tahun + ' tidak terbaca — perlu internet. Coba lagi. (' + (e && e.message ? e.message : e) + ')', kabarAwas: true }); } },
    rtKondisi: ({ v }) => set({ rtKondisi: v }),
    rtPerKg: ({ v }) => set({ rtPerKg: v === '1', ketik: '' }),   // owner 19 Des 2026: kemasan yang sudah dibuka diretur per kg (jumlah diketik ulang)
    rtPenyelesaian: ({ v }) => set({ rtPenyelesaian: v, rtTimpa: false }),
    rtAlasanChip: ({ v }) => set({ rtAlasan: v }),
    rtAlasan: (v) => set({ rtAlasan: String(v || '').slice(0, 120) }),
    rtTimpa: () => set({ rtTimpa: !S().rtTimpa }),
    rtNominal: (v) => set({ rtNominal: String(v || '').slice(0, 15) }),
    rtAlasanTimpa: (v) => set({ rtAlasanTimpa: String(v || '').slice(0, 120) }),
    catatRetur: async () => {
      const r = RT.susunRetur(S(), L.waktuSekarang(S().sekarang || undefined));
      if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true });
      if (r.ikat) { const p = L.ikatTukar(S(), r.ikat); if (p.kabar) return set(p); return set(Object.assign({}, r.patch, p)); }
      set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
      try {
        const h = await tulisDokumen(r.dokumen);
        if (h && h.gagal) return set({ kabar: 'DITOLAK, retur tidak tersimpan: ' + h.pesan, kabarAwas: true });
        // owner 19 Des 2026: struk bukti retur ditawarkan sesudah CATAT RETUR — lembar struknya langsung terbuka (Kirim WhatsApp / Cetak)
        const dR = (r.dokumen || []).find((x) => x.koleksi === 'retur');
        set(Object.assign({}, r.patch, { kabar: kabarKiriman(h, r.patch.kabar) }, dR ? { lembar: 'struk', strukKunci: { returId: String(dR.data.id) }, strukKertas: null, strukScan: false, strukSertakan: null } : {}));
      } catch (e) { set({ kabar: 'GAGAL mencatat retur: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
    },
    batalTukar: () => set(L.batalTukar(S())),
    // ---- putaran 15: wadah dijual (repack: wadah dipilih, lembar, dijual/ditanggung, upah) + harga jual wadah ----
    rpWadah: ({ jenis }) => { const sama = S().rpWadah === jenis; set({ rpWadah: sama ? '' : jenis, rpLembar: sama ? '' : String(WJ.saranLembar(L.angkaKetik(S().ketik), jenis) || '') }); },
    rpLembar: ({ d }) => set({ rpLembar: String(Math.max(0, Math.round(L.angkaKetik(S().rpLembar)) + Number(d || 0))) }),
    rpSaran: () => set({ rpLembar: String(WJ.saranLembar(L.angkaKetik(S().ketik), S().rpWadah)) }),
    rpDijual: ({ v }) => set({ rpDijual: v === '1' }),
    rpUpah: (v) => set({ rpUpah: String(v || '').replace(/[^\d]/g, '').slice(0, 9) }),
    bukaAturWadah: () => { const isi = {}; WJ.daftarAturWadah().forEach((d) => { isi[d.jenis] = d.harga ? String(d.harga) : ''; }); set({ lembar: 'aturWadah', aturWadah: isi, kabar: '' }); },
    aturWadahKetik: (v, el) => { const isi = Object.assign({}, S().aturWadah || {}); isi[el.dataset.jenis] = String(v || '').replace(/[^\d]/g, '').slice(0, 7); set({ aturWadah: isi }); },
    simpanAturWadah: () => tulisUmum(WJ.susunAturHargaWadah(S().aturWadah || {}, L.waktuSekarang(S().sekarang || undefined))),
    // ---- putaran 15: struk (JS3-A kertas & WA, JS3-C aturan otomatis) ----
    // owner 26 Nov 2026 (QR satu pintu): dibuka dari SCAN struk → pita keadaan nota menurut data (pindai-logika) tampil di atas lembar; ketukan biasa tidak
    bukaStrukRetur: ({ id }) => set({ lembar: 'struk', strukKunci: { returId: String(id) }, strukKertas: null, strukScan: false, strukSertakan: null, kabar: '' }),   // owner 19 Des 2026
    bukaStruk: ({ trx, grup, id, scan }) => set({ lembar: 'struk', strukKunci: { trxId: trx || null, grupNota: grup || null, id: id || null }, strukKertas: null, strukScan: !!scan, strukSertakan: null, kabar: '' }),
    // QR satu pintu: tombol "Bayar bon / faktur ›" di pita scan → Pelanggan › Bon orang itu, lembar bayar terbuka (faktur nota itu terpilih, nominal bila
    // jelas — pindai-logika). Pencatatannya tetap susunBayarBon di layar Pelanggan; di sini tidak ada yang ditulis.
    scanBayar: () => { const n = notaStruk(); const K = n ? SP.spKeadaanNota(n.nota, S().sekarang || new Date()) : null; if (!K || !K.bayar) return;
      const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });
      if (!opsi.bukaBayarBon) return set({ kabar: 'Bayar bon dicatat di layar Pelanggan › Bon', kabarAwas: true });
      // owner 16 Des 2026 (bayar menunjuk nota): nota struk itu terpilih di lembar bayar (kunci nota = grupNota dulu, seperti buku bon)
      opsi.bukaBayarBon(K.bayar.orang, { nominal: K.bayar.nominal, faktur: K.bayar.faktur.slice(), catatan: K.bayar.catatan, nota: ['n:' + String(n.nota.grupNota || n.nota.trxId || n.nota.id)] }); },
    strukKertas: ({ mm }) => set({ strukKertas: Number(mm) }),
    strukSertakan: ({ nama }) => { const kini = Object.assign({}, ST.stAtur().sertakan, S().strukSertakan || {}); const t = Object.assign({}, S().strukSertakan || {}); t[nama] = !kini[nama]; set({ strukSertakan: t }); },
    kirimWa: () => { const n = notaStruk(); if (!n) return; const st = ST.susunStruk(n.nota, n.atur, n.pilih); const w = bukaWa(st.wa);
      catatStruk(n.nota, 'wa', w ? 'dibuka di WhatsApp (tanpa nomor tujuan)' : 'jendela WhatsApp ditahan peramban');
      set({ kabar: w ? 'WhatsApp dibuka dengan struk ' + (n.nota.nama || 'tanpa nama') + ' ' + RP(n.nota.total) + ' — tanpa nomor tujuan, WhatsApp yang bertanya ke siapa' : 'Peramban menahan jendela WhatsApp — izinkan pop-up untuk alamat ini, lalu ketuk lagi', kabarAwas: !w }); },
    cetakStruk: () => { const n = notaStruk(); if (n) cetak(n.nota, n.atur, n.pilih, ''); },
    // nomor WA tersimpan (62…) dibuka dalam bentuk yang biasa dibaca (0…); disimpan lagi = dibakukan lagi oleh susunAturStruk
    bukaAturStruk: () => { const a = ST.stAtur(); a.kop.wa = TK.tkWaTampil(a.kop.wa); set({ lembar: 'aturStruk', aturStruk: a, kabar: '' }); },
    aturStrukKop: (v, el) => { const a = drafStruk(); a.kop[el.dataset.kolom] = String(v || '').slice(0, 80); set({ aturStruk: a }); },
    aturStrukKaki: (v) => { const a = drafStruk(); a.kaki = String(v || '').slice(0, 80); set({ aturStruk: a }); },
    aturStrukKertas: ({ mm }) => { const a = drafStruk(); a.kertas = Number(mm); set({ aturStruk: a }); },
    aturStrukSertakan: ({ nama }) => { const a = drafStruk(); a.sertakan[nama] = !a.sertakan[nama]; set({ aturStruk: a }); },
    aturStrukOto: ({ jalur, v }) => { const a = drafStruk(); a.oto[jalur] = v; set({ aturStruk: a }); },
    aturStrukOrang: ({ kunci, v }) => { const a = drafStruk(); if (v === 'ikut') delete a.perOrang[kunci]; else a.perOrang[kunci] = v; set({ aturStruk: a }); },
    simpanAturStruk: () => tulisUmum(ST.susunAturStruk(S().aturStruk || ST.stAtur(), L.waktuSekarang(S().sekarang || undefined))),
  };
  const drafStruk = () => JSON.parse(JSON.stringify(S().aturStruk || ST.stAtur()));
  /** Nota yang sedang dibuka di lembar struk + setelan + timpaan untuk struk ini saja. */
  function notaStruk() {
    const s = S(); if (!s.strukKunci) return null; const nota = ST.notaDari(s.strukKunci); if (!nota) return null;
    const atur = ST.stAtur(); return { nota, atur, pilih: { kertas: s.strukKertas || atur.kertas, sertakan: Object.assign({}, atur.sertakan, s.strukSertakan || {}), kini: hariIniIso(s.sekarang) } };   // kini: tanggal "per" di bawah Sisa bon = jam layar (cadangan: tanggal cadangannya)
  }
  // window.open(…, 'noopener') SELALU mengembalikan null menurut aturan peramban (walau jendelanya terbuka) → dulu tiap kirim tercatat "ditahan peramban".
  // Dibuka tanpa fitur itu supaya null = sungguh ditahan; opener diputus sesudahnya (jendela baru tidak bisa menyentuh halaman toko).
  function bukaWa(teks) { try { const w = window.open(ST.tautanWa(teks), '_blank'); if (w) { try { w.opener = null; } catch (e) { /* jendela sudah pindah asal */ } } return w; } catch (e) { return null; } }
  // Lampu = hiasan penanda. Apa pun yang terjadi padanya (perangkat tanpa lampu, modul perangkat tidak termuat) TIDAK boleh menggagalkan
  // simpan nota atau cetak: 19 Nov 2026 panggilan lampu yang melempar sempat membuat nota yang SUDAH tercatat dilaporkan "GAGAL mencatat".
  function lampu(nama) { try { const f = PK[nama]; if (typeof f === 'function') { const j = f(); if (j && typeof j.catch === 'function') j.catch(() => {}); } } catch (e) { /* tanpa lampu */ } }
  /** Cetak: printer USB perangkat ini bila ada (aplikasi tablet kasir / WebUSB — inti/printer.js, setelan di uji-cetak.html), selain itu atau kalau
   *  printer gagal = teks struk yang sama lewat dialog cetak perangkat ini. Isi struk sama persis di kedua jalur (garis susunStruk). */
  // Satu cetakan pada satu waktu (uji owner 20 Nov 2026 malam): tombol Cetak dulu tidak berubah selama printer belum mengabari, jadi diketuk
  // lagi — dan permintaan kedua itu memutus sambungan cetakan pertama ("printer tidak tersambung", dua baris struk keluar untuk satu struk).
  // Selama `mencetak`, tombolnya bertulisan "Mencetak…" dan ketukan berikutnya hanya dijawab kabar; tidak ada yang dikirim ke printer.
  // `mencetak` = saat cetakan yang sedang ditunggu dimulai (0 = tidak ada); sesudah PK.BATAS_SIBUK_MS dianggap selesai supaya tombol tidak macet.
  let mencetak = 0;
  // owner 26 Nov 2026 (QR satu pintu): isi QR struk — nomor WhatsApp toko dari setelan struk + nomor nota pendek & tanggal yang SAMA dengan tulisan struknya
  // owner 16 Des 2026 (bayar bon yang rapi): struk BON bernama → QR = halaman cek bon orang itu (rincian & riwayat), dengan kunci nota di ekornya supaya
  // tablet tetap membuka notanya; halaman cek bonnya belum dikenal perangkat ini / struk tunai → QR WhatsApp toko seperti dulu
  const dasarTautan = () => { try { return new URL('.', location.href).href; } catch (e) { return ''; } };
  const qrStruk = (nota) => { const wa = TK.tkQrStruk(nota, { wa: ST.stAtur().kop.wa, no: ST.stNoNota(nota), tgl: nota && nota.tanggal });
    if (!nota || nota.cara !== 'Kredit' || !nota.nama) return wa; const D = BP.bpUntuk(nota.nama); if (!D) return wa;
    const k = TK.tkQrNota(nota); return BP.bpQr(D.id, dasarTautan(), opsi.proyekId ? opsi.proyekId() : '', k ? k.slice(TK.TK_AWALAN_NOTA.length) : '', TK.TK_QR_WA_MAKS) || wa; };
  // Kabar gagal cetak tidak boleh hidup lebih lama dari gagalnya: begitu struk berikutnya SUNGGUH keluar, kabar gagal yang masih terpampang dibuang.
  let kabarGagal = '';
  const kabariGagal = (teks) => { kabarGagal = teks; set({ kabar: teks, kabarAwas: true }); };
  const sedangCetak = () => mencetak > 0 && Date.now() - mencetak < PK.BATAS_SIBUK_MS;
  // kabar "tunggu kabarnya dulu" tidak boleh hidup lebih lama dari cetakan yang ditunggunya; jawaban cetakan lama tidak menyentuh yang lebih baru
  const usaiCetak = (k) => { if (mencetak !== k) return; mencetak = 0; set(S().kabar === PK.KALIMAT_MASIH_MENCETAK ? { kabar: '', kabarAwas: false } : {}); };
  function cetak(nota, atur, pilih, ket) {
    const st = ST.susunStruk(nota, atur, pilih); if (!st) return;
    if (sedangCetak() || PK.printerSibuk()) { set({ kabar: PK.KALIMAT_MASIH_MENCETAK, kabarAwas: true }); return; }
    let k = 0;
    PR.jalurCetak().then((j) => {
      if (j === 'dialog') { cetakDialog(st, nota, ket); return; }
      // paket S2a: QR nomor nota di struk bila setelan printer perangkat ini menyertakan QR ("Printer tablet ini") — scan struk itu membuka notanya.
      // Gaya gambar: digambar di samping tanda tangan (owner 20 Nov 2026); gaya teks: dicetak printer di bawah struk.
      // owner 26 Nov 2026 (QR satu pintu): nomor WhatsApp toko diisi → QR = chat WA toko berpesan nomor nota; tablet tetap membuka nota dari QR itu
      const qr = PR.prAtur().qr && nota.jenisStruk !== 'retur' ? qrStruk(nota) : '';   // struk retur: tanpa QR (QR membuka nota penjualan)
      k = mencetak = Date.now(); set({});
      return PR.cetakGaris(st.garis, { logoToko: st.logo, qr }).then((r) => {   // owner 17 Nov (butir 3): logo toko bersama bila setelan struk menyertakannya
        usaiCetak(k);
        if (kabarGagal && S().kabar === kabarGagal) set({ kabar: '', kabarAwas: false });
        kabarGagal = '';
        catatStruk(nota, 'cetak', (ket ? ket + ' · ' : '') + PR.namaPrinter(r.jalur) + PR.namaJalur(r.jalur) + ' · gaya ' + r.gaya + ' · ' + r.kertas + ' mm');
        // paket S1: SDK SUNMI mengabari kertas hampir habis; jalur SUNMI yang jatuh ke USB langsung disebut supaya ketahuan (struknya tetap keluar)
        if (r.peringatan) { lampu('lampuKertas'); set({ kabar: r.peringatan + ' — struk ini tetap tercetak', kabarAwas: true }); }
        else if (r.cadanganDari) set({ kabar: 'Struk tercetak lewat USB langsung; jalur SDK SUNMI tidak jalan (' + r.cadanganDari + ')', kabarAwas: false });
      }).catch((e) => {
        usaiCetak(k);
        // cetakan lain (label, surat jalan) belum dikabari: bukan kegagalan printer — tanpa lampu gagal, tanpa dialog
        if (PK.masihMencetak(e)) { set({ kabar: PK.KALIMAT_MASIH_MENCETAK, kabarAwas: true }); return; }
        lampu('lampuGagal');
        // uji owner 20 Nov 2026 (Bluetooth): printer diam sesudah data dikirim = hasil TIDAK DIKETAHUI, bukan "gagal". Kertasnya dilihat dulu;
        // dialog cetak tidak dibuka sendiri (kalau struknya ternyata keluar, dialog itu hanya membingungkan) — tombol Cetak tetap ada untuk mengulang.
        if (PK.hasilTakDiketahui(e)) { kabariGagal(PK.KALIMAT_TAK_DIKABARI); return; }
        // di aplikasi tablet tidak ada dialog cetak yang bisa dipakai (lihat cetakDialog): katakan terus terang struknya tidak keluar, jangan catat apa-apa
        if (PK.asliAda()) { kabariGagal(PR.sebutPrinter(j) + ' gagal (' + (e && e.message ? e.message : e) + ') — ' + TANPA_DIALOG); return; }
        kabariGagal(PR.sebutPrinter(j) + ' gagal (' + (e && e.message ? e.message : e) + ') — dialog cetak dibuka sebagai gantinya');
        cetakDialog(st, nota, ket);
      });
    }).catch(() => { usaiCetak(k); cetakDialog(st, nota, ket); });
  }
  // Uji owner 20 Nov 2026 di tablet: "dialog cetak dibuka sebagai gantinya" hanya BERKELEBAT lalu hilang — aplikasi tablet tidak punya
  // dialog cetak yang bisa dipakai — tetapi tiap kali itu tercatat satu baris "dialog cetak perangkat ini" di Struk keluar, untuk struk
  // yang tidak pernah keluar. Di aplikasi tablet: tidak ada window.print(), tidak ada baris; kabarnya menyebut struk TIDAK tercetak.
  const TANPA_DIALOG = 'struk TIDAK tercetak. Bereskan printernya, lalu tekan Cetak lagi';
  function cetakDialog(st, nota, ket) {
    if (PK.asliAda()) { kabariGagal('Struk TIDAK tercetak: di tablet ini struk hanya keluar lewat printer tablet — periksa di "Printer tablet ini", lalu tekan Cetak lagi'); return; }
    const el = document.getElementById('cetakStruk'); if (!el) return;
    el.textContent = st.teks; el.className = 'cetak-struk k' + st.kertasMm;
    try { window.print(); } catch (e) { set({ kabar: 'Dialog cetak tidak bisa dibuka: ' + (e && e.message ? e.message : e), kabarAwas: true }); return; }
    catatStruk(nota, 'cetak', (ket ? ket + ' · ' : '') + 'dialog cetak perangkat ini · ' + st.kertasMm + ' mm');
  }
  function catatStruk(nota, cara, ket) { tulisDokumen([ST.susunStrukKeluar(nota, cara, L.waktuSekarang(S().sekarang || undefined), ket)]).catch((e) => console.error('catat struk', e)); }
  /** Aturan otomatis JS3-C sesudah nota tersimpan: cetak → dialog cetak; WA → dicoba dibuka, kalau ditahan peramban dikatakan (tombolnya tetap ada di Struk). */
  function strukOtomatis(r) {
    try {
      const baris = r.dokumen.filter((x) => x.koleksi === 'penjualan').map((x) => Object.assign({ oleh: opsi.pemegang ? opsi.pemegang() : '' }, x.data));
      const nota = ST.notaDariBaris(baris); const atur = ST.stAtur(); const o = ST.putusOto(atur, nota); let teks = '';
      if (o.cetak) { setTimeout(() => cetak(nota, atur, null, 'otomatis: ' + o.teks), 900); teks += ' · struk dicetak otomatis'; }
      if (o.wa) { const st = ST.susunStruk(nota, atur, { kini: hariIniIso(S().sekarang) }); const w = bukaWa(st.wa); if (w) { catatStruk(nota, 'wa', 'otomatis: ' + o.teks); teks += ' · WhatsApp dibuka otomatis'; } else teks += ' · WhatsApp otomatis DITAHAN peramban — ketuk Struk › Kirim WhatsApp'; }
      return teks;
    } catch (e) { console.error('struk otomatis', e); return ''; }
  }
  // putaran 25: tarik balik rincian — satu kiriman yang diperiksa hasilnya; rincian besar dari bulan lalu dikirim BERTAHAP (karcis asli dipulihkan paling akhir)
  async function kirimUrung(r, tambah) {
    set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
    try {
      const h = r.kelompok ? await tulisBertahap('Tarik balik rincian karcis', r.kelompok) : await tulisDokumen(r.dokumen, r.hapus, { jejakHapus: 'kantong rincian yang ditarik balik' });
      if (h && h.gagal) return set({ kabar: 'DITOLAK, rincian tidak (seluruhnya) ditarik balik: ' + h.pesan, kabarAwas: true });
      set(Object.assign({}, r.patch, tambah || {}, { kabar: kabarKiriman(h, r.patch.kabar + (h && h.potongan > 1 ? ' (dikirim ' + h.potongan + ' tahap)' : '')) }));
    } catch (e) { set({ kabar: 'GAGAL menarik balik: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
  }
  async function tulisUmum(r) {
    if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true });
    if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
    try {
      const h = await tulisDokumen(r.dokumen || [], r.hapus);
      if (h && h.gagal) return set({ kabar: 'DITOLAK: ' + h.pesan, kabarAwas: true });
      set(Object.assign({}, r.patch, { kabar: kabarKiriman(h, r.patch.kabar) }));
    } catch (e) { set({ kabar: 'GAGAL menulis: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
  }
  // putaran 27: setelan (arsip / hapus nama) — sama dengan tulisUmum, tapi memberi tahu berhasil-tidaknya
  async function tulisSetelan(r) {
    if (r.tolak) { set({ kabar: r.tolak, kabarAwas: true }); return false; }
    if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
    try {
      const h = await tulisDokumen(r.dokumen || [], r.hapus);
      if (h && h.gagal) { set({ kabar: 'DITOLAK: ' + h.pesan, kabarAwas: true }); return false; }
      set(Object.assign({}, r.patch, { kabar: kabarKiriman(h, r.patch.kabar) })); return true;
    } catch (e) { set({ kabar: 'GAGAL menulis: ' + (e && e.message ? e.message : e), kabarAwas: true }); return false; }
  }
  // barang masuk keranjang → tetes emas terbang dari tombol yang diketuk ke bilah keranjang, bilahnya memegas
  // paket 9 Des (owner 9 Des 2026): liter BONUS baris karung diberi kantong toko → adegan serok yang sama dengan literan (serok dari karung terbuka → kantong →
  // ikat); adegan.js sendiri diam bila saklar Animasi mati / "kurangi gerakan" / tab tersembunyi. Tanpa kantong toko = tanpa adegan (bonusnya dituang ke wadah pembeli).
  function gerakKantongBonus(patch, id) {
    const b = patch && patch.keranjang ? patch.keranjang.find((x) => x.id === id) : null; const t = b && b.trx;
    const jenis = t && t.jenis === 'karung' ? (t.kemasanLiteran || (t.kantongPilih && t.kantongPilih.dijual ? t.kantongPilih.jenis : '')) : '';
    if (!jenis) return;
    const kg = Number(t.bonusKg) || 0; adeganSerok({ nama: t.label, jumlahTeks: '+' + DESIMAL(t.bonusLiter) + ' L bonus', dariKarung: true, kemasanLiteran: jenis, serokan: kg <= 2 ? 1 : kg <= 6 ? 2 : 3 });
  }
  function masukDenganGerak(patch, el) {
    const dari = el ? tengah(el) : null; const masuk = patch.keranjang && patch.keranjang.length > S().keranjang.length;
    const baris = masuk ? patch.keranjang[patch.keranjang.length - 1].trx : null;
    set(patch);
    if (!masuk) return;
    // ADEGAN (owner 19 Sep): literan/repack = serok → kantong → ikat; kemasan = masuk keranjang belanja; karung cukup saat nota dicatat
    let lamaAdegan = 0;
    if (baris.jenis === 'literan' || baris.jenis === 'repacking') {
      const kg = baris.totalKg || 0; const serokan = kg <= 2 ? 1 : kg <= 6 ? 2 : 3;   // serok ±1,8 kg — digambar paling banyak tiga kali
      if (adeganSerok({ nama: baris.label, jumlahTeks: DESIMAL(baris.jumlah) + ' ' + baris.satuan, dariKarung: baris.jenis === 'repacking' || L.aturWadah().daftar.indexOf(baris.merkSumber) < 0, kemasanLiteran: baris.kemasanLiteran || (baris.jenis === 'repacking' ? 'kantong' : null), serokan })) lamaAdegan = serokan * 820 + 700;
    } else if (baris.jenis === 'karung') {
      // owner 22 Sep: karung utuh → dipanggul ke pundak; setengah karung (0,5 = 25 kg dari karung 50 kg) → dituang ke karung bekas lalu dijahit
      const j = baris.jumlah || 0; const berat = baris.beratKarungAcuan || 50;
      if (j % 1) { if (adeganTuangJahit({ nama: baris.merkSumber, berat: String(berat), kg: DESIMAL(Math.round((j % 1) * berat * 10) / 10) })) lamaAdegan = 3400; }
      else if (adeganPanggul({ nama: baris.merkSumber, jenis: 'karung', berat: String(berat), jumlahTeks: DESIMAL(j) + ' karung ' + berat + ' kg' })) lamaAdegan = 1700;
    } else if (baris.jenis === 'wadah') {
      if (adeganKemasanMasuk({ nama: baris.label, ukuran: '', jumlahTeks: DESIMAL(baris.jumlah) + ' lembar' })) lamaAdegan = 900;
    } else if (baris.jenis === 'kemasan') {
      const uk = Number(baris.ukuranKemasan) || 0; const ukT = String(baris.ukuranKemasan).replace('.', ',');
      if (uk >= 10) { if (adeganPanggul({ nama: baris.namaProduk, jenis: 'kemasan', ukuran: ukT, jumlahTeks: DESIMAL(baris.jumlah) + ' kemasan ' + ukT + ' kg' + (baris.bonusUnit ? ' + bonus' : '') })) lamaAdegan = 1700; }
      else if (adeganKemasanMasuk({ nama: baris.label, ukuran: ukT, jumlahTeks: DESIMAL(baris.jumlah) + ' kemasan' + (baris.bonusUnit ? ' + bonus' : '') })) lamaAdegan = 900;
    }
    // tetes berangkat dari panggung (kini bisa di kolom keranjang, bukan selalu tengah layar)
    const dariPanggung = () => { const pk = document.querySelector('#panggung.main .panggung-kartu'); const pr = pk && pk.getBoundingClientRect(); return pr && pr.width ? { x: pr.left + pr.width / 2, y: pr.top + pr.height / 2 } : { x: innerWidth / 2, y: 150 }; };
    const mendarat = () => { const bilah = akar.querySelector('.ringkas-keranjang'); if (dari) terbangkan(lamaAdegan ? dariPanggung() : dari, bilah); setTimeout(() => sekali(akar.querySelector('.jual-keranjang'), 'pegas', 520), 420); };
    setTimeout(() => requestAnimationFrame(mendarat), lamaAdegan);
  }
  // ---- PENUTUP OMZET (owner 29 Sep 2026: "animasi jual … bagian penutupan itu animasi setelah transaksi omzet bertambah") ----
  // Selama adegan terima uang & serah terima berjalan, kartu Hari ini memegang angka SEBELUM nota ini (_tahanHari). Di ujung serah terima
  // barangnya jadi KOIN emas yang meletup dari panggung dan terbang melengkung ke angka omzet; saat mendarat: angka dilepas → bergulir naik,
  // cincin cahaya memancar dari kartu, kilau menyapu angkanya, "+Rp…" melayang, dan baris nota barunya masuk dengan sorot hangat.
  // HP (kartu Hari ini di luar layar): koin terbang ke pil omzet di atas layar, angka di pil itu yang bergulir.
  // Nota dibatalkan di tengah cerita → omzet tidak bertambah → tidak ada perayaan (angka dilepas apa adanya).
  let _tahanHari = null, _tokenPenutup = 0, _barisBaru = new Set(), _jamBarisBaru = null;
  let _aktifKeranjang = null, _nBarisKeranjang = 0;   // gulir daftar keranjang ke baris baru (putaran 37)
  function jalurLengkung(asal, tujuan, n) {
    const kx = (asal.x + tujuan.x) / 2, ky = Math.min(asal.y, tujuan.y) - Math.max(80, Math.abs(tujuan.x - asal.x) * 0.28);
    const out = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; out.push({ x: u * u * asal.x + 2 * u * t * kx + t * t * tujuan.x, y: u * u * asal.y + 2 * u * t * ky + t * t * tujuan.y }); }
    return out;
  }
  function penutupOmzet(token) {
    const tahan = _tahanHari;
    if (!tahan || tahan.token !== token) return;   // nota lain dicatat sesudahnya: ia yang melepas & merayakan jumlah gabungannya
    const lepas = () => {
      _tahanHari = null;
      const lama = new Set(((tahan && tahan.hari.terakhir) || []).map((r) => String(r.id)));
      _barisBaru = new Set(L.hariIni(S()).terakhir.map((r) => String(r.id)).filter((id) => !lama.has(id)));
      clearTimeout(_jamBarisBaru); _jamBarisBaru = setTimeout(() => { _barisBaru = new Set(); }, 2600);
      gambar(); gulirkan(akar, RP);
    };
    const naikSungguh = L.hariIni(S()).omzet - tahan.hari.omzet;
    if (terkunci()) { _tahanHari = null; return; }   // sudah Keluar: tidak ada yang digambar (tirai 23c)
    if (document.hidden || !(naikSungguh > 0) || typeof Element.prototype.animate !== 'function') { lepas(); if (naikSungguh > 0) rayakanOmzet(naikSungguh); return; }
    const angka = akar.querySelector('.jual-samping .kartu.hari .angka-omzet'); const r = angka && !akar.hidden ? angka.getBoundingClientRect() : null;
    const adaLembar = !!(S().lembar && S().lembar !== 'keranjang');   // Mac: lembar menutupi kartu Hari ini → koin ke pil di atas layar
    const terlihat = !!r && r.width > 0 && r.top >= 0 && r.bottom <= innerHeight - 90 && !adaLembar;
    const pk = document.querySelector('#panggung .panggung-kartu'); const pr = pk ? pk.getBoundingClientRect() : null;
    const asal = pr && pr.width ? { x: pr.left + pr.width / 2, y: pr.top + pr.height * 0.42 } : { x: innerWidth / 2, y: 150 };
    let tujuan, pil = null;
    if (terlihat) tujuan = { x: r.left + Math.min(r.width, 150) / 2, y: r.top + r.height / 2 };
    else {
      pil = document.getElementById('omzetPil');
      if (!pil) { pil = document.createElement('div'); pil.id = 'omzetPil'; pil.className = 'omzet-pil'; pil.setAttribute('role', 'status'); document.body.appendChild(pil); }
      pil.innerHTML = '<span class="label">Omzet hari ini</span><span class="serif n" data-gulir="' + tahan.hari.omzet + '">' + RP(tahan.hari.omzet) + '</span><b class="plus">+' + RP(naikSungguh) + '</b>';
      gulirkan(pil, RP); pil.classList.remove('tampil', 'mendarat'); void pil.offsetWidth; pil.classList.add('tampil');
      const tr = pil.getBoundingClientRect(); tujuan = { x: tr.left + tr.width / 2, y: tr.top + tr.height / 2 };
    }
    let koin = document.getElementById('koinOmzet');
    if (!koin) { koin = document.createElement('div'); koin.id = 'koinOmzet'; koin.className = 'koin-omzet'; koin.setAttribute('aria-hidden', 'true'); koin.innerHTML = '<span class="serif">Rp</span>'; document.body.appendChild(koin); }
    koin.style.left = asal.x + 'px'; koin.style.top = asal.y + 'px';
    const jalur = jalurLengkung(asal, tujuan, 10); const dx = (p) => p.x - asal.x, dy = (p) => p.y - asal.y;
    const bingkai = [{ transform: 'translate(-50%, -50%) scale(0.2)', opacity: 0, offset: 0 }, { transform: 'translate(-50%, -50%) translateY(-10px) scale(1.18)', opacity: 1, offset: 0.16 }]
      .concat(jalur.slice(1).map((p, i) => ({ transform: 'translate(-50%, -50%) translate(' + dx(p).toFixed(1) + 'px, ' + dy(p).toFixed(1) + 'px) scale(' + (1 - 0.5 * (i + 1) / 10).toFixed(2) + ')', opacity: 1, offset: 0.24 + 0.72 * (i + 1) / 10 })))
      .concat([{ transform: 'translate(-50%, -50%) translate(' + dx(tujuan).toFixed(1) + 'px, ' + dy(tujuan).toFixed(1) + 'px) scale(0.2)', opacity: 0, offset: 1 }]);
    koin.classList.add('terbang');
    const anim = koin.animate(bingkai, { duration: 1150, easing: 'cubic-bezier(.4,0,.2,1)', fill: 'forwards' });
    let selesai = false;
    const mendarat = () => {
      if (selesai) return; selesai = true; koin.classList.remove('terbang'); try { anim.cancel(); } catch (e) { /* abaikan */ }
      if (terkunci()) { _tahanHari = null; if (pil) { pil.classList.remove('tampil', 'mendarat'); pil.innerHTML = ''; } return; }
      if (!_tahanHari || _tahanHari.token !== token) { if (pil) pil.classList.remove('tampil', 'mendarat'); return; }   // nota berikutnya mengambil alih
      lepas();
      // dihitung ULANG saat mendarat (tinjauan 29 Sep): nota dibatalkan selagi koin terbang → omzet tidak bertambah → tidak ada "+Rp"
      const naik = L.hariIni(S()).omzet - tahan.hari.omzet;
      if (pil) {
        if (!(naik > 0)) { pil.classList.remove('tampil', 'mendarat'); pil.innerHTML = ''; return; }
        const n = pil.querySelector('.n'); const plus = pil.querySelector('.plus'); if (plus) plus.textContent = '+' + RP(naik);
        n.setAttribute('data-gulir', String(L.hariIni(S()).omzet)); gulirkan(pil, RP, 900); pil.classList.add('mendarat');
        setTimeout(() => { pil.classList.remove('tampil', 'mendarat'); pil.innerHTML = ''; }, 2600); return;
      }
      if (!(naik > 0)) return;
      // cincin cahaya & kilau = elemen di LUAR <main> (dianimasikan Web Animations): gambar ulang berikutnya — mis. saat server mengakui
      // nota, biasanya < 1 dtk — tidak bisa mencabutnya di tengah jalan seperti kelas yang dipasang ke kartu
      const kartu = akar.querySelector('.jual-samping .kartu.hari'); const kr = kartu && kartu.getBoundingClientRect(); const ar = akar.querySelector('.jual-samping .kartu.hari .angka-omzet');
      const kotak = (id, kelas, rr) => { let e = document.getElementById(id); if (!e) { e = document.createElement('div'); e.id = id; e.className = kelas; e.setAttribute('aria-hidden', 'true'); document.body.appendChild(e); }
        e.style.left = rr.left + 'px'; e.style.top = rr.top + 'px'; e.style.width = rr.width + 'px'; e.style.height = rr.height + 'px'; return e; };
      if (kr && kr.width) kotak('cincinOmzet', 'cincin-omzet', kr).animate([{ opacity: 0.95, transform: 'scale(1)' }, { opacity: 0, transform: 'scale(1.07)' }], { duration: 950, easing: 'cubic-bezier(.2,.8,.2,1)' });
      const nr = ar && ar.getBoundingClientRect(); if (nr && nr.width) { const k = kotak('kilauOmzet', 'kilau-omzet', { left: nr.left - 6, top: nr.top - 2, width: Math.min(nr.width, 220) + 12, height: nr.height + 4 });
        k.firstChild || k.appendChild(document.createElement('i')); k.firstChild.animate([{ transform: 'translateX(-110%)', opacity: 0 }, { opacity: 1, offset: 0.3 }, { transform: 'translateX(110%)', opacity: 0 }], { duration: 1100, easing: 'cubic-bezier(.3,.6,.2,1)' }); }
      rayakanOmzet(naik);
    };
    anim.onfinish = mendarat; setTimeout(mendarat, 1400);   // penjaga: tab disembunyikan di tengah terbang → angka tetap dilepas
  }
  // Nota tercatat → "+Rp…" naik di kartu Hari ini dan angka omzetnya bergulir naik sebesar itu (owner 23 Sep). Di HP kartu Hari ini ada di bawah
  // rak (sering di luar layar) → ditambah pita kecil di atas yang menyebut omzet barunya.
  function rayakanOmzet(tambah) {
    if (!(tambah > 0) || document.hidden) return;
    // elemen di luar <main> yang dimorf, supaya tidak ikut dibangun ulang saat layar digambar lagi (pola #tetesGerak)
    const kartu = akar.querySelector('.jual-samping .kartu.hari'); const r = kartu ? kartu.getBoundingClientRect() : null; const terlihat = !!r && r.top >= 0 && r.top < innerHeight - 80;
    if (terlihat) { let c = document.getElementById('omzetNaik'); if (!c) { c = document.createElement('div'); c.id = 'omzetNaik'; c.className = 'omzet-naik'; document.body.appendChild(c); }
      c.style.left = Math.round(r.right - 14) + 'px'; c.style.top = Math.round(r.top + 10) + 'px'; c.textContent = '+' + RP(tambah); sekali(c, 'tampil', 1500); }
    else { let t = document.getElementById('omzetToast'); if (!t) { t = document.createElement('div'); t.id = 'omzetToast'; t.className = 'omzet-toast'; document.body.appendChild(t); } t.innerHTML = '<b>+' + RP(tambah) + '</b> · omzet hari ini ' + RP(L.hariIni(S()).omzet); sekali(t, 'tampil', 2400); }
  }
  // Kendaraan pembeli menurut isi keranjang (aturan owner 22 Sep): karung > 3 → mobil, selain itu motor; kemasan ≥ 10 kg sama seperti karung;
  // kemasan 5 kg: > 20 mobil, > 1 motor; literan > 10 L motor; repack > 10 kg motor. Satu saja yang minta mobil → mobil. Tidak ada → serah terima biasa.
  function kendaraanUntuk(keranjang) {
    // dijumlah per nota (bukan per baris): 2 karung + 2 karung = 4 karung → mobil
    const j = { karung: 0, besar: 0, kecil: 0, liter: 0, kg: 0 };
    keranjang.forEach((b) => { const t = b.trx;
      if (t.jenis === 'karung') j.karung += t.jumlahKarung || 0;
      else if (t.jenis === 'kemasan') { if ((Number(t.ukuranKemasan) || 0) >= 10) j.besar += t.jumlahUnit || 0; else j.kecil += t.jumlahUnit || 0; }
      else if (t.jenis === 'literan') j.liter += t.jumlahLiter || 0;
      else if (t.jenis === 'repacking') j.kg += t.totalKg || 0; });
    if (j.karung > 3 || j.besar > 3 || j.kecil > 20) return 'mobil';
    if (j.karung > 0 || j.besar > 0 || j.kecil > 1 || j.liter > 10 || j.kg > 10) return 'motor';
    return null;
  }
  // nota dicatat (owner 23 Sep) → SELALU dimulai adegan TERIMA UANG (BON = kertas bon), lalu disusul adegan barang menurut barang TERBESAR nilainya:
  // diangkut motor/mobil bila muatannya besar, selain itu serah terima (kantong kertas / kemasan)
  function adeganNota(nota, keranjang, uangDiterima) {
    if (TJ.aktif()) return 0;   // layar toko: halaman "Kasih kembalian" langsung tampil, tidak ditutup panggung adegan
    const utama = keranjang.slice().sort((a, b) => (b.trx.nilaiBarangPengganti || b.trx.hargaTotal || 0) - (a.trx.nilaiBarangPengganti || a.trx.hargaTotal || 0))[0]; if (!utama) return;
    const t = utama.trx; const cara = nota.cara; const kembali = cara === 'Tunai' && uangDiterima > nota.tagihan ? 'kembali ' + RP(uangDiterima - nota.tagihan) : nota.bayarSebagian ? 'sisa jadi bon' : '';
    // SL-7: bayar sebagian lewat QRIS / Transfer (sisa pesanan ber-uang muka) digambar dengan alat bayar aslinya, bukan uang tunai
    const uang = { cara: nota.bayarSebagian ? (nota.caraAsli === 'QRIS' || nota.caraAsli === 'Transfer' ? nota.caraAsli : 'Tunai') : cara, jumlahRp: RP(nota.bayarSebagian || nota.tagihan), ket: kembali };
    const kend = kendaraanUntuk(keranjang);
    const banyakTeks = (t.jenis === 'karung' ? DESIMAL(t.jumlah) + ' karung ' + (t.merkSumber || '') : t.jenis === 'kemasan' ? DESIMAL(t.jumlahUnit) + ' kemasan ' + String(t.ukuranKemasan).replace('.', ',') + ' kg' : DESIMAL(t.jumlah) + ' ' + (t.satuan || '') + ' ' + (t.merkSumber || t.namaProduk || '')) + (keranjang.length > 1 ? ' + ' + (keranjang.length - 1) + ' baris lain' : '');
    const barang = () => {
      if (kend) {
        const jenis = t.jenis === 'karung' ? 'karung' : t.jenis === 'kemasan' ? 'kemasan' : 'kantong';
        const banyak = t.jenis === 'karung' ? Math.ceil(t.jumlahKarung || 1) : t.jenis === 'kemasan' ? (t.jumlahUnit || 1) : Math.ceil((t.jenis === 'literan' ? (t.jumlahLiter || 0) / 10 : (t.totalKg || 0) / 10) || 1);
        return adeganMuat({ kendaraan: kend, jenis, ukuran: t.jenis === 'kemasan' ? String(t.ukuranKemasan).replace('.', ',') : String(t.beratKarungAcuan || 50), banyak, banyakTeks });
      }
      return adeganSerahTerima({ jenis: t.jenis === 'kemasan' ? 'kemasan' : 'kantong', ukuran: t.jenis === 'kemasan' ? String(t.ukuranKemasan).replace('.', ',') : '', namaTeks: banyakTeks });
    };
    const lamaBarang = kend ? 3800 : 2300;   // = lama adeganMuat / adeganSerahTerima (adegan.js)
    // owner 19 Des 2026: tukar yang penggantinya lebih murah — TOKO yang mengembalikan uang; adegan "uang diterima" (masuk laci) dilewati, bukan "diterima −Rp…"
    const lamaUang = nota.tagihan < 0 ? 0 : adeganTerimaUang(uang);
    if (lamaUang) { setTimeout(barang, lamaUang + 200); return lamaUang + 200 + lamaBarang; }
    return barang() ? lamaBarang : 0;
  }
  async function tulisPesanan(r) {
    if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true });
    if (r.dokumen && r.dokumen.length) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
    try {
      const h = await tulisDokumen(r.dokumen);
      if (h && h.gagal) return set({ kabar: 'DITOLAK: ' + h.pesan, kabarAwas: true });
      set(Object.assign({}, r.patch, { kabar: kabarKiriman(h, r.patch.kabar) }));
    } catch (e) { set({ kabar: 'GAGAL menulis pesanan: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
  }
  // panel isi ulang wadah (takar demi takar) — penangan bersama dengan layar Stok
  async function tulisWadah(r) {
    if (r.tolak) { set({ kabar: r.tolak, kabarAwas: true }); return false; }
    if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
    // owner 7 Okt (karung bekas): kelahiran hari ini yang dicabut ikut dihapus di kiriman yang sama (r.hapus, owner) — pola tulis() layar Stok; tanpa ini kabarnya berbohong
    try { const x = await tulisDokumen(r.dokumen, r.hapus, { jejakHapus: r.jejakHapus }); if (x && x.gagal) { set({ kabar: 'DITOLAK: ' + x.pesan, kabarAwas: true }); return false; }
      set(Object.assign({}, r.patch, { kabar: kabarKiriman(x, r.patch.kabar) })); return true; }
    catch (e) { set({ kabar: 'GAGAL mencatat: ' + (e && e.message ? e.message : e), kabarAwas: true }); return false; }
  }
  Object.assign(aksi, aksiPanelWadah({ set, st: S, tulis: tulisWadah, keranjang: SB, waktu: () => L.waktuSekarang(S().sekarang || undefined),
    // putaran 39: "Catat barang masuk dulu" / karung wadah → ke layar Stok; lembar Jual ditutup dulu supaya tidak menutupi layar saat kembali
    bukaStok: opsi.bukaStok ? (lembar, tab, isi) => { set({ lembar: null, pilih: null, isiW: null }); opsi.bukaStok(lembar, tab, isi); } : null,
    sesudahCatat: (wadah, r) => { const hsl = r.hitung; const dulu = hsl.wadah; const kini = L.tinggiWadah(wadah, S());
      // tiga ketukan (39): keterangannya takaran & mereknya ("1 karung Kumala · 50 kg"), bukan hitungan takar 1,8 kg
      const takaran = hsl.takaran && hsl.takaran !== 'takar' ? (hsl.takaran === 'karung' ? '1 karung ' : hsl.takaran === 'setengah' ? '½ karung ' : '') + (hsl.merk || '') + ' · ' : hsl.takar + ' takar · ';
      adeganIsiUlang({ nama: wadah, keterangan: takaran + DESIMAL(hsl.kg) + ' kg' + (hsl.banding ? ' · campur ' + hsl.banding : ''), serokan: Math.ceil(hsl.takar / 8), dari: dulu, ke: kini || dulu }); } }));
  // B3 (owner 18 Nov 2026): panel Antar — penangan ketukannya ikut aksi Jual; tanda tangan (pointer) & foto (change) dipasang sekali di akar
  const AP = buatPanelAntar({ set, S, akun: () => (opsi.akun ? opsi.akun() : null), waktu: () => L.waktuSekarang(S().sekarang || undefined), bukti: opsi.bukti || null,
    tunjukNota: (id) => aksi.tunjukNota({ id }) });
  Object.assign(aksi, AP.aksi); AP.pasang(akar);
  // B4 (owner 18 Nov 2026): panel Pesanan — harga perkiraan baris = harga pembeli itu (tingkat / eceran) lewat bangunBaris yang sama dengan keranjang
  const PP = buatPanelPesanan({ set, S, akun: () => (opsi.akun ? opsi.akun() : null), waktu: () => L.waktuSekarang(S().sekarang || undefined), rak: () => rakKini(),
    hargaBaris: (chip, jumlah, nama) => { const t = L.bangunBaris(chip, jumlah, Object.assign({}, S(), { pelanggan: String(nama || '').trim(), keranjang: [] })); return t ? Number(t.hargaTotal) || 0 : 0; },
    jadiNota: (saring, hari) => L.daftarPesananJadiNota(saring, hari),
    // tinjauan B16: pendengar koleksi ditolak server (app.js statusFb.ditolak) — bagian Penawaran jujur sebelum rules v29 terbit
    ditolak: (nama) => !!(opsi.koleksiDitolak && opsi.koleksiDitolak(nama)) });
  Object.assign(aksi, PP.aksi);
  // ---- paket S2b (19 Nov 2026): TANDA KENAL — barcode kemasan → barang di rak, kartu NFC → pembeli (koleksi tandaKenal, rules v12) ----
  // Kode yang belum dikenal masuk "mode daftar" (s.tk): ketukan rak / nama pembeli BERIKUTNYA ikut dipasangkan ke kode itu, lalu jalan seperti biasa.
  // Aksi asli tidak diubah — dibungkus, supaya jalur ketuk biasa (tanpa scanner) persis seperti sebelumnya. Mode daftar gugur sendiri (tkMasihDaftar).
  const tkWaktu = () => L.waktuSekarang(S().sekarang || undefined);
  /** Mode daftar barcode: pasangkan chip ini. false = ditolak (chip bukan karung / kemasan) → ketukan itu berhenti di sini, kasir memilih lagi. */
  function tkPasangChip(c) {
    const t = S().tk; if (!t || t.mode !== 'daftar' || t.jenis !== 'barcode' || !c) return true;
    if (!TK.tkMasihDaftar(t, 'barcode', Date.now())) { set({ tk: null }); return true; }
    const r = TK.tkSusunDaftar('barcode', t.kode, TK.tkSasaranChip(c), tkWaktu());
    if (r.tolak) { set({ kabar: r.tolak, kabarAwas: true }); return false; }
    tulisUmum(r); return true;
  }
  { const chipAsal = aksi.chip; const seringAsal = aksi.sering;
    aksi.chip = (arg, el, ev) => { const c = (rakKini()[arg.jalur] || []).find((x) => x.kunci === arg.kunci && (!arg.berat || String(x.berat) === arg.berat)); if (tkPasangChip(c)) chipAsal(arg, el, ev); };
    aksi.sering = (arg, el, ev) => { const c = rakKini().sering.find((x) => x.id === arg.id); if (tkPasangChip(c)) seringAsal(arg, el, ev); };
    // kartu NFC yang menunggu pemiliknya: nama pembeli yang dipilih / diketik sesudahnya = pemilik kartu itu
    ['pilihPelanggan', 'enterPelanggan'].forEach((n) => { const asal = aksi[n]; aksi[n] = (arg, el, ev) => {
      const t = S().tk; asal(arg, el, ev);
      if (!t || t.mode !== 'daftar' || t.jenis !== 'nfc') return;
      const nama = String(S().pelanggan || '').trim();
      if (!TK.tkMasihDaftar(t, 'nfc', Date.now()) || !nama) return set({ tk: null });
      tulisUmum(TK.tkSusunDaftar('nfc', t.kode, { nama }, tkWaktu()));
    }; });
    // lembar pembeli ditutup tanpa memilih → kartu yang menunggu dilupakan (nama yang dipilih nanti bukan pemilik kartu itu)
    const tutupAsal = aksi.tutup; aksi.tutup = (arg, el, ev) => { const t = S().tk; tutupAsal(arg, el, ev); if (t && t.jenis === 'nfc') set({ tk: null }); };
    aksi.tkBatal = () => set({ tk: null });
    aksi.tkGanti = () => { const t = S().tk; if (t && t.jenis === 'barcode') set({ tk: { jenis: 'barcode', kode: t.kode, mode: 'daftar', pada: Date.now() }, lembar: null, pilih: null, kabar: '' }); };
    // ---- paket S4 (19 Nov 2026): lembar "Label & kartu" — pasangan yang BERLAKU (lihat, lepas) + label barang (kode dibuat toko, dicetak) ----
    const tkTabSah = (t) => (t === 'nfc' || t === 'label' ? t : 'barcode');
    aksi.bukaTandaKenal = () => set({ lembar: 'tandaKenal', tkTab: tkTabSah(S().tkTab), tkLepas: null, tkLabel: null, tkLabelN: 1, kabar: '' });
    aksi.tkTab = ({ tab }) => set({ tkTab: tkTabSah(tab), tkLepas: null, tkLabel: null, kabar: '' });
    aksi.tkLepasTanya = ({ jenis, kode }) => set({ tkLepas: { jenis: jenis === 'nfc' ? 'nfc' : 'barcode', kode: String(kode || '') }, tkLabel: null, kabar: '' });
    aksi.tkLepasBatal = () => set({ tkLepas: null });
    // LEPAS = catatan baru bersasaran kosong (catatan lama tidak dihapus; yang terbaru menang) — kode itu kembali "belum dikenal"
    aksi.tkLepas = () => { const t = S().tkLepas; if (!t) return; const r = TK.tkSusunLepas(ambilTandaKenal(), t.jenis, t.kode, tkWaktu()); if (r.patch) r.patch.tkLepas = null; else set({ tkLepas: null }); return tulisUmum(r); };
    aksi.tkLabelBuka = ({ kode, jalur, kunci, berat }) => set({ tkLabel: kode ? { kode: String(kode) } : { jalur, kunci, berat: berat || '' }, tkLepas: null, tkLabelN: 1, tkPilih: '', kabar: '' });
    // tanggal kemas (kemasan) / kedatangan (karung: label tanggal masuk, tanpa QR) yang dipilih di kotak cetak; '' = bawaan (adukan terbaru / label QR kasir)
    aksi.tkPilih = ({ v }) => set({ tkPilih: String(v || '') === String(S().tkPilih || '') ? '' : String(v || '') });
    // Atur label (owner): draf { umurBulan, ambangHari, kedaluwarsa, kelas: { kunci: kelas } } — kelas bawaan = saran peta HET (medium/premium) bila owner belum mengisi
    aksi.lbAturBuka = () => { if (S().lbAtur) return set({ lbAtur: null }); const A = LB.lbAtur(); const H = (() => { try { return hetAtur().peta || {}; } catch (e) { return {}; } })(); const kelas = {};
      (rakKini().kemasan || []).forEach((c) => { const k = String(c.kunci); if (A.kelas[k]) kelas[k] = A.kelas[k]; else { const p = H[c.nama] || H[String(k).split('|')[0]]; kelas[k] = p === 'medium' ? 'Medium' : p === 'premium' ? 'Premium' : ''; } });
      set({ lbAtur: { umurBulan: String(A.umurBulan), ambangHari: String(A.ambangHari), kedaluwarsa: A.kedaluwarsa, kelas }, kabar: '' }); };
    Object.assign(aksi, { lbAturKetik: (v, el) => { const a = Object.assign({}, S().lbAtur || {}); a[el.dataset.kolom] = String(v).replace(/[^0-9]/g, '').slice(0, 3); set({ lbAtur: a }); } });   // draf dijaga ISIAN_JUAL_LAIN (lbAtur)
    aksi.lbAturKelas = ({ kunci, kelas }) => { const a = Object.assign({}, S().lbAtur || {}); a.kelas = Object.assign({}, a.kelas || {}); a.kelas[kunci] = a.kelas[kunci] === kelas ? '' : kelas; set({ lbAtur: a }); };
    aksi.lbAturKedaluwarsa = () => { const a = Object.assign({}, S().lbAtur || {}); a.kedaluwarsa = !a.kedaluwarsa; set({ lbAtur: a }); };
    // JLC-8: lewat tulisUmum seperti simpan setelan lain — tolak, "Sedang menyimpan…", DITOLAK / GAGAL, dan kabarKiriman (tanpa sinyal = "menunggu server", bukan "disimpan")
    aksi.lbAturSimpan = () => { const a = S().lbAtur; if (!a) return; return tulisUmum(LB.susunAturLabel(a, tkWaktu())); };
    aksi.tkLabelN = ({ n }) => set({ tkLabelN: TK.tkJumlahLabel(n) || 1 });
    aksi.tkLabelBatal = () => set({ tkLabel: null });
    aksi.tkLabelCetak = async () => {
      const st = S(); const t = st.tkLabel; if (!t) return;
      const n = TK.tkJumlahLabel(st.tkLabelN); if (!n) return set({ kabar: 'Jumlah label harus 1 sampai ' + TK.TK_LABEL_MAKS + ' lembar', kabarAwas: true });
      // printer diperiksa DULU: tanpa printer (HP owner) kode label tidak dibuat — kode tanpa label di kemasan cuma mengotori daftar
      if (await PR.jalurCetak() === 'dialog') return set({ kabar: 'Tidak ada printer di perangkat ini — label dicetak dari tablet kasir', kabarAwas: true });
      // owner 26 Nov 2026 (A78): karung + kedatangan dipilih = label TANGGAL MASUK tumpukan (tanpa QR, tanpa kode baru)
      if (!t.kode && t.jalur === 'karung' && st.tkPilih) { const KD = LB.lbKedatanganMerek(String(t.kunci), 8, Number(t.berat) || 0).find((x) => x.id === st.tkPilih); if (!KD) return set({ kabar: 'Kedatangan itu tidak ditemukan lagi', kabarAwas: true });
        const r0 = await lbpCetak(LB.lbIsiTumpukan(String(t.kunci), KD.tanggal, KD.baris), n, false); if (r0.peringatan) lampu('lampuKertas'); if (r0.gagal) lampu('lampuGagal');
        return set({ tkLabel: null, tkPilih: '', kabar: r0.kabar + ' · label tanggal masuk ' + tanggalPendek(KD.tanggal), kabarAwas: r0.kabarAwas }); }
      let kode = ''; let sasaran = null; let dokumen = [];
      if (t.kode) {
        const d = TK.tkCari(ambilTandaKenal(), 'barcode', t.kode); if (!d) return set({ tkLabel: null, kabar: 'Barcode ini sudah tidak terpasang ke barang', kabarAwas: true });
        kode = String(d.kode); sasaran = d.sasaran;
      } else {
        const c = (rakKini()[t.jalur] || []).find((x) => String(x.kunci) === String(t.kunci) && (!t.berat || String(x.berat) === String(t.berat)));
        const r = TK.tkSiapkanLabel(ambilTandaKenal(), c, tkWaktu(), Math.random); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true });
        kode = r.kode; sasaran = r.sasaran; dokumen = r.dokumen;
      }
      // kode baru DICATAT dulu, baru dicetak: label yang kodenya tidak tercatat tidak akan pernah dikenali scanner
      if (dokumen.length) {
        try { const hsl = await tulisDokumen(dokumen); if (hsl && hsl.gagal) return set({ kabar: 'DITOLAK, kode label tidak tercatat: ' + hsl.pesan, kabarAwas: true }); }
        catch (e) { return set({ kabar: 'GAGAL mencatat kode label: ' + (e && e.message ? e.message : e), kabarAwas: true }); }
      }
      try {
        // owner 26 Nov 2026 (A49): kemasan = label LENGKAP (tanggal kemas = pilihan di kotak cetak, bawaan adukan terbaru); karung = label QR kasir seperti dulu
        const isiL = sasaran.jalur === 'kemasan' ? (() => { const P = LB.lbPilihanKemas(String(sasaran.kunci), S().sekarang || undefined); const tg = st.tkPilih || (P[0] ? P[0].tanggal : '');
          return LB.lbIsiKemasan(sasaran, kode, { tanggal: tg }, LB.lbAtur(), LB.lbKop(), TK.tkIsiLabel(sasaran, kode).teksKode); })() : TK.tkIsiLabel(sasaran, kode);
        const r = await PR.cetakLabel(isiL, n);
        if (r.peringatan) lampu('lampuKertas');
        set({ tkLabel: null, kabarAwas: false, kabar: n + ' label ' + sasaran.nama + ' dikirim ke printer' + (r.tanpaKabar ? ' — printer tidak mengabari hasil perintah label, lihat kertasnya' : '') + (r.peringatan ? ' · ' + r.peringatan : '') });
      } catch (e) {
        // cetakan lain belum dikabari printer: labelnya belum dikirim sama sekali — bukan kegagalan printer
        if (PK.masihMencetak(e)) return set({ kabar: PK.KALIMAT_MASIH_MENCETAK + (dokumen.length ? ' — kodenya sudah tercatat, tinggal tekan Cetak label lagi sesudah itu' : ''), kabarAwas: true });
        lampu('lampuGagal');
        // printer diam sesudah data dikirim: belum tentu "tidak tercetak" — lihat kertasnya dulu
        if (PK.hasilTakDiketahui(e)) return set({ kabar: PK.KALIMAT_TAK_DIKABARI + (dokumen.length ? ' — kodenya sudah tercatat, tinggal tekan Cetak label lagi' : ''), kabarAwas: true });
        set({ kabar: 'Label tidak tercetak: ' + (e && e.message ? e.message : e) + (dokumen.length ? ' — kodenya sudah tercatat, tinggal tekan Cetak label lagi' : ''), kabarAwas: true });
      }
    };
  }
  // owner 23–24 Des 2026: LAYAR JUALAN TABLET. Saklar & akunnya diputus app.js (opsi.layarToko); mati / layar sempit / HP owner = tampilan di bawah ini, tidak berubah.
  const TJ = buatTokoJualan({ akar, S, set, SBN, akun: () => (opsi.akun ? opsi.akun() : null), aksi, opsi, nyala: () => !!(opsi.layarToko && opsi.layarToko()), rak: (tunda) => rakKini(tunda), lampu: (n) => lampu(n), cetak: (kunci) => cetak(ST.notaDari(kunci), ST.stAtur()) });
  Object.assign(aksi, TJ.aksi);
  delegasi(akar, aksi);

  let _rak = null, _rakUntuk = '', _rakDasar = '', _lembarSebelum = null, _ingatRak = {};
  // owner 3 Okt ("freeze sebentar ketika catat nota"): menyusun rak ±180 ms di Mac (±0,5 detik di iPad/HP) dan dulu diulang tiap koleksi berubah —
  // sesudah catat nota itu terjadi beberapa kali (penjualan, jejak, denyut, …) tepat saat adegan mau mulai. Kini:
  //  · koleksi yang tidak pernah mengubah rak (jejak, denyut, uang, upah, pajak, struk, dokumen …) tidak membuat rak basi — layar tetap digambar ulang;
  //  · selama nota dicatat sampai adegannya selesai, rak terakhir dipakai (angkanya sama: barang yang keluar dari keranjang = barang yang terjual),
  //    lalu disusun ulang sesudahnya. simpanNota tetap memeriksa stok dari mesin, jadi keamanannya tidak berkurang.
  const BUKAN_RAK = new Set(['logAktivitas', 'perangkatStatus', 'strukKeluar', 'dokumenCetak', 'cadanganCatatan', 'pengingat', 'permintaanAkses', 'aksesAkun',
    'slipUpah', 'absenKaryawan', 'pajakOmzetLuar', 'pajakSetoran', 'hargaPasar', 'pesananPemasok', 'setoranKas', 'amplopLaba', 'modalOwner', 'utangOwnerMutasi',
    'utangPemasokMutasi', 'pindahUang', 'biayaBulanan', 'pengeluaranHarian', 'kasbonMutasi', 'tagihPelanggan']);
  let _rakBasi = false, _rakTahanSampai = 0, _jamRak = null;
  let _mencatat = false;
  const sebingkai = () => new Promise((r) => { if (document.hidden || typeof requestAnimationFrame !== 'function') { setTimeout(r, 0); return; } requestAnimationFrame(() => setTimeout(r, 0)); });
  const tahanRak = (ms) => { if (_rak) _rakTahanSampai = Date.now() + ms; };
  const lepasRak = (ms) => { clearTimeout(_jamRak); _jamRak = setTimeout(() => { _rakTahanSampai = 0; nanti(gambarGulir); }, Math.max(0, ms)); };
  let _rakSusulan = false, _rakPaksa = false;
  function rakKini(bolehTunda) {
    const s = S(); L.sinkronKeranjang(s);
    // rak bergantung pada ISI keranjang (jumlah + bonus), bukan cuma banyaknya baris — +1 unit atau bonus mengubah sisa chip
    const dasar = (s.tukar ? 'tk' : '') + (s.karcis ? 'kc' + s.karcis.id : '') + s.pelanggan;
    // paket 8 Des: + bonus liter / karung & kantong literan pilihan (memegang buku kantong) ikut tanda
    const tanda = dasar + '|' + s.keranjang.map((b) => b.trx.jenis + ':' + b.trx.jumlah + ':' + (b.trx.bonusUnit || 0) + ':' + (b.trx.kemasanRepack || '') + (b.trx.jumlahKemasanRepackDipakai || '') + (b.trx.bonusLiter || b.trx.bonusKarung ? ':b' + (b.trx.bonusLiter || 0) + '/' + (b.trx.bonusKarung || 0) : '') + (b.trx.kantongDipilih ? ':k' + b.trx.kemasanLiteran + (b.trx.jumlahKemasanLiteranDipakai || 0) : '')).join(',') + '|' + s.antrean.length + '|' + versiIsi();   // mulus Android paket 3: versi isi TANPA denyut & jejak (dulu versi semua kabar → tiap denyut rak disusun penuh)
    if (_rak && Date.now() < _rakTahanSampai) return _rak;
    // owner 3 Okt (patah-patah tiap tambah barang): yang berubah CUMA isi keranjang → layar digambar dulu dengan rak lama (keranjang & lembar langsung
    // bereaksi), rak disusun ulang di bingkai berikutnya. Aksi (ketuk chip, Sering, ulangi) memanggil rakKini() tanpa tunda → selalu rak segar.
    if (bolehTunda && !_rakPaksa && _rak && !_rakBasi && _rakUntuk !== tanda && typeof requestAnimationFrame === 'function' && !document.hidden) {   // ada bingkai yang bisa digambar dulu
      if (!_rakSusulan) { _rakSusulan = true; sebingkai().then(() => { _rakSusulan = false; _rakPaksa = true; nanti(gambarGulir); }); }
      return _rak;
    }
    // owner 3 Okt ("layar jual lebih smooth"): yang berubah cuma isi keranjang / struk parkir → rak disusun LANJUTAN dari rak sebelumnya — chip yang
    // sisanya tidak tersentuh dipakai ulang, hanya yang terpengaruh dihitung ulang (L.susunRakLanjut; hasilnya sama persis dengan susun penuh, data toko
    // berubah → di sana pun susun penuh). Data toko basi, pelanggan, karcis, atau tukar berubah → susun penuh seperti dulu.
    if (!_rak || _rakBasi || _rakUntuk !== tanda) {
      _rak = _rak && !_rakBasi && _rakDasar === dasar ? L.susunRakLanjut(s, _rak) : L.susunRak(s);
      _rakUntuk = tanda; _rakDasar = dasar; _ingatRak = {}; _rakBasi = false; }
    _rakPaksa = false;
    return _rak;
  }
  // audit 39b no. 29: komposisi turunan, selisih & cek wadah di rak Literan dihitung SEKALI per susunan rak (data & isi keranjang sama → hasilnya sama),
  // bukan tiap ketukan (8 wadah aktif = ±45 ms per ketukan di data toko 1 Okt; gambar() selebihnya ±2 ms). Rak disusun ulang → ingatan ini ikut kosong.
  const ingatRak = (kunci, f) => (kunci in _ingatRak ? _ingatRak[kunci] : (_ingatRak[kunci] = f()));
  const cekWadahRak = (s) => ingatRak('cek|' + tanggalTutupAktif(s.sekarang || new Date()), () => WB.wbCekHari(tanggalTutupAktif(s.sekarang || new Date())));   // 39b no. 1: tanggal tutup

  // owner 29 Sep (lag): Jual dulu SELALU digambar ulang walau layarnya tersembunyi — tiap koleksi yang datang = rak disusun ulang ±50 ms.
  // Kini sama dengan tujuh layar lain: tersembunyi → cukup ditandai kotor, digambar saat dibuka lagi.
  let _tampil = true, _kotor = false;
  function gambar() {
    if (terkunci()) return;   // putaran 23c: belum masuk / belum disetujui → tidak ada yang digambar
    if (!_tampil) { _kotor = true; return; }
    const s = S(); const toko = TJ.aktif(); document.body.classList.toggle('toko-nyala', toko);
    if (toko) { document.body.classList.remove('ada-lembar', 'keranjang-terbuka'); _lembarSebelum = null; pasang(akar, TJ.gambar()); return; }
    const rak = rakKini(true);
    const t = L.hitungTagihan(s);
    const hari = _tahanHari && Date.now() < _tahanHari.sampai ? _tahanHari.hari : L.hariIni(s);   // penutup omzet: angka lama sampai koin mendarat
    const sumber = sumberData();
    const info = L.infoPelanggan(s.pelanggan);
    const nPesanan = L.daftarPesanan('').length;
    const psIkat = s.pesananId ? L.ambilPesananDoc(s.pesananId) : null;
    // lembar hanya "naik" saat pertama dibuka — tiap ketukan menggambar ulang, jangan mengulang animasinya
    const muncul = s.lembar !== _lembarSebelum ? 'muncul' : ''; _lembarSebelum = s.lembar;
    const adaUrung = !!(s.notaTerakhir && Date.now() - s.notaTerakhir.pada < L.BATAS_URUNGKAN_DETIK * 1000);
    const KCn = KC.daftarKarcis(s.sekarang || new Date()); const KH = KC.hitungKarcis(s);   // PUTARAN 20
    const TB = L.notaTembusBelumCocok();   // putaran 31b
    const KDH = KC.karcisDaruratHari(s.sekarang || new Date());   // PUTARAN 25b: catatan kasir darurat hari ini (batalkan yang salah ketik)
    // owner 7 Okt (JS2-C): owner — permintaan nego yang menunggu; yang meminta — persetujuan owner yang siap dipakai di baris keranjangnya
    const NGM = bukanOwner(opsi.akun ? opsi.akun() : null) ? 0 : NG.ngMenunggu().length; const NGS = L.setujuSiap(SBN());
    // owner 10 Des 2026: sisa jatah karung bekas gratis hari ini (seluruh toko) di tombol "berikan gratis" — staf saja (owner tidak dibatasi);
    // kalimat & warna pilnya (sisa, lewat jatah, habis) dari L.pilGratis
    const JG = s.keranjang.some((b) => b.trx.wadahGratis || L.bisaKarungGratis(b.trx)) ? L.jatahKarungGratis(SBN(), null) : null;
    document.body.classList.toggle('ada-lembar', !!s.lembar && s.lembar !== 'keranjang');
    document.body.classList.toggle('keranjang-terbuka', s.lembar === 'keranjang');
    pasang(akar, h`
      <input type="hidden" id="jualKarungBerat" value="${s.satuanKarung}">
      <div class="latar-bola"><div class="bola emas"></div><div class="bola platina"></div><div class="bola sampanye"></div></div>
      <header class="kepala-jual">
        <div><div class="serif" style="font-size: 26px;">Jual</div><div class="ket">${tanggalPendek(hari.iso)} · ${opsi.statusTeks()}</div></div>
        <div style="display: flex; gap: 8px; align-items: center;">
          ${s.tjLama && TJ.bisa() ? h`<button type="button" class="tj-pulang tj-diam" data-aksi="tjKembali" data-k="tj-kembali">← Kembali jualan</button>` : ''}${opsi.lonceng ? mentah(opsi.lonceng()) : ''}<div class="pil pil-akun ${sumber.jenis === 'firestore' ? '' : 'kedip'}" data-pil-akun title="Akun yang masuk · ketuk untuk Keluar">${sumber.jenis === 'firestore' ? opsi.statusRingkas() : sumber.jenis === 'cadangan' ? 'CADANGAN' : 'belum ada data'}</div>
          <div class="tombol-mode" data-aksi="mode" title="${opsi.mode() === 'gelap' ? 'Mode terang' : 'Mode gelap'}">${mentah(IKON[opsi.mode() === 'gelap' ? 'terang' : 'gelap'])}</div>
        </div>
      </header>
      ${sumber.jenis === 'cadangan' ? h`<div class="pita-info emas baca-saja">SIMULASI — angka dari ${sumber.keterangan}; nota yang dicatat di sini TIDAK masuk Firestore.</div>` : sumber.jenis !== 'firestore' ? h`<div class="pita-info awas baca-saja">Belum tersambung ke data toko — masuk dulu sebagai owner.</div>` : (() => {
        // rapi-rapi 29 Sep: pita "Nota dicatat ke data toko … · tersambung" mengulang keadaan yang sudah tertulis di kepala → hanya tampil untuk keadaan
        // yang WAJIB dilihat (tanpa internet, ditolak server); keadaan normal / memuat cukup di bawah judul
        const aw = opsi.statusAwas ? opsi.statusAwas() : ''; return aw ? h`<div class="pita-info awas baca-saja">${aw}</div>` : ''; })()}
      ${s.kabar || s.tk || adaUrung || s.karcis || NGM || NGS.length || ((KCn.daftar.length || KDH.length) && s.lembar !== 'karcis') ? h`<div class="kabar-kotak">
        ${s.kabar ? h`<div class="pita-info ${s.kabarAwas ? 'awas' : ''}" data-aksi="tutupKabar">${s.kabar}</div>` : ''}
        ${s.tk && s.tk.jenis === 'barcode' && s.tk.mode === 'daftar' ? h`<div class="pita-info emas" data-k="pita-tk-daftar" style="display: flex; justify-content: space-between; gap: 8px; align-items: center; flex-wrap: wrap;"><span>Barcode <b>${TK.tkRingkasKode(s.tk.kode)}</b> belum dikenal — ketuk barangnya di rak Karung atau Kemasan untuk memasangkan (sekali saja)</span><span class="kaca-btn" data-aksi="tkBatal">Batal</span></div>` : ''}
        ${s.tk && s.tk.jenis === 'barcode' && s.tk.mode === 'kenal' ? h`<div class="pita-info" data-k="pita-tk-kenal" style="display: flex; justify-content: space-between; gap: 8px; align-items: center; flex-wrap: wrap;"><span>Barcode <b>${TK.tkRingkasKode(s.tk.kode)}</b> = ${s.tk.nama}</span><span style="display: flex; gap: 6px;"><span class="kaca-btn" data-aksi="tkGanti">Salah barang? Ganti</span><span class="kaca-btn" data-aksi="tkBatal">Tutup</span></span></div>` : ''}
        ${s.tembusTanya && s.tembusTanya.length && s.keranjang.length && s.lembar !== 'bayar' ? h`<div class="pita-info emas" data-k="pita-tembus" style="display: flex; justify-content: space-between; gap: 8px; align-items: center; flex-wrap: wrap;"><span>Jual dulu, tandai untuk dicocokkan: ${s.tembusTanya.map((t) => t.nama + ' kurang ' + String(Math.round(t.selisihKg * 10) / 10).replace('.', ',') + ' kg').join(', ')} — buku dibiarkan minus sampai dicocokkan</span><span class="kaca-btn awas" data-aksi="simpanTembus">JUAL DULU, TANDAI</span></div>` : ''}
        ${NGM && s.lembar !== 'bukuNego' ? h`<div class="pita-info awas" data-k="pita-nego-menunggu" data-aksi="bukaBukuNego" style="cursor: pointer;">${NGM} permintaan nego menunggu owner — ketuk untuk menyetujui / menolak (Buku nego)</div>` : ''}
        ${s.bonusMinta && s.keranjang.some((b) => b.id === s.bonusMinta.id) ? h`<div class="pita-info awas" data-k="pita-bonus-minta" style="display: flex; justify-content: space-between; gap: 8px; align-items: center; flex-wrap: wrap;"><span>Bonus +${DESIMAL(Number(s.bonusMinta.n) > 0 ? s.bonusMinta.n : 1)}${s.bonusMinta.satuan && s.bonusMinta.satuan !== 'unit' ? ' ' + s.bonusMinta.satuan : ''}: ${s.bonusMinta.teks}</span><span style="display: flex; gap: 6px;">${(bolehMintaOwner(opsi.akun ? opsi.akun() : null) || {}).boleh ? h`<span class="kaca-btn emas" data-aksi="mintaOwnerBonus">minta owner</span>` : ''}<span class="kaca-btn putus" data-aksi="lepasBonusMinta">batal</span></span></div>` : ''}
        ${NGS.map((x) => h`<div class="pita-info emas" data-k="pita-nego-siap-${x.id}" style="display: flex; justify-content: space-between; gap: 8px; align-items: center; flex-wrap: wrap;"><span>Owner menyetujui nego ${x.label} ${RP(x.harga)}</span><span class="kaca-btn" data-aksi="pakaiSetuju" data-id="${x.id}" data-harga="${x.harga}">pakai</span></div>`)}
        ${TB.n && s.lembar !== 'karcis' ? h`<div class="pita-info awas" data-k="pita-tembus-belum">${TB.n} nota tembus stok belum dicocokkan: ${TB.ringkas} — cocokkan di Stok › Cocokkan (tanda tuntas sendiri)</div>` : ''}
        ${s.karcis ? h`<div class="pita-info emas" data-k="pita-karcis" style="display: flex; justify-content: space-between; gap: 8px; align-items: center; flex-wrap: wrap;"><span>${s.karcis.jenisAsal === 'karcis' ? 'RINCI KARCIS' : 'RAPIKAN NOTA'} ${KC.kcEkor(s.karcis.id)} · ${KH && KH.N.diubah ? RP(KH.N.asli) + ' → ' + RP(KH.nominal) : RP(s.karcis.nominal)} · ${KH ? KH.teks : ''}</span><span style="display: flex; gap: 6px;"><span class="kaca-btn" data-aksi="bukaKarcis">tebakan ›</span><span class="kaca-btn putus" data-aksi="karcisLepas">lepas</span></span></div>` : ''}
        ${!s.karcis && KCn.daftar.length && s.lembar !== 'karcis' ? h`<div class="pita-info awas" data-k="pita-antrean-karcis" data-aksi="bukaKarcis" style="cursor: pointer;">${KCn.nKarcis ? KCn.nKarcis + ' karcis kasir belum dirinci (' + RP(KCn.total) + ')' : ''}${KCn.nKarcis && KCn.nRapikan ? ' · ' : ''}${KCn.nRapikan ? KCn.nRapikan + ' nota kasir perlu dirapikan' : ''} — ketuk untuk merinci atau membatalkan yang salah ketik</div>` : ''}
        ${!s.karcis && !KCn.daftar.length && KDH.length && s.lembar !== 'karcis' ? h`<div class="pita-info" data-k="pita-karcis-hari-ini" data-aksi="bukaKarcis" style="cursor: pointer;">${KDH.length} catatan kasir darurat hari ini — ketuk untuk melihat / membatalkan yang salah ketik</div>` : ''}
        ${adaUrung ? h`<div class="pita-info urung"><span>${s.notaTerakhir.rinci ? 'Rincian barusan' : 'Nota barusan'}: ${s.notaTerakhir.ringkas}</span><span style="display: flex; gap: 6px;">${s.notaTerakhir.rinci ? '' : h`<span class="kaca-btn" data-aksi="bukaStruk" data-trx="${s.notaTerakhir.trxId}">Struk ›</span>`}<span class="kaca-btn putus" data-aksi="batalkanNota">${s.notaTerakhir.rinci ? 'Tarik balik rincian' : 'Batalkan nota barusan'}</span></span></div>` : ''}
      </div>` : ''}

      <section class="jual-rak">
        <div class="jalur">
          ${L.JALUR.map(([id, nama]) => h`<div class="seg ${s.jalur === id ? 'aktif' : ''}" data-aksi="jalur" data-jalur="${id}">${nama}</div>`)}
        </div>
        ${s.antrean.length ? h`<div class="bilah-antre">
          ${s.antrean.map((a) => h`<div class="tab-antre ${a.beku.pelanggan ? 'bernama' : ''}"><span data-aksi="antrean" data-id="${a.id}">${a.beku.pelanggan ? ntTampil(a.beku.pelanggan) : 'tanpa nama'} · ${a.beku.items.length} brg · ${RP(a.beku.items.reduce((x, b) => x + b.trx.hargaTotal, 0))}</span><span class="buang" data-aksi="buangAntrean" data-id="${a.id}" title="buang struk">${mentah(IKON.hapus)}</span></div>`)}
        </div>` : ''}
        ${gambarChip(s, rak)}
      </section>

      <section class="jual-keranjang ${s.lembar === 'keranjang' ? 'terbuka' : ''}">
        <div class="ringkas-keranjang" data-aksi="bukaKeranjang">
          <span>${s.keranjang.length ? s.keranjang.length + ' barang' : 'Keranjang kosong'}${s.pelanggan ? ' · ' + s.pelanggan : ''}</span>
          <span class="serif" style="font-size: 20px;" data-gulir="${t.dikembalikanToko || Math.max(0, t.total)}">${t.dikembalikanToko ? '−' + RP(t.dikembalikanToko) : RP(Math.max(0, t.total))}</span>
        </div>
        <div class="isi-keranjang">
          <div class="keranjang" data-k="keranjang-${s.aktifId}">
            ${s.keranjang.length ? s.keranjang.map((b) => h`<div class="b ${b.trx.penggantiRetur ? 'pengganti' : ''}" data-k="baris-${b.id}">
              <div class="t"><div style="font-weight: 600;">${b.trx.label}</div><div class="ket">${b.trx.wadahGratis ? L.teksGratisBaris(b.trx) : DESIMAL(b.trx.jumlah) + ' ' + b.trx.satuan + ' × ' + RP(b.trx.hargaSatuan)}${b.trx.nego ? ' · nego' + (b.trx.negoStatus === 'disetujui' ? ' disetujui owner' : b.trx.negoStatus === 'bawahModal' ? ' di bawah modal (' + (b.trx.negoAlasan || '') + ')' : '') : ''}${L.teksBonusKantongBaris(b.trx)}${L.teksKantongUntuk(s.keranjang, b.trx)}${b.trx.penggantiRetur ? ' · PENGGANTI RETUR, nilai ' + RP(b.trx.nilaiBarangPengganti) : ''}${b.trx.kemasanRepack ? ' · ' + b.trx.jumlahKemasanRepackDipakai + ' lembar ' + ((WJ.jenisWadah(b.trx.kemasanRepack) || {}).label || b.trx.kemasanRepack) + ' ditanggung toko' + (b.trx.biayaKemasanRepack ? ' (HPP +' + RP(b.trx.biayaKemasanRepack) + ')' : ' (modal belum ada)') : ''}${b.trx.upahRepack ? ' · upah repack ' + RP(b.trx.upahRepack) : ''}${b.trx.jenis === 'wadah' && b.trx.hppTotalSaatJual === undefined ? ' · tanpa modal: belum masuk hitungan laba' : ''}</div></div>
              <span class="step"><span data-aksi="kurangBaris" data-id="${b.id}" data-langkah="${b.trx.satuan === 'karung' ? 0.5 : 1}">−</span><span class="n">${DESIMAL(b.trx.jumlah)}</span><span data-aksi="tambahBaris" data-id="${b.id}" data-langkah="${b.trx.satuan === 'karung' ? 0.5 : 1}">+</span></span>
              <div class="h" data-aksi="nego" data-id="${b.id}" title="ketuk untuk nego">${RP(b.trx.hargaTotal)}</div>
              <span class="hapus" data-aksi="hapusBaris" data-id="${b.id}">${mentah(IKON.hapus)}</span>
              <div class="bendera">
                ${b.trx.pakaiGrosir ? h`<span class="pil nyala" data-aksi="grosir" data-id="${b.id}" data-k="grosir-${b.id}" title="ketuk untuk kembali ke harga biasa">✓ ${b.trx.grosirMin ? 'harga grosir ≥ ' + b.trx.grosirMin + ' karung' : 'grosir (jumlah belum mencapai jenjang)'}</span>` : (() => { const G = L.saranGrosir(b); return G ? h`<span class="pil emas" data-aksi="grosir" data-id="${b.id}" data-k="grosir-${b.id}" title="harga grosir per jumlah karung (diatur owner)">pakai harga grosir ${RP(G.harga)}/karung · hemat ${RP(G.hemat)}</span>` : ''; })()}
                ${b.trx.jenis === 'kemasan' && !b.trx.setengahDari && !(b.trx.bonusUnit > 1) ? h`<span class="pil ${b.trx.bonusUnit ? 'nyala' : ''}" data-aksi="bonus" data-id="${b.id}" title="1 unit gratis: stok & modal ikut, uang tidak">${b.trx.bonusUnit ? '✓ bonus +1' : '+1 bonus'}</span>` : ''}
                ${L.satuanBonusBaris(b.trx) ? h`<span class="pil ${NG.ngBonusBentuk(b.trx) && (b.trx.jenis !== 'kemasan' || b.trx.bonusUnit > 1) ? 'nyala' : ''}" data-aksi="bukaBonus" data-id="${b.id}" data-k="bonus-${b.id}" title="gratis untuk pembeli: stok & modal ikut, uang tidak">${NG.ngBonusBentuk(b.trx) && (b.trx.jenis !== 'kemasan' || b.trx.bonusUnit > 1) ? '✓ bonus ' + NG.ngBonusTeks(b.trx) : b.trx.jenis === 'kemasan' ? 'bonus lain…' : '+ bonus'}</span>` : ''}
                ${(() => { const K = L.teksKantongBaris(b.trx); return K ? h`<span class="pil ${K.pilih ? 'nyala' : ''}" data-aksi="bukaKantong" data-id="${b.id}" data-k="kantong-${b.id}" title="${b.trx.jenis === 'karung' ? 'kantong untuk liter bonus: tanpa kantong toko (bawaan), gratis, atau dijual' : 'kantong literan: gratis atau dijual'}">${K.pil}</span>` : ''; })()}
                ${b.trx.wadahGratis || L.bisaKarungGratis(b.trx) ? (() => { const PG = L.pilGratis(JG, !!b.trx.wadahGratis); return h`<span class="pil ${PG.kelas}" data-aksi="wadahGratis" data-id="${b.id}" data-k="gratis-${b.id}" title="${b.trx.wadahGratis ? 'ketuk untuk menjual biasa lagi' : 'karung bekas gratis untuk pembeli: uang Rp0, buku karung bekas & modalnya tetap tercatat'}">${PG.teks}</span>`; })() : ''}
                ${b.trx.penggantiRetur ? h`<span class="pil awas nyala" data-aksi="penggantiRetur" data-id="${b.id}" title="cara lama tukar tanpa nota: omzet & kas Rp0, modal tetap keluar — ketuk untuk menjual penuh lagi">✓ pengganti retur</span>` : ''}
              </div>
            </div>`) : h`<div class="kosong">Ketuk barang di rak untuk mulai.</div>`}
          </div>
          ${s.tukar ? h`<div class="pita-info emas">TUKAR · ${s.tukar.ringkas} kembali senilai <b>${RP(s.tukar.kredit)}</b> — dipotong dari keranjang ini. Retur baru TERCATAT saat nota dicatat. <span style="text-decoration: underline; cursor: pointer;" data-aksi="batalTukar">batal tukar</span></div>` : ''}
          ${s.pesananId && psIkat ? h`<div class="pita-info emas">Keranjang ini untuk PESANAN ${psIkat.namaPelanggan || ''} — ${psIkat.isi || ''}. Begitu nota dicatat, pesanannya JADI NOTA — lunas kalau dibayar penuh sekarang; bon / bayar di tempat baru lunas setelah uangnya masuk. <span style="text-decoration: underline; cursor: pointer;" data-aksi="lepasPesanan">lepas</span></div>` : ''}
          ${(() => { const BN = s.pelanggan ? L.saranBenang(s.pelanggan) : null; return BN ? h`<div class="pita-info" data-k="benang-${kunciPelanggan(s.pelanggan)}">${BN.teks} — <span class="tautan" data-aksi="pakaiBenang" data-nama="${BN.untuk}">catat atas nama ${BN.untuk}</span></div>` : ''; })()}
          <div class="tombol-baris">
            <div class="kaca-btn ${s.pelanggan ? 'aktif' : ''}" data-aksi="bukaPelanggan">${s.pelanggan ? ntTampil(s.pelanggan) : 'Nama pembeli'}</div>
            <div class="kaca-btn ${t.potongan ? 'aktif' : ''}" data-aksi="bukaPotongan">${t.potongan ? 'Potongan ' + RP(t.potongan) : 'Potongan'}</div>
            <div class="kaca-btn ${nPesanan ? 'aktif' : ''}" data-aksi="bukaPesanan" data-saring="">Pesanan${nPesanan ? ' · ' + nPesanan : ''}</div>
            ${AP.tombolDaftar()}
            <div class="kaca-btn" data-aksi="bukaTandaKenal" data-k="tb-tanda-kenal">Label &amp; kartu</div>
            ${(() => { const n = AB.abDaftar().length; return h`<div class="kaca-btn ${n ? 'aktif' : ''}" data-aksi="bukaTitipan" data-k="tb-titipan">Titipan${n ? ' · ' + n : ''}</div>`; })()}
            <div class="kaca-btn" data-aksi="pembeliLain">Pembeli lain</div>
            <div class="kaca-btn" data-aksi="terimaBayarBon" data-k="tb-terima-bon">Terima bayar bon</div>
          </div>
          ${(() => { const TP = s.pelanggan ? L.tingkatPembeli(s.pelanggan, s.sekarang) : null; return TP ? h`<div class="pita-info emas tingkat-pita" data-k="tg-${kunciPelanggan(s.pelanggan)}">Harga ${TP.nama} untuk ${ntTampil(s.pelanggan)} · ${TP.teks}</div>` : ''; })()}
          ${info && info.sisa > 0 ? h`<div class="ket" data-k="jl-bon-pembeli">Bon ${ntTampil(s.pelanggan)} sekarang ${RP(info.sisa)} · biasa belanja ${RP(info.rataBulanan)}/bulan · <span class="tautan" data-aksi="bayarBonPembeli">terima bayar bon</span></div>` : info && info.lebih > 0 ? h`<div class="ket awas-teks" data-k="jl-lebih">${ntTampil(s.pelanggan)}: ${kalimatLebih({ uang: info.lebihUang, hapus: info.lebihHapus })}. ${info.lebihHapus > 0.5 ? 'Nota Kredit atas nama ini ikut dipotong dari sisa di bawah nol itu — balik dulu hapus bukunya.' : 'Nota Kredit atas nama ini memakai kelebihan itu lebih dulu.'}</div>` : ''}
          ${info && info.pesanan && info.pesanan.length && !s.pesananId ? h`<div class="pita-info" data-aksi="bukaPesanan" data-saring="${s.pelanggan}" style="cursor: pointer;">${info.pesanan.length} pesanan ${ntTampil(s.pelanggan)} belum tuntas — ketuk untuk melihat / mencatat jualnya</div>` : ''}
          <div class="bulat"></div>
          <div class="total"><span class="label">Subtotal</span><span class="n" style="font-size: 16px;">${RP(t.subtotal)}</span></div>
          ${t.potongan ? h`<div class="total"><span class="label">Potongan</span><span class="n" style="font-size: 16px;">− ${RP(t.potongan)}</span></div>` : ''}
          ${t.kredit ? h`<div class="total"><span class="label">Barang kembali (tukar)</span><span class="n" style="font-size: 16px;">− ${RP(t.kredit)}</span></div>` : ''}
          ${t.bulat ? h`<div class="total"><span class="label">${t.dikembalikanToko ? 'Pembulatan ke bawah Rp500 (tetap di laci)' : 'Pembulatan Rp500 (' + (s.cara === 'Kredit' ? 'bon' : 'tunai') + ')'}</span><span class="n" style="font-size: 16px;">+ ${RP(t.bulat)}</span></div>` : ''}
          ${t.dikembalikanToko ? h`<div class="total" data-k="toko-kembalikan"><span class="label">Toko kembalikan</span><span class="n" data-gulir="${t.dikembalikanToko}">${RP(t.dikembalikanToko)}</span></div>
          <div class="utama" data-aksi="bukaBayar">BAYAR · toko kembalikan ${RP(t.dikembalikanToko)}</div>` : h`<div class="total"><span class="label">Ditagih</span><span class="n" data-gulir="${Math.max(0, t.total)}">${RP(Math.max(0, t.total))}</span></div>
          <div class="utama" data-aksi="bukaBayar">BAYAR · ${RP(Math.max(0, t.total))}</div>`}
          <div class="ket" style="text-align: center; cursor: pointer;" data-aksi="parkir">parkir struk ini — stoknya tetap dipegang</div>
        </div>
      </section>

      <aside class="jual-samping">
        <div class="kartu hari">
          <div class="label">Hari ini · ${hari.baris} baris · ${hari.nota} nota</div>
          <div class="serif angka-omzet" style="font-size: 24px;" data-gulir="${hari.omzet}">${RP(hari.omzet)}</div>
          <div class="ket">${Object.keys(hari.perCara).map((c) => c + ' ' + RP(hari.perCara[c])).join(' · ') || 'belum ada penjualan'}${hari.retur ? ' · retur −' + RP(hari.retur) : ''} · ${DESIMAL(hari.kg)} kg</div>
          ${hari.terakhir.map((r) => h`<div class="r ketuk${_barisBaru.has(String(r.id)) ? ' baru' : ''}" data-aksi="bukaStruk" data-trx="${r.trxId}" data-grup="${r.grupNota}" data-id="${r.id}" title="buka struk"><span class="w">${r.jam}</span><span class="t">${r.teks}${r.nama ? ' · ' + r.nama : ''}</span><span class="n">${RP(r.n)}</span></div>`)}
          ${hari.terakhir.length ? h`<div class="ket" style="padding-top: 4px;">ketuk baris → struk (WhatsApp / cetak)</div>` : ''}
        </div>
      </aside>

      ${gambarLembar(s, rak, t, info, muncul)}
    `);
    AP.sesudahGambar(akar);   // B3: kotak tanda tangan digambar ulang dari goresan yang diingat panel
    if (muncul) sejajarkanLagi();   // lembar berganti selagi adegan berjalan → panggung pindah kolom, tidak menutupi lembar
    // tablet & Mac (putaran 37): daftar barang kini bergulir sendiri → baris yang baru masuk (tambah / ulangi / repack) digulirkan ke pandangan, supaya kasir
    // langsung bisa ubah jumlah / nego. Pindah struk = elemen daftar baru (data-k per struk, mulai dari atas). HP: daftar bukan penggulir, tidak berpengaruh.
    const daftarBrg = akar.querySelector('.jual-keranjang .isi-keranjang > .keranjang');
    if (daftarBrg && s.aktifId === _aktifKeranjang && s.keranjang.length > _nBarisKeranjang) daftarBrg.scrollTop = daftarBrg.scrollHeight;
    _aktifKeranjang = s.aktifId; _nBarisKeranjang = s.keranjang.length;
  }

  function gambarRetur(s) {
    const daftar = RT.daftarNotaRetur(s); const yatim = RT.returYatim(); const A = RT.arsipRetur(s.sekarang); const arsip = A && akunOwner() ? RT.daftarNotaArsip(s) : { isi: [], lain: 0 };
    const baris = (o) => h`<div class="baris-nota ${o.bisa ? '' : 'tak-bisa'}" ${o.bisa ? mentah('data-aksi="tunjukNota"') : ''} data-id="${o.id}">
        <div class="atas"><span><b>${o.teks}</b>${o.nama ? ' · ' + ntTampil(o.nama) : ''}</span><span class="n">${RP(o.hargaTotal)}</span></div>
        <div class="ket">${tanggalPendek(o.tanggal)} ${o.jam} · ${o.cara === 'Kredit' ? 'Bon' : o.cara}${o.bisa ? ' · boleh kembali ' + DESIMAL(o.sisa) + ' ' + o.satuan + (o.bon ? ' · memotong bon' : '') : ''}</div>
        ${o.bisa ? '' : h`<div class="ket awas-teks">${o.sebab}${o.cadangan ? ' Yang seperti ini dicatat lewat “Tidak ada notanya? Retur ketik tangan” di atas — nominalnya diketik sendiri.' : ''}</div>`}
      </div>`;
    return h`<div class="pita-info">Retur MENUNJUK NOTA: ketuk nota barangnya, isi berapa yang kembali — nilainya dihitung dari nota itu. Uang kembali atau tukar barang; nota BON memotong bonnya.</div>
      ${yatim.length ? h`<div class="kartu" data-k="yatim" style="gap: 6px; border-color: var(--awas);"><div class="label">Tukar yang penggantinya belum tercatat · ${yatim.length}</div>${yatim.map((y) => h`<div class="baris-nota" data-k="y-${y.id}" style="cursor: default;"><div class="atas"><span><b>${y.barang}</b> · tukar ${tanggalPendek(y.tanggal)} ${y.jam}</span><span class="n">${RP(y.nominal)}</span></div><div class="ket">${y.teks}</div><div class="tombol-baris" style="grid-template-columns: 1fr 1fr; margin-top: 4px;"><div class="kaca-btn aktif" data-aksi="tkSusul" data-id="${y.id}">catat penggantinya</div><div class="kaca-btn" data-aksi="tkSudahBuka" data-id="${y.id}">pengganti sudah tercatat</div></div></div>`)}<div class="ket">Selama penggantinya belum tercatat, kas tercatat KURANG dan Tutup Hari terbaca LEBIH. "Pengganti sudah tercatat" kalau penggantinya sudah dijual sebagai nota biasa — jangan dicatat dua kali.</div></div>` : ''}
      <div class="kaca-btn putus" data-aksi="rtTanpaBuka" data-k="tanpa-nota" style="min-height: 40px;">Tidak ada notanya? Retur ketik tangan ›</div>
      <input class="ketik-nama" id="rtCari" type="text" value="${s.rtCari}" data-ketik="rtCari" placeholder="cari nama pembeli / barang (60 hari terakhir)">
      ${!A ? '' : !akunOwner() ? h`<div class="ket" data-k="rt-arsip-staf">Nota ${A.tahun} sudah masuk arsip tutup buku — returnya lewat owner.</div>`
        : h`<div class="kartu daftar-nota" data-k="rt-arsip">${A.dimuat ? h`<div class="label">Nota ${A.tahun} · sejak ${tanggalPendek(A.dimuat)}</div>${arsip.isi.map(baris)}${arsip.isi.length ? '' : h`<div class="ket">Tidak ada nota ${A.tahun} yang cocok di tanggal itu.</div>`}${arsip.lain ? h`<div class="ket">${arsip.lain} nota lain tidak tergambar — ketik nama pembeli / barangnya.</div>` : ''}` : ''}
        ${A.berikut ? h`<div class="kaca-btn" data-aksi="rtArsipBuka" data-k="rt-arsip-buka">${A.dimuat ? 'Lebih lama: ' : 'Beli sebelum tutup buku? Buka nota '}${tanggalPendek(A.berikut.dari)} – ${tanggalPendek(A.berikut.sampai)} ›</div>` : ''}</div>`}
      <div class="kartu daftar-nota">${daftar.map(baris)}${daftar.length ? '' : h`<div class="ket" style="padding: 10px 4px;">Tidak ada nota karung/kemasan yang cocok.</div>`}</div>`;
  }

  // ---- RIWAYAT PENJUALAN (owner 28 Sep): semua nota sejak awal, per hari; ketuk nota = rincian + Struk / Retur baris yang boleh kembali
  // owner 17 Nov 2026 (butir 2): lembar kecil batal nota di dalam baris Riwayat — akibatnya disebut dulu, alasan wajib, ketukan kedua
  function formBatalNota(s) {
    const b = s.bnBuka; if (!akunOwner()) return formBatalStaf(s);
    const P = BN.bnPeriksa(b);
    if (P.tolak) return h`<div class="kartu" data-k="bn-form" data-aksi="bnDiam" style="gap: 6px; margin-top: 6px;"><div class="pita-info awas" data-k="bn-tolak">${P.tolak}</div><div class="kaca-btn" data-aksi="bnTutup">tutup</div></div>`;
    return h`<div class="kartu" data-k="bn-form" data-aksi="bnDiam" style="gap: 6px; margin-top: 6px;">
      <div class="label">Batalkan nota ini${P.jalur === 'rinci' ? ' · tarik balik rincian' : P.jalur === 'karcis' ? ' · karcis kasir darurat' : ''}</div>
      ${P.akibat.map((t, i) => h`<div class="ket" data-k="bn-ak-${i}">• ${t}</div>`)}
      <div class="bendera" data-k="bn-alasan-pil">${BN.BN_ALASAN.map(([v, nm]) => h`<span class="pil ${String(b.alasan || '') === nm ? 'nyala' : ''}" data-aksi="bnAlasanPil" data-v="${nm}" data-k="bnp-${v}">${nm}</span>`)}</div>
      <input class="ketik-nama" id="bnAlasan" type="text" value="${b.alasan || ''}" data-ketik="bnAlasan" placeholder="Alasan (wajib) — mis. salah catat, harusnya 2 karung">
      ${pitaTolak(s, 'bnbatal')}
      <div class="tombol-baris"><div class="kaca-btn putus ${b.yakin ? 'awas' : ''}" data-aksi="bnYa" data-k="bn-ya">${b.yakin ? 'KETUK SEKALI LAGI · batalkan' : P.jalur === 'rinci' ? 'Tarik balik rincian' : 'Batalkan nota'}</div><div class="kaca-btn" data-aksi="bnTutup">tidak jadi</div></div>
    </div>`;
  }
  // owner 23 Des 2026 (batas penjaga): lembar batal nota untuk penjaga — kalimat pendek, satu tombol: batalkan sendiri ATAU tanya owner
  function formBatalStaf(s) {
    const b = s.bnBuka; const B = BN.bnStaf(b, opsi.akun ? opsi.akun() : null, ssBatasStaf().batalMenit, s.sekarang ? new Date(s.sekarang) : new Date()); const sendiri = B.sendiri && !b.paksaTanya;
    if (B.tolak) return h`<div class="kartu" data-k="bn-form" data-aksi="bnDiam" style="gap: 6px; margin-top: 6px;"><div class="pita-info awas" data-k="bn-tolak">${B.tolak}</div><div class="kaca-btn" data-aksi="bnTutup">tutup</div></div>`;
    return h`<div class="kartu" data-k="bn-form" data-aksi="bnDiam" style="gap: 6px; margin-top: 6px;">
      <div class="label">Batalkan nota ini</div>
      ${sendiri ? h`<div class="ket" data-k="bn-staf-a">${B.kembali > 0 ? 'Kembalikan ' + RP(B.kembali) + ' ke pembeli. ' : ''}Barangnya kembali ke stok. Owner dikabari.</div>`
        : h`<div class="pita-info awas" data-k="bn-staf-tanya">${b.paksaTanya || B.sebab} Tanya owner dulu, uangnya jangan dikembalikan dulu.</div>`}
      <div class="bendera" data-k="bn-alasan-pil" style="display: flex; flex-wrap: wrap; gap: 8px;">${BN.BN_ALASAN_STAF.map(([v, nm]) => h`<span class="pil ${String(b.alasan || '') === nm ? 'nyala' : ''}" data-aksi="bnAlasanPil" data-v="${nm}" data-k="bnp-${v}">${nm}</span>`)}</div>
      <input class="ketik-nama" id="bnAlasan" type="text" value="${b.alasan || ''}" data-ketik="bnAlasan" placeholder="Kenapa dibatalkan? Pilih di atas atau ketik">
      ${pitaTolak(s, 'bnbatal')}
      <div class="tombol-baris">${sendiri ? h`<div class="kaca-btn ${b.yakin ? 'putus awas' : String(b.alasan || '').trim() ? 'aktif emas' : 'putus'}" data-aksi="bnYa" data-k="bn-ya">${b.yakin ? 'KETUK SEKALI LAGI · batalkan' : 'Batalkan nota'}</div>` : h`<div class="kaca-btn aktif emas" data-aksi="bnYa" data-k="bn-ya">TANYA OWNER</div>`}<div class="kaca-btn" data-aksi="bnTutup">tidak jadi</div></div>
    </div>`;
  }
  // owner 24 Nov 2026: lembar kecil ganti pembeli di dalam baris Riwayat — nama baru (ketik / pilih nama yang ada), akibat dulu, alasan wajib, ketukan kedua
  function formGantiPembeli(s) {
    const b = s.gpBuka; const P = GP.gpPeriksa(b, b.nama); const saran = String(b.nama || '').trim().length >= 2 ? L.daftarPelanggan(b.nama).slice(0, 6) : [];
    const tolakAwal = P.tolak && !/^Nama pembelinya sudah|^Nota ini memang tanpa nama|^Nota bon wajib punya nama/.test(P.tolak) ? P.tolak : '';
    if (tolakAwal) return h`<div class="kartu" data-k="gp-form" data-aksi="bnDiam" style="gap: 6px; margin-top: 6px;"><div class="pita-info awas" data-k="gp-tolak">${tolakAwal}</div><div class="kaca-btn" data-aksi="gpTutup">tutup</div></div>`;
    return h`<div class="kartu" data-k="gp-form" data-aksi="bnDiam" style="gap: 6px; margin-top: 6px;">
      <div class="label">Ganti pembeli nota ini</div>
      <input class="ketik-nama" id="gpNama" type="text" value="${b.nama || ''}" data-ketik="gpNama" placeholder="Nama pembeli yang benar (kosong = tanpa nama, hanya nota lunas)">
      ${saran.length ? h`<div class="bendera" data-k="gp-saran">${saran.map((o, i) => h`<span class="pil ${String(b.nama || '') === o.nama ? 'nyala' : ''}" data-aksi="gpNamaPil" data-nama="${o.nama}" data-k="gps-${i}">${o.tampil || o.nama}</span>`)}</div>` : ''}
      ${P.tolak ? h`<div class="ket" data-k="gp-belum">${P.tolak}</div>` : P.akibat.map((t, i) => h`<div class="ket" data-k="gp-ak-${i}">• ${t}</div>`)}
      <div class="bendera" data-k="gp-alasan-pil">${GP.GP_ALASAN.map(([v, nm]) => h`<span class="pil ${String(b.alasan || '') === nm ? 'nyala' : ''}" data-aksi="gpAlasanPil" data-v="${nm}" data-k="gpp-${v}">${nm}</span>`)}</div>
      <input class="ketik-nama" id="gpAlasan" type="text" value="${b.alasan || ''}" data-ketik="gpAlasan" placeholder="Alasan (wajib) — mis. salah orang">
      <div class="tombol-baris"><div class="kaca-btn ${P.tolak ? 'mati' : b.yakin ? 'aktif awas' : 'aktif'}" data-aksi="gpYa" data-k="gp-ya">${b.yakin ? 'KETUK SEKALI LAGI · ganti pembeli' : 'Ganti pembeli'}</div><div class="kaca-btn" data-aksi="gpTutup">tidak jadi</div></div>
    </div>`;
  }
  // owner 19 Nov 2026 (lag Riwayat di Android): dasar retur (mahal — menyaring seluruh penjualan) hanya dihitung untuk nota yang DIBUKA, lewat
  // RW.rwNotaLengkap (diingat per nota per versi data); daftar yang tertutup tidak menghitungnya sama sekali.
  function gambarRiwayat(s) {
    const R = RW.rwSusun(s, s.sekarang || new Date()); const seg = (aksi, kunci, nilai, aktif, nama) => h`<div class="seg ${aktif ? 'aktif' : ''}" data-aksi="${aksi}" data-${kunci}="${nilai}">${nama}</div>`;
    const status = { batal: 'DIBATALKAN', dirinci: 'sudah dirinci jadi nota lain', sebagian: 'sebagian baris dibatalkan' };
    return h`<div class="pita-info" data-k="rw-ringkas"><b>Riwayat penjualan</b> · ${R.ringkas}<br><span class="ket">${R.saringTeks}${R.saringTeks.indexOf('Saringan') === 0 ? h` · <span class="tautan" data-aksi="rwBersih">hapus saringan</span>` : ''}${bukanOwner(opsi.akun ? opsi.akun() : null) ? '' : h` · <span class="tautan" data-aksi="bukaBukuNego">buku nego hari ini ›</span>`}</span></div>
      <input class="ketik-nama" id="rwCari" type="text" value="${s.rwCari}" data-ketik="rwCari" placeholder="cari nama pembeli / barang / nominal">
      <div class="jalur bungkus rapat" data-k="rw-periode" style="flex-wrap: wrap; overflow: visible;">${RW.RW_PERIODE.map(([id, nm]) => seg('rwPeriode', 'p', id, (s.rwPeriode || 'semua') === id, nm))}</div>
      <div class="jalur bungkus rapat" data-k="rw-jenis" style="flex-wrap: wrap; overflow: visible;">${RW.RW_JENIS.map(([id, nm]) => seg('rwJenis', 'j', id, (s.rwJenis || '') === id, nm))}</div>
      <div class="jalur bungkus rapat" data-k="rw-cara" style="flex-wrap: wrap; overflow: visible;">${RW.RW_CARA.map(([id, nm]) => seg('rwCara', 'c', id, (s.rwCara || '') === id, nm))}${seg('rwBatal', 'x', '1', !!s.rwBatal, 'tampilkan batal / dirinci')}</div>
      ${R.kosong ? h`<div class="pita-info" data-k="rw-kosong">${R.kosong}</div>` : ''}
      ${R.hari.map((g) => h`<div class="label" data-k="rwh-${g.tanggal}" style="padding: 10px 4px 2px;">${g.judul} · ${g.nNota} nota · ${RP(g.omzet)}${g.retur ? ' − retur ' + RP(g.retur) + ' = omzet ' + RP(g.bersih) : ''}</div>
        <div class="kartu daftar-nota" data-k="rwd-${g.tanggal}" style="max-height: none;">${g.nota.map((o) => h`<div class="baris-nota ${o.status === 'batal' || o.status === 'dirinci' ? 'tak-bisa' : ''}" data-aksi="rwBuka" data-k="${o.kunci}">
          <div class="atas"><span><b>${o.baris.length ? o.baris[0].teks : '—'}</b>${o.nBaris > 1 ? ' + ' + (o.nBaris - 1) + ' barang' : ''}${o.nama ? ' · ' + ntTampil(o.nama) : ''}</span><span class="n">${RP(o.status === 'batal' || o.status === 'dirinci' ? o.totalAsli : o.total)}</span></div>
          <div class="ket">${o.jam} · ${o.cara === 'Kredit' ? 'Bon' : o.cara}${o.dilayani ? ' · dilayani ' + o.dilayani : o.oleh ? ' · ' + o.oleh : ''}${status[o.status] ? ' · ' + status[o.status] : ''}${o.tandai ? ' · jual dulu, tandai dicocokkan' : ''}</div>
          ${s.rwBuka === o.kunci ? h`<div class="rw-rinci" data-k="rwr-${o.kunci}" style="display: flex; flex-direction: column; gap: 4px; padding-top: 6px;">${RW.rwNotaLengkap(o.kunci).baris.map((b) => h`<div class="atas" data-k="rwb-${b.id}" style="font-size: 13px;"><span>${b.teks}${b.pengganti ? ' · pengganti retur' : ''}${b.tandai ? ' · tembus stok' : ''}</span><span style="display: flex; gap: 6px; align-items: center;"><span class="n">${RP(b.n)}</span>${b.bisaRetur ? h`<span class="kaca-btn kecil" data-aksi="tunjukNota" data-id="${b.id}">retur</span>` : ''}</span></div>${b.sebabRetur ? h`<div class="ket" style="font-size: 11px;">retur: ${b.sebabRetur}</div>` : ''}`)}
            <div class="tombol-baris rapat"><div class="kaca-btn" data-aksi="bukaStruk" data-trx="${o.trxId || ''}" data-grup="${o.grupNota || ''}" data-id="${o.id}">Struk ›</div>${ST.returUntukBaris(RW.rwNotaLengkap(o.kunci).baris.map((b) => b.id)).map((r) => h`<div class="kaca-btn" data-aksi="bukaStrukRetur" data-id="${r.id}" data-k="rwsr-${r.id}">Struk retur ${tanggalPendek(r.tanggal)} ›</div>`)}${(akunOwner() || (bnBolehStaf() && o.tanggal === hariIniIso(s.sekarang))) && o.status === 'berlaku' && !(s.bnBuka && s.bnBuka.k === o.kunci) ? h`<div class="kaca-btn putus" data-aksi="bnBuka" data-k="${o.kunci}" data-trx="${o.trxId || ''}" data-grup="${o.grupNota ? o.grupNota : ''}" data-id="${o.id}">Batalkan nota</div>` : ''}${akunOwner() && o.status === 'berlaku' && !(s.gpBuka && s.gpBuka.k === o.kunci) ? h`<div class="kaca-btn" data-aksi="gpBuka" data-k="${o.kunci}" data-trx="${o.trxId || ''}" data-grup="${o.grupNota ? o.grupNota : ''}" data-id="${o.id}">Ganti pembeli</div>` : ''}${RW.rwNotaLengkap(o.kunci).bisaRetur ? '' : h`<span class="ket" style="align-self: center;">${o.status === 'batal' || o.status === 'dirinci' ? 'nota ini tidak berlaku lagi' : 'tidak ada baris karung/kemasan yang bisa diretur dari sini'}</span>`}</div>${s.bnBuka && s.bnBuka.k === o.kunci ? formBatalNota(s) : ''}${s.gpBuka && s.gpBuka.k === o.kunci ? formGantiPembeli(s) : ''}</div>` : ''}
        </div>`)}</div>`)}
      ${R.lebih ? h`<div class="kaca-btn putus" data-aksi="rwLagi" data-k="rw-lagi" style="margin-top: 8px;">tampilkan ${RW.RW_LANGKAH} nota lagi · ${R.nTampil} dari ${R.n}</div>` : R.n ? h`<div class="ket" data-k="rw-habis" style="padding: 8px 4px;">${R.n} nota tampil semua</div>` : ''}`;
  }

  // yang habis dijajarkan di belakang (owner 25 Des 2026) — ditentukan waktu keranjang KOSONG dan dibekukan selama keranjang berisi: barang terakhir yang
  // baru diketuk tidak boleh pindah tempat, ketukan berikutnya bisa mendarat di barang lain
  let _habisUrut = null;
  const kunciUrut = (c) => c.jalur + '|' + c.kunci + '|' + (c.berat || '');
  function adaUrut(s, rak) {
    if (!s.keranjang.length || !_habisUrut) { _habisUrut = {}; ['literan', 'kemasan', 'karung', 'repack', 'wadah'].forEach((j) => (rak[j] || []).forEach((c) => { if (!L.chipAda(c)) _habisUrut[kunciUrut(c)] = 1; })); }
    return (c) => !_habisUrut[kunciUrut(c)];
  }
  function gambarChip(s, rak) {
    if (s.jalur === 'retur') return gambarRetur(s);
    if (s.jalur === 'riwayat') return gambarRiwayat(s);
    const daftarRak = s.jalur === 'sering' ? rak.sering : (rak[s.jalur] || []);
    const JR = ['karung', 'kemasan', 'literan', 'repack'].indexOf(s.jalur) >= 0 ? jbJenisRak(daftarRak) : [];
    const jenisAktif = JR.some((x) => x.jenis === jenisRak) ? jenisRak : '';
    const daftarJ = jbSaringRak(daftarRak, jenisAktif); const ada1 = adaUrut(s, rak); const daftar = s.jalur === 'sering' ? daftarJ : L.habisDiBelakang(daftarJ, ada1);
    const saringJenis = JR.length > 1 ? h`<div class="jalur" data-k="jenis-rak-${s.jalur}" title="saring rak per jenis beras">${[{ jenis: '', n: daftarRak.length }].concat(JR).map((x) => h`<div class="seg ${jenisAktif === x.jenis ? 'aktif' : ''}" data-aksi="jenisRak" data-j="${x.jenis}" data-k="jr-${x.jenis || 'semua'}">${x.jenis || 'Semua jenis'} · ${x.n}</div>`)}</div>` : '';
    // B1 (owner 8 Des 2026): perangkat yang belum boleh membaca pengaturan/jenisBeras (rules v29 belum terbit) diberi tahu sebabnya di atas rak —
    // bukan diam-diam "Belum diisi jenisnya" seolah owner belum mengisi
    const kabarJenis = JR.length ? jbKabarTerbaca(opsi.ditolak ? opsi.ditolak() : []) : '';
    const barisJenis = kabarJenis ? h`<div class="pita-info awas" data-k="jenis-rak-tertolak">${kabarJenis}</div>${saringJenis}` : saringJenis;
    // belanja terakhir orang bernama (owner 23 Sep): nota-nota terakhirnya, ketuk = ulangi dengan harga hari ini
    const PT = s.jalur === 'sering' && s.pelanggan ? L.pembelianTerakhir(s, 3) : [];
    const kartuPT = PT.length ? h`<div class="kartu pt-kartu" data-k="pt-${kunciPelanggan(s.pelanggan)}" style="gap: 4px;"><div class="label">Belanja terakhir ${ntTampil(s.pelanggan)} · ketuk untuk mengulang (harga hari ini)</div>
      ${PT.map((x, i) => h`<div class="pt-baris ${i ? '' : 'utama'}" data-k="ptb-${x.grup}" data-aksi="ulangiTerakhir" data-g="${x.grup}"><div style="min-width: 0;"><div class="nm">${x.teks}</div><div class="ket">${tanggalPendek(x.tanggal)} ${x.jam} · ${x.cara} · ${x.hariLalu === 0 ? 'hari ini' : x.hariLalu === null ? '' : x.hariLalu + ' hari lalu'}${x.baris.length > 1 ? ' · ' + x.baris.length + ' baris' : ''}</div></div><div class="kanan"><span class="n">${RP(x.total)}</span><span class="kaca-btn kecil ${i ? '' : 'aktif'}">ulangi</span></div></div>`)}</div>` : '';
    const pitaWadah = s.jalur === 'wadah' ? h`<div class="pita-info" data-k="pita-wadah">Wadah = <b>barang dagangan</b> (keputusan owner 17 Sep): tiap lembar jadi baris nota & menambah omzet, buku kantong/karung bekas turun. Yang belum punya harga jual tidak tampil. <span class="tautan" data-aksi="bukaAturWadah">Atur harga jual wadah ›</span></div>` : '';
    // putaran 39 (owner e): CEK WADAH tutup toko — tombol kecil di rak Literan: N dari M wadah aktif sudah dicek hari ini
    const tombolCek = s.jalur === 'literan' && L.aturWadah().daftar.length ? (() => { const CW = cekWadahRak(s); const nA = CW.daftar.filter((x) => x.aktif && x.dicek).length;
      return h`<div class="baris-cek-wadah" data-k="cek-wadah-baris"><div class="kaca-btn kecil ${CW.nAktif && nA >= CW.nAktif ? 'aktif' : ''}" data-aksi="bukaCekWadah" data-k="cek-wadah-btn">Cek wadah · ${nA}/${CW.nAktif} hari ini</div><span class="ket">tutup toko: sesuai · lupa isi ulang · dikosongkan</span></div>`; })() : '';
    if (!daftar.length) return h`${kartuPT}${pitaWadah}${tombolCek}<div class="pita-info">${s.jalur === 'sering' ? (s.pelanggan ? ntTampil(s.pelanggan) + ' belum punya kebiasaan belanja 90 hari terakhir' : 'Belum ada yang laku 28 hari terakhir') : s.jalur === 'wadah' ? 'Belum ada wadah yang diberi harga jual — ketuk "Atur harga jual wadah" di atas.' : 'Belum ada barang berharga di jalur ini — isi harganya di Katalog'}</div>`;
    // isi gambar = sisa relatif terhadap yang paling banyak DI KELOMPOKNYA (wadah literan memakai isinya sendiri, bukan perbandingan)
    const teksSisa = (c) => String(c.sisaTeks).replace(/^(\d+)\.(\d)/, '$1,$2');   // 13.5 karung → 13,5 karung (angka lain di chip sudah berkoma)
    const satuChip = (c, penuh, i) => h`<div class="chip ${s.pilih && s.pilih.kunci === c.kunci && s.pilih.jalur === c.jalur && (s.pilih.berat || 0) === (c.berat || 0) ? 'dipilih' : ''} ${c.sisa <= 0 && !c.tanpaBatas ? 'habis' : c.sisa <= 2 && !c.tanpaBatas ? 'kurang' : ''} ${c.wadah && c.wadah.diketahui && c.wadah.perluIsi ? 'isi-ulang' : ''}"
        data-k="chip-${s.jalur}-${c.jalur}-${c.kunci}-${c.berat || ''}" style="--urut: ${Math.min(i, 14)};"
        data-aksi="${s.jalur === 'sering' ? 'sering' : 'chip'}" data-id="${c.id || ''}" data-jalur="${c.jalur}" data-kunci="${c.kunci}" data-berat="${c.berat || ''}">
      <div class="teks-chip">
        <div class="nama">${c.nama}</div>
        <div class="rinci">${c.ukuran}${c.keterangan ? ' · ' + c.keterangan : ''}</div>
        <div class="harga">${RP(c.hargaTingkat || c.harga)}<span class="satuan">/${c.satuan}</span></div>
        ${c.tingkatNama ? h`<div class="stok tingkat-ket">${c.tingkatNama}${c.hargaTingkat !== c.harga ? ' · eceran ' + RP(c.harga) : ''}</div>` : ''}
        <div class="stok">${c.sisa <= 0 && !c.tanpaBatas ? 'habis' : teksSisa(c)}${c.dipegang > 0 ? ' · ' + (c.jalur === 'kemasan' ? c.dipegang + ' unit' : c.jalur === 'wadah' ? c.dipegang + ' lembar' : DESIMAL(c.dipegang) + ' kg') + ' dipegang struk lain' : ''}</div>
        ${c.wadah ? h`<div class="stok wadah-ket">${!c.wadah.diketahui ? 'wadah belum ditandai isi ulang' : c.wadah.perluIsi ? 'WADAH ±' + DESIMAL(c.wadah.sisaKg) + ' kg — ISI ULANG' : 'wadah ±' + DESIMAL(c.wadah.sisaKg) + ' kg'}</div>` : ''}
        ${c.wadah ? (() => { const { KT } = ingatRak('w|' + c.kunci + '|' + c.sisa, () => ({ KT: WB.wbKomposisiTurunan(c.kunci, s) }));   // 39b no. 29: sekali per rak
          // owner 23 Nov 2026 ("hapus catatan takar % … biar lebih hemat tata ruang"): kartu hanya menyebut TAKAR TERAKHIR (jam · oleh); komposisi % &
          // selisih wadah tidak lagi di kartu Jual — rinciannya tetap di Stok › Wadah literan
          return KT.terakhir && KT.terakhir.jam ? h`<div class="stok wadah-komposisi">takar terakhir ${KT.terakhir.jam}${KT.terakhir.oleh ? ' · ' + olehSingkat(KT.terakhir.oleh) : ''}</div>` : ''; })() : ''}
        ${c.jalur === 'wadah' ? h`<div class="stok ${c.modalAneh ? 'awas-teks' : ''}">${c.adaModal ? 'modal ' + RP(c.modal) + ' · margin ' + RP(c.harga - c.modal) + (c.modalAneh ? ' · PERIKSA' : '') : 'modal belum ada'}</div>` : ''}
      </div>
      <div class="gambar-chip">${mentah(gambarChipBarang(c, penuh))}</div>
    </div>`;
    const maks = (d) => Math.max(1, ...d.map((c) => c.sisa || 0));
    const dipilihChip = (c) => !!(s.pilih && s.pilih.kunci === c.kunci && s.pilih.jalur === c.jalur && (s.pilih.berat || 0) === (c.berat || 0));
    const satuKemasan = (g, i) => {
      const pilih = g.daftar.find(dipilihChip) || null; const ada = g.daftar.filter((c) => c.sisa > 0 || c.tanpaBatas); const wakil = pilih || ada[0] || g.daftar[0];
      const tingkat = g.daftar.find((c) => c.tingkatNama); const pegang = g.daftar.filter((c) => c.dipegang > 0);
      return h`<div class="kartu-kemasan ${pilih ? 'dipilih' : ''} ${ada.length ? '' : 'habis'}" data-k="km-${g.k}" style="--urut: ${Math.min(i, 14)};">
        <div class="km-kepala"><div class="km-nama"><div class="nama">${g.judul}</div><div class="rinci">${g.daftar.map((c) => String(c.ukuranKg).replace('.', ',')).join(' · ')} kg${ada.length ? '' : ' · semua habis'}</div></div>
          <div class="gambar-chip">${mentah(gambarChipBarang(wakil, maks(g.daftar)))}</div></div>
        <div class="km-ukuran" data-k="kmu-${g.k}">${g.daftar.map((c, j) => h`<div class="km-uk ${dipilihChip(c) ? 'dipilih' : ''} ${c.sisa <= 0 && !c.tanpaBatas ? 'habis' : c.sisa <= 2 && !c.tanpaBatas ? 'kurang' : ''}" style="--urut-uk: ${j};"
            data-k="chip-kemasan-${c.jalur}-${c.kunci}-${c.berat || ''}" data-aksi="chip" data-id="${c.id || ''}" data-jalur="${c.jalur}" data-kunci="${c.kunci}" data-berat="${c.berat || ''}">
          <b class="km-kg">${String(c.ukuranKg).replace('.', ',')} kg</b><span class="harga">${RP(c.hargaTingkat || c.harga)}</span><span class="stok">${c.sisa <= 0 && !c.tanpaBatas ? 'habis' : c.sisaTeks}</span></div>`)}</div>
        ${tingkat ? h`<div class="stok tingkat-ket">${tingkat.tingkatNama}${tingkat.hargaTingkat !== tingkat.harga ? ' · harga khusus pembeli ini' : ''}</div>` : ''}
        ${pegang.length ? h`<div class="stok">${pegang.map((c) => String(c.ukuranKg).replace('.', ',') + ' kg: ' + c.dipegang + ' unit').join(' · ')} dipegang struk lain</div>` : ''}
        ${(() => { const B = g.daftar.map((c) => belahChip(c, g.daftar)).filter(Boolean); if (!B.length) return '';   // belah kemasan (owner 10 Des 2026)
          const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'adukan');
          return h`<div class="km-belah" data-k="km-belah-${g.k}">${B.map((b, j) => (tb.boleh ? h`<div class="kaca-btn kecil emas" style="--urut-uk: ${j};" data-k="belah-${b.kecil}" data-aksi="belah" data-kecil="${b.kecil}" data-besar="${b.kunci}">${String(b.ukuranKecil).replace('.', ',')} kg habis · <b>${AD.belahJudul(b)}</b> <span class="ket">${AD.belahKet(b)}</span></div>`
            : h`<div class="kaca-btn kecil mati" data-k="belah-${b.kecil}" data-aksi="tombolMati" data-kal="${tb.kalimat}">${String(b.ukuranKecil).replace('.', ',')} kg habis · ${AD.belahJudul(b)}</div>`))}</div>`; })()}
      </div>`;
    };
    const kelompok = s.jalur !== 'sering' && rak.kelompok && rak.kelompok[s.jalur] ? rak.kelompok[s.jalur].map((g) => Object.assign({}, g, { daftar: jbSaringRak(g.daftar, jenisAktif) })).filter((g) => g.daftar.length)
      .map((g) => (s.jalur === 'karung' ? Object.assign(g, { daftar: L.habisDiBelakang(g.daftar, ada1) }) : g)) : null;
    // owner 23 Nov 2026: Kemasan = satu kartu per NAMA (mis. Kembang), pilihan ukuran di dalamnya — tiap tombol ukuran = ketukan chip yang sama (harga & sisa
    // per ukuran tetap terlihat, ukuran habis tetap tampak habis). Semua perangkat (HP, Mac, tablet).
    if (kelompok && s.jalur === 'kemasan') return h`${barisJenis}<div class="rak-kemasan" data-k="rak-kemasan-nama">${L.habisDiBelakang(kelompok, (g) => g.daftar.some(ada1)).map((g, i) => satuKemasan(g, i))}</div>`;
    if (kelompok) return h`${barisJenis}${kelompok.map((g) => h`<div class="kelompok-rak" data-k="kel-${s.jalur}-${g.k}"><div class="judul-kelompok"><span>${g.judul}</span><span class="ket">${g.daftar.length} barang · termurah dulu</span></div>
      <div class="rak-chip">${g.daftar.map((c, i) => satuChip(c, maks(g.daftar), i))}</div></div>`)}`;
    return h`${kartuPT}${pitaWadah}${barisJenis}${tombolCek}<div class="rak-chip" data-k="rak-${s.jalur}">${daftar.map((c, i) => satuChip(c, maks(daftar), i))}</div>`;
  }

  // 1 Okt (sapuan sesudah #84): ketukan di dalam lembar yang DITOLAK (kabarAwas) dulu cuma tergambar di kotak kabar atas layar — di HP tertutup lembar,
  // layar diam. Lembar yang tombolnya bisa menolak menggambar kalimatnya sendiri, dekat tombol itu (pola lembar retur).
  // paket B (2 Des 2026): + 'Sedang menyimpan…' (tanpa merah) — di HP lembar menutupi kotak kabar atas; ketukan di lembar harus terlihat berjalan
  const pitaTolak = (s, k) => (s.kabar && (s.kabarAwas || s.kabar === KABAR_MENYIMPAN) ? h`<div class="pita-info ${s.kabarAwas ? 'awas' : ''}" data-k="kabar-${k}">${s.kabar}</div>` : '');
  // B2 (owner 17 Nov 2026): bukan-owner yang boleh bon → minta persetujuan owner; pita menyebut permintaan terakhir (menunggu / ditolak + alasannya)
  const pitaMintaKredit = (s, bonN) => {
    const a = opsi.akun ? opsi.akun() : null; const tb = tombolAkun(a, 'jualBon'); const mb = bolehMintaOwner(a) || {};
    if (!tb.boleh || !mb.boleh) return h`<div class="kaca-btn mati" data-aksi="tombolMati" data-kal="${(!tb.boleh ? tb.kalimat : mb.kalimat) || tombolLuarKisi(a).kalimat}">Minta persetujuan owner</div>`;
    const m = FK.fkMintaTerakhir(a, s.pelanggan); const tunggu = m && (m.status || 'menunggu') === 'menunggu' && Math.round(Number(m.nominal) || 0) === Math.round(bonN);
    const tolak = m && m.status === 'ditolak' ? h`<div class="ket awas-teks" data-k="kredit-ditolak">permintaan ${RP(m.nominal)} DITOLAK owner${m.alasanTolak ? ': ' + m.alasanTolak : ''}</div>` : '';
    return tunggu ? h`${tolak}<div class="pita-info" data-k="kredit-menunggu">Menunggu owner — permintaan bon ${RP(bonN)} terkirim ${m.jam || ''}. Nota bisa dicatat begitu owner menyetujui (parkir dulu kalau ada pembeli lain).</div>`
      : h`${tolak}<div class="kaca-btn putus" data-aksi="mintaKredit" data-k="minta-kredit">Minta persetujuan owner · bon ${RP(bonN)}</div>`;
  };
  function gambarLembar(s, rak, t, info, muncul) {
    const sumber = sumberData();
    if (!s.lembar || s.lembar === 'keranjang') return '';
    const L1 = h`<div class="lembar tirai" data-k="tirai" data-aksi="tutup"></div>`;
    const kepala = (judul, ket) => h`<div style="display: flex; justify-content: space-between; align-items: baseline;"><span class="judul">${judul}</span><span class="ket" style="cursor: pointer; text-decoration: underline;" data-aksi="tutup">tutup</span></div>${ket ? h`<div class="ket">${ket}</div>` : ''}`;
    const tuts = (aksiMasuk, label) => h`<div class="tuts">${TUTS.map((k) => h`<div class="k ${/^\d$/.test(k) ? '' : 'f'}" data-aksi="tuts" data-t="${k}">${k}</div>`)}${aksiMasuk ? h`<div class="k f aksi" style="grid-column: span 4;" data-aksi="${aksiMasuk}">${label}</div>` : ''}</div>`;
    if (s.lembar === 'jumlah' && s.pilih) {
      const c = s.pilih; const maks = L.maksUntuk(c);
      const preset = c.jalur === 'karung' ? [1, 2, 5, 10] : c.jalur === 'kemasan' ? [1, 2, 3, 5] : c.jalur === 'repack' ? [5, 10, 20, 25] : c.jalur === 'wadah' ? [1, 2, 5, 10] : [1, 2, 5, 10];
      // 1 Okt: takaran / MASUKKAN yang DITOLAK (mis. "yang bebas dijual 3 L, diminta 5 L") dulu cuma tergambar di kotak kabar atas layar — di HP tertutup lembar ini,
      // jadi ketukannya terasa mati. Kalimat tolaknya digambar juga di dalam lembar, di bawah tombol takaran; kabar panel isi ulang (kabarW) sudah punya tempat sendiri.
      const kabarDiLembar = s.kabar && s.kabarAwas && !(s.kabarW && s.kabarW.teks === s.kabar) && s.kabarSB !== s.kabar ? s.kabar : '';   // 3c: kabar blok sisa buku punya pita sendiri
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala(c.nama + ' ' + c.ukuran, RP(c.hargaTingkat || c.harga) + '/' + c.satuan + (c.tingkatNama ? ' (' + c.tingkatNama + ')' : '') + ' · bebas dijual ' + (c.jalur === 'literan' && c.wadah && !WB.wbAktif(c.kunci) ? '(buku merek asal) ' : '') + (maks === null ? (c.tanpaBatas ? 'tidak dibatasi buku (hasil samping)' : '—') : DESIMAL(maks) + ' ' + c.satuan))}
        ${c.jalur === 'literan' && c.wadah ? panelIsiUlang(c.kunci, s, s, { lipat: true, akun: opsi.akun ? opsi.akun() : null }) : ''}
        ${c.jalur === 'wadah' ? h`<div class="ket ${c.modalAneh ? 'awas-teks' : ''}">${c.teksModal}</div>` : ''}
        ${(() => { const t = c.jalur === 'karung' ? L.sisaSetengahTeks(c) : ''; return t ? h`<div class="ket" data-k="sisa-setengah">${t}</div>` : ''; })()}
        ${c.sisa <= 0 && !c.tanpaBatas && ['karung', 'kemasan', 'repack', 'literan'].indexOf(c.jalur) >= 0 && !c.wadah ? (() => { const kunci = c.jalur === 'kemasan' ? 'M:' + c.kunci : 'K:' + c.kunci; const K = AR.arKeadaan(kunci);
          // owner 8 Des 2026 (3c): buku tinggal SISA (< 1 karung, di tumpukan gudang) → pindahkan ke wadah literan (taruh di belakang / tuang) supaya bukunya 0 — wadah-panel.js
          const SH = sisaPanelHabis(K, s, { akun: opsi.akun ? opsi.akun() : null });
          return h`<div class="pita-info" data-k="ar-${kunci}">${K.judul} habis${K.nol ? '' : ' (buku: sisa ' + K.sisaTeks + SH.saran + ')'} — mau diapakan?
            <div class="tombol-baris rapat">${(() => { const b = belahChip(c, rak.kemasan); if (!b) return '';   // belah kemasan (owner 10 Des 2026)
              const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'adukan');
              return tb.boleh ? h`<div class="kaca-btn aktif emas" data-k="lb-belah" data-aksi="belah" data-kecil="${b.kecil}" data-besar="${b.kunci}">${AD.belahJudul(b)} · ${AD.belahKet(b)}</div>` : h`<div class="kaca-btn mati" data-k="lb-belah" data-aksi="tombolMati" data-kal="${tb.kalimat}">${AD.belahJudul(b)}</div>`; })()}<div class="kaca-btn aktif" data-aksi="arIsi" data-kunci="${kunci}">Isi — ${K.jenis === 'kemasan' ? 'adukan' : 'barang masuk'}</div>${K.nol ? h`<div class="kaca-btn" data-aksi="arArsip" data-kunci="${kunci}">Arsipkan</div>` : ''}${K.bisaHapus ? h`<div class="kaca-btn ${s.arYakin === kunci ? 'awas' : 'putus'}" data-aksi="arHapus" data-kunci="${kunci}">${s.arYakin === kunci ? 'YAKIN hapus' : 'Hapus'}</div>` : ''}</div>
            ${SH.blok}
            <div class="ket" style="font-size: 10.5px;">Arsipkan = hilang dari Jual, katalog harga, label, dan katalog HP kasir; riwayat & laporan tetap. ${K.bisaHapus ? 'Hapus = belum pernah ada transaksinya, jadi cuma harga & setelannya yang dibuang.' : 'Pernah bertransaksi — tidak bisa dihapus, arsipkan saja.'}</div></div>`; })() : ''}
        ${(() => { const I = SK.skInfo(c); if (!I || !(c.sisa >= 1)) return ''; const nilai = I.dariKatalog ? I.harga25 : (L.angkaRupiah(s.setengahHarga) || I.usul);
          return h`<div class="kartu" data-k="setengah" style="gap: 6px;"><div class="label">Jual ½ karung · 25 kg</div>
            <div class="ket">1 × ${c.nama} 50 kg dipecah jadi 2 × 25 kg saat nota dicatat (modal dibagi dua, sisa 25 kg tampil sebagai kemasan 25 kg biasa)${I.dariKatalog ? ' · harga 25 kg dari katalog' : ' · harga 25 kg belum ada di katalog: usul ' + RP(I.usul) + ' (½ harga 50 kg) — ikut disimpan ke katalog'}</div>
            ${I.dariKatalog ? '' : h`<input class="ketik-nama" id="setengahHarga" type="text" inputmode="numeric" placeholder="${I.usul}" value="${s.setengahHarga || ''}" data-ketik="setengahKetik">`}
            <div class="kaca-btn aktif emas" data-aksi="setengah">JUAL ½ · ${RP(nilai)}</div></div>`; })()}
        ${c.jalur === 'repack' ? h`<div class="ket">Jadi produk apa (nama jual di nota) — kosong = nama mereknya</div><input class="ketik-nama" id="namaRepack" type="text" value="${s.namaRepack}" data-ketik="namaRepack" placeholder="${c.nama}">` : ''}
        <div class="tombol-baris">${preset.map((n) => h`<div class="kaca-btn" data-aksi="preset" data-n="${n}">${n} ${c.satuan}</div>`)}</div>
        ${kabarDiLembar ? h`<div class="pita-info awas" data-k="kabar-jumlah">${kabarDiLembar}</div>` : ''}
        <div class="label">Jumlah</div><div class="angka">${s.ketik || '0'} <span class="ket">${c.satuan}</span>${s.ketik ? h` <span class="ket">= ${RP((c.hargaTingkat || c.harga) * L.angkaKetik(s.ketik))}</span>` : ''}</div>
        ${c.jalur === 'repack' ? gambarRepackWadah(s) : ''}
        ${tuts('masukkan', 'MASUKKAN KE KERANJANG')}
      </div>`;
    }
    if (s.lembar === 'nego') {
      // owner 7 Okt (JS2-C "Buku Nego" + tangga): katalog → batas jatah orang ini → modal (modal hanya disebut ke owner); harga yang diketik langsung diputus
      const b = s.keranjang.find((x) => x.id === s.negoId); if (!b) return '';
      const a = opsi.akun ? opsi.akun() : null; const owner = !bukanOwner(a); const A = NG.ngAtur(); const jatah = NG.ngJatah(a, A);
      const modal = NG.ngModalSatuan(b.trx); const batas = NG.ngBatas(b.trx.hargaAsli, modal, jatah, A.langkah); const sat = '/' + b.trx.satuan;
      const ketik = L.angkaKetik(s.ketik); const p = ketik > 0 ? L.putusNego(SBN(), b.id, ketik) : null;
      const m = s.negoMinta && s.negoMinta.id === b.id && s.negoMinta.harga === ketik ? s.negoMinta : null; const mb = bolehMintaOwner(a) || {};
      const batasPakai = m && m.batas && m.batas < b.trx.hargaAsli ? m.batas : null;   // jatah 0 % → batas = katalog: bukan jalan keluar
      const tangga = 'katalog ' + RP(b.trx.hargaAsli) + sat + (modal === null ? ' · modal belum tercatat' : (owner ? ' · modal ' + RP(Math.round(modal)) + sat + (b.trx.bonusUnit ? ' (termasuk bonus)' : '') : '') + ' · jatah ' + (owner ? 'owner' : (a && a.nama) || 'akun ini') + ' ' + jatah + ' % margin' + (batas !== null ? ' → paling rendah ' + RP(batas) + sat : ''));
      const label = !p ? 'PAKAI HARGA INI' : p.status === 'minta' ? (mb.boleh ? 'MINTA OWNER ›' : 'PERLU OWNER — LIHAT PILIHANNYA ›') : p.status === 'katalog' ? 'KEMBALI KE HARGA KATALOG' : p.status === 'bawahModal' ? 'PAKAI — DI BAWAH MODAL' : NG.ngBolehPakai(p) ? 'PAKAI HARGA INI' : 'BELUM BISA — lihat kalimatnya';
      const kelas = !p ? '' : NG.ngBolehPakai(p) ? (p.status === 'bawahModal' ? 'awas' : 'emas') : 'awas';
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Nego ' + b.trx.label, 'harga sekarang ' + RP(b.trx.hargaSatuan) + sat + (b.trx.nego ? ' (' + (NG.NG_LABEL[b.trx.negoStatus] || 'nego') + ')' : '') + ' · ketik harga barunya')}
        <div class="ket" data-k="ng-tangga">${tangga}</div>
        ${(() => { const NC = NG.ngNaikCepat(b.trx, A); return NC.length ? h`<div class="tombol-baris rapat" data-k="ng-naik">${NC.map((x) => h`<div class="kaca-btn aktif" data-aksi="negoNaikCepat" data-harga="${x.harga}" data-k="ng-naik-${x.naik}">+${RP(x.naik)} → ${RP(x.harga)}${sat}</div>`)}</div>` : ''; })()}
        <div class="angka">${s.ketik ? RP(ketik) : 'Rp0'}</div>
        ${p ? h`<div class="pita-info ${kelas}" data-k="ng-putus">${RP(p.harga)}${sat} · ${p.teks}</div>` : ''}
        ${p && owner ? gambarHetNego(b.trx, p.harga) : ''}
        ${p && p.dibawahModal && NG.ngBolehBawahModal(a, A) ? h`<input class="ketik-nama" id="negoAlasan" type="text" value="${s.negoAlasan}" data-ketik="negoAlasan" placeholder="Alasan di bawah modal, mis. karung sobek (wajib, tercatat di nota)">` : ''}
        ${m ? h`<div class="kartu" data-k="ng-minta" style="gap: 6px;"><div class="ket">${mb.boleh ? 'Harga nota tetap ' + RP(b.trx.hargaSatuan) + sat + ' sampai owner menyetujui. Pembeli menunggu? ' + (batasPakai ? 'Pakai batas jatah dulu, parkir' : 'Parkir') + ' struk ini, atau owner yang mencatat nota ini.'
            : 'Harga nota tetap ' + RP(b.trx.hargaSatuan) + sat + '. Yang bisa sekarang: ' + (batasPakai ? 'pakai batas jatah, ' : '') + 'parkir struk ini sampai owner datang, atau owner yang mencatat nota ini.'}</div>
          <div class="tombol-baris rapat">${batasPakai ? h`<div class="kaca-btn aktif" data-aksi="pakaiBatasNego">PAKAI BATAS ${RP(batasPakai)}</div>` : ''}<div class="kaca-btn" data-aksi="parkir" data-k="ng-parkir">PARKIR STRUK</div>${mb.boleh ? h`<div class="kaca-btn aktif emas" data-aksi="mintaOwnerNego">MINTA OWNER</div>` : h`<div class="kaca-btn mati" data-aksi="tombolMati" data-kal="${mb.kalimat || ''}">MINTA OWNER</div>`}</div>
          ${mb.boleh ? '' : h`<div class="ket awas-teks" style="font-size: 11px;">${mb.kalimat || ''}</div>`}</div>` : ''}
        ${pitaTolak(s, 'nego')}
        ${tuts('terapkanNego', label)}
        ${owner ? h`<div class="ket" style="text-align: center; cursor: pointer; text-decoration: underline;" data-aksi="bukaBukuNego">buku nego hari ini ›</div>` : ''}
      </div>`;
    }
    if (s.lembar === 'bonus') return gambarLembarBonus(s, L1, muncul, kepala, tuts);
    if (s.lembar === 'kantong') return gambarLembarKantong(s, L1, muncul, kepala);
    if (s.lembar === 'bukuNego') return gambarBukuNego(s, L1, muncul, kepala);
    if (s.lembar === 'potongan') {
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Potongan nota', 'nominal, dipotong dari subtotal ' + RP(t.subtotal))}
        <div class="angka">${s.ketik ? RP(L.angkaKetik(s.ketik)) : 'Rp0'}</div>
        ${tuts('terapkanPotongan', 'PAKAI POTONGAN')}
        ${t.potongan ? h`<div class="kaca-btn putus" data-aksi="hapusPotongan">hapus potongan ${RP(t.potongan)}</div>` : ''}
      </div>`;
    }
    if (s.lembar === 'pelanggan') {
      const daftar = L.daftarPelanggan(s.cariPelanggan);
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Siapa pembelinya?', 'nama dari catatan penjualan & kartu pelanggan toko')}
        ${s.tk && s.tk.jenis === 'nfc' && s.tk.mode === 'daftar' ? h`<div class="pita-info emas" data-k="pita-tk-kartu" style="display: flex; justify-content: space-between; gap: 8px; align-items: center; flex-wrap: wrap;"><span>Kartu <b>${TK.tkRingkasKode(s.tk.kode)}</b> belum dikenal — pilih pemiliknya di bawah, atau ketik nama baru lalu Enter (sekali saja)</span><span class="kaca-btn" data-aksi="tkBatal">Batal</span></div>` : ''}
        <input class="ketik-nama" id="cariPelanggan" type="text" value="${s.cariPelanggan}" data-ketik="cariPelanggan" data-enter="enterPelanggan" placeholder="Ketik namanya — Enter untuk memakai nama baru">
        ${s.pelanggan ? h`<div class="kaca-btn putus" data-aksi="lepasPelanggan">Tanpa nama</div>` : ''}
        <div class="daftar-nama">${daftar.map((o) => h`<div class="baris-nama ${o.sisaBon > 0 ? 'berutang' : ''}" data-aksi="pilihPelanggan" data-nama="${o.nama}">
          <span>${o.tampil || o.nama}${o.terdaftar ? ' ✓' : ''}${o.tingkat ? h` <span class="pil tingkat-pil">${o.tingkat}</span>` : ''}</span><span class="ket">${o.sisaBon > 0 ? 'bon ' + RP(o.sisaBon) + (o.umurHari ? ' · ' + o.umurHari + ' hari' : '') : o.lebih > 0 ? ringkasLebih({ uang: o.lebihUang, hapus: o.lebihHapus }) : o.kali + '× belanja'}</span></div>`)}
        ${daftar.length ? '' : h`<div class="ket">Belum ada nama itu — tekan Enter untuk memakai nama baru.</div>`}
      </div>`;
    }
    if (s.lembar === 'retur') {
      const n = RT.notaDitunjuk(s);
      if (!n || n.hilang || !n.d.ok) return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">${kepala('Retur', 'nota ini tidak bisa ditunjuk lagi')}<div class="pita-info awas">${!n || n.hilang ? 'Nota tidak ditemukan lagi — dibatalkan, dikoreksi, atau dihapus.' : n.d.sebab}</div></div>`;
      const d = n.d; const tukar = !d.bon && s.rtPenyelesaian === 'tukar';
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Retur · ' + n.teks, 'nota ' + (d.bon ? 'BON ' : '') + tanggalPendek(n.t.tanggal) + (n.t.namaPelanggan ? ' · ' + n.t.namaPelanggan : '') + ' · boleh kembali ' + DESIMAL(d.sisa) + ' ' + d.satuan + (d.sudahDiretur ? ' (' + DESIMAL(d.sudahDiretur) + ' sudah diretur)' : ''))}
        <div class="ket">Harga ${d.bon ? 'ditagih' : 'dibayar'} per ${d.satuan}: ${RP(d.perSatuan)} — dari ${d.dasar}${d.bon && n.t.pembulatan > 0 ? ' · pembulatan bon ' + RP(n.t.pembulatan) + ' ikut dipotong bila sisa nota kembali semua' : ''}</div>
        ${n.t.jenis === 'kemasan' && d.satuan === 'unit' ? h`<div class="tombol-baris" data-k="rt-per-kg"><div class="kaca-btn ${n.perKg ? '' : 'aktif'}" data-aksi="rtPerKg" data-v="0">Utuh · per unit</div><div class="kaca-btn ${n.perKg ? 'aktif' : ''}" data-aksi="rtPerKg" data-v="1">Sudah dibuka · per kg</div></div>` : ''}
        <div class="label">${n.perKg ? 'Berapa kg yang kembali (kemasan ' + DESIMAL(n.uk) + ' kg sudah dibuka)' : 'Berapa ' + d.satuan + ' yang kembali' + (d.satuan === 'kg' ? ' (boleh sebagian)' : '')}</div>
        <div class="angka">${s.ketik || '0'} <span class="ket">${n.perKg ? 'kg' : d.satuan}</span>${n.nilai ? h` <span class="ket">= ${RP(n.nilai)}</span>` : ''}</div>
        ${tuts(null, '')}
        <div class="label">Barangnya boleh dijual lagi?</div>
        ${n.perKg ? h`<div class="pita-info" data-k="rt-dibuka-karantina">Kemasan yang sudah dibuka tidak dijual lagi sebagai kemasan → otomatis masuk <b>Karantina</b>; owner yang memutuskan nasibnya.</div>`
          : h`<div class="tombol-baris"><div class="kaca-btn ${s.rtKondisi === 'utuh' ? 'aktif' : ''}" data-aksi="rtKondisi" data-v="utuh">Layak → kembali ke stok</div><div class="kaca-btn ${s.rtKondisi === 'tidak_utuh' ? 'aktif' : ''}" data-aksi="rtKondisi" data-v="tidak_utuh">Rusak / ragu → Karantina</div></div>`}
        <div class="label">Alasan (wajib)</div>
        <div class="bendera">${RT.ALASAN_RETUR.map((a) => h`<span class="pil ${s.rtAlasan === a ? 'nyala' : ''}" data-aksi="rtAlasanChip" data-v="${a}">${a}</span>`)}</div>
        <input class="ketik-nama" id="rtAlasan" type="text" value="${s.rtAlasan}" data-ketik="rtAlasan" placeholder="atau tulis alasannya">
        ${d.bon ? h`<div class="pita-info" data-k="rt-bon">Nota BON ${n.bon.nama}: barang yang kembali MEMOTONG BON-nya (sisa bon sekarang ${RP(n.bon.sisa)}${n.nilai ? ', sesudah retur ' + RP(n.bon.sisa - n.nilai) : ''}) — tidak ada uang keluar laci. Tukar barang = dua langkah: catat retur ini, lalu jual penggantinya seperti biasa.</div>` : h`<div class="label">Diselesaikan dengan</div>
        <div class="tombol-baris"><div class="kaca-btn ${tukar ? '' : 'aktif'}" data-aksi="rtPenyelesaian" data-v="refund">Uang kembali</div><div class="kaca-btn ${tukar ? 'aktif' : ''}" data-aksi="rtPenyelesaian" data-v="tukar">Tukar barang</div></div>`}
        ${d.bon ? '' : tukar ? h`<div class="pita-info">Tukar: nilai ${RP(n.nilai)} dipotong dari keranjang pengganti. Retur + penjualan penggantinya dicatat BERSAMA saat nota dicatat — tidak bisa bon, tidak bisa bayar sebagian.</div>`
          : h`<div class="ket" style="cursor: pointer; text-decoration: underline;" data-aksi="rtTimpa">${s.rtTimpa ? 'pakai hitungan sistem ' + RP(n.nilai) : 'kembalikan LEBIH KECIL dari hitungan sistem?'}</div>
            ${s.rtTimpa ? h`<input class="ketik-nama" id="rtNominal" type="text" inputmode="numeric" value="${s.rtNominal}" data-ketik="rtNominal" placeholder="uang yang dikembalikan (Rp), paling banyak ${RP(n.nilai)}"><input class="ketik-nama" id="rtAlasanTimpa" type="text" value="${s.rtAlasanTimpa}" data-ketik="rtAlasanTimpa" placeholder="kenapa lebih kecil (wajib, jejak permanen)">` : ''}`}
        ${pitaTolak(s, 'retur')}
        ${!d.bon && !tukar && !s.rtTimpa && n.nilai && RT.uangKembaliBulat(n.nilai) !== n.nilai ? h`<div class="ket" data-k="rt-bulat">uang kembali dibulatkan ke bawah ke Rp500: ${RP(n.nilai)} → <b>${RP(RT.uangKembaliBulat(n.nilai))}</b> · ${RP(n.nilai - RT.uangKembaliBulat(n.nilai))} tetap di laci</div>` : ''}
        <div class="utama" data-aksi="catatRetur">${d.bon ? 'CATAT RETUR · bon dipotong ' + RP(n.nilai) : tukar ? 'IKAT KE KERANJANG · pilih penggantinya' : 'CATAT RETUR · uang keluar ' + RP(s.rtTimpa ? L.angkaRupiah(s.rtNominal) : RT.uangKembaliBulat(n.nilai))}</div>
      </div>`;
    }
    if (s.lembar === 'returTanpa') {
      const D = RT.daftarBarangRetur(); const B = RT.barangReturDipilih(s); const tukar = s.rtPenyelesaian === 'tukar'; const daftar = s.rtJenis === 'kemasan' ? D.kemasan : D.karung;
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Retur tanpa nota', 'ketik tangan — tidak ada nota yang menghitungkan nilainya')}
        <div class="tombol-baris"><div class="kaca-btn ${s.rtJenis === 'karung' ? 'aktif' : ''}" data-aksi="rtJenis" data-v="karung">Karung</div><div class="kaca-btn ${s.rtJenis === 'kemasan' ? 'aktif' : ''}" data-aksi="rtJenis" data-v="kemasan">Kemasan</div></div>
        <div class="bendera">${daftar.map((x) => h`<span class="pil ${s.rtBarang === x.kunci ? 'nyala' : ''}" data-aksi="rtBarang" data-k="${x.kunci}">${x.nama}</span>`)}</div>
        ${B ? h`<div class="ket">${B.nama}: ${eraBerAcara() ? 'sejak tutup buku ' + eraBerAcara() + ' ' : 'pernah '}terjual ${DESIMAL(B.terjual)} ${B.satuan}, sudah diretur ${DESIMAL(B.diretur)}</div>` : h`<div class="ket">pilih barangnya</div>`}
        <div class="label">Berapa ${B ? B.satuan : ''} yang kembali</div>
        <div class="angka">${s.ketik || '0'} <span class="ket">${B ? B.satuan : ''}</span></div>
        ${tuts(null, '')}
        <div class="label">Barangnya boleh dijual lagi?</div>
        <div class="tombol-baris"><div class="kaca-btn ${s.rtKondisi === 'utuh' ? 'aktif' : ''}" data-aksi="rtKondisi" data-v="utuh">Layak → kembali ke stok</div><div class="kaca-btn ${s.rtKondisi === 'tidak_utuh' ? 'aktif' : ''}" data-aksi="rtKondisi" data-v="tidak_utuh">Rusak / ragu → Karantina</div></div>
        <div class="label">Alasan (wajib)</div>
        <div class="bendera">${RT.ALASAN_RETUR.map((a) => h`<span class="pil ${s.rtAlasan === a ? 'nyala' : ''}" data-aksi="rtAlasanChip" data-v="${a}">${a}</span>`)}</div>
        <input class="ketik-nama" id="rtAlasan" type="text" value="${s.rtAlasan}" data-ketik="rtAlasan" placeholder="atau tulis alasannya">
        <div class="label">Diselesaikan dengan</div>
        <div class="tombol-baris"><div class="kaca-btn ${tukar ? '' : 'aktif'}" data-aksi="rtPenyelesaian" data-v="refund">Uang kembali</div><div class="kaca-btn ${tukar ? 'aktif' : ''}" data-aksi="rtPenyelesaian" data-v="tukar">Tukar barang</div></div>
        ${tukar ? h`<div class="label">Harga yang dulu dibayar (wajib)</div><input class="ketik-nama" id="rtNominal" type="text" inputmode="numeric" value="${s.rtNominal}" data-ketik="rtNominal" placeholder="Rp, menurut pembeli"><div class="pita-info" data-k="rt-tukar-tanpa">Sesudah ini pilih barang penggantinya di keranjang, dijual seperti biasa. Aplikasi yang menghitung <b>pembeli menambah</b> atau <b>toko mengembalikan</b>. Retur baru tercatat saat notanya dicatat.</div>`
          : h`<input class="ketik-nama" id="rtNominal" type="text" inputmode="numeric" value="${s.rtNominal}" data-ketik="rtNominal" placeholder="uang yang dikembalikan (Rp) — wajib">`}
        ${pitaTolak(s, 'retur')}
        <div class="utama ${s.rtYakin ? 'pegas' : ''}" data-aksi="catatReturTanpa">${s.rtYakin ? 'YA, MEMANG BENAR — ' + (tukar ? 'IKAT KE KERANJANG' : 'CATAT') : tukar ? 'IKAT KE KERANJANG · pilih penggantinya' : 'CATAT RETUR · uang keluar ' + RP(L.angkaRupiah(s.rtNominal))}</div>
      </div>`;
    }
    if (s.lembar === 'pengganti') {
      const calon = RT.calonPengganti(s.rtPengganti, s.sekarang || new Date()); const y = RT.returYatim().find((x) => x.id === String(s.rtPengganti));
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Pengganti sudah tercatat', y ? 'tukar ' + tanggalPendek(y.tanggal) + ' ' + y.jam + ' · ' + y.barang + ' · ' + y.teks : 'retur tidak ditemukan')}
        ${pitaTolak(s, 'pengganti')}<div class="ket">Penjualan mana yang PENGGANTINYA? Memilih = pengganti tukar ini dianggap SUDAH BENAR walau nilainya berbeda. Penjualannya tidak diubah — tandanya disimpan di dokumen retur.</div>
        <div class="kartu daftar-nota">${calon.map((c) => h`<div class="baris-nota" data-aksi="tkSudahPilih" data-id="${c.id}" data-k="c-${c.id}"><div class="atas"><span><b>${c.teks}</b>${c.nama ? ' · ' + c.nama : ''}${c.sudahTertaut ? ' · sudah tertaut' : ''}</span><span class="n">${RP(c.hargaTotal)}</span></div><div class="ket">${tanggalPendek(c.tanggal)} ${c.jam}</div></div>`)}${calon.length ? '' : h`<div class="ket" style="padding: 10px 4px;">Tidak ada penjualan sejak tanggal tukar yang bisa jadi penggantinya — pakai "catat penggantinya".</div>`}</div>
      </div>`;
    }
    if (s.lembar === 'karcis') {
      const KCn = KC.daftarKarcis(s.sekarang || new Date()); const KH = KC.hitungKarcis(s); const T = s.karcis ? KC.tebakanKarcis(KC.nominalKarcis(s.karcis).nominal) : []; const R = KC.riwayatRinci(hariIniIso(s.sekarang || new Date()));
      // putaran 25b: batalkan karcis kasir darurat yang salah ketik — tombol di tiap karcis antrean + daftar tuts bernama kasir darurat hari ini; alasan wajib
      const KDH = KC.karcisDaruratHari(s.sekarang || new Date()).filter((x) => !KCn.daftar.some((k) => k.id === x.id));
      const pilBatal = (id) => h`<span class="pil awas" data-aksi="kcBatalBuka" data-id="${id}" data-k="kcbb-${id}" style="margin-left: 6px;">batalkan</span>`;
      const formBatal = (x) => s.kcBatal && s.kcBatal.id === String(x.id) ? h`<div class="kartu awas" data-k="kcb-${x.id}" style="gap: 6px; margin: 2px 0 8px;"><div class="k2">Batalkan ${x.teks} · ${RP(x.nominal)} (${tanggalPendek(x.tanggal)} ${x.jam})? Barisnya TIDAK dihapus — ditandai dibatalkan, sama dengan sistem lama; omzet & uang laci hari itu turun ${RP(x.nominal)}.</div>
        <input class="ketik-nama" id="kcBatalAlasan" type="text" value="${s.kcBatal.alasan || ''}" data-ketik="kcBatalAlasan" placeholder="Alasan (wajib) — mis. salah ketik, harusnya 39.000">
        ${pitaTolak(s, 'kcbatal')}<div class="tombol-baris"><div class="kaca-btn putus" data-aksi="kcBatalSimpan">Batalkan karcis ini</div><div class="kaca-btn" data-aksi="kcBatalTutup">tidak jadi</div></div></div>` : '';
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Karcis kasir', KCn.daftar.length ? KCn.nKarcis + ' karcis · ' + KCn.nRapikan + ' perlu dirapikan' : 'antrean kosong')}
        ${s.kcBatal ? '' : pitaTolak(s, 'karcis')}
        ${s.karcis ? h`<div class="pita-info emas">${s.karcis.jenisAsal === 'karcis' ? 'Merinci karcis' : 'Merapikan nota'} ${KC.kcEkor(s.karcis.id)} · ${KH && KH.N.diubah ? RP(KH.N.asli) + ' → ' + RP(KH.nominal) : RP(s.karcis.nominal)} · ${tanggalPendek(s.karcis.tanggal)} ${s.karcis.jam}${s.karcis.oleh ? ' · oleh ' + s.karcis.oleh : ''} — ${KH.teks}</div>
          <div class="label">Tebakan dari katalog · sekali ketuk mengisi keranjang</div>
          ${T.length ? h`<div class="bendera">${T.map((t, i) => h`<span class="pil ${t.tepat ? '' : 'awas'}" data-aksi="karcisTebak" data-i="${i}">${t.label}</span>`)}</div>
          ${s.kcPilih ? h`<div class="pita-info emas" data-k="kc-pilih">Harga sama — yang mana? <div class="bendera">${(KC.tebakanKarcis(KC.nominalKarcis(s.karcis).nominal).find((t) => t.label === s.kcPilih.label) || s.kcPilih).pilihan.map((p, j) => h`<span class="pil" data-aksi="karcisTebak" data-i="${KC.tebakanKarcis(KC.nominalKarcis(s.karcis).nominal).findIndex((t) => t.label === s.kcPilih.label)}" data-j="${j}">${p.label}</span>`)}</div></div>` : ''}` : h`<div class="ket">Tidak ada tebakan pas dari katalog — kemungkinan ada harga nego di dalamnya. Pilih barangnya dari rak satu per satu; barang nego ketuk harganya.</div>`}
          <div class="tombol-baris"><div class="kaca-btn" data-aksi="tutup">ke rak ›</div><div class="kaca-btn putus" data-aksi="karcisLepas">lepas karcis</div></div>` : ''}
        <div class="label">Antrean · ketuk untuk merinci</div>
        <div class="kartu daftar-nota">${KCn.daftar.map((k) => tolakKunciTanggal(k.tanggal, '') ? h`<div class="baris-nota tak-bisa" data-aksi="kpKeCocok" data-k="kc-${k.id}"><div class="atas"><span><b>${k.teks}</b>${k.nama ? ' · ' + k.nama : ''}</span><span class="n">${RP(k.nominal)}</span></div><div class="ket">${tanggalPendek(k.tanggal)} ${k.jam} · ${tolakKunciTanggal(k.tanggal, '').split(' — ')[0]} — tidak bisa dirinci lagi; ketuk untuk Cocokkan stok hari ini</div></div>` : h`<div class="baris-nota ${s.karcis && s.karcis.id === k.id ? 'dipilih' : ''}" data-aksi="karcisPilih" data-id="${k.id}" data-k="kc-${k.id}"><div class="atas"><span><b>${k.teks}</b>${k.nama ? ' · ' + k.nama : ''}</span><span class="n">${RP(k.nominal)}</span></div><div class="ket">${k.hariIni ? 'hari ini' : tanggalPendek(k.tanggal)} ${k.jam} · ${k.cara}${k.oleh ? ' · ' + k.oleh : ''}${k.jenisAsal === 'karcis' ? pilBatal(k.id) : ''}</div></div>${k.jenisAsal === 'karcis' ? formBatal(k) : ''}`)}${KCn.daftar.length ? '' : h`<div class="ket" style="padding: 10px 4px;">Semua karcis sudah dirinci.</div>`}</div>
        ${KDH.length ? h`<div class="label">Kasir darurat hari ini · barang dari tuts bernama — batalkan yang salah ketik</div><div class="kartu daftar-nota">${KDH.map((x) => h`<div class="baris-nota" data-k="kd-${x.id}" style="cursor: default;"><div class="atas"><span><b>${x.teks}</b>${x.nama ? ' · ' + x.nama : ''}</span><span class="n">${RP(x.nominal)}</span></div><div class="ket">${x.jam} · ${x.cara}${x.oleh ? ' · ' + x.oleh : ''}${pilBatal(x.id)}</div></div>${formBatal(x)}`)}</div>` : ''}
        ${R.length ? h`<div class="label">Rincian hari ini · tarik balik kalau keliru</div><div class="kartu daftar-nota">${R.map((r) => h`<div class="baris-nota" data-k="rr-${r.grupNota}" style="cursor: default;"><div class="atas"><span>${r.n} barang dari karcis ${KC.kcEkor(r.asliId)} · ${tanggalPendek(r.tanggal)} ${r.jam}${r.jamRinci ? ' · dirinci ' + r.jamRinci : ''}</span><span class="n">${RP(r.total)}</span></div>${tolakKunciTanggal(r.tanggal, '') ? h`<div class="kaca-btn putus" style="min-height: 32px; font-size: 11.5px; margin-top: 4px;" data-aksi="tunjukNota" data-id="${r.idPertama}">${tolakKunciTanggal(r.tanggal, '').split(' — ')[0]} — buat retur hari ini</div>` : r.utuh ? h`<div class="kaca-btn putus" style="min-height: 32px; font-size: 11.5px; margin-top: 4px;" data-aksi="urungRinci" data-g="${r.grupNota}" data-asli="${r.asliId}">tarik balik rincian ini</div>` : h`<div class="ket">sebagian sudah dikoreksi — tidak bisa ditarik balik utuh</div>`}</div>`)}</div>` : ''}
        <div class="ket">Rincian ditulis dengan tanggal & jam karcisnya; sisa yang belum terurai tetap jadi karcis (uang masuk tidak pernah hilang); karcis asli ditandai, tidak dihapus. Yang ditolak cuma barang melebihi uang yang masuk.</div>
      </div>`;
    }
    if (s.lembar === 'bayar' && s.karcis) {
      const k = s.karcis; const KH = KC.hitungKarcis(s); const N = KH.N; const dampak = KC.teksDampakNominal(k, s.cara, s.pelanggan);
      const bolehBon = tombolAkun(opsi.akun ? opsi.akun() : null, 'jualBon').boleh;
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-bayar-karcis">
        ${kepala(k.jenisAsal === 'karcis' ? 'Simpan rincian' : 'Simpan rapikan', 'karcis ' + KC.kcEkor(k.id) + ' · ' + tanggalPendek(k.tanggal) + ' ' + k.jam)}
        <div class="total"><span class="label">Uang yang masuk (karcis)${N.diubah ? h` <span class="ket">tadinya ${RP(N.asli)}</span>` : ''}</span><span class="n">${RP(KH.nominal)}</span></div>
        ${k.jenisAsal !== 'karcis' ? '' : N.sedangDiubah ? h`<div class="kartu" data-k="kc-nominal" style="gap: 6px;"><div class="label">Ubah nominal karcis · uang yang sebenarnya masuk</div>
          <input class="ketik-nama" id="kcNominal" type="text" inputmode="numeric" value="${k.nominalBaru}" data-ketik="kcNominal" placeholder="mis. 135000">
          <input class="ketik-nama" id="kcNominalAlasan" type="text" value="${k.alasanNominal || ''}" data-ketik="kcNominalAlasan" placeholder="Alasan (wajib) — mis. salah ketik, harusnya 135.000">
          <div class="ket ${N.diubah ? 'awas-teks' : ''}">${N.salah ? 'Ketik angkanya — nominal lama ' + RP(N.asli) + ' tetap dipakai sampai angkanya terbaca' : N.diubah ? dampak + '. Karcis lamanya ditandai, tidak dihapus.' : 'Masih sama dengan karcisnya (' + RP(N.asli) + ')'}</div>
          <div class="kaca-btn" data-aksi="kcNominalTutup" style="min-height: 34px; font-size: 12px;">tidak jadi ubah nominal</div></div>`
          : h`<div class="kaca-btn putus" data-aksi="kcNominalBuka" data-k="kc-nominal-buka" style="min-height: 34px; font-size: 12px;">ubah nominal karcis (uang yang masuk beda dari ketikan)</div>`}
        <div class="total"><span class="label">Barang di keranjang</span><span class="n" style="font-size: 20px;" data-gulir="${KH.total}">${RP(KH.total)}</span></div>
        <div class="pita-info ${KH.lebih ? 'awas' : KH.pas || KH.bon ? 'emas' : ''}" data-k="kc-pita">${KH.teks}${KH.bisaBon && !KH.bon && bolehBon ? h` <span class="pil" data-aksi="kcSisaBon" data-v="1" data-k="kc-sisa-bon">sisa ${RP(-KH.sisa)} jadi bon</span>` : ''}${KH.bon ? h` <span class="pil" data-aksi="kcSisaBon" data-v="0" data-k="kc-sisa-bon-lepas">bukan bon</span>` : ''}${KH.lebih && k.jenisAsal === 'karcis' ? h` <span class="pil" data-aksi="kcNominalBuka" data-n="${KH.total}" data-k="kc-nominal-pas">ubah nominal jadi ${RP(KH.total)}</span>` : ''}</div>
        ${KH.bon ? h`<div class="ket" data-k="kc-bon-arti">Laci${s.cara === 'QRIS' ? ' / QRIS' : ''} hari itu tetap ${RP(KH.nominal)} · omzet jadi ${RP(KH.total)} · bon ${s.pelanggan ? ntTampil(s.pelanggan) : 'pembeli'} bertambah ${RP(KH.bon)}. Struknya menyebut "BON — sebagian dibayar".</div>` : ''}
        <div class="label">Cara bayar waktu itu</div>
        <div class="tombol-baris">${[['Tunai', 'Tunai'], ['QRIS', 'QRIS'], ['Transfer', 'Transfer'], ['Kredit', 'Bon']].map(([c, nm]) => h`<div class="kaca-btn ${s.cara === c ? 'aktif' : ''} ${c === 'Kredit' && !tombolAkun(opsi.akun ? opsi.akun() : null, 'jualBon').boleh ? 'mati' : ''}" data-aksi="cara" data-cara="${c}">${nm}</div>`)}</div>
        <div class="kaca-btn" data-aksi="bukaPelanggan">${s.pelanggan ? ntTampil(s.pelanggan) : 'Nama pembeli' + (s.cara === 'Kredit' || KH.bon ? ' (wajib untuk bon)' : ' (boleh kosong)')}</div>
        ${pitaTolak(s, 'bayar-karcis')}
        <div class="utama ${KH.lebih || !s.keranjang.length || (KH.bon && !s.pelanggan) ? 'redup' : ''}" data-aksi="simpanRinci">${!s.keranjang.length ? 'Tambahkan barangnya dulu' : KH.lebih ? 'Kelebihan — betulkan dulu' : KH.bon && !s.pelanggan ? 'Isi nama pembeli untuk bonnya' : 'SIMPAN RINCIAN · ' + s.keranjang.length + ' barang' + (KH.bon ? ' · sisa ' + RP(KH.bon) + ' bon' : '')}</div>
        ${k.jenisAsal === 'karcis' ? h`<div class="kaca-btn putus" data-aksi="karcisPerbaiki" style="min-height: 36px; font-size: 12px;">hanya perbaiki cara bayar / nama${N.diubah ? ' / nominal' : ''} (barangnya belum diingat)</div>` : ''}
        <div class="ket" style="text-align: center;">${sumber.jenis === 'cadangan' ? 'SIMULASI — tidak ke Firestore' : 'bentuk dokumen sama dengan Rinci Darurat sistem lama; bisa ditarik balik ' + L.BATAS_URUNGKAN_DETIK + ' detik sesudahnya (atau dari daftar karcis)'}</div>
      </div>`;
    }
    if (s.lembar === 'antar' || s.lembar === 'antarTerima') return AP.gambarLembar(s, muncul, kepala, L1);   // B3: daftar Antar & tanda terima
    if (s.lembar === 'pesanan') return PP.gambarLembar(s, muncul, kepala, L1);   // B4: panel Pesanan
    if (s.lembar === 'cekWadah') {
      // putaran 39 (owner e): satu baris per wadah — aktif: buku ±kg, status cek hari ini (hasil · jam · siapa), tiga tombol; belum aktif: redup, "aktifkan dulu"
      const CW = cekWadahRak(s); const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'isiUlang'); const nA = CW.daftar.filter((x) => x.aktif && x.dicek).length;
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Cek wadah · tutup toko', CW.nAktif ? nA + ' dari ' + CW.nAktif + ' wadah aktif sudah dicek hari ini' : 'belum ada wadah yang punya buku sendiri')}
        <div class="ket">Sebelum toko tutup tiap kotak dicek: isinya <b>sesuai</b> bukunya, <b>lupa isi ulang</b> (isi ulangnya dicatat sesudah ini), atau <b>dikosongkan</b> (seluruh isi disisihkan ke karung wadah tanpa timbang). Jam & siapa yang mengecek ikut tercatat.</div>
        ${pitaTolak(s, 'cekWadah')}<div class="daftar-cek" data-k="daftar-cek">${CW.daftar.map((x) => h`<div class="baris-cek ${x.aktif ? '' : 'redup'} ${x.dicek ? 'dicek' : ''}" data-k="cw-${x.W}">
          <div class="atas"><span><b>${x.no} ${x.W}</b>${x.aktif ? ' · buku ±' + DESIMAL(x.bukuKg) + ' kg' : ''}</span><span class="ket ${x.dicek && x.hasil !== 'sesuai' ? 'awas-teks' : ''}">${x.dicek ? x.hasilTeks + ' · ' + x.jam + (x.oleh ? ' oleh ' + x.oleh : '') : x.aktif ? 'belum dicek' : 'belum aktif'}</span></div>
          ${x.aktif ? h`<div class="tombol-baris rapat">${WB.WB_CEK.map(([id, nm]) => { const yakin = id === 'kosong' && s.cwYakin === x.W; const teks = yakin ? 'YAKIN — kosongkan ±' + DESIMAL(Math.max(0, x.bukuKg)) + ' kg' : nm;
            return tb.boleh ? h`<div class="kaca-btn ${x.hasil === id ? 'aktif' : ''} ${yakin ? 'awas' : ''}" data-aksi="cwCatat" data-wadah="${x.W}" data-hasil="${id}">${teks}</div>` : h`<div class="kaca-btn mati" data-aksi="tombolMati" data-kal="${tb.kalimat}">${nm}</div>`; })}</div>`
            : h`<div class="ket">aktifkan dulu — wadah ini belum punya buku sendiri (Stok › Wadah literan)</div>`}
        </div>`)}${CW.daftar.length ? '' : h`<div class="ket" style="padding: 10px 4px;">Belum ada wadah literan yang diatur.</div>`}</div>
      </div>`;
    }
    if (s.lembar === 'struk') return gambarStruk(s, L1, muncul, kepala);
    if (s.lembar === 'aturStruk') return gambarAturStruk(s, L1, muncul, kepala);
    if (s.lembar === 'aturWadah') return gambarAturWadah(s, L1, muncul, kepala);
    if (s.lembar === 'tandaKenal') return gambarTandaKenal(s, L1, muncul, kepala);
    if (s.lembar === 'titipan') return gambarTitipan(s, L1, muncul, kepala);   // owner 26 Nov 2026: karcis ambil nanti
    if (s.lembar === 'ambil') return gambarAmbil(s, L1, muncul, kepala);
    if (s.lembar === 'bayar') {
      const tolak = L.alasanTolak(s); const bl = bonLamaKini(s, t);   // owner 16 Des 2026: bon lama dibayar sekalian
      const bonN = L.bonKeranjang(s, t); const kunciKredit = bonN > 0 && s.keranjang.length && s.pelanggan ? L.alasanKunciKredit(s, bonN) : null;   // B2: bayar kurang ikut batas
      return h`${L1}<div class="lembar ${muncul}" data-k="lembar-${s.lembar}">
        ${kepala('Bayar', s.keranjang.length + ' barang' + (s.pelanggan ? ' · ' + s.pelanggan : ''))}
        ${t.kredit ? h`<div class="ket">keranjang ${RP(t.subtotal - t.potongan)} − barang kembali (tukar) ${RP(t.kredit)}</div>` : ''}
        <div class="total"><span class="label">${t.dikembalikanToko ? 'Toko kembalikan' : t.kredit ? 'Pembeli bayar' : 'Ditagih'}</span><span class="n">${RP(t.dikembalikanToko || Math.max(0, t.total))}</span></div>
        ${t.ongkir ? h`<div class="ket" data-k="ongkir-tagih">termasuk ongkir antar ${RP(t.ongkir)}</div>` : ''}
        ${gambarHetBayar(s)}
        ${t.bulat ? h`<div class="ket">${t.dikembalikanToko ? 'dibulatkan ke bawah ke Rp500 — ' + RP(t.bulat) + ' tetap di laci' : 'termasuk pembulatan ke Rp500 ' + RP(t.bulat) + ' (' + (s.cara === 'Kredit' ? 'bon ikut dibulatkan' : 'tunai') + ')'}</div>` : ''}
        ${t.muka > 0 ? h`<div class="pita-info emas" data-k="uang-muka-tagih">uang muka pesanan ${RP(t.muka)} sudah masuk — yang dibayar sekarang <b>${RP(t.perlu)}</b>${t.dpSisa > 0 ? ' · sisa uang muka ' + RP(t.dpSisa) + ' tetap jadi saldo ' + ntTampil(s.pelanggan) : ''}${s.cara === 'Kredit' ? ' (bon ' + RP(t.perlu) + ')' : ''}</div>` : ''}
        <div class="tombol-baris">${[['Tunai', 'Tunai'], ['QRIS', 'QRIS'], ['Transfer', 'Transfer'], ['Kredit', 'Bon']].map(([c, nm]) => h`<div class="kaca-btn ${s.cara === c ? 'aktif' : ''} ${c === 'Kredit' && !tombolAkun(opsi.akun ? opsi.akun() : null, 'jualBon').boleh ? 'mati' : ''}" data-aksi="cara" data-cara="${c}">${nm}</div>`)}</div>
        ${s.cara === 'Tunai' && t.dikembalikanToko ? h`<div class="pita-info emas" data-k="tukar-kembalikan">Pengganti lebih murah dari barang yang kembali: ambil <b>${RP(t.dikembalikanToko)}</b> dari laci, kasih ke pembeli. Tidak ada uang yang diterima.</div>` : ''}
        ${s.cara === 'Tunai' && !t.dikembalikanToko ? h`
          <div class="label">Uang yang diterima — ketuk lembarannya</div>
          <div class="pecahan">${L.PECAHAN.map((p) => h`<div class="kaca-btn" data-aksi="pecahan" data-n="${p}">${p >= 1000 ? p / 1000 + ' rb' : p}</div>`)}<div class="kaca-btn aktif" data-aksi="uangPas">PAS</div></div>
          <div class="total"><span class="label">diterima ${t.uang ? h`<span class="ket" style="text-decoration: underline; cursor: pointer;" data-aksi="hapusUang">hapus</span>` : ''}</span><span class="n" style="font-size: 20px;" data-gulir="${t.uang}">${RP(t.uang)}</span></div>
          ${(bl && bl.bayar > 0 ? bl.kembalian : t.kembalian) ? h`<div class="total" data-k="kembalian"><span class="label">Kembalian</span><span class="n" style="font-size: 20px;" data-gulir="${bl && bl.bayar > 0 ? bl.kembalian : t.kembalian}">${RP(bl && bl.bayar > 0 ? bl.kembalian : t.kembalian)}</span></div>` : ''}
          ${t.sisaJadiBon && !(bl && bl.bayar > 0) ? h`<div class="pita-info awas">kurang ${RP(t.kurang)} — sisanya jadi bon atas nama ${s.pelanggan ? ntTampil(s.pelanggan) : '… (pilih nama pembelinya)'}. Yang kurang dicatat di buku bon, bukan ditolak, bukan dianggap lunas.</div>` : ''}
` : ''}
        ${s.cara === 'Transfer' ? h`<div class="pita-info" data-k="pita-transfer">Transfer = angka persis, masuk rekening usaha tanpa potongan — dicocokkan dengan mutasi rekening saat tutup hari.</div>` : ''}
        ${s.cara === 'QRIS' ? h`<div class="pita-info">QRIS = angka persis, tidak dibulatkan. Yang masuk rekening sudah dipotong MDR — catatan toko, tidak dicetak di struk.</div>` : ''}
        ${s.cara === 'Kredit' ? h`<div class="pita-info ${s.pelanggan ? '' : 'awas'}">Bon ${s.pelanggan ? 'atas nama ' + ntTampil(s.pelanggan) + (info && info.sisa > 0 ? ' — bon lama ' + RP(info.sisa) : info && info.lebih > 0 ? ' — ' + (info.lebihHapus > 0.5 ? 'sisa bon di bawah nol ' : 'kelebihan bayar ') + RP(info.lebih) + ' terpakai lebih dulu' : '') : 'harus ada nama pembelinya'}${info && info.batas ? ' · batas ' + RP(info.batas) + ' (' + FK.fkSumberBatas(info) + ')' : ''}</div>` : ''}
        ${kunciKredit && s.pelanggan ? h`<div class="pita-info awas">${kunciKredit}</div>${tombolLuarKisi(opsi.akun ? opsi.akun() : null).boleh ? h`<div class="kaca-btn putus" data-aksi="bukaKredit">Buka kredit SEKALI untuk nota ini (keputusan owner, tercatat)</div>` : pitaMintaKredit(s, bonN)}` : ''}
        ${!kunciKredit && bonN > 0 && s.pelanggan && FK.fkUsaha(s.pelanggan) ? h`<div class="ket" data-k="faktur-akan">jadi FAKTUR · jatuh tempo ${tanggalPendek(FK.fkTambahHari(hariIniIso(s.sekarang || new Date()), FK.fkTempo(s.pelanggan).hari))} · tempo ${FK.fkTempoTeks(FK.fkTempo(s.pelanggan))}</div>` : ''}
        ${s.kreditDibuka && s.cara === 'Kredit' ? h`<div class="ket">kredit dibuka sekali oleh owner — nota membawa tanda kreditDibukaOwner</div>` : ''}
        <div class="kaca-btn" data-aksi="bukaPelanggan">${s.pelanggan ? ntTampil(s.pelanggan) : 'Nama pembeli'}</div>
        ${bl ? gambarBonLama(s, t, bl) : ''}
        ${(() => { const C = s.pelanggan ? CP.capHitung(s.pelanggan) : null; if (!C) return '';   // owner 26 Nov 2026: cap langganan (cap-logika.js) — hadiahnya diberikan lewat jalan biasa, nota ini ditandai
          return h`<div class="ket" data-k="cap-bayar">${CP.capTeksBayar(C, Math.max(0, t.total))}</div>${C.tersedia > 0 || s.capTukar ? h`<div class="kaca-btn ${s.capTukar ? 'aktif' : ''}" data-aksi="capTandai" data-k="cap-tandai">${s.capTukar ? 'Hadiah cap DIBERIKAN di nota ini — ketuk untuk batal' : 'Tandai: hadiah cap diberikan di nota ini'}${C.hadiah ? ' · ' + C.hadiah : ''}</div>` : ''}`; })()}
        ${(() => { const ada = s.keranjang.some((b) => b.trx && (b.trx.jenis === 'karung' || b.trx.jenis === 'kemasan') && !b.trx.penggantiRetur); if (!ada || s.antar || s.tukar) return '';   // owner 26 Nov 2026: karcis ambil nanti
          return h`<div class="kaca-btn ${s.ambilNanti ? 'aktif' : ''}" data-aksi="ambilNantiSaklar" data-k="ambil-nanti">${s.ambilNanti ? 'DIAMBIL NANTI — karung & kemasan dititip di toko, struk = karcisnya · ketuk untuk batal' : 'Barang diambil nanti (titip di toko)'}</div>`; })()}
        ${AP.gambarBayar(s, t)}
        ${akunOwner() ? h`<div class="label">Dilayani</div><div class="bendera" data-k="dilayani">${[''].concat(daftarPelayan()).map((nm) => h`<span class="pil ${dilayaniSah() === nm ? 'nyala' : ''}" data-aksi="pilihDilayani" data-n="${nm}" data-k="dl-${nm || 'owner'}">${nm || namaOwner()}</span>`)}</div>${daftarPelayan().length ? '' : h`<div class="ket">Belum ada karyawan aktif — atur di Uang › Orang & upah.</div>`}` : ''}
        ${L.perluYakinLebih(s) ? h`<div class="kaca-btn awas" data-aksi="tkYakinLebih" data-k="tk-yakin-lebih">nilainya memang berubah</div>` : ''}
        ${pitaTolak(s, 'bayar')}${s.tembusTanya && s.tembusTanya.length && s.keranjang.length ? h`<div class="kaca-btn awas" data-aksi="simpanTembus" data-k="tembus-bayar">JUAL DULU, TANDAI</div>` : ''}
        <div class="utama ${tolak || (bl && bl.tolak) ? 'redup' : ''}" data-aksi="simpan" data-k="catat-nota">${tolak || (bl && bl.tolak) || (bl && bl.bayar > 0 ? 'CATAT · TERIMA ' + RP(bl.terima) : (t.dikembalikanToko ? 'CATAT NOTA · toko kembalikan ' + RP(t.dikembalikanToko) : 'CATAT NOTA · ' + RP(t.total) + (t.muka > 0 ? ' (bayar sekarang ' + RP(t.perlu) + ')' : '')))}</div>
        <div class="ket" style="text-align: center;">${sumber.jenis === 'cadangan' ? 'SIMULASI — tidak ke Firestore' : 'masuk ke koleksi penjualan yang sama dengan sistem lama; bisa dibatalkan ' + L.BATAS_URUNGKAN_DETIK + ' detik sesudahnya'}</div>
        ${s.cara === 'Tunai' && !t.dikembalikanToko ? h`<div class="bulat"></div><div class="ket">atau ketik nominal uang yang diterima:</div><div class="angka" style="font-size: 20px;">${s.ketik ? RP(L.angkaKetik(s.ketik)) : 'Rp0'}</div>${tuts('uangKetik', 'PAKAI NOMINAL INI')}` : ''}
      </div>`;
    }
    return '';
  }

  // ---------- paket P7 (owner 27 Nov 2026, A15): HET di Bayar & lembar nego — CUMA DITANDAI (nota tetap boleh dicatat). Owner saja: akun staf tidak membaca
  // setelan HET (rules aturanToko/het), jadi di perangkat staf semuanya akan terbaca "belum dipetakan" — lebih baik tidak digambar sama sekali.
  function gambarHetBayar(s) {
    if (bukanOwner(opsi.akun ? opsi.akun() : null)) return '';
    const K = (() => { try { return hjKeranjang(s.keranjang); } catch (e) { return null; } })(); if (!K || !K.teks) return '';
    return K.keadaan === 'atas' ? h`<div class="pita-info awas" data-k="het-bayar">${K.teks}</div>` : h`<div class="ket" data-k="het-bayar">${K.teks}</div>`;
  }
  function gambarHetNego(t, harga) {
    const v = (() => { try { return hjSatuHarga(t, harga); } catch (e) { return null; } })(); if (!v) return '';
    if (v.status === 'atas') return h`<div class="pita-info awas" data-k="het-nego">${RP(Math.round(v.perKg))}/kg ${v.teks} — tetap boleh dipakai; barisnya ditandai di rekap HET Laporan › Mingguan</div>`;
    if (v.status === 'belum') return h`<div class="ket" data-k="het-nego">HET: kelas ${v.unit} belum dipetakan (Harga › HET) — harga ini belum dibandingkan</div>`;
    return v.status === 'dalam' ? h`<div class="ket" data-k="het-nego">${RP(Math.round(v.perKg))}/kg · ${v.teks}</div>` : '';
  }

  // ---------- paket 8 Des (owner 5 Des 2026): lembar BONUS — banyak bebas, satuan per jenis (karung: karung atau liter, kasir pilih) ----------
  function gambarLembarBonus(s, L1, muncul, kepala, tuts) {
    const b = s.keranjang.find((x) => x.id === s.bonusId); const boleh = b ? L.satuanBonusBaris(b.trx) : null; if (!boleh) return '';
    const sat = boleh.indexOf(s.bnSatuan) >= 0 ? s.bnSatuan : boleh[0]; const satTeks = sat === 'unit' ? b.trx.satuan : sat; const B = NG.ngBonusBentuk(b.trx);
    const m = s.bonusMinta && s.bonusMinta.id === b.id ? s.bonusMinta : null; const mb = bolehMintaOwner(opsi.akun ? opsi.akun() : null) || {};
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-bonus">
      ${kepala('Bonus ' + b.trx.label, DESIMAL(b.trx.jumlah) + ' ' + b.trx.satuan + ' dibayar' + (B ? ' · sekarang bonus ' + NG.ngBonusTeks(b.trx) + (B.satuan === 'unit' ? ' ' + b.trx.satuan : '') : ' · belum ada bonus'))}
      <div class="ket">Gratis untuk pembeli: stoknya keluar dan modalnya ikut dihitung, uang pembeli tidak bertambah.</div>
      ${boleh.length > 1 ? h`<div class="tombol-baris" data-k="bn-satuan">${boleh.map((x) => h`<div class="kaca-btn ${x === sat ? 'aktif' : ''}" data-aksi="bnSatuan" data-v="${x}">${x === 'karung' ? 'Bonus karung' : 'Bonus liter'}</div>`)}</div>` : ''}
      <div class="tombol-baris" data-k="bn-cepat">${(sat === 'karung' ? [0.5, 1, 2, 3] : [1, 2, 3, 5]).map((n) => h`<div class="kaca-btn" data-aksi="bnPreset" data-n="${n}">+${DESIMAL(n)} ${satTeks}</div>`)}</div>
      ${m ? h`<div class="kartu" data-k="bn-minta" style="gap: 6px;"><div class="ket">${m.teks}. Bonusnya belum dipasang. Pembeli menunggu? Parkir struk ini, atau owner yang mencatat nota ini.</div>
        <div class="tombol-baris rapat"><div class="kaca-btn" data-aksi="parkir">PARKIR STRUK</div>${mb.boleh ? h`<div class="kaca-btn aktif emas" data-aksi="mintaOwnerBonus">MINTA OWNER</div>` : h`<div class="kaca-btn mati" data-aksi="tombolMati" data-kal="${mb.kalimat || ''}">MINTA OWNER</div>`}</div></div>` : pitaTolak(s, 'bonus')}
      <div class="label">Bonus</div><div class="angka">+${s.ketik || '0'} <span class="ket">${satTeks}</span></div>
      ${tuts('bnPasang', 'PASANG BONUS')}
      ${B ? h`<div class="kaca-btn putus" data-aksi="bnLepas" data-k="bn-lepas">lepas bonus ${NG.ngBonusTeks(b.trx)}</div>` : ''}
      ${b.trx.jenis === 'karung' && sat === 'L' ? h`<div class="ket" data-k="bn-kantong" style="font-size: 11px;">${L.teksKantongLembarBonus(b.trx)}</div>` : ''}
      <div class="ket" style="font-size: 11px;">Bonus dari staf masuk jatah nego yang sama dengan potongan harga; lewat jatah = minta owner dulu.</div>
    </div>`;
  }
  // ---------- paket 8 Des (owner 5 Des 2026): lembar KANTONG baris literan — pilih kantongnya, berapa lembar, gratis atau dijual ----------
  // paket 9 Des (owner 9 Des 2026): lembar yang SAMA untuk liter BONUS baris karung — bawaannya tanpa kantong toko (dituang ke wadah / karung pembeli)
  function gambarLembarKantong(s, L1, muncul, kepala) {
    const b = s.keranjang.find((x) => x.id === s.kantongId); if (!b || !L.teksKantongBaris(b.trx)) return '';
    const kr = b.trx.jenis === 'karung';
    const P = L.pilihanKantongBaris(SB(), b.id); const pilih = P.find((x) => x.jenis === s.ktJenis) || null; const n = Math.max(1, Math.round(Number(s.ktLembar) || 1));
    const K = L.teksKantongBaris(b.trx);
    const ketPilih = !pilih ? 'Ketuk salah satu kantong di atas.' : s.ktDijual
      ? (pilih.harga ? 'Dijual: masuk nota sebagai baris sendiri, ' + RP(pilih.harga) + ' × ' + n + ' lembar = ' + RP(pilih.harga * n) + ' (menambah omzet).' : pilih.label + ' belum punya harga jual — setel di jalur Wadah (Atur harga), atau berikan gratis.')
      : 'Gratis untuk pembeli: ' + (pilih.adaModal ? 'nilainya ' + RP(pilih.modal) + ' × ' + n + ' = ' + RP(pilih.modal * n) + ' jadi biaya toko (masuk modal baris ini).' : 'kantong ini belum pernah tercatat dibeli, jadi biayanya belum bisa dihitung.');
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-kantong">
      ${kepala((kr ? 'Kantong bonus ' : 'Kantong ') + b.trx.label, (kr ? '+' + DESIMAL(b.trx.bonusLiter) + ' L bonus' : DESIMAL(b.trx.jumlahLiter) + ' L') + ' · sekarang: ' + K.pil.replace(/^✓ /, ''))}
      <div class="rak-wadah-kecil" data-k="kt-pilihan">${P.map((d) => h`<div class="kaca-btn ${s.ktJenis === d.jenis ? 'aktif' : ''}" data-aksi="ktPilih" data-jenis="${d.jenis}" data-k="kt-${d.jenis}"><span>${d.label}</span><span class="ket">${WJ.teksSisaKantong(d, s.ktDijual)}${d.harga ? ' · jual ' + RP(d.harga) : ''}</span></div>`)}</div>
      ${pilih ? h`<div class="baris-wadah-repack" data-k="kt-lembar"><span>Lembar</span><span class="step"><span data-aksi="ktLembar" data-d="-1">−</span><span class="n">${n}</span><span data-aksi="ktLembar" data-d="1">+</span></span></div>
        <div class="tombol-baris" data-k="kt-cara"><div class="kaca-btn ${!s.ktDijual ? 'aktif' : ''}" data-aksi="ktDijual" data-v="0">Gratis</div><div class="kaca-btn ${s.ktDijual ? 'aktif' : ''}" data-aksi="ktDijual" data-v="1">Dijual ke pembeli</div></div>` : ''}
      <div class="ket ${pilih && s.ktDijual && !pilih.harga ? 'awas-teks' : ''}" data-k="kt-ket">${ketPilih}</div>
      ${pitaTolak(s, 'kantong')}
      <div class="kaca-btn aktif emas ${pilih ? '' : 'mati'}" data-aksi="ktPakai" data-k="kt-pakai">PAKAI KANTONG INI</div>
      <div class="tombol-baris rapat"><div class="kaca-btn" data-aksi="ktOtomatis" data-k="kt-otomatis">Otomatis (aturan biasa)</div><div class="kaca-btn" data-aksi="ktTanpa" data-k="kt-tanpa">${kr ? 'Tanpa kantong toko' : 'Tanpa kantong'}</div></div>
      <div class="ket" style="font-size: 11px;">${kr ? 'Bawaannya TANPA kantong toko: liter bonusnya dituang ke wadah / karung pembeli, buku kantong tidak berkurang. Otomatis = aturan biasa atas liter bonusnya: 5 L paper bag 5 L, sampai 12 L paper bag 10 L, 13 L ke atas karung bekas, gratis.' : 'Otomatis = seperti biasa: 5 L paper bag 5 L, sampai 12 L paper bag 10 L, 13 L ke atas karung bekas, gratis.'} Kantong yang dipilih memotong buku kantongnya.</div>
    </div>`;
  }
  // ---------- owner 7 Okt (JS2-C): BUKU NEGO — tiap nego hari ini (siapa · barang · katalog → nego · selisih) + permintaan yang menunggu owner ----------
  function gambarBukuNego(s, L1, muncul, kepala) {
    const B = NG.ngBuku(hariIniIso(s.sekarang)); const owner = !bukanOwner(opsi.akun ? opsi.akun() : null);
    const tanda = (st) => (st === 'menunggu' || st === 'bawahModal' || st === 'ditolak' ? 'pil status-diantar ng-awas' : st === 'disetujui' || st === 'dipakai' ? 'pil status-diantar' : 'pil');
    // owner 23 Nov 2026: baris bonus +1 (nota) & permintaan bonus — nilainya = harga katalog unit gratis
    const selisih = (x) => (x.jenis === 'bonus' ? '+' + DESIMAL(x.jumlah) + (x.satuanBonus ? ' ' + x.satuanBonus : '') + ' gratis · nilai ' + RP(x.nilai) : x.bonus ? 'bonus +' + DESIMAL(x.nBonus || 1) + (x.satuanBonus ? ' ' + x.satuanBonus : '') + ' · diberikan ' + RP(Math.abs(x.totalSelisih))
      : (x.selisih < 0 ? '−' : '+') + RP(Math.abs(x.selisih)) + ' × ' + DESIMAL(x.jumlah) + ' = ' + (x.totalSelisih < 0 ? '−' : '+') + RP(Math.abs(x.totalSelisih)));
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-bukuNego">
      ${kepala('Buku nego', B.judul)}
      ${pitaTolak(s, 'bukuNego')}
      <div class="kartu daftar-nota" data-k="ng-buku" style="max-height: none;">${B.baris.map((x) => h`<div class="baris-nota" data-k="ng-${x.jenis}-${x.id}" style="cursor: default;">
        <div class="atas"><span><b>${x.barang}</b> · ${x.oleh || '—'}${x.pembeli ? ' · ' + x.pembeli : ''}</span><span class="n">${x.jenis === 'bonus' ? 'BONUS' : RP(x.harga)}</span></div>
        <div class="ket">${x.tanggal && x.tanggal !== hariIniIso(s.sekarang) ? tanggalPendek(x.tanggal) + ' ' : ''}${x.jam} · ${x.jenis === 'bonus' ? 'katalog ' + RP(x.hargaAsli) : 'katalog ' + RP(x.hargaAsli) + ' → ' + RP(x.harga)} · ${selisih(x)}${x.jatah !== undefined && x.jatah !== null ? ' · jatah ' + x.jatah + ' %' : ''}${x.alasan ? ' · alasan: ' + x.alasan : ''}${x.alasanTolak ? ' · ditolak: ' + x.alasanTolak : ''}${x.periksa ? ' · ' + x.periksa : ''}</div>
        <div style="display: flex; gap: 6px; align-items: center; flex-wrap: wrap; padding-top: 4px;"><span class="${tanda(x.status)}">${NG.NG_LABEL[x.status] || x.status}</span>
          ${owner && x.jenis === 'minta' && x.status === 'menunggu' ? h`<span class="kaca-btn kecil aktif emas" data-aksi="ngSetujui" data-id="${x.id}">setujui</span><span class="kaca-btn kecil awas" data-aksi="ngTolak" data-id="${x.id}">tolak</span>` : ''}</div>
      </div>`)}${B.baris.length ? '' : h`<div class="ket" style="padding: 10px 4px;">Belum ada nego atau bonus hari ini.</div>`}</div>
      ${owner && B.menunggu ? h`<input class="ketik-nama" id="ngAlasanTolak" type="text" value="${s.ngAlasanTolak}" data-ketik="ngAlasanTolak" placeholder="Alasan kalau menolak (wajib) — yang meminta melihatnya">` : ''}
      <div class="ket" style="font-size: 11px;">Tiap nego tercatat: siapa, barang apa, dari harga katalog jadi berapa, dan selisihnya. Jatah = bagian dari MARGIN barang (setelan di Menu › Toko ini › Peran & persetujuan › Atur), jadi ikut berubah waktu modal naik. Yang "menunggu owner" belum mengubah harga notanya sampai disetujui. Bonus dari staf (kemasan, literan, karung — berapa pun banyaknya) masuk jatah yang sama (nilai barang gratis dihitung sebagai potongan dari margin); lewat jatah = minta owner.</div>
    </div>`;
  }

  // ---------- putaran 15: repack + wadah (merek kemasan → ukuran → lembar → dijual / ditanggung; upah per nota) ----------
  function gambarRepackWadah(s) {
    const kg = L.angkaKetik(s.ketik); const daftar = WJ.daftarAturWadah(); const dw = s.rpWadah ? daftar.find((d) => d.jenis === s.rpWadah) : null;
    const lembar = Math.max(0, Math.round(L.angkaKetik(s.rpLembar)));
    let ketSisi = '';
    if (dw) {
      if (s.rpDijual) ketSisi = dw.harga ? 'Masuk nota sebagai barang: ' + RP(dw.harga) + ' × ' + lembar + ' lembar = ' + RP(dw.harga * lembar) + '. Menambah omzet.' : dw.label + ' belum punya harga jual — layar menolak menagihnya. Setel harganya (jalur Wadah › Atur) atau pilih ditanggung toko.';
      else ketSisi = 'Tidak masuk nota. ' + (dw.adaModal ? 'Nilainya ' + RP(dw.modal) + ' × ' + lembar + ' lembar = ' + RP(dw.modal * lembar) + ', masuk HPP baris repack (memotong margin).' : 'Nilainya belum ada karena wadah ini belum pernah tercatat dibeli — HPP tidak bertambah.');
    }
    return h`<div class="bulat"></div><div class="label">Wadahnya (boleh dilewati)</div>
      <div class="rak-wadah-kecil">${daftar.map((d) => h`<div class="kaca-btn ${s.rpWadah === d.jenis ? 'aktif' : ''}" data-k="rpw-${d.jenis}" data-aksi="rpWadah" data-jenis="${d.jenis}"><span>${d.label}</span><span class="ket">${d.harga ? RP(d.harga) + '/lembar' : 'tanpa harga jual'} · ${d.hasilSamping ? 'hasil samping' : 'buku ' + d.sisaBuku}</span></div>`)}</div>
      ${dw ? h`<div class="baris-wadah-repack" data-k="rp-lembar"><span>Lembar</span><span class="step"><span data-aksi="rpLembar" data-d="-1">−</span><span class="n">${lembar}</span><span data-aksi="rpLembar" data-d="1">+</span></span><span class="ket tautan" data-aksi="rpSaran">saran ${WJ.saranLembar(kg, dw.jenis)} lembar dari ${DESIMAL(kg)} kg — boleh ditimpa</span></div>
        <div class="tombol-baris"><div class="kaca-btn ${s.rpDijual ? 'aktif' : ''}" data-aksi="rpDijual" data-v="1">Dijual ke pembeli</div><div class="kaca-btn ${!s.rpDijual ? 'aktif' : ''}" data-aksi="rpDijual" data-v="0">Ditanggung toko</div></div>
        <div class="ket ${s.rpDijual && !dw.harga ? 'awas-teks' : ''}">${ketSisi}</div>` : ''}
      <input class="ketik-nama sempit" id="rpUpah" type="text" inputmode="numeric" value="${s.rpUpah}" data-ketik="rpUpah" placeholder="Upah repack Rp (boleh kosong) — melekat ke baris repack">`;
  }
  // ---------- putaran 15: struk (JS3-A: kertas 58/80 & WhatsApp dari satu penyusun; JS3-C: aturan otomatis) ----------
  // owner 17 Nov 2026 (butir 3): pratinjau struk = GAMBAR yang sama dengan yang keluar dari printer tablet (huruf toko, logo, TOTAL di antara garis tebal).
  // Digambar di belakang layar sekali per isi struk; selama belum siap (atau kanvas gagal) yang tampil teks struknya. WA & dialog cetak tetap teks yang sama isinya.
  let _pratinjau = { kunci: '', url: '' }; let _pratinjauJalan = '';
  // owner 20 Nov 2026: QR nota ikut di gambar (samping tanda tangan) bila setelan printer perangkat ini menyertakan QR — pratinjau = yang tercetak
  function pratinjauStruk(st, kertas, qr) {
    const kunci = kertas + '|' + (st.logo ? 'L' : '') + '|' + (qr || '') + '|' + st.teks;
    if (_pratinjau.kunci === kunci) return _pratinjau.url;
    if (_pratinjauJalan !== kunci) {
      _pratinjauJalan = kunci;
      (async () => {
        let url = '';
        try { await siapkanHuruf(); url = gambarStrukKanvas(st.garis, { kertas, logoToko: st.logo, qr: qr || '' }).kanvas.toDataURL('image/png'); } catch (e) { url = ''; }
        if (_pratinjauJalan !== kunci) return; _pratinjau = { kunci, url }; _pratinjauJalan = ''; gambar();
      })();
    }
    return '';
  }
  // owner 26 Nov 2026 (karcis ambil nanti, rules v23): daftar titipan pembeli & lembar serahkan barang
  // owner 16 Des 2026 (bayar bon yang rapi): BON LAMA · BAYAR SEKALIAN — nota lama pembeli ini yang masih terbuka; yang dicentang ikut dibayar di nota ini
  // (satu angka TERIMA, satu struk). Nota "kurang bayar" (sisa ≤ batas setelan owner) tercentang sendiri sampai kasir mengubahnya.
  function gambarBonLama(s, t, bl) {
    const th = hariIniIso(s.sekarang || new Date()).slice(0, 4); const I = s.bonLama && s.bonLama.untuk === bl.kunci ? s.bonLama : {}; const MAKS = 10;
    const tampil = bl.nota.filter((x, i) => i < MAKS || x.pilih); const lain = bl.nota.length - tampil.length;
    return h`<div data-k="bon-lama">
      <div class="label">Bon lama ${ntTampil(s.pelanggan)} · ${RP(bl.total)} — ketuk nota yang dibayar sekalian</div>
      <div class="tombol-baris" style="flex-wrap: wrap;">${tampil.map((x) => h`<div class="kaca-btn ${x.pilih ? 'aktif' : ''}" data-aksi="bonLamaNota" data-kunci="${x.kunci}" data-k="bl-${x.kunci}">${x.pilih ? '✓ ' : ''}${BO.bnHariTgl(x.tanggal, th)} · ${RP(x.sisa)}${x.receh ? ' · kurang bayar' : ''}</div>`)}</div>
      ${lain > 0 ? h`<div class="ket">+ ${lain} nota lain — bayar dari Pelanggan › Bon</div>` : ''}
      ${bl.pilih.length ? h`
        <div class="ket">Bon lama yang dibayar (Rp) — kosong = persis nota yang diketuk (${RP(bl.sisaPilih)})</div>
        <input class="ketik-nama" id="blNominal" type="text" inputmode="numeric" placeholder="${bl.sisaPilih}" value="${I.nominal || ''}" data-ketik="bonLamaKetik" data-k="bl-nominal">
        <div class="total" data-k="bl-terima"><span class="label">TERIMA</span><span class="n">${RP(bl.terima)}</span></div>
        <div class="ket" data-k="bl-sisa">${s.cara === 'Kredit' ? 'tunai · bon lama saja (belanja ini jadi bon)' : 'belanja ' + RP(bl.belanja) + ' + bon lama ' + RP(bl.bayar)} · ${bl.sisaBaru > 0 ? 'sisa bon lama sesudah ini ' + RP(bl.sisaBaru) : 'bon lama LUNAS sesudah ini'}${bl.otomatis ? ' · nota kurang bayar sampai ' + RP(bl.batas) + ' terpilih sendiri (aturan owner) — ketuk untuk melepas' : ''}</div>` : h`<div class="ket" data-k="bl-kosong">belum ada yang diketuk — nota ini tidak membayar bon lama</div>`}
      ${bl.tolak ? h`<div class="pita-info awas" data-k="bl-tolak">${bl.tolak}</div>` : ''}
    </div>`;
  }
  function gambarTitipan(s, L1, muncul, kepala) {
    const D = AB.abDaftar();
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-titipan">${kepala('Titipan pembeli', D.length ? D.length + ' nota — sudah dibayar, barangnya masih di toko' : 'tidak ada barang titipan')}
      ${s.kabar ? h`<div class="pita-info ${s.kabarAwas ? 'awas' : ''}" data-k="kabar-titipan" data-aksi="tutupKabar">${s.kabar}</div>` : ''}
      <div class="ket">Barang ini SUDAH dibayar & sudah keluar dari stok buku — waktu hitung fisik / Cocokkan jangan dihitung sebagai stok toko. Pembeli datang membawa struknya: scan struknya, atau ketuk Serahkan di sini.</div>
      <div class="daftar-nama" style="max-height: 60vh;">${D.map((k) => h`<div class="baris-nama" data-k="tt-${k.trxId}" style="cursor: default; align-items: center;"><span><b>${k.nama || 'tanpa nama'}</b><div class="ket">${tanggalPendek(k.tanggal)} ${k.jam} · ${k.isi.filter((x) => x.sisa > 0).map((x) => x.nama + ' ' + AB.abJumlahTeks(x.sisa, x.satuan)).join(' · ')}</div></span><span class="kaca-btn kecil" style="white-space: nowrap; flex: none;" data-aksi="ambilBuka" data-trx="${k.trxId}">Serahkan ›</span></div>`)}${D.length ? '' : h`<div class="ket">Belum ada titipan.</div>`}</div>
    </div>`;
  }
  /** Angka di kolom serah: yang diketik (isian) atau, kalau belum diketik, seluruh sisanya. */
  function abNilaiKetik(s, x) { const o = s.abIsi || {}; return o[x.idBaris] !== undefined ? o[x.idBaris] : String(x.sisa).replace('.', ','); }
  function gambarAmbil(s, L1, muncul, kepala) {
    const K = AB.abKeadaan(s.abTrx);
    if (!K) return h`${L1}<div class="lembar ${muncul}" data-k="lembar-ambil">${kepala('Serahkan barang titipan', 'nota tidak ditemukan')}<div class="kaca-btn" data-aksi="bukaTitipan">daftar titipan</div></div>`;
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-ambil">${kepala('Serahkan barang titipan', (K.nama || 'tanpa nama') + ' · nota ' + tanggalPendek(K.tanggal) + ' ' + K.jam)}
      ${s.kabar ? h`<div class="pita-info ${s.kabarAwas ? 'awas' : ''}" data-k="kabar-ambil" data-aksi="tutupKabar">${s.kabar}</div>` : ''}
      <div class="ket">Isi jumlah yang dibawa pulang sekarang (boleh sebagian). Stok & uang tidak berubah — barangnya sudah dibayar di nota.</div>
      <div class="daftar-nama">${K.isi.map((x) => h`<div class="baris-nama" data-k="ab-${x.idBaris}" style="cursor: default; align-items: center;"><span><b>${x.nama}</b><div class="ket">titip ${AB.abJumlahTeks(x.jumlah, x.satuan)}${x.diambil > 0 ? ' · sudah diambil ' + AB.abJumlahTeks(x.diambil, x.satuan) : ''}${x.diretur > 0 ? ' · diretur ' + AB.abJumlahTeks(x.diretur, x.satuan) + ' (bukan titipan lagi)' : ''} · sisa ${AB.abJumlahTeks(x.sisa, x.satuan)}</div></span>${x.sisa > 0 ? h`<input class="ketik-nama sempit" style="max-width: 96px;" type="text" inputmode="decimal" value="${abNilaiKetik(s, x)}" data-ketik="ambilKetik" data-id="${x.idBaris}" data-k="abi-${x.idBaris}">` : h`<span class="ket">habis</span>`}</div>`)}</div>
      <input class="ketik-nama sempit" type="text" value="${s.abCatatan || ''}" data-ketik="ambilCatatan" placeholder="Catatan (boleh kosong), mis. diambil anaknya" data-k="ab-catatan">
      ${K.riwayat.length ? h`<div class="ket" data-k="ab-riwayat">Sudah diambil: ${K.riwayat.map((r) => tanggalPendek(r.tanggal) + ' ' + r.jam + ' · ' + r.teks).join(' · ')}</div>` : ''}
      ${K.habis ? h`<div class="pita-info">Barang titipan nota ini ${AB.abKataHabis(K)}.</div>` : h`<div class="utama" data-aksi="ambilSimpan" data-k="ab-simpan">SERAHKAN BARANG</div>`}
      <div class="kaca-btn" data-aksi="bukaTitipan">daftar titipan</div>
    </div>`;
  }
  // owner 26 Nov 2026 (QR satu pintu, B): struk yang di-SCAN → keadaan nota menurut DATA toko (bukan menurut kertasnya) + tombol bayar bon/faktur nota itu
  function pitaScan(nota, s) {
    const K = SP.spKeadaanNota(nota, s.sekarang || new Date()); if (!K) return '';
    return h`<div class="pita-info ${K.awas ? 'awas' : 'emas'}" data-k="pita-scan"><b>${K.judul}</b>${K.baris.map((t, i) => h`<div data-k="ps-${i}">${t}</div>`)}</div>
      ${K.bayar ? h`<div class="kaca-btn aktif" data-aksi="scanBayar" data-k="scan-bayar">${K.bayar.faktur.length ? 'Bayar faktur ' + K.bayar.faktur[0] : 'Bayar bon ' + K.bayar.nama} ›</div>` : ''}
      ${K.titip ? h`<div class="kaca-btn aktif" data-aksi="ambilBuka" data-trx="${K.titip.trxId}" data-k="scan-ambil">Serahkan barang titipan ›</div>` : ''}
      ${K.barisRetur.length ? h`<div class="tombol-baris" data-k="scan-retur">${K.barisRetur.filter((b) => b.bisa).map((b) => h`<div class="kaca-btn" data-aksi="tunjukNota" data-id="${b.id}" data-k="sr-${b.id}">Retur ${b.teks} ›</div>`)}</div>
        ${K.barisRetur.filter((b) => !b.bisa).map((b) => h`<div class="ket" data-k="srs-${b.id}">retur ${b.teks}: ${b.sebab}</div>`)}` : ''}`;
  }
  function gambarStruk(s, L1, muncul, kepala) {
    const n = notaStruk();
    if (!n) return h`${L1}<div class="lembar ${muncul}" data-k="lembar-struk">${kepala('Struk', 'nota tidak ditemukan')}<div class="pita-info awas">Nota ini tidak ada di data yang dimuat perangkat ini.</div></div>`;
    if (n.nota.jenisStruk === 'retur') return gambarStrukRetur(s, L1, muncul, kepala, n);
    const st = ST.susunStruk(n.nota, n.atur, n.pilih); const o = ST.putusOto(n.atur, n.nota); const riw = ST.riwayatStruk(hariIniIso(s.sekarang));
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-struk">
      ${kepala('Struk · ' + (n.nota.nama || 'tanpa nama'), tanggalPendek(n.nota.tanggal) + (n.nota.jam ? ' ' + n.nota.jam : '') + ' · ' + RP(n.nota.total) + ' · ' + (n.nota.cara === 'Kredit' ? 'Bon' : n.nota.cara) + (n.nota.berlaku ? '' : (n.nota.sebagian ? ' · SEBAGIAN ' : ' · SUDAH ') + (n.nota.dibatalkan ? 'DIBATALKAN' : 'DIKOREKSI')))}
      ${s.strukScan ? pitaScan(n.nota, s) : ''}
      ${n.nota.berlaku ? h`<div class="kaca-btn" data-aksi="ulangiStruk" data-k="ulangi-struk">Ulangi belanja ini · harga hari ini</div>` : ''}
      <div class="bendera"><span class="ket" style="align-self: center;">kertas</span>${[58, 80].map((k) => h`<span class="pil ${n.pilih.kertas === k ? 'nyala' : ''}" data-aksi="strukKertas" data-mm="${k}">${k} mm</span>`)}<span class="ket tautan" style="margin-left: auto; align-self: center;" data-aksi="bukaAturStruk">atur kop & aturan ›</span></div>
      <div class="bendera">${ST.ST_SERTAKAN.map(([k, nm]) => h`<span class="pil ${n.pilih.sertakan[k] ? 'nyala' : ''}" data-aksi="strukSertakan" data-nama="${k}">${nm}</span>`)}</div>
      ${akunOwner() ? h`<div class="label">Dilayani · ketuk untuk mengubah</div><div class="bendera" data-k="ubah-dilayani">${[namaOwner()].concat(daftarPelayan()).map((nm) => h`<span class="pil ${ST.stPelayan(n.nota) === nm ? 'nyala' : ''}" data-aksi="ubahDilayani" data-n="${nm}" data-k="udl-${nm}">${nm}</span>`)}</div>` : ''}
      ${n.nota.noFaktur ? h`<div class="ket" data-k="struk-faktur">FAKTUR ${n.nota.noFaktur}${(() => { const F = FK.fkNota(n.nota.trxId || n.nota.grupNota || n.nota.id, s.sekarang || new Date()); return F ? ' · ' + FK.fkTeksTempo(F) + (F.sisa > 0.5 ? ' · sisa ' + RP(F.sisa) : '') : ''; })()}</div>`
        : akunOwner() && n.nota.berlaku && n.nota.nama ? h`<div class="kaca-btn" data-aksi="jadikanFaktur" data-k="jadikan-faktur">Jadikan faktur · nomor + jatuh tempo, tempo ${FK.fkTempoTeks(FK.fkTempo(n.nota.nama))}</div>` : ''}
      ${(() => { const url = pratinjauStruk(st, n.pilih.kertas, PR.prAtur().qr ? qrStruk(n.nota) : ''); return url ? h`<div class="st-gambar-bingkai" data-k="gambar-struk"><img class="st-gambar k${n.pilih.kertas}" src="${url}" alt="Pratinjau struk seperti keluar dari printer tablet"></div>` : h`<pre class="st-kertas k${n.pilih.kertas}" data-k="kertas-struk">${st.teks}</pre>`; })()}
      <div class="tombol-baris"><div class="kaca-btn aktif" data-aksi="kirimWa">Kirim WhatsApp</div><div class="kaca-btn" data-aksi="cetakStruk" data-k="tombol-cetak-struk">${sedangCetak() ? 'Mencetak…' : 'Cetak'}</div><a class="kaca-btn" href="uji-cetak.html" style="text-decoration: none; color: inherit;">Printer tablet ini</a></div>
      ${pitaTolak(s, 'struk')}
      <div class="ket">Struk yang sama untuk kertas dan WhatsApp — cuma menyusun nota yang sudah tersimpan, tidak ada angka baru. WhatsApp dibuka tanpa nomor tujuan (WhatsApp yang bertanya ke siapa; nomor pembeli tidak disimpan). Cetak = printer tablet ini bila sudah diatur ("Printer tablet ini": gaya, logo, jalur), selain itu dialog cetak perangkat ini.</div>
      ${n.nota.cara === 'QRIS' ? h`<div class="pita-info">QRIS: yang masuk rekening sudah dipotong MDR — catatan toko, tidak dicetak di struk pembeli.</div>` : ''}
      <div class="ket">Aturan otomatis untuk nota seperti ini: <b>${o.teks}</b> (diatur di "atur kop & aturan").</div>
      <div class="bulat"></div>
      <div class="label">${riw.length} struk keluar hari ini</div>
      <div class="hari" data-k="riwayat-struk">${riw.slice(0, 6).map((r) => h`<div class="r" data-k="rs-${r.id}"><span class="w">${r.jam}</span><span class="t">${r.cara} · ${r.nama}${r.ket ? ' · ' + r.ket : ''}</span><span class="n">${RP(r.total)}</span></div>`)}${riw.length ? '' : h`<div class="ket">belum ada</div>`}</div>
    </div>`;
  }
  /** owner 19 Des 2026: lembar struk BUKTI RETUR — menyusun retur yang sudah tersimpan; kertas, Kirim WhatsApp & Cetak sama dengan struk nota (tanpa QR). */
  function gambarStrukRetur(s, L1, muncul, kepala, n) {
    const st = ST.susunStruk(n.nota, n.atur, n.pilih); const riw = ST.riwayatStruk(hariIniIso(s.sekarang)); const url = pratinjauStruk(st, n.pilih.kertas, '');
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-struk-retur">
      ${kepala('Struk retur · ' + (n.nota.nama ? ntTampil(n.nota.nama) : 'tanpa nama'), tanggalPendek(n.nota.tanggal) + (n.nota.jam ? ' ' + n.nota.jam : '') + ' · ' + n.nota.cara + ' ' + RP(n.nota.total))}
      <div class="bendera"><span class="ket" style="align-self: center;">kertas</span>${[58, 80].map((k) => h`<span class="pil ${n.pilih.kertas === k ? 'nyala' : ''}" data-aksi="strukKertas" data-mm="${k}">${k} mm</span>`)}</div>
      ${url ? h`<div class="st-gambar-bingkai" data-k="gambar-struk-retur"><img class="st-gambar k${n.pilih.kertas}" src="${url}" alt="Pratinjau struk retur seperti keluar dari printer tablet"></div>` : h`<pre class="pratinjau-struk" data-k="teks-struk-retur">${st.teks}</pre>`}
      <div class="tombol-baris"><div class="kaca-btn aktif" data-aksi="kirimWa">Kirim WhatsApp</div><div class="kaca-btn" data-aksi="cetakStruk" data-k="tombol-cetak-struk-retur">${sedangCetak() ? 'Mencetak…' : 'Cetak'}</div></div>
      ${pitaTolak(s, 'struk')}
      <div class="ket">Bukti untuk pembeli: barang yang kembali, ${n.nota.cara === 'Potong bon' ? 'bon yang dipotong' : 'uang yang dikembalikan'}, dan alasannya — cuma menyusun retur yang sudah tersimpan. Bisa dicetak lagi dari Riwayat (buka notanya › Struk retur).</div>
      <div class="bulat"></div>
      <div class="label">${riw.length} struk keluar hari ini</div>
      <div class="hari" data-k="riwayat-struk-retur">${riw.slice(0, 6).map((r) => h`<div class="r" data-k="rsr-${r.id}"><span class="w">${r.jam}</span><span class="t">${r.cara} · ${r.nama}${r.ket ? ' · ' + r.ket : ''}</span><span class="n">${RP(r.total)}</span></div>`)}</div>
    </div>`;
  }
  function gambarAturStruk(s, L1, muncul, kepala) {
    const a = s.aturStruk || ST.stAtur(); const n = s.strukKunci ? ST.notaDari(s.strukKunci) : null; const kunci = n && n.nama ? kunciPelanggan(n.nama) : '';
    const pil = (nyala, aksi, data, teks) => h`<span class="pil ${nyala ? 'nyala' : ''}" data-aksi="${aksi}" ${mentah(Object.keys(data).map((k) => 'data-' + k + '="' + esc(data[k]) + '"').join(' '))}>${teks}</span>`;
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-aturStruk">
      ${kepala('Atur struk', 'kop & kalimat kaki berlaku untuk kertas dan WhatsApp sekaligus — setelan owner')}
      <input class="ketik-nama sempit" id="stKopNama" type="text" value="${a.kop.nama}" data-ketik="aturStrukKop" data-kolom="nama" placeholder="Nama toko (kop)">
      <input class="ketik-nama sempit" id="stKopAlamat" type="text" value="${a.kop.alamat}" data-ketik="aturStrukKop" data-kolom="alamat" placeholder="Alamat (boleh kosong)">
      <input class="ketik-nama sempit" id="stKopTelp" type="text" value="${a.kop.telp}" data-ketik="aturStrukKop" data-kolom="telp" placeholder="Telepon / WhatsApp toko (boleh kosong)">
      <input class="ketik-nama sempit" id="stKopWa" type="tel" inputmode="tel" value="${a.kop.wa || ''}" data-ketik="aturStrukKop" data-kolom="wa" placeholder="Nomor WhatsApp toko untuk QR struk (boleh kosong)">
      <div class="ket" data-k="st-wa-ket">${TK.tkWaNomor(a.kop.wa) ? 'QR struk = chat WhatsApp ' + TK.tkWaTampil(TK.tkWaNomor(a.kop.wa)) + ': pembeli scan pakai kamera HP → WhatsApp toko terbuka dengan nomor notanya. Tablet toko tetap membuka nota dari QR yang sama.' : String(a.kop.wa || '').trim() ? 'Nomor ini belum dikenali — tulis seperti 0858… atau 62858….' : 'Kosong = QR struk hanya berguna untuk tablet toko (membuka nota).'}</div>
      <input class="ketik-nama sempit" id="stKaki" type="text" value="${a.kaki}" data-ketik="aturStrukKaki" placeholder="Kalimat kaki, mis. Terima kasih 🙏">
      <div class="label">Lebar kertas</div><div class="bendera">${[58, 80].map((k) => pil(a.kertas === k, 'aturStrukKertas', { mm: k }, k + ' mm'))}</div>
      <div class="label">Disertakan (bawaan; bisa diubah per struk)</div><div class="bendera">${ST.ST_SERTAKAN.map(([k, nm]) => pil(!!a.sertakan[k], 'aturStrukSertakan', { nama: k }, nm))}</div>
      <div class="label">Cetak otomatis sesudah nota tersimpan</div><div class="bendera">${ST.ST_OTO_CETAK.map(([v, nm]) => pil(a.oto.cetak === v, 'aturStrukOto', { jalur: 'cetak', v }, nm))}</div>
      <div class="label">WhatsApp otomatis sesudah nota tersimpan</div><div class="bendera">${ST.ST_OTO_WA.map(([v, nm]) => pil(a.oto.wa === v, 'aturStrukOto', { jalur: 'wa', v }, nm))}</div>
      <div class="label">Bukti bayar bon sesudah pembayaran dicatat</div><div class="bendera">${ST.ST_OTO_BUKTI.map(([v, nm]) => pil(a.oto.bukti === v, 'aturStrukOto', { jalur: 'bukti', v }, nm))}</div>
      ${kunci ? h`<div class="label">Pilihan ${n.nama} — mengalahkan aturan</div><div class="bendera">${ST.ST_PILIHAN_ORANG.map(([v, nm]) => pil((a.perOrang[kunci] || 'ikut') === v, 'aturStrukOrang', { kunci, v }, nm))}</div>` : h`<div class="ket">Pilihan per pelanggan diatur dari struk nota yang ada namanya.</div>`}
      ${Object.keys(a.perOrang).length ? h`<div class="ket">Pelanggan dengan pilihan sendiri: ${Object.keys(a.perOrang).map((k) => k + ' → ' + (ST.ST_PILIHAN_ORANG.find((x) => x[0] === a.perOrang[k]) || [])[1]).join(' · ')}</div>` : ''}
      <div class="ket">Cetak otomatis membuka dialog cetak perangkat ini. WhatsApp otomatis bisa DITAHAN peramban HP (jendela baru tanpa ketukan) — kalau begitu dikatakan, dan tombol Kirim WhatsApp tetap ada di struk. Bawaan keduanya mati. Bukti bayar bon hanya keluar sendiri di perangkat yang printernya menyala; tombol Cetak bukti selalu ada.</div>
      ${pitaTolak(s, 'aturStruk')}
      <div class="utama" data-aksi="simpanAturStruk">SIMPAN SETELAN STRUK</div>
    </div>`;
  }
  function gambarAturWadah(s, L1, muncul, kepala) {
    const daftar = WJ.daftarAturWadah(); const isi = s.aturWadah || {};
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-aturWadah">
      ${kepala('Harga jual wadah', 'per LEMBAR · kosong = tidak dijual · lantai ' + RP(WJ.WJ_LANTAI_LEMBAR))}
      <div class="pita-info">Wadah = barang dagangan (owner 17 Sep). Yang diberi harga tampil di jalur Wadah dan bisa dijual dari Repack sebagai baris nota; yang kosong hanya bisa "ditanggung toko". Modal dibaca dari buku kantong sistem lama.</div>
      <div class="daftar-nama" style="max-height: 46vh;">${daftar.map((d) => h`<div class="baris-atur-wadah" data-k="aw-${d.jenis}"><div><div style="font-weight: 600;">${d.label}</div><div class="ket ${d.modalAneh ? 'awas-teks' : ''}">${d.hasilSamping ? 'hasil samping · buku ' + d.sisaBuku : 'buku ' + d.sisaBuku + ' lembar'} · ${d.adaModal ? 'modal ' + RP(d.modal) : 'modal belum ada'}${d.modalAneh ? ' · PERIKSA catatan belinya' : ''}${d.sejak ? ' · harga sejak ' + tanggalPendek(d.sejak) : ''}</div></div><input class="ketik-nama sempit" type="text" inputmode="numeric" value="${isi[d.jenis] || ''}" data-ketik="aturWadahKetik" data-jenis="${d.jenis}" placeholder="Rp/lembar"></div>`)}</div>
      ${pitaTolak(s, 'aturWadah')}
      <div class="utama" data-aksi="simpanAturWadah">SIMPAN HARGA JUAL WADAH</div>
    </div>`;
  }

  // owner 26 Nov 2026 (label & kedaluwarsa): ATUR LABEL — owner saja (aturanToko ditulis owner); akun tablet melihat angkanya saja
  function gambarAturLabel(s) {
    const A = LB.lbAtur(); const a = s.lbAtur; const owner = akunOwner();
    const ring = h`<div class="ket" data-k="lb-ring">Label kemasan: kelas mutu · berat bersih · dikemas · ${A.kedaluwarsa ? 'baik dipakai sebelum (tanggal kemas + ' + A.umurBulan + ' bulan)' : '"baik dipakai sebelum" TIDAK dicetak'} · nama & alamat toko (kop struk) · QR. Tanda dekat ≤ ${A.ambangHari} hari${A.dariOwner ? ' · diatur owner' + (A.sejak ? ' ' + tanggalPendek(A.sejak) : '') : ' · angka bawaan'}.</div>`;
    if (!a) return h`${ring}${owner ? h`<div class="kaca-btn kecil" data-aksi="lbAturBuka" style="align-self: flex-start;" data-k="lb-atur-buka">Atur label · umur simpan & kelas mutu ›</div>` : ''}`;
    const kem = (rakKini().kemasan || []);
    return h`${ring}<div class="kartu lb-atur" data-k="lb-atur" style="gap: 8px;"><div class="label">Atur label · angka owner</div>
      <div class="ps-form dua"><div><div class="ket">Umur simpan (bulan, 1–24)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.umurBulan}" data-ketik="lbAturKetik" data-kolom="umurBulan"></div>
        <div><div class="ket">Tanda "dekat" (hari sebelum, 1–180)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a.ambangHari}" data-ketik="lbAturKetik" data-kolom="ambangHari"></div></div>
      <div class="bendera"><span class="pil ${a.kedaluwarsa ? 'nyala' : ''}" data-aksi="lbAturKedaluwarsa">${a.kedaluwarsa ? 'cetak "baik dipakai sebelum"' : 'tanpa "baik dipakai sebelum"'}</span></div>
      <div class="label" style="margin-top: 2px;">Kelas mutu per kemasan</div>
      ${kem.length ? kem.map((c, i) => h`<div class="at-baris" data-k="lb-k-${i}"><div>${c.nama} ${c.ukuran || ''}</div><div class="hg-pil">${LB.LB_KELAS.map((k) => h`<span class="seg ${(a.kelas || {})[c.kunci] === k ? 'aktif' : ''}" data-aksi="lbAturKelas" data-kunci="${c.kunci}" data-kelas="${k}">${k}</span>`)}</div></div>`) : h`<div class="ket">Tidak ada kemasan di rak saat ini.</div>`}
      <div class="tombol-baris" style="grid-template-columns: 1fr 1fr;"><div class="kaca-btn" data-aksi="lbAturBuka">batal</div><div class="kaca-btn aktif emas" data-aksi="lbAturSimpan">SIMPAN SETELAN LABEL</div></div>
      <div class="ket" style="font-size: 11px;">Kelas yang belum dipilih = baris kelas tidak dicetak. Saran awal diambil dari peta HET (medium / premium) bila ada. Mengubah umur simpan menggeser tanggal semua kemasan yang belum laku. Pastikan isi label sesuai aturan label beras yang berlaku — cek di kalender kepatuhan tiap 3 bulan.</div></div>`;
  }
  // paket S4 (19 Nov 2026): lembar "Label & kartu". Tiga tab: Barcode (kode → barang), Kartu (kartu NFC → pembeli), Buat label (barang di rak →
  // label ber-QR). Hanya pasangan yang BERLAKU yang tampil (tkDaftarKini); kabar ditampilkan DI DALAM lembar — kabar di belakang lembar tidak terlihat.
  function gambarTandaKenal(s, L1, muncul, kepala) {
    const semua = TK.tkDaftarKini(ambilTandaKenal()); const tab = s.tkTab === 'nfc' || s.tkTab === 'label' ? s.tkTab : 'barcode';
    const bc = semua.filter((x) => x.jenis === 'barcode'); const kartu = semua.filter((x) => x.jenis === 'nfc'); const rak = rakKini();
    const nKini = TK.tkJumlahLabel(s.tkLabelN) || 1;
    // owner 26 Nov 2026: pilihan isi label — kemasan: tanggal kemas (adukan yang masih tersisa); karung: QR kasir atau label tanggal masuk per kedatangan
    const pilihanLabel = (t) => { if (!t || t.kode) return ''; const pil = s.tkPilih || '';
      if (t.jalur === 'kemasan') { const P = LB.lbPilihanKemas(String(t.kunci), s.sekarang || undefined); const A = LB.lbAtur(); const I = LB.lbIsiKemasan({ kunci: String(t.kunci), nama: '' }, '', { tanggal: pil || (P[0] ? P[0].tanggal : '') }, A, LB.lbKop(), '');
        return h`<div class="bendera" data-k="tk-pilih"><span class="ket" style="align-self: center;">tanggal kemas</span>${P.length ? P.slice(0, 5).map((x, i) => h`<span class="pil ${(pil ? pil === x.tanggal : i === 0) ? 'nyala' : ''}" data-aksi="tkPilih" data-v="${x.tanggal}">${tanggalPendek(x.tanggal)}${x.status === 'lewat' ? ' · lewat' : x.status === 'dekat' ? ' · dekat' : ''}</span>`) : h`<span class="ket">belum ada adukan bertanggal — label tanpa tanggal</span>`}</div>
          <div class="ket" data-k="tk-isi">${I.baris.join(' · ')}${I.kurang.length ? ' · belum ada: ' + I.kurang.join(', ') : ''}</div>`; }
      if (t.jalur === 'karung') { const D = LB.lbKedatanganMerek(String(t.kunci), 4, Number(t.berat) || 0);   // JLC-5: baris kedatangan seberat karung chip ini
        return h`<div class="bendera" data-k="tk-pilih"><span class="pil ${pil ? '' : 'nyala'}" data-aksi="tkPilih" data-v="">QR kasir</span>${D.map((x) => h`<span class="pil ${pil === x.id ? 'nyala' : ''}" data-aksi="tkPilih" data-v="${x.id}">masuk ${tanggalPendek(x.tanggal)}</span>`)}</div>
          ${pil ? h`<div class="ket" data-k="tk-isi">label tanggal masuk tumpukan (tanpa QR): ${(() => { const KD = D.find((x) => x.id === pil); return KD ? LB.lbIsiTumpukan(String(t.kunci), KD.tanggal, KD.baris).baris.join(' · ') : ''; })()}</div>` : ''}`; }
      return ''; };
    const kotakLabel = (k) => h`<div class="pita-info emas" data-k="tk-cetak-${k}">${pilihanLabel(s.tkLabel)}<div class="bendera"><span class="ket" style="align-self: center;">berapa lembar</span>${[1, 2, 5, 10, 20, 50].map((n) => h`<span class="pil ${nKini === n ? 'nyala' : ''}" data-aksi="tkLabelN" data-n="${n}">${n}</span>`)}</div>
      <div class="tombol-baris" style="grid-template-columns: 1fr 1fr; grid-auto-flow: row;"><div class="kaca-btn" data-aksi="tkLabelBatal">batal</div><div class="kaca-btn aktif emas" data-aksi="tkLabelCetak">CETAK ${nKini} LABEL</div></div></div>`;
    const kotakLepas = (x, k) => h`<div class="pita-info awas" data-k="tk-lepas-${k}">Lepas ${x.jenis === 'nfc' ? 'kartu' : 'barcode'} <b>${TK.tkRingkasKode(x.kode)}</b> dari ${x.sasaran.nama}? Sesudah dilepas, ${x.jenis === 'nfc' ? 'kartu itu tidak memilih siapa pun' : 'scan kode itu tidak memilih barang apa pun'} sampai dipasangkan lagi.
      <div class="tombol-baris" style="grid-template-columns: 1fr 1fr; grid-auto-flow: row;"><div class="kaca-btn" data-aksi="tkLepasBatal">batal</div><div class="kaca-btn awas" data-aksi="tkLepas">YA, LEPAS</div></div></div>`;
    const sedangLepas = (x) => s.tkLepas && s.tkLepas.jenis === x.jenis && s.tkLepas.kode === String(x.kode);
    const barisBarcode = (x, i) => { const diRak = !!TK.tkChipDari(rak, x.sasaran); const buatan = String(x.kode).indexOf(TK.TK_AWALAN_LABEL) === 0;
      return h`<div class="baris-nama" data-k="tk-b-${i}" style="cursor: default; align-items: center;"><span><b>${x.sasaran.nama}</b><div class="ket">${buatan ? 'label toko' : 'barcode kemasan'} ${TK.tkRingkasKode(x.kode)} · sejak ${tanggalPendek(x.tanggal)}${diRak ? '' : ' · barangnya sedang tidak di rak'}</div></span>
        <span style="display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end;"><span class="kaca-btn kecil" data-aksi="tkLabelBuka" data-kode="${x.kode}">Cetak label</span><span class="kaca-btn kecil" data-aksi="tkLepasTanya" data-jenis="barcode" data-kode="${x.kode}">Lepas</span></span></div>
        ${s.tkLabel && s.tkLabel.kode === String(x.kode) ? kotakLabel('b' + i) : ''}${sedangLepas(x) ? kotakLepas(x, 'b' + i) : ''}`; };
    const barisKartu = (x, i) => h`<div class="baris-nama" data-k="tk-n-${i}" style="cursor: default; align-items: center;"><span><b>${x.sasaran.nama}</b><div class="ket">kartu ${TK.tkRingkasKode(x.kode)} · sejak ${tanggalPendek(x.tanggal)}</div></span>
        <span class="kaca-btn kecil" data-aksi="tkLepasTanya" data-jenis="nfc" data-kode="${x.kode}">Lepas</span></div>${sedangLepas(x) ? kotakLepas(x, 'n' + i) : ''}`;
    const barisRak = (c, i) => { const sa = TK.tkSasaranChip(c); if (!sa) return ''; const ada = TK.tkLabelBarang(ambilTandaKenal(), sa);
      const dipilih = s.tkLabel && !s.tkLabel.kode && s.tkLabel.jalur === sa.jalur && String(s.tkLabel.kunci) === sa.kunci && String(s.tkLabel.berat || '') === sa.berat;
      return h`<div class="baris-nama" data-k="tk-r-${sa.jalur}-${i}" style="cursor: default; align-items: center;"><span><b>${sa.nama}</b><div class="ket">${sa.jalur}${ada ? ' · sudah punya label toko ' + TK.tkRingkasKode(String(ada.kode).slice(TK.TK_AWALAN_LABEL.length)) : ' · belum punya label toko'}</div></span>
        <span class="kaca-btn kecil" data-aksi="tkLabelBuka" data-jalur="${sa.jalur}" data-kunci="${sa.kunci}" data-berat="${sa.berat}">${ada ? 'Cetak lagi' : 'Buat label'}</span></div>${dipilih ? kotakLabel('r' + sa.jalur + i) : ''}`; };
    const isiRak = TK.TK_JALUR_BARCODE.reduce((a, j) => a.concat(rak[j] || []), []);
    return h`${L1}<div class="lembar ${muncul}" data-k="lembar-tandaKenal">
      ${kepala('Label & kartu', 'barcode kemasan → barang · kartu → pembeli · label buatan toko')}
      <div class="bendera" data-k="tk-tab">
        <span class="pil ${tab === 'barcode' ? 'nyala' : ''}" data-aksi="tkTab" data-tab="barcode">Barcode · ${bc.length}</span>
        <span class="pil ${tab === 'nfc' ? 'nyala' : ''}" data-aksi="tkTab" data-tab="nfc">Kartu · ${kartu.length}</span>
        <span class="pil ${tab === 'label' ? 'nyala' : ''}" data-aksi="tkTab" data-tab="label">Buat label</span>
      </div>
      ${s.kabar ? h`<div class="pita-info ${s.kabarAwas ? 'awas' : ''}" data-k="kabar-tandaKenal" data-aksi="tutupKabar">${s.kabar}</div>` : ''}
      ${tab === 'barcode' ? h`<div class="ket">Mendaftarkan barcode baru: tutup lembar ini, scan kodenya, lalu ketuk barangnya di rak. Kemasan tanpa barcode → tab Buat label.</div>
        <div class="daftar-nama" style="max-height: 52vh;">${bc.map(barisBarcode)}${bc.length ? '' : h`<div class="ket">Belum ada barcode yang dipasangkan.</div>`}</div>` : ''}
      ${tab === 'nfc' ? h`<div class="ket">Mendaftarkan kartu baru: tutup lembar ini, tempelkan kartunya ke tablet, lalu pilih pembelinya. Kartu hilang → Lepas di sini.</div>
        <div class="daftar-nama" style="max-height: 52vh;">${kartu.map(barisKartu)}${kartu.length ? '' : h`<div class="ket">Belum ada kartu yang dipasangkan.</div>`}</div>` : ''}
      ${tab === 'label' ? h`<div class="ket">Untuk karung & kemasan yang tidak punya barcode pabrik: toko membuat kodenya sendiri, mencetaknya sebagai QR, lalu ditempel di kemasan. Scan label itu = barangnya terpilih. Kertas & ukuran label diatur di <a class="tautan" href="uji-cetak.html">Printer tablet ini</a>.</div>
        <div class="daftar-nama" style="max-height: 52vh;">${isiRak.map(barisRak)}${isiRak.length ? '' : h`<div class="ket">Tidak ada karung atau kemasan di rak saat ini.</div>`}</div>
        ${gambarAturLabel(s)}` : ''}
    </div>`;
  }

  K.dengar(() => { gambar(); gulirkan(akar, RP); });
  // ---- owner 7 Okt (J2, "Ya, simpan di perangkat"): keranjang & struk parkir BERTAHAN saat halaman dimuat ulang — penyimpanan SESI tab ini, per akun + hari ini
  //      (isi & batasnya: jual-logika susunSimpanKeranjang). Baru menulis sesudah pemulihan untuk akun yang masuk dicoba (app.js → pulihkanKeranjang), supaya
  //      keranjang kosong saat memuat tidak menghapus simpanan sebelum sempat dipulihkan. Mode privat Safari / penyimpanan penuh → diam, keranjang tetap jalan.
  //      Tinjauan 7 Okt: simpanan membawa id TAB ini (tab salinan tidak memulihkan keranjang tab asal) & penanda nota yang sedang dicatat (lihat jual-logika).
  let _simpanUid = null; let _mencatatNota = null;   // { trxId, ringkas } selama nota menunggu server
  const bacaSesi = (k) => { try { const v = sessionStorage.getItem(k); return v ? JSON.parse(v) : null; } catch (e) { return null; } };
  const tulisSesi = (k, v) => { try { if (v) sessionStorage.setItem(k, JSON.stringify(v)); else sessionStorage.removeItem(k); } catch (e) { /* mode privat / penuh */ } };
  const bacaSimpanan = () => bacaSesi(L.KUNCI_SIMPAN_KERANJANG);
  const tulisSimpanan = (v) => tulisSesi(L.KUNCI_SIMPAN_KERANJANG, v);
  // tanda tab: ditulis "dipakai" begitu layar dipasang, "ditinggal" saat halaman ditutup / dimuat ulang dengan wajar (pagehide); kembali dari tembolok mundur → dipakai lagi
  // web app layar penuh (iOS navigator.standalone / display-mode standalone) tidak punya tab untuk digandakan — dimatikan iOS di latar tanpa pagehide = tab yang sama
  const mandiri = L.webAppMandiri(typeof navigator !== 'undefined' ? navigator : null, typeof window !== 'undefined' ? window : null);
  const _tab = L.bacaTandaTab(bacaSesi(L.KUNCI_TAB_KERANJANG), Date.now().toString(36) + Math.random().toString(36).slice(2, 10), mandiri);
  const tandaiTab = (ditinggal) => tulisSesi(L.KUNCI_TAB_KERANJANG, { id: _tab.id, ditinggal: !!ditinggal });
  tandaiTab(false);
  if (typeof window !== 'undefined' && window.addEventListener) {
    window.addEventListener('pagehide', () => tandaiTab(true));
    window.addEventListener('pageshow', (e) => { if (e && e.persisted) tandaiTab(false); });
  }
  const simpanKeranjang = (s) => { if (_simpanUid) tulisSimpanan(L.susunSimpanKeranjang(s, _simpanUid, hariIniIso(s.sekarang || new Date()), { tab: _tab.id, mencatat: _mencatatNota })); };
  // nota yang sedang dikirim: ditulis SEBELUM dokumennya diserahkan ke penulis (sinkron), dilepas sesudah hasilnya diketahui
  function tahanSimpanan(nota) { _mencatatNota = nota; simpanKeranjang(S()); }
  function lepasSimpanan() { if (!_mencatatNota) return; _mencatatNota = null; simpanKeranjang(S()); }
  K.dengar(simpanKeranjang);
  function pulihkanKeranjang(akun) {
    const uid = akun && akun.uid ? String(akun.uid) : ''; if (!uid || _simpanUid === uid) return;
    _simpanUid = uid;
    const p = L.pulihSimpanKeranjang(bacaSimpanan(), uid, hariIniIso(S().sekarang || new Date()), S(), _tab.id);
    if (p) { _rakBasi = true; set(p); } else simpanKeranjang(S());   // akun lain / hari lain / layar sudah berisi → simpanan diganti keadaan sekarang (kosong = dihapus)
  }
  function lupakanSimpanan() { _simpanUid = null; tulisSimpanan(null); }
  let _jamUrung = null;
  K.dengar((s) => { clearTimeout(_jamUrung); if (s.notaTerakhir) _jamUrung = setTimeout(gambar, Math.max(0, L.BATAS_URUNGKAN_DETIK * 1000 - (Date.now() - s.notaTerakhir.pada) + 50)); });
  const gambarGulir = () => { gambar(); gulirkan(akar, RP); };
  dengarkan((nama) => { if (!BUKAN_RAK.has(nama)) _rakBasi = true; nanti(gambarGulir); });
  gambar(); gulirkan(akar, RP);
  // paket S2a (19 Nov 2026): scanner tablet saat layar Jual di depan (app.js yang memanggil). QR struk toko → lembar struk nota itu terbuka
  // (cetak ulang, WhatsApp, retur dari lembar yang sama). Kode lain = barcode barang (paket S2b, pindaiBarcode).
  // owner 16 Des 2026 (bayar bon yang rapi): QR bukti bayar / struk sisa bon = kode halaman cek bon → Pelanggan › Bon orang itu, lembar bayar terbuka.
  // Kodenya tidak dikenal perangkat ini (tautan dicabut, atau akun ini belum boleh membaca daftar cek bon) → dikatakan, tidak menebak orangnya.
  function pindaiBon(kode) {
    const D = BP.bpSemua().find((d) => String(d.id) === String(kode));
    if (!D) { lampu('lampuAsing'); return set({ kabar: 'QR ini halaman cek bon pelanggan, tapi kodenya tidak dikenal perangkat ini (tautannya sudah dicabut, atau akun ini belum boleh membaca daftar cek bon) — buka Pelanggan › Bon dan cari namanya', kabarAwas: true }); }
    const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'terimaBon'); if (!tb.boleh) return set({ kabar: tb.kalimat, kabarAwas: true });
    if (!opsi.bukaBayarBon) return set({ kabar: 'Bayar bon dicatat di layar Pelanggan › Bon', kabarAwas: true });
    lampu('lampuKenal'); opsi.bukaBayarBon(D.kunci, {});
  }
  function pindai(teks) {
    const u = TK.tkUraiPindai(teks); if (!u || terkunci()) return;
    if (u.jenis === 'lain') return pindaiBarcode(u.kode);
    if (u.jenis === 'rusak') { lampu('lampuAsing'); return set({ kabar: 'QR struk tidak terbaca utuh — scan ulang, atau cari notanya di Riwayat', kabarAwas: true }); }
    if (u.jenis === 'sj') return pindaiSJ(u.id);   // owner 26 Nov 2026 (QR satu pintu): lembar surat jalan
    if (u.jenis === 'bon') return pindaiBon(u.kode);   // owner 16 Des 2026: bukti bayar bon / struk sisa bon → lembar bayar orang itu
    if (!TK.tkLembarBolehDiganti(S().lembar)) return set({ kabar: 'Struk ter-scan, tapi lembar ini masih terbuka — tutup dulu, lalu scan lagi', kabarAwas: true });
    if (!ST.notaDari(u.kunci)) return set({ kabar: 'Nota dari struk ini tidak ada di data perangkat ini — mungkin nota lama yang sudah ditutup bukunya', kabarAwas: true });
    lampu('lampuKenal');
    aksi.bukaStruk({ trx: u.kunci.trxId, grup: u.kunci.grupNota, id: u.kunci.id, scan: true });
  }
  // owner 26 Nov 2026 (QR satu pintu, A): lembar toko surat jalan yang dibawa pulang pengantar di-scan → masih di jalan: tanda terimanya terbuka (uang
  // bayar di tempat terisi sisa tagihnya — ajTerimaBuka yang sama dengan tombol "diterima →", hak akun ikut diperiksa di sana); sudah diterima tapi uang
  // bayar di tempat belum pulang: isian setor terbuka (ajSetorBuka); selain itu daftar Antar tersaring ke surat jalan itu + kabar keadaannya.
  function pindaiSJ(id) {
    const s = S(); if (!TK.tkLembarBolehDiganti(s.lembar) && s.lembar !== 'antar') return set({ kabar: 'Surat jalan ter-scan, tapi lembar ini masih terbuka — tutup dulu, lalu scan lagi', kabarAwas: true });
    const sj = AJ.ajCari(id); if (!sj) { lampu('lampuAsing'); return set({ kabar: 'Surat jalan dari kertas ini tidak ada di data perangkat ini', kabarAwas: true }); }
    lampu('lampuKenal');
    if (sj.status === 'berangkat') return aksi.ajTerimaBuka({ id: sj.id });
    // PRM-3: gagal antar = barangnya kembali, tidak ada uang di pengantar — tidak pernah "belum disetor"; merah = gagal yang belum dibereskan owner
    const K = AJ.ajKeadaan(sj, hariIniIso(s.sekarang || new Date())); const U = AJ.ajUangSJ(K);
    set({ lembar: 'antar', ajSaring: String(sj.noSJ || ''), ajAlasan: null, ajSetor: null, kabar: 'Surat jalan ' + sj.noSJ + ' sudah ' + K.statusTeks + (U.uang > 0 ? ' — uang bayar di tempat ' + RP(U.uang) + ' belum disetor' : U.gagal ? ' — ' + U.gagal : ''), kabarAwas: U.awas });
    if (U.uang > 0 && sj.status === 'diterima') aksi.ajSetorBuka({ id: sj.id });
  }
  // paket S2b: barcode barang. Dikenal → lembar jumlah barang itu terbuka (jalur yang sama dengan mengetuk chipnya: tidak ada logika harga baru);
  // belum dikenal → mode daftar: kasir mengetuk barangnya di rak, sekali, lalu barcode itu dikenal seterusnya.
  function pindaiBarcode(mentah) {
    const kode = TK.tkKode('barcode', mentah);
    if (!kode) return set({ kabar: 'Kode yang ter-scan tidak bisa dipakai sebagai barcode barang', kabarAwas: true });
    if (!TK.tkLembarBolehDiganti(S().lembar)) return set({ kabar: 'Barcode ter-scan, tapi lembar ini masih terbuka — tutup dulu, lalu scan lagi', kabarAwas: true });
    const d = TK.tkCari(ambilTandaKenal(), 'barcode', kode);
    if (!d && TJ.aktif()) return TJ.asing();
    if (!d) { lampu('lampuAsing'); return set({ tk: { jenis: 'barcode', kode, mode: 'daftar', pada: Date.now() }, lembar: null, pilih: null, kabar: '' }); }
    lampu('lampuKenal');
    if (TJ.aktif()) { const cT = TK.tkChipDari(rakKini(), d.sasaran); if (cT) return TJ.ambil(cT); return set({ kabar: String(d.sasaran.nama || d.sasaran.kunci) + ' sedang tidak ada di stok', kabarAwas: true }); }
    const c = TK.tkChipDari(rakKini(), d.sasaran); const kenal = { jenis: 'barcode', kode, mode: 'kenal', nama: String(d.sasaran.nama || d.sasaran.kunci) };
    if (!c) return set({ tk: kenal, kabar: 'Barcode ini = ' + kenal.nama + ', tapi barangnya sedang tidak ada di rak (habis, belum berharga, atau diarsipkan)', kabarAwas: true });
    set(Object.assign({ isiW: null, tk: kenal }, L.ketukChip(S(), c)));
  }
  // paket S2b: kartu NFC ditempel saat layar Jual di depan (app.js yang memanggil). Dikenal → pembelinya terpilih (jalur yang sama dengan memilih
  // namanya: harga tingkat & bon ikut); belum dikenal → lembar pembeli terbuka, nama yang dipilih jadi pemilik kartu itu.
  function tempel(uidMentah) {
    const kode = TK.tkKode('nfc', uidMentah); if (!kode || terkunci()) return;
    const s = S();
    if (!TK.tkLembarBolehDiganti(s.lembar) && s.lembar !== 'pelanggan') return set({ kabar: 'Kartu terbaca, tapi lembar ini masih terbuka — tutup dulu, lalu tempel lagi', kabarAwas: true });
    const d = TK.tkCari(ambilTandaKenal(), 'nfc', kode); const nama = d ? String(d.sasaran.nama || '').trim() : '';
    if (!nama) { lampu('lampuAsing'); return set({ tk: { jenis: 'nfc', kode, mode: 'daftar', pada: Date.now() }, lembar: 'pelanggan', cariPelanggan: '', kabar: '' }); }
    lampu('lampuKenal');
    const g = L.gantiPelanggan(SBN(), nama);
    set(Object.assign(s.lembar === 'pelanggan' ? { lembar: null, cariPelanggan: '' } : {}, { tk: null }, g, g.kabar ? {} : { kabar: 'Kartu pelanggan: ' + nama, kabarAwas: false }));
  }
  // putaran 23c: keranjang tidak terbawa ke akun berikutnya — app.js menanyakannya saat Keluar lalu melupakannya
  // layar toko: datang lagi ke Jual = tampilan toko (sesudah riwayat / retur di tampilan lama); pergi = dock & bilah samping kembali
  const tampilkan = (ya) => { const tadi = _tampil; _tampil = !!ya; if (!_tampil) document.body.classList.remove('toko-nyala'); else if (!tadi && TJ.bisa()) { if (S().tjLama) set({ tjLama: false, jalur: 'sering' }); _kotor = true; } if (_tampil && !tadi && (_kotor || !akar.firstElementChild)) { _kotor = false; segera(gambarGulir); } };
  return { keadaan: K, gambar, gambarGulir, layarToko: () => TJ.bisa(), tampilkan, belumDisimpan: () => L.barisBelumDisimpan(K.baca()), adaIsianLain: () => L.adaIsianLain(K.baca()) || !!(TJ.adaIsi && TJ.adaIsi()), pulihkanKeranjang, pindai, tempel,
    lupakanOrang: () => { lupakanSimpanan(); K.setel((s) => L.keadaanOrangBerikutnya(s)); } };   // owner 7 Okt: simpanan keranjang ikut dilupakan saat ganti orang
}
