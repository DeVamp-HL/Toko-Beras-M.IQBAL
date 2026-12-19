#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
peta_akses.py — PETA TULIS dari KODE (putaran 23, Tahap 0). Statis, tanpa Node.

Membaca tiap fungsi `export function susun*` / pembantu tulis di baru/js/layar/*-logika.js,
lalu mendaftar koleksi yang ditulisnya dan bentuk tulisannya:
  buat   = dokumen ber-id baru (w.idUnik(), id + 1, id bentukan) → di rules = create
  ubah   = salinan dokumen yang sudah ada (Object.assign({}, dok, …)) → di rules = update
  buat?  = tidak bisa dipastikan statis (upsert / id dari luar) → diperiksa tangan di peta
  hapus  = masuk daftar `hapus: [...]`                            → di rules = delete
  kolom  = `ubahKolom` (perbaruiKolom: update kolom tertentu saja)
Pemanggilan fungsi susun lain di badan fungsi ikut digabung (graf panggilan, satu berkas + impor).

    python3 alat-uji/peta_akses.py            → tabel markdown ke stdout
    python3 alat-uji/peta_akses.py --json     → bentuk mentah (dipakai uji_akses_baru.py)
    python3 alat-uji/peta_akses.py --baca     → koleksi yang dibaca tiap layar (lampiran B peta)
    python3 alat-uji/peta_akses.py --kiriman  → ACCESS CALL TERBURUK per jenis kiriman bukan-owner (putaran 23c, CI): fungsi ASLI dijalankan di jsc
                                                 dengan masukan terburuk di batasnya; GAGAL (keluar 2) bila ada yang > 18 (batas Firebase 20, sisa 2)
    python3 alat-uji/peta_akses.py --kiriman --kontrol → sumber yang dirusak WAJIB membuat pemeriksa gagal (keluar 3 kalau ada yang lolos)
"""
import os, re, sys, json, glob

SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
LAYAR = os.path.join(AKAR, 'baru', 'js', 'layar')
KOLEKSI_WADAH = ['stokBahanKemasan', 'stokBahanLiteran']   # koleksiWadah(jenis) → salah satu dari dua ini (wadah-jual-logika.js)


def badan(teks, awal):
    """Badan fungsi dari posisi `function NAMA(` — cocokkan kurung kurawal, lompati string & komentar."""
    i = teks.index('(', awal); d = 0
    while True:   # lewati parameter (boleh berisi { } default)
        c = teks[i]
        if c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: break
        i += 1
    i = teks.index('{', i); mulai = i; d = 0; n = len(teks)
    while i < n:
        c = teks[i]
        if c in '\'"`':
            q = c; i += 1
            while i < n and teks[i] != q:
                if teks[i] == '\\': i += 1
                i += 1
        elif c == '/' and i + 1 < n and teks[i + 1] == '/':
            i = teks.index('\n', i)
        elif c == '/' and i + 1 < n and teks[i + 1] == '*':
            i = teks.index('*/', i) + 1
        elif c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return teks[mulai:i + 1]
        i += 1
    return teks[mulai:]


def jenis_data(potong):
    """Bentuk dokumen dari potongan teks sesudah `data:`."""
    p = potong.lstrip()
    if p.startswith('Object.assign({}, {') or p.startswith('{'):
        head = p[:160]
        if re.search(r"id:\s*(w\.idUnik\(\)|[a-zA-Z_.]+\s*\+\s*1\b|id\b|idBaru|idUnik|String\(w\.idUnik)", head) or 'idUnik' in head: return 'buat'
        return 'buat?'
    if p.startswith('Object.assign({}, '): return 'ubah'
    return 'buat?'


def pindai(sumber=None):
    fungsi = {}   # nama → {berkas, tulis: {(koleksi, bentuk)}, panggil: set()}
    for f in sorted(glob.glob(os.path.join(LAYAR, '*-logika.js'))):
        berkas = os.path.basename(f); teks = (sumber or {}).get('baru/js/layar/' + berkas) or open(f, encoding='utf-8').read()
        for m in re.finditer(r'(?:export\s+)?function\s+([A-Za-z_]\w*)\s*\(', teks):
            nama = m.group(1)
            try: b = badan(teks, m.start())
            except (ValueError, IndexError): continue
            tulis = set()
            for k in re.finditer(r"koleksi:\s*('(\w+)'|koleksiWadah\([^)]*\)|(\w+))", b):
                if k.group(2): kol = [k.group(2)]
                elif k.group(1).startswith('koleksiWadah'): kol = KOLEKSI_WADAH
                else: continue   # variabel: diurus lewat pemanggilan
                sesudah = b[k.end():k.end() + 400]; sebelum = b[max(0, k.start() - 120):k.start()]
                if re.match(r"\s*,\s*id:", sesudah) and 'data' not in sesudah[:30]:
                    bentuk = 'hapus' if re.search(r'hapus', sebelum + sesudah[:60]) or 'hapus' in b else 'hapus'
                else:
                    md = re.search(r'data:\s*', sesudah); bentuk = jenis_data(sesudah[md.end():]) if md else 'buat?'
                for kk in kol: tulis.add((kk, bentuk))
            if 'ubahKolom' in b:
                for k in re.finditer(r"koleksi:\s*'(\w+)',\s*id:[^}]*kolom:", b): tulis.add((k.group(1), 'kolom'))
            panggil = set(re.findall(r'\b([a-z]\w*)\s*\(', b)) - {nama}
            fungsi[nama] = {'berkas': berkas, 'tulis': tulis, 'panggil': panggil}
    # graf panggilan: gabung tulisan fungsi yang dipanggil (sampai tetap)
    ubah = True
    while ubah:
        ubah = False
        for nama, f in fungsi.items():
            for p in f['panggil']:
                if p in fungsi and not fungsi[p]['tulis'] <= f['tulis']:
                    f['tulis'] |= fungsi[p]['tulis']; ubah = True
    return {n: f for n, f in fungsi.items() if f['tulis'] and (n.startswith('susun') or n.startswith('simpan'))}


# ====================== PETA BACA: graf panggilan fungsi lintas berkas (nama unik se-bundel) ======================
JS = os.path.join(AKAR, 'baru', 'js')
LAYAR_UTAMA = ['ringkasan', 'stok', 'jual', 'pelanggan', 'harga', 'uang', 'laporan', 'menu']


def peta_koleksi():
    k = open(os.path.join(JS, 'data', 'koleksi.js'), encoding='utf-8').read()
    kol = dict((c, n) for n, c in re.findall(r"\{ nama: '(\w+)',\s*urut: '?\w*'?,\s*cache: '(\w+)'", k))
    t = open(os.path.join(JS, 'data', 'toko.js'), encoding='utf-8').read()
    ambil = {}
    for m in re.finditer(r'export function (ambil\w+)\(\)\s*\{\s*return (?:_cache\.(\w+)|(ambil\w+)\(\))', t):
        ambil[m.group(1)] = m.group(2) or ('@' + m.group(3))
    for a, c in list(ambil.items()):
        while c and c.startswith('@'): c = ambil.get(c[1:])
        ambil[a] = c
    ambil['ambilTitikKas'] = 'pengaturan'
    return kol, ambil


def fungsi_dari(teks):
    g = {}
    for m in re.finditer(r'(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_]\w*)\s*\(', teks):
        try: g.setdefault(m.group(1), badan(teks, m.start()))
        except (ValueError, IndexError): pass
    for m in re.finditer(r'(?:export\s+)?const\s+([A-Za-z_]\w*)\s*=\s*(?:async\s*)?\(?[^=;\n]*\)?\s*=>', teks):
        akhir = teks.find('\n', m.end()); akhir = len(teks) if akhir < 0 else akhir
        g.setdefault(m.group(1), teks[m.end():akhir])
    return g


def modul_ui(f):
    """Berkas layar (bukan *-logika.js) — nama fungsinya LOKAL (tiap layar punya `gambar` sendiri)."""
    b = os.path.basename(f); return os.path.dirname(f).endswith('layar') and not b.endswith('-logika.js')


def graf_fungsi():
    """Graf GLOBAL: logika, mesin, data, inti — nama unik se-bundel (bundel_baru menjamin satu lingkup)."""
    g = {}
    for f in glob.glob(os.path.join(JS, '**', '*.js'), recursive=True):
        if modul_ui(f): continue
        for n, t in fungsi_dari(open(f, encoding='utf-8').read()).items(): g.setdefault(n, t)
    return g


def impor_ui(f, kunjung=None):
    """Berkas layar + modul layar lain yang diimpornya (mis. jual.js → wadah-panel.js, adegan.js)."""
    kunjung = kunjung if kunjung is not None else []
    if f in kunjung or not os.path.exists(f): return kunjung
    kunjung.append(f)
    for m in re.finditer(r"from '\./([\w-]+\.js)'", open(f, encoding='utf-8').read()):
        g = os.path.join(os.path.dirname(f), m.group(1))
        if modul_ui(g): impor_ui(g, kunjung)
    return kunjung


def baca_dari(teks_awal, g, kol, ambil, lokal=None):
    lokal = lokal or {}; kunjung, antre, baca = set(), [teks_awal], set()
    while antre:
        t = antre.pop()
        for a in re.findall(r'\b(ambil\w+)\s*\(', t):
            if ambil.get(a): baca.add(kol.get(ambil[a], ambil[a]))
        for c in re.findall(r"cacheMentah\('(\w+)'\)", t): baca.add(kol.get(c, c))
        for n in set(re.findall(r'\b([A-Za-z_]\w*)\s*\(', t)):
            if n in kunjung: continue
            badan_n = lokal.get(n, g.get(n))
            if badan_n is not None: kunjung.add(n); antre.append(badan_n)
    return baca


def baca_per_layar():
    kol, ambil = peta_koleksi(); g = graf_fungsi(); out = {}
    for l in LAYAR_UTAMA:
        f = os.path.join(JS, 'layar', l + '.js')
        if not os.path.exists(f): continue
        berkas = impor_ui(f); teks = '\n'.join(open(x, encoding='utf-8').read() for x in berkas)
        out[l] = sorted(baca_dari(teks, g, kol, ambil, fungsi_dari(teks)))
    return out, sorted(kol.values())


# ====================== KIRIMAN BUKAN-OWNER: access call terburuk (putaran 23c, owner 24 Sep) ======================
# Tiap dokumen kiriman bukan-owner memeriksa aksesAkun sekali (1 get()) + 1 baris jejak kiriman → access call = dokumen + 1 (peta §7).
# Angka di bawah BUKAN deklarasi: dihitung dari susunNotaDokumen / susunSimpanAdukan / susunBayarBon / susunOrangBaru / susunStrukKeluar
# ASLI, dan tiap kiriman dilewatkan periksaKiriman ASLI (yang bukan-owner memang tidak boleh kirim → dilewati, bukan dihitung).
BATAS_CI = 18   # batas Firebase 20 per batch − sisa 2 (keputusan owner). Sengaja TIDAK dibaca dari akses.js: menaikkan batas di sana tidak melonggarkan CI.
MODUL_KIRIM = ['baru/js/data/koleksi.js', 'baru/js/data/kunci-periode.js', 'baru/js/mesin/pembantu.js', 'baru/js/data/toko.js', 'baru/js/layar/nama-tampil-logika.js', 'baru/js/mesin/modal-fifo.js', 'baru/js/mesin/beku.js', 'baru/js/inti/format.js', 'baru/js/data/akses.js', 'baru/js/layar/arsip-logika.js',
               'baru/js/layar/retur-logika.js', 'baru/js/layar/wadah-jual-logika.js', 'baru/js/layar/struk-logika.js', 'baru/js/layar/nego-logika.js', 'baru/js/layar/harga-tingkat-logika.js', 'baru/js/layar/faktur-logika.js', 'baru/js/layar/antar-logika.js', 'baru/js/layar/pesanan-logika.js', 'baru/js/layar/kg-liter-logika.js', 'baru/js/layar/jual-logika.js', 'baru/js/layar/wadah-bernama-logika.js', 'baru/js/layar/setengah-logika.js',
               'baru/js/layar/stok-adukan-logika.js', 'baru/js/layar/kelas-het-logika.js', 'baru/js/layar/pelanggan-logika.js', 'baru/js/layar/bon-logika.js',   # P5 (27 Nov 2026): kelas-het = pemeriksa oplos Adukan (modul daun)
               'baru/js/layar/titipan-logika.js',   # owner 21 Nov 2026: titipan dari tablet — Uang, papan Persetujuan & tutup hari memakainya
               'baru/js/layar/banding-catat-logika.js',   # paket Banding pemasok (owner 26 Nov 2026, rules v21): usul harga tawaran / acuan dari tablet
               'baru/js/layar/patuh-logika.js',   # paket Stok minus, label & kepatuhan (owner 26 Nov 2026, rules v22): tanda kalender kepatuhan dari tablet
               'baru/js/layar/bon-pemasok-logika.js', 'baru/js/layar/janji-logika.js',   # paket tanggal janji (owner 27 Nov 2026, rules v24): janji datang pesanan pemasok dari tablet
               'baru/js/layar/karung-bekas-logika.js',   # owner 15 Des 2026: karung bekas per merek & ukuran (adukan, wadah, rak, struk)
               'baru/js/layar/berat-asli-logika.js',   # Tahap 6 (owner 25 Nov 2026): berat asli karung per kedatangan (Jual, retur, Barang masuk)
               'baru/js/layar/rutin-logika.js',   # paket P6 (owner 27 Nov 2026, rules v25): centang daftar rutin dari tablet / HP staf (butir manual — sumber otomatisnya tidak dibundel)
               'baru/js/layar/arsip-foto-logika.js']   # paket P8 (owner 27 Nov 2026, rules v26): tanda foto nota kedatangan dari tablet Penjaga laci
SUMBER_UI = ['baru/js/layar/jual.js', 'baru/js/layar/stok.js', 'baru/js/data/firebase.js']
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'

SKENARIO_KIRIM = r"""
var hasil = { baris: [], salah: [], perBaris: {}, perHasil: 0 };
function salah(t) { hasil.salah.push(t); }
var W = { tanggal: '2026-09-24', jam: '10:00', kini: '2026-09-24T03:00:00.000Z', idUnik: (function () { var n = 5000; return function () { n += 1; return n; }; })() };
var KINI = new Date(Date.now());
var AKUN = { ben: keadaanAkun('ben.contoh@tokoberasmiqbal.web.app', 'uid-ben', { uid: 'uid-ben', nama: 'Ben Contoh', peran: 'ben', aktif: true }),
  karyawan: keadaanAkun('kry.contoh@tokoberasmiqbal.web.app', 'uid-kry', { uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true }) };
// KOTAK PASIR — angka & nama contoh, bukan data toko
pasok('pesanan', [{ id: 'ps1', namaPelanggan: 'Pembeli Contoh', status: 'dipesan', isi: 'contoh', nilai: 100000, tanggal: '2026-09-23' }]);
pasok('penjualan', [{ id: 11, trxId: 11, tanggal: '2026-09-20', jam: '09:00', caraBayar: 'Kredit', namaPelanggan: 'Pembeli Contoh', hargaTotal: 500000, jenis: 'karung', merkSumber: 'Angsa', totalKg: 50 }]);
pasok('batchMasuk', [{ id: 'b1', tanggal: '2026-09-01', merkList: [{ merk: 'Angsa', satuan: 'karung', beratKarung: 50, totalKg: 5000, subtotalHarga: 65000000, hargaPerKg: 13000 }] }]);
// audit 39b no. 22: penjaga menegakkan kisi SS2 — ukur dengan kisi PALING LONGGAR yang bisa disetel owner (semua tindakan yang dibuka server "boleh sendiri");
// yang membatasi = server (SERVER_BUKA) & bentuk dokumen. Kisi kosong {} sekarang berarti "tidak boleh apa pun" → semua kiriman dilewati.
var HAK_LONGGAR = {}; Object.keys(SERVER_BUKA).forEach(function (t) { HAK_LONGGAR[t] = 'sendiri'; });
function kirim(peran, dok) {   // → { ac } dihitung, atau { dilewati: alasan } kalau peran ini memang tidak boleh mengirimnya
  var D = dok.map(function (x) { var lama = x.koleksi === 'pesanan' ? ambilPesananDoc(String(x.data.id)) : null; return { koleksi: x.koleksi, data: x.data, ada: !!lama, lama: lama }; });   // B4: pesanan BARU (belum di cache) = create
  var r = periksaKiriman(AKUN[peran], D, [], HAK_LONGGAR);
  if (r.tolak && !/terlalu besar untuk satu kali kirim/.test(r.tolak)) return { dilewati: r.tolak };   // 39b no. 21: pagar umum apa pun kalimat ujungnya = DIHITUNG
  return { ac: D.length + 1, dok: D.length, ditolakPerangkat: !!r.tolak };
}
function catat(jenis, peran, rincian, k) { if (k.dilewati) return; hasil.baris.push({ jenis: jenis, peran: peran, rincian: rincian, ac: k.ac, dok: k.dok, ditolakPerangkat: k.ditolakPerangkat }); }

// ---- 1 · NOTA: dokumen per baris diukur per jenis baris (bentuk trx = bangunBaris), lalu nota terburuk di batas baris
var BARIS = {
  'literan berkantong': function () { return { jenis: 'literan', merkSumber: 'Angsa', namaProduk: 'Angsa', jumlahLiter: 5, totalKg: 4, kemasanLiteran: 'paperbag5l', jumlahKemasanLiteranDipakai: 1, hargaTotal: 70000, hargaSatuan: 14000, hargaAsli: 14000, jumlah: 5 }; },
  'repack, wadah ditanggung toko': function () { return { jenis: 'repacking', merkSumber: 'Angsa', namaProduk: 'Angsa', totalKg: 10, kemasanRepack: '5kg_kembangbmw', jumlahKemasanRepackDipakai: 2, hargaTotal: 140000, hargaSatuan: 14000, hargaAsli: 14000, jumlah: 10 }; },
  'wadah dijual': function () { return { jenis: 'wadah', jenisWadah: '5kg_kembangbmw', jumlahUnit: 3, namaProduk: 'Kantong', hargaTotal: 6000, hargaSatuan: 2000, hargaAsli: 2000, jumlah: 3 }; },
  'karung utuh': function () { return { jenis: 'karung', merkSumber: 'Angsa', jumlahKarung: 1, totalKg: 50, hargaTotal: 690000, hargaSatuan: 690000, hargaAsli: 690000, jumlah: 1 }; },
  'kemasan': function () { return { jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 1, totalKg: 5, hargaTotal: 72000, hargaSatuan: 72000, hargaAsli: 72000, jumlah: 1 }; },
  // putaran 27 (Bagian 4): ½ karung — 1 × 25 kg dipecah dari kemasan 50 kg di kiriman yang sama (produksi pemecah + baris nota; harga 25 kg sudah di katalog)
  '½ karung dari kemasan 50 kg': function () { return { jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 25, jumlahUnit: 1, totalKg: 25, setengahDari: 'Kembang|50', hargaTotal: 360000, hargaSatuan: 360000, hargaAsli: 360000, jumlah: 1 }; }
};
pasok('produksiKemasan', [{ id: 'pk50', tanggal: '2026-09-20', namaProduk: 'Kembang', ukuranKemasan: 50, jumlahUnit: 60, hppPerUnit: 690000, merkSumber: 'Angsa', kgDipakai: 3000, sumberList: [{ merk: 'Angsa', kg: 3000 }] }]);
pasok('katalogHargaKemasan', [{ id: 'kembang_25kg', merk: 'Kembang', ukuran: 25, hargaPerUnit: 360000 }, { id: 'kembang_50kg', merk: 'Kembang', ukuran: 50, hargaPerUnit: 720000 }]);
function keranjang(jenis, n) { var k = []; for (var i = 0; i < n; i++) k.push({ id: 'b' + i, trx: BARIS[jenis]() }); return k; }
var CARA = { 'tunai': { cara: 'Tunai', uang: 1e9 }, 'QRIS': { cara: 'QRIS', uang: 0 }, 'bon': { cara: 'Kredit', uang: 0 }, 'bayar sebagian (sisa jadi bon)': { cara: 'Tunai', uang: 1000 } };
var NB = BATAS_BARIS_NOTA_STAF;
Object.keys(BARIS).forEach(function (j) { hasil.perBaris[j] = susunNotaDokumen({ keranjang: keranjang(j, 1), pelanggan: 'Pembeli Contoh', cara: 'Tunai', uang: 1e9, potongan: 0 }, W).dokumen.length; });
['ben', 'karyawan'].forEach(function (p) {
  Object.keys(BARIS).forEach(function (j) { Object.keys(CARA).forEach(function (c) { [false, true].forEach(function (ps) {
    var s = { keranjang: keranjang(j, NB), pelanggan: 'Pembeli Contoh', cara: CARA[c].cara, uang: CARA[c].uang, potongan: 0, pesananId: ps ? 'ps1' : null, batasBaris: NB };
    catat('nota', p, NB + ' baris ' + j + ' · ' + c + (ps ? ' · dari pesanan' : ''), kirim(p, susunNotaDokumen(s, W).dokumen));
  }); }); });
});
// paket 9 Des (owner 9 Des 2026): karung yang liter BONUS-nya diberi kantong toko = 2 dokumen per baris (penjualan + pakai kantong id+1), sama dengan literan
// berkantong (dokumen.push yang SAMA — bukan jenis baris baru di BARIS). Bonus staf bertanda DISETUJUI owner (persetujuan sekali pakai), supaya yang diukur
// jumlah dokumennya, bukan jatah nego. Kantong DIJUAL = baris wadah sendiri (sudah diukur sebagai "wadah dijual").
var KARUNG_KANTONG = function () { return Object.assign(BARIS['karung utuh'](), { beratKarungAcuan: 50, bonusLiter: 5, bonusKg: 4.1, totalKg: 54.1, hppTotalSaatJual: 600000, bonusStatus: 'disetujui', bonusSetujuId: 'st-contoh', bonusNilai: 56580,
  kemasanLiteran: 'paperbag5l', jumlahKemasanLiteranDipakai: 1, biayaKemasanLiteran: 305, kantongDipilih: true, biayaKantongOtomatis: 305 }); };   // owner 10 Des: bonus disetujui = kantong otomatis (patokan ditulis bangunBaris)
var nKK = susunNotaDokumen({ keranjang: [{ id: 'kk0', trx: KARUNG_KANTONG() }], pelanggan: 'Pembeli Contoh', cara: 'Tunai', uang: 1e9, potongan: 0 }, W).dokumen.length;
if (nKK !== hasil.perBaris['literan berkantong']) salah('karung + liter bonus berkantong menulis ' + nKK + ' dokumen per baris, literan berkantong ' + hasil.perBaris['literan berkantong']);
['ben', 'karyawan'].forEach(function (p) { Object.keys(CARA).forEach(function (c) { [false, true].forEach(function (ps) {
  var k = []; for (var i = 0; i < NB; i++) k.push({ id: 'kk' + i, trx: KARUNG_KANTONG() });
  var s = { keranjang: k, pelanggan: 'Pembeli Contoh', cara: CARA[c].cara, uang: CARA[c].uang, potongan: 0, pesananId: ps ? 'ps1' : null, batasBaris: NB };
  var kk = kirim(p, susunNotaDokumen(s, W).dokumen); if (c === 'tunai' && kk.dilewati) salah('nota ' + NB + ' baris karung + liter bonus berkantong (' + p + ') tidak terukur: ' + kk.dilewati);
  catat('nota', p, NB + ' baris karung + liter bonus berkantong · ' + c + (ps ? ' · dari pesanan' : ''), kk);
}); }); });
// penjaga baris: tepat di batas masih muat, satu lebih → ditolak dengan kalimatnya (di tambah-baris DAN saat nota dicatat)
var sLebih = { keranjang: keranjang('literan berkantong', NB + 1), pelanggan: 'Pembeli Contoh', cara: 'Tunai', uang: 1e9, potongan: 0, batasBaris: NB };
if (alasanBatasBaris({ batasBaris: NB }, NB) !== '') salah('nota ' + NB + ' baris ditolak padahal masih di batas');
if (!/paling banyak \d+ baris/.test(alasanBatasBaris({ batasBaris: NB }, NB + 1))) salah('nota ' + (NB + 1) + ' baris TIDAK ditolak penjaga baris');
if (alasanTolak(sLebih) !== alasanBatasBaris(sLebih, NB + 1)) salah('alasanTolak tidak memakai penjaga baris (nota ' + (NB + 1) + ' baris lolos saat dicatat): ' + alasanTolak(sLebih));
if (alasanBatasBaris({ batasBaris: 0 }, 99) !== '') salah('owner (batas 0) ikut dibatasi');
// tukar (retur + karantina) bukan kiriman bukan-owner: server tidak memberi create retur
var kt = kirim('ben', susunNotaDokumen({ keranjang: keranjang('karung utuh', 1), pelanggan: 'Pembeli Contoh', cara: 'Tunai', uang: 1e9, potongan: 0 }, W).dokumen.concat([{ koleksi: 'retur', data: { id: 77 } }]));
if (!kt.dilewati) salah('nota tukar (ada retur) dihitung sebagai kiriman bukan-owner — server tidak membukanya');

// ---- 2 · ADUKAN: h hasil berkantong di batas hasil
var NH = BATAS_HASIL_ADUKAN_STAF; var YAKIN = { bahan: true, kemasan: true, kantongKosong: true, kantong: true, susut: true };
function drafAduk(n, batas) { var hs = []; for (var i = 0; i < n; i++) hs.push({ nama: 'Hasil Contoh ' + i, ukuran: '5', unit: '2', kantongJenis: '5kg_kembangbmw', kantongJumlah: '2' });
  return { tanggal: '2026-09-24', bahan: [{ merk: 'Angsa', kg: String(n * 10) }], bahanKemasan: [], hasil: hs, upah: '0', batasHasil: batas }; }
var a1 = susunSimpanAdukan(drafAduk(1, NH), W, YAKIN); hasil.perHasil = a1.dokumen ? a1.dokumen.length : -1; if (!a1.dokumen) salah('adukan 1 hasil ditolak: ' + a1.tolak);
['ben', 'karyawan'].forEach(function (p) { var a = susunSimpanAdukan(drafAduk(NH, NH), W, YAKIN); if (!a.dokumen) { salah('adukan ' + NH + ' hasil ditolak: ' + a.tolak); return; }
  catat('adukan', p, NH + ' baris hasil, semua berkantong', kirim(p, a.dokumen)); });
var aL = susunSimpanAdukan(drafAduk(NH + 1, NH), W, YAKIN);
if (!/paling banyak \d+ baris hasil/.test(aL.tolak || '')) salah('adukan ' + (NH + 1) + ' hasil TIDAK ditolak penjaga hasil');
if (!susunSimpanAdukan(drafAduk(NH + 1, 0), W, YAKIN).dokumen) salah('owner (batas 0) ikut dibatasi di adukan');
// belah kemasan (owner 10 Des 2026): kemasan jadi yang DIBONGKAR berkantong → + 1 dokumen kantong lama 'kembali' per baris kemasan. Terburuk = hasil berkantong di batas
// hasil + kantong kembali sampai batas dokumen sekali kirim (batasDok = batasDokumenKirim akun); lebih dari itu DITOLAK logika sebelum dikirim.
pasok('produksiKemasan', [{ id: 'pk1', tanggal: '2026-09-20', namaProduk: 'Kemasan Contoh', ukuranKemasan: 10, jumlahUnit: 20, hppPerUnit: 130000, kantongJenis: '10kg_kembang', kantongJumlah: 20, batchProduksi: 'pk1', barisKe: 1, jumlahBaris: 1 }]);
pasok('stokBahanKemasan', [{ id: 'kk1', tanggal: '2026-09-01', jenis: '10kg_kembang', tipe: 'beli', jumlah: 100, hargaTotal: 180000 }]);
function drafBelahAduk(nHasil, nBongkar, akun) { var d = drafAduk(nHasil, batasHasilAdukan(akun)); d.bahan = []; d.bahanKemasan = []; for (var q = 0; q < nBongkar; q++) d.bahanKemasan.push({ kunci: 'Kemasan Contoh|10', unit: '1' });
  return Object.assign(d, { batasDok: batasDokumenKirim(akun) }); }
['ben', 'karyawan'].forEach(function (p) {
  var nb = Math.max(1, batasDokumenKirim(AKUN[p]) - NH * 2); var a = susunSimpanAdukan(drafBelahAduk(NH, nb, AKUN[p]), W, YAKIN);
  if (!a.dokumen) { salah('adukan bongkar kemasan ' + NH + ' hasil + ' + nb + ' kantong kembali ditolak: ' + a.tolak); return; }
  if (!a.dokumen.some(function (x) { return x.koleksi === 'stokBahanKemasan' && x.data.tipe === 'kembali'; })) salah('adukan bongkar kemasan tanpa dokumen kantong kembali — skenario tidak mengukur belah kemasan');
  catat('adukan', p, NH + ' hasil berkantong + ' + nb + ' kemasan dibongkar (kantong lama kembali)', kirim(p, a.dokumen));
  var lewat = susunSimpanAdukan(drafBelahAduk(NH, nb + 1, AKUN[p]), W, YAKIN);
  if (!/batas sekali kirim/.test(lewat.tolak || '')) salah('adukan ' + (NH * 2 + nb + 1) + ' dokumen (kantong kembali) TIDAK ditolak penjaga batas dokumen adukan: ' + (lewat.tolak || 'tersusun'));
});
pasok('produksiKemasan', []); pasok('stokBahanKemasan', []);

// ---- 3 · kiriman satu dokumen
['ben', 'karyawan'].forEach(function (p) {
  var bb = susunBayarBon(KINI, 'pembeli contoh', '100.000', 'Tunai', '', '', W); if (bb.tolak) salah('terima bon ditolak: ' + bb.tolak); else catat('terima bon', p, 'satu pembayaran', kirim(p, bb.dokumen));
  var ob = susunOrangBaru(KINI, 'Orang Baru Contoh', W); if (ob.tolak) salah('pelanggan baru ditolak: ' + ob.tolak); else catat('pelanggan baru', p, 'satu kartu', kirim(p, ob.dokumen));
  catat('struk', p, 'satu struk cetak/WA', kirim(p, [susunStrukKeluar({ trxId: 11, nama: 'Pembeli Contoh', total: 70000 }, 'cetak', W, '')]));
});

// ---- 5 · ISI ULANG & CEK WADAH (putaran 39, rules v5): wadah aktif contoh — ½ karung dari tumpukan (buku karung belakang lahir + 2 pindah buku + karung + takar),
//        takaran kg dari karung yang sudah terbuka (takar + 1 pindah), cek tutup toko "dikosongkan" (sisihkan semua + cek) dan "lupa isi ulang" (1 cek)
pasok('wadahLiteran', [{ id: 9001, tanggal: '2026-09-01', jam: '07:00', tipe: 'atur', penuhKg: 50, puncakKg: 60, isiUlangKg: 10, takarKg: 1.8, daftar: ['Angsa'] },
  { id: 9002, tanggal: '2026-09-20', jam: '08:00', tipe: 'isi', wadah: 'Angsa', isiKg: 0, stokWadah: 'Wadah Angsa', pindahAwal: true }]);
pasok('batchMasuk', [{ id: 'b1', tanggal: '2026-09-01', merkList: [{ merk: 'Angsa', satuan: 'karung', beratKarung: 50, totalKg: 5000, subtotalHarga: 65000000, hargaPerKg: 13000 }] },
  { id: 'b2', tanggal: '2026-09-20', jam: '08:00', pemasok: 'LAHIR BUKU', caraBayar: 'tunai', biayaBongkar: 0, stokAwal: true, lahirBuku: true, merkList: [{ id: '1', merk: 'Wadah Angsa', satuan: 'lahir', beratKarung: 0, jumlahKarung: 0, totalKg: 0, hargaPerKg: 0, subtotalHarga: 0, stokWadah: 'Angsa' }] }]);
['ben', 'karyawan'].forEach(function (p) {
  var iu = wbSusunIsiUlangTiga('Angsa', 'Angsa', { jenis: 'setengah' }, W, null, {});
  if (iu.tolak) salah('isi ulang ½ karung ditolak: ' + iu.tolak); else catat('isi ulang wadah', p, '½ karung dari tumpukan: karung belakang lahir + 2 pindah buku + karung + takar', kirim(p, iu.dokumen));
  var iu2 = denganCacheSementara(iu.dokumen || [], function () { return wbSusunIsiUlangTiga('Angsa', 'Angsa', { jenis: 'kg', kg: '3,5' }, W, null, {}); });
  if (iu2.tolak) salah('isi ulang kg ditolak: ' + iu2.tolak); else catat('isi ulang wadah', p, '3,5 kg dari karung yang sudah terbuka: takar + 1 pindah buku', kirim(p, iu2.dokumen));
  var ck = denganCacheSementara(iu.dokumen || [], function () { return wbSusunCek('Angsa', 'kosong', W); });
  if (ck.tolak) salah('cek dikosongkan ditolak: ' + ck.tolak); else catat('isi ulang wadah', p, 'cek tutup toko: dikosongkan = sisihkan semua ke karung wadah + cek', kirim(p, ck.dokumen));
  var ck2 = wbSusunCek('Angsa', 'lupa', W); if (ck2.tolak) salah('cek lupa ditolak: ' + ck2.tolak); else catat('isi ulang wadah', p, 'cek tutup toko: lupa isi ulang (satu catatan)', kirim(p, ck2.dokumen));
  // rules v5 hanya membuka tipe takar / karung / karungIsi / cek dan batch LAHIR BUKU 0 kg — aturan wadah, titik samakan isi, dan kedatangan sungguhan tetap ditolak di perangkat
  if (!kirim(p, [{ koleksi: 'wadahLiteran', data: { id: 9101, tanggal: W.tanggal, jam: W.jam, tipe: 'atur', daftar: ['Angsa'] } }]).dilewati) salah('aturan wadah oleh ' + p + ' lolos penjaga perangkat');
  if (!kirim(p, [{ koleksi: 'wadahLiteran', data: { id: 9102, tanggal: W.tanggal, jam: W.jam, tipe: 'isi', wadah: 'Angsa', isiKg: 50 } }]).dilewati) salah('titik samakan isi oleh ' + p + ' lolos penjaga perangkat');
  if (!kirim(p, [{ koleksi: 'batchMasuk', data: { id: 9103, tanggal: W.tanggal, jam: W.jam, pemasok: 'LAHIR BUKU', stokAwal: true, lahirBuku: true, biayaBongkar: 0, merkList: [{ merk: 'Angsa', satuan: 'karung', totalKg: 50, subtotalHarga: 650000 }] } }]).dilewati) salah('batch lahir berisi kg oleh ' + p + ' lolos penjaga perangkat');
});

// ---- 6 · 39b no. 21: penjaga sekali kirim menghitung DOKUMEN, bukan baris / merek. Literan dari wadah campuran BELUM aktif = satu baris penjualan per
//        merek asal; isian − / + takar di wadah AKTIF = per merek (karung belakang baru) lahir buku + pindah buku + karung, lalu takar + pindah buku.
var M6 = ['Bebek', 'Camar', 'Dara', 'Elang', 'Fajar', 'Gagak']; var KOMP = {}; M6.forEach(function (m) { KOMP[m] = 9; });   // merek contoh yang belum dipakai skenario di atas
pasok('batchMasuk', [{ id: 'b1', tanggal: '2026-09-01', merkList: [{ merk: 'Angsa', satuan: 'karung', beratKarung: 50, totalKg: 5000, subtotalHarga: 65000000, hargaPerKg: 13000 }]
    .concat(M6.map(function (m, i) { return { id: String(i + 2), merk: m, satuan: 'karung', beratKarung: 50, totalKg: 500, subtotalHarga: 6500000, hargaPerKg: 13000 }; })) },
  { id: 'b2', tanggal: '2026-09-20', jam: '08:00', pemasok: 'LAHIR BUKU', caraBayar: 'tunai', biayaBongkar: 0, stokAwal: true, lahirBuku: true, merkList: [{ id: '1', merk: 'Wadah Enam Aktif', satuan: 'lahir', beratKarung: 0, jumlahKarung: 0, totalKg: 0, hargaPerKg: 0, subtotalHarga: 0, stokWadah: 'Enam Aktif' }] }]);
pasok('wadahLiteran', [{ id: 9201, tanggal: '2026-09-01', jam: '07:00', tipe: 'atur', penuhKg: 50, puncakKg: 60, isiUlangKg: 10, takarKg: 1.8, daftar: ['Campur Enam', 'Enam Aktif'] },
  { id: 9202, tanggal: '2026-09-20', jam: '08:00', tipe: 'isi', wadah: 'Campur Enam', isiKg: 54, komposisi: KOMP },
  { id: 9203, tanggal: '2026-09-20', jam: '08:00', tipe: 'isi', wadah: 'Enam Aktif', isiKg: 0, stokWadah: 'Wadah Enam Aktif', pindahAwal: true }]);
pasok('katalogHargaLiteran', [{ id: 'Campur Enam', merk: 'Campur Enam', hargaPerLiter: 12500 }]);
['ben', 'karyawan'].forEach(function (p) { var BD = batasDokumenKirim(AKUN[p]);
  Object.keys(CARA).forEach(function (c) { [false, true].forEach(function (ps) {
    var s = Object.assign(keadaanAwal(), { sekarang: KINI, pelanggan: 'Pembeli Contoh', cara: CARA[c].cara, uang: CARA[c].uang, potongan: 0, pesananId: ps ? 'ps1' : null, batasBaris: NB, batasDok: BD });
    var chip = susunRak(s).literan.find(function (x) { return x.kunci === 'Campur Enam'; }); if (!chip) { salah('chip literan wadah Campur Enam tidak ada'); return; }
    var tolakTambah = '';
    for (var i = 0; i < NB && !tolakTambah; i++) { var r = masukkan(Object.assign({}, s, { pilih: chip }), 1); if (r.keranjang) s = Object.assign({}, s, { keranjang: r.keranjang, urutBaris: r.urutBaris }); else tolakTambah = r.kabar || ''; }
    if (!s.keranjang.length) { salah('nota literan wadah campuran: baris pertama sudah ditolak (' + p + ' · ' + c + '): ' + tolakTambah); return; }
    if (!/^Nota ini jadi \d+ catatan sekali kirim/.test(tolakTambah)) salah('nota literan wadah campuran 6 merek (' + p + ' · ' + c + '): ' + (tolakTambah ? 'baris ke-' + (s.keranjang.length + 1) + ' ditolak dengan kalimat lain: ' + tolakTambah : s.keranjang.length + ' baris masuk tanpa ditolak penjaga dokumen'));
    catat('nota', p, s.keranjang.length + ' baris literan wadah campuran 6 merek' + (tolakTambah ? ' (baris berikutnya ditolak layar)' : ' (TANPA penolakan layar)') + ' · ' + c + (ps ? ' · dari pesanan' : ''), kirim(p, susunNotaDokumen(s, W).dokumen));
    // keranjang yang membesar SESUDAH ditambah (antrean / ulangi nota): saat dicatat juga tertangkap, kalimatnya kalimat nota
    var sL = Object.assign({}, s, { keranjang: s.keranjang.concat([{ id: 'bx', trx: s.keranjang[0].trx }]) });
    if (!/^Nota ini jadi \d+ catatan sekali kirim/.test(alasanTolak(sL))) salah('alasanTolak tidak memakai penjaga dokumen (' + p + ' · ' + c + '): ' + alasanTolak(sL));
  }); });
  var sT = { keranjang: [], antrean: [], batasDok: BD }; var isi = function (n) { return M6.slice(0, n).map(function (m) { return { merk: m, takar: 1 }; }); };
  var T6 = susunTakarWadah('Enam Aktif', isi(6), W, sT, {});
  if (!/^Isian ini jadi \d+ catatan sekali kirim/.test(T6.tolak || '')) salah('isian − / + takar 6 merek (karung belakang baru semua) tidak ditolak penjaga dokumen (' + p + '): ' + (T6.tolak || (T6.dokumen || []).length + ' dokumen'));
  var T5 = susunTakarWadah('Enam Aktif', isi(5), W, sT, {});
  // tinjauan 30 Sep (c): buku satu merek KURANG (perlu ditandai) — 6 merek (lewat batas) → kalimat batas, TIDAK ditanya tandai dulu; 5 merek (muat) → tetap ditanya
  var BM0 = JSON.parse(JSON.stringify(cacheMentah('batch')));
  pasok('batchMasuk', BM0.map(function (b) { return Object.assign({}, b, { merkList: (b.merkList || []).map(function (m) { return m.merk === 'Bebek' ? Object.assign({}, m, { totalKg: 20, subtotalHarga: 260000 }) : m; }) }); }));
  var K6 = susunTakarWadah('Enam Aktif', isi(6), W, sT, {}), K5 = susunTakarWadah('Enam Aktif', isi(5), W, sT, {});
  pasok('batchMasuk', BM0);
  if (!/^Isian ini jadi \d+ catatan sekali kirim/.test(K6.tolak || '') || K6.perluTandai) salah('tinjauan 30 Sep (c): buku Bebek kurang + 6 merek (lewat batas) → wajib kalimat batas tanpa pertanyaan tandai (' + p + '): ' + JSON.stringify([K6.tolak, !!K6.perluTandai]));
  if (!K5.perluTandai || !/Bebek/.test(K5.tolak || '')) salah('tinjauan 30 Sep (c): buku Bebek kurang + 5 merek (muat) → tetap ditanya tandai dulu (' + p + '): ' + JSON.stringify([K5.tolak, !!K5.perluTandai]));
  if (T5.tolak) salah('isian − / + takar 5 merek ditolak (' + p + '): ' + T5.tolak); else catat('isi ulang wadah', p, '− / + takar 5 merek, karung belakang baru semua: 5 × (lahir + pindah + karung) + takar + pindah', kirim(p, T5.dokumen));
  var TO = susunTakarWadah('Enam Aktif', isi(6), W, { keranjang: [], antrean: [], batasDok: batasDokumenKirim(keadaanAkun('owner@tokoberasmiqbal.web.app', 'uid-owner', null)) }, {});
  if (!TO.dokumen || TO.dokumen.length <= BD) salah('isian takar owner (tanpa batas) 6 merek ditolak / tidak lagi melewati batas — skenario basi: ' + (TO.tolak || (TO.dokumen || []).length));
  else { var PO = periksaKiriman(AKUN[p], TO.dokumen.map(function (d) { return { koleksi: d.koleksi, data: d.data, ada: false }; }), [], {});
    if (!/terlalu besar untuk satu kali kirim/.test(PO.tolak || '') || /nota/.test(PO.tolak)) salah('pagar umum menolak kiriman bukan nota dengan kalimat nota / tidak menolak: ' + PO.tolak); }
});

// ---- 7 · B3 (owner 18 Nov 2026, rules v10): nota DIANTAR = nota + surat jalan dalam SATU kiriman (ben — bikin surat jalan); tanda terima pengantar = surat jalan
//        diubah (kolom tandai) + pelunasan bayar di tempat (ben & karyawan — terima antar)
['ben', 'karyawan'].forEach(function (p) { var BD = batasDokumenKirim(AKUN[p]);
  var sA = Object.assign(keadaanAwal(), { sekarang: KINI, pelanggan: 'Pembeli Contoh', cara: 'Kredit', uang: 0, potongan: 0, batasBaris: NB, batasDok: BD, keranjang: keranjang('kemasan', 1),
    antar: { alamat: 'contoh', ongkir: '5000', pengantar: 'Ben', kendaraan: '', cod: true, catatan: '' } });
  var NA = susunNotaDokumen(sA, W); catat('antar', p, 'nota diantar, bayar di tempat: 1 baris + surat jalan', kirim(p, NA.dokumen));
  var sjA = NA.dokumen.filter(function (x) { return x.koleksi === 'suratJalan'; })[0].data;
  var TA = ajSusunTerima(sjA, { ttdId: 'T1', uang: String(sjA.tagihRp), caraUang: 'Tunai' }, W); if (TA.tolak) { salah('tanda terima ditolak: ' + TA.tolak); return; }
  var DA = TA.dokumen.map(function (x) { var ada = x.koleksi === 'suratJalan'; return { koleksi: x.koleksi, data: x.data, ada: ada, lama: ada ? sjA : null }; });
  var rA = periksaKiriman(AKUN[p], DA, [], HAK_LONGGAR);
  catat('terima antar', p, 'tanda terima: surat jalan diterima + pelunasan bayar di tempat', rA.tolak ? { dilewati: rA.tolak } : { ac: DA.length + 1, dok: DA.length, ditolakPerangkat: false });
});

// ---- 8 · B4 (owner 18 Nov 2026, rules v11): pesanan dari tablet — pesanan baru + jadwal rutin dalam SATU kiriman (ben), uang muka = 1 pelunasan bon, batal
//        ber-DP jadi saldo = 1 pesanan diubah (ben — tindakan pesanan; karyawan tidak boleh)
['ben', 'karyawan'].forEach(function (p) {
  var BR = [{ jalur: 'kemasan', kunci: 'Contoh|5', ukuranKg: 5, nama: 'Contoh 5 kg', jumlah: 2, satuan: 'kemasan', kg: 10 }];
  var RP1 = poSusunPesanan(Object.assign(poDrafBaru('Pembeli Contoh'), { baris: BR, tanggalKirim: W.tanggal, jadwal: { nyala: true, ulang: 'mingguan', hari: 1 } }), W, {});
  if (RP1.tolak) { salah('pesanan contoh ditolak: ' + RP1.tolak); return; }
  catat('pesanan', p, 'pesanan baru + jadwal rutin (satu kiriman)', kirim(p, RP1.dokumen));
  var PS1 = RP1.dokumen[0].data; pasok('pesanan', [PS1]);
  var DP1 = poSusunUangMuka(PS1, '100000', 'Tunai', W); catat('pesanan', p, 'uang muka: 1 pelunasan bon ber-untukPesanan', kirim(p, DP1.dokumen));
  var BT1 = poSusunBatal(PS1, 'saldo', '', W, { owner: false }); var DB1 = BT1.dokumen.map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: true, lama: PS1 }; });
  var rB = periksaKiriman(AKUN[p], DB1, [], HAK_LONGGAR);
  catat('pesanan', p, 'batal pesanan (uang muka jadi saldo): 1 pesanan diubah', rB.tolak ? { dilewati: rB.tolak } : { ac: DB1.length + 1, dok: DB1.length, ditolakPerangkat: false });
  pasok('pesanan', []);
});

// ---- 9 · paket ③ (owner 22 Nov 2026, rules v15): barang masuk dari tablet — kedatangan bon + titipan upah bongkar + titipan bayar supir + kabar owner dalam
//        SATU kiriman (Penjaga laci — tindakan kedatangan; titipan = kisi uangKeluar "minta owner"); karyawan tidak boleh
['ben', 'karyawan'].forEach(function (p) {
  var u = AKUN[p].uid; var bm = { id: 'bm-peta', tanggal: W.tanggal, jam: W.jam, pemasok: 'Pemasok Contoh', caraBayar: 'utang', biayaBongkar: 0, dariTablet: true,
    merkList: [{ id: '1', merk: 'Contoh', satuan: 'karung', jumlahKarung: 60, beratKarung: 50, totalKg: 3000, hargaPerKg: 12000, subtotalHarga: 36000000 }] };
  var tt = function (id, jenis, d) { return { koleksi: 'persetujuan', data: Object.assign({ id: id, tindakan: 'uangKeluar', status: 'menunggu', jenis: jenis, nominal: 50000, teks: 'x', dariTempat: 'laci', mintaUid: u, tanggal: W.tanggal, jam: W.jam }, d) }; };
  var DM = [{ koleksi: 'batchMasuk', data: bm }, tt('tb-peta', 'bongkar', { batchId: 'bm-peta', pemasok: 'Pemasok Contoh' }), tt('ts-peta', 'bayarBon', { batchId: 'bm-peta', pemasok: 'Pemasok Contoh' }),
    { koleksi: 'persetujuan', data: { id: 'kb-peta', tindakan: 'barangMasuk', status: 'menunggu', batchId: 'bm-peta', teks: 'x', mintaUid: u, tanggal: W.tanggal, jam: W.jam } }].map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; });
  var rM = periksaKiriman(AKUN[p], DM, [], Object.assign({}, HAK_LONGGAR, { uangKeluar: 'owner' }));
  catat('barang masuk', p, 'kedatangan tablet (bon) + titipan upah bongkar + titipan bayar supir + kabar owner', rM.tolak ? { dilewati: rM.tolak } : { ac: DM.length + 1, dok: DM.length, ditolakPerangkat: false });
  // Tahap 5 (owner 26 Nov 2026): kedatangan tablet TERBESAR — + 8 (= MT_BATAS.kemasan, dijaga uji_masuk_tablet) baris kemasan jadi (satu beli-jadi per baris) + titipan ongkos kirim
  var nK = 8; var bm2 = JSON.parse(JSON.stringify(bm)); bm2.id = 'bm-peta2'; var jadi = [];
  for (var q = 0; q < nK; q++) { bm2.merkList.push({ id: String(q + 2), merk: 'Kemasan ' + q, satuan: 'bal', bentuk: 'bal', kemasanJadi: true, ukuranBag: 5, jumlahBal: 10, isiPerBal: 1, jumlahPcs: 10, totalKg: 50, hargaPerBal: 70000, hargaPerKg: 14000, subtotalHarga: 700000 });
    jadi.push({ koleksi: 'produksiKemasan', data: { id: 'pk-peta' + q, tanggal: W.tanggal, jam: W.jam, namaProduk: 'Kemasan ' + q, ukuranKemasan: 5, jumlahUnit: 10, hppPerUnit: 70000, modalPerUnit: 70000, merkSumber: 'BELI JADI', kgDipakai: 0, kantongJumlah: 0, beliJadi: true, dariBatch: 'bm-peta2' } }); }
  var DM2 = [{ koleksi: 'batchMasuk', data: bm2 }].concat(jadi).concat([tt('tb-peta2', 'bongkar', { batchId: 'bm-peta2', pemasok: 'Pemasok Contoh' }), tt('to-peta2', 'bongkar', { batchId: 'bm-peta2', pemasok: 'Pemasok Contoh', ongkir: true }), tt('ts-peta2', 'bayarBon', { batchId: 'bm-peta2', pemasok: 'Pemasok Contoh' }),
    { koleksi: 'persetujuan', data: { id: 'kb-peta2', tindakan: 'barangMasuk', status: 'menunggu', batchId: 'bm-peta2', teks: 'x', mintaUid: u, tanggal: W.tanggal, jam: W.jam } }]).map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: false, lama: null }; });
  var rM2 = periksaKiriman(AKUN[p], DM2, [], Object.assign({}, HAK_LONGGAR, { uangKeluar: 'owner' }));
  catat('barang masuk', p, 'kedatangan tablet + ' + nK + ' baris kemasan jadi (beli-jadi) + titipan bongkar, ongkos kirim & bayar supir + kabar owner', rM2.tolak ? { dilewati: rM2.tolak } : { ac: DM2.length + 1, dok: DM2.length, ditolakPerangkat: false });
  // Tahap 5: usul untuk kedatangan tersimpan = satu kabar barang masuk berkolom usul
  var DU = [{ koleksi: 'persetujuan', data: { id: 'us-peta', tindakan: 'barangMasuk', status: 'menunggu', batchId: 'bm-peta', teks: 'x', usul: { jenis: 'koreksi', teks: 'contoh' }, mintaUid: u, tanggal: W.tanggal, jam: W.jam }, ada: false, lama: null }];
  var rU = periksaKiriman(AKUN[p], DU, [], Object.assign({}, HAK_LONGGAR, { uangKeluar: 'owner' }));
  catat('barang masuk', p, 'usul untuk kedatangan tersimpan (kabar barang masuk berkolom usul)', rU.tolak ? { dilewati: rU.tolak } : { ac: DU.length + 1, dok: DU.length, ditolakPerangkat: false });
});

// ---- 10 · paket Banding pemasok (owner 26 Nov 2026, rules v21 stafUsulBanding): usul harga tawaran / acuan dari tablet = SATU persetujuan menunggu
//        (Penjaga laci; karyawan ditolak perangkat & server). Catatan bandingnya ditulis owner saat menyetujui — bukan kiriman staf.
['ben', 'karyawan'].forEach(function (p) {
  var ak = { uid: p === 'ben' ? 'uid-ben' : 'uid-kry', nama: p === 'ben' ? 'Ben Contoh' : 'Karyawan Contoh', peran: p };
  var UT = bcSusunUsul('tawaran', { pemasok: 'Pemasok Contoh', kelas: 'Kelas Contoh', hargaPerKg: '12900', sampaiToko: true }, ak, W);
  var UA = bcSusunUsul('acuan', { sumber: 'Panel Harga Bapanas', tingkat: 'grosir', mutu: 'medium', hargaPerKg: '13100' }, ak, W);
  if (UT.tolak || UA.tolak) { salah('usul banding contoh ditolak: ' + (UT.tolak || UA.tolak)); return; }
  catat('usul banding', p, 'usul harga tawaran pemasok (satu persetujuan menunggu)', kirim(p, UT.dokumen));
  catat('usul banding', p, 'usul harga acuan resmi (satu persetujuan menunggu)', kirim(p, UA.dokumen));
  if (p === 'karyawan' && !kirim(p, UT.dokumen).dilewati) salah('perangkat karyawan meloloskan usul harga banding — rules v21 hanya Penjaga laci');
  if (p === 'ben' && kirim(p, UT.dokumen).dilewati) salah('perangkat Penjaga laci menolak usul harga banding yang sah: ' + kirim(p, UT.dokumen).dilewati);
});

// ---- 11 · paket Stok minus, label & kepatuhan (owner 26 Nov 2026, rules v22 stafCekPatuh): tanda "sudah dikerjakan" kalender kepatuhan dari tablet = SATU
//        dokumen kepatuhanCek atas nama penulisnya (Penjaga laci; karyawan ditolak perangkat & server). Setelan kalender ditulis owner — bukan kiriman staf.
['ben', 'karyawan'].forEach(function (p) {
  var TC = susunCentangPatuh('cek-het', '', '', W, new Date(W.kini));
  if (TC.tolak) { salah('tanda kalender contoh ditolak: ' + TC.tolak); return; }
  catat('tanda kalender', p, 'tanda sudah dikerjakan satu butir kalender (satu kepatuhanCek)', kirim(p, TC.dokumen));
  if (p === 'karyawan' && !kirim(p, TC.dokumen).dilewati) salah('perangkat karyawan meloloskan tanda kalender — rules v22 hanya Penjaga laci');
  if (p === 'ben' && kirim(p, TC.dokumen).dilewati) salah('perangkat Penjaga laci menolak tanda kalender yang sah: ' + kirim(p, TC.dokumen).dilewati);
});

// ---- 12 · paket tanggal janji (owner 27 Nov 2026, rules v24 stafJanjiPemasok): janji datang pesanan ke pemasok dari tablet = SATU pesananPemasok diubah
//        (kolom janji saja — Penjaga laci, tindakan kedatangan; karyawan ditolak perangkat & server). Pesanannya sendiri dibuat owner (Belanja).
pasok('pesananPemasok', [{ id: 'pp1', tanggal: W.tanggal, jam: '08:00', pemasok: 'Pemasok Contoh', karung: 10, kg: 500, rp: 6000000, baris: [{ merk: 'Angsa', karung: 10, berat: 50, kg: 500, hargaPerKg: 12000 }], status: 'menunggu' }]);
['ben', 'karyawan'].forEach(function (p) {
  var ak = { uid: p === 'ben' ? 'uid-ben' : 'uid-kry', nama: p === 'ben' ? 'Ben Contoh' : 'Karyawan Contoh', peran: p };
  var JP = jnSusunJanjiPemasok('pp1', W.tanggal, W, ak.nama); if (JP.tolak) { salah('janji pemasok contoh ditolak: ' + JP.tolak); return; }
  var lama = ambilPesananPemasok()[0]; var DJ = JP.dokumen.map(function (x) { return { koleksi: x.koleksi, data: x.data, ada: true, lama: lama }; });
  var rJ = periksaKiriman(AKUN[p], DJ, [], HAK_LONGGAR);
  catat('janji pemasok', p, 'isi / geser janji datang (satu pesananPemasok diubah, kolom janji)', rJ.tolak ? { dilewati: rJ.tolak } : { ac: DJ.length + 1, dok: DJ.length, ditolakPerangkat: false });
  if (p === 'karyawan' && !rJ.tolak) salah('perangkat karyawan meloloskan janji pemasok — rules v24 hanya Penjaga laci');
  if (p === 'ben' && rJ.tolak) salah('perangkat Penjaga laci menolak janji pemasok yang sah: ' + rJ.tolak);
});
pasok('pesananPemasok', []);

// ---- 13 · paket P6 (owner 27 Nov 2026, rules v25 stafCekRutin): centang daftar rutin dari tablet / HP staf = SATU dokumen rutinCek atas nama penulisnya
//        (Penjaga laci & karyawan — keputusan owner "Owner + Ben + karyawan"). Daftar butir ditulis owner (aturanToko/rutin) — bukan kiriman staf.
pasok('aturanToko', [{ id: 'rutin', tanggal: W.tanggal, butir: [{ id: 'sapu', nama: 'Sapu toko', ulang: 'harian', untuk: 'semua', nyala: true }, { id: 'harga', nama: 'Cek papan harga', ulang: 'harian', untuk: 'penjaga', nyala: true }] }]);
['ben', 'karyawan'].forEach(function (p) {
  var RC = susunCentangRutin('sapu', '', W, AKUN[p], new Date(W.kini)); if (RC.tolak) { salah('centang rutin contoh ditolak: ' + RC.tolak); return; }
  catat('centang rutin', p, 'centang satu butir rutin (satu rutinCek)', kirim(p, RC.dokumen));
  if (kirim(p, RC.dokumen).dilewati) salah('perangkat ' + p + ' menolak centang rutin yang sah: ' + kirim(p, RC.dokumen).dilewati);
  if (p === 'karyawan' && !susunCentangRutin('harga', '', W, AKUN[p], new Date(W.kini)).tolak) salah('karyawan boleh mencentang butir Penjaga laci');
});
pasok('aturanToko', []);

// ---- 14 · paket P8 (owner 27 Nov 2026, rules v26 stafFotoNota + stafTandaFoto): FOTO NOTA KEDATANGAN dari tablet Penjaga laci = SATU kiriman berisi 1 fotoBon
//        (bentuk dijaga fotoNotaSah di firebase.js simpanFotoBon — fotoBon bukan koleksi.js, tidak lewat periksaKiriman) + 1 tanda fotoTanda (dijaga periksaKiriman)
//        + 1 baris jejak kiriman. Yang diukur = tanda ASLI afTandaDari atas foto kedatangan bon contoh; access call kiriman nyata = tanda + 1 (fotoBon) + jejak.
//        Karyawan TIDAK boleh (keputusan owner "owner + tablet Penjaga laci").
pasok('batchMasuk', [{ id: '1764000000009.5', tanggal: W.tanggal, jam: '08:00', caraBayar: 'utang', pemasok: 'Pemasok Contoh', merkList: [{ merk: 'Angsa', totalKg: 500, subtotalHarga: 6500000 }] }]);
var TF = afTandaDari({ id: '9009.5', idBon: '1764000000009.5', pemasok: 'Pemasok Contoh', tanggalBon: W.tanggal, tanggal: W.tanggal, jam: '09:00', byte: 250000 });
if (!TF || TF.jenis !== 'bon') salah('tanda foto contoh tidak berjenis bon: ' + JSON.stringify(TF));
else {
  catat('tanda foto nota', 'ben', 'foto nota kedatangan dari tablet: 1 fotoTanda (+ 1 fotoBon dijaga fotoNotaSah, + jejak)', kirim('ben', [{ koleksi: 'fotoTanda', data: TF }]));
  if (kirim('ben', [{ koleksi: 'fotoTanda', data: TF }]).dilewati) salah('perangkat ben menolak tanda foto yang sah: ' + kirim('ben', [{ koleksi: 'fotoTanda', data: TF }]).dilewati);
  if (!kirim('karyawan', [{ koleksi: 'fotoTanda', data: TF }]).dilewati) salah('karyawan boleh mengirim tanda foto nota (keputusan owner: Penjaga laci saja)');
}
pasok('batchMasuk', []);

// ---- 15 · rules v33 (owner 19 Des 2026, stafBuatRetur · stafKarantinaRetur · stafReturBon): RETUR YANG MENUNJUK NOTA dari tablet Penjaga laci — uang kembali
//        (retur + karantina bila rusak), nota bon (retur + mutasi piutang tipe retur + karantina), tukar (retur + karantina ikut nota penggantinya, nota
//        terburuk di batas baris). Karyawan ditolak perangkat & server; retur tanpa nota tetap owner.
var NT15 = [{ koleksi: 'penjualan', data: { id: 12, trxId: 12, tanggal: '2026-09-23', jam: '09:00', caraBayar: 'Tunai', jenis: 'kemasan', namaProduk: 'Kembang', ukuranKemasan: 5, jumlahUnit: 2, totalKg: 10, hargaTotal: 146000, hppTotalSaatJual: 120000 } }];
denganCacheSementara(NT15, function () {
  var RU = susunRetur(Object.assign(returAwal(), { rtNotaId: 12, ketik: '1', rtAlasan: 'kemasan rusak', rtKondisi: 'tidak_utuh', rtPenyelesaian: 'refund' }), W);
  var RB = susunRetur(Object.assign(returAwal(), { rtNotaId: 11, ketik: '10', rtAlasan: 'kualitas kurang', rtKondisi: 'tidak_utuh' }), W);
  var RK = susunRetur(Object.assign(returAwal(), { rtNotaId: 12, ketik: '1', rtAlasan: 'salah beli', rtKondisi: 'tidak_utuh', rtPenyelesaian: 'tukar' }), W);
  if (RU.tolak || RB.tolak || RK.tolak || !RK.ikat) { salah('retur contoh ditolak: ' + (RU.tolak || RB.tolak || RK.tolak || 'tukar tanpa ikatan')); return; }
  var kol = function (d) { return d.map(function (x) { return x.koleksi; }).join(' + '); };
  ['ben', 'karyawan'].forEach(function (p) {
    var kU = kirim(p, RU.dokumen), kB = kirim(p, RB.dokumen);
    catat('retur', p, 'uang kembali, barang rusak (' + kol(RU.dokumen) + ')', kU);
    catat('retur', p, 'nota bon memotong bon, barang rusak (' + kol(RB.dokumen) + ')', kB);
    Object.keys(BARIS).forEach(function (j) {
      var s = { keranjang: keranjang(j, NB), pelanggan: 'Pembeli Contoh', cara: 'Tunai', uang: 1e9, potongan: 0, tukar: RK.ikat, batasBaris: NB };
      // baris yang sudah ditolak TANPA tukar di keadaan cache bagian ini (½ karung butuh stok kemasan 50 kg dari bagian 1) bukan urusan retur — dilewati
      if (susunNotaDokumen(Object.assign({}, s, { tukar: null }), W).tolak) return;
      var N = susunNotaDokumen(s, W); if (N.tolak) { salah('nota pengganti tukar ' + NB + ' baris ' + j + ' ditolak: ' + N.tolak); return; }
      if (!N.dokumen.some(function (x) { return x.koleksi === 'retur'; })) { salah('nota pengganti tukar ' + j + ' tanpa dokumen retur'); return; }
      catat('retur', p, 'tukar: nota pengganti ' + NB + ' baris ' + j + ' + retur + karantina', kirim(p, N.dokumen));
    });
    if (p === 'karyawan' && (!kU.dilewati || !kB.dilewati)) salah('perangkat karyawan meloloskan retur — rules v33 hanya Penjaga laci');
    if (p === 'ben' && (kU.dilewati || kB.dilewati)) salah('perangkat Penjaga laci menolak retur dari nota yang sah: ' + (kU.dilewati || kB.dilewati));
  });
});

// ---- 4 · tiap tindakan yang DIBUKA server untuk bukan-owner wajib punya hitungan di atas
var DIHITUNG = { jualTunai: 'nota', jualBon: 'nota', terimaBon: 'terima bon', retur: 'retur', adukan: 'adukan', pelangganBaru: 'pelanggan baru', isiUlang: 'isi ulang wadah', antar: 'antar', terimaAntar: 'terima antar', pesanan: 'pesanan', kedatangan: 'barang masuk' };
Object.keys(SERVER_BUKA).forEach(function (t) { if (!DIHITUNG[t] || !hasil.baris.some(function (b) { return b.jenis === DIHITUNG[t]; })) salah('tindakan "' + t + '" dibuka server untuk bukan-owner, tapi kirimannya tidak dihitung di sini'); });
hasil.batas = { kirim: BATAS_KIRIM_STAF, firebase: BATAS_ACCESS_CALL, baris: NB, hasil: NH };
print(JSON.stringify(hasil));
"""


def _bundel_teks(teks):
    import bundel_baru
    return '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL_KIRIM])


def sumber_kirim():
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in MODUL_KIRIM + SUMBER_UI)


def periksa_kiriman(src):
    """→ (baris hasil, daftar cacat). src = {jalur: teks} — kontrol mengirim sumber yang dirusak."""
    import subprocess, tempfile
    sys.path.insert(0, SINI)
    cacat = []
    # (a) statis: dokumen per baris nota & per hasil adukan — tiap dokumen.push di loop per baris harus ada jenis baris yang memicunya di skenario
    jl = src['baru/js/layar/jual-logika.js']; nd = badan(jl, jl.index('export function susunNotaDokumen('))
    # loop penyusun dokumen per baris = items.forEach yang MENULIS baris penjualan — dicari menurut isinya, bukan "loop pertama" (JI-3: loop putus-ulang nego
    # berdiri lebih dulu di fungsi yang sama; paket 9 Des 2026)
    def blok_loop(i):
        d = 0; j = nd.index('{', i)
        for k in range(j, len(nd)):
            if nd[k] == '{': d += 1
            elif nd[k] == '}':
                d -= 1
                if d == 0: return nd[j:k + 1]
        return ''
    loop = ''; i = nd.find('items.forEach((t) => {')
    while i >= 0 and not loop:
        b = blok_loop(i); loop = b if "koleksi: 'penjualan'" in b else ''; i = nd.find('items.forEach((t) => {', i + 1)
    push_baris = loop.count('dokumen.push(')
    # owner 19 Des 2026 (perbaiki kemasan dibuka di Adukan): susunSimpanAdukan = pembungkus (penanda perbaiki); penulis dokumennya susunSimpanAdukanInti
    sa = src['baru/js/layar/stok-adukan-logika.js']; ad = badan(sa, sa.index('function susunSimpanAdukanInti(') if 'function susunSimpanAdukanInti(' in sa else sa.index('export function susunSimpanAdukan('))
    push_hasil = ad[ad.index('h.sahH.forEach((x, i) => {'):].split('\n  });')[0].count('dokumen.push(')
    # (b) statis: layar menyerahkan batasnya ke logika (kalau tidak, batasnya mati dan yang tersisa cuma pagar umum "pecah jadi dua nota")
    J = src['baru/js/layar/jual.js']; S = src['baru/js/layar/stok.js']
    if "const SB = () => Object.assign({}, K.baca(), { batasBaris: batasBarisNota(opsi.akun ? opsi.akun() : null), batasDok: batasDokumenKirim(opsi.akun ? opsi.akun() : null), tembusBoleh: !bukanOwner(opsi.akun ? opsi.akun() : null) });" not in J: cacat.append('jual.js tidak menyerahkan batas baris & batas dokumen akun ke logika')   # putaran 31b: + tembusBoleh; 39b no. 21: + batasDok
    if 'aksiPanelWadah({ set, st: S, tulis: tulisWadah, keranjang: SB, waktu:' not in J: cacat.append('jual.js: panel isi ulang wadah tidak menerima batas dokumen akun (keranjang: SB)')   # 39b no. 21
    if "const keranjangJual = () => ({ keranjang: opsi.keranjangJual().keranjang, antrean: opsi.keranjangJual().antrean, batasDok: batasDokumenKirim(opsi.akun ? opsi.akun() : null) });" not in S: cacat.append('stok.js: panel isi ulang wadah tidak menerima batas dokumen akun (keranjangJual)')   # 39b no. 21
    # tinjauan 7 Okt: nota dicatat lewat SBN() (= SB() + akun nego, untuk baris yang dipulihkan) — SBN wajib dibangun dari SB() supaya batas baris tetap ikut
    if "return Object.assign(SB(), { negoAkun: a, negoHak: hakAkun(a, 'nego')," not in J: cacat.append('jual.js: SBN() tidak dibangun dari SB() — batas baris hilang di jalur nego / catat nota')
    # owner 16 Des 2026 (bon lama dibayar sekalian): nota disusun dari s0 = SBN(); bila bon lama ikut dibayar, batas dokumen nota DIKURANGI satu (catatan bayar bonnya ikut kiriman itu)
    if 'const s0 = SBN(); const T0 = L.hitungTagihan(s0); const BL = bonLamaKini(s0, T0);' not in J: cacat.append('jual.js: nota tidak lagi disusun dari SBN() — batas baris & batas dokumen hilang di jalur catat nota')
    if 'r.dokumen = r.dokumen.concat(sb.dokumen);' not in J: cacat.append('jual.js: catatan bayar bon lama tidak ikut kiriman notanya')
    for pang in ['L.simpanNota(Object.assign({}, s0, BL && BL.bayar > 0 ? { uang: BL.uangNota, batasDok: s0.batasDok > 0 ? Math.max(1, s0.batasDok - 1) : s0.batasDok } : {}, { tembusYakin: tembusYakin === true, dilayani: dilayaniSah() }))', 'L.masukkan(SB(), Number(n))', 'L.masukkan(SB())', 'L.ulangiPembelian(SB(), rakKini(), g)', 'L.ulangiBarisNota(SB(), rakKini(), ']:
        if pang not in J: cacat.append('jual.js: ' + pang + ' tidak ada — jalur itu melewati batas baris')
    if 'L.simpanNota(S())' in J or re.search(r'L\.masukkan\(S\(\)', J): cacat.append('jual.js masih memanggil logika nota tanpa batas baris (S() bukan SB())')
    if "A.susunSimpanAdukan(Object.assign({}, d, { batasHasil: batasHasilAdukan(opsi.akun ? opsi.akun() : null), batasDok: batasDokumenKirim(opsi.akun ? opsi.akun() : null) })" not in S: cacat.append('stok.js tidak menyerahkan batas hasil & batas dokumen sekali kirim adukan ke logika')   # belah kemasan (owner 10 Des 2026): + batasDok — kantong lama kembali ikut dihitung
    if 'const masuk = [], lewat = [];' not in jl or 'const r = masukkan(Object.assign(sn, ' not in jl: cacat.append('ulangiPembelian tidak lagi lewat masukkan() — batas baris bisa terlewati')
    # (c) jsc: fungsi asli, masukan terburuk
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write("var __KINI = new Date('2026-09-24T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n" + _bundel_teks(src) + SKENARIO_KIRIM); jalur = f.name
    r = subprocess.run([JSC, jalur], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(jalur)
    keluar = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not keluar.startswith('{'): return [], cacat + ['JSC JATUH: ' + (r.stderr or r.stdout)[:600]]
    H = json.loads(keluar); cacat += H['salah']
    dua = [j for j, n in H['perBaris'].items() if n >= 2]
    if push_baris - 1 != len(dua): cacat.append('susunNotaDokumen punya %d dokumen tambahan per baris, skenario cuma memicu %d (%s) — jenis baris baru belum dihitung' % (push_baris - 1, len(dua), ', '.join(dua)))
    if push_hasil != H['perHasil']: cacat.append('susunSimpanAdukan menulis %d dokumen per hasil, skenario mengukur %d' % (push_hasil, H['perHasil']))
    if H['batas']['kirim'] > BATAS_CI: cacat.append('pagar perangkat akses.js BATAS_KIRIM_STAF = %d, lebih dari %d' % (H['batas']['kirim'], BATAS_CI))
    for b in H['baris']:
        if b['ac'] > BATAS_CI: cacat.append('%s · %s · %s: %d access call > %d' % (b['jenis'], b['peran'], b['rincian'], b['ac'], BATAS_CI))
    return H, cacat


# ====================== KIRIMAN OWNER yang menyentuh bulan lampau (putaran 25, owner 25 Sep) ======================
# Rules v4: owner 0 access call untuk bulan berjalan & masa tenggang, 1 get() dokumen kunci per operasi bulan lampau. Tiap kiriman ≤ 18 (batas 20, sisa 2),
# dihitung dari fungsi ASLI dalam DUA keadaan: A tanpa bulan terkunci, B Agustus terkunci (jalur harus menolak — tidak pernah mengirim catatan bulan terkunci).
# Tiap fungsi susun* yang menulis koleksi bertanggal (KP_KOLEKSI) wajib ada di daftar ini: 'diukur' (skenario jsc di bawah) atau alasannya.
OWNER_JALUR = {
    # diukur langsung (jsc, dua keadaan) — termasuk SEMUA jalur yang jumlah dokumennya bisa membesar karena perulangan (owner 25 Sep)
    'susunRinciDokumen': 'diukur', 'susunUrungRinci': 'diukur', 'susunPerbaikanKarcis': 'diukur', 'susunGabung': 'diukur', 'susunHapusNama': 'diukur',
    'susunKoreksiAdukan': 'diukur', 'susunHapusAdukan': 'diukur', 'susunSimpanAdukan': 'diukur', 'susunSimpanAdukanInti': 'penulis di balik susunSimpanAdukan (pembungkus penanda perbaiki kemasan dibuka, owner 19 Des 2026) — diukur lewat susunSimpanAdukan', 'susunSimpanMasuk': 'diukur', 'susunHapusKedatangan': 'diukur', 'susunCatatanPemasok': 'diukur', 'susunPotong': 'diukur',
    'susunKoreksiHpp': 'diukur', 'susunKoreksiMassal': 'diukur', 'susunHapusBeli': 'diukur', 'susunBayarUpah': 'diukur', 'susunPutusKarantina': 'diukur', 'susunBonLama': 'diukur', 'susunRetur': 'diukur',
    'simpanNota': 'diukur', 'susunNotaDokumen': 'diukur', 'susunPembatalan': 'diukur', 'susunIniDia': 'diukur', 'susunSimpanCocok': 'diukur', 'susunTutup': 'diukur',
    'susunKunci': 'diukur', 'susunBatal': 'diukur',
    # dicatat alasannya — jumlah dokumen bertanggal TETAP (tanpa perulangan yang membesar) dan tanggalnya hari ini / bulan ini, atau tidak menulis koleksi bertanggal
    'susunReturTanpaNota': '1 retur bertanggal hari ini (+ karantina, tidak dikunci)',
    'susunMintaBonus': 'owner 23 Nov 2026: permintaan bonus +1 ke owner = 1 dokumen persetujuan hari ini (bentuk stafMintaNego); stokBahan* cuma terbaca lewat bangunUlang (baris dibangun ulang untuk dihitung, tidak dikirim)',
    'susunReturBon': '39b no. 37 retur nota BON: 1 retur + 1 piutangMutasi tipe retur bertanggal hari ini (+ karantina, tidak dikunci) — jumlah tetap, nota bulan terkunci tetap retur hari ini',
    'susunPenggantiTercatat': '1 dokumen retur (≤ 1 pemeriksaan); retur di bulan terkunci → ditolak logika',
    'susunBayar': 'bayar bon pemasok: 1 utangPemasokMutasi + paling banyak 1 biaya admin, bertanggal hari ini',
    'susunUrungBayar': 'urung bayar bon: hapus 1 pembayaran + paling banyak 1 biaya admin (dokumen barusan)',
    'susunPeriksaArsip': 'hasil beku periksa ulang tutup buku (putaran 4 P4-4): 1 dokumen pengaturan/periksaArsip<tahun> — bukan titikKas, tidak dikunci (0 pemeriksaan)',
    'susunPintu': 'rules v7 pintu tutup buku (owner 7 Okt, K8): 1 dokumen pengaturan/pintuBuku — bukan titikKas, tidak dikunci; membuka pintu = 1 access call (berita acara, rules pintuSah)',
    'susunSelesai': 'berita acara selesai (tidak dikunci; rules v7 membaca dokumen pintu = 1 access call) + paling banyak 1 pengaturan/pintuBuku status tutup (bukan titikKas, 0 pemeriksaan) — jumlah tetap',
    'susunJelaskanLaci': 'paket P6 (owner 27 Nov 2026, A82): penjelasan susulan satu malam = 1 dokumen tutupHari malam itu ditulis ulang apa adanya + penjelasan (owner; malam di bulan terkunci ditolak rules tglUbah) — jumlah tetap',
    'susunCatatSusulan': 'siap 2027 (A9): 1 dokumen pengaturan/susulan<tahun> (jumlah & id catatan susulan) — bukan titikKas, tidak dikunci (0 pemeriksaan)',
    # owner 26 Nov 2026 (paket brankas & catatan susulan): Catat isi brankas = pola Catat isi rekening (satu penyusun susunTitikTempat)
    'susunTitikTempat': 'catat isi rekening / brankas: 1 dokumen pengaturan/titikKas bertanggal kemarin atau hari ini (pola susunTitikRekening)', 'susunTitikBrankas': 'catat isi brankas: 1 dokumen pengaturan/titikKas bertanggal kemarin atau hari ini (pola susunTitikRekening)',
    'susunTitikRekening': 'catat isi rekening (putaran 29): 1 dokumen pengaturan/titikKas bertanggal kemarin atau hari ini (nilai baru dinilai; tenggang 3 hari melindungi tanggal 1–3)',
    'susunBayarBon': 'terima bon: 1 piutangMutasi bertanggal hari ini',
    'susunBayarSekalian': 'bon lama dibayar sekalian nota (owner 16 Des 2026): 1 piutangMutasi bertanggal hari ini lewat susunBayarBon, ikut kiriman notanya — jual.js mengurangi batas dokumen nota satu (diperiksa di atas)', 'susunHapusBon': 'hapus buku piutang: 1 piutangMutasi bertanggal hari ini',
    'susunBayarSesudahHapus': 'dibayar sesudah dihapus buku (Paket F2): paling banyak 2 piutangMutasi (hapus buku minus + bayar) bertanggal hari ini',
    'susunBayarTagihan': '1 dokumen: biayaBulanan bulan INI atau pengeluaranHarian hari ini', 'susunBonus': '2 dokumen: biayaBulanan bulan INI + slipUpah hari ini',
    'susunKasbonKaryawan': '1 kasbonMutasi bertanggal hari ini', 'susunKeluar': 'uang keluar: paling banyak 2 dokumen (pengeluaranHarian + kasbon) bertanggal hari ini',
    # modul ERP no. 70 aset tetap (owner 26 Nov 2026): SATU dokumen aturanToko/asetTetap (setelan owner, tidak dikunci rules, 0 pemeriksaan) — laba bulan terkunci dijaga
    # logika (astGeserKunci menolak simpan / hapus / ganti tanggal mulai yang menggeser bulan terkunci); uang keluar yang ditunjuk TIDAK diubah dokumennya
    'susunAset': '1 dokumen aturanToko/asetTetap (owner, tidak dikunci) — bulan terkunci dijaga logika', 'susunHapusAset': '1 dokumen aturanToko/asetTetap (owner, tidak dikunci)',
    'susunAturAset': '1 dokumen aturanToko/asetTetap (tanggal mulai; owner, tidak dikunci) — bulan terkunci dijaga logika',
    # modul ERP no. 69 jurnal berpasangan (owner 26 Nov 2026): jurnal TURUNAN tidak menulis apa pun; satu-satunya tulisan = entri koreksi owner di SATU dokumen
    # aturanToko/jurnalKoreksi (owner, tidak dikunci rules, 0 pemeriksaan) — tanggal koreksi di bulan terkunci ditolak logika
    'susunKoreksi': '1 dokumen aturanToko/jurnalKoreksi (owner, tidak dikunci) — bulan terkunci ditolak logika', 'susunHapusKoreksi': '1 dokumen aturanToko/jurnalKoreksi (owner, tidak dikunci)',
    # paket P2 (owner 27 Nov 2026): setelan owner di aturanToko (tidak dikunci rules, 0 pemeriksaan) — tidak menulis koleksi bertanggal; dicatat sukarela
    'susunAturSemua': 'Atur Biaya satu ketukan: 1 aturanToko/kendaliBiaya (susunAturKendali) + paling banyak 1 aturanToko/anggaranBulan (target & angka khusus per bulan) — owner, tidak dikunci',
    'susunCatatanPos': '1 dokumen aturanToko/anggaranCatatan (sebab & tindakan per pos per bulan, 24 bulan terbaru) — owner, tidak dikunci',
    'susunTandaNota': 'owner 26 Nov 2026 (kas kecil): tandai nota satu catatan uang keluar = 1 pengeluaranHarian DIUBAH (salinan catatannya + nota/alasan/foto) — bulan terkunci ditolak rules (tglUbah); foto nota ditulis terpisah di fotoBon (bukan koleksi bertanggal)',
    'susunPindah': 'pindah uang: pindahUang + paling banyak 1 biaya admin hari ini · pindah tempat stok: pengaturan tempatSimpan & pindahTempat (tidak dikunci)',
    'susunUrungPindah': 'urung pindah: hapus 1 pindahUang + paling banyak 1 biaya admin (dokumen barusan)',
    'susunPutusTitipan': 'titipan disetujui: 1 pengeluaranHarian ATAU 1 kasbonMutasi bertanggal titipannya (+ persetujuan, tidak dikunci) — owner 21 Nov 2026',
    'tpSusunPutus': 'pintu titipan (titipan-logika): 1 pengeluaranHarian ATAU 1 kasbonMutasi ATAU 1 utangPemasokMutasi (bayar bon lewat supir) bertanggal titipannya ATAU 1 batchMasuk (upah bongkar / ongkos kirim ke kedatangannya; bulan terkunci ditolak tolakKunci) + 1 produksiKemasan pasangan beli-jadi per baris kemasan jadi (paket C SCM-1; tablet ≤ 8 baris kemasan, MT_BATAS) (+ persetujuan, tidak dikunci) — terburuk per titipan bongkar: persetujuan + batchMasuk + 1 produksiKemasan per baris kemasan',
    'susunPutusPersetujuan': 'papan Persetujuan: persetujuan (tidak dikunci) + titipan uang lewat tpSusunPutus — 1 pengeluaranHarian / kasbonMutasi / utangPemasokMutasi bertanggal titipannya atau 1 batchMasuk kedatangannya (+ 1 produksiKemasan per baris kemasan jadi)',
    'susunSetujuiKecil': 'setujui sekaligus (paket C SL-1: berurutan dari yang tertua, susunBerantai): per permintaan persetujuan (tidak dikunci) + titipan uang lewat tpSusunPutus — 1 dokumen uang bertanggal titipannya per titipan; titipan untuk kedatangan yang sama digabung jadi SATU batchMasuk (satukanDokumen)',
    'susunCocok': 'penghitung daftar cocokkan — tidak menulis; yang menulis susunSimpanCocok (diukur)',
    'susunPotongKlaim': 'pembungkus: memilih kg dari catatan klaim lalu memanggil susunPotong (diukur)',
    'susunReturPemasok': 'pembungkus: membaca kg ketikan lalu memanggil susunPotong (diukur)',
    'susunBetulTimbang': 'pembetulan kedatangan lama jadi kg timbang (Tahap 6, owner 25 Nov 2026): pembungkus koreksi kedatangan — memanggil susunSimpanMasuk (diukur) dengan draf ikut timbang; 1 dokumen batchMasuk saja (bulan terkunci ditolak tolakKunci), uang tidak berubah',
    'susunSetujuPakaiPotong': 'usul pakai potongan dari tablet disetujui owner (Tahap 5): 1 dokumen kedatangan (bulan terkunci ditolak tolakKunci) + 1 utangPemasokMutasi bertanggal HARI INI + paling banyak 1 pengaturan/titikKas — jumlah tetap, paling banyak 3',
    'susunLepasUsulPakai': 'usul pakai potongan tidak dipakai (Tahap 5): 1 dokumen kedatangan, kolom usulnya saja yang dilepas (bulan terkunci ditolak tolakKunci)',
    'susunTerimaPotongan': 'uang potongan pemasok diterima (Tahap 4): 1 dokumen kedatangan asal (bulan terkunci ditolak tolakKunci) + 1 pengaturan/titikKas — jumlah tetap 2, bentuk kiriman yang sama dengan susunPotong kedatangan tunai (diukur)',
    'susunSimpanBeli': 'beli kantong: 1 dokumen bertanggal hari ini',
    'susunPecahKantong': 'pecah kantong gabungan per merek (owner 11 Okt): paling banyak 1 opname + 1 pakai di gabungan + 1 saldoAwal per merek (≤ 3), semuanya hari ini, + paling banyak 3 hargaWadah (katalog, tidak dikunci) — jumlah tetap ≤ 8',
    'susunTakarWadah': 'wadahLiteran (tidak dikunci) + produksiKemasan pindah buku (28: karung → stok wadah; 39: + 1 pindah merek → karung belakang per karung otomatis yang dibuka) + paling banyak 1 batch lahir 0 kg per buku baru, hari ini — kiriman karyawan diukur di --kiriman (isi ulang wadah) + karung bekas (owner 7 Okt): per karung yang habis 1 stokBahanLiteran opname +1 hari ini; dicabut = hapus kelahiran HARI INI atau 1 catatan pembalik opname −1 hari ini (catatan bulan lampau tidak pernah disentuh → 0 pemeriksaan kunci)',
    # putaran 39 (owner 29 Sep): karung belakang = buku sendiri; isi ulang tiga ketukan; aktivasi per wadah; cek wadah — semua bertanggal hari ini, dokumen tetap per tindakan (tanpa perulangan yang membesar)
    'wbDokBukaKB': 'buka karung berbuku: paling banyak 1 batch lahir 0 kg + 1 produksiKemasan pindah buku (merek → karung belakang) + n catatan karung (wadahLiteran, tidak dikunci), hari ini',
    'wbSusunIsiUlangTiga': 'isi ulang tiga ketukan: wbDokBukaKB (bila perlu) + 1 takar (tidak dikunci) + 1 produksiKemasan pindah buku karung belakang → wadah, hari ini — kiriman karyawan diukur di --kiriman + karung bekas (owner 7 Okt): per karung yang habis 1 stokBahanLiteran opname +1 hari ini; dicabut = hapus kelahiran HARI INI atau 1 catatan pembalik opname −1 hari ini (catatan bulan lampau tidak pernah disentuh → 0 pemeriksaan kunci)',
    # 3c (owner 8 Des 2026): sisa buku karung (< 1 karung) → wadah literan — jumlah dokumen TETAP, semuanya bertanggal hari ini
    'sbkSusun': 'sisa buku ke wadah: paling banyak 1 penyesuaianStok cocokkan selisih timbang (owner saja) + taruh [1 batch lahir 0 kg + 1 produksiKemasan pindah buku + 1 catatan karung] ATAU tuang [1 takar + 1 produksiKemasan pindah buku]; karung bekas mengikuti wbSertakanKarungBekas (hari ini; bulan lampau tidak disentuh)',
    'wbSusunAktifkan': 'aktivasi satu wadah (owner, Stok): 1 batch lahir + 1 pindah buku isi + per karung terbuka 1 pindah buku + 2 karungIsi, semuanya hari ini (≤ 8 kolam)',
    'wbSusunCek': 'cek wadah tutup toko: 1 catatan cek (tidak dikunci) + bila dikosongkan = wbSusunSisih (1 lahir + 1 pindah + 1 karung), hari ini — kiriman karyawan diukur di --kiriman',
    # putaran 28 (owner 28 Sep): tiga pintu karung di belakang wadah — pintu hasil adukan membuka 1 kemasan jadi
    'susunBukaKarung': 'wadahLiteran (tidak dikunci); pintu hasil adukan = susunBukaKemasan (1 produksiKemasan + paling banyak 1 batch lahir 0 kg, hari ini) + karung bekas (owner 7 Okt): per karung yang habis 1 stokBahanLiteran opname +1 hari ini; dicabut = hapus kelahiran HARI INI atau 1 catatan pembalik opname −1 hari ini (catatan bulan lampau tidak pernah disentuh → 0 pemeriksaan kunci)',
    # putaran 39c (owner 30 Sep): karung habis dihapus dari deretan; kembalikan karung berbuku memindah bukunya balik — semua bertanggal hari ini, dokumen tetap
    'susunHapusKarungHabis': '1 karungIsi selesai (wadahLiteran, tidak dikunci) + paling banyak 1 penyesuaianStok susut buku karung belakang (hari ini, ketukan kedua) + karung bekas (owner 7 Okt): per karung yang habis 1 stokBahanLiteran opname +1 hari ini; dicabut = hapus kelahiran HARI INI atau 1 catatan pembalik opname −1 hari ini (catatan bulan lampau tidak pernah disentuh → 0 pemeriksaan kunci)',
    'susunKembalikanKarung': '1 karungIsi dikembalikan (wadahLiteran, tidak dikunci) + paling banyak 1 produksiKemasan pindah buku karung belakang → merek asal (hari ini); karung tanpa buku yang belum ditakar: catatan bukanya dihapus (owner) + karung bekas (owner 7 Okt): per karung yang habis 1 stokBahanLiteran opname +1 hari ini; dicabut = hapus kelahiran HARI INI atau 1 catatan pembalik opname −1 hari ini (catatan bulan lampau tidak pernah disentuh → 0 pemeriksaan kunci)',
    'susunBukaKemasan': '1 produksiKemasan + paling banyak 1 batchMasuk lahir 0 kg, bertanggal hari ini (+ wadahLiteran, tidak dikunci)',
    # owner 7 Okt (paket E-2): karung bekas lahir dari karung habis (stokBahanLiteran opname +1 hari ini, sebanyak karung yang habis di kolam itu — tanpa perulangan
    # yang membesar). Sanggahan E2: DICABUT = hapus kelahiran bertanggal HARI INI, selain itu catatan pembalik opname −1 bertanggal hari ini — tidak pernah menyentuh
    # catatan bulan lampau / terkunci (dulu: hapus kelahiran lama → seluruh kiriman ditolak kunci periode). Semua jalur yang dibungkus wbSertakanKarungBekas:
    # isi ulang tiga ketukan, − / + takar, buka karung, hapus karung habis, samakan, kembalikan, cocokkan wadah (diukur). Pembetulan bon pemasok (owner, dokumen
    # yang SAMA ditulis ulang + riwayat; bulan terkunci ditolak logika).
    'susunSamakanKarung': '1 karungIsi (wadahLiteran, tidak dikunci) + karung bekas (owner 7 Okt): per karung yang habis 1 stokBahanLiteran opname +1 hari ini; dicabut = hapus kelahiran HARI INI atau 1 catatan pembalik opname −1 hari ini (catatan bulan lampau tidak pernah disentuh → 0 pemeriksaan kunci)',
    'wbSusunKarungBekasTunda': 'owner mencatat titipan karung bekas: 1 stokBahanLiteran hari ini per titipan lahir + per titipan batal hapus kelahiran HARI INI atau 1 catatan pembalik hari ini (titipan = karung habis sejak dicatat terakhir; catatan bulan lampau tidak disentuh)',
    'wbSusunNilaiKarungBekas': 'nilai karung bekas (owner, setelan + terapkan ke buku): 1 aturanToko/karungBekas (tidak dikunci) + paling banyak 2 stokBahanLiteran hari ini (penyetel saldoAwal jumlah 0 + selisih nilai opname) — tetap, tanpa perulangan',
    'susunPindahBayar': 'pindah pembayaran bon pemasok: 1 utangPemasokMutasi ditulis ulang (bulan pembayaran itu — terkunci ditolak logika)',
    'susunNominalBayar': 'jumlah pembayaran bon pemasok: 1 utangPemasokMutasi ditulis ulang (bulan pembayaran itu — terkunci ditolak logika)',
    'susunNoBon': 'nomor bon pemasok: 1 dokumen bon (batchMasuk / utangPemasokMutasi saldoAwal) ditulis ulang + noBon (bulan bon itu — terkunci ditolak logika)',
    'susunBetulBonLama': 'bon lama pemasok: 1 utangPemasokMutasi saldoAwal ditulis ulang (bonTanggal lama & baru — terkunci ditolak logika)',
    'susunAturHargaWadah': 'setelan hargaWadah — bukan koleksi bertanggal', 'susunRak': 'pembaca — tidak menulis', 'susunRakWadah': 'pembaca — tidak menulis',
    'susunRakLanjut': 'pembaca — tidak menulis (owner 3 Okt: rak Jual inkremental, hasilnya = susunRak)',
    'susunAturTempat': 'pengaturan tempatSimpan / aturanToko / pindahTempat — tidak ada yang dikunci (pengaturan hanya titikKas)',
    'susunUbahDilayani': 'ubah yang melayani (owner 17 Nov): menulis ulang baris SATU nota saja (jumlah tetap = baris nota itu, tanpa perulangan yang membesar, seperti susunPembatalan); bulan terkunci → ditolak logika; kiriman > 18 pemeriksaan ditahan penjaga pusat',
    'susunBatalKarcis': 'batal karcis kasir darurat (25b): 1 penjualan (+ paling banyak 1 kantong literan id+1) + paling banyak 2 dokumen koreksi tutup hari (paket A JI-2: penutupan yang memuat karcis itu, dan penutupan jendela hitungan tablet ATAU patokan kas) = ≤ 4 pemeriksaan — diukur di skenario owner (hari ditutup); karcis bulan terkunci → ditolak logika',
    # putaran 25c — setelan yang pindah dari sistem lama: satu dokumen pengaturan, BUKAN titikKas (satu-satunya dokumen pengaturan yang dikunci) → 0 pemeriksaan
    'susunJenisBeras': 'setelan pengaturan/jenisBeras (25c) — bukan titikKas, tidak dikunci',
    'susunCabutPinOperator': 'setelan pengaturan/aksesKasir (25c) — bukan titikKas, tidak dikunci', 'susunOperatorAktif': 'setelan pengaturan/aksesKasir (25c) — tidak dikunci',
    'susunOperatorHapus': 'setelan pengaturan/aksesKasir (25c) — tidak dikunci',
    'susunPinOwner': 'setelan pengaturan/keamanan (25c) — bukan titikKas, tidak dikunci',
    # owner 7 Okt (tidak berawalan susun — dicatat sukarela): varian dari Harga yang membawa stok induk
    'vrSusunBuatDariHarga': 'katalog / label / jenis (tidak dikunci) + bila stok induk ikut: paling banyak 10 batchMasuk induk dikoreksi (VR_KOREKSI_MAKS; bulan terkunci → logika memilih pindah buku) + 1 batch lahir 0 kg atas nama induk (tinjauan E1), ATAU 1 batch lahir 0 kg + 1 produksiKemasan pindah buku, hari ini',
    # tinjauan E1 (no. 3): jalan lain koreksi nama yang ditolak — kedatangan tidak ditulis
    'ckSusunPindahKoreksi': 'pindah buku sisa nama lama → nama baru: paling banyak 1 batch lahir 0 kg + 1 produksiKemasan per pasangan nama yang diganti di SATU kedatangan (jumlah baris kedatangan itu), semuanya bertanggal hari ini',
}
MODUL_OWNER = None   # diisi dari uji_kunci_periode.MODUL (bundel yang sudah terbukti satu lingkup)

SKENARIO_OWNER = r"""
var H = { baris: [], salah: [], diukur: {} };
function salah(t) { H.salah.push(t); }
var n = 50000; var W = { tanggal: '2026-09-24', jam: '10:00', kini: '2026-09-24T03:00:00.000Z', idUnik: function () { n += 1; return n; } };
var KINI = new Date(Date.now()); var OWN = keadaanAkun('owner@tokoberasmiqbal.web.app', 'uid-owner', null);
// KOTAK PASIR — angka & nama contoh
function nota(id, tgl, nama, harga, lain) { return Object.assign({ id: id, tanggal: tgl, jam: '10:00', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'Angsa', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: harga, hppTotalSaatJual: Math.round(harga * 0.95), trxId: 't' + id, namaPelanggan: nama || '' }, lain || {}); }
var jual = []; for (var i = 0; i < 60; i++) jual.push(nota(1000 + i, '2026-08-' + String(1 + (i % 28)).padStart(2, '0'), 'Pelanggan Lama Contoh', 100000));
jual.push(nota(2000, '2026-08-20', '', 5000000, { jenis: 'kasir_darurat_nominal', merkSumber: null, totalKg: 0 }));
var kantong = []; for (var j = 0; j < 12; j++) { var r = nota(3000 + j * 10, '2026-08-21', '', 14000, { jenis: 'literan', jumlahLiter: 1, totalKg: 0.8, kemasanLiteran: 'paperbag5l', jumlahKemasanLiteranDipakai: 1, grupNota: 'gr', koreksiDari: 2100, rinciDari: 2100, asalDarurat: true, dirinciPada: '2026-09-24T02:00:00.000Z' }); jual.push(r); kantong.push({ id: r.id + 1, tipe: 'pakai', jenis: 'paperbag5l', jumlah: 1, hargaTotal: 0, tanggal: '2026-08-21' }); }
jual.push(nota(2100, '2026-08-21', '', 168000, { jenis: 'kasir_darurat_nominal', merkSumber: null, totalKg: 0, dikoreksiOleh: 3000 }));
jual.push(nota(4000, '2026-09-10', 'Pelanggan Kini Contoh', 100000));
pasok('penjualan', jual); pasok('stokBahanLiteran', kantong);
var batch = function (id, tgl, merk) { return { id: id, tanggal: tgl, pemasok: 'PEMASOK CONTOH', caraBayar: 'tunai', biayaBongkar: 0, jam: '08:00', merkList: [{ merk: merk, satuan: 'karung', beratKarung: 50, jumlahKarung: 100, totalKg: 5000, hargaPerKg: 13000, subtotalHarga: 65000000 }] }; };
pasok('batchMasuk', [batch(5000, '2026-08-05', 'Angsa'), batch(5001, '2026-08-06', 'Beo'), batch(5002, '2026-08-07', 'Cendana'), batch(5003, '2026-09-03', 'Angsa')]);
var prod = [], bahanK = [{ id: 7899, tipe: 'saldoAwal', jenis: '5kg_kembangbmw', jumlah: 500, hargaTotal: 500000, tanggal: '2026-08-01', catatan: 'saldo contoh' }, { id: 7900, tipe: 'beli', jenis: '5kg_kembangbmw', jumlah: 1000, hargaTotal: 1000000, tanggal: '2026-08-02', catatan: 'beli contoh' }];
for (var k = 0; k < 12; k++) { var pid = 6000 + k * 10; prod.push({ id: pid, tanggal: '2026-08-15', jam: '11:00', merkSumber: 'Angsa', namaProduk: 'Hasil Contoh ' + k, ukuranKemasan: 5, jumlahUnit: 2, hppPerUnit: 70000, kgDipakai: k === 0 ? 120 : 0, biayaKemasan: 0, upahRepacking: 0, hppSumberPerKgDipakai: 13000, kantongJenis: '5kg_kembangbmw', kantongJumlah: 2, batchProduksi: 'ad', jumlahBaris: 12, barisKe: k + 1, sumberList: k === 0 ? [{ merk: 'Angsa', kg: 120 }] : [] }); bahanK.push({ id: pid + 1, tipe: 'pakai', jenis: '5kg_kembangbmw', jumlah: 2, hargaTotal: 0, tanggal: '2026-08-15' }); }
pasok('produksiKemasan', prod); pasok('stokBahanKemasan', bahanK);
pasok('retur', [{ id: 8000, tanggal: '2026-08-21', jam: '09:00', jenisAsal: 'karung', merkSumber: 'Angsa', totalKg: 10, jumlahKarung: 0.2, beratKarungAcuan: 50, kondisi: 'tidak_utuh', penyelesaian: 'refund', nominalRefund: 140000, notaAsalId: 1000, notaAsalTanggal: '2026-08-01', catatan: 'contoh' }]);
pasok('karantina', [{ id: 8000, tanggal: '2026-08-21', asalRetur: true, jenisAsal: 'karung', merkSumber: 'Angsa', totalKg: 10, statusTindakan: 'belum_diputuskan' }]);
pasok('aturanToko', [{ id: 'upah', tarif: 60000, orang: [{ nama: 'Pekerja Contoh', status: 'aktif', masuk: '2026-08-25' }] }]);
var hari = {}; for (var d = 25; d <= 31; d++) hari['2026-08-' + d] = 1; var hariS = {}; for (var e = 1; e <= 23; e++) hariS['2026-09-' + String(e).padStart(2, '0')] = 1;
pasok('absenKaryawan', [{ id: 'pekerja contoh|2026-08', nama: 'Pekerja Contoh', bulan: '2026-08', hari: hari }, { id: 'pekerja contoh|2026-09', nama: 'Pekerja Contoh', bulan: '2026-09', hari: hariS }]);
var aturan0 = cacheMentah('aturan').slice();
function literan(nn) { var a = []; for (var q = 0; q < nn; q++) a.push({ id: 'b' + q, trx: { jenis: 'literan', merkSumber: 'Angsa', namaProduk: 'Angsa', jumlahLiter: 5, totalKg: 4, kemasanLiteran: 'paperbag5l', jumlahKemasanLiteranDipakai: 1, hargaTotal: 70000, hargaSatuan: 14000, hargaAsli: 14000, jumlah: 5 } }); return a; }
function drafAduk(nn, tgl) { var hs = []; for (var q = 0; q < nn; q++) hs.push({ nama: 'Hasil Baru ' + q, ukuran: '5', unit: '2', kantongJenis: '5kg_kembangbmw', kantongJumlah: '2' }); return { tanggal: tgl, bahan: [{ merk: 'Angsa', kg: String(nn * 10) }], bahanKemasan: [], hasil: hs, upah: '0' }; }
var YAKIN = { bahan: true, kemasan: true, kantongKosong: true, kantong: true, susut: true };
function ukur(keadaan, jalur, fungsi, r) {
  H.diukur[fungsi] = true;
  if (!r || r.tolak) { H.baris.push({ keadaan: keadaan, jalur: jalur, fungsi: fungsi, ac: 0, tolak: String((r && r.tolak) || 'kosong').slice(0, 90) }); return; }
  var ac = 0, bertahap = false;
  if (r.kelompok) { var P = kpPotong(r.kelompok, dokDiCache, new Date(Date.now())); if (P.tolak) { salah(jalur + ': kelompok tidak bisa dipecah — ' + P.tolak); return; } ac = Math.max.apply(null, P.potongan.map(function (x) { return x.get; })); bertahap = P.potongan.length; }
  // tutup buku bertahap (rancangan Okt 2026) — rules v7: PINTU tutup buku ditulis di kiriman yang pertama memuatnya (sesudah sanggahan rules 7 Okt: kiriman 2
  // bila berita acara baru dikirim sendirian dulu); kiriman sesudahnya dinilai dengan pintu itu sudah di server (cache), biayanya dihitung seperti server
  var iP = r.kiriman ? r.kiriman.findIndex(function (k) { return (k.dokumen || []).some(function (x) { return x.koleksi === 'pengaturan' && String(x.data.id) === 'pintuBuku'; }); }) : -1;
  var pintuK = iP >= 0 ? r.kiriman[iP].dokumen.filter(function (x) { return x.koleksi === 'pengaturan' && String(x.data.id) === 'pintuBuku'; }) : [];
  var pintuLama = dokDiCache('pengaturan', 'pintuBuku');
  var nilaiK = function (k, i) { if (i > iP && pintuK.length) terapkanKeCache(pintuK); var v = { g: nilaiKunci(k.dokumen || [], k.hapus || []).perluGet, j: jagaKunci(k.dokumen || [], k.hapus || []) };
    if (i > iP && pintuK.length) terapkanKeCache(pintuLama ? [{ koleksi: 'pengaturan', data: pintuLama }] : [{ koleksi: 'pengaturan', hapus: 'pintuBuku' }]); return v; };
  var NK = r.kiriman ? r.kiriman.map(nilaiK) : null;
  if (r.kiriman) { ac = Math.max.apply(null, NK.map(function (v) { return v.g; })); bertahap = r.kiriman.length; }
  else if (!r.kelompok) ac = butuhGet(r.dokumen || [], r.hapus || []);
  var jaga = r.kelompok ? null : r.kiriman ? (NK.map(function (v) { return v.j; }).filter(Boolean)[0] || null) : jagaKunci(r.dokumen || [], r.hapus || []);
  if (keadaan === 'B' && (r.kelompok ? r.kelompok.some(function (x) { return jagaKunci(x.dokumen, x.hapus) && jagaKunci(x.dokumen, x.hapus).terkunci; }) : (jaga && jaga.terkunci))) salah(jalur + ' (B): logika MENGIRIM catatan bulan terkunci — layar menawarkan tindakan yang pasti ditolak server');
  H.baris.push({ keadaan: keadaan, jalur: jalur, fungsi: fungsi, ac: ac, bertahap: bertahap, dijaga: !!(jaga && jaga.gagal) });
}
function jalankan(keadaan) {
  pasok('aturanToko', aturan0.concat(keadaan === 'B' ? [{ id: 'kunciPeriode', sampaiBulan: '2026-08', riwayat: [] }] : []));
  var sK = function (nn) { var ik = ikatKarcis({ keranjang: [], antrean: [], aktifId: 1, idBerikut: 2 }, '2000', KINI); return susunRinciDokumen({ karcis: ik.karcis, keranjang: literan(nn), cara: 'Tunai', pelanggan: '', potongan: 0, uang: 0 }, W); };
  ukur(keadaan, 'rinci karcis Agustus · 8 literan berkantong', 'susunRinciDokumen', sK(8));
  ukur(keadaan, 'rinci karcis Agustus · 9 literan berkantong', 'susunRinciDokumen', sK(9));
  ukur(keadaan, 'tarik balik rincian Agustus · 12 baris + 12 kantong', 'susunUrungRinci', susunUrungRinci({ grupNota: 'gr', asliId: 2100 }, W));
  ukur(keadaan, 'perbaiki cara bayar karcis Agustus', 'susunPerbaikanKarcis', susunPerbaikanKarcis({ karcis: { id: '2000' }, cara: 'Kredit', pelanggan: 'Pelanggan Kini Contoh', keranjang: [] }, W));
  // paket A (JI-2): karcis Agustus di hari yang SUDAH DITUTUP — dokumen koreksi tutup hari (bertanggal bulan itu, +1 pemeriksaan) ikut kiriman dan ikut dihitung
  // SEBELUM batas 18 diperiksa: 7 literan + sisa + asli + tutupHari = 17; 8 literan = 19 → ditolak jujur
  (function () { var Fk = foto();
    terapkanKeCache([{ koleksi: 'penjualan', data: nota(2300, '2026-08-25', '', 650000, { jenis: 'kasir_darurat_nominal', merkSumber: null, totalKg: 0, perangkat: 'd-contoh' }) },
      { koleksi: 'tutupHari', data: { id: '2026-08-25', tanggal: '2026-08-25', jam: '21:00', selisih: 0, selisihLaci: 0, kasSeharusnya: 1000000, kasFisikLaci: 1000000, sistemBaru: true, aturanSusulan: 2 } }]);
    var sKt = function (nn) { var ik = ikatKarcis({ keranjang: [], antrean: [], aktifId: 1, idBerikut: 2 }, '2300', KINI); if (!ik.karcis) return { tolak: ik.kabar };
      return susunRinciDokumen({ karcis: Object.assign({}, ik.karcis, { nominalBaru: '600000', alasanNominal: 'salah ketik' }), keranjang: literan(nn), cara: 'Tunai', pelanggan: '', potongan: 0, uang: 0 }, W); };
    ukur(keadaan, 'rinci karcis Agustus hari ditutup · 7 literan, nominal dibetulkan (+ tutupHari)', 'susunRinciDokumen', sKt(7));
    ukur(keadaan, 'rinci karcis Agustus hari ditutup · 8 literan, nominal dibetulkan (+ tutupHari)', 'susunRinciDokumen', sKt(8));
    var ikP = ikatKarcis({ keranjang: [], antrean: [], aktifId: 1, idBerikut: 2 }, '2300', KINI);
    ukur(keadaan, 'perbaiki karcis Agustus hari ditutup · Tunai jadi bon (+ tutupHari)', 'susunPerbaikanKarcis', susunPerbaikanKarcis({ karcis: ikP.karcis || { id: '2300' }, cara: 'Kredit', pelanggan: 'Pelanggan Kini Contoh', keranjang: [] }, W));
    ukur(keadaan, 'batal karcis Agustus hari ditutup (+ tutupHari)', 'susunBatalKarcis', susunBatalKarcis(2300, 'salah ketik', W));
    pulih(Fk); })();
  var O = semuaOrang(KINI); var lama = O.find(function (o) { return o.nama === 'Pelanggan Lama Contoh'; }), kini = O.find(function (o) { return o.nama === 'Pelanggan Kini Contoh'; });
  ukur(keadaan, 'SATUKAN nama dengan 60 nota Agustus', 'susunGabung', susunGabung(KINI, kini.kunci, lama.kunci, W));
  ukur(keadaan, 'hapus nama dengan 60 nota Agustus', 'susunHapusNama', susunHapusNama(KINI, lama.kunci, W, true));
  ukur(keadaan, 'koreksi adukan Agustus · 12 hasil', 'susunKoreksiAdukan', susunKoreksiAdukan('ad', '2000000', 'lupa upah', W));
  ukur(keadaan, 'hapus adukan Agustus · 12 hasil berkantong', 'susunHapusAdukan', susunHapusAdukan('ad', 'salah catat', W));
  ukur(keadaan, 'adukan BARU bertanggal Agustus · 8 hasil berkantong', 'susunSimpanAdukan', susunSimpanAdukan(drafAduk(8, '2026-08-30'), W, YAKIN));
  ukur(keadaan, 'adukan BARU bertanggal Agustus · 12 hasil berkantong', 'susunSimpanAdukan', susunSimpanAdukan(drafAduk(12, '2026-08-30'), W, YAKIN));
  ukur(keadaan, 'koreksi kedatangan Agustus', 'susunSimpanMasuk', susunSimpanMasuk(Object.assign(drafDariKedatangan(5001), { alasan: 'salah ketik' }), W, true));
  ukur(keadaan, 'catatan untuk pemasok + klaim pada kedatangan Agustus', 'susunCatatanPemasok', susunCatatanPemasok(5002, { baris: [{ jenis: 'kurang', merk: 'Beo', jumlah: '10', satuan: 'kg', ket: 'uji' }], cara: 'catat', status: 'diminta' }, W));
  ukur(keadaan, 'potong bon / retur ke pemasok pada kedatangan Agustus', 'susunPotong', (function () { var b = ambilSemuaBatch().find(function (x) { return String(x.id) === '5002'; }); return susunPotong(5002, [{ merk: b.merkList[0].merk, kg: 1 }], 'klaim', 'uji akses', W); })());
  ukur(keadaan, 'hapus kedatangan Agustus', 'susunHapusKedatangan', susunHapusKedatangan(5002, 'salah catat', W));
  ukur(keadaan, 'koreksi HPP satu nama (kedatangan terakhir Agustus)', 'susunKoreksiHpp', susunKoreksiHpp('Beo', '13100', 'salah ketik', W, true));
  ukur(keadaan, 'koreksi HPP massal · 2 nama kedatangan Agustus', 'susunKoreksiMassal', susunKoreksiMassal({ Beo: '13100', Cendana: '13200' }, 'salah ketik', W));
  ukur(keadaan, 'hapus beli kantong Agustus', 'susunHapusBeli', susunHapusBeli(7900, 'salah catat', W, true));
  ukur(keadaan, 'bayar upah dengan hari kerja Agustus', 'susunBayarUpah', susunBayarUpah('Pekerja Contoh', 'semua', W));
  ukur(keadaan, 'karantina layak jual (retur Agustus)', 'susunPutusKarantina', susunPutusKarantina(8000, 'layak_jual', 'ternyata kering', W, 'layak_jual'));
  ukur(keadaan, 'bon lama pemasok bertanggal Agustus', 'susunBonLama', susunBonLama({ pemasok: 'PEMASOK CONTOH', ketik: '5.000.000', tgl: '2026-08-10' }, W));
  ukur(keadaan, 'retur hari ini untuk nota Agustus (pembalik)', 'susunRetur', susunRetur(Object.assign(returAwal(), { rtNotaId: 1001, ketik: '5', rtAlasan: 'kualitas', rtKondisi: 'utuh', rtPenyelesaian: 'refund' }), W));
  ukurBerulang(keadaan);
}
// ---- jalur ber-PERULANGAN (owner 25 Sep: jumlah dokumen bisa membesar → diukur langsung, bukan dicatat). Cache dipotret & dipulihkan tiap keadaan.
function foto() { var f = { ls: localStorage.getItem('miqbal_titik_kas_v1') }; KOLEKSI.forEach(function (k) { f[k.nama] = cacheMentah(k.cache).slice(); }); return f; }
function pulih(f) { KOLEKSI.forEach(function (k) { pasok(k.nama, f[k.nama]); }); if (f.ls === null) localStorage.removeItem('miqbal_titik_kas_v1'); else localStorage.setItem('miqbal_titik_kas_v1', f.ls); __KINI = new Date('2026-09-24T10:00:00+07:00').getTime(); }
function pada(iso) { __KINI = new Date(iso).getTime(); }
function jam(iso) { var n0 = 80000; return { tanggal: kpWib(new Date(iso)).iso, jam: '10:00', kini: new Date(iso).toISOString(), idUnik: function () { n0 += 1; return n0; } }; }
function masukCache(dok) { terapkanKeCache(dok.map(function (d) { return { koleksi: d.koleksi, data: d.data }; })); }
function ukurBerulang(keadaan) {
  var F = foto(); var kunciB = keadaan === 'B' ? [{ id: 'kunciPeriode', sampaiBulan: '2026-08', riwayat: [] }] : [];
  // nota owner (tanpa batas baris): 40 baris literan berkantong + bayar sebagian — semua bertanggal HARI INI
  // B2 (owner 17 Nov 2026): bayar kurang ikut KR1 — Pembeli Contoh belum terdaftar, owner membuka kredit sekali (tanda kreditDibukaOwner) supaya jalurnya tetap terukur
  var sN = { keranjang: literan(40), pelanggan: 'Pembeli Contoh', cara: 'Tunai', uang: 1000, potongan: 0, batasBaris: 0, kreditDibuka: true };
  var rn = simpanNota(sN, W); ukur(keadaan, 'nota hari ini · 40 baris literan berkantong + bayar sebagian (' + (rn.dokumen ? rn.dokumen.length : 0) + ' catatan)', 'simpanNota', rn); H.diukur.susunNotaDokumen = true;   // simpanNota = alasanTolak + susunNotaDokumen
  if (rn.dokumen) { masukCache(rn.dokumen);
    ukur(keadaan, 'batal nota barusan · 40 baris (+ 40 kantong & bayar sebagian dicabut)', 'susunPembatalan', susunPembatalan(rn.patch.notaTerakhir, 'uji ukur', W)); }
  // "ini dia": nota tanpa nama hari ini, 40 baris satu grupNota
  var tanpa = []; for (var q = 0; q < 40; q++) tanpa.push(nota(60000 + q, W.tanggal, '', 70000, { grupNota: 'g-ukur' })); pasok('penjualan', cacheMentah('penjualan').concat(tanpa));
  var org = semuaOrang(KINI).find(function (x) { return x.nama === 'Pelanggan Kini Contoh'; });
  ukur(keadaan, 'ini dia · nota tanpa nama hari ini 40 baris', 'susunIniDia', susunIniDia(KINI, 'g-ukur', org && org.kunci));
  // cocokkan stok: SEMUA beras & SEMUA kemasan berubah
  ['tumpukan', 'kemasan'].forEach(function (tab) { var bc = barangCocok(tab), Hc = {}, Al = {}; bc.forEach(function (b) { Hc[b.kunci] = String(Math.max(0, b.sistem - 1)); Al[b.kunci] = 'uji ukur'; });
    ukur(keadaan, 'cocokkan stok hari ini · semua ' + tab + ' berubah (' + bc.length + ' barang)', 'susunSimpanCocok', susunSimpanCocok(tab, Hc, Al, W, { sebagian: true, ganda: true })); });
  // putaran 27: cocokkan WADAH — delapan wadah berisi tiga merek asal, semuanya susut di atas batas: penyesuaianStok per merek × wadah (perulangan) + titik samakan
  var wdAwal = cacheMentah('wadah'); pasok('wadahLiteran', wdAwal.concat(aturWadah().daftar.map(function (x, i) { return { id: 'wu' + i, tanggal: W.tanggal, jam: '06:00', wadah: x, tipe: 'isi', isiKg: 50, komposisi: { Angsa: 20, Beo: 20, Cendana: 10 } }; })));
  (function () { var bw = barangCocok('wadah'), Hw = {}, Aw = {}; bw.forEach(function (b) { Hw[b.kunci] = '40'; Aw[b.kunci] = 'uji ukur'; });
    ukur(keadaan, 'cocokkan wadah hari ini · ' + bw.length + ' wadah × 3 merek asal susut', 'susunSimpanCocok', susunSimpanCocok('wadah', Hw, Aw, W, { sebagian: true, ganda: true, aneh: true, susutPositif: true })); })();
  pasok('wadahLiteran', wdAwal);
  // tutup hari: timbang cepat (paling banyak 3 merek terlaris hari ini) beda semua + amankan laci
  pasok('penjualan', cacheMentah('penjualan').concat(['Angsa', 'Beo', 'Cendana'].map(function (m, i) { return nota(61000 + i, W.tanggal, '', 700000, { merkSumber: m }); })));
  localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-09-23', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
  var tb = {}; barangTimbang(W.tanggal).forEach(function (m) { tb[m.merk] = String(Math.max(0, m.sistem - 3)); });
  var DT = { lembar: { 100000: 40 }, receh: 0, alasan: 'uji ukur', rekPilih: '', rekNyata: '', sisih: null, timbang: tb, status: { laci: 'beres', timbang: 'beres', amankan: 'beres' } };
  ukur(keadaan, 'tutup hari · ' + Object.keys(tb).length + ' merek ditimbang beda + amankan laci', 'susunTutup', susunTutup(DT, W, true));
  if (keadaan === 'A') { pada('2026-09-01T00:30:00+07:00'); var W1 = jam('2026-09-01T00:30:00+07:00');
    ukur('A', 'tutup hari lewat tengah malam 1 Sep 00.30 (hari baru, bukan 31 Agu)', 'susunTutup', susunTutup(DT, W1, true)); pulih(F); }
  pulih(F);
  // tutup buku 2026 pada 5 Jan 2027: pembuka piutang = tanggal utang TERTUA (lama) → 1 pemeriksaan per nama berutang
  [25, 10].forEach(function (nn) {
    var bon = []; for (var q = 0; q < nn; q++) bon.push(nota(9000 + q, '2026-08-' + String(2 + (q % 20)).padStart(2, '0'), 'Pengutang Contoh ' + q, 200000, { caraBayar: 'Kredit' }));
    pasok('penjualan', cacheMentah('penjualan').concat(bon));
    // siap 2027 (A1): hari berjualan tanpa tutup hari wajib diputus "diterima apa adanya" — tanpa putusan susunKunci menolak di pintu masuk
    var tH = {}; ambilTutupHari().forEach(function (t) { tH[t.tanggal] = 1; }); var ph = {}; ambilPenjualan().forEach(function (p) { if (p.tanggal && !tH[p.tanggal]) ph[p.tanggal] = { jenis: 'diterima', alasan: 'kotak pasir — hari contoh tanpa tutup hari' }; });
    pasok('aturanToko', aturan0.concat(kunciB, [{ id: 'putusanHari', hari: ph }]));
    // siap 2027 (A5): kantong yang minus di kotak pasir ini dicukupkan dulu (gerbang g6 menolak tutup buku selama ada buku minus)
    [[hitungStokBahanKemasan('2026-12-31'), 'stokBahanKemasan'], [hitungStokBahanLiteran('2026-12-31'), 'stokBahanLiteran']].forEach(function (x) { Object.keys(x[0]).forEach(function (j) { if (x[0][j].sisaPcs < 0) terapkanKeCache([{ koleksi: x[1], data: { id: 'cukup-' + j, tipe: 'beli', jenis: j, jumlah: -x[0][j].sisaPcs, hargaTotal: 0, tanggal: '2026-12-01' } }]); }); });
    pada('2027-01-05T10:00:00+07:00'); var W27 = jam('2027-01-05T10:00:00+07:00');
    // 39b no. 12: tutup buku menolak bila uang per tempat 31 Des tidak bisa dihitung — keadaan wajar = tutup hari 31 Des sudah menyetel titik kas
    localStorage.setItem('miqbal_titik_kas_v1', JSON.stringify({ tanggal: '2026-12-31', laci: 2000000, brankas: 10000000, rekening: 3000000, amplop: 1000000 }));
    var rk = susunKunci(2026, { paraf: { owner: true, saksi: true }, saksi: 'Saksi Contoh', langkah: {} }, W27);
    ukur(keadaan, 'tutup buku 2026 pada 5 Jan 2027 · ' + nn + ' nama berutang', 'susunKunci', rk);
    if (keadaan === 'A' && nn === 10 && rk && !rk.tolak) {
      var gKunci = Math.max.apply(null, rk.kiriman.map(function (k) { return butuhGet(k.dokumen, []); })); var maxA = 0; for (var i = 0; i < rk.arsip.length; i += 18) maxA = Math.max(maxA, butuhGet([], rk.arsip.slice(i, i + 18).map(function (x) { return { koleksi: x.koleksi, id: x.id }; })));
      H.baris.push({ keadaan: 'A', jalur: 'arsip tutup buku · ' + rk.arsip.length + ' catatan, per potongan 18 (firebase POTONG)', fungsi: 'arsipkanBerkas', ac: maxA, bertahap: Math.ceil(rk.arsip.length / 18) });
      terapkanKeCache(rk.arsip.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; }));   // sesudah arsip: aslinya sudah tidak ada → pengembalian = create
      var maxP = 0; for (var j2 = 0; j2 < rk.arsip.length; j2 += 18) maxP = Math.max(maxP, butuhGet(rk.arsip.slice(j2, j2 + 18).map(function (x) { return { koleksi: x.koleksi, data: x.data }; }), []));
      H.baris.push({ keadaan: 'A', jalur: 'batal tutup buku: arsip dikembalikan per potongan 18', fungsi: 'pulihkanBerkas', ac: maxP, bertahap: Math.ceil(rk.arsip.length / 18) });
      masukCache(rk.dokumen); var bt = susunBatal(2026, [], W27); ukur('A', 'batal tutup buku · saldo pembuka ' + nn + ' nama ditarik', 'susunBatal', bt);
      if (bt && !bt.tolak && Math.max.apply(null, bt.kiriman.map(function (k) { return butuhGet(k.dokumen, k.hapus); })) > KP_BATAS_GET) salah('batal tutup buku: ada kiriman > 18 pemeriksaan — tutup buku bisa terkunci tanpa bisa dibatalkan');
    }
    // rancangan bertahap (owner 1 Okt: batas 18 per kiriman tetap): 25 nama berutang = DIPECAH, bukan ditolak — tiap kiriman ≤ 18 (baris di atas), paling sedikit 2 kiriman
    if (keadaan === 'A' && nn === 25 && !(rk && !rk.tolak && rk.kiriman && rk.kiriman.length >= 2)) salah('tutup buku 25 nama berutang tidak dipecah jadi beberapa kiriman (server pasti menolak > 18 sekali kirim)');
    pulih(F);
  });
}
jalankan('A'); jalankan('B');
// penjaga pusat: kiriman bulan lampau > 18 pemeriksaan tidak pernah dikirim, apa pun jalurnya
var lebih = []; for (var z = 0; z < 19; z++) lebih.push({ koleksi: 'penjualan', data: { id: 'x' + z, tanggal: '2026-08-02' } });
pasok('aturanToko', aturan0); var jg = jagaKunci(lebih, []); if (!jg || !jg.gagal) salah('penjaga pusat meloloskan kiriman 19 pemeriksaan kunci');
if (jagaKunci(lebih.slice(0, 18), [])) salah('penjaga pusat menolak kiriman 18 pemeriksaan (batasnya 18)');
print(JSON.stringify(H));
"""


def periksa_owner(teks_sumber=None):
    """→ (H, cacat). teks_sumber = {jalur: teks} pengganti berkas asli (kontrol)."""
    import subprocess, tempfile, bundel_baru, uji_kunci_periode
    cacat = []
    # (a) cakupan: tiap susun* yang menulis koleksi bertanggal punya baris di OWNER_JALUR
    kp = (teks_sumber or {}).get('baru/js/data/kunci-periode.js') or open(os.path.join(AKAR, 'baru/js/data/kunci-periode.js'), encoding='utf-8').read()
    KOL = dict(re.findall(r"(\w+): '(\w+)'", re.search(r'export const KP_KOLEKSI = \{(.*?)\};', kp, re.S).group(1)))
    F = pindai(teks_sumber)
    for nama, f in sorted(F.items()):
        if any(k in KOL for k, _ in f['tulis']) and nama not in OWNER_JALUR: cacat.append('jalur baru menulis koleksi bertanggal tanpa hitungan access call owner: %s (%s)' % (nama, f['berkas']))
    # (a2) arsip tutup buku (firebase.js, tidak lewat susun*): dipotong per KP_BATAS_GET di KEDUA arah — arsip (hapus asli) & pengembalian (tulis ulang asli)
    fb = (teks_sumber or {}).get('baru/js/data/firebase.js') or open(os.path.join(AKAR, 'baru/js/data/firebase.js'), encoding='utf-8').read()
    # rules v7: potongan menurut access call tiap catatan (kpPecahBiaya: ≤ POTONG catatan DAN ≤ KP_BATAS_GET access call; jalur pintu 3 per catatan)
    if 'const POTONG = KP_BATAS_GET;' not in fb or fb.count('kpPecahBiaya(biaya || daftar.map(() => 1), POTONG, KP_BATAS_GET)') < 2 or fb.count('daftar.slice(i, j)') < 2:
        cacat.append('arsip / pengembalian tutup buku tidak dipotong per KP_BATAS_GET (firebase.js POTONG + kpPecahBiaya) — satu potongan bisa > 18 pemeriksaan kunci')
    # (a3) kasir@ (kasir darurat, tidak disentuh putaran 25): SATU dokumen per permintaan REST → ≤ 1 pemeriksaan kunci per permintaan (batas 10).
    # kasir.html pensiun 3 Okt 2026 (owner) — kini halaman pengalih tanpa script, tidak mengirim apa pun.
    # Hemat baca (owner 7 Okt 2026, kasir-v33): nota lewat :commit — tetap SATU tulisan per permintaan (writes = satu dokumen karcis + transform capServer,
    # dibangun di SATU tempat kirimSatu). Commit kedua / batch / transaksi = banyak dokumen sekaligus → ukur ulang.
    for k in ('kasir-darurat-nominal.html',):
        t = (teks_sumber or {}).get(k) or open(os.path.join(AKAR, k), encoding='utf-8').read()
        satu = t.count('documents:commit') <= 1 and t.count('writes: [') <= 1 and (t.count('documents:commit') == 0 or "body: JSON.stringify({ writes: [{ update: { name: NAMA_DOK + item.koleksi + '/' + item.docId, fields: fields }," in t)
        if re.search(r':batchWrite|writeBatch|runTransaction', t) or not satu: cacat.append(k + ': kasir@ mengirim banyak dokumen sekaligus — hitungan "≤ 1 pemeriksaan kunci per permintaan" tidak berlaku lagi, ukur ulang')
    # (b) jsc: fungsi asli dua keadaan
    teks = dict((m, (teks_sumber or {}).get(m) or open(os.path.join(AKAR, m), encoding='utf-8').read()) for m in uji_kunci_periode.MODUL)
    js = uji_kunci_periode.satu_lingkup('\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(teks[m]) for m in uji_kunci_periode.MODUL]))
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write("var __KINI = new Date('2026-09-24T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n" + js + SKENARIO_OWNER); jalur = f.name
    r = subprocess.run([JSC, jalur], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(jalur)
    keluar = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not keluar.startswith('{'): return None, cacat + ['JSC JATUH (owner): ' + (r.stderr or r.stdout)[:600]]
    H = json.loads(keluar); cacat += H['salah']
    for b in H['baris']:
        if b['ac'] > BATAS_CI: cacat.append('owner %s · %s: %d pemeriksaan kunci > %d' % (b['keadaan'], b['jalur'], b['ac'], BATAS_CI))
    for nama, isi in OWNER_JALUR.items():
        if isi == 'diukur' and nama not in H['diukur']: cacat.append('OWNER_JALUR bilang %s diukur, skenarionya tidak ada' % nama)
    return H, cacat


def terburuk(H):
    out = {}
    for b in H['baris']:
        k = (b['jenis'], b['peran'])
        if k not in out or b['ac'] > out[k]['ac']: out[k] = dict(b, sama=[b['rincian']])
        elif b['ac'] == out[k]['ac']: out[k]['sama'].append(b['rincian'])
    return out


if __name__ == '__main__':
    if '--kiriman' in sys.argv:
        S0 = sumber_kirim()
        if '--kontrol' in sys.argv:
            def rusak(p, a, b): assert a in S0[p], 'kontrol basi: ' + a[:60]; return dict(S0, **{p: S0[p].replace(a, b, 1)})
            AK = 'baru/js/data/akses.js'; JL = 'baru/js/layar/jual-logika.js'; SA = 'baru/js/layar/stok-adukan-logika.js'
            K = {
                'batas baris nota dinaikkan ke 8': rusak(AK, 'export const BATAS_BARIS_NOTA_STAF = 7;', 'export const BATAS_BARIS_NOTA_STAF = 8;'),
                'batas hasil adukan dinaikkan ke 9': rusak(AK, 'export const BATAS_HASIL_ADUKAN_STAF = 8;', 'export const BATAS_HASIL_ADUKAN_STAF = 9;'),
                'pagar perangkat dikembalikan ke 20': rusak(AK, 'export const BATAS_KIRIM_STAF = BATAS_ACCESS_CALL - CADANGAN_ACCESS_CALL;', 'export const BATAS_KIRIM_STAF = BATAS_ACCESS_CALL;'),
                'penjaga baris selalu kosong': rusak(JL, "return b > 0 && nBaris > b ?", "return false && nBaris > b ?"),
                'alasanTolak tanpa penjaga baris': rusak(JL, "const lewat = alasanBatasBaris(s, s.keranjang.length) || alasanBatasDokumen(s, s.keranjang);", "const lewat = alasanBatasDokumen(s, s.keranjang);"),
                'baris literan menulis dokumen ketiga': rusak(JL, "    // PUTARAN 15: wadah yang DIJUAL", "    if (d.kemasanLiteran) dokumen.push({ koleksi: 'stokBahanLiteran', data: { id: d.id + 2, tipe: 'pakai' } });\n    // PUTARAN 15: wadah yang DIJUAL"),
                # paket 9 Des: kantong liter bonus baris karung = dokumen pakai yang sama dengan literan berkantong (2 dokumen per baris, terukur di skenario sendiri)
                'kantong liter bonus karung tidak terhitung (tanpa dokumen pakai)': rusak(JL, "    if (d.kemasanLiteran && d.jumlahKemasanLiteranDipakai > 0) {\n      dokumen.push({ koleksi: koleksiKantongLiteran(", "    if (d.kemasanLiteran && d.jumlahKemasanLiteranDipakai > 0 && d.jenis !== 'karung') {\n      dokumen.push({ koleksi: koleksiKantongLiteran("),
                'adukan tanpa penjaga hasil': rusak(SA, "if (Number(draf.batasHasil) > 0 && h.sahH.length > Number(draf.batasHasil)) return", "if (false) return"),
                'tindakan baru dibuka server tanpa hitungan': rusak(AK, "terimaAntar: ['penjagaLaci', 'karyawan'], pesanan: ['penjagaLaci'], kedatangan: ['penjagaLaci'] };", "terimaAntar: ['penjagaLaci', 'karyawan'], pesanan: ['penjagaLaci'], kedatangan: ['penjagaLaci'], cekBaru: ['penjagaLaci'] };"),   # v15: + kedatangan
                'karyawan boleh menulis aturan wadah': rusak(AK, "if (x.koleksi === 'wadahLiteran' && TIPE_WADAH_STAF.indexOf(String(d.tipe || '')) < 0) return { tolak: tolakTindakan('atur') };", ""),
                'karyawan boleh menulis kedatangan sungguhan sebagai batch lahir': rusak(AK, "if (x.koleksi === 'batchMasuk' && !batchLahir(d) && !(P === 'penjagaLaci' && batchTablet(d) && (hak.kedatangan || 'tidak') === 'sendiri')) return { tolak: tolakTindakan('kedatangan') };", ""),   # v15: + kedatangan tablet
                'jual.js mencatat nota tanpa batas baris': rusak('baru/js/layar/jual.js', 'const s0 = SBN(); const T0 = L.hitungTagihan(s0);', 'const s0 = S(); const T0 = L.hitungTagihan(s0);'),
                'jual.js: bon lama ikut kiriman nota tanpa mengurangi batas dokumen': rusak('baru/js/layar/jual.js', '{ uang: BL.uangNota, batasDok: s0.batasDok > 0 ? Math.max(1, s0.batasDok - 1) : s0.batasDok }', '{ uang: BL.uangNota }'),
                'jual.js: SBN tanpa batas baris (tinjauan 7 Okt)': rusak('baru/js/layar/jual.js', "return Object.assign(SB(), { negoAkun: a, negoHak: hakAkun(a, 'nego'),", "return Object.assign({}, S(), { negoAkun: a, negoHak: hakAkun(a, 'nego'),"),
                'stok.js menyimpan adukan tanpa batas hasil': rusak('baru/js/layar/stok.js', "Object.assign({}, d, { batasHasil: batasHasilAdukan(opsi.akun ? opsi.akun() : null), batasDok: batasDokumenKirim(opsi.akun ? opsi.akun() : null) })", 'd'),
                # belah kemasan (owner 10 Des 2026): kantong lama 'kembali' ikut batas dokumen sekali kirim adukan
                'stok.js menyimpan adukan tanpa batas dokumen (kantong kembali tak terhitung)': rusak('baru/js/layar/stok.js', ", batasDok: batasDokumenKirim(opsi.akun ? opsi.akun() : null) }), waktu(), st().yakinA);", " }), waktu(), st().yakinA);"),
                'adukan tanpa penjaga dokumen sekali kirim': rusak(SA, "if (Number(draf.batasDok) > 0 && dokumen.length > Number(draf.batasDok)) return", "if (false) return"),
                'kantong kembali tidak ditulis (skenario belah tidak mengukur apa pun)': rusak(SA, "  h.kembali.forEach((K) => { let id = w.idUnik();", "  [].forEach((K) => { let id = w.idUnik();"),
                # 39b no. 21 — penjaga sekali kirim per DOKUMEN
                'penjaga dokumen nota selalu kosong': rusak(JL, "const b = Number(s.batasDok) || 0; if (!(b > 0)) return '';", "return '';"),
                'tambah baris tanpa penjaga dokumen': rusak(JL, "alasanBatasBaris(s, keranjang.length) || alasanBatasDokumen(s, keranjang)", "alasanBatasBaris(s, keranjang.length)"),
                'alasanTolak tanpa penjaga dokumen': rusak(JL, "alasanBatasBaris(s, s.keranjang.length) || alasanBatasDokumen(s, s.keranjang)", "alasanBatasBaris(s, s.keranjang.length)"),
                'isian takar wadah aktif tanpa penjaga dokumen': rusak(JL, "const lewatA = alasanBatasTakar(s, dokumen, h); if (lewatA) return { tolak: lewatA };", ""),
                'batas dokumen akun dinaikkan ke 18': rusak(AK, "BATAS_KIRIM_STAF - 1 : 0);", "BATAS_KIRIM_STAF : 0);"),
                'pagar umum berkata "nota" untuk kiriman bukan nota': rusak(AK, "(D.some((x) => x.koleksi === 'penjualan') ? 'pecah jadi dua nota' : 'catat dalam dua kali')", "'pecah jadi dua nota'"),
                'jual.js mencatat nota tanpa batas dokumen': rusak('baru/js/layar/jual.js', 'batasDok: batasDokumenKirim(opsi.akun ? opsi.akun() : null), ', ''),
                'jual.js: panel isi ulang tanpa batas dokumen': rusak('baru/js/layar/jual.js', 'keranjang: SB, waktu:', 'keranjang: S, waktu:'),
                'tinjauan 30 Sep (c): pertanyaan tandai ditanya walau isian toh ditolak batas': rusak(JL, "    if (coba && coba.tolak && !coba.perluTandai) return { tolak: coba.tolak };\n", ""),
                'stok.js: panel isi ulang tanpa batas dokumen': rusak('baru/js/layar/stok.js', ", batasDok: batasDokumenKirim(opsi.akun ? opsi.akun() : null) });", " });"),
            }
            # putaran 25 — kiriman OWNER bulan lampau (sumber pengganti per berkas; berkas lain dibaca dari disk)
            def rusakO(p, a, b):
                t = open(os.path.join(AKAR, p), encoding='utf-8').read(); assert a in t, 'kontrol basi: ' + a[:60]; return {p: t.replace(a, b, 1)}
            KO = {
                'SATUKAN tanpa kirim bertahap': rusakO('baru/js/layar/pelanggan-logika.js', "  const kelompok = butuhGet(dokumen, hapus) > KP_BATAS_GET ? dokumen.map((d) => ({ dokumen: [d], hapus: [] })).concat(hapus.map((x) => ({ dokumen: [], hapus: [x] }))) : null;\n  return { dokumen, hapus, kelompok, patch: { kabar: '\"' + L.nama", "  const kelompok = null;\n  return { dokumen, hapus, kelompok, patch: { kabar: '\"' + L.nama"),
                'rinci karcis bulan lalu tanpa batas 18': rusakO('baru/js/layar/karcis-logika.js', "const g = butuhGet(dokumen); if (g > KP_BATAS_GET) return", "const g = butuhGet(dokumen); if (false) return"),
                'tarik balik rincian tanpa bertahap': rusakO('baru/js/layar/karcis-logika.js', "const kelompok = butuhGet(dokumen.concat(kor), hapus) > KP_BATAS_GET ?", "const kelompok = false ?"),
                'paket A (JI-2): rinci karcis menghitung batas 18 tanpa dokumen koreksi tutup hari': rusakO('baru/js/layar/karcis-logika.js', "const g = butuhGet(dokumen); if (g > KP_BATAS_GET) return", "const g = butuhGet(dokumen.filter((x) => x.koleksi !== 'tutupHari')); if (g > KP_BATAS_GET) return"),
                'koreksi adukan tanpa bertahap': rusakO('baru/js/layar/stok-adukan-logika.js', "const kelompok = butuhGet(dokumen) > KP_BATAS_GET ?", "const kelompok = false ?"),
                'adukan mundur tanpa batas 18': rusakO('baru/js/layar/stok-adukan-logika.js', "const g = butuhGet(dokumen); if (g > KP_BATAS_GET) return", "const g = butuhGet(dokumen); if (false) return"),
                'karantina bulan terkunci tetap mengirim retur': rusakO('baru/js/layar/stok-karantina-logika.js', "if (kunci) return kunci;\n    if (kqSudahRework(k))", "\n    if (kqSudahRework(k))"),
                'penjaga pusat tanpa batas 18': rusakO('baru/js/data/toko.js', "if (N.perluGet > KP_BATAS_GET) return { gagal: true,", "if (false) return { gagal: true,"),
                'arsip tutup buku dipotong 200 lagi': rusakO('baru/js/data/firebase.js', 'const POTONG = KP_BATAS_GET;', 'const POTONG = 200;'),
                'kasir darurat mengirim banyak dokumen sekaligus': rusakO('kasir-darurat-nominal.html', "method: 'PATCH'", "method: 'POST', jalur: 'documents:commit'"),
                'tutup buku tanpa batas 18 (saldo pembuka sekali kirim, tidak dipecah)': rusakO('baru/js/layar/tutup-buku-logika.js', "const Pt = kpPotong((pintu ? [{ dokumen: [pintu] }] : []).concat(P.dokumen.filter((x) => x !== tanda).map((x) => ({ dokumen: [x] }))", "const Pt = { potongan: [{ dokumen: P.dokumen.concat(penanda, [{ koleksi: 'tutupBukuAcara', data: acara }]), get: 0 }] } || kpPotong((pintu ? [{ dokumen: [pintu] }] : []).concat(P.dokumen.map((x) => ({ dokumen: [x] }))"),
                'arsip tutup buku tidak memecah menurut biaya pintu': rusakO('baru/js/data/firebase.js', "for (const [i, j] of kpPecahBiaya(biaya || daftar.map(() => 1), POTONG, KP_BATAS_GET)) {", "for (const [i, j] of kpPecahBiaya(daftar.map(() => 1), POTONG, KP_BATAS_GET)) {"),
                'nota owner bertanggal mundur (perulangan baris jadi pemeriksaan kunci)': rusakO('baru/js/layar/jual-logika.js', "d.id = w.idUnik(); d.trxId = trxId; d.tanggal = w.tanggal;", "d.id = w.idUnik(); d.trxId = trxId; d.tanggal = '2026-08-30';"),
                'jalur baru menulis koleksi bertanggal tanpa hitungan': rusakO('baru/js/layar/uang-logika.js', "// ==================== K4 · PINDAH UANG ====================", "export function susunSetoranBaru(w) { return { dokumen: [{ koleksi: 'setoranKas', data: { id: w.idUnik(), tanggal: w.tanggal, nominal: 1 } }] }; }\n// ==================== K4 · PINDAH UANG ===================="),
            }
            kode = 0
            for nama, src in K.items():
                _, c = periksa_kiriman(src)
                print(('BERBUNYI ' if c else 'DIAM!!   ') + nama + ' → ' + (c[0][:130] if c else '-'))
                if not c: kode = 3
            for nama, src in KO.items():
                _, c = periksa_owner(src)
                print(('BERBUNYI ' if c else 'DIAM!!   ') + '[owner] ' + nama + ' → ' + (c[0][:130] if c else '-'))
                if not c: kode = 3
            sys.exit(kode)
        H, c = periksa_kiriman(S0)
        if H:
            print('Kiriman bukan-owner — access call TERBURUK (batas Firebase %d, CI gagal bila > %d; batas nota %d baris, adukan %d hasil)' % (H['batas']['firebase'], BATAS_CI, H['batas']['baris'], H['batas']['hasil']))
            print('| kiriman | peran | dokumen | access call | yang mencapainya |'); print('|---|---|---|---|---|')
            for (j, p), b in sorted(terburuk(H).items()):
                print('| %s | %s | %d | **%d / 20** | %s |' % (j, p, b['dok'], b['ac'], b['sama'][0] + (' (+%d kombinasi lain)' % (len(b['sama']) - 1) if len(b['sama']) > 1 else '')))
            print('| denyut perangkat | ben, karyawan | 1 | 1 / 20 | satu dokumen perangkatStatus, tanpa jejak |')
            print('\ndokumen per baris nota: ' + ', '.join('%s %d' % x for x in sorted(H['perBaris'].items())) + ' · per hasil adukan: %d' % H['perHasil'])
        HO, co = periksa_owner()
        if HO:
            print('\nKiriman OWNER yang menyentuh bulan lampau (putaran 25) — pemeriksaan kunci get() per kiriman, dua keadaan (A tanpa kunci · B Agustus terkunci), CI gagal bila > %d' % BATAS_CI)
            print('| jalur | A | B |'); print('|---|---|---|')
            per = {}
            for b in HO['baris']: per.setdefault(b['jalur'], {})[b['keadaan']] = b
            sel = lambda b: '—' if not b else ('ditolak: ' + b['tolak'][:60] if 'tolak' in b else '%d / 20%s' % (b['ac'], ' · %d tahap' % b['bertahap'] if b.get('bertahap') else ''))
            for j, v in per.items(): print('| %s | %s | %s |' % (j, sel(v.get('A')), sel(v.get('B'))))
            print('\n%d fungsi penulis koleksi bertanggal: %d diukur, %d dengan alasan (OWNER_JALUR)' % (len(OWNER_JALUR), sum(1 for x in OWNER_JALUR.values() if x == 'diukur'), sum(1 for x in OWNER_JALUR.values() if x != 'diukur')))
        c = c + co
        if c: print('\nGAGAL:'); [print('   ✗ ' + x) for x in c]; sys.exit(2)
        print('\nLULUS: tidak ada kiriman bukan-owner di atas %d access call; tidak ada kiriman owner bulan lampau di atas %d pemeriksaan kunci, di kedua keadaan' % (BATAS_CI, BATAS_CI)); sys.exit(0)

    if '--baca' in sys.argv:
        B, semua = baca_per_layar()
        print('| layar | koleksi dibaca (dari %d) |' % len(semua)); print('|---|---|')
        for l, v in B.items(): print('| %s | %d: %s |' % (l, len(v), ', '.join(v)))
        tak = [k for k in semua if not any(k in v for v in B.values())]
        print('\ntidak dibaca layar mana pun:', ', '.join(tak) or '-'); sys.exit(0)
    F = pindai()
    if '--json' in sys.argv:
        print(json.dumps({n: {'berkas': f['berkas'], 'tulis': sorted(list(t) for t in f['tulis'])} for n, f in sorted(F.items())}, ensure_ascii=False, indent=1)); sys.exit(0)
    print('| berkas | fungsi | koleksi · bentuk |'); print('|---|---|---|')
    for n, f in sorted(F.items(), key=lambda x: (x[1]['berkas'], x[0])):
        per = {}
        for kol, b in sorted(f['tulis']): per.setdefault(kol, []).append(b)
        print('| %s | `%s` | %s |' % (f['berkas'].replace('-logika.js', ''), n, ' · '.join('%s %s' % (k, '/'.join(v)) for k, v in sorted(per.items()))))
    print('\n%d fungsi yang menulis' % len(F))
