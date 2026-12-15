#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_sisa_setengah.py — SISA SUSUT DIJUAL ½ KARUNG (owner 15 Des 2026, Apple Notes "Catatan sistem"). KOTAK PASIR (nama & angka CONTOH), jsc saja, TANPA peramban.

Kata owner (tangkapan sebuah merek "habis · buku sisa 24 kg — bebas dijual 0 karung, diminta 0,5"): "Setiap sisa ini bisa langsung dijual ke pembeli. Karena
sisa 24 kg itu susut dari pemasok dan termasuk 0,5 karung." Keputusan owner 15 Des: batasnya diatur owner (Menu › Toko ini › Peran & persetujuan › Atur),
bawaan 20 kg; seluruh sisanya keluar, buku jadi 0, harganya harga ½ karung. Yang dijaga:
  · setelan: bawaan 20 · terbaca dari aturanToko/peran.sisaSetengahKg · SIMPAN ATURAN 1–25 kg (di luar itu ditolak dengan kalimat toko) · Menu ASLI
    menggambar baris angkanya & ringkasan pintu Atur menyebutnya;
  · rak & lembar Jumlah: sisa ≥ batas dan < ½ karung → chip "0.5 karung (½ dari sisa 24 kg)", bebas dijual 0,5, kalimat lembar; di bawah batas / tepat 25
    kg (sudah ½ biasa) → tidak berubah;
  · keranjang: ½ karung itu = SELURUH sisa (totalKg 24, sisaSetengahKg 24), uang = harga ½ karung; 1 karung ditolak; sesudah masuk chip habis;
    74 kg = 1,5 karung (50 + 24); ubah jumlah ± memasang / melepas tandanya;
  · nota: dokumen penjualan membawa totalKg & sisaSetengahKg, buku merek jadi 0 sesudah dicatat;
  · buku bertimbang (berat asli, Tahap 6): karung "50 kg" = 48 kg asli, sisa 22 kg → ½ karung = 22 kg, kg nota (pecahItemsWadah) tetap 22.

    python3 alat-uji/uji_sisa_setengah.py            → N lulus · 0 gagal
    python3 alat-uji/uji_sisa_setengah.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam / basi)
"""
import os, sys, json, copy, subprocess, tempfile
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import bundel_baru, uji_jual_baru  # noqa: E402
import uji_kantong_bonus_bebas as KB  # noqa: E402
import uji_karung_bekas_gratis as KG  # noqa: E402
JSC = KB.JSC
MODUL = KB.MODUL
for _m in ('baru/js/layar/jual-logika.js', 'baru/js/layar/nego-logika.js', 'baru/js/layar/sistem-logika.js', 'baru/js/layar/berat-asli-logika.js'):
    assert _m in MODUL, 'modul uji kurang: ' + _m

# KOTAK = kotak pasir uji_jual_baru + dua merek CONTOH:
#   "Merek Susut"   — 1 karung 50 kg masuk (Rp14.000/kg), 26 kg terjual literan → buku 24 kg; katalog Rp15.000/kg (karung 50 kg Rp750.000);
#   "Merek Timbang" — 1 karung 50 kg ikut timbang 48 kg asli (faktor 0,96), 26 kg terjual literan → buku 22 kg asli; katalog Rp15.000/kg.
KOTAK = copy.deepcopy(uji_jual_baru.KOTAK)
KOTAK['batchMasuk'].append({'id': 'bS', 'tanggal': '2026-09-02', 'caraBayar': 'tunai', 'biayaBongkar': 0, 'merkList': [
    {'merk': 'Merek Susut', 'satuan': 'karung', 'beratKarung': 50, 'jumlahKarung': 1, 'totalKg': 50, 'subtotalHarga': 700000, 'hargaPerKg': 14000},
    {'merk': 'Merek Timbang', 'satuan': 'karung', 'beratKarung': 50, 'jumlahKarung': 1, 'totalKg': 48, 'kgTerima': 48, 'subtotalHarga': 672000, 'hargaPerKg': 14000}]})
KOTAK['katalogHargaKarung'] += [{'id': 'hkS', 'merk': 'Merek Susut', 'hargaPerKg': 15000}, {'id': 'hkT', 'merk': 'Merek Timbang', 'hargaPerKg': 15000}]
KOTAK['penjualan'] += [
    {'id': 'sl1', 'tanggal': '2026-09-20', 'jam': '09:00', 'caraBayar': 'Tunai', 'namaPelanggan': '', 'jenis': 'literan', 'merkSumber': 'Merek Susut', 'jumlahLiter': 30, 'totalKg': 26, 'hargaTotal': 405000, 'hppTotalSaatJual': 364000},
    {'id': 'sl2', 'tanggal': '2026-09-20', 'jam': '09:05', 'caraBayar': 'Tunai', 'namaPelanggan': '', 'jenis': 'literan', 'merkSumber': 'Merek Timbang', 'jumlahLiter': 30, 'totalKg': 26, 'hargaTotal': 405000, 'hppTotalSaatJual': 364000}]
JAM = "var __KINI = new Date('2026-10-07T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"

SKENARIO = KB.PEMBUKA + r"""
var nId = 9000; var W = { tanggal: '2026-10-07', jam: '10:00', kini: '2026-10-07T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var buku = function (m) { return Math.round(((hitungStokKarungPerMerk()[m] || {}).sisaKg || 0) * 1000) / 1000; };
var atur = function (v) { pasok('aturanToko', v === undefined ? [] : [{ id: 'peran', sisaSetengahKg: v }]); baru(null); };
var ulang = function () { Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); }); atur(); };
var c = function (m) { return chip('karung', m, 50); };
var jual = function (m, n) { var b = masuk('karung', m, n, 50); return b; };
atur();
ok('kotak pasir: buku Merek Susut 24 kg, Merek Timbang 22 kg asli (karung "50 kg" = 48 kg asli)', buku('Merek Susut') === 24 && buku('Merek Timbang') === 22 && baAda('Merek Timbang') && !baAda('Merek Susut'), J([buku('Merek Susut'), buku('Merek Timbang')]));

// ================= S · SETELAN =================
ok('S1: bawaan 20 kg — NG_BAWAAN.sisaSetengah = ngAtur() = setelan sistem bawaan = ssPeran()', NG_BAWAAN.sisaSetengah === 20 && ngAtur().sisaSetengahKg === 20 && SS_ATUR_BAWAAN.peran.sisaSetengahKg === 20 && ssPeran().sisaSetengahKg === 20,
  J([NG_BAWAAN.sisaSetengah, ngAtur().sisaSetengahKg, SS_ATUR_BAWAAN.peran.sisaSetengahKg]));
var nilai = function (v) { pasok('aturanToko', [{ id: 'peran', sisaSetengahKg: v }]); return ngAtur().sisaSetengahKg; };
ok('S2: setelan terbaca (24 · 1 · 25 · 22,5); kosong / 0 / 26 / bukan angka = bawaan 20', nilai(24) === 24 && nilai(1) === 1 && nilai(25) === 25 && nilai(22.5) === 22.5 && nilai('') === 20 && nilai(0) === 20 && nilai(26) === 20 && nilai('x') === 20,
  J([nilai(24), nilai(0), nilai(26)]));
pasok('aturanToko', []);
var a = susunAturSistem('peran', { sisaSetengahKg: '22' }, W); var aLain = susunAturSistem('peran', { jatahBen: '40' }, W); var a0 = susunAturSistem('peran', { sisaSetengahKg: '0' }, W); var a26 = susunAturSistem('peran', { sisaSetengahKg: '26' }, W);
ok('S3: SIMPAN ATURAN menulis sisaSetengahKg 22; setelan lain membawa bawaan 20; 0 & 26 ditolak "Sisa karung yang boleh dijual ½ karung harus 1–25 kg"',
  !a.tolak && a.dokumen[0].data.sisaSetengahKg === 22 && !aLain.tolak && aLain.dokumen[0].data.sisaSetengahKg === 20 && a0.tolak === 'Sisa karung yang boleh dijual ½ karung harus 1–25 kg' && a26.tolak === a0.tolak,
  J([a.tolak, a.dokumen && a.dokumen[0].data.sisaSetengahKg, a0.tolak, a26.tolak]));

// ================= R · RAK & LEMBAR =================
atur();
var cS = c('Merek Susut');
ok('R1: sisa 24 kg ≥ 20 → chip bebas 0,5 karung, teks "0.5 karung (½ dari sisa 24 kg)"; maksUntuk 0,5; harga chip = karung 50 kg Rp750.000',
  cS && cS.sisa === 0.5 && cS.sisaTeks === '0.5 karung (½ dari sisa 24 kg)' && maksUntuk(cS) === 0.5 && cS.harga === 750000, J(cS && [cS.sisa, cS.sisaTeks, cS.harga]));
ok('R2: kalimat lembar Jumlah menyebut seluruh sisa 24 kg, buku jadi 0, dan setelan owner 20 kg', /½ karung = SELURUH sisa 24 kg/.test(sisaSetengahTeks(cS)) && /buku Merek Susut jadi 0/.test(sisaSetengahTeks(cS)) && /sisa ≥ 20 kg/.test(sisaSetengahTeks(cS)), sisaSetengahTeks(cS));
atur(25); var c25 = c('Merek Susut'); atur(24); var c24 = c('Merek Susut'); atur(24.5); var c245 = c('Merek Susut');
ok('R3: batas 25 → tidak (24 < 25), chip habis & kalimat kosong; batas tepat 24 → boleh; batas 24,5 → tidak', c25.sisa === 0 && maksUntuk(c25) === 0 && sisaSetengahTeks(c25) === '' && c24.sisa === 0.5 && c245.sisa === 0, J([c25.sisa, c24.sisa, c245.sisa]));
atur();

// ================= K · KERANJANG =================
var tolak1 = masukkan(Object.assign({}, s, { pilih: c('Merek Susut') }), 1);
ok('K0: 1 karung ditolak "Yang bebas dijual sekarang 0,5 karung, diminta 1 karung"', /Yang bebas dijual sekarang 0,5 karung, diminta 1 karung/.test(tolak1.kabar || ''), J(tolak1));
var b1 = jual('Merek Susut', 0.5); var t1 = b1 && b1.trx;
ok('K1: ½ karung masuk = SELURUH sisa: totalKg 24, sisaSetengahKg 24, jumlahKarung 0,5, uang = ½ × Rp750.000 = Rp375.000', t1 && t1.totalKg === 24 && t1.sisaSetengahKg === 24 && t1.jumlahKarung === 0.5 && t1.hargaTotal === 375000, J(t1));
var cS2 = c('Merek Susut');
ok('K2: sesudah masuk keranjang chip habis (sisa 0, tanpa ½ lagi)', cS2.sisa === 0 && maksUntuk(cS2) === 0, J([cS2.sisa, cS2.sisaTeks]));
var nS = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); var dS = dokP(nS).filter(function (d) { return d.merkSumber === 'Merek Susut'; })[0];
ok('K3: nota: dokumen penjualan totalKg 24 + sisaSetengahKg 24 + hppTotalSaatJual > 0', dS && dS.totalKg === 24 && dS.sisaSetengahKg === 24 && dS.hppTotalSaatJual > 0, J(dS));
terapkanKeCache(nS.dokumen);
ok('K4: sesudah nota tercatat buku Merek Susut = 0 kg', buku('Merek Susut') === 0, buku('Merek Susut'));
ulang();
// 1 karung lagi datang (50 kg) → buku 74: 1,5 karung = 50 + 24
pasok('batchMasuk', JSON.parse(J(KOTAK.batchMasuk)).concat([{ id: 'bS2', tanggal: '2026-10-01', caraBayar: 'tunai', biayaBongkar: 0, merkList: [{ merk: 'Merek Susut', satuan: 'karung', beratKarung: 50, jumlahKarung: 1, totalKg: 50, subtotalHarga: 700000, hargaPerKg: 14000 }] }]));
atur();
var c74 = c('Merek Susut');
ok('K6: buku 74 kg → chip 1,5 karung (½ dari sisa 24 kg); 1 karung biasa = 50 kg tanpa tanda', c74.sisa === 1.5 && c74.sisaTeks === '1.5 karung (½ dari sisa 24 kg)', J([c74.sisa, c74.sisaTeks]));
var bU = jual('Merek Susut', 1);
ok('K7: 1 karung → totalKg 50, tanpa sisaSetengahKg', bU.trx.totalKg === 50 && !('sisaSetengahKg' in bU.trx), J(bU.trx));
terap(ubahJumlahBaris(s, bU.id, 0.5)); var tU = baris(bU.id).trx;
ok('K8: ubah jumlah +0,5 → 1,5 karung = 74 kg (sisaSetengahKg 24), uang 1,5 × 750.000', tU.jumlahKarung === 1.5 && tU.totalKg === 74 && tU.sisaSetengahKg === 24 && tU.hargaTotal === 1125000, J(tU));
terap(ubahJumlahBaris(s, bU.id, -0.5)); var tU2 = baris(bU.id).trx;
ok('K9: ubah jumlah −0,5 → kembali 1 karung = 50 kg, tanda sisa lepas', tU2.jumlahKarung === 1 && tU2.totalKg === 50 && !(Number(tU2.sisaSetengahKg) > 0), J(tU2));
var cAda = c('Merek Susut');
ok('K10: dengan 1 karung di keranjang, chip tinggal 0,5 karung (½ dari sisa 24 kg)', cAda.sisa === 0.5 && cAda.sisaTeks === '0.5 karung (½ dari sisa 24 kg)', J([cAda.sisa, cAda.sisaTeks]));
ulang();

// ================= T · BUKU BERTIMBANG (berat asli) =================
atur();
var cT = c('Merek Timbang');
ok('T1: buku bertimbang 22 kg asli (½ karung = 24 kg asli) → chip 0,5 karung (½ dari sisa 22 kg)', cT.sisa === 0.5 && cT.sisaTeks === '0.5 karung (½ dari sisa 22 kg)', J([cT.sisa, cT.sisaTeks, baMaksKarung('Merek Timbang', 50, 0)]));
var bT = jual('Merek Timbang', 0.5);
ok('T2: ½ karung masuk = 22 kg (sisaSetengahKg 22)', bT.trx.totalKg === 22 && bT.trx.sisaSetengahKg === 22, J(bT.trx));
var pT = pecahItemsWadah([bT.trx], s);
ok('T3: kg nota (pecahItemsWadah, berat asli) tetap 22 kg — bukan ½ × 48', pT.length === 1 && pT[0].totalKg === 22, J(pT));
var nT = susunNotaDokumen(Object.assign({}, s, { uang: 1e6 }), W); terapkanKeCache(nT.dokumen);
ok('T4: sesudah nota buku Merek Timbang = 0', buku('Merek Timbang') === 0, buku('Merek Timbang'));
atur(); pasok('aturanToko', [{ id: 'peran', sisaSetengahKg: 23 }]); baru(null);
ok('T5: (buku sudah 0) chip Merek Timbang habis', c('Merek Timbang').sisa === 0, J(c('Merek Timbang').sisa));
print(J({ lulus: lulus, gagal: gagal }));
"""


def _jalan(teks, kotak=None):
    js = bundel_baru.PRELUDE + ''.join('\n// ===== ' + p + ' =====\n' + bundel_baru.polos(teks[p]) for p in MODUL)
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(JAM + js + '\nvar KOTAK = ' + json.dumps(kotak or KOTAK) + ';\n' + SKENARIO); p = f.name
    r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta')); os.unlink(p)
    out = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else ''
    if r.returncode != 0 or not out.startswith('{'): return 0, ['JSC JATUH: ' + (r.stderr or r.stdout)[-900:]]
    h = json.loads(out); return h['lulus'], h['gagal']


# Menu ASLI › Peran & persetujuan › Atur (bundel modul ES di jsc, lingkungan DOM longgar — tanpa peramban)
MN = 'baru/js/layar/menu.js'
TAMPIL_MENU = KG.TAMPIL_MENU[:KG.TAMPIL_MENU.index('try {')] + r"""
try {
  var A = new __El('main'); var L = __E['baru/js/layar/menu.js'].pasangLayarMenu(A, opsi); L.tampilkan(true); __tuntas(); __sisa(); L.buka('peran'); __tuntas(); __sisa();
  var h0 = A.__html || '';
  ok('MENU: ringkasan pintu Atur menyebut "sisa karung ≥ 20 kg dijual ½ karung" (bawaan)', pintu(h0).indexOf('sisa karung ≥ 20 kg dijual ½ karung') >= 0, pintu(h0).slice(0, 700));
  aksi('bukaAtur'); var h1 = A.__html || ''; var b1 = baris(h1, 'at-sisaSetengahKg');
  ok('MENU: Atur Peran — baris angka "Sisa karung yang boleh dijual ½ karung, paling sedikit …" berisi 20, diketik lewat aturKetik kolom sisaSetengahKg, satuan kg',
    b1.indexOf('Sisa karung yang boleh dijual ½ karung, paling sedikit') >= 0 && b1.indexOf('value="20"') >= 0 && b1.indexOf('data-ketik="aturKetik" data-kolom="sisaSetengahKg"') >= 0 && b1.indexOf('kg') >= 0, b1 || h1.slice(0, 900));
  ketik('sisaSetengahKg', '22'); var st = aksi('simpanAtur');
  var dok = [].concat.apply([], TULIS).filter(function (x) { return x.koleksi === 'aturanToko' && String(x.data.id) === 'peran'; })[0];
  ok('MENU: ketik 22 → SIMPAN ATURAN menulis aturanToko/peran.sisaSetengahKg = 22 (karung gratis ikut utuh), ngAtur().sisaSetengahKg = 22',
    st === 'ok' && !!dok && dok.data.sisaSetengahKg === 22 && dok.data.karungGratisHarian === 5 && NGL.ngAtur().sisaSetengahKg === 22, J([st, dok && dok.data, NGL.ngAtur().sisaSetengahKg]));
  ok('MENU: sesudah simpan ringkasan menyebut "sisa karung ≥ 22 kg dijual ½ karung"', pintu(A.__html || '').indexOf('sisa karung ≥ 22 kg dijual ½ karung') >= 0, pintu(A.__html || '').slice(0, 600));
} catch (e) { ok('MENU: layar tidak jatuh', false, String(e && e.stack || e)); }
print('@@HASIL@@' + J(H));
"""


def jalan_menu(ganti=None):
    import modul_es  # noqa: E402
    import uji_layar_mulus as ULM  # noqa: E402
    js, _, _ = modul_es.bundel([MN], ULM.LINGKUNGAN, ganti or None)
    kode = js + '\nvar KOTAK = ' + json.dumps(KG.KOTAK_G) + ';\n' + TAMPIL_MENU
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(kode); p = f.name
    try: r = subprocess.run([JSC, p], capture_output=True, text=True, env=dict(os.environ, TZ='Asia/Jakarta'), timeout=600)
    finally: os.unlink(p)
    out = r.stdout or ''; i = out.find('@@HASIL@@')
    if i < 0: return 0, ['MENU: JSC JATUH ' + (r.stderr or out)[-900:]]
    cek = json.loads(out[i + 9:].strip().split('\n')[0])['cek']
    return sum(1 for c in cek if c['ok']), [c['nama'] + (' → ' + c['ket'] if c['ket'] else '') for c in cek if not c['ok']]


def muat():
    return dict((p, open(os.path.join(AKAR, p), encoding='utf-8').read()) for p in MODUL)


JL = 'baru/js/layar/jual-logika.js'; NG = 'baru/js/layar/nego-logika.js'; SS = 'baru/js/layar/sistem-logika.js'
RUSAK = [
    ('maksUntuk tanpa ½ dari sisa', JL, "return m !== null && sisaSetengahInfo(chip, m) ? m + 0.5 : m; }", "return m; }"),
    ('batas owner diabaikan (sisa berapa pun)', JL, "return kg >= batas - 1e-9 && kg < berat / 2 - 1e-9 && kg > 0 ? { kg, batas } : null;", "return kg < berat / 2 - 1e-9 && kg > 0 ? { kg, batas } : null;"),
    ('keranjang & parkir tidak dikurangkan dari sisa', JL, "const kg = Math.round(((Number(st.sisaKg) || 0) - dip - kgN) * 1000) / 1000;", "const kg = Math.round(((Number(st.sisaKg) || 0) - kgN) * 1000) / 1000;"),
    ('karung biasa tidak dikurangkan dari sisa', JL, "const kg = Math.round(((Number(st.sisaKg) || 0) - dip - kgN) * 1000) / 1000;", "const kg = Math.round(((Number(st.sisaKg) || 0) - dip) * 1000) / 1000;"),
    ('½ karung susut ditulis 25 kg (bukan seluruh sisa)', JL, "const kgK = sS ? Math.round((kgB + sS) * 1000) / 1000 : kgB;", "const kgK = sS ? Math.round((kgB + 25) * 1000) / 1000 : kgB;"),
    ('tanda sisaSetengahKg tidak ditulis ke baris', JL, "    if (sS) t.sisaSetengahKg = sS;", "    if (false) t.sisaSetengahKg = sS;"),
    ('masukkan tidak menghitung sisa', JL, "const sisaKg = chip.jalur === 'karung' ? kgSisaSetengah(chip, j) : 0;   // owner 15 Des 2026: ½ karung dari sisa susut (keranjang", "const sisaKg = 0;   // (keranjang"),
    ('ubah jumlah tidak memasang / melepas tanda sisa', JL, "const sisaKg = chip.jalur === 'karung' ? kgSisaTanpaBaris(s, id, chip, j) : 0;", "const sisaKg = Number(b.trx.sisaSetengahKg) || 0;"),
    ('sisa dihitung dengan baris itu sendiri di keranjang', JL, "  const kg = kgSisaSetengah(chip, j); sinkronKeranjang(s);\n  return kg;", "  sinkronKeranjang(s); const kg = kgSisaSetengah(chip, j);\n  return kg;"),
    ('jumlah lain dari biasa + ½ ikut ditandai sisa', JL, "return ss && Math.abs((Number(j) || 0) - (m + 0.5)) < 1e-9 ? ss.kg : 0;", "return ss ? ss.kg : 0;"),
    ('nota berat asli menimpa ½ susut jadi ½ × 48', JL, "const nB = (Number(t.jumlahKarung) || 0) - (sS > 0 ? 0.5 : 0);", "const nB = (Number(t.jumlahKarung) || 0);"),
    ('chip tidak menyebut ½ dari sisa', JL, "const sisa = ss ? m + 0.5 : m;\n", "const sisa = m;\n"),
    ('kalimat lembar tidak menyebut setelan owner', JL, "+ String(ss.batas).replace('.', ',') + ' kg boleh dijual ½ karung (Menu › Toko ini › Peran & persetujuan › Atur)';", "+ ' kg';"),
    ('setelan owner tidak dibaca (selalu 20)', NG, "sisaSetengahKg: Number(d.sisaSetengahKg) >= 1 && Number(d.sisaSetengahKg) <= 25 ? Number(d.sisaSetengahKg) : NG_BAWAAN.sisaSetengah,", "sisaSetengahKg: NG_BAWAAN.sisaSetengah,"),
    ('bawaan bukan 20', NG, "karungGratis: 5, sisaSetengah: 20 };", "karungGratis: 5, sisaSetengah: 15 };"),
    ('SIMPAN ATURAN tanpa batas bawah', SS, "const n = ssAngka(isi.sisaSetengahKg !== undefined ? isi.sisaSetengahKg : A.sisaSetengahKg, 1, 25);", "const n = ssAngka(isi.sisaSetengahKg !== undefined ? isi.sisaSetengahKg : A.sisaSetengahKg, 0, 25);"),
    ('SIMPAN ATURAN membuang sisaSetengahKg', SS, "else o.sisaSetengahKg = Math.round(n * 10) / 10; }", "}"),
    ('setelan bawaan sistem tanpa sisaSetengahKg', SS, "karungGratisHarian: NG_BAWAAN.karungGratis, sisaSetengahKg: NG_BAWAAN.sisaSetengah,", "karungGratisHarian: NG_BAWAAN.karungGratis,"),
]
RUSAK_MENU = [
    ('Menu: baris angka sisa ½ karung tidak tergambar', {MN: [("angka('sisaSetengahKg', 'Sisa karung yang boleh dijual ½ karung, paling sedikit (susut pemasok, mis. sisa 24 kg dari karung 50 kg · 1–25)', 'kg'), ", "")]}),
    ('Menu: draf Atur tidak membawa setelan sisa', {MN: [("sisaSetengahKg: String(a.sisaSetengahKg), ", "")]}),
    ('Menu: ringkasan pintu tanpa sisa ½ karung (dua pintu Atur peran)', {MN: [(" + ' · sisa karung ≥ ' + String(P.sisaSetengahKg).replace('.', ',') + ' kg dijual ½ karung')}`; }\n", ")}`; }\n"),
                                                                          (" + ' · sisa karung ≥ ' + String(P.sisaSetengahKg).replace('.', ',') + ' kg dijual ½ karung')}`;\n", ")}`;\n")]}),
    ('Menu: ssPeran tanpa sisaSetengahKg', {SS: [("karungGratisHarian: A.karungGratisHarian, sisaSetengahKg: A.sisaSetengahKg,", "karungGratisHarian: A.karungGratisHarian,")]}),
]

if __name__ == '__main__':
    teks = muat()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, berkas, a, b in RUSAK:
            if teks[berkas].count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(teks[berkas].count(a)) + '×)'); kode = 3; continue
            T = dict(teks); T[berkas] = T[berkas].replace(a, b)
            l, g = _jalan(T)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, ganti in RUSAK_MENU:
            try: l, g = jalan_menu(ganti)
            except AssertionError as e: print('KONTROL BASI  ' + nama + ' — ' + str(e)); kode = 3; continue
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = _jalan(teks); l2, g2 = jalan_menu(); g = g + g2
    print('SISA SUSUT DIJUAL ½ KARUNG (owner 15 Des 2026, kotak pasir): %d lulus · %d gagal (logika %d · Menu asli %d)' % (l + l2, len(g), l, l2))
    for x in g: print('   ✗ ' + x[:700])
    sys.exit(2 if g else 0)
