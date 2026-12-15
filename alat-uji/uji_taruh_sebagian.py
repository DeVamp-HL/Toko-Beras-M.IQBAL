#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_taruh_sebagian.py — KG BEBAS DI BELAKANG WADAH (owner 15 Des 2026, Apple Notes "Catatan sistem"). KOTAK PASIR (angka contoh), jsc saja, TANPA peramban.

Kata owner (tangkapan Stok › Wadah literan, deretan karung terbuka W1 → W8 + 1 karung lepas): "gak ada patokan khusus untuk 50 kg saja, artinya gua bisa
masukin sesuai dengan kondisi dilapangan bisa 5/10/15/20/25 kg." Keputusan owner 15 Des: tombol 5/10/15/20/25 + ketik, bawaan tetap 1 karung penuh.
  · wbDokBukaKB / susunBukaKarung opsi.kg: buku merek turun sebanyak kg itu (bukan 50), karung belakang +kg itu, catatan karung {kg, penuhKg, sebagian};
    kg kosong / 0 / ≥ berat karung = 1 karung penuh (cara lama, catatan byte-sama tanpa penuhKg & sebagian);
  · karung SEBAGIAN tidak jadi karung bekas saat habis (karung asalnya masih di gudang) — karung penuh tetap +1 seperti biasa;
  · wadah tidak aktif (tanpa buku sendiri) & karung bahan campuran juga menerima kg pilihan;
  · layar Stok: tombol kg cepat, kotak ketik, kalimat jujur, tombol "Taruh 10 kg …", kg ikut ke ketukan "tandai" (statis).

    python3 alat-uji/uji_taruh_sebagian.py            → N lulus · 0 gagal
    python3 alat-uji/uji_taruh_sebagian.py --kontrol  → kerusakan wajib ketahuan (keluar 3 kalau ada yang diam / basi)
"""
import os, re, sys, json
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import uji_wadah_bernama, uji_wadah_satu_buku, uji_wadah_stok_sendiri  # noqa: E402
import uji_karung_bekas_lahir as KL  # noqa: E402

KOTAK = KL.KOTAK; JAM_TETAP = KL.JAM_TETAP

SKENARIO = uji_wadah_satu_buku.BANTU + r"""
var gagal = [], lulus = 0;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
var nId = 9000; var W = { tanggal: '2026-09-21', jam: '10:00', kini: '2026-09-21T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var kb = function () { var s = hitungStokBahanLiteran().karungbekas || {}; return s.sisaPcs || 0; };
var lahirDok = function (R) { return dok(R, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; }); };
var terap = function (R) { if (R.hapus) terapkanKeCache(R.hapus.map(function (x) { return { koleksi: x.koleksi, hapus: x.id }; })); terapkanKeCache(R.dokumen || []); return R; };
var krDok = function (R) { return dok(R, 'wadahLiteran').filter(function (d) { return d.tipe === 'karung'; }); };
var KBA = KB('Angsa', 'Angsa');
terap(wbSusunAktifkan('Angsa', W));

// ---- 1 · wadah aktif: taruh 10 kg
var b0 = B2(buku('Angsa')); var R1 = susunBukaKarung('Angsa', W, 'Angsa', null, { kg: 10 }); var k1 = krDok(R1);
ok('1a: taruh 10 kg Angsa di belakang wadah aktif: satu catatan karung kg 10, penuhKg 50, sebagian; pindah buku 10 kg; kabar "10 kg Angsa (sebagian karung 50 kg) … ditaruh"',
  !R1.tolak && k1.length === 1 && k1[0].kg === 10 && k1[0].penuhKg === 50 && k1[0].sebagian === true && /^10 kg Angsa \(sebagian karung 50 kg\) diambil dari tumpukan gudang, ditaruh di belakang wadah Angsa/.test(R1.patch.kabar), J([R1.tolak, k1, R1.patch && R1.patch.kabar]));
terap(R1);
ok('1b: buku Angsa turun 10 kg (bukan 50), karung belakang +10', B2(buku('Angsa')) === B2(b0 - 10) && B2(buku(KBA)) === 10, J([b0, buku('Angsa'), buku(KBA)]));
var K1 = kb(); var S1 = susunSamakanKarung(KBA, '0', W, 'Angsa');
ok('1c: karung sebagian disamakan 0 (habis) → TIDAK jadi karung bekas', !S1.tolak && !lahirDok(S1).length && !S1.karungBekas, J([S1.tolak, lahirDok(S1)]));
terap(S1); ok('1d: buku karung bekas tetap', kb() === K1, J([K1, kb()]));

// ---- 2 · karung penuh tetap seperti dulu (byte-sama: tanpa penuhKg / sebagian), habis → +1
var R2 = susunBukaKarung('Angsa', W, 'Angsa', null, {}); var k2 = krDok(R2);
ok('2a: tanpa kg = 1 karung penuh: catatan kg 50 TANPA penuhKg & sebagian; kabar "Satu karung Angsa 50 kg … dibuka"', !R2.tolak && k2.length === 1 && k2[0].kg === 50 && !('penuhKg' in k2[0]) && !('sebagian' in k2[0]) && /^Satu karung Angsa 50 kg diambil dari tumpukan gudang, dibuka di belakang wadah Angsa/.test(R2.patch.kabar), J([k2, R2.patch && R2.patch.kabar]));
terap(R2); var S2 = susunSamakanKarung(KBA, '0', W, 'Angsa');
ok('2b: karung penuh disamakan 0 → +1 karung bekas (seperti dulu)', lahirDok(S2).length === 1 && String(lahirDok(S2)[0].karungId) === String(k2[0].id), J(lahirDok(S2)));
terap(S2);
var R2c = susunBukaKarung('Angsa', W, 'Angsa', null, { kg: 50 }); var R2d = susunBukaKarung('Angsa', W, 'Angsa', null, { kg: 0 }); var R2e = susunBukaKarung('Angsa', W, 'Angsa', null, { kg: 60 });
ok('2c: kg 50 / 0 / 60 (≥ berat) = 1 karung penuh biasa', [R2c, R2d, R2e].every(function (r) { var k = krDok(r); return !r.tolak && k.length === 1 && k[0].kg === 50 && !k[0].sebagian; }), J([krDok(R2c), krDok(R2d), krDok(R2e)]));
ok('2d: wbKgTaruh: 25 → 25 · 24,5 → 24,5 · 0 / kosong / 50 / 60 / bukan angka → 0', wbKgTaruh({ kg: 25 }, 50) === 25 && wbKgTaruh({ kg: 24.5 }, 50) === 24.5 && wbKgTaruh({ kg: 0 }, 50) === 0 && wbKgTaruh({}, 50) === 0 && wbKgTaruh({ kg: 50 }, 50) === 0 && wbKgTaruh({ kg: 60 }, 50) === 0 && wbKgTaruh({ kg: 'x' }, 50) === 0);

// ---- 3 · dua karung sebagian + penuh di kolam yang sama: yang penuh habis → +1, yang sebagian tidak
var R3a = susunBukaKarung('Angsa', W, 'Angsa', null, {}); terap(R3a); var R3b = susunBukaKarung('Angsa', W, 'Angsa', null, { kg: 15 }); terap(R3b);
var S3 = susunSamakanKarung(KBA, '0', W, 'Angsa'); var l3 = lahirDok(S3);
ok('3: kolam berisi karung penuh (50) + sebagian (15), disamakan 0 → hanya karung penuh yang jadi karung bekas', l3.length === 1 && String(l3[0].karungId) === String(krDok(R3a)[0].id), J(l3));
terap(S3);

// ---- 4 · karung bahan campuran (tanpa wadah) & wadah yang belum aktif menerima kg pilihan
var R4 = susunBukaKarung('Angsa', W, '', null, { kg: 20 }); var k4 = krDok(R4);
ok('4a: karung bahan campuran 20 kg: catatan lepas kg 20, penuhKg 50, sebagian; kabar "20 kg Angsa (sebagian karung 50 kg)"', !R4.tolak && k4.length === 1 && k4[0].kg === 20 && k4[0].penuhKg === 50 && k4[0].sebagian === true && k4[0].lepas === true && /^20 kg Angsa \(sebagian karung 50 kg\)/.test(R4.patch.kabar), J([k4, R4.patch && R4.patch.kabar]));
ok('4b: gudang (adegan): berat karung tetap 50, tumpukan turun 20 kg', R4.gudang.kgKarung === 50 && B2(R4.gudang.dariKg - R4.gudang.keKg) === 20, J(R4.gudang));
print(J({ lulus: lulus, gagal: gagal }));
"""


def statis(teks=None):
    t = teks or {}
    def baca(p): return t[p] if p in t else open(os.path.join(AKAR, p), encoding='utf-8').read()
    sj = baca('baru/js/layar/stok.js'); g = []; n = 0
    cek = [
        ('layar: kg cepat 5/10/15/20/25', 'const KR_KG_CEPAT = [5, 10, 15, 20, 25];'),
        ('layar: tombol kg & kotak ketik di "Karung di belakang"', 'data-aksi="krKg" data-kg="${n}">${n} kg</div>`)}<input class="ketik-nama sempit" id="krKg" type="text" inputmode="decimal" placeholder="kg lain"'),
        ('layar: bawaan 1 karung penuh', 'data-aksi="krKg" data-kg="">1 karung penuh · ${berat} kg</div>'),
        ('layar: kalimat jujur karung sebagian', 'karung ini tidak dihitung karung bekas saat habis (karung asalnya masih di gudang)'),
        ('layar: tombol "Taruh N kg …"', "'Taruh ' + DESIMAL(kgTaruh(L.beratKarungBuka(bukaMerk))) + ' kg ' + nkAsal"),
        ('aksi: kg ikut ke susunBukaKarung (bukan kemasan adukan)', "const kg = wadah && !(asal && asal.jenis === 'adukan') ? kgTaruh() : 0;"),
        ('aksi: kg ikut ke ketukan tandai', "Object.assign({ tandai: true }, stafKb(), t.kg ? { kg: t.kg } : {})"),
        ('aksi: kg dibuang sesudah tersimpan', "if (await tulis(r)) { set({ krKg: '' }); sesudahBukaKarung(merk, wadah, r); }"),
    ]
    for nama, frasa in cek:
        n += 1
        if frasa not in sj: g.append(nama)
    return n - len(g), g


WB = 'baru/js/layar/wadah-bernama-logika.js'; JL = 'baru/js/layar/jual-logika.js'
RUSAK = [
    ('kg pilihan diabaikan (selalu 1 karung)', "const berat = beratKarungBuka(M); const kgPilih = wbKgTaruh(opsi, berat);", "const berat = beratKarungBuka(M); const kgPilih = 0;"),
    ('karung sebagian tetap jadi karung bekas', "if (kembali || berdiri[id] || sudah(id) || dicatat[id] || k.sebagian) return;", "if (kembali || berdiri[id] || sudah(id) || dicatat[id]) return;"),
    ('catatan karung tanpa tanda sebagian', "kgPilih ? { penuhKg: berat, sebagian: true } : {}, opsi && opsi.otomatis", "{}, opsi && opsi.otomatis"),
    ('kg ≥ berat ikut dianggap sebagian', "v > 0.004 && v < (Number(berat) || 50) - 0.004 ? wbB2(v) : 0;", "v > 0.004 ? wbB2(v) : 0;"),
    ('bahan campuran: kg pilihan diabaikan', "const berat = beratKarungBuka(merk); const kgPilih = wbKgTaruh(opsi, berat); const kg = kgPilih || berat;", "const berat = beratKarungBuka(merk); const kgPilih = 0; const kg = kgPilih || berat;"),
    ('bahan campuran: catatan tanpa tanda sebagian', "kg }, kgPilih ? { penuhKg: berat, sebagian: true } : {}, di ? { wadah: di }", "kg }, {}, di ? { wadah: di }"),
    ('kabar wadah aktif tetap "Satu karung"', "patch: { kabar: (b.kg < b.berat - 0.004 ? wdKG(b.kg) + ' ' + merk + ' (sebagian karung ' + b.berat + ' kg)' : 'Satu karung ' + merk + ' ' + b.berat + ' kg')", "patch: { kabar: ('Satu karung ' + merk + ' ' + b.berat + ' kg')"),
    ('adegan gudang memakai kg sebagian sebagai berat karung', "gudang: { merk, kgKarung: berat, dariKg: t.kg,", "gudang: { merk, kgKarung: kg, dariKg: t.kg,"),
]
RUSAK_STATIS = [
    ('layar tanpa kg cepat', 'baru/js/layar/stok.js', 'const KR_KG_CEPAT = [5, 10, 15, 20, 25];', 'const KR_KG_CEPAT = [];'),
    ('tandai kehilangan kg', 'baru/js/layar/stok.js', "Object.assign({ tandai: true }, stafKb(), t.kg ? { kg: t.kg } : {})", "Object.assign({ tandai: true }, stafKb())"),
]


def jalan(js):
    h, e = uji_wadah_bernama.jalan(JAM_TETAP + js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + e]
    return h['lulus'], h['gagal']


if __name__ == '__main__':
    js = uji_wadah_stok_sendiri.bundel()
    if '--kontrol' in sys.argv:
        kode = 0
        for nama, a, b in RUSAK:
            if js.count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(js.count(a)) + '×)'); kode = 3; continue
            l, g = jalan(js.replace(a, b))
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        for nama, berkas, a, b in RUSAK_STATIS:
            t = open(os.path.join(AKAR, berkas), encoding='utf-8').read()
            if t.count(a) != 1: print('KONTROL BASI  ' + nama + ' (' + str(t.count(a)) + '×)'); kode = 3; continue
            l, g = statis({berkas: t.replace(a, b)})
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:150] if g else '-'))
            if not g: kode = 3
        sys.exit(kode)
    l, g = jalan(js); l2, g2 = statis(); g = g + g2
    print('KG BEBAS DI BELAKANG WADAH (owner 15 Des 2026, kotak pasir): %d lulus · %d gagal (logika %d · statis %d)' % (l + l2, len(g), l, l2))
    for x in g: print('   ✗ ' + x[:700])
    sys.exit(2 if g else 0)
