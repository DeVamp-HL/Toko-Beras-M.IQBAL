// AKSES PER ORANG (putaran 23, "jalan A"): siapa yang masuk, perannya apa, boleh membaca & mencatat apa.
// Logika TANPA DOM & tanpa Firebase — dijaga alat-uji/uji_akses_baru.py. Dasar tiap daftar: docs/peta-hak-akses.md (§ disebut di tiap baris).
// SERVER (firestore.rules v3) yang menegakkan. Berkas ini membuat layar & penulis pusat berkata SAMA dengan rules, supaya kiriman yang
// pasti ditolak server tidak pernah dikirim (dan yang tetap ditolak server tertangkap di antre-lokal.js, tidak hilang diam).
// Keputusan owner 24 Sep: akun tanpa aksesAkun aktif = nol akses (kecuali minta didaftarkan); owner dikenali lewat EMAIL, aksesAkun tak pernah
// memberi peran owner; jalur kasir@ tetap milik kasir@ saja; satu baris jejak per kiriman bukan-owner memuat daftar dokumennya.
import { KOLEKSI } from './koleksi.js';
// v32 (owner 18 Des 2026): SATU penerjemah id peran — modul daun data/peran-kanon.js, diekspor ulang dari sini
import { peranKanon, peranDokKanon, peranDokLama } from './peran-kanon.js';
export { peranKanon, peranDokKanon, peranDokLama };
import { kpNilaiKiriman, kpNamaBulan } from './kunci-periode.js';
// paket 8 Des: bonus bebas — satu rumus dengan layar Jual (nego-logika)
import { bonusBaris, kantongLewatOtomatis } from '../inti/format.js';
// owner 10 Des 2026: karung bekas gratis dari tablet — satu rumus dengan layar Jual (jual-logika)
import { lembarKarungGratis, gratisTakSah } from '../inti/format.js';

export const EMAIL_OWNER = 'owner@tokoberasmiqbal.web.app';
export const EMAIL_KASIR = 'kasir@tokoberasmiqbal.web.app';
// Id peran = SS_PERAN tanpa owner. UTANG (dicatat owner 24 Sep): 'ben' memakai nama orang; peran harus bernama jabatan. Data SS2 bergantung padanya.
// Peran bernama jabatan (owner 18 Des 2026, fase 1 dari 3): id Penjaga laci = 'penjagaLaci' (nama tampil tetap "Penjaga laci"; 'karyawan' tidak diganti).
// Data lama ('ben' di aksesAkun, aturanToko/peran, jagaLog, persetujuan, cadangan) dibaca lewat peranKanon (data/peran-kanon.js) — SATU penerjemah, dipakai di setiap titik baca
// peran. Rules v32 menerima keduanya dengan hak sama persis (peranTermasuk); fase 2 = tombol "Rapikan nama peran" (sistem-logika ssRapikanPeran);
// fase 3 = rules v33 membuang 'ben' (penerjemah ini TETAP: riwayat & cadangan lama). Daftar peran di sini = daftar di rules dengan 'ben' dibaca 'penjagaLaci'.
export const PERAN_BUKAN_OWNER = ['penjagaLaci', 'karyawan'];
export const NAMA_PERAN = { owner: 'Owner', penjagaLaci: 'Penjaga laci', karyawan: 'Karyawan' };
export const BATAS_ACCESS_CALL = 20;   // per batch/transaksi (dokumentasi Firebase); cache dianggap TIDAK ada (keputusan owner poin 4)
// Putaran 23c (owner 24 Sep): kiriman bukan-owner dijaga SISA 2 di bawah batas Firebase. Terburuk per jenis kiriman dihitung dari fungsi
// aslinya oleh alat-uji/peta_akses.py --kiriman (CI, gagal bila > 18). Batas baris/hasil di bawah membuat terburuknya 17.
export const CADANGAN_ACCESS_CALL = 2;
export const BATAS_KIRIM_STAF = BATAS_ACCESS_CALL - CADANGAN_ACCESS_CALL;   // 18 = paling banyak 17 dokumen + 1 baris jejak
export const BATAS_BARIS_NOTA_STAF = 7;     // nota: 7 baris (nota nyata terpanjang di cadangan toko: 7 baris) — DOKUMENNYA dijaga batasDokumenKirim (39b no. 21: literan wadah campuran = satu baris per merek asal)
export const BATAS_HASIL_ADUKAN_STAF = 8;   // adukan: 8 hasil × (produksi + kantong) + jejak = 17

// §3 — yang DIBACA bukan-owner. Koleksi utuh + setelan PER DOKUMEN (aturanToko & pengaturan bercampur tarif upah, NPWP, titik kas, PIN).
// rules v7 (owner 7 Okt, JS2-C): persetujuan — yang minta nego membaca keputusan owner (pendengar koleksi utuh; rules bukan saringan)
export const BACA_STAF = ['penjualan', 'piutangMutasi', 'pelangganCatatan', 'pelangganTitip', 'pesanan', 'tagihPelanggan', 'strukKeluar', 'tandaKenal',
  'batchMasuk', 'produksiKemasan', 'penyesuaianStok', 'penyesuaianKemasan', 'retur', 'karantina', 'stokBahanKemasan', 'stokBahanLiteran', 'wadahLiteran', 'pindahTempat',
  'katalogHargaKarung', 'katalogHargaKemasan', 'katalogHargaLiteran', 'hargaWadah', 'persetujuan', 'suratJalan', 'orderRutin', 'cekGudang', 'ambilBarang', 'bonPublik'];   // v23: titipan & ambil barang · v31 (owner 16 Des 2026, bayar bon yang rapi): + bonPublik — tablet tahu kode halaman cek bon tiap pelanggan (QR struk bon & bukti bayar)   // v19 (paket KPI laba): cek mingguan gudang   // rules v10 (B3): surat jalan & antar · v11 (B4): jadwal order rutin
// rules v29 (B16, owner 4 Des 2026): koleksi `penawaran` (penawaran harga) OWNER SAJA — sengaja TIDAK di BACA_STAF / BUAT_STAF / UBAH_STAF: tablet tidak
// mendengarkannya dan kiriman bukan-owner ke sana ditolak di sini sebelum dikirim (server v29: allow read, write: if owner()). Daftar ini dicocokkan
// alat-uji/periksa_rules.py dengan rules v29 (koleksi lama yang owner saja cukup tidak disebut di daftar staf mana pun).
export const KOLEKSI_OWNER_SAJA = ['penawaran'];
export const DOK_STAF = { aturanToko: ['struk', 'pelanggan', 'pelangganKembar', 'catatStok', 'kantong', 'tempat', 'peran', 'perangkat', 'hargaTingkat', 'produkArsip', 'bukuPegangan'], pengaturan: ['tempatSimpan', 'jenisBeras'] };
// rules v29 (owner 8 Des 2026): + pengaturan/jenisBeras — tab Kemasan/Karung/Repack di Jual tablet mengelompokkan rak per jenis beras; tanpa dokumen ini
// semua nama jatuh ke "Belum diisi jenisnya". Sebelum rules v29 terbit server MENOLAK pendengarnya (firebase.js tolak → status.ditolak 'pengaturan/jenisBeras') —
// rak Jual menyebut sebabnya dengan jujur (jenis-beras-logika jbKabarTerbaca), sisanya jalan.
// rules v8 (B1, owner 16 Nov 2026): + hargaTingkat (harga pelanggan usaha dipakai kasir) + produkArsip (barang yang diarsipkan tidak tampil sebagai chip habis di tablet)
// rules v14 (owner 21 Nov 2026): RINGKAS HARI INI di tablet — akun Penjaga laci yang DITANDAI owner (aksesAkun.bacaUang) membaca data uang untuk laci
// seharusnya & uang keluar. TIDAK masuk pendengarPeran: firebase.js memasangnya HANYA selama orang yang jaga = orang pilihan owner (aturanToko/peran.ringkasOrang)
// dan mencabutnya (memori dikosongkan) begitu orang lain jaga / tirai menutup. Jadi angkaBoleh & layar staf lain tetap memperlakukan uang di luar haknya.
export const BACA_UANG = ['pengeluaranHarian', 'kasbonMutasi', 'biayaBulanan', 'setoranKas', 'amplopLaba', 'modalOwner', 'utangOwnerMutasi', 'utangPemasokMutasi', 'pindahUang', 'tutupHari'];
export const DOK_UANG = { pengaturan: ['titikKas'] };
// rules v16 (owner 22 Nov 2026): TUTUP HARI dari tablet — Penjaga laci (ben) membaca aturanToko/tutupHari (uang kembalian yang ditinggal di laci = angka owner)
// untuk "pindahkan Rp… ke brankas". Ikut pendengarPeran akun ben saja (karyawan tidak).
export const DOK_BEN = { aturanToko: ['tutupHari'] };
// rules v22 (owner 26 Nov 2026: "Owner + Penjaga laci dari tablet"): kalender kepatuhan dibaca PENJAGA LACI saja (karyawan tidak) — dokumen aturanToko/kepatuhan
// (baris baca aturanToko: id in ['tutupHari', 'kepatuhan'] && staf(['ben'])) dan koleksi kepatuhanCek (read owner || staf(['ben']))
export const DOK_BEN_PATUH = { aturanToko: ['kepatuhan'] };
export const BACA_BEN = ['kepatuhanCek'];
// rules v24 (paket tanggal janji, owner 27 Nov 2026: "Owner + Penjaga laci dari tablet"): pesanan ke pemasok dibaca PENJAGA LACI saja (karyawan tidak) — Barang masuk tablet
// menampilkan pesanan yang menunggu datang & janji datangnya. Buat & hapus tetap owner; Penjaga laci hanya mengisi / menggeser janji (UBAH_STAF pesananPemasok).
export const BACA_BEN_JANJI = ['pesananPemasok'];
// rules v25 (paket P6, owner 27 Nov 2026: "Owner + Ben + karyawan"): daftar centang RUTIN dibaca Penjaga laci & karyawan — dokumen aturanToko/rutin (baris baca
// aturanToko: + 'rutin' di daftar staf(['ben', 'karyawan'])) dan koleksi rutinCek (read owner || staf(['ben', 'karyawan']))
export const DOK_STAF_RUTIN = { aturanToko: ['rutin'] };
export const BACA_RUTIN = ['rutinCek'];
// rules v28 (K34, owner 2 Des 2026: pengingat diselesaikan / ditunda OWNER saja): keadaan PENGINGAT (selesai / ditunda / WA hari ini) dibaca PENJAGA LACI saja
// (karyawan tidak; baris baca pengingat: owner() || (staf(['ben']) && resource.data.tablet == true)) — pengingat yang sudah dibereskan owner ikut hilang di lonceng
// & lembar Pengingat tablet. Tulis tetap owner: tablet tidak pernah menyusun dokumen pengingat (menu.js menolak sebelum menyusun).
// v28 DIPERKETAT (owner 3 Des 2026, "tutup lebih rapat"): server hanya memberi Penjaga laci dokumen bertanda tablet: true (sistem-logika SS_PENGINGAT_TABLET);
// pendengarnya WAJIB menyaring kolom itu — tanpa saringan, server menolak seluruh pendengar (rules bukan penyaring).
export const BACA_BEN_PENGINGAT = ['pengingat'];
export const PENGINGAT_SARING = { kolom: 'tablet', nilai: true };
/** Akun ini DITANDAI owner boleh membaca data uang (rules v14 bacaUangDari): Penjaga laci aktif + bacaUang. Owner tidak perlu (membaca semuanya). */
export const bacaUangAkun = (akun) => !!akun && akun.jenis === 'aktif' && peranKanon(akun.peran) === 'penjagaLaci' && akun.bacaUang === true;
/** Pendengar data uang akun bertanda (bentuk = pendengarPeran): kosong bila akun tidak bertanda. */
export function pendengarUang(akun) {
  if (!bacaUangAkun(akun)) return [];
  return BACA_UANG.map((n) => ({ nama: n })).concat(Object.keys(DOK_UANG).map((n) => ({ nama: n, dok: DOK_UANG[n].slice() })));
}
// §4 — CREATE bukan-owner: koleksi → peran yang boleh. Menambah peran nanti = menambah satu nama di sini DAN di daftar yang sama di firestore.rules.
export const BUAT_STAF = { bonPublik: ['penjagaLaci', 'karyawan'],   /* rules v31 (owner 16 Des 2026): ringkasan cek bon dibuat / diperbarui tablet yang mencatat pembayaran (stafCekBon) */ penjualan: ['penjagaLaci', 'karyawan'], piutangMutasi: ['penjagaLaci', 'karyawan'], stokBahanLiteran: ['penjagaLaci', 'karyawan'], stokBahanKemasan: ['penjagaLaci', 'karyawan'],
  produksiKemasan: ['penjagaLaci', 'karyawan'], pelangganCatatan: ['penjagaLaci', 'karyawan'], retur: ['penjagaLaci'], karantina: ['penjagaLaci'], strukKeluar: ['penjagaLaci', 'karyawan'], tandaKenal: ['penjagaLaci', 'karyawan'], logAktivitas: ['penjagaLaci', 'karyawan'], perangkatStatus: ['penjagaLaci', 'karyawan'], cekGudang: ['penjagaLaci'],   /* rules v19 (paket KPI laba, owner 24 Nov 2026): cek gudang = ben */ kepatuhanCek: ['penjagaLaci'],   /* rules v22 (owner 26 Nov 2026): tanda kalender kepatuhan = ben */
  fotoTanda: ['penjagaLaci'],   /* rules v26 (paket P8, owner 27 Nov 2026): tanda foto nota kedatangan = ben */ rutinCek: ['penjagaLaci', 'karyawan'],   /* rules v25 (paket P6, owner 27 Nov 2026): centang rutin = ben & karyawan */ wadahLiteran: ['penjagaLaci', 'karyawan'], batchMasuk: ['penjagaLaci', 'karyawan'], persetujuan: ['penjagaLaci', 'karyawan'], suratJalan: ['penjagaLaci'], pesanan: ['penjagaLaci'], orderRutin: ['penjagaLaci'], ambilBarang: ['penjagaLaci', 'karyawan'], jagaLog: ['penjagaLaci', 'karyawan'], fotoBukti: ['penjagaLaci', 'karyawan'] };   // rules v27 (owner 28 Nov 2026): absen jaga & foto bukti yang diminta owner   // rules v23: karcis ambil nanti (bonPublik owner saja)   // rules v11 (B4): pesanan & jadwal rutin = ben   // rules v5 (putaran 39): wadahLiteran hanya tipe takar/karung/karungIsi/cek; batchMasuk hanya batch LAHIR BUKU 0 kg (periksaKiriman)
// rules v7 (owner 7 Okt, JS2-C): persetujuan hanya PERMINTAAN NEGO "menunggu" atas nama sendiri, tanpa kolom keputusan (stafMintaNego; periksaKiriman di bawah)
export const TIPE_WADAH_STAF = ['takar', 'karung', 'karungIsi', 'cek'];   // = stafBuatWadah di rules v5
export const KREDIT_STAF = ['penjagaLaci'];   // penjualan caraBayar Kredit (jualBon): ben `sendiri`, karyawan `owner`
// §5 — dua pengecualian UPDATE. Kolom atribusi ubah ikut (penulis pusat menulisnya); kolom pencipta (oleh, perangkat, lokasi) TIDAK pernah ditambah bukan-owner.
export const KOLOM_ATRIBUSI_UBAH = ['diubahOleh', 'diubahOlehUid', 'diubahPerangkat', 'diubahPada'];
// rules v10 (B3, owner 18 Nov 2026): surat jalan — pengantar menandai diterima / gagal antar (kolom = AJ_KOLOM_TANDAI antar-logika.js = stafTandaiSJ rules v10)
export const KOLOM_TANDAI_SJ = ['status', 'riwayatStatus', 'penerima', 'diterimaPada', 'diterimaTanggal', 'diterimaJam', 'catatanTerima', 'buktiTtd', 'buktiFoto',
  'uangDiterima', 'caraUang', 'pelunasanId', 'alasanGagal', 'ditandaiOleh'];
// rules v10 (B3): surat jalan BARU buatan bukan-owner hanya berstatus 'berangkat', tanpa kolom keputusan (stafBuatSJ)
export const KOLOM_BUKAN_SJ_BARU = ['penerima', 'diterimaPada', 'diterimaTanggal', 'diterimaJam', 'buktiTtd', 'buktiFoto', 'uangDiterima', 'pelunasanId', 'alasanGagal', 'batalPada', 'alasanBatal'];
// rules v11 (B4, owner 18 Nov 2026): Ben mengubah pesanan yang belum jadi nota (isi, PO, tanggal kirim, antar, batal) — kolom = PO_KOLOM_ATUR pesanan-logika.js
// = stafAturPesanan rules v11; jadi nota (ben & karyawan, menumpang notanya) tetap KOLOM_JADI_NOTA = stafUbahPesanan sejak v1
export const KOLOM_JADI_NOTA = ['status', 'riwayatStatus', 'trxIdJual'];
export const KOLOM_ATUR_PESANAN = ['status', 'riwayatStatus', 'baris', 'isi', 'noPO', 'tanggalKirim', 'alamat', 'nilaiPerkiraan', 'catatan', 'alasanBatal', 'nasibUangMuka'];
// rules v11 (B4): kolom jadwal order rutin yang boleh diubah Ben (= PO_KOLOM_RUTIN pesanan-logika.js = stafUbahRutin rules v11)
export const KOLOM_UBAH_RUTIN = ['namaPelanggan', 'baris', 'isi', 'alamat', 'noPO', 'catatan', 'ulang', 'hari', 'tanggalBulan', 'mulai', 'aktif', 'lewati'];
// rules v11 (B4): pesanan BARU buatan bukan-owner hanya 'dipesan', belum bernota, tanpa kolom batal (stafBuatPesanan)
export const KOLOM_BUKAN_PESANAN_BARU = ['dibatalkan', 'alasanBatal', 'nasibUangMuka'];
// rules v24 (paket tanggal janji, owner 27 Nov 2026): Penjaga laci mengisi / menggeser JANJI DATANG pesanan ke pemasok yang masih menunggu (= stafJanjiPemasok;
// = JN_KOLOM_JANJI janji-logika.js). Isi pesanan, status, rupiah tidak tersentuh.
export const KOLOM_JANJI_PEMASOK = ['janjiTanggal', 'janjiRiwayat'];
// rules v31 (owner 16 Des 2026, bayar bon yang rapi): ringkasan cek bon dari tablet — kolom = stafCekBon (hasOnly), bentuk = cekBonSah di bawah; kunci tidak
// boleh berganti saat diperbarui; cabut tautan (hapus) tetap owner. Ditulis apa adanya TANPA atribusi (firebase.js) — dibaca tanpa login.
export const CEK_BON_KOLOM = ['id', 'kunci', 'nama', 'sisa', 'nota', 'riwayat', 'wa', 'toko', 'diperbarui'];
export const CEK_BON_NOTA_MAKS = 30;
export const CEK_BON_RIWAYAT_MAKS = 12;
export function cekBonSah(d) {
  if (!d || typeof d !== 'object') return false; if (Object.keys(d).some((k) => CEK_BON_KOLOM.indexOf(k) < 0)) return false;
  const id = String(d.id === undefined ? '' : d.id);
  return typeof d.id === 'string' && id.length >= 20 && id.length <= 64 && typeof d.kunci === 'string' && d.kunci.length > 0 && d.kunci.length <= 80 && typeof d.nama === 'string' && d.nama.length <= 60
    && typeof d.sisa === 'number' && isFinite(d.sisa) && d.sisa >= 0 && Array.isArray(d.nota) && d.nota.length <= CEK_BON_NOTA_MAKS && Array.isArray(d.riwayat) && d.riwayat.length <= CEK_BON_RIWAYAT_MAKS;
}
export const UBAH_STAF = {
  bonPublik: { peran: ['penjagaLaci', 'karyawan'], kolom: CEK_BON_KOLOM },
  pesanan: { peran: ['penjagaLaci', 'karyawan'], kolom: KOLOM_JADI_NOTA.concat(KOLOM_ATUR_PESANAN.filter((k) => KOLOM_JADI_NOTA.indexOf(k) < 0), KOLOM_ATRIBUSI_UBAH) },
  orderRutin: { peran: ['penjagaLaci'], kolom: KOLOM_UBAH_RUTIN.concat(KOLOM_ATRIBUSI_UBAH) },
  pesananPemasok: { peran: ['penjagaLaci'], kolom: KOLOM_JANJI_PEMASOK.concat(KOLOM_ATRIBUSI_UBAH) },
  suratJalan: { peran: ['penjagaLaci', 'karyawan'], kolom: KOLOM_TANDAI_SJ.concat(KOLOM_ATRIBUSI_UBAH) },
  perangkatStatus: { peran: ['penjagaLaci', 'karyawan'], kolom: ['id', 'nama', 'akun', 'akunUid', 'aplikasi', 'pada', 'antrean', 'gagal', 'versi', 'pemegang', 'lokasi'] },
};
export const LAYAR_STAF = ['jual', 'pelanggan', 'stok', 'menu'];
// §1 — tindakan SS2 yang DIBUKA server putaran ini, per peran. Selebihnya tertutup (hitung laci & kedatangan: §6).
// rules v33 (owner 19 Des 2026): retur yang menunjuk nota (uang kembali / potong bon / tukar) + barang retur rusak ke karantina = Penjaga laci
// (stafBuatRetur, stafKarantinaRetur, stafReturBon) — BUAT_STAF retur / karantina & SERVER_BUKA retur
export const SERVER_BUKA = { jualTunai: ['penjagaLaci', 'karyawan'], jualBon: ['penjagaLaci'], terimaBon: ['penjagaLaci', 'karyawan'], retur: ['penjagaLaci'], adukan: ['penjagaLaci', 'karyawan'], pelangganBaru: ['penjagaLaci', 'karyawan'], isiUlang: ['penjagaLaci', 'karyawan'],
  antar: ['penjagaLaci'], terimaAntar: ['penjagaLaci', 'karyawan'], pesanan: ['penjagaLaci'], kedatangan: ['penjagaLaci'] };   // rules v15 (owner 22 Nov 2026): barang masuk dari tablet = Penjaga laci (stafCatatMasuk)   // rules v11 (B4): pesanan, PO, jadwal rutin & uang muka = ben   // rules v10 (B3): bikin surat jalan = ben (stafBuatSJ) · tandai diterima / gagal = ben & karyawan (stafTandaiSJ)   // isiUlang: rules v5 (putaran 39)
export const KALIMAT_MINTA_OWNER = 'Perlu persetujuan owner — alurnya menyusul';

const namaPeran = (p) => NAMA_PERAN[peranKanon(p)] || p;

/** Keadaan akun sesudah Firebase Auth menjawab. dok = isi aksesAkun/{uid} (null = belum ada). Owner HANYA lewat email. */
export function keadaanAkun(email, uid, dok) {
  const e = String(email || '').trim().toLowerCase();
  if (!uid) return { jenis: 'keluar', peran: null, nama: '', uid: '' };
  if (e === EMAIL_OWNER) return { jenis: 'owner', peran: 'owner', nama: 'Owner', uid, email: e };
  if (e === EMAIL_KASIR) return { jenis: 'kasir', peran: null, nama: 'kasir@', uid, email: e, kalimat: 'Akun kasir@ hanya untuk kasir darurat. Di sini masuk dengan akun pribadi yang didaftarkan owner.' };
  if (!dok) return { jenis: 'belum', peran: null, nama: '', uid, email: e, kalimat: 'Akun ini belum didaftarkan owner' };
  const peran = peranKanon(String(dok.peran || ''));
  if (dok.aktif !== true) return { jenis: 'nonaktif', peran: null, nama: String(dok.nama || ''), uid, email: e, kalimat: 'Akun ini dinonaktifkan owner' };
  if (PERAN_BUKAN_OWNER.indexOf(peran) < 0) return { jenis: 'nonaktif', peran: null, nama: String(dok.nama || ''), uid, email: e, kalimat: 'Peran akun ini tidak dikenal ("' + peran + '") — minta owner memperbaikinya' };
  // rules v14: tanda bacaUang hanya berarti untuk Penjaga laci (bacaUangDari) — dibawa ke akun supaya firebase.js tahu boleh memasang pendengar uang
  // rules v27 (owner 28 Nov 2026): tanda hakFotoNota (ditulis owner lewat Hak tablet per peran) = akun Penjaga laci boleh MEMBACA foto nota pemasok (fotoBon)
  return { jenis: 'aktif', peran, nama: String(dok.nama || '').trim() || e, uid, email: e, bacaUang: peran === 'penjagaLaci' && dok.bacaUang === true, hakFotoNota: peran === 'penjagaLaci' && dok.hakFotoNota === true };
}
export const bisaBekerja = (akun) => !!akun && (akun.jenis === 'owner' || akun.jenis === 'aktif');
/** data-lapisan DL-2 dibetulkan (tinjauan): dokumen aksesAkun/{uid} yang ADA tetapi tidak lagi memberi akses (dinonaktifkan owner / peran tidak dikenal — sama
 *  dengan keadaanAkun) = kiriman akun itu tidak akan pernah diterima server lagi. Tanpa dokumen = tidak tahu (false). */
export const aksesDicabut = (dok) => !!dok && keadaanAkun('', String(dok.uid || dok.id || '-'), dok).jenis === 'nonaktif';
export const teksMasukSebagai = (akun) => (!akun || !bisaBekerja(akun) ? '' : akun.jenis === 'owner' ? 'Owner' : akun.nama + ' (' + namaPeran(akun.peran) + ')');

/** Isi permintaanAkses/{uid} yang ditulis akun yang belum terdaftar (rules: create oleh pemilik uid, kolom persis ini). */
export function susunPermintaan(akun, namaKetik, kiniIso) {
  if (!akun || akun.jenis !== 'belum') return { tolak: akun && akun.jenis === 'kasir' ? akun.kalimat : 'Akun ini tidak perlu minta didaftarkan' };
  const nama = String(namaKetik || '').trim().slice(0, 40); if (nama.length < 2) return { tolak: 'Ketik nama lu (minimal dua huruf) supaya owner tahu ini siapa' };
  return { data: { uid: akun.uid, email: akun.email, nama, pada: kiniIso } };
}
/**
 * Audit P2 (T6): kalimat bila menulis permintaanAkses gagal. Rules (v7) membuat permintaan sekali saja — tanpa allow update — jadi akun yang menekan "Minta
 * didaftarkan" untuk kedua kalinya (mis. sesudah membuka ulang aplikasi) ditolak permission-denied padahal permintaan pertamanya sudah sampai. Akun yang BELUM
 * pernah meminta tapi tetap ditolak (mis. email akunnya tidak cocok dengan syarat server) diarahkan ke owner. Tanpa nomor versi rules: dulu "Mungkin rules v3
 * belum dipasang" — menunjuk aturan darurat tanpa kunci bulan.
 */
export function kalimatPermintaanGagal(kode) {
  const k = String(kode || '').trim();
  if (/permission-denied/.test(k)) return 'Permintaan tidak diterima server. Kalau sudah pernah menekan Minta didaftarkan, permintaannya sudah sampai — tunggu owner menyetujui (Menu › Toko ini › Peran & persetujuan). Kalau belum pernah, hubungi owner.';
  return 'Permintaan gagal terkirim (' + (k || 'tanpa kode') + ') — cek internet, coba lagi.';
}

/** Pendengar per peran (Tahap 3): owner = semua koleksi.js; bukan-owner = §3 (koleksi utuh + dokumen setelan satu per satu) + aksesAkun dirinya. */
export function pendengarPeran(akun) {
  if (!bisaBekerja(akun)) return [];
  if (akun.jenis === 'owner') return KOLEKSI.map((k) => ({ nama: k.nama }));
  const pj = peranKanon(akun.peran) === 'penjagaLaci';   // BACA_BEN* / DOK_BEN* = bacaan Penjaga laci (nama konstanta lama, staf(['ben']) di rules)
  const out = BACA_STAF.concat(pj ? BACA_BEN : []).concat(pj ? BACA_BEN_JANJI : []).map((n) => ({ nama: n }));   // v22: + BACA_BEN (ben) · v24: + BACA_BEN_JANJI (ben)
  Object.keys(DOK_STAF).forEach((n) => out.push({ nama: n, dok: DOK_STAF[n].concat(pj ? (DOK_BEN[n] || []).concat(DOK_BEN_PATUH[n] || []) : []).concat(DOK_STAF_RUTIN[n] || []) }));   // v16: + DOK_BEN (ben) · v22: + DOK_BEN_PATUH (ben) · v25: + DOK_STAF_RUTIN (ben & karyawan)
  BACA_RUTIN.forEach((n) => out.push({ nama: n }));   // v25: rutinCek (ben & karyawan)
  if (pj) BACA_BEN_PENGINGAT.forEach((n) => out.push({ nama: n, saring: PENGINGAT_SARING }));   // v28 (K34): keadaan pengingat (Penjaga laci saja), bertanda tablet saja
  return out;
}
/** Batas baris per nota / hasil per adukan untuk akun ini (0 = tanpa batas: owner). Layar menyerahkannya ke logika (s.batasBaris, draf.batasHasil). */
export const batasBarisNota = (akun) => (akun && akun.jenis !== 'owner' ? BATAS_BARIS_NOTA_STAF : 0);
export const batasHasilAdukan = (akun) => (akun && akun.jenis !== 'owner' ? BATAS_HASIL_ADUKAN_STAF : 0);
/** 39b no. 21: dokumen paling banyak per kiriman akun ini (0 = owner) = pagar periksaKiriman tanpa baris jejak. Layar menyerahkannya ke logika (s.batasDok): nota & isian takar. */
export const batasDokumenKirim = (akun) => (akun && akun.jenis !== 'owner' ? BATAS_KIRIM_STAF - 1 : 0);
export const bolehLayar = (akun, layar) => bisaBekerja(akun) && (akun.jenis === 'owner' || LAYAR_STAF.indexOf(layar) >= 0);
/** Angka yang dihitung dari koleksi yang tidak didengarkan TIDAK digambar (bukan Rp0). Kembali: '' = boleh; selain itu kalimatnya. */
export function angkaBoleh(akun, koleksiDibutuhkan) {
  if (!akun || akun.jenis === 'owner') return '';
  const didengar = pendengarPeran(akun).map((p) => p.nama); const kurang = (koleksiDibutuhkan || []).filter((k) => didengar.indexOf(k) < 0);
  return kurang.length ? 'tidak termasuk hak ' + namaPeran(akun.peran) : '';
}

/** Tombol tindakan SS2 untuk akun ini. hak = nilai kisi SS2 untuk peran itu ('sendiri' | 'owner' | 'tidak'). Boleh = kisi `sendiri` DAN server membuka. */
export function tombolTindakan(akun, tindakan, hak, namaTindakan) {
  if (!akun) return { boleh: false, kalimat: 'Belum masuk' };
  if (akun.jenis === 'owner') return { boleh: true, kalimat: '' };
  if (!bisaBekerja(akun)) return { boleh: false, kalimat: akun.kalimat || 'Akun ini belum bisa mencatat' };
  if (hak === 'tidak') return { boleh: false, kalimat: 'Peran ' + namaPeran(akun.peran) + ' tidak boleh ' + String(namaTindakan || tindakan).toLowerCase() };
  if (hak !== 'sendiri') return { boleh: false, kalimat: KALIMAT_MINTA_OWNER };
  const buka = SERVER_BUKA[tindakan] || []; if (buka.indexOf(peranKanon(akun.peran)) < 0) return { boleh: false, kalimat: KALIMAT_MINTA_OWNER };
  return { boleh: true, kalimat: '' };
}

/** Ringkasan satu dokumen (baris jejak) — sama dengan ringkasDok yang dipakai penulis pusat sejak putaran 2. */
export function ringkasDok(d) {
  if (!d) return '';
  const n = (d.hargaTotal !== undefined && d.hargaTotal !== null) ? d.hargaTotal : ((d.nominal !== undefined && d.nominal !== null) ? d.nominal : '');
  const nm = d.namaProduk || d.namaPelanggan || d.namaPegawai || d.pemasok || d.merkSumber || d.keterangan || d.catatan || '';
  return (String(nm).slice(0, 40) + (n !== '' ? ' · Rp' + Math.round(n).toLocaleString('id-ID') : '')).trim();
}

/**
 * Atribusi satu pintu (persis simpanKeFirestore index.html untuk owner) + identitas SAH: olehUid / diubahOlehUid = uid akun yang masuk.
 * ada = dokumen itu sudah ada (penulis pusat membaca cache). Owner: pencipta diisi bila kosong (seperti dulu). Bukan-owner: pencipta hanya di dokumen BARU —
 * update tidak pernah menambah oleh/perangkat/lokasi (rules membatasi kolomnya, peta §5). Dokumen lama tanpa olehUid tetap sah; tidak ditambal.
 */
export function beriAtribusiAkun(data, akun, konteks, ada) {
  const d = Object.assign({}, data); const k = konteks || {};
  const isiPencipta = akun.jenis === 'owner' || !ada;
  if (isiPencipta) {
    // T1-3 (owner 16 Nov): di tablet, akun = orang yang jaga (nama orang, uid akun tablet) — kodenya ikut di catatan BARU (rules: create tanpa daftar kolom)
    if (!d.oleh) { d.oleh = akun.nama; d.olehUid = akun.uid; if (akun.operatorId) d.operatorId = akun.operatorId; }
    if (!d.perangkat) d.perangkat = k.perangkat;
    if (k.lokasi && !d.lokasi) d.lokasi = k.lokasi;
  }
  d.diubahOleh = akun.nama; d.diubahOlehUid = akun.uid; d.diubahPerangkat = k.perangkat; d.diubahPada = k.kini;
  Object.keys(d).forEach((x) => { if (d[x] === undefined) delete d[x]; });
  return d;
}

// koleksi/operasi → tindakan SS2 yang biasanya menulisnya (hanya untuk kalimat penolakan yang bisa dipahami)
const TINDAKAN_DARI = { batchMasuk: 'kedatangan', pengeluaranHarian: 'uangKeluar', kasbonMutasi: 'uangKeluar', tutupHari: 'hitungLaci', aturanToko: 'atur', koreksiHpp: 'hargaBeli',
  katalogHargaKarung: 'hargaBeli', katalogHargaKemasan: 'hargaBeli', katalogHargaLiteran: 'hargaBeli', wadahLiteran: 'isiUlang', suratJalan: 'antar', pesanan: 'pesanan', orderRutin: 'pesanan', pesananPemasok: 'kedatangan',
  penawaran: 'penawaran', retur: 'retur', karantina: 'retur' };   // rules v29 (B16): penawaran harga = owner saja · v33: retur & karantina asal retur
const NAMA_TINDAKAN = { retur: 'catat retur barang dari nota', kedatangan: 'hitung truk & draf kedatangan', uangKeluar: 'catat uang keluar dari laci', hitungLaci: 'hitung & rapikan laci', atur: 'ubah setelan (Atur)',
  hargaBeli: 'isi harga beli / modal', hapus: 'hapus catatan', koreksi: 'koreksi nota yang sudah tersimpan', jualBon: 'jual dengan bon', isiUlang: 'isi ulang & cek wadah literan',
  jualTunai: 'jual tunai & kembalian', nego: 'nego di bawah jatah margin', terimaBon: 'terima pembayaran bon', adukan: 'catat adukan (bongkar kemasan)', pelangganBaru: 'daftarkan pelanggan baru',
  hargaPelanggan: 'mengatur harga pelanggan usaha', antar: 'bikin surat jalan & antar', terimaAntar: 'tandai barang antaran diterima',
  pesanan: 'bikin & ubah pesanan, PO, jadwal rutin', penawaran: 'membuat & mengubah penawaran harga (owner saja)' };
/** rules v5 stafBuatLahir: batch LAHIR BUKU 0 kg (buku baru wadah / karung belakang) — bukan kedatangan. */
const batchLahir = (d) => !!d && d.lahirBuku === true && d.stokAwal === true && !(Number(d.biayaBongkar) || 0) && String(d.pemasok || '') === 'LAHIR BUKU' && (d.merkList || []).every((r) => !(Number(r.totalKg) || 0) && !(Number(r.subtotalHarga) || 0));
// rules v15 (owner 22 Nov 2026): kedatangan dari tablet = Penjaga laci, langsung BON, upah bongkar 0 (jadi titipan), tanpa kolom buku baru / koreksi owner (stafCatatMasuk)
export const KOLOM_BUKAN_MASUK_TABLET = ['lahirBuku', 'stokAwal', 'tutupBuku', 'riwayat', 'alasanKoreksi', 'noBon', 'bongkarTitipan'];
export const batchTablet = (d) => !!d && d.dariTablet === true && d.caraBayar === 'utang' && d.biayaBongkar === 0 && typeof d.pemasok === 'string' && d.pemasok.length > 0
  && d.pemasok.length <= 60 && d.pemasok !== 'LAHIR BUKU' && Array.isArray(d.merkList) && d.merkList.length > 0 && d.merkList.length <= 20 && !KOLOM_BUKAN_MASUK_TABLET.some((k) => k in d);
// rules v16 (owner 22 Nov 2026): HITUNGAN LACI dari tablet (= stafHitungLaci): Penjaga laci, menunggu, atas nama sendiri, hitungan bulat 1..1 M, amankan 0..hitungan, tanpa keputusan
export const KOLOM_KEPUTUSAN_HITUNG = ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'balasan', 'koreksiOwner'];
export const hitungLaciSah = (d, uid) => !!d && d.tindakan === 'hitungLaci' && d.status === 'menunggu' && String(d.mintaUid || '') === String(uid || '') && Number.isInteger(d.hitung) && d.hitung > 0
  && d.hitung <= 1000000000 && Number.isInteger(d.amankan) && d.amankan >= 0 && d.amankan <= d.hitung && typeof d.tanggal === 'string' && !KOLOM_KEPUTUSAN_HITUNG.some((k) => k in d);
// rules v21 (paket Banding pemasok, owner 26 Nov 2026): USUL harga tawaran / acuan dari tablet (= stafUsulBanding): Penjaga laci, menunggu, atas nama sendiri,
// jenis tawaran | acuan, hargaPerKg bulat 1.000–100.000, teks 1–300 huruf, tanpa kolom keputusan. Isian lain (peta isi) dicek ulang owner saat menyetujui.
export const usulBandingSah = (d, uid) => !!d && d.tindakan === 'hargaBanding' && d.status === 'menunggu' && String(d.mintaUid || '') === String(uid || '') && ['tawaran', 'acuan'].indexOf(d.jenis) >= 0
  && Number.isInteger(d.hargaPerKg) && d.hargaPerKg >= 1000 && d.hargaPerKg <= 100000 && typeof d.teks === 'string' && d.teks.length > 0 && d.teks.length <= 300
  && !['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'balasan'].some((k) => k in d);
// rules v13 + v15: jenis titipan uang keluar dari tablet (= stafMintaKeluar). bongkar wajib batchId (kedatangannya), bayarBon wajib nama pemasok.
export const JENIS_TITIPAN = ['toko', 'karyawan', 'kasbon', 'bongkar', 'bayarBon'];
// rules v24 (paket tanggal janji, owner 27 Nov 2026): janji datang pesanan ke pemasok dari tablet (= stafJanjiPemasok): tanggal YYYY-MM-DD, riwayat = daftar ≤ 30
export const janjiPemasokSah = (d) => !!d && typeof d.janjiTanggal === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(d.janjiTanggal) && Array.isArray(d.janjiRiwayat) && d.janjiRiwayat.length <= 30;

/**
 * owner 7 Okt (JS2-C batas nego): satu baris penjualan yang harganya DITAWAR boleh dikirim bukan-owner tanpa tindakan "nego di bawah jatah margin" bila
 * (a) harganya tidak turun (negoSelisih ≥ 0), (b) DALAM JATAH orangnya — negoStatus 'jatah', harga ≥ negoBatas, 0 < negoJatah ≤ jatah akun ini (jatahNego,
 * setelan owner per orang), atau (c) DISETUJUI owner (negoStatus 'disetujui' + negoSetujuId — permintaan lewat koleksi persetujuan).
 * Nego tanpa tanda (bentuk lama), di bawah batas, jatah lebih besar dari jatah akun, atau di bawah modal = tindakan nego.
 */
export function negoDalamJatah(d, jatahNego) {
  const sel = Number(d && d.negoSelisih) || 0; if (sel >= 0) return true;
  if (d.negoStatus === 'disetujui') return !!d.negoSetujuId;
  if (d.negoStatus !== 'jatah') return false;
  const harga = (Number(d.hargaAsliSatuan) || 0) + sel; const batas = Number(d.negoBatas); const jatah = Number(d.negoJatah);
  return batas > 0 && harga >= batas && jatah > 0 && jatah <= (Number(jatahNego) || 0);
}
/**
 * owner 23 Nov 2026 (bonus +1 staf masuk jatah nego): bonus kemasan = potongan dari MARGIN baris. asli = harga katalog satu unit, harga = harga yang dibayar
 * per unit (sesudah nego), bayar = unit yang dibayar, bonus = unit gratis, modal = modal baris (unit bayar + bonus), jatah = % margin.
 * Diberikan = asli × (bayar + bonus) − harga × bayar; margin = asli × (bayar + bonus) − modal. Boleh bila margin > 0 dan diberikan ≤ margin × jatah
 * (jatah 100 = uang baris tidak di bawah modalnya). Satu rumus untuk layar Jual (nego-logika ngPutusBonus) dan penjaga kiriman (bonusDalamJatah).
 */
export function bonusDalamBatas(asli, harga, bayar, bonus, modal, jatah) {
  const A = Number(asli) || 0; const H = Number(harga) || 0; const n = Number(bayar) || 0; const b = Number(bonus) || 0; const M = Number(modal) || 0; const J = Number(jatah) || 0;
  if (!(A > 0) || !(n > 0) || !(M > 0) || !(J > 0)) return false;
  const margin = A * (n + b) - M; const diberi = A * (n + b) - H * n;
  return margin > 0 && diberi <= margin * Math.min(J, 100) / 100 + 0.5;
}
/**
 * owner 23 Nov 2026: baris penjualan BERBONUS dari bukan-owner bukan tindakan nego bila (a) tanpa bonus, (b) bonusStatus 'disetujui' + bonusSetujuId
 * (persetujuan owner sekali pakai), atau (c) bonusStatus 'jatah' dan — dihitung ULANG dari kolom nota — masih dalam jatah orangnya (0 < bonusJatah ≤ jatahNego).
 * Selain itu (bentuk tanpa tanda, lewat jatah, rugi) = tindakan nego → kisi "minta owner" menolaknya.
 */
export function bonusDalamJatah(d, jatahNego) {
  const B = bonusBaris(d); const b = B.bonus; if (!(b > 0)) return true;
  if (d.bonusStatus === 'disetujui') return !!d.bonusSetujuId && !kantongLewatOtomatis(d);   // owner 10 Des: persetujuan bonus hanya dengan kantong otomatis
  if (d.bonusStatus !== 'jatah') return false;
  const jatah = Number(d.bonusJatah); if (!(jatah > 0 && jatah <= (Number(jatahNego) || 0))) return false;
  const asli = Number(d.hargaAsliSatuan) || 0; const harga = asli + (Number(d.negoSelisih) || 0);
  return bonusDalamBatas(asli, harga, B.bayar, b, Number(d.hppTotalSaatJual) || 0, jatah);
}
// paket 8 Des: bonusBaris (bayar & bonus satu baris, kemasan / literan / karung) tinggal di inti/format.js — modul daun yang ikut di tiap bundel yang memuat
// berkas ini atau nego-logika, supaya rumusnya tetap SATU untuk layar Jual dan penjaga kiriman.
export { bonusBaris };
/** Baris penjualan satu kiriman dengan pecahan satu takaran wadah (takaranId sama) digabung: liter, bonus liter, kg, rupiah & modal dijumlah (kolom lain = pecahan pertama). */
export function gabungTakaranKirim(daftar) {
  const out = []; const peta = {};
  (daftar || []).forEach((d) => { const k = d && d.takaranId ? String(d.takaranId) : ''; if (!k) { out.push(d); return; }
    if (!peta[k]) { peta[k] = Object.assign({}, d); out.push(peta[k]); return; }
    ['jumlahLiter', 'bonusLiter', 'totalKg', 'hargaTotal', 'hppTotalSaatJual'].forEach((f) => { if (d[f] !== undefined || peta[k][f] !== undefined) peta[k][f] = Math.round(((Number(peta[k][f]) || 0) + (Number(d[f]) || 0)) * 1000) / 1000; }); });
  return out;
}
/**
 * Owner 10 Des 2026 (karung bekas gratis dari tablet): baris Rp0 di kiriman bukan-owner BUKAN nego hanya bila semuanya karung bekas gratis yang sah
 * (lembarKarungGratis) dan lembarnya, ditambah yang sudah tercatat di nota hari itu (seluruh toko), masih dalam batas owner. kg = { batas, sudah(tanggal) }
 * (app.js setelSumberHak: batas = aturanToko/peran.karungGratisHarian, sudah = lembar gratis nota tanggal itu di cache). Tanpa kg = batasnya tidak diketahui
 * → tidak lolos. Tanda gratis di barang lain / bentuknya salah, atau baris Rp0 tanpa tanda (bukan pengganti retur — itu ditolak tersendiri) = nego.
 * Pengganti retur dilewati di sini (periksaKiriman menolaknya lebih dulu). → true = bukan nego.
 */
export function karungGratisDalamBatas(daftar, kg) {
  const per = {};
  for (const d of daftar || []) {
    if (!d || d.penggantiRetur) continue;
    const n = lembarKarungGratis(d);
    if (n > 0) { const tg = String(d.tanggal || ''); per[tg] = (per[tg] || 0) + n; continue; }
    if (gratisTakSah(d)) return false;
    if (!(Math.round(Number(d.hargaTotal) || 0) > 0)) return false;   // Rp0 tanpa tanda gratis
  }
  const hari = Object.keys(per); if (!hari.length) return true;
  const K = kg || {}; const batas = Number(K.batas); if (!(isFinite(batas) && batas >= 0)) return false;
  return hari.every((tg) => { const sudah = typeof K.sudah === 'function' ? Number(K.sudah(tg)) || 0 : Number(K.sudah) || 0; return sudah + per[tg] <= batas; });
}
/**
 * audit 39b no. 22: tindakan kisi SS2 yang dijalankan SATU kiriman bukan-owner (dokumen baru saja; update pesanan menumpang notanya).
 * Ada penjualan = nota: jual bon (Kredit, termasuk bayar sebagian) atau jual tunai, + nego bila ada harga ditawar (negoSelisih) atau potongan nota.
 * owner 7 Okt: harga ditawar DALAM jatah orangnya / disetujui owner bukan tindakan nego (negoDalamJatah; jatahNego = jatah akun yang mengirim).
 * Tanpa nota: pelunasan = terima bon · kartu baru = pelanggan baru · wadah literan / buku lahir = isi ulang · produksi & kantong pakai = adukan.
 * Struk & jejak tidak menjalankan tindakan apa pun. Bentuk dokumennya tetap dijaga BUAT_STAF / UBAH_STAF di periksaKiriman.
 */
/** rules v33 stafBuatRetur: retur dari tablet menunjuk nota, bukan tanpa nota, penyelesaian refund / potongBon / tukar, tanpa tanda pengganti. */
export const returStafSah = (d) => !!d && typeof d.notaAsalId === 'string' && d.notaAsalId !== '' && (d.tanpaNota === undefined || d.tanpaNota === false) && ['refund', 'potongBon', 'tukar'].indexOf(d.penyelesaian) >= 0 && !('penggantiDikonfirmasi' in d);
/** rules v33 stafReturBon: mutasi piutang tipe 'retur' yang menunjuk returnya (id retur aplikasi = angka; teks diterima), nominal angka > 0. */
export const returBonSah = (d) => !!d && d.tipe === 'retur' && ((typeof d.returId === 'number' && d.returId > 0) || (typeof d.returId === 'string' && d.returId !== '')) && typeof d.nominal === 'number' && d.nominal > 0;
export function tindakanKiriman(D, jatahNego, karungGratis) {
  const baru = (D || []).filter((x) => !x.ada); const t = {}; const ada = (k) => baru.some((x) => x.koleksi === k);
  const jual = baru.filter((x) => x.koleksi === 'penjualan');
  jual.forEach((x) => { const d = x.data || {}; t[String(d.caraBayar || '').toLowerCase() === 'kredit' ? 'jualBon' : 'jualTunai'] = 1;
    if (!negoDalamJatah(d, jatahNego) || (Number(d.potonganTransaksi) || 0) > 0) t.nego = 1; });
  // owner 23 Nov: bonus ikut jatah nego. Paket 8 Des: literan wadah campuran ditulis satu baris per merek asal (takaranId sama) — bonusnya diputus atas SATU takaran
  // (liter, bonus & modal dijumlah), sama dengan putusan di keranjang; tiap pecahan sendiri-sendiri bisa jatuh di luar jatah karena modal merek asalnya beda.
  gabungTakaranKirim(jual.map((x) => x.data || {})).forEach((d) => { if (!bonusDalamJatah(d, jatahNego)) t.nego = 1; });
  // owner 10 Des 2026: karung bekas gratis dalam batas harian seluruh toko bukan nego; lewat batas / tanda di barang lain / Rp0 tanpa tanda = nego
  if (jual.length && !karungGratisDalamBatas(jual.map((x) => x.data || {}), karungGratis)) t.nego = 1;
  if (!jual.length && baru.some((x) => x.koleksi === 'piutangMutasi' && (x.data || {}).tipe !== 'retur')) t.terimaBon = 1;   // v33: mutasi retur nota bon = tindakan retur, bukan terima bon
  // rules v33 (owner 19 Des 2026): retur (uang kembali / potong bon / tukar bersama notanya) & karantina asal retur = tindakan retur
  if (ada('retur') || ada('karantina') || baru.some((x) => x.koleksi === 'piutangMutasi' && (x.data || {}).tipe === 'retur')) t.retur = 1;
  // owner 16 Des 2026 (bon lama dibayar sekalian): pembayaran bon LAMA yang ikut kiriman nota (ber-bersamaNota) tetap tindakan terima bon — peran yang tidak
  // boleh terima bon tidak bisa memakainya lewat nota (pelunasan nota itu sendiri, ber-notaTrxId / untukPesanan, bukan terima bon)
  if (jual.length && baru.some((x) => x.koleksi === 'piutangMutasi' && x.data && x.data.bersamaNota !== undefined && x.data.bersamaNota !== null && String(x.data.bersamaNota) !== '')) t.terimaBon = 1;
  // B3 (rules v10): surat jalan baru = antar (ikut notanya) · surat jalan yang ditandai (update) = terima antar
  if (ada('suratJalan')) t.antar = 1;
  if ((D || []).some((x) => x.ada && x.koleksi === 'suratJalan')) t.terimaAntar = 1;
  // B4 (rules v11): pesanan / jadwal rutin baru atau diubah (selain JADI NOTA yang menumpang notanya) & uang muka pesanan (sebelum notanya) = tindakan pesanan
  if (ada('pesanan') || (D || []).some((x) => x.koleksi === 'orderRutin') || (D || []).some((x) => x.ada && x.koleksi === 'pesanan' && String((x.data || {}).status || '') !== 'dibayar')
    || baru.some((x) => x.koleksi === 'piutangMutasi' && x.data && x.data.untukPesanan && !x.data.notaTrxId)) t.pesanan = 1;
  if (ada('pelangganCatatan')) t.pelangganBaru = 1;
  // rules v24 (paket tanggal janji): janji datang pesanan ke pemasok dari tablet = bagian tindakan KEDATANGAN (Penjaga laci yang mencatat barang masuk)
  if ((D || []).some((x) => x.ada && x.koleksi === 'pesananPemasok')) t.kedatangan = 1;
  // rules v15 (owner 22 Nov 2026): kedatangan dari tablet = tindakan kedatangan (bukan isi ulang — batch LAHIR BUKU tetap isi ulang)
  if (baru.some((x) => x.koleksi === 'batchMasuk' && batchTablet(x.data))) t.kedatangan = 1;
  const adaWadah = ada('wadahLiteran') || baru.some((x) => x.koleksi === 'batchMasuk' && !batchTablet(x.data));
  // Tahap 5 (owner 26 Nov 2026): pasangan BELI-JADI baris kemasan jadi kedatangan tablet (produksiKemasan beliJadi yang menunjuk kedatangan tablet di kiriman
  // yang sama) bagian dari tindakan KEDATANGAN, bukan adukan — Penjaga laci yang kisi adukannya "tidak boleh" tetap bisa mencatat kemasan jadi dari pemasok
  const beliJadiTablet = (x) => !!x && x.koleksi === 'produksiKemasan' && !!x.data && x.data.beliJadi === true && baru.some((y) => y.koleksi === 'batchMasuk' && batchTablet(y.data) && String(y.data.id) === String(x.data.dariBatch));
  if (!jual.length) { if (adaWadah) t.isiUlang = 1; else if ((D || []).some((x) => x.koleksi === 'produksiKemasan' && !beliJadiTablet(x)) || ada('stokBahanKemasan') || ada('stokBahanLiteran')) t.adukan = 1; }
  return Object.keys(t);
}

/**
 * Penjaga penulis pusat untuk akun bukan-owner — dijalankan SEBELUM dikirim. dokumen = [{ koleksi, data, ada, lama }] (ada/lama dari cache),
 * hapus = [{ koleksi, id }]. hakPeran = kisi SS2 peran itu ({ tindakan: 'sendiri'|'owner'|'tidak' }) + jatahNego (owner 7 Okt: jatah nego akun ini, % margin —
 * app.js setelSumberHak). Kembali { tolak } atau { accessCall }.
 * Putaran 25: bukan-owner hanya boleh menulis catatan bertanggal bulan berjalan atau bulan lalu SELAMA masa tenggang minimal — di rules tanpa get()
 * (kunciPeriode tidak pernah dibaca untuk bukan-owner), jadi access call tetap 1 per dokumen. Di luar itu: owner yang menulis (ditolak server → daftar ditolak).
 */
// rules v30 (belah kemasan, owner 10 Des 2026): kantong lama kembali ke bukunya dari adukan bongkar kemasan — bentuk yang boleh ditulis bukan-owner (= stafKembali):
// tipe 'kembali', jenis berbentuk kantong kemasan <ukuran>kg_<merek> (= d.jenis.matches rules; paper bag, karung bekas, teks bebas ditolak — tinjauan 10 Des),
// jumlah bilangan bulat 1..100, hargaTotal angka ≥ 0. Atas nama penulisnya (olehUid) dijaga penulis pusat & rules (jujur).
export const KEMBALI_TIPE_STAF = 'kembali';
export const KEMBALI_MAKS_JUMLAH = 100;
export const KEMBALI_JENIS_RX = /^[0-9]{1,3}kg_[a-z0-9_]{1,30}$/;
// rules v30-2 (karung bekas per merek & ukuran, owner 15 Des 2026): karung bekas yang lahir dari adukan / kembali dari kemasan yang dibongkar — bentuk yang boleh
// ditulis bukan-owner di stokBahanLiteran (= stafKembaliKB): tipe 'kembali', jenis karungbekas (campur) atau karungbekas_<ukuran>kg_<merek>, jumlah 1..100, hargaTotal ≥ 0.
export const KEMBALI_KB_RX = /^karungbekas(_[0-9]{1,3}kg_[a-z0-9_]{1,40})?$/;
export function kembaliSahKB(d) { return !!d && typeof d.jenis === 'string' && KEMBALI_KB_RX.test(d.jenis) && kembaliSah(Object.assign({}, d, { jenis: '1kg_x' })); }
export function kembaliSah(d) {
  if (!d || typeof d !== 'object' || d.tipe !== KEMBALI_TIPE_STAF) return false;
  if (typeof d.jenis !== 'string' || !KEMBALI_JENIS_RX.test(d.jenis)) return false;
  if (!(typeof d.jumlah === 'number' && Number.isInteger(d.jumlah) && d.jumlah >= 1 && d.jumlah <= KEMBALI_MAKS_JUMLAH)) return false;
  return typeof d.hargaTotal === 'number' && isFinite(d.hargaTotal) && d.hargaTotal >= 0;
}
// rules v19: bentuk dokumen cekGudang yang boleh ditulis bukan-owner (= stafCekGudang). Kolom atribusi penulis pusat ikut boleh.
export const CEK_GUDANG_KOLOM = ['id', 'tanggal', 'jam', 'minggu', 'cek', 'catatan', 'oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi'].concat(KOLOM_ATRIBUSI_UBAH);
export const CEK_GUDANG_HAL = ['timbangan', 'palet', 'bocor', 'lembap', 'kutu'];
export function cekGudangSah(d) {
  if (!d || typeof d !== 'object') return false; if (Object.keys(d).some((k) => CEK_GUDANG_KOLOM.indexOf(k) < 0)) return false;
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(d.tanggal || '')) || typeof d.catatan !== 'string' || d.catatan.length > 160 || !d.cek || typeof d.cek !== 'object') return false;
  return Object.keys(d.cek).every((k) => CEK_GUDANG_HAL.indexOf(k) >= 0 && typeof d.cek[k] === 'boolean');
}
// rules v22 (owner 26 Nov 2026): bentuk dokumen kepatuhanCek yang boleh ditulis bukan-owner (= stafCekPatuh). Kolom atribusi penulis pusat ikut boleh.
export const CEK_PATUH_KOLOM = ['id', 'tanggal', 'jam', 'butir', 'periode', 'catatan', 'oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi'].concat(KOLOM_ATRIBUSI_UBAH);
export function cekPatuhSah(d) {
  if (!d || typeof d !== 'object') return false; if (Object.keys(d).some((k) => CEK_PATUH_KOLOM.indexOf(k) < 0)) return false;
  return /^\d{4}-\d{2}-\d{2}$/.test(String(d.tanggal || '')) && typeof d.butir === 'string' && /^[a-z0-9-]{1,40}$/.test(d.butir) && typeof d.periode === 'string' && /^[0-9K-]{4,10}$/.test(d.periode)
    && typeof d.catatan === 'string' && d.catatan.length <= 160;
}
// rules v25 (paket P6, owner 27 Nov 2026): bentuk dokumen rutinCek yang boleh ditulis bukan-owner (= stafCekRutin). Kolom atribusi penulis pusat ikut boleh.
export const CEK_RUTIN_KOLOM = ['id', 'tanggal', 'jam', 'butir', 'periode', 'catatan', 'oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi'].concat(KOLOM_ATRIBUSI_UBAH);
export function cekRutinSah(d) {
  if (!d || typeof d !== 'object') return false; if (Object.keys(d).some((k) => CEK_RUTIN_KOLOM.indexOf(k) < 0)) return false;
  return /^\d{4}-\d{2}-\d{2}$/.test(String(d.tanggal || '')) && typeof d.butir === 'string' && /^[a-z0-9-]{1,40}$/.test(d.butir) && typeof d.periode === 'string' && /^\d{4}-\d{2}(-\d{2})?$/.test(d.periode)
    && typeof d.catatan === 'string' && d.catatan.length <= 160;
}
// rules v23 (owner 26 Nov 2026): bentuk dokumen ambilBarang yang boleh ditulis bukan-owner (= stafAmbilBarang). Kolom atribusi penulis pusat ikut boleh.
export const AMBIL_KOLOM = ['id', 'tanggal', 'jam', 'jenis', 'trxId', 'namaPelanggan', 'isi', 'catatan', 'oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi'].concat(KOLOM_ATRIBUSI_UBAH);
export function ambilBarangSah(d) {
  if (!d || typeof d !== 'object') return false; if (Object.keys(d).some((k) => AMBIL_KOLOM.indexOf(k) < 0)) return false;
  return /^\d{4}-\d{2}-\d{2}$/.test(String(d.tanggal || '')) && (d.jenis === 'titip' || d.jenis === 'ambil') && typeof d.trxId === 'string' && d.trxId.length > 0 && d.trxId.length <= 60
    && Array.isArray(d.isi) && d.isi.length > 0 && d.isi.length <= 20 && (d.catatan === undefined || (typeof d.catatan === 'string' && d.catatan.length <= 160));
}
// rules v26 (paket P8, owner 27 Nov 2026: "owner + tablet Penjaga laci"): foto nota / bon KEDATANGAN dari tablet Penjaga laci (= stafFotoNota) dan tanda "sudah berfoto"
// (= stafTandaFoto). idBon = id kedatangan (angka, bentuk w.idUnik). Foto & tandanya ditulis firebase.js simpanFotoBon (bukan lewat tulisBerkas) — penjaga ini
// dipanggil di sana sebelum kirim. Kolom atribusi penulis pusat ikut boleh. Baca & hapus foto tetap owner.
export const FOTO_STAF = ['penjagaLaci'];
export const ID_KEDATANGAN_SAH = /^[0-9]{10,16}(\.[0-9]{1,6})?$/;
export const FOTO_NOTA_KOLOM = ['id', 'idBon', 'pemasok', 'tanggalBon', 'noBon', 'tanggal', 'jam', 'jenis', 'base64', 'byte', 'lebar', 'tinggi', 'oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi'].concat(KOLOM_ATRIBUSI_UBAH);
export const TANDA_FOTO_KOLOM = ['id', 'idBon', 'jenis', 'pemasok', 'tanggalBon', 'tanggal', 'jam', 'byte', 'oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi'].concat(KOLOM_ATRIBUSI_UBAH);
export function fotoNotaSah(d) {
  if (!d || typeof d !== 'object') return false; if (Object.keys(d).some((k) => FOTO_NOTA_KOLOM.indexOf(k) < 0)) return false;
  return ID_KEDATANGAN_SAH.test(String(d.idBon || '')) && typeof d.idBon === 'string' && /^image\/(jpeg|png|webp)$/.test(String(d.jenis || '')) && typeof d.base64 === 'string' && d.base64.length > 0 && d.base64.length <= 960000;
}
export function tandaFotoSah(d) {
  if (!d || typeof d !== 'object') return false; if (Object.keys(d).some((k) => TANDA_FOTO_KOLOM.indexOf(k) < 0)) return false;
  return typeof d.idBon === 'string' && ID_KEDATANGAN_SAH.test(d.idBon) && (d.jenis === 'bon' || d.jenis === 'tunai') && /^\d{4}-\d{2}-\d{2}$/.test(String(d.tanggal || '')) && typeof d.id === 'string' && d.id.length > 0;
}
// rules v27 (owner 28 Nov 2026, tablet saat owner pergi) — cermin stafUsulTablet / stafJaga / stafFotoBukti / stafHak:
//  · USUL dari tablet yang berlaku sesudah owner setujui: empat tindakan, "menunggu", atas nama sendiri (mintaUid), teks 1–500, tanpa kolom keputusan / dipakai;
//  · ABSEN JAGA (jagaLog) & FOTO BUKTI (fotoBukti): atas nama penulis, id = kolom id, kolom dibatasi;
//  · hak baca foto nota per akun Penjaga laci = aksesAkun.<HAK_FOTO_NOTA> (ditulis owner bersama Hak tablet per peran).
export const USUL_TABLET = ['hargaJual', 'belanja', 'kabarToko', 'tugasSelesai', 'batalNota'];   // rules v34: + minta owner membatalkan nota
// rules v34 (owner 23 Des 2026, "pakai batas … biar gua yang setel"): dokumen uang & batal nota dari staf hanya DALAM BATAS owner (aturanToko/peran.batasStaf,
// = sistem-logika ssBatasStaf; diteruskan app.js lewat hakPeran.batasStaf). Cermin stafCatatBatas / stafUangBatas / stafKasbonBatas / stafBatalNota / stafCabutKantong:
//  · uang laci: persetujuan 'disetujui' + dalamBatas DAN satu dokumen uang yang menunjuknya, nominal sama, di kiriman yang sama. Server menagih batas SEKALI
//    ambil; jumlah SEHARI ditagih di sini (rules tidak bisa menjumlah dokumen).
//  · batal nota: baris penjualan buatan akun itu sendiri, tunai / QRIS, umur nota ≤ batalMenit (server: batas menyala & umur ≤ 24 jam, supaya pembatalan yang
//    dibuat saat internet mati tidak ditolak ketika akhirnya sampai) + dokumen kantong pemakaian nota itu dicabut.
export const STAF_UANG_BATAS = ['pengeluaranHarian', 'kasbonMutasi'];
const ATRIBUSI_BATAS = ['oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi'].concat(KOLOM_ATRIBUSI_UBAH);
export const KOLOM_UANG_BATAS = { pengeluaranHarian: ['id', 'kategori', 'untuk', 'tanggal', 'jam', 'keterangan', 'nominal', 'dari', 'dariPersetujuan', 'dalamBatas'].concat(ATRIBUSI_BATAS),
  kasbonMutasi: ['id', 'tipe', 'namaPegawai', 'nominal', 'tanggal', 'jam', 'catatan', 'dari', 'dariPersetujuan', 'dalamBatas'].concat(ATRIBUSI_BATAS) };
export const KOLOM_BATAL_NOTA = ['dibatalkan', 'alasanKoreksi', 'dikoreksiPada', 'dibatalkanPada'].concat(KOLOM_ATRIBUSI_UBAH);
export const STAF_HAPUS_KANTONG = ['stokBahanLiteran', 'stokBahanKemasan'];
export const BATAL_UMUR_SERVER_MS = 86400000;
const bulatPositif = (n) => typeof n === 'number' && Number.isInteger(n) && n > 0;
export function uangBatasSah(koleksi, d, batas) {
  if (!d || typeof d !== 'object' || !KOLOM_UANG_BATAS[koleksi] || Object.keys(d).some((k) => KOLOM_UANG_BATAS[koleksi].indexOf(k) < 0)) return false; const B = batas || {};
  if (d.dalamBatas !== true || d.dari !== 'laci' || !bulatPositif(d.nominal) || typeof d.dariPersetujuan !== 'string' || !d.dariPersetujuan) return false;
  if (koleksi === 'kasbonMutasi') return d.tipe === 'ambil' && typeof d.namaPegawai === 'string' && d.namaPegawai.length > 0 && d.namaPegawai.length <= 40 && d.nominal <= (Number(B.kasbon) || 0);
  return d.kategori === 'toko' && (d.untuk === 'toko' || d.untuk === 'karyawan') && typeof d.keterangan === 'string' && d.keterangan.length > 0 && d.keterangan.length <= 140 && d.nominal <= (Number(B.sekali) || 0);
}
const mintaBatasSah = (d, uid) => !!d && d.status === 'disetujui' && d.dalamBatas === true && ['toko', 'karyawan', 'kasbon'].indexOf(d.jenis) >= 0 && bulatPositif(d.nominal) && String(d.mintaUid || '') === String(uid || '')
  && !['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'koreksiOwner', 'balasan', 'tungguIzin'].some((k) => k in d);
/** Umur nota (ms) dari id barisnya: id = jam saat nota dibuat (w.idUnik = Date.now() + pecahan). */
export const umurNota = (id, kini) => (kini || new Date(Date.now())).getTime() - Math.floor(Number(id) || 0);
export const HAK_FOTO_NOTA = 'hakFotoNota';
export const JAGA_KOLOM = ['id', 'tanggal', 'jam', 'pada', 'nama', 'peran', 'orangId', 'oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi', 'diubahOleh', 'diubahOlehUid', 'diubahPerangkat', 'diubahPada'];
export const BUKTI_KOLOM = ['id', 'tugasId', 'tanggal', 'jam', 'jenis', 'base64', 'byte', 'lebar', 'tinggi', 'oleh', 'olehUid', 'operatorId', 'perangkat', 'lokasi', 'diubahOleh', 'diubahOlehUid', 'diubahPerangkat', 'diubahPada'];
const KEPUTUSAN_USUL = ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'balasan', 'koreksiOwner', 'dipakai'];
export const usulTabletSah = (d, uid) => !!d && USUL_TABLET.indexOf(d.tindakan) >= 0 && d.status === 'menunggu' && String(d.mintaUid || '') === String(uid || '') && typeof d.teks === 'string'
  && d.teks.length > 0 && d.teks.length <= 500 && !KEPUTUSAN_USUL.some((k) => k in d);
export function jagaSah(d) {
  if (!d || typeof d !== 'object' || Object.keys(d).some((k) => JAGA_KOLOM.indexOf(k) < 0)) return false;
  return typeof d.id === 'string' && d.id.length > 0 && /^\d{4}-\d{2}-\d{2}$/.test(String(d.tanggal || '')) && /^\d{2}:\d{2}$/.test(String(d.jam || '')) && typeof d.nama === 'string' && d.nama.length > 0 && d.nama.length <= 40
    && PERAN_BUKAN_OWNER.indexOf(peranKanon(d.peran)) >= 0;   // v32: absen lama berperan ben di antrean & absen berperan penjagaLaci sama-sama diterima server
}
export function buktiSah(d) {
  if (!d || typeof d !== 'object' || Object.keys(d).some((k) => BUKTI_KOLOM.indexOf(k) < 0)) return false;
  return typeof d.id === 'string' && d.id.length > 0 && typeof d.tugasId === 'string' && d.tugasId.length > 0 && d.tugasId.length <= 40 && /^image\/(jpeg|png|webp)$/.test(String(d.jenis || ''))
    && typeof d.base64 === 'string' && d.base64.length > 0 && d.base64.length <= 960000;
}
/** Akun ini boleh memotret nota kedatangan (rules v26): owner, atau akun staf aktif berperan FOTO_STAF. */
export const bolehFotoNota = (akun) => !!akun && (akun.jenis === 'owner' || (bisaBekerja(akun) && akun.jenis !== 'owner' && FOTO_STAF.indexOf(peranKanon(akun.peran)) >= 0));
export function periksaKiriman(akun, dokumen, hapus, hakPeran, kini) {
  if (!akun) return { tolak: 'Belum masuk' };
  if (akun.jenis === 'owner') return { accessCall: 0 };
  if (!bisaBekerja(akun)) return { tolak: akun.kalimat || 'Akun ini belum bisa mencatat' };
  const P = peranKanon(akun.peran); const hak = hakPeran || {};
  const tolakTindakan = (t) => { const h = hak[t] || 'tidak'; return h === 'tidak' ? 'Peran ' + namaPeran(P) + ' tidak boleh ' + (NAMA_TINDAKAN[t] || t) : KALIMAT_MINTA_OWNER; };
  const D = dokumen || []; const H = hapus || []; const BT = hak.batasStaf || {};
  // rules v34: batal nota dalam batas — penjualan yang SUDAH ada ditandai dibatalkan (bentuknya diperiksa di bawah); hapus hanya kantong pemakaian nota itu
  const batal = D.filter((x) => x.ada && x.koleksi === 'penjualan');
  if (H.length) { const milikNota = (x) => batal.some((p) => Number(x.id) === Number(p.data.id) + 1);
    if (!batal.length || H.some((x) => STAF_HAPUS_KANTONG.indexOf(x.koleksi) < 0 || !milikNota(x) || !x.lama || x.lama.tipe !== 'pakai' || String(x.lama.olehUid || '') !== String(akun.uid || ''))) return { tolak: tolakTindakan('hapus') }; }
  if (!D.length) return { tolak: 'Tidak ada yang dikirim' };
  if (D.filter((x) => !x.ada && STAF_UANG_BATAS.indexOf(x.koleksi) >= 0).length > 1) return { tolak: 'Uang laci dicatat satu per satu' };   // jumlah sehari dinilai per kiriman
  // tiap dokumen & tiap hapus memeriksa aksesAkun sekali + satu baris jejak kiriman (peta §7); rules v34: uang dalam batas, baris nota batal & kantongnya + setelan batasnya
  const accessCall = D.length + H.length * 2 + 1 + batal.length + D.filter((x) => !x.ada && STAF_UANG_BATAS.indexOf(x.koleksi) >= 0).length;
  if (accessCall > BATAS_KIRIM_STAF) return { tolak: 'Kiriman ini terlalu besar untuk satu kali kirim (' + D.length + ' catatan, batas ' + (BATAS_KIRIM_STAF - 1) + ') — ' + (batal.length ? 'minta owner yang membatalkannya' : D.some((x) => x.koleksi === 'penjualan') ? 'pecah jadi dua nota' : 'catat dalam dua kali') };
  for (const x of D) {
    const d = x.data || {};
    if (!x.ada) {
      // rules v34: uang laci / kasbon DALAM BATAS owner — berpasangan dengan persetujuan 'disetujui' + dalamBatas di kiriman yang sama, nominal sama
      if (STAF_UANG_BATAS.indexOf(x.koleksi) >= 0) {
        const m = D.find((y) => !y.ada && y.koleksi === 'persetujuan' && y.data && String(y.data.id) === String(d.dariPersetujuan || '')); const kas = x.koleksi === 'kasbonMutasi';
        if (PERAN_BUKAN_OWNER.indexOf(P) < 0 || (hak.uangKeluar || 'tidak') === 'tidak' || !uangBatasSah(x.koleksi, d, BT) || !m || m.data.dalamBatas !== true || m.data.nominal !== d.nominal || (m.data.jenis === 'kasbon') !== kas) return { tolak: tolakTindakan('uangKeluar') };
        const sudah = typeof BT.sudah === 'function' ? Number(BT.sudah(m.data.jenis, d.namaPegawai || '', String(d.tanggal || ''))) || 0 : 0;
        if (sudah + d.nominal > (Number(kas ? BT.kasbon : BT.sehari) || 0)) return { tolak: 'Lewat batas hari ini — tanya owner dulu, uangnya jangan diambil' };
        continue;
      }
      const boleh = BUAT_STAF[x.koleksi] || [];
      if (boleh.indexOf(P) < 0) return { tolak: tolakTindakan(TINDAKAN_DARI[x.koleksi] || 'koreksi') };
      if (x.koleksi === 'penjualan') {
        if (d.dibatalkan || d.dikoreksiOleh) return { tolak: tolakTindakan('koreksi') };
        if (String(d.caraBayar || '').toLowerCase() === 'kredit' && KREDIT_STAF.indexOf(P) < 0) return { tolak: tolakTindakan('jualBon') };
        // 39b no. 9: tanda "kredit dibuka sekali oleh owner" (KR1 dilewati) hanya ditulis owner
        if (d.kreditDibukaOwner) return { tolak: KALIMAT_MINTA_OWNER };
        // tinjauan no. 22: tanda PENGGANTI RETUR (nota Rp0, barang keluar tanpa uang) = retur & tukar → owner saja (peta hak §2)
        if (d.penggantiRetur) return { tolak: KALIMAT_MINTA_OWNER };
      }
      // rules v33 (owner 19 Des 2026): retur nota bon memotong bon — mutasi tipe 'retur' yang menunjuk returnya, nominal > 0, Penjaga laci (stafReturBon)
      if (x.koleksi === 'piutangMutasi' && d.tipe !== 'bayar' && !(d.tipe === 'retur' && BUAT_STAF.retur.indexOf(P) >= 0 && returBonSah(d))) return { tolak: tolakTindakan('koreksi') };
      // rules v33: retur dari tablet hanya yang MENUNJUK NOTA (stafBuatRetur); retur tanpa nota (nominal diketik) & tanda pengganti tukar yatim = owner
      if (x.koleksi === 'retur' && !returStafSah(d)) return { tolak: d.tanpaNota ? 'Retur tanpa nota dicatat owner — kirim pesan ke owner: nama pembeli, barang, berapa, alasannya' : KALIMAT_MINTA_OWNER };
      // rules v33: karantina dari tablet hanya bentuk asal retur yang belum diputuskan (stafKarantinaRetur)
      if (x.koleksi === 'karantina' && !(d.asalRetur === true && d.statusTindakan === 'belum_diputuskan')) return { tolak: tolakTindakan('retur') };
      // rules v19 (paket KPI laba, owner 24 Nov 2026): cek gudang dari tablet — kolom isi = SS_CEK_KOLOM (+ atribusi), cek = peta lima hal bernilai benar/salah,
      // catatan ≤ 160 huruf, tanggal YYYY-MM-DD (stafCekGudang). Selain bentuk itu pasti ditolak server — tidak dikirim.
      if (x.koleksi === 'cekGudang' && !cekGudangSah(d)) return { tolak: 'Bentuk catatan cek gudang tidak sah — isi ulang lembarnya' };
      // rules v22 (owner 26 Nov 2026): tanda kalender kepatuhan dari tablet — butir & putaran berbentuk tetap, catatan ≤ 160 huruf (stafCekPatuh)
      if (x.koleksi === 'kepatuhanCek' && !cekPatuhSah(d)) return { tolak: 'Bentuk tanda kalender kepatuhan tidak sah — buka lagi butirnya' };
      // rules v23 (owner 26 Nov 2026): titipan & barang diambil dari tablet — jenis titip|ambil, isi 1–20 baris, catatan ≤ 160 huruf (stafAmbilBarang)
      if (x.koleksi === 'ambilBarang' && !ambilBarangSah(d)) return { tolak: 'Bentuk catatan titipan / ambil barang tidak sah — buka lagi lembarnya' };
      // rules v31 (owner 16 Des 2026): ringkasan cek bon dari tablet — bentuk ringkasan saja (stafCekBon)
      if (x.koleksi === 'bonPublik' && !cekBonSah(d)) return { tolak: 'Bentuk ringkasan cek bon tidak sah — muat ulang aplikasi' };
      // rules v25 (paket P6, owner 27 Nov 2026): centang rutin dari tablet / HP staf — butir & putaran berbentuk tetap, catatan ≤ 160 huruf (stafCekRutin)
      if (x.koleksi === 'rutinCek' && !cekRutinSah(d)) return { tolak: 'Bentuk centang rutin tidak sah — buka lagi daftarnya' };
      // rules v26 (paket P8, owner 27 Nov 2026): tanda foto nota kedatangan dari tablet — idBon = id kedatangan, jenis bon|tunai, kolom dibatasi (stafTandaFoto)
      if (x.koleksi === 'fotoTanda' && !tandaFotoSah(d)) return { tolak: 'Bentuk tanda foto tidak sah — foto ulang notanya' };
      // rules v27: absen jaga & foto bukti dari tablet — bentuk dicek di sini supaya kiriman yang pasti ditolak server tidak dikirim
      if (x.koleksi === 'jagaLog' && !jagaSah(d)) return { tolak: 'Bentuk absen jaga tidak sah' };
      if (x.koleksi === 'fotoBukti' && !buktiSah(d)) return { tolak: 'Bentuk foto bukti tidak sah — foto ulang' };
      // rules v30 (belah kemasan, owner 10 Des 2026): kantong lama yang KEMBALI dari adukan bongkar kemasan — tipe 'kembali', jumlah bulat 1..100, hargaTotal ≥ 0
      // (stafKembali); tipe lain selain pemakaian tetap owner (beli = uang keluar)
      // (hanya buku kantong KEMASAN — tinjauan 10 Des: buku literan paper bag / karung bekas tidak dibuka untuk staf; 'kembali' di sana = tipe lain → owner)
      if (x.koleksi === 'stokBahanKemasan' && d.tipe === KEMBALI_TIPE_STAF) { if (!kembaliSah(d)) return { tolak: 'Bentuk catatan kantong kembali tidak sah — susun ulang adukannya' }; }
      // rules v30-2 (owner 15 Des 2026): karung bekas yang lahir dari adukan / kembali dari kemasan yang dibongkar — buku karung bekas saja (stafKembaliKB)
      else if (x.koleksi === 'stokBahanLiteran' && d.tipe === KEMBALI_TIPE_STAF) { if (!kembaliSahKB(d)) return { tolak: 'Bentuk catatan karung bekas kembali tidak sah — susun ulang adukannya' }; }
      else if ((x.koleksi === 'stokBahanLiteran' || x.koleksi === 'stokBahanKemasan') && d.tipe !== 'pakai') return { tolak: tolakTindakan('hargaBeli') };
      // rules v5 (putaran 39): karyawan menulis wadahLiteran hanya takar / karung / karungIsi / cek (aturan wadah & titik samakan isi = owner), batchMasuk hanya batch LAHIR BUKU 0 kg
      if (x.koleksi === 'wadahLiteran' && TIPE_WADAH_STAF.indexOf(String(d.tipe || '')) < 0) return { tolak: tolakTindakan('atur') };
      if (x.koleksi === 'batchMasuk' && !batchLahir(d) && !(P === 'penjagaLaci' && batchTablet(d) && (hak.kedatangan || 'tidak') === 'sendiri')) return { tolak: tolakTindakan('kedatangan') };
      // rules v10 (B3, owner 18 Nov 2026): surat jalan baru buatan Ben — status 'berangkat', tanpa kolom keputusan (stafBuatSJ)
      if (x.koleksi === 'suratJalan' && (d.status !== 'berangkat' || KOLOM_BUKAN_SJ_BARU.some((k) => k in d))) return { tolak: tolakTindakan('antar') };
      // rules v11 (B4, owner 18 Nov 2026): pesanan baru buatan Ben — 'dipesan', belum bernota, tanpa kolom batal (stafBuatPesanan)
      if (x.koleksi === 'pesanan' && (d.status !== 'dipesan' || (d.trxIdJual !== undefined && d.trxIdJual !== null) || KOLOM_BUKAN_PESANAN_BARU.some((k) => k in d))) return { tolak: tolakTindakan('pesanan') };
      // B4: mengembalikan uang muka (pembayaran bernilai minus) = uang keluar dari laci → owner
      if (x.koleksi === 'piutangMutasi' && (Number(d.nominal) || 0) < 0) return { tolak: KALIMAT_MINTA_OWNER };
      // owner 7 Okt (JS2-C): permintaan nego ke owner — hanya bentuk "menunggu" bertindakan nego, tanpa keputusan, dari peran yang kisinya bukan "tidak boleh".
      // rules v7 (stafMintaNego) menegakkan bentuk yang SAMA: tindakan 'nego', status 'menunggu', negoUid = olehUid = uid penulis, tanpa diputusPada /
      // diputusTanggal / diputusJam / alasanTolak. tinjauan 7 Okt: persetujuannya dicocokkan ke negoUid (ngSetujuUntuk)
      // rules v8 (B1, owner 16 Nov 2026): USUL harga pelanggan usaha — bentuk "menunggu" bertindakan hargaPelanggan atas nama sendiri (usulUid), tanpa kolom keputusan,
      // dari peran yang kisinya bukan "tidak boleh" (stafUsulHarga). Isi ubahannya tidak diikat rules — owner melihat kalimat yang dihitung ulang sebelum menyetujui.
      if (x.koleksi === 'persetujuan' && d.tindakan === 'hargaPelanggan') { if (d.status !== 'menunggu' || Object.keys(d).some((k) => ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak'].indexOf(k) >= 0) || (hak.hargaPelanggan || 'tidak') === 'tidak' || String(d.usulUid || '') !== String(akun.uid || '')) return { tolak: tolakTindakan('hargaPelanggan') }; continue; }
      // rules v9 (B2, owner 17 Nov 2026): permintaan persetujuan BON saat batas kredit terlewati — bentuk "menunggu" bertindakan kredit atas nama sendiri
      // (mintaUid), tanpa kolom keputusan, hanya peran yang boleh bon (KREDIT_STAF = stafMintaKredit(['ben'])) dan kisi jualBon bukan "tidak boleh"
      if (x.koleksi === 'persetujuan' && d.tindakan === 'kredit') { if (d.status !== 'menunggu' || ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak'].some((k) => k in d) || KREDIT_STAF.indexOf(P) < 0 || (hak.jualBon || 'tidak') === 'tidak' || String(d.mintaUid || '') !== String(akun.uid || '')) return { tolak: tolakTindakan('jualBon') }; continue; }
      // rules v13 (owner 21 Nov 2026): TITIPAN uang keluar dari tablet — bentuk "menunggu" bertindakan uangKeluar atas nama sendiri (mintaUid), jenis
      // toko/karyawan/kasbon, nominal bulat > 0, tanpa kolom keputusan / betulan owner, dari peran yang kisi uangKeluar-nya bukan "tidak boleh" (stafMintaKeluar).
      // Uangnya ditulis OWNER saat menyetujui (titipan-logika tpSusunPutus) — akun tablet tidak pernah menulis dokumen uang.
      // rules v34: yang dalam batas = 'disetujui' + dalamBatas, WAJIB berpasangan dengan dokumen uangnya (diperiksa di atas)
      if (x.koleksi === 'persetujuan' && d.tindakan === 'uangKeluar' && d.dalamBatas === true) { if (!mintaBatasSah(d, akun.uid) || D.filter((y) => !y.ada && STAF_UANG_BATAS.indexOf(y.koleksi) >= 0 && y.data && String(y.data.dariPersetujuan) === String(d.id)).length !== 1) return { tolak: tolakTindakan('uangKeluar') }; continue; }
      if (x.koleksi === 'persetujuan' && d.tindakan === 'uangKeluar') { const n = d.nominal; if (d.status !== 'menunggu' || ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'koreksiOwner', 'balasan'].some((k) => k in d) || JENIS_TITIPAN.indexOf(d.jenis) < 0 || !(typeof n === 'number' && Number.isInteger(n) && n > 0) || (hak.uangKeluar || 'tidak') === 'tidak' || String(d.mintaUid || '') !== String(akun.uid || '')
        || (d.jenis === 'bongkar' && !(typeof d.batchId === 'string' && d.batchId.length > 0)) || (d.jenis === 'bayarBon' && !(typeof d.pemasok === 'string' && d.pemasok.length > 0 && d.pemasok.length <= 60))) return { tolak: tolakTindakan('uangKeluar') }; continue; }
      // rules v15: KABAR barang masuk untuk owner — bentuk "menunggu" bertindakan barangMasuk atas nama sendiri, menunjuk kedatangannya, tanpa keputusan (stafKabarMasuk)
      if (x.koleksi === 'persetujuan' && d.tindakan === 'barangMasuk') { if (P !== 'penjagaLaci' || d.status !== 'menunggu' || ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'balasan'].some((k) => k in d) || !(typeof d.batchId === 'string' && d.batchId.length > 0) || String(d.mintaUid || '') !== String(akun.uid || '')) return { tolak: tolakTindakan('kedatangan') }; continue; }
      // rules v16: HITUNGAN LACI untuk tutup hari — Penjaga laci saja, kisi hitungLaci bukan "tidak boleh" (stafHitungLaci); harinya ditutup owner
      if (x.koleksi === 'persetujuan' && d.tindakan === 'hitungLaci') { if (P !== 'penjagaLaci' || (hak.hitungLaci || 'tidak') === 'tidak' || !hitungLaciSah(d, akun.uid)) return { tolak: tolakTindakan('hitungLaci') }; continue; }
      // rules v21: USUL harga tawaran / acuan (banding pemasok) — Penjaga laci saja (stafUsulBanding); catatannya ditulis owner saat menyetujui
      if (x.koleksi === 'persetujuan' && d.tindakan === 'hargaBanding') { if (P !== 'penjagaLaci' || !usulBandingSah(d, akun.uid)) return { tolak: 'Usul harga tawaran / acuan hanya dari Penjaga laci, atas nama orang yang jaga, harga per kg Rp1.000–Rp100.000' }; continue; }
      // rules v27: USUL dari tablet (harga jual, daftar belanja, kabar toko, tugas selesai) — atas nama sendiri, "menunggu", teks 1–500 (stafUsulTablet)
      if (x.koleksi === 'persetujuan' && USUL_TABLET.indexOf(d.tindakan) >= 0) { if (!usulTabletSah(d, akun.uid)) return { tolak: 'Usul dari tablet harus atas nama orang yang jaga, menunggu owner, dengan kalimat 1–500 huruf' }; continue; }
      // rules v13: PESAN untuk owner — bentuk "menunggu" bertindakan pesan atas nama sendiri, teks 1–500 huruf, tanpa keputusan / balasan (stafKirimPesan)
      if (x.koleksi === 'persetujuan' && d.tindakan === 'pesan') { if (d.status !== 'menunggu' || ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak', 'balasan'].some((k) => k in d) || typeof d.teks !== 'string' || !d.teks.length || d.teks.length > 500 || String(d.mintaUid || '') !== String(akun.uid || '')) return { tolak: 'Pesan untuk owner harus berisi 1–500 huruf, atas nama orang yang jaga' }; continue; }
      if (x.koleksi === 'persetujuan' && (d.tindakan !== 'nego' || d.status !== 'menunggu' || ['diputusPada', 'diputusTanggal', 'diputusJam', 'alasanTolak'].some((k) => k in d) || (hak.nego || 'tidak') === 'tidak' || String(d.negoUid || '') !== String(akun.uid || ''))) return { tolak: tolakTindakan('nego') };
    } else {
      // rules v34: batal nota buatan akun ini sendiri, dalam menit yang disetel owner (stafBatalNota)
      if (x.koleksi === 'penjualan') {
        const l = x.lama || {}; const menit = Number(BT.batalMenit) || 0; const umur = umurNota(l.id, kini); const kolom = {}; Object.keys(l).concat(Object.keys(d)).forEach((kk) => { kolom[kk] = true; });
        if (P !== 'penjagaLaci' || (hak.koreksi || 'tidak') === 'tidak') return { tolak: tolakTindakan('koreksi') };
        if (!(menit > 0) || umur > menit * 60000) return { tolak: menit > 0 ? 'Nota ini sudah lewat ' + menit + ' menit — minta owner yang membatalkannya' : tolakTindakan('koreksi') };
        if (String(l.olehUid || '') !== String(akun.uid || '') || l.dibatalkan || l.dikoreksiOleh || ['tunai', 'qris'].indexOf(String(l.caraBayar || '').toLowerCase()) < 0 || d.dibatalkan !== true || typeof d.alasanKoreksi !== 'string' || !d.alasanKoreksi || d.alasanKoreksi.length > 200
          || Object.keys(kolom).some((kk) => JSON.stringify(l[kk]) !== JSON.stringify(d[kk]) && KOLOM_BATAL_NOTA.indexOf(kk) < 0)) return { tolak: tolakTindakan('koreksi') };
        continue;
      }
      const u = UBAH_STAF[x.koleksi]; if (!u || u.peran.indexOf(P) < 0) return { tolak: tolakTindakan(TINDAKAN_DARI[x.koleksi] || 'koreksi') };
      const lama = x.lama || {}; const kunci = {}; Object.keys(lama).concat(Object.keys(d)).forEach((kk) => { kunci[kk] = true; });
      const berubah = Object.keys(kunci).filter((kk) => JSON.stringify(lama[kk]) !== JSON.stringify(d[kk]));
      const liar = berubah.filter((kk) => u.kolom.indexOf(kk) < 0); if (liar.length) return { tolak: tolakTindakan('koreksi') };
      // rules v31: ringkasan cek bon diperbarui tablet — bentuk yang sama, dan halaman seseorang tidak dialihkan ke orang lain (kunci tetap)
      if (x.koleksi === 'bonPublik') { if (!cekBonSah(d) || String(lama.kunci || '') !== String(d.kunci || '')) return { tolak: 'Bentuk ringkasan cek bon tidak sah — muat ulang aplikasi' }; continue; }
      // pesanan: jadi nota (ben & karyawan, kolom KOLOM_JADI_NOTA — stafUbahPesanan) · B4 rules v11: Ben mengubah / mengantar / membatalkan pesanan yang belum
      // tuntas (kolom KOLOM_ATUR_PESANAN, status dipesan / diantar / batal — stafAturPesanan)
      if (x.koleksi === 'pesanan') {
        if (['dibayar', 'batal'].indexOf(String(lama.status || '')) >= 0) return { tolak: tolakTindakan('koreksi') };
        if (d.status === 'dibayar') { if (berubah.some((kk) => KOLOM_JADI_NOTA.concat(KOLOM_ATRIBUSI_UBAH).indexOf(kk) < 0)) return { tolak: tolakTindakan('koreksi') }; }
        else if (BUAT_STAF.pesanan.indexOf(P) < 0 || ['dipesan', 'diantar', 'batal'].indexOf(String(d.status || '')) < 0 || berubah.some((kk) => KOLOM_ATUR_PESANAN.concat(KOLOM_ATRIBUSI_UBAH).indexOf(kk) < 0)) return { tolak: tolakTindakan('pesanan') };
      }
      // rules v24 (paket tanggal janji): janji datang pesanan ke pemasok yang MASIH MENUNGGU — Penjaga laci saja, bentuk tanggal & riwayat (stafJanjiPemasok)
      if (x.koleksi === 'pesananPemasok' && (P !== 'penjagaLaci' || String(lama.status || '') !== 'menunggu' || !janjiPemasokSah(d))) return { tolak: tolakTindakan('kedatangan') };
      // rules v10 (B3): surat jalan yang masih di jalan → diterima / gagal antar (stafTandaiSJ); batal = owner
      if (x.koleksi === 'suratJalan' && (String(lama.status || '') !== 'berangkat' || ['diterima', 'gagal'].indexOf(String(d.status || '')) < 0)) return { tolak: tolakTindakan('terimaAntar') };
    }
  }
  // audit 39b no. 22: kisi SS2 DITEGAKKAN di sini (dulu hak hanya memilih kalimat; yang menahan cuma 4 tombol). Tiap tindakan kiriman ini wajib "boleh sendiri"
  // di kisi peran DAN dibuka server (SERVER_BUKA); nego tidak pernah dibuka untuk bukan-owner. Kisi yang diputar owner belum ditegakkan rules (tanpa get()).
  for (const t of tindakanKiriman(D, hak.jatahNego, hak.karungGratis)) { if (hak[t] !== 'sendiri' || (SERVER_BUKA[t] || []).indexOf(P) < 0) return { tolak: tolakTindakan(t) }; }
  // putaran 25: hanya bulan berjalan / bulan lalu dalam masa tenggang minimal (rules tglStaf(), tanpa get()); dinilai SESUDAH hak, supaya kalimat hak tetap yang tampil
  const lewat = kpNilaiKiriman(D.map((x) => ({ koleksi: x.koleksi, data: x.data, lama: x.lama })), null, kini || new Date(Date.now())).lewatTenggang;
  if (lewat.length) return { tolak: 'Catatan bertanggal ' + kpNamaBulan(lewat[0].bulan) + ' sudah lewat masa tenggang — hanya owner yang bisa mencatatnya sekarang' };
  return { accessCall };
}

/** SATU baris jejak per kiriman bukan-owner (owner poin 1-B): memuat daftar SEMUA dokumen di kiriman itu. */
export function jejakKiriman(akun, dokumen, konteks, hapus) {
  // rules v34: batal nota dari staf — baris nota bertanda batal dan kantong yang dicabut ikut disebut di jejak
  const k = konteks || {}; const daftar = (dokumen || []).map((x) => ({ koleksi: x.koleksi, id: String(x.data.id), ringkas: (x.data.dibatalkan ? 'BATAL ' : '') + ringkasDok(x.data) }))
    .concat((hapus || []).map((x) => ({ koleksi: x.koleksi, id: String(x.id), ringkas: 'dicabut bersama nota yang dibatalkan' })));
  return { id: k.idJejak, pada: k.kini, aksi: 'kirim', koleksi: daftar.length === 1 ? daftar[0].koleksi : '(kiriman)', idDok: daftar.length ? daftar[0].id : '', oleh: akun.nama, olehUid: akun.uid,
    perangkat: k.perangkat, ringkas: daftar.length + ' catatan: ' + daftar.map((d) => d.koleksi + (d.ringkas ? ' ' + d.ringkas : '')).join(' | ').slice(0, 300), dokumen: daftar,
    // owner 22 Nov 2026 (sidik jari Tahap A): kiriman selama orang itu masuk lewat jari bertanda — terlihat di Jejak pencatat (rules stafJejak tanpa daftar kolom)
    ...(akun.lewat ? { lewat: String(akun.lewat) } : {}) };
}
