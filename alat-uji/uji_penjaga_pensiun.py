#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_penjaga_pensiun.py — empat penjaga pola cacat yang IKUT DIHAPUS saat sistem lama pensiun (3 Okt 2026), diperiksa satu per satu di /baru/ (17 Des 2026).

Dulu (hanya membaca index.html, tidak dijalankan CI): uji_dua_arah.py, uji_gagal_tertutup.py, uji_onclick_aman.py, uji_stok_minus.py (+ ukur_jepitan.sh).
Hasil pemeriksaan di /baru/ dan penjaganya sekarang:

  1. DUA ARAH (jumlah kaki terjepit Math.max(0, …) jadi saklar kalimat "kas berubah wujud"):
     kartu "ke mana uang / vonis kas" sistem lama TIDAK dipindah ke /baru/ — tidak ada jadiStok / jadiPiutang / jadiKasbon. Penjaga di sini = kawat sandung:
     begitu kaki itu muncul lagi, penjumlahan terjepit dilarang dan kalimat arah sebaliknya wajib ada.
  2. GAGAL TERTUTUP (gerbang yang tidak bisa bertanya malah membuka):
     ditemukan di daftar periksa Kunci bulan — antrean perangkat yang TIDAK dilaporkan dibaca 0 (`Number(p.antrean) || 0`) dan daftar perangkat dari
     salinan perangkat (belum dijawab server) dipercaya. Dibetulkan di kunci-periode-logika.js; perilakunya diuji JALAN di uji_kunci_periode.py
     (+ kontrol). Di sini: jangkar statis supaya bentuk lamanya tidak kembali.
  3. ONCLICK / ESCAPE (`.replace(/"/g, '&quot;')` saja, tanpa `&` lebih dulu):
     onclick sebaris sudah mustahil (CSP, uji_csp.py) dan template h`` meng-escape sendiri (inti/dom.js esc). Satu sisa bentuk setengah-escape ada di
     jual.js (pil Atur struk, nilainya konstanta) — kini esc(). Di sini: bentuk itu dilarang di semua berkas yang terbit, kecuali di dalam escaper
     penuh yang meng-escape & lebih dulu.
  4. STOK MINUS (stok minus diucapkan / dinilai "0"):
     sudah setara: mesin neraca (baru/js/mesin/beku.js hitungNeraca) tidak menjepit, membawa sackMinus / bagsMinus / adaStokMinus keluar, dan dijaga
     beku2.py --sidik + uji_stok_baru.py (LBH-7). Di sini: jangkar statis + kedua penjaga itu tetap terdaftar di CI.

    python3 alat-uji/uji_penjaga_pensiun.py            → N lulus · 0 gagal
    python3 alat-uji/uji_penjaga_pensiun.py --kontrol  → tiap pola yang dirusak di memori wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, glob

SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))


def baca(rel):
    with open(os.path.join(AKAR, rel), encoding='utf-8') as f: return f.read()


def berkas_terbit():
    """Semua berkas kode yang diterbitkan: /baru/ (js + html) dan kasir darurat."""
    daftar = sorted(glob.glob(os.path.join(AKAR, 'baru', 'js', '**', '*.js'), recursive=True) + glob.glob(os.path.join(AKAR, 'baru', '*.html')))
    daftar.append(os.path.join(AKAR, 'kasir-darurat-nominal.html'))
    return {os.path.relpath(p, AKAR): open(p, encoding='utf-8').read() for p in daftar}


SETENGAH = ".replace(/\"/g, '&quot;')"
AMP = ".replace(/&/g, '&amp;')"
JSON_REPLACE = re.compile(r"JSON\.stringify\([^;]{0,160}?\)\s*\.replace\(/\"/g")
DUA_ARAH_JEPIT = re.compile(r"Math\.max\(0,\s*jadi(Stok|Piutang|Kasbon)\)")
KAKI = re.compile(r"\bjadi(Stok|Piutang|Kasbon)\b(?!\s*:)")


def periksa(B):
    """B = { path: isi }. Kembali (lulus, [gagal])."""
    lulus, gagal = 0, []

    def ok(nama, syarat, ket=''):
        nonlocal lulus
        if syarat: lulus += 1
        else: gagal.append(nama + (' → ' + ket if ket else ''))

    # ---- 3 · escape setengah
    salah = []
    for p, isi in B.items():
        for i, baris in enumerate(isi.split('\n'), 1):
            j = baris.find(SETENGAH)
            while j >= 0:
                if baris.rfind(AMP, 0, j) < 0: salah.append('%s:%d' % (p, i))
                j = baris.find(SETENGAH, j + 1)
    ok('3 escape: tidak ada .replace(/"/g, \'&quot;\') tanpa & di-escape lebih dulu di baris yang sama (pakai esc() dari inti/dom.js)', not salah, ', '.join(salah[:8]))
    js_rep = ['%s' % p for p, isi in B.items() if JSON_REPLACE.search(isi)]
    ok('3 escape: tidak ada JSON.stringify(…).replace(/"/g …) (bentuk onclick sistem lama)', not js_rep, ', '.join(js_rep))
    dom = B.get('baru/js/inti/dom.js', '')
    ok('3 escape: esc() di inti/dom.js meng-escape & LEBIH DULU, lalu < > " \'', re.search(r"export const esc = \(s\) => String\(s == null \? '' : s\)\s*\.replace\(/&/g, '&amp;'\)\.replace\(/</g, '&lt;'\)\.replace\(/>/g, '&gt;'\)\.replace\(/\"/g, '&quot;'\)\.replace\(/'/g, '&#39;'\);", dom) is not None)
    jual = B.get('baru/js/layar/jual.js', '')
    ok('3 escape: pil Atur struk (jual.js) memakai esc() untuk nilai data-*', "'data-' + k + '=\"' + esc(data[k]) + '\"'" in jual)

    # ---- 2 · gagal tertutup (perilaku diuji jalan di uji_kunci_periode.py)
    kp = B.get('baru/js/layar/kunci-periode-logika.js', '')
    ok('2 gagal tertutup: daftar periksa Kunci bulan menahan bila denyut perangkat dari salinan perangkat (koleksiDariCache)', "const basiDenyut = koleksiDariCache('perangkatStatus');" in kp and "tambah({ id: 'denyutServer', blokir: true, ok: !basiDenyut," in kp)
    ok('2 gagal tertutup: antrean yang tidak dilaporkan = belum kosong (bukan `Number(p.antrean) || 0`)', "const antreTakTahu = (p) => typeof p.antrean !== 'number' || !isFinite(p.antrean);" in kp
       and "perangkat.filter((p) => antreTakTahu(p) || p.antrean > 0)" in kp and "(Number(p.antrean) || 0) > 0" not in kp)

    # ---- 1 · dua arah (kawat sandung: fiturnya belum ada di /baru/)
    jepit = [p for p, isi in B.items() if DUA_ARAH_JEPIT.search(isi)]
    ok('1 dua arah: tidak ada kaki jadiStok / jadiPiutang / jadiKasbon yang dijepit Math.max(0, …)', not jepit, ', '.join(jepit))
    kaki = [p for p, isi in B.items() if KAKI.search(isi) and not p.endswith('uang-logika.js')]   # uang-logika: opsi { jadiKasbon: true } = pilihan catat, bukan kaki
    ada_kalimat = all(any(f in isi for isi in B.values()) for f in ('Dari stok lama', 'Piutang mengempis', 'Kasbon kembali'))
    ok('1 dua arah: kaki "kas berubah wujud" muncul lagi → kalimat arah sebaliknya (Dari stok lama / Piutang mengempis / Kasbon kembali) wajib ikut dipindah', not kaki or ada_kalimat, ', '.join(kaki))

    # ---- 4 · stok minus (mesin beku + uji_stok_baru)
    beku = B.get('baru/js/mesin/beku.js', '')
    i = beku.find('function hitungNeraca('); ner = beku[i:i + 4000] if i >= 0 else ''
    ok('4 stok minus: hitungNeraca ada dan TIDAK menjepit sisaKg / sisaUnit stok jadi 0', bool(ner) and not re.search(r"Math\.max\(0,\s*stok[KB]\[[mk]\]\.sisa(Kg|Unit)", ner))
    ok('4 stok minus: hitungNeraca membawa daftar minus keluar (sackMinus, bagsMinus, adaStokMinus)', all(re.search(x, ner) for x in (r'const sackMinus\s*=', r'const bagsMinus\s*=', r'adaStokMinus\s*:')))
    wf = B.get('.github/workflows/pages.yml', '')
    ok('4 stok minus + 2 gagal tertutup: penjaganya tetap dijalankan CI (beku2 --sidik, uji_stok_baru + kontrol, uji_kunci_periode + kontrol, uji ini + kontrol)',
       all(x in wf for x in ('python3 alat-uji/beku2.py --sidik', 'python3 alat-uji/uji_stok_baru.py && python3 alat-uji/uji_stok_baru.py --kontrol',
                             'python3 alat-uji/uji_kunci_periode.py && python3 alat-uji/uji_kunci_periode.py --kontrol',
                             'python3 alat-uji/uji_penjaga_pensiun.py && python3 alat-uji/uji_penjaga_pensiun.py --kontrol')))
    usb = B.get('alat-uji/uji_stok_baru.py', '')
    ok('4 stok minus: uji_stok_baru.py masih menjembatani Gudang ke Neraca lewat buku minus (LBH-7)', "LBH-7 Gudang › Modal: rumus menjembatani ke Neraca" in usb)
    return lulus, gagal


def kumpul():
    B = berkas_terbit()
    for rel in ('.github/workflows/pages.yml', 'alat-uji/uji_stok_baru.py'): B[rel] = baca(rel)
    return B


def ganti(B, rel, lama, baru):
    C = dict(B); isi = C[rel]
    if lama not in isi: return None
    C[rel] = isi.replace(lama, baru, 1); return C


if __name__ == '__main__':
    B = kumpul()
    if '--kontrol' in sys.argv:
        rusak = {
            '3: setengah-escape sistem lama kembali di jual.js': ganti(B, 'baru/js/layar/jual.js', "esc(data[k])", "String(data[k]).replace(/\"/g, '&quot;')"),
            '3: bentuk onclick JSON.stringify(…).replace disuntik': ganti(B, 'baru/js/layar/jual.js', "export function", "const __r = (n) => 'onclick=\"f(' + JSON.stringify(n).replace(/\"/g, '&quot;') + ')\"';\nexport function"),
            '3: esc() tidak lagi meng-escape & lebih dulu': ganti(B, 'baru/js/inti/dom.js', ".replace(/&/g, '&amp;').replace(/</g, '&lt;')", ".replace(/</g, '&lt;')"),
            '2: penahan denyut basi dicabut': ganti(B, 'baru/js/layar/kunci-periode-logika.js', "ok: !basiDenyut,", "ok: true,"),
            '2: antrean tak dilaporkan dibaca 0 lagi': ganti(B, 'baru/js/layar/kunci-periode-logika.js', "perangkat.filter((p) => antreTakTahu(p) || p.antrean > 0)", "perangkat.filter((p) => (Number(p.antrean) || 0) > 0)"),
            '1: kaki dua arah dipindah dengan jepitan': dict(B, **{'baru/js/layar/wujud-uji.js': 'const habis = Math.max(0, jadiStok) + Math.max(0, jadiPiutang);'}),
            '1: kaki dua arah dipindah TANPA kalimat arah sebaliknya': dict(B, **{'baru/js/layar/wujud-uji.js': 'const kaki = [["stok", jadiStok], ["piutang", jadiPiutang]];'}),
            '4: neraca menjepit stok minus jadi 0': ganti(B, 'baru/js/mesin/beku.js', "a + (stokK[m].sisaKg || 0) * (stokK[m].hppTerakhirPerKg || 0), 0);", "a + Math.max(0, stokK[m].sisaKg || 0) * (stokK[m].hppTerakhirPerKg || 0), 0);"),
            '4: neraca tidak membawa daftar merek minus': ganti(B, 'baru/js/mesin/beku.js', "const sackMinus", "const sackMinusLama"),
            '4: uji_stok_baru dicabut dari CI': ganti(B, '.github/workflows/pages.yml', "python3 alat-uji/uji_stok_baru.py && python3 alat-uji/uji_stok_baru.py --kontrol", "true"),
        }
        kode = 0
        for nama, C in rusak.items():
            if C is None: print('KONTROL BASI  ' + nama); kode = 3; continue
            l, g = periksa(C)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = periksa(B)
    print('PENJAGA PENSIUN: %d lulus · %d gagal' % (l, len(g))); [print('   ✗ ' + x) for x in g]
    sys.exit(1 if g else 0)
