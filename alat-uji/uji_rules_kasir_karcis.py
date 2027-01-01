#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_rules_kasir_karcis.py — KD-2 (keputusan owner 4 Des 2026: "perketat kasir@ di rules v29"). Statis + penafsir mini rules (rules_mini.py), tanpa emulator,
tanpa peramban.

Sampai v28 cabang kasir@ di create penjualan hanya menilai bulan (tglBaru): siapa pun yang memegang sandi toko bisa mengirim permintaan REST sendiri dan
membuat nota bentuk APA SAJA — 'potongan' Rp−500.000 Tunai (kas tercatat turun, uang laci yang diambil tidak kelihatan sebagai selisih), nota yang sudah
bertanda dibatalkan / dikoreksi, HPP minus (laba palsu), tanggal bulan depan. Akun tablet (stafBuatJual) sudah dibatasi; kasir@ belum.

POTONGAN v29 (di bawah, PERSIS yang digabung ke firestore.rules v29 — alat ini TIDAK mengubah firestore.rules):
  · kasirBuatJual(): jenis = bentuk karcis HP penjaga (angka polos / tuts kemasan / tuts karung), hargaTotal angka ≥ 0, caraBayar Tunai/QRIS/Kredit,
    kolom = kolom karcis SEMUA versi kasir darurat (tanpa kolom batal/koreksi), HPP (kalau ada) angka ≥ 0, jumlah & berat (totalKg, jumlahUnit, jumlahKarung,
    ukuranKemasan, beratKarungAcuan — kalau ada) angka > 0, pembulatan (kalau ada) angka ≥ 0, capServer (kalau ada) = jam server permintaan
    ini, tanggal YYYY-MM-DD paling lambat BESOK menurut WIB (jam HP yang sedikit lebih cepat di pergantian hari tetap masuk — karcis yang ditolak 403 pindah
    PERMANEN ke daftar "ditolak" di HP dan harus dicatat ulang owner; lusa ditolak).
  · create penjualan: cabang kasir@ = kasir() && kasirBuatJual() && tglBaru('tanggal'); cabang owner tidak berubah.
  · Yang TIDAK tertutup tanpa get() ke katalog: HPP, jumlah & berat karangan yang bernilai positif, nama pelanggan Kredit karangan (kasir darurat memang
    boleh mencatat bon atas nama yang diketik penjaga). Tinjauan gabungan 8 Des: dulu jumlah & berat hanya dicek NAMA kolomnya — karcis karung totalKg minus
    menaikkan stok merek itu (beku.js terpakai += totalKg), jumlahUnit teks membuat sisa stok NaN; kini angka > 0 (HP selalu menulis angka positif).
Rules yang dinilai: firestore.rules apa adanya bila potongan SUDAH digabung (fungsi kasirBuatJual ada — wajib sama huruf demi huruf dengan potongan di sini).
Potongan dipasang DI MEMORI hanya selama firestore.rules masih v28: kepala "ATURAN FIRESTORE v28" dan belum ada salinan pembanding firestore.rules.v28.
Begitu kepalanya v29 ke atas (mis. v29 B16 penawaran) ATAU firestore.rules.v28 sudah ada (= v29 sedang disusun), potongan WAJIB sudah ada di firestore.rules
— kalau belum, MERAH: v29 yang terbit tanpa blok kasir@ membiarkan kasir@ membuat nota bentuk apa saja (dulu alat ini tetap hijau di v29 B16 karena mode
dipilih hanya dari ada/tidaknya kasirBuatJual). Penjaga mode diuji sendiri (M1–M4) dengan kontrolnya.

KASUS (kotak pasir — angka & nama contoh; jam 8 Des 2026 10.00 WIB kecuali disebut):
  diterima: karcis angka polos bercap (kasir-v33+), karcis tuts kemasan & tuts karung lengkap (HPP, pembulatan, viaDarurat), karcis lama tanpa cap
            dengan kolom operator (kasir-v32), Kredit bernama, tanggal BESOK (jam HP lebih cepat), pergantian tahun (1 Jan 00.30 WIB, karcis 2 Jan), kemasan
            berukuran desimal;
            owner tetap boleh membuat nota bentuk apa pun (cabang owner tidak tersentuh)
  ditolak:  potongan minus, hargaTotal minus, hargaTotal teks, jenis di luar tiga bentuk, caraBayar lain, kolom dibatalkan / dikoreksiOleh / kolom asing,
            HPP minus, capServer bukan jam server, tanggal lusa, tanggal tanpa hari, tanggal berekor, tanpa tanggal, totalKg minus / teks, jumlahUnit teks,
            jumlahKarung minus, ukuranKemasan 0, beratKarungAcuan minus, pembulatan minus
  cadangan toko (kalau ada _privat/backup-batch-*.json — lokal saja): SETIAP karcis HP penjaga (perangkat d-…) dengan kolom buatan HP saja (kolom ubahan
            owner dibuang) DITERIMA pada jam tanggalnya.
KONTROL: tiap syarat potongan dicabut / dilonggarkan → kasus yang dijaganya membalik (wajib berbunyi).

    python3 alat-uji/uji_rules_kasir_karcis.py                    → N lulus · 0 gagal
    python3 alat-uji/uji_rules_kasir_karcis.py --kontrol          → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam)
    python3 alat-uji/uji_rules_kasir_karcis.py --cadangan BERKAS  → pakai berkas cadangan toko ini (mis. dari worktree yang tidak memegang _privat/)
"""
import os, re, sys, glob, json, datetime
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import rules_mini as RM  # noqa: E402

EMAIL_OWNER = 'owner@tokoberasmiqbal.web.app'; EMAIL_KASIR = 'kasir@tokoberasmiqbal.web.app'

# ---- POTONGAN v29 (KD-2) — disalin PERSIS ke firestore.rules v29: fungsi di bawah stafBuatJual, baris create di blok penjualan ----
POTONGAN_FUNGSI = """    // v29 (KD-2, keputusan owner 4 Des 2026): karcis kasir@ = HANYA bentuk yang dibuat HP penjaga (kasir-darurat-nominal.html). Sampai v28 kasir@ boleh
    // membuat nota bentuk apa saja lewat REST: potongan minus (kas tercatat turun), nota bertanda dibatalkan/dikoreksi, HPP minus, tanggal bulan depan.
    // Tanggal: paling lambat BESOK menurut WIB — HP yang jamnya sedikit lebih cepat di pergantian hari tetap masuk (karcis 403 pindah permanen ke daftar
    // "ditolak" di HP). Kolom = kolom karcis SEMUA versi kasir darurat (operator: sebelum KD-8; capServer: kasir-v33+). Jumlah & berat (kalau ada) angka > 0,
    // pembulatan ≥ 0 — HP selalu menulis angka positif; minus menaikkan stok di mesin, teks membuat sisa stok NaN. Tetap terbuka tanpa get() ke katalog: HPP,
    // jumlah & berat karangan yang bernilai positif, nama pelanggan Kredit karangan. Uji: alat-uji/uji_rules_kasir_karcis.py (penafsir mini + cadangan toko).
    function hariNilai(s) { return int(s[0:4]) * 10000 + int(s[5:7]) * 100 + int(s[8:10]); }
    function besokWib() {
      let b = timestamp.value(request.time.toMillis() + 25200000 + 86400000);
      return b.year() * 10000 + b.month() * 100 + b.day();
    }
    function kasirBuatJual() {
      let d = request.resource.data;
      return d.get('jenis', '') in ['kasir_darurat_nominal', 'kemasan', 'karung']
        && d.get('hargaTotal', '') is number && d.hargaTotal >= 0
        && d.get('caraBayar', '') in ['Tunai', 'QRIS', 'Kredit']
        && d.get('tanggal', 0) is string && d.tanggal.matches('[0-9]{4}-[0-9]{2}-[0-9]{2}') && hariNilai(d.tanggal) <= besokWib()
        && d.keys().hasOnly(['id', 'tanggal', 'jam', 'jenis', 'namaProduk', 'hargaTotal', 'caraBayar', 'namaPelanggan', 'grupNota', 'oleh', 'perangkat',
          'operator', 'keteranganDarurat', 'pembulatan', 'viaDarurat', 'ukuranKemasan', 'jumlahUnit', 'totalKg', 'hppTotalSaatJual', 'merkSumber',
          'jumlahKarung', 'beratKarungAcuan', 'capServer'])
        && (!d.keys().hasAny(['hppTotalSaatJual']) || (d.hppTotalSaatJual is number && d.hppTotalSaatJual >= 0))
        && (!d.keys().hasAny(['pembulatan']) || (d.pembulatan is number && d.pembulatan >= 0))
        && (!d.keys().hasAny(['totalKg']) || (d.totalKg is number && d.totalKg > 0))
        && (!d.keys().hasAny(['jumlahUnit']) || (d.jumlahUnit is number && d.jumlahUnit > 0))
        && (!d.keys().hasAny(['jumlahKarung']) || (d.jumlahKarung is number && d.jumlahKarung > 0))
        && (!d.keys().hasAny(['ukuranKemasan']) || (d.ukuranKemasan is number && d.ukuranKemasan > 0))
        && (!d.keys().hasAny(['beratKarungAcuan']) || (d.beratKarungAcuan is number && d.beratKarungAcuan > 0))
        && (!d.keys().hasAny(['capServer']) || d.capServer == request.time);
    }
"""
CREATE_V28 = "      allow create: if ((owner() || kasir()) && tglBaru('tanggal')) || (owner() && pintuTulis('penjualan', id, bulanDok(request.resource.data, 'tanggal'))) || (stafBuatJual(['ben', 'karyawan'], ['ben']) && tglStaf('tanggal'));   // Kredit (jualBon): ben saja\n"
CREATE_V29 = "      allow create: if (owner() && tglBaru('tanggal')) || (kasir() && kasirBuatJual() && tglBaru('tanggal')) || (owner() && pintuTulis('penjualan', id, bulanDok(request.resource.data, 'tanggal'))) || (stafBuatJual(['ben', 'karyawan'], ['ben']) && tglStaf('tanggal'));   // Kredit (jualBon): ben saja · v29 (KD-2): kasir@ hanya bentuk karcis HP penjaga (kasirBuatJual)\n"
JANGKAR_FUNGSI = "    function stafJejak(peranBoleh) {\n"   # potongan fungsi disisip TEPAT sebelum fungsi ini (= sesudah stafBuatJual)

# kolom yang DITULIS OWNER ke karcis HP sesudah karcis itu sampai (rinci / koreksi / batal / lokasi) — dibuang dari karcis cadangan sebelum diputar ulang
KOLOM_UBAHAN_OWNER = ['diubahPada', 'alasanKoreksi', 'diubahOleh', 'diubahPerangkat', 'dikoreksiOleh', 'diubahOlehUid', 'lokasi', 'nominalDibetulkan', 'alasanNominal',
                      'dikoreksiPada', 'dibatalkan', 'dibatalkanPada', 'dilayaniOleh', 'dilayaniDiubahPada',
                      'pencatatAsli']   # kiriman yang ditulis ulang owner (audit 39b no. 45, antre-lokal.js susunTulisUlang)


def baca(b):
    return open(os.path.join(AKAR, b), encoding='utf-8').read()


def versi_kepala(R):
    """Nomor versi di kepala rules = penyebutan "ATURAN FIRESTORE …" yang PERTAMA ("ATURAN FIRESTORE v28 FINAL …"; di bawahnya riwayat v27, v26, …)
    → int, atau None kalau penyebutan pertama itu tidak bernomor / tidak ada."""
    m = re.search(r'ATURAN FIRESTORE(?: v(\d+)\b)?', R)
    return int(m.group(1)) if m and m.group(1) else None


def wajib_sudah_digabung(R, ada_v28):
    """Mode di memori HANYA selama rules masih v28. Kepala v29+ ATAU salinan firestore.rules.v28 sudah ada (v29 sedang disusun) → potongan wajib di berkas.
    Kepala tanpa nomor versi juga wajib (tidak menebak)."""
    v = versi_kepala(R)
    return v is None or v >= 29 or ada_v28


def rules_dinilai(rules=None, potongan=None, create=None, ada_v28=None):
    """→ (teks rules yang dinilai, keterangan). potongan/create = pengganti (kontrol). ada_v28 = None → periksa berkas firestore.rules.v28 di repo."""
    R = rules if rules is not None else baca('firestore.rules'); P = potongan if potongan is not None else POTONGAN_FUNGSI; C = create if create is not None else CREATE_V29
    if ada_v28 is None: ada_v28 = os.path.exists(os.path.join(AKAR, 'firestore.rules.v28'))
    if 'function kasirBuatJual()' in R: return R, 'firestore.rules (potongan v29 sudah digabung)'
    if wajib_sudah_digabung(R, ada_v28):
        raise AssertionError('firestore.rules %s%s tetapi potongan KD-2 (fungsi kasirBuatJual + baris create v29 di blok penjualan) BELUM digabung — v29 yang terbit '
                             'tanpa blok kasir@ membiarkan kasir@ membuat nota bentuk apa saja (potongan minus, nota bertanda dibatalkan, tanggal bulan depan). '
                             'Gabungkan POTONGAN_FUNGSI & CREATE_V29 dari alat ini ke firestore.rules sebelum v29 diterbitkan.'
                             % ('berkepala v%s' % versi_kepala(R) if versi_kepala(R) is not None else 'tanpa nomor versi di kepala',
                                ' dan firestore.rules.v28 sudah ada' if ada_v28 else ''))
    if R.count(CREATE_V28) != 1 or R.count(JANGKAR_FUNGSI) != 1: raise AssertionError('firestore.rules: baris create penjualan v28 / jangkar stafJejak tidak ketemu tepat sekali — potongan tidak bisa dipasang')
    return R.replace(JANGKAR_FUNGSI, P + JANGKAR_FUNGSI, 1).replace(CREATE_V28, C, 1), 'firestore.rules + potongan v29 di memori (belum digabung)'


def jam(iso): return RM.Ts.dari_iso(iso)


JAM = '2026-12-08T03:00:00Z'   # 8 Des 2026 10.00 WIB
NOMINAL = {'id': 1765162800000.123, 'tanggal': '2026-12-08', 'jam': '10:00', 'jenis': 'kasir_darurat_nominal', 'namaProduk': '(tidak tercatat — kasir darurat)',
           'hargaTotal': 15000, 'caraBayar': 'Tunai', 'namaPelanggan': '', 'grupNota': 1765162800000.5, 'oleh': '(darurat tanpa nama)', 'perangkat': 'd-contoh-1'}
KEMASAN = dict(NOMINAL, jenis='kemasan', namaProduk='Beras Contoh', ukuranKemasan=5, jumlahUnit=1, totalKg=5, hargaTotal=76000, hppTotalSaatJual=65000,
               viaDarurat=True, pembulatan=250)
KARUNG = dict(NOMINAL, jenis='karung', merkSumber='Merek Contoh', jumlahKarung=1, beratKarungAcuan=50, totalKg=50, namaProduk='Merek Contoh (karung utuh)',
              hargaTotal=700000, hppTotalSaatJual=640000, viaDarurat=True)
LAMA_V32 = dict(NOMINAL, operator='Penjaga Contoh', keteranganDarurat='nego contoh')   # tanpa capServer (PATCH kasir-v32)
CAP = '__CAP__'   # = jam permintaan (request.time) — diganti saat dinilai

# (nama, akun, data, jam, wajib)
KASUS = [
    ('K1', 'karcis angka polos bercap jam server (kasir-v33+)', 'kasir', dict(NOMINAL, capServer=CAP), JAM, True),
    ('K2', 'karcis tuts kemasan lengkap (HPP, pembulatan, viaDarurat) bercap', 'kasir', dict(KEMASAN, capServer=CAP), JAM, True),
    ('K3', 'karcis tuts karung utuh bercap', 'kasir', dict(KARUNG, capServer=CAP), JAM, True),
    ('K4', 'karcis lama tanpa cap dengan kolom operator & catatan nego (kasir-v32)', 'kasir', LAMA_V32, JAM, True),
    ('K5', 'Kredit bernama, QRIS', 'kasir', dict(NOMINAL, caraBayar='Kredit', namaPelanggan='Pelanggan Contoh', capServer=CAP), JAM, True),
    ('K6', 'karcis bertanggal BESOK (jam HP lebih cepat di pergantian hari)', 'kasir', dict(NOMINAL, tanggal='2026-12-09'), '2026-12-08T16:59:58Z', True),
    ('K7', 'pergantian tahun: 1 Jan 00.30 WIB, karcis 2 Jan (besok)', 'kasir', dict(NOMINAL, tanggal='2027-01-02'), '2026-12-31T17:30:00Z', True),
    ('K8', 'karcis Rp0 dari tuts tanpa harga (bukan minus)', 'kasir', dict(NOMINAL, hargaTotal=0, caraBayar='QRIS'), JAM, True),
    ('K9', 'tuts kemasan berukuran desimal (2,5 kg)', 'kasir', dict(KEMASAN, ukuranKemasan=2.5, totalKg=2.5, hargaTotal=38000), JAM, True),
    ('T1', 'potongan Rp−500.000 Tunai (kas tercatat turun)', 'kasir', dict(NOMINAL, jenis='potongan', hargaTotal=-500000), JAM, False),
    ('T2', 'angka polos dengan hargaTotal minus', 'kasir', dict(NOMINAL, hargaTotal=-15000), JAM, False),
    ('T3', 'hargaTotal berupa teks', 'kasir', dict(NOMINAL, hargaTotal='15000'), JAM, False),
    ('T4', 'jenis di luar tiga bentuk karcis (literan)', 'kasir', dict(NOMINAL, jenis='literan'), JAM, False),
    ('T5', 'caraBayar di luar Tunai/QRIS/Kredit', 'kasir', dict(NOMINAL, caraBayar='Transfer'), JAM, False),
    ('T6', 'nota yang sudah bertanda dibatalkan', 'kasir', dict(NOMINAL, dibatalkan=True), JAM, False),
    ('T7', 'nota dengan kolom koreksi owner (dikoreksiOleh)', 'kasir', dict(NOMINAL, dikoreksiOleh='Owner Contoh'), JAM, False),
    ('T8', 'kolom asing (kembalianNominal)', 'kasir', dict(NOMINAL, kembalianNominal=5000), JAM, False),
    ('T9', 'HPP minus (laba palsu)', 'kasir', dict(KEMASAN, hppTotalSaatJual=-65000), JAM, False),
    ('T10', 'capServer bukan jam server permintaan ini', 'kasir', dict(NOMINAL, capServer=RM.Ts.dari_iso('2026-12-01T03:00:00Z')), JAM, False),
    ('T11', 'tanggal LUSA', 'kasir', dict(NOMINAL, tanggal='2026-12-10'), JAM, False),
    ('T12', 'tanggal bulan depan', 'kasir', dict(NOMINAL, tanggal='2027-01-05'), JAM, False),
    ('T13', 'tanggal tanpa hari (YYYY-MM)', 'kasir', dict(NOMINAL, tanggal='2026-12'), JAM, False),
    ('T14', 'tanpa tanggal', 'kasir', dict((k, v) for k, v in NOMINAL.items() if k != 'tanggal'), JAM, False),
    ('T15', 'pergantian tahun: 1 Jan 00.30 WIB, karcis 3 Jan (lusa)', 'kasir', dict(NOMINAL, tanggal='2027-01-03'), '2026-12-31T17:30:00Z', False),
    ('T16', 'tanggal berekor (2026-12-08x — pembaca bulan menganggapnya rusak)', 'kasir', dict(NOMINAL, tanggal='2026-12-08x'), JAM, False),
    # tinjauan gabungan 8 Des: jumlah & berat dulu hanya dicek nama kolomnya
    ('T17', 'karcis karung totalKg minus (stok merek itu naik)', 'kasir', dict(KARUNG, totalKg=-1000), JAM, False),
    ('T18', 'karcis kemasan jumlahUnit teks (sisa stok jadi NaN)', 'kasir', dict(KEMASAN, jumlahUnit='satu'), JAM, False),
    ('T19', 'karcis karung jumlahKarung minus', 'kasir', dict(KARUNG, jumlahKarung=-20), JAM, False),
    ('T20', 'karcis kemasan ukuranKemasan 0', 'kasir', dict(KEMASAN, ukuranKemasan=0), JAM, False),
    ('T21', 'karcis karung beratKarungAcuan minus', 'kasir', dict(KARUNG, beratKarungAcuan=-50), JAM, False),
    ('T22', 'karcis kemasan pembulatan minus (kas tercatat turun)', 'kasir', dict(KEMASAN, pembulatan=-250), JAM, False),
    ('T23', 'karcis karung totalKg teks', 'kasir', dict(KARUNG, totalKg='lima puluh'), JAM, False),
    ('O1', 'owner tetap boleh membuat nota bentuk apa pun (cabang owner tidak tersentuh)', 'owner', dict(NOMINAL, jenis='potongan', hargaTotal=-500000, dikoreksiOleh='Owner'), JAM, True),
]


def akun(nama): return {'uid': 'uid-' + nama, 'email': EMAIL_OWNER if nama == 'owner' else EMAIL_KASIR}


def nilai(R, data, iso, nama='kasir', id_='uji-kd2'):
    j = jam(iso); d = dict((k, (j if v == CAP else v)) for k, v in data.items())
    return R.nilai('create', 'penjualan', id_, auth=akun(nama), data=d, sebelum={}, jam=j)


def cadangan(argv):
    if '--cadangan' in argv: return argv[argv.index('--cadangan') + 1]
    c = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')), key=os.path.basename)
    return c[-1] if c else None


def karcis_hp(berkas):
    d = json.load(open(berkas, encoding='utf-8'))
    out = []
    for x in d.get('penjualan', []):
        if not str(x.get('perangkat', '')).startswith('d-'): continue
        out.append(dict((k, v) for k, v in x.items() if k not in KOLOM_UBAHAN_OWNER))
    return out


def sudah_tutup_buku(berkas):
    return bool(json.load(open(berkas, encoding='utf-8')).get('eraTutupBuku'))


def _kepala(R, v):
    """Rules R dengan nomor versi kepala diganti v (None = kepala tanpa nomor versi)."""
    return re.sub(r'ATURAN FIRESTORE v\d+\b', 'ATURAN FIRESTORE' if v is None else 'ATURAN FIRESTORE v%d' % v, R, count=1)


def periksa_mode(rules=None):
    """Penjaga mode (temuan peninjau KD-2): rules TANPA potongan (dicabut kalau sudah digabung) dengan kepala & salinan v28 diatur → kapan potongan boleh
    dipasang di memori, kapan wajib MERAH. → [(nama, ok, ket)]"""
    R = rules if rules is not None else baca('firestore.rules')
    dasar = R.replace(POTONGAN_FUNGSI, '', 1).replace(CREATE_V29, CREATE_V28, 1)

    def tolak(teks, ada_v28):
        try: rules_dinilai(teks, ada_v28=ada_v28); return False
        except AssertionError as e: return 'BELUM digabung' in str(e)
    out = []
    if versi_kepala(dasar) is None: return [('M0 · kepala firestore.rules menyebut nomor versi (ATURAN FIRESTORE vNN)', False, dasar[:200])]
    out.append(('M1 · kepala v29 (seperti v29 B16 penawaran) atau v30 tanpa potongan kasir@ → MERAH, tidak dipasang di memori',
                tolak(_kepala(dasar, 29), False) and tolak(_kepala(dasar, 30), False), ''))
    out.append(('M2 · kepala masih v28 tetapi salinan firestore.rules.v28 sudah ada (v29 sedang disusun) tanpa potongan → MERAH', tolak(_kepala(dasar, 28), True), ''))
    out.append(('M3 · kepala v28, belum ada salinan v28 → potongan dipasang di memori (rules sekarang tetap bisa dinilai)', not tolak(_kepala(dasar, 28), False), ''))
    out.append(('M4 · kepala tanpa nomor versi → MERAH (tidak menebak)', tolak(_kepala(dasar, None), False), ''))
    return out


def periksa(rules=None, potongan=None, create=None, berkas_cadangan=None):
    """→ [(nama, ok, ket)]"""
    c = periksa_mode(rules)
    try: teks, asal = rules_dinilai(rules, potongan, create)
    except AssertionError as e: return c + [('potongan v29 terpasang di firestore.rules', False, str(e))]
    c.append(('rules yang dinilai: ' + asal, True, ''))
    if 'function kasirBuatJual()' in (rules if rules is not None else baca('firestore.rules')):
        R0 = rules if rules is not None else baca('firestore.rules')
        c.append(('potongan v29 di firestore.rules SAMA huruf demi huruf dengan potongan uji ini (fungsi & baris create)', POTONGAN_FUNGSI in R0 and CREATE_V29 in R0, ''))
    try: R = RM.Rules(teks)
    except RM.Galat as e: return c + [('rules terurai penafsir mini', False, str(e))]
    for kode, ket, nama, data, iso, wajib in KASUS:
        h = nilai(R, data, iso, nama)
        c.append(('%s · %s → %s' % (kode, ket, 'DITERIMA' if wajib else 'DITOLAK'), h.boleh == wajib, {'hasil': h.boleh, 'galat': h.galat}))
    if berkas_cadangan and os.path.exists(berkas_cadangan):
        ks = karcis_hp(berkas_cadangan); tolak = []
        for x in ks:
            iso = (x.get('tanggal') or '2026-01-01') + 'T03:00:00Z'
            h = nilai(R, x, iso, 'kasir', str(x.get('id')))
            if not h.boleh: tolak.append({'id': x.get('id'), 'tanggal': x.get('tanggal'), 'kolom': sorted(x.keys()), 'galat': h.galat})
        c.append(('cadangan %s: SETIAP karcis HP penjaga (%d, kolom buatan HP saja) DITERIMA pada jam tanggalnya' % (os.path.basename(berkas_cadangan), len(ks)), (len(ks) > 0 or sudah_tutup_buku(berkas_cadangan)) and not tolak, tolak[:3]))   # sesudah tutup buku karcis tahun itu diarsip: nol karcis = wajar
    else:
        c.append(('cadangan toko tidak ada di mesin ini — karcis sungguhan tidak diputar ulang (lokal saja)', True, ''))
    return c


# kontrol: (nama, [(lama, baru)] di POTONGAN_FUNGSI atau CREATE_V29, kasus yang wajib membalik)
KONTROL = [
    ('cabang kasir@ kembali tanpa kasirBuatJual (rules v28)', [('create', "(kasir() && kasirBuatJual() && tglBaru('tanggal'))", "(kasir() && tglBaru('tanggal'))")], ['T1', 'T6', 'T11']),
    ('jenis tidak dibatasi', [('fungsi', "d.get('jenis', '') in ['kasir_darurat_nominal', 'kemasan', 'karung']\n        && ", '')], ['T4']),
    ('hargaTotal boleh minus', [('fungsi', " && d.hargaTotal >= 0", '')], ['T2']),
    ('caraBayar tidak dibatasi', [('fungsi', "\n        && d.get('caraBayar', '') in ['Tunai', 'QRIS', 'Kredit']", '')], ['T5']),
    ('kolom tidak dibatasi (dibatalkan / koreksi / asing lolos)', [('fungsi', "\n        && d.keys().hasOnly(['id',", "\n        && true && d.keys().hasAny(['id',")], ['T6', 'T7', 'T8']),
    ('HPP boleh minus', [('fungsi', " || (d.hppTotalSaatJual is number && d.hppTotalSaatJual >= 0))", " || true)")], ['T9']),
    ('capServer boleh jam karangan', [('fungsi', " || d.capServer == request.time);", " || true);")], ['T10']),
    ('tanggal: batas hari dicabut (lusa & bulan depan lolos)', [('fungsi', " && hariNilai(d.tanggal) <= besokWib()", '')], ['T11', 'T12', 'T15']),
    ('tanggal: tanpa toleransi besok (jam HP lebih cepat ditolak permanen)', [('fungsi', "request.time.toMillis() + 25200000 + 86400000", "request.time.toMillis() + 25200000")], ['K6', 'K7']),
    ('tanggal: bentuk tidak diperiksa (ekor di belakang tanggal lolos)', [('fungsi', " && d.tanggal.matches('[0-9]{4}-[0-9]{2}-[0-9]{2}')", '')], ['T16']),
    ('kolom karcis lama (operator) tidak masuk daftar', [('fungsi', "\n          'operator', ", "\n          ")], ['K4']),
    ('kolom pembulatan tidak masuk daftar', [('fungsi', " 'pembulatan', ", ' ')], ['K2']),
    ('totalKg tidak diperiksa (minus & teks lolos)', [('fungsi', "\n        && (!d.keys().hasAny(['totalKg']) || (d.totalKg is number && d.totalKg > 0))", '')], ['T17', 'T23']),
    ('totalKg boleh minus', [('fungsi', " && d.totalKg > 0))", " && d.totalKg > -100000))")], ['T17']),
    ('jumlahUnit tidak diperiksa (teks lolos)', [('fungsi', "\n        && (!d.keys().hasAny(['jumlahUnit']) || (d.jumlahUnit is number && d.jumlahUnit > 0))", '')], ['T18']),
    ('jumlahKarung tidak diperiksa (minus lolos)', [('fungsi', "\n        && (!d.keys().hasAny(['jumlahKarung']) || (d.jumlahKarung is number && d.jumlahKarung > 0))", '')], ['T19']),
    ('ukuranKemasan boleh 0', [('fungsi', " && d.ukuranKemasan > 0))", " && d.ukuranKemasan >= 0))")], ['T20']),
    ('beratKarungAcuan tidak diperiksa (minus lolos)', [('fungsi', "\n        && (!d.keys().hasAny(['beratKarungAcuan']) || (d.beratKarungAcuan is number && d.beratKarungAcuan > 0))", '')], ['T21']),
    ('pembulatan boleh minus', [('fungsi', " || (d.pembulatan is number && d.pembulatan >= 0))", " || true)")], ['T22']),
    ('jumlah & berat wajib bilangan bulat (kemasan desimal ditolak)', [('fungsi', "(d.ukuranKemasan is number && d.ukuranKemasan > 0)", "(d.ukuranKemasan is int && d.ukuranKemasan > 0)")], ['K9']),
    ('cabang owner ikut dibatasi kasirBuatJual', [('create', "if (owner() && tglBaru('tanggal')) ||", "if (owner() && kasirBuatJual() && tglBaru('tanggal')) ||")], ['O1']),
]


# kontrol penjaga mode: (nama, pengganti wajib_sudah_digabung, kasus yang wajib membalik)
KONTROL_MODE = [
    ('mode dipilih hanya dari ada/tidaknya kasirBuatJual (v29 tanpa blok kasir@ tetap hijau — isi beb8931)', lambda R, a: False, ['M1', 'M2', 'M4']),
    ('kepala v29+ tidak dilihat (hanya salinan v28)', lambda R, a: a, ['M1']),
    ('kepala dibandingkan sama dengan 29 saja (v30 lolos)', lambda R, a: versi_kepala(R) is None or versi_kepala(R) == 29 or a, ['M1']),
    ('salinan firestore.rules.v28 tidak dilihat', lambda R, a: versi_kepala(R) is None or versi_kepala(R) >= 29, ['M2']),
    ('kepala tanpa nomor versi dianggap v28', lambda R, a: (versi_kepala(R) or 28) >= 29 or a, ['M4']),
    ('mode di memori dilarang juga di v28 (alat merah sebelum v29 disusun)', lambda R, a: True, ['M3']),
]


def jalan_kontrol(berkas_cadangan):
    kode = 0
    dasar = {n: ok for n, ok, _ in periksa(berkas_cadangan=None)}
    asli = globals()['wajib_sudah_digabung']
    for nama, ganti, sasaran in KONTROL_MODE:
        globals()['wajib_sudah_digabung'] = ganti
        try: h = periksa_mode()
        finally: globals()['wajib_sudah_digabung'] = asli
        balik = [n for n, ok, _ in h if not ok and dasar.get(n)]
        diam = [s for s in sasaran if not any(n.startswith(s + ' · ') for n in balik)]
        print(('BERBUNYI ' if not diam else 'DIAM!!   ') + nama + ' → ' + (', '.join(sorted(set(n.split(' · ')[0] for n in balik))) or '-') + ('' if not diam else ' (diam: ' + ', '.join(diam) + ')'))
        if diam: kode = 3
    for nama, ganti, sasaran in KONTROL:
        P, C = POTONGAN_FUNGSI, CREATE_V29
        try:
            for tempat, lama, baru in ganti:
                if tempat == 'fungsi': assert P.count(lama) == 1, 'kontrol basi (fungsi): ' + lama[:70]; P = P.replace(lama, baru, 1)
                else: assert C.count(lama) == 1, 'kontrol basi (create): ' + lama[:70]; C = C.replace(lama, baru, 1)
        except AssertionError as e: print('KONTROL BASI  ' + nama + ' · ' + str(e)); kode = 3; continue
        R0 = baca('firestore.rules')
        if 'function kasirBuatJual()' in R0:
            R0 = R0.replace(POTONGAN_FUNGSI, P, 1).replace(CREATE_V29, C, 1)   # sudah digabung: rusak potongan DI firestore.rules
            h = periksa(rules=R0, berkas_cadangan=None)
        else:
            h = periksa(potongan=P, create=C, berkas_cadangan=None)
        balik = [n for n, ok, _ in h if not ok and dasar.get(n) and any(n.startswith(s + ' · ') for s in sasaran)]
        diam = [s for s in sasaran if not any(n.startswith(s + ' · ') for n in balik)]
        print(('BERBUNYI ' if not diam else 'DIAM!!   ') + nama + ' → ' + (', '.join(sorted(set(n.split(' · ')[0] for n in balik))) or '-') + ('' if not diam else ' (diam: ' + ', '.join(diam) + ')'))
        if diam: kode = 3
    return kode


if __name__ == '__main__':
    cad = cadangan(sys.argv)
    if '--kontrol' in sys.argv: sys.exit(jalan_kontrol(cad))
    h = periksa(berkas_cadangan=cad); g = [x for x in h if not x[1]]
    for n, _, k in g: print('   ✗ ' + n + (' → ' + json.dumps(k, ensure_ascii=False, default=str)[:400] if k not in ('', None) else ''))
    print('KARCIS kasir@ (KD-2, potongan rules v29): %d lulus · %d gagal' % (len(h) - len(g), len(g)))
    sys.exit(1 if g else 0)
