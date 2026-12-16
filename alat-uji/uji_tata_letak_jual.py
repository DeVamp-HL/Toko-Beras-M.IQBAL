#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_tata_letak_jual.py — PUTARAN 34 (owner 29 Sep 2026: rapi-rapi TATA LETAK, kelompok 1 = Jual). Statis + jsc, tanpa peramban.
  · TIRAI: tidak ada aturan `.lembar` polos yang memberi LEBAR — tirai (.lembar.tirai) dulu mewarisi width 440px / 46vw dari aturan lembar Mac & tablet
    dan hanya menutup sebagian kiri layar. Tirai = inset 0.
  · KABAR: di tablet & Mac kabar hanya di kolom rak (keranjang & Hari ini tidak meloncat tiap ada kabar); baris kosong tanpa celah ganda (row-gap 0).
  · RAK: banyak kolom kartu menurut lebar RAK (auto-fill) mulai tablet; deret tab & saringan jenis dibungkus di Mac (dulu terpotong tanpa batang gulir).
  · LEMBAR: Jual duduk tepat di atas kolom keranjang (tablet, 1100–1279) / kolom Hari ini (Mac ≥1280), tinggi mengikuti isi.
  · PANGGUNG: adegan disejajarkan ke kolom keranjang di tablet & Mac (adegan.js sejajarkan), HP tetap di tengah.
  · PITA STATUS (jsc): pita Jual di mode Firestore hanya untuk TANPA INTERNET / koleksi ditolak; normal, memuat, menunggu server, cadangan → tidak ada.

    python3 alat-uji/uji_tata_letak_jual.py            → N lulus · 0 gagal
    python3 alat-uji/uji_tata_letak_jual.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, re, sys, json, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
JSC = '/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc'
CSS = ['identitas', 'kerangka', 'jual', 'ringkasan', 'stok', 'pelanggan', 'menu', 'harga', 'uang', 'laporan', 'adegan', 'kinerja', 'gerak', 'gerbang']
BERKAS = ['baru/css/%s.css' % n for n in CSS] + ['baru/js/app.js', 'baru/js/layar/jual.js', 'baru/js/layar/adegan.js', 'baru/js/layar/jenis-beras-logika.js']   # B1 (8 Des): penyaring penolakan jenis beras


def baca(ganti=None):
    t = {b: open(os.path.join(AKAR, b), encoding='utf-8').read() for b in BERKAS}
    for b, pasangan in (ganti or {}).items():
        for lama, baru in pasangan:
            assert t[b].count(lama) == 1, 'kontrol basi: ' + b + ' · ' + lama[:80] + ' (' + str(t[b].count(lama)) + '×)'
            t[b] = t[b].replace(lama, baru, 1)
    return t


def aturan(css):
    """[(media, selektor, isi)] — media = teks @media pembungkus ('' kalau tidak ada). Komentar dibuang; cukup untuk berkas CSS proyek ini."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S); out = []; i = 0; media = []
    while i < len(css):
        j = css.find('{', i); k = css.find('}', i)
        if k != -1 and (j == -1 or k < j):
            if media: media.pop()
            i = k + 1; continue
        if j == -1: break
        kepala = css[i:j].strip()
        if kepala.startswith('@media') or kepala.startswith('@supports'):
            media.append(kepala); i = j + 1; continue
        if kepala.startswith('@keyframes'):
            d, p = 0, j   # lompati seluruh blok keyframes
            while p < len(css):
                if css[p] == '{': d += 1
                elif css[p] == '}':
                    d -= 1
                    if d == 0: break
                p += 1
            i = p + 1; continue
        k = css.find('}', j); out.append((' '.join(media), kepala, css[j + 1:k])); i = k + 1
    return out


def fungsi(teks, nama):
    m = re.search(r'\nfunction ' + nama + r'\(\) \{\n.*?\n\}\n', teks, re.S)
    return m.group(0) if m else ''


PITA_UJI = r"""
var __s = {};
function sumberData() { return { jenis: __s.jenis }; }
var statusFb = {};
%s
%s
%s
var hasil = {};
function coba(nama, jenis, fb) { __s.jenis = jenis; statusFb = fb; hasil[nama] = statusAwas(); hasil[nama + 'Teks'] = statusTeks(); }
coba('normal', 'firestore', { masuk: true, koleksiSiap: 56, koleksiTotal: 56, menunggu: 0, offline: false });
coba('memuat', 'firestore', { masuk: true, koleksiSiap: 12, koleksiTotal: 56, menunggu: 0, offline: false });
coba('menunggu', 'firestore', { masuk: true, koleksiSiap: 56, koleksiTotal: 56, menunggu: 2, offline: false });
coba('belumMasuk', 'firestore', { masuk: false, koleksiSiap: 0, koleksiTotal: 0, menunggu: 0, offline: true });
coba('cadangan', 'cadangan', { masuk: false, offline: true });
coba('offline', 'firestore', { masuk: true, koleksiSiap: 56, koleksiTotal: 56, menunggu: 1, offline: true });
coba('ditolak', 'firestore', { masuk: true, koleksiSiap: 55, koleksiTotal: 56, menunggu: 0, offline: false, ditolak: ['rahasia'] });
coba('galat', 'firestore', { masuk: true, koleksiSiap: 56, koleksiTotal: 56, menunggu: 0, offline: false, galat: 'permission-denied' });
coba('jenisBeras', 'firestore', { masuk: true, koleksiSiap: 56, koleksiTotal: 56, menunggu: 0, offline: false, ditolak: ['pengaturan/jenisBeras'], galat: 'pengaturan/jenisBeras: permission-denied' });
coba('jenisBerasLain', 'firestore', { masuk: true, koleksiSiap: 56, koleksiTotal: 56, menunggu: 0, offline: false, ditolak: ['pengaturan/jenisBeras', 'pengingat'], galat: 'pengingat: permission-denied' });
print(JSON.stringify(hasil));
"""


def jsc(kode):
    fd, p = tempfile.mkstemp(suffix='.js'); os.write(fd, kode.encode('utf-8')); os.close(fd)
    try:
        r = subprocess.run([JSC, p], capture_output=True, text=True, timeout=30)
        return r.stdout.strip(), r.stderr.strip()
    finally: os.unlink(p)


def periksa(t):
    c = []   # (nama, lulus, keterangan)
    A = {n: aturan(t['baru/css/%s.css' % n]) for n in CSS}
    polos = re.compile(r'(^|[\s,>+~])\.lembar(?![\w:.\[-])')
    lebar = [(n, m, s) for n in CSS for m, s, isi in A[n] if any(polos.search(x.strip()) for x in s.split(',')) and re.search(r'(^|[;\s])width\s*:', isi)]
    c.append(('tirai: tidak ada aturan .lembar polos yang memberi lebar (tirai mewarisinya)', not lebar, lebar))
    tirai = [isi for n in CSS for m, s, isi in A[n] if s.strip() == '.lembar.tirai']
    c.append(('tirai: .lembar.tirai menutup seluruh layar (inset 0)', any(re.search(r'inset\s*:\s*0\s*;', x) for x in tirai), tirai))

    # 15 Des 2026: keranjang = kolom flex bergulir (identitas.css + kerangka.css overflow-y auto); baris tanpa flex-shrink 0 menyusut sampai min-height 46px
    # dan rincian panjang (karung bekas gratis, kantong & bonus) menimpa baris berikutnya di tablet
    susut = [isi for m, s, isi in A['jual'] if not m and s.strip() == '.keranjang .b' and re.search(r'flex-shrink\s*:\s*0\s*;', isi)]
    c.append(('keranjang: baris tidak menyusut di bawah isinya (flex-shrink 0) — rincian panjang tidak menimpa baris berikutnya', bool(susut), susut))
    turun = [isi for m, s, isi in A['jual'] if not m and s.strip() == '.keranjang .b .bendera .pil' and re.search(r'white-space\s*:\s*normal', isi)]
    c.append(('keranjang: pil di baris boleh turun baris (tidak terpotong di kolom tablet yang sempit)', bool(turun), turun))

    K = A['kerangka']
    dasar = [isi for m, s, isi in K if not m and s.strip() == 'main.layar-jual']
    c.append(('kabar: dasar main.layar-jual row-gap 0 (baris pita/kabar kosong tanpa celah ganda)', any(re.search(r'row-gap\s*:\s*0\s*;', x) and not re.search(r'(^|[;\s])gap\s*:', x) for x in dasar), dasar))
    margin = [s for m, s, isi in K if not m and 'margin-bottom: 12px' in isi and '.kabar-kotak' in s and '.kepala-jual' in s]
    c.append(('kabar: kepala, pita & kabar berjarak lewat margin', bool(margin), margin))
    area = [(m, re.search(r'grid-template-areas\s*:\s*([^;]+);', isi).group(1)) for m, s, isi in K if m and s.strip() == 'main.layar-jual' and 'grid-template-areas' in isi]
    c.append(('kabar: di tablet & Mac kabar hanya di kolom rak (≥720 px, tiap susunan)', len(area) >= 3 and all('"kabar keranjang' in a and '"kabar kabar' not in a for _, a in area), area))
    baris = [(m, re.search(r'grid-template-rows\s*:\s*([^;]+);', isi)) for m, s, isi in K if m and s.strip() == 'main.layar-jual' and 'grid-template-areas' in isi]
    c.append(('kabar: baris terakhir 1fr (keranjang yang tinggi tidak meregangkan baris kabar)', all(r and r.group(1).strip().endswith('1fr') for _, r in baris), [(m, r and r.group(1)) for m, r in baris]))

    J = A['jual']
    fill = [(m, isi) for m, s, isi in J if 'min-width: 720px' in m and s.strip() == 'main.layar-jual .rak-chip' and 'auto-fill' in isi]
    c.append(('rak: kolom kartu menurut lebar rak (auto-fill) mulai tablet', bool(fill), fill))
    bungkus = [isi for m, s, isi in J if 'min-width: 1100px' in m and s.strip() == 'main.layar-jual > .jual-rak > .jalur' and 'flex-wrap: wrap' in isi]
    c.append(('rak: deret tab & saringan jenis dibungkus di Mac', bool(bungkus), bungkus))
    pudar = [isi for m, s, isi in J if 'max-width: 1099px' in m and '.jual-rak > .jalur' in s and 'mask-image' in isi]
    c.append(('rak: ujung deret tab memudar di HP & tablet', bool(pudar), pudar))

    lembar = [(m, isi) for m, s, isi in K if m and s.strip() == 'main.layar-jual .lembar:not(.tirai)']
    tab = [isi for m, isi in lembar if m.strip() == '@media (min-width: 720px)']
    mac = [isi for m, isi in lembar if m.strip() == '@media (min-width: 1100px)']
    c.append(('lembar: tablet tepat di atas kolom keranjang, tinggi mengikuti isi', any('width: var(--lebar-keranjang)' in x and 'bottom: auto' in x for x in tab), tab))
    c.append(('lembar: Mac tepat di atas kolom Hari ini, tinggi mengikuti isi', any('width: var(--lebar-samping);' in x and 'bottom: auto' in x and '1720px' in x and '100vw' not in x for x in mac), mac))
    samping = re.search(r'--lebar-samping:\s*clamp\((\d+)px', t['baru/css/kerangka.css'])
    c.append(('lembar: kolom Hari ini paling sempit 360 px (lembar selebar kolom, tidak menjulur ke keranjang)', bool(samping) and int(samping.group(1)) >= 360, samping and samping.group(0)))
    tubuh = [isi for m, s, isi in K if not m and s.strip() == 'body' and 'min-height: 100%' in isi]
    c.append(('sticky: body bukan wadah gulir (overflow-x clip + overflow-y visible sesudah pasangan lama)', any(re.search(r'overflow-x:\s*clip;\s*overflow-y:\s*visible;', x) for x in tubuh), tubuh))

    ad = t['baru/js/layar/adegan.js']
    c.append(('panggung: mainkan() menyejajarkan panggung ke kolom keranjang (dan mengukur ulang sesudah digambar)', 'sejajarkan(p); requestAnimationFrame(() => sejajarkan(p));' in ad and "innerWidth >= 720" in ad, ''))
    c.append(('panggung: lembar terbuka di atas kolom keranjang → panggung pindah ke kolom rak', "m.querySelector('.lembar:not(.tirai)')" in ad and 'q.left < r.right && q.right > r.left' in ad and "':scope > .jual-rak'" in ad, ''))
    sej = [isi for n in ['adegan'] for m, s, isi in A[n] if 'min-width: 720px' in m and s.strip() == '.panggung.sejajar']
    c.append(('panggung: .panggung.sejajar hanya ≥720 px (HP tetap di tengah)', any('var(--p-kiri)' in x and 'var(--p-lebar)' in x for x in sej), sej))

    # tinjauan gabungan 29 Sep: keranjang yang menempel wajib dibatasi setinggi layar, daftar barangnya bergulir di dalam (BAYAR tidak tertahan di luar layar)
    kt = [isi for m, s, isi in K if m.strip() == '@media (min-width: 720px)' and s.strip() == '.jual-keranjang']
    c.append(('keranjang: tablet — menempel tapi setinggi layar paling banyak (bukan max-height none)', any('position: sticky' in x and re.search(r'max-height:\s*calc\(100d?vh', x) and 'max-height: none' not in x and 'border-box' in x for x in kt), kt))
    km = [isi for m, s, isi in K if m.strip() == '@media (min-width: 1100px)' and s.strip() == '.jual-keranjang']
    c.append(('keranjang: Mac — setinggi layar paling banyak', any(re.search(r'max-height:\s*calc\(100d?vh', x) for x in km), km))
    dg = [isi for m, s, isi in K if m.strip() == '@media (min-width: 720px)' and s.strip() == '.jual-keranjang .isi-keranjang > .keranjang']
    c.append(('keranjang: daftar barang yang bergulir di dalam, total & BAYAR tetap terlihat', any('overflow-y: auto' in x and 'flex: 1 1 auto' in x for x in dg), dg))
    J2 = t['baru/js/layar/jual.js']
    c.append(('keranjang: baris baru digulirkan ke pandangan di daftar yang bergulir sendiri', 'daftarBrg.scrollTop = daftarBrg.scrollHeight' in J2 and 's.keranjang.length > _nBarisKeranjang' in J2, ''))
    c.append(('keranjang: daftar punya identitas per struk (pindah struk = mulai dari atas)', 'class="keranjang" data-k="keranjang-${s.aktifId}"' in J2, ''))
    c.append(('keranjang: daftar paling pendek satu baris utuh (bukan lubang kunci)', any(re.search(r'min-height:\s*1[01]\dpx', x) for x in dg), dg))
    pendek = [isi for m, s, isi in K if 'max-height: 560px' in m and '.jual-keranjang .isi-keranjang > .keranjang' in s]
    c.append(('keranjang: layar pendek — daftar tanpa penggulir sendiri (satu penggulir)', any('overflow: visible' in x for x in pendek), pendek))
    c.append(('panggung: disejajarkan ulang tiap lembar berganti selagi adegan berjalan', 'export function sejajarkanLagi()' in ad and 'if (muncul) sejajarkanLagi();' in t['baru/js/layar/jual.js'], ''))
    tg = [isi for m, s, isi in A['jual'] if s.strip() == '.tetes-gerak']
    zt = [int(z) for x in tg for z in re.findall(r'z-index:\s*(\d+)', x)]
    zp = [int(z) for m, s, isi in A['adegan'] if s.strip() == '.panggung' for z in re.findall(r'z-index:\s*(\d+)', isi)]
    c.append(('tetes emas digambar di atas panggung (terbang dari kartu panggung)', bool(zt) and bool(zp) and zt[-1] > zp[-1], (zt, zp)))
    app, jual = t['baru/js/app.js'], t['baru/js/layar/jual.js']
    c.append(('Bayar: susulan tukar yang ditolak "melebihi" punya tombol "nilainya memang berubah" (KDM-1)', 'data-aksi="tkYakinLebih"' in jual and 'L.perluYakinLebih(s)' in jual, ''))
    # 1 Okt: takaran / MASUKKAN yang ditolak dulu cuma tergambar di kabar atas layar — di HP tertutup lembar jumlah, ketukannya terasa mati
    a, b = jual.find("if (s.lembar === 'jumlah' && s.pilih) {"), jual.find("if (s.lembar === 'nego')")
    LJ = jual[a:b] if 0 <= a < b else ''
    ip, ik, it = LJ.find('data-aksi="preset"'), LJ.find('data-k="kabar-jumlah"'), LJ.find("${tuts('masukkan'")
    c.append(('lembar jumlah: kalimat tolak takaran digambar DI DALAM lembar, di bawah tombol takaran', bool(LJ) and 0 <= ip < ik < it, (ip, ik, it)))
    # 1 Okt (sapuan sesudah #84): lembar lain yang tombolnya bisa menolak — kalimatnya tergambar DI DALAM lembar, SEBELUM tombol yang menolak
    def sebelum(k, tombol):
        i, j = jual.find("pitaTolak(s, '%s')" % k), jual.find(tombol)
        return 0 <= i < j and jual.count("pitaTolak(s, '%s')" % k) == 1
    PT = [('bayar', 'data-aksi="simpan" data-k="catat-nota">${tolak'), ('bayar-karcis', 'data-aksi="simpanRinci"'), ('kcbatal', 'data-aksi="kcBatalSimpan"'), ('aturStruk', 'data-aksi="simpanAturStruk"'),
          ('aturWadah', 'data-aksi="simpanAturWadah"'), ('pengganti', 'data-aksi="tkSudahPilih"'), ('cekWadah', 'data-aksi="cwCatat"')]
    c.append(('lembar lain: kalimat tolak di dalam lembar, sebelum tombolnya (bayar, simpan rincian, batal karcis, atur struk, harga wadah, pengganti, cek wadah)', all(sebelum(k, b) for k, b in PT), [k for k, b in PT if not sebelum(k, b)]))
    c.append(('lembar karcis & struk: kalimat tolak tergambar (karcis: sesudah kepala bila formulir batal tertutup; struk: di bawah tombol WA/Cetak)', "${s.kcBatal ? '' : pitaTolak(s, 'karcis')}" in jual and jual.find('data-aksi="cetakStruk">Cetak</div></div>') < jual.find("pitaTolak(s, 'struk')"), ''))
    c.append(('lembar bayar: "JUAL DULU, TANDAI" bisa dijangkau dari dalam lembar; pita tembus atas layar disembunyikan selama lembar bayar terbuka', 'data-aksi="simpanTembus" data-k="tembus-bayar"' in jual and "s.keranjang.length && s.lembar !== 'bayar' ? h`<div class=\"pita-info emas\" data-k=\"pita-tembus\"" in jual, ''))
    c.append(('pembuka lembar mengosongkan kalimat lama (bayar, struk, atur struk, harga wadah) — kalimat basi tidak ikut tergambar di lembar baru', all(x in jual for x in ["lembar: 'bayar', ketik: '', kabar: ''", "strukSertakan: null, kabar: '' })", "set({ lembar: 'aturStruk', aturStruk: a, kabar: '' }); }", "aturWadah: isi, kabar: '' });"]), ''))
    c.append(("struk WA: window.open tanpa 'noopener' (dengan itu hasilnya SELALU null → tiap kirim tercatat \"ditahan peramban\" padahal terbuka); opener diputus sesudahnya", "window.open(ST.tautanWa(teks), '_blank');" in jual and "'_blank', 'noopener')" not in jual and 'w.opener = null' in jual, ''))
    c.append(('lembar jumlah: kalimat panel isi ulang (kabarW) tidak digambar dua kali', re.search(r's\.kabar && s\.kabarAwas && !\(s\.kabarW && s\.kabarW\.teks === s\.kabar\)', LJ) is not None, ''))
    c.append(('pita: app.js memberi statusAwas ke Jual', re.search(r'pasangLayarJual\(akar, \{[^\n]*\bstatusAwas\b', app) is not None, ''))
    c.append(('pita: Jual mode Firestore memakai statusAwas (bukan pita tetap)', 'opsi.statusAwas' in jual and 'Nota dicatat ke data toko yang sama dengan sistem lama' not in jual, ''))
    ft, fa = fungsi(app, 'statusTeks'), fungsi(app, 'statusAwas')
    if not (ft and fa): c.append(('pita: fungsi statusTeks & statusAwas terbaca dari app.js', False, (bool(ft), bool(fa)))); return c
    # B1 (owner 8 Des 2026): penyaring penolakan jenis beras (jenis-beras-logika) dijalankan APA ADANYA bersama statusTeks / statusAwas
    jbt = t['baru/js/layar/jenis-beras-logika.js']; jb = [re.search(r'^export const ' + n + r' = .*;$', jbt, re.M) for n in ('JB_PENDENGAR', 'jbDitolakLain', 'jbGalatLain')]
    if not all(jb): c.append(('pita: penyaring penolakan jenis beras terbaca dari jenis-beras-logika.js', False, [bool(x) for x in jb])); return c
    out, err = jsc(PITA_UJI % ('\n'.join(x.group(0)[len('export '):] for x in jb), ft, fa))
    try: H = json.loads(out)
    except Exception: c.append(('pita: jsc jalan', False, err[:300] or out[:300])); return c
    kosong = ['normal', 'memuat', 'menunggu', 'belumMasuk', 'cadangan']
    c.append(('pita: normal / memuat / menunggu server / belum masuk / cadangan → TIDAK ada pita', all(H[k] == '' for k in kosong), {k: H[k] for k in kosong}))
    c.append(('pita: TANPA INTERNET tetap tampil', 'TANPA INTERNET' in H['offline'], H['offline']))
    c.append(('pita: koleksi ditolak / galat tetap tampil (teks statusTeks)', 'ditolak server' in H['ditolak'] and 'ditolak' in H['galat'], [H['ditolak'], H['galat']]))
    c.append(('pita (B1 betulkan): penolakan jenis beras saja → TIDAK ada pita umum (rak Jual punya pitanya sendiri) dan teks kepala tidak menyebut "pengaturan/jenisBeras"',
              H['jenisBeras'] == '' and 'jenisBeras' not in H['jenisBerasTeks'] and H['jenisBerasTeks'].startswith('tersambung'), [H['jenisBeras'], H['jenisBerasTeks']]))
    c.append(('pita (B1 betulkan): penolakan lain di samping jenis beras tetap tampil, tanpa menyebut jenis beras', 'ditolak server: pengingat' in H['jenisBerasLain'] and 'jenisBeras' not in H['jenisBerasLain'], H['jenisBerasLain']))
    return c


KONTROL = [
    ('pil keranjang terpotong lagi', {'baru/css/jual.css': [('.keranjang .b .bendera .pil { white-space: normal;', '.keranjang .b .bendera .pil { white-space: nowrap;')]}),
    ('baris keranjang boleh menyusut lagi', {'baru/css/jual.css': [('.keranjang .b { flex-shrink: 0; }', '.keranjang .b { }')]}),
    ('KDM-1: tombol nilainya memang berubah dicabut lagi', {'baru/js/layar/jual.js': [('data-aksi="tkYakinLebih"', 'data-aksi="tkX"')]}),
    ('tirai mewarisi lebar lagi', {'baru/css/kerangka.css': [('  .lembar:not(.tirai) { position: fixed; right: 28px;', '  .lembar { position: fixed; right: 28px;')]}),
    ('tirai tidak lagi selayar', {'baru/css/kerangka.css': [('.lembar.tirai { position: fixed; inset: 0;', '.lembar.tirai { position: fixed;')]}),
    ('row-gap kembali (celah ganda)', {'baru/css/kerangka.css': [('display: grid; row-gap: 0; column-gap: 12px;', 'display: grid; gap: 12px;')]}),
    ('kabar merentang semua kolom di Mac', {'baru/css/kerangka.css': [('"kabar keranjang samping"', '"kabar kabar kabar"')]}),
    ('baris kabar ikut meregang', {'baru/css/kerangka.css': [('grid-template-rows: auto auto auto 1fr;\n    padding: 22px 28px 40px;', 'grid-template-rows: auto auto auto auto;\n    padding: 22px 28px 40px;')]}),
    ('kartu rak tetap 3 kolom', {'baru/css/jual.css': [('@media (min-width: 720px) { main.layar-jual .rak-chip { grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); } }\n', '')]}),
    ('tab Mac tidak dibungkus', {'baru/css/jual.css': [('@media (min-width: 1100px) { main.layar-jual > .jual-rak > .jalur { flex-wrap: wrap; overflow: visible; } }\n', '')]}),
    ('lembar Mac setinggi layar lagi', {'baru/css/kerangka.css': [('width: var(--lebar-samping); bottom: auto;', 'width: var(--lebar-samping);')]}),
    ('lembar Mac lebih lebar dari kolom Hari ini', {'baru/css/kerangka.css': [('width: var(--lebar-samping); bottom: auto;', 'width: max(360px, var(--lebar-samping)); bottom: auto;'), ('--lebar-samping: clamp(360px, 20vw, 380px);', '--lebar-samping: clamp(340px, 20vw, 380px);')]}),
    ('body wadah gulir lagi (sticky mati)', {'baru/css/kerangka.css': [('overflow-x: hidden; overflow-y: auto; overflow-x: clip; overflow-y: visible;', 'overflow-x: hidden; overflow-y: auto;')]}),
    ('panggung menutupi lembar terbuka', {'baru/js/layar/adegan.js': [("  const lb = m.querySelector('.lembar:not(.tirai)'); const q = lb ? lb.getBoundingClientRect() : null;\n", "  const q = null;\n")]}),
    ('panggung tidak disejajarkan', {'baru/js/layar/adegan.js': [('  sejajarkan(p); requestAnimationFrame(() => sejajarkan(p));', '')]}),
    ('keranjang tablet tanpa batas tinggi lagi', {'baru/css/kerangka.css': [('max-height: calc(100vh - 112px); max-height: calc(100dvh - 112px);', 'max-height: none;')]}),
    ('keranjang Mac tanpa batas tinggi', {'baru/css/kerangka.css': [('  .jual-keranjang { position: sticky; top: 22px; max-height: calc(100vh - 44px); max-height: calc(100dvh - 44px); }', '  .jual-keranjang { position: sticky; top: 22px; }')]}),
    ('daftar barang tidak bergulir sendiri', {'baru/css/kerangka.css': [('  .jual-keranjang .isi-keranjang > .keranjang { flex: 1 1 auto; min-height: 112px; overflow-y: auto; overscroll-behavior: contain; }', '')]}),
    ('baris baru tersembunyi di bawah daftar', {'baru/js/layar/jual.js': [('daftarBrg.scrollTop = daftarBrg.scrollHeight;', 'void 0;')]}),
    ('gulir daftar terbawa ke struk lain', {'baru/js/layar/jual.js': [('<div class="keranjang" data-k="keranjang-${s.aktifId}">', '<div class="keranjang">')]}),
    ('daftar lubang kunci 56 px', {'baru/css/kerangka.css': [('min-height: 112px; overflow-y: auto; overscroll-behavior: contain; }', 'min-height: 56px; overflow-y: auto; overscroll-behavior: contain; }')]}),
    ('gulir bersarang di layar pendek', {'baru/css/kerangka.css': [('@media (min-width: 720px) and (max-height: 560px) {', '@media (min-width: 720px) and (max-height: 1px) {')]}),
    ('panggung tidak disejajarkan ulang saat lembar berganti', {'baru/js/layar/jual.js': [('    if (muncul) sejajarkanLagi();', '')]}),
    ('tetes emas di bawah panggung lagi', {'baru/css/jual.css': [('.tetes-gerak { position: fixed; z-index: 71;', '.tetes-gerak { position: fixed; z-index: 60;')]}),
    ('kalimat tolak takaran hanya di kabar atas layar lagi', {'baru/js/layar/jual.js': [('        ${kabarDiLembar ? h`<div class="pita-info awas" data-k="kabar-jumlah">${kabarDiLembar}</div>` : \'\'}\n', '')]}),
    ('kalimat panel isi ulang tergambar dua kali', {'baru/js/layar/jual.js': [('s.kabar && s.kabarAwas && !(s.kabarW && s.kabarW.teks === s.kabar) && s.kabarSB !== s.kabar ? s.kabar', 's.kabar && s.kabarAwas && s.kabarSB !== s.kabar ? s.kabar')]}),
    ('kalimat tolak bayar hanya di kabar atas layar lagi', {'baru/js/layar/jual.js': [("        ${pitaTolak(s, 'bayar')}", '        ')]}),
    ('kalimat tolak batal karcis hilang dari formulir', {'baru/js/layar/jual.js': [("${pitaTolak(s, 'kcbatal')}<div class=\"tombol-baris\">", '<div class="tombol-baris">')]}),
    ('kalimat tolak karcis hilang', {'baru/js/layar/jual.js': [("        ${s.kcBatal ? '' : pitaTolak(s, 'karcis')}\n", '')]}),
    ('tombol jual dulu cuma di atas layar lagi', {'baru/js/layar/jual.js': [('data-aksi="simpanTembus" data-k="tembus-bayar"', 'data-aksi="tutup" data-k="tembus-bayar"')]}),
    ('pembuka bayar membawa kalimat basi', {'baru/js/layar/jual.js': [("lembar: 'bayar', ketik: '', kabar: ''", "lembar: 'bayar', ketik: ''")]}),
    ('WA dibuka dengan noopener lagi (selalu dianggap ditahan)', {'baru/js/layar/jual.js': [("window.open(ST.tautanWa(teks), '_blank');", "window.open(ST.tautanWa(teks), '_blank', 'noopener');")]}),
    ('B1: pita umum mengulang penolakan jenis beras', {'baru/js/app.js': [("  if (jbDitolakLain(statusFb.ditolak).length || jbGalatLain(statusFb.galat)) return statusTeks();", "  if ((statusFb.ditolak && statusFb.ditolak.length) || statusFb.galat) return statusTeks();")]}),
    ('B1: teks kepala menyebut pengaturan/jenisBeras', {'baru/js/app.js': [("  const tolakLain = jbDitolakLain(statusFb.ditolak); const galatLain = jbGalatLain(statusFb.galat);", "  const tolakLain = statusFb.ditolak || []; const galatLain = statusFb.galat;")]}),
    ('B1: penyaring jenis beras ikut membuang penolakan lain', {'baru/js/layar/jenis-beras-logika.js': [("(ditolak || []).filter((n) => n !== JB_PENDENGAR);", "(ditolak || []).filter((n) => false);")]}),
    ('pita status selalu tampil', {'baru/js/app.js': [("  return statusFb.offline ? 'TANPA INTERNET — angka dari simpanan perangkat, catatan mengantre' : '';", '  return statusTeks();')]}),
    ('pita tanpa internet hilang', {'baru/js/app.js': [("  return statusFb.offline ? 'TANPA INTERNET — angka dari simpanan perangkat, catatan mengantre' : '';", "  return '';")]}),
]


def main():
    if not os.path.exists(JSC): print('jsc tidak ada — uji dilewati' + (' (CI: GAGAL)' if os.environ.get('CI') else '')); return 2 if os.environ.get('CI') else 0
    if '--kontrol' in sys.argv:
        diam = []; dasar = {n for n, ok, k in periksa(baca()) if ok}   # kontrol hanya dihitung dari pemeriksaan yang LULUS tanpa kerusakan
        for nama, g in KONTROL:
            gagal = [n for n, ok, k in periksa(baca(g)) if not ok and n in dasar]
            print(('BERBUNYI ' if gagal else 'DIAM     ') + nama + ('  → ' + gagal[0] if gagal else ''))
            if not gagal: diam.append(nama)
        print('kontrol: %d/%d berbunyi' % (len(KONTROL) - len(diam), len(KONTROL))); return 3 if diam else 0
    hasil = periksa(baca())
    for n, ok, k in hasil:
        if not ok: print('GAGAL:', n, '→', str(k)[:500])
    lulus = sum(1 for _, ok, _ in hasil if ok); print('%d lulus · %d gagal' % (lulus, len(hasil) - lulus))
    return 0 if lulus == len(hasil) else 1


if __name__ == '__main__':
    sys.exit(main())
