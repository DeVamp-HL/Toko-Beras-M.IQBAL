// Daftar koleksi Firestore yang dibaca sistem baru — SATU tabel, tanpa impor.
// `urut` = kolom pengurut (terbaru dulu), sama dengan pasangSinkronisasi() di index.html.
// `cache` = nama cache di toko.js yang diisi koleksi itu.
// `kelas` (hemat baca, owner 7 Okt 2026 — siap 2027): tanpa kelas = koleksi HEMAT (saklar nyala: simpanan perangkat + ubahan bercap capServer + batu nisan);
// 'tetap' = selalu didengar penuh dari server (kecil / ditulis tanpa cap: setelan, berita acara tutup buku, denyut, akun, pesanan yang diubah staf);
// 'jejak' = logAktivitas (berbatas `batas` baris terbaru, tidak bercap). baru/js/data/hemat-baca.js membaca kolom ini; saklar mati = kolom ini tidak dipakai.
export const KOLEKSI = [
  { nama: 'batchMasuk',          urut: 'id',    cache: 'batch' },
  { nama: 'biayaBulanan',        urut: 'bulan', cache: 'bulanan' },
  { nama: 'penjualan',           urut: 'id',    cache: 'penjualan' },
  { nama: 'produksiKemasan',     urut: 'id',    cache: 'produksi' },
  { nama: 'retur',               urut: 'id',    cache: 'retur' },
  { nama: 'karantina',           urut: 'id',    cache: 'karantina' },
  { nama: 'pengeluaranHarian',   urut: 'id',    cache: 'harian' },
  { nama: 'stokBahanKemasan',    urut: 'id',    cache: 'bahanKemasan' },
  { nama: 'stokBahanLiteran',    urut: 'id',    cache: 'bahanLiteran' },
  { nama: 'katalogHargaLiteran', urut: 'merk',  cache: 'hargaLiteran' },
  { nama: 'katalogHargaKemasan', urut: 'id',    cache: 'hargaKemasan' },
  { nama: 'katalogHargaKarung',  urut: 'merk',  cache: 'hargaKarung' },
  { nama: 'piutangMutasi',       urut: 'id',    cache: 'piutang' },
  { nama: 'kasbonMutasi',        urut: 'id',    cache: 'kasbon' },
  { nama: 'penyesuaianStok',     urut: 'id',    cache: 'penyesuaian' },
  { nama: 'tutupHari',           urut: 'id',    cache: 'tutup' },
  { nama: 'pelangganCatatan',    urut: 'id',    cache: 'pelangganCat' },
  { nama: 'pesanan',             urut: 'id',    cache: 'pesanan', kelas: 'tetap' },
  { nama: 'setoranKas',          urut: 'id',    cache: 'setoran' },
  { nama: 'penyesuaianKemasan',  urut: 'id',    cache: 'penyKemasan' },
  { nama: 'amplopLaba',          urut: 'id',    cache: 'amplop' },
  { nama: 'modalOwner',          urut: 'id',    cache: 'modal' },
  { nama: 'utangOwnerMutasi',    urut: 'id',    cache: 'utangOwner' },
  { nama: 'tembusanStok',        urut: 'id',    cache: 'tembusan' },
  { nama: 'utangPemasokMutasi',  urut: 'id',    cache: 'utangPemasok' },
  { nama: 'thrPelanggan',        urut: 'id',    cache: 'thr' },
  { nama: 'pemasokCatatan',      urut: 'id',    cache: 'pemasokCat' },
  // KOLEKSI BARU milik sistem baru (19 Sep 2026) — sistem lama tidak mengenalnya dan cadangan sistem lama TIDAK memuatnya.
  // Isinya catatan wadah literan: samakan isi, TAKAR isi ulang (dengan merek asalnya), karung yang dibuka di belakang wadah, dan aturan
  // owner (posisi, campuran, angka). ALAT UKUR kapan harus isi ulang, BUKAN pencatatan stok/uang (stok literan tetap dipotong dari
  // kolam merek saat TERJUAL). Aturan Firestore: jatuh ke aturan umum "owner saja".
  { nama: 'wadahLiteran',        urut: 'id',    cache: 'wadah' },
  // KOLEKSI BARU sistem baru (23 Sep 2026): angka kebijakan owner untuk pencatatan stok (id tetap, mis. 'catatStok') dan jejak kedatangan
  // yang dihapus (beralasan). Sistem lama tidak membacanya; aturan Firestore jatuh ke "owner saja".
  { nama: 'aturanToko',          urut: 'id',    cache: 'aturan', kelas: 'tetap' },
  { nama: 'bukuHapus',           urut: 'id',    cache: 'bukuHapus' },
  { nama: 'tagihPelanggan',      urut: 'id',    cache: 'tagih' },       // tagihan bon lewat WhatsApp + janji bayar (putaran 13)
  { nama: 'pelangganTitip',      urut: 'id',    cache: 'titip' },       // yang datang bukan orangnya (benang merah)
  // Putaran 14 (23 Sep 2026) — layar MENU & SISTEM:
  //  perangkatStatus = denyut tiap perangkat (koleksi sistem lama; sistem baru ikut menulis denyutnya sendiri, `aplikasi: 'baru'`).
  //  logAktivitas    = jejak siapa menulis apa (koleksi sistem lama); DIBACA TERBATAS `batas` baris terbaru — bukan seluruh koleksi.
  //  cadanganCatatan, pengingat, persetujuan, pindahStok = koleksi BARU sistem baru (aturan Firestore jatuh ke "owner saja").
  { nama: 'perangkatStatus',     urut: 'pada',  cache: 'perangkat', kelas: 'tetap' },
  { nama: 'logAktivitas',        urut: 'pada',  cache: 'log', batas: 150, kelas: 'jejak' },
  { nama: 'cadanganCatatan',     urut: 'id',    cache: 'cadangan' },     // tiap cadangan berkas yang diunduh dari sistem baru
  { nama: 'pengingat',           urut: 'id',    cache: 'pengingat' },    // keadaan tiap pengingat (selesai / ditunda / WA hari ini)
  { nama: 'persetujuan',         urut: 'id',    cache: 'persetujuan' },  // permintaan "minta owner" dari tablet/Mac + keputusannya
  { nama: 'pindahStok',          urut: 'id',    cache: 'pindahStok' },   // pindah stok antarlokasi: dua catatan (keluar & masuk)
  // Putaran 15 (23 Sep 2026) — wadah DIJUAL & struk: hargaWadah = harga jual per lembar tiap jenis wadah (id = jenis, kunci sama dengan
  //  koleksi bahan sistem lama); strukKeluar = tiap struk yang dikirim WA / dicetak. Keduanya koleksi BARU (aturan Firestore: owner saja).
  { nama: 'hargaWadah',          urut: 'id',    cache: 'hargaWadah' },
  { nama: 'strukKeluar',         urut: 'id',    cache: 'strukKeluar' },
  // Putaran 16 (23 Sep 2026) — Stok ST4–ST6: pengaturan = koleksi sistem lama (dokumen tempatSimpan {peta} = peta tempat simpan yang sama dengan index.html);
  //  pindahTempat = catatan pindah tempat; koreksiHpp = jejak koreksi harga kedatangan per nama (Δ nilai rak). Dua terakhir koleksi BARU (owner saja).
  { nama: 'pengaturan',          urut: 'id',    cache: 'pengaturan', kelas: 'tetap' },
  { nama: 'pindahTempat',        urut: 'id',    cache: 'pindahTempat' },
  { nama: 'koreksiHpp',          urut: 'id',    cache: 'koreksiHpp' },
  // Putaran 17 (23 Sep 2026) — HARGA & PEMASOK: hargaPasar = catatan owner harga toko lain per harga (id = kunci merek|satuan); hargaTerbit = tiap kali katalog
  //  diterbitkan (daftar lama → baru); pesananPemasok = pesanan belanja yang dikirim ke pemasok (menunggu datang / batal). Draf harga, "sengaja dibiarkan",
  //  label rak yang belum diganti = dokumen aturanToko (hargaDraf, hargaSengaja, hargaLabel). Semua koleksi BARU (aturan Firestore: owner saja).
  { nama: 'hargaPasar',          urut: 'id',    cache: 'hargaPasar' },
  { nama: 'hargaTerbit',         urut: 'id',    cache: 'hargaTerbit' },
  // pesananPemasok 'tetap' (2 Des 2026): rules v24 stafJanjiPemasok membatasi kolom yang boleh diubah tablet; capServer membuat geser janji tablet ditolak
  { nama: 'pesananPemasok',      urut: 'id',    cache: 'pesananPemasok', kelas: 'tetap' },
  // Putaran 18 (23 Sep 2026) — UANG (K1–K6): pindahUang = uang berpindah tempat (laci · brankas · rekening; biaya admin bank = pengeluaranHarian);
  //  absenKaryawan = hari kerja per orang per bulan (penuh · setengah · tidak masuk); slipUpah = tiap pembayaran upah (rentang hari, potongan kasbon, slip);
  //  tutupBukuAcara = berita acara tutup buku per tahun (langkah, paraf, sebelum/sesudah, status). Semua koleksi BARU (aturan Firestore: owner saja).
  //  Arsip tahun yang ditutup (arsipTahun) SENGAJA TIDAK di daftar ini: isinya ribuan dokumen tahun lalu, dibaca hanya saat "Batalkan tutup buku".
  { nama: 'pindahUang',          urut: 'id',    cache: 'pindahUang' },
  { nama: 'absenKaryawan',       urut: 'id',    cache: 'absen' },
  { nama: 'slipUpah',            urut: 'id',    cache: 'slipUpah' },
  { nama: 'tutupBukuAcara',      urut: 'id',    cache: 'tutupBukuAcara', kelas: 'tetap' },
  // Putaran 19 (23 Sep 2026) — LAPORAN & DOKUMEN: dokumenCetak = tiap dokumen yang keluar bernomor urut (laporan berkop, rekap omzet, bukti, slip, kartu, salinan nota):
  //  nomor, jenis, judul, periode, cara (cetak/pdf/wa), versi kop, DRAF atau final, salinan ke-N untuk nota. Kop & identitas usaha, ragam kop per dokumen, nomor awal,
  //  tarif/batas/tanda-lapor rekap omzet, aset tetap = dokumen aturanToko (identitas, dokumen, rekapOmzet, laporan). Koleksi BARU (aturan Firestore: owner saja).
  { nama: 'dokumenCetak',        urut: 'id',    cache: 'dokumenCetak' },
  // Putaran 23 (24 Sep 2026) — AKUN PER ORANG: aksesAkun/{uid} = peran & aktif tiap akun bukan-owner (ditulis owner; dibaca rules lewat get());
  //  permintaanAkses/{uid} = "minta didaftarkan" dari akun yang belum terdaftar. Hanya OWNER yang mendengarkan kedua koleksi ini;
  //  akun bukan-owner mendengarkan dokumen aksesAkun-nya sendiri saja (firebase.js). Lihat docs/peta-hak-akses.md.
  { nama: 'aksesAkun',           urut: 'id',    cache: 'aksesAkun', kelas: 'tetap' },
  { nama: 'permintaanAkses',     urut: 'pada',  cache: 'permintaanAkses', kelas: 'tetap' },
  // Putaran 24 (24 Sep 2026) — MODUL PAJAK (owner saja): pajakOmzetLuar/{YYYY-MM|sumber} = omzet yang DIKETIK owner (catatan lama sebelum sistem,
  //  usaha lain WP yang sama, usaha pasangan); pajakSetoran = tiap setoran PPh final (masa, tanggal, jumlah, NTPN) + potret omzet & perkiraan saat dicatat.
  //  Profil wajib pajak = field tambahan di aturanToko/rekapOmzet. TIDAK ada NIK, NPWP, atau nomor rekening di dokumen mana pun.
  { nama: 'pajakOmzetLuar',      urut: 'id',    cache: 'pajakOmzetLuar' },
  { nama: 'pajakSetoran',        urut: 'id',    cache: 'pajakSetoran' },
  // B3 (owner 18 Nov 2026) — SURAT JALAN & ANTAR: satu dokumen per surat jalan (nomor, nota, alamat, pengantar, isi tanpa harga, bayar di tempat, status
  //  berangkat → diterima / gagal / batal). Dibuat owner & Ben bersama notanya; pengantar (Ben / karyawan) menandai diterima dengan kolom terbatas (rules v10
  //  stafTandaiSJ) — tanpa cap jam server, jadi 'tetap' seperti pesanan. Foto & tanda tangan penerima (buktiTerima) SENGAJA TIDAK di daftar ini: dibaca saat
  //  surat jalannya dibuka (firebase.js bacaBuktiTerima), tidak ikut baca penuh, cache, maupun cadangan berkas.
  { nama: 'suratJalan',          urut: 'id',    cache: 'suratJalan', kelas: 'tetap' },
  // B4 (owner 18 Nov 2026) — ORDER RUTIN: satu dokumen per jadwal pesanan berulang pelanggan (isi dari katalog, tiap minggu / 2 minggu / bulan, hari kirim).
  //  Bukan uang & bukan stok: jadwal cuma memunculkan PENGINGAT; pesanannya dibuat orang (koleksi pesanan). Owner & Ben membuat dan mengubah (rules v11
  //  stafUbahRutin, kolom terbatas) — tanpa cap jam server, jadi 'tetap' seperti pesanan.
  { nama: 'orderRutin',          urut: 'id',    cache: 'orderRutin', kelas: 'tetap' },
  // Paket S2b (owner 19 Nov 2026) — TANDA KENAL: pasangan kode → sasaran. jenis 'barcode' = barcode kemasan → barang di rak Jual (jalur, kunci, berat);
  //  jenis 'nfc' = nomor seri kartu NFC → pembeli (nama). Catatan TAMBAH-SAJA: memasangkan ulang = dokumen baru, yang terbaru menang (riwayat siapa
  //  memasangkan apa tetap ada). Bukan uang & bukan stok. Didaftarkan dari tablet (rules v12: owner || stafBuat ben/karyawan) — tanpa cap jam server,
  //  jadi 'tetap' seperti pesanan.
  { nama: 'tandaKenal',          urut: 'id',    cache: 'tandaKenal', kelas: 'tetap' },
  // paket KPI laba (owner 24 Nov 2026, butir 14) — CEK GUDANG: satu dokumen per cek mingguan timbangan & gudang (lima hal beres / ada masalah + catatan).
  //  Catatan TAMBAH-SAJA; owner & Penjaga laci (tablet) membuatnya (rules v19: owner || stafCekGudang(ben), kolom dibatasi), ubah & hapus owner. Bukan uang
  //  & bukan stok — tanpa cap jam server, jadi 'tetap' seperti pesanan.
  { nama: 'cekGudang',           urut: 'id',    cache: 'cekGudang', kelas: 'tetap' },
  // owner 26 Nov 2026 (stok minus, label & kepatuhan) — KALENDER KEPATUHAN: satu dokumen per tanda "sudah dikerjakan" satu putaran butir (butir, periode, catatan).
  //  TAMBAH-SAJA; owner & Penjaga laci (tablet) membuatnya (rules v22: owner || stafCekPatuh(ben), kolom dibatasi), ubah & hapus owner. Bukan uang & bukan stok —
  //  tanpa cap jam server, jadi 'tetap' seperti cekGudang.
  { nama: 'kepatuhanCek',        urut: 'id',    cache: 'kepatuhanCek', kelas: 'tetap' },
  // owner 26 Nov 2026 (paket QR kedua, rules v23) — KARCIS AMBIL NANTI: catatan 'titip' (barang nota yang ditinggal di toko: nama, jumlah, satuan per baris) dan
  //  'ambil' (barang yang diserahkan). TAMBAH-SAJA, owner & staf tablet membuatnya (stafAmbilBarang), ubah & hapus owner. Bukan uang & bukan stok (stok & uang
  //  tetap di nota) — berdiri sendiri (tidak menunjuk baris penjualan yang diarsip tutup buku) dan TIDAK diarsip tutup buku (tbDaftarKoleksi), jadi titipan
  //  akhir Desember tetap terbaca sesudah tutup buku. Tanpa cap jam server → 'tetap'.
  { nama: 'ambilBarang',         urut: 'id',    cache: 'ambilBarang', kelas: 'tetap' },
  // paket P6 (owner 27 Nov 2026, A143 — rules v25): centang daftar rutin, tambah-saja dari tablet / HP staf, ditulis tanpa cap jam server → 'tetap' seperti kepatuhanCek.
  { nama: 'rutinCek',            urut: 'id',    cache: 'rutinCek', kelas: 'tetap' },
  // owner 26 Nov 2026 (rules v23) — CEK BON DARI HP: ringkasan bon satu pelanggan bernama kode acak (≥ 20 huruf) yang dibaca halaman bon.html TANPA login.
  //  Didengar & ditulis OWNER saja (list owner; staf tidak memasang pendengarnya — tidak ada di BACA_STAF). Salinan ringkas, bukan data toko.
  { nama: 'bonPublik',           urut: 'id',    cache: 'bonPublik', kelas: 'tetap' },
  // paket P8 (owner 27 Nov 2026, rules v26) — TANDA FOTO: satu dokumen ringan per foto nota / bon (id = id foto; idBon, jenis bon|tunai|kas|saldoAwal, tanggal, byte —
  //  TANPA gambar) supaya Dasbor bisa menghitung kedatangan yang belum berfoto tanpa membaca fotonya. Ditulis bersama fotonya (owner, atau Penjaga laci dari tablet —
  //  stafTandaFoto), dihapus bersama fotonya. Didengar OWNER saja (staf tidak membacanya — tidak ada di BACA_STAF). Tanpa cap jam server → 'tetap'.
  { nama: 'fotoTanda',           urut: 'id',    cache: 'fotoTanda', kelas: 'tetap' },
  // paket P8 (owner 27 Nov 2026, rules v26) — TAUTAN BEKU DASBOR untuk pihak luar: angka Dasbor yang DIBEKUKAN owner (bagian yang dicentang), bernama kode acak
  //  (≥ 20 huruf), dibaca halaman dasbor-publik.html TANPA login sampai jam `sampai` (server menolak sesudahnya). Didengar & ditulis OWNER saja (kelola tautan).
  { nama: 'dasborPublik',        urut: 'id',    cache: 'dasborPublik', kelas: 'tetap' },
  // owner 28 Nov 2026 (rules v27, tablet saat owner pergi) — ABSEN JAGA: satu catatan tiap PIN "Siapa yang jaga?" berhasil (nama, peran, tanggal, jam). Ditulis tablet
  //  (stafJaga), didengar OWNER saja (rekap absen di Uang › Upah; kabar buka / ganti jaga dikirim fungsi server kabarJaga). Tanpa cap jam server → 'tetap'.
  { nama: 'jagaLog',             urut: 'id',    cache: 'jagaLog', kelas: 'tetap' },
  // B16 (owner 4 Des 2026, rules v29) — PENAWARAN HARGA (quotation) per pelanggan usaha: nomor, isi dari katalog, harga pembeli itu DIBEKUKAN saat dibuat,
  //  berlaku sampai, status dibuat → terkirim → diterima | ditolak | batal → jadiPesanan. Bukan uang & bukan stok. OWNER SAJA (baca & tulis): tidak ada di
  //  BACA_STAF / BUAT_STAF (akses.js) — tablet tidak pernah mendengarkannya. Kecil & ditulis tanpa cap jam server → 'tetap'.
  { nama: 'penawaran',           urut: 'id',    cache: 'penawaran', kelas: 'tetap' },
];
