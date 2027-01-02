#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_tutup_buku_bertahap.py — rancangan TUTUP BUKU BERTAHAP (Okt 2026; owner 1 Okt: batas 18 pemeriksaan kunci per kiriman tetap) di jsc.
KOTAK PASIR (ANGKA & NAMA CONTOH, bukan angka toko). Tanpa peramban.

Yang dijaga:
  T0  saldo pembuka ≤ 18 pemeriksaan = SATU kiriman seperti dulu (tanpa berita acara 'berjalan')
  T1  40 nama berutang (+ 1 bon pemasok + titik kas 31 Des) → 3 kiriman, tiap kiriman ≤ 18 pemeriksaan (penjaga pusat meloloskan), berita acara
      'berjalan' di kiriman PERTAMA, penanda (titik kas · pengaturan/tutupBuku · berita acara 'terkunci') di kiriman TERAKHIR, tanpa id ganda
  T2  sesudah kiriman 1 saja: tahun 2026 masih utuh — era tidak pindah, Agustus tidak FINAL, 12 baris 31 Des sama (piutang tidak dobel), kemajuan = saldo pembuka kiriman 1
  T3  putus di kiriman 2 → lanjutkan: hanya kiriman 2 & 3 (id & isi sama; lanjutan 1 & 2), lalu hanya 3; sesudahnya terkunci, era 2026, pembuka tidak dobel
  T4  arsip terputus → dilanjutkan dari sisa; kemajuan arsip; pemeriksaan ulang dari mesin (hari tutup buku) sama; langkah 7 memakai tahun yang terkunci
      (dulu layar memakai tahun berjalan 2027 → "Kunci tahunnya dulu", berita acara tak pernah selesai) + STATIS uang.js
  T5  batalkan dari 'berjalan' (dan pembatalan yang terputus) → semua pembuka ditarik, era tetap, mulai lagi bisa
  T6  batalkan dari 'terkunci' dengan 19 nama + bon → tiap kiriman tarik ≤ 18 (dulu satu kiriman 21+ → ditolak penjaga, tutup buku tak bisa dibatalkan)
  T7  titik kas sudah maju ke 2 Jan → patokan 31 Des dari tutup hari 31 Des (kolom titik); titik 2 Jan tidak ditimpa; tutup hari menulis kolom titik
  T8  penjualan 1 Jan sebelum tutup buku → pemeriksaan ulang TIDAK berbunyi palsu
  T9  catatan 2026 berubah di tengah jalan → lanjut ditolak (batalkan dulu)
  T10 (asap, bila ada cadangan lokal di _privat/) data toko pada 5 Jan 2027: dipecah, tiap kiriman ≤ 18; batal juga ≤ 18 — hari berjualan tanpa tutup hari
      diberi putusan TIRUAN dulu (tanpa itu pintu masuk wajib menolak karena g1; uji_kunci_periode.PUTUSAN_TIRUAN)
  §8 (syarat wajib hasil tinjauan 1 Okt, docs/rancangan-tutup-buku-bertahap.md):
  N1  HP STAF (tanpa tutupBukuAcara) melihat angka yang SAMA dengan HP owner di tiap titik putus — penanda = batch pembuka ber-penandaBuku (koleksi yang staf baca)
  N2  Lanjutkan sesudah tutup hari Januari: titik 31 Des yang disusun saat mulai TIDAK dikirim (aturan titik dinilai saat kirim), titikDitulis false
  N3  mulai di masa tenggang (2 Jan), lanjut 5 Jan: sisa dipecah ulang dengan jam sekarang — tiap kiriman ≤ 18, penanda tetap terakhir, pembuka tepat sekali
  N4  kiriman yang belum diakui server (masih di antrean perangkat) bukan "masuk": pita fase tunggu, Lanjutkan & Batalkan menolak sampai antrean kosong
  N5  penjualan di antara kiriman 1 dan Lanjutkan (hari yang sama) → periksa ulang tidak berbunyi palsu (patokan diambil tepat sebelum kiriman pertama sesi itu)
  N6  "selesaikan" ditolak selama arsip belum habis; periksa ulang beda = ditolak menyebut barisnya, baru diterima pada ketukan kedua (dicatat di berita acara)
  N7  kalimat berhenti: kiriman 1 tutup buku → "Kunci tahun" lagi; kiriman 1 pembatalan → "Batalkan" lagi (Lanjutkan = meneruskan tutup buku); sesudahnya "Lanjutkan"
  N8  dibatalkan, dikunci lagi, dibatalkan lagi → berita acara mencatat tanggal pembatalan KEDUA
  N9  tutup buku setengah jalan → daftar periksa Kunci bulan punya butir ⛔ (kunci bulan ditolak); sesudah selesai butirnya beres
  Putaran 3 (tinjauan + sanggah sesudah §8):
  P3-AAL1  HP A sedang lanjut arsip, HP B membatalkan sampai tuntas → arsip HP A berhenti di antara potongan (catatan 2026 tidak tersapu sesudah "dibatalkan");
           tombol pita yang mati sungguh mati (CSS + penjaga sibuk)
  P3-AAL1b potongan arsip yang mendarat SESUDAH pembatalan tuntas dikembalikan perangkat yang mengarsip (hanya bila dibatalkan, bukan selesai)
  P3-UTBU1 hasil periksa ulang dibekukan saat arsip habis (berita acara periksaArsip); nota Januari sesudahnya tidak membuat "selesai" berbunyi / tercatat TIDAK SAMA
  P3-UTBU2 baris yang tidak bisa dihitung mesin (titik kas sudah maju) = "belum bisa dihitung" di pita, "selesai", kabar & berita acara — bukan "TIDAK SAMA"
  P3-AAL2  arsip tahun berikutnya putus lalu dilanjutkan: batch penanda tahun lalu diarsipkan paling akhir → tidak ada pembuka tahun lalu tertinggal di koleksi hidup
  P3-AAL3  penanda yang tertahan di HP lain mendarat sesudah pembatalan tuntas → fase RUSAK (batalkan), bukan "lanjutkan arsip"; pembatalan membereskannya
  P3-AAL4  Lanjutkan & Batalkan ditolak tanpa internet atau selama berita acara / pengaturan masih salinan perangkat (Firestore fromCache)
  P3-AAL5  hapus pembatalan yang menunggu server = fase tunggu (Lanjutkan pembatalan ditolak), bukan "sudah ditarik"
  P3-AAL6  tutup buku satu kiriman yang antre: kalimat menyebut pita "Tahun … terkunci" → "Lanjutkan" (arsip), bukan "… sudah masuk"
  P3-AAL7  satu satuan sesudah pecah ulang: pita = saldo pembuka yang sudah masuk; kalimat & progres Lanjutkan = "kiriman lanjutan i dari n" + jumlah itu
  Putaran 4 (owner 1 Okt: SATU PERANGKAT SAJA):
  P4-1  berita acara mencatat PEMEGANG (perangkat yang memulai); selama berjalan / terkunci / membatalkan, Lanjutkan, Batalkan, lanjut arsip, periksa ulang
        & selesai dari perangkat lain DITOLAK dengan kalimat yang menyebut nama pemegang; mulai lagi sesudah dibatalkan = pemegang baru; tanpa pemegang = bebas
  P4-2  AMBIL ALIH dari pemegang yang rusak / hilang: hanya bila tersambung & data dari server, antrean kosong, berita acara diam ≥ 60 menit, pemegang tidak
        berdenyut 15 menit; dua ketukan dengan kalimat peringatan; sesudahnya pemegang lama ditolak; percobaan berikut tidak membawa jejak ambil alih lama
  P4-3  arsip: status dibaca ulang sesudah SETIAP potongan, termasuk yang TERAKHIR — potongan terakhir yang mendarat sesudah pembatalan tuntas dikembalikan
        (simulasi memakai bentuk uang.js yang sebenarnya: UANG_CEK_TIAP_POTONGAN dibaca dari berkasnya)
  P4-4  hasil beku periksa ulang = dokumen TERSENDIRI tanpa kolom status (pengaturan/periksaArsip<tahun>) bertanda percobaan: yang mendarat telat sesudah
        dibatalkan / selesai tidak mengubah status berita acara; hasil beku percobaan lama tidak dipakai percobaan berikut
  P4-5  lembar K6 sesudah kunci: baris yang sisi mesinnya tidak bisa dihitung bertanda "?" (bukan "≠"); kalimat lembar = kalimat pita (bkKalimatPeriksa)
  TRV6-EKOR-1 (tinjauan rules v6) — ekor pembatalan (kembalikan arsip → baca ulang → kembalikan sisa → 'dibatalkan'); yang dijalankan = jalankanBatal
        APA ADANYA dari uang.js (batal_uang membaca berkasnya), HP A beku di satu titik, perangkat lain bekerja, HP A hidup lagi:
        a          Mac B ambil alih → batal tuntas → mulai lagi → arsip → selesai; potongan 2 mendarat sesudahnya → HP A berhenti, potongan itu diarsipkan lagi,
                   arsip percobaan baru tidak dikembalikan, tidak ada berita acara; angka = sebelum HP A hidup lagi; tetap 'selesai'
        titik 1–4  sama, beku sebelum pengembalian pertama / sebelum baca ulang / saat baca ulang / sebelum 'dibatalkan' → berhenti di titik itu
        b          pembatalan biasa satu perangkat (dari terkunci & berjalan): tuntas seperti sebelum, penjaga tidak pernah berbunyi
        c          Mac B batal tuntas, belum mulai lagi → HP A berhenti, TIDAK mengarsipkan (catatan itu tempatnya di buku hidup)
        pemegang · dua tab (percobaan lain, pemegang sama) · berjalan (percobaan baru baru kiriman 1) · balik (pulihBalikBuku: percobaan sama = tidak)

  SIAP 2027 (owner 7 Okt 2026, paket A — "gua mau semua siap ketika sudah tahun 2027"):
  S-A1     hari berjualan tanpa tutup hari: tanpa putusan g1 & susunKunci MENOLAK; putusan per tanggal (alasan ≥ 5) = dokumen aturanToko/putusanHari; putusan
           riwayat kunci bulan dipakai ulang; ikut berita acara; dicabut → menolak lagi; tutup hari tidak dibuat mundur
  S-RITUAL ritual penuh: periksa ulang 14 baris sama (12 + modal owner + upah); A3 tanda buku (25 kg, digabung, adukan, merek pemasok, berstok 0) & rak Jual
           sebelum = sesudah; A4 modal owner menyeberang (pembuka 31 Des, bukan uang masuk); A6 upah belum dibayar sama (patokan sistem lama dibawa berita acara),
           upah Desember yang dibayar Januari dibukukan ke Januari; A7 KR1 / laju / daftar pelanggan sebelum = sesudah (identitas dengan mesin sebelum ritual)
  S-A5     stok/kemasan minus, kelebihan bayar pelanggan, bayar lebih ke pemasok: g6 menolak dengan kalimat & jalan beres, baris pembanding tidak buta minus
  S-A8     perkiraan kuota tulis/hapus/baca vs batas Spark + jam reset (14.00/15.00 WIB) + peringatan MEPET / TIDAK MUAT + perkiraan Batalkan
  S-A9     catatan 2026 yang mendarat sesudah penanda (di tengah arsip / sesudah selesai): terdeteksi, pita selesaikan (bukan lanjutkan arsip), ketukan kedua,
           tercatat di berita acara & Beranda, "sudah dicatat" tanpa menghapus
  S-BERAT  (Tahap 6, owner 25 Nov 2026 "bawa berat asli") saldo pembuka membawa berat asli karung sisa kedatangan ikut timbang (beratAsli per potongan lapisan,
           terlama dulu, + karung terakhir keluar): tangan 5 buku; ritual penuh → karung berikutnya, n karung, langit-langit, retur tanpa nota, tumpukan & rak Jual
           sebelum = sesudah; nota & kedatangan Januari sebelum ritual tidak ikut; buku tanpa timbang baris persis; tahun berikutnya; potongan rusak diabaikan
  S-MODAL  (owner 25 Nov 2026 "bangun per kedatangan" + "simpan apa adanya") saklar FIFO MENYALA, nota & kedatangan Januari SEBELUM ritual: saldo pembuka satu
           baris per irisan modal (terlama dulu, karung di baris pertama, berat asli dibagi per irisan), rupiah apa adanya (tanpa pembulatan), ringkasan berita
           acara per buku, langkah 4 & periksa ulang SAMA; per merek kg / rupiah / modal berikutnya / berat karung berikutnya sebelum = sesudah (tangan, 3 buku)
  S-PINDAH takar wadah tahun yang ditutup: dokumen pindah bukunya ikut arsip, takarnya tidak — tumpukan gudang tetap = sebelum ritual (1 Jan 2027: Cocokkan
           menampilkan tumpukan bayangan, koreksi owner ikut salah)
  S-AWAL   layar yang membandingkan dengan 31 Des sesudah arsip: kekayaan saat titik kas, beda "belum terjelaskan" di Jurnal, dan stok awal HPP periode Januari
           memakai neraca potret — bukan stok nol yang dibaca mesin (1 Jan 2027: kekayaan "naik" sebesar seluruh stok)
  S-A2     Beranda 3 Jan: tutup buku tahun lalu belum dikerjakan — kunci bulan menunggu (daftar periksa kunci bulan: uji_kunci_periode.py)
  ASAP SIAP 2027 (cadangan LOKAL, tidak di-commit; dilewati di CI): ritual penuh pada 1 Jan 2027 15.10 & 5 Jan 2027 (+ Batalkan) dengan putusan TIRUAN:
           semua baris sama persis, rak Jual, buku 25 kg, tanda buku, modal, upah, KR1 tiap pelanggan terdaftar, laju, daftar pelanggan, stok tiap buku sama.
           Tahap 6: berat asli tiap buku sebelum = sesudah; jalur ke-4 = pembetulan timbang kedatangan 25 Nov dulu (buku ikut timbang menyeberang tahun).
           Modal per kedatangan: jalur ke-5 & 6 = nota Januari TIRUAN sebelum ritual (1 karung / 37 % sisa tiap buku) → periksa ulang tetap SAMA; tiap jalur
           memeriksa baris pembuka beras per buku (Σ kg = sisa 31 Des, rupiah dibulatkan = cara lama, banyak baris = banyak irisan modal, karung di baris pertama).
           python3 alat-uji/uji_tutup_buku_bertahap.py --asap=/jalur/backup-batch-….json   (atau env TUTUP_BUKU_ASAP=/jalur/…)

    python3 alat-uji/uji_tutup_buku_bertahap.py            → N lulus · 0 gagal
    python3 alat-uji/uji_tutup_buku_bertahap.py --kontrol  → logika yang dirusak wajib ketahuan
"""
import os, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_kunci_periode  # noqa: E402
import uji_uang_baru  # noqa: E402
JSC = uji_kunci_periode.JSC
MODUL = uji_kunci_periode.MODUL + ['baru/js/layar/sistem-logika.js', bundel_baru.JR_MODUL[0], bundel_baru.KR_MODUL, bundel_baru.SH_MODUL]
JAM = "var __KINI = new Date('2027-01-05T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"

SKENARIO = r"""
var gagal = [], lulus = 0; var J = JSON.stringify;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + ket : '')); }
function coba(nama, f) { try { f(); } catch (e) { gagal.push(nama + ' → JATUH: ' + (e && e.message ? e.message : e)); } }
var TITIK31 = { tanggal: '2026-12-31', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 };
function kotak(nNama, tambah) {
  KOLEKSI.forEach(function (k) { pasok(k.nama, []); }); Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
  // gladi ulang 23 Nov 2026 (K-C): titipan tablet kotak pasir yang masih menunggu diputus dulu — tanpa itu g9 menahan tutup buku
  pasok('persetujuan', cacheMentah('persetujuan').map(function (m) { return m.tindakan === 'uangKeluar' && (m.status || 'menunggu') === 'menunggu' ? Object.assign({}, m, { status: 'ditolak', alasanTolak: 'kotak pasir: diputus sebelum tutup buku' }) : m; }));
  pasok('aturanToko', []); pasok('tutupBukuAcara', []); pasok('pengaturan', []); while (arsipSimulasi().length) pulihkanArsip(arsipSimulasi()[0].tahun, []);
  var jual = KOTAK.penjualan.slice(); for (var q = 0; q < nNama; q++) jual.push({ id: 'k' + q, tanggal: '2026-08-' + String(2 + (q % 20)).padStart(2, '0'), jam: '10:00', caraBayar: 'Kredit', jenis: 'karung', merkSumber: 'Angsa', totalKg: 10, beratKarungAcuan: 50, jumlahKarung: 0.2, hargaTotal: 200000, hppTotalSaatJual: 130000, namaPelanggan: 'Pengutang Contoh ' + q });
  (tambah || []).forEach(function (x) { jual.push(x); }); pasok('penjualan', jual);
  // siap 2027 (A1): hari berjualan kotak pasir tanpa tutup hari diputus "diterima apa adanya" — tanpa putusan, susunKunci menolak (gerbang g1 di pintu masuk)
  putusSemua();
  localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(TITIK31));
}
// semua tahun yang ada di kotak (P3-AAL2 menutup 2027 juga — panggil lagi sesudah menambah nota)
function putusSemua() { var tH = {}; ambilTutupHari().forEach(function (t) { tH[t.tanggal] = 1; }); var ph = {}; ambilPenjualan().forEach(function (p) { if (p.tanggal && !tH[p.tanggal]) ph[p.tanggal] = { jenis: 'diterima', alasan: 'kotak pasir — hari contoh tanpa tutup hari' }; });
  pasok('aturanToko', cacheMentah('aturan').filter(function (d) { return String(d.id) !== 'putusanHari'; }).concat([{ id: 'putusanHari', hari: ph }])); }
var n0 = 50000; function jam(iso) { __KINI = new Date(iso).getTime(); return { tanggal: kpWib(new Date(iso)).iso, jam: '10:00', kini: new Date(iso).toISOString(), idUnik: function () { n0 += 1; return n0; } }; }
var D = { paraf: { owner: true, saksi: true }, saksi: 'Saksi Contoh', langkah: {} };
// satu kiriman "masuk server": penjaga pusat yang sama dengan layar (bulan terkunci / > 18 pemeriksaan = tidak dikirim), lalu cache
var tolakPenjaga = [];
function kirim(k) { var j = jagaKunci(k.dokumen || [], k.hapus || []); if (j) { tolakPenjaga.push(j.pesan); return false; }
  if (k.hapus && k.hapus.length) terapkanKeCache(k.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); if (k.dokumen && k.dokumen.length) terapkanKeCache(k.dokumen); return true; }
function idKiriman(k) { return k.dokumen.map(function (x) { return x.koleksi + '|' + x.data.id + '|' + (x.data.status || ''); }).join(','); }
function baris(B) { var o = {}; B.harta.concat(B.utang).forEach(function (b) { o[b.id] = b.n; }); return o; }
function samaBaris(a, b) { return Object.keys(a).every(function (k) { return (a[k] === null && b[k] === null) || (a[k] !== null && b[k] !== null && Math.abs(a[k] - b[k]) < 0.5); }); }
var PEMBUKA = ['batch', 'piutang', 'kasbon', 'produksi', 'bahanKemasan', 'bahanLiteran', 'utangPemasok', 'utangOwner', 'amplop', 'modal'];   // siap 2027: modal owner punya saldo pembuka
function nPembukaMentah(tahun) { var n = 0; PEMBUKA.forEach(function (c) { cacheMentah(c).forEach(function (x) { if (x.tutupBuku && Number(x.tahunDari) === tahun) n += 1; }); }); return n; }
function acara(tahun) { return ambilTutupBukuAcara().find(function (a) { return Number(a.tahun) === tahun; }) || null; }
var R, W, L, B;

// ---- T0 · sedikit nama = satu kiriman seperti dulu
coba('T0', function () { kotak(5); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W);
  ok('T0 5 nama berutang: SATU kiriman (≤ 18), tanpa berita acara berjalan; kiriman itu sudah membawa penanda terkunci', !R.tolak && R.kiriman && R.kiriman.length === 1 && R.kiriman[0].get <= 18
    && !R.kiriman[0].dokumen.some(function (x) { return x.koleksi === 'tutupBukuAcara' && x.data.status === 'berjalan'; }) && R.kiriman[0].dokumen.some(function (x) { return x.koleksi === 'tutupBukuAcara' && x.data.status === 'terkunci'; }), J(R.tolak || R.kiriman.map(function (k) { return k.get; }))); });

// ---- T1 · 40 nama → 3 kiriman
coba('T1', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W);
  ok('T1 40 nama berutang tidak ditolak (dipecah)', !R.tolak, R.tolak);
  var K = R.kiriman || []; var gets = K.map(function (k) { return butuhGet(k.dokumen, k.hapus || []); });
  ok('T1 3 kiriman; tiap kiriman ≤ 18 pemeriksaan kunci menurut penjaga pusat (18 + 18 + 7)', K.length === 3 && gets.every(function (g) { return g <= 18; }) && K.every(function (k) { return !jagaKunci(k.dokumen, k.hapus || []); }), J(gets));
  ok('T1 berita acara BERJALAN (rencana + dokumen pembuka) di kiriman PERTAMA; penanda (titik 31 Des · pengaturan/tutupBuku · berita acara TERKUNCI) hanya di kiriman TERAKHIR',
    K.length === 3 && K[0].dokumen[0].koleksi === 'tutupBukuAcara' && K[0].dokumen[0].data.status === 'berjalan' && K[0].dokumen[0].data.rencana.n === 3 && K[0].dokumen[0].data.pembuka.length === R.acara.nPembuka
    && K.slice(0, 2).every(function (k) { return !k.dokumen.some(function (x) { return (x.koleksi === 'pengaturan') || (x.koleksi === 'tutupBukuAcara' && x.data.status === 'terkunci'); }); })
    && ['titikKas', 'tutupBuku'].every(function (id) { return K[2].dokumen.some(function (x) { return x.koleksi === 'pengaturan' && x.data.id === id; }); }) && K[2].dokumen.some(function (x) { return x.koleksi === 'tutupBukuAcara' && x.data.status === 'terkunci'; }));
  var ids = {}; var dobel = 0, n = 0; K.forEach(function (k) { k.dokumen.forEach(function (x) { if (!x.data.tutupBuku) return; n += 1; var key = x.koleksi + '|' + x.data.id; if (ids[key]) dobel += 1; ids[key] = 1; }); });
  ok('T1 semua dokumen saldo pembuka ada tepat sekali di kiriman (' + R.acara.nPembuka + ')', n === R.acara.nPembuka && dobel === 0, J([n, dobel])); });

// ---- T2 · sesudah kiriman 1 saja: tahun lama utuh
coba('T2', function () { var sebelumMesin = baris(barisTahun(2026)); var piutang0 = hitungPiutang('2026-12-31').reduce(function (a, x) { return a + x.sisa; }, 0);
  ok('T2 kiriman 1 masuk (penjaga pusat meloloskan)', kirim(R.kiriman[0]), tolakPenjaga.slice(-1)[0]);
  ok('T2 era TIDAK pindah (bkEra null, ssEraTutupBuku null), layar K6 tetap tahun 2026, Agustus 2026 tidak FINAL', bkEra() === null && ssEraTutupBuku() === null && tahunBuku(new Date(__KINI)).tahun === 2026 && lpFinal('2026-08') === false, J([bkEra(), ssEraTutupBuku(), tahunBuku(new Date(__KINI)).tahun, lpFinal('2026-08')]));
  ok('T2 mesin tidak melihat pembuka yang baru sebagian: 12 baris 31 Des sama, piutang tidak dobel', samaBaris(sebelumMesin, baris(barisTahun(2026))) && hitungPiutang('2026-12-31').reduce(function (a, x) { return a + x.sisa; }, 0) === piutang0, J([piutang0, hitungPiutang('2026-12-31').reduce(function (a, x) { return a + x.sisa; }, 0)]));
  var KM = kemajuanBuku(); ok('T2 kemajuan: saldo pembuka kiriman 1 dari semua (satuan saldo pembuka, putaran 3 AAL7), kalimat menyebut tahun masih terbuka', KM && KM.fase === 'pembuka' && KM.sudah === R.kiriman[0].pembuka.length && KM.total === R.acara.nPembuka && /MASIH TERBUKA/.test(KM.teks), J(KM));
  ok('T2 mulai baru ditolak selama berjalan', /sedang berjalan/.test(susunKunci(2026, D, W).tolak || ''), susunKunci(2026, D, W).tolak); });

// ---- T3 · putus di kiriman 2 → lanjut
coba('T3', function () { L = lanjutBuku(2026);
  ok('T3 lanjut sesudah putus di kiriman 2: tinggal kiriman 2 & 3 (lanjutan 1 & 2), isi & id SAMA dengan rencana', !L.tolak && L.sudah === R.kiriman[0].pembuka.length && L.kiriman.length === 2 && L.kiriman[0].ke === 1 && L.kiriman[0].lanjutan && idKiriman(L.kiriman[0]) === idKiriman(R.kiriman[1]) && idKiriman(L.kiriman[1]) === idKiriman(R.kiriman[2]), J(L.tolak || [L.sudah, L.kiriman.map(function (k) { return k.ke; })]));
  ok('T3 kiriman 2 masuk', kirim(L.kiriman[0]), tolakPenjaga.slice(-1)[0]);
  L = lanjutBuku(2026); ok('T3 lanjut lagi: hanya kiriman 3 = lanjutan 1 dari 1 (kiriman 2 tidak dikirim ulang)', !L.tolak && L.kiriman.length === 1 && L.kiriman[0].ke === 1 && L.kiriman[0].total === 1 && idKiriman(L.kiriman[0]) === idKiriman(R.kiriman[2]), J(L.tolak || L.kiriman.map(function (k) { return k.ke; })));
  ok('T3 kiriman 3 (penanda) masuk', kirim(L.kiriman[0]), tolakPenjaga.slice(-1)[0]);
  ok('T3 sesudah penanda: berita acara terkunci, era 2026, K6 pindah ke 2027; pembuka tepat ' + R.acara.nPembuka + ' (tidak dobel); lanjut tidak ada lagi',
    acara(2026).status === 'terkunci' && bkEra() === 2026 && tahunBuku(new Date(__KINI)).tahun === 2027 && nPembukaMentah(2026) === R.acara.nPembuka && !!lanjutBuku(2026).tolak, J([acara(2026).status, bkEra(), nPembukaMentah(2026)])); });

// ---- T4 · arsip terputus → lanjut; pemeriksaan ulang
coba('T4', function () { var KM = kemajuanBuku(); var total = R.arsip.length;
  ok('T4 kemajuan arsip: 0 dari ' + total + ' (angka toko dobel sampai habis)', KM && KM.fase === 'arsip' && KM.sisa === total && /DOBEL/.test(KM.teks), J(KM));
  arsipkanDokumen(2026, arsipBuku(2026).daftar.slice(0, 18)); KM = kemajuanBuku();
  ok('T4 arsip putus sesudah potongan 1 → kemajuan 18 dari ' + total + '; sisa dihitung ulang dari catatan yang masih ada', KM.fase === 'arsip' && KM.sudah === 18 && arsipBuku(2026).n === total - 18, J(KM));
  arsipkanDokumen(2026, arsipBuku(2026).daftar); KM = kemajuanBuku();
  ok('T4 lanjut arsip sampai habis → fase selesaikan', KM && KM.fase === 'selesaikan' && arsipBuku(2026).n === 0, J(KM));
  var PU = periksaUlangBuku(2026); ok('T4 pemeriksaan ulang dari mesin (hari tutup buku) = sebelum apa pun dikirim: 12 baris sama', PU && PU.semuaSama, J(PU && PU.beda));
  var KMs = kemajuanBuku(); var SL = susunSelesai(KMs.tahun, 'cadangan-sesudah.json', W); if (!SL.tolak) kirim(SL);
  ok('T4 langkah 7 memakai tahun yang TERKUNCI (2026, bukan tahun layar 2027): selesai; sesudahnya tidak ada yang tertunda', KMs.tahun === 2026 && tahunBuku(new Date(__KINI)).tahun === 2027 && !SL.tolak && acara(2026).status === 'selesai' && kemajuanBuku() === null, J([KMs, SL.tolak, acara(2026).status])); });

// ---- T5 · batal dari berjalan (+ pembatalan terputus)
coba('T5', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); var s0 = baris(barisTahun(2026)); kirim(R.kiriman[0]); kirim(R.kiriman[1]);
  B = susunBatal(2026, [], W); ok('T5 batal dari berjalan: tiap kiriman tarik ≤ 18, tanpa ubah era/titik', !B.tolak && B.kiriman.every(function (k) { return butuhGet(k.dokumen, k.hapus) <= 18; }) && !B.kiriman[0].dokumen.some(function (x) { return x.koleksi === 'pengaturan'; }), J(B.tolak || B.kiriman.map(function (k) { return k.get; })));
  kirim(B.kiriman[0]);
  ok('T5 pembatalan putus sesudah kiriman 1: mulai baru ditolak, kemajuan fase batal', /Pembatalan tutup buku 2026 belum selesai/.test(susunKunci(2026, D, W).tolak || '') && (kemajuanBuku() || {}).fase === 'batal', J([susunKunci(2026, D, W).tolak, kemajuanBuku()]));
  B = susunBatal(2026, [], W); B.kiriman.forEach(kirim); kirim({ dokumen: [B.akhir] });
  ok('T5 pembatalan dilanjutkan: semua pembuka ditarik, berita acara dibatalkan, era null, 12 baris sama seperti sebelum; mulai lagi BISA', nPembukaMentah(2026) === 0 && acara(2026).status === 'dibatalkan' && bkEra() === null && samaBaris(s0, baris(barisTahun(2026))) && !susunKunci(2026, D, W).tolak, J([nPembukaMentah(2026), acara(2026).status, susunKunci(2026, D, W).tolak])); });

// ---- T6 · batal dari terkunci, 19 nama + bon
coba('T6', function () { kotak(19); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); var s0 = baris(barisTahun(2026)); var nJual = ambilPenjualanSemua().length;
  R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  B = susunBatal(2026, arsipSimulasi(), W); var g = B.tolak ? [] : B.kiriman.map(function (k) { return butuhGet(k.dokumen, k.hapus); });
  ok('T6 batal dari terkunci (19 nama + bon): dipecah, tiap kiriman ≤ 18 dan lolos penjaga pusat', !B.tolak && B.kiriman.length >= 2 && g.every(function (x) { return x <= 18; }) && B.kiriman.every(function (k) { return !jagaKunci(k.dokumen, k.hapus); }), J(B.tolak || g));
  B.kiriman.forEach(kirim); pulihkanArsip(2026, B.pulih); kirim({ dokumen: [B.akhir] });
  ok('T6 sesudah batal: era null, penjualan kembali utuh, 12 baris 31 Des sama seperti sebelum', bkEra() === null && ambilPenjualanSemua().length === nJual && samaBaris(s0, baris(barisTahun(2026))) && nPembukaMentah(2026) === 0, J([bkEra(), ambilPenjualanSemua().length, nJual])); });

// ---- T7 · titik kas sudah maju ke Januari
coba('T7', function () { kotak(5); var S31 = saldoKantong('2026-12-31');
  pasok('tutupHari', [{ id: '2026-12-31', tanggal: '2026-12-31', jam: '20:00', omzet: 0, titik: { laci: S31.laci, rekening: S31.rekening, amplop: S31.amplop, brankas: S31.brankas } }]);
  localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2027-01-02', laci: S31.laci + 500000, brankas: S31.brankas, rekening: S31.rekening, amplop: S31.amplop }));
  W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); var kas = R.tolak ? {} : baris({ harta: R.sebelum.harta, utang: [] });
  ok('T7 titik kas 2 Jan: kunci TIDAK ditolak; uang per tempat 31 Des = hitungan tutup hari 31 Des; titik 2 Jan tidak ditimpa (titik tidak ditulis)', !R.tolak && R.titikTahun && R.titikTahun.dari === 'tutupHari' && kas.laci === S31.laci && kas.brankas === S31.brankas && kas.rekening === S31.rekening && kas.amplop === S31.amplop && R.titik === null && !R.dokumen.some(function (x) { return x.data.id === 'titikKas'; }), J(R.tolak || [R.titikTahun, kas]));
  R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  ok('T7 sesudah kunci & arsip: titik kas tetap 2 Jan; pemeriksaan ulang sama', ambilTitikKas().tanggal === '2027-01-02' && (periksaUlangBuku(2026) || {}).semuaSama, J([ambilTitikKas(), periksaUlangBuku(2026) && periksaUlangBuku(2026).beda]));
  // tutup hari menulis kolom titik di dokumennya = isi titik kas malam itu
  kotak(0); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-12-30', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
  var W31 = jam('2026-12-31T20:00:00+07:00'); var DT = { lembar: { 100000: 20 }, receh: 0, alasan: 'uji', rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: { laci: 'beres', timbang: 'lewat', amankan: 'lewat' } };
  var TT = susunTutup(DT, W31, true); var dt = TT.tolak ? null : TT.dokumen.find(function (x) { return x.koleksi === 'tutupHari'; }).data;
  ok('T7 tutup hari 31 Des: dokumen tutupHari membawa titik = titik kas malam itu (laci, rekening, amplop, brankas)', !!dt && !!dt.titik && ['laci', 'rekening', 'amplop', 'brankas'].every(function (k) { return dt.titik[k] === TT.titik[k]; }), J(TT.tolak || (dt && dt.titik))); });

// ---- T8 · penjualan 1 Jan
coba('T8', function () { kotak(5, [{ id: 'jan1', tanggal: '2027-01-01', jam: '09:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 650000 }]);
  W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  var PU = periksaUlangBuku(2026); ok('T8 ada penjualan 1 Jan: pemeriksaan ulang dari mesin TIDAK berbunyi palsu (stok & laci sama)', !R.tolak && PU && PU.semuaSama, J(R.tolak || (PU && PU.beda))); });

// ---- T9 · catatan tahun lama berubah di tengah jalan
coba('T9', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); kirim(R.kiriman[0]);
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'susulan', tanggal: '2026-12-20', jam: '10:00', caraBayar: 'Kredit', jenis: 'karung', merkSumber: 'Angsa', totalKg: 10, beratKarungAcuan: 50, jumlahKarung: 0.2, hargaTotal: 200000, hppTotalSaatJual: 130000, namaPelanggan: 'Pengutang Susulan' } }]);
  L = lanjutBuku(2026); ok('T9 nota 20 Des masuk di tengah jalan → lanjut DITOLAK dengan kalimat (batalkan, lalu mulai lagi)', !!L.tolak && /berubah sejak tutup buku dimulai/.test(L.tolak), J(L)); });

// ---- §8 no. 1 · HP STAF: hanya koleksi yang staf dengar (akses.js pendengarPeran — tanpa tutupBukuAcara, kasbon, utang, …); angka HARUS sama dengan HP owner
function sebagaiStaf(f) {
  var dengar = {}; pendengarPeran({ jenis: 'aktif', peran: 'karyawan', nama: 'staf', uid: 'u1' }).forEach(function (p) { dengar[p.nama] = p.dok || true; });
  var simpan = {}; KOLEKSI.forEach(function (k) { simpan[k.nama] = cacheMentah(k.cache); var d = dengar[k.nama];
    if (!d) pasok(k.nama, []); else if (d !== true) pasok(k.nama, cacheMentah(k.cache).filter(function (x) { return d.indexOf(String(x.id)) >= 0; })); });
  try { return f(); } finally { KOLEKSI.forEach(function (k) { pasok(k.nama, simpan[k.nama]); }); }
}
function lihatToko() { var st = hitungStokKarungPerMerk(); var kg = 0, rp = 0; Object.keys(st).forEach(function (m) { kg += st[m].sisaKg; rp += st[m].sisaKg * (st[m].hppTerakhirPerKg || 0); });
  var km = hitungStokKemasan(); var u = 0; Object.keys(km).forEach(function (k) { u += km[k].sisaUnit; });
  var bk = hitungStokBahanKemasan(), bl = hitungStokBahanLiteran(); var pcs = 0; Object.keys(bk).forEach(function (j) { pcs += bk[j].sisaPcs; }); Object.keys(bl).forEach(function (j) { pcs += bl[j].sisaPcs; });
  return J({ kg: Math.round(kg * 10) / 10, rp: Math.round(rp), kemasan: u, kantong: pcs, piutang: hitungPiutang().reduce(function (a, x) { return a + x.sisa; }, 0), era: ssEraTutupBuku() }); }
var titikPutus = [];
function bandingStaf(label) { var o = lihatToko(); var s = sebagaiStaf(lihatToko); titikPutus.push({ label: label, owner: o, staf: s }); }
function stafBeda() { return titikPutus.filter(function (t) { return t.owner !== t.staf; }).map(function (t) { return t.label + ' owner ' + t.owner + ' staf ' + t.staf; }); }
coba('N1', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); titikPutus = [];
  var awal = lihatToko(); bandingStaf('awal');
  R.kiriman.forEach(function (k, i) { kirim(k); bandingStaf('sesudah kiriman ' + (i + 1) + ' dari ' + R.kiriman.length); });
  var A = arsipBuku(2026).daftar; arsipkanDokumen(2026, A.slice(0, 18)); bandingStaf('arsip 18 dari ' + A.length); arsipkanDokumen(2026, arsipBuku(2026).daftar); bandingStaf('arsip habis');
  B = susunBatal(2026, arsipSimulasi(), W); B.kiriman.forEach(function (k, i) { kirim(k); bandingStaf('batal dari terkunci · kiriman tarik ' + (i + 1) + ' dari ' + B.kiriman.length); });
  pulihkanArsip(2026, B.pulih); kirim({ dokumen: [B.akhir] }); bandingStaf('sesudah batal');
  kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); kirim(R.kiriman[0]); kirim(R.kiriman[1]);
  B = susunBatal(2026, [], W); B.kiriman.forEach(function (k, i) { kirim(k); bandingStaf('batal dari berjalan · kiriman tarik ' + (i + 1) + ' dari ' + B.kiriman.length); });
  var staf2 = titikPutus.filter(function (t) { return /kiriman (1|2) dari 3$/.test(t.label); });
  ok('N1 HP staf = HP owner di SETIAP titik putus (kiriman pembuka, arsip, batal dari terkunci & dari berjalan) — ' + titikPutus.length + ' titik', titikPutus.length >= 9 && !stafBeda().length, J(stafBeda()));
  ok('N1 selama berjalan HP staf melihat tahun 2026 utuh (stok & piutang tidak dobel)', staf2.length === 2 && staf2.every(function (t) { return t.staf === awal; }), J(staf2)); });

// ---- §8 no. 2 · Lanjutkan sesudah tutup hari Januari: titik kas Januari (hitungan fisik) TIDAK ditimpa titik 31 Des yang disusun saat mulai
function dokDi(K, koleksi, id) { var out = []; (K || []).forEach(function (k) { k.dokumen.forEach(function (x) { if (x.koleksi === koleksi && (id === undefined || String(x.data.id) === id)) out.push(x.data); }); }); return out; }
coba('N2', function () { kotak(40); W = jam('2027-01-02T07:00:00+07:00'); R = susunKunci(2026, D, W); var titikRencana = dokDi(R.kiriman, 'pengaturan', 'titikKas').map(function (t) { return t.tanggal; });
  kirim(R.kiriman[0]);
  var T2 = { id: 'titikKas', tanggal: '2027-01-02', laci: 2450000, brankas: 10000000, rekening: 3000000, amplop: 1000000, diubahPada: '2027-01-02T13:00:00.000Z' };
  terapkanKeCache([{ koleksi: 'pengaturan', data: T2 }]); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(T2));
  jam('2027-01-03T08:00:00+07:00'); L = lanjutBuku(2026); var bawa = dokDi(L.kiriman, 'pengaturan', 'titikKas'); var ak = dokDi(L.kiriman, 'tutupBukuAcara').filter(function (a) { return a.status === 'terkunci'; })[0];
  (L.kiriman || []).forEach(kirim); var dok = dokDiCache('pengaturan', 'titikKas');
  ok('N2 mulai 2 Jan pagi (rencana membawa titik 31 Des), tutup hari 2 Jan memajukan titik, Lanjutkan 3 Jan: titik 31 Des TIDAK dikirim, berita acara titikDitulis false, titik kas tetap 2 Jan (laci 2.450.000)',
    titikRencana.join() === '2026-12-31' && !L.tolak && !bawa.length && !!ak && ak.titikDitulis === false && !L.titik && dok.tanggal === '2027-01-02' && dok.laci === 2450000 && acara(2026).status === 'terkunci',
    J([titikRencana, L.tolak, bawa, ak && ak.titikDitulis, dok]));
  B = susunBatal(2026, [], W); ok('N2 batal sesudahnya tidak mengembalikan titik kas (titik 2 Jan dipertahankan)', !B.tolak && !B.titik && !dokDi(B.kiriman, 'pengaturan', 'titikKas').length, J(B.tolak || B.titik)); });

// ---- §8 no. 3 · mulai di masa tenggang (2 Jan: tulisan bertanggal Desember tanpa pemeriksaan), lanjut 5 Jan: kiriman sisa dipecah ulang dengan jam SEKARANG
coba('N3', function () { var tambah = []; for (var q = 0; q < 20; q++) tambah.push({ id: 'd' + q, tanggal: '2026-12-' + String(10 + (q % 15)).padStart(2, '0'), jam: '10:00', caraBayar: 'Kredit', jenis: 'karung', merkSumber: 'Angsa', totalKg: 10, beratKarungAcuan: 50, jumlahKarung: 0.2, hargaTotal: 200000, hppTotalSaatJual: 130000, namaPelanggan: 'Pengutang Desember ' + q });
  kotak(25, tambah); W = jam('2027-01-02T10:00:00+07:00'); R = susunKunci(2026, D, W); var rencana = R.tolak ? R.tolak : R.kiriman.map(function (k) { return k.get; });
  kirim(R.kiriman[0]); jam('2027-01-05T10:00:00+07:00'); var lama = R.kiriman.slice(1).map(function (k) { return butuhGet(k.dokumen, k.hapus || []); });
  L = lanjutBuku(2026); var g = L.tolak ? [] : L.kiriman.map(function (k) { return butuhGet(k.dokumen, k.hapus || []); }); var masuk = L.tolak ? [] : L.kiriman.map(kirim);
  ok('N3 kiriman rencana 2 Jan dihitung pada 5 Jan > 18 (keadaan yang dulu ditolak selamanya)', lama.some(function (x) { return x > 18; }), J([rencana, lama]));
  ok('N3 lanjut 5 Jan: sisa dipecah ulang — tiap kiriman ≤ 18 & lolos penjaga pusat, nomor kiriman lanjutan mulai 1 (putaran 3 AAL7), penanda hanya di kiriman terakhir; sesudahnya terkunci, tiap pembuka tepat sekali',
    !L.tolak && L.kiriman.length >= 2 && g.every(function (x) { return x <= 18; }) && masuk.every(Boolean) && L.kiriman[0].ke === 1 && L.kiriman[0].lanjutan && L.kiriman.every(function (k, i) { return k.penanda === (i === L.kiriman.length - 1); })
    && acara(2026).status === 'terkunci' && nPembukaMentah(2026) === R.acara.nPembuka && !lanjutBuku(2026).kiriman, J([rencana, g, L.tolak, masuk, tolakPenjaga.slice(-1)])); });

// ---- §8 no. 4 · kiriman yang BELUM diakui server (opsi tunggu 30 detik habis): Firestore sudah menaruhnya di cache (hasPendingWrites) — bukan "masuk"
function tundakan(k) { var per = {}; k.dokumen.forEach(function (x) { (per[x.koleksi] = per[x.koleksi] || []).push(String(x.data.id)); }); if (typeof setelTertunda === 'function') Object.keys(per).forEach(function (c) { setelTertunda(c, per[c]); }); }
function lepasTunda() { if (typeof setelTertunda === 'function') KOLEKSI.forEach(function (k) { setelTertunda(k.nama, []); }); }
coba('N4', function () { kotak(40); W = jam('2027-01-05T08:00:00+07:00'); R = susunKunci(2026, D, W);
  terapkanKeCache(R.kiriman[0].dokumen); tundakan(R.kiriman[0]);
  var KM = kemajuanBuku(); L = lanjutBuku(2026); var Bt = susunBatal(2026, [], W);
  ok('N4 kiriman 1 masih antre di perangkat: pita TIDAK menghitungnya masuk (fase tunggu); Lanjutkan & Batalkan menolak dengan kalimat menunggu server',
    !!KM && KM.fase === 'tunggu' && !KM.sudah && /menunggu server/.test(KM.teks) && !!L.tolak && /menunggu server/.test(L.tolak) && !!Bt.tolak && /menunggu server/.test(Bt.tolak), J([KM, L.tolak || L.kiriman.length, Bt.tolak || Bt.kiriman.length]));
  lepasTunda(); L = lanjutBuku(2026); ok('N4 server mengaku kiriman 1 → Lanjutkan mengirim sisanya (2 kiriman lanjutan)', !L.tolak && L.kiriman.length === 2 && L.kiriman[0].ke === 1 && L.kiriman[0].lanjutan, J(L.tolak || L.kiriman.length));
  kirim(L.kiriman[0]); terapkanKeCache(L.kiriman[1].dokumen); tundakan(L.kiriman[1]); KM = kemajuanBuku();
  ok('N4 kiriman PENANDA masih antre: pita fase tunggu (bukan "terkunci" / arsip), Lanjutkan menolak', !!KM && KM.fase === 'tunggu' && !!lanjutBuku(2026).tolak, J(KM));
  lepasTunda(); KM = kemajuanBuku(); ok('N4 penanda diakui server → fase arsip', !!KM && KM.fase === 'arsip', J(KM)); });
lepasTunda();

// ---- §8 no. 5 · mulai 2 Jan 07.00, putus sesudah kiriman 1, toko berjualan 09.00, Lanjutkan 21.00 hari yang sama → periksa ulang TIDAK berbunyi palsu
// (sanggahan Paket C: patokan menyimpan JAM-nya — catatan hari itu yang belum ada saat patokan & jamnya SEBELUM patokan = karcis yang telat masuk, tidak dihitung;
//  jam() kotak ini selalu '10:00', jadi jam mulai ditulis apa adanya: 07.00)
coba('N5', function () { kotak(40); W = Object.assign(jam('2027-01-02T07:00:00+07:00'), { jam: '07:00' }); R = susunKunci(2026, D, W); kirim(R.kiriman[0]);
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'jan2', tanggal: '2027-01-02', jam: '09:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 650000 } }]);
  jam('2027-01-02T21:00:00+07:00'); L = lanjutBuku(2026); (L.kiriman || []).forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  var PU = periksaUlangBuku(2026);
  ok('N5 ada penjualan di antara kiriman 1 dan Lanjutkan (hari yang sama): periksa ulang sesudah kunci & arsip SAMA (patokan diambil tepat sebelum kiriman pertama sesi itu)',
    !L.tolak && acara(2026).status === 'terkunci' && !!PU && PU.semuaSama, J([L.tolak, PU && PU.beda.map(function (b) { return b.nama.split(' · ')[0] + ' ' + b.a + ' vs ' + b.b; })])); });

// ---- §8 no. 6 · "Selesaikan" (tidak bisa dibatalkan lagi) hanya sesudah arsip habis DAN periksa ulang sama; beda = ketukan kedua yang menyebut barisnya
coba('N6', function () { kotak(5); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); R.kiriman.forEach(kirim);
  var S0 = susunSelesai(2026, 'cadangan-sesudah.json', W);
  ok('N6 arsip belum habis → selesai DITOLAK (lanjutkan arsip dulu)', !!S0.tolak && /arsip/.test(S0.tolak), J(S0.tolak || 'diterima'));
  arsipkanDokumen(2026, arsipBuku(2026).daftar);
  // nominal satu pembuka piutang berubah (putaran 3 AAL3: pembuka yang HILANG selagi terkunci = fase rusak, bukan selesaikan)
  var pi = cacheMentah('piutang').filter(function (x) { return x.tutupBuku; })[0]; terapkanKeCache([{ koleksi: 'piutangMutasi', data: Object.assign({}, pi, { nominal: pi.nominal + 50000 }) }]);
  var KM = kemajuanBuku(); var S1 = susunSelesai(2026, 'cadangan-sesudah.json', W);
  ok('N6 periksa ulang BEDA (nominal satu pembuka piutang berubah): pita selesaikan menyebut barisnya; selesai DITOLAK dan minta ketukan kedua yang menyebut barisnya',
    !!KM && KM.fase === 'selesaikan' && /Piutang/.test(KM.teks) && !!S1.tolak && !!S1.perluYakin && /Piutang/.test(S1.tolak), J([KM, S1.tolak || 'diterima']));
  var S2 = susunSelesai(2026, 'cadangan-sesudah.json', W, true); if (!S2.tolak) kirim(S2);
  ok('N6 ketukan kedua: selesai; berita acara mencatat periksa ulang yang beda', !S2.tolak && acara(2026).status === 'selesai' && !!acara(2026).periksaUlang && acara(2026).periksaUlang.sama === false && /Piutang/.test(acara(2026).periksaUlang.beda.join()), J(S2.tolak || acara(2026).periksaUlang)); });

// ---- §8 no. 7 · kalimat bila berhenti menyebut tombol yang BENAR-BENAR meneruskan hal itu
function kabarBerhenti() { return typeof kabarBerhentiBuku === 'function' ? kabarBerhentiBuku.apply(null, arguments) : '(kalimat ada di uang.js, tidak bisa diuji)'; }
coba('N7', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W);
  var ka = kabarBerhenti('kunci', 2026, 1, R.kiriman.length, { gagal: true, pesan: 'ditolak server' });
  ok('N7 tutup buku berhenti di kiriman 1 (tidak ada yang masuk, pita lanjut tidak ada): kalimat menyuruh "Kunci tahun" lagi, bukan "Lanjutkan"', kemajuanBuku() === null && /"Kunci tahun/.test(ka) && !/Lanjutkan/.test(ka), ka);
  kirim(R.kiriman[0]); kirim(R.kiriman[1]); B = susunBatal(2026, [], W); var KM = kemajuanBuku(); var kb = kabarBerhenti('batal', 2026, 1, B.kiriman.length, { gagal: true, pesan: 'ditolak server' });
  ok('N7 pembatalan berhenti di kiriman 1 (pita masih fase pembuka — "Lanjutkan" = meneruskan TUTUP BUKU): kalimat menyuruh "Batalkan" lagi', !!KM && KM.fase === 'pembuka' && /"Batalkan" lagi/.test(kb) && !/ketuk "Lanjutkan"/.test(kb), J([KM && KM.fase, kb]));
  var kd = kabarBerhenti('batal', 2026, 1, B.kiriman.length, { antre: true });
  ok('N7 kiriman 1 pembatalan belum diakui server: tunggu antrean dulu, lalu "Lanjutkan" HANYA bila pita menyebut pembatalan, selain itu "Batalkan" lagi', /menunggu server/.test(kd) && /"Batalkan" lagi/.test(kd), kd);
  kirim(B.kiriman[0]); var kc = kabarBerhenti('batal', 2026, 2, B.kiriman.length, { gagal: true, pesan: 'ditolak server' });
  ok('N7 pembatalan berhenti sesudah kiriman 1 masuk (pita fase batal): kalimat menyuruh "Lanjutkan" untuk meneruskan pembatalan', B.kiriman.length >= 2 && (kemajuanBuku() || {}).fase === 'batal' && /ketuk "Lanjutkan" untuk meneruskan pembatalan/i.test(kc), J([B.kiriman.length, kc])); });

// ---- §8 no. 8 · tutup buku dibatalkan 5 Jan, dikunci lagi 8 Jan, dibatalkan lagi 9 Jan → berita acara mencatat tanggal pembatalan KEDUA
coba('N8', function () { kotak(5); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  B = susunBatal(2026, arsipSimulasi(), W); B.kiriman.forEach(kirim); pulihkanArsip(2026, B.pulih); kirim({ dokumen: [B.akhir] }); var t1 = acara(2026).dibatalkanTanggal;
  W = jam('2027-01-08T10:00:00+07:00'); R = susunKunci(2026, D, W); var bersih = !R.tolak && R.acara.dibatalkanTanggal === undefined && R.acara.dibatalkanPada === undefined;
  R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  W = jam('2027-01-09T10:00:00+07:00'); B = susunBatal(2026, arsipSimulasi(), W); B.kiriman.forEach(kirim); pulihkanArsip(2026, B.pulih); kirim({ dokumen: [B.akhir] });
  ok('N8 kunci kedua tidak membawa tanggal pembatalan pertama; pembatalan kedua tercatat 9 Jan (bukan 5 Jan)', t1 === '2027-01-05' && bersih && acara(2026).status === 'dibatalkan' && acara(2026).dibatalkanTanggal === '2027-01-09' && /^2027-01-09/.test(new Date(new Date(acara(2026).dibatalkanPada).getTime() + 7 * 3600000).toISOString()),
    J([t1, R.acara && R.acara.dibatalkanTanggal, acara(2026).dibatalkanTanggal, acara(2026).dibatalkanPada])); });

// ---- §8 no. 9 · tutup buku setengah jalan → daftar periksa Kunci bulan punya butir ⛔ (mengunci Januari 2027 di tengahnya = pembuka, arsip & batal ditolak server)
coba('N9', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); kirim(R.kiriman[0]);
  var KK = { lokal: { antreLokal: { belum: [], ditolak: [] }, antre: [] }, parkir: [], putusanHari: {}, centang: {} };
  var butirTB = function (DP) { return DP.butir.filter(function (b) { return b.id !== 'tundaTutupBuku' && /tutup buku/i.test(b.teks + ' ' + b.ket); }); };
  jam('2027-02-05T10:00:00+07:00'); var DP = kpDaftarPeriksa('2027-01', new Date(__KINI), KK); var tb = butirTB(DP);
  ok('N9 tutup buku 2026 setengah jalan: daftar periksa Kunci bulan Januari 2027 punya butir ⛔ yang belum beres (setengah jalan + siap 2027 A2 tutup buku tahun lalu belum selesai) → kunci bulan ditolak', tb.length === 2 && tb.every(function (b) { return b.blokir && !b.ok; }) && !DP.boleh, J(tb));
  jam('2027-01-05T10:00:00+07:00'); L = lanjutBuku(2026); (L.kiriman || []).forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar); var SL = susunSelesai(2026, 'cadangan-sesudah.json', W); if (!SL.tolak) kirim(SL);
  jam('2027-02-05T10:00:00+07:00'); DP = kpDaftarPeriksa('2027-01', new Date(__KINI), KK); tb = butirTB(DP);
  ok('N9 sesudah tutup buku selesai: kedua butir beres', kemajuanBuku() === null && tb.length === 2 && tb.every(function (b) { return b.ok; }), J([SL.tolak, tb])); });

// ---- putaran 3 AAL1 · HP A sedang "lanjutkan arsip" (daftar dihitung SEKALI, dikirim per 18); sesudah potongan 1 HP B membatalkan sampai tuntas → arsip HP A
//      BERHENTI sebelum potongan berikutnya (status berita acara di cache dibaca ulang), sisa catatan 2026 tidak tersapu ke arsip sesudah "dibatalkan"
var penjagaArsip = function (tahun) { return typeof arsipBerhentiBuku === 'function' ? arsipBerhentiBuku(tahun) : ''; };
// = firebase.js arsipkanBerkas (potongan 18, progres sesudah tiap potongan) + panggilan progres jalankanBuku di uang.js (berhenti bila penjaga berbunyi)
function arsipLayar(tahun, daftar, sela) {
  var h = penjagaArsip(tahun); if (h) return h;
  for (var i = 0; i < daftar.length; i += 18) { arsipkanDokumen(tahun, daftar.slice(i, i + 18)); var sudah = Math.min(i + 18, daftar.length); if (sela) sela(sudah);
    h = (UANG_CEK_TIAP_POTONGAN || sudah < daftar.length) ? penjagaArsip(tahun) : ''; if (h) return h; }
  return '';
}
coba('P3-AAL1', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); var nJual = ambilPenjualanSemua().length; R.kiriman.forEach(kirim);
  var daftarA = arsipBuku(2026).daftar; var awal = typeof arsipBerhentiBuku === 'function' ? arsipBerhentiBuku(2026) : '(penjaga arsip tidak ada)';
  var henti = arsipLayar(2026, daftarA, function (sudah) { if (sudah !== 18) return;
    var B2 = susunBatal(2026, arsipSimulasi().filter(function (a) { return a.tahun === 2026; }), W); B2.kiriman.forEach(kirim); pulihkanArsip(2026, B2.pulih); kirim({ dokumen: [B2.akhir] }); });
  var diArsip = arsipSimulasi().filter(function (a) { return a.tahun === 2026; }).length;
  ok('P3-AAL1 arsip HP A (' + daftarA.length + ' catatan, per 18) berhenti sesudah HP B membatalkan tuntas: kalimat menyebut dibatalkan; penjualan 2026 utuh, arsip 2026 kosong, tidak ada yang setengah',
    awal === '' && /dibatalkan/.test(henti) && acara(2026).status === 'dibatalkan' && ambilPenjualanSemua().length === nJual && diArsip === 0 && kemajuanBuku() === null,
    J([awal, henti, acara(2026).status, ambilPenjualanSemua().length + '/' + nJual, diArsip, kemajuanBuku()])); });
// susulan: potongan 2 HP A sudah TERKIRIM (diperiksa sesudah potongan 1: masih terkunci) dan baru mendarat SESUDAH pembatalan HP B tuntas → HP A, begitu melihat
// pembatalan, mengembalikan potongan yang baru saja ia pindah (dulu: 18 catatan 2026 tertinggal di arsip tanpa pita)
coba('P3-AAL1b', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); var nJual = ambilPenjualanSemua().length; R.kiriman.forEach(kirim);
  var daftarA = arsipBuku(2026).daftar; arsipkanDokumen(2026, daftarA.slice(0, 18)); var h1 = penjagaArsip(2026);
  var B2 = susunBatal(2026, arsipSimulasi().filter(function (a) { return a.tahun === 2026; }), W); B2.kiriman.forEach(kirim); pulihkanArsip(2026, B2.pulih); kirim({ dokumen: [B2.akhir] });
  var potong2 = daftarA.slice(18, 36); arsipkanDokumen(2026, potong2); var h2 = penjagaArsip(2026);
  var balik = typeof arsipBalikBuku === 'function' ? arsipBalikBuku(2026, potong2) : []; if (balik.length) pulihkanArsip(2026, balik);
  var diArsip = arsipSimulasi().filter(function (a) { return a.tahun === 2026; }).length;
  ok('P3-AAL1b potongan yang mendarat sesudah pembatalan tuntas dikembalikan HP A sendiri: penjualan 2026 utuh, arsip 2026 kosong',
    h1 === '' && /dibatalkan/.test(h2) && balik.length === 18 && ambilPenjualanSemua().length === nJual && diArsip === 0 && kemajuanBuku() === null,
    J([h1, h2, balik.length, ambilPenjualanSemua().length + '/' + nJual, diArsip]));
  ok('P3-AAL1b yang SELESAI ditutup perangkat lain tidak pernah dikembalikan (hanya pembatalan)', typeof arsipBalikBuku === 'function' && (function () {
    terapkanKeCache([{ koleksi: 'tutupBukuAcara', data: Object.assign({}, acara(2026), { status: 'selesai' }) }]); var x = arsipBalikBuku(2026, potong2).length;
    terapkanKeCache([{ koleksi: 'tutupBukuAcara', data: Object.assign({}, acara(2026), { status: 'dibatalkan' }) }]); return x === 0; })()); });

// ---- putaran 3 UTBU-1 · tutup buku tuntas 2 Jan 07.00 (periksa ulang sama), nota tunai Januari 10.00, "selesai" 12.00 → hasil periksa ulang yang DIBEKUKAN
//      saat arsip habis dipakai (dulu dihitung ulang terhadap patokan pagi: stok & laci "TIDAK SAMA", tercatat permanen di berita acara)
coba('P3-UTBU1', function () { kotak(40); W = jam('2027-01-02T07:00:00+07:00'); R = susunKunci(2026, D, W); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  // = jalankanBuku (uang.js) sesudah arsip habis
  var PA = typeof susunPeriksaArsip === 'function' ? susunPeriksaArsip(2026, W) : null; if (PA && PA.dokumen) kirim({ dokumen: PA.dokumen });
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'jan2', tanggal: '2027-01-02', jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 650000 } }]);
  var W2 = jam('2027-01-02T12:00:00+07:00'); var hidup = periksaUlangBuku(2026); var KM = kemajuanBuku(); var S1 = susunSelesai(2026, 'cadangan-sesudah.json', W2); if (!S1.tolak) kirim(S1);
  ok('P3-UTBU1 nota Januari sesudah arsip habis (hitung ulang sekarang berbeda): pita tanpa AWAS, "selesai" diterima pada ketukan PERTAMA, berita acara mencatat periksa ulang SAMA (hasil saat arsip habis)',
    !!PA && !!PA.PU && PA.PU.semuaSama && !!hidup && !hidup.semuaSama && !!KM && KM.fase === 'selesaikan' && !/AWAS/.test(KM.teks) && !S1.tolak && acara(2026).status === 'selesai' && !!acara(2026).periksaUlang && acara(2026).periksaUlang.sama === true,
    J([PA && PA.PU && PA.PU.ringkas, hidup && hidup.ringkas, KM && KM.teks, S1.tolak || 'diterima', acara(2026).periksaUlang])); });

// ---- putaran 3 UTBU-2 · tutup buku tuntas 2 Jan 07.00 TANPA hasil yang dibekukan (dihitung ulang), tanpa satu transaksi Januari pun; tutup hari 2 & 3 Jan
//      memajukan titik kas → 4 baris uang pada 2 Jan tidak bisa dihitung mesin. Kalimat & catatan berita acara: "belum bisa dihitung", BUKAN "TIDAK SAMA"
coba('P3-UTBU2', function () { kotak(40); W = jam('2027-01-02T07:00:00+07:00'); R = susunKunci(2026, D, W); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  ['2027-01-02', '2027-01-03'].forEach(function (t) { var tk = { id: 'titikKas', tanggal: t, laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000, diubahPada: t + 'T14:00:00.000Z' };
    terapkanKeCache([{ koleksi: 'pengaturan', data: tk }]); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(tk)); });
  var W4 = jam('2027-01-04T08:00:00+07:00'); var KM = kemajuanBuku(); var S1 = susunSelesai(2026, 'cadangan-sesudah.json', W4); var S2 = susunSelesai(2026, 'cadangan-sesudah.json', W4, true); if (!S2.tolak) kirim(S2);
  var kal = typeof bkKalimatPeriksa === 'function' ? bkKalimatPeriksa(periksaUlangBuku(2026)) : '(kalimat tidak bisa diuji)'; var pu = acara(2026).periksaUlang || {};
  ok('P3-UTBU2 4 baris uang tidak bisa dihitung (titik kas sudah maju): pita, "selesai" & kalimat layar menyebut "belum bisa dihitung" (Uang di laci …), tidak ada "TIDAK SAMA"; berita acara: beda kosong, belum bisa dihitung 4',
    !!KM && KM.fase === 'selesaikan' && /4 baris belum bisa dihitung \(Uang di laci/.test(KM.teks) && !/TIDAK SAMA/.test(KM.teks) && !!S1.tolak && /belum bisa dihitung/.test(S1.tolak) && !/TIDAK SAMA/.test(S1.tolak)
    && /4 baris belum bisa dihitung/.test(kal) && !/TIDAK SAMA/.test(kal) && !S2.tolak && pu.sama === false && Array.isArray(pu.beda) && !pu.beda.length && Array.isArray(pu.belumBisa) && pu.belumBisa.length === 4,
    J([KM && KM.teks, S1.tolak, kal, pu])); });

// ---- putaran 3 AAL2 · tutup buku 2026 tuntas; setahun kemudian tutup buku 2027: ARSIP 2027 putus sesudah potongan pertama, lalu "Lanjutkan" (daftar dihitung
//      ulang dari catatan yang masih ada). Batch PENANDA 2026 diarsipkan paling akhir → sisa pembuka 2026 tetap terlihat & ikut diarsipkan, tidak tertinggal
coba('P3-AAL2', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  var SL = susunSelesai(2026, 'cadangan-sesudah.json', W); if (!SL.tolak) kirim(SL);
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'j2027', tanggal: '2027-06-01', jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 650000 } }]); putusSemua();
  var W2 = jam('2028-01-05T10:00:00+07:00'); var R2 = susunKunci(2027, D, W2); (R2.kiriman || []).forEach(kirim);
  var A0 = arsipBuku(2027).daftar; var n2026 = A0.filter(function (x) { return x.data.tutupBuku && Number(x.data.tahunDari) === 2026; }).length;
  arsipkanDokumen(2027, A0.slice(0, 18)); var KM = kemajuanBuku(); var A1 = arsipBuku(2027).daftar;
  arsipkanDokumen(2027, A1); var tinggal = nPembukaMentah(2026);
  ok('P3-AAL2 arsip 2027 putus sesudah 18 dari ' + A0.length + ' (' + n2026 + ' pembuka 2026): pita masih arsip (sisa ' + (A0.length - 18) + '), Lanjutkan memindah sisanya; tidak ada pembuka 2026 tertinggal di koleksi hidup',
    !R2.tolak && A0.length > 18 && !!KM && KM.fase === 'arsip' && KM.sisa === A0.length - 18 && A1.length === A0.length - 18 && tinggal === 0 && arsipBuku(2027).n === 0,
    J([R2.tolak, A0.length, KM && (KM.fase + ' · sisa ' + KM.sisa), A1.length, tinggal])); });

// ---- putaran 3 AAL3 · kiriman TERAKHIR (penanda) tertahan di antrean HP A; HP B membatalkan sampai tuntas; antrean HP A lalu masuk server → berita acara
//      'terkunci' lagi dengan saldo pembuka tidak lengkap. Pita: fase RUSAK (batalkan), BUKAN "lanjutkan arsip"; pembatalan membereskannya
coba('P3-AAL3', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); var s0 = baris(barisTahun(2026)); var piutang0 = hitungPiutang('2027-01-05').reduce(function (a, x) { return a + x.sisa; }, 0);
  kirim(R.kiriman[0]); kirim(R.kiriman[1]); var tertahan = R.kiriman[2];
  B = susunBatal(2026, [], W); B.kiriman.forEach(kirim); kirim({ dokumen: [B.akhir] }); kirim(tertahan);
  var KM = kemajuanBuku(); var ada = nPembukaMentah(2026);
  ok('P3-AAL3 penanda mendarat sesudah pembatalan tuntas (' + ada + ' dari ' + R.acara.nPembuka + ' saldo pembuka): pita fase rusak menyuruh "batalkan", bukan arsip',
    acara(2026).status === 'terkunci' && ada < R.acara.nPembuka && !!KM && KM.fase === 'rusak' && /batalkan/.test(KM.teks) && !/lanjutkan arsip/.test(KM.teks), J([acara(2026).status, ada, KM]));
  B = susunBatal(2026, arsipSimulasi(), W); if (!B.tolak) { B.kiriman.forEach(kirim); pulihkanArsip(2026, B.pulih); kirim({ dokumen: [B.akhir] }); }
  ok('P3-AAL3 "batalkan" membereskannya: pembuka 0, berita acara dibatalkan, era null, piutang & 12 baris 31 Des seperti sebelum, pita kosong',
    !B.tolak && nPembukaMentah(2026) === 0 && acara(2026).status === 'dibatalkan' && bkEra() === null && hitungPiutang('2027-01-05').reduce(function (a, x) { return a + x.sisa; }, 0) === piutang0 && samaBaris(s0, baris(barisTahun(2026))) && kemajuanBuku() === null,
    J([B.tolak, nPembukaMentah(2026), acara(2026).status, bkEra(), kemajuanBuku()])); });

// ---- putaran 3 AAL4 · Mac B terakhir tersambung sesudah kiriman 1 (cache: 'berjalan'); HP A menuntaskan semuanya. Mac B dibuka TANPA internet / data masih
//      salinan perangkat (Firestore fromCache) → Lanjutkan & Batalkan DITOLAK sampai data server tiba (dulu kirimannya mendarat belakangan: 'selesai' mundur
//      jadi 'terkunci', titik kas Januari ditimpa). firebase.js menyetor tanda fromCache per koleksi ke toko.js (setelDariCache)
var sambungan = function (L) { return typeof bkSambungan === 'function' ? bkSambungan(L) : ''; };
var dariCache = function (k, ya) { if (typeof setelDariCache === 'function') setelDariCache(k, ya); };
coba('P3-AAL4', function () { kotak(40); W = jam('2027-01-05T08:00:00+07:00'); R = susunKunci(2026, D, W); kirim(R.kiriman[0]);
  var KM = kemajuanBuku(); var tanpaInternet = sambungan({ offline: true });
  dariCache('tutupBukuAcara', true); var basiAcara = sambungan({ offline: false }); dariCache('tutupBukuAcara', false);
  dariCache('pengaturan', true); var basiAtur = sambungan({ offline: false }); dariCache('pengaturan', false);
  var segar = typeof bkSambungan === 'function' ? bkSambungan({ offline: false }) : '(penjaga sambungan tidak ada)';
  ok('P3-AAL4 Lanjutkan / Batalkan (pita ' + (KM && KM.fase) + '): tanpa internet DITOLAK; berita acara atau pengaturan masih salinan perangkat DITOLAK; data server segar = boleh',
    !!KM && /internet/.test(tanpaInternet) && /data terbaru/.test(tanpaInternet) && /data terbaru/.test(basiAcara) && /data terbaru/.test(basiAtur) && segar === '', J([tanpaInternet, basiAcara, basiAtur, segar])); });

// ---- putaran 3 AAL5 · kiriman ke-2 pembatalan berisi HAPUS saja dan belum diakui server ({ antre }). Firestore sudah membuang dokumennya dari cache, jadi tanda
//      per dokumen (hasPendingWrites) tidak melihatnya — hapus yang menunggu server dicatat per kiriman (firebase.js tulisBerkas → toko.js setelHapusTertunda)
var hapusTunda = function (id, h) { if (typeof setelHapusTertunda === 'function') setelHapusTertunda(id, h); };
coba('P3-AAL5', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  B = susunBatal(2026, arsipSimulasi(), W); kirim(B.kiriman[0]); var K2 = B.kiriman[1];
  terapkanKeCache(K2.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); hapusTunda('k-uji-hapus', K2.hapus);
  var KM = kemajuanBuku(); var B2 = susunBatal(2026, arsipSimulasi(), W);
  ok('P3-AAL5 hapus kiriman ke-2 pembatalan (' + K2.hapus.length + ' saldo pembuka) masih menunggu server: pita fase tunggu, Lanjutkan pembatalan DITOLAK (bukan dianggap sudah ditarik)',
    K2.hapus.length > 0 && !(K2.dokumen || []).length && !!KM && KM.fase === 'tunggu' && /menunggu server/.test(KM.teks) && !!B2.tolak && /menunggu server/.test(B2.tolak), J([KM, B2.tolak || B2.kiriman.length]));
  hapusTunda('k-uji-hapus', null); KM = kemajuanBuku();
  ok('P3-AAL5 server mengaku hapus itu → pita kembali fase batal (lanjutkan pembatalan)', !!KM && KM.fase === 'batal', J(KM)); });
hapusTunda('k-uji-hapus', null);

// ---- putaran 3 AAL6 · tutup buku yang muat SATU kiriman, kiriman itu belum diakui server ({ antre }). Sesudah server mengaku, pita = "Tahun 2026 terkunci; …"
//      (bukan "… sudah masuk") dan tombol K6 sudah "KUNCI TAHUN 2027" → kalimat menyebut pita yang BENAR dan "Lanjutkan" (arsip)
coba('P3-AAL6', function () { kotak(5); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W);
  var kab = kabarBerhenti('kunci', 2026, 1, R.kiriman.length, { antre: true, pesan: 'server belum mengaku dalam 30 detik' });
  kirim(R.kiriman[0]); var KM = kemajuanBuku();
  ok('P3-AAL6 satu kiriman antre: kalimat menyebut pita "Tahun 2026 terkunci" → "Lanjutkan"; pita sesudah server mengaku memang berbunyi begitu',
    R.kiriman.length === 1 && /pita "Tahun 2026 terkunci/.test(kab) && /ketuk "Lanjutkan"/.test(kab) && !/sudah masuk" muncul/.test(kab) && !!KM && /^Tahun 2026 terkunci/.test(KM.teks) && tahunBuku(new Date(__KINI)).tahun === 2027, J([kab, KM && KM.teks])); });

// ---- putaran 3 AAL7 · mulai 2 Jan (masa tenggang), putus sesudah kiriman 1; Lanjutkan 5 Jan (sisa dipecah ulang); putus lagi sesudah kiriman lanjutan pertama.
//      Satu satuan: pita menghitung SALDO PEMBUKA yang sudah masuk; kalimat & progres Lanjutkan menyebut "kiriman lanjutan i dari n" + jumlah pembuka yang masuk
coba('P3-AAL7', function () { var tambah = []; for (var q = 0; q < 20; q++) tambah.push({ id: 'd' + q, tanggal: '2026-12-' + String(10 + (q % 15)).padStart(2, '0'), jam: '10:00', caraBayar: 'Kredit', jenis: 'karung', merkSumber: 'Angsa', totalKg: 10, beratKarungAcuan: 50, jumlahKarung: 0.2, hargaTotal: 200000, hppTotalSaatJual: 130000, namaPelanggan: 'Pengutang Desember ' + q });
  kotak(25, tambah); W = jam('2027-01-02T10:00:00+07:00'); R = susunKunci(2026, D, W); kirim(R.kiriman[0]); jam('2027-01-05T10:00:00+07:00');
  L = lanjutBuku(2026); var L1 = (L.kiriman || []).map(function (k) { return k.ke + '/' + k.total + (k.lanjutan ? ' lanjutan' : ''); }); kirim(L.kiriman[0]);
  var kab = kabarBerhenti(L.kiriman[1].lanjutan ? 'lanjut' : 'kunci', 2026, L.kiriman[1].ke, L.kiriman[1].total, { gagal: true, pesan: 'ditolak server' }, L.kiriman[1]);
  var KM = kemajuanBuku(); var ada = nPembukaMentah(2026); var L2 = lanjutBuku(2026); var k2 = (L2.kiriman || [])[0] || {};
  ok('P3-AAL7 sesudah pecah ulang: pita = ' + ada + ' dari ' + R.acara.nPembuka + ' saldo pembuka; kalimat "kiriman lanjutan 2 dari 2" + jumlah yang sama; Lanjutkan berikutnya = lanjutan 1 dari 1',
    L1.join() === '1/2 lanjutan,2/2 lanjutan' && !!KM && KM.fase === 'pembuka' && KM.sudah === ada && KM.total === R.acara.nPembuka && KM.teks.indexOf(ada + ' dari ' + R.acara.nPembuka + ' saldo pembuka sudah masuk') >= 0
    && /kiriman lanjutan 2 dari 2/.test(kab) && kab.indexOf(ada + ' dari ' + R.acara.nPembuka + ' saldo pembuka') >= 0 && /[Kk]etuk "Lanjutkan"/.test(kab) && k2.ke === 1 && k2.total === 1 && !!k2.lanjutan,
    J([L1, KM, kab, [k2.ke, k2.total, k2.lanjutan]])); });

// ---- putaran 4 P4-1 · PEMEGANG PERANGKAT (owner 1 Okt: SATU PERANGKAT SAJA). Tutup buku dimulai di HP A → berita acara mencatat pemegang = HP A. Selama
//      'berjalan' / 'terkunci' / 'membatalkan', semua langkah yang MENULIS tutup buku dari Mac B ditolak dengan kalimat yang menyebut HP A; dari HP A jalan.
//      (Dulu kiriman yang tertahan di HP A mendarat sesudah Mac B membatalkan / menyelesaikan / melanjutkan, dan menimpanya — tiga putaran tambal.)
var HPA = { idPerangkat: 'p-hpa', namaPerangkat: 'HP owner contoh', antre: [], menunggu: 0, offline: false };
var MACB = { idPerangkat: 'p-macb', namaPerangkat: 'Mac toko contoh', antre: [], menunggu: 0, offline: false };
var bukanPemegang = function (t, L) { return typeof bkBukanPemegang === 'function' ? bkBukanPemegang(t, L) : ''; };
var KAL_A = /Tutup buku 2026 sedang dikerjakan di HP owner contoh\. Lanjutkan atau batalkan dari perangkat itu\./;
coba('P4-1', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W, HPA);
  var bj = R.kiriman ? R.kiriman[0].dokumen[0].data : null; var tk = R.acara || {};
  ok('P4-1 mulai di HP A: berita acara berjalan & terkunci mencatat pemegang = { id, nama } HP A',
    !R.tolak && !!bj && bj.status === 'berjalan' && !!bj.pemegang && bj.pemegang.id === 'p-hpa' && bj.pemegang.nama === 'HP owner contoh' && !!tk.pemegang && tk.pemegang.id === 'p-hpa', J(R.tolak || [bj && bj.pemegang, tk.pemegang]));
  kirim(R.kiriman[0]);
  var lB = lanjutBuku(2026, MACB), bB = susunBatal(2026, [], W, MACB), l0 = lanjutBuku(2026), lA = lanjutBuku(2026, HPA);
  ok('P4-1 berjalan: Lanjutkan & Batalkan dari Mac B DITOLAK dengan kalimat yang menyebut HP A; tanpa identitas perangkat juga ditolak; dari HP A jalan',
    KAL_A.test(lB.tolak || '') && KAL_A.test(bB.tolak || '') && KAL_A.test(l0.tolak || '') && !lA.tolak && !!lA.kiriman && lA.kiriman.length === 2, J([lB.tolak, bB.tolak, l0.tolak, lA.tolak]));
  (lA.kiriman || []).forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar.slice(0, 18));
  var hB = arsipBerhentiBuku(2026, MACB), hA = arsipBerhentiBuku(2026, HPA), bB2 = susunBatal(2026, [], W, MACB);
  ok('P4-1 terkunci, arsip setengah: lanjut arsip (penjaga arsip) & Batalkan dari Mac B ditolak; dari HP A boleh',
    acara(2026).status === 'terkunci' && KAL_A.test(bukanPemegang(2026, MACB)) && KAL_A.test(hB) && hA === '' && KAL_A.test(bB2.tolak || ''), J([acara(2026).status, hB, hA, bB2.tolak]));
  arsipkanDokumen(2026, arsipBuku(2026).daftar);
  var pB = susunPeriksaArsip(2026, W, MACB), sB = susunSelesai(2026, 'cad.json', W, true, MACB), pA = susunPeriksaArsip(2026, W, HPA);
  ok('P4-1 arsip habis: periksa ulang (hasil beku) & selesai dari Mac B ditolak (tidak ada tulisan); dari HP A jalan', !pB.dokumen && KAL_A.test(sB.tolak || '') && !!pA.dokumen, J([!!pB.dokumen, sB.tolak, !!pA.dokumen]));
  if (pA.dokumen) kirim({ dokumen: pA.dokumen }); var sA = susunSelesai(2026, 'cad.json', W, false, HPA); if (!sA.tolak) kirim(sA);
  ok('P4-1 HP A menyelesaikan; sesudah selesai tidak ada yang dijaga lagi', !sA.tolak && acara(2026).status === 'selesai' && bukanPemegang(2026, MACB) === '', J(sA.tolak)); });
coba('P4-1b', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W, HPA); kirim(R.kiriman[0]);
  B = susunBatal(2026, [], W, HPA); (B.kiriman || []).forEach(kirim); if (B.akhir) kirim({ dokumen: [B.akhir] });
  var R2 = susunKunci(2026, D, jam('2027-01-06T10:00:00+07:00'), MACB); if (R2.kiriman) kirim(R2.kiriman[0]); var a2 = acara(2026) || {};
  ok('P4-1b dibatalkan dari HP A, dimulai lagi di Mac B: pemegang = Mac B (pemegang lama tidak terbawa); HP A sekarang ditolak',
    !R2.tolak && a2.status === 'berjalan' && !!a2.pemegang && a2.pemegang.id === 'p-macb' && /sedang dikerjakan di Mac toko contoh/.test(lanjutBuku(2026, HPA).tolak || '') && !lanjutBuku(2026, MACB).tolak, J([R2.tolak, a2.status, a2.pemegang, lanjutBuku(2026, HPA).tolak]));
  // Mac B membatalkan percobaannya; percobaan berikut disusun TANPA identitas perangkat (uji / latihan lama) → pemegang Mac B tidak boleh terbawa
  B = susunBatal(2026, [], W, MACB); (B.kiriman || []).forEach(kirim); if (B.akhir) kirim({ dokumen: [B.akhir] });
  R = susunKunci(2026, D, jam('2027-01-07T10:00:00+07:00')); if (R.kiriman) kirim(R.kiriman[0]); var a3 = acara(2026) || {};
  ok('P4-1b berita acara TANPA pemegang (uji / latihan lama, pemegang percobaan lama tidak terbawa): boleh dari perangkat mana pun',
    !R.tolak && a3.status === 'berjalan' && !a3.pemegang && !lanjutBuku(2026, MACB).tolak && bukanPemegang(2026, HPA) === '', J([R.tolak, a3.status, a3.pemegang])); });

// ---- putaran 4 P4-2 · AMBIL ALIH: HP A (pemegang) rusak / hilang / datanya terhapus di tengah tutup buku. Mac B boleh mengambil alih HANYA bila: tersambung & data
//      tutup buku dari server, antrean Mac B kosong, berita acara tidak berubah ≥ 60 menit, HP A tidak berdenyut 15 menit terakhir — dua ketukan, kalimat jujur
var ambilAlih = function (t, L, w, y) { return typeof susunAmbilAlih === 'function' ? susunAmbilAlih(t, L, w, y) : { tolak: '(ambil alih tidak ada)' }; };
// "server" yang mencap jam ubah tiap dokumen (= beriAtribusiAkun di firebase.js: diubahPada)
function kirimJam(k) { return kirim({ dokumen: (k.dokumen || []).map(function (x) { return { koleksi: x.koleksi, data: Object.assign({}, x.data, { diubahPada: new Date(__KINI).toISOString() }) }; }), hapus: k.hapus }); }
function denyut(id, iso) { terapkanKeCache([{ koleksi: 'perangkatStatus', data: { id: id, nama: '', aplikasi: 'baru', pada: new Date(iso).toISOString() } }]); }
coba('P4-2', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W, HPA); kirimJam(R.kiriman[0]); denyut('p-hpa', '2027-01-05T10:05:00+07:00');
  var t30 = ambilAlih(2026, MACB, jam('2027-01-05T10:30:00+07:00'), true);
  denyut('p-hpa', '2027-01-05T11:00:00+07:00'); var t70 = ambilAlih(2026, MACB, jam('2027-01-05T11:10:00+07:00'), true);
  var W2 = jam('2027-01-05T11:30:00+07:00');
  var antre = ambilAlih(2026, Object.assign({}, MACB, { antre: [{ id: 'k-1' }] }), W2, true), mati = ambilAlih(2026, Object.assign({}, MACB, { offline: true }), W2, true);
  dariCache('tutupBukuAcara', true); var basi = ambilAlih(2026, MACB, W2, true); dariCache('tutupBukuAcara', false);
  dariCache('perangkatStatus', true); var basiD = ambilAlih(2026, MACB, W2, true); dariCache('perangkatStatus', false);
  var diri = ambilAlih(2026, HPA, W2, true);
  ok('P4-2 ditolak: berita acara baru berubah 30 menit · HP A berdenyut 10 menit lalu · antrean Mac B belum kosong · tanpa internet · data tutup buku / denyut masih salinan perangkat · pemegangnya sendiri',
    /60 menit/.test(t30.tolak || '') && /berdenyut 10 menit/.test(t70.tolak || '') && /belum diakui server/.test(antre.tolak || '') && /internet/.test(mati.tolak || '') && /data terbaru/.test(basi.tolak || '') && /denyut/.test(basiD.tolak || '') && !!diri.tolak && !diri.dokumen
    && ![t30, t70, antre, mati, basi, basiD, diri].some(function (x) { return x.dokumen; }), J([t30.tolak, t70.tolak, antre.tolak, mati.tolak, basi.tolak, basiD.tolak, diri.tolak]));
  var y1 = ambilAlih(2026, MACB, W2, false);
  ok('P4-2 semua syarat terpenuhi (berita acara diam 90 menit, HP A terakhir berdenyut 30 menit lalu): ketukan PERTAMA = kalimat peringatan jujur, belum menulis apa pun',
    !!y1.perluYakin && !y1.dokumen && /HP owner contoh/.test(y1.tolak || '') && /kiriman yang belum terkirim/.test(y1.tolak || '') && /masuk belakangan/.test(y1.tolak || '') && /HP lama mati/.test(y1.tolak || ''), J(y1));
  var y2 = ambilAlih(2026, MACB, W2, true); if (y2.dokumen) kirimJam(y2); var a = acara(2026) || {};
  ok('P4-2 ketukan kedua: berita acara yang sama (status & rencana tetap) dengan pemegang Mac B + pemegangLama HP A + jam ambil alih',
    !y2.tolak && !!y2.dokumen && a.status === 'berjalan' && !!a.rencana && !!a.pemegang && a.pemegang.id === 'p-macb' && !!a.pemegangLama && a.pemegangLama.id === 'p-hpa' && !!a.diambilAlihPada, J([y2.tolak, a.status, a.pemegang, a.pemegangLama, a.diambilAlihPada]));
  var lA = lanjutBuku(2026, HPA), kembali = ambilAlih(2026, HPA, jam('2027-01-05T11:35:00+07:00'), true), lB = lanjutBuku(2026, MACB);
  ok('P4-2 sesudahnya HP A (hidup lagi) ditolak seperti perangkat lain dan tidak bisa langsung mengambil alih kembali; Mac B melanjutkan sampai terkunci',
    /sedang dikerjakan di Mac toko contoh/.test(lA.tolak || '') && !!kembali.tolak && !kembali.dokumen && !lB.tolak && (function () { (lB.kiriman || []).forEach(kirimJam); return acara(2026).status === 'terkunci' && acara(2026).pemegang.id === 'p-macb'; })(), J([lA.tolak, kembali.tolak, lB.tolak]));
  B = susunBatal(2026, arsipSimulasi(), W2, MACB); (B.kiriman || []).forEach(kirimJam); if (B.akhir) { pulihkanArsip(2026, B.pulih); kirimJam({ dokumen: [B.akhir] }); }
  var R3 = susunKunci(2026, D, jam('2027-01-06T10:00:00+07:00'), HPA); var a3 = R3.acara || {};
  ok('P4-2 dibatalkan Mac B, dimulai lagi di HP A: pemegang HP A, tanpa pemegangLama / jam ambil alih percobaan lama', !B.tolak && !R3.tolak && !!a3.pemegang && a3.pemegang.id === 'p-hpa' && !a3.pemegangLama && !a3.diambilAlihPada,
    J([B.tolak, R3.tolak, a3.pemegang, a3.pemegangLama, a3.diambilAlihPada])); });

// ---- putaran 4 BP4R-2 · HP A memulai lalu membatalkan tuntas; sesudah itu kiriman saldo pembuka HP A yang tertahan mendarat ('dibatalkan' + sisa pembuka).
//      "Lanjutkan pembatalan" dari 'dibatalkan' tidak dijaga pemegang (boleh dari perangkat mana pun) → perangkat yang memulainya harus jadi pemegang 'membatalkan'.
//      Dulu pemegang HP A ikut tersalin → Mac B diterima di kiriman 1 lalu ditolak dirinya sendiri di kiriman 2 ("sedang dikerjakan di HP A").
coba('P4-7', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W, HPA); kirim(R.kiriman[0]);
  B = susunBatal(2026, [], W, HPA); (B.kiriman || []).forEach(kirim); if (B.akhir) kirim({ dokumen: [B.akhir] });
  kirim(R.kiriman[1]); var a0 = acara(2026) || {};
  var BB = susunBatal(2026, [], jam('2027-01-05T12:00:00+07:00'), MACB); var b1 = BB.kiriman ? BB.kiriman[0].dokumen[0].data : {}; if (BB.kiriman) kirim(BB.kiriman[0]);
  ok('P4-7 sisa saldo pembuka mendarat sesudah dibatalkan → pembatalan lanjutan dari Mac B: pemegang "membatalkan" = Mac B, Mac B tidak ditolak dirinya sendiri di kiriman berikutnya',
    a0.status === 'dibatalkan' && !BB.tolak && b1.status === 'membatalkan' && !!b1.pemegang && b1.pemegang.id === 'p-macb' && bukanPemegang(2026, MACB) === '' && KAL_A.test(bukanPemegang(2026, HPA).replace('Mac toko contoh', 'HP owner contoh')),
    J([a0.status, BB.tolak, b1.status, b1.pemegang, bukanPemegang(2026, MACB)])); });

// ---- putaran 4 P4-3 · arsip HP A: potongan TERAKHIR sudah terkirim; sebelum ia mendarat, tutup buku dibatalkan tuntas dari tab lain di HP A (pemegang yang sama).
//      Potongan itu lalu mendarat. Callback progres uang.js harus membaca status sesudah potongan terakhir juga → potongan itu dikembalikan HP A sendiri.
//      Dulu `sudah < total ? … : ''` → tidak diperiksa → catatan 2026 potongan terakhir tertinggal di arsip sesudah "dibatalkan", tanpa pita.
// = firebase.js arsipkanBerkas (potongan 18, progres sesudah commit) + callback progres jalankanBuku di uang.js (bentuknya dibaca dari berkas: UANG_CEK_TIAP_POTONGAN)
function arsipLayarP4(tahun, daftar, L, sebelumPotong) {
  var henti = arsipBerhentiBuku(tahun, L), tadi = 0, potongTadi = [], balik = [];
  try { if (!henti) for (var i = 0; i < daftar.length; i += 18) { if (sebelumPotong) sebelumPotong(i / 18 + 1); arsipkanDokumen(tahun, daftar.slice(i, i + 18)); var sudah = Math.min(i + 18, daftar.length);
      potongTadi = daftar.slice(tadi, sudah); tadi = sudah; henti = (UANG_CEK_TIAP_POTONGAN || sudah < daftar.length) ? arsipBerhentiBuku(tahun, L) : ''; if (henti) throw new Error(henti); } }
  catch (e) { balik = henti ? arsipBalikBuku(tahun, potongTadi) : []; if (balik.length) pulihkanArsip(tahun, balik); }
  return { henti: henti || '', dikembalikan: balik.length };
}
coba('P4-3', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W, HPA); var nJual = ambilPenjualanSemua().length; R.kiriman.forEach(kirim);
  var daftarA = arsipBuku(2026).daftar; var nPotong = Math.ceil(daftarA.length / 18); var nAkhir = daftarA.length - (nPotong - 1) * 18;
  var H = arsipLayarP4(2026, daftarA, HPA, function (ke) { if (ke !== nPotong) return;
    var B2 = susunBatal(2026, arsipSimulasi().filter(function (a) { return a.tahun === 2026; }).map(function (a) { return { koleksi: a.koleksi, idAsli: a.idAsli, dok: a.dok }; }), W, HPA);
    (B2.kiriman || []).forEach(kirim); if (B2.akhir) { pulihkanArsip(2026, B2.pulih); kirim({ dokumen: [B2.akhir] }); } });
  var diArsip = arsipSimulasi().filter(function (a) { return a.tahun === 2026; }).length;
  ok('P4-3 potongan terakhir (' + nAkhir + ' dari ' + daftarA.length + ' catatan) mendarat sesudah pembatalan tuntas: HP A membaca status sesudahnya, berhenti, mengembalikannya — penjualan 2026 utuh, arsip 2026 kosong',
    nPotong >= 2 && /dibatalkan/.test(H.henti) && H.dikembalikan === nAkhir && acara(2026).status === 'dibatalkan' && ambilPenjualanSemua().length === nJual && diArsip === 0 && kemajuanBuku() === null,
    J([nPotong, H, acara(2026).status, ambilPenjualanSemua().length + '/' + nJual, diArsip, kemajuanBuku()])); });

// ---- putaran 4 P4-4 (TP3-T1/LP3-Y1): hasil beku periksa ulang disusun HP A sesudah arsip habis, lalu TERTAHAN (sinyal putus). Sementara itu tab lain di HP A
//      (pemegang yang sama) membatalkan sampai tuntas / menyelesaikan. Tulisan itu lalu mendarat: dulu berita acara UTUH berstatus 'terkunci' → 'dibatalkan' /
//      'selesai' mundur jadi 'terkunci', pita menyuruh "lanjutkan arsip" atas catatan yang sudah kembali (penjualan 2026 tersapu ke arsip).
function bacaArsip26() { return arsipSimulasi().filter(function (a) { return a.tahun === 2026; }).map(function (a) { return { koleksi: a.koleksi, idAsli: a.idAsli, dok: a.dok }; }); }
coba('P4-4', function () { kotak(40); var nJual = ambilPenjualanSemua().length; W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W, HPA); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  var PA = susunPeriksaArsip(2026, W, HPA); var bentuk = (PA.dokumen || []).map(function (x) { return x.koleksi + (x.data.status !== undefined ? ':status' : ''); });
  var B2 = susunBatal(2026, bacaArsip26(), W, HPA); (B2.kiriman || []).forEach(kirim); if (B2.akhir) { pulihkanArsip(2026, B2.pulih); kirim({ dokumen: [B2.akhir] }); }
  if (PA.dokumen) kirim({ dokumen: PA.dokumen });
  ok('P4-4 hasil beku = satu dokumen pengaturan tanpa kolom status; mendarat SESUDAH pembatalan tuntas → berita acara tetap dibatalkan, pita kosong, penjualan 2026 utuh',
    bentuk.join() === 'pengaturan' && acara(2026).status === 'dibatalkan' && kemajuanBuku() === null && ambilPenjualanSemua().length === nJual, J([bentuk, acara(2026).status, kemajuanBuku(), ambilPenjualanSemua().length + '/' + nJual]));
  kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W, HPA); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  PA = susunPeriksaArsip(2026, W, HPA); var SL = susunSelesai(2026, 'cad2.json', W, false, HPA); if (!SL.tolak) kirim(SL); if (PA.dokumen) kirim({ dokumen: PA.dokumen });
  ok('P4-4 mendarat SESUDAH selesai → berita acara tetap selesai (tidak mundur jadi terkunci yang bisa dibatalkan lagi)', !SL.tolak && acara(2026).status === 'selesai' && !!acara(2026).selesaiPada && kemajuanBuku() === null,
    J([SL.tolak, acara(2026).status, kemajuanBuku()])); });
// LP3-Z1: percobaan 1 dibekukan TIDAK SAMA (nota 5 Jan masuk sebelum arsip habis), lalu dibatalkan; percobaan 2 (8 Jan) belum membekukan hasilnya sendiri
//      (tertahan / tab tertutup) → "selesai" & pita TIDAK memakai hasil percobaan 1 (dulu kolomnya ikut terbawa di berita acara percobaan 2)
coba('P4-4 Z1', function () { kotak(40); var W1 = jam('2027-01-05T07:00:00+07:00'); var R1 = susunKunci(2026, D, W1, HPA); R1.kiriman.forEach(kirim);
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'jan5', tanggal: '2027-01-05', jam: '11:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 650000 } }]);
  arsipkanDokumen(2026, arsipBuku(2026).daftar); var PA1 = susunPeriksaArsip(2026, W1, HPA); if (PA1.dokumen) kirim({ dokumen: PA1.dokumen }); var beku1 = PA1.PU ? bkKalimatPeriksa(PA1.PU) : '';
  var B1 = susunBatal(2026, bacaArsip26(), W1, HPA); (B1.kiriman || []).forEach(kirim); if (B1.akhir) { pulihkanArsip(2026, B1.pulih); kirim({ dokumen: [B1.akhir] }); }
  var W2 = jam('2027-01-08T07:00:00+07:00'); var R2 = susunKunci(2026, D, W2, HPA); (R2.kiriman || []).forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar);
  var KM = kemajuanBuku(); var S1 = susunSelesai(2026, 'cad2.json', W2, false, HPA);
  ok('P4-4 Z1 hasil beku percobaan 1 (TIDAK SAMA) tidak dipakai percobaan 2: pita selesaikan tanpa AWAS, "selesai" diterima pada ketukan pertama',
    /TIDAK SAMA/.test(beku1) && !R2.tolak && !!KM && KM.fase === 'selesaikan' && !/AWAS/.test(KM.teks) && !S1.tolak, J([beku1, R2.tolak, KM && KM.teks, S1.tolak || 'diterima']));
  var PA2 = susunPeriksaArsip(2026, W2, HPA); if (PA2.dokumen) kirim({ dokumen: PA2.dokumen }); var dok = dokDiCache('pengaturan', 'periksaArsip2026') || {};
  ok('P4-4 Z1 hasil beku percobaan 2 menggantikannya dan bertanda percobaan 2 (dipakai "selesai")', !!PA2.dokumen && !!dok.percobaan && dok.percobaan === String(acara(2026).paraf.pada) && dok.percobaan !== String(R1.acara.paraf.pada),
    J([!!PA2.dokumen, dok.percobaan])); });

// ---- putaran 4 P4-5 (TP3-T4/LP3-C2): arsip putus 5 Jan, tutup hari 5 & 6 Jan memajukan titik kas, Lanjutkan 7 Jan. Lembar K6 sesudah kunci memakai hasil periksa
//      ulang (sesudahLive): baris uang yang sisi MESIN-nya tidak bisa dihitung = '?' (belum bisa dihitung), bukan '≠'; kalimatnya = kalimat pita. Dulu lembar berkata
//      "ADA 4 BARIS YANG TIDAK SAMA" + '≠' sementara kabar & pita berkata "4 baris belum bisa dihitung".
coba('P4-5', function () { kotak(40); W = jam('2027-01-05T10:00:00+07:00'); R = susunKunci(2026, D, W, HPA); R.kiriman.forEach(kirim); arsipkanDokumen(2026, arsipBuku(2026).daftar.slice(0, 18));
  ['2027-01-05', '2027-01-06'].forEach(function (t) { var tk = { id: 'titikKas', tanggal: t, laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000, diubahPada: t + 'T14:00:00.000Z' };
    terapkanKeCache([{ koleksi: 'pengaturan', data: tk }]); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(tk)); });
  var W7 = jam('2027-01-07T09:00:00+07:00'); arsipkanDokumen(2026, arsipBuku(2026).daftar); var PU = susunPeriksaArsip(2026, W7, HPA).PU || { baris: [] };
  var kas = PU.baris.filter(function (b) { return ['laci', 'brankas', 'rekening', 'amplop'].indexOf(b.id) >= 0; }), lain = PU.baris.filter(function (b) { return kas.indexOf(b) < 0; }); var kal = bkKalimatPeriksa(PU);
  ok('P4-5 4 baris uang yang sisi mesinnya tidak bisa dihitung bertanda "?" (bukan "≠"), baris lain "✓"; kalimat yang sama dengan pita: "4 baris belum bisa dihitung", tanpa TIDAK SAMA',
    kas.length === 4 && kas.every(function (b) { return b.b === null && b.tanda === '?'; }) && lain.length === 10 && lain.every(function (b) { return b.tanda === '✓'; }) && /4 baris belum bisa dihitung/.test(kal) && !/TIDAK SAMA/.test(kal),
    J([PU.baris.map(function (b) { return b.id + ' ' + b.tanda; }), kal])); });

// ---- TRV6-EKOR-1 (tinjauan rules v6) · EKOR PEMBATALAN. HP A (pemegang) membatalkan dari 'terkunci'; semua kiriman tarik masuk; HP A BEKU di tengah ekor
//      (pengembalian arsip → baca arsip ulang → kembalikan sisanya → 'dibatalkan'); perangkat lain bekerja; HP A hidup lagi. Dulu penjaga pemegang hanya per
//      kiriman tarik → HP A mengembalikan sisa arsip + SELURUH arsip tahun itu (termasuk arsip percobaan baru) ke buku hidup: 'selesai' + angka DOBEL tanpa pita.
//      Yang dijalankan = fungsi jalankanBatal APA ADANYA dari uang.js (buatBatalUang, dibaca dari berkasnya oleh Python) dengan pengganti: tulisDokumen = server
//      yang mencap jam ubah + model kecil v6 untuk berita acara; pulihkanArsip = firebase.js pulihkanBerkas (potongan 18, progres sesudah tiap potongan mendarat);
//      titik "beku" = kait di antara langkah. Perangkat lain memakai lapisan logika di "server" yang sama (cache kotak pasir).
var EK = null;
// model kecil rules v6 (bukan model lengkap — itu periksa_rules.py): percobaan LAIN hanya di atas 'dibatalkan' dengan jam mulai lebih baru; 'selesai' tidak mundur
function v6Tolak(baru) { var lama = acara(Number(baru.tahun)); if (!lama) return false; var pl = String((lama.paraf || {}).pada || ''), pb = String((baru.paraf || {}).pada || '');
  if (pl === pb) return lama.status === 'selesai' && baru.status !== 'selesai'; return !(lama.status === 'dibatalkan' && pb > pl); }
function kaitEk(nama) { var f = EK.kait[nama]; if (!f) return; delete EK.kait[nama]; f(); if (nama === EK.beku) { EK.jepret = jepretEk(); EK.bangun = true; } }
function jepretEk() { var B = barisBuku('2027-01-05', '2027-01-05');
  return J({ jual: ambilPenjualanSemua().length, arsip: arsipSimulasi().filter(function (a) { return a.tahun === 2026; }).length, pembuka: nPembukaMentah(2026), baris: baris(B) }); }
function pulihPotongEk(tahun, potong) { terapkanKeCache(potong.map(function (x) { return { koleksi: x.koleksi, data: x.dok }; }));
  _arsip = _arsip.filter(function (a) { return !(a.tahun === tahun && potong.some(function (x) { return x.koleksi === a.koleksi && String(x.idAsli) === String(a.idAsli); })); }); }
// BK = namespace tutup-buku-logika.js: BK.<nama> dicari di lingkup bundel jsc (eval NAMA fungsi yang dipakai uang.js — kode uji, tidak ada masukan luar)
var ALAT_EK = { set: function (p) { Object.assign(EK.S, p); }, lokal: function () { return EK.L; }, waktu: function () { return EK.W; }, setelTitik: function () {}, LANGKAH_KOSONG: function () { return {}; },
  BK: new Proxy({}, { get: function (t, k) { return typeof k === 'string' && /^[A-Za-z_]\w*$/.test(k) ? eval(k) : undefined; } }),
  tulisDokumen: async function (daftar, hapus) { var ba = (daftar || []).filter(function (x) { return x.koleksi === 'tutupBukuAcara'; }); if (EK.bangun) EK.acaraSesudah += ba.length;
    if (ba.some(function (x) { return v6Tolak(x.data); })) return { gagal: true, pesan: 'permission-denied (model v6)' };
    kirimJam({ dokumen: daftar || [], hapus: hapus || [] }); if (!ba.some(function (x) { return x.data.status === 'dibatalkan'; }) && nPembukaMentah(2026) === 0) kaitEk('kirimanAkhir'); return { ok: true }; },
  pulihkanArsip: async function (tahun, daftar, progres) { EK.fase += 1; var fase = EK.fase;
    for (var i = 0; i < daftar.length; i += 18) { kaitEk('pulih:' + fase + ':' + (i / 18 + 1)); var potong = daftar.slice(i, i + 18); pulihPotongEk(tahun, potong);
      EK.potong.push((EK.bangun ? 'sesudah ' : '') + fase + ':' + (i / 18 + 1) + ':' + potong.length); if (progres) progres(Math.min(i + 18, daftar.length), daftar.length); }
    kaitEk('sesudahPulih:' + fase); return { ok: true, n: daftar.length }; },
  bacaArsipTahun: async function (tahun) { EK.baca += 1; kaitEk('baca:' + EK.baca); if (EK.bangun) EK.bacaSesudah += 1; return bacaArsipTahun(tahun); },
  arsipkanDokumen: async function (tahun, daftar, progres) { EK.arsipUlang.push(daftar.length); return arsipkanDokumen(tahun, daftar, progres); } };
function batalHPA(kait, beku) {
  EK = { S: {}, L: HPA, W: jam('2027-01-05T10:00:00+07:00'), kait: kait || {}, beku: beku || '', bangun: false, jepret: '', fase: 0, baca: 0, bacaSesudah: 0, acaraSesudah: 0, potong: [], arsipUlang: [], hasil: undefined };
  buatBatalUang(ALAT_EK)(2026).then(function (x) { EK.hasil = x; }, function (e) { EK.hasil = 'JATUH: ' + (e && e.message ? e.message : e); }); drainMicrotasks(); return EK;
}
// HP A mengunci 2026 (pemegang), arsip habis, lalu mengetuk "batalkan" → jalankanBatal (dijalankan batalHPA)
function siapEk() { kotak(40); var W0 = jam('2027-01-05T10:00:00+07:00'); var s0 = baris(barisTahun(2026)), n0 = ambilPenjualanSemua().length; var R0 = susunKunci(2026, D, W0, HPA); (R0.kiriman || []).forEach(kirimJam);
  arsipkanDokumen(2026, arsipBuku(2026).daftar); return { s0: s0, nJual: n0, P0: R0.acara ? String(R0.acara.paraf.pada) : '', tolak: R0.tolak || '', status: (acara(2026) || {}).status, arsip: arsipSimulasi().filter(function (a) { return a.tahun === 2026; }).length }; }
// Mac B (≥ 60 menit kemudian): ambil alih → tuntaskan pembatalan → mulai lagi (percobaan baru) → arsip → selesai
function macAlih() { var y = susunAmbilAlih(2026, MACB, jam('2027-01-05T12:00:00+07:00'), true); if (y.dokumen) kirimJam(y); EK.alih = y.tolak || 'ok'; }
function macBatal() { macAlih(); var B2 = susunBatal(2026, bacaArsip26(), jam('2027-01-05T12:05:00+07:00'), MACB); (B2.kiriman || []).forEach(kirimJam); if (B2.akhir) { pulihkanArsip(2026, B2.pulih); kirimJam({ dokumen: [B2.akhir] }); } EK.batalB = B2.tolak || 'ok'; }
function macMulai() { macBatal(); var W3 = jam('2027-01-05T12:10:00+07:00'); var R2 = susunKunci(2026, D, W3, MACB); EK.R2 = R2; EK.P1 = R2.acara ? String(R2.acara.paraf.pada) : ''; return W3; }
function macSelesai() { var W3 = macMulai(); (EK.R2.kiriman || []).forEach(kirimJam); arsipkanDokumen(2026, arsipBuku(2026).daftar); var PA = susunPeriksaArsip(2026, W3, MACB); if (PA.dokumen) kirimJam({ dokumen: PA.dokumen });
  var SL = susunSelesai(2026, 'cad2.json', W3, true, MACB); if (!SL.tolak) kirimJam(SL); EK.selesaiB = (EK.R2.tolak || '') + (SL.tolak || ''); }
var KAL_EKOR = /^Pembatalan tutup buku 2026 dihentikan: tutup bukunya sudah diubah dari (perangkat lain|jendela lain di perangkat ini) \(/;
// (a) + tiap titik pemeriksaan: HP A beku di titik itu; Mac B ambil alih, batal tuntas, mulai lagi, arsip, selesai; HP A hidup lagi → berhenti, tidak mengembalikan
//     arsip percobaan baru, tidak menulis berita acara; angka = sebelum HP A hidup lagi; berita acara tetap 'selesai' percobaan baru
function cekSelesaiEk(nama, ket, x, syarat) { var a = acara(2026) || {};
  ok('TRV6-EKOR ' + nama + ' · ' + ket, x.alih === 'ok' && x.batalB === 'ok' && x.selesaiB === '' && x.bangun && x.hasil === false && KAL_EKOR.test(x.S.kabar || '') && /sudah ditutup lagi sampai selesai/.test(x.S.kabar || '') && !!x.S.kabarAwas
    && x.acaraSesudah === 0 && jepretEk() === x.jepret && a.status === 'selesai' && String(a.paraf.pada) === x.P1 && x.P1 !== String((x.siap || {}).P0) && kemajuanBuku() === null && syarat,
    J([x.alih, x.batalB, x.selesaiB, x.hasil, x.S.kabar, x.acaraSesudah, x.potong.filter(function (p) { return /^sesudah/.test(p); }), x.bacaSesudah, x.arsipUlang, jepretEk() === x.jepret ? 'angka sama' : 'ANGKA BEDA: ' + jepretEk() + ' vs ' + x.jepret, a.status])); }
var sesudahEk = function (x) { return x.potong.filter(function (p) { return /^sesudah/.test(p); }); };
coba('TRV6-EKOR a', function () { var S0 = siapEk(); var x = batalHPA({ 'pulih:1:2': macSelesai }, 'pulih:1:2'); x.siap = S0;
  cekSelesaiEk('a', 'HP A beku sesudah potongan pengembalian 1 (' + S0.arsip + ' catatan arsip); potongan 2 mendarat sesudah Mac B menyelesaikan percobaan baru → HP A berhenti di potongan itu, mengarsipkannya lagi (18), tidak membaca / mengembalikan arsip percobaan baru',
    x, S0.tolak === '' && S0.arsip > 36 && J(sesudahEk(x)) === J(['sesudah 1:2:18']) && J(x.arsipUlang) === J([18]) && x.bacaSesudah === 0); });
coba('TRV6-EKOR titik 1', function () { var S0 = siapEk(); var x = batalHPA({ kirimanAkhir: macSelesai }, 'kirimanAkhir'); x.siap = S0;
  cekSelesaiEk('titik 1', 'beku sesudah kiriman tarik terakhir, SEBELUM pengembalian pertama → tidak satu potongan pun dikembalikan', x, sesudahEk(x).length === 0 && x.arsipUlang.length === 0); });
coba('TRV6-EKOR titik 2', function () { var S0 = siapEk(); var x = batalHPA({ 'sesudahPulih:1': macSelesai }, 'sesudahPulih:1'); x.siap = S0;
  cekSelesaiEk('titik 2', 'beku sesudah pengembalian pertama tuntas, SEBELUM arsip dibaca ulang → arsip percobaan baru tidak dibaca; potongan yang sah kembali tidak diarsipkan lagi', x, x.bacaSesudah === 0 && sesudahEk(x).length === 0 && x.arsipUlang.length === 0); });
coba('TRV6-EKOR titik 3', function () { var S0 = siapEk(); var x = batalHPA({ 'baca:2': macSelesai }, 'baca:2'); x.siap = S0;
  cekSelesaiEk('titik 3', 'beku saat arsip dibaca ulang (yang terbaca = SELURUH arsip percobaan baru), SEBELUM pengembalian kedua → tidak ada yang dikembalikan', x, sesudahEk(x).length === 0 && x.fase === 1 && x.arsipUlang.length === 0); });
coba('TRV6-EKOR titik 4', function () { var S0 = siapEk(); var telat = null;
  // satu potongan arsip yang mendarat telat (P3-AAL1 susulan) → arsip yang dibaca ulang berisi satu catatan → pengembalian kedua jalan; beku sesudahnya, SEBELUM 'dibatalkan'
  var x = batalHPA({ 'baca:2': function () { var d = arsipBuku(2026).daftar; telat = d.length; if (d.length) arsipkanDokumen(2026, d.slice(0, 1)); }, 'sesudahPulih:2': macSelesai }, 'sesudahPulih:2'); x.siap = S0;
  cekSelesaiEk('titik 4', 'beku sesudah pengembalian kedua, SEBELUM berita acara dibatalkan → tidak menulis berita acara', x, telat > 0 && x.fase === 2 && x.arsipUlang.length === 0); });
// (c) Mac B membatalkan tuntas lalu BELUM mulai lagi → HP A berhenti; potongan yang mendarat TIDAK diarsipkan lagi (tempatnya di buku hidup)
coba('TRV6-EKOR c', function () { var S0 = siapEk(); var x = batalHPA({ 'pulih:1:2': macBatal }, 'pulih:1:2'); var a = acara(2026) || {};
  ok('TRV6-EKOR c · Mac B ambil alih & batal tuntas (belum mulai lagi); HP A hidup lagi → berhenti ("sudah dibatalkan tuntas"), tidak menulis berita acara, tidak mengarsipkan apa pun; penjualan 2026 utuh, arsip 2026 kosong, saldo pembuka 0',
    x.alih === 'ok' && x.batalB === 'ok' && x.hasil === false && KAL_EKOR.test(x.S.kabar || '') && /dari perangkat lain/.test(x.S.kabar || '') && /sudah dibatalkan tuntas/.test(x.S.kabar || '') && x.acaraSesudah === 0 && x.arsipUlang.length === 0 && J(sesudahEk(x)) === J(['sesudah 1:2:18'])
    && a.status === 'dibatalkan' && ambilPenjualanSemua().length === S0.nJual && arsipSimulasi().filter(function (q) { return q.tahun === 2026; }).length === 0 && nPembukaMentah(2026) === 0 && jepretEk() === x.jepret && samaBaris(S0.s0, baris(barisTahun(2026))) && kemajuanBuku() === null,
    J([x.alih, x.batalB, x.hasil, x.S.kabar, x.acaraSesudah, x.arsipUlang, sesudahEk(x), a.status, ambilPenjualanSemua().length + '/' + S0.nJual, nPembukaMentah(2026)])); });
// pemegang: Mac B baru mengambil alih (masih 'membatalkan' percobaan yang sama) → HP A berhenti, tidak mengarsipkan apa pun; Mac B menuntaskan → angka seperti semula
coba('TRV6-EKOR pemegang', function () { var S0 = siapEk(); var x = batalHPA({ 'pulih:1:2': macAlih }, 'pulih:1:2'); var a1 = acara(2026) || {};
  var B2 = susunBatal(2026, bacaArsip26(), jam('2027-01-05T12:30:00+07:00'), MACB); (B2.kiriman || []).forEach(kirimJam); if (B2.akhir) { pulihkanArsip(2026, B2.pulih); kirimJam({ dokumen: [B2.akhir] }); }
  ok('TRV6-EKOR pemegang · sesudah diambil alih Mac B HP A berhenti ("sedang dibatalkan di Mac toko contoh"), tidak menulis berita acara / mengarsipkan; Mac B menuntaskan → dibatalkan, penjualan 2026 utuh, arsip kosong',
    x.alih === 'ok' && x.hasil === false && KAL_EKOR.test(x.S.kabar || '') && /sedang dibatalkan di Mac toko contoh/.test(x.S.kabar || '') && x.acaraSesudah === 0 && x.arsipUlang.length === 0 && a1.status === 'membatalkan' && a1.pemegang.id === 'p-macb'
    && !B2.tolak && acara(2026).status === 'dibatalkan' && ambilPenjualanSemua().length === S0.nJual && arsipSimulasi().filter(function (q) { return q.tahun === 2026; }).length === 0 && nPembukaMentah(2026) === 0 && kemajuanBuku() === null,
    J([x.alih, x.hasil, x.S.kabar, x.acaraSesudah, x.arsipUlang, a1.status, B2.tolak, acara(2026).status, ambilPenjualanSemua().length + '/' + S0.nJual])); });
// percobaan: DUA TAB di HP A (pemegang sama). Tab 1 beku di ekor; tab 2 menuntaskan pembatalan itu, mulai lagi (percobaan baru, HP A), mengunci, mengarsip, lalu
//      mulai MEMBATALKAN percobaan baru (kiriman masuk, ekornya belum) → tab 1 hidup lagi: 'membatalkan' + pemegang sama, tapi percobaan lain → berhenti
coba('TRV6-EKOR dua tab', function () { var S0 = siapEk(); var B3 = null;
  var x = batalHPA({ 'pulih:1:2': function () { var B1 = susunBatal(2026, bacaArsip26(), jam('2027-01-05T10:20:00+07:00'), HPA); (B1.kiriman || []).forEach(kirimJam); if (B1.akhir) { pulihkanArsip(2026, B1.pulih); kirimJam({ dokumen: [B1.akhir] }); }
    var R2 = susunKunci(2026, D, jam('2027-01-05T10:30:00+07:00'), HPA); (R2.kiriman || []).forEach(kirimJam); arsipkanDokumen(2026, arsipBuku(2026).daftar); EK.P1 = R2.acara ? String(R2.acara.paraf.pada) : '';
    B3 = susunBatal(2026, bacaArsip26(), jam('2027-01-05T10:40:00+07:00'), HPA); (B3.kiriman || []).forEach(kirimJam); } }, 'pulih:1:2');
  var a1 = acara(2026) || {}; if (B3 && B3.akhir) { pulihkanArsip(2026, B3.pulih); kirimJam({ dokumen: [B3.akhir] }); }
  ok('TRV6-EKOR dua tab · tab 1 berhenti (percobaan lain sedang dibatalkan di perangkat yang sama), tidak menulis berita acara, tidak mengarsipkan; tab 2 menuntaskan → dibatalkan, penjualan 2026 utuh, arsip kosong',
    !!B3 && !B3.tolak && x.hasil === false && KAL_EKOR.test(x.S.kabar || '') && /sedang dibatalkan di HP owner contoh/.test(x.S.kabar || '') && /dari jendela lain di perangkat ini/.test(x.S.kabar || '') && x.acaraSesudah === 0 && x.arsipUlang.length === 0 && a1.status === 'membatalkan' && String(a1.paraf.pada) === EK.P1 && EK.P1 !== S0.P0
    && acara(2026).status === 'dibatalkan' && ambilPenjualanSemua().length === S0.nJual && arsipSimulasi().filter(function (q) { return q.tahun === 2026; }).length === 0 && nPembukaMentah(2026) === 0 && kemajuanBuku() === null,
    J([B3 && B3.tolak, x.hasil, x.S.kabar, x.acaraSesudah, x.arsipUlang, a1.status, acara(2026).status, ambilPenjualanSemua().length + '/' + S0.nJual])); });
// berjalan: Mac B batal tuntas lalu mulai lagi, baru kiriman 1 masuk (percobaan baru 'berjalan' — tahun 2026 masih terbuka) → HP A berhenti, TIDAK mengarsipkan
coba('TRV6-EKOR berjalan', function () { var S0 = siapEk(); var x = batalHPA({ 'pulih:1:2': function () { macMulai(); if (EK.R2.kiriman) kirimJam(EK.R2.kiriman[0]); } }, 'pulih:1:2'); var a = acara(2026) || {};
  ok('TRV6-EKOR berjalan · percobaan baru baru berjalan (' + ((EK.R2 || {}).kiriman || []).length + ' kiriman, 1 masuk) → HP A berhenti ("sedang ditutup lagi"), tidak mengarsipkan; penjualan 2026 tetap di buku hidup, angka = sebelum HP A hidup lagi',
    x.hasil === false && KAL_EKOR.test(x.S.kabar || '') && /sedang ditutup lagi/.test(x.S.kabar || '') && x.acaraSesudah === 0 && x.arsipUlang.length === 0 && a.status === 'berjalan' && ((EK.R2 || {}).kiriman || []).length > 1
    && ambilPenjualanSemua().length === S0.nJual && jepretEk() === x.jepret, J([x.hasil, x.S.kabar, x.acaraSesudah, x.arsipUlang, a.status, ambilPenjualanSemua().length + '/' + S0.nJual])); });
// (b) pembatalan biasa satu perangkat tanpa gangguan: tuntas persis seperti sebelum (penjaga tidak pernah berbunyi) — dari 'terkunci' (arsip > 2 potongan) & 'berjalan'
coba('TRV6-EKOR b', function () { var S0 = siapEk(); var x = batalHPA(); var a = acara(2026) || {}; var nP = Math.ceil(S0.arsip / 18);
  ok('TRV6-EKOR b · dari terkunci (' + S0.arsip + ' catatan arsip, ' + nP + ' potongan): tuntas — dibatalkan, kabar biasa, tanpa arsip ulang; penjualan 2026 utuh, arsip kosong, saldo pembuka 0, 12 baris 2026 = sebelum tutup buku',
    x.hasil === true && /^Tutup buku 2026 dibatalkan — /.test(x.S.kabar || '') && !x.S.kabarAwas && x.arsipUlang.length === 0 && x.potong.length === nP && nP > 2 && a.status === 'dibatalkan' && String(a.paraf.pada) === S0.P0
    && ambilPenjualanSemua().length === S0.nJual && arsipSimulasi().filter(function (q) { return q.tahun === 2026; }).length === 0 && nPembukaMentah(2026) === 0 && samaBaris(S0.s0, baris(barisTahun(2026))) && kemajuanBuku() === null,
    J([x.hasil, x.S.kabar, x.arsipUlang, x.potong.length + '/' + nP, a.status, ambilPenjualanSemua().length + '/' + S0.nJual, nPembukaMentah(2026)]));
  kotak(40); var R0 = susunKunci(2026, D, jam('2027-01-05T10:00:00+07:00'), HPA); kirimJam(R0.kiriman[0]); var y = batalHPA();
  ok('TRV6-EKOR b · dari berjalan (tanpa arsip): tuntas — dibatalkan, saldo pembuka 0', y.hasil === true && !y.S.kabarAwas && acara(2026).status === 'dibatalkan' && nPembukaMentah(2026) === 0 && kemajuanBuku() === null, J([y.hasil, y.S.kabar, acara(2026).status])); });
// pulihBalikBuku: percobaan yang SAMA (mis. terkunci telat dari zaman v5) tidak diarsipkan lagi; percobaan lain terkunci → bentuk arsipkanDokumen ({ koleksi, id, data })
coba('TRV6-EKOR balik', function () { kotak(5); var d = arsipBuku(2026).daftar.slice(0, 2).map(function (x) { return { koleksi: x.koleksi, idAsli: x.id, dok: x.data }; });
  pasok('tutupBukuAcara', [{ id: '2026', tahun: 2026, status: 'terkunci', paraf: { owner: true, saksi: true, pada: 'P0' } }]);
  var sama = typeof pulihBalikBuku === 'function' ? pulihBalikBuku(2026, d, 'P0') : null, lain = typeof pulihBalikBuku === 'function' ? pulihBalikBuku(2026, d, 'P-lama') : null;
  ok('TRV6-EKOR balik · percobaan sama = tidak diarsipkan lagi; percobaan lain terkunci = { koleksi, id: idAsli, data: dok } (bentuk arsipBuku/arsipkanDokumen)',
    !!sama && sama.length === 0 && !!lain && lain.length === 2 && lain.every(function (x, i) { return x.koleksi === d[i].koleksi && x.id === d[i].idAsli && x.data === d[i].dok; }), J([sama, lain && lain.map(function (x) { return [x.koleksi, x.id]; })])); });

// ---- TS · owner 26 Nov 2026 ("Terima + tambal 31 Des"): uang yang dicatat SESUDAH tutup hari 31 Des (bertanggal 31 Des) ikut titik kas yang ditulis tutup buku,
// berita acara, dan kas akhir Desember (aturan ugSusulan, sama dengan tutup hari) — titik / berita acara lama tanpa jam pasang tetap seperti dulu
var TS_PASANG = '2026-12-31T14:00:00.000Z';   // 21.00 WIB
function tsKotak(pasang, titikSekarang) {
  kotak(5); var T = Object.assign({ id: 'titikKas' }, TITIK31, pasang ? { diubahPada: pasang } : {});
  localStorage.setItem('miqbal_titik_kas_v1', J(titikSekarang || T));
  pasok('tutupHari', [{ id: '2026-12-31', tanggal: '2026-12-31', jam: '21:00', selisihLaci: 0, diubahPada: pasang || '', sistemBaru: true, titik: { laci: T.laci, brankas: T.brankas, rekening: T.rekening, amplop: T.amplop } }]);
  pasok('pindahUang', [{ id: 'ts0', tanggal: '2026-12-31', jam: '20:00', dari: 'laci', ke: 'brankas', nominal: 70000, alasan: 'sebelum tutup (sudah termuat hitungan)', biayaAdmin: 0 },
    { id: 'pd-2026-12-31', tanggal: '2026-12-31', jam: '21:00', dari: 'laci', ke: 'brankas', nominal: 40000, alasan: 'Amankan laci (tutup hari)', biayaAdmin: 0 },
    { id: 'ts1', tanggal: '2026-12-31', jam: '22:00', dari: 'laci', ke: 'brankas', nominal: 300000, alasan: 'Amankan ke brankas', biayaAdmin: 0 }]);
  pasok('amplopLaba', [{ id: 'ts2', tanggal: '2026-12-31', jam: '22:10', tipe: 'ambil', nominal: 50000, ke: 'rekening', catatan: 'Ambil amplop ke rekening' }]);
  pasok('pengeluaranHarian', [{ id: 'ts3', tanggal: '2026-12-31', jam: '22:30', kategori: 'toko', untuk: 'toko', keterangan: 'Bensin', nominal: 100000, dari: 'brankas' }]);
}
function tsKas(B) { var o = baris(B); return { laci: o.laci, brankas: o.brankas, rekening: o.rekening, amplop: o.amplop }; }
var TS_HARAP = { laci: 1700000, brankas: 10200000, rekening: 3050000, amplop: 950000 };   // titik 31 Des + catatan sesudah tutup 21.00 (yang 20.00 & amankan tutup itu sendiri tidak)
coba('TS1', function () { tsKotak(TS_PASANG); var T0 = titikTahun(2026); var su = ugSusulan(T0); var B = barisTahun(2026);
  ok('TS1 patokan tutup buku membawa jam pasangnya (titik kas 31 Des, dipasang 21.00) → catatan sesudah tutup per tempat: laci −300.000 · brankas +300.000 −100.000 · rekening +50.000 · amplop −50.000',
    T0 && T0.dari === 'titikKas' && T0.diubahPada === TS_PASANG && su.laci === -300000 && su.brankas === 200000 && su.rekening === 50000 && su.amplop === -50000, J([T0, su]));
  ok('TS1 berita acara / 12 baris 31 Des: uang per tempat = hitungan 31 Des + catatan sesudah tutup', J(tsKas(B)) === J(TS_HARAP), J(tsKas(B)));
  var KA = lpKasAkhirBulan('2026-12'); var jml = TS_HARAP.laci + TS_HARAP.brankas + TS_HARAP.rekening + TS_HARAP.amplop;
  ok('TS1 kas akhir Desember (Neraca berkop, potret Desember saat kunci) = jumlah uang berita acara, satu aturan; sumbernya menyebut catatan sesudahnya', KA.kas === jml && /\+ catatan uang sesudahnya sampai/.test(KA.sumber), J([KA, jml])); });
coba('TS2', function () { tsKotak(TS_PASANG); var Wt = jam('2027-01-05T10:00:00+07:00'); var R = susunKunci(2026, D, Wt);
  var ti = R.tolak ? null : [].concat.apply([], R.kiriman.map(function (k) { return k.dokumen; })).find(function (x) { return x.koleksi === 'pengaturan' && x.data.id === 'titikKas'; });
  var ac = R.tolak ? null : R.acara;
  ok('TS2 kunci 5 Jan: titik kas 31 Des yang ditulis MEMBAWA catatan sesudah tutup (dulu hilang dari buku brankas / rekening / amplop)', !R.tolak && ti && ti.data.tanggal === '2026-12-31'
    && ti.data.laci === TS_HARAP.laci && ti.data.brankas === TS_HARAP.brankas && ti.data.rekening === TS_HARAP.rekening && ti.data.amplop === TS_HARAP.amplop, J([R.tolak, ti && ti.data]));
  ok('TS2 berita acara mencatat patokan + jam pasangnya, baris uang "sebelum" = titik yang ditulis', ac && ac.titikDitulis === true && ac.titikTahun && ac.titikTahun.diubahPada === TS_PASANG
    && ac.sebelum.some(function (b) { return b.id === 'brankas' && b.n === TS_HARAP.brankas; }), J(ac && [ac.titikDitulis, ac.titikTahun, ac.sebelum.filter(function (b) { return ['laci', 'brankas', 'rekening', 'amplop'].indexOf(b.id) >= 0; })]));
  R.kiriman.forEach(kirim); var tb = ambilTitikKas(); var su2 = ugSusulan(tb);
  ok('TS2 sesudah kunci: titik 31 Des dipasang 5 Jan → tidak punya catatan susulan (catatan 31 Des tidak dihitung dua kali; yang masuk sesudah tutup buku = daftar susulan tutup buku)',
    tb.tanggal === '2026-12-31' && su2.laci === 0 && su2.brankas === 0 && su2.rekening === 0 && su2.amplop === 0, J([tb, su2])); });
coba('TS3', function () { tsKotak(TS_PASANG);
  var lama = { tanggal: '2026-12-31', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000, dari: 'titikKas' };   // berita acara / titik tanpa jam pasang (sebelum tambalan)
  var Bl = barisBuku('2026-12-31', '2026-12-31', lama); var tbLama = { id: 'titikKas', tanggal: '2026-12-31', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000, diubahPada: '2027-01-05T03:00:00.000Z' };
  var Sl = ugSaldoDenganSusulan('2026-12-31', tbLama);
  ok('TS3 titik tutup buku LAMA tidak berubah: patokan tanpa jam pasang = angka lama persis; titik 31 Des yang ditulis tutup buku (dipasang Januari) tanpa susulan',
    J(tsKas(Bl)) === J({ laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }) && Sl.laci === 2000000 && Sl.brankas === 10000000 && Sl.rekening === 3000000 && Sl.amplop === 1000000, J([tsKas(Bl), Sl])); });
coba('TS4', function () { tsKotak(TS_PASANG, { id: 'titikKas', tanggal: '2027-01-02', laci: 1500000, brankas: 9000000, rekening: 3200000, amplop: 950000, diubahPada: '2027-01-02T14:00:00.000Z' });
  var T0 = titikTahun(2026); var B = barisTahun(2026); var R = susunKunci(2026, D, jam('2027-01-05T10:00:00+07:00'));
  var ti = R.tolak ? null : [].concat.apply([], R.kiriman.map(function (k) { return k.dokumen; })).find(function (x) { return x.koleksi === 'pengaturan' && x.data.id === 'titikKas'; });
  ok('TS4 titik kas sudah maju ke Januari: patokan = dokumen tutup hari 31 Des + jam pasangnya → 12 baris membawa catatan sesudah tutup; titik Januari dipertahankan (tidak ditulis)',
    T0 && T0.dari === 'tutupHari' && T0.diubahPada === TS_PASANG && J(tsKas(B)) === J(TS_HARAP) && !R.tolak && !ti, J([T0, tsKas(B), R.tolak, ti && ti.data])); });
// paket A (UK-11): dokumen tutup hari 31 Des DITULIS ULANG sesudahnya (penjelasan selisih / koreksi batal → diubahPada dicap ulang 3 Jan) — jam pasang salinannya
// tetap jam tutup (21.00), jadi patokan 31 Des & kas akhir Desember tetap memuat catatan sesudah tutup
coba('TS8', function () { tsKotak(TS_PASANG, { id: 'titikKas', tanggal: '2027-01-02', laci: 1500000, brankas: 9000000, rekening: 3200000, amplop: 950000, diubahPada: '2027-01-02T14:00:00.000Z' });
  var d31 = ambilTutupHari().find(function (d) { return d.id === '2026-12-31'; }); pasok('tutupHari', [Object.assign({}, d31, { diubahPada: '2027-01-03T02:00:00.000Z', penjelasan: { teks: 'uji tulis ulang', tanggal: '2027-01-03', jam: '09:00' } })]);
  var T0 = titikTahun(2026); var B = barisTahun(2026); var KA = lpKasAkhirBulan('2026-12'); var jml = TS_HARAP.laci + TS_HARAP.brankas + TS_HARAP.rekening + TS_HARAP.amplop;
  ok('TS8 (UK-11) tutup hari 31 Des ditulis ulang 3 Jan: patokan tahun = salinan 31 Des berjam pasang 21.00 (bukan 3 Jan) → 12 baris & kas akhir Desember tetap membawa catatan sesudah tutup',
    T0 && T0.dari === 'tutupHari' && T0.diubahPada === TS_PASANG && J(tsKas(B)) === J(TS_HARAP) && KA.kas === jml, J([T0, tsKas(B), KA, jml])); });
coba('TS6', function () { tsKotak(TS_PASANG); var R = susunKunci(2026, D, jam('2027-01-05T10:00:00+07:00')); R.kiriman.forEach(kirim);
  var Wb = jam('2027-01-06T09:00:00+07:00'); var Bt = susunBatal(2026, [], Wb); var tk = Bt.tolak ? null : Bt.titik;
  ok('TS6 Batalkan sesudah kunci: titik lama dikembalikan berjam BARU (HP lain mengambilnya) dan membawa jam pasang aslinya (dipasangPada)',
    !Bt.tolak && tk && tk.tanggal === '2026-12-31' && tk.diubahPada === Wb.kini && tk.dipasangPada === TS_PASANG && tk.laci === 2000000 && tk.brankas === 10000000, J([Bt.tolak, tk]));
  (Bt.kiriman || []).slice(0, 1).forEach(kirim); var su = ugSusulan(ambilTitikKas()); var T0 = titikTahun(2026);
  ok('TS6 sesudah dikembalikan: catatan sesudah tutup 31 Des ikut lagi (tutup hari berikutnya & percobaan tutup buku berikutnya), tidak hilang',
    su.laci === -300000 && su.brankas === 200000 && su.rekening === 50000 && su.amplop === -50000 && T0 && T0.diubahPada === TS_PASANG && J(tsKas(barisTahun(2026))) === J(TS_HARAP), J([ambilTitikKas(), su, T0, tsKas(barisTahun(2026))])); });
coba('TS7', function () { kotak(5); var P30 = '2026-12-30T14:00:00.000Z';   // titik kas = tutup hari 30 Des 21.00 (seperti data gladi terkunci), kunci 5 Jan
  localStorage.setItem('miqbal_titik_kas_v1', J({ id: 'titikKas', tanggal: '2026-12-30', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000, diubahPada: P30 }));
  pasok('tutupHari', [{ id: '2026-12-30', tanggal: '2026-12-30', jam: '21:00', selisihLaci: 0, diubahPada: P30, sistemBaru: true, titik: { laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 } }]);
  pasok('pindahUang', [{ id: 'ts7a', tanggal: '2026-12-30', jam: '22:00', dari: 'laci', ke: 'brankas', nominal: 300000, alasan: 'Amankan ke brankas', biayaAdmin: 0 }]);
  pasok('pengeluaranHarian', [{ id: 'ts7b', tanggal: '2026-12-30', jam: '22:30', kategori: 'toko', untuk: 'toko', keterangan: 'Bensin', nominal: 100000, dari: 'laci' }]);
  var R = susunKunci(2026, D, jam('2027-01-05T10:00:00+07:00')); var H = R.tolak ? null : R.acara.hariIni; var h = {}; (H ? H.baris : []).forEach(function (b) { h[b.id] = b.n; });
  ok('TS7 patokan "hari ini" saat kunci memuat catatan sesudah tutup titik kas sekarang (laci 2.000.000 − 300.000 − 100.000)', !R.tolak && h.laci === 1600000 && h.brankas === 10300000, J([R.tolak, h.laci, h.brankas]));
  R.kiriman.forEach(kirim); var B = baris(barisBuku(H.tanggal, H.tanggal));
  ok('TS7 sesudah titik 31 Des ditulis: hitungan hari itu = patokan saat kunci (periksa ulang tidak "TIDAK SAMA" — gladi pintu 27 Nov 2026)', B.laci === h.laci && B.brankas === h.brankas && B.rekening === h.rekening && B.amplop === h.amplop, J([B, h])); });
coba('TS5', function () { var lewat = '2026-12-31T17:30:00.000Z'; tsKotak(lewat); var B = barisTahun(2026);
  ok('TS5 tutup 31 Des lewat tengah malam (00.30 1 Jan): aturan lama — tanpa catatan susulan', J(tsKas(B)) === J({ laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }), J(tsKas(B))); });

__SIAP2027__
print(JSON.stringify({ lulus: lulus, gagal: gagal, penjaga: tolakPenjaga }));
"""

SIAP2027 = r"""
// ==================== SIAP 2027 (owner 7 Okt 2026, paket A) — KOTAK PASIR (nama & angka contoh) ====================
function semuaBaris(B) { var o = {}; B.harta.concat(B.utang, B.lain || []).forEach(function (b) { o[b.id] = b.n; }); return o; }
function ritualPenuh(tahun, w, L0) { var R = susunKunci(tahun, D, w, L0); if (R.tolak) return { tolak: R.tolak }; R.kiriman.forEach(kirim); arsipkanDokumen(tahun, arsipBuku(tahun).daftar);
  var PA = susunPeriksaArsip(tahun, w, L0, true); if (PA.dokumen) terapkanKeCache(PA.dokumen); return R; }
function potretSiap(kini) { var hari = hariIniIso(kini); __dom['jualKarungBerat'] = { value: '50' }; var s0 = keadaanAwal(); sinkronKeranjang(s0); var rak = susunRak(s0); var chip = {};
  ['karung', 'kemasan', 'literan', 'repack'].forEach(function (j) { rak[j].forEach(function (c) { chip[j + '|' + c.kunci + '|' + (c.berat || '')] = c.nama + '|' + c.ukuran + '|' + c.harga + '|' + Math.round((c.sisa || 0) * 1000) / 1000; }); });
  return { baris: semuaBaris(barisBuku(hari, hari)), chip: chip, ukuran: J(petaUkuran()), terpisah: J(indukTerpisah()), digabung: J(ukuranDigabung()), wadah: J(petaBukuWadah()), modal: modalTertanam(), upah: upahPada(hari),
    kas: J(['laci', 'brankas', 'rekening', 'amplop'].map(function (k) { var S = saldoKantong(); return S.ada ? Math.round(S[k]) : null; })) }; }
function bedaObj(a, b) { var out = []; Object.keys(a).concat(Object.keys(b).filter(function (k) { return !(k in a); })).forEach(function (k) { if (a[k] !== b[k]) out.push(k + ': ' + a[k] + ' → ' + b[k]); }); return out; }
function samaLaju(a, b) { return ['kgMerk', 'unitKemasan', 'pcsBahan'].every(function (g) { var x = a[g] || {}, y = b[g] || {}; return Object.keys(x).concat(Object.keys(y)).every(function (k) { return Math.abs((x[k] || 0) - (y[k] || 0)) < 1e-6; }); }); }
function orangRingkas(kini) { return semuaOrang(kini).map(function (o) { return o.kunci + '|' + o.nama + '|' + o.kunjungan + '|' + o.terakhir + '|' + Math.round(o.total) + '|' + o.nota + '|' + o.selang + '|' + o.jam + '|' + o.pola.join('+'); }).sort().join(','); }

// ---- A1 · putusan per tanggal: tanpa putusan memblokir; alasan ≥ 5; putusan kunci bulan dipakai ulang; ikut berita acara; tutup hari tidak dibuat mundur
coba('S-A1', function () { kotak(5); W = jam('2027-01-05T10:00:00+07:00'); var kini = new Date(__KINI); pasok('aturanToko', []);
  var G = gerbangBuku(2026, kini, {}, {}); var R0 = susunKunci(2026, D, W); var nTutup = ambilTutupHari().length;
  ok('A1 tanpa putusan: g1 MEMBLOKIR (lewati g1 tidak berlaku) & susunKunci menolak di pintu masuk dengan hari yang belum diputus', !G.daftar[0].ok && G.belumPutus.length > 1 && !gerbangBuku(2026, kini, {}, { g1: true }).daftar[0].ok && /belum ditutup & belum diputus/.test(R0.tolak || ''), J([G.daftar[0].ket, R0.tolak]));
  var H = G.belumPutus.slice(); var pendek = {}; H.forEach(function (t) { pendek[t] = 'abc'; });
  ok('A1 alasan kurang dari 5 huruf ditolak', /minimal 5 huruf/.test(susunPutusanHari(pendek, W).tolak || ''));
  terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'kunciPeriode', sampaiBulan: null, riwayat: [{ aksi: 'kunci', bulan: H[0].slice(0, 7), hari: [{ iso: H[0], jenis: 'diterima', alasan: 'diputus saat kunci bulan contoh', nNota: 1 }] }] } }]);
  var isi = {}; H.slice(1).forEach(function (t) { isi[t] = 'lupa ditutup, uang sudah dihitung contoh'; }); var P = susunPutusanHari(isi, W); if (!P.tolak) terapkanKeCache(P.dokumen);
  var G2 = gerbangBuku(2026, kini, {}, {});
  ok('A1 sesudah putusan: g1 lolos — tanggal pertama memakai putusan riwayat kunci bulan, sisanya dokumen aturanToko/putusanHari; tidak ada tutup hari baru', !P.tolak && G2.daftar[0].ok && G2.hari[0].putusan && G2.hari[0].putusan.dari === 'kunci bulan' && G2.hari.slice(1).every(function (h) { return h.putusan && h.putusan.dari === 'tutup buku'; }) && ambilTutupHari().length === nTutup, J([P.tolak, G2.daftar[0]]));
  var R = susunKunci(2026, D, W);
  ok('A1 berita acara membawa putusan tiap tanggal (alasan & jumlah nota); teks berita acara menyebutnya', !R.tolak && R.acara.putusanHari.length === H.length && R.acara.putusanHari.every(function (h) { return h.alasan.length >= 5 && h.nNota >= 1; })
    && /tidak ditutup, diterima apa adanya/.test(teksAcara(2026, { paraf: { owner: true, saksi: true } }, R.banding, R.sebelum, 'Saksi Contoh', W)), J(R.tolak || R.acara.putusanHari));
  // keputusan owner 8 Okt 2026 (K9): modal awal 8 Agu DIBIARKAN tidak dicatat — berita acara memuat SATU kalimat tetap (sama persis dengan Neraca berkop) tepat sesudah "Laba tinggal"
  var TA = teksAcara(2026, { paraf: { owner: true, saksi: true } }, R.banding, R.sebelum, 'Saksi Contoh', W); var BA = TA.split('\n'); var iLT = -1; BA.forEach(function (x, i) { if (iLT < 0 && /^Laba tinggal/.test(x)) iLT = i; });
  ok('K9 berita acara: kalimat tetap modal awal ("Modal awal toko saat sistem mulai mencatat 8 Agu 2026 tidak pernah dicatat … belum terjelaskan buku … diserahkan ke konsultan") SATU kali, tepat sesudah baris "Laba tinggal"; teksnya = Neraca berkop (LP_KALIMAT_MODAL_AWAL)',
    iLT > 0 && BA[iLT + 1] === LP_KALIMAT_MODAL_AWAL && TA.split(LP_KALIMAT_MODAL_AWAL).length === 2 && /^Modal awal toko saat sistem mulai mencatat 8 Agu 2026 tidak pernah dicatat: .*"belum terjelaskan buku"\. Angka pastinya diserahkan ke konsultan\.$/.test(LP_KALIMAT_MODAL_AWAL), TA);
  var C = {}; C[H[1]] = ''; var P2 = susunPutusanHari(C, W); if (!P2.tolak) terapkanKeCache(P2.dokumen);
  ok('A1 putusan dicabut → g1 memblokir lagi (tanggal itu saja)', !P2.tolak && !gerbangBuku(2026, kini, {}, {}).daftar[0].ok && gerbangBuku(2026, kini, {}, {}).belumPutus.join() === H[1], J(P2.tolak)); });

// ---- A3 · A4 · A6 · A7 · ritual penuh di kotak yang memuat buku khusus, modal, upah sistem lama, dan pelanggan langganan
// kotak ritual S-RITUAL (dipakai juga S-UPAH-JAN): isi kotak 3 + Desember lengkap (dokumen yang diterapkan ke cache)
function isiRitual() {
  var hari = function (dari, sampai) { var o = {}; for (var d = new Date(dari + 'T00:00:00Z'); d.toISOString().slice(0, 10) <= sampai; d.setUTCDate(d.getUTCDate() + 1)) o[d.toISOString().slice(0, 10)] = 1; return o; };
  return [
    { koleksi: 'batchMasuk', data: { id: 'sb1', tanggal: '2026-12-01', jam: '08:00', pemasok: 'PEMASOK CONTOH', caraBayar: 'tunai', biayaBongkar: 0, merkList: [
      { merk: 'Bebek', satuan: 'karung', beratKarung: 50, jumlahKarung: 10, totalKg: 500, hargaPerKg: 12000, subtotalHarga: 6000000 },
      { merk: 'Bebek 25 kg', satuan: 'karung', beratKarung: 25, jumlahKarung: 8, totalKg: 200, hargaPerKg: 12100, subtotalHarga: 2420000, indukUkuran: 'Bebek' },
      { merk: 'Rusa', satuan: 'karung', beratKarung: 50, jumlahKarung: 4, totalKg: 200, hargaPerKg: 11000, subtotalHarga: 2200000 },
      { merk: 'Rusa 25 kg', satuan: 'karung', beratKarung: 25, jumlahKarung: 2, totalKg: 50, hargaPerKg: 11000, subtotalHarga: 550000, indukUkuran: 'Rusa' },
      { merk: 'Kelas Contoh', satuan: 'karung', beratKarung: 50, jumlahKarung: 4, totalKg: 200, hargaPerKg: 10000, subtotalHarga: 2000000, merkPemasok: 'Merek Pemasok Contoh' },
      { merk: 'Habis Contoh', satuan: 'karung', beratKarung: 50, jumlahKarung: 2, totalKg: 100, hargaPerKg: 10500, subtotalHarga: 1050000 },
      { merk: 'Adukan Kembang 5 kg', satuan: 'lahir', beratKarung: 0, jumlahKarung: 0, totalKg: 0, hargaPerKg: 0, subtotalHarga: 0, bukuAdukan: 'Kembang|5' }] } },
    { koleksi: 'produksiKemasan', data: { id: 'sg1', tanggal: '2026-12-05', jam: '09:00', namaProduk: 'Rusa', ukuranKemasan: 50, jumlahUnit: 1, kgDipakai: 50, hppSumberPerKgDipakai: 11000, jadiKarungUtuh: true, merkTujuan: 'Rusa', sumberList: [{ merk: 'Rusa 25 kg', kg: 50 }], gabungUkuran: { dari: 'Rusa 25 kg', induk: 'Rusa', berat: 25 } } },
    { koleksi: 'penjualan', data: { id: 'sj1', tanggal: '2026-12-10', jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Habis Contoh', totalKg: 100, beratKarungAcuan: 50, jumlahKarung: 2, hargaTotal: 1100000, hppTotalSaatJual: 1050000 } },
    { koleksi: 'katalogHargaKarung', data: { id: 'Bebek', merk: 'Bebek', hargaPerKg: 13000 } }, { koleksi: 'katalogHargaKarung', data: { id: 'Rusa', merk: 'Rusa', hargaPerKg: 12000 } },
    { koleksi: 'katalogHargaKarung', data: { id: 'Kelas Contoh', merk: 'Kelas Contoh', hargaPerKg: 11000 } }, { koleksi: 'katalogHargaKarung', data: { id: 'Habis Contoh', merk: 'Habis Contoh', hargaPerKg: 11500 } },
    // A4: setoran & tarikan modal Desember (selain modal 25 jt kotak)
    { koleksi: 'modalOwner', data: { id: 'sm1', tanggal: '2026-12-15', jam: '09:00', tipe: 'setor', nominal: 10000000, catatan: 'tambah modal contoh' } },
    { koleksi: 'modalOwner', data: { id: 'sm2', tanggal: '2026-12-16', jam: '09:00', tipe: 'tarik', nominal: 2000000, catatan: 'tarik modal contoh' } },
    // A6: Gama dibayar SISTEM LAMA sampai 30 Nov (biayaBulanan, ikut diarsip); hari kerja Agu & 20 Nov sudah dibayar; 1 Des – 4 Jan belum
    { koleksi: 'biayaBulanan', data: { id: '2026-11', bulan: '2026-11', listrik: 0, internet: 0, akses: 0, keamanan: 0, rincianGaji: [{ nama: 'Gama', hari: 20, gaji: 1200000 }], tanggalBayarGaji: { Gama: '2026-11-30' }, gaji: 1200000, gajiHariOrang: 20 } },
    { koleksi: 'absenKaryawan', data: { id: 'gama|2026-08', nama: 'Gama', bulan: '2026-08', hari: { '2026-08-20': 1, '2026-08-21': 1, '2026-08-31': 1 } } },
    { koleksi: 'absenKaryawan', data: { id: 'gama|2026-11', nama: 'Gama', bulan: '2026-11', hari: { '2026-11-20': 1 } } },
    { koleksi: 'absenKaryawan', data: { id: 'gama|2026-12', nama: 'Gama', bulan: '2026-12', hari: hari('2026-12-01', '2026-12-31') } },
    { koleksi: 'absenKaryawan', data: { id: 'gama|2027-01', nama: 'Gama', bulan: '2027-01', hari: hari('2027-01-01', '2027-01-04') } },
    // A7: pelanggan langganan terdaftar — belanja Okt–Des & Januari; pelanggan lain yang cuma belanja 2026; bahan pakai & kemasan di 14 hari terakhir tahun
    { koleksi: 'pelangganCatatan', data: { id: 'pembeli contoh', nama: 'Pembeli Contoh', catatan: 'langganan contoh' } },
    { koleksi: 'penjualan', data: { id: 'sk1', tanggal: '2026-10-20', jam: '09:00', caraBayar: 'Tunai', namaPelanggan: 'Pembeli Contoh', jenis: 'karung', merkSumber: 'Bebek', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 650000, hppTotalSaatJual: 600000 } },
    { koleksi: 'penjualan', data: { id: 'sk2', tanggal: '2026-12-28', jam: '15:00', caraBayar: 'Kredit', namaPelanggan: 'Pembeli Contoh', jenis: 'karung', merkSumber: 'Bebek', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 650000, hppTotalSaatJual: 600000 } },
    { koleksi: 'penjualan', data: { id: 'sk3', tanggal: '2027-01-03', jam: '10:00', caraBayar: 'Tunai', namaPelanggan: 'Pembeli Contoh', jenis: 'karung', merkSumber: 'Bebek 25 kg', totalKg: 25, beratKarungAcuan: 25, jumlahKarung: 1, hargaTotal: 330000, hppTotalSaatJual: 302500 } },
    { koleksi: 'penjualan', data: { id: 'sk4', tanggal: '2026-12-29', jam: '11:00', caraBayar: 'Tunai', namaPelanggan: 'Pembeli Lama Contoh', jenis: 'karung', merkSumber: 'Kelas Contoh', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 550000, hppTotalSaatJual: 500000 } },
    { koleksi: 'penjualan', data: { id: 'sk5', tanggal: '2026-12-30', jam: '16:00', caraBayar: 'Tunai', namaPelanggan: 'Pembeli Lama Contoh', jenis: 'karung', merkSumber: 'Rusa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 600000, hppTotalSaatJual: 550000 } },
    { koleksi: 'stokBahanKemasan', data: { id: 'sbk1', tipe: 'beli', jenis: 'paperbag5l', jumlah: 100, hargaTotal: 100000, tanggal: '2026-12-01' } },
    { koleksi: 'stokBahanKemasan', data: { id: 'sbk2', tipe: 'pakai', jenis: 'paperbag5l', jumlah: 6, tanggal: '2026-12-27' } },
    // repack 14 hari terakhir (laju) · kemasan jadi yang habis pada 31 Des (chip "habis" di rak)
    { koleksi: 'penjualan', data: { id: 'sk6', tanggal: '2026-12-26', jam: '12:00', caraBayar: 'Tunai', jenis: 'repacking', merkSumber: 'Bebek', namaProduk: 'Bebek', totalKg: 5, hargaTotal: 70000, hppTotalSaatJual: 60000 } },
    { koleksi: 'produksiKemasan', data: { id: 'sk-p1', tanggal: '2026-12-02', jam: '09:00', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 2, hppPerUnit: 62000, kgDipakai: 10, merkSumber: 'Bebek' } },
    { koleksi: 'penjualan', data: { id: 'sk-k1', tanggal: '2026-12-03', jam: '10:00', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 2, totalKg: 10, hargaTotal: 144000, hppTotalSaatJual: 124000 } },
    { koleksi: 'katalogHargaKemasan', data: { id: 'hm-kembang5', merk: 'Kembang', ukuran: 5, hargaPerUnit: 72000 } }];
}
coba('S-RITUAL', function () { kotak(3);
  var hari = function (dari, sampai) { var o = {}; for (var d = new Date(dari + 'T00:00:00Z'); d.toISOString().slice(0, 10) <= sampai; d.setUTCDate(d.getUTCDate() + 1)) o[d.toISOString().slice(0, 10)] = 1; return o; };
  terapkanKeCache(isiRitual());
  putusSemua(); W = jam('2027-01-05T10:00:00+07:00'); var kini = new Date(__KINI);
  var G = gerbangBuku(2026, kini, {}, {}); ok('S gerbang: g1 (diputus) & g6 lolos di kotak ini', G.daftar[0].ok && G.daftar.filter(function (g) { return g.id === 'g6'; })[0].ok, J(G.daftar.filter(function (g) { return !g.ok; })));
  // paket E (TB-1, 3 Des 2026): gajian Januari SEBELUM tutup buku dikerjakan / di tengah ritual — upah belum dibayar per 31 Des tetap, Lanjutkan tidak ditolak.
  // Slip ditulis lalu dicabut lagi (kotak sesudahnya sama dengan sebelumnya).
  var up0 = upahPada('2026-12-31'); var seb0 = bkBaris(barisBuku('2026-12-31', '2026-12-31')).map(function (b) { return { id: b.id, n: b.n }; });
  var bbAda = {}; ambilBiayaBulanan().forEach(function (b) { bbAda[b.id] = JSON.parse(J(b)); });
  var UB1 = susunBayarUpah('Gama', 'tidak', jam('2027-01-05T15:00:00+07:00')); var tulisUB1 = !UB1.tolak && kirim({ dokumen: UB1.dokumen });
  var up1 = upahPada('2026-12-31'); var brb1 = bkBerubah({ tahun: 2026, sebelum: seb0 }); var mulaiKini = mulaiUpah('Gama', '2027-01-05');
  kirim({ dokumen: (UB1.dokumen || []).filter(function (x) { return x.koleksi === 'biayaBulanan' && bbAda[x.data.id]; }).map(function (x) { return { koleksi: 'biayaBulanan', data: bbAda[x.data.id] }; }),
    hapus: (UB1.dokumen || []).filter(function (x) { return !(x.koleksi === 'biayaBulanan' && bbAda[x.data.id]); }).map(function (x) { return { koleksi: x.koleksi, id: x.data.id }; }) });
  W = jam('2027-01-05T10:00:00+07:00'); kini = new Date(__KINI);
  ok('TB-1 gajian 5 Jan (slip menutup sampai 5 Jan) sebelum tutup buku: upah belum dibayar per 31 Des TETAP (bukan Rp0), Lanjutkan tidak ditolak; hari ini sudah tertutup slip; slip dicabut lagi',
    tulisUB1 && up0.jumlah > 0 && up1.jumlah === up0.jumlah && J(up1) === J(up0) && brb1 === '' && mulaiKini.sumber === 'slip' && J(upahPada('2026-12-31')) === J(up0) && !ambilSlipUpah().length,
    J([UB1.tolak, up0, up1, brb1, mulaiKini, ambilSlipUpah().length]));
  // A7 identitas SEBELUM ritual: tanpa ringkasan, pembaca lintas tahun = angka mesin apa adanya; salinan rumus per hari = mesin
  var kr0 = kreditLintas(infoKreditPelanggan('Pembeli Contoh'), 'Pembeli Contoh'); var lj0 = lajuLintas(hitungLajuPakai()); var org0 = orangRingkas(kini);
  var LH = lajuHarian(tanggalLokalIso(new Date(Date.now() - 14 * 86400000)), '9999-12-31'); var lajuSalin = { kgMerk: {}, unitKemasan: {}, pcsBahan: {} };
  Object.keys(LH).forEach(function (t) { [['kg', 'kgMerk'], ['unit', 'unitKemasan'], ['pcs', 'pcsBahan']].forEach(function (p) { Object.keys(LH[t][p[0]]).forEach(function (k) { lajuSalin[p[1]][k] = (lajuSalin[p[1]][k] || 0) + LH[t][p[0]][k] / 14; }); }); });
  var KH = kreditHarian(tanggalLokalIso(new Date(Date.now() - 89 * 86400000)), '9999-12-31')['pembeli contoh'] || {}; var tKH = Object.keys(KH).reduce(function (a, t) { return a + KH[t]; }, 0);
  ok('A7 identitas sebelum ritual: KR1 & laju lintas tahun = mesin apa adanya; salinan rumus per hari (lajuHarian, kreditHarian) = hitungLajuPakai & infoKreditPelanggan', J(kr0) === J(infoKreditPelanggan('Pembeli Contoh')) && J(lj0) === J(hitungLajuPakai()) && samaLaju(lajuSalin, hitungLajuPakai()) && Math.round(tKH / 3) === kr0.rataBulanan && kr0.batas > 0, J([kr0, tKH]));
  var A = potretSiap(kini); var mo0 = modalTertanam('2026-12-31');
  terapkanKeCache([{ koleksi: 'modalOwner', data: { id: 'uji-bertahap', tipe: 'setor', nominal: 1, tanggal: '2026-12-31', tutupBuku: true, tahunDari: 2099, bertahap: true } }]);
  ok('A4 pembuka modal bertahap tanpa penanda tahunnya TIDAK terlihat mesin (modal tetap) — saringan yang sama dengan koleksi pembuka lain', modalTertanam('2026-12-31') === mo0, J([mo0, modalTertanam('2026-12-31')]));
  terapkanKeCache([{ koleksi: 'modalOwner', hapus: 'uji-bertahap' }]);
  var R = ritualPenuh(2026, W, HPA); ok('S ritual penuh diterima (kunci, semua kiriman, arsip habis)', !R.tolak && arsipBuku(2026).n === 0, R.tolak);
  var B = potretSiap(kini); var PU = periksaUlangBuku(2026);
  ok('S periksa ulang dari mesin: SEMUA baris sama persis (12 + modal owner + upah)', !!PU && PU.semuaSama && PU.baris.length === 14, PU && J(PU.beda));
  var tanda = ambilSemuaBatch().filter(function (x) { return x.tutupBuku && x.penandaBuku; })[0] || { merkList: [] }; var rb = function (m) { return tanda.merkList.filter(function (x) { return x.merk === m; }); };
  ok('A3 baris pembuka membawa tanda buku: indukUkuran (berat 25), digabungKe, bukuAdukan (bukan karungWadah), merkPemasok; buku berstok 0 lahir lagi (0 kg)',
    rb('Bebek 25 kg').some(function (x) { return x.indukUkuran === 'Bebek' && x.beratKarung === 25; }) && rb('Rusa 25 kg').some(function (x) { return x.digabungKe === 'Rusa' && x.indukUkuran === 'Rusa'; })
    && rb('Adukan Kembang 5 kg').length > 0 && rb('Adukan Kembang 5 kg').every(function (x) { return x.bukuAdukan === 'Kembang|5' && !x.karungWadah; }) && rb('Kelas Contoh').every(function (x) { return x.merkPemasok === 'Merek Pemasok Contoh'; })
    && rb('Habis Contoh').length > 0 && rb('Habis Contoh').every(function (x) { return x.totalKg === 0; }), J(tanda.merkList));
  ok('A3 petaUkuran, indukTerpisah, ukuranDigabung, petaBukuWadah sebelum = sesudah ritual', A.ukuran === B.ukuran && A.terpisah === B.terpisah && A.digabung === B.digabung && A.wadah === B.wadah && /Bebek 25 kg/.test(B.terpisah) && !/Rusa 25 kg/.test(B.terpisah), J([A.ukuran, B.ukuran, A.terpisah, B.terpisah, A.digabung, B.digabung]));
  ok('A3 rak Jual sebelum = sesudah (chip 25 kg dari bukunya sendiri, buku & kemasan berstok 0 tetap punya chip habis)', bedaObj(A.chip, B.chip).length === 0 && !!B.chip['karung|Bebek 25 kg|25'] && !B.chip['karung|Bebek|25'] && !!B.chip['karung|Habis Contoh|50'] && !!B.chip['kemasan|Kembang|5|'], J(bedaObj(A.chip, B.chip)));
  var mp = cacheMentah('modal').filter(function (x) { return x.tutupBuku && x.tahunDari === 2026; });
  ok('A4 modal owner menyeberang: satu pembuka setor 33 jt (25 + 10 − 2, kotak) bertanggal 31 Des 00.00; modal 31 Des & hari ini sama; uang per tempat TIDAK berubah (bukan uang masuk)', mp.length === 1 && mp[0].tipe === 'setor' && mp[0].nominal === 33000000 && mp[0].tanggal === '2026-12-31' && mp[0].jam === '00:00' && mp[0].bertahap
    && modalTertanam('2026-12-31') === mo0 && A.modal === B.modal && A.modal === 33000000 && A.kas === B.kas && A.baris.modal === B.baris.modal, J([mp, mo0, A.modal, B.modal, A.kas, B.kas]));
  var ug0 = A.upah.orang.filter(function (o) { return o.nama === 'Gama'; })[0] || {}, ug1 = B.upah.orang.filter(function (o) { return o.nama === 'Gama'; })[0] || {};
  ok('A6 upah yang belum dibayar sama sebelum/sesudah; Gama mulai 1 Des — patokan sistem lama (30 Nov) dibawa berita acara, hari Agu & 20 Nov tidak dibuka lagi', A.upah.jumlah === B.upah.jumlah && A.upah.jumlah > 0 && ug0.mulai === '2026-12-01' && ug1.mulai === '2026-12-01'
    && (acara(2026).upah || []).some(function (o) { return o.nama === 'Gama' && o.lama === '2026-11-30'; }) && mulaiUpah('Gama', '2027-01-05').sumber === 'lama', J([A.upah, B.upah, acara(2026).upah]));
  var kr1 = kreditLintas(infoKreditPelanggan('Pembeli Contoh'), 'Pembeli Contoh');
  ok('A7 KR1 Pembeli Contoh sebelum = sesudah (90 hari menyeberang lewat ringkasan; mesin sendiri tinggal Januari)', kr1.batas === kr0.batas && kr1.rataBulanan === kr0.rataBulanan && !!kr1.lintasTahun && infoKreditPelanggan('Pembeli Contoh').batas < kr0.batas
    && !alasanKunciKredit({ pelanggan: 'Pembeli Contoh', kreditDibuka: false }, 1000), J([kr0, kr1, infoKreditPelanggan('Pembeli Contoh')]));
  ok('A7 laju pakai 14 hari sebelum = sesudah', samaLaju(lj0, lajuLintas(hitungLajuPakai())) && !samaLaju(lj0, hitungLajuPakai()), J([lj0, lajuLintas(hitungLajuPakai())]));
  ok('A7 daftar pelanggan sebelum = sesudah (kunjungan, terakhir, belanja, jam, barang) — yang cuma belanja 2026 tidak hilang', org0 === orangRingkas(kini) && /pembeli lama contoh/.test(orangRingkas(kini)), J([org0, orangRingkas(kini)]));
  // A6b: upah Desember dibayar 5 Jan SESUDAH tutup buku → biayanya ke Januari 2027, bukan biaya 2026 baru
  var UB = susunBayarUpah('Gama', 'tidak', W); var bb = (UB.dokumen || []).filter(function (x) { return x.koleksi === 'biayaBulanan'; });
  ok('A6 bayar upah 5 Jan: biayaBulanan hanya 2027-01 (hari kerja Desember dibukukan ke bulan bayar, rincian tetap 1 Des – 4 Jan); tidak ada biaya 2026 baru', !UB.tolak && bb.length === 1 && bb[0].data.bulan === '2027-01' && /tahun yang sudah ditutup buku/.test(UB.patch.kabar) && bb[0].data.rincianGaji.some(function (r) { return r.dari === '2026-12-01'; }), J(UB.tolak || bb)); });

// ---- Tahap 6 (owner 25 Nov 2026, "bawa berat asli"): saldo pembuka membawa berat asli karung sisa kedatangan ikut timbang — FIFO per kedatangan menyeberang tahun
// Tangan (kotak pasir): Timbang Contoh = 1 Nov 4 karung 200 kg (lama, faktor 1) + 2 Des 10 karung ditimbang 497 kg (49,7/karung) + 20 Des 6 karung 298,8 kg (49,8);
// terjual Des 4 karung 200 kg + 3 karung 149,1 kg → sisa 31 Des 646,7 kg = 7 karung 2 Des (347,9 kg) + 6 karung 20 Des (298,8 kg). Januari SEBELUM ritual:
// 3 Jan 2 karung ditimbang 101 kg (50,5 — timbang lebih), 4 Jan terjual 1 karung 49,7 → 5 Jan 698 kg. Campur Contoh = 1 Nov 2 karung 100 kg (lama) + 10 Des 2 karung
// 99 kg (49,5), terjual 1 karung 50 → 149 kg = 50 kg lama + 99 kg. Lebih Contoh (isi 25 kg) = 2 Des 8 karung 25 kg ditimbang 202 kg (25,25). Angsa: tanpa timbang.
// Batas Contoh = 1 Nov 2 karung 100 kg (lama) + 10 Des 2 karung ditimbang 99,6 kg (49,8), terjual 15 Des 2 karung lama → sisa TEPAT kedatangan 10 Des: karung yang
// terakhir keluar = karung lama 50 kg (retur tanpa nota 1 karung = 50 kg, bukan 49,8) — dibawa potongan pembuka sebagai `keluar`.
var BT6 = function (id, tgl, rows) { return { koleksi: 'batchMasuk', data: { id: id, tanggal: tgl, jam: '08:00', pemasok: 'PEMASOK CONTOH', caraBayar: 'tunai', biayaBongkar: 0, merkList: rows } }; };
// modal per kg SAMA di semua kedatangan (harga nota = harga dasar × faktor timbang) — uji ini tentang BERAT; modal FIFO karung sisa yang menyeberang tahun = catatan lain
var RB6 = function (merk, n, isi, kg, kgT, harga) { var r = { merk: merk, satuan: 'karung', beratKarung: isi, jumlahKarung: n, totalKg: kg, hargaPerKg: kgT ? harga * kgT / (n * isi) : harga, subtotalHarga: Math.round(kg * harga) }; if (kgT) r.kgTerima = kgT; return r; };
var JL6 = function (id, tgl, merk, n, kg) { return { koleksi: 'penjualan', data: { id: id, tanggal: tgl, jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: merk, totalKg: kg, beratKarungAcuan: 50, jumlahKarung: n, hargaTotal: n * 650000, hppTotalSaatJual: Math.round(kg * 12000) } }; };
var MEREK6 = [['Timbang Contoh', 50], ['Campur Contoh', 50], ['Lebih Contoh', 25], ['Batas Contoh', 50], ['Angsa', 50]];
function potretBerat() { var o = {}; MEREK6.forEach(function (x) { var m = x[0], b = x[1]; var mx = baMaksKarung(m, b, 0); var N = mx === null ? 4 : mx; var seq = [];
  for (var n = 0.5; n <= N + 0.001; n += 0.5) seq.push(baKgKarung(m, b, n, 0));
  // tumpukan gudang DALAM sisa buku (karung yang dihitung melebihi buku = karung asal tak dikenal: sesudah tutup buku berfaktor potongan pertama — catatan BACA-DULU)
  var S = (hitungStokKarungPerMerk()[m] || {}).sisaKg || 0; var nom = N * b;
  o[m] = J({ ada: baAda(m), maks: mx, seq: seq, kembali: baKgKembali(m, b, 1), tumpukan: [baKarungTumpukan(m, S, b), baKarungTumpukan(m, S / 2, b)], kgTumpukan: [baKgTumpukan(m, nom), baKgTumpukan(m, Math.floor(N / 2) * b)], berikut: baKgKarung(m, b, 1, 0) }); }); return o; }
// paket E (penyanggah TB-1, 3 Des 2026): gajian Januari yang menutup hari Desember, dibayar SEBELUM ritual dan slipnya DIBIARKAN — hari Desember dibukukan ke
// Januari (bulan bayar), jadi arsip Desember tidak membawa uang keluar Januari: laci sesudah ritual = sebelum, periksa ulang sama semua (dulu laci naik, kartu BEDA)
coba('S-UPAH-JAN', function () { kotak(3); terapkanKeCache(isiRitual()); putusSemua(); W = jam('2027-01-05T10:00:00+07:00');
  var UB = susunBayarUpah('Gama', 'tidak', jam('2027-01-05T15:00:00+07:00')); var t = !UB.tolak && kirim({ dokumen: UB.dokumen });
  var bb = (UB.dokumen || []).filter(function (x) { return x.koleksi === 'biayaBulanan'; }).map(function (x) { return x.data.bulan; });
  W = jam('2027-01-05T16:00:00+07:00'); var laci0 = saldoKantong().laci;
  var R = ritualPenuh(2026, W, HPA); var laci1 = saldoKantong().laci; var PU = periksaUlangBuku(2026);
  ok('TB-1b gajian 5 Jan (1 Des – 5 Jan) dibayar sebelum ritual, slip dibiarkan: hanya biaya Januari yang ditulis (hari Desember ikut bulan bayar), laci sesudah ritual = sebelum, periksa ulang SAMA semua',
    t && J(bb) === J(['2027-01']) && !R.tolak && Math.round(laci1) === Math.round(laci0) && !!PU && PU.semuaSama, J([UB.tolak, bb, R.tolak, laci0, laci1, PU && PU.beda]));
});
coba('S-UPAH-HAPUS', function () { kotak(3); terapkanKeCache(isiRitual()); putusSemua(); W = jam('2027-01-05T10:00:00+07:00');
  var u0 = upahPada('2026-12-31').jumlah; var UB = susunBayarUpah('Gama', 'semua', jam('2027-01-05T15:00:00+07:00')); var t = !UB.tolak && kirim({ dokumen: UB.dokumen });
  W = jam('2027-01-05T16:00:00+07:00'); var tanpa = function () { return aturUpah().orang.filter(function (o) { return o.nama !== 'Gama'; }); };
  var H1 = susunKaryawan(tanpa(), W); var u1 = upahPada('2026-12-31').jumlah;
  var B = susunKaryawan(aturUpah().orang.map(function (o) { return o.nama === 'Gama' ? Object.assign({}, o, { status: 'berhenti', berhenti: '2027-01-05' }) : o; }), W); var tb = !B.tolak && kirim({ dokumen: B.dokumen }); var u2 = upahPada('2026-12-31').jumlah;
  var R = ritualPenuh(2026, W, HPA); var H2 = susunKaryawan(tanpa(), W); var PU = periksaUlangBuku(2026);
  ok('E-R2 karyawan dengan upah belum dibayar per 31 Des TIDAK boleh dihapus sebelum tutup buku (tutup buku membacanya dari daftar) — tandai berhenti boleh, angka 31 Des tetap; sesudah tutup buku boleh dihapus',
    t && u0 > 0 && /belum dibayar per 31 Des 2026/.test(H1.tolak || '') && u1 === u0 && tb && u2 === u0 && !R.tolak && !H2.tolak && !!PU && PU.semuaSama, J([UB.tolak, u0, H1.tolak, u1, B.tolak, u2, R.tolak, H2.tolak, PU && PU.beda]));
});
coba('S-BERAT', function () { kotak(3);
  terapkanKeCache([BT6('bt6-0', '2026-11-01', [RB6('Timbang Contoh', 4, 50, 200, 0, 12000), RB6('Campur Contoh', 2, 50, 100, 0, 11000), RB6('Batas Contoh', 2, 50, 100, 0, 11500)]),
    BT6('bt6-1', '2026-12-02', [RB6('Timbang Contoh', 10, 50, 497, 497, 12000), RB6('Lebih Contoh', 8, 25, 202, 202, 13000)]),
    BT6('bt6-2', '2026-12-10', [RB6('Campur Contoh', 2, 50, 99, 99, 11000), RB6('Batas Contoh', 2, 50, 99.6, 99.6, 11500)]), JL6('jl6-5', '2026-12-15', 'Batas Contoh', 2, 100), BT6('bt6-3', '2026-12-20', [RB6('Timbang Contoh', 6, 50, 298.8, 298.8, 12000)]),
    BT6('bt6-4', '2027-01-03', [RB6('Timbang Contoh', 2, 50, 101, 101, 12000)]),
    JL6('jl6-1', '2026-12-05', 'Timbang Contoh', 4, 200), JL6('jl6-2', '2026-12-22', 'Timbang Contoh', 3, 149.1), JL6('jl6-3', '2026-12-23', 'Campur Contoh', 1, 50), JL6('jl6-4', '2027-01-04', 'Timbang Contoh', 1, 49.7),
    { koleksi: 'katalogHargaKarung', data: { id: 'Timbang Contoh', merk: 'Timbang Contoh', hargaPerKg: 13000 } }, { koleksi: 'katalogHargaKarung', data: { id: 'Campur Contoh', merk: 'Campur Contoh', hargaPerKg: 12000 } },
    { koleksi: 'katalogHargaKarung', data: { id: 'Lebih Contoh', merk: 'Lebih Contoh', hargaPerKg: 14000 } }]);
  putusSemua(); W = jam('2027-01-05T10:00:00+07:00'); var kini = new Date(__KINI);
  var sk = function (m) { var x = hitungStokKarungPerMerk()[m]; return x ? Math.round(x.sisaKg * 1000) / 1000 : null; };
  ok('S-BERAT kotak (tangan): 5 Jan Timbang Contoh 698 kg, Campur Contoh 149 kg, Lebih Contoh 202 kg; karung berikutnya 49,7 / 50 / 25,25 kg; rak Timbang 14 karung (300 + 300 + 100 kg nota ÷ 50), Campur 3, Lebih 8 (isi 25)',
    sk('Timbang Contoh') === 698 && sk('Campur Contoh') === 149 && sk('Lebih Contoh') === 202 && baKgKarung('Timbang Contoh', 50, 1, 0) === 49.7 && baKgKarung('Campur Contoh', 50, 1, 0) === 50 && baKgKarung('Lebih Contoh', 25, 1, 0) === 25.25
    && baMaksKarung('Timbang Contoh', 50, 0) === 14 && baMaksKarung('Campur Contoh', 50, 0) === 3 && baMaksKarung('Lebih Contoh', 25, 0) === 8 && baKgKarung('Timbang Contoh', 50, 7, 0) === 348 && baKgKarung('Timbang Contoh', 50, 13, 0) === 647.5
    && baKgKarung('Campur Contoh', 50, 2, 0) === 99.5, J([sk('Timbang Contoh'), sk('Campur Contoh'), sk('Lebih Contoh'), baKgKarung('Timbang Contoh', 50, 1, 0), baMaksKarung('Timbang Contoh', 50, 0), baKgKarung('Timbang Contoh', 50, 7, 0)]));
  var dk = function (seg) { return (seg || []).map(function (p) { return [Math.round(p.kg * 1000) / 1000, Math.round(p.faktor * 1e6) / 1e6, p.dari]; }); };
  ok('S-BERAT baSisaPada (tangan, 31 Des): Timbang = 347,9 kg kedatangan 2 Des (0,994) + 298,8 kg 20 Des (0,996) — kedatangan 3 Jan & nota 4 Jan TIDAK ikut; Campur = 50 kg lama (1) + 99 kg (0,99); Lebih = 202 kg (1,01); Angsa null; sisa melebihi jejeran berfaktor kedatangan pertama (digabung)',
    J(dk(baSisaPada('Timbang Contoh', '2026-12-31', 646.7))) === J([[347.9, 0.994, '2026-12-02'], [298.8, 0.996, '2026-12-20']]) && J(dk(baSisaPada('Campur Contoh', '2026-12-31', 149))) === J([[50, 1, '2026-11-01'], [99, 0.99, '2026-12-10']])
    && J(dk(baSisaPada('Lebih Contoh', '2026-12-31', 202))) === J([[202, 1.01, '2026-12-02']]) && baSisaPada('Angsa', '2026-12-31', 500) === null && J(dk(baSisaPada('Lebih Contoh', '2026-12-31', 210))) === J([[210, 1.01, '2026-12-02']])
    && baSisaPada('Timbang Contoh', '2026-12-31', 0) === null && baSisaPada('Timbang Contoh', '2026-12-31', 150) !== null
    && J(dk(baSisaPada('Batas Contoh', '2026-12-31', 99.6))) === J([[99.6, 0.996, '2026-12-10']]) && baSisaPada('Batas Contoh', '2026-12-31', 99.6)[0].keluar === 1 && !('keluar' in baSisaPada('Timbang Contoh', '2026-12-31', 646.7)[0])
    && baKgKembali('Batas Contoh', 50, 1) === 50 && baKgKembali('Timbang Contoh', 50, 1) === 49.7,
    J([dk(baSisaPada('Timbang Contoh', '2026-12-31', 646.7)), dk(baSisaPada('Campur Contoh', '2026-12-31', 149)), dk(baSisaPada('Lebih Contoh', '2026-12-31', 202))]));
  var A = potretSiap(kini), BA0 = potretBerat();
  var R = ritualPenuh(2026, W, HPA); ok('S-BERAT ritual penuh diterima (kunci, semua kiriman, arsip habis)', !R.tolak && arsipBuku(2026).n === 0, R.tolak);
  var B = potretSiap(kini), BA1 = potretBerat(); var PU = periksaUlangBuku(2026);
  ok('S-BERAT periksa ulang dari mesin: semua baris sama persis', !!PU && PU.semuaSama, PU && J(PU.beda));
  var tanda = ambilSemuaBatch().filter(function (x) { return x.tutupBuku && x.penandaBuku; })[0] || { merkList: [] }; var rb = function (m) { return tanda.merkList.filter(function (x) { return x.merk === m; }); };
  var utamaB = function (m) { return rb(m).filter(function (x) { return x.totalKg > 0; })[0] || {}; };
  ok('S-BERAT baris pembuka (tangan): Timbang 646,7 kg membawa beratAsli [347,9 kg 2 Des ×0,994; 298,8 kg 20 Des ×0,996]; Campur [50 kg ×1; 99 kg ×0,99]; Lebih (karung 25 kg) [202 kg ×1,01]; kg, karung & modal baris tetap, rupiah = kg × modal APA ADANYA (owner 25 Nov, tanpa pembulatan)',
    Math.abs(utamaB('Timbang Contoh').totalKg - 646.7) < 1e-6 && utamaB('Timbang Contoh').jumlahKarung === 12 && J(dk(utamaB('Timbang Contoh').beratAsli)) === J([[347.9, 0.994, '2026-12-02'], [298.8, 0.996, '2026-12-20']])
    && J(dk(utamaB('Campur Contoh').beratAsli)) === J([[50, 1, '2026-11-01'], [99, 0.99, '2026-12-10']]) && utamaB('Lebih Contoh').beratKarung === 25 && J(dk(utamaB('Lebih Contoh').beratAsli)) === J([[202, 1.01, '2026-12-02']])
    && utamaB('Timbang Contoh').subtotalHarga === utamaB('Timbang Contoh').totalKg * utamaB('Timbang Contoh').hargaPerKg && rb('Timbang Contoh').filter(function (x) { return x.totalKg > 0; }).length === 1
    && J(dk(utamaB('Batas Contoh').beratAsli)) === J([[99.6, 0.996, '2026-12-10']]) && utamaB('Batas Contoh').beratAsli[0].keluar === 1 && baKgKembali('Batas Contoh', 50, 1) === 50, J(tanda.merkList.filter(function (x) { return /Contoh/.test(x.merk); })));
  var kunciBaku = J(['merk', 'satuan', 'beratKarung', 'jumlahKarung', 'totalKg', 'hargaPerKg', 'subtotalHarga']);
  // paket E (SBW-2, 3 Des 2026): satu kolom baru — tanggalAsal (lapisan umur yang tersisa 31 Des) di baris pertama buku bersisa; kolom lain persis seperti dulu
  ok('S-BERAT buku TANPA kedatangan ikut timbang (Angsa & semua buku kotak): baris pembuka tanpa kolom beratAsli — kolomnya persis seperti dulu + tanggalAsal (SBW-2)', tanda.merkList.filter(function (x) { return !/Contoh/.test(x.merk) || x.totalKg === 0; }).every(function (x) { return !('beratAsli' in x); })
    && utamaB('Angsa').merk === 'Angsa' && J(Object.keys(utamaB('Angsa')).filter(function (k) { return k !== 'tanggalAsal'; })) === kunciBaku && Array.isArray(utamaB('Angsa').tanggalAsal) && utamaB('Angsa').tanggalAsal.length > 0, J(utamaB('Angsa')));
  ok('S-BERAT berat asli sebelum = sesudah ritual (karung berikutnya, n karung ½ demi ½, langit-langit, retur tanpa nota, tumpukan gudang) untuk Timbang, Campur, Lebih, Angsa', bedaObj(BA0, BA1).length === 0, J(bedaObj(BA0, BA1)));
  ok('S-BERAT rak Jual & 12 baris sebelum = sesudah (sisa karung Timbang tetap 14, bukan 13,5)', bedaObj(A.chip, B.chip).length === 0 && bedaObj(A.baris, B.baris).length === 0 && /\|14$/.test(B.chip['karung|Timbang Contoh|50'] || ''), J([bedaObj(A.chip, B.chip), B.chip['karung|Timbang Contoh|50']]));
  // tahun berikutnya: potongan pembuka ikut dipotong lagi (FIFO berlanjut; tanggal kedatangan asal terbawa)
  ok('S-BERAT tutup buku 2027 kelak (tangan): sisa 698 kg = 298,2 kg kedatangan 2 Des 2026 + 298,8 kg 20 Des 2026 + 101 kg 3 Jan 2027 (×1,01) — potongan pembuka ikut terpotong lagi',
    J(dk(baSisaPada('Timbang Contoh', '2027-12-31', 698))) === J([[298.2, 0.994, '2026-12-02'], [298.8, 0.996, '2026-12-20'], [101, 1.01, '2027-01-03']]), J(dk(baSisaPada('Timbang Contoh', '2027-12-31', 698))));
  // dokumen pembuka yang dirusak (Σ potongan ≠ totalKg / bukan batch tutup buku) tidak dipakai → satu lapisan biasa (faktor 1), bukan angka karangan
  var salin = JSON.parse(J(tanda)); salin.merkList.forEach(function (x) { if (x.merk === 'Timbang Contoh' && x.beratAsli) x.beratAsli[0].kg += 5; });
  var lapRusak = denganCacheSementara([{ koleksi: 'batchMasuk', data: salin }], function () { return J((baLapisan()['Timbang Contoh'] || []).map(function (l) { return [l.kg, l.faktor]; })); });
  var bukanTB = JSON.parse(J(tanda)); delete bukanTB.tutupBuku; var lapBukan = denganCacheSementara([{ koleksi: 'batchMasuk', data: bukanTB }], function () { return baLapisan()['Timbang Contoh'][0].faktor; });
  ok('S-BERAT potongan pembuka yang tidak cocok dengan kg barisnya (atau di batch yang bukan saldo pembuka) diabaikan → satu lapisan faktor 1', /^\[\[646\.\d+,1\]/.test(lapRusak) && lapBukan === 1, J([lapRusak, lapBukan])); });

// ---- MODAL FIFO MENYEBERANG TAHUN (owner 25 Nov 2026: "bangun per kedatangan" + "simpan apa adanya"): saklar FIFO MENYALA (mulai 1 Nov), nota & kedatangan Januari
// SEBELUM ritual. Tangan (kotak pasir):
//   5 Nov batch bongkar Rp7.000: Lapis 4 karung 200 kg @11.000 + Tunggal 7 karung 350 kg @11.000 → bongkar dibagi per kg → modal 11.012,7272…/kg keduanya.
//   Lapis: 3 Des 300 kg @11.500 · 20 Des 200 kg @12.500 + bongkar Rp3.001 (12.515,005/kg) · terjual 10 Des 150 kg → sisa 31 Des 550 kg = 50 kg @11.012,73 + 300 @11.500
//          + 200 @12.515,005 = Rp6.503.637,36 → TIGA baris pembuka, karung 11 di baris pertama. Januari: 2 Jan jual 80 kg (50 kg @11.012,73 + 30 @11.500),
//          3 Jan datang 100 kg @13.000, 4 Jan jual 25 kg → 5 Jan sisa 245 @11.500 + 200 @12.515,005 + 100 @13.000 = Rp6.620.501 (cara lama satu baris rata-rata:
//          445 × 11.824,79 + 1.300.000 = Rp6.561.034 → beda ±Rp59 rb).
//   Tunggal: terjual 12 Des 100 kg → sisa 250 kg × 11.012,7272… = Rp2.753.181,82 (cara lama dibulatkan 2.753.182); 2 Jan jual 1 karung 50 kg → 200 kg
//          = Rp2.202.545,45 → 2.202.545 (cara lama 200 × 2.753.182 ÷ 250 = 2.202.545,6 → 2.202.546: loncat Rp1).
//   Silang (berat & modal beda batas): 6 Nov 2 karung ditimbang 99 kg, uang 1.089.000 (modal 11.000, ×0,99) · 4 Des 2 karung 100 kg @11.000 (×1) · 21 Des 2 karung
//          100 kg @11.500 (×1) → irisan modal [199 kg @11.000, 100 kg @11.500]; potongan berat [99 ×0,99 · 200 ×1] → baris 1 [99 ×0,99 + 100 ×1], baris 2 [100 ×1];
//          3 Jan jual 1 karung = 49,5 kg asli.
var BM7 = function (id, tgl, bongkar, rows) { return { koleksi: 'batchMasuk', data: { id: id, tanggal: tgl, jam: '08:00', pemasok: 'PEMASOK CONTOH', caraBayar: 'tunai', biayaBongkar: bongkar, merkList: rows } }; };
var RM7 = function (merk, n, kgT, harga) { var r = { merk: merk, satuan: 'karung', beratKarung: 50, jumlahKarung: n, totalKg: kgT || n * 50, hargaPerKg: harga, subtotalHarga: n * 50 * harga }; if (kgT) r.kgTerima = kgT; return r; };
var MEREK7 = ['Lapis Contoh', 'Tunggal Contoh', 'Silang Contoh'];
function potretModal(h) { var K = ingatStokKarung(h), o = {}; MEREK7.concat(['Angsa']).forEach(function (m) { var s = K[m] || {}; o[m] = J([Math.round((s.sisaKg || 0) * 1000) / 1000, Math.round((s.sisaKg || 0) * (s.hppTerakhirPerKg || 0)),
  Math.round(hppKeluar(s, 50) * 1e4) / 1e4, Math.round(hppKeluar(s, 120) * 1e4) / 1e4, baKgKarung(m, 50, 1, 0), baKgKarung(m, 50, 2, 0)]); }); return o; }
coba('S-MODAL', function () { kotak(3);
  terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'catatStok', modalFifoMulai: '2026-11-01' } },
    BM7('bm7-1', '2026-11-05', 7000, [RM7('Lapis Contoh', 4, 0, 11000), RM7('Tunggal Contoh', 7, 0, 11000)]), BM7('bm7-2', '2026-11-06', 0, [RM7('Silang Contoh', 2, 99, 10890)]),
    BM7('bm7-3', '2026-12-03', 0, [RM7('Lapis Contoh', 6, 0, 11500)]), BM7('bm7-4', '2026-12-04', 0, [RM7('Silang Contoh', 2, 0, 11000)]),
    BM7('bm7-5', '2026-12-20', 3001, [RM7('Lapis Contoh', 4, 0, 12500)]), BM7('bm7-6', '2026-12-21', 0, [RM7('Silang Contoh', 2, 0, 11500)]),
    JL6('jl7-1', '2026-12-10', 'Lapis Contoh', 3, 150), JL6('jl7-2', '2026-12-12', 'Tunggal Contoh', 2, 100),
    JL6('jl7-3', '2027-01-02', 'Lapis Contoh', 1.6, 80), JL6('jl7-4', '2027-01-02', 'Tunggal Contoh', 1, 50), BM7('bm7-7', '2027-01-03', 0, [RM7('Lapis Contoh', 2, 0, 13000)]),
    JL6('jl7-5', '2027-01-03', 'Silang Contoh', 1, 49.5), JL6('jl7-6', '2027-01-04', 'Lapis Contoh', 0.5, 25)]);
  putusSemua(); W = jam('2027-01-05T10:00:00+07:00'); var kini = new Date(__KINI); var c = '2026-12-31';
  var S31 = hitungStokKarungPerMerk(c); var h1 = (2200000 + 200 / 550 * 7000) / 200, h3 = (2500000 + 3001) / 200;
  var ir = function (m) { return (bkIrisanModal(S31[m]) || []).map(function (s) { return [Math.round(s.kg * 1000) / 1000, Math.round(s.harga * 1e4) / 1e4, Math.round(s.rp * 100) / 100]; }); };
  ok('S-MODAL irisan modal 31 Des (tangan): Lapis [50 kg @11.012,7273 · 300 @11.500 · 200 @12.515,005]; Silang [199 @11.000 · 100 @11.500]; Tunggal satu modal (null); saklar mati / wadah / tanpa lapisan = null',
    J(ir('Lapis Contoh')) === J([[50, 11012.7273, 550636.36], [300, 11500, 3450000], [200, 12515.005, 2503001]]) && J(ir('Silang Contoh')) === J([[199, 11000, 2189000], [100, 11500, 1150000]])
    && bkIrisanModal(S31['Tunggal Contoh']) === null && bkIrisanModal(Object.assign({}, S31['Lapis Contoh'], { metode: undefined })) === null && bkIrisanModal(null) === null
    && Math.abs(S31['Lapis Contoh'].sisaKg * S31['Lapis Contoh'].hppTerakhirPerKg - (50 * h1 + 300 * 11500 + 200 * h3)) < 1e-6, J([ir('Lapis Contoh'), ir('Silang Contoh')]));
  // sisa melebihi jejeran (retur / opname lebih: posKeluar < 0) = lapisan pertama, seperti mfIrisan; potongan berat dibagi ke irisan, `keluar` hanya potongan pertama
  var irL = bkIrisanModal({ metode: 'fifo', sisaKg: 130, posKeluar: -30, lapisan: [{ kg: 50, harga: 10 }, { kg: 50, harga: 20 }] });
  var pbL = bkPotongBerat([{ kg: 60 }, { kg: 40 }], [{ kg: 30, faktor: 0.99, dari: 'a', keluar: 1 }, { kg: 70, faktor: 1, dari: 'b' }]);
  ok('S-MODAL irisan (tangan): sisa 130 kg dari jejeran 100 kg → [80 kg @10 = 800, 50 @20 = 1.000]; berat [30 ×0,99 (keluar 1) + 70 ×1] ke irisan 60 / 40 → [30 ×0,99 keluar 1, 30 ×1] dan [40 ×1]',
    J(irL) === J([{ kg: 80, harga: 10, rp: 800 }, { kg: 50, harga: 20, rp: 1000 }]) && J(pbL) === J([[{ kg: 30, faktor: 0.99, dari: 'a', keluar: 1 }, { kg: 30, faktor: 1, dari: 'b' }], [{ kg: 40, faktor: 1, dari: 'b' }]]), J([irL, pbL]));
  // langkah 4 & kartu pemeriksaan: rupiah beras dari dokumen pembuka dijumlah per MEREK lalu dibulatkan (cara barisBuku); baris minus bernilai 0 (A5)
  var SDP = sesudahDariPembuka({ dokumen: [{ koleksi: 'batchMasuk', data: { merkList: [{ merk: 'A', totalKg: 5, subtotalHarga: 50.3 }, { merk: 'A', totalKg: 5, subtotalHarga: 50.3 }, { merk: 'B', totalKg: 10, subtotalHarga: 100.3 },
    { merk: 'C', totalKg: 0, subtotalHarga: 0 }, { merk: 'D', totalKg: -2, subtotalHarga: -30.4 }] } }], upah: null }, { kasAda: false, K: {} });
  ok('S-MODAL rupiah beras dari dokumen pembuka (tangan): A 50,3 + 50,3 → 101, B 100,3 → 100, minus 0 → 201 (bukan 200,9)', SDP.beras === 201, SDP.beras);
  var A = potretSiap(kini), M0 = potretModal(hariIniIso(kini));
  ok('S-MODAL sebelum ritual (tangan, 5 Jan): Lapis 545 kg Rp6.620.501, modal 50 kg berikutnya 575.000; Tunggal 200 kg Rp2.202.545; Silang 249,5 kg, karung berikutnya 49,5 kg, dua karung 99,5',
    JSON.parse(M0['Lapis Contoh'])[0] === 545 && JSON.parse(M0['Lapis Contoh'])[1] === 6620501 && JSON.parse(M0['Lapis Contoh'])[2] === 575000 && JSON.parse(M0['Tunggal Contoh'])[1] === 2202545
    && JSON.parse(M0['Silang Contoh'])[0] === 249.5 && JSON.parse(M0['Silang Contoh'])[4] === 49.5 && JSON.parse(M0['Silang Contoh'])[5] === 99.5, J(M0));
  var R = ritualPenuh(2026, W, HPA); ok('S-MODAL ritual penuh diterima; langkah 4 (31 Des dari dokumen pembuka) semua baris sama', !R.tolak && arsipBuku(2026).n === 0 && R.banding && R.banding.semuaSama, R.tolak || (R.banding && R.banding.ringkas));
  var PU = periksaUlangBuku(2026); ok('S-MODAL periksa ulang dari mesin: semua baris SAMA walau ada nota & kedatangan Januari sebelum ritual', !!PU && PU.semuaSama, PU && J(PU.beda));
  var B = potretSiap(kini), M1 = potretModal(hariIniIso(kini));
  ok('S-MODAL sesudah = sebelum per merek: kg, rupiah, modal 50 & 120 kg berikutnya (FIFO menyeberang tahun), berat asli karung berikutnya; 12 baris & rak Jual', bedaObj(M0, M1).length === 0 && bedaObj(A.baris, B.baris).length === 0 && bedaObj(A.chip, B.chip).length === 0, J([bedaObj(M0, M1), bedaObj(A.baris, B.baris), bedaObj(A.chip, B.chip)]));
  var tanda = ambilSemuaBatch().filter(function (x) { return x.tutupBuku && x.penandaBuku; })[0] || { merkList: [] }; var rb = function (m) { return tanda.merkList.filter(function (x) { return x.merk === m && x.totalKg > 0; }); };
  var avgL = S31['Lapis Contoh'].hppTerakhirPerKg;
  ok('S-MODAL baris pembuka Lapis (tangan): 3 baris berurutan 50 / 300 / 200 kg, rupiah apa adanya (550.636,36 · 3.450.000 · 2.503.001, Σ dibulatkan = 6.503.637), karung 11 di baris pertama saja, hargaPerKg = rata-rata buku di semua baris, tanpa beratAsli',
    J(rb('Lapis Contoh').map(function (x) { return [Math.round(x.totalKg * 1000) / 1000, Math.round(x.subtotalHarga * 100) / 100, x.jumlahKarung, x.hargaPerKg === avgL, 'beratAsli' in x]; })) === J([[50, 550636.36, 11, true, false], [300, 3450000, 0, true, false], [200, 2503001, 0, true, false]])
    && Math.round(rb('Lapis Contoh').reduce(function (a, x) { return a + x.subtotalHarga; }, 0)) === 6503637, J(rb('Lapis Contoh')));
  ok('S-MODAL baris pembuka Tunggal (tangan): SATU baris 250 kg, rupiah 2.753.181,82 apa adanya (bukan 2.753.182)', rb('Tunggal Contoh').length === 1 && Math.round(rb('Tunggal Contoh')[0].subtotalHarga * 100) === 275318182 && rb('Tunggal Contoh')[0].jumlahKarung === 5, J(rb('Tunggal Contoh')));
  var dk = function (seg) { return (seg || []).map(function (p) { return [Math.round(p.kg * 1000) / 1000, Math.round(p.faktor * 1e6) / 1e6, p.dari]; }); };
  ok('S-MODAL baris pembuka Silang (tangan): [199 kg, berat 99 ×0,99 6 Nov + 100 ×1 4 Des] dan [100 kg, berat 100 ×1]; Σ potongan = kg baris',
    J(rb('Silang Contoh').map(function (x) { return [Math.round(x.totalKg * 1000) / 1000, dk(x.beratAsli)]; })) === J([[199, [[99, 0.99, '2026-11-06'], [100, 1, '2026-12-04']]], [100, [[100, 1, '2026-12-04']]]])
    && rb('Silang Contoh').every(function (x) { return Math.abs(x.beratAsli.reduce(function (a, p) { return a + p.kg; }, 0) - x.totalKg) < 1e-9; }), J(rb('Silang Contoh')));
  var RP7 = acara(2026) && acara(2026).pembukaRingkas ? acara(2026).pembukaRingkas.beras.filter(function (r) { return MEREK7.indexOf(r.merk) >= 0; }).map(function (r) { return [r.merk, r.kg]; }).sort() : null;
  ok('S-MODAL ringkasan pembuka di berita acara: satu baris per buku (Lapis 550, Tunggal 250, Silang 299), bukan per irisan', J(RP7) === J([['Lapis Contoh', 550], ['Silang Contoh', 299], ['Tunggal Contoh', 250]]), J(RP7));
  // tanpa nota Januari: dokumen yang sama, sesudah = sebelum juga pada 31 Des (langkah 4 sudah) — dan buku FIFO tanpa irisan (Angsa kotak) tetap satu baris
  ok('S-MODAL buku kotak lain (Angsa) tetap satu baris pembuka', tanda.merkList.filter(function (x) { return x.merk === 'Angsa' && x.totalKg > 0; }).length === 1, J(tanda.merkList.filter(function (x) { return x.merk === 'Angsa'; }))); });

// ---- A5 · stok minus, kemasan minus, kelebihan bayar pelanggan, kelebihan bayar ke pemasok per 31 Des
coba('S-A5', function () { kotak(3);
  terapkanKeCache([
    { koleksi: 'produksiKemasan', data: { id: 'sm-p1', tanggal: '2026-12-01', jam: '09:00', namaProduk: 'Kemasan Contoh', ukuranKemasan: 5, jumlahUnit: 1, hppPerUnit: 65000, kgDipakai: 5, merkSumber: 'Angsa' } },
    { koleksi: 'penjualan', data: { id: 'sm-k1', tanggal: '2026-12-20', jam: '10:00', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kemasan Contoh', ukuranKemasan: 5, jumlahUnit: 3, totalKg: 15, hargaTotal: 210000, hppTotalSaatJual: 195000 } },
    { koleksi: 'penjualan', data: { id: 'sm-k2', tanggal: '2026-12-20', jam: '11:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'IR64 Apex', totalKg: 500, beratKarungAcuan: 50, jumlahKarung: 10, hargaTotal: 7000000, hppTotalSaatJual: 7000000 } },
    { koleksi: 'piutangMutasi', data: { id: 'sm-pm1', tipe: 'bayar', namaPelanggan: 'Pembeli Lebih Contoh', nominal: 50000, tanggal: '2026-12-21', jam: '10:00', caraBayar: 'Tunai' } },
    { koleksi: 'utangPemasokMutasi', data: { id: 'sm-up1', tipe: 'bayar', pemasok: 'RODA CONTOH', nominal: 25000000, tanggal: '2026-12-22', jam: '10:00' } }]);
  putusSemua(); W = jam('2027-01-05T10:00:00+07:00'); var G = gerbangBuku(2026, new Date(__KINI), {}, {}); var g6 = G.daftar.filter(function (g) { return g.id === 'g6'; })[0]; var teks = (g6.rincian || []).map(function (x) { return x.teks + ' — ' + x.jalan; }).join(' | ');
  ok('A5 g6 MEMBLOKIR dengan kalimat toko per buku/nama & jalan beresnya: beras minus (opname), kemasan minus, kelebihan bayar pelanggan, bayar ke pemasok lebih', !g6.ok && !g6.bisaLewati && /Buku IR64 Apex minus 40 kg/.test(teks) && /Cocokkan/.test(teks) && /Kemasan Contoh 5 kg minus 2 kantong/.test(teks) && /Pembeli Lebih Contoh/.test(teks) && /Bayar ke RODA CONTOH lebih Rp5\.000\.000/.test(teks) && /catat bon/.test(teks), teks);
  ok('A5 susunKunci menolak (pintu masuk)', /Tidak ada stok minus/.test(susunKunci(2026, D, W).tolak || ''), susunKunci(2026, D, W).tolak);
  var SB = barisTahun(2026); var BD = bandingBuku(SB, sesudahDariPembuka(pembukaBuku(2026, W), SB)); var beda = BD.beda.map(function (b) { return b.id; });
  ok('A5 baris pembanding tidak lagi buta minus: beras, kemasan, piutang (dibayar LEBIH), utang pemasok (dibayar LEBIH) berbeda sebelum/sesudah', ['beras', 'kemasan', 'piutang', 'utangP'].every(function (k) { return beda.indexOf(k) >= 0; }) && SB.utang[0].n === -5000000 && /dibayar LEBIH/.test(SB.utang[0].nama) && /MINUS/.test(SB.harta[1].nama), J([beda, SB.utang[0], SB.harta[1]])); });

// ---- A10 (gladi ulang 23 Nov 2026, keputusan owner K-A & K-C): pesanan ber-uang muka yang belum jadi nota & titipan uang tablet yang menunggu MENAHAN ritual.
// Uang muka tidak menyeberang tahun (pembayarannya ikut arsip, pesanannya yang masih berjalan tidak → nota Januari tidak terpotong, pemesan ditagih dua kali);
// titipan 2026 yang disetujui sesudah ritual = uang keluar bertanggal 2026 (catatan susulan). Dulu g6 menyuruh "kembalikan uangnya" untuk uang muka.
coba('S-A10', function () { kotak(3);
  terapkanKeCache([
    { koleksi: 'pesanan', data: { id: 'um-ps1', tanggal: '2026-12-28', jam: '10:00', namaPelanggan: 'Pemesan Contoh', status: 'dipesan', isi: '2 karung Angsa 50 kg', baris: [] } },
    { koleksi: 'piutangMutasi', data: { id: 'um-dp1', tipe: 'bayar', namaPelanggan: 'Pemesan Contoh', nominal: 500000, tanggal: '2026-12-28', jam: '10:05', caraBayar: 'Tunai', untukPesanan: 'um-ps1' } },
    { koleksi: 'persetujuan', data: { id: 'um-tt1', tindakan: 'uangKeluar', status: 'menunggu', tanggal: '2026-12-31', jam: '20:00', dari: 'Penjaga Contoh', nominal: 25000, teks: 'Beli plastik' } }]);
  putusSemua(); W = jam('2027-01-05T10:00:00+07:00'); var G = gerbangBuku(2026, new Date(__KINI), {}, {}); var g = function (id) { return G.daftar.filter(function (x) { return x.id === id; })[0]; };
  var g6 = g('g6'), g8 = g('g8'), g9 = g('g9'); var t6 = (g6.rincian || []).map(function (x) { return x.teks + ' — ' + x.jalan; }).join(' | ');
  ok('A10 g8 MEMBLOKIR pesanan ber-uang muka yang belum jadi nota (nama, rupiah, tanggal pesanan, jalan Jual › Pesanan)', !!g8 && !g8.ok && !g8.bisaLewati && /Pemesan Contoh Rp500\.000 \(pesanan 28 Des/.test(g8.ket) && /Jual › Pesanan/.test(g8.aksi), J(g8));
  ok('A10 g6: kelebihan yang lahir dari uang muka diberi jalan pesanan, bukan "kembalikan uangnya"', !g6.ok && /Pemesan Contoh/.test(t6) && /uang muka pesanan yang belum jadi nota/.test(t6) && !/Pemesan Contoh[^|]*kembalikan uangnya/.test(t6), t6);
  ok('A10 g9 MEMBLOKIR titipan uang tablet bertanggal 2026 yang menunggu (tanggal, peminta, rupiah)', !!g9 && !g9.ok && !g9.bisaLewati && /31 Des/.test(g9.ket) && /Penjaga Contoh/.test(g9.ket) && /Rp25\.000/.test(g9.ket), J(g9));
  var tk = susunKunci(2026, D, W).tolak || ''; ok('A10 susunKunci menolak keduanya (pintu masuk, bukan hanya layar)', /pesanan ber-uang muka/.test(tk) && /titipan uang tablet/.test(tk), tk);
  // pesanan jadi nota & titipan diputus → lolos; titipan & uang muka bertanggal Januari tidak menahan ritual 2026
  terapkanKeCache([{ koleksi: 'pesanan', data: { id: 'um-ps1', tanggal: '2026-12-28', jam: '10:00', namaPelanggan: 'Pemesan Contoh', status: 'dibayar', isi: '2 karung Angsa 50 kg', baris: [] } },
    { koleksi: 'persetujuan', data: { id: 'um-tt1', tindakan: 'uangKeluar', status: 'ditolak', tanggal: '2026-12-31', jam: '20:00', dari: 'Penjaga Contoh', nominal: 25000 } },
    { koleksi: 'persetujuan', data: { id: 'um-tt2', tindakan: 'uangKeluar', status: 'menunggu', tanggal: '2027-01-02', jam: '08:00', dari: 'Penjaga Contoh', nominal: 10000 } },
    { koleksi: 'pesanan', data: { id: 'um-ps2', tanggal: '2027-01-02', jam: '09:00', namaPelanggan: 'Pemesan Januari', status: 'dipesan', isi: '1 karung', baris: [] } },
    { koleksi: 'piutangMutasi', data: { id: 'um-dp2', tipe: 'bayar', namaPelanggan: 'Pemesan Januari', nominal: 100000, tanggal: '2027-01-02', jam: '09:05', caraBayar: 'Tunai', untukPesanan: 'um-ps2' } }]);
  G = gerbangBuku(2026, new Date(__KINI), {}, {}); ok('A10 sudah jadi nota & diputus → g8 & g9 lolos; titipan & uang muka Januari tidak menahan', g('g8').ok && g('g9').ok, J([g('g8'), g('g9')])); });

// ---- A8 · perkiraan kuota Firestore & jam reset
coba('S-A8', function () { kotak(40); W = jam('2026-12-20T10:00:00+07:00'); var Q = perkiraanKuota(2026, new Date(__KINI));
  ok('A8 perkiraan untuk 1 Jan 2027 sesudah reset 15.00 WIB: tulis ≥ 2×saldo pembuka + arsip, hapus = arsip, baca ≥ satu muat penuh; batal ≥ 2×arsip baca; kalimat saran jam, Console', Q.rencana === '2027-01-01' && Q.jamReset === 15 && Q.ritual.tulis >= 2 * Q.nPembuka + Q.nArsip && Q.ritual.hapus === Q.nArsip && Q.ritual.baca >= Q.muat && Q.batal.baca >= 2 * Q.nArsip
    && /15\.00 WIB/.test(Q.kalimat[0]) && /Muat dalam kuota/.test(Q.kalimat[1]) && /Console/.test(Q.kalimat[3]) && !Q.lewat && !Q.mepet, J(Q));
  // sanggahan paket A: hari pergantian — tengah malam Minggu ke-2 Maret masih PST (15.00 WIB), tengah malam Minggu ke-1 November masih PDT (14.00 WIB)
  var JR = [['2027-07-01', 14], ['2027-01-01', 15], ['2026-10-31', 14], ['2026-11-01', 14], ['2026-11-02', 15], ['2027-03-13', 15], ['2027-03-14', 15], ['2027-03-15', 14], ['2027-11-07', 14], ['2027-11-08', 15]];
  var jr = JR.map(function (x) { return jamResetKuota(x[0]); }); var I0 = Intl.DateTimeFormat; var jr0;
  try { Intl.DateTimeFormat = function () { throw new RangeError('tanpa data zona (uji)'); }; jr0 = JR.map(function (x) { return jamResetKuota(x[0]); }); } finally { Intl.DateTimeFormat = I0; }
  ok('A8 jam reset kuota dari zona America/Los_Angeles: 14.00 WIB selama musim panas AS, 15.00 WIB selainnya — juga di hari pergantian (8 Mar/14 Mar Minggu ke-2 → 15.00, 1 Nov/7 Nov Minggu ke-1 → 14.00)',
    JR.every(function (x, i) { return jr[i] === x[1]; }), J(JR.map(function (x, i) { return x[0] + ' ' + jr[i] + '/' + x[1]; })));
  ok('A8 jam reset kuota di peramban tanpa data zona (aturan tanggal): sama persis, juga di hari pergantian', JR.every(function (x, i) { return jr0[i] === x[1]; }), J(JR.map(function (x, i) { return x[0] + ' ' + jr0[i] + '/' + x[1]; })));
  var tadi = BATAS_SPARK.tulis; BATAS_SPARK.tulis = Math.max(1, Math.floor(Q.ritual.tulis / 2)); var Q2 = perkiraanKuota(2026, new Date(Date.parse('2027-01-02T16:00:00+07:00')));
  BATAS_SPARK.tulis = Math.ceil(Q.ritual.tulis / 0.9); var Q3 = perkiraanKuota(2026, new Date(Date.parse('2027-01-03T16:00:00+07:00'))); BATAS_SPARK.tulis = tadi;
  ok('A8 peringatan: lewat batas → "TIDAK MUAT … DOBEL"; > 80 % → "MEPET"', Q2.lewat && /TIDAK MUAT/.test(Q2.kalimat[1]) && /DOBEL/.test(Q2.kalimat[1]) && Q3.mepet && !Q3.lewat && /MEPET/.test(Q3.kalimat[1]), J([Q2.kalimat, Q3.kalimat]));
  // audit P2 (C1): sebelum mulai, perangkat lain DITUTUP (bukan sekadar layar mati) sampai pita arsip habis — tiap perangkat yang terbuka membaca sekali muat lagi;
  // sisa baca hari itu = batas Spark − baca ritual (perkiraan); MEPET tidak hanya menyalahkan tulisan toko (1 Jan toko tutup)
  var sisa = BATAS_SPARK.baca - Q.ritual.baca;
  ok('A8 (audit P2) kalimat pertama: TUTUP aplikasi di iPhone/iPad/HP lain sampai pita "Tahun 2026 terkunci dan arsipnya habis"; tiap perangkat yang terbuka membaca ±sekali muat lagi; sisa baca hari itu = batas − baca ritual',
    Q.sisaBaca === sisa && sisa > Q.muat && /Sebelum mulai, TUTUP aplikasi di iPhone\/iPad\/HP lain \(bukan sekadar layar mati\) dan jangan dibuka sampai pita "Tahun 2026 terkunci dan arsipnya habis" muncul/.test(Q.kalimat[0])
    && Q.kalimat[0].indexOf('tiap perangkat yang terbuka membaca ±' + ANGKA(Q.muat) + ' lagi; sisa baca hari itu sesudah ritual ±' + ANGKA(sisa) + '.') >= 0, J([Q.kalimat[0], Q.sisaBaca, sisa, Q.muat]));
  var bacaAsli = BATAS_SPARK.baca, tulisAsli = BATAS_SPARK.tulis;
  try {
    BATAS_SPARK.baca = Q.ritual.baca + Math.max(1, Math.floor(Q.muat / 2)); _kuotaMemo = null; var Q4 = perkiraanKuota(2026, new Date(Date.parse('2026-12-20T10:00:00+07:00')));
    BATAS_SPARK.baca = Q.ritual.baca - 1; _kuotaMemo = null; var Q5 = perkiraanKuota(2026, new Date(Date.parse('2026-12-20T10:00:00+07:00')));
    // sanggahan #121: setahun penuh (tutup buku 2027) bisa BEBERAPA hari kuota — 3× batas tulis; baca 4× batas (hari kuota = batas TERBERAT, bukan tulis saja)
    BATAS_SPARK.baca = bacaAsli; BATAS_SPARK.tulis = Math.ceil(Q.ritual.tulis / 3); _kuotaMemo = null; var Q6 = perkiraanKuota(2026, new Date(Date.parse('2026-12-20T10:00:00+07:00')));
    BATAS_SPARK.tulis = tulisAsli; BATAS_SPARK.baca = Math.ceil(Q.ritual.baca / 4); _kuotaMemo = null; var Q7 = perkiraanKuota(2026, new Date(Date.parse('2026-12-20T10:00:00+07:00')));
  } finally { BATAS_SPARK.baca = bacaAsli; BATAS_SPARK.tulis = tulisAsli; _kuotaMemo = null; }
  ok('A8 (audit P2) sisa baca kurang dari sekali muat → "tidak cukup untuk satu perangkat lagi"; MEPET menyebut perangkat lain yang dibuka, muat ulang, DAN tulisan toko (bukan cuma tulisan toko)',
    Q4.sisaBaca > 0 && Q4.sisaBaca < Q4.muat && Q4.kalimat[0].indexOf('sisa baca hari itu sesudah ritual ±' + ANGKA(Q4.sisaBaca) + ', tidak cukup untuk satu perangkat lagi.') >= 0
    && Q4.mepet && !Q4.lewat && /^MEPET: .*Yang ikut menghabiskan kuota hari itu: tiap perangkat lain yang dibuka \(±[\d.]+ baca sekali buka\), tiap muat ulang aplikasi, dan tulisan toko — tutup semua perangkat lain, jangan muat ulang, kerjakan saat toko tutup\.$/.test(Q4.kalimat[1]), J([Q4.sisaBaca, Q4.muat, Q4.kalimat]));
  ok('A8 (keputusan owner 8 Okt, K11) TIDAK MUAT: tetap mulai 1 Jan 2027; 2 Jan 2027 toko TUTUP sampai sesudah reset (15.00 WIB), Lanjutkan dari perangkat yang sama, tunggu arsip habis; sisa baca "habis oleh ritualnya sendiri"',
    Q5.lewat && Q5.sisaBaca < 0 && /kuota baca hari itu habis oleh ritualnya sendiri\.$/.test(Q5.kalimat[0])
    && Q5.kalimat[1].indexOf('Tetap mulai 1 Jan 2027 (hari lain tidak lebih ringan); 2 Jan 2027 toko TUTUP sampai sesudah pukul 15.00 WIB, lalu ketuk "Lanjutkan" dari perangkat yang sama dan tunggu sampai arsipnya habis.') >= 0
    && Q5.hariKuota === 2 && Q.hariKuota === 1, J(Q5.kalimat));
  var K11N = function (X, n, akhir) { return X.lewat && X.hariKuota === n && X.kalimat[1].indexOf('Tetap mulai 1 Jan 2027 (hari lain tidak lebih ringan); butuh ±' + n + ' hari kuota berturut-turut (sampai ±' + akhir + '): toko TUTUP tiap hari mulai 2 Jan 2027 sampai pita "Tahun 2026 terkunci dan arsipnya habis" muncul — tiap hari sesudah pukul 15.00 WIB ketuk "Lanjutkan" dari perangkat yang sama dan tunggu sampai arsipnya berhenti lagi atau habis.') >= 0
    && X.kalimat[1].indexOf('2 Jan 2027 toko TUTUP sampai sesudah pukul') < 0 && /DOBEL/.test(X.kalimat[1]); };
  ok('A8 (K11 · sanggahan #121) BEBERAPA hari kuota (setahun penuh, tutup buku 2027): 3× batas tulis → ±3 hari (sampai ±3 Jan 2027), toko TUTUP TIAP hari sampai pita arsip habis, Lanjutkan tiap sesudah reset dari perangkat yang sama — bukan "2 Jan toko tutup sampai 15.00" saja',
    K11N(Q6, 3, '3 Jan 2027'), J([Q6.hariKuota, Q6.R, Q6.kalimat[1]]));
  ok('A8 (K11 · sanggahan #121) jumlah hari kuota = batas TERBERAT (baca 4× batas, tulis muat) → ±4 hari (sampai ±4 Jan 2027)', K11N(Q7, 4, '4 Jan 2027'), J([Q7.hariKuota, Q7.R, Q7.kalimat[1]])); });

// ---- A9 · catatan bertanggal 2026 yang mendarat sesudah penanda (karcis HP penjaga yang tertahan offline)
coba('S-A9', function () { kotak(5); W = jam('2027-01-02T16:00:00+07:00'); var R = susunKunci(2026, D, W, HPA); R.kiriman.forEach(kirim); var daftar = arsipBuku(2026).daftar;
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'susul1', tanggal: '2026-12-31', jam: '20:30', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 650000 } }]);
  arsipkanDokumen(2026, daftar); var PA = susunPeriksaArsip(2026, W, HPA, true); if (PA.dokumen) terapkanKeCache(PA.dokumen);
  var S = susulanBuku(); var KM = kemajuanBuku();
  ok('A9 karcis yang masuk di tengah arsip: hasil periksa tetap dibekukan (susulan 1); pita fase selesaikan (BUKAN "lanjutkan arsip" yang akan menyapunya); kalimat & jalan beresnya', !!PA.dokumen && PA.dokumen[0].data.susulan === 1 && !!S && S.n === 1 && S.rupiah === 700000 && !!KM && KM.fase === 'selesaikan' && /SESUDAH tutup buku 2026/.test(KM.teks) && /Jangan dihapus/.test(S.jalan) && /LEBIH/.test(S.jalan), J([PA.dokumen, S && S.teks, KM]));
  var SL = susunSelesai(2026, 'cadangan-sesudah.json', W, false, HPA); ok('A9 selesai butuh ketukan kedua yang menyebut susulan', !!SL.perluYakin && /SESUDAH tutup buku 2026/.test(SL.tolak || ''), J(SL));
  SL = susunSelesai(2026, 'cadangan-sesudah.json', W, true, HPA); if (!SL.tolak) kirim(SL);
  ok('A9 berita acara selesai mencatat susulan; Beranda menyebutnya; catatannya tetap di buku hidup', acara(2026).status === 'selesai' && acara(2026).susulan && acara(2026).susulan.n === 1 && bkPerhatian(new Date(__KINI)).some(function (x) { return /SESUDAH tutup buku 2026/.test(x.teks); }) && ambilPenjualanSemua().some(function (p) { return p.id === 'susul1'; }), J([SL.tolak, acara(2026).susulan]));
  var C = susunCatatSusulan(2026, W); if (!C.tolak) terapkanKeCache(C.dokumen);
  ok('A9 "sudah dicatat": pita hilang, catatannya TIDAK dihapus; karcis susulan berikutnya muncul lagi', !C.tolak && susulanBuku() === null && ambilPenjualanSemua().some(function (p) { return p.id === 'susul1'; })
    && (terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'susul2', tanggal: '2026-12-30', jam: '19:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 700000, hppTotalSaatJual: 650000 } }]), !!susulanBuku() && susulanBuku().n === 1), J(C.tolak)); });

// ---- A9 (sanggahan paket A) · pesanan Desember yang BELUM tuntas saat ritual sengaja tidak diarsip (tbDaftarKoleksi) — dibayar Januari BUKAN susulan;
// pengeluaran yang telat masuk = susulan dengan kalimat pengeluaran (uang KURANG, biaya kurang → laba terlihat lebih besar), bukan kalimat nota
coba('S-A9b', function () { kotak(5);
  var ps = { id: 'ps-des', tanggal: '2026-12-20', jam: '10:00', namaPelanggan: 'Pemesan Contoh', isi: '2 karung contoh', alamat: '', nilaiPerkiraan: 1300000, status: 'dipesan', trxIdJual: null, riwayatStatus: [{ status: 'dipesan', pada: '2026-12-20T03:00:00.000Z' }] };
  terapkanKeCache([{ koleksi: 'pesanan', data: ps }]); W = jam('2027-01-02T16:00:00+07:00'); var R = ritualPenuh(2026, W, HPA); var PA = dokDiCache('pengaturan', 'periksaArsip2026');
  ok('A9 pesanan 20 Des belum tuntas saat ritual: tidak diarsip, dicatat TERTINGGAL di hasil periksa; bukan susulan', !R.tolak && ambilPesanan().some(function (p) { return p.id === 'ps-des'; }) && !!PA && (PA.tertinggal || []).indexOf('pesanan|ps-des') >= 0 && susulanBuku() === null, J([R.tolak, PA && PA.tertinggal]));
  W = jam('2027-01-06T10:00:00+07:00');
  terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'ps-jual', tanggal: '2027-01-06', jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 100, beratKarungAcuan: 50, jumlahKarung: 2, hargaTotal: 1300000, hppTotalSaatJual: 1200000, namaPelanggan: 'Pemesan Contoh', trxId: 't-ps' } },
    { koleksi: 'pesanan', data: Object.assign({}, ps, { status: 'dibayar', trxIdJual: 't-ps', riwayatStatus: ps.riwayatStatus.concat([{ status: 'dibayar', pada: '2027-01-06T03:00:00.000Z' }]) }) }]);
  var KM = kemajuanBuku();
  ok('A9 pesanan itu DIBAYAR 6 Jan (masuk daftar arsip 2026): BUKAN susulan — pita selesaikan tanpa AWAS susulan, Beranda diam', arsipBuku(2026).n === 1 && susulanBuku() === null && !!KM && KM.fase === 'selesaikan' && !/SESUDAH tutup buku/.test(KM.teks) && !bkPerhatian(new Date(__KINI)).some(function (x) { return /SESUDAH tutup buku/.test(x.teks); }), J([arsipBuku(2026).n, susulanBuku() && susulanBuku().teks, KM]));
  var SL = susunSelesai(2026, 'cadangan-sesudah.json', W, false, HPA);
  ok('A9 selesai tanpa ketukan kedua (tidak ada susulan); berita acara mencatat pesanan yang tertinggal', !SL.tolak && !SL.perluYakin && !SL.dokumen[0].data.susulan && (SL.dokumen[0].data.tertinggal || []).indexOf('pesanan|ps-des') >= 0, J(SL.tolak || SL.dokumen[0].data.tertinggal));
  if (!SL.tolak) kirim(SL); terapkanKeCache([{ koleksi: 'pengaturan', hapus: 'periksaArsip2026' }]);
  ok('A9 sesudah selesai, tanpa hasil periksa (mis. tidak tersimpan): pesanan itu tetap bukan susulan — berita acara yang menahannya', acara(2026).status === 'selesai' && susulanBuku() === null, J(susulanBuku() && susulanBuku().teks));
  terapkanKeCache([{ koleksi: 'pengeluaranHarian', data: { id: 'kel-susul', tanggal: '2026-12-30', jam: '18:00', kategori: 'toko', untuk: 'toko', keterangan: 'listrik contoh', nominal: 250000, dari: 'laci' } }]);
  var S = susulanBuku();
  ok('A9 pengeluaran 30 Des yang telat masuk: susulan dengan kalimat PENGELUARAN — uang KURANG, biaya 2026 kurang, laba terlihat lebih besar; tidak menyebut LEBIH / omzet',
    !!S && S.n === 1 && S.rupiahKeluar === 250000 && S.biaya === 250000 && S.rupiah === 0 && /pengeluaran Rp250\.000/.test(S.teks) && /catatan HP/.test(S.teks) && /KURANG/.test(S.jalan) && /Biaya 2026 di berita acara kurang Rp250\.000/.test(S.jalan) && /laba 2026 terlihat lebih besar/.test(S.jalan) && !/LEBIH/.test(S.jalan) && !/Omzet/.test(S.jalan) && /pajak 2026/.test(S.jalan), J(S && [S.teks, S.jalan])); });

// ---- A4 (sanggahan paket A) · saldo pembuka modal owner bertanggal 31 Des BUKAN gerakan uang 2026: bukan ambil pribadi Desember, bukan setoran/penarikan di buku
// owner (juga bukan bukti setoran), tidak tampil di buku kas 31 Des. Modal MINUS (tarik lebih dari setor) → pembuka 'tarik'
coba('S-A4b', function () { kotak(3);
  terapkanKeCache([{ koleksi: 'modalOwner', data: { id: 'ma-t1', tanggal: '2026-12-16', jam: '09:00', tipe: 'tarik', nominal: 40000000, catatan: 'tarik modal contoh' } }]);
  putusSemua(); W = jam('2027-01-05T10:00:00+07:00'); var pr0 = priveRentang('2026-12-01', '2026-12-31').tarik; var mo0 = modalTertanam('2026-12-31');
  var R = ritualPenuh(2026, W, HPA); var mp = cacheMentah('modal').filter(function (x) { return x.tutupBuku && x.tahunDari === 2026; })[0] || null;
  ok('A4 modal minus menyeberang: satu pembuka TARIK sebesar minusnya, bertanggal 31 Des; modal sebelum = sesudah', !R.tolak && !!mp && mp.tipe === 'tarik' && mp.nominal === -mo0 && mo0 < 0 && mp.tanggal === '2026-12-31' && modalTertanam('2026-12-31') === mo0, J([R.tolak, mp, mo0]));
  var pr1 = priveRentang('2026-12-01', '2026-12-31');
  ok('A4 pembuka TARIK bukan ambil pribadi Desember (dulu terhitung tarik modal 31 Des)', pr0 === 40000000 && pr1.tarik === 0 && pr1.total === 0, J([pr0, pr1]));
  var BO = bukuOwner(300); var bo = BO.filter(function (r) { return mp && r.id === String(mp.id); })[0] || null;
  ok('A4 buku owner: pembuka = "Modal owner dibawa dari tahun lalu (minus)" tanpa uang bergerak (arah 0), bukan setoran/penarikan; saldo mundurnya tetap benar; tidak ada di pilihan bukti setoran modal',
    !!bo && /^Modal owner dibawa dari tahun lalu \(minus\)$/.test(bo.judul) && bo.arah === 0 && /tidak ada uang bergerak/.test(bo.ket) && BO.filter(function (r) { return r.ubah === 'modal' && r.arah === 1; }).every(function (r) { return r.id !== bo.id; })
    && /modal owner jadi −?Rp/.test(bo.s), J([bo, BO.slice(0, 3)]));
  // Paket B: 31 Des 2026 sudah diarsip → Harian membaca potret (buku kas hari itu ikut arsip). Jalur catatan hidup diuji tanpa berita acara di cache (perangkat
  // yang tidak membaca berita acara / era tanpa berita acara): pembuka modal tetap bukan gerakan uang
  var RHp = rekapHari('2026-12-31'); var acaraSimpan = cacheMentah('tutupBukuAcara').slice(); pasok('tutupBukuAcara', []); var RH = rekapHari('2026-12-31'); pasok('tutupBukuAcara', acaraSimpan);
  ok('A4 buku kas 31 Des: baris pembuka modal tidak tampil (bukan gerakan uang) — jalur catatan hidup; jalur potret (diarsip) tanpa buku kas', !!mp && !RH.diarsip && !RH.buku.some(function (r) { return String(r.id) === String(mp.id); }) && daftarGerakanKas().some(function (r) { return String(r.id) === String(mp.id); }) && RHp.diarsip && !RHp.buku.length, J([RH.buku, RHp.diarsip])); });

// ---- era tutup buku dihitung di SATU tempat (sanggahan paket A): cap era berkas cadangan (ssEraTutupBuku) = toko.js eraBuku — juga pembuka modal owner
coba('S-ERA', function () { kotak(3);
  terapkanKeCache([{ koleksi: 'modalOwner', data: { id: 'era-modal', tanggal: '2030-12-31', jam: '00:00', tipe: 'setor', nominal: 1000, tutupBuku: true, tahunDari: 2030 } }]);
  ok('era satu tempat: cap era cadangan = eraBuku, juga bila tahun itu hanya punya pembuka modal owner', eraBuku() === 2030 && ssEraTutupBuku() === 2030 && ssBerkasCadangan(new Date(__KINI)).isi.eraTutupBuku === 2030, J([eraBuku(), ssEraTutupBuku()]));
  terapkanKeCache([{ koleksi: 'modalOwner', hapus: 'era-modal' }]); });

// ---- 1 Jan 2027 · takar tahun yang ditutup tidak terhitung pindah nama dua kali (wadahLiteran tetap hidup, produksiKemasan pindah bukunya diarsip)
coba('S-PINDAH', function () { kotak(3); W = jam('2027-01-05T10:00:00+07:00');
  var pindah = function (id, tgl, kg) { return { id: id, tanggal: tgl, jam: '09:00', namaProduk: 'Wadah Contoh', merkTujuan: 'Wadah Contoh', jadiKarungUtuh: true, dariTakar: true, ukuranKemasan: kg, jumlahUnit: 1, kgDipakai: kg, sumberList: [{ merk: 'Angsa', kg: kg }], merkSumber: 'Angsa', hppSumberPerKgDipakai: 12000, hppPerUnit: kg * 12000, biayaKemasan: 0, upahRepacking: 0 }; };
  var takar = function (id, tgl, kg, produksiId) { return { id: id, tanggal: tgl, jam: '09:00', tipe: 'takar', wadah: 'Wadah Contoh', takar: 2, kg: kg, produksiId: produksiId, sumber: [{ merk: 'Angsa', takar: 2, kg: kg, dari: '' }] }; };
  var hit = { id: 'hit-angsa', tanggal: '2026-12-01', jam: '08:00', merk: 'Angsa', bagian: 'tumpukan', kgSistem: 0, kgFisik: 0, selisihKg: 0, nilaiRp: 0, alasan: 'kotak pasir' };
  terapkanKeCache([{ koleksi: 'batchMasuk', data: { id: 'bp', tanggal: '2026-12-02', jam: '07:00', pemasok: 'Pemasok Contoh', merkList: [{ merk: 'Angsa', jumlahKarung: 20, beratKarung: 50, totalKg: 1000, hargaPerKg: 12000, subtotalHarga: 12000000 }], totalKg: 1000, totalHarga: 12000000, statusBayar: 'lunas' } },
    { koleksi: 'penyesuaianStok', data: hit }, { koleksi: 'produksiKemasan', data: pindah('pd1', '2026-12-20', 30) }, { koleksi: 'wadahLiteran', data: takar('tk1', '2026-12-20', 30, 'pd1') }]); putusSemua();
  var lihat = function () { var P = pindahNama(), G = tumpukanGudang('Angsa'); return J([P.keluar, P.masuk, G.bukuKg, G.kg]); }; var s0 = lihat(); var R = ritualPenuh(2026, W); var s1 = lihat();
  ok('S-PINDAH sebelum ritual: takar 30 kg sudah pindah di buku, tidak ada yang dihitung pindah nama lagi', s0.indexOf('[{},{},') === 0, s0);
  ok('S-PINDAH sesudah arsip (dokumen pindah bukunya tidak ada lagi, takarnya masih): tetap tidak ada pindah nama, buku & tumpukan Angsa = sebelum ritual', !R.tolak && !cacheMentah('produksi').some(function (x) { return x.id === 'pd1'; }) && ambilWadahLiteran().some(function (x) { return x.id === 'tk1'; }) && s1 === s0, J([R.tolak, s0, s1]));
  terapkanKeCache([{ koleksi: 'wadahLiteran', data: takar('tk2', '2027-01-04', 12, 'pd-tak-ada') }]); var P2 = pindahNama();
  ok('S-PINDAH takar tahun BERJALAN tanpa dokumen pindah buku tetap dihitung pindah nama (aturan lama)', P2.keluar.Angsa === 12 && P2.masuk['Wadah Contoh'] === 12, J(P2)); });

// ---- 1 Jan 2027 · pembanding 31 Des sesudah arsip = neraca potret, bukan stok nol (saldo pembuka bertanggal 1 Jan)
coba('S-AWAL', function () { kotak(3); W = jam('2027-01-05T10:00:00+07:00'); var K = new Date(__KINI);
  var T = ambilTitikKas(); pasok('tutupHari', [{ id: '2026-12-31', tanggal: '2026-12-31', jam: '21:00', selisihLaci: 0, titik: { laci: T.laci, brankas: T.brankas, rekening: T.rekening, amplop: T.amplop } }]);
  var a0 = ingatNeraca('2026-12-31'); var R = ritualPenuh(2026, W); var N = neracaTanggal('2026-12-31', K); var mentah = ingatNeraca('2026-12-31');
  ok('S-AWAL kotak pasir menguji hal yang benar: ada stok 31 Des, diarsip, dan mesin membacanya nol sesudah arsip', !R.tolak && tahunDiarsip('2026') && N.N.stok > 0 && mentah.stok === 0 && a0.stok === N.N.stok, J([R.tolak, a0.stok, N.N.stok, mentah.stok]));
  var B = bandingKekayaan(K); ok('S-AWAL kekayaan saat titik kas 31 Des = neraca potret 31 Des', B.ada && B.titik.tanggal === '2026-12-31' && B.awal === N.N.total && B.selisih === B.kini - N.N.total, J([B, N.N.total]));
  var C = jrCocok('2027-01-05', K), L = C.pecahanLayar; ok('S-AWAL Jurnal: pecahan lengkap tetap menutup; layar = beda yang sudah ada di neraca 31 Des + yang timbul sesudahnya, jumlahnya sama',
    C.pecahCocok === true && /Sudah ada saat buku 2026 ditutup/.test((L[0] || {}).nama) && L[0].n === Math.round(N.selisihBuku) && Math.abs(L.reduce(function (a, x) { return a + x.n; }, 0) - C.selisihBuku) < 2, J([L, C.pecahan, C.selisihBuku, N.selisihBuku]));
  var H = shHppPeriode('2027-01', K); ok('S-AWAL HPP periode Januari: stok awal = stok neraca 31 Des, saldo pembuka tidak dijumlah lagi', H.stokAwal === N.N.stok && H.dicatat === 0, J([H.stokAwal, H.dicatat, N.N.stok])); });

// ---- A2 · Beranda: tutup buku tahun lalu yang belum selesai (owner) — kunci bulan menunggu
coba('S-A2', function () { kotak(3); jam('2027-01-03T10:00:00+07:00');
  ok('A2 Beranda 3 Jan 2027 tanpa tutup buku: satu baris "Tutup buku 2026 belum dikerjakan — kunci bulan 2027 menunggu"', bkPerhatian(new Date(__KINI)).some(function (x) { return /Tutup buku 2026 belum dikerjakan/.test(x.teks) && /kunci bulan 2027 menunggu/.test(x.teks); }), J(bkPerhatian(new Date(__KINI)))); });

// ---- audit P2 (C2 · K2): unduhan tutup buku menyebut ukuran & jalan mencocokkannya; web app layar penuh ditolak (sungguhan saja); PDF pegangan SPT = tombol yang ada
coba('S-P2', function () { kotak(3); jam('2027-01-01T15:10:00+07:00');
  ok('P2 ukuran berkas seperti Finder/Files (1 KB = 1.000 byte) + byte persisnya: 3.145.728 → "3,1 MB · 3.145.728 byte"; 845.123 → "845 KB · 845.123 byte"; 512 → "512 byte"',
    bkUkuranBerkas(3145728) === '3,1 MB · 3.145.728 byte' && bkUkuranBerkas(845123) === '845 KB · 845.123 byte' && bkUkuranBerkas(512) === '512 byte' && bkUkuranBerkas(2000000) === '2 MB · 2.000.000 byte', J([bkUkuranBerkas(3145728), bkUkuranBerkas(845123), bkUkuranBerkas(512), bkUkuranBerkas(2000000)]));
  ok('P2 kabar unduhan: "<Berkas|Arsip> <nama> (<ukuran>) dikirim ke Unduhan [· ket] — buka Unduhan/Files, pastikan berkasnya ada dan ukurannya sama, lalu salin ke luar perangkat ini." (bukan "diunduh", bukan "di luar HP")',
    bkKabarUnduh('Berkas', 'b.json', 1500) === 'Berkas b.json (2 KB · 1.500 byte) dikirim ke Unduhan — buka Unduhan/Files, pastikan berkasnya ada dan ukurannya sama, lalu salin ke luar perangkat ini.'
    && bkKabarUnduh('Arsip', 'a.json', 1500, '7 dokumen tahun 2026') === 'Arsip a.json (2 KB · 1.500 byte) dikirim ke Unduhan · 7 dokumen tahun 2026 — buka Unduhan/Files, pastikan berkasnya ada dan ukurannya sama, lalu salin ke luar perangkat ini.', bkKabarUnduh('Arsip', 'a.json', 1500, '7 dokumen tahun 2026'));
  ok('P2 web app layar penuh: unduhan SUNGGUHAN ditolak ("buka lewat tab peramban di Mac"), latihan & tab peramban tidak',
    /buka lewat tab peramban di Mac/.test(bkTolakMandiri(true, false)) && bkTolakMandiri(true, true) === '' && bkTolakMandiri(false, false) === '', bkTolakMandiri(true, false));
  var nav = function (s) { return { standalone: s }; }, win = function (m) { return { matchMedia: function (q) { return { matches: m && q === '(display-mode: standalone)' }; } }; };
  ok('P2 pemeriksa layar penuh SATU fungsi (jual-logika webAppMandiri, juga dipakai Jual): navigator.standalone ATAU display-mode standalone; tanpa keduanya / tanpa window / matchMedia melempar = tab peramban',
    webAppMandiri(nav(true), win(false)) && webAppMandiri(nav(undefined), win(true)) && !webAppMandiri(nav(false), win(false)) && !webAppMandiri(null, null) && !webAppMandiri({}, { matchMedia: function () { throw new Error('x'); } }));
  var KT = bkKalimatTanpaPotret(2026); var PDF = bkPdfSpt(2026);
  ok('P2 (K2) PDF pegangan SPT menunjuk tombol yang ada: Laporan › Pajak › Rekap pajak untuk konsultan 2026 · Laporan › Dokumen › Laporan berkop › Laba-Rugi › bulan akhir Desember 2026 › 12 bulan · Laporan › Neraca (31 Des 2026) — tanpa "Laporan Tahunan" (layar Tahunan tidak punya tombol simpan PDF); cadangan di Menu › Toko ini › Cadangan & simpanan',
    PDF === 'Laporan › Pajak › Rekap pajak untuk konsultan 2026 › simpan PDF; Laporan › Dokumen › Laporan berkop › Laba-Rugi › bulan akhir Desember 2026 › 12 bulan › simpan PDF; Laporan › Neraca (31 Des 2026) › simpan PDF'
    && KT.indexOf(PDF) >= 0 && !/Laporan Tahunan/.test(KT) && KT.indexOf('Menu › Toko ini › Cadangan & simpanan') >= 0, KT); });
"""

ASAP = r"""
KOLEKSI.forEach(function (k) { pasok(k.nama, []); }); Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
var salah = []; var n27 = 90000; var W = { tanggal: '2027-01-05', jam: '10:00', kini: new Date(__KINI).toISOString(), idUnik: function () { n27 += 1; return n27; } };
// siap 2027 (A1, sanggahan paket A): hari berjualan tanpa tutup hari diberi putusan TIRUAN (uji_kunci_periode.PUTUSAN_TIRUAN) — ritualnya tetap diuji
var PT = putusanTiruan(2026, W); cekTiruan(PT, salah);
var R = susunKunci(2026, { paraf: { owner: true, saksi: true }, saksi: 'uji asap', langkah: {} }, W); var out = { tolak: R.tolak || '', putusanTiruan: PT.n };
if (!R.tolak) { out.kiriman = R.kiriman.map(function (k) { return butuhGet(k.dokumen, k.hapus || []); }); out.pembuka = R.acara.nPembuka; out.arsip = R.arsip.length;
  if (out.kiriman.some(function (g) { return g > 18; })) salah.push('ada kiriman pembuka > 18');
  R.kiriman.forEach(function (k) { terapkanKeCache(k.dokumen); });
  var B = susunBatal(2026, [], W); out.batal = B.tolak ? B.tolak : B.kiriman.map(function (k) { return butuhGet(k.dokumen, k.hapus); });
  if (B.tolak || out.batal.some(function (g) { return g > 18; })) salah.push('batal data toko > 18 atau ditolak');
} else salah.push('ditolak: ' + R.tolak);
out.salah = salah; print(JSON.stringify(out));
"""


ASAP_2027 = r"""
// ==================== ASAP SIAP 2027 — ritual tutup buku 2026 PENUH atas CADANGAN LOKAL (tidak di-commit; dilewati di CI) ====================
// Putusan per tanggal = TIRUAN (bukan putusan owner). Tidak ada yang ditulis ke mana pun: semua di memori jsc.
var J = JSON.stringify; var salah = []; var nId = 700000;
function muatCad() { KOLEKSI.forEach(function (k) { pasok(k.nama, []); setelTertunda(k.nama, []); }); Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
  while (arsipSimulasi().length) pulihkanArsip(arsipSimulasi()[0].tahun, []); __ls = {}; __dom['jualKarungBerat'] = { value: '50' }; }
function Wk(iso) { __KINI = new Date(iso).getTime(); return { tanggal: kpWib(new Date(iso)).iso, jam: iso.slice(11, 16), kini: new Date(iso).toISOString(), idUnik: function () { nId += 1; return 'asap' + nId; } }; }
var LA = { idPerangkat: 'asap-mac', namaPerangkat: 'Mac asap', antre: [], menunggu: 0, offline: false };
function kirimA(k) { var j = jagaKunci(k.dokumen || [], k.hapus || []); if (j) { salah.push('penjaga pusat menolak kiriman: ' + j.pesan); return false; }
  if (k.hapus && k.hapus.length) terapkanKeCache(k.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); if (k.dokumen && k.dokumen.length) terapkanKeCache(k.dokumen); return true; }
function potretA(kini) { var hari = hariIniIso(kini); var B = barisBuku(hari, hari); var baris = {}; B.harta.concat(B.utang, B.lain).forEach(function (b) { baris[b.id] = b.n; });
  var s0 = keadaanAwal(); sinkronKeranjang(s0); var rak = susunRak(s0); var chip = {}; ['karung', 'kemasan', 'literan', 'repack'].forEach(function (j) { rak[j].forEach(function (c) { chip[j + '|' + c.kunci + '|' + (c.berat || '')] = c.nama + '|' + c.ukuran + '|' + c.harga + '|' + Math.round((c.sisa || 0) * 1000) / 1000; }); });
  var kredit = {}; ambilPelangganCatatan().forEach(function (c) { var nm = c.nama || c.id; var i = kreditLintas(infoKreditPelanggan(nm), nm); if (i && i.ada) kredit[kunciPelanggan(nm)] = i.terdaftar + '|' + i.batas; });
  var orang = {}; semuaOrang(kini).forEach(function (o) { orang[o.kunci] = o.kunjungan + '|' + o.terakhir + '|' + Math.round(o.total) + '|' + o.nota + '|' + o.selang + '|' + o.jam + '|' + o.pola.join('+'); });
  var stok = {}; var SK = hitungStokKarungPerMerk(); Object.keys(SK).forEach(function (m) { stok[m] = Math.round(SK[m].sisaKg * 100) / 100; });
  var kem = {}; var SM = hitungStokKemasan(); Object.keys(SM).forEach(function (k) { if (SM[k].sisaUnit > 0) kem[k] = SM[k].sisaUnit; });
  // Tahap 6: berat asli karung per buku (karung berikutnya, 5 karung, langit-langit, retur tanpa nota, tumpukan) — isi 50 & 25 kg
  var berat = {}; Object.keys(SK).forEach(function (m) { if (!(SK[m].sisaKg > 0.01)) return; berat[m] = J([50, 25].map(function (b) { return [baAda(m), baMaksKarung(m, b, 0), baKgKarung(m, b, 1, 0), baKgKarung(m, b, 5, 0), baKgKembali(m, b, 1), baKarungTumpukan(m, SK[m].sisaKg, b)]; })); });
  var sisa31 = {}; var S31 = hitungStokKarungPerMerk('2026-12-31'); Object.keys(S31).forEach(function (m) { if (Math.abs(S31[m].sisaKg) >= 0.01) sisa31[m] = { kg: S31[m].sisaKg, hpp: S31[m].hppTerakhirPerKg || 0, irisan: (bkIrisanModal(S31[m]) || [0]).length }; });
  return { sisa31: sisa31, berat: berat, baris: baris, chip: chip, ukuran: J(petaUkuran()), terpisah: J(indukTerpisah()), digabung: J(ukuranDigabung()), wadah: J(petaBukuWadah()), stokWadah: J(petaStokWadah()), modal: Math.round(modalTertanam()),
    kredit: kredit, laju: lajuLintas(hitungLajuPakai()), orang: orang, stok: stok, kem: kem, upah: upahPada(hari).jumlah, nMerek: Object.keys(SK).length }; }
function bedaA(a, b) { var out = []; Object.keys(a).concat(Object.keys(b).filter(function (k) { return !(k in a); })).forEach(function (k) { if (a[k] !== b[k]) out.push(k); }); return out; }
function bedaLaju(a, b) { var out = []; ['kgMerk', 'unitKemasan', 'pcsBahan'].forEach(function (g) { var x = a[g] || {}, y = b[g] || {}; Object.keys(x).concat(Object.keys(y)).forEach(function (k) { if (Math.abs((x[k] || 0) - (y[k] || 0)) > 1e-6) out.push(g + '|' + k); }); }); return out; }
function bedaStok(a, b) { var out = []; Object.keys(a).concat(Object.keys(b)).forEach(function (k) { if (Math.abs((a[k] || 0) - (b[k] || 0)) > 0.011) out.push(k); }); return out.filter(function (x, i) { return out.indexOf(x) === i; }); }
// owner 25 Nov 2026 (modal per kedatangan + nilai apa adanya): nota Januari TIRUAN sebelum ritual — tiap buku berstok ≥ 20 kg (bukan wadah) satu nota 2–4 Jan;
// pola 'karung' = 1 karung 50 kg (atau separuh sisa), 'pecah' = 37 % sisa (≤ 73,3 kg). Tanpa jalur ini asap tidak pernah melihat nota Januari (cadangan Nov).
function notaJanuari(pola) { var SK = hitungStokKarungPerMerk('2026-12-31'); var out = []; var n = 0;
  Object.keys(SK).sort().forEach(function (m) { var s = SK[m].sisaKg; if (/^Wadah /.test(m) || !(s >= 20)) return; n += 1;
    var q = pola === 'karung' ? Math.min(50, Math.floor(s / 2)) : Math.round(Math.min(s * 0.37, 73.3) * 10) / 10;
    out.push({ koleksi: 'penjualan', data: { id: 'asapjan' + n, tanggal: '2027-01-0' + (2 + (n % 3)), jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: m, totalKg: q, beratKarungAcuan: 50, jumlahKarung: q / 50,
      hargaTotal: Math.round(q * 15000), hppTotalSaatJual: Math.round(hppKeluar(SK[m], q)) } }); });
  return out; }
function ritualA(isoJam, ujiBatal, betul25, notaJan) {
  muatCad(); var r = { jam: isoJam + (betul25 ? ' · sesudah pembetulan timbang 25 Nov' : '') + (notaJan ? ' · nota Januari tiruan sebelum ritual (' + notaJan + ')' : '') }; var tanda = isoJam.slice(0, 10) + (betul25 ? ' (betul 25 Nov)' : '') + (notaJan ? ' (nota Januari ' + notaJan + ')' : '') + ': ';
  // Tahap 6: kedatangan 25 Nov (timbang sampel) dibetulkan jadi kg timbang DULU (simulasi ketukan owner, 25 Nov malam) → buku itu ikut timbang saat tutup buku
  if (betul25) { Wk('2026-11-25T22:00:00+07:00'); var b25 = ambilSemuaBatch().filter(function (b) { return b.tanggal === '2026-11-25' && (b.merkList || []).some(function (m) { return Number(m.sampelKg) > 0; }); })[0];
    var SB = b25 ? susunBetulTimbang(b25.id, '', Wk('2026-11-25T22:00:00+07:00'), true) : { tolak: 'kedatangan 25 Nov bersampel tidak ada di cadangan' };
    if (SB.tolak) { salah.push(tanda + 'pembetulan 25 Nov ditolak: ' + SB.tolak); return r; } terapkanKeCache(SB.dokumen); r.betul = SB.dokumen[0].data.merkList.length; }
  var w = Wk(isoJam); var kini = new Date(__KINI);
  if (notaJan) { var NJ = notaJanuari(notaJan); r.notaJan = NJ.length; terapkanKeCache(NJ); if (!NJ.length) salah.push(tanda + 'tidak ada buku untuk nota Januari tiruan'); }
  var G0 = gerbangBuku(2026, kini, LA, { g3: true }); r.hariTanpaTutup = G0.hari.length; r.belumDiputus = G0.belumPutus.length;
  var isi = {}; G0.belumPutus.forEach(function (t) { isi[t] = 'asap: putusan TIRUAN, bukan putusan owner'; }); var P = G0.belumPutus.length ? susunPutusanHari(isi, w) : { dokumen: [] };
  if (P.tolak) salah.push(tanda + 'putusan tiruan ditolak: ' + P.tolak); else terapkanKeCache(P.dokumen);
  var G = gerbangBuku(2026, kini, LA, { g3: true }); r.gerbang = G.daftar.map(function (g) { return g.id + (g.ok ? ' ok' : ' BELUM: ' + g.ket.slice(0, 160)); });
  ['g1', 'g6'].forEach(function (id) { var g = G.daftar.filter(function (x) { return x.id === id; })[0]; if (!g.ok) salah.push(tanda + id + ' belum lolos: ' + g.ket.slice(0, 200)); });
  var Q = perkiraanKuota(2026, kini); r.kuota = { rencana: Q.rencana, jam: Q.jamReset, ritual: Q.ritual, batal: Q.batal, muat: Q.muat, lewat: Q.lewat, mepet: Q.mepet };
  var adaTimbang = ambilSemuaBatch().some(function (b) { return !b.tutupBuku && (b.merkList || []).some(function (m) { return Number(m.kgTerima) > 0; }); });   // sebelum diarsip
  var A = potretA(kini); var R = susunKunci(2026, { paraf: { owner: true, saksi: true }, saksi: 'asap', langkah: {} }, w, LA);
  if (R.tolak) { salah.push(tanda + 'kunci ditolak: ' + R.tolak.slice(0, 300)); return r; }
  r.kiriman = R.kiriman.map(function (k) { return butuhGet(k.dokumen, k.hapus || []); }); r.pembuka = R.acara.nPembuka; r.arsip = R.arsip.length; r.banding = R.banding.ringkas;
  if (!R.banding.semuaSama) salah.push(tanda + 'banding sebelum/sesudah: ' + R.banding.ringkas);
  if (r.kiriman.some(function (g) { return g > 18; })) salah.push(tanda + 'ada kiriman > 18 pemeriksaan');
  R.kiriman.forEach(kirimA); arsipkanDokumen(2026, arsipBuku(2026).daftar); var PA = susunPeriksaArsip(2026, w, LA, true); if (PA.dokumen) terapkanKeCache(PA.dokumen);
  // Tahap 6: baris pembuka ber-beratAsli = buku yang sisanya dari kedatangan ikut timbang; data tanpa kgTerima → NOL (dokumen pembuka persis seperti dulu)
  var pbA = []; ambilSemuaBatch().forEach(function (b) { if (b.tutupBuku && Number(b.tahunDari) === 2026) (b.merkList || []).forEach(function (m) { if (m.beratAsli) pbA.push(m.merk + ' ' + m.beratAsli.map(function (p) { return Math.round(p.kg * 100) / 100 + '×' + Math.round(p.faktor * 10000) / 10000; }).join('+')); }); });
  r.beratAsli = pbA;
  var S31 = hitungStokKarungPerMerk('2026-12-31'), grup = {}; var tb = ambilSemuaBatch().filter(function (b) { return b.tutupBuku && Number(b.tahunDari) === 2026 && b.penandaBuku; })[0] || { merkList: [] };
  // (sesudah ritual mesin 31 Des membaca arsip → kosong; pembanding = mesin SEBELUM ritual, disimpan di potret A)
  tb.merkList.forEach(function (m) { if (Number(m.totalKg) > 0) (grup[m.merk] = grup[m.merk] || []).push(m); });
  r.irisan = Object.keys(grup).filter(function (m) { return grup[m].length > 1; }).map(function (m) { return m + ' ' + grup[m].length + ' baris'; });
  Object.keys(grup).forEach(function (m) { var g = grup[m], s = A.sisa31[m]; if (!s) { salah.push(tanda + 'pembuka ' + m + ' tanpa sisa 31 Des'); return; }
    var kg = g.reduce(function (a, x) { return a + x.totalKg; }, 0), rp = g.reduce(function (a, x) { return a + x.subtotalHarga; }, 0);
    if (Math.abs(kg - s.kg) > 0.01 || Math.round(rp) !== Math.round(s.kg * s.hpp) || g.length !== s.irisan || g.slice(1).some(function (x) { return x.jumlahKarung !== 0; })) salah.push(tanda + 'baris pembuka ' + m + ' tidak cocok: ' + J([kg, s.kg, Math.round(rp), Math.round(s.kg * s.hpp), g.length, s.irisan])); });
  if (!adaTimbang && pbA.length) salah.push(tanda + 'data tanpa kgTerima tapi pembuka membawa beratAsli: ' + pbA.join('; '));
  if (betul25 && !pbA.length) salah.push(tanda + 'sesudah pembetulan 25 Nov tidak ada baris pembuka ber-beratAsli');
  var PU = periksaUlangBuku(2026); r.periksaUlang = PU ? PU.ringkas : 'tidak bisa'; if (!PU || !PU.semuaSama) salah.push(tanda + 'periksa ulang: ' + (PU ? PU.ringkas : 'tidak bisa'));
  var B = potretA(kini); var c = {};
  c.baris = bedaA(A.baris, B.baris); c.chip = bedaA(A.chip, B.chip); c.kredit = bedaA(A.kredit, B.kredit); c.orang = bedaA(A.orang, B.orang); c.laju = bedaLaju(A.laju, B.laju); c.stok = bedaStok(A.stok, B.stok); c.kem = bedaStok(A.kem, B.kem); c.berat = bedaA(A.berat, B.berat);
  ['ukuran', 'terpisah', 'digabung', 'stokWadah', 'modal', 'upah'].forEach(function (k) { if (A[k] !== B[k]) c[k] = [A[k], B[k]]; }); var wa = JSON.parse(A.wadah), wb = JSON.parse(B.wadah); var dw = Object.keys(wa).concat(Object.keys(wb)).filter(function (k) { return J(wa[k]) !== J(wb[k]); }).map(function (k) { return k + ' : ' + J(wa[k]) + ' → ' + J(wb[k]); }); if (dw.length) c.wadah = dw;
  Object.keys(c).forEach(function (k) { if (Array.isArray(c[k]) ? c[k].length : c[k] !== undefined) salah.push(tanda + 'BEDA sebelum/sesudah · ' + k + ': ' + J(c[k]).slice(0, 400)); });
  r.dibandingkan = { baris: Object.keys(A.baris).length, chip: Object.keys(A.chip).length, kreditTerdaftar: Object.keys(A.kredit).length, kreditBerbatas: Object.keys(A.kredit).filter(function (k) { return Number(A.kredit[k].split('|')[1]) > 0; }).length,
    orang: Object.keys(A.orang).length, buku: Object.keys(A.stok).length, kemasanBerstok: Object.keys(A.kem).length, buku25: JSON.parse(A.ukuran) ? Object.keys(JSON.parse(A.ukuran)).length : 0 };
  r.kemajuan = kemajuanBuku() ? kemajuanBuku().fase : null; r.susulan = susulanBuku(2026) ? susulanBuku(2026).n : 0;
  if (ujiBatal) {
    var BT = susunBatal(2026, arsipSimulasi().filter(function (a) { return a.tahun === 2026; }).map(function (a) { return { koleksi: a.koleksi, idAsli: a.idAsli, dok: a.dok }; }), w, LA);
    if (BT.tolak) salah.push(tanda + 'batal ditolak: ' + BT.tolak); else { r.batalKiriman = BT.kiriman.map(function (k) { return butuhGet(k.dokumen, k.hapus || []); }); BT.kiriman.forEach(kirimA); pulihkanArsip(2026, BT.pulih); kirimA({ dokumen: [BT.akhir] });
      if (r.batalKiriman.some(function (g) { return g > 18; })) salah.push(tanda + 'batal: kiriman > 18');
      var C = potretA(kini); var bb = bedaA(A.baris, C.baris).concat(bedaStok(A.stok, C.stok)); if (bb.length || eraBuku() !== null) salah.push(tanda + 'sesudah BATAL tidak kembali persis: ' + J(bb).slice(0, 300)); r.batal = bb.length ? 'BEDA' : 'kembali persis'; }
  } else {
    var SL = susunSelesai(2026, 'asap-sesudah.json', w, false, LA); if (SL.tolak) salah.push(tanda + 'selesai ditolak: ' + SL.tolak.slice(0, 300)); else kirimA(SL);
    r.selesai = acara(2026) ? acara(2026).status : null;
    Wk('2027-02-05T10:00:00+07:00'); var DP = kpDaftarPeriksa('2027-01', new Date(__KINI), { lokal: { antreLokal: { belum: [], ditolak: [] }, antre: [] }, parkir: [], putusanHari: {}, centang: {} });
    var tb = DP.butir.filter(function (b) { return b.id === 'tutupBukuLalu'; })[0]; r.kunciJanuari = tb ? (tb.ok ? 'tutup buku 2026 selesai — butir beres' : tb.ket) : 'butir tidak ada'; if (!tb || !tb.ok) salah.push(tanda + 'butir kunci Januari belum beres sesudah selesai');
  }
  return r;
}
function acara(tahun) { return ambilTutupBukuAcara().filter(function (a) { return Number(a.tahun) === tahun; })[0] || null; }
var hasil = [ritualA('2027-01-01T15:10:00+07:00', false), ritualA('2027-01-05T10:00:00+07:00', false), ritualA('2027-01-05T10:00:00+07:00', true), ritualA('2027-01-05T10:00:00+07:00', false, true),
  ritualA('2027-01-05T10:00:00+07:00', false, false, 'karung'), ritualA('2027-01-05T10:00:00+07:00', false, false, 'pecah')];
print(JSON.stringify({ hasil: hasil, salah: salah }));
"""


def asap_2027(js, berkas):
    """Siap 2027: ritual penuh atas cadangan LOKAL (owner: tidak di-commit). Hasilnya hanya ke layar terminal; kosong `salah` = lulus."""
    a, e = jalan(JAM + js + '\nvar CAD = ' + open(berkas, encoding='utf-8').read() + ';\n' + ASAP_2027)
    if a is None: return None, ['ASAP SIAP 2027 JATUH: ' + e]
    return a, a['salah']


def jalan(js):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    if r.returncode != 0 or not r.stdout.strip().startswith('{'): return None, (r.stderr or r.stdout)[:1500]
    return json.loads(r.stdout.strip().split('\n')[-1]), ''


def bundelan():
    return uji_kunci_periode.satu_lingkup(bundel_baru.bundel(MODUL))


UANG_TIAP_POTONGAN = "henti = BK.arsipBerhentiBuku(tahun, lokal()); if (henti) throw new Error(henti);"


def cek_tiap_potongan():
    """putaran 4 P4-3: callback progres arsip di uang.js membaca status sesudah SETIAP potongan (termasuk yang terakhir)?"""
    return UANG_TIAP_POTONGAN in open(os.path.join(bundel_baru.AKAR, 'baru/js/layar/uang.js'), encoding='utf-8').read()


def batal_uang(teks=None):
    """TRV6-EKOR-1: fungsi jalankanBatal APA ADANYA dari uang.js (teks = isi uang.js; bawaan dibaca dari berkasnya), dibungkus buatBatalUang(A) supaya
    set / lokal / waktu / BK / tulisDokumen / pulihkanArsip / bacaArsipTahun / arsipkanDokumen-nya diganti kotak pasir (ALAT_EK di SKENARIO)."""
    u = teks if teks is not None else open(os.path.join(bundel_baru.AKAR, 'baru/js/layar/uang.js'), encoding='utf-8').read()
    a = u.index('  async function jalankanBatal(tahun, arsipAda) {'); b = u.index('\n  const bandingB = ', a)
    return ('function buatBatalUang(A) { var set = A.set, lokal = A.lokal, waktu = A.waktu, BK = A.BK, bacaArsipTahun = A.bacaArsipTahun, pulihkanArsip = A.pulihkanArsip,'
            ' tulisDokumen = A.tulisDokumen, arsipkanDokumen = A.arsipkanDokumen, setelTitik = A.setelTitik, LANGKAH_KOSONG = A.LANGKAH_KOSONG;\n' + u[a:b] + '\n  return jalankanBatal; }\n')


def utama(js, cek=None, uang=None):
    cek = cek_tiap_potongan() if cek is None else cek
    h, e = jalan(JAM + js + '\n' + batal_uang(uang) + '\nvar UANG_CEK_TIAP_POTONGAN = ' + ('true' if cek else 'false') + ';\nvar KOTAK = ' + json.dumps(uji_uang_baru.KOTAK) + ';\n' + SKENARIO.replace('__SIAP2027__', SIAP2027))
    if h is None: return 0, ['JSC JATUH: ' + e]
    return h['lulus'], h['gagal']


# TRV6-EKOR-1: ekor pembatalan uang.js sesudah tambalan (BARU) dan sebelumnya (LAMA) — kontrol "bentuk lama" memasang LAMA di tempat BARU
EKOR_BARU = '\n'.join([
    "    let henti = '', potongTadi = []; const cekEkor = () => { henti = BK.pulihBerhentiBuku(tahun, lokal(), r.percobaan); if (henti) throw new Error(henti); };",
    "    const kembalikan = (daftar) => { let tadi = 0; return pulihkanArsip(tahun, daftar, (sudah, total) => { set({ progres: { sudah, total, satuan: 'dokumen dikembalikan dari arsip' } }); potongTadi = daftar.slice(tadi, sudah); tadi = sudah; cekEkor(); potongTadi = []; }); };",
    "    try { cekEkor(); await kembalikan(r.pulih); cekEkor(); const sisaA = await bacaArsipTahun(tahun); cekEkor(); if (sisaA.length) await kembalikan(sisaA); cekEkor(); } catch (e) {",
    "      const ulang = henti ? BK.pulihBalikBuku(tahun, potongTadi, r.percobaan) : []; if (ulang.length) { try { await arsipkanDokumen(tahun, ulang); } catch (e2) { console.error(e2); } }",
    "      set({ sibuk: false, progres: null, kabar: henti || 'Pengembalian terhenti: ' + (e && e.message ? e.message : e) + ' — ketuk \"Lanjutkan\" untuk meneruskan pembatalan', kabarAwas: true }); return false; }"])
EKOR_LAMA = '\n'.join([
    "    const balik = (sudah, total) => set({ progres: { sudah, total, satuan: 'dokumen dikembalikan dari arsip' } });",
    "    try { await pulihkanArsip(tahun, r.pulih, balik); const sisaA = await bacaArsipTahun(tahun); if (sisaA.length) await pulihkanArsip(tahun, sisaA, balik); } catch (e) { set({ sibuk: false, progres: null, kabar: 'Pengembalian terhenti: ' + (e && e.message ? e.message : e) + ' — ketuk \"Lanjutkan\" untuk meneruskan pembatalan', kabarAwas: true }); return false; }"])

STATIS = [
    # ---- siap 2027 (owner 7 Okt, paket A)
    ('siap 2027 A1 · putusan per tanggal disimpan dari layar & kunci bulan memakai putusan tersimpan', ["bkPutusSimpan: async () => { await tulis(BK.susunPutusanHari(st().bkPutus, waktu())); },", "const putusanKunci = (s) => Object.assign({}, BK.putusanHari(), s.kpPutus);", "putusanHari: putusanKunci(s), centang: s.kpCentang", "${g.id === 'g1' && g.hari && g.hari.length ? putusanG1(s, g) : ''}"]),
    ('siap 2027 · pita LATIHAN jujur: ritualnya tidak menulis apa pun, hanya "Simpan putusan" yang tersimpan sungguhan', ['hanya "Simpan putusan" per tanggal di langkah 1 yang tersimpan sungguhan']),
    ('siap 2027 · kartu Kunci bulan: putusan tersimpan jadi titik awal (ketukan pada pilihan aktif tidak menghapus alasannya)', ["const aktif = putusanKunci(st())[t];", "if (aktif && aktif.jenis === jenis) { if (!p[t]) return; delete p[t]; } else p[t] = { jenis, alasan: (aktif || {}).alasan || '' };"]),
    ('siap 2027 A5 · rincian g6 (buku/nama & jalan beres) tampil di langkah 1', ["${g.id === 'g6' && g.rincian && g.rincian.length ?", "<b>${x.teks}</b> — ${x.jalan}"]),
    ('siap 2027 A8 · perkiraan kuota tampil di langkah 1 (tulis/hapus/baca vs batas Spark, saran jam, Batalkan)', ["${kuotaBuku(T)}", "Q = BK.perkiraanKuota(T.tahun, kini());", "baris('Kalau dibatalkan sesudah arsip', Q.B)"]),
    ('siap 2027 A9 · arsip yang selesai menandai sisanya SUSULAN; pita susulan & "sudah dicatat"', ["const PA = BK.susunPeriksaArsip(tahun, waktu(), lokal(), true);", "const KM = BK.kemajuanBuku(); const SU = BK.susulanBuku();", 'data-aksi="bkSusulanCatat"', "await tulis(BK.susunCatatSusulan(S.tahun, waktu()));"]),
    ('siap 2027 A4/A6 · baris modal & upah (ikut dibandingkan, tidak masuk jumlah) tampil di lembar K6', ["${B.baris.slice(SB.harta.length + SB.utang.length).map((b) =>", "B.baris.slice(SB.harta.length, SB.harta.length + SB.utang.length)"]),
    ('siap 2027 A2/A9 · Beranda membaca tutup buku (owner)', ["perhatianPajak(k), perhatianBuku(k), perhatianKunci(k)", "return bkPerhatian(k);"], 'baru/js/layar/ringkasan.js'),
    # B2 (owner 17 Nov 2026): KR1 membaca batas lewat fkInfoKredit (faktur-logika) — rumusnya tetap lintas tahun (kreditLintas) di dalamnya
    ('siap 2027 A7 · KR1 di Jual (kunci kredit & kartu pelanggan) memakai lintas tahun', ["const info = fkInfoKredit(nama);", "const i = fkInfoKredit(nama);"], 'baru/js/layar/jual-logika.js'),
    ('siap 2027 A7 · batas KR1 (rumus & angka owner) dibaca lintas tahun', ["const info = kreditLintas(infoKreditPelanggan(nama), nama); if (!info || !info.ada) return info;"], 'baru/js/layar/faktur-logika.js'),
    ('siap 2027 A7 · laju pakai lintas tahun di Stok, Beranda, Belanja, Kantong', ["const laju = lajuLintas(hitungLajuPakai());"], 'baru/js/layar/stok-logika.js'),
    ('siap 2027 A7 · laju pakai lintas tahun di Beranda', ["const laju = lajuLintas(hitungLajuPakai());"], 'baru/js/layar/ringkasan-logika.js'),
    ('siap 2027 A7 · laju pakai lintas tahun di Belanja', ["const laju = lajuLintas(hitungLajuPakai()).kgMerk || {};"], 'baru/js/layar/belanja-logika.js'),
    ('siap 2027 A7 · laju pakai lintas tahun di Kantong', ["const laju = lajuLintas(hitungLajuPakai()).pcsBahan || {};"], 'baru/js/layar/stok-kantong-logika.js'),
    ('kiriman bertahap menunggu pengakuan server & berhenti dengan kalimat kiriman ke-n', ["await tulisDokumen(k.dokumen, k.hapus || [], { tunggu: true })", "kabar: BK.kabarBerhentiBuku(k.lanjutan ? 'lanjut' : 'kunci', tahun, k.ke, k.total, h, k)"]),
    ('§8 no. 7 · pembatalan yang berhenti memakai kalimat yang menyebut tombol yang benar', ["kabar: BK.kabarBerhentiBuku('batal', tahun, i + 1, r.kiriman.length, h)"]),
    ('pita kemajuan K6: lanjutkan / batalkan / selesaikan', ["BK.kemajuanBuku()", 'data-aksi="bkLanjut"', 'data-k="tb-selesaikan"']),
    ('langkah 7 memakai tahun yang terkunci', ["const tahun = KM7 && KM7.fase === 'selesaikan' ? KM7.tahun :"]),
    ('patokan kas tahun di layar (bukan titik kas sekarang)', ["const SB = BK.barisTahun(T.tahun); const B = s.sesudahLive || bandingB(s, T);", "const bandingB = (s, T) => { const SB = BK.barisTahun(T.tahun);"]),
    ('§8 no. 2 · Lanjutkan menyetel titik kas perangkat HANYA dari titik yang ikut kiriman lanjut (lanjutBuku.titik)', ["jalankanBuku(KM.tahun, Lj.kiriman || [], Lj.titik || null,"]),
    ('§8 no. 4 · Lanjutkan & Batalkan menunggu antrean perangkat (fase tunggu) — tidak mengirim apa pun', ["if (KM.fase === 'tunggu') return set({ kabar: KM.teks, kabarAwas: true });", "if (KM && KM.fase === 'tunggu') return set({ yakinBatalB: null, kabar: KM.teks, kabarAwas: true });"]),
    ('§8 no. 6 · selesai di layar: periksa ulang & arsip SEBELUM berkas diunduh, ketukan kedua bila beda', ["if (k === 'cadangan2') { const r0 = BK.susunSelesai(tahun, '', waktu(), s.yakinSelesai === tahun, lokal());", "const r = BK.susunSelesai(tahun, nama, waktu(), s.yakinSelesai === tahun, lokal());"]),
    ('§8 no. 4 · firebase.js menyetor dokumen yang menunggu server (hasPendingWrites) ke toko.js', ["setelTertunda(k.nama, tunda.map((t) => t.id));", "KOLEKSI.forEach((k) => { pasok(k.nama, []); setelTertunda(k.nama, []); });"], 'baru/js/data/firebase.js'),
    ('putaran 3 AAL1 · Lanjutkan & Batalkan tidak jalan selagi tutup buku / arsip sibuk di perangkat ini', ["bkLanjut: async () => { if (st().sibuk) return;", "bkBatal: async () => { if (st().sibuk) return;"]),
    ('putaran 3 AAL1 · arsip berhenti di antara potongan bila berita acara tahun itu bukan lagi terkunci', ["potongTadi = A.daftar.slice(tadi, sudah); tadi = sudah; henti = BK.arsipBerhentiBuku(tahun, lokal()); if (henti) throw new Error(henti);", "let henti = BK.arsipBerhentiBuku(tahun, lokal());", "if (henti) { set({ sibuk: false, progres: null, kabar: henti, kabarAwas: true }); return false; }"]),
    ('putaran 3 AAL1 · tombol pita .seg.mati di layar Uang sungguh tidak bisa diketuk', [".layar-uang .seg.mati { opacity: 0.45; pointer-events: none; }"], 'baru/css/uang.css'),
    ('putaran 3 AAL1 (susulan) · arsip yang berhenti karena pembatalan mengembalikan potongan terakhirnya sendiri', ["const balik = henti ? BK.arsipBalikBuku(tahun, potongTadi) : []; if (balik.length) { try { await pulihkanArsip(tahun, balik); }", "potongTadi = A.daftar.slice(tadi, sudah); tadi = sudah;"]),
    ('putaran 3 AAL1 (susulan) · pembatalan membaca arsip ulang sekali sebelum berita acara dibatalkan', ["const sisaA = await bacaArsipTahun(tahun); cekEkor(); if (sisaA.length) await kembalikan(sisaA);", "const kembalikan = (daftar) => { let tadi = 0; return pulihkanArsip(tahun, daftar, (sudah, total) =>"]),
    ('TRV6-EKOR-1 · ekor pembatalan: BK.pulihBerhentiBuku sebelum tiap langkah & sesudah SETIAP potongan; potongan yang membuatnya berhenti → BK.pulihBalikBuku → arsipkanDokumen',
     ["const cekEkor = () => { henti = BK.pulihBerhentiBuku(tahun, lokal(), r.percobaan); if (henti) throw new Error(henti); };", "potongTadi = daftar.slice(tadi, sudah); tadi = sudah; cekEkor(); potongTadi = []; });",
      "try { cekEkor(); await kembalikan(r.pulih); cekEkor(); const sisaA = await bacaArsipTahun(tahun); cekEkor(); if (sisaA.length) await kembalikan(sisaA); cekEkor(); } catch (e) {",
      "const ulang = henti ? BK.pulihBalikBuku(tahun, potongTadi, r.percobaan) : []; if (ulang.length) { try { await arsipkanDokumen(tahun, ulang); }", "kabar: henti || 'Pengembalian terhenti: '"]),
    ('putaran 3 UTBU-1 · hasil periksa ulang dibekukan saat arsip habis (ditulis ke berita acara)', ["const PA = BK.susunPeriksaArsip(tahun, waktu(), lokal(), true); if (PA.dokumen) { try { await tulisDokumen(PA.dokumen, [], { tunggu: true }); }", "const PU = PA.PU || {"]),
    ('putaran 3 UTBU-2 · kabar sesudah arsip memakai kalimat periksa ulang yang sama (belum bisa dihitung ≠ TIDAK SAMA)', ["' AWAS: ' + BK.bkKalimatPeriksa(PA.PU) + ' — periksa dulu, jangan diselesaikan.'"]),
    ('putaran 3 AAL3 · Lanjutkan menolak tutup buku yang tidak utuh (fase rusak) — tidak meneruskan arsip', ["if (KM.fase === 'rusak') return set({ kabar: KM.teks, kabarAwas: true });"]),
    ('putaran 3 AAL4 · Lanjutkan & Batalkan hanya dari data server (tanpa internet / salinan perangkat = ditolak)', ["bkLanjut: async () => { if (st().sibuk) return; const sb = BK.bkSambungan(lokal()); if (sb) return set({ kabar: sb, kabarAwas: true });", "bkBatal: async () => { if (st().sibuk) return; const sb = BK.bkSambungan(lokal()); if (sb) return set({ yakinBatalB: null, kabar: sb, kabarAwas: true });"]),
    ('putaran 3 AAL4 · firebase.js menyetor tanda salinan perangkat (fromCache) per koleksi ke toko.js', ["setelDariCache(k.nama, _dariCache[k.nama]);"], 'baru/js/data/firebase.js'),
    ('putaran 3 AAL5 · firebase.js mencatat HAPUS yang menunggu server per kiriman sampai commit selesai', ["setelHapusTertunda(idKiriman, H);", ".finally(() => { setelHapusTertunda(idKiriman, null);"], 'baru/js/data/firebase.js'),
    ('putaran 4 P4-3 · callback progres arsip membaca status sesudah SETIAP potongan, termasuk yang terakhir (bentuk yang disuntik ke kotak pasir)', [UANG_TIAP_POTONGAN]),
    ('putaran 4 P4-5 · lembar K6 sesudah kunci memakai kalimat pita (bkKalimatPeriksa), bukan ringkasan banding "TIDAK SAMA"', ["${s.sesudahLive ? (BK.bkKalimatPeriksa(s.sesudahLive.baris ? s.sesudahLive : null) || B.ringkas) + ' (diperiksa ulang dari mesin sesudah kunci)' : B.ringkas}"]),
    ('putaran 4 P4-1 · Kunci mencatat perangkat ini sebagai pemegang (lokal() ke susunKunci)', ["arsipNama: s.arsipNama }, waktu(), lokal()); if (r.tolak) return set({ siapKunci: false,"]),
    ('putaran 4 P4-1 · Lanjutkan & Batalkan hanya dari pemegang — dicek sebelum arsip dibaca; susun* menerima lokal()', ["const bp = BK.bkBukanPemegang(KM.tahun, lokal()); if (bp) return set({ kabar: bp, kabarAwas: true });", "const bp = BK.bkBukanPemegang(tahun, lokal()); if (bp) return set({ yakinBatalB: null, kabar: bp, kabarAwas: true });", "const Lj = BK.lanjutBuku(KM.tahun, lokal());", "const r = BK.susunBatal(tahun, arsip, waktu(), lokal());"]),
    ('putaran 4 P4-1 · kiriman berikutnya (tutup buku & pembatalan) berhenti bila perangkat ini bukan lagi pemegangnya', ["const bpK = BK.bkBukanPemegang(tahun, lokal()); if (bpK) { set({ sibuk: false, progres: null, kabar: bpK, kabarAwas: true }); return false; }\n      let h = null; try { h = await tulisDokumen(k.dokumen, k.hapus || [], { tunggu: true });"]),
    ('putaran 4 P4-2 · tombol ambil alih di pita perangkat lain; dua ketukan & syaratnya dijaga BK.susunAmbilAlih', ["data-aksi=\"bkAmbilAlih\">${KM && s.yakinAmbilB === KM.tahun ? 'ketuk sekali lagi · ambil alih' : 'ambil alih'}", "const r = BK.susunAmbilAlih(KM.tahun, lokal(), waktu(), st().yakinAmbilB === KM.tahun); if (r.perluYakin) return set({ yakinAmbilB: KM.tahun, kabar: r.tolak, kabarAwas: true });"]),
    ('putaran 4 P4-1 · pita K6 di perangkat lain: keadaan + kalimat pemegang, TANPA tombol lanjutkan / batalkan / selesai', ["const bukanP = KM ? BK.bkBukanPemegang(KM.tahun, lokal()) : '';", "${bukanP ? pitaBukan : h`<div class=\"hg-pil\"><div class=\"seg aktif ${s.sibuk ? 'mati' : ''}\" data-aksi=\"bkLanjut\">", "${bukanP ? pitaBukan : h`<div class=\"hg-pil\"><div class=\"seg aktif ${s.sibuk ? 'mati' : ''}\" data-aksi=\"bkCadangan\""]),
]
# sanggahan paket A: jangkar kontrol yang dipakai lebih dari satu kontrol
SUSULAN_SARING = "const daftar = A.daftar.filter((x) => !sudah[x.koleksi + '|' + x.id] && !tinggal[x.koleksi + '|' + x.id]);"
JAM_RESET_BARU = '\n'.join([
    "if (j === 0) return 14; if (j === 23) return 15; } catch (e) { /* tanpa data zona */ }",
    "  const y = Number(d.slice(0, 4)); const minggu = (bln, ke) => { const a = new Date(Date.UTC(y, bln, 1)); return new Date(Date.UTC(y, bln, 1 + ((7 - a.getUTCDay()) % 7) + (ke - 1) * 7)).toISOString().slice(0, 10); };",
    "  return d > minggu(2, 2) && d <= minggu(10, 1) ? 14 : 15;"])
JAM_RESET_LAMA = JAM_RESET_BARU.replace("if (j === 0) return 14; if (j === 23) return 15; }", "void j; }").replace("return d > minggu(2, 2) && d <= minggu(10, 1) ? 14 : 15;", "return d >= minggu(2, 2) && d < minggu(10, 1) ? 14 : 15;")

RUSAK = [
    ('S-AWAL · kekayaan saat titik kas dibaca mesin sesudah arsip (stok 31 Des nol)', 'baru/js/layar/laporan-logika.js', "lpTutup(t.tanggal) ? lpNeracaArsip(t.tanggal).N : ingatNeraca(t.tanggal)", "ingatNeraca(t.tanggal)"),
    ('S-AWAL · Jurnal memajang angka silang saldo pembuka sebagai sebab', 'baru/js/layar/jurnal-logika.js', "const pecahanLayar = bawa === null ? pecahan :", "const pecahanLayar = true ? pecahan :"),
    ('S-AWAL · HPP periode Januari: stok awal nol', 'baru/js/layar/susut-harga-logika.js', "(arsip ? NA : ingatNeraca(d))", "ingatNeraca(d)"),
    ('S-AWAL · HPP periode Januari: saldo pembuka dijumlah dua kali', 'baru/js/layar/susut-harga-logika.js', " || (N0 && arsip && b.tutupBuku)", ""),
    ('S-PINDAH · takar tahun yang ditutup terhitung pindah nama lagi sesudah arsip (cacat 1 Jan 2027)', 'baru/js/layar/jual-logika.js', "const akhirTutup = era === null ? '' : era + '-12-31';\n  ambilWadahLiteran()", "const akhirTutup = '';\n  ambilWadahLiteran()"),
    # ---- owner 26 Nov 2026 ("Terima + tambal 31 Des"): catatan sesudah tutup hari 31 Des ikut titik tutup buku & kas akhir bulan
    ('Tambal 31 Des · 12 baris & titik tutup buku tanpa catatan susulan (cacat lama)', 'baru/js/layar/tutup-buku-logika.js', "const K = ugSaldoDenganSusulan(sampaiKas || sampai, titikPakai || null);", "const K = saldoKantong(sampaiKas || sampai, titikPakai);"),
    ('Tambal 31 Des · patokan hari ini saat kunci tanpa susulan titik sekarang (periksa ulang sesudah kunci TIDAK SAMA, gladi pintu)', 'baru/js/layar/tutup-buku-logika.js', "const K = ugSaldoDenganSusulan(sampaiKas || sampai, titikPakai || null);", "const K = titikPakai ? ugSaldoDenganSusulan(sampaiKas || sampai, titikPakai) : saldoKantong(sampaiKas || sampai);"),
    ('Tambal 31 Des · patokan tutup buku tanpa jam pasang', 'baru/js/layar/tutup-buku-logika.js', "const pasang = (x) => (ugPasangDari(x) ? { diubahPada: ugPasangDari(x) } : {});", "const pasang = (x) => ({});"),
    ('Tambal 31 Des · Batalkan mengembalikan titik tanpa jam pasang aslinya (susulan hilang lagi)', 'baru/js/layar/tutup-buku-logika.js', ", ugPasangDari(acara.titikSebelum) ? { dipasangPada: ugPasangDari(acara.titikSebelum) } : {}); awal.push(", "); awal.push("),
    ('Tambal 31 Des · kas akhir bulan Laporan tanpa catatan susulan', 'baru/js/layar/laporan-logika.js', "const K = ugSaldoDenganSusulan(akhir, t);", "const K = saldoKantong(akhir, t);"),
    # paket A (UK-11): salinan tutup hari — jam pasang dari tanggal + jam tutup, bukan diubahPada (dicap ulang tiap dokumennya ditulis lagi)
    ('UK-11 · patokan 31 Des dari salinan tutup hari memakai diubahPada dokumen', 'baru/js/layar/tutup-buku-logika.js', "P.dipasangPada ? { diubahPada: P.dipasangPada } : {}", "th.diubahPada ? { diubahPada: th.diubahPada } : {}"),
    ('UK-11 · kas akhir bulan memakai diubahPada dokumen tutup hari', 'baru/js/layar/laporan-logika.js', "  const t = wtPatokanDariTutup(d);\n  const K = ugSaldoDenganSusulan(akhir, t);", "  const t = Object.assign(wtPatokanDariTutup(d), { dipasangPada: String(d.diubahPada || '') });\n  const K = ugSaldoDenganSusulan(akhir, t);"),
    ('Tambal 31 Des · susulan juga untuk patokan yang dipasang hari lain (dihitung dua kali)', 'baru/js/layar/waktu-tutup-logika.js', "if (!d || !isFinite(d.getTime()) || hariIniIso(d) !== t.tanggal) return () => false;", "if (!d || !isFinite(d.getTime())) return () => false;"),
    # ---- Tahap 6 (owner 25 Nov 2026, "bawa berat asli"): saldo pembuka membawa berat asli karung sisa kedatangan ikut timbang
    ('Tahap 6 · saldo pembuka tanpa berat asli (karung sisa dianggap 50 kg lagi)', 'baru/js/layar/tutup-buku-logika.js', "baris(x.sisaKg, x.sisaKg * x.hppPerKg, 0), ba ? { beratAsli: ba } : {}, tAsal(0)));", "baris(x.sisaKg, x.sisaKg * x.hppPerKg, 0), {}, tAsal(0)));"),
    # ---- modal FIFO menyeberang tahun (owner 25 Nov 2026: "bangun per kedatangan" + "simpan apa adanya")
    ('Modal per kedatangan · saldo pembuka satu baris rata-rata (cara lama)', 'baru/js/layar/tutup-buku-logika.js', "const ir = bkIrisanModal(stokK[x.merk]);", "const ir = null;"),
    ('Modal per kedatangan · irisan terbaru dulu', 'baru/js/layar/tutup-buku-logika.js', "return out.length > 1 ? out : null;\n}", "return out.length > 1 ? out.reverse() : null;\n}"),
    ('Modal per kedatangan · sisa melebihi jejeran tidak dinilai lapisan pertama', 'baru/js/layar/tutup-buku-logika.js', "  if (P < 0) taruh(-P, L[0].harga);\n", ""),
    ('Modal per kedatangan · karung dibawa semua irisan (karung dobel)', 'baru/js/layar/tutup-buku-logika.js', "jumlahKarung: i === 0 ? Math.floor(x.sisaKg / beratUtama) : 0,", "jumlahKarung: Math.floor(x.sisaKg / beratUtama),"),
    ('Modal per kedatangan · berat asli seluruhnya di irisan pertama (tidak dibagi)', 'baru/js/layar/tutup-buku-logika.js', "pb && pb[i].length ? { beratAsli: pb[i] } : {}", "ba && i === 0 ? { beratAsli: ba } : {}"),
    ('Modal per kedatangan · karung terakhir keluar tidak dibawa irisan pertama', 'baru/js/layar/tutup-buku-logika.js', "if (i === 0 && j === 0 && !out[0].length && ba[0].keluar !== undefined) p.keluar = ba[0].keluar; ", ""),
    ('Nilai apa adanya · baris tunggal dibulatkan seperti dulu (Rp1 loncat)', 'baru/js/layar/tutup-buku-logika.js', "baris(x.sisaKg, x.sisaKg * x.hppPerKg, 0)", "baris(x.sisaKg, Math.round(x.sisaKg * x.hppPerKg), 0)"),
    ('Nilai apa adanya · irisan dibulatkan per baris', 'baru/js/layar/tutup-buku-logika.js', "merkList.push(Object.assign(baris(s.kg, s.rp, i)", "merkList.push(Object.assign(baris(s.kg, Math.round(s.rp), i)"),
    ('Nilai apa adanya · langkah 4 menjumlah rupiah beras tanpa pembulatan per merek', 'baru/js/layar/tutup-buku-logika.js', "j.beras = Object.keys(rpMerek).reduce((a, k) => a + Math.round(rpMerek[k]), 0);", "j.beras = Object.keys(rpMerek).reduce((a, k) => a + rpMerek[k], 0);"),
    ('Modal per kedatangan · ringkasan berita acara per irisan (tidak digabung per buku)', 'baru/js/layar/tutup-buku-logika.js', "if (a && tanpaKg(a) === tanpaKg(r)) a.kg = Math.round((a.kg + r.kg) * 100) / 100; else beras.push(r); });", "beras.push(r); });"),
    ('Tahap 6 · potongan pembuka tidak dibaca (satu lapisan faktor 1)', 'baru/js/layar/berat-asli-logika.js', "const P = baPotonganPembuka(b, m);", "const P = null;"),
    ('Tahap 6 · sisa 31 Des ikut kedatangan Januari', 'baru/js/layar/berat-asli-logika.js', "(baLapisan()[String(merk || '')] || []).filter((x) => x.tanggal <= String(c || ''));", "(baLapisan()[String(merk || '')] || []);"),
    ('Tahap 6 · potongan di batch yang bukan saldo pembuka ikut dipakai', 'baru/js/layar/berat-asli-logika.js', "const P = b && b.tutupBuku && m ? m.beratAsli : null;", "const P = m ? m.beratAsli : null;"),
    ('Tahap 6 · potongan yang tidak cocok dengan kg barisnya tetap dipakai', 'baru/js/layar/berat-asli-logika.js', "return Math.abs(P.reduce((a, p) => a + Number(p.kg), 0) - Number(m.totalKg)) < 0.01 ? P : null;", "return P;"),
    ('Tahap 6 · berat rata-rata, bukan karung terlama dulu', 'baru/js/layar/berat-asli-logika.js', "return seg.some((s) => Math.abs(s.faktor - 1) > BA_EPS) || Math.abs(keluar - 1) > BA_EPS ? seg : null;",
     "return seg.some((s) => Math.abs(s.faktor - 1) > BA_EPS) ? [{ kg: Number(sisaKg), faktor: Number(sisaKg) / seg.reduce((a, s) => a + s.kg / s.faktor, 0), dari: '' }] : null;"),
    ('Tahap 6 · karung terakhir keluar tidak dibawa (retur tanpa nota sesudah tutup buku memakai berat sisa)', 'baru/js/layar/berat-asli-logika.js', "if (Math.abs(keluar - seg[0].faktor) > BA_EPS) seg[0].keluar = keluar;", ""),
    ('Tahap 6 · retur tanpa nota mengabaikan karung terakhir keluar dari saldo pembuka', 'baru/js/layar/berat-asli-logika.js', "(i === 0 && L[0].keluar !== undefined ? L[0].keluar : f)", "f"),
    ('Tahap 6 · tanggal kedatangan asal tidak terbawa potongan', 'baru/js/layar/berat-asli-logika.js', "dari: String(p.dari || b.tanggal || ''), i, j,", "dari: String(b.tanggal || ''), i, j,"),
    # ---- siap 2027 (owner 7 Okt, paket A)
    ('A1 · alasan putusan tidak dinilai (kurang dari 5 huruf diterima)', 'baru/js/layar/tutup-buku-logika.js', "const bkAlasanCukup = (a) => String(a || '').trim().length >= 5;", "const bkAlasanCukup = (a) => true;"),
    ('A1 · kunci tanpa gerbang di pintu masuk (hari belum diputus / minus lolos)', 'baru/js/layar/tutup-buku-logika.js', "if (gTolak.length) return { tolak: 'Periksa dulu belum beres — '", "if (false) return { tolak: 'Periksa dulu belum beres — '"),
    ('A1 · putusan riwayat kunci bulan tidak dipakai ulang', 'baru/js/layar/tutup-buku-logika.js', "if (r && r.aksi === 'kunci') (r.hari || []).forEach(", "if (false) (r.hari || []).forEach("),
    ('A1 · berita acara tanpa putusan hari', 'baru/js/layar/tutup-buku-logika.js', "    putusanHari: G.hari.map((h) => ({ iso: h.iso,", "    putusanHariLama: G.hari.map((h) => ({ iso: h.iso,"),
    ('A3 · tanda indukUkuran tidak dibawa (buku 25 kg terdampar)', 'baru/js/layar/tutup-buku-logika.js', "(pas.length ? pas : baris.slice(0, 1)).forEach((r) => { r.indukUkuran = pu[k].induk; });", "void pas;"),
    ('A3 · buku berstok 0 tidak lahir lagi', 'baru/js/layar/tutup-buku-logika.js', "Object.keys(stokK).concat(Object.keys(pw)).sort().forEach((k) => {", "Object.keys(pw).sort().forEach((k) => {"),
    ('A3 · kemasan adukan yang dibuka jadi karung wadah lagi', 'baru/js/layar/tutup-buku-logika.js', "else if (bw[r.merk] && bw[r.merk].jenis === 'adukan') r.bukuAdukan = asliAdukan[r.merk] || bw[r.merk].wadah; else if (bw[r.merk]) r.karungWadah", "else if (bw[r.merk]) r.karungWadah"),
    ('A3 · tanda gabung balik ke induk tidak dibawa', 'baru/js/layar/tutup-buku-logika.js', "if (ug[r.merk]) r.digabungKe = ug[r.merk];", ""),
    ('A3 · toko.js tidak membaca tanda gabung dari baris pembuka', 'baru/js/data/toko.js', "if (m && m.merk && m.digabungKe && !out[String(m.merk)]) out[String(m.merk)] = String(m.digabungKe);", ""),
    ('A3 · merek pemasok kelas tidak dibawa', 'baru/js/layar/tutup-buku-logika.js', "if (pemasokKelas[r.merk]) r.merkPemasok = pemasokKelas[r.merk];", ""),
    ('A3 · kemasan berstok 0 tidak lahir lagi (chip habis hilang dari rak)', 'baru/js/layar/tutup-buku-logika.js', "if (Math.abs(s.sisaUnit) > 1e-9) return;\n    d.push(", "return;\n    d.push("),
    ('A4 · modal owner tanpa saldo pembuka', 'baru/js/layar/tutup-buku-logika.js', "if (Math.abs(modal) >= 0.5) d.push({ koleksi: 'modalOwner',", "if (false) d.push({ koleksi: 'modalOwner',"),
    ('A4 · pembuka modal bertanggal 1 Jan (terbaca uang masuk)', 'baru/js/layar/tutup-buku-logika.js', "nominal: Math.round(Math.abs(modal)), tanggal: c, jam: '00:00',", "nominal: Math.round(Math.abs(modal)), tanggal: tglBuka, jam: '00:00',"),
    ('A4 · modal owner tanpa saringan pembuka bertahap', 'baru/js/data/toko.js', "export function ambilModalOwner() { return bkSaring(_cache.modal); }", "export function ambilModalOwner() { return _cache.modal; }"),
    ('A4 · baris modal owner tidak dibandingkan', 'baru/js/layar/tutup-buku-logika.js', "  const lain = [{ id: 'modal',", "  const lain = [{ id: 'modalX',"),
    ('A5 · gerbang g6 dimatikan', 'baru/js/layar/tutup-buku-logika.js', "tanggalPendek(sampai), ok: !M.n,", "tanggalPendek(sampai), ok: true,"),
    ('A10 · gerbang pesanan ber-uang muka dimatikan', 'baru/js/layar/tutup-buku-logika.js', "teks: 'Tidak ada pesanan ber-uang muka yang belum jadi nota', ok: !UM.length,", "teks: 'Tidak ada pesanan ber-uang muka yang belum jadi nota', ok: true,"),
    ('A10 · gerbang titipan tablet dimatikan', 'baru/js/layar/tutup-buku-logika.js', "yang menunggu diputus', ok: !TT.length,", "yang menunggu diputus', ok: true,"),
    ('A10 · pintu masuk tidak memeriksa g8 & g9', 'baru/js/layar/tutup-buku-logika.js', " || g.id === 'g8' || g.id === 'g9') && !g.ok);", ") && !g.ok);"),
    ('A10 · uang muka pengembalian (minus) / tanggal Januari ikut dihitung', 'baru/js/layar/tutup-buku-logika.js', "if (m && m.tipe === 'bayar' && m.untukPesanan && String(m.tanggal || '') <= c)", "if (m && m.tipe === 'bayar' && m.untukPesanan)"),
    ('A10 · titipan bertanggal Januari ikut menahan', 'baru/js/layar/tutup-buku-logika.js', "(m.status || 'menunggu') === 'menunggu' && String(m.tanggal || '') <= c);", "(m.status || 'menunggu') === 'menunggu');"),
    ('A10 · g6 tetap menyuruh "kembalikan uangnya" untuk uang muka', 'baru/js/layar/tutup-buku-logika.js', "um[kunciPelanggan(o.nama)] ? 'uang muka pesanan", "false ? 'uang muka pesanan"),
    ('A5 · baris kemasan buta minus lagi', 'baru/js/layar/tutup-buku-logika.js', "if (!(Math.abs(s.sisaUnit) > 1e-9)) return; unit += s.sisaUnit;", "if (!(s.sisaUnit > 0)) return; unit += s.sisaUnit;"),
    ('A5 · bayar lebih ke pemasok tidak mengurangi baris utang', 'baru/js/layar/tutup-buku-logika.js', "const utangP = up.reduce((a, x) => a + x.totalUtang, 0) - tekorP,", "const utangP = up.reduce((a, x) => a + x.totalUtang, 0),"),
    ('A5 · baris pembuka beras minus dinilai minus (buta)', 'baru/js/layar/tutup-buku-logika.js', "{ if (Number(m.totalKg) > 0) rpMerek[m.merk] = (rpMerek[m.merk] || 0) + (Number(m.subtotalHarga) || 0); }", "{ rpMerek[m.merk] = (rpMerek[m.merk] || 0) + (Number(m.subtotalHarga) || 0); }"),
    ('A6 · patokan gaji sistem lama tidak dibawa berita acara', 'baru/js/layar/upah-logika.js', "  const k = upKunci(nama); let sampai = '';\n  ambilTutupBukuAcara()", "  const k = upKunci(nama); let sampai = ''; return sampai;\n  ambilTutupBukuAcara()"),
    ('A6 · upah Desember menulis biaya 2026 sesudah tutup buku', 'baru/js/layar/upah-logika.js', "!(tolakKunciTanggal(b + '-01', '') || upTahunDitutup(b) || b.slice(0, 4) < bulanBayar.slice(0, 4))", "!tolakKunciTanggal(b + '-01', '')"),   # paket E: kedua aturan tahun (tutup buku & beda tahun) dicabut bersama
    ('TB-1 · upah 31 Des membaca slip yang dibayar sesudahnya', 'baru/js/layar/tutup-buku-logika.js', "hitungUpah(o.nama, kini, 'tidak', null, { sampaiBayar: sampai }); const M = mulaiUpah(o.nama, sampai, sampai);", "hitungUpah(o.nama, kini, 'tidak'); const M = mulaiUpah(o.nama, sampai);"),
    ('TB-1 · mulaiUpah mengabaikan batas tanggal bayar', 'baru/js/layar/upah-logika.js', "if (batas && String(s.tanggal || '') > batas) return;", ""),
    ('E-R2 · orang dengan upah belum dibayar per 31 Des boleh dihapus sebelum tutup buku', 'baru/js/layar/upah-logika.js', 'if (H31.upah > 0) return { tolak:', 'if (false) return { tolak:'),
    ('TB-1b · hari Desember yang dibayar Januari tetap ditulis ke biaya Desember (ikut arsip, uang keluar hilang)', 'baru/js/layar/upah-logika.js', "upTahunDitutup(b) || b.slice(0, 4) < bulanBayar.slice(0, 4)", "upTahunDitutup(b)"),
    ('A6 · baris upah belum dibayar tidak dibandingkan', 'baru/js/layar/tutup-buku-logika.js', "{ id: 'upah', nama: 'Upah karyawan yang belum dibayar · '", "{ id: 'upahX', nama: 'Upah karyawan yang belum dibayar · '"),
    ('A7 · ringkasan tahun tidak ditulis di batch penanda', 'baru/js/layar/tutup-buku-logika.js', "  tanda.data.ringkasTahun = ringkasTahun(tahun);", ""),
    ('A7 · KR1 tidak memakai ringkasan', 'baru/js/data/toko.js', "if (Math.abs(ring - hidupLama) < 0.5) return info;", "return info;"),
    ('A7 · laju pakai tidak memakai ringkasan', 'baru/js/data/toko.js', "geser(R.laju.hari, 1); geser(hidup, -1);", "geser(hidup, -1);"),
    ('A7 · salinan rumus laju per hari bergeser dari mesin', 'baru/js/data/toko.js', "if ((p.jenis === 'karung' || p.jenis === 'repacking' || p.jenis === 'literan') && p.merkSumber) tb(h(t).kg, p.merkSumber, p.totalKg || 0);", "if ((p.jenis === 'karung' || p.jenis === 'literan') && p.merkSumber) tb(h(t).kg, p.merkSumber, p.totalKg || 0);"),
    ('A7 · daftar pelanggan tidak memakai ringkasan', 'baru/js/layar/pelanggan-logika.js', "  const RA = ringkasArsip();\n  if (RA && RA.pelanggan) {", "  const RA = null;\n  if (RA && RA.pelanggan) {"),
    ('A8 · jam reset kuota selalu 14.00 (zona Pasifik diabaikan)', 'baru/js/layar/tutup-buku-logika.js', "if (j === 0) return 14; if (j === 23) return 15; } catch", "return 14; } catch"),
    ('A8 · jam reset kembali ke aturan tanggal LAMA (meleset satu jam di Minggu pergantian Maret & November)', 'baru/js/layar/tutup-buku-logika.js', JAM_RESET_BARU, JAM_RESET_LAMA),
    ('A8 · tanpa data zona: aturan tanggal lama (meleset di hari pergantian)', 'baru/js/layar/tutup-buku-logika.js', "return d > minggu(2, 2) && d <= minggu(10, 1) ? 14 : 15;", "return d >= minggu(2, 2) && d < minggu(10, 1) ? 14 : 15;"),
    ('audit P2 · sisa baca hari itu tanpa baca ritual', 'baru/js/layar/tutup-buku-logika.js', "const sisaBaca = BATAS_SPARK.baca - ritual.baca;", "const sisaBaca = BATAS_SPARK.baca;"),
    ('audit P2 · kalimat pertama tidak menyuruh MENUTUP perangkat lain', 'baru/js/layar/tutup-buku-logika.js', "TUTUP aplikasi di iPhone/iPad/HP lain (bukan sekadar layar mati)", "matikan layar iPhone/iPad/HP lain"),
    ('audit P2 · sisa kurang dari sekali muat tidak disebut', 'baru/js/layar/tutup-buku-logika.js', "(sisaBaca < muat ? ', tidak cukup untuk satu perangkat lagi.' : '.')", "'.'"),
    ('audit P2 · MEPET kembali hanya menyalahkan tulisan toko', 'baru/js/layar/tutup-buku-logika.js', "'. Yang ikut menghabiskan kuota hari itu: tiap perangkat lain yang dibuka (±' + ANGKA(muat) + ' baca sekali buka), tiap muat ulang aplikasi, dan tulisan toko — tutup semua perangkat lain, jangan muat ulang, kerjakan saat toko tutup.'", "'. Tulisan toko hari itu ikut menghabiskan kuota — kerjakan saat toko tutup.'"),
    ('K11 · TIDAK MUAT: hari tutup toko = hari ritual (bukan besoknya)', 'baru/js/layar/tutup-buku-logika.js', "const besok = bkTambahHari(W.iso, 1);", "const besok = W.iso;"),
    ('K11 · TIDAK MUAT selalu dianggap satu hari tambahan (jumlah hari kuota diabaikan)', 'baru/js/layar/tutup-buku-logika.js', "const hariKuota = Math.max(1, ...R.map((x) => Math.ceil(x.n / x.batas)));", "const hariKuota = 2;"),
    ('K11 · jumlah hari kuota dari tulis saja (baca terberat diabaikan)', 'baru/js/layar/tutup-buku-logika.js', "const hariKuota = Math.max(1, ...R.map((x) => Math.ceil(x.n / x.batas)));", "const hariKuota = Math.max(1, Math.ceil(R[0].n / R[0].batas));"),
    ('K11 · beberapa hari kuota: toko tutup hanya besoknya', 'baru/js/layar/tutup-buku-logika.js', "toko TUTUP tiap hari mulai ' + tanggalPendek(besok) + ' sampai pita", "toko TUTUP ' + tanggalPendek(besok) + ' sampai pita"),
    ('K9 · berita acara tanpa kalimat modal awal', 'baru/js/layar/tutup-buku-logika.js', "  L.push(LP_KALIMAT_MODAL_AWAL, '');\n", ""),
    ('K9 · kalimat modal awal bergeser dari baris "Laba tinggal"', 'baru/js/layar/tutup-buku-logika.js', "'Laba tinggal   ' + rpA(sebelum.labaTinggal));", "'Laba tinggal   ' + rpA(sebelum.labaTinggal), '');"),
    ('audit P2 · ukuran berkas memakai 1 KB = 1.024 byte (beda dengan Finder/Files)', 'baru/js/layar/tutup-buku-logika.js', "const sat = b >= 1e6 ? String(Math.round(b / 1e5) / 10).replace('.', ',') + ' MB' : b >= 1000 ? ANGKA(Math.round(b / 1000)) + ' KB'", "const sat = b >= 1048576 ? String(Math.round(b / 104857.6) / 10).replace('.', ',') + ' MB' : b >= 1024 ? ANGKA(Math.round(b / 1024)) + ' KB'"),
    ('audit P2 · kabar unduhan tanpa jalan mencocokkan di Unduhan/Files', 'baru/js/layar/tutup-buku-logika.js', " — buka Unduhan/Files, pastikan berkasnya ada dan ukurannya sama, lalu salin ke luar perangkat ini.';", " — simpan juga satu salinan di luar HP';"),
    ('audit P2 · web app layar penuh tidak ditolak', 'baru/js/layar/tutup-buku-logika.js', "  return mandiri && !latihan ? 'Unduhan tutup buku", "  return false ? 'Unduhan tutup buku"),
    ('audit P2 · latihan ikut ditolak di web app layar penuh', 'baru/js/layar/tutup-buku-logika.js', "  return mandiri && !latihan ? 'Unduhan tutup buku", "  return mandiri ? 'Unduhan tutup buku"),
    ('audit P2 · pemeriksa layar penuh mengabaikan display-mode standalone', 'baru/js/layar/jual-logika.js', "|| (!!win && typeof win.matchMedia === 'function' && !!win.matchMedia('(display-mode: standalone)').matches)", ""),
    ('audit P2 (K2) · tanpa potret kembali menyuruh simpan PDF "Laporan Tahunan"', 'baru/js/layar/tutup-buku-logika.js', "dan simpan PDF untuk SPT: ' + bkPdfSpt(tahun) + '.", "dan simpan PDF Rekap pajak & Laporan Tahunan ' + tahun + ' untuk SPT."),
    ('A8 · peringatan MEPET tidak pernah muncul', 'baru/js/layar/tutup-buku-logika.js', "mepet = R.filter((x) => x.n <= x.batas && x.n > 0.8 * x.batas);", "mepet = R.filter((x) => false);"),
    ('A9 · susulan disapu sebagai sisa arsip (lanjutkan arsip)', 'baru/js/layar/tutup-buku-logika.js', "if (a.status === 'terkunci') { const A0 = bkArsipHabis(tahun) ? null : arsipBuku(tahun);", "if (a.status === 'terkunci') { const A0 = arsipBuku(tahun);"),
    ('A9 · hasil periksa tidak dibekukan bila ada catatan susulan', 'baru/js/layar/tutup-buku-logika.js', "(sisa && !habis)", "sisa"),
    ('A9 · susulan tidak terdeteksi', 'baru/js/layar/tutup-buku-logika.js', "  if (!a || !(a.status === 'selesai' || (a.status === 'terkunci' && bkArsipHabis(t)))) return null;", "  return null;"),
    ('A9 · "sudah dicatat" tidak menyembunyikan apa pun', 'baru/js/layar/tutup-buku-logika.js', SUSULAN_SARING, "const daftar = A.daftar.filter((x) => !tinggal[x.koleksi + '|' + x.id]);"),
    ('A9 · pesanan yang sengaja tertinggal (belum tuntas) disebut susulan begitu dibayar Januari', 'baru/js/layar/tutup-buku-logika.js', SUSULAN_SARING, "const daftar = A.daftar.filter((x) => !sudah[x.koleksi + '|' + x.id]);"),
    ('A9 · hasil periksa saat arsip habis tidak mencatat pesanan yang tertinggal', 'baru/js/layar/tutup-buku-logika.js', "    tertinggal: bkTertinggalKini(tahun), sesudahKunci:", "    tertinggal: [], sesudahKunci:"),
    ('A9 · berita acara selesai tidak mencatat pesanan yang tertinggal', 'baru/js/layar/tutup-buku-logika.js', "periksaUlang, susulan, tertinggal, langkah:", "periksaUlang, susulan, langkah:"),
    ('A9 · pengeluaran telat memakai kalimat nota (tanpa kalimat pengeluaran)', 'baru/js/layar/tutup-buku-logika.js', "const keluar = daftar.filter((x) => x.koleksi === 'pengeluaranHarian');", "const keluar = [];"),
    ('A4 · pembuka modal (31 Des) terbaca tarik modal = ambil pribadi Desember', 'baru/js/layar/uang-logika.js', "&& !m.pinjaman && !m.tutupBuku && dlm(m.tanggal)", "&& !m.pinjaman && dlm(m.tanggal)"),
    ('A4 · buku owner: pembuka modal tampil sebagai setoran / penarikan (dan bukti setoran)', 'baru/js/layar/owner-toko-logika.js', "    if (m.tutupBuku) { rows.push(", "    if (false) { rows.push("),
    ('A4 · buku kas 31 Des menampilkan pembuka modal sebagai gerakan uang', 'baru/js/layar/laporan-logika.js', "r.t === iso && !pembukaModal[String(r.id)]", "r.t === iso"),
    ('era · cap era cadangan dihitung sendiri lagi (dua tempat, tanpa modal owner)', 'baru/js/layar/sistem-logika.js', "export function ssEraTutupBuku() { return eraBuku(); }",
     "export function ssEraTutupBuku() { let t = null; ['batch', 'piutang', 'kasbon', 'produksi', 'bahanKemasan', 'bahanLiteran', 'utangPemasok', 'utangOwner', 'amplop'].forEach((c) => cacheMentah(c).forEach((x) => { if (x && x.tutupBuku && pembukaBerlaku(x)) { const n = Number(x.tahunDari); if (isFinite(n) && (t === null || n > t)) t = n; } })); return t; }"),
    ('A2 · Beranda tidak menyebut tutup buku tahun lalu', 'baru/js/layar/tutup-buku-logika.js', "if (T.bolehSungguhan && !bkTahunSelesai(T.tahun).ok) {", "if (false) {"),
    ('saldo pembuka tidak dipecah (sekali kirim)', 'baru/js/layar/tutup-buku-logika.js', "const Pt = kpPotong((pintu ? [{ dokumen: [pintu] }] : []).concat(P.dokumen.filter((x) => x !== tanda).map((x) => ({ dokumen: [x] }))",
     "const Pt = { potongan: [{ dokumen: P.dokumen.concat(penanda, [{ koleksi: 'tutupBukuAcara', data: acara }]), get: 0 }] } || kpPotong((pintu ? [{ dokumen: [pintu] }] : []).concat(P.dokumen.filter((x) => x !== tanda).map((x) => ({ dokumen: [x] }))"),
    ('mesin melihat pembuka yang belum selesai (saringan data mati)', 'baru/js/data/toko.js', "const bkSaring = (arr) => { const s = arr.filter(pembukaBerlaku);", "const bkSaring = (arr) => { return arr; const s = arr.filter(pembukaBerlaku);"),
    ('§8 no. 1 · HP staf: pembuka tanpa penanda tetap terlihat (saringan hanya dari berita acara)', 'baru/js/data/toko.js', "return !k.sembunyi[t] && (!x.bertahap || !!k.penanda[t]); }", "return !k.sembunyi[t]; }"),
    ('§8 no. 1 · batch penanda ikut kiriman PERTAMA (bukan terakhir)', 'baru/js/layar/tutup-buku-logika.js', "const Pt = kpPotong((pintu ? [{ dokumen: [pintu] }] : []).concat(P.dokumen.filter((x) => x !== tanda).map((x) => ({ dokumen: [x] })), [{ dokumen: [tanda].concat(penanda,",
     "const Pt = kpPotong((pintu ? [{ dokumen: [pintu] }] : []).concat(P.dokumen.map((x) => ({ dokumen: [x] })), [{ dokumen: [].concat(penanda,"),
    ('§8 no. 1 · batal menghapus batch penanda TERAKHIR (bukan di kiriman pertama)', 'baru/js/layar/tutup-buku-logika.js', "const P = kpPotong([{ dokumen: awal, hapus: tanda }].concat(sisa.map((x) => ({ dokumen: [], hapus: [x] }))),",
     "const P = kpPotong([{ dokumen: awal, hapus: [] }].concat(sisa.map((x) => ({ dokumen: [], hapus: [x] })), [{ dokumen: [], hapus: tanda }]),"),
    # siap 2027: era = toko.js eraBuku (satu tempat, juga dibaca upah)
    ('era menghitung pembuka yang belum selesai', 'baru/js/data/toko.js', "if (x && x.tutupBuku && pembukaBerlaku(x)) { const n = Number(x.tahunDari);", "if (x && x.tutupBuku) { const n = Number(x.tahunDari);"),
    ('rencana tidak disimpan di server (berita acara berjalan tidak ikut kiriman 1)', 'baru/js/layar/tutup-buku-logika.js', "if (i === 0 && n > 1 && !dulu) dokumen.unshift(", "if (false) dokumen.unshift("),
    ('lanjut mengirim ulang kiriman yang sudah masuk', 'baru/js/layar/tutup-buku-logika.js', "const belumAda = a.pembuka.filter((x) => tanda.indexOf(x) < 0 && !dokDiCache(x.koleksi, x.data.id));", "const belumAda = a.pembuka.filter((x) => tanda.indexOf(x) < 0);"),
    ('lanjut tanpa memeriksa perubahan tahun lama', 'baru/js/layar/tutup-buku-logika.js', "const ub = bkBerubah(a); if (ub) return { tolak: ub };", "const ub = '';"),
    ('mulai baru saat pembatalan belum tuntas', 'baru/js/layar/tutup-buku-logika.js', "const tg = bkTertunda(tahun); if (tg) return { tolak: tg };", "const tg = '';"),
    ('§8 no. 2 · Lanjutkan menulis titik 31 Des walau titik kas sudah di Januari', 'baru/js/layar/tutup-buku-logika.js', "const akhir = bkTitikKini({ dokumen: tanda.concat(a.penanda || [], [{ koleksi: 'tutupBukuAcara', data: kunci }]) }, tahun);",
     "const akhir = { dokumen: tanda.concat(a.penanda || [], [{ koleksi: 'tutupBukuAcara', data: kunci }]) };"),
    ('§8 no. 3 · Lanjutkan memecah sisa dengan jam MULAI (bukan jam sekarang)', 'baru/js/layar/tutup-buku-logika.js', "[akhir]), dokDiCache, new Date(Date.now()), { sampai: kunciSampai(), pintu: bkPintuPakai(pintu, wP) });",
     "[akhir]), dokDiCache, new Date(a.rencana.dibuat), { sampai: kunciSampai(), pintu: bkPintuPakai(pintu, wP) });"),
    ('batal tidak dipecah', 'baru/js/layar/tutup-buku-logika.js', "const P = kpPotong([{ dokumen: awal, hapus: tanda }].concat(sisa.map((x) => ({ dokumen: [], hapus: [x] }))), dokDiCache, ugKiniDari(w), { sampai: kunciSampai(), pintu: bkPintuPakai(pintu, w) });",
     "const P = { potongan: [{ dokumen: awal, hapus, get: 0 }] };"),
    ('titik kas tahun hanya dari titik kas sekarang', 'baru/js/layar/tutup-buku-logika.js', "const th = ambilTutupHari().filter((d) => d && d.tanggal && d.tanggal <= c && d.titik)", "const th = ambilTutupHari().filter((d) => false)"),
    ('titik 2 Jan ditimpa titik 31 Des', 'baru/js/layar/tutup-buku-logika.js', "const titik = K.ada && T0 && T0.dari === 'titikKas' ? {", "const titik = K.ada && T0 ? {"),
    ('tutup hari tidak menyimpan titik di dokumennya', 'baru/js/layar/tutup-hari-logika.js', "dokTutup.titik = { laci: titik.laci,", "dokTutup.titikLain = { laci: titik.laci,"),
    ('kemajuan menyebut tahun berjalan, bukan tahun yang terkunci', 'baru/js/layar/tutup-buku-logika.js', "  if (!a) return null; const tahun = Number(a.tahun);", "  if (!a) return null; const tahun = Number(a.tahun) + (a.status === 'terkunci' ? 1 : 0);"),
    ('§8 no. 4 · Lanjutkan & Batalkan tidak memeriksa antrean perangkat', 'baru/js/layar/tutup-buku-logika.js', "  const nT = bkTunda(tahun); if (nT) return { tolak: bkKalimatTunda(tahun, nT) };\n  const ub = bkBerubah(a);", "  const ub = bkBerubah(a);"),
    ('§8 no. 4 · pita tidak memeriksa antrean perangkat', 'baru/js/layar/tutup-buku-logika.js', "  const nT = bkTunda(tahun); if (nT) return { tahun, fase: 'tunggu', tunda: nT, teks: bkKalimatTunda(tahun, nT) };", "  const nT = 0;"),
    ('§8 no. 5 · Lanjutkan memakai patokan periksa ulang dari saat MULAI', 'baru/js/layar/tutup-buku-logika.js', "const kunci = Object.assign({}, a, { status: 'terkunci', hariIni: HI });", "const kunci = Object.assign({}, a, { status: 'terkunci', hariIniBaru: HI });"),
    ('§8 no. 6 · selesai tanpa memeriksa arsip & periksa ulang', 'baru/js/layar/tutup-buku-logika.js', "  const sisa = bkArsipHabis(tahun) ? 0 : arsipBuku(tahun).n; if (sisa) return { tolak: ANGKA(sisa) + ' catatan '", "  const sisa = 0; if (sisa) return { tolak: ANGKA(sisa) + ' catatan '"),
    ('§8 no. 6 · selesai menerima periksa ulang yang beda tanpa ketukan kedua', 'baru/js/layar/tutup-buku-logika.js', "  if (kal && !yakin) return {", "  if (kal && !yakin && false) return {"),
    ('§8 no. 7 · pembatalan yang berhenti di kiriman 1 menyuruh "Lanjutkan"', 'baru/js/layar/tutup-buku-logika.js', "return awal + (ke === 1 ? ' Kiriman ini tidak masuk", "return awal + (false ? ' Kiriman ini tidak masuk"),
    ('§8 no. 7 · tutup buku yang berhenti di kiriman 1 menyuruh "Lanjutkan"', 'baru/js/layar/tutup-buku-logika.js', "return awal + (ke === 1 ? ' Tidak ada yang masuk", "return awal + (false ? ' Tidak ada yang masuk"),
    ('§8 no. 8 · mulai baru membawa tanggal pembatalan lama', 'baru/js/layar/tutup-buku-logika.js', "delete acara.dariStatus; delete acara.dibatalkanPada; delete acara.dibatalkanTanggal;", "delete acara.dariStatus;"),
    ('§8 no. 9 · daftar periksa Kunci bulan tidak melihat tutup buku setengah jalan', 'baru/js/layar/kunci-periode-logika.js', "tambah({ id: 'tutupBukuTuntas', blokir: true, ok: !KMb,", "tambah({ id: 'tutupBukuTuntas', blokir: true, ok: true || !KMb,"),
    ('putaran 3 AAL1 · arsip tidak berhenti walau tutup buku dibatalkan dari perangkat lain', 'baru/js/layar/tutup-buku-logika.js', "const a = bkAcara(tahun); if (a && a.status === 'terkunci') return bkBukanPemegang(tahun, L);", "const a = bkAcara(tahun); if (true) return '';"),
    ('putaran 3 UTBU-1 · "selesai" & pita menghitung ulang periksa ulang (hasil yang dibekukan diabaikan)', 'baru/js/layar/tutup-buku-logika.js', "  if (!P || !Array.isArray(P.baris) || !bkPercobaan(a) ||", "  if (true ||"),
    ('putaran 3 UTBU-1 · hasil periksa ulang tidak disusun untuk dibekukan', 'baru/js/layar/tutup-buku-logika.js', "  if (!PU || !a || a.status !== 'terkunci' || (sisa && !habis) || bkBukanPemegang(tahun, L) || !bkPercobaan(a)) return { PU };", "  if (true) return { PU };"),
    ('putaran 4 P4-4 · hasil beku kembali ditulis di berita acara UTUH (berstatus terkunci)', 'baru/js/layar/tutup-buku-logika.js', "  return { PU, dokumen: [{ koleksi: 'pengaturan', data: periksaArsip }] };", "  return { PU, dokumen: [{ koleksi: 'tutupBukuAcara', data: Object.assign({}, a, { periksaArsip }) }, { koleksi: 'pengaturan', data: periksaArsip }] };"),
    ('putaran 4 P4-4 · hasil beku percobaan lama dipakai percobaan berikut (tanda percobaan diabaikan)', 'baru/js/layar/tutup-buku-logika.js', " || String(P.percobaan || '') !== bkPercobaan(a)) return periksaUlangBuku(tahun);", ") return periksaUlangBuku(tahun);"),
    ('putaran 3 UTBU-2 · baris yang tidak bisa dihitung mesin disebut TIDAK SAMA', 'baru/js/layar/tutup-buku-logika.js', "beda: PU.baris.filter((b) => b.tahu && b.b !== null && !b.sama)", "beda: PU.baris.filter((b) => b.tahu && !b.sama)"),
    ('putaran 3 AAL2 · batch penanda tahun lalu diarsipkan dalam urutan biasa (bisa lebih dulu dari pembukanya)', 'baru/js/layar/tutup-buku-logika.js', "const daftar = semua.filter((x) => !tanda(x)).concat(semua.filter(tanda));", "const daftar = semua;"),
    ('putaran 3 AAL3 · terkunci dengan saldo pembuka tidak lengkap tetap disebut fase arsip', 'baru/js/layar/tutup-buku-logika.js', "if (adaP < Number(a.nPembuka) && bkEra() === tahun) return {", "if (false) return {"),
    ('putaran 3 AAL4 · Lanjutkan & Batalkan jalan dari salinan perangkat / tanpa internet', 'baru/js/layar/tutup-buku-logika.js', "if (!(L && L.offline) && !basi) return '';", "if (true) return '';"),
    ('putaran 3 AAL5 · hapus yang menunggu server tidak dihitung tunggu', 'baru/js/layar/tutup-buku-logika.js', "  Object.keys(KOLEKSI_CACHE).forEach((c) => { n += hapusTertunda(KOLEKSI_CACHE[c]); });\n", ""),
    ('putaran 3 AAL6 · satu kiriman antre menyebut pita "… sudah masuk" (yang tidak akan muncul)', 'baru/js/layar/tutup-buku-logika.js', "'Sesudah itu: kalau pita ' + (total === 1 ?", "'Sesudah itu: kalau pita ' + (false ?"),
    ('putaran 3 AAL7 · pita menghitung kiriman rencana (bukan saldo pembuka yang sudah masuk)', 'baru/js/layar/tutup-buku-logika.js', "const P = a.pembuka || []; const sudah = P.filter((x) => !!dokDiCache(x.koleksi, x.data.id)).length;", "const P = (a.rencana || {}).kiriman || []; const sudah = 1;"),
    ('putaran 3 AAL7 · kiriman lanjutan dinomori menurut rencana saat mulai', 'baru/js/layar/tutup-buku-logika.js', "const k = { ke: i + 1, total: Pt.potongan.length, lanjutan: true,", "const k = { ke: i + 2, total: Pt.potongan.length + 1, lanjutan: true,"),
    ('putaran 3 AAL1 (susulan) · potongan yang mendarat sesudah pembatalan tidak dikembalikan', 'baru/js/layar/tutup-buku-logika.js', "if (!a || (a.status !== 'membatalkan' && a.status !== 'dibatalkan')) return [];", "if (true) return [];"),
    ('putaran 3 AAL1 (susulan) · tahun yang SELESAI ditutup perangkat lain ikut dikembalikan', 'baru/js/layar/tutup-buku-logika.js', "if (!a || (a.status !== 'membatalkan' && a.status !== 'dibatalkan')) return [];", "if (!a) return [];"),
    ('putaran 4 BP4R-2 · pembatalan lanjutan dari "dibatalkan" membawa pemegang lama', 'baru/js/layar/tutup-buku-logika.js', "  if (acara.status === 'dibatalkan') { const pg = bkPerangkatIni(L); if (pg) batal.pemegang = pg; }\n", ""),
    ('TRV6-EKOR · kalimat menyebut "perangkat lain" untuk jendela lain di perangkat yang sama', 'baru/js/layar/tutup-buku-logika.js', "String(L.idPerangkat || '') === String(p.id) ? 'jendela lain di perangkat ini' : 'perangkat lain';", "false ? 'jendela lain di perangkat ini' : 'perangkat lain';"),
    ('putaran 4 P4-1 · berita acara tidak mencatat pemegang', 'baru/js/layar/tutup-buku-logika.js', "const pg = bkPerangkatIni(L); if (pg) acara.pemegang = pg;", "const pg = null;"),
    ('putaran 4 P4-1 · percobaan ulang membawa pemegang percobaan lama', 'baru/js/layar/tutup-buku-logika.js', "  delete acara.pemegang;\n", "\n"),
    ('putaran 4 P4-1 · penjaga pemegang mati (perangkat mana pun boleh)', 'baru/js/layar/tutup-buku-logika.js', "  if (L && L.idPerangkat && String(L.idPerangkat) === String(p.id)) return '';", "  return '';"),
    ('putaran 4 P4-1 · Lanjutkan tidak memeriksa pemegang', 'baru/js/layar/tutup-buku-logika.js', "  const bp = bkBukanPemegang(tahun, L); if (bp) return { tolak: bp };\n  const nT = bkTunda(tahun);", "  const nT = bkTunda(tahun);"),
    ('putaran 4 P4-1 · Batalkan tidak memeriksa pemegang', 'baru/js/layar/tutup-buku-logika.js', "if (nT) return { tolak: bkKalimatTunda(tahun, nT) };\n  const bp = bkBukanPemegang(tahun, L); if (bp) return { tolak: bp };", "if (nT) return { tolak: bkKalimatTunda(tahun, nT) };"),
    ('putaran 4 P4-1 · selesai tidak memeriksa pemegang', 'baru/js/layar/tutup-buku-logika.js', "return { tolak: 'Kunci tahunnya dulu' };\n  const bp = bkBukanPemegang(tahun, L); if (bp) return { tolak: bp };", "return { tolak: 'Kunci tahunnya dulu' };"),
    ('putaran 4 P4-1 · penjaga arsip tidak memeriksa pemegang', 'baru/js/layar/tutup-buku-logika.js', "if (a && a.status === 'terkunci') return bkBukanPemegang(tahun, L);", "if (a && a.status === 'terkunci') return '';"),
    ('putaran 4 P4-2 · ambil alih tanpa syarat 60 menit berita acara diam', 'baru/js/layar/tutup-buku-logika.js', "if (menit === null || menit < 60) return {", "if (false) return {"),
    ('putaran 4 P4-2 · ambil alih walau pemegang masih berdenyut', 'baru/js/layar/tutup-buku-logika.js', "if (terakhir !== null && t - terakhir < 15 * 60000) return {", "if (false) return {"),
    ('putaran 4 P4-2 · ambil alih walau antrean perangkat ini belum kosong', 'baru/js/layar/tutup-buku-logika.js', "  if (nA) return { tolak: 'Ambil alih ditolak: '", "  if (false) return { tolak: 'Ambil alih ditolak: '"),
    ('putaran 4 P4-2 · ambil alih tanpa internet / dari salinan perangkat', 'baru/js/layar/tutup-buku-logika.js', "  const sb = bkSambungan(L); if (sb) return { tolak: sb };\n  if (koleksiDariCache('perangkatStatus'))", "  if (false)"),
    ('putaran 4 P4-2 · ambil alih sekali ketuk (tanpa kalimat peringatan)', 'baru/js/layar/tutup-buku-logika.js', "  if (!yakin) return { perluYakin: true,", "  if (false) return { perluYakin: true,"),
    ('putaran 4 P4-2 · percobaan berikut membawa jejak ambil alih lama', 'baru/js/layar/tutup-buku-logika.js', "  delete acara.pemegangLama; delete acara.diambilAlihPada;", "  delete acara.diambilAlihPada;"),
    ('putaran 4 P4-5 · sisi mesin yang tidak bisa dihitung ditandai "≠"', 'baru/js/layar/tutup-buku-logika.js', "tanda: !ada ? '' : !tahu || s === null ? '?' :", "tanda: !ada ? '' : !tahu ? '?' :"),
    ('pemeriksaan ulang kembali ke 1 Jan vs 31 Des', 'baru/js/layar/tutup-buku-logika.js', "return Object.assign(bandingBuku({ harta: H.baris, utang: [] }, o), { susulan: S.susulan, sesudahKunci: S.sesudahKunci });",
     "const B1 = barisBuku((tahun + 1) + '-01-01', (tahun + 1) + '-01-01'); const o1 = {}; B1.harta.concat(B1.utang).forEach((b) => { o1[b.id] = b.n; }); return bandingBuku({ harta: a.sebelum, utang: [] }, o1);"),
    # ---- TRV6-EKOR-1: ekor pembatalan (jalankanBatal uang.js dijalankan apa adanya — berkas yang dirusak ikut dibaca)
    ('TRV6-EKOR-1 · uang.js bentuk lama (ekor tanpa penjaga, sebelum tambalan)', 'baru/js/layar/uang.js', EKOR_BARU, EKOR_LAMA),
    ('TRV6-EKOR-1 · uang.js tidak memeriksa SEBELUM pengembalian pertama', 'baru/js/layar/uang.js', "try { cekEkor(); await kembalikan(r.pulih);", "try { await kembalikan(r.pulih);"),
    ('TRV6-EKOR-1 · uang.js tidak memeriksa SEBELUM arsip dibaca ulang', 'baru/js/layar/uang.js', "await kembalikan(r.pulih); cekEkor(); const sisaA", "await kembalikan(r.pulih); const sisaA"),
    ('TRV6-EKOR-1 · uang.js tidak memeriksa SEBELUM pengembalian kedua', 'baru/js/layar/uang.js', "const sisaA = await bacaArsipTahun(tahun); cekEkor(); if (sisaA.length)", "const sisaA = await bacaArsipTahun(tahun); if (sisaA.length)"),
    ('TRV6-EKOR-1 · uang.js tidak memeriksa SEBELUM berita acara dibatalkan', 'baru/js/layar/uang.js', "if (sisaA.length) await kembalikan(sisaA); cekEkor(); } catch (e) {", "if (sisaA.length) await kembalikan(sisaA); } catch (e) {"),
    ('TRV6-EKOR-1 · uang.js tidak memeriksa sesudah tiap potongan pengembalian', 'baru/js/layar/uang.js', "tadi = sudah; cekEkor(); potongTadi = []; });", "tadi = sudah; potongTadi = []; });"),
    ('TRV6-EKOR-1 · uang.js tidak mengarsipkan lagi potongan yang membuatnya berhenti', 'baru/js/layar/uang.js', "if (ulang.length) { try { await arsipkanDokumen(tahun, ulang); }", "if (false) { try { await arsipkanDokumen(tahun, ulang); }"),
    ('TRV6-EKOR-1 · uang.js mengarsipkan lagi potongan yang SAH kembali (lolos pemeriksaannya)', 'baru/js/layar/uang.js', "tadi = sudah; cekEkor(); potongTadi = []; });", "tadi = sudah; cekEkor(); });"),
    ('TRV6-EKOR-1 · penjaga ekor tidak membaca status (selain membatalkan boleh lanjut)', 'baru/js/layar/tutup-buku-logika.js', "if (a && a.status === 'membatalkan' && bkPercobaan(a) === String(percobaan || '') && !bkBukanPemegang(tahun, L)) return '';",
     "if (a && bkPercobaan(a) === String(percobaan || '') && !bkBukanPemegang(tahun, L)) return '';"),
    ('TRV6-EKOR-1 · penjaga ekor tidak membaca percobaan', 'baru/js/layar/tutup-buku-logika.js', "if (a && a.status === 'membatalkan' && bkPercobaan(a) === String(percobaan || '') && !bkBukanPemegang(tahun, L)) return '';",
     "if (a && a.status === 'membatalkan' && !bkBukanPemegang(tahun, L)) return '';"),
    ('TRV6-EKOR-1 · penjaga ekor tidak membaca pemegang', 'baru/js/layar/tutup-buku-logika.js', "if (a && a.status === 'membatalkan' && bkPercobaan(a) === String(percobaan || '') && !bkBukanPemegang(tahun, L)) return '';",
     "if (a && a.status === 'membatalkan' && bkPercobaan(a) === String(percobaan || '')) return '';"),
    ('TRV6-EKOR-1 · susunBatal tidak mencatat percobaan (penjaga ekor berbunyi palsu)', 'baru/js/layar/tutup-buku-logika.js', "percobaan: bkPercobaan(batal), ", ""),
    ('TRV6-EKOR-1 · arsip ulang di status mana pun (berjalan / membatalkan / dibatalkan ikut)', 'baru/js/layar/tutup-buku-logika.js', "if (!a || (a.status !== 'terkunci' && a.status !== 'selesai') || bkPercobaan(a) === String(percobaan || '')) return [];",
     "if (!a || bkPercobaan(a) === String(percobaan || '')) return [];"),
    ('TRV6-EKOR-1 · arsip ulang juga pada percobaan yang SAMA', 'baru/js/layar/tutup-buku-logika.js', "if (!a || (a.status !== 'terkunci' && a.status !== 'selesai') || bkPercobaan(a) === String(percobaan || '')) return [];",
     "if (!a || (a.status !== 'terkunci' && a.status !== 'selesai')) return [];"),
    ('TRV6-EKOR-1 · arsip ulang tidak pernah', 'baru/js/layar/tutup-buku-logika.js', "  return (daftar || []).map((x) => ({ koleksi: x.koleksi, id: x.idAsli, data: x.dok })); }", "  return []; }"),
]

if __name__ == '__main__':
    if '--kontrol' in sys.argv:
        kode = 0
        for st in STATIS:   # statis: jangkar pertama dibuang dari berkasnya → pemeriksa statis wajib melihatnya
            nama, wajib = st[0], st[1]; u0 = open(os.path.join(bundel_baru.AKAR, st[2] if len(st) > 2 else 'baru/js/layar/uang.js'), encoding='utf-8').read()
            if not all(x in u0 for x in wajib): print('KONTROL BASI  statis uang.js · ' + nama); kode = 3; continue
            u1 = u0.replace(wajib[0], ''); kurang = [x for x in wajib if x not in u1]
            print(('BERBUNYI ' if kurang else 'DIAM!!   ') + 'statis uang.js · ' + nama + ' dibuang → tidak ada: ' + ' | '.join(kurang)[:100])
            if not kurang: kode = 3
        l, g = utama(bundelan(), cek=False)
        print(('BERBUNYI ' if g else 'DIAM!!   ') + 'putaran 4 P4-3 · uang.js memeriksa status hanya bila masih ada potongan berikutnya (bentuk lama) → ' + (g[0][:140] if g else '-'))
        if not g: kode = 3
        for nama, berkas, lama, baru in RUSAK:
            asli = open(os.path.join(bundel_baru.AKAR, berkas), encoding='utf-8').read()
            if asli.count(lama) != 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            if berkas == 'baru/js/layar/uang.js': l, g = utama(bundelan(), uang=asli.replace(lama, baru))   # TRV6-EKOR-1: jalankanBatal dari berkas yang dirusak
            else:
                js = uji_kunci_periode.satu_lingkup('\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(
                    (asli.replace(lama, baru) if m == berkas else open(os.path.join(bundel_baru.AKAR, m), encoding='utf-8').read())) for m in MODUL]))
                l, g = utama(js)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    js = bundelan(); l, g = utama(js)
    for st in STATIS:
        nama, wajib = st[0], st[1]; u = open(os.path.join(bundel_baru.AKAR, st[2] if len(st) > 2 else 'baru/js/layar/uang.js'), encoding='utf-8').read()
        kurang = [x for x in wajib if x not in u]
        if kurang: g.append('statis uang.js · ' + nama + ' → tidak ada: ' + ' | '.join(kurang))
        else: l += 1
    for x in g: print('   ✗ ' + x[:400])
    print('TUTUP BUKU BERTAHAP (kotak pasir): %d lulus · %d gagal' % (l, len(g)))
    cad = sorted(glob.glob(os.path.join(bundel_baru.AKAR, '_privat', 'backup-batch-*.json')), key=os.path.basename)
    era = uji_kunci_periode.era_cadangan(cad[-1]) if cad else None
    if cad and not g and era: print('ASAP DATA TOKO (%s): dilewati — buku %s sudah ditutup di cadangan ini (ritual penuh atas cadangan SEBELUM tutup buku: --asap=…)' % (os.path.basename(cad[-1]), era))
    elif cad and not g:
        a, e = jalan(JAM + js + '\nvar CAD = ' + open(cad[-1], encoding='utf-8').read() + ';\n' + uji_kunci_periode.PUTUSAN_TIRUAN + ASAP)
        if a is None: print('ASAP JATUH: ' + e); sys.exit(2)
        print('ASAP DATA TOKO (%s) pada 5 Jan 2027: %s' % (os.path.basename(cad[-1]), json.dumps(a, ensure_ascii=False)))
        if a['salah']: sys.exit(2)
    # siap 2027: asap ritual penuh atas cadangan LOKAL (argumen --asap=… atau env TUTUP_BUKU_ASAP) — dilewati di CI (cadangan toko tidak pernah ada di repo)
    berkas = next((x.split('=', 1)[1] for x in sys.argv if x.startswith('--asap=')), '') or os.environ.get('TUTUP_BUKU_ASAP', '')
    if berkas and os.environ.get('GITHUB_ACTIONS'): print('ASAP SIAP 2027 dilewati (CI)')
    elif berkas and not g:
        a, salah = asap_2027(js, berkas)
        if a is not None:
            for h in a['hasil']:
                print('ASAP SIAP 2027 %s · putusan tiruan %d hari · kiriman %s · %d pembuka · %d arsip · %s · periksa ulang: %s · %s' % (h['jam'], h.get('belumDiputus', 0), h.get('kiriman'), h.get('pembuka', 0), h.get('arsip', 0), h.get('banding', '-'), h.get('periksaUlang', '-'), h.get('batal') or h.get('kunciJanuari', '-')))
                if h.get('notaJan') or h.get('irisan'): print('    modal per kedatangan (owner 25 Nov): %d buku ditulis per irisan modal%s%s' % (len(h.get('irisan') or []), (' · ' + '; '.join(h['irisan'])) if h.get('irisan') else '', (' · %d nota Januari tiruan sebelum ritual' % h['notaJan']) if h.get('notaJan') else ''))
                if h.get('betul') or h.get('beratAsli'): print('    berat asli di saldo pembuka (Tahap 6): %d buku%s%s' % (len(h.get('beratAsli') or []), (' — pembetulan 25 Nov %d baris' % h['betul']) if h.get('betul') else '', (' · ' + '; '.join(h['beratAsli'])) if h.get('beratAsli') else ''))
                print('    dibandingkan: %s · kuota ritual %s · batal %s (rencana %s, reset %s.00 WIB)' % (json.dumps(h.get('dibandingkan')), json.dumps(h.get('kuota', {}).get('ritual')), json.dumps(h.get('kuota', {}).get('batal')), h.get('kuota', {}).get('rencana'), h.get('kuota', {}).get('jam')))
        for x in salah: print('   ✗ ASAP ' + x[:500])
        print('ASAP SIAP 2027 (%s): %s' % (os.path.basename(berkas), 'LULUS' if not salah else '%d GAGAL' % len(salah)))
        if salah: sys.exit(2)
    sys.exit(1 if g else 0)
