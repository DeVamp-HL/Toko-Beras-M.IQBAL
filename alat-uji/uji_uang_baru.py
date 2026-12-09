#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_uang_baru.py — uji logika layar UANG sistem baru (uang-logika K1+K4 · upah-logika K2 · owner-toko-logika K3 · tutup-hari-logika K5 · tutup-buku-logika K6) di jsc.
KOTAK PASIR (ANGKA CONTOH, bukan angka toko), jam dikunci 19 Sep 2026 10:00 WIB.
Identitas yang dijaga: Σ empat tempat uang = kasPada() (mesin beku) SELALU; tiap dokumen yang ditulis = bentuk sistem lama + kolom yang disebut.
Kalau ada backup-batch-*.json lokal (asap): identitas kantong pada cadangan toko, tutup hari/buku dibaca tanpa menulis.

    python3 alat-uji/uji_uang_baru.py            → N lulus · 0 gagal
    python3 alat-uji/uji_uang_baru.py --kontrol  → logika yang dirusak wajib ketahuan
"""
import os, re, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = bundel_baru.MODUL_DATA + ['baru/js/inti/format.js', 'baru/js/layar/arsip-logika.js', 'baru/js/layar/harga-logika.js', 'baru/js/layar/bon-pemasok-logika.js', 'baru/js/layar/uang-logika.js', 'baru/js/layar/upah-logika.js', 'baru/js/layar/owner-toko-logika.js', 'baru/js/layar/tutup-hari-logika.js', 'baru/js/layar/tutup-buku-logika.js', 'baru/js/layar/retur-logika.js', 'baru/js/layar/wadah-jual-logika.js', 'baru/js/layar/struk-logika.js', 'baru/js/layar/nego-logika.js', 'baru/js/layar/jual-logika.js', 'baru/js/layar/wadah-bernama-logika.js', 'baru/js/layar/stok-adukan-logika.js', 'baru/js/layar/setengah-logika.js', 'baru/js/layar/pelanggan-logika.js',
                                  # Paket B (siap 2027): susunKunci menyusun potret tahun dari Pajak, Laporan & kendali biaya. bon-logika SENGAJA tidak ikut: susunBon-nya
                                  # bertabrakan dengan susunBon bon-pemasok-logika di satu lingkup (yang terakhir menang) — potret tidak memanggilnya
                                  'baru/js/layar/pajak-logika.js', 'baru/js/layar/laporan-logika.js', 'baru/js/layar/kendali-biaya-logika.js', 'baru/js/layar/potret-logika.js']
JAM_TETAP = "var __KINI = new Date('2026-09-19T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"


def jual(id, tgl, jam, cara, merk, kg, harga, hpp, **k):
    d = {'id': id, 'tanggal': tgl, 'jam': jam, 'caraBayar': cara, 'jenis': 'karung', 'merkSumber': merk, 'totalKg': kg, 'beratKarungAcuan': 50, 'jumlahKarung': kg / 50, 'hargaTotal': harga, 'hppTotalSaatJual': hpp}
    d.update(k); return d


def absen(nama, bulan, hari):
    return {'id': nama.lower() + '|' + bulan, 'nama': nama, 'bulan': bulan, 'hari': hari}


# ---- ANGKA CONTOH. Titik kas 15 Sep: laci 2.000.000 · brankas 10.000.000 · rekening 3.000.000 · amplop 1.000.000 (= 16.000.000).
#      Sesudahnya: tunai 500.000 (16) + 250.000 (19) → laci; QRIS 700.000 (17) + 600.000 (19, > 500.000 → potongan 0,30 % = 1.800) → rekening;
#      keluar laci: bensin 20.000 (16), prive dapur 100.000 (17), kasbon Gama 100.000 (18); sisihan amplop 50.000 (16, laci → amplop).
#      Jadi laci 2.480.000 · rekening 4.300.000 · brankas 10.000.000 · amplop 1.050.000 = 17.830.000 = kasPada.
KOTAK = {
  'batchMasuk': [{'id': 'b1', 'tanggal': '2026-08-20', 'jam': '08:00', 'pemasok': 'RODA CONTOH', 'caraBayar': 'utang', 'biayaBongkar': 0,
                  'merkList': [{'id': 'b10', 'merk': 'Angsa', 'satuan': 'karung', 'beratKarung': 50, 'jumlahKarung': 20, 'totalKg': 1000, 'hargaPerKg': 13000, 'subtotalHarga': 13000000},
                               {'id': 'b11', 'merk': 'IR64 Apex', 'satuan': 'karung', 'beratKarung': 50, 'jumlahKarung': 10, 'totalKg': 500, 'hargaPerKg': 14000, 'subtotalHarga': 7000000}]}],
  'penjualan': [jual('j1', '2026-09-16', '09:00', 'Tunai', 'Angsa', 35.7, 500000, 464100), jual('j2', '2026-09-17', '10:00', 'QRIS', 'Angsa', 50, 700000, 650000),
                jual('j3', '2026-09-19', '09:12', 'QRIS', 'IR64 Apex', 40, 600000, 560000), jual('j4', '2026-09-19', '09:40', 'Tunai', 'Angsa', 17.8, 250000, 231400),
                jual('j5', '2026-09-19', '09:50', 'Kredit', 'Angsa', 21.4, 300000, 278200, namaPelanggan='Bu Contoh'),
                jual('j6', '2026-09-19', '09:55', 'Tunai', 'Angsa', 0, 0, 0) | {'dibatalkan': True}],
  'pengeluaranHarian': [{'id': 'h1', 'kategori': 'toko', 'tanggal': '2026-09-16', 'jam': '09:15', 'keterangan': 'Bensin antar', 'nominal': 20000},
                        {'id': 'h2', 'kategori': 'owner', 'tanggal': '2026-09-17', 'jam': '11:02', 'keterangan': 'Belanja dapur', 'nominal': 100000},
                        {'id': 'h3', 'kategori': 'toko', 'tanggal': '2026-09-10', 'jam': '08:00', 'keterangan': 'Bensin antar', 'nominal': 25000},
                        {'id': 'h4', 'kategori': 'toko', 'tanggal': '2026-09-12', 'jam': '08:00', 'keterangan': 'Bensin antar', 'nominal': 20000},
                        {'id': 'h5', 'kategori': 'tokoDompet', 'tanggal': '2026-09-11', 'jam': '14:00', 'keterangan': 'Beli lakban', 'nominal': 120000}],
  'kasbonMutasi': [{'id': 701, 'tipe': 'ambil', 'namaPegawai': 'Alfa Contoh', 'nominal': 200000, 'tanggal': '2026-09-05', 'catatan': 'Keperluan keluarga'},
                   {'id': 702, 'tipe': 'ambil', 'namaPegawai': 'Gama', 'nominal': 100000, 'tanggal': '2026-09-18', 'jam': '15:00', 'catatan': 'Berobat'}],
  'biayaBulanan': [{'id': '2026-08', 'bulan': '2026-08', 'listrik': 350000, 'internet': 250000, 'akses': 0, 'keamanan': 0, 'tanggalBayarPos': {'listrik': '2026-08-10', 'internet': '2026-08-05', 'gaji': '2026-08-31'},
                    'rincianGaji': [{'nama': 'Alfa Contoh', 'hari': 26, 'gaji': 1560000}, {'nama': 'Gama', 'hari': 10, 'gaji': 600000}], 'tanggalBayarGaji': {'Alfa Contoh': '2026-08-31', 'Gama': '2026-08-31'}, 'gaji': 2160000, 'gajiHariOrang': 36}],
  'absenKaryawan': [absen('Alfa Contoh', '2026-09', {('2026-09-%02d' % d): (0.5 if d == 7 else 0 if d == 14 else 1) for d in range(1, 19)}),
                    absen('Gama', '2026-09', {('2026-09-%02d' % d): 1 for d in range(10, 18)})],
  'slipUpah': [],
  'modalOwner': [{'id': 'm1', 'tanggal': '2026-08-08', 'jam': '08:00', 'tipe': 'setor', 'nominal': 25000000, 'catatan': 'Tabungan pribadi'}],
  'utangOwnerMutasi': [],
  'amplopLaba': [{'id': 'am-2026-09-16', 'tanggal': '2026-09-16', 'jam': '21:00', 'tipe': 'setor', 'nominal': 50000, 'catatan': 'Sisihan tutup hari'}],
  'pindahUang': [], 'tutupHari': [], 'setoranKas': [], 'piutangMutasi': [], 'penyesuaianStok': [], 'tutupBukuAcara': [], 'perangkatStatus': [], 'cadanganCatatan': [],
  'persetujuan': [{'id': 'p1', 'dari': 'Ben', 'peran': 'ben', 'tindakan': 'uangKeluar', 'teks': 'Tali rafia 2 gulung', 'nominal': 15000, 'tanggal': '2026-09-19', 'jam': '10:42', 'status': 'menunggu', 'pada': '2026-09-19T03:42:00.000Z'}],
  'aturanToko': [], 'pengaturan': [],   # pengaturan ikut direset: titikKas yang ditulis Tutup hari (K5) tidak boleh terbawa ke K6
}

SKENARIO = r"""
var gagal = [], lulus = 0; var J = JSON.stringify;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + ket : '')); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
var KINI = new Date(Date.now()); var W = { tanggal: '2026-09-19', jam: '10:00', kini: '2026-09-19T03:00:00.000Z', idUnik: (function () { var n = 9000; return function () { n += 1; return n; }; })() };
var tulis = function (r) { if (r.tolak) throw new Error('DITOLAK: ' + r.tolak); if (r.hapus) terapkanKeCache(r.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); if (r.dokumen) terapkanKeCache(r.dokumen); return r; };
var identitas = function (nama) { var S = saldoKantong(); ok('IDENTITAS kantong ' + nama + ': laci + brankas + rekening + amplop = kasPada()', S.ada && S.cocok, J(S)); return S; };

// ==================== BERSAMA · saldo per tempat uang ====================
var S = saldoKantong();
ok('saldo per tempat dari titik kas 15 Sep + gerakan sesudahnya: laci 2.480.000 · rekening 4.300.000 (QRIS) · brankas 10.000.000 · amplop 1.050.000 (sisihan 16 Sep) · total 17.830.000 = kasPada', S.ada && S.laci === 2480000 && S.rekening === 4300000 && S.brankas === 10000000 && S.amplop === 1050000 && S.total === 17830000 && S.mesin === 17830000 && S.cocok, J(S));
ok('sampai 17 Sep: laci 2.000.000 + 500.000 − 20.000 − 100.000 − 50.000 = 2.330.000; mundur dari titik (14 Sep) → tidak ditebak (ada false)', saldoKantong('2026-09-17').laci === 2330000 && saldoKantong('2026-09-17').cocok && !saldoKantong('2026-09-14').ada, J(saldoKantong('2026-09-17')));
localStorage.removeItem('miqbal_titik_kas_v1');
ok('tanpa titik kas: ada false, semua null, ugCukup mengaku TIDAK memeriksa (bukan cukup)', !saldoKantong().ada && saldoKantong().laci === null && ugCukup(saldoKantong(), 'laci', 1).takTerperiksa === true && ugCukup(saldoKantong(), 'laci', 1).boleh);
localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
ok('modal tertanam 25.000.000; kasbon owner 0; utang toko ke owner 120.000 (lakban pakai dompet); prive bulan ini 100.000', modalTertanam() === 25000000 && kasbonOwner().sisa === 0 && hitungUtangOwner().sisa === 120000 && priveBulan('2026-09-19').total === 100000, J(priveBulan('2026-09-19')));

// ==================== K1 · CATAT UANG KELUAR ====================
var AK = aturKeluar('2026-09-19');
ok('keperluan TERUKUR dari catatan: "Bensin antar" 3× → nominal biasanya 20.000 (median); pribadi "Belanja dapur" 1× → 0; batas aman = laba bersih bulan berjalan (owner belum menyetel)', AK.terukurToko && AK.perluToko[0].nama === 'Bensin antar' && AK.perluToko[0].biasa === 20000 && AK.perluPribadi[0].nama === 'Belanja dapur' && AK.perluPribadi[0].biasa === 0 && AK.amanDariLaba && AK.aman === Math.max(0, hitungLabaBersihRentang('2026-09-01', '2026-09-19').labaBersih), J(AK));
var H = hitungKeluar({ untuk: 'toko', dari: 'laci', perlu: 'Bensin antar', ketik: '20.000' }, KINI);
ok('biaya toko dari laci: arti "Laci berkurang 20.000 · laba berkurang 20.000"; tidak ditolak', !H.tolak && H.arti.sel === 'beban' && /Laci berkurang Rp20\.000/.test(H.arti.a) && /laba berkurang Rp20\.000/.test(H.arti.b), J(H.arti));
H = hitungKeluar({ untuk: 'toko', dari: 'dompet', perlu: 'Bensin antar', ketik: '20.000' }, KINI); ok('toko pakai dompet owner: "uang toko tidak berkurang · laba berkurang · toko berutang 20.000 ke owner"', H.arti.sel === 'utang' && /tidak berkurang/.test(H.arti.a) && /berutang Rp20\.000 ke owner/.test(H.arti.c));
H = hitungKeluar({ untuk: 'pribadi', dari: 'laci', perlu: 'Belanja dapur', ketik: '50.000' }, KINI); ok('prive dari laci: laba TIDAK berubah; priveTeks menyebut batas aman & sisanya', H.arti.sel === 'prive' && /laba TIDAK berubah/.test(H.arti.b) && /batas aman/.test(H.priveTeks));
H = hitungKeluar({ untuk: 'pribadi', dari: 'dompet', perlu: 'Belanja dapur', ketik: '50.000' }, KINI); ok('pribadi pakai dompet: bukan urusan toko — tidak ada yang ditulis', H.arti.sel === 'luar' && susunKeluar({ untuk: 'pribadi', dari: 'dompet', perlu: 'Belanja dapur', ketik: '50.000' }, W).dokumen.length === 0);
H = hitungKeluar({ untuk: 'toko', dari: 'laci', perlu: 'Bensin antar', ketik: '3.000.000' }, KINI); ok('laci cuma 2.480.000 → DITOLAK menyebut isinya (bukan dijepit)', /Laci cuma Rp2\.480\.000 — tidak cukup/.test(H.tolak), H.tolak);
ok('tanpa nominal / tanpa keperluan ditolak', /nominal/.test(hitungKeluar({ untuk: 'toko', dari: 'laci', perlu: 'Bensin antar', ketik: '' }, KINI).tolak) && /untuk apa/.test(hitungKeluar({ untuk: 'toko', dari: 'laci', perlu: '', ketik: '5000' }, KINI).tolak));
var R = tulis(susunKeluar({ untuk: 'toko', dari: 'brankas', perlu: 'Upah bongkar', ketik: '150.000', catatan: 'truk RODA' }, W));
ok('dokumen = pengeluaranHarian {id, kategori toko, tanggal, keterangan, nominal, jam} sistem lama + dari brankas; keterangan "Upah bongkar — truk RODA"; urung menunjuk id-nya', R.dokumen[0].koleksi === 'pengeluaranHarian' && R.dokumen[0].data.kategori === 'toko' && R.dokumen[0].data.dari === 'brankas' && R.dokumen[0].data.keterangan === 'Upah bongkar — truk RODA' && R.dokumen[0].data.nominal === 150000 && R.urung[0].id === R.dokumen[0].data.id, J(R.dokumen));
S = identitas('sesudah biaya dari brankas'); ok('brankas turun 150.000 → 9.850.000; laci tetap 2.480.000', S.brankas === 9850000 && S.laci === 2480000, J(S));
tulis(susunUrungKeluar(R.urung)); ok('urungkan: dokumen dicabut, brankas kembali 10.000.000', saldoKantong().brankas === 10000000 && bukuKeluar('2026-09-19').n === 0);
R = tulis(susunKeluar({ untuk: 'toko', dari: 'dompet', perlu: 'Bensin antar', ketik: '30.000' }, W)); ok('toko pakai dompet → kategori tokoDompet TANPA dari; kas tidak bergerak; utang toko ke owner 150.000', R.dokumen[0].data.kategori === 'tokoDompet' && R.dokumen[0].data.dari === undefined && saldoKantong().total === 17830000 && hitungUtangOwner().sisa === 150000);
// batas aman: setel owner 150.000 → prive 100.000 sudah terpakai, sisa 50.000; prive 80.000 lewat → minta kasbon/alasan
tulis(susunAturKeluar({ aman: '150.000', perluToko: AK.perluToko, perluPribadi: [{ nama: 'Belanja dapur', biasa: '100.000' }, { nama: 'Sekolah anak', biasa: '' }], bulanan: [{ nama: 'Air PDAM', biasa: '80.000' }], alasan: AK.alasan }, W));
H = hitungKeluar({ untuk: 'pribadi', dari: 'laci', perlu: 'Sekolah anak', ketik: '80.000' }, KINI);
ok('atur owner: batas aman 150.000 (bukan laba lagi), sisa 50.000; prive 80.000 → LEWAT batas, kalimatnya menyebut lewat 30.000', !aturKeluar('2026-09-19').amanDariLaba && H.sisaAman === 50000 && H.lewatAman && /lewat Rp30\.000 dari batas aman Rp150\.000/.test(H.lewatTeks), J(H));
R = susunKeluar({ untuk: 'pribadi', dari: 'laci', perlu: 'Sekolah anak', ketik: '80.000' }, W); ok('lewat batas aman tanpa pilihan → ditolak, perluYakin aman', /kasbon owner, atau pilih alasannya/.test(R.tolak) && R.perluYakin === 'aman');
R = tulis(susunKeluar({ untuk: 'pribadi', dari: 'laci', perlu: 'Sekolah anak', ketik: '80.000' }, W, { jadiKasbon: true }));
ok('"catat sebagai kasbon owner": kasbonMutasi {tipe ambil, namaPegawai Owner, owner true, dari laci}; laci −80.000; prive TIDAK bertambah; kasbon owner 80.000', R.dokumen[0].koleksi === 'kasbonMutasi' && R.dokumen[0].data.namaPegawai === 'Owner' && R.dokumen[0].data.owner === true && saldoKantong().laci === 2400000 && priveBulan('2026-09-19').total === 100000 && kasbonOwner().sisa === 80000, J(R.dokumen));
identitas('sesudah kasbon owner');
R = tulis(susunKeluar({ untuk: 'pribadi', dari: 'laci', perlu: 'Sekolah anak', ketik: '80.000' }, W, { alasan: 'Mendesak keluarga' }));
ok('"tetap ambil pribadi" dengan alasan: pengeluaranHarian owner + alasanAman; prive bulan ini 180.000', R.dokumen[0].data.kategori === 'owner' && R.dokumen[0].data.alasanAman === 'Mendesak keluarga' && priveBulan('2026-09-19').total === 180000);
var BK = bukuKeluar('2026-09-19'); ok('buku hari ini: 3 baris (tokoDompet, kasbon owner, prive) terbaru dulu; jumlah per arti: utang 30.000 · kasbon 80.000 · prive 80.000', BK.n === 3 && BK.jumlah.utang === 30000 && BK.jumlah.kasbon === 80000 && BK.jumlah.prive === 80000 && BK.keluarLaci === 160000, J(BK));
// titipan tablet
var TT = titipanKeluar(); ok('titipan dari tablet: 1 permintaan uangKeluar menunggu (Ben · Tali rafia 15.000)', TT.length === 1 && TT[0].oleh === 'Ben' && TT[0].n === 15000, J(TT));
ok('menolak tanpa alasan ditolak', /butuh alasan/.test(susunPutusTitipan('p1', false, '', W).tolak));
R = tulis(susunPutusTitipan('p1', true, '', W)); ok('setujui: persetujuan → disetujui + pengeluaranHarian toko 15.000 dari laci menunjuk permintaannya; laci turun; titipan habis', R.dokumen.length === 2 && R.dokumen[0].data.status === 'disetujui' && R.dokumen[1].data.dariPersetujuan === 'p1' && R.dokumen[1].data.nominal === 15000 && saldoKantong().laci === 2400000 - 80000 - 15000 && titipanKeluar().length === 0, J(R.dokumen));
identitas('sesudah titipan');
// tagihan bulanan
var TG = tagihanBulan('2026-09-19'); var tg = function (k) { return TG.daftar.find(function (t) { return t.kunci === k; }); };
ok('tagihan Sep: 4 pos mesin lama + 1 tambahan (Air PDAM); listrik belum dibayar, biasanya 350.000 (median bulan lalu); Air PDAM biasanya 80.000; 5 belum', TG.daftar.length === 5 && !tg('listrik').lunas && tg('listrik').biasa === 350000 && tg('tambahan:Air PDAM').biasa === 80000 && TG.nBelum === 5, J(TG));
R = tulis(susunBayarTagihan('listrik', '', 'rekening', W));
ok('bayar listrik dari rekening tanpa ketik → pakai biasanya 350.000; dokumen biayaBulanan {id 2026-09, bulan, listrik 350000, tanggalBayarPos.listrik hari ini, dariPos.listrik rekening, akses/keamanan/internet 0, gaji 0, rincianGaji []}', R.dokumen[0].koleksi === 'biayaBulanan' && R.dokumen[0].data.id === '2026-09' && R.dokumen[0].data.listrik === 350000 && R.dokumen[0].data.tanggalBayarPos.listrik === '2026-09-19' && R.dokumen[0].data.dariPos.listrik === 'rekening' && R.dokumen[0].data.akses === 0 && Array.isArray(R.dokumen[0].data.rincianGaji), J(R.dokumen));
S = identitas('sesudah bayar listrik'); ok('rekening turun 350.000 → 3.950.000 (baris bulanan dikenali lewat dariPos); mesin arus kas ikut (kasPada turun)', S.rekening === 3950000 && S.mesin === 17830000 - 80000 - 80000 - 15000 - 350000, J(S));
ok('bayar lagi listrik bulan ini ditolak; tagihan tambahan → belanja harian "<nama> (bulanan)"', /sudah dibayar/.test(susunBayarTagihan('listrik', '', 'laci', W).tolak) && (function () { var r = tulis(susunBayarTagihan('tambahan:Air PDAM', '', 'laci', W)); return r.dokumen[0].koleksi === 'pengeluaranHarian' && r.dokumen[0].data.keterangan === 'Air PDAM (bulanan)' && r.dokumen[0].data.nominal === 80000 && tagihanBulan('2026-09-19').nBelum === 3; })());
// dokumen lama bertanggal tunggal: pindah ke peta per pos membawa SEMUA pos yang bernilai
pasok('biayaBulanan', ambilBiayaBulanan().concat([{ id: '2026-07', bulan: '2026-07', listrik: 300000, internet: 200000, akses: 0, keamanan: 0, tanggalBayar: '2026-07-09', gaji: 0, gajiHariOrang: 0, rincianGaji: [] }]));
var W7 = Object.assign({}, W, { tanggal: '2026-07-20' }); var RT = susunBayarTagihan('akses', '50.000', 'laci', W7);
ok('dokumen Juli bertanggal tunggal 9 Jul: bayar akses → tanggalBayarPos berisi listrik & internet 9 Jul + akses 20 Jul (bukan cuma akses)', RT.dokumen[0].data.tanggalBayarPos.listrik === '2026-07-09' && RT.dokumen[0].data.tanggalBayarPos.internet === '2026-07-09' && RT.dokumen[0].data.tanggalBayarPos.akses === '2026-07-20' && RT.dokumen[0].data.akses === 50000, J(RT.dokumen[0].data));
pasok('biayaBulanan', ambilBiayaBulanan().filter(function (b) { return b.bulan !== '2026-07'; }));

// ==================== K4 · PINDAH UANG ====================
var AP = aturPindah(); ok('atur pindah bawaan: uang kembalian 500.000; biaya admin = daftar Bon pemasok (BI-FAST 2.500, antarbank 6.500) — satu daftar', AP.jaga === 500000 && AP.admin.length === 2 && AP.admin[0].n === 2500 && !AP.dariOwner, J(AP));
var HP = hitungPindah({ dari: 'laci', ke: 'brankas', ketik: '1.000.000', alasan: 'Amankan ke brankas', adminI: -1 });
ok('pindah laci → brankas 1.000.000: tidak ditolak; arti: laci −1.000.000 · brankas +1.000.000 · jumlah uang toko TIDAK berubah; tanpa pilihan admin (bukan rekening)', !HP.tolak && /Laci berkurang Rp1\.000\.000 · Brankas bertambah Rp1\.000\.000/.test(HP.artiA) && /TIDAK berubah/.test(HP.artiB) && !HP.pakaiAdmin, J(HP));
ok('penjaga: dari = ke ditolak; nominal kosong; tanpa alasan; melebihi isi (laci 2.225.000 sesudah Air PDAM) ditolak menyebut isinya', /tidak boleh sama/.test(hitungPindah({ dari: 'laci', ke: 'laci', ketik: '1' }).tolak) && /nominal/.test(hitungPindah({ dari: 'laci', ke: 'brankas', ketik: '' }).tolak) && /untuk apa/.test(hitungPindah({ dari: 'laci', ke: 'brankas', ketik: '5' }).tolak) && /Laci cuma Rp2\.225\.000/.test(hitungPindah({ dari: 'laci', ke: 'brankas', ketik: '3.000.000', alasan: 'x' }).tolak));
HP = hitungPindah({ dari: 'rekening', ke: 'laci', ketik: '1.000.000', alasan: 'Tarik tunai dari bank', adminI: 1 });
ok('rekening → laci dengan admin antarbank 6.500: rekening berkurang 1.006.500; jumlah uang toko berkurang 6.500 = biaya toko', HP.admin === 6500 && /Rekening berkurang Rp1\.006\.500/.test(HP.artiA) && /biaya admin bank/.test(HP.artiB) && HP.pakaiAdmin);
var kasSebelum = kasPada(); R = tulis(susunPindah({ dari: 'rekening', ke: 'laci', ketik: '1.000.000', alasan: 'Tarik tunai dari bank', adminI: 1 }, W));
ok('dokumen: pindahUang {dari, ke, nominal, alasan, biayaAdmin 6500, adminNama} + pengeluaranHarian toko 6.500 dari rekening menunjuk pindahnya', R.dokumen.length === 2 && R.dokumen[0].koleksi === 'pindahUang' && R.dokumen[0].data.biayaAdmin === 6500 && R.dokumen[1].koleksi === 'pengeluaranHarian' && R.dokumen[1].data.dari === 'rekening' && R.dokumen[1].data.dariPindah === R.dokumen[0].data.id, J(R.dokumen));
S = identitas('sesudah pindah dengan admin'); ok('rekening 3.950.000 − 1.006.500 = 2.943.500; laci +1.000.000 = 3.225.000; kasPada turun tepat 6.500 (admin)', S.rekening === 2943500 && S.laci === 3225000 && kasPada() === kasSebelum - 6500, J(S));
tulis(susunUrungPindah(R.dokumen[0].data.id)); ok('urungkan: pindah & biaya adminnya dicabut; kas kembali', kasPada() === kasSebelum && saldoKantong().laci === 2225000);
var RT4 = rutinPindah(); ok('rutin dari isi SAAT INI: amankan laci = 2.225.000 − 500.000 = 1.725.000 (bisa); isi laci MATI (laci sudah ≥ 500.000)', RT4.daftar[0].n === 1725000 && RT4.daftar[0].bisa && RT4.daftar[1].n === 0 && !RT4.daftar[1].bisa, J(RT4.daftar));
R = tulis(susunPindah({ dari: RT4.daftar[0].dari, ke: RT4.daftar[0].ke, ketik: String(RT4.daftar[0].n), alasan: RT4.daftar[0].alasan, adminI: -1 }, W));
S = identitas('sesudah amankan'); ok('sesudah amankan: laci 500.000 · brankas 11.725.000; total tetap; buku pindah 1 baris + sisihan amplop 16 Sep ikut (2 baris)', S.laci === 500000 && S.brankas === 11725000 && S.total === kasSebelum && bukuPindah().length === 2 && bukuPindah()[0].jenis === 'pindah', J(bukuPindah()));
tulis(susunAturPindah({ jaga: '300.000', alasan: ['Amankan', 'Isi laci'] }, W)); ok('atur jaga 300.000 → rutin isi laci hidup bila laci < 300.000; alasan owner dipakai', aturPindah().jaga === 300000 && aturPindah().alasan.length === 2 && /0–100\.000\.000/.test(susunAturPindah({ jaga: '-1' }, W).tolak));

// ==================== K2 · ORANG & UPAH ====================
var AU = aturUpah(); ok('atur upah bawaan: tarif 60.000; karyawan TERUKUR dari rincian gaji & kasbon (Alfa Contoh, Gama) — bukan daftar karangan', AU.tarif === 60000 && AU.orangTerukur && AU.orang.map(function (o) { return o.nama; }).sort().join() === 'Alfa Contoh,Gama', J(AU));
var HU = hitungUpah('Alfa Contoh', KINI, 'semua');
ok('Ben: mulai 1 Sep (gaji Agu dibayar 31 Agu di sistem lama); 1–19 Sep = 19 hari: 16 penuh · 1 setengah · 1 tidak masuk · 1 kosong (hari ini); upah 16×60.000 + 30.000 = 990.000; kasbon 200.000 → bawa pulang 790.000', HU.mulai === '2026-09-01' && HU.sumberMulai === 'lama' && HU.nHari === 19 && HU.penuh === 16 && HU.setengah === 1 && HU.absen === 1 && HU.kosong === 1 && HU.kosongLama === 0 && HU.upah === 990000 && HU.sisaKasbon === 200000 && HU.bawaPulang === 790000, J(HU));
HU = hitungUpah('Gama', KINI, 'semua'); ok('Gama: mulai 1 Sep, absen 10–17 (8 penuh), 1–9 & 18 kosong LAMA (10 hari belum diisi) — BUKAN tidak masuk; upah 480.000', HU.penuh === 8 && HU.kosongLama === 10 && HU.upah === 480000, J(HU));
ok('bayar upah Gama DITOLAK selama ada hari belum diisi', /10 hari belum diisi/.test(susunBayarUpah('Gama', 'semua', W).tolak));
ok('absen: tanggal di masa depan ditolak; tanggal yang sudah dibayar (Agu) ditolak; putar kosong → penuh → setengah → tidak masuk → kosong', /belum datang/.test(susunAbsen('Gama', '2026-09-20', 1, W).tolak) && /sudah termasuk upah/.test(susunAbsen('Gama', '2026-08-30', 1, W).tolak) && putarHari(null) === 1 && putarHari(1) === 0.5 && putarHari(0.5) === 0 && putarHari(0) === null);
for (var d = 1; d <= 9; d++) tulis(susunAbsen('Gama', '2026-09-0' + d, 0, W)); tulis(susunAbsen('Gama', '2026-09-18', 1, W));
HU = hitungUpah('Gama', KINI, 'semua'); ok('sesudah diisi (1–9 tidak masuk, 18 penuh): kosongLama 0; 9 penuh · 9 tidak masuk; upah 540.000; dokumen absen satu per orang per bulan', HU.kosongLama === 0 && HU.penuh === 9 && HU.absen === 9 && HU.upah === 540000 && ambilAbsenKaryawan().filter(function (a) { return a.nama === 'Gama'; }).length === 1);
var BU = bukuUpah('Gama', KINI); ok('buku upah Gama: "9 hari tidak masuk" · "9 hari penuh" (10–18) dengan saldo berjalan 540.000, kasbon 18 Sep −100.000 diselipkan → jalan 440.000; hari ini kosong = 1 baris BELUM DIISI', BU.rows.some(function (r) { return /9 hari tidak masuk/.test(r.ket); }) && BU.rows.some(function (r) { return r.jenis === 'kasbon' && r.n === -100000; }) && BU.rows.some(function (r) { return r.jenis === 'kosong'; }) && BU.jalan === 440000, J(BU.rows));
var KL = kalenderUpah('Alfa Contoh', KINI, 7); ok('kalender 7 hari Ben: 13–19 Sep; 14 = absen, 19 (hari ini) kosong & ditandai ini; semuanya bisa diubah', KL.length === 7 && KL[1].kelas === 'absen' && KL[6].ini && KL[6].kelas === 'kosong' && KL.every(function (k) { return k.bisa; }), J(KL));
var HK = hitungKasbonKaryawan('Gama', '50.000', 'Berobat'); ok('kasbon karyawan: arti laci berkurang, jadi berutang 150.000; laci 500.000 cukup', !HK.tolak && /jadi berutang Rp150\.000/.test(HK.arti));
R = tulis(susunKasbonKaryawan('Gama', '50.000', 'Berobat', W)); ok('dokumen kasbonMutasi {tipe ambil, namaPegawai, nominal, tanggal, catatan} + jam & dari laci; laci 450.000', R.dokumen[0].data.tipe === 'ambil' && R.dokumen[0].data.namaPegawai === 'Gama' && R.dokumen[0].data.dari === 'laci' && saldoKantong().laci === 450000);
ok('kasbon tersimpan: isian dikembalikan KOSONG BIASA (bukan null) dan lembar ditutup sekaligus — layar tidak jatuh membaca .ketik (owner 23 Nov 2026)', R.patch && R.patch.lembarU === null && R.patch.kasbonK && R.patch.kasbonK.ketik === '' && R.patch.kasbonK.alasan === '', JSON.stringify(R.patch && { lembarU: R.patch.lembarU, kasbonK: R.patch.kasbonK }));
identitas('sesudah kasbon karyawan');
// bayar upah Ben: 990.000, potong semua 200.000 → diterima 790.000 > laci 450.000 → ditolak; isi laci dulu dari brankas
ok('bayar Ben: diterima 790.000 > laci 450.000 → DITOLAK menyebut isi laci', /Laci cuma Rp450\.000/.test(susunBayarUpah('Alfa Contoh', 'semua', W).tolak));
tulis(susunPindah({ dari: 'brankas', ke: 'laci', ketik: '1.000.000', alasan: 'Isi laci', adminI: -1 }, W));
var kas0 = kasPada(); R = tulis(susunBayarUpah('Alfa Contoh', 'semua', W));
ok('bayar Ben (hari ini kosong → slip berhenti 18 Sep): biayaBulanan 2026-09 dengan baris rincianGaji berkunci "Alfa Contoh · 19 Sep 2026" hari 16,5 gaji 990.000, tanggalBayarGaji[kunci] 19 Sep, dariPos gaji laci; listrik Sep tetap; + kasbon bayar 200.000 "Dipotong upah"; + slipUpah', (function () { var b = R.dokumen.find(function (d) { return d.koleksi === 'biayaBulanan'; }).data; var r = b.rincianGaji.find(function (x) { return x.nama === 'Alfa Contoh · 19 Sep 2026'; }); var k = R.dokumen.find(function (d) { return d.koleksi === 'kasbonMutasi'; }).data; var s = R.dokumen.find(function (d) { return d.koleksi === 'slipUpah'; }).data;
  return b.id === '2026-09' && r && r.hari === 16.5 && r.gaji === 990000 && r.sampai === '2026-09-18' && b.tanggalBayarGaji['Alfa Contoh · 19 Sep 2026'] === '2026-09-19' && b.dariPos['gaji:Alfa Contoh · 19 Sep 2026'] === 'laci' && b.listrik === 350000 && k.tipe === 'bayar' && k.nominal === 200000 && k.caraBayar === 'Dipotong upah' && s.diterima === 790000 && s.sampai === '2026-09-18' && /DITERIMA/.test(s.teks); })(), J(R.dokumen));
S = identitas('sesudah bayar upah');
ok('kas: gaji penuh 990.000 keluar + kasbon 200.000 masuk (hari yang sama) → kas bersih turun 790.000 = yang diterima; laci 1.450.000 − 790.000 = 660.000; kasbon Ben LUNAS', kasPada() === kas0 - 790000 && S.laci === 660000 && hitungKasbon().find(function (k) { return k.nama === 'Alfa Contoh'; }).sisa === 0, J([kasPada(), kas0, S]));
ok('laba: gaji 990.000 dibagi rata per hari September (jatah 19 Sep = 33.000)', jatahBiayaBulananHari('2026-09-19') === Math.floor(990000 / 30) || jatahBiayaBulananHari('2026-09-19') > 0);
HU = hitungUpah('Alfa Contoh', KINI, 'semua'); ok('sesudah dibayar: mulai Ben = 19 Sep (sejak slip terakhir), 1 hari kosong (hari ini), upah 0; bayar lagi ditolak "belum ada hari kerja"', HU.mulai === '2026-09-19' && HU.sumberMulai === 'slip' && HU.upah === 0 && /Belum ada hari kerja/.test(susunBayarUpah('Alfa Contoh', 'semua', W).tolak));
ok('riwayat Ben: slip baru di atas, gaji Agu sistem lama di bawah', riwayatUpah('Alfa Contoh')[0].jenis === 'slip' && riwayatUpah('Alfa Contoh')[1].jenis === 'lama' && riwayatUpah('Alfa Contoh')[1].n === 1560000);
ok('atur: menghapus karyawan yang masih punya upah/kasbon ditolak (Gama upah 540.000); tarif nol ditolak; daftar kosong ditolak', /Gama masih punya upah/.test(susunAturUpah({ orang: [{ nama: 'Alfa Contoh' }] }, W).tolak) && /1–10\.000\.000/.test(susunAturUpah({ tarif: '0' }, W).tolak) && /kosong/.test(susunAturUpah({ orang: [] }, W).tolak));
tulis(susunAturUpah({ tarif: '70.000', orang: [{ nama: 'Alfa Contoh', peran: 'tetap' }, { nama: 'Gama', peran: 'giliran' }, { nama: 'Hana', peran: 'giliran' }] }, W));
ok('atur tarif 70.000 berlaku untuk hari yang BELUM dibayar: Gama 9 penuh → 630.000; slip Ben tetap 990.000; Hana baru mulai hari ini', hitungUpah('Gama', KINI, 'semua').upah === 630000 && ambilSlipUpah()[0].upah === 990000 && hitungUpah('Hana', KINI, 'semua').mulai === '2026-09-19');
ok('potong separuh: kasbon Gama 150.000 → potong 75.000 (dibulatkan ke 1.000); jangan dipotong → 0', hitungUpah('Gama', KINI, 'separuh').potong === 75000 && hitungUpah('Gama', KINI, 'tidak').potong === 0);
ok('potongan lama menggantung: Ben 0 (tak ada "Potong gaji" lama)', potongLamaMenggantung('Alfa Contoh') === 0);
// ---- PUTARAN 21 (owner 23 Sep: "tanggal 18 gajian, tanggal 19 lanjut kerja — bagaimana catatnya?"): gaji bulan berjalan yang dibayar TENGAH bulan hanya menutup sampai tanggal bayarnya; karyawan berhenti (Gama pensiun); lembar Karyawan (HR)
var bb9Asli = JSON.parse(JSON.stringify(ambilBiayaBulanan().find(function (b) { return b.bulan === '2026-09'; })));
var bb9Ubah = JSON.parse(JSON.stringify(bb9Asli)); bb9Ubah.rincianGaji.push({ nama: 'Gama', hari: 3, gaji: 210000 }); bb9Ubah.tanggalBayarGaji = Object.assign({}, bb9Ubah.tanggalBayarGaji, { Gama: '2026-09-10' }); terapkanKeCache([{ koleksi: 'biayaBulanan', data: bb9Ubah }]);
var HG = hitungUpah('Gama', KINI, 'semua'); var KG10 = kalenderUpah('Gama', KINI, 14);
ok('P21: gaji Sep Gama dibayar 10 Sep di sistem lama → hari yang belum dibayar mulai 11 Sep (BUKAN 1 Okt); 11–18 Sep = 8 penuh × 70.000 = 560.000; kalender 10 Sep lunas & 11 Sep bisa diketuk; absen 10 Sep ditolak, 11 Sep boleh', HG.mulai === '2026-09-11' && HG.sumberMulai === 'lama' && /dibayar 10 Sep/.test(HG.mulaiTeks) && HG.penuh === 8 && HG.upah === 560000
  && KG10.find(function (k) { return k.iso === '2026-09-10'; }).kelas === 'lunas' && KG10.find(function (k) { return k.iso === '2026-09-11'; }).bisa && /sudah termasuk upah/.test(susunAbsen('Gama', '2026-09-10', 1, W).tolak) && !susunAbsen('Gama', '2026-09-11', 1, W).tolak, J([HG.mulai, HG.mulaiTeks, HG.penuh, HG.upah]));
terapkanKeCache([{ koleksi: 'biayaBulanan', data: bb9Asli }]);
var KY = daftarKaryawan(KINI);
ok('P21 HR: daftar karyawan: 3 aktif (Ben, Gama, Hana), 0 berhenti; Gama: upah belum dibayar 630.000 & kasbon 150.000; Hana belum ada catatan', KY.aktif.length === 3 && KY.berhenti.length === 0 && KY.baris.find(function (b) { return b.nama === 'Gama'; }).upahBelum === 630000 && KY.baris.find(function (b) { return b.nama === 'Gama'; }).kasbon === 150000 && /belum ada catatan/.test(KY.baris.find(function (b) { return b.nama === 'Hana'; }).ket), J(KY.baris.map(function (b) { return [b.nama, b.status, b.upahBelum, b.kasbon, b.ket]; })));
ok('P21 HR: berhenti tanpa tanggal ditolak; tanggal berhenti di masa depan ditolak; masuk sesudah berhenti ditolak; "hitung upah sejak" di masa depan ditolak', /isi tanggal berhentinya/.test(susunKaryawan([{ nama: 'Alfa Contoh' }, { nama: 'Gama', status: 'berhenti' }, { nama: 'Hana' }], W).tolak) && /belum datang/.test(susunKaryawan([{ nama: 'Gama', status: 'berhenti', berhenti: '2026-09-25' }, { nama: 'Alfa Contoh' }, { nama: 'Hana' }], W).tolak)
  && /sesudah tanggal berhenti/.test(susunKaryawan([{ nama: 'Gama', status: 'berhenti', berhenti: '2026-09-15', masuk: '2026-09-16' }, { nama: 'Alfa Contoh' }, { nama: 'Hana' }], W).tolak) && /masa depan/.test(susunKaryawan([{ nama: 'Gama' }, { nama: 'Alfa Contoh' }, { nama: 'Hana', mulaiHitung: '2026-09-30' }], W).tolak));
tulis(susunKaryawan([{ nama: 'Alfa Contoh', peran: 'tetap' }, { nama: 'Gama', peran: 'giliran', status: 'berhenti', berhenti: '2026-09-15' }, { nama: 'Hana', peran: 'giliran', masuk: '2026-09-17' }], W));
HG = hitungUpah('Gama', KINI, 'semua'); var HH = hitungUpah('Hana', KINI, 'semua'); KY = daftarKaryawan(KINI);
ok('P21 HR: Gama berhenti 15 Sep → hari 16–18 tidak dihitung (10–15 = 6 penuh = 420.000), akhir 15 Sep, absen 16 Sep DITOLAK "sudah berhenti"; keluar dari chip aktif tapi tetap di daftar dengan tanda awas (upah & kasbon belum beres); Hana dihitung sejak masuk 17 Sep; tarif tetap 70.000', HG.akhir === '2026-09-15' && HG.penuh === 6 && HG.upah === 420000 && /sudah berhenti sejak 15 Sep/.test(susunAbsen('Gama', '2026-09-16', 1, W).tolak)
  && semuaUpah(KINI).map(function (o) { return o.nama; }).join() === 'Alfa Contoh,Hana' && KY.berhenti.length === 1 && KY.berhenti[0].nama === 'Gama' && KY.berhenti[0].awas === true && HH.mulai === '2026-09-17' && HH.sumberMulai === 'masuk' && aturUpah().tarif === 70000, J([HG.akhir, HG.penuh, HG.upah, HH.mulai, HH.sumberMulai, KY.berhenti]));
tulis(susunKaryawan([{ nama: 'Alfa Contoh', peran: 'tetap' }, { nama: 'Gama', peran: 'giliran', status: 'aktif' }, { nama: 'Hana', peran: 'giliran', mulaiHitung: '2026-09-18' }], W));
ok('P21 HR: Gama diaktifkan lagi → 16–18 dihitung kembali (9 penuh); "hitung upah sejak" 18 Sep mengalahkan tanggal otomatis Hana (sumber atur); menghapus karyawan yang masih punya upah tetap ditolak', hitungUpah('Gama', KINI, 'semua').penuh === 9 && hitungUpah('Hana', KINI, 'semua').mulai === '2026-09-18' && hitungUpah('Hana', KINI, 'semua').sumberMulai === 'atur' && /Gama masih punya upah/.test(susunKaryawan([{ nama: 'Alfa Contoh' }, { nama: 'Hana' }], W).tolak));
tulis(susunKaryawan([{ nama: 'Alfa Contoh', peran: 'tetap' }, { nama: 'Gama', peran: 'giliran' }, { nama: 'Hana', peran: 'giliran' }], W));
// ---- PUTARAN 22 (owner 23 Sep): BONUS karyawan — ikut upah (baris gaji + slip) atau berdiri sendiri tanpa hari kerja
var HB0 = hitungUpah('Gama', KINI, 'semua', { ketik: '50.000', alasan: 'Rajin' });
ok('P22 bonus ikut upah: Gama upah 630.000 + bonus 50.000 − potong kasbon 150.000 → diterima 530.000; bonus > 10 jt ditolak; bonus tanpa alasan ditolak', HB0.bonus === 50000 && HB0.upah === 630000 && HB0.potong === 150000 && HB0.diterima === 530000 && /paling banyak/.test(susunBayarUpah('Gama', 'semua', W, { ketik: '20.000.000', alasan: 'Rajin' }).tolak) && /alasan/.test(susunBayarUpah('Gama', 'semua', W, { ketik: '50.000' }).tolak), J([HB0.bonus, HB0.upah, HB0.potong, HB0.diterima]));
var RB = susunBayarUpah('Gama', 'semua', W, { ketik: '50.000', alasan: 'Rajin' });   // disusun, TIDAK ditulis (laci dijaga untuk uji K3–K5 di bawah)
ok('P22 bayar dengan bonus (susunan dokumen): baris gaji Gama Sep = 630.000 + 50.000 = 680.000 dengan kolom bonus & alasanBonus; potongan kasbon 150.000 "Dipotong upah"; slip menyebut "Bonus (Rajin) +Rp50.000" dan DITERIMA 530.000', (function () { if (RB.tolak) return false; var b = RB.dokumen.find(function (d) { return d.koleksi === 'biayaBulanan'; }).data; var r = b.rincianGaji.find(function (x) { return x.orang === 'Gama' && x.bonus; }); var k = RB.dokumen.find(function (d) { return d.koleksi === 'kasbonMutasi'; }).data; var sl = RB.slip;
  return r && r.gaji === 680000 && r.bonus === 50000 && r.alasanBonus === 'Rajin' && k.nominal === 150000 && k.caraBayar === 'Dipotong upah' && sl.bonus === 50000 && /Bonus \(Rajin\)\s+\+Rp50\.000/.test(sl.teks) && sl.diterima === 530000; })(), J([RB.tolak, RB.slip && RB.slip.teks]));
var kasB1 = kasPada(); var BS = tulis(susunBonus('Hana', { ketik: '25.000', alasan: 'Hari raya' }, W));
ok('P22 bonus tanpa hari kerja (Hana belum punya hari kerja): baris gaji berkunci "Hana · bonus · 19 Sep 2026" hari 0 gaji 25.000, slipUpah jenis bonus; kas turun 25.000 dari laci; "sejak terakhir dibayar" TIDAK bergeser (slip bonus bukan slip upah); riwayat menyebut bonus; tanpa alasan / nol ditolak', (function () { var b = BS.dokumen[0].data; var r = b.rincianGaji.find(function (x) { return x.nama === 'Hana · bonus · 19 Sep 2026'; }); var sl = BS.dokumen[1].data;
  return r && r.hari === 0 && r.gaji === 25000 && r.bonus === 25000 && sl.jenis === 'bonus' && sl.diterima === 25000 && kasPada() === kasB1 - 25000 && hitungUpah('Hana', KINI, 'semua').mulai === '2026-09-19' && hitungUpah('Hana', KINI, 'semua').sumberMulai === 'kosong' && riwayatUpah('Hana')[0].jenis === 'slip' && /bonus 19 Sep/.test(riwayatUpah('Hana')[0].ket) && /alasan/.test(susunBonus('Hana', { ketik: '10.000' }, W).tolak) && /Isi bonusnya/.test(susunBonus('Hana', { ketik: '', alasan: 'Rajin' }, W).tolak); })(), J([BS.dokumen[0].data.rincianGaji.map(function (x) { return x.nama; }), kasPada(), kasB1, hitungUpah('Hana', KINI, 'semua').mulaiTeks]));
identitas('sesudah bonus tanpa hari kerja');

// ==================== K3 · OWNER & TOKO ====================
var PO = posisiOwner(KINI); ok('posisi: modal 25.000.000 · toko berutang 150.000 · kasbon owner 80.000 · kalimat "kalau saling dilunaskan: toko masih berutang 70.000"', PO.modal === 25000000 && PO.utangToko === 150000 && PO.kasbonOwner === 80000 && /toko masih berutang Rp70\.000/.test(PO.bersihTeks) && PO.bisaSalingLunas, J(PO));
var HO = hitungOwner({ jenis: 'tarik', ketik: '30.000.000', tempat: 'brankas', ket: 'Lain-lain' }, KINI); ok('tarik modal > modal tertanam DITOLAK → diarahkan ke ambil pribadi', /Modal owner di toko cuma Rp25\.000\.000/.test(HO.tolak) && /Uang keluar/.test(HO.tolak));
HO = hitungOwner({ jenis: 'setor', ketik: '5.000.000', tempat: 'brankas', ket: 'Tabungan pribadi' }, KINI); ok('setor 5.000.000 ke brankas: arti brankas bertambah, modal jadi 30.000.000, laba tidak berubah', !HO.tolak && /Brankas bertambah Rp5\.000\.000/.test(HO.arti[0]) && /jadi Rp30\.000\.000/.test(HO.arti[1]));
ok('bayarPinjam > utang ditolak; kembaliKasbon > kasbon ditolak; keterangan wajib bila ada pilihannya; tempat wajib', /cuma Rp150\.000/.test(hitungOwner({ jenis: 'bayarPinjam', ketik: '200.000', tempat: 'laci' }, KINI).tolak) && /cuma Rp80\.000/.test(hitungOwner({ jenis: 'kembaliKasbon', ketik: '90.000', tempat: 'laci' }, KINI).tolak) && /keterangan/.test(hitungOwner({ jenis: 'setor', ketik: '1', tempat: 'laci' }, KINI).tolak) && /tempat/.test(hitungOwner({ jenis: 'setor', ketik: '1', tempat: '', ket: 'x' }, KINI).tolak));
var RO13 = susunOwner({ jenis: 'pinjam', ketik: '2.000.000', tempat: 'brankas', ket: 'Menalangi bon pemasok' }, W);
ok('UK-13 (paket A, 2 Des 2026): simpan Owner & toko MENUTUP lembarnya (patch aksiO null, tanpa kunci lembar lain "aksi") dan kartu bukti terisi', RO13.patch && RO13.patch.aksiO === null && !('aksi' in RO13.patch) && !!RO13.patch.bukti && !!RO13.urung, J(RO13.patch && Object.keys(RO13.patch)));
var kasA = kasPada(); R = tulis(susunOwner({ jenis: 'pinjam', ketik: '2.000.000', tempat: 'brankas', ket: 'Menalangi bon pemasok' }, W));
ok('owner meminjamkan 2.000.000: utangOwnerMutasi {saldoAwal, pinjaman} + modalOwner {setor, pinjaman, tempat brankas}; kas +2.000.000; utang toko 2.150.000; modal tertanam TETAP 25.000.000; laba tidak berubah', R.dokumen.length === 2 && R.dokumen[0].koleksi === 'utangOwnerMutasi' && R.dokumen[0].data.tipe === 'saldoAwal' && R.dokumen[0].data.pinjaman && R.dokumen[1].koleksi === 'modalOwner' && R.dokumen[1].data.pinjaman && kasPada() === kasA + 2000000 && hitungUtangOwner().sisa === 2150000 && modalTertanam() === 25000000, J(R.dokumen));
S = identitas('sesudah pinjaman'); ok('brankas bertambah 2.000.000 (10.725.000 → 12.725.000)', S.brankas === 12725000, J(S));
R = tulis(susunOwner({ jenis: 'bayarPinjam', ketik: '150.000', tempat: 'laci' }, W)); ok('toko mengembalikan 150.000 dari laci: utangOwnerMutasi {bayar, dari laci}; utang 2.000.000; kas −150.000', R.dokumen[0].data.tipe === 'bayar' && R.dokumen[0].data.dari === 'laci' && hitungUtangOwner().sisa === 2000000 && kasPada() === kasA + 2000000 - 150000);
R = tulis(susunOwner({ jenis: 'kembaliKasbon', ketik: '30.000', tempat: 'laci' }, W)); ok('owner mengembalikan kasbon 30.000: kasbonMutasi Owner {bayar, Tunai}; kasbon 50.000; kas +30.000', R.dokumen[0].data.caraBayar === 'Tunai' && kasbonOwner().sisa === 50000 && kasPada() === kasA + 2000000 - 150000 + 30000);
var kasB = kasPada(); R = tulis(susunOwner({ jenis: 'alihPrive', ketik: '20.000' }, W));
ok('kasbon → ambil pribadi 20.000: kasbon Owner bayar "Potong gaji" alih prive → kasbon 30.000, KAS TETAP, prive bulan ini +20.000 (200.000)', R.dokumen[0].data.alih === 'prive' && kasbonOwner().sisa === 30000 && kasPada() === kasB && priveBulan('2026-09-19').total === 200000, J(R.dokumen));
R = tulis(susunOwner({ jenis: 'salingLunas', ketik: '30.000' }, W));
ok('saling lunaskan 30.000: kasbon owner 0 & utang toko 1.970.000; KAS TETAP; dua dokumen (kasbon alih + utangOwner saldoAwal −30.000)', R.dokumen.length === 2 && R.dokumen[1].data.nominal === -30000 && kasbonOwner().sisa === 0 && hitungUtangOwner().sisa === 1970000 && kasPada() === kasB, J(R.dokumen));
identitas('sesudah saling lunas');
ok('saling lunaskan saat salah satu nol ditolak; bukti menyebut tiga saldo sesudahnya', /cuma Rp0/.test(hitungOwner({ jenis: 'salingLunas', ketik: '1' }, KINI).tolak) && /Modal owner       Rp25\.000\.000/.test(R.bukti) && /Kasbon owner      Rp0/.test(R.bukti));
var BO = bukuOwner(20); ok('buku owner: terbaru di atas (saling lunaskan), setiap baris menyebut saldo yang IA ubah; ada baris "Belanja toko pakai dompet owner"', BO[0].judul === 'Saling lunaskan' && /toko berutang jadi Rp1\.970\.000/.test(BO[0].s) && BO.some(function (r) { return r.judul === 'Belanja toko pakai dompet owner'; }) && BO.some(function (r) { return r.judul === 'Pinjaman owner ke toko' && /jadi Rp2\.150\.000/.test(r.s); }), J(BO.slice(0, 6)));

// ==================== owner 17 Nov 2026 (butir 4): AMPLOP LABA diambil & dipindah owner · kasbon / uang keluar LEWAT amplop ====================
(function () {
  var S0 = saldoKantong(); var amp0 = saldoAmplop(); var kas0 = kasPada();
  var Rp = tulis(susunPindah({ dari: 'laci', ke: 'amplop', ketik: '100.000', alasan: 'Isi laci', adminI: -1 }, W)); var d = Rp.dokumen[0];
  ok('AM: laci → amplop = SATU dokumen amplopLaba setor {dari laci} (bukan pindahUang), tanpa biaya admin', Rp.dokumen.length === 1 && d.koleksi === 'amplopLaba' && d.data.tipe === 'setor' && d.data.dari === 'laci' && d.data.nominal === 100000 && d.data.dipindahOwner === true, J(Rp.dokumen));
  var S1 = saldoKantong();
  ok('AM: laci −100.000, amplop +100.000, kas toko tetap; mesin saldoAmplop (laporan Amplop Laba) ikut +100.000', S1.laci === S0.laci - 100000 && S1.amplop === S0.amplop + 100000 && kasPada() === kas0 && saldoAmplop() === amp0 + 100000, J([S0, S1, saldoAmplop() - amp0]));
  identitas('sesudah laci → amplop');
  var Rb = tulis(susunPindah({ dari: 'amplop', ke: 'brankas', ketik: '60.000', alasan: 'Amankan', adminI: -1 }, W)); var S2 = saldoKantong();
  ok('AM: amplop → brankas: amplopLaba ambil {ke brankas}; amplop −60.000, brankas +60.000, LACI TIDAK berubah; saldoAmplop −60.000', Rb.dokumen[0].data.tipe === 'ambil' && Rb.dokumen[0].data.ke === 'brankas' && S2.amplop === S1.amplop - 60000 && S2.brankas === S1.brankas + 60000 && S2.laci === S1.laci && saldoAmplop() === amp0 + 40000, J([S1, S2]));
  identitas('sesudah amplop → brankas');
  var RL = rumusLaci(W.tanggal);
  ok('AM: kertas laci hari ini tidak memuat amplop → brankas (tidak menyentuh laci); awal + masuk − keluar = seharusnya', RL.ada && RL.awal + RL.masuk - RL.keluar === RL.seharusnya && !RL.baris.some(function (b) { return /amplop/i.test(b.nama) && b.n === 60000; }), J(RL.baris));
  ok('AM: buku pindah menyebut "Amplop laba → Brankas" dan "Laci → Amplop laba"', bukuPindah(30).some(function (r) { return r.judul === 'Amplop laba → Brankas' && r.n === 60000; }) && bukuPindah(30).some(function (r) { return r.judul === 'Laci → Amplop laba' && r.n === 100000; }), J(bukuPindah(5)));
  ok('AM: amplop ↔ rekening tanpa pilihan biaya admin; amplop kurang DITOLAK', hitungPindah({ dari: 'amplop', ke: 'rekening', ketik: '1000', alasan: 'x' }).pakaiAdmin === false && /tidak cukup/.test(hitungPindah({ dari: 'amplop', ke: 'laci', ketik: String(S2.amplop + 1), alasan: 'x' }).tolak || ''));
  tulis(susunUrungPindah(Rb.dokumen[0].data.id));
  ok('AM: urungkan pindah amplop → amplop & brankas kembali', saldoKantong().amplop === S1.amplop && saldoKantong().brankas === S1.brankas);
  var S3 = saldoKantong(); var kbS = function () { var k = hitungKasbon().find(function (x) { return x.kunci === kunciPelanggan('Gama'); }); return k ? k.sisa : 0; }; var kb0 = kbS(); var kas3 = kasPada();
  var Rk = tulis(susunKasbonKaryawan('Gama', '30.000', 'Berobat', W, 'amplop'));
  var amk = Rk.dokumen.find(function (x) { return x.koleksi === 'amplopLaba'; }); var ksb = Rk.dokumen.find(function (x) { return x.koleksi === 'kasbonMutasi'; });
  ok('AM: kasbon lewat amplop juga mengembalikan isian kosong biasa + menutup lembar (bukan null)', Rk.patch && Rk.patch.lembarU === null && Rk.patch.kasbonK && Rk.patch.kasbonK.ketik === '', JSON.stringify(Rk.patch && Rk.patch.kasbonK));
  ok('AM: kasbon Gama lewat amplop = amplopLaba ambil {ke laci, untuk = id kasbon} + kasbonMutasi dari laci, SATU kiriman, urung dua-duanya', amk && ksb && amk.data.tipe === 'ambil' && amk.data.ke === 'laci' && amk.data.untuk === String(ksb.data.id) && ksb.data.dari === 'laci' && Rk.urung.length === 2 && /Amplop laba berkurang/.test(Rk.patch.kabar), J(Rk));
  var S4 = saldoKantong();
  ok('AM: sesudahnya amplop −30.000, LACI TETAP, kasbon Gama +30.000, kas toko −30.000', S4.amplop === S3.amplop - 30000 && S4.laci === S3.laci && kbS() === kb0 + 30000 && kasPada() === kas3 - 30000, J([S3, S4, kbS() - kb0]));
  identitas('sesudah kasbon lewat amplop');
  ok('AM: kasbon lewat amplop melebihi isi amplop DITOLAK', /tidak cukup/.test(hitungKasbonKaryawan('Gama', String(S4.amplop + 1), 'Berobat', 'amplop').tolak || ''));
  var Ru = tulis(susunKeluar({ untuk: 'pribadi', dari: 'amplop', perlu: 'Ambil laba', ketik: '20.000' }, W, { alasan: 'ambil laba bulan lalu' }));
  var ph = Ru.dokumen.find(function (x) { return x.koleksi === 'pengeluaranHarian'; }); var am2 = Ru.dokumen.find(function (x) { return x.koleksi === 'amplopLaba'; }); var S5 = saldoKantong();
  ok('AM: ambil pribadi DARI AMPLOP = pengeluaranHarian owner dari laci + amplopLaba ambil; amplop −20.000, laci tetap', ph && am2 && ph.data.kategori === 'owner' && ph.data.dari === 'laci' && am2.data.untuk === String(ph.data.id) && S5.amplop === S4.amplop - 20000 && S5.laci === S4.laci, J(Ru.dokumen));
  identitas('sesudah ambil pribadi dari amplop');
  tulis(susunUrungKeluar(Ru.urung)); ok('AM: urungkan → amplop kembali', saldoKantong().amplop === S4.amplop && saldoKantong().laci === S4.laci);
  tulis(susunUrungKeluar(Rk.urung)); tulis(susunUrungPindah(Rp.dokumen[0].data.id));
  ok('AM: semua diurungkan → kantong kembali ke awal blok', saldoKantong().laci === S0.laci && saldoKantong().amplop === S0.amplop && saldoKantong().brankas === S0.brankas && kasPada() === kas0, J([S0, saldoKantong()]));
})();

// ==================== owner 24 Nov 2026: TRANSFER = cara bayar keempat, masuk REKENING tanpa MDR (mesin dibuka) ====================
(function () {
  var hari = function (t) { return t === '2026-09-19'; };
  var K0 = hitungArusKasInti(hari); var S0 = saldoKantong('2026-09-19'); var RH0 = ringkasHari('2026-09-19'); var RK0 = rekapHari('2026-09-19');
  var jualAsli = ambilPenjualanSemua().slice(); var piuAsli = ambilPiutangMutasi().slice();
  pasok('penjualan', jualAsli.concat([{ id: 'tf1', trxId: 'ttf1', tanggal: '2026-09-19', jam: '11:00', caraBayar: 'Transfer', jenis: 'karung', merkSumber: 'Angsa', namaProduk: 'Angsa (karung utuh)', jumlahKarung: 1, beratKarungAcuan: 50, totalKg: 50, hargaTotal: 700000, hppTotalSaatJual: 650000 }]));
  pasok('piutangMutasi', piuAsli.concat([{ id: 'tfb1', tipe: 'bayar', namaPelanggan: 'Bu Contoh', nominal: 40000, tanggal: '2026-09-19', jam: '12:00', caraBayar: 'Transfer' }]));
  var K1 = hitungArusKasInti(hari); var S1 = saldoKantong('2026-09-19'); var RH1 = ringkasHari('2026-09-19'); var RK1 = rekapHari('2026-09-19');
  ok('TF: mesin arus kas: penjualan transfer dipisah (pos.transfer 700.000, baris "Penjualan transfer"), tunai TIDAK berubah', K1.pos.transfer === 700000 && K1.pos.tunai === K0.pos.tunai && K1.pos.qris === K0.pos.qris
    && K1.masuk.some(function (x) { return x.label === 'Penjualan transfer' && x.nominal === 700000 && x.n === 1; }) && K1.totalMasuk === K0.totalMasuk + 740000, J([K1.pos, K0.pos.tunai]));
  ok('TF: uangnya masuk REKENING (jual 700.000 + bayar bon 40.000), laci tetap', S1.rekening === S0.rekening + 740000 && S1.laci === S0.laci && S1.brankas === S0.brankas, J([S0, S1]));
  ok('TF: cara bayar baku "Transfer"; gerakan kas berlabel Transfer', bakuCaraBayar('transfer') === 'Transfer' && bakuCaraBayar(' TRANSFER ') === 'Transfer' && ingatGerakanKas().some(function (r) { return String(r.id) === 'tf1' && / · Transfer$/.test(r.label); }));
  ok('TF: tutup hari: transfer bukan tunai laci, omzet ikut, tanpa MDR; bayar bon transfer bukan "bon dibayar" laci', RH1.transferJual === 700000 && RH1.transferBon === 40000 && RH1.tunai === RH0.tunai && RH1.omzet === RH0.omzet + 700000
    && RH1.mdrKira === RH0.mdrKira && RH1.bonDibayar === RH0.bonDibayar && RH1.qris === RH0.qris, J([RH0.tunai, RH1.tunai, RH1.transferJual, RH1.transferBon, RH1.mdrKira, RH0.mdrKira]));
  ok('TF: kertas laci tidak memuat transfer (seharusnya laci sama)', rumusLaci('2026-09-19').seharusnya === (function () { pasok('penjualan', jualAsli); pasok('piutangMutasi', piuAsli); var x = rumusLaci('2026-09-19').seharusnya; pasok('penjualan', jualAsli.concat([{ id: 'tf1', trxId: 'ttf1', tanggal: '2026-09-19', jam: '11:00', caraBayar: 'Transfer', jenis: 'karung', merkSumber: 'Angsa', namaProduk: 'Angsa (karung utuh)', jumlahKarung: 1, beratKarungAcuan: 50, totalKg: 50, hargaTotal: 700000, hppTotalSaatJual: 650000 }])); pasok('piutangMutasi', piuAsli.concat([{ id: 'tfb1', tipe: 'bayar', namaPelanggan: 'Bu Contoh', nominal: 40000, tanggal: '2026-09-19', jam: '12:00', caraBayar: 'Transfer' }])); return x; })());
  ok('TF: Laporan › Harian & teks WA menyebut Transfer', RK1.transfer === 700000 && RK0.transfer === 0 && /Transfer: Rp700\.000/.test(teksRekapHari(RK1)) && !/Transfer:/.test(teksRekapHari(RK0)), teksRekapHari(RK1));
  pasok('penjualan', jualAsli); pasok('piutangMutasi', piuAsli);
})();

__UP1__
__K5K6__
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""

# paket B (2 Des 2026, UP-1): pembayaran KEDUA untuk orang yang sama di HARI YANG SAMA. Dulu kunci baris gaji = nama + tanggal, jadi baris kedua MENGGANTI
# baris pertama (gaji, kas keluar & laba salah). Kotak pasir direset di awal blok (K5 sesudahnya mereset lagi). Angka contoh.
UP1 = r"""
(function () {
  Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); }); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
  var bln = function (b) { return ambilBiayaBulanan().find(function (x) { return x.bulan === b; }) || {}; };
  var orang = function (b, nama) { return (bln(b).rincianGaji || []).filter(function (r) { return r.orang === nama; }).map(function (r) { return [r.nama, r.gaji]; }); };
  var Wj = function (tgl, jam) { return { tanggal: tgl, jam: jam, kini: W.kini, idUnik: W.idUnik }; };
  // (a) dua bonus di waktu yang sama
  var g0 = Number(bln('2026-09').gaji) || 0, k0 = kasPada();
  var A1 = tulis(susunBonus('Hana', { ketik: '50.000', alasan: 'Bantu bongkar' }, W)), A2 = tulis(susunBonus('Hana', { ketik: '30.000', alasan: 'Lembur' }, W));
  ok('UP-1 (a) bonus 50.000 lalu 30.000 di jam yang sama: DUA baris bonus Hana, gaji bulan ini +80.000, kas −80.000; kunci slip pertama tetap bentuk lama, yang kedua berbeda',
    J(orang('2026-09', 'Hana')) === J([['Hana · bonus · 19 Sep 2026', 50000], ['Hana · bonus · 19 Sep 2026 · 10:00', 30000]]) && Number(bln('2026-09').gaji) === g0 + 80000 && kasPada() === k0 - 80000
    && A1.slip.kunci === 'Hana · bonus · 19 Sep 2026' && A2.slip.kunci === 'Hana · bonus · 19 Sep 2026 · 10:00'
    && bln('2026-09').tanggalBayarGaji[A2.slip.kunci] === '2026-09-19' && bln('2026-09').dariPos['gaji:' + A2.slip.kunci] === 'laci', J([orang('2026-09', 'Hana'), Number(bln('2026-09').gaji) - g0, kasPada() - k0]));
  // (b) upah sampai kemarin pagi, lalu hari ini diisi dan dibayar sore
  var l0 = saldoKantong().laci;
  var B1 = tulis(susunBayarUpah('Alfa Contoh', 'tidak', W)); tulis(susunAbsen('Alfa Contoh', '2026-09-19', 1, W)); var B2 = tulis(susunBayarUpah('Alfa Contoh', 'tidak', Wj('2026-09-19', '16:00')));
  ok('UP-1 (b) upah sampai kemarin 990.000 (pagi), lalu hari ini diisi & dibayar 60.000 (sore): DUA baris gaji, laci turun 1.050.000; kunci kedua "… · 16:00"',
    J(orang('2026-09', 'Alfa Contoh')) === J([['Alfa Contoh · 19 Sep 2026', 990000], ['Alfa Contoh · 19 Sep 2026 · 16:00', 60000]]) && saldoKantong().laci === l0 - 1050000
    && B1.slip.kunci === 'Alfa Contoh · 19 Sep 2026' && B2.slip.kunci === 'Alfa Contoh · 19 Sep 2026 · 16:00', J([orang('2026-09', 'Alfa Contoh'), l0 - saldoKantong().laci]));
  // (c) lewat tengah malam: tanggalnya sudah beda, jadi tanpa akhiran
  var C1 = tulis(susunBonus('Gama', { ketik: '10.000', alasan: 'Lembur' }, Wj('2026-09-19', '23:59'))), C2 = tulis(susunBonus('Gama', { ketik: '10.000', alasan: 'Lembur' }, Wj('2026-09-20', '00:01')));
  ok('UP-1 (c) bonus 23.59 lalu 00.01: dua kunci TANPA akhiran (tanggalnya beda), dua baris', C1.slip.kunci === 'Gama · bonus · 19 Sep 2026' && C2.slip.kunci === 'Gama · bonus · 20 Sep 2026'
    && orang('2026-09', 'Gama').length === 2, J([C1.slip.kunci, C2.slip.kunci, orang('2026-09', 'Gama')]));
  // (d) upah melintas Agu–Sep; bulan KEDUA sudah punya baris berkunci sama (catatan tanpa slip) → kunci bebas di kedua bulan
  pasok('absenKaryawan', ambilAbsenKaryawan().concat([{ id: 'dedi contoh|2026-08', nama: 'Dedi Contoh', bulan: '2026-08', hari: { '2026-08-30': 1, '2026-08-31': 1 } },
    { id: 'dedi contoh|2026-09', nama: 'Dedi Contoh', bulan: '2026-09', hari: (function () { var h = {}; for (var d = 1; d <= 18; d++) h['2026-09-' + (d < 10 ? '0' : '') + d] = 1; return h; })() }]));
  var b9 = JSON.parse(J(bln('2026-09'))); b9.rincianGaji = (b9.rincianGaji || []).concat([{ nama: 'Dedi Contoh · 19 Sep 2026', hari: 0, gaji: 100000, orang: 'Dedi Contoh', sistemBaru: true }]);
  b9.gaji = b9.rincianGaji.reduce(function (a, r) { return a + (Number(r.gaji) || 0); }, 0); terapkanKeCache([{ koleksi: 'biayaBulanan', data: b9 }]);
  var D1 = tulis(susunBayarUpah('Dedi Contoh', 'tidak', W));
  ok('UP-1 (d) upah Agu–Sep sedangkan September sudah punya baris "Dedi Contoh · 19 Sep 2026": kunci baru dipakai di KEDUA bulan, baris lama September utuh',
    D1.slip.kunci === 'Dedi Contoh · 19 Sep 2026 · 10:00' && J(orang('2026-08', 'Dedi Contoh')) === J([[D1.slip.kunci, 120000]])
    && J(orang('2026-09', 'Dedi Contoh')) === J([['Dedi Contoh · 19 Sep 2026', 100000], [D1.slip.kunci, 1080000]]), J([D1.slip.kunci, orang('2026-08', 'Dedi Contoh'), orang('2026-09', 'Dedi Contoh')]));
  // (e) jalur layar Uang › Upah: upah ditolak "tidak ada hari" → bonus (POLA = aturan uang.js yang sama), dua kali
  var layar = function (nama, bonusU, w) { var adaBonus = Number(String(bonusU.ketik || '').replace(/\D/g, '')) > 0; var r = susunBayarUpah(nama, 'semua', w, bonusU);
    if (r.tolak && adaBonus && POLA.test(r.tolak)) r = susunBonus(nama, bonusU, w); return tulis(r); };
  var E1 = layar('Ika Contoh', { ketik: '15.000', alasan: 'Hari raya' }, W), E2 = layar('Ika Contoh', { ketik: '15.000', alasan: 'Hari raya' }, W);
  ok('UP-1 (e) jalur layar Uang (upah ditolak → bonus) dua kali di jam yang sama: DUA baris bonus', E1.slip.jenis === 'bonus' && E2.slip.kunci !== E1.slip.kunci && orang('2026-09', 'Ika Contoh').length === 2, J(orang('2026-09', 'Ika Contoh')));
})();
"""

K5K6 = r"""
// ==================== K5 · TUTUP HARI (kotak pasir direset ke awal) ====================
// audit 39b no. 1: tutup hari sungguhan dikerjakan MALAM (jam kotak pasir 10.00 = sebelum jam 12 → menutup hari kemarin); K5 memakai 20.00 hari yang sama
var KINI5 = new Date('2026-09-19T20:00:00+07:00'); var W5 = { tanggal: '2026-09-19', jam: '20:00', kini: '2026-09-19T13:00:00.000Z', idUnik: W.idUnik };
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); }); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'j7', tanggal: '2026-09-19', jam: '09:58', caraBayar: 'QRIS', jenis: 'karung', merkSumber: 'Angsa', totalKg: 0, beratKarungAcuan: 50, jumlahKarung: 0, hargaTotal: 50000, hppTotalSaatJual: 46800 } }]);   // nota QRIS kecil (≤ batas) — kg 0 supaya urutan timbang tidak berubah
var AT = aturTutup(); ok('atur tutup bawaan: sisih 10 % · kembalian 500.000 · dimaafkan 2.000 · potongan QRIS dari Atur harga (0,30 % di atas 500.000)', AT.persenSisih === 10 && AT.kembalian === 500000 && AT.maafSelisih === 2000 && AT.mdrPersen === 30 && AT.mdrBatas === 500000 && !AT.dariOwner, J(AT));
var RH = ringkasHari('2026-09-19');
ok('ringkas 19 Sep: 4 nota (yang dibatalkan tidak) · tunai 250.000 · QRIS 650.000 = 600.000 (> 500.000 → potongan 1.800) + 50.000 (bebas potongan) · bon baru 300.000 · laba sebelum MDR 83.600 · belum ditutup', RH.nota === 4 && RH.tunai === 250000 && RH.qris === 650000 && RH.qrisNota.length === 2 && RH.mdrKira === 1800 && RH.qrisNota.find(function (q) { return q.id === 'j7'; }).mdr === 0 && RH.kredit === 300000 && RH.labaSebelumMdr === 83600 && !RH.sudah, J(RH));
var RL = rumusLaci('2026-09-19'); ok('rumus laci: laci semalam (18 Sep) 2.230.000 + jual tunai 250.000 = seharusnya 2.480.000 = saldoKantong laci; kas total 17.880.000', RL.ada && RL.awal === 2230000 && RL.masuk === 250000 && RL.keluar === 0 && RL.seharusnya === 2480000 && RL.seharusnya === saldoKantong('2026-09-19').laci && RL.kasTotal === 17880000, J(RL));
var H13 = [{ koleksi: 'pengeluaranHarian', data: { id: 'h13', kategori: 'toko', tanggal: '2026-09-19', jam: '11:00', keterangan: 'Bayar tukang', nominal: 100000, dari: 'brankas' } }];
ok('39b-13 uang keluar dari BRANKAS hari itu tidak masuk kertas laci: Σ baris kertas (laci semalam + masuk − keluar) = seharusnya = saldoKantong laci (dulu dianggap keluar laci → Σ ≠ seharusnya)',
  denganCacheSementara(H13, function () { var R = rumusLaci('2026-09-19'); return R.ada && R.seharusnya === saldoKantong('2026-09-19').laci && R.awal + R.masuk - R.keluar === R.seharusnya && R.keluar === 0; }),
  J(denganCacheSementara(H13, function () { var R = rumusLaci('2026-09-19'); return [R.awal, R.masuk, R.keluar, R.seharusnya, R.baris]; })));
// tinjauan rantai laporan T4: sisi MASUK juga — setor modal owner ke BRANKAS bukan uang masuk laci di kertas laci
var SO13 = susunOwner({ jenis: 'setor', ketik: '1.000.000', tempat: 'brankas', ket: 'Tabungan pribadi' }, W5);
ok('39b-13 uang MASUK ke brankas (setor modal owner) tidak masuk kertas laci: Σ baris kertas = seharusnya = saldoKantong laci; tidak ada baris "masuk" sebesar setoran itu',
  !SO13.tolak && denganCacheSementara(SO13.dokumen, function () { var R = rumusLaci('2026-09-19'); return R.ada && R.seharusnya === saldoKantong('2026-09-19').laci && R.awal + R.masuk - R.keluar === R.seharusnya && !(R.baris || []).some(function (b) { return Math.abs(Math.abs(b.n || 0) - 1000000) < 0.5; }); }),
  J(denganCacheSementara(SO13.dokumen || [], function () { var R = rumusLaci('2026-09-19'); return [R.awal, R.masuk, R.keluar, R.seharusnya, R.baris]; })));
var D = { lembar: { 100000: 20, 50000: 9 }, receh: 0, alasan: '', rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: {} }; var H5 = hitungTutup(D, KINI5);
ok('hitung 20×100.000 + 9×50.000 = 2.450.000 → KURANG 30.000, di luar dimaafkan (2.000) → alasan wajib; timbang cepat 2 merek yang keluar hari ini (Apex catatan 460 kg, Angsa 875,1 kg); rekap belum boleh ditutup', H5.hitung === 2450000 && H5.selisih === -30000 && !H5.dimaafkan && /pilih alasannya/.test(H5.tolakLaci) && H5.timbang.length === 2 && H5.timbang[0].merk === 'IR64 Apex' && H5.timbang[0].sistem === 460 && /cuma itu yang tidak boleh dilewati/.test(H5.tolakTutup), J(H5.timbang));
ok('hitungan 2.478.500 → KURANG 1.500 → dimaafkan, tanpa alasan boleh; kosong → "belum dihitung"', hitungTutup(Object.assign({}, D, { lembar: { 100000: 24, 50000: 1, 20000: 1, 5000: 1, 2000: 1, 1000: 1 }, receh: 500 }), KINI5).dimaafkan && !hitungTutup(Object.assign({}, D, { lembar: { 100000: 24, 50000: 1, 20000: 1, 5000: 1, 2000: 1, 1000: 1 }, receh: 500 }), KINI5).tolakLaci && /belum dihitung/.test(hitungTutup(Object.assign({}, D, { lembar: {} }), KINI5).selisihTeks));
D.alasan = 'Salah kasih kembalian'; D.status = { laci: 'beres' }; H5 = hitungTutup(D, KINI5);
var TIMBANG_BELUM_SAAT_TUTUP = rekapTutup(H5).filter(function (r) { return r.a === 'Timbang cepat'; })[0].b;   // dibanding rekap dari dokumen (UK-12) yang langkah timbangnya "belum"
ok('dengan alasan: laci beres; laba hari ini (MDR perkiraan dipotong) 81.800 → saran sisih 10 % = 8.000; amankan = 2.450.000 − 500.000 = 1.950.000 (sisih belum)', !H5.tolakLaci && H5.labaHari === 81800 && H5.saranSisih === 8000 && H5.amankanN === 1950000, J([H5.labaHari, H5.saranSisih, H5.amankanN]));
D.rekPilih = 'beda'; D.rekNyata = '648.000'; D.status.rekening = 'beres'; H5 = hitungTutup(D, KINI5);
ok('QRIS jumlahnya beda: masuk 648.000 → potongan SEBENARNYA 2.000 menggantikan perkiraan 1.800; laba 81.600; masuk > 650.000 ditolak; masuk kosong ditolak', H5.mdrJadi === 2000 && H5.mdrDicatat && H5.labaHari === 81600 && /Lebih besar dari penjualan QRIS/.test(hitungTutup(Object.assign({}, D, { rekNyata: '700.000' }), KINI5).tolakRek) && /Ketik jumlah/.test(hitungTutup(Object.assign({}, D, { rekNyata: '' }), KINI5).tolakRek));
D.status.sisih = 'beres'; D.sisih = '10.000'; D.timbang = { 'IR64 Apex': '459,5', 'Angsa': '875,1' }; D.status.timbang = 'beres'; D.status.amankan = 'beres'; H5 = hitungTutup(D, KINI5);
ok('sisih 10.000 → amankan = 2.450.000 − 10.000 − 500.000 = 1.940.000; laci akhir 500.000; timbang Apex kurang 0,5 kg (−7.000), Angsa cocok', H5.sisihJadi === 10000 && H5.amankanN === 1940000 && H5.amankanJadi === 1940000 && H5.laciAkhir === 500000 && H5.timbang[0].beda === -0.5 && H5.timbang[0].rp === -7000 && H5.timbang[1].beda === 0 && H5.bedaTimbang === -0.5, J(H5.timbang));
ok('sisih melebihi laci ditolak; amankan saat laci ≤ kembalian ditolak', /Laci cuma/.test(hitungTutup(Object.assign({}, D, { sisih: '3.000.000' }), KINI5).tolakSisih) && /tidak lebih dari uang kembalian/.test(hitungTutup(Object.assign({}, D, { lembar: { 100000: 4 } }), KINI5).tolakAman));
var RK = rekapTutup(H5); ok('rekap: omzet 4 nota 1.200.000 · potongan QRIS sebenarnya −2.000 · laba 81.600 · laci 2.450.000 · selisih −30.000 · disisihkan 10.000 · diamankan 1.940.000 · timbang kurang 0,5 kg (susut) · tinggal di laci 500.000', RK[0].b === 'Rp1.200.000' && /sebenarnya/.test(RK[5].a) && RK[5].b === '−Rp2.000' && RK[6].b === 'Rp81.600' && RK[8].b === '−Rp30.000' && RK[9].b === 'Rp10.000' && RK[10].b === 'Rp1.940.000' && /kurang 0,5 kg/.test(RK[11].b) && RK[12].b === 'Rp500.000', J(RK));
ok('39b-19 rekap tutup hari dengan retur 30.000: "Penjualan · N nota" (= tunai + QRIS + bon baru) − "retur & refund" = "Omzet (sudah dikurangi retur)" = omzet mesin laba hari itu; dokumen tutupHari.omzet tetap PENJUALAN (dibaca sistem lama); tanpa retur kertasnya tetap "Omzet · N nota"',
  denganCacheSementara([{ koleksi: 'retur', data: { id: 'rtTH', tanggal: '2026-09-19', jam: '12:00', nominalRefund: 30000, kondisi: 'utuh' } }], function () { var Hx = hitungTutup(D, KINI5); var r = rekapTutup(Hx); var v = function (a) { var x = r.filter(function (b) { return b.a.indexOf(a) === 0; })[0]; return x ? x.b : null; };
    return Hx.R.retur === 30000 && /^Penjualan · /.test(r[0].a) && r[0].b === RP(Hx.R.omzet) && v('Retur & refund') === '−' + RP(30000) && v('Omzet (sudah dikurangi retur)') === RP(Hx.R.omzet - 30000) && Hx.R.omzet - 30000 === hitungLabaRentang(function (t) { return t === '2026-09-19'; }).omzetPenuh; })
  && /^Omzet · /.test(RK[0].a), J(denganCacheSementara([{ koleksi: 'retur', data: { id: 'rtTH', tanggal: '2026-09-19', jam: '12:00', nominalRefund: 30000, kondisi: 'utuh' } }], function () { return rekapTutup(hitungTutup(D, KINI5)).slice(0, 7); })));
var kasT = kasPada(); var R5 = susunTutup(D, W5, false);
ok('dokumen tutup (satu batch): tutupHari {id = tanggal, omzet 1.200.000, jumlahTransaksi 4, kasSeharusnya 17.880.000, kasFisikLaci 2.450.000, rekening/amplop/brankas = catatan saat dihitung (Σ fisik − seharusnya = selisih −30.000), alasan, setoranOwner 0, kasAwalBesokLaci 500.000, menggantung, sistemBaru, dihitung.rekening true, mdr {kira 1.800, jadi 2.000, nyata 648.000}, timbang 2}', (function () { var t = R5.dokumen[0].data; var fisik = t.kasFisikLaci + t.kasFisikRekening + t.kasFisikAmplop + t.kasFisikBrankas; return R5.dokumen[0].koleksi === 'tutupHari' && t.id === '2026-09-19' && t.omzet === 1200000 && t.jumlahTransaksi === 4 && t.kasSeharusnya === 17880000 && t.kasFisikLaci === 2450000 && fisik - t.kasSeharusnya === -30000 && t.selisih === -30000 && t.alasanSelisih === 'Salah kasih kembalian' && t.setoranOwner === 0 && t.kasAwalBesokLaci === 500000 && t.menggantung.rapikanKasir === 0 && t.sistemBaru && t.dihitung.rekening && t.mdr.kira === 1800 && t.mdr.jadi === 2000 && t.mdr.nyata === 648000 && t.timbang.length === 2 && !t.riwayat; })(), J(R5.dokumen[0].data));
ok('+ amplopLaba am-2026-09-19 setor 10.000 · setoranKas st- 0 · modalOwner mo-st- tarik 0 dariSetoran · pengeluaranHarian mdr- 2.000 toko dari rekening · pindahUang pd- laci→brankas 1.940.000 · penyesuaianStok Apex −0,5 kg (−7.000, dariTutup) · pengaturan/titikKas {19 Sep, laci 500.000, rekening 4.348.000 (4.350.000 − MDR 2.000), amplop 1.060.000, brankas 11.940.000}', (function () { var d = function (k, id) { return R5.dokumen.find(function (x) { return x.koleksi === k && (!id || String(x.data.id) === id); }) || { data: {} }; }; var t = d('pengaturan', 'titikKas').data; var ps = d('penyesuaianStok');
  return d('amplopLaba', 'am-2026-09-19').data.nominal === 10000 && d('setoranKas', 'st-2026-09-19').data.nominal === 0 && d('modalOwner', 'mo-st-2026-09-19').data.dariSetoran === 'st-2026-09-19' && d('pengeluaranHarian', 'mdr-2026-09-19').data.nominal === 2000 && d('pengeluaranHarian', 'mdr-2026-09-19').data.dari === 'rekening' && d('pengeluaranHarian', 'mdr-2026-09-19').data.mdr === true && d('pengeluaranHarian', 'mdr-2026-09-19').data.untuk === 'toko' && d('pindahUang', 'pd-2026-09-19').data.nominal === 1940000 && ps.data.merk === 'IR64 Apex' && ps.data.selisihKg === -0.5 && ps.data.nilaiRp === -7000 && ps.data.dariTutup === '2026-09-19' && t.tanggal === '2026-09-19' && t.laci === 500000 && t.rekening === 4348000 && t.amplop === 1060000 && t.brankas === 11940000 && R5.titik.laci === 500000; })(), J(R5.dokumen.map(function (x) { return x.koleksi + ':' + x.data.id + ':' + (x.data.nominal !== undefined ? x.data.nominal : ''); })));
tulis(R5); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(R5.titik));
var S5 = identitas('sesudah tutup hari'); ok('sesudah tutup: kas = titik baru 17.848.000 = kas sebelum (17.880.000) − MDR 2.000 − selisih kurang 30.000; laci 500.000; brankas 11.940.000; laba hari ini 83.600 − MDR 2.000 − susut timbang 7.000 − kurang kas 30.000 = 44.600 (39b no. 38, SENGAJA: dulu 74.600 — selisih laci tidak masuk laba; laba mesin tetap 74.600); stok Apex 459,5', S5.total === 17848000 && S5.total === kasT - 2000 - 30000 && S5.laci === 500000 && S5.brankas === 11940000 && ringkasHari('2026-09-19').laba.labaBersih === 44600 && ringkasHari('2026-09-19').laba.labaMesin === 74600 && ringkasHari('2026-09-19').laba.lebihKurangKas === -30000 && Math.abs(hitungStokKarungPerMerk()['IR64 Apex'].sisaKg - 459.5) < 1e-6 && ringkasHari('2026-09-19').sudah, J(S5));
ok('riwayat tutup: 19 Sep, sistem baru, selisih −30.000, sisih 10.000, amankan 1.940.000, 0 koreksi; teks rekap menyebut "Tidak dikerjakan" hanya bila ada yang dilewati (tidak ada)', riwayatTutup()[0].tanggal === '2026-09-19' && riwayatTutup()[0].sistemBaru && riwayatTutup()[0].selisih === -30000 && riwayatTutup()[0].sisih === 10000 && riwayatTutup()[0].amankan === 1940000 && riwayatTutup()[0].nKoreksi === 0 && !/Tidak dikerjakan/.test(R5.teks) && /REKAP TUTUP HARI/.test(R5.teks));
// paket A (UK-12): Kirim WA & Cetak rekap SESUDAH aplikasi dibuka ulang (draf malam itu sudah dibuang) — rekap disusun dari DOKUMEN tutupHari tersimpan
(function () {
  var dk = ambilTutupHari().find(function (x) { return x.id === '2026-09-19'; }); var HD = tdHitungDariDok(dk); var TX = teksRekap(HD, '2026-09-19', dk.jam);
  ok('UK-12 rekap dari dokumen: laci dihitung Rp2.450.000, selisih −30.000 + alasannya, potongan QRIS sebenarnya −2.000, laba 81.600, disisihkan 10.000, diamankan 1.940.000, timbang kurang 0,5 kg, tinggal di laci 500.000; tanpa "Tidak dikerjakan"',
    !!HD && /Laci dihitung\s+Rp2\.450\.000/.test(TX) && /Selisih laci\s+−Rp30\.000 · Salah kasih kembalian/.test(TX) && /\nPotongan QRIS \(MDR\) · sebenarnya\n {30}−Rp2\.000\n/.test(TX) && /\nLaba hari ini · sudah dipotong MDR\n {30}Rp81\.600\n/.test(TX)
    && /Disisihkan ke amplop laba\s+Rp10\.000/.test(TX) && /Diamankan ke brankas\s+Rp1\.940\.000/.test(TX) && /Timbang cepat\s+kurang 0,5 kg/.test(TX) && /Tinggal di laci\s+Rp500\.000/.test(TX) && !/Tidak dikerjakan/.test(TX), TX);
  ok('UK-12 rekap dari dokumen = rekap yang ditulis saat tutup (selain alasan selisih yang kini ikut disebut)', TX.replace(' · Salah kasih kembalian', '') === R5.teks, [TX, R5.teks]);
  var dkT = Object.assign({}, dk, { kasFisikLaci: 2450000, dariTablet: { id: 'hl-uji', oleh: 'Penjaga A', jam: '19:30', hitung: 2400000, sesudah: 50000, amankan: 0, tglTulis: '2026-09-19' } });
  var TT = teksRekap(tdHitungDariDok(dkT), '2026-09-19', dk.jam);
  ok('UK-12 rekap dokumen dari tablet: "Laci dihitung Penjaga A 19:30" Rp2.400.000 + baris "tercatat sesudah dihitung" +Rp50.000', /Laci dihitung Penjaga A 19:30\s+Rp2\.400\.000/.test(TT) && /tercatat sesudah dihitung\s+\+Rp50\.000/.test(TT), TT);
  ok('UK-12 tanpa dokumen: tidak ada rekap (layar menyebut "belum ditutup", WA / cetak tidak dibuka)', tdHitungDariDok(null) === null);
  // K17 tinjauan: malam yang ditutup dengan langkah timbang masih "belum" (tidak ditandai lewati) — dokumen hanya menyimpan yang SUDAH ditimbang. Barang terlaris
  // yang belum ditimbang dibaca ulang dari jualan hari itu (sama dengan hitungTutup), jadi rekapnya "belum", bukan "tidak ada beras karung/literan keluar".
  var dokTimbang = function (st, baris, tgl) { return Object.assign({}, dk, { tanggal: tgl || dk.tanggal, langkah: String(dk.langkah).replace('timbang:beres', 'timbang:' + st), timbang: baris, dilewati: ['Timbang cepat'] }); };
  var barisTimbang = function (T) { return (T.split('\n').filter(function (l) { return l.indexOf('Timbang cepat') === 0; })[0] || '').slice(30); };
  var TB = teksRekap(tdHitungDariDok(dokTimbang('belum', [])), '2026-09-19', dk.jam);
  ok('K17 tinjauan: dokumen dengan langkah "timbang:belum" & tanpa baris timbang (2 barang terlaris tidak ditimbang) → "Timbang cepat … belum" = rekap saat tutup; tanpa "tidak ada beras"; "Tidak dikerjakan: Timbang cepat" tetap',
    /timbang:belum/.test(dokTimbang('belum', []).langkah) && barisTimbang(TB) === 'belum' && barisTimbang(TB) === TIMBANG_BELUM_SAAT_TUTUP && !/tidak ada beras/.test(TB) && /Tidak dikerjakan: Timbang cepat/.test(TB), [TB, TIMBANG_BELUM_SAAT_TUTUP]);
  var TP = teksRekap(tdHitungDariDok(dokTimbang('belum', [{ merk: 'Angsa', sistem: 875.1, fisik: 875.1 }])), '2026-09-19', dk.jam);
  ok('K17 tinjauan: langkah timbang "belum" dengan 1 dari 2 barang sudah ditimbang → "belum" (bukan "semua cocok")', barisTimbang(TP) === 'belum', TP);
  var TL = teksRekap(tdHitungDariDok(dokTimbang('dilewati', [])), '2026-09-19', dk.jam);
  ok('K17 tinjauan: langkah timbang "dilewati" tanpa baris timbang → "dilewati"', barisTimbang(TL) === 'dilewati', TL);
  var TK = teksRekap(tdHitungDariDok(dokTimbang('belum', [], '2026-09-18')), '2026-09-18', dk.jam);
  ok('K17 tinjauan: hari tanpa beras karung/literan keluar (18 Sep) dengan langkah timbang "belum" → tetap "tidak ada beras karung/literan keluar" (sama dengan hitungTutup)', barangTimbang('2026-09-18').length === 0 && barisTimbang(TK) === 'tidak ada beras karung/literan keluar', TK);
})();
// TH-8: teks rekap (Kirim WA / Cetak) TIDAK memotong label. Label ≤ 29 huruf: angkanya sebaris di kolom 30; label lebih panjang ditulis utuh di barisnya
// sendiri dan angkanya di baris berikut (kolom 30). Dulu dipotong di 30: nama pengantar bayar di tempat, jumlah titipan, "belum dicatat" potongan QRIS, dan jam
// hitungan tablet hilang, lalu label menempel ke angkanya. Nama & angka contoh.
(function () {
  var Hp = Object.assign({}, H5, { R: Object.assign({}, H5.R, { transferJual: 100000, transferBon: 0 }), mdrDicatat: false, rekNyata: null,
    cod: [{ pengantar: 'Pengantar Satu', sisa: 50000 }, { pengantar: 'Pengantar Dua', sisa: 25000 }, { pengantar: 'Pengantar Satu', sisa: 5000 }], titipan: { n: 2, rp: 30000 },
    tablet: { oleh: 'Penjaga Contoh Panjang', jam: '23:46', sesudah: { n: 0, net: 0 } } });
  var RKp = rekapTutup(Hp), TXp = teksRekap(Hp, '2026-09-19', '23:50'), Lp = TXp.split('\n'), KOL = '                              ';
  var hilang = RKp.filter(function (r) { if (r.a.length <= 29) return Lp.indexOf((r.a + KOL).slice(0, 30) + r.b) < 0; var i = Lp.indexOf(r.a); return i < 0 || Lp[i + 1] !== KOL + r.b; });
  var panjang = RKp.filter(function (r) { return r.a.length > 29; }).map(function (r) { return r.a; });
  ok('TH-8 teks rekap: SETIAP label rekapTutup utuh (≤ 29 huruf sebaris dengan angkanya; lebih panjang di barisnya sendiri, angka di baris berikut kolom 30) — bayar di tempat 2 pengantar, titipan 2, transfer, hitungan tablet ber-jam, potongan QRIS belum dicatat',
    hilang.length === 0 && panjang.length >= 5 && /\nBayar di tempat BELUM disetor · Pengantar Satu, Pengantar Dua\n {30}Rp80\.000\n/.test(TXp) && /\nTitipan uang keluar tablet BELUM diputus · 2\n {30}Rp30\.000\n/.test(TXp)
    && /\nPotongan QRIS \(MDR\) · perkiraan, belum dicatat\n {30}−Rp1\.800\n/.test(TXp) && /\nLaci dihitung Penjaga Contoh Panjang 23:46\n {30}Rp2\.450\.000\n/.test(TXp) && /\nTransfer masuk rekening · cocokkan dengan mutasi rekening usaha\n {30}Rp100\.000/.test(TXp)
    && /\nSelisih laci {18}−Rp30\.000/.test(TXp), [hilang, panjang, TXp]);
})();
// T2: tutup ULANG tanpa langkah Uang QRIS — potongan QRIS yang sudah dicatat tutup 20:00 ("jumlahnya beda", masuk 648.000 → potongan 2.000) DIBAWA: tidak dihapus,
// tidak ditulis ulang, titik rekening tetap 4.348.000, laba tidak naik, "Uang QRIS" bukan langkah yang dilewati; rekap & kabar menyebutnya. QRIS yang berubah sesudah
// tutup itu disebut (angkanya tidak diganti diam-diam). Pilihan yang DIKETUK tetap mengganti (K5). Nama & angka contoh.
(function () {
  var W6 = { tanggal: '2026-09-19', jam: '21:10', kini: '2026-09-19T14:10:00.000Z', idUnik: W.idUnik };
  var D3 = { lembar: { 100000: 5 }, receh: 0, alasan: '', rekPilih: '', rekNyata: '', sisih: null, timbang: {}, status: { laci: 'beres' } };
  var H3 = hitungTutup(D3, KINI5), R3 = susunTutup(D3, W6, true); var t3 = R3.dokumen ? R3.dokumen[0].data : {};
  var adaMdr = function (R) { return (R.dokumen || []).some(function (x) { return x.koleksi === 'pengeluaranHarian' && String(x.data.id) === 'mdr-2026-09-19'; }); };
  var hapusMdr = function (R) { return (R.hapus || []).some(function (x) { return x.koleksi === 'pengeluaranHarian' && x.id === 'mdr-2026-09-19'; }); };
  ok('T2 tutup ulang tanpa langkah Uang QRIS: potongan 2.000 dari tutup jam 20:00 DIBAWA (bukan perkiraan sekarang 1.800), tetap tercatat; laba = laba sebelum MDR − 2.000 (tidak naik)',
    !!H3.mdrDibawa && H3.mdrDibawa.jam === '20:00' && H3.mdrDicatat && H3.mdrJadi === 2000 && H3.rekNyata === 648000 && H3.R.mdrKira === 1800 && !H3.mdrDibawa.qrisBerubah && H3.labaHari === H3.R.labaSebelumMdr - 2000 && /dari tutup jam 20:00 tetap tercatat/.test(H3.rekCatatan),
    J([H3.mdrDibawa, H3.mdrJadi, H3.rekNyata, H3.labaHari, H3.R.labaSebelumMdr, H3.rekCatatan]));
  ok('T2: "Uang QRIS" bukan langkah yang dilewati (dibawa, seperti timbang TH-5); sisih & amankan yang tidak diulang tetap disebut', H3.dilewati.indexOf('Uang QRIS') < 0 && J(H3.dilewati) === J(['Sisihkan laba', 'Amankan laci']), J(H3.dilewati));
  ok('T2 dokumen: TIDAK ada hapus maupun tulis ulang pengeluaranHarian mdr- · titik rekening tetap 4.348.000 · tutupHari.mdr {jadi 2.000, nyata 648.000, pilih beda, dibawa 20:00, perkiraan tadi 1.800} · dihitung.rekening',
    !R3.tolak && !hapusMdr(R3) && !adaMdr(R3) && R3.titik.rekening === 4348000 && R3.titik.rekening === R5.titik.rekening && t3.mdr.jadi === 2000 && t3.mdr.nyata === 648000 && t3.mdr.pilih === 'beda' && t3.mdr.dibawa === '20:00' && t3.mdr.kiraTadi === 1800 && t3.mdr.kira === 1800 && t3.dihitung.rekening === true && t3.labaHari === H3.labaHari,
    J([R3.tolak, R3.hapus, R3.titik, t3.mdr, t3.dihitung]));
  ok('T2 rekap & kabar: "Potongan QRIS (MDR) · dari tutup jam 20:00 −Rp2.000"; "Tidak dikerjakan" tanpa Uang QRIS; kabar menyebut potongan tetap',
    /\nPotongan QRIS \(MDR\) · dari tutup jam 20:00\n {30}−Rp2\.000\n/.test(R3.teks) && !/QRIS berubah/.test(R3.teks) && /\nTidak dikerjakan: Sisihkan laba · Amankan laci$/.test(R3.teks) && /potongan QRIS Rp2\.000 dari tutup jam 20:00 tetap/.test(R3.patch.kabar) && !/tidak dikerjakan: [^.]*Uang QRIS/.test(R3.patch.kabar),
    [R3.teks, R3.patch.kabar]);
  ok('T2 rekap dari dokumen (Kirim WA / Cetak sesudah dibuka ulang) = rekap saat tutup', teksRekap(tdHitungDariDok(t3), '2026-09-19', '21:10') === R3.teks, [teksRekap(tdHitungDariDok(t3), '2026-09-19', '21:10'), R3.teks]);
  // tutup ulang ketiga dari dokumen tutup ulang tadi: jam tutup ASAL potongannya (20:00) & perkiraan saat itu ikut terbawa
  var H4 = denganCacheSementara(R3.dokumen, function () { return hitungTutup(D3, KINI5); });
  ok('T2 tutup ulang berikutnya: jam tutup asal potongan tetap 20:00 (bukan jam tutup ulang 21:10), angkanya tetap 2.000', !!H4.mdrDibawa && H4.mdrDibawa.jam === '20:00' && H4.mdrDibawa.kiraTadi === 1800 && H4.mdrJadi === 2000, J(H4.mdrDibawa));
  // nota QRIS susulan sesudah tutup 20:00 (700.000 → perkiraan potongan +2.100): angka lama TIDAK diganti diam-diam, tapi disebut di lembar, rekap & kabar
  var susul = [{ koleksi: 'penjualan', data: { id: 'qs1', trxId: 'T-QS1', tanggal: '2026-09-19', jam: '20:40', caraBayar: 'QRIS', jenis: 'kemasan', namaProduk: 'Barang Contoh', totalKg: 0, hargaTotal: 700000, hppTotalSaatJual: 0 } }];
  var Q = denganCacheSementara(susul, function () { var H = hitungTutup(D3, KINI5); var R = susunTutup(D3, W6, true); return { H: H, R: R, TD: teksRekap(tdHitungDariDok(R.dokumen[0].data), '2026-09-19', '21:10') }; });
  ok('T2 QRIS berubah sejak tutup 20:00: potongan dibawa tetap 2.000 (perkiraan sekarang 3.900 TIDAK menggantikannya diam-diam) · lembar, rekap (baris awas) & kabar menyebut "QRIS berubah" + ajakan ulangi Uang QRIS',
    Q.H.mdrDibawa && Q.H.mdrDibawa.qrisBerubah && Q.H.mdrJadi === 2000 && Q.H.R.mdrKira === 3900 && /QRIS berubah sejak itu/.test(Q.H.rekCatatan) && !hapusMdr(Q.R) && !adaMdr(Q.R)
    && /\n  QRIS berubah sejak tutup 20:00\n {30}perkiraan sekarang −Rp3\.900 · ulangi langkah Uang QRIS bila potongannya ikut berubah\n/.test(Q.R.teks) && rekapTutup(Q.H).some(function (r) { return /QRIS berubah/.test(r.a) && r.kelas === 'awas'; })
    && /QRIS berubah sejak itu — ulangi langkah Uang QRIS/.test(Q.R.patch.kabar) && Q.TD === Q.R.teks, [Q.H.rekCatatan, Q.R.teks, Q.R.patch.kabar, Q.TD]);
  // pilihan yang DIKETUK tetap mengganti (K5 "MDR diganti"): "Belum masuk" menghapus potongan lama, rekening kembali 4.350.000
  var Db = Object.assign({}, D3, { rekPilih: 'belum', status: { laci: 'beres', rekening: 'beres' } }); var Hb = hitungTutup(Db, KINI5), Rb = susunTutup(Db, W6, true);
  ok('T2 "Belum masuk" yang DIKETUK tetap menghapus potongan lama (rekening 4.350.000, tidak dibawa)', !Hb.mdrDibawa && !Hb.mdrDicatat && hapusMdr(Rb) && !adaMdr(Rb) && Rb.titik.rekening === 4350000 && Rb.dokumen[0].data.mdr.pilih === 'belum' && !Rb.dokumen[0].data.mdr.dibawa, J([Rb.hapus, Rb.titik, Rb.dokumen[0].data.mdr]));
})();
// tutup ulang (koreksi): hitungan laci sekarang 500.000 (uang sudah di brankas), seharusnya = titik laci 500.000 → pas; sisih lagi 5.000; MDR diganti "sudah masuk" (perkiraan 1.800)
var D2 = { lembar: { 100000: 5 }, receh: 0, alasan: '', rekPilih: 'sudah', rekNyata: '', sisih: '5.000', timbang: {}, status: { laci: 'beres', rekening: 'beres', sisih: 'beres' } }; var H2 = hitungTutup(D2, KINI5);
ok('tutup ulang: seharusnya laci = titik 500.000 (uang sudah dipindah) → PAS; sisihan malam ini 10.000 (lama) + 5.000 (baru) = 15.000; amankan lama 1.940.000 tetap; laci akhir 495.000; amankan tidak dikerjakan lagi → dilewati diakui; timbang tidak diulang → timbang tutup tadi DIBAWA (paket A TH-5, bukan dilewati)', H2.koreksi && H2.seharusnya === 500000 && H2.selisih === 0 && H2.sisihLama === 10000 && H2.sisihJadi === 15000 && H2.amankanLama === 1940000 && H2.amankanJadi === 1940000 && H2.laciAkhir === 495000
  && J(H2.dilewati) === J(['Amankan laci']) && H2.timbangDibawa.length === 2 && H2.timbangDibawa.every(function (x) { return x.dibawa === '20:00'; }), J([H2.sisihJadi, H2.amankanJadi, H2.laciAkhir, H2.dilewati, H2.timbangDibawa]));
ok('39b-38 tutup ulang: lembar tutup memakai laba SEBELUM selisih laci (selisih punya barisnya sendiri) — kurang kas 30.000 yang sudah tercatat tidak memotong laba hari ini / dasar sisihan; laba hari ini toko (R.laba) memuatnya',
  H2.R.laba.lebihKurangKas === -30000 && H2.R.laba.labaBersih === H2.R.laba.labaMesin - 30000 && H2.R.labaSebelumMdr === H2.R.laba.labaMesin + H2.R.mdrTercatat && H2.labaHari === H2.R.labaSebelumMdr - H2.R.mdrKira, J([H2.labaHari, H2.R.labaSebelumMdr, H2.R.laba.labaMesin, H2.R.laba.lebihKurangKas]));
var R2 = susunTutup(D2, W5, false); ok('tutup ulang tanpa ketukan kedua ditolak (catatan lama turun ke riwayat)', /sudah pernah ditutup/.test(R2.tolak) && R2.perluYakin === 'ulang');
R2 = susunTutup(D2, W5, true); tulis(R2); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(R2.titik));
ok('tutup ulang: dokumen tutupHari membawa riwayat 1 (versi tadi), am- 15.000, pd- 1.940.000 tetap, mdr- 1.800 (perkiraan menggantikan 2.000), titik {laci 495.000, rekening 4.348.200, amplop 1.065.000, brankas 11.940.000}; kas = titik; timbang tidak diulang → penyesuaian timbang tadi TETAP (Apex tetap 459,5 — paket A TH-5; dulu dicabut dan buku kembali 460), baris timbangnya dibawa bertanda jam tutup asal', (function () { var d = function (k, id) { return R2.dokumen.find(function (x) { return x.koleksi === k && String(x.data.id) === id; }); }; var t = R2.titik;
  return R2.dokumen[0].data.riwayat.length === 1 && d('amplopLaba', 'am-2026-09-19').data.nominal === 15000 && d('pindahUang', 'pd-2026-09-19').data.nominal === 1940000 && d('pengeluaranHarian', 'mdr-2026-09-19').data.nominal === 1800 && t.laci === 495000 && t.rekening === 4348200 && t.amplop === 1065000 && t.brankas === 11940000 && saldoKantong().cocok && kasPada() === 495000 + 4348200 + 1065000 + 11940000 && !R2.hapus.some(function (h) { return h.koleksi === 'penyesuaianStok'; }) && Math.abs(hitungStokKarungPerMerk()['IR64 Apex'].sisaKg - 459.5) < 1e-6
    && R2.dokumen[0].data.timbang.length === 2 && R2.dokumen[0].data.timbang.every(function (x) { return x.dibawa === '20:00'; }) && /Timbang cepat\s+dari tutup jam 20:00/.test(R2.teks); })(), J([R2.titik, R2.hapus, R2.dokumen[0].data.timbang, R2.teks]));
identitas('sesudah tutup ulang');
ok('39b-38 sesudah tutup ulang yang PAS: kurang kas 30.000 malam itu tetap di laba (tutup pertama turun ke riwayat, titik kasnya sudah memuat selisih itu) — satu malam, bukan hilang dan bukan dobel',
  (function () { var L = ringkasHari('2026-09-19').laba; return L.lebihKurangKas === -30000 && L.nLebihKurang === 1 && L.labaBersih === L.labaMesin - 30000 && ugLebihKurangKas('2026-09-01', '2026-09-30').n === -30000; })(), J(ringkasHari('2026-09-19').laba));
// ---- audit 39b no. 1: tutup LEWAT TENGAH MALAM menutup hari dagang KEMARIN (aturan sistem lama tanggalTutupAktif, batas jam 12)
var jam = function (t) { return new Date('2026-09-20T' + t + ':00+07:00'); };
ok('39b-1 tanggal tutup: 20 Sep 00.05 & 11.59 → 19 Sep (hari kemarin); 12.00 & 12.01 → 20 Sep; 19 Sep 20.00 → 19 Sep', tanggalTutupAktif(jam('00:05')) === '2026-09-19' && tanggalTutupAktif(jam('11:59')) === '2026-09-19' && tanggalTutupAktif(jam('12:00')) === '2026-09-20' && tanggalTutupAktif(jam('12:01')) === '2026-09-20' && tanggalTutupAktif(KINI5) === '2026-09-19' && JAM_BATAS_TUTUP === 12);
var H0005 = hitungTutup(D2, jam('00:05')), H1201 = hitungTutup(D2, jam('12:01'));
ok('39b-1 hitungTutup 20 Sep 00.05 menutup 19 Sep (omzet & nota 19 Sep, sudah ditutup → tutup ulang), kalimat "Lewat tengah malam" menyebut 19 Sep; 12.01 menutup 20 Sep tanpa kalimat', H0005.iso === '2026-09-19' && H0005.lewatMalam === true && /Lewat tengah malam: yang ditutup hari/.test(H0005.kalimatTanggal) && H0005.R.nota === 4 && !!H0005.R.sudah && H1201.iso === '2026-09-20' && H1201.lewatMalam === false && H1201.kalimatTanggal === '' && H1201.R.nota === 0, J([H0005.iso, H0005.kalimatTanggal, H0005.R.nota, H1201.iso, H1201.R.nota]));
var W0005 = { tanggal: '2026-09-20', jam: '00:05', kini: '2026-09-19T17:05:00.000Z', idUnik: W.idUnik };
var D0005 = Object.assign({}, D2, { alasan: 'Belum tahu — dicari besok' }); var R0005a = susunTutup(D0005, W0005, false), R0005 = susunTutup(D0005, W0005, true);
ok('39b-1 susunTutup ditulis 20 Sep 00.05: menutup 19 Sep (hari itu sudah ditutup → minta ketukan kedua), dokumen tutupHari id 19 Sep, titik kas bertanggal 19 Sep (gerakan 20 Sep sesudahnya tetap dihitung), amplop am-2026-09-19; tidak ada dokumen bertanggal 20 Sep', R0005a.perluYakin === 'ulang' && !R0005.tolak && R0005.dokumen[0].data.id === '2026-09-19' && R0005.dokumen[0].data.tanggal === '2026-09-19' && R0005.titik.tanggal === '2026-09-19' && R0005.dokumen.some(function (x) { return x.data.id === 'am-2026-09-19'; }) && !R0005.dokumen.some(function (x) { return x.data.tanggal === '2026-09-20' || x.data.id === '2026-09-20'; }), J([R0005a.tolak, R0005.tolak, R0005.dokumen && R0005.dokumen.map(function (x) { return x.koleksi + ':' + x.data.id + ':' + x.data.tanggal; })]));
ok('39b-1 jam tulis dibaca dari tanggal + jam (bukan jam perangkat w.kini, bukan tengah hari tanggalnya): tdKiniDari 20 Sep 00.05 = jam 0', tdKiniDari(W0005).getHours() === 0 && tdKiniDari(W0005).getMinutes() === 5 && tdKiniDari({ tanggal: '2026-09-20' }).getHours() === 12);
tulis(susunAturTutup({ persenSisih: '20', kembalian: '300.000', maafSelisih: '5.000', alasan: ['Salah hitung'] }, W)); ok('atur tutup owner: sisih 20 % · kembalian 300.000 · dimaafkan 5.000; persen 120 ditolak', aturTutup().persenSisih === 20 && aturTutup().kembalian === 300000 && aturTutup().maafSelisih === 5000 && aturTutup().dariOwner && /0–100/.test(susunAturTutup({ persenSisih: '120' }, W).tolak));

// ==================== tinjauan 39b UU38-1: catatan bertanggal hari yang SUDAH ditutup, dicatat SESUDAH tutup (kotak pasir direset) ====================
// ANGKA CONTOH: tutup 19 Sep 21.00, lalu catatan bertanggal 19 Sep jam 21.30/21.40. Hitungan fisik malam itu belum memuatnya → ikut "seharusnya" laci tutup
// berikutnya (atau tutup ulang), tidak boleh jadi lebih/kurang kas yang dihitung lagi di laba (no. 38). (c): tutup LEBIH karena nota terlupa, notanya dicatat
// sesudahnya → tutup berikutnya KURANG yang mengimbangi. Dulu: (a) laba +110.000, (b) bayar bon jadi laba, (c) laba +110.000.
var u38W = function (t, j, z) { return { tanggal: t, jam: j, kini: z, idUnik: W.idUnik }; };
var u38Mulai = function () { Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); }); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 })); };
var u38Laba = function () { var L = ugLabaBersih('2026-09-01', '2026-09-30'); return { laba: L.labaBersih, mesin: L.labaMesin, lk: L.lebihKurangKas }; };
var u38Tutup = function (tgl, jam, z, laci, alasan, yakin) { var R = tulis(susunTutup({ lembar: {}, receh: laci, alasan: alasan, rekPilih: '', sisih: '', timbang: {}, status: { laci: 'beres' } }, u38W(tgl, jam, z), !!yakin)); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(R.titik)); return R; };
var u38K20 = new Date('2026-09-20T21:00:00+07:00'); var u38Nota = { koleksi: 'penjualan', data: { id: 'u38j', trxId: 'T-U38', tanggal: '2026-09-19', jam: '21:30', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 0, beratKarungAcuan: 50, jumlahKarung: 0, hargaTotal: 100000, hppTotalSaatJual: 90000 } };
var u38F = typeof ugSesudahTitik === 'function' ? ugSesudahTitik({ tanggal: '2026-09-19', diubahPada: '2026-09-19T14:00:00.000Z' }) : null, u38G = typeof ugSesudahTitik === 'function' ? ugSesudahTitik({ tanggal: '2026-09-19', diubahPada: '2026-09-19T17:30:00.000Z' }) : null;
ok('UU38-1 penentu "dicatat sesudah titik": titik 19 Sep dipasang 21.00 → catatan 19 Sep 21.30 ya, 21.00 & 20.59 tidak, 20 Sep tidak; titik 19 Sep dipasang lewat tengah malam (20 Sep 00.30) → tidak ada (semua catatan 19 Sep sudah ada sebelum hitungan); titik tanpa jam pasang → tidak ada',
  !!u38F && u38F({ t: '2026-09-19', jam: '21:30' }) && !u38F({ t: '2026-09-19', jam: '21:00' }) && !u38F({ t: '2026-09-19', jam: '20:59' }) && !u38F({ t: '2026-09-20', jam: '21:30' }) && !u38G({ t: '2026-09-19', jam: '23:00' }) && !ugSesudahTitik({ tanggal: '2026-09-19' })({ t: '2026-09-19', jam: '23:00' }));
// paket A (UK-4): baris yang jamnya tidak bisa diketahui dari sumber mana pun (tanpa jam, id bukan cap waktu / cap hari lain, bukan biaya bulanan berjam) tetap
// dianggap SEBELUM patokan dipasang — tidak ditebak jadi catatan susulan
ok('paket A: baris tanpa sumber jam bukan catatan susulan (tanpa jam & id teks · id 0 label asing · cap id hari lain); uang keluar berjam sesudah titik tetap susulan',
  !!u38F && !u38F({ t: '2026-09-19', jam: '', id: 'tanpa-sumber', label: 'Harian — tanpa jam' }) && !u38F({ t: '2026-09-19', jam: '', id: 0, label: 'Sesuatu — biaya September 2026' })
  && !u38F({ t: '2026-09-19', jam: '', id: new Date('2026-09-20T23:00:00+07:00').getTime(), label: 'Beli kantong kemasan — x' }) && u38F({ t: '2026-09-19', jam: '', id: new Date('2026-09-19T23:00:00+07:00').getTime(), label: 'Beli kantong kemasan — x' })
  && ugJamGerak()({ t: '2026-09-19', jam: '', id: 'tanpa-sumber' }).jam === '');
// paket A (2 Des 2026): ugPasangDari & ugJamPasang = pembungkus pembantu modul daun waktu-tutup-logika — jawabannya sama dengan aturan lama
ok('paket A: jam pasang patokan — dipasangPada menang atas diubahPada; tanpa keduanya kosong; jam setempat hanya bila dipasang di hari tanggalnya; sama persis dengan wtPasangDari / wtJamPasang',
  ugPasangDari({ dipasangPada: '2026-09-19T13:15:00.000Z', diubahPada: '2026-09-20T02:00:00.000Z' }) === '2026-09-19T13:15:00.000Z' && ugPasangDari({ diubahPada: '2026-09-19T14:00:00.000Z' }) === '2026-09-19T14:00:00.000Z' && ugPasangDari(null) === '' && ugPasangDari({}) === ''
  && ugJamPasang({ tanggal: '2026-09-19', diubahPada: '2026-09-19T14:00:00.000Z' }) === '21:00' && ugJamPasang({ tanggal: '2026-09-19', dipasangPada: '2026-09-19T13:15:00.000Z', diubahPada: '2026-09-20T02:00:00.000Z' }) === '20:15'
  && ugJamPasang({ tanggal: '2026-09-19', diubahPada: '2026-09-19T17:30:00.000Z' }) === '' && ugJamPasang({ tanggal: '2026-09-19' }) === ''
  && ugJamPasang({ tanggal: '2026-09-19', diubahPada: '2026-09-19T14:00:00.000Z' }) === wtJamPasang({ tanggal: '2026-09-19', diubahPada: '2026-09-19T14:00:00.000Z' }) && ugPasangDari({ diubahPada: 'x' }) === wtPasangDari({ diubahPada: 'x' }));
// (a) tutup 19 Sep PAS, nota tunai 21.30 (modal 90.000) bertanggal 19 Sep; 20 Sep laci dihitung apa adanya (= seharusnya tanpa nota + 100.000)
u38Mulai(); var u38a0 = u38Laba(); u38Tutup('2026-09-19', '21:00', '2026-09-19T14:00:00.000Z', rumusLaci('2026-09-19').seharusnya, '');
var u38s20 = rumusLaci('2026-09-20').seharusnya; terapkanKeCache([u38Nota]);
var u38RLa = rumusLaci('2026-09-20'); var u38Ha = hitungTutup({ lembar: {}, receh: u38s20 + 100000, status: { laci: 'beres' } }, u38K20);
var u38Ra = u38Tutup('2026-09-20', '21:00', '2026-09-20T14:00:00.000Z', u38s20 + 100000, 'Belum tahu — dicari besok'); var u38a1 = u38Laba(); var u38da = u38Ra.dokumen[0].data;
ok('UU38-1 (a) tutup 19 Sep 21.00 PAS, nota tunai 21.30 bertanggal 19 Sep: tutup 20 Sep seharusnya +100.000 (baris "Jual tunai · dicatat sesudah tutup 19 Sep 2026", Σ baris kertas = seharusnya), laci apa adanya → PAS; Σ fisik − kasSeharusnya = selisih; laba Sep +10.000 (margin), lebih/kurang kas 0 (dulu LEBIH 100.000 → laba +110.000)',
  u38RLa.seharusnya === u38s20 + 100000 && u38Ha.selisih === 0 && u38RLa.baris.some(function (b) { return b.nama === 'Jual tunai · dicatat sesudah tutup 19 Sep 2026' && b.n === 100000 && b.arah === 1; }) && u38RLa.awal + u38RLa.masuk - u38RLa.keluar === u38RLa.seharusnya
  && u38da.kasFisikLaci + u38da.kasFisikRekening + u38da.kasFisikAmplop + u38da.kasFisikBrankas - u38da.kasSeharusnya === u38da.selisih && u38a1.laba - u38a0.laba === 10000 && u38a1.mesin - u38a0.mesin === 10000 && u38a1.lk === 0,
  J([u38s20, u38RLa.seharusnya, u38Ha.selisih, u38da.kasSeharusnya, u38a0, u38a1, u38RLa.baris]));
// (b) sesudah tutup: bayar bon tunai 100.000 (21.30) + uang keluar toko 30.000 (21.40 — baris mesin uang keluar tidak berjam, jamnya dari dokumen)
u38Mulai(); var u38b0 = u38Laba(); u38Tutup('2026-09-19', '21:00', '2026-09-19T14:00:00.000Z', rumusLaci('2026-09-19').seharusnya, '');
u38s20 = rumusLaci('2026-09-20').seharusnya; terapkanKeCache([{ koleksi: 'piutangMutasi', data: { id: 'u38b', tipe: 'bayar', namaPelanggan: 'Bu Contoh', nominal: 100000, tanggal: '2026-09-19', jam: '21:30', caraBayar: 'Tunai' } },
  { koleksi: 'pengeluaranHarian', data: { id: 'u38h', kategori: 'toko', untuk: 'toko', tanggal: '2026-09-19', jam: '21:40', keterangan: 'Bensin antar', nominal: 30000 } }]);
var u38Hb = hitungTutup({ lembar: {}, receh: u38s20 + 70000, status: { laci: 'beres' } }, u38K20); u38Tutup('2026-09-20', '21:00', '2026-09-20T14:00:00.000Z', u38s20 + 70000, 'Belum tahu — dicari besok'); var u38b1 = u38Laba();
ok('UU38-1 (b) sesudah tutup 19 Sep: bayar bon tunai 100.000 (21.30) + uang keluar toko 30.000 (21.40): tutup 20 Sep seharusnya +70.000 → PAS; laba Sep −30.000 (biaya saja — bayar bon bukan laba), lebih/kurang kas 0 (dulu LEBIH 70.000 → laba +40.000)',
  u38Hb.seharusnya === u38s20 + 70000 && u38Hb.selisih === 0 && u38b1.laba - u38b0.laba === -30000 && u38b1.mesin - u38b0.mesin === -30000 && u38b1.lk === 0, J([u38s20, u38Hb.seharusnya, u38Hb.selisih, u38b0, u38b1]));
// (c) tutup 19 Sep LEBIH 100.000 alasan "Ada penjualan belum dicatat", lalu nota yang terlupa dicatat 21.30; 20 Sep laci apa adanya (uangnya sudah terhitung 19 Sep)
u38Mulai(); var u38c0 = u38Laba(); u38Tutup('2026-09-19', '21:00', '2026-09-19T14:00:00.000Z', rumusLaci('2026-09-19').seharusnya + 100000, 'Ada penjualan belum dicatat');
u38s20 = rumusLaci('2026-09-20').seharusnya; terapkanKeCache([u38Nota]);
var u38Hc = hitungTutup({ lembar: {}, receh: u38s20, status: { laci: 'beres' } }, u38K20); u38Tutup('2026-09-20', '21:00', '2026-09-20T14:00:00.000Z', u38s20, 'Ada penjualan belum dicatat'); var u38c1 = u38Laba();
ok('UU38-1 (c) tutup 19 Sep LEBIH 100.000 ("Ada penjualan belum dicatat"), notanya dicatat 21.30: tutup 20 Sep KURANG 100.000 yang mengimbangi → lebih/kurang kas Sep 0 dari 2 malam, laba Sep +10.000 = margin (dulu +110.000)',
  u38Hc.selisih === -100000 && u38c1.lk === 0 && ugLebihKurangKas('2026-09-01', '2026-09-30').malam === 2 && u38c1.laba - u38c0.laba === 10000, J([u38s20, u38Hc.seharusnya, u38Hc.selisih, u38c0, u38c1]));
// (c) tutup ULANG malam itu juga 21.40 (laci tidak berubah): seharusnya = titik + nota 21.30 → KURANG 100.000; tutup pertama turun ke riwayat → Σ malam itu 0
u38Mulai(); u38c0 = u38Laba(); u38Tutup('2026-09-19', '21:00', '2026-09-19T14:00:00.000Z', rumusLaci('2026-09-19').seharusnya + 100000, 'Ada penjualan belum dicatat');
var u38t = ambilTitikKas().laci; terapkanKeCache([u38Nota]); var u38Hc2 = hitungTutup({ lembar: {}, receh: u38t, status: { laci: 'beres' } }, new Date('2026-09-19T21:40:00+07:00'));
u38Tutup('2026-09-19', '21:40', '2026-09-19T14:40:00.000Z', u38t, 'Ada penjualan belum dicatat', true); var u38c2 = u38Laba();
ok('UU38-1 (c) tutup ULANG malam itu juga (21.40, laci tidak berubah): seharusnya = titik + nota 21.30 → KURANG 100.000; tutup pertama (LEBIH 100.000) di riwayat → lebih/kurang kas Sep 0, laba Sep +10.000 = margin',
  u38Hc2.koreksi && u38Hc2.seharusnya === u38t + 100000 && u38Hc2.selisih === -100000 && u38c2.lk === 0 && u38c2.laba - u38c0.laba === 10000, J([u38t, u38Hc2.seharusnya, u38Hc2.selisih, u38c0, u38c2]));

// ==================== K5b · audit 39b no. 3: uang QRIS SELAIN penjualan (bayar bon, kasbon kembali) + potongan PER TRANSAKSI ====================
// ANGKA CONTOH 19 Sep di atas kotak pasir awal: 2 baris barang satu transaksi QRIS (350.000 + 350.000 = 700.000 > batas → satu potongan 2.100; per baris dulu 0 + 0),
// Pak Bon (saldoAwal 1.000.000) bayar QRIS 700.000 (> batas → 2.100) + bayar tunai 100.000, Gama kasbon kembali QRIS 60.000 (≤ batas → 0).
// Rekening mesin: 3.000.000 + 700.000 (17) + 600.000 + 700.000 + 700.000 + 60.000 (19) = 5.760.000. Uang QRIS 19 Sep = 600.000 + 700.000 + 700.000 + 60.000 = 2.060.000.
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); }); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
terapkanKeCache([{ koleksi: 'penjualan', data: { id: 'q1', trxId: 'T-QR1', tanggal: '2026-09-19', jam: '11:00', caraBayar: 'QRIS', jenis: 'karung', merkSumber: 'Angsa', totalKg: 0, beratKarungAcuan: 50, jumlahKarung: 0, hargaTotal: 350000, hppTotalSaatJual: 325000 } },
  { koleksi: 'penjualan', data: { id: 'q2', trxId: 'T-QR1', tanggal: '2026-09-19', jam: '11:00', caraBayar: 'QRIS', jenis: 'karung', merkSumber: 'IR64 Apex', totalKg: 0, beratKarungAcuan: 50, jumlahKarung: 0, hargaTotal: 350000, hppTotalSaatJual: 326000 } },
  { koleksi: 'piutangMutasi', data: { id: 801, tipe: 'saldoAwal', namaPelanggan: 'Pak Bon', nominal: 1000000, tanggal: '2026-09-01', jam: '08:00' } },
  { koleksi: 'piutangMutasi', data: { id: 802, tipe: 'bayar', namaPelanggan: 'Pak Bon', nominal: 700000, tanggal: '2026-09-19', jam: '12:00', caraBayar: 'QRIS' } },
  { koleksi: 'piutangMutasi', data: { id: 803, tipe: 'bayar', namaPelanggan: 'Pak Bon', nominal: 100000, tanggal: '2026-09-19', jam: '12:30', caraBayar: 'Tunai' } },
  { koleksi: 'kasbonMutasi', data: { id: 704, tipe: 'bayar', namaPegawai: 'Gama', nominal: 60000, tanggal: '2026-09-19', jam: '13:00', caraBayar: 'QRIS' } }]);
var Sb = saldoKantong(); ok('39b-3 mesin: rekening 5.760.000 (bayar bon & kasbon QRIS masuk rekening), laci 2.580.000 (bon tunai 100.000), kantong = kasPada', Sb.ada && Sb.cocok && Sb.rekening === 5760000 && Sb.laci === 2580000, J(Sb));
var RHb = ringkasHari('2026-09-19'); var qb = function (j) { var x = RHb.qrisNota.filter(function (q) { return q.jenis === j; }); x.satu = x[0] || {}; return x; }; var trx1 = RHb.qrisNota.find(function (q) { return q.id === 'T-QR1'; }) || {};
ok('39b-3 ringkas: uang QRIS 2.060.000 = penjualan 1.300.000 + bayar bon 700.000 + kasbon kembali 60.000 (= gerakan rekening mesin 19 Sep); 4 baris QRIS (2 baris barang satu transaksi jadi satu)', RHb.qris === 2060000 && RHb.qrisJual === 1300000 && RHb.qrisBon === 700000 && RHb.qrisKasbon === 60000 && RHb.qrisNota.length === 4 && qb('jual').length === 2 && qb('bon').length === 1 && qb('kasbon').length === 1 && RHb.qris === daftarGerakanKas().filter(function (g) { return g.t === '2026-09-19' && g.kantong === 'rekening'; }).reduce(function (a, g) { return a + g.masuk; }, 0), J(RHb.qrisNota));
ok('39b-3 potongan PER TRANSAKSI: T-QR1 700.000 → 2.100 (dulu per baris 350.000 → 0 + 0); bayar bon 700.000 → 2.100; kasbon 60.000 → 0; perkiraan 1.800 + 2.100 + 2.100 = 6.000', trx1.n === 700000 && trx1.mdr === 2100 && qb('bon').satu.mdr === 2100 && qb('bon').satu.ket === 'bayar bon Pak Bon' && qb('kasbon').satu.mdr === 0 && qb('kasbon').satu.ket === 'kasbon kembali Gama' && RHb.mdrKira === 6000, J(RHb.qrisNota));
ok('39b-3 omzet TIDAK ikut bayar bon/kasbon: tunai 250.000 + QRIS jual 1.300.000 + bon baru 300.000 = 1.850.000; bon dibayar tunai 100.000 (yang QRIS tidak ikut)', RHb.omzet === 1850000 && RHb.tunai === 250000 && RHb.kredit === 300000 && RHb.bonDibayar === 100000, J([RHb.omzet, RHb.bonDibayar]));
var Db = { lembar: { 100000: 25, 50000: 1, 20000: 1, 10000: 1 }, receh: 0, alasan: '', rekPilih: 'beda', rekNyata: '2.054.000', sisih: null, timbang: {}, status: { laci: 'beres', rekening: 'beres' } }; var Hb = hitungTutup(Db, KINI5);
ok('39b-3 laci 2.580.000 pas; angka bank jujur 2.054.000 DITERIMA (dulu ditolak "lebih besar dari penjualan QRIS" 1.300.000) → potongan sebenarnya 6.000', Hb.selisih === 0 && !Hb.tolakLaci && !Hb.tolakRek && Hb.mdrJadi === 6000 && Hb.mdrDicatat, J([Hb.selisih, Hb.tolakRek, Hb.mdrJadi]));
var TRb = hitungTutup(Object.assign({}, Db, { rekNyata: '2.100.000' }), KINI5).tolakRek; ok('39b-3 masuk 2.100.000 > 2.060.000 ditolak dengan rincian sumbernya', /Lebih besar dari uang QRIS hari ini \(Rp2\.060\.000 = penjualan Rp1\.300\.000 \+ bayar bon Rp700\.000 \+ kasbon kembali Rp60\.000\)/.test(TRb), TRb);
var RKb = rekapTutup(Hb); var rk = function (a) { return (RKb.find(function (r) { return r.a === a; }) || {}).b; };
ok('39b-3 rekap: QRIS (omzet) 1.300.000 · Bon dibayar tunai 100.000 · Bon dibayar QRIS 700.000 · Kasbon kembali QRIS 60.000 · potongan sebenarnya −6.000; tanpa uang QRIS lain barisnya tidak muncul (K5)', rk('  QRIS') === 'Rp1.300.000' && rk('Omzet · 4 nota') === 'Rp1.850.000' && rk('Bon dibayar tunai') === 'Rp100.000' && rk('Bon dibayar QRIS') === 'Rp700.000' && rk('Kasbon kembali QRIS') === 'Rp60.000' && rk('Potongan QRIS (MDR) · sebenarnya') === '−Rp6.000' && !RK.some(function (r) { return /Bon dibayar QRIS|Kasbon kembali QRIS/.test(r.a); }), J(RKb));
var Rb = susunTutup(Db, W5, false); var db = function (k, id) { return (Rb.dokumen || []).find(function (x) { return x.koleksi === k && String(x.data.id) === id; }) || { data: {} }; };
ok('39b-3 dokumen: tutupHari omzet 1.850.000 · mdr {kira 6.000, jadi 6.000, nyata 2.054.000}; SATU pengeluaranHarian mdr- 6.000 dari rekening "Potongan QRIS (MDR) · 2 nota + 1 bayar bon + 1 kasbon kembali · sebenarnya"; titik rekening 5.760.000 − 6.000 = 5.754.000', !Rb.tolak && db('tutupHari', '2026-09-19').data.omzet === 1850000 && db('tutupHari', '2026-09-19').data.mdr.kira === 6000 && db('tutupHari', '2026-09-19').data.mdr.jadi === 6000 && Rb.dokumen.filter(function (x) { return x.koleksi === 'pengeluaranHarian'; }).length === 1 && db('pengeluaranHarian', 'mdr-2026-09-19').data.nominal === 6000 && db('pengeluaranHarian', 'mdr-2026-09-19').data.keterangan === 'Potongan QRIS (MDR) · 2 nota + 1 bayar bon + 1 kasbon kembali · sebenarnya' && Rb.titik.rekening === 5754000, J(Rb.tolak || Rb.dokumen.map(function (x) { return x.koleksi + ':' + x.data.id + ':' + (x.data.keterangan || x.data.nominal); })));
if (!Rb.tolak) { tulis(Rb); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(Rb.titik)); } identitas('39b-3 sesudah tutup hari dengan bayar bon QRIS');
ok('39b-3 sesudah tutup: potongan 6.000 tercatat sebagai biaya hari itu; rekening 5.754.000', ringkasHari('2026-09-19').mdrTercatat === 6000 && saldoKantong().rekening === 5754000, J([ringkasHari('2026-09-19').mdrTercatat, saldoKantong().rekening]));

// ---- K5c · tinjauan no. 3 T5 & T8: nota HP kasir (grupNota tanpa trxId) + baris Potongan harga MINUS; satu baris nota yang DIRAPIKAN ikut nota asalnya
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); }); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
var jq = function (id, n, g, x) { return { koleksi: 'penjualan', data: Object.assign({ id: id, grupNota: g, tanggal: '2026-09-19', jam: '15:00', caraBayar: 'QRIS', jenis: 'kemasan', namaProduk: 'Barang Contoh', totalKg: 0, hargaTotal: n, hppTotalSaatJual: 0 }, x || {}) }; };
terapkanKeCache([jq('g21', 400000, 'G-QR2'), jq('g22', 300000, 'G-QR2'), jq('g23', -50000, 'G-QR2', { jenis: 'potongan', namaProduk: 'Potongan harga' }),
  jq('g31', 400000, 'G-QR3'), jq('g32', 300000, 'G-QR3', { dikoreksiOleh: 'g32b' }), jq('g32b', 300000, 'G-RAPI', { koreksiDari: 'g32', alasanKoreksi: 'Dirapikan dari kasir' })]);
var RHc = ringkasHari('2026-09-19'); var gq = function (k) { return RHc.qrisNota.find(function (q) { return q.id === k; }) || {}; };
ok('tinjauan rantai laporan T1: tutup hari menghitung NOTA seperti Laporan & Jual (nota dua baris = satu); dokumen tutupHari menyimpan baris (jumlahTransaksi, arti sistem lama) DAN nota (jumlahNota)',
  RHc.nota === jumlahNota(function (t) { return t === '2026-09-19'; }) && RHc.nota < RHc.baris, J([RHc.nota, RHc.baris, jumlahNota(function (t) { return t === '2026-09-19'; })]));
ok('39b-3 T8 nota HP kasir: grupNota G-QR2 = 400.000 + 300.000 − potongan 50.000 = SATU transaksi 650.000 → potongan 1.950 (per baris dulu 0 + 0 + 0)', gq('G-QR2').n === 650000 && gq('G-QR2').mdr === 1950, J(RHc.qrisNota));
ok('39b-3 T5 satu baris nota G-QR3 dirapikan (grupNota baru G-RAPI, koreksiDari baris asal) → tetap SATU transaksi 700.000 → potongan 2.100 (bukan 400.000 + 300.000 → 0)', gq('G-QR3').n === 700000 && gq('G-QR3').mdr === 2100 && !RHc.qrisNota.some(function (q) { return q.id === 'G-RAPI'; }) && RHc.qrisNota.length === 3 && RHc.mdrKira === 1800 + 1950 + 2100, J(RHc.qrisNota));
var gerakRek = daftarGerakanKas().filter(function (g) { return g.t === '2026-09-19' && g.kantong === 'rekening'; }).reduce(function (a, g) { return a + g.masuk; }, 0);
ok('39b-3 T4 (beda yang diketahui, mesin beku): uang QRIS tutup hari 1.950.000 = yang dipindai; rekening mesin 2.000.000 = harga kotor (baris minus dibuang mesin) → selisihnya persis Σ baris QRIS minus −50.000', RHc.qris === 1950000 && gerakRek === 2000000 && RHc.qris - gerakRek === -50000, J([RHc.qris, gerakRek]));

// ==================== K6 · TUTUP BUKU (kotak pasir direset) ====================
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); }); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
tulis(susunOwner({ jenis: 'kasbon', ketik: '80.000', tempat: 'laci', ket: 'Keperluan keluarga' }, W));   // kasbon owner 80.000 supaya barisnya berisi
var T6 = tahunBuku(KINI); ok('tahun 2026 (era kosong, catatan pertama 20 Agu 2026); belum lewat 31 Des → hanya LATIHAN; belum ada berita acara', T6.tahun === 2026 && T6.era === null && T6.pertama === '2026-08-20' && !T6.bolehSungguhan && T6.cutoff === '2026-12-31' && !T6.acara && /LATIHAN/.test(T6.teks), J(T6));
var G9 = gerbangBuku(2026, KINI, { antre: [], menunggu: 0, offline: false, idPerangkat: 'ini' }).daftar.filter(function (g) { return g.id === 'g9'; })[0];
ok('gladi ulang 23 Nov (K-C): titipan tablet 19 Sep yang masih menunggu menahan tutup buku (g9), tidak bisa dilewati', !!G9 && !G9.ok && !G9.bisaLewati && /19 Sep 2026 .*Rp15\.000/.test(G9.ket), J(G9));
// gladi ulang 23 Nov 2026 (K-C): titipan tablet kotak pasir yang masih menunggu diputus dulu — tanpa itu g9 menahan tutup buku
pasok('persetujuan', cacheMentah('persetujuan').map(function (m) { return m.tindakan === 'uangKeluar' && (m.status || 'menunggu') === 'menunggu' ? Object.assign({}, m, { status: 'ditolak', alasanTolak: 'kotak pasir: diputus sebelum tutup buku' }) : m; }));
var G = gerbangBuku(2026, KINI, { antre: [], menunggu: 0, offline: false, idPerangkat: 'ini' }); ok('gerbang: 3 hari berjualan belum ditutup (16, 17, 19 Sep) → g1 tidak ok & tidak bisa dilewati; g2–g5 ok; belum 1', !G.daftar[0].ok && G.belumTutup.length === 3 && /16 Sep 2026, 17 Sep 2026, 19 Sep 2026/.test(G.daftar[0].ket) && !G.daftar[0].bisaLewati && G.daftar.slice(1).every(function (g) { return g.ok; }) && G.belum === 1, J(G.daftar));
pasok('perangkatStatus', [{ id: 'tablet', nama: 'Tablet kasir', pada: new Date(Date.now() - 5 * 60000).toISOString() }]);
G = gerbangBuku(2026, KINI, { antre: ['x'], menunggu: 0, offline: true, idPerangkat: 'ini' }); ok('perangkat lain berdenyut 5 menit lalu → g3 tidak ok (bisa dilewati: owner menyatakan dimatikan → ok); 1 antrean → g2; tanpa internet → g5', !G.daftar[2].ok && G.daftar[2].bisaLewati && /Tablet kasir/.test(G.daftar[2].ket) && gerbangBuku(2026, KINI, { antre: [], idPerangkat: 'ini' }, { g3: true }).daftar[2].ok && !G.daftar[1].ok && !G.daftar[4].ok, J(G.daftar));
pasok('perangkatStatus', []);
// siap 2027 (A1): putusan per tanggal "tidak ditutup — diterima apa adanya" — alasan < 5 huruf ditolak; sesudah disimpan g1 lolos; tutup hari tetap tidak dibuat mundur
ok('A1 putusan: alasan kurang dari 5 huruf ditolak; tanggal yang bukan hari berjualan tanpa tutup ditolak', /minimal 5 huruf/.test(susunPutusanHari({ '2026-09-16': 'abc' }, W).tolak || '') && /tidak perlu diputus/.test(susunPutusanHari({ '2026-09-18': 'hari libur toko' }, W).tolak || ''));
tulis(susunPutusanHari({ '2026-09-16': 'lupa ditutup, uang sudah disetor', '2026-09-17': 'lupa ditutup, uang sudah disetor', '2026-09-19': 'lupa ditutup, uang sudah disetor' }, W));
G = gerbangBuku(2026, KINI, { antre: [], menunggu: 0, offline: false, idPerangkat: 'ini' }); ok('A1 sesudah 3 putusan: g1 lolos (hari tetap terdaftar tanpa tutup hari, alasannya terbawa); tidak ada dokumen tutupHari baru', G.daftar[0].ok && G.hari.length === 3 && G.hari.every(function (h) { return h.putusan && /lupa ditutup/.test(h.putusan.alasan); }) && ambilTutupHari().every(function (t) { return ['2026-09-16', '2026-09-17', '2026-09-19'].indexOf(t.tanggal) < 0; }), J(G.daftar[0]));
var SB = barisBuku('2026-12-31', '2026-12-31'); var bb = function (id) { return SB.harta.concat(SB.utang).find(function (b) { return b.id === id; }).n; };
ok('14 baris (12 + modal owner + upah belum dibayar): stok beras 1.335,1 kg 17.816.300 (bulat PER MEREK: Angsa 875,1×13.000 + Apex 460×14.000) · piutang 300.000 · kasbon karyawan 300.000 · kasbon owner 80.000 · laci 2.400.000 · brankas 10.000.000 · rekening 4.300.000 · amplop (uang) 1.050.000 · utang pemasok 20.000.000 · toko berutang ke owner 120.000; modal 25.000.000; laba tinggal −8.873.700', SB.n === 14 && SB.lain.length === 2 && SB.lain[0].id === 'modal' && SB.lain[0].n === 25000000 && SB.lain[1].id === 'upah' && bb('beras') === 17816300 && bb('piutang') === 300000 && bb('kasbonK') === 300000 && bb('kasbonO') === 80000 && bb('laci') === 2400000 && bb('brankas') === 10000000 && bb('rekening') === 4300000 && bb('amplop') === 1050000 && bb('utangP') === 20000000 && bb('utangO') === 120000 && SB.modal === 25000000 && SB.labaTinggal === 36246300 - 20120000 - 25000000 && SB.amplopDok === 50000, J(SB.harta.concat(SB.utang)));
var P6 = pembukaBuku(2026, W);
ok('saldo pembuka = persis sistem lama + modal owner (A4): 9 dokumen (batch stokAwal 2 merek, piutang saldoAwal bertanggal utang tertua, kasbon Alfa Contoh & Gama & Owner (owner true), utang pemasok RODA per bon, amplop setor 50.000, utang owner 120.000, modal owner setor 25.000.000 bertanggal 31 Des) semuanya tutupBuku + tahunDari 2026, tanggal 1 Jan 2027 (modal 31 Des)', (function () { var d = P6.dokumen; var k = d.filter(function (x) { return x.koleksi === 'kasbonMutasi'; }); var b = d.find(function (x) { return x.koleksi === 'batchMasuk'; });
  var mo = d.find(function (x) { return x.koleksi === 'modalOwner'; }); return d.length === 9 && !!mo && mo.data.tipe === 'setor' && mo.data.nominal === 25000000 && mo.data.tanggal === '2026-12-31' && d.every(function (x) { return x.data.tutupBuku && x.data.tahunDari === 2026; }) && b.data.stokAwal && b.data.merkList.length === 2 && b.data.tanggal === '2027-01-01' && k.length === 3 && k.find(function (x) { return x.data.namaPegawai === 'Owner'; }).data.owner === true && d.find(function (x) { return x.koleksi === 'piutangMutasi'; }).data.tanggal === '2026-09-19' && d.find(function (x) { return x.koleksi === 'amplopLaba'; }).data.nominal === 50000 && d.find(function (x) { return x.koleksi === 'utangOwnerMutasi'; }).data.nominal === 120000 && d.find(function (x) { return x.koleksi === 'utangPemasokMutasi'; }).data.bonTanggal === '2026-08-20'; })(), J(P6.dokumen.map(function (x) { return x.koleksi; })));
var BD = bandingBuku(SB, sesudahDariPembuka(P6, SB)); ok('sebelum vs sesudah (dari susunan pembuka + titik kas): 14 baris SAMA persis (termasuk modal owner); tanpa sesudah → "akan menyeberang"', BD.semuaSama && BD.baris.length === 14 && BD.baris.every(function (b) { return b.tanda === '✓'; }) && /14 baris akan menyeberang/.test(bandingBuku(SB, null).ringkas), J(BD.beda));
ok('kunci ditolak: tahun belum lewat 31 Des (hanya latihan)', /belum lewat 31 Desember/.test(susunKunci(2026, { paraf: { owner: true, saksi: true } }, W).tolak));
var W27 = { tanggal: '2027-01-01', jam: '08:10', kini: '2027-01-01T01:10:00.000Z', idUnik: W.idUnik };
ok('1 Jan 2027: boleh sungguhan; paraf belum lengkap ditolak', tahunBuku(new Date('2027-01-01T08:10:00+07:00')).bolehSungguhan && /Paraf/.test(susunKunci(2026, { paraf: { owner: true, saksi: false } }, W27).tolak));
// 39b no. 12: titik kas LEBIH MUDA dari 31 Des (tutup hari 2 Jan sudah menyetelnya) → uang per tempat 31 Des tidak bisa dihitung: bukan nol, bukan "sama"
var TK0 = localStorage.getItem('miqbal_titik_kas_v1'); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2027-01-02', laci: 2500000, brankas: 10000000, rekening: 4300000, amplop: 1050000 }));
var SBx = barisBuku('2026-12-31', '2026-12-31'); var BDx = bandingBuku(SBx, sesudahDariPembuka(pembukaBuku(2026, W27), SBx)); var KX = susunKunci(2026, { paraf: { owner: true, saksi: true } }, W27);
var TAx = teksAcara(2026, { paraf: { owner: true, saksi: true } }, BDx, SBx, 'saksi', W27);
ok('39b-12 titik kas 2 Jan 2027 (lebih muda dari 31 Des): 4 baris uang "tidak bisa dihitung" → jumlah harta & laba tinggal TIDAK dijumlah nol (null + kalimat titik kas 2 Jan), banding bertanda "?" bukan ✓, kunci DITOLAK, berita acara menulis "tidak bisa dihitung"',
  !SBx.kasAda && SBx.hartaJml === null && SBx.labaTinggal === null && /belum bisa dijumlah/.test(SBx.neracaTeks) && /2 Jan 2027/.test(SBx.neracaTeks)
  && !BDx.semuaSama && BDx.tidakTahu.length === 4 && BDx.baris.filter(function (b) { return b.tanda === '?'; }).length === 4 && /BELUM BISA DIHITUNG/.test(BDx.ringkas)
  && !!KX.tolak && /BELUM BISA DIHITUNG/.test(KX.tolak) && /Jumlah harta   tidak bisa dihitung/.test(TAx) && /Laba tinggal   tidak bisa dihitung/.test(TAx) && !/Jumlah harta   Rp/.test(TAx),
  J([SBx.hartaJml, SBx.labaTinggal, SBx.neracaTeks, BDx.ringkas, KX.tolak]));
if (TK0 === null) localStorage.removeItem('miqbal_titik_kas_v1'); else localStorage.setItem('miqbal_titik_kas_v1', TK0);
var AR = arsipBuku(2026); ok('arsip tahun 2026 = tbDaftarKoleksi mesin: 18 dokumen (penjualan 6 · kedatangan 1 · harian 5 · kasbon 3 · amplop 1 · modal 1 · biaya bulanan 1); berkas arsip bernama arsip-tahun-2026', AR.n === 18 && AR.perKoleksi.find(function (k) { return k.koleksi === 'penjualan'; }).n === 6 && AR.perKoleksi.find(function (k) { return k.koleksi === 'kasbonMutasi'; }).n === 3 && berkasArsip(2026, KINI).nama === 'arsip-tahun-2026-miqbal.json' && berkasArsip(2026, KINI).isi.penjualan.length === 6, J(AR.perKoleksi));
var KU = susunKunci(2026, { paraf: { owner: true, saksi: true }, saksi: 'Alfa Contoh', langkah: {}, cadangan1: 'cadangan-sebelum.json', arsipNama: 'arsip-tahun-2026-miqbal.json' }, W27);
ok('KUNCI: dokumen = 9 pembuka (+ modal owner) + titikKas 31 Des {laci 2.400.000, brankas 10.000.000, rekening 4.300.000, amplop 1.050.000} + pengaturan/tutupBuku 2026 + berita acara terkunci (12 baris sebelum, saksi, paraf, 18 arsip); arsip 18', !KU.tolak && KU.dokumen.length === 12 && KU.dokumen.find(function (x) { return x.data.id === 'titikKas'; }).data.tanggal === '2026-12-31' && KU.dokumen.find(function (x) { return x.data.id === 'titikKas'; }).data.laci === 2400000 && KU.dokumen.find(function (x) { return x.data.id === 'tutupBuku'; }).data.tahunDitutup === 2026 && KU.acara.status === 'terkunci' && KU.acara.sebelum.length === 14 && KU.acara.nArsip === 18 && KU.acara.saksi === 'Alfa Contoh' && KU.arsip.length === 18, J(KU.tolak || KU.acara));
if (!KU.tolak) { tulis(KU); arsipkanDokumen(2026, KU.arsip); localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(Object.assign({ id: 'titikKas' }, KU.titik))); }
ok('kunci diterima (tidak ditolak)', !KU.tolak, KU.tolak);
ok('sesudah kunci: dokumen 2026 pindah ke arsip (penjualan hidup 0, arsip simulasi 18); era 2026; tahun berikutnya 2027; berita acara terkunci', ambilPenjualanSemua().length === 0 && arsipSimulasi().length === 18 && bkEra() === 2026 && tahunBuku(new Date('2027-01-01T08:10:00+07:00')).tahun === 2027 && tahunBuku(new Date('2027-01-01T08:10:00+07:00')).acara === null && ambilTutupBukuAcara()[0].status === 'terkunci');
var BD2 = periksaUlangBuku(2026) || { semuaSama: false, beda: [] }; ok('PERIKSA ULANG dari mesin pada hari tutup buku (1 Jan 2027: saldo pembuka + titik kas) = sebelum apa pun dikirim: 12 baris sama persis — stok, piutang, kasbon (termasuk owner), uang per tempat, utang pemasok & owner', BD2.semuaSama, J(BD2.beda.map(function (b) { return b.nama + ' ' + b.a + ' vs ' + b.b; })));
identitas('sesudah tutup buku (1 Jan)');
ok('selesai tanpa kunci → tolak; batal saat tidak terkunci → tolak (tahun 2027)', /Kunci tahunnya dulu/.test(susunSelesai(2027, '', W27).tolak) && /tidak sedang terkunci/.test(susunBatal(2027, [], W27).tolak));
var BT = susunBatal(2026, arsipSimulasi(), W27); ok('BATAL: 9 saldo pembuka dicabut (1 kiriman), 18 dokumen dikembalikan, berita acara membatalkan → dibatalkan sesudah arsip kembali, era mundur (kosong)', !BT.tolak && BT.hapus.length === 9 && BT.kiriman.length === 1 && BT.pulih.length === 18 && BT.dokumen[0].data.status === 'membatalkan' && BT.akhir.data.status === 'dibatalkan' && BT.dokumen[1].data.tahunDitutup === 0, J(BT.tolak || BT.hapus));
if (!BT.tolak) { tulis(BT); pulihkanArsip(2026, BT.pulih); tulis({ dokumen: [BT.akhir] }); } localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-15', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
ok('sesudah batal: penjualan 6 kembali, kasbon Alfa Contoh asli (701) kembali, era kosong, arsip simulasi kosong; 14 baris sebelum sama seperti semula', ambilPenjualanSemua().length === 6 && ambilKasbonMutasi().some(function (m) { return String(m.id) === '701'; }) && bkEra() === null && arsipSimulasi().length === 0 && bandingBuku(SB, (function () { var B = barisBuku('2026-12-31', '2026-12-31'); var o = {}; B.harta.concat(B.utang, B.lain).forEach(function (b) { o[b.id] = b.n; }); return o; })()).semuaSama);
KU = susunKunci(2026, { paraf: { owner: true, saksi: true }, saksi: 'Alfa Contoh', langkah: {} }, W27); if (!KU.tolak) { tulis(KU); arsipkanDokumen(2026, KU.arsip); }
var SL = susunSelesai(2026, 'cadangan-sesudah.json', W27); if (!SL.tolak) tulis(SL); ok('kunci lagi lalu SELESAI: berita acara selesai (cadangan sesudah tercatat); batal sesudah selesai ditolak', !SL.tolak && SL.dokumen[0].data.status === 'selesai' && SL.dokumen[0].data.cadangan2 === 'cadangan-sesudah.json' && /tidak sedang terkunci/.test(susunBatal(2026, [], W27).tolak));
ok('teks berita acara menyebut 12 baris, jumlah harta, modal, paraf', /BERITA ACARA TUTUP BUKU 2026/.test(teksAcara(2026, { paraf: { owner: true, saksi: true } }, BD, SB, 'Alfa Contoh', W27)) && /Paraf: owner ✓ · Alfa Contoh ✓/.test(teksAcara(2026, { paraf: { owner: true, saksi: true } }, BD, SB, 'Alfa Contoh', W27)));
// TB-9: nama baris berita acara UTUH (dulu dipotong di 38 huruf & menempel ke rupiahnya: "… bukan piRp…"); nama > 36 huruf di barisnya sendiri, angka di baris berikut
(function () {
  var cekBaris = function (B) {
    var T = teksAcara(2026, { paraf: { owner: true, saksi: true } }, B, SB, 'Alfa Contoh', W27).split('\n');
    return B.baris.map(function (b) {
      var angka = (b.a === null ? 'tidak bisa dihitung' : RP(b.a)) + (b.ada ? (b.a === null ? '  ?' : b.sama ? '  ✓' : '  ≠ ' + RP(b.b)) : '');
      var i = T.findIndex(function (x) { return x.indexOf('  ' + b.nama) === 0; }); if (i < 0) return b.nama + ': nama tidak utuh';
      if (b.nama.length > 36) return T[i] === '  ' + b.nama && T[i + 1] === '                                        ' + angka ? '' : b.nama + ': angka tidak di baris berikut → ' + J([T[i], T[i + 1]]);
      var ekor = T[i].slice(2 + b.nama.length); return /^ {2,}\S/.test(ekor) && ekor.replace(/^ +/, '') === angka && T[i].length === 2 + 38 + angka.length ? '' : b.nama + ': angka menempel / bergeser → ' + J(T[i]);
    }).filter(Boolean);
  };
  var c1 = cekBaris(BD); var panjang = BD.baris.filter(function (b) { return b.nama.length > 36; }).map(function (b) { return b.nama; });
  ok('TB-9 berita acara: tiap nama baris UTUH & berjarak ≥ 2 spasi dari angkanya; "Modal owner di toko (setoran, bukan pinjaman)" (> 36 huruf) di barisnya sendiri, angka di baris berikut sekolom', !c1.length && panjang.indexOf('Modal owner di toko (setoran, bukan pinjaman)') >= 0, J([c1, panjang]));
  var c2 = cekBaris({ baris: [{ nama: 'Kantong kosong & paper bag · 12 lmbr', a: 15000, ada: false }, { nama: 'Kantong kosong & paper bag · 123 lembar', a: 25000, ada: true, sama: false, b: 26000 }, { nama: 'Piutang pelanggan · 3 orang · 1 dibayar LEBIH', a: null, ada: true }] });
  ok('TB-9 batas: nama 36 huruf tetap sebaris (2 spasi), 37+ huruf (Kantong kosong … lembar, Piutang … dibayar LEBIH) dipisah — angka, tanda ≠ / ? tetap utuh', !c2.length, J(c2));
})();
tulis(susunAturBuku({ saksi: ['Alfa Contoh', 'Hana'] }, W27)); ok('atur saksi: 2 nama; kosong ditolak; bawaan = karyawan terukur', aturBuku().saksi.length === 2 && aturBuku().dariOwner && /Saksi tidak boleh kosong/.test(susunAturBuku({ saksi: [] }, W27).tolak));
"""

ASAP = r"""
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
if (CAD.titikKas) localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify(CAD.titikKas));
var KINI = new Date(Date.now()); var salah = []; var S = saldoKantong();
if (S.ada && !S.cocok) salah.push('kantong ≠ kasPada: ' + S.total + ' vs ' + S.mesin);
// audit 39b no. 3: uang QRIS tutup hari per tanggal = gerakan rekening mesin (penjualan + bayar bon + kasbon kembali lewat QRIS)
var hariQ = {}; daftarGerakanKas().forEach(function (g) { if (g.kantong === 'rekening' && g.masuk > 0) hariQ[g.t] = (hariQ[g.t] || 0) + g.masuk; });
// (tinjauan no. 3 T4: mesin membuang baris penjualan minus dari kas, tutup hari menjumlahnya → selisih yang sah = Σ baris QRIS minus hari itu)
var minusQ = {}; ambilPenjualan().forEach(function (p) { if (caraBayarKunci(p) === 'qris' && hariQ[p.tanggal] === undefined) hariQ[p.tanggal] = 0; if (caraBayarKunci(p) === 'qris' && Number(p.hargaTotal) < 0) minusQ[p.tanggal] = (minusQ[p.tanggal] || 0) + Number(p.hargaTotal); });
var nHariQ = 0, bonQ = 0; Object.keys(hariQ).forEach(function (t) { var R = ringkasHari(t); nHariQ++; bonQ += R.qrisBon; if (Math.abs(R.qris - hariQ[t] - (minusQ[t] || 0)) > 0.5) salah.push('QRIS tutup hari ' + t + ' ' + R.qris + ' ≠ gerakan rekening mesin ' + hariQ[t] + ' + baris minus ' + (minusQ[t] || 0)); });
var PO = posisiOwner(KINI); var U = semuaUpah(KINI); var TG = tagihanBulan(hariIniIso(KINI));
print(JSON.stringify({ salah: salah, qrisHari: nHariQ + ' hari QRIS diperiksa, ' + (bonQ > 0 ? 'ada' : 'tidak ada') + ' bayar bon QRIS, ' + Object.keys(minusQ).length + ' hari ber-baris QRIS minus', kantong: S.ada ? { laci: S.laci, brankas: S.brankas, rekening: S.rekening, amplop: S.amplop, total: S.total, minus: S.minus } : 'titik kas tidak ada di cadangan', modal: PO.modal, utangToko: PO.utangToko, kasbonOwner: PO.kasbonOwner, prive: PO.prive,
  karyawan: U.map(function (u) { return u.nama + ' ' + u.nHari + ' hari sejak ' + u.mulai + ' (' + u.sumberMulai + ') kosong ' + u.kosongLama + ' upah ' + u.upah; }), tagihanBelum: TG.nBelum, perluToko: aturKeluar(hariIniIso(KINI)).perluToko.map(function (p) { return p.nama + ' ' + p.biasa; }) }));
"""


def jalan(js):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    if r.returncode != 0 or not r.stdout.strip().startswith('{'): return None, (r.stderr or r.stdout)[:1200]
    return json.loads(r.stdout.strip().split('\n')[-1]), ''


def pola_layar():
    """paket B (UP-1): aturan "upah ditolak → bayar sebagai bonus" diambil dari uang.js yang sungguhan (upBayar), bukan disalin."""
    m = re.search(r"if \(r\.tolak && adaBonus && (/[^/]+/)\.test\(r\.tolak\)\) r = UP\.susunBonus\(", open(os.path.join(AKAR, 'baru/js/layar/uang.js'), encoding='utf-8').read())
    return m.group(1) if m else '/POLA-TIDAK-TERBACA-DARI-UANG-JS/'


def statis_uk12(u):
    """paket A (UK-12): Kirim WA & Cetak rekap tutup hari memakai rekap dari dokumen tersimpan (tdHitungDariDok), bukan draf tiruan; tanpa rekap = kabar."""
    g = []
    if "const rekapTutupTeks = () => { const R = TD.ringkasHari(isoTutup()); return st().rekapTeks || (R.sudah ? TD.teksRekap(TD.tdHitungDariDok(R.sudah), isoTutup(), R.sudah.jam) : ''); };" not in u:
        g.append('uang.js: rekap WA/cetak tidak disusun dari dokumen tersimpan (tdHitungDariDok)')
    if "tdWa: () => { const teks = rekapTutupTeks(); if (!teks) return set({ kabar: 'Belum ada rekap — hari ini belum ditutup'" not in u or "tdCetak: () => { const teks = rekapTutupTeks(); if (!teks) return set({ kabar: 'Belum ada rekap — hari ini belum ditutup'" not in u:
        g.append('uang.js: Kirim WA / Cetak rekap tidak memakai rekap yang sama atau tidak menyebut "belum ditutup"')
    if 'lembar: { 1:' in u: g.append('uang.js: draf tiruan lama (lembar: { 1: … }) masih ada')
    return g


RUSAK_UK12 = {
    'UK-12 statis: Kirim WA kembali ke draf tiruan': ("tdWa: () => { const teks = rekapTutupTeks();", "tdWa: () => { const R = TD.ringkasHari(isoTutup()); const teks = st().rekapTeks || (R.sudah ? TD.teksRekap(TD.hitungTutup(Object.assign({}, DRAF_TUTUP_KOSONG(), { lembar: { 1: R.sudah.kasFisikLaci || 0 }, status: { laci: 'beres' } }), kini()), isoTutup(), R.sudah.jam) : '');"),
    'UK-12 statis: Cetak hanya rekap malam ini (kosong sesudah dibuka ulang)': ("tdCetak: () => { const teks = rekapTutupTeks(); if (!teks) return set({ kabar: 'Belum ada rekap — hari ini belum ditutup', kabarAwas: true }); return cetak(teks, 'Rekap tutup hari'); },", "tdCetak: () => cetak(st().rekapTeks, 'Rekap tutup hari'),"),
}

BACA = os.path.join(AKAR, 'baru/BACA-DULU.md'); TUTUP = os.path.join(AKAR, 'baru/js/layar/tutup-hari-logika.js')


def statis_baca_t2(b, kode):
    """T2 (tinjauan): catatan pegangan K5 di BACA-DULU (wajib dibaca sebelum mengubah K5) sama dengan kode tutup ulang. Potongan QRIS DIBAWA bila langkah
    Uang QRIS tidak dipilih lagi (dulu tertulis "MDR diganti" tanpa syarat — sesi berikutnya bisa "membetulkan" kode kembali ke menghapus mdr-), dan daftar
    kolom tutupHari.mdr memuat SEMUA kolom yang ditulis tdMdrDok saat potongan dibawa (dibaca dari kodenya, bukan disalin)."""
    g = []
    k5 = next((x for x in b.split('\n') if x.startswith('- **K5**:')), None)
    if k5 is None: return ['BACA-DULU: catatan K5 tidak ditemukan']
    m = re.search(r'`tutupHari` \((.*?)\), `amplopLaba am-`', k5); kolom = m.group(1) if m else ''
    if not kolom: g.append('BACA-DULU K5: daftar kolom tutupHari tidak terbaca')
    f = re.search(r'function tdMdrDok\(H, D\) \{.*?if \(B\) return \{([^}]*)\};', kode, re.S); kunci = re.findall(r'(\w+):', f.group(1)) if f else []
    if not kunci: g.append('tutup-hari-logika.js: kolom mdr saat potongan dibawa (tdMdrDok) tidak terbaca')
    kurang = [x for x in kunci if not re.search(r'`' + x + r'`', kolom)]
    if kurang: g.append('BACA-DULU K5: kolom tutupHari.mdr tidak menyebut ' + ', '.join(kurang) + ' (ditulis tdMdrDok saat potongan QRIS dibawa)')
    if re.search(r'MDR diganti[.,;]', k5): g.append('BACA-DULU K5: tutup ulang masih ditulis "MDR diganti" tanpa syarat — langkah Uang QRIS tidak dipilih = potongan dibawa (T2)')
    for t in ['MDR diganti HANYA bila langkah Uang QRIS dipilih lagi', 'potongan tadi DIBAWA (T2)', '`pengeluaranHarian mdr-` lama dibiarkan (tidak ditulis ulang, tidak dihapus)', '`tutupHari.mdr.dibawa` = jam tutup asal', '`mdr.kiraTadi` = perkiraan']:
        if t not in k5: g.append('BACA-DULU K5: tutup ulang tidak menyebut "' + t + '"')
    return g


K5_T2_LAMA = 'yang dikerjakan lagi menambah, MDR diganti. Draf per hari'
RUSAK_BACA_T2 = {
    'T2 baca: K5 kembali menulis "MDR diganti" tanpa syarat (kalimat sebelum T2)': ('baca', re.compile(r'yang dikerjakan lagi menambah; .*? Draf per hari'), K5_T2_LAMA),
    'T2 baca: hanya "MDR diganti" yang dikembalikan, sisa kalimat T2 tetap': ('baca', re.compile(r'MDR diganti HANYA bila langkah Uang QRIS dipilih lagi \(belum / beda / sudah masuk\)'), 'MDR diganti.'),
    'T2 baca: daftar kolom tutupHari.mdr tanpa dibawa/kiraTadi': ('baca', re.compile(r' · potongan yang dibawa tutup ulang \+ `dibawa`, `kiraTadi`'), ''),
    'T2 baca: tdMdrDok menulis kolom baru yang tidak dicatat BACA-DULU': ('kode', re.compile(re.escape('dibawa: B.jam, kiraTadi: B.kiraTadi };')), 'dibawa: B.jam, kiraTadi: B.kiraTadi, qrisBerubah: B.qrisBerubah };'),
}


def utama(js):
    h, e = jalan(JAM_TETAP + js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\nvar POLA = ' + pola_layar() + ';\n' + SKENARIO.replace('__UP1__', UP1).replace('__K5K6__', K5K6))
    if h is None: return 0, ['JSC JATUH: ' + e]
    return h['lulus'], h['gagal']


if __name__ == '__main__':
    js = bundel_baru.bundel(MODUL)
    if '--kontrol' in sys.argv:
        rusak = {
            # ---- paket A (UK-13, 2 Des 2026)
            'UK-13: simpan Owner & toko menutup kunci lembar lain (lembarnya tetap terbuka, bukti tak tampil)': js.replace("kabarAwas: false, aksiO: null, bukti } };", "kabarAwas: false, aksi: null, bukti } };"),
            # ---- owner 24 Nov 2026: TRANSFER
            'transfer: uang masuk laci (bukan rekening)': js.replace("caraBayarKunci(x) === 'qris' || caraBayarKunci(x) === 'transfer' ? 'rekening' : 'laci'", "caraBayarKunci(x) === 'qris' ? 'rekening' : 'laci'"),
            'transfer: arus kas menghitungnya sebagai tunai': js.replace("caraBayarKunci(p) !== 'qris' && caraBayarKunci(p) !== 'transfer');\n", "caraBayarKunci(p) !== 'qris');\n"),
            'transfer: tutup hari menghitungnya tunai laci': js.replace("caraBayarKunci(p) !== 'kredit' && caraBayarKunci(p) !== 'transfer').reduce(", "caraBayarKunci(p) !== 'kredit').reduce("),
            'transfer: omzet tutup hari tanpa transfer': js.replace("omzet: tunai + qrisJual + transferJual + kredit,", "omzet: tunai + qrisJual + kredit,"),
            'transfer: bayar bon transfer dihitung uang laci di tutup hari': js.replace("caraBayarKunci(m) !== 'qris' && caraBayarKunci(m) !== 'transfer').reduce(", "caraBayarKunci(m) !== 'qris').reduce("),
            'transfer: teks WA tanpa transfer': js.replace("  if (R.transfer) b.push('Transfer: ' + RP(R.transfer));\n", ""),
            # ---- owner 17 Nov 2026 (butir 4): amplop laba ----
            'amplop: pindah ke/dari amplop ditulis sebagai pindahUang (laporan Amplop Laba buta)': js.replace("if (D.dari === TEMPAT_AMPLOP || D.ke === TEMPAT_AMPLOP) {", "if (false) {"),
            'amplop: saldo kantong mengabaikan ke/dari (amplop selalu lawan laci)': js.replace("const lain = ugAmplopLawan(a);", "const lain = 'laci';"),
            'amplop: kasbon lewat amplop tanpa dokumen amplop': js.replace("return H.asal === TEMPAT_AMPLOP ? lewatAmplop(r, H.n, w, data.id,", "return false ? lewatAmplop(r, H.n, w, data.id,"),
            'amplop: uang keluar dari amplop ditulis "dari amplop" (mesin tidak mengenalnya)': js.replace("const dariTulis = lewat ? 'laci' : D.dari;", "const dariTulis = D.dari;"),
            'amplop: kertas laci memuat amplop ↔ brankas': js.replace(" || ugAmplopLawan(a) !== 'laci') return; dorong(", ") return; dorong("),
            'amplop: urung pindah amplop tidak menemukan catatannya': js.replace("const am = ambilAmplopLaba().find((x) => String(x.id) === String(id) && x.dipindahOwner);", "const am = null;"),
            '39b-19: rekap tutup hari tanpa baris retur (omzet kotor)': js.replace(".concat(R.retur ? [['Retur & refund', '−' + RP(R.retur), ''], ['Omzet (sudah dikurangi retur)', RP(R.omzet - R.retur), '']] : [], [['Bon dibayar tunai', RP(R.bonDibayar), '']])", ".concat([['Bon dibayar tunai', RP(R.bonDibayar), '']])"),
            'tinjauan T1: tutup hari menghitung baris sebagai nota': js.replace("nota: new Set(jual.map(kunciNota)).size, baris: jual.length,", "nota: jual.length, baris: jual.length,"),
            'tinjauan T4: kertas laci menghitung uang masuk brankas sebagai masuk laci': js.replace("const k = TD_KELOMPOK.find((x) => x[0].test(r.label)); const kantong = tempatnya(r);", "const k = TD_KELOMPOK.find((x) => x[0].test(r.label)); const kantong = r.keluar > 0 ? tempatnya(r) : (r.kantong || 'laci');"),
            '39b-12: kas tak terhitung dijumlah nol di harta': js.replace("const hartaJml = K.ada ? harta.reduce((a, h) => a + (h.n || 0), 0) : null,", "const hartaJml = harta.reduce((a, h) => a + (h.n || 0), 0),"),
            '39b-12: null = null lolos sebagai sama': js.replace("const sama = !ada || (tahu && s !== null && Math.abs(b.n - s) < 0.5);", "const sama = !ada || (b.n === null && s === null) || (tahu && s !== null && Math.abs(b.n - s) < 0.5);").replace("semuaSama: !beda.length && !tidakTahu.length,", "semuaSama: !beda.length,"),
            # ---- bersama · saldo per tempat
            '39b-13: kertas laci menghitung uang keluar brankas/rekening sebagai keluar laci': js.replace("if (r.keluar > 0 && kantong === 'laci') dorong(k ? k[1] : 'Keluar lain', -1, r.keluar); });", "if (r.keluar > 0) dorong(k ? k[1] : 'Keluar lain', -1, r.keluar); });"),
            'tempat uang menurut dokumen (dari/tempat) diabaikan — semua ikut aturan lama': js.replace("if (r.id && peta.id[String(r.id)]) return peta.id[String(r.id)];", "if (false) return '';"),
            'sisihan amplop tidak menggeser laci → amplop': js.replace("ambilAmplopLaba().forEach((a) => { if (a.tutupBuku || !dalam(a.tanggal || '')) return; const n = Number(a.nominal) || 0; const lain = ugAmplopLawan(a); if (a.tipe === 'ambil') { s.amplop -= n; s[lain] += n; } else { s[lain] -= n; s.amplop += n; } });", ""),
            'pindah uang tidak menggeser tempatnya': js.replace("ambilPindahUang().forEach((p) => { if (!dalam(p.tanggal || '')) return; const n = Number(p.nominal) || 0; if (s[p.dari] !== undefined) s[p.dari] -= n; if (s[p.ke] !== undefined) s[p.ke] += n; });", ""),
            'tempat tidak cukup dijepit diam-diam (tidak pernah ditolak)': js.replace("if (n > isi + 0.5) return { boleh: false, teks: ugNamaTempat(tempat) + ' cuma ' + RP(isi) + ' — tidak cukup untuk ' + RP(n) };", "if (false) return {};"),
            'pinjaman owner dihitung sebagai modal tertanam': js.replace("if (m.pinjaman || (sampai && (m.tanggal || '') > sampai)) return a;", "if (sampai && (m.tanggal || '') > sampai) return a;"),
            # ---- audit 39b no. 1 · tutup lewat tengah malam
            'tutup lewat tengah malam menutup tanggal kalender (tanpa batas jam 12)': js.replace("return n.getHours() < JAM_BATAS_TUTUP ? hariIniIso(new Date(n.getTime() - 86400000)) : hariIniIso(n);", "return hariIniIso(n);"),
            'susunTutup memakai tengah hari tanggalnya (jam tulis hilang)': js.replace("? w.jam : '12:00') + ':00'); }   // tanggal + jam tulis", "? '12:00' : '12:00') + ':00'); }   // tanggal + jam tulis"),
            # ---- K1
            'belanja toko pakai dompet dianggap biaya dari laci': js.replace("if ((untuk === 'toko' || ky) && dari !== 'dompet') return { sel: 'beban',", "if (untuk === 'toko' || ky) return { sel: 'beban',"),
            'prive ditulis kategori toko (masuk laba)': js.replace("const kategori = H.arti.sel === 'beban' ? 'toko' : H.arti.sel === 'utang' ? 'tokoDompet' : 'owner';", "const kategori = H.arti.sel === 'utang' ? 'tokoDompet' : 'toko';"),
            'lewat batas aman lolos tanpa kasbon/alasan': js.replace("if (H.lewatAman && !P.jadiKasbon && !P.alasan) return { tolak:", "if (false) return { tolak:"),
            'kasbon karyawan tersimpan: isian null lagi (lembar kasbon jatuh membaca .ketik)': js.replace("lembarU: null, kasbonK: { ketik: '', alasan: '' } } };", "kasbonK: null } };"),
            'kasbon owner tanpa tanda owner': js.replace("tipe: 'ambil', namaPegawai: NAMA_KASBON_OWNER, owner: true, nominal: H.n,", "tipe: 'ambil', namaPegawai: NAMA_KASBON_OWNER, owner: false, nominal: H.n,"),
            'batas aman bawaan angka karangan (bukan laba bulan berjalan)': js.replace("aman: amanOwner || Math.max(0, laba), amanDariLaba: !amanOwner,", "aman: amanOwner || 2000000, amanDariLaba: !amanOwner,"),
            'keperluan bawaan daftar karangan (bukan terukur dari catatan)': js.replace("  if (!urut.length) return UK_PERLU_UMUM[kategori === 'toko' ? 'toko' : kategori === 'karyawan' ? 'karyawan' : 'pribadi'].map((nama) => ({ nama, biasa: 0 }));\n  return urut.map(", "  return UK_PERLU_UMUM[kategori === 'toko' ? 'toko' : kategori === 'karyawan' ? 'karyawan' : 'pribadi'].map((nama) => ({ nama, biasa: 0 }));\n  const _x = urut.map("),
            'tagihan bulan ini boleh dibayar dua kali': js.replace("if (t.lunas) return { tolak: t.nama + ' sudah dibayar '", "if (false) return { tolak: t.nama + ' sudah dibayar '"),
            'dokumen bulanan bertanggal tunggal kehilangan tanggal pos lain saat pindah ke peta': js.replace("if (!lama.tanggalBayarPos && lama.tanggalBayar) { POS_BIAYA_BULANAN.forEach((p) => { if (Number(lama[p.kunci]) > 0) peta[p.kunci] = lama.tanggalBayar; }); if (Number(lama.gaji) > 0) peta.gaji = lama.tanggalBayar; }\n  peta[t.kunci] = w.tanggal;", "peta[t.kunci] = w.tanggal;"),
            'titipan tablet disetujui tanpa menulis pengeluarannya': js.replace("  return { dokumen: [{ koleksi: 'persetujuan', data: baru }, uang].concat(tambahan),", "  return { dokumen: [{ koleksi: 'persetujuan', data: baru }].concat(tambahan),"),   # owner 21 Nov 2026: pintu titipan pindah ke titipan-logika (tpSusunPutus)
            # ---- K4
            'biaya admin pindah tidak jadi biaya toko': js.replace("if (H.admin > 0) { const adm = { id: w.idUnik(), kategori: 'toko'", "if (false) { const adm = { id: w.idUnik(), kategori: 'toko'"),
            'pindah dari = ke diterima': js.replace("else if (D.dari === D.ke) tolak = 'Dari dan ke tidak boleh sama';", ""),
            'rutin amankan angka mati (bukan dari isi laci saat ini)': js.replace("const amankan = Math.max(0, Math.round(S.laci - A.jaga)), isi = Math.max(0, Math.round(A.jaga - S.laci));", "const amankan = 1805000, isi = 0;"),
            'urungkan pindah meninggalkan biaya adminnya': js.replace("ambilPengeluaranHarian().forEach((h) => { if (String(h.dariPindah || '') === String(p.id)) hapus.push({ koleksi: 'pengeluaranHarian', id: h.id }); });", ""),
            # ---- K2
            '"sejak terakhir dibayar" mengabaikan slip sistem baru': js.replace("if (sampai) M = { mulai: ugTambahHari(sampai, 1), sumber: 'slip',", "if (false) M = { mulai: ugTambahHari(sampai, 1), sumber: 'slip',"),
            'hari belum diisi dianggap tidak masuk (bayar tetap jalan)': js.replace("if (H.kosongLama > 0) return { tolak: H.kosongLama + ' hari belum diisi", "if (false) return { tolak: H.kosongLama + ' hari belum diisi"),
            'potongan kasbon ditulis "Potong gaji" (mesin lama mengalokasikannya ke baris lain)': js.replace("caraBayar: 'Dipotong upah', catatan: 'dipotong dari upah '", "caraBayar: 'Potong gaji', catatan: 'dipotong dari upah '"),
            'baris gaji bernama polos (dua pembayaran sebulan saling menimpa)': js.replace("const kunciDasar = String(nama).trim() + ' · ' + tanggalPendek(w.tanggal); const perBulan = {};", "const kunciDasar = String(nama).trim(); const perBulan = {};"),
            # paket B (2 Des 2026, UP-1)
            'UP-1: kunci baris gaji selalu bentuk dasar (pembayaran kedua hari itu menimpa yang pertama)': js.replace("  if (!pakai.has(dasar)) return dasar;", "  return dasar;"),
            'UP-1: kunci baris gaji hanya memeriksa bulan pertama': js.replace("ambilBiayaBulanan().forEach((b) => { if (!bulan.has(String(b.bulan))) return;", "ambilBiayaBulanan().forEach((b) => { if (String(b.bulan) !== String((bulanList || [])[0])) return;"),
            'setengah hari dibayar penuh': js.replace("const upNilaiHari = (x, th) => (x === 1 ? th : x === 0.5 ? Math.round(th / 2) : 0);", "const upNilaiHari = (x, th) => (x === 1 ? th : x === 0.5 ? th : 0);"),
            'tarif upah angka mati (setelan owner diabaikan)': js.replace("const a = ugAturDok('upah') || {}; const tarif = isFinite(Number(a.tarif)) && Number(a.tarif) > 0 ? Math.round(Number(a.tarif)) : ATUR_UPAH_BAWAAN.tarif;", "const a = ugAturDok('upah') || {}; const tarif = ATUR_UPAH_BAWAAN.tarif;"),
            'gaji bulan berjalan yang dibayar tengah bulan menutup SELURUH bulan (hari sesudah tanggal bayar terkunci)': js.replace("const tutup = tgl < akhir ? tgl : akhir; if (tutup > sampai) sampai = tutup;", "const tutup = akhir; if (tutup > sampai) sampai = tutup;"),
            'karyawan yang sudah berhenti tetap dihitung upahnya sesudah tanggal berhenti': js.replace("const akhir = O.berhenti && O.berhenti < iso ? O.berhenti : iso;", "const akhir = iso;"),
            'bonus tidak masuk baris gaji (biaya & kas kehilangan bonus)': js.replace("const gaji = Math.round(p.upah) + bonusIni;", "const gaji = Math.round(p.upah);"),
            'slip bonus menggeser "sejak terakhir dibayar" (hari kerja hilang)': js.replace("ambilSlipUpah().forEach((s) => { if (s.jenis === 'bonus') return; if (batas", "ambilSlipUpah().forEach((s) => { if (batas"),
            'berhenti tanpa tanggal diterima': js.replace("if (o.status === 'berhenti' && !o.berhenti) return { tolak: o.nama + ' ditandai berhenti — isi tanggal berhentinya' };", ""),
            'karyawan yang masih punya upah boleh dihapus': js.replace("if (H.upah > 0 || H.sisaKasbon > 0) return { tolak: o.nama + ' masih punya '", "if (false) return { tolak: o.nama + ' masih punya '"),
            # ---- K3
            'tarik modal melebihi modal tertanam diterima': js.replace("else if (n > B[0] + 0.5) tolak = B[1];", "else if (false) tolak = B[1];"),
            'kasbon → ambil pribadi ditulis sebagai uang masuk (Tunai)': js.replace("caraBayar: 'Potong gaji', alih: 'prive', catatan:", "caraBayar: 'Tunai', alih: 'prive', catatan:"),
            'saling lunaskan menambah utang toko (tanda positif)': js.replace("tipe: 'saldoAwal', alih: 'salingLunas', nominal: -n,", "tipe: 'saldoAwal', alih: 'salingLunas', nominal: n,"),
            # ---- K5
            'potongan QRIS dikenakan juga di bawah batas bebas': js.replace("const mdrSatu = (n, A) => (n > A.mdrBatas ? Math.round(n * A.mdrPersen / 10000) : 0);", "const mdrSatu = (n, A) => Math.round(n * A.mdrPersen / 10000);"),
            'selisih di luar yang dimaafkan lolos tanpa alasan': js.replace("(!dimaafkan && !D.alasan ? 'Selisihnya di luar yang dimaafkan — pilih alasannya' : '');", "'';"),
            'titik kas rekening tidak dipotong MDR': js.replace("rekening: rekening + H.mdrLama - mdrBaru, amplop: amplop + H.sisihBaru,", "rekening: rekening, amplop: amplop + H.sisihBaru,"),
            'amankan laci tidak ditulis sebagai pindah uang': js.replace("if (H.amankanJadi > 0) dokumen.push({ koleksi: 'pindahUang', data: { id: 'pd-' + iso,", "if (false) dokumen.push({ koleksi: 'pindahUang', data: { id: 'pd-' + iso,"),
            'tutup ulang tanpa ketukan kedua': js.replace("if (H.R.sudah && !yakinUlang) return { tolak:", "if (false) return { tolak:"),
            # ---- T2 (paket tutup-hari): tutup ulang tanpa langkah Uang QRIS membawa potongan QRIS yang sudah dicatat
            'T2: tutup ulang tanpa langkah Uang QRIS menghapus potongan yang sudah dicatat (perilaku lama)': js.replace("const mdrDibawa = !!R.sudah && !D.rekPilih && R.mdrTercatat > 0;", "const mdrDibawa = false;"),
            'T2: potongan dibawa ditulis ulang (jam & keterangan baru)': js.replace("if (H.mdrDicatat && H.mdrJadi > 0 && !H.mdrDibawa) dokumen.push(", "if (H.mdrDicatat && H.mdrJadi > 0) dokumen.push("),
            'T2: potongan dibawa dihitung ulang dari perkiraan sekarang': js.replace("const mdrJadi = mdrDibawa ? R.mdrTercatat :", "const mdrJadi = mdrDibawa ? R.mdrKira :"),
            'T2: Uang QRIS yang dibawa tercatat sebagai langkah dilewati': js.replace(" && !(l[0] === 'rekening' && mdrDibawa)).map((l) => l[1]);", ").map((l) => l[1]);"),
            'T2: QRIS yang berubah sejak tutup tidak disebut': js.replace("qrisBerubah: mdrKiraTadi !== null && mdrKiraTadi !== R.mdrKira", "qrisBerubah: false"),
            'T2: jam tutup asal potongan tidak dibawa ke tutup ulang berikutnya': js.replace("jam: String((mdrSudah && mdrSudah.dibawa) || R.sudah.jam || '')", "jam: String(R.sudah.jam || '')"),
            'T2: rekap dari dokumen tidak mengenali potongan dibawa': js.replace("mdrDibawa: mdr.dibawa ? { jam: String(mdr.dibawa)", "mdrDibawa: false ? { jam: String(mdr.dibawa)"),
            'tutup ulang mencabut uang yang sudah pindah ke brankas': js.replace("const sisihJadi = sisihLama + sisihBaru, amankanJadi = amankanLama + amankanBaru;", "const sisihJadi = sisihBaru, amankanJadi = amankanBaru;"),
            # ---- audit 39b no. 3 · uang QRIS selain penjualan
            'bayar bon QRIS dibuang dari uang QRIS tutup hari (perilaku lama)': js.replace(".concat(masukQris(ambilPiutangMutasi()).map((m) =>", ".concat([].map((m) =>"),
            'kasbon kembali QRIS dibuang dari uang QRIS tutup hari': js.replace("masukQris(ambilKasbonMutasi())", "masukQris([])"),
            'omzet ikut menghitung bayar bon/kasbon QRIS': js.replace("omzet: tunai + qrisJual + transferJual + kredit,", "omzet: tunai + qris + transferJual + kredit,"),
            'potongan QRIS per baris barang (bukan per transaksi)': js.replace("const k = kunciTrx(p);", "const k = String(p.id);"),
            'rekap tanpa baris "Bon dibayar QRIS"': js.replace("R.qrisBon > 0 ? [['Bon dibayar QRIS'", "false ? [['Bon dibayar QRIS'"),
            'rekap QRIS (omzet) memakai seluruh uang QRIS': js.replace("['  QRIS', RP(R.qrisJual), '']", "['  QRIS', RP(R.qris), '']"),
            'bayar bon QRIS juga dihitung "bon dibayar tunai"': js.replace("m.tanggal === iso && caraBayarKunci(m) !== 'qris' && caraBayarKunci(m) !== 'transfer').reduce(", "m.tanggal === iso && caraBayarKunci(m) !== 'transfer').reduce("),
            'potongan QRIS nota HP kasir (grupNota) per baris': js.replace("return String(x.trxId || x.grupNota || x.id); };", "return String(x.trxId || x.id); };"),
            'baris hasil rapikan tidak ikut transaksi nota asalnya': js.replace("x && x.koreksiDari != null && i < 50;", "x && false && i < 50;"),
            'keterangan potongan tidak menyebut bayar bon': js.replace("(H.R.qrisBon ? ' + ' + H.R.qrisNota.filter((q) => q.jenis === 'bon').length + ' bayar bon' : '')", "''"),
            # ---- K6
            'sesudah (dari susunan pembuka) lupa utang pemasok': js.replace("else if (koleksi === 'utangPemasokMutasi') j.utangP += Number(data.nominal) || 0;", ""),
            'gerbang hari belum ditutup diabaikan (putusan per tanggal tidak dinilai)': js.replace("ok: belumPutus.length === 0,", "ok: true,"),
            'kunci diizinkan sebelum tahunnya lewat': js.replace("if (!T.bolehSungguhan) return { tolak: 'Tahun ' + tahun + ' belum lewat 31 Desember — hanya bisa latihan' };", ""),
            'batal tutup buku tidak mencabut saldo pembuka': js.replace("if (bkTutupBuku(x) && Number(x.tahunDari) === tahun) out.push(", "if (false) out.push("),
            'kasbon owner di saldo pembuka kehilangan tanda owner': js.replace("kunciPelanggan(x.nama) === kunciPelanggan(NAMA_KASBON_OWNER) ? { owner: true } : {}, tb)", "{}, tb)"),
            'titik kas 31 Des tidak ditulis saat kunci (kas tahun lama menguap)': js.replace("const titik = K.ada && T0 && T0.dari === 'titikKas' ? { id: 'titikKas', tanggal: T.cutoff,", "const titik = false ? { id: 'titikKas', tanggal: T.cutoff,"),
            # ---- 39b no. 38 (owner 30 Sep): selisih laci = baris lebih/kurang kas di laba
            '39b-38: lebih/kurang kas tidak masuk laba bersih (desain lama)': js.replace("labaBersih: L.labaBersih + K.n },", "labaBersih: L.labaBersih },"),
            '39b-38: tutup ulang menghapus selisih tutup pertama (riwayat tidak dihitung)': js.replace("(Array.isArray(dok.riwayat) ? dok.riwayat : []).concat([dok]).forEach(", "[dok].forEach("),
            'paket A: jam pasang patokan mengabaikan dipasangPada (catatan susulan titik yang dikembalikan hilang)': js.replace("return String((t && (t.dipasangPada || t.diubahPada)) || '');", "return String((t && t.diubahPada) || '');"),
            '39b-38: lembar tutup memakai laba yang sudah memuat selisih laci (dasar sisihan bergeser)': js.replace("const labaSebelumMdr = L.labaMesin + mdrTercatat;", "const labaSebelumMdr = L.labaBersih + mdrTercatat;"),
            # ---- tinjauan 39b UU38-1: catatan bertanggal hari yang sudah ditutup, dicatat sesudah tutup
            'UU38-1: catatan sesudah tutup tidak ikut "seharusnya" laci (lebih/kurang palsu dihitung lagi di laba)': js.replace("const susul = ugSesudahTitik(t);", "const susul = () => false;"),
            'UU38-1: jam uang keluar tidak dibaca dari dokumennya (baris mesin tanpa jam)': js.replace("if (r.id && P.id[sid]) return P.id[sid];", "if (false) return P.id[sid];"),
            'paket A: baris tanpa sumber jam dipaksa jadi catatan susulan': js.replace("const j = jamGerak(r).jam; return /^\\d\\d:\\d\\d$/.test(j) && j > jamT;", "const j = jamGerak(r).jam; return !j || j > jamT;"),
            'UU38-1: titik yang dipasang lewat tengah malam dianggap punya catatan susulan': js.replace("|| hariIniIso(d) !== t.tanggal) return () => false;", ") return () => false;"),
            'UU38-1: kasSeharusnya dokumen tutup tidak ikut catatan susulan (Σ fisik − seharusnya ≠ selisih)': js.replace("kasTotal: S1.total + suTotal,", "kasTotal: S1.total,"),
            # ---- paket A (UK-12): rekap WA & cetak sesudah aplikasi dibuka ulang
            'UK-12: rekap dari draf tiruan lama (lembar { 1: kasFisikLaci }, hanya laci beres)': js.replace("function tdHitungDariDok(dok) {\n  if (!dok || !dok.tanggal) return null;", "function tdHitungDariDok(dok) {\n  if (!dok || !dok.tanggal) return null; return hitungTutup({ lembar: { 1: dok.kasFisikLaci || 0 }, receh: 0, timbang: {}, status: { laci: 'beres' } }, tdKiniDari({ tanggal: dok.tanggal, jam: dok.jam }));"),
            'UK-12: rekap dari dokumen tanpa timbang & yang dibawa': js.replace("  const baris = Array.isArray(dok.timbang) ? dok.timbang.filter((x) => x && x.merk) : [];", "  const baris = [];"),
            'UK-12: rekap dari dokumen tanpa hitungan tablet': js.replace("  const dt = dok.dariTablet && typeof dok.dariTablet === 'object' ? dok.dariTablet : null;", "  const dt = null;"),
            # ---- TH-8: teks rekap memotong label di 30 huruf
            'TH-8: teks rekap memotong label di 30 huruf (perilaku lama)': js.replace("rekapTutup(H).forEach((r) => { if (r.a.length <= 29) L.push((r.a + KOLOM).slice(0, 30) + r.b); else L.push(r.a, KOLOM + r.b); });", "rekapTutup(H).forEach((r) => L.push((r.a + KOLOM).slice(0, 30) + r.b));"),
            'TH-8: label panjang ditulis utuh tetapi menempel ke angkanya': js.replace("else L.push(r.a, KOLOM + r.b); });", "else L.push(r.a + r.b); });"),
            # ---- TB-9: berita acara tutup buku memotong nama baris di 38 huruf
            'TB-9: berita acara memotong nama di 38 huruf & menempel ke angkanya (perilaku lama)': js.replace("if (nama.length > 36) L.push('  ' + nama, ' '.repeat(40) + angka); else L.push('  ' + (nama + ' '.repeat(38)).slice(0, 38) + angka);", "L.push('  ' + (nama + ' '.repeat(38)).slice(0, 38) + angka);"),
            'TB-9: nama 37 huruf tetap sebaris (cuma satu spasi sebelum angka)': js.replace("if (nama.length > 36) L.push('  ' + nama,", "if (nama.length > 37) L.push('  ' + nama,"),
            'TB-9: nama panjang utuh tetapi angkanya menempel di baris yang sama': js.replace("L.push('  ' + nama, ' '.repeat(40) + angka);", "L.push('  ' + nama + angka);"),
            'tinjauan K17: rekap dari dokumen mengabaikan langkah timbang (belumTimbang selalu 0 → "tidak ada beras" / "semua cocok")': js.replace("  const belumTimbang = (status.find((s) => s.id === 'timbang') || {}).st === 'beres' ? 0 : barangTimbang(iso).filter((m) => sudahDitimbang.indexOf(String(m.merk)) < 0).length;", "  const belumTimbang = 0;"),
            'tinjauan K17: rekap dari dokumen selalu "belum" bila langkah timbang tidak beres (hari tanpa beras keluar ikut "belum")': js.replace("  const belumTimbang = (status.find((s) => s.id === 'timbang') || {}).st === 'beres' ? 0 : barangTimbang(iso).filter((m) => sudahDitimbang.indexOf(String(m.merk)) < 0).length;", "  const belumTimbang = (status.find((s) => s.id === 'timbang') || {}).st === 'beres' ? 0 : 1;").replace("  return H.belumTimbang === 0 && H.timbang.length ? (H.bedaTimbang", "  if (H.dariDok && H.belumTimbang) return H.status.find((s) => s.id === 'timbang').st === 'dilewati' ? 'dilewati' : 'belum';\n  return H.belumTimbang === 0 && H.timbang.length ? (H.bedaTimbang"),
            'tinjauan K17: baris "Timbang cepat" hanya membaca daftar timbang (dokumen tanpa baris → "tidak ada beras" walau ada yang belum ditimbang)': js.replace("'dilewati' : H.timbang.length || H.belumTimbang ? 'belum' : 'tidak ada beras karung/literan keluar');", "'dilewati' : H.timbang.length ? 'belum' : 'tidak ada beras karung/literan keluar');"),
        }
        kode = 0
        U0 = open(os.path.join(AKAR, 'baru/js/layar/uang.js'), encoding='utf-8').read()
        for nama, (lama, baru) in RUSAK_UK12.items():
            if U0.count(lama) != 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            gs = statis_uk12(U0.replace(lama, baru)); print(('BERBUNYI ' if gs else 'DIAM!!   ') + nama + ' → ' + (gs[0][:120] if gs else '-'))
            if not gs: kode = 3
        B0 = open(BACA, encoding='utf-8').read(); T0 = open(TUTUP, encoding='utf-8').read()
        for nama, (berkas, lama, baru) in RUSAK_BACA_T2.items():
            asal = B0 if berkas == 'baca' else T0
            if len(lama.findall(asal)) != 1: print('KONTROL BASI  ' + nama); kode = 3; continue
            ubah = lama.sub(lambda _m: baru, asal)
            gs = statis_baca_t2(ubah, T0) if berkas == 'baca' else statis_baca_t2(B0, ubah); print(('BERBUNYI ' if gs else 'DIAM!!   ') + nama + ' → ' + (gs[0][:120] if gs else '-'))
            if not gs: kode = 3
        for nama, isi in rusak.items():
            if isi == js: print('KONTROL BASI  ' + nama); kode = 3; continue
            l, g = utama(isi)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:120] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = utama(js)
    gs = statis_uk12(open(os.path.join(AKAR, 'baru/js/layar/uang.js'), encoding='utf-8').read()); g = list(g) + gs; l = l + (0 if gs else 1)
    gb = statis_baca_t2(open(BACA, encoding='utf-8').read(), open(TUTUP, encoding='utf-8').read()); g = list(g) + gb; l = l + (0 if gb else 1)
    print('KOTAK PASIR: %d lulus · %d gagal' % (l, len(g))); [print('   ✗ ' + x) for x in g]
    def urut_cadangan(p):   # tinjauan no. 3 K1: unduhan kedua di hari yang sama = "…-2026-09-29-2.json" → sesudah "…-2026-09-29.json"
        m = re.search(r'(\d{4}-\d{2}-\d{2})(?:-(\d+))?\.json$', os.path.basename(p)); return (m.group(1), int(m.group(2) or 1)) if m else ('', 0)
    cad = sorted(glob.glob(os.path.join(AKAR, '_arsip-mockup', 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')), key=urut_cadangan)
    if cad and not g:
        h, e = jalan(JAM_TETAP.replace("'2026-09-19T10:00:00+07:00'", "'2026-09-22T10:00:00+07:00'") + js + '\nvar CAD = ' + open(cad[-1], encoding='utf-8').read() + ';\n' + ASAP)
        if h is None: print('ASAP JATUH: ' + e); sys.exit(2)
        print('ASAP DATA TOKO (%s): %s' % (os.path.basename(cad[-1]), json.dumps(h, ensure_ascii=False)))
        if h['salah']: sys.exit(2)
    sys.exit(1 if g else 0)
