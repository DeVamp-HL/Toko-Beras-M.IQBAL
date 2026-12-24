// BATAL NOTA DARI RIWAYAT (owner 17 Nov 2026, butir 2: "bisa batal transaksi di sistem utama mode owner karena salah catat / uji coba") — logika tanpa DOM, awalan bn.
// Dulu hanya "Batalkan nota barusan" 90 detik (jual-logika susunPembatalan) yang tautannya (pelunasan saat beli, pesanan, retur tukar) masih di memori.
// Di sini tautan itu DISUSUN ULANG DARI DATA lalu diserahkan ke susunPembatalan yang SAMA — satu jalur pembatalan untuk 90 detik maupun Riwayat:
//   baris ditandai dibatalkan (tidak dihapus) · kantong literan / wadah id+1 dicabut · pemecah ½ karung dicabut · pelunasan saat beli dicabut ·
//   pesanan kembali ke status sebelum dibayar · retur tukar yang LAHIR BERSAMA nota ini (+ karantinanya) dicabut.
// Karcis kasir darurat → susunBatalKarcis (karcis-logika); nota hasil rinci / rapikan → tarik balik susunUrungRinci. Owner saja (layar memeriksa akunnya).
// DITOLAK dengan sebabnya: nota sudah tidak berlaku · bulan terkunci (tolakKunci) · barang nota ini sudah diretur · retur bon (tolakBatalReturBon) ·
// nota bon yang membuat sisa bon orangnya minus (bon itu sudah dibayar).
// HARI YANG SUDAH DITUTUP: uang tunai nota ini ikut "laci seharusnya" penutupan yang memuatnya. Membatalkannya = laci seharusnya turun sebesar uang tunainya,
// jadi selisih malam itu NAIK sebesar itu (fisik − seharusnya). Tanpa ini laba kena dua kali: margin nota hilang DAN "kurang kas" malam itu tetap (uji coba
// yang tak pernah dibayar dulu tampil sebagai kurang kas). paket A (JI-1): penutupan yang dibetulkan dicari menurut WAKTU SEBENARNYA lewat penyusun koreksi
// bersama wtSusunKoreksi (waktu-tutup-logika) — tutup sebelum jam 12 siang menutup hari kemarin, tutup ulang berurutan menurut waktunya, nota yang dicatat
// sesudah tutup / di hari yang tidak ditutup ikut tutup BERIKUTNYA, jendela hitungan tablet & patokan hasil hitungan dikenali. Dulu teks jam dibandingkan
// dalam satu tanggal, jadi tutup '00:30' tidak pernah memuat nota 21:00. QRIS: rekening hitungan sistem tidak dihitung ulang — disebut.
import { ambilRetur, ambilKarantina, ambilPesanan, ambilTutupHari, tolakKunci, cacheMentah, dokDiCache } from '../data/toko.js';
import { hitungPiutang } from '../mesin/beku.js';
import { kunciPelanggan, penjualanMasihBerlaku } from '../mesin/pembantu.js';
import { RP, tanggalPendek, LEBIH_AMBANG } from '../inti/format.js';
import { susunPembatalan } from './jual-logika.js';
import { notaDari, bayarSaatBeli } from './struk-logika.js';
import { kcDariDarurat, susunBatalKarcis, susunUrungRinci, kcPeriksaBatal, kcPeriksaUrung } from './karcis-logika.js';
import { tolakBatalReturBon } from './retur-logika.js';
import { wtSusunKoreksi } from './waktu-tutup-logika.js';
import { ajUntukNota } from './antar-logika.js';
import { STAF_HAPUS_KANTONG, umurNota, BATAS_KIRIM_STAF } from '../data/akses.js';

export const BN_ALASAN = [['salah', 'Salah catat'], ['uji', 'Uji coba']];
const BN_TERKUNCI = 'nota di bulan itu tidak bisa dibatalkan lagi — barang yang kembali dicatat sebagai retur hari ini';

/** Koreksi selisih tutup hari bila uang tunai nota ini dibatalkan (laci seharusnya −tunai) — penyusun bersama wtSusunKoreksi, jejak di koreksiBatalNota. */
function bnKoreksi(nota, tunai, kini) {
  // K31: ids = baris nota + pelunasan saat beli — penyusun mengenali nota sesudah 00.00 yang uangnya dipisah sebagai uang hari baru tutup malam sebelumnya
  const bb = bayarSaatBeli(nota); const ids = (nota.baris || []).map((p) => String(p.id)).concat(bb && bb.id ? [String(bb.id)] : []);
  return wtSusunKoreksi({ tanggal: nota.tanggal, jam: nota.jam, tglTulis: nota.tanggalTulis || undefined, ids, sumberJam: 'lama', nama: 'nota ini' }, { laci: -tunai },
    { trxId: String(nota.trxId || nota.grupNota || nota.id), tunai }, 'koreksiBatalNota', kini);
}
/**
 * Periksa satu nota Riwayat sebelum dibatalkan. kunci = { trxId, grupNota, id } (baris Riwayat).
 * Hasil: { tolak } | { jalur: 'nota'|'karcis'|'rinci', nota, akibat: [kalimat], tautan (jalur nota), tutup (penutupan yang dibetulkan / null), rinci, karcisId }.
 */
export function bnPeriksa(kunci) {
  const nota = notaDari(kunci || {}); if (!nota) return { tolak: 'Nota ini tidak ada di data perangkat ini' };
  const rows = nota.baris; const hidup = rows.filter(penjualanMasihBerlaku);
  if (!hidup.length) return { tolak: 'Nota ini sudah ' + (rows.some((x) => x.dibatalkan) ? 'dibatalkan' : 'dirinci jadi nota lain') + ' — tidak ada yang bisa dibatalkan lagi' };
  if (hidup.length !== rows.length) return { tolak: 'Sebagian baris nota ini sudah dibatalkan / dikoreksi — bereskan lewat jalurnya masing-masing, supaya tidak dobel' };
  const kunciBulan = rows.map((p) => tolakKunci('penjualan', p, BN_TERKUNCI)).find(Boolean); if (kunciBulan) return { tolak: kunciBulan };
  // rinci / rapikan karcis → tarik balik (karcis kembali ke antrean)
  const rinci = rows.find((p) => p.asalDarurat || p.rinciDari || (p.koreksiDari && p.grupNota));
  // paket A (JI-2): hari yang sudah ditutup — kalimat koreksi selisih laci dari penyusun yang SAMA dengan fungsi karcis (mode periksa); bnSusun tetap
  // mendelegasikan dokumennya ke fungsi karcis, jadi yang disebut di sini = yang ditulis
  if (rinci) { const ri = { grupNota: String(rinci.grupNota), asliId: String(rinci.rinciDari || rinci.koreksiDari) }; const KU = kcPeriksaUrung(ri); if (KU.tolak) return { tolak: KU.tolak };
    return { jalur: 'rinci', nota, rinci: ri, akibat: ['Rincian ini ditarik balik: ' + rows.length + ' baris ditandai dibatalkan, karcis asalnya kembali ke antrean (bisa dibatalkan juga dari sana)'].concat(KU.akibat) }; }
  if (rows.length === 1 && kcDariDarurat(rows[0])) { const KB = kcPeriksaBatal(rows[0].id); if (KB.tolak) return { tolak: KB.tolak };
    return { jalur: 'karcis', nota, karcisId: String(rows[0].id), akibat: ['Karcis kasir darurat ' + RP(nota.total) + ' ditandai dibatalkan (tidak dihapus)', 'Omzet ' + tanggalPendek(nota.tanggal) + ' turun ' + RP(nota.total)].concat(KB.akibat) }; }
  // nota biasa
  const ids = rows.map((p) => String(p.id));
  const tolakRb = tolakBatalReturBon(ids); if (tolakRb) return { tolak: tolakRb };
  const sudahRetur = (ambilRetur() || []).filter((r) => ids.indexOf(String(r.notaAsalId)) >= 0);
  if (sudahRetur.length) return { tolak: 'Barang dari nota ini sudah diretur ' + tanggalPendek(sudahRetur[0].tanggal) + ' (' + RP(sudahRetur.reduce((a, r) => a + (Number(r.nominalRefund) || 0), 0)) + ') — membatalkannya membuat barang itu tercatat kembali dua kali. Kalau notanya memang salah, catat sisanya lewat retur.' };
  const trxId = nota.trxId || nota.grupNota || nota.id;
  const bb = bayarSaatBeli(nota);
  const terima = (cara) => (nota.cara === cara ? nota.total : bb && bb.cara === cara ? bb.nominal : 0);
  const tunai = terima('Tunai'); const qris = terima('QRIS');
  // retur tukar yang lahir BERSAMA nota ini (tukarModel kreditBarangGabung, penggantinya nota ini) ikut dicabut; susulan untuk retur lama tidak
  const tkId = rows.map((p) => p.tukarReturId).filter(Boolean)[0] || null; const rT = tkId ? (ambilRetur() || []).find((r) => String(r.id) === String(tkId)) : null;
  const returLahir = rT && rT.tukarModel === 'kreditBarangGabung' && String(rT.penjualanPenggantiTrxId) === String(trxId) ? rT : null;
  const pesanan = (ambilPesanan() || []).find((ps) => ps && ps.status === 'dibayar' && String(ps.trxIdJual || '') === String(trxId)) || null;
  const statusSebelum = (() => { if (!pesanan) return null; const r = (pesanan.riwayatStatus || []).map((x) => x && x.status).filter(Boolean); for (let i = r.length - 1; i >= 0; i--) if (r[i] !== 'dibayar') return r[i]; return 'diantar'; })();
  // bon: membatalkan nota bon yang sudah dibayar membuat sisa bon orangnya minus — ditolak
  // JI-4 (sisa bug 4 Des 2026): uang muka pesanan yang dipotong nota ini (uangMukaPesanan di baris pertama) BUKAN bon yang sudah ikut dibayar — uang itu
  // memang dipegang toko dan sesudah batal kembali jadi uang muka pesanannya. Dulu ikut dihitung bon, jadi nota pesanan ber-DP yang lunas selalu ditolak.
  const muka = nota.cara === 'Kredit' ? rows.reduce((a, p) => a + (Math.round(Number(p.uangMukaPesanan)) || 0), 0) : 0;
  const bonBerkurang = nota.cara === 'Kredit' ? Math.max(0, nota.total - (bb ? bb.nominal : 0) - muka) : 0;
  if (bonBerkurang > 0 && nota.nama) {
    const r = hitungPiutang().find((x) => x.kunci === kunciPelanggan(nota.nama)); const sisa = r ? r.sisa : 0;
    if (sisa - bonBerkurang < LEBIH_AMBANG) return { tolak: 'Bon ' + nota.nama + ' tinggal ' + RP(Math.max(0, sisa)) + ' — nota ini (' + RP(bonBerkurang) + ' bon) sudah ikut dibayar. Membatalkannya membuat bon ' + nota.nama + ' minus seolah toko memegang uangnya. Kalau barangnya kembali, catat lewat retur.' };
  }
  const T = tunai > 0 ? bnKoreksi(nota, tunai, '') : null; if (T && T.tolak) return { tolak: T.tolak };
  if (T && (T.tutup || T.lewat.length) && returLahir) return { tolak: 'Nota tukar di hari yang sudah ditutup (' + tanggalPendek(nota.tanggal) + ') tidak bisa dibatalkan dari sini — selisih laci malam itu tidak bisa dihitung ulang dengan aman. Catat retur hari ini.' };
  const akibat = [rows.length + ' baris ditandai dibatalkan (tidak dihapus) · stok barangnya kembali', 'Omzet ' + tanggalPendek(nota.tanggal) + ' turun ' + RP(nota.total)];
  if (tunai > 0) akibat.push('Uang laci yang seharusnya ' + tanggalPendek(nota.tanggal) + ' turun ' + RP(tunai));
  if (qris > 0) akibat.push('Uang QRIS ' + tanggalPendek(nota.tanggal) + ' turun ' + RP(qris) + (ambilTutupHari().some((t) => t && t.tanggal === nota.tanggal) ? ' · isi rekening hitungan sistem tidak dihitung ulang — samakan lewat Uang › Catat isi rekening kalau perlu' : ''));
  if (bonBerkurang > 0) akibat.push('Bon ' + (nota.nama || 'pembeli') + ' berkurang ' + RP(bonBerkurang));
  if (bb) akibat.push('Pelunasan saat beli ' + RP(bb.nominal) + ' ikut dicabut');
  if (pesanan) akibat.push('Pesanan ' + (pesanan.namaPelanggan || '') + ' kembali ke ' + statusSebelum);
  if (muka > 0) akibat.push('Uang muka ' + RP(muka) + ' tetap dipegang toko — ' + (pesanan ? 'kembali jadi uang muka pesanan ' + (pesanan.namaPelanggan || nota.nama || 'itu') : 'jadi saldo ' + (nota.nama || 'pembeli')));
  if (returLahir) akibat.push('Retur tukar yang dicatat bersama nota ini ikut dicabut');
  if (tkId && !returLahir) akibat.push('Retur lama yang penggantinya nota ini kembali menunggu pengganti');
  if (T) T.akibat.forEach((x) => akibat.push(x));
  return { jalur: 'nota', nota, akibat, tunai, tutup: T ? T.tutup : null,
    tautan: { trxId, idPenjualan: ids, piutangId: bb ? bb.id : null, pesanan: pesanan ? { id: String(pesanan.id), statusSebelum } : null,
      retur: returLahir ? { id: String(returLahir.id), karantina: (ambilKarantina() || []).some((k) => String(k.id) === String(returLahir.id)) } : null } };
}

/** Susun pembatalan. alasan wajib (≥ 3 huruf). Hasil: { tolak } | { jalur, dokumen, hapus, kelompok?, patch }. */
export function bnSusun(kunci, alasan, w) {
  const a = String(alasan || '').trim(); if (a.length < 3) return { tolak: 'Tulis alasannya dulu (mis. salah catat, uji coba)' };
  const P = bnPeriksa(kunci); if (P.tolak) return { tolak: P.tolak };
  const kini = (w && w.kini) || new Date().toISOString(); const n = P.nota; const label = (n.nama || 'tanpa nama') + ' ' + RP(n.total) + ' (' + tanggalPendek(n.tanggal) + (n.jam ? ' ' + n.jam : '') + ')';
  if (P.jalur === 'rinci') { const r = susunUrungRinci(P.rinci, w); return r.tolak ? r : Object.assign({}, r, { jalur: 'rinci' }); }
  if (P.jalur === 'karcis') { const r = susunBatalKarcis(P.karcisId, a, w); return r.tolak ? r : Object.assign({}, r, { jalur: 'karcis' }); }
  const r = susunPembatalan(P.tautan, 'Dibatalkan owner dari Riwayat: ' + a.slice(0, 100), w); if (!r) return { tolak: 'Tidak ada baris yang bisa dibatalkan' }; if (r.tolak) return r;
  const dokumen = r.dokumen.slice();
  if (P.tunai > 0) { const K = bnKoreksi(P.nota, P.tunai, kini); if (K.tolak) return { tolak: K.tolak }; K.dokumen.forEach((x) => dokumen.push(x)); }
  return { jalur: 'nota', dokumen, hapus: r.hapus, patch: { kabar: 'Nota ' + label + ' dibatalkan — ' + P.akibat.slice(1).join(' · '), kabarAwas: false, bnBuka: null, rwBuka: null } };
}

// ---------- BATAL NOTA OLEH PENJAGA (owner 23 Des 2026: "Ya, pakai batas … Biar gua yang setel. dan gua diberi tahu kalo melewati batas", rules v34) ----------
// Nota SEDERHANA (tunai / QRIS, buatan tablet itu sendiri, baru dibuat ≤ menit yang disetel owner, laci belum dihitung sesudahnya) dibatalkan penjaga sendiri;
// owner dikabari (persetujuan 'kabarToko' di kiriman yang sama → bunyi di HP-nya). Selain itu penjaga MINTA owner: persetujuan 'batalNota' menunggu, dan
// notanya baru batal sesudah owner menyetujui (sistem-logika susunPutusPersetujuan → bnSusun). Jalur pembatalannya susunPembatalan yang SAMA.
export const BN_TINDAKAN = 'batalNota';
export const BN_ALASAN_STAF = [['salah', 'Salah catat'], ['jadi', 'Tidak jadi beli'], ['tukar', 'Salah barang']];
/** Permintaan batal untuk nota ini yang masih menunggu owner (null = tidak ada). */
export function bnDiminta(nota) {
  const k = String((nota && (nota.trxId || nota.grupNota || nota.id)) || '');
  return cacheMentah('persetujuan').find((m) => m && m.tindakan === BN_TINDAKAN && (m.status || 'menunggu') === 'menunggu' && String((m.nota && (m.nota.trxId || m.nota.grupNota || m.nota.id)) || '') === k) || null;
}
/**
 * Boleh dibatalkan penjaga sendiri? kunci = { trxId, grupNota, id }; menit = ssBatasStaf().batalMenit; kini = Date.
 * → { tolak } (owner pun tidak bisa / sudah ditanyakan) | { sendiri: true|false, sebab (kenapa harus tanya owner), P (bnPeriksa), nota, kembali (rupiah tunai yang dikembalikan) }.
 */
export function bnStaf(kunci, akun, menit, kini) {
  const P = bnPeriksa(kunci); if (P.tolak) return { tolak: P.tolak }; const n = P.nota; const rows = n.baris;
  const M = bnDiminta(n); if (M) return { tolak: 'Sudah ditanyakan ke owner jam ' + (M.jam || '?') + '. Tunggu jawaban owner, uangnya jangan dikembalikan dulu.' };
  const uid = String((akun && akun.uid) || ''); const T = P.tautan || {}; const trx = String(n.trxId || n.grupNota || n.id);
  const mulai = Math.min.apply(null, rows.map((p) => Math.floor(Number(p.id) || 0)));
  const lacikah = (m) => m && (m.tindakan === 'hitungLaci' || (m.tindakan === 'kabarToko' && m.jenis === 'serahLaci')) && String(m.tanggal || '') >= String(n.tanggal || '') && Math.floor(Number(m.id) || 0) > mulai;
  const sebab = !(menit > 0) ? 'Batal nota harus tanya owner dulu.'
    : P.jalur !== 'nota' ? 'Nota ini dari kasir darurat.'
    : !uid || rows.some((p) => String(p.olehUid || '') !== uid) ? 'Nota ini bukan dibuat di tablet ini.'
    : umurNota(mulai, kini) > menit * 60000 ? 'Nota ini sudah lewat ' + menit + ' menit.'
    : n.cara !== 'Tunai' && n.cara !== 'QRIS' ? 'Ini nota utang.'
    : T.piutangId || cacheMentah('piutang').some((m) => m && String(m.bersamaNota || '') === trx) ? 'Ada bayar utang bersama nota ini.'
    : T.pesanan ? 'Ini nota pesanan.' : T.retur || n.tukarReturId ? 'Ini nota tukar barang.' : ajUntukNota(trx).some((x) => x.status !== 'batal') ? 'Barangnya diantar pakai surat jalan.'
    : P.tutup || cacheMentah('persetujuan').some(lacikah) ? 'Laci sudah dihitung sesudah nota ini.' : '';
  return { sendiri: !sebab, sebab, P, nota: n, kembali: P.tunai || 0 };
}
const bnBarang = (n) => { const b = (n.baris || []).filter((p) => p.jenis !== 'wadah').map((p) => String(p.namaProduk || '').trim()).filter(Boolean); return b.length ? b[0] + (b.length > 1 ? ' + ' + (b.length - 1) + ' barang' : '') : 'nota'; };
const bnSebut = (n) => bnBarang(n) + ' ' + RP(n.total) + ' · ' + n.cara + ' · jam ' + (n.jam || '?') + (n.nama ? ' · ' + n.nama : '');
/** Penjaga membatalkan sendiri (dalam batas). → { dokumen (baris bertanda batal + kabar owner), hapus (kantong), patch } | { tolak } | { tanya: sebab }. */
export function bnStafSusun(kunci, alasan, akun, menit, w) {
  const a = String(alasan || '').trim(); if (a.length < 3) return { tolak: 'Pilih dulu kenapa dibatalkan' };
  const B = bnStaf(kunci, akun, menit, new Date(w.kini)); if (B.tolak) return { tolak: B.tolak }; if (!B.sendiri) return { tanya: B.sebab };
  const r = susunPembatalan(B.P.tautan, 'Dibatalkan ' + (akun.nama || 'penjaga') + ' dari tablet: ' + a.slice(0, 100), w); if (!r) return { tolak: 'Tidak ada baris yang bisa dibatalkan' }; if (r.tolak) return r;
  const hapus = r.hapus.filter((x) => dokDiCache(x.koleksi, x.id));   // server menolak hapus dokumen yang tidak ada
  if (r.dokumen.some((x) => x.koleksi !== 'penjualan') || hapus.some((x) => STAF_HAPUS_KANTONG.indexOf(x.koleksi) < 0)) return { tanya: 'Nota ini ikut mengubah catatan lain.' };
  if ((r.dokumen.length + hapus.length) * 2 + 2 > BATAS_KIRIM_STAF) return { tanya: 'Barang di nota ini terlalu banyak.' };   // hitungan yang sama dengan akses.js periksaKiriman
  const kabar = { id: w.idUnik(), tindakan: 'kabarToko', jenis: 'batalNota', status: 'menunggu', mintaUid: String(akun.uid || ''), dari: String(akun.nama || ''), teks: ('Nota DIBATALKAN: ' + bnSebut(B.nota) + ' — ' + a).slice(0, 500), tanggal: w.tanggal, jam: w.jam };
  return { dokumen: r.dokumen.concat([{ koleksi: 'persetujuan', data: kabar }]), hapus,
    patch: { kabar: 'Nota dibatalkan.' + (B.kembali > 0 ? ' Kembalikan ' + RP(B.kembali) + ' ke pembeli.' : B.nota.cara === 'QRIS' ? ' Nota ini QRIS: kalau pembeli sudah bayar QRIS, jangan kasih uang dari laci, tanya owner.' : '') + ' Owner sudah dikabari.', kabarAwas: false, bnBuka: null, rwBuka: null, notaTerakhir: null } };
}
/** Penjaga minta owner membatalkan notanya. → { dokumen, patch } | { tolak }. */
export function bnSusunMinta(kunci, alasan, akun, w) {
  const a = String(alasan || '').trim(); if (a.length < 3) return { tolak: 'Pilih dulu kenapa dibatalkan' }; if (!akun || !akun.uid) return { tolak: 'Belum masuk' };
  const B = bnStaf(kunci, akun, 0, new Date(w.kini)); if (B.tolak) return { tolak: B.tolak }; const n = B.nota;
  const data = { id: w.idUnik(), tindakan: BN_TINDAKAN, status: 'menunggu', mintaUid: String(akun.uid), dari: String(akun.nama || ''), peran: String(akun.peran || ''), teks: ('Minta batalkan nota: ' + bnSebut(n) + ' — ' + a).slice(0, 500), alasan: a.slice(0, 120),
    nota: { trxId: n.trxId || null, grupNota: n.grupNota || null, id: String(n.id) }, tanggal: w.tanggal, jam: w.jam };
  return { dokumen: [{ koleksi: 'persetujuan', data }], patch: { kabar: 'Sudah ditanyakan ke owner. Uangnya jangan dikembalikan dulu, tunggu jawaban owner.', kabarAwas: false, bnBuka: null } };
}
