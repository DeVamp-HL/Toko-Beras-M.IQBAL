#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_wadah_satu_buku.py — putaran 39: WADAH LITERAN SATU BUKU PER KOTAK (keputusan owner 29 Sep 2026, docs/peta-wadah-satu-buku.md §8).
  · Karung di belakang wadah AKTIF = buku mesin sendiri 'Karung belakang <wadah> · <merek>' (data/toko.js): buka karung = pindah buku merek → karung
    belakang (tumpukan gudang turun DI BUKU), tuang / takar = pindah buku karung belakang → wadah. Kolam catatan tetap ditulis bernama kuncinya
    (merkAsal = merek pemasok); selisih kolam vs buku DISEBUT (wbSelisihWadah).
  · Isi ulang TIGA KETUKAN (wbSusunIsiUlangTiga): merek asal × 1 karung / ½ karung / kg (koma) — karung belakang dipakai dulu, kurang → karung baru dibuka
    sebanyak yang perlu; melewati batas menggunung DITOLAK; wadah belum aktif DITOLAK. Panel − / + takar lama tetap (susunTakarWadah): sumber merek biasa
    dinormalkan ke kunci karung belakang, karung lama bernama merek yang masih cukup dipakai dulu.
  · Buku merek asal kurang → { tolak, perluTandai } tanpa dokumen; ketukan kedua opsi.tandai → pindah bertanda perluCocokkan + selisihKg + selisihPerMerk,
    buku merek dibiarkan minus; tuntas = cocokkan merek itu bertanggal ≥ dokumen (wbPindahTembusBelumCocok → L.notaTembusBelumCocok → pita Jual & kartu
    keempat Gudang 'tembus|<merek>').
  · Aktivasi PER WADAH dari daftar (wbDaftarAktivasi / wbSusunAktifkan): belum dicocokkan / bagian minus → tidak bisa; karung lama bernama merek di
    belakangnya ikut jadi buku karung belakang; nilai stok, laba, tumpukan tidak bergeser (pindah buku, modal ikut).
  · Komposisi & banding = TURUNAN riwayat isi ulang (wbKomposisiTurunan), disebar sebanding buku wadah — bukan angka kedua.
  · Cek wadah tutup toko (wbCekHari / wbSusunCek): sesuai · lupa isi ulang · dikosongkan (= sisihkan seluruh buku ke karung wadah tanpa timbang).
  · Tutup buku membawa tanda karungBelakang/merkAsal; katalog HP kasir & daftar merek tidak memuat kunci karung belakang; penjaga perangkat = rules v5.
KOTAK PASIR (ANGKA CONTOH), jam dikunci 21 Sep 2026 10:00 WIB. Cadangan toko di _privat/ (dilewati bila tidak ada): aktivasi semua wadah disimulasikan —
identitas per wadah & per merek asal, nilai stok/laba tidak bergeser, isi ulang & jual contoh, kunci karung belakang tidak bocor; ASAP GLOBAL laporan
byte-sama kode main (uji_wadah_bernama.asap_global).

    python3 alat-uji/uji_wadah_satu_buku.py            → N lulus · 0 gagal
    python3 alat-uji/uji_wadah_satu_buku.py --kontrol  → logika yang dirusak wajib ketahuan (keluar 3 kalau ada yang diam)
"""
import os, sys, json
SINI = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.abspath(os.path.join(SINI, '..'))
sys.path.insert(0, SINI)
import uji_wadah_bernama  # noqa: E402
import uji_wadah_stok_sendiri  # noqa: E402

MODUL = uji_wadah_stok_sendiri.MODUL
JAM_TETAP = "var __KINI = new Date('2026-09-21T10:00:00+07:00').getTime(); Date.now = function () { return __KINI; };\n"
brs = uji_wadah_bernama.brs

KOTAK = {
  # satu kedatangan: NG 10, Kumala 4, Angsa 4, Tawon 1 karung 50 kg; Beo 1 karung 25 kg (merek yang hanya pernah datang 25 kg → satu karung = 25 kg)
  'batchMasuk': [{'id': 'b1', 'tanggal': '2026-09-10', 'jam': '08:00', 'pemasok': 'PEMASOK CONTOH', 'caraBayar': 'tunai', 'biayaBongkar': 0,
                  'merkList': [brs(1, 'NG', 10, 12000), brs(2, 'Kumala', 4, 11000), brs(3, 'Angsa', 4, 13000), brs(4, 'Tawon', 1, 12500), brs(5, 'Beo', 1, 14000, 25)]}],
  # lima wadah (belum ada yang aktif):
  #  W1 IR64 Apex  = isi 50 (NG 30 + Kumala 20) + karung LAMA bernama merek Kumala 50 kg di belakangnya      → bisa & cukup
  #  W2 Angsa      = titik samakan 0 kg                                                                     → bisa & cukup (tanpa pindah)
  #  W3 Campur Dua = isi 10 (NG 5 + Kumala 5), lalu 8,2 kg NG terjual dari wadah itu → bagian NG minus       → tidak bisa
  #  W4 Kosong Satu = belum pernah dicocokkan                                                               → tidak bisa
  #  W5 Tawon Super = isi 55 (Tawon) + karung lama Tawon sisa 30; buku Tawon cuma 50 → kurang 35            → bisa, tidak cukup (tandai)
  'wadahLiteran': [{'id': 100, 'tanggal': '2026-09-01', 'jam': '07:00', 'tipe': 'atur', 'penuhKg': 50, 'puncakKg': 60, 'isiUlangKg': 10, 'takarKg': 1.8, 'sisihKg': 10,
                    'daftar': ['IR64 Apex', 'Angsa', 'Campur Dua', 'Kosong Satu', 'Tawon Super']},
                   {'id': 101, 'tanggal': '2026-09-19', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'IR64 Apex', 'isiKg': 50, 'komposisi': {'NG': 30, 'Kumala': 20}},
                   {'id': 102, 'tanggal': '2026-09-19', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'Angsa', 'isiKg': 0},
                   {'id': 103, 'tanggal': '2026-09-19', 'jam': '07:30', 'tipe': 'karung', 'merk': 'Kumala', 'kg': 50, 'wadah': 'IR64 Apex'},
                   {'id': 104, 'tanggal': '2026-09-19', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'Campur Dua', 'isiKg': 10, 'komposisi': {'NG': 5, 'Kumala': 5}},
                   {'id': 105, 'tanggal': '2026-09-19', 'jam': '08:00', 'tipe': 'isi', 'wadah': 'Tawon Super', 'isiKg': 55, 'komposisi': {'Tawon': 55}},
                   {'id': 106, 'tanggal': '2026-09-18', 'jam': '07:30', 'tipe': 'karung', 'merk': 'Tawon', 'kg': 50, 'wadah': 'Tawon Super'},
                   {'id': 107, 'tanggal': '2026-09-19', 'jam': '07:40', 'tipe': 'karungIsi', 'merk': 'Tawon', 'isiKg': 30, 'wadah': 'Tawon Super'}],
  'katalogHargaLiteran': [{'id': 'IR64 Apex', 'merk': 'IR64 Apex', 'hargaPerLiter': 12000}, {'id': 'Angsa', 'merk': 'Angsa', 'hargaPerLiter': 13000},
                          {'id': 'Campur Dua', 'merk': 'Campur Dua', 'hargaPerLiter': 12500}, {'id': 'Tawon Super', 'merk': 'Tawon Super', 'hargaPerLiter': 12500}],
  'katalogHargaKarung': [{'id': 'NG', 'merk': 'NG', 'hargaPerKg': 13000}, {'id': 'Kumala', 'merk': 'Kumala', 'hargaPerKg': 12000}, {'id': 'Angsa', 'merk': 'Angsa', 'hargaPerKg': 14000},
                         {'id': 'Tawon', 'merk': 'Tawon', 'hargaPerKg': 13500}, {'id': 'Beo', 'merk': 'Beo', 'hargaPerKg': 15000}],
  # literan 10 L dari wadah Campur Dua (model 27: baris internal merkSumber NG) sesudah titik samakan → bagian NG = 5 − 8,2 = −3,2
  'penjualan': [{'id': 5003, 'tanggal': '2026-09-19', 'jam': '09:00', 'caraBayar': 'Tunai', 'jenis': 'literan', 'merkSumber': 'NG', 'namaProduk': 'Campur Dua', 'dariWadah': 'Campur Dua',
                 'jumlahLiter': 10, 'totalKg': 8.2, 'hargaTotal': 125000, 'hppTotalSaatJual': 98400}],
}

# pembantu bersama kotak pasir & asap cadangan
BANTU = r"""
var J = JSON.stringify; var B2 = function (n) { return Math.round(n * 100) / 100; }; var B3 = function (n) { return Math.round(n * 1000) / 1000; };
var s0 = function () { var s = keadaanAwal(); s.sekarang = new Date(Date.now()); return s; };
var chipL = function (k, s) { return susunRak(s || s0()).literan.find(function (c) { return c.kunci === k && c.wadahLiteran; }); };
var masuk = function (s, c, j) { var r = masukkan(Object.assign({}, s, { pilih: c }), j); return r.keranjang ? Object.assign({}, s, { keranjang: r.keranjang, urutBaris: r.urutBaris }) : Object.assign({ tolak: r.kabar }, s); };
var buku = function (m) { return (hitungStokKarungPerMerk()[m] || { sisaKg: 0 }).sisaKg; };
var hpp = function (m) { return (hitungStokKarungPerMerk()[m] || { hppTerakhirPerKg: 0 }).hppTerakhirPerKg; };
var nilai = function () { var st = hitungStokKarungPerMerk(); var v = 0; Object.keys(st).forEach(function (m) { v += st[m].sisaKg * st[m].hppTerakhirPerKg; }); return Math.round(v); };
var tump = function (m) { return B2(tumpukanGudang(m).kg); };
var dok = function (R, k) { return (R.dokumen || []).filter(function (d) { return d.koleksi === k; }).map(function (d) { return d.data; }); };
var KB = function (Wn, M) { return wbKunciKB(Wn, M); };
var kb_ = function (m) { return /^Karung belakang /.test(String(m)); };
var kgT = function (n) { return String(B2(n)).replace('.', ',') + ' kg'; };
// IDENTITAS satu wadah aktif, dari DOKUMEN: isi titik samakan + Σ takar sesudahnya − Σ literan (buku wadah) − Σ pindah keluar (sisihan/bongkar) ± penyesuaian = buku = tinggi wadah
var identitasWadah = function (Wn) {
  var kunci = wbKunci(Wn); var semua = ambilWadahLiteran(); var tanda = wdTerbaru(semua.filter(function (d) { return d.wadah === Wn && d.tipe === 'isi'; }));
  var sejak = function (x) { return !tanda || wdSesudah(x, tanda); }; var isi0 = tanda ? Number(tanda.isiKg) || 0 : 0;
  var takar = semua.reduce(function (a, t) { return a + (t.tipe === 'takar' && t.wadah === Wn && sejak(t) ? Number(t.kg) || 0 : 0); }, 0);
  var jual = ambilPenjualan().reduce(function (a, p) { return a + (!p.dibatalkan && p.jenis === 'literan' && p.merkSumber === kunci && sejak(p) ? Number(p.totalKg) || 0 : 0); }, 0);
  var keluar = ambilProduksiBerlaku().reduce(function (a, p) { return a + (p.jadiKarungUtuh && sejak(p) ? (p.sumberList || []).reduce(function (b, x) { return b + (x.merk === kunci ? Number(x.kg) || 0 : 0); }, 0) : 0); }, 0);
  var sesuai = ambilPenyesuaianStok().reduce(function (a, q) { return a + (q.merk === kunci && sejak(q) ? Number(q.selisihKg) || 0 : 0); }, 0);
  var hitung = B2(isi0 + takar - jual - keluar + sesuai); var bk = B2(buku(kunci)); var tw = tinggiWadah(Wn, null);
  var turunan = B2(wbKomposisiTurunan(Wn).daftar.reduce(function (a, x) { return a + x.kg; }, 0));
  return { W: Wn, buku: bk, hitung: hitung, tinggi: tw ? B2(tw.sisaNyataKg) : null, turunan: turunan, ok: Math.abs(hitung - bk) < 0.011 && !!tw && Math.abs(tw.sisaNyataKg - Math.max(0, bk)) < 0.011 && Math.abs(turunan - Math.max(0, bk)) < 0.02 };
};
var bocorKB = function () { var s = s0(); var r = susunRak(s); var kini = new Date(Date.now()); var hk = kartuHpp();
  return { rakKarung: r.karung.filter(function (c) { return kb_(c.kunci); }).length, repack: r.repack.filter(function (c) { return kb_(c.kunci); }).length, literanLangsung: r.literan.filter(function (c) { return !c.wadahLiteran && kb_(c.kunci); }).length,
    calonKarung: calonKarung().filter(function (t) { return kb_(t.merk); }).length, calonCampur: calonCampur([]).filter(kb_).length, harga: hgSemua(kini).baris.filter(function (b) { return kb_(b.merk); }).length,
    masuk: calonMerkMasuk().filter(kb_).length, cocokTumpukan: barangCocok('tumpukan').filter(function (b) { return kb_(b.nama); }).length, kedatangan: daftarKedatangan(50).filter(function (b) { return /LAHIR/.test(b.pemasok); }).length,
    hpp: (hk.kartu || hk).filter(function (k) { return kb_(k.merk); }).length, tempat: barangTempat().filter(function (b) { return kb_(b.nama); }).length, belanja: daftarBelanja(kini).merk.filter(function (b) { return kb_(b.merk); }).length,
    lokasi: susunLokasi().filter(function (t) { return kb_(t.merk); }).length, katalogKasir: kkIsi().merkKarung.filter(function (m) { return kb_(m.merk); }).length, merekSaja: Object.keys(stokMerekSaja(hitungStokKarungPerMerk())).filter(kb_).length }; };
"""

SKENARIO = BANTU + r"""
var gagal = [], lulus = 0;
function ok(nama, syarat, ket) { if (syarat) lulus++; else gagal.push(nama + (ket ? ' → ' + String(ket).slice(0, 700) : '')); }
__dom['jualKarungBerat'] = { value: '50' };
Object.keys(KOTAK).forEach(function (n) { pasok(n, JSON.parse(J(KOTAK[n]))); });
var nId = 9000; var W = { tanggal: '2026-09-21', jam: '10:00', kini: '2026-09-21T03:00:00.000Z', idUnik: function () { nId += 1; return nId; } };
var KINI = new Date(Date.now()); var laba = function () { return hitungLabaBersihRentang('2026-09-01', '2026-09-30').labaBersih; };
var MEREK = ['NG', 'Kumala', 'Angsa', 'Tawon', 'Beo']; var b0 = MEREK.map(buku);
var U = function (Wn, M, t, opsi) { return wbSusunIsiUlangTiga(Wn, M, t, W, s0(), opsi); };

// ---- 0 · konstanta & kunci
ok('konstanta: WB_CEK tiga hasil (sesuai · lupa · kosong), WB_TAKARAN tiga takaran (1 karung · ½ karung · kg)', J(WB_CEK.map(function (x) { return x[0]; })) === J(['sesuai', 'lupa', 'kosong']) && J(WB_TAKARAN.map(function (x) { return x[0]; })) === J(['karung', 'setengah', 'kg']) && WB_TAKARAN[1][1] === '½ karung' && WB_CEK[2][1] === 'Dikosongkan');
ok('kunci: kunciKarungBelakang / wbKunciKB = "Karung belakang <W> · <merek>"; sebelum lahir: bukan buku khusus, merkAsalKunci = kunci itu sendiri; merek biasa → dirinya', KB('Angsa', 'NG') === 'Karung belakang Angsa · NG' && kunciKarungBelakang('Angsa', 'NG') === KB('Angsa', 'NG') && !wbBukuKhusus(KB('Angsa', 'NG')) && wbMerkAsal(KB('Angsa', 'NG')) === KB('Angsa', 'NG') && merkAsalKunci('NG') === 'NG' && wbMerkAsal('NG') === 'NG');
ok('keadaan awal: buku NG 491,8 (500 − 8,2 terjual dari Campur Dua), Kumala 200, Angsa 200, Tawon 50, Beo 25; satu karung Beo = 25 kg, NG = 50 kg; belum ada wadah aktif', J(b0.map(B2)) === J([491.8, 200, 200, 50, 25]) && beratKarungBuka('Beo') === 25 && beratKarungBuka('NG') === 50 && aturWadah().daftar.every(function (Wn) { return !wbAktif(Wn); }), J(b0));

// ---- 1 · daftar aktivasi per wadah (3)
var D0 = wbDaftarAktivasi(); var dAp = D0.find(function (x) { return x.W === 'IR64 Apex'; }), dAn = D0.find(function (x) { return x.W === 'Angsa'; }), dCd = D0.find(function (x) { return x.W === 'Campur Dua'; }), dKs = D0.find(function (x) { return x.W === 'Kosong Satu'; }), dTs = D0.find(function (x) { return x.W === 'Tawon Super'; });
ok('daftar aktivasi: lima wadah berurutan W1–W5, belum ada yang aktif', D0.length === 5 && J(D0.map(function (x) { return x.no + ' ' + x.W; })) === J(['W1 IR64 Apex', 'W2 Angsa', 'W3 Campur Dua', 'W4 Kosong Satu', 'W5 Tawon Super']) && D0.every(function (x) { return !x.aktif; }), J(D0));
ok('W1 IR64 Apex: isi 50 (NG 30 + Kumala 20) + karung lama Kumala 50 kg di belakangnya → sumber Kumala 70 (20 di wadah + 50 di karung, buku 200) & NG 30 (buku 491,8); kolam [Kumala 50]; bisa & cukup',
  dAp.bisa && dAp.cukup && dAp.diketahui && dAp.isiKg === 50 && J(dAp.sumber) === J([{ merk: 'Kumala', kg: 70, diWadah: 20, diKarung: 50, buku: 200, kurang: 0, tanpaBuku: false }, { merk: 'NG', kg: 30, diWadah: 30, diKarung: 0, buku: 491.8, kurang: 0, tanpaBuku: false }])
  && J(dAp.kolam) === J([{ merk: 'Kumala', kg: 50 }]) && dAp.alasan === '' && !dAp.minus.length && !dAp.kurang.length, J(dAp));
ok('W2 Angsa: isi tercatat 0 (titik samakan 0 kg) → bisa & cukup tanpa sumber', dAn.bisa && dAn.cukup && dAn.diketahui && dAn.isiKg === 0 && !dAn.sumber.length && !dAn.kolam.length, J(dAn));
ok('W3 Campur Dua: bagian NG minus (5 − 8,2 terjual) → TIDAK bisa, alasan menyebut NG minus', !dCd.bisa && J(dCd.minus) === J(['NG']) && /bagian NG tercatat minus — cocokkan wadahnya dulu/.test(dCd.alasan), J(dCd));
ok('W4 Kosong Satu: isinya belum pernah dicocokkan → TIDAK bisa', !dKs.bisa && !dKs.diketahui && /belum pernah dicocokkan/.test(dKs.alasan), J(dKs));
ok('W5 Tawon Super: isi 55 + karung lama Tawon 30 = butuh 85, buku Tawon 50 → bisa tapi TIDAK cukup, kurang 35 kg disebut dengan dua jalan (hitung fisik / catat barang masuk, atau tandai)',
  dTs.bisa && !dTs.cukup && J(dTs.sumber) === J([{ merk: 'Tawon', kg: 85, diWadah: 55, diKarung: 30, buku: 50, kurang: 35, tanpaBuku: false }]) && J(dTs.kolam) === J([{ merk: 'Tawon', kg: 30 }])
  && J(dTs.kurang.map(function (x) { return x.merk + ' ' + x.kurang; })) === J(['Tawon 35']) && /buku Tawon kurang 35 kg — hitung fisik \/ catat barang masuk dulu, atau tandai untuk dicocokkan/.test(dTs.alasan), J(dTs));
ok('aktifkan wadah yang tidak bisa DITOLAK tanpa perluTandai & tanpa dokumen: belum dicocokkan, bagian minus, bukan wadah', (function () { var a = wbSusunAktifkan('Kosong Satu', W), b = wbSusunAktifkan('Campur Dua', W), c = wbSusunAktifkan('Bukan', W);
  return /belum pernah dicocokkan/.test(a.tolak || '') && !a.perluTandai && !a.dokumen && /minus/.test(b.tolak || '') && !b.perluTandai && !b.dokumen && /bukan wadah/.test(c.tolak || ''); })());

// ---- 2 · dua angka satu kotak: wadah BELUM aktif (7a)
var cTs = chipL('Tawon Super'); var bebasTs = B2(cTs.sisa * 0.82); var SW = wbSelisihWadah('Tawon Super', s0(), cTs.sisa);
ok('selisih wadah belum aktif: bebas dijual = langit-langit buku Tawon 50 kg (' + cTs.sisa + ' L = ' + bebasTs + ' kg) vs isi kotak 55 kg → "lebih di kotak" ' + B2(55 - bebasTs) + ' kg, mengajak mengaktifkan (kalimat pendek a9a1499)',
  cTs.sisa === Math.floor(50 / cTs.rasio * 10) / 10 && SW.ada && SW.baris.length === 1 && SW.baris[0].jenis === 'buku-merek' && SW.baris[0].selisihKg === B2(55 - bebasTs) && SW.baris[0].selisihKg > 0
  && SW.teks === 'bebas dijual ' + String(cTs.sisa).replace('.', ',') + ' L (buku Tawon 50 kg) ≠ isi kotak ±55 kg — selisih ' + kgT(55 - bebasTs) + ' lebih di kotak → aktifkan buku wadah (Stok › Wadah literan)', J([cTs.sisa, SW]));
var SWc = wbSelisihWadah('Campur Dua', s0(), chipL('Campur Dua').sisa);
ok('arah sebaliknya (Campur Dua: kotak 1,8 kg, buku Kumala 200) → "lebih di buku"; wadah belum dicocokkan / bukan wadah → ada:false', SWc.ada && SWc.baris[0].selisihKg < 0 && / lebih di buku → /.test(SWc.teks) && !wbSelisihWadah('Kosong Satu', s0(), 0).ada && !wbSelisihWadah('Bukan', s0(), 0).ada, J(SWc));

// ---- 3 · aktivasi W5 dengan TANDAI (buku kurang → dua ketukan)
var T0 = wbSusunAktifkan('Tawon Super', W);
ok('aktifkan W5 tanpa tandai: DITOLAK dengan kalimat kekurangan + perluTandai [{Tawon, buku 50, butuh 85, kurang 35}] — tidak ada dokumen', !!T0.tolak && /buku Tawon kurang 35 kg/.test(T0.tolak) && J(T0.perluTandai) === J([{ merk: 'Tawon', buku: 50, butuh: 85, kurang: 35 }]) && !T0.dokumen, J(T0));
var v0 = nilai(), laba0 = laba(), t0 = MEREK.map(tump);
var T1 = wbSusunAktifkan('Tawon Super', W, { tandai: true }); var t1b = dok(T1, 'batchMasuk'), t1p = dok(T1, 'produksiKemasan'), t1w = dok(T1, 'wadahLiteran');
ok('aktifkan W5 dengan TANDAI: satu batch lahir (buku wadah + buku karung belakang Tawon bertanda karungBelakang & merkAsal, 0 kg), pindah isi 55 kg Tawon → Wadah Tawon Super BERTANDA perluCocokkan + selisihKg 35 + selisihPerMerk {Tawon: 35}, titik samakan isi (komposisi {Tawon: 55}), pindah karung lama 30 kg → buku karung belakang TANPA tanda (kekurangan sudah habis di pindah pertama), karungIsi Tawon 0 + karungIsi kunci baru 30',
  !T1.tolak && T1.tandai === true && t1b.length === 1 && t1b[0].lahirBuku === true && t1b[0].stokAwal === true && t1b[0].pemasok === 'LAHIR BUKU' && J(t1b[0].merkList.map(function (r) { return [r.merk, r.stokWadah || '', r.karungBelakang || '', r.merkAsal || '', r.totalKg, r.satuan]; })) === J([['Wadah Tawon Super', 'Tawon Super', '', '', 0, 'lahir'], [KB('Tawon Super', 'Tawon'), '', 'Tawon Super', 'Tawon', 0, 'lahir']])
  && t1p.length === 2 && J(t1p[0].sumberList) === J([{ merk: 'Tawon', kg: 55 }]) && t1p[0].merkTujuan === 'Wadah Tawon Super' && t1p[0].perluCocokkan === true && t1p[0].selisihKg === 35 && J(t1p[0].selisihPerMerk) === J({ Tawon: 35 }) && t1p[0].pindahAwalWadah === 'Tawon Super' && t1p[0].hppSumberPerKgDipakai === 12500 && t1p[0].hppPerUnit === 55 * 12500 && t1p[0].dariTakar === true && t1p[0].jadiKarungUtuh === true
  && J(t1p[1].sumberList) === J([{ merk: 'Tawon', kg: 30 }]) && t1p[1].merkTujuan === KB('Tawon Super', 'Tawon') && !t1p[1].perluCocokkan && t1p[1].bukaKarung === 'Tawon Super' && t1p[1].merkAsal === 'Tawon' && t1p[1].pindahAwalWadah === 'Tawon Super'
  && J(t1w.map(function (d) { return [d.tipe, d.merk || d.wadah, d.isiKg]; })) === J([['isi', 'Tawon Super', 55], ['karungIsi', 'Tawon', 0], ['karungIsi', KB('Tawon Super', 'Tawon'), 30]]) && t1w[0].pindahAwal === true && t1w[0].stokWadah === 'Wadah Tawon Super' && J(t1w[0].komposisi) === J({ Tawon: 55 }) && t1w[1].wadah === 'Tawon Super' && t1w[1].pindahAwal === true && t1w[2].bukuBelakang === true && t1w[2].merkAsal === 'Tawon' && t1w[2].wadah === 'Tawon Super'
  && T1.rp === 85 * 12500 && /DITANDAI untuk dicocokkan/.test(T1.patch.kabar) && T1.patch.kabarAwas === true, J(T1));
terapkanKeCache(T1.dokumen || []);
var KBt = wbKarungBelakang('Tawon Super', 'Tawon');
ok('sesudah aktivasi W5: buku Tawon −35 (dibiarkan minus), Wadah Tawon Super 55 @12.500, Karung belakang Tawon Super · Tawon 30 (buku = kolam, lahir, penuh 50), nilai stok & laba tidak berubah, tumpukan Tawon tetap (−35, sudah minus sebelumnya)',
  B2(buku('Tawon')) === -35 && buku('Wadah Tawon Super') === 55 && hpp('Wadah Tawon Super') === 12500 && KBt.lahir && KBt.bukuKg === 30 && KBt.kolamKg === 30 && KBt.diketahui && KBt.selisihKg === 0 && KBt.penuhKg === 50 && KBt.hpp === 12500 && nilai() === v0 && laba() === laba0 && tump('Tawon') === t0[3] && tump('Tawon') === -35 && wbAktif('Tawon Super'), J([buku('Tawon'), buku('Wadah Tawon Super'), KBt, nilai(), v0, tump('Tawon'), t0]));
var PT0 = wbPindahTembusBelumCocok();
ok('pindah bertanda masuk daftar belum dicocokkan atas NAMA MEREK ASAL: Tawon 35 kg, jenis takar, wadah Tawon Super, hari & jam ini, oleh kosong (toleran — tanpa atribusi)', PT0.length === 1 && PT0[0].nama === 'Tawon' && PT0[0].selisihKg === 35 && PT0[0].jenis === 'takar' && PT0[0].wadah === 'Tawon Super' && PT0[0].tanggal === '2026-09-21' && PT0[0].jam === '10:00' && PT0[0].oleh === '' && String(PT0[0].id) === String(t1p[0].id), J(PT0));
ok('sesudah aktif, selisih W5: kolam karung belakang = buku → ada:false', !wbSelisihWadah('Tawon Super', s0()).ada);

// ---- 4 · aktivasi W1 (cukup, karung lama ikut jadi buku) & W2 (isi 0)
var v1 = nilai(), laba1 = laba(), t1 = MEREK.map(tump), bl1 = MEREK.map(buku);
var A1 = wbSusunAktifkan('IR64 Apex', W); var a1b = dok(A1, 'batchMasuk'), a1p = dok(A1, 'produksiKemasan'), a1w = dok(A1, 'wadahLiteran');
ok('aktifkan W1 IR64 Apex (cukup): lahir 2 buku (wadah + karung belakang Kumala), pindah Kumala 20 + NG 30 → Wadah IR64 Apex modal rata-rata tertimbang 11.600/kg TANPA tanda, titik samakan komposisi {Kumala 20, NG 30}, karung lama Kumala 50 → buku karung belakang (karungIsi Kumala 0 + karungIsi kunci 50), modal ikut 1.130.000',
  !A1.tolak && A1.tandai === false && a1b.length === 1 && a1b[0].merkList.length === 2 && a1b[0].merkList[0].merk === 'Wadah IR64 Apex' && a1b[0].merkList[0].stokWadah === 'IR64 Apex' && a1b[0].merkList[1].merk === KB('IR64 Apex', 'Kumala') && a1b[0].merkList[1].karungBelakang === 'IR64 Apex' && a1b[0].merkList[1].merkAsal === 'Kumala'
  && a1p.length === 2 && J(a1p[0].sumberList) === J([{ merk: 'Kumala', kg: 20 }, { merk: 'NG', kg: 30 }]) && a1p[0].merkTujuan === 'Wadah IR64 Apex' && Math.round(a1p[0].hppSumberPerKgDipakai) === 11600 && a1p[0].hppPerUnit === 580000 && !a1p[0].perluCocokkan && a1p[0].pindahAwalWadah === 'IR64 Apex'
  && J(a1p[1].sumberList) === J([{ merk: 'Kumala', kg: 50 }]) && a1p[1].merkTujuan === KB('IR64 Apex', 'Kumala') && a1p[1].hppPerUnit === 550000 && a1p[1].bukaKarung === 'IR64 Apex' && a1p[1].merkAsal === 'Kumala' && !a1p[1].perluCocokkan
  && a1w.length === 3 && a1w[0].tipe === 'isi' && a1w[0].isiKg === 50 && J(a1w[0].komposisi) === J({ Kumala: 20, NG: 30 }) && a1w[0].stokWadah === 'Wadah IR64 Apex' && a1w[0].pindahAwal === true && a1w[1].tipe === 'karungIsi' && a1w[1].merk === 'Kumala' && a1w[1].isiKg === 0 && a1w[1].wadah === 'IR64 Apex' && a1w[2].tipe === 'karungIsi' && a1w[2].merk === KB('IR64 Apex', 'Kumala') && a1w[2].isiKg === 50 && a1w[2].bukuBelakang === true
  && A1.rp === 1130000 && /IR64 Apex kini punya buku sendiri: isi 50 kg \+ karung di belakangnya Kumala 50 kg \(buku sendiri\)/.test(A1.patch.kabar) && A1.patch.kabarAwas === false, J(A1));
terapkanKeCache(A1.dokumen || []);
var KBa = wbKarungBelakang('IR64 Apex', 'Kumala');
ok('sesudah aktivasi W1: Wadah IR64 Apex 50 kg @11.600, Karung belakang IR64 Apex · Kumala 50 kg @11.000 (buku = kolam), NG −30, Kumala −70, Angsa/Tawon/Beo tetap; nilai stok, laba, tumpukan tiap merek TIDAK bergeser; kolam lama Kumala bernama merek tertutup (0)',
  buku('Wadah IR64 Apex') === 50 && Math.round(hpp('Wadah IR64 Apex')) === 11600 && KBa.bukuKg === 50 && KBa.kolamKg === 50 && KBa.selisihKg === 0 && KBa.hpp === 11000 && KBa.penuhKg === 50 && J(MEREK.map(function (m, i) { return B2(buku(m) - bl1[i]); })) === J([-30, -70, 0, 0, 0])
  && nilai() === v1 && laba() === laba1 && J(MEREK.map(tump)) === J(t1) && karungBelakang('Kumala', 'IR64 Apex').diketahui && karungBelakang('Kumala', 'IR64 Apex').sisaMentahKg === 0 && wbKarungBelakangWadah('IR64 Apex').length === 1 && wbKarungBelakangWadah('IR64 Apex')[0].merk === 'Kumala',
  J([buku('Wadah IR64 Apex'), hpp('Wadah IR64 Apex'), KBa, MEREK.map(buku), nilai(), v1, MEREK.map(tump), t1]));
var twAp = tinggiWadah('IR64 Apex', null); var cAp = chipL('IR64 Apex'); var dAp2 = wbDaftarAktivasi().find(function (x) { return x.W === 'IR64 Apex'; });
ok('sesudah aktif: tinggi wadah = buku (50 kg, stokSendiri), chip literan IR64 Apex = buku ÷ rasio = 60,9 L (Rp12.000/L), daftar aktivasi menyebut "sudah punya buku sendiri" (bisa:false), aktivasi kedua ditolak',
  twAp.stokSendiri === true && twAp.sisaNyataKg === 50 && !!cAp && cAp.sisa === Math.floor(50 / cAp.rasio * 10) / 10 && cAp.sisa === 60.9 && cAp.harga === 12000 && dAp2.aktif && !dAp2.bisa && dAp2.alasan === 'sudah punya buku sendiri' && !!wbSusunAktifkan('IR64 Apex', W).tolak, J([twAp, cAp && [cAp.sisa, cAp.rasio, cAp.harga], dAp2]));
var KTa = wbKomposisiTurunan('IR64 Apex');
ok('komposisi turunan W1 sesudah aktivasi = komposisi awal titik samakan: NG 30 kg (60 %) + Kumala 20 kg (40 %), Σ = buku 50 (bukan angka kedua), 61 L, belum ada isi ulang → terakhir null; banding 0,6 : 0,4 disederhanakan jadi "NG 3 : Kumala 2" (pengali terkecil yang membulatkan)',
  KTa.stokSendiri && KTa.diketahui && KTa.totalKg === 50 && J(KTa.daftar.map(function (x) { return [x.merk, x.kg, B3(x.porsi)]; })) === J([['NG', 30, 0.6], ['Kumala', 20, 0.4]]) && KTa.terakhir === null && KTa.banding === 'NG 3 : Kumala 2' && KTa.nama === KTa.banding && KTa.liter === 61, J(KTa));
var A2 = wbSusunAktifkan('Angsa', W);
ok('aktifkan W2 Angsa (isi 0): cuma batch lahir + titik samakan 0 kg — tidak ada pindah buku, modal 0', !A2.tolak && dok(A2, 'batchMasuk').length === 1 && dok(A2, 'batchMasuk')[0].merkList.length === 1 && !dok(A2, 'produksiKemasan').length && dok(A2, 'wadahLiteran').length === 1 && dok(A2, 'wadahLiteran')[0].isiKg === 0 && A2.rp === 0 && A2.tandai === false, J(A2));
terapkanKeCache(A2.dokumen || []);
ok('W2 aktif dengan buku 0 (lahir), tinggi 0, chip 0 L', wbAktif('Angsa') && buku('Wadah Angsa') === 0 && !!hitungStokKarungPerMerk()['Wadah Angsa'] && tinggiWadah('Angsa', null).sisaNyataKg === 0 && !!chipL('Angsa') && chipL('Angsa').sisa === 0, J([buku('Wadah Angsa'), tinggiWadah('Angsa', null), chipL('Angsa')]));
var idM = MEREK.map(function (m, i) { var kb = 0, bag = 0; ['IR64 Apex', 'Angsa', 'Tawon Super'].forEach(function (Wn) { wbKarungBelakangWadah(Wn).forEach(function (k) { if (k.merk === m) kb += k.bukuKg; }); wbKomposisiTurunan(Wn).daftar.forEach(function (x) { if (x.merk === m) bag += x.kg; }); }); return [m, B2(b0[i]), B2(buku(m) + kb + bag)]; });
ok('identitas per merek asal sesudah tiga aktivasi: buku merek SEBELUM = buku merek sekarang + Σ buku karung belakang merek itu + Σ bagian merek itu di wadah aktif (komposisi turunan) — NG 491,8, Kumala 200, Angsa 200, Tawon 50, Beo 25', idM.every(function (x) { return x[1] === x[2]; }), J(idM));

// ---- 5 · wbDokBukaKB: buka karung di belakang wadah aktif (1)
var v2 = nilai(), laba2 = laba(), tNG2 = tump('NG'), bNG2 = B2(buku('NG'));
var B1 = wbDokBukaKB('Angsa', 'NG', 2, W); var b1b = dok(B1, 'batchMasuk'), b1p = dok(B1, 'produksiKemasan'), b1w = dok(B1, 'wadahLiteran');
ok('buka 2 karung NG di belakang Angsa: buku "Karung belakang Angsa · NG" LAHIR (baris 0 kg bertanda karungBelakang + merkAsal), pindah buku NG 100 kg → kunci itu (modal 12.000 ikut, bukaKarung, merkAsal, tanpa tanda), dua catatan karung bernama kunci (merkAsal NG, 50 kg, wadah Angsa, bukuBelakang, produksiId = pindah)',
  !B1.tolak && B1.n === 2 && B1.berat === 50 && B1.kg === 100 && B1.kunci === KB('Angsa', 'NG') && B1.buku === bNG2 && B1.sesudahKg === B2(bNG2 - 100) && B1.kurang === 0 && B1.tandai === false && B1.dokumen.length === 4
  && b1b.length === 1 && b1b[0].merkList.length === 1 && b1b[0].merkList[0].merk === KB('Angsa', 'NG') && b1b[0].merkList[0].karungBelakang === 'Angsa' && b1b[0].merkList[0].merkAsal === 'NG' && b1b[0].merkList[0].satuan === 'lahir' && b1b[0].merkList[0].totalKg === 0 && b1b[0].merkList[0].subtotalHarga === 0
  && b1p.length === 1 && J(b1p[0].sumberList) === J([{ merk: 'NG', kg: 100 }]) && b1p[0].merkTujuan === KB('Angsa', 'NG') && b1p[0].hppSumberPerKgDipakai === 12000 && b1p[0].hppPerUnit === 1200000 && b1p[0].bukaKarung === 'Angsa' && b1p[0].merkAsal === 'NG' && !b1p[0].perluCocokkan && b1p[0].selisihKg === undefined
  && b1w.length === 2 && b1w.every(function (d) { return d.tipe === 'karung' && d.merk === KB('Angsa', 'NG') && d.merkAsal === 'NG' && d.kg === 50 && d.wadah === 'Angsa' && d.bukuBelakang === true && String(d.produksiId) === String(b1p[0].id) && !d.otomatis; }), J(B1));
terapkanKeCache(B1.dokumen || []);
var KBn = wbKarungBelakang('Angsa', 'NG');
ok('sesudah buka: buku NG −100, buku karung belakang 100 = kolam 100 (2 karung), nilai stok & laba tidak berubah, TUMPUKAN NG TURUN 100 kg di buku (keputusan owner)', B2(buku('NG') - bNG2) === -100 && KBn.lahir && KBn.bukuKg === 100 && KBn.kolamKg === 100 && KBn.selisihKg === 0 && KBn.hpp === 12000 && nilai() === v2 && laba() === laba2 && B2(tump('NG') - tNG2) === -100, J([buku('NG'), bNG2, KBn, nilai(), v2, tump('NG'), tNG2]));
ok('peta buku: kunci karung belakang = buku khusus jenis "belakang" (wadah Angsa, merek NG); merkAsalKunci / wbMerkAsal → NG; beratKarungBuka(kunci) = 50 = berat merek asalnya; tidak masuk daftar merek (stokMerekSaja)',
  J(petaBukuWadah()[KB('Angsa', 'NG')]) === J({ jenis: 'belakang', wadah: 'Angsa', merk: 'NG' }) && merkAsalKunci(KB('Angsa', 'NG')) === 'NG' && wbMerkAsal(KB('Angsa', 'NG')) === 'NG' && wbBukuKhusus(KB('Angsa', 'NG')) && !wbBukuKhusus('NG') && beratKarungBuka(KB('Angsa', 'NG')) === 50 && !stokMerekSaja(hitungStokKarungPerMerk())[KB('Angsa', 'NG')] && !!stokMerekSaja(hitungStokKarungPerMerk())['NG'], J(petaBukuWadah()));
var B2x = wbDokBukaKB('Angsa', 'NG', 1, W); var B7 = wbDokBukaKB('Angsa', 'NG', 7, W); var B8 = wbDokBukaKB('Angsa', 'NG', 1, W, null, B7.dokumen);
ok('buka lagi NG: buku sudah lahir → tanpa batch lahir (pindah + 1 karung); `sesudah` = dokumen kiriman yang sama diperhitungkan: sesudah 7 karung (350 kg) disusun, karung ke-8 kurang → tolak + perluTandai',
  !B2x.tolak && !dok(B2x, 'batchMasuk').length && B2x.dokumen.length === 2 && !B7.tolak && B7.n === 7 && B7.sesudahKg === B2(bNG2 - 450) && !!B8.tolak && !B8.dokumen && B8.perluTandai.length === 1 && B8.perluTandai[0].merk === 'NG' && B8.perluTandai[0].buku === B2(bNG2 - 450) && B8.perluTandai[0].butuh === 50 && B8.perluTandai[0].kurang === B2(50 - (bNG2 - 450)), J([B2x.dokumen.length, B7.sesudahKg, B8]));
var B3 = wbDokBukaKB('Angsa', 'Beo', 2, W);
ok('buka 2 karung Beo (25 kg/karung; buku 25): kurang 25 → DITOLAK dengan kalimat & perluTandai [{Beo, buku 25, butuh 50, kurang 25}], tidak ada dokumen', !!B3.tolak && /^Buku Beo tinggal 25 kg, mau dibuka 2 karung \(50 kg\) — kurang 25 kg\. Catat barang masuk dulu, atau tandai untuk dicocokkan \(buku Beo dibiarkan minus sampai dihitung\)$/.test(B3.tolak) && J(B3.perluTandai) === J([{ merk: 'Beo', buku: 25, butuh: 50, kurang: 25 }]) && !B3.dokumen, J(B3));
var v3 = nilai(); var B4 = wbDokBukaKB('Angsa', 'Beo', 2, W, { tandai: true }); var b4p = dok(B4, 'produksiKemasan'), b4w = dok(B4, 'wadahLiteran');
ok('ketukan kedua TANDAI: pindah Beo 50 kg → Karung belakang Angsa · Beo BERTANDA perluCocokkan + selisihKg 25 + selisihPerMerk {Beo: 25}; dua catatan karung 25 kg; tandai:true, kurang 25', !B4.tolak && B4.tandai === true && B4.kurang === 25 && B4.berat === 25 && dok(B4, 'batchMasuk').length === 1 && b4p.length === 1 && b4p[0].perluCocokkan === true && b4p[0].selisihKg === 25 && J(b4p[0].selisihPerMerk) === J({ Beo: 25 }) && J(b4p[0].sumberList) === J([{ merk: 'Beo', kg: 50 }]) && b4w.length === 2 && b4w.every(function (d) { return d.kg === 25 && d.merkAsal === 'Beo' && d.merk === KB('Angsa', 'Beo'); }), J(B4));
terapkanKeCache(B4.dokumen || []);
var KBb = wbKarungBelakang('Angsa', 'Beo');
ok('sesudah tandai: buku Beo −25 (minus, dibiarkan), karung belakang Beo 50 kg @14.000 (satu karung penuh = 25), beratKarungBuka(kunci Beo) = 25 = berat merek asalnya, nilai stok tetap', B2(buku('Beo')) === -25 && KBb.bukuKg === 50 && KBb.kolamKg === 50 && KBb.hpp === 14000 && KBb.penuhKg === 25 && beratKarungBuka(KB('Angsa', 'Beo')) === 25 && nilai() === v3, J([buku('Beo'), KBb, nilai(), v3]));
ok('buka merek yang tidak ada di buku gudang DITOLAK; n = 0 dibaca 1 karung', /tidak ada di buku gudang/.test(wbDokBukaKB('Angsa', 'Tidak Ada', 1, W).tolak || '') && wbDokBukaKB('Angsa', 'NG', 0, W).n === 1);
var SK1 = susunSamakanKarung(KB('Angsa', 'NG'), '80', W, 'Angsa'), SK2 = susunSamakanKarung(KB('Angsa', 'NG'), '101', W, 'Angsa');
ok('samakan karung belakang berbuku boleh di atas satu karung (buku 100 kg: 80 kg diterima, 101 ditolak); catatannya karungIsi bernama kunci di belakang Angsa', !SK1.tolak && SK1.dokumen.length === 1 && SK1.dokumen[0].data.tipe === 'karungIsi' && SK1.dokumen[0].data.merk === KB('Angsa', 'NG') && SK1.dokumen[0].data.wadah === 'Angsa' && SK1.dokumen[0].data.isiKg === 80 && /di antara 0 dan 100 kg/.test(SK2.tolak || ''), J([SK1, SK2]));
ok('daftar belum dicocokkan kini dua nama merek asal: Beo 25 & Tawon 35', J(wbPindahTembusBelumCocok().map(function (x) { return x.nama + ' ' + x.selisihKg; }).sort()) === J(['Beo 25', 'Tawon 35']), J(wbPindahTembusBelumCocok()));

// ---- 6 · isi ulang TIGA KETUKAN (2)
ok('isi ulang tiga ketukan DITOLAK dengan kalimat: wadah belum aktif (ajak ke daftar aktivasi), bukan wadah, merek kosong, buku wadah dipilih sebagai merek, kg kosong, takaran belum dipilih',
  /belum punya buku sendiri — aktifkan dulu di Stok › Wadah literan/.test(U('Kosong Satu', 'NG', { jenis: 'karung' }).tolak || '') && /bukan wadah/.test(U('Bukan', 'NG', { jenis: 'karung' }).tolak || '') && /Pilih dulu beras/.test(U('Angsa', '', { jenis: 'karung' }).tolak || '')
  && /adalah buku wadah — pilih merek karungnya/.test(U('Angsa', 'Wadah Angsa', { jenis: 'karung' }).tolak || '') && /Ketik berapa kg yang dituang/.test(U('Angsa', 'NG', { jenis: 'kg', kg: '' }).tolak || '') && /Pilih takarannya: 1 karung, ½ karung, atau kg/.test(U('Angsa', 'NG', {}).tolak || ''),
  J([U('Kosong Satu', 'NG', { jenis: 'karung' }), U('Angsa', 'Wadah Angsa', { jenis: 'karung' }), U('Angsa', 'NG', { jenis: 'kg', kg: '' }), U('Angsa', 'NG', {})]));
var v4 = nilai(), laba4 = laba(), tNG4 = tump('NG'), bNG4 = buku('NG');
var U1 = U('Angsa', 'NG', { jenis: 'kg', kg: '12,5' }); var u1w = dok(U1, 'wadahLiteran'), u1p = dok(U1, 'produksiKemasan');
ok('"kg" 12,5 (koma) NG ke Angsa dari karung belakang yang sudah terbuka (100 kg): DUA dokumen — takar (takaran kg, 12,5 kg = 6,9 takar, sumber kunci karung belakang + merkAsal NG, dari Angsa, stokWadah) + pindah buku karung belakang → Wadah Angsa (takarId, merkAsal, modal 12.000 ikut); tidak ada karung dibuka',
  !U1.tolak && U1.dokumen.length === 2 && u1w.length === 1 && u1w[0].tipe === 'takar' && u1w[0].wadah === 'Angsa' && u1w[0].kg === 12.5 && u1w[0].takaran === 'kg' && u1w[0].takar === 6.9 && u1w[0].kgPerTakar === 1.8 && J(u1w[0].sumber) === J([{ merk: KB('Angsa', 'NG'), merkAsal: 'NG', takar: 6.9, kg: 12.5, dari: 'Angsa' }]) && u1w[0].stokWadah === 'Wadah Angsa' && u1p.length === 1 && String(u1w[0].produksiId) === String(u1p[0].id)
  && J(u1p[0].sumberList) === J([{ merk: KB('Angsa', 'NG'), kg: 12.5 }]) && u1p[0].merkTujuan === 'Wadah Angsa' && String(u1p[0].takarId) === String(u1w[0].id) && u1p[0].merkAsal === 'NG' && u1p[0].hppSumberPerKgDipakai === 12000 && u1p[0].hppPerUnit === 150000
  && U1.hitung.kg === 12.5 && U1.hitung.isiBaru === 12.5 && U1.hitung.dibuka === 0 && U1.hitung.sisaKB === 87.5 && U1.hitung.takaran === 'kg' && U1.hitung.takar === 7 && U1.hitung.merk === 'NG' && U1.tandai === false && U1.kurang === 0 && J(U1.pindahBuku) === J(u1p[0])
  && /^Wadah Angsa diisi 12,5 kg NG → isinya ±12,5 kg \(buku wadah\) · dari karung yang sudah terbuka di belakangnya · sisa di karung belakang ±87,5 kg$/.test(U1.patch.kabar) && U1.patch.kabarAwas === false, J(U1));
terapkanKeCache(U1.dokumen || []);
ok('sesudah: buku wadah +12,5 (= tinggi wadah), karung belakang NG 87,5 (buku = kolam), buku & tumpukan NG tidak disentuh, nilai stok & laba tetap, hpp wadah 12.000', buku('Wadah Angsa') === 12.5 && tinggiWadah('Angsa', null).sisaNyataKg === 12.5 && wbKarungBelakang('Angsa', 'NG').bukuKg === 87.5 && wbKarungBelakang('Angsa', 'NG').kolamKg === 87.5 && buku('NG') === bNG4 && tump('NG') === tNG4 && nilai() === v4 && laba() === laba4 && Math.round(hpp('Wadah Angsa')) === 12000,
  J([buku('Wadah Angsa'), tinggiWadah('Angsa', null).sisaNyataKg, wbKarungBelakang('Angsa', 'NG'), buku('NG'), bNG4, nilai(), v4]));
var tKu5 = tump('Kumala'), bKu5 = buku('Kumala'), v5 = nilai();
var U2 = U('Angsa', 'Kumala', { jenis: 'setengah' }); var u2b = dok(U2, 'batchMasuk'), u2p = dok(U2, 'produksiKemasan'), u2w = dok(U2, 'wadahLiteran');
ok('"½ karung" Kumala ke Angsa — belum ada karung Kumala di belakangnya → SATU kiriman lima dokumen: lahir buku karung belakang, pindah Kumala 50 → karung belakang, catatan karung (bukan otomatis), takar 25 kg (takaran setengah, 13,9 takar), pindah 25 kg karung belakang → wadah; dibuka 1, sisa karung belakang 25',
  !U2.tolak && U2.dokumen.length === 5 && u2b.length === 1 && u2b[0].merkList[0].merk === KB('Angsa', 'Kumala') && u2b[0].merkList[0].merkAsal === 'Kumala' && u2p.length === 2 && J(u2p[0].sumberList) === J([{ merk: 'Kumala', kg: 50 }]) && u2p[0].merkTujuan === KB('Angsa', 'Kumala') && u2p[0].bukaKarung === 'Angsa' && J(u2p[1].sumberList) === J([{ merk: KB('Angsa', 'Kumala'), kg: 25 }]) && u2p[1].merkTujuan === 'Wadah Angsa' && u2p[1].hppSumberPerKgDipakai === 11000
  && u2w.length === 2 && u2w[0].tipe === 'karung' && u2w[0].merkAsal === 'Kumala' && u2w[0].kg === 50 && !u2w[0].otomatis && u2w[0].bukuBelakang === true && u2w[1].tipe === 'takar' && u2w[1].takaran === 'setengah' && u2w[1].kg === 25 && u2w[1].takar === 13.9 && u2w[1].sumber[0].merkAsal === 'Kumala' && u2w[1].sumber[0].merk === KB('Angsa', 'Kumala')
  && U2.hitung.dibuka === 1 && U2.hitung.sisaKB === 25 && U2.hitung.isiBaru === 37.5 && U2.hitung.takaran === 'setengah' && /^Wadah Angsa diisi ½ karung Kumala \(25 kg\) → isinya ±37,5 kg \(buku wadah\) · 1 karung Kumala dibuka dari tumpukan gudang: buku Kumala 130 kg → 80 kg · sisa di karung belakang ±25 kg$/.test(U2.patch.kabar), J(U2));
terapkanKeCache(U2.dokumen || []);
ok('sesudah ½ karung: buku Kumala −50 & TUMPUKAN Kumala −50 (satu karung dibuka), karung belakang Kumala 25 (buku = kolam), wadah 37,5, hpp wadah = rata-rata tertimbang (12,5 × 12.000 + 25 × 11.000) / 37,5, nilai stok & laba tetap',
  B2(buku('Kumala') - bKu5) === -50 && B2(tump('Kumala') - tKu5) === -50 && wbKarungBelakang('Angsa', 'Kumala').bukuKg === 25 && wbKarungBelakang('Angsa', 'Kumala').kolamKg === 25 && buku('Wadah Angsa') === 37.5 && Math.abs(hpp('Wadah Angsa') - (12.5 * 12000 + 25 * 11000) / 37.5) < 0.001 && nilai() === v5 && laba() === laba4,
  J([buku('Kumala'), bKu5, tump('Kumala'), tKu5, wbKarungBelakang('Angsa', 'Kumala'), buku('Wadah Angsa'), hpp('Wadah Angsa'), nilai(), v5]));
var KT = wbKomposisiTurunan('Angsa');
ok('komposisi turunan Angsa = riwayat isi ulang sejak titik samakan: Kumala 25 + NG 12,5 → banding "Kumala 2 : NG 1", kg sebanding buku (Σ 37,5), 45,7 L, terakhir = takar ½ karung jam 10:00 (oleh kosong, toleran)',
  KT.banding === 'Kumala 2 : NG 1' && J(KT.daftar.map(function (x) { return [x.merk, x.kg]; })) === J([['Kumala', 25], ['NG', 12.5]]) && KT.totalKg === 37.5 && KT.liter === 45.7 && J(KT.terakhir) === J({ tanggal: '2026-09-21', jam: '10:00', oleh: '', kg: 25, takaran: 'setengah' }) && KT.nama === 'Kumala 2 : NG 1' && KT.teks === 'Kumala 2 : NG 1 · ±37,5 kg ≈ 45,7 L · diisi 10:00', J(KT));
var KTo = denganCacheSementara([{ koleksi: 'wadahLiteran', data: Object.assign({}, u2w[1] || { id: 0 }, { oleh: 'Karyawan Contoh' }) }], function () { return wbKomposisiTurunan('Angsa'); });
ok('atribusi pusat mengisi oleh → "diisi 10:00 oleh Karyawan Contoh"', KTo.terakhir.oleh === 'Karyawan Contoh' && /· diisi 10:00 oleh Karyawan Contoh$/.test(KTo.teks), J(KTo));
var U3 = U('Angsa', 'NG', { jenis: 'karung' });
ok('"1 karung" NG (50 kg) ke Angsa berisi 37,5 → 87,5 melebihi batas menggunung 60 → DITOLAK dengan kalimat (paling banyak ±22,5 kg), tanpa dokumen', !!U3.tolak && /^Kalau dituang 50 kg, wadah Angsa jadi ±87,5 kg — melebihi 60 kg yang muat\. Paling banyak ±22,5 kg \(pilih takaran kg\) — layar tidak memotong diam-diam$/.test(U3.tolak) && !U3.dokumen, J(U3));
var cAn = chipL('Angsa'); var sN = masuk(s0(), cAn, 40); var N1 = simpanNota(Object.assign({}, sN, { cara: 'QRIS' }), W); var n1r = dok(N1, 'penjualan');
ok('jual 40 L dari Angsa (chip 45,7 L Rp13.000): satu baris merkSumber buku wadah, 32,8 kg, Rp520.000', !!cAn && cAn.sisa === 45.7 && !sN.tolak && !N1.tolak && n1r.length === 1 && n1r[0].merkSumber === 'Wadah Angsa' && n1r[0].totalKg === 32.8 && n1r[0].hargaTotal === 520000, J([cAn && cAn.sisa, sN.tolak, N1.tolak, n1r]));
terapkanKeCache(N1.dokumen || []);
var KT2 = wbKomposisiTurunan('Angsa');
ok('sesudah jual: buku wadah 4,7, karung belakang NG 87,5 & Kumala 25 tetap; komposisi turunan menyebar 4,7 kg sebanding (Kumala 3,13 + NG 1,57 = buku) — bukan angka kedua; banding tetap', B2(buku('Wadah Angsa')) === 4.7 && wbKarungBelakang('Angsa', 'NG').bukuKg === 87.5 && wbKarungBelakang('Angsa', 'Kumala').bukuKg === 25 && KT2.totalKg === 4.7 && J(KT2.daftar.map(function (x) { return [x.merk, x.kg]; })) === J([['Kumala', 3.13], ['NG', 1.57]]) && KT2.banding === 'Kumala 2 : NG 1', J([buku('Wadah Angsa'), KT2]));
var U4 = U('Angsa', 'NG', { jenis: 'karung' }); var u4p = dok(U4, 'produksiKemasan');
ok('"1 karung" NG sekarang muat (4,7 + 50 = 54,7): dari karung belakang NG 87,5 → tanpa membuka karung baru; 28 takar, takaran karung; pindah membawa modal 50 × 12.000; owner 7 Okt: karung NG yang lebih tua (37,5) dituang habis → +1 karung bekas di kiriman yang sama (owner 15 Des: ke buku "Karung bekas NG 50 kg" — buku baru diberi harga setelan dulu, 2 catatan penyetel)', !U4.tolak && U4.dokumen.length === 5 && dok(U4, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; }).length === 1 && dok(U4, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; })[0].jenis === 'karungbekas_50kg_ng' && dok(U4, 'stokBahanLiteran').filter(function (d) { return d.nilaiKarungBekas; }).length === 2 && U4.hitung.dibuka === 0 && U4.hitung.sisaKB === 37.5 && U4.hitung.isiBaru === 54.7 && U4.hitung.takar === 28 && dok(U4, 'wadahLiteran')[0].takaran === 'karung' && dok(U4, 'wadahLiteran')[0].kg === 50 && u4p[0].hppPerUnit === 600000 && u4p[0].hppSumberPerKgDipakai === 12000 && /diisi 1 karung NG \(50 kg\) → isinya ±54,7 kg/.test(U4.patch.kabar), J(U4));
var laba6 = laba(); terapkanKeCache(U4.dokumen || []);
ok('sesudah 1 karung: wadah 54,7 = tinggi, karung belakang NG 37,5 (buku = kolam), buku NG tetap, laba naik tepat nilai 1 karung bekas NG (setelan Rp1.500 — buku per merek baru, owner 15 Des)', B2(buku('Wadah Angsa')) === 54.7 && B2(tinggiWadah('Angsa', null).sisaNyataKg) === 54.7 && wbKarungBelakang('Angsa', 'NG').bukuKg === 37.5 && wbKarungBelakang('Angsa', 'NG').kolamKg === 37.5 && buku('NG') === bNG4 && laba() === laba6 + 1500, J([buku('Wadah Angsa'), wbKarungBelakang('Angsa', 'NG'), buku('NG'), bNG4]));
var v7 = nilai(); var U5 = U('IR64 Apex', 'Kumala', { jenis: 'kg', kg: '10' }); terapkanKeCache(U5.dokumen || []); var KT3 = wbKomposisiTurunan('IR64 Apex');
ok('"kg" 10 Kumala ke IR64 Apex (50 → 60 = tepat batas, boleh) dari karung belakang Kumala 50 → 40; komposisi turunan jadi Kumala 30 : NG 30 → "Kumala 1 : NG 1", terakhir 10 kg takaran kg; nilai stok tetap', !U5.tolak && U5.dokumen.length === 2 && buku('Wadah IR64 Apex') === 60 && wbKarungBelakang('IR64 Apex', 'Kumala').bukuKg === 40 && KT3.banding === 'Kumala 1 : NG 1' && J(KT3.daftar.map(function (x) { return [x.merk, x.kg]; })) === J([['Kumala', 30], ['NG', 30]]) && KT3.terakhir.kg === 10 && KT3.terakhir.takaran === 'kg' && nilai() === v7, J([U5.tolak, buku('Wadah IR64 Apex'), KT3, nilai(), v7]));
ok('wadah belum aktif → komposisi turunan = komposisi 27 (Campur Dua: bagian positif Kumala saja, 1,8 kg); belum dicocokkan → "isi belum ditandai"', (function () { var k = wbKomposisiTurunan('Campur Dua'); var z = wbKomposisiTurunan('Kosong Satu'); return !k.stokSendiri && k.diketahui && J(k.daftar.map(function (x) { return [x.merk, x.kg]; })) === J([['Kumala', 1.8]]) && k.banding === '' && k.nama === 'Kumala' && k.terakhir === null && !z.diketahui && z.nama === 'isi belum ditandai' && !z.daftar.length && z.teks === 'isi belum ditandai'; })(), J([wbKomposisiTurunan('Campur Dua'), wbKomposisiTurunan('Kosong Satu')]));

// ---- 7 · panel − / + takar lama di wadah aktif (8)
var P1 = susunTakarWadah('Angsa', [{ merk: 'NG', takar: 2 }], W, s0()); var p1w = dok(P1, 'wadahLiteran'), p1p = dok(P1, 'produksiKemasan');
ok('panel − / + takar di wadah aktif: sumber merek biasa NG dinormalkan ke kunci karung belakang (merkAsal NG, dari Angsa, bukuBelakang), takar 2 = 3,6 kg dari karung belakang → pindah buku kunci → wadah; takaran "takar"; tanpa karung baru; kabar menyebut karung belakang',
  !P1.tolak && P1.hitung.sumber.length === 1 && P1.hitung.sumber[0].merk === KB('Angsa', 'NG') && P1.hitung.sumber[0].merkAsal === 'NG' && P1.hitung.sumber[0].bukuBelakang === true && P1.hitung.sumber[0].dari === 'Angsa' && P1.hitung.sumber[0].bukaKarung === 0 && P1.hitung.sumber[0].karung.diketahui
  && p1w.length === 1 && p1w[0].takaran === 'takar' && J(p1w[0].sumber) === J([{ merk: KB('Angsa', 'NG'), takar: 2, kg: 3.6, dari: 'Angsa', merkAsal: 'NG' }]) && p1p.length === 1 && J(p1p[0].sumberList) === J([{ merk: KB('Angsa', 'NG'), kg: 3.6 }]) && p1p[0].merkTujuan === 'Wadah Angsa' && !P1.tandai && P1.dokumen.length === 2 && !dok(P1, 'batchMasuk').length
  && /BUKU: karung belakang NG −3,6 kg → Wadah Angsa \+3,6 kg \(modal ikut\)/.test(P1.patch.kabar) && !P1.patch.kabarAwas, J(P1));
var P2 = denganCacheSementara([{ koleksi: 'wadahLiteran', data: { id: 8801, tanggal: '2026-09-21', jam: '10:30', tipe: 'karung', merk: 'NG', kg: 50, wadah: 'Angsa' } }], function () { return susunTakarWadah('Angsa', [{ merk: 'NG', takar: 2 }], W, s0()); });
ok('karung LAMA bernama merek (dibuka sebelum putaran ini) yang masih cukup tetap dipakai dulu: sumber NG apa adanya (dari Angsa, bukan buku belakang), pindah dari buku NG langsung', !P2.tolak && P2.hitung.sumber[0].merk === 'NG' && !P2.hitung.sumber[0].bukuBelakang && P2.hitung.sumber[0].dari === 'Angsa' && P2.hitung.sumber[0].bukaKarung === 0 && J(dok(P2, 'produksiKemasan')[0].sumberList) === J([{ merk: 'NG', kg: 3.6 }]) && dok(P2, 'wadahLiteran')[0].sumber[0].merkAsal === undefined, J(P2));

// ---- 8 · cek wadah tutup toko (6)
var CH0 = wbCekHari('2026-09-20');   // jam kotak pasir 21 Sep 10.00 < 12.00 → cek milik hari dagang 20 Sep (audit 39b no. 1)
ok('cek hari ini sebelum dicek: 3 wadah aktif, 0 dicek, belum = IR64 Apex, Angsa, Tawon Super (urutan daftar); buku Angsa 54,7', CH0.iso === '2026-09-20' && CH0.nAktif === 3 && CH0.nDicek === 0 && J(CH0.belum) === J(['IR64 Apex', 'Angsa', 'Tawon Super']) && CH0.daftar.length === 5 && CH0.daftar[1].W === 'Angsa' && CH0.daftar[1].bukuKg === 54.7 && !CH0.daftar[1].dicek && CH0.daftar[1].hasil === '' && CH0.daftar[1].bukuSaatCek === null, J(CH0));
var C1 = wbSusunCek('Angsa', 'sesuai', W), C2 = wbSusunCek('IR64 Apex', 'lupa', W), C3 = wbSusunCek('Kosong Satu', 'kosong', W), C3b = wbSusunCek('Kosong Satu', 'sesuai', W);
ok('cek "sesuai" Angsa: satu catatan cek (hasil, bukuKg 54,7, stokWadah), tidak awas; "lupa isi ulang" IR64 Apex: satu catatan, awas + ajakan mencatat tiga ketukan; "dikosongkan" wadah belum aktif DITOLAK; "sesuai" wadah belum aktif boleh (tanpa stokWadah, buku 0); hasil asing / bukan wadah ditolak',
  !C1.tolak && C1.dokumen.length === 1 && C1.dokumen[0].koleksi === 'wadahLiteran' && C1.dokumen[0].data.tipe === 'cek' && C1.dokumen[0].data.wadah === 'Angsa' && C1.dokumen[0].data.hasil === 'sesuai' && C1.dokumen[0].data.bukuKg === 54.7 && C1.dokumen[0].data.stokWadah === 'Wadah Angsa' && C1.hasil === 'sesuai' && C1.sisihKg === 0 && C1.patch.kabarAwas === false && /^Cek wadah Angsa 10:00: sesuai — isi kotak = buku ±54,7 kg$/.test(C1.patch.kabar)
  && !C2.tolak && C2.dokumen.length === 1 && C2.dokumen[0].data.hasil === 'lupa' && C2.patch.kabarAwas === true && /lupa isi ulang — catat isi ulangnya sekarang \(tiga ketukan\), supaya buku ikut naik/.test(C2.patch.kabar)
  && /belum punya buku sendiri — "dikosongkan" baru bisa dicatat sesudah wadahnya aktif/.test(C3.tolak || '') && !C3.dokumen && !C3b.tolak && C3b.dokumen.length === 1 && !C3b.dokumen[0].data.stokWadah && C3b.dokumen[0].data.bukuKg === 0
  && /Pilih hasil ceknya: sesuai · lupa isi ulang · dikosongkan/.test(wbSusunCek('Angsa', 'apa', W).tolak || '') && /bukan wadah/.test(wbSusunCek('Bukan', 'sesuai', W).tolak || ''), J([C1, C2, C3, C3b]));
terapkanKeCache((C1.dokumen || []).concat(C2.dokumen || [], C3b.dokumen || []));
var hW7 = hpp('Wadah Angsa'), laba7 = laba(), tK7 = MEREK.map(tump); var C4 = wbSusunCek('Angsa', 'kosong', W); var c4b = dok(C4, 'batchMasuk'), c4p = dok(C4, 'produksiKemasan'), c4w = dok(C4, 'wadahLiteran');
ok('cek "dikosongkan" Angsa = sisihkan SELURUH buku (54,7 kg) ke karung wadah tanpa timbang + catatan cek: lahir Karung wadah Angsa, pindah 54,7 kg (sisihWadah, modal wadah ikut), karung sisihan (lepas, asal wadah, sisih), cek kosong; sisihKg 54,7; awas',
  !C4.tolak && C4.hasil === 'kosong' && C4.sisihKg === 54.7 && C4.dokumen.length === 4 && c4b.length === 1 && c4b[0].merkList[0].merk === 'Karung wadah Angsa' && c4b[0].merkList[0].karungWadah === 'Angsa' && c4p.length === 1 && J(c4p[0].sumberList) === J([{ merk: 'Wadah Angsa', kg: 54.7 }]) && c4p[0].merkTujuan === 'Karung wadah Angsa' && c4p[0].sisihWadah === 'Angsa' && Math.abs(c4p[0].hppSumberPerKgDipakai - hW7) < 0.001
  && c4w.length === 2 && c4w[0].tipe === 'karung' && c4w[0].merk === 'Karung wadah Angsa' && c4w[0].kg === 54.7 && c4w[0].lepas === true && c4w[0].asal === 'wadah' && c4w[0].sisih === true && c4w[1].tipe === 'cek' && c4w[1].hasil === 'kosong' && c4w[1].bukuKg === 54.7 && c4w[1].stokWadah === 'Wadah Angsa'
  && /dikosongkan — 54,7 kg disisihkan ke karung wadahnya tanpa timbang, kotak jadi 0/.test(C4.patch.kabar) && C4.patch.kabarAwas === true, J(C4));
terapkanKeCache(C4.dokumen || []);
ok('sesudah dikosongkan: wadah 0 (chip 0 L), karung wadah Angsa 54,7 (buku & kolam), karung belakang NG/Kumala/Beo tidak disentuh, laba & tumpukan tiap merek tetap; cek "dikosongkan" lagi cuma mencatat cek (buku sudah 0)',
  buku('Wadah Angsa') === 0 && chipL('Angsa').sisa === 0 && B2(wbKarungWadah('Angsa').bukuKg) === 54.7 && B2(wbKarungWadah('Angsa').sisaKg) === 54.7 && wbKarungBelakang('Angsa', 'NG').bukuKg === 37.5 && wbKarungBelakang('Angsa', 'Kumala').bukuKg === 25 && wbKarungBelakang('Angsa', 'Beo').bukuKg === 50 && laba() === laba7 && J(MEREK.map(tump)) === J(tK7)
  && (function () { var r = wbSusunCek('Angsa', 'kosong', W); return !r.tolak && r.dokumen.length === 1 && r.sisihKg === 0 && /menurut buku kotaknya memang sudah kosong/.test(r.patch.kabar); })(), J([buku('Wadah Angsa'), wbKarungWadah('Angsa'), laba(), laba7, MEREK.map(tump), tK7]));
var CH1 = wbCekHari('2026-09-20'); var chA = CH1.daftar.find(function (x) { return x.W === 'Angsa'; }), chI = CH1.daftar.find(function (x) { return x.W === 'IR64 Apex'; }), chK = CH1.daftar.find(function (x) { return x.W === 'Kosong Satu'; });
ok('cek hari dagang 20 Sep sesudahnya (ditulis 21 Sep 10.00, sebelum jam 12 = cek hari kemarin; hari 19 & 21 nol): Angsa dicek "Dikosongkan" 10:00 (buku saat cek 54,7, oleh kosong toleran), IR64 Apex "Lupa isi ulang", Kosong Satu "Sesuai" walau belum aktif; 3 dicek, belum = Tawon Super; kemarin nol',
  chA.dicek && chA.hasil === 'kosong' && chA.hasilTeks === 'Dikosongkan' && chA.jam === '10:00' && chA.oleh === '' && chA.bukuSaatCek === 54.7 && chA.bukuKg === 0 && chI.dicek && chI.hasilTeks === 'Lupa isi ulang' && chK.dicek && chK.hasilTeks === 'Sesuai' && !chK.aktif && CH1.nDicek === 3 && CH1.nAktif === 3 && J(CH1.belum) === J(['Tawon Super']) && wbCekHari('2026-09-19').nDicek === 0 && wbCekHari('2026-09-21').nDicek === 0, J(CH1));
var kap = susunKapur(KINI).baris.map(function (x) { return x.isi; }).join(' | ');
ok('Papan Kapur: tiga baris cek (dikosongkan · lupa isi ulang · sesuai), buka karung berbuku menyebut tumpukan turun di buku, tanda KURANG pada pindah bertanda, aktivasi karung terbuka jadi buku sendiri, isi ulang = takar ke stok wadah; catatan karung/karungIsi bagian aktivasi & buka berbuku tidak digandakan',
  /Cek wadah Angsa tutup toko: dikosongkan/.test(kap) && /Cek wadah IR64 Apex tutup toko: lupa isi ulang/.test(kap) && /Cek wadah Kosong Satu tutup toko: sesuai/.test(kap) && /Karung NG dibuka di belakang wadah Angsa — tumpukan gudang turun di buku: NG 100 kg → Karung belakang Angsa · NG \(modal ikut\)/.test(kap)
  && /Karung Beo dibuka di belakang wadah Angsa[^|]*buku sumber KURANG 25 kg, DITANDAI untuk dicocokkan/.test(kap) && /Pindahan awal stok wadah IR64 Apex: karung terbuka di belakangnya jadi buku sendiri: Kumala 50 kg/.test(kap) && /Takar ke stok wadah: Karung belakang Angsa · NG 12,5 kg → Wadah Angsa \(modal ikut\)/.test(kap)
  && !/Karung Karung belakang/.test(kap) && !/Karung terbuka Karung belakang/.test(kap) && !/Karung terbuka Kumala disamakan/.test(kap), kap);

// ---- 9 · karung otomatis lewat panel, buka karung dari layar Stok, dua karung dibuka sekaligus
var P3 = susunTakarWadah('Angsa', [{ merk: 'Kumala', takar: 20 }], W, s0()); var p3p = dok(P3, 'produksiKemasan'), p3w = dok(P3, 'wadahLiteran');
ok('panel takar 20 × Kumala (36 kg) > karung belakang Kumala 25 → 39c (owner 30 Sep): karung di belakang DIHABISKAN dulu — dituang SEADANYA 25 kg (takar bertanda seadanya + kgMinta 36, pindah 25 kg karung belakang → wadah), TIDAK membuka karung baru (gudang Kumala tetap 80, tanpa catatan karung / batch); kabarnya menyebut SEADANYA & karung bersih 0; karung baru baru ditanya sesudahnya (bukaKarung 1)',
  !P3.tolak && P3.dokumen.length === 5 && dok(P3, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; }).length === 1 && dok(P3, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; })[0].karungId !== undefined && dok(P3, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; })[0].jenis === 'karungbekas_50kg_kumala' && p3p.length === 1 && J(p3p[0].sumberList) === J([{ merk: KB('Angsa', 'Kumala'), kg: 25 }]) && p3p[0].merkTujuan === 'Wadah Angsa' && p3w.length === 1 && p3w[0].tipe === 'takar' && p3w[0].kg === 25 && p3w[0].sumber[0].seadanya === true && p3w[0].sumber[0].kgMinta === 36
  && J(P3.gudang) === J([]) && P3.hitung.sumber[0].seadanya === true && P3.hitung.sumber[0].bukaKarung === 0 && P3.hitung.sumber[0].kurangKg === 11 && !P3.tandai && /SEADANYA: karung Kumala tinggal 25 kg dari 36 kg yang diminta/.test(P3.patch.kabar) && /bersih 0/.test(P3.patch.kabar)
  && denganCacheSementara(P3.dokumen, function () { var h = hitungTakar('Angsa', [{ merk: 'Kumala', takar: 20 }], s0()); return h.sumber[0].bukaKarung === 1 && !h.sumber[0].seadanya && h.sumber[0].kg === 36; }), J(P3));
var P4 = susunTakarWadah('Angsa', [{ merk: 'Tawon', takar: 2 }], W, s0()); var P4t = susunTakarWadah('Angsa', [{ merk: 'Tawon', takar: 2 }], W, s0(), { tandai: true });
ok('panel takar dari merek yang bukunya minus (Tawon −35): karung baru perlu dibuka → tolak + perluTandai [{Tawon, buku −35, butuh 50, kurang 85}]; dengan tandai → lahir + pindah bertanda, tandai:true, kurang 85', !!P4.tolak && !P4.dokumen && J(P4.perluTandai) === J([{ merk: 'Tawon', buku: -35, butuh: 50, kurang: 85 }]) && !P4t.tolak && P4t.tandai === true && P4t.kurang === 85 && dok(P4t, 'produksiKemasan')[0].perluCocokkan === true && dok(P4t, 'produksiKemasan')[0].selisihKg === 85 && dok(P4t, 'batchMasuk').length === 1 && /DITANDAI untuk dicocokkan/.test(P4t.patch.kabar) && P4t.patch.kabarAwas === true, J([P4, P4t]));
var BK1 = susunBukaKarung('NG', W, 'Angsa'); var BK2 = susunBukaKarung('Beo', W, 'Angsa'); var BK2t = susunBukaKarung('Beo', W, 'Angsa', null, { tandai: true }); var BK3 = susunBukaKarung('NG', W, 'Angsa', { jenis: 'masuk', batchId: 'b1' }); var BK4 = susunBukaKarung('NG', W, 'Kosong Satu');
ok('buka karung dari layar Stok di belakang wadah AKTIF = wbDokBukaKB (pindah + catatan karung; gudang di BUKU NG 361,8 → 311,8 = 7 → 6 karung; kabar menyebut kunci); Beo minus → tolak + perluTandai, dengan tandai → tandai:true; pintu "baru datang" membawa asal & batch; di belakang wadah BELUM aktif = jalur lama (catatan karung saja, tanpa pindah)',
  !BK1.tolak && dok(BK1, 'produksiKemasan').length === 1 && dok(BK1, 'wadahLiteran').length === 1 && dok(BK1, 'wadahLiteran')[0].merk === KB('Angsa', 'NG') && !dok(BK1, 'batchMasuk').length && J(BK1.gudang) === J({ merk: 'NG', kgKarung: 50, dariKg: 361.8, keKg: 311.8, dariKarung: 7, keKarung: 6 }) && BK1.tandai === false
  && /dibuka di belakang wadah Angsa — BUKU: NG 361,8 kg → 311,8 kg, Karung belakang Angsa · NG \+50 kg \(modal ikut\)/.test(BK1.patch.kabar) && !!BK2.tolak && BK2.perluTandai[0].merk === 'Beo' && !BK2t.tolak && BK2t.tandai === true && BK2t.kurang === 50
  && !BK3.tolak && dok(BK3, 'wadahLiteran')[0].asal === 'masuk' && dok(BK3, 'wadahLiteran')[0].batchId === 'b1' && dok(BK3, 'wadahLiteran')[0].bukuBelakang === true && /yang baru datang dari pemasok/.test(BK3.patch.kabar)
  && !BK4.tolak && !dok(BK4, 'produksiKemasan').length && dok(BK4, 'wadahLiteran').length === 1 && dok(BK4, 'wadahLiteran')[0].merk === 'NG' && dok(BK4, 'wadahLiteran')[0].wadah === 'Kosong Satu' && !dok(BK4, 'wadahLiteran')[0].bukuBelakang, J([BK1, BK2, BK2t, BK3, BK4]));
var tAn8 = tump('Angsa'), bAn8 = buku('Angsa'); var U6 = U('Angsa', 'Angsa', { jenis: 'kg', kg: '55' });
ok('"kg" 55 merek Angsa ke wadah Angsa (kosong): belum ada karung Angsa di belakangnya → DUA karung dibuka sekaligus (sebanyak yang perlu): enam dokumen + 1 karung bekas (owner 7 Okt: karung pertama dituang habis, yang kedua sisa 45), dibuka 2, sisa karung belakang 45 (owner 15 Des: buku "Karung bekas Angsa 50 kg" baru → + 2 catatan penyetel harga)', !U6.tolak && U6.dokumen.length === 9 && dok(U6, 'stokBahanLiteran').filter(function (d) { return d.lahirKarungBekas; }).length === 1 && dok(U6, 'stokBahanLiteran').filter(function (d) { return d.nilaiKarungBekas; }).length === 2 && U6.hitung.dibuka === 2 && U6.hitung.sisaKB === 45 && U6.hitung.isiBaru === 55 && dok(U6, 'wadahLiteran').filter(function (d) { return d.tipe === 'karung'; }).length === 2 && J(dok(U6, 'produksiKemasan')[0].sumberList) === J([{ merk: 'Angsa', kg: 100 }]) && dok(U6, 'batchMasuk').length === 1 && /2 karung Angsa dibuka dari tumpukan gudang: buku Angsa 200 kg → 100 kg · sisa di karung belakang ±45 kg/.test(U6.patch.kabar), J(U6));
terapkanKeCache(U6.dokumen || []);
ok('sesudahnya: buku Angsa −100, tumpukan Angsa −100, karung belakang Angsa · Angsa 45 (buku = kolam, 2 karung), wadah 55', B2(buku('Angsa') - bAn8) === -100 && B2(tump('Angsa') - tAn8) === -100 && wbKarungBelakang('Angsa', 'Angsa').bukuKg === 45 && wbKarungBelakang('Angsa', 'Angsa').kolamKg === 45 && buku('Wadah Angsa') === 55, J([buku('Angsa'), bAn8, tump('Angsa'), tAn8, wbKarungBelakang('Angsa', 'Angsa'), buku('Wadah Angsa')]));

// ---- 10 · dua angka satu kotak: wadah AKTIF (7b)
ok('selisih wadah aktif: semua karung belakang Angsa & IR64 Apex kolam = buku → ada:false', !wbSelisihWadah('Angsa', s0()).ada && !wbSelisihWadah('IR64 Apex', s0()).ada && wbKarungBelakangWadah('Angsa').length === 4 && wbKarungBelakangWadah('Angsa').every(function (k) { return k.selisihKg === 0; }), J(wbKarungBelakangWadah('Angsa')));
var SWa = denganCacheSementara(susunSamakanKarung(KB('Angsa', 'NG'), '30', W, 'Angsa').dokumen, function () { return wbSelisihWadah('Angsa', s0()); });
ok('karung belakang NG disamakan jadi 30 kg (buku 37,5) → selisih 7,5 kg DISEBUT: "catatan ±30 kg vs buku 37,5 kg — timbang karungnya (Cocokkan)"; karung lain diam', SWa.ada && SWa.baris.length === 1 && SWa.baris[0].jenis === 'karung-belakang' && SWa.baris[0].merk === 'NG' && SWa.baris[0].selisihKg === -7.5 && SWa.teks === 'karung NG di belakang: catatan ±30 kg vs buku 37,5 kg — selisih 7,5 kg, timbang karungnya (Stok › Cocokkan › Wadah literan)', J(SWa));
ok('karung belakang berurutan buku terbesar dulu: Beo 50, Angsa 45, NG 37,5, Kumala 25', J(wbKarungBelakangWadah('Angsa').map(function (k) { return k.merk + ' ' + k.bukuKg; })) === J(['Beo 50', 'Angsa 45', 'NG 37.5', 'Kumala 25']));

// ---- 11 · tutup buku, katalog kasir, daftar merek, deretan (9)
var TB = pembukaBuku(2026, W); var tbb = dok(TB, 'batchMasuk')[0] || { merkList: [] }; var tbKB = tbb.merkList.filter(function (r) { return kb_(r.merk); });
ok('tutup buku: baris saldo pembuka tiap buku karung belakang membawa karungBelakang + merkAsal (bukan karungWadah / stokWadah); buku wadah stokWadah; karung wadah karungWadah', tbKB.length === 6 && tbKB.every(function (r) { return r.karungBelakang && r.merkAsal && !r.karungWadah && !r.stokWadah; }) && tbKB.some(function (r) { return r.merk === KB('Angsa', 'NG') && r.karungBelakang === 'Angsa' && r.merkAsal === 'NG'; }) && tbKB.some(function (r) { return r.merk === KB('Angsa', 'Beo') && r.merkAsal === 'Beo'; })
  && tbb.merkList.some(function (r) { return r.merk === 'Wadah Angsa' && r.stokWadah === 'Angsa'; }) && tbb.merkList.some(function (r) { return r.merk === 'Karung wadah Angsa' && r.karungWadah === 'Angsa'; }), J(tbb.merkList));
var kk = kkIsi(); var kwA = kk.merkKarung.find(function (m) { return m.merk === 'Wadah Angsa'; });
ok('katalog HP kasir (wbSaringKatalogKasir): tidak ada baris kunci karung belakang; buku wadah tetap berharga liter wadahnya (Wadah Angsa 13.000/L, Wadah IR64 Apex 12.000/L) tanpa karung', !kk.merkKarung.some(function (m) { return kb_(m.merk); }) && !!kwA && kwA.hargaPerLiter === 13000 && kwA.karung50 === false && kk.merkKarung.find(function (m) { return m.merk === 'Wadah IR64 Apex'; }).hargaPerLiter === 12000, J(kk.merkKarung.map(function (m) { return m.merk; })));
var sm = stokMerekSaja(hitungStokKarungPerMerk());
ok('stokMerekSaja membuang kunci karung belakang, buku wadah, karung wadah — merek pemasok tetap', !Object.keys(sm).some(function (k) { return /^Karung belakang |^Wadah |^Karung wadah /.test(k); }) && !!sm['NG'] && !!sm['Beo'] && !!sm['Tawon'] && Object.keys(hitungStokKarungPerMerk()).filter(kb_).length === 6, J(Object.keys(sm)));
var bocor = bocorKB();
ok('kunci karung belakang tidak bocor ke daftar merek (rak karung/repack/literan, karung gudang, campuran, harga, barang masuk, cocokkan tumpukan, kedatangan (batch lahir), HPP, tempat, belanja, lokasi, katalog kasir, stokMerekSaja)', Object.keys(bocor).every(function (k) { return bocor[k] === 0; }), J(bocor));
var dr = deretanKarung().filter(function (k) { return kb_(k.merk); });
ok('deretan karung: tiap karung belakang berbuku tampil dengan label MEREK ASAL & letak di belakang wadahnya; k.merk = kunci buku, k.merkAsal = merek', dr.length === 6 && dr.every(function (k) { return k.merkAsal && /di belakang wadah /.test(k.letak) && k.label.indexOf(k.merkAsal + ' ') === 0; }) && dr.some(function (k) { return k.merk === KB('Angsa', 'NG') && k.merkAsal === 'NG' && k.letak === 'karung NG di belakang wadah Angsa' && k.label === 'NG ±37,5 kg'; }), J(dr.map(function (k) { return [k.merk, k.merkAsal, k.letak, k.label]; })));
var HM = hitungMasuk({ tanggal: '2026-09-21', baris: [{ merk: KB('Angsa', 'NG'), jumlahKarung: '1', beratKarung: '50', hargaPerKg: '12000' }] });
ok('barang masuk atas nama kunci karung belakang DITOLAK dengan kalimat (buku khusus)', HM.baris[0].masalah.indexOf('buku KHUSUS') >= 0, J(HM.baris[0]));

// ---- 12 · tanda "untuk dicocokkan": pita Jual & kartu keempat Gudang (5)
var TBn = notaTembusBelumCocok(); var G = susunGudang('cocok', KINI);
ok('L.notaTembusBelumCocok memuat pindah bertanda: nama = merek asal (Beo 25, Tawon 35), dua baris jenis takar bernama wadah, ringkas; kartu keempat Gudang (jwbCocok lewat susunGudang) punya baris tembus|Beo & tembus|Tawon "… kg tembus · belum dicocokkan" (awas); n = 2 (tiap pindah bertanda dihitung lewat trxId "takar<id>", tidak tertimpa trxId kosong dari wbPindahTembusBelumCocok)',
  J(TBn.nama) === J([{ nama: 'Beo', kg: 25, n: 1 }, { nama: 'Tawon', kg: 35, n: 1 }]) && TBn.baris.length === 2 && TBn.n === 2 && TBn.baris.every(function (b) { return b.jenis === 'takar' && b.wadah && b.selisihKg > 0 && /^takar/.test(b.trxId); }) && TBn.ringkas === 'Beo 25 kg, Tawon 35 kg'
  && G.jawab.baris.some(function (b) { return b.kunci === 'tembus|Beo' && b.n === '25 kg tembus' && b.nKet === 'belum dicocokkan' && b.awas === true; }) && G.jawab.baris.some(function (b) { return b.kunci === 'tembus|Tawon' && b.n === '35 kg tembus'; }) && G.kartu.find(function (k) { return k.id === 'cocok'; }).awas === true, J([TBn, G.jawab.baris.slice(0, 3)]));
var cocok = function (m, tgl, ekstra) { return { koleksi: 'penyesuaianStok', data: Object.assign({ id: 'ps-' + m + '-' + tgl + (ekstra ? '-r' : ''), tanggal: tgl, jam: '18:00', merk: m, kgSistem: 0, kgFisik: 0, selisihKg: 0, alasan: 'hitung', nilaiRp: 0, hppPerKgSaatOpname: 0 }, ekstra || {}) }; };
ok('tuntas = cocokkan merek asal bertanggal ≥ dokumen: Tawon 21 Sep → tinggal Beo (kartu keempat ikut); Tawon 20 Sep / rework / merek lain → tanda tetap; Beo & Tawon 22 Sep → kosong',
  denganCacheSementara([cocok('Tawon', '2026-09-21')], function () { return notaTembusBelumCocok().ringkas === 'Beo 25 kg' && !susunGudang('cocok', KINI).jawab.baris.some(function (b) { return b.kunci === 'tembus|Tawon'; }); })
  && denganCacheSementara([cocok('Tawon', '2026-09-20'), cocok('Tawon', '2026-09-21', { dariRework: true }), cocok('NG', '2026-09-22')], function () { return notaTembusBelumCocok().nama.length === 2 && notaTembusBelumCocok().baris.length === 2; })
  && denganCacheSementara([cocok('Beo', '2026-09-22'), cocok('Tawon', '2026-09-22')], function () { return notaTembusBelumCocok().nama.length === 0 && notaTembusBelumCocok().n === 0 && !wbPindahTembusBelumCocok().length && !susunGudang('cocok', KINI).jawab.baris.some(function (b) { return /^tembus\|/.test(b.kunci); }); }));

// ---- 12b · 39b no. 15: kartu keempat Gudang — buku KHUSUS (buku wadah, karung belakang) ikut umur cocokkan wadah (dulu "belum pernah" selamanya)
var HARI15 = hariIniIso(KINI); var rowG = function (m) { return susunGudang('cocok', KINI).jawab.baris.filter(function (b) { return b.kunci === 'karung|' + m; })[0] || null; };
var wA15 = wbKunci('Angsa'), kbA15 = KB('Angsa', 'NG'); var r0w = rowG(wA15), r0k = rowG(kbA15);
ok('39b-15 sebelum: buku wadah & karung belakang Angsa di kartu Gudang "belum pernah" dicocokkan (awas)', !!r0w && r0w.n === 'belum pernah' && r0w.awas && !!r0k && r0k.n === 'belum pernah' && r0k.awas, J([r0w, r0k]));
ok('39b-15 cocokkan wadah yang PAS (tanpa selisih → cuma titik samakan isi & isi karung bertanda dariCocok) → kedua buku khusus "0 hari", tidak awas',
  denganCacheSementara([{ koleksi: 'wadahLiteran', data: { id: 'wl-c15a', tanggal: HARI15, jam: '18:00', wadah: 'Angsa', tipe: 'isi', isiKg: 40, stokWadah: wA15, dariCocok: true } },
    { koleksi: 'wadahLiteran', data: { id: 'wl-c15b', tanggal: HARI15, jam: '18:00', tipe: 'karungIsi', merk: kbA15, isiKg: 30, wadah: 'Angsa', dariCocok: true } }], function () { var a = rowG(wA15), b = rowG(kbA15); return !!a && a.n === '0 hari' && !a.awas && !!b && b.n === '0 hari' && !b.awas; }),
  J([rowG(wA15), rowG(kbA15)]));
ok('39b-15 penyesuaian cocokkan wadah (bagian wadah) atas buku khusus → umurnya ikut; atas MEREK biasa (bagian wadah) → umur merek TIDAK ikut (putaran 27: tumpukannya belum dihitung)',
  denganCacheSementara([cocok(kbA15, HARI15, { bagian: 'wadah', wadah: 'Angsa' }), cocok('NG', HARI15, { bagian: 'wadah', wadah: 'Angsa' })], function () { var b = rowG(kbA15), g = rowG('NG'); return !!b && b.n === '0 hari' && !(g && g.n === '0 hari'); }),
  J([rowG(kbA15), rowG('NG')]));
ok('39b-15 titik samakan / isi karung TANPA dariCocok (isi ulang biasa) tidak dihitung sebagai cocokkan',
  denganCacheSementara([{ koleksi: 'wadahLiteran', data: { id: 'wl-c15c', tanggal: HARI15, jam: '18:00', wadah: 'Angsa', tipe: 'isi', isiKg: 40, stokWadah: wA15 } }], function () { var a = rowG(wA15); return !!a && a.n === 'belum pernah'; }));

// ---- 12c · 39b no. 5: cocokkan wadah menghitung BUKU karung berbuku sendiri (bukan catatan kolam), semua karung di belakang wadah, karung sisihan, buku wadah 0
var Y5 = { sebagian: true, ganda: true, aneh: true, susutPositif: true }; var W5c = Object.assign({}, W, { tanggal: HARI15, jam: '19:00' });
var kbAA = KB('Angsa', 'Angsa'), kbAN = KB('Angsa', 'NG'); var slotA = function () { return karungUntukWadah('Angsa').merk; };
var baris5 = function (k) { return barangCocok('wadah').filter(function (b) { return b.kunci === k; })[0] || null; };
var kKh = function (kunci, lok) { return 'karungKhusus|' + kunci + '|#|' + lok; };
var SA5 = susunSamakanKarung(kbAA, '40', W5c, 'Angsa');
ok('39b-5 karung terdepan wadah berbuku sendiri: tercatat = BUKU (45), catatannya (disamakan 40) disebut terpisah; ditimbang 40 → penyesuaian buku karung itu −5 (bagian wadah) + catatan diset 40 bertanda dariCocok; sesudahnya buku = catatan = 40, karung terdepan tetap',
  slotA() === kbAA && denganCacheSementara(SA5.dokumen, function () { var b = baris5('wadah|Angsa'); var H = {}; H['wadah|Angsa'] = '55'; H['wadahKarung|Angsa'] = '40'; var A = {}; A['wadah|Angsa'] = 'uji timbang';
    var P = susunSimpanCocok('wadah', H, A, W5c, Y5); var ps = dok(P, 'penyesuaianStok'), wl = dok(P, 'wadahLiteran').filter(function (d) { return d.tipe === 'karungIsi'; });
    var hitPas = susunCocok('wadah', { 'wadahKarung|Angsa': String(b.karungSistem) }, {}, Y5).baris.filter(function (x) { return x.kunci === 'wadah|Angsa'; })[0];
    return b.karungNama === kbAA && b.karungBuku === true && b.karungSistem === 45 && b.karungCatatan === 40 && hitPas.selisih === 0 && !P.tolak && ps.length === 1 && ps[0].merk === kbAA && ps[0].selisihKg === -5 && ps[0].kgSistem === 45 && ps[0].kgFisik === 40 && ps[0].bagian === 'wadah' && ps[0].wadah === 'Angsa'
      && wl.length === 1 && wl[0].merk === kbAA && wl[0].isiKg === 40 && wl[0].wadah === 'Angsa' && wl[0].dariCocok === true && !wl[0].diamSlot
      && denganCacheSementara(P.dokumen, function () { return buku(kbAA) === 40 && wbKarungBelakang('Angsa', 'Angsa').kolamKg === 40 && slotA() === kbAA && !wbSelisihWadah('Angsa', s0()).ada; }); }),
  J(denganCacheSementara(SA5.dokumen, function () { return baris5('wadah|Angsa'); })));
ok('39b-5 karung KEDUA dst. di belakang wadah punya baris sendiri (Beo, NG, Kumala; bukan karung terdepan Angsa·Angsa), tercatat = bukunya; NG ditimbang 30 → penyesuaian −7,5 atas buku NG di belakang Angsa, catatan 30 bertanda diamSlot; karung terdepan TETAP Angsa·Angsa; kartu Gudang "0 hari"',
  (function () { var ks = barangCocok('wadah').filter(function (b) { return b.jenis === 'karung' && b.lokasi === 'Angsa'; }).map(function (b) { return b.karungNama; }).sort();
    var H = {}; H[kKh(kbAN, 'Angsa')] = '30'; var A = {}; A[kKh(kbAN, 'Angsa')] = 'uji timbang'; var P = susunSimpanCocok('wadah', H, A, W5c, Y5); var ps = dok(P, 'penyesuaianStok'), wl = dok(P, 'wadahLiteran');
    return J(ks) === J([KB('Angsa', 'Beo'), KB('Angsa', 'Kumala'), kbAN].sort()) && baris5(kKh(kbAN, 'Angsa')).karungSistem === 37.5 && !P.tolak && ps.length === 1 && ps[0].merk === kbAN && ps[0].selisihKg === -7.5 && ps[0].wadah === 'Angsa'
      && wl.length === 1 && wl[0].tipe === 'karungIsi' && wl[0].merk === kbAN && wl[0].isiKg === 30 && wl[0].wadah === 'Angsa' && wl[0].diamSlot === true && wl[0].dariCocok === true && /1 karung dihitung/.test(P.patch.kabar)
      && denganCacheSementara(P.dokumen, function () { var g = rowG(kbAN); return buku(kbAN) === 30 && wbKarungBelakang('Angsa', 'NG').kolamKg === 30 && slotA() === kbAA && !!g && g.n === '0 hari' && !g.awas && !baris5(kKh(kbAN, 'Angsa')).ada; }); })(),
  J(barangCocok('wadah').filter(function (b) { return b.jenis === 'karung'; }).map(function (b) { return [b.kunci, b.karungSistem, b.karungCatatan]; })));
ok('39b-5 samakan karung KEDUA dari rincian wadah bertanda diamSlot (karung terdepan tidak pindah); samakan karung terdepan tidak',
  (function () { var a = susunSamakanKarung(kbAN, '30', W5c, 'Angsa'), b = susunSamakanKarung(kbAA, '44', W5c, 'Angsa');
    return a.dokumen[0].data.diamSlot === true && !b.dokumen[0].data.diamSlot && denganCacheSementara(a.dokumen, function () { return slotA() === kbAA; }); })());
var KW5 = 'Karung wadah Angsa'; var SS5 = wbSusunSisih('Angsa', '10', W5c);
ok('39b-5 karung SISIHAN wadah (buku sendiri, lepas) punya baris cocokkan; ditimbang 8 → penyesuaian −2 atas bukunya + catatan lepas 8 bertanda dariCocok; kartu Gudang "0 hari"',
  !SS5.tolak && denganCacheSementara(SS5.dokumen, function () { var k = kKh(KW5, ''); var b = baris5(k); var H = {}; H[k] = '8'; var A = {}; A[k] = 'uji timbang'; var P = susunSimpanCocok('wadah', H, A, W5c, Y5); var ps = dok(P, 'penyesuaianStok'), wl = dok(P, 'wadahLiteran');
    return !!b && b.karungSistem === B2(buku(KW5)) && b.lokasi === '' && ps.length === 1 && ps[0].merk === KW5 && B2(ps[0].selisihKg) === B2(8 - buku(KW5)) && wl.length === 1 && wl[0].lepas === true && !wl[0].wadah && wl[0].dariCocok === true
      && denganCacheSementara(P.dokumen, function () { var g = rowG(KW5); return B2(buku(KW5)) === 8 && !!g && g.n === '0 hari'; }); }),
  J(denganCacheSementara(SS5.dokumen || [], function () { return [buku(KW5), baris5(kKh(KW5, ''))]; })));
var NOL5 = cocok(wbKunci('Angsa'), '2026-09-21', { kgSistem: buku(wbKunci('Angsa')), kgFisik: 0, selisihKg: -buku(wbKunci('Angsa')), bagian: 'wadah', wadah: 'Angsa' });
ok('39b-5 buku wadah 0 (dikosongkan) lalu dihitung 40 kg: selisih +40 jatuh ke buku wadah itu (dulu hilang: "tidak ada buku yang berubah"), minta yakin stok bertambah; sesudahnya buku wadah 40',
  denganCacheSementara([NOL5], function () { var H = { 'wadah|Angsa': '40' }; var A = { 'wadah|Angsa': 'uji isi tanpa catat' }; var t = susunSimpanCocok('wadah', H, A, W5c, { sebagian: true, ganda: true, aneh: true }); var P = susunSimpanCocok('wadah', H, A, W5c, Y5);
    var ps = dok(P, 'penyesuaianStok').filter(function (d) { return d.merk === wbKunci('Angsa'); });
    return buku(wbKunci('Angsa')) === 0 && t.perluYakin === 'susutPositif' && ps.length === 1 && ps[0].selisihKg === 40 && ps[0].kgSistem === 0 && ps[0].kgFisik === 40 && denganCacheSementara(P.dokumen, function () { return buku(wbKunci('Angsa')) === 40; }); }),
  J(denganCacheSementara([NOL5], function () { return [buku(wbKunci('Angsa')), wbKomposisiBaru('Angsa', 40)]; })));

var kbAK = KB('Angsa', 'Kumala'); var SKN = susunSamakanKarung(kbAN, '30', W5c, 'Angsa');
ok('39b-5 kembalikan karung berbuku yang catatannya (30) ≠ bukunya (37,5): yang dipindah balik = BUKU 37,5 (dulu catatan 30 → 7,5 kg tertinggal di buku karung yang sudah tidak ada); kabar menyebut catatannya; buku karung belakang 0, buku NG naik 37,5',
  denganCacheSementara(SKN.dokumen, function () { var bNG = buku('NG'); var R = susunKembalikanKarung(kbAN, 'Angsa', W5c, true); var pk = dok(R, 'produksiKemasan');
    return !R.tolak && pk.length === 1 && pk[0].ukuranKemasan === 37.5 && /buku karung belakang 37,5 kg dipindah balik ke buku NG \(catatan karungnya ±30 kg/.test(R.patch.kabar) && R.patch.kabarAwas === true
      && denganCacheSementara(R.dokumen, function () { return B2(buku(kbAN)) === 0 && B2(buku('NG') - bNG) === 37.5; }); }),
  J(denganCacheSementara(SKN.dokumen, function () { return susunKembalikanKarung(kbAN, 'Angsa', W5c, true); })));
var MIN5 = [cocok(kbAK, '2026-09-21', { kgSistem: 25, kgFisik: -3, selisihKg: -28, bagian: 'wadah', wadah: 'Angsa' })].concat(susunSamakanKarung(kbAK, '0', W5c, 'Angsa').dokumen);
var KCL5 = [cocok(kbAK, '2026-09-21', { kgSistem: 25, kgFisik: 0.3, selisihKg: -24.7, bagian: 'wadah', wadah: 'Angsa' })].concat(susunSamakanKarung(kbAK, '0', W5c, 'Angsa').dokumen);
ok('39b-5 hapus karung habis yang bukunya MINUS 3 kg: ketukan pertama menyebut MINUS & LEBIH; ketukan kedua mencatat lebih +3 (buku jadi 0; dulu minus tertinggal). Sisa buku kecil 0,3 kg ikut dicatat susut tanpa ketukan kedua',
  denganCacheSementara(MIN5, function () { var a = susunHapusKarungHabis(kbAK, 'Angsa', W5c, false), b = susunHapusKarungHabis(kbAK, 'Angsa', W5c, true); var ps = dok(b, 'penyesuaianStok');
    return buku(kbAK) === -3 && !!a.tolak && a.perluYakin === true && /MINUS 3 kg/.test(a.tolak) && /LEBIH 3 kg/.test(a.tolak) && ps.length === 1 && ps[0].selisihKg === 3 && /lebih 3 kg dicatat/.test(b.patch.kabar)
      && denganCacheSementara(b.dokumen, function () { return B2(buku(kbAK)) === 0; }); })
  && denganCacheSementara(KCL5, function () { var c = susunHapusKarungHabis(kbAK, 'Angsa', W5c, false); var ps = dok(c, 'penyesuaianStok');
    return !c.tolak && ps.length === 1 && ps[0].selisihKg === -0.3 && /susut 0,3 kg dicatat/.test(c.patch.kabar) && denganCacheSementara(c.dokumen, function () { return B2(buku(kbAK)) === 0; }); }),
  J([denganCacheSementara(MIN5, function () { return [buku(kbAK), susunHapusKarungHabis(kbAK, 'Angsa', W5c, false)]; }), denganCacheSementara(KCL5, function () { return susunHapusKarungHabis(kbAK, 'Angsa', W5c, false); })]));

var AD5 = 'Adukan Contoh 50 kg'; var AD5dok = [wbDokLahir([{ merk: AD5, bukuAdukan: 'Adukan Contoh|50' }], W5c), wbDokPindah([{ merk: 'NG', kg: 50 }], AD5, W5c),
  { koleksi: 'wadahLiteran', data: { id: 'wl-ad5a', tanggal: HARI15, jam: '18:10', tipe: 'karung', merk: AD5, kg: 50, wadah: 'Campur Dua' } },
  { koleksi: 'wadahLiteran', data: { id: 'wl-ad5b', tanggal: HARI15, jam: '18:20', tipe: 'takar', wadah: 'Campur Dua', bukuAsal: true, sumber: [{ merk: AD5, kg: 10, dari: 'Campur Dua' }] } }].filter(Boolean);
ok('39b-5 (tinjauan G5) kemasan adukan dibuka di belakang wadah BELUM aktif & 10 kg sudah dituang: tercatat karungnya = buku 50 − bagian di wadah 10 = 40 (bukan 50); karungnya dihitung hari ini tapi wadah Campur Dua terakhir dihitung 19 Sep → kartu Gudang adukan "2 hari" (bukan "0 hari")',
  denganCacheSementara(AD5dok, function () { var b = baris5('wadah|Campur Dua'); var wl = { koleksi: 'wadahLiteran', data: { id: 'wl-ad5c', tanggal: HARI15, jam: '18:30', tipe: 'karungIsi', merk: AD5, isiKg: 40, wadah: 'Campur Dua', dariCocok: true } };
    return buku(AD5) === 50 && !!b && b.karungNama === AD5 && b.karungBuku === true && b.karungSistem === 40 && b.karungCatatan === 40 && denganCacheSementara([wl], function () { var g = rowG(AD5); return !!g && g.n === '2 hari'; }); }),
  J(denganCacheSementara(AD5dok, function () { return [buku(AD5), baris5('wadah|Campur Dua'), wbBagianMerk()[AD5]]; })));
// ---- 12d · 39b no. 6: ganti nama wadah AKTIF memindah buku karung di belakang (dulu tertinggal yatim → isi ulang membuka karung baru dari tumpukan)
var kb6 = wbKarungBelakangWadah('Angsa'); var t6 = tumpukanGudang('NG').kg; var v6 = nilai(); var berdiri6 = wbMerkAsal(karungUntukWadah('Angsa').merk); var GN6 = wbSusunGantiNama('Angsa', 'Angsa Enam', W);
ok('39b-6 ganti nama Angsa → Angsa Enam: tiap buku karung belakang pindah ke "Karung belakang Angsa Enam · M" (buku & catatan sama, yang lama 0), karung yang berdiri tetap berdiri, tumpukan gudang NG & nilai stok tidak bergeser',
  !GN6.tolak && kb6.length > 0 && denganCacheSementara(GN6.dokumen, function () { var baru = wbKarungBelakangWadah('Angsa Enam');
    return kb6.every(function (k) { var b = baru.filter(function (x) { return x.merk === k.merk; })[0]; return !!b && B2(b.bukuKg) === B2(k.bukuKg) && (!k.diketahui || B2(b.kolamKg) === B2(k.kolamKg)) && B2(buku(k.kunci)) === 0; })
      && Math.abs(tumpukanGudang('NG').kg - t6) < 0.011 && nilai() === v6 && wbMerkAsal(karungUntukWadah('Angsa Enam').merk) === berdiri6; }),
  J([GN6.tolak, kb6.map(function (k) { return k.merk + ' ' + k.bukuKg + '/' + k.kolamKg; })]));
ok('39b-6 sesudah ganti nama tidak ada catatan karung yang tertinggal di nama lama "Angsa" (dulu kolam lama dinolkan di tempat lepas, catatan di belakang Angsa tetap berisi → karung hantu di deretan)',
  !GN6.tolak && denganCacheSementara(GN6.dokumen, function () { return !semuaKarungTerbuka().some(function (k) { return k.lokasi === 'Angsa' && Math.abs(k.sisaMentahKg) > 0.004; }) && !deretanKarung().some(function (k) { return k.lokasi === 'Angsa' && k.sisaMentahKg > 0.004; }); }),
  J(denganCacheSementara(GN6.dokumen || [], function () { return semuaKarungTerbuka().filter(function (k) { return k.lokasi === 'Angsa'; }).map(function (k) { return k.merk + ' ' + k.sisaMentahKg; }); })));
var kt6 = wbKomposisiTurunan('Angsa');
ok('39b-6 sesudah ganti nama komposisi isi (merek asal dari riwayat isi ulang) ikut nama baru — dulu titik samakan baru tanpa komposisi → "belum ada isi ulang tercatat"',
  kt6.daftar.length > 0 && denganCacheSementara(GN6.dokumen, function () { var b = wbKomposisiTurunan('Angsa Enam'); return b.daftar.length === kt6.daftar.length && b.daftar.every(function (x, i) { return x.merk === kt6.daftar[i].merk && Math.abs(x.kg - kt6.daftar[i].kg) < 0.011; }) && b.banding === kt6.banding; }),
  J([kt6.daftar, denganCacheSementara(GN6.dokumen || [], function () { return wbKomposisiTurunan('Angsa Enam').daftar; })]));
ok('39b-6 tinjauan W2: sesudah ganti nama, bila karung terdepan ditutup, yang maju = karung yang sama seperti di nama lama (urutan buka dipertahankan, bukan buku terkecil)',
  (function () { var BEO = [{ koleksi: 'wadahLiteran', data: { id: 'wl-w2b', tanggal: hariIniIso(KINI), jam: '23:50', tipe: 'karungIsi', merk: KB('Angsa', 'Beo'), isiKg: 50, wadah: 'Angsa' } }];
   return denganCacheSementara(BEO, function () { var GN = wbSusunGantiNama('Angsa', 'Angsa Enam', W); var dep = karungUntukWadah('Angsa').merk; var tutup = function (W, k) { return [{ koleksi: 'wadahLiteran', data: { id: 'wl-w2-' + W, tanggal: hariIniIso(KINI), jam: '23:59', tipe: 'karungIsi', merk: k, isiKg: 0, wadah: W, dikembalikan: true } }]; };
    var majuL = denganCacheSementara(tutup('Angsa', dep), function () { return wbMerkAsal(karungUntukWadah('Angsa').merk); });
    var majuB = denganCacheSementara(GN.dokumen, function () { var d = karungUntukWadah('Angsa Enam').merk; return denganCacheSementara(tutup('Angsa Enam', d), function () { return wbMerkAsal(karungUntukWadah('Angsa Enam').merk); }); });
    return dep === KB('Angsa', 'Beo') && majuL === 'Angsa' && majuB === 'Angsa'; }); })(),
  J((function () { var dep = karungUntukWadah('Angsa').merk; return [dep, wbKarungBelakangWadah('Angsa').map(function (k) { return k.merk + ' ' + karungBelakang(k.kunci, 'Angsa').sejakTanggal + ' ' + karungBelakang(k.kunci, 'Angsa').sejakJam; })]; })()));
var TUT6 = [{ koleksi: 'wadahLiteran', data: { id: 'wl-w1a', tanggal: hariIniIso(KINI), jam: '23:58', tipe: 'karungIsi', merk: KB('Angsa', 'Kumala'), isiKg: 0, wadah: 'Angsa', selesai: true } }];
ok('39b-6 tinjauan W1: kolam karung Kumala yang sudah DITUTUP (dihapus habis) tidak dihidupkan lagi di nama baru — tidak ada catatan karung Kumala di belakang Angsa Enam',
  denganCacheSementara(TUT6, function () { var G = wbSusunGantiNama('Angsa', 'Angsa Enam', W); return !G.tolak && denganCacheSementara(G.dokumen, function () { return !karungBelakang(KB('Angsa Enam', 'Kumala'), 'Angsa Enam').diketahui; }); }),
  J(denganCacheSementara(TUT6, function () { var G = wbSusunGantiNama('Angsa', 'Angsa Enam', W); return denganCacheSementara(G.dokumen || [], function () { return karungBelakang(KB('Angsa Enam', 'Kumala'), 'Angsa Enam'); }); })));
var kbNG6 = kb6.filter(function (k) { return k.merk === 'NG'; })[0];
ok('39b-6 sesudah ganti nama, isi ulang 1 kg NG dari Angsa Enam memakai karung di belakangnya (tidak membuka karung baru dari tumpukan)',
  !kbNG6 || kbNG6.bukuKg < 1 || denganCacheSementara(GN6.dokumen, function () { var r = wbSusunIsiUlangTiga('Angsa Enam', 'NG', { jenis: 'kg', kg: '1' }, W, s0()); return !r.tolak && r.hitung.dibuka === 0; }),
  J(kbNG6));
ok('39b-6 buku karung belakang MINUS → ganti nama ditolak (samakan dulu), tidak dipindah diam-diam',
  denganCacheSementara([{ koleksi: 'penyesuaianStok', data: { id: 'ps-min6', tanggal: hariIniIso(KINI), jam: '09:00', merk: KB('Angsa', 'NG'), kgSistem: 0, kgFisik: 0, selisihKg: -999, alasan: 'uji', nilaiRp: 0, hppPerKgSaatOpname: 0 } }], function () { return /Karung di belakang Angsa tercatat minus/.test(wbSusunGantiNama('Angsa', 'Angsa Enam', W).tolak || ''); }));

// ---- 12e · 39b no. 16: cocokkan wadah AKTIF tidak memutus komposisi turunan (dulu titik samakan baru tanpa komposisi → "belum ada isi ulang", lalu 100 % merek terakhir)
var kt16 = wbKomposisiTurunan('Angsa'); var H16 = { 'wadah|Angsa': String(buku(wbKunci('Angsa'))) }; var C16 = susunSimpanCocok('wadah', H16, {}, Object.assign({}, W, { tanggal: hariIniIso(KINI), jam: '19:30' }), { sebagian: true, ganda: true, aneh: true, susutPositif: true });
ok('39b-16 cocokkan wadah Angsa yang pas: titik samakan membawa komposisi turunan (Σ = hitungan); sesudahnya komposisi & banding sama, bukan "belum ada isi ulang"; isi ulang 1 kg NG sesudahnya menambah bagian NG, bukan jadi 100 % NG',
  kt16.daftar.length > 1 && !C16.tolak && (function () { var isi = dok(C16, 'wadahLiteran').filter(function (d) { return d.tipe === 'isi'; })[0]; var k = isi && isi.komposisi || {};
    return !!isi && isi.stokWadah === wbKunci('Angsa') && Math.abs(Object.keys(k).reduce(function (a, m) { return a + k[m]; }, 0) - isi.isiKg) < 0.011
      && denganCacheSementara(C16.dokumen, function () { var b = wbKomposisiTurunan('Angsa'); var sama = b.banding === kt16.banding && b.daftar.length === kt16.daftar.length;
        var U = wbSusunIsiUlangTiga('Angsa', 'NG', { jenis: 'kg', kg: '1' }, Object.assign({}, W, { tanggal: hariIniIso(KINI), jam: '19:40' }), s0());
        return sama && !U.tolak && denganCacheSementara(U.dokumen, function () { var c = wbKomposisiTurunan('Angsa'); return c.daftar.length === kt16.daftar.length && c.daftar.some(function (x) { return x.merk === 'NG'; }); }); }); })(),
  J([kt16.daftar, C16.tolak, denganCacheSementara(C16.dokumen || [], function () { return wbKomposisiTurunan('Angsa').daftar; })]));

// ---- 12c+ · 39b no. 5 tinjauan: H2 satu buku dua tempat dihitung sekali; H3 kolam ditutup tidak dapat baris; H5 batas % karung; H6 kalimat kembalikan menyebut buku
var AD2 = 'Adukan Dua 5 kg'; var AD2dok = [wbDokLahir([{ merk: AD2, bukuAdukan: 'Adukan Dua|5' }], W5c), wbDokPindah([{ merk: 'NG', kg: 10 }], AD2, W5c),
  { koleksi: 'wadahLiteran', data: { id: 'wl-h2a', tanggal: HARI15, jam: '18:40', tipe: 'karung', merk: AD2, kg: 5, wadah: 'Kosong Satu' } },
  { koleksi: 'wadahLiteran', data: { id: 'wl-h2b', tanggal: HARI15, jam: '18:41', tipe: 'karung', merk: AD2, kg: 5, lepas: true } },
  { koleksi: 'wadahLiteran', data: { id: 'wl-h2c', tanggal: HARI15, jam: '18:42', tipe: 'karungIsi', merk: AD2, isiKg: 4, lepas: true } }].filter(Boolean);
ok('39b-5 H2 satu buku adukan (10) terbuka di dua tempat, catatan lepas disamakan 4: timbang Kosong Satu 5 + lepas 4 dalam SATU simpan → buku jadi 9 (susut 1 sekali), bukan 8',
  denganCacheSementara(AD2dok, function () { var H = {}; H['wadahKarung|Kosong Satu'] = '5'; H[kKh(AD2, '')] = '4'; var A = {}; A['wadah|Kosong Satu'] = 'uji'; A[kKh(AD2, '')] = 'uji';
    var P = susunSimpanCocok('wadah', H, A, W5c, Y5); return !P.tolak && denganCacheSementara(P.dokumen, function () { return B2(buku(AD2)) === 9; }); }),
  J(denganCacheSementara(AD2dok, function () { var H = {}; H['wadahKarung|Kosong Satu'] = '5'; H[kKh(AD2, '')] = '4'; var P = susunSimpanCocok('wadah', H, { 'wadah|Kosong Satu': 'uji' }, W5c, Y5); return [P.tolak, dok(P, 'penyesuaianStok').map(function (d) { return d.selisihKg; })]; })));
var AD3dok = AD2dok.slice(0, 3).concat([{ koleksi: 'wadahLiteran', data: { id: 'wl-h3a', tanggal: HARI15, jam: '18:43', tipe: 'karungIsi', merk: AD2, isiKg: 0, wadah: 'Kosong Satu', dikembalikan: true } }]);
ok('39b-5 H3 kolam adukan di belakang Kosong Satu DIKEMBALIKAN (buku masih 10): tidak ada baris "di belakang Kosong Satu" (menyimpannya menghidupkan lagi karungnya); sisa bukunya di baris lepas; slot Kosong Satu tetap kosong',
  denganCacheSementara(AD3dok, function () { var ks = barangCocok('wadah').filter(function (b) { return b.karungNama === AD2; }); var w4 = baris5('wadah|Kosong Satu');
    return ks.length === 1 && ks[0].lokasi === '' && ks[0].karungSistem === 10 && (!w4 || w4.karungNama !== AD2) && karungUntukWadah('Kosong Satu').merk !== AD2; }),
  J(denganCacheSementara(AD3dok, function () { return barangCocok('wadah').filter(function (b) { return b.karungNama === AD2 || b.kunci === 'wadah|Kosong Satu'; }).map(function (b) { return [b.kunci, b.karungNama, b.karungSistem]; }); })));
ok('39b-5 H5 karung kedua (NG di belakang Angsa, buku 37,5) ditimbang 30: selisih −7,5 di atas batas % → WAJIB alasan (dulu lolos "susut takar wajar" dari jatah wadah per hari); selisih kecil −0,5 dalam batas → tanpa alasan, beralasan "Selisih timbang karung"',
  (function () { var k = kKh(kbAN, 'Angsa'); var H = {}; H[k] = '30'; var a = susunCocok('wadah', H, {}, Y5).baris.filter(function (b) { return b.kunci === k; })[0];
    var H2 = {}; H2[k] = '37'; var P = susunSimpanCocok('wadah', H2, {}, W5c, Y5); var ps = dok(P, 'penyesuaianStok');
    return !!a && a.besar && a.perluAlasan && !P.tolak && ps.length === 1 && ps[0].alasan === 'Selisih timbang karung (dalam batas)'; })(),
  J(susunCocok('wadah', (function () { var H = {}; H[kKh(kbAN, 'Angsa')] = '30'; return H; })(), {}, Y5).baris.filter(function (b) { return b.jenis === 'karung'; }).map(function (b) { return [b.kunci, b.besar, b.wajarKg]; })));
var AD9 = 'Adukan Sembilan 50 kg'; var AD9dok = [wbDokLahir([{ merk: AD9, bukuAdukan: 'Adukan Sembilan|50' }], W5c), wbDokPindah([{ merk: 'NG', kg: 50 }], AD9, W5c),
  { koleksi: 'wadahLiteran', data: { id: 'wl-h5a', tanggal: '2026-09-09', jam: '08:00', tipe: 'karung', merk: AD9, kg: 50, lepas: true } }].filter(Boolean);
ok('39b-5 H5 karung adukan lepas dibuka 12 hari lalu (buku 50) ditimbang 42: selisih −8 > batas 3 % (1,5 kg) → WAJIB alasan; dulu jatah wadah 1 kg × 12 hari = 12 kg meloloskannya sebagai "susut takar wajar"',
  denganCacheSementara(AD9dok, function () { var k = kKh(AD9, ''); var H = {}; H[k] = '42'; var b = susunCocok('wadah', H, {}, Y5).baris.filter(function (x) { return x.kunci === k; })[0]; return !!b && b.selisih === -8 && b.besar && b.perluAlasan && !b.wajar; }),
  J(denganCacheSementara(AD9dok, function () { var k = kKh(AD9, ''); var H = {}; H[k] = '42'; var b = susunCocok('wadah', H, {}, Y5).baris.filter(function (x) { return x.kunci === k; })[0]; return b ? [b.selisih, b.besar, b.wajarKg, b.lamaHari] : null; })));
ok('39b-5 H6 ketukan pertama kembalikan karung berbuku menyebut BUKU yang dipindah (37,5), catatannya (30) disebut — dulu cuma "sisanya 30 kg"',
  denganCacheSementara(SKN.dokumen, function () { var R = susunKembalikanKarung(kbAN, 'Angsa', W5c, false); return !!R.tolak && R.perluYakin && /buku karung belakang 37,5 kg dipindah balik ke buku NG \(catatan karungnya ±30 kg/.test(R.tolak); }),
  J(denganCacheSementara(SKN.dokumen, function () { return susunKembalikanKarung(kbAN, 'Angsa', W5c, false).tolak; })));

// ---- 12c++ · 39b no. 5 tinjauan S5–S8
var AD55 = 'Adukan Lima 50 kg'; var AD55dok = [wbDokLahir([{ merk: AD55, bukuAdukan: 'Adukan Lima|50' }], W5c), wbDokPindah([{ merk: 'NG', kg: 50 }], AD55, W5c),
  { koleksi: 'wadahLiteran', data: { id: 'wl-s5a', tanggal: '2026-09-15', jam: '08:00', tipe: 'karung', merk: AD55, kg: 50, wadah: 'Angsa' } }].filter(Boolean);
ok('39b-5 S5 kemasan adukan yang lebih dulu dibuka di belakang Angsa (bukan terdepan) disamakan 30: bertanda diamSlot, karung terdepan tetap Angsa·Angsa',
  denganCacheSementara(AD55dok, function () { var r = susunSamakanKarung(AD55, '30', W5c, 'Angsa'); return slotA() === kbAA && r.dokumen[0].data.diamSlot === true && denganCacheSementara(r.dokumen, function () { return slotA() === kbAA; }); }),
  J(denganCacheSementara(AD55dok, function () { return [slotA(), susunSamakanKarung(AD55, '30', W5c, 'Angsa').dokumen[0].data]; })));
ok('39b-5 S6 cocokkan ISI wadah Campur Dua saja (karung adukan di belakangnya tidak ditimbang): kartu Gudang adukan TIDAK jadi "0 hari" walau penyesuaian isinya kebagian adukan',
  denganCacheSementara(AD5dok, function () { var P = susunSimpanCocok('wadah', { 'wadah|Campur Dua': '5' }, { 'wadah|Campur Dua': 'uji' }, W5c, Y5); var kena = dok(P, 'penyesuaianStok').some(function (d) { return d.merk === AD5; });
    return !P.tolak && kena && denganCacheSementara(P.dokumen, function () { var g = rowG(AD5); return !!g && g.n !== '0 hari'; }); }),
  J(denganCacheSementara(AD5dok, function () { var P = susunSimpanCocok('wadah', { 'wadah|Campur Dua': '5' }, { 'wadah|Campur Dua': 'uji' }, W5c, Y5); return [P.tolak, dok(P, 'penyesuaianStok').map(function (d) { return d.merk + ' ' + d.selisihKg; }), denganCacheSementara(P.dokumen || [], function () { return rowG(AD5); })]; })));
ok('39b-5 S7 karung berbuku MINUS (Kumala −3): hitungan −3 ditolak "tidak boleh minus", tidak ada catatan karung minus',
  denganCacheSementara(MIN5.slice(0, 1), function () { var k = kKh(kbAK, 'Angsa'); var b = baris5(k); var H = {}; H[k] = '-3'; var P = susunSimpanCocok('wadah', H, {}, W5c, Y5);
    return !!b && b.karungSistem === -3 && !!P.tolak && /tidak boleh minus/.test(P.tolak) && !P.dokumen; }),
  J(denganCacheSementara(MIN5.slice(0, 1), function () { var H = {}; H[kKh(kbAK, 'Angsa')] = '-3'; return [baris5(kKh(kbAK, 'Angsa')), susunSimpanCocok('wadah', H, {}, W5c, Y5).tolak]; })));
var S8dok = [{ koleksi: 'wadahLiteran', data: { id: 'wl-s8a', tanggal: HARI15, jam: '07:00', wadah: 'Kosong Satu', tipe: 'isi', isiKg: 0 } },
  { koleksi: 'wadahLiteran', data: { id: 'wl-s8b', tanggal: HARI15, jam: '07:10', tipe: 'karung', merk: 'NG', kg: 50, wadah: 'Kosong Satu' } },
  { koleksi: 'wadahLiteran', data: { id: 'wl-s8c', tanggal: HARI15, jam: '07:20', tipe: 'karung', merk: 'Kumala', kg: 50, wadah: 'Kosong Satu' } }];
ok('39b-5 S8 aktivasi wadah dengan dua karung lama di belakangnya (NG lalu Kumala = terdepan): sesudah aktif karung terdepan tetap Kumala (dulu urut abjad → NG)',
  denganCacheSementara(S8dok, function () { var dp = karungUntukWadah('Kosong Satu').merk; var A = wbSusunAktifkan('Kosong Satu', W5c, { tandai: true }); return dp === 'Kumala' && !A.tolak && denganCacheSementara(A.dokumen, function () { return karungUntukWadah('Kosong Satu').merk === KB('Kosong Satu', 'Kumala'); }); }),
  J(denganCacheSementara(S8dok, function () { var A = wbSusunAktifkan('Kosong Satu', W5c, { tandai: true }); return [A.tolak, denganCacheSementara(A.dokumen || [], function () { return karungUntukWadah('Kosong Satu').merk; })]; })));
// ---- 12f · 39b no. 7: panel − / + takar dari karung berbuku sendiri yang BUKAN karung belakang (sisihan, kemasan adukan) tidak membuka "karung otomatis" tanpa buku
var W7c = Object.assign({}, W, { tanggal: hariIniIso(KINI), jam: '20:00' }); var KW7 = 'Karung wadah Angsa'; var AD7 = 'Adukan Tujuh 50 kg';
var SS7 = wbSusunSisih('Angsa', '10', W7c); var KOSONG7 = (SS7.dokumen || []).concat(denganCacheSementara(SS7.dokumen || [], function () { return susunSamakanKarung(KW7, '0', W7c, '').dokumen; }));
var AD7dok = [wbDokLahir([{ merk: AD7, bukuAdukan: 'Adukan Tujuh|50' }], W7c), wbDokPindah([{ merk: 'NG', kg: 50 }], AD7, W7c), { koleksi: 'wadahLiteran', data: { id: 'wl-ad7a', tanggal: HARI15, jam: '20:01', tipe: 'karung', merk: AD7, kg: 50, lepas: true } },
  { koleksi: 'wadahLiteran', data: { id: 'wl-ad7b', tanggal: HARI15, jam: '20:02', tipe: 'karungIsi', merk: AD7, isiKg: 0, lepas: true } }].filter(Boolean);
var otom7 = function (R) { return dok(R, 'wadahLiteran').filter(function (d) { return d.tipe === 'karung' && d.otomatis; }).length; };
ok('39b-7 karung sisihan / kemasan adukan yang catatannya sudah 0: takar dari situ DITOLAK dengan kalimat (tidak ada karung otomatis tanpa buku, buku tidak dibuat minus); karung yang masih berisi tetap bisa (seadanya)',
  !SS7.tolak && denganCacheSementara(KOSONG7, function () { var R = susunTakarWadah('Angsa', [{ merk: KW7, takar: 2, dari: '' }], W7c, s0()); return !!R.tolak && /karung sisihan wadah Angsa sudah kosong/i.test(R.tolak) && !R.dokumen; })
  && denganCacheSementara(AD7dok, function () { var R = susunTakarWadah('Angsa', [{ merk: AD7, takar: 2, dari: '' }], W7c, s0()); return !!R.tolak && /kemasan adukan/.test(R.tolak) && !R.dokumen; })
  && denganCacheSementara(SS7.dokumen || [], function () { var R = susunTakarWadah('Angsa', [{ merk: KW7, takar: 2, dari: '' }], W7c, s0()); return !R.tolak && otom7(R) === 0; }),
  J([denganCacheSementara(KOSONG7, function () { var R = susunTakarWadah('Angsa', [{ merk: KW7, takar: 2, dari: '' }], W7c, s0()); return [R.tolak, otom7(R)]; }), denganCacheSementara(AD7dok, function () { var R = susunTakarWadah('Angsa', [{ merk: AD7, takar: 2, dari: '' }], W7c, s0()); return [R.tolak, otom7(R)]; })]));

// ---- 12g · 39b no. 26: slot wadah KOSONG ("?" di Stok) tidak ikut deretan panel − / + sebagai karung ±0 kg bernama wadahnya
ok('39b-26 wadah "Kosong Satu" tanpa karung: slotnya kosong di Stok; deretan mentah memuat entrinya (no W4, tidak tercatat, bernama wadahnya) dan saringan panel membuangnya — sisa deretan = slot berisi + karung lepas',
  (function () { var sl = slotKarungWadah().filter(function (x) { return x.W === 'Kosong Satu'; })[0]; var dr = deretanKarung(); var mentah = dr.filter(function (k) { return k.no && !k.dicatat; });
    var saring = dr.filter(function (k) { return !k.no || k.dicatat; }); var isi = slotKarungWadah().filter(function (x) { return !x.kosong; }).length;
    return !!sl && sl.kosong && mentah.some(function (k) { return k.merk === 'Kosong Satu'; }) && !saring.some(function (k) { return k.merk === 'Kosong Satu' && k.no; }) && saring.filter(function (k) { return k.no; }).length === isi; })(),
  J(deretanKarung().map(function (k) { return [k.no, k.merk, k.dicatat]; })));

// ---- 12h · 39b no. 14 (J4): literan wadah BELUM aktif campuran yang ditandai tembus — kekurangan jatuh ke merek asal yang bukunya memang kurang, bukan disalin ke tiap merek
var __j4; var J4dok = [{ koleksi: 'wadahLiteran', data: { id: 'wl-j4a', tanggal: HARI15, jam: '21:00', wadah: 'Campur Dua', tipe: 'isi', isiKg: 10, komposisi: { NG: 6, Kumala: 4 } } },
  cocok('Kumala', '2026-09-21', { kgSistem: buku('Kumala'), kgFisik: 1, selisihKg: B2(1 - buku('Kumala')), bagian: 'tumpukan' })];
ok('39b-14 J4 literan 8 kg dari Campur Dua (NG 6 : Kumala 4), buku Kumala tinggal 1 kg, ditandai kurang 2,2 kg: baris NG TANPA tanda, baris Kumala kurang 2,2 kg (dulu dua-duanya 2,2 → pita menagih NG yang tidak kurang)',
  denganCacheSementara(J4dok, function () { var out = pecahItemsWadah([{ jenis: 'literan', dariWadah: 'Campur Dua', merkSumber: 'NG', namaProduk: 'Campur Dua', totalKg: 8, jumlahLiter: 10, hargaTotal: 125000, perluCocokkan: true, selisihKg: 2.2 }], null);
    var ng = out.filter(function (r) { return r.merkSumber === 'NG'; })[0], ku = out.filter(function (r) { return r.merkSumber === 'Kumala'; })[0];
    return out.length === 2 && !!ng && !!ku && !ng.perluCocokkan && !('selisihKg' in ng) && ku.perluCocokkan === true && ku.selisihKg === 2.2; }),
  J(denganCacheSementara(J4dok, function () { return pecahItemsWadah([{ jenis: 'literan', dariWadah: 'Campur Dua', merkSumber: 'NG', namaProduk: 'Campur Dua', totalKg: 8, jumlahLiter: 10, hargaTotal: 125000, perluCocokkan: true, selisihKg: 2.2 }], null).map(function (r) { return [r.merkSumber, r.totalKg, r.perluCocokkan, r.selisihKg]; }); })));

ok('39b-14 J4 lewat JALUR NYATA (tinjauan T1 T2 T6): 10 L Campur Dua (NG 6 : Kumala 4) di keranjang, lalu buku Kumala tinggal 1 kg → "jual dulu, tandai": pita menyebut KUMALA kurang (bagian Kumala − buku Kumala), bukan NG; nota: baris Kumala bertanda sebesar itu, NG tanpa tanda; riwayat gabungan tetap bertanda',
  (function () { var r = denganCacheSementara(J4dok.slice(0, 1), function () { var c = chipL('Campur Dua'); if (!c) return { gagal: 'chip tidak ada' }; var s = masuk(s0(), c, 10); if (!s.keranjang || !s.keranjang.length) return { gagal: s.tolak }; s = Object.assign({}, s, uangPas(s));
      return denganCacheSementara(J4dok.slice(1), function () { var ku = (s.keranjang[0].trx.pecahan || []).filter(function (x) { return x.merk === 'Kumala'; })[0]; var harap = ku ? B2(ku.kg - buku('Kumala')) : -1;
        var R1 = simpanNota(Object.assign({}, s, { tembusBoleh: true }), W5c); var R2 = simpanNota(Object.assign({}, s, { tembusBoleh: true, tembusYakin: true, tembusTanya: R1.perluTembus }), W5c); var pj = dok(R2, 'penjualan');
        var rk = pj.filter(function (d) { return d.merkSumber === 'Kumala'; })[0], rn = pj.filter(function (d) { return d.merkSumber === 'NG'; })[0]; var gab = gabungTakaran(pj.map(function (d) { return Object.assign({ takaranId: 'T' }, d); }));
        return { harap: harap, pita: R1.perluTembus, tolak: R1.tolak, baris: pj.map(function (d) { return [d.merkSumber, d.totalKg, d.perluCocokkan, d.selisihKg]; }),
          ok: harap > 0 && !!R1.tolak && !!R1.perluTembus && R1.perluTembus.length === 1 && R1.perluTembus[0].nama === 'Kumala' && B2(R1.perluTembus[0].selisihKg) === harap && /Buku Kumala kurang/.test(R1.tolak)
            && !R2.tolak && !!rk && rk.perluCocokkan === true && B2(rk.selisihKg) === harap && !!rn && !rn.perluCocokkan && gab.length === 1 && gab[0].perluCocokkan === true && B2(gab[0].selisihKg) === harap }; }); });
    __j4 = r; return !!r.ok; })(),
  J(typeof __j4 !== 'undefined' ? __j4 : null));

// ---- 12t · keputusan owner 1 Okt: buku karung belakang yang TERTINGGAL sesudah dikembalikan dengan kode lama — pindah balik / timbang dulu
var KEMB = [{ koleksi: 'wadahLiteran', data: { id: 'wl-kt1', tanggal: HARI15, jam: '21:30', tipe: 'karungIsi', merk: kbAN, isiKg: 0, wadah: 'Angsa', dikembalikan: true, sisaSebelumKg: 37.5 } }];
ok('39b-5 tertinggal: karung NG di belakang Angsa dikembalikan TANPA pindah buku (kode lama) → daftar tertutup {NG 37,5}; pindah balik = satu pindah buku 37,5 → NG (modal ikut): buku karung 0, buku NG +37,5, nilai stok & laba tetap; sesudahnya daftar kosong',
  denganCacheSementara(KEMB, function () { var T = wbKarungTertinggal(); var t = T.tertutup.filter(function (x) { return x.kunci === kbAN; })[0]; var bNG = buku('NG'), v = nilai(), lb = hitungLabaBersihRentang('2026-09-01', '2026-09-30').labaBersih;
    var P = wbSusunPindahTertinggal(W5c); var pk = dok(P, 'produksiKemasan').filter(function (d) { return d.betulkanTertinggal; });
    return !!t && t.bukuKg === 37.5 && !P.tolak && pk.length === T.tertutup.length && denganCacheSementara(P.dokumen, function () { return B2(buku(kbAN)) === 0 && B2(buku('NG') - bNG) === 37.5 && Math.abs(nilai() - v) <= 1
      && hitungLabaBersihRentang('2026-09-01', '2026-09-30').labaBersih === lb && !wbKarungTertinggal().tertutup.some(function (x) { return x.kunci === kbAN; })
      && susunKapur(new Date(HARI15 + 'T20:00:00+07:00')).baris.some(function (x) { return /^Betulkan buku karung tertinggal/.test(x.isi) && /→ NG/.test(x.isi); }); }); }),   // Papan Kapur: pembetulan, bukan "takar wadah"
  J(denganCacheSementara(KEMB, function () { return wbKarungTertinggal(); })));
// tinjauan L2: hanya SISA PENGEMBALIAN LAMA (dokumen) yang masuk kartu — pengembalian sesudah tambalan, atau yang bukunya ikut dipindah di kiriman yang sama, bukan
var KEMB_BARU = [{ koleksi: 'wadahLiteran', data: Object.assign({}, KEMB[0].data, { id: 'wl-kt1b', tanggal: '2026-10-01' }) }];
var KEMB_IKUT = KEMB.concat([{ koleksi: 'produksiKemasan', data: { id: 'pk-kt1', tanggal: HARI15, jam: '21:30', merkSumber: kbAN, namaProduk: 'NG', merkTujuan: 'NG', ukuranKemasan: 30, jumlahUnit: 1, sumberList: [{ merk: kbAN, kg: 30 }], kgDipakai: 30,
  hppSumberPerKgDipakai: 12000, hppPerUnit: 360000, biayaKemasan: 0, upahRepacking: 0, kantongJenis: null, kantongJumlah: 0, sumberKemasanList: [], kgKemasanDipakai: 0, batchProduksi: 'pk-kt1', barisKe: 1, jumlahBaris: 1, jadiKarungUtuh: true, dariTakar: true, kembaliTumpukan: 'Angsa' } }]);
ok('39b-5 tertinggal hanya sisa pengembalian LAMA: dikembalikan sesudah tambalan (1 Okt) tanpa pindah → tidak masuk kartu; dikembalikan lama 37,5 dengan pindah 30 di kiriman yang sama → sisa lama 7,5 (bukan 37,5); samakan sisa biasa (buku 45, catatan 40) → bukan "berdiri"',
  denganCacheSementara(KEMB_BARU, function () { return !wbKarungTertinggal().tertutup.some(function (x) { return x.kunci === kbAN; }); })
  && denganCacheSementara(KEMB_IKUT, function () { var t = wbKarungTertinggal().tertutup.filter(function (x) { return x.kunci === kbAN; })[0]; return !!t && B2(t.lamaKg) === 7.5 && B2(t.bukuKg) === 7.5; })
  && denganCacheSementara(SA5.dokumen, function () { return !wbKarungTertinggal().berdiri.some(function (x) { return x.kunci === kbAA; }); }),
  J([denganCacheSementara(KEMB_BARU, function () { return wbKarungTertinggal(); }), denganCacheSementara(KEMB_IKUT, function () { return wbKarungTertinggal(); }), denganCacheSementara(SA5.dokumen, function () { return wbKarungTertinggal().berdiri; })]));
// berdiri: pengembalian lama 5 kg (tanpa pindah) dari karung Angsa yang lalu dibuka lagi di tempat yang sama; buku 45, catatan disamakan 40
var LAMA5 = [{ koleksi: 'wadahLiteran', data: { id: 'wl-kt2', tanggal: '2026-09-01', jam: '08:00', tipe: 'karungIsi', merk: kbAA, isiKg: 0, wadah: 'Angsa', dikembalikan: true, sisaSebelumKg: 5 } }].concat(SA5.dokumen);
ok('39b-5 tertinggal (berdiri, keputusan owner 1 Okt "pindah balik semua"): buku 45, catatan 40, sisa pengembalian lama 5 → satu pindah balik 5 ke Angsa (modal ikut): buku karung = catatan 40, laba tetap, daftar kosong; catatan disamakan 42 → yang dipindah paling banyak buku − catatan (3), buku tidak pernah di bawah catatan',
  denganCacheSementara(LAMA5, function () { var T = wbKarungTertinggal(); var b = T.berdiri.filter(function (x) { return x.kunci === kbAA; })[0]; var bA = buku('Angsa'), lb = laba();
    var P = wbSusunPindahTertinggal(W5c); var pk = dok(P, 'produksiKemasan').filter(function (d) { return d.sumberList[0].merk === kbAA; });
    return !!b && b.lamaKg === 5 && b.pindahKg === 5 && b.catatanKg === 40 && !P.tolak && pk.length === 1 && pk[0].kgDipakai === 5 && pk[0].betulkanTertinggal === true && !dok(P, 'penyesuaianStok').length
      && denganCacheSementara(P.dokumen, function () { return B2(buku(kbAA)) === 40 && B2(buku('Angsa') - bA) === 5 && wbKarungBelakang('Angsa', 'Angsa').kolamKg === 40 && slotA() === kbAA && laba() === lb && !wbKarungTertinggal().semua.some(function (x) { return x.kunci === kbAA; }); }); })
  && denganCacheSementara(LAMA5.concat(susunSamakanKarung(kbAA, '42', W5c, 'Angsa').dokumen), function () { var b = wbKarungTertinggal().berdiri.filter(function (x) { return x.kunci === kbAA; })[0]; return !!b && b.pindahKg === 3; }),
  J(denganCacheSementara(LAMA5, function () { return [wbKarungTertinggal().berdiri, wbSusunPindahTertinggal(W5c).patch]; })));
var TK3 = wbDokPindah([{ merk: kbAN, kg: 3 }], wbKunci('Angsa'), W5c, {});
// (3) keadaan pemeriksa d2f3a29 T3: karung Angsa dikembalikan dengan KODE BARU (bukunya 45 ikut pindah), karung baru dibuka, sisanya disamakan 40
var W1o = Object.assign({}, W5c, { tanggal: '2026-10-01', jam: '09:00' }), W1o2 = Object.assign({}, W5c, { tanggal: '2026-10-01', jam: '09:30' });
var TUTUP_BARU = [{ koleksi: 'wadahLiteran', data: { id: 'wl-kt3', tanggal: '2026-10-01', jam: '09:00', tipe: 'karungIsi', merk: kbAA, isiKg: 0, wadah: 'Angsa', dikembalikan: true, sisaSebelumKg: 40 } }];
TUTUP_BARU = denganCacheSementara(LAMA5, function () { return TUTUP_BARU.concat([wbDokPindah([{ merk: kbAA, kg: 45 }], 'Angsa', W1o, { kembaliTumpukan: 'Angsa' })]); });
TUTUP_BARU = TUTUP_BARU.concat(denganCacheSementara(LAMA5.concat(TUTUP_BARU), function () { return (wbDokBukaKB('Angsa', 'Angsa', 1, W1o2) || {}).dokumen || []; }));
TUTUP_BARU = TUTUP_BARU.concat(denganCacheSementara(LAMA5.concat(TUTUP_BARU), function () { return susunSamakanKarung(kbAA, '40', Object.assign({}, W1o2, { jam: '10:00' }), 'Angsa').dokumen || []; }));
ok('39b-5 tertinggal sebelum tombol ditekan: (1) buku karung tertutup berkurang 3 kg (diambil isi ulang) → tetap di kartu, seluruh sisa 34,5 dipindah; (2) catatan karung berdiri naik 0,1 → sisa lama tetap di kartu (4,9); (3) karung ditutup lagi dengan kode baru (dikembalikan 1 Okt) → sisa lama habis, tidak dipindah dua kali',
  denganCacheSementara(KEMB.concat([TK3]), function () { var t = wbKarungTertinggal().tertutup.filter(function (x) { return x.kunci === kbAN; })[0]; return !!t && B2(t.pindahKg) === 34.5; })
  && denganCacheSementara(LAMA5.concat(susunSamakanKarung(kbAA, '40,1', W5c, 'Angsa').dokumen), function () { var b = wbKarungTertinggal().berdiri.filter(function (x) { return x.kunci === kbAA; })[0]; return !!b && B2(b.pindahKg) === 4.9; })
  && denganCacheSementara(LAMA5.concat(TUTUP_BARU), function () { return B2(buku(kbAA)) === 50 && wbKarungBelakang('Angsa', 'Angsa').kolamKg === 40 && !wbKarungTertinggal().semua.some(function (x) { return x.kunci === kbAA; }); }),
  J([denganCacheSementara(KEMB.concat([TK3]), function () { return wbKarungTertinggal().tertutup; }), denganCacheSementara(LAMA5.concat(susunSamakanKarung(kbAA, '40,1', W5c, 'Angsa').dokumen), function () { return wbKarungTertinggal().berdiri; })]));
ok('39b-5 tertinggal di Cocokkan & kalimat Jual: karung tertutup yang masih memuat sisa lama TIDAK dapat baris Cocokkan (diisi 0 = susut); timbangan karung "berdiri" di Cocokkan DITOLAK: pindah balik dulu; kalimat selisih wadah: tertutup → "pindah balik", berdiri → kartu, bukan "timbang" karung yang sudah dikembalikan',
  denganCacheSementara(KEMB, function () { var sw = wbSelisihWadah('Angsa', s0()); var t = (sw.baris || []).filter(function (x) { return x.merk === 'NG'; })[0];
    return !barangCocok('wadah').some(function (b) { return b.karungNama === kbAN; }) && !!t && /sudah dikembalikan/.test(t.teks) && /pindah balik/.test(t.teks) && !/timbang/.test(t.teks); })
  && denganCacheSementara(LAMA5, function () { var H = {}; H['wadahKarung|Angsa'] = '40'; var P = susunSimpanCocok('wadah', H, {}, W5c, Y5); var sw = wbSelisihWadah('Angsa', s0()); var t = (sw.baris || []).filter(function (x) { return x.merk === 'Angsa'; })[0];
    return !!P.tolak && /Buku karung yang tertinggal/.test(P.tolak) && /sisa pengembalian lama 5 kg/.test(P.tolak) && /pindah balik dulu/.test(P.tolak) && !!t && /Buku karung yang tertinggal/.test(t.teks); }),
  J([denganCacheSementara(KEMB, function () { return [wbSelisihWadah('Angsa', s0()), barangCocok('wadah').filter(function (b) { return b.karungNama === kbAN; })]; }),
     denganCacheSementara(LAMA5, function () { var H = {}; H['wadahKarung|Angsa'] = '40'; return [susunSimpanCocok('wadah', H, {}, W5c, Y5).tolak, wbSelisihWadah('Angsa', s0()).teks]; })]));

// ---- 13 · penjaga perangkat = rules v5 (10)
var KRY = keadaanAkun('kry.contoh@tokoberasmiqbal.web.app', 'uid-kry', { uid: 'uid-kry', nama: 'Karyawan Contoh', peran: 'karyawan', aktif: true }); var OWN = keadaanAkun('owner@tokoberasmiqbal.web.app', 'uid-owner', null);
var HAK = { jualTunai: 'sendiri', jualBon: 'owner', nego: 'tidak', terimaBon: 'sendiri', hitungLaci: 'tidak', uangKeluar: 'tidak', adukan: 'sendiri', kedatangan: 'tidak', hargaBeli: 'tidak', koreksi: 'tidak', hapus: 'tidak', pelangganBaru: 'sendiri', atur: 'tidak', isiUlang: 'sendiri' };
var kirim = function (R, akun) { return periksaKiriman(akun || KRY, (R.dokumen || []).map(function (d) { return { koleksi: d.koleksi, data: d.data, ada: false }; }), [], HAK, KINI); };
ok('penjaga perangkat: karyawan boleh mengirim isi ulang tiga ketukan utuh (lahir 0 kg + pindah + karung + takar + pindah = accessCall 6), cek dikosongkan (lahir + pindah + karung sisihan + cek = 5), samakan karung (karungIsi = 2), cek sesuai (2), buka karung (3); owner 0',
  kirim(U2).accessCall === 6 && kirim(C4).accessCall === 5 && kirim(SK1).accessCall === 2 && kirim(C1).accessCall === 2 && kirim(BK1).accessCall === 3 && kirim(U2, OWN).accessCall === 0, J([kirim(U2), kirim(C4), kirim(SK1), kirim(C1), kirim(BK1)]));
var dokW = function (d) { return { dokumen: [{ koleksi: 'wadahLiteran', data: d }] }; }; var dokB = function (d) { return { dokumen: [{ koleksi: 'batchMasuk', data: d }] }; }; var lahirOk = dok(U2, 'batchMasuk')[0] || { merkList: [{}] };
ok('karyawan DITOLAK: aturan wadah (tipe atur) & titik samakan isi (tipe isi) → "tidak boleh ubah setelan"; aktivasi wadah (memuat isi) → ditolak; batch lahir berisi kg / harga / bongkar / pemasok lain / kedatangan sungguhan → "tidak boleh hitung truk"; batch lahir utuh boleh',
  /tidak boleh ubah setelan/.test(kirim(dokW({ id: 1, tanggal: '2026-09-21', tipe: 'atur', daftar: ['Angsa'] })).tolak || '') && /tidak boleh ubah setelan/.test(kirim(dokW({ id: 2, tanggal: '2026-09-21', tipe: 'isi', wadah: 'Angsa', isiKg: 50 })).tolak || '') && /tidak boleh ubah setelan/.test(kirim(A1).tolak || '')
  && /tidak boleh hitung truk/.test(kirim(dokB(Object.assign({}, lahirOk, { merkList: [Object.assign({}, lahirOk.merkList[0], { totalKg: 50 })] }))).tolak || '') && /tidak boleh hitung truk/.test(kirim(dokB(Object.assign({}, lahirOk, { biayaBongkar: 1000 }))).tolak || '')
  && /tidak boleh hitung truk/.test(kirim(dokB(Object.assign({}, lahirOk, { merkList: [Object.assign({}, lahirOk.merkList[0], { subtotalHarga: 1 })] }))).tolak || '') && /tidak boleh hitung truk/.test(kirim(dokB(Object.assign({}, lahirOk, { pemasok: 'PEMASOK CONTOH' }))).tolak || '') && /tidak boleh hitung truk/.test(kirim(dokB(Object.assign({}, lahirOk, { lahirBuku: false }))).tolak || '')
  && /tidak boleh hitung truk/.test(kirim(dokB(KOTAK.batchMasuk[0])).tolak || '') && kirim(dokB(lahirOk)).accessCall === 2, J([kirim(dokW({ id: 1, tanggal: '2026-09-21', tipe: 'atur' })), kirim(A1), kirim(dokB(Object.assign({}, lahirOk, { biayaBongkar: 1000 })))]));

// ---- 14 · identitas tiap wadah aktif (dari dokumen) — pola asap (i)
var idW = ['IR64 Apex', 'Angsa', 'Tawon Super'].map(identitasWadah);
ok('identitas tiap wadah aktif: isi titik samakan + Σ takar − Σ literan − Σ pindah keluar (sisihan) ± penyesuaian = buku wadah = tinggi wadah; Σ komposisi turunan = buku (IR64 Apex 60 · Angsa 55 · Tawon Super 55)', idW.every(function (x) { return x.ok; }) && J(idW.map(function (x) { return x.buku; })) === J([60, 55, 55]), J(idW));

// ---- 15 · putaran 39c (owner 30 Sep): deretan = SATU SLOT PER WADAH, karung habis dihapus, dikembalikan → slot "?", karung berbuku kembali ke bukunya
var SL0 = slotKarungWadah();
ok('39c slot: tepat satu slot per wadah (5) urut W1..W5; tiap slot kosong ("?") atau menyebut merek asalnya; karung lepas/yatim tidak di slot (karungLepasDeretan tanpa no)',
  SL0.length === 5 && J(SL0.map(function (x) { return x.no; })) === J(['W1', 'W2', 'W3', 'W4', 'W5']) && SL0.every(function (x) { return x.W && (x.kosong ? !x.karung.diketahui && x.label === 'belum ada karung' : !!x.merkAsal); }) && karungLepasDeretan().every(function (k) { return !k.no; }), J(SL0.map(function (x) { return [x.no, x.kosong, x.merkAsal, x.habis, x.alasan]; })));
var tNG0 = tump('NG'); var bNG0 = buku('NG'); var BKn = susunBukaKarung('NG', W, 'Angsa'); terapkanKeCache(BKn.dokumen || []); var BKk = susunBukaKarung('Kumala', W, 'Angsa'); terapkanKeCache(BKk.dokumen || []);
var slAn = function () { return slotKarungWadah().find(function (x) { return x.W === 'Angsa'; }); };
ok('39c slot W2 Angsa: dua karung berbuku dibuka berturut (NG lalu Kumala) → slotnya = yang TERBARU (Kumala, buku sendiri, tidak habis); karungUntukWadah per merek', !BKn.tolak && !BKk.tolak && slAn().merkAsal === 'Kumala' && slAn().bukuSendiri && !slAn().habis && !slAn().kosong && karungUntukWadah('Angsa').merk === KB('Angsa', 'Kumala'), J(slAn()));
var kNG = karungBelakang(KB('Angsa', 'NG'), 'Angsa'); var sisaNG = B2(kNG.sisaMentahKg); var bNG1 = buku('NG'); var tNG1 = tump('NG');
var RK = susunKembalikanKarung(KB('Angsa', 'NG'), 'Angsa', W, true); terapkanKeCache(RK.dokumen || []);
ok('39c kembalikan karung BERBUKU yang lebih lama (kolam NG di belakang Angsa: sisa lama 37,5 + karung baru 50 = 87,5): bukan menghapus catatan — karungIsi 0 dikembalikan + pindah buku KB → NG sebesar seluruh sisa kolam; buku NG & tumpukan NG naik persis sebesar itu, buku karung belakang NG 0; slot W2 TETAP Kumala (per merek, bukan jatuh ke karung lama)',
  !RK.tolak && sisaNG === 87.5 && dok(RK, 'wadahLiteran').length === 1 && dok(RK, 'wadahLiteran')[0].dikembalikan === true && dok(RK, 'produksiKemasan').length === 1 && dok(RK, 'produksiKemasan')[0].namaProduk === 'NG' && dok(RK, 'produksiKemasan')[0].ukuranKemasan === sisaNG && dok(RK, 'produksiKemasan')[0].kembaliTumpukan === 'Angsa'
  && B2(buku('NG')) === B2(bNG1 + sisaNG) && B2(buku(KB('Angsa', 'NG'))) === 0 && B2(tump('NG')) === B2(tNG1 + sisaNG) && slAn().merkAsal === 'Kumala', J([RK.tolak, sisaNG, buku('NG'), bNG1, buku(KB('Angsa', 'NG')), tump('NG'), tNG1, slAn()]));
var SK0 = susunSamakanKarung(KB('Angsa', 'Kumala'), '0', W, 'Angsa'); terapkanKeCache(SK0.dokumen || []);
var bK = B2(buku(KB('Angsa', 'Kumala')));
ok('39c karung habis di kolam (sisa disamakan 0) tapi bukunya masih 75 (25 sisa lama + 50) → slot menyebut HABIS; hapus ketukan pertama DITANYA (perluYakin) menyebut susut 75 kg; tidak ada dokumen', bK === 75 && slAn().habis && /habis/.test(slAn().label) && (function () { var H = susunHapusKarungHabis(KB('Angsa', 'Kumala'), 'Angsa', W, false); return !!H.tolak && H.perluYakin === true && /susut 75 kg/.test(H.tolak) && !H.dokumen; })(), J([bK, slAn(), susunHapusKarungHabis(KB('Angsa', 'Kumala'), 'Angsa', W, false)]));
var hppK = hpp(KB('Angsa', 'Kumala')); var v0h = nilai(); var lb0h = laba();
var H1 = susunHapusKarungHabis(KB('Angsa', 'Kumala'), 'Angsa', W, true); terapkanKeCache(H1.dokumen || []);
ok('39c hapus ketukan kedua: karungIsi 0 bertanda selesai + penyesuaianStok kunci buku (kgSistem 75 → kgFisik 0, selisih −75, bagian karung, alasan "karung habis"); buku karung belakang jadi 0, nilai stok turun 75 × modal, laba turun (susut, tidak diam); slot W2 tidak lagi Kumala (jatuh ke kolam lain yang masih hidup di belakang Angsa, atau kosong); Papan Kapur menyebutnya',
  !H1.tolak && dok(H1, 'wadahLiteran').length === 1 && dok(H1, 'wadahLiteran')[0].selesai === true && dok(H1, 'wadahLiteran')[0].isiKg === 0 && dok(H1, 'penyesuaianStok').length === 1 && dok(H1, 'penyesuaianStok')[0].kgSistem === 75 && dok(H1, 'penyesuaianStok')[0].kgFisik === 0 && dok(H1, 'penyesuaianStok')[0].selisihKg === -75 && dok(H1, 'penyesuaianStok')[0].bagian === 'karung' && /karung habis/.test(dok(H1, 'penyesuaianStok')[0].alasan)
  && B2(buku(KB('Angsa', 'Kumala'))) === 0 && Math.abs((v0h - nilai()) - 75 * hppK) < 1.5 && laba() < lb0h && slAn().merkAsal !== 'Kumala' && karungUntukWadah('Angsa').merk !== KB('Angsa', 'Kumala') && susunKapur(KINI).baris.some(function (x) { return /Karung Kumala di belakang wadah Angsa habis — dihapus dari deretan/.test(x.isi); }), J([H1.tolak, H1.dokumen, buku(KB('Angsa', 'Kumala')), v0h, nilai(), hppK, slAn()]));
// kolam lain yang masih hidup di belakang Angsa (karung Angsa dari aktivasi) dikembalikan → slot W2 KOSONG "?" beralasan dikembalikan
var sisaLain = []; for (var g39 = 0; g39 < 8 && !slAn().kosong; g39++) { var sl39 = slAn(); sisaLain.push(sl39.merkAsal); var RL = susunKembalikanKarung(sl39.merk, 'Angsa', W, true); if (RL.tolak) break; terapkanKeCache(RL.dokumen || []); }
ok('39c sesudah semua karung di belakang Angsa dihapus / dikembalikan: slot W2 KOSONG "?" (karungUntukWadah: merk = nama wadahnya, dariCatatan false, kosong true, alasan disebut, merek terakhir disebut); tumpukan Kumala tidak berubah oleh hapus (susut di buku karung belakang, bukan tumpukan)',
  (function () { var k = karungUntukWadah('Angsa'); var sl = slAn(); return k.merk === 'Angsa' && k.dariCatatan === false && k.kosong === true && /dikembalikan ke tumpukan gudang|habis, dihapus dari deretan/.test(k.alasanKosong) && !!k.terakhirMerk && sl.kosong && !sl.karung.diketahui && sl.label === 'belum ada karung'; })(), J([karungUntukWadah('Angsa'), slAn(), sisaLain]));
var BKn2 = susunBukaKarung('NG', W, 'Angsa'); terapkanKeCache(BKn2.dokumen || []);
ok('39c hapus karung yang masih berisi DITOLAK ("belum habis"); karung baru NG di belakang Angsa mengisi slot lagi (merek berganti: terakhir Kumala → NG)', /belum habis/.test(susunHapusKarungHabis(KB('Angsa', 'NG'), 'Angsa', W, true).tolak || '') && slAn().merkAsal === 'NG' && !slAn().kosong, J([susunHapusKarungHabis(KB('Angsa', 'NG'), 'Angsa', W, true), slAn()]));
var SKb = susunSamakanKarung('Beo', '0', W, 'Kosong Satu'); terapkanKeCache(SKb.dokumen || []); var slKs = function () { return slotKarungWadah().find(function (x) { return x.W === 'Kosong Satu'; }); };
var Hb = susunHapusKarungHabis('Beo', 'Kosong Satu', W, false); terapkanKeCache(Hb.dokumen || []);
ok('39c karung biasa (bukan berbuku) yang habis di belakang wadah belum aktif: slot W4 Beo habis → hapus tanpa ketukan kedua (tidak ada buku karung belakang), satu dokumen selesai → slot W4 kosong', !SKb.tolak && !Hb.tolak && (Hb.dokumen || []).length === 1 && Hb.dokumen[0].data.selesai === true && Hb.dokumen[0].data.wadah === 'Kosong Satu' && slKs().kosong && slKs().alasan === 'habis, dihapus dari deretan' && slKs().terakhirMerk === 'Beo', J([SKb.tolak, Hb, slKs()]));
ok('39c isi ulang tiga ketukan dengan merek yang tidak punya karung di belakang wadah (NG ke Tawon Super): hitung.dibuka = 1 (karung baru dari tumpukan) — bahan peringatan dua ketukan di layar (yakinBuka)', (function () { var r = U('Tawon Super', 'NG', { jenis: 'kg', kg: '1' }); return !r.tolak && r.hitung.dibuka === 1; })(), J([U('Tawon Super', 'NG', { jenis: 'kg', kg: '1' }).tolak, U('Tawon Super', 'NG', { jenis: 'kg', kg: '1' }).hitung]));

// ---- 16 · 39c (owner 30 Sep): karung di belakang DIHABISKAN dulu — sisa yang kurang dari yang diminta dituang SEADANYA, karung baru dari tumpukan ditanya sesudah bersih 0
var SKn = susunSamakanKarung('NG', '1', W, 'Tawon Super'); terapkanKeCache(SKn.dokumen || []);
var HT1 = hitungTakar('Tawon Super', [{ merk: 'NG', takar: 1 }], s0());
ok('39c − / + takar: karung NG tinggal 1 kg di belakang wadah aktif, minta 1 takar (1,8 kg) → dituang SEADANYA 1 kg (kurang 0,8 kg TIDAK ditambal dari karung baru, bukaKarung 0); karung lama bernama merek tetap dipakai walau tidak cukup satu takar', !SKn.tolak && HT1.sumber[0].merk === 'NG' && HT1.sumber[0].seadanya === true && HT1.sumber[0].kg === 1 && HT1.sumber[0].kgMinta === 1.8 && HT1.sumber[0].kurangKg === 0.8 && HT1.sumber[0].bukaKarung === 0 && HT1.kg === 1, J([SKn.tolak, HT1.sumber]));
var TK1 = susunTakarWadah('Tawon Super', [{ merk: 'NG', takar: 1 }], W, s0()); terapkanKeCache(TK1.dokumen || []);
var HT2 = hitungTakar('Tawon Super', [{ merk: 'NG', takar: 1 }], s0());
ok('39c − / + takar dicatat: dokumen takar kg 1 bertanda seadanya (kgMinta 1,8), kabar menyebut SEADANYA & bersih 0; sesudahnya karung NG itu 0 → takar berikutnya barulah minta karung baru dari tumpukan (bukaKarung 1, tanpa seadanya, kunci karung belakang)', !TK1.tolak && dok(TK1, 'wadahLiteran').filter(function (d) { return d.tipe === 'takar'; })[0].kg === 1 && dok(TK1, 'wadahLiteran').filter(function (d) { return d.tipe === 'takar'; })[0].sumber[0].seadanya === true && /SEADANYA/.test(TK1.patch.kabar) && /bersih 0/.test(TK1.patch.kabar)
  && karungBelakang('NG', 'Tawon Super').sisaKg === 0 && HT2.sumber[0].bukaKarung === 1 && !HT2.sumber[0].seadanya && HT2.sumber[0].kg === 1.8, J([TK1.tolak, TK1.patch && TK1.patch.kabar, HT2.sumber]));
// tiga ketukan: W4 Kosong Satu diberi titik samakan 0 kg → diaktifkan (buku wadah 0, tanpa karung) → karung NG dibuka di belakangnya (buku karung belakang 50) → minta 55 kg
terapkanKeCache([{ koleksi: 'wadahLiteran', data: { id: W.idUnik(), tanggal: W.tanggal, jam: W.jam, tipe: 'isi', wadah: 'Kosong Satu', isiKg: 0 } }]);
var AK16 = wbSusunAktifkan('Kosong Satu', W); terapkanKeCache(AK16.dokumen || []); var BK16 = susunBukaKarung('NG', W, 'Kosong Satu'); terapkanKeCache(BK16.dokumen || []);
var kb16 = wbKarungBelakang('Kosong Satu', 'NG').bukuKg; var U16 = U('Kosong Satu', 'NG', { jenis: 'kg', kg: '55' });
ok('39c tiga ketukan: karung belakang NG 50 kg di W4 (baru aktif, kosong), minta 55 kg → hitung.seadanya, kg = 50 (sisa buku), dibuka 0, takar bertanda seadanya + kgMinta 55, kabar SEADANYA; sesudahnya permintaan yang sama → karung baru dibuka (dibuka 1, tanpa seadanya)',
  !AK16.tolak && !BK16.tolak && kb16 === 50 && !U16.tolak && U16.hitung.seadanya === true && U16.hitung.kg === 50 && U16.hitung.kgMinta === 55 && U16.hitung.dibuka === 0 && dok(U16, 'wadahLiteran')[0].seadanya === true && dok(U16, 'wadahLiteran')[0].kgMinta === 55 && /SEADANYA 50 kg NG \(minta 55 kg; karung di belakang bersih 0/.test(U16.patch.kabar)
  && denganCacheSementara(U16.dokumen, function () { var r2 = U('Kosong Satu', 'NG', { jenis: 'kg', kg: '5' }); return !r2.tolak && r2.hitung.dibuka === 1 && !r2.hitung.seadanya && r2.hitung.kg === 5 && wbKarungBelakang('Kosong Satu', 'NG').bukuKg === 0; }), J([AK16.tolak, BK16.tolak, kb16, U16.tolak, U16.hitung, U16.patch && U16.patch.kabar]));
// SBW-5: wadah BERISI + karung di belakangnya tinggal < 1 karung → '1 karung' dituang SEADANYA; batas menggunung diperiksa dengan kg yang benar-benar dituang
// (wadah 20 kg + sisa karung 30 kg = 50 ≤ 60), bukan 1 karung penuh (20 + 50 = 70 → dulu DITOLAK "melebihi")
var U20 = U('Kosong Satu', 'NG', { jenis: 'kg', kg: '20' }); var S5 = U20.tolak ? null : denganCacheSementara(U20.dokumen, function () {
  return { kb: wbKarungBelakang('Kosong Satu', 'NG').bukuKg, isi: tinggiWadah('Kosong Satu', null).sisaNyataKg, r: U('Kosong Satu', 'NG', { jenis: 'karung' }), lewat: U('Kosong Satu', 'NG', { jenis: 'kg', kg: '45' }) }; });
ok('SBW-5 tiga ketukan: wadah berisi 20 kg + karung belakang NG tinggal 30 kg, takaran 1 karung → TIDAK ditolak; dituang SEADANYA 30 kg (dibuka 0), isi jadi 50 kg ≤ puncak 60; takar bertanda seadanya + kgMinta 50',
  !!S5 && S5.kb === 30 && S5.isi === 20 && !S5.r.tolak && S5.r.hitung.seadanya === true && S5.r.hitung.kg === 30 && S5.r.hitung.kgMinta === 50 && S5.r.hitung.isiBaru === 50 && S5.r.hitung.dibuka === 0 && dok(S5.r, 'wadahLiteran')[0].seadanya === true && dok(S5.r, 'wadahLiteran')[0].kgMinta === 50 && /SEADANYA 30 kg NG/.test(S5.r.patch.kabar),
  J([U20.tolak, S5 && [S5.kb, S5.isi, S5.r.tolak, S5.r.hitung]]));
ok('SBW-5 tiga ketukan: takaran kg 45 (20 + 45 = 65 > 60, dulu DITOLAK) dengan karung belakang tinggal 30 kg → dituang seadanya 30 kg, isi 50 kg, tidak ditolak',
  !!S5 && !S5.lewat.tolak && S5.lewat.hitung.seadanya === true && S5.lewat.hitung.kg === 30, J(S5 && [S5.lewat.tolak, S5.lewat.hitung]));
// tinjauan P42-a → SBW-7 (owner 8 Des 2026; docs/peta-wadah-satu-buku.md §8.5 butir Laba): dulu pindah buku ke buku yang pernah menerima retur karung UTUH
// menggeser laba bulan retur (mesin beku menilai HPP retur utuh = kg × modal per kg SEKARANG); kini HPP retur dinilai buku SAMPAI hari retur. ANGKA CONTOH =
// contoh peta: buku P42A menerima 100 kg @12.000, terjual 80 (September), retur utuh 10 kg (September), isi ulang 25 kg dari P42B @11.000 bertanggal 1 Okt →
// HPP retur September tetap 120.000 dan laba September tetap (dulu −2.000); tanpa retur utuh laba September juga tetap.
var P42 = [{ koleksi: 'batchMasuk', data: { id: 94201, tanggal: '2026-09-01', jam: '08:00', pemasok: 'P CONTOH', caraBayar: 'tunai', biayaBongkar: 0, merkList: [{ id: '1', merk: 'P42A', satuan: 'kg', totalKg: 100, hargaPerKg: 12000, subtotalHarga: 1200000 }] } },
  { koleksi: 'batchMasuk', data: { id: 94202, tanggal: '2026-09-01', jam: '08:00', pemasok: 'P CONTOH', caraBayar: 'tunai', biayaBongkar: 0, merkList: [{ id: '1', merk: 'P42B', satuan: 'kg', totalKg: 100, hargaPerKg: 11000, subtotalHarga: 1100000 }] } },
  { koleksi: 'penjualan', data: { id: 94203, tanggal: '2026-09-05', jam: '09:00', jenis: 'karung', merkSumber: 'P42A', namaProduk: 'P42A', totalKg: 80, jumlahKarung: 1, hargaTotal: 1040000, hppTotalSaatJual: 960000, caraBayar: 'Tunai' } },
  { koleksi: 'retur', data: { id: 94204, tanggal: '2026-09-10', jam: '10:00', jenisAsal: 'karung', kondisi: 'utuh', merkSumber: 'P42A', totalKg: 10, nominalRefund: 130000 } }];
var geser42 = function (dasar) { return denganCacheSementara(dasar, function () { var L0 = hitungLabaBersihRentang('2026-09-01', '2026-09-30'); var P = wbDokPindah([{ merk: 'P42B', kg: 25 }], 'P42A', { idUnik: function () { return 94205; }, tanggal: '2026-10-01', jam: '08:00' });
  return denganCacheSementara([P], function () { var L1 = hitungLabaBersihRentang('2026-09-01', '2026-09-30'); return { laba: L1.labaBersih - L0.labaBersih, returHpp: [L0.returHpp, L1.returHpp] }; }); }); };
var g42a = geser42(P42), g42b = geser42(P42.slice(0, 3));
ok('SBW-7 (dulu tinjauan P42-a, peta §8.5 Laba): isi ulang 25 kg @11.000 bertanggal 1 Okt ke buku yang pernah menerima retur karung utuh 10 kg (September) → HPP retur September tetap 120.000, laba September tetap (dulu −2.000: dinilai modal per kg SEKARANG); buku tanpa retur utuh → laba September tetap',
  g42a.laba === 0 && g42a.returHpp[0] === 120000 && g42a.returHpp[1] === 120000 && g42b.laba === 0, J([g42a, g42b]));
// SBW-3 (owner 8 Des 2026; docs/peta-wadah-satu-buku.md §8.5 butir Nilai stok) — tinjauan: peta dulu menyatakan isi ulang ke wadah yang sudah terjual SELALU
// menggeser Σ nilai stok (rata-rata seumur buku). Sejak SBW-3 buku wadah ikut saklar FIFO: pindah masuk = lapisan baru, tidak menggeser. ANGKA CONTOH = contoh
// peta: buku 'Wadah P85' menerima 100 kg @12.000 (2 Sep), terjual 80 (5 Sep), isi ulang 25 kg dari merek lain @11.000 (10 Sep).
var S85 = (function () {
  var lahir = function (id, m, tanda) { return { koleksi: 'batchMasuk', data: { id: id, tanggal: '2026-09-01', jam: '07:00', pemasok: 'LAHIR BUKU', caraBayar: 'tunai', biayaBongkar: 0, stokAwal: true, lahirBuku: true,
    merkList: [Object.assign({ id: '1', merk: m, satuan: 'lahir', beratKarung: 0, jumlahKarung: 0, totalKg: 0, hargaPerKg: 0, subtotalHarga: 0 }, tanda)] } }; };
  var datang = function (id, m, kg, h) { return { koleksi: 'batchMasuk', data: { id: id, tanggal: '2026-09-01', jam: '08:00', pemasok: 'P CONTOH', caraBayar: 'tunai', biayaBongkar: 0, merkList: [{ id: '1', merk: m, satuan: 'kg', totalKg: kg, hargaPerKg: h, subtotalHarga: kg * h }] } }; };
  var jual = function (id, tgl, kg) { return { koleksi: 'penjualan', data: { id: id, tanggal: tgl, jam: '09:00', jenis: 'literan', merkSumber: 'Wadah P85', dariWadah: 'P85', namaProduk: 'P85', totalKg: kg, jumlahLiter: kg, hargaTotal: kg * 13000, hppTotalSaatJual: kg * 12000, caraBayar: 'Tunai' } }; };
  var w = function (id, tgl) { return { idUnik: function () { return id; }, tanggal: tgl, jam: '08:00' }; };
  var coba = function (mulai, kgJual, tglIsi) {
    var dasar = [{ koleksi: 'aturanToko', data: { id: 'catatStok', tanggal: '2026-08-31', jam: '20:00', modalFifoMulai: mulai } }, lahir(94301, 'Wadah P85', { stokWadah: 'P85' }), lahir(94302, 'Karung wadah P85', { karungWadah: 'P85' }),
      datang(94303, 'P85A', 100, 12000), datang(94304, 'P85B', 100, 11000)];
    return denganCacheSementara(dasar, function () {
      var P1 = wbDokPindah([{ merk: 'P85A', kg: 100 }], 'Wadah P85', w(94305, '2026-09-02'));
      return denganCacheSementara([P1, jual(94306, '2026-09-05', kgJual)], function () {
        var v0 = nilai(); var P2 = wbDokPindah([{ merk: 'P85B', kg: 25 }], 'Wadah P85', w(94307, tglIsi || '2026-09-10'));
        return denganCacheSementara([P2], function () {
          var st = hitungStokKarungPerMerk()['Wadah P85']; var r = { geser: nilai() - v0, sisa: st.sisaKg, nilaiW: Math.round(st.sisaKg * st.hppTerakhirPerKg), fifo: st.metode === 'fifo' };
          var v1 = nilai(); var modal25 = Math.round(hppKeluar(st, 25));
          r.nota = denganCacheSementara([jual(94308, '2026-09-11', 25)], function () { return { modal: modal25, turun: v1 - nilai() }; });
          var S1 = wbDokPindah([{ merk: 'Wadah P85', kg: 10 }], 'Karung wadah P85', w(94309, '2026-09-11'));
          r.sisih = denganCacheSementara([S1], function () { var S2 = wbDokPindah([{ merk: 'Karung wadah P85', kg: 10 }], 'Wadah P85', w(94310, '2026-09-12')); return denganCacheSementara([S2], function () { return nilai() - v1; }); });
          return r; }); }); }); };
  return { mati: coba('', 80), fifo: coba('2026-09-01', 80), fifoMinus: coba('2026-09-01', 110), matiMinus: coba('', 110), fifoMundur: coba('2026-09-01', 80, '2026-09-01') };
})();
ok('SBW-3 peta §8.5 Nilai stok, saklar mati (rata-rata seumur buku): isi ulang 25 kg @11.000 ke buku wadah yang sudah terjual 80 dari 100 kg @12.000 → sisa 45 kg dinilai 531.000, Σ nilai stok naik 16.000',
  !S85.mati.fifo && S85.mati.geser === 16000 && S85.mati.sisa === 45 && S85.mati.nilaiW === 531000, J(S85.mati));
ok('SBW-3 peta §8.5 Nilai stok, saklar FIFO nyala: isi ulang yang sama tidak menggeser Σ nilai stok (sisa 45 kg = 20 × 12.000 + 25 × 11.000 = 515.000); modal 25 kg berikutnya di nota 295.000 = turunnya nilai buku; sisih 10 kg ke karung wadah lalu tuang balik tetap',
  S85.fifo.fifo && S85.fifo.geser === 0 && S85.fifo.nilaiW === 515000 && S85.fifo.nota.modal === 295000 && S85.fifo.nota.turun === 295000 && S85.fifo.sisih === 0, J(S85.fifo));
ok('SBW-3 peta §8.5 Nilai stok, pengecualian FIFO: buku minus 10 kg (terjual 110) → isi ulang bergeser 10 × (12.000 − 11.000) = 10.000 (saklar mati 22.000); isi ulang bertanggal mundur ke depan antrean yang sudah keluar ikut bergeser',
  S85.fifoMinus.geser === 10000 && S85.matiMinus.geser === 22000 && S85.fifoMundur.geser !== 0, J([S85.fifoMinus, S85.matiMinus, S85.fifoMundur]));
print(J({ lulus: lulus, gagal: gagal }));
"""

# ASAP cadangan toko: aktivasi SEMUA wadah disimulasikan (yang kurang → tandai), identitas per merek asal & per wadah, isi ulang & jual contoh
ASAP = BANTU + r"""
Object.keys(CADANGAN).forEach(function (n) { pasok(n, CADANGAN[n]); });
var nId = 900000; var W = { tanggal: TGL_CAD, jam: '23:50', kini: TGL_CAD + 'T16:50:00.000Z', idUnik: function () { nId += 1; return nId; } };
var bulan = TGL_CAD.slice(0, 7); var akhir = bulan + '-' + String(new Date(Number(bulan.slice(0, 4)), Number(bulan.slice(5, 7)), 0).getDate()).padStart(2, '0');
var laba = function () { return hitungLabaBersihRentang(bulan + '-01', akhir).labaBersih; };
var tumpSemua = function () { var o = {}; susunLokasi().forEach(function (t) { o[t.merk] = B2(t.kg); }); return o; };
var namaKg = function () { var o = {}; susunLokasi().forEach(function (t) { o[t.merk] = B2(t.namaKg); }); return o; };
var v0 = nilai(), t0 = tumpSemua(), n0 = namaKg(), laba0 = laba();
var D0 = wbDaftarAktivasi();
var daftar = D0.map(function (x) { return { no: x.no, W: x.W, aktif: x.aktif, bisa: x.bisa, cukup: x.cukup, isiKg: x.isiKg, kolam: x.kolam.map(function (k) { return k.merk + ' ' + k.kg; }), kurang: x.kurang.map(function (k) { return k.merk + ' ' + k.kurang; }), alasan: x.alasan }; });
// tanpa opsi.tandai: wadah yang bukunya kurang WAJIB ditolak tanpa dokumen (tidak ada yang ditulis diam-diam)
var tanpaTandai = D0.filter(function (x) { return x.bisa && !x.cukup; }).map(function (x) { var r = wbSusunAktifkan(x.W, W); return { W: x.W, ok: !!r.tolak && !!r.perluTandai && !r.dokumen }; });
var jadi = [], tandai = [], lewati = [], gagalAktif = [];
D0.forEach(function (x) { if (x.aktif) return; if (!x.bisa) { lewati.push(x.W + ' — ' + x.alasan); return; }
  var r = wbSusunAktifkan(x.W, W, x.cukup ? undefined : { tandai: true }); if (r.tolak) { gagalAktif.push(x.W + ' — ' + r.tolak); return; }
  terapkanKeCache(r.dokumen); jadi.push(x.W); if (!x.cukup) tandai.push(x.W + ' (' + x.kurang.map(function (k) { return k.merk + ' ' + k.kurang; }).join(', ') + ')'); });
var v1 = nilai(), laba1 = laba(), t1 = tumpSemua(); var geserAkt = Object.keys(t0).filter(function (m) { return Math.abs((t1[m] || 0) - t0[m]) > 0.011; });
// (ii) per merek asal: namaKg sebelum = namaKg sesudah + Σ buku karung belakang di wadah yang baru aktif + Σ bagian merek itu di wadah yang baru aktif (komposisi turunan)
var n1 = namaKg(); var kbBaru = {}, bagianBaru = {};
jadi.forEach(function (Wn) { wbKarungBelakangWadah(Wn).forEach(function (k) { kbBaru[k.merk] = B2((kbBaru[k.merk] || 0) + k.bukuKg); }); wbKomposisiTurunan(Wn).daftar.forEach(function (x) { bagianBaru[x.merk] = B2((bagianBaru[x.merk] || 0) + x.kg); }); });
var semuaM = Object.keys(n0).concat(Object.keys(n1), Object.keys(kbBaru), Object.keys(bagianBaru)).filter(function (m, i, a) { return a.indexOf(m) === i; });
var identitasMerk = semuaM.map(function (m) { var kanan = B2((n1[m] || 0) + (kbBaru[m] || 0) + (bagianBaru[m] || 0)); return { merk: m, sebelum: n0[m] || 0, sesudah: kanan, kb: kbBaru[m] || 0, diWadah: bagianBaru[m] || 0, selisih: B2(kanan - (n0[m] || 0)) }; }).filter(function (x) { return Math.abs(x.selisih) > 0.02 + 0.005 * jadi.length; });
// isi ulang contoh 1 kg per wadah yang baru aktif (merek asal terbesar di komposisi turunan / karung di belakangnya): nilai stok tetap, buku wadah naik 1 kg
var isiUlang = []; jadi.forEach(function (Wn) { var tw = tinggiWadah(Wn, null); if (!tw || tw.muatKg < 1) { isiUlang.push({ W: Wn, lewati: 'penuh' }); return; }
  var KT = wbKomposisiTurunan(Wn); var M = KT.daftar.length ? KT.daftar[0].merk : wbMerkAsal(karungUntukWadah(Wn).merk); if (!hitungStokKarungPerMerk()[M] || wbBukuKhusus(M)) { isiUlang.push({ W: Wn, M: M, lewati: 'tanpa buku merek' }); return; }
  var r = wbSusunIsiUlangTiga(Wn, M, { jenis: 'kg', kg: '1' }, W, s0()); if (r.tolak) { isiUlang.push({ W: Wn, M: M, tolak: r.tolak.slice(0, 140), perluTandai: !!r.perluTandai }); return; }
  var vA = nilai(); var bA = buku(wbKunci(Wn)); terapkanKeCache(r.dokumen); var KB2 = wbKarungBelakang(Wn, M);
  isiUlang.push({ W: Wn, M: M, ok: nilai() === vA && Math.abs(buku(wbKunci(Wn)) - bA - 1) < 0.011 && Math.abs(KB2.bukuKg - r.hitung.sisaKB) < 0.011 && Math.abs(KB2.selisihKg) < 0.011, dibuka: r.hitung.dibuka, berat: beratKarungBuka(M), sisaKB: r.hitung.sisaKB }); });
var harapTurun = {}; isiUlang.forEach(function (x) { if (x.ok && x.dibuka) harapTurun[x.M] = B2((harapTurun[x.M] || 0) + x.dibuka * x.berat); });
var t2 = tumpSemua(); var geserIsi = Object.keys(t1).filter(function (m) { return Math.abs((t2[m] || 0) - (t1[m] - (harapTurun[m] || 0))) > 0.011; }); var laba2 = laba();
// jual contoh 1 L dari tiap wadah yang baru aktif & berharga: satu baris merkSumber = buku wadah
var jual = []; jadi.forEach(function (Wn) { var c = chipL(Wn); if (!c) { jual.push({ W: Wn, lewati: 'tanpa harga liter' }); return; } if (c.sisa < 1) { jual.push({ W: Wn, lewati: 'buku wadah kosong' }); return; }
  var r = masukkan(Object.assign({}, s0(), { pilih: c }), 1); var s = Object.assign({}, s0(), { keranjang: r.keranjang || [] }); var N = simpanNota(Object.assign({}, s, { cara: 'QRIS' }), W);
  var rows = dok(N, 'penjualan'); var baik = !N.tolak && rows.length === 1 && rows[0].merkSumber === wbKunci(Wn); if (baik) terapkanKeCache(N.dokumen); jual.push({ W: Wn, ok: baik, tolak: N.tolak || r.kabar || '' }); });
// (i) identitas tiap wadah yang baru aktif, dari dokumen yang disimulasikan
var idW = jadi.map(identitasWadah); var cek = wbCekHari(TGL_CAD);
// keputusan owner 1 Okt: buku karung belakang yang tertinggal — simulasi pindah balik di data toko (sebelum simulasi aktivasi mengubah apa pun? tidak: dihitung atas keadaan cadangan)
var KT0 = denganCacheSementara([], function () { return wbKarungTertinggal(); });
// keputusan owner 1 Okt "pindah balik semua": tertutup → buku 0; berdiri → buku = catatan. Σ nilai stok boleh bergeser SEDIKIT (rata-rata modal mesin, no. 42); laba tetap
var ktSim = denganCacheSementara([], function () { if (!KT0.semua.length) return { ok: true, n: 0 }; var v = nilai(), lb = laba(); var P = wbSusunPindahTertinggal(W); if (P.tolak) return { ok: false, tolak: P.tolak };
  return denganCacheSementara(P.dokumen, function () { var benar = KT0.tertutup.every(function (x) { return Math.abs(buku(x.kunci)) < 0.005; }) && KT0.berdiri.every(function (x) { return Math.abs(buku(x.kunci) - x.catatanKg) < 0.005; });
    return { ok: benar && Math.abs(nilai() - v) <= 1000 && laba() === lb && !wbKarungTertinggal().semua.length, n: KT0.semua.length, kg: KT0.kgSemua, geserNilai: Math.round(nilai() - v), laba: [lb, laba()] }; }); });
print(J({ tertinggal: { tertutup: KT0.tertutup.map(function (x) { return x.merk + ' (' + x.wadah + ') ' + x.bukuKg; }), berdiri: KT0.berdiri.map(function (x) { return x.merk + ' (' + x.lokasi + ') buku ' + x.bukuKg + ' catatan ' + x.catatanKg + ' sisa lama ' + x.lamaKg; }), sim: ktSim }, daftar: daftar, tanpaTandai: tanpaTandai, jadi: jadi, tandai: tandai, lewati: lewati, gagalAktif: gagalAktif, nilai: [v0, v1], laba: [laba0, laba1, laba2], geserAkt: geserAkt, identitasMerk: identitasMerk, isiUlang: isiUlang, geserIsi: geserIsi, jual: jual, identitasWadah: idW, nAktif: cek.nAktif, bocor: bocorKB() }));
"""


def utama(js, pakai_cadangan):
    h, e = uji_wadah_bernama.jalan(JAM_TETAP + js + '\nvar KOTAK = ' + json.dumps(KOTAK) + ';\n' + SKENARIO)
    if h is None: return 0, ['JSC JATUH: ' + e], None
    asap = None
    p = uji_wadah_bernama.cadangan_toko() if pakai_cadangan else None
    if p:
        cad, tgl = uji_wadah_bernama.cad_js(p)
        asap = asap_cadangan(js, cad, tgl)
    return h['lulus'], h['gagal'], asap


def asap_cadangan(js, cad, tgl):
    """Jalankan blok ASAP di atas satu cadangan (cad = JSON koleksi, tgl = tanggal cadangan)."""
    a, e2 = uji_wadah_bernama.jalan(JAM_TETAP.replace('2026-09-21T10:00:00', tgl + 'T23:00:00') + js + '\nvar CADANGAN = ' + cad + ';\nvar TGL_CAD = ' + json.dumps(tgl) + ';\n' + ASAP)
    return a if a is not None else {'jatuh': e2[-400:]}


def nilai_asap(asap):
    """→ daftar masalah asap (kosong = lulus)."""
    m = []
    kt = asap.get('tertinggal') or {}
    if kt and not (kt.get('sim') or {}).get('ok', True): m.append('pindah balik karung tertinggal di data toko: ' + json.dumps(kt.get('sim'), ensure_ascii=False))
    if asap.get('gagalAktif'): m.append('aktivasi gagal: ' + '; '.join(asap['gagalAktif']))
    if any(not x['ok'] for x in asap['tanpaTandai']): m.append('wadah kurang diaktifkan TANPA tandai: ' + ', '.join(x['W'] for x in asap['tanpaTandai'] if not x['ok']))
    if asap['nilai'][0] != asap['nilai'][1]: m.append('nilai stok bergeser sesudah aktivasi: %s → %s' % tuple(asap['nilai']))
    if asap['laba'][0] != asap['laba'][1] or asap['laba'][1] != asap['laba'][2]: m.append('laba bergeser: %s → %s → %s' % tuple(asap['laba']))
    if asap['geserAkt']: m.append('tumpukan bergeser saat aktivasi: ' + ', '.join(asap['geserAkt']))
    if asap['identitasMerk']: m.append('identitas per merek asal tidak menutup: ' + json.dumps(asap['identitasMerk'], ensure_ascii=False))
    if any(x.get('ok') is False for x in asap['isiUlang']): m.append('isi ulang contoh: ' + json.dumps([x for x in asap['isiUlang'] if x.get('ok') is False], ensure_ascii=False))
    if any(x.get('tolak') and not x.get('perluTandai') for x in asap['isiUlang']): m.append('isi ulang contoh ditolak bukan karena buku merek kurang: ' + json.dumps([x for x in asap['isiUlang'] if x.get('tolak') and not x.get('perluTandai')], ensure_ascii=False))
    if asap['geserIsi']: m.append('tumpukan bergeser tidak sebesar karung yang dibuka: ' + ', '.join(asap['geserIsi']))
    if any(x.get('ok') is False for x in asap['jual']): m.append('jual contoh: ' + json.dumps([x for x in asap['jual'] if x.get('ok') is False], ensure_ascii=False))
    if any(not x['ok'] for x in asap['identitasWadah']): m.append('identitas wadah tidak menutup: ' + json.dumps([x for x in asap['identitasWadah'] if not x['ok']], ensure_ascii=False))
    if any(asap['bocor'][k] for k in asap['bocor']): m.append('kunci karung belakang bocor: ' + json.dumps(asap['bocor']))
    return m


def cetak_asap(nama, asap):
    kt = asap.get('tertinggal') or {}
    if kt: print('   buku karung tertinggal (keputusan owner 1 Okt): tertutup %s · berdiri %s · simulasi pindah balik: %s' % ('; '.join(kt.get('tertutup') or []) or 'tidak ada', '; '.join(kt.get('berdiri') or []) or 'tidak ada', json.dumps(kt.get('sim'), ensure_ascii=False)))
    print('ASAP DATA TOKO (%s): %d wadah; daftar: %s' % (nama, len(asap['daftar']), ' · '.join('%s %s%s' % (x['no'], x['W'], ' AKTIF' if x['aktif'] else (' bisa' + ('' if x['cukup'] else ' KURANG ' + ', '.join(x['kurang']))) if x['bisa'] else ' TIDAK: ' + x['alasan']) for x in asap['daftar'])))
    print('   aktivasi disimulasikan: %s · dengan tandai: %s · dilewati: %s · nilai stok %s → %s · laba %s → %s → %s · tumpukan bergeser saat aktivasi: %s · identitas per merek asal tidak menutup: %d'
          % (', '.join(asap['jadi']) or 'tidak ada', '; '.join(asap['tandai']) or 'tidak ada', '; '.join(asap['lewati']) or 'tidak ada', asap['nilai'][0], asap['nilai'][1], asap['laba'][0], asap['laba'][1], asap['laba'][2], ', '.join(asap['geserAkt']) or 'tidak ada', len(asap['identitasMerk'])))
    print('   isi ulang 1 kg: %s · tumpukan bergeser tidak sebesar karung dibuka: %s · jual 1 L: %d/%d · identitas wadah menutup: %d/%d · bocor: %s'
          % ('; '.join(('%s ← %s %s' % (x['W'], x.get('M', '-'), 'ok (buka %d)' % x['dibuka'] if x.get('ok') else 'lewati ' + x['lewati'] if x.get('lewati') else 'TOLAK ' + x.get('tolak', '') if x.get('tolak') else 'GAGAL')) for x in asap['isiUlang']) or 'tidak ada',
             ', '.join(asap['geserIsi']) or 'tidak ada', len([x for x in asap['jual'] if x.get('ok')]), len([x for x in asap['jual'] if not x.get('lewati')]), len([x for x in asap['identitasWadah'] if x['ok']]), len(asap['identitasWadah']), json.dumps(asap['bocor'])))


def peta_p42(t):
    """tinjauan P42-a → SBW-7 (owner 8 Des 2026) — docs/peta-wadah-satu-buku.md: §8.5 butir Laba & §8.4 no. 2 menyebut retur karung utuh TIDAK lagi
    dikecualikan (HPP retur dinilai modal tersimpan / buku SAMPAI hari retur; contohnya = uji jsc di SKENARIO) dan tidak lagi menyebut pengecualian lama.
    Kembalikan daftar masalah."""
    out = []
    if '**Laba**: pindah buku bukan penjualan (HPP tiap penjualan dicatat saat jual), jadi laba tidak bergeser — **termasuk HPP retur karung utuh**' not in t or '`hppTaksiranRetur`' not in t or 'HPP retur September tetap 120.000' not in t or 'laba September tetap (dulu −Rp2.000)' not in t:
        out.append('peta §8.5 butir Laba tidak menyebut bahwa retur karung utuh ikut tidak bergeser (SBW-7: buku sampai hari retur) atau contohnya')
    if 'laba wajib\n   sama — termasuk buku tujuan yang pernah menerima retur karung utuh' not in t: out.append('peta §8.4 no. 2 tidak menyebut buku yang pernah menerima retur karung utuh (SBW-7)')
    if '**kecuali HPP retur karung utuh**' in t or '**kecuali buku tujuan pernah menerima retur karung utuh**' in t: out.append('peta masih menyebut pengecualian lama retur karung utuh (laba bergeser) — sudah dicabut SBW-7')
    return out


def peta_sbw3(t, catat):
    """SBW-3 (owner 8 Des 2026) — tinjauan: docs/peta-wadah-satu-buku.md §8.5 butir Nilai stok (& §8.4 no. 2) dulu menyatakan pindah buku ke buku yang sudah
    terjual SELALU menggeser Σ nilai stok (rata-rata seumur buku); sejak buku wadah ikut saklar FIFO itu hanya berlaku saat saklar MATI. Komentar nilaiAlokasi
    (stok-catat-logika.js ccSusunWadah) dulu menulis "wadah = rata-rata". Contoh peta = blok SBW-3 di SKENARIO. Kembalikan daftar masalah."""
    out = []
    i = t.find('- **Nilai stok (neraca)**'); j = t.find('\n- ', i + 1) if i >= 0 else -1
    butir = t[i:j] if i >= 0 and j > i else ''; rata = ' '.join(butir.split())
    if ('**Saklar FIFO nyala**' not in butir or 'Σ nilai stok **tidak bergeser** saat pindah buku masuk' not in rata or '**|S| × (h − s)**' not in rata
            or 'pindahan yang tanggalnya **mundur**' not in rata):
        out.append('peta §8.5 butir Nilai stok tidak menyebut bahwa saklar FIFO nyala tidak menggeser Σ nilai stok (SBW-3) beserta pengecualian buku minus / tanggal mundur')
    f, m, r = butir.find('**Saklar FIFO nyala**'), butir.find('**Saklar mati**'), butir.find('−k × t × (s − a) ÷ (T + k)')
    if r < 0 or not (0 <= f < m < r): out.append('peta §8.5 butir Nilai stok menyatakan rumus geser rata-rata tanpa syarat "saklar mati" (SBW-3)')
    if ('Saklar FIFO nyala → sisa 45 kg dinilai Rp515.000, Σ nilai stok tetap' not in rata or '5 × 11.000 = Rp295.000 = turunnya nilai buku' not in rata
            or 'FIFO bergeser 10 × (12.000 − 11.000) = Rp10.000 (saklar mati Rp22.000)' not in rata):
        out.append('peta §8.5 butir Nilai stok tanpa contoh saklar FIFO (tetap 515.000, nota 295.000, minus 10.000) — contohnya = blok SBW-3 di SKENARIO')
    if 'saklar FIFO nyala: tidak bergeser, kecuali buku minus / pindahan bertanggal mundur' not in ' '.join(t.split()):
        out.append('peta §8.4 no. 2 masih menyatakan pindah ke buku yang sudah terjual selalu menggeser Σ nilai (SBW-3: hanya saklar mati)')
    if 'wadah & saklar mati = kg × modal rata-rata' in catat or "buku 'Wadah …' sejak SBW-3" not in catat:
        out.append('komentar nilaiAlokasi (stok-catat-logika.js ccSusunWadah) masih menyatakan selisih wadah dinilai rata-rata (SBW-3: buku wadah ikut FIFO)')
    return out


# SBW-5: urutan di panel tiga ketukan — kgTuang (seadanya) lahir SEBELUM isiBaru / lewat, dan isiBaru memakai kgTuang
PANEL_SBW5 = ("const seadanya = !!(kg > 0 && KBk && KBk.bukuKg + 0.004 < kg); const kgTuang = seadanya ? Math.round(KBk.bukuKg * 100) / 100 : kg;\n"
              "  // SBW-5: batas menggunung diperiksa dengan kg yang BENAR-BENAR dituang (seadanya = sisa karung di belakang), sama dengan wbSusunIsiUlangTiga\n"
              "  const isiBaru = kgTuang > 0 ? Math.round((nyata.sisaNyataKg + kgTuang) * 100) / 100 : 0; const lewat = isiBaru > atur.puncakKg + 0.0001;")
PANEL_SBW5_RUSAK = [("const isiBaru = kgTuang > 0 ? Math.round((nyata.sisaNyataKg + kgTuang) * 100) / 100 : 0;", "const isiBaru = kg > 0 ? Math.round((nyata.sisaNyataKg + kg) * 100) / 100 : 0;")]

RUSAK = {
    '39b-15: cocokkan wadah pas (dariCocok) tidak menyegarkan umur buku khusus': ("  ambilWadahLiteran().forEach((x) => { if (!x || !x.dariCocok) return;", "  [].forEach((x) => { if (!x || !x.dariCocok) return;"),
    '39b-15: penyesuaian bagian wadah atas buku khusus diabaikan lagi': ("(p.bagian === 'wadah' && (!bw[p.merk] || bw[p.merk].jenis === 'adukan'))", "(p.bagian === 'wadah')"),
    '39b-15: penyesuaian bagian wadah atas merek biasa ikut menyegarkan merek': ("(p.bagian === 'wadah' && (!bw[p.merk] || bw[p.merk].jenis === 'adukan'))", "(false)"),
    '39b-5: karung terdepan berbuku dibanding catatan kolam lagi': ("const karungSistem = bkr !== null ? bkr : karungCatatan;", "const karungSistem = karungCatatan;"),
    '39b-5: karung kedua / sisihan tidak punya baris cocokkan': ("    ckKarungKhusus(atur, bw, stok, kolam, slot, bagianW).forEach((x) => out.push(x)); }", "    }"),
    '39b-5: buku wadah 0 membuang hitungan lagi': ("if (K.stokSendiri && !(ada > 0)) {", "if (false) {"),
    '39b-5: timbang karung kedua memindah karung terdepan (tanpa diamSlot)': ("{ wadah: b.lokasi, diamSlot: true }", "{ wadah: b.lokasi }"),
    '39b-5: karung terdepan mengabaikan tanda diamSlot': ("if (!k.diamSlot && (!urut[m] || wdSesudah(k, urut[m]))) urut[m] = k;", "if (!urut[m] || wdSesudah(k, urut[m])) urut[m] = k;"),
    '39b-5: samakan karung kedua tanpa diamSlot': ("karungUntukWadah(di).merk !== merk ? { diamSlot: true } : {};", "false ? { diamSlot: true } : {};"),
    '39b-5: tercatat karung adukan ikut menghitung bagiannya di wadah belum aktif': (" - ((bagianW || {})[kunci] || 0));", ");"),
    '39b-5: umur adukan di wadah belum aktif tidak menunggu wadahnya dihitung': ("if (!isiW[W]) delete terakhir['karung|' + k]; else if (isiW[W] < terakhir['karung|' + k]) terakhir['karung|' + k] = isiW[W];", "return;"),
    '39b-5 H2: selisih buku−catatan dipotong di tiap tempat': ("krH - (keduaE ? b.karungCatatan : b.karungSistem)", "krH - b.karungSistem"),
    '39b-5 H3: kolam yang ditutup tetap dapat baris': (".filter((lok) => !kolamDitutup(kunci, lok))", ".filter(Boolean)"),
    'SBW-7: HPP retur utuh dinilai buku SEKARANG lagi (isi ulang sesudahnya menggeser laba bulan retur)': ("    if (r.tanggal) { stokKrg = ingatStokKarung(r.tanggal); stokKem = ingatStokKemasan(r.tanggal); }\n", ""),
    'SBW-3 (peta §8.5 Nilai stok): buku wadah dilewati FIFO lagi — isi ulang ke wadah yang sudah terjual menggeser Σ nilai stok walau saklar nyala': ("  Object.keys(hasil).forEach((merk) => {\n    const h = hasil[merk];", "  Object.keys(hasil).forEach((merk) => {\n    if (/^Wadah /.test(String(merk))) return;\n    const h = hasil[merk];"),
    '39b-5 H5: karung kedua memakai jatah susut wajar wadah': ("b.jenis === 'karung' ? ckB2(Math.abs(b.karungSistem || 0) * atur.batasSelisih / 100) : ", ""),
    '39b-5 H6: kalimat kembalikan menyebut catatan, bukan buku': ("berbuku ? 'buku karung belakang ' + wdKG(bukuKB) + ' dipindah balik ke buku ' + nama + (bedaKB ? ' (catatan karungnya ±' + wdKG(k.sisaKg) + ' — selisihnya ketahuan saat tumpukan ' + nama + ' dicocokkan)' : '') : 'sisanya '", "'sisanya '"),
    '39b-5 S5: samakan adukan kedua memindah karung terdepan': ("bwS && bwS.jenis !== 'wadah' && karungUntukWadah(di).merk !== merk ? { diamSlot: true }", "bwS && bwS.jenis === 'belakang' && karungUntukWadah(di).merk !== merk ? { diamSlot: true }"),
    '39b-5 S6: penyesuaian isi wadah menyegarkan umur adukan': ("(!bw[p.merk] || bw[p.merk].jenis === 'adukan')", "!bw[p.merk]"),
    '39b-5 S7: hitungan minus lolos': ("const p = minusH.length ? {", "const p = false ? {"),
    '39b-5 S8: aktivasi memilih karung terdepan menurut abjad': ("d.kolam.slice().sort((a, b) => (a.merk === depan0 ? 1 : 0) - (b.merk === depan0 ? 1 : 0)).forEach(", "d.kolam.forEach("),
    'tertinggal: kolam tertutup tidak dikenali': ("if (!hidup.length) { if (di.length && buku <= lama + 0.05) tertutup.push(", "if (false) { if (di.length && buku <= lama + 0.05) tertutup.push("),
    'tertinggal: tertutup hanya bila buku persis sisa lama (isi ulang membuang dari kartu)': ("if (!hidup.length) { if (di.length && buku <= lama + 0.05) tertutup.push(", "if (!hidup.length) { if (di.length && Math.abs(buku - lama) <= 0.05) tertutup.push("),
    'tertinggal: berdiri memindah melebihi buku − catatan': ("const r = wbB2(Math.min(lama, buku - cat));", "const r = lama;"),
    'tertinggal: sisa lama dihitung lagi sesudah ditutup kode baru': ("(r.dikembalikan || r.selesai) && String(r.tanggal || '') >= WB_TAMBALAN_KEMBALI)) return 0;", "false)) return 0;"),
    'Papan Kapur menulis pembetulan buku karung sebagai takar wadah': ("else if (p.kembaliTumpukan !== undefined && p.kembaliTumpukan !== null) out.push(", "else if (false) out.push("),
    'tertinggal: karung berdiri tidak ikut dipindah balik': ("const semua = tertutup.concat(berdiri);", "const semua = tertutup;"),
    'tertinggal: samakan sisa biasa ikut dianggap sisa lama': ("const lama = wbSisaKembaliLama(k, prod); if (lama <= 0.05) return;", "const lama = 999999;"),
    'tertinggal: pengembalian yang bukunya ikut dipindah tetap dihitung sisa lama': ("lama += Math.max(0, Number(r.sisaSebelumKg) - ikut); });", "lama += Number(r.sisaSebelumKg); });"),
    'Cocokkan: karung tertutup bersisa lama dapat baris (diisi 0 = susut)': ("    if (!tempat.length && tertinggal[kunci]) return;\n", ""),
    'Cocokkan: timbangan karung bersisa lama diterima (sisa lama jadi susut)': (": lamaH.length ? { tolak:", ": false ? { tolak:"),
    'kalimat selisih: karung yang sudah dikembalikan disuruh ditimbang': ("const teks = tutup[KB.kunci] ?", "const teks = false ?"),

    '39b-5: kembalikan memindah sisa catatan, bukan buku': ("if (berbuku && bukuKB > 0.004) dokumen.push(wbDokPindah([{ merk, kg: bukuKB }]", "if (berbuku && bukuKB > 0.004) dokumen.push(wbDokPindah([{ merk, kg: wdB2(k.sisaMentahKg) }]"),
    '39b-5: hapus karung habis mengabaikan buku minus': ("  if (Math.abs(buku) > 0.004) {\n    if (Math.abs(buku) > 0.5 && !yakin) return", "  if (buku > 0.5) {\n    if (Math.abs(buku) > 0.5 && !yakin) return"),
    '39b-6: ganti nama tidak memindah buku karung belakang': ("  KBL.filter((k) => !(k.diketahui && kolamDitutup(k.kunci, L)))", "  [].filter((k) => !(k.diketahui && kolamDitutup(k.kunci, L)))"),
    '39b-6: kolam karung belakang lama dinolkan di tempat lepas (karung hantu di nama lama)': ("isiKg: 0, wadah: L, selesai: true, gantiNamaDari: L } });", "isiKg: 0, lepas: true, gantiNamaDari: L } });"),
    '39b-6: titik samakan nama baru tanpa komposisi turunan': ("Object.keys(kmp).length ? { komposisi: kmp } : {}) }); }", "{}) }); }"),
    '39b-16: cocokkan wadah aktif memutus komposisi turunan lagi': ("Object.assign({ stokWadah: b.kunciStok }, ((k) => (Object.keys(k).length ? { komposisi: k } : {}))(wbKomposisiTurunanKg(b.nama, b.isiH)))", "{ stokWadah: b.kunciStok }"),
    '39b-7: takar dari karung khusus kosong tidak ditolak': ("  if (hk.length) { const bwH", "  if (false) { const bwH"),
    '39b-14 T2: pita menyebut pecahan pertama, bukan merek yang kurang': ("const kp = b.trx.dariWadah && Array.isArray(b.trx.pecahan) && b.trx.pecahan.length > 1 ?", "const kp = false ?"),
    '39b-14 T3: gabungan takaran kehilangan tanda tembus': ("    if (p.perluCocokkan) { g.perluCocokkan = true;", "    if (false) { g.perluCocokkan = true;"),
    '39b-14 J4: tanda tembus literan campuran disalin ke tiap merek asal lagi': ("      if (t.perluCocokkan && n > 1) { if (kurangM[x.merk] > 0.004) r.selisihKg = kurangM[x.merk]; else { delete r.perluCocokkan; delete r.selisihKg; } }\n", ""),
    '39b-6 W1: kolam tertutup dihidupkan lagi di nama baru': (".filter((k) => !(k.diketahui && kolamDitutup(k.kunci, L))).sort(", ".sort("),
    '39b-6 W2: urutan tulis karung di nama baru menurut buku, bukan urutan buka': (" || urutSaat(a, b)).forEach(", ").forEach("),
    '39b-6: karung belakang minus dipindah diam-diam': ("  if (kbMinus.length) return { tolak:", "  if (false) return { tolak:"),
    # toko.js
    'kunci karung belakang tidak dikenali buku khusus': ("else if (m.karungBelakang) out[String(m.merk)] = { jenis: 'belakang', wadah: String(m.karungBelakang), merk: String(m.merkAsal || '') };", ""),
    'merkAsalKunci mengembalikan kuncinya (berat karung & label salah)': ("return b && b.jenis === 'belakang' && b.merk ? b.merk : String(kunci);", "return String(kunci);"),
    # wadah-bernama-logika.js: buka karung
    'buka karung tanpa pindah buku (tumpukan tidak turun)': ("    dokumen.push(p);\n    for (let i = 0; i < n; i++)", "    for (let i = 0; i < n; i++)"),
    'buku merek kurang tidak ditolak (beras hantu)': ("if (kurang > 0.004 && !(opsi && opsi.tandai)) return { tolak: 'Buku ' + M", "if (false) return { tolak: 'Buku ' + M"),
    'tandai tanpa tanda perluCocokkan / selisihPerMerk': ("kurang > 0.004 ? { perluCocokkan: true, selisihKg: kurang, selisihPerMerk: { [M]: kurang } } : {}", "{}"),
    'catatan karung berbuku tanpa merkAsal': ("tipe: 'karung', merk: k, merkAsal: M, kg: kgPilih || berat, wadah: W, bukuBelakang: true", "tipe: 'karung', merk: k, kg: kgPilih || berat, wadah: W, bukuBelakang: true"),   # owner 15 Des: kg pilihan
    # isi ulang tiga ketukan
    'isi ulang wadah belum aktif lolos': ("if (!wbAktif(W)) return { tolak: 'Wadah ' + W + ' belum punya buku sendiri — aktifkan dulu", "if (false) return { tolak: 'Wadah ' + W + ' belum punya buku sendiri — aktifkan dulu"),
    'isi ulang melewati batas menggunung lolos': ("if (isiBaru > A.puncakKg + 0.0001) return { tolak: 'Kalau dituang '", "if (false) return { tolak: 'Kalau dituang '"),
    'karung belakang kurang tidak membuka karung baru': ("if (butuhBuka > 0.004) { const n = Math.ceil(", "if (false) { const n = Math.ceil("),
    '½ karung dihitung satu karung': ("t.jenis === 'setengah' ? wbB2(berat / 2)", "t.jenis === 'setengah' ? berat"),
    'takar tiga ketukan tanpa takaran & merkAsal': ("takaran: takaran || 'kg', sumber: [{ merk: k, merkAsal: M, takar, kg, dari: W }]", "sumber: [{ merk: k, takar, kg, dari: W }]"),
    'tuang tidak memindah buku ke wadah': ("stokWadah: kunci, produksiId: p.data.id } }, p], pindah: p.data };", "stokWadah: kunci, produksiId: p.data.id } }], pindah: p.data };"),
    # aktivasi
    'daftar aktivasi mengabaikan karung lama bernama merek di belakang wadah': ("const kolam = semuaKolam.filter((k) => k.lokasi === W && !bw[k.merk] && k.sisaMentahKg > 0.004)", "const kolam = [].filter((k) => k.lokasi === W && !bw[k.merk] && k.sisaMentahKg > 0.004)"),
    'wadah dengan bagian minus bisa diaktifkan': ("bisa: !aktif && K.diketahui && !minus.length && !tanpa.length", "bisa: !aktif && K.diketahui && !tanpa.length"),
    'aktivasi dengan buku kurang tidak ditolak': ("if (!d.cukup && !(opsi && opsi.tandai)) return { tolak: 'Wadah ' + W + ': ' + d.alasan, perluTandai:", "if (false) return { tolak: 'Wadah ' + W + ': ' + d.alasan, perluTandai:"),
    'aktivasi tandai tanpa selisihPerMerk': ("return tot > 0.004 ? { perluCocokkan: true, selisihKg: wbB2(tot), selisihPerMerk: per } : {};", "return {};"),
    'aktivasi tidak menutup kolam lama (karung terhitung dua kali)': ("    dokumen.push({ koleksi: 'wadahLiteran', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karungIsi', merk: k.merk, isiKg: 0, wadah: W, pindahAwal: true } });\n", "\n"),
    # komposisi turunan
    'komposisi turunan mengabaikan isi ulang': ("tambah(x.merkAsal ? String(x.merkAsal) : asal(String(x.merk || '')), Number(x.kg) || 0)", "0"),
    'banding tidak disederhanakan': ("banding = k ? daftar.map(", "banding = false ? daftar.map("),
    # tanda untuk dicocokkan
    'cocokkan bertanggal SEBELUM dokumen dianggap tuntas': ("if (PS.some((q) => String(q.merk) === x.merk && String(q.tanggal || '') >= tgl)) return;", "if (PS.some((q) => String(q.merk) === x.merk)) return;"),
    'pindah bertanda tidak masuk pita Jual / kartu keempat': ("wbPindahTembusBelumCocok().forEach((x) => out.push(Object.assign({}, x, { trxId: 'takar' + x.id })));", ""),
    'trxId pindah bertanda tertimpa (semua dihitung satu nota)': ("out.push(Object.assign({}, x, { trxId: 'takar' + x.id }))", "out.push(Object.assign({ trxId: 'takar' + x.id }, x))"),
    # cek
    'cek dikosongkan tidak menyisihkan isi': ("if (K.totalKg > 0.004) { const r = wbSusunSisih(W, String(wbB2(K.totalKg)), w);", "if (false) { const r = wbSusunSisih(W, String(wbB2(K.totalKg)), w);"),
    'cek dikosongkan di wadah belum aktif lolos': ("if (h === 'kosong') { if (!aktif) return { tolak:", "if (h === 'kosong') { if (false) return { tolak:"),
    'Papan Kapur tidak menulis cek wadah': ("else if (w.tipe === 'cek') out.push(", "else if (false) out.push("),
    # selisih
    'selisih karung belakang (kolam vs buku) tidak disebut': ("wbKarungBelakangWadah(W).forEach((KB) => { if (!KB.diketahui || Math.abs(KB.selisihKg) <= 0.05) return;", "wbKarungBelakangWadah(W).forEach((KB) => { if (true) return;"),
    'selisih wadah belum aktif tidak disebut': ("if (Math.abs(sel) > 0.05) { const stok = ingatStokKarung();", "if (false) { const stok = ingatStokKarung();"),
    # jual-logika.js
    'panel takar tidak menormalkan merek ke kunci karung belakang': ("return Object.assign({}, x, { merk: wbKunciKB(di, x.merk), merkAsal: x.merk, dari: di }); });", "return x; });"),
    'buka karung di belakang wadah aktif memakai jalur lama (buku tidak pindah)': ("if (di && wbAktif(di) && !wbBukuKhusus(merk)) {", "if (false) {"),
    'berat karung kunci belakang bukan berat merek asalnya': ("function beratKarungBuka(merk) { const asal = wbMerkAsal(merk);", "function beratKarungBuka(merk) { const asal = merk;"),
    'samakan karung belakang dibatasi satu karung (buku 100 ditolak)': ("const penuh = bwS && bwS.jenis === 'belakang' ? Math.max(beratKarungBuka(merk), wdB2((hitungStokKarungPerMerk()[merk] || {}).sisaKg || 0)) : beratKarungBuka(merk);", "const penuh = beratKarungBuka(merk);"),
    # putaran 39c: slot per wadah, hapus karung habis, kembalikan karung berbuku
    'kolam yang ditutup masih dianggap karung di belakang wadah': ("const hidup = Object.keys(perMerk).filter((m) => !tutup(perMerk[m])).map((m) => urut[m] || perMerk[m]);", "const hidup = Object.keys(perMerk).map((m) => urut[m] || perMerk[m]);"),
    'hapus karung yang masih berisi lolos': ("if (k.sisaMentahKg > 0.5) return { tolak: 'Karung ' + nama + ' ' + letak + ' belum habis", "if (false) return { tolak: 'Karung ' + nama + ' ' + letak + ' belum habis"),
    'hapus tidak mencatat susut buku karung belakang (buku 50 kg hilang diam-diam)': ("  if (Math.abs(buku) > 0.004) {\n    if (Math.abs(buku) > 0.5 && !yakin) return", "  if (false) {\n    if (Math.abs(buku) > 0.5 && !yakin) return"),
    'kembalikan karung berbuku tidak memindah bukunya balik ke merek asal': ("if (berbuku && bukuKB > 0.004) dokumen.push(wbDokPindah(", "if (false) dokumen.push(wbDokPindah("),
    'sisa karung yang kurang satu takar ditambal dari karung baru (tidak dihabiskan dulu) — panel − / +': ("const seadanya = k.diketahui && k.sisaKg > 0.004 && k.sisaKg + 0.004 < kgMinta; const kg = seadanya ? wdB2(k.sisaKg) : kgMinta;", "const seadanya = false; const kg = kgMinta;"),
    'sisa karung belakang yang kurang dari yang diminta ditambal dari karung baru — tiga ketukan': ("const kgMinta = kg; const seadanya = KB.bukuKg > 0.004 && KB.bukuKg + 0.004 < kg; if (seadanya) kg = wbB2(KB.bukuKg);", "const kgMinta = kg; const seadanya = false;"),
    'SBW-5: batas menggunung diperiksa dengan 1 karung penuh sebelum seadanya (tiga ketukan)': ("const isiBaru = wbB2(tw.sisaNyataKg + kg);\n  if (isiBaru > A.puncakKg + 0.0001) return { tolak: 'Kalau dituang '", "const isiBaru = wbB2(tw.sisaNyataKg + kg);\n  if (wbB2(tw.sisaNyataKg + kgMinta) > A.puncakKg + 0.0001) return { tolak: 'Kalau dituang '"),
    # audit 39b no. 1: cek tutup toko = hari dagang (sebelum jam 12 = kemarin)
    'cek wadah sebelum jam 12 dihitung hari kalender (cek tutup lewat tengah malam jatuh ke hari baru)': ("if (String(d.jam || '') >= '12:00' || !d.jam) return String(d.tanggal || '');", "if (true) return String(d.tanggal || '');"),
    # akses.js (rules v5 di perangkat)
    'karyawan boleh menulis aturan wadah / titik samakan isi': ("if (x.koleksi === 'wadahLiteran' && TIPE_WADAH_STAF.indexOf(String(d.tipe || '')) < 0) return { tolak: tolakTindakan('atur') };", ""),
    'batch berisi kg lolos sebagai batch lahir': ("if (x.koleksi === 'batchMasuk' && !batchLahir(d) && !(P === 'penjagaLaci' && batchTablet(d) && (hak.kedatangan || 'tidak') === 'sendiri')) return { tolak: tolakTindakan('kedatangan') };", ""),   # v15: + kedatangan tablet
    # tutup-buku-logika.js
    'tutup buku menandai karung belakang sebagai karung wadah': ("else if (bw[r.merk] && bw[r.merk].jenis === 'belakang') { r.karungBelakang = bw[r.merk].wadah; r.merkAsal = bw[r.merk].merk; }", "else if (false) { }"),
    # katalog HP kasir (wbSaringKatalogKasir)
    'katalog HP kasir menjual kunci karung belakang': ("const merkKarung = isi.merkKarung.filter((m) => !(bw[m.merk] && bw[m.merk].jenis !== 'wadah') &&", "const merkKarung = isi.merkKarung.filter((m) =>"),
}

if __name__ == '__main__':
    js = uji_wadah_stok_sendiri.bundel()
    if '--kontrol' in sys.argv:
        kode = 0
        peta = open(os.path.join(AKAR, 'docs', 'peta-wadah-satu-buku.md'), encoding='utf-8').read()
        for nama, isi in [('SBW-7 peta: butir Laba kembali ke pengecualian lama (HPP retur karung utuh bergeser)', peta.replace(' — **termasuk HPP retur karung utuh**', ' — **kecuali HPP retur karung utuh**', 1)),
                          ('SBW-7 peta: §8.4 no. 2 kembali ke pengecualian lama', peta.replace(' — termasuk buku tujuan yang pernah menerima retur karung utuh', ' — **kecuali buku tujuan pernah menerima retur karung utuh**', 1)),
                          ('SBW-7 peta: contoh butir Laba kembali "laba September −Rp2.000"', peta.replace('laba September tetap (dulu −Rp2.000)', 'laba September −Rp2.000', 1))]:
            g = peta_p42(isi) if isi != peta else []
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        catat = open(os.path.join(AKAR, 'baru', 'js', 'layar', 'stok-catat-logika.js'), encoding='utf-8').read()
        for nama, (tp, tc) in [('SBW-3 peta: saklar FIFO nyala kembali "menggeser" Σ nilai stok', (peta.replace('Σ nilai stok **tidak bergeser** saat pindah buku masuk', 'Σ nilai stok bergeser saat pindah buku masuk', 1), catat)),
                               ('SBW-3 peta: rumus geser rata-rata kehilangan syarat "saklar mati"', (peta.replace('  - **Saklar mati** (juga buku', '  - (juga buku', 1), catat)),
                               ('SBW-3 peta: contoh saklar FIFO hilang (tinggal contoh rata-rata)', (peta.replace('Saklar FIFO nyala → sisa\n    45 kg dinilai Rp515.000', 'Sisa\n    45 kg', 1), catat)),
                               ('SBW-3 peta: §8.4 no. 2 kembali "pindah ke buku yang sudah terjual menggeser Σ nilai" tanpa syarat', (peta.replace('saklar FIFO nyala: tidak bergeser, kecuali buku minus / pindahan bertanggal mundur', 'selalu', 1), catat)),
                               ('SBW-3 komentar: nilaiAlokasi kembali menulis "wadah & saklar mati = kg × modal rata-rata"', (peta, catat.replace("selisih tiap buku berlapis — merek karung, dan buku 'Wadah …' sejak SBW-3 (owner 8 Des 2026) — = irisan isi terlama", 'selisih merek karung = irisan karung terlama; wadah & saklar mati = kg × modal rata-rata', 1)))]:
            g = peta_sbw3(tp, tc) if (tp, tc) != (peta, catat) else ['(kontrol basi)']
            basi = (tp, tc) == (peta, catat)
            print(('KONTROL BASI  ' if basi else 'BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if basi or not g: kode = 3
        for nama, (a, b) in RUSAK.items():
            if js.count(a) != 1: print('KONTROL BASI  ' + nama + ' (jangkar ' + str(js.count(a)) + '×)'); kode = 3; continue
            l, g, _ = utama(js.replace(a, b), False)
            print(('BERBUNYI ' if g else 'DIAM!!   ') + nama + ' → ' + (g[0][:140] if g else '-'))
            if not g: kode = 3
        # SBW-5 (statis panel): batas menggunung di pratinjau dihitung dari kg penuh lagi → pemeriksaan statis berbunyi
        panel = open(os.path.join(AKAR, 'baru/js/layar/wadah-panel.js'), encoding='utf-8').read()
        for a, b in PANEL_SBW5_RUSAK:
            if panel.count(a) != 1: print('KONTROL BASI  SBW-5 panel (jangkar ' + str(panel.count(a)) + '×)'); kode = 3; continue
            rusak = panel.replace(a, b); bunyi = PANEL_SBW5 not in rusak
            print(('BERBUNYI ' if bunyi else 'DIAM!!   ') + 'SBW-5 panel: lewat dihitung dari 1 karung penuh (bukan kg seadanya)')
            if not bunyi: kode = 3
        sys.exit(kode)
    l, g, asap = utama(js, True)
    # putaran 39c — statis layar: deretan 8 slot & hapus di stok.js, peringatan dua ketukan di wadah-panel.js, 4 kolom di Mac (stok.css)
    for nama, berkas, wajib in [('stok.js: deretan satu slot per wadah + slot kosong + hapus karung habis', 'baru/js/layar/stok.js', ['L.slotKarungWadah()', 'data-aksi="drKosong"', 'data-aksi="drHapus"', 'petak-wadah deretan-slot', 'L.karungLepasDeretan()']),
                                ('wadah-panel.js: karung baru dari tumpukan minta ketukan kedua (tiga ketukan & catat); sisa karung dituang seadanya dulu', 'baru/js/layar/wadah-panel.js', ['yakinBuka', "karung dari tumpukan?'", 'r.hitung.dibuka > 0 && !d.yakinBuka', 'x.bukaKarung || 0), 0) : 0;', "'ISI ULANG · seadanya '", 'dituang SEADANYA']),
                                ('SBW-5 wadah-panel.js blokTiga: seadanya dihitung DULU, batas menggunung (lewat) dari kg yang benar-benar dituang', 'baru/js/layar/wadah-panel.js', [PANEL_SBW5]),
                                ('audit 39b no. 1: K5 (uang.js) & lembar Cek wadah (jual.js) memakai tanggal tutup (lewat tengah malam = hari kemarin)', 'baru/js/layar/uang.js', ['const isoTutup = () => tanggalTutupAktif(kini());', 'WB.wbCekHari(isoTutup())', 'LEMBAR TUTUP HARI<br>${tanggalPendek(isoTutup())}', 'data-k="k5-lewat-malam"']),
                                ('audit 39b no. 5: Cocokkan › Wadah literan — baris karung berbuku sendiri (satu isian kg), tercatat = buku, catatan disebut; hitungan karung wadah ikut dibersihkan sesudah simpan', 'baru/js/layar/stok.js', ["kunci.indexOf('karungKhusus|') === 0 ? 'wadah'", 'const panelKarung = (b) =>', "(b.jenis === 'karung' ? panelKarung(b) : panelWadah(b))", 'if (b.kunciKarung) delete sisa[b.kunciKarung];', ' · tercatat = bukunya']),
                                ('audit 39b no. 7: panel − / + menyebut karung sisihan / kemasan adukan yang KOSONG (tidak ada karung baru untuknya)', 'baru/js/layar/wadah-panel.js', ["k && (k.bukaKarung || k.habisKhusus) ? 'awas-teks'", "(k && k.habisKhusus ? ' — KOSONG: '"]),
                                ('audit 39b no. 26: deretan panel − / + (Jual & Stok) sepakat dengan 8 slot — slot kosong tidak tampil sebagai karung ±0 kg', 'baru/js/layar/wadah-panel.js', ["L.deretanKarung().filter((k) => !k.no || k.dicatat)"]),
                                ('audit 39b no. 7: panel − / + menyebut karung sisihan / kemasan adukan yang KOSONG (tidak ada karung baru untuknya)', 'baru/js/layar/wadah-panel.js', ["k && (k.bukaKarung || k.habisKhusus) ? 'awas-teks'", "(k && k.habisKhusus ? ' — KOSONG: '", "buka satu kemasan adukan lagi dulu (Stok › karung di belakang › Hasil adukan)", "hit.takar && hit.sumber.some((x) => x.habisKhusus) ? 'Ada karung KOSONG di isian ini"]),
                                ('audit 39b no. 1: lembar & tombol Cek wadah di Jual memakai tanggal tutup', 'baru/js/layar/jual.js', ['WB.wbCekHari(tanggalTutupAktif(s.sekarang || new Date()))']),
                                ('stok.css: Mac 4 kotak sebaris seperti HP + gaya slot kosong garis putus', 'baru/css/stok.css', ['.layar-stok .stok-wadah .petak-wadah { grid-template-columns: repeat(4, minmax(0, 1fr)); }', '.layar-stok .petak.slot.kosong { border-style: dashed;'])]:
        t = open(os.path.join(AKAR, berkas), encoding='utf-8').read(); kurang = [x for x in wajib if x not in t]
        if kurang: g.append('statis 39c · ' + nama + ' → tidak ada: ' + ' | '.join(kurang))
        else: l += 1
    m42 = peta_p42(open(os.path.join(AKAR, 'docs', 'peta-wadah-satu-buku.md'), encoding='utf-8').read())
    if m42: g.extend('statis P42-a · ' + x for x in m42)
    else: l += 1
    ms3 = peta_sbw3(open(os.path.join(AKAR, 'docs', 'peta-wadah-satu-buku.md'), encoding='utf-8').read(), open(os.path.join(AKAR, 'baru', 'js', 'layar', 'stok-catat-logika.js'), encoding='utf-8').read())
    if ms3: g.extend('statis SBW-3 · ' + x for x in ms3)
    else: l += 1
    print('WADAH SATU BUKU PER KOTAK (kotak pasir): %d lulus · %d gagal' % (l, len(g)))
    for x in g: print('   ✗ ' + x)
    p = uji_wadah_bernama.cadangan_toko()
    if not p: print('ASAP DATA TOKO: dilewati — tidak ada _privat/backup-batch-*.json (worktree / CI)')
    if asap:
        if 'jatuh' in asap: g.append('asap data toko JATUH: ' + asap['jatuh']); print('   ✗ ' + g[-1])
        else:
            cetak_asap(os.path.basename(p), asap)
            for x in nilai_asap(asap): g.append('asap data toko: ' + x); print('   ✗ ' + g[-1])
    if p:
        sama, ket = uji_wadah_bernama.asap_global(p)
        print('ASAP GLOBAL (kode main vs cabang, %s): %s — %s' % (os.path.basename(p), 'BYTE-SAMA' if sama else 'BEDA / GAGAL', ket))
        if not sama: g.append('asap global: ' + ket)
    sys.exit(2 if g else 0)
