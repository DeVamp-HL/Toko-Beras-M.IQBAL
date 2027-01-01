// SISTEM BARU — pintu masuk. Putaran 1 (19 Sep 2026): layar JUAL membaca data toko yang sama dengan index.html.
// Sumber data: Firestore toko (bawaan) atau berkas cadangan (?cadangan=…/backup-batch-….json, untuk mencoba di komputer).
import { pasangLayarJual } from './layar/jual.js';
import { pasangLayarRingkasan } from './layar/ringkasan.js';
import { pasangLayarStok } from './layar/stok.js';
import { pasangLayarPelanggan } from './layar/pelanggan.js';
import { pasangLayarMenu } from './layar/menu.js';
import { pasangCadanganOtomatis } from './layar/cadangan-otomatis.js';   // owner 18 Des 2026: cadangan otomatis ke folder pilihan owner (Chrome Mac)
import { hariIniIso as _coHari, jamKini as _coJam } from './inti/format.js';
import { pasangLayarHarga } from './layar/harga.js';
import { pasangLayarUang } from './layar/uang.js';
import { pasangLayarLaporan } from './layar/laporan.js';
import * as fb from './data/firebase.js';
import { muatCadangan } from './data/cadangan.js';
import { dengarkan, sumberData, tulisDokumen, dokDiCache, ingatPerVersi, cacheMentah, ingatStokKarung, ingatStokKemasan, opnamePenuh, opnameLangkah, koleksiRingan } from './data/toko.js';
import { pekerjaanLuang } from './inti/luang.js';
import { bolehLayar, bisaBekerja, teksMasukSebagai, peranKanon } from './data/akses.js';
import { ssAtur, ssHakTablet, ssSerahLaci, ssLayarToko, ssBatasStaf, ssPasangBatalNota } from './layar/sistem-logika.js';
import { tpSudahDalamBatas } from './layar/titipan-logika.js';   // owner 23 Des 2026: batas penjaga (rules v34)
import { bnSusun } from './layar/batal-nota-logika.js';
ssPasangBatalNota(bnSusun);   // papan Persetujuan: menyetujui "minta batalkan nota" = notanya dibatalkan di kiriman yang sama
// owner 7 Okt (JS2-C): jatah nego akun yang masuk ikut ke penjaga kiriman
import { ngJatah, ngAtur } from './layar/nego-logika.js';
import { lembarGratisTercatat } from './layar/wadah-jual-logika.js';   // owner 10 Des 2026: karung bekas gratis — batas harian seluruh toko untuk penjaga kiriman
import { terkunci, setelKunci } from './inti/kunci.js';
import { kalimatKeranjangKeluar } from './layar/jual-logika.js';
// owner 26 Nov 2026 (rules v23): ringkasan cek bon dari HP ditulis ulang dari perangkat owner
import * as BP from './layar/bon-publik-logika.js';
// B2 (owner 17 Nov 2026): nomor faktur per perangkat (aman tanpa internet) — id perangkat dipasang sekali ke logika faktur
import { fkPasangPerangkat } from './layar/faktur-logika.js';
fkPasangPerangkat(fb.idPerangkat());
import { kalimatIsianKeluar } from './inti/isian.js';
import { pjSumberPengingat } from './layar/pajak-logika.js';
// owner 26 Nov 2026: pengingat setor ke bank & cocok saldo rekening akhir bulan (owner saja — butuh uang), diteruskan seperti pengingat pajak
import { khSumberPengingat } from './layar/kas-rekening-logika.js';
// owner 26 Nov 2026 (stok minus, label & kepatuhan — "pasang notifikasi"): kalender kepatuhan (owner & Penjaga laci, rules v22) · kemasan dekat "baik dipakai sebelum" ·
// buku stok minus → Pengingat (lokal.patuh / lokal.gudang) dan lonceng (tiga jenis ini saja, yang sudah jatuh: lewat & hari ini)
import { ptSumberPengingat } from './layar/patuh-logika.js';
import { gdSumberPengingat } from './layar/gudang-logika.js';
import { sgSumberPengingat } from './layar/stok-pantau-logika.js';   // paket P5 (owner 27 Nov 2026, A92): opname kejutan — owner saja
import { lbSumberPengingat } from './layar/label-logika.js';
// paket P3 (owner 27 Nov 2026, sensus A4): peringatan uang (biaya lewat anggaran, susut merah, modal lewat batas, harga di bawah minimum, untung per kg di bawah target,
// kas di bawah ambang) → Pengingat (lokal.peringatan) & lonceng — owner saja
import { pwSumberPengingat } from './layar/peringatan-logika.js';
// paket P6 (owner 27 Nov 2026, A119 + A82): selisih laci berulang & selisih belum dijelaskan → Pengingat & lonceng (owner saja) · B116: staf mendarat di halaman tugasnya
import { lhSumberPengingat } from './layar/laci-logika.js';
import { evSumberPengingat } from './layar/evaluasi-logika.js';   // owner 2 Jan 2027: evaluasi usaha
import { tsMendarat } from './layar/tugas-staf-logika.js';
import { ssPengingat } from './layar/sistem-logika.js';
import { nanti, setelMuat } from './inti/jadwal.js';
import { pasangGerbang } from './inti/gerbang.js';
// owner 26 Nov 2026: lokasi cuaca gerbang dari setelan toko → simpanan perangkat
import { langitSimpanLokasi } from './inti/langit.js';
// putaran T1 langkah 3 (owner 16 Nov 2026): satu akun tablet + PIN per orang
import * as TB from './layar/tablet-logika.js';
import { rtBukaUang } from './layar/ringkas-tablet-logika.js';
import * as SJ from './layar/sidik-logika.js';
import * as OW from './layar/owner-tablet-logika.js';   // owner 23 Nov 2026: putusan owner di tablet (sidik jari Tahap B)   // owner 22 Nov 2026: sidik jari owner di tablet (Tahap A)
import { sidikJariKunci, penandaPasang, penandaCek, penandaHapus, penandaTolak, rahasiaSimpan, rahasiaBuka, adaMetode } from './inti/perangkat.js';   // owner 21 Nov 2026: Ringkas hari ini di tablet (rules v14)
// paket S1 (19 Nov 2026): pintu perangkat (aplikasi tablet) — asliAda pindah ke sini; scanner tidak boleh terbaca sebagai PIN
import { asliAda, padaPindai, padaTempel, ketikTambah, ketikMesin, KETIK_TUNGGU } from './inti/perangkat.js';   // gerbang masuk G4 (dikunci owner 29 Sep 2026)   // owner 29 Sep: lag & freeze — gambar ulang digabung sekali per bingkai
// putaran T1 langkah 4 (owner 16 Nov 2026): salinan aplikasi di tablet — bisa DIBUKA tanpa internet (pekerjanya sw-baru.js, dicap saat terbit)
import * as SL from './inti/salinan.js';
// owner 21 Nov 2026: notifikasi dalam aplikasi (titipan & pesan dari tablet → owner; putusan owner → tablet)
import { kbSidik, kbBanding, kbRingkas, kbKabarToko } from './layar/kabar-baru-logika.js';
import { jbDitolakLain, jbGalatLain } from './layar/jenis-beras-logika.js';   // B1 (owner 8 Des 2026): penolakan jenis beras punya pita sendiri di rak Jual
import { hitungBelanja } from './layar/belanja-logika.js';
import * as SLG from './layar/serah-laci-logika.js';   // owner 28 Nov 2026: serah terima laci saat ganti jaga   // owner 28 Nov 2026: kabar toko — merek yang perlu dipesan menurut Belanja
import { lampuKejadian } from './inti/perangkat.js';
import { nhPasang, nhSegarkan } from './data/notif-hp.js';
nhPasang({ app: () => fb.appFirebase(), simpan: (t) => fb.simpanTokenNotif(t), hapus: () => fb.hapusTokenNotif() });   // notifikasi HP owner: alat Firebase untuk Menu › Perangkat
// owner 23 Nov 2026: push aplikasi TABLET (FCM Android lewat plugin resmi) — token atas nama akun yang masuk; notifikasi diketuk = buka layarnya
import { ntPasang, ntSegarkan, ntPadaKetuk } from './data/notif-tablet.js';
import { infoPerangkat } from './inti/perangkat.js';
ntPasang({ simpan: (t) => fb.simpanTokenTablet(t), hapus: () => fb.hapusTokenTablet(), info: () => infoPerangkat(), uid: () => fb.uidMasuk() });
ntPadaKetuk((t) => { if (['uang', 'menu', 'jual'].indexOf(t) >= 0) pindah(t); });
let _ntSegar = '';
let _nhSegar = '';   // ARS-4: token push HP / Mac owner disegarkan sekali per sesi
// owner 23 Nov 2026: LONCENG kabar & pesan di kepala tiap layar (Mac, HP, tablet) — owner membalas pesan langsung dari lonceng
import { pasangLonceng, loncengSegarkan, pintuLonceng, loncengPengingat } from './layar/lonceng.js';   // layar menerima ikonnya lewat opsi.lonceng (tanpa impor sendiri)
pasangLonceng({ pindah: (t) => pindah(t), sekarang: () => sekarangCadangan });
// owner 26 Nov 2026 ("pasang notifikasi"): pengingat yang jatuh (kalender kepatuhan · kemasan · buku minus) ikut lonceng; "Buka" → Menu › Toko ini › Pengingat
// owner 18 Des 2026: yang berbunyi HANYA cadangan otomatis gagal → Buka langsung ke Cadangan & simpanan (tempat memperbarui izin folder)
loncengPengingat({ ambil: (a) => pengingatLonceng(a), buka: () => { pindah('menu'); const P = pengingatLonceng(akunKini()); menu.buka(P.length && P.every((p) => String(p.id).indexOf('cadOto|') === 0) ? 'cadangan' : 'pengingat'); } });
// owner 19 Nov 2026 ("masih berat di Android, terutama tablet"): pencatat tersendat DI PERANGKAT ini — dibaca di Menu › Sistem › Perangkat
import { pasangUkurMulus } from './inti/ukur-mulus.js';
import * as AF from './layar/arsip-foto-logika.js';   // paket P8 (owner 27 Nov 2026, A94): tanda ringan tiap foto nota / bon (hitungan belum berfoto Dasbor)
import { kurangiGerak, pasangTanpaGerak } from './inti/tanpa-gerak.js';   // owner 4 Des 2026: saklar Animasi per perangkat
pasangTanpaGerak();   // owner 4 Des 2026: saklar Animasi per perangkat dipasang sebelum layar pertama digambar

const q = new URLSearchParams(location.search);
const KUNCI_MODE = 'miqbal_baru_mode';
let mode = (() => { try { return localStorage.getItem(KUNCI_MODE) || 'terang'; } catch (e) { return 'terang'; } })();
let versi = 0;
let statusFb = { masuk: false, akun: null, koleksiSiap: 0, koleksiTotal: 0, offline: false, galat: '', ditolak: [], lokal: { belum: 0, ditolak: 0 } };
// akun yang masuk (putaran 23). Mode cadangan tidak masuk ke Firebase: dianggap owner (tulisan cuma simulasi di memori).
// ?sebagai=penjagaLaci / karyawan (HANYA bersama ?cadangan=, tulisannya simulasi): melihat layar seperti orang di tablet
const sebagaiSimulasi = () => { const p = q.get('cadangan') ? String(q.get('sebagai') || '') : ''; return p === 'penjagaLaci' || p === 'karyawan' ? { jenis: 'aktif', peran: p, nama: 'Penjaga (simulasi)', uid: 'simulasi-tablet', email: '' } : null; };
const akunAsli = () => (sumberData().jenis === 'cadangan' ? sebagaiSimulasi() || { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: '' } : fb.akunSekarang() || statusFb.akun);
// ---- TABLET: SATU AKUN + PIN PER ORANG (putaran T1 langkah 3, owner 16 Nov 2026) ----
// Akun staf yang punya daftar orang (Menu › Toko ini › Peran & persetujuan › Orang di tablet) = akun tablet: layar tertutup "Siapa yang jaga?" sampai seseorang
// memasukkan PIN-nya. Orang itu menggantikan NAMA & PERAN LAYAR akun tablet (catatan, struk, denyut, kisi SS2); uid tetap akun tablet. Orang yang jaga
// hanya di memori — muat ulang = PIN lagi. Tidak disentuh 5 menit = kembali ke "Siapa yang jaga?" (isian TIDAK dibuang; orang lain yang masuk ditanya).
let _jaga = null;          // { id, uid } orang yang sedang jaga di akun tablet uid itu (akun lain yang masuk di perangkat ini TIDAK mewarisinya)
let _jagaTerakhir = null;  // { id, nama } orang terakhir yang jaga (pemilik isian di layar)
let _pilihOrang = '';      // id nama yang diketuk di panel (menunggu PIN)
let _pinKetik = '';
let _sentuh = Date.now();
// owner 22 Nov 2026 (sidik jari Tahap A — layar/sidik-logika.js): penanda di aplikasi ini (APK 1.31+), simpanan perangkat, intip uang
let _sjAda = false; let _sjCekPada = 0; let _intip = false;
const sjLokal = () => { try { return SJ.sjBaca(localStorage.getItem(SJ.SJ_KUNCI)); } catch (e) { return null; } };
const sjSimpan = (o) => { try { if (o) localStorage.setItem(SJ.SJ_KUNCI, JSON.stringify(o)); else localStorage.removeItem(SJ.SJ_KUNCI); } catch (e) { /* perangkat menolak: sidik jari tidak tersimpan */ } };
const sjWaktu = () => { const d = new Date(); return { tanggal: d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'),
  jam: String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'), kini: d.toISOString(), idUnik: () => Date.now() + Math.random() }; };
let _periksaPin = false;
let _tanyaGanti = null;    // { op, daftar } orang lain masuk sementara isian orang sebelumnya belum disimpan
let _tbVersi = -1, _tbDaftar = [];
function daftarTablet() { if (_tbVersi !== versi) { _tbVersi = versi; try { _tbDaftar = TB.tbDaftar(); } catch (e) { _tbDaftar = []; } } return _tbDaftar; }
function keadaanTablet(a) {
  if (q.get('cadangan')) return 'bukan';
  const siap = !!statusFb.offline || (statusFb.koleksiTotal > 0 && statusFb.koleksiSiap >= statusFb.koleksiTotal);
  return TB.tbKeadaan(a, daftarTablet(), siap);
}
/** Akun yang dipakai layar dari akun yang masuk `a`: orang yang jaga (tablet), akun tablet yang menunggu orang (tirai), atau `a` apa adanya. */
function efektifDari(a) {
  const k = keadaanTablet(a); if (k === 'bukan') return a;
  if (_jaga && a && _jaga.uid === a.uid) { const op = daftarTablet().find((o) => o.id === _jaga.id); if (op && op.aktif) return _jaga.sidik ? Object.assign(TB.tbEfektif(a, op), { lewat: SJ.SJ_LEWAT }) : TB.tbEfektif(a, op); }   // owner 22 Nov 2026: masuk lewat jari = jejak bertanda   // diliburkan / dihapus owner = langsung tertutup
  return TB.tbMenunggu(a, k);
}
const akunKini = () => efektifDari(akunAsli());
// owner 21 Nov 2026 (rules v14): data uang untuk Ringkas hari ini dimuat HANYA selama orang pilihan owner jaga di akun tablet yang ditandai owner;
// orang lain jaga / tirai menutup / owner mencabut tanda = pendengarnya dilepas & memorinya dikosongkan (firebase.js setelDataUang, sekali per perubahan).
function segarkanUang() { try { fb.setelDataUang(rtBukaUang(akunKini()) || intipAktif()); } catch (e) { console.error('data uang ringkas', e); } }
// owner 22 Nov 2026: intip uang = jari owner membuka Ringkas sementara saat orang lain jaga (syaratnya dinilai ulang tiap kali: orang berganti / sidik jari mati = tertutup)
function intipAktif() { return _intip && SJ.sjBolehIntip(akunKini(), sjLokal(), akunAsli()); }
fb.setelAkunEfektif((a) => { const e = akunKini(); return e && e.uid === a.uid && e.operatorId ? e : null; });
fb.setelSumberHak(() => { const a = akunKini(); if (!a || !a.peran || a.peran === 'owner') return {}; try { return Object.assign({}, (ssAtur('peran').hak || {})[peranKanon(a.peran)] || {}, { jatahNego: ngJatah(a) }, { karungGratis: { batas: ngAtur().karungGratis, sudah: lembarGratisTercatat } }, { batasStaf: Object.assign({}, ssBatasStaf(), { sudah: tpSudahDalamBatas }) }); } catch (e) { return {}; } });

// Kelas gelap juga di <html>: Safari iOS 26/27 mewarnai daerah poni/jam dari warna dasar & color-scheme elemen akar,
// bukan dari theme-color — tanpa ini poninya putih di mode gelap. theme-color ikut diganti untuk peramban lain.
function terapkanMode() {
  const gelap = mode === 'gelap';
  document.body.classList.toggle('gelap', gelap);
  document.documentElement.classList.toggle('gelap', gelap);
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.content = gelap ? '#111516' : '#eef1f4';
}
function gantiMode() { mode = mode === 'gelap' ? 'terang' : 'gelap'; try { localStorage.setItem(KUNCI_MODE, mode); } catch (e) { /* abaikan */ } terapkanMode(); layar.gambar(); ringkasan.gambar(); stok.gambar(); pelanggan.gambar(); menu.gambar(); harga.gambar(); uang.gambar(); }
function statusTeks() {
  const s = sumberData();
  if (s.jenis === 'cadangan') return 'membaca cadangan (bukan data hidup)';
  if (!statusFb.masuk) return 'belum masuk';
  const tolakLain = jbDitolakLain(statusFb.ditolak); const galatLain = jbGalatLain(statusFb.galat);
  if (tolakLain.length) return 'koleksi ditolak server: ' + tolakLain.join(', ');
  if (galatLain) return 'ada yang ditolak: ' + galatLain;
  if (statusFb.koleksiSiap < statusFb.koleksiTotal) return 'memuat ' + statusFb.koleksiSiap + '/' + statusFb.koleksiTotal + ' koleksi';
  if (statusFb.menunggu > 0) return 'menunggu server mengaku ' + statusFb.menunggu + ' catatan';
  return statusFb.offline ? 'TANPA INTERNET — angka dari simpanan perangkat, catatan mengantre' : 'tersambung · ' + statusFb.koleksiTotal + ' koleksi';
}

// Jual (rapi-rapi 29 Sep): pita peringatan di bawah judul hanya untuk keadaan yang harus terlihat — tanpa internet atau koleksi ditolak server.
// Normal, memuat, dan menunggu server mengaku (sekejap tiap mencatat) cukup di teks kepala: pita yang muncul-hilang menggeser seluruh layar.
function statusAwas() {
  if (sumberData().jenis !== 'firestore' || !statusFb.masuk) return '';
  if (jbDitolakLain(statusFb.ditolak).length || jbGalatLain(statusFb.galat)) return statusTeks();
  return statusFb.offline ? 'TANPA INTERNET — angka dari simpanan perangkat, catatan mengantre' : '';
}
// Pil di kepala tiap layar (owner 24 Sep: bilah "Masuk sebagai … · Keluar" di atas layar dicabut, pindah ke pil ini; "DATA TOKO" → nama akun).
// Isinya: akun yang masuk (OWNER / nama orang), ditambah keadaan kiriman bila tidak normal. Ketuk = lembar akun (Masuk sebagai + Keluar).
const labelAkun = () => { const a = akunKini(); return !a || !bisaBekerja(a) ? 'DATA TOKO' : a.jenis === 'owner' ? 'OWNER' : String(a.nama || a.email || '').toUpperCase(); };
// Nama yang masuk SELALU di depan (owner 24 Sep) — juga saat memuat; keadaan tambahan menyusul di belakangnya (terpotong duluan kalau sempit).
function statusRingkas() {
  const belum = (statusFb.lokal || {}).belum || 0; const tolak = (statusFb.lokal || {}).ditolak || 0;   // 39b no. 28: kiriman yang ditolak server tampil di pil SETIAP layar
  const kirim = statusFb.offline ? ' · tanpa internet' : statusFb.menunggu > 0 ? ' · menunggu server' : belum ? ' · ' + belum + ' belum terkirim' : '';
  // hemat baca nyala (owner 7 Okt): statusFb.hematPil menyebut data yang belum terperiksa dengan server / tab yang harus dimuat ulang; mati = tidak ada (pil sama)
  const tambah = statusFb.koleksiSiap < statusFb.koleksiTotal && !statusFb.offline ? ' · memuat…' : (tolak ? ' · ' + tolak + ' DITOLAK server' : '') + kirim + (statusFb.hematPil || '');
  return labelAkun() + tambah;
}

terapkanMode();
// mulus Android paket 3 (owner 23 Nov 2026): perangkat Android (tablet CPad, HP staf) = tampilan RINGAN — kaca buram dimatikan & isi panjang di luar layar tidak
// dicat (css/kinerja.css html.ringan). ?ringan=1 / ?ringan=0 memaksanya (pemeriksaan di peramban Mac).
try { const r = q.get('ringan'); document.documentElement.classList.toggle('ringan', r === '1' || (r !== '0' && /Android/i.test(String(navigator.userAgent || '')))); } catch (e) { /* tanpa navigator */ }
const akar = document.getElementById('layar');
const layar = pasangLayarJual(akar, { proyekId: () => ((fb.proyekUji && fb.proyekUji()) || {}).projectId || '', lonceng: pintuLonceng, akun: () => akunKini(), gantiMode, mode: () => mode, statusTeks, statusAwas, statusRingkas, versiData: () => versi, pemegang: () => fb.pemegangPerangkat(),
  ditolak: () => (sumberData().jenis === 'firestore' && statusFb.ditolak) || [],   // B1 (owner 8 Des 2026): pendengar yang ditolak server (rak jenis beras tablet menyebut sebabnya)
  // tinjauan B16: pendengar koleksi yang DITOLAK server (mis. penawaran sebelum rules v29 terbit) — layar menyebutnya, bukan menggambar daftar kosong
  koleksiDitolak: (nama) => (statusFb.ditolak || []).indexOf(String(nama)) >= 0,
  // owner 23–24 Des 2026: layar Jualan bergambar — tablet kasir (akun bukan-owner) bila saklar owner nyala; ?toko=1 hanya di mode cadangan (simulasi)
  layarToko: () => { if (q.get('cadangan')) return q.get('toko') === '1'; const a = akunKini(); return !!a && a.jenis !== 'owner' && bisaBekerja(a) && ssLayarToko(); },
  simulasi: () => sumberData().jenis === 'cadangan', bukaMenu: (kartu) => { pindah('menu'); if (kartu) setTimeout(() => { const el = document.querySelector('main:not([hidden]) [data-k="' + kartu + '"]'); if (el) { el.style.scrollMarginTop = '78px'; el.scrollIntoView({ block: 'start' }); } }, 80); },   // 78px = di bawah tombol "Kembali jualan"
  bukaStok: (lembar, tab, isi) => { pindah('stok'); stok.buka(lembar, tab, isi); },   // putaran 25: pembalik karcis bulan terkunci → Stok › Cocokkan · 27: Isi barang habis
  // B3 (owner 18 Nov 2026): bukti terima antar (tanda tangan & foto) — koleksi buktiTerima dibaca sekali saat dibuka (tidak didengar); mode cadangan = simulasi di panel
  bukti: { ada: () => sumberData().jenis === 'firestore', baca: (idSJ) => fb.bacaBuktiTerima(idSJ), simpan: (d) => fb.simpanBuktiTerima(d) },
  // owner 26 Nov 2026 (QR satu pintu): struk bon / faktur di-scan → Pelanggan › Bon orang itu dengan lembar bayar terbuka (pindah ditolak hak akun = kabar, tidak dibuka)
  // owner 25 Des 2026: Meja uang & Gudang bergambar — foto nota supir & bukti bayar bon lewat jalan layar Stok / Pelanggan yang sama
  fotoNota: { ada: () => sumberData().jenis === 'firestore', baca: (idBon) => fb.bacaFotoBon(idBon), simpan: (d, t) => fb.simpanFotoBon(d, t), hapus: (id, idBon) => fb.hapusFotoBon(id, idBon) },
  sesudahBayarBon: (bukti, lagi) => pelanggan.buktiDariToko(bukti, lagi),
  bukaBayarBon: (orang, isi) => { if (pindah('pelanggan') && tabKini === 'pelanggan') pelanggan.buka('bon', orang, null, orang ? { bayar: isi } : { terima: true }); } });   // owner 16 Des 2026: tanpa orang = "Terima bayar bon" (cari nama)
// owner 26 Nov 2026 (cek bon dari HP, rules v23): ringkasan bonPublik ditulis ulang dari perangkat OWNER begitu bon berubah — hanya sesudah SEMUA data terbaca
// dari server (data separuh = sisa bon salah di HP pelanggan), tidak saat offline / simulasi cadangan; satu kiriman berisi hanya ringkasan yang berbeda.
let _bpJalan = false;
// owner 16 Des 2026 (bayar bon yang rapi, rules v31): karyawan (ben / karyawan) ikut MENYEGARKAN ringkasan yang sudah ada — tablet toko yang mencatat pembayaran
// tidak lagi menunggu HP / Mac owner hidup; tautan BARU untuk orang yang punya bon tetapi belum punya tautan dibuat dari perangkat owner saja di sini (tablet
// membuatnya saat mencetak bukti — pelanggan.js). Sebelum v31 terbit pendengar bonPublik karyawan ditolak server → cekBonBoleh() salah → tidak menulis apa pun.
const BP_SEKALI = 15;
function cekBonBoleh() {
  const a = akunKini(); if (!a) return false; if (a.jenis === 'owner') return true;
  return sumberData().jenis === 'firestore' && bisaBekerja(a) && (statusFb.ditolak || []).indexOf('bonPublik') < 0;
}
// Mulus Android paket 4: dulu ±40–140 ms (Mac; ±0,5–1,4 dtk tablet) tiap 8 detik sesudah kabar APA PUN — kini hanya sesudah kabar yang bisa mengubah bon, saat jari diam.
const sinkronCekBon = pekerjaanLuang(() => [async () => {
    const a = akunKini(); if (_bpJalan || !a || !cekBonBoleh() || sumberData().jenis !== 'firestore' || statusFb.offline || !(statusFb.koleksiTotal > 0 && statusFb.koleksiSiap >= statusFb.koleksiTotal)) return;
    let d = []; try { const w = { kini: new Date().toISOString() }; d = BP.bpPerluTulis(new Date(), w); if (a.jenis === 'owner') d = d.concat(BP.bpPerluBuat(new Date(), w, BP_SEKALI)); d = d.slice(0, BP_SEKALI); } catch (e) { console.error('cek bon', e); return; }
    if (!d.length) return;
    _bpJalan = true; try { await tulisDokumen(d); } catch (e) { console.error('cek bon', e); } finally { _bpJalan = false; }
  }], { jeda: 8000, diam: 2500, paling: 120000 });
dengarkan((nama) => { if (!koleksiRingan(nama) || nama === BP.BP_KOLEKSI) sinkronCekBon(); });
window.addEventListener('online', () => sinkronCekBon());   // internet kembali: jawaban server yang isinya sama tidak lagi berbunyi sebagai kabar data
dengarkan((nama) => { versi += 1; setTimeout(periksaTablet,0); setTimeout(periksaKabarBaru, 0); setTimeout(simpanLokasiCuaca, 0); setTimeout(() => segarkanPengingat(nama), 0); });   // T1-3: daftar orang / libur berubah → gerbang ikut
// owner 26 Nov 2026: lokasi cuaca gerbang (Menu › Sistem › Perangkat › Atur) disalin ke perangkat ini — gerbang tampil SEBELUM masuk akun, saat data toko belum
// terbaca. Hanya bila dokumen setelannya SUDAH terbaca (cache kosong saat membuka ≠ owner mencabut lokasi).
function simpanLokasiCuaca() { try { if (dokDiCache('aturanToko', 'perangkat')) langitSimpanLokasi(ssAtur('perangkat').cuaca); } catch (e) { /* setelan belum terbaca */ } }

// ---- NOTIFIKASI DALAM APLIKASI (owner 21 Nov 2026) ----
// Owner (HP / Mac): titipan uang keluar, pesan, dan permintaan lain dari tablet yang BARU masuk. Akun tablet: permintaannya yang baru diputus owner.
// Pita di atas layar (ketuk = buka layarnya) + getar + bunyi pendek (sesudah layar pernah disentuh — peramban melarang bunyi sebelum itu) + lampu CPad
// (kejadian 'owner'). Owner: angka di ikon aplikasi (lencana). Pembanding pertama sesudah data lengkap tidak berbunyi. Push saat aplikasi tertutup = functions/.
let _kb = null; let _audio = null;
// notifikasi push diketuk (baru/notif/sw-notif.js): aplikasi yang sudah terbuka diberi pesan 'buka-layar'; yang baru dibuka membawa #layar di alamat
let _layarTuju = (() => { try { const x = decodeURIComponent(location.hash.slice(1)); return ['uang', 'menu'].indexOf(x) >= 0 ? x : ''; } catch (e) { return ''; } })();
try { if (navigator.serviceWorker) navigator.serviceWorker.addEventListener('message', (e) => { const d = (e && e.data) || {}; if (d.jenis === 'buka-layar' && ['uang', 'menu'].indexOf(d.layar) >= 0) pindah(d.layar); }); } catch (e) { /* tanpa service worker */ }
const dataLengkap = () => !!statusFb.masuk && statusFb.koleksiTotal > 0 && statusFb.koleksiSiap >= statusFb.koleksiTotal;
document.addEventListener('pointerdown', () => { try { if (!_audio) { const C = window.AudioContext || window.webkitAudioContext; if (C) _audio = new C(); } if (_audio && _audio.state === 'suspended') _audio.resume(); } catch (e) { /* tanpa bunyi */ } }, { passive: true });
function bunyiKabar() {
  try { if (!_audio || _audio.state !== 'running') return; const t = _audio.currentTime;
    [880, 1320].forEach((f, i) => { const o = _audio.createOscillator(); const gn = _audio.createGain(); const m = t + i * 0.18; o.frequency.value = f;
      gn.gain.setValueAtTime(0.0001, m); gn.gain.exponentialRampToValueAtTime(0.25, m + 0.02); gn.gain.exponentialRampToValueAtTime(0.0001, m + 0.16);
      o.connect(gn); gn.connect(_audio.destination); o.start(m); o.stop(m + 0.17); }); } catch (e) { /* tanpa bunyi */ }
}
function lencanaIkon(n) { try { if (n > 0 && navigator.setAppBadge) navigator.setAppBadge(n).catch(() => {}); else if (navigator.clearAppBadge) navigator.clearAppBadge().catch(() => {}); } catch (e) { /* peramban tanpa lencana */ } }
function tampilKabarBaru(r) {
  const k = document.getElementById('kabarBaru'); if (!k) return;
  const j = document.createElement('b'); j.textContent = r.judul; const i = document.createElement('div'); i.textContent = r.isi; k.replaceChildren(j, i);
  k.classList.toggle('awas', !!r.awas); k.hidden = false; k.classList.remove('masuk'); void k.offsetWidth; k.classList.add('masuk');
  k.onclick = () => { k.hidden = true; pindah(r.layar); };
  clearTimeout(k._t); k._t = setTimeout(() => { k.hidden = true; }, 12000);
  try { if (navigator.vibrate) navigator.vibrate([120, 80, 120]); } catch (e) { /* tanpa getar */ }
  bunyiKabar(); if (asliAda()) lampuKejadian('owner');
}
const vapidNotif = () => { const d = cacheMentah('aturan').find((x) => String(x.id) === 'notif'); return d && d.vapid ? String(d.vapid) : ''; };   // kunci web push proyek (sama dengan Menu › Perangkat)
function periksaKabarBaru() {
  try { const al = akunKini(); loncengSegarkan(al && al.uid !== undefined && bisaBekerja(al) && (sumberData().jenis === 'cadangan' || dataLengkap()) ? al : null); } catch (e) { console.error('lonceng', e); }
  if (q.get('cadangan') || sumberData().jenis !== 'firestore') { _kb = null; return; }
  const a = akunKini(); if (!a || !a.uid || !dataLengkap()) { _kb = null; return; }
  if (_layarTuju) { const t = _layarTuju; _layarTuju = ''; try { history.replaceState(null, '', location.pathname + location.search); } catch (e) { /* alamat tetap */ } pindah(t); }
  if (asliAda() && fb.uidMasuk() && _ntSegar !== fb.uidMasuk()) { _ntSegar = fb.uidMasuk(); ntSegarkan().catch(() => {}); }   // token push tablet yang diganti Google
  // ARS-4: HP / Mac owner (bukan aplikasi tablet) — token push peramban disegarkan diam-diam tanpa minta izin; dokumen notifOwner yang dibuang server pulih
  const ao = akunAsli(); const uidO = ao && ao.jenis === 'owner' ? String(ao.uid || '') : '';
  if (!asliAda() && uidO && _nhSegar !== uidO) { _nhSegar = uidO; nhSegarkan(vapidNotif()).catch(() => {}); }
  const baru = kbSidik(a); const ev = kbBanding(_kb, baru); _kb = baru;
  if (baru.owner) lencanaIkon(baru.n);
  const r = kbRingkas(ev); if (r) tampilKabarBaru(r);
}

// ---- perpindahan layar: tiap layar punya <main> sendiri yang disembunyikan, supaya keranjang Jual tidak hilang saat pindah ----
const KUNCI_TAB = 'miqbal_baru_tab';
let sekarangCadangan = null;   // mode cadangan: "sekarang" = saat cadangan diunduh
const ringkasan = pasangLayarRingkasan(document.getElementById('layarRingkasan'), { lonceng: pintuLonceng, akun: () => akunKini(), gantiMode, mode: () => mode, sekarang: () => sekarangCadangan, statusRingkas, pindah: (t) => pindah(t),
  keTujuan: (t) => keTujuan(t),   // putaran 40: ketukan dasbor owner → layar sumber angkanya (keTujuan didefinisikan di bawah; dipanggil sesudah semua layar terpasang)
  // owner 26 Nov 2026 (Dasbor sensus B109): keadaan data untuk cap "data per HH.MM" (firebase.js dataPer; cadangan = saat diunduh)
  dataPer: () => Object.assign({ jenis: sumberData().jenis, keterangan: sumberData().keterangan, masuk: !!statusFb.masuk }, statusFb.dataPer || {}) });
const stok = pasangLayarStok(document.getElementById('layarStok'), { lonceng: pintuLonceng, akun: () => akunKini(), gantiMode, mode: () => mode, sekarang: () => sekarangCadangan, statusRingkas, versiData: () => versi, keranjangJual: () => layar.keadaan.baca(), bukaHarga: (keluarga) => { pindah('harga'); harga.buka(keluarga); }, keTujuan: (t) => keTujuan(t),
  // paket P8 (owner 27 Nov 2026, A94 · rules v26): foto nota kedatangan — owner & tablet Penjaga laci; tanda ringan ikut (arsip-foto-logika afTandaDari); mode cadangan = simulasi
  foto: { ada: () => sumberData().jenis === 'firestore', baca: (idBon) => fb.bacaFotoBon(idBon), simpan: (d, t) => fb.simpanFotoBon(d, t), hapus: (id, idBon) => fb.hapusFotoBon(id, idBon) } });
// owner 26 Nov 2026 (cek bon dari HP): proyekId = proyek uji bila dipasang (tautan cek bon menyebutnya), '' = proyek toko
const pelanggan = pasangLayarPelanggan(document.getElementById('layarPelanggan'), { cekBonBoleh: () => cekBonBoleh(), proyekId: () => ((fb.proyekUji && fb.proyekUji()) || {}).projectId || '', lonceng: pintuLonceng, akun: () => akunKini(), gantiMode, mode: () => mode, sekarang: () => sekarangCadangan, statusRingkas, pindah: (t) => pindah(t),
  keTujuan: (t) => keTujuan(t) });   // owner 7 Okt: lembar bon → Kartu piutang berkop di Laporan (keTujuan didefinisikan di bawah; dipanggil saat ketukan)
// owner 22 Nov 2026 (sidik jari Tahap A): pintu Menu tablet — nyalakan / matikan (orang pilihan owner yang jaga), intip uang (orang lain jaga)
function tutupIntip() { if (!_intip) return; _intip = false; segarkanUang(); try { menu.gambar(); } catch (e) { /* Menu belum terpasang */ } }
const sidikMenu = {
  lokal: () => sjLokal(), ada: () => _sjAda, akunAsli: () => akunAsli(), intip: () => intipAktif(), tutupIntip: () => tutupIntip(),
  async nyalakan() {
    const r = SJ.sjSusunNyala(akunKini(), akunAsli(), sjWaktu()); if (r.tolak) return { ok: false, kalimat: r.tolak };
    try { await penandaPasang(); await sidikJariKunci(); }
    catch (e) { const t = penandaTolak(e); try { await penandaHapus(); } catch (x) { /* tidak ada yang perlu dihapus */ } return { ok: false, kalimat: t.batal ? 'Dibatalkan — sidik jari tetap mati' : 'Sidik jari TIDAK menyala: ' + t.kalimat }; }
    sjSimpan(r.lokal); return { ok: true, kalimat: 'Sidik jari owner MENYALA di tablet ini — mati sendiri kalau ada jari baru didaftarkan di Setelan tablet' };
  },
  async matikan() { try { await penandaHapus(); } catch (e) { /* aplikasi lama / sudah tidak ada */ } sjSimpan(null); _intip = false; segarkanUang(); return { ok: true, kalimat: 'Sidik jari owner dimatikan di tablet ini — masuk pakai PIN' }; },
  async mintaIntip() {
    if (!SJ.sjBolehIntip(akunKini(), sjLokal(), akunAsli())) return { ok: false, kalimat: 'Intip uang tidak bisa: sidik jari owner mati, atau akun tablet belum ditandai membaca data uang' };
    try { await sidikJariKunci(); }
    catch (e) { const t = penandaTolak(e); if (e && (e.code === 'BIOMETRIK_HANGUS' || e.code === 'PENANDA_TIDAK_ADA')) { sjMatiHangus(e.code === 'BIOMETRIK_HANGUS'); return { ok: false, kalimat: 'Sidik jari owner DIMATIKAN: ' + t.kalimat + (e.code === 'BIOMETRIK_HANGUS' ? ' — owner dikabari' : '') }; }
      return { ok: false, kalimat: t.batal ? 'Intip dibatalkan' : 'Sidik jari: ' + t.kalimat }; }
    _intip = true; _sentuh = Date.now(); segarkanUang();
    return { ok: true, kalimat: 'Intip uang terbuka — tertutup sendiri sesudah ' + SJ.sjIntipDetik() + ' detik tidak disentuh' };
  },
};
// owner 23 Nov 2026 (sidik jari Tahap B): PUTUSAN OWNER DI TABLET — sandi akun owner terkunci penanda jari di perangkat ini (OW.OW_KUNCI); tiap putusan = tempel
// jari → sandi dibuka sekali → fb.tulisSebagaiOwner (sesi owner sementara) → keluar. Sandi tidak pernah disimpan terbuka; variabelnya dibuang sesudah dipakai.
const owLokal = () => { try { return OW.owBaca(localStorage.getItem(OW.OW_KUNCI)); } catch (e) { return null; } };
const owSimpan = (o) => { try { if (o) localStorage.setItem(OW.OW_KUNCI, JSON.stringify(o)); else localStorage.removeItem(OW.OW_KUNCI); } catch (e) { /* perangkat menolak */ } };
const ownerTablet = {
  keadaan: () => OW.owKeadaan(owLokal(), akunAsli(), adaMetode('Biometrik', 'rahasiaBuka') === true),
  daftar: () => OW.owDaftar(new Date()),
  async nyalakan(sandi) {
    const a = akunAsli(); if (!a || !sandi) return { ok: false, kalimat: 'Ketik sandi akun owner dulu' };
    if (adaMetode('Biometrik', 'rahasiaBuka') !== true) return { ok: false, kalimat: 'Aplikasi tablet ini belum bisa — pasang APK terbaru dulu' };
    const v = await fb.tulisSebagaiOwner(sandi, [], []); if (!v.ok) return { ok: false, kalimat: v.salahSandi ? 'Sandi owner salah — tidak disimpan' : (v.pesan || 'Sandi owner belum bisa diperiksa') };
    let pasangUlang = false;
    // kunci hangus / hilang → dipasang baru; Tahap A ditandai mati DULU (hangus = kabar ke owner) supaya pemasangan ulang tidak diam-diam menyalakannya lagi
    try { const c = await penandaCek(); if (c.hangus) sjMatiHangus(true); else if (!c.ada) sjMatiHangus(false); if (!c.ada || c.hangus) { await penandaPasang(); pasangUlang = true; }
      const r = await rahasiaSimpan(sandi); owSimpan({ data: r.data, iv: r.iv, uid: a.uid, dipasang: new Date().toISOString() }); }
    catch (e) { const t = penandaTolak(e); return { ok: false, kalimat: t.batal ? 'Dibatalkan — putusan owner tetap mati' : 'Tidak menyala: ' + t.kalimat }; }
    return { ok: true, kalimat: 'Putusan owner di tablet MENYALA — tiap putusan = tempel jari owner' + (pasangUlang ? ' (kunci sidik jari tablet dipasang baru — pastikan HANYA jari lu yang terdaftar di Setelan tablet)' : '') };
  },
  matikan() { owSimpan(null); return { ok: true, kalimat: 'Putusan owner di tablet dimatikan — sandi owner yang terkunci dihapus dari tablet ini' }; },
  async putus(id, aksi, alasan) {
    const L = owLokal(); if (!OW.owNyala(L, akunAsli())) return { ok: false, kalimat: 'Putusan owner di tablet mati — nyalakan dulu' };
    const cek = OW.owSusunPutus(id, aksi, alasan, sjWaktu()); if (cek.tolak) return { ok: false, kalimat: cek.tolak };
    let sandi = '';
    try { sandi = String((await rahasiaBuka(L, OW.owNamaAksi(aksi) + ' · putusan owner', 'Tempelkan jari owner')).teks || ''); }
    catch (e) { const g = OW.owArtiGagal(e); if (g.matikan) owSimpan(null); if (g.hangus) sjMatiHangus(true); const t = penandaTolak(e);
      return { ok: false, kalimat: t.batal ? 'Dibatalkan — belum diputus' : 'Belum diputus: ' + (g.kalimat || t.kalimat) }; }
    const R = OW.owSusunPutus(id, aksi, alasan, sjWaktu()); if (R.tolak) { sandi = ''; return { ok: false, kalimat: R.tolak }; }   // dihitung ulang SESUDAH jari (data terbaru)
    const h = await fb.tulisSebagaiOwner(sandi, R.dokumen || [], R.hapus || []); sandi = '';
    if (h.salahSandi) owSimpan(null);
    return h.ok ? { ok: true, kalimat: OW.owNamaAksi(aksi) + ' — tersimpan atas nama owner (' + OW.OW_DI + ')' } : { ok: false, kalimat: h.pesan || 'Belum tersimpan' };
  },
};
// owner 26 Nov 2026 (stok minus, label & kepatuhan — "pasang notifikasi"): sumber pengingat yang dihitung modulnya sendiri (tanpa impor balik ke sistem-logika).
// Kalender kepatuhan = owner & Penjaga laci (aturanToko/kepatuhan dibaca ben sejak rules v22); kemasan & buku minus = semua akun yang bekerja (data stok dibaca semua).
function sumberPatuh() { const a = akunKini(); if (!a || !(a.jenis === 'owner' || (a.jenis === 'aktif' && peranKanon(a.peran) === 'penjagaLaci'))) return []; try { return ptSumberPengingat(sekarangCadangan || new Date()); } catch (e) { console.error('pengingat kepatuhan', e); return []; } }
function sumberGudang() { const a = akunKini(); if (!a || !(a.jenis === 'owner' || a.jenis === 'aktif')) return []; const k = sekarangCadangan || new Date(); const out = [];
  try { gdSumberPengingat(k).forEach((x) => out.push(x)); } catch (e) { console.error('pengingat stok minus', e); }
  try { lbSumberPengingat(k).forEach((x) => out.push(x)); } catch (e) { console.error('pengingat kemasan', e); }
  // opname kejutan: hanya owner (setelannya aturanToko/opnameKejutan tidak terbaca staf; yang dihitung tidak boleh tahu lebih dulu)
  if (a.jenis === 'owner') { try { sgSumberPengingat(k).forEach((x) => out.push(x)); } catch (e) { console.error('pengingat opname kejutan', e); } }
  return out; }
function sumberPeringatan() { const a = akunKini(); if (!a || a.jenis !== 'owner') return []; try { return pwSumberPengingat(sekarangCadangan || new Date()).concat(sumberLaci(), sumberEvaluasi()); } catch (e) { console.error('pengingat peringatan uang', e); return sumberLaci().concat(sumberEvaluasi()); } }
// paket P6: selisih laci (laci-logika) ikut lokal.peringatan — owner saja (dipanggil dari sumberPeringatan sesudah pemeriksaan owner); galatnya tidak mematikan peringatan uang
function sumberLaci() { try { return lhSumberPengingat(sekarangCadangan || new Date()); } catch (e) { console.error('pengingat selisih laci', e); return []; } }   // paket P3: angka uang = owner saja
// owner 2 Jan 2027 (Laporan › Evaluasi): evaluasi yang belum ditulis & batas rencana B yang kena — owner saja (dipanggil dari sumberPeringatan sesudah pemeriksaan owner)
function sumberEvaluasi() { try { return evSumberPengingat(sekarangCadangan || new Date()); } catch (e) { console.error('pengingat evaluasi', e); return []; } }
// Lonceng: pengingat TIGA jenis paket ini yang sudah jatuh (lewat & hari ini), untuk orang yang diingatkan (Atur pengingat › ke) — owner melihat semuanya.
const LC_JENIS = ['patuh', 'kemasan', 'minus'];
LC_JENIS.push('anggaran', 'susut', 'hpp', 'harga', 'untungKg', 'kas');   // paket P3 (owner 27 Nov 2026): peringatan uang ikut berbunyi di lonceng (owner saja — sumbernya hanya dihitung untuk owner)
LC_JENIS.push('kejutan');   // paket P5 (owner 27 Nov 2026): + opname kejutan (sumbernya hanya di perangkat owner)
LC_JENIS.push('evaluasi');   // owner 2 Jan 2027: evaluasi usaha belum ditulis & batas rencana B (owner saja)
LC_JENIS.push('laci', 'jelaskan');   // paket P6 (owner 27 Nov 2026, A119 + A82): selisih laci berulang & belum dijelaskan (owner saja)
// Mulus Android paket 4: menghitungnya ±50 ms Mac (akun tablet) / ±140 ms (owner) = separuh lebih dari tiap "macet" di tablet, padahal pengingat berubah dalam hitungan
// hari. Pertama kali untuk akun & hari itu dihitung langsung (peta "sudah dibuka" lonceng butuh daftar utuh); sesudahnya lonceng memakai hasil terakhir, dan
// kabar data menyegarkannya DI LATAR saat jari diam, dipotong per bahan (buku stok, kemasan, opname, kepatuhan, gudang).
let _pgAda = { untuk: '', isi: [] };
const pgUntuk = (a) => (a ? [a.uid || '', a.operatorId || '', a.nama || '', a.jenis, a.peran || '', (sekarangCadangan || new Date()).toDateString()].join('|') : '');
function pengingatLonceng(a) {
  const u = pgUntuk(a); if (_pgAda.untuk !== u) _pgAda = { untuk: u, isi: pengingatLoncengHitung(a) };
  return _pgAda.isi;
}
const pengingatDiLatar = pekerjaanLuang(() => { const a = akunKini(); if (!a || _pgAda.untuk !== pgUntuk(a)) return [];   // belum pernah dihitung untuk akun ini: jalur langsung di atas
  const B = {};
  return [() => ingatStokKarung(), () => ingatStokKemasan()].concat(opnameLangkah(), [() => opnamePenuh(), () => { B.patuh = sumberPatuh(); }, () => { B.gudang = sumberGudang(); }, () => { B.peringatan = sumberPeringatan(); }, () => {
    const b = akunKini(); const u = pgUntuk(b); if (_pgAda.untuk !== u) return; const isi = pengingatLoncengHitung(b, B);
    if (JSON.stringify(isi) === JSON.stringify(_pgAda.isi)) return; _pgAda = { untuk: u, isi }; periksaKabarBaru(); }]); }, { jeda: 1200, diam: 1500, paling: 60000, renggang: 120000 });
// koleksi ringan yang memang dibaca pengingat: keadaan pengingat, cek gudang, kepatuhan, cadangan, tagihan (janji), pesan ke owner
const PENGINGAT_BACA = new Set(['pengingat', 'cekGudang', 'kepatuhanCek', 'cadanganCatatan', 'tagihPelanggan', 'persetujuan']);
// nota & tulisan stok harian: paling sering tiap 2 menit; yang mengubah keadaan pengingat sendiri (diselesaikan, dicek, setelan) = sekarang juga, sesudah jari diam
function segarkanPengingat(nama) { if (koleksiRingan(nama) && !PENGINGAT_BACA.has(nama)) return; pengingatDiLatar(nama === 'pengingat' || nama === 'cekGudang' || nama === 'kepatuhanCek' || nama === 'aturanToko' || nama === '__sumber__'); }
function pengingatLoncengHitung(a, bahan) {   // bahan = sumber yang sudah dihitung pekerjaan latar; kosong = dihitung sekarang
  if (!a || !(a.jenis === 'owner' || a.jenis === 'aktif')) return []; const k = sekarangCadangan || new Date(); const nama = String(a.nama || '').trim().split(/\s+/)[0].toLowerCase();
  try { return ingatPerVersi('lcPengingat|' + k.toISOString().slice(0, 10) + '|' + (a.uid || '') + '|' + nama, () => ssPengingat(k, bahan || { peringatan: sumberPeringatan(), patuh: sumberPatuh(), gudang: sumberGudang() }).aktif
    .filter((p) => (LC_JENIS.indexOf(p.jenis) >= 0 || (a.jenis === 'owner' && String(p.id).indexOf('cadOto|') === 0)) && p.sisa <= 0 && (a.jenis === 'owner' || (p.ke || []).some((n) => String(n || '').trim().split(/\s+/)[0].toLowerCase() === nama)))
    .map((p) => ({ id: p.id, jenis: p.jenis, teks: p.teks, ket: p.ket || '', sisaTeks: p.sisaTeks, jatuh: p.jatuhEfektif || p.jatuh }))); } catch (e) { console.error('lonceng pengingat', e); return []; }
}
let _cadOto = null;   // owner 18 Des 2026: penjalan cadangan otomatis — dipasang sesudah Menu (Menu menggambar keadaannya lewat opsi.cadOto)
// Menu (putaran 14): laci N1 + pita jam + Sistem (SS1–SS5). Tujuan baris = layar lain lewat pintu yang sama dengan ketukan di layar itu.
const menu = pasangLayarMenu(document.getElementById('layarMenu'), { lonceng: pintuLonceng,
  buktiFoto: { ada: () => sumberData().jenis === 'firestore', simpan: (d) => fb.simpanFotoBukti(d), baca: (t) => fb.bacaFotoBukti(t) },   // owner 28 Nov 2026 (rules v27): foto bukti tugas owner
  serahLaci: { baca: () => serahWajib(), selesai: () => serahSelesai() },   // owner 28 Nov 2026: serah terima laci saat ganti jaga (kartu paling atas Menu tablet)
  gantiMode, mode: () => mode, sekarang: () => sekarangCadangan, statusRingkas, pindah: (t) => pindah(t),
  bukaStok: (lembar, tab, isi) => { pindah('stok'); stok.buka(lembar, tab, isi); }, bukaPelanggan: (keluarga, orang) => { pindah('pelanggan'); pelanggan.buka(keluarga, orang); }, bukaHarga: (keluarga, t) => { pindah('harga'); harga.buka(keluarga, t); }, bukaUang: (keluarga, t) => { pindah('uang'); uang.buka(keluarga, t); }, bukaLaporan: (keluarga, t) => { pindah('laporan'); laporan.buka(keluarga, t); }, bukaJual: (lembar) => { pindah('jual'); layar.keadaan.setel({ lembar, kabar: '' }); },
  lokal: () => ({ antre: statusFb.antre || [], idPerangkat: fb.idPerangkat(), namaPerangkat: fb.perangkatRingkas(), pemegang: fb.pemegangPerangkat(), lokasi: fb.lokasiPerangkat(), koleksiSiap: statusFb.koleksiSiap, koleksiTotal: statusFb.koleksiTotal, offline: statusFb.offline,
    pajak: (() => { const a = akunKini(); if (!a || a.jenis !== 'owner') return []; try { return pjSumberPengingat(sekarangCadangan || new Date()); } catch (e) { console.error('pengingat pajak', e); return []; } })(),
    uang: (() => { const a = akunKini(); if (!a || a.jenis !== 'owner') return []; try { return khSumberPengingat(sekarangCadangan || new Date()); } catch (e) { console.error('pengingat uang', e); return []; } })(),
    peringatan: sumberPeringatan(), patuh: sumberPatuh(), gudang: sumberGudang() }),   // putaran 24: pengingat pajak, owner saja · 26 Nov 2026: kalender kepatuhan (owner & Penjaga laci), kemasan & buku minus (semua)
  periksaSambungan: () => fb.periksaSambungan(4000), setelLokasi: (id) => fb.setelLokasi(id), namaiPerangkat: (n) => fb.namaiPerangkat(n),
  akun: akunKini, statusUang: () => statusFb.uang, antreLokal: () => fb.antreLokal(), buangDitolak: (id) => fb.buangDitolak(id), tulisUlangDitolak: (id, ubah) => fb.tulisUlangDitolak(id, ubah),
  // hemat baca (owner 7 Okt 2026): Menu › Toko ini › Perangkat & antrean › Hemat baca — keadaan, daftar siap-nyala, saklar perangkat ini, tombol baca penuh
  hemat: () => fb.hematKeadaan(), hematSiap: () => fb.hematSiapNyala(), setelSaklarHemat: (v) => fb.setelSaklarHemat(v), hematBacaPenuh: (sebab) => fb.hematBacaPenuh(sebab),
  hematMintaSemua: () => fb.hematMintaSemua(), muatUlang: () => location.reload(), sidik: sidikMenu, ownerTablet,
  // paket P8 (owner 27 Nov 2026): log hari lain / riwayat satu catatan (B81) & arsip foto per bulan (A94) — dibaca sekali saat diketuk (owner saja); tautan Dasbor (B103) menyebut proyek uji
  bacaLog: (saring, batas) => fb.bacaLog(saring, batas), bacaFotoBulan: (key) => fb.bacaFotoBulan(key), proyekId: () => ((fb.proyekUji && fb.proyekUji()) || {}).projectId || '',
  cadOto: () => _cadOto });
// owner 18 Des 2026: cadangan otomatis — isi berkas lewat jalur tombol Unduh (opsi yang sama: bacaLog & hemat), hanya owner + Chrome + folder dipilih + saklar nyala
_cadOto = pasangCadanganOtomatis({ akun: () => akunKini(), lengkap: () => dataLengkap(), kini: () => new Date(), perangkat: () => fb.perangkatRingkas(),
  waktu: () => { const d = new Date(); return { tanggal: _coHari(d), jam: _coJam(d), kini: d.toISOString(), idUnik: () => Date.now() + Math.random() }; },
  opsi: { bacaLog: (saring, batas) => fb.bacaLog(saring, batas), hemat: () => fb.hematKeadaan() }, tulis: (r) => tulisDokumen(r.dokumen || []),
  segarkan: () => { try { menu.gambar(); } catch (e) { /* Menu belum siap */ } } });
// Harga & Pemasok (putaran 17): layar keenam, dibuka dari Menu (baris Pemasok & utang · Katalog harga · cari) dan Stok → Gudang → "Apa yang harus dibeli"; di Mac ada di menu samping.
const harga = pasangLayarHarga(document.getElementById('layarHarga'), { lonceng: pintuLonceng, akun: () => akunKini(), gantiMode, mode: () => mode, sekarang: () => sekarangCadangan, statusRingkas, pindah: (t) => pindah(t),
  bukaStok: (lembar, tab, isi) => { pindah('stok'); stok.buka(lembar, tab, isi); },   // putaran 27: Isi barang habis dari katalog
  // owner 7 Okt: foto bon pemasok — koleksi fotoBon dibaca sekali saat bon dibuka (tidak didengar); di mode cadangan = simulasi di memori layar
  foto: { ada: () => sumberData().jenis === 'firestore', baca: (idBon) => fb.bacaFotoBon(idBon), simpan: (d) => fb.simpanFotoBon(d, AF.afTandaDari(d)), hapus: (id, idBon) => fb.hapusFotoBon(id, idBon) },
  keTujuan: (t) => keTujuan(t) });   // putaran 29: "catat isi rekening dulu" dari lembar bayar bon → Uang › Pindah uang (keTujuan didefinisikan di bawah; dipanggil saat ketukan)
// Uang (putaran 18): layar ketujuh — Uang keluar · Orang & upah · Owner & toko · Pindah uang · Tutup hari · Tutup buku. Dibuka dari Menu; di Mac ada di menu samping.
// putaran 25: daftar periksa Kunci bulan membaca kiriman tertahan/ditolak di perangkat ini + nota yang diparkir di Jual (keadaan lokal, bukan server)
const parkirJual = () => { try { const k = layar.keadaan.baca(); return (k.antrean || []).filter((a) => a.id !== k.aktifId).map((a) => ({ pada: (a.beku || {}).pada || null, pelanggan: (a.beku || {}).pelanggan || '', n: (((a.beku || {}).items) || []).length })); } catch (e) { return []; } };
const lokalPerangkat = () => ({ antre: statusFb.antre || [], menunggu: statusFb.menunggu || 0, idPerangkat: fb.idPerangkat(), namaPerangkat: fb.perangkatRingkas(), pemegang: fb.pemegangPerangkat(), offline: statusFb.offline,
  // Paket C (7 Okt): kartu "Pemeriksaan sesudah tutup buku" — koleksi yang belum dimuat / ditolak server = "belum bisa diperiksa", bukan lulus
  koleksiSiap: statusFb.koleksiSiap, koleksiTotal: statusFb.koleksiTotal, ditolak: statusFb.ditolak || [],
  antreLokal: (() => { try { return fb.antreLokal(); } catch (e) { return { belum: [], ditolak: [] }; } })(), parkir: parkirJual(),
  // owner 7 Okt: tutup buku butuh baca penuh sesi ini saat hemat baca nyala. #111 × Paket C: `hemat.belumLengkap` (SATU sumber hemat-baca.js hbBelumLengkap) →
  // uang.js muatData → pstKurang (kartu pemeriksaan sesudah tutup buku "?"), daftar periksa kunci bulan, perkiraan kuota, Lanjutkan/Batalkan tutup buku
  hemat: (() => { try { return fb.hematKeadaan(); } catch (e) { return { nyala: false }; } })() });
const uang = pasangLayarUang(document.getElementById('layarUang'), { lonceng: pintuLonceng, akun: () => akunKini(), gantiMode, mode: () => mode, sekarang: () => sekarangCadangan, statusRingkas, pindah: (t) => pindah(t), lokal: lokalPerangkat,
  // owner 26 Nov 2026 (kas kecil): foto nota uang keluar — koleksi fotoBon yang sama dengan foto bon pemasok (idBon 'uk-' + id catatan), owner saja
  foto: { ada: () => sumberData().jenis === 'firestore', baca: (idBon) => fb.bacaFotoBon(idBon), simpan: (d) => fb.simpanFotoBon(d, AF.afTandaDari(d)), hapus: (id, idBon) => fb.hapusFotoBon(id, idBon) },
  bukaStok: (lembar, tab, isi) => { pindah('stok'); stok.buka(lembar, tab, isi); } });   // putaran 39: kartu Cek wadah K5 → Stok › Wadah literan
// Laporan & Dokumen (putaran 19): layar kedelapan — Laba · Harian · Bulanan · Neraca · Dokumen (berkop, paket bank, dokumen kecil) · Setelan (kop & identitas). Dibuka dari Menu; di Mac ada di menu samping.
// keTujuan = satu pintu ke layar lain dengan bentuk tujuan yang sama dengan baris Menu ({ ke, keluarga, tab, lembar, sistem }).
// paket KPI laba (owner 24 Nov 2026): { ke: 'jual', jalur: 'riwayat', rwBuka: kunci } membuka satu nota di Jual › Riwayat (nota terbesar Laporan & Dasbor).
const keTujuan = (t) => { if (!t) return; if (t.ke === 'stok') { pindah('stok'); stok.buka(t.lembar || null, t.tab || null, t.isi || null); } else if (t.ke === 'pelanggan') { pindah('pelanggan'); pelanggan.buka(t.keluarga || 'kenali', t.orang || null, t.tab || null); } else if (t.ke === 'harga') { pindah('harga'); harga.buka(t.keluarga || 'katalog', t); } else if (t.ke === 'uang') { pindah('uang'); uang.buka(t.keluarga || 'keluar', t); } else if (t.ke === 'laporan') { pindah('laporan'); laporan.buka(t.keluarga || 'laba', t); } else if (t.ke === 'sistem') { pindah('menu'); menu.buka && menu.buka(t.sistem || 'perangkat', t.tab || null); } else if (t.ke === 'jual' && t.lembar) { pindah('jual'); layar.keadaan.setel({ lembar: t.lembar, kabar: '' }); } else if (t.ke === 'jual' && t.jalur === 'riwayat') { pindah('jual'); layar.keadaan.setel({ jalur: 'riwayat', lembar: null, pilih: null, kabar: '', rwCari: t.rwBuka ? String(t.rwBuka).slice(-6) : '', rwPeriode: 'semua', rwJenis: '', rwCara: '', rwBatal: false, rwN: 50, rwBuka: t.rwBuka || null }); } else pindah(t.ke); };
// hemat baca nyala (#111): Laporan › Pajak menahan rekap konsultan & catat setoran selama data pajak di perangkat ini belum lengkap (SATU sumber firebase.js hematKeadaan)
const laporan = pasangLayarLaporan(document.getElementById('layarLaporan'), { lonceng: pintuLonceng, akun: () => akunKini(), gantiMode, mode: () => mode, sekarang: () => sekarangCadangan, statusRingkas, pindah: (t) => pindah(t), keTujuan,
  hemat: () => { try { return fb.hematKeadaan(); } catch (e) { return { nyala: false }; } } });
const LAYAR_ADA = { jual: akar, ringkasan: document.getElementById('layarRingkasan'), stok: document.getElementById('layarStok'), pelanggan: document.getElementById('layarPelanggan'), menu: document.getElementById('layarMenu'), harga: document.getElementById('layarHarga'), uang: document.getElementById('layarUang'), laporan: document.getElementById('layarLaporan') };
// GERAK PINDAH LAYAR (owner 29 Sep: "lebih hidup, lebih intuitif — dari segi motion terutama"): layar baru datang dari ARAH tab yang dituju
// (kanan = tab sesudahnya, kiri = sebelumnya) dan penanda menu meluncur ke tab aktif — orang merasa di mana ia berada.
const URUT_TAB = ['ringkasan', 'stok', 'jual', 'pelanggan', 'menu', 'harga', 'uang', 'laporan'];
let tabKini = null;
// tempat untuk pencatat tersendat: nama layar + tab yang sedang aktif di layar itu (dibaca dari layar HANYA saat ada kejadian yang dicatat)
const NAMA_LAYAR = { jual: 'Jual', ringkasan: 'Ringkasan', stok: 'Stok', pelanggan: 'Pelanggan', menu: 'Menu', harga: 'Harga', uang: 'Uang', laporan: 'Laporan' };
pasangUkurMulus({ tempat: () => { const el = LAYAR_ADA[tabKini]; if (!el) return 'gerbang masuk'; const seg = el.querySelector('.jalur .seg.aktif, .seg.aktif'); const lembar = el.querySelector('.lembar:not(.tirai) .label');
  return NAMA_LAYAR[tabKini] + (seg && seg.textContent ? ' › ' + seg.textContent.trim().slice(0, 24) : '') + (lembar && lembar.textContent ? ' · lembar ' + lembar.textContent.trim().slice(0, 24) : ''); } });
// Web Animations pada ANAK <main> (lihat gerak.css §1): animasi CSS dasar anak tidak disentuh, jadi tidak ada yang terputar ulang sesudahnya.
const DATANG_KECUALI = '.latar-bola, .jual-keranjang, .lembar, .tetes-terbang, input';
function datangkan(el, dari, ke) {
  if (!el || dari === ke || !dari || typeof el.animate !== 'function') return;
  if (kurangiGerak()) return;   // owner 4 Des 2026: saklar Animasi per perangkat (inti/tanpa-gerak.js) atau "kurangi gerakan"
  const geser = URUT_TAB.indexOf(ke) > URUT_TAB.indexOf(dari) ? 26 : -26; let i = 0;
  Array.from(el.children).forEach((c) => {
    if (c.matches(DATANG_KECUALI)) return;
    c.animate([{ opacity: 0, transform: 'translateX(' + geser + 'px)' }, { opacity: 1, transform: 'none' }], { duration: 380, delay: Math.min(120, i * 30), easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' });
    i += 1;
  });
}
/** Penanda (pil emas) di bawah petak aktif: menu bawah (HP/tablet) & menu samping (Mac). Diukur dari petaknya → ikut lebar layar. */
function geserPenanda() {
  const nav = document.querySelector('.nav'); const side = document.querySelector('.side');
  const pasangDi = (wadah, aktif, sumbu) => {
    if (!wadah) return; let p = wadah.querySelector(':scope > .penanda');
    if (!p) { p = document.createElement('span'); p.className = 'penanda'; p.setAttribute('aria-hidden', 'true'); wadah.prepend(p); }
    if (!aktif || aktif.hidden || !aktif.offsetParent) { p.classList.remove('ada'); return; }
    const sasaran = sumbu === 'y' ? (aktif.querySelector('.ikon') || aktif) : aktif;
    const wr = wadah.getBoundingClientRect(); const r = sasaran.getBoundingClientRect();
    p.style.setProperty('--x', Math.round(r.left - wr.left + (wadah.scrollLeft || 0)) + 'px'); p.style.setProperty('--y', Math.round(r.top - wr.top + (wadah.scrollTop || 0)) + 'px');
    p.style.setProperty('--w', Math.round(r.width) + 'px'); p.style.setProperty('--h', Math.round(r.height) + 'px');
    if (!p.classList.contains('ada')) { p.classList.add('diam'); void p.offsetWidth; p.classList.add('ada'); requestAnimationFrame(() => p.classList.remove('diam')); }
  };
  pasangDi(nav, nav && nav.querySelector('[data-tujuan].aktif'), 'x');
  pasangDi(side, side && side.querySelector('.item[data-tujuan].aktif'), 'y');
}
window.addEventListener('resize', () => nanti(geserPenanda));
// owner 23 Nov 2026: dock (menu bawah HP & tablet) bisa DILIPAT jadi tombol bulat — rak & keranjang memakai layar penuh. Diingat per perangkat; sesudah
// dock naik lagi penanda emasnya diukur ulang (selama terlipat dock mengecil, ukurannya tidak bisa dipakai).
const KUNCI_DOCK = 'miqbal_dock_lipat_v1';
function dockLipat(lipat, simpan) {
  document.body.classList.toggle('dock-lipat', !!lipat);
  if (simpan) { try { localStorage.setItem(KUNCI_DOCK, lipat ? '1' : '0'); } catch (e) { /* perangkat menolak: berlaku sampai halaman dimuat ulang */ } }
  if (!lipat) setTimeout(() => nanti(geserPenanda), 520);
}
try { dockLipat(localStorage.getItem(KUNCI_DOCK) === '1', false); } catch (e) { /* bawaan: dock terbuka */ }
document.addEventListener('click', (ev) => { const b = ev.target && ev.target.closest ? ev.target.closest('[data-dock]') : null; if (!b) return; ev.preventDefault(); dockLipat(b.dataset.dock === 'lipat', true); });
// owner 28 Nov 2026 (rules v27): layar Harga & Pemasok terbuka untuk orang di tablet bila owner mengizinkan perannya (Hak tablet per peran)
const bolehLayarIni = (a, t) => bolehLayar(a, t) || (t === 'harga' && !!a && bisaBekerja(a) && a.jenis !== 'owner' && ssHakTablet(a.peran, 'harga'));
// owner 28 Nov 2026: di tablet ber-hak, Harga & Pemasok punya petak sendiri di nav bawah — petak Menu tidak ikut menyala
const navHargaTampil = () => { const el = document.querySelector('nav [data-tujuan="harga"]'); return !!el && !el.hidden; };
// layar Jualan tablet nyala → tiap layar lain punya satu tombol besar untuk pulang (menu samping ikonnya kecil & tanpa tulisan)
const pulangToko = document.getElementById('pulangToko');
function segarkanPulang() { if (pulangToko) pulangToko.hidden = !tabKini || tabKini === 'jual' || !layar.layarToko(); }
if (pulangToko) pulangToko.addEventListener('click', () => pindah('jual'));
function pindah(tujuan) {
  if (!LAYAR_ADA[tujuan]) return false;
  // owner 28 Nov 2026: serah terima laci WAJIB sebelum mulai jaga — layar lain tertahan di Menu (kartu serah terima paling atas) sampai hitungannya terkirim
  if (tujuan !== 'menu' && serahWajib()) { kabarSebentar('Hitung laci serah terima dulu — kartu paling atas di Menu. Sesudah terkirim, tablet bisa dipakai jual.'); if (tabKini === 'menu') return true; tujuan = 'menu'; }
  const a = akunKini(); if (a && bisaBekerja(a) && !bolehLayarIni(a, tujuan)) { kabarSebentar('Layar ini tidak termasuk hak ' + teksMasukSebagai(a) + '.'); return true; }
  const dari = tabKini; tabKini = tujuan;
  Object.keys(LAYAR_ADA).forEach((k) => { LAYAR_ADA[k].hidden = k !== tujuan; });
  document.querySelectorAll('[data-tujuan]').forEach((el) => el.classList.toggle('aktif', el.dataset.tujuan === tujuan || (((tujuan === 'harga' && !navHargaTampil()) || tujuan === 'uang' || tujuan === 'laporan') && el.dataset.tujuan === 'menu' && el.closest('nav'))));   // Harga & Pemasok / Uang tidak punya petak di nav bawah: petak Menu yang menyala (pintunya)
  document.body.classList.toggle('di-jual', tujuan === 'jual');
  layar.tampilkan(tujuan === 'jual'); ringkasan.tampilkan(tujuan === 'ringkasan'); stok.tampilkan(tujuan === 'stok'); pelanggan.tampilkan(tujuan === 'pelanggan'); menu.tampilkan(tujuan === 'menu'); harga.tampilkan(tujuan === 'harga'); uang.tampilkan(tujuan === 'uang'); laporan.tampilkan(tujuan === 'laporan');
  try { localStorage.setItem(KUNCI_TAB, tujuan); } catch (e) { /* abaikan */ }
  window.scrollTo(0, 0); segarkanPulang();
  datangkan(LAYAR_ADA[tujuan], dari, tujuan); requestAnimationFrame(geserPenanda);
  return true;
}

// ---- masuk PER ORANG (putaran 23). Sandi diketik lalu diteruskan ke Firebase, tidak disimpan & tidak pernah diisi otomatis
//      (readonly sampai diketuk = pengisi-otomatis peramban tidak menempelkan sandi tersimpan; sisanya setelan peramban tablet — putaran tablet). ----
const KUNCI_EMAIL = 'miqbal_baru_email_terakhir';
const modal = document.getElementById('modalMasuk');
const gerbang = pasangGerbang({ gantiMode: () => gantiMode(), mode: () => mode });
const formMasuk = document.getElementById('formMasuk'), panelAkun = document.getElementById('panelAkun');
const pesanMasuk = document.getElementById('pesanMasuk');
const salahMasuk = document.getElementById('salahMasuk');
const isianEmail = document.getElementById('isianEmail'), isianSandi = document.getElementById('isianSandi'), ingatEmail = document.getElementById('ingatEmail');
const bacaEmail = () => { try { return localStorage.getItem(KUNCI_EMAIL) || ''; } catch (e) { return ''; } };
function kabarSebentar(t) { const k = document.getElementById('kabarNav'); if (k.classList.contains('awas') && !k.hidden) return; k.textContent = t; k.hidden = false; clearTimeout(k._t); k._t = setTimeout(() => { k.hidden = true; }, 3600); }
// 30 Sep: tombol yang jatuh (dom.js delegasi → 'galat-aksi') tidak lagi diam — pita merah bertahan sampai diketuk
// Pita bertahan 20 detik (atau sampai diketuk) — tidak menutupi bilah keranjang selamanya; kabar sebentar lain tidak menimpanya selama tampil.
const pitaGalat = (pesan) => { const k = document.getElementById('kabarNav'); if (!k) return;
  k.textContent = 'Tadi ada yang GAGAL dijalankan (' + (pesan || 'galat') + '). Periksa dulu apakah catatannya sudah masuk sebelum mengulang — ketuk pesan ini untuk menutup.';
  const tutup = () => { k.hidden = true; k.classList.remove('awas'); k.onclick = null; };
  k.classList.add('awas'); k.hidden = false; clearTimeout(k._t); k._t = setTimeout(tutup, 20000); k.onclick = tutup; };
document.addEventListener('galat-aksi', (e) => { const d = (e && e.detail) || {}; pitaGalat(d.pesan); });
// paket B (2 Des 2026): ketukan yang ditahan penahan ketukan ganda (dom.js delegasi → 'aksi-ditahan') tidak diam. Kalimatnya sengaja tidak melarang:
// kunci yang sama juga dipakai ketukan ulang yang disengaja (Buka karung dua kali, tombol lihat foto).
document.addEventListener('aksi-ditahan', () => kabarSebentar('Ketukan tadi masih disimpan — tunggu sampai selesai, lalu ketuk lagi kalau memang perlu dua kali'));
// galat yang lahir SESUDAH ketukan (menggambar terjadwal, janji tanpa penangkap) dari modul /baru/ sendiri juga tidak boleh diam
const dariModulKita = (x) => /\/baru\/js\//.test(String((x && (x.stack || x.fileName)) || ''));
window.addEventListener('unhandledrejection', (e) => { if (dariModulKita(e && e.reason)) pitaGalat(String((e.reason && e.reason.message) || e.reason)); });
window.addEventListener('error', (e) => { if (e && (dariModulKita(e.error) || /\/baru\/js\//.test(String(e.filename || '')))) pitaGalat(String(e.message || 'galat')); });
isianSandi.addEventListener('focus', () => { isianSandi.readOnly = false; });
// owner 3 Okt (Safari Mac & iPhone): readonly juga dilepas di pointerdown — jalan SEBELUM fokus, jadi WebKit iOS sudah melihat kolom yang bisa diketik saat
// menimbang papan ketik; 'focus' tetap untuk Tab & fokus lewat kode.
isianSandi.addEventListener('pointerdown', () => { isianSandi.readOnly = false; });
// owner 3 Okt: readonly dipasang lagi HANYA kalau kolom sedang tidak fokus. Mengetuk / mengklik kolom yang sudah fokus tidak memicu 'focus' lagi, jadi
// sesudah sandi salah dikirim lewat Enter (Mac) / Go (iPhone) kolomnya dulu terkunci — ketikan berikutnya tidak masuk sampai pindah kolom lalu kembali.
const kunciSandi = () => { if (document.activeElement !== isianSandi) isianSandi.readOnly = true; };
// owner 3 Okt (iPhone/iPad): tanpa satu pun pendengar sentuh, WebKit iOS mengirim ketukan sebagai klik tiruan — :active (efek membal, gerak.css)
// dipasang lalu dicabut sebelum sempat tergambar. Pendengar pasif: gulir tidak tertahan, perilaku klik tidak berubah. Lewat JS, bukan ontouchstart (CSP).
document.addEventListener('touchstart', () => {}, { passive: true });
document.getElementById('lupakanEmail').addEventListener('click', () => { try { localStorage.removeItem(KUNCI_EMAIL); } catch (e) { /* abaikan */ } isianEmail.value = ''; ingatEmail.hidden = true; isianEmail.focus(); });
/** Gambar layar masuk menurut keadaan akun: keluar → formulir; belum terdaftar / dinonaktifkan / kasir@ → lembar akun; owner / aktif → aplikasi. */
// ---- TIRAI (putaran 23c, owner 24 Sep): belum masuk / belum disetujui / nonaktif / kasir@ → layar di belakang formulir Masuk KOSONG.
//      Setiap <main> dikosongkan dan tidak digambar (layar memeriksa terkunci()); nav & menu samping disembunyikan. Tidak ada angka, nama, atau kartu
//      yang digambar dari cache — termasuk penyimpanan lokal peramban (titik kas, keranjang). Terbuka hanya untuk owner / akun aktif, atau mode cadangan.
const SEMUA_LAYAR = () => [ringkasan, stok, pelanggan, menu, harga, uang, laporan];
const _mendarat = {};   // paket P6 (B116): orang|akun → hari terakhir didaratkan di halaman tugas (memori saja)
function terapkanKunci(akunMasuk) {
  const akun = efektifDari(akunMasuk);   // T1-3: akun tablet yang menunggu orang = tertutup seperti belum masuk (isian tidak dibuang — jagaIsian memakai akun yang masuk)
  const kunci = !q.get('cadangan') && !bisaBekerja(akun); const tadi = terkunci();
  setelKunci(kunci); document.body.classList.toggle('terkunci', kunci);
  // tinjauan 29 Sep: tampilkan(false) dulu dipanggil di SETIAP perubahan akun — akun karyawan yang aksesnya diubah owner saat bekerja (masih boleh
  // bekerja, tadi=false) membuat layar yang sedang dibuka berhenti menggambar sampai pindah tab. Kini hanya saat MENGUNCI.
  // Lapisan uang di luar <main> (pil/koin/panggung omzet, di atas gerbang z 20) ikut dicabut: tirai 23c = nol angka rupiah sesudah Keluar.
  if (kunci) { Object.keys(LAYAR_ADA).forEach((k) => { LAYAR_ADA[k].innerHTML = ''; }); SEMUA_LAYAR().forEach((l) => l.tampilkan(false)); layar.tampilkan(false);
    ['omzetPil', 'omzetToast', 'omzetNaik', 'koinOmzet', 'cincinOmzet', 'kilauOmzet', 'panggung'].forEach((id) => { const el = document.getElementById(id); if (el) el.remove(); });
    document.getElementById('lembarAkun').classList.remove('buka'); return; }
  // paket P6 (owner 27 Nov 2026, B116): staf yang baru masuk (PIN tablet / akun staf) MENDARAT di halaman tugasnya (Menu akun staf, kartu Tugas hari ini), satu ketuk ke Jual
  // sekali per orang per hari (kunci tablet 5 menit diam → masuk lagi tidak dilempar dari Jual di tengah melayani)
  if (tadi && tsMendarat(akun)) { const k = String(akun.uid || '') + '|' + String(akun.operatorId || ''); const d0 = new Date(sekarangCadangan || Date.now()); const hari = d0.getFullYear() + '-' + (d0.getMonth() + 1) + '-' + d0.getDate();   // tanggal setempat (WIB), bukan UTC
    if (_mendarat[k] !== hari) { _mendarat[k] = hari; pindah('menu'); layar.gambar(); return; } }
  if (tadi) { pindah((() => { try { return localStorage.getItem(KUNCI_TAB) || 'jual'; } catch (e) { return 'jual'; } })()) || pindah('jual'); layar.gambar(); }
}
// ---- GANTI ORANG (23c keranjang → 23d SEMUA isian lokal, owner 24 Sep): isian yang belum disimpan — keranjang Jual, form & lembar atur di Stok, Pelanggan,
//      Harga, Uang, Laporan, Menu, draf lokal (belanja, barang masuk, cocok, adukan, tutup hari) — TIDAK terbawa ke akun berikutnya. Keluar lewat pil = SATU
//      pertanyaan yang menyebut layarnya (keluarAkun); keluar dari tab lain, sesi dicabut, akun nonaktif / belum disetujui, atau akun lain masuk = dikosongkan tanpa ditanya.
//      Draf di SERVER (aturanToko/hargaDraf = draf katalog harga) milik toko — tidak disentuh. Beranda tidak punya isian.
const LAYAR_ISIAN = () => [['Jual', 'jual', layar], ['Stok', 'stok', stok], ['Pelanggan', 'pelanggan', pelanggan], ['Harga', 'harga', harga], ['Uang', 'uang', uang], ['Laporan', 'laporan', laporan], ['Menu', 'menu', menu]];
function isianBelum() {
  const B = layar.belumDisimpan(); const out = [];
  LAYAR_ISIAN().forEach(([nama, tujuan, l]) => {
    if (tujuan === 'jual') { if (B.total > 0) out.push({ nama: 'Jual (keranjang ' + B.total + ' baris)', tujuan }); else if (layar.adaIsianLain()) out.push({ nama, tujuan }); return; }
    if (l.belumDisimpan()) out.push({ nama, tujuan });
  });
  return out;
}
function lupakanSemua() { LAYAR_ISIAN().forEach(([, , l]) => l.lupakanOrang()); }
let uidKeranjang = '';   // akun pemilik isian yang sedang ada di layar
function jagaIsian(akun) {
  if (q.get('cadangan')) return;
  if (!akun || akun.jenis === 'keluar' || !bisaBekerja(akun)) { lupakanSemua(); uidKeranjang = ''; return; }   // keluar / nonaktif / belum disetujui / kasir@
  if (uidKeranjang && uidKeranjang !== akun.uid) lupakanSemua();
  uidKeranjang = akun.uid;
}
// audit P2 (T6): uid yang permintaannya sudah SAMPAI di server sesi ini. Server (rules v7) tidak menerima permintaan kedua dari akun yang sama, jadi sesudah
// terkirim tombol "Minta didaftarkan" tidak ditawarkan lagi — juga bila keadaan akun dibunyikan ulang (gambarAkun dipanggil lagi tanpa berubah). Ingatan ini per
// sesi: akun bukan-owner tidak bisa membaca permintaanAkses, jadi permintaan yang DITOLAK owner (dihapus) tidak terlihat dari sini — kalimatnya menyuruh muat ulang
let _mintaTerkirim = ''; let _akunGerbang = null;
let _tandaAkun = '';
const tandaAkun = () => { const a = akunKini(); return a ? [a.jenis, a.uid || '', a.operatorId || '', a.peran || '', a.kalimat || ''].join('|') : '-'; };
/** Keadaan gerbang orang berubah (daftar datang, orang diliburkan, koleksi selesai dimuat)? → gambar ulang akun. */
function periksaTablet() { if (q.get('cadangan')) return; if (tandaAkun() !== _tandaAkun) gambarAkun(akunAsli()); }
let _peringatanOwnerTablet = false;
// T1-3: isian milik AKUN yang masuk (tablet), bukan milik orang yang jaga — orang lain yang masuk ditanya di panel "Siapa yang jaga?"
function gambarAkun(akun) {
  jagaIsian(akun);
  terapkanKunci(akun);
  const asli = akun;
  if (!asli || !bisaBekerja(asli)) { _jaga = null; _jagaTerakhir = null; _pilihOrang = ''; _pinKetik = ''; _tanyaGanti = null; }   // keluar / nonaktif: orang yang jaga ikut lepas
  akun = efektifDari(asli); _tandaAkun = tandaAkun();
  segarkanUang();
  _akunGerbang = asli || null;
  // owner 16 Nov: owner jualan di tablet lewat PIN, urusan owner di HP/Mac owner — owner yang masuk dengan akun owner di aplikasi tablet diingatkan sekali
  if (asli && asli.jenis === 'owner' && asliAda() && !_peringatanOwnerTablet) { _peringatanOwnerTablet = true; kabarSebentar('Ini aplikasi tablet toko. Jualan di sini lewat akun tablet + PIN; urusan owner di HP/Mac owner (data owner tersimpan di tablet selama masuk sebagai owner).'); }
  // owner 7 Okt (J2): keranjang & struk parkir akun ini yang tersimpan di tab ini (hari ini) dipulihkan sesudah halaman dimuat ulang — sesudah tirai dibuka
  if (!q.get('cadangan') && akun && bisaBekerja(akun)) layar.pulihkanKeranjang(akun);
  const bisa = bisaBekerja(akun);
  const tundaFokus = gerbang.akun(akun, bisa) || 0;   // 'tampil' = gerbang menghalangi layar (arti lama); membuka/menutup = gerak di js/inti/gerbang.js
  const tungguOrang = !!akun && akun.jenis === 'pilihOrang';
  panelOrang.hidden = !tungguOrang;
  if (bisa) { isianSandi.value = ''; return; }
  if (tungguOrang) { formMasuk.hidden = true; panelAkun.hidden = true; gambarPanelOrang(); return; }
  const keluarSaja = !akun || akun.jenis === 'keluar';
  formMasuk.hidden = !keluarSaja; panelAkun.hidden = keluarSaja;
  if (keluarSaja) {
    const e = bacaEmail(); isianEmail.value = e; ingatEmail.hidden = !e; isianSandi.value = ''; kunciSandi(); salahMasuk.hidden = true;
    pesanMasuk.textContent = 'Masuk dengan akun lu sendiri. Akun dibuat owner.';
    setTimeout(() => (e ? isianSandi : isianEmail).focus(), tundaFokus + 50); return;   // sesudah pintu merapat: kolom baru terlihat & bisa difokus
  }
  document.getElementById('judulAkun').textContent = akun.kalimat || 'Akun ini belum bisa dipakai';
  const terkirim = akun.jenis === 'belum' && !!_mintaTerkirim && _mintaTerkirim === String(akun.uid || '');
  document.getElementById('pesanAkun').textContent = akun.jenis === 'belum' ? 'Masuk sebagai ' + akun.email + '. ' + (terkirim ? 'Permintaan sudah terkirim — tunggu owner menyetujuinya di Menu › Toko ini › Peran & persetujuan; layar ini terbuka sendiri begitu akun lu didaftarkan. Kalau owner menolaknya, muat ulang aplikasi lalu minta lagi.'
    : 'Owner perlu mendaftarkan akun ini dulu — tulis nama lu lalu minta didaftarkan; owner menyetujuinya di Menu › Toko ini › Peran & persetujuan.')
    : akun.jenis === 'nonaktif' ? 'Masuk sebagai ' + akun.email + '. Tidak ada data toko yang dibuka di perangkat ini selama akun ini nonaktif.' : '';
  document.getElementById('mintaAkun').hidden = akun.jenis !== 'belum' || terkirim;
  document.getElementById('hasilAkun').hidden = true;
}
formMasuk.addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const email = isianEmail.value.trim(), sandi = isianSandi.value;
  if (!email) { salahMasuk.textContent = 'Ketik email akun lu.'; salahMasuk.hidden = false; gerbang.ditolak(); isianEmail.focus(); return; }
  if (!sandi) { gerbang.mintaSandi(); return; }   // owner 29 Sep: dulu diam saja — kini kolom sandi berdenyut
  const tombol = document.getElementById('tombolMasuk'); tombol.disabled = true; tombol.textContent = 'Memeriksa…'; salahMasuk.hidden = true; gerbang.memeriksa();
  const r = await fb.masuk(email, sandi); isianSandi.value = ''; kunciSandi();
  tombol.disabled = false; tombol.textContent = 'Masuk';
  if (r.ok) { try { localStorage.setItem(KUNCI_EMAIL, email.toLowerCase()); } catch (e) { /* abaikan */ } } else { salahMasuk.textContent = r.pesan; salahMasuk.hidden = false; gerbang.ditolak(); }
});
document.getElementById('tombolMinta').addEventListener('click', async () => {
  const hasil = document.getElementById('hasilAkun'); const r = await fb.mintaDidaftarkan(document.getElementById('isianNamaAkun').value);
  hasil.hidden = false; hasil.classList.toggle('awas', !!r.gagal);
  hasil.textContent = r.gagal ? r.pesan : 'Permintaan terkirim. Tunggu owner menyetujui — layar ini terbuka sendiri begitu akun lu didaftarkan.';
  // tombol & kolom nama disembunyikan (#mintaAkun — .utama ber-display sendiri, atribut hidden pada tombolnya tidak menyembunyikan)
  if (!r.gagal) { gerbang.terkirim(); _mintaTerkirim = String((_akunGerbang && _akunGerbang.uid) || ''); document.getElementById('mintaAkun').hidden = true; }
});
/** Keluar = ganti orang. Masih ada catatan belum terkirim → ditanya dulu; salinannya TIDAK dihapus (terkirim saat akun ini masuk lagi). */
/** Keranjang Jual berisi → ditanya "simpan atau kosongkan?" (putaran 23c). Simpan = batal keluar, kembali ke keranjang. Kosongkan = dilupakan SESUDAH semua pertanyaan lolos. */
/** SATU pertanyaan saat Keluar (23d): cuma keranjang → kalimat keranjang (23c); ada isian lain → "Ada isian belum disimpan di: …". */
function tanyaIsian(daftar, b, hanyaKeranjang) {
  const bg = document.getElementById('modalKeranjang');
  document.getElementById('judulKeranjang').textContent = hanyaKeranjang ? kalimatKeranjangKeluar(b.total) : kalimatIsianKeluar(daftar.map((x) => x.nama));
  document.getElementById('ketKeranjang').textContent = (b.parkir ? b.aktif + ' di keranjang, ' + b.parkir + ' di keranjang yang diparkir. ' : '') + 'Belum ada yang tercatat. Kalau dikosongkan, orang berikutnya mulai dari '
    + (hanyaKeranjang ? 'keranjang kosong.' : 'layar kosong. Draf katalog harga yang tersimpan di server tidak ikut dikosongkan.');
  document.getElementById('keranjangSimpan').textContent = hanyaKeranjang ? 'Simpan dulu' : 'Kembali untuk menyimpan';
  document.getElementById('keranjangKosongkan').textContent = hanyaKeranjang ? 'Kosongkan lalu keluar' : 'Kosongkan semua lalu keluar';
  bg.classList.add('tampil');
  return new Promise((jawab) => {
    const selesai = (v) => { bg.classList.remove('tampil'); bg.onclick = null; jawab(v); };
    document.getElementById('keranjangSimpan').onclick = () => selesai('simpan');
    document.getElementById('keranjangKosongkan').onclick = () => selesai('kosongkan');
    bg.onclick = (ev) => { if (ev.target === bg) selesai('simpan'); };
  });
}
async function keluarAkun() {
  const a = akunKini(); const B = layar.belumDisimpan(); const daftar = a && bisaBekerja(a) ? isianBelum() : [];
  const hanyaKeranjang = daftar.length === 1 && daftar[0].tujuan === 'jual' && B.total > 0 && !layar.adaIsianLain();
  if (daftar.length && (await tanyaIsian(daftar, B, hanyaKeranjang)) !== 'kosongkan') { const t = daftar[0].tujuan; pindah(t); if (t === 'jual' && B.aktif) layar.keadaan.setel({ lembar: 'keranjang', kabar: '' }); return; }
  const L = statusFb.lokal || { belum: 0 };
  if (L.belum > 0 && !window.confirm('Ada ' + L.belum + ' catatan belum terkirim dari akun ini. Kalau keluar sekarang, catatannya tetap tersimpan di perangkat dan terkirim saat akun ini masuk lagi. Keluar tetap?')) return;
  _jaga = null; _jagaTerakhir = null;   // T1-3: orang yang jaga ikut lepas
  lupakanSemua(); uidKeranjang = '';
  await fb.keluar();
}
document.getElementById('tombolKeluar').addEventListener('click', () => { tutupLembarAkun();
  // T1-3: keluar dari AKUN tablet butuh sandi akun tablet untuk masuk lagi — ditanya dulu (ganti orang cukup lewat tombol Ganti orang)
  const a = akunKini(); if (a && a.operatorId && !window.confirm('Keluar dari akun tablet? Untuk masuk lagi perlu email & sandi akun tablet (biasanya owner). Kalau cuma ganti orang, pakai tombol Ganti orang.')) return;
  keluarAkun(); });
document.getElementById('tombolGantiOrang').addEventListener('click', () => { tutupLembarAkun(); kunciOrang(); });
document.getElementById('tombolKeluarAkun').addEventListener('click', keluarAkun);
// ---- lembar akun: dibuka dari pil di kepala layar mana pun (delegasi di dokumen, karena tiap layar menggambar ulang kepalanya sendiri) ----
const lembarAkun = document.getElementById('lembarAkun');
function isiLembarAkun() {
  const a = akunKini(); const cad = sumberData().jenis === 'cadangan'; const kerja = !!a && bisaBekerja(a) && !cad;
  document.getElementById('lembarAkunNama').textContent = cad ? 'Membaca cadangan' : kerja ? teksMasukSebagai(a) : 'Belum masuk';
  const n = (statusFb.lokal || {}).belum || 0;
  const diTablet = kerja && !!a.operatorId;   // T1-3: orang yang jaga di akun tablet
  document.getElementById('lembarAkunKet').textContent = cad ? 'Angka dari berkas cadangan, bukan data toko hari ini. Tidak ada akun yang masuk, tulisan cuma simulasi.'
    : (diTablet ? 'Jaga di akun tablet ' + (a.akunNama || '') + ' · ' : '') + (a && a.email ? a.email + ' · ' : '') + statusTeks() + (n ? ' · ' + n + ' catatan belum terkirim dari akun ini' : '');
  document.getElementById('tombolGantiOrang').hidden = !diTablet;
  document.getElementById('tombolKeluar').hidden = !kerja;
  document.getElementById('tombolKeluar').textContent = diTablet ? 'Keluar dari akun tablet' : 'Keluar';
}
function tutupLembarAkun() { lembarAkun.classList.remove('buka'); }
document.addEventListener('click', (ev) => {
  const pil = ev.target.closest && ev.target.closest('[data-pil-akun]');
  if (pil) { if (lembarAkun.classList.contains('buka')) return tutupLembarAkun(); isiLembarAkun(); const r = pil.getBoundingClientRect(); lembarAkun.style.top = Math.round(r.bottom + 8) + 'px'; const w = lembarAkun.offsetWidth || 320; lembarAkun.style.right = Math.max(12, Math.min(Math.round(innerWidth - r.right), innerWidth - w - 12)) + 'px'; lembarAkun.classList.add('buka'); return; }
  if (!lembarAkun.contains(ev.target)) tutupLembarAkun();
});
document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') tutupLembarAkun(); });
/** Menu/nav menyembunyikan layar yang bukan hak peran itu (nama & peran tampil di pil kepala tiap layar). */
function gambarChipDanNav() {
  const a = akunKini(); segarkanPulang();
  if (lembarAkun.classList.contains('buka')) isiLembarAkun();
  // owner 28 Nov 2026: petak nav bertanda data-staf (Harga & Pemasok di tablet) hanya untuk akun staf yang diizinkan — owner tetap lewat Menu / menu samping
  document.querySelectorAll('[data-tujuan]').forEach((el) => { el.hidden = !!a && !bolehLayarIni(a, el.dataset.tujuan) || (el.dataset.staf === '1' && (!a || a.jenis === 'owner')); });
  const tab = (() => { try { return localStorage.getItem(KUNCI_TAB) || 'jual'; } catch (e) { return 'jual'; } })();
  if (a && bisaBekerja(a) && !bolehLayarIni(a, tab)) pindah('jual');
}

// ---- PANEL "SIAPA YANG JAGA?" (T1-3) — di dalam gerbang masuk; tombol digambar di sini, klik lewat delegasi (CSP: tanpa handler sebaris) ----
const panelOrang = document.getElementById('panelOrang');
const bacaSalah = () => { try { return JSON.parse(localStorage.getItem(TB.TB_KUNCI_SALAH) || '{}') || {}; } catch (e) { return {}; } };
const tulisSalah = (p) => { try { localStorage.setItem(TB.TB_KUNCI_SALAH, JSON.stringify(p || {})); } catch (e) { /* perangkat menolak — hitungan salah hanya di memori */ } };
let _salahMemori = null;
const petaSalah = () => _salahMemori || bacaSalah();
function tombolEl(teks, kelas, data) { const b = document.createElement('button'); b.type = 'button'; b.className = kelas; b.textContent = teks; Object.keys(data || {}).forEach((k) => { b.dataset[k] = data[k]; }); return b; }
function gambarPanelOrang() {
  const a = akunAsli(); const k = keadaanTablet(a); const daftar = daftarTablet(); const kini = Date.now(); const P = petaSalah();
  document.getElementById('orangAkun').textContent = a ? 'Akun tablet · ' + (a.nama || a.email || '') : '';
  const wadah = document.getElementById('orangDaftar'); wadah.textContent = '';
  const pin = document.getElementById('orangPin'), tanya = document.getElementById('orangTanya');
  if (_tanyaGanti) {
    wadah.hidden = true; pin.hidden = true; tanya.hidden = false;
    document.getElementById('orangTanyaTeks').textContent = 'Ada isian ' + ((_jagaTerakhir && _jagaTerakhir.nama) || 'orang sebelumnya') + ' yang belum disimpan: ' + _tanyaGanti.daftar.map((x) => x.nama).join(', ') + '. Lanjutkan = isian itu diteruskan dan dicatat atas nama ' + _tanyaGanti.op.nama + '.';
    document.getElementById('orangLanjut').textContent = 'Lanjutkan sebagai ' + _tanyaGanti.op.nama;
    document.getElementById('orangKosongkan').textContent = 'Kosongkan, mulai dari awal';
    return;
  }
  tanya.hidden = true; wadah.hidden = false;
  if (k === 'muat') { const m = document.createElement('div'); m.className = 'ket'; m.textContent = 'Memuat daftar orang…'; wadah.appendChild(m); pin.hidden = true; return; }
  daftar.forEach((o) => {
    const s = TB.tbStatusSalah(P, o.id, kini);
    const b = tombolEl(o.nama, 'tb-orang' + (!o.aktif ? ' libur' : s.terkunci ? ' kunci' : '') + (_pilihOrang === o.id ? ' aktif' : ''), { orang: o.id });
    const ket = document.createElement('small'); ket.textContent = !o.aktif ? 'libur' : s.terkunci ? 'terkunci ' + Math.max(1, Math.ceil(s.sisaMs / 60000)) + ' menit' : o.namaPeran; b.appendChild(ket);
    wadah.appendChild(b);
  });
  const op = daftar.find((o) => o.id === _pilihOrang) || null;
  pin.hidden = !op; if (!op) return;
  document.getElementById('orangNama').textContent = op.nama;
  const titik = document.getElementById('orangTitik'); titik.textContent = '';
  for (let i = 0; i < Math.max(4, _pinKetik.length); i++) { const t = document.createElement('span'); if (i < _pinKetik.length) t.className = 'isi'; titik.appendChild(t); }
  const pad = document.getElementById('orangPad'); pad.textContent = '';
  ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'hapus', '0', 'OK'].forEach((x) => {
    const b = tombolEl(x === 'hapus' ? '⌫' : x === 'OK' ? (_periksaPin ? '…' : 'MASUK') : x, 'tb-tombol' + (x === 'OK' ? ' ok kecil' : x === 'hapus' ? ' kecil' : ''), { pin: x });
    if (x === 'hapus') b.setAttribute('aria-label', 'Hapus satu angka');
    b.disabled = _periksaPin || (x === 'OK' && _pinKetik.length < 4); pad.appendChild(b);
  });
  // owner 22 Nov 2026 (sidik jari Tahap A): orang pilihan owner, penanda menyala di tablet ini → tombol jari (PIN tetap bisa)
  let sb = document.getElementById('orangSidik');
  if (!sb) { sb = tombolEl('SIDIK JARI', 'tb-tombol ok kecil', { sidik: '1' }); sb.id = 'orangSidik'; pad.parentNode.insertBefore(sb, pad.nextSibling); }
  sb.hidden = !(_sjAda && SJ.sjBolehMasuk(op, sjLokal(), akunAsli())); sb.disabled = _periksaPin;
  if (_sjAda && Date.now() - _sjCekPada > 60000) cekPenandaDiam();
}
function pesanOrang(t) { const el = document.getElementById('orangPesan'); el.textContent = t || ''; el.hidden = !t; }
function tekanPin(x) {
  if (_periksaPin || !_pilihOrang) return;
  if (x === 'hapus') _pinKetik = _pinKetik.slice(0, -1);
  else if (x === 'OK') return masukkanPin();
  else if (/^[0-9]$/.test(x) && _pinKetik.length < 6) _pinKetik += x;
  pesanOrang(''); gambarPanelOrang();
  if (_pinKetik.length === 6) masukkanPin();
}
async function masukkanPin() {
  const op = daftarTablet().find((o) => o.id === _pilihOrang); if (!op || _pinKetik.length < 4) return;
  _periksaPin = true; gambarPanelOrang(); gerbang.memeriksa();
  let r; try { r = await TB.tbPeriksa(op, _pinKetik, petaSalah(), Date.now()); } catch (e) { r = { ok: false, peta: petaSalah(), kalimat: String((e && e.message) || e) }; }
  _periksaPin = false; _pinKetik = ''; _salahMemori = r.peta; tulisSalah(r.peta);
  if (!r.ok) { gerbang.ditolak(); pesanOrang(r.kalimat); gambarPanelOrang(); return; }
  pesanOrang('');
  lanjutMasuk(op, false);
}
function lanjutMasuk(op, sidik) {
  const daftarIsian = _jagaTerakhir && _jagaTerakhir.id !== op.id ? isianBelum() : [];
  if (daftarIsian.length) { _tanyaGanti = { op, daftar: daftarIsian, sidik: !!sidik }; gerbang.kembaliMasuk(); gambarPanelOrang(); return; }
  mulaiJaga(op, sidik);
}
// owner 22 Nov 2026 (sidik jari Tahap A): masuk lewat KUNCI PENANDA (sidik jari kuat, CryptoObject) — bukan "cocok/tidak". Hangus = sidik jari mati + kabar owner.
async function masukSidik() {
  const op = daftarTablet().find((o) => o.id === _pilihOrang); if (!op || _periksaPin || !SJ.sjBolehMasuk(op, sjLokal(), akunAsli())) return;
  _periksaPin = true; gambarPanelOrang();
  try { await sidikJariKunci(); }
  catch (e) {
    _periksaPin = false; const t = penandaTolak(e);
    if (e && (e.code === 'BIOMETRIK_HANGUS' || e.code === 'PENANDA_TIDAK_ADA')) { sjMatiHangus(e.code === 'BIOMETRIK_HANGUS'); pesanOrang('Sidik jari owner DIMATIKAN: ' + t.kalimat + ' — masuk pakai PIN'); }
    else pesanOrang(t.batal ? '' : 'Sidik jari: ' + t.kalimat);
    gambarPanelOrang(); return;
  }
  _periksaPin = false; _pinKetik = ''; pesanOrang('');
  lanjutMasuk(op, true);
}
/** Penanda hangus (ada jari baru) → tandai + kabar menyusul; penanda tidak ada (dihapus di layar Perangkat) → sidik jari mati tanpa kabar. */
function sjMatiHangus(hangus) { const L = sjLokal(); if (!L) return; sjSimpan(hangus ? SJ.sjTandaiHangus(L, sjWaktu()) : null); _intip = false; segarkanUang(); kirimKabarHangus(); }
function cekPenandaDiam() {
  _sjCekPada = Date.now(); const L = sjLokal(); if (!L || L.hangus) return;
  penandaCek().then((r) => { if (!r.ada) sjMatiHangus(false); else if (r.hangus) sjMatiHangus(true); }).catch(() => { /* cek gagal: dinilai lagi saat jari ditempel */ });
}
/** Kabar penanda hangus ke owner: pesan otomatis atas nama akun tablet, begitu ada orang jaga (sebelumnya tidak bisa menulis). Sekali. */
function kirimKabarHangus() {
  const L = sjLokal(); if (!SJ.sjPerluKabar(L)) return; const ef = akunKini(); if (!ef || !bisaBekerja(ef) || !ef.operatorId) return;
  tulisDokumen([SJ.sjDokKabarHangus(L, ef, sjWaktu())], [], {}).then((x) => { if (x && !x.gagal) sjSimpan(Object.assign({}, sjLokal() || L, { dikabarkan: true })); }).catch((e) => console.error('kabar sidik jari', e));
}
function mulaiJaga(op, sidik) {
  _tanyaGanti = null; _pilihOrang = ''; _pinKetik = ''; _jaga = { id: op.id, uid: (akunAsli() || {}).uid || '', sidik: !!sidik }; _jagaTerakhir = { id: op.id, nama: op.nama }; _sentuh = Date.now(); _intip = false;
  gambarAkun(akunAsli()); gambarChipDanNav(); kabarSebentar(op.nama + ' jaga' + (sidik ? ' (sidik jari)' : '') + ' — catatan berikutnya atas nama ' + op.nama);
  setTimeout(kirimKabarHangus, 0);
  setTimeout(() => catatJaga(op), 0);   // owner 28 Nov 2026 (rules v27): absen jaga
  setTimeout(() => cekSerahLaci(op), 0);   // owner 28 Nov 2026: serah terima laci saat ganti jaga
}
// owner 28 Nov 2026: SERAH TERIMA LACI — orang yang DATANG menghitung laci (buta, per pecahan) bila hari itu sudah ada orang LAIN yang jaga di tablet ini. Disimpan per
// perangkat (localStorage) supaya membuka ulang aplikasi tidak melewatinya; gugur sendiri besoknya (hari itu sudah ditutup lewat Tutup hari). Akun owner tidak pernah.
const slBaca = (k) => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } };
const slTulis = (k, v) => { try { if (v) localStorage.setItem(k, JSON.stringify(v)); else localStorage.removeItem(k); } catch (e) { /* perangkat menolak — serah terima hanya di memori */ _slMemori[k] = v; } };
const _slMemori = {};
function slWaktu() { const d = new Date(); const dua = (n) => String(n).padStart(2, '0'); return { tanggal: d.getFullYear() + '-' + dua(d.getMonth() + 1) + '-' + dua(d.getDate()), jam: dua(d.getHours()) + ':' + dua(d.getMinutes()) }; }
function serahWajib() {
  const a = akunAsli(); if (!a || a.jenis === 'owner' || sumberData().jenis === 'cadangan') return null;
  if (!ssSerahLaci()) return null;   // owner 3 Des 2026: saklar Menu › Peran & hak (bawaan MATI)
  return SLG.slMasihWajib(slBaca(SLG.SL_KUNCI_WAJIB) || _slMemori[SLG.SL_KUNCI_WAJIB] || null, slWaktu().tanggal);
}
function serahSelesai() { slTulis(SLG.SL_KUNCI_WAJIB, null); delete _slMemori[SLG.SL_KUNCI_WAJIB]; gambarChipDanNav(); }
function cekSerahLaci(op) {
  try {
    const a = akunAsli(); if (!a || a.jenis === 'owner' || !op || sumberData().jenis === 'cadangan') return; const w = slWaktu();
    // owner 3 Des 2026: saklar mati — ganti jaga langsung jualan. Penjaga terakhir tetap dicatat (penyanggah 3 Des) supaya saklar yang dinyalakan
    // siang hari membandingkan dengan orang yang memang terakhir pegang laci, bukan catatan basi
    if (!ssSerahLaci()) { slTulis(SLG.SL_KUNCI_TERAKHIR, SLG.slSesudahPin(null, op, w, null).terakhir); slTulis(SLG.SL_KUNCI_WAJIB, null); return; }
    const r = SLG.slSesudahPin(slBaca(SLG.SL_KUNCI_TERAKHIR), op, w, SLG.slMasihWajib(slBaca(SLG.SL_KUNCI_WAJIB), w.tanggal));
    slTulis(SLG.SL_KUNCI_TERAKHIR, r.terakhir); slTulis(SLG.SL_KUNCI_WAJIB, r.wajib);
    if (r.wajib) { pindah('menu'); menu.gambar(); kabarSebentar('Serah terima laci: hitung laci bersama ' + (r.wajib.dari || 'penjaga sebelumnya') + ' dulu, baru mulai jaga'); }
  } catch (e) { console.error('serah terima laci', e); }
}
// owner 28 Nov 2026 (rules v27, tablet saat owner pergi): ABSEN JAGA — satu catatan jagaLog tiap PIN / sidik jari berhasil (nama, peran, tanggal, jam). Kabar "toko dibuka" /
// "ganti jaga" ke HP owner dikirim fungsi server kabarJaga dari catatan ini. Gagal (rules belum terbit / tanpa internet) tidak menghalangi jualan.
function catatJaga(op) {
  try {
    const a = akunAsli(); if (!a || a.jenis === 'owner' || sumberData().jenis !== 'firestore' || !op) return;
    const d = new Date(); const dua = (n) => String(n).padStart(2, '0');
    const data = { id: 'jg-' + d.getTime() + '-' + Math.floor(Math.random() * 1e4), tanggal: d.getFullYear() + '-' + dua(d.getMonth() + 1) + '-' + dua(d.getDate()), jam: dua(d.getHours()) + ':' + dua(d.getMinutes()),
      pada: d.toISOString(), nama: String(op.nama || '').slice(0, 40), peran: peranKanon(op.peran) === 'penjagaLaci' ? 'penjagaLaci' : 'karyawan', orangId: String(op.id || '') };
    tulisDokumen([{ koleksi: 'jagaLog', data }]).catch((e) => console.error('absen jaga', e));
  } catch (e) { console.error('absen jaga', e); }
}
// owner 28 Nov 2026 (rules v27): KABAR TOKO dari tablet — sesudah nota BARU dari akun ini tersimpan: barang habis / perlu dipesan (Belanja) / terjual di bawah modal.
// Nota yang sudah ada saat aplikasi dibuka tidak dikabarkan (hanya yang lahir sesudahnya). Satu kabar per barang per jenis per hari (kbKabarToko).
const _ktLihat = new Set(); let _ktSiap = false; let _ktTunda = null;
function periksaKabarToko() {
  try {
    const a = akunKini(); const asli = akunAsli(); if (!a || !asli || asli.jenis === 'owner' || !bisaBekerja(a) || sumberData().jenis !== 'firestore') return;
    const semua = cacheMentah('penjualan');
    if (!_ktSiap) { semua.forEach((p) => p && _ktLihat.add(String(p.id))); _ktSiap = true; return; }
    const baru = semua.filter((p) => p && !_ktLihat.has(String(p.id)) && String(p.olehUid || '') === String(asli.uid || '')); semua.forEach((p) => p && _ktLihat.add(String(p.id)));
    if (!baru.length) return;
    const stok = {}; const S = ingatStokKarung(); Object.keys(S).forEach((m) => { stok[m] = S[m].sisaKg; });
    const perlu = {}; try { const H = hitungBelanja({}, new Date()); (H.kelompok[0] && H.kelompok[0].awas ? H.kelompok[0].isi : []).forEach((b) => { perlu[b.merk] = b.hari === null ? 'stok tipis' : 'habis ±' + b.hari + ' hari (' + H.kelompok[0].judul.toLowerCase() + ')'; }); } catch (e) { /* Belanja tidak terhitung: cukup habis & di bawah modal */ }
    const d = new Date(); const dua = (n) => String(n).padStart(2, '0');
    const w = { tanggal: d.getFullYear() + '-' + dua(d.getMonth() + 1) + '-' + dua(d.getDate()), jam: dua(d.getHours()) + ':' + dua(d.getMinutes()) };
    const KT = ssAtur('peran').kabarTablet || {};   // owner mematikan kabar tertentu di Menu › Toko ini › Peran & persetujuan › Orang di tablet › Kabar ke HP owner
    const dok = kbKabarToko(baru, stok, perlu, cacheMentah('persetujuan'), w, asli, a.nama).filter((x) => KT[x.data.jenis] !== false); if (dok.length) tulisDokumen(dok).catch((e) => console.error('kabar toko', e));
  } catch (e) { console.error('kabar toko', e); }
}
// Mulus Android paket 4: pemeriksaan PERTAMA tetap cepat (menandai nota yang sudah ada); sesudahnya hanya kabar penjualan, dan dikerjakan saat jari diam
const kabarTokoDiLatar = pekerjaanLuang(() => [() => ingatStokKarung(), periksaKabarToko], { jeda: 1500, diam: 1500, paling: 45000 });
dengarkan((nama) => { if (!_ktSiap) { clearTimeout(_ktTunda); _ktTunda = setTimeout(periksaKabarToko, 1500); } else if (nama === 'penjualan') kabarTokoDiLatar(); });
/** Kembali ke "Siapa yang jaga?" (tombol Ganti orang, atau tidak disentuh 5 menit). Isian TIDAK dibuang. */
function kunciOrang() {
  if (!_jaga) return; _jaga = null; _pilihOrang = ''; _pinKetik = ''; _tanyaGanti = null; pesanOrang(''); _intip = false;
  gambarAkun(akunAsli());
  setTimeout(cobaSalinan, 0);   // T1-4: layar "Siapa yang jaga?" tanpa isian = saat versi baru boleh dipasang
}
panelOrang.addEventListener('click', (ev) => {
  const o = ev.target.closest && ev.target.closest('[data-orang]');
  if (o) { const op = daftarTablet().find((x) => x.id === o.dataset.orang); if (!op || _periksaPin) return; _pilihOrang = op.id; _pinKetik = ''; pesanOrang(!op.aktif ? op.nama + ' sedang libur — minta owner mengaktifkan' : ''); gambarPanelOrang(); return; }
  const p = ev.target.closest && ev.target.closest('[data-pin]'); if (p) tekanPin(p.dataset.pin);
  if (ev.target.closest && ev.target.closest('[data-sidik]')) masukSidik();
});
document.getElementById('orangLanjut').addEventListener('click', () => { if (_tanyaGanti) mulaiJaga(_tanyaGanti.op, _tanyaGanti.sidik); });
document.getElementById('orangKosongkan').addEventListener('click', () => { if (!_tanyaGanti) return; const op = _tanyaGanti.op; const sidik = _tanyaGanti.sidik; lupakanSemua(); mulaiJaga(op, sidik); });
document.getElementById('tombolKeluarTablet').addEventListener('click', () => {
  if (!window.confirm('Keluar dari akun tablet? Untuk masuk lagi perlu email & sandi akun tablet (biasanya owner).')) return;
  keluarAkun();
});
// papan ketik fisik (Mac / keyboard di stand): angka, hapus, Enter — hanya selagi panel PIN terbuka.
// Paket S1 (19 Nov 2026): scanner SUNMI bermode "ketikan" mengetik isi kode seperti papan ketik → dulu kartu/barcode yang ter-scan di panel ini
// terbaca sebagai PIN salah (5 kali = nama terkunci 5 menit). Ketikan papan fisik DITAMPUNG ±80 ms: beruntun secepat mesin, atau berbarengan
// dengan siaran scanner (plugin Pindai), = dibuang tanpa dihitung. Tombol PIN di layar tidak lewat sini.
const KALIMAT_SCAN = 'Itu hasil scan, bukan PIN — ketik PIN di tombol layar.';
let _ketikTampung = []; let _ketikJam = 0; let _pindaiPada = 0;
function lepasKetik() {
  const t = _ketikTampung; _ketikTampung = [];
  if (!t.length || panelOrang.hidden || !_pilihOrang || _tanyaGanti) return;
  if (ketikMesin(t) || Date.now() - _pindaiPada < 600) { _pinKetik = ''; gambarPanelOrang(); pesanOrang(KALIMAT_SCAN); return; }
  t.forEach((x) => tekanPin(x.k));
}
document.addEventListener('keydown', (ev) => {
  if (panelOrang.hidden || !_pilihOrang || _tanyaGanti) return;
  const k = /^[0-9]$/.test(ev.key) ? ev.key : ev.key === 'Backspace' ? 'hapus' : ev.key === 'Enter' ? 'OK' : '';
  if (!k) return;
  ev.preventDefault();
  _ketikTampung = ketikTambah(_ketikTampung, k, ev.timeStamp);
  clearTimeout(_ketikJam); _ketikJam = setTimeout(lepasKetik, KETIK_TUNGGU);
});
// owner 21 Nov 2026 (dibereskan 26 Nov, QR satu pintu): scanner CPad juga MENGETIK isi kode ke kotak isian yang sedang terfokus — teks QR struk nyasar ke
// kotak cari Riwayat → "0 nota". Isi kotak dipotret di awal tiap rentetan ketikan (beforeinput berjarak > 60 ms dari ketikan sebelumnya); sesudah layar Jual
// memakai hasil scan, kotak yang isinya cuma bertambah potongan awal kode itu dikembalikan ke potretnya — begitu ketikan berhenti (ketikan scanner bisa
// datang sesudah siarannya). Ketikan orang di sela-selanya / kotak lain tidak disentuh.
let _potretKetik = null; let _ketikAkhir = 0;
document.addEventListener('beforeinput', (ev) => { const t = ev.target; const kini = Date.now();
  if (t && /^(INPUT|TEXTAREA)$/.test(t.tagName) && (kini - _ketikAkhir > 60 || !_potretKetik || _potretKetik.el !== t)) _potretKetik = { el: t, nilai: String(t.value || '') };
  _ketikAkhir = kini; }, true);
function hapusKetikanScan(data) {
  const kode = String(data || '').trim(); if (kode.length < 4) return;
  const bersih = () => { const p = _potretKetik; const el = document.activeElement; if (!p || el !== p.el || typeof el.value !== 'string' || Date.now() - _ketikAkhir < 100) return;
    const v = el.value.replace(/[\r\n]+$/, ''); if (v.length <= p.nilai.length || (p.nilai + kode).indexOf(v) !== 0) return;
    el.value = p.nilai; el.dispatchEvent(new Event('input', { bubbles: true })); };
  [150, 400, 900, 1600, 2500].forEach((ms) => setTimeout(bersih, ms));
}
padaPindai((x) => {
  _pindaiPada = Date.now();
  if (panelOrang.hidden && tabKini === 'jual') hapusKetikanScan(x && x.data);
  // paket S2a: panel jaga tertutup & layar Jual di depan → hasil scan milik layar Jual (QR struk → notanya terbuka)
  if (panelOrang.hidden) { if (tabKini === 'jual') { try { layar.pindai(x && x.data); } catch (e) { console.error('pindai jual', e); } } return; }
  if (!_pilihOrang || _tanyaGanti) return;
  clearTimeout(_ketikJam); _ketikTampung = [];
  if (!_periksaPin) { _pinKetik = ''; gambarPanelOrang(); pesanOrang(KALIMAT_SCAN); }
});
// paket S2b: kartu NFC ditempel — panel jaga tertutup & layar Jual di depan → milik layar Jual (kartu pelanggan → pembelinya terpilih)
padaTempel((x) => { if (panelOrang.hidden && tabKini === 'jual') { try { layar.tempel(x && x.uid); } catch (e) { console.error('tempel jual', e); } } });
// kunci diam (owner 16 Nov: 5 menit). Sentuhan apa pun = masih ada orang; tablet ditinggal / layar mati lama = kembali ke "Siapa yang jaga?"
['pointerdown', 'keydown', 'touchstart'].forEach((n) => document.addEventListener(n, () => { _sentuh = Date.now(); }, { passive: true, capture: true }));
setInterval(() => { if (_jaga && TB.tbHarusKunci(_sentuh, Date.now())) kunciOrang(); }, 15000);
// owner 22 Nov 2026 (sidik jari Tahap A): aplikasi tablet ini punya penanda (APK 1.31+)? Sekali saat mulai — sekalian: penanda hangus (ada jari baru) / hilang = sidik jari mati
if (asliAda()) penandaCek().then((r) => { _sjAda = true; _sjCekPada = Date.now(); const L = sjLokal(); if (L && !L.hangus) { if (!r.ada) sjMatiHangus(false); else if (r.hangus) sjMatiHangus(true); } }).catch(() => { _sjAda = false; });
// owner 22 Nov 2026: intip uang tertutup sendiri sesudah intipDetik tidak disentuh (setelan owner) — dinilai tiap 5 detik; tirai / berpindah aplikasi = tertutup
setInterval(() => { if (_intip && SJ.sjHarusTutupIntip(_sentuh, Date.now(), SJ.sjIntipDetik())) tutupIntip(); }, 5000);
document.addEventListener('visibilitychange', () => { if (document.hidden && _intip) tutupIntip(); if (!document.hidden && _jaga && TB.tbHarusKunci(_sentuh, Date.now())) kunciOrang(); });
// ---- SALINAN APLIKASI (putaran T1 langkah 4, owner 16 Nov 2026): tablet bisa DIBUKA tanpa internet ----
// Hanya aplikasi tablet yang memasang (HP & Mac owner tidak berubah). Versi baru diunduh di belakang layar lalu MENUNGGU; dipasang (muat ulang) hanya saat
// layar tertutup gerbang (belum masuk / "Siapa yang jaga?" / belum disetujui), tanpa isian belum disimpan, tanpa orang yang sedang mengetik.
// mengetik = ada ketikan di gerbang (PIN, sandi, email selain yang diingat, nama permintaan) — kolom email yang sekadar difokus gerbang bukan ketikan
const sedangMengetik = () => !!_pilihOrang || !!_pinKetik || !!_tanyaGanti || !!isianSandi.value || isianEmail.value.trim() !== bacaEmail() || !!document.getElementById('isianNamaAkun').value.trim();
// KD-6 (8 Des 2026): "sudah memakai salinan" = pengendalinya sw-baru.js. Pengendali kasir darurat (sw-kasir.js, lingkup akar situs) bukan salinan.
const salinan = SL.pasangSalinan({
  perlu: SL.slPerluPasang({ asli: asliAda(), dikendalikan: SL.slPengendaliSalinan(navigator.serviceWorker && navigator.serviceWorker.controller), minta: q.get('salinan') }),
  lepas: q.get('salinan') === 'lepas',
  aman: () => SL.slAman({ gerbang: !bisaBekerja(akunKini()), isian: isianBelum().length, mengetik: sedangMengetik() }),
  sebelumMuatUlang: () => kabarSebentar('Memasang versi baru aplikasi…'),
  berubah: () => gambarSalinan(),
});
function cobaSalinan() { if (salinan) salinan.cobaPakai(); }
function gambarSalinan() {
  const st = salinan.status(); const t = SL.slKalimat(st);
  ['salinanGerbang', 'salinanKet'].forEach((id) => { const el = document.getElementById(id); el.textContent = t; el.hidden = !t; });
  document.getElementById('tombolSalinan').hidden = !st.menunggu;
}
document.getElementById('tombolSalinan').addEventListener('click', () => {
  const isi = isianBelum(); if (isi.length) { kabarSebentar('Simpan atau kosongkan dulu: ' + isi.map((x) => x.nama).join(', ') + ' — lalu pasang versi baru.'); return; }
  if (!window.confirm('Pasang versi baru sekarang? Aplikasi dimuat ulang' + (akunKini() && akunKini().operatorId ? ' dan perlu PIN lagi.' : '.'))) return;
  tutupLembarAkun(); salinan.pakaiSekarang();
});

// ---- PROYEK UJI (gerbang rules v3): setelan per perangkat, bilah merah di setiap layar selama aktif ----
(function () {
  const hasil = fb.aturProyekUjiDariAlamat(q);
  if (hasil === 'pasang' || hasil === 'lepas') { location.replace(location.pathname); return; }
  if (hasil) kabarSebentar(hasil);
  const uji = fb.proyekUji(); if (!uji) return;
  const bilah = document.createElement('div'); bilah.className = 'bilah-uji'; bilah.setAttribute('role', 'status');
  bilah.innerHTML = '<span>PROYEK UJI <b></b> — bukan data toko</span>'; bilah.querySelector('b').textContent = uji.projectId;
  const kembali = document.createElement('button'); kembali.type = 'button'; kembali.textContent = 'Kembali ke data toko';
  kembali.addEventListener('click', () => { try { localStorage.removeItem(fb.KUNCI_PROYEK_UJI); } catch (e) { /* abaikan */ } location.replace(location.pathname); });
  bilah.appendChild(kembali); document.body.appendChild(bilah); document.body.classList.add('proyek-uji');
})();
// ---- HEMAT BACA: /baru/?hemat=mati = saklar perangkat ini MATI tanpa membuka layar (jalan darurat owner 7 Okt; docs/prosedur-pulih-darurat.md) ----
const hematMatiDariAlamat = q.get('hemat') === 'mati';
if (hematMatiDariAlamat) { fb.setelSaklarHemat(false); location.replace(location.pathname); }
let _tiraiTab = null;   // tirai kunci tab / tab berhenti menerima data (hemat baca nyala) — dideklarasikan sebelum Firebase dimulai
// ---- SERVER TIRUAN (gladi tutup buku, 7 Okt 2026): hanya halaman localhost / 127.0.0.1 dengan ?emulator=… — bilah merah di setiap layar seperti proyek uji.
// Diminta tapi alamatnya ditolak: bilah "SERVER TIRUAN DITOLAK" yang menetap (firebase.js tidak tersambung ke mana pun — gagal-tertutup) ----
(function () {
  const tolak = fb.tolakServerTiruan(); const T = fb.serverTiruanAktif(); if (!tolak && !T) return;
  const bilah = document.createElement('div'); bilah.className = 'bilah-uji'; bilah.setAttribute('role', 'status');
  bilah.innerHTML = tolak ? '<span>SERVER TIRUAN DITOLAK — <b></b></span>' : '<span>SERVER TIRUAN <b></b> — emulator, bukan data toko</span>';
  bilah.querySelector('b').textContent = tolak || T.proyek;
  document.body.appendChild(bilah); document.body.classList.add('proyek-uji');
})();

if (q.get('cadangan')) {
  muatCadangan(q.get('cadangan')).then((r) => {
    // "hari ini" di cadangan = hari cadangan itu diunduh, bukan hari komputer ini — supaya kartu Hari ini tidak kosong menyesatkan
    sekarangCadangan = r.diunduhPada ? new Date(r.diunduhPada) : null;
    layar.keadaan.setel({ sekarang: sekarangCadangan }); ringkasan.gambar(); stok.gambar(); pelanggan.gambar(); menu.gambar(); harga.gambar(); uang.gambar(); laporan.gambar();
    console.log('cadangan dimuat:', r.koleksi, 'koleksi'); })
    .catch((e) => { const p = document.createElement('div'); p.className = 'pita-info awas'; p.textContent = 'Cadangan tidak terbaca: ' + String(e.message); akar.prepend(p); });
} else {
  // owner 29 Sep (freeze saat refresh/buka): status berbunyi tiap koleksi datang (±108× saat buka) — dulu tiap bunyi = gambar ulang semua layar.
  // Kini: selama koleksi awal belum lengkap gambar dijarangkan (±3×/detik), sesudahnya sekali per bingkai.
  // Fungsi yang diantre = fungsi yang SAMA dengan pendengar data tiap layar (tinjauan 29 Sep: pembungkus gambarSemua lolos dari penggabung
  // → layar yang terlihat digambar dua kali per bingkai). nanti() SEBELUM setelMuat: selesai muat = antrean digambar sekali, tanpa bingkai tambahan.
  const GAMBAR_STATUS = [layar.gambarGulir, ringkasan.gambar, stok.gambar, pelanggan.gambar, menu.gambar, harga.gambar, uang.gambar, laporan.gambar];
  fb.dengarkanStatus((st) => { statusFb = st; gambarChipDanNav(); GAMBAR_STATUS.forEach(nanti); setelMuat(!!st.masuk && st.koleksiTotal > 0 && st.koleksiSiap < st.koleksiTotal); });
  fb.dengarkanStatus(() => periksaTablet());   // T1-3: koleksi selesai dimuat / tanpa internet → gerbang orang ikut
  fb.dengarkanStatus(() => segarkanUang());   // rules v14: owner memilih / mencabut orang Ringkas atau tanda baca uang → data uang ikut
  // hemat baca nyala (owner 7 Okt): pendengar simpanan tab ini mati → tirai muat ulang (mati: hematMati tidak pernah ada)
  fb.dengarkanStatus((st) => { if (st.hematMati && !_tiraiTab) tiraiTab('Tab ini berhenti menerima data', 'Hemat baca: simpanan perangkat di tab ini tidak lagi diperbarui (biasanya karena tab lain peramban ini). Angka di layar bisa basi — muat ulang. Catatan yang belum terkirim tetap aman di perangkat.', 'Muat ulang', () => location.reload()); });
  gerbang.mulai();   // sebelum Firebase menjawab: gerbang tertutup tanpa formulir (dulu layar kosong); sudah masuk → pintu terbuka cepat
  if (!hematMatiDariAlamat) mulaiFirebase();
}

// ---- HEMAT BACA (owner 7 Okt 2026, siap 2027): saklar per perangkat, bawaan MATI. Mati = Firebase dimulai persis seperti sebelumnya.
// Nyala = SATU klien Firestore per peramban (temuan SDK: tab yang turun dari primer kehilangan pendengar simpanannya tanpa kabar) — kunci tab di
// localStorage; tab kedua bertanya "Pakai di sini"; tab yang kalah menghentikan Firestore-nya dan menyuruh muat ulang.
function mulaiFirebase() {
  if (!fb.hematNyala()) { fb.mulai(gambarAkun); return; }
  const kt = fb.kunciTabHemat();
  const pakai = () => { kt.ambil(); jagaKunciTab(kt); fb.mulai(gambarAkun); };
  if (kt.keadaan() !== 'lain') return pakai();
  tiraiTab('Aplikasi sudah terbuka di tab lain', 'Hemat baca menyala di perangkat ini: satu peramban hanya memakai aplikasi di SATU tab, supaya angka tidak basi diam-diam. Tutup tab yang lain, atau pakai di sini — tab yang lain berhenti dan catatan yang belum terkirim tetap aman.',
    'Pakai di sini', () => { tutupTiraiTab(); pakai(); });
}
function jagaKunciTab(kt) {
  let kalah = false, dilepas = false;
  const cek = () => {
    if (kalah || kt.milik()) return;
    if (dilepas && kt.keadaan() !== 'lain') { dilepas = false; kt.ambil(); return; }   // kembali dari halaman sebelumnya (bfcache), tidak ada tab lain yang mengambil
    kalah = true;
    fb.berhenti('Aplikasi dipakai di tab lain peramban ini — tab ini berhenti supaya angka tidak basi. Muat ulang untuk memakainya di sini.');
    tiraiTab('Dipakai di tab lain', 'Tab lain peramban ini mengambil alih aplikasi (hemat baca: satu tab per peramban). Catatan yang belum terkirim dari tab ini tetap aman di perangkat.', 'Pakai di sini (muat ulang)', () => location.reload());
  };
  setInterval(() => { if (!kalah && !dilepas && !kt.detak()) cek(); }, 4000);
  window.addEventListener('storage', (e) => { if (!e || e.key === null || e.key === 'miqbal_baru_kunci_tab_v1') cek(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) cek(); });
  window.addEventListener('pageshow', cek);
  window.addEventListener('pagehide', () => { if (!kalah) { dilepas = true; kt.lepas(); } });
}
function tiraiTab(judul, ket, tombol, aksi) {
  tutupTiraiTab();
  const bg = document.createElement('div'); bg.className = 'modal-bg tampil'; bg.style.zIndex = '40'; bg.setAttribute('role', 'dialog'); bg.setAttribute('aria-modal', 'true');
  const k = document.createElement('div'); k.className = 'modal kartu';
  const j = document.createElement('div'); j.className = 'serif'; j.style.fontSize = '20px'; j.textContent = judul;
  const t = document.createElement('div'); t.className = 'ket'; t.textContent = ket;
  const b = document.createElement('button'); b.type = 'button'; b.className = 'utama'; b.textContent = tombol; b.addEventListener('click', aksi);
  k.appendChild(j); k.appendChild(t); k.appendChild(b); bg.appendChild(k); document.body.appendChild(bg); _tiraiTab = bg;
}
function tutupTiraiTab() { if (_tiraiTab) { _tiraiTab.remove(); _tiraiTab = null; } }

// nav bawah / samping: kelima petak hidup sejak putaran 14; petak yang layarnya belum ada (tidak ada lagi) mengaku
document.querySelectorAll('[data-tujuan]').forEach((el) => el.addEventListener('click', () => {
  const t = el.dataset.tujuan;
  if (pindah(t)) return;
  kabarSebentar('Layar ' + el.textContent.trim() + ' belum ada di sistem baru.');
}));

// menu samping Mac (owner 23 Sep): sempit; membuka saat kursor menepi ke tepi kiri layar atau masuk ke menu, menutup saat kursor pergi;
// monogram IQ diketuk = buka/tutup (untuk layar sentuh lebar yang tidak punya kursor)
(function () {
  const side = document.querySelector('.side'); if (!side) return;
  let kunci = false;   // dibuka lewat ketukan → tidak ditutup oleh kursor yang pergi
  document.addEventListener('mousemove', (ev) => { if (kunci) return; if (ev.clientX <= 10) side.classList.add('buka'); else if (ev.clientX > 250) side.classList.remove('buka'); });
  side.addEventListener('mouseleave', () => { if (!kunci) side.classList.remove('buka'); });
  side.querySelector('[data-side="toggle"]').addEventListener('click', () => { kunci = !side.classList.contains('buka'); side.classList.toggle('buka', kunci); });
  side.querySelectorAll('.item').forEach((el) => el.addEventListener('click', () => { kunci = false; side.classList.remove('buka'); }));
})();

// layar pembuka: yang terakhir dipakai di perangkat ini (bawaan: Jual) — di balik tirai sampai Firebase menjawab siapa yang masuk (mode cadangan: langsung terbuka)
pindah((() => { try { return localStorage.getItem(KUNCI_TAB) || 'jual'; } catch (e) { return 'jual'; } })()) || pindah('jual');
terapkanKunci(null);
try { sessionStorage.removeItem('miqbal_muat_ulang_modul'); } catch (e) { /* abaikan */ }   // aplikasi berhasil dimuat utuh → penjaga muat-ulang disiapkan lagi
