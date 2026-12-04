// SAKLAR ANIMASI PER PERANGKAT — owner 4 Des 2026: "Animasi tolong bisa dimatikan, buatkan tombol On/Off. Terutama di tablet."
// Satu sumber untuk semua gerak: animasi MATI di perangkat ini (localStorage, tidak ikut ke perangkat lain) ATAU setelan "kurangi gerakan" perangkatnya.
// Mati → <html class="tanpa-gerak">: css/tanpa-gerak.css (dibentuk alat-uji/buat_tanpa_gerak.py dari SEMUA blok @media (prefers-reduced-motion: reduce)
// ditambah penjepit umum) membuat tampilan sama dengan "kurangi gerakan"; gerak yang digerakkan JS bertanya ke kurangiGerak().
// Bawaan = NYALA (tampilan seperti sebelumnya). Tidak ada data toko yang disentuh.
export const TG_KUNCI = 'miqbal_tanpa_gerak';
const simpanan = () => { try { return typeof localStorage !== 'undefined' ? localStorage : null; } catch (e) { return null; } };
/** Animasi dimatikan di perangkat ini lewat saklar Menu. */
export function tgMati() { const ls = simpanan(); try { return !!ls && ls.getItem(TG_KUNCI) === '1'; } catch (e) { return false; } }
/** Gerak harus diam: saklar perangkat ini MATI atau perangkat meminta "kurangi gerakan". */
export function kurangiGerak() {
  if (tgMati()) return true;
  try { return typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
}
/** Pasang / lepas kelas tanpa-gerak di <html> sesuai saklar (dipanggil saat aplikasi mulai & sesudah saklar diubah). */
export function pasangTanpaGerak() {
  try { if (typeof document !== 'undefined' && document.documentElement) document.documentElement.classList.toggle('tanpa-gerak', tgMati()); } catch (e) { /* tanpa DOM */ }
}
/** Setel saklar perangkat ini: mati = true → animasi mati. */
export function setelTanpaGerak(mati) {
  const ls = simpanan(); try { if (ls) { if (mati) ls.setItem(TG_KUNCI, '1'); else ls.removeItem(TG_KUNCI); } } catch (e) { /* penyimpanan terkunci */ }
  pasangTanpaGerak(); return tgMati();
}
