// SALINAN ANTRE (putaran 23, owner poin 7b + jawaban 3, 24 Sep 2026). Firebase di peramban cuma memberi tahu penolakan server ke tab yang
// menulisnya SELAMA tab itu terbuka; tablet yang dimuat ulang saat offline kehilangan kabar itu — tulisan yang ditolak lenyap diam-diam.
// Maka tiap kiriman disalin di perangkat SEBELUM dikirim:
//   · tahan dimuat ulang (localStorage), berbatas ukuran — penuh = kiriman baru DITOLAK di perangkat, tidak ada salinan lama yang dibuang;
//   · dihapus HANYA setelah server mengonfirmasi (commit berhasil, atau dokumennya terbukti ada di server sesudah sinkron, atau — kiriman staf yang
//     ditolak — isinya terbukti SAMA PERSIS di server: kiriman ulang dari kiriman yang sudah masuk, ARS-3);
//   · ditolak server → ditandai 'ditolak' + alasannya, tampil di Sistem › Perangkat; owner memutuskan: tulis ulang atas namanya (pencatat asli ikut — susunTulisUlang), atau buang.
// Logika tanpa DOM; penyimpan disuntikkan ({ baca(k), tulis(k, v) }) supaya bisa diuji di jsc (alat-uji/uji_akses_baru.py).
export const KUNCI_ANTRE = 'miqbal_baru_antre_v1';
export const BATAS_ENTRI = 300;
export const BATAS_KB = 900;   // localStorage peramban ±5 MB dan dipakai bersama sistem lama (kuota-cadangan-lokal) — salinan antre dijaga jauh di bawahnya

/** DL-2: entri milik akun LAIN dari akun yang sedang masuk (akunUid keduanya ada & beda). */
export const entriAkunLain = (x, akunUid) => !!akunUid && !!(x && x.akunUid) && String(x.akunUid) !== String(akunUid);
/**
 * data-lapisan DL-2 dibetulkan (tinjauan): akunMati(uid) → true = akun itu sudah tidak bisa mengirim lagi (aksesAkun dinonaktifkan owner — firebase.js, hanya
 * sesi owner yang mendengar daftar akun). Antrean Firestore akun nonaktif ditolak rules begitu terkirim, dan akunnya sendiri tidak pernah menilai (tanpa
 * pendengar) — jadi "menunggu akun itu masuk lagi" = menunggu selamanya. Kiriman akun lain yang MENUNGGU = akun lain yang tidak mati; kiriman akun mati
 * dinilai seperti kiriman akun sendiri (yang tidak ada di server → daftar ditolak, owner memutuskan).
 */
export const entriMenunggu = (x, akunUid, akunMati) => entriAkunLain(x, akunUid) && !(akunMati && akunMati(String(x.akunUid)));
const namaAkunEntri = (x) => String((x && (x.akunTablet || x.akunNama)) || '?');
/** DL-2: kiriman 'antre' akun lain di perangkat ini → kalimat per akun ("2 kiriman menunggu akun Tablet Contoh masuk lagi di perangkat ini"). Akun tablet
 *  (orang jaga ber-PIN) disebut nama AKUN tabletnya (akunTablet) — yang harus masuk lagi akunnya, bukan orangnya. Akun yang sudah dinonaktifkan (akunMati,
 *  DL-2 dibetulkan) tidak disuruh masuk lagi: kirimannya dinilai begitu tersambung. */
export function kalimatAkunLain(belum, akunUid, akunMati) {
  const per = {}; const urut = [];
  (belum || []).forEach((x) => { if (!entriAkunLain(x, akunUid)) return; const k = String(x.akunUid); if (!per[k]) { per[k] = { tablet: '', nama: '', n: 0, mati: !!(akunMati && akunMati(k)) }; urut.push(k); }
    per[k].n += 1; if (x.akunTablet) per[k].tablet = String(x.akunTablet); else if (x.akunNama) per[k].nama = String(x.akunNama); });
  return urut.map((k) => { const p = per[k], nama = p.tablet || p.nama || 'lain';
    return p.mati ? p.n + ' kiriman akun ' + nama + ' yang sudah dinonaktifkan owner — dinilai begitu tersambung, yang tidak sampai pindah ke daftar ditolak' : p.n + ' kiriman menunggu akun ' + nama + ' masuk lagi di perangkat ini'; });
}
/**
 * data-lapisan DL-7 (perburuan bug 4 Des): kalimat tombol "Periksa: sudah sampai semua?" (Menu › Toko ini › Perangkat & antrean › Antrean kirim).
 * waitForPendingWrites Firestore SELESAI juga untuk tulisan yang DITOLAK server, dan hanya GAGAL bila akun berganti sebelum antreannya habis — jadi
 * 'sampai' belum berarti semua diterima. hasil = 'sampai' | 'menunggu' | 'gagal' | 'belum'; nDitolak = kiriman perangkat ini yang ditolak server
 * (salinan antre), dihitung sesudah server menjawab.
 * DL-7 dibetulkan (tinjauan): waitForPendingWrites hanya menunggu antrean AKUN YANG MASUK — kiriman akun lain yang tertahan di perangkat ini (DL-2) tidak ikut
 * ditunggu. akunLain = kalimatAkunLain(…) ("2 kiriman menunggu akun Tablet Contoh masuk lagi di perangkat ini"); ada isinya → yang sampai disebut "catatan
 * akun ini", bukan "catatan perangkat ini", dan kalimat akun lain ikut disebut.
 */
export function kalimatSambungan(hasil, nDitolak, akunLain) {
  const n = Math.max(0, Math.floor(Number(nDitolak) || 0));
  const tolak = n + ' kiriman DITOLAK, lihat kartu di bawah';
  const lain = (akunLain || []).map(String).filter(Boolean); const ekor = lain.length ? ' · ' + lain.join(' · ') : '';
  if (hasil === 'sampai' && lain.length) return (n ? 'Server sudah menjawab semua kiriman akun ini — ' + tolak : 'Semua catatan akun ini sudah sampai server') + ekor;
  if (hasil === 'sampai') return n ? 'Server sudah menjawab semua kiriman — ' + tolak : 'Semua catatan perangkat ini sudah sampai server';
  if (hasil === 'menunggu') return 'Masih menunggu server — catatan aman di perangkat, dikirim sendiri begitu tersambung' + (n ? ' · ' + tolak : '') + ekor;
  if (hasil === 'gagal') return 'Akun berganti sebelum selesai — periksa lagi sesudah masuk';
  return 'Belum masuk / belum tersambung ke Firestore';
}
/**
 * DL-7 dibetulkan (tinjauan): hitungan salinan antre untuk pil kepala, pertanyaan Keluar & lembar akun (app.js, status.lokal). belum = kiriman 'antre' AKUN YANG
 * MASUK (dan entri lama tanpa akunUid); akunLain = kiriman 'antre' akun lain yang tertahan di perangkat ini (DL-2); ditolak = semua yang ditolak (keputusan
 * owner, akun mana pun). Dulu belum = semua entri 'antre': owner yang masuk di tablet ditanya "Ada 2 catatan belum terkirim dari akun ini … terkirim saat akun
 * ini masuk lagi" padahal itu kiriman akun tablet.
 */
export function hitungLokal(semua, akunUid) {
  const a = Array.isArray(semua) ? semua : []; const antre = a.filter((x) => x && x.keadaan === 'antre'); const lain = antre.filter((x) => entriAkunLain(x, akunUid)).length;
  return { belum: antre.length - lain, akunLain: lain, ditolak: a.filter((x) => x && x.keadaan === 'ditolak').length };
}
export function buatAntre(penyimpan, sesi) {
  const baca = () => { try { const v = penyimpan.baca(KUNCI_ANTRE); const a = v ? JSON.parse(v) : []; return Array.isArray(a) ? a : []; } catch (e) { return []; } };
  const simpan = (a) => { const teks = JSON.stringify(a); if (teks.length / 1024 > BATAS_KB) return false; try { penyimpan.tulis(KUNCI_ANTRE, teks); return true; } catch (e) { return false; } };
  const ubah = (id, f) => { const a = baca(); const i = a.findIndex((x) => x.id === id); if (i < 0) return false; f(a, i); return simpan(a); };
  const api = {
    semua: baca,
    belumTerkirim: () => baca().filter((x) => x.keadaan === 'antre'),
    ditolak: () => baca().filter((x) => x.keadaan === 'ditolak'),
    /** entri = { id, pada, akunUid, akunNama, peran, dokumen: [{ koleksi, data }], hapus: [{ koleksi, id }] }. Kembali { ok } atau { tolak } (penuh / tidak bisa disimpan). */
    tambah(entri) {
      const a = baca();
      if (a.length >= BATAS_ENTRI) return { tolak: 'Salinan antre di perangkat ini penuh (' + a.length + ' kiriman belum terkirim / ditolak). Sambungkan internet atau selesaikan yang ditolak di Menu › Toko ini › Perangkat & antrean › Antrean kirim dulu.' };
      a.push(Object.assign({}, entri, { keadaan: 'antre', sesi: sesi || '' }));
      return simpan(a) ? { ok: true } : { tolak: 'Salinan antre di perangkat ini sudah terlalu besar (' + BATAS_KB + ' KB). Sambungkan internet dulu supaya yang lama terkirim.' };
    },
    konfirmasi: (id) => { const a = baca().filter((x) => x.id !== id); return simpan(a); },
    tandaiDitolak: (id, alasan, padaIso) => ubah(id, (a, i) => { a[i] = Object.assign({}, a[i], { keadaan: 'ditolak', alasan: String(alasan || 'ditolak server'), padaTolak: padaIso || '' }); }),
    /** Hanya yang DITOLAK yang boleh dibuang (keputusan owner); yang masih antre tidak pernah dibuang dari sini. */
    buang(id) { const a = baca(); const x = a.find((y) => y.id === id); if (!x || x.keadaan !== 'ditolak') return false; return simpan(a.filter((y) => y.id !== id)); },
    /**
     * Sesudah tersambung & semua tulisan tertunda diselesaikan server: entri 'antre' dari SESI LAIN (tab yang menulisnya sudah mati, jadi tidak ada
     * yang menunggu jawabannya) dicocokkan ke dokumen di server. cekServer(koleksi, id, data, lain) → true (ada & sama/lebih baru), false (tidak ada / kalah),
     * null (belum bisa dipastikan), undefined (dokumen TURUNAN — tidak ikut menilai; satu kiriman = satu writeBatch, jadi dokumen catatan di kiriman yang
     * sama sudah membuktikan nasibnya, audit 39b no. 18). Semua true → dikonfirmasi; ada yang false → ditolak; ada null → dibiarkan.
     * data-lapisan DL-2 (perburuan bug 4 Des): antrean tulisan Firestore PER AKUN — kiriman akun lain (akunUid beda dengan akunUid yang sedang masuk) ditahan
     * SDK sampai akun itu masuk lagi di perangkat ini, jadi belum ada di server bukan berarti ditolak. Kiriman itu tidak pernah dicap ditolak: dikonfirmasi
     * hanya bila ada dokumen yang dinilai dan SEMUANYA sudah di server (lain = true ke cekServer), selebihnya tetap 'antre'. Entri lama tanpa akunUid /
     * akunUid kosong = dinilai seperti dulu.
     * DL-2 dibetulkan: akunMati(uid) (opsional) — kiriman akun yang sudah dinonaktifkan dinilai seperti kiriman akun sendiri; yang tidak ada di server ditolak
     * dengan alasan yang menyebut akunnya.
     */
    cocokkanSesudahSinkron(cekServer, padaIso, akunUid, akunMati) {
      const hasil = { dikonfirmasi: 0, ditolak: 0, ditunda: 0, akunLain: 0 };
      baca().filter((x) => x.keadaan === 'antre' && x.sesi !== (sesi || '')).forEach((x) => {
        const lain = entriMenunggu(x, akunUid, akunMati);
        const cek = (x.dokumen || []).map((d) => cekServer(d.koleksi, String(d.data && d.data.id), d.data, lain)).filter((c) => c !== undefined);
        if (lain) { if (cek.length && cek.every((c) => c === true)) { api.konfirmasi(x.id); hasil.dikonfirmasi += 1; } else hasil.akunLain += 1; return; }
        if (cek.some((c) => c === null)) { hasil.ditunda += 1; return; }
        if (cek.every((c) => c === true)) { api.konfirmasi(x.id); hasil.dikonfirmasi += 1; return; }
        const alasan = entriAkunLain(x, akunUid) ? 'akun pengirimnya (' + namaAkunEntri(x) + ') sudah dinonaktifkan owner — server tidak menerima kirimannya' : 'ditolak server saat sinkron (server tidak mengirim alasannya; perangkat sempat dimuat ulang)';
        api.tandaiDitolak(x.id, alasan, padaIso); hasil.ditolak += 1;
      });
      return hasil;
    },
  };
  return api;
}
/**
 * Audit 39b no. 45 (owner 30 Sep): kiriman ditolak yang ditulis ulang owner MEMBAWA pencatat aslinya. Kolom pencipta (oleh, olehUid, perangkat, lokasi) dibiarkan —
 * riwayat, struk, daftar Jual tetap menyebut yang mencatat; atribusi ubah (diubah*) dibuang supaya penulis pusat menulis OWNER sebagai penulis ulang.
 * pencatatAsli = akun kiriman itu (nama, uid, peran, perangkat, jam kirim), hanya di dokumen beratribusi (katalog kasir tetap apa adanya); yang sudah punya
 * pencatatAsli (ditulis ulang kedua kalinya) tidak ditimpa. Rules v6 tidak membatasi kolom tulisan owner (owner()). Kembali { dokumen, asli, hapus }.
 * data-lapisan DL-3 (perburuan bug 4 Des): daftar HAPUS kiriman itu ikut ditulis ulang — membatalkan nota bon yang sudah dibayar sebagian = tanda batal + cabut
 * pelunasan, kantong & retur tukarnya dalam SATU kiriman; menulis ulang tandanya saja membuat pembatalan setengah jalan. Salinan lama tanpa kolom hapus = [].
 */
export function susunTulisUlang(entri) {
  const x = entri || {}; const dok = x.dokumen || [];
  const perangkat = dok.map((d) => d.data && (d.data.diubahPerangkat || d.data.perangkat)).find(Boolean) || '';
  const asli = { nama: String(x.akunNama || ''), uid: String(x.akunUid || ''), peran: String(x.peran || ''), perangkat: String(perangkat), pada: String(x.pada || '') };
  const dokumen = dok.map((d) => {
    const data = Object.assign({}, d.data);
    if ((data.oleh !== undefined || data.diubahOleh !== undefined) && !data.pencatatAsli) data.pencatatAsli = Object.assign({}, asli);
    ['diubahOleh', 'diubahOlehUid', 'diubahPerangkat', 'diubahPada'].forEach((k) => delete data[k]);
    return { koleksi: d.koleksi, data };
  });
  const hapus = (Array.isArray(x.hapus) ? x.hapus : []).filter((h) => h && h.koleksi && h.id !== undefined && h.id !== null && String(h.id) !== '').map((h) => ({ koleksi: String(h.koleksi), id: String(h.id) }));
  return { dokumen, asli, hapus };
}
/** Baris jejak owner untuk dokumen yang ditulis ulang (no. 45): nama pencatat asli di teksnya (Sistem › Jejak), identitasnya di kolom pencatatAsli. */
export function jejakTulisUlang(log, asli) {
  const a = asli || {};
  return Object.assign({}, log, { ringkas: (log.ringkas ? log.ringkas + ' · ' : '') + 'ditulis ulang owner, pencatat asli ' + (a.nama || '?') + (a.peran ? ' (' + a.peran + ')' : ''), pencatatAsli: a });
}
/**
 * ARS-3 (perburuan bug 4 Des 2026): kiriman akun staf yang dijawab 'permission-denied' bisa SUDAH MASUK. Batch-nya sampai di server, jawabannya hilang
 * (internet putus-sambung), lalu Firebase mengirim ulang batch yang sama. Kini dokumennya sudah ada, server menilainya UBAH, dan staf tidak boleh
 * mengubah, jadi seluruh kiriman ulang ditolak. Sebelum dicap ditolak, firebase.js membaca dokumen kiriman itu langsung dari server.
 * 'masuk' HANYA bila setiap dokumen catatan ADA dan isinya SAMA dengan yang dikirim (urutan kolom bebas; capServer = jam server tidak ikut).
 * Tidak ada, beda (mis. owner sudah mengubahnya lagi; diubahPada lebih baru TIDAK cukup), atau tak terbaca → 'ditolak' seperti dulu.
 * dinilai = [{ koleksi, data }] (dokumen turunan sudah disaring); server = larik sejajar: objek (ada), null (tidak ada), undefined (tak terbaca).
 * cocokkanSesudahSinkron tidak memakai ini (perilakunya dijaga uji lama).
 */
const KOLOM_JAM_SERVER = 'capServer';
function samaNilai(a, b) {
  if (a === b) return true;
  if (typeof a === 'number' && typeof b === 'number') return a !== a && b !== b;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
  if (Array.isArray(a)) return a.length === b.length && a.every((x, i) => samaNilai(x, b[i]));
  const ka = Object.keys(a).filter((k) => a[k] !== undefined), kb = Object.keys(b).filter((k) => b[k] !== undefined);
  return ka.length === kb.length && ka.every((k) => Object.prototype.hasOwnProperty.call(b, k) && samaNilai(a[k], b[k]));
}
export function samaIsiServer(dikirim, diServer) {
  if (!dikirim || !diServer || typeof dikirim !== 'object' || typeof diServer !== 'object') return false;
  const kupas = (o) => { const x = Object.assign({}, o); delete x[KOLOM_JAM_SERVER]; return x; };
  return samaNilai(kupas(dikirim), kupas(diServer));
}
export function nasibKiriman(dinilai, server) {
  const D = dinilai || [], S = server || [];
  if (!D.length) return 'ditolak';
  return D.every((d, i) => S[i] !== null && S[i] !== undefined && samaIsiServer(d.data, S[i])) ? 'masuk' : 'ditolak';
}
/** Satu kiriman: saring dokumen turunan, baca sisanya lewat bacaServer(koleksi, id) → Promise objek | null; galat = tak terbaca.
 *  Lebih dari `batas` dokumen (staf paling banyak 17 per kiriman) atau tanpa dokumen catatan → 'ditolak' tanpa membaca. */
export async function nilaiKirimanDitolak(dokumen, bacaServer, turunan, batas) {
  const D = (dokumen || []).filter((d) => !(turunan && turunan(d.koleksi)));
  if (!D.length || D.length > (batas || 0)) return 'ditolak';
  const server = await Promise.all(D.map((d) => Promise.resolve().then(() => bacaServer(d.koleksi, String(d.data && d.data.id))).catch(() => undefined)));
  return nasibKiriman(D, server);
}
/**
 * data-lapisan DL-1 (perburuan bug 4 Des): turunan bawaan pencocok sesudah sinkron. mentah(koleksi) = katalog kasir (kkMentah); didengar = nama koleksi yang
 * didengar akun yang sedang masuk. Kiriman AKUN SENDIRI: koleksi yang tidak didengar akun ini tidak pernah ada di cache-nya (absen jaga staf — jagaLog dibaca
 * owner saja) → tidak ikut menilai, sama dengan katalog kasir (satu kiriman = satu writeBatch). Kiriman AKUN LAIN (DL-2) tetap dinilai ketat: antrean
 * Firestore akun itu belum tentu terkirim, jadi koleksi yang tak terlihat tidak boleh dianggap sampai.
 */
// DL-4: ringkasan cek bon (bonPublik) & tautan beku Dasbor (dasborPublik) ditulis APA ADANYA tanpa diubahPada (dibaca tanpa login) — cekDariCache selalu
// menjawab "belum pasti", sehingga salinannya menempel sebagai "belum terkirim" selamanya. Turunan juga (kiriman akun sendiri): bonPublik ditulis ulang
// sendiri tiap bon berubah, tautan Dasbor yang ditolak lenyap dari cache dan tampak di layar owner.
export const TURUNAN_PUBLIK = ['bonPublik', 'dasborPublik'];
export function turunanSinkron(mentah, didengar) {
  const D = {}; (didengar || []).forEach((n) => { D[n] = true; });
  return (koleksi, lain) => !!(mentah && mentah(koleksi)) || (!lain && (TURUNAN_PUBLIK.indexOf(koleksi) >= 0 || !D[koleksi]));
}
/** Cek bawaan untuk cocokkanSesudahSinkron: dokumen di cache (yang SUDAH bebas tulisan tertunda) ada, dan diubahPada-nya sama atau lebih baru.
 *  turunan(koleksi, lain) → true = dokumen turunan yang tidak dipegang cache & tanpa diubahPada (katalog kasir ringkasanKasir/aktif) → undefined (tidak menilai);
 *  lain = kiriman itu milik akun lain (DL-2). */
export function cekDariCache(ambilDok, turunan) {
  return (koleksi, id, data, lain) => { if (turunan && turunan(koleksi, lain)) return undefined; const d = ambilDok(koleksi, id); if (!d) return false; const a = String(d.diubahPada || ''), b = String((data && data.diubahPada) || ''); return a && b ? a >= b : null; };
}
