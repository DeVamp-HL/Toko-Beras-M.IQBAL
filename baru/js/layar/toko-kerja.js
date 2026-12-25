// MEJA UANG & GUDANG BERGAMBAR di tablet (owner 25 Des 2026: "layar bergambar tidak didesain penuh, hanya layar jualan saja") — GAMBAR & KETUKAN.
// Satu halaman satu pertanyaan, sama dengan layar Jualan (toko-jualan.js, yang meminjamkan potongan markup & halaman kabar / yakin). Tidak ada mesin catat baru:
//   isi wadah = susunTakarWadah · barang datang = mtSusunSimpan · bongkar karung = susunSimpanAdukan · bayar utang = susunBayarBon · uang laci = tpSusunLangsung /
//   tpSusunMinta · balikin beras = susunRetur · tutup toko = wbSusunCek + hlSusunKirim · pesan = tpSusunPesan.
// Draf halaman = satu kunci `k` di tj; hilang begitu orangnya kembali ke tiga pintu (belum ada yang tercatat sebelum tombol hijau terakhir).
import { h, mentah } from '../inti/dom.js';
import { RP, ANGKA, hariIniIso } from '../inti/format.js';
import { tulisDokumen, tulisBertahap, cacheMentah } from '../data/toko.js';
import { kunciPelanggan, bakuCaraBayar } from '../mesin/pembantu.js';
import * as L from './jual-logika.js';
import * as J from './toko-jualan-logika.js';
import * as KJ from './toko-kerja-logika.js';
import * as G from './toko-gambar.js';
import * as WB from './wadah-bernama-logika.js';
import * as MT from './masuk-tablet-logika.js';
import * as A from './stok-adukan-logika.js';
import * as B from './bon-logika.js';
import * as TP from './titipan-logika.js';
import * as HL from './tutup-tablet-logika.js';
import * as RT from './retur-logika.js';
import { barisMasukKosong, ukuranKarungPilihan } from './stok-catat-logika.js';
import { tbDaftar } from './tablet-logika.js';
import { ssBatasStaf } from './sistem-logika.js';
import { ntTampil } from './nama-tampil-logika.js';
import { peranKanon, bolehFotoNota } from '../data/akses.js';
import { tombolAkun, hakAkun, hakTabletAkun, bukanOwner, batasHasilAdukan, batasDokumenKirim } from './akses-layar.js';
import { aksiPanelFotoNota } from './foto-nota-panel.js';

const HARGA_JAUH = 15;   // persen beda dari harga terakhir → ditanya "sudah benar?" (harga lamanya tidak disebut: rupiah beli ditutup untuk tablet)
const SEKARUNG = 100000;   // harga yang ditulis ≥ ini = harga sekarung, bukan sekilo
const KARUNG_BANYAK = 100;   // lebih dari ini satu merek ditanya dulu (terbanyak selama ini 32)
const KOMA = { kKiloan: 1, kBalikKilo: 1, kTimbang: 1 };   // papan angka yang boleh berkoma

/** p = potongan milik toko-jualan.js. → { LAYAR, aksi, butuh(nama) (halaman yang butuh draf), koma(nama), dariGudang(W) } */
export function buatTokoKerja(p) {
  const { S, SBN, set, tj, ke, kini, akun, opsi, d, beri, tb, kepala, mundur, utama, kotak, kata, dua, abu, ya, satu, papan, papanHuruf, pintu, lembarUang, isiToko, pilJenis } = p;
  const k = () => tj().k || {};
  /** Ganti isi draf, boleh sekalian pindah halaman. */
  const uk = (isi, layar, lain) => ke(layar || tj().layar, Object.assign({ k: Object.assign({}, k(), isi) }, lain || {}));
  const mulai = (layar, isi, lain) => ke(layar, Object.assign({ k: isi || {}, ketik: '', nama: '' }, lain || {}));
  const waktu = () => L.waktuSekarang(S().sekarang || undefined);
  const iso = () => hariIniIso(kini());
  const siapaTablet = () => { const o = tbDaftar().filter((x) => x.aktif).map((x) => x.nama); const a = akun(); return o.length ? o : a && a.nama ? [a.nama] : []; };
  const belumBoleh = (ke2, isi) => beri({ judul: 'Belum boleh', isi, bawah: 'Yang jaga sekarang belum boleh. Ganti orang dulu, atau kabari owner.', warna: 'merah', lanjut: 'KEMBALI', ke: ke2 });
  /** SATU jalan menulis dari halaman ini. r = hasil mesin { dokumen, hapus } | { tolak }. → true kalau tersimpan; gagal = halaman merah, drafnya tetap ada. */
  async function kirim(r, gagalKe) {
    if (r.tolak) { beri({ judul: 'Belum bisa', isi: 'Belum tercatat', bawah: r.tolak, warna: 'merah', lanjut: 'KEMBALI', ke: gagalKe }); return false; }
    set({ tj: Object.assign({}, tj(), { sibuk: true }) }); let salah = '';
    try { const x = r.kelompok ? await tulisBertahap(r.judulBertahap || 'Catatan tablet', r.kelompok) : await tulisDokumen(r.dokumen || [], r.hapus, { jejakHapus: r.jejakHapus }); if (x && x.gagal) salah = String(x.pesan || 'Ditolak server.'); }
    catch (e) { salah = String((e && e.message) || e); } finally { set({ tj: Object.assign({}, tj(), { sibuk: false }) }); }
    if (salah) { beri({ judul: 'Belum tercatat', isi: 'Catatannya belum masuk', bawah: /permission/i.test(salah) ? 'Server menolak. Kabari owner.' : salah, warna: 'merah', lanjut: 'KEMBALI', ke: gagalKe }); return false; }
    return true;
  }
  const yakin = (tanya) => ke('yakin', { tanya });
  // petak bergambar; w = warna kertas
  const petak = (gambar, a, bawah, aksi, v, w) => tb(h`${mentah(gambar)}<span class="tj-tengah"><b>${a}</b>${bawah ? h`<span>${bawah}</span>` : ''}</span>`, aksi, v, 'tj-polos tj-bergambar', { gaya: w ? '--w: ' + w : '' });
  const petakan = (nama, isi, bawah, atas, banyak) => utama(nama, 'tj-tebak' + (bawah ? '' : ' tj-tanpakaki') + (atas ? ' tj-berjenis' : ''), h`${atas || ''}<div class="tj-calon tj-n${J.tjKisi(banyak || isi.length)}">${isi}</div>${bawah || ''}`);
  /** Daftar panjang: petak + "lagi" di petak terakhir; Mundur dari halaman lanjutan = halaman sebelumnya. */
  // jenisDari diisi → baris pilihan jenis beras di atasnya, diingat per halaman
  const berhalaman = (nama, judul, balik, daftar, muat, tiap, tambahan, kanan, jenisDari) => { const hal = Number(k().hal) || 0; const Z = jenisDari ? J.tjSaring(daftar, jenisDari, (k().jb || {})[nama]) : { pil: [], daftar }; const P = KJ.tkjHalaman(Z.daftar, hal, muat - (tambahan ? 1 : 0));
    const isi = P.isi.map(tiap); if (P.lain) isi.push(petak(G.ikon.lagi, 'Yang lain', P.lain + ' lagi', 'tkHal', hal + 1)); if (tambahan) isi.push(tambahan);
    return h`${kepala(judul, hal ? tb('← Mundur', 'tkHal', hal - 1, '', { k: 'mundur' }) : mundur(balik), kanan || '')}${petakan(nama + '-' + hal, isi, '', Z.pil.length ? pilJenis(Z, 'tkSaringJenis') : '', Z.pil.length ? Z.pil[0][1] + (tambahan ? 1 : 0) : 0)}`; };
  const daftarBaris = (baris) => h`<div class="tj-daftar">${baris}</div>`;
  const barisIsi = (kunci, a, b, buang) => h`<p data-k="db-${kunci}"><b>${a}</b><span>${b}</span>${buang ? tb('Hapus', buang[0], buang[1], 'tj-buang') : ''}</p>`;
  const lembaranBesar = (u, w) => h`<div class="tj-lembaran" style="--w: ${w}">${u}</div>`;
  const warnaLembar = (u) => (J.TJ_LEMBAR.find((x) => x[0] === u) || [0, '#4b5560'])[1];
  const uangKasih = (n) => h`<div class="tj-kasih">${J.tjPecah(n).map(([u, w, x]) => h`<span data-k="kasih-${u}" style="--w: ${w}">${x > 1 ? x + ' × ' : ''}${ANGKA(u)}</span>`)}</div>`;
  const kg = (n) => KJ.tkjKg(n) + ' kilo';

  // ==================== GUDANG · ISI WADAH ====================
  const takarDari = (merk, dari) => (k().baris || []).filter((x) => x.merk === merk && String(x.dari) === String(dari)).reduce((a, x) => a + x.takar, 0);
  /** Karung yang ditawarkan di halaman serok: yang berdiri di belakang wadah ini, campurannya, lalu yang tadi diambil dari gudang / dari tempat lain. */
  function karungSerok() {
    const W = k().W; const buka = KJ.tkjKarungTerbuka(W); const ambil = k().ambil || [];
    const out = buka.filter((x) => x.dekat || ambil.indexOf(x.kunci) >= 0);
    (k().baru || []).forEach((n) => { const g = KJ.tkjKarungGudangUntuk(W).find((x) => x.merk === n); if (g) out.push({ kunci: g.kunci, merk: n, dari: W, nama: n, sisaKg: g.berat, baru: true }); });
    return out.slice(0, 5);
  }
  const hitungSerok = () => L.hitungTakar(k().W, (k().baris || []).filter((x) => x.takar > 0), S());

  // ==================== GUDANG · BARANG DATANG ====================
  const drafMasuk = () => Object.assign(MT.mtDrafKosong(waktu()), { pemasok: k().pemasok || '', baris: k().baris || [], bongkar: String(k().kuli || ''), bayarSupir: String(k().supir || '') });
  const totalMasuk = () => (k().baris || []).reduce((a, b) => a + b.jumlahKarung * b.beratKarung * b.hargaPerKg, 0);

  // ==================== GUDANG · BONGKAR KARUNG ====================
  const kgBahan = () => (k().bahan || []).reduce((a, b) => a + b.kg, 0); const kgHasil = () => (k().hasil || []).reduce((a, x) => a + x.unit * x.ukuran, 0);
  const kgLepas = () => Math.round((kgBahan() - kgHasil()) * 100) / 100;
  const drafAdukan = () => Object.assign(A.drafAdukanKosong(waktu()), { bahan: (k().bahan || []).map((b) => ({ merk: b.merk, kg: String(b.kg).replace('.', ',') })), hasil: (k().hasil || []).map((x) => ({ nama: x.nama, ukuran: String(x.ukuran), unit: String(x.unit), kantongJenis: x.kantong || '', kantongJumlah: x.kantong ? String(x.unit) : '' })),
    batasHasil: batasHasilAdukan(akun()), batasDok: batasDokumenKirim(akun()) });

  // ==================== MEJA · BAYAR UTANG ====================
  const orangUtang = () => B.semuaBon(kini()).filter((o) => o.sisa > 0.5).map((o) => ({ kunci: o.kunci, nama: ntTampil(o.nama), sisa: Math.round(o.sisa) })).sort((a, b) => a.nama.localeCompare(b.nama));
  const orangIni = () => orangUtang().find((o) => o.kunci === k().orang) || null;
  const uangUtang = () => { const o = orangIni(); return k().pas && o ? o.sisa : J.tjJumlahLembar(k().lb); };

  // ==================== MEJA · BALIKIN BERAS ====================
  const drafRetur = () => { const x = k(); return Object.assign({}, S(), RT.returAwal(), { rtNotaId: x.nota, rtKondisi: x.dibuka ? 'tidak_utuh' : x.kondisi || null, rtPerKg: !!x.dibuka, rtPenyelesaian: x.tukar ? 'tukar' : 'refund', rtAlasan: x.alasan || '', ketik: String(x.jumlah || '').replace('.', ',') }); };
  const notaRetur = () => { const n = RT.notaDitunjuk(drafRetur()); return n && !n.hilang && n.d.ok ? n : null; };

  // ==================== MEJA · TUTUP TOKO ====================
  const hitungLaci = () => HL.hlHitung({ lembar: k().lembar || {}, receh: String(k().receh || ''), timbang: k().timbang || {}, amankan: k().amankan || '' }, kini());
  const cekBelum = () => { const C = WB.wbCekHari(hitungLaci().iso); return C.daftar.filter((x) => x.aktif && !x.dicek); };
  const sesudahHitung = (i) => { const T = hitungLaci().timbang; const n = Number(i) || 0; if (n < T.length) return uk({ ti: n }, 'kTimbang', { ketik: '' }); return cekBelum().length ? uk({ beda: {} }, 'kCek') : uk({}, 'kLaci'); };

  const hariNota = () => (k().kemarin ? KJ.tkjKemarin(kini()) : iso());
  const notaIni = () => KJ.tkjNotaHari(k().tgl || iso()).find((n) => n.kunci === k().nota) || null;
  const tunggu = () => TP.tpMilikSaya(akun(), iso(), 7, { lihatBeli: hakTabletAkun(akun(), 'hargaBeli') }).filter((b) => !b.pesan);

  // ==================== JAWABAN OWNER (uang laci & batal nota) ====================
  const KUNCI_DIBUKA = 'miqbal_toko_jawaban_dibuka_v1'; let _dibuka = null;
  const dibuka = () => { if (_dibuka) return _dibuka; try { _dibuka = JSON.parse(localStorage.getItem(KUNCI_DIBUKA) || '[]'); } catch (e) { _dibuka = []; } if (!Array.isArray(_dibuka)) _dibuka = []; return _dibuka; };
  /** Diingat perangkat: sesudah tablet dimuat ulang, uang yang sudah diambil tidak terbaca seperti jawaban baru. */
  const tandaiDibuka = (id) => { if (dibuka().indexOf(id) >= 0) return; _dibuka = dibuka().concat([id]).slice(-80); try { localStorage.setItem(KUNCI_DIBUKA, JSON.stringify(_dibuka)); } catch (e) { /* perangkat menolak: ingatan layar ini saja */ } };
  function tanyaan() {
    const mentahnya = {}; cacheMentah('persetujuan').forEach((m) => { mentahnya[String(m.id)] = m; }); const uid = String((akun() || {}).uid || ''); const batas = KJ.tkjMundur(kini(), 7);
    const uang = tunggu().map((b) => Object.assign({}, b, { sebut: (b.teks || b.namaJenis) + (b.nama && b.jenis === 'kasbon' ? ' ' + b.nama : ''), izin: (mentahnya[b.id] || {}).tungguIzin === true }));
    const nota = Object.keys(mentahnya).map((id) => mentahnya[id]).filter((m) => m.tindakan === 'batalNota' && uid && String(m.mintaUid || '') === uid && String(m.tanggal || '') >= batas).map((m) => ({ id: String(m.id), nota: true, izin: true, sebut: 'Batal ' + (String(m.teks || '').replace(/^Minta batalkan nota: /, '').split(' · ')[0] || 'nota'), nominal: 0, tanggal: String(m.tanggal || ''), jam: String(m.jam || ''), status: m.status || 'menunggu', alasan: String(m.alasanTolak || ''), pada: m.pada }));
    return uang.concat(nota).map((b) => Object.assign(b, { sudahDibuka: b.status !== 'menunggu' && dibuka().indexOf(b.id) >= 0 })).sort((a, b) => (b.tanggal + b.jam).localeCompare(a.tanggal + a.jam));
  }
  /** Tombol di kepala Jualan & Meja uang: hanya ada selama ada yang ditanyakan (menunggu) atau jawaban yang belum dibuka. */
  const tandaJawab = () => { const D = tanyaan().filter((b) => b.izin && !b.dalamBatas && !b.sudahDibuka); const j = D.filter((b) => b.status === 'disetujui' || b.status === 'ditolak').length; const n = D.filter((b) => b.status === 'menunggu').length; return j || n ? tb(j ? 'Jawaban owner' : 'Tunggu owner (' + n + ')', 'tkBukaJawab', '', j ? 'tj-jawab' : 'tj-nunggu', { k: 'tanda-jawab' }) : ''; };

  const LAYAR = {
    // ---------- isi wadah
    kSerok: () => { const W = k().W; const H = hitungSerok(); const P = karungSerok(); const isi = H.isiBaru === null ? 0 : H.isiBaru / H.penuhKg; const penuh = H.isiBaru !== null && H.isiBaru + H.takarKg > H.puncakKg;
      return h`${kepala('Isi wadah ' + W, mundur(k().dariJual ? 'beras' : 'gudang'))}${utama('kSerok', 'tj-uang tj-serok', h`<div class="tj-kiri"><h2>${P.length ? 'Tiap 1 serok, ketuk karungnya 1 kali' : 'Belum ada karung terbuka untuk wadah ini'}</h2><div class="tj-karungan">${P.map((x) => { const n = takarDari(x.merk, x.dari); const habis = !KJ.tkjMasihAda(x.sisaKg, n, H.takarKg);
          return tb(h`${mentah(G.karungBuka(x.nama, ''))}${n ? h`<i data-k="n-${x.kunci}-${n}" class="tj-baru">${n}</i>` : ''}<span>${habis ? 'habis' : x.baru ? 'karung baru' : 'sisa ' + kg(Math.max(0, x.sisaKg - n * H.takarKg))}</span>`, 'tkSerok', x.kunci, habis ? 'tj-kosong' : '', { k: 'ks-' + x.kunci }); })}${tb(h`${mentah(G.pilihan.tambah)}<span>Ambil karung lain</span>`, 'tkKe', 'kKarung', 'tj-lagi')}</div>
          <div class="tj-dua">${tb('Salah, kurangi 1', 'tkSerokKurang')}${tb('Ulang dari 0', 'tkSerokUlang')}</div></div>
        <div class="tj-kanan"><div class="tj-pilihan">${mentah(G.kotakBelah(W, isi, H.takar ? H.takar + ' serok' : ''))}${H.takar ? h`<div data-k="tuang-${H.takar}">${mentah(G.tuang(W))}</div>` : ''}</div>${penuh ? h`<div class="tj-pesan tj-awas" data-k="penuh">Wadahnya sudah penuh.</div>` : ''}
          ${ya(tj().sibuk ? 'MENCATAT…' : 'SELESAI', 'tkSerokSelesai', '', !H.takar)}</div>`)}`; },
    kKarung: () => { const W = k().W; const ada = {}; karungSerok().forEach((x) => { ada[x.kunci] = 1; });
      const D = KJ.tkjKarungTerbuka(W).filter((x) => !ada[x.kunci]).map((x) => ({ kunci: x.kunci, nama: x.nama, ket: 'terbuka, ' + kg(x.sisaKg), buka: 1 })).concat(KJ.tkjKarungGudangUntuk(W).filter((x) => !ada[x.kunci]).map((x) => ({ kunci: x.kunci, nama: x.nama, berat: x.berat, ket: 'gudang, ' + x.karung + ' karung' })));
      if (!D.length) return h`${kepala('Karung lain', mundur('kSerok'))}${utama('kKarung0', 'tj-beres', h`${kotak('merah', 'Tidak ada karung lain di gudang', '', kata('Kalau karungnya baru datang, catat dulu di Barang datang.'))}${satu(ya('KEMBALI', 'tjKe', 'kSerok'))}`)}`;
      return berhalaman('kKarung', 'Ambil dari karung apa?', 'kSerok', D, 12, (x) => petak(x.buka ? G.karungBuka(x.nama, '') : G.satuKarung(x.nama, x.berat), x.nama, x.ket, 'tkPilihKarung', x.kunci), null, '', (x) => J.tjJenisNama(x.nama)); },

    // ---------- barang datang
    kPemasok: () => berhalaman('kPemasok', 'Barang dari siapa?', 'gudang', KJ.tkjPemasok(), 6, (n) => petak(G.trukWarna(KJ.tkjPemasok().indexOf(n)), n, '', 'tkPemasok', n), petak(G.pilihan.lain, 'Orang lain', 'Tulis namanya', 'tkTulis', 'pemasok')),
    kMerek: () => berhalaman('kMerek', 'Karung apa?', (k().baris || []).length ? 'kDatang' : 'kPemasok', KJ.tkjMerekPemasok(k().pemasok).slice(0, 32), 12,   /* tiga halaman; yang lebih lama ditulis lewat "Merek lain" (ejaan lama dikenali) */ (n) => petak(G.satuKarung(n, ''), n, '', 'tkMerek', n), petak(G.pilihan.lain, 'Merek lain', 'Tulis namanya', 'tkTulis', 'merek'), '', J.tjJenisNama),
    kBerat: () => h`${kepala(k().merk + ': sekarung berapa kilo?', mundur('kMerek'))}${petakan('kBerat', ukuranKarungPilihan().slice(0, 6).map((u) => petak(G.karungUkuran(k().merk, u), String(u).replace('.', ',') + ' kilo', '', 'tkBerat', u)))}`,
    kBanyak: () => h`${kepala('Berapa karung?', mundur('kBerat'))}${papan('kBanyak', k().merk + ' ' + String(k().berat).replace('.', ',') + ' kilo', (tj().ketik || '0') + ' karung', '', 'tkBanyak', J.tjNilai(tj().ketik) > 0)}`,
    kHarga: () => h`${kepala('Harga sekilo di nota berapa?', mundur('kBanyak'))}${papan('kHarga', k().banyak + ' karung ' + k().merk + '. Lihat nota supirnya.', RP(J.tjNilai(tj().ketik)), '00', 'tkHarga', J.tjNilai(tj().ketik) > 0)}`,
    kDatang: () => { const b = k().baris || []; const luar = [k().kuli ? 'Kuli ' + RP(k().kuli) : '', k().supir ? 'Supir ' + RP(k().supir) : ''].filter(Boolean).join(' · ');
      return h`${kepala('Barang dari ' + k().pemasok, tb('Batal', 'tkBuangKerja', 'gudang', '', { k: 'mundur' }), b.length ? h`${tb(k().kuli ? 'Ganti upah kuli' : 'Bayar kuli', 'tkUangDatang', 'kuli')}${tb(k().supir ? 'Ganti uang supir' : 'Bayar supir', 'tkUangDatang', 'supir')}` : '')}${utama('kDatang', 'tj-beres', h`${daftarBaris(h`${b.map((x, i) => barisIsi(i, x.jumlahKarung + ' karung ' + x.merk + ' ' + String(x.beratKarung).replace('.', ',') + ' kilo', RP(x.jumlahKarung * x.beratKarung * x.hargaPerKg), ['tkBuangBaris', i]))}<p class="tj-jumlahkan" data-k="db-jumlah"><b>Semuanya</b><span>${RP(totalMasuk())}</span></p>${luar ? h`<p data-k="db-luar"><b>Uang dari laci</b><span>${luar}</span></p>` : ''}`)}${dua(abu('+ Karung lain', 'tkKe', 'kMerek'), ya(tj().sibuk ? 'MENCATAT…' : 'SELESAI, CATAT', 'tkDatangSimpan', '', !b.length))}`)}`; },
    kUangDatang: () => h`${kepala(k().uangBuat === 'kuli' ? 'Kuli dibayar berapa?' : 'Supir dibayar berapa?', mundur('kDatang'))}${papan('kUangDatang', 'Uangnya diambil dari laci. Owner dikabari.', RP(J.tjNilai(tj().ketik)), '000', 'tkUangDatangJadi', true)}`,
    kFoto: () => { const F = S().fn && String(S().fn.id) === String(k().foto) ? S().fn : {}; const n = (F.daftar || []).length;
      return h`${kepala('Foto notanya')}${utama('kFoto', 'tj-beres', h`${kotak(n ? 'hijau' : 'biru', F.proses ? 'Menyimpan foto…' : n ? n + ' foto tersimpan' : 'Taruh notanya di meja yang terang', '', kata(n ? 'Nota dua lembar? Foto lagi.' : 'Semua tulisannya harus kelihatan.'))}<input id="fnKamera" type="file" accept="image/*" capture="environment" data-fn-pilih="kamera" hidden>
        <div class="tj-dua">${tb(n ? 'Foto lagi' : 'Lewati', n ? 'tkFoto' : 'tkSelesai', n ? k().foto : 'gudang', 'tj-tombol2')}${n ? ya('SELESAI', 'tkSelesai', 'gudang') : ya('AMBIL FOTO', 'tkFoto', k().foto)}</div>`)}`; },

    // ---------- bongkar karung
    kBahan: () => { const D = KJ.tkjBahan(); if (!D.length) return h`${kepala('Bongkar karung', mundur('gudang'))}${utama('kBahan0', 'tj-beres', h`${kotak('merah', 'Tidak ada karung di gudang', '', kata('Catat dulu barang yang datang.'))}${satu(ya('KEMBALI', 'tjKe', 'gudang'))}`)}`;
      return berhalaman('kBahan', 'Bongkar karung apa?', (k().bahan || []).length ? 'kAduk' : 'gudang', D, 12, (x) => { const n = KJ.tkjNamaBuku(x.merk); return petak(n.buka ? G.karungBuka(n.nama, '') : G.satuKarung(x.merk, L.beratKarungBuka(x.merk)), n.nama, (n.buka ? 'terbuka, ' : 'ada ') + kg(x.sisaKg), 'tkBahan', x.merk); }, null, '', (x) => J.tjJenisNama(x.merk)); },
    kPakai: () => { const b = KJ.tkjBahan().find((x) => x.merk === k().merk) || { sisaKg: 0 }; const berat = L.beratKarungBuka(k().merk); const n0 = KJ.tkjNamaBuku(k().merk);
      if (n0.buka) return h`${kepala('Dibongkar berapa?', mundur('kBahan'))}${petakan('kPakai', [petak(G.karungBuka(n0.nama, ''), 'Semuanya', kg(b.sisaKg), 'tkPakai', b.sisaKg), petak(G.pilihan.timbangan, 'Ditimbang', 'Tulis kilonya', 'tkKe', 'kKiloan')])}`;   // karung terbuka: isinya tidak genap satu karung
      const P = [0.5, 1, 2, 3, 4].filter((n) => n * berat <= b.sisaKg + 0.004);
      return h`${kepala('Dibongkar berapa karung?', mundur('kBahan'))}${petakan('kPakai', P.map((n) => petak(n === 0.5 ? G.karungBuka(k().merk, '½') : G.karungUkuran(k().merk, berat), J.tjTeksJumlah(n) + ' karung', kg(n * berat), 'tkPakai', n * berat)).concat([petak(G.pilihan.timbangan, 'Ditimbang', 'Tulis kilonya', 'tkKe', 'kKiloan')]))}`; },
    kKiloan: () => h`${kepala('Dibongkar berapa kilo?', mundur('kPakai'))}${papan('kKiloan', KJ.tkjSebutBuku(k().merk), (tj().ketik || '0') + ' kilo', ',', 'tkPakai', J.tjNilai(tj().ketik) > 0)}`,
    kNamaJadi: () => berhalaman('kNamaJadi', 'Mau jadi bungkus apa?', (k().hasil || []).length ? 'kAduk' : 'kBahan', KJ.tkjNamaHasil(), 12, (n) => petak(G.bungkusNama(n), n, '', 'tkNamaJadi', n), petak(G.pilihan.lain, 'Nama lain', 'Tulis namanya', 'tkTulis', 'hasil'), '', J.tjJenisNama),
    kUkuran: () => h`${kepala(k().nama + ': sebungkus berapa kilo?', mundur('kNamaJadi'))}${petakan('kUkuran', A.ukuranHasilPilihan('').slice(0, 6).map((u) => petak(G.bungkusUkuran(k().nama, u), String(u).replace('.', ',') + ' kilo', '', 'tkUkuran', u)))}`,
    kUnit: () => { const P = KJ.tkjJadi(kgLepas(), k().ukuran); return h`${kepala('Jadi berapa bungkus?', mundur('kUkuran'))}${petakan('kUnit', P.map((n) => petak(G.banyakBungkus(k().nama, n), n + ' bungkus', kg(n * k().ukuran), 'tkUnit', n)).concat([petak(G.pilihan.lain, 'Jumlah lain', 'Tulis jumlahnya', 'tkKe', 'kUnitLain')]))}`; },
    kUnitLain: () => h`${kepala('Jadi berapa bungkus?', mundur('kUnit'))}${papan('kUnitLain', k().nama + ' ' + String(k().ukuran).replace('.', ',') + ' kilo', (tj().ketik || '0') + ' bungkus', '', 'tkUnit', J.tjNilai(tj().ketik) > 0)}`,
    kKantong: () => berhalaman('kKantong', 'Pakai kantong apa?', 'kUnit', KJ.tkjKantong(k().nama, k().ukuran), 12, (x) => petak(G.kantongKosong(x.nama, k().ukuran), x.nama, (x.biasa ? 'biasanya ini · ' : '') + 'ada ' + ANGKA(Math.max(0, x.sisaPcs)), 'tkKantong', x.jenis), petak(G.pilihan.tanpaKantong, 'Tanpa kantong', '', 'tkKantong', '-')),
    kAduk: () => { const bh = k().bahan || []; const hs = k().hasil || []; const lepas = kgLepas();
      return h`${kepala('Sudah benar?', tb('Batal', 'tkBuangKerja', 'gudang', '', { k: 'mundur' }), tb('+ Karung lain', 'tkKe', 'kBahan'))}${utama('kAduk', 'tj-beres', h`${daftarBaris(h`${bh.map((x, i) => barisIsi('b' + i, 'Karung ' + KJ.tkjSebutBuku(x.merk), kg(x.kg), ['tkBuangBahan', i]))}${hs.map((x, i) => barisIsi('h' + i, x.unit + ' bungkus ' + x.nama + ' ' + String(x.ukuran).replace('.', ',') + ' kilo', x.kantong ? 'kantong ' + x.kantongNama : 'tanpa kantong', ['tkBuangHasil', i]))}${Math.abs(lepas) > 0.004 ? h`<p class="tj-jumlahkan" data-k="db-lepas"><b>${lepas > 0 ? 'Belum dibungkus' : 'Kelebihan'}</b><span>${kg(Math.abs(lepas))}</span></p>` : ''}`)}${dua(abu('+ Bungkus lain', 'tkKe', 'kNamaJadi'), ya(tj().sibuk ? 'MENCATAT…' : 'SELESAI, CATAT', 'tkAdukSimpan', '', !bh.length || !hs.length))}`)}`; },

    kSisa: () => { const n = kgLepas(); return h`${kepala('Masih ada beras sisa', mundur('kAduk'))}${utama('kSisa', 'tj-beres', h`${kotak('biru', 'Belum dibungkus', kg(n), kata('Sisanya dibungkus lagi, atau dimasukkan lagi ke karungnya?'))}${dua(abu('+ Bungkus lain', 'tkKe', 'kNamaJadi'), ya('MASUK KARUNG LAGI', 'tkSisaBalik'))}`)}`; },

    // ---------- bayar utang
    kUtang: () => { const D = orangUtang(); if (!D.length) return h`${kepala('Bayar utang', mundur('meja'))}${utama('kUtang0', 'tj-beres', h`${kotak('hijau', 'Tidak ada yang punya utang', '')}${satu(ya('KEMBALI', 'tjKe', 'meja'))}`)}`;
      return berhalaman('kUtang', 'Siapa yang bayar utang?', 'meja', D, 12, (o) => tb(h`<span class="tj-tengah"><em style="--w: ${p.warnaOrang(o.kunci)}">${J.tjInisial(o.nama)}</em><b>${o.nama}</b><span>${RP(o.sisa)}</span></span>`, 'tkOrang', o.kunci, 'tj-polos tj-muka')); },
    kBayar: () => { const o = orangIni(); if (!o) return LAYAR.kUtang(); const n = uangUtang(); const sisa = o.sisa - n;
      return h`${kepala(o.nama + ' bayar berapa?', mundur('kUtang'))}${utama('kBayar', 'tj-uang', h`<div class="tj-kiri">${lembarUang(k().pas ? {} : k().lb || {}, 'tkUang')}<div class="tj-dua">${tb('Lunas, uangnya pas', 'tkLunas')}${tb('Hapus uang', 'tkHapusUang')}${tb('QRIS', 'tkKe', 'kQris')}</div></div>
        <div class="tj-kanan"><div class="tj-struk" data-k="struk-utang"><ul><li>${o.nama}</li><li>Dibayar ${RP(n)}</li></ul><p>Utang <b>${RP(o.sisa)}</b></p></div><div class="tj-balik ${sisa > 0 ? 'tj-kurang' : ''}"><span>${sisa > 0 ? 'Sisa utang nanti' : 'Kembalian'}</span><b>${RP(Math.abs(sisa))}</b></div>
          ${ya(tj().sibuk ? 'MENCATAT…' : 'SELESAI', 'tkBayar', 'Tunai', !(n > 0))}</div>`)}`; },
    kQris: () => { const o = orangIni(); if (!o) return LAYAR.kUtang(); const n = Math.min(o.sisa, uangUtang() || o.sisa);
      return h`${kepala('Bayar pakai HP', mundur('kBayar'))}${utama('kQris', 'tj-beres', h`${kotak('biru', 'Lihat HP ' + o.nama, RP(n), kata(uangUtang() ? 'Sudah ada tulisan BERHASIL? Angkanya sama?' : 'Ini lunas semua. Kalau bayar sebagian, mundur dan ketuk uangnya dulu.'))}${dua(abu('Belum, tunggu', 'tjKe', 'kBayar'), ya(tj().sibuk ? 'MENCATAT…' : 'SUDAH BERHASIL', 'tkBayar', 'QRIS'))}`)}`; },
    kLunas: () => { const H = k().jadi || {}; return h`${kepala('Sudah tercatat')}${utama('kLunas', 'tj-beres', h`${kotak(H.sisa > 0 ? 'biru' : 'hijau', H.sisa > 0 ? 'Sisa utang ' + H.nama : H.nama + ' sudah LUNAS', H.sisa > 0 ? RP(H.sisa) : RP(H.n), H.kembali > 0 ? h`${kata('Kasih kembalian ' + RP(H.kembali) + ':')}${uangKasih(H.kembali)}` : kata('Dibayar ' + RP(H.n) + '.'))}${dua(abu('Cetak bukti', 'tkBukti'), ya('SELESAI', 'tkSelesai', 'meja'))}`)}`; },

    // ---------- uang laci
    kBuat: () => h`${kepala('Uangnya buat apa?', mundur('meja'))}${petakan('kBuat', KJ.TKJ_BUAT.map(([id, a, g]) => petak(g === 'truk' ? G.benda.truk : G.pilihan[g], a, '', 'tkBuat', id)).concat([petak(G.pilihan.jawaban, 'Jawaban owner', '', 'tkKe', 'kJawab')]))}`,
    kSiapa: () => h`${kepala('Siapa yang ambil?', mundur('kBuat'))}${petakan('kSiapa', siapaTablet().slice(0, 12).map((n, i) => petak(G.orang(i), n, '', 'tkSiapa', n)))}`,
    kPemasokBon: () => berhalaman('kPemasokBon', 'Bayar pemasok yang mana?', 'kBuat', KJ.tkjPemasok(), 6, (n) => petak(G.trukWarna(KJ.tkjPemasok().indexOf(n)), n, '', 'tkSiapa', n)),
    kAmbil: () => h`${kepala('Ambil berapa?', mundur(k().balik || 'kBuat'))}${papan('kAmbil', k().judul + (k().siapa ? ' · ' + k().siapa : ''), RP(J.tjNilai(tj().ketik)), '000', 'tkAmbil', J.tjNilai(tj().ketik) > 0)}`,
    kLewat: () => { const x = k(); return h`${kepala('Harus tanya owner', mundur('kAmbil'))}${utama('kLewat', 'tj-beres', h`${kotak('merah', 'Lewat batas', RP(x.n), kata((x.boleh > 0 ? 'Tanpa tanya, sekarang cuma boleh ' + RP(x.boleh) + '.' : 'Batas hari ini sudah habis.') + ' Uangnya jangan diambil dulu.'))}${dua(x.boleh > 0 ? abu('Ambil ' + RP(x.boleh) + ' saja', 'tkAmbilSisa') : abu('Tidak jadi', 'tjKe', 'meja'), ya(tj().sibuk ? 'MENGIRIM…' : 'TANYA OWNER', 'tkAmbilTanya'))}`)}`; },
    kJawab: () => { const D = tanyaan(); const R = { menunggu: ['Belum dijawab', '#ffe08a'], disetujui: ['Owner bilang BOLEH', '#a9dfb6'], ditolak: ['Owner bilang TIDAK', '#ffb9af'] };
      if (!D.length) return h`${kepala('Jawaban owner', mundur('meja'))}${utama('kJawab0', 'tj-beres', h`${kotak('biru', 'Belum ada pertanyaan ke owner', '')}${satu(ya('KEMBALI', 'tjKe', 'meja'))}`)}`;
      return berhalaman('kJawab', 'Jawaban owner', 'meja', D, 9, (b) => { const [t, w] = b.dalamBatas ? ['Sudah tercatat', '#fffdf8'] : R[b.status] || ['', '#fffdf8']; return tb(h`<span class="tj-tengah"><span>${(b.tanggal === iso() ? 'jam ' : b.tanggal.slice(8) + '/' + b.tanggal.slice(5, 7) + ' ') + b.jam.replace(':', '.')}</span><b>${b.sebut}${b.nominal ? ' ' + RP(b.nominal) : ''}</b><span>${t}${b.sudahDibuka ? ' · sudah dibuka' : ''}</span></span>`, 'tkJawab', b.id, 'tj-polos', { gaya: '--w: ' + w }); }); },

    // ---------- nota tadi
    kNota: () => { const D = KJ.tkjNotaHari(hariNota()); const hal = Number(k().hal) || 0; const P = KJ.tkjHalaman(D, hal, 9); const kiri = hal ? tb('← Mundur', 'tkHal', hal - 1, '', { k: 'mundur' }) : mundur('meja'); const kanan = tb(k().kemarin ? 'Hari ini →' : '← Kemarin', 'tkGantiHari');
      const isi = P.isi.map((n) => tb(h`<span class="tj-tengah"><span>jam ${n.jam.replace(':', '.')}${n.nama ? ' · ' + ntTampil(n.nama) : ''}</span><b>${n.baris[0].teks}${n.baris.length > 1 ? ' + ' + (n.baris.length - 1) + ' lagi' : ''}</b><span>${RP(n.total)}${n.cara === 'Tunai' ? '' : n.cara === 'Kredit' ? ' · utang' : ' · ' + n.cara}</span></span>`, 'tkNota', n.kunci, 'tj-polos tj-nota')).concat(P.lain ? [petak(G.ikon.lagi, 'Yang lebih tadi', P.lain + ' nota lagi', 'tkHal', hal + 1)] : []);
      return h`${kepala(k().kemarin ? 'Nota kemarin' : 'Nota hari ini', kiri, kanan)}${D.length ? petakan('kNota-' + hal + (k().kemarin ? 'k' : ''), isi) : utama('kNota0', 'tj-beres', h`${kotak('biru', 'Belum ada nota ' + (k().kemarin ? 'kemarin' : 'hari ini'), '')}${satu(ya('KEMBALI', 'tjKe', 'meja'))}`)}`; },
    kNotaIni: () => { const n = notaIni(); if (!n) return LAYAR.kNota(); const balik = n.baris.some((b) => b.jenis === 'karung' || b.jenis === 'kemasan');
      return h`${kepala('Nota jam ' + n.jam.replace(':', '.'), mundur('kNota'))}${utama('kNotaIni', 'tj-uang tj-notaini', h`<div class="tj-calon tj-n${balik ? 3 : 2}">${petak(G.benda.nota, 'Cetak struk', '', 'tkCetak', '')}${balik ? petak(G.benda.balik, 'Balikin beras', '', 'tkBalikNota', '') : ''}${petak(G.pilihan.batal, 'Batalkan nota', '', 'tkBatal', '')}</div>
        <div class="tj-kanan"><div class="tj-struk tj-strukpanjang" data-k="struk-nota"><ul>${n.baris.map((b) => h`<li data-k="bn-${b.id}">${b.teks}</li>`)}${n.nama ? h`<li data-k="bn-nama">Pembeli: ${ntTampil(n.nama)}</li>` : ''}<li data-k="bn-cara">${n.cara === 'Kredit' ? 'Utang' : 'Bayar ' + n.cara}</li></ul><p>Harga <b>${RP(n.total)}</b></p></div></div>`)}`; },

    // ---------- balikin beras
    kBalik: () => { const D = RT.daftarNotaRetur({ sekarang: kini(), rtCari: k().cari || '' }).filter((x) => !k().dari || k().dari.indexOf(x.id) >= 0); const H = iso(); const Km = KJ.tkjKemarin(kini());
      if (!D.length) return h`${kepala('Balikin beras', mundur('meja'))}${utama('kBalik0', 'tj-beres', h`${kotak('merah', 'Notanya tidak ketemu', '', kata('Yang bisa dibalikin cuma karung dan bungkusan, paling lama 60 hari.'))}${k().cari ? dua(abu('Kembali', 'tjKe', 'meja'), ya('CARI LAGI', 'tkTulis', 'cari')) : satu(ya('KEMBALI', 'tjKe', 'meja'))}`)}`;
      return berhalaman('kBalik', 'Beras dari nota yang mana?', k().dari ? 'kNotaIni' : 'meja', D, 9, (x) => tb(h`<span class="tj-tengah"><span>${x.tanggal === H ? 'jam' : x.tanggal === Km ? 'kemarin' : x.tanggal.slice(8) + '/' + x.tanggal.slice(5, 7)} ${String(x.jam).slice(0, 5).replace(':', '.')}${x.nama ? ' · ' + ntTampil(x.nama) : ''}</span><b>${KJ.tkjBarang(x.teks)}</b><span>${x.bisa ? RP(x.hargaTotal) + (x.cara === 'Kredit' ? ' · utang' : '') : 'tidak bisa dibalikin'}</span></span>`, 'tkBalik', x.id, 'tj-polos tj-nota' + (x.bisa ? '' : ' tj-kosong')), null, k().dari ? '' : tb(k().cari ? 'Semua nota' : 'Cari', k().cari ? 'tkMeja' : 'tkTulis', k().cari ? 'balikin' : 'cari')); },
    kDibuka: () => h`${kepala('Bungkusnya sudah dibuka?', mundur('kBalik'))}${petakan('kDibuka', [petak(G.pilihan.rapat, 'Belum', 'Masih rapat', 'tkDibuka', '', '#c5eccd'), petak(G.pilihan.dibuka, 'Sudah', 'Harus ditimbang', 'tkDibuka', '1', '#ffd6ad')])}`,
    kBalikBanyak: () => { const n = notaRetur(); if (!n) return LAYAR.kBalik(); const kar = n.d.satuan !== 'unit'; const nk = Number(n.t.jumlahKarung) || 1; const per = kar ? (Number(n.t.totalKg) || 0) / nk : 1; const semua = n.d.sisa;
      const P = kar ? [1, 2, 3, 4].map((x) => [x * per, x + ' karung', kg(x * per)]).filter((x) => x[0] < semua - 0.004).concat([[semua, 'Semuanya', kg(semua)]]) : [1, 2, 3, 4, 5].filter((x) => x < semua).map((x) => [x, x + ' bungkus', '']).concat([[semua, semua === 1 ? '1 bungkus' : 'Semuanya', semua === 1 ? '' : semua + ' bungkus']]);
      const gb = (x) => (kar ? (x < (Number(n.t.beratKarungAcuan) || 50) * 0.9 ? G.karungBuka(n.t.merkSumber, KJ.tkjKg(x)) : G.karungUkuran(n.t.merkSumber, n.t.beratKarungAcuan || 50)) : G.banyakBungkus(n.t.namaProduk, x));
      return h`${kepala('Yang dibalikin berapa?', mundur(kar ? 'kBalik' : 'kDibuka'))}${petakan('kBalikBanyak', P.slice(-5).map(([v, a, b]) => petak(gb(v), a, b, 'tkBalikBanyak', v)).concat(kar ? [petak(G.pilihan.timbangan, 'Ditimbang', 'Tulis kilonya', 'tkKe', 'kBalikKilo')] : []))}`; },
    kBalikKilo: () => { const n = notaRetur(); if (!n) return LAYAR.kBalik(); return h`${kepala('Timbang. Berapa kilo?', mundur(k().dibuka ? 'kDibuka' : 'kBalikBanyak'))}${papan('kBalikKilo', KJ.tkjBarang(n.teks), (tj().ketik || '0') + ' kilo', ',', 'tkBalikBanyak', J.tjNilai(tj().ketik) > 0)}`; },
    kKenapa: () => h`${kepala('Kenapa dibalikin?', mundur(k().dibuka ? 'kBalikKilo' : 'kBalikBanyak'))}${petakan('kKenapa', KJ.TKJ_ALASAN.map(([v, a, g]) => petak(G.pilihan[g], a, '', 'tkKenapa', v)))}`,
    kBagus: () => h`${kepala('Berasnya masih bagus?', mundur('kKenapa'))}${petakan('kBagus', [petak(G.pilihan.bagus, 'Masih bagus', 'Boleh dijual lagi', 'tkBagus', 'utuh', '#c5eccd'), petak(G.pilihan.jelek, 'Jelek atau ragu', 'Taruh terpisah', 'tkBagus', 'tidak_utuh', '#ffc9c2')])}`,
    kMau: () => { const n = notaRetur(); if (!n) return LAYAR.kBalik(); const u = RT.uangKembaliBulat(n.nilai); return h`${kepala('Pembeli mau apa?', mundur(k().dibuka ? 'kKenapa' : 'kBagus'))}${petakan('kMau', [petak(G.pilihan.uangBalik, 'Uangnya balik', RP(u), 'tkMau', 'uang', '#c5eccd'), petak(G.pilihan.tukar, 'Tukar beras lain', 'Dipotong ' + RP(n.nilai), 'tkMau', 'tukar', '#bcdcff')])}`; },
    kKasih: () => { const n = notaRetur(); if (!n) return LAYAR.kBalik(); const bon = !!n.bon; const u = bon ? n.nilai : RT.uangKembaliBulat(n.nilai); const taruh = k().dibuka || k().kondisi === 'tidak_utuh' ? 'Berasnya taruh TERPISAH, jangan dijual dulu.' : 'Berasnya taruh lagi di tempatnya.';
      return h`${kepala(bon ? 'Utangnya dikurangi' : 'Kasih uang ke pembeli', mundur(bon ? (k().dibuka ? 'kKenapa' : 'kBagus') : 'kMau'))}${utama('kKasih', 'tj-beres', h`${kotak('biru', bon ? 'Utang ' + ntTampil(n.bon.nama) + ' dikurangi' : 'Ambil dari laci', RP(u), h`${bon ? kata('Tidak ada uang yang dikasih.') : uangKasih(u)}${kata(taruh)}`)}${satu(ya(tj().sibuk ? 'MENCATAT…' : bon ? 'YA, KURANGI UTANGNYA' : 'UANGNYA SUDAH DIKASIH', 'tkBalikJadi'))}`)}`; },

    // ---------- kabari owner
    kKabari: () => h`${kepala('Mau bilang apa ke owner?', mundur('meja'))}${petakan('kKabari', KJ.TKJ_KABAR.map(([a, g]) => petak(g === 'truk' ? G.benda.truk : G.pilihan[g], a, '', 'tkKabar', a)).concat([h`<button type="button" class="tj-polos tj-bergambar" data-lonceng="obrolan" data-k="tk-tulis-sendiri">${mentah(G.benda.hp)}<span class="tj-tengah"><b>Tulis & baca pesan</b></span></button>`]))}`,

    // ---------- pintu ke layar lama (tugas harian, pesanan, antar, setelan printer: belum punya halaman bergambar)
    kLain: () => h`${kepala('Kerjaan lain', mundur('meja'))}${petakan('kLain', [petak(G.pilihan.jawaban, 'Tugas hari ini', '', 'tkLama', 'tugas'), petak(G.ikon.jual, 'Layar jualan lama', 'Pesanan, antar, printer', 'tkLama', 'jual'), petak(G.ikon.gudang, 'Layar stok lama', 'Cocokkan, tugas gudang', 'tkLama', 'stok')])}`,

    // ---------- tutup toko
    kHitung: () => { const H = hitungLaci(); const i = Number(k().i) || 0; const n = H.pecahan.length; const koin = i >= n; const u = koin ? 0 : H.pecahan[i].p; const v = J.tjNilai(tj().ketik);
      return h`${kepala(koin ? 'Uang koin semuanya berapa rupiah?' : 'Ada berapa lembar?', i ? tb('← Mundur', 'tkHitungMundur', '', '', { k: 'mundur' }) : mundur('meja'), h`<span class="tj-langkah">${i + 1} dari ${n + 1}</span>`)}${utama('kHitung', 'tj-tuts', h`<div class="tj-layar">${lembaranBesar(koin ? 'Koin' : ANGKA(u), warnaLembar(koin ? 500 : u))}<strong>${koin ? RP(v) : ANGKA(v) + ' lembar'}</strong>${ya('LANJUT', 'tkHitung')}</div>${p.papanAngka(koin ? '00' : '')}`)}`; },
    kTimbang: () => { const T = hitungLaci().timbang; const x = T[Number(k().ti) || 0]; if (!x) return LAYAR.kLaci(); return h`${kepala('Timbang sisa ' + x.merk, tb('← Hitung ulang', 'tkHitungUlang', '', '', { k: 'mundur' }), tb('Lewati', 'tkTimbangLewat'))}${papan('kTimbang', 'Semua karung ' + x.merk + ' di gudang. Tidak sempat? Ketuk Lewati.', (tj().ketik || '0') + ' kilo', ',', 'tkTimbang', J.tjNilai(tj().ketik) > 0)}`; },
    kCek: () => { const D = cekBelum().slice(0, 8); const beda = k().beda || {}; const T = isiToko(); const isi = (W) => { const x = T.kotak.find((y) => y.chip.kunci === W); return x && !x.habis ? (x.isi === null ? 0.5 : x.isi) : 0.03; }; const n = D.filter((x) => beda[x.W]).length;
      return h`${kepala('Wadahnya sama dengan gambar?', '', h`<span class="tj-langkah">Ketuk yang beda</span>`)}${utama('kCek', 'tj-tebak tj-cek', h`<div class="tj-calon tj-n${D.length > 4 ? 8 : 4}">${D.map((x) => tb(h`${mentah(G.kotakBelah(x.W, isi(x.W), beda[x.W] ? 'BEDA' : '', '#c1271b'))}`, 'tkBeda', x.W, 'tj-benda'))}</div>${dua(abu('Lewati', 'tkKe', 'kLaci'), ya(tj().sibuk ? 'MENCATAT…' : n ? 'YANG BEDA ' + n + ', LANJUT' : 'SAMA SEMUA', 'tkCek'))}`)}`; },
    kLaci: () => { const H = hitungLaci(); return h`${kepala(H.kalimatTanggal ? 'Uang di laci, tutup hari KEMARIN' : 'Uang di laci', tb('← Hitung ulang', 'tkHitungUlang', '', '', { k: 'mundur' }))}${utama('kLaci', 'tj-beres', h`${kotak('biru', 'Semuanya', RP(H.hitung), H.amankanBisa && H.pindah > 0 ? kata('Tinggalkan ' + RP(H.kembalian) + ' di laci buat kembalian besok. Yang ' + RP(H.pindah) + ' masukkan ke brankas.') : kata('Biarkan semuanya di laci buat kembalian besok.'))}${H.amankanBisa && H.pindah > 0 ? dua(abu('Tidak dimasukkan brankas', 'tkKirimLaci', 'tidak'), ya(tj().sibuk ? 'MENGIRIM…' : 'SUDAH MASUK BRANKAS', 'tkKirimLaci', 'sudah')) : satu(ya(tj().sibuk ? 'MENGIRIM…' : 'KIRIM KE OWNER', 'tkKirimLaci', ''))}`)}`; },

    // ---------- tulis nama (pemasok, merek, nama bungkus, keperluan)
    kTulis: () => { const T = { pemasok: ['Barang dari siapa?', 'kPemasok'], merek: ['Tulisan di karungnya apa?', 'kMerek'], hasil: ['Nama di bungkusnya apa?', 'kNamaJadi'], buat: ['Uangnya buat apa?', 'kBuat'], cari: ['Nama pembeli atau berasnya?', 'kBalik'] }[k().tulis] || ['', 'meja'];
      return h`${kepala(T[0], mundur(T[1]))}${papanHuruf('kTulis', '', 'tkTulisJadi', String(tj().nama || '').trim().length > 1)}`; },
  };

  /** Bukti bayar bon: aturan cetak sendiri / halaman cek bon milik layar Pelanggan; printer bermasalah = pita merah di sini. */
  const cetakBukti = (bukti, lagi) => { if (!opsi.sesudahBayarBon) return; Promise.resolve(opsi.sesudahBayarBon(bukti, lagi)).then((x) => { if (x && x.awas && x.kabar) set({ kabar: x.kabar, kabarAwas: true }); }).catch((e) => console.error('bukti bayar bon', e)); };
  const aksiFoto = aksiPanelFotoNota({ set, st: S, akun, waktu, foto: opsi.fotoNota || null, akar: d.akar });
  // mesin bertanya (perluYakin) → halaman "yakin?"; jawaban ya disimpan di draf, tombolnya mengulang simpan yang sama
  const tanyaMesin = (r, apa, aksi, kembali) => { uk({ yakin: Object.assign({}, k().yakin, { [r.perluYakin === true ? 'ya' : r.perluYakin]: true }) }); yakin({ judul: 'Sudah benar?', isi: apa, bawah: KJ.tkjTanpaKetuk(r.tolak), ya: 'YA, SUDAH BENAR', tidak: 'Betulkan', aksi, kembali }); };
  const minus = (daftar, i) => (daftar || []).filter((_, j) => j !== Number(i));
  const drafLaci = (n, lain) => Object.assign({ jenis: k().jenis, nominal: String(n), teks: k().teks || '', nama: k().jenis === 'bayarBon' ? '' : k().siapa || '', pemasok: k().jenis === 'bayarBon' ? k().siapa || '' : '' }, lain || {});
  const sebutLaci = () => k().judul + (k().siapa ? ' · ' + k().siapa : '');

  /** Harga sekilo → baris daftar; jauh dari biasanya ditanya sekali (harga lamanya tidak disebut). */
  const periksaHarga = (n, yakinHarga) => { const x = k();
      const b = Object.assign(barisMasukKosong(), { merk: x.merk, jumlahKarung: x.banyak, beratKarung: x.berat, hargaPerKg: n }); const H = MT.mtHitung(Object.assign(drafMasuk(), { baris: [b] }), waktu()); const y = H.baris[0] || {};
      if (y.masalah || y.masalahTablet) return beri({ judul: 'Belum bisa', isi: x.merk, bawah: y.masalah || y.masalahTablet, warna: 'merah', lanjut: 'KEMBALI', ke: 'kMerek' });
      const beda = (H.hargaBeda || [])[0]; if (!yakinHarga && beda && Math.abs(beda.persen) >= HARGA_JAUH) return yakin({ judul: 'Lihat lagi notanya', isi: x.merk + ' sekilo', angka: RP(n), bawah: 'Harganya beda jauh dari biasanya. Sudah benar?', ya: 'YA, SUDAH BENAR', tidak: 'Tulis lagi', aksi: 'tkHarga', v: n, kembali: 'kHarga' });
      return uk({ baris: (x.baris || []).concat([b]) }, 'kDatang', { ketik: '' }); };

  const MULAI = {
    bayarUtang: () => { const t = tombolAkun(akun(), 'terimaBon'); return t.boleh ? mulai('kUtang') : belumBoleh('meja', 'Terima bayar utang'); },
    laci: () => (hakAkun(akun(), 'uangKeluar') === 'tidak' ? belumBoleh('meja', 'Ambil uang laci') : mulai('kBuat')),
    nota: () => mulai('kNota'), kabari: () => mulai('kKabari'), lain: () => mulai('kLain'),
    balikin: () => (tombolAkun(akun(), 'retur').boleh ? mulai('kBalik') : belumBoleh('meja', 'Balikin beras')),
    tutup: () => { const a = akun(); if (bukanOwner(a) && (peranKanon(a.peran) !== 'penjagaLaci' || hakAkun(a, 'hitungLaci') === 'tidak')) return belumBoleh('meja', 'Hitung uang laci');
      const D = HL.hlMilikSaya(a, iso()).filter((x) => x.tanggal === hitungLaci().iso); const x = D[0];
      if (x && x.status !== 'dibaca') return yakin(x.status === 'ditolak' ? { judul: 'Owner minta dihitung lagi', isi: 'Tadi hitungannya', angka: RP(x.hitung), bawah: x.alasan ? 'Kata owner: ' + x.alasan : '', ya: 'HITUNG LAGI', tidak: 'Nanti', aksi: 'tkTutupMulai', kembali: 'meja' }
        : { judul: x.status === 'disetujui' ? 'Hari ini sudah ditutup' : 'Tadi sudah dikirim', isi: x.status === 'disetujui' ? 'Owner sudah menutup hari ini' : 'Owner belum memeriksanya', angka: RP(x.hitung), bawah: 'Mau hitung lagi dari awal?', warna: 'biru', ya: 'HITUNG LAGI', tidak: 'Tidak usah', aksi: 'tkTutupMulai', kembali: 'meja' });
      return aksi.tkTutupMulai(); },
    masuk: () => (tombolAkun(akun(), 'kedatangan').boleh ? mulai('kPemasok', { baris: [] }) : belumBoleh('gudang', 'Catat barang datang')),
    adukan: () => (tombolAkun(akun(), 'adukan').boleh ? mulai('kBahan', { bahan: [], hasil: [] }) : belumBoleh('gudang', 'Bongkar karung')),
    wadah: (W) => { if (!tombolAkun(akun(), 'isiUlang').boleh) return belumBoleh('gudang', 'Isi wadah'); const w = L.tinggiWadah(W, S()); if (!w) return ke('gudang');
      // menandai isi awal & membuka buku wadah = hak owner (akses.js: tipe 'isi' ditolak dari tablet) → jalan yang jaga: kabari owner, bukan buntu
      if (!w.diketahui || !WB.wbAktif(W)) return beri({ judul: 'Wadahnya belum siap', isi: 'Wadah ' + W, bawah: 'Owner harus menandai isinya dulu, baru bisa dicatat seroknya.', warna: 'merah', kedua: ['Kabari owner', 'tkKabar', 'Tolong tandai isi wadah ' + W], lanjut: 'KEMBALI', ke: 'gudang' });
      return mulai('kSerok', { W, baris: [], baru: [], ambil: [] }); },
  };

  const aksi = {
    tkMeja: ({ v }) => { const f = MULAI[v]; if (f) f(); },
    tkWadah: ({ v }) => { const jual = (tj().layar === 'kabar' && ['beras', 'dekat', 'jumlah', 'lain'].indexOf(tj().dari) >= 0) || S().keranjang.length > 0; const r = MULAI.wadah(v); if (jual && tj().layar === 'kSerok') uk({ dariJual: true }); return r; },
    tkKe: ({ v }) => ke(v, { ketik: '', k: Object.assign({}, k(), { hal: 0 }) }),
    tkSaringJenis: ({ v }) => uk({ hal: 0, jb: Object.assign({}, k().jb, { [tj().layar]: v }) }),
    tkHal: ({ v }) => uk({ hal: Math.max(0, Number(v) || 0) }),
    tkSelesai: ({ v }) => set({ tj: { layar: v || 'beras' }, kabar: '', kabarAwas: false }),
    tkBuangKerja: ({ v }) => { if (!(k().baris || k().bahan || []).length && !(k().hasil || []).length) return ke(v); return yakin({ judul: 'Tidak jadi dicatat?', isi: 'Yang sudah diketuk dibuang', bawah: 'Belum ada yang tercatat.', ya: 'YA, BUANG', tidak: 'Kembali', aksi: 'tkSelesai', v, kembali: tj().layar }); },

    // isi wadah
    tkPilihKarung: ({ v }) => { const baru = /\|baru$/.test(v); const isi = baru ? { baru: (k().baru || []).concat([v.slice(0, -5)]) } : { ambil: (k().ambil || []).concat([v]) }; const penuh = karungSerok().length >= 5; if (penuh) return beri({ judul: 'Karungnya sudah lima', isi: 'Selesaikan yang ini dulu', bawah: 'Sesudah tercatat, isi lagi dari karung lain.', ke: 'kSerok' }); return uk(isi, 'kSerok'); },
    tkSerok: ({ v }) => { const x = karungSerok().find((y) => y.kunci === v); if (!x) return; const H = hitungSerok(); const n = takarDari(x.merk, x.dari); if (!KJ.tkjMasihAda(x.sisaKg, n, H.takarKg)) return set({ kabar: x.sendiri ? 'Karung ' + x.nama + ' habis. Tekan SELESAI dulu, lalu buka karung baru' : 'Karung ' + x.nama + ' habis. Ambil karung lain', kabarAwas: true });
      const baris = L.tambahTakarDari(k().baris || [], x.merk, x.dari); if (L.hitungTakar(k().W, baris, S()).lewat) return set({ kabar: 'Wadahnya sudah penuh', kabarAwas: true }); return uk({ baris, urut: (k().urut || []).concat([[x.merk, x.dari]]) }); },
    tkSerokKurang: () => { const u = (k().urut || []).slice(); const a = u.pop(); if (!a) return; uk({ urut: u, baris: (k().baris || []).map((x) => (x.merk === a[0] && String(x.dari) === String(a[1]) ? Object.assign({}, x, { takar: x.takar - 1 }) : x)).filter((x) => x.takar > 0) }); },
    tkSerokUlang: () => uk({ urut: [], baris: [] }),
    tkSerokSelesai: async ({ v }) => { if (tj().sibuk) return; const W = k().W; const dariJual = !!k().dariJual; const H = hitungSerok(); if (!H.takar) return; const r = L.susunTakarWadah(W, k().baris, waktu(), SBN(), v === 'tandai' ? { tandai: true } : {});
      if (r.perluTandai) return yakin({ judul: 'Catatan gudangnya kurang', isi: 'Karung ' + String((r.perluTandai[0] || {}).merk || '') + ' di catatan tidak cukup', bawah: 'Berasnya memang ada dan sudah diserok? Owner nanti mencocokkannya.', ya: 'YA, MEMANG ADA', tidak: 'Betulkan', aksi: 'tkSerokSelesai', v: 'tandai', kembali: 'kSerok' });
      const per = {}; H.sumber.forEach((x) => { const n = x.merkAsal || x.merk; per[n] = (per[n] || 0) + x.takar; });
      if (await kirim(r, 'kSerok')) beri({ judul: 'Sudah tercatat', isi: 'Wadah ' + W + ' sudah diisi', angka: H.takar + ' serok', bawah: Object.keys(per).map((n) => per[n] + ' serok ' + n).join(' + '), warna: 'hijau', kedua: ['Isi lagi wadah ini', 'tkWadah', W], lanjut: dariJual ? 'LANJUT JUALAN' : 'SELESAI', ke: dariJual ? 'beras' : 'gudang' }); },

    // barang datang
    tkPemasok: ({ v }) => uk({ pemasok: v, hal: 0 }, 'kMerek'),
    tkMerek: ({ v }) => uk({ merk: v, hal: 0 }, 'kBerat'),
    tkBerat: ({ v }) => uk({ berat: Number(v) }, 'kBanyak', { ketik: '' }),
    tkBanyak: ({ v }) => { const n = v ? Number(v) : Math.round(J.tjNilai(tj().ketik)); if (!(n > 0)) return; if (!v && n > KARUNG_BANYAK) return yakin({ judul: 'Banyak sekali. Sudah benar?', isi: k().merk, angka: n + ' karung', bawah: 'Hitung lagi karungnya.', ya: 'YA, SUDAH BENAR', tidak: 'Tulis lagi', aksi: 'tkBanyak', v: n, kembali: 'kBanyak' }); return uk({ banyak: n }, 'kHarga', { ketik: '' }); },
    tkHarga: ({ v }) => { const n = v ? Number(v) : Math.round(J.tjNilai(tj().ketik)); const x = k(); if (!(n > 0)) return;
      // nota yang menulis harga sekarung: dihitungkan, yang jaga tidak disuruh membagi sendiri
      if (!v && n >= SEKARUNG) return yakin({ judul: 'Itu harga sekarung?', isi: '1 karung ' + x.merk + ' ' + String(x.berat).replace('.', ',') + ' kilo', angka: RP(n), bawah: 'Kalau ya, harga sekilonya dihitung sendiri.', warna: 'biru', ya: 'YA, SEKARUNG', tidak: 'Salah, tulis lagi', aksi: 'tkHargaKarung', v: n, kembali: 'kHarga' });
      return periksaHarga(n, !!v); },
    tkHargaKarung: ({ v }) => { const n = Number(v) / k().berat; if (n >= SEKARUNG) return beri({ judul: 'Harganya kebesaran', isi: RP(Number(v)) + ' sekarung?', bawah: 'Lihat lagi notanya, tulis angkanya pelan-pelan.', warna: 'merah', lanjut: 'TULIS LAGI', ke: 'kHarga' }); return periksaHarga(n); },
    tkBuangBaris: ({ v }) => uk({ baris: minus(k().baris, v), yakin: {} }),
    tkUangDatang: ({ v }) => uk({ uangBuat: v }, 'kUangDatang', { ketik: String(k()[v] || '') }),
    tkUangDatangJadi: () => uk({ [k().uangBuat]: Math.round(J.tjNilai(tj().ketik)) || 0 }, 'kDatang', { ketik: '' }),
    tkDatangSimpan: async () => { if (tj().sibuk || !(k().baris || []).length) return; const x = k(); const r = MT.mtSusunSimpan(drafMasuk(), akun(), waktu(), !!(x.yakin || {}).ya); if (r.perluYakin) return tanyaMesin(r, 'Barang dari ' + x.pemasok, 'tkDatangSimpan', 'kDatang');
      if (!(await kirim(r, 'kDatang'))) return; const n = x.baris.reduce((a, b) => a + b.jumlahKarung, 0); if (bolehFotoNota(akun())) return mulai('kFoto', { foto: String(r.batchId) }); beri({ judul: 'Sudah tercatat', isi: n + ' karung dari ' + x.pemasok, angka: RP(r.hitung.nilaiBeras), bawah: 'Owner sudah dikabari.', warna: 'hijau', lanjut: 'SELESAI', ke: 'gudang' }); },
    tkFoto: ({ v }) => aksiFoto.fnAmbil({ id: v, cara: 'kamera' }),

    // bongkar karung
    tkBahan: ({ v }) => uk({ merk: v, hal: 0 }, 'kPakai'),
    tkPakai: ({ v }) => { const n = v ? Number(v) : J.tjNilai(tj().ketik); const x = k(); if (!(n > 0)) return; const b = KJ.tkjBahan().find((y) => y.merk === x.merk); const sudah = (x.bahan || []).filter((y) => y.merk === x.merk).reduce((a, y) => a + y.kg, 0);
      if (!b || n + sudah > b.sisaKg + 0.004) return beri({ judul: 'Berasnya kurang', isi: KJ.tkjSebutBuku(x.merk), angka: 'Tinggal ' + kg(Math.max(0, (b ? b.sisaKg : 0) - sudah)), bawah: 'Kurangi, atau pilih karung lain.', warna: 'merah', lanjut: 'KEMBALI', ke: 'kPakai' });
      const bahan = sudah ? x.bahan.map((y) => (y.merk === x.merk ? { merk: y.merk, kg: Math.round((y.kg + n) * 100) / 100 } : y)) : (x.bahan || []).concat([{ merk: x.merk, kg: n }]); return uk({ bahan, hal: 0, yakin: {} }, (x.hasil || []).length ? 'kAduk' : 'kNamaJadi', { ketik: '' }); },
    tkNamaJadi: ({ v }) => uk({ nama: v, hal: 0 }, 'kUkuran'),
    tkUkuran: ({ v }) => { const u = Number(v); if (!KJ.tkjJadi(kgLepas(), u).length) return beri({ judul: 'Berasnya kurang', isi: 'Yang belum dibungkus tinggal ' + kg(Math.max(0, kgLepas())), bawah: 'Pilih bungkus yang lebih kecil, atau tambah karung.', warna: 'merah', lanjut: 'KEMBALI', ke: 'kUkuran', kedua: ['+ Karung lain', 'tkKe', 'kBahan'] }); return uk({ ukuran: u }, 'kUnit', { ketik: '' }); },
    tkUnit: ({ v }) => { const n = Math.round(v ? Number(v) : J.tjNilai(tj().ketik)); if (!(n > 0)) return; const x = k(); if (!x.ukuran) return ke('kNamaJadi'); if (n * x.ukuran > kgLepas() + 0.004) return beri({ judul: 'Berasnya kurang', isi: n + ' bungkus butuh ' + kg(n * x.ukuran), angka: 'Ada ' + kg(Math.max(0, kgLepas())), bawah: 'Kurangi jumlahnya, atau tambah karung.', warna: 'merah', lanjut: 'KEMBALI', ke: 'kUnit', kedua: ['+ Karung lain', 'tkKe', 'kBahan'] });
      if (!KJ.tkjKantong(x.nama, x.ukuran).length) { uk({ unit: n }); return aksi.tkKantong({ v: '-' }); } return uk({ unit: n, hal: 0 }, 'kKantong', { ketik: '' }); },
    tkKantong: ({ v }) => { const x = k(); const kt = v === '-' ? null : KJ.tkjKantong(x.nama, x.ukuran).find((y) => y.jenis === v); return uk({ hasil: (x.hasil || []).concat([{ nama: x.nama, ukuran: x.ukuran, unit: x.unit, kantong: kt ? kt.jenis : '', kantongNama: kt ? kt.nama : '' }]), hal: 0, yakin: {} }, 'kAduk', { ketik: '' }); },
    tkBuangBahan: ({ v }) => uk({ bahan: minus(k().bahan, v), yakin: {} }), tkBuangHasil: ({ v }) => uk({ hasil: minus(k().hasil, v), yakin: {} }),
    tkSisaBalik: () => { let n = kgLepas(); const bahan = (k().bahan || []).slice().reverse().map((b) => { const c = Math.min(b.kg, Math.max(0, n)); n -= c; return { merk: b.merk, kg: Math.round((b.kg - c) * 100) / 100 }; }).filter((b) => b.kg > 0.004).reverse(); return uk({ bahan, yakin: {} }, 'kAduk'); },
    tkAdukSimpan: async () => { if (tj().sibuk) return; const x = k(); if (!(x.bahan || []).length || !(x.hasil || []).length) return; const lepas = kgLepas();
      if (lepas < -0.004) return beri({ judul: 'Berasnya kurang', isi: 'Yang dibungkus lebih banyak ' + kg(-lepas), bawah: 'Tambah karung, atau hapus bungkus yang salah.', warna: 'merah', lanjut: 'KEMBALI', ke: 'kAduk' });
      if (lepas > kgBahan() * A.BATAS_SUSUT_ADUKAN) return ke('kSisa');   // sisa sebanyak ini bukan susut: dibungkus lagi atau kembali ke karungnya
      const r = A.susunSimpanAdukan(drafAdukan(), waktu(), x.yakin || {}); if (r.tolak) r.tolak = x.bahan.reduce((t, b) => (KJ.tkjNamaBuku(b.merk).buka ? t.split(b.merk).join(KJ.tkjSebutBuku(b.merk)) : t), String(r.tolak)); if (r.perluYakin) return tanyaMesin(r, 'Bongkar ' + x.bahan.map((b) => KJ.tkjSebutBuku(b.merk)).join(' + '), 'tkAdukSimpan', 'kAduk');
      if (await kirim(r, 'kAduk')) beri({ judul: 'Sudah tercatat', isi: x.hasil.map((y) => y.unit + ' × ' + y.nama + ' ' + String(y.ukuran).replace('.', ',') + ' kilo').join(', '), bawah: 'Diambil dari ' + x.bahan.map((b) => kg(b.kg) + ' ' + KJ.tkjSebutBuku(b.merk)).join(' + ') + '.', warna: 'hijau', lanjut: 'SELESAI', ke: 'gudang' }); },

    // bayar utang
    tkOrang: ({ v }) => uk({ orang: v, lb: {}, pas: false, yakinKembar: false }, 'kBayar'),
    tkUang: ({ v }) => { const lb = Object.assign({}, k().pas ? {} : k().lb); lb[v] = (lb[v] || 0) + 1; uk({ lb, pas: false }); },
    tkLunas: () => uk({ pas: true, lb: {} }), tkHapusUang: () => uk({ pas: false, lb: {} }),
    tkBayar: async ({ v }) => { if (tj().sibuk) return; const o = orangIni(); if (!o) return ke('kUtang'); const cara = bakuCaraBayar(String(v).replace(/!$/, '')); const kedua = /!$/.test(v); const uang = cara === 'QRIS' ? Math.min(o.sisa, uangUtang() || o.sisa) : uangUtang(); if (!(uang > 0)) return; const n = Math.min(uang, o.sisa);
      const C = B.bnCocok(kini(), o.kunci, String(n), [], {}); const r = B.susunBayarBon(kini(), o.kunci, String(n), cara, '', '', waktu(), [], { untukNota: C.tuju, staf: bukanOwner(akun()), yakinKembar: kedua });
      if (r.perluYakin) return yakin({ judul: 'Sudah dicatat tadi', isi: o.nama + ' hari ini sudah bayar', angka: RP(n), bawah: 'Ini bayar yang kedua kali?', ya: 'YA, BAYAR LAGI', tidak: 'Tidak, itu yang tadi', aksi: 'tkBayar', v: cara + '!', kembali: 'meja' });
      if (!(await kirim(r, 'kBayar'))) return; const bukti = r.bukti; uk({ jadi: { nama: o.nama, n, sisa: bukti.sisaBaru, kembali: cara === 'Tunai' ? uang - n : 0, bukti } }, 'kLunas'); cetakBukti(bukti, false); },
    tkBukti: () => { const x = k().jadi; if (x) cetakBukti(x.bukti, true); },

    // uang laci
    tkBuat: ({ v }) => { const yakinLagi = /!$/.test(v); v = String(v).replace(/!$/, ''); const sudah = !yakinLagi && { kuli: 'bongkar', bon: 'bayarBon' }[v]; const lalu = sudah ? tunggu().find((b) => b.jenis === sudah && b.tanggal === iso() && b.status !== 'ditolak') : null;
      if (lalu) return yakin({ judul: 'Yang ini sudah dicatat?', isi: v === 'kuli' ? 'Tadi kuli sudah dicatat' : 'Tadi bayar pemasok sudah dicatat', angka: RP(lalu.nominal), bawah: 'Jangan dicatat dua kali. Ini uang yang lain?', ya: 'YA, INI YANG LAIN', tidak: 'Sudah, tidak jadi', aksi: 'tkBuat', v: v + '!', kembali: 'meja' });
      const x = KJ.TKJ_BUAT.find((y) => y[0] === v); if (!x) return; const isi = { judul: x[1], jenis: x[3], teks: x[4], siapa: '', hal: 0, balik: 'kBuat' };
      if (x[5] === 'tulis') return uk(Object.assign(isi, { tulis: 'buat' }), 'kTulis', { nama: '' }); if (x[5] === 'pemasok') return uk(Object.assign(isi, { balik: 'kPemasokBon' }), 'kPemasokBon'); if (x[5] === 'orang') return uk(Object.assign(isi, { balik: 'kSiapa' }), 'kSiapa'); return uk(isi, 'kAmbil', { ketik: '' }); },
    tkSiapa: ({ v }) => uk({ siapa: v }, 'kAmbil', { ketik: '' }),
    tkAmbil: async () => { if (tj().sibuk) return; const n = Math.round(J.tjNilai(tj().ketik)); if (!(n > 0)) return; const w = waktu(); const r = TP.tpSusunLangsung(drafLaci(n), akun(), w, ssBatasStaf());
      if (r.lewat && r.lewat.pakai) return uk({ n, boleh: r.lewat.boleh }, 'kLewat'); const langsung = !r.lewat;
      if (await kirim(langsung ? r : TP.tpSusunMinta(drafLaci(n), akun(), w), 'kAmbil')) beri({ judul: 'Sudah tercatat', isi: 'Ambil dari laci', angka: RP(n), bawah: sebutLaci() + '. ' + (langsung ? 'Owner bisa lihat di HP-nya.' : 'Owner dikabari dan memeriksanya nanti.'), lanjut: 'SELESAI', ke: 'meja' }); },
    tkAmbilSisa: async () => { if (tj().sibuk) return; const b = TP.tpBolehSendiri(k().jenis, k().siapa, iso(), ssBatasStaf()); if (!(b.boleh > 0)) return uk({ boleh: 0 }); const r = TP.tpSusunLangsung(drafLaci(b.boleh), akun(), waktu(), ssBatasStaf());
      if (await kirim(r.lewat ? { tolak: 'Batasnya baru berubah. Coba lagi.' } : r, 'kAmbil')) beri({ judul: 'Sudah tercatat', isi: 'Ambil dari laci', angka: RP(b.boleh), bawah: sebutLaci() + '. Jangan lebih dari ini.', lanjut: 'SELESAI', ke: 'meja' }); },
    tkAmbilTanya: async () => { if (tj().sibuk) return; if (await kirim(TP.tpSusunMinta(drafLaci(k().n, { tungguIzin: true }), akun(), waktu()), 'kLewat')) beri({ judul: 'Sudah ditanyakan', isi: 'Uangnya jangan diambil dulu', angka: RP(k().n), bawah: 'Kalau owner sudah jawab, ada tombol hijau di atas layar.', lanjut: 'LAYANI PEMBELI', ke: 'beras' }); },
    tkBukaJawab: () => mulai('kJawab'),
    tkJawab: ({ v }) => { const b = tanyaan().find((x) => x.id === v); if (!b) return; const boleh = b.status === 'disetujui'; const tidak = b.status === 'ditolak'; const lama = b.sudahDibuka; if (boleh || tidak) tandaiDibuka(b.id);
      const kataBoleh = b.nota ? 'Notanya sudah dibatalkan. Kembalikan uang pembeli, ambil lagi berasnya.' : !b.izin ? 'Owner sudah memeriksanya.' : lama ? 'Ini sudah pernah dibuka. Uangnya diambil SATU kali saja.' : 'Sekarang ambil uangnya dari laci.' + (b.dikoreksi ? ' Angkanya diganti owner.' : '');
      const kataTidak = (b.alasan ? 'Kata owner: ' + b.alasan + '. ' : '') + (b.nota ? 'Notanya tetap ada.' : b.izin ? 'Uangnya jangan diambil.' : 'Tanya owner soal uang ini.');
      beri({ judul: b.dalamBatas ? 'Sudah tercatat' : boleh ? 'Owner bilang BOLEH' : tidak ? 'Owner bilang TIDAK' : 'Belum dijawab', isi: b.sebut, angka: b.nominal ? RP(b.nominal) : '', bawah: b.dalamBatas ? 'Tidak perlu tanya owner.' : tidak ? kataTidak : boleh ? kataBoleh : b.nota ? 'Uangnya jangan dikembalikan dulu.' : b.izin ? 'Uangnya jangan diambil dulu.' : 'Owner belum memeriksanya.', warna: tidak ? 'merah' : boleh ? 'hijau' : 'biru', lanjut: boleh && b.izin && !b.nota && !lama ? 'SUDAH DIAMBIL' : 'KEMBALI', ke: 'kJawab' }); },

    // nota tadi
    tkGantiHari: () => uk({ kemarin: !k().kemarin, hal: 0 }),
    tkNota: ({ v }) => uk({ nota: v, tgl: hariNota() }, 'kNotaIni'),
    tkCetak: () => { const n = notaIni(); if (n) d.cetak({ trxId: n.trxId, grupNota: n.grupNota, id: n.id }); },
    tkBatal: () => { const n = notaIni(); if (!n) return; const bon = n.cara === 'Kredit'; set({ tj: Object.assign({}, tj(), { hasil: { trxId: n.trxId, grupNota: n.grupNota, id: n.id, total: n.total, cara: n.cara, uang: bon ? 0 : n.total, utang: bon ? n.total : 0, nama: n.nama, dari: 'kNotaIni' } }) }); p.batalNota(); },
    tkBalikNota: () => { const n = notaIni(); if (!n) return; if (!tombolAkun(akun(), 'retur').boleh) return belumBoleh('kNotaIni', 'Balikin beras'); const D = n.baris.filter((b) => b.jenis === 'karung' || b.jenis === 'kemasan').map((b) => b.id); uk({ dari: D, hal: 0 }, 'kBalik'); if (D.length === 1) aksi.tkBalik({ v: D[0] }); },

    // balikin beras
    tkBalik: ({ v }) => { const x = RT.daftarNotaRetur({ sekarang: kini(), rtCari: k().cari || '' }).find((y) => y.id === v); if (!x) return; if (!x.bisa) return beri({ judul: 'Tidak bisa dibalikin', isi: KJ.tkjBarang(x.teks), bawah: x.sebab, warna: 'merah', lanjut: 'KEMBALI', ke: 'kBalik' });
      return uk({ nota: v, tglNota: x.tanggal, jumlah: 0, dibuka: false, kondisi: '', alasan: '', tukar: false }, x.satuan === 'unit' ? 'kDibuka' : 'kBalikBanyak'); },
    tkDibuka: ({ v }) => { if (v) return uk({ dibuka: true, jumlah: 0 }, 'kBalikKilo', { ketik: '' }); uk({ dibuka: false, jumlah: 0 }); const n = notaRetur(); return n && n.d.sisa === 1 ? uk({ jumlah: 1 }, 'kKenapa') : ke('kBalikBanyak'); },
    tkBalikBanyak: ({ v }) => { const n = notaRetur(); const q = v ? Number(v) : J.tjNilai(tj().ketik); if (!n || !(q > 0)) return; const paling = k().dibuka ? n.d.sisa * n.uk : n.d.sisa; if (q > paling + 0.004) return beri({ judul: 'Kebanyakan', isi: 'Belinya cuma ' + kg(paling), bawah: 'Timbang lagi, atau lihat lagi notanya.', warna: 'merah', lanjut: 'KEMBALI', ke: tj().layar }); return uk({ jumlah: q }, 'kKenapa'); },
    tkKenapa: ({ v }) => { uk({ alasan: v }); const n = notaRetur(); return ke(!k().dibuka ? 'kBagus' : n && n.bon ? 'kKasih' : 'kMau'); },
    tkBagus: ({ v }) => { uk({ kondisi: v }); const n = notaRetur(); return ke(n && n.bon ? 'kKasih' : 'kMau'); },
    tkMau: ({ v }) => { if (v !== 'tukar') return uk({ tukar: false }, 'kKasih'); uk({ tukar: true }); const r = RT.susunRetur(drafRetur(), waktu()); if (r.tolak || !r.ikat) return beri({ judul: 'Belum bisa', isi: 'Tidak bisa ditukar', bawah: r.tolak || 'Kembalikan uangnya saja.', warna: 'merah', lanjut: 'KEMBALI', ke: 'kMau' });
      const t = L.ikatTukar(S(), r.ikat); if (!t.tukar) return beri({ judul: 'Belum bisa', isi: 'Masih ada tukar yang belum selesai', bawah: t.kabar, warna: 'merah', lanjut: 'KEMBALI', ke: 'kMau' }); return set(Object.assign({}, t, { uang: 0, cara: 'Tunai', kabar: '', kabarAwas: false, tj: { layar: 'beras' } })); },
    tkBalikJadi: async () => { if (tj().sibuk) return; uk({ tukar: false }); const n = notaRetur(); const r = RT.susunRetur(drafRetur(), waktu()); const pisah = k().dibuka || k().kondisi === 'tidak_utuh'; if (!(await kirim(r, 'kKasih'))) return; const dok = r.dokumen.find((x) => x.koleksi === 'retur');
      beri({ judul: 'Sudah tercatat', isi: n ? KJ.tkjBarang(n.teks) : 'Beras dibalikin', bawah: pisah ? 'Taruh berasnya TERPISAH. Jangan dijual dulu.' : 'Taruh lagi berasnya di tempatnya.', warna: 'hijau', kedua: dok ? ['Cetak struk', 'tkCetakRetur', String(dok.data.id)] : null, lanjut: 'SELESAI', ke: 'meja' }); },
    tkCetakRetur: ({ v }) => d.cetak({ returId: v }),

    // kabari owner
    tkKabar: async ({ v }) => { if (tj().sibuk) return; if (await kirim(TP.tpSusunPesan(v, akun(), waktu()), 'kKabari')) beri({ judul: 'Terkirim', isi: v, bawah: 'Owner sudah dikabari. Tidak usah ditunggu, layani pembeli dulu.', lanjut: 'SELESAI', ke: 'beras' }); },

    tkLama: ({ v }) => { set({ tj: { layar: 'meja' } }); if (v === 'jual') return set({ tjLama: true, jalur: 'sering', lembar: null, kabar: '' }); if (v === 'stok') return opsi.bukaStok && opsi.bukaStok(null, 'gudang'); return opsi.bukaMenu && opsi.bukaMenu(''); },

    // tutup toko
    tkTutupMulai: () => mulai('kHitung', { i: 0, lembar: {}, receh: '', timbang: {} }),
    tkHitung: () => { const H = hitungLaci(); const i = Number(k().i) || 0; const v = Math.round(J.tjNilai(tj().ketik)); if (i >= H.pecahan.length) { if (v % 100) return beri({ judul: 'Koinnya ditulis rupiahnya', isi: 'Bukan banyaknya koin', bawah: 'Contoh: 15 koin lima ratusan, tulis 7.500.', warna: 'merah', lanjut: 'TULIS LAGI', ke: 'kHitung' }); uk({ receh: v ? String(v) : '' }); const t = hitungLaci().tolakHitung; if (t) return beri({ judul: 'Uangnya belum dihitung', isi: 'Isi berapa lembar tiap uang', warna: 'merah', kedua: ['Tidak jadi', 'tkSelesai', 'meja'], lanjut: 'HITUNG LAGI', aksiLanjut: ['tkHitungUlang', ''], ke: 'kHitung' }); return sesudahHitung(0); }
      const lembar = Object.assign({}, k().lembar, { [H.pecahan[i].p]: v }); const lanjut = i + 1 < H.pecahan.length ? lembar[H.pecahan[i + 1].p] : k().receh; return uk({ lembar, i: i + 1 }, 'kHitung', { ketik: lanjut ? String(lanjut) : '' }); },
    tkHitungUlang: () => { const p0 = hitungLaci().pecahan[0]; return uk({ i: 0 }, 'kHitung', { ketik: p0 && p0.n ? String(p0.n) : '' }); },
    tkHitungMundur: () => { const H = hitungLaci(); const i = Number(k().i) || 0; const v = Math.round(J.tjNilai(tj().ketik)); const isi = i >= H.pecahan.length ? { receh: v ? String(v) : '' } : { lembar: Object.assign({}, k().lembar, { [H.pecahan[i].p]: v }) }; const lama = (isi.lembar || k().lembar || {})[H.pecahan[i - 1].p]; return uk(Object.assign(isi, { i: i - 1 }), 'kHitung', { ketik: lama ? String(lama) : '' }); },
    tkTimbang: () => { const T = hitungLaci().timbang; const i = Number(k().ti) || 0; if (!(J.tjNilai(tj().ketik) > 0) || !T[i]) return; uk({ timbang: Object.assign({}, k().timbang, { [T[i].merk]: tj().ketik }) }); return sesudahHitung(i + 1); },
    tkTimbangLewat: () => sesudahHitung((Number(k().ti) || 0) + 1),
    tkBeda: ({ v }) => uk({ beda: Object.assign({}, k().beda, { [v]: !(k().beda || {})[v] }) }),
    // tiap wadah = satu catatan cek yang sama dengan kartu Tutup hari lama ("sesuai" / "lupa isi ulang")
    tkCek: async () => { if (tj().sibuk) return; const D = cekBelum().slice(0, 8); const beda = k().beda || {}; const dok = []; for (const x of D) { const r = WB.wbSusunCek(x.W, beda[x.W] ? 'lupa' : 'sesuai', waktu()); if (r.tolak) return kirim(r, 'kCek'); r.dokumen.forEach((y) => dok.push(y)); }
      if (!(await kirim({ dokumen: dok }, 'kCek'))) return; const n = D.filter((x) => beda[x.W]).map((x) => x.W); if (n.length) return beri({ judul: 'Wadahnya beda', isi: n.join(', '), bawah: 'Mungkin tadi lupa dicatat waktu mengisi. Sesudah laci selesai, buka Gudang dan catat seroknya.', lanjut: 'LANJUT', ke: 'kLaci' }); return ke('kLaci'); },
    tkKirimLaci: async ({ v }) => { if (tj().sibuk) return; uk({ amankan: v }); const H = hitungLaci(); const r = HL.hlSusunKirim({ lembar: k().lembar || {}, receh: String(k().receh || ''), timbang: k().timbang || {}, amankan: v }, akun(), waktu());
      if (await kirim(r, 'kLaci')) beri({ judul: 'Toko sudah ditutup', isi: 'Hitungannya sudah dikirim', angka: RP(H.hitung), bawah: 'Terima kasih. Selamat istirahat.', warna: 'hijau', lanjut: 'SELESAI', ke: 'meja' }); },

    // tulis nama
    tkTulis: ({ v }) => uk({ tulis: v }, 'kTulis', { nama: '' }),
    tkTulisJadi: () => { const n = String(tj().nama || '').trim().replace(/\s+/g, ' '); if (n.length < 2) return; const T = k().tulis; if (T === 'pemasok') return aksi.tkPemasok({ v: sebutLama(KJ.tkjPemasok(), n) }); if (T === 'merek') return aksi.tkMerek({ v: sebutLama(KJ.tkjMerekPemasok(''), n) }); if (T === 'cari') return uk({ cari: n, hal: 0 }, 'kBalik'); if (T === 'hasil') return aksi.tkNamaJadi({ v: sebutLama(KJ.tkjNamaHasil(), n) }); return uk({ teks: n, judul: n, balik: 'kTulis' }, 'kAmbil', { ketik: '' }); },
  };
  /** Nama yang ditulis sama dengan yang sudah ada (beda besar-kecil huruf) → pakai ejaan yang sudah ada, supaya bukunya tidak pecah dua. */
  const sebutLama = (daftar, n) => daftar.find((x) => kunciPelanggan(x) === kunciPelanggan(n)) || n;

  return { LAYAR, aksi, mulai: MULAI, koma: (n) => !!KOMA[n], adaDraf: () => !!tj().k, adaIsi: () => KJ.tkjAdaIsi(tj().k) && !!LAYAR[tj().layar === 'yakin' ? (tj().tanya || {}).kembali : tj().layar === 'kabar' ? (tj().kata || {}).ke : tj().layar], tandaJawab };
}
