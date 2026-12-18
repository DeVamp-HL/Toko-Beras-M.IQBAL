// Service worker kasir M.IQBAL — kasir kebuka INSTAN di HP lemah & tetap jalan offline.
// v4 (4 Agustus 2026): strategi kasir.html diganti network-first -> CACHE DULU, perbarui
// di belakang layar (stale-while-revalidate). Alasan: di HP kentang + sinyal jelek,
// network-first membuat halaman menunggu jaringan gagal dulu baru buka — bisa belasan
// detik. Sekarang: buka langsung dari cache (<1 detik), versi baru diunduh diam-diam
// untuk pembukaan berikutnya. kasir-darurat-nominal.html ikut di-cache — katup darurat
// justru paling wajib bisa kebuka saat jaringan mati.
// v5 (9 Agustus 2026): kasir dapat kolom nama pembeli (wajib, ketiga cara bayar) dan
// layar UTANG. VERSI dinaikkan supaya perubahan sebesar ini langsung terpasang begitu
// kasir dibuka — kalau tidak, strategi "cache dulu" di bawah menyajikan kasir LAMA satu
// kali dulu, dan kasir sempat menyimpan penjualan tanpa nama pelanggan.
// v6 (9 Agustus 2026): kasir darurat ikut dapat pilihan Tunai/QRIS/Kredit + nama
// pembeli (sebelumnya caraBayar DIPAKU 'Tunai', jadi QRIS/kredit tercatat keliru).
// v7 (9 Agustus 2026): kasir.html jadi alat OWNER — gerbang jam operasional & wajib
// pilih operator dicabut, harga di luar katalog diterima (ditanya barangnya nanti).
// v8 (9 Agustus 2026): nama pembeli tidak lagi wajib untuk Tunai/QRIS — cuma Kredit.
// v9 (9 Agustus 2026): panel tuts nama produk dibuang dari kasir owner.
// v10 (9 Agustus 2026): layar KEMBALIAN — sebut lembar uang yang harus diambil.
// v11 (9 Agustus 2026): kasir darurat mencatat PER BARANG (tombol +), bukan satu total —
// supaya tiap harga bisa dicocokkan ke produk tanpa mengandalkan ingatan penjaga.
// v12 (9 Agustus 2026): tuts harga cepat di kasir darurat — sekali ketuk jadi satu barang.
// v13 (10 Agustus 2026): karung bekas dihitung 1 lembar tiap 65 liter, bukan 1 lembar
// berapa pun liternya.
// v14 (11 Agustus 2026): opsi karung 25 kg dicabut dari Jual Karung Utuh — cuma 50 kg.
// v15 (11 Agustus 2026): layar KEMBALIAN dapat tombol konfirmasi "Sudah saya kasih ke
// pembeli" — statusnya ikut tersimpan ke transaksi supaya bisa dicek lagi kalau pembeli
// belakangan nanya soal kembaliannya.
// v16 (11 Agustus 2026): ejaan caraBayar dibakukan jadi 'QRIS' (kapital) di kasir dan
// kasir darurat. WAJIB naik: dengan cache lama, kasir masih menyimpan 'Qris' walau
// berkasnya sudah diperbarui — terbukti saat pengujian, v15 menyajikan versi lama.
// v17 (12 Agustus 2026): kasir memberi tahu umur harganya sendiri. Kasir MEMBEKUKAN
// harga & HPP dari ringkasan yang di-cache; kalau penyegaran gagal berjam-jam, kasir
// tetap jualan pakai harga lama tanpa ada yang memberi tahu. Sekarang ada bilah yang
// diam selama masih segar dan menyela di atas 6 jam / sehari.
// v18 (12 Agustus 2026): struk digital — sesudah transaksi tersimpan muncul bilah
// "Struk terakhir", ketuk untuk mengirimkannya lewat WhatsApp. Tautannya wa.me tanpa
// nomor tujuan, jadi nomor pembeli tidak perlu diminta apalagi disimpan.
// v19 (13 Agustus 2026): kasir darurat dapat TUTS BERNAMA BARANG — kalau HP punya
// salinan katalog (ringkasan kasir), sekali ketuk = barang + harga + HPP tercatat
// sebagai penjualan lengkap yang tidak perlu dirinci. Ditambah kolom catatan nego
// untuk angka polos. WAJIB naik: dengan cache lama, darurat masih menyimpan
// nominal-tanpa-barang walau berkasnya sudah diperbarui.
// v20 (13 Agustus 2026): SACK 25 hidup lagi + istilah sack. Toko mulai membeli
// sack 25 kg (Angsa, Perahu Layar) dan menjualnya utuh. Kasir & darurat dapat
// tombol SACK25 per merk yang memang punya, harga & HPP dari ringkasan.
// v21 (26 Agustus 2026): kasir darurat — tombol "Lewati" tidak lagi bisa membuat
// antrean menggunung diam-diam. Bilah merah permanen menghitung catatan yang belum
// terkirim, dan layar sandi muncul lagi tiap selesai mencatat selama belum masuk.
// WAJIB naik: tanpa ini HP pegawai tetap menyajikan darurat lama dari cache.
// v22 (26 Agustus 2026): Fase 1 identitas — kasir & darurat menyuntik oleh+perangkat
// ke tiap catatan. WAJIB naik supaya HP lama tidak menyajikan versi tanpa atribusi.
// v23 (5 September 2026): pembulatan KE ATAS Rp500 untuk TUNAI di kasir.html — LCD, layar
// KEMBALIAN, struk WA, dan dokumen yang diantrekan memakai tagihan yang sudah dibulatkan
// (field `pembulatan` menempel ke barang terakhir). WAJIB naik: aturan yang sama masuk
// index.html pada push yang sama; dengan cache lama, kasir.html masih menagih Rp51.750
// sementara layar owner menagih Rp52.000 untuk barang yang sama — dua pintu beda angka,
// persis penyakit yang perubahan ini dibuat untuk menyembuhkan, dan diamnya sempurna.
// v24 (6 September 2026): DENYUT PERANGKAT di KEDUA berkas — kasir-darurat-nominal.html
// (dipegang para penjaga HP sejak pembagian 9 Agu 2026) DAN kasir.html (alat owner) menulis
// perangkatStatus/{id} tiap 5 menit selagi layarnya terlihat, membawa cacah antrean
// tertahan. Yang menentukan adalah berkas DARURAT: itu satu-satunya cara owner tahu DARI
// JAUH bahwa penjualan di HP pegawai berhenti diam-diam. Tanpa ini HP pegawai tidak
// pernah muncul sama sekali di layar Akun & Perangkat — dan memasangnya cuma di
// kasir.html akan memajang HP owner saja sambil diam soal HP yang justru perlu dipantau.
// Denyutnya sengaja DI LUAR antrean (tembak-lalu-lupa, gagal = diam) supaya satu denyut
// yang ditolak tidak pernah membekukan penjualan di belakangnya. WAJIB naik: dengan cache
// lama HP pegawai tetap menjalankan berkas tanpa denyut, jadi di layar owner ia terbaca
// "tidak pernah terhubung" — persis kebalikan dari keadaan sebenarnya, dan diamnya
// sempurna. Kedua berkas sudah ada di FILES, jadi satu kenaikan versi menyegarkan dua-duanya.
// v25 (8 September 2026): PEMBULATAN Rp500 masuk ke kasir-darurat-nominal.html untuk
// baris berharga KATALOG (tuts bernama). Waktu aturan pembulatan lahir 5 Sep, berkas ini
// dilewati dengan alasan "kasir darurat mencatat nominal ketikan" — benar untuk jalur
// angka polos, salah untuk berkasnya, karena tuts bernama (13 Agu) menghasilkan dokumen
// jual berharga katalog yang tidak pernah lewat hargaPas. WAJIB NAIK, dan alasannya sama
// persis dengan v23 di bawah: dengan cache lama, HP para penjaga tetap menjalankan berkas
// TANPA pembulatan sementara layar owner sudah membulatkan — Rp51.750 lawan Rp52.000
// untuk barang yang sama, di dua pintu yang dipakai bersamaan, dan diamnya sempurna.
// Berkas ini sudah ada di FILES, jadi satu kenaikan versi menyegarkannya.
// v26 (26 September 2026, putaran 25b): ANTREAN TIDAK BOLEH MACET. Kedua berkas kasir memilah
// jawaban server jadi tiga: tidak dikenali (401) → layar masuk; DITOLAK ATURAN (403, mis.
// bulannya sudah dikunci owner) → pindah ke daftar "ditolak" di HP itu, tidak diulang, tidak
// dihapus, karcis sesudahnya tetap terkirim; sinyal putus / server sibuk (429, 5xx) → tetap
// antre. Dulu 403 dianggap "belum masuk": layar masuk muncul terus dan SEMUA karcis sesudahnya
// tertahan di HP itu. Versi yang berjalan kini tampil di bilah atas dan dikirim di denyut dari
// SATU konstanta yang sama dengan VERSI di sini (denyut v25 masih berkata 'kasir-v24').
// Dua perubahan cara memasang, supaya HP benar-benar memakai versi ini:
//   1. unduhan saat install memakai cache:'reload' — tanpa itu addAll() bisa menerima salinan
//      LAMA dari cache HTTP peramban (GitHub Pages: 10 menit) dan cache v26 berisi berkas v25;
//   2. halaman kasir menanyakan versi baru tiap 30 menit & tiap layar dinyalakan, lalu memuat
//      ulang dirinya saat senggang begitu versi baru mengambil alih (controllerchange).
// WAJIB naik: daftar periksa kunci bulan di /baru/ menolak mengunci selama ada perangkat kasir
// yang berdenyut 7 hari terakhir dengan versi di bawah kasir-v26.
// v27 (27 September 2026, putaran 25c): katalog kasir (ringkasanKasir) kini diterbitkan /baru/, bukan sistem lama. Kasir
// darurat mengambil katalog juga saat layar HP dinyalakan dan tiap 5 menit selagi terlihat (jadwal yang sama dengan denyut) —
// sampai v26 hanya saat dibuka / sinyal kembali, jadi HP yang aplikasinya terus terbuka menagih harga lama berjam-jam sesudah
// owner mengubah harga. Denyut kasir darurat ikut membawa cap katalog yang dipegang (field `katalog`), supaya Beranda /baru/
// bisa menyebut HP yang masih memegang katalog lama. kasir.html hanya ikut naik versi (satu konstanta). Bentuk nota TIDAK berubah.
// WAJIB naik: dengan cache lama HP penjaga tetap menjalankan berkas yang tidak mengambil katalog sendiri, dan Beranda /baru/
// menyebutnya "masih kasir-v26 — harga baru baru sampai saat aplikasinya dibuka ulang".
// v28 (30 September 2026, audit 39b no. 4): kasir.html mencatat pembayaran bon di buku kecil localStorage (kasir_bayar_bon_v1) — sisa bon di HP
// TETAP turun sesudah dimuat ulang / katalog disegarkan sampai katalog menghitungnya; dulu cuma di memori, sehingga bon yang sama bisa dibayar
// penuh lagi dan sisa bon di sistem jadi minus. Pilih nama dari daftar yang terlihat (bukan nomor urut), lembar bayar menyebut umur daftar sisa.
// Kasir darurat ikut menyimpan waktu server katalog di kunci bersama (satu baris). LABEL_VERSI kedua berkas → 'versi 39b' (label bilah atas WAJIB ikut
// naik bersama VERSI — owner membedakan versi dari situ). Bentuk nota & katalog TIDAK berubah.
// v29 (30 September 2026, audit 39b no. 3): layar utang kasir.html punya pilihan cara bayar sendiri (Tunai/QRIS, bawaan Tunai tiap nama dipilih) —
// dulu pembayaran bon mewarisi tombol cara bayar nota diam-diam (bon tunai tercatat QRIS, atau QRIS tidak bisa dipilih). LABEL 'versi 39b-3'.
// v30 (30 September 2026, audit 39b "cara persis", keputusan owner): katalog /baru/ menyebut id pembayaran bon yang sudah dihitung
// (bayarBonTerhitung) dan awal buku berjalan (bayarBonSejak); buku kecil kasir.html (kini menyimpan tanggal) berhenti mengurangkan TEPAT saat id-nya
// tercantum atau pembayarannya sudah terserap saldo pembuka tutup buku — tanpa daftar itu tetap tebakan waktu server v28.
// LABEL 'versi 39b-4p'.
// v31 (3 Oktober 2026, owner: sistem lama & kasir.html "bumi hanguskan"): kasir.html kini halaman PENGALIH kecil ke baru/ (tanpa script) dan
// manifest-kasir.json + icon-kasir-192/512 dihapus. FILES hanya berkas yang ADA — satu berkas hilang di FILES membuat cache.addAll ditolak, SW baru
// tidak pernah terpasang, dan HP penjaga terjebak di v30 tanpa tanda apa pun. kasir.html TIDAK lagi di FILES maupun HTML_SWR: SW ini tidak
// menyajikannya dari cache, jadi pengalih terbaru dari jaringan yang tampil. Cache v30 (berisi kasir.html lama) terhapus di activate karena
// namanya ≠ VERSI. Kasir darurat hanya ikut naik versi (VERSI_APLIKASI + LABEL_VERSI 'versi 3 Okt'); isi & bentuk nota TIDAK berubah.
// v32 (3 Oktober 2026, owner: "CSP kasir darurat"): kasir darurat memasang CSP lewat meta (script hanya yang hash-nya tercantum, tanpa
// 'unsafe-inline'; koneksi hanya Firestore & Auth Firebase REST; worker-src 'self' untuk SW ini). Semua handler sebaris (24 di HTML + 3 di
// innerHTML) pindah ke data-aksi + satu pendengar di document — perilaku tiap tombol sama. LABEL 'versi 3 Okt b'. FILES tidak berubah.
// WAJIB naik: tanpa itu HP penjaga terus menyajikan berkas v31 dari cache (tanpa CSP) sampai cache-nya kebetulan diperbarui.
// v33 (7 Oktober 2026, owner: hemat baca siap 2027): nota kasir darurat dikirim lewat REST :commit dengan capServer = REQUEST_TIME (jam server) —
// perangkat owner yang hemat baca mendengar ubahan bercap jam server. Isi karcis, antrean, golongan jawaban, denyut (tetap PATCH) tidak berubah.
// Kirim ulang karcis yang sama (beda capServer saja) diterima rules v7 (ulangKasirBercap); kalau :commit DITOLAK (rules v6 / aturan darurat v3) nota dikirim
// sekali lagi dengan cara lama — PATCH tanpa cap, updateMask = kolom karcis — sebelum dinyatakan ditolak (tinjauan 7 Okt). LABEL 'versi 7 Okt'. FILES tidak berubah.
// v34 (3 Desember 2026, paket D/F): kasir darurat — tuts bernama yang stoknya habis di buku diberi tanda "stok habis" & butuh ketukan kedua (KD-4); bacaan nama
// penjaga lama (kasir_operator_v1, penulisnya sudah pensiun) dibuang — karcis tetap "(darurat tanpa nama)" (KD-8). LABEL 'versi 3 Des'. FILES tidak berubah.
// WAJIB naik: tanpa itu HP penjaga terus menyajikan berkas v33 dari cache.
// v35 (8 Desember 2026, temuan perburuan bug kasir darurat): nota di atas Rp5.000.000 butuh ketukan SIMPAN kedua (KD-1, batas keputusan owner 4 Des);
// denyut sesudah kiriman antrean langsung melapor angka antrean/ditolak yang baru (KD-3); activate hanya menghapus simpanan kasir lama (awalan 'kasir-'),
// salinan aplikasi /baru/ di perangkat yang sama tidak ikut terhapus (KD-6).
// LABEL 'versi 8 Des'. FILES tidak berubah. WAJIB naik: tanpa itu HP penjaga terus menyajikan berkas v34 dari cache.
// v36 (18 Desember 2026, owner: pisahkan kasir per orang): "Siapa yang jaga?" — nama + PIN yang sama dengan tablet (ringkasanKasir/jaga diterbitkan
// perangkat owner); karcis ditulis oleh/operator = orang yang jaga, tanpa orang tetap "(darurat tanpa nama)". LABEL 'versi 18 Des'. FILES tidak berubah.
// WAJIB naik: tanpa itu HP penjaga terus menyajikan berkas v35 dari cache.
const VERSI = 'kasir-v36';
const FILES = ['kasir-darurat-nominal.html', 'icon-kasir-180.png', 'icon-kasir-32.png'];
const HTML_SWR = ['kasir-darurat-nominal.html'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSI).then((c) => c.addAll(FILES.map((f) => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  // KD-6 (v35): yang dihapus HANYA simpanan kasir versi lama (awalan 'kasir-' — semua VERSI sejak kasir-v2). CacheStorage satu asal dipakai bersama
  // salinan aplikasi /baru/ (baru-salinan-…, baru-luar-v1, baru-huruf-v1); dulu ikut terhapus tiap kasir naik versi di perangkat yang memegang keduanya.
  e.waitUntil(
    caches.keys().then((ks) => Promise.all(ks.filter((k) => k.indexOf('kasir-') === 0 && k !== VERSI).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  // Hanya tangani file kasir sendiri. Firestore, index.html, kasir.html (pengalih sejak v31), dan lainnya lewat jaringan biasa.
  if (url.origin !== location.origin) return;
  const nama = url.pathname.split('/').pop();
  if (!FILES.includes(nama)) return;
  if (HTML_SWR.includes(nama)) {
    // cache dulu (instan), lalu perbarui di belakang layar untuk buka berikutnya
    e.respondWith(
      caches.match(e.request).then((tersimpan) => {
        const dariJaringan = fetch(e.request).then((r) => {
          if (r && r.ok) {
            const salinan = r.clone();
            caches.open(VERSI).then((c) => c.put(e.request, salinan));
          }
          return r;
        }).catch(() => tersimpan);
        return tersimpan || dariJaringan;
      })
    );
  } else {
    e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request)));
  }
});
