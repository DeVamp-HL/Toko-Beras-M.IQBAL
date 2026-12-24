// LAYAR UANG — GAMBAR & KETUKAN. Enam keluarga dalam satu layar (dikunci owner 17–18 Sep 2026): K1 Uang keluar (Pita Laci) · K2 Orang & upah (Buku Upah) ·
// K3 Owner & toko (Timbangan) · K4 Pindah uang (Tiga Tempat Uang bergambar) · K5 Tutup hari (Lembar Tutup) · K6 Tutup buku (Berita Acara).
// Angka & dokumen di uang-logika.js (bersama + K1 + K4), upah-logika.js, owner-toko-logika.js, tutup-hari-logika.js, tutup-buku-logika.js (tanpa DOM, dijaga uji_uang_baru.py).
// Satu markup tiga lebar: HP = tab / tumpukan; Tablet = dua kolom; Mac = tiga kolom.
import { nanti, segera } from '../inti/jadwal.js';   // owner 29 Sep: bunyi data/status digabung sekali per bingkai (lag & freeze)
import { h, mentah, pasang, delegasi } from '../inti/dom.js';
import { terkunci } from '../inti/kunci.js';
import { buatKeadaan } from '../inti/keadaan.js';
import { pasangIsian } from '../inti/isian.js';
import { RP, ANGKA, KG, tanggalPendek , tanggalTutupAktif } from '../inti/format.js';
import * as UG from './uang-logika.js';
import * as UP from './upah-logika.js';
import * as TP from './titipan-logika.js';   // owner 21 Nov 2026: titipan uang keluar & pesan dari tablet
import * as OT from './owner-toko-logika.js';
import * as TD from './tutup-hari-logika.js';
import * as HL from './tutup-tablet-logika.js';   // owner 22 Nov 2026 (paket ④): hitungan laci dari tablet
import * as LH from './laci-logika.js';
import { tbDaftar } from './tablet-logika.js';   // owner 18 Des 2026: siapa yang menghitung laci = orang di Peran & persetujuan › Orang di tablet   // paket P6 (owner 27 Nov 2026, A119 + A82): alarm & tren selisih laci, penjelasan susulan
import * as BK from './tutup-buku-logika.js';
import * as KP from './kunci-periode-logika.js';
import * as PST from './periksa-sesudah-logika.js';   // Paket C (7 Okt): pemeriksaan sesudah tutup buku — aplikasi memeriksa sendiri
import * as WB from './wadah-bernama-logika.js';   // putaran 39 (owner 29 Sep e): kartu Cek wadah di lembar tutup
import * as KR from './kas-rekening-logika.js';   // owner 26 Nov 2026: cocok rekening usaha (keluarga Rekening) & setor ke bank
import * as FB from './foto-bon-logika.js';   // owner 26 Nov 2026: foto nota kas kecil (pengecil foto yang sama dengan foto bon pemasok)
import { tombolAkun, bukanOwner } from './akses-layar.js';
import { waktuSekarang, webAppMandiri } from './jual-logika.js';
import { ssBerkasCadangan, susunCatatCadangan } from './sistem-logika.js';
import { gulirkan, sekali } from '../inti/gerak.js';
import { KABAR_MENYIMPAN, sumberData, dengarkan, tulisDokumen, arsipkanDokumen, bacaArsipTahun, pulihkanArsip, kabarKiriman, kunciLuarCache, cacheMentah } from '../data/toko.js';
import { kbSusunTugasOwner, KB_TUGAS_OWNER } from './kabar-baru-logika.js';
import * as JG from './jaga-logika.js';   // owner 28 Nov 2026 (rules v27): absen jaga dari PIN tablet   // owner 28 Nov 2026 (rules v27): minta foto bukti titipan
import { hbKalimatBelum } from '../data/hemat-baca.js';   // hemat baca nyala (#111): SATU sumber kelengkapan data perangkat ini
import * as PR from '../inti/printer.js';   // owner 21 Nov 2026: slip upah & rekap tutup hari dicetak langsung di tablet
import { asliAda, printerSibuk, masihMencetak, hasilTakDiketahui, KALIMAT_MASIH_MENCETAK, KALIMAT_TAK_DIKABARI } from '../inti/perangkat.js';

const IKON = {
  gelap: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>',
  terang: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/></svg>',
  // gambar SESUAI NAMANYA (perintah owner 17 Sep 2026: "jangan tabung berisi"): laci = meja kasir berlaci, brankas = kotak besi berputaran kunci, rekening = gedung bank
  laci: '<svg viewBox="0 0 96 72" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="12" y="10" width="72" height="20" rx="4"/><path d="M20 20h28M56 20h20"/><path d="M8 34h80l-4 28H12z"/><path class="isi-emas" d="M16 38h64l-2.6 18H18.6z"/><path d="M36 35l-1.5 24M60 35l1.5 24"/><path class="emas" d="M40 66h16"/><circle class="emas" cx="48" cy="47" r="4.5"/></svg>',
  brankas: '<svg viewBox="0 0 96 72" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="16" y="6" width="64" height="54" rx="7"/><rect class="isi-emas" x="23" y="13" width="50" height="40" rx="4"/><rect x="23" y="13" width="50" height="40" rx="4"/><circle class="emas" cx="42" cy="33" r="9"/><path class="emas" d="M42 24v4M42 38v4M33 33h4M47 33h4M42 33l4-3"/><path d="M62 24v18M62 33h5"/><path d="M16 18h-3M16 48h-3"/><path d="M24 60v6M72 60v6"/></svg>',
  amplop: '<svg viewBox="0 0 96 72" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect class="isi-emas" x="22" y="8" width="52" height="30" rx="3"/><path d="M30 16h20M30 23h14"/><rect x="12" y="22" width="72" height="44" rx="5"/><path d="M12 26 48 50 84 26"/></svg>',
  rekening: '<svg viewBox="0 0 96 72" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path class="isi-emas" d="M48 6 86 24H10z"/><path d="M48 6 86 24H10z"/><circle class="emas" cx="48" cy="17" r="2.6"/><path d="M14 28h68"/><path d="M22 32v22M38 32v22M58 32v22M74 32v22"/><path d="M12 58h72M8 65h80"/></svg>',
};
const KUNCI_KELUARGA = 'miqbal_baru_uang_keluarga', KUNCI_DRAF_TUTUP = 'miqbal_baru_draf_tutup', KUNCI_TITIK = 'miqbal_titik_kas_v1';
const simpanLokal = (k, v) => { try { if (v !== null && v !== undefined) localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v)); else localStorage.removeItem(k); } catch (e) { /* abaikan */ } };
const bacaLokal = (k, json) => { try { const v = localStorage.getItem(k); return v === null ? null : json ? JSON.parse(v) : v; } catch (e) { return null; } };
const TEMPAT3 = [['laci', 'Laci'], ['brankas', 'Brankas'], ['rekening', 'Rekening']];
const TEMPAT4 = TEMPAT3.concat([['amplop', 'Amplop laba']]);   // owner 17 Nov (butir 4): amplop laba bisa diambil & dipindah owner
// K33 (owner 2 Des 2026): tinggal = isian "tinggal di laci malam ini" (null = setelan kembalian) — draf malam ini saja, tidak pernah ditulis ke setelan
// owner 18 Des 2026: nama pilihan "yang menghitung laci" (kosong = owner belum mengatur orang di tablet → tidak ditanya) & penjaga tutup hari tanpa penghitung
function namaPenghitung() { const n = tbDaftar().filter((o) => o.aktif).map((o) => o.nama); if (n.length && n.indexOf('Owner') < 0) n.unshift('Owner'); return n; }
function tdPerluPenghitung(d, H) {
  const N = namaPenghitung(); if (!N.length || (H && H.tablet)) return '';
  return N.indexOf(String(d.dihitungOleh || '')) >= 0 ? '' : 'Pilih dulu siapa yang menghitung laci malam ini (di bawah hitungan pecahan) — supaya selisihnya bisa dilacak per orang';
}
const DRAF_TUTUP_KOSONG = () => ({ lembar: {}, receh: 0, alasan: '', rekPilih: '', rekNyata: '', sisih: null, tinggal: null, timbang: {}, status: {} });
const LANGKAH_KOSONG = () => ({ periksa: '', cadangan1: '', arsip: '', saldo: '', paraf: '', kunci: '', cadangan2: '' });

export function pasangLayarUang(akar, opsi) {
  // putaran 23d: keadaan awal sebagai FUNGSI — dipanggil ulang saat ganti orang (inti/isian.js)
  const awal = () => ({ keluarga: UG.KELUARGA_UANG.some((k) => k[0] === bacaLokal(KUNCI_KELUARGA)) ? bacaLokal(KUNCI_KELUARGA) : 'keluar', kabar: '', kabarAwas: false,
    tabK: 'hari', catat: { untuk: 'toko', dari: 'laci', perlu: '', ketik: '', catatan: '', nota: '', alasanKas: '', alasanNota: '' }, paksa: null, urung: null, bayarT: null, ttBuka: null, aturK: null,
    aturKs: null, notaBuka: null, notaFoto: null, fotoN: 0, crBulan: '', crBerkas: null, crDraf: null, aturCr: null, crYakin: '',   // owner 26 Nov 2026: kas kecil & cocok rekening
    orangU: '', lembarU: null, kasbonK: { ketik: '', alasan: '' }, potongU: 'semua', bonusU: { ketik: '', alasan: '' }, slipTeks: '', aturU: null, karyawanDraf: null,
    aksiO: null, bukti: '', urungO: null,
    pindah: null, urungP: null, aturP: null, rekIsi: null, brkIsi: null,
    draf: null, koreksi: false, yakinUlang: false, aturT: null, lhJelas: null, lhTren: false, rekapTeks: '', bukaRumus: false, cekYakin: null,
    modeB: 'latihan', langkahB: LANGKAH_KOSONG(), parafB: { owner: false, saksi: false }, saksiB: '', siapKunci: false, lewatiG3: false, progres: null, aturB2: null, cad1: '', arsipNama: '', selesaiLatihan: false, sesudahLive: null, sibuk: false, yakinSelesai: null,
    kpCentang: {}, kpPutus: {}, kpSiap: false, kpBuka: null, kpAtur: null, kpYakinLupa: null, bkPutus: {}, pstRinci: false });
  const K = buatKeadaan(awal());
  const ISIAN = pasangIsian(K, awal, ['catat', 'aturKs', 'notaBuka', 'crDraf', 'aturCr', 'bayarT', 'ttBuka', 'hlTolak', 'aturK', 'kasbonK', 'bonusU', 'aturU', 'karyawanDraf', 'aksiO', 'bukti', 'pindah', 'aturP', 'rekIsi', 'brkIsi', 'draf', 'aturT', 'lhJelas', 'langkahB', 'parafB', 'saksiB', 'cad1', 'arsipNama', 'kpCentang', 'kpPutus', 'kpBuka', 'kpAtur', 'bkPutus'], [[KUNCI_DRAF_TUTUP, (t) => { try { return JSON.parse(t).iso === iso(); } catch (e) { return false; } }]]);
  const set = (p) => K.setel(p); const st = () => K.baca();
  let tampil = false; let _kotor = true;   /* owner 29 Sep (lag): permintaan gambar saat tersembunyi cukup MENANDAI; saat dibuka digambar hanya kalau kotor */ const kini = () => opsi.sekarang() || new Date(); const waktu = () => waktuSekarang(opsi.sekarang() || undefined); const iso = () => waktu().tanggal;
  // sanggahan layar mulus 7 Okt: dibuka lagi tanpa data baru tetap digambar ulang bila hari, hari tutup aktif (jam 12 siang) atau titik kas perangkat
  // berubah sejak gambar terakhir (kunciLuarCache) — semuanya tidak menaikkan versi data
  let _kunciLuar = ''; const kunciLuar = () => kunciLuarCache(kini());
  const lebar = () => (window.matchMedia('(min-width: 1100px)').matches ? 'mac' : window.matchMedia('(min-width: 720px)').matches ? 'tablet' : 'hp');
  const lokal = () => (opsi.lokal ? opsi.lokal() : {});
  // Paket C: keadaan muat data di perangkat ini untuk kartu "Pemeriksaan sesudah tutup buku" — koleksi yang belum dimuat / ditolak server, atau perangkat tanpa
  // internet (angka dari simpanan perangkat) = "belum bisa diperiksa". Salinan perangkat per koleksi dibaca logikanya sendiri (toko.js koleksiDariCache).
  const muatData = () => { const S = sumberData(); const L = lokal(); if (S.jenis === 'cadangan') return { siap: true, siapN: 0, total: 0, ditolak: [], offline: false };
    if (S.jenis !== 'firestore') return { siap: false, siapN: 0, total: 0, ditolak: [], offline: !!L.offline };
    const total = Number(L.koleksiTotal) || 0, siapN = Number(L.koleksiSiap) || 0;
    // hemat baca NYALA (#111): koleksi yang BELUM LENGKAP di perangkat ini + sebabnya (SATU sumber: hemat-baca.js hbBelumLengkap → firebase.js hematKeadaan →
    // app.js lokalPerangkat) → pstKurang "belum bisa diperiksa". Saklar mati: kolom `hemat` tidak ada — keadaan muat sama persis dengan sebelumnya
    const hb = hematNyala(L) ? { hemat: Object.assign({}, L.hemat.belumLengkap || {}) } : {};
    return Object.assign({ siap: !total || siapN >= total, siapN, total, ditolak: Array.isArray(L.ditolak) ? L.ditolak.slice() : [], offline: !!L.offline }, hb); };
  const hematNyala = (L) => !!(L && L.hemat && L.hemat.nyala);
  /** Hemat baca nyala & data perangkat ini belum lengkap untuk keputusan yang membaca seluruh buku → kalimat toko; '' = lengkap / saklar mati. */
  const hematBelum = (perlu) => { const L = lokal(); return hematNyala(L) ? hbKalimatBelum(L.hemat.belumLengkap, perlu) : ''; };

  async function tulis(r, tanpaKabar) {
    if (r.tolak) { set({ kabar: r.tolak, kabarAwas: true }); return false; }
    if (!tanpaKabar && ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length))) set({ kabar: KABAR_MENYIMPAN, kabarAwas: false });   // paket B (2 Des 2026): kabar sejak ketukan pertama
    try {
      // putaran 25: hapus + dokumen dalam SATU kiriman (atomik; dulu dua kiriman — hapus bisa masuk tanpa penggantinya)
      let x = null; if ((r.dokumen && r.dokumen.length) || (r.hapus && r.hapus.length)) { x = await tulisDokumen(r.dokumen || [], r.hapus, { jejakHapus: r.jejakHapus }); if (x && x.gagal) { set({ kabar: 'DITOLAK: ' + x.pesan, kabarAwas: true }); return false; } }
      if (!tanpaKabar) set(Object.assign({}, r.patch || {}, { kabar: kabarKiriman(x, (r.patch || {}).kabar || ''), kabarAwas: !!(r.patch || {}).kabarAwas })); else if (r.patch) { const p = Object.assign({}, r.patch); delete p.kabar; delete p.kabarAwas; set(p); }
      return true;
    } catch (e) { set({ kabar: 'GAGAL menyimpan: ' + (e && e.message ? e.message : e), kabarAwas: true }); return false; }
  }
  const keAtas = () => { try { window.scrollTo({ top: 0, behavior: 'smooth' }); } catch (e) { window.scrollTo(0, 0); } };
  // owner 7 Okt (Safari, sisa #104): tanpa 'noopener' — window.open(…, 'noopener') SELALU mengembalikan null walau jendelanya terbuka, jadi kabar
  // "peramban menahan jendela WhatsApp" dulu muncul tiap kali. Pemutusan opener dilakukan sendiri sesudah jendela terbuka (pola laporan.js).
  const bukaWa = (teks) => { try { const w = window.open('https://wa.me/?text=' + encodeURIComponent(teks), '_blank'); if (w) { try { w.opener = null; } catch (e) { /* jendela sudah pindah asal */ } } return w; } catch (e) { return null; } };
  // audit P2 (C2): web app layar penuh (ikon di layar utama) — pemeriksa yang SAMA dengan Jual (jual-logika webAppMandiri)
  const mandiri = () => webAppMandiri(typeof navigator !== 'undefined' ? navigator : null, typeof window !== 'undefined' ? window : null);
  // owner 21 Nov 2026: di aplikasi tablet dialog cetak hanya berkelebat lalu hilang, jadi tombol Cetak terasa mati. Di tablet slip upah &
  // rekap tutup hari dicetak LANGSUNG ke printer struk (gaya teks) dan hasilnya dikabarkan; di peramban (HP, Mac) tetap dialog cetak.
  // Satu cetakan pada satu waktu: selama cetakan lain belum dikabari printer, tidak ada yang dikirim.
  // paket A (UK-12): rekap tutup hari untuk Kirim WA & Cetak — teks malam ini, atau (sesudah aplikasi dibuka ulang) disusun dari DOKUMEN tutupHari tersimpan
  const rekapTutupTeks = () => { const R = TD.ringkasHari(isoTutup()); return st().rekapTeks || (R.sudah ? TD.teksRekap(TD.tdHitungDariDok(R.sudah), isoTutup(), R.sudah.jam) : ''); };
  const cetak = (teks, nama) => {
    if (!asliAda()) { const pre = document.getElementById('cetakStruk'); if (pre) pre.textContent = teks; try { window.print(); } catch (e) { /* abaikan */ } return; }
    if (!String(teks || '').trim()) return set({ kabar: 'Belum ada ' + nama.toLowerCase() + ' untuk dicetak', kabarAwas: true });
    if (printerSibuk()) return set({ kabar: KALIMAT_MASIH_MENCETAK, kabarAwas: true });
    set({ kabar: 'Mencetak ' + nama.toLowerCase() + '…', kabarAwas: false });
    PR.cetakTeks(teks).then((r) => set({ kabar: nama + ' tercetak lewat ' + PR.namaJalur(r.jalur) + (r.cadanganDari ? ' — jalur yang dipilih tidak jalan (' + r.cadanganDari + ')' : ''), kabarAwas: !!r.cadanganDari }))
      .catch((e) => {
        if (masihMencetak(e)) return set({ kabar: KALIMAT_MASIH_MENCETAK, kabarAwas: true });
        if (hasilTakDiketahui(e)) return set({ kabar: KALIMAT_TAK_DIKABARI, kabarAwas: true });
        set({ kabar: nama + ' TIDAK tercetak: ' + (e && e.message ? e.message : e), kabarAwas: true });
      });
  };
  const unduh = (isi, nama) => { const teks = JSON.stringify(isi, null, 2); let bytes = teks.length; try { const blob = new Blob([teks], { type: 'application/json' }); bytes = blob.size; const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = nama; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 1000); return bytes; } catch (e) { return -1; } };
  const setelUrung = (kunci, daftar) => { const p = {}; p[kunci] = daftar && daftar.length ? { daftar, sampai: Date.now() + 90000 } : null; set(p); };
  const isoTutup = () => tanggalTutupAktif(kini());   // audit 39b no. 1: K5 menutup hari dagang — lewat tengah malam (sebelum jam 12) = hari kemarin
  const draf = () => { const s = st(); if (s.draf && s.draf.iso === isoTutup()) return s.draf; const lokalD = bacaLokal(KUNCI_DRAF_TUTUP, true); const d = lokalD && lokalD.iso === isoTutup() ? lokalD : Object.assign({ iso: isoTutup() }, DRAF_TUTUP_KOSONG()); return d; };
  const ubahDraf = (patch) => { const d = Object.assign({}, draf(), patch); simpanLokal(KUNCI_DRAF_TUTUP, d); set({ draf: d, kabar: '' }); };
  // K32: akun yang membuka layar ini owner (atau mode cadangan tanpa akun = perangkat owner) — tombol "ini terjadi sebelum dihitung" hanya untuk owner
  const akunOwner = () => !bukanOwner(opsi.akun ? opsi.akun() : null);
  const setelTitik = (t) => { if (t) simpanLokal(KUNCI_TITIK, Object.assign({ id: 'titikKas' }, t)); };
  // ---- owner 26 Nov 2026 (A37): FOTO NOTA kas kecil — dikecilkan di perangkat (foto-bon-logika), disimpan di koleksi fotoBon (idBon 'uk-' + id catatan) SEBELUM
  // catatannya ditulis: catatan yang menyebut foto selalu punya foto. Foto disimpan di memori layar (bukan keadaan isian), jadi muat ulang = pilih foto lagi.
  let fotoNota = null, fotoTanda = null; const fotoSim = {};
  const alatFoto = () => ({
    buka: async (berkas) => {
      if (typeof createImageBitmap === 'function') { try { const g = await createImageBitmap(berkas, { imageOrientation: 'from-image' }); return { lebar: g.width, tinggi: g.height, gambar: g }; } catch (e) { /* jatuh ke <img> */ } }
      const url = URL.createObjectURL(berkas);
      try { const img = await new Promise((jadi, gagal) => { const i = new Image(); i.addEventListener('load', () => jadi(i)); i.addEventListener('error', () => gagal(new Error('gambar tidak terbaca'))); i.src = url; }); return { lebar: img.naturalWidth, tinggi: img.naturalHeight, gambar: img }; }
      finally { setTimeout(() => URL.revokeObjectURL(url), 30000); }
    },
    jpeg: (g, w, t, mutu) => { const c = document.createElement('canvas'); c.width = w; c.height = t; const x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, w, t); x.drawImage(g, 0, 0, w, t); return c.toDataURL('image/jpeg', mutu); },
  });
  const fotoFirestore = () => !!(opsi.foto && opsi.foto.ada && opsi.foto.ada());
  async function fotoNotaDipilih(el) {
    const f = ((el && el.files) || [])[0]; const untuk = el.dataset.fotoNota; if (el) el.value = ''; if (!f) return;
    set({ kabar: 'Mengecilkan foto nota…', kabarAwas: false }); const hasil = await FB.fbnKecilkan(f, alatFoto());
    if (hasil.tolak) return set({ kabar: hasil.tolak, kabarAwas: true });
    if (untuk === 'tanda') fotoTanda = hasil; else fotoNota = hasil;
    set({ fotoN: (st().fotoN || 0) + 1, kabar: 'Foto nota siap (' + FB.fbnKB(hasil.byte) + ') — disimpan bersama catatannya', kabarAwas: false });
  }
  /** Kirim satu foto nota untuk catatan idDok → { ok, id, antre } | { gagal, pesan }. Mode cadangan = simulasi di memori layar. */
  async function kirimFotoNota(hasil, idDok, w) {
    const r = FB.fbnSusunSimpan({ id: 'uk-' + idDok, pemasok: 'Nota uang keluar', tanggal: w.tanggal }, hasil, w, [], 0); if (r.tolak) return { gagal: true, pesan: r.tolak };
    const x = fotoFirestore() ? await opsi.foto.simpan(r.data) : { ok: true, simulasi: true, data: r.data };
    if (x && x.gagal) return { gagal: true, pesan: /permission/i.test(x.pesan || '') ? 'server menolak tempat foto (rules foto bon v7)' : x.pesan };
    if (x && x.simulasi) fotoSim['uk-' + idDok] = (fotoSim['uk-' + idDok] || []).concat([r.data]);
    return { ok: true, id: String(r.data.id), antre: !!(x && x.antre), simulasi: !!(x && x.simulasi) };
  }
  // ---- owner 26 Nov 2026 (A35 · B128): berkas mutasi rekening — dibaca sebagai teks di perangkat (CSV / TSV / teks); isinya TIDAK disimpan, hanya hasil cocoknya
  async function berkasMutasiDipilih(el) {
    const f = ((el && el.files) || [])[0]; if (el) el.value = ''; if (!f) return;
    if (f.size > 3 * 1024 * 1024) return set({ kabar: 'Berkas ' + f.name + ' lebih dari 3 MB — pilih rentang tanggal yang lebih pendek', kabarAwas: true });
    let teks = ''; try { teks = await f.text(); } catch (e) { return set({ kabar: 'Berkas tidak terbaca sebagai teks: ' + String((e && e.message) || e) + ' — simpan sebagai CSV / teks dulu', kabarAwas: true }); }
    if (/^%PDF/.test(teks)) return set({ kabar: 'Berkas PDF belum bisa dibaca langsung — buka PDF-nya, salin barisnya, lalu tempel di kotak "tempel mutasi"', kabarAwas: true });
    set({ crBerkas: { nama: f.name, teks: teks.slice(0, 600000), bentuk: null }, kabar: '' });
  }

  const AKSI = {
    keluarga: ({ nama }) => { simpanLokal(KUNCI_KELUARGA, nama); set({ keluarga: nama, kabar: '', paksa: null, bayarT: null, ttBuka: null, lembarU: null, aksiO: null, bukti: '', pindah: null }); },
    mode: () => opsi.gantiMode(), tutupKabar: () => set({ kabar: '' }), keMenu: () => opsi.pindah && opsi.pindah('menu'),
    // ---- K1 UANG KELUAR
    tabK: ({ t }) => set({ tabK: t, kabar: '', paksa: null, bayarT: null }),
    ukUntuk: ({ u }) => set({ catat: Object.assign({}, st().catat, { untuk: u, perlu: '' }), paksa: null }),
    ukDari: ({ d }) => set({ catat: Object.assign({}, st().catat, { dari: d }), paksa: null }),
    ukPerlu: ({ p, biasa }) => { const c = st().catat; set({ catat: Object.assign({}, c, { perlu: c.perlu === p ? '' : p, ketik: !c.ketik && Number(biasa) > 0 ? String(biasa) : c.ketik }), paksa: null }); },
    ukKetik: (v, el) => { const c = Object.assign({}, st().catat); c[el.dataset.kolom] = String(v).slice(0, el.dataset.kolom === 'catatan' ? 60 : /^alasan/.test(el.dataset.kolom) ? 80 : 14); set({ catat: c, paksa: null }); },
    ukCepat: ({ p, biasa, u }) => { set({ tabK: 'catat', catat: { untuk: u === 'karyawan' ? 'karyawan' : 'toko', dari: 'laci', perlu: p, ketik: String(biasa), catatan: '' }, kabar: '' }); keAtas(); },
    ukSimpan: async () => { const s = st(); const D = Object.assign({}, s.catat, { fotoSiap: !!fotoNota }); const r0 = UG.susunKeluar(D, waktu(), null);
      if (r0.perluYakin === 'aman') { set({ paksa: { alasan: '' }, kabar: '' }); return; } if (r0.tolak) return set({ kabar: r0.tolak, kabarAwas: true });
      // owner 26 Nov 2026 (A37): foto nota kas kecil DULU (catatan yang menyebut foto selalu punya foto); gagal = catatan belum ditulis
      let r = r0; const H0 = UG.hitungKeluar(D, kini());
      if (fotoNota && H0.ks && H0.notaPilih === 'ada') { const w0 = waktu(); const idDok = w0.idUnik(); const F = await kirimFotoNota(fotoNota, idDok, w0);
        if (F.gagal) return set({ kabar: 'Foto nota TIDAK tersimpan — catatan uang keluar belum ditulis: ' + F.pesan, kabarAwas: true });
        r = UG.susunKeluar(Object.assign({}, D, { idDok, fotoId: F.id }), waktu(), null); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true }); if (r.patch && F.antre) r.patch.kabar += ' · foto nota BELUM sampai server (sinyal lambat)'; if (r.patch && F.simulasi) r.patch.kabar += ' · SIMULASI foto (cadangan)'; }
      if (await tulis(r)) { fotoNota = null; setelUrung('urung', r.urung); set({ catat: Object.assign({}, s.catat, { ketik: '', perlu: '', catatan: '', nota: '', alasanKas: '', alasanNota: '' }) }); sekali(akar.querySelector('.uk-hero'), 'pegas', 520); } },
    ukNota: ({ n }) => { const c = st().catat; set({ catat: Object.assign({}, c, { nota: c.nota === n ? '' : n }), paksa: null }); },
    ukFotoLepas: () => { fotoNota = null; set({ fotoN: (st().fotoN || 0) + 1, kabar: 'Foto nota dilepas' }); },
    // tandai nota catatan yang sudah tersimpan (titipan tablet, catatan tanpa tanda)
    ukNotaBuka: ({ id }) => { fotoTanda = null; const B = UG.bukuKeluar(iso()).rows.find((r) => r.id === id); set({ notaBuka: st().notaBuka && st().notaBuka.id === id ? null : { id, nota: B && B.nota ? B.nota : '', alasan: B ? B.alasanNota : '' }, notaFoto: null }); },
    ukNotaPilih: ({ n }) => set({ notaBuka: Object.assign({}, st().notaBuka || {}, { nota: n }) }),
    ukNotaKetik: (v) => set({ notaBuka: Object.assign({}, st().notaBuka || {}, { alasan: String(v).slice(0, 80) }) }),
    ukNotaSimpan: async () => { const b = st().notaBuka; if (!b) return; let fotoId = null; let ekor = '';
      const cek = UG.susunTandaNota(b.id, b.nota, b.alasan, fotoTanda ? 'calon' : null, waktu()); if (cek.tolak) return set({ kabar: cek.tolak, kabarAwas: true });
      if (fotoTanda && b.nota === 'ada') { const F = await kirimFotoNota(fotoTanda, b.id, waktu()); if (F.gagal) return set({ kabar: 'Foto nota TIDAK tersimpan — tanda nota belum diubah: ' + F.pesan, kabarAwas: true }); fotoId = F.id; if (F.antre) ekor = ' · foto BELUM sampai server (sinyal lambat)'; }
      const r = UG.susunTandaNota(b.id, b.nota, b.alasan, fotoId, waktu()); if (r.patch) r.patch.kabar += ekor; if (await tulis(r)) fotoTanda = null; },
    ukNotaLihat: async ({ id }) => { if (st().notaFoto && st().notaFoto.id === id) return set({ notaFoto: null }); set({ notaFoto: { id, muat: 'baca', daftar: [] }, notaBuka: null });
      try { const d = fotoFirestore() ? await opsi.foto.baca('uk-' + id) : (fotoSim['uk-' + id] || []); const F = st().notaFoto; if (!F || F.id !== id) return; set({ notaFoto: { id, muat: 'ada', daftar: FB.fbnUrut(d, 'uk-' + id) } }); }
      catch (e) { set({ notaFoto: { id, muat: 'galat', daftar: [], pesan: String((e && (e.code || e.message)) || e) } }); } },
    bukaAturKs: () => { const A = UG.aturKasKecil(); set({ aturKs: st().aturKs ? null : { batasCatatan: A.batasCatatan ? String(A.batasCatatan) : '', batasHari: A.batasHari ? String(A.batasHari) : '', notaMin: A.notaMin ? String(A.notaMin) : '', fotoWajib: A.fotoWajib } }); },
    ksAturKetik: (v, el) => { const a = Object.assign({}, st().aturKs || {}); a[el.dataset.kolom] = String(v).slice(0, 14); set({ aturKs: a }); },
    ksAturFoto: () => { const a = Object.assign({}, st().aturKs || {}); a.fotoWajib = !a.fotoWajib; set({ aturKs: a }); },
    simpanAturKs: async () => { const a = st().aturKs; if (a) await tulis(UG.susunAturKasKecil(a, waktu())); },
    ukJadiKasbon: async () => { const s = st(); const r = UG.susunKeluar(s.catat, waktu(), { jadiKasbon: true }); if (await tulis(r)) { setelUrung('urung', r.urung); set({ catat: Object.assign({}, s.catat, { ketik: '', perlu: '', catatan: '' }), paksa: null }); } },
    ukAlasan: ({ a }) => set({ paksa: Object.assign({}, st().paksa || {}, { alasan: a }) }),
    ukTetapPrive: async () => { const s = st(); if (!s.paksa || !s.paksa.alasan) return set({ kabar: 'Pilih alasannya dulu', kabarAwas: true }); const r = UG.susunKeluar(s.catat, waktu(), { alasan: s.paksa.alasan }); if (await tulis(r)) { setelUrung('urung', r.urung); set({ catat: Object.assign({}, s.catat, { ketik: '', perlu: '', catatan: '' }), paksa: null }); } },
    ukBatalPaksa: () => set({ paksa: null }),
    ukUrung: async () => { const u = st().urung; if (!u) return; if (Date.now() > u.sampai) return set({ urung: null, kabar: 'Sudah lewat 90 detik — catatannya tetap. Kalau salah catat, batalkan lewat Menu › Toko ini › Riwayat & batal › Uang (pilih harinya)', kabarAwas: true }); await tulis(UG.susunUrungKeluar(u.daftar)); },
    // owner 21 Nov 2026: titipan dari tablet — Setujui apa adanya · Betulkan (nominal, keterangan, jenis, nama) lalu setujui · Tolak beralasan. Pesan: tandai dibaca (+ balasan).
    ukTitipan: async ({ id, setuju }) => { if (setuju === '1') { if (await tulis(UG.susunPutusTitipan(id, true, '', waktu()))) set({ ttBuka: null }); return; } set({ ttBuka: st().ttBuka && st().ttBuka.id === id && st().ttBuka.mode === 'tolak' ? null : { id, mode: 'tolak', alasan: '' } }); },
    ukTtBetul: ({ id }) => { const b = TP.tpMenunggu().find((x) => x.id === id); if (!b) return; set({ ttBuka: st().ttBuka && st().ttBuka.id === id && st().ttBuka.mode === 'betul' ? null : { id, mode: 'betul', nominal: String(b.nominal), teks: b.teks, jenis: b.jenis, nama: b.nama, bonId: b.jenis === 'bayarBon' ? TP.tpBonPilihan(id, kini()).bawaan : '' } }); },
    ukTtBon: ({ b }) => set({ ttBuka: Object.assign({}, st().ttBuka, { bonId: String(b) }) }),
    // owner 28 Nov 2026 (rules v27, "foto bukti hanya saat gua minta"): satu tugas wajib foto ke tablet yang menunjuk titipan ini — tablet memotret, owner melihat fotonya
    ukMintaFoto: async ({ id }) => { const t = TP.tpMenunggu().find((x) => x.id === id); if (!t) return set({ kabar: 'Titipan itu sudah tidak menunggu', kabarAwas: true });
      if (fotoDiminta(t.id).tugas) return set({ kabar: 'Foto bukti titipan ini sudah diminta', kabarAwas: false });
      const ak = (opsi.akun && opsi.akun()) || { jenis: 'owner', nama: 'Owner', uid: '' };
      await tulis(kbSusunTugasOwner('Foto bukti titipan ' + t.namaJenis + (t.teks ? ' · ' + t.teks : '') + ' · ' + RP(t.n) + ' (' + t.oleh + ', ' + tanggalPendek(t.tanggal) + ' ' + t.jam + ')', true, waktu(), ak, t.id)); },   // owner 22 Nov 2026: bayar bon lewat supir — owner memilih bonnya
    ukTtJenis: ({ j }) => set({ ttBuka: Object.assign({}, st().ttBuka, { jenis: j }) }),
    ukTtNama: ({ n }) => set({ ttBuka: Object.assign({}, st().ttBuka, { nama: n }) }),
    ukTtKetik: (v, el) => { const k = el.dataset.kolom; set({ ttBuka: Object.assign({}, st().ttBuka, { [k]: String(v).slice(0, k === 'nominal' ? 14 : k === 'balasan' ? TP.TP_BATAS.balasan : 80) }) }); },
    ukTtSetujuBetul: async () => { const t = st().ttBuka; if (!t || t.mode !== 'betul') return; if (await tulis(UG.susunPutusTitipan(t.id, true, '', waktu(), { nominal: t.nominal, teks: t.teks, jenis: t.jenis, nama: t.nama, bonId: t.bonId || '' }))) set({ ttBuka: null }); },
    ukTolakKetik: (v) => set({ ttBuka: Object.assign({}, st().ttBuka, { alasan: String(v).slice(0, 80) }) }),
    ukTolakKirim: async () => { const t = st().ttBuka; if (!t || t.mode !== 'tolak') return; if (await tulis(UG.susunPutusTitipan(t.id, false, t.alasan, waktu()))) set({ ttBuka: null }); },
    ukPesanBuka: ({ id }) => set({ ttBuka: st().ttBuka && st().ttBuka.id === id ? null : { id, mode: 'baca', balasan: '' } }),
    ukPesanBaca: async ({ id }) => { const t = st().ttBuka; const balas = t && t.id === id && t.mode === 'baca' ? t.balasan : ''; if (await tulis(TP.tpSusunPutus(id, 'dibaca', { balasan: balas }, waktu()))) set({ ttBuka: null }); },
    ukBayarT: ({ kunci, biasa }) => set({ bayarT: st().bayarT && st().bayarT.kunci === kunci ? null : { kunci, ketik: Number(biasa) > 0 ? String(biasa) : '', dari: 'laci' }, kabar: '' }),
    ukBayarTKetik: (v) => set({ bayarT: Object.assign({}, st().bayarT, { ketik: String(v).slice(0, 14) }) }),
    ukBayarTDari: ({ d }) => set({ bayarT: Object.assign({}, st().bayarT, { dari: d }) }),
    ukBayarTSimpan: async () => { const b = st().bayarT; if (!b) return; const r = UG.susunBayarTagihan(b.kunci, b.ketik, b.dari, waktu()); if (await tulis(r)) setelUrung('urung', r.urung); },
    bukaAturK: () => { const a = UG.aturKeluar(iso()); const salin = (d) => d.map((p) => ({ nama: p.nama, biasa: p.biasa ? String(p.biasa) : '' })); set({ aturK: st().aturK ? null : { perluToko: salin(a.perluToko), perluKaryawan: salin(a.perluKaryawan), perluPribadi: salin(a.perluPribadi), bulanan: salin(a.bulanan), aman: a.amanDariLaba ? '' : String(a.aman), alasan: a.alasan.slice() } }); },
    ukAturKetik: (v, el) => { const a = JSON.parse(JSON.stringify(st().aturK)); const d = el.dataset; if (d.daftar) a[d.daftar][Number(d.i)][d.kolom] = String(v).slice(0, d.kolom === 'nama' ? 40 : 12); else if (d.kolom === 'alasan') a.alasan[Number(d.i)] = String(v).slice(0, 40); else a[d.kolom] = String(v).slice(0, 14); set({ aturK: a }); },
    ukAturTambah: ({ daftar }) => { const a = JSON.parse(JSON.stringify(st().aturK)); if (daftar === 'alasan') a.alasan.push(''); else a[daftar].push({ nama: '', biasa: '' }); set({ aturK: a }); },
    ukAturLepas: ({ daftar, i }) => { const a = JSON.parse(JSON.stringify(st().aturK)); a[daftar].splice(Number(i), 1); set({ aturK: a }); },
    // putaran 29: memindahkan tombol rutin antar tujuan (toko ↔ karyawan ↔ pribadi) — nama & nominal biasanya ikut
    ukAturPindah: ({ daftar, i, ke }) => { const a = JSON.parse(JSON.stringify(st().aturK)); const x = a[daftar].splice(Number(i), 1)[0]; if (x && a[ke]) a[ke].push(x); set({ aturK: a }); },
    simpanAturK: async () => { const a = st().aturK; if (a) await tulis(UG.susunAturKeluar(a, waktu())); },
    // ---- K2 ORANG & UPAH
    upOrang: ({ nama }) => set({ orangU: nama, kabar: '', lembarU: null }),
    upHari: async ({ nama, iso: t, nilai }) => { const n = nilai === '' ? null : Number(nilai); await tulis(UP.susunAbsen(nama, t, UP.putarHari(n), waktu()), true); },
    upHariSet: async ({ nama, iso: t, nilai }) => { const H = UP.hariKerja(nama)[t]; const v = Number(nilai); await tulis(UP.susunAbsen(nama, t, H === v ? null : v, waktu()), true); },
    upLembar: ({ l }) => { set({ lembarU: st().lembarU === l ? null : l, kasbonK: { ketik: '', alasan: '' }, kabar: '' }); keAtas(); },
    upKasbonKetik: (v, el) => { const k = Object.assign({}, st().kasbonK); k[el.dataset.kolom] = String(v).slice(0, 14); set({ kasbonK: k }); },
    upKasbonAlasan: ({ a }) => set({ kasbonK: Object.assign({}, st().kasbonK, { alasan: a }) }),
    upKasbonDari: ({ d }) => set({ kasbonK: Object.assign({}, st().kasbonK, { dari: d }) }),   // owner 17 Nov: kasbon lewat amplop laba
    upKasbonSimpan: async () => { const s = st(); const KK = s.kasbonK || { ketik: '', alasan: '' }; const r = UP.susunKasbonKaryawan(s.orangU, KK.ketik, KK.alasan, waktu(), KK.dari); if (await tulis(r)) set({ lembarU: null, kasbonK: { ketik: '', alasan: '' } }); },
    upPotong: ({ p }) => set({ potongU: p }),
    upBonusKetik: (v) => set({ bonusU: Object.assign({}, st().bonusU, { ketik: String(v).slice(0, 12) }) }),
    upBonusAlasan: ({ a }) => set({ bonusU: Object.assign({}, st().bonusU, { alasan: st().bonusU.alasan === a ? '' : a }) }),
    upBayar: async () => { const s = st(); const adaBonus = Number(String(s.bonusU.ketik || '').replace(/\D/g, '')) > 0; let r = UP.susunBayarUpah(s.orangU, s.potongU, waktu(), s.bonusU);
      if (r.tolak && adaBonus && /Tidak ada hari yang belum dibayar|Belum ada hari kerja/.test(r.tolak)) r = UP.susunBonus(s.orangU, s.bonusU, waktu());   // bonus tanpa hari kerja (mis. sesudah gajian / hari raya)
      if (await tulis(r)) { set({ lembarU: 'slip', slipTeks: r.slip.teks }); sekali(akar.querySelector('.or-hero'), 'pegas', 520); } },
    upSlip: ({ id }) => { const r = UP.riwayatUpah(null, 50).find((x) => x.id === id); if (r && r.teks) { set({ lembarU: 'slip', slipTeks: r.teks }); keAtas(); } },
    upSlipWa: () => { const w = bukaWa(st().slipTeks); set({ kabar: w ? 'WhatsApp dibuka dengan slipnya' : 'Peramban menahan jendela WhatsApp', kabarAwas: !w }); },
    upSlipCetak: () => cetak(st().slipTeks, 'Slip upah'),
    bukaAturU: () => { const a = UP.aturUpah(); set({ aturU: st().aturU ? null : { tarif: String(a.tarif), alasan: a.alasan.slice() } }); },
    // ---- K2 · KARYAWAN (HR, owner 23 Sep): tambah karyawan, tandai berhenti / aktifkan lagi, tanggal masuk, "hitung upah sejak"
    upKaryawanBuka: () => { const b = st().lembarU === 'karyawan'; set({ lembarU: b ? null : 'karyawan', karyawanDraf: b ? null : JSON.parse(JSON.stringify(UP.aturUpah().orang)), kabar: '' }); keAtas(); },
    upKrKetik: (v, el) => { const d = st().karyawanDraf.map((o) => Object.assign({}, o)); const i = Number(el.dataset.i); if (!d[i]) return; d[i][el.dataset.kolom] = String(v).slice(0, 80); set({ karyawanDraf: d }); },
    upKrStatus: ({ i, status }) => { const d = st().karyawanDraf.map((o) => Object.assign({}, o)); const o = d[Number(i)]; if (!o) return; o.status = status; if (status === 'berhenti' && !o.berhenti) o.berhenti = iso(); if (status === 'aktif') o.berhenti = ''; set({ karyawanDraf: d }); },
    upKrTambah: () => set({ karyawanDraf: (st().karyawanDraf || []).concat([{ nama: '', peran: '', status: 'aktif', masuk: iso(), berhenti: '', mulaiHitung: '', catatan: '', upah: [] }]) }),
    // putaran 29: UPAH PER ORANG (harian · mingguan · bulanan, bertanggal mulai berlaku) — di draf karyawan, disimpan ke dokumen bersama aturanToko/upah
    upKrUpahTambah: ({ i }) => { const d = JSON.parse(JSON.stringify(st().karyawanDraf)); const o = d[Number(i)]; if (!o) return; o.upah = (o.upah || []).concat([{ mulai: iso(), satuan: 'hari', tarif: '' }]); set({ karyawanDraf: d }); },
    upKrUpahLepas: ({ i, j }) => { const d = JSON.parse(JSON.stringify(st().karyawanDraf)); const o = d[Number(i)]; if (!o || !o.upah) return; o.upah.splice(Number(j), 1); set({ karyawanDraf: d }); },
    upKrUpahKetik: (v, el) => { const d = JSON.parse(JSON.stringify(st().karyawanDraf)); const o = d[Number(el.dataset.i)]; const u = o && o.upah && o.upah[Number(el.dataset.j)]; if (!u) return; u[el.dataset.kolom] = String(v).slice(0, el.dataset.kolom === 'mulai' ? 10 : 12); set({ karyawanDraf: d }); },
    upKrUpahSatuan: ({ i, j, satuan }) => { const d = JSON.parse(JSON.stringify(st().karyawanDraf)); const o = d[Number(i)]; const u = o && o.upah && o.upah[Number(j)]; if (!u) return; u.satuan = satuan; set({ karyawanDraf: d }); },
    upKrLepas: ({ i }) => set({ karyawanDraf: st().karyawanDraf.filter((_, k) => k !== Number(i)) }),
    upKrSimpan: async () => { const d = st().karyawanDraf; if (!d) return; const r = UP.susunKaryawan(d, waktu()); if (await tulis(r)) set({ lembarU: null, karyawanDraf: null }); },
    upAturKetik: (v, el) => { const a = JSON.parse(JSON.stringify(st().aturU)); const d = el.dataset; if (d.daftar === 'alasan') a.alasan[Number(d.i)] = String(v).slice(0, 40); else a.tarif = String(v).slice(0, 10); set({ aturU: a }); },
    upAturTambah: () => { const a = JSON.parse(JSON.stringify(st().aturU)); a.alasan.push(''); set({ aturU: a }); },
    upAturLepas: ({ daftar, i }) => { const a = JSON.parse(JSON.stringify(st().aturU)); a[daftar].splice(Number(i), 1); set({ aturU: a }); },
    simpanAturU: async () => { const a = st().aturU; if (a) await tulis(UP.susunAturUpah({ tarif: a.tarif, alasan: a.alasan }, waktu())); },
    // ---- K3 OWNER & TOKO
    otBuka: ({ jenis }) => { const P = OT.posisiOwner(kini()); const J = OT.JENIS_OWNER[jenis]; set({ aksiO: st().aksiO && st().aksiO.jenis === jenis ? null : { jenis, ketik: jenis === 'salingLunas' ? String(Math.min(P.utangToko, P.kasbonOwner)) : '', tempat: J.arah === 1 ? 'brankas' : 'laci', ket: '' }, bukti: '', kabar: '' }); keAtas(); },
    otKetik: (v) => set({ aksiO: Object.assign({}, st().aksiO, { ketik: String(v).slice(0, 14) }) }),
    otTempat: ({ t }) => set({ aksiO: Object.assign({}, st().aksiO, { tempat: t }) }),
    otKet: ({ k }) => set({ aksiO: Object.assign({}, st().aksiO, { ket: st().aksiO.ket === k ? '' : k }) }),
    otIsiBatas: () => { const H = OT.hitungOwner(st().aksiO, kini()); if (isFinite(H.batas)) set({ aksiO: Object.assign({}, st().aksiO, { ketik: String(Math.round(H.batas)) }) }); },
    otSimpan: async () => { const r = OT.susunOwner(st().aksiO, waktu()); if (await tulis(r)) { setelUrung('urungO', r.urung); sekali(akar.querySelector('.ow-hero'), 'pegas', 520); } },
    otTutup: () => set({ aksiO: null, bukti: '', kabar: '' }),
    otUrung: async () => { const u = st().urungO; if (!u) return; if (Date.now() > u.sampai) return set({ urungO: null, kabar: 'Sudah lewat 90 detik — catatannya tetap', kabarAwas: true }); await tulis({ hapus: u.daftar, patch: { kabar: 'Dibatalkan — catatan tadi dicabut', urungO: null, bukti: '' } }); },
    otBuktiWa: () => { const w = bukaWa(st().bukti); set({ kabar: w ? 'WhatsApp dibuka dengan buktinya' : 'Peramban menahan jendela WhatsApp', kabarAwas: !w }); }, otBuktiCetak: () => cetak(st().bukti),
    // ---- K4 PINDAH UANG
    puKetuk: ({ t }) => { const p = st().pindah || { dari: '', ke: '', ketik: '', alasan: '', adminI: -1 }; if (!p.dari) return set({ pindah: Object.assign({}, p, { dari: t, ke: '' }), kabar: '' }); if (p.dari === t) return set({ pindah: null, kabar: '' }); set({ pindah: Object.assign({}, p, { ke: t }), kabar: '' }); keAtas(); },
    puKetik: (v) => set({ pindah: Object.assign({}, st().pindah, { ketik: String(v).slice(0, 14) }) }),
    puAlasan: ({ a }) => set({ pindah: Object.assign({}, st().pindah, { alasan: a }) }),
    puAdmin: ({ i }) => set({ pindah: Object.assign({}, st().pindah, { adminI: Number(i) }) }),
    puIsi: ({ apa }) => { const H = UG.hitungPindah(st().pindah); set({ pindah: Object.assign({}, st().pindah, { ketik: String(apa === 'semua' ? H.semua : H.sisakan) }) }); },
    puSimpan: async () => { const r = UG.susunPindah(st().pindah, waktu()); if (await tulis(r)) { setelUrung('urungP', r.urung); sekali(akar.querySelector('.pd-benda3'), 'pegas', 520); } },
    puTutup: () => set({ pindah: null, kabar: '' }),
    puRutin: async ({ id }) => { const R = UG.rutinPindah(); const r = R.daftar.find((x) => x.id === id); if (!r || !r.bisa) return; const x = UG.susunPindah({ dari: r.dari, ke: r.ke, ketik: String(r.n), alasan: r.alasan, adminI: -1 }, waktu()); if (await tulis(x)) setelUrung('urungP', x.urung); },
    puUrung: async () => { const u = st().urungP; if (!u) return; if (Date.now() > u.sampai) return set({ urungP: null, kabar: 'Sudah lewat 90 detik — catatannya tetap', kabarAwas: true }); await tulis(UG.susunUrungPindah(u.daftar[0].id)); },
    bukaAturP: () => { const a = UG.aturPindah(); set({ aturP: st().aturP ? null : { jaga: String(a.jaga), alasan: a.alasan.slice(), setorBatas: String(a.setorBatas), setorSisa: String(a.setorSisa) } }); },
    puAturKetik: (v, el) => { const a = JSON.parse(JSON.stringify(st().aturP)); if (el.dataset.i !== undefined) a.alasan[Number(el.dataset.i)] = String(v).slice(0, 40); else if (el.dataset.kolom) a[el.dataset.kolom] = String(v).slice(0, 14); else a.jaga = String(v).slice(0, 12); set({ aturP: a }); },
    puAturTambah: () => { const a = JSON.parse(JSON.stringify(st().aturP)); a.alasan.push(''); set({ aturP: a }); }, puAturLepas: ({ i }) => { const a = JSON.parse(JSON.stringify(st().aturP)); a.alasan.splice(Number(i), 1); set({ aturP: a }); },
    simpanAturP: async () => { const a = st().aturP; if (a) await tulis(UG.susunAturPindah(a, waktu())); },
    // putaran 29 (Bagian 4): catat isi rekening menurut m-banking → pengaturan/titikKas baru (Tutup hari tidak pernah menghitung rekening)
    puRekBuka: () => { set({ rekIsi: st().rekIsi ? null : { ketik: '' }, brkIsi: null, kabar: '' }); keAtas(); },
    // owner 26 Nov 2026 (paket brankas & catatan susulan): catat isi brankas menurut hitungan — patokan, bukan laba (pola Catat isi rekening)
    puBrkBuka: () => { set({ brkIsi: st().brkIsi ? null : { ketik: '' }, rekIsi: null, kabar: '' }); keAtas(); },
    puBrkKetik: (v) => set({ brkIsi: Object.assign({}, st().brkIsi || {}, { ketik: String(v).slice(0, 14) }) }),
    puBrkSimpan: async () => { const r = UG.susunTitikBrankas((st().brkIsi || {}).ketik, waktu()); if (await tulis(r)) { setelTitik(r.titik); sekali(akar.querySelector('.pd-benda3'), 'pegas', 520); } },
    puRekKetik: (v) => set({ rekIsi: Object.assign({}, st().rekIsi || {}, { ketik: String(v).slice(0, 14) }) }),
    puRekSimpan: async () => { const r = UG.susunTitikRekening((st().rekIsi || {}).ketik, waktu()); if (await tulis(r)) { setelTitik(r.titik); sekali(akar.querySelector('.pd-benda3'), 'pegas', 520); } },
    // ---- owner 26 Nov 2026: REKENING — cocok rekening usaha ke mutasi bank (A35 · A134 · B86 · B128)
    crBulanPilih: ({ b }) => set({ crBulan: b, kabar: '' }),
    crCentang: async ({ kunci }) => { const x = crBarisTampil().find((b) => b.kunci === kunci); if (!x) return; await tulis(KR.crSusunCentang([x], !x.cek, waktu(), 'tangan'), true); },
    crCentangSemua: async () => { const B = crBarisTampil().filter((b) => !b.cek); if (!B.length) return set({ kabar: 'Semua baris bulan ini sudah ditandai', kabarAwas: false });
      if (st().crYakin !== 'semua') return set({ crYakin: 'semua', kabar: 'Tandai ' + B.length + ' baris ADA di mutasi tanpa diperiksa satu-satu? Ketuk sekali lagi', kabarAwas: true }); set({ crYakin: '' }); await tulis(KR.crSusunCentang(B, true, waktu(), 'tangan')); },
    crTempel: (v) => { const B = st().crBerkas; set({ crBerkas: { nama: 'tempelan', teks: String(v).slice(0, 600000), bentuk: B && B.nama === 'tempelan' ? B.bentuk : null, namaBentuk: B && B.nama === 'tempelan' ? B.namaBentuk : '' } }); },
    crBerkasTutup: () => set({ crBerkas: null, kabar: '' }),
    crKolom: ({ arti, i }) => { const M = crMutasi(); if (!M || M.mode !== 'tabel') return; const B = JSON.parse(JSON.stringify(M.bentuk)); B.kolom[arti] = Number(i); if (arti === 'nominal' && Number(i) >= 0) { B.kolom.masuk = -1; B.kolom.keluar = -1; } if ((arti === 'masuk' || arti === 'keluar') && Number(i) >= 0) B.kolom.nominal = -1; set({ crBerkas: Object.assign({}, st().crBerkas, { bentuk: B }) }); },
    crUrut: ({ u }) => { const M = crMutasi(); if (!M) return; const B = Object.assign({}, M.bentuk, { urut: u }); set({ crBerkas: Object.assign({}, st().crBerkas, { bentuk: B }) }); },
    crDesimal: ({ d }) => { const M = crMutasi(); if (!M) return; const B = Object.assign({}, M.bentuk, { desimal: d }); set({ crBerkas: Object.assign({}, st().crBerkas, { bentuk: B }) }); },
    crNamaBentuk: (v) => set({ crBerkas: Object.assign({}, st().crBerkas, { namaBentuk: String(v).slice(0, 40) }) }),
    crIngatBentuk: async () => { const M = crMutasi(); if (!M) return; await tulis(KR.crSusunBentuk(M.bentuk, (st().crBerkas || {}).namaBentuk, waktu())); },
    crTerapkan: async () => { const C = crCocok(); if (!C || !C.pasang.length) return set({ kabar: 'Belum ada baris yang cocok', kabarAwas: true });
      const buku = C.buku; const tgl = {}; const pilih = []; C.pasang.forEach((p) => { const m = C.M.baris[p.m]; p.kunci.forEach((k) => { const b = buku.find((x) => x.kunci === k); if (b && !b.cek) { pilih.push(b); tgl[k] = m.tanggal; } }); });
      if (!pilih.length) return set({ kabar: 'Baris yang cocok sudah ditandai semua', kabarAwas: false }); await tulis(KR.crSusunCentang(pilih, true, waktu(), 'berkas', tgl)); },
    crPakaiPenjelasan: ({ i, j }) => { const C = crCocok(); if (!C) return; const m = C.M.baris[Number(i)]; if (!m) return; const D = crDrafKini(); const ket = (m.ket || 'mutasi') + ' · ' + tanggalPendek(m.tanggal);
      if (D.tambahan.some((x) => x.dariMutasi === m.no)) return set({ kabar: 'Baris itu sudah jadi penjelasan', kabarAwas: false });
      set({ crDraf: Object.assign({}, D, { tambahan: D.tambahan.concat([{ ket: ket.slice(0, 60), n: String(m.n), arah: m.arah, jenis: j || '', tanggal: m.tanggal, dariMutasi: m.no }]), sumber: 'berkas', berkas: (st().crBerkas || {}).nama || '' }) }); },
    // UK-16: saldo transaksi TERAKHIR menurut tanggal (berkas yang terbaru di atas tidak lagi memberi saldo awal bulan)
    crSaldoBerkas: () => { const C = crCocok(); if (!C) return; const Z = KR.crSaldoAkhirBerkas(C.M.baris); const z = Z ? Z.baris : null; if (!z) return set({ kabar: 'Berkas ini tidak punya kolom saldo — ketik saldonya', kabarAwas: true });
      set(Object.assign({ crDraf: Object.assign({}, crDrafKini(), { tanggal: z.tanggal, saldoBank: String(z.saldo), sumber: 'berkas', berkas: (st().crBerkas || {}).nama || '' }) },
        Z.urutTakTerbaca ? { kabar: 'Saldo diambil dari baris bersaldo terakhir di berkas (' + tanggalPendek(z.tanggal) + ' · ' + RP(z.saldo) + ') — urutan berkasnya tidak terbaca, periksa tanggal & saldonya', kabarAwas: true } : {})); },
    crTanggal: ({ t }) => set({ crDraf: Object.assign({}, crDrafKini(), { tanggal: t }) }),
    crKetik: (v, el) => { const D = crDrafKini(); const k = el.dataset.kolom; if (el.dataset.i !== undefined) { const T = D.tambahan.map((x) => Object.assign({}, x)); T[Number(el.dataset.i)][k] = String(v).slice(0, k === 'ket' ? 60 : 16); return set({ crDraf: Object.assign({}, D, { tambahan: T }) }); }
      const x = {}; x[k] = String(v).slice(0, k === 'tanggal' ? 10 : 16); set({ crDraf: Object.assign({}, D, x) }); },
    crTambah: () => { const D = crDrafKini(); set({ crDraf: Object.assign({}, D, { tambahan: D.tambahan.concat([{ ket: '', n: '', arah: 'keluar', jenis: '' }]) }) }); },
    crLepas: ({ i }) => { const D = crDrafKini(); const T = D.tambahan.slice(); T.splice(Number(i), 1); set({ crDraf: Object.assign({}, D, { tambahan: T }) }); },
    crArah: ({ i }) => { const D = crDrafKini(); const T = D.tambahan.map((x) => Object.assign({}, x)); T[Number(i)].arah = T[Number(i)].arah === 'masuk' ? 'keluar' : 'masuk'; set({ crDraf: Object.assign({}, D, { tambahan: T }) }); },
    crJenis: ({ i, j }) => { const D = crDrafKini(); const T = D.tambahan.map((x) => Object.assign({}, x)); T[Number(i)].jenis = T[Number(i)].jenis === j ? '' : j; set({ crDraf: Object.assign({}, D, { tambahan: T }) }); },
    crSimpan: async () => { const D = crDrafKini(); const r = KR.crSusunHasil(crDrafHitung(D), waktu(), kini()); if (await tulis(r)) set({ crDraf: null }); },
    bukaAturCr: () => { const A = KR.crAtur(); set({ aturCr: st().aturCr ? null : { toleransiHari: String(A.toleransiHari), toleransiRp: String(A.toleransiRp), jenis: A.jenis.slice() } }); },
    crAturKetik: (v, el) => { const a = JSON.parse(JSON.stringify(st().aturCr)); if (el.dataset.i !== undefined) a.jenis[Number(el.dataset.i)] = String(v).slice(0, 40); else a[el.dataset.kolom] = String(v).slice(0, 8); set({ aturCr: a }); },
    crAturTambah: () => { const a = JSON.parse(JSON.stringify(st().aturCr)); a.jenis.push(''); set({ aturCr: a }); }, crAturLepas: ({ i }) => { const a = JSON.parse(JSON.stringify(st().aturCr)); a.jenis.splice(Number(i), 1); set({ aturCr: a }); },
    simpanAturCr: async () => { const a = st().aturCr; if (a) await tulis(KR.crSusunAtur(a, waktu())); },
    crLupakan: async ({ t }) => { await tulis(KR.crSusunLupakanBentuk(t, waktu())); },
    // ---- K5 TUTUP HARI
    // K31 (owner 2 Des 2026): laciSaat = jam pecahan terakhir diketik — batas uang hari baru yang sudah ada di laci saat dihitung (tutup lewat 00.00)
    tdPecahan: ({ p, arah }) => { const d = draf(); const l = Object.assign({}, d.lembar); l[p] = Math.max(0, (Number(l[p]) || 0) + Number(arah)); ubahDraf({ lembar: l, laciSaat: TD.tdSaat(kini()) }); },
    tdPecahanKetik: (v, el) => { const d = draf(); const l = Object.assign({}, d.lembar); l[el.dataset.p] = Math.max(0, Math.floor(UG.ugAngka(v))); ubahDraf({ lembar: l, laciSaat: TD.tdSaat(kini()) }); },
    tdReceh: (v) => ubahDraf({ receh: Math.max(0, Math.round(UG.ugAngka(v))), laciSaat: TD.tdSaat(kini()) }),
    // K31 (owner 2 Des 2026, "TANYA TIAP KALI"): tutup lewat 00.00 — laci dihitung SEKARANG (uang hari baru dipisah) atau SEBELUM 00.00
    // sanggahan K31: timbang yang diisi tombol Cocok ikut catatan pembanding yang bergeser karena pilihan ini (TD.tdPilihHariBaru)
    tdHariBaru: ({ p }) => ubahDraf(TD.tdPilihHariBaru(draf(), p, kini())),
    tdAlasan: ({ a }) => ubahDraf({ alasan: draf().alasan === a ? '' : a }),
    // paket P6 (owner 27 Nov 2026, A82): alasan selisih BEBAS diketik owner (selain pilihan daftar) — 120 huruf
    tdAlasanKetik: (v) => ubahDraf({ alasan: String(v).slice(0, 120) }),
    // paket P6 (A82 + A119): penjelasan susulan untuk malam yang "cari besok" · tren 7 / 30 malam
    lhJelasBuka: ({ t }) => set({ lhJelas: st().lhJelas && st().lhJelas.tanggal === t ? null : { tanggal: t, teks: '' } }),
    lhJelasKetik: (v) => set({ lhJelas: Object.assign({}, st().lhJelas, { teks: String(v).slice(0, LH.LH_BATAS.penjelasan[1]) }) }),
    lhJelasSimpan: async () => { const j = st().lhJelas; if (!j) return; await tulis(LH.susunJelaskanLaci(j.tanggal, j.teks, waktu())); },
    lhTrenGanti: () => set({ lhTren: !st().lhTren }),
    tdRumus: () => set({ bukaRumus: !st().bukaRumus }),
    // paket A (TH-4, 2 Des 2026): uang yang SUDAH dipindah ke brankas di tablet = fakta — langkah amankan terkunci; jalan keluarnya Lepas hitungan tablet
    tdLangkah: ({ kLangkah: k, st: nilai }) => { const d = draf(); const H = TD.hitungTutup(d, kini()); if (k === 'amankan' && H.amankanTetap) return set({ kabar: RP(H.amankanTetap) + ' sudah dipindah ke brankas di tablet — langkah ini tidak bisa dibuka; kalau hitungannya salah, lepas hitungan tablet', kabarAwas: true }); const tolak = k === 'laci' ? H.tolakLaci : k === 'sisih' ? H.tolakSisih : k === 'amankan' ? H.tolakAman : k === 'timbang' ? (H.belumTimbang ? H.belumTimbang + ' barang belum ditimbang — isi atau lewati' : '') : k === 'rekening' ? (d.rekPilih === 'beda' ? H.tolakRek : (d.rekPilih ? '' : 'Pilih: belum masuk · jumlahnya beda · sudah masuk')) : ''; if (nilai === 'beres' && tolak) return set({ kabar: tolak, kabarAwas: true }); ubahDraf({ status: Object.assign({}, d.status, { [k]: d.status[k] === nilai ? 'belum' : nilai }) }); },
    tdRek: ({ p }) => ubahDraf({ rekPilih: draf().rekPilih === p ? '' : p, rekNyata: p === 'beda' ? draf().rekNyata : '', status: Object.assign({}, draf().status, { rekening: 'belum' }) }),
    tdRekKetik: (v) => ubahDraf({ rekNyata: String(v).slice(0, 14) }),
    tdSisih: (v) => ubahDraf({ sisih: String(v).slice(0, 14) }), tdSisihSaran: () => ubahDraf({ sisih: null }),
    // K33 (owner 2 Des 2026, butir TH-7): isian "tinggal di laci malam ini" — hanya draf malam ini (setelan kembalian aturanToko/tutupHari tidak disentuh,
    // tidak menulis apa pun). Jumlahnya berubah sesudah langkah Amankan ditandai = langkah itu dibuka lagi: uang yang dipindah ikut berubah, ketuk lagi sesudah
    // memindah jumlah yang baru. Uang yang sudah dipindah di tablet (amankanTetap) tidak disentuh.
    tdTinggal: (v) => { const d = draf(); const t = String(v).trim() === '' ? null : String(v).slice(0, 16); if (t === (d.tinggal === undefined ? null : d.tinggal)) return;
      const buka = d.status && d.status.amankan === 'beres' && !(d.dariHitung && Number.isInteger(d.amankanTetap) && d.amankanTetap > 0); ubahDraf(Object.assign({ tinggal: t }, buka ? { status: Object.assign({}, d.status, { amankan: 'belum' }) } : {})); },
    // K31: timbangSaat[merk] = jam kg diketik — beras terjual sesudah 00.00 sampai jam itu dikurangkan dari pembanding (pilihan "SEKARANG")
    // sanggahan K31: timbangCocok[merk] = diisi tombol Cocok ("sama dengan catatan") — mengetik angka menghapus tandanya
    tdTimbang: (v, el) => { const t = Object.assign({}, draf().timbang); t[el.dataset.merk] = String(v).slice(0, 10); const j = Object.assign({}, draf().timbangSaat); j[el.dataset.merk] = TD.tdSaat(kini()); const c = Object.assign({}, draf().timbangCocok); delete c[el.dataset.merk]; ubahDraf({ timbang: t, timbangSaat: j, timbangCocok: c }); },
    tdTimbangCocok: ({ merk, sistem }) => { const t = Object.assign({}, draf().timbang); t[merk] = String(sistem).replace('.', ','); const j = Object.assign({}, draf().timbangSaat); j[merk] = TD.tdSaat(kini()); const c = Object.assign({}, draf().timbangCocok); c[merk] = true; ubahDraf({ timbang: t, timbangSaat: j, timbangCocok: c }); },
    tdPenghitung: ({ a }) => ubahDraf({ dihitungOleh: draf().dihitungOleh === a ? '' : a }),
    tdTutup: async () => { const d = draf(); const pg = tdPerluPenghitung(d, TD.hitungTutup(d, kini())); if (pg) { set({ kabar: pg, kabarAwas: true }); return; } const r = TD.susunTutup(d, waktu(), st().yakinUlang); if (r.perluYakin === 'ulang') { set({ yakinUlang: true, kabar: r.tolak, kabarAwas: true }); return; } if (await tulis(r)) { setelTitik(r.titik); simpanLokal(KUNCI_DRAF_TUTUP, null); set({ draf: null, koreksi: false, yakinUlang: false, rekapTeks: r.teks }); sekali(akar.querySelector('.th-kertas'), 'pegas', 520); keAtas(); } },
    tdKoreksi: () => { set({ koreksi: !st().koreksi, yakinUlang: false, kabar: st().koreksi ? '' : 'Tutup ulang: hitung lagi isi laci SEKARANG (uang yang sudah dipindah ke brankas/amplop tidak ikut). Catatan lama turun ke riwayat.', kabarAwas: false }); },
    tdWa: () => { const teks = rekapTutupTeks(); if (!teks) return set({ kabar: 'Belum ada rekap — hari ini belum ditutup', kabarAwas: true }); const w = bukaWa(teks); set({ kabar: w ? 'WhatsApp dibuka dengan rekapnya' : 'Peramban menahan jendela WhatsApp', kabarAwas: !w }); },
    tdCetak: () => { const teks = rekapTutupTeks(); if (!teks) return set({ kabar: 'Belum ada rekap — hari ini belum ditutup', kabarAwas: true }); return cetak(teks, 'Rekap tutup hari'); },
    // owner 22 Nov 2026 (paket ④): hitungan laci dari tablet — Pakai = mengisi lembar (laci, timbang, amankan); Minta hitung ulang = ditolak dengan alasan; Lepas
    tdHlPakai: ({ id }) => { const r = HL.hlTerapkan(id, draf().status); if (r.tolak) return set({ kabar: r.tolak, kabarAwas: true }); ubahDraf(r.patch); set({ kabar: r.kabar, kabarAwas: false, hlTolak: null, koreksi: TD.ringkasHari(isoTutup()).sudah ? true : st().koreksi, yakinUlang: false }); },
    tdHlLepas: () => { ubahDraf(HL.hlLepas(draf().status)); set({ kabar: 'Hitungan tablet dilepas — lembar kosong lagi: hitung sendiri atau pakai hitungan lain', kabarAwas: false }); },
    // K32 (owner 2 Des 2026, butir TH-3): catatan yang tercatat sesudah hitungan tablet ditandai "ini terjadi sebelum dihitung" (ketuk lagi = dibatalkan) —
    // OWNER SAJA. Hanya mengubah draf (sinkron, tidak menulis); jejaknya ditulis bersama Tutup (tutupHari.dariTablet.dikeluarkan).
    tdSesudahKeluar: ({ id }) => { if (!akunOwner()) return set({ kabar: 'Tanda "terjadi sebelum dihitung" hanya untuk owner', kabarAwas: true }); ubahDraf(TD.tdTandaiSebelum(draf(), id)); },
    tdHlTolakBuka: ({ id }) => set({ hlTolak: st().hlTolak && st().hlTolak.id === id ? null : { id, alasan: '' } }),
    tdHlTolakKetik: (v) => set({ hlTolak: Object.assign({}, st().hlTolak, { alasan: String(v).slice(0, HL.HL_BATAS.alasan) }) }),
    tdHlTolakKirim: async () => { const t = st().hlTolak; if (!t) return; if (await tulis(HL.hlSusunTolak(t.id, t.alasan, waktu()))) { set({ hlTolak: null }); if (String(draf().dariHitung || '') === String(t.id)) ubahDraf(HL.hlLepas(draf().status)); } },
    tdHlKeTutup: () => { simpanLokal(KUNCI_KELUARGA, 'tutup'); set({ keluarga: 'tutup', kabar: '' }); },
    bukaAturT: () => { const a = TD.aturTutup(); const L = LH.lhAtur(); set({ aturT: st().aturT ? null : { persenSisih: String(a.persenSisih), kembalian: String(a.kembalian), maafSelisih: String(a.maafSelisih), alasan: a.alasan.slice(), alarmBeruntun: String(L.beruntun), alarmDalam: String(L.dalam), alarmJendela: String(L.jendela), alarmNyala: L.nyala } }); },
    tdAturKetik: (v, el) => { const a = JSON.parse(JSON.stringify(st().aturT)); if (el.dataset.i !== undefined) a.alasan[Number(el.dataset.i)] = String(v).slice(0, 40); else a[el.dataset.kolom] = String(v).slice(0, 12); set({ aturT: a }); },
    tdAturTambah: () => { const a = JSON.parse(JSON.stringify(st().aturT)); a.alasan.push(''); set({ aturT: a }); }, tdAturLepas: ({ i }) => { const a = JSON.parse(JSON.stringify(st().aturT)); a.alasan.splice(Number(i), 1); set({ aturT: a }); },
    simpanAturT: async () => { const a = st().aturT; if (!a) return; const w = waktu(); const r = TD.susunAturTutup(a, w); if (r.tolak) return tulis(r);
      // paket P6 (A119): angka alarm selisih laci berulang ikut disimpan di kiriman yang sama (aturanToko/selisihLaci) — susunAturTutup tidak diubah
      const r2 = LH.susunAturLaci({ alarmBeruntun: a.alarmBeruntun, alarmDalam: a.alarmDalam, alarmJendela: a.alarmJendela, nyala: a.alarmNyala !== false }, w); if (r2.tolak) return tulis(r2);
      await tulis({ dokumen: r.dokumen.concat(r2.dokumen), patch: Object.assign({}, r.patch, { kabar: r.patch.kabar + ' · ' + r2.patch.kabar }) }); },
    tdAlarmNyala: () => set({ aturT: Object.assign({}, st().aturT, { alarmNyala: st().aturT.alarmNyala === false }) }),
    // ---- K5b · CEK WADAH (putaran 39, owner 29 Sep e): KARTU di lembar tutup, BUKAN langkah — belum semua dicek tidak menahan tutup hari, hanya disebut.
    // sesuai / lupa = satu ketukan; dikosongkan = DUA ketukan (kalimatnya menyebut kg yang disisihkan ke karung wadah tanpa timbang). Atribusi oleh/olehUid ditulis pusat.
    tombolMati: ({ kal }) => set({ kabar: kal, kabarAwas: true }),   // tombol peran — mati dengan kalimat sebabnya, bukan hilang
    tdCek: async ({ w: W, hasil }) => {
      const tb = tombolAkun(opsi.akun ? opsi.akun() : null, 'isiUlang'); if (!tb.boleh) return set({ cekYakin: null, kabar: tb.kalimat, kabarAwas: true });
      const r = WB.wbSusunCek(W, hasil, waktu()); if (r.tolak) return set({ cekYakin: null, kabar: r.tolak, kabarAwas: true });
      if (hasil === 'kosong') { const y = st().cekYakin; if (!y || y.W !== W) return set({ cekYakin: { W, kg: r.sisihKg }, kabar: '', kabarAwas: false }); }
      set({ cekYakin: null }); if (await tulis(r)) sekali(akar.querySelector('[data-k="cw-' + WB.wbCekHari(isoTutup()).daftar.findIndex((x) => x.W === W) + '"]'), 'pegas', 520);
    },
    tdCekBatal: () => set({ cekYakin: null, kabar: '' }),
    tdCekKeStok: () => { set({ kabar: '' }); if (opsi.bukaStok) opsi.bukaStok('wadah', 'wadah'); else if (opsi.pindah) opsi.pindah('stok'); },
    // ---- K6 TUTUP BUKU
    bkMode: ({ m }) => { const T = BK.tahunBuku(kini()); if (m === 'sungguhan' && !T.bolehSungguhan) return set({ kabar: T.teks, kabarAwas: true }); if (T.acara && T.acara.status === 'selesai' && m === 'latihan') return set({ kabar: 'Tahun ' + T.tahun + ' sudah ditutup sungguhan — tidak ada yang perlu dilatih lagi', kabarAwas: true }); set({ modeB: m, langkahB: LANGKAH_KOSONG(), parafB: { owner: false, saksi: false }, siapKunci: false, selesaiLatihan: false, sesudahLive: null, kabar: m === 'sungguhan' ? 'SUNGGUHAN — mulai dari awal lagi; latihan tadi tidak terbawa' : '', kabarAwas: false }); },
    bkLewatiG3: () => set({ lewatiG3: true }),
    bkPeriksa: () => { const s = st(); const T = BK.tahunBuku(kini()); const G = BK.gerbangBuku(T.tahun, kini(), lokal(), { g3: s.lewatiG3 }); if (s.modeB === 'sungguhan' && !G.semuaOk) return set({ kabar: G.belum + ' hal belum beres — bereskan dulu', kabarAwas: true }); set({ langkahB: Object.assign({}, s.langkahB, { periksa: waktu().kini }), kabar: '' }); },
    bkCadangan: async ({ kCad: k }) => { const s = st(); const KM7 = BK.kemajuanBuku(); if (!bkUrut(s, k) && !(k === 'cadangan2' && KM7 && KM7.fase === 'selesaikan')) return set({ kabar: 'Kerjakan langkah sebelumnya dulu', kabarAwas: true }); if (s.modeB === 'latihan' && !(k === 'cadangan2' && KM7 && KM7.fase === 'selesaikan')) { set({ langkahB: Object.assign({}, s.langkahB, { [k]: waktu().kini }), kabar: 'Latihan: tidak ada berkas yang diunduh' }); return; }
      const tm = BK.bkTolakMandiri(mandiri(), false); if (tm) return set({ kabar: tm, kabarAwas: true });
      const T = BK.tahunBuku(kini()); const tahun = KM7 && KM7.fase === 'selesaikan' ? KM7.tahun : T.acara && T.acara.status === 'terkunci' ? T.acara.tahun : T.tahun;
      // §8 no. 6: selesai = tidak bisa dibatalkan lagi → arsip habis & periksa ulang dari mesin DULU (sebelum berkas diunduh); beda = ketukan kedua menyebut barisnya
      if (k === 'cadangan2') { const r0 = BK.susunSelesai(tahun, '', waktu(), s.yakinSelesai === tahun, lokal()); if (r0.tolak) return set({ yakinSelesai: r0.perluYakin ? tahun : null, kabar: r0.tolak, kabarAwas: true }); }
      const b = ssBerkasCadangan(kini()); const nama = b.nama.replace('.json', k === 'cadangan1' ? '-SEBELUM-tutup-buku.json' : '-SESUDAH-tutup-buku.json'); const bytes = unduh(b.isi, nama); if (bytes < 0) return set({ kabar: 'Peramban ini tidak bisa mengunduh berkas', kabarAwas: true });
      await tulis(susunCatatCadangan(Object.assign({}, b, { nama }), bytes, waktu(), lokal().namaPerangkat), true);
      if (k === 'cadangan1') set({ langkahB: Object.assign({}, s.langkahB, { cadangan1: waktu().kini }), cad1: nama, cad1Bytes: bytes, kabar: BK.bkKabarUnduh('Berkas', nama, bytes), kabarAwas: false });
      else { const r = BK.susunSelesai(tahun, nama, waktu(), s.yakinSelesai === tahun, lokal()); if (r.patch && !r.tolak) r.patch.kabar = BK.bkKabarUnduh('Berkas', nama, bytes) + ' ' + r.patch.kabar; set({ yakinSelesai: null }); if (await tulis(r)) set({ langkahB: Object.assign({}, s.langkahB, { cadangan2: waktu().kini }) }); } },
    bkArsip: () => { const s = st(); if (!bkUrut(s, 'arsip')) return set({ kabar: 'Kerjakan langkah sebelumnya dulu', kabarAwas: true }); const T = BK.tahunBuku(kini()); const tm = BK.bkTolakMandiri(mandiri(), s.modeB === 'latihan'); if (tm) return set({ kabar: tm, kabarAwas: true });
      const b = BK.berkasArsip(T.tahun, kini()); let bytes = 0; if (s.modeB === 'sungguhan') { bytes = unduh(b.isi, b.nama); if (bytes < 0) return set({ kabar: 'Peramban ini tidak bisa mengunduh berkas', kabarAwas: true }); }
      set({ langkahB: Object.assign({}, s.langkahB, { arsip: waktu().kini }), arsipNama: b.nama, kabar: s.modeB === 'latihan' ? 'Latihan: arsip tidak diunduh · ' + ANGKA(b.n) + ' dokumen tahun ' + T.tahun : BK.bkKabarUnduh('Arsip', b.nama, bytes, ANGKA(b.n) + ' dokumen tahun ' + T.tahun), kabarAwas: false }); },
    bkSaldo: () => { const s = st(); if (!bkUrut(s, 'saldo')) return set({ kabar: 'Kerjakan langkah sebelumnya dulu', kabarAwas: true }); set({ langkahB: Object.assign({}, s.langkahB, { saldo: waktu().kini }), kabar: '' }); },
    bkSaksi: ({ nama }) => set({ saksiB: nama, parafB: Object.assign({}, st().parafB, { saksi: false }) }),
    bkParaf: ({ siapa }) => { const s = st(); if (!bkUrut(s, 'paraf')) return set({ kabar: 'Kerjakan langkah sebelumnya dulu', kabarAwas: true }); if (siapa === 'saksi' && !s.saksiB) return set({ kabar: 'Pilih dulu siapa saksinya', kabarAwas: true }); const p = Object.assign({}, s.parafB, { [siapa]: !s.parafB[siapa] }); set({ parafB: p, langkahB: Object.assign({}, s.langkahB, { paraf: p.owner && p.saksi ? waktu().kini : '' }) }); },
    bkKunci: async () => { const s = st(); if (!bkUrut(s, 'kunci')) return set({ kabar: 'Kerjakan langkah sebelumnya dulu', kabarAwas: true }); const T = BK.tahunBuku(kini()); const B = bandingB(s, T); if (!B.semuaSama) return set({ kabar: B.ringkas, kabarAwas: true });
      if (!s.siapKunci) return set({ siapKunci: true, kabar: 'Yakin? Ketuk sekali lagi untuk mengunci tahun ' + T.tahun + (s.modeB === 'latihan' ? ' (latihan — tidak ada yang berubah)' : ''), kabarAwas: false });
      // Paket B: latihan menyusun POTRET tahun juga (tanpa menulis) — kalau gagal, ketahuan di latihan Desember, bukan saat ritual
      // sanggahan P4: juga RINGKASAN tahun (bon langganan, pelanggan, pemasok & harga beli) — jatuh / isian ditolak server / terlalu besar ketahuan di latihan
      if (s.modeB === 'latihan') { const PL = BK.potretLatihan(T.tahun, kini()); const RL = BK.ringkasLatihan(T.tahun, PL.ukuran); set({ siapKunci: false, langkahB: Object.assign({}, s.langkahB, { kunci: waktu().kini }), kabar: 'Latihan: tidak ada yang dikunci. ' + PL.teks + ' ' + RL.teks, kabarAwas: !PL.ok || !RL.ok }); return; }
      // sanggahan P4: susunKunci yang JATUH (bukan menolak) dulu tanpa kalimat apa pun — belum ada yang dikirim, owner diberi tahu & jalannya
      let r; try { r = BK.susunKunci(T.tahun, { paraf: s.parafB, saksi: s.saksiB, langkah: s.langkahB, cadangan1: s.cad1, arsipNama: s.arsipNama }, waktu(), lokal()); if (r.tolak) return set({ siapKunci: false, kabar: r.tolak, kabarAwas: true }); } catch (e) { return set({ siapKunci: false, kabar: BK.bkKalimatKunciJatuh(T.tahun, e), kabarAwas: true }); }
      set({ siapKunci: false }); await jalankanBuku(T.tahun, r.kiriman, r.titik, r.patch.kabar); },
    // tutup buku / pembatalan yang berhenti di tengah: lanjut dari kiriman / arsip yang belum masuk (rencana ada di berita acara di server — perangkat mana pun)
    bkLanjut: async () => { if (st().sibuk) return; const sb = BK.bkSambungan(lokal()); if (sb) return set({ kabar: sb, kabarAwas: true }); const KM = BK.kemajuanBuku(); if (!KM) return set({ kabar: 'Tidak ada tutup buku yang tertunda', kabarAwas: false });
      // putaran 4 P4-1: hanya perangkat pemegang (penjaga di tutup-buku-logika.js; dicek di sini dulu supaya perangkat lain tidak membaca arsip percuma)
      const bp = BK.bkBukanPemegang(KM.tahun, lokal()); if (bp) return set({ kabar: bp, kabarAwas: true });
      if (KM.fase === 'tunggu') return set({ kabar: KM.teks, kabarAwas: true });
      if (KM.fase === 'rusak') return set({ kabar: KM.teks, kabarAwas: true });
      if (KM.fase === 'batal') return jalankanBatal(KM.tahun);
      if (KM.fase === 'pembuka') { const Lj = BK.lanjutBuku(KM.tahun, lokal()); if (Lj.tolak) return set({ kabar: Lj.tolak, kabarAwas: true }); return jalankanBuku(KM.tahun, Lj.kiriman || [], Lj.titik || null, 'Tutup buku ' + KM.tahun + ' dilanjutkan.'); }
      return jalankanBuku(KM.tahun, [], null, 'Arsip ' + KM.tahun + ' dilanjutkan.'); },
    bkBatal: async () => { if (st().sibuk) return; const sb = BK.bkSambungan(lokal()); if (sb) return set({ yakinBatalB: null, kabar: sb, kabarAwas: true }); const KM = BK.kemajuanBuku(); if (KM && KM.fase === 'tunggu') return set({ yakinBatalB: null, kabar: KM.teks, kabarAwas: true }); const T = BK.tahunBuku(kini()); const tahun = KM ? KM.tahun : T.acara && T.acara.status === 'terkunci' ? T.acara.tahun : (T.era !== null ? T.era : T.tahun); const acara = KM || BK.tahunBuku(kini()).acara; if (!acara && !(BK.bkEra() !== null)) return set({ kabar: 'Tidak ada tutup buku yang terkunci', kabarAwas: true });
      const bp = BK.bkBukanPemegang(tahun, lokal()); if (bp) return set({ yakinBatalB: null, kabar: bp, kabarAwas: true });
      if (st().yakinBatalB !== tahun) return set({ yakinBatalB: tahun, kabar: 'Ketuk "batalkan" sekali lagi: saldo pembuka ' + tahun + ' ditarik dan arsipnya dikembalikan, bertahap', kabarAwas: true });
      set({ yakinBatalB: null }); return jalankanBatal(tahun); },
    // putaran 4 P4-2: AMBIL ALIH dari pemegang yang rusak / hilang — syarat & dua ketukan dijaga BK.susunAmbilAlih; selagi belum diakui server = fase tunggu
    bkAmbilAlih: async () => { if (st().sibuk) return; const KM = BK.kemajuanBuku(); if (!KM) return set({ yakinAmbilB: null, kabar: 'Tidak ada tutup buku yang tertunda', kabarAwas: false });
      const r = BK.susunAmbilAlih(KM.tahun, lokal(), waktu(), st().yakinAmbilB === KM.tahun); if (r.perluYakin) return set({ yakinAmbilB: KM.tahun, kabar: r.tolak, kabarAwas: true });
      set({ yakinAmbilB: null }); await tulis(r); },
    bkUlangi: () => set({ langkahB: LANGKAH_KOSONG(), parafB: { owner: false, saksi: false }, siapKunci: false, selesaiLatihan: false, kabar: 'Latihan diulang dari awal' }),
    bkSelesaiLatihan: () => { const s = st(); if (!bkUrut(s, 'cadangan2')) return set({ kabar: 'Kerjakan langkah sebelumnya dulu', kabarAwas: true }); set({ langkahB: Object.assign({}, s.langkahB, { cadangan2: waktu().kini }), selesaiLatihan: true, kabar: 'Latihan selesai. Tidak ada yang berubah — ulangi, atau pindah ke Sungguhan bila tahunnya sudah lewat.' }); },
    bkAcaraWa: () => { const T = BK.tahunBuku(kini()); const s = st(); const SB = BK.barisTahun(T.tahun); const teks = BK.teksAcara(T.tahun, { paraf: s.parafB, latihan: s.modeB === 'latihan' }, bandingB(s, T), SB, s.saksiB, waktu()); const w = bukaWa(teks); set({ kabar: w ? 'WhatsApp dibuka dengan berita acaranya' : 'Peramban menahan jendela WhatsApp', kabarAwas: !w }); },
    bukaAturB2: () => { const a = BK.aturBuku(); set({ aturB2: st().aturB2 ? null : { saksi: a.saksi.slice() } }); },
    bkAturKetik: (v, el) => { const a = JSON.parse(JSON.stringify(st().aturB2)); a.saksi[Number(el.dataset.i)] = String(v).slice(0, 40); set({ aturB2: a }); },
    bkAturTambah: () => { const a = JSON.parse(JSON.stringify(st().aturB2)); a.saksi.push(''); set({ aturB2: a }); }, bkAturLepas: ({ i }) => { const a = JSON.parse(JSON.stringify(st().aturB2)); a.saksi.splice(Number(i), 1); set({ aturB2: a }); },
    simpanAturB2: async () => { const a = st().aturB2; if (a) await tulis(BK.susunAturBuku(a, waktu())); },
    // siap 2027 (owner 7 Okt, A1): putusan per tanggal "tidak ditutup — diterima apa adanya" + alasan — DOKUMEN tersendiri (juga dari latihan), dibaca g1 & kunci bulan
    bkPutusKetik: (v, el) => { const p = Object.assign({}, st().bkPutus); p[el.dataset.tgl] = String(v).slice(0, 120); set({ bkPutus: p }); },
    bkPutusSimpan: async () => { await tulis(BK.susunPutusanHari(st().bkPutus, waktu())); },
    bkPutusCabut: async ({ iso: t }) => { const p = {}; p[t] = ''; await tulis(BK.susunPutusanHari(p, waktu())); },
    // Paket C: kartu pemeriksaan sesudah tutup buku — tampilkan semua baris / unduh hasilnya (berkas, disimpan bersama cadangan SESUDAH)
    pstRinci: () => set({ pstRinci: !st().pstRinci }),
    pstUnduh: () => { let H = null; try { H = PST.pstPeriksa(kini(), muatData()); } catch (e) { console.error('pemeriksaan sesudah tutup buku', e); }
      if (!H) return set({ kabar: 'Tidak ada pemeriksaan tutup buku yang bisa diunduh sekarang', kabarAwas: true });
      const B = PST.pstBerkas(H, kini()); const bytes = unduh(B.isi, B.nama);
      set(bytes < 0 ? { kabar: 'Peramban ini tidak bisa mengunduh berkas', kabarAwas: true } : { kabar: 'Hasil pemeriksaan ' + B.nama + ' (' + BK.bkUkuranBerkas(bytes) + ') dikirim ke Unduhan (' + H.ringkas + ') — pastikan ada di Unduhan/Files dengan ukuran yang sama, lalu simpan bersama cadangan SESUDAH, di ≥ 2 tempat di luar perangkat ini', kabarAwas: !H.beres }); },
    // A9: catatan susulan (bertanggal tahun yang sudah ditutup, masuk sesudah penanda) — "sudah dicatat" = jumlahnya disimpan, catatannya TIDAK dihapus
    bkSusulanCatat: async () => { const S = BK.susulanBuku(); if (!S) return set({ kabar: 'Tidak ada catatan susulan', kabarAwas: false }); await tulis(BK.susunCatatSusulan(S.tahun, waktu())); },
    // ---- KUNCI BULAN (putaran 25)
    kpCentang: ({ id }) => { const c = Object.assign({}, st().kpCentang); c[id] = !c[id]; set({ kpCentang: c, kpSiap: false }); },
    // siap 2027: putusan TERSIMPAN (Tutup buku langkah 1) jadi titik awal — ketukan pada pilihan yang sudah aktif tidak menghapus alasannya (mencabut putusan
    // tersimpan hanya di Tutup buku); pilihan lain membawa alasannya
    kpPutus: ({ iso: t, jenis }) => { const p = Object.assign({}, st().kpPutus); const aktif = putusanKunci(st())[t];
      if (aktif && aktif.jenis === jenis) { if (!p[t]) return; delete p[t]; } else p[t] = { jenis, alasan: (aktif || {}).alasan || '' }; set({ kpPutus: p, kpSiap: false }); },
    kpAlasanHari: (v, el) => { const p = Object.assign({}, st().kpPutus); const t = el.dataset.tgl; p[t] = Object.assign({ jenis: 'diterima' }, p[t] || {}, { alasan: String(v).slice(0, 120) }); set({ kpPutus: p, kpSiap: false }); },
    kpKunci: async () => {
      const s = st(); const c = KP.kpCalon(kini()); if (!c) return set({ kabar: 'Semua bulan yang sudah lewat sudah terkunci', kabarAwas: false });
      const D = KP.kpDaftarPeriksa(c, kini(), konteksKunci()); if (!D.boleh) return set({ kpSiap: false, kabar: D.belum + ' butir daftar periksa belum beres' + (D.blokir ? ' (' + D.blokir + ' memblokir ⛔)' : ''), kabarAwas: true });
      if (!s.kpSiap) return set({ kpSiap: true, kabar: 'Yakin mengunci ' + KP.kpNama(c) + '? Sesudah ini catatan bertanggal ' + KP.kpNama(c) + ' tidak bisa ditambah, diubah, atau dihapus siapa pun — termasuk owner. Ketuk sekali lagi', kabarAwas: false });
      const r = KP.susunKunciBulan(c, konteksKunci(), waktu(), opsi.akun ? opsi.akun() : null, kini()); set({ kpSiap: false }); if (await tulis(r)) set({ kpCentang: {}, kpPutus: {} }); },
    kpBukaMulai: () => set({ kpBuka: st().kpBuka ? null : { alasan: '', ketik: '' }, kpSiap: false }),
    kpBukaKetik: (v, el) => { const b = Object.assign({ alasan: '', ketik: '' }, st().kpBuka); b[el.dataset.kolom] = String(v).slice(0, 200); set({ kpBuka: b }); },
    kpBukaSimpan: async () => { const b = st().kpBuka || {}; await tulis(KP.susunBukaBulan(b.alasan, b.ketik, waktu(), opsi.akun ? opsi.akun() : null)); },
    kpAturBuka: () => set({ kpAtur: st().kpAtur === null ? String(KP.kpKeadaan().tenggang) : null }),
    kpAturKetik: (v) => set({ kpAtur: String(v).replace(/\D/g, '').slice(0, 2) }),
    kpAturSimpan: async () => { await tulis(KP.susunAturKunci(st().kpAtur, waktu())); },
    kpLupakan: async ({ id }) => { const r = KP.susunLupakanPerangkat(id, st().kpYakinLupa === id); if (r.perluYakin) return set({ kpYakinLupa: id, kabar: r.tolak, kabarAwas: false }); await tulis(r); },
  };
  // konteks daftar periksa kunci bulan: antrean & kiriman ditolak di perangkat ini, nota parkir di Jual, keputusan per hari & centang owner
  // hemat baca nyala (#111): `hemat` = peta koleksi yang belum lengkap (⛔ butir kunci bulan — potret angka bulan itu dibekukan di riwayat); mati: tidak ada
  const konteksKunci = () => { const L = lokal(); const s = st(); return Object.assign({ lokal: { antreLokal: L.antreLokal || { belum: [], ditolak: [] }, antre: L.antre || [] }, parkir: L.parkir || [], putusanHari: putusanKunci(s), centang: s.kpCentang },
    hematNyala(L) ? { hemat: Object.assign({}, L.hemat.belumLengkap || {}) } : {}); };
  // siap 2027 (A1): putusan per tanggal yang sudah tersimpan (Tutup buku langkah 1 / kunci bulan sebelumnya) dipakai ulang; pilihan di kartu Kunci bulan menang
  const putusanKunci = (s) => Object.assign({}, BK.putusanHari(), s.kpPutus);
  const bkUrut = (s, k) => { const i = BK.LANGKAH_BUKU.findIndex((l) => l[0] === k); return BK.LANGKAH_BUKU.slice(0, i).every((l) => !!s.langkahB[l[0]]); };
  // TUTUP BUKU BERTAHAP (rancangan Okt 2026): kiriman berurutan; tiap kiriman MENUNGGU pengakuan server (opsi tunggu — bukan 1,5 detik), yang sudah masuk tidak
  // pernah dikirim ulang (lanjutBuku memeriksa id). Sesudah penanda: arsip dari sisa catatan tahun itu, lalu periksa ulang dari mesin pada hari tutup buku dimulai.
  async function jalankanBuku(tahun, kiriman, titik, kabarAkhir) {
    const s = st(); set({ sibuk: true });
    for (let i = 0; i < kiriman.length; i += 1) {
      const k = kiriman[i]; set({ progres: { sudah: k.ke - 1, total: k.total, satuan: k.lanjutan ? 'kiriman lanjutan saldo pembuka' : 'kiriman saldo pembuka' } });
      // putaran 4 P4-1: perangkat yang tertidur di tengah lalu hidup lagi sesudah diambil alih tidak mengirim kiriman berikutnya
      const bpK = BK.bkBukanPemegang(tahun, lokal()); if (bpK) { set({ sibuk: false, progres: null, kabar: bpK, kabarAwas: true }); return false; }
      let h = null; try { h = await tulisDokumen(k.dokumen, k.hapus || [], { tunggu: true }); } catch (e) { h = { gagal: true, pesan: e && e.message ? e.message : String(e) }; }
      if (!h || h.gagal || h.antre) { set({ sibuk: false, progres: null, kabar: BK.kabarBerhentiBuku(k.lanjutan ? 'lanjut' : 'kunci', tahun, k.ke, k.total, h, k), kabarAwas: true }); return false; }
    }
    if (titik) setelTitik(titik);
    // v7 (owner 7 Okt, K8): ada bulan terkunci → PINTU TUTUP BUKU dibuka / diperbarui (tinggal < 12 jam) SEBELUM arsip — server menerima arsip bulan terkunci
    // hanya selama pintu tahun itu terbuka. Gagal = arsip belum dimulai (tidak ada yang berpindah); Lanjutkan mencoba lagi.
    if (!(await bukaPintu(tahun, 'Arsip'))) return false;
    const A = BK.arsipBuku(tahun); set({ progres: { sudah: 0, total: A.n, satuan: 'dokumen dipindah ke arsip' } });
    // putaran 3 AAL1: daftar arsip dihitung SEKALI — sebelum tiap potongan berikutnya status berita acara di cache dibaca ulang; dibatalkan (perangkat lain) = berhenti
    // putaran 4 P4-3: juga sesudah potongan TERAKHIR (dulu `sudah < total` — potongan terakhir yang mendarat sesudah pembatalan tertinggal di arsip)
    // susulan: potongan yang terkirim sebelum pembatalan terlihat dikembalikan sendiri (BK.arsipBalikBuku — hanya bila tahun itu dibatalkan)
    let henti = BK.arsipBerhentiBuku(tahun, lokal()); let tadi = 0, potongTadi = [];
    try { if (!henti) await arsipkanDokumen(tahun, A.daftar, (sudah, total) => { set({ progres: { sudah, total, satuan: 'dokumen dipindah ke arsip' } }); potongTadi = A.daftar.slice(tadi, sudah); tadi = sudah; henti = BK.arsipBerhentiBuku(tahun, lokal()); if (henti) throw new Error(henti); }); } catch (e) {
      const balik = henti ? BK.arsipBalikBuku(tahun, potongTadi) : []; if (balik.length) { try { await pulihkanArsip(tahun, balik); } catch (e2) { console.error(e2); } }
      set({ sibuk: false, progres: null, kabar: henti || 'Arsip terhenti: ' + (e && e.message ? e.message : e) + ' — ketuk "Lanjutkan"; yang sudah pindah tidak diulang. Sampai habis, angka toko DOBEL.', kabarAwas: true }); return false; }
    if (henti) { set({ sibuk: false, progres: null, kabar: henti, kabarAwas: true }); return false; }
    // putaran 3 UTBU-1: hasil periksa ulang DIBEKUKAN saat arsip habis (putaran 4 P4-4: dokumen tersendiri tanpa status, bertanda percobaan) — "selesai" memakainya;
    // tulisan gagal = selesai menghitung ulang
    const PA = BK.susunPeriksaArsip(tahun, waktu(), lokal(), true); if (PA.dokumen) { try { await tulisDokumen(PA.dokumen, [], { tunggu: true }); } catch (e) { console.error(e); } }
    const PU = PA.PU || { semuaSama: false, ringkas: 'pemeriksaan ulang tidak bisa dijalankan', beda: [] };
    set({ sibuk: false, progres: null, sesudahLive: PU, langkahB: Object.assign({}, s.langkahB, { kunci: waktu().kini }), kabar: (kabarAkhir || '') + (PU.semuaSama ? ' Diperiksa ulang dari mesin: semua baris sama.' : ' AWAS: ' + BK.bkKalimatPeriksa(PA.PU) + ' — periksa dulu, jangan diselesaikan.'), kabarAwas: !PU.semuaSama });
    return true;
  }
  async function jalankanBatal(tahun, arsipAda) {
    set({ sibuk: true, progres: { sudah: 0, total: 0 } }); let arsip = arsipAda || null;
    if (!arsip) { try { arsip = await bacaArsipTahun(tahun); } catch (e) { set({ sibuk: false, progres: null, kabar: 'Arsip tidak terbaca: ' + (e && e.message ? e.message : e), kabarAwas: true }); return false; } }
    const r = BK.susunBatal(tahun, arsip, waktu(), lokal()); if (r.tolak) { set({ sibuk: false, progres: null, kabar: r.tolak, kabarAwas: true }); return false; }
    for (let i = 0; i < r.kiriman.length; i += 1) {
      const k = r.kiriman[i]; set({ progres: { sudah: i, total: r.kiriman.length, satuan: 'kiriman tarik saldo pembuka' } });
      const bpK = BK.bkBukanPemegang(tahun, lokal()); if (bpK) { set({ sibuk: false, progres: null, kabar: bpK, kabarAwas: true }); return false; }
      let h = null; try { h = await tulisDokumen(k.dokumen, k.hapus || [], { tunggu: true }); } catch (e) { h = { gagal: true, pesan: e && e.message ? e.message : String(e) }; }
      if (!h || h.gagal || h.antre) { set({ sibuk: false, progres: null, kabar: BK.kabarBerhentiBuku('batal', tahun, i + 1, r.kiriman.length, h), kabarAwas: true }); return false; }
    }
    // putaran 3 AAL1 (susulan): arsip yang berjalan di perangkat lain bisa memindah satu–dua potongan lagi sebelum melihat pembatalan — arsip dibaca ulang
    // sekali sebelum berita acara 'dibatalkan', sisanya ikut dikembalikan
    // TRV6-EKOR-1: ekor ini berhenti bila tutup buku tahun itu diubah perangkat lain (BK.pulihBerhentiBuku: bukan lagi 'membatalkan' percobaan ini, atau bukan
    // pemegang) — dibaca sebelum tiap langkah dan sesudah SETIAP potongan, termasuk yang terakhir. Potongan yang mendarat lalu membuatnya berhenti diarsipkan
    // lagi HANYA bila percobaan lain sudah terkunci / selesai (BK.pulihBalikBuku); potongan yang lolos pemeriksaannya sah kembali (tidak diarsipkan lagi)
    let henti = '', potongTadi = []; const cekEkor = () => { henti = BK.pulihBerhentiBuku(tahun, lokal(), r.percobaan); if (henti) throw new Error(henti); };
    const kembalikan = (daftar) => { let tadi = 0; return pulihkanArsip(tahun, daftar, (sudah, total) => { set({ progres: { sudah, total, satuan: 'dokumen dikembalikan dari arsip' } }); potongTadi = daftar.slice(tadi, sudah); tadi = sudah; cekEkor(); potongTadi = []; }); };
    try { cekEkor(); await kembalikan(r.pulih); cekEkor(); const sisaA = await bacaArsipTahun(tahun); cekEkor(); if (sisaA.length) await kembalikan(sisaA); cekEkor(); } catch (e) {
      const ulang = henti ? BK.pulihBalikBuku(tahun, potongTadi, r.percobaan) : []; if (ulang.length) { try { await arsipkanDokumen(tahun, ulang); } catch (e2) { console.error(e2); } }
      set({ sibuk: false, progres: null, kabar: henti || 'Pengembalian terhenti: ' + (e && e.message ? e.message : e) + ' — ketuk "Lanjutkan" untuk meneruskan pembatalan', kabarAwas: true }); return false; }
    let h2 = null; try { h2 = await tulisDokumen(r.akhirDokumen || [r.akhir], [], { tunggu: true }); } catch (e) { h2 = { gagal: true }; } if (!h2 || h2.gagal || h2.antre) { set({ sibuk: false, progres: null, kabar: 'Berita acara belum tercatat dibatalkan — ketuk "Lanjutkan"', kabarAwas: true }); return false; }
    setelTitik(r.titik); set({ sibuk: false, progres: null, langkahB: LANGKAH_KOSONG(), parafB: { owner: false, saksi: false }, sesudahLive: null, kabar: r.patch.kabar, kabarAwas: false }); return true;
  }
  // v7 (K8): pintu tutup buku (pengaturan/pintuBuku) sebelum arsip — BK.susunPintu = {} bila tidak perlu (tanpa bulan terkunci) atau masih segar. Pembatalan membuka /
  // memperbarui pintunya di kiriman PERTAMA pembatalan (BK.susunBatal), tepat sebelum saldo pembuka ditarik & arsip dikembalikan
  async function bukaPintu(tahun, apa) {
    const Pn = BK.susunPintu(tahun, waktu()); if (!Pn.dokumen) return true;
    let hp = null; try { hp = await tulisDokumen(Pn.dokumen, [], { tunggu: true }); } catch (e) { hp = { gagal: true, pesan: e && e.message ? e.message : String(e) }; }
    if (hp && !hp.gagal && !hp.antre) return true;
    set({ sibuk: false, progres: null, kabar: apa + ' ' + tahun + ' belum dimulai: pintu tutup buku belum terbuka di server' + (hp && hp.pesan ? ' (' + hp.pesan + ')' : '') + ' — tidak ada catatan yang berpindah. Sambungkan internet, lalu ketuk "Lanjutkan".', kabarAwas: true });
    return false;
  }
  const bandingB = (s, T) => { const SB = BK.barisTahun(T.tahun); if (!s.langkahB.saldo) return BK.bandingBuku(SB, null); const P = BK.pembukaBuku(T.tahun, { idUnik: () => 0 }); return BK.bandingBuku(SB, BK.sesudahDariPembuka(P, SB)); };
  delegasi(akar, AKSI);
  // owner 26 Nov 2026: pilihan berkas — foto nota kas kecil & berkas mutasi rekening (peristiwa 'change'; penangan yang jatuh tetap dikabarkan)
  akar.addEventListener('change', (ev) => { const el = ev.target && ev.target.closest ? ev.target.closest('[data-foto-nota],[data-berkas-mutasi]') : null; if (!el) return;
    const jatuh = (e) => set({ kabar: (el.hasAttribute('data-berkas-mutasi') ? 'Berkas mutasi' : 'Foto nota') + ' gagal diproses: ' + String((e && e.message) || e), kabarAwas: true });
    (el.hasAttribute('data-berkas-mutasi') ? berkasMutasiDipilih(el) : fotoNotaDipilih(el)).catch(jatuh); });

  // ================= GAMBAR =================
  function gambar() {
    if (!tampil || terkunci()) { _kotor = true; return; } _kotor = false; _kunciLuar = kunciLuar(); const s = st(); const sumber = sumberData(); const L = lebar();
    pasang(akar, h`
      <div class="latar-bola"><div class="bola emas"></div><div class="bola platina"></div><div class="bola sampanye"></div></div>
      <header class="kepala-jual">
        <div><div class="serif" style="font-size: 26px;">Uang</div><div class="ket">${tanggalPendek(iso())} · ${sumber.jenis === 'firestore' ? opsi.statusRingkas() : sumber.jenis === 'cadangan' ? 'membaca cadangan' : 'belum tersambung'}</div></div>
        <div style="display: flex; gap: 8px; align-items: center;">${opsi.lonceng ? mentah(opsi.lonceng()) : ''}<div class="pil pil-akun ${sumber.jenis === 'firestore' ? '' : 'kedip'}" data-pil-akun title="Akun yang masuk · ketuk untuk Keluar">${sumber.jenis === 'firestore' ? opsi.statusRingkas() : sumber.jenis === 'cadangan' ? 'CADANGAN' : 'belum ada data'}</div>
          <div class="kaca-btn kecil" data-aksi="keMenu">‹ Menu</div><div class="tombol-mode" data-aksi="mode">${mentah(IKON[opsi.mode() === 'gelap' ? 'terang' : 'gelap'])}</div></div>
      </header>
      <div class="jalur rapat" data-k="keluarga">${UG.KELUARGA_UANG.map(([id, nm]) => h`<div class="seg ${s.keluarga === id ? 'aktif' : ''}" data-aksi="keluarga" data-nama="${id}" data-k="kg-${id}">${nm}</div>`)}</div>
      ${s.kabar ? h`<div class="pita-info ${s.kabarAwas ? 'awas' : 'emas'}" data-k="kabar" data-aksi="tutupKabar" style="cursor: pointer;">${s.kabar}</div>` : ''}
      ${s.keluarga === 'keluar' ? gambarKeluar(s, L) : s.keluarga === 'upah' ? gambarUpah(s, L) : s.keluarga === 'owner' ? gambarOwner(s, L) : s.keluarga === 'pindah' ? gambarPindah(s, L) : s.keluarga === 'rekening' ? gambarRekening(s, L) : s.keluarga === 'tutup' ? gambarTutup(s, L) : gambarBuku(s, L)}
    `);
    gulirkan(akar, RP);
  }
  const kantongRingkas = (S, aktif, ke, aksi) => h`<div class="ug-kantong" data-k="kantong">${[['laci', 'Laci'], ['brankas', 'Brankas'], ['rekening', 'Rekening'], ['amplop', 'Amplop laba']].map(([id, nm]) => h`<div class="${aktif === id ? 'aktif' : ''} ${ke === id ? 'ke' : ''} ${S.ada && S.minus.indexOf(id) >= 0 ? 'minus' : ''}" data-k="kt-${id}" ${aksi && id !== 'amplop' ? mentah('data-aksi="' + aksi + '" data-d="' + id + '"') : ''}><span class="l">${nm}</span><span class="a" ${S.ada ? mentah('data-gulir="' + Math.round(S[id]) + '"') : ''}>${S.ada ? RP(S[id]) : '—'}</span></div>`)}</div>`;
  const urungPita = (u, aksi) => (u ? h`<div class="pita-info emas" data-k="urung" style="display: flex; justify-content: space-between; gap: 8px; align-items: center;"><span>Tercatat. Salah? Masih bisa dibatalkan ±90 detik.</span><span class="kaca-btn kecil" data-aksi="${aksi}">batalkan</span></div>` : '');
  // pindah = [[kunciTujuan, label], …] (putaran 29): tombol memindahkan baris ke daftar tujuan lain
  const daftarAtur = (judul, daftar, ketikAksi, tambahAksi, lepasAksi, kunci, kolomN, contoh, pindah) => h`<div data-k="atur-${kunci}"><div class="label">${judul}</div>
    ${daftar.map((x, i) => h`<div class="ug-baris dua" data-k="ar-${kunci}-${i}" style="gap: 6px;"><div style="display: flex; gap: 6px;"><input class="ketik-nama" type="text" placeholder="${contoh || 'nama'}" value="${typeof x === 'string' ? x : x.nama}" data-ketik="${ketikAksi}" data-daftar="${kunci}" data-i="${i}" data-kolom="nama">${kolomN ? h`<input class="ketik-nama" type="text" inputmode="numeric" placeholder="biasanya" style="max-width: 110px;" value="${x[kolomN]}" data-ketik="${ketikAksi}" data-daftar="${kunci}" data-i="${i}" data-kolom="${kolomN}">` : ''}</div><div style="display: flex; gap: 4px;">${(pindah || []).map(([ke, lbl]) => h`<div class="kaca-btn kecil" data-aksi="ukAturPindah" data-daftar="${kunci}" data-i="${i}" data-ke="${ke}" title="pindahkan ke ${lbl}">→ ${lbl}</div>`)}<div class="kaca-btn kecil putus" data-aksi="${lepasAksi}" data-daftar="${kunci}" data-i="${i}">hapus</div></div></div>`)}
    <div class="kaca-btn kecil" data-aksi="${tambahAksi}" data-daftar="${kunci}" style="align-self: flex-start; margin-top: 4px;">＋ tambah</div></div>`;

  // ---------- K1 · UANG KELUAR (Pita Laci)
  // owner 21 Nov 2026: titipan uang keluar & pesan dari tablet. Titipan: laci di buku belum berkurang sampai disetujui; uangnya ditulis bertanggal
  // titipannya (saat uang keluar dari laci). Betulkan = owner mengoreksi nominal / keterangan / jenis / nama sebelum menyetujui (angka asli tetap di catatan).
  // owner 22 Nov 2026 (paket ③): ke mana titipan barang masuk ditulis kalau disetujui apa adanya — upah bongkar → kedatangannya; bayar supir → bon bawaan
  function tujuanTitip(t) {
    if (t.jenis === 'bongkar') return ' · disetujui = ' + (t.ongkir ? 'ongkos kirim' : 'upah bongkar') + ' kedatangan ' + (t.pemasok || '') + ' (modal barang)';
    if (t.jenis !== 'bayarBon') return '';
    const P = TP.tpBonPilihan(t.id, kini()); const b = P.bon.find((x) => String(x.id) === String(P.bawaan));
    return b ? ' · disetujui = bayar bon ' + b.pemasok + ' ' + tanggalPendek(b.tanggal) + ' (sisa ' + RP(b.sisa) + ') — bon lain: Betulkan' : ' · ' + (t.pemasok || 'pemasok ini') + ' tidak punya bon yang masih bersisa';
  }
  // owner 28 Nov 2026 (rules v27): tugas foto bukti yang menunjuk satu titipan + jawabannya (persetujuan tugasSelesai) — fotonya dibuka di Menu › Toko ini › Peran & persetujuan › Persetujuan
  function fotoDiminta(id) { const D = cacheMentah('persetujuan'); const tugas = D.find((m) => m && m.tindakan === KB_TUGAS_OWNER && String(m.rujukan || '') === String(id)) || null;
    return { tugas, jawab: tugas ? D.find((m) => m && m.tindakan === 'tugasSelesai' && String(m.tugasId || '') === String(tugas.id)) || null : null }; }
  function gambarTitipan(s, TT) {
    const P = TP.tpMenunggu().filter((b) => b.pesan); const T = s.ttBuka || {};
    const namaKasbon = UP.aturUpah().aktif.map((o) => o.nama);
    const satu = (t) => { const buka = T.id === t.id ? T : null;
      const betul = buka && buka.mode === 'betul' ? h`<div class="tt-betul" data-k="tt-betul-${t.id}" style="display: flex; flex-direction: column; gap: 6px; margin-top: 6px;">
          <div class="tombol-baris rapat">${(t.jenis === 'bongkar' ? TP.TP_JENIS_SEMUA : TP.TP_JENIS).map(([j, n]) => h`<div class="kaca-btn kecil ${buka.jenis === j ? 'aktif' : ''}" data-aksi="ukTtJenis" data-j="${j}">${n}</div>`)}</div>
          ${buka.jenis === 'bayarBon' ? (() => { const P = TP.tpBonPilihan(t.id, kini()); return P.bon.length ? h`<div class="tombol-baris rapat" data-k="tt-bon">${P.bon.map((x) => h`<div class="kaca-btn kecil ${String(buka.bonId || P.bawaan) === String(x.id) ? 'aktif' : ''}" data-aksi="ukTtBon" data-b="${x.id}">bon ${tanggalPendek(x.tanggal)} · sisa ${RP(x.sisa)}${String(x.id) === String(t.batchId) ? ' · kedatangan ini' : ''}</div>`)}</div>` : h`<div class="ket awas-teks">${t.pemasok || 'Pemasok ini'} tidak punya bon yang masih bersisa — ganti jenisnya atau tolak.</div>`; })() : ''}
          <div style="display: flex; gap: 6px;"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="nominal" value="${buka.nominal}" data-ketik="ukTtKetik" data-kolom="nominal"><input class="ketik-nama" type="text" placeholder="keterangan" value="${buka.teks}" data-ketik="ukTtKetik" data-kolom="teks"></div>
          ${buka.jenis === 'kasbon' || buka.jenis === 'karyawan' ? h`<div class="tombol-baris rapat" data-k="tt-nama">${namaKasbon.map((n) => h`<div class="kaca-btn kecil ${buka.nama === n ? 'aktif' : ''}" data-aksi="ukTtNama" data-n="${n}">${n}</div>`)}${buka.nama && namaKasbon.indexOf(buka.nama) < 0 ? h`<div class="kaca-btn kecil aktif">${buka.nama} (dari tablet)</div>` : ''}</div>` : ''}
          <div class="kaca-btn aktif emas" data-aksi="ukTtSetujuBetul">Setujui dengan betulan</div></div>` : '';
      const tolak = buka && buka.mode === 'tolak' ? h`<div style="display: flex; gap: 6px; margin-top: 4px;"><input class="ketik-nama" type="text" placeholder="alasan menolak" value="${buka.alasan}" data-ketik="ukTolakKetik"><div class="kaca-btn kecil awas" data-aksi="ukTolakKirim">tolak</div></div>` : '';
      return h`<div class="ug-baris dua tunggu" data-k="tt-${t.id}"><div style="min-width: 0;"><div>${t.oleh} · ${t.namaJenis}${t.nama ? ' · ' + t.nama : ''}${t.pemasok && (t.teks || '').indexOf(t.pemasok) < 0 ? ' · ' + t.pemasok : ''}${t.teks ? ' · ' + t.teks : ''} · <b>${RP(t.n)}</b></div>
          <div class="k2">${tanggalPendek(t.tanggal)} ${t.jam} · dari tablet · laci${tujuanTitip(t)}</div>${t.tungguIzin ? h`<div class="ket awas-teks" data-k="tt-izin-${t.id}">LEWAT BATAS — uangnya belum diambil, ${t.oleh} menunggu jawaban lu. Disetujui = tercatat keluar saat lu setujui.</div>` : ''}${t.ks && t.ks.lewat ? h`<div class="ket awas-teks" data-k="tt-ks-${t.id}">Kas kecil: ${t.ks.teks}</div>` : ''}${t.ks && t.ks.perluNota ? h`<div class="k2" data-k="tt-nota-${t.id}">≥ ${RP(t.ks.atur.notaMin)}: sesudah disetujui, tandai notanya di daftar Hari ini${t.ks.fotoWajib ? ' (foto nota wajib)' : ''}</div>` : ''}${(() => { const F = fotoDiminta(t.id); return F.tugas ? h`<div class="k2" data-k="tt-foto-${t.id}">${F.jawab ? (F.jawab.fotoId ? 'Foto bukti SUDAH dikirim ' + F.jawab.jam + ' — lihat di Menu › Toko ini › Peran & persetujuan › Persetujuan' : 'Dijawab tanpa foto: ' + F.jawab.teks) : 'Foto bukti diminta ' + F.tugas.jam + ' — menunggu tablet'}</div>` : ''; })()}${tolak}${betul}</div>
        <div style="display: flex; gap: 6px; align-items: flex-start;">${fotoDiminta(t.id).tugas ? '' : h`<div class="kaca-btn kecil" data-aksi="ukMintaFoto" data-id="${t.id}">Minta foto</div>`}<div class="kaca-btn kecil" data-aksi="ukTitipan" data-id="${t.id}" data-setuju="0">Tolak</div><div class="kaca-btn kecil" data-aksi="ukTtBetul" data-id="${t.id}">Betulkan</div><div class="kaca-btn kecil aktif" data-aksi="ukTitipan" data-id="${t.id}" data-setuju="1">Setujui</div></div></div>`; };
    const pesan = (p) => { const buka = T.id === p.id && T.mode === 'baca' ? T : null;
      return h`<div class="ug-baris dua tunggu" data-k="ps-${p.id}"><div style="min-width: 0;"><div>${p.kabar ? h`<b>Barang masuk</b> · ${p.dari}: ${p.teks}` : h`${p.dari}: ${p.teks}`}</div><div class="k2">${tanggalPendek(p.tanggal)} ${p.jam} · ${p.kabar ? 'kabar dari tablet — harga & jumlah bisa dibetulkan di Stok › Barang masuk (koreksi kedatangan)' : 'pesan dari tablet'}</div>
          ${buka ? h`<div style="display: flex; gap: 6px; margin-top: 4px;"><input class="ketik-nama" type="text" placeholder="balasan singkat (boleh kosong)" value="${buka.balasan}" data-ketik="ukTtKetik" data-kolom="balasan"></div>` : ''}</div>
        <div style="display: flex; gap: 6px; align-items: flex-start;">${buka ? '' : h`<div class="kaca-btn kecil" data-aksi="ukPesanBuka" data-id="${p.id}">Balas</div>`}<div class="kaca-btn kecil aktif" data-aksi="ukPesanBaca" data-id="${p.id}">${buka && buka.balasan ? 'Kirim & tandai ' + (p.kabar ? 'diperiksa' : 'dibaca') : p.kabar ? 'Sudah diperiksa' : 'Tandai dibaca'}</div></div></div>`; };
    const HLM = HL.hlMenungguSemua();   // owner 22 Nov 2026 (paket ④): hitungan laci dari tablet diselesaikan di Tutup hari
    return h`${HLM.length ? h`<div class="pita-info emas" data-k="hl-pita">${HLM.length} hitungan laci dari tablet menunggu (${HLM[0].dari} ${tanggalPendek(HLM[0].tanggal)} ${HLM[0].jam} · ${RP(HLM[0].hitung)}) — <span data-aksi="tdHlKeTutup" style="text-decoration: underline; cursor: pointer;">buka Tutup hari ›</span></div>` : ''}${TT.length ? h`<div class="label" data-k="tt-judul">${TT.length} titipan dari tablet menunggu · ${RP(TT.reduce((a, t) => a + t.n, 0))} — laci di buku belum berkurang</div>${TT.map(satu)}` : ''}
      ${P.length ? h`<div class="label" data-k="ps-judul">${P.length} pesan dari tablet</div>${P.map(pesan)}` : ''}`;
  }
  // ---- owner 26 Nov 2026 (A37): KAS KECIL — batas, tanda nota, foto nota (pemilih berkas tersembunyi: kamera & galeri, untuk catatan baru dan untuk menandai)
  const inputFotoNota = h`<input id="fotoNotaKamera" type="file" accept="image/*" capture="environment" data-foto-nota="catat" hidden><input id="fotoNotaGaleri" type="file" accept="image/*" data-foto-nota="catat" hidden>
    <input id="fotoTandaKamera" type="file" accept="image/*" capture="environment" data-foto-nota="tanda" hidden><input id="fotoTandaGaleri" type="file" accept="image/*" data-foto-nota="tanda" hidden>`;
  function kartuKasKecil(s, H) {
    const K = H.ks; const c = s.catat; const fotoTombol = (pre, ada) => h`<div class="tombol-baris rapat" data-k="ks-foto"><label class="kaca-btn kecil ${ada ? '' : 'aktif'}" for="${pre}Kamera">${ada ? 'ganti foto nota' : 'foto nota'}${K.fotoWajib ? ' · WAJIB' : ' · boleh'}</label><label class="kaca-btn kecil" for="${pre}Galeri">dari galeri</label>${ada ? h`<div class="kaca-btn kecil putus" data-aksi="ukFotoLepas">lepas foto (${FB.fbnKB(ada.byte)})</div>` : ''}</div>`;
    return h`<div data-k="ks" style="display: flex; flex-direction: column; gap: 6px;">
      <div class="ket" data-k="ks-sisa" style="font-size: 11px;">Kas kecil hari ini ${RP(K.terpakai)}${K.batasHari > 0 ? ' dari batas ' + RP(K.batasHari) + ' · sesudah ini ' + RP(K.sesudah) : ' (batas sehari mati)'}${K.batasCatatan > 0 ? ' · batas per catatan ' + RP(K.batasCatatan) : ''}</div>
      ${K.lewat ? h`<div class="pita-info awas" data-k="ks-lewat">${K.teks}</div><input class="ketik-nama" type="text" placeholder="alasan lewat batas (wajib)" value="${c.alasanKas || ''}" data-ketik="ukKetik" data-kolom="alasanKas">` : ''}
      ${K.perluNota ? h`<div class="ug-dua" data-k="ks-nota"><div class="kaca-btn ${c.nota === 'ada' ? 'aktif' : ''}" data-aksi="ukNota" data-n="ada">Ada nota kertas</div><div class="kaca-btn ${c.nota === 'tanpa' ? 'aktif' : ''}" data-aksi="ukNota" data-n="tanpa">Tanpa nota</div></div>
        ${c.nota === 'tanpa' ? h`<input class="ketik-nama" type="text" placeholder="kenapa tanpa nota (wajib)" value="${c.alasanNota || ''}" data-ketik="ukKetik" data-kolom="alasanNota">` : ''}${c.nota === 'ada' ? fotoTombol('fotoNota', fotoNota) : ''}`
        : h`<div class="ket" style="font-size: 10.5px;">${K.atur.notaMin > 0 ? 'Di bawah ' + RP(K.atur.notaMin) + ' nota tidak wajib.' : 'Wajib nota dimatikan (Atur kas kecil).'}</div>`}</div>`;
  }
  /** Tanda nota satu baris buku hari ini (kas kecil): yang belum beres merah; ubah / tandai; lihat foto. */
  function barisNota(s, r) {
    if (!r.ks || (!r.notaKurang && !r.nota && !r.alasanKas)) return '';
    const buka = s.notaBuka && s.notaBuka.id === r.id ? s.notaBuka : null; const F = s.notaFoto && s.notaFoto.id === r.id ? s.notaFoto : null; const A = UG.aturKasKecil();
    return h`<div class="k2 ${r.notaKurang ? 'awas-teks' : ''}" data-k="nota-${r.id}">${r.notaKurang ? 'nota: ' + r.notaKurang : r.nota === 'ada' ? 'ada nota' + (r.foto.length ? ' · ' + r.foto.length + ' foto' : '') : r.nota === 'tanpa' ? 'tanpa nota · ' + r.alasanNota : ''}${r.alasanKas ? ' · lewat batas: ' + r.alasanKas : ''}
        <span class="kaca-btn kecil" data-aksi="ukNotaBuka" data-id="${r.id}">${r.notaKurang ? 'tandai nota' : 'ubah nota'}</span>${r.foto.length ? h` <span class="kaca-btn kecil" data-aksi="ukNotaLihat" data-id="${r.id}">lihat foto</span>` : ''}</div>
      ${buka ? h`<div data-k="nota-lembar-${r.id}" style="display: flex; flex-direction: column; gap: 6px; margin-top: 4px;"><div class="ug-dua"><div class="kaca-btn kecil ${buka.nota === 'ada' ? 'aktif' : ''}" data-aksi="ukNotaPilih" data-n="ada">Ada nota kertas</div><div class="kaca-btn kecil ${buka.nota === 'tanpa' ? 'aktif' : ''}" data-aksi="ukNotaPilih" data-n="tanpa">Tanpa nota</div></div>
        ${buka.nota === 'tanpa' ? h`<input class="ketik-nama" type="text" placeholder="kenapa tanpa nota (wajib)" value="${buka.alasan || ''}" data-ketik="ukNotaKetik">` : ''}
        ${buka.nota === 'ada' ? h`<div class="tombol-baris rapat"><label class="kaca-btn kecil ${fotoTanda ? '' : 'aktif'}" for="fotoTandaKamera">${fotoTanda ? 'ganti foto' : 'foto nota'}${A.fotoWajib ? ' · WAJIB' : ' · boleh'}</label><label class="kaca-btn kecil" for="fotoTandaGaleri">dari galeri</label>${fotoTanda ? h`<span class="k2">foto siap ${FB.fbnKB(fotoTanda.byte)}</span>` : ''}</div>` : ''}
        <div class="kaca-btn kecil aktif emas" data-aksi="ukNotaSimpan" style="align-self: flex-start;">simpan tanda nota</div></div>` : ''}
      ${F ? h`<div data-k="nota-foto-${r.id}" style="display: flex; gap: 6px; flex-wrap: wrap; margin-top: 4px;">${F.muat === 'baca' ? h`<span class="k2">membaca foto…</span>` : F.muat === 'galat' ? h`<span class="k2 awas-teks">foto belum bisa dibaca: ${F.pesan}</span>` : F.daftar.length ? F.daftar.map((f) => h`<img src="${FB.fbnSrc(f)}" alt="Foto nota" style="max-width: 46%; border-radius: 8px;">`) : h`<span class="k2">foto tidak ditemukan di server</span>`}</div>` : ''}`;
  }
  function aturKasKecil(s) {
    const A = UG.aturKasKecil(); const a = s.aturKs;
    if (!a) return h`<div class="kaca-btn kecil" data-aksi="bukaAturKs" data-k="buka-atur-ks" style="align-self: flex-start;">Atur kas kecil · per catatan ${A.batasCatatan ? RP(A.batasCatatan) : 'mati'} · sehari ${A.batasHari ? RP(A.batasHari) : 'mati'} · nota mulai ${A.notaMin ? RP(A.notaMin) : 'mati'} · foto ${A.fotoWajib ? 'wajib' : 'tidak wajib'}${A.dariOwner ? '' : ' (bawaan)'} ›</div>`;
    const isian = (k, judul, ket) => h`<div><div class="label">${judul}</div><input class="ketik-nama" type="text" inputmode="numeric" placeholder="kosong / 0 = mati" value="${a[k]}" data-ketik="ksAturKetik" data-kolom="${k}"><div class="ket">${ket}</div></div>`;
    return h`<div class="kartu" data-k="atur-ks" style="gap: 10px;"><div class="label">Kas kecil · angka owner</div>
      <div class="ket">Kas kecil = uang keluar untuk toko & karyawan yang diambil dari LACI (catat sendiri atau titipan tablet). Lewat batas: boleh, tapi alasannya wajib. Dompet owner, brankas, rekening, tagihan bulanan & catatan otomatis tidak ikut.</div>
      ${isian('batasCatatan', 'Batas satu catatan', 'Lebih dari ini = alasan wajib.')}${isian('batasHari', 'Batas sehari', 'Jumlah kas kecil satu hari lebih dari ini = alasan wajib; sisanya tampil di Dasbor.')}${isian('notaMin', 'Wajib nota mulai', 'Catatan sebesar ini atau lebih wajib ditandai "ada nota" atau "tanpa nota + alasan".')}
      <div class="tombol-baris"><div class="kaca-btn ${a.fotoWajib ? 'aktif emas' : ''}" data-aksi="ksAturFoto" data-k="ks-foto-wajib">Foto nota: ${a.fotoWajib ? 'WAJIB (nota "ada" harus difoto)' : 'tidak wajib (boleh difoto)'}</div></div>
      <div class="ket">Foto diambil dari HP / Mac owner. Tablet belum bisa mengirim foto — titipan dari tablet ditandai "foto nota belum ada" sampai owner memfotonya di daftar Hari ini.</div>
      <div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAturKs">batal</div><div class="kaca-btn aktif emas" data-aksi="simpanAturKs">SIMPAN KAS KECIL</div></div></div>`;
  }
  function gambarKeluar(s, L) {
    const S = UG.ugIsiSekarang(); const B = UG.bukuKeluar(iso()); const H = UG.hitungKeluar(s.catat, kini()); const T = UG.tagihanBulan(iso()); const TT = UG.titipanKeluar(); const A = H.atur;
    const hero = h`<div class="kartu hero uk-hero" data-k="hero" style="gap: 2px;"><div class="label">Laci sekarang</div>
      <div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px;"><div class="ug-besar ${S.ada ? '' : 'kosong'}" ${S.ada ? mentah('data-gulir="' + Math.round(S.laci) + '"') : ''}>${S.ada ? RP(S.laci) : 'belum bisa dihitung'}</div><div class="ket" style="font-size: 11px; text-align: right;">${S.ada ? (B.keluarLaci ? 'keluar dari laci hari ini ' + RP(B.keluarLaci) : 'belum ada uang keluar hari ini') + ' · ' + S.teksTitik : 'titik kas belum disetel — Tutup hari malam ini menyetelnya'}</div></div>
      <div class="ket" style="font-size: 10.5px;">${H.priveTeks}</div>${(() => { const KH = UG.ksHari(iso()); return h`<div class="ket ${KH.lewat || KH.nNotaKurang ? 'awas-teks' : ''}" data-k="ks-hari" style="font-size: 10.5px;">${KH.teks}</div>`; })()}${S.ada && !S.cocok ? h`<div class="pita-info awas">Jumlah tempat uang tidak sama dengan kas mesin — laporkan.</div>` : ''}</div>`;
    const rutin = A.perluToko.filter((p) => p.biasa > 0).map((p) => Object.assign({ u: 'toko' }, p)).concat(A.perluKaryawan.filter((p) => p.biasa > 0).map((p) => Object.assign({ u: 'karyawan' }, p)));
    const cepat = h`<div class="kartu platina" data-k="cepat" style="gap: 6px; padding: 8px 10px;"><div class="label" style="font-size: 9.5px;">Yang rutin · sekali ketuk · dari laci · toko & karyawan${A.terukurToko ? ' · dari catatan yang paling sering' : ''}</div>
      <div class="ug-cepat">${rutin.map((p) => h`<div class="${p.u}" data-aksi="ukCepat" data-p="${p.nama}" data-biasa="${p.biasa}" data-u="${p.u}" data-k="cp-${p.u}-${p.nama}"><span style="font-size: 11px; font-weight: 600;">${p.nama}${p.u === 'karyawan' ? h`<span class="ug-cap karyawan">karyawan</span>` : ''}</span><span class="a">${RP(p.biasa)}</span></div>`)}${rutin.length ? '' : h`<div class="ket">Belum ada keperluan dengan nominal biasanya — isi di Atur.</div>`}</div></div>`;
    const daftarPerlu = UG.perluUntuk(A, s.catat.untuk);
    const isian = h`<div class="kartu" data-k="isian" style="gap: 8px;">
      <div class="ug-tiga" data-k="tujuan">${UG.TUJUAN_KELUAR.map(([id, nm]) => h`<div class="kaca-btn ${s.catat.untuk === id ? 'aktif' : ''}" data-aksi="ukUntuk" data-u="${id}" data-k="tj-${id}"><span>${nm}</span><small>${id === 'toko' ? 'operasional · bahan masak' : id === 'karyawan' ? 'kopi · rokok · makan warung' : 'milik owner'}</small></div>`)}</div>
      <div class="ug-deret" data-k="perlu-${s.catat.untuk}">${daftarPerlu.map((p) => h`<div class="seg ${s.catat.perlu === p.nama ? 'aktif' : ''}" data-aksi="ukPerlu" data-p="${p.nama}" data-biasa="${p.biasa}">${p.nama}</div>`)}</div>
      <div class="ug-lima" data-k="dari-keluar">${TEMPAT4.concat([['dompet', 'Dompet']]).map(([id, nm]) => h`<div class="kaca-btn ${s.catat.dari === id ? 'aktif' : ''}" data-aksi="ukDari" data-d="${id}" data-k="uk-${id}"><span>${nm}</span><small>${id === 'dompet' ? 'milik owner' : S.ada ? RP(S[id]).replace('Rp', '') : '—'}</small></div>`)}</div>
      <div class="ps-form dua"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="berapa rupiah" value="${s.catat.ketik}" data-ketik="ukKetik" data-kolom="ketik"><input class="ketik-nama" type="text" placeholder="catatan (boleh kosong)" value="${s.catat.catatan}" data-ketik="ukKetik" data-kolom="catatan"></div>
      ${H.n > 0 ? h`<div class="ug-arti ${H.arti.sel === 'luar' ? 'luar' : ''}"><b>${H.arti.judul}</b> — ${H.arti.a} · ${H.arti.b}${H.arti.c ? ' · ' + H.arti.c : ''}${H.takTerperiksa ? ' · ' + H.catatanCukup : ''}</div>` : ''}
      ${H.ks ? kartuKasKecil(s, H) : ''}
      ${s.paksa ? h`<div class="kartu ug-lembar" data-k="paksa" style="gap: 8px;"><div class="serif" style="font-size: 18px;">Lewat batas aman</div><div class="pita-info awas">${H.lewatTeks}</div>
        <div class="label">Kalau uangnya nanti dikembalikan</div><div class="kaca-btn aktif" data-aksi="ukJadiKasbon" style="min-height: 46px;">Catat sebagai kasbon owner</div><div class="ket" style="font-size: 11px;">${H.kasbonTeks}</div>
        <div class="label" style="margin-top: 4px;">Kalau memang diambil — pilih alasannya</div><div class="ug-deret">${A.alasan.map((a) => h`<div class="seg ${s.paksa.alasan === a ? 'aktif' : ''}" data-aksi="ukAlasan" data-a="${a}">${a}</div>`)}</div>
        <div class="ug-dua"><div class="kaca-btn" data-aksi="ukBatalPaksa">Batal</div><div class="kaca-btn ${s.paksa.alasan ? '' : 'mati'}" data-aksi="ukTetapPrive">Tetap ambil pribadi</div></div></div>`
      : h`<div class="utama ${H.tolak ? 'redup' : ''}" data-aksi="ukSimpan">${H.tolak || 'SIMPAN · ' + H.arti.judul + (H.n > 0 ? ' · ' + RP(H.n) : '')}</div>`}</div>`;
    const buku = h`<div class="kartu" data-k="buku" style="gap: 2px;">${urungPita(s.urung, 'ukUrung')}
      ${gambarTitipan(s, TT)}
      <div class="label">Hari ini · ${B.n} catatan${B.n ? ' · ' + RP(B.total) : ''}</div>
      ${B.rows.length ? B.rows.map((r) => h`<div class="ug-baris ${r.otomatis ? 'lunas' : ''}" data-k="bk-${r.id}"><div class="j">${r.jam}</div><div><div>${r.ket}<span class="ug-cap ${r.sel} ${r.untuk}">${r.cap}</span></div><div class="k2">${r.dari}${r.oleh ? ' · ' + r.oleh : ''}${r.alasan ? ' · alasan: ' + r.alasan : ''}</div>${barisNota(s, r)}</div><div class="n">−${RP(r.n)}</div></div>`) : h`<div class="ket" style="padding: 6px 0;">Belum ada uang keluar yang tercatat hari ini.</div>`}</div>`;
    const tagihan = h`<div class="kartu" data-k="tagihan" style="gap: 4px;"><div class="label">Tagihan bulanan · ${T.namaBulan}</div><div class="ket" style="font-size: 11px;">${T.nBelum ? T.nBelum + ' tagihan belum dibayar' + (T.perkiraan ? ' · biasanya ±' + RP(T.perkiraan) : '') : 'Semua tagihan bulan ini sudah dibayar'} · empat yang pertama dibagi rata per hari di laba (mesin lama); tambahan owner dicatat sebagai belanja harian hari itu</div>
      ${T.daftar.map((t) => h`<div class="ug-baris dua ${t.lunas ? 'lunas' : ''}" data-k="tg-${t.kunci}"><div><div>${t.nama}${t.jenis === 'tambahan' ? h`<span class="ug-cap">tambahan</span>` : ''}</div><div class="k2">${t.lunas ? 'dibayar ' + tanggalPendek(t.tanggal) + (t.dari ? ' dari ' + UG.ugNamaTempat(t.dari).toLowerCase() : '') : t.tercatatTanpaTanggal ? 'tercatat ' + RP(t.n) + ' tapi tanpa tanggal bayar (sistem lama)' : 'belum dibayar bulan ini' + (t.biasa ? ' · biasanya ' + RP(t.biasa) : ' · belum ada nominal biasanya')}</div></div>
        <div>${t.lunas ? h`<div class="n">${RP(t.n)}</div>` : h`<div class="kaca-btn kecil ${s.bayarT && s.bayarT.kunci === t.kunci ? 'aktif' : ''}" data-aksi="ukBayarT" data-kunci="${t.kunci}" data-biasa="${t.biasa}">bayar</div>`}</div></div>
        ${s.bayarT && s.bayarT.kunci === t.kunci ? h`<div class="kartu ug-lembar" data-k="bayar-t" style="gap: 6px;"><div class="ps-form dua"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="${t.biasa ? 'biasanya ' + RP(t.biasa) : 'berapa rupiah'}" value="${s.bayarT.ketik}" data-ketik="ukBayarTKetik"><div class="ug-tiga">${TEMPAT3.map(([id, nm]) => h`<div class="kaca-btn ${s.bayarT.dari === id ? 'aktif' : ''}" data-aksi="ukBayarTDari" data-d="${id}">${nm}</div>`)}</div></div><div class="utama" data-aksi="ukBayarTSimpan">BAYAR ${t.nama}${s.bayarT.ketik ? ' · ' + RP(UG.ugAngka(s.bayarT.ketik)) : t.biasa ? ' · ' + RP(t.biasa) : ''}</div></div>` : ''}`)}</div>`;
    const atur = s.aturK ? h`<div class="kartu" data-k="atur-k" style="gap: 10px;"><div class="label">Aturan uang keluar · angka owner</div>
        <div class="ket">Tiga tujuan: <b>toko</b> = operasional (kantong, listrik, bahan mentah untuk memasak makan karyawan, perbaikan) · <b>karyawan</b> = yang dinikmati karyawan di luar upah (kopi, rokok, makanan jadi dari warung) · <b>pribadi</b> = milik owner. Keduanya yang pertama tetap biaya toko di laba; bedanya cuma pemilahan di kartu "Laba kotor → ke mana". Tombol "→" memindahkan keperluan ke tujuan lain.</div>
        ${daftarAtur('Keperluan toko (nominal biasanya = tombol sekali ketuk; kosong = ditanya)', s.aturK.perluToko, 'ukAturKetik', 'ukAturTambah', 'ukAturLepas', 'perluToko', 'biasa', 'mis. Parkir, Es batu', [['perluKaryawan', 'karyawan'], ['perluPribadi', 'pribadi']])}
        ${daftarAtur('Keperluan karyawan (di luar upah)', s.aturK.perluKaryawan, 'ukAturKetik', 'ukAturTambah', 'ukAturLepas', 'perluKaryawan', 'biasa', 'mis. Kopi, Rokok, Makan dari warung', [['perluToko', 'toko'], ['perluPribadi', 'pribadi']])}
        ${daftarAtur('Keperluan pribadi', s.aturK.perluPribadi, 'ukAturKetik', 'ukAturTambah', 'ukAturLepas', 'perluPribadi', 'biasa', 'mis. Belanja dapur', [['perluToko', 'toko'], ['perluKaryawan', 'karyawan']])}
        ${daftarAtur('Tagihan bulanan tambahan (di luar listrik · akses · keamanan · internet)', s.aturK.bulanan, 'ukAturKetik', 'ukAturTambah', 'ukAturLepas', 'bulanan', 'biasa', 'mis. Air PDAM, Sewa')}
        <div><div class="label">Batas aman ambil pribadi sebulan</div><input class="ketik-nama" type="text" inputmode="numeric" placeholder="kosong = ikut laba bersih bulan ini sampai hari ini" value="${s.aturK.aman}" data-ketik="ukAturKetik" data-kolom="aman"><div class="ket">Kosong = batasnya laba bersih bulan ini sampai hari ini (mesin laba). Lewat dari batas, layar menawarkan kasbon owner atau minta alasan.</div></div>
        ${daftarAtur('Alasan lewat batas', s.aturK.alasan, 'ukAturKetik', 'ukAturTambah', 'ukAturLepas', 'alasan', '', 'alasan')}
        <div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAturK">batal</div><div class="kaca-btn aktif emas" data-aksi="simpanAturK">SIMPAN ATURAN</div></div></div>`
      : h`<div class="kaca-btn kecil" data-aksi="bukaAturK" style="align-self: flex-start;">Atur keperluan, tagihan & batas aman · ${A.dariOwner ? 'diatur owner' : 'bawaan terukur'} ›</div>`;
    const atur2 = h`${atur}${aturKasKecil(s)}`;
    const kaki = h`<div class="ug-kaki">Empat arti uang keluar ditulis sebelum disimpan: biaya toko · toko berutang ke owner · ambil pribadi (laba tidak berubah) · bukan urusan toko (tidak ditulis). Tiga tujuan (toko · karyawan · pribadi) cuma memilah: "untuk karyawan" tetap biaya toko di laba. Dokumen = buku pengeluaran harian sistem lama + kolom "dari" & "untuk"; kasbon owner memakai buku kasbon a.n. Owner.</div>`;
    if (L === 'hp') return h`<section data-k="k1">${hero}<div class="ug-tab" data-k="tabk">${UG.TAB_KELUAR.map(([id, nm]) => h`<div class="seg ${s.tabK === id ? 'aktif' : ''}" data-aksi="tabK" data-t="${id}">${nm}${id === 'hari' && B.n ? ' · ' + B.n : id === 'tagihan' && T.nBelum ? ' · ' + T.nBelum : ''}</div>`)}</div>
      ${s.tabK === 'hari' ? h`${kantongRingkas(S)}${buku}${cepat}` : s.tabK === 'catat' ? h`${cepat}${isian}${urungPita(s.urung, 'ukUrung')}` : tagihan}${atur2}${kaki}${inputFotoNota}</section>`;
    if (L === 'tablet') return h`<section data-k="k1"><div class="ug-grid tablet"><div class="ug-kolom">${hero}${kantongRingkas(S)}${buku}${tagihan}${kaki}</div><div class="ug-kolom">${cepat}${isian}${atur2}</div></div>${inputFotoNota}</section>`;
    return h`<section data-k="k1"><div class="ug-grid mac"><div class="ug-kolom">${hero}${kantongRingkas(S)}${cepat}${isian}</div><div class="ug-kolom">${buku}${kaki}</div><div class="ug-kolom">${tagihan}${atur2}</div></div>${inputFotoNota}</section>`;
  }

  // ---------- K2 · ORANG & UPAH (Buku Upah)
  function gambarUpah(s, L) {
    const semua = UP.semuaUpah(kini()); const A = UP.aturUpah(); const nama = semua.some((o) => o.nama === s.orangU) ? s.orangU : (semua[0] ? semua[0].nama : ''); const H = nama ? UP.hitungUpah(nama, kini(), s.potongU, s.bonusU) : null; const BU = nama ? UP.bukuUpah(nama, kini()) : { rows: [], jalan: 0 }; const KAL = nama ? UP.kalenderUpah(nama, kini(), L === 'hp' ? 7 : 14) : []; const S = UG.ugIsiSekarang();
    const KR = UP.daftarKaryawan(kini());
    const tab = h`<div class="jalur rapat" data-k="orang">${semua.map((o) => h`<div class="seg ${o.nama === nama ? 'aktif' : ''}" data-aksi="upOrang" data-nama="${o.nama}" data-k="or-${o.nama}">${o.nama.split(' ')[0]}${o.kosongLama ? ' · ' + o.kosongLama + '?' : ''}</div>`)}<div class="seg ${s.lembarU === 'karyawan' ? 'aktif' : ''}" data-aksi="upKaryawanBuka" data-k="or-hr" title="Karyawan: tambah, berhenti, tanggal masuk">＋ Karyawan${KR.berhenti.length ? ' · ' + KR.berhenti.length + ' berhenti' : ''}</div></div>`;
    const hero = H ? h`<div class="kartu hero or-hero" data-k="hero" style="gap: 4px;"><div class="or-atas"><div><div class="or-nama">${H.nama}</div><div class="or-peran">${H.rentang} · ${H.mulaiTeks}</div></div><div style="text-align: right;"><div class="label" style="font-size: 9px;">Kalau ${H.nama.split(' ')[0]} pulang hari ini</div><div class="ug-besar" style="font-size: 24px;" data-gulir="${H.bawaPulang}">${RP(H.bawaPulang)}</div></div></div>
      <div class="ket" style="font-size: 11.5px;">${H.hariTeks} · upah ${RP(H.upah)}${H.sisaKasbon > 0 ? ' · kasbon ' + RP(H.sisaKasbon) : ''} · ${H.tarifTeks}${H.tarifBeragam ? ' · tarif berganti di tengah rentang (dirinci di panel bayar)' : ''}${H.peran ? ' · ' + H.peran : ''}${H.masuk ? ' · kerja sejak ' + tanggalPendek(H.masuk) : ''}</div>
      ${H.sumberMulai === 'lama' && H.nHari > 0 ? h`<div class="ket" style="font-size: 11px;">Hari sesudah gaji terakhir dibayar di sistem lama TERBUKA untuk diisi — ketuk tanggalnya di kalender.</div>` : ''}
      ${H.kosongLama > 0 ? h`<div class="pita-info awas">${H.kosongLama} hari belum diisi — ini BUKAN "tidak masuk". Isi dulu sebelum upah dibayar.</div>` : ''}${H.belumLama ? h`<div class="pita-info">Gaji bulan ${H.belumLama.bulan} (${H.belumLama.hari} hari, ${RP(H.belumLama.gaji)}) tercatat di buku bulanan lama tanpa tanggal bayar. Sistem baru tidak mengubah baris lama itu (belum ada tombol memberi tanggal bayarnya) — kalau gajinya sudah diberikan, jangan bayar lagi hari-hari bulan itu di sini.</div>` : ''}${H.potongLama > 0 ? h`<div class="pita-info awas">Catatan lama: potongan kasbon ${RP(H.potongLama)} belum tertutup gaji tercatat.</div>` : ''}</div>` : h`<div class="pita-info">Belum ada karyawan — tambahkan di Atur.</div>`;
    const kal = nama ? h`<div class="kartu" data-k="kal" style="gap: 4px; padding: 8px 12px;"><div class="label" style="font-size: 9.5px;">${KAL.length} hari terakhir · ketuk: penuh → setengah → tidak masuk → kosong</div>
      <div class="or-kal">${KAL.map((k) => h`<div class="kl ${k.kelas} ${k.ini ? 'ini' : ''}" data-k="kl-${k.iso}" data-aksi="upHari" data-nama="${nama}" data-iso="${k.iso}" data-nilai="${k.nilai === null ? '' : k.nilai}"><span class="hr">${k.hari}</span><span>${k.tgl}</span><small>${k.k}</small></div>`)}</div>
      <div class="ug-tiga" style="margin-top: 4px;">${UP.NILAI_HARI.map(([v, nm]) => h`<div class="kaca-btn kecil ${(UP.hariKerja(nama)[iso()]) === v ? 'aktif' : ''}" data-aksi="upHariSet" data-nama="${nama}" data-iso="${iso()}" data-nilai="${v}">Hari ini: ${nm}</div>`)}</div></div>` : '';
    const buku = h`<div class="kartu" data-k="buku" style="gap: 2px;"><div class="label">Buku upah · sejak terakhir dibayar</div>
      ${BU.rows.length ? BU.rows.map((r, i) => h`<div class="or-baris ${r.jenis === 'kosong' ? 'kosong' : ''}" data-k="bu-${i}"><div><div>${r.ket}</div><div class="k2">${r.tgl}</div></div><div><div class="n">${r.n === null ? '?' : (r.n > 0 ? '+' : '') + RP(r.n)}</div><div class="s">jadi ${RP(r.s)}</div></div></div>`) : h`<div class="ket" style="padding: 6px 0;">Tidak ada hari yang belum dibayar.</div>`}</div>`;
    const riw = UP.riwayatUpah(nama, 8); const riwayat = riw.length ? h`<div class="kartu platina" data-k="riwayat" style="gap: 2px;"><div class="label">Yang sudah dibayar</div>${riw.map((r) => h`<div class="or-baris" data-k="rw-${r.id}" ${r.teks ? mentah('data-aksi="upSlip" data-id="' + r.id + '" style="cursor: pointer;"') : ''}><div><div>${r.nama}${r.jenis === 'lamaBelum' ? h`<span class="ug-cap awas">belum dibayar</span>` : ''}</div><div class="k2">${r.ket}</div></div><div class="n">${RP(r.n)}</div></div>`)}</div>` : '';
    const panel = H ? h`<div class="kartu platina" data-k="panel" style="gap: 8px;"><div class="label">Bayar upah ${H.nama}</div><div class="ket" style="font-size: 11px;">${H.rentang} · dibayar dari laci (${S.ada ? RP(S.laci) : 'isi laci belum bisa dihitung'})</div>
      <div>${H.rincianTarif.filter((r) => r.penuh || r.setengah).reduce((acc, r) => acc.concat([[(H.tarifBeragam ? tanggalPendek(r.mulai) + ' – ' + tanggalPendek(r.sampai) + ' · ' : '') + r.penuh + ' hari penuh × ' + RP(r.tarifHari) + (r.satuan !== 'hari' ? ' (' + RP(r.tarif) + (r.satuan === 'minggu' ? ' seminggu' : ' sebulan') + ' ÷ ' + r.pembagi + ')' : ''), r.penuh * r.tarifHari, '']]).concat(r.setengah ? [[r.setengah + ' setengah hari × ' + RP(r.upah - r.penuh * r.tarifHari > 0 ? Math.round((r.upah - r.penuh * r.tarifHari) / r.setengah) : 0), r.upah - r.penuh * r.tarifHari, '']] : []), []).concat([['Upah', H.upah, '']]).concat(H.bonus ? [['Bonus' + (H.alasanBonus ? ' · ' + H.alasanBonus : ''), H.bonus, '']] : []).concat([['Potong kasbon (sisa kasbon ' + RP(H.sisaKasbon) + ')', -H.potong, ''], ['DITERIMA', H.diterima, 'jumlah']]).map((b, i) => h`<div class="or-baris ${b[2]}" data-k="pb-${i}"><div>${b[0]}</div><div class="n">${RP(b[1])}</div></div>`)}</div>
      <div class="ug-deret">${UP.PILIHAN_POTONG.map(([id, nm]) => h`<div class="seg ${s.potongU === id ? 'aktif' : ''}" data-aksi="upPotong" data-p="${id}">${nm}</div>`)}</div>
      <div data-k="bonus-isian"><div class="label" style="font-size: 9px;">Bonus (boleh kosong) · rajin, lembur, hari raya — ikut DITERIMA & biaya gaji</div><div class="tombol-baris rapat" style="align-items: center;"><input class="ketik-nama sempit" id="upBonus" type="text" inputmode="numeric" placeholder="Rp bonus" value="${s.bonusU.ketik}" data-ketik="upBonusKetik" style="max-width: 150px;">${UP.ALASAN_BONUS.map((a) => h`<div class="seg ${s.bonusU.alasan === a ? 'aktif' : ''}" data-aksi="upBonusAlasan" data-a="${a}">${a}</div>`)}</div></div>
      <div class="ug-arti"><b>Bayar upah</b> — laci berkurang ${RP(H.diterima)} · kasbon berkurang ${RP(H.potong)} · laba: upah penuh ${RP(H.upah)}${H.bonus ? ' + bonus ' + RP(H.bonus) : ''} dibagi rata per hari bulannya (mesin lama)</div>
      ${(function () { const r = UP.susunBayarUpah(nama, s.potongU, waktu(), s.bonusU); const adaBonus = H.bonus > 0; if (r.tolak && adaBonus && /Tidak ada hari yang belum dibayar|Belum ada hari kerja/.test(r.tolak)) { const rb = UP.susunBonus(nama, s.bonusU, waktu()); return h`<div class="utama ${rb.tolak ? 'redup' : ''}" data-aksi="upBayar">${rb.tolak || 'BERI BONUS ' + RP(H.bonus) + ' · tanpa hari kerja · buat slip'}</div>`; }
        return h`<div class="utama ${r.tolak ? 'redup' : ''}" data-aksi="upBayar">${r.tolak || 'BAYAR ' + RP(H.diterima) + (H.bonus ? ' (termasuk bonus ' + RP(H.bonus) + ')' : '') + ' · buat slip'}</div>`; })()}
      <div class="kaca-btn" data-aksi="upLembar" data-l="kasbon">Catat kasbon ${H.nama.split(' ')[0]}</div></div>` : '';
    const kr = s.lembarU === 'karyawan' && s.karyawanDraf ? h`<div class="kartu ug-lembar" data-k="lembar-karyawan" style="gap: 10px;"><div class="kepala-lembar"><div><div class="serif" style="font-size: 18px;">Karyawan</div><div class="ket">${KR.aktif.length} aktif${KR.berhenti.length ? ' · ' + KR.berhenti.length + ' berhenti' : ''} · ${KR.dariOwner ? 'diatur owner' : 'dibaca dari catatan gaji & kasbon — simpan sekali supaya jadi daftar owner'}</div></div><div class="kaca-btn" data-aksi="upKaryawanBuka">tutup</div></div>
        ${s.karyawanDraf.map((o, i) => { const B = KR.baris.find((b) => UP.orangUpah(b.nama).nama === o.nama) || null; return h`<div class="kartu ${o.status === 'berhenti' ? 'platina' : ''}" data-k="kr-${i}" style="gap: 8px; padding: 12px 14px;">
          <div class="or-atas"><div style="font-weight: 700;">${o.nama || 'karyawan baru'}${B ? h`<span class="k2" style="font-weight: 400;"> · ${B.ket}</span>` : ''}</div>
            <div class="jalur rapat">${UP.STATUS_KARYAWAN.map(([v, nm]) => h`<div class="seg ${o.status === v ? 'aktif' : ''}" data-aksi="upKrStatus" data-i="${i}" data-status="${v}">${nm}</div>`)}</div></div>
          ${B && B.awas ? h`<div class="pita-info awas">${o.nama} berhenti tapi masih punya ${B.upahBelum > 0 ? 'upah ' + RP(B.upahBelum) + ' yang belum dibayar' : ''}${B.upahBelum > 0 && B.kasbon > 0 ? ' dan ' : ''}${B.kasbon > 0 ? 'kasbon ' + RP(B.kasbon) : ''} — bereskan lewat panel bayar / kasbon (pilih namanya di atas selagi masih aktif, atau aktifkan lagi sebentar).</div>` : ''}
          <div class="ug-grid tablet" style="gap: 8px;">${UP.KOLOM_KARYAWAN.map(([kol, judul, tipe]) => h`<div data-k="kk-${i}-${kol}"><div class="label" style="font-size: 9px;">${judul}</div><input class="ketik-nama" type="${tipe}" value="${o[kol] || ''}" data-ketik="upKrKetik" data-i="${i}" data-kolom="${kol}" ${tipe === 'date' ? mentah('max="' + iso() + '"') : ''}></div>`)}
            ${o.status === 'berhenti' ? h`<div data-k="kk-${i}-berhenti"><div class="label" style="font-size: 9px;">Tanggal berhenti</div><input class="ketik-nama" type="date" value="${o.berhenti || ''}" data-ketik="upKrKetik" data-i="${i}" data-kolom="berhenti" max="${iso()}"></div>` : ''}</div>
          <div data-k="kk-${i}-upah" style="display: flex; flex-direction: column; gap: 6px;"><div class="label" style="font-size: 9px;">Upah ${o.nama || 'karyawan ini'} · ${B ? 'sekarang ' + B.upahKini.teks : 'belum ada'}${(o.upah || []).length ? '' : ' · ikut upah bawaan bersama (Atur)'}</div>
            ${(o.upah || []).map((u, j) => h`<div class="ug-baris dua" data-k="kk-${i}-upah-${j}" style="gap: 6px;"><div style="display: flex; flex-wrap: wrap; gap: 6px; align-items: center;"><input class="ketik-nama" type="date" value="${u.mulai || ''}" data-ketik="upKrUpahKetik" data-i="${i}" data-j="${j}" data-kolom="mulai" title="mulai berlaku" style="max-width: 150px;"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="Rp" value="${u.tarif === undefined || u.tarif === null ? '' : u.tarif}" data-ketik="upKrUpahKetik" data-i="${i}" data-j="${j}" data-kolom="tarif" style="max-width: 130px;"><div class="jalur rapat">${UP.SATUAN_UPAH.map(([v, nm]) => h`<div class="seg ${(u.satuan || 'hari') === v ? 'aktif' : ''}" data-aksi="upKrUpahSatuan" data-i="${i}" data-j="${j}" data-satuan="${v}">${nm}</div>`)}</div></div><div class="kaca-btn kecil putus" data-aksi="upKrUpahLepas" data-i="${i}" data-j="${j}">hapus</div></div>`)}
            <div class="kaca-btn kecil" data-aksi="upKrUpahTambah" data-i="${i}" style="align-self: flex-start;">＋ upah baru · mulai berlaku hari ini (tanggalnya boleh diubah)</div>
            <div class="ket" style="font-size: 10.5px;">Berlaku untuk hari kerja sejak tanggal mulainya; slip yang sudah dibayar tidak berubah. Mingguan ÷ 7, bulanan ÷ jumlah hari bulan itu, dibulatkan ke rupiah — hari tidak masuk tidak dibayar.</div></div>
          ${B ? h`<div class="k2">${B.hariBulanIni} hari kerja bulan ini · pernah dibayar ${RP(B.dibayar)} · ${B.mulaiTeks}</div>` : ''}
          ${!B || (!(B.upahBelum > 0) && !(B.kasbon > 0)) ? h`<div class="ket tautan" data-aksi="upKrLepas" data-i="${i}" style="align-self: flex-start;">hapus dari daftar</div>` : ''}</div>`; })}
        <div class="tombol-baris"><div class="kaca-btn" data-aksi="upKrTambah">＋ karyawan baru</div><div class="kaca-btn aktif emas" data-aksi="upKrSimpan">SIMPAN KARYAWAN</div></div>
        <div class="ket" style="font-size: 11px;">Berhenti = upahnya tidak dihitung lagi sesudah tanggal itu; nama & riwayatnya tetap ada (slip, kasbon, buku gaji lama). "Hitung upah sejak" dipakai kalau tanggal otomatis (gaji terakhir dibayar) tidak cocok dengan kenyataan. Tidak ada kolom PIN/sandi di sini.</div></div>` : '';
    const lembar = s.lembarU === 'karyawan' ? kr : s.lembarU === 'kasbon' && H ? (function () { const KK = s.kasbonK || { ketik: '', alasan: '' };   /* penjaga: isian kasbon yang kosong total tidak menjatuhkan layar */ const HK = UP.hitungKasbonKaryawan(nama, KK.ketik, KK.alasan, KK.dari); return h`<div class="kartu ug-lembar" data-k="lembar-kasbon" style="gap: 8px;"><div class="kepala-lembar"><div class="serif" style="font-size: 18px;">Kasbon ${H.nama}</div><div class="kaca-btn" data-aksi="upLembar" data-l="kasbon">tutup</div></div>
        <input class="ketik-nama" type="text" inputmode="numeric" placeholder="berapa rupiah" value="${KK.ketik}" data-ketik="upKasbonKetik" data-kolom="ketik"><div class="ug-deret">${A.alasan.map((a) => h`<div class="seg ${KK.alasan === a ? 'aktif' : ''}" data-aksi="upKasbonAlasan" data-a="${a}">${a}</div>`)}</div>
        <div class="ug-dua" data-k="kasbon-dari">${UP.DARI_KASBON.map(([id, nm]) => h`<div class="kaca-btn ${(KK.dari || 'laci') === id ? 'aktif' : ''}" data-aksi="upKasbonDari" data-d="${id}" data-k="kd-${id}"><span>dari ${nm.toLowerCase()}</span><small>${HK.S && HK.S.ada ? RP(HK.S[id]).replace('Rp', '') : '—'}</small></div>`)}</div>
        ${HK.n > 0 ? h`<div class="ug-arti"><b>Kasbon karyawan</b> — ${HK.arti}</div>` : ''}<div class="utama ${HK.tolak ? 'redup' : ''}" data-aksi="upKasbonSimpan">${HK.tolak || 'SIMPAN · kasbon ' + RP(HK.n)}</div></div>`; })()
      : s.lembarU === 'slip' ? h`<div class="kartu ug-lembar" data-k="lembar-slip" style="gap: 8px;"><div class="kepala-lembar"><div class="serif" style="font-size: 18px;">Slip upah</div><div class="kaca-btn" data-aksi="upLembar" data-l="slip">tutup</div></div><div class="ug-slip">${s.slipTeks}</div><div class="ug-dua"><div class="kaca-btn" data-aksi="upSlipCetak">Cetak</div><div class="kaca-btn aktif" data-aksi="upSlipWa">Kirim WA</div></div></div>` : '';
    const atur = s.aturU ? h`<div class="kartu" data-k="atur-u" style="gap: 10px;"><div class="label">Aturan upah · angka owner</div><div><div class="label">Upah sehari BAWAAN — dipakai untuk orang yang belum punya upah sendiri (setengah hari = separuhnya; berlaku untuk hari yang BELUM dibayar)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${s.aturU.tarif}" data-ketik="upAturKetik" data-kolom="tarif"></div>
        <div class="kaca-btn kecil" data-aksi="upKaryawanBuka" style="align-self: flex-start;">Upah per orang (harian · mingguan · bulanan, bertanggal berlaku) & daftar karyawan ada di lembar Karyawan ›</div>${daftarAtur('Alasan kasbon', s.aturU.alasan, 'upAturKetik', 'upAturTambah', 'upAturLepas', 'alasan', '', 'mis. Bayar sekolah anak')}
        <div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAturU">batal</div><div class="kaca-btn aktif emas" data-aksi="simpanAturU">SIMPAN ATURAN</div></div></div>`
      : h`<div class="kaca-btn kecil" data-aksi="bukaAturU" style="align-self: flex-start;">Atur upah sehari & alasan kasbon · ${A.dariOwner ? 'diatur owner' : 'bawaan'} ›</div>`;
    // owner 28 Nov 2026 (rules v27): ABSEN JAGA 7 hari dari PIN tablet — bahan mengisi kalender upah, tidak mengubah apa pun
    const AJ = nama ? JG.jgRekapOrang(nama, iso(), 7) : null;
    const absen = AJ ? h`<div class="kartu" data-k="absen" style="gap: 2px;"><div class="label">Absen jaga · 7 hari · dari PIN tablet</div>
      ${AJ.hari.map((x) => h`<div class="or-baris ${x.ada ? '' : 'kosong'}" data-k="aj-${x.tanggal}"><div><div>${tanggalPendek(x.tanggal)}</div><div class="k2">${x.teks}</div></div></div>`)}
      <div class="ket" style="font-size: 10.5px;">${AJ.nJaga} dari ${AJ.nHari} hari ada PIN atas nama ini. "Sampai" = jam orang berikutnya masuk; jaga terakhir hari itu tertulis "tutup" (tablet tidak mencatat jam pulang). Tanpa PIN ≠ tidak masuk — hanya bahan mengisi kalender di atas.</div></div>` : '';
    const kaki = h`<div class="ug-kaki">Upah dihitung sejak terakhir dibayar. Bayar = baris gaji di buku biaya bulanan sistem lama (dibagi rata per hari di laba, uang keluar di tanggal bayar) + potongan kasbon + slip. Bonus (rajin/lembur/hari raya) ikut baris gaji & slip; bonus tanpa hari kerja = baris gaji hari 0. Rokok & makan karyawan dicatat di Uang keluar.</div>`;
    if (L === 'hp') return h`<section data-k="k2">${tab}${lembar}${hero}${kal}${absen}${buku}${panel}${riwayat}${atur}${kaki}</section>`;
    if (L === 'tablet') return h`<section data-k="k2">${tab}${lembar}<div class="ug-grid tablet"><div class="ug-kolom">${hero}${kal}${absen}${buku}${kaki}</div><div class="ug-kolom">${panel}${riwayat}${atur}</div></div></section>`;
    return h`<section data-k="k2">${tab}${lembar}<div class="ug-grid mac"><div class="ug-kolom">${hero}${kal}${absen}${riwayat}</div><div class="ug-kolom">${buku}${kaki}</div><div class="ug-kolom">${panel}${atur}</div></div></section>`;
  }

  // ---------- K3 · OWNER & TOKO (Timbangan)
  function gambarOwner(s, L) {
    const P = OT.posisiOwner(kini()); const H = s.aksiO ? OT.hitungOwner(s.aksiO, kini()) : null; const BO = OT.bukuOwner(30);
    const hero = h`<div class="kartu hero ow-hero" data-k="hero" style="gap: 2px;"><div class="label">Modal owner di toko</div><div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px;"><div class="ug-besar" data-gulir="${P.modal}">${RP(P.modal)}</div><div style="display: flex; gap: 6px;"><div class="kaca-btn kecil" data-aksi="otBuka" data-jenis="tarik">Tarik</div><div class="kaca-btn kecil aktif" data-aksi="otBuka" data-jenis="setor">Setor</div></div></div><div class="ket" style="font-size: 10.5px;">tidak ditagih balik · bukan untung, bukan utang · pinjaman owner tidak dihitung modal</div></div>`;
    const timbang = h`<div class="kartu" data-k="timbang" style="gap: 8px;"><div class="label">Siapa berutang ke siapa</div>
      <div class="ow-timbang" style="height: ${L === 'hp' ? 110 : 160}px;"><div class="ow-sisi" style="justify-content: flex-end; height: 100%;"><div class="ow-batang" style="height: ${P.tinggiKiri}%;"></div></div><div class="ow-sisi" style="justify-content: flex-end; height: 100%;"><div class="ow-batang kanan" style="height: ${P.tinggiKanan}%;"></div></div></div><div class="ow-palang"></div>
      <div class="ow-timbang" style="align-items: start;"><div class="ow-sisi"><div class="label" style="font-size: 9.5px;">Toko berutang ke owner</div><div class="ow-angka" data-gulir="${P.utangToko}">${RP(P.utangToko)}</div>${P.tekorUtang ? h`<div class="ket awas-teks">kelebihan bayar ${RP(P.tekorUtang)}</div>` : ''}<div class="kaca-btn aktif" data-aksi="otBuka" data-jenis="pinjam">Owner meminjamkan</div><div class="kaca-btn ${P.utangToko > 0 ? '' : 'mati'}" data-aksi="otBuka" data-jenis="bayarPinjam">Toko mengembalikan</div></div>
        <div class="ow-sisi"><div class="label" style="font-size: 9.5px;">Owner berutang ke toko</div><div class="ow-angka" data-gulir="${P.kasbonOwner}">${RP(P.kasbonOwner)}</div><div class="kaca-btn aktif" data-aksi="otBuka" data-jenis="kasbon">Kasbon owner</div><div class="kaca-btn ${P.kasbonOwner > 0 ? '' : 'mati'}" data-aksi="otBuka" data-jenis="kembaliKasbon">Owner mengembalikan</div></div></div>
      <div class="pita-info">${P.bersihTeks}</div><div class="ug-dua"><div class="kaca-btn ${P.bisaSalingLunas ? '' : 'mati'}" data-aksi="otBuka" data-jenis="salingLunas">Saling lunaskan</div><div class="kaca-btn ${P.kasbonOwner > 0 ? '' : 'mati'}" data-aksi="otBuka" data-jenis="alihPrive">Kasbon → ambil pribadi</div></div></div>`;
    const lembar = H ? h`<div class="kartu ug-lembar" data-k="lembar-o" style="gap: 8px;"><div class="kepala-lembar"><div class="serif" style="font-size: 18px;">${H.J.judul}</div><div class="kaca-btn" data-aksi="otTutup">tutup</div></div>
      <div style="display: flex; gap: 6px; align-items: center;"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="berapa rupiah" value="${s.aksiO.ketik}" data-ketik="otKetik" style="flex: 1;">${isFinite(H.batas) ? h`<div class="kaca-btn kecil" data-aksi="otIsiBatas">semuanya · ${RP(H.batas)}</div>` : ''}</div>
      ${H.J.ket.length ? h`<div class="ug-deret">${H.J.ket.map((k) => h`<div class="seg ${s.aksiO.ket === k ? 'aktif' : ''}" data-aksi="otKet" data-k="${k}">${k}</div>`)}</div>` : ''}
      ${H.J.arah !== 0 ? h`<div class="ug-tiga">${TEMPAT3.map(([id, nm]) => h`<div class="kaca-btn ${s.aksiO.tempat === id ? 'aktif' : ''}" data-aksi="otTempat" data-t="${id}"><span>${nm}</span><small>${P.S.ada ? RP(P.S[id]).replace('Rp', '') : '—'}</small></div>`)}</div>` : ''}
      ${H.n > 0 && !H.tolak ? h`<div class="ug-arti"><b>${H.J.kata}</b> — ${H.arti.join(' · ')}${H.takTerperiksa ? ' · isi tempat uang belum bisa dihitung, tidak diperiksa' : ''}</div>` : ''}
      <div class="utama ${H.tolak ? 'redup' : ''}" data-aksi="otSimpan">${H.label}</div></div>` : s.bukti ? h`<div class="kartu ug-lembar" data-k="bukti" style="gap: 8px;"><div class="kepala-lembar"><div class="serif" style="font-size: 18px;">Tercatat — ini buktinya</div><div class="kaca-btn" data-aksi="otTutup">tutup</div></div>${urungPita(s.urungO, 'otUrung')}<div class="ug-slip">${s.bukti}</div><div class="ug-dua"><div class="kaca-btn" data-aksi="otBuktiCetak">Cetak</div><div class="kaca-btn aktif" data-aksi="otBuktiWa">Kirim WA</div></div></div>` : '';
    const buku = h`<div class="kartu platina" data-k="buku" style="gap: 2px;"><div class="ket" style="font-size: 11px;">Ambil pribadi bulan ini ${RP(P.prive)} — dicatat di Uang keluar${P.priveRinci.alih ? ' (termasuk ' + RP(P.priveRinci.alih) + ' dari kasbon yang dialihkan)' : ''}</div>${kantongRingkas(P.S)}<div class="label" style="margin-top: 4px;">Buku owner · ${BO.length} catatan terakhir</div>
      ${BO.map((r) => h`<div class="ug-baris" data-k="bo-${r.id}" style="grid-template-columns: 52px minmax(0, 1fr) auto;"><div class="j">${tanggalPendek(r.tanggal).slice(0, 6)}</div><div><div>${r.judul}</div><div class="k2">${r.ket}</div><div class="k2" style="font-size: 9.5px;">${r.s}</div></div><div class="n">${r.arah === 1 ? '+' : r.arah === -1 ? '−' : ''}${RP(r.n)}</div></div>`)}</div>`;
    const kaki = h`<div class="ug-kaki">Empat hubungan uang owner-toko dijaga terpisah. Setor/tarik = modalOwner; pinjaman owner = uang masuk (modalOwner bertanda pinjaman, tidak dihitung modal) + utang toko ke owner; kasbon owner = buku kasbon a.n. Owner; "kasbon → ambil pribadi" & "saling lunaskan" tidak menggerakkan uang.</div>`;
    if (L === 'hp') return h`<section data-k="k3">${lembar}${hero}${timbang}${buku}${kaki}</section>`;
    if (L === 'tablet') return h`<section data-k="k3">${lembar}<div class="ug-grid tablet"><div class="ug-kolom">${hero}${timbang}${kaki}</div><div class="ug-kolom">${buku}</div></div></section>`;
    return h`<section data-k="k3">${lembar}<div class="ug-grid mac"><div class="ug-kolom">${hero}${kaki}</div><div class="ug-kolom">${timbang}</div><div class="ug-kolom">${buku}</div></div></section>`;
  }

  // ---------- K4 · PINDAH UANG (Tiga Tempat Uang bergambar)
  // ---- owner 26 Nov 2026: REKENING (cocok rekening usaha) — bulan tampil, berkas mutasi terbaca (diingat per isi + bentuk), draf cocok saldo
  const crAwalBulan = (b) => b + '-01';
  const crBulanTampil = () => { const s = st(); const ini = iso().slice(0, 7); return /^\d{4}-\d\d$/.test(String(s.crBulan || '')) ? s.crBulan : ini; };
  const crAkhir = (b) => { const ini = iso().slice(0, 7); if (b === ini) return iso(); const d = new Date(Date.UTC(Number(b.slice(0, 4)), Number(b.slice(5, 7)), 0)); return d.toISOString().slice(0, 10); };
  const crBarisTampil = () => { const b = crBulanTampil(); return KR.crBarisCek(crAwalBulan(b), crAkhir(b)); };
  // UK-15 (perburuan bug 2 Des 2026): hasil baca diingat per TEKS UTUH — dulu panjang + 200 huruf pertama, jadi angka yang dibetulkan di tengah tempelan
  // (panjang sama, satu ketikan) tetap memakai hasil baca lama. + bentuk, jumlah bentuk tersimpan, dan hari ini (tanggal tanpa tahun dibaca menurut hari ini).
  let crMemo = { teks: null, k: '', M: null };
  const crMutasi = () => { const B = st().crBerkas; if (!B || !String(B.teks || '').trim()) return null; const k = JSON.stringify(B.bentuk || null) + '|' + KR.crAtur().bentuk.length + '|' + iso();
    if (crMemo.teks !== B.teks || crMemo.k !== k) crMemo = { teks: B.teks, k, M: KR.crBacaMutasi(B.teks, B.bentuk || null, kini()) }; return crMemo.M; };
  const crCocok = () => { const M = crMutasi(); if (!M || !M.baris.length) return null; const R = KR.crRentangBuku(M.baris); if (!R) return null; const buku = KR.crBarisCek(R.dari, R.sampai); return Object.assign(KR.crCocokkan(M.baris, buku), { M, buku }); };
  const crDrafKini = () => { const D = st().crDraf; const lalu = UG.ugTambahHari(iso().slice(0, 7) + '-01', -1); return Object.assign({ tanggal: lalu, saldoBank: '', tambahan: [], sumber: 'ketik', berkas: '' }, D || {}, { tambahan: D && Array.isArray(D.tambahan) ? D.tambahan : [] }); };
  const crDrafHitung = (D) => Object.assign({}, D, { tambahan: D.tambahan.map((x) => ({ ket: x.ket, n: (x.arah === 'keluar' ? '-' : '') + String(x.n || '').replace(/^-/, ''), jenis: x.jenis, tanggal: x.tanggal })) });
  function gambarRekening(s, L) {
    const R = KR.crRingkas(kini()); const b = crBulanTampil(); const B = crBarisTampil(); const nBelum = B.filter((x) => !x.cek).length; const A = KR.crAtur();
    const bulanPilih = [0, 1, 2].map((n) => { const d = new Date(Date.UTC(Number(iso().slice(0, 4)), Number(iso().slice(5, 7)) - 1 - n, 1)); return d.toISOString().slice(0, 7); });
    const hero = h`<div class="kartu hero" data-k="cr-hero" style="gap: 4px;"><div class="label">${KR.CR_NAMA} · menurut buku toko</div>
      <div class="ug-besar ${R.bukuSekarang === null ? 'kosong' : ''}" ${R.bukuSekarang !== null ? mentah('data-gulir="' + Math.round(R.bukuSekarang) + '"') : ''}>${R.bukuSekarang === null ? 'belum bisa dihitung' : RP(R.bukuSekarang)}</div>
      <div class="ket ${R.nBelum ? 'awas-teks' : ''}" data-k="cr-ringkas" style="font-size: 11px;">${R.teks}</div>
      <div class="ket" style="font-size: 10.5px;">Rekening usaha masih satu dengan uang pribadi owner — baris mutasi pribadi ditulis sebagai penjelasan selisih, bukan catatan toko. Mencocokkan TIDAK mengubah patokan kas.</div></div>`;
    const baris = h`<div class="kartu" data-k="cr-baris" style="gap: 4px;"><div class="jalur rapat" data-k="cr-bulan">${bulanPilih.map((x) => h`<div class="seg ${x === b ? 'aktif' : ''}" data-aksi="crBulanPilih" data-b="${x}">${x === iso().slice(0, 7) ? 'bulan ini' : x.slice(5, 7) + '/' + x.slice(0, 4)}</div>`)}</div>
      <div class="label">Uang lewat rekening · ${B.length} baris · ${nBelum ? nBelum + ' belum dicek' : 'semua sudah dicek'}</div>
      ${B.length ? B.map((x) => h`<div class="ug-baris dua ${x.cek ? 'lunas' : ''}" data-k="crb-${x.kunci}"><div style="min-width: 0;"><div>${x.ket}</div><div class="k2">${tanggalPendek(x.t)} ${x.jam || ''} · ${x.jenis}${x.cek ? ' · ✓ ada di mutasi (' + (x.cek.cara === 'berkas' ? 'dari berkas' : 'dicentang') + ' ' + tanggalPendek(x.cek.t) + ')' : ''}</div></div>
          <div style="display: flex; gap: 6px; align-items: center;"><div class="n">${x.arah === 'keluar' ? '−' : '+'}${RP(x.n)}</div><div class="kaca-btn kecil ${x.cek ? 'aktif' : ''}" data-aksi="crCentang" data-kunci="${x.kunci}">${x.cek ? '✓' : 'cek'}</div></div></div>`) : h`<div class="ket" style="padding: 6px 0;">Tidak ada uang yang lewat rekening di bulan ini.</div>`}
      ${nBelum ? h`<div class="kaca-btn kecil ${s.crYakin === 'semua' ? 'awas' : ''}" data-aksi="crCentangSemua" style="align-self: flex-start;">${s.crYakin === 'semua' ? 'ketuk sekali lagi · tandai ' + nBelum + ' baris' : 'tandai semua yang belum (' + nBelum + ')'}</div>` : ''}</div>`;
    const M = crMutasi(); const C = M ? crCocok() : null;
    const KOL = [['tanggal', 'Tanggal'], ['ket', 'Keterangan'], ['nominal', 'Nominal (satu kolom)'], ['masuk', 'Masuk / kredit'], ['keluar', 'Keluar / debet'], ['arah', 'Kolom DB/CR'], ['saldo', 'Saldo']];
    const lebarTabel = M && M.mode === 'tabel' ? M.contoh.reduce((a, r) => Math.max(a, r.length), 0) : 0;
    const namaKolom = (i) => (M.sel[i] ? M.sel[i] : 'kolom ' + (i + 1));
    const berkas = h`<div class="kartu" data-k="cr-berkas" style="gap: 8px;"><div class="label">Berkas mutasi · unggah atau tempel</div>
      <div class="tombol-baris rapat"><label class="kaca-btn kecil aktif" for="crBerkasPilih">pilih berkas (CSV / teks)</label>${s.crBerkas ? h`<div class="kaca-btn kecil" data-aksi="crBerkasTutup">tutup berkas</div>` : ''}</div>
      <input id="crBerkasPilih" type="file" accept=".csv,.tsv,.txt,text/csv,text/plain" data-berkas-mutasi hidden>
      <textarea class="ketik-nama" rows="3" placeholder="…atau tempel baris mutasi di sini (disalin dari m-banking / PDF)" data-ketik="crTempel" data-k="cr-tempel" value="${s.crBerkas && s.crBerkas.nama === 'tempelan' ? s.crBerkas.teks : ''}">${s.crBerkas && s.crBerkas.nama === 'tempelan' ? s.crBerkas.teks : ''}</textarea>
      ${M ? h`<div class="ket" data-k="cr-terbaca">${s.crBerkas.nama} · ${M.mode === 'tabel' ? 'tabel ' + lebarTabel + ' kolom' : 'baris bebas'}${M.dikenali ? ' · bentuk dikenali: ' + M.dikenali : ''} · ${M.baris.length} baris terbaca${M.lewat.length ? ' · ' + M.lewat.length + ' dilewati' : ''}</div>
        ${M.mode === 'tabel' ? h`<div data-k="cr-kolom" style="display: flex; flex-direction: column; gap: 4px;">${KOL.map(([arti, nm]) => h`<div><div class="k2">${nm}</div><div class="ug-deret">${[-1].concat(Array.from({ length: lebarTabel }, (_, i) => i)).map((i) => h`<div class="seg ${M.bentuk.kolom[arti] === i ? 'aktif' : ''}" data-aksi="crKolom" data-arti="${arti}" data-i="${i}">${i < 0 ? 'tidak ada' : namaKolom(i)}</div>`)}</div></div>`)}
          <div class="ug-deret">${[['dmy', 'tgl/bln/thn'], ['mdy', 'bln/tgl/thn'], ['ymd', 'thn-bln-tgl']].map(([u, nm]) => h`<div class="seg ${M.bentuk.urut === u ? 'aktif' : ''}" data-aksi="crUrut" data-u="${u}">${nm}</div>`)}${[['', 'desimal: tebak'], [',', '1.000,00'], ['.', '1,000.00']].map(([d, nm]) => h`<div class="seg ${(M.bentuk.desimal || '') === d ? 'aktif' : ''}" data-aksi="crDesimal" data-d="${d}">${nm}</div>`)}</div>
          <div style="display: flex; gap: 6px;"><input class="ketik-nama" type="text" placeholder="nama bentuk (mis. Mutasi rekening usaha)" value="${s.crBerkas.namaBentuk || ''}" data-ketik="crNamaBentuk"><div class="kaca-btn kecil" data-aksi="crIngatBentuk">ingat bentuk ini</div></div></div>` : ''}
        ${M.lewat.length ? h`<div class="k2" data-k="cr-lewat">Dilewati: ${M.lewat.slice(0, 4).map((x) => 'baris ' + x.no + ' (' + x.sebab + ')').join(' · ')}${M.lewat.length > 4 ? ' · …' : ''}</div>` : ''}
        ${C ? h`<div class="pita-info emas" data-k="cr-hasil-cocok">${C.pasang.length} mutasi cocok dengan buku · ${C.mutasiSaja.length} mutasi tidak ada di buku${C.arsip && C.arsip.length ? ' · ' + C.arsip.length + ' mutasi ' + C.arsipTahun.join(', ') + ' tanpa pasangan — tahun itu sudah ditutup buku dan catatannya diarsip, jadi tidak dicocokkan di sini' : ''} · ${C.bukuSaja.length} baris buku belum ketemu di mutasi (${tanggalPendek(C.rentang.dari)}–${tanggalPendek(C.rentang.sampai)})</div>
          <div class="tombol-baris rapat">${C.pasang.length ? h`<div class="kaca-btn kecil aktif emas" data-aksi="crTerapkan">tandai ${C.pasang.reduce((a, p) => a + p.kunci.length, 0)} baris buku ADA di mutasi</div>` : ''}${M.baris.some((m) => m.saldo !== null && m.saldo !== undefined) ? h`<div class="kaca-btn kecil" data-aksi="crSaldoBerkas">pakai saldo terakhir berkas</div>` : ''}</div>
          ${C.mutasiSaja.length ? h`<div class="label" style="margin-top: 4px;">Di mutasi, tidak ada di buku — beri jenis sebagai penjelasan</div>${C.mutasiSaja.slice(0, 40).map((i) => { const m = C.M.baris[i]; return h`<div class="ug-baris dua" data-k="crm-${m.no}"><div style="min-width: 0;"><div>${m.ket || '(tanpa keterangan)'}</div><div class="k2">${tanggalPendek(m.tanggal)} · ${m.arah === 'keluar' ? '−' : '+'}${RP(m.n)}</div><div class="ug-deret">${A.jenis.map((j) => h`<div class="seg" data-aksi="crPakaiPenjelasan" data-i="${i}" data-j="${j}">${j}</div>`)}</div></div></div>`; })}` : ''}` : ''}` : h`<div class="ket" style="font-size: 10.5px;">Berkas dibaca di perangkat ini saja (isinya tidak disimpan). PDF belum bisa dibaca langsung — salin barisnya lalu tempel. Bentuk kolom yang sudah diatur bisa diingat, jadi berkas berikutnya langsung terbaca.</div>`}</div>`;
    const D = crDrafKini(); const H = KR.crHitungHasil(crDrafHitung(D), kini()); const lalu = UG.ugTambahHari(iso().slice(0, 7) + '-01', -1); const kemarin = UG.ugTambahHari(iso(), -1);
    const cocok = h`<div class="kartu" data-k="cr-cocok" style="gap: 8px;"><div class="label">Cocok saldo ${KR.CR_NAMA.toLowerCase()}</div>
      <div class="ug-deret">${[[lalu, 'akhir bulan lalu'], [kemarin, 'kemarin'], [iso(), 'hari ini']].map(([t, nm]) => h`<div class="seg ${D.tanggal === t ? 'aktif' : ''}" data-aksi="crTanggal" data-t="${t}">${nm} · ${tanggalPendek(t)}</div>`)}</div>
      <div class="ps-form dua"><input class="ketik-nama" type="date" value="${D.tanggal}" data-ketik="crKetik" data-kolom="tanggal"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="saldo menurut bank" value="${D.saldoBank}" data-ketik="crKetik" data-kolom="saldoBank"></div>
      <div class="label">Penjelasan selisih (baris mutasi yang tidak ada di buku)</div>
      ${D.tambahan.map((x, i) => h`<div data-k="crt-${i}" style="display: flex; flex-direction: column; gap: 4px;"><div style="display: flex; gap: 6px;"><input class="ketik-nama" type="text" placeholder="keterangan" value="${x.ket}" data-ketik="crKetik" data-i="${i}" data-kolom="ket"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="nominal" style="max-width: 120px;" value="${x.n}" data-ketik="crKetik" data-i="${i}" data-kolom="n"><div class="kaca-btn kecil" data-aksi="crArah" data-i="${i}">${x.arah === 'masuk' ? 'masuk' : 'keluar'}</div><div class="kaca-btn kecil putus" data-aksi="crLepas" data-i="${i}">×</div></div>
        <div class="ug-deret">${A.jenis.map((j) => h`<div class="seg ${x.jenis === j ? 'aktif' : ''}" data-aksi="crJenis" data-i="${i}" data-j="${j}">${j}</div>`)}</div></div>`)}
      <div class="kaca-btn kecil" data-aksi="crTambah" style="align-self: flex-start;">＋ penjelasan</div>
      ${H.tolak ? h`<div class="ket" data-k="cr-tolak">${H.tolak}</div>` : h`<div class="ug-arti" data-k="cr-arti"><b>Bank ${RP(H.bank)} · buku ${RP(H.buku)}</b> — ${H.pas ? 'PAS' : 'selisih ' + (H.selisih < 0 ? '−' : '') + RP(Math.abs(H.selisih))}
          <br>baris buku ${tanggalPendek(H.dari)}–${tanggalPendek(H.T)}: ${H.nBaris} · sudah dicek ${H.nCek}${H.belum.length ? ' · belum dicentang ' + H.belum.length + ' (' + (H.rpBelum < 0 ? '−' : '') + RP(Math.abs(H.rpBelum)) + ') — dianggap belum masuk bank' : ''}
          ${H.bawaan ? h`<br>penjelasan dibawa dari cocok ${tanggalPendek(H.prev.tanggal)}: ${(H.bawaan < 0 ? '−' : '') + RP(Math.abs(H.bawaan))}` : ''}${H.patokanRek ? h`<br>isi rekening dicatat ${tanggalPendek(H.patokanRek.tanggal)} (Catat isi rekening) — buku sudah disamakan dengan bank, penjelasan cocok ${tanggalPendek(H.prev.tanggal)} tidak dibawa` : ''}${H.terserap.length ? h`<br><span class="awas-teks" data-k="cr-terserap">${H.terserap.length} penjelasan bertanggal sebelum isi rekening dicatat ${tanggalPendek(H.hitungRek)} (${H.terserap.map((x) => x.ket).slice(0, 3).join(' · ')}) — uangnya sudah termuat isi rekening yang dicatat itu, jadi jangan dihitung lagi</span>` : ''}${H.tambahan.length ? h`<br>penjelasan: ${Object.keys(H.perJenis).map((j) => j + ' ' + (H.perJenis[j] < 0 ? '−' : '') + RP(Math.abs(H.perJenis[j]))).join(' · ')}` : ''}
          <br><b>${H.terjelaskan ? 'Selisih terjelaskan semua' : 'Belum terjelaskan ' + (H.sisa < 0 ? '−' : '') + RP(Math.abs(H.sisa))}</b>${!H.terjelaskan && H.belum.length ? ' — centang dulu baris yang sudah ada di mutasi, lalu lihat lagi' : ''}</div>`}
      <div class="utama ${H.tolak ? 'redup' : ''}" data-aksi="crSimpan">${H.tolak ? H.tolak : 'SIMPAN HASIL COCOK · ' + tanggalPendek(H.T)}</div>
      <div class="ket" style="font-size: 10.5px;">Hasil cocok disimpan per bulan; patokan kas tidak berubah. Kalau ternyata buku yang salah dan sebabnya tidak bisa dicatat satu-satu: Pindah uang › Catat isi rekening.</div></div>`;
    const RW = KR.crSemuaHasil().slice(0, 8);
    const riwayat = h`<div class="kartu" data-k="cr-riwayat" style="gap: 2px;"><div class="label">Riwayat cocok · ${RW.length}</div>${RW.length ? RW.map((x) => h`<div class="ug-baris dua" data-k="crr-${x.tanggal}"><div><div>${tanggalPendek(x.tanggal)} · bank ${RP(x.saldoBank)} · buku ${RP(x.saldoBuku)}</div><div class="k2">${Math.abs(x.selisih) < 0.5 ? 'pas' : 'selisih ' + (x.selisih < 0 ? '−' : '') + RP(Math.abs(x.selisih))}${Math.abs(Number(x.sisa) || 0) >= 0.5 ? ' · belum terjelaskan ' + (x.sisa < 0 ? '−' : '') + RP(Math.abs(x.sisa)) : Math.abs(x.selisih) >= 0.5 ? ' · terjelaskan' : ''} · ${x.nCek}/${x.nBaris} baris dicek${x.sumber === 'berkas' ? ' · dari berkas' : ''}</div></div></div>`) : h`<div class="ket" style="padding: 6px 0;">Belum pernah dicocokkan.</div>`}</div>`;
    const atur = s.aturCr ? h`<div class="kartu" data-k="atur-cr" style="gap: 8px;"><div class="label">Aturan cocok rekening · angka owner</div>
        <div class="ps-form dua"><div><div class="k2">Mutasi boleh beda berapa hari dari buku</div><input class="ketik-nama" type="text" inputmode="numeric" value="${s.aturCr.toleransiHari}" data-ketik="crAturKetik" data-kolom="toleransiHari"></div><div><div class="k2">Boleh beda berapa rupiah (0 = persis)</div><input class="ketik-nama" type="text" inputmode="numeric" value="${s.aturCr.toleransiRp}" data-ketik="crAturKetik" data-kolom="toleransiRp"></div></div>
        ${daftarAtur('Jenis penjelasan selisih', s.aturCr.jenis, 'crAturKetik', 'crAturTambah', 'crAturLepas', 'jenis', '', 'mis. Uang pribadi owner')}
        ${A.bentuk.length ? h`<div class="label">Bentuk berkas yang diingat</div>${A.bentuk.map((x) => h`<div class="ug-baris dua"><div>${x.nama}</div><div class="kaca-btn kecil putus" data-aksi="crLupakan" data-t="${x.tanda}">lupakan</div></div>`)}` : ''}
        <div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAturCr">batal</div><div class="kaca-btn aktif emas" data-aksi="simpanAturCr">SIMPAN ATURAN</div></div></div>`
      : h`<div class="kaca-btn kecil" data-aksi="bukaAturCr" style="align-self: flex-start;">Atur cocok rekening · beda ${A.toleransiHari} hari${A.toleransiRp ? ' & ' + RP(A.toleransiRp) : ''} · ${A.jenis.length} jenis penjelasan · ${A.bentuk.length} bentuk berkas ›</div>`;
    const kaki = h`<div class="ug-kaki">Satu baris = satu kali uang lewat rekening menurut buku (satu nota QRIS / transfer, satu pembayaran, satu pindah uang). Pencairan QRIS GoPay Merchant bisa menggabung beberapa nota dan sudah dipotong MDR — berkas mutasi dicocokkan juga dengan jumlah QRIS satu hari (dikurangi potongan yang tercatat).</div>`;
    if (L === 'hp') return h`<section data-k="k-rek">${hero}${cocok}${berkas}${baris}${riwayat}${atur}${kaki}</section>`;
    if (L === 'tablet') return h`<section data-k="k-rek"><div class="ug-grid tablet"><div class="ug-kolom">${hero}${baris}${kaki}</div><div class="ug-kolom">${cocok}${berkas}${riwayat}${atur}</div></div></section>`;
    return h`<section data-k="k-rek"><div class="ug-grid mac"><div class="ug-kolom">${hero}${cocok}</div><div class="ug-kolom">${baris}</div><div class="ug-kolom">${berkas}${riwayat}${atur}${kaki}</div></div></section>`;
  }
  function gambarPindah(s, L) {
    const S = UG.ugIsiSekarang(); const p = s.pindah || { dari: '', ke: '', ketik: '', alasan: '', adminI: -1 }; const H = p.dari && p.ke ? UG.hitungPindah(p) : null; const R = UG.rutinPindah(); const A = UG.aturPindah(); const BP = UG.bukuPindah(20); const SB = UG.ugSetor();
    const besar = S.ada ? Math.max(S.laci, S.brankas, S.rekening, S.amplop, 1) : 1;
    const benda = h`<div class="kartu" data-k="tempat" style="gap: 8px;"><div class="label">${!p.dari ? 'Ketuk tempat uang yang mau DIAMBIL' : !p.ke ? 'Sekarang ketuk tempat TUJUANNYA — ketuk lagi ' + UG.ugNamaTempat(p.dari) + ' untuk batal' : UG.ugNamaTempat(p.dari) + ' → ' + UG.ugNamaTempat(p.ke)}</div>
      <div class="pd-benda3 empat ${L === 'hp' ? '' : 'besar'}">${TEMPAT4.map(([id, nm]) => h`<div class="pd-benda ${p.dari === id ? 'dari' : ''} ${p.ke === id ? 'ke' : ''} ${S.ada && S[id] < 0 ? 'minus' : ''}" data-k="bd-${id}" data-aksi="puKetuk" data-t="${id}"><span class="cap">${p.dari === id ? 'dari sini' : p.ke === id ? 'ke sini' : p.dari ? 'ketuk: ke sini' : 'ketuk: dari sini'}</span>${mentah(IKON[id].replace('class="isi-emas"', 'class="isi-emas" style="opacity: ' + (S.ada ? (0.15 + 0.6 * Math.max(0, S[id]) / besar).toFixed(2) : 0.2) + ';"'))}<span class="nm">${nm}</span><span class="a" ${S.ada ? mentah('data-gulir="' + Math.round(S[id]) + '"') : ''}>${S.ada ? RP(S[id]) : '—'}</span></div>`)}</div>
      <div class="ket" style="font-size: 11px;">${S.ada ? 'Jumlah uang toko ' + RP(S.total) + ' (amplop laba ' + RP(S.amplop) + ' ikut) — memindah tidak mengubahnya' : 'Titik kas belum disetel — isi tiap tempat belum bisa dihitung; Tutup hari malam ini menyetelnya'}</div>
      ${S.ada && !(Number(S.titik.rekening) > 0) ? h`<div class="pita-info awas" data-k="rek-kosong">Isi rekening belum pernah dicatat di titik kas — hitungan ${RP(S.rekening)} cuma dari gerakan rekening sejak ${S.teksTitik}; transfer ke pemasok dijaga dengan angka itu sampai isinya dicatat.</div>` : ''}
      <div class="ug-dua" data-k="catat-isi"><div class="kaca-btn kecil ${s.rekIsi ? 'aktif' : ''}" data-aksi="puRekBuka">Catat isi rekening menurut m-banking ›</div><div class="kaca-btn kecil ${s.brkIsi ? 'aktif' : ''}" data-aksi="puBrkBuka" data-k="brk-buka">Catat isi brankas menurut hitungan ›</div></div></div>`;
    const HB = s.brkIsi ? UG.hitungTitikTempat('brankas', s.brkIsi.ketik, waktu()) : null;
    const lembarBrk = s.brkIsi ? h`<div class="kartu ug-lembar" data-k="lembar-brk" style="gap: 8px;"><div class="kepala-lembar"><div><div class="serif" style="font-size: 18px;">Isi brankas sekarang</div><div class="ket">menurut hitungan · Tutup hari tidak menghitung brankas, jadi angkanya dari catatan sampai dicatat di sini</div></div><div class="kaca-btn" data-aksi="puBrkBuka">tutup</div></div>
      <input class="ketik-nama" type="text" inputmode="numeric" placeholder="jumlah uang di brankas (hitung dulu)" value="${s.brkIsi.ketik}" data-ketik="puBrkKetik">
      <div class="ket">Hitungan aplikasi sekarang: ${HB && HB.hitungan !== undefined ? RP(HB.hitungan) + ' (' + S.teksTitik + (HB.susulan && Math.abs(HB.susulan.brankas) >= 0.5 ? ', termasuk catatan sesudah tutup ' + RP(HB.susulan.brankas) : '') + ')' : S.ada ? RP(S.brankas) : 'belum bisa dihitung'}. Yang dicatat = patokan kas baru: laci, rekening, amplop tetap dari hitungan; brankas = angka yang diketik. Bukan laba — bedanya muncul sebagai patokan yang disetel ulang (baris bernama di laporan & jurnal).</div>
      ${HB && !HB.tolak ? h`<div class="ug-arti"><b>Catat isi brankas</b> — ${HB.arti}</div>` : ''}<div class="utama ${HB && HB.tolak ? 'redup' : ''}" data-aksi="puBrkSimpan" data-k="brk-simpan">${HB && HB.tolak ? HB.tolak : 'CATAT · brankas ' + RP(HB ? HB.n : 0)}</div></div>` : '';
    const HR = s.rekIsi ? UG.hitungTitikRekening(s.rekIsi.ketik, waktu()) : null;
    const lembarRek = s.rekIsi ? h`<div class="kartu ug-lembar" data-k="lembar-rek" style="gap: 8px;"><div class="kepala-lembar"><div><div class="serif" style="font-size: 18px;">Isi rekening sekarang</div><div class="ket">menurut m-banking · Tutup hari tidak pernah menghitung rekening, jadi angkanya dicatat di sini</div></div><div class="kaca-btn" data-aksi="puRekBuka">tutup</div></div>
      <input class="ketik-nama" type="text" inputmode="numeric" placeholder="saldo rekening menurut m-banking" value="${s.rekIsi.ketik}" data-ketik="puRekKetik">
      <div class="ket">Hitungan aplikasi sekarang: ${S.ada ? RP(S.rekening) + ' (' + S.teksTitik + ')' : 'belum bisa dihitung'}. Yang dicatat = titik kas baru: laci, brankas, amplop tetap dari hitungan; rekening = angka yang diketik. Laba tidak berubah; di laporan arus kas ia muncul sebagai titik yang disetel ulang.</div>
      ${HR && !HR.tolak ? h`<div class="ug-arti"><b>Catat isi rekening</b> — ${HR.arti}</div>` : ''}<div class="utama ${HR && HR.tolak ? 'redup' : ''}" data-aksi="puRekSimpan">${HR && HR.tolak ? HR.tolak : 'CATAT · rekening ' + RP(HR ? HR.n : 0)}</div></div>` : '';
    const lembar = H ? h`<div class="kartu ug-lembar" data-k="lembar-p" style="gap: 8px;"><div class="kepala-lembar"><div class="serif" style="font-size: 18px;">${UG.ugNamaTempat(p.dari)} → ${UG.ugNamaTempat(p.ke)}</div><div class="kaca-btn" data-aksi="puTutup">tutup</div></div>
      <input class="ketik-nama" type="text" inputmode="numeric" placeholder="berapa rupiah" value="${p.ketik}" data-ketik="puKetik"><div class="ug-dua"><div class="kaca-btn kecil" data-aksi="puIsi" data-apa="sisakan">Sisakan ${RP(A.jaga)}</div><div class="kaca-btn kecil" data-aksi="puIsi" data-apa="semua">Semuanya</div></div>
      <div class="ug-deret">${A.alasan.map((a) => h`<div class="seg ${p.alasan === a ? 'aktif' : ''}" data-aksi="puAlasan" data-a="${a}">${a}</div>`)}</div>
      ${H.pakaiAdmin ? h`<div class="ug-deret"><div class="seg ${p.adminI < 0 ? 'aktif' : ''}" data-aksi="puAdmin" data-i="-1">tanpa biaya admin</div>${A.admin.map((a, i) => h`<div class="seg ${p.adminI === i ? 'aktif' : ''}" data-aksi="puAdmin" data-i="${i}">${a.nama} ${RP(a.n)}</div>`)}</div>` : ''}
      ${H.n > 0 && !H.tolak ? h`<div class="ug-arti"><b>Pindah tempat</b> — ${H.artiA} · ${H.artiB}${H.takTerperiksa ? ' · ' + H.catatanCukup : ''}</div>` : ''}<div class="utama ${H.tolak ? 'redup' : ''}" data-aksi="puSimpan">${H.label}</div></div>` : '';
    const rutin = h`<div class="kartu platina" data-k="rutin" style="gap: 6px;"><div class="label">Yang rutin · sekali ketuk · dari isi tempat uang saat ini</div>${urungPita(s.urungP, 'puUrung')}
      <div class="pd-rutin">${R.daftar.length ? R.daftar.map((r) => h`<div class="${r.bisa ? '' : 'mati'} ${r.id === 'setor' && SB.lewat ? 'awas' : ''}" data-k="rt-${r.id}" data-aksi="puRutin" data-id="${r.id}"><div><div class="t">${r.t}</div><div class="k">${r.k}</div></div><div class="a">${RP(r.n)}</div></div>`) : h`<div class="ket">Isi tempat uang belum bisa dihitung.</div>`}</div>
      <div class="ket ${SB.lewat ? 'awas-teks' : ''}" data-k="setor" style="font-size: 11px;">${SB.teks}</div>
      ${s.aturP ? h`<div style="display: flex; flex-direction: column; gap: 8px;" data-k="atur-p"><div><div class="label">Uang kembalian di laci</div><input class="ketik-nama" type="text" inputmode="numeric" value="${s.aturP.jaga}" data-ketik="puAturKetik"></div>
        <div data-k="atur-setor"><div class="label">Setor ke bank · ingatkan bila brankas lebih dari</div><input class="ketik-nama" type="text" inputmode="numeric" placeholder="0 = pengingat mati" value="${s.aturP.setorBatas}" data-ketik="puAturKetik" data-kolom="setorBatas">
          <div class="label" style="margin-top: 6px;">Sisakan di brankas sesudah setor</div><input class="ketik-nama" type="text" inputmode="numeric" placeholder="mis. untuk bayar pemasok tunai" value="${s.aturP.setorSisa}" data-ketik="puAturKetik" data-kolom="setorSisa">
          <div class="ket">Pengingat muncul di Lonceng & Dasbor; tombol "Setor ke bank" di atas memindah brankas → rekening menyisakan angka ini.</div></div>${daftarAtur('Untuk apa (pilihan alasan)', s.aturP.alasan, 'puAturKetik', 'puAturTambah', 'puAturLepas', 'alasan', '', 'alasan')}<div class="ket">Biaya admin bank diatur di Harga & Pemasok → Bon pemasok (satu daftar untuk keduanya): ${A.admin.map((a) => a.nama + ' ' + RP(a.n)).join(' · ')}</div><div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAturP">batal</div><div class="kaca-btn aktif emas" data-aksi="simpanAturP">SIMPAN</div></div></div>` : h`<div class="kaca-btn kecil" data-aksi="bukaAturP" style="align-self: flex-start;">Atur uang kembalian & alasan · ${A.dariOwner ? 'diatur owner' : 'bawaan'} ›</div>`}</div>`;
    const buku = h`<div class="kartu" data-k="buku" style="gap: 2px;"><div class="label">Catatan pindah · ${BP.length}</div>${BP.length ? BP.map((r) => h`<div class="ug-baris dua" data-k="bp-${r.id}"><div><div>${r.judul} <span class="k2">· ${tanggalPendek(r.tanggal)} ${r.jam}</span></div><div class="k2">${r.ket}</div></div><div class="n">${RP(r.n)}</div></div>`) : h`<div class="ket" style="padding: 6px 0;">Belum ada uang yang dipindah.</div>`}</div>`;
    const kaki = h`<div class="ug-kaki">Memindah uang bukan biaya dan bukan ambil pribadi: jumlah uang toko tetap. Satu-satunya yang mengurangi = biaya admin bank (ditawarkan bila lewat rekening) dan itu biaya toko. Amplop laba bisa diambil dan dipindah di sini (ke laci, brankas, rekening, atau sebaliknya) — tetap pindah tempat, laba tidak berubah; sisihan malam tetap lewat Tutup hari.</div>`;
    if (L === 'hp') return h`<section data-k="k4">${lembarRek}${lembarBrk}${lembar}${benda}${rutin}${buku}${kaki}</section>`;
    if (L === 'tablet') return h`<section data-k="k4">${lembarRek}${lembarBrk}${lembar}<div class="ug-grid tablet"><div class="ug-kolom">${benda}${rutin}${kaki}</div><div class="ug-kolom">${buku}</div></div></section>`;
    return h`<section data-k="k4">${lembarRek}${lembarBrk}${lembar}<div class="ug-grid mac"><div class="ug-kolom">${benda}${kaki}</div><div class="ug-kolom">${rutin}</div><div class="ug-kolom">${buku}</div></div></section>`;
  }

  // ---------- K5 · TUTUP HARI (Lembar Tutup)
  // owner 22 Nov 2026 (paket ④): HITUNGAN LACI dari tablet (hitung buta — angka seharusnya & selisih hanya di sini). Pakai = lembar diisi; laci sekarang = hitungan
  // + uang laci yang tercatat sesudah jam hitung; yang dipindah ke brankas = angka tablet. Minta hitung ulang = alasan terbaca di tablet.
  function pitaHitungTablet(s, d, H, sudahTutup) {
    const D = HL.hlMenungguHari(isoTutup()); const T = s.hlTolak || null; const pakai = d.dariHitung ? D.find((b) => b.id === String(d.dariHitung)) : null;
    if (!D.length && !d.dariHitung) return '';
    const satu = (b, i) => h`<div class="ug-baris dua tunggu" data-k="hlt-${b.id}"><div style="min-width: 0;"><div><b>Hitungan laci dari tablet</b> · ${b.dari} ${b.jam} · <b>${RP(b.hitung)}</b></div>
        <div class="k2">${b.amankan ? RP(b.amankan) + ' sudah dipindah ke brankas (laci tinggal ' + RP(b.hitung - b.amankan) + ')' : 'tidak dipindah ke brankas'}${b.timbang.length ? ' · timbang ' + b.timbang.length + ' barang' : ''}${b.cek ? ' · cek wadah ' + b.cek.dicek + ' dari ' + b.cek.aktif : ''}${i > 0 ? ' · hitungan lebih lama' : ''}</div>
        ${b.catatan ? h`<div class="k2" data-k="hlt-catatan">Catatan ${b.dari}: <b>${b.catatan}</b></div>` : ''}
        ${T && T.id === b.id ? h`<div style="display: flex; gap: 6px; margin-top: 4px;"><input class="ketik-nama" type="text" placeholder="apa yang perlu dihitung ulang" value="${T.alasan}" data-ketik="tdHlTolakKetik"><div class="kaca-btn kecil awas" data-aksi="tdHlTolakKirim">kirim</div></div>` : ''}</div>
      <div style="display: flex; gap: 6px; align-items: flex-start;"><div class="kaca-btn kecil" data-aksi="tdHlTolakBuka" data-id="${b.id}">Minta hitung ulang</div>${pakai && pakai.id === b.id ? h`<div class="kaca-btn kecil aktif" data-aksi="tdHlLepas">✓ dipakai · lepas</div>` : h`<div class="kaca-btn kecil aktif emas" data-aksi="tdHlPakai" data-id="${b.id}">Pakai hitungan ini</div>`}</div></div>`;
    const ket = !d.dariHitung ? '' : pakai ? h`<div class="pita-info emas" data-k="hlt-dipakai">Lembar diisi dari hitungan ${d.hitungOleh || 'tablet'} jam ${d.hitungJam}${H.tablet && H.tablet.sesudah.n ? ' · sesudah dihitung tercatat uang laci ' + (H.tablet.sesudah.net < 0 ? '−' : '+') + RP(Math.abs(H.tablet.sesudah.net)) + ' (' + H.tablet.sesudah.n + ' catatan), sudah ikut di selisih' : ''}${H.tablet && H.tablet.sesudah.nTakBerjam ? ' · ' + H.tablet.sesudah.nTakBerjam + ' catatan laci hari ini tanpa jam — dianggap sebelum dihitung' : ''}${H.amankanTetap ? ' · ' + RP(H.amankanTetap) + ' sudah di brankas' : ''}. Cek QRIS (atau lewati), lalu Tutup.</div>`
      : h`<div class="pita-info awas" data-k="hlt-hilang">Hitungan tablet yang dipakai sudah tidak menunggu — <span data-aksi="tdHlLepas" style="text-decoration: underline; cursor: pointer;">lepas</span>, lalu hitung sendiri atau pakai hitungan lain.</div>`;
    return h`<div data-k="hlt" style="display: flex; flex-direction: column; gap: 6px; margin-bottom: 6px;">${D.map(satu)}${ket}${pakai ? daftarSesudahHitung(H) : ''}${sudahTutup && D.length ? h`<div class="ket" style="font-size: 10.5px;">Hari ini sudah ditutup — memakai hitungan ini = tutup ulang (koreksi).</div>` : ''}</div>`;
  }
  // K32 (owner 2 Des 2026, butir TH-3): catatan laci yang tercatat SESUDAH hitungan tablet — satu baris (jam · jenis · rupiah) dengan tombol "ini terjadi
  // sebelum dihitung" (OWNER SAJA; tablet tidak melihatnya). Yang ditandai tidak ditambahkan ke laci sekarang (uangnya sudah ada di hitungan — dulu LEBIH palsu
  // sebesar itu); ketuk lagi = dibatalkan. Angkanya dari tdSesudahDipakai (tutup-hari-logika), jejaknya di tutupHari.dariTablet.dikeluarkan.
  function daftarSesudahHitung(H) {
    const S = H && H.tablet ? H.tablet.sesudah : null; if (!S || !Array.isArray(S.daftar) || !S.daftar.length || !akunOwner()) return '';
    const rp = (n) => (n < 0 ? '−' : '+') + RP(Math.abs(n));
    return h`<div class="kartu" data-k="hlt-sesudah" style="gap: 4px;"><div class="label">Tercatat sesudah dihitung (${H.tablet.jam}) · ${S.daftar.length} catatan</div>
      <div class="ket" style="font-size: 10.5px;">Catatan ini ditambahkan ke laci sekarang. Kalau kejadiannya SEBELUM dihitung (uangnya sudah ikut terhitung, cuma diketik belakangan), ketuk "ini terjadi sebelum dihitung" supaya tidak terhitung dua kali.</div>
      ${S.daftar.map((x, i) => h`<div class="th-baris" style="display: flex; flex-wrap: wrap; justify-content: space-between; column-gap: 8px; row-gap: 4px;" data-k="hlt-ss-${i}"><span>${x.jam} · ${x.jenis}</span><span style="display: flex; gap: 6px; align-items: center; margin-left: auto;"><span class="n">${rp(x.rp)}</span><span class="kaca-btn kecil ${x.keluar ? 'aktif' : ''}" data-aksi="tdSesudahKeluar" data-id="${x.id}" data-k="hlt-ss-tombol-${i}">${x.keluar ? '✓ terjadi sebelum dihitung' : 'ini terjadi sebelum dihitung'}</span></span></div>`)}
      ${S.dikeluarkan.length ? h`<div class="ket" style="font-size: 10.5px;" data-k="hlt-ss-hasil">${S.dikeluarkan.length} catatan ditandai — ${rp(S.rpKeluar)} tidak ditambahkan ke laci sekarang (sudah ada di hitungan ${H.tablet.oleh || 'tablet'}). Ketuk lagi untuk membatalkan.</div>` : ''}</div>`;
  }
  // K31 (owner 2 Des 2026, "TANYA TIAP KALI"): tutup lewat 00.00 dan sudah ada uang laci / beras HARI BARU sampai laci dihitung — owner memilih kapan laci
  // dihitung (SEKARANG = uang hari baru dipisah dari laci hari yang ditutup; SEBELUM 00.00 = seperti dulu). Hitungan tablet sesudah 00.00: otomatis, tanpa bertanya.
  function blokHariBaru(d, H) {
    // tinjauan K31–K34 (temuan 1): hitungan tablet sebelum 00.00 tidak punya uang hari baru — pertanyaan beras yang ditimbang owner ada di blok Timbang (blokKgTablet)
    const B = H.hariBaru; if (!B || (H.tablet && !B.tablet)) return '';
    const rp = (n) => (n < 0 ? '−' : '+') + RP(Math.abs(n)); const uang = (n) => (n < 0 ? '−' : '') + RP(Math.abs(n));
    const daftar = B.daftar.length ? h`<div data-k="hb-daftar">${B.daftar.map((x, i) => h`<div class="th-baris" data-k="hb-${i}"><span>${x.tanggal !== B.tanggal ? tanggalPendek(x.tanggal) + ' ' : ''}${x.jam} · ${x.nama}</span><span class="n">${rp(x.n)}</span></div>`)}</div>` : '';
    const kg = B.kg.length ? h`<div class="ket" style="font-size: 10.5px;" data-k="hb-kg">Beras terjual sesudah 00.00 sebelum ditimbang: ${B.kg.map((x) => x.merk + ' ' + KG(x.kg)).join(', ')}${B.terapkan ? ' — dikurangkan dari pembanding timbang' : ''}.</div>` : '';
    const tanpaJam = B.nTakBerjam ? h`<div class="ket" style="font-size: 10.5px;" data-k="hb-tanpa-jam">${B.nTakBerjam} catatan laci sesudah 00.00 tanpa jam — tidak ikut dipisah.</div>` : '';
    // sanggahan K31: uang hari baru MINUS (lebih banyak keluar) — kalimatnya searah: laci hari itu = dihitung + yang keluar, tanpa SEBELUM malam itu KURANG
    const keluar = B.net < 0;
    const hasil = B.terapkan && B.n ? h`<div class="th-baris jumlah" data-k="hb-hasil"><span>Laci ${tanggalPendek(H.iso)} = ${RP(H.hitungKini)} ${keluar ? '+ uang hari baru yang keluar ' + RP(-B.net) : '− uang hari baru ' + uang(B.net)}</span><span class="n">${RP(H.laciBuku)}</span></div>` : '';
    if (B.tablet) return h`<div class="pita-info emas" data-k="k5-hari-baru-tablet">Laci dihitung di tablet ${tanggalPendek(B.tanggal)} ${B.jam} (sesudah 00.00)${B.n ? ' — uang hari baru 00.00–' + B.jam + ' ' + uang(B.net) + ' (' + B.n + ' catatan) dipisah otomatis dari laci ' + tanggalPendek(H.iso) : ''}.</div>${daftar}${hasil}${kg}${tanpaJam}`;
    // sanggahan K31: tutup ULANG sesudah tutup lewat 00.00 — patokannya dipasang sesudah 00.00, jadi hanya "SEKARANG" yang benar: otomatis, tanpa bertanya
    if (B.ulang) return h`<div class="pita-info emas" data-k="k5-hari-baru-ulang">Tutup ulang: malam ini sudah ditutup jam ${B.ulang} (sesudah 00.00) — patokannya dipasang sesudah 00.00, jadi laci yang dihitung sekarang pasti sesudah 00.00.${B.n ? ' Catatan sesudah 00.00 sampai ' + B.jam + ' (' + B.n + ' catatan, ' + uang(B.net) + ') dipisah otomatis dari laci ' + tanggalPendek(H.iso) + '.' : ''}</div>${daftar}${hasil}${kg}${tanpaJam}`;
    const labelA = 'Dihitung SEKARANG' + (B.n ? (keluar ? ' — sesudah ' + RP(-B.net) + ' keluar (' + B.n + ' catatan sesudah 00.00)' : ' — termasuk ' + uang(B.net) + ' dari ' + B.n + ' catatan sesudah 00.00') : ' — beras ditimbang sesudah ada jualan lewat 00.00');
    return h`<div class="kartu" data-k="k5-hari-baru" style="gap: 6px;"><div class="label">Lewat tengah malam — kapan laci dihitung?</div>
      <div class="ket" style="font-size: 11px;">${B.n ? 'Sesudah 00.00 sampai ' + B.jam + ' sudah tercatat ' + B.n + ' catatan uang laci ' + tanggalPendek(B.tanggal) + ' (' + uang(B.net) + ').' + (keluar ? ' Kalau laci dihitung sesudah uangnya keluar, pisahkan — kalau tidak, malam ' + tanggalPendek(H.iso) + ' KURANG dan besok LEBIH sebesar itu.' : ' Kalau uangnya ikut terhitung di laci, pisahkan — kalau tidak, malam ' + tanggalPendek(H.iso) + ' LEBIH dan besok KURANG sebesar itu.') : 'Sesudah 00.00 sudah ada beras terjual sebelum ditimbang. Kalau ditimbang sekarang, yang terjual itu dikurangkan dari catatan supaya tidak jadi selisih palsu.'}</div>
      ${daftar}${kg}${tanpaJam}
      <div class="ug-deret"><div class="seg ${d.hariBaru === 'sekarang' ? 'aktif' : ''}" data-aksi="tdHariBaru" data-p="sekarang" data-k="hb-sekarang">${labelA}</div><div class="seg ${d.hariBaru === 'sebelum' ? 'aktif' : ''}" data-aksi="tdHariBaru" data-p="sebelum" data-k="hb-sebelum">Dihitung SEBELUM 00.00</div></div>
      ${hasil}${!B.pilih ? h`<div class="pita-info awas" data-k="hb-belum">Pilih salah satu — tutup hari ditolak sampai dipilih.</div>` : ''}</div>`;
  }
  // Tinjauan K31–K34 (temuan 1): hitungan TABLET dipakai dan owner menimbang SENDIRI di HP ini sesudah 00.00 — beras yang terjual sesudah 00.00 sebelum
  // ditimbang DITANYA (keputusan owner 2 Des 2026 "tanya tiap kali", sama dengan lembar owner). Uang laci tetap dari hitungan tablet.
  function blokKgTablet(d, H) {
    const B = H.hariBaru; if (!H.tablet || !B || !B.kgTanya) return '';
    return h`<div class="kartu" data-k="k5-hari-baru-kg" style="gap: 6px;"><div class="label">Lewat tengah malam — kapan beras ditimbang?</div>
      <div class="ket" style="font-size: 11px;">Beras yang ditimbang di HP ini sudah terjual sesudah 00.00 sebelum ditimbang: ${B.kgOwner.map((x) => x.merk + ' ' + KG(x.kg)).join(', ')}. Kalau ditimbang SEKARANG, yang terjual itu dikurangkan dari catatan supaya tidak jadi selisih palsu. Uang laci tetap dari hitungan ${H.tablet.oleh || 'tablet'} jam ${H.tablet.jam}.</div>
      <div class="ug-deret"><div class="seg ${d.hariBaru === 'sekarang' ? 'aktif' : ''}" data-aksi="tdHariBaru" data-p="sekarang" data-k="hbk-sekarang">Ditimbang SEKARANG</div><div class="seg ${d.hariBaru === 'sebelum' ? 'aktif' : ''}" data-aksi="tdHariBaru" data-p="sebelum" data-k="hbk-sebelum">Ditimbang SEBELUM 00.00</div></div>
      ${!B.kgPilih ? h`<div class="pita-info awas" data-k="hbk-belum">Pilih salah satu — tutup hari ditolak sampai dipilih.</div>` : ''}</div>`;
  }
  // paket P6 (owner 27 Nov 2026, A82): alasan BEBAS (diketik owner, selain pilihan daftar) + "Belum ketemu — cari besok" (ditagih pengingat tiap hari sampai
  // penjelasannya ditulis di kartu Selisih laci). Pilihan bawaan lama "Belum tahu — dicari besok" ikut ditagih (laci-logika LH_CARI_LAMA).
  function alasanBebas(d, H) {
    const pilih = H.A.alasan.indexOf(d.alasan) >= 0; const cari = d.alasan === LH.LH_CARI || d.alasan === LH.LH_CARI_LAMA; const adaLama = H.A.alasan.indexOf(LH.LH_CARI_LAMA) >= 0;
    return h`<div class="ug-deret" data-k="td-alasan-bebas">${adaLama ? '' : h`<div class="seg ${d.alasan === LH.LH_CARI ? 'aktif' : ''}" data-aksi="tdAlasan" data-a="${LH.LH_CARI}">${LH.LH_CARI} · ingatkan</div>`}</div>
      <input class="ketik-nama" type="text" placeholder="atau tulis alasan sendiri (bebas)" value="${pilih || cari ? '' : d.alasan || ''}" data-ketik="tdAlasanKetik" data-k="td-alasan-ketik">
      ${cari ? h`<div class="ket" style="font-size: 10.5px;" data-k="td-cari-ket">Mulai besok pengingat menagih tiap hari sampai penjelasannya ditulis di kartu Selisih laci (di bawah lembar ini).</div>` : ''}`;
  }
  // paket P6 (A119): angka alarm selisih laci berulang — setelan owner (aturanToko/selisihLaci), bawaan 3 berturut-turut / 4 dari 7 malam
  function aturAlarm(a) {
    const isian = (kolom, label) => h`<div><div class="ket">${label}</div><input class="ketik-nama" type="text" inputmode="numeric" value="${a[kolom] || ''}" data-ketik="tdAturKetik" data-kolom="${kolom}"></div>`;
    return h`<div class="label" style="font-size: 9.5px;" data-k="atur-alarm-l">Alarm selisih laci berulang</div><div class="ps-form tiga" data-k="atur-alarm">${isian('alarmBeruntun', 'Malam berturut-turut')}${isian('alarmDalam', 'atau malam berselisih')}${isian('alarmJendela', 'dari malam terakhir')}</div>
      <div class="tombol-baris rapat"><div class="kaca-btn kecil ${a.alarmNyala === false ? '' : 'aktif'}" data-aksi="tdAlarmNyala" data-k="atur-alarm-nyala">${a.alarmNyala === false ? 'Alarm mati — ketuk untuk nyalakan' : 'Alarm menyala'}</div></div>
      <div class="ket" style="font-size: 10.5px;">Malam berselisih = selisih laci lewat "selisih yang dimaafkan". Bawaan ${LH.LH_BAWAAN.alarmBeruntun} berturut-turut atau ${LH.LH_BAWAAN.alarmDalam} dari ${LH.LH_BAWAAN.alarmJendela} malam — bunyi di lonceng & Dasbor owner.</div>`;
  }
  // paket P6 (A119 + A82): kartu SELISIH LACI — alarm berulang, batang 7 / 30 malam (lebih ke atas, kurang ke bawah), per orang yang menghitung, dan malam yang masih
  // "dicari" dengan isian penjelasan susulan. Angka = dokumen tutupHari apa adanya (laci-logika); tidak ada rumus uang baru.
  function kartuSelisih(s) {
    let L, T, J, O, P, D; try { const k = kini(); L = LH.lhAlarm(k); T = LH.lhTren(k, s.lhTren ? LH.LH_TREN : 7); J = LH.lhPerluJelas(k); O = LH.lhPerOrang(k, LH.LH_TREN); P = LH.lhPerPenjaga(k, LH.LH_TREN); D = LH.lhMalam(k).filter((m) => m.penjelasan).slice(0, 3); }
    catch (e) { return h`<div class="kartu" data-k="lh-galat"><div class="ket awas-teks">Selisih laci gagal dihitung: ${String((e && e.message) || e)}</div></div>`; }
    if (!T.n) return '';
    const maks = Math.max(1, ...T.malam.map((m) => Math.abs(m.selisih || 0))); const lebar = 100 / T.n;
    const batang = T.malam.map((m, i) => { const v = m.selisih || 0; const t = m.selisih === null ? 1.5 : Math.max(1.5, Math.abs(v) / maks * 46); const atas = v >= 0;
      return '<rect class="lh-b ' + (m.selisih === null ? 'tanpa' : m.lewat ? (v > 0 ? 'lebih' : 'kurang') : 'maaf') + (atas ? ' atas' : ' bawah') + '" style="--i:' + i + '" x="' + (i * lebar + lebar * 0.15).toFixed(2) + '" y="' + (atas ? 50 - t : 50).toFixed(2) + '" width="' + (lebar * 0.7).toFixed(2) + '" height="' + t.toFixed(2) + '"><title>' + tanggalPendek(m.tanggal) + ' · ' + (m.selisih === null ? 'tidak dihitung' : m.selisih === 0 ? 'pas' : (v > 0 ? 'lebih ' : 'kurang ') + RP(Math.abs(v))) + '</title></rect>'; }).join('');
    const svg = '<svg class="lh-bilah" viewBox="0 0 100 100" preserveAspectRatio="none" role="img" aria-label="Selisih laci per malam"><line class="lh-garis" x1="0" y1="50" x2="100" y2="50"></line>' + batang + '</svg>';
    const J0 = s.lhJelas || null;
    return h`<div class="kartu platina" data-k="lh-selisih" style="gap: 6px;"><div class="label">Selisih laci · ${T.n} malam terakhir</div>
      <div class="pita-info ${L.nyala ? 'awas' : 'emas'}" data-k="lh-alarm">${L.nyala ? 'ALARM · ' : ''}${L.kalimat}</div>
      ${mentah(svg)}
      <div class="ket" style="font-size: 10.5px; display: flex; justify-content: space-between;" data-k="lh-sumbu"><span>${tanggalPendek(T.dari)}</span><span>atas = lebih · bawah = kurang · abu = dimaafkan</span><span>${tanggalPendek(T.sampai)}</span></div>
      <div class="ket" style="font-size: 11px;" data-k="lh-ringkas">${T.nLewat} dari ${T.n} malam lewat batas ${RP(T.maaf)}${T.lebih ? ' · lebih ' + RP(T.lebih) : ''}${T.kurang ? ' · kurang ' + RP(-T.kurang) : ''}${T.rataAbs !== null ? ' · rata-rata ±' + RP(T.rataAbs) : ''}${T.nTanpa ? ' · ' + T.nTanpa + ' malam tanpa selisih (patokan belum ada)' : ''}</div>
      <div class="kaca-btn kecil" data-aksi="lhTrenGanti" data-k="lh-tren-ganti" style="align-self: flex-start;">${s.lhTren ? 'Tampilkan 7 malam' : 'Tampilkan ' + LH.LH_TREN + ' malam'}</div>
      ${O.length ? h`<div class="label" style="font-size: 9.5px;">Per orang yang menghitung · ${LH.LH_TREN} malam</div>${O.map((x, i) => h`<div class="th-baris" data-k="lh-orang-${i}"><span>${x.nama} · ${x.n} malam · ${x.nLewat} berselisih</span><span class="ket ${x.nLewat ? 'awas-teks' : ''}" style="font-size: 11px; text-align: right;">${x.nLewat ? [x.lebih ? 'lebih ' + RP(x.lebih) : '', x.kurang ? 'kurang ' + RP(-x.kurang) : ''].filter(Boolean).join(' · ') : 'pas'}</span></div>`)}` : ''}
      ${blokPerPenjaga(P)}
      ${J.length ? h`<div class="label" style="font-size: 9.5px;" data-k="lh-jelas-l">Belum dijelaskan · ${J.length} malam</div>${J.map((m) => h`<div class="ug-baris dua tunggu" data-k="lh-jelas-${m.tanggal}"><div style="min-width: 0;"><div>${tanggalPendek(m.tanggal)} · <b>${m.selisih > 0 ? 'lebih ' : 'kurang '}${RP(Math.abs(m.selisih))}</b></div><div class="k2">${m.alasan || 'dicari'}${m.catatanTablet ? ' · catatan ' + m.penghitung + ': ' + m.catatanTablet : ''}</div>
          ${J0 && J0.tanggal === m.tanggal ? h`<div style="display: flex; gap: 6px; margin-top: 4px;"><input class="ketik-nama" type="text" placeholder="sebabnya ketemu: …" value="${J0.teks}" data-ketik="lhJelasKetik"><div class="kaca-btn kecil aktif emas" data-aksi="lhJelasSimpan">simpan</div></div>` : ''}</div>
        <div class="kaca-btn kecil" data-aksi="lhJelasBuka" data-t="${m.tanggal}">${J0 && J0.tanggal === m.tanggal ? 'batal' : 'Tulis penjelasan'}</div></div>`)}` : ''}
      ${D.length ? h`<div class="label" style="font-size: 9.5px;">Sudah dijelaskan</div>${D.map((m) => h`<div class="ket" style="font-size: 11px;" data-k="lh-sudah-${m.tanggal}">${tanggalPendek(m.tanggal)} · ${m.selisih > 0 ? 'lebih ' : 'kurang '}${RP(Math.abs(m.selisih || 0))} — ${m.penjelasan.teks} <span class="ket">(${tanggalPendek(m.penjelasan.tanggal)} ${m.penjelasan.jam})</span></div>`)}` : ''}
      <div class="ket" style="font-size: 10.5px;">Malam = hari yang ditutup. Angka alarm diatur di Atur sisihan laba, uang kembalian & selisih.</div></div>`;
  }
  // owner 18 Des 2026 (pisahkan kasir per orang, "hitung saat tutup"): siapa yang menghitung laci malam ini — pilihan = orang di tablet (aktif) + Owner. Wajib
  // bila owner sudah mengatur daftar orang; hitungan dari tablet sudah bernama (dariTablet.oleh), jadi tidak ditanya. Tanpa daftar orang = seperti dulu.
  function blokPenghitung(d, H) {
    const N = namaPenghitung(); if (!N.length || H.tablet) return '';
    return h`<div class="label" style="font-size: 9.5px;" data-k="td-penghitung-l">Yang menghitung laci</div><div class="ug-deret">${N.map((n) => h`<div class="seg ${d.dihitungOleh === n ? 'aktif' : ''}" data-aksi="tdPenghitung" data-a="${n}" data-k="td-penghitung-${n}">${n}</div>`)}</div>`;
  }
  // owner 18 Des 2026 (pisahkan kasir per orang): selisih per PENJAGA = orang yang mencatat jualnya (PIN di HP kasir darurat / tablet, Owner di perangkat owner).
  // Malam yang hanya dicatat satu orang = selisihnya miliknya; malam bergantian (waktu salat) disebut bersama + nota & omzet tiap orang — petunjuk, bukan bukti.
  function blokPerPenjaga(P) {
    if (!P || !P.orang.length) return '';
    const sel = (v) => (v > 0 ? 'lebih ' + RP(v) : v < 0 ? 'kurang ' + RP(-v) : 'pas');
    return h`<div class="label" style="font-size: 9.5px;" data-k="lh-penjaga-l">Per penjaga (yang mencatat jual) · ${P.n} malam</div>${P.orang.map((x, i) => h`<div class="th-baris" data-k="lh-penjaga-${i}"><span>${x.nama} · ${x.nota} nota · ${x.malam} malam${x.bersama ? ' (' + x.bersama + ' bergantian)' : ''}</span><span class="ket ${x.lewatSendiri ? 'awas-teks' : ''}" style="font-size: 11px; text-align: right;">${x.sendiri ? x.sendiri + ' malam sendiri: ' + sel(x.selisihSendiri) : 'tidak pernah sendiri'}</span></div>`)}
      ${P.bersama.length ? h`<div class="ket" style="font-size: 10.5px;" data-k="lh-penjaga-bersama">Malam bergantian (laci dihitung sekali, selisih tidak bisa dibagi): ${P.bersama.slice(0, 5).map((m) => tanggalPendek(m.tanggal) + ' ' + (m.selisih === null ? 'tanpa patokan' : sel(m.selisih)) + ' — ' + m.penjaga.map((x) => x.nama + ' ' + x.nota + ' nota').join(', ')).join(' · ')}${P.bersama.length > 5 ? ' · +' + (P.bersama.length - 5) + ' malam lagi' : ''}</div>` : ''}`;
  }
  // K31: lembar yang sudah tertutup dengan uang hari baru dipisah — laci dihitung (fisik) = laci hari itu + uang hari baru; barisnya disebut
  function tdBarisTertutup(sudah, rows) {
    const B = sudah.hariBaru; if (!B || !(B.pilih === 'sekarang' || B.pilih === 'tablet') || !(Number(B.n) > 0)) return rows; const net = Number(B.net) || 0;
    const r = rows.map((x) => x.slice()); r[0][1] = RP(sudah.laci + net); r.splice(1, 0, ['Uang hari baru dipisah (00.00–' + (B.jam || '') + ', ' + B.n + ' catatan)', (net < 0 ? '+' : '−') + RP(Math.abs(net))]);
    r[r.length - 1][0] = 'Tinggal di laci · tanpa uang hari baru'; return r;
  }
  function gambarTutup(s, L) {
    const d = draf(); const H = TD.hitungTutup(d, kini()); const R = H.R; const sudah = R.sudah && !s.koreksi ? TD.bacaTutup(R.sudah) : null; const stT = (k) => H.status.find((x) => x.id === k).st;
    const cap = (k) => h`<span class="th-cap ${stT(k)}">${stT(k)}</span>`;
    const sobek = (no, judul, k, isi) => h`<div class="th-sobek"></div><div class="th-blok" data-k="blok-${k}"><div class="kepala"><span class="label">${no} · ${judul}</span>${cap(k)}</div>${isi}</div>`;
    const tandai = (k, label) => h`<div class="utama ${stT(k) === 'beres' ? 'redup' : ''}" data-aksi="tdLangkah" data-k-langkah="${k}" data-st="beres">${stT(k) === 'beres' ? (k === 'amankan' && H.amankanTetap ? '✓ Sudah dipindah di tablet ' + RP(H.amankanTetap) : '✓ ' + label + ' — ketuk untuk membuka lagi') : label}</div>${k !== 'laci' && stT(k) !== 'beres' ? h`<div class="kaca-btn kecil putus" data-aksi="tdLangkah" data-k-langkah="${k}" data-st="lewat" style="align-self: flex-start;">${stT(k) === 'dilewati' ? 'dilewati malam ini — ketuk untuk kerjakan' : 'Lewati malam ini — tetap tertulis di rekap'}</div>` : ''}`;
    const laci = h`<div>${pitaHitungTablet(s, d, H, false)}${H.A.pecahan.map((p) => h`<div class="th-pecah" data-k="pc-${p}"><span>${RP(p)}</span><span class="step"><span data-aksi="tdPecahan" data-p="${p}" data-arah="-1">−</span><input class="ketik-nama" type="text" inputmode="numeric" value="${d.lembar[p] || 0}" data-ketik="tdPecahanKetik" data-p="${p}"><span data-aksi="tdPecahan" data-p="${p}" data-arah="1">+</span></span><span class="jm">${RP(p * (Number(d.lembar[p]) || 0))}</span></div>`)}
        <div class="th-pecah"><span>Koin & receh</span><input class="ketik-nama" type="text" inputmode="numeric" value="${d.receh || ''}" placeholder="0" data-ketik="tdReceh" style="width: 100px;"><span class="jm"></span></div></div>
      <div class="th-baris jumlah"><span>Dihitung</span><span class="n" style="font-size: 18px;" data-gulir="${H.hitung}">${RP(H.hitung)}</span></div>${blokHariBaru(d, H)}
      <div class="ket" style="font-size: 11px; cursor: pointer; text-decoration: underline;" data-aksi="tdRumus">${s.bukaRumus ? 'sembunyikan hitungannya' : (H.RL.ada ? 'seharusnya ' + RP(H.seharusnya) + ' · lihat hitungannya ›' : 'seharusnya belum bisa dihitung (titik kas belum ada) ›')}</div>
      ${s.bukaRumus && H.RL.ada ? h`<div data-k="rumus">${H.RL.baris.map((b, i) => h`<div class="th-baris" data-k="rm-${i}"><span>${b.nama}</span><span class="n">${b.arah === 0 ? '' : b.arah > 0 ? '+' : '−'}${RP(b.n)}</span></div>`)}<div class="th-baris jumlah"><span>Seharusnya ada di laci</span><span class="n">${RP(H.seharusnya)}</span></div><div class="ket" style="font-size: 10.5px;">Dari gerakan kas mesin yang menyentuh laci (uang keluar yang dari brankas/rekening tidak ikut).</div></div>` : s.bukaRumus ? h`<div class="pita-info">Titik kas belum disetel di perangkat ini. Malam ini hitungan laci jadi patokan pertama — selisih tidak bisa ditanya, dan itu bukan berarti cocok.</div>` : ''}
      <div class="pita-info ${H.perluAlasan ? 'awas' : 'emas'}">${H.selisihTeks}</div>
      ${H.perluAlasan || (H.hitung > 0 && H.selisih === null) ? h`<div class="ug-deret">${H.A.alasan.map((a) => h`<div class="seg ${d.alasan === a ? 'aktif' : ''}" data-aksi="tdAlasan" data-a="${a}">${a}</div>`)}</div>` : ''}
      ${H.perluAlasan ? alasanBebas(d, H) : ''}
      ${blokPenghitung(d, H)}
      ${tandai('laci', H.tolakLaci || 'LACI SUDAH DIHITUNG · ' + RP(H.hitung))}`;
    const rek = h`<div>${R.qrisNota.map((q) => h`<div class="th-baris" data-k="q-${q.id}"><span>${q.jam} · ${RP(q.n)}${q.ket ? ' · ' + q.ket : ''}</span><span class="ket" style="font-size: 11px;">${q.mdr ? '−' + RP(q.mdr) : 'bebas potongan'}</span></div>`)}${R.qrisNota.length ? '' : h`<div class="ket">Tidak ada pembayaran QRIS hari ini.</div>`}</div>
      <div class="th-baris"><span>Dibayar pembeli lewat QRIS</span><span class="n">${RP(R.qris)}</span></div><div class="th-baris"><span>Potongan QRIS (MDR) · perkiraan</span><span class="n">−${RP(R.mdrKira)}</span></div><div class="th-baris jumlah"><span>Seharusnya masuk rekening</span><span class="n" style="font-size: 18px;">${RP(R.qris - R.mdrKira)}</span></div>
      <div class="ket" style="font-size: 10.5px;">${H.A.mdrTeks}. Potongan ini biaya toko.</div>
      <div class="ug-tiga">${[['belum', 'Belum masuk'], ['beda', 'Jumlahnya beda'], ['sudah', 'Sudah masuk']].map(([id, nm]) => h`<div class="kaca-btn ${d.rekPilih === id ? 'aktif' : ''}" data-aksi="tdRek" data-p="${id}" style="font-size: 11.5px;">${nm}</div>`)}</div>
      ${d.rekPilih === 'beda' ? h`<div><div class="label" style="font-size: 9.5px;">Berapa yang benar-benar masuk rekening?</div><input class="ketik-nama" type="text" inputmode="numeric" placeholder="jumlah yang masuk" value="${d.rekNyata}" data-ketik="tdRekKetik">${H.rekNyata !== null && !H.tolakRek ? h`<div class="ket" style="font-size: 11px;">Potongan sebenarnya ${RP(R.qris - H.rekNyata)} (perkiraan ${RP(R.mdrKira)}) · masuk biaya toko · laba hari ini ikut berubah</div>` : H.tolakRek ? h`<div class="ket awas-teks" style="font-size: 11px;">${H.tolakRek}</div>` : ''}</div>` : ''}
      <div class="ket" style="font-size: 11px;">${H.rekCatatan}</div>${tandai('rekening', d.rekPilih ? 'UANG QRIS DIPERIKSA' : 'pilih dulu: belum · beda · sudah masuk')}`;
    const sisih = h`<div class="th-baris"><span>Laba hari ini${H.mdrDicatat ? ' · sudah dipotong MDR' : ' · MDR perkiraan dipotong'}</span><span class="n">${RP(H.labaHari)}</span></div><div class="ket" style="font-size: 11px; cursor: pointer; text-decoration: underline;" data-aksi="tdSisihSaran">Saran ${H.A.persenSisih} % dari laba hari ini = ${RP(H.saranSisih)}${d.sisih === null ? ' (dipakai)' : ''}</div>
      <input class="ketik-nama" type="text" inputmode="numeric" placeholder="saran ${RP(H.saranSisih)}" value="${d.sisih === null ? '' : d.sisih}" data-ketik="tdSisih"><div class="ug-arti"><b>Sisihkan laba</b> — laci berkurang ${RP(H.sisihN)} · amplop laba bertambah ${RP(H.sisihN)} · jumlah uang toko tidak berubah${H.sisihLama ? ' · malam ini sudah disisihkan ' + RP(H.sisihLama) : ''}</div>${tandai('sisih', H.tolakSisih || 'SISIHKAN ' + RP(H.sisihN) + ' ke amplop laba')}`;
    const timbang = h`<div>${H.timbang.length ? H.timbang.map((m) => h`<div class="th-timb" data-k="tb-${m.merk}"><div><div style="font-weight: 600;">${m.merk} · ${m.nyata === null ? 'belum' : KG(m.nyata)}</div><div class="ket ${m.beda !== 0 ? 'awas-teks' : ''}" style="font-size: 10.5px;">catatan ${KG(m.sistem)} · keluar hari ini ${KG(m.keluar)}${m.kgHariBaruAda ? (m.kgHariBaru ? ' · ' + KG(m.kgHariBaru) + ' terjual sesudah 00.00 sudah dikurangkan' : ' · ' + KG(m.kgHariBaruAda) + ' terjual sesudah 00.00 (belum dikurangkan)') : ''} · ${m.teks}${m.rp ? ' (' + RP(m.rp) + ')' : ''}</div></div><div style="display: flex; gap: 6px; align-items: center;"><div class="kaca-btn kecil ${m.nyata !== null && m.beda === 0 ? 'aktif' : ''}" data-aksi="tdTimbangCocok" data-merk="${m.merk}" data-sistem="${m.sistem}">Cocok</div><input class="ketik-nama" type="text" inputmode="decimal" placeholder="kg" value="${d.timbang[m.merk] || ''}" data-ketik="tdTimbang" data-merk="${m.merk}"></div></div>`) : h`<div class="ket">Tidak ada beras karung/literan yang keluar hari ini (kemasan jadi tidak ditimbang di sini) — tidak ada yang perlu ditimbang.</div>`}</div>
      ${blokKgTablet(d, H)}<div class="ket" style="font-size: 11px;">${H.belumTimbang ? 'Tiga barang yang paling laku hari ini. Yang beda dicatat sebagai penyesuaian stok (masuk susut laba), bukan dihapus diam-diam.' : H.bedaTimbang === 0 ? 'Semua cocok dengan catatan.' : 'Selisih timbang ' + KG(H.bedaTimbang) + ' akan dicatat sebagai penyesuaian stok.'}</div>${H.timbang.length ? tandai('timbang', H.belumTimbang ? H.belumTimbang + ' barang belum ditimbang' : 'CATAT HASIL TIMBANG') : ''}`;
    // K33 (owner 2 Des 2026, butir TH-7): isian "tinggal di laci malam ini" — kosong = setelan kembalian; hanya malam ini (setelan tidak berubah, tablet tetap
    // memakai setelan). Tidak tampil bila uangnya sudah dipindah di tablet (amankanTetap): jumlah itu fakta, isian tidak berlaku.
    // Sanggahan K33: tutup ulang di malam yang sama — isian kosong = isian tutup tadi (H.tinggalBawaan), bukan setelan; petunjuknya menyebut angka & jam tutupnya.
    const tadi = H.tinggalBawaan !== null && H.tinggalBawaan !== undefined ? 'isian tadi malam ini ' + RP(H.tinggalBawaan) + ' (tutup jam ' + String((H.R.sudah && H.R.sudah.jam) || '') + ')' : '';
    const tinggalIsian = H.amankanTetap ? '' : h`<div data-k="td-tinggal"><div class="label" style="font-size: 9.5px;">Tinggal di laci malam ini</div><input class="ketik-nama" type="text" inputmode="numeric" placeholder="${tadi ? 'tadi malam ini ' + RP(H.tinggalBawaan) : 'setelan kembalian ' + RP(H.A.kembalian)}" value="${d.tinggal === null || d.tinggal === undefined ? '' : d.tinggal}" data-ketik="tdTinggal" data-k="td-tinggal-ketik"><div class="ket ${H.tolakTinggal ? 'awas-teks' : ''}" style="font-size: 11px;" data-k="td-tinggal-ket">${H.tolakTinggal || (H.tinggalDiminta !== null ? 'Hanya malam ini — setelan kembalian ' + RP(H.A.kembalian) + ' tidak berubah' : tadi ? 'Kosong = ' + tadi + ' · setelan kembalian ' + RP(H.A.kembalian) + ' tidak berubah' : 'Kosong = setelan kembalian ' + RP(H.A.kembalian) + ' · isi bila malam ini mau meninggalkan jumlah lain (hanya malam ini)')}</div></div>`;
    // Sanggahan K33: isian ditolak = jumlah yang dipindah BELUM BISA DIHITUNG — jangan menulis rencana dari isian yang ditolak maupun dari setelan.
    const amankanBelum = !!H.tolakTinggal;
    const amankan = h`<div class="th-baris"><span>Dipindah ke brankas</span><span class="n" style="font-size: 18px;">${amankanBelum ? '—' : RP(H.amankanN)}</span></div>${tinggalIsian}<div class="ug-arti">${amankanBelum ? h`<b>Amankan laci</b> — belum bisa dihitung: betulkan isian tinggal di laci dulu, atau kosongkan` : h`<b>Amankan laci</b> — laci tinggal ${RP(H.tinggal)} untuk kembalian besok · brankas bertambah ${RP(H.amankanN)} · jumlah uang toko tidak berubah`}${H.amankanLama ? ' · malam ini sudah diamankan ' + RP(H.amankanLama) : ''}</div>${tandai('amankan', H.tolakAman || 'PINDAHKAN ' + RP(H.amankanN) + ' ke brankas')}`;
    const rekap = h`<div>${TD.rekapTutup(H).map((r, i) => h`<div class="th-baris ${r.kelas}" data-k="rk-${i}"><span>${r.a}</span><span class="n">${r.b}</span></div>`)}</div>
      ${H.dilewati.length && H.status[0].st === 'beres' ? h`<div class="pita-info awas">Tidak dikerjakan malam ini: ${H.dilewati.join(' · ')}. Ini ikut tertulis di rekap.</div>` : ''}
      ${R.rapikan || R.darurat ? h`<div class="pita-info awas">Menggantung: ${R.rapikan ? R.rapikan + ' penjualan kasir perlu dirapikan' : ''}${R.rapikan && R.darurat ? ' · ' : ''}${R.darurat ? R.darurat + ' karcis darurat belum dirinci' : ''} — dirinci dari layar Jual (pita karcis kasir). Ikut tertulis di catatan tutup.</div>` : ''}
      <div class="utama ${H.tolakTutup ? 'redup' : ''}" data-aksi="tdTutup">${H.tolakTutup || (s.yakinUlang ? 'KETUK SEKALI LAGI · tutup ulang hari ini' : s.koreksi ? 'TUTUP ULANG HARI INI (koreksi)' : 'TUTUP HARI INI')}</div>`;
    // Putaran 39 (owner 29 Sep e): KARTU 'Cek wadah' — bukan langkah LANGKAH_TUTUP (rekap & indeksnya tidak bergeser); per wadah aktif: nama · buku ±kg · sudah/BELUM dicek · tiga tombol.
    const CW = WB.wbCekHari(isoTutup()); const cwAktif = CW.daftar.filter((x) => x.aktif); const cwDicek = cwAktif.filter((x) => x.dicek).length; const tbCek = tombolAkun(opsi.akun ? opsi.akun() : null, 'isiUlang');
    const cwTombol = (x, [id, nm]) => (!tbCek.boleh ? h`<div class="kaca-btn mati" data-aksi="tombolMati" data-kal="${tbCek.kalimat}">${nm}</div>`
      : id === 'kosong' && s.cekYakin && s.cekYakin.W === x.W ? h`<div class="kaca-btn aktif awas" data-aksi="tdCek" data-w="${x.W}" data-hasil="kosong">KETUK LAGI · ±${KG(s.cekYakin.kg)}</div>`
      : h`<div class="kaca-btn ${x.dicek && x.hasil === id ? 'aktif' : ''}" data-aksi="tdCek" data-w="${x.W}" data-hasil="${id}">${x.dicek && x.hasil === id ? '✓ ' + nm : nm}</div>`);
    const cekWadah = h`<div class="th-sobek"></div><div class="th-blok" data-k="blok-cek"><div class="kepala"><span class="label">Cek wadah</span><span class="th-cap ${cwAktif.length && cwDicek === cwAktif.length ? 'beres' : cwAktif.length ? 'awas' : ''}">${cwDicek} dari ${cwAktif.length} wadah sudah dicek</span></div>
      ${cwAktif.map((x) => h`<div class="cw-baris ${x.dicek ? 'dicek' : ''}" data-k="cw-${CW.daftar.indexOf(x)}"><div class="cw-atas"><span>${x.no} · ${x.W}</span><span class="n ${x.bukuKg < -0.004 ? 'awas-teks' : ''}">${x.bukuKg < -0.004 ? 'buku MINUS ' + KG(Math.abs(x.bukuKg)) : 'buku ±' + KG(x.bukuKg)}</span></div>
        <div class="ket ${x.dicek ? '' : 'awas-teks'}" style="font-size: 10.5px;">${x.dicek ? 'dicek ' + x.jam + (x.oleh ? ' oleh ' + x.oleh : '') + ' · ' + x.hasilTeks + (x.hasil === 'kosong' && x.bukuSaatCek ? ' · ' + KG(x.bukuSaatCek) + ' disisihkan ke karung wadah' : '') : 'BELUM dicek malam ini'}</div>
        ${x.dicek && x.hasil === 'lupa' ? h`<div class="kaca-btn kecil emas" data-aksi="tdCekKeStok" style="align-self: flex-start;">Catat isi ulangnya sekarang · Stok › Wadah literan ›</div>` : ''}
        ${s.cekYakin && s.cekYakin.W === x.W ? h`<div class="pita-info awas" data-k="cw-yakin">Wadah ${x.W} dikosongkan? ${s.cekYakin.kg > 0 ? 'Seluruh isi menurut buku (±' + KG(s.cekYakin.kg) + ') disisihkan ke karung wadahnya tanpa timbang, kotak jadi 0.' : 'Menurut buku kotaknya sudah kosong — tidak ada yang disisihkan, hanya dicatat "dikosongkan".'} Ketuk "KETUK LAGI" untuk mencatat, atau <span data-aksi="tdCekBatal" style="text-decoration: underline; cursor: pointer;">batal</span>.</div>` : ''}
        <div class="cw-aksi">${WB.WB_CEK.map((c) => cwTombol(x, c))}</div></div>`)}
      ${!cwAktif.length ? h`<div class="ket">Belum ada wadah yang punya buku sendiri — aktifkan lewat Stok › Wadah literan (daftar aktivasi). Sampai itu, isi kotak dicocokkan lewat Stok › Cocokkan.</div>` : ''}
      <div class="ket" style="font-size: 10.5px;">${cwAktif.length ? (CW.belum.length ? 'Belum dicek: ' + CW.belum.join(', ') + ' — tidak menahan tutup hari, hanya disebut di sini.' : 'Semua wadah aktif sudah dicek malam ini.') : ''}${CW.daftar.length > cwAktif.length ? (cwAktif.length ? ' ' : '') + (CW.daftar.length - cwAktif.length) + ' wadah lain belum punya buku sendiri.' : ''} Sesuai = isi kotak sama dengan buku · Lupa isi ulang = tuangannya belum dicatat (catat sesudah ini) · Dikosongkan = seluruh isi disisihkan ke karung wadah tanpa timbang.</div></div>`;
    const kertasIsi = [sobek('1', 'Uang di laci', 'laci', laci), sobek('2', 'Uang QRIS', 'rekening', rek), sobek('3', 'Sisihkan laba', 'sisih', sisih), sobek('4', 'Timbang cepat', 'timbang', timbang), cekWadah, sobek('5', 'Amankan laci', 'amankan', amankan), sobek('6', 'Rekap', 'rekap', rekap)];
    const kop = h`<div class="kop">TOKO BERAS M.IQBAL<br>LEMBAR TUTUP HARI<br>${tanggalPendek(isoTutup())}</div>`;
    const tertutup = sudah ? h`<div class="th-kertas" data-k="tertutup">${kop}<div class="pita-info emas"><span class="th-cap beres">ditutup</span> ${tanggalPendek(isoTutup())} pukul ${sudah.jam}${sudah.oleh ? ' oleh ' + sudah.oleh : ''}${sudah.nKoreksi ? ' · ' + sudah.nKoreksi + ' koreksi' : ''}${sudah.sistemBaru ? '' : ' · dari sistem lama'}${sudah.tablet ? ' · laci dihitung ' + (sudah.tablet.oleh || 'tablet') + ' ' + (sudah.tablet.jam || '') : ''}</div>${pitaHitungTablet(s, d, H, true)}
        ${tdBarisTertutup(sudah, [['Laci dihitung', RP(sudah.laci)], ['Selisih laci', sudah.selisih === null || sudah.selisih === undefined ? 'tidak bisa dihitung' : sudah.selisih === 0 ? 'pas' : RP(sudah.selisih) + (sudah.alasan ? ' · ' + sudah.alasan : '')], ['Disisihkan ke amplop laba', RP(sudah.sisih)], ['Diamankan ke brankas', RP(sudah.amankan)], ['Potongan QRIS jadi biaya', RP(sudah.mdr)], ['Laba hari ini', sudah.laba === undefined ? '—' : RP(sudah.laba)], ['Tinggal di laci', RP(sudah.laciAkhir)]]).map((r, i) => h`<div class="th-baris" data-k="st-${i}"><span>${r[0]}</span><span class="n">${r[1]}</span></div>`)}
        ${sudah.tablet && Array.isArray(sudah.tablet.dikeluarkan) && sudah.tablet.dikeluarkan.length ? h`<div class="ket" style="font-size: 10.5px;" data-k="st-dikeluarkan">Ditandai owner "terjadi sebelum dihitung" (tidak ditambahkan ke laci): ${sudah.tablet.dikeluarkan.map((x) => (x.jam || '') + ' ' + (x.jenis || 'catatan') + ' ' + ((Number(x.n) || 0) < 0 ? '−' : '+') + RP(Math.abs(Number(x.n) || 0))).join(' · ')}.</div>` : ''}
        ${sudah.tinggalDiminta !== null ? h`<div class="ket" style="font-size: 10.5px;" data-k="st-tinggal">Laci ditinggal ${RP(sudah.tinggalDiminta)} malam itu (isian owner malam itu, bukan setelan kembalian — setelannya tidak diubah).</div>` : ''}
        ${sudah.dilewati.length ? h`<div class="pita-info awas">Tidak dikerjakan malam itu: ${sudah.dilewati.join(' · ')}</div>` : ''}
        <div class="ug-tiga"><div class="kaca-btn" data-aksi="tdCetak">Cetak rekap</div><div class="kaca-btn aktif" data-aksi="tdWa">Kirim WA</div><div class="kaca-btn putus" data-aksi="tdKoreksi">Tutup ulang (koreksi)</div></div><div class="ket" style="font-size: 10.5px;">Sesudah ditutup, perubahan hanya lewat tutup ulang — catatan lama turun ke riwayat, tidak hilang.</div>${cekWadah}</div>` : null;
    const riw = TD.riwayatTutup(7).filter((r) => r.tanggal !== isoTutup()); const riwayat = riw.length ? h`<div class="kartu platina" data-k="riwayat" style="gap: 2px;"><div class="label">Malam-malam sebelumnya</div>${riw.map((r) => h`<div class="ug-baris dua" data-k="rw-${r.tanggal}"><div><div>${tanggalPendek(r.tanggal)} · ${r.jam}${r.sistemBaru ? '' : h`<span class="ug-cap">sistem lama</span>`}</div><div class="k2">laci ${RP(r.laci)} · ${r.selisih === null || r.selisih === undefined ? 'selisih tidak dihitung' : r.selisih === 0 ? 'pas' : 'selisih ' + RP(r.selisih)}${r.sisih ? ' · amplop +' + RP(r.sisih) : ''}${r.amankan ? ' · brankas +' + RP(r.amankan) : ''}</div></div><div class="n">${RP(r.laciAkhir)}</div></div>`)}</div>` : '';
    const selisihK = kartuSelisih(s);   // paket P6 (owner 27 Nov 2026, A119 + A82)
    const atur = s.aturT ? h`<div class="kartu" data-k="atur-t" style="gap: 8px;"><div class="label">Aturan tutup hari · angka owner</div><div class="ps-form tiga"><div><div class="ket">Persen laba disisihkan</div><input class="ketik-nama" type="text" inputmode="numeric" value="${s.aturT.persenSisih}" data-ketik="tdAturKetik" data-kolom="persenSisih"></div><div><div class="ket">Uang kembalian di laci</div><input class="ketik-nama" type="text" inputmode="numeric" value="${s.aturT.kembalian}" data-ketik="tdAturKetik" data-kolom="kembalian"></div><div><div class="ket">Selisih yang dimaafkan</div><input class="ketik-nama" type="text" inputmode="numeric" value="${s.aturT.maafSelisih}" data-ketik="tdAturKetik" data-kolom="maafSelisih"></div></div>
        ${daftarAtur('Alasan selisih', s.aturT.alasan, 'tdAturKetik', 'tdAturTambah', 'tdAturLepas', 'alasan', '', 'mis. Uang rusak')}
        ${aturAlarm(s.aturT)}<div class="ket">Potongan QRIS (tarif & batas bebas) diatur di Harga & Pemasok → Katalog → Atur (satu angka untuk Belah harga & Tutup hari).</div>
        <div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAturT">batal</div><div class="kaca-btn aktif emas" data-aksi="simpanAturT">SIMPAN ATURAN</div></div></div>`
      : h`<div class="kaca-btn kecil" data-aksi="bukaAturT" style="align-self: flex-start;">Atur sisihan laba, uang kembalian & selisih · ${H.A.dariOwner ? 'diatur owner' : 'bawaan'} ›</div>`;
    const kaki = h`<div class="ug-kaki">Hanya menghitung laci yang wajib; yang dilewati diakui di rekap. Cek wadah ditulis saat itu juga per wadah (bukan bagian tutup hari — belum semua dicek tidak menahan tutup). Semua langkah ditulis sekaligus saat "Tutup hari": catatan penutupan (bentuk sistem lama), sisihan amplop, potongan QRIS jadi biaya, timbang jadi penyesuaian stok, amankan jadi pindah uang, dan titik kas maju ke malam ini.</div>`;
    if (tertutup) { if (L === 'hp') return h`<section data-k="k5">${tertutup}${riwayat}${selisihK}${atur}${kaki}</section>`; return h`<section data-k="k5"><div class="ug-grid tablet"><div class="ug-kolom">${tertutup}${kaki}</div><div class="ug-kolom">${riwayat}${selisihK}${atur}</div></div></section>`; }
    if (L === 'hp') return h`<section data-k="k5">${H.kalimatTanggal && !sudah ? h`<div class="pita-info emas" data-k="k5-lewat-malam">${H.kalimatTanggal}</div>` : ''}${H.titipan && H.titipan.kalimat ? h`<div class="pita-info awas" data-k="k5-titipan">${H.titipan.kalimat}</div>` : ''}${H.kalimatCod ? h`<div class="pita-info awas" data-k="k5-cod">${H.kalimatCod} — bukan uang laci; catat begitu uangnya pulang (Jual › Antar)</div>` : ''}${s.koreksi ? h`<div class="pita-info awas">Tutup ulang (koreksi) hari ini — <span data-aksi="tdKoreksi" style="text-decoration: underline; cursor: pointer;">batal, kembali ke catatan yang ada</span></div>` : ''}<div class="th-kertas" data-k="kertas">${kop}${kertasIsi}</div>${riwayat}${selisihK}${atur}${kaki}</section>`;
    if (L === 'tablet') return h`<section data-k="k5">${H.kalimatTanggal && !sudah ? h`<div class="pita-info emas" data-k="k5-lewat-malam">${H.kalimatTanggal}</div>` : ''}${H.titipan && H.titipan.kalimat ? h`<div class="pita-info awas" data-k="k5-titipan">${H.titipan.kalimat}</div>` : ''}${H.kalimatCod ? h`<div class="pita-info awas" data-k="k5-cod">${H.kalimatCod} — bukan uang laci; catat begitu uangnya pulang (Jual › Antar)</div>` : ''}${s.koreksi ? h`<div class="pita-info awas">Tutup ulang (koreksi) hari ini — <span data-aksi="tdKoreksi" style="text-decoration: underline; cursor: pointer;">batal</span></div>` : ''}<div class="ug-grid tablet" style="grid-template-columns: 1fr 1fr;"><div class="th-kertas" data-k="kertas1">${kop}${kertasIsi[0]}</div><div class="th-kertas" data-k="kertas2">${kertasIsi.slice(1)}</div></div>${riwayat}${selisihK}${atur}${kaki}</section>`;
    return h`<section data-k="k5">${H.kalimatTanggal && !sudah ? h`<div class="pita-info emas" data-k="k5-lewat-malam">${H.kalimatTanggal}</div>` : ''}${H.titipan && H.titipan.kalimat ? h`<div class="pita-info awas" data-k="k5-titipan">${H.titipan.kalimat}</div>` : ''}${H.kalimatCod ? h`<div class="pita-info awas" data-k="k5-cod">${H.kalimatCod} — bukan uang laci; catat begitu uangnya pulang (Jual › Antar)</div>` : ''}${s.koreksi ? h`<div class="pita-info awas">Tutup ulang (koreksi) hari ini — <span data-aksi="tdKoreksi" style="text-decoration: underline; cursor: pointer;">batal</span></div>` : ''}<div class="ug-grid mac tiga"><div class="th-kertas" data-k="kertas1">${kop}${kertasIsi[0]}</div><div class="th-kertas" data-k="kertas2">${kertasIsi.slice(1, 4)}</div><div class="th-kertas" data-k="kertas3">${kertasIsi.slice(4)}</div></div><div class="ug-grid tablet"><div class="ug-kolom">${riwayat}${selisihK}${kaki}</div><div class="ug-kolom">${atur}</div></div></section>`;
  }

  // ---------- KUNCI BULAN (putaran 25) — kartu di atas Tutup buku: bulan terkunci terakhir · daftar periksa bulan berikutnya · kunci (dua ketukan) · riwayat · buka
  function gambarKunci(s) {
    const Kd = KP.kpKeadaan(); const c = KP.kpCalon(kini()); const D = c ? KP.kpDaftarPeriksa(c, kini(), konteksKunci()) : null; const owner = !opsi.akun || !opsi.akun() || opsi.akun().jenis === 'owner';
    const tanda = (b) => (b.ok ? '✓' : b.blokir ? '⛔' : '!');
    const butir = D ? D.butir.map((b) => h`<div class="tb-cek ${b.ok ? 'ok' : 'tidak'}" data-k="kp-${b.id}"><span class="t">${tanda(b)}</span><div><div>${b.teks}</div><div class="k">${b.ket}</div>
        ${b.rincian.length ? h`<div class="k">${b.rincian.slice(0, 8).join(' · ')}${b.rincian.length > 8 ? ' · …' : ''}</div>` : ''}
        ${b.id === 'hari' && D.hari.length ? h`<div style="display: flex; flex-direction: column; gap: 4px; margin-top: 4px;">${D.hari.map((x) => { const p = putusanKunci(s)[x.iso] || null; return h`<div data-k="kph-${x.iso}"><div class="hg-pil"><span class="k" style="min-width: 88px;">${tanggalPendek(x.iso)}${x.adaJual ? ' · ' + x.nNota + ' nota' : ''}</span>${x.pilihan.map((j) => h`<div class="seg ${p && p.jenis === j ? 'aktif' : ''}" data-aksi="kpPutus" data-iso="${x.iso}" data-jenis="${j}">${j === 'libur' ? 'libur' : 'tidak ditutup — diterima apa adanya'}</div>`)}</div>
          ${p && p.jenis === 'diterima' ? h`<input class="ketik-nama" type="text" placeholder="alasan (wajib, min. 5 huruf)" value="${p.alasan || ''}" data-ketik="kpAlasanHari" data-tgl="${x.iso}">` : ''}</div>`; })}</div>` : ''}
        ${b.aksi.length ? h`<div class="hg-pil">${b.aksi.map((a) => h`<div class="seg ${s.kpYakinLupa === a.id ? 'aktif' : ''}" data-aksi="kpLupakan" data-id="${a.id}">${s.kpYakinLupa === a.id ? 'yakin: ' : ''}${a.label}</div>`)}</div>` : ''}</div>
      <div>${b.perluCentang ? h`<div class="kaca-btn kecil ${b.ok ? 'aktif' : ''}" data-aksi="kpCentang" data-id="${b.id}">${b.ok ? 'dicentang' : 'centang'}</div>` : ''}</div></div>`) : [];
    const kunci = !c ? h`<div class="ket">Semua bulan yang sudah lewat sudah terkunci.</div>`
      : h`<div class="label" style="font-size: 10px;">Daftar periksa ${KP.kpNama(c)}${Kd.sampai ? '' : ' (kunci pertama: bulan-bulan sebelumnya ikut terkunci)'}</div><div data-k="kp-butir">${butir}</div>
        <div class="utama ${!owner || !D.boleh ? 'redup' : ''}" data-aksi="kpKunci">${!owner ? 'hanya owner yang bisa mengunci' : !D.boleh ? D.belum + ' butir belum beres' + (D.blokir ? ' · ' + D.blokir + ' ⛔' : '') : s.kpSiap ? 'KETUK SEKALI LAGI · kunci ' + KP.kpNama(c) : 'KUNCI ' + KP.kpNama(c).toUpperCase()}</div>`;
    const riwayat = Kd.riwayat.length ? h`<div class="label" style="font-size: 10px;">Riwayat</div>${Kd.riwayat.slice(0, 12).map((r, i) => h`<div class="ug-baris" data-k="kpr-${i}"><div><div>${r.aksi === 'kunci' ? 'Dikunci' : 'DIBUKA'} · ${KP.kpNama(r.bulan)}</div><div class="k2">${String(r.pada || '').slice(0, 10)}${r.alasan ? ' · ' + r.alasan : ''}${r.potret && r.potret.omzet !== null ? ' · omzet ' + RP(r.potret.omzet) + ' · laba ' + RP(r.potret.labaBersih) : ''}</div></div></div>`)}` : '';
    const setor = Kd.sampai ? KP.kpSetoranBulan(Kd.sampai).length : 0;
    const buka = !Kd.sampai || !owner ? '' : s.kpBuka ? h`<div class="kartu ug-lembar" data-k="kp-buka" style="gap: 6px;"><div class="ket awas-teks">Membuka ${KP.kpNama(Kd.sampai)} membuat catatannya bisa diubah lagi. Hanya bulan terakhir, satu langkah mundur; alasannya tercatat di riwayat & jejak.</div>
        <input class="ketik-nama" type="text" placeholder="alasan membuka (wajib, min. 10 huruf)" value="${s.kpBuka.alasan}" data-ketik="kpBukaKetik" data-kolom="alasan">
        ${setor ? h`<div class="ket awas-teks">AWAS: ${KP.kpNama(Kd.sampai)} sudah punya ${setor} setoran pajak — angka yang sudah dilaporkan bisa bergeser. Ketik ulang nama bulannya:</div><input class="ketik-nama" type="text" placeholder="${KP.kpNama(Kd.sampai)}" value="${s.kpBuka.ketik}" data-ketik="kpBukaKetik" data-kolom="ketik">` : ''}
        <div class="tombol-baris"><div class="kaca-btn" data-aksi="kpBukaMulai">batal</div><div class="kaca-btn awas aktif" data-aksi="kpBukaSimpan">BUKA KUNCI ${KP.kpNama(Kd.sampai).toUpperCase()}</div></div></div>`
      : h`<div class="kaca-btn kecil awas" data-aksi="kpBukaMulai" style="align-self: flex-start;">Buka kunci ${KP.kpNama(Kd.sampai)}</div>`;
    const atur = !owner ? '' : s.kpAtur !== null ? h`<div class="ps-form dua" data-k="kp-atur"><input class="ketik-nama" type="text" inputmode="numeric" placeholder="hari" value="${s.kpAtur}" data-ketik="kpAturKetik"><div class="tombol-baris"><div class="kaca-btn" data-aksi="kpAturBuka">batal</div><div class="kaca-btn aktif emas" data-aksi="kpAturSimpan">SIMPAN TENGGANG</div></div></div>`
      : h`<div class="kaca-btn kecil" data-aksi="kpAturBuka" style="align-self: flex-start;">Atur tenggang (${Kd.tenggang} hari)</div>`;
    return h`<div class="kartu" data-k="kunci-bulan" style="gap: 8px;"><div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px;"><span class="label">Kunci bulan</span><span class="th-cap ${Kd.sampai ? 'beres' : ''}">${Kd.sampai ? 'terkunci s.d. ' + KP.kpNama(Kd.sampai) : 'belum ada yang terkunci'}</span></div>
      <div class="ket" style="font-size: 11.5px;">Bulan yang dikunci tidak bisa ditambah, diubah, atau dihapus siapa pun — termasuk owner, sistem lama, kasir darurat, dan tablet offline. Kesalahan yang ketahuan belakangan dibetulkan dengan catatan HARI INI (retur, cocokkan, bayar bon); catatan lama tidak disentuh.</div>
      ${kunci}${riwayat}${buka}${atur}</div>`;
  }

  // ---------- K6 · siap 2027: putusan per tanggal (g1) & perkiraan kuota Firestore
  function putusanG1(s, g) {
    const isi = (x) => (s.bkPutus[x.iso] !== undefined ? s.bkPutus[x.iso] : x.putusan ? x.putusan.alasan : '');
    return h`<div data-k="g1-putus" style="display: flex; flex-direction: column; gap: 4px; margin-top: 4px;"><div class="k">Tiap tanggal: <b>tidak ditutup — diterima apa adanya</b>, dengan alasan (min. 5 huruf). Tersimpan sungguhan (juga dari latihan) dan ikut berita acara; uang laci hari itu tetap tidak bisa dihitung ulang.</div>
      ${g.hari.map((x) => h`<div data-k="g1-${x.iso}"><div class="hg-pil"><span class="k" style="min-width: 110px;">${tanggalPendek(x.iso)} · ${x.nNota} nota</span>${x.putusan ? h`<span class="th-cap beres">diterima apa adanya${x.putusan.dari === 'kunci bulan' ? ' (kunci bulan)' : ''}</span>${x.putusan.dari === 'tutup buku' ? h`<div class="seg" data-aksi="bkPutusCabut" data-iso="${x.iso}">cabut</div>` : ''}` : h`<span class="th-cap">belum diputus</span>`}</div>
        ${x.putusan && x.putusan.dari === 'kunci bulan' ? h`<div class="k">${x.putusan.alasan}</div>` : h`<input class="ketik-nama" type="text" placeholder="alasan tidak ditutup (wajib, min. 5 huruf)" value="${isi(x)}" data-ketik="bkPutusKetik" data-tgl="${x.iso}">`}</div>`)}
      <div class="kaca-btn kecil aktif" data-aksi="bkPutusSimpan" style="align-self: flex-start;">Simpan putusan</div></div>`;
  }
  function kuotaBuku(T) {
    // hemat baca nyala (#111): perkiraan dihitung dari jumlah catatan di perangkat ini — data yang belum lengkap = "belum bisa dihitung", bukan angka setengah
    const hb = hematBelum(null);
    if (hb) return h`<div class="kartu" data-k="tb-kuota" style="gap: 4px; margin-top: 6px;"><div class="label" style="font-size: 10px;">Perkiraan kuota Firestore</div><div class="tb-cek belum" data-k="tb-kuota-hemat"><span class="t">?</span><div><div>Perkiraan kuota tutup buku ${T.tahun} belum bisa dihitung</div><div class="k">${hb}</div></div><div></div></div></div>`;
    let Q = null; try { Q = BK.perkiraanKuota(T.tahun, kini()); } catch (e) { console.error('perkiraan kuota', e); return ''; }
    const baris = (judul, d) => h`<div class="k"><b>${judul}</b>: ${d.map((x) => ANGKA(x.n) + ' ' + x.k + ' (' + x.persen + '%)').join(' · ')}</div>`;
    return h`<div class="kartu ${Q.lewat ? 'awas' : ''}" data-k="tb-kuota" style="gap: 4px; margin-top: 6px;"><div class="label" style="font-size: 10px;">Perkiraan kuota Firestore (batas Spark sehari: ${ANGKA(BK.BATAS_SPARK.tulis)} tulis · ${ANGKA(BK.BATAS_SPARK.hapus)} hapus · ${ANGKA(BK.BATAS_SPARK.baca)} baca)</div>
      ${baris('Tutup buku ' + T.tahun + ' sungguhan', Q.R)}${baris('Kalau dibatalkan sesudah arsip', Q.B)}
      ${Q.kalimat.map((k, i) => h`<div class="${i === 1 && (Q.lewat || Q.mepet) ? 'ket awas-teks' : 'ket'}" style="font-size: 11px;">${k}</div>`)}</div>`;
  }

  // ---------- K6 · PEMERIKSAAN SESUDAH TUTUP BUKU (Paket C, 7 Okt 2026) — tampil sesudah tahun dikunci & arsipnya habis, lalu sepanjang Januari–Februari.
  // Logika di periksa-sesudah-logika.js (hanya membaca cache; data yang tidak ada = "belum bisa diperiksa", bukan lulus). Tiga keadaan digambar beda: ✓ · ✗ · ?
  const PST_TANDA = { sama: '✓', beda: '✗', belum: '?' };
  function kartuPeriksa(s) {
    let H = null;
    // galat: kalimat toko di layar, rinciannya (pesan mentah) hanya di console
    try { H = PST.pstPeriksa(kini(), muatData()); } catch (e) {
      console.error('pemeriksaan sesudah tutup buku', e);
      return h`<div class="kartu awas" data-k="tb-periksa" style="gap: 6px;"><div class="label">Pemeriksaan sesudah tutup buku</div><div class="ket awas-teks">Pemeriksaan tidak bisa dijalankan di perangkat ini — tutup buku belum bisa dinyatakan beres. Tutup lalu buka lagi aplikasinya sekali; kalau tetap begini, pegangannya pita tutup buku ("… semua baris sama" = baris perbandingan), dan simpan cadangan SEBELUM & SESUDAH berdua.</div></div>`;
    }
    if (!H) return '';
    const ada = (n) => n !== null && n !== undefined;
    // baris bersatuan teks (rak Jual, stok minus) = SATU keadaan sekarang tanpa panah; angka = sebelum → sesudah; belum bisa diperiksa = '—'
    const angka = (x) => (x.satuan === 'teks' ? (x.status === 'belum' || !ada(x.a) ? '—' : PST.pstTeks(x.a, 'teks'))
      : x.status === 'belum' ? (ada(x.a) ? 'sebelum ' + PST.pstTeks(x.a, x.satuan) + ' · sesudah —' : '—') : x.status === 'beda' ? PST.pstTeks(x.a, x.satuan) + ' → ' + PST.pstTeks(x.b, x.satuan) : PST.pstTeks(ada(x.b) ? x.b : x.a, x.satuan));
    const baris = (x) => h`<div class="tb-cek ${x.status === 'sama' ? 'ok' : x.status === 'beda' ? 'tidak' : 'belum'}" data-k="pst-${x.id}"><span class="t">${PST_TANDA[x.status]}</span><div><div>${x.judul}</div>${x.status === 'belum' ? h`<div class="k">belum bisa diperiksa — ${x.sebab}</div>` : x.ket ? h`<div class="k">${x.ket}</div>` : ''}${x.status === 'beda' && x.rincian.length ? h`<div class="k">${x.rincian.join(' · ')}</div>` : ''}</div><div class="pst-n">${angka(x)}</div></div>`;
    const kel = H.kelompok.map((g) => {
      const nb = g.baris.filter((x) => x.status === 'beda').length, nq = g.baris.filter((x) => x.status === 'belum').length; const tampil = g.baris.filter((x) => s.pstRinci || x.status !== 'sama');
      return h`<div data-k="pstk-${g.id}"><div class="label" style="font-size: 9.5px; margin-top: 4px;">${g.judul} · ${nb ? nb + ' beda' : nq ? nq + ' belum bisa diperiksa' : 'semua ' + g.baris.length + ' sama'}</div>${s.pstRinci && g.ket ? h`<div class="ket" style="font-size: 10.5px;">${g.ket}</div>` : ''}${tampil.map(baris)}</div>`;
    });
    return h`<div class="kartu ${H.nBeda ? 'awas' : ''}" data-k="tb-periksa" style="gap: 6px;">
      <div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px;"><span class="label">Pemeriksaan sesudah tutup buku ${H.tahun}</span><span class="th-cap ${H.beres ? 'beres' : H.nBeda ? 'wajib' : 'dilewati'}">${H.beres ? 'beres' : H.nBeda ? H.nBeda + ' beda' : 'belum bisa'}</span></div>
      <div style="font-weight: 700;" data-k="pst-ringkas">${H.ringkas}</div>
      <div class="ket" style="font-size: 11px;">Diperiksa aplikasi sendiri dari data di perangkat ini (tidak membaca server lagi, tidak menulis apa pun) · ${tanggalPendek(H.diperiksa)} · berita acara ${H.status === 'selesai' ? 'selesai ' + tanggalPendek(H.selesai) : 'terkunci, belum selesai'}.</div>
      ${H.petunjuk.map((p, i) => h`<div class="pita-info ${H.nBeda ? 'awas' : 'emas'}" data-k="pst-petunjuk-${i}">${p}</div>`)}
      ${kel}
      <div class="hg-pil"><div class="seg" data-aksi="pstRinci">${s.pstRinci ? 'sembunyikan baris yang sama' : 'lihat semua ' + H.n + ' baris'}</div><div class="seg aktif" data-aksi="pstUnduh">unduh hasil pemeriksaan (berkas)</div></div></div>`;
  }

  // ---------- K6 · TUTUP BUKU (Berita Acara)
  function gambarBuku(s, L) {
    const T = BK.tahunBuku(kini()); const latihan = s.modeB === 'latihan'; const acara = T.acara; const terkunci = acara && acara.status === 'terkunci'; const selesai = acara && acara.status === 'selesai';
    const G = BK.gerbangBuku(T.tahun, kini(), lokal(), { g3: s.lewatiG3 }); const SB = BK.barisTahun(T.tahun); const B = s.sesudahLive || bandingB(s, T); const A = BK.aturBuku(); const saksi = s.saksiB || (A.saksi[0] || '');
    const beres = (k) => !!s.langkahB[k] || (terkunci && ['periksa', 'cadangan1', 'arsip', 'saldo', 'paraf', 'kunci'].indexOf(k) >= 0) || (selesai);
    const cap = (k) => h`<span class="th-cap ${beres(k) ? 'beres' : ''}">${beres(k) ? 'beres' : 'belum'}</span>`;
    const sobek = (no, judul, k, isi) => h`<div class="th-sobek"></div><div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px;"><span class="label">${no} · ${judul}</span>${cap(k)}</div><div class="th-blok" data-k="bb-${k}">${isi}</div>`;
    const mode = h`<div class="tb-mode" data-k="mode"><div class="kaca-btn ${latihan ? 'aktif' : ''}" data-aksi="bkMode" data-m="latihan">Latihan</div><div class="kaca-btn ${!latihan ? 'aktif' : ''} ${T.bolehSungguhan ? '' : 'putus'}" data-aksi="bkMode" data-m="sungguhan">Sungguhan</div></div>
      <div class="tb-pita ${latihan ? '' : 'sungguh'}">${latihan ? 'LATIHAN — ritual ini tidak mengubah apa pun; hanya "Simpan putusan" per tanggal di langkah 1 yang tersimpan sungguhan. Ulangi sesering yang perlu. ' + T.teks : 'SUNGGUHAN — yang dikerjakan di sini benar-benar mengunci tahun ' + T.tahun + '.'}</div>`;
    // owner 23 Nov 2026 (tangkapan layar Mac, tiga lajur): petunjuk jalan yang panjang dulu di LAJUR KANAN (auto) baris tb-cek → lajur tengah (minmax 0) tergencet
    // jadi satu kata per baris, kolom alasan g1 & tombol "Simpan putusan" tidak terlihat. Kini petunjuk tulisan ada di lajur tengah; lajur kanan hanya tombol.
    const periksa = h`<div>${G.daftar.map((g) => h`<div class="tb-cek ${g.ok ? 'ok' : 'tidak'}" data-k="g-${g.id}"><span class="t">${g.ok ? '✓' : '!'}</span><div><div>${g.teks}</div><div class="k">${g.ket}</div>${!g.ok && g.aksi && !g.bisaLewati ? h`<div class="k" data-k="g-jalan"><b>${g.aksi}</b></div>` : ''}${g.id === 'g1' && g.hari && g.hari.length ? putusanG1(s, g) : ''}${g.id === 'g6' && g.rincian && g.rincian.length ? h`<div data-k="g6-rinci" style="display: flex; flex-direction: column; gap: 3px; margin-top: 4px;">${g.rincian.slice(0, 20).map((x) => h`<div class="k"><b>${x.teks}</b> — ${x.jalan}</div>`)}${g.rincian.length > 20 ? h`<div class="k">… dan ${g.rincian.length - 20} lagi</div>` : ''}</div>` : ''}</div><div>${!g.ok && g.aksi && g.bisaLewati ? h`<div class="kaca-btn kecil" data-aksi="bkLewatiG3">${g.aksi}</div>` : ''}</div></div>`)}</div>
      ${kuotaBuku(T)}
      <div class="utama ${!latihan && !G.semuaOk ? 'redup' : ''}" data-aksi="bkPeriksa">${!latihan && !G.semuaOk ? G.belum + ' hal belum beres — bereskan dulu' : latihan && !G.semuaOk ? 'LANJUT (latihan — yang belum beres diabaikan)' : 'SEMUA BERES · LANJUT'}</div>`;
    const cad1 = h`<div class="ket" style="font-size: 11.5px;">Sebelum apa pun disentuh, seluruh isi toko disalin ke satu berkas. Inilah jalan pulangnya kalau ada yang salah.</div><div class="ket" style="font-size: 11px;">${latihan ? 'Latihan: tidak ada berkas yang diunduh.' : s.cad1 ? 'Berkas ' + s.cad1 + (s.cad1Bytes ? ' (' + BK.bkUkuranBerkas(s.cad1Bytes) + ')' : '') + ' dikirim ke Unduhan — pastikan ada di Unduhan/Files dengan ukuran yang sama, lalu simpan satu salinan di luar perangkat ini.' : 'Berkas cadangan-SEBELUM disimpan ke perangkat ini.'}</div><div class="utama" data-aksi="bkCadangan" data-k-cad="cadangan1">UNDUH CADANGAN SEBELUM</div>`;
    const AR = BK.arsipBuku(T.tahun); const arsip = h`<div class="ket" style="font-size: 11.5px;">Seluruh catatan ${T.tahun} — ${ANGKA(AR.n)} dokumen (${AR.perKoleksi.slice(0, 5).map((k) => k.label + ' ' + ANGKA(k.n)).join(' · ')}${AR.perKoleksi.length > 5 ? ' · …' : ''}) — disimpan sebagai berkas arsip yang bisa dibuka kapan saja. Saat dikunci, dokumen ini PINDAH ke koleksi arsip di server (tidak dihapus).</div><div class="utama" data-aksi="bkArsip">SIMPAN ARSIP ${T.tahun}</div>`;
    const saldo = h`<div class="ket" style="font-size: 11.5px;">Yang dibawa ke ${T.tahun + 1} bukan cuma harta. Utang ke pemasok, utang toko ke owner, kasbon (termasuk owner), dan amplop laba ikut menyeberang — satu per satu, dan tiap baris dicocokkan. Saldo pembukanya DITULIS saat tahun dikunci (langkah 6), supaya tidak ada jendela di mana stok terhitung dua kali.</div><div class="utama" data-aksi="bkSaldo">SUSUN SALDO PEMBUKA ${T.tahun + 1}</div>`;
    const jembatan = h`<div class="tb-tepi"><div><div class="label" style="font-size: 9px;">ditutup</div><div class="th">${T.tahun}</div></div><div class="jb"></div><div><div class="label" style="font-size: 9px;">dibuka</div><div class="th">${T.tahun + 1}</div></div></div>
      <div class="pita-info ${B.beda.length ? 'awas' : 'emas'}">${s.sesudahLive ? (BK.bkKalimatPeriksa(s.sesudahLive.baris ? s.sesudahLive : null) || B.ringkas) + ' (diperiksa ulang dari mesin sesudah kunci)' : B.ringkas}</div>
      <div><div class="label" style="font-size: 9.5px;">Harta toko</div><div class="tb-papan kepala"><span></span><span style="text-align: right;">akhir ${T.tahun}</span><span></span><span style="text-align: right;">awal ${T.tahun + 1}</span><span></span></div>
      ${B.baris.slice(0, SB.harta.length).map((b) => h`<div class="tb-papan" data-k="hb-${b.id}"><span>${b.nama}</span><span class="a">${b.a === null ? '—' : RP(b.a)}</span><span style="text-align: center; color: var(--redup);">→</span><span class="a ${b.ada ? '' : 'nanti'}">${b.ada ? (b.b === null ? '—' : RP(b.b)) : '…'}</span><span class="${b.sama ? 'ok' : 'beda'}">${b.tanda}</span></div>`)}<div class="tb-papan jumlah"><span>Jumlah harta</span><span class="a">${RP(SB.hartaJml)}</span><span></span><span></span><span></span></div>
      <div class="label" style="font-size: 9.5px; margin-top: 4px;">Utang toko</div>${B.baris.slice(SB.harta.length, SB.harta.length + SB.utang.length).map((b) => h`<div class="tb-papan" data-k="ub-${b.id}"><span>${b.nama}</span><span class="a">${RP(b.a)}</span><span style="text-align: center; color: var(--redup);">→</span><span class="a ${b.ada ? '' : 'nanti'}">${b.ada ? RP(b.b) : '…'}</span><span class="${b.sama ? 'ok' : 'beda'}">${b.tanda}</span></div>`)}<div class="tb-papan jumlah"><span>Jumlah utang</span><span class="a">${RP(SB.utangJml)}</span><span></span><span></span><span></span></div>
      <div class="label" style="font-size: 9.5px; margin-top: 4px;">Ikut dibandingkan, tidak masuk jumlah</div>${B.baris.slice(SB.harta.length + SB.utang.length).map((b) => h`<div class="tb-papan" data-k="lb-${b.id}"><span>${b.nama}</span><span class="a">${b.a === null ? '—' : RP(b.a)}</span><span style="text-align: center; color: var(--redup);">→</span><span class="a ${b.ada ? '' : 'nanti'}">${b.ada ? (b.b === null ? '—' : RP(b.b)) : '…'}</span><span class="${b.sama ? 'ok' : 'beda'}">${b.tanda}</span></div>`)}
      ${SB.upah && SB.upah.jumlah > 0 ? h`<div class="ket" data-k="tb-upah" style="font-size: 10.5px;">Upah yang belum dibayar: ${SB.upah.orang.filter((o) => o.upah > 0).map((o) => o.nama + ' ' + RP(o.upah) + ' (' + tanggalPendek(o.mulai) + ' – ' + tanggalPendek(o.sampai) + ')').join(' · ')}. Hari kerjanya tetap tercatat; kalau dibayar sesudah tahun ditutup, biayanya masuk bulan pembayaran.</div>` : ''}
      <div class="ket" style="font-size: 10.5px; margin-top: 4px;">${SB.neracaTeks}</div>${SB.kataLebih ? h`<div class="pita-info awas" data-k="tb-lebih">${SB.kataLebih}</div>` : ''}</div>`;
    const paraf = h`<div class="ket" style="font-size: 11.5px;">Dua orang melihat angka yang sama, lalu memaraf. Saksinya:</div><div class="ug-deret">${A.saksi.map((x) => h`<div class="seg ${saksi === x ? 'aktif' : ''}" data-aksi="bkSaksi" data-nama="${x}">${x}</div>`)}</div>
      <div class="tb-paraf"><div class="tb-ttd ${s.parafB.owner || terkunci ? 'sudah' : ''}" data-aksi="bkParaf" data-siapa="owner"><span class="label" style="font-size: 9px;">owner</span><span class="nm">${s.parafB.owner || terkunci ? 'owner' : 'ketuk untuk paraf'}</span></div><div class="tb-ttd ${s.parafB.saksi || terkunci ? 'sudah' : ''}" data-aksi="bkParaf" data-siapa="saksi"><span class="label" style="font-size: 9px;">${saksi || 'saksi'}</span><span class="nm">${s.parafB.saksi || terkunci ? (terkunci ? acara.saksi : saksi) : saksi ? 'ketuk untuk paraf' : 'pilih saksinya dulu'}</span></div></div>`;
    const kunci = h`<div class="ug-arti"><b>Kunci tahun ${T.tahun}</b> — ${latihan ? 'Latihan: tidak ada yang dikunci.' : 'Saldo pembuka ' + (T.tahun + 1) + ' ditulis, semua catatan ' + T.tahun + ' pindah ke arsip (hanya-baca, tidak dihapus), titik kas ditulis di 31 Des. Sebelum arsip, potret ' + T.tahun + ' (omzet & pajak, laba-rugi, biaya per jenis, neraca akhir tiap bulan, omzet per hari) disimpan di berita acara — Laporan, Pajak & Dasbor ' + T.tahun + ' tetap terbaca sesudahnya. Selama berita acara belum selesai, tutup buku ini masih bisa dibatalkan.'}</div>
      ${s.progres ? h`<div><div class="tb-progres"><i style="width: ${s.progres.total ? Math.round(s.progres.sudah / s.progres.total * 100) : 0}%;"></i></div><div class="ket">${ANGKA(s.progres.sudah)} / ${ANGKA(s.progres.total)} ${s.progres.satuan || 'dokumen'}</div></div>` : ''}
      ${terkunci ? h`<div class="pita-info emas"><span class="th-cap beres">terkunci</span> tahun ${acara.tahun} dikunci ${tanggalPendek(acara.tanggal)} ${acara.jam} · ${ANGKA(acara.nArsip)} dokumen diarsipkan · ${ANGKA(acara.nPembuka)} saldo pembuka</div><div class="kaca-btn awas ${s.sibuk ? 'mati' : ''}" data-aksi="bkBatal">Batalkan tutup buku ini</div>` : h`<div class="utama ${s.sibuk || !B.semuaSama ? 'redup' : ''}" data-aksi="bkKunci">${s.sibuk ? 'sedang mengunci…' : !B.semuaSama && s.langkahB.saldo ? 'ada baris yang tidak sama — tahun tidak boleh dikunci' : s.siapKunci ? 'KETUK SEKALI LAGI · kunci ' + T.tahun : 'KUNCI TAHUN ' + T.tahun}</div>`}`;
    const cad2 = h`<div class="ket" style="font-size: 11.5px;">Cadangan yang diambil SESUDAH tutup buku adalah yang paling berguna dipegang sepanjang ${T.tahun + 1}. Cadangan yang tadi hanya berlaku untuk membatalkan.</div>
      ${selesai ? h`<div class="pita-info emas">Tahun ${acara.tahun} selesai ditutup ${tanggalPendek(acara.selesaiTanggal || acara.tanggal)} · owner & ${acara.saksi}${acara.cadangan2 ? ' · ' + acara.cadangan2 : ''}</div>` : s.selesaiLatihan ? h`<div class="pita-info emas">Latihan selesai — tidak ada yang berubah</div><div class="kaca-btn" data-aksi="bkUlangi">Ulangi latihan</div>` : ''}
      ${latihan ? h`<div class="utama" data-aksi="bkSelesaiLatihan">SELESAI LATIHAN</div>` : selesai ? '' : h`<div class="utama ${terkunci && !s.sibuk ? '' : 'redup'}" data-aksi="bkCadangan" data-k-cad="cadangan2">UNDUH CADANGAN SESUDAH · SELESAI</div>`}<div class="kaca-btn kecil" data-aksi="bkAcaraWa" style="align-self: flex-start;">Kirim berita acara (WA)</div>`;
    const kertas = (isi, kop) => h`<div class="th-kertas">${kop ? h`<div class="kop">TOKO BERAS M.IQBAL<br>BERITA ACARA TUTUP BUKU ${T.tahun}<br>${tanggalPendek(iso())}</div>` : ''}${isi}</div>`;
    const S1 = sobek('1', 'Periksa dulu', 'periksa', periksa), S2 = sobek('2', 'Cadangan sebelum mulai', 'cadangan1', cad1), S3 = sobek('3', 'Arsip', 'arsip', arsip), S4 = sobek('4', 'Saldo pembuka', 'saldo', saldo), SJ = h`<div class="th-sobek"></div>${jembatan}`, S5 = sobek('5', 'Paraf', 'paraf', paraf), S6 = sobek('6', 'Kunci tahun', 'kunci', kunci), S7 = sobek('7', 'Cadangan sesudahnya', 'cadangan2', cad2);
    const atur = s.aturB2 ? h`<div class="kartu" data-k="atur-b" style="gap: 8px;">${daftarAtur('Saksi (minimal satu)', s.aturB2.saksi, 'bkAturKetik', 'bkAturTambah', 'bkAturLepas', 'saksi', '', 'Nama orang yang ikut memaraf')}<div class="tombol-baris"><div class="kaca-btn" data-aksi="bukaAturB2">batal</div><div class="kaca-btn aktif emas" data-aksi="simpanAturB2">SIMPAN</div></div></div>` : h`<div class="kaca-btn kecil" data-aksi="bukaAturB2" style="align-self: flex-start;">Atur siapa saja saksinya · ${A.dariOwner ? 'diatur owner' : 'bawaan: karyawan'} ›</div>`;
    const kaki = h`<div class="ug-kaki">Ritual setahun sekali, dari SATU perangkat, dengan internet. Beda dengan sistem lama: catatan tahun lama dipindah ke arsip (bisa dikembalikan lewat "Batalkan"), bukan dihapus; saldo pembuka = dokumen yang sama persis; titik kas ditulis ulang di 31 Des dari saldo per tempat uang.</div>`;
    const KM = BK.kemajuanBuku(); const SU = BK.susulanBuku(); const PS = kartuPeriksa(s);
    const pitaSusulan = SU ? h`<div class="kartu awas" data-k="tb-susulan" style="gap: 6px;"><div style="font-weight: 700;">${SU.teks}</div><div class="ket" style="font-size: 11.5px;">${SU.jalan}</div><div class="hg-pil"><div class="seg aktif" data-aksi="bkSusulanCatat">sudah dicatat</div></div></div>` : '';
    // putaran 4 P4-1: di perangkat yang BUKAN pemegang, pita hanya menampilkan keadaan + kalimat pemegangnya — tanpa tombol lanjutkan / batalkan / selesai;
    // satu-satunya tombol = ambil alih (P4-2, syaratnya dijaga logika)
    const bukanP = KM ? BK.bkBukanPemegang(KM.tahun, lokal()) : ''; const pitaBukan = h`<div class="ket" data-k="tb-pemegang">${bukanP}</div><div class="hg-pil"><div class="seg ${s.sibuk ? 'mati' : ''}" data-aksi="bkAmbilAlih">${KM && s.yakinAmbilB === KM.tahun ? 'ketuk sekali lagi · ambil alih' : 'ambil alih'}</div></div>`;
    const KB = h`${KM && KM.fase !== 'selesaikan' ? h`<div class="kartu awas" data-k="tb-lanjut" style="gap: 6px;"><div style="font-weight: 700;">${KM.teks}</div>${KM.total ? h`<div class="tb-progres"><i style="width: ${Math.round((KM.sudah || 0) / KM.total * 100)}%;"></i></div><div class="ket">${ANGKA(KM.sudah || 0)} / ${ANGKA(KM.total)} ${KM.fase === 'arsip' ? 'dokumen dipindah ke arsip' : 'saldo pembuka sudah masuk'}</div>` : ''}${bukanP ? pitaBukan : h`<div class="hg-pil"><div class="seg aktif ${s.sibuk ? 'mati' : ''}" data-aksi="bkLanjut">lanjutkan</div>${KM.fase !== 'batal' ? h`<div class="seg ${s.sibuk ? 'mati' : ''}" data-aksi="bkBatal">batalkan</div>` : ''}</div>`}</div>` : KM ? h`<div class="kartu" data-k="tb-selesaikan" style="gap: 6px;"><div style="font-weight: 700;">${KM.teks}</div>${bukanP ? pitaBukan : h`<div class="hg-pil"><div class="seg aktif ${s.sibuk ? 'mati' : ''}" data-aksi="bkCadangan" data-k-cad="cadangan2">unduh cadangan sesudah · selesai</div><div class="seg ${s.sibuk ? 'mati' : ''}" data-aksi="bkBatal">batalkan</div></div>`}</div>` : ''}${gambarKunci(s)}`;
    if (L === 'hp') return h`<section data-k="k6">${pitaSusulan}${PS}${KB}${mode}${kertas(h`${S1}${S2}${S3}${S4}${SJ}${S5}${S6}${S7}`, true)}${atur}${kaki}</section>`;
    if (L === 'tablet') return h`<section data-k="k6">${pitaSusulan}${PS}${KB}${mode}<div class="ug-grid tablet" style="grid-template-columns: 1fr 1fr;">${kertas(h`${S1}${S2}${S3}${S4}`, true)}${kertas(h`${jembatan}${S5}${S6}${S7}`)}</div>${atur}${kaki}</section>`;
    return h`<section data-k="k6">${pitaSusulan}${PS}${KB}${mode}<div class="ug-grid mac tiga">${kertas(h`${S1}${S2}${S3}`, true)}${kertas(h`${S4}${SJ}`)}${kertas(h`${S5}${S6}${S7}`)}</div><div class="ug-grid tablet"><div class="ug-kolom">${kaki}</div><div class="ug-kolom">${atur}</div></div></section>`;
  }

  K.dengar(gambar); dengarkan(() => nanti(gambar));
  let tundaUkur = null; window.addEventListener('resize', () => { clearTimeout(tundaUkur); tundaUkur = setTimeout(gambar, 160); });
  // dipanggil layar Menu: buka keluarga (keluar | upah | owner | pindah | tutup | buku) lewat penangan yang sama dengan ketukan
  const buka = (keluarga, t) => { AKSI.keluarga({ nama: UG.KELUARGA_UANG.some((k) => k[0] === keluarga) ? keluarga : 'keluar' }); if (t && t.tab && keluarga === 'keluar') set({ tabK: t.tab }); if (t && t.orang && keluarga === 'upah') set({ orangU: t.orang }); if (t && t.rek && keluarga === 'pindah') set({ rekIsi: { ketik: '' } }); };
  return { keadaan: K, belumDisimpan: ISIAN.belum, lupakanOrang: ISIAN.lupakan, gambar, buka, tampilkan: (ya) => { const tadi = tampil; tampil = !!ya; if (tampil && !tadi) { akar.classList.remove('masuk'); void akar.offsetWidth; akar.classList.add('masuk'); setTimeout(() => akar.classList.remove('masuk'), 1200); } if (tampil && (_kotor || !akar.firstElementChild || _kunciLuar !== kunciLuar())) segera(gambar); } };
}
