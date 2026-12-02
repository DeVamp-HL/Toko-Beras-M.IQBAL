#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
periksa_ketuk_ganda.py — paket B (2 Des 2026): penangan ketukan yang MENULIS wajib mengembalikan janjinya ke delegasi (inti/dom.js).

Kenapa: penahan ketukan ganda di delegasi() hanya melihat janji yang DIKEMBALIKAN penangan. Penangan yang memanggil tulis(…) tanpa `return` / `await`
membuang janjinya — delegasi menganggap ketukannya sudah selesai, jadi ketukan kedua dalam jendela tulis (≤1,5 detik) mencatat dua kali. Hari paket B
ditambal ada 17 penangan seperti itu (Jual 7, panel Antar 2, panel Pesanan 5, Laporan 3).

Yang disensus: setiap peta yang diberikan ke `delegasi(akar, PETA)` — objek awalnya (`{ … }` / `Object.assign({ … }, panel(…), …)`), peta yang digabung
belakangan (`Object.assign(PETA, …)`: objek harfiah, objek yang DIKEMBALIKAN fungsi panel `aksiPanelX(…)`, dan `X.aksi` milik `const X = buatPanelY(…)`),
serta penugasan `PETA.nama = …`.
Penulis: tulisDokumen, tulisBertahap, perbaruiKolom, hapusDokumen, arsipkanDokumen, pulihkanArsip, tulis, ctx.tulis, ctx.bukti.simpan,
opsi.tulisUlangDitolak — ditambah fungsi lokal yang memanggil penulis (dihitung sampai tetap), penangan peta yang menulis (`PETA.nama(…)`), dan
pembungkus `const asal = PETA.nama;` atas penangan yang menulis.
Aturan: penangan yang memanggil penulis berupa panah EKSPRESI (`() => tulis(…)`), ATAU setiap panggilan penulisnya didahului `await` / `return`
(atau berada di pernyataan `return …`).
Juga: kotak isian `data-enter="X"` yang punya tombol `data-aksi="X"` wajib membawa data-* yang sama (selain aksi/enter/ketik) — kunci ketukan
Enter dan ketuk harus sama, kalau tidak Enter lalu ketuk mencatat dua kali.
Pengecualian bernama (sengaja tidak ditahan): Jual chip / sering (pasang barcode, ketukan rak harus tetap beruntun) dan pilihPelanggan /
enterPelanggan (pasang NFC, kiriman tanda kenal "yang terbaru menang"). Penulis LEPAS-TEMBAK bernama (tidak dihitung penulis): Jual catatStruk —
baris riwayat "struk keluar" sesudah WA dibuka / struk tercetak, sengaja tidak menunda layar; cetak ulang dijaga sedangCetak / printerSibuk sendiri.

    python3 alat-uji/periksa_ketuk_ganda.py            → 0 temuan = lulus (keluar 0), ada temuan = keluar 1
    python3 alat-uji/periksa_ketuk_ganda.py --kontrol  → kerusakan yang disisipkan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import glob, os, re, sys
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
from periksa_impor import buang_komentar_teks  # noqa: E402
from periksa_penangan_ganda import tutup, argumen  # noqa: E402

PENULIS = ['tulisDokumen', 'tulisBertahap', 'perbaruiKolom', 'hapusDokumen', 'arsipkanDokumen', 'pulihkanArsip', 'tulis',
           'ctx.tulis', 'ctx.bukti.simpan', 'opsi.tulisUlangDitolak']
PENGECUALIAN = {('baru/js/layar/jual.js', n) for n in ('chip', 'sering', 'pilihPelanggan', 'enterPelanggan')}
PENULIS_LEPAS = {('baru/js/layar/jual.js', 'catatStruk')}
RUTE = ('aksi', 'enter', 'ketik')
NAMA = r'[A-Za-z_$][\w$]*'


def baris(t, i): return t.count('\n', 0, i) + 1


def panggil_re(nama):
    return re.compile(r'(?<![\w$.])' + re.escape(nama) + r'\s*\(')


def panggilan(t, a, b, penulis):
    """Posisi panggilan penulis di t[a:b] (deklarasi `function nama(` tidak dihitung)."""
    out = []
    for n in penulis:
        for m in panggil_re(n).finditer(t, a, b):
            if re.search(r'function\s*$', t[max(0, m.start() - 20):m.start()]): continue
            out.append((m.start(), n))
    return sorted(out)


def ujung_nilai(t, i, henti=',}'):
    """Dari t[i] maju sampai tanda henti di kedalaman 0 (atau penutup yang tak berpasangan) → indeks akhir nilai."""
    d = 0; j = i; n = len(t)
    while j < n:
        c = t[j]
        if c in '{[(': d += 1
        elif c in '}])':
            if d == 0: return j
            d -= 1
        elif d == 0 and c in henti: return j
        j += 1
    return n


def entri_objek(t, i):
    """t[i] = '{' → [(nama, awal_nilai, akhir_nilai)] kunci tingkat pertama (nama: nilai, atau singkatan `nama`)."""
    akhir = tutup(t, i); out = []; j = i + 1
    while j < akhir:
        while j < akhir and t[j] in ' \t\r\n,': j += 1
        if j >= akhir: break
        if t.startswith('...', j): j = ujung_nilai(t, j) + 1; continue
        m = re.match(r'(async\s+)?(' + NAMA + r')\s*(:(?!:)|\(|(?=[,}\s]))', t[j:akhir + 1])
        if not m: j = ujung_nilai(t, j) + 1; continue
        if m.group(3) == '(':   # metode singkat `nama(…) { … }`
            a = j + m.start(2); k = ujung_nilai(t, j); out.append((m.group(2), a, k, 'metode')); j = k + 1; continue
        if m.group(3).startswith(':'):
            a = j + m.end(); k = ujung_nilai(t, a); out.append((m.group(2), a, k, 'nilai')); j = k + 1; continue
        a = j + m.start(2); out.append((m.group(2), a, a + len(m.group(2)), 'nilai')); j = a + len(m.group(2))
    return out


def fungsi_ekspor(nama, semua):
    """(berkas, teks, awal badan, akhir badan) `export function nama(…) { … }`."""
    for f, t in semua:
        m = re.search(r'export\s+function\s+' + re.escape(nama) + r'\s*\(', t)
        if not m: continue
        b0 = t.index('{', tutup(t, m.end() - 1)); return f, t, b0, tutup(t, b0)
    return None


def objek_kembali(nama, semua, kunci=None):
    """Objek yang DIKEMBALIKAN `export function nama` (return { … } / return IDENT;). kunci='aksi' → isi properti aksi objek itu."""
    x = fungsi_ekspor(nama, semua)
    if not x: return None
    f, t, b0, b1 = x; d = 0; j = b0
    while j < b1:
        c = t[j]
        if c in '{[(': d += 1
        elif c in '}])': d -= 1
        elif d == 1 and t.startswith('return', j) and not re.match(r'[\w$]', t[j - 1]):
            r = re.match(r'return\s+\{', t[j:]); o = None
            if r: o = j + r.end() - 1
            else:
                r = re.match(r'return\s+(' + NAMA + r')\s*;', t[j:])
                if r:
                    c2 = re.search(r'(?:const|let|var)\s+' + re.escape(r.group(1)) + r'\s*=\s*\{', t[b0:j])
                    if c2: o = b0 + c2.end() - 1
            if o is None: return None
            if not kunci: return f, t, o
            for n, a, k, _ in entri_objek(t, o):
                if n != kunci: continue
                v = t[a:k].strip()
                if v.startswith('{'): return f, t, a + t[a:k].index('{')
                c3 = re.search(r'(?:const|let|var)\s+' + re.escape(v) + r'\s*=\s*\{', t[b0:j])
                if c3: return f, t, b0 + c3.end() - 1
            return None
        j += 1
    return None


def entri_argumen(f, t, a, semua):
    """Satu argumen Object.assign → [(berkas, teks, nama, awal, akhir, jenis)]."""
    if t[a] == '{': return [(f, t, n, x, y, j) for n, x, y, j in entri_objek(t, a)]
    m = re.match(r'(' + NAMA + r')\.aksi\b', t[a:])
    if m:
        c = re.search(r'(?:const|let|var)\s+' + re.escape(m.group(1)) + r'\s*=\s*(' + NAMA + r')\s*\(', t)
        o = objek_kembali(c.group(1), semua, 'aksi') if c else None
        return [(o[0], o[1], n, x, y, j) for n, x, y, j in entri_objek(o[1], o[2])] if o else []
    m = re.match(r'(' + NAMA + r'(?:\.' + NAMA + r')*)\s*\(', t[a:])
    if m:
        o = objek_kembali(m.group(1).split('.')[-1], semua)
        return [(o[0], o[1], n, x, y, j) for n, x, y, j in entri_objek(o[1], o[2])] if o else []
    return []


def penangan(f, t, peta, semua, mentah=None):
    """Semua entri peta `peta` di berkas f: objek awal, Object.assign(peta, …), peta.nama = …, dan peta[n] = … di dalam
    `['a', 'b'].forEach((n) => …)` (nama dibaca dari teks mentah; tak terbaca → nama '[n]', tetap diperiksa)."""
    out = []
    m = re.search(r'(?:const|let|var)\s+' + re.escape(peta) + r'\s*=\s*', t)
    if m:
        j = m.end()
        if t.startswith('Object.assign', j): out += [e for a in argumen(t, t.index('(', j)) for e in entri_argumen(f, t, a, semua)]
        elif t[j] == '{': out += entri_argumen(f, t, j, semua)
    for g in re.finditer(r'Object\.assign\(\s*' + re.escape(peta) + r'\s*,', t):
        out += [e for a in argumen(t, t.index('(', g.start()))[1:] for e in entri_argumen(f, t, a, semua)]
    for g in re.finditer(r'(?<![\w$.])' + re.escape(peta) + r'\.(' + NAMA + r')\s*=(?!=)', t):
        a = g.end(); out.append((f, t, g.group(1), a, ujung_nilai(t, a, ';\n'), 'nilai'))
    for g in re.finditer(r'(?<![\w$.])' + re.escape(peta) + r'\[\s*(' + NAMA + r')\s*\]\s*=(?!=)', t):
        a = g.end(); k = ujung_nilai(t, a, ';\n'); nama = ['[' + g.group(1) + ']']
        d = None
        for d in re.finditer(r'\[([^\[\]]*)\]\.forEach\(\s*\(?\s*' + re.escape(g.group(1)) + r'\s*\)?\s*=>', t[:g.start()]): pass
        if d and mentah:
            n2 = re.findall(r"['\"](" + NAMA + r")['\"]", mentah[d.start(1):d.end(1)])
            if n2: nama = n2
        out += [(f, t, n, a, k, 'nilai') for n in nama]
    return out


def definisi_lokal(t):
    """{nama: [(awal badan, akhir badan)]} fungsi bernama di berkas: function nama(…) { … } dan const nama = (…) => … / function."""
    out = {}
    for m in re.finditer(r'(?<![\w$.])function\s+(' + NAMA + r')\s*\(', t):
        b0 = t.find('{', tutup(t, m.end() - 1))
        if b0 >= 0: out.setdefault(m.group(1), []).append((b0, tutup(t, b0)))
    for m in re.finditer(r'(?:const|let|var)\s+(' + NAMA + r')\s*=\s*(?:async\s*)?(?:\([^()]*(?:\([^()]*\)[^()]*)*\)|' + NAMA + r')\s*=>\s*', t):
        a = m.end(); out.setdefault(m.group(1), []).append((a, tutup(t, a) if t[a] == '{' else ujung_nilai(t, a, ';\n')))
    for m in re.finditer(r'(?:const|let|var)\s+(' + NAMA + r')\s*=\s*(?:async\s+)?function\b[^(]*\(', t):
        b0 = t.find('{', tutup(t, m.end() - 1))
        if b0 >= 0: out.setdefault(m.group(1), []).append((b0, tutup(t, b0)))
    return out


def penulis_lokal(f, t, dasar, D):
    """Fungsi lokal yang memanggil penulis (dihitung sampai tetap) + penulis dasar. Penulis lepas-tembak bernama tidak dihitung."""
    hasil = set(dasar); lepas = {n for g, n in PENULIS_LEPAS if g == f}
    while True:
        baru = {n for n, rr in D.items() if n not in hasil and n not in lepas and any(panggilan(t, a, b, hasil) for a, b in rr)}
        if not baru: return hasil
        hasil |= baru


def bentuk(t, a, b):
    """Nilai penangan t[a:b] → (async, badan_awal, badan_akhir, ekspresi) atau None bila bukan fungsi."""
    j = a
    while j < b and t[j] in ' \t\r\n': j += 1
    asy = False
    m = re.match(r'async\b\s*', t[j:b])
    if m: asy = True; j += m.end()
    if t.startswith('function', j):
        b0 = t.find('{', tutup(t, t.index('(', j))); return asy, b0, tutup(t, b0), False
    if t[j] == '(' or re.match(NAMA + r'\s*=>', t[j:b]):
        k = tutup(t, j) + 1 if t[j] == '(' else j + re.match(NAMA, t[j:]).end()
        m = re.match(r'\s*=>\s*', t[k:b])
        if not m: return None
        k += m.end()
        if t[k] == '{': return asy, k, tutup(t, k), False
        return asy, k, b, True
    return None


def awal_pernyataan(t, p, batas):
    """Mundur dari t[p] sampai awal pernyataan (; atau pembuka yang tak berpasangan) → teks pernyataan sebelum p."""
    d = 0; j = p - 1
    while j > batas:
        c = t[j]
        if c in ')]}': d += 1
        elif c in '([{':
            if d == 0: break
            d -= 1
        elif c == ';' and d == 0: break
        j -= 1
    return t[j + 1:p]


def langgar(t, a, b, penulis):
    """Panggilan penulis di nilai penangan t[a:b] yang janjinya terbuang → [(posisi, nama penulis)]. [] = patuh / tidak menulis."""
    B = bentuk(t, a, b)
    if B is None: return []
    asy, b0, b1, ekspresi = B
    out = []
    if ekspresi: return []   # panah ekspresi `() => tulis(…)` / `() => (yakin ? tulis(…) : set(…))`: nilainya dikembalikan ke delegasi
    for p, n in panggilan(t, b0, b1 + 1, penulis):
        sebelum = t[max(b0, p - 12):p].rstrip()
        if re.search(r'(?<![\w$])return$', sebelum) or (asy and re.search(r'(?<![\w$])await$', sebelum)) or sebelum.endswith('=>'): continue
        if re.match(r'\s*return\b', awal_pernyataan(t, p, b0)): continue
        out.append((p, n))
    return out


def menulis(t, a, b, penulis):
    B = bentuk(t, a, b)
    if B is None: return False
    return bool(panggilan(t, B[1], B[2] + 1, penulis))


def nilai_fungsi(t, a, b, D):
    """Nilai berupa NAMA fungsi lokal (`simpan: simpan`, singkatan) → rentang definisinya; selain itu rentang aslinya."""
    v = t[a:b].strip()
    if re.fullmatch(NAMA, v) and v in D:
        x, y = D[v][0]; return x - 1 if t[x] == '{' else x, y   # badan saja → bentuk() melihat '{' / ekspresi
    return a, b


def sensus(B):
    """B = [(berkas, teks mentah)] → daftar temuan."""
    bersih = [(f, buang_komentar_teks(x)) for f, x in B]; MENTAH = dict(B)
    temuan = []; DEF = {}; PEN = {}
    def def_(g, u):
        if g not in DEF: DEF[g] = definisi_lokal(u)
        return DEF[g]
    def pen_(g, u):
        if g not in PEN: PEN[g] = penulis_lokal(g, u, PENULIS, def_(g, u))
        return PEN[g]
    for f, t in bersih:
        for peta in sorted(set(re.findall(r'delegasi\(\s*\w+\s*,\s*(' + NAMA + r')\s*\)', t))):
            E = [(g, u, n, a, b) + nilai_fungsi(u, a, b, def_(g, u)) for g, u, n, a, b, _ in penangan(f, t, peta, bersih, MENTAH[f])]
            # penangan peta yang menulis (dipanggil lewat PETA.nama(…)) & pembungkus `const asal = PETA.nama;` — sampai tetap
            tulis_p = set()
            while True:
                P0 = {peta + '.' + k for k in tulis_p}
                tambah = {n for g, u, n, a, b, x, y in E if n not in tulis_p and menulis(u, x, y, pen_(g, u) | P0)}
                if not tambah: break
                tulis_p |= tambah
            asal = {m.group(1) for m in re.finditer(r'(?:const|let|var)\s+(' + NAMA + r')\s*=\s*' + re.escape(peta) + r'\.(' + NAMA + r')\s*;', t) if m.group(2) in tulis_p}
            P0 = {peta + '.' + k for k in tulis_p}
            for g, u, n, a, b, x, y in E:
                if (g, n) in PENGECUALIAN: continue
                P = pen_(g, u) | P0 | (asal if g == f else set())
                for p, w in langgar(u, x, y, P):
                    temuan.append('%s:%d → penangan "%s" memanggil %s(…) tanpa return/await — janjinya terbuang, ketukan ganda tidak tertahan' % (g, baris(u, p), n, w))
    temuan += pasangan_enter(B)
    return sorted(set(temuan))


def _komentar_kosong(t):
    """Komentar dikosongkan, teks & templat DIBIARKAN (atribut data-* ada di dalam templat)."""
    n = len(t); out = []; i = 0
    def lompat_teks(i, q):
        j = i + 1
        while j < n and t[j] != q and t[j] != '\n': j += 2 if t[j] == '\\' else 1
        return min(j + 1, n)
    mode = ['kode']; dalam = [0]
    while i < n:
        c = t[i]
        if mode[-1] == 'templat':
            if c == '\\': out.append(t[i:i + 2]); i += 2; continue
            if c == '`': out.append(c); mode.pop(); i += 1; continue
            if t.startswith('${', i): out.append('${'); mode.append('kode'); dalam.append(0); i += 2; continue
            out.append(c); i += 1; continue
        if t.startswith('//', i): j = t.find('\n', i); j = n if j < 0 else j; out.append(' ' * (j - i)); i = j; continue
        if t.startswith('/*', i): j = t.find('*/', i + 2); j = n if j < 0 else j + 2; out.append(re.sub(r'[^\n]', ' ', t[i:j])); i = j; continue
        if c in '\'"': j = lompat_teks(i, c); out.append(t[i:j]); i = j; continue
        if c == '`': out.append(c); mode.append('templat'); i += 1; continue
        if c == '{' and len(mode) > 1: dalam[-1] += 1
        if c == '}' and len(mode) > 1:
            if dalam[-1] == 0: out.append(c); mode.pop(); dalam.pop(); i += 1; continue
            dalam[-1] -= 1
        out.append(c); i += 1
    return ''.join(out)


def tag_di(t, i):
    """Tag HTML (di dalam templat) yang memuat posisi i → teks tag."""
    a = t.rfind('<', 0, i)
    while a >= 0 and not re.match(r'<[A-Za-z]', t[a:a + 2]): a = t.rfind('<', 0, a)
    j = i; d = 0
    while j < len(t):
        if t.startswith('${', j): d += 1; j += 2; continue
        if t[j] == '}' and d: d -= 1
        elif t[j] == '>' and d == 0: break
        j += 1
    return t[a:j + 1] if a >= 0 else ''


def data_tag(tag):
    """Atribut data-* sebuah tag (tanpa aksi/enter/ketik) → {nama: nilai mentah}."""
    out = {}
    for m in re.finditer(r'\sdata-([\w-]+)=', tag):
        if m.group(1) in RUTE: continue
        j = m.end(); q = tag[j] if j < len(tag) else ''
        if q in '"\'':
            k = j + 1; d = 0
            while k < len(tag):
                if tag.startswith('${', k): d += 1; k += 2; continue
                if tag[k] == '}' and d: d -= 1
                elif tag[k] == q and d == 0: break
                k += 1
            out[m.group(1)] = tag[j + 1:k]
        else:
            out[m.group(1)] = re.match(r'[^\s>]*', tag[j:]).group(0)
    return out


def pasangan_enter(B):
    temuan = []; T = [(f, _komentar_kosong(x)) for f, x in B]
    tombol = {}
    for f, t in T:
        for m in re.finditer(r'data-aksi="(' + NAMA + r')"', t):
            tombol.setdefault(m.group(1), []).append((f, baris(t, m.start()), data_tag(tag_di(t, m.start()))))
    for f, t in T:
        for m in re.finditer(r'data-enter="(' + NAMA + r')"', t):
            x = m.group(1)
            if (f, x) in PENGECUALIAN: continue
            dk = data_tag(tag_di(t, m.start()))
            for g, b, dt in tombol.get(x, []):
                if dt != dk:
                    temuan.append('%s:%d → kotak isian data-enter="%s" membawa data-* %s, tombolnya (%s:%d) %s — kunci Enter ≠ kunci ketuk, Enter lalu ketuk mencatat dua kali'
                                  % (f, baris(t, m.start()), x, sorted(dk.items()), g, b, sorted(dt.items())))
    return temuan


def berkas():
    return [(os.path.relpath(p, AKAR), open(p, encoding='utf-8').read()) for p in sorted(glob.glob(os.path.join(AKAR, 'baru', 'js', '**', '*.js'), recursive=True))]


def ganti(B, f, lama, baru):
    out = []
    for g, t in B:
        if g == f:
            assert t.count(lama) == 1, 'kontrol basi: %s · %s (%d×)' % (f, lama[:80], t.count(lama))
            t = t.replace(lama, baru, 1)
        out.append((g, t))
    return out


JUAL = 'baru/js/layar/jual.js'
KONTROL = [
    ("'return' di kcBatalSimpan dicabut", JUAL, 'kcBatalSimpan: () => { const b = S().kcBatal; if (!b) return; return tulisUmum(', 'kcBatalSimpan: () => { const b = S().kcBatal; if (!b) return; tulisUmum(', 'kcBatalSimpan'),
    ('catatRetur memanggil tulisDokumen tanpa await', JUAL, "        const h = await tulisDokumen(r.dokumen);\n        if (h && h.gagal) return set({ kabar: 'DITOLAK, retur tidak tersimpan: '",
     "        const h = tulisDokumen(r.dokumen);\n        if (h && h.gagal) return set({ kabar: 'DITOLAK, retur tidak tersimpan: '", 'catatRetur"'),
    ("sisipan 'aksi.x = () => { tulisUmum(r); }'", JUAL, '  delegasi(akar, aksi);\n', '  aksi.x = () => { tulisUmum(r); };\n  delegasi(akar, aksi);\n', '"x"'),
    ('pembungkus catatRetur tanpa return', JUAL, '  delegasi(akar, aksi);\n', '  { const asal = aksi.catatRetur; aksi.catatRetur = (a, el, ev) => { asal(a, el, ev); }; }\n  delegasi(akar, aksi);\n', 'memanggil asal('),
    ('data-kolom hanya di kotak isian psFDp', 'baru/js/layar/pesanan-panel.js', 'data-ketik="psDpKetik" data-enter="psDpSimpan"', 'data-ketik="psDpKetik" data-enter="psDpSimpan" data-kolom="dp"', 'psDpSimpan'),
    ("'return' di psDpSimpan dicabut", 'baru/js/layar/pesanan-panel.js', "if (!s.psBuka || tahan()) return; return tulis(PO.poSusunUangMuka(", "if (!s.psBuka || tahan()) return; tulis(PO.poSusunUangMuka(", 'psDpSimpan'),
    ("'return' di ajSetorSimpan dicabut", 'baru/js/layar/antar-panel.js', 'if (!X) return; return tulis(AJ.ajSusunSetor(', 'if (!X) return; tulis(AJ.ajSusunSetor(', 'ajSetorSimpan'),
    ("'return' di abCatSimpan dicabut", 'baru/js/layar/laporan.js', 'if (a) return tulis(KB.susunCatatanPos(a.bulan, a.pos, a.sebab', 'if (a) tulis(KB.susunCatatanPos(a.bulan, a.pos, a.sebab', 'abCatSimpan'),
]


if __name__ == '__main__':
    B = berkas()
    if '--kontrol' in sys.argv:
        kode = 0; dasar = set(sensus(B))
        for nama, f, lama, baru, tanda in KONTROL:
            g = [x for x in sensus(ganti(B, f, lama, baru)) if x not in dasar and tanda in x]
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    g = sensus(B)
    print('PERIKSA KETUKAN GANDA /baru/: %d berkas · %d temuan' % (len(B), len(g)))
    for x in g: print('   ✗ ' + x)
    sys.exit(1 if g else 0)
