#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
buat_tanpa_gerak.py — membentuk baru/css/tanpa-gerak.css dari SEMUA blok `@media (prefers-reduced-motion: reduce) { … }` di baru/css/*.css
(saklar animasi per perangkat, owner 4 Des 2026). Tiap aturan di blok itu disalin dengan awalan `html.tanpa-gerak` pada tiap selektornya, jadi
saklar Menu "Animasi: Mati" memberi tampilan yang SAMA dengan setelan "kurangi gerakan" perangkat — termasuk keadaan diam yang dirancang (koin omzet
disembunyikan, pita langsung tampil, dll.). Ditambah penjepit umum untuk animasi/transisi yang tidak punya blok sendiri.

    python3 alat-uji/buat_tanpa_gerak.py            → tulis ulang baru/css/tanpa-gerak.css
    python3 alat-uji/buat_tanpa_gerak.py --periksa  → keluar 1 bila berkas tidak sama dengan hasil bentukan (CSS diubah tanpa membentuk ulang)
"""
import os, re, sys
AKAR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CSS = os.path.join(AKAR, 'baru', 'css')
HASIL = os.path.join(CSS, 'tanpa-gerak.css')
AWALAN = 'html.tanpa-gerak'
MEDIA = re.compile(r'@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)\s*\{')
PENJEPIT = """/* penjepit umum: gerak yang tidak punya blok "kurangi gerakan" sendiri langsung ke keadaan akhirnya, putaran berhenti sesudah satu kali */
html.tanpa-gerak *, html.tanpa-gerak *::before, html.tanpa-gerak *::after {
  animation-duration: 0.001ms !important; animation-delay: 0s !important; animation-iteration-count: 1 !important;
  transition-duration: 0.001ms !important; transition-delay: 0s !important; scroll-behavior: auto !important;
}
"""


def buang_komentar(t):
    return re.sub(r'/\*.*?\*/', '', t, flags=re.S)


def tutup(t, i):
    """Indeks '}' penutup untuk '{' di t[i-1] (kurung bersarang)."""
    d = 1
    while i < len(t):
        c = t[i]
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return i
        elif c in '"\'':
            j = t.index(c, i + 1); i = j
        i += 1
    raise ValueError('kurung kurawal tidak menutup')


def pecah_selektor(s):
    out, buf, d = [], '', 0
    for c in s:
        if c in '([': d += 1
        elif c in ')]': d -= 1
        if c == ',' and d == 0: out.append(buf.strip()); buf = ''
        else: buf += c
    if buf.strip(): out.append(buf.strip())
    return out


def awali(sel):
    if re.match(r'^html(?![\w-])', sel): return AWALAN + sel[4:]
    if sel.startswith(':root'): return ':root.tanpa-gerak' + sel[5:]
    return AWALAN + ' ' + sel


def aturan(isi):
    """Aturan di dalam satu blok media → daftar (selektor-list, deklarasi)."""
    out, i = [], 0
    while True:
        j = isi.find('{', i)
        if j < 0: break
        k = tutup(isi, j + 1)
        sel = isi[i:j].strip(); dek = isi[j + 1:k].strip()
        if sel.startswith('@'): raise ValueError('blok bersarang di dalam media kurangi gerakan belum didukung: ' + sel[:60])
        if sel: out.append((sel, dek))
        i = k + 1
    return out


def bentuk():
    bagian = []
    for nama in sorted(os.listdir(CSS)):
        if not nama.endswith('.css') or nama == 'tanpa-gerak.css': continue
        t = buang_komentar(open(os.path.join(CSS, nama), encoding='utf-8').read())
        blok = []
        for m in MEDIA.finditer(t):
            k = tutup(t, m.end())
            for sel, dek in aturan(t[m.end():k]):
                blok.append(', '.join(awali(s) for s in pecah_selektor(sel)) + ' { ' + ' '.join(dek.split()) + ' }')
        if blok: bagian.append('/* ' + nama + ' */\n' + '\n'.join(blok))
    kepala = ('/* DIBENTUK alat-uji/buat_tanpa_gerak.py — JANGAN diubah tangan. Saklar animasi per perangkat (owner 4 Des 2026): <html class="tanpa-gerak">\n'
              '   = tampilan "kurangi gerakan". Sumber: semua blok @media (prefers-reduced-motion: reduce) di baru/css/*.css. */\n')
    return kepala + PENJEPIT + '\n'.join(bagian) + '\n'


if __name__ == '__main__':
    baru = bentuk()
    if '--periksa' in sys.argv:
        lama = open(HASIL, encoding='utf-8').read() if os.path.exists(HASIL) else ''
        if lama != baru: print('tanpa-gerak.css BASI — jalankan: python3 alat-uji/buat_tanpa_gerak.py'); sys.exit(1)
        print('tanpa-gerak.css sama dengan bentukan (' + str(baru.count('html.tanpa-gerak')) + ' selektor)'); sys.exit(0)
    open(HASIL, 'w', encoding='utf-8').write(baru)
    print('ditulis ' + os.path.relpath(HASIL, AKAR) + ' · ' + str(baru.count('\n')) + ' baris · ' + str(baru.count('html.tanpa-gerak')) + ' selektor')
