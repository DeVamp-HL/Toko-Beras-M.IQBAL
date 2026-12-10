// SISA BUKU KARUNG → WADAH LITERAN (owner 8 Des 2026, butir 3c): "sisa-sisa yang di buku kan gak bisa diarsipkan, gua mau sisa-sisa ini bisa masuk di wadah
// literan dan bisa dimasukkan di deretan KARUNG TERBUKA DI BELAKANG WADAH".
// Merek yang bukunya tinggal KURANG DARI SATU KARUNG (chip "habis", panel "cocokkan dulu sebelum diarsipkan") bisa:
//   (i)  DITARUH di deretan karung terbuka di belakang wadah W — jadi karung belakang 'Karung belakang W · M' berisi sisa itu (bukan buka satu karung utuh:
//        wbDokBukaKB selalu n × berat karung, jadi sisa yang kurang dari berat itu ditolak "kurang"), atau
//   (ii) DITUANG langsung ke wadah literan W (buku 'Wadah W').
// Yang pindah = SISA buku M (boleh diketik ulang bila ditimbang beda — selisihnya dicatat lewat COCOKKAN tumpukan yang sudah ada: susunSimpanCocok, aturan alasan
// & ketukan kedua tetap; akun bukan-owner tidak menulis cocokkan). Modal ikut: pindah buku wbDokPindah dihitung di atas buku SESUDAH cocokkan itu (FIFO ikut).
// Sesudahnya buku M = 0 → panel habis di Jual menawarkan Arsipkan. Mesin beku tidak disentuh: batch lahir 0 kg, produksiKemasan jadi-karung-utuh, wadahLiteran,
// penyesuaianStok — bentuk yang sudah dibaca.
// Syarat sisa: buku M > 0 dan kurang dari berat satu karung M; SELURUH bukunya ada di tumpukan gudang (tidak sebagian tercatat di karung terbuka / wadah
// belum aktif — kalau begitu buku M tidak bisa jadi 0 lewat sini); keranjang & nota parkir tidak sedang memegang M; M BUKAN merek literan langsung (ketan dkk.
// dijual per liter dari karungnya sendiri — sisanya habis lewat literan, bukan sisa yang tertinggal). Wadah tujuan wajib AKTIF (buku sendiri).
// Taruh di belakang = slot wadah itu KOSONG ("?") — satu wadah satu karung di deretan (owner 30 Sep); tuang = muat sampai batas menggunung.
// Tanpa DOM; nama berawalan sbk (bundel uji satu lingkup). Dijaga alat-uji/uji_sisa_buku.py.
import { ingatStokKarung, petaBukuWadah, denganCacheSementara, ingatPerVersi } from '../data/toko.js';
import { aturWadah, karungUntukWadah, karungBelakang, tinggiWadah, tumpukanGudang, calonKarung, beratKarungBuka, kgDipegangMerk } from './jual-logika.js';
import { wbAktif, wbKunci, wbKunciKB, wbMerkAsal, wbDokLahir, wbDokPindah, wbSertakanKarungBekas, wbLiteranLangsung, WB_KB_HABIS_KG } from './wadah-bernama-logika.js';
import { susunCocok, susunSimpanCocok } from './stok-catat-logika.js';
import { arPeta, arKunciBeras } from './arsip-logika.js';
import { RP, angkaTokoKetik } from '../inti/format.js';

const sbkB2 = (n) => Math.round((Number(n) || 0) * 100) / 100;
const sbkKG = (n) => String(sbkB2(n)).replace('.', ',') + ' kg';
/** Peta merek literan langsung (sekali per versi data — bawaan terukurnya menyisir semua penjualan; dipanggil per merek di rak isi ulang). */
const sbkLiteranLangsung = () => ingatPerVersi('sbkLiteranLangsung', () => { const o = {}; wbLiteranLangsung().daftar.forEach((m) => { o[m] = true; }); return o; });

/**
 * Keadaan SISA BUKU satu merek karung. s = keadaan keranjang (keranjang + antrean) bila ada; t = tumpukanGudang(M) yang sudah dihitung pemanggil (calonKarung).
 * → { merk, ada, kurangSatu, bukuKg, beratKarung, alasan } — ada:false + alasan (kalimat toko) bila bukan sisa yang bisa dipindah. kurangSatu = bukunya memang
 * tinggal kurang dari satu karung (walau tertahan: dipegang nota / sebagian di karung terbuka) — layar menyebut alasannya, tidak diam.
 */
export function sbkSisa(M, s, t) {
  const merk = String(M || '').trim(); const st = ingatStokKarung()[merk]; const bw = petaBukuWadah();
  const out = { merk, ada: false, kurangSatu: false, bukuKg: st ? sbkB2(st.sisaKg || 0) : 0, beratKarung: 0, alasan: '' };
  if (!merk || !st) return Object.assign(out, { alasan: (merk || 'Merek itu') + ' tidak ada di buku gudang' });
  if (bw[merk]) return Object.assign(out, { alasan: merk + ' itu buku khusus (wadah / karung di belakang wadah / adukan), bukan sisa merek karung' });
  const buku = out.bukuKg; const berat = beratKarungBuka(merk); out.beratKarung = berat;
  if (buku <= 0.004) return Object.assign(out, { alasan: buku < -0.004 ? 'Buku ' + merk + ' minus ' + sbkKG(-buku) + ' — cocokkan dulu (Stok › Cocokkan)' : 'Buku ' + merk + ' sudah 0 — tidak ada sisa yang dipindah' });
  if (buku >= berat - 0.004) return Object.assign(out, { alasan: 'Buku ' + merk + ' ' + sbkKG(buku) + ' — masih ada karung utuh (' + berat + ' kg); karungnya dibuka lewat isi ulang wadah' });
  out.kurangSatu = true;
  if (sbkLiteranLangsung()[merk]) return Object.assign(out, { alasan: merk + ' dijual literan LANGSUNG dari karungnya (rak Literan) — sisanya habis lewat literan. Kalau memang mau dipindah ke wadah, lepas dulu tanda literan langsungnya (Harga › Literan)' });
  const T = t && t.merk === merk ? t : tumpukanGudang(merk); const tump = sbkB2(T.kg);
  if (Math.abs(tump - buku) > 0.004) return Object.assign(out, { tumpukanKg: tump, alasan: 'Buku ' + merk + ' ' + sbkKG(buku) + ', tapi yang di tumpukan gudang ' + sbkKG(tump) + ' — sisanya tercatat di karung terbuka / wadah. Samakan karung / wadahnya dulu (Stok › Wadah literan), baru pindahkan sisanya' });
  const pegang = kgDipegangMerk(merk, s);
  if (pegang > 0.004) return Object.assign(out, { dipegangKg: pegang, alasan: 'Keranjang / nota parkir sedang memegang ' + sbkKG(pegang) + ' ' + merk + ' — catat atau keluarkan dulu notanya, baru sisanya dipindah' });
  return Object.assign(out, { ada: true, tumpukanKg: tump, teks: 'sisa ' + sbkKG(buku) });
}
/** Semua merek yang bukunya tinggal sisa (< 1 karung, seluruhnya di tumpukan gudang) — calon "taruh di sini" slot kosong & isi ulang tiga ketukan. */
export function sbkCalon(s) { return calonKarung().map((t) => sbkSisa(t.merk, s, t)).filter((x) => x.ada); }
/** Sisa sebesar X kg terlalu kecil untuk DITARUH di deretan (≤ batas karung habis, 0,5 kg) — dituang langsung saja. Satu batas untuk penyusun & pintu slot. */
const sbkKecilDitaruh = (X) => !(X > WB_KB_HABIS_KG);
/**
 * Calon pintu SLOT KOSONG deretan (Stok › Wadah literan — di situ sisa cuma bisa DITARUH). → { taruh: sisa yang bisa ditaruh, kecil: sisa ≤ 0,5 kg }. Yang kecil
 * tidak ditawarkan sebagai pilihan (taruhnya pasti ditolak sbkCekWadah) tapi disebut layar supaya tidak hilang diam-diam — dituang lewat isi ulang wadah.
 */
export function sbkCalonSlot(s) { const C = sbkCalon(s); return { taruh: C.filter((c) => !sbkKecilDitaruh(c.bukuKg)), kecil: C.filter((c) => sbkKecilDitaruh(c.bukuKg)) }; }

/** Boleh-tidaknya wadah W menerima sisa X kg lewat `cara` → { tolak } | { no, tw, isiKg, isiBaruKg }. Satu pintu untuk pilihan layar & penyusun. */
function sbkCekWadah(W, cara, X, s) {
  const A = aturWadah(); const i = A.daftar.indexOf(W); if (i < 0) return { tolak: (W || 'Itu') + ' bukan wadah' };
  if (!wbAktif(W)) return { tolak: 'Wadah ' + W + ' belum punya buku sendiri — aktifkan dulu di Stok › Wadah literan (daftar aktivasi)' };
  const no = 'W' + (i + 1);
  if (cara === 'belakang') {
    const kn = karungUntukWadah(W);
    if (kn.dariCatatan) { const kr = karungBelakang(kn.merk, W); const habis = kr.diketahui && kr.sisaMentahKg <= WB_KB_HABIS_KG;
      return { tolak: 'Di belakang wadah ' + W + ' (' + no + ') masih berdiri karung ' + wbMerkAsal(kn.merk) + (habis ? ' yang sudah habis — hapus dulu dari deretan (Stok › Wadah literan)' : ' ±' + sbkKG(kr.sisaKg || 0)) + '. Pilih wadah yang slotnya kosong ("?"), atau tuang sisanya langsung ke wadah' }; }
    if (sbkKecilDitaruh(X)) return { tolak: 'Sisanya cuma ' + sbkKG(X) + ' — sekecil itu dianggap karung habis di deretan. Tuang saja langsung ke wadahnya' };
    return { no };
  }
  const tw = tinggiWadah(W, s || null); const isi = sbkB2(tw && tw.diketahui ? tw.sisaNyataKg : 0); const baru = sbkB2(isi + X);
  if (baru > A.puncakKg + 0.0001) return { tolak: 'Kalau dituang ' + sbkKG(X) + ', wadah ' + W + ' jadi ±' + sbkKG(baru) + ' — melebihi ' + sbkKG(A.puncakKg) + ' yang muat (masih muat ±' + sbkKG(Math.max(0, A.puncakKg - isi)) + '). Tuang ke wadah lain, atau taruh di belakang wadah yang slotnya kosong' };
  return { no, tw, isiKg: isi, isiBaruKg: baru };
}
/** Pilihan wadah untuk sisa X kg: tiap wadah AKTIF → { W, no, slotKosong, karungSlot, isiKg, bolehTaruh, alasanTaruh, bolehTuang, alasanTuang }. */
export function sbkPintu(X, s) {
  const A = aturWadah();
  return A.daftar.map((W, i) => ({ W, i })).filter((x) => wbAktif(x.W)).map(({ W, i }) => { const kn = karungUntukWadah(W); const tw = tinggiWadah(W, s || null);
    const tr = sbkCekWadah(W, 'belakang', X, s); const tg = sbkCekWadah(W, 'tuang', X, s);
    return { W, no: 'W' + (i + 1), slotKosong: !kn.dariCatatan, karungSlot: kn.dariCatatan ? wbMerkAsal(kn.merk) : '', isiKg: sbkB2(tw && tw.diketahui ? tw.sisaNyataKg : 0),
      bolehTaruh: !tr.tolak, alasanTaruh: tr.tolak || '', bolehTuang: !tg.tolak, alasanTuang: tg.tolak || '' }; });
}

/**
 * PINDAHKAN sisa buku M ke wadah W. cara 'belakang' (taruh di deretan, slot kosong) | 'tuang' (langsung ke kotak). kgKetik = hasil timbang (kosong = sebesar buku);
 * beda dari buku → cocokkan tumpukan M di kiriman yang sama (alasan wajib bila melewati batas selisih owner; ketukan kedua lewat opsi.yakin). opsi: { staf, yakin }.
 * → { dokumen, hitung, patch } | { tolak, perluYakin?, perluAlasan? }. Satu kiriman: [cocokkan?, lahir?, pindah M → karung belakang, catatan karung] atau
 * [cocokkan?, takar, pindah M → buku wadah].
 */
export function sbkSusun(M, W, cara, kgKetik, alasan, w, s, opsi) {
  const O = opsi || {}; const A = aturWadah();
  if (cara !== 'belakang' && cara !== 'tuang') return { tolak: 'Pilih dulu: taruh di belakang wadah, atau tuang ke wadah' };
  if (A.daftar.indexOf(W) < 0) return { tolak: 'Pilih dulu wadahnya' };
  const S = sbkSisa(M, s); if (!S.ada) return { tolak: S.alasan };
  const merk = S.merk; const buku = S.bukuKg; const teksKetik = String(kgKetik === undefined || kgKetik === null ? '' : kgKetik).trim();
  const n = teksKetik === '' ? buku : angkaTokoKetik(teksKetik);
  if (!isFinite(n)) return { tolak: 'Hasil timbang "' + teksKetik + '" bukan angka — tulis kg-nya, mis. 7,5' };
  const X = sbkB2(n);
  if (!(X > 0)) return { tolak: 'Hasil timbang harus lebih dari 0 kg — kalau sisanya ternyata tidak ada, cocokkan ' + merk + ' jadi 0 (Stok › Cocokkan)' };
  if (X > S.beratKarung + 0.004) return { tolak: 'Hasil timbang ' + sbkKG(X) + ' lebih dari satu karung ' + merk + ' (' + S.beratKarung + ' kg) — periksa timbangannya, atau cocokkan tumpukannya dulu' };
  const cek = sbkCekWadah(W, cara, X, s); if (cek.tolak) return { tolak: cek.tolak };
  const sel = sbkB2(X - buku); const kata = cara === 'tuang' ? 'dituang ke wadah ' + W : 'ditaruh di belakang wadah ' + W; let cocok = null;
  if (Math.abs(sel) >= 0.005) {
    if (O.staf) return { tolak: 'Hasil timbang ' + sbkKG(X) + ' beda dari buku ' + sbkKG(buku) + ' — selisih timbang dicatat owner (cocokkan). Pindahkan sebesar buku (kosongkan isian timbang), atau minta owner', perluOwner: true };
    const kunci = 'tumpukan|' + merk; const al = String(alasan || '').trim(); const H = {}; H[kunci] = String(X).replace('.', ','); const AL = {}; AL[kunci] = al;
    const yakin = Object.assign({}, O.yakin || {}, { sebagian: true });
    const b = (susunCocok('tumpukan', H, AL, yakin).baris || []).find((x) => x.kunci === kunci);
    if (b && b.perluAlasan) return { tolak: 'Ditimbang ' + sbkKG(X) + ', buku ' + sbkKG(buku) + ' — selisih ' + (sel > 0 ? '+' : '−') + sbkKG(Math.abs(sel)) + ' lebih dari batas selisih owner. Tulis alasannya dulu (mis. tumpah, timbangan beda)', perluAlasan: true };
    const c = susunSimpanCocok('tumpukan', H, AL, w, yakin);
    if (c.tolak) return { tolak: c.tolak, perluYakin: c.perluYakin || '' };
    const d = (c.dokumen || []).filter((x) => x.koleksi === 'penyesuaianStok' && x.data && x.data.merk === merk);
    if (d.length !== 1 || (c.dokumen || []).length !== 1) return { tolak: 'Cocokkan selisih timbang ' + merk + ' tidak tersusun utuh — tidak ada yang dikirim' };
    cocok = { koleksi: 'penyesuaianStok', data: Object.assign({}, d[0].data, { sisaBuku: true }, al ? {} : { alasan: 'Sisa ditimbang saat ' + kata }) };
  }
  const dokumen = cocok ? [cocok] : []; const berat = S.beratKarung; let kunciTujuan = ''; let pindah = null;
  // modal ikut dari buku SESUDAH cocokkan (kiriman yang sama dibaca seolah sudah tertulis)
  denganCacheSementara(dokumen.slice(), () => {
    if (cara === 'belakang') {
      kunciTujuan = wbKunciKB(W, merk); const lahir = wbDokLahir([{ merk: kunciTujuan, karungBelakang: W, merkAsal: merk }], w); if (lahir) dokumen.push(lahir);
      pindah = wbDokPindah([{ merk, kg: X }], kunciTujuan, w, { bukaKarung: W, merkAsal: merk, sisaBuku: true, keterangan: 'Sisa buku ' + merk + ' ' + sbkKG(X) + ' (kurang dari satu karung) ditaruh di belakang wadah ' + W + ' → ' + kunciTujuan });
      dokumen.push(pindah);
      dokumen.push({ koleksi: 'wadahLiteran', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karung', merk: kunciTujuan, merkAsal: merk, kg: X, penuhKg: berat, wadah: W, bukuBelakang: true, produksiId: pindah.data.id, sisaBuku: true } });
    } else {
      kunciTujuan = wbKunci(W); const idT = w.idUnik(); const takar = Math.round(X / A.takarKg * 10) / 10;
      pindah = wbDokPindah([{ merk, kg: X }], kunciTujuan, w, { takarId: idT, merkAsal: merk, sisaBuku: true, keterangan: 'Sisa buku ' + merk + ' ' + sbkKG(X) + ' dituang langsung ke wadah ' + W + ' → ' + kunciTujuan });
      // sumber.merk '' = tidak dari karung terbuka mana pun (langsung dari tumpukan gudang) — kolam karung bernama merek itu tidak ikut turun
      dokumen.push({ koleksi: 'wadahLiteran', data: { id: idT, tanggal: w.tanggal, jam: w.jam, tipe: 'takar', wadah: W, takar, kgPerTakar: A.takarKg, kg: X, takaran: 'sisa', sumber: [{ merk: '', merkAsal: merk, takar, kg: X, dari: '' }],
        stokWadah: kunciTujuan, produksiId: pindah.data.id, sisaBuku: true } });
      dokumen.push(pindah);
    }
  });
  const rpCocok = cocok ? Math.round(Number(cocok.data.nilaiRp) || 0) : 0; const arsip = !!arPeta()[arKunciBeras(merk)];
  const kabar = 'Sisa ' + merk + ' ' + sbkKG(X) + ' ' + kata + ' (' + cek.no + ')'
    + (cara === 'tuang' ? ' → isinya ±' + sbkKG(cek.isiKg) + ' → ±' + sbkKG(cek.isiBaruKg) + ' (buku wadah)' : ' — jadi karung terbuka di deretan belakang wadah itu (dituang ke kotaknya lewat isi ulang)')
    + '. Buku ' + merk + ' ' + sbkKG(buku) + ' → 0 kg' + (cocok ? ' (ditimbang ' + sbkKG(X) + ': selisih ' + (sel > 0 ? '+' : '−') + sbkKG(Math.abs(sel)) + ' dicatat sebagai cocokkan, laba ' + (rpCocok < 0 ? '−' : '+') + RP(Math.abs(rpCocok)) + ')' : '')
    + ' — modal ikut pindah';
  const r0 = { dokumen, cocok, pindahBuku: pindah ? pindah.data : null,
    hitung: { merk, W, cara, kg: X, bukuKg: buku, selisihKg: cocok ? sel : 0, kunci: kunciTujuan, wadah: cek.tw || null, isiBaru: cek.isiBaruKg === undefined ? null : cek.isiBaruKg, takar: Math.round(X / A.takarKg), banding: '', takaran: 'sisa' },
    patch: Object.assign({ kabar, kabarAwas: false, sisaB: null }, cara === 'belakang' ? { drPilih: { merk: kunciTujuan, lokasi: W }, drYakin: false } : {}) };
  // aturan karung bekas (owner 7 Okt / 15 Sep): karung sisa yang ditaruh di deretan = karung bekas +1 saat habis dituang nanti; yang DITUANG LANGSUNG kosong
  // sekarang juga → karung bekas +1 di kiriman ini (wbKarungBekasKiriman). Kalimatnya disisipkan sebelum penutup.
  const r = wbSertakanKarungBekas(r0, w, { staf: !!O.staf });
  // karung bekas yang tercatat ke buku (owner) dinilai harga bukunya dan ikut laba → "laba tidak berubah" hanya bila memang tidak ada yang menggeser laba
  const kbRp = r.dokumen.filter((x) => x.koleksi === 'stokBahanLiteran' && x.data && x.data.lahirKarungBekas).reduce((a, x) => a + (Number(x.data.nilaiRp) || 0), 0);
  r.patch.kabar = r.patch.kabar + (cocok || Math.abs(kbRp) >= 0.5 ? '' : ', laba tidak berubah') + '.' + (arsip ? '' : ' Sekarang ' + merk + ' bisa diarsipkan.');
  return r;
}
