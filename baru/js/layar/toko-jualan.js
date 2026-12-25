// LAYAR JUALAN TABLET (owner 23–24 Des 2026: "layar = toko") — GAMBAR & KETUKAN. Pembungkus layar Jual: keranjang, stok, harga, nego, bon, nota, struk, kiriman
// saat tanpa internet semuanya tetap mesin yang sama (jual.js + jual-logika.js). Di sini cuma halaman besar bergambar yang memanggilnya.
// Aturan owner: yang jaga tidak pernah buntu menunggu owner — tiap halaman punya jalan yang bisa ia tempuh sendiri; "tanya owner" = kabar, bukan panggilan.
// Keadaan = satu kunci `tj` di keadaan layar Jual: { layar, id (barang), jenis, hal, ketik, lembar {nominal: banyak}, baru, nama, kata, tanya, hasil, awasi }.
import { h, mentah } from '../inti/dom.js';
import { RP, ANGKA, hariIniIso } from '../inti/format.js';
import * as L from './jual-logika.js';
import * as J from './toko-jualan-logika.js';
import * as G from './toko-gambar.js';
import * as FK from './faktur-logika.js';
import * as ST from './struk-logika.js';
import * as BN from './batal-nota-logika.js';
import { ngKunciBarang } from './nego-logika.js';
import { ssBatasStaf } from './sistem-logika.js';
import { ntTampil } from './nama-tampil-logika.js';
import { kunciPelanggan } from '../mesin/pembantu.js';
import { versiIsi } from '../data/toko.js';
import { tombolAkun, bukanOwner } from './akses-layar.js';
import { buatTokoKerja } from './toko-kerja.js';   // owner 25 Des 2026: Meja uang & Gudang bergambar penuh

// tinggi PERANGKAT, bukan tinggi halaman: papan ketik Android (obrolan dengan owner) memendekkan halaman, layarnya tidak boleh berganti karena itu
const LEBAR = '(min-width: 900px) and (min-device-height: 540px) and (orientation: landscape)';
const PERLU_ISI = { uang: 1, uangKurang: 1, qris: 1, murah: 1, orang: 1, namaBaru: 1, bon: 1 };   // halaman yang butuh keranjang berisi
const SATUAN = { liter: 'liter', karung: 'karung', bungkus: 'bungkus' };
const WARNA_ORANG = ['#ffe08a', '#bcdcff', '#c5eccd', '#ffd6ad', '#dccbff', '#b9ebe8', '#f5c0cc', '#ffc9c2'];

/**
 * d = { S, set, SBN, akun, rak(tunda), aksi (penangan layar Jual), lampu(nama), cetak(kunciNota), nyala() (saklar owner + akun), opsi (pintu app.js) }
 * → { aktif(), bisa(), gambar(), aksi, ambil(chip), asing() }
 */
export function buatTokoJualan(d) {
  const { S, set, SBN, akun, aksi: JUAL, opsi } = d;
  const lebar = typeof matchMedia === 'function' ? matchMedia(LEBAR) : { matches: false };
  if (lebar.addEventListener) lebar.addEventListener('change', () => set({}));
  const tj = () => S().tj || {};
  /** Layar toko tampil? Pekerjaan yang belum punya halaman di sini (rinci karcis, tukar, pesanan, antar, lembar dari scan QR, riwayat) → tampilan lama. */
  const aktif = () => { const s = S(); return !!d.nyala() && lebar.matches && !s.tjLama && !s.karcis && !(s.tukar && s.tukar.susulanReturId) && !s.pesananId && !s.antar && !s.lembar; };
  const ke = (layar, isi) => set({ tj: Object.assign({}, tj(), { layar, dari: tj().layar === 'kabar' ? tj().dari : tj().layar }, isi || {}), kabar: '', kabarAwas: false });
  const kini = () => S().sekarang || new Date();

  // ---------- isi toko dari stok yang hidup
  let _laku = null, _lakuUntuk = '', _isi = null, _isiRak = null, _isiLaku = null;
  function isiToko(segar) {
    const kunci = versiIsi() + '|' + hariIniIso(kini()); if (_lakuUntuk !== kunci) { _laku = J.tjLaku(kini()); _lakuUntuk = kunci; }
    const rak = d.rak(!segar); if (!_isi || _isiRak !== rak || _isiLaku !== _laku) { _isi = J.tjSusun(rak, L.aturWadah().daftar, _laku); _isiRak = rak; _isiLaku = _laku; }
    return _isi;
  }
  const barang = () => J.tjCari(isiToko(), tj().id);
  const bebas = (x) => { L.sinkronKeranjang(S()); const m = L.maksUntuk(x.chip); return m === null ? Infinity : Math.floor(Number(m) * 100 + 1e-6) / 100; };
  const tagihan = () => L.hitungTagihan(S());
  const terima = () => Math.round(S().uang || 0);
  /** Lembaran yang diketuk — hanya berlaku selama jumlahnya memang uang di keranjang (kartu pelanggan ditempel → uang kosong lagi, hitungan lembar ikut). */
  const lembarKini = () => { const lb = tj().lembar || {}; return !tj().pas && J.tjJumlahLembar(lb) === terima() ? lb : {}; };
  const kurangBayar = () => Math.max(0, tagihan().perlu - terima());
  const namaBeli = () => (S().pelanggan ? ntTampil(S().pelanggan) : '');
  const teksBaris = (t) => (t.jenis === 'literan' ? (t.dariWadah || t.merkSumber) + ' × ' + J.tjTeksJumlah(t.jumlah) + ' liter' : t.jenis === 'karung' ? t.merkSumber.replace(/ (25|50) kg$/, '') + ' ' + (t.beratKarungAcuan || 50) + ' kg × ' + J.tjTeksJumlah(t.jumlah)
    : t.jenis === 'kemasan' ? t.namaProduk + ' ' + String(t.ukuranKemasan).replace('.', ',') + ' kg × ' + J.tjTeksJumlah(t.jumlah) : (t.label || t.namaProduk || 'Barang') + ' × ' + J.tjTeksJumlah(t.jumlah));

  // ---------- potongan markup
  const tb = (isi, aksi, v, kelas, o) => h`<button type="button" data-aksi="${aksi}" data-v="${v === undefined || v === null ? '' : v}" data-k="${(o && o.k) || aksi + '-' + (v === undefined || v === null ? '' : v)}" class="${kelas || ''}" style="${(o && o.gaya) || ''}">${isi}</button>`;
  const kepala = (judul, kiri, kanan) => h`<div class="tj-kepala" data-k="tj-kepala">${kiri || ''}<h1>${judul}</h1>${kanan || ''}</div>`;
  const mundur = (layar) => tb('← Mundur', 'tjKe', layar, '', { k: 'mundur' });
  const batal = () => (S().keranjang.length || S().tukar ? tb('Batal', 'tjTanyaBatal', '', '', { k: 'batal' }) : '');
  // data-k beda per halaman → halaman baru = elemen baru, animasi masuknya berjalan sekali; ketukan di halaman yang sama tidak mengulangnya
  const utama = (nama, kelas, isi) => h`<div class="tj-utama ${kelas}" data-k="tj-u-${nama}">${isi}</div>`;
  const kotak = (warna, judul, angka, bawah) => h`<div class="tj-kotak" style="background: var(--${warna})"><h2>${judul}</h2>${angka ? h`<strong>${angka}</strong>` : ''}${bawah || ''}</div>`;
  const bilang = (k) => h`<p class="tj-bilang">Bilang ke pembeli: “${k}”</p>`;
  const kata = (k) => h`<p class="tj-bilang ${String(k).length > 130 ? 'tj-banyak' : ''}">${k}</p>`;
  const dua = (a, b) => h`<div class="tj-dua">${a}${b}</div>`;
  const abu = (isi, aksi, v) => tb(isi, aksi, v, 'tj-tombol2');
  const ya = (isi, aksi, v, redup) => tb(isi, aksi, v, 'tj-ya' + (redup ? ' tj-redup' : ''));
  const satu = (tombol) => h`<div class="tj-dua">${tombol}</div>`;
  const pintu = (di) => { const n = isiToko().perluIsi;
    return h`<div class="tj-pintu" data-k="tj-pintu">${[['jual', 'Jualan'], ['meja', 'Meja uang'], ['gudang', 'Gudang']].map(([k, a]) => h`<button type="button" data-aksi="tjPergi" data-v="${k}" data-k="pintu-${k}" aria-pressed="${di === k ? 'true' : 'false'}">${mentah(G.ikon[k])}<span>${a}</span>${k === 'gudang' && n ? h`<i>${n}</i>` : ''}</button>`)}</div>`; };
  const papan = (nama, judul, nilai, tambah, lanjut, siap) => utama(nama, 'tj-tuts', h`<div class="tj-layar"><p>${judul}</p><strong>${nilai}</strong>${ya('LANJUT', lanjut, '', !siap)}</div>
    ${papanAngka(tambah)}`);
  const papanAngka = (tambah) => h`<div class="tj-papan">${['1', '2', '3', '4', '5', '6', '7', '8', '9', tambah, '0', 'Hapus'].map((k, i) => (k ? tb(k, 'tjTuts', k) : h`<span data-k="tuts-kosong-${i}"></span>`))}</div>`;
  const papanHuruf = (nama, saran, lanjut, siap) => utama(nama, 'tj-nama', h`<div class="tj-tulis"><strong>${tj().nama ? tj().nama : h`<i>Tulis namanya</i>`}<u></u></strong>${ya('LANJUT', lanjut, '', !siap)}</div>${saran || h`<div class="tj-dua"></div>`}
        <div class="tj-huruf">${['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM'].map((b, i) => h`<div>${[...b].map((k) => tb(k, 'tjHuruf', k))}${i === 2 ? tb('Hapus', 'tjHuruf', 'Hapus', 'tj-panjang') : ''}</div>`)}<div>${tb('Spasi', 'tjHuruf', ' ')}</div></div>`);
  const lembarUang = (lb, aksi) => h`<div class="tj-lembar">${J.TJ_LEMBAR.map(([u, w]) => tb(h`<span>${ANGKA(u)}</span>${lb[u] ? h`<i data-k="lb-${u}-${lb[u]}" class="tj-baru">${lb[u]}×</i>` : ''}`, aksi, u, u === 500 ? 'tj-koin' : '', { gaya: '--w: ' + w }))}</div>`;
  const wajah = (nama, w) => h`<em style="--w: ${w}">${nama}</em>`;
  const warnaOrang = (n) => WARNA_ORANG[[...String(n || '')].reduce((a, k) => (a * 31 + k.codePointAt(0)) % 997, 3) % WARNA_ORANG.length];
  const kotakHarga = (x) => (x.habis ? G.kotakKayu(x.nama, 0.02, 'HABIS', '#c1271b') : G.kotakKayu(x.nama, x.isi === null ? 0.7 : x.isi, ANGKA(x.harga)));
  /** Baris pilihan jenis beras di atas daftar (Karung, Bungkusan, daftar karung di Gudang). */
  const pilJenis = (P, aksi) => (P.pil.length ? h`<div class="tj-jenis${P.pil.length > 6 ? ' tj-rapat' : ''}" data-k="tj-jenis">${P.pil.map(([j, n]) => h`<button type="button" data-aksi="${aksi}" data-v="${j}" data-k="pj-${j || 'semua'}" aria-pressed="${P.aktif === j ? 'true' : 'false'}">${J.tjTeksJenis(j)} · ${n}</button>`)}</div>` : '');
  const petakBungkus = (gambar, a, b, aksi, v, kelas) => tb(h`${mentah(gambar)}<span class="tj-tengah"><b>${a}</b><span>${b}</span></span>`, aksi, v, 'tj-polos tj-bergambar' + (kelas || ''));
  const merek = (nama) => J.tjMerek(isiToko()).find((m) => m.nama === nama) || null;
  const banyakUkuran = (x) => { const m = x.jenis === 'bungkus' ? merek(x.nama) : null; return !!m && m.isi.length > 1; };
  const gambarBarang = (x) => (x.jenis === 'karung' ? G.satuKarung(x.nama, x.kg) : x.jenis === 'bungkus' ? G.satuBungkus(x.nama, x.kg) : x.chip.wadahLiteran ? G.kotakKayu(x.nama, 0.8, ANGKA(x.harga)) : G.karungBuka(x.nama, ANGKA(x.harga)));

  // ---------- pertanyaan ke owner = struk yang diparkir + permintaan bon yang sudah dikirim
  function tunggu() {
    const s = S(); return (s.antrean || []).map((a) => {
      const b = a.beku; const T = L.hitungTagihan(Object.assign({}, s, { keranjang: b.items, pelanggan: b.pelanggan, cara: b.cara, uang: b.uang, potongan: b.potongan, tukar: b.tukar, antar: b.antar, pesananId: b.pesananId }));
      const n = b.cara === 'Kredit' ? T.total : T.kurang; const m = b.pelanggan ? FK.fkMintaTerakhir(akun(), b.pelanggan) : null; const cocok = m && n > 0 && ((m.status || 'menunggu') === 'menunggu' || String(m.diputusTanggal || m.tanggal) === hariIniIso(kini())) && Math.round(Number(m.nominal) || 0) >= n ? m : null;
      const boleh = !!(n > 0 && b.pelanggan && FK.fkSetujuUntuk(akun(), b.pelanggan, n, hariIniIso(kini())));
      return { id: a.id, nama: b.pelanggan ? ntTampil(b.pelanggan) : 'Pembeli tadi', n: n || T.perlu, total: T.perlu, status: boleh ? 'boleh' : cocok && cocok.status === 'ditolak' ? 'tidak' : cocok && (cocok.status || 'menunggu') === 'menunggu' ? 'tunggu' : 'simpan', alasan: cocok ? String(cocok.alasanTolak || cocok.catatan || '') : '' };
    });
  }
  const tandaTunggu = () => { const d0 = tunggu(); if (!d0.length) return ''; const j = d0.filter((x) => x.status === 'boleh' || x.status === 'tidak').length; const n = d0.filter((x) => x.status === 'tunggu').length;
    return tb(j ? 'Owner sudah jawab' : n ? 'Menunggu owner (' + d0.length + ')' : 'Disimpan (' + d0.length + ')', 'tjTunggu', '', j ? 'tj-jawab' : 'tj-nunggu', { k: 'tanda-tunggu' }); };

  // ---------- HALAMAN
  const LAYAR = {
    beras: () => { const T = isiToko(); const lagi = S().keranjang.length > 0; const tukar = S().tukar;
      return h`${kepala(lagi ? 'Tambah beras apa?' : tukar ? 'Tukar ' + RP(tukar.kredit) + ' jadi beras apa?' : 'Pembeli beli apa?', lagi ? mundur('uang') : '', h`${batal()}${lagi || tukar ? '' : h`${tandaTunggu()}${KERJA.tandaJawab()}`}${tb(h`${mentah(G.ikon.hitung)}<span>Ketik harga</span>`, 'tjKetik', '', 'tj-alat')}`)}
      ${utama('beras', 'tj-toko', h`<div class="tj-belakang">${tb(mentah(G.tumpukKarung()), 'tjDekat', 'karung', 'tj-benda')}${T.buka.map((x) => tb(mentah(G.karungBuka(x.nama, ANGKA(x.harga))), 'tjAmbil', x.id, 'tj-benda'))}${Array.from({ length: J.TJ_KARUNG_BUKA - T.buka.length }, (_, i) => h`<span data-k="buka-kosong-${i}"></span>`)}${T.liter.length ? tb(mentah(G.karungLain([T.liter[0].nama, (T.liter[1] || T.liter[0]).nama])), 'tjDekat', 'liter', 'tj-benda') : h`<span data-k="lain-kosong"></span>`}${tb(mentah(G.rakBungkus()), 'tjDekat', 'bungkus', 'tj-benda')}</div>
        <div class="tj-depan">${T.kotak.map((x) => tb(mentah(kotakHarga(x)), 'tjAmbil', x.id, 'tj-benda' + (x.habis ? ' tj-habis' : '')))}</div>`)}
      ${lagi || tukar ? '' : pintu('jual')}`; },
    dekat: () => { const T = isiToko(); const j = tj().jenis || 'karung'; const hal = Number(tj().hal) || 0; const K = j === 'karung'; const M = j === 'bungkus';
      const Z = J.tjSaring(M ? J.tjMerek(T) : T[j], M ? (m) => J.tjJenisBarang(m.ada[0]) : J.tjJenisBarang, tj().jb); const P = J.tjHalaman(Z.daftar, hal); if (!M) P.isi = J.tjJajar(P.isi);
      const kiri = hal ? tb('← Mundur', 'tjHal', hal - 1, '', { k: 'mundur' }) : mundur('beras');
      if (!P.isi.length) return h`${kepala(K ? 'Karung' : j === 'liter' ? 'Beras lain' : 'Bungkusan', kiri)}${utama('dekat-kosong', 'tj-beres', h`${kotak('merah', K ? 'Karungnya habis' : j === 'liter' ? 'Tidak ada beras lain' : 'Bungkusannya habis', '', kata('Pilih beras lain dari toko.'))}${satu(ya('PILIH BERAS LAIN', 'tjKe', 'beras'))}`)}`;
      return h`${kepala(j === 'liter' ? 'Beras lain yang mana?' : K ? 'Karung yang mana?' : 'Bungkusan yang mana?', kiri)}${j === 'liter'
        ? utama('dekat-liter' + hal, 'tj-tebak' + (Z.pil.length ? ' tj-berjenis' : ''), h`${pilJenis(Z, 'tjSaringJenis')}<div class="tj-calon tj-n${P.isi.length > 8 ? 12 : P.isi.length > 2 ? 3 : P.isi.length}">${P.isi.map((x) => tb(mentah(G.karungBuka(x.nama, ANGKA(x.harga))), 'tjAmbil', x.id, 'tj-polos tj-bergambar'))}${P.lain ? petakBungkus(G.ikon.lagi, 'Yang lain', P.lain + ' lagi', 'tjHal', hal + 1) : ''}</div>`)
        : M ? utama('dekat-bungkus' + hal, 'tj-tebak tj-tanpakaki' + (Z.pil.length ? ' tj-berjenis' : ''), h`${pilJenis(Z, 'tjSaringJenis')}<div class="tj-calon tj-n${J.tjKisi(Z.pil.length ? Z.pil[0][1] : P.isi.length + (P.lain ? 1 : 0))}">${P.isi.map((m) => petakBungkus(G.bungkusNama(m.nama), m.nama, m.ada.map((x) => String(x.kg).replace('.', ',')).join(' · ') + ' kilo', 'tjMerek', m.nama))}${P.lain ? petakBungkus(G.ikon.lagi, 'Yang lain', P.lain + ' lagi', 'tjHal', hal + 1) : ''}</div>`)
        : utama('dekat-' + j + hal, 'tj-rak' + (Z.pil.length ? ' tj-berjenis' : ''), h`${pilJenis(Z, 'tjSaringJenis')}${P.isi.map((x) => tb(h`${mentah(gambarBarang(x))}<span><b>${ANGKA(x.harga)}</b><span>${x.nama}</span></span>`, 'tjAmbil', x.id))}${P.lain ? tb(h`${mentah(G.ikon.lagi)}<span><b>Yang lain</b><span>${P.lain} lagi</span></span>`, 'tjHal', hal + 1, 'tj-lagi', { k: 'hal-lain' }) : ''}`)}`; },
    // satu merek bungkusan → ukurannya (owner 25 Des 2026: "ketika dia klik Putri Agri disitu ada pilihan 5/10/20 kg")
    ukuran: () => { const m = merek(tj().merek); if (!m) return LAYAR.dekat();
      return h`${kepala(m.nama + ' yang berapa kilo?', mundur('dekat'))}${utama('ukuran', 'tj-tebak tj-tanpakaki', h`<div class="tj-calon tj-sebaris tj-n${J.tjKisi(m.isi.length)}">${m.isi.map((x) => petakBungkus(G.bungkusBesar(m.nama, x.kg), String(x.kg).replace('.', ',') + ' kilo', x.habis ? 'Habis' : RP(x.harga), 'tjAmbil', x.id, x.habis ? ' tj-kosong' : ''))}</div>`)}`; },
    jumlah: () => { const x = barang(); if (!x) return LAYAR.beras(); const sisa = bebas(x); const liter = x.jenis === 'liter'; const pilihan = !liter && sisa < 1 ? [0.5] : J.TJ_JUMLAH[x.jenis]; const dariToko = isiToko().kotak.concat(isiToko().buka).some((y) => y.id === x.id);
      return h`${kepala('Berapa ' + SATUAN[x.jenis] + '?', banyakUkuran(x) ? tb('← Mundur', 'tjMerek', x.nama, '', { k: 'mundur' }) : dariToko || tj().jenis === x.jenis ? tb('← Mundur', 'tjKe', dariToko ? 'beras' : 'dekat', '', { k: 'mundur' }) : tb('← Mundur', 'tjDekat', x.jenis, '', { k: 'mundur' }))}${utama('jumlah', 'tj-jumlah', h`<div class="tj-pilihan">${mentah(gambarBarang(x))}${liter ? mentah(G.tuang(x.nama)) : h`<b>${x.nama} ${x.kg} kg</b><span>${RP(x.harga)}</span>`}</div>
        <div class="tj-angka">${pilihan.map((n) => tb(h`<b>${J.tjTeksJumlah(n)}</b>${liter ? h`<i class="tj-kaleng">${mentah(G.kaleng(n))}</i>` : ''}<span>${n > sisa ? 'tinggal ' + J.tjTeksJumlah(sisa) : RP(J.tjBulat(n * x.harga))}</span>`, 'tjJumlah', n, n > sisa ? 'tj-kosong' : ''))}${tb('Jumlah lain', 'tjLain', '', 'tj-lebar')}</div>`)}`; },
    lain: () => { const x = barang(); if (!x) return LAYAR.beras(); const k = tj().ketik || '';
      return h`${kepala('Berapa ' + SATUAN[x.jenis] + '?', mundur('jumlah'))}${papan('lain', x.nama + (x.kg ? ' ' + x.kg + ' kg' : ''), (k || '0') + ' ' + SATUAN[x.jenis], x.jenis === 'bungkus' ? '' : ',', 'tjPakaiLain', J.tjNilai(k) > 0)}`; },
    ketik: () => { const n = J.tjNilai(tj().ketik); return h`${kepala('Ketik harganya', mundur('beras'))}${papan('ketik', 'Harga satu beras saja', RP(n), '000', 'tjPakaiHarga', n > 0)}`; },
    tebak: () => { const n = J.tjNilai(tj().ketik); const a = J.tjTebak(isiToko(), n);
      return h`${kepala(a.length ? RP(n) + ' itu beras yang mana?' : 'Tidak ada beras yang pas ' + RP(n), mundur('ketik'))}${utama('tebak', 'tj-tebak', h`<div class="tj-calon tj-n${a.length || 1}">${a.length ? a.map((c) => tb(h`${mentah(gambarBarang(c.x))}<span><b>${c.x.nama}${c.x.kg ? ' ' + c.x.kg + ' kg' : ''}</b><span>${J.tjTeksJumlah(c.q)} ${SATUAN[c.x.jenis]}</span></span>`, 'tjCalon', c.x.id + '#' + c.q)) : h`<p class="tj-bilang tj-gelap" data-k="tebak-kosong">Mungkin harganya salah ketik, atau berasnya jarang laku.</p>`}</div>
        ${dua(abu(a.length ? 'Bukan ini. Pilih dari toko' : 'Pilih dari toko', 'tjKe', 'beras'), abu('Ketik lagi', 'tjKetik'))}`)}`; },
    uang: () => { const s = S(); const T = tagihan(); const k = terima() - T.perlu; const lb = lembarKini(); const M = J.tjMurah(s.keranjang, akun()); const tk = s.tukar; const kasih = T.perlu < 0; const hemat = tk ? 0 : Math.max(0, M.asli - T.total);
      return h`${kepala(kasih ? 'Berasnya lebih murah' : 'Pembeli kasih uang berapa?', tb('← Mundur', 'tjMundurUang', '', '', { k: 'mundur' }), h`${tb(s.pelanggan ? 'Ganti nama' : 'Nama pembeli', 'tjNama')}${batal()}`)}${utama('uang', 'tj-uang', h`${kasih ? kotak('biru', 'Ambil dari laci, kasih ke pembeli', RP(-T.perlu), h`<div class="tj-kasih">${J.tjPecah(-T.perlu).map(([u, w, x]) => h`<span data-k="tk-${u}" style="--w: ${w}">${x > 1 ? x + ' × ' : ''}${ANGKA(u)}</span>`)}</div>`) : h`<div class="tj-kiri">${lembarUang(lb, 'tjUang')}
          <div class="tj-dua">${tb('Uangnya pas', 'tjPas')}${tb('Hapus uang', 'tjHapusUang')}${tb('QRIS', 'tjKe', 'qris')}</div></div>`}
        <div class="tj-kanan"><div class="tj-struk" data-k="struk-${s.keranjang.length}"><ul>${s.keranjang.map((b) => h`<li data-k="li-${b.id}">${teksBaris(b.trx)}</li>`)}${hemat ? h`<li data-k="li-hemat">Dikurangi ${RP(hemat)}</li>` : ''}${tk ? h`<li data-k="li-tukar">Beras dibalikin −${RP(tk.kredit)}</li>` : ''}${s.pelanggan ? h`<li data-k="li-nama">Pembeli: ${namaBeli()}</li>` : ''}</ul><p>${kasih ? 'Lebihnya' : tk ? 'Tambah' : 'Harga'} <b>${RP(Math.abs(T.perlu))}</b></p></div>
          <div class="tj-balik ${k < 0 ? 'tj-kurang' : ''}"><span>${k < 0 ? 'Uang masih kurang' : kasih ? 'Kasih ke pembeli' : 'Kembalian'}</span><b>${RP(Math.abs(k))}</b></div>
          <div class="tj-kecil3">${tb('+ Beras', 'tjKe', 'beras')}${tk ? '' : tb('Minta murah', 'tjMintaMurah')}${k < 0 && !tk ? tb('Ngutang', 'tjNgutang') : ''}</div>
          ${ya(tj().sibuk ? 'MENCATAT…' : 'SELESAI', 'tjSelesai', '', k < 0)}</div>`)}`; },
    uangKurang: () => h`${kepala('Uangnya kurang', mundur('uang'))}${utama('uangKurang', 'tj-beres', h`${kotak('merah', terima() ? 'Masih kurang' : 'Uangnya belum diketuk', RP(kurangBayar()))}${S().tukar ? satu(ya('Tambah uangnya', 'tjKe', 'uang')) : dua(abu('Ngutang', 'tjNgutang'), ya('Tambah uangnya', 'tjKe', 'uang'))}`)}`,
    qris: () => { const p = L.hitungTagihan(Object.assign({}, S(), { cara: 'QRIS', uang: 0 })).perlu;
      return h`${kepala('Bayar pakai HP', mundur('uang'))}${utama('qris', 'tj-beres', h`${kotak('biru', 'Lihat HP pembeli', RP(p), kata('Sudah ada tulisan BERHASIL? Angkanya sama?'))}${dua(abu('Belum, tunggu', 'tjKe', 'uang'), ya(tj().sibuk ? 'MENCATAT…' : 'SUDAH BERHASIL', 'tjQrisJadi'))}`)}`; },
    murah: () => { const M = J.tjMurah(S().keranjang, akun());
      if (!M.pilihan.length) return h`${kepala('Tidak bisa dikurangi', mundur('uang'))}${utama('murah0', 'tj-beres', h`${kotak('merah', 'Harganya sudah paling murah', '', bilang('Maaf, ini sudah paling murah.'))}${satu(ya('LANJUT', 'tjKe', 'uang'))}`)}`;
      return h`${kepala('Dikurangi berapa?', mundur('uang'))}${utama('murah', 'tj-tebak', h`<div class="tj-calon tj-n${M.pilihan.length}">${M.pilihan.map((n) => tb(h`<span class="tj-tengah"><b>${RP(M.asli - n)}</b><span>kurang ${ANGKA(n)}</span></span>`, 'tjKurangi', n, 'tj-polos'))}</div><div class="tj-pesan"><b>Paling murah ${RP(M.terendah)}.</b> Minta lebih murah lagi? Bilang: “Maaf, ini sudah paling murah.”</div>`)}`; },
    orang: () => { const N = tj().untuk === 'nama';   // nama untuk nota tunai / QRIS (harga pelanggan & riwayat belanjanya ikut), bukan untuk ngutang
      const a = L.daftarPelanggan('').filter((o) => o.terdaftar || (!N && o.sisaBon > 0)).sort((x, y) => (N ? 0 : (y.sisaBon > 0) - (x.sisaBon > 0))).slice(0, J.TJ_DEPAN);   // ngutang: yang masih punya bon di depan, lalu yang terakhir belanja
      return h`${kepala(N ? 'Siapa pembelinya?' : 'Siapa yang ngutang?', mundur('uang'))}${utama('orang', 'tj-rak tj-orang', h`${a.map((o) => tb(h`${wajah(J.tjInisial(o.tampil), warnaOrang(o.kunci))}<span><b>${o.tampil}</b>${N ? '' : h`<span>${o.sisaBon > 0 ? 'Utang ' + RP(o.sisaBon) : 'Tidak ada utang'}</span>`}</span>`, 'tjOrang', o.nama, '', { k: 'orang-' + o.kunci }))}${tb(h`${wajah('?', '#ffffff')}<span><b>Orang lain</b><span>Cari atau tulis namanya</span></span>`, 'tjOrangLain', '', 'tj-lagi')}`)}`; },
    namaBaru: () => { const n = tj().nama || ''; const m = J.tjMirip(n, L.daftarPelanggan(J.tjInti(n))); const siap = !FK.fkTolakNamaBaru(n);
      return h`${kepala('Siapa nama orangnya?', mundur('orang'))}${papanHuruf('nama', h`<div class="tj-dua">${m.length ? h`<p data-k="mirip-tanya">Orang ini?</p>${m.map((o) => tb(o.tampil, 'tjOrang', o.nama, 'tj-mirip', { k: 'mirip-' + o.kunci }))}` : J.TJ_SAPAAN.map((k) => tb(k, 'tjHuruf', k))}</div>`, 'tjPakaiNama', siap)}`; },
    bon: () => { const s = S(); const kur = kurangBayar(); if (!(kur > 0)) return LAYAR.uang(); const P = putusBon(s, kur); const kiri = mundur(tj().namaBaru ? 'namaBaru' : 'orang');
      if (P.boleh) return h`${kepala('Boleh ngutang', kiri)}${utama('bon', 'tj-beres', h`${kotak('biru', namaBeli() + ' ngutang', RP(kur), P.lama > 0 ? kata('Utang lama ' + RP(P.lama) + '. Jadi semuanya ' + RP(P.lama + kur) + '.') : P.baru ? kata('Orang baru. Paling banyak ' + RP(P.batas) + '.') : '')}${satu(ya(tj().sibuk ? 'MENCATAT…' : 'CATAT UTANG', 'tjCatatUtang'))}`)}`;
      return h`${kepala(P.lagi ? 'Utangnya lewat batas' : 'Belum boleh ngutang', kiri)}${utama('bonLewat', 'tj-beres', h`${kotak('merah', namaBeli() + (P.lagi ? ' harus tambah uang' : ' harus bayar dulu'), RP(P.tambah), h`${P.lama > 0 ? kata('Utang lamanya ' + RP(P.lama) + ' belum dibayar.') : ''}${bilang(P.lagi ? 'Maaf, ngutangnya kebanyakan. Tambah uang dulu, ya.' : P.lama > 0 ? 'Maaf, belum bisa ngutang lagi. Bayar dulu, ya.' : 'Maaf, belum bisa ngutang. Bayar dulu, ya.')}`)}${dua(abu('Tanya owner', 'tjTanyaBon'), ya(P.lagi ? 'PEMBELI TAMBAH UANG' : 'PEMBELI BAYAR', 'tjKe', 'uang'))}`)}`; },
    tunggu: () => { const a = tunggu(); if (!a.length) return LAYAR.beras(); const R = { tunggu: ['…', 'Belum dijawab', '#ffe08a'], boleh: ['✓', 'Owner bilang BOLEH', '#a9dfb6'], tidak: ['✕', 'Owner bilang TIDAK', '#ffb9af'], simpan: ['‖', 'Disimpan dulu', '#fffdf8'] };
      return h`${kepala('Pembeli yang belum selesai', mundur('beras'))}${utama('tunggu', 'tj-tebak', h`<div class="tj-calon tj-n${a.length > 6 ? 12 : a.length > 2 ? 3 : a.length}">${a.slice(0, 12).map((x) => tb(h`<span class="tj-tengah"><em style="--w: #fffdf8">${R[x.status][0]}</em><b>${x.nama} ${RP(x.n)}</b><span>${R[x.status][1]}</span></span>`, 'tjTungguIni', x.id, 'tj-polos', { gaya: '--w: ' + R[x.status][2] }))}</div>`)}`; },
    tungguIni: () => { const a = tunggu(); const x = a.find((y) => y.id === tj().tunggu); if (!x) return a.length ? LAYAR.tunggu() : LAYAR.beras(); const kiri = mundur(a.length > 1 ? 'tunggu' : 'beras'); const buang = tb('Tidak jadi beli', 'tjBuangTunggu', x.id);
      if (x.status === 'boleh') return h`${kepala('Owner bilang BOLEH', kiri)}${utama('tgBoleh', 'tj-beres', h`${kotak('hijau', x.nama + ' ngutang', RP(x.n), kata('Berasnya boleh dibawa.'))}${satu(ya(tj().sibuk ? 'MENCATAT…' : 'CATAT UTANG', 'tjJalankan', x.id))}`)}`;
      if (x.status === 'tidak') return h`${kepala('Owner bilang TIDAK', kiri, buang)}${utama('tgTidak', 'tj-beres', h`${kotak('merah', x.nama + ' ngutang', RP(x.n), h`${bilang('Maaf, owner belum bisa kasih utang.')}${x.alasan ? kata('Kata owner: ' + x.alasan) : ''}`)}${satu(ya('PEMBELI BAYAR SAJA', 'tjBayarSaja', x.id))}`)}`;
      if (x.status === 'simpan') return h`${kepala('Pembeli tadi', kiri, buang)}${utama('tgSimpan', 'tj-beres', h`${kotak('biru', x.nama, RP(x.total), kata('Belanjaannya masih disimpan.'))}${satu(ya('LANJUTKAN', 'tjBayarSaja', x.id))}`)}`;
      return h`${kepala('Menunggu owner', kiri, buang)}${utama('tgTunggu', 'tj-beres', h`${kotak('biru', x.nama + ' ngutang', RP(x.n), kata('Owner belum jawab. Berasnya jangan dibawa dulu.'))}${dua(abu('Pembeli bayar saja', 'tjBayarSaja', x.id), ya('LAYANI PEMBELI LAIN', 'tjUlang'))}`)}`; },
    beres: () => { const H = tj().hasil || {}; const p = H.cara === 'Tunai' && !H.utang ? J.tjPecah(H.kembali) : [];
      const badan = H.utang ? kotak('biru', 'Tercatat', 'Utang ' + RP(H.utang), kata(H.uang ? H.nama + ' sudah bayar ' + RP(H.uang) + '.' : 'Atas nama ' + H.nama + '.'))
        : H.cara === 'QRIS' ? kotak('biru', 'Lunas pakai QRIS', RP(H.total), h`<p class="tj-bilang">Kasih berasnya.</p>`)
        : H.kembali > 0 ? kotak('biru', 'Kasih kembalian', RP(H.kembali), h`<div class="tj-kasih">${p.map(([u, w, k]) => h`<span data-k="kasih-${u}" style="--w: ${w}">${k > 1 ? k + ' × ' : ''}${ANGKA(u)}</span>`)}</div>`)
        : kotak('biru', 'Uangnya pas', 'Tidak ada kembalian', kata('Kasih berasnya.'));
      return h`${kepala('Sudah tercatat')}${utama('beres', 'tj-beres', h`${badan}<div class="tj-tiga">${tb('Salah, batalkan', 'tjTanyaBatalNota')}${tb('Cetak struk', 'tjCetak')}${ya('Pembeli berikutnya', 'tjUlang')}</div>`)}`; },
    yakin: () => { const t = tj().tanya || {}; return h`${kepala(t.judul || 'Yakin?')}${utama('yakin', 'tj-beres', h`${kotak(t.warna || 'merah', t.isi || '', t.angka || '', t.bawah ? kata(t.bawah) : '')}${dua(abu(t.tidak || 'Tidak jadi', 'tjKe', t.kembali || 'beras'), ya(t.ya || 'YA', t.aksi || 'tjUlang', t.v))}`)}`; },
    kabar: () => { const k = tj().kata || {}; const L0 = k.aksiLanjut || ['tjKe', k.ke || 'beras']; return h`${kepala(k.judul || '')}${utama('kabar', 'tj-beres', h`${kotak(k.warna || 'biru', k.isi || '', k.angka || '', k.bilang ? bilang(k.bilang) : k.bawah ? kata(k.bawah) : '')}${k.kedua ? dua(abu(k.kedua[0], k.kedua[1], k.kedua[2]), ya(k.lanjut || 'LANJUT', L0[0], L0[1])) : satu(ya(k.lanjut || 'LANJUT', L0[0], L0[1]))}`)}`; },
    meja: () => h`${kepala('Meja uang', '', h`${opsi.lonceng ? mentah(opsi.lonceng()) : ''}${KERJA.tandaJawab()}${tb('Kerjaan lain', 'tkMeja', 'lain')}<button type="button" class="tj-akun" data-pil-akun="1" data-k="tj-akun">Ganti orang</button>`)}
      ${utama('meja', 'tj-meja', h`${[['Bayar utang', 'bayarUtang', G.benda.buku], ['Ambil uang laci', 'laci', G.benda.laci], ['Nota tadi', 'nota', G.benda.nota], ['Balikin beras', 'balikin', G.benda.balik], ['Kabari owner', 'kabari', G.benda.hp], ['Tutup toko', 'tutup', G.benda.tutup]].map(([a, v, g]) => tb(h`${mentah(g)}<strong>${a}</strong>`, 'tkMeja', v, 'tj-benda'))}`)}${pintu('meja')}`,
    gudang: () => { const T = isiToko(); return h`${kepala('Isi wadah yang mana?')}${utama('gudang', 'tj-gudang', h`<div class="tj-depan">${T.kotak.map((x) => { const isi = x.habis || x.perluIsi; return tb(mentah(G.kotakBelah(x.nama, x.habis ? 0.03 : x.isi === null ? 0.5 : x.isi, isi ? 'ISI!' : '', '#c1271b')), 'tkWadah', x.chip.kunci, 'tj-benda' + (isi ? ' tj-minta' : ''), { k: 'gd-' + x.id }); })}</div>
        <div class="tj-samping">${tb(h`${mentah(G.benda.truk)}<strong>Barang datang</strong>`, 'tkMeja', 'masuk', 'tj-benda')}${tb(h`${mentah(G.benda.bongkar)}<strong>Bongkar karung</strong>`, 'tkMeja', 'adukan', 'tj-benda')}</div>`)}${pintu('gudang')}`; },
  };

  /** Boleh ngutang sebesar kur? Satu pertanyaan dengan mesin nota (kunciKr1 + persetujuan owner). lagi = masih boleh berapa; tambah = uang yang harus ditambah. */
  function putusBon(s, kur) {
    const I = FK.fkInfoKredit(s.pelanggan) || {}; const lama = Math.max(0, Number(I.sisa) || 0); const batas = Number(I.batas) || 0; const boleh = !L.alasanKunciKredit(s, kur);
    const ruang = Math.floor(Math.max(0, batas - lama) / 500) * 500; const lagi = !boleh && ruang > 0 && ruang < kur && !L.kunciKr1(s.pelanggan, ruang) ? ruang : 0;
    return { boleh, lama, batas, baru: I.sumber === 'baru', lagi, tambah: J.tjBulat(kur - lagi) };
  }

  const KERJA = buatTokoKerja({ S, SBN, set, tj, ke, kini, akun, opsi, d, beri: (x) => beri(x), tb, kepala, mundur, utama, kotak, kata, dua, abu, ya, satu, papan, papanAngka, papanHuruf, pintu, lembarUang, isiToko, pilJenis, warnaOrang, batalNota: () => aksi.tjTanyaBatalNota() });
  Object.assign(LAYAR, KERJA.LAYAR);

  function gambar() {
    const s = S(); let nama = tj().layar || (s.keranjang.length ? 'uang' : 'beras'); if (!LAYAR[nama] || (PERLU_ISI[nama] && !s.keranjang.length)) nama = 'beras'; if (KERJA.LAYAR[nama] && !KERJA.adaDraf()) nama = 'meja';
    if (nama === 'bon' && !s.pelanggan) nama = 'orang';
    const awas = opsi.statusAwas ? opsi.statusAwas() : ''; const simulasi = opsi.simulasi && opsi.simulasi();
    return h`<div class="tj ${tj().sibuk ? 'tj-sibuk' : ''}" data-k="tj">
      ${awas ? h`<div class="tj-pita" data-k="tj-awas">${/^TANPA INTERNET/.test(awas) ? 'Internet mati. Tetap bisa jualan, notanya terkirim sendiri nanti.' : awas}</div>` : simulasi ? h`<div class="tj-pita" data-k="tj-sim">SIMULASI — nota di sini tidak masuk ke data toko</div>` : ''}
      ${s.kabar && s.kabarAwas && nama !== 'kabar' ? h`<button type="button" class="tj-pita tj-merah" data-aksi="tutupKabar" data-k="tj-kabar">${s.kabar} — ketuk untuk menutup</button>` : ''}
      ${LAYAR[nama]()}</div>`;
  }

  // ---------- KETUKAN
  const beri = (kt) => ke('kabar', { kata: kt, sibuk: false });
  const kosong = { uang: 0, cara: 'Tunai', lembar: null };
  /** Harga kembali ke katalog: tiap barang yang masuk / keluar mengulang hitungan "minta murah" dari awal. */
  function lepasMurah(s) {
    let kr = s.keranjang; kr.filter((b) => b.trx.nego && !b.trx.negoSetujuId).forEach((b) => { const dasar = kr.map((x) => (x.id === b.id ? { id: x.id, trx: Object.assign({}, x.trx, { hargaPas: undefined }) } : x));
      const r = L.terapkanNego(Object.assign({}, s, { keranjang: dasar, negoAlasan: '' }), b.id, b.trx.hargaAsli); if (r.keranjang) kr = r.keranjang; });
    return kr;
  }
  function stokKurang(x, sisa) {
    const liter = x.jenis === 'liter'; const kotakToko = !!x.chip.wadahLiteran; const adik = !(sisa > 0) && banyakUkuran(x); if (adik) set({ tj: Object.assign({}, tj(), { merek: x.nama }) });
    return beri({ judul: sisa > 0 ? 'Berasnya kurang' : 'Berasnya habis', isi: x.nama + (x.kg ? ' ' + x.kg + ' kg' : ''), angka: sisa > 0 ? 'Tinggal ' + J.tjTeksJumlah(sisa) + ' ' + SATUAN[x.jenis] : 'Habis', warna: 'merah', bawah: kotakToko ? 'Isi dulu wadahnya, baru bisa dijual.' : sisa > 0 ? 'Tanya pembeli, mau segitu saja?' : liter ? 'Pilih beras lain dari toko.' : adik ? 'Tawarkan ukuran yang lain.' : 'Pilih yang lain.',
      kedua: kotakToko ? ['Isi wadahnya', 'tkWadah', x.chip.kunci] : null, lanjut: sisa > 0 ? 'KURANGI JUMLAHNYA' : adik ? 'PILIH UKURAN LAIN' : 'PILIH BERAS LAIN', ke: sisa > 0 ? 'jumlah' : adik ? 'ukuran' : 'beras' });
  }
  function tambah(x0, q) {
    const T = isiToko(true); const x = J.tjCari(T, x0.id) || x0; const sisa = bebas(x); if (!(q > 0)) return undefined; set({ tj: Object.assign({}, tj(), { id: x.id }) });
    if (q > sisa) return stokKurang(x, sisa); if (x.jenis === 'karung' && (q * 2) % 1 !== 0) return beri({ judul: 'Tidak bisa', isi: 'Karung dijual utuh atau setengah', angka: '½ · 1 · 1½', warna: 'merah', ke: 'jumlah' });
    const s = SBN(); const r = L.masukkan(Object.assign({}, s, { keranjang: lepasMurah(s), pilih: x.chip, ketik: '' }), q);
    if (r.kabarAwas || !r.keranjang) return beri({ judul: 'Belum bisa masuk', isi: x.nama, bawah: r.kabar, warna: 'merah', ke: 'beras' });
    return set(Object.assign({}, r, { kabar: '', kabarAwas: false, uang: 0, cara: 'Tunai', tj: { layar: 'uang', lembar: {}, id: x.id, jenis: tj().jenis, hal: tj().hal } }));
  }
  /** SATU jalan mencatat: mesin nota layar Jual (catatNota). Berhasil = nota terakhirnya berganti; selain itu sebabnya ditampilkan & belanjaannya tetap ada. */
  async function catat(gagalKe) {
    const s = S(); const T = L.hitungTagihan(s); const lama = s.notaTerakhir ? s.notaTerakhir.trxId : null; const utang = L.bonKeranjang(s, T);
    const hasil = { cara: s.cara, total: T.total, uang: s.cara === 'Tunai' ? T.uang : 0, kembali: T.kembalian, utang, nama: namaBeli() };
    set({ tj: Object.assign({}, tj(), { sibuk: true }) });
    try { await JUAL.catatNota(false); } finally { if (tj().sibuk) set({ tj: Object.assign({}, tj(), { sibuk: false }) }); }
    const n = S().notaTerakhir; if (n && n.trxId && n.trxId !== lama) { set({ tj: { layar: 'beres', hasil: Object.assign(hasil, { trxId: n.trxId }) } }); return true; }
    const sebab = S().kabar; set({ cara: 'Tunai', uang: J.tjJumlahLembar(tj().lembar) }); beri({ judul: 'Belum tercatat', isi: 'Notanya belum masuk', bawah: sebab || 'Coba sekali lagi.', warna: 'merah', lanjut: 'KEMBALI', ke: gagalKe || 'uang' }); return false;
  }
  const kunciNota = () => { const H = tj().hasil || {}; return H.trxId || H.grupNota || H.id ? { trxId: H.trxId || null, grupNota: H.grupNota || null, id: H.id || null } : null; };
  const asalBatal = () => (tj().hasil || {}).dari || 'beres';
  /** Uang yang sudah diketuk tetap dipakai sesudah nama pembeli dipilih / dilepas (ganti nama menghitung ulang harga & mengosongkan uang). */
  function pakaiNama(nama) {
    const uang = S().uang; const g = L.gantiPelanggan(SBN(), nama); const kunci = kunciPelanggan(nama);
    // bon lama TIDAK diikutkan diam-diam ke nota ini (di sini orangnya sedang ngutang, bukan membayar)
    set(Object.assign({}, g, { kabar: '', kabarAwas: false, cara: 'Tunai', uang, bonLama: kunci ? { untuk: kunci, sentuh: true, nota: [], nominal: '' } : null }));
  }

  const aksi = {
    tjKe: ({ v }) => { if (v === 'orang' || v === 'uang') { if (v === 'orang' && S().pelanggan) pakaiNama(''); if (S().cara !== 'Tunai') set({ cara: 'Tunai', uang: J.tjJumlahLembar(tj().lembar) }); } ke(v); },
    tjPergi: ({ v }) => ke({ jual: 'beras', meja: 'meja', gudang: 'gudang' }[v] || 'beras'),
    tjUlang: () => set({ tj: { layar: 'beras' }, kabar: '', kabarAwas: false }),
    tjKembali: () => set({ tjLama: false, jalur: 'sering', lembar: null, kabar: '' }),   // dari tampilan lama ke layar toko
    tjDekat: ({ v }) => ke('dekat', { jenis: v, hal: 0, jb: '' }),
    tjSaringJenis: ({ v }) => ke('dekat', { jb: v, hal: 0 }),
    tjMerek: ({ v }) => { const m = merek(v); if (!m) return ke('dekat', { jenis: 'bungkus' }); if (m.isi.length === 1) return aksi.tjAmbil({ v: m.isi[0].id }); ke('ukuran', { jenis: 'bungkus', merek: v }); },
    tjHal: ({ v }) => ke('dekat', { hal: Math.max(0, Number(v) || 0) }),
    tjAmbil: ({ v }) => { const x = J.tjCari(isiToko(), v); if (!x) return; set({ tj: Object.assign({}, tj(), { id: v, merek: x.nama }, tj().jenis === x.jenis ? {} : { jenis: x.jenis, hal: 0, jb: '' }) }); if (x.habis) stokKurang(x, 0); else ke('jumlah', { ketik: '' }); },
    tjJumlah: ({ v }) => { const x = barang(); if (x) tambah(x, Number(v)); },
    tjLain: () => ke('lain', { ketik: '' }),
    tjPakaiLain: () => { const x = barang(); const q = J.tjNilai(tj().ketik); if (x && q > 0) tambah(x, q); },
    tjKetik: () => ke('ketik', { ketik: '' }),
    tjTuts: ({ v }) => ke(tj().layar, { ketik: J.tjAngka(tj().ketik, v, tj().layar === 'lain' || KERJA.koma(tj().layar)) }),
    tjPakaiHarga: () => { if (J.tjNilai(tj().ketik) > 0) ke('tebak'); },
    tjCalon: ({ v }) => { const i = String(v).lastIndexOf('#'); const x = J.tjCari(isiToko(), String(v).slice(0, i)); if (x) tambah(x, Number(String(v).slice(i + 1))); },
    tjUang: ({ v }) => { const n = Number(v); const lb = Object.assign({}, lembarKini()); lb[n] = (lb[n] || 0) + 1; set({ uang: J.tjJumlahLembar(lb), cara: 'Tunai', kabar: '', kabarAwas: false, tj: Object.assign({}, tj(), { layar: 'uang', lembar: lb, pas: false }) }); },
    tjPas: () => set(Object.assign({ cara: 'Tunai' }, L.uangPas(S()), { kabar: '', kabarAwas: false, tj: Object.assign({}, tj(), { layar: 'uang', lembar: {}, pas: true }) })),
    tjHapusUang: () => set({ uang: 0, tj: Object.assign({}, tj(), { lembar: {}, pas: false }) }),
    // Mundur dari uang = barang terakhir dikeluarkan, kembali ke halaman jumlahnya
    tjMundurUang: () => { const s = SBN(); const b = s.keranjang[s.keranjang.length - 1]; if (!b) return ke('beras'); const id = ngKunciBarang(b.trx); const kr = lepasMurah(s); const r = L.hapusBaris(Object.assign({}, s, { keranjang: kr }), b.id);
      set(Object.assign({}, r, { uang: 0, cara: 'Tunai', kabar: '', kabarAwas: false, tj: Object.assign({}, tj(), { layar: 'jumlah', id, lembar: {}, pas: false, ketik: '' }) })); return undefined; },
    tjSelesai: async () => { if (tj().sibuk) return; const T = tagihan(); if (terima() < T.perlu) { ke('uangKurang'); return; } await catat('uang'); },
    tjQrisJadi: async () => { if (tj().sibuk) return; set(L.pilihCara(S(), 'QRIS')); await catat('qris'); },
    tjMintaMurah: () => { const s = SBN(); const kr = lepasMurah(s); if (kr !== s.keranjang) set({ keranjang: kr }); if (tj().pas) set({ uang: 0, tj: Object.assign({}, tj(), { pas: false }) }); ke('murah'); },
    tjKurangi: ({ v }) => {
      const s = SBN(); const a = akun(); const n = Number(v); const M = J.tjMurah(s.keranjang, a); const B = J.tjBagiPotongan(s.keranjang, n, a); let kr = s.keranjang; let gagal = B ? '' : 'Harganya sudah paling murah.';
      (B || []).forEach((x) => { if (gagal) return; const dasar = kr.map((b) => (b.id === x.id ? { id: b.id, trx: Object.assign({}, b.trx, { hargaPas: x.pas }) } : b)); const r = L.terapkanNego(Object.assign({}, s, { keranjang: dasar, negoAlasan: 'minta murah' }), x.id, x.satuan);
        if (r.keranjang) kr = r.keranjang; else gagal = r.kabar || 'Harganya sudah paling murah.'; });
      if (!gagal && L.hitungTagihan(Object.assign({}, s, { keranjang: kr, cara: 'Tunai' })).total !== M.asli - n) gagal = 'Harganya tidak bisa dibuat pas segitu.';
      if (gagal) return beri({ judul: 'Tidak bisa dikurangi', isi: 'Harganya tetap ' + RP(M.asli), bawah: gagal, warna: 'merah', ke: 'uang' });
      return set({ keranjang: kr, negoMinta: null, negoAlasan: '', uang: 0, cara: 'Tunai', kabar: '', kabarAwas: false, tj: Object.assign({}, tj(), { layar: 'uang', lembar: {}, pas: false }) });
    },
    tjNgutang: () => { const t = tombolAkun(akun(), 'jualBon'); if (!t.boleh) return beri({ judul: 'Harus bayar dulu', isi: 'Yang jaga sekarang belum boleh kasih utang', bilang: 'Maaf, bayar dulu, ya.', warna: 'merah', ke: 'uang' });
      if (tj().pas) set({ uang: 0, tj: Object.assign({}, tj(), { pas: false }) }); if (!(kurangBayar() > 0)) return ke('uang'); return ke(S().pelanggan ? 'bon' : 'orang', { untuk: '' }); },
    /** Nama untuk nota yang dibayar: harga pelanggan, cap, dan riwayat belanjanya ikut. "Uang pas" dihitung ulang karena harganya bisa berubah. */
    tjNama: () => { if (tj().pas) set({ uang: 0, tj: Object.assign({}, tj(), { pas: false }) }); if (S().pelanggan) pakaiNama(''); return ke('orang', { untuk: 'nama' }); },
    tjOrang: ({ v }) => { pakaiNama(v); if (tj().untuk === 'nama') ke('uang', { untuk: '' }); else ke('bon', { namaBaru: tj().layar === 'namaBaru' }); },
    tjOrangLain: () => ke('namaBaru', { nama: '' }),
    tjHuruf: ({ v }) => ke(tj().layar, { nama: J.tjHuruf(tj().nama, v) }),
    tjPakaiNama: () => { const n = String(tj().nama || '').trim(); if (FK.fkTolakNamaBaru(n)) return beri({ judul: 'Namanya belum jelas', isi: 'Tulis nama orangnya', bawah: 'Misalnya: Bu Ratna.' + (tj().untuk === 'nama' ? '' : ' Tanpa nama, utangnya tidak bisa ditagih.'), warna: 'merah', ke: 'namaBaru' });
      const ada = J.tjPersis(n, L.daftarPelanggan(n)); pakaiNama(ada ? ada.nama : n); return tj().untuk === 'nama' ? ke('uang', { untuk: '' }) : ke('bon', { namaBaru: true }); },
    tjCatatUtang: async () => { if (tj().sibuk) return; if (!(terima() > 0)) set(Object.assign({}, L.pilihCara(S(), 'Kredit'))); await catat('bon'); },
    tjTanyaBon: async () => {
      if (tj().sibuk) return; const nama = namaBeli(); const n = kurangBayar(); if (!(terima() > 0)) set(L.pilihCara(S(), 'Kredit'));
      set({ tj: Object.assign({}, tj(), { sibuk: true }) }); try { await JUAL.mintaKredit(); } finally { set({ tj: Object.assign({}, tj(), { sibuk: false }) }); }
      const s = S(); if (s.kabarAwas && !FK.fkMenungguSaya(akun(), s.pelanggan, L.bonKeranjang(s))) { const sebab = s.kabar; set({ cara: 'Tunai', uang: J.tjJumlahLembar(tj().lembar) }); beri({ judul: 'Belum bisa ditanyakan', isi: 'Pembeli harus bayar dulu', bawah: sebab, warna: 'merah', ke: 'uang' }); return; }
      set(L.parkir(S())); beri({ judul: 'Sudah ditanyakan', isi: nama + ' mau ngutang', angka: RP(n), bawah: 'Owner sudah dikabari. Berasnya jangan dibawa dulu. Layani pembeli lain sambil menunggu.', lanjut: 'LAYANI PEMBELI LAIN', ke: 'beras' });
    },
    tjTunggu: () => { const a = tunggu(); if (a.length === 1) ke('tungguIni', { tunggu: a[0].id }); else ke('tunggu'); },
    tjTungguIni: ({ v }) => ke('tungguIni', { tunggu: Number(v) }),
    tjJalankan: async ({ v }) => { if (tj().sibuk) return; const p = L.pakaiAntrean(S(), Number(v)); if (!p.keranjang) return; set(Object.assign({}, p, { kabar: '', kabarAwas: false, bonLama: { untuk: kunciPelanggan(p.pelanggan), sentuh: true, nota: [], nominal: '' }, tj: Object.assign({}, tj(), { lembar: lembarDari(p.uang) }) })); await catat('bon'); },
    tjBayarSaja: ({ v }) => { const p = L.pakaiAntrean(S(), Number(v)); if (!p.keranjang) return; set(p); pakaiNama(''); set({ uang: 0, cara: 'Tunai', tj: { layar: 'uang', lembar: {} }, kabar: '', kabarAwas: false }); },
    tjBuangTunggu: ({ v }) => { const x = tunggu().find((y) => y.id === Number(v)); if (x) ke('yakin', { tanya: { judul: 'Tidak jadi beli?', isi: x.nama, angka: RP(x.total), bawah: 'Berasnya ditaruh lagi di tempatnya.', ya: 'YA, TIDAK JADI', aksi: 'tjBuangYa', v: x.id, kembali: 'tungguIni' } }); },
    tjBuangYa: ({ v }) => set(Object.assign({}, L.buangAntrean(S(), Number(v)), { kabar: '', kabarAwas: false, tj: { layar: 'beras' } })),
    tjTanyaBatal: () => ke('yakin', { tanya: { judul: 'Batalkan semua?', isi: S().tukar ? 'Tukar beras pembeli ini' : 'Belanjaan pembeli ini', angka: S().keranjang.length ? RP(Math.abs(tagihan().perlu)) : '', bawah: S().tukar ? 'Belum ada yang tercatat. Beras yang dibalikin juga belum.' : 'Belum ada yang tercatat.', ya: 'YA, BATALKAN', aksi: 'tjBatalSemua', kembali: tj().layar === 'beras' ? 'beras' : 'uang' } }),
    tjBatalSemua: () => { let s = S(); s.keranjang.slice().forEach((b) => { s = Object.assign({}, s, L.hapusBaris(s, b.id)); }); set(Object.assign({}, { keranjang: s.keranjang, tukar: null, pelanggan: '', negoMinta: null, bonLama: null, kabar: '', kabarAwas: false, uang: kosong.uang, cara: kosong.cara, tj: { layar: 'beras' } })); },
    tjCetak: () => { const k = kunciNota(); if (k) d.cetak(k); },
    // Salah, batalkan: dalam batas owner = langsung; selain itu ditanyakan (notanya tetap berlaku sampai owner menjawab)
    tjTanyaBatalNota: () => { const k = kunciNota(); const n = k && ST.notaDari(k); const H = tj().hasil || {}; if (!n || !n.baris.length) return beri({ judul: 'Tidak ketemu', isi: 'Notanya tidak ketemu', bawah: 'Cari di Meja uang, Nota tadi.', warna: 'merah', ke: 'meja' });
      const kunci = { k: '', trxId: k.trxId, grupNota: k.grupNota, id: String(n.id), alasan: 'Salah catat', yakin: true }; const uang = H.uang && !H.utang ? H.total : H.uang || (H.cara === 'QRIS' ? H.total : 0);
      const B = bukanOwner(akun()) ? BN.bnStaf(kunci, akun(), ssBatasStaf().batalMenit, new Date()) : { sendiri: true }; if (B.tolak) return beri({ judul: 'Belum bisa dibatalkan', isi: 'Notanya tetap ada', bawah: B.tolak, warna: 'merah', ke: asalBatal() });
      const bawah = uang ? 'Kembalikan uang pembeli ' + RP(uang) + ', ambil lagi berasnya.' : 'Ambil lagi berasnya.';
      return ke('yakin', { batal: kunci, tanya: B.sendiri ? { judul: 'Batalkan nota ini?', isi: 'Notanya dibatalkan', angka: RP(H.total), bawah, ya: 'YA, BATALKAN', aksi: 'tjBatalNota', v: 'ya', kembali: asalBatal() }
        : { judul: 'Harus tanya owner', isi: B.sebab, angka: RP(H.total), bawah: 'Notanya belum batal sampai owner menjawab.', ya: 'TANYA OWNER', aksi: 'tjBatalNota', v: 'tanya', kembali: asalBatal() } }); },
    tjBatalNota: async ({ v }) => {
      const b = tj().batal; if (!b || tj().sibuk) return; let paksa = ''; const k = kunciNota(); set({ bnBuka: Object.assign({}, b, v === 'tanya' ? { paksaTanya: true } : {}), tj: Object.assign({}, tj(), { sibuk: true }) });
      try { if (bukanOwner(akun())) await JUAL.bnYa(); else await JUAL.batalkanNota(); paksa = v !== 'tanya' && S().bnBuka ? String(S().bnBuka.paksaTanya || '') : ''; } finally { set({ bnBuka: null, tj: Object.assign({}, tj(), { sibuk: false }) }); }
      // mesinnya bilang harus ditanyakan (mis. barangnya terlalu banyak) → halaman tanya owner, bukan buntu
      if (paksa) { ke('yakin', { tanya: { judul: 'Harus tanya owner', isi: paksa, angka: RP((tj().hasil || {}).total || 0), bawah: 'Notanya belum batal sampai owner menjawab.', ya: 'TANYA OWNER', aksi: 'tjBatalNota', v: 'tanya', kembali: asalBatal() } }); return; }
      const s = S(); if (s.kabarAwas) { beri({ judul: 'Belum batal', isi: 'Notanya tetap ada', bawah: s.kabar, warna: 'merah', ke: asalBatal() }); return; }
      // yang dilaporkan = keadaan notanya, bukan tombol yang ditekan: menitnya bisa lewat tepat sebelum diketuk → jadinya cuma ditanyakan
      const n = k && ST.notaDari(k); const batalJadi = !n || !n.berlaku; set({ notaTerakhir: batalJadi ? null : s.notaTerakhir });
      beri(batalJadi ? { judul: 'Dibatalkan', isi: 'Notanya sudah dibatalkan', bawah: 'Kembalikan uangnya, ambil lagi berasnya.', ke: 'beras' } : { judul: 'Sudah ditanyakan', isi: 'Notanya belum batal', bawah: 'Owner sudah dikabari. Uangnya jangan dikembalikan dulu.', ke: 'beras' });
    },
  };
  Object.assign(aksi, KERJA.aksi);
  const lembarDari = (n) => { const o = {}; J.tjPecah(n).forEach(([u, , k]) => { o[u] = k; }); return o; };
  return { aktif, gambar, aksi, bisa: () => !!d.nyala() && lebar.matches,
    /** Barcode barang ter-scan saat layar toko di depan → langsung ke halaman jumlahnya. */
    ambil: (chip) => (KERJA.adaIsi() ? set({ kabar: 'Selesaikan dulu yang ini, baru scan beras', kabarAwas: true }) : aksi.tjAmbil({ v: J.tjId(chip) })),
    /** Isian Meja uang / Gudang yang belum dicatat → ganti orang bertanya dulu (app.js isianBelum). */
    adaIsi: () => KERJA.adaIsi(),
    /** Barcode yang belum dikenal: mendaftarkannya pekerjaan tampilan lama; di sini cukup dikabari & pembelinya tetap dilayani. */
    asing: () => { d.lampu('lampuAsing'); return set({ kabar: 'Barcode ini belum dikenal. Pilih berasnya dari gambar', kabarAwas: true }); } };
}
