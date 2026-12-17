#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_retur_tukar_laba.py — audit laporan keuangan 17 Des 2026 (izin owner membuka mesin beku):
  T1  tukar tanpa nota "pembeli menambah" (selisihHargaTukar < 0): uang tambahan masuk kas DAN omzet, laba, dasar PPh, per merek & per jenis.
  T2  retur atas nota TANPA modal: uang kembali mengurangi omzet tanpa modal, TIDAK memotong margin (notanya tidak pernah ikut margin).
KOTAK PASIR = kotak uji_laporan_baru.py (ANGKA CONTOH, bukan angka toko), jam dikunci 19 Sep 2026 10:00 WIB.

    python3 alat-uji/uji_retur_tukar_laba.py            → N lulus · 0 gagal
    python3 alat-uji/uji_retur_tukar_laba.py --kontrol  → rumus lama dipasang balik wajib ketahuan
"""
import os, sys, json, subprocess, tempfile, copy
SINI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SINI)
import bundel_baru  # noqa: E402
import uji_laporan_baru as U  # noqa: E402

SKENARIO = r"""
var gagal = [], lulus = 0;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + ket : '')); }
Object.keys(KOTAK).forEach(function (n) { pasok(n, KOTAK[n]); });
var c = function (t) { return !!t && t >= '2026-09-01' && t <= '2026-09-30'; };
var ukur = function () { var L = hitungLabaRentang(c), K = hitungArusKasInti(c), M = merekRentang('2026-09-01', '2026-09-30'), J = lpJenisRentang('2026-09-01', '2026-09-30');
  var sigJ = J.jenis.concat([J.lain]).reduce(function (a, g) { return a + (g.margin || 0); }, 0);
  return { L: L, K: K, pajak: pjOmzetSistem('2026-09').omzet, marginMerek: M.semua.margin, marginJenis: sigJ, harian: lpHariRentang('2026-09-01', '2026-09-30').omzetPenuh }; };
var A = ukur();
// T1: tukar tanpa nota — Angsa kembali utuh (modal 650.000), pengganti IR64 Apex dijual pil "pengganti retur" (Rp0, modal 700.000), pembeli menambah 20.000
terapkanKeCache([
  { koleksi: 'retur', data: { id: 'rx1', tanggal: '2026-09-19', jam: '11:00', jenisAsal: 'karung', merkSumber: 'Angsa', jumlahKarung: 1, beratKarungAcuan: 50, totalKg: 50, kondisi: 'utuh', penyelesaian: 'tukar', selisihHargaTukar: -20000, tanpaNota: true, hppKembali: 650000 } },
  { koleksi: 'penjualan', data: { id: 'jx1', trxId: 'tx1', tanggal: '2026-09-19', jam: '11:01', caraBayar: 'Tunai', jenis: 'karung', merkSumber: 'IR64 Apex', totalKg: 50, beratKarungAcuan: 50, jumlahKarung: 1, hargaTotal: 0, penggantiRetur: true, nilaiBarangPengganti: 720000, hppTotalSaatJual: 700000 } }]);
var B = ukur();
ok('T1 kas masuk +20.000 (tidak berubah dari sebelum audit)', B.K.totalMasuk - A.K.totalMasuk === 20000 && B.K.totalKeluar === A.K.totalKeluar, J([B.K.totalMasuk - A.K.totalMasuk, B.K.totalKeluar - A.K.totalKeluar]));
ok('T1 omzet +20.000', B.L.omzetPenuh - A.L.omzetPenuh === 20000, B.L.omzetPenuh - A.L.omzetPenuh);
ok('T1 margin = +20.000 uang − 700.000 modal keluar + 650.000 modal kembali = −30.000', B.L.margin - A.L.margin === -30000, B.L.margin - A.L.margin);
ok('T1 dasar PPh ikut +20.000', B.pajak - A.pajak === 20000, B.pajak - A.pajak);
ok('T1 omzet harian ikut +20.000', B.harian - A.harian === 20000, B.harian - A.harian);
ok('T1 Σ per merek menutup ke margin mesin', Math.abs((B.marginMerek - A.marginMerek) - (B.L.margin - A.L.margin)) < 0.5, J([B.marginMerek - A.marginMerek, B.L.margin - A.L.margin]));
ok('T1 Σ per jenis menutup ke margin mesin', Math.abs((B.marginJenis - A.marginJenis) - (B.L.margin - A.L.margin)) < 0.5, J([B.marginJenis - A.marginJenis, B.L.margin - A.L.margin]));
// T2: nota j8 (80.000, tanpa modal) diretur utuh, uang kembali 80.000
terapkanKeCache([{ koleksi: 'retur', data: { id: 'rx2', tanggal: '2026-09-19', jam: '11:30', jenisAsal: 'karung', merkSumber: 'Angsa', jumlahKarung: 0.1, beratKarungAcuan: 50, totalKg: 5, kondisi: 'utuh', penyelesaian: 'refund', nominalRefund: 80000, notaAsalId: 'j8', hppKembali: 65000 } }]);
var C = ukur();
ok('T2 kas keluar 80.000', C.K.totalKeluar - B.K.totalKeluar === 80000, C.K.totalKeluar - B.K.totalKeluar);
ok('T2 omzet −80.000', C.L.omzetPenuh - B.L.omzetPenuh === -80000, C.L.omzetPenuh - B.L.omzetPenuh);
ok('T2 margin TIDAK bergerak', C.L.margin === B.L.margin, C.L.margin - B.L.margin);
ok('T2 omzet tanpa modal −80.000 & disebut', C.L.omzetTanpaHpp - B.L.omzetTanpaHpp === -80000 && C.L.returUangTanpaHpp === 80000 && C.L.returJumlahTanpaHpp === 1, J([C.L.omzetTanpaHpp - B.L.omzetTanpaHpp, C.L.returUangTanpaHpp]));
ok('T2 Σ per merek & per jenis tidak bergerak', Math.abs(C.marginMerek - B.marginMerek) < 0.5 && Math.abs(C.marginJenis - B.marginJenis) < 0.5, J([C.marginMerek - B.marginMerek, C.marginJenis - B.marginJenis]));
ok('T2 retur tanpa nota tetap memotong margin (rumus lama)', returNotaTanpaModal({ nominalRefund: 1 }, {}) === false && returNotaTanpaModal({ notaAsalId: 'j1' }) === false && returNotaTanpaModal({ notaAsalId: 'j8' }) === true);
print(JSON.stringify({ lulus: lulus, gagal: gagal }));
"""
J_ALIAS = "var J = JSON.stringify;\n"


def jalan(js):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(js); p = f.name
    r = subprocess.run([U.JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    if r.returncode != 0 or not r.stdout.strip().startswith('{'): return None, (r.stderr or r.stdout)[:1500]
    return json.loads(r.stdout.strip().split('\n')[-1]), ''


def utama(js):
    h, e = jalan(U.JAM_TETAP + js + '\nvar KOTAK = ' + json.dumps(copy.deepcopy(U.KOTAK)) + ';\n' + J_ALIAS + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + e]
    return h['lulus'], h['gagal']


if __name__ == '__main__':
    js = bundel_baru.bundel(U.MODUL)
    if '--kontrol' in sys.argv:
        rusak = {
            'T1 rumus lama: uang tambahan tukar tidak ikut omzet': js.replace("return (r.nominalRefund || 0) + (r.selisihHargaTukar || 0) + (r.potongBon || 0);", "return (r.nominalRefund || 0) + Math.max(0, r.selisihHargaTukar || 0) + (r.potongBon || 0);"),
            'T2 rumus lama: retur nota tanpa modal memotong margin': js.replace("return !!p && !hppTercatat(p);", "return false;"),
            'T2 per merek lupa memisah retur nota tanpa modal': js.replace("if (returNotaTanpaModal(r, PNR)) g.omzetTanpaHpp -= uangKembaliRetur(r); else g.returUang += uangKembaliRetur(r); g.kgKembali += Number(r.totalKg) || 0;\n    if (r.kondisi === 'utuh' && !returNotaTanpaModal(r, PNR)) g.returHpp", "g.returUang += uangKembaliRetur(r); g.kgKembali += Number(r.totalKg) || 0;\n    if (r.kondisi === 'utuh') g.returHpp", 1),
        }
        kode = 0
        for nama, isi in rusak.items():
            if isi == js: print('KONTROL BASI (pola tidak ditemukan): ' + nama); kode = 3; continue
            n, g = utama(isi)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    n, g = utama(js)
    for x in g: print('GAGAL: ' + x)
    print('KOTAK PASIR retur & tukar ke laba: %d lulus · %d gagal' % (n, len(g)))
    sys.exit(1 if g else 0)
