// PEKERJAAN LATAR SAAT JARI DIAM (mulus Android paket 4, kartu Kelancaran CPad 25 Des 2026).
// Penyebab terukur: tiap kabar data langsung menghitung pengingat lonceng (±50 ms Mac = ±0,5 dtk tablet), dan beberapa detik sesudahnya halaman cek bon
// (±40–140 ms Mac) serta kabar barang habis — tepat selagi kasir mengetuk. Hasilnya tidak ditunggu siapa pun. Di sini pekerjaan seperti itu:
//  · digabung: kabar yang datang beruntun = satu kali kerja, sesudah `jeda` ms tenang;
//  · menunggu jari diam `diam` ms & peramban luang (requestIdleCallback; Safari: jeda pendek);
//  · dipotong: `langkah()` memberi daftar fungsi, satu per giliran luang, jadi ketukan yang datang di tengah hanya menunggu satu langkah;
//  · tetap jalan paling lambat `paling` ms sejak pertama diminta, walau jari tidak pernah diam (kasir ramai);
//  · `renggang` (bawaan 0) = jarak paling sedikit antar-pekerjaan yang selesai, untuk hasil yang boleh telat; minta(true) = mendesak, jarak itu dilewati.
// Diminta lagi selagi berjalan = daftar langkah dimulai ulang (datanya sudah berubah). Galat satu langkah tidak menghentikan langkah berikutnya.
let _jari = 0;
if (typeof document !== 'undefined' && document.addEventListener) ['pointerdown', 'keydown'].forEach((n) => document.addEventListener(n, () => { _jari = Date.now(); }, { capture: true, passive: true }));
const giliranLuang = (f) => (typeof requestIdleCallback === 'function' ? requestIdleCallback(f, { timeout: 2000 }) : setTimeout(f, 60));

/** pekerjaanLuang(langkah, { jeda, diam, paling, renggang }) → minta(mendesak): jadwalkan (ulang) pekerjaan ini. langkah() → [fungsi, …] dievaluasi saat mulai. */
export function pekerjaanLuang(langkah, opsi) {
  const o = Object.assign({ jeda: 1500, diam: 1500, paling: 60000, renggang: 0 }, opsi || {}); let jam = null, token = 0, sejak = 0, selesai = 0, segera = false;
  const jalan = (t, daftar, i) => {
    if (t !== token) return;
    const sisaDiam = o.diam - (Date.now() - _jari);
    if (sisaDiam > 0 && Date.now() - sejak < o.paling) { jam = setTimeout(() => jalan(t, daftar, i), sisaDiam + 20); return; }
    giliranLuang(() => {
      if (t !== token) return;
      let D = daftar;
      try { if (!D) D = langkah() || []; if (i < D.length) D[i](); } catch (e) { console.error('pekerjaan latar', e); D = D || []; }
      if (t !== token) return;   // langkah barusan mengubah data & meminta lagi → rantai baru yang meneruskan
      if (i + 1 < D.length) jalan(t, D, i + 1); else { sejak = 0; selesai = Date.now(); segera = false; }
    });
  };
  return function minta(mendesak) {
    token += 1; const t = token; if (mendesak) segera = true;
    const tunggu = segera || !selesai ? 0 : Math.max(0, o.renggang - (Date.now() - selesai) - o.jeda);
    if (!sejak) sejak = Date.now() + tunggu; clearTimeout(jam); jam = setTimeout(() => jalan(t, null, 0), o.jeda + tunggu);
  };
}
