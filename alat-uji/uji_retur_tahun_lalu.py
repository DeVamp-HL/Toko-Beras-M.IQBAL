#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_retur_tahun_lalu.py — Jual › Retur sesudah tutup buku (3 Jan 2027), layar ASLI + delegasi asli di kotak pasir (ANGKA CONTOH, bukan angka toko):
  ARSIP  nota tahun yang ditutup dibuka owner seminggu demi seminggu dari arsip (batas 60 hari tetap): hanya potongan itu yang dibaca, catatan hidup (stok, laba,
         kas, daftar lain) tidak bergeser; harga dari notanya (potongan nota & retur sebelum tutup buku ikut); uang kembali, tukar, dan potong bon jalan.
         Tanpa internet = kabar terus terang, tombolnya tetap ada. Staf tidak membuka arsip (rules: owner saja).
  TUKAR  tukar TANPA nota diikat ke keranjang: tidak ada yang tertulis sebelum penggantinya dicatat, retur + penjualan lahir dalam SATU kiriman, laba kotor hanya
         bergerak sebesar selisih yang benar (dulu melonjak sebesar modal karung yang kembali), dan batal nota menarik dua-duanya.

    python3 alat-uji/uji_retur_tahun_lalu.py            → N lulus · 0 gagal
    python3 alat-uji/uji_retur_tahun_lalu.py --kontrol  → kerusakan yang sengaja dipasang wajib ketahuan
"""
import os, sys, json, subprocess, tempfile, datetime
SINI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SINI)
import modul_es  # noqa: E402
import uji_layar_mulus as ULM  # noqa: E402
import uji_ketuk_ganda as UKG  # noqa: E402

JAM = '2027-01-02T03:00:00.000Z'   # 2 Jan 2027 10.00 WIB
RETUR, TOKO, JUAL = 'baru/js/layar/retur-logika.js', 'baru/js/data/toko.js', 'baru/js/layar/jual.js'
WIB = datetime.timezone(datetime.timedelta(hours=7))


def ms(tgl, jam): return int(datetime.datetime.fromisoformat(tgl + 'T' + jam + ':00').replace(tzinfo=WIB).timestamp() * 1000)


def jual(n, tgl, jam, jenis, harga, catat=None, **lain):
    d = dict(id=ms(*(catat or (tgl, jam))) + n / 1000, tanggal=tgl, jam=jam, jenis=jenis, hargaTotal=harga, caraBayar='Tunai', namaPelanggan='', trxId='T%d' % n)
    if jenis == 'karung': d.update(merkSumber='Angsa', jumlahKarung=1, beratKarungAcuan=50, totalKg=50, hppTotalSaatJual=650000)
    d.update(lain); return d


def kotak():
    K = ULM.kotak(); hidup = {n: K[n] for n in ('katalogHargaKarung', 'katalogHargaKemasan', 'katalogHargaLiteran', 'hargaWadah', 'aturanToko', 'pengaturan')}
    buka = lambda merk, krg, hpp: {'id': merk, 'merk': merk, 'satuan': 'karung', 'beratKarung': 50, 'jumlahKarung': krg, 'totalKg': krg * 50, 'hargaPerKg': hpp, 'subtotalHarga': krg * 50 * hpp}
    hidup['batchMasuk'] = [{'id': 'tb1', 'tanggal': '2026-12-31', 'jam': '23:59', 'pemasok': 'Saldo pembuka', 'caraBayar': 'tunai', 'tutupBuku': True, 'tahunDari': 2026, 'biayaBongkar': 0,
                            'merkList': [buka('Angsa', 20, 13000), buka('Kumala', 10, 11000)]}]
    hidup['piutangMutasi'] = [{'id': 'tb2', 'tipe': 'saldoAwal', 'namaPelanggan': 'Deka', 'nominal': 700000, 'tanggal': '2026-12-31', 'jam': '23:59', 'tutupBuku': True, 'tahunDari': 2026}]
    hidup['tutupBukuAcara'] = [{'id': '2026', 'tahun': 2026, 'status': 'selesai'}]
    hidup['penjualan'] = [jual(1, '2027-01-01', '09:00', 'karung', 700000, namaPelanggan='Bu Baru')]
    hidup['retur'] = []
    arsip = {'penjualan': [
        jual(11, '2026-12-30', '09:00', 'karung', 1380500, namaPelanggan='Bu Contoh', jumlahKarung=2, totalKg=100, pembulatan=500, hppTotalSaatJual=1300000),
        jual(12, '2026-12-30', '09:00', 'potongan', -20000, trxId='T11', namaPelanggan='Bu Contoh'),
        jual(13, '2026-12-29', '10:00', 'karung', 700000, namaPelanggan='Nota Batal', dibatalkan=True),
        jual(14, '2026-12-28', '10:00', 'karung', 690000, namaPelanggan='Deka', caraBayar='Kredit'),
        jual(15, '2026-12-26', '10:00', 'literan', 60000, namaPelanggan='Pak Liter', merkSumber='Angsa', jumlahLiter=5, totalKg=4.1, hppTotalSaatJual=53000),
        jual(16, '2026-12-24', '23:50', 'karung', 700000, catat=('2026-12-25', '00:10'), namaPelanggan='Pak Lewat Malam'),
        jual(17, '2026-12-20', '11:00', 'karung', 600000, namaPelanggan='Pak Uji', merkSumber='Kumala', hppTotalSaatJual=550000),
        jual(18, '2026-11-03', '08:00', 'karung', 700000, namaPelanggan='Batas Enam Puluh'),
        jual(19, '2026-11-02', '08:00', 'karung', 700000, namaPelanggan='Lewat Enam Puluh')],
        'retur': [dict(id=ms('2026-12-21', '09:00') + 0.5, tanggal='2026-12-21', jam='09:00', jenisAsal='karung', merkSumber='Kumala', totalKg=10, jumlahKarung=0.2, beratKarungAcuan=50, kondisi='utuh',
                       penyelesaian='refund', nominalRefund=120000, notaAsalId=str(ms('2026-12-20', '11:00') + 17 / 1000), jumlahDikembalikan=10, satuanNota='kg')]}
    return hidup, arsip


SKENARIO = UKG.SKENARIO.split('// ================= STOK (owner)')[0] + r"""
var JL = __E['baru/js/layar/jual-logika.js'], RT = __E['baru/js/layar/retur-logika.js'], BK = __E['baru/js/mesin/beku.js'], BN = __E['baru/js/layar/batal-nota-logika.js'];
// arsip di server tiruan: dibaca per potongan id (jam catat), setiap bacaan dicatat; PUTUS = tanpa internet
var BACA = [], PUTUS = false;
PENULIS.bacaArsipPotong = function (tahun, koleksi, dari, sampai) { var hasil = (tahun === 2026 && ARSIP[koleksi] || []).filter(function (d) { return Number(d.id) >= dari && (sampai === null || Number(d.id) < sampai); });
  BACA.push({ koleksi: koleksi, dari: dari, sampai: sampai, n: hasil.length }); if (PUTUS) return Promise.reject(new Error('uji: tanpa internet'));
  return Promise.resolve(hasil.map(function (d) { return { koleksi: koleksi, idAsli: String(d.id), dok: d }; })); };
var jam = function (iso) { return new Date(iso + 'T00:00:00').getTime(); };
var JX = pasangLayar('jual', 'pasangLayarJual');
var layar = function () { return String(JX.a.__html || ''); };
var buka = function () { klik(JX.a, 'rtArsipBuka'); __tuntas(); };
var semuaHari = function (t) { return !!t && t >= '2027-01-01'; };
var potret = function () { var L = BK.hitungLabaRentang(semuaHari); return J([L.margin, L.omzetPenuh, BK.hitungArusKasInti(semuaHari).totalMasuk, BK.hitungStokKarungPerMerk().Angsa.sisaKg, BK.hitungPiutang().map(function (p) { return p.sisa; }), D.ambilPenjualan().length, D.ambilRetur().length,
  RT.daftarNotaRetur(JX.s()).map(function (o) { return o.id; })]); };
var nota = function (nama) { return RT.daftarNotaArsip(JX.s()).isi.filter(function (o) { return o.nama === nama; })[0]; };
function isi(nama, p) { var n = nota(nama); klik(JX.a, 'tunjukNota', { id: n ? n.id : '-' }); JX.setel(Object.assign({ rtAlasan: 'kualitas kurang', rtKondisi: 'utuh' }, p)); }
function chip(k) { return JL.susunRak(JX.s()).karung.filter(function (x) { return x.kunci === k; })[0]; }
function simpan() { klik(JX.a, 'simpan'); __tuntas(); __tuntas(); maju(1600); }   // "Mencatat…" digambar dulu satu bingkai, baru notanya ditulis
function pengganti(k) { var c = chip(k); var p = JL.masukkan(Object.assign({}, JX.s(), { pilih: c }), 1); JX.setel(Object.assign({}, p, JL.uangPas(Object.assign({}, JX.s(), p)))); }

// ================= ARSIP =================
baru(); JX.setel(Object.assign(RT.returAwal(), { jalur: 'retur' })); var P0 = potret();
ok('ARSIP sebelum dibuka: daftar hanya nota 2027, tombolnya menawarkan seminggu terakhir 2026 — belum ada satu pun bacaan server',
  layar().indexOf('Bu Baru') > 0 && layar().indexOf('Bu Contoh') < 0 && /data-aksi="rtArsipBuka"/.test(layar()) && /25 Des 2026 – 31 Des 2026/.test(layar()) && BACA.length === 0, [BACA, layar().slice(0, 300)]);
PUTUS = true; buka();
ok('ARSIP tanpa internet: kabar terus terang, tombolnya tetap ada, tidak ada nota yang tergambar', /tidak terbaca — perlu internet/.test(JX.s().kabar) && /25 Des 2026 – 31 Des 2026/.test(layar()) && !nota('Bu Contoh'), JX.s().kabar);
PUTUS = false; BACA = []; buka();
var bj = BACA.filter(function (b) { return b.koleksi === 'penjualan'; }), br = BACA.filter(function (b) { return b.koleksi === 'retur'; });
ok('ARSIP minggu pertama: satu bacaan penjualan sejak 25 Des 00.00 sampai ujung (catatan susulan ikut) + satu bacaan retur sejak batas 60 hari (3 Nov)',
  bj.length === 1 && bj[0].dari === jam('2026-12-25') && bj[0].sampai === null && br.length === 1 && br[0].dari === jam('2026-11-03') && br[0].sampai === null, BACA);
ok('ARSIP daftar: karung yang masih berlaku saja (nota batal, literan & baris potongan tidak); nota 24 Des yang dicatat lewat tengah malam ikut; nota 20 Des belum',
  J(RT.daftarNotaArsip(JX.s()).isi.map(function (o) { return o.nama; })) === J(['Bu Contoh', 'Deka', 'Pak Lewat Malam']) && layar().indexOf('Bu Contoh') > 0, RT.daftarNotaArsip(JX.s()));
ok('ARSIP dibuka TIDAK menggeser catatan hidup: laba, omzet, kas, stok, bon, jumlah nota & daftar Retur 2027 sama persis', potret() === P0, [P0, potret()]);
JX.setel({ rtCari: 'deka' }); ok('ARSIP kotak cari menyaring nota arsip juga', RT.daftarNotaArsip(JX.s()).isi.length === 1, RT.daftarNotaArsip(JX.s())); JX.setel({ rtCari: '' });
BACA = []; buka();
ok('ARSIP minggu kedua (18–24 Des): hanya potongan itu yang dibaca, retur tidak dibaca lagi; nota lama tetap tergambar',
  BACA.length === 1 && BACA[0].koleksi === 'penjualan' && BACA[0].dari === jam('2026-12-18') && BACA[0].sampai === jam('2026-12-25') && !!nota('Pak Uji') && !!nota('Bu Contoh'), BACA);
ok('ARSIP retur yang dicatat SEBELUM tutup buku ikut dihitung: Pak Uji 50 kg − 10 kg = boleh kembali 40 kg', nota('Pak Uji') && nota('Pak Uji').sisa === 40, nota('Pak Uji'));

// uang kembali
isi('Bu Contoh', { ketik: '50' }); var n1 = RT.notaDitunjuk(JX.s());
ok('ARSIP harga dari notanya: (1.380.500 − pembulatan 500 − potongan 20.000) ÷ 100 kg = 13.600/kg × 50 kg = 680.000', n1 && n1.d && n1.d.ok && n1.d.perSatuan === 13600 && n1.nilai === 680000, n1);
baru(); klik(JX.a, 'catatRetur'); maju(1500); var r1 = TULISAN.length ? TULISAN[0].dok[0].data : {};
ok('ARSIP uang kembali: SATU retur hari ini menunjuk nota Desember, nama pembelinya ikut; nota arsipnya tidak ditulis', TULISAN.length === 1 && TULISAN[0].dok.length === 1 && r1.tanggal === '2027-01-02' && r1.notaAsalTanggal === '2026-12-30' && r1.nominalRefund === 680000 && r1.namaPelanggan === 'Bu Contoh' && !r1.tanpaNota, [TULISAN, JX.s().kabar]);
JX.setel({ lembar: null }); ok('ARSIP sesudah diretur: nota itu tinggal 50 kg; 60 kg DITOLAK', (nota('Bu Contoh') || {}).sisa === 50 && (isi('Bu Contoh', { ketik: '60' }), /melebihi sisa nota/.test((RT.susunRetur(JX.s(), JL.waktuSekarang()) || {}).tolak || '')), nota('Bu Contoh'));
// potong bon
isi('Deka', { ketik: '10' }); baru(); var bon0 = BK.hitungPiutang()[0].sisa; klik(JX.a, 'catatRetur'); maju(1500);
ok('ARSIP nota BON Desember: retur 10 kg memotong bon yang dibawa saldo pembuka 138.000, tanpa uang laci', TULISAN.length === 1 && bon0 - BK.hitungPiutang()[0].sisa === 138000 && TULISAN[0].dok[0].data.nominalRefund === 0, [bon0, BK.hitungPiutang(), JX.s().kabar]);
// tukar bernota dari arsip
JX.setel({ lembar: null }); isi('Pak Lewat Malam', { ketik: '50', rtPenyelesaian: 'tukar' }); baru(); klik(JX.a, 'catatRetur'); maju(100); pengganti('Kumala');
ok('ARSIP tukar: nota Desember diikat ke keranjang, belum ada yang tertulis, nota sah dicatat (toko mengembalikan 100.000)', TULISAN.length === 0 && JX.s().tukar && JX.s().tukar.kredit === 700000 && JL.hitungTagihan(JX.s()).dikembalikanToko === 100000 && JL.alasanTolak(JX.s()) === '', [JX.s().tukar, JL.alasanTolak(JX.s())]);
simpan(); ok('ARSIP tukar: retur + penjualan pengganti dalam SATU kiriman', TULISAN.length === 1 && dok('retur') === 1 && dok('penjualan') === 1 && !(nota('Pak Lewat Malam') || { bisa: 1 }).bisa, [TULISAN, JX.s().kabar]);
// sampai batas 60 hari
JX.setel({ lembar: null, jalur: 'retur', keranjang: [] }); for (var i = 0; i < 12 && /data-aksi="rtArsipBuka"/.test(layar()); i++) buka();
ok('ARSIP sampai batas 60 hari: nota 3 Nov terbuka, 2 Nov tidak pernah dibaca, tombolnya hilang', !!nota('Batas Enam Puluh') && !nota('Lewat Enam Puluh') && !/data-aksi="rtArsipBuka"/.test(layar()) && i === 7, [i, RT.arsipRetur(null)]);
// staf
AKUN = TABLET; BACA = []; var X2 = pasangLayar('jual', 'pasangLayarJual'); X2.setel({ jalur: 'retur', tj: null, tjLama: true }); klik(X2.a, 'rtArsipBuka'); __tuntas();
ok('ARSIP akun staf: tidak ada tombol maupun nota arsip, tidak ada bacaan; layarnya menyebut returnya lewat owner', BACA.length === 0 && !/rtArsipBuka/.test(X2.a.__html) && X2.a.__html.indexOf('Bu Contoh') < 0 && /returnya lewat owner/.test(X2.a.__html), [BACA, String(X2.a.__html).slice(0, 200)]);
AKUN = OWNER;
ok('ARSIP tahun yang belum ditutup: tidak ada bagian arsip', D.denganCacheGanti({ tutupBukuAcara: [] }, function () { return RT.arsipRetur(null); }) === null);
ok('ARSIP batas 60 hari sudah di tahun berjalan (5 Mar): bagian arsip hilang sendiri', RT.arsipRetur(new Date(2027, 2, 5)) === null, RT.arsipRetur(new Date(2027, 2, 5)));

// ================= TUKAR TANPA NOTA =================
var laba = function () { return BK.hitungLabaRentang(semuaHari).margin; }, kas = function () { var K = BK.hitungArusKasInti(semuaHari); return K.totalMasuk - K.totalKeluar; };
function ketikTangan() { baru(); JX.setel(Object.assign(RT.returAwal(), { jalur: 'retur', lembar: null, keranjang: [], tukar: null })); klik(JX.a, 'rtTanpaBuka');
  JX.setel({ rtJenis: 'karung', rtBarang: 'Kumala|50', ketik: '1', rtAlasan: 'kualitas kurang', rtKondisi: 'utuh', rtPenyelesaian: 'tukar', rtNominal: '600.000', rtYakin: true }); }
ketikTangan(); var l0 = laba(), k0 = kas();
ok('TUKAR lembarnya meminta harga yang dulu dibayar, tidak ada tanda minus & tidak ada pil "pengganti retur"', /Harga yang dulu dibayar \(wajib\)/.test(layar()) && !/minus/.test(layar()) && !/pengganti retur/.test(layar()) && /Kumala 50 kg: sejak tutup buku 2026 terjual \d+ karung/.test(layar()), layar().slice(-900));
klik(JX.a, 'catatReturTanpa'); maju(1500);
ok('TUKAR sesudah diikat: BELUM ada yang tertulis, laba kotor & kas tidak bergerak', TULISAN.length === 0 && !!JX.s().tukar && laba() === l0 && kas() === k0, [TULISAN.length, laba() - l0]);
pengganti('Angsa'); ok('TUKAR keranjang: penggantinya dijual penuh, pil "pengganti retur" tidak ditawarkan; pembeli menambah 100.000', JL.hitungTagihan(JX.s()).total === 100000 && !/data-aksi="penggantiRetur"/.test(layar()), JL.hitungTagihan(JX.s()));
simpan(); var rt = (TULISAN[0] || { dok: [] }).dok.filter(function (d) { return d.koleksi === 'retur'; })[0]; rt = rt ? rt.data : {};
ok('TUKAR dicatat: retur tanpa nota + penjualan pengganti dalam SATU kiriman, tidak ada tukar yatim', TULISAN.length === 1 && dok('retur') === 1 && dok('penjualan') === 1 && rt.tanpaNota === true && rt.tukarModel === 'kreditBarangGabung' && RT.returYatim().length === 0, [TULISAN, JX.s().kabar]);
ok('TUKAR laba kotor bergerak sebesar selisih yang benar: (700.000 − modal 650.000) − (600.000 − modal 550.000) = 0, bukan +550.000; kas +100.000', laba() - l0 === 0 && kas() - k0 === 100000, [laba() - l0, kas() - k0]);
var pj = ((TULISAN[0] || { dok: [] }).dok.filter(function (d) { return d.koleksi === 'penjualan'; })[0] || { data: {} }).data; var bn = { k: '', trxId: pj.trxId, grupNota: null, id: String(pj.id), alasan: 'uji batal', yakin: true };
var B = BN.bnSusun(bn, bn.alasan, JL.waktuSekarang()); baru(); if (!B.tolak) { PENULIS.tulis(B.dokumen, B.hapus); maju(1500); }
ok('TUKAR notanya dibatalkan: returnya ikut ditarik, laba & kas kembali seperti semula', !B.tolak && laba() === l0 && kas() === k0 && !D.ambilRetur().some(function (r) { return String(r.id) === String(rt.id); }), [B.tolak, laba() - l0, kas() - k0]);
ketikTangan(); klik(JX.a, 'catatReturTanpa'); maju(100); klik(JX.a, 'batalTukar'); maju(100);
ok('TUKAR batal tukar: tidak ada yang tercatat', TULISAN.length === 0 && JX.s().tukar === null && laba() === l0, JX.s().kabar);
print('@@HASIL@@' + JSON.stringify(H));
"""


def jalankan(ganti=None):
    js, peta, urut = modul_es.bundel(UKG.LAYAR, ULM.LINGKUNGAN, ganti)
    hidup, arsip = kotak()
    acak = "var __acakN = 0; var crypto = { getRandomValues: function (b) { for (var i = 0; i < b.length; i++) { __acakN = (__acakN * 1103515245 + 12345) % 2147483648; b[i] = (__acakN >> 8) % 248; } return b; } };\n"
    titik = dict(ULM.TITIK_KOTAK, tanggal='2026-12-31', laci=1000000, brankas=2000000)
    kode = acak + js + '\nvar CAD = %s;\nvar ARSIP = %s;\nvar JAM = %s;\nvar TITIK = %s;\n' % (json.dumps(hidup), json.dumps(arsip), json.dumps(JAM), json.dumps(titik)) + SKENARIO
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(kode); p = f.name
    try: r = subprocess.run([ULM.JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=300)
    finally: os.unlink(p)
    i = (r.stdout or '').find('@@HASIL@@')
    if i < 0: return None, 'JSC JATUH (%s): %s' % (r.returncode, (r.stderr or r.stdout)[-1200:])
    return json.loads(r.stdout[i + 9:].strip().split('\n')[0]), ''


RUSAK = [   # (nama, ganti, potongan nama kasus yang WAJIB ikut jatuh)
    ('arsip dibaca sekaligus setahun, bukan seminggu', {RETUR: [("jam(A.berikut.dari), A.dimuat ? jam(A.dimuat) : null)", "0, null)")]}, 'minggu pertama'),
    ('potongan pertama berhenti di 31 Des (catatan susulan lewat tengah malam hilang dari minggunya)', {RETUR: [("A.dimuat ? jam(A.dimuat) : null)", "jam(A.dimuat || A.berikut.sampai))")]}, 'minggu pertama'),
    ('retur sebelum tutup buku tidak ikut dihitung (barang yang sama dikembalikan dua kali)', {RETUR: [("denganCacheGanti({ penjualan: [...semua.values()], retur }", "denganCacheGanti({ penjualan: [...semua.values()], retur: [] }")]}, 'SEBELUM tutup buku'),
    ('retur sesudah tutup buku tidak mengurangi sisa nota arsip', {RETUR: [("  if (!(kembali > 0)) return x.d;", "  return x.d;")]}, 'sesudah diretur'),
    ('harga nota arsip dihitung di catatan hidup (potongan nota tidak terbaca)', {RETUR: [("  denganCacheGanti({ penjualan: [...semua.values()], retur }, () => {", "  ((isi, f) => f())(0, () => {"), ("    ambilPenjualan().forEach((t) => { if (ada.has", "    [...semua.values()].filter((t) => !t.dibatalkan).forEach((t) => { if (ada.has")]}, 'harga dari notanya'),
    ('cache tidak dikembalikan sesudah menghitung arsip (nota Desember masuk stok & laba 2027)', {TOKO: [("  Object.keys(isi).forEach((n) => { const k = KOLEKSI.find((x) => x.nama === n); if (!k) return; simpan[k.cache] = _cache[k.cache];", "  Object.keys(isi).forEach((n) => { const k = KOLEKSI.find((x) => x.nama === n); if (!k) return;")]}, 'TIDAK menggeser'),
    ('batas 60 hari tidak dijaga di arsip', {RETUR: [("berikut: sampai < batas ? null :", "berikut: false ? null :")]}, 'sampai batas 60 hari'),
    ('arsip ditawarkan walau tahun itu belum ditutup', {RETUR: [(" || !tahunDiarsip(tahun)) return null;", ") return null;")]}, 'belum ditutup'),
    ('tombol arsip tampil di akun staf', {JUAL: [("${!A ? '' : !akunOwner() ?", "${!A ? '' : false ?")]}, 'akun staf'),
    ('tanpa internet = diam (daftar kosong tanpa kabar)', {JUAL: [("catch (e) { _rtArsipSibuk = false; set({ kabar: 'Arsip nota '", "catch (e) { _rtArsipSibuk = false; if (0) set({ kabar: 'Arsip nota '")]}, 'tanpa internet'),
    ('tukar tanpa nota langsung tersimpan, tidak diikat (2 Jan 2027)', {RETUR: [("    return { ikat: { returDraf: draf, kredit: uang, ringkas: ringkas + ' (tanpa nota)' }, patch:", "    return { dokumen: [{ koleksi: 'retur', data: capModalKembali(draf) }], patch:")]}, 'BELUM ada yang tertulis'),
    ('draf tanpa nota dicari notanya saat dicatat (tukar ketik tangan tidak pernah bisa disimpan)', {RETUR: [("  if (draf.tanpaNota) return null;", "")]}, 'TUKAR dicatat'),
    ('pil "pengganti retur" ditawarkan lagi di keranjang', {JUAL: [("${b.trx.penggantiRetur ? h`<span class=\"pil awas nyala\" data-aksi=\"penggantiRetur\"", "${true ? h`<span class=\"pil awas nyala\" data-aksi=\"penggantiRetur\"")]}, 'TUKAR keranjang'),
]


def main():
    if '--kontrol' in sys.argv:
        diam = 0
        for nama, ganti, wajib in RUSAK:
            try: H, galat = jalankan(ganti)
            except AssertionError as e: print('✗ KONTROL BASI · ' + nama + ' — ' + str(e)); diam += 1; continue
            jatuh = [c['nama'] for c in (H['cek'] if H else []) if not c['ok']]
            bunyi = any(wajib in n for n in jatuh) if H else True
            print(('BERBUNYI ' if bunyi else 'DIAM!!   ') + nama + '  → ' + (galat[:160] if galat else '; '.join(n[:70] for n in jatuh[:3]))); diam += not bunyi
        print('kontrol: %d/%d berbunyi' % (len(RUSAK) - diam, len(RUSAK))); return 3 if diam else 0
    H, galat = jalankan()
    if galat: print('✗ ' + galat); return 2
    for c in H['cek']:
        if not c['ok']: print('✗ ' + c['nama'] + ' → ' + c['ket'])
    lulus = sum(1 for c in H['cek'] if c['ok'])
    print('RETUR SESUDAH TUTUP BUKU & TUKAR TANPA NOTA (kotak pasir, layar asli): %d lulus · %d gagal' % (lulus, len(H['cek']) - lulus))
    return 0 if lulus == len(H['cek']) else 1


if __name__ == '__main__':
    sys.exit(main())
