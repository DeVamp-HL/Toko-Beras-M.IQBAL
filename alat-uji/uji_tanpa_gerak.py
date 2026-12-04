#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_tanpa_gerak.py — SAKLAR ANIMASI per perangkat (owner 4 Des 2026: "Animasi tolong bisa dimatikan, buatkan tombol On/Off. Terutama di tablet.").
  · jsc: inti/tanpa-gerak.js — bawaan nyala; Mati → localStorage + kelas html.tanpa-gerak; kurangiGerak() = saklar ATAU "kurangi gerakan" perangkat
  · statis: css/tanpa-gerak.css sama dengan bentukan alat-uji/buat_tanpa_gerak.py (tiap blok reduced-motion ikut), dimuat index.html; TIDAK ada lagi
    pemeriksaan prefers-reduced-motion sendiri di JS (semua lewat kurangiGerak); kartu Animasi di Menu staf (tablet) & panel Perangkat owner.

    python3 alat-uji/uji_tanpa_gerak.py            → N lulus · 0 gagal
    python3 alat-uji/uji_tanpa_gerak.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, subprocess, tempfile, glob
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import buat_tanpa_gerak as BTG  # noqa: E402
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
TG, MN, IX, CSS = 'baru/js/inti/tanpa-gerak.js', 'baru/js/layar/menu.js', 'baru/index.html', 'baru/css/tanpa-gerak.css'
GERAK_JS = ['baru/js/app.js', 'baru/js/inti/gerak.js', 'baru/js/inti/gerbang.js', 'baru/js/inti/langit.js', 'baru/js/layar/adegan.js', 'baru/js/layar/dasbor-kisi.js', 'baru/js/layar/ringkasan.js']
baca = lambda p: open(os.path.join(AKAR, p), encoding='utf-8').read()

JSUJI = r"""
var gagal = [], n = 0; function ok(nama, c, x) { n++; if (!c) gagal.push(nama + (x === undefined ? '' : ' → ' + x)); }
var simpan = {}; var localStorage = { getItem: function (k) { return k in simpan ? simpan[k] : null; }, setItem: function (k, v) { simpan[k] = String(v); }, removeItem: function (k) { delete simpan[k]; } };
var kelas = {}; var document = { documentElement: { classList: { toggle: function (c, v) { kelas[c] = !!v; } } } };
var sistem = false; function matchMedia(q) { return { matches: sistem && q.indexOf('prefers-reduced-motion') >= 0 }; }
ok('bawaan NYALA: tgMati false, kurangiGerak false', !tgMati() && !kurangiGerak());
ok('setel Mati → tersimpan di perangkat ini + kelas html.tanpa-gerak + kurangiGerak true', setelTanpaGerak(true) === true && simpan[TG_KUNCI] === '1' && kelas['tanpa-gerak'] === true && kurangiGerak());
ok('setel Nyala lagi → simpanan dihapus, kelas lepas', setelTanpaGerak(false) === false && !(TG_KUNCI in simpan) && kelas['tanpa-gerak'] === false && !kurangiGerak());
sistem = true; ok('perangkat "kurangi gerakan" tetap dihormati walau saklar nyala', !tgMati() && kurangiGerak()); sistem = false;
simpan[TG_KUNCI] = '1'; kelas = {}; pasangTanpaGerak(); ok('pasangTanpaGerak saat mulai membaca simpanan', kelas['tanpa-gerak'] === true);
localStorage.getItem = function () { throw new Error('terkunci'); }; ok('penyimpanan terkunci → dianggap nyala, tidak jatuh', !tgMati());
print(JSON.stringify({ n: n, gagal: gagal }));
"""


def jalan(tg):
    js = re.sub(r'^export ', '', tg, flags=re.M) + JSUJI
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f: f.write(js)
    r = subprocess.run([JSC, f.name], capture_output=True, text=True); os.unlink(f.name)
    import json
    try: return json.loads(r.stdout.strip().split('\n')[-1])
    except Exception: return {'n': 1, 'gagal': ['JSC JATUH ' + (r.stderr or r.stdout)[:300]]}


def statis(t):
    g = []
    if t['css'] != BTG.bentuk(): g.append('css/tanpa-gerak.css tidak sama dengan bentukan buat_tanpa_gerak.py (blok kurangi gerakan baru tidak ikut)')
    nblok = sum(len(BTG.MEDIA.findall(BTG.buang_komentar(baca(p)))) for p in glob.glob(os.path.join(AKAR, 'baru/css/*.css')) if not p.endswith('tanpa-gerak.css'))
    if nblok < 60: g.append('blok kurangi gerakan di CSS terbaca cuma ' + str(nblok))
    if 'html.tanpa-gerak .panggung { display: none !important; }' not in t['css']: g.append('adegan bayar tidak disembunyikan saat animasi mati')
    if 'html.tanpa-gerak *, html.tanpa-gerak *::before, html.tanpa-gerak *::after {' not in t['css']: g.append('penjepit umum hilang')
    if t['ix'].find('href="css/tanpa-gerak.css"') < t['ix'].find('href="css/langit.css"') or 'href="css/tanpa-gerak.css"' not in t['ix']: g.append('index.html tidak memuat tanpa-gerak.css sesudah css lain')
    if '<link rel="modulepreload" href="js/inti/tanpa-gerak.js">' not in t['ix']: g.append('modulepreload tanpa-gerak.js hilang')
    for p in GERAK_JS:
        s = t[p]
        if 'prefers-reduced-motion' in re.sub(r'//[^\n]*', '', s): g.append(p + ' masih memeriksa "kurangi gerakan" sendiri (saklar tidak dibaca)')
        if 'kurangiGerak()' not in s: g.append(p + ' tidak memanggil kurangiGerak()')
    if 'pasangTanpaGerak();' not in t['baru/js/app.js']: g.append('app.js tidak memasang saklar saat mulai')
    mn = t['mn']
    if 'function gambarAnimasi(s)' not in mn or "data-aksi=\"animasiSetel\" data-n=\"0\"" not in mn or "data-aksi=\"animasiSetel\" data-n=\"1\"" not in mn: g.append('kartu Animasi / tombol nyala-mati hilang')
    if mn.count('${gambarAnimasi(s)}') != 2: g.append('kartu Animasi tidak ada di Menu tablet & panel Perangkat owner')
    if "animasiSetel: ({ n }) => { const mati = setelTanpaGerak(String(n) === '0');" not in mn: g.append('tombol tidak menyetel saklar')
    return g


def semua(ganti=None):
    t = {'tg': baca(TG), 'css': baca(CSS), 'ix': baca(IX), 'mn': baca(MN)}
    for p in GERAK_JS: t[p] = baca(p)
    if ganti: k, a, b = ganti; assert t[k].count(a) >= 1, 'kontrol basi: ' + a[:60]; t[k] = t[k].replace(a, b)
    h = jalan(t['tg']); g = statis(t)
    return h['n'] + 14 - len(g), h['gagal'] + g


RUSAK = [
    ('bawaan mati', 'tg', "ls.getItem(TG_KUNCI) === '1'", "ls.getItem(TG_KUNCI) !== '0'"),
    ('kurangi gerakan perangkat diabaikan', 'tg', "return typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;", 'return false;'),
    ('kelas html tidak dipasang', 'tg', "classList.toggle('tanpa-gerak', tgMati())", "classList.toggle('tanpa-gerak', false)"),
    ('penyimpanan terkunci menjatuhkan aplikasi', 'tg', "try { return !!ls && ls.getItem(TG_KUNCI) === '1'; } catch (e) { return false; }", "return !!ls && ls.getItem(TG_KUNCI) === '1';"),
    ('css basi (blok baru tidak dibentuk)', 'css', 'html.tanpa-gerak .panggung { display: none !important; }', ''),
    ('index tidak memuat css', 'ix', '<link rel="stylesheet" href="css/tanpa-gerak.css">', ''),
    ('adegan memeriksa kurangi gerakan sendiri', 'baru/js/layar/adegan.js', 'document.hidden || kurangiGerak();', "document.hidden || matchMedia('(prefers-reduced-motion: reduce)').matches;"),
    ('langit tidak membaca saklar', 'baru/js/inti/langit.js', 'const diam = () => kurangiGerak();', 'const diam = () => false;'),
    ('kartu tablet hilang', 'mn', "${ntAplikasi() ? h`${gambarNotifTablet(s)}${gambarLayarPenuh(s)}` : ''}\n      ${gambarAnimasi(s)}", "${ntAplikasi() ? h`${gambarNotifTablet(s)}${gambarLayarPenuh(s)}` : ''}"),
    ('tombol terbalik', 'mn', "setelTanpaGerak(String(n) === '0')", "setelTanpaGerak(String(n) === '1')"),
]

if __name__ == '__main__':
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, k, a, b in RUSAK:
            try: l, g = semua((k, a, b))
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' ' + str(e)); kode = 3; continue
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:110] if g else '-'))
            if not g: kode = 3
        print('KONTROL ' + ('LULUS' if not kode else 'GAGAL') + ' ' + str(len(RUSAK))); sys.exit(kode)
    l, g = semua()
    print('SAKLAR ANIMASI: %d lulus · %d gagal' % (l, len(g))); [print('   ✗ ' + x) for x in g]
    sys.exit(1 if g else 0)
