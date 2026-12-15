#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_rencana_kelas.py — keputusan owner 9 Des 2026: kartu "Rencana beli <bulan>" (Harga & Pemasok › Belanja) dihitung PER KELAS dengan patokan HARGA,
bukan per nama beras. Nama merek / varian dari pemasok berganti tiap kiriman; kelas (kelas-merek-logika: nama wadah, kelas tanpa wadah, peta owner, tebakan)
tidak. KOTAK PASIR (nama & angka CONTOH: Kelas A–D, Merek A1–A4 …), jsc saja, TANPA peramban.
  LOGIKA (stok-pantau-logika sgRencanaBeli, bundel uji_stok_p5):
    · kelas dengan 3 nama bergantian tiap bulan → pemakaian kelas bersambung 600/600/600, laju rata-rata (bukan "naik" seperti nama terakhirnya sendiri)
    · nama yang bukunya sudah habis di kelas TIDAK hilang dari pemakaian (rincian anggota "buku habis"); sisa kelas = Σ sisa anggota
    · tebakan kelas dipakai & ditandai; nama tanpa kelas tetap per nama dengan aturan berhenti SBW-1 (14 hari), "pilihan owner" ditandai
    · aturan 14 hari SBW-1 TIDAK berlaku untuk kelas (stok kelas habis tanpa keluar 14 hari tapi Oktober & bulan ini dipakai → tetap direncanakan)
    · berat karung kelas = yang paling sering datang di bulan acuan (seri → terakhir), disebut bila bukan 50 kg; buku per ukuran = baris sendiri berat tetap
    · patokan harga = harga beli terakhir kelas (kedatangan nyata terbaru, stok awal BUKAN patokan; beberapa nama sekelas di kedatangan itu = rata-rata tertimbang
      kg, disebut "rata-rata N baris") + tanggal & pemasok + naik/turun = rata-rata kedatangan terakhir vs rata-rata kedatangan SEBELUMNYA + pemasok lain; rupiah =
      karung × berat × patokan. KOTAK2 (bagian 11): satu kedatangan membawa dua nama sekelas berharga beda (dulu: baris pilihan abjad → "turun" padahal naik)
    · kelas baru bulan ini → laju bulan ini; total & kalimat "(K kelas + M nama)" (K = kelas UNIK); rumus & musim; diingat per hari; bulan diarsip tutup buku dilewati
    · KOTAK2 (bagian 11, temuan peninjau 9 Des): buku ukuran yang DIGABUNG balik ikut induknya (kelas & nama); nama tanpa kelas berupa buku ukuran dibulatkan
      karung 25 kg & "pilih kelas" ke induknya; kelas BERHENTI (Kelas E); "▼ turun" + anggota diam (Kelas R); stok cukup + buku ukuran tanpa kedatangan sendiri
      → harga kelas induk (Kelas S); hanya stok awal → "harga stok awal" (Kelas T). Bagian 12: sesudah tutup buku → "modal saldo pembuka … bukan harga beli".
      Bagian 13: hemat hitung (tanpa kmHargaLaluKelas / kmRiwayatKelas / kmAnggota, riwayatModal ≤ 1× per buku, kedatangan satu lintasan)
  LAYAR (harga.js ASLI lewat pemuat modul ES modul_es di lingkungan jsc uji_layar_mulus — peramban TIDAK dinyalakan):
    · kartu: kalimat, baris kelas + patokan + berat, bagian "Belum punya kelas", rincian DILIPAT bawaan; ketuk baris → anggota (tebakan, buku habis), terakhir
      datang, pemasok lain; ketuk lagi → terlipat; "tutup rincian" / pindah keluarga / ke Kelas mutu melipat baris; "Petakan kelasnya" → Katalog › Kelas mutu
      (gulir halus / langsung menurut saklar Animasi); "pilih kelas ›" satu nama → lembar kelas nama itu (buku ukuran → induknya); KOTAK2 digambar juga
  STATIS: CSS gerak + blok kurangi gerakan (tanpa-gerak.css dibentuk ulang), pages.yml, BACA-DULU.
  ASAP (cadangan toko di _privat/, bila ada): invarian saja — Σ sisa kelas = Σ buku anggota, satu nama satu baris, patokan dihitung ulang dari riwayatModal (tanggal
  = kmHargaLaluKelas), kelas unik, total = Σ baris; ANGGARAN WAKTU hitungan rencana (median 7×, sesudah versi data naik) ≤ 60 ms. Angka RUPIAH toko tidak dicetak.

    python3 alat-uji/uji_rencana_kelas.py            → N lulus · 0 gagal
    python3 alat-uji/uji_rencana_kelas.py --kontrol  → tiap butir logika & jangkar layar yang dirusak wajib ketahuan (keluar 3 kalau ada yang diam / basi)
"""
import os, re, sys, json, glob, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import uji_stok_p5 as P5, uji_dasbor_sensus, uji_jual_baru, modul_es  # noqa: E402
import uji_layar_mulus as ULM  # noqa: E402  (hanya LINGKUNGAN jsc & JSC — alat uji peramban tidak dijalankan)

SG = 'baru/js/layar/stok-pantau-logika.js'; HG = 'baru/js/layar/harga.js'; KM = 'baru/js/layar/kelas-merek-logika.js'
SUMBER = {'harga': HG, 'sg': SG, 'css': 'baru/css/harga.css', 'tg': 'baru/css/tanpa-gerak.css', 'pages': '.github/workflows/pages.yml', 'baca': 'baru/BACA-DULU.md'}
KINI = '2026-11-20T10:00:00+07:00'
JAM_LAYAR = '2026-11-20T03:00:00.000Z'


def B(merk, kg, harga, berat=50, **x):
    return dict({'merk': merk, 'satuan': 'karung', 'beratKarung': berat, 'jumlahKarung': kg / berat, 'totalKg': kg, 'hargaPerKg': harga, 'subtotalHarga': kg * harga}, **x)


def MASUK(i, tgl, baris, pem='Pemasok Contoh A', **x):
    return dict({'id': i, 'tanggal': tgl, 'jam': '07:00', 'pemasok': pem, 'caraBayar': 'Tunai', 'biayaBongkar': 0, 'merkList': [dict(b, id=str(n + 1)) for n, b in enumerate(baris)]}, **x)


def JUAL(i, tgl, merk, kg):
    return {'id': 'j%d' % i, 'tanggal': tgl, 'jam': '09:00', 'caraBayar': 'Tunai', 'namaPelanggan': '', 'jenis': 'karung', 'merkSumber': merk, 'beratKarungAcuan': 50,
            'jumlahKarung': kg / 50, 'totalKg': kg, 'hargaTotal': kg * 14000, 'hppTotalSaatJual': kg * 12000, 'grupNota': 'g%d' % i}


PENJUALAN = [
    # Kelas A: tiga nama bergantian tiap bulan (A1 Agu, A2 Sep, A3 Okt–Nov) + A4 (tebakan) November
    ('2026-08-10', 'Merek A1', 300), ('2026-08-25', 'Merek A1', 300), ('2026-09-10', 'Merek A2', 300), ('2026-09-25', 'Merek A2', 300),
    ('2026-10-10', 'Merek A3', 300), ('2026-10-25', 'Merek A3', 300), ('2026-11-05', 'Merek A3', 100), ('2026-11-15', 'Merek A3', 100), ('2026-11-18', 'Merek A4', 100),
    # Kelas B: stoknya habis 2 Nov, tak ada yang keluar 14 hari terakhir
    ('2026-08-15', 'Merek B1', 300), ('2026-09-05', 'Merek B1', 100), ('2026-09-15', 'Merek B2', 300), ('2026-10-05', 'Merek B2', 250), ('2026-10-20', 'Merek B2', 250),
    ('2026-11-02', 'Merek B1', 400),
    # Kelas C (karung 50 kg) & buku per ukuran Kelas C 25 kg
    ('2026-08-12', 'Kelas C', 200), ('2026-09-12', 'Kelas C', 200), ('2026-10-12', 'Kelas C', 200), ('2026-11-12', 'Kelas C', 100),
    ('2026-08-13', 'Kelas C 25 kg', 100), ('2026-09-13', 'Kelas C 25 kg', 100), ('2026-10-13', 'Kelas C 25 kg', 100), ('2026-11-13', 'Kelas C 25 kg', 50),
    # Kelas D: baru bulan ini
    ('2026-11-08', 'Merek D1', 100), ('2026-11-16', 'Merek D1', 100),
    # nama TANPA kelas
    ('2026-08-10', 'Lepas Lama', 100), ('2026-09-10', 'Lepas Lama', 100), ('2026-10-25', 'Lepas Lama', 100),
    ('2026-08-10', 'Lepas Jalan', 200), ('2026-09-10', 'Lepas Jalan', 200), ('2026-10-10', 'Lepas Jalan', 200), ('2026-11-10', 'Lepas Jalan', 100),
    ('2026-11-05', 'Lepas Baru', 100), ('2026-11-12', 'Lepas Baru', 100),
    ('2026-08-15', 'Merek Tanpa', 300), ('2026-09-15', 'Merek Tanpa', 300), ('2026-10-15', 'Merek Tanpa', 300), ('2026-11-15', 'Merek Tanpa', 50),
]
KOTAK = {
    'batchMasuk': [
        MASUK(200, '2026-07-20', [B('Merek B1', 400, 13000)]),
        MASUK(201, '2026-08-01', [B('Merek A1', 600, 12000), B('Kelas C', 1000, 11000), B('Kelas C 25 kg', 500, 11200, 25, indukUkuran='Kelas C'), B('Lepas Lama', 300, 9000),
                                  B('Lepas Jalan', 1000, 9500), B('Merek Tanpa', 1000, 10000)]),
        MASUK(202, '2026-08-20', [B('Merek B2', 400, 13200, 25)]),
        MASUK(203, '2026-09-01', [B('Merek A2', 600, 12100)]),
        MASUK(204, '2026-09-20', [B('Merek B2', 400, 13300, 25)]),
        MASUK(205, '2026-10-01', [B('Merek A3', 900, 12300)]),
        MASUK(206, '2026-10-25', [B('Merek B1', 400, 13500)]),
        MASUK(207, '2026-11-03', [B('Merek D1', 500, 14000), B('Lepas Baru', 400, 9800)], pem='Pemasok Contoh B'),
        MASUK(208, '2026-11-10', [B('Merek A3', 100, 12400), B('Merek A4', 500, 12500), B('Merek A0', 50, 12450)], pem='Pemasok Contoh B'),
        # stok awal atas nama kelas (fondasi) bertanggal SESUDAH kedatangan terakhir — bukan patokan harga
        MASUK(209, '2026-11-15', [B('Kelas A', 50, 9999)], pem='STOK AWAL', stokAwal=True),
    ],
    'penjualan': [JUAL(i, t, m, kg) for i, (t, m, kg) in enumerate(PENJUALAN)],
    'wadahLiteran': [{'id': 5000, 'tanggal': '2026-07-01', 'jam': '08:00', 'tipe': 'atur', 'penuhKg': 50, 'puncakKg': 60, 'isiUlangKg': 10, 'takarKg': 1.8, 'susutWajarKg': 1, 'sisihKg': 10,
                      'daftar': ['Kelas A', 'Kelas B', 'Kelas C', 'Kelas D'], 'merekKarung': ['Kelas C'], 'resep': {}, 'literanLangsung': []}],
    'aturanToko': [{'id': 'kelasMerek', 'tanggal': '2026-11-10', 'jam': '10:00', 'diubahPada': '2026-11-10T03:00:00.000Z',
                    'peta': {'Merek A0': 'Kelas A', 'Merek A1': 'Kelas A', 'Merek A2': 'Kelas A', 'Merek A3': 'Kelas A', 'Merek A4': 'Kelas A', 'Merek B1': 'Kelas B', 'Merek B2': 'Kelas B', 'Merek D1': 'Kelas D', 'Merek Tanpa': ''},
                    'asal': {'Merek A0': 'owner', 'Merek A1': 'owner', 'Merek A2': 'owner', 'Merek A3': 'owner', 'Merek A4': 'tebakan', 'Merek B1': 'owner', 'Merek B2': 'owner', 'Merek D1': 'owner', 'Merek Tanpa': 'owner'},
                    'kelasSendiri': []}],
    'pengaturan': [{'id': 'titikKas', 'tanggal': '2026-07-01', 'laci': 1000000, 'brankas': 0, 'rekening': 0, 'amplop': 0, 'diubahPada': '2026-07-01T14:00:00.000Z'}],
}
KOSONG_RK = ['retur', 'produksiKemasan', 'penyesuaianKemasan', 'penyesuaianStok', 'biayaBulanan', 'piutangMutasi', 'kasbonMutasi', 'stokBahanLiteran', 'stokBahanKemasan', 'pesanan',
          'karantina', 'persetujuan', 'pengeluaranHarian', 'cekGudang', 'tutupBukuAcara', 'katalogHargaKarung', 'katalogHargaKemasan', 'katalogHargaLiteran', 'hargaTerbit']

# KOTAK2 — kasus temuan peninjau 9 Des (dimuat sendiri di bagian 11 logika & di akhir LAYAR, lalu data KOTAK dikembalikan)
#   Kelas P: kedatangan 1 Nov & 18 Nov masing-masing membawa DUA nama sekelas berharga beda (satu kedatangan → rata-rata tertimbang kg; naik/turun antar-rata-rata)
#   Kelas Q: buku "Kelas Q 25 kg" dipakai 500 kg Agustus lalu DIGABUNG balik ke Kelas Q 1 Sep; sesudahnya karung 25 kg dijual dari buku induk → kelas bersambung
#   Lepas Gabung (tanpa kelas): sama, buku ukurannya digabung 2 Sep → baris nama induk bersambung, buku ukuran tidak jadi baris "berhenti"
PENJUALAN2 = [('2026-08-10', 'Merek P1', 600), ('2026-09-10', 'Merek P1', 600), ('2026-10-10', 'Merek P1', 600), ('2026-11-19', 'Merek P1', 300),
              ('2026-08-11', 'Kelas Q', 300), ('2026-09-11', 'Kelas Q', 300), ('2026-10-11', 'Kelas Q', 300), ('2026-11-11', 'Kelas Q', 200), ('2026-09-15', 'Kelas Q', 500), ('2026-10-15', 'Kelas Q', 500),
              ('2026-08-12', 'Lepas Gabung', 100), ('2026-09-12', 'Lepas Gabung', 100), ('2026-10-12', 'Lepas Gabung', 100), ('2026-11-12', 'Lepas Gabung', 100), ('2026-09-16', 'Lepas Gabung', 200), ('2026-10-16', 'Lepas Gabung', 200)]
#   Lepas Ukur 25 kg: buku per ukuran TANPA kelas (induk Lepas Ukur juga tanpa kelas, belum digabung) → baris nama dibulatkan karung 25 kg, "pilih kelas" ke INDUKNYA
PENJUALAN2 += [('2026-08-13', 'Lepas Ukur', 100), ('2026-09-13', 'Lepas Ukur', 100), ('2026-10-13', 'Lepas Ukur', 100), ('2026-11-13', 'Lepas Ukur', 100)]
#   Kelas E: hanya dipakai Agustus–September (Oktober & bulan ini kosong) → KELAS berhenti dipakai, tidak diramal, disebut "(kelas)"
PENJUALAN2 += [('2026-08-14', 'Merek E1', 300), ('2026-09-14', 'Merek E1', 300)]
#   Kelas R: kedatangan terakhir LEBIH MURAH ("▼ turun"); Merek R2 hanya dipakai Juli & bukunya habis = anggota diam ("+ 1 nama lain")
#   Kelas S: stoknya CUKUP ("Stok cukup untuk …"); buku "Merek S1 25 kg" lahir dari PISAH stok tanpa kedatangan sendiri → patokan harga kelas induk
#   Kelas T: hanya punya STOK AWAL (tanpa kedatangan nyata) → patokan "harga stok awal …", bukan Rp0
PENJUALAN2 += [('2026-07-10', 'Merek R2', 100), ('2026-08-15', 'Merek R1', 300), ('2026-09-15', 'Merek R1', 300), ('2026-10-15', 'Merek R1', 300), ('2026-11-15', 'Merek R1', 200),
               ('2026-08-16', 'Merek S1', 200), ('2026-09-16', 'Merek S1', 200), ('2026-10-16', 'Merek S1', 200), ('2026-11-16', 'Merek S1', 100),
               ('2026-08-18', 'Kelas T', 300), ('2026-09-18', 'Kelas T', 300), ('2026-10-18', 'Kelas T', 300), ('2026-11-18', 'Kelas T', 100)]
PENJUALAN2_25 = [('2026-08-20', 'Kelas Q 25 kg', 500), ('2026-08-21', 'Lepas Gabung 25 kg', 200),
                 ('2026-08-22', 'Lepas Ukur 25 kg', 200), ('2026-09-22', 'Lepas Ukur 25 kg', 200), ('2026-10-22', 'Lepas Ukur 25 kg', 200), ('2026-11-14', 'Lepas Ukur 25 kg', 100),
                 ('2026-08-17', 'Merek S1 25 kg', 150), ('2026-09-17', 'Merek S1 25 kg', 150), ('2026-10-17', 'Merek S1 25 kg', 150), ('2026-11-17', 'Merek S1 25 kg', 50)]


def PINDAH(i, tgl, dari, ke, kg, harga, **x):
    """PINDAH BUKU kg dari satu buku ke buku lain (bentuk wbDokPindah: produksiKemasan jadi-karung-utuh) — mis. pisah stok ke buku per ukuran."""
    return dict({'id': i, 'tanggal': tgl, 'jam': '08:00', 'merkSumber': dari, 'namaProduk': ke, 'ukuranKemasan': kg, 'jumlahUnit': 1, 'biayaKemasan': 0, 'upahRepacking': 0, 'kantongJenis': None,
                 'kantongJumlah': 0, 'hppSumberPerKgDipakai': harga, 'hppPerUnit': kg * harga, 'sumberList': [{'merk': dari, 'kg': kg}], 'kgDipakai': kg, 'sumberKemasanList': [], 'kgKemasanDipakai': 0,
                 'batchProduksi': i, 'barisKe': 1, 'jumlahBaris': 1, 'jadiKarungUtuh': True, 'merkTujuan': ke, 'dariTakar': True}, **x)


def GABUNG(i, tgl, dari, induk, kg, harga):
    """Stok › Gudang "gabungkan": pindah buku seluruh isi buku per ukuran → induk, bertanda gabungUkuran."""
    return PINDAH(i, tgl, dari, induk, kg, harga, gabungUkuran={'dari': dari, 'induk': induk, 'berat': 25})


KOTAK2 = {
    'batchMasuk': [
        MASUK(301, '2026-08-01', [B('Merek P1', 1800, 11800)]),
        MASUK(302, '2026-11-01', [B('Merek P1', 300, 12000), B('Merek P3', 50, 12600)]),
        MASUK(303, '2026-11-18', [B('Merek P1', 300, 12400), B('Merek P2', 50, 12100)], pem='Pemasok Contoh B'),
        MASUK(304, '2026-08-01', [B('Kelas Q', 2500, 11000), B('Kelas Q 25 kg', 600, 11000, 25, indukUkuran='Kelas Q'), B('Lepas Gabung', 1000, 9000), B('Lepas Gabung 25 kg', 300, 9000, 25, indukUkuran='Lepas Gabung')]),
        MASUK(305, '2026-08-02', [B('Lepas Ukur', 1100, 9000), B('Lepas Ukur 25 kg', 600, 9100, 25, indukUkuran='Lepas Ukur')]),
        MASUK(306, '2026-07-20', [B('Merek E1', 600, 11500)]),
        MASUK(307, '2026-07-01', [B('Merek R2', 100, 12900)]), MASUK(308, '2026-08-01', [B('Merek R1', 1000, 13000)]), MASUK(309, '2026-11-05', [B('Merek R1', 500, 12800)]),
        MASUK(310, '2026-08-01', [B('Merek S1', 3000, 10000)], pem='Pemasok Contoh B'),
        # pisah stok (Stok › Gudang): baris LAHIR BUKU 0 kg ber-indukUkuran + pindah buku 500 kg (wbDokLahir + wbDokPindah)
        MASUK(311, '2026-08-02', [dict(B('Merek S1 25 kg', 0, 0, 25, indukUkuran='Merek S1'), jumlahKarung=0)], pem='LAHIR BUKU', stokAwal=True, lahirBuku=True),
        MASUK(312, '2026-07-15', [B('Kelas T', 1000, 9999)], pem='STOK AWAL', stokAwal=True),
    ],
    'penjualan': [JUAL(100 + i, t, m, kg) for i, (t, m, kg) in enumerate(PENJUALAN2)] + [dict(JUAL(200 + i, t, m, kg), beratKarungAcuan=25, jumlahKarung=kg / 25) for i, (t, m, kg) in enumerate(PENJUALAN2_25)],
    'produksiKemasan': [GABUNG('g1', '2026-09-01', 'Kelas Q 25 kg', 'Kelas Q', 100, 11000), GABUNG('g2', '2026-09-02', 'Lepas Gabung 25 kg', 'Lepas Gabung', 100, 9000),
                        # pisah stok 100 kg induk → buku ukuran (jadi karung utuh): mesin lalu menganggap buku ukuran itu "punya karung 50 kg" → daftarBarang beratKarung 50
                        PINDAH('p1', '2026-08-03', 'Lepas Ukur', 'Lepas Ukur 25 kg', 100, 9000), PINDAH('p2', '2026-08-02', 'Merek S1', 'Merek S1 25 kg', 500, 10000)],
    'wadahLiteran': [dict(KOTAK['wadahLiteran'][0], daftar=['Kelas P', 'Kelas Q', 'Kelas E', 'Kelas R', 'Kelas S', 'Kelas T'], merekKarung=['Kelas Q'])],
    'aturanToko': [{'id': 'kelasMerek', 'tanggal': '2026-11-10', 'jam': '10:00', 'diubahPada': '2026-11-10T03:00:00.000Z',
                    'peta': {'Merek P1': 'Kelas P', 'Merek P2': 'Kelas P', 'Merek P3': 'Kelas P', 'Merek E1': 'Kelas E', 'Merek R1': 'Kelas R', 'Merek R2': 'Kelas R', 'Merek S1': 'Kelas S'},
                    'asal': {'Merek P1': 'owner', 'Merek P2': 'owner', 'Merek P3': 'owner', 'Merek E1': 'owner', 'Merek R1': 'owner', 'Merek R2': 'owner', 'Merek S1': 'owner'}, 'kelasSendiri': []}],
    'pengaturan': KOTAK['pengaturan'],
}

SKENARIO = r"""
(function () {
var lulus = 0, gagal = [];
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
var J = function (x) { return JSON.stringify(x); }; var dekat = function (a, b, t) { return typeof a === 'number' && typeof b === 'number' && Math.abs(a - b) < (t || 0.005); };
var KINI = new Date(__KINI_TEKS);
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK0).forEach(function (n) { pasok(n, []); }); KOSONG_RK.forEach(function (n) { pasok(n, []); });
var pulih = function () { Object.keys(GK2).forEach(function (n) { if (!GK[n]) pasok(n, []); }); Object.keys(GK).forEach(function (n) { pasok(n, JSON.parse(J(GK[n]))); }); pasok('tutupBukuAcara', []); };
// KOTAK2 (kasus temuan peninjau): koleksi KOTAK diganti isinya; pulih() mengembalikan KOTAK
var muatKotak = function (K) { Object.keys(GK).concat(Object.keys(K)).forEach(function (n) { pasok(n, JSON.parse(J(K[n] || []))); }); pasok('tutupBukuAcara', []); };
pulih(); setelSumber('cadangan', 'kotak pasir');
var buku = function (m) { var x = ingatStokKarung()[m]; return x ? Math.round(x.sisaKg * 100) / 100 : null; };
var R = sgRencanaBeli(KINI);
// baris yang tidak ada = pengganti kosong (kerusakan dilaporkan sebagai cek yang gagal, bukan jsc jatuh)
var KOSONG_BARIS = function () { return { __kosong: true, perBulan: [], anggota: [], anggotaNama: [], datangAkhir: [], patokan: { lain: [], lalu: null } }; };
var ada = function (x) { return !!x && !x.__kosong; };
var k = function (kunci) { return R.kelas.find(function (x) { return x.kunci === kunci; }) || KOSONG_BARIS(); };
var n = function (m) { return R.nama.find(function (x) { return x.merk === m; }) || KOSONG_BARIS(); };
var ang = function (x, m) { return x.anggota.find(function (a) { return a.merk === m; }) || KOSONG_BARIS(); };

// ==================== 0 · kotak siap ====================
ok('0: buku contoh: Merek A1 & A2 habis, A3 200 kg, A4 400 kg, Kelas A (stok awal) 50 kg; Merek B1 & B2 habis', buku('Merek A1') === 0 && buku('Merek A2') === 0 && buku('Merek A3') === 200 && buku('Merek A4') === 400 && buku('Merek A0') === 50 && buku('Kelas A') === 50 && buku('Merek B1') === 0 && buku('Merek B2') === 0,
  J([buku('Merek A1'), buku('Merek A2'), buku('Merek A3'), buku('Merek A4'), buku('Kelas A'), buku('Merek B1'), buku('Merek B2')]));
ok('0: bulan acuan Agu · Sep · Okt = 92 hari, bulan depan Desember 2026, hari berjalan 20, cadangan 7 hari', R.nHari === 92 && J(R.bulan.map(function (b) { return b.key; })) === '["2026-08","2026-09","2026-10"]' && R.depan === '2026-12' && R.hariIni === 20 && R.targetHariMin === 7, J([R.nHari, R.bulan, R.depan, R.hariIni]));
ok('0: kelas Merek A4 = tebakan (peta), Merek Tanpa = tanpa kelas pilihan owner, Lepas Jalan = belum dipetakan', J(kmKelasMerk('Merek A4')) === J({ kelas: 'Kelas A', asal: 'tebakan' }) && J(kmKelasMerk('Merek Tanpa')) === J({ kelas: '', asal: 'owner' }) && J(kmKelasMerk('Lepas Jalan')) === J({ kelas: '', asal: '' }));

// ==================== 1 · kelas dengan nama bergantian = kebutuhan bersambung ====================
var A = k('kelas|Kelas A');
ok('1: Kelas A = SATU baris dari 6 nama (A1 Agu, A2 Sep, A3 Okt–Nov, A4 & A0 Nov, Kelas A stok awal): pemakaian 600 / 600 / 600, bulan ini 300, sisa Σ anggota 700 kg',
  ada(A) && J(A.perBulan) === '[600,600,600]' && A.ini === 300 && A.sisa === 700 && A.nAnggota === 6 && J(A.anggotaNama) === J(['Kelas A', 'Merek A0', 'Merek A1', 'Merek A2', 'Merek A3', 'Merek A4']) && A.jenis === 'kelas' && A.merk === 'Kelas A', J(A));
var lA = 1800 / 92; var kurA = lA * 31 + lA * 7 - Math.max(0, 700 - lA * 10);
ok('1: laju kelas = 1.800 ÷ 92 hari (rata-rata, bukan "naik"); beli = butuh 31 hari + cadangan 7 hari − perkiraan sisa 1 Des → 5 karung 250 kg', dekat(A.laju, lA, 1e-9) && A.arah === '' && dekat(A.kurang, kurA, 0.01) && A.karung === Math.ceil(kurA / 50 - 1e-9) && A.karung === 5 && A.kg === 250 && !A.berhenti, J([A.laju, A.kurang, A.karung]));
var KB_ = k('kelas|Kelas B');
ok('1: TANDA CEPAT (owner 16 Des 2026) — Kelas A bulan ini 0,8× laju rencana → tidak menyala; Kelas B 400 kg / 20 hari = 1,53× (1.200 kg / 92 hari) → menyala, tampil 1,5×; baru dihitung sesudah 7 hari',
  A.kaliCepat === 0.8 && A.cepat === false && KB_.cepat === true && KB_.kaliCepat === 1.5 && dekat(KB_.lajuIni / KB_.laju, 20 / (1200 / 92), 1e-9) && SG_CEPAT_KALI === 1.5 && SG_CEPAT_MIN_HARI === 7,
  J([KB_.lajuIni, KB_.laju, KB_.ini, KB_.perBulan, A.kaliCepat]));
ok('1: nama anggota kelas tidak jadi baris sendiri — tidak di daftar, tidak di bagian nama, tidak di "berhenti"', !R.daftar.some(function (x) { return /^Merek A/.test(x.merk); }) && !R.nama.some(function (x) { return /^Merek /.test(x.merk) && x.merk !== 'Merek Tanpa'; }) && !R.berhenti.some(function (x) { return /^Merek A/.test(x.merk); }), J(R.berhenti));

// ==================== 2 · nama yang habis tetap dihitung ====================
var a1 = ang(A, 'Merek A1'), a2 = ang(A, 'Merek A2'), a3 = ang(A, 'Merek A3'), aK = ang(A, 'Kelas A');
ok('2: Merek A1 (bukunya habis sejak Agustus) tetap masuk pemakaian kelas: rincian anggota 600 kg Agustus, "buku habis"', ada(a1) && a1.acuan === 600 && J(a1.perBulan) === '[600,0,0]' && !a1.adaBuku && a1.sisa === 0, J(a1));
ok('2: Merek A2 habis September ikut 600 kg; A3 (Okt + bulan ini) di urutan teratas, bukunya ada 200 kg', ada(a2) && a2.acuan === 600 && !a2.adaBuku && A.anggota[0].merk === 'Merek A3' && a3.acuan === 600 && a3.ini === 200 && a3.adaBuku && a3.sisa === 200, J(A.anggota.map(function (x) { return [x.merk, x.acuan, x.ini, x.sisa]; })));
ok('2: Kelas A sendiri (stok awal 50 kg, tanpa pemakaian) tercantum karena bukunya masih ada; tidak ada anggota diam', ada(aK) && aK.acuan === 0 && aK.adaBuku && A.anggotaDiam === 0 && A.anggota.length === 6);

// ==================== 3 · tebakan ditandai ====================
var a4 = ang(A, 'Merek A4');
ok('3: Merek A4 (kelas TEBAKAN) dipakai di kelas & ditandai; anggota dari owner tidak ditandai; hitungan tebakan = 1', ada(a4) && a4.tebakan && a4.asal === 'tebakan' && a4.ini === 100 && !a3.tebakan && a3.asal === 'owner' && A.tebakan === 1, J([a4, a3]));

// ==================== 4 · patokan harga kelas & sumbernya ====================
var LK = kmHargaLaluKelas('Kelas A'); var P = A.patokan;
ok('4: patokan Kelas A = harga beli terakhir kelas: kedatangan nyata terbaru (10 Nov, Pemasok Contoh B — tanggalnya sama dengan kmHargaLaluKelas) membawa 3 nama sekelas → rata-rata tertimbang kg (500 × 12.500 + 100 × 12.400 + 50 × 12.450) ÷ 650 = Rp12.481/kg; per karung Rp624.050; nama terbesar Merek A4; stok awal 15 Nov BUKAN patokan',
  A.harga === 12481 && P.harga === Math.round((500 * 12500 + 100 * 12400 + 50 * 12450) / 650) && P.tanggal === '2026-11-10' && P.tanggal === LK.tanggal && P.merk === 'Merek A4' && P.pemasok === 'Pemasok Contoh B' && P.karung === 624050 && !P.fondasi && P.nBaris === 3
  && J(P.baris) === J([{ merk: 'Merek A4', kg: 500, harga: 12500 }, { merk: 'Merek A3', kg: 100, harga: 12400 }, { merk: 'Merek A0', kg: 50, harga: 12450 }]), J([P, LK]));
ok('4: naik/turun = rata-rata kedatangan terakhir dibanding kedatangan SEBELUMNYA (1 Okt Rp12.300, satu baris), bukan baris lain di kedatangan yang sama (Merek A3 10 Nov Rp12.400)', P.arah === 'naik' && P.selisih === 181 && P.lalu && P.lalu.tanggal === '2026-10-01' && P.lalu.harga === 12300 && P.lalu.nBaris === 1, J(P));
ok('4: teks patokan menyebut harga/kg, per karung, tanggal, baris yang dirata-rata (nama & kg), pemasok & naiknya', P.teks === 'patokan Rp12.481/kg · Rp624.050/karung — harga beli terakhir 10 Nov · rata-rata 3 baris (Merek A4 500 kg, Merek A3 100 kg, Merek A0 50 kg) · Pemasok Contoh B · ▲ naik Rp181/kg dari kedatangan 1 Okt · Pemasok Contoh A (rata-rata per kedatangan)', P.teks);
ok('4: pemasok lain di sebelahnya (seperti lain[] kmHargaLaluKelas): Pemasok Contoh A Rp12.300 1 Okt Merek A3', P.lain.length === 1 && P.lain[0].pemasok === 'Pemasok Contoh A' && P.lain[0].harga === 12300 && P.lain[0].merk === 'Merek A3' && P.lain[0].nBaris === 1, J(P.lain));
ok('4: rupiah = karung × berat × patokan kelas (5 × 50 × 12.481)', A.rp === 5 * 50 * 12481, A.rp);
ok('4: terakhir datang = 3 baris kedatangan nyata terbaru, kedatangan terbaru dulu, di dalam satu kedatangan kg terbesar dulu (baris pertama = nama terbesar di kedatangan patokan, walau Merek A0 tercatat terakhir)',
  J(A.datangAkhir.map(function (d) { return d.tanggal + ' ' + d.merk + ' ' + d.pemasok + ' ' + d.harga + ' ' + d.kg; })) === J(['2026-11-10 Merek A4 Pemasok Contoh B 12500 500', '2026-11-10 Merek A3 Pemasok Contoh B 12400 100', '2026-11-10 Merek A0 Pemasok Contoh B 12450 50']) && A.datangAkhir[0].merk === P.merk && A.datangAkhir[0].nBaris === 3, J(A.datangAkhir));

// ==================== 5 · berat karung 25 kg ====================
var Bk = k('kelas|Kelas B');
ok('5: Kelas B: berat = yang PALING SERING datang di bulan acuan (2× karung 25 kg, 1× 50 kg) walau kedatangan terakhir 50 kg → 25 kg, disebut "karung 25 kg"', ada(Bk) && Bk.berat === 25 && Bk.beratTeks === 'karung 25 kg', J([Bk.berat, Bk.beratTeks]));
var lB = 1200 / 92; var kurB = lB * 31 + lB * 7;
ok('5: Kelas B: 300/400/500 kg, sisa 0 → kurang dibulatkan ke karung 25 kg = 20 karung 500 kg; rupiah 500 × patokan Rp13.500 (naik Rp200 dari 20 Sep)', J(Bk.perBulan) === '[300,400,500]' && dekat(Bk.kurang, kurB, 0.01) && Bk.karung === Math.ceil(kurB / 25 - 1e-9) && Bk.karung === 20 && Bk.kg === 500 && Bk.rp === 500 * 13500 && Bk.patokan.selisih === 200 && Bk.patokan.lalu.tanggal === '2026-09-20', J(Bk));
ok('5: patokan per karung = harga × 25 kg, disebut di teksnya', Bk.patokan.karung === 13500 * 25 && /^patokan Rp13\.500\/kg · Rp337\.500\/karung 25 kg — harga beli terakhir 25 Okt · Merek B1 · Pemasok Contoh A/.test(Bk.patokan.teks), Bk.patokan.teks);
ok('5: aturan 14 hari SBW-1 TIDAK untuk kelas: stok Kelas B habis 2 Nov & tak ada yang keluar 14 hari, tapi Oktober & bulan ini dipakai → tetap direncanakan', !Bk.berhenti && Bk.sisa === 0 && !Bk.keluarBaru && Bk.ini === 400 && !R.berhenti.some(function (x) { return x.kelas === 'Kelas B'; }));
var C = k('kelas|Kelas C'), C25 = k('kelas|Kelas C|25');
ok('5: buku per ukuran "Kelas C 25 kg" ikut kelas induknya tapi baris SENDIRI berat tetap 25 kg (karung 25 & 50 kg datang & dibeli terpisah); patokan = kedatangan buku ukurannya',
  ada(C) && ada(C25) && C.berat === 50 && C.ukuran === 0 && C25.berat === 25 && C25.ukuran === 25 && C25.kelas === 'Kelas C' && C25.merk === 'Kelas C 25 kg' && J(C25.anggotaNama) === '["Kelas C 25 kg"]' && J(C.anggotaNama) === '["Kelas C"]'
  && C25.harga === 11200 && C.harga === 11000 && C25.karung === 1 && C25.kg === 25 && C.karung === 1 && C.kg === 50 && /Kelas C 25 kg/.test(C25.patokan.sumberTeks), J([C, C25]));

// ==================== 6 · kelas baru bulan ini ====================
var D = k('kelas|Kelas D');
ok('6: Kelas D baru bulan ini (Merek D1 datang 3 Nov) → arah "baru", laju = 200 kg ÷ 20 hari, 4 karung', ada(D) && D.arah === 'baru' && dekat(D.laju, 10, 1e-9) && D.karung === 4 && D.kg === 200 && J(D.perBulan) === '[0,0,0]' && D.harga === 14000, J(D));

// ==================== 7 · nama tanpa kelas: per nama, aturan SBW-1 ====================
ok('7: Lepas Lama (tanpa kelas, bukunya habis 25 Okt, tak ada yang keluar 14 hari) = berhenti dipakai (SBW-1), tidak diramal', !ada(n('Lepas Lama')) && R.berhenti.some(function (x) { return x.merk === 'Lepas Lama' && x.jenis === 'nama'; }), J(R.berhenti.map(function (x) { return x.merk; })));
var LB = n('Lepas Baru'), LJ = n('Lepas Jalan'), MT = n('Merek Tanpa');
ok('7: Lepas Baru (tanpa kelas, baru bulan ini) = arah baru, 6 karung; harga = harga beli terakhir nama itu + tanggal & pemasok', ada(LB) && LB.arah === 'baru' && LB.karung === 6 && LB.harga === 9800 && LB.jenis === 'nama' && LB.patokan.teks === 'Rp9.800/kg — harga beli terakhir 3 Nov · Pemasok Contoh B', J(LB));
ok('7: Merek Tanpa (owner memilih tanpa kelas) per nama, ditandai pilihan owner; Lepas Jalan & Lepas Baru belum dipetakan', ada(MT) && MT.asalKelas === 'owner' && MT.karung === 8 && ada(LJ) && LJ.karung === 1 && J(R.tanpaKelas.belum.slice().sort()) === J(['Lepas Baru', 'Lepas Jalan']) && J(R.tanpaKelas.pilihanOwner) === J(['Merek Tanpa']), J(R.tanpaKelas));

// ==================== 8 · total, kalimat, rumus ====================
ok('8: total = Σ baris kelas + Σ baris nama: 46 karung · 1.775 kg · Rp20.915.250; 5 baris kelas = 4 kelas UNIK (Kelas C 50 kg & Kelas C 25 kg = satu kelas, "1 juga karung 25 kg") + 3 nama; daftar = kelas lalu nama',
  R.total.karung === 46 && R.total.kg === 1775 && R.total.rp === 20915250 && R.total.kelas === 4 && R.total.barisKelas === 5 && R.total.ukuranTeks === '1 juga karung 25 kg' && R.total.nama === 3 && R.total.merek === 8
  && R.total.karung === R.daftar.reduce(function (a, x) { return a + x.karung; }, 0) && J(R.daftar.map(function (x) { return x.jenis; })) === J(['kelas', 'kelas', 'kelas', 'kelas', 'kelas', 'nama', 'nama', 'nama']), J(R.total));
ok('8: kalimat "Rencana beli Desember 2026: 46 karung · 1.775 kg · ±Rp20.915.250 (4 kelas + 3 nama)"', R.kalimat === 'Rencana beli Desember 2026: 46 karung · 1.775 kg · ±Rp20.915.250 (4 kelas + 3 nama)', R.kalimat);
ok('8: rumus menyebut per kelas, nama habis/berganti ikut, sisa Σ anggota, berat karung, harga kelas; aturan 14 hari & karung kembali ke tumpukan tetap; catatan musim tetap',
  /^dihitung per KELAS \(patokan harga\)/.test(R.rumus) && /juga nama yang sudah habis atau berganti/.test(R.rumus) && /jumlah sisa buku anggotanya/.test(R.rumus) && /berat karung yang paling sering datang/.test(R.rumus) && /harga beli terakhir kelas/.test(R.rumus) && /beberapa nama sekelas di kedatangan itu = rata-rata tertimbang kg/.test(R.rumus)
  && /tak ada yang keluar 14 hari/.test(R.rumus) && /karung yang kembali ke tumpukan/.test(R.rumus) && /musim/.test(R.musim) && /Agustus 2027/.test(R.musim), R.rumus);
ok('8: bentuk kembalian lama tetap ada (daftar.merk/karung/kg/rp/perBulan/laju/arah/sisa/butuh, berhenti, total.merek/butuh, bulan, nHari, hariIni, lamaHari, kalimat, rumus, musim)',
  R.daftar.every(function (x) { return typeof x.merk === 'string' && x.karung >= 0 && typeof x.kg === 'number' && typeof x.rp === 'number' && Array.isArray(x.perBulan) && typeof x.laju === 'number' && 'arah' in x && typeof x.sisa === 'number' && typeof x.butuh === 'number'; })
  && Array.isArray(R.berhenti) && typeof R.total.butuh === 'number' && R.lamaHari === 14 && typeof R.namaDepan === 'string');

// ==================== 9 · diingat per hari ====================
var R2 = sgRencanaBeli(new Date('2026-12-05T10:00:00+07:00'));
ok('9: hasil diingat PER HARI: tanggal lain tanpa data baru = rencana Januari 2027 (acuan Sep–Nov), tanggal semula tetap Desember', R2.depan === '2027-01' && J(R2.bulan.map(function (b) { return b.key; })) === '["2026-09","2026-10","2026-11"]' && sgRencanaBeli(KINI).depan === '2026-12', J([R2.depan, R2.bulan]));

// ==================== 10 · bulan yang diarsip tutup buku ====================
__KINI = new Date('2027-03-10T10:00:00+07:00').getTime();
pasok('tutupBukuAcara', [{ id: 't2026', tahun: 2026, status: 'terkunci' }]);
pasok('batchMasuk', JSON.parse(J(GK.batchMasuk)).concat([{ id: 900, tanggal: '2026-12-31', jam: '23:59', pemasok: 'TUTUP BUKU 2026', tutupBuku: true, tahunDari: 2026, caraBayar: 'Tunai', biayaBongkar: 0, merkList: [] }]));
pasok('penjualan', JSON.parse(J(GK.penjualan)).concat([JUAL0('t1', '2027-01-10', 'Merek A4', 150), JUAL0('t2', '2027-01-20', 'Merek A3', 50), JUAL0('t3', '2027-02-10', 'Merek A4', 150)]));
var RA = sgRencanaBeli(new Date('2027-03-10T10:00:00+07:00')); var AA = RA.kelas.find(function (x) { return x.kunci === 'kelas|Kelas A'; }) || null;
ok('10: 10 Mar 2027 sesudah 2026 diarsip tutup buku: Desember 2026 dilewati & disebut, acuan Januari & Februari 2027 saja; Kelas A = 200 / 150 kg', J(RA.bulan.map(function (b) { return b.key; })) === '["2027-01","2027-02"]' && J(RA.diarsip) === '["2026-12"]' && RA.nHari === 59
  && /^Desember 2026 sudah diarsip tutup buku — tidak ikut dihitung · dihitung per KELAS/.test(RA.rumus) && !!AA && J(AA.perBulan) === '[200,150]', J([RA.bulan, RA.diarsip, RA.rumus.slice(0, 120), AA && AA.perBulan]));
__KINI = new Date(__KINI_TEKS).getTime(); pulih();
ok('10: data contoh dikembalikan (rencana kembali seperti semula)', J(sgRencanaBeli(KINI).total) === J(R.total));
// ==================== owner 16 Des 2026 · TANDA "bulan ini lebih cepat" (≥ 1,5× laju rencana, sesudah 7 hari berjalan) ====================
pasok('penjualan', JSON.parse(J(GK.penjualan)).concat([JUAL0('c1', '2026-11-12', 'Merek A4', 400)])); var RC = sgRencanaBeli(KINI); var AC = RC.kelas.find(function (x) { return x.kunci === 'kelas|Kelas A'; }) || KOSONG_BARIS();
ok('11c: tanda MENYALA — Kelas A bulan ini 700 kg / 20 hari = 35 kg/hari = 1,8× laju rencana; laju rencana (dan jumlah karung) tetap dari rata-rata 3 bulan', AC.cepat === true && AC.kaliCepat === 1.8 && dekat(AC.laju, 1800 / 92, 1e-9) && AC.arah === '', J([AC.kaliCepat, AC.cepat, AC.laju, AC.arah]));
pasok('penjualan', JSON.parse(J(GK.penjualan)).concat([JUAL0('c2', '2026-11-03', 'Merek A4', 400)])); var RD = sgRencanaBeli(new Date('2026-11-05T10:00:00+07:00')); var AD = RD.kelas.find(function (x) { return x.kunci === 'kelas|Kelas A'; }) || KOSONG_BARIS();
ok('11c: baru 5 hari berjalan (< 7) → tanda tidak dihitung walau ada penjualan besar di awal bulan', ada(AD) && AD.kaliCepat === 0 && AD.cepat === false, J([AD.kaliCepat, AD.cepat]));
var DC = RC.kelas.find(function (x) { return x.arah === 'baru'; }) || KOSONG_BARIS();
ok('11c: kelas BARU (arah baru) tidak diberi tanda — lajunya memang laju bulan ini', ada(DC) && DC.cepat === false && DC.kaliCepat === 0, J([DC.kunci, DC.kaliCepat]));
pasok('penjualan', JSON.parse(J(GK.penjualan)).concat([JUAL0('c3', '2026-11-12', 'Merek A4', 270)])); var RE = sgRencanaBeli(KINI); var AE = RE.kelas.find(function (x) { return x.kunci === 'kelas|Kelas A'; }) || KOSONG_BARIS();
ok('11c: 570 kg / 20 hari = 1,46× → TIDAK menyala walau tampilan dibulatkan 1,5× (dibandingkan angka mentah)', AE.kaliCepat === 1.5 && AE.cepat === false, J([AE.kaliCepat, AE.cepat, AE.ini]));
pulih();

// ==================== 11 · KOTAK2: satu kedatangan membawa beberapa nama sekelas berharga beda (temuan peninjau 9 Des) ====================
muatKotak(GK2); var R11 = sgRencanaBeli(KINI); var k11 = function (kunci) { return R11.kelas.find(function (x) { return x.kunci === kunci; }) || KOSONG_BARIS(); };
var Pp = k11('kelas|Kelas P'), PP = Pp.patokan || {}; var rata18 = Math.round((300 * 12400 + 50 * 12100) / 350), rata1 = Math.round((300 * 12000 + 50 * 12600) / 350);
ok('11: kedatangan 18 Nov membawa Merek P1 300 kg Rp12.400 & Merek P2 50 kg Rp12.100 → patokan = rata-rata tertimbang kg Rp12.357 (bukan baris pilihan abjad Merek P2 Rp12.100); nama terbesar Merek P1',
  ada(Pp) && rata18 === 12357 && Pp.harga === rata18 && PP.merk === 'Merek P1' && PP.nBaris === 2 && PP.tanggal === '2026-11-18' && PP.pemasok === 'Pemasok Contoh B', J(PP));
ok('11: naik/turun = rata-rata 18 Nov dibanding rata-rata kedatangan 1 Nov (P1 300 kg Rp12.000 + P3 50 kg Rp12.600 = Rp12.086) → ▲ naik Rp271 (dulu "▼ turun Rp500": Merek P2 dibanding Merek P3)',
  rata1 === 12086 && PP.arah === 'naik' && PP.selisih === 271 && !!PP.lalu && PP.lalu.harga === rata1 && PP.lalu.tanggal === '2026-11-01' && PP.lalu.nBaris === 2, J(PP));
ok('11: teks patokan menyebut kedua baris yang dirata-rata & "rata-rata per kedatangan"; pemasok lain = rata-rata kedatangan 1 Nov', PP.teks === 'patokan Rp12.357/kg · Rp617.850/karung — harga beli terakhir 18 Nov · rata-rata 2 baris (Merek P1 300 kg, Merek P2 50 kg) · Pemasok Contoh B · ▲ naik Rp271/kg dari kedatangan 1 Nov · Pemasok Contoh A (rata-rata per kedatangan)'
  && (PP.lain || []).length === 1 && PP.lain[0].harga === rata1 && PP.lain[0].nBaris === 2 && PP.lain[0].merk === 'Merek P1', PP.teks);
ok('11: rupiah kelas = karung × 50 × rata-rata (11 karung × 50 × 12.357), bukan × harga baris terkecil', Pp.karung === 11 && Pp.rp === 11 * 50 * 12357, J([Pp.karung, Pp.rp]));
var Q = k11('kelas|Kelas Q'); var q25 = ang(Q, 'Kelas Q 25 kg');
ok('11: buku "Kelas Q 25 kg" yang sudah DIGABUNG balik ke induk (1 Sep) ikut baris Kelas Q: pemakaian 800 / 800 / 800 bersambung (Agustus 300 + 500 dari buku ukurannya), tidak ada baris "Kelas Q 25 kg" sendiri maupun di "berhenti"',
  ada(Q) && J(Q.perBulan) === '[800,800,800]' && Q.ini === 200 && Q.sisa === 500 && J(Q.anggotaNama) === J(['Kelas Q', 'Kelas Q 25 kg']) && !R11.kelas.some(function (x) { return x.kunci === 'kelas|Kelas Q|25'; })
  && !R11.berhenti.some(function (x) { return /Kelas Q/.test(x.merk); }), J([Q.perBulan, Q.anggotaNama, R11.kelas.map(function (x) { return x.kunci; }), R11.berhenti.map(function (x) { return x.merk; })]));
ok('11: rincian Kelas Q: anggota "Kelas Q 25 kg" 500 kg Agustus, buku habis, ditandai sudah digabung ke Kelas Q; berat karung & patokan tetap dari kedatangan buku induk (50 kg, Rp11.000, 1 baris)',
  ada(q25) && q25.acuan === 500 && q25.digabungKe === 'Kelas Q' && !q25.adaBuku && Q.berat === 50 && Q.harga === 11000 && Q.patokan.nBaris === 1, J([q25, Q.berat, Q.harga, Q.patokan.nBaris]));
var lQ = 2400 / 92; var kurQ = lQ * 31 + lQ * 7 - (500 - lQ * 10);
ok('11: laju Kelas Q = 2.400 ÷ 92 hari (dulu 1.900 ÷ 92: Agustus kehilangan 500 kg) → 16 karung', dekat(Q.laju, lQ, 1e-9) && Q.karung === Math.ceil(kurQ / 50 - 1e-9) && Q.karung === 16, J([Q.laju, Q.karung]));
var LG = R11.nama.find(function (x) { return x.merk === 'Lepas Gabung'; }) || KOSONG_BARIS();
ok('11: nama TANPA kelas: buku "Lepas Gabung 25 kg" yang digabung 2 Sep ikut baris nama induknya (300 / 300 / 300, sisa Σ 300 kg → 4 karung), bukan baris sendiri / "berhenti"',
  ada(LG) && J(LG.perBulan) === '[300,300,300]' && LG.sisa === 300 && J(LG.gabung) === '["Lepas Gabung 25 kg"]' && LG.karung === 4 && !R11.nama.some(function (x) { return x.merk === 'Lepas Gabung 25 kg'; })
  && !R11.berhenti.some(function (x) { return x.merk === 'Lepas Gabung 25 kg'; }), J([LG, R11.berhenti.map(function (x) { return x.merk; })]));
var LU = R11.nama.find(function (x) { return x.merk === 'Lepas Ukur 25 kg'; }) || KOSONG_BARIS(); var lLU = 600 / 92; var kurLU = lLU * 31 + lLU * 7;
ok('11: nama TANPA kelas berupa buku per ukuran "Lepas Ukur 25 kg" dibulatkan dengan karung 25 kg: 10 karung × 25 kg (dulu 5 "karung" × 50 kg — separuh karung yang dipesan), disebut "karung 25 kg"; rupiah 250 kg × Rp9.100',
  ada(LU) && LU.berat === 25 && LU.ukuran === 25 && LU.beratTeks === 'karung 25 kg' && dekat(LU.kurang, kurLU, 0.01) && LU.karung === Math.ceil(kurLU / 25 - 1e-9) && LU.karung === 10 && LU.kg === 250 && LU.rp === 250 * 9100, J(LU));
ok('11: kelas buku ukuran tanpa kelas dipilih lewat INDUKNYA (petakanKe = Lepas Ukur); nama biasa ke dirinya sendiri', LU.petakanKe === 'Lepas Ukur' && LG.petakanKe === 'Lepas Gabung', J([LU.petakanKe, LG.petakanKe]));
var E = R11.berhenti.find(function (x) { return x.kunci === 'kelas|Kelas E'; }) || KOSONG_BARIS();
ok('11: Kelas E hanya dipakai Agustus–September (Oktober & bulan ini kosong) = KELAS berhenti dipakai: ada di "berhenti" berjenis kelas, tidak diramal (tidak di daftar kelas, tidak masuk total)',
  ada(E) && E.jenis === 'kelas' && E.berhenti && J(E.perBulan) === '[300,300,0]' && E.ini === 0 && E.karung === 0 && !R11.kelas.some(function (x) { return x.kelas === 'Kelas E'; }) && !R11.daftar.some(function (x) { return x.kelas === 'Kelas E'; }),
  J([E, R11.kelas.map(function (x) { return x.kunci; })]));
var Rr = k11('kelas|Kelas R');
ok('11: Kelas R: kedatangan terakhir (5 Nov Rp12.800) lebih murah dari kedatangan sebelumnya (1 Agu Rp13.000) → "▼ turun Rp200/kg dari kedatangan 1 Agu · Pemasok Contoh A"; Merek R2 (dipakai Juli, buku habis) = 1 anggota diam',
  ada(Rr) && Rr.harga === 12800 && Rr.patokan.arah === 'turun' && Rr.patokan.selisih === -200 && Rr.patokan.ubahTeks === '▼ turun Rp200/kg dari kedatangan 1 Agu · Pemasok Contoh A' && Rr.nAnggota === 2 && Rr.anggotaDiam === 1
  && Rr.anggota.length === 1 && Rr.anggota[0].merk === 'Merek R1' && Rr.karung === 2, J(Rr));
var Ss = k11('kelas|Kelas S'), S25 = k11('kelas|Kelas S|25');
ok('11: Kelas S stoknya cukup (tetap di daftar kelas, 0 karung); buku "Merek S1 25 kg" lahir dari pisah stok TANPA kedatangan sendiri → baris "Kelas S 25 kg" berpatokan harga kelas induknya (Rp10.000, disebut "(harga kelas Kelas S)"), 8 karung 25 kg',
  ada(Ss) && Ss.karung === 0 && ada(S25) && S25.merk === 'Kelas S 25 kg' && S25.ukuran === 25 && S25.harga === 10000 && /\(harga kelas Kelas S\)$/.test(S25.patokan.sumberTeks) && S25.karung === 8 && S25.rp === 8 * 25 * 10000 && S25.datangAkhir.length === 0,
  J([Ss.karung, S25.patokan, S25.karung]));
var Tt = k11('kelas|Kelas T');
ok('11: Kelas T hanya punya stok awal (tanpa kedatangan nyata) → patokan = harga stok awal Rp9.999, disebut "harga stok awal 15 Jul · Kelas T — kelas ini belum punya kedatangan nyata" (bukan Rp0)',
  ada(Tt) && Tt.harga === 9999 && Tt.patokan.fondasi && !Tt.patokan.saldoPembuka && Tt.patokan.sumberTeks === 'harga stok awal 15 Jul · Kelas T — kelas ini belum punya kedatangan nyata' && Tt.karung === 8 && Tt.rp === 8 * 50 * 9999, J(Tt.patokan));
pulih();
ok('11: KOTAK dikembalikan sesudah KOTAK2', J(sgRencanaBeli(KINI).total) === J(R.total));

// ==================== 12 · sesudah tutup buku: tanpa kedatangan nyata tahun ini → modal saldo pembuka, disebut BUKAN harga beli (temuan peninjau 9 Des) ====================
// catatan 2026 tidak dimuat lagi (diarsip): yang ada hanya baris saldo pembuka (hargaPerKg = modal rata-rata buku, termasuk bongkar) & catatan 2027
__KINI = new Date('2027-02-10T10:00:00+07:00').getTime(); muatKotak({}); pasok('tutupBukuAcara', [{ id: 't2026', tahun: 2026, status: 'terkunci' }]);
['wadahLiteran', 'aturanToko', 'pengaturan'].forEach(function (n) { pasok(n, JSON.parse(J(GK[n]))); });
pasok('batchMasuk', [{ id: 900, tanggal: '2027-01-01', jam: '00:00', pemasok: 'TUTUP BUKU 2026', tutupBuku: true, stokAwal: true, tahunDari: 2026, caraBayar: 'Tunai', biayaBongkar: 0, merkList: [
  { id: '1', merk: 'Merek A4', satuan: 'karung', beratKarung: 50, jumlahKarung: 8, totalKg: 400, hargaPerKg: 12345, subtotalHarga: 400 * 12345 }, { id: '2', merk: 'Merek A3', satuan: 'karung', beratKarung: 50, jumlahKarung: 4, totalKg: 200, hargaPerKg: 12345, subtotalHarga: 200 * 12345 },
  { id: '3', merk: 'Lepas Jalan', satuan: 'karung', beratKarung: 50, jumlahKarung: 2, totalKg: 100, hargaPerKg: 9600, subtotalHarga: 100 * 9600 }] }]);
pasok('penjualan', [JUAL0('t1', '2027-01-10', 'Merek A4', 150), JUAL0('t2', '2027-01-20', 'Merek A3', 50), JUAL0('t3', '2027-02-05', 'Merek A4', 150), JUAL0('t4', '2027-01-15', 'Lepas Jalan', 60)]);
var R12 = sgRencanaBeli(new Date(__KINI)); var A12 = R12.kelas.find(function (x) { return x.kunci === 'kelas|Kelas A'; }) || KOSONG_BARIS(); var LJ12 = R12.nama.find(function (x) { return x.merk === 'Lepas Jalan'; }) || KOSONG_BARIS();
ok('12: kelas tanpa kedatangan 2027 (10 Feb 2027, 2026 diarsip): patokan = MODAL saldo pembuka 1 Jan, disebut "bukan harga beli: kedatangan 2026 sudah diarsip tutup buku" — bukan "harga TUTUP BUKU … belum punya kedatangan nyata"',
  ada(A12) && A12.harga === 12345 && A12.patokan.fondasi && A12.patokan.saldoPembuka && A12.patokan.teks === 'patokan Rp12.345/kg · Rp617.250/karung — modal saldo pembuka 1 Jan · rata-rata 2 baris (Merek A4 400 kg, Merek A3 200 kg) — bukan harga beli: kedatangan 2026 sudah diarsip tutup buku', A12.patokan && A12.patokan.teks);
ok('12: nama tanpa kelas yang sama keadaannya: "modal saldo pembuka 1 Jan — bukan harga beli" (dulu "harga beli terakhir 1 Jan · TUTUP BUKU 2026 (stok awal / saldo pembuka)")',
  ada(LJ12) && LJ12.harga === 9600 && LJ12.patokan.saldoPembuka && LJ12.patokan.teks === 'Rp9.600/kg — modal saldo pembuka 1 Jan — bukan harga beli: kedatangan 2026 sudah diarsip tutup buku', LJ12.patokan && LJ12.patokan.teks);
ok('12: rumus menyebut modal saldo pembuka / harga stok awal bila tanpa kedatangan nyata', /harga stok awal \/ modal saldo pembuka — disebut, bukan harga beli/.test(R12.rumus), R12.rumus.slice(-300));
__KINI = new Date(__KINI_TEKS).getTime(); pulih();
ok('12: KOTAK dikembalikan', J(sgRencanaBeli(KINI).total) === J(R.total));

// ==================== 13 · hemat hitung (temuan peninjau 9 Des: hitungan rencana ±4–7× lebih berat, riwayatModal tiap anggota dibaca 3×) ====================
// Dihitung ulang sesudah versi data naik (seperti sesudah tiap nota); buku stok, gerak & daftar barang (dipakai bersama layar lain) dihangatkan dulu.
var hit = { rm: 0, kh: 0, kr: 0, ka: 0, hpp: 0 };
var bungkus = function (asli, k) { return function () { hit[k] += 1; return asli.apply(null, arguments); }; };
riwayatModal = bungkus(riwayatModal, 'rm'); kmHargaLaluKelas = bungkus(kmHargaLaluKelas, 'kh'); kmRiwayatKelas = bungkus(kmRiwayatKelas, 'kr'); kmAnggota = bungkus(kmAnggota, 'ka');
hitungHppMerkDalamBatch = bungkus(hitungHppMerkDalamBatch, 'hpp');
pasok('pengaturan', JSON.parse(J(GK.pengaturan))); ingatStokKarung(); sgGerak(R.hari); daftarBarang();
var nBuku = Object.keys(stokMerekSaja(ingatStokKarung())).length; var nBatch = ambilSemuaBatch().length; Object.keys(hit).forEach(function (x) { hit[x] = 0; });
var R13 = sgRencanaBeli(KINI);
ok('13: sesudah versi data naik, rencana TIDAK lagi membaca riwayat kelas lewat kmHargaLaluKelas / kmRiwayatKelas / kmAnggota; riwayatModal paling banyak SEKALI per buku; seluruh kedatangan dihitung SATU lintasan (hitungHppMerkDalamBatch ≤ jumlah kedatangan, bukan × jumlah nama)',
  J(R13.total) === J(R.total) && hit.kh === 0 && hit.kr === 0 && hit.ka === 0 && hit.rm > 0 && hit.rm <= nBuku && hit.hpp <= nBatch, J([hit, nBuku, nBatch]));

print(J({ lulus: lulus, gagal: gagal }));
})();
"""

PEMBANTU_JS = r"""
function JUAL0(id, tgl, merk, kg) { return { id: id, tanggal: tgl, jam: '09:00', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'karung', merkSumber: merk, beratKarungAcuan: 50, jumlahKarung: kg / 50, totalKg: kg, hargaTotal: kg * 14000, hppTotalSaatJual: kg * 12000, grupNota: 'g' + id }; }
"""

# ---------------------------------------------------------------- LAYAR: harga.js ASLI (modul_es) di lingkungan jsc uji_layar_mulus
LAYAR = r"""
__KINI = new __DateAsli(JAM).getTime();
var DOMM = __E['baru/js/inti/dom.js'], GR = __E['baru/js/inti/gerak.js'], D = __E['baru/js/data/toko.js'];
DOMM.pasang = function (akar, isi) { var s = isi && isi.__mentah ? isi.html : String(isi || ''); akar.__html = s; akar.__ids = {}; akar.firstElementChild = s ? {} : null; };
DOMM.delegasi = function (akar, p) { akar.__aksi = p; };
GR.gulirkan = function () {}; GR.sekali = function () {}; GR.terbangkan = function () {};
__sambungSemua();
__E['baru/js/inti/kunci.js'].setelKunci(false);
Object.keys(KOTAK).forEach(function (n) { D.pasok(n, KOTAK[n]); }); KOSONG_RK.forEach(function (n) { if (!KOTAK[n]) D.pasok(n, []); });
D.setelSumber('firestore', '');
var J = JSON.stringify, H = { cek: [] };
function ok(nama, syarat, ket) { H.cek.push({ nama: nama, ok: !!syarat, ket: syarat ? '' : String(ket === undefined ? '' : (typeof ket === 'string' ? ket : J(ket))).slice(0, 600) }); }
var AKUN = { jenis: 'owner', peran: 'owner', nama: 'Owner', uid: 'u-owner', email: 'owner@contoh.invalid' };
var __versi = 0; D.dengarkan(function () { __versi += 1; });
var opsi = { akun: function () { return AKUN; }, gantiMode: function () {}, mode: function () { return 'gelap'; }, sekarang: function () { return null; }, statusRingkas: function () { return 'OWNER'; },
  pindah: function () {}, keTujuan: function () {}, versiData: function () { return __versi; }, keranjangJual: function () { return { keranjang: [], antrean: [], aktifId: null, sekarang: null }; },
  bukaHarga: function () {}, bukaStok: function () {}, bukaPelanggan: function () {}, bukaUang: function () {}, bukaLaporan: function () {}, bukaJual: function () {},
  periksaSambungan: function () { return Promise.resolve(true); }, setelLokasi: function () {}, namaiPerangkat: function () {}, antreLokal: function () { return { belum: [], ditolak: [] }; },
  buangDitolak: function () {}, tulisUlangDitolak: function () {}, statusTeks: function () { return ''; }, statusAwas: function () { return false; }, pemegang: function () { return null; },
  lokal: function () { return { antre: [], menunggu: 0, idPerangkat: 'p-mac', namaPerangkat: 'Mac', pemegang: null, offline: false, antreLokal: { belum: [], ditolak: [] }, parkir: [] }; } };
function __tuntas() { __kurasMikro(); __bingkai(); __kurasMikro(); }
function __sisa() { for (var i = 0; i < 200 && (__raf.length || __timer.length); i++) { if (__raf.length) __bingkai(); else { __jam += 100; __jalanTimer(__jam); } } }
var a = new __El('main'); var L = __E['baru/js/layar/harga.js'].pasangLayarHarga(a, opsi); L.tampilkan(true); __tuntas(); __sisa();
var s = function () { return L.keadaan.baca(); }; var setel = function (p) { L.keadaan.setel(p); __tuntas(); }; var klik = function (nama, ds) { var r = a.__aksi[nama](ds || {}); __tuntas(); __sisa(); return r; };
// potongan HTML kartu Rencana beli (sampai div penutupnya)
var kartu = function () { var t = a.__html || ''; var i = t.indexOf('<div class="kartu" data-k="rencana-bulan"'); if (i < 0) return ''; var d = 0, j = i;
  while (j < t.length) { if (t.substr(j, 4) === '<div') d++; else if (t.substr(j, 6) === '</div>') { d--; if (d === 0) return t.slice(i, j + 6); } j++; } return t.slice(i); };
var ada = function (t, x) { return t.indexOf(x) >= 0; };

setel({ keluarga: 'belanja', rbBuka: false });
var K0 = kartu();
ok('layar: kartu Rencana beli Desember 2026 tergambar di Harga › Belanja dengan kalimat "(4 kelas + 3 nama)" & catatan musim; rincian per kelas DILIPAT bawaan ("lihat per kelas ›")',
  ada(K0, 'Rencana beli Desember 2026: 46 karung · 1.775 kg · ±Rp20.915.250 (4 kelas + 3 nama)') && ada(K0, 'Dihitung per kelas (patokan harga)') && ada(K0, 'data-k="rb-musim"') && ada(K0, 'lihat per kelas ›') && !ada(K0, 'data-k="rbk-'), K0.slice(0, 600));
klik('rbBuka'); var K1 = kartu();
ok('layar: dibuka → judul "4 kelas perlu dibeli (1 juga karung 25 kg)" (kelas unik, bukan 5 baris), baris per kelas dengan karung, nama kelas, jumlah nama, pemakaian, patokan harga & sumbernya; rupiah ±; urut kg terbesar (Kelas B dulu)',
  ada(K1, 'Per kelas · 4 kelas perlu dibeli (1 juga karung 25 kg) — ketuk untuk rincian') && ada(K1, 'data-k="rbk-kelas|Kelas A"') && ada(K1, 'data-k="rbk-kelas|Kelas C|25"') && ada(K1, 'data-aksi="rbKelas" data-kunci="kelas|Kelas A"') && ada(K1, '<b>Kelas A</b>') && ada(K1, '› 6 nama')
  && ada(K1, 'patokan Rp12.481/kg · Rp624.050/karung — harga beli terakhir 10 Nov · rata-rata 3 baris (Merek A4 500 kg, Merek A3 100 kg, Merek A0 50 kg) · Pemasok Contoh B · ▲ naik Rp181/kg dari kedatangan 1 Okt · Pemasok Contoh A (rata-rata per kedatangan)') && ada(K1, '±Rp3.120.250')
  && ada(K1, 'pakai 600 / 600 / 600 kg · sisa 700 kg → 1 Desember ±504 kg · cadangan 7 hari 137 kg') && K1.indexOf('rbk-kelas|Kelas B"') < K1.indexOf('rbk-kelas|Kelas A"'), K1.slice(0, 1500));
ok('layar: berat bukan 50 kg disebut di baris (Kelas B "20 krg · 25 kg", buku ukuran "karung 25 kg"); pita kg tumbuh tiap baris', ada(K1, '20 krg · 25 kg') && ada(K1, '<span class="ket">karung 25 kg</span>') && ada(K1, 'data-k="rbp-kelas|Kelas B"') && ada(K1, 'class="hg-pita-hari"'));
ok('layar: bagian "Belum punya kelas · dihitung per nama (3)" + baris nama (pilih kelas ›, tanpa kelas pilihan owner) + tombol ke Katalog › Kelas mutu; berhenti disebut',
  ada(K1, 'Belum punya kelas · dihitung per nama (3)') && ada(K1, 'data-aksi="rbPetakan" data-merk="Lepas Baru">pilih kelas ›') && ada(K1, 'data-merk="Merek Tanpa">tanpa kelas (pilihan owner) — ubah ›')
  && ada(K1, 'Rp9.800/kg — harga beli terakhir 3 Nov · Pemasok Contoh B') && ada(K1, 'data-aksi="rbKeKelas"') && ada(K1, 'Petakan kelasnya di Katalog › Kelas mutu ›') && ada(K1, 'tak ada yang keluar 14 hari terakhir') && ada(K1, 'Lepas Lama'), K1.slice(-2500));
ok('layar: rincian satu kelas belum terbuka', !ada(K1, 'data-k="rbr-'));
D.pasok('penjualan', KOTAK.penjualan.concat([{ id: 'c1', tanggal: '2026-11-12', jam: '09:00', caraBayar: 'Tunai', namaPelanggan: '', jenis: 'karung', merkSumber: 'Merek A4', beratKarungAcuan: 50, jumlahKarung: 8, totalKg: 400, hargaTotal: 5600000, hppTotalSaatJual: 4800000, grupNota: 'gc1' }])); __tuntas(); __sisa(); var KC = kartu();
ok('layar: tanda "Bulan ini lebih cepat" di baris Kelas A (owner 16 Des 2026) — angka bulan ini, hari berjalan, kali laju, jumlah karung belum ikut naik', ada(KC, 'data-k="rbc-kelas|Kelas A"') && ada(KC, '▲ Bulan ini lebih cepat: pakai 700 kg dalam 20 hari = 1,8× laju rencana — jumlah karung di atas belum ikut naik') && !ada(K1, 'data-k="rbc-kelas|Kelas A"') && ada(K1, 'data-k="rbc-kelas|Kelas B"'), J(K1.match(/data-k="rbc-[^"]*"/g)));
D.pasok('penjualan', KOTAK.penjualan); __tuntas(); __sisa();
klik('rbKelas', { kunci: 'kelas|Kelas A' }); var K2 = kartu();
ok('layar: ketuk baris Kelas A → rincian: anggota yang dipakai (kg acuan & bulan ini), buku ada / habis, TEBAKAN ditandai, terakhir datang (merek & pemasok), pemasok lain',
  s().rbKelas === 'kelas|Kelas A' && ada(K2, 'data-k="rbr-kelas|Kelas A"') && ada(K2, 'class="rb-kelas buka"') && ada(K2, '▾ 6 nama') && ada(K2, 'Dipakai Agustus, September, Oktober & bulan ini · 6 nama di kelas ini')
  && ada(K2, 'data-k="rba-Merek A1"') && ada(K2, 'buku habis') && ada(K2, 'buku 200 kg') && ada(K2, 'Merek A4<span class="hg-cap ">tebakan</span>') && ada(K2, '"tebakan" = kelasnya ditebak')
  && ada(K2, 'Terakhir datang — biasanya beli ini di harga itu') && ada(K2, '10 Nov · <b>Merek A4</b> · Pemasok Contoh B · Rp12.500/kg') && ada(K2, 'Pemasok lain: Pemasok Contoh A Rp12.300/kg (1 Okt · Merek A3)'), K2.slice(K2.indexOf('rbr-'), K2.indexOf('rbr-') + 2500));
ok('layar: hanya satu rincian terbuka (Kelas B tetap terlipat)', !ada(K2, 'data-k="rbr-kelas|Kelas B"') && (K2.match(/data-k="rbr-kelas/g) || []).length === 1);
klik('rbKelas', { kunci: 'kelas|Kelas A' });
ok('layar: ketuk lagi → terlipat', s().rbKelas === '' && !ada(kartu(), 'data-k="rbr-'));
// dilipat BAWAAN tiap kali dibuka lagi (temuan peninjau 9 Des): baris yang terakhir diketuk tidak langsung terbuka sesudah "tutup rincian" / pindah keluarga / ke Kelas mutu
var bukaA = function () { setel({ rbKelas: '' }); klik('rbKelas', { kunci: 'kelas|Kelas A' }); return s().rbKelas === 'kelas|Kelas A'; };   // tiap cek mulai dari baris Kelas A TERBUKA
ok('layar: (persiapan) ketuk baris Kelas A membukanya', bukaA()); klik('rbBuka'); klik('rbBuka');
ok('layar: baris Kelas A dibuka, "tutup rincian", lalu "lihat per kelas ›" lagi → semua baris kelas terlipat', s().rbBuka === true && s().rbKelas === '' && ada(kartu(), 'data-k="rbk-kelas|Kelas A"') && !ada(kartu(), 'data-k="rbr-'), [s().rbBuka, s().rbKelas]);
bukaA(); klik('keluarga', { nama: 'katalog' }); klik('keluarga', { nama: 'belanja' });
ok('layar: baris dibuka, pindah ke Katalog lalu kembali ke Belanja → terlipat', s().keluarga === 'belanja' && s().rbKelas === '' && !ada(kartu(), 'data-k="rbr-'), [s().keluarga, s().rbKelas]);
bukaA(); klik('rbKeKelas');
ok('layar: "Petakan kelasnya" → Harga › Katalog dengan daftar Kelas mutu terbuka; baris kelas yang terbuka ikut dilipat', s().keluarga === 'katalog' && s().kmDaftar === true && s().rbKelas === '' && ada(a.__html, 'data-k="km-daftar"') && localStorage.getItem('miqbal_baru_harga_keluarga') === 'katalog', [s().keluarga, s().kmDaftar, s().rbKelas]);
setel({ keluarga: 'belanja', kmDaftar: false }); bukaA(); klik('rbPetakan', { merk: 'Lepas Baru' });
ok('layar: "pilih kelas ›" satu nama → Katalog dengan lembar Kelas mutu nama itu; baris kelas yang terbuka ikut dilipat', s().keluarga === 'katalog' && s().kmUbah === 'Lepas Baru' && s().rbKelas === '' && ada(a.__html, 'data-k="km-ubah"') && ada(a.__html, 'Kelas mutu · Lepas Baru'), [s().keluarga, s().kmUbah, s().rbKelas]);
// saklar Animasi (owner 4 Des): gulir ke daftar Kelas mutu halus bila animasi nyala, langsung bila saklar perangkat ini MATI (kurangiGerak) — tiruan scrollIntoView merekam caranya
var gulir = []; var qsAsli = a.querySelector;
a.querySelector = function (sel) { return sel === '[data-k="km-daftar"]' ? { scrollIntoView: function (o) { gulir.push(o && o.behavior); } } : qsAsli.call(this, sel); };
localStorage.removeItem('miqbal_tanpa_gerak'); setel({ keluarga: 'belanja', kmDaftar: false, kmUbah: null }); klik('rbKeKelas');
localStorage.setItem('miqbal_tanpa_gerak', '1'); setel({ keluarga: 'belanja', kmDaftar: false }); klik('rbKeKelas'); localStorage.removeItem('miqbal_tanpa_gerak'); a.querySelector = qsAsli;
ok('layar: "Petakan kelasnya" menggulir ke daftar Kelas mutu — halus ("smooth") bila Animasi nyala, langsung ("auto") bila saklar Animasi perangkat ini mati', J(gulir) === '["smooth","auto"]', gulir);
// ---- KOTAK2 (kasus temuan peninjau 9 Des): koleksi KOTAK diganti isinya, kartu digambar ulang
var muatKotak = function (K) { Object.keys(KOTAK).concat(Object.keys(K)).forEach(function (n) { D.pasok(n, JSON.parse(J(K[n] || []))); }); };
muatKotak(KOTAK2); setel({ keluarga: 'belanja', rbBuka: true, rbKelas: '', kmUbah: null, kmDaftar: false }); __sisa(); var K5 = kartu();
ok('layar KOTAK2: baris Kelas P menyebut rata-rata 2 baris kedatangan 18 Nov & naik dibanding rata-rata kedatangan 1 Nov',
  ada(K5, 'patokan Rp12.357/kg · Rp617.850/karung — harga beli terakhir 18 Nov · rata-rata 2 baris (Merek P1 300 kg, Merek P2 50 kg) · Pemasok Contoh B · ▲ naik Rp271/kg dari kedatangan 1 Nov · Pemasok Contoh A (rata-rata per kedatangan)'), K5.slice(0, 2500));
klik('rbKelas', { kunci: 'kelas|Kelas P' }); var K6 = kartu();
ok('layar KOTAK2: rincian Kelas P — pemasok lain = rata-rata kedatangan 1 Nov (2 baris, terbanyak Merek P1); terakhir datang kg terbesar dulu',
  ada(K6, 'Pemasok lain: Pemasok Contoh A Rp12.086/kg (1 Nov · rata-rata 2 baris, terbanyak Merek P1)') && K6.indexOf('18 Nov · <b>Merek P1</b>') >= 0 && K6.indexOf('18 Nov · <b>Merek P1</b>') < K6.indexOf('18 Nov · <b>Merek P2</b>'), K6.slice(K6.indexOf('rbr-'), K6.indexOf('rbr-') + 2500));
klik('rbKelas', { kunci: 'kelas|Kelas Q' }); var K7 = kartu();
ok('layar KOTAK2: buku ukuran yang sudah digabung tidak jadi baris sendiri; rincian Kelas Q menandai "sudah digabung ke Kelas Q"; baris nama Lepas Gabung "termasuk … (sudah digabung)"',
  ada(K7, 'data-k="rbk-kelas|Kelas Q"') && !ada(K7, 'rbk-kelas|Kelas Q|25') && ada(K7, 'data-k="rba-Kelas Q 25 kg"') && ada(K7, '500 / 0 / 0 kg · bulan ini 0 kg · sudah digabung ke Kelas Q')
  && ada(K7, 'data-k="rbn-Lepas Gabung"') && ada(K7, ' · termasuk Lepas Gabung 25 kg (sudah digabung)') && !ada(K7, 'rbn-Lepas Gabung 25 kg'), K7.slice(K7.indexOf('rbr-'), K7.indexOf('rbr-') + 2500));
var bLU = (function () { var i = K7.indexOf('data-k="rbn-Lepas Ukur 25 kg"'); return i < 0 ? '' : K7.slice(i, i + 900); })();
var henti = (function () { var i = K7.indexOf('data-k="rb-henti"'); return i < 0 ? '' : K7.slice(i, K7.indexOf('</div>', i)); })();
ok('layar KOTAK2: daftar "Tidak diramal" menyebut kelas yang berhenti dengan tanda "(kelas)": Kelas E (kelas)', ada(henti, 'Kelas E (kelas)') && !ada(K7, 'data-k="rbk-kelas|Kelas E"'), henti);
var cukup = (function () { var i = K7.indexOf('data-k="rb-kelas-cukup"'); return i < 0 ? '' : K7.slice(i, K7.indexOf('</div>', i)); })();
ok('layar KOTAK2: kelas yang stoknya cukup disebut "Stok cukup untuk Desember: … Kelas S"; baris "Kelas S 25 kg" menyebut "(harga kelas Kelas S)"; baris Kelas T menyebut harga stok awal; baris Kelas R menulis "▼ turun"',
  ada(cukup, 'Stok cukup untuk Desember:') && ada(cukup, 'Kelas S') && ada(K7, 'harga beli terakhir 1 Agu · Merek S1 · Pemasok Contoh B (harga kelas Kelas S)')
  && ada(K7, 'patokan Rp9.999/kg · Rp499.950/karung — harga stok awal 15 Jul · Kelas T — kelas ini belum punya kedatangan nyata') && ada(K7, '▼ turun Rp200/kg dari kedatangan 1 Agu · Pemasok Contoh A'), cukup);
klik('rbKelas', { kunci: 'kelas|Kelas R' }); var K8 = kartu();
ok('layar KOTAK2: rincian Kelas R menyebut anggota diam "+ 1 nama lain di kelas ini: tanpa pemakaian & bukunya habis."', ada(K8, 'data-k="rbr-diam"') && ada(K8, '+ 1 nama lain di kelas ini: tanpa pemakaian & bukunya habis.') && !ada(K8, 'data-k="rba-Merek R2"'),
  K8.slice(K8.indexOf('rbr-'), K8.indexOf('rbr-') + 1500));
ok('layar KOTAK2: baris nama buku ukuran "Lepas Ukur 25 kg" menyebut "10 krg · 25 kg"', ada(bLU, '<span class="ket">10 krg · 25 kg</span><span><b>Lepas Ukur 25 kg</b>'), bLU);
ok('layar KOTAK2: "pilih kelas" di baris buku ukuran menuju INDUKNYA: data-merk="Lepas Ukur", teks "pilih kelas induknya (Lepas Ukur) ›"; baris nama biasa tetap ke namanya sendiri',
  ada(bLU, 'data-aksi="rbPetakan" data-merk="Lepas Ukur">pilih kelas induknya (Lepas Ukur) ›') && ada(K7, 'data-aksi="rbPetakan" data-merk="Lepas Gabung">pilih kelas ›'), bLU);
var KMm = __E['baru/js/layar/kelas-merek-logika.js']; var wK = { tanggal: '2026-11-20', jam: '10:00', kini: '2026-11-20T03:00:00.000Z' };
var tolakUk = KMm.susunKelasMerk('Lepas Ukur 25 kg', 'Kelas P', wK), terimaInduk = KMm.susunKelasMerk('Lepas Ukur', 'Kelas P', wK);
ok('layar KOTAK2: lembar buku ukuran memang buntu (susunKelasMerk menolak "Lepas Ukur 25 kg"), lembar induknya menerima kelas', !!tolakUk.tolak && /buku per ukuran/.test(tolakUk.tolak) && !terimaInduk.tolak && !!terimaInduk.dokumen, [tolakUk, terimaInduk.tolak]);
klik('rbPetakan', { merk: 'Lepas Ukur' });
ok('layar KOTAK2: ketuk "pilih kelas induknya" → Katalog › lembar Kelas mutu · Lepas Ukur (induk), bukan lembar buku ukuran', s().keluarga === 'katalog' && s().kmUbah === 'Lepas Ukur' && ada(a.__html, 'Kelas mutu · Lepas Ukur') && !ada(a.__html, 'Kelas mutu · Lepas Ukur 25 kg'), [s().keluarga, s().kmUbah]);
ok('layar: tidak ada galat tertangkap', __galat.length === 0, __galat.slice(0, 3));
print('@@HASIL@@' + J(H));
"""

ASAP = r"""
(function () {
Object.keys(CAD).forEach(function (n) { if (Array.isArray(CAD[n])) pasok(n, CAD[n]); });
var kini = new Date(Date.now()); var out = { galat: [] };
try {
  var R = sgRencanaBeli(kini); var st = stokMerekSaja(ingatStokKarung()); var bw = petaBukuWadah();
  var semua = {}; var ganda = []; R.kelas.concat(R.berhenti.filter(function (x) { return x.jenis === 'kelas'; })).forEach(function (x) { x.anggotaNama.forEach(function (m) { if (semua[m]) ganda.push(m); semua[m] = 1; }); });
  R.nama.concat(R.berhenti.filter(function (x) { return x.jenis === 'nama'; })).forEach(function (x) { if (semua[x.merk]) ganda.push(x.merk); semua[x.merk] = 1; });
  var sisaBeda = R.kelas.filter(function (x) { var s = x.anggotaNama.reduce(function (a, m) { return a + (st[m] ? st[m].sisaKg : 0); }, 0); return Math.abs(s - x.sisa) > 0.02; }).map(function (x) { return x.kunci; });
  // patokan dihitung ulang sendiri: riwayatModal anggota → kedatangan nyata terbaru → rata-rata tertimbang kg baris kelas di kedatangan itu; tanggalnya = kmHargaLaluKelas
  var uk = petaUkuran();
  var patokanBeda = R.kelas.filter(function (x) { if (x.ukuran || x.patokan.fondasi || !(x.harga > 0)) return false;
    var rows = []; x.anggotaNama.forEach(function (m) { riwayatModal(m).forEach(function (r) { if (r.jenis === 'kedatangan' && !r.fondasi) rows.push(r); }); });
    rows.sort(function (a, b) { return String(a.tanggal).localeCompare(String(b.tanggal)) || String(a.jam || '').localeCompare(String(b.jam || '')) || (Number(a.batchId) || 0) - (Number(b.batchId) || 0) || String(a.batchId).localeCompare(String(b.batchId)); });
    var akhir = rows[rows.length - 1]; if (!akhir) return true; var di = rows.filter(function (r) { return String(r.batchId) === String(akhir.batchId); });
    var kg = di.reduce(function (a, r) { return a + r.totalKg; }, 0); var harga = Math.round(di.reduce(function (a, r) { return a + r.hargaPerKg * r.totalKg; }, 0) / kg);
    var L = x.anggotaNama.some(function (m) { return !!uk[m]; }) ? null : kmHargaLaluKelas(x.kelas);
    return harga !== x.harga || akhir.tanggal !== x.patokan.tanggal || di.length !== x.patokan.nBaris || (L && L.tanggal !== x.patokan.tanggal); }).map(function (x) { return x.kunci; });
  out.rataRata = R.kelas.filter(function (x) { return x.patokan.nBaris > 1; }).length;
  out.datangBeda = R.kelas.filter(function (x) { return !x.ukuran && !x.patokan.fondasi && x.datangAkhir.length && (x.datangAkhir[0].merk !== x.patokan.merk || x.datangAkhir[0].tanggal !== x.patokan.tanggal); }).map(function (x) { return x.kunci; });
  var unik = {}; R.kelas.forEach(function (x) { if (x.karung > 0) unik[x.kelas] = 1; }); out.kelasUnikBeda = Object.keys(unik).length !== R.total.kelas; out.barisKelasBeli = R.total.barisKelas;
  out.bulan = R.bulan.map(function (b) { return b.key; }); out.depan = R.depan; out.kelas = R.kelas.length; out.kelasBeli = R.total.kelas; out.nama = R.nama.length; out.namaBeli = R.total.nama;
  out.tanpaKelasBelum = R.tanpaKelas.belum.length; out.tanpaKelasOwner = R.tanpaKelas.pilihanOwner.length; out.berhenti = R.berhenti.length; out.karung = R.total.karung; out.kg = R.total.kg;
  out.ganda = ganda; out.sisaBeda = sisaBeda; out.patokanBeda = patokanBeda; out.tanpaHarga = R.total.tanpaHarga; out.tebakan = R.kelas.reduce(function (a, x) { return a + x.tebakan; }, 0);
  out.totalMenutup = R.total.karung === R.daftar.reduce(function (a, x) { return a + x.karung; }, 0) && R.total.kg === R.daftar.reduce(function (a, x) { return a + x.kg; }, 0);
  out.kalimat = /^Rencana beli \S+ \d{4}: [\d.]+ karung · [\d.,]+ kg · ±Rp[\d.]+ \(\d+ kelas \+ \d+ nama\)$/.test(R.kalimat) || /cukup|belum bisa/.test(R.kalimat);
  // ANGGARAN WAKTU (tinjauan 9 Des): hitungan rencana sendiri sesudah versi data naik (buku stok, gerak & daftar barang yang dipakai bersama dihangatkan dulu),
  // median 7×. Cabang dasar per kelas 76–107 ms, per nama 8–15 ms, sesudah dibetulkan ±16–28 ms di Mac owner (jsc) → anggaran 60 ms.
  var tw = []; for (var i = 0; i < 7; i++) { pasok('pengaturan', CAD.pengaturan || []); ingatStokKarung(); sgGerak(R.hari); daftarBarang(); var a0 = new Date().getTime(); sgRencanaBeli(kini); tw.push(new Date().getTime() - a0); }
  tw.sort(function (x, y) { return x - y; }); out.msRencana = tw[3]; out.anggaranMs = 60;
} catch (e) { out.galat.push(String(e && e.stack || e).slice(0, 400)); }
print(JSON.stringify(out));
})();
"""


def muat():
    teks, _ = P5.muat()
    src = dict((k, open(os.path.join(AKAR, v), encoding='utf-8').read() if os.path.exists(os.path.join(AKAR, v)) else '') for k, v in SUMBER.items())
    return teks, src


def jalan_logika(teks):
    jam = "var __KINI_TEKS = '%s'; var __KINI = new Date(__KINI_TEKS).getTime(); Date.now = function () { return __KINI; };\n" % KINI
    r, out = uji_dasbor_sensus.jsc(jam + P5.bundel_js(teks) + P5.PEMBANTU + PEMBANTU_JS + '\nvar KOTAK0 = ' + json.dumps(uji_jual_baru.KOTAK) + ';\nvar GK = ' + json.dumps(KOTAK)
                                   + ';\nvar GK2 = ' + json.dumps(KOTAK2) + ';\nvar KOSONG_RK = ' + json.dumps(KOSONG_RK) + ';\n' + SKENARIO)
    if r.returncode != 0 or not out.startswith('{'): return 0, ['JSC JATUH (logika): ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(out); return h['lulus'], list(h['gagal'])


def jalan_layar(ganti=None):
    js, peta, _ = modul_es.bundel([HG], ULM.LINGKUNGAN, ganti)
    kode = js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\nvar KOTAK2 = ' + json.dumps(KOTAK2) + ';\nvar KOSONG_RK = ' + json.dumps(KOSONG_RK) + ';\nvar JAM = ' + json.dumps(JAM_LAYAR) + ';\n' + LAYAR
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(kode); p = f.name
    try: r = subprocess.run([ULM.JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=600)
    finally: os.unlink(p)
    out = r.stdout or ''; i = out.find('@@HASIL@@')
    if i < 0:
        b = 0
        try: b = int(re.search(r':(\d+):\d+', r.stderr or '').group(1))
        except Exception: pass
        f, n = modul_es.petakan(peta, b) if b else (None, 0)
        return 0, ['JSC JATUH (layar)%s: %s' % ((' di %s:%d' % (f, n)) if f else '', (r.stderr or out)[-900:])]
    H = json.loads(out[i + 9:].strip().split('\n')[0])
    return sum(1 for c in H['cek'] if c['ok']), [c['nama'] + ' → ' + c['ket'] for c in H['cek'] if not c['ok']]


STATIS = [
    ('stok-pantau: rencana per kelas memakai lapisan kelas mutu (kmKelasMerk, kmArah, riwayatModal yang sama dengan kmHargaLaluKelas) — bukan sumber harga ketiga', 'sg',
     ["import { kmKelasMerk, kmHargaLaluMerk, kmRiwayatKelas, kmArah } from './kelas-merek-logika.js';", "import { riwayatModal } from './stok-hpp-logika.js';",
      "return ingatPerVersi('sgRencanaBeli|' + hari + '|' + N, () => sgRencanaHitung(hari, N));"]),
    ('Harga › Belanja: kartu per kelas + rincian dilipat + jalan ke Kelas mutu', 'harga',
     ["${gambarRencanaBulan(s)}", "const R = SG.sgRencanaBeli(kini());", "rbKelas: ({ kunci }) => set({ rbKelas: st().rbKelas === kunci ? '' : String(kunci || '') }),",
      "data-aksi=\"rbKeKelas\"", "data-aksi=\"rbPetakan\"", "${pita(x)}${buka ? rincian(x) : ''}", "rbKelas: '', hetBuka: false,", "import { kurangiGerak } from '../inti/tanpa-gerak.js';"]),
    ('CSS: baris kelas masuk bergiliran, rincian meluncur, blok kurangi gerakan', 'css',
     [".layar-harga .rb-kelas { display: flex; flex-direction: column; gap: 2px; animation: bd-masuk 480ms", ".layar-harga .rb-rinci {", "@keyframes rbRinciBuka",
      "@media (prefers-reduced-motion: reduce) { .layar-harga .rb-kelas, .layar-harga .rb-rinci { animation: none; }"]),
    ('saklar Animasi: tanpa-gerak.css dibentuk ulang memuat baris rencana per kelas', 'tg', ["html.tanpa-gerak .layar-harga .rb-kelas, html.tanpa-gerak .layar-harga .rb-rinci { animation: none; }"]),
    ('pages.yml menjalankan uji ini + kontrol', 'pages', ['python3 alat-uji/uji_rencana_kelas.py && python3 alat-uji/uji_rencana_kelas.py --kontrol']),
    ('BACA-DULU: rencana beli per kelas', 'baca', ['**Rencana beli per KELAS (keputusan owner 9 Des 2026)**']),
]


def statis(src):
    g = []
    for nama, berkas, daftar in STATIS:
        kurang = [x for x in daftar if x not in src[berkas]]
        if kurang: g.append(nama + ' → tidak ketemu: ' + kurang[0][:120])
    # modul logika tetap tanpa DOM; satu-satunya tulisan stok-pantau tetap setelan opname kejutan (rencana beli hanya membaca)
    if 'document.' in src['sg'] or 'tulisDokumen' in src['sg']: g.append('stok-pantau-logika menyentuh DOM / menulis langsung')
    if re.findall(r"koleksi: '(\w+)'", src['sg']) != ['aturanToko']: g.append('stok-pantau-logika menulis selain setelan aturanToko/opnameKejutan')
    return len(STATIS) - len([x for x in g if ' → tidak ketemu' in x]), g


def cadangan_toko():
    c = sorted(glob.glob(os.path.join(AKAR, '_privat', 'backup-batch-*.json')) + glob.glob(os.path.join(AKAR, '..', '..', '..', '_privat', 'backup-batch-*.json')), key=os.path.basename)
    return c[-1] if c else None


def asap(teks):
    p = cadangan_toko()
    if not p: return None, None
    tgl = os.path.basename(p).split('miqbal-')[-1][:10]
    r, out = uji_dasbor_sensus.jsc("var __KINI = new Date('%sT20:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n" % tgl + P5.bundel_js(teks) + P5.PEMBANTU + '\nvar CAD = ' + open(p, encoding='utf-8').read() + ';\n' + ASAP)
    if r.returncode != 0 or not out.startswith('{'): return p, {'galat': ['JSC JATUH ' + (r.stderr or r.stdout)[-500:]]}
    return p, json.loads(out)


SG_ = SG
KONTROL = [
    # ---- owner 16 Des 2026: tanda bulan ini lebih cepat
    ('tanda cepat tidak pernah menyala', {SG_: [("cepat: rasioCepat >= SG_CEPAT_KALI - 1e-9,", "cepat: false,")]}, ('logika', 'layar')),
    ('tanda cepat membandingkan angka yang sudah dibulatkan', {SG_: [("cepat: rasioCepat >= SG_CEPAT_KALI - 1e-9,", "cepat: kaliCepat >= SG_CEPAT_KALI,")]}, ('logika',)),
    ('tanda cepat dihitung sejak hari pertama bulan', {SG_: [("const lajuIni = hariIni >= SG_CEPAT_MIN_HARI ?", "const lajuIni = hariIni >= 1 ?")]}, ('logika',)),
    ('kelas baru ikut diberi tanda cepat', {SG_: [("const rasioCepat = !berhenti && !baru && laju > 0", "const rasioCepat = !berhenti && laju > 0")]}, ('logika',)),
    ('layar: tanda cepat tidak digambar', {HG: [("<span class=\"ket\" style=\"display: block; font-size: 10.5px;\" data-k=\"rbh-${x.kunci}\">${x.patokan.teks}</span>${cepatTeks(x)}</span>", "<span class=\"ket\" style=\"display: block; font-size: 10.5px;\" data-k=\"rbh-${x.kunci}\">${x.patokan.teks}</span></span>")]}, ('layar',)),
    # ---- logika (stok-pantau-logika)
    ('kelas tidak dipakai (semua dihitung per nama)', {SG_: [("const K = kmKelasMerk(gab || (U ? U.induk : m));", "const K = { kelas: '', asal: '' };")]}, ('logika', 'layar')),
    ('anggota yang bukunya habis tidak ikut pemakaian kelas', {SG_: [("perBulan: bulan.map((b, i) => sgB2(ang.reduce((a, y) => a + y.perBulan[i], 0))),", "perBulan: bulan.map((b, i) => sgB2(ang.filter((y) => y.sisa > 0.004).reduce((a, y) => a + y.perBulan[i], 0))),")]}, ('logika',)),
    ('sisa kelas = sisa satu nama saja (bukan Σ anggota)', {SG_: [("sisa: sgB2(ang.reduce((a, y) => a + y.sisa, 0)),", "sisa: sgB2(ang[ang.length - 1].sisa),")]}, ('logika',)),
    ('kelas tak pernah berhenti (aturan "bulan terakhir & bulan ini kosong" hanya untuk nama)', {SG_: [("const berhenti = (bulan.length > 0 && !(perBulan[perBulan.length - 1] > 0.05)", "const berhenti = (aturanNama && bulan.length > 0 && !(perBulan[perBulan.length - 1] > 0.05)")]}, ('logika', 'layar')),
    ('layar: kelas yang berhenti tidak ditandai "(kelas)"', {HG: [("x.merk + (x.jenis === 'kelas' ? ' (kelas)' : '')", "x.merk")]}, ('layar',)),
    ('aturan 14 hari SBW-1 ikut dipakai untuk kelas', {SG_: [("hitung(x, berat, harga, false);", "hitung(x, berat, harga, true);")]}, ('logika',)),
    ('aturan 14 hari SBW-1 hilang untuk nama tanpa kelas', {SG_: [("|| (aturanNama && !(sisa > 0.004) && !keluarBaru);", "|| false;")]}, ('logika',)),
    ('kelas / nama baru bulan ini dibuang', {SG_: [("const baru = nHari > 0 && !berhenti && !(pakai > 0.05) && ini > 0.05;", "const baru = false;")]}, ('logika',)),
    ('berat karung = kedatangan TERAKHIR (bukan yang paling sering)', {SG_: [("sort((a, b) => n[b] - n[a] || akhir[b] - akhir[a])[0]", "sort((a, b) => akhir[b] - akhir[a])[0]")]}, ('logika',)),
    ('buku per ukuran digabung ke baris kelas induknya', {SG_: [("const g = K.kelas + (ukuran ? '|' + ukuran : '');", "const g = K.kelas;")]}, ('logika',)),
    ('buku per ukuran yang sudah DIGABUNG balik tetap baris ukuran sendiri (kelas & nama)', {SG_: [("Object.prototype.hasOwnProperty.call(ug, m) ? String(ug[m] || uk[m].induk) : ''", "false ? String(ug[m] || uk[m].induk) : ''")]}, ('logika', 'layar')),
    ('nama tanpa kelas: buku ukuran yang digabung tetap baris nama sendiri', {SG_: [("const kunci = gab || m;", "const kunci = m;")]}, ('logika', 'layar')),
    ('kedatangan buku ukuran yang sudah digabung ikut menentukan berat karung & patokan induk', {SG_: [("G0.ang.filter((y) => !y.digabungKe).forEach(", "G0.ang.forEach(")]}, ('logika',)),
    ('layar: anggota yang sudah digabung tidak ditandai', {HG: [("${a.digabungKe ? ' · sudah digabung ke ' + a.digabungKe : ''}", "")]}, ('layar',)),
    ('"terakhir datang" / nama patokan: baris satu kedatangan tidak diurut kg terbesar dulu (abjad)', {SG_: [("(Number(b.totalKg) || 0) - (Number(a.totalKg) || 0) || String(a.merk).localeCompare(String(b.merk))", "String(a.merk).localeCompare(String(b.merk))")]}, ('logika',)),
    ('patokan = kedatangan terakhir apa pun (stok awal ikut)', {SG_: [("G0.datang = perDatang(G0.nyata);", "G0.datang = perDatang(G0.semua);")]}, ('logika',)),
    ('patokan = satu baris kedatangan terakhir (yang terkecil), bukan rata-rata tertimbang kg', {SG_: [("harga: d.kg > 0 ? Math.round(d.nilai / d.kg) : 0", "harga: Math.round(Number(baris[baris.length - 1].hargaPerKg) || 0)")]}, ('logika', 'layar')),
    ('baris satu kedatangan tidak digabung (tiap baris = kedatangan sendiri)', {SG_: [("const id = String(r.batchId); let d = ix[id];", "const id = String(r.batchId) + '|' + r.merk; let d = ix[id];")]}, ('logika',)),
    ('naik/turun dibanding baris terbesar kedatangan sebelumnya, bukan rata-ratanya', {SG_: [("kmArah(D.harga, Dl.harga)", "kmArah(D.harga, Math.round(Number(Dl.utama.hargaPerKg) || 0))")]}, ('logika',)),
    ('naik/turun dibanding kedatangan yang sama (bukan kedatangan sebelumnya)', {SG_: [("const Dl = datang.length > 1 ? datang[datang.length - 2] : null;", "const Dl = D;")]}, ('logika',)),
    ('naik/turun terbalik', {SG_: [("kmArah(D.harga, Dl.harga)", "kmArah(Dl.harga, D.harga)")]}, ('logika',)),
    ('saldo pembuka tutup buku tidak dikenali (ditulis "harga stok awal … belum punya kedatangan nyata")', {SG_: [("const sgSaldoBuka = (r) => /^saldo pembuka/", "const sgSaldoBuka = () => false; const sgSaldoBukaAsli = (r) => /^saldo pembuka/")]}, ('logika',)),
    ('nama tanpa kelas: patokan fondasi tetap ditulis "harga beli terakhir"', {SG_: [("(L.fondasi ? sgTeksFondasi(L, L.tanggalTeks, '', false) :", "(false ? sgTeksFondasi(L, L.tanggalTeks, '', false) :")]}, ('logika',)),
    ('riwayatModal kembali menghitung ulang SEMUA kedatangan tiap panggilan (tanpa satu lintasan per versi)', {'baru/js/layar/stok-hpp-logika.js': [("return ingatPerVersi('hpKedatanganPerMerk', () => {", "return ((k, f) => f())('hpKedatanganPerMerk', () => {")]}, ('logika',)),
    ('rencana membaca harga kelas lagi lewat kmHargaLaluKelas', {SG_: [("const harga = D ? D.harga : F ? F.harga : 0;", "const harga = D ? (kmHargaLaluKelas(k) ? D.harga : D.harga) : F ? F.harga : 0;")]}, ('logika',)),
    ('riwayatModal dibaca dua kali per anggota kelas', {SG_: [("G0.ang.filter((y) => !y.digabungKe).forEach((y) => riwayatModal(y.merk).forEach(", "G0.ang.filter((y) => !y.digabungKe).forEach((y) => riwayatModal(y.merk) && riwayatModal(y.merk).forEach(")]}, ('logika',)),
    ('rupiah tidak memakai berat karung kelas', {SG_: [("rp: Math.round(karung * berat * harga) });", "rp: Math.round(karung * 50 * harga) });")]}, ('logika',)),
    ('tebakan tidak ditandai', {SG_: [("tebakan: y.asal === 'tebakan',", "tebakan: false,")]}, ('logika', 'layar')),
    ('nama tanpa kelas kehilangan tanda "pilihan owner"', {SG_: [("keluarBaru: false, asalKelas: K.asal, gabung: [] });", "keluarBaru: false, asalKelas: '', gabung: [] });")]}, ('logika',)),
    ('total hanya menjumlah nama (kelas tidak ikut)', {SG_: [("const dipakai = kelasPakai.concat(namaPakai);", "const dipakai = namaPakai;")]}, ('logika',)),
    ('"K kelas" menghitung baris karung per ukuran sebagai kelas sendiri', {SG_: [("kelas: Object.keys(nBaris).length,", "kelas: kelasBeli.length,")]}, ('logika', 'layar')),
    ('layar: judul per kelas memakai jumlah baris, tanpa keterangan karung per ukuran', {HG: [("Per kelas · ${R.total.kelas} kelas perlu dibeli${R.total.ukuranTeks ? ' (' + R.total.ukuranTeks + ')' : ''}", "Per kelas · ${kelas.length} kelas perlu dibeli")]}, ('layar',)),
    ('kalimat kembali "(N merek)"', {SG_: [("' (' + total.kelas + ' kelas + ' + total.nama + ' nama)'", "' (' + total.merek + ' merek)'")]}, ('logika', 'layar')),
    ('bulan yang diarsip tutup buku ikut dihitung', {SG_: [("if (tahunDiarsip(k)) { diarsip.push(k); continue; }", "if (false) { diarsip.push(k); continue; }")]}, ('logika',)),
    ('ingatan tanpa hari (tanggal lain dapat hasil basi)', {SG_: [("return ingatPerVersi('sgRencanaBeli|' + hari + '|' + N,", "return ingatPerVersi('sgRencanaBeli|' + N,")]}, ('logika',)),
    ('rincian: anggota yang habis disaring keluar', {SG_: [(".filter((y) => y.acuan > 0.05 || y.ini > 0.05 || y.adaBuku)", ".filter((y) => y.adaBuku)")]}, ('logika', 'layar')),
    # ---- layar (harga.js)
    ('layar: rincian kelas tidak digambar', {HG: [("${pita(x)}${buka ? rincian(x) : ''}", "${pita(x)}")]}, ('layar',)),
    ('layar: ketuk baris kelas tidak membuka', {HG: [("rbKelas: ({ kunci }) => set({ rbKelas: st().rbKelas === kunci ? '' : String(kunci || '') }),", "rbKelas: () => set({ rbKelas: '' }),")]}, ('layar', 'statis')),
    ('layar: "Petakan kelasnya" tidak pindah ke Katalog', {HG: [("set({ keluarga: 'katalog', kmDaftar: true, kmUbah: null,", "set({ keluarga: 'belanja', kmDaftar: true, kmUbah: null,")]}, ('layar',)),
    ('layar: "pilih kelas ›" tidak membuka lembar nama itu', {HG: [("set({ keluarga: 'katalog', kmUbah: merk,", "set({ keluarga: 'katalog', kmUbah: null,")]}, ('layar',)),
    ('layar: bagian "Belum punya kelas" hilang', {HG: [("${R.nama.length ? h`<div class=\"label\" data-k=\"rb-nama-judul\"", "${false ? h`<div class=\"label\" data-k=\"rb-nama-judul\"")]}, ('layar',)),
    ('layar: tanda tebakan tidak digambar', {HG: [("${a.tebakan ? cap('tebakan') : ''}", "")]}, ('layar',)),
    ('layar: patokan harga & sumbernya tidak tampil', {HG: [("data-k=\"rbh-${x.kunci}\">${x.patokan.teks}</span>", "data-k=\"rbh-${x.kunci}\"></span>")]}, ('layar',)),
    ('layar: berat bukan 50 kg tidak disebut', {HG: [("data-kunci=\"${x.kunci}\"><span class=\"ket\">${x.karung} krg${x.berat !== 50 ? ' · ' + ANGKA(x.berat) + ' kg' : ''}", "data-kunci=\"${x.kunci}\"><span class=\"ket\">${x.karung} krg")]}, ('layar',)),
    ('layar: baris nama — berat bukan 50 kg tidak disebut', {HG: [("<div class=\"hg-daftar tiga\"><span class=\"ket\">${x.karung} krg${x.berat !== 50 ? ' · ' + ANGKA(x.berat) + ' kg' : ''}</span><span><b>${x.merk}</b>", "<div class=\"hg-daftar tiga\"><span class=\"ket\">${x.karung} krg</span><span><b>${x.merk}</b>")]}, ('layar',)),
    ('buku ukuran tanpa kelas: "pilih kelas" ke buku ukuran itu sendiri (logika)', {SG_: [("petakanKe: Un ? String(Un.induk) : x.merk,", "petakanKe: x.merk,")]}, ('logika', 'layar')),
    ('layar: "pilih kelas" mengirim nama baris, bukan nama induknya (lembar buntu)', {HG: [("data-aksi=\"rbPetakan\" data-merk=\"${x.petakanKe || x.merk}\"", "data-aksi=\"rbPetakan\" data-merk=\"${x.merk}\"")]}, ('layar',)),
    ('nama tanpa kelas berupa buku per ukuran dibulatkan karung 50 kg', {SG_: [("const berat = Un ? Number(Un.berat) || 25 : brt[x.merk] || 50;", "const berat = brt[x.merk] || 50;")]}, ('logika', 'layar')),
    ('layar: saklar Animasi diabaikan saat gulir ke Kelas mutu', {HG: [("behavior: kurangiGerak() ? 'auto' : 'smooth'", "behavior: 'smooth'")]}, ('layar',)),
    ('layar: rincian tidak menyebut "+ N nama lain di kelas ini"', {HG: [("${x.anggotaDiam ? h`<div class=\"ket\" data-k=\"rbr-diam\"", "${false ? h`<div class=\"ket\" data-k=\"rbr-diam\"")]}, ('layar',)),
    ('layar: "Stok cukup untuk …" (kelas) tidak digambar', {HG: [("${R.kelas.length > kelas.length ? h`<div class=\"ket\" data-k=\"rb-kelas-cukup\"", "${false ? h`<div class=\"ket\" data-k=\"rb-kelas-cukup\"")]}, ('layar',)),
    ('baris ukuran tanpa kedatangan sendiri: harga kelas induk hilang', {SG_: [("const induk = ukuran && !G0.datang.length ? (per[k] ? per[k].datang : perDatang(kmRiwayatKelas(k))) : null;", "const induk = null;")]}, ('logika', 'layar')),
    ('kelas tanpa kedatangan nyata: cadangan stok awal hilang (harga 0)', {SG_: [("const F = !D ? perDatang(G0.semua.filter((r) => r.fondasi)).slice(-1)[0] || null : null;", "const F = null;")]}, ('logika', 'layar')),
    ('teks "▼ turun" ditulis "▲ naik"', {SG_: [("(Ar.arah === 'naik' ? '▲ naik ' + RP(Ar.selisih) : '▼ turun ' + RP(-Ar.selisih))", "('▲ naik ' + RP(Math.abs(Ar.selisih)))")]}, ('logika', 'layar')),
    ('layar: "tutup rincian" tidak melipat baris kelas yang terbuka', {HG: [("rbBuka: () => set({ rbBuka: !st().rbBuka, rbKelas: '' }),", "rbBuka: () => set({ rbBuka: !st().rbBuka }),")]}, ('layar',)),
    ('layar: pindah keluarga tidak melipat baris kelas', {HG: [("kartu: null, wa: false, wa2: null, rbKelas: '' }); },", "kartu: null, wa: false, wa2: null }); },")]}, ('layar',)),
    ('layar: "Petakan kelasnya" tidak melipat baris kelas', {HG: [("kabar: '', ubah: null, terbit: false, rbKelas: '' });", "kabar: '', ubah: null, terbit: false });")]}, ('layar',)),
    ('layar: "pilih kelas" tidak melipat baris kelas', {HG: [("terbit: false, jbUbah: null, rbKelas: '' }); keAtas(); },", "terbit: false, jbUbah: null }); keAtas(); },")]}, ('layar',)),
    ('layar: rincian terbuka bawaan (tidak dilipat)', {HG: [("const buka = s.rbKelas === x.kunci;", "const buka = true;")]}, ('layar',)),
    ('layar: terakhir datang tidak menyebut pemasok', {HG: [("${d.merkPemasok ? ' (merek ' + d.merkPemasok + ')' : ''} · ${d.pemasok} · ${RP(d.harga)}/kg", "${d.merkPemasok ? ' (merek ' + d.merkPemasok + ')' : ''} · ${RP(d.harga)}/kg")]}, ('layar',)),
    # ---- statis
    ('CSS: blok kurangi gerakan untuk baris kelas dicabut', {'baru/css/harga.css': [("@media (prefers-reduced-motion: reduce) { .layar-harga .rb-kelas, .layar-harga .rb-rinci { animation: none; }", "@media (min-width: 99999px) { .layar-harga .rb-kelas, .layar-harga .rb-rinci { animation: none; }")]}, ('statis',)),
    ('pages.yml tanpa uji ini', {'.github/workflows/pages.yml': [('python3 alat-uji/uji_rencana_kelas.py && python3 alat-uji/uji_rencana_kelas.py --kontrol', 'true')]}, ('statis',)),
]


def semua(ganti=None, bagian=('logika', 'layar', 'statis')):
    """ganti = {berkas: [(lama, baru)]} diterapkan ke bundel logika (teks), sumber statis (src) dan — lewat modul_es — ke layar; tiap `lama` wajib tepat SATU kali."""
    teks, src = muat(); ganti = ganti or {}
    pendek = dict((v, k) for k, v in SUMBER.items())
    for berkas, pasangan in ganti.items():
        tempat = ([(teks, berkas)] if berkas in teks else []) + ([(src, pendek[berkas])] if berkas in pendek else [])
        assert tempat or berkas.startswith('baru/js/'), 'kontrol basi: ' + berkas + ' tidak dibaca uji ini'
        for lama, baru in pasangan:
            for t, kunci in tempat:
                assert t[kunci].count(lama) == 1, 'kontrol basi: ' + berkas + ' · ' + lama[:90] + ' (' + str(t[kunci].count(lama)) + '×)'
                t[kunci] = t[kunci].replace(lama, baru)
    hasil = {}
    if 'logika' in bagian: hasil['logika'] = jalan_logika(teks)
    if 'layar' in bagian: hasil['layar'] = jalan_layar(dict((b, p) for b, p in ganti.items() if b.startswith('baru/js/')))
    if 'statis' in bagian: hasil['statis'] = statis(src)
    return hasil, teks


if __name__ == '__main__':
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, ganti, bagian in KONTROL:
            try: H, _ = semua(ganti, bagian)
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' · ' + str(e)[:160]); kode = 3; continue
            g = [x for b in bagian for x in H[b][1]]
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    H, teks = semua(); gagal = 0
    for b in ('logika', 'layar', 'statis'):
        l, g = H[b]; gagal += len(g)
        print('%s: %d lulus · %d gagal' % (b.upper(), l, len(g)))
        for x in g: print('   ✗ ' + x)
    if '--tanpa-asap' not in sys.argv:
        p, A = asap(teks)
        if p:
            beres = A and not A.get('galat') and not A.get('ganda') and not A.get('sisaBeda') and not A.get('patokanBeda') and not A.get('datangBeda') and not A.get('kelasUnikBeda') and A.get('totalMenutup') and A.get('kalimat') and A.get('msRencana', 999) <= A.get('anggaranMs', 0)
            # angka RUPIAH toko TIDAK dicetak (repo publik) — hanya jumlah baris, karung & kg
            print('ASAP DATA TOKO (%s): %s — %s' % (os.path.basename(p), 'MENUTUP' if beres else 'GAGAL', json.dumps(A, ensure_ascii=False)))
            if not beres: gagal += 1
    sys.exit(1 if gagal else 0)
