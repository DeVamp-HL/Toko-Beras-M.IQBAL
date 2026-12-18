#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_jaga_kasir.py — SIAPA YANG JAGA DI HP KASIR DARURAT (owner 18 Des 2026: "pisahkan kasir per orang"; pilihan "PIN per orang yang sudah ada" +
"nama di nota + hitung saat tutup"). baru/js/data/jaga-kasir.js + kasir-darurat-nominal.html (kasir-v36) + penerbit di firebase.js.

KOTAK PASIR (nama contoh, PIN contoh). Node (runner & Mac owner memakainya juga untuk uji emulator); tanpa node = dilewati (None), bukan lulus.
MODUL (bundel_baru):
  · jkIsi: hanya orang AKTIF yang PIN-nya sudah diatur, urut nama; libur / tanpa PIN tidak terkirim ke HP kasir
  · jkTertinggal: dokumen server belum terbaca = tidak tahu (tidak terbit); belum ada + tanpa orang = tidak perlu; isi sama = tidak terbit; PIN berganti = terbit
  · jkDokumen: kunci tetap {id, diperbaruiPada, orang}
  · laci-logika lhPenjaga / lhPerPenjaga: operator didahulukan, rincian karcis lama ≠ Owner; malam satu penjaga = selisihnya miliknya, malam bergantian
    = bersama (nota & omzet tiap orang), malam tanpa nota terpisah; penghitung laci = tablet / dihitungOleh / owner
HALAMAN (skrip ASLI kasir darurat, DOM tiruan, crypto.subtle node = WebCrypto):
  · daftar orang kosong = karcis langsung tersimpan "(darurat tanpa nama)" seperti kasir-v35 (katup darurat tidak berubah)
  · daftar ada, belum ada yang jaga: SIMPAN menanyakan dulu (antrean tetap kosong); PIN salah tidak menyimpan & dihitung; PIN benar (turunan PBKDF2 =
    hashlib, sama dengan tablet) → karcis tersimpan oleh = operator = nama orangnya; karcis berikutnya tanpa ditanya lagi
  · 5 menit tidak disentuh → ditanya lagi; "Lewati" menulis karcis "(darurat tanpa nama)" TANPA operator
  · salah PIN 5 kali → nama itu terkunci (PIN benar pun ditolak selama terkunci)
STATIS:
  · rules: kasirBuatJual mengizinkan kolom oleh & operator; ringkasanKasir/{id} dibaca kasir@, ditulis owner — TANPA ubahan rules
  · firebase.js: penerbit ringkasanKasir/jaga lewat gerbang katalog kasir; karcis-logika: rincian membawa operator karcisnya

    python3 alat-uji/uji_jaga_kasir.py            → N lulus · 0 gagal
    python3 alat-uji/uji_jaga_kasir.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, json, hashlib, shutil, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, peta_akses  # noqa: E402

MODUL = list(dict.fromkeys(peta_akses.MODUL_KIRIM + ['baru/js/layar/bon-pemasok-logika.js', 'baru/js/layar/sistem-logika.js', 'baru/js/layar/tablet-logika.js', 'baru/js/data/jaga-kasir.js', 'baru/js/layar/waktu-tutup-logika.js', 'baru/js/layar/laci-logika.js']))   # = uji_tablet_pin + jaga-kasir + laci
HALAMAN = 'kasir-darurat-nominal.html'
STATIS = ['firestore.rules', 'baru/js/data/firebase.js', 'baru/js/layar/karcis-logika.js', HALAMAN, 'sw-kasir.js', 'baru/js/data/katalog-kasir.js', 'baru/js/layar/tutup-hari-logika.js', 'baru/js/layar/uang.js', 'baru/js/layar/laci-logika.js']
GARAM = 'g' + bytes(range(1, 17)).hex()
ITER = 2000   # contoh: putaran kecil supaya cepat; halaman memakai iterasi dari dokumen
def pbkdf2(pin, garam=GARAM, n=ITER): return hashlib.pbkdf2_hmac('sha256', pin.encode(), garam.encode(), n).hex()

def baca(p): return open(os.path.join(AKAR, p), encoding='utf-8').read()
NODE = shutil.which('node')

SKENARIO_MODUL = r"""
var out = {};
var H = '%(HASH)s';
var peta = { b2: { nama: 'Budi Contoh', peran: 'ben', aktif: true, garam: '%(GARAM)s', acak: H, iterasi: %(ITER)d },
  a1: { nama: 'Ani Contoh', peran: 'karyawan', aktif: true, garam: '%(GARAM)s', acak: H, iterasi: %(ITER)d },
  c3: { nama: 'Cici Libur', peran: 'karyawan', aktif: false, garam: '%(GARAM)s', acak: H, iterasi: %(ITER)d },
  d4: { nama: 'Dodi Tanpa PIN', peran: 'karyawan', aktif: true, garam: '', acak: '', iterasi: %(ITER)d } };
var I = jkIsi(peta);
out.isi = I.orang.map(function (o) { return o.id + ':' + o.nama; });
out.kolomOrang = Object.keys(I.orang[0] || {});
out.tNull = jkTertinggal(I, null, null);
out.tBelumAdaKosong = jkTertinggal(jkIsi({}), false, null);
out.tBelumAda = jkTertinggal(I, false, null);
out.tSama = jkTertinggal(I, true, jkDokumen(I, '2026-12-18T01:00:00.000Z'));
var I2 = jkIsi(JSON.parse(JSON.stringify(peta))); I2.orang[0].acak = (I2.orang[0].acak[0] === '0' ? '1' : '0') + I2.orang[0].acak.slice(1);
out.tBeda = jkTertinggal(I2, true, jkDokumen(I, 'x'));
out.kunciDok = Object.keys(jkDokumen(I, 'x'));
out.p = [lhPenjaga({ oleh: 'Owner', operator: 'Budi Contoh', asalDarurat: true }), lhPenjaga({ oleh: '(darurat tanpa nama)' }), lhPenjaga({ oleh: 'Ani Contoh' }),
  lhPenjaga({ oleh: 'Owner', asalDarurat: true }), lhPenjaga({ oleh: 'Owner' })];
// selisih per penjaga — tiga malam contoh (angka contoh)
var j = function (id, t, oleh, rp, x) { return Object.assign({ id: id, tanggal: t, jam: '10:00', caraBayar: 'Tunai', hargaTotal: rp, oleh: oleh, grupNota: 'g' + id }, x || {}); };
pasok('tutupHari', [{ id: '2026-12-10', tanggal: '2026-12-10', jam: '21:00', selisihLaci: 5000 }, { id: '2026-12-11', tanggal: '2026-12-11', jam: '21:00', selisihLaci: -3000, dihitungOleh: 'Budi Contoh' },
  { id: '2026-12-12', tanggal: '2026-12-12', jam: '21:00', selisihLaci: 0 }, { id: '2026-12-13', tanggal: '2026-12-13', jam: '21:00', selisihLaci: 1000, dariTablet: { oleh: 'Ani Contoh' } }]);
pasok('penjualan', [j(1, '2026-12-10', 'Budi Contoh', 20000, { operator: 'Budi Contoh' }), j(2, '2026-12-10', 'Budi Contoh', 15000, { operator: 'Budi Contoh' }),
  j(3, '2026-12-10', 'Owner', 99000, { dibatalkan: true }), j(4, '2026-12-10', '(darurat tanpa nama)', 30000, { dikoreksiOleh: 5 }), j(5, '2026-12-10', 'Owner', 30000, { operator: 'Budi Contoh', asalDarurat: true, grupNota: 'g2' }),
  j(6, '2026-12-11', 'Owner', 50000), j(7, '2026-12-11', 'Owner', 25000, { operator: 'Budi Contoh', asalDarurat: true }),
  j(8, '2026-12-12', 'Owner', 10000, { asalDarurat: true }), j(9, '2026-12-12', 'Owner', 12000)]);
var PP = lhPerPenjaga(new Date('2026-12-13T22:00:00+07:00'), 30);
out.orang = PP.orang.map(function (x) { return [x.nama, x.malam, x.sendiri, x.selisihSendiri, x.lewatSendiri, x.bersama, x.nota, x.omzet].join('|'); });
out.bersama = PP.bersama.map(function (m) { return m.tanggal + ' ' + m.selisih + ' ' + m.penjaga.map(function (x) { return x.nama + ':' + x.nota + ':' + x.omzet; }).join(','); });
out.tanpaNota = PP.malamTanpaNota;
out.penghitung = lhMalam(new Date('2026-12-13T22:00:00+07:00')).map(function (m) { return m.tanggal + ':' + m.penghitung; });
print(JSON.stringify(out));
"""

# DOM tiruan secukupnya untuk skrip halaman (pola alat-uji/kasir_emulator.js): elemen per id, classList tercatat, fetch = tidak tersambung.
HARNESS = r"""
var vm = require('vm'), fs = require('fs');
var M = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
var ls = {}; Object.keys(M.simpanan).forEach(function (k) { ls[k] = String(M.simpanan[k]); });
var el = {};
function elemen(id) {
  if (id && el[id]) return el[id];
  var kelas = {};
  var e = { id: id, value: '', textContent: '', innerHTML: '', className: '', style: {}, disabled: false,
    classList: { add: function (k) { kelas[k] = 1; }, remove: function (k) { delete kelas[k]; }, toggle: function (k, v) { if (v === undefined ? !kelas[k] : v) kelas[k] = 1; else delete kelas[k]; }, contains: function (k) { return !!kelas[k]; } },
    addEventListener: function () {}, focus: function () {}, setAttribute: function () {}, getAttribute: function () { return null; }, remove: function () {},
    querySelectorAll: function () { return []; }, querySelector: function () { return elemen(''); }, appendChild: function (x) { return x; } };
  if (id) el[id] = e; return e;
}
var jam = { kini: Date.parse('2026-12-18T09:00:00+07:00') };
var ctx = {
  console: console, JSON: JSON, Math: Math, Promise: Promise, Uint8Array: Uint8Array, Array: Array, Object: Object, String: String, Number: Number, RegExp: RegExp, Error: Error, parseInt: parseInt, isFinite: isFinite, encodeURIComponent: encodeURIComponent,
  crypto: require('crypto').webcrypto,
  localStorage: { getItem: function (k) { return Object.prototype.hasOwnProperty.call(ls, k) ? ls[k] : null; }, setItem: function (k, v) { ls[k] = String(v); }, removeItem: function (k) { delete ls[k]; } },
  document: { getElementById: elemen, addEventListener: function () {}, querySelector: function () { return elemen(''); }, querySelectorAll: function () { return []; }, hidden: false, createElement: function () { return elemen(''); } },
  navigator: { onLine: false, userAgent: 'uji' }, location: { reload: function () {} },
  setTimeout: function () { return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
  addEventListener: function () {}, alert: function () {}, confirm: function () { return true; },
  fetch: function () { return Promise.reject(new Error('tidak tersambung')); }
};
ctx.window = ctx;
var D = function () { var d = new Date(jam.kini); return d; };
ctx.Date = (function (Asli) { function T(a) { return arguments.length ? new Asli(a) : new Asli(jam.kini); } T.now = function () { return jam.kini; }; T.parse = Asli.parse; T.UTC = Asli.UTC; T.prototype = Asli.prototype; return T; })(Date);
vm.createContext(ctx);
var hasil = { langkah: [] };
function antrean() { try { return JSON.parse(ls['darurat_antrean_v1'] || '[]'); } catch (e) { return []; } }
function catat(label) { var a = antrean(); hasil.langkah.push({ label: label, antrean: a.map(function (x) { return { oleh: x.data.oleh, operator: x.data.operator === undefined ? null : x.data.operator }; }),
  jagaTampil: el.layarJaga ? el.layarJaga.classList.contains('tampil') : false, salah: (el.salahJaga || {}).textContent || '', chip: (el.chipJaga || {}).textContent || '' }); }
function nota(n) { ctx.barisItems = []; ctx.nominalDiketik = String(n); ctx.bayarDAktif = 'Tunai'; ctx.simpanNominal(); }
function tunggu() { return new Promise(function (r) { setImmediate(function () { setTimeout(r, 30); }); }); }
async function pin(id, p) { ctx.pilihJaga(id); el.inputPinJaga.value = p; ctx.periksaPinJaga(); for (var i = 0; i < 40; i++) { await tunggu(); if (!el.btnPinJaga.disabled) break; } }
(async function () {
  try {
    vm.runInContext(M.skrip, ctx, { filename: 'kasir-darurat.js' });
    for (var langkah of M.langkah) {
      if (langkah[0] === 'nota') { nota(langkah[1]); }
      else if (langkah[0] === 'pin') { await pin(langkah[1], langkah[2]); }
      else if (langkah[0] === 'lewati') { ctx.lewatiJaga(); }
      else if (langkah[0] === 'maju') { jam.kini += langkah[1]; }
      else if (langkah[0] === 'buka') { ctx.bukaJaga(false); }
      catat(langkah.join(' '));
    }
  } catch (e) { hasil.galat = String(e && e.stack || e).slice(0, 1500); }
  process.stdout.write(JSON.stringify(hasil) + '\n');
})();
"""


def skrip_halaman(html):
    m = re.findall(r'<script>(.*?)</script>', html, re.S)
    return m[0] if m else ''


def jalan_node(js_berkas_isi, arg=None):
    d = tempfile.mkdtemp(prefix='uji-jaga-')
    try:
        p = os.path.join(d, 'u.js'); open(p, 'w', encoding='utf-8').write(js_berkas_isi)
        argv = ['node', p] + ([arg] if arg else [])
        r = subprocess.run(argv, capture_output=True, text=True, timeout=180, env=dict(os.environ, TZ='Asia/Jakarta'), cwd=d)
        baris = [x for x in r.stdout.strip().split('\n') if x.startswith('{')]
        return json.loads(baris[-1]) if baris else {'galat': (r.stderr or r.stdout)[-1200:]}
    finally: shutil.rmtree(d, ignore_errors=True)


def jalan_halaman(html, simpanan, langkah):
    d = tempfile.mkdtemp(prefix='uji-jaga-h-')
    try:
        pm = os.path.join(d, 'm.json'); json.dump({'skrip': skrip_halaman(html), 'simpanan': simpanan, 'langkah': langkah}, open(pm, 'w', encoding='utf-8'))
        return jalan_node(HARNESS, pm)
    finally: shutil.rmtree(d, ignore_errors=True)


def periksa(t):
    """t = {berkas: isi}. Kembali [(label, ok|None, bukti)]."""
    c = []
    # ---- MODUL
    if not NODE:
        c.append(('node tersedia (modul & halaman diuji di node)', False if os.environ.get('GITHUB_ACTIONS') else None, 'tanpa node di mesin ini'))
    else:
        js = None   # bundel disusun di jalankan() (kontrol modul mengganti isi jaga-kasir.js di dalamnya)
        sc = "var print = function (s) { process.stdout.write(String(s) + '\\n'); };\n" + t.get('__bundel', js) + '\n' + SKENARIO_MODUL % {'HASH': pbkdf2('2580'), 'GARAM': GARAM, 'ITER': ITER}
        o = jalan_node(sc)
        if o.get('galat'): c.append(('modul jalan di node', False, o['galat']))
        else:
            c.append(('jkIsi: hanya orang AKTIF yang PIN-nya diatur, urut nama (libur & tanpa PIN tidak terkirim ke HP kasir)', o['isi'] == ['a1:Ani Contoh', 'b2:Budi Contoh'], o['isi']))
            c.append(('jkIsi: tiap orang hanya {id, nama, garam, acak, iterasi} (peran, tanggal dibuat/diubah tidak ikut)', o['kolomOrang'] == ['id', 'nama', 'garam', 'acak', 'iterasi'], o['kolomOrang']))
            c.append(('jkTertinggal: dokumen server belum terbaca = tidak tahu (null) → tidak terbit', o['tNull'] is None, o['tNull']))
            c.append(('jkTertinggal: belum pernah terbit & tanpa orang = tidak perlu menulis', o['tBelumAdaKosong'] is False, o['tBelumAdaKosong']))
            c.append(('jkTertinggal: belum pernah terbit & ada orang = terbit', o['tBelumAda'] is True, o['tBelumAda']))
            c.append(('jkTertinggal: isi sama (umur beda) = tidak terbit; PIN berganti = terbit', o['tSama'] is False and o['tBeda'] is True, [o['tSama'], o['tBeda']]))
            c.append(('jkDokumen: kunci tetap id, diperbaruiPada, orang', o['kunciDok'] == ['id', 'diperbaruiPada', 'orang'], o['kunciDok']))
            c.append(('lhPenjaga: operator didahulukan (rincian Mac oleh Owner), "(darurat tanpa nama)" = tanpa nama, nota tablet = oleh, rincian karcis lama tanpa operator ≠ Owner, nota owner = Owner',
                      o['p'] == ['Budi Contoh', '', 'Ani Contoh', '', 'Owner'], o['p']))
            c.append(('lhPerPenjaga: malam satu penjaga = selisihnya miliknya (nota dibatalkan & karcis yang sudah dirinci tidak dihitung; rincian ber-operator = penjualnya)',
                      'Budi Contoh|2|1|5000|1|1|3|90000' in o['orang'] and 'Ani Contoh' not in ' '.join(o['orang']), o['orang']))
            c.append(('lhPerPenjaga: malam bergantian disebut bersama + nota & omzet tiap orang (terbaru dulu); karcis tanpa nama ikut sebagai "(tanpa nama)", diurut terakhir',
                      o['bersama'] == ['2026-12-12 0 Owner:1:12000,(tanpa nama):1:10000', '2026-12-11 -3000 Owner:1:50000,Budi Contoh:1:25000'] and o['orang'][-1].startswith('(tanpa nama)|1|0|0|0|1|1|10000'), [o['bersama'], o['orang']]))
            c.append(('lhPerPenjaga: malam tanpa nota dihitung terpisah (tidak dibebankan ke siapa pun)', o['tanpaNota'] == 1, o['tanpaNota']))
            c.append(('lhBaca: penghitung = nama tablet, lalu dihitungOleh (tutup hari di perangkat owner), lalu owner', o['penghitung'] == ['2026-12-13:Ani Contoh', '2026-12-12:owner', '2026-12-11:Budi Contoh', '2026-12-10:owner'], o['penghitung']))
    # ---- HALAMAN
    html = t[HALAMAN]
    if NODE:
        orang = [{'id': 'a1', 'nama': 'Ani Contoh', 'garam': GARAM, 'acak': pbkdf2('2580'), 'iterasi': ITER}, {'id': 'b2', 'nama': 'Budi Contoh', 'garam': GARAM, 'acak': pbkdf2('7319'), 'iterasi': ITER}]
        h = jalan_halaman(html, {}, [['nota', 15000]])
        L = h.get('langkah') or []
        c.append(('halaman: tanpa daftar orang → karcis langsung tersimpan "(darurat tanpa nama)", tanpa operator, tanpa ditanya (seperti kasir-v35)',
                  not h.get('galat') and len(L) == 1 and L[0]['antrean'] == [{'oleh': '(darurat tanpa nama)', 'operator': None}] and not L[0]['jagaTampil'] and L[0]['chip'] == '', h.get('galat') or L))
        h = jalan_halaman(html, {'darurat_jaga_daftar_v1': json.dumps(orang)}, [
            ['nota', 15000], ['pin', 'a1', '1111'], ['pin', 'a1', '2580'], ['nota', 20000], ['maju', 6 * 60000], ['nota', 5000], ['lewati'], ['nota', 7000], ['pin', 'b2', '7319']])
        L = h.get('langkah') or []
        if h.get('galat') or len(L) != 9: c.append(('halaman dengan daftar orang jalan', False, h.get('galat') or L))
        else:
            ani = {'oleh': 'Ani Contoh', 'operator': 'Ani Contoh'}; tanpa = {'oleh': '(darurat tanpa nama)', 'operator': None}; budi = {'oleh': 'Budi Contoh', 'operator': 'Budi Contoh'}
            c.append(('belum ada yang jaga: SIMPAN menanyakan "Siapa yang jaga?" dulu, karcis belum masuk antrean; chip merah "Siapa jaga?"',
                      L[0]['antrean'] == [] and L[0]['jagaTampil'] and L[0]['chip'] == 'Siapa jaga?', L[0]))
            c.append(('PIN salah: tidak menyimpan, layar tetap terbuka, sisa kesempatan disebut', L[1]['antrean'] == [] and L[1]['jagaTampil'] and 'sisa 4 kali' in L[1]['salah'], L[1]))
            c.append(('PIN benar (PBKDF2 = hashlib, sama dengan tablet) → karcis yang tertahan tersimpan oleh = operator = nama orangnya; chip "Jaga: <nama>"',
                      L[2]['antrean'] == [ani] and not L[2]['jagaTampil'] and L[2]['chip'] == 'Jaga: Ani Contoh', L[2]))
            c.append(('karcis berikutnya tidak ditanya lagi, tetap atas nama orang yang jaga', L[3]['antrean'] == [ani, ani] and not L[3]['jagaTampil'], L[3]))
            c.append(('5 menit tidak disentuh → SIMPAN menanyakan lagi (karcis belum masuk)', L[5]['antrean'] == [ani, ani] and L[5]['jagaTampil'], L[5]))
            c.append(('"Lewati" → karcis tertahan tersimpan "(darurat tanpa nama)" TANPA operator', L[6]['antrean'] == [ani, ani, tanpa] and not L[6]['jagaTampil'], L[6]))
            c.append(('sesudah Lewati, karcis berikutnya ditanya lagi; orang lain masuk dengan PIN-nya sendiri → atas nama orang itu',
                      L[7]['jagaTampil'] and L[8]['antrean'] == [ani, ani, tanpa, budi], [L[7], L[8]]))
        h = jalan_halaman(html, {'darurat_jaga_daftar_v1': json.dumps(orang)}, [['buka']] + [['pin', 'a1', '0000']] * 5 + [['pin', 'a1', '2580'], ['pin', 'b2', '7319']])
        L = h.get('langkah') or []
        c.append(('salah PIN 5 kali → nama itu terkunci (PIN benar pun ditolak); orang lain tetap bisa masuk',
                  not h.get('galat') and len(L) == 8 and 'terkunci' in L[5]['salah'] and 'terkunci' in L[6]['salah'] and L[6]['chip'] == 'Siapa jaga?' and L[7]['chip'] == 'Jaga: Budi Contoh', h.get('galat') or L))
    # ---- STATIS
    r = t['firestore.rules']
    kb = re.search(r'function kasirBuatJual\(\) \{(.*?)\n    \}', r, re.S)
    c.append(('rules: kasirBuatJual mengizinkan kolom oleh & operator (tanpa ubahan rules)', bool(kb) and "'oleh'" in kb.group(1) and "'operator'" in kb.group(1), ''))
    c.append(('rules: ringkasanKasir/{id} dibaca owner & kasir@, ditulis owner saja', re.search(r'match /ringkasanKasir/\{id\} \{\s*allow read: if owner\(\) \|\| kasir\(\);\s*allow write: if owner\(\);', r) is not None, ''))
    f = t['baru/js/data/firebase.js']
    c.append(('firebase.js: penerbit ringkasanKasir/jaga dipanggil di balik gerbang katalog kasir', re.search(r"if \(!g\.boleh\) return;\s*await terbitkanJagaKasir\(\);", f) is not None, ''))
    c.append(('firebase.js: dokumen jaga didengar (dokumen server belum terbaca = tidak terbit)', 'onSnapshot(doc(db, JK_KOLEKSI, JK_ID)' in f and "if (!db || !_jkServer.dariServer) return;" in f, ''))
    c.append(('tutup-hari-logika: susunTutup menulis dihitungOleh (perangkat owner; hitungan tablet sudah bernama)', 'if (penghitung && !H.tablet) dokTutup.dihitungOleh = penghitung;' in t['baru/js/layar/tutup-hari-logika.js'], ''))
    u = t['baru/js/layar/uang.js']
    c.append(('Uang › Tutup hari: "Yang menghitung laci" wajib dipilih bila owner sudah mengatur orang; kartu Selisih laci menampilkan per penjaga',
              'const pg = tdPerluPenghitung(d, TD.hitungTutup(d, kini())); if (pg) { set({ kabar: pg, kabarAwas: true }); return; }' in u and '${blokPenghitung(d, H)}' in u and '${blokPerPenjaga(P)}' in u and 'P = LH.lhPerPenjaga(k, LH.LH_TREN);' in u, ''))
    c.append(('karcis-logika: rincian membawa operator karcisnya (penjual tetap terbaca walau yang merinci owner)', 'if (p.operator) d.operator = p.operator;' in t['baru/js/layar/karcis-logika.js'], ''))
    c.append(('halaman: karcis bernama menulis oleh & operator; tanpa nama tetap "(darurat tanpa nama)"',
              "if (jagaNama) { trx.oleh = jagaNama; trx.operator = jagaNama; } else trx.oleh = '(darurat tanpa nama)';" in html, ''))
    v = re.findall(r"var VERSI_APLIKASI = '([^']+)'", html); sw = re.findall(r"const VERSI = '([^']+)'", t['sw-kasir.js']); kk = re.findall(r"KK_VERSI_KASIR_TERBARU = '([^']+)'", t['baru/js/data/katalog-kasir.js'])
    c.append(('versi naik bersama: halaman = sw-kasir.js = KK_VERSI_KASIR_TERBARU = kasir-v36', v == sw == kk == ['kasir-v36'], [v, sw, kk]))
    return c


KONTROL = [
    ('SIMPAN tidak menanyakan orang', {HALAMAN: [("  if (!jagaSekarang() && daftarJaga().length && !lewatiJagaSekali) { bukaJaga(true); return; }\n", "")]}),
    ('karcis tanpa operator', {HALAMAN: [("trx.oleh = jagaNama; trx.operator = jagaNama;", "trx.oleh = jagaNama;")]}),
    ('PIN tidak dibandingkan (semua PIN diterima)', {HALAMAN: [("if (h === String(o.acak)) {", "if (true) {")]}),
    ('5 menit diam tidak mengosongkan', {HALAMAN: [("if (Date.now() - (Number(j.sentuh) || 0) >= JAGA_DIAM_MS) { localStorage.removeItem(K_JAGA); return null; }", "")]}),
    ('kunci salah PIN tidak dihormati', {HALAMAN: [("if (Number(r.sampai) > kini) {", "if (false) {")]}),
    ('Lewati meneruskan nama orang sebelumnya', {HALAMAN: [("var jagaNama = (jagaSekarang() || {}).nama || ''; lewatiJagaSekali = false;", "var jagaNama = (jagaSekarang() || {}).nama || 'Ani Contoh'; lewatiJagaSekali = false;")]}),
    ('jkIsi mengirim orang libur', {'baru/js/data/jaga-kasir.js': [(".filter((o) => o.aktif && o.garam", ".filter((o) => o.garam")]}),
    ('jkTertinggal terbit walau server belum terbaca', {'baru/js/data/jaga-kasir.js': [("if (!isi || serverAda === null || serverAda === undefined) return null;", "if (!isi) return null;")]}),
    ('lhPenjaga: rincian karcis lama tanpa operator dianggap Owner', {'baru/js/layar/laci-logika.js': [("  if (p.asalDarurat) return '';\n", "")]}),
    ('lhPerPenjaga menghitung nota yang dikoreksi', {'baru/js/layar/laci-logika.js': [("if (!p || p.dibatalkan || p.dikoreksiOleh) return;", "if (!p || p.dibatalkan) return;")]}),
    ('lhPerPenjaga membebankan malam bergantian ke semua', {'baru/js/layar/laci-logika.js': [("if (P.length === 1) {", "if (P.length >= 1) {")]}),
    ('tutup hari tidak menulis dihitungOleh', {'baru/js/layar/tutup-hari-logika.js': [("if (penghitung && !H.tablet) dokTutup.dihitungOleh = penghitung;", "")]}),
    ('Uang › Tutup hari tidak menanyakan penghitung', {'baru/js/layar/uang.js': [("const pg = tdPerluPenghitung(d, TD.hitungTutup(d, kini())); if (pg) { set({ kabar: pg, kabarAwas: true }); return; } ", "")]}),
    ('penerbit jaga tidak dipanggil', {'baru/js/data/firebase.js': [("  await terbitkanJagaKasir();\n", "")]}),
    ('rincian tidak membawa operator', {'baru/js/layar/karcis-logika.js': [("    if (p.operator) d.operator = p.operator;\n", "")]}),
]


def berkas():
    t = {p: baca(p) for p in STATIS}
    t['baru/js/data/jaga-kasir.js'] = baca('baru/js/data/jaga-kasir.js')
    return t


def jalankan(t):
    js = bundel_baru.bundel(MODUL)
    for m in ('baru/js/data/jaga-kasir.js', 'baru/js/layar/laci-logika.js'):
        asli = baca(m)
        if t[m] != asli:
            assert bundel_baru.polos(asli) in js, 'bundel tidak memuat ' + m
            js = js.replace(bundel_baru.polos(asli), bundel_baru.polos(t[m]))
    t = dict(t); t['__bundel'] = js
    return periksa(t)


def utama():
    if '--kontrol' in sys.argv:
        diam = []
        for nama, ubah in KONTROL:
            t = berkas()
            for b, ganti in ubah.items():
                for lama, baru in ganti:
                    assert lama in t[b], 'kontrol basi: ' + b + ' · ' + lama[:80]
                    t[b] = t[b].replace(lama, baru, 1)
            hasil = jalankan(t)
            if any(ok is None for _, ok, _ in hasil) and not any(ok is False for _, ok, _ in hasil): print('  -  ' + nama + ' — tidak terukur (tanpa node)'); continue
            if any(ok is False for _, ok, _ in hasil): print('  ok kontrol: ' + nama)
            else: print('  DIAM: ' + nama); diam.append(nama)
        print(('KONTROL %d/%d ketahuan' % (len(KONTROL) - len(diam), len(KONTROL))))
        sys.exit(3 if diam else 0)
    hasil = jalankan(berkas()); lulus = gagal = 0
    for label, ok, bukti in hasil:
        if ok is None: print('  -  ' + label + ' — ' + str(bukti))
        elif ok: lulus += 1; print('  ok ' + label)
        else: gagal += 1; print('GAGAL ' + label + ' → ' + json.dumps(bukti, ensure_ascii=False)[:600])
    print('SIAPA YANG JAGA (HP kasir darurat): %d lulus · %d gagal' % (lulus, gagal))
    sys.exit(1 if gagal else 0)


if __name__ == '__main__':
    utama()
