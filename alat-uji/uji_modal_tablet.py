#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_modal_tablet.py — paket C (SL-3, owner 2 Des 2026: "semua rupiah beli ditutup"). Tablet TANPA hak 'Lihat harga beli & modal' tidak melihat rupiah
modal / harga beli di layar Stok: nilai stok, modal per kg / lembar, harga lalu, taksiran, biaya kantong & upah adukan → '··'. Rupiah yang DIKETIK tablet
sendiri (harga nota supir, subtotal, nilai nota) tetap tampil. Tanda "harga beda" tetap ada, tanpa angka modal.

Layar Stok ASLI dimuat lewat pemuat modul ES (modul_es.py) di lingkungan jsc uji_layar_mulus — prelude harness = uji_ketuk_ganda (penulis tiruan, delegasi asli).
KOTAK PASIR = kotak uji_layar_mulus (nama & angka CONTOH, bukan data toko), jam 21 Sep 2026 10:00 WIB.
  · TANGKAP SEMUA: akun tablet Penjaga laci, hak hargaBeli MATI (bawaan) → gudang (5 tanya), tab wadah / kapur / umur / tugas / produksi / karantina,
    lembar kantong / tempat simpan / cocokkan / adukan / barang masuk tablet berisi satu baris berharga: tidak ada /Rp\\s?\\d/ selain ketikan sendiri; '··' ada;
    kartu "Modal saya tidur di mana?" tidak ada.
  · Kontrol positif: hak hargaBeli NYALA (aturanToko/peran hakTablet) → rupiah modal kembali di tempat-tempat itu; owner → sama dengan sebelumnya.

    python3 alat-uji/uji_modal_tablet.py            → N lulus · 0 gagal
    python3 alat-uji/uji_modal_tablet.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import modul_es  # noqa: E402
import uji_layar_mulus as ULM  # noqa: E402
import uji_ketuk_ganda as UKG  # noqa: E402

LAYAR = ['baru/js/layar/stok.js']
STK, SL, GD, KQ = 'baru/js/layar/stok.js', 'baru/js/layar/stok-logika.js', 'baru/js/layar/gudang-logika.js', 'baru/js/layar/stok-karantina-logika.js'
PRELUDE = UKG.SKENARIO.split('// ================= STOK (owner) =================')[0]

SKENARIO = PRELUDE + r"""
var RUP = /Rp\s?\d/;
function html(X) { return X.a.__html || ''; }
function semua(X) { var out = {};
  ['beli', 'modal', 'mandek', 'cocok', 'lokasi'].forEach(function (t) { X.setel({ tab: 'gudang', tanya: t, lembar: null }); __tuntas(); out['gudang:' + t] = html(X); });
  ['wadah', 'kapur', 'umur', 'tugas', 'produksi', 'karantina'].forEach(function (t) { X.setel({ tab: t, lembar: null }); __tuntas(); out[t] = html(X); });
  X.setel({ tab: 'gudang', lembar: null }); __tuntas();
  ['bukaKantong', 'bukaTempat', 'bukaCocok', 'bukaAdukan', 'bukaMasuk'].forEach(function (a) { X.setel({ lembar: null }); __tuntas(); klik(X.a, a); __tuntas(); out[a] = html(X); });
  var d = JSON.parse(J(X.s().masuk || {})); if (Array.isArray(d.baris)) { d.pemasok = 'Pemasok Contoh';
    d.baris[0] = Object.assign(d.baris[0] || {}, { merk: 'Angsa', jumlahKarung: '2', beratKarung: 50, hargaPerKg: '13.750' }); X.setel({ masuk: d }); __tuntas();
    out.masukBerisi = html(X).split('Rp13.750').join('').split('Rp1.375.000').join(''); }
  X.setel({ lembar: null, tab: 'gudang', tanya: 'beli' }); __tuntas(); return out; }
// bukan rupiah beli: harga JUAL kantong ('dijual Rp…') & nilai nota yang diketik tablet sendiri (draf kosong = 'nilai Rp0')
function bersih(t) { return String(t || '').replace(/dijual Rp[\d.]+/g, '').replace(/nilai Rp0\b/g, '').replace(/BARANG MASUK · Rp0\b/g, '').replace(/pernah menyimpan Rp1\b/g, ''); }   // + kalimat tetap (bukan angka data)
function bocor(G) { return Object.keys(G).filter(function (k) { return RUP.test(bersih(G[k])); }).map(function (k) { var m = bersih(G[k]).match(/.{0,80}Rp\s?\d[\d.]*/); return k + ': ' + (m ? m[0] : ''); }); }
function adaRp(G) { return Object.keys(G).filter(function (k) { return RUP.test(G[k]); }); }

AKUN = TABLET; var X = pasangLayar('stok', 'pasangLayarStok');
var G0 = semua(X); var B0 = bocor(G0);
ok('tablet TANPA hak harga beli & modal: gudang (5 tanya), wadah, kapur, umur, tugas, produksi, karantina, lembar kantong / tempat / cocokkan / adukan / barang masuk berisi — tidak ada rupiah modal / harga beli', !B0.length, B0.slice(0, 8));
ok('tablet tanpa hak: "··" tampil (rupiah ditutup, bukan dihapus diam-diam) & kartu "Modal saya tidur di mana?" tidak ada', Object.keys(G0).some(function (k) { return G0[k].indexOf('··') >= 0; }) && G0['gudang:beli'].indexOf('Modal saya tidur di mana?') < 0,
  Object.keys(G0).filter(function (k) { return G0[k].indexOf('··') >= 0; }));
ok('tablet tanpa hak: rupiah yang DIKETIK sendiri tetap tampil di Barang masuk (harga nota supir & nilai nota)', (function () { X.setel({ lembar: null }); __tuntas(); klik(X.a, 'bukaMasuk'); __tuntas();
  var d = JSON.parse(J(X.s().masuk || {})); d.baris[0] = Object.assign(d.baris[0] || {}, { merk: 'Angsa', jumlahKarung: '2', beratKarung: 50, hargaPerKg: '13.750' }); X.setel({ masuk: d }); __tuntas();
  var t = html(X); X.setel({ lembar: null }); __tuntas(); return t.indexOf('Rp1.375.000') >= 0; })());
// kontrol positif: hak hargaBeli NYALA untuk Penjaga laci → rupiah modal kembali
D.terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'peran', hakTablet: { ben: { hargaBeli: true } } } }]); __tuntas();
var G1 = semua(X); var A1 = adaRp(G1);
ok('kontrol positif: tablet BERHAK → rupiah modal tampil lagi (gudang, wadah, tempat, cocokkan, …) dan kartu modal kembali', A1.length >= 4 && G1['gudang:beli'].indexOf('Modal saya tidur di mana?') >= 0, A1);
D.terapkanKeCache([{ koleksi: 'aturanToko', data: { id: 'peran', hakTablet: {} } }]); __tuntas();
AKUN = OWNER; var O = semua(X); var AO = adaRp(O);
ok('owner: rupiah modal tampil seperti biasa (bukan ikut tertutup)', AO.length >= 4 && O['gudang:beli'].indexOf('Modal saya tidur di mana?') >= 0, AO);
print(J(H));
"""

RUSAK = [
    ('rpModal selalu RP (tablet tanpa hak melihat modal)', STK, "  const rpModal = (n) => (lihatModal() ? RP(n) : '··');", "  const rpModal = (n) => RP(n);"),
    ('susunGudang tanpa opsi lihatModal (kartu modal & nilai mandek bocor)', STK, "S.susunGudang(s.tanya, k, { lihatModal: lihatModal() })", "S.susunGudang(s.tanya, k)"),
    ('stok-logika mengabaikan opsi (kartu modal tetap ada)', SL, "  ].filter((k) => !(tutup && k.id === 'modal'));", "  ];"),
    ('gudang-logika mengabaikan opsi (nilai buku minus / pesanan bocor)', GD, "const gdRp = (n, o) => (o && o.lihatModal === false ? '··' : RP(n));", "const gdRp = (n, o) => RP(n);"),
    ('lembar barang masuk tablet tetap menyebut harga lalu', STK, "Harga / kg (nota supir)${!lihatModal() ? '' : b.lalu ?", "Harga / kg (nota supir)${false ? '' : b.lalu ?"),
    ('tab Tugas: rpM tanpa gembok', STK, "const rpM = (n) => (!lihatModal() ? '··' : n < 0 ? '−' + RP(-n) : RP(n));", "const rpM = (n) => (n < 0 ? '−' + RP(-n) : RP(n));"),
    ('adukan: RPb tanpa gembok', STK, "const RPb = (n) => rpModal(Math.round(n));", "const RPb = (n) => RP(Math.round(n));"),
]


def jalankan(ganti=None):
    js, peta, urut = modul_es.bundel(LAYAR, ULM.LINGKUNGAN, ganti)
    kode = js + '\nvar CAD = ' + json.dumps(ULM.kotak()) + ';\nvar JAM = ' + json.dumps(ULM.JAM) + ';\nvar TITIK = ' + json.dumps(ULM.TITIK_KOTAK) + ';\n' + SKENARIO
    fd, p = tempfile.mkstemp(suffix='.js'); os.write(fd, kode.encode('utf-8')); os.close(fd)
    try: r = subprocess.run([ULM.JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=600)
    finally: os.unlink(p)
    out = (r.stdout or '').strip().split('\n')[-1] if r.stdout else ''
    if r.returncode != 0 or not out.startswith('{'): return [{'nama': 'jsc jalan', 'ok': False, 'ket': ((r.stderr or '') + (r.stdout or ''))[-1500:]}]
    return json.loads(out)['cek']


def main():
    if not os.path.exists(ULM.JSC): print('jsc tidak ada — uji dilewati' + (' (CI: GAGAL)' if os.environ.get('CI') else '')); return 2 if os.environ.get('CI') else 0
    if '--kontrol' in sys.argv:
        diam = 0
        for nama, berkas, a, b in RUSAK:
            isi = open(os.path.join(AKAR, berkas), encoding='utf-8').read()
            if isi.count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(isi.count(a)) + '×)'); diam += 1; continue
            g = [c for c in jalankan({berkas: [(a, b)]}) if not c['ok']]
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + (' → ' + g[0]['nama'][:110] if g else ''))
            if not g: diam += 1
        print('kontrol: %d/%d berbunyi' % (len(RUSAK) - diam, len(RUSAK))); return 3 if diam else 0
    C = jalankan(); gagal = [c for c in C if not c['ok']]
    for c in C: print(('✓ ' if c['ok'] else '✗ ') + c['nama'] + ('' if c['ok'] else ' → ' + c['ket']))
    print('RUPIAH MODAL DI TABLET (kotak pasir): %d lulus · %d gagal' % (len(C) - len(gagal), len(gagal)))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
