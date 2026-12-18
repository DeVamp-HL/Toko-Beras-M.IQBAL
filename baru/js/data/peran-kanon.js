// PERAN BERNAMA JABATAN (owner 18 Des 2026, rules v32 — fase 1 dari 3). SATU penerjemah id peran lama → id jabatan: 'ben' (nama orang, UTANG 24 Sep) dibaca
// 'penjagaLaci' (nama tampil tetap "Penjaga laci"); 'karyawan' tidak diganti. Dipakai di SETIAP titik baca peran (akses.js mengekspornya ulang): akun
// (aksesAkun), aturanToko/peran, riwayat jagaLog & persetujuan, operator tablet, buku pegangan, cadangan lama. Riwayat & cadangan TIDAK ditulis ulang, jadi
// penerjemah ini TETAP ada sesudah rules v33 membuang 'ben'.
// Modul DAUN tanpa impor, isinya fungsi saja (terangkat): bundel uji jsc (alat-uji/bundel_baru.py) menyertakannya otomatis bila pemakainya ada.

/** Peta id peran lama → id jabatan. */
export function peranLama() { return { ben: 'penjagaLaci' }; }
/** Id peran yang dibaca: id lama diterjemahkan, selain itu apa adanya (bukan teks = apa adanya). */
export function peranKanon(p) { return typeof p === 'string' && Object.prototype.hasOwnProperty.call(peranLama(), p) ? peranLama()[p] : p; }
/** aturanToko/peran dengan id peran lama dibaca sebagai id jabatan (v32 fase 1): kunci hak.<peran> & hakTablet.<peran>, jatahBen → jatahPenjagaLaci, isi
 *  bawahModal, operator.<orang>.peran. Bila id lama & baru sama-sama ada, yang BARU menang. Salinan — dokumen asli (cache) tidak diubah. */
export function peranDokKanon(d) {
  if (!d || typeof d !== 'object') return d;
  const o = Object.assign({}, d); const ada = (x, k) => Object.prototype.hasOwnProperty.call(x, k);
  const peta = (x) => { if (!x || typeof x !== 'object' || Array.isArray(x)) return x; const y = {};
    Object.keys(x).forEach((k) => { const kk = peranKanon(k); if (kk !== k && ada(x, kk)) return; y[kk] = x[k]; }); return y; };
  if (ada(o, 'hak')) o.hak = peta(o.hak);
  if (ada(o, 'hakTablet')) o.hakTablet = peta(o.hakTablet);
  if (ada(o, 'jatahBen')) { if (!ada(o, 'jatahPenjagaLaci')) o.jatahPenjagaLaci = o.jatahBen; delete o.jatahBen; }
  if (Array.isArray(o.bawahModal)) o.bawahModal = o.bawahModal.map(peranKanon).filter((k, i, L) => L.indexOf(k) === i);
  if (o.operator && typeof o.operator === 'object') { const op = {}; Object.keys(o.operator).forEach((id) => { const v = o.operator[id];
    op[id] = v && typeof v === 'object' && ada(v, 'peran') ? Object.assign({}, v, { peran: peranKanon(v.peran) }) : v; }); o.operator = op; }
  return o;
}
/** Bagian aturanToko/peran yang masih memakai id peran lama (kosong = sudah rapi) — untuk tombol "Rapikan nama peran" (fase 2). */
export function peranDokLama(d) {
  const out = []; if (!d || typeof d !== 'object') return out; const lama = Object.keys(peranLama());
  ['hak', 'hakTablet'].forEach((k) => { if (d[k] && typeof d[k] === 'object') lama.forEach((p) => { if (Object.prototype.hasOwnProperty.call(d[k], p)) out.push(k + '.' + p); }); });
  if (Object.prototype.hasOwnProperty.call(d, 'jatahBen')) out.push('jatahBen');
  if (Array.isArray(d.bawahModal) && d.bawahModal.some((k) => lama.indexOf(k) >= 0)) out.push('bawahModal');
  Object.keys((d.operator && typeof d.operator === 'object') ? d.operator : {}).forEach((id) => { const v = d.operator[id]; if (v && lama.indexOf(v.peran) >= 0) out.push('operator.' + id + '.peran'); });
  return out;
}
