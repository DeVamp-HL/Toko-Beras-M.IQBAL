#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_ganti_nama_pelanggan.py — B2 (owner 8 Des 2026): GANTI NAMA PELANGGAN = nama TAMPIL saja.
  · Kartu pelanggan owner punya "Ganti nama": SATU dokumen pelangganCatatan (id = kunci lama) dengan namaTampil; nota, bon, pesanan lama TIDAK ditulis ulang.
  · Semua layar (Pelanggan, Jual), struk baru, buku bon (+ pesan tagih WA), halaman cek bon, surat jalan, dan laporan menyebut nama baru (ntTampil).
  · Yang diketik / dipilih di Jual & Ganti pembeli = nama baru → ditulis atas nama TERCATAT (ntSimpan): orangnya tidak terbelah, bon masuk buku yang sama.
  · Nama baru tidak boleh sama dengan pelanggan lain (nama tercatat maupun nama tampilnya) — sarannya SATUKAN; SATUKAN & "Ini dia" menulis nama tercatat.
  · Nama di kartu (isian ejaan) tidak bisa dipakai untuk mengganti ke nama lain — ditunjukkan ke "Ganti nama".
KOTAK PASIR (NAMA & ANGKA CONTOH, bukan pelanggan toko), jam dikunci 19 Sep 2026 10:00 WIB.

    python3 alat-uji/uji_ganti_nama_pelanggan.py            → N lulus · 0 gagal
    python3 alat-uji/uji_ganti_nama_pelanggan.py --kontrol  → logika / layar yang dirusak wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_jual_baru  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
MODUL = list(dict.fromkeys(bundel_baru.lengkapi(uji_jual_baru.MODUL + ['baru/js/layar/pelanggan-logika.js', 'baru/js/layar/bon-logika.js', 'baru/js/layar/bon-publik-logika.js'])))
LAYAR = ['baru/js/layar/pelanggan.js', 'baru/js/layar/jual.js', 'baru/js/layar/laporan-logika.js', 'baru/js/layar/laba-pelanggan-logika.js', 'baru/js/layar/riwayat-logika.js', 'baru/js/layar/menu-logika.js',
         'baru/js/layar/dasbor-logika.js', 'baru/js/layar/tugas-staf-logika.js', 'baru/js/layar/pesanan-panel.js', 'baru/js/layar/gudang-logika.js']
BERKAS = list(dict.fromkeys(MODUL + LAYAR))
JAM = "var __KINI = new Date('2026-09-19T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"


def jual(i, tgl, nama, n, cara='Tunai', **k):
    d = {'id': i, 'trxId': 't' + str(i), 'tanggal': tgl, 'jam': '10:00', 'namaPelanggan': nama, 'caraBayar': cara, 'jenis': 'kemasan', 'namaProduk': 'Kembang', 'ukuranKemasan': 5,
         'jumlahUnit': 1, 'totalKg': 5, 'hargaTotal': n, 'hppTotalSaatJual': int(n * 0.9)}
    d.update(k); return d


KOTAK = {
    'penjualan': [jual(9001, '2026-09-10', 'Bu Contoh', 100000, 'Kredit'), jual(9002, '2026-09-12', 'Bu Contoh', 72000), jual(9003, '2026-09-15', 'bu contoh', 50000, 'Kredit'),
                  jual(9011, '2026-09-11', 'Pak Lain', 72000), jual(9021, '2026-09-19', '', 72000)],
    'piutangMutasi': [{'id': 9101, 'tipe': 'bayar', 'namaPelanggan': 'Bu Contoh', 'nominal': 20000, 'tanggal': '2026-09-16', 'jam': '11:00', 'caraBayar': 'Tunai', 'catatan': '', 'dicatatDi': 'sistem'}],
    'pelangganCatatan': [{'id': 'bu contoh', 'nama': 'Bu Contoh', 'catatan': 'langganan pagi', 'ciri': 'kerudung', 'rute': '', 'cip': ['kerudung'], 'arah': '', 'asli': '', 'kontak': '081200000000', 'biasa': ''}],
}

SKENARIO = r"""
var gagal = [], lulus = 0; var J = JSON.stringify;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 500) : '')); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
var nId = 9500; var W = { tanggal: '2026-09-19', jam: '10:00', kini: '2026-09-19T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var kini = new Date(Date.now());
var terapkan = function (r) { terapkanKeCache((r && r.dokumen) || []); if (r && r.hapus) terapkanKeCache(r.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); return r; };
var orang = function (k) { return semuaOrang(kini).find(function (o) { return o.kunci === k; }) || null; };
var bon = function (k) { return semuaBon(kini).find(function (b) { return b.kunci === k; }) || null; };
var namaJual = function () { return J(cacheMentah('penjualan').map(function (p) { return [p.id, p.namaPelanggan]; })) + J(cacheMentah('piutang').map(function (m) { return [m.id, m.namaPelanggan]; })); };
var O0 = orang('bu contoh'), B0 = bon('bu contoh'), N0 = namaJual(), nOrang0 = semuaOrang(kini).length;
ok('awal: "Bu Contoh" satu orang (3 nota, ejaan berbeda huruf = orang yang sama), bon 130.000; tanpa nama tampil ntTampil = namanya sendiri', !!O0 && O0.nama === 'Bu Contoh' && O0.namaSimpan === 'Bu Contoh' && B0.sisa === 130000 && ntTampil('Bu Contoh') === 'Bu Contoh' && ntSimpan('  Bu   Contoh ') === 'Bu Contoh', J([O0 && O0.nama, B0 && B0.sisa]));

// ---- 1 · tolak bentrok & isian salah
var T1 = susunGantiNama(kini, 'bu contoh', 'pak LAIN', W), T2 = susunGantiNama(kini, 'bu contoh', 'B', W), T3 = susunGantiNama(kini, 'bu contoh', 'Bu Contoh', W), T4 = susunGantiNama(kini, 'tidak ada', 'Siapa Saja', W);
ok('tolak: nama baru = nama pelanggan lain (beda huruf besar pun) → ditolak, menyebut orangnya & SATUKAN; satu huruf; nama yang sama; orang tidak ada', !!T1.tolak && /Pak Lain/.test(T1.tolak) && /SATUKAN/.test(T1.tolak) && T1.bentrok === 'pak lain' && !!T2.tolak && !!T3.tolak && /sudah namanya/.test(T3.tolak) && !!T4.tolak, J([T1, T2, T3, T4]));
// ---- 2 · ganti nama
var G = susunGantiNama(kini, 'bu contoh', 'Ibu  Contoh Baru', W);
ok('ganti nama → SATU dokumen pelangganCatatan (id kunci LAMA, nama tercatat tetap "Bu Contoh", namaTampil "Ibu Contoh Baru", isi kartu lain utuh); tidak ada nota / bon yang ditulis ulang',
  !G.tolak && G.dokumen.length === 1 && G.dokumen[0].koleksi === 'pelangganCatatan' && G.dokumen[0].data.id === 'bu contoh' && G.dokumen[0].data.nama === 'Bu Contoh' && G.dokumen[0].data.namaTampil === 'Ibu Contoh Baru'
  && G.dokumen[0].data.catatan === 'langganan pagi' && G.dokumen[0].data.kontak === '081200000000' && !G.hapus && /tidak ditulis ulang/i.test(G.patch.kabar), J(G));
terapkan(G);
var O1 = orang('bu contoh'), B1 = bon('bu contoh');
ok('sesudah: SEMUA catatan lama tetap atas nama tercatat (byte-sama), orangnya tetap SATU (kunci lama) dibaca atas nama baru: kunjungan & bon tidak berubah, tidak ada orang baru',
  namaJual() === N0 && semuaOrang(kini).length === nOrang0 && O1.nama === 'Ibu Contoh Baru' && O1.namaSimpan === 'Bu Contoh' && O1.kunjungan === O0.kunjungan && O1.total === O0.total && B1.sisa === B0.sisa && !orang('ibu contoh baru'), J([O1 && O1.nama, O1 && O1.kunjungan, B1 && B1.sisa]));
ok('ntTampil: nama tercatat (ejaan apa pun) → nama baru; nama lain apa adanya; ntSimpan: nama baru (ejaan apa pun) → nama tercatat', ntTampil('BU CONTOH') === 'Ibu Contoh Baru' && ntTampil('Pak Lain') === 'Pak Lain' && ntSimpan('ibu contoh baru') === 'Bu Contoh' && ntSimpan('Pak Lain') === 'Pak Lain' && ntDiganti('bu contoh') && !ntDiganti('Pak Lain'));
ok('Pelanggan: dicari lewat nama baru MAUPUN nama lama; kartuOrang membawa nama tercatat untuk mesin (faktur, cap, halaman)', susunWajah(kini, 'contoh baru').daftar.some(function (o) { return o.kunci === 'bu contoh'; }) && susunWajah(kini, 'bu contoh').daftar.some(function (o) { return o.kunci === 'bu contoh'; }) && kartuOrang(kini, 'bu contoh').namaSimpan === 'Bu Contoh' && kartuOrang(kini, 'bu contoh').nama === 'Ibu Contoh Baru');
// 2 Jan 2027: kartu orang yang diganti namanya bertanya ke gerbang kasir atas nama TERCATAT — kartu tanpa ciri tetapi berbatas bon owner = boleh berbon
var K0 = cacheMentah('pelangganCat').slice(); pasok('pelangganCatatan', K0.map(function (c) { return c.id === 'bu contoh' ? Object.assign({}, c, { ciri: '', cip: [], catatan: '', arah: '', rute: '', batasKredit: 500000 }) : c; }));
var KB = kartuOrang(kini, 'bu contoh'); ok('kartu orang berganti nama tanpa ciri, batas bon diisi owner → terdaftar & "kasir BOLEH mencatat bon" (sama dengan gerbang kasir atas nama tercatat)', KB.nama === 'Ibu Contoh Baru' && !KB.dikenali && KB.terdaftar === true && KB.terdaftar === fkTerdaftar('Bu Contoh') && /kasir BOLEH mencatat bon/.test(KB.bonTeks), J([KB.nama, KB.dikenali, KB.terdaftar, KB.bonTeks]));
pasok('pelangganCatatan', K0);
// ---- 3 · nama baru tidak bisa dipakai orang lain / orang baru
var T5 = susunGantiNama(kini, 'pak lain', 'IBU CONTOH BARU', W), T6 = susunOrangBaru(kini, 'Ibu Contoh Baru', W);
ok('nama baru dijaga: orang lain tidak boleh diganti ke nama tampil itu; "orang baru" dengan nama itu ditolak (buka kartunya)', !!T5.tolak && /Ibu Contoh Baru/.test(T5.tolak) && !!T6.tolak && /sudah ada/.test(T6.tolak), J([T5, T6]));
// ---- 4 · Jual: yang diketik / dipilih → nama tercatat
var s0 = keadaanAwal(); var P1 = gantiPelanggan(s0, 'ibu contoh baru'), P2 = gantiPelanggan(s0, 'Pak Lain'), D1 = daftarPelanggan('contoh baru'), d1 = D1.find(function (o) { return o.kunci === 'bu contoh'; });
ok('Jual: pembeli diketik "ibu contoh baru" → keadaan memegang nama TERCATAT "Bu Contoh" (nota & bon masuk orang yang sama); daftar nama dicari lewat nama baru, digambar nama baru, nilai pilihannya nama tercatat',
  P1.pelanggan === 'Bu Contoh' && P2.pelanggan === 'Pak Lain' && !!d1 && d1.tampil === 'Ibu Contoh Baru' && kunciPelanggan(d1.nama) === 'bu contoh' && d1.nama !== d1.tampil && d1.sisaBon === 130000, J([P1.pelanggan, D1]));
// B2 betulkan: Pesanan — saring lewat nama baru menemukan pesanan yang tercatat atas nama lama (aktif & sudah jadi nota); kabar catat jual menyebut nama baru
terapkanKeCache([{ koleksi: 'pesanan', data: { id: 'ps-t1', tanggal: '2026-09-19', jam: '09:00', namaPelanggan: 'Bu Contoh', status: 'dipesan', baris: [], isi: 'contoh isi pesanan' } },
  { koleksi: 'pesanan', data: { id: 'ps-t2', tanggal: '2026-09-12', jam: '09:00', namaPelanggan: 'Bu Contoh', status: 'dibayar', trxIdJual: 't9002', baris: [], isi: 'contoh isi pesanan' } }]);
var PA1 = poDaftarAktif('contoh baru'), PA2 = poDaftarAktif('bu contoh'), PA3 = poDaftarAktif('pak lain'), PN1 = daftarPesananJadiNota('Ibu Contoh Baru', '2026-09-19'), IK1 = ikatPesanan(s0, 'ps-t1');
ok('Pesanan: saring "contoh baru" (nama baru) & "bu contoh" (nama lama) menemukan pesanan tercatat atas nama lama; nama lain tidak; daftar jadi nota disaring nama baru; kabar catat jual menyebut nama baru',
  PA1.some(function (o) { return o.id === 'ps-t1'; }) && PA2.some(function (o) { return o.id === 'ps-t1'; }) && !PA3.length && PN1.some(function (o) { return o.id === 'ps-t2'; }) && /pesanan Ibu Contoh Baru/.test(IK1.kabar) && IK1.pelanggan === 'Bu Contoh',
  J([PA1.length, PA2.length, PN1.length, IK1.kabar]));
terapkanKeCache([{ koleksi: 'pesanan', hapus: 'ps-t1' }, { koleksi: 'pesanan', hapus: 'ps-t2' }]);
var GP1 = gpPeriksa({ trxId: 't9021' }, 'Ibu Contoh Baru');
ok('Ganti pembeli: nota tanpa nama diberi nama baru → ditulis atas nama tercatat', !GP1.tolak && GP1.baru === 'Bu Contoh', J(GP1));
// ---- 5 · struk, buku bon, pesan tagih, cek bon
var K1 = susunStruk(notaDari({ trxId: 't9003' }), stAtur(), null).kertas.map(function (x) { return x.trim(); });
ok('struk (dicetak sesudah ganti nama): "Pembeli: Ibu Contoh Baru" & baris bon "a.n. / Sisa bon" menyebut nama baru; nama lama tidak tampil', K1.indexOf('Pembeli: Ibu Contoh Baru') >= 0 && !K1.some(function (x) { return /Bu Contoh\b/.test(x) && !/Ibu Contoh Baru/.test(x); }), J(K1));
var PT = pesanTagih(kini, 'bu contoh'), BB = susunBayarBon(kini, 'bu contoh', '30000', 'Tunai', '', '', W);
ok('buku bon: pesan tagih WhatsApp "a.n. Ibu Contoh Baru"; bayar bon ditulis atas nama TERCATAT, kabarnya menyebut nama baru', !!PT && /a\.n\. Ibu Contoh Baru/.test(PT.teks) && !BB.tolak && BB.dokumen[0].data.namaPelanggan === 'Bu Contoh' && /Ibu Contoh Baru/.test(BB.patch.kabar), J([PT && PT.teks, BB]));
var R1 = bpRingkas('Bu Contoh', kini); var dokLama = Object.assign({ id: 'KODECONTOHKODECONTOH22' }, R1, { nama: 'Ibu Contoh Baru', diperbarui: 'x' }); terapkanKeCache([{ koleksi: 'bonPublik', data: dokLama }]);
var PW = bpPerluTulis(kini, W); terapkanKeCache([{ koleksi: 'bonPublik', hapus: 'KODECONTOHKODECONTOH22' }]);
ok('halaman cek bon: ringkasan atas nama baru (kunci lama); dokumen bernama baru ditulis ulang lewat KUNCI-nya (sisa tetap 130.000, tidak jadi 0)', !!R1 && R1.nama === 'Ibu Contoh Baru' && R1.kunci === 'bu contoh' && R1.sisa === 130000 && PW.length === 0, J([R1, PW]));
// ---- 6 · kartu: isian nama
var SK1 = susunSimpanKartu(kini, 'bu contoh', { nama: 'Bu Contoh', cip: ['kerudung'], catatan: 'langganan pagi', arah: '', asli: '', kontak: '081200000000', biasa: '' }, W);
var SK2 = susunSimpanKartu(kini, 'bu contoh', { nama: 'IBU contoh baru', cip: ['kerudung'], catatan: 'langganan pagi', arah: '', asli: '', kontak: '081200000000', biasa: '' }, W);
var SK3 = susunSimpanKartu(kini, 'bu contoh', { nama: 'Orang Lain Sama Sekali', cip: ['kerudung'], catatan: 'x', arah: '', asli: '', kontak: '', biasa: '' }, W);
ok('simpan kartu: nama tercatat → nama tampil tetap ikut; ejaan nama tampil → nama tercatat tetap, nama tampil dirapikan; nama lain → ditolak, ditunjuk ke "Ganti nama"',
  !SK1.tolak && SK1.dokumen[0].data.nama === 'Bu Contoh' && SK1.dokumen[0].data.namaTampil === 'Ibu Contoh Baru' && !SK2.tolak && SK2.dokumen[0].data.nama === 'Bu Contoh' && SK2.dokumen[0].data.namaTampil === 'IBU contoh baru' && SK2.dokumen[0].data.id === 'bu contoh'
  && !!SK3.tolak && /Ganti nama/.test(SK3.tolak), J([SK1, SK2, SK3]));
// ---- 7 · SATUKAN & Ini dia menulis nama TERCATAT
var GB = susunGabung(kini, 'bu contoh', 'pak lain', W); var ID = susunIniDia(kini, 't9021', 'bu contoh');
ok('SATUKAN "Pak Lain" ke orang yang namanya sudah diganti → nota ditulis atas nama TERCATAT "Bu Contoh" (bukan nama tampil — kalau nama tampil, orangnya terbelah); kartu tetap membawa nama tampil',
  !GB.tolak && GB.dokumen.filter(function (d) { return d.koleksi === 'penjualan'; }).every(function (d) { return d.data.namaPelanggan === 'Bu Contoh'; }) && GB.dokumen.some(function (d) { return d.koleksi === 'pelangganCatatan' && d.data.nama === 'Bu Contoh' && d.data.namaTampil === 'Ibu Contoh Baru'; }), J(GB));
ok('"Ini dia" (nota tanpa nama ditempelkan ke orangnya) → ditulis atas nama tercatat, kabarnya nama baru', !ID.tolak && ID.dokumen.every(function (d) { return d.data.namaPelanggan === 'Bu Contoh'; }) && /Ibu Contoh Baru/.test(ID.patch.kabar), J(ID));
// ---- 8 · kembalikan nama lama
var KB = susunGantiNama(kini, 'bu contoh', 'Bu Contoh', W);
ok('kembalikan nama lama → nama tampil dilepas dari kartu (kunci & nama tercatat tetap)', !KB.tolak && KB.dokumen[0].data.namaTampil === undefined && KB.dokumen[0].data.nama === 'Bu Contoh' && KB.dokumen[0].data.id === 'bu contoh', J(KB));
terapkan(KB);
ok('sesudah dikembalikan: tampil lagi "Bu Contoh" di mana-mana', orang('bu contoh').nama === 'Bu Contoh' && ntTampil('bu contoh') === 'bu contoh' && ntSimpan('Ibu Contoh Baru') === 'Ibu Contoh Baru');
// ---- 9 · B2 betulkan: nama PEMESAN yang belum jadi orang (pesanan belum selesai / order rutin) — pesanan itu kelak dicatat atas nama orang yang diganti
terapkanKeCache([{ koleksi: 'pesanan', data: { id: 'ps-g1', namaPelanggan: 'Bu Pemesan', status: 'dipesan', baris: [], isi: 'contoh' } }, { koleksi: 'pesanan', data: { id: 'ps-g2', namaPelanggan: 'Bu Selesai', status: 'dibayar', trxIdJual: 't9', baris: [], isi: 'contoh' } },
  { koleksi: 'orderRutin', data: { id: 'or-g1', namaPelanggan: 'Pak Rutin', ulang: 'mingguan', hari: 1, mulai: '2026-09-01', baris: [], isi: 'contoh', aktif: false } }]);
var GP1 = susunGantiNama(kini, 'bu contoh', 'bu  PEMESAN', W), GP2 = susunGantiNama(kini, 'bu contoh', 'Bu Pemesan', W, true), GP3 = susunGantiNama(kini, 'bu contoh', 'Pak Rutin', W), GP4 = susunGantiNama(kini, 'bu contoh', 'Bu Selesai', W);
ok('nama pemesan dijaga: pesanan belum selesai / order rutin (berhenti pun) atas nama itu → minta ketukan kedua (orangnya sama?), tanpa menulis; ketukan kedua → ganti nama jalan; pesanan yang sudah jadi nota tidak menahan',
  GP1.perluYakin === true && /pesanan yang belum selesai/.test(GP1.tolak) && /ketuk SIMPAN sekali lagi/.test(GP1.tolak) && !GP1.dokumen && !GP2.tolak && GP2.dokumen[0].data.namaTampil === 'Bu Pemesan'
  && GP3.perluYakin === true && /order rutin/.test(GP3.tolak) && !GP4.tolak && GP4.dokumen[0].data.namaTampil === 'Bu Selesai', J([GP1, GP2.tolak, GP3, GP4.tolak]));
print(J({ lulus: lulus, gagal: gagal }));
"""


def baca(ganti=None):
    t = dict((b, open(os.path.join(AKAR, b), encoding='utf-8').read()) for b in BERKAS)
    for b, pasangan in (ganti or {}).items():
        for lama, baru in pasangan:
            assert t[b].count(lama) == 1, 'kontrol basi: ' + b + ' · ' + lama[:80] + ' (' + str(t[b].count(lama)) + '×)'
            t[b] = t[b].replace(lama, baru, 1)
    return t


def jalan_jsc(t):
    js = '\n'.join([bundel_baru.PRELUDE] + ['\n// ===== ' + m + ' =====\n' + bundel_baru.polos(t[m]) for m in MODUL])
    isi = JAM + js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(isi); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    baris = (r.stdout or '').strip().split('\n')
    if r.returncode != 0 or not baris[-1].startswith('{'): return 0, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(baris[-1]); return h['lulus'], h['gagal']


def periksa_statis(t):
    out = []; ok = lambda n, c: out.append(('statis · ' + n, bool(c)))
    pl = t['baru/js/layar/pelanggan.js']; jl = t['baru/js/layar/jual.js']; lp = t['baru/js/layar/laporan-logika.js']; lb = t['baru/js/layar/laba-pelanggan-logika.js']
    ok('Pelanggan: lembar Ganti nama di kartu, hanya owner, lewat P.susunGantiNama (simpan & kembalikan)', 'function gambarGantiNama(s, o) {\n    if (bukanOwner(akunKini())) return \'\';' in pl and '${gambarGantiNama(s, o)}' in pl
       and pl.count('P.susunGantiNama(kini(), d.kunci, ') == 2 and "if (bukanOwner(akunKini())) return set({ kabar: 'Nama pelanggan diganti owner', kabarAwas: true });" in pl)
    ok('Pelanggan: isian kartu, halaman pelanggan, cap langganan, tempo/faktur membaca nama TERCATAT (bukan nama tampil)', 'set({ gantiNama: null, kartu: { kunci, nama: o.namaSimpan,' in pl and '${gambarHalaman(d.kunci, o.namaSimpan)}' in pl and 'CG.capHitung(o.namaSimpan || d.nama)' in pl)
    ok('Pelanggan: buku bon & lembar bon menggambar nama tampil (ntTampil)', '${ntTampil(b.nama)}' in pl and '<span class="judul">${ntTampil(Bn.buku.nama)}</span>' in pl and '<div class="serif" style="font-size: 20px;">${ntTampil(O.nama)}</div>' in pl and 'BP.bpPesanWa(ntTampil(O.nama), url)' in pl)
    ok('Pelanggan: tingkat & harga khusus mencatat nama tercatat (kuncinya dari data-kunci)', 'data-aksi="uPasangOrang" data-kunci="${o.kunci}" data-nama="${o.namaSimpan}"' in pl and 'data-aksi="uPilihKOrang" data-kunci="${o.kunci}" data-nama="${o.namaSimpan}"' in pl)
    ok('Jual: tombol pembeli, struk parkir, daftar nama menggambar nama tampil; nilai pilihan tetap nama tercatat', jl.count("${s.pelanggan ? ntTampil(s.pelanggan) : 'Nama pembeli'") == 3
       and "${a.beku.pelanggan ? ntTampil(a.beku.pelanggan) : 'tanpa nama'}" in jl and 'data-aksi="pilihPelanggan" data-nama="${o.nama}">' in jl and "<span>${o.tampil || o.nama}${o.terdaftar ? ' ✓' : ''}" in jl)
    ok('Laporan: daftar nota & kartu piutang & laba per pelanggan menyebut nama tampil', "nama: N.nama ? ntTampil(N.nama) : 'tanpa nama'" in lp and 'return { id: d.kunci, nama: ntTampil(d.nama),' in lp and "sub = ntTampil(D.nama) + ' · sampai '" in lp and 'nama: ntTampil(namaAkhir[k] ? namaAkhir[k].nama : d ? d.nama : k)' in lb)
    rw = t['baru/js/layar/riwayat-logika.js']; mn = t['baru/js/layar/menu-logika.js']; aj = t['baru/js/layar/antar-logika.js']
    ok('Riwayat & Menu › Cari menemukan orang lewat nama baru maupun nama tercatat; Riwayat menggambar nama tampil; surat jalan "Kepada" nama tampil',
       "const rwTeksCari = (o) => (o.nama + ' ' + (o.nama ? ntTampil(o.nama) : '') + ' ' +" in rw and jl.count("o.nama ? ' · ' + ntTampil(o.nama) : ''") == 2
       and 'if (cocok(o.nama) || cocok(o.namaSimpan) || cocok(o.asli))' in mn and "b('Kepada : ' + (sj.namaPelanggan ? ntTampil(sj.namaPelanggan) : '-')" in aj)
    ok('Pelanggan: nama baru yang dipakai pemesan → ketukan kedua pada nama yang SAMA meneruskan yakin', "const nb = st().gantiNama; const r = P.susunGantiNama(kini(), d.kunci, nb, waktu(), !!st().gantiYakin && st().gantiYakin === nb);" in pl
       and "if (r.perluYakin) return set({ gantiYakin: nb, kabar: r.tolak, kabarAwas: true });" in pl)
    ok('Jual: pita harga pelanggan, kelebihan bayar, dan pesanan belum tuntas menyebut nama tampil; saring pesanan tetap nama tercatat',
       "Harga ${TP.nama} untuk ${ntTampil(s.pelanggan)} · ${TP.teks}</div>" in jl and 'data-k="jl-lebih">${ntTampil(s.pelanggan)}: ${' in jl
       and "${info.pesanan.length} pesanan ${ntTampil(s.pelanggan)} belum tuntas" in jl and 'data-aksi="bukaPesanan" data-saring="${s.pelanggan}"' in jl)
    pp = t['baru/js/layar/pesanan-panel.js']
    ok('Pesanan: kartu pesanan, jadi nota, pengingat & daftar order rutin, pilihan "jadi saldo", dan nama pesanan yang diubah digambar nama tampil',
       '<b>${ntTampil(o.nama)}</b><span class="pil status-${o.status}">' in pp and "<b>${ntTampil(o.nama)}</b><span class=\"pil ${o.uang.lunas ? '' : 'status-diantar'}\">" in pp
       and '<b>${ntTampil(x.jadwal.nama)}</b>' in pp and '<b>${ntTampil(j.nama)}</b>' in pp and 'jadi saldo ${ntTampil(o.nama)} (memotong' in pp and 'value="${d.id ? ntTampil(d.nama) : d.nama}"' in pp)
    db = t['baru/js/layar/dasbor-logika.js']; ts = t['baru/js/layar/tugas-staf-logika.js']; gd = t['baru/js/layar/gudang-logika.js']
    ok('Dasbor (order rutin perlu dibuat, pesanan dikirim dekat), Gudang & tugas staf (pesanan dikirim) menyebut pemesan atas nama tampil',
       "nama: ntTampil(x.jadwal.nama), ket:" in db and "dekat: DEKAT.slice(0, 4).map((o) => ({ id: o.id, nama: ntTampil(o.nama), ket: 'kirim '" in db
       and "P.slice(0, 3).map((o) => ntTampil(o.nama) + (o.tanggalKirim < iso ?" in ts and "d.slice(0, 3).map((o) => ntTampil(o.nama) + (o.tanggalKirim ? ' '" in gd)
    ok('Dasbor (bon jatuh tempo, COD antar) & tugas staf (janji bayar) menyebut nama tampil; tujuan tetap per kunci', "({ kunci: b.kunci, nama: ntTampil(b.nama), sisa: b.sisa, kata: b.cap," in db and 'cod: COD.map((x) => ({ noSJ: x.noSJ, nama: ntTampil(x.nama),' in db
       and 'orang: kunciPelanggan(x.nama) }' in db and "B.slice(0, 3).map((b) => ntTampil(b.nama) + ' ' + RP(b.sisa)" in ts and 'baris: B.slice(0, 6).map((b) => ({ nama: ntTampil(b.nama),' in ts)
    return out


def semua(ganti=None, bagian=('jsc', 'statis')):
    t = baca(ganti); h = []
    if 'jsc' in bagian:
        l, g = jalan_jsc(t); h.append(('__jsc', True, l)); h += [('jsc · ' + x, False, '') for x in g]
    if 'statis' in bagian: h += [(n, c, '') for n, c in periksa_statis(t)]
    return h


NT = 'baru/js/layar/nama-tampil-logika.js'; PL = 'baru/js/layar/pelanggan-logika.js'
KONTROL = [
    ('kartu orang bertanya ke gerbang kasir memakai nama TAMPIL', {PL: [("const terdaftar = fkTerdaftar(b.namaSimpan);", "const terdaftar = fkTerdaftar(b.nama);")]}, ('jsc',)),
    ('nama tampil tidak pernah dipakai (ntTampil = nama tercatat)', {NT: [("export function ntTampil(nama) { const t = ntPeta().tampil[kunciPelanggan(nama)]; return t ||", "export function ntTampil(nama) { const t = ''; return t ||")]}, ('jsc',)),
    ('nama baru yang diketik ditulis apa adanya (orangnya terbelah)', {NT: [("export function ntSimpan(nama) { const n = ntBersih(nama); const s = n ? ntPeta().simpan[kunciPelanggan(n)] : ''; return s || n; }", "export function ntSimpan(nama) { const n = ntBersih(nama); return n; }")]}, ('jsc',)),
    ('Pelanggan menampilkan nama tercatat (semuaOrang tanpa nama tampil)', {PL: [("    return { kunci: k, nama: ntTampil(o.nama), namaSimpan: o.nama, kunjungan,", "    return { kunci: k, nama: o.nama, namaSimpan: o.nama, kunjungan,")]}, ('jsc',)),
    ('ganti nama tanpa penjaga bentrok', {PL: [("  if (lain) return { tolak: '\"' + nb + '\" sudah dipakai pelanggan lain", "  if (false) return { tolak: '\"' + nb + '\" sudah dipakai pelanggan lain")]}, ('jsc',)),
    ('ganti nama mengubah nama tercatat (kunci pindah)', {PL: [("} else { data.namaTampil = nb; data.namaTampilSejak = w.tanggal; }", "} else { data.nama = nb; data.namaTampilSejak = w.tanggal; }")]}, ('jsc',)),
    ('orang baru boleh memakai nama tampil orang lain', {PL: [("semuaOrang(kini).some((b) => b.kunci === k || kunciPelanggan(b.nama) === k)", "semuaOrang(kini).some((b) => b.kunci === k)")]}, ('jsc',)),
    ('SATUKAN menulis nama tampil (orangnya terbelah)', {PL: [("data: Object.assign({}, p, { namaPelanggan: P.namaSimpan }) })); r.piutang.forEach(", "data: Object.assign({}, p, { namaPelanggan: P.nama }) })); r.piutang.forEach(")]}, ('jsc',)),
    ('Ini dia menulis nama tampil', {PL: [("data: Object.assign({}, p, { namaPelanggan: o.namaSimpan }) })), patch: { kabar: 'Nota '", "data: Object.assign({}, p, { namaPelanggan: o.nama }) })), patch: { kabar: 'Nota '")]}, ('jsc',)),
    ('simpan kartu menolak ejaan nama tampil', {PL: [("const ejaanTampil = !!tampilLama && kunciPelanggan(nama) === kunciPelanggan(tampilLama);", "const ejaanTampil = false;")]}, ('jsc',)),
    ('simpan kartu menghapus nama tampil', {PL: [("  if (ejaanTampil && kunciPelanggan(nama) !== kunci) data.namaTampil = nama;\n", "  delete data.namaTampil;\n")]}, ('jsc',)),
    ('pesan tagih WA menyebut nama tercatat', {'baru/js/layar/bon-logika.js': [("'Catatan belanja a.n. ' + ntTampil(b.nama)", "'Catatan belanja a.n. ' + b.nama")]}, ('jsc',)),
    ('halaman cek bon menyebut nama tercatat', {'baru/js/layar/bon-publik-logika.js': [("nama: String(ntTampil(b.nama || nama)).trim().slice(0, 60)", "nama: String(b.nama || nama).trim().slice(0, 60)")]}, ('jsc',)),
    ('cek bon ditulis ulang lewat nama (sesudah ganti nama sisanya jadi 0)', {'baru/js/layar/bon-publik-logika.js': [("const R = bpRingkas(d.kunci || d.nama, kini, siap) ||", "const R = bpRingkas(d.nama || d.kunci, kini, siap) ||")]}, ('jsc',)),
    ('struk menyebut nama tercatat', {'baru/js/layar/struk-logika.js': [("  const namaT = nota.nama ? ntTampil(nota.nama) : '';", "  const namaT = nota.nama || '';")]}, ('jsc',)),
    ('Jual memegang nama yang diketik (bukan nama tercatat)', {'baru/js/layar/jual-logika.js': [("const nm = ntSimpan(nama); const patch = { pelanggan: nm, capTukar: false };", "const nm = String(nama || '').trim(); const patch = { pelanggan: nm, capTukar: false };")]}, ('jsc',)),
    ('daftar nama Jual tidak bisa dicari lewat nama baru', {'baru/js/layar/jual-logika.js': [(" || kunciPelanggan(o.tampil).indexOf(c) >= 0)\n", ")\n")]}, ('jsc',)),
    ('Ganti pembeli menulis nama yang diketik', {'baru/js/layar/ganti-pembeli-logika.js': [("const baru = gpBersih(ntSimpan(namaBaru));", "const baru = gpBersih(namaBaru);")]}, ('jsc',)),
    ('ganti nama tanpa penjaga nama pemesan (pesanan kelak masuk orang yang salah)', {PL: [("  const pemesan = kembali ? null : plPemesanBernama(kb);", "  const pemesan = null;")]}, ('jsc',)),
    ('penjaga nama pemesan tidak bisa diyakinkan (orang yang sama terkunci selamanya)', {PL: [("  if (pemesan && !yakin) return", "  if (pemesan) return")]}, ('jsc',)),
    ('penjaga nama pemesan ikut pesanan yang sudah jadi nota', {PL: [("filter((p) => p && pesananBelumTuntas(p) && kunciPelanggan(", "filter((p) => p && kunciPelanggan(")]}, ('jsc',)),
    ('penjaga nama pemesan melewatkan order rutin', {PL: [("const nJ = (ambilOrderRutin() || []).filter(", "const nJ = [].filter(")]}, ('jsc',)),
    ('Pelanggan: SIMPAN nama baru selalu yakin (penjaga pemesan dilewati)', {'baru/js/layar/pelanggan.js': [("waktu(), !!st().gantiYakin && st().gantiYakin === nb);", "waktu(), true);")]}, ('statis',)),
    ('Pelanggan: ketukan pertama tidak mengingat nama yang ditanyakan', {'baru/js/layar/pelanggan.js': [("if (r.perluYakin) return set({ gantiYakin: nb, kabar: r.tolak, kabarAwas: true });", "if (r.perluYakin) return set({ kabar: r.tolak, kabarAwas: true });")]}, ('statis',)),
    ('saring Pesanan tidak menemukan nama baru', {'baru/js/layar/pesanan-logika.js': [("(!k || ntCocok(p.namaPelanggan, saring)))", "(!k || kunciPelanggan(p.namaPelanggan).indexOf(k) >= 0))")]}, ('jsc',)),
    ('daftar jadi nota tidak bisa disaring nama baru', {'baru/js/layar/jual-logika.js': [("  const k = kunciPelanggan(ntSimpan(saring)); const m = ", "  const k = kunciPelanggan(saring); const m = ")]}, ('jsc',)),
    ('kabar catat jual pesanan menyebut nama tercatat', {'baru/js/layar/jual-logika.js': [("kabar: 'Susun keranjang untuk pesanan ' + ntTampil(ps.namaPelanggan) + ' ('", "kabar: 'Susun keranjang untuk pesanan ' + ps.namaPelanggan + ' ('")]}, ('jsc',)),
    ('Jual: pita harga pelanggan menyebut nama tercatat', {'baru/js/layar/jual.js': [("untuk ${ntTampil(s.pelanggan)} · ${TP.teks}", "untuk ${s.pelanggan} · ${TP.teks}")]}, ('statis',)),
    ('Jual: kelebihan bayar menyebut nama tercatat', {'baru/js/layar/jual.js': [('data-k="jl-lebih">${ntTampil(s.pelanggan)}: ${', 'data-k="jl-lebih">${s.pelanggan}: ${')]}, ('statis',)),
    ('Jual: pita pesanan belum tuntas menyebut nama tercatat', {'baru/js/layar/jual.js': [("pesanan ${ntTampil(s.pelanggan)} belum tuntas", "pesanan ${s.pelanggan} belum tuntas")]}, ('statis',)),
    ('Pesanan: kartu pesanan menggambar nama tercatat', {'baru/js/layar/pesanan-panel.js': [('<b>${ntTampil(o.nama)}</b><span class="pil status-${o.status}">', '<b>${o.nama}</b><span class="pil status-${o.status}">')]}, ('statis',)),
    ('Pesanan: daftar order rutin menggambar nama tercatat', {'baru/js/layar/pesanan-panel.js': [('<b>${ntTampil(j.nama)}</b>', '<b>${j.nama}</b>')]}, ('statis',)),
    ('Pesanan: pengingat order rutin menggambar nama tercatat', {'baru/js/layar/pesanan-panel.js': [('<b>${ntTampil(x.jadwal.nama)}</b>', '<b>${x.jadwal.nama}</b>')]}, ('statis',)),
    ('Dasbor: order rutin perlu dibuat menyebut pemesan tercatat', {'baru/js/layar/dasbor-logika.js': [("nama: ntTampil(x.jadwal.nama), ket:", "nama: x.jadwal.nama, ket:")]}, ('statis',)),
    ('Dasbor: pesanan dikirim dekat menyebut pemesan tercatat', {'baru/js/layar/dasbor-logika.js': [("({ id: o.id, nama: ntTampil(o.nama), ket: 'kirim '", "({ id: o.id, nama: o.nama, ket: 'kirim '")]}, ('statis',)),
    ('tugas staf: pesanan dikirim menyebut pemesan tercatat', {'baru/js/layar/tugas-staf-logika.js': [("P.slice(0, 3).map((o) => ntTampil(o.nama) + (o.tanggalKirim < iso ?", "P.slice(0, 3).map((o) => o.nama + (o.tanggalKirim < iso ?")]}, ('statis',)),
    ('Gudang: pesanan belum dikirim menyebut pemesan tercatat', {'baru/js/layar/gudang-logika.js': [("d.slice(0, 3).map((o) => ntTampil(o.nama) + (o.tanggalKirim ? ' '", "d.slice(0, 3).map((o) => o.nama + (o.tanggalKirim ? ' '")]}, ('statis',)),
    ('Pelanggan: Ganti nama terbuka untuk staf', {'baru/js/layar/pelanggan.js': [("  function gambarGantiNama(s, o) {\n    if (bukanOwner(akunKini())) return '';\n", "  function gambarGantiNama(s, o) {\n")]}, ('statis',)),
    ('Pelanggan: kartu mengirim nama tampil ke faktur/tempo', {'baru/js/layar/pelanggan.js': [("set({ gantiNama: null, kartu: { kunci, nama: o.namaSimpan,", "set({ gantiNama: null, kartu: { kunci, nama: o.nama,")]}, ('statis',)),
    ('Pelanggan: buku bon menggambar nama tercatat', {'baru/js/layar/pelanggan.js': [('<span class="judul">${ntTampil(Bn.buku.nama)}</span>', '<span class="judul">${Bn.buku.nama}</span>')]}, ('statis',)),
    ('Jual: tombol pembeli menggambar nama tercatat', {'baru/js/layar/jual.js': [("${s.pelanggan ? ntTampil(s.pelanggan) : 'Nama pembeli' + (s.cara === 'Kredit'", "${s.pelanggan ? s.pelanggan : 'Nama pembeli' + (s.cara === 'Kredit'")]}, ('statis',)),
    ('Riwayat tidak bisa dicari lewat nama baru', {'baru/js/layar/riwayat-logika.js': [("(o.nama + ' ' + (o.nama ? ntTampil(o.nama) : '') + ' ' +", "(o.nama + ' ' +")]}, ('statis',)),
    ('Menu › Cari tidak menemukan nama tercatat', {'baru/js/layar/menu-logika.js': [("if (cocok(o.nama) || cocok(o.namaSimpan) || cocok(o.asli))", "if (cocok(o.nama) || cocok(o.asli))")]}, ('statis',)),
    ('surat jalan menyebut nama tercatat', {'baru/js/layar/antar-logika.js': [("(sj.namaPelanggan ? ntTampil(sj.namaPelanggan) : '-')", "(sj.namaPelanggan || '-')")]}, ('statis',)),
    ('Dasbor: bon jatuh tempo menyebut nama tercatat', {'baru/js/layar/dasbor-logika.js': [("({ kunci: b.kunci, nama: ntTampil(b.nama), sisa: b.sisa, kata: b.cap,", "({ kunci: b.kunci, nama: b.nama, sisa: b.sisa, kata: b.cap,")]}, ('statis',)),
    ('tugas staf: janji bayar menyebut nama tercatat', {'baru/js/layar/tugas-staf-logika.js': [("B.slice(0, 3).map((b) => ntTampil(b.nama) + ' ' + RP(b.sisa)", "B.slice(0, 3).map((b) => b.nama + ' ' + RP(b.sisa)")]}, ('statis',)),
    ('Laporan: daftar nota menyebut nama tercatat', {'baru/js/layar/laporan-logika.js': [("nama: N.nama ? ntTampil(N.nama) : 'tanpa nama'", "nama: N.nama || 'tanpa nama'")]}, ('statis',)),
]

if __name__ == '__main__':
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, ganti, bagian in KONTROL:
            try: h = semua(ganti, bagian)
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' · ' + str(e)[:140]); kode = 3; continue
            g = [x for x in h if not x[1]]
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][0][:130] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    h = semua(); g = [x for x in h if not x[1]]
    n = sum(1 for x in h if x[1] and x[0] != '__jsc') + next((x[2] for x in h if x[0] == '__jsc'), 0)
    for x in g: print('   ✗ ' + x[0])
    print('GANTI NAMA PELANGGAN (B2, kotak pasir): %d lulus · %d gagal' % (n, len(g)))
    sys.exit(1 if g else 0)
