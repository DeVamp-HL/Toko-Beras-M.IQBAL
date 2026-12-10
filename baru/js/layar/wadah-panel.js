// PANEL ISI ULANG WADAH — dipakai layar Jual (lembar literan) & layar Stok (rincian wadah). Logika & angka di jual-logika.js + wadah-bernama-logika.js.
// Praktik toko (owner 13–14 Sep, dikoreksi 19 Sep): wadah diisi TAKAR demi TAKAR (serok 1,8 kg) dari karung terbuka di belakangnya,
// boleh dicampur beberapa karung; rata bibir kotak = 50 kg, menggunung sampai ±60 kg. Tombol − / + = satu takar; "CATAT" baru menulis.
// Owner 21 Sep: tiap karung di belakang wadah BERNAMA (diambil dari karung sumber di gudang) — baris takar menyebut nama karungnya,
// dan karung yang habis mengambil satu karung baru dari TUMPUKAN GUDANG nama itu (tumpukannya disebut turun dari berapa ke berapa).
// Putaran 39 (owner 29 Sep b · d · f): wadah yang sudah punya BUKU SENDIRI diisi lewat TIGA KETUKAN — (1) beras apa dari rak (karung yang sudah
// terbuka di belakang wadah, lalu tumpukan gudang), (2) takarannya (1 karung / ½ karung / kg lewat tuts angka), (3) ISI ULANG. Satu kiriman = buka
// karung bila perlu + takar + pindah buku (wbSusunIsiUlangTiga). Panel − / + takar tetap ada sebagai cara kedua ("Serok takar", 30 Sep: satu cara tampil sekaligus). Buku merek asal
// kurang → tidak menulis diam-diam: pita dengan dua pintu — catat barang masuk dulu, atau TANDAI UNTUK DICOCOKKAN (ketukan kedua).
import { h, mentah } from '../inti/dom.js';
import { DESIMAL, tanggalPendek, hariIniIso, angkaTokoKetik } from '../inti/format.js';
import * as L from './jual-logika.js';
import * as WB from './wadah-bernama-logika.js';
import * as SBK from './sisa-buku-logika.js';
import { tombolAkun } from './akses-layar.js';
import { gambarWadah, gambarKarungStok } from './gambar.js';

const wpKG = (n) => DESIMAL(Math.round(n * 10) / 10) + ' kg';
const TUTS_TIGA = ['1', '2', '3', '⌫', '4', '5', '6', ',', '7', '8', '9', '0'];   // pola tuts jual.js — menulis ke draf panel (isiW.kgTiga), bukan s.ketik
/** Ketikan kg lewat tuts: paling banyak 5 angka, satu koma, dua angka di belakang koma. */
const tekanTutsKg = (ketik, t) => { const k = String(ketik || ''); if (t === '⌫') return k.slice(0, -1); if (t === ',') return k.indexOf(',') >= 0 ? k : (k || '0') + ',';
  if (!/^\d$/.test(t) || (k === '' && t === '0')) return k; if ((k + t).replace(',', '').length > 5) return k;
  const belakang = k.indexOf(',') >= 0 ? k.length - k.indexOf(',') - 1 : 0; return belakang >= 2 ? k : k + t; };
/** Draf isian satu wadah: baris campuran bawaan wadah itu, semuanya masih 0 takar; + tiga ketukan (merek asal, takaran, kg tuts) & pita tandai. */
export function drafIsi(merk) { return { wadah: merk, baris: L.resepWadah(merk).map((x) => ({ merk: x.merk, takar: 0 })), pilihMerek: false, samakan: false, ketik: '', buka: false, merkTiga: '', takaranTiga: '', kgTiga: '', tandai: null, yakinBuka: false, gudangBuka: false }; }
const drafUntuk = (st, merk) => (st.isiW && st.isiW.wadah === merk ? Object.assign(drafIsi(merk), st.isiW) : drafIsi(merk));
// 30 Sep (owner: "terlalu banyak tombol & tampilan"): wadah aktif menampilkan SATU cara isi ulang sekaligus — "Karung / ½ / kg" (tiga ketukan)
// atau "Serok takar" (− / + takar, bisa campur karung) — pilihan terakhir diingat per perangkat; kabar tombol panel tampil tepat di bawah tombolnya.
const KUNCI_CARA = 'miqbal_isi_ulang_cara_v1';
let caraMemori = null;   // salinan di memori: tetap berlaku walau penyimpanan perangkat menolak (mode privat / penuh)
export const caraIsiUlang = () => { if (caraMemori) return caraMemori; try { return localStorage.getItem(KUNCI_CARA) === 'takar' ? 'takar' : 'tiga'; } catch (e) { return 'tiga'; } };
const setelCara = (c) => { caraMemori = c === 'takar' ? 'takar' : 'tiga'; try { localStorage.setItem(KUNCI_CARA, caraMemori); } catch (e) { /* abaikan: salinan memori tetap */ } };
/** Kabar tombol panel yang masih berlaku (s.kabar belum diganti kabar lain) untuk wadah ini → satu pita tepat di bawah blok isi ulang yang tampil. */
const pitaKabar = (s, merk) => { const k = s && s.kabarW; if (!k || k.wadah !== merk || !k.teks || k.teks !== s.kabar) return '';
  return h`<div class="pita-info ${s.kabarAwas ? 'awas' : 'emas'}" data-k="kabar-panel-${merk}">${k.teks}</div>`; };
/** Takaran tiga ketukan dari draf → { jenis, kg? } untuk wbSusunIsiUlangTiga. */
const takaranDraf = (d) => (d.takaranTiga === 'karung' ? { jenis: 'karung' } : d.takaranTiga === 'setengah' ? { jenis: 'setengah' } : { jenis: 'kg', kg: d.kgTiga });

// ---------- SISA BUKU karung (< 1 karung) → taruh di belakang wadah / tuang ke wadah (owner 8 Des 2026, butir 3c; logika: sisa-buku-logika.js) ----------
// Satu blok untuk tiga pintu: panel "habis" di Jual (pilih wadah → taruh / tuang), slot kosong "?" deretan di Stok (taruh di sini), isi ulang tiga ketukan
// (merek bersisa → tuang semua). Draf di s.sisaB per merek: wadah & cara (yang belum ditetapkan pintunya), hasil timbang, alasan selisih, ketukan kedua.
const sbKG = (n) => DESIMAL(n) + ' kg';
// Draf milik pintu lain (merek sama, wadah / cara lain — mis. slot W7 lalu isi ulang W2) tidak dibawa: hasil timbang & alasannya milik pintu tempat diketik.
const sbDraf = (s, merk, O) => { const d0 = s && s.sisaB && s.sisaB.merk === merk ? s.sisaB : {}; const o = O || {};
  const d = (o.wadah && d0.wadah && d0.wadah !== o.wadah) || (o.cara && d0.cara && d0.cara !== o.cara) ? {} : d0;
  return { merk, wadah: (O && O.wadah) || d.wadah || '', cara: (O && O.cara) || d.cara || '', kg: String(d.kg || ''), alasan: String(d.alasan || ''), yakin: d.yakin && typeof d.yakin === 'object' ? d.yakin : {} }; };
/**
 * Blok SISA BUKU. S = SBK.sbkSisa(…) yang ada (ada:true); s = keadaan layar (punya sisaB). opsi: { wadah?, cara? (sudah ditetapkan pintunya), judul? (false = tanpa
 * baris judul), keranjang (keadaan keranjang Jual — isi wadah & yang dipegang nota), akun }.
 */
export function blokSisaBuku(S, s, opsi) {
  // kk: satu merek bisa tampil di dua pintu sekaligus (Stok: slot kosong + isi ulang wadah yang dibuka) — kunci data-k ikut pintunya
  const O = opsi || {}; const M = S.merk; const kk = M + '|' + (O.wadah || '') + '|' + (O.cara || ''); const d = sbDraf(s, M, O); const tb = tombolAkun(O.akun || null, 'isiUlang');
  const kgK = d.kg.trim(); const nK = kgK ? angkaTokoKetik(kgK) : S.bukuKg; const X = isFinite(nK) ? Math.round(nK * 100) / 100 : 0; const beda = !!kgK && Math.abs(X - S.bukuKg) >= 0.005;
  const P = SBK.sbkPintu(X > 0 ? X : S.bukuKg, O.keranjang || null); const p = d.wadah ? P.find((x) => x.W === d.wadah) : null;
  const boleh = !!p && !!d.cara && (d.cara === 'belakang' ? p.bolehTaruh : p.bolehTuang); const tolak = p && d.cara ? (d.cara === 'belakang' ? p.alasanTaruh : p.alasanTuang) : '';
  const pratinjau = !p || !d.cara ? '' : (d.cara === 'belakang' ? '→ jadi karung terbuka ' + M + ' ±' + sbKG(X) + ' di belakang wadah ' + p.W + ' (' + p.no + ', slot kosong) — dituang ke kotaknya nanti lewat isi ulang'
    : '→ isi wadah ' + p.W + ' ±' + sbKG(p.isiKg) + ' → ±' + sbKG(p.isiKg + X)) + ' · buku ' + M + ' ' + sbKG(S.bukuKg) + ' → 0 kg, lalu bisa diarsipkan'
    + (beda ? ' · selisih timbang ' + (X > S.bukuKg ? '+' : '−') + sbKG(Math.abs(X - S.bukuKg)) + ' dicatat sebagai cocokkan' : '');
  const label = !p ? '' : d.cara === 'belakang' ? 'TARUH SISA ' + sbKG(X) + ' DI BELAKANG ' + p.W : 'TUANG SISA ' + sbKG(X) + ' KE WADAH ' + p.W;
  return h`<div class="kartu sisa-buku" data-k="sisa-buku-${kk}" style="gap: 6px;">
    ${O.judul === false ? '' : h`<div class="label">Sisa buku ${M} · ${sbKG(S.bukuKg)} — kurang dari satu karung (${S.beratKarung} kg)</div>`}
    ${O.wadah ? '' : h`<div class="ket">Pindahkan ke wadah literan — buku ${M} jadi 0, lalu bisa diarsipkan:</div>
      <div class="rak-merek" data-k="sb-wadah-${kk}">${P.length ? P.map((x) => h`<div class="kaca-btn merek ${d.wadah === x.W ? 'aktif' : ''}" data-k="sbw-${kk}-${x.W}" data-aksi="sbWadah" data-merk="${M}" data-w="${x.W}"><span>${x.no} · ${x.W}</span><span class="ket">${x.slotKosong ? 'slot karung kosong' : 'karung ' + x.karungSlot} · isi ±${sbKG(x.isiKg)}</span></div>`)
        : h`<div class="ket">Belum ada wadah yang punya buku sendiri — aktifkan dulu di Stok › Wadah literan.</div>`}</div>`}
    ${p && !O.cara ? h`<div class="tombol-baris rapat" data-k="sb-cara-${kk}">
      <div class="kaca-btn ${d.cara === 'belakang' ? 'aktif' : ''} ${p.bolehTaruh ? '' : 'putus'}" data-aksi="sbCara" data-merk="${M}" data-w="${p.W}" data-cara="belakang">taruh di belakang ${p.no}</div>
      <div class="kaca-btn ${d.cara === 'tuang' ? 'aktif' : ''} ${p.bolehTuang ? '' : 'putus'}" data-aksi="sbCara" data-merk="${M}" data-w="${p.W}" data-cara="tuang">tuang ke wadah ${p.no}</div></div>` : ''}
    ${p && d.cara ? (boleh ? h`<div class="ket" data-k="sb-pratinjau-${kk}">${pratinjau}</div>
      <div class="tombol-baris rapat"><input class="ketik-nama sempit" type="text" inputmode="decimal" placeholder="ditimbang? kg" value="${d.kg}" data-ketik="sbKg" data-merk="${M}" data-w="${p.W}" data-cara="${d.cara}" data-k="sbkg-${kk}"><span class="ket">kosong = sesuai buku ${sbKG(S.bukuKg)}</span></div>
      ${beda ? h`<input class="ketik-nama" type="text" placeholder="alasan selisih timbang (mis. tumpah, timbangan beda)" value="${d.alasan}" data-ketik="sbAlasan" data-merk="${M}" data-w="${p.W}" data-cara="${d.cara}" data-k="sbal-${kk}">` : ''}
      ${tb.boleh ? h`<div class="kaca-btn ${Object.keys(d.yakin).length ? 'awas' : 'aktif emas'}" data-k="sb-simpan-${kk}" data-aksi="sbSimpan" data-merk="${M}" data-w="${p.W}" data-cara="${d.cara}">${label}</div>`
        : h`<div class="kaca-btn mati" data-k="sb-simpan-${kk}" data-aksi="tombolMati" data-kal="${tb.kalimat}">${label}</div>`}`
      : h`<div class="ket awas-teks" data-k="sb-tolak-${kk}">${tolak}</div>`) : ''}
  </div>`;
}

/** Pita kabar blok sisa buku: kabarSB = kabar yang lahir dari blok itu dan masih berlaku. selainPanel = kabar yang juga ditambat ke panel isi ulang (kabarW,
 * tuang ke wadah) tidak digambar dua kali di layar yang sama-sama menggambar panelnya. */
export function pitaKabarSisa(s, k, selainPanel) {
  if (!s || !s.kabarSB || s.kabarSB !== s.kabar || (selainPanel && s.kabarW && s.kabarW.teks === s.kabar)) return '';
  return h`<div class="pita-info ${s.kabarAwas ? 'awas' : 'emas'}" data-k="${k}">${s.kabar}</div>`;
}
/**
 * PINTU JUAL — bagian SISA BUKU di panel "habis" lembar Jual (chip habis, buku belum 0). K = AR.arKeadaan(kunci); s = keadaan Jual (juga keranjangnya).
 * → { SS, saran (sambungan kalimat "(buku: sisa …"), blok (blok sisa / sebab yang menahan / pita kabarnya) }. Digambar jual.js; diuji di jsc (uji_sisa_buku).
 */
export function sisaPanelHabis(K, s, opsi) {
  const O = opsi || {}; const SS = K && K.jenis === 'beras' && !K.nol ? SBK.sbkSisa(K.nama, s) : null;
  return { SS, saran: SS && SS.ada ? ' — pindahkan ke wadah literan (taruh di belakang / tuang), atau cocokkan, sebelum diarsipkan' : ' — cocokkan dulu sebelum diarsipkan',
    blok: h`${SS && SS.ada ? blokSisaBuku(SS, s, { keranjang: s, akun: O.akun || null }) : SS && SS.kurangSatu ? h`<div class="ket awas-teks" data-k="sisa-tertahan-${K.kunci}">Sisa ${DESIMAL(SS.bukuKg)} kg ini belum bisa dipindah ke wadah literan: ${SS.alasan}</div>` : ''}
      ${pitaKabarSisa(s, 'kabar-sisa-' + K.kunci, false)}` };
}
/**
 * PINTU STOK — slot kosong "?" deretan (Stok › Wadah literan): selain karung baru lewat isi ulang, SISA BUKU merek yang tinggal < 1 karung bisa ditaruh di slot W
 * (bukunya jadi 0). Di sini sisa cuma bisa DITARUH: sisa ≤ 0,5 kg (dianggap karung habis di deretan — taruhnya pasti ditolak) tidak ditawarkan sebagai chip,
 * cukup disebut dengan jalannya (tuang lewat isi ulang wadah). opsi: { keranjang, akun }. Digambar stok.js; diuji di jsc (uji_sisa_buku).
 */
export function blokSisaSlot(W, s, opsi) {
  const O = opsi || {}; const C = WB.wbAktif(W) && !L.karungUntukWadah(W).dariCatatan ? SBK.sbkCalonSlot(O.keranjang || null) : { taruh: [], kecil: [] }; const CS = C.taruh;
  const pilih = CS.find((c) => s && s.sisaB && s.sisaB.merk === c.merk && s.sisaB.wadah === W) || null;
  return h`${CS.length ? h`<div class="label" style="font-size: 9px;">Atau taruh SISA BUKU di sini — merek yang bukunya tinggal kurang dari satu karung (bukunya jadi 0, lalu bisa diarsipkan)</div>
      <div class="rak-merek" data-k="sb-calon-${W}">${CS.map((c) => h`<div class="kaca-btn merek ${pilih && pilih.merk === c.merk ? 'aktif' : ''}" data-k="sbc-${c.merk}" data-aksi="sbPilih" data-merk="${c.merk}" data-w="${W}" data-cara="belakang"><span>${c.merk}</span><span class="ket">sisa ${sbKG(c.bukuKg)}</span></div>`)}</div>` : ''}
    ${C.kecil.length ? h`<div class="ket" data-k="sb-kecil-${W}">Sisa buku ${C.kecil.map((c) => c.merk + ' ' + sbKG(c.bukuKg)).join(', ')} terlalu kecil untuk ditaruh di deretan (${DESIMAL(WB.WB_KB_HABIS_KG)} kg ke bawah = karung habis) — tuang langsung ke wadahnya: ketuk "buka wadah ›", pilih mereknya, takaran "sisa · semua".</div>` : ''}
    ${pilih ? blokSisaBuku(pilih, s, { wadah: W, cara: 'belakang', judul: false, keranjang: O.keranjang || null, akun: O.akun || null }) : ''}`;
}

/** Blok ISI ULANG TIGA KETUKAN (wadah aktif). keranjang = keadaan keranjang Jual; akun = akun yang memegang perangkat (hak tombol). */
function blokTiga(merk, d, nyata, atur, tb, s, keranjang, akun) {
  const KB = WB.wbKarungBelakangWadah(merk).filter((k) => k.bukuKg > 0.004); const ada = {}; KB.forEach((k) => { ada[k.merk] = 1; });
  const gudang = L.calonKarung().filter((t) => !ada[t.merk]); const KW = WB.wbKarungWadah(merk);
  const M = d.merkTiga; const berat = M ? L.beratKarungBuka(M) : 0;
  const KBk = KB.find((k) => k.merk === M); const TG = M ? L.tumpukanGudang(M) : null;
  // 3c (owner 8 Des 2026): merek yang bukunya tinggal SISA (< 1 karung, dari tumpukan gudang) → "sisa X kg · semua" jadi takaran PERTAMA (bawaan) — dituang lewat
  // blok sisa buku. 1 karung / ½ / kg TETAP ada (karung baru yang belum dicatat masuk → buku kurang → pita TANDAI UNTUK DICOCOKKAN, putaran 39 d).
  // 'sisa' yang tertinggal di draf padahal sisanya kini tertahan = belum memilih takaran (tanpa tombol ISI ULANG).
  const tM = M && !KBk ? gudang.find((t) => t.merk === M) : null; const SSM = tM ? SBK.sbkSisa(M, keranjang, tM) : null;
  const tk = SSM && SSM.ada && !d.takaranTiga ? 'sisa' : d.takaranTiga; const sisaTiga = tk === 'sisa' && !!(SSM && SSM.ada);
  const kg = !M ? 0 : tk === 'karung' ? berat : tk === 'setengah' ? Math.round(berat / 2 * 100) / 100 : tk === 'kg' ? L.angkaKetik(d.kgTiga) : 0;
  // 39c: karung di belakang yang masih bersisa tapi kurang dari yang diminta → dituang SEADANYA dulu (tanpa karung baru); karung baru baru ditanya sesudah sisanya 0
  const seadanya = !!(kg > 0 && KBk && KBk.bukuKg + 0.004 < kg); const kgTuang = seadanya ? Math.round(KBk.bukuKg * 100) / 100 : kg;
  // SBW-5: batas menggunung diperiksa dengan kg yang BENAR-BENAR dituang (seadanya = sisa karung di belakang), sama dengan wbSusunIsiUlangTiga
  const isiBaru = kgTuang > 0 ? Math.round((nyata.sisaNyataKg + kgTuang) * 100) / 100 : 0; const lewat = isiBaru > atur.puncakKg + 0.0001;
  const takaranTeks = tk === 'karung' ? '1 karung' : tk === 'setengah' ? '½ karung' : kg > 0 ? wpKG(kg) : 'kg';
  const siap = !!(M && tk && tk !== 'sisa' && kg > 0 && !lewat);
  const butuhBuka = kg > 0 && !seadanya ? Math.max(0, Math.round((kg - (KBk ? KBk.bukuKg : 0)) * 100) / 100) : 0; const nBuka = butuhBuka > 0.004 ? Math.ceil((butuhBuka - 0.0001) / berat) : 0;
  // putaran 39c (owner 30 Sep): karung di belakang habis / kosong → PERINGATAN + dua ketukan sebelum karung baru dibuka dari tumpukan gudang; beras berganti merek disebut
  const slot = L.karungUntukWadah(merk); const berganti = !!(M && !KBk && slot.terakhirMerk && slot.terakhirMerk !== M);
  const slotAsal = slot.dariCatatan ? WB.wbMerkAsal(slot.merk) : '';   // merek asal karung yang SEDANG berdiri di belakang wadah ini ('' bila slot kosong)
  const awasBuka = !nBuka ? '' : (KBk ? 'Karung ' + M + ' di belakang wadah ' + merk + ' tinggal ±' + wpKG(KBk.bukuKg) + ', kurang ' + wpKG(butuhBuka)
    : slot.kosong ? 'Tidak ada karung di belakang wadah ' + merk + ' (' + slot.alasanKosong + ')' : slotAsal && slotAsal !== M ? 'Tidak ada karung ' + M + ' di belakang wadah ' + merk + ' (yang berdiri di situ: ' + slotAsal + ')' : slot.dariCatatan ? 'Karung ' + M + ' di belakang wadah ' + merk + ' habis' : 'Belum ada karung di belakang wadah ' + merk) + ' — ' + nBuka + ' karung baru diambil dari tumpukan gudang'
    + (TG && TG.adaBuku ? ' (' + wpKG(TG.kg) + ' → ' + wpKG(TG.kg - nBuka * berat) + (TG.kg - nBuka * berat < -0.004 ? ', KURANG — nanti ditanya' : '') + ')' : '') + (berganti ? ' · beras di belakang ' + merk + ' berganti: ' + slot.terakhirMerk + ' → ' + M : '') + '. Ketuk ISI ULANG sekali lagi untuk membuka & mengisi.';
  const pratinjau = !kg ? '' : lewat ? 'Kalau dituang ' + (seadanya ? 'sisa karung di belakang ' : '') + wpKG(kgTuang) + ' wadah jadi ±' + wpKG(isiBaru) + ' — MELEBIHI ' + wpKG(atur.puncakKg) + ' yang muat; paling banyak ±' + wpKG(Math.max(0, atur.puncakKg - nyata.sisaNyataKg)) + ' (pilih takaran kg)'
    : seadanya ? '→ karung ' + M + ' di belakang tinggal ±' + wpKG(KBk.bukuKg) + ' (minta ' + wpKG(kg) + ') — dituang SEADANYA ' + wpKG(kgTuang) + ' sampai karungnya bersih 0; isi wadah jadi ±' + wpKG(Math.round((nyata.sisaNyataKg + kgTuang) * 100) / 100) + '. Karung baru dari tumpukan ditanya sesudahnya.'
    : '→ isi wadah jadi ±' + wpKG(isiBaru) + (KBk ? ' · dari karung ' + M + ' di belakang (sisa ±' + wpKG(KBk.bukuKg) + ')' : '')
      + (nBuka ? ' · ' + nBuka + ' karung ' + M + ' dibuka dari tumpukan gudang' + (TG && TG.adaBuku ? ' (' + wpKG(TG.kg) + ' → ' + wpKG(TG.kg - nBuka * berat) + (TG.kg - nBuka * berat < -0.004 ? ', KURANG — nanti ditanya' : '') + ')' : '') : '');
  const langkah1 = h`<div class="label">1 · Beras apa yang dituang</div>
    <div class="rak-merek" data-k="rak-merek-${merk}">
      ${KB.map((k) => h`<div class="kaca-btn merek ${M === k.merk ? 'aktif' : ''}" data-k="mt-kb-${k.merk}" data-aksi="wdMerkTiga" data-wadah="${merk}" data-merk="${k.merk}"><span>${k.merk}</span><span class="ket">karung di belakang · sisa ±${wpKG(k.bukuKg)}</span></div>`)}
      ${KB.length && !(s && s.gudangW === merk) && !gudang.some((t) => t.merk === M) ? (gudang.length ? h`<div class="kaca-btn merek putus" data-k="gd-buka-${merk}" data-aksi="wdGudangBuka" data-wadah="${merk}"><span>karung lain dari gudang</span><span class="ket">${gudang.length} merek · ketuk untuk memilih</span></div>` : '') : gudang.map((t) => { const sisaT = SBK.sbkSisa(t.merk, keranjang, t);
        return h`<div class="kaca-btn merek ${M === t.merk ? 'aktif' : ''}" data-k="mt-gd-${t.merk}" data-aksi="wdMerkTiga" data-wadah="${merk}" data-merk="${t.merk}"><span>${t.merk}</span><span class="ket">${sisaT.ada ? 'sisa ' + sbKG(sisaT.bukuKg) + ' · kurang dari 1 karung' : 'tumpukan gudang ' + wpKG(t.kg) + (t.karung ? ' · ' + t.karung + ' karung' : '')}</span></div>`; })}
      ${KW.bukuKg > 0.004 ? h`<div class="kaca-btn merek putus" data-k="mt-kw-${merk}" data-aksi="wdKeKarungWadah" data-wadah="${merk}"><span>Karung wadah ${merk}</span><span class="ket">sisihan ±${wpKG(KW.bukuKg)} · tuang balik lewat Stok › Wadah literan</span></div>` : ''}
      ${!KB.length && !gudang.length ? h`<div class="ket">Tidak ada karung yang bisa dituang — tumpukan gudang kosong di buku. Catat barang masuknya dulu.</div>` : ''}
    </div>`;
  // buku M memang tinggal < 1 karung tapi tertahan (dipegang nota / sebagian di karung terbuka) → sebabnya disebut di atas takaran, tidak diam
  return h`<div class="isi-tiga" data-k="isi-tiga-${merk}">${langkah1}
    ${SSM && SSM.kurangSatu && !SSM.ada ? h`<div class="ket awas-teks" data-k="sisa-tertahan-${merk}">Buku ${M} tinggal ${sbKG(SSM.bukuKg)} (kurang dari satu karung) — belum bisa dituang semua sebagai sisa: ${SSM.alasan}</div>` : ''}
    ${M ? h`<div class="label">2 · Takarannya</div>
      <div class="tombol-baris rapat" data-k="takaran-${merk}">${SSM && SSM.ada ? h`<div class="kaca-btn ${tk === 'sisa' ? 'aktif' : ''}" data-k="takaran-sisa-${merk}" data-aksi="wdTakaranTiga" data-wadah="${merk}" data-t="sisa">sisa ${sbKG(SSM.bukuKg)} · semua</div>` : ''}${WB.WB_TAKARAN.map(([id, nm]) => h`<div class="kaca-btn ${tk === id ? 'aktif' : ''}" data-aksi="wdTakaranTiga" data-wadah="${merk}" data-t="${id}">${nm}${id === 'karung' ? ' (' + wpKG(berat) + ')' : id === 'setengah' ? ' (' + wpKG(berat / 2) + ')' : ''}</div>`)}</div>
      ${sisaTiga ? h`<div class="ket" data-k="sisa-tiga-${merk}">Buku ${M} tinggal sisa ${sbKG(SSM.bukuKg)} (kurang dari satu karung) — dituang semua ke wadah ini. Yang dituang karung baru ${M} yang belum dicatat masuk? Pilih 1 karung / ½ / kg.</div>
        ${blokSisaBuku(SSM, s, { wadah: merk, cara: 'tuang', judul: false, keranjang, akun })}` : ''}
      ${tk === 'kg' ? h`<div class="angka" data-k="angka-tiga-${merk}">${d.kgTiga || '0'} <span class="ket">kg</span></div>
        <div class="tuts" data-k="tuts-tiga-${merk}">${TUTS_TIGA.map((k) => h`<div class="k ${/^\d$/.test(k) ? '' : 'f'}" data-aksi="wdTutsTiga" data-wadah="${merk}" data-t="${k}">${k}</div>`)}</div>` : ''}
      ${pratinjau ? h`<div class="ket ${lewat ? 'awas-teks' : ''}" data-k="pratinjau-tiga-${merk}">${pratinjau}</div>` : ''}
      ${siap && nBuka ? h`<div class="pita-info ${d.yakinBuka ? 'awas' : 'emas'}" data-k="awas-buka-${merk}">${awasBuka}</div>` : ''}` : ''}
    ${M && tk && tk !== 'sisa' ? (tb.boleh ? h`<div class="kaca-btn ${siap ? (nBuka && d.yakinBuka ? 'awas' : 'aktif emas') : 'mati'}" data-k="tombol-tiga-${merk}" data-aksi="wdIsiTiga" data-wadah="${merk}">${siap ? (seadanya ? 'ISI ULANG · seadanya ' + wpKG(kgTuang) + ' ' + M + ' (karung bersih 0)' : nBuka ? (d.yakinBuka ? 'YAKIN — buka ' + nBuka + ' karung ' + M + ' dari tumpukan & ISI ULANG' : 'ISI ULANG · ' + takaranTeks + ' ' + M + ' — buka ' + nBuka + ' karung dari tumpukan?') : 'ISI ULANG · ' + takaranTeks + ' ' + M) : tk === 'kg' && !(kg > 0) ? 'ISI ULANG — ketik dulu berapa kg' : 'ISI ULANG — kurangi takarannya'}</div>`
      : h`<div class="kaca-btn mati" data-k="tombol-tiga-${merk}" data-aksi="tombolMati" data-wadah="${merk}" data-kal="${tb.kalimat}">ISI ULANG · ${takaranTeks} ${M}</div>`) : ''}
  </div>`;
}

/** Gambar panel. s = keadaan layar (punya isiW; boleh punya keranjang/antrean supaya literan di keranjang ikut dihitung). opsi: { lipat?, akun? } */
export function panelIsiUlang(merk, s, keranjang, opsi) {
  const d = drafUntuk(s, merk); const lipat = !!(opsi && opsi.lipat) && !d.buka; const hit = L.hitungTakar(merk, d.baris, keranjang); const atur = L.aturWadah();
  const nyata = L.tinggiWadah(merk, keranjang);
  const resep = L.resepWadah(merk); const campuran = resep.length > 1;
  const calon = d.pilihMerek ? L.calonCampur(d.baris.map((x) => x.merk)) : []; const DR = nyata.diketahui && !lipat ? L.deretanKarung().filter((k) => !k.no || k.dicatat) : [];   // 39b no. 26: slot KOSONG ("?" di Stok) tidak tampil sebagai karung ±0 kg bernama wadahnya
  // putaran 39: wadah AKTIF = satu buku — isi wadah = buku (satu angka), komposisi & jam/siapa turunan isi ulang, selisih catatan karung belakang vs buku disebut
  const aktif = WB.wbAktif(merk); const cara = aktif ? caraIsiUlang() : 'takar';
  // draf takar yang TERSEMBUNYI (cara tiga ketukan) tidak ikut menggambar isi rencana
  const kgT = !aktif || cara === 'takar' ? hit.kg : 0; const w = L.tinggiWadah(merk, keranjang, kgT); const KT = aktif ? WB.wbKomposisiTurunan(merk, keranjang) : null; const SEL = aktif ? WB.wbSelisihWadah(merk, keranjang) : null;
  const hari = hariIniIso((keranjang && keranjang.sekarang) || new Date()); const tb = tombolAkun(opsi && opsi.akun ? opsi.akun : null, 'isiUlang');
  const pitaTandai = d.tandai ? h`<div class="pita-info emas pita-tandai" data-k="pita-tandai-${merk}"><div>${d.tandai.kalimat}</div>
      <div class="tombol-baris rapat"><div class="kaca-btn" data-aksi="wdKeStok" data-wadah="${merk}" data-merk="${d.tandai.merk}">Catat barang masuk dulu</div><div class="kaca-btn awas" data-aksi="${d.tandai.jalur === 'tiga' ? 'wdIsiTiga' : 'wdCatat'}" data-wadah="${merk}" data-tandai="1">TANDAI UNTUK DICOCOKKAN</div></div>
      <div class="ket tautan" data-aksi="wdTandaiBatal" data-wadah="${merk}">tidak jadi</div></div>` : '';
  return h`<div class="panel-wadah" data-k="panel-wadah-${merk}">
    <div class="baris-wadah"><div class="gambar-chip besar">${mentah(gambarWadah(w))}</div>
      <div><div class="ket">${!nyata.diketahui ? 'Isi wadah ini belum pernah disamakan dengan kenyataan, jadi belum bisa digambar. Tandai dulu isinya sekarang ↓'
        : (aktif ? 'Isi wadah = buku ±' : 'Isi wadah ±') + wpKG(nyata.sisaNyataKg) + (kgT ? ' → ±' + wpKG(hit.isiBaru) : '') + ' · rata ' + DESIMAL(atur.penuhKg) + ' kg · menggunung sampai ' + DESIMAL(atur.puncakKg) + ' kg'
          + (nyata.lewat ? ' · sudah terjual ' + wpKG(nyata.lewat) + ' LEBIH dari isinya — lupa mencatat isi ulang?' : '')}</div>
        ${aktif ? h`<div class="ket" data-k="komposisi-${merk}">${nyata.perluIsi ? 'SAATNYA ISI ULANG · ' : ''}${KT.teks}${KT.terakhir && KT.terakhir.tanggal && KT.terakhir.tanggal !== hari ? ' (' + tanggalPendek(KT.terakhir.tanggal) + ')' : ''}</div>${SEL.ada ? h`<div class="ket awas-teks" data-k="selisih-${merk}">${SEL.teks}</div>` : ''}`
          : h`${nyata.diketahui ? h`<div class="ket">${nyata.perluIsi ? 'SAATNYA ISI ULANG · ' : ''}isi terakhir ${tanggalPendek(nyata.isiTerakhirTanggal)} ${nyata.isiTerakhirJam}</div>` : ''}<div class="ket" data-k="belum-aktif-${merk}">Buku wadah belum aktif — aktifkan di Stok › Wadah literan</div>`}</div></div>
    ${opsi && opsi.lipat ? h`<div class="kaca-btn ${lipat && (!nyata.diketahui || nyata.perluIsi) ? 'aktif' : ''}" data-aksi="wdBuka" data-wadah="${merk}">${lipat ? (nyata.diketahui ? (aktif ? (cara === 'takar' ? (nyata.perluIsi ? 'ISI ULANG WADAH — serok takar' : 'Isi ulang wadah (serok takar)') : nyata.perluIsi ? 'ISI ULANG WADAH — pilih beras & takarannya' : 'Isi ulang wadah (karung / kg)') : (nyata.perluIsi ? 'ISI ULANG WADAH — takar demi takar' : 'Isi ulang wadah (− / + takar)')) : 'Tandai isi wadah sekarang') : 'tutup isi ulang'}</div>` : ''}
    ${lipat ? '' : h`${pitaTandai}${aktif && nyata.diketahui ? h`<div class="jalur rapat" data-k="cara-isi-${merk}"><div class="seg ${cara === 'tiga' ? 'aktif' : ''}" data-aksi="wdCara" data-wadah="${merk}" data-cara="tiga">Karung / ½ / kg</div><div class="seg ${cara === 'takar' ? 'aktif' : ''}" data-aksi="wdCara" data-wadah="${merk}" data-cara="takar">Serok takar · bisa campur</div></div>` : ''}${aktif && (cara === 'tiga' || !nyata.diketahui) ? blokTiga(merk, d, nyata, atur, tb, s, keranjang, opsi && opsi.akun ? opsi.akun : null) : ''}${nyata.diketahui && (!aktif || cara === 'takar') ? h`
      <div class="deretan-karung" data-k="deretan-${merk}"><div class="label" style="font-size: 9px;">Deretan karung terbuka di belakang · ketuk = +1 takar dari karung itu</div>
        <div class="deretan-isi">${DR.map((k) => { const dipakai = d.baris.filter((x) => x.merk === k.merk && (x.dari !== undefined ? String(x.dari) : L.lokasiSumber(x.merk, merk)) === k.lokasi).reduce((a, x) => a + x.takar, 0);
          return h`<div class="karung-deret ${dipakai ? 'dipakai' : ''} ${k.lokasi === merk ? 'sendiri' : ''}" data-k="dk-${k.merk}|${k.lokasi}" data-aksi="wdDariKarung" data-wadah="${merk}" data-merk="${k.merk}" data-dari="${k.lokasi}" title="${k.letak}"><div class="gambar-chip">${mentah(gambarKarungStok(k))}</div><div class="nm">${k.merkAsal || k.merk}</div><div class="ket">${k.no ? k.no + ' · ' : ''}${k.diketahui ? '±' + wpKG(k.sisaKg) : 'belum ditandai'}</div>${dipakai ? h`<div class="pil kecil">${dipakai} takar</div>` : ''}</div>`; })}${DR.length ? '' : h`<div class="ket">Belum ada karung terbuka yang ditandai — buka karung di Stok → Wadah literan.</div>`}</div></div>
      ${d.baris.map((x, i) => { const k = hit.sumber.find((y) => y.merk === x.merk && (x.dari === undefined || y.dari === String(x.dari))); const kr = k ? k.karung : L.karungBelakang(x.merk, x.dari !== undefined ? x.dari : L.lokasiSumber(x.merk, merk)); const tg = k && k.bukaKarung ? L.tumpukanGudang(x.merk) : null;
        const letak = kr.lokasi === merk ? 'karung di belakang wadah ini' : kr.lokasi ? 'karung di belakang wadah ' + kr.lokasi + (kr.yatim ? ' (dulu)' : '') : 'karung bahan campuran';
        return h`<div class="baris-takar" data-k="takar-${x.merk}-${x.dari === undefined ? 'oto' : x.dari}">
          <span class="kiri"><span class="nm">${x.merk}</span></span>
          <span class="langkah"><div class="kaca-btn" data-aksi="wdKurang" data-wadah="${merk}" data-i="${i}">−</div><span class="n">${x.takar} <span class="ket">takar</span></span><div class="kaca-btn aktif" data-aksi="wdTambah" data-wadah="${merk}" data-i="${i}">+</div></span>
          <span class="n kg">${wpKG(x.takar * atur.takarKg)}</span>
          <span class="bawah"><span class="w ${k && (k.bukaKarung || k.habisKhusus) ? 'awas-teks' : ''}">${letak + ' · '}${kr.diketahui ? 'sisa ±' + wpKG(kr.sisaKg) + (k && k.seadanya ? ' — tidak cukup ' + x.takar + ' takar (' + wpKG(k.kgMinta) + '): dituang SEADANYA ' + wpKG(k.kg) + ' sampai karungnya bersih 0, kurang ' + wpKG(k.kurangKg) + ' tidak ditambal' : '') + (k && k.bukaKarung ? ' — HABIS, ' + k.bukaKarung + ' karung baru diambil dari tumpukan gudang' + (tg && tg.adaBuku ? ' (' + wpKG(tg.kg) + ' → ' + wpKG(tg.kg - k.bukaKarung * tg.beratKarung) + ')' : '') : '') + (k && k.habisKhusus ? ' — KOSONG: ' + (k.habisKhusus === 'karung' ? 'karung sisihan tidak punya karung baru di tumpukan — pilih karung lain' : 'buka satu kemasan adukan lagi dulu (Stok › karung di belakang › Hasil adukan), atau pilih karung lain') : '') : 'belum ditandai dibuka — buka/samakan di Stok › Wadah literan › Karung di belakang'}</span>${d.baris.length > 1 ? h`<span class="ket buang" data-aksi="wdBuangBaris" data-wadah="${merk}" data-i="${i}">lepas</span>` : ''}</span></div>`; })}
      <div class="tombol-baris rapat">
        ${campuran ? h`<div class="kaca-btn" data-aksi="wdPutaran" data-wadah="${merk}">+ 1 putaran (${resep.map((x) => x.takar).join(' : ')})</div>` : ''}
        <div class="kaca-btn" data-aksi="wdSampai" data-wadah="${merk}" data-target="rata">sampai rata</div>
        <div class="kaca-btn" data-aksi="wdSampai" data-wadah="${merk}" data-target="puncak">sampai menggunung</div>
        ${d.baris.length < L.WADAH_MAKS_RESEP ? h`<div class="kaca-btn putus" data-aksi="wdCampur" data-wadah="${merk}">${d.pilihMerek ? 'batal campur' : '+ campur karung lain'}</div>` : ''}
      </div>
      ${d.pilihMerek ? h`<div class="tombol-baris rapat" data-k="calon-campur">${calon.length ? calon.map((m) => h`<div class="kaca-btn" data-aksi="wdPilihMerek" data-wadah="${merk}" data-merk="${m}">${m}</div>`) : h`<div class="ket">Tidak ada karung lain yang masih punya stok di gudang.</div>`}</div>` : ''}
      ${hit.takar ? h`<div class="ket ${hit.lewat ? 'awas-teks' : ''}">${hit.takar} takar × ${DESIMAL(atur.takarKg)} kg = ${wpKG(hit.kg)}${hit.banding ? ' · perbandingan ' + hit.banding : ''}${hit.lewat ? ' — MELEBIHI ' + wpKG(atur.puncakKg) + ' yang muat, kurangi takarnya' : ''}</div>` : ''}
      ${(() => { const nb = hit.sumber.reduce((a, x) => a + (x.bukaKarung || 0), 0); return tb.boleh ? h`${hit.takar && !hit.lewat && nb ? h`<div class="pita-info ${d.yakinBuka ? 'awas' : 'emas'}" data-k="awas-buka-catat-${merk}">Karung di belakang habis / kurang — ${nb} karung baru diambil dari tumpukan gudang (${hit.sumber.filter((x) => x.bukaKarung).map((x) => x.bukaKarung + ' ' + (x.merkAsal || x.merk)).join(', ')}). Ketuk CATAT sekali lagi untuk membuka & mencatat.</div>` : ''}<div class="kaca-btn ${hit.takar && !hit.lewat && !hit.sumber.some((x) => x.habisKhusus) ? (nb && d.yakinBuka ? 'awas' : 'aktif emas') : 'mati'}" data-aksi="wdCatat" data-wadah="${merk}">${hit.takar && hit.sumber.some((x) => x.habisKhusus) ? 'Ada karung KOSONG di isian ini — lepas barisnya dulu' : hit.takar ? (nb ? (d.yakinBuka ? 'YAKIN — buka ' + nb + ' karung dari tumpukan & CATAT ' + hit.takar + ' TAKAR' : 'ISI ULANG · CATAT ' + hit.takar + ' TAKAR — buka ' + nb + ' karung dari tumpukan?') : hit.sumber.some((x) => x.seadanya) ? 'ISI ULANG · CATAT ' + hit.takar + ' TAKAR (seadanya ' + wpKG(hit.kg) + ', karung bersih)' : 'ISI ULANG · CATAT ' + hit.takar + ' TAKAR') : 'ISI ULANG — ketuk + tiap takar yang dituang'}</div>`
        : h`<div class="kaca-btn mati" data-aksi="tombolMati" data-wadah="${merk}" data-kal="${tb.kalimat}">${hit.takar ? 'ISI ULANG · CATAT ' + hit.takar + ' TAKAR' : 'ISI ULANG — ketuk + tiap takar yang dituang'}</div>`; })()}
` : ''}`}
    <div class="ket tautan" data-aksi="wdSamakanBuka" data-wadah="${merk}">${d.samakan ? 'tutup' : nyata.diketahui ? 'angkanya tidak cocok dengan kotaknya? samakan' : 'tandai isi wadah sekarang'}</div>
    ${d.samakan || !nyata.diketahui ? h`<div class="tombol-baris rapat" data-k="samakan-wadah">
      <div class="kaca-btn" data-aksi="wdSamakan" data-wadah="${merk}" data-kg="${atur.penuhKg}">rata (${DESIMAL(atur.penuhKg)} kg)</div>
      <div class="kaca-btn" data-aksi="wdSamakan" data-wadah="${merk}" data-kg="${atur.puncakKg}">menggunung (${DESIMAL(atur.puncakKg)} kg)</div>
      <input class="ketik-nama sempit" id="wdKetik-${merk}" type="text" inputmode="decimal" placeholder="kg" value="${d.ketik}" data-ketik="wdKetik" data-wadah="${merk}">
      <div class="kaca-btn" data-aksi="wdSamakan" data-wadah="${merk}" data-kg="ketik">pakai angka ini</div></div>` : ''}
    ${pitaKabar(s, merk)}
  </div>`;
}

/**
 * Penangan ketukan panel — dipasang ke delegasi layar. set/st = keadaan layar; tulis(r) = tulis dokumen lalu kabari (false bila gagal); keranjang() = keadaan
 * keranjang Jual; bukaStok(lembar, tab, isi) = pintu ke layar Stok bila layar ini punya (Jual); tanpa itu, kabar yang menyebut jalannya.
 */
export function aksiPanelWadah({ set, st, tulis, keranjang, waktu, sesudahCatat, bukaStok }) {
  const draf = (merk) => { const d = drafUntuk(st(), merk); return Object.assign({}, d, { baris: d.baris.map((x) => Object.assign({ merk: x.merk, takar: x.takar }, x.dari !== undefined ? { dari: x.dari } : {})), tandai: d.tandai ? Object.assign({}, d.tandai) : null }); };
  const ubah = (merk, f) => { const d = draf(merk); f(d); set({ isiW: d }); };
  // putaran 39 (owner d): buku merek asal kurang → ketukan pertama menyimpan daftarnya ke draf & menggambar pita (kalimat r.tolak + dua tombol); ketukan kedua menulis
  const tandaiDulu = (merk, r, jalur) => { const d = draf(merk); d.tandai = { jalur, kalimat: r.tolak, merk: String(((r.perluTandai || [])[0] || {}).merk || ''), daftar: r.perluTandai }; set({ isiW: d, kabar: r.tolak, kabarAwas: true }); };
  const selesai = (merk, d, r, el) => { set({ isiW: Object.assign(drafIsi(merk), { buka: d.buka }) }); if (sesudahCatat) sesudahCatat(merk, r, el); };
  const H = {
    tombolMati: ({ kal }) => set({ kabar: kal, kabarAwas: true }),   // tombol yang tidak boleh untuk akun ini MATI dengan kalimat sebabnya
    // cara & lipatan gudang BUKAN isian: tanpa draf isiW (draf = "ada isian belum disimpan" di Stok)
    wdCara: ({ wadah, cara }) => { setelCara(cara); if (st().isiW && st().isiW.wadah === wadah) ubah(wadah, (d) => { d.yakinBuka = false; d.tandai = null; }); else set({ caraW: caraMemori }); },
    wdGudangBuka: ({ wadah }) => set({ gudangW: wadah }),
    wdBuka: ({ wadah }) => ubah(wadah, (d) => { d.buka = !d.buka; }),
    wdTambah: ({ wadah, i }) => ubah(wadah, (d) => { d.yakinBuka = false; d.baris[Number(i)].takar += 1; }),
    wdKurang: ({ wadah, i }) => ubah(wadah, (d) => { d.yakinBuka = false; d.baris[Number(i)].takar = Math.max(0, d.baris[Number(i)].takar - 1); }),
    wdPutaran: ({ wadah }) => ubah(wadah, (d) => { d.yakinBuka = false; L.resepWadah(wadah).forEach((r) => { const b = d.baris.find((x) => x.merk === r.merk); if (b) b.takar += r.takar; else if (d.baris.length < L.WADAH_MAKS_RESEP) d.baris.push({ merk: r.merk, takar: r.takar }); }); }),
    wdSampai: ({ wadah, target }) => { const a = L.aturWadah(); const d = draf(wadah); d.yakinBuka = false; const pola = d.baris.some((x) => x.takar > 0) ? d.baris.filter((x) => x.takar > 0) : L.resepWadah(wadah);
      const r = L.takarSampai(wadah, pola, target === 'puncak' ? a.puncakKg : a.penuhKg, keranjang());
      if (!r) return set({ kabar: 'Isi wadah ' + wadah + ' belum pernah disamakan — tandai dulu isinya sekarang', kabarAwas: true });
      if (!r.some((x) => x.takar > 0)) return set({ kabar: 'Wadah ' + wadah + ' sudah ' + (target === 'puncak' ? 'menggunung penuh' : 'rata atau lebih') + ' — tidak muat satu putaran lagi', kabarAwas: false });
      d.baris = d.baris.map((x) => { const y = r.find((z) => z.merk === x.merk); return { merk: x.merk, takar: y ? y.takar : 0 }; }); r.forEach((y) => { if (!d.baris.some((x) => x.merk === y.merk)) d.baris.push(y); }); set({ isiW: d }); },
    wdCampur: ({ wadah }) => ubah(wadah, (d) => { d.yakinBuka = false; d.pilihMerek = !d.pilihMerek; }),
    wdPilihMerek: ({ wadah, merk }) => ubah(wadah, (d) => { d.yakinBuka = false; if (!d.baris.some((x) => x.merk === merk) && d.baris.length < L.WADAH_MAKS_RESEP) d.baris.push({ merk, takar: 1 }); d.pilihMerek = false; }),
    wdBuangBaris: ({ wadah, i }) => ubah(wadah, (d) => { if (d.baris.length > 1) d.baris.splice(Number(i), 1); }),
    wdDariKarung: ({ wadah, merk, dari }) => ubah(wadah, (d) => { d.yakinBuka = false; d.baris = L.tambahTakarDari(d.baris, merk, dari); }),
    wdSamakanBuka: ({ wadah }) => ubah(wadah, (d) => { d.samakan = !d.samakan; }),
    wdKetik: (v, el) => { const merk = el && el.dataset.wadah; if (!merk) return; const d = draf(merk); d.ketik = String(v).slice(0, 6); set({ isiW: d }); },
    wdSamakan: async ({ wadah, kg }) => { const d = draf(wadah); if (kg === 'ketik' && !String(d.ketik || '').trim()) return set({ kabar: 'Ketik dulu isi wadahnya (kg) — kotak isiannya masih kosong', kabarAwas: true });
      const r = L.susunIsiUlangWadah(wadah, waktu(), kg === 'ketik' ? d.ketik : kg); const jadi = await tulis(r); if (!r.tolak && jadi !== false) set({ isiW: Object.assign(drafIsi(wadah), { buka: d.buka }) }); },
    // ---- putaran 39: TIGA KETUKAN — merek asal → takaran → ISI ULANG (satu kiriman: buka karung bila perlu + takar + pindah buku)
    wdMerkTiga: ({ wadah, merk }) => ubah(wadah, (d) => { const sama = d.merkTiga === merk; d.merkTiga = sama ? '' : String(merk || ''); d.takaranTiga = ''; d.kgTiga = ''; d.tandai = null; d.yakinBuka = false; }),
    wdTakaranTiga: ({ wadah, t }) => ubah(wadah, (d) => { d.takaranTiga = String(t || ''); if (d.takaranTiga !== 'kg') d.kgTiga = ''; d.tandai = null; d.yakinBuka = false; }),
    wdTutsTiga: ({ wadah, t }) => ubah(wadah, (d) => { d.kgTiga = tekanTutsKg(d.kgTiga, t); d.tandai = null; d.yakinBuka = false; }),
    wdIsiTiga: async ({ wadah, tandai }, el) => { const d = draf(wadah);
      if (!d.merkTiga) return set({ kabar: 'Pilih dulu beras apa yang dituang', kabarAwas: true });
      if (!d.takaranTiga || d.takaranTiga === 'sisa') return set({ kabar: 'Pilih takarannya: 1 karung, ½ karung, atau kg' + (d.takaranTiga === 'sisa' ? ' — sisa buku dituang lewat tombol TUANG SISA' : ''), kabarAwas: true });
      const r = WB.wbSusunIsiUlangTiga(wadah, d.merkTiga, takaranDraf(d), waktu(), keranjang(), tandai === '1' ? { tandai: true } : {});
      if (r.perluTandai) return tandaiDulu(wadah, r, 'tiga');
      // putaran 39c: karung baru dari tumpukan tidak dibuka diam-diam — ketukan pertama cuma memperingatkan, ketukan kedua (yakinBuka) yang menulis
      if (!r.tolak && r.hitung && r.hitung.dibuka > 0 && !d.yakinBuka) { ubah(wadah, (x) => { x.yakinBuka = true; }); return set({ kabar: 'Karung ' + d.merkTiga + ' di belakang wadah ' + wadah + ' habis / kurang — ' + r.hitung.dibuka + ' karung baru akan dibuka dari tumpukan gudang. Ketuk ISI ULANG sekali lagi kalau memang begitu.', kabarAwas: true }); }
      const berhasil = await tulis(r); if (!r.tolak && berhasil !== false) { selesai(wadah, d, r, el);
        if (r.hitung && r.hitung.seadanya) ubah(wadah, (x) => { x.buka = d.buka; x.merkTiga = d.merkTiga; x.takaranTiga = d.takaranTiga; x.kgTiga = d.takaranTiga === 'kg' ? String(Math.round((r.hitung.kgMinta - r.hitung.kg) * 100) / 100).replace('.', ',') : ''; x.yakinBuka = false; }); } },   // 39c: sesudah seadanya, pilihan tetap → ketukan berikutnya bertanya karung baru
    wdTandaiBatal: ({ wadah }) => { ubah(wadah, (d) => { d.tandai = null; }); set({ kabar: '' }); },
    wdKeStok: ({ wadah, merk }) => { if (bukaStok) return bukaStok('masuk', undefined, merk ? { merk } : undefined);
      set({ kabar: 'Catat barang masuknya di Stok › Barang masuk' + (merk ? ' untuk ' + merk : '') + ', lalu ulangi isi ulang wadah ' + wadah, kabarAwas: false }); },
    wdKeKarungWadah: ({ wadah }) => { set({ kabar: 'Karung wadah ' + wadah + ' dituang balik lewat Stok › Wadah literan › rincian wadah ' + wadah + ' › "Karung di belakang, ganti nama & karung sisihan" (tombol "tuang balik")', kabarAwas: false }); if (bukaStok) bukaStok(null, 'wadah'); },
    wdCatat: async ({ wadah, tandai }, el) => { const d = draf(wadah); const r = L.susunTakarWadah(wadah, d.baris, waktu(), keranjang(), tandai === '1' ? { tandai: true } : {});
      if (r.perluTandai) return tandaiDulu(wadah, r, 'catat');
      const nb = !r.tolak && r.hitung ? r.hitung.sumber.reduce((a, x) => a + (x.bukaKarung || 0), 0) : 0;   // putaran 39c: sama seperti tiga ketukan — karung baru dari tumpukan minta ketukan kedua
      if (nb && !d.yakinBuka) { ubah(wadah, (x) => { x.yakinBuka = true; }); return set({ kabar: 'Karung di belakang wadah ' + wadah + ' habis / kurang — ' + nb + ' karung baru akan dibuka dari tumpukan gudang. Ketuk CATAT sekali lagi kalau memang begitu.', kabarAwas: true }); }
      const berhasil = await tulis(r); if (!r.tolak && berhasil !== false) selesai(wadah, d, r, el); },
  };
  // kabar yang lahir dari ketukan panel dicatat bersama wadah & jalurnya → panelIsiUlang menggambarnya tepat di bawah tombol (kabar layar di atas tetap)
  // AKSI = ketukan yang berakhir dengan kabar (catat, isi, samakan, sampai, tombol mati): kabarnya SELALU ditambatkan (walau kalimatnya sama dengan tadi);
  // ketukan pilihan (merek, takaran, tuts, + / −, cara) tanpa kabar baru melepas tambatan — pita lama tidak tertinggal sesudah pilihan berubah
  const AKSI = { wdCatat: 1, wdIsiTiga: 1, wdSamakan: 1, wdSampai: 1, wdPutaran: 1, tombolMati: 1, wdKeStok: 1, wdKeKarungWadah: 1 };
  Object.keys(H).forEach((n) => { const f = H[n];
    H[n] = (arg, el, ev) => { const wadah = arg && typeof arg === 'object' && arg.wadah !== undefined ? arg.wadah : el && el.dataset ? el.dataset.wadah : undefined; const sebelum = st().kabar;
      const catat = () => { const k = st().kabar; if (!wadah) return; if (k && (AKSI[n] || k !== sebelum)) set({ kabarW: { wadah, teks: k } }); else if (st().kabarW && st().kabarW.wadah === wadah) set({ kabarW: null }); };
      const r = f(arg, el, ev); if (r && typeof r.then === 'function') return r.then((x) => { catat(); return x; }); catat(); return r; }; });
  // ---- 3c (owner 8 Des 2026): blok SISA BUKU — penangannya di LUAR tambatan di atas (elemennya bertanda data-w, bukan data-wadah). Kabarnya ditambatkan
  // sendiri: kabarSB (pita di pintu Jual / Stok) dan, bila dituang ke wadah, kabarW wadah itu (pita panel isi ulang).
  const sbSet = (ds, f) => { const d = sbDraf(st(), ds.merk, { wadah: ds.w || '', cara: ds.cara || '' }); f(d); set({ sisaB: d }); };
  const sbAksi = {
    sbPilih: ({ merk, w, cara }) => { const d0 = st().sisaB; const sama = !!d0 && d0.merk === merk && d0.wadah === w; set({ sisaB: sama ? null : { merk, wadah: w, cara: cara || '', kg: '', alasan: '', yakin: {} }, kabarSB: '' }); },
    sbWadah: ({ merk, w }) => { const d = sbDraf(st(), merk, {}); const sama = d.wadah === w; set({ sisaB: Object.assign(d, { wadah: sama ? '' : w, cara: '', yakin: {} }), kabarSB: '' }); },
    sbCara: ({ merk, w, cara }) => { const d = sbDraf(st(), merk, { wadah: w }); set({ sisaB: Object.assign(d, { wadah: w, cara: d.cara === cara ? '' : cara, yakin: {} }), kabarSB: '' }); },
    sbKg: (v, el) => sbSet((el && el.dataset) || {}, (d) => { d.kg = String(v || '').replace(/[^\d,.]/g, '').slice(0, 6); d.yakin = {}; }),
    sbAlasan: (v, el) => sbSet((el && el.dataset) || {}, (d) => { d.alasan = String(v || '').slice(0, 120); d.yakin = {}; }),
    sbSimpan: async ({ merk, w, cara }, el) => { const d = sbDraf(st(), merk, { wadah: w, cara });
      const r = SBK.sbkSusun(merk, w, cara, d.kg, d.alasan, waktu(), keranjang(), { staf: Number((keranjang() || {}).batasDok) > 0, yakin: d.yakin });
      const tambat = () => { const k = st().kabar; set(Object.assign({ kabarSB: k }, cara === 'tuang' && k ? { kabarW: { wadah: w, teks: k } } : {})); };
      // ketukan kedua (angka aneh / stok bertambah / baru saja dicocokkan — penjaga Cocokkan): tanda yakinnya disimpan di draf, ketukan berikutnya mengirim
      if (r.tolak) { set({ sisaB: r.perluYakin ? Object.assign(d, { yakin: Object.assign({}, d.yakin, { [r.perluYakin]: true }) }) : d, kabar: r.tolak, kabarAwas: true }); tambat(); return; }
      const jadi = await tulis(r); tambat(); if (jadi === false) return;
      const iw = st().isiW; if (iw && iw.wadah === w && iw.merkTiga === merk) set({ isiW: Object.assign(drafIsi(w), { buka: iw.buka }) });
      if (cara === 'tuang' && sesudahCatat) sesudahCatat(w, r, el); },
  };
  Object.assign(H, sbAksi);
  return H;
}
